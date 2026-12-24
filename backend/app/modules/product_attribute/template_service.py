"""Mẫu thuộc tính dùng chung khi thêm sản phẩm (duoc-CR-890).

Ai có `product.write` đều lưu được mẫu; thay hoặc xóa mẫu là việc của người đã tạo mẫu hoặc người quản lý từ điển (`product.approve`).
Mẫu chỉ là chỗ điền sẵn: sửa hay xóa mẫu không động tới mã đã tạo.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import user_has_permission
from app.core.crud import commit_or_conflict
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key

from .model import Attribute, AttributeOption, AttributeTemplate
from .schema import AttributeTemplateItem, AttributeTemplateSave
from .value_service import resolve_target

ENTITY = "attribute_template"
MAX_TEMPLATES = 300


def _is_blank(item: AttributeTemplateItem) -> bool:
    return item.value is None and item.option_id is None


def _build_items(db: Session, items: list[AttributeTemplateItem]) -> list[dict]:
    """Kiểm từng ô đúng luật như khi lưu giá trị của mã, để mẫu không bao giờ điền ra thứ không lưu được."""
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_([i.attribute_id for i in items]))}
    option_ids = [i.option_id for i in items if i.option_id is not None]
    options = {o.id: o for o in db.query(AttributeOption).filter(AttributeOption.id.in_(option_ids))} if option_ids else {}
    unit_ids = {i.unit_id for i in items if i.unit_id} | {a.unit_id for a in attrs.values() if a.unit_id}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    out = []
    for item in items:
        attr = attrs.get(item.attribute_id)
        if attr is None:
            raise HTTPException(400, f"Không tìm thấy thuộc tính số {item.attribute_id}")
        if not attr.is_active:
            raise HTTPException(400, f"Thuộc tính \"{attr.name}\" đã ngưng dùng")
        if not _is_blank(item):
            resolve_target(attr, item, options, units)
        option = options.get(item.option_id) if item.option_id is not None else None
        if option is not None and not option.is_active:
            raise HTTPException(400, f"Lựa chọn \"{option.label}\" đã ngưng dùng")
        out.append(item.model_dump(exclude_none=True, exclude={"clear"}))
    return out


def _get_template(db: Session, template_id: int, user) -> AttributeTemplate:
    """Mẫu mà `user` được thay hoặc xóa."""
    obj = db.get(AttributeTemplate, template_id)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy mẫu")
    if obj.created_by != user.id and not user_has_permission(db, user, "product", "approve"):
        raise HTTPException(403, "Chỉ người tạo mẫu hoặc người duyệt sản phẩm mới sửa, xóa được mẫu này")
    return obj


def list_templates(db: Session, user) -> list[dict]:
    """Mọi mẫu, xếp theo tên. `can_manage` là người xem được thay và xóa mẫu đó."""
    is_manager = user_has_permission(db, user, "product", "approve")
    rows = (db.query(AttributeTemplate, ItemGroup.name).outerjoin(ItemGroup, ItemGroup.id == AttributeTemplate.item_group_id)
            .order_by(AttributeTemplate.name, AttributeTemplate.id))
    return [{"id": t.id, "name": t.name, "item_role": t.item_role, "item_group": group or "", "items": t.items or [],
             "can_manage": is_manager or t.created_by == user.id} for t, group in rows]


def save_template(db: Session, data: AttributeTemplateSave, user, template_id: int | None = None) -> int:
    """Tạo mẫu mới, hoặc thay toàn bộ mẫu `template_id`. Trả id của mẫu."""
    obj = _get_template(db, template_id, user) if template_id is not None else None
    key = normalize_name_key(data.name)
    if not key:
        raise HTTPException(400, "Tên mẫu không được để trống")
    same_name = db.query(AttributeTemplate).filter(AttributeTemplate.name_key == key).first()
    if same_name is not None and same_name is not obj:
        raise HTTPException(400, f"Đã có mẫu tên \"{same_name.name}\", hãy đặt tên khác")
    if obj is None and (db.query(func.count(AttributeTemplate.id)).scalar() or 0) >= MAX_TEMPLATES:
        raise HTTPException(400, f"Tối đa {MAX_TEMPLATES} mẫu, hãy xóa bớt mẫu không dùng")
    group_id = db.query(ItemGroup.id).filter(ItemGroup.name == data.item_group).scalar() if data.item_group else None
    values = {"name": data.name, "name_key": key, "item_role": int(data.item_role), "item_group_id": group_id,
              "items": _build_items(db, data.items), "updated_by": user.id}
    verb = "Tạo" if obj is None else "Thay"
    if obj is None:
        obj = AttributeTemplate(created_by=user.id, **values)
        db.add(obj)
    else:
        for column, value in values.items():
            setattr(obj, column, value)
    commit_or_conflict(db, "Tên mẫu vừa được người khác dùng, hãy đặt tên khác")
    record(db, user.id, ENTITY, obj.id, "attribute_change", f"{verb} mẫu thuộc tính \"{data.name}\" ({len(data.items)} ô)")
    return obj.id


def delete_template(db: Session, template_id: int, user) -> None:
    obj = _get_template(db, template_id, user)
    name = obj.name
    db.delete(obj)
    commit_or_conflict(db, "Mẫu vừa được người khác sửa, hãy thử lại")
    record(db, user.id, ENTITY, template_id, "attribute_change", f"Xóa mẫu thuộc tính \"{name}\"")


def replace_option_in_templates(db: Session, option_id: int, target_option_id: int) -> None:
    """Gộp lựa chọn thì các mẫu đang dùng lựa chọn cũ chuyển theo. KHÔNG commit, chạy chung giao dịch của lần gộp."""
    for template in db.query(AttributeTemplate):
        if any(item.get("option_id") == option_id for item in template.items or []):
            #  Gán danh sách MỚI: SQLAlchemy không nhận ra thay đổi bên trong cột JSON.
            template.items = [{**item, "option_id": target_option_id} if item.get("option_id") == option_id else item
                              for item in template.items]
