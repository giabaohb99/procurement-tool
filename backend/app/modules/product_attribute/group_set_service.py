"""Bộ ô theo phân loại (duoc-CR-811, plan P2 phase-01 mục 3.3): phân loại nào thì có sẵn các ô nào khi tạo mã.

Cổng quyền ở controller (`product.approve` để ghi). Thay cả bộ bằng một danh sách id THEO THỨ TỰ, ghi theo phần chênh (giữ dòng cũ,
thêm dòng mới, bỏ dòng thừa) để nhật ký thay đổi ghi đúng phần đổi. Ô nào bắt buộc nhập khi tạo mã thì ghi ở `is_required` (duoc-CR-888). Thuộc tính đã ngưng không được GÁN
MỚI, nhưng dòng đã gán từ trước vẫn giữ được khi cả bộ được lưu lại.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.catalog.model import ItemGroup

from .model import Attribute, ItemGroupAttribute

GROUP_ENTITY = "item_group"   # nhật ký ghi ở cấp phân loại (khóa `item_group` có sẵn trong ENTITIES)


def get_group(db: Session, group_id: int) -> ItemGroup:
    obj = db.get(ItemGroup, group_id)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy phân loại")
    return obj


def list_group_attributes(db: Session, group_id: int) -> list[dict]:
    get_group(db, group_id)
    rows = (db.query(ItemGroupAttribute, Attribute)
            .join(Attribute, Attribute.id == ItemGroupAttribute.attribute_id)
            .filter(ItemGroupAttribute.item_group_id == group_id)
            .order_by(ItemGroupAttribute.sort_order, ItemGroupAttribute.id).all())
    return [{"attribute_id": a.id, "sort_order": link.sort_order, "code": a.code, "name": a.name,
             "data_type": a.data_type, "unit_id": a.unit_id, "is_active": a.is_active, "is_required": link.is_required} for link, a in rows]


def replace_group_attributes(db: Session, group_id: int, attribute_ids: list[int], user_id: int,
                             required_ids: list[int] | None = None) -> list[dict]:
    """`required_ids` None là giữ nguyên ô nào đang bắt buộc (nơi chỉ đổi thứ tự hay thêm bớt ô không phải gửi lại)."""
    group = get_group(db, group_id)
    if required_ids is not None and set(required_ids) - set(attribute_ids):
        raise HTTPException(400, "Ô bắt buộc phải nằm trong bộ ô của phân loại")
    if len(set(attribute_ids)) != len(attribute_ids):
        raise HTTPException(400, "Danh sách có thuộc tính trùng nhau")
    found = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_(attribute_ids))} if attribute_ids else {}
    missing = [i for i in attribute_ids if i not in found]
    if missing:
        raise HTTPException(400, f"Không tìm thấy thuộc tính có id {', '.join(map(str, missing))}")
    current = {link.attribute_id: link for link in db.query(ItemGroupAttribute).filter(ItemGroupAttribute.item_group_id == group_id)}
    stopped = [found[i].name for i in attribute_ids if i not in current and not found[i].is_active]
    if stopped:
        raise HTTPException(400, f"Thuộc tính đã ngưng dùng không gán được: {', '.join(stopped)}")
    added = removed = reordered = marked = 0
    required = {i for i, link in current.items() if link.is_required} if required_ids is None else set(required_ids)
    for attribute_id, link in current.items():
        if attribute_id not in found:
            db.delete(link)
            removed += 1
    for position, attribute_id in enumerate(attribute_ids):
        link = current.get(attribute_id)
        if link is None:
            db.add(ItemGroupAttribute(item_group_id=group_id, attribute_id=attribute_id, sort_order=position, is_required=attribute_id in required,
                                      created_by=user_id, updated_by=user_id))
            added += 1
            continue
        if link.sort_order != position:
            link.sort_order, link.updated_by = position, user_id
            reordered += 1
        if link.is_required != (attribute_id in required):
            link.is_required, link.updated_by = attribute_id in required, user_id
            marked += 1
    commit_or_conflict(db, "Bộ ô của phân loại vừa được người khác sửa, hãy thử lại")
    if added or removed or reordered or marked:
        record(db, user_id, GROUP_ENTITY, group_id, "attribute_change",
               f"Bộ ô của phân loại \"{group.name}\": {len(attribute_ids)} thuộc tính (thêm {added}, bỏ {removed}, đổi bắt buộc {marked})")
    return list_group_attributes(db, group_id)


def copy_group_attributes(db: Session, group_id: int, other_id: int, user_id: int) -> list[dict]:
    """Thay hoàn toàn bộ ô của `group_id` bằng bộ ô của `other_id`; thuộc tính đã ngưng bên nguồn bị bỏ qua."""
    if group_id == other_id:
        raise HTTPException(400, "Không chép bộ ô từ chính phân loại này")
    get_group(db, group_id)
    get_group(db, other_id)
    rows = [r for r in list_group_attributes(db, other_id) if r["is_active"]]
    return replace_group_attributes(db, group_id, [r["attribute_id"] for r in rows], user_id,
                                    [r["attribute_id"] for r in rows if r["is_required"]])
