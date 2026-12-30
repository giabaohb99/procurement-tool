"""Lịch sử mua hàng — 2 route (theo SP / theo NCC) dùng chung 1 service, mỗi route kèm một route `/filters` đổ ô lọc.

Tách 2 route để quyền đúng ngữ nghĩa: xem lịch sử ở màn Sản phẩm cần `product_purchase_history.read`,
ở màn NCC cần `supplier.read`. Không áp `apply_scope` — mọi user có quyền đọc đều thấy
toàn bộ lịch sử (đã chốt trong thiết kế: dữ liệu tham chiếu giá nội bộ), trừ người bị giới hạn loại hàng (duoc-CR-934).
"""
from datetime import date
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import scope_condition
from app.modules.product.model import Product

from . import list_filter_service, service
from .list_filter_service import HistoryFilter
from .schema import PurchaseHistoryOut

router = APIRouter(tags=["purchase_history"])


def read_history_filter(
    date_from: date | None = Query(None, description="Ngày đặt từ ngày này (gồm ngày đó), YYYY-MM-DD"),
    date_to: date | None = Query(None, description="Ngày đặt đến hết ngày này, YYYY-MM-DD"),
    partner_code: str = Query("", max_length=50, description="Mã NCC (lịch sử của mã) hoặc mã hàng (lịch sử của NCC)"),
    company_name: str = Query("", max_length=255, description="Đúng tên công ty đặt mua"),
    source: Literal["", "system", "legacy"] = Query("", description="system: có đơn trên hệ; legacy: nhập từ Excel"),
    sort_by: str = Query("", max_length=30, description="order_date (mặc định), po_code, partner, unit, qty_order, price, vat, amount, company_name, misa_code"),
    sort_dir: Literal["asc", "desc"] = Query("desc", description="asc hoặc desc"),
    qty_from: Decimal | None = Query(None, ge=0, max_digits=18, decimal_places=3, description="Số lượng từ số này (gồm số đó)"),
    qty_to: Decimal | None = Query(None, ge=0, max_digits=18, decimal_places=3, description="Số lượng đến số này (gồm số đó)"),
    qty_field: Literal["order", "received"] = Query("order", description="Khoảng số lượng tính theo SL đặt (order) hay SL nhận (received)"),
) -> HistoryFilter:
    """Gom ô lọc và thứ tự của bảng lịch sử từ địa chỉ; khoảng ngày hay khoảng số lượng ngược là 422."""
    filters = HistoryFilter(date_from, date_to, partner_code.strip(), company_name.strip(), source, sort_by, sort_dir,
                            qty_from, qty_to, qty_field)
    list_filter_service.validate_range(filters)
    return filters


def _payload(db: Session, total: int, items, show_supplier: bool = True) -> dict:
    """`hien_ncc=False` -> xóa tên/mã NCC khỏi payload (người xem không có quyền supplier.read)."""
    rows = [PurchaseHistoryOut.model_validate(i).model_dump() for i in items]
    service.attach_invoice_names(db, rows)
    list_filter_service.attach_misa_codes(db, rows)
    if not show_supplier:
        for r in rows:
            r["supplier_code"] = ""
            r["supplier_name"] = ""
    return {"total": total, "items": rows}


def _ensure_product_visible(db: Session, user, code: str) -> None:
    """404 khi người gọi bị giới hạn loại hàng (duoc-CR-934) mà mã không thuộc các loại đó. Không giới hạn thì mã nào cũng qua, kể cả mã
    cũ không còn trong danh mục."""
    cond = scope_condition(Product, "product_purchase_history", user, get_perm_profile(db, user))
    if cond is not None and db.query(Product.id).filter(Product.code == code, cond).first() is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")


@router.get("/api/products/{code}/purchase-history")
def product_purchase_history(
    code: str,
    search: str = Query("", description="Tìm gần đúng theo Mã PO / NCC / Tên SP / Công ty"),
    filters: HistoryFilter = Depends(read_history_filter),
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db),
    user=Depends(require("product_purchase_history", "read")),
):
    # Màn này chỉ đòi `product_purchase_history.read` (người YÊU CẦU cũng vào được để tham chiếu giá cũ),
    # nhưng NCC là thông tin riêng của khối thu mua -> ai không có `supplier.read` thì
    # không được thấy. Chặn ở BACKEND chứ không chỉ ẩn cột: ẩn ở giao diện thì gọi thẳng
    # API vẫn đọc được nguyên tên NCC.
    """Lịch sử mua của một mặt hàng; tìm, lọc, xếp theo NCC chỉ khi được xem NCC (không thì bỏ qua)."""
    _ensure_product_visible(db, user, code)
    show_supplier = user_has_permission(db, user, "supplier", "read")
    total, items = service.list_history(db, pg, product_code=code, search=search,
                                        search_by_supplier=show_supplier, filters=filters)
    return success(_payload(db, total, items, show_supplier))


@router.get("/api/suppliers/{code}/purchase-history")
def supplier_purchase_history(
    code: str,
    search: str = Query("", description="Tìm gần đúng theo Mã PO / NCC / Tên SP / Công ty"),
    filters: HistoryFilter = Depends(read_history_filter),
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db),
    user=Depends(require("supplier", "read")),
):
    """Lịch sử mua từ một nhà cung cấp."""
    total, items = service.list_history(db, pg, supplier_code=code, search=search, filters=filters)
    return success(_payload(db, total, items))


@router.get("/api/products/{code}/purchase-history/filters")
def product_purchase_history_filters(code: str, db: Session = Depends(get_db), user=Depends(require("product_purchase_history", "read"))):
    """Ô chọn của bộ lọc lịch sử mua một mặt hàng: nhà cung cấp (rỗng khi thiếu `supplier.read`) và công ty, kèm số lần mua."""
    _ensure_product_visible(db, user, code)
    show_supplier = user_has_permission(db, user, "supplier", "read")
    return success(list_filter_service.list_filter_options(db, product_code=code, show_supplier=show_supplier))


@router.get("/api/suppliers/{code}/purchase-history/filters")
def supplier_purchase_history_filters(code: str, db: Session = Depends(get_db), user=Depends(require("supplier", "read"))):
    """Ô chọn của bộ lọc lịch sử mua từ một nhà cung cấp: mặt hàng và công ty, kèm số lần mua."""
    return success(list_filter_service.list_filter_options(db, supplier_code=code))
