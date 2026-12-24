"""Đọc bộ ô và giá trị thuộc tính của một mã (duoc-CR-811, plan P2 phase-01 mục 3.4).

Trả mọi thuộc tính của phân loại của mã (`tab_item_group_attribute`, theo thứ tự) cộng thuộc tính đã có giá trị kể cả đã ngưng
(kèm `is_active = false`, ẩn ô là việc của giao diện). Thuộc tính ngưng mà chưa có giá trị thì không trả. Số truy vấn cố định
(không tăng theo số thuộc tính): giá trị, bộ ô, thuộc tính, lựa chọn, đơn vị.
"""
from sqlalchemy.orm import Session

from app.core.product_codes import AttributeDataType, AttributeSourceType
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from . import attribute_read_service
from .model import Attribute, AttributeValue, ItemGroupAttribute
from .unit_conversion import from_base_value


def build_value_block(attr: dict, row: AttributeValue | None, units: dict[int, Unit]) -> dict | None:
    """Giá trị của một ô theo kiểu thuộc tính; chưa nhập thì `None`."""
    if row is None:
        return None
    kind = attr["data_type"]
    if kind == AttributeDataType.TEXT:
        return {"text": row.value_text}
    if kind == AttributeDataType.CHOICE:
        label = next((o["label"] for o in attr["options"] if o["id"] == row.value_option_id), "")
        return {"option_id": row.value_option_id, "option_label": label}
    if kind == AttributeDataType.BOOLEAN:
        return {"flag": row.value_num is not None and float(row.value_num) == 1}
    shown = units.get(row.value_unit_id) if row.value_unit_id else None
    return {"number": row.value_num, "unit_id": row.value_unit_id, "unit_name": shown.name if shown else "",
            "input_number": from_base_value(row.value_num, units.get(attr["unit_id"]), shown) if row.value_num is not None else None}


def get_product_attributes(db: Session, product: Product) -> dict:
    rows: dict[int, AttributeValue] = {}
    for r in (db.query(AttributeValue).filter(AttributeValue.source_type == AttributeSourceType.PRODUCT,
                                              AttributeValue.source_id == product.id).order_by(AttributeValue.id)):
        rows.setdefault(r.attribute_id, r)       # dữ liệu cũ có nhiều dòng cho kiểu chọn: lấy dòng đầu
    group_ids: list[int] = []
    if product.item_group_id:
        group_ids = [a for (a,) in db.query(ItemGroupAttribute.attribute_id)
                     .filter(ItemGroupAttribute.item_group_id == product.item_group_id)
                     .order_by(ItemGroupAttribute.sort_order, ItemGroupAttribute.id)]
    wanted = set(group_ids) | set(rows)
    found = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_(wanted))} if wanted else {}
    shown = [found[i] for i in group_ids if i in found and (found[i].is_active or i in rows)]
    extra = sorted((found[i] for i in rows if i in found and i not in group_ids), key=lambda a: (a.sort_order, a.id))
    attrs = attribute_read_service.serialize_attributes(db, shown + extra)
    unit_ids = {a["unit_id"] for a in attrs if a["unit_id"]} | {r.value_unit_id for r in rows.values() if r.value_unit_id}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    in_group = set(group_ids)
    for a in attrs:
        a["in_group_set"] = a["id"] in in_group
        a["value"] = build_value_block(a, rows.get(a["id"]), units)
    return {"product_id": product.id, "item_group_id": product.item_group_id, "items": attrs}
