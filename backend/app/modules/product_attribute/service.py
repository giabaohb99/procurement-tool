"""Từ điển thuộc tính của mã (duoc-CR-811, tệp 01 mục 4.6 và plan P2 phase-01 mục 3.1).

Luật: tên không trùng sau bỏ dấu (`name_key`); mã tự sinh; chỉ kiểu 1, 2, 4, 6; đơn vị chỉ cho kiểu số và phải là ĐƠN VỊ GỐC của nhóm
vật lý; `data_type` và `unit_id` khóa khi đã có giá trị hoặc là thuộc tính hệ thống; xóa chỉ khi chưa ai dùng. Quyền ở controller
(`product.approve`). Nơi gọi truyền `user_id`; hàm tự commit rồi ghi một dòng nhật ký `attribute_change` ở cấp thuộc tính.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.core.product_codes import (ATTRIBUTE_DATA_TYPE_LABELS, PHYSICAL_UNIT_CATEGORIES, AttributeDataType)
from app.modules.catalog.model import Unit
from app.modules.catalog.name_key import normalize_name_key

from .code_gen import make_unique_code
from .model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from .schema import AttributeCreate, AttributeUpdate

ENTITY = "attribute"          # tên entity trong nhật ký (audit/controller.py ánh xạ về khóa quyền `product`)


def get_attribute(db: Session, attribute_id: int) -> Attribute:
    obj = db.get(Attribute, attribute_id)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy thuộc tính")
    return obj


def lock_attribute_row(db: Session, attribute_id: int) -> None:
    """`SELECT ... FOR UPDATE` dòng thuộc tính: tuần tự hóa các thao tác kiểm rồi ghi trên lựa chọn / xóa của cùng một thuộc tính."""
    if db.query(Attribute.id).filter(Attribute.id == attribute_id).with_for_update().first() is None:
        db.rollback()
        raise HTTPException(404, "Không tìm thấy thuộc tính")


def count_values(db: Session, attribute_id: int) -> tuple[int, int]:
    """(số dòng giá trị, số mã đang dùng) của một thuộc tính."""
    rows, sources = db.query(func.count(AttributeValue.id), func.count(func.distinct(AttributeValue.source_id))).filter(
        AttributeValue.attribute_id == attribute_id).one()
    return int(rows or 0), int(sources or 0)


def _check_unit(db: Session, data_type: int, unit_id: int | None) -> Unit | None:
    """Đơn vị chỉ cho kiểu số, và phải là đơn vị gốc có hệ số của một nhóm vật lý; để trống là số đếm."""
    if unit_id is None:
        return None
    if data_type != AttributeDataType.NUMBER:
        raise HTTPException(400, "Chỉ thuộc tính kiểu số mới có đơn vị")
    unit = db.get(Unit, unit_id)
    if unit is None:
        raise HTTPException(400, "Không tìm thấy đơn vị")
    if not unit.is_base or int(unit.category or 0) not in PHYSICAL_UNIT_CATEGORIES or unit.factor_to_base is None:
        raise HTTPException(400, f"Đơn vị \"{unit.name}\" không phải đơn vị gốc của một nhóm đo lường (khối lượng, thể tích, "
                                 "chiều dài, diện tích)")
    return unit


def _check_name_free(db: Session, name_key: str, except_id: int | None = None) -> None:
    q = db.query(Attribute.id, Attribute.name).filter(Attribute.name_key == name_key)
    if except_id is not None:
        q = q.filter(Attribute.id != except_id)
    hit = q.first()
    if hit is not None:
        raise HTTPException(400, f"Đã có thuộc tính tên \"{hit.name}\" (không phân biệt hoa thường, dấu)")


def create_attribute(db: Session, data: AttributeCreate, user_id: int) -> Attribute:
    key = normalize_name_key(data.name)
    if not key:
        raise HTTPException(400, "Tên thuộc tính không được để trống")
    _check_name_free(db, key)
    _check_unit(db, data.data_type, data.unit_id)
    taken = {code for (code,) in db.query(Attribute.code).all()}
    if data.sort_order is None:
        top = db.query(func.max(Attribute.sort_order)).scalar()
        sort_order = (top or 0) + 1
    else:
        sort_order = data.sort_order
    obj = Attribute(code=make_unique_code(data.name, taken, "attr"), name=data.name, name_key=key, data_type=data.data_type,
                    unit_id=data.unit_id, is_system=False, sort_order=sort_order, is_active=True,
                    created_by=user_id, updated_by=user_id)
    db.add(obj)
    commit_or_conflict(db, "Thuộc tính vừa được người khác tạo trùng tên hoặc mã, hãy thử lại")
    record(db, user_id, ENTITY, obj.id, "attribute_change", f"Tạo thuộc tính \"{obj.name}\" ({ATTRIBUTE_DATA_TYPE_LABELS[AttributeDataType(obj.data_type)]})")
    return obj


def _plan_type_unit_change(db: Session, obj: Attribute, fields: dict) -> tuple[int, int | None] | None:
    """Luật đổi `data_type`, `unit_id`: khóa khi thuộc tính đã có giá trị hay là thuộc tính hệ thống; đổi đơn vị chỉ trong cùng nhóm.

    Trả `(kiểu mới, đơn vị mới)` nếu có đổi, `None` nếu không. Kiểu không phải số thì đơn vị tự về trống.
    """
    new_type = fields.get("data_type", obj.data_type)
    if "unit_id" in fields:
        new_unit_id = fields["unit_id"]
    else:
        new_unit_id = obj.unit_id if new_type == AttributeDataType.NUMBER else None
    type_changed, unit_changed = new_type != obj.data_type, new_unit_id != obj.unit_id
    if not (type_changed or unit_changed):
        return None
    what = " / ".join(n for n, c in (("kiểu dữ liệu", type_changed), ("đơn vị", unit_changed)) if c)
    if obj.is_system:
        raise HTTPException(400, f"Thuộc tính của hệ thống không đổi được {what}")
    rows, sources = count_values(db, obj.id)
    if rows:
        raise HTTPException(400, f"Thuộc tính \"{obj.name}\" đã có giá trị ở {sources} mã, không đổi được {what}")
    new_unit = _check_unit(db, new_type, new_unit_id)
    old_unit = db.get(Unit, obj.unit_id) if obj.unit_id else None
    if old_unit is not None and new_unit is not None and int(old_unit.category or 0) != int(new_unit.category or 0):
        raise HTTPException(400, "Đơn vị mới phải cùng nhóm với đơn vị cũ")
    return new_type, new_unit_id


def update_attribute(db: Session, attribute_id: int, data: AttributeUpdate, user_id: int) -> Attribute:
    obj = get_attribute(db, attribute_id)
    fields = data.model_dump(exclude_unset=True)
    if fields.get("data_type") is None:
        fields.pop("data_type", None)
    plan = _plan_type_unit_change(db, obj, fields)     # kiểm hết luật TRƯỚC khi gán gì lên `obj`
    new_name = fields.get("name")
    new_key = ""
    if new_name is not None and new_name != obj.name:
        new_key = normalize_name_key(new_name)
        _check_name_free(db, new_key, obj.id)
    notes: list[str] = []
    if new_key:
        notes.append(f"đổi tên \"{obj.name}\" thành \"{new_name}\"")
        obj.name, obj.name_key = new_name, new_key
    if plan is not None:
        obj.data_type, obj.unit_id = plan
        notes.append("đổi kiểu dữ liệu / đơn vị")
    if fields.get("is_active") is not None and fields["is_active"] != obj.is_active:
        obj.is_active = fields["is_active"]
        notes.append("bật dùng" if obj.is_active else "ngưng dùng")
    if fields.get("sort_order") is not None and fields["sort_order"] != obj.sort_order:
        obj.sort_order = fields["sort_order"]
        notes.append("đổi thứ tự")
    if not notes:
        return obj
    obj.updated_by = user_id
    commit_or_conflict(db, "Tên thuộc tính vừa bị người khác dùng, hãy thử lại")
    record(db, user_id, ENTITY, obj.id, "attribute_change", f"Thuộc tính \"{obj.name}\": " + ", ".join(notes))
    return obj


def delete_attribute(db: Session, attribute_id: int, user_id: int) -> None:
    obj = get_attribute(db, attribute_id)
    lock_attribute_row(db, attribute_id)
    if obj.is_system:
        raise HTTPException(400, f"Thuộc tính \"{obj.name}\" là của hệ thống, không xóa được (chỉ ngưng dùng)")
    rows, sources = count_values(db, obj.id)
    if rows:
        raise HTTPException(400, f"Thuộc tính \"{obj.name}\" đã có giá trị ở {sources} mã, chỉ ngưng dùng chứ không xóa được")
    name, oid = obj.name, obj.id
    db.delete(obj)       # ORM kéo theo lựa chọn và dòng gán bộ ô (cascade) để nhật ký ghi từng dòng
    # Người khác vừa chèn giá trị trỏ vào thuộc tính thì khóa ngoài RESTRICT bật: trả 400 như khuôn chung, không để 500.
    commit_or_conflict(db, f"Thuộc tính \"{name}\" vừa được dùng ở một mã, chỉ ngưng dùng chứ không xóa được")
    record(db, user_id, ENTITY, oid, "attribute_change", f"Xóa thuộc tính \"{name}\"")


def serialize_attributes(db: Session, attributes: list[Attribute]) -> list[dict]:
    """Chuyển sang dict kèm lựa chọn và tên đơn vị bằng SỐ TRUY VẤN CỐ ĐỊNH (hai câu `IN`), không tăng theo số thuộc tính."""
    ids = [a.id for a in attributes]
    options: dict[int, list[AttributeOption]] = {}
    if ids:
        for opt in (db.query(AttributeOption).filter(AttributeOption.attribute_id.in_(ids))
                    .order_by(AttributeOption.sort_order, AttributeOption.id)):
            options.setdefault(opt.attribute_id, []).append(opt)
    unit_ids = {a.unit_id for a in attributes if a.unit_id}
    units = {u.id: u.name for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    out = []
    for a in attributes:
        out.append({
            "id": a.id, "code": a.code, "name": a.name, "data_type": a.data_type,
            "data_type_label": ATTRIBUTE_DATA_TYPE_LABELS.get(AttributeDataType(a.data_type), ""),
            "unit_id": a.unit_id, "unit_name": units.get(a.unit_id, "") if a.unit_id else "",
            "is_system": a.is_system, "sort_order": a.sort_order, "is_active": a.is_active,
            "options": [{"id": o.id, "attribute_id": o.attribute_id, "code": o.code, "label": o.label,
                         "sort_order": o.sort_order, "is_active": o.is_active} for o in options.get(a.id, [])],
        })
    return out


def list_attributes(db: Session, is_active: bool | None = None, item_group_id: int | None = None) -> list[dict]:
    q = db.query(Attribute)
    if is_active is not None:
        q = q.filter(Attribute.is_active == is_active)
    if item_group_id is not None:
        q = q.join(ItemGroupAttribute, ItemGroupAttribute.attribute_id == Attribute.id).filter(
            ItemGroupAttribute.item_group_id == item_group_id)
        q = q.order_by(ItemGroupAttribute.sort_order, Attribute.id)
        rows = serialize_attributes(db, q.all())
        required = {i for (i,) in db.query(ItemGroupAttribute.attribute_id).filter(
            ItemGroupAttribute.item_group_id == item_group_id, ItemGroupAttribute.is_required.is_(True))}
        return [{**row, "is_required": row["id"] in required} for row in rows]
    return serialize_attributes(db, q.order_by(Attribute.sort_order, Attribute.id).all())
