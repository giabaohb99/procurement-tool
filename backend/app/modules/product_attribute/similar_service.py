"""Tìm mã đã có trùng bộ thuộc tính với mã đang khai (SX-SP-12, duoc-CR-887). Chỉ để CẢNH BÁO, không chặn tạo mã.

Trùng = cùng phân loại, và MỌI thuộc tính người dùng vừa nhập đều bằng giá trị của mã đó. Dưới `MIN_ATTRIBUTES` thuộc tính thì
không tìm: chỉ có dung tích 500 ml thì hàng trăm mã khớp, báo ra chỉ làm nhiễu.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.product_codes import AttributeDataType, AttributeSourceType
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from .model import Attribute, AttributeOption, AttributeValue
from .schema import ProductBatchCheck, SimilarProductsQuery
from .value_service import is_clear, resolve_target

MIN_ATTRIBUTES = 3
MAX_RESULTS = 5


def _load_targets(db: Session, items) -> list[tuple[Attribute, dict]]:
    """Đổi giá trị vừa nhập về đúng dạng lưu (số về đơn vị gốc), cùng luật với lúc lưu; sai kiểu là 400."""
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_([i.attribute_id for i in items]))}
    missing = sorted({i.attribute_id for i in items} - set(attrs))
    if missing:
        raise HTTPException(400, f"Không tìm thấy thuộc tính số {missing[0]}")
    option_ids = [i.option_id for i in items if i.option_id is not None]
    options = {o.id: o for o in db.query(AttributeOption).filter(AttributeOption.id.in_(option_ids))} if option_ids else {}
    unit_ids = {i.unit_id for i in items if i.unit_id} | {a.unit_id for a in attrs.values() if a.unit_id}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    return [(attrs[i.attribute_id], resolve_target(attrs[i.attribute_id], i, options, units)) for i in items]


def _match(db: Session, attr: Attribute, target: dict):
    """`EXISTS` mã có đúng giá trị này. Bỏ qua đơn vị người nhập: 0,5 Lít và 500 ML là một."""
    q = db.query(AttributeValue.id).filter(
        AttributeValue.source_type == int(AttributeSourceType.PRODUCT), AttributeValue.source_id == Product.id,
        AttributeValue.attribute_id == attr.id)
    if attr.data_type == AttributeDataType.CHOICE:
        q = q.filter(AttributeValue.value_option_id == target["value_option_id"])
    elif attr.data_type == AttributeDataType.TEXT:
        q = q.filter(AttributeValue.value_text == target["value_text"])
    else:
        q = q.filter(AttributeValue.value_num == target["value_num"])
    return q.exists()


def _search(db: Session, base_query, data, targets: list[tuple[Attribute, dict]]) -> list[dict]:
    q = base_query.filter(Product.item_group == data.item_group.strip(), *[_match(db, attr, target) for attr, target in targets])
    #  Nhãn, hộp cùng cỡ của hai thương hiệu hay hai thành phẩm là hai mã khác nhau.
    if data.brand_id:
        q = q.filter(Product.brand_id == data.brand_id)
    if data.hh_code.strip():
        q = q.filter(Product.hh_code == data.hh_code.strip())
    return [{"id": p.id, "code": p.code, "name": p.name} for p in q.order_by(Product.id.desc()).limit(MAX_RESULTS)]


def find_similar_rows(db: Session, base_query, data: ProductBatchCheck, rows: list[list]) -> list[list[dict]]:
    """Như `find_similar` cho nhiều bộ thuộc tính một lượt; từ điển nạp MỘT lần, mỗi bộ đủ thuộc tính thêm đúng một câu tìm."""
    kept = [[i for i in items if not is_clear(i)] for items in rows]
    kept = [items if len(items) >= MIN_ATTRIBUTES and data.item_group.strip() else [] for items in kept]
    targets = iter(_load_targets(db, [i for items in kept for i in items]) if any(kept) else [])
    return [_search(db, base_query, data, [next(targets) for _ in items]) if items else [] for items in kept]


def find_similar(db: Session, base_query, data: SimilarProductsQuery) -> list[dict]:
    """Tối đa 5 mã trùng, mới nhất trước. `base_query` là truy vấn `Product` đã gắn phạm vi của người xem."""
    items = [i for i in data.items if not is_clear(i)]
    if len(items) < MIN_ATTRIBUTES or not data.item_group.strip():
        return []
    return _search(db, base_query, data, _load_targets(db, items))
