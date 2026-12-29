"""Đường gọi Yêu cầu sản xuất `/api/production-requests` (hop-dong-api.md mục 5). Controller chỉ nhận, gác, gọi, trả."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, require_any, user_has_permission
from app.core.database import get_db
from app.core.export_xlsx import Col, check_row_limit, parse_ids, xlsx_response
from app.core.production_codes import ProductionRequestStatus
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import request_query, request_service
from .common import FieldErrors, employee_of_user, page_params, parse_int_list, sort_params
from .model import ProductionRequest, ProductionRequestLine
from .recompute import waiting_qty
from .request_approval_bridge import ENTITY, request_for_approver
from .schema import FreshIn, ReasonIn, RequestIn

#  Trần xuất một lần, cùng mức với Tiến độ sản xuất (hợp đồng 7.6, đo của Agent 3).
EXPORT_LIMIT = 10_000

router = APIRouter(prefix="/api/production-requests", tags=["production_request"])


def _filters(q: str = Query(""), company_id: int | None = None, brand_id: int | None = None,
             requester_id: int | None = None, date_from: date | None = None, date_to: date | None = None,
             blocked: int = 0) -> dict:
    return {"q": q, "company_id": company_id, "brand_id": brand_id, "requester_id": requester_id,
            "date_from": date_from, "date_to": date_to, "blocked": bool(blocked)}


def _base(db: Session, user, action: str = "read"):
    return apply_scope(db.query(ProductionRequest), ProductionRequest, ENTITY, user, get_perm_profile(db, user), action)


def _scoped(db: Session, rid: int, user, action: str) -> ProductionRequest:
    req = get_scoped(db, ProductionRequest, ENTITY, rid, user, get_perm_profile(db, user), action)
    if req is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu sản xuất")
    return req


def _readable(db: Session, rid: int, user) -> ProductionRequest:
    """Trong phạm vi xem, hoặc đang được giao duyệt yêu cầu này (như Duyệt dấu)."""
    req = get_scoped(db, ProductionRequest, ENTITY, rid, user, get_perm_profile(db, user), "read")
    if req is None:
        req = request_for_approver(db, rid, user)
    if req is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu sản xuất")
    return req


def _in_scope(db: Session, req: ProductionRequest, user, action: str) -> bool:
    return user_has_permission(db, user, ENTITY, action) and get_scoped(
        db, ProductionRequest, ENTITY, req.id, user, get_perm_profile(db, user), action) is not None


def _actions(db: Session, req: ProductionRequest, user, lines: list[ProductionRequestLine]) -> dict:
    """Nút trên trang chi tiết. Chỉ hỏi phạm vi (một câu mỗi lần) khi trạng thái cho phép việc đó."""
    from app.modules.approval.pending_reader import is_pending_approver

    approver = req.status == ProductionRequestStatus.PENDING and is_pending_approver(db, ENTITY, req.id, user)
    can_write = req.status in request_service.EDITABLE_STATUSES and _in_scope(db, req, user, "write")
    return {
        "can_edit": can_write,
        "can_submit": can_write,
        "can_cancel": (req.status in request_service.CANCELLABLE_STATUSES and request_service.nothing_ordered(lines)
                       and _in_scope(db, req, user, "cancel")),
        "can_approve": approver,
        "can_return": approver,
        #  Plan điều 71: Trưởng phòng KD (`approve` trong phạm vi) trả lại yêu cầu đã duyệt, chưa có đơn chưa hủy.
        "can_return_approved": (req.status == ProductionRequestStatus.APPROVED
                                and _in_scope(db, req, user, "approve")
                                and not request_service.live_order_codes(db, req.id)),
        "can_copy": user_has_permission(db, user, ENTITY, "create"),   # plan điều 58
        "can_create_order": (any(waiting_qty(ln) > 0 and ln.is_open for ln in lines)
                             and user_has_permission(db, user, "production_order", "create")),
    }


def _detail(db: Session, req: ProductionRequest, user, warnings: list | None = None) -> dict:
    out = request_query.detail(db, req, lambda lines: _actions(db, req, user, lines),
                               can_open_order=_can_open_order(db, user))
    if warnings is not None:
        out["warnings"] = warnings
    return out


def _can_open_order(db: Session, user) -> bool:
    return user_has_permission(db, user, "production_order", "read")


@router.get("")
def list_requests(filters: dict = Depends(_filters), status: str | None = None, page: dict = Depends(page_params),
                  sort: tuple = Depends(sort_params), db: Session = Depends(get_db),
                  user=Depends(require(ENTITY, "read"))):
    out = request_query.list_requests(db, _base(db, user), filters, parse_int_list(status), page, sort)
    out["can_copy"] = user_has_permission(db, user, ENTITY, "create")   # plan điều 58: nút Nhân bản ở danh sách
    return success(out)


EXPORT_COLUMNS = [
    Col("code", "Số yêu cầu", width=14), Col("request_date", "Ngày lập", "date", 12),
    Col("company_name", "Công ty", width=28), Col("brand_name", "Thương hiệu", width=18),
    Col("status_label", "Trạng thái", width=20), Col("requester_name", "Người lập", width=22),
    Col("product_code", "Mã hàng", width=14), Col("request_kind_label", "Loại yêu cầu", width=12),
    Col("pack_size", "Quy cách thùng", "int", 10),
    Col("qty_carton", "SL (thùng)", "qty", 12), Col("qty", "SL (chai, gói)", "qty", 14),
    Col("need_date", "Ngày yêu cầu sẵn kho", "date", 14), Col("line_expected_date", "Dự kiến có hàng", "date", 14),
    Col("wish_processor_name", "NCC đề xuất", width=24),
    Col("qty_ordered", "Đã lên đơn", "qty", 12), Col("qty_received", "Đã nhận về", "qty", 12),
    Col("received_pct", "Đã nhận về (%) của yêu cầu", "percent", 12),
]


@router.get("/export")
def export_requests(filters: dict = Depends(_filters), status: str | None = None, ids: str | None = None,
                    db: Session = Depends(get_db), user=Depends(require(ENTITY, "export"))):
    rows = request_query.export_rows(db, _base(db, user, "export"), filters, parse_int_list(status), parse_ids(ids))
    check_row_limit(len(rows), EXPORT_LIMIT)
    return xlsx_response("yeu-cau-san-xuat", EXPORT_COLUMNS, rows, "Yêu cầu sản xuất")


@router.get("/meta/approver-preview")
def approver_preview(company_id: int, department_id: int | None = None, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "create"))):
    """Người hoặc nhóm sẽ nhận việc duyệt nếu gửi ngay (ô *Người duyệt* trên trang lập)."""
    from app.modules.approval.preview_service import preview_flow

    employee = employee_of_user(db, user)
    subject = {"id": 0, "company_id": company_id,
               "department_id": department_id or (employee.department_id if employee else 0) or 0,
               "requester_id": employee.id if employee else 0, "requester_employee_id": employee.id if employee else 0,
               "brand_id": 0}
    return success(preview_flow(db, ENTITY, subject, employee.id if employee else None))


@router.get("/meta/companies")
def meta_companies(request_id: int | None = None, db: Session = Depends(get_db),
                   user=Depends(require(ENTITY, "read"))):
    """Ô Công ty: đúng danh sách máy chủ nhận khi lưu (plan điều 42). Trang lập: cần quyền lập. Trang sửa: gửi `request_id`,
    cần quyền sửa yêu cầu đó (người sửa được mà không lập được vẫn có danh sách)."""
    if request_id:
        return success(request_service.allowed_companies(db, user, _scoped(db, request_id, user, "write")))
    if not user_has_permission(db, user, ENTITY, "create"):
        raise HTTPException(403, "Bạn không có quyền lập yêu cầu sản xuất")
    return success(request_service.allowed_companies(db, user))


@router.get("/meta/pack-sizes")
def meta_pack_sizes(product_ids: str = Query(""), db: Session = Depends(get_db),
                    user=Depends(require_any((ENTITY, "create"), ("production_order", "create"),
                                             ("production_order", "write")))):
    """Quy cách thùng điền sẵn khi chọn mã ở popup dòng; mã chưa có quy cách trả 0. Dùng chung cho trang tạo / sửa Đơn hàng
    sản xuất (rà Agent 4 trên dev: Chuyên viên nhận 403). Chỉ trả quy cách theo mã, không dữ liệu nào của yêu cầu."""
    return success(request_query.suggested_pack_sizes(db, parse_int_list(product_ids)))


@router.get("/meta/bom-lookup")
def meta_bom_lookup(q: str = Query("", max_length=100), product_id: int | None = None, db: Session = Depends(get_db),
                    user=Depends(require_any((ENTITY, "create"), (ENTITY, "write")))):
    """Ô *Mã BDM BTP* ở dòng yêu cầu (plan điều 61 L07, hợp đồng 0.9 mục 5.7): gợi ý mã bảng định mức, tối đa 20 mục. Kinh doanh
    không có `production_order.read` nên không gọi được `production-orders/meta/dept-lookup`; dùng chung hàm của khung bộ phận.
    Chỉ trả mã bảng và mã hàng, không lộ nội dung định mức. Mã chưa có vẫn gõ tay được (máy chỉ nhắc ở màn)."""
    from .dept_service import dept_lookup

    return success(dept_lookup(db, user, "bom", q, product_id))


@router.get("/meta/requesters")
def meta_requesters(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Ô lọc *Người lập*: những người đã lập yêu cầu trong phạm vi người xem (Kinh doanh không có quyền đọc nhân sự)."""
    return success(request_query.meta_requesters(db, _base(db, user)))


@router.get("/{rid}")
def get_request(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(_detail(db, _readable(db, rid, user), user))


@router.get("/{rid}/orders")
def get_linked_orders(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(request_query.linked_orders(db, _readable(db, rid, user), _can_open_order(db, user)))


@router.get("/{rid}/receipts")
def get_linked_receipts(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(request_query.linked_receipts(db, _readable(db, rid, user), _can_open_order(db, user)))


@router.post("")
def create_request(data: RequestIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    try:
        req, warnings = request_service.save_request(db, None, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_detail(db, req, user, warnings), f"Đã lưu yêu cầu {req.code}")


@router.post("/{rid}/copy", status_code=201)
def copy_request(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Nhân bản (plan điều 58, hợp đồng 8.5): bản gốc phải xem được theo phạm vi người bấm, không thì 404."""
    src = _readable(db, rid, user)
    try:
        new = request_service.copy_request(db, src, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": new.id, "code": new.code}, f"Đã nhân bản thành yêu cầu nháp {new.code}", 201)


@router.put("/{rid}")
def update_request(rid: int, data: RequestIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    req = _scoped(db, rid, user, "write")
    try:
        req, warnings = request_service.save_request(db, req, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_detail(db, req, user, warnings), f"Đã lưu yêu cầu {req.code}")


@router.post("/{rid}/submit")
def submit_request(rid: int, data: FreshIn | None = None, db: Session = Depends(get_db),
                   user=Depends(require(ENTITY, "write"))):
    req = _scoped(db, rid, user, "write")
    try:
        warnings = request_service.submit_request(db, req, user, data.content_version if data else None)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    db.refresh(req)
    message = "Chưa gửi được yêu cầu" if warnings else f"Đã gửi duyệt yêu cầu {req.code}"
    return success(_detail(db, req, user, warnings), message)


@router.post("/{rid}/return-approved")
def return_approved_request(rid: int, data: ReasonIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "approve"))):
    """Trả lại yêu cầu đã duyệt, chưa lên đơn để người lập sửa (plan điều 71, hợp đồng 5.6)."""
    req = _scoped(db, rid, user, "approve")
    try:
        request_service.return_approved(db, req, data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    db.refresh(req)
    return success(_detail(db, req, user), f"Đã trả lại yêu cầu {req.code}")


@router.post("/{rid}/cancel")
def cancel_request(rid: int, data: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "cancel"))):
    req = _scoped(db, rid, user, "cancel")
    try:
        request_service.cancel_request(db, req, data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    db.refresh(req)
    return success(_detail(db, req, user), f"Đã hủy yêu cầu {req.code}")
