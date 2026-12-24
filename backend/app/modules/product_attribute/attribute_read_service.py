"""Đọc từ điển thuộc tính (duoc-CR-811): danh sách và chuyển sang dict. Tách khỏi `service.py` ở duoc-CR-895."""
from sqlalchemy.orm import Session

from app.core.product_codes import ATTRIBUTE_DATA_TYPE_LABELS, AttributeDataType
from app.modules.catalog.model import Unit

from .model import Attribute, AttributeOption, ItemGroupAttribute
from .section_service import load_section_refs


def serialize_attributes(db: Session, attributes: list[Attribute]) -> list[dict]:
    """Chuyển sang dict kèm lựa chọn và tên đơn vị bằng SỐ TRUY VẤN CỐ ĐỊNH (ba câu `IN`), không tăng theo số thuộc tính."""
    ids = [a.id for a in attributes]
    options: dict[int, list[AttributeOption]] = {}
    if ids:
        for opt in (db.query(AttributeOption).filter(AttributeOption.attribute_id.in_(ids))
                    .order_by(AttributeOption.sort_order, AttributeOption.id)):
            options.setdefault(opt.attribute_id, []).append(opt)
    unit_ids = {a.unit_id for a in attributes if a.unit_id}
    sections = load_section_refs(db, {a.section_id for a in attributes if a.section_id})
    units = {u.id: u.name for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    out = []
    for a in attributes:
        out.append({
            "id": a.id, "code": a.code, "name": a.name, "data_type": a.data_type,
            "data_type_label": ATTRIBUTE_DATA_TYPE_LABELS.get(AttributeDataType(a.data_type), ""),
            "unit_id": a.unit_id, "unit_name": units.get(a.unit_id, "") if a.unit_id else "",
            "section": sections.get(a.section_id), "is_system": a.is_system, "sort_order": a.sort_order, "is_active": a.is_active,
            #  Sửa lựa chọn cũng là đổi thuộc tính, nên lấy lần đổi mới nhất của cả hai.
            "updated_at": max([a.updated_at, *(o.updated_at for o in options.get(a.id, []))]),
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
