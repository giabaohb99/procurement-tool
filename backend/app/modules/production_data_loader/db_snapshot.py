"""Ảnh chụp CHỈ ĐỌC của những gì bộ lập kế hoạch cần so với DB: danh mục, mã, tên pháp lý, tính chất (duoc-CR-822)."""
from dataclasses import dataclass, field

import app.core.all_models  # noqa: F401  (nạp đủ model để quan hệ giữa bảng cấu hình được)
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.company.model import Company
from app.modules.legal_name.model import LegalName, LegalRecord
from app.modules.product.model import Product, ProductBrand
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from app.modules.product_supplier_code.normalize import normalize_item_code
from app.modules.supplier.model import Supplier


@dataclass
class DbSnapshot:
    units: dict[str, int] = field(default_factory=dict)             # khóa tên / mã / ký hiệu đã chuẩn hóa -> id
    groups: dict[str, int] = field(default_factory=dict)            # khóa tên phân loại -> id
    brands: dict[str, int] = field(default_factory=dict)            # mã thương hiệu (chữ thường) -> id
    suppliers: dict[str, dict] = field(default_factory=dict)        # khóa mã / tên -> {id, is_processor, is_internal}
    companies: dict[str, int] = field(default_factory=dict)         # khóa mã / tên -> id
    products: dict[str, dict] = field(default_factory=dict)         # normalize_item_code -> cột cần so
    legal_by_code: dict[str, dict] = field(default_factory=dict)    # mã tên pháp lý (chữ thường) -> {id, name_key, category, ingredient}
    legal_ids_by_key: dict[str, list[int]] = field(default_factory=dict)   # khóa tên -> mọi pháp lý cùng tên (mỗi hồ sơ một pháp lý)
    legal_by_key: dict[str, str] = field(default_factory=dict)      # khóa tên -> mã tên pháp lý (chữ thường)
    record_refs: set[str] = field(default_factory=set)              # source_ref đã có
    records_per_name: dict[int, int] = field(default_factory=dict)  # id tên pháp lý -> số hồ sơ
    attributes: dict[str, dict] = field(default_factory=dict)       # mã tính chất -> {id, data_type, options: {label_key}}
    values: set[tuple[int, int]] = field(default_factory=set)       # (id mã, id tính chất) đã có giá trị


def _key(text: str | None) -> str:
    return normalize_name_key(text or "")


def load_snapshot(db: Session) -> DbSnapshot:
    s = DbSnapshot()
    for uid, code, name, symbol in db.execute(select(Unit.id, Unit.code, Unit.name, Unit.symbol)):
        for text in (name, code, symbol):
            if _key(text):
                s.units.setdefault(_key(text), uid)
    s.groups = {_key(n): i for i, n in db.execute(select(ItemGroup.id, ItemGroup.name))}
    s.brands = {c.lower(): i for i, c in db.execute(select(ProductBrand.id, ProductBrand.code))}
    for sid, code, name, proc, internal in db.execute(select(Supplier.id, Supplier.code, Supplier.name, Supplier.is_processor, Supplier.is_internal)):
        info = {"id": sid, "is_processor": bool(proc), "is_internal": bool(internal)}
        for text in (code, name):
            if _key(text):
                s.suppliers.setdefault(_key(text), info)
    for cid, code, name in db.execute(select(Company.id, Company.code, Company.name)):
        for text in (code, name):
            if _key(text):
                s.companies.setdefault(_key(text), cid)
    cols = (Product.id, Product.code, Product.name, Product.item_group_id, Product.stock_unit_id, Product.brand_id,
            Product.legal_name_id, Product.trade_name, Product.item_role, Product.biz_status, Product.design_status)
    for row in db.execute(select(*cols)):
        s.products[normalize_item_code(row.code)] = {
            "id": row.id, "name": row.name or "", "item_group_id": row.item_group_id, "stock_unit_id": row.stock_unit_id,
            "brand_id": row.brand_id, "legal_name_id": row.legal_name_id, "trade_name": row.trade_name or "",
            "item_role": row.item_role, "biz_status": row.biz_status, "design_status": row.design_status}
    for lid, code, name, category, ingredient in db.execute(
            select(LegalName.id, LegalName.code, LegalName.name, LegalName.category, LegalName.active_ingredient).order_by(LegalName.id)):
        s.legal_by_code[code.lower()] = {"id": lid, "category": category, "ingredient": ingredient or "", "name_key": _key(name)}
        s.legal_by_key.setdefault(_key(name), code.lower())
        s.legal_ids_by_key.setdefault(_key(name), []).append(lid)
    s.record_refs = {r for (r,) in db.execute(select(LegalRecord.source_ref).where(LegalRecord.source_ref.is_not(None)))}
    per_id = dict(db.execute(select(LegalRecord.legal_name_id, func.count()).group_by(LegalRecord.legal_name_id)).tuples().all())
    for ids in s.legal_ids_by_key.values():                   # số hồ sơ của MỌI pháp lý cùng tên, ghi vào id đầu
        s.records_per_name[ids[0]] = sum(per_id.get(i, 0) for i in ids)
    for aid, code, dtype in db.execute(select(Attribute.id, Attribute.code, Attribute.data_type)):
        s.attributes[code] = {"id": aid, "data_type": dtype, "options": set()}
    by_id = {a["id"]: a for a in s.attributes.values()}
    for attr_id, label_key in db.execute(select(AttributeOption.attribute_id, AttributeOption.label_key)):
        if attr_id in by_id:
            by_id[attr_id]["options"].add(label_key)
    s.values = {(sid, aid) for sid, aid in db.execute(select(AttributeValue.source_id, AttributeValue.attribute_id).where(AttributeValue.source_type == 1))}
    return s
