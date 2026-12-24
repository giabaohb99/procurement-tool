"""Lựa chọn của thuộc tính kiểu chọn (duoc-CR-811, plan P2 phase-01 mục 3.2).

Thêm lựa chọn là việc của người có `product.write`; đổi nhãn, ngưng, xóa là `product.approve` (cổng ở controller). Luật: chỉ kiểu chọn
(4); nhãn không trùng sau bỏ dấu trong cùng thuộc tính; tối đa 300 lựa chọn mỗi thuộc tính; xóa chỉ khi chưa mã nào dùng, không thì ngưng.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.core.product_codes import MAX_ATTRIBUTE_OPTIONS, AttributeDataType
from app.modules.catalog.name_key import normalize_name_key

from .code_gen import make_unique_code
from .model import AttributeOption, AttributeValue
from .schema import AttributeOptionCreate, AttributeOptionUpdate
from .service import ENTITY, get_attribute, lock_attribute_row


def _get_option(db: Session, attribute_id: int, option_id: int) -> AttributeOption:
    obj = db.get(AttributeOption, option_id)
    if obj is None or obj.attribute_id != attribute_id:
        raise HTTPException(404, "Không tìm thấy lựa chọn")
    return obj


def _check_label_free(db: Session, attribute_id: int, label_key: str, except_id: int | None = None) -> None:
    q = db.query(AttributeOption.label).filter(AttributeOption.attribute_id == attribute_id, AttributeOption.label_key == label_key)
    if except_id is not None:
        q = q.filter(AttributeOption.id != except_id)
    hit = q.first()
    if hit is not None:
        raise HTTPException(400, f"Đã có lựa chọn \"{hit.label}\" (không phân biệt hoa thường, dấu)")


def add_option(db: Session, attribute_id: int, data: AttributeOptionCreate, user_id: int) -> AttributeOption:
    attr = get_attribute(db, attribute_id)
    if attr.data_type != AttributeDataType.CHOICE:
        raise HTTPException(400, f"Thuộc tính \"{attr.name}\" không phải kiểu chọn nên không có lựa chọn")
    lock_attribute_row(db, attribute_id)         # hai người cùng thêm khi đang 299 không vượt trần 300
    count, top = db.query(func.count(AttributeOption.id), func.max(AttributeOption.sort_order)).filter(
        AttributeOption.attribute_id == attribute_id).one()
    if count >= MAX_ATTRIBUTE_OPTIONS:
        raise HTTPException(400, f"Một thuộc tính tối đa {MAX_ATTRIBUTE_OPTIONS} lựa chọn")
    key = normalize_name_key(data.label)
    if not key:
        raise HTTPException(400, "Nhãn lựa chọn không được để trống")
    _check_label_free(db, attribute_id, key)
    taken = {code for (code,) in db.query(AttributeOption.code).filter(AttributeOption.attribute_id == attribute_id)}
    obj = AttributeOption(attribute_id=attribute_id, code=make_unique_code(data.label, taken, "opt"), label=data.label,
                          label_key=key, sort_order=(top or 0) + 1 if data.sort_order is None else data.sort_order,
                          is_active=True, created_by=user_id, updated_by=user_id)
    db.add(obj)
    commit_or_conflict(db, "Lựa chọn vừa được người khác thêm trùng nhãn hoặc mã, hãy thử lại")
    record(db, user_id, ENTITY, attribute_id, "attribute_change", f"Thêm lựa chọn \"{obj.label}\" cho thuộc tính \"{attr.name}\"")
    return obj


def update_option(db: Session, attribute_id: int, option_id: int, data: AttributeOptionUpdate, user_id: int) -> AttributeOption:
    attr = get_attribute(db, attribute_id)
    obj = _get_option(db, attribute_id, option_id)
    fields = data.model_dump(exclude_unset=True)
    notes: list[str] = []
    new_label = fields.get("label")
    if new_label is not None and new_label != obj.label:
        key = normalize_name_key(new_label)
        _check_label_free(db, attribute_id, key, obj.id)
        notes.append(f"đổi nhãn \"{obj.label}\" thành \"{new_label}\"")
        obj.label, obj.label_key = new_label, key
    if fields.get("is_active") is not None and fields["is_active"] != obj.is_active:
        obj.is_active = fields["is_active"]
        notes.append("bật dùng" if obj.is_active else "ngưng dùng")
    if fields.get("sort_order") is not None and fields["sort_order"] != obj.sort_order:
        obj.sort_order = fields["sort_order"]
        notes.append("đổi thứ tự")
    if not notes:
        return obj
    obj.updated_by = user_id
    commit_or_conflict(db, "Nhãn lựa chọn vừa bị người khác dùng, hãy thử lại")
    record(db, user_id, ENTITY, attribute_id, "attribute_change", f"Lựa chọn \"{obj.label}\" của \"{attr.name}\": " + ", ".join(notes))
    return obj


def delete_option(db: Session, attribute_id: int, option_id: int, user_id: int) -> None:
    attr = get_attribute(db, attribute_id)
    lock_attribute_row(db, attribute_id)
    obj = _get_option(db, attribute_id, option_id)
    used = db.query(func.count(AttributeValue.id)).filter(
        AttributeValue.attribute_id == attribute_id, AttributeValue.value_option_id == option_id).scalar() or 0
    if used:
        raise HTTPException(400, f"Lựa chọn \"{obj.label}\" đang được dùng ở {used} mã, chỉ ngưng dùng chứ không xóa được")
    label = obj.label
    db.delete(obj)
    commit_or_conflict(db, f"Lựa chọn \"{label}\" vừa được dùng ở một mã, chỉ ngưng dùng chứ không xóa được")
    record(db, user_id, ENTITY, attribute_id, "attribute_change", f"Xóa lựa chọn \"{label}\" của thuộc tính \"{attr.name}\"")
