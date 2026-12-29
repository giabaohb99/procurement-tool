"""Xuất Excel danh sách tên pháp lý (B10, duoc-CR-816, quyết 7): đúng bộ lọc, thứ tự của `GET /api/legal-names`, tối đa 5.000 dòng.

Ghi `tab_export_log` theo khuôn `usage_profile/list_export.py` (`file_id = 0`: không lưu tệp). Bộ lọc ghi dạng chữ, tối đa 2.000 ký tự.
"""
from sqlalchemy.orm import Session

from app.core.export_xlsx import Col, check_row_limit, response_filename, xlsx_response
from app.modules.export_log.model import ExportLog

from .serializer import serialize_names

ENTITY = "legal_name"
SUMMARY_MAX = 2000
COLUMNS = [
    Col("code", "Mã", width=18), Col("name", "Tên pháp lý", width=40), Col("category_label", "Loại", width=18),
    Col("active_ingredient", "Hoạt chất", width=30), Col("lessee_names", "Bên được dùng tên", width=36), Col("record_count", "Số hồ sơ", kind="int", width=12),
    Col("product_count", "Số mã đang gắn", kind="int", width=16), Col("is_active", "Đang dùng", kind="bool", width=12),
    Col("note", "Ghi chú", width=36),
]


def export_legal_names(db: Session, user, query, filters: dict):
    """`query` đã qua phạm vi, bộ lọc và thứ tự của danh sách. Quá 5.000 dòng thì 400 (hãy thu hẹp bộ lọc)."""
    total = query.count()
    check_row_limit(total)
    rows = serialize_names(db, query.all()) if total else []
    response = xlsx_response("ten-phap-ly", COLUMNS, rows, "Ten phap ly")
    summary = "; ".join(f"{k}={v}" for k, v in filters.items() if v not in (None, ""))[:SUMMARY_MAX]
    db.add(ExportLog(entity=ENTITY, fmt="xlsx", row_count=len(rows), filename=response_filename(response), file_size=len(response.body),
                     file_id=0, filter_summary=summary, created_by=user.id, updated_by=user.id))
    db.commit()
    return response
