"""Giá của từng dòng thuộc đơn mua hàng nào, của nhà cung cấp nào (duoc-CR-877): tra số đơn, tên nhà cung cấp và che theo quyền."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.scoping import apply_scope
from app.modules.purchase_order.model import PurchaseOrder
from app.modules.supplier.model import Supplier

from .cost_types import BomCost


def attach_price_sources(db: Session, user, profile: dict, cost: BomCost) -> None:
    """Điền số đơn và tên nhà cung cấp vào các dòng, tối đa 2 truy vấn.

    Số đơn chỉ hiện khi người xem mở được chính đơn đó (`purchase_order.read` và đúng phạm vi); nhà cung cấp chỉ hiện khi có `supplier.read`.
    """
    doc_ids = {ln.price_doc_id for ln in cost.lines if ln.price_doc_id}
    codes: dict[int, str] = {}
    if doc_ids and user_has_permission(db, user, "purchase_order", "read"):
        query = db.query(PurchaseOrder.id, PurchaseOrder.code).filter(PurchaseOrder.id.in_(doc_ids))
        codes = dict(apply_scope(query, PurchaseOrder, "purchase_order", user, profile).tuples().all())
    show_supplier = user_has_permission(db, user, "supplier", "read")
    names: dict[str, str] = {}
    unnamed = {ln.price_supplier for ln in cost.lines if ln.price_supplier and not ln.price_supplier_name}
    if show_supplier and unnamed:
        names = dict(db.execute(select(Supplier.code, Supplier.name).where(Supplier.code.in_(unnamed))).tuples().all())
    for ln in cost.lines:
        ln.price_doc_code = codes.get(ln.price_doc_id) or ""
        if not ln.price_doc_code:
            ln.price_doc_id = 0
        if show_supplier:
            ln.price_supplier_name = ln.price_supplier_name or names.get(ln.price_supplier, "")
        else:
            ln.price_supplier = ln.price_supplier_name = ""
