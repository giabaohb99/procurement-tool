"""Nhóm hiển thị của thuộc tính (duoc-CR-895): *Đặc điểm*, *Kích thước*... mỗi nhóm là một thẻ ô nhập ở trang sản phẩm.

Đổi nhóm chỉ đổi cách bày, không đụng giá trị đã nhập, mẫu hay mã sản phẩm. Mỗi thuộc tính nằm trong tối đa một nhóm; không có nhóm thì
giao diện bày ở thẻ *Khác*, nên tên đó không đặt cho nhóm được. Quyền ở controller (ghi cần `product.approve`).
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.catalog.name_key import normalize_name_key

from .model import Attribute, AttributeSection
from .schema import MAX_SECTIONS, AttributeSectionSave

ENTITY = "attribute_section"
REST_NAME = "Khác"


def _get_section(db: Session, section_id: int) -> AttributeSection:
    obj = db.get(AttributeSection, section_id)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy nhóm")
    return obj


def get_section_for_assign(db: Session, section_id: int | None) -> AttributeSection | None:
    """Nhóm sắp gán cho một thuộc tính; `None` là không xếp nhóm, id lạ là 400."""
    if section_id is None:
        return None
    obj = db.get(AttributeSection, section_id)
    if obj is None:
        raise HTTPException(400, "Nhóm không còn, hãy tải lại trang")
    return obj


def load_section_refs(db: Session, section_ids: set[int]) -> dict[int, dict]:
    """`{id: {id, name, sort_order}}` bằng một câu truy vấn."""
    if not section_ids:
        return {}
    return {s.id: {"id": s.id, "name": s.name, "sort_order": s.sort_order}
            for s in db.query(AttributeSection).filter(AttributeSection.id.in_(section_ids))}


def list_sections(db: Session) -> list[dict]:
    return [{"id": s.id, "name": s.name, "sort_order": s.sort_order}
            for s in db.query(AttributeSection).order_by(AttributeSection.sort_order, AttributeSection.id)]


def _check_name(db: Session, name: str, except_id: int | None) -> str:
    key = normalize_name_key(name)
    if not key:
        raise HTTPException(400, "Tên nhóm không được để trống")
    if key == normalize_name_key(REST_NAME):
        raise HTTPException(400, f"\"{REST_NAME}\" là chỗ của thuộc tính chưa xếp nhóm, hãy đặt tên khác")
    same = db.query(AttributeSection).filter(AttributeSection.name_key == key).first()
    if same is not None and same.id != except_id:
        raise HTTPException(400, f"Đã có nhóm tên \"{same.name}\" (không phân biệt hoa thường, dấu)")
    return key


def _assign_attributes(db: Session, section_id: int, attribute_ids: list[int], user_id: int) -> bool:
    """Nhóm có đúng các thuộc tính này: thuộc tính đang ở nhóm khác thì chuyển sang, bỏ ra thì về *Khác*. Trả có đổi gì không."""
    wanted = set(attribute_ids)
    rows = db.query(Attribute).filter(Attribute.id.in_(wanted) | (Attribute.section_id == section_id)).all()
    if wanted - {a.id for a in rows}:
        db.rollback()
        raise HTTPException(400, "Có thuộc tính không còn trong từ điển, hãy tải lại trang")
    changed = False
    for attr in rows:
        target = section_id if attr.id in wanted else None
        if attr.section_id != target:
            attr.section_id, attr.updated_by, changed = target, user_id, True
    return changed


def save_section(db: Session, data: AttributeSectionSave, user_id: int, section_id: int | None = None) -> int:
    """Tạo nhóm mới (đứng cuối), hoặc sửa tên và thuộc tính của nhóm `section_id`. Trả id của nhóm."""
    obj = _get_section(db, section_id) if section_id is not None else None
    key = _check_name(db, data.name, section_id)
    notes: list[str] = []
    if obj is None:
        count, top = db.query(func.count(AttributeSection.id), func.max(AttributeSection.sort_order)).one()
        if count >= MAX_SECTIONS:
            raise HTTPException(400, f"Tối đa {MAX_SECTIONS} nhóm, hãy xóa bớt nhóm không dùng")
        obj = AttributeSection(name=data.name, name_key=key, sort_order=(top or 0) + 1, created_by=user_id, updated_by=user_id)
        db.add(obj)
        try:
            db.flush()          # cần id để gán thuộc tính; chưa commit để thuộc tính lạ thì không để lại nhóm rỗng
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(400, "Tên nhóm vừa được người khác dùng, hãy đặt tên khác") from exc
        notes.append(f"Tạo nhóm thuộc tính \"{data.name}\"")
    elif data.name != obj.name:
        notes.append(f"Đổi tên nhóm \"{obj.name}\" thành \"{data.name}\"")
        obj.name, obj.name_key, obj.updated_by = data.name, key, user_id
    if data.attribute_ids is not None and _assign_attributes(db, obj.id, data.attribute_ids, user_id):
        notes.append(f"nhóm \"{data.name}\" nay có {len(set(data.attribute_ids))} thuộc tính")
    if not notes:
        return obj.id
    commit_or_conflict(db, "Tên nhóm vừa được người khác dùng, hãy đặt tên khác")
    record(db, user_id, ENTITY, obj.id, "attribute_change", ", ".join(notes))
    return obj.id


def reorder_sections(db: Session, section_ids: list[int], user_id: int) -> None:
    rows = {s.id: s for s in db.query(AttributeSection)}
    if len(section_ids) != len(rows) or set(section_ids) != set(rows):
        raise HTTPException(400, "Danh sách nhóm vừa đổi, hãy tải lại trang")
    changed = False
    for position, section_id in enumerate(section_ids, start=1):
        if rows[section_id].sort_order != position:
            rows[section_id].sort_order, rows[section_id].updated_by, changed = position, user_id, True
    if not changed:
        return
    db.commit()
    record(db, user_id, ENTITY, section_ids[0], "attribute_change",
           "Đổi thứ tự nhóm thuộc tính: " + ", ".join(rows[i].name for i in section_ids)[:400])


def delete_section(db: Session, section_id: int, user_id: int) -> None:
    """Xóa nhóm; thuộc tính bên trong về *Khác*, giá trị đã nhập không đổi."""
    obj = _get_section(db, section_id)
    name = obj.name
    _assign_attributes(db, section_id, [], user_id)
    db.flush()
    db.delete(obj)
    db.commit()
    record(db, user_id, ENTITY, section_id, "attribute_change", f"Xóa nhóm thuộc tính \"{name}\"")
