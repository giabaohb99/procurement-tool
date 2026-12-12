"""Dựng JSON trả về của cặp mã nhà cung cấp (duoc-CR-815): số truy vấn CỐ ĐỊNH, không tăng theo số dòng của trang.

Số kèm nhãn (R2): `status` + `status_label`, `stock_condition` + `stock_condition_label`. Hệ số: `lượng của mình (đơn vị tồn của mã)
= lượng bên họ x conversion_factor`. Cảnh báo (không lưu) chỉ tính ở chi tiết và câu trả của đường ghi.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc
from app.core.product_codes import STOCK_CONDITION_SET
from app.modules.catalog.model import Unit
from app.modules.labor_contract.lookup import user_names
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import ProductSupplierCode as Pair
from .unit_factor import collect_pair_warnings


def serialize_pairs(db: Session, pairs: list[Pair], *, with_warnings: bool = False) -> list[dict]:
    """Danh sách cặp kèm mã, tên, đơn vị, người duyệt: bốn truy vấn gom (cộng ba của cảnh báo khi cần)."""
    if not pairs:
        return []
    products = {r.id: r for r in db.execute(select(Product).where(Product.id.in_({p.product_id for p in pairs}))).scalars()}
    suppliers = {r.id: r for r in db.execute(select(Supplier).where(Supplier.id.in_({p.supplier_id for p in pairs}))).scalars()}
    unit_ids = {p.supplier_unit_id for p in pairs if p.supplier_unit_id} | {
        products[p.product_id].stock_unit_id for p in pairs if p.product_id in products and products[p.product_id].stock_unit_id}
    units = {r.id: r.name for r in db.execute(select(Unit.id, Unit.name).where(Unit.id.in_(unit_ids)))} if unit_ids else {}
    approvers = user_names(db, {p.approved_by for p in pairs if p.approved_by})
    warnings = collect_pair_warnings(db, pairs) if with_warnings else {}
    out = []
    for p in pairs:
        prod, sup = products.get(p.product_id), suppliers.get(p.supplier_id)
        item = {
            "id": p.id,
            "product_id": p.product_id, "product_code": prod.code if prod else "", "product_name": prod.name if prod else "",
            "stock_unit_id": prod.stock_unit_id if prod else None, "stock_unit_name": units.get(prod.stock_unit_id, "") if prod else "",
            "supplier_id": p.supplier_id, "supplier_code": sup.code if sup else "", "supplier_name": sup.name if sup else "",
            "supplier_item_code": p.supplier_item_code, "supplier_item_name": p.supplier_item_name,
            "supplier_unit_id": p.supplier_unit_id, "supplier_unit_name": units.get(p.supplier_unit_id, ""),
            "conversion_factor": p.conversion_factor,
            "stock_condition": p.stock_condition, "stock_condition_label": STOCK_CONDITION_SET.label_of(str(p.stock_condition)),
            "is_default": bool(p.is_default),
            "status": p.status, "status_label": sc.SUPPLIER_CODE_STATUS_SET.label_of(str(p.status)),
            "approved_at": p.approved_at, "approved_by": p.approved_by, "approved_by_name": approvers.get(p.approved_by, ""),
            "note": p.note, "created_at": p.created_at, "updated_at": p.updated_at,
        }
        if with_warnings:
            item["warnings"] = warnings.get(p.id, [])
        out.append(item)
    return out


def serialize_pair_detail(db: Session, pair: Pair) -> dict:
    """Một cặp kèm cảnh báo tính lúc đọc (lệch hệ số, mã trống đơn vị tồn, mã / nhà cung cấp đã ngưng)."""
    return serialize_pairs(db, [pair], with_warnings=True)[0]
