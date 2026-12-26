"""Danh sách phân loại hàng cho bước đầu của màn *Tra theo thuộc tính* (duoc-CR-915).

Năm truy vấn cố định: phân loại, số mã theo khóa, số mã cũ chỉ ghi phân loại bằng chữ, số mã đã khai thuộc tính, bộ thuộc tính.
"""
from sqlalchemy import and_, func
from sqlalchemy.orm import Query, Session

from app.core.product_codes import AttributeSourceType
from app.modules.catalog.model import ItemGroup
from app.modules.product.model import Product

from .model import Attribute, AttributeValue, ItemGroupAttribute


def list_groups(db: Session, base_query: Query) -> list[dict]:
    """`base_query` là truy vấn `Product` đã gắn phạm vi. Xếp: có thuộc tính để lọc trước, rồi nhiều mã trước, rồi theo tên.
    Phân loại đã ngừng chỉ còn trong danh sách khi vẫn có mã."""
    groups = db.query(ItemGroup.id, ItemGroup.name, ItemGroup.is_active).all()
    by_id = dict(base_query.filter(Product.item_group_id.isnot(None))
                 .with_entities(Product.item_group_id, func.count(Product.id)).group_by(Product.item_group_id).order_by(None).all())
    #  Mã cũ chưa nối danh mục: khớp tên như `finder_service._in_group`, không phân biệt hoa thường (đúng cách MySQL so chữ).
    by_name: dict[str, int] = {}
    for name, count in (base_query.filter(Product.item_group_id.is_(None), Product.item_group != "")
                        .with_entities(Product.item_group, func.count(Product.id)).group_by(Product.item_group).order_by(None)):
        key = name.strip().casefold()
        by_name[key] = by_name.get(key, 0) + count
    filled = dict(base_query
                  .join(AttributeValue, and_(AttributeValue.source_type == AttributeSourceType.PRODUCT, AttributeValue.source_id == Product.id))
                  .join(ItemGroupAttribute, and_(ItemGroupAttribute.item_group_id == Product.item_group_id,
                                                 ItemGroupAttribute.attribute_id == AttributeValue.attribute_id))
                  .with_entities(Product.item_group_id, func.count(func.distinct(Product.id))).group_by(Product.item_group_id).order_by(None).all())
    attributes: dict[int, list[str]] = {}
    for group_id, name in (db.query(ItemGroupAttribute.item_group_id, Attribute.name)
                           .join(Attribute, Attribute.id == ItemGroupAttribute.attribute_id).filter(Attribute.is_active.is_(True))
                           .order_by(ItemGroupAttribute.sort_order, ItemGroupAttribute.id)):
        attributes.setdefault(group_id, []).append(name)
    items = [{
        "id": g.id, "name": g.name, "product_count": by_id.get(g.id, 0) + by_name.get(g.name.strip().casefold(), 0),
        "filled_count": filled.get(g.id, 0), "attribute_names": attributes.get(g.id, []),
    } for g in groups]
    active = {g.id for g in groups if g.is_active}
    items = [i for i in items if i["id"] in active or i["product_count"]]
    return sorted(items, key=lambda i: (not i["attribute_names"], -i["product_count"], i["name"].casefold()))
