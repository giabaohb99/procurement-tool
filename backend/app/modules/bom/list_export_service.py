"""Xuất Excel danh sách bản định mức (B05, duoc-CR-824 BE-5): đúng bộ lọc và thứ tự của `GET /api/boms`, tối đa 5.000 dòng.

Chỉ đầu phiếu (số dòng, số dòng chưa có mã), KHÔNG xuất dòng công thức nên không ghi dấu *Xem công thức*. Ghi `tab_export_log`
(entity `bom`, cùng khóa với xuất một bản) kèm bộ lọc dạng chữ.
"""
from sqlalchemy.orm import Session

from app.core.audit import resolve_actor
from app.core.export_xlsx import Col, check_row_limit
from app.modules.export_log.xlsx_log import finish_xlsx_export

from .formula_access import can_read_formula
from .list_service import list_boms

COLUMNS = [
    Col("code", "Mã định mức", width=22), Col("product_code", "Mã sản phẩm", width=18), Col("product_name", "Tên sản phẩm", width=32),
    Col("version_no", "Phiên bản", kind="int", width=10), Col("status_label", "Trạng thái", width=14),
    Col("is_default", "Mặc định", kind="bool", width=10), Col("processor_name", "Nơi làm", width=24),
    Col("purpose_label", "Mục đích", width=12), Col("company_name", "Công ty (bản thuế)", width=24),
    Col("carton_qty", "Quy cách thùng", kind="qty", width=14), Col("box_qty", "Quy cách hộp", kind="qty", width=14),
    Col("line_count", "Số dòng", kind="int", width=10), Col("unnamed_line_count", "Số dòng chưa có mã", kind="int", width=16),
    Col("valid_from", "Hiệu lực từ", kind="date", width=14), Col("valid_to", "Hiệu lực đến", kind="date", width=14),
    Col("updated_by_name", "Người sửa", width=22), Col("updated_at", "Ngày sửa", kind="datetime", width=18),
]


def export_boms(db: Session, user, query, sort_by: str | None, sort_dir: str | None, filters: dict):
    """`query` đã qua phạm vi `export` và bộ lọc. Quá 5.000 dòng thì 400 (hãy thu hẹp bộ lọc); khóa xếp lạ là 422."""
    total = query.count()
    check_row_limit(total)
    rows = list_boms(db, query, sort_by, sort_dir, 0, max(total, 1), with_usage=False, with_formula=can_read_formula(db, user))["items"] if total else []
    names = {uid: resolve_actor(db, uid) for uid in {r["updated_by"] for r in rows if r["updated_by"]}}
    for r in rows:
        r["updated_by_name"] = names.get(r["updated_by"], "")
    return finish_xlsx_export(db, user, "bom", "dinh-muc-danh-sach", COLUMNS, rows, "Dinh muc", filters)
