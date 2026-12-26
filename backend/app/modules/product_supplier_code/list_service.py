"""Danh sách cặp mã nhà cung cấp (lõi báo cáo B13, duoc-CR-815): lọc, xếp TẠI MÁY CHỦ theo luật mục 8 của quy ước đặt tên.

Nhận `query` đã qua `apply_scope` (controller làm). Số truy vấn cố định bất kể số dòng của trang: đếm, trang, bốn truy vấn gom của
serializer. Xếp: ô trống xuống cuối cả hai chiều, khóa phụ `id` (`core/sort_order.py`); `status` xếp theo số (1 chờ duyệt, 2 đã duyệt,
3 ngưng chính là dòng đời). Khóa xếp lạ là 422 (không âm thầm bỏ qua như `apply_sort`). Mặc định: mã nhà cung cấp rồi mã bên họ.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.product.item_role_filter import build_search_condition
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import ProductSupplierCode as Pair
from .serializer import serialize_pairs

SORT_KEYS = {"supplier_code": Supplier.code, "supplier_item_code": Pair.supplier_item_code,
             "supplier_item_name": Pair.supplier_item_name, "product_code": Product.code, "stock_condition": Pair.stock_condition,
             "status": Pair.status, "conversion_factor": Pair.conversion_factor, "updated_at": Pair.updated_at}
MIN_SEARCH_CHARS = 2


def sort_clauses(sort_by: str | None, sort_dir: str | None) -> list:
    """ORDER BY theo khóa; trống thì mã nhà cung cấp rồi mã bên họ, tăng dần. Khóa lạ, chiều lạ là 422."""
    direction = (sort_dir or "asc").lower()
    if direction not in ("asc", "desc"):
        raise HTTPException(422, "sort_dir phải là asc hoặc desc")
    key = (sort_by or "").strip() or "supplier_code"
    if key not in SORT_KEYS:
        raise HTTPException(422, "Khóa xếp không hợp lệ: " + ", ".join(sorted(SORT_KEYS)))
    order = build_blank_last_order(SORT_KEYS[key], direction)
    if key == "supplier_code":
        order += build_blank_last_order(Pair.supplier_item_code, direction)
    return with_stable_tiebreak(order, Pair.id)


def _prefix(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def apply_filters(query, *, supplier_id=None, product_id=None, supplier_item_code: str = "", q: str = "", conditions=None, statuses=None):
    """Nối mã và nhà cung cấp rồi lọc. Chữ tìm dưới 2 ký tự bỏ qua; `%`, `_` trong chữ tìm được thoát."""
    query = query.join(Product, Product.id == Pair.product_id).join(Supplier, Supplier.id == Pair.supplier_id)
    if supplier_id is not None:
        query = query.filter(Pair.supplier_id == supplier_id)
    if product_id is not None:
        query = query.filter(Pair.product_id == product_id)
    code = (supplier_item_code or "").strip()
    if len(code) >= MIN_SEARCH_CHARS:
        query = query.filter(Pair.supplier_item_code.like(_prefix(code), escape="\\"))
    text = (q or "").strip()
    if len(text) >= MIN_SEARCH_CHARS:
        #  Cùng cách tìm với màn Sản phẩm: chữ nằm giữa tên cũng ra, không cần dấu (duoc-CR-917; trước đây chỉ dò đầu mã, đầu tên).
        query = query.filter(build_search_condition(text))
    if conditions:
        query = query.filter(Pair.stock_condition.in_(conditions))
    if statuses:
        query = query.filter(Pair.status.in_(statuses))
    return query


def list_pairs(db: Session, query, sort_by: str | None, sort_dir: str | None, offset: int, limit: int) -> dict:
    """`{total, items}` của trang. `query` là truy vấn cặp đã lọc phạm vi và bộ lọc (đã nối mã, nhà cung cấp)."""
    order = sort_clauses(sort_by, sort_dir)
    total = query.count()
    rows = query.order_by(*order).offset(offset).limit(limit).all()
    return {"total": total, "items": serialize_pairs(db, rows)}
