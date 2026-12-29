"""Hồ sơ pháp lý áp cho mã nào (chiều mã và thương hiệu; công ty, nơi làm chưa biết nên bỏ qua) — dùng chung cho danh sách giấy sắp hết
hạn (T7, số mã bị ảnh hưởng) và danh sách theo hồ sơ (B10, số mã đang dùng). Số truy vấn cố định, ghép trong bộ nhớ."""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.product.model import Product

from .model import LegalNameProduct, LegalRecord, LegalRecordScope


def load_product_scopes(db: Session, record_ids: list[int]) -> dict[int, dict[str, set[int]]]:
    """{id hồ sơ: {"product": {...}, "brand": {...}}}; hồ sơ không giới hạn hai chiều này thì vắng mặt. Một truy vấn."""
    out: dict[int, dict[str, set[int]]] = {}
    for rid, product_id, brand_id in db.execute(
            select(LegalRecordScope.legal_record_id, LegalRecordScope.product_id, LegalRecordScope.brand_id)
            .where(LegalRecordScope.legal_record_id.in_(record_ids),
                   or_(LegalRecordScope.product_id.is_not(None), LegalRecordScope.brand_id.is_not(None)))):
        dims = out.setdefault(rid, {"product": set(), "brand": set()})
        if product_id is not None:
            dims["product"].add(product_id)
        if brand_id is not None:
            dims["brand"].add(brand_id)
    return out


def applies_to_product(dims: dict[str, set[int]] | None, product_id: int, brand_id: int | None) -> bool:
    """`dims` là phạm vi của MỘT hồ sơ (None = không giới hạn). Mã chưa có thương hiệu thì bỏ qua chiều thương hiệu."""
    if not dims:
        return True
    if dims["product"] and product_id not in dims["product"]:
        return False
    return not (dims["brand"] and brand_id is not None and brand_id not in dims["brand"])


def count_applied_products(db: Session, records: list[LegalRecord]) -> dict[int, int]:
    """{id hồ sơ: số mã mang tên của hồ sơ và được hồ sơ áp cho}. Hai truy vấn bất kể số hồ sơ."""
    if not records:
        return {}
    scopes = load_product_scopes(db, [r.id for r in records])
    by_name: dict[int, list[tuple[int, int | None]]] = {}
    for product_id, brand_id, name_id in db.execute(
            select(Product.id, Product.brand_id, LegalNameProduct.legal_name_id).join(LegalNameProduct, LegalNameProduct.product_id == Product.id)
            .where(LegalNameProduct.legal_name_id.in_({r.legal_name_id for r in records}))):
        by_name.setdefault(name_id, []).append((product_id, brand_id))
    return {r.id: sum(applies_to_product(scopes.get(r.id), pid, bid) for pid, bid in by_name.get(r.legal_name_id, [])) for r in records}
