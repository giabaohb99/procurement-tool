"""Tra mã theo thuộc tính (duoc-CR-915, B02): gõ tự do trên mọi mã, hoặc lọc trong MỘT phân loại; trả kèm giá trị thuộc tính của các mã trong trang.

Số truy vấn cố định, không tăng theo số mã: giá trị của cả trang lấy bằng một câu `IN`, thương hiệu, đơn vị, ảnh mỗi thứ một câu.
"""
from fastapi import HTTPException
from sqlalchemy import and_, or_
from sqlalchemy.orm import Query, Session, aliased

from app.core.product_codes import AttributeSourceType
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.model import Product, ProductBrand
from app.modules.product.service import load_thumbnails

from .attribute_filter_service import AttributeFilter, apply_attribute_filters
from .attribute_read_service import list_attributes
from .finder_keyword_service import KeywordParser, KeywordTerm, build_match_condition, build_match_score
from .model import AttributeValue
from .value_read_service import build_value_block

NO_BRAND = -1   # lọc *Dùng chung* (mã không gắn thương hiệu); không dùng 0 vì 0 dễ nhầm với "tất cả"


def load_value_blocks(db: Session, attributes: list[dict], product_ids: list[int]) -> dict[int, dict[int, dict]]:
    """`{id mã: {id thuộc tính: khối giá trị}}` của cả trang; thuộc tính mã chưa ghi thì không có khóa."""
    if not product_ids or not attributes:
        return {}
    rows = (db.query(AttributeValue)
            .filter(AttributeValue.source_type == AttributeSourceType.PRODUCT, AttributeValue.source_id.in_(product_ids),
                    AttributeValue.attribute_id.in_([a["id"] for a in attributes]))
            .order_by(AttributeValue.id).all())
    unit_ids = {r.value_unit_id for r in rows if r.value_unit_id} | {a["unit_id"] for a in attributes if a["unit_id"]}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    by_id = {a["id"]: a for a in attributes}
    out: dict[int, dict[int, dict]] = {}
    for row in rows:       # dữ liệu cũ nhiều dòng: lấy dòng đầu như trang của mã
        out.setdefault(row.source_id, {}).setdefault(row.attribute_id, build_value_block(by_id[row.attribute_id], row, units))
    return out


def _in_group(group: ItemGroup):
    """Mã của phân loại, kể cả mã cũ chỉ ghi phân loại bằng chữ mà chưa nối được vào danh mục."""
    return or_(Product.item_group_id == group.id, and_(Product.item_group_id.is_(None), Product.item_group == group.name))


def _apply_order(query: Query, attribute_id: int | None, sort_dir: str, terms: list[KeywordTerm] | None = None) -> Query:
    if attribute_id is None and terms:
        return query.order_by(build_match_score(terms).desc(), Product.code, Product.id)
    if attribute_id is None:
        return query.order_by(*with_stable_tiebreak(build_blank_last_order(Product.code, sort_dir), Product.id))
    #  Bảng nối phải là BÍ DANH: các điều kiện `EXISTS` cũng đọc `tab_attribute_value`, trùng tên thì SQLAlchemy tự nối chúng vào nhau.
    #  `value_option_id == 0` giữ mỗi mã tối đa một dòng nhờ khóa duy nhất của bảng giá trị, nên phép nối không nhân dòng.
    sort_value = aliased(AttributeValue)
    query = query.outerjoin(sort_value, and_(
        sort_value.source_type == AttributeSourceType.PRODUCT, sort_value.source_id == Product.id,
        sort_value.attribute_id == attribute_id, sort_value.value_option_id == 0))
    return query.order_by(*with_stable_tiebreak(build_blank_last_order(sort_value.value_num, sort_dir), Product.id))


def find_products(db: Session, base_query: Query, *, item_group_id: int | None, conditions: list[AttributeFilter], brand_id: int | None,
                  biz_status: int | None, keyword: str, sort_attribute_id: int | None, sort_dir: str, by_match: bool, offset: int, limit: int) -> dict:
    """`base_query` là truy vấn `Product` đã gắn phạm vi của người xem. `by_match` là xếp mã khớp thuộc tính lên trước."""
    group = db.get(ItemGroup, item_group_id) if item_group_id is not None else None
    if group is None and item_group_id is not None:
        raise HTTPException(400, "Không tìm thấy phân loại hàng")
    if group is None and conditions:
        raise HTTPException(400, "Chọn phân loại hàng trước khi lọc theo từng thuộc tính")
    attributes = list_attributes(db, True, item_group_id)
    names = {a["id"] for a in attributes}
    if any(c.attribute_id not in names for c in conditions):
        raise HTTPException(400, f"Có thuộc tính không thuộc bộ thuộc tính đang dùng của phân loại \"{group.name}\"")

    query = base_query.filter(_in_group(group)) if group is not None else base_query
    if brand_id is not None:
        query = query.filter(Product.brand_id.is_(None) if brand_id == NO_BRAND else Product.brand_id == brand_id)
    if biz_status is not None:
        query = query.filter(Product.biz_status == biz_status)
    terms = KeywordParser(attributes, db.query(Unit).all(), db.query(ItemGroup).all()).parse(keyword) if keyword.strip() else []
    if terms:
        query = query.filter(build_match_condition(terms))
    query = apply_attribute_filters(db, query, conditions)
    total = query.count()
    products = _apply_order(query, sort_attribute_id, sort_dir, terms if by_match else None).offset(offset).limit(limit).all()

    ids = [p.id for p in products]
    values, thumbs = load_value_blocks(db, attributes, ids), load_thumbnails(db, ids)
    brand_ids = {p.brand_id for p in products if p.brand_id}
    brands = dict(db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_(brand_ids)).tuples()) if brand_ids else {}
    items = []
    for p in products:
        url, link_id = thumbs.get(p.id, ("", None))
        items.append({
            "id": p.id, "code": p.code, "name": p.name, "brand_id": p.brand_id, "brand_name": brands.get(p.brand_id, ""),
            "item_group": p.item_group,
            "biz_status": p.biz_status, "biz_status_label": p.biz_status_label,
            "design_status": p.design_status, "design_status_label": p.design_status_label,
            "is_active": p.is_active, "thumbnail_url": url, "thumbnail_link_id": link_id, "values": values.get(p.id, {}),
        })
    return {"total": total, "items": items}
