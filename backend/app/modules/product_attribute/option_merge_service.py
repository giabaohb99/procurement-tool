"""Gộp hai lựa chọn trùng nghĩa của một thuộc tính (duoc-CR-886): "Chai Pet", "Nhựa PET" về một lựa chọn "PET".

Sổ Excel nạp vào sinh nhiều cách ghi của cùng một thứ; đổi tên không gộp được vì nhãn không cho trùng. Đi qua ORM từng dòng (không
`UPDATE` hàng loạt) để nhật ký thay đổi ghi được từng mã.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict

from .model import AttributeOption, AttributeValue
from .service import ENTITY, get_attribute, lock_attribute_row
from .template_service import replace_option_in_templates


def merge_option(db: Session, attribute_id: int, option_id: int, target_option_id: int, user_id: int) -> int:
    """Chuyển mọi giá trị từ `option_id` sang `target_option_id` rồi xóa `option_id`. Trả số mã được chuyển."""
    if option_id == target_option_id:
        raise HTTPException(400, "Không gộp lựa chọn vào chính nó")
    attr_name = get_attribute(db, attribute_id).name
    lock_attribute_row(db, attribute_id)
    options = {o.id: o for o in db.query(AttributeOption).filter(
        AttributeOption.attribute_id == attribute_id, AttributeOption.id.in_([option_id, target_option_id]))}
    source, target = options.get(option_id), options.get(target_option_id)
    if source is None or target is None:
        raise HTTPException(404, "Không tìm thấy lựa chọn")
    if not target.is_active:
        raise HTTPException(400, f"Lựa chọn \"{target.label}\" đã ngưng dùng, hãy bật lại trước khi gộp vào")
    rows = db.query(AttributeValue).filter(
        AttributeValue.attribute_id == attribute_id,
        AttributeValue.value_option_id.in_([option_id, target_option_id])).with_for_update().all()
    have_target = {(r.source_type, r.source_id) for r in rows if r.value_option_id == target_option_id}
    moving = [r for r in rows if r.value_option_id == option_id]
    for row in moving:
        if (row.source_type, row.source_id) in have_target:      # dữ liệu cũ có cả hai dòng: giữ dòng đích, khóa duy nhất không cho trùng
            db.delete(row)
        else:
            row.value_option_id, row.updated_by = target_option_id, user_id
    moved = len({(r.source_type, r.source_id) for r in moving})
    message = f"Gộp lựa chọn \"{source.label}\" vào \"{target.label}\" của thuộc tính \"{attr_name}\" ({moved} mã)"
    replace_option_in_templates(db, option_id, target_option_id)
    db.delete(source)
    commit_or_conflict(db, "Lựa chọn vừa được người khác sửa, hãy thử lại")
    record(db, user_id, ENTITY, attribute_id, "attribute_change", message)
    return moved
