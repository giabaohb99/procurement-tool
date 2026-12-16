"""Xuất Excel danh sách cặp mã nhà cung cấp (B13, duoc-CR-824 BE-6): đúng bộ lọc và thứ tự của `GET /api/product-supplier-codes`, tối đa 5.000 dòng.

Ghi `tab_export_log` (entity `product_supplier_code`) kèm bộ lọc dạng chữ. Không có cảnh báo tính lúc đọc (chỉ dữ liệu cặp).
"""
from sqlalchemy.orm import Session

from app.core.export_xlsx import Col, check_row_limit
from app.modules.export_log.xlsx_log import finish_xlsx_export

from .list_service import sort_clauses
from .serializer import serialize_pairs

COLUMNS = [
    Col("supplier_code", "Mã nhà cung cấp", width=16), Col("supplier_name", "Nhà cung cấp", width=28),
    Col("supplier_item_code", "Mã bên họ", width=20), Col("supplier_item_name", "Tên bên họ", width=30),
    Col("product_code", "Mã của mình", width=18), Col("product_name", "Tên của mình", width=32),
    Col("supplier_unit_name", "Đơn vị bên họ", width=14), Col("stock_unit_name", "Đơn vị tồn", width=12),
    Col("conversion_factor", "Hệ số quy đổi", kind="decimal", width=14), Col("stock_condition_label", "Tình trạng hàng", width=16),
    Col("is_default", "Mặc định", kind="bool", width=10), Col("status_label", "Trạng thái", width=14),
    Col("approved_by_name", "Người duyệt", width=22), Col("approved_at", "Ngày duyệt", kind="datetime", width=18),
    Col("note", "Ghi chú", width=28),
]


def export_pairs(db: Session, user, query, sort_by: str | None, sort_dir: str | None, filters: dict):
    """`query` đã qua phạm vi `export` và bộ lọc (đã nối mã, nhà cung cấp). Quá 5.000 dòng thì 400; khóa xếp lạ là 422."""
    order = sort_clauses(sort_by, sort_dir)
    total = query.count()
    check_row_limit(total)
    rows = serialize_pairs(db, query.order_by(*order).all()) if total else []
    return finish_xlsx_export(db, user, "product_supplier_code", "ma-nha-cung-cap", COLUMNS, rows, "Ma nha cung cap", filters)
