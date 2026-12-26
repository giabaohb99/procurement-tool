"""Đường gọi màn Tiến độ sản xuất `/api/production-progress` (hop-dong-api 7.4). TỆP CỦA AGENT 3.

Quyền: `production_order.read` (phạm vi đơn) hoặc `production_request.read` (Kinh doanh: chỉ dòng thuộc yêu cầu trong
phạm vi của mình, plan mục 11). Xuất Excel cần `export` của một trong hai khóa, cùng bộ lọc với màn.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, get_perm_profile
from app.core.database import get_db
from app.core.export_xlsx import Col, check_row_limit, xlsx_response
from app.core.response import success

from . import progress_query
from .common import page_params, parse_int_list, sort_params

router = APIRouter(prefix="/api/production-progress", tags=["production_progress"])

EXPORT_LIMIT = 10_000

#  27 cột, đúng thứ tự của màn (phiếu kiểm M10-04).
EXPORT_COLUMNS = [
    Col("order_code", "Mã ĐHSX", width=14), Col("request_code", "Mã YCSX", width=14),
    Col("company_name", "Công ty", width=22), Col("brand_name", "Thương hiệu", width=16),
    Col("processor_name", "Nơi gia công", width=24), Col("owner_name", "Người phụ trách", width=20),
    Col("order_date", "Ngày đơn", "date", 12), Col("product_code", "Mã SP", width=14),
    Col("product_name", "Tên SP", width=30), Col("unit_name", "ĐVT", width=8),
    Col("qty_ordered", "SL đặt", "qty", 12), Col("status_label", "Tiến độ", width=22),
    Col("sent_date", "Ngày gửi NCC", "date", 12), Col("expected_date", "Dự kiến có hàng", "date", 12),
    Col("receipt_kind_label", "Loại phiếu", width=16), Col("stock_doc_code", "Số phiếu", width=14),
    Col("doc_date", "Ngày phiếu", "date", 12), Col("receipt_qty", "SL phiếu", "qty", 12),
    Col("lot_no", "Số lô", width=14), Col("lab_result_label", "Kết quả Lab", width=12),
    Col("invoice_no", "Số HĐ", width=14), Col("invoice_date", "Ngày HĐ", "date", 12),
    Col("line_qty_produced", "Đã SX", "qty", 12), Col("line_qty_received", "Đã nhận về", "qty", 12),
    Col("receive_state_label", "Tình trạng nhận", width=16), Col("warning_label", "Cảnh báo", width=10),
    Col("file_count", "Hồ sơ CT", "int", 9),
]


def _filters(q: str = Query("", max_length=100), company_id: int | None = None, processor_id: int | None = None,
             status: str | None = None, receive_state: str | None = None, date_field: str = "order_date",
             date_from: date | None = None, date_to: date | None = None) -> dict:
    if receive_state and receive_state not in progress_query.RECEIVE_STATES:
        raise HTTPException(400, "receive_state chỉ nhận none, partial, full")
    if date_field not in ("order_date", "doc_date"):
        raise HTTPException(400, "date_field chỉ nhận order_date hoặc doc_date")
    return {"q": q, "company_id": company_id, "processor_id": processor_id, "statuses": parse_int_list(status),
            "receive_state": receive_state or None, "date_field": date_field, "date_from": date_from, "date_to": date_to}


def _profile_for(db: Session, user, action: str) -> dict:
    """Hồ sơ quyền khi người xem có `action` trên đơn hoặc trên yêu cầu; không có cả hai thì 403."""
    profile = get_perm_profile(db, user)
    perms = profile["perms_union"]
    if not (perms.get("production_order", {}).get(action) or perms.get("production_request", {}).get(action)):
        raise HTTPException(403, "Bạn không có quyền xem Tiến độ sản xuất")
    return profile


@router.get("")
def list_progress(filters: dict = Depends(_filters), page: dict = Depends(page_params),
                  sort: tuple = Depends(sort_params), db: Session = Depends(get_db), user=Depends(get_current_user)):
    profile = _profile_for(db, user, "read")
    return success(progress_query.list_progress(db, user, profile, filters, page, sort))


@router.get("/export")
def export_progress(filters: dict = Depends(_filters), sort: tuple = Depends(sort_params),
                    db: Session = Depends(get_db), user=Depends(get_current_user)):
    profile = _profile_for(db, user, "export")
    check_row_limit(progress_query.count_rows(db, user, profile, filters), EXPORT_LIMIT)
    rows = progress_query.export_rows(db, user, profile, filters, sort, EXPORT_LIMIT)
    return xlsx_response("tien-do-san-xuat", EXPORT_COLUMNS, rows, "Tiến độ sản xuất")
