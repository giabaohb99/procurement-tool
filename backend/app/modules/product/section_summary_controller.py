"""Đường số tóm tắt của trang mã (duoc-CR-897). Tách khỏi `controller.py` để tệp đó không dài thêm."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped, scope_condition
from app.modules.bom.formula_access import can_read_formula, combine_bom_conditions, visible_bom_condition
from app.modules.bom.model import Bom
from app.modules.product_supplier_code.model import ProductSupplierCode

from .model import Product
from .section_summary_service import build_section_summary

router = APIRouter(prefix="/api/products", tags=["product"])
TAB_KEYS = ("bom", "bom_where_used", "product_purchase_history", "product_supplier_code", "product_file")


@router.get("/{pid}/section-summary")
def get_product_section_summary(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Số tóm tắt trên các thẻ của trang mã: bản định mức, nơi dùng, lần mua, cặp mã nhà cung cấp, tệp đính kèm.

    Quyền `product.read`. Mỗi số ứng với một thẻ, thiếu quyền của thẻ nào thì số đó là null (`TAB_KEYS`). Đếm trong phạm vi người xem, chỉ trả số nên không ghi dấu *Xem công thức*. Mã không có hoặc ngoài phạm vi là 404.
    """
    profile = get_perm_profile(db, user)
    product = get_scoped(db, Product, "product", pid, user, profile, "read")
    if product is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    can_read = {key: user_has_permission(db, user, key, "read") for key in TAB_KEYS}
    can_read["bom_formula"] = can_read_formula(db, user)
    pair_query = None
    if can_read["product_supplier_code"]:
        pair_query = apply_scope(db.query(ProductSupplierCode).filter(ProductSupplierCode.product_id == pid), ProductSupplierCode,
                                 "product_supplier_code", user, profile, "read")
    shown = visible_bom_condition(db, user)
    bom_scope, used_scope = (combine_bom_conditions(scope_condition(Bom, key, user, profile, "read"), shown) for key in ("bom", "bom_where_used"))
    return success(build_section_summary(db, product, can_read=can_read, pair_query=pair_query, bom_scope=bom_scope, used_scope=used_scope))
