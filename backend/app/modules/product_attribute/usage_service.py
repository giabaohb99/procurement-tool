"""Số liệu dùng của từ điển thuộc tính (duoc-CR-886): bao nhiêu mã, phân loại nào, mỗi lựa chọn bao nhiêu mã."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.product_codes import AttributeSourceType
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.model import Product

from . import attribute_read_service, service
from .model import AttributeOption, AttributeValue, ItemGroupAttribute
from .value_read_service import build_value_block

SOURCE = int(AttributeSourceType.PRODUCT)
MAX_SAMPLES = 6


def _load_groups(db: Session, attribute_id: int | None = None) -> dict[int, list[dict]]:
    """Phân loại đang gán từng thuộc tính, xếp theo tên."""
    q = db.query(ItemGroupAttribute.attribute_id, ItemGroup.id, ItemGroup.name).join(
        ItemGroup, ItemGroup.id == ItemGroupAttribute.item_group_id)
    if attribute_id is not None:
        q = q.filter(ItemGroupAttribute.attribute_id == attribute_id)
    out: dict[int, list[dict]] = {}
    for attr_id, group_id, name in q.order_by(ItemGroup.name, ItemGroup.id):
        out.setdefault(attr_id, []).append({"id": group_id, "name": name})
    return out


def _load_top_options(db: Session) -> dict[int, list[str]]:
    """Vài lựa chọn được dùng nhiều nhất của từng thuộc tính, để danh sách cho thấy ngay thuộc tính chứa gì."""
    used = func.count(AttributeValue.source_id)
    q = (db.query(AttributeOption.attribute_id, AttributeOption.label)
         .join(AttributeValue, (AttributeValue.attribute_id == AttributeOption.attribute_id)
               & (AttributeValue.value_option_id == AttributeOption.id))
         .filter(AttributeValue.source_type == SOURCE)
         .group_by(AttributeOption.id, AttributeOption.attribute_id, AttributeOption.label)
         .order_by(used.desc(), AttributeOption.id))
    out: dict[int, list[str]] = {}
    for attr_id, label in q:
        labels = out.setdefault(attr_id, [])
        if len(labels) < MAX_SAMPLES:
            labels.append(label)
    return out


def list_usage(db: Session) -> list[dict]:
    """`[{attribute_id, product_count, groups, top_options}]`; thuộc tính chưa mã nào dùng và chưa gán phân loại nào thì không có dòng."""
    counts = dict(db.query(AttributeValue.attribute_id, func.count(func.distinct(AttributeValue.source_id)))
                  .filter(AttributeValue.source_type == SOURCE).group_by(AttributeValue.attribute_id).tuples())
    groups, top = _load_groups(db), _load_top_options(db)
    return [{"attribute_id": i, "product_count": int(counts.get(i, 0)), "groups": groups.get(i, []),
             "top_options": top.get(i, [])}
            for i in sorted(set(counts) | set(groups))]


def get_detail(db: Session, attribute_id: int) -> dict:
    """Thuộc tính kèm `product_count`, `groups` và `product_count` của từng lựa chọn."""
    data = attribute_read_service.serialize_attributes(db, [service.get_attribute(db, attribute_id)])[0]
    per_option = dict(db.query(AttributeValue.value_option_id, func.count(func.distinct(AttributeValue.source_id)))
                      .filter(AttributeValue.source_type == SOURCE, AttributeValue.attribute_id == attribute_id)
                      .group_by(AttributeValue.value_option_id).tuples())
    for option in data["options"]:
        option["product_count"] = int(per_option.get(option["id"], 0))
    data["product_count"] = service.count_values(db, attribute_id)[1]
    data["groups"] = _load_groups(db, attribute_id).get(attribute_id, [])
    return data


def list_products(db: Session, base_query, attribute_id: int, option_id: int | None, keyword: str, offset: int, limit: int) -> dict:
    """Các mã đang có giá trị của thuộc tính, xếp theo mã. `base_query` là truy vấn `Product` đã gắn phạm vi của người xem.

    Điều kiện là `EXISTS`, không nối bảng giá trị, nên mã có nhiều dòng giá trị (dữ liệu cũ) vẫn chỉ ra một dòng.
    """
    attr = attribute_read_service.serialize_attributes(db, [service.get_attribute(db, attribute_id)])[0]
    matched = [AttributeValue.source_type == SOURCE, AttributeValue.attribute_id == attribute_id]
    if option_id is not None:
        matched.append(AttributeValue.value_option_id == option_id)
    q = base_query.filter(db.query(AttributeValue.id).filter(*matched, AttributeValue.source_id == Product.id).exists())
    if keyword.strip():
        text = keyword.strip()
        q = q.filter(Product.code.contains(text, autoescape=True) | Product.name.contains(text, autoescape=True))
    total = q.count()
    products = q.order_by(Product.code, Product.id).offset(offset).limit(limit).all()
    rows: dict[int, AttributeValue] = {}
    if products:
        for row in db.query(AttributeValue).filter(*matched, AttributeValue.source_id.in_([p.id for p in products])).order_by(AttributeValue.id):
            rows.setdefault(row.source_id, row)
    unit_ids = {r.value_unit_id for r in rows.values() if r.value_unit_id} | ({attr["unit_id"]} if attr["unit_id"] else set())
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    return {"total": total, "items": [
        {"id": p.id, "code": p.code, "name": p.name, "item_group": p.item_group, "value": build_value_block(attr, rows.get(p.id), units)}
        for p in products]}
