"""Dựng tệp Excel của một đường xuất theo bộ lọc và ghi `tab_export_log` (duoc-CR-824, dùng chung cho xuất định mức, mã nhà cung cấp, mã).

Theo khuôn `legal_name/export_service.py`: `file_id = 0` (không lưu tệp), bộ lọc ghi dạng chữ tối đa 2.000 ký tự. Người gọi tự kiểm quyền,
phạm vi và trần số dòng (`check_row_limit`) TRƯỚC khi dựng `rows`.
"""
from sqlalchemy.orm import Session

from app.core.export_xlsx import Col, response_filename, xlsx_response
from app.modules.export_log.model import ExportLog

SUMMARY_MAX = 2000


def filter_summary(filters: dict) -> str:
    """`khóa=giá trị; ...` bỏ giá trị trống, cắt ở 2.000 ký tự."""
    return "; ".join(f"{k}={v}" for k, v in filters.items() if v not in (None, "", []))[:SUMMARY_MAX]


def finish_xlsx_export(db: Session, user, entity: str, file_stem: str, columns: list[Col], rows: list[dict],
                       sheet_title: str, filters: dict):
    """Trả `Response` tệp .xlsx và ghi nhật ký xuất (commit)."""
    response = xlsx_response(file_stem, columns, rows, sheet_title)
    db.add(ExportLog(entity=entity, fmt="xlsx", row_count=len(rows), filename=response_filename(response),
                     file_size=len(response.body), file_id=0, filter_summary=filter_summary(filters),
                     created_by=user.id, updated_by=user.id))
    db.commit()
    return response
