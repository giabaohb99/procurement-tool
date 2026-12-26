"""Đường gọi màn Tiến độ sản xuất `/api/production-progress` (hop-dong-api mục 7.4). Quyền `production_order.read`, phạm vi
theo khóa đơn."""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.export_xlsx import Col, check_row_limit, xlsx_response
from app.core.response import success
from app.core.scoping import apply_scope

from . import progress_query
from .common import page_params, parse_int_list, sort_params
from .model import ProductionOrder

ENTITY = "production_order"
router = APIRouter(prefix="/api/production-progress", tags=["production_progress"])


def _filters(q: str = Query(""), company_id: int | None = None, processor_id: int | None = None,
             status: str | None = None, receive_state: str | None = None, date_field: str = "order_date",
             date_from: date | None = None, date_to: date | None = None) -> dict:
    return {"q": q, "company_id": company_id, "processor_id": processor_id, "statuses": parse_int_list(status),
            "receive_state": receive_state, "date_field": date_field, "date_from": date_from, "date_to": date_to}


def _base(db: Session, user, action: str = "read"):
    return apply_scope(db.query(ProductionOrder), ProductionOrder, ENTITY, user, get_perm_profile(db, user), action)


@router.get("")
def list_progress(filters: dict = Depends(_filters), page: dict = Depends(page_params),
                  sort: tuple = Depends(sort_params), db: Session = Depends(get_db),
                  user=Depends(require(ENTITY, "read"))):
    return success(progress_query.list_progress(db, _base(db, user), filters, page, sort))


EXPORT_COLUMNS = [
    Col("order_code", "Số đơn", width=14), Col("request_code", "Số yêu cầu", width=14),
    Col("company_name", "Công ty", width=24), Col("brand_name", "Thương hiệu", width=16),
    Col("processor_name", "Nơi gia công", width=24), Col("owner_name", "Người phụ trách", width=20),
    Col("order_date", "Ngày đơn", "date", 12), Col("product_code", "Mã hàng", width=14),
    Col("product_name", "Tên hàng", width=28), Col("unit_name", "Đơn vị", width=10),
    Col("qty_ordered", "Số đặt", "qty", 12), Col("status_label", "Trạng thái", width=22),
    Col("sent_date", "Ngày gửi đơn NCC", "date", 14), Col("expected_date", "Ngày dự kiến có hàng", "date", 14),
    Col("receipt_kind_label", "Loại nhập", width=16), Col("stock_doc_code", "Số phiếu kho", width=14),
    Col("doc_date", "Ngày nhập", "date", 12), Col("receipt_qty", "Số lượng lần nhập", "qty", 14),
    Col("lot_no", "Số lô", width=12), Col("lab_result_label", "Kết quả Lab", width=14),
    Col("invoice_no", "Số hóa đơn", width=14), Col("invoice_date", "Ngày hóa đơn", "date", 12),
    Col("line_qty_produced", "Đã sản xuất", "qty", 12), Col("line_qty_received", "Đã nhận về", "qty", 12),
    Col("receive_state_label", "Tình trạng nhận", width=14), Col("warning_label", "Cảnh báo", width=10),
    Col("file_count", "Số tệp", "int", 8),
]


@router.get("/export")
def export_progress(filters: dict = Depends(_filters), db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "export"))):
    rows = progress_query.export_rows(db, _base(db, user, "export"), filters)
    check_row_limit(len(rows))
    return xlsx_response("tien-do-san-xuat", EXPORT_COLUMNS, rows, "Tiến độ sản xuất")
