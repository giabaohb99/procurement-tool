"""Đường số tóm tắt của trang mã (duoc-CR-897). Tách khỏi `controller.py` để tệp đó không dài thêm."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped, scope_condition
from app.modules.bom.model import Bom
from app.modules.product_supplier_code.model import ProductSupplierCode
from app.modules.product_supplier_code.scope import pick_read_entity

from .model import Product
from .section_summary_service import build_section_summary

router = APIRouter(prefix="/api/products", tags=["product"])


@router.get("/{pid}/section-summary")
def get_product_section_summary(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Số tóm tắt trên các thẻ của trang mã: bản định mức, nơi dùng, lần mua, cặp mã nhà cung cấp, tệp đính kèm.

    Quyền `product.read`. `boms` và `where_used` là null khi thiếu `bom.read`; `supplier_codes` là null khi thiếu cả `bom.read` lẫn
    `supplier.read`. Đếm trong phạm vi người xem, chỉ trả số nên không ghi dấu *Xem công thức*. Mã không có hoặc ngoài phạm vi là 404.
    """
    profile = get_perm_profile(db, user)
    product = get_scoped(db, Product, "product", pid, user, profile, "read")
    if product is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    can_read_bom = user_has_permission(db, user, "bom", "read")
    pair_query = None
    if can_read_bom or user_has_permission(db, user, "supplier", "read"):
        pair_query = apply_scope(db.query(ProductSupplierCode).filter(ProductSupplierCode.product_id == pid), ProductSupplierCode,
                                 pick_read_entity(db, user), user, profile, "read")
    return success(build_section_summary(db, product, can_read_bom=can_read_bom, pair_query=pair_query,
                                         bom_scope=scope_condition(Bom, "bom", user, profile, "read") if can_read_bom else None))
