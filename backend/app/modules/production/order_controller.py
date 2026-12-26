"""Đường gọi Đơn hàng sản xuất `/api/production-orders` (hop-dong-api.md mục 6). Controller chỉ nhận, gác, gọi, trả.

Đường tĩnh (`/waiting-lines`, `/meta/...`, `/prefill`, `/export`) khai TRƯỚC `/{oid}`: đường có tham số nuốt mọi chuỗi.
Quyền theo mục 3.1: `create`/`write` lập, sửa, tách, gửi duyệt; `approve` đổi trạng thái tay, trả về tự động, bỏ phần còn lại;
`cancel` hủy đơn, mở lại đơn đã đóng, hoàn lại phần đã bỏ, đổi trạng thái đơn đã hủy.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.export_xlsx import Col, check_row_limit, parse_ids, xlsx_response
from app.core.production_codes import ProductionApprovalState, ProductionOrderStatus
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped, scope_condition

from . import order_query, order_service
from .common import FieldErrors, employee_of_user, page_params, parse_int_list, sort_params
from .model import ProductionOrder, ProductionOrderLine, ProductionRequest, ProductionRequestLine
from .order_approval_bridge import ENTITY, order_for_approver
from .schema import (OrderCloseIn, OrderDatesIn, OrderIn, OrderLineIn, OrderLinePatchIn, OrderPatchIn, OrderSplitIn,
                     OrderStatusIn, ReasonIn)

router = APIRouter(prefix="/api/production-orders", tags=["production_order"])


def _filters(q: str = Query(""), processor_id: int | None = None, warning: str | None = None,
             owner_id: int | None = None, date_from: date | None = None, date_to: date | None = None,
             approving: int = 0, manual: int = 0, my_approval: int = 0, company_id: int | None = None) -> dict:
    return {"q": q, "processor_id": processor_id, "warning": warning, "owner_id": owner_id, "date_from": date_from,
            "date_to": date_to, "approving": bool(approving), "manual": bool(manual), "company_id": company_id,
            "my_approval": bool(my_approval)}


def _resolve_filters(db: Session, user, filters: dict) -> dict:
    out = dict(filters)
    mine = out.pop("my_approval")
    if mine:
        employee = employee_of_user(db, user)
        out["my_approval_employee"] = employee.id if employee else 0
    return out


def _base(db: Session, user, action: str = "read"):
    return apply_scope(db.query(ProductionOrder), ProductionOrder, ENTITY, user, get_perm_profile(db, user), action)


def _scoped(db: Session, oid: int, user, action: str) -> ProductionOrder:
    order = get_scoped(db, ProductionOrder, ENTITY, oid, user, get_perm_profile(db, user), action)
    if order is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng sản xuất")
    return order


def _readable(db: Session, oid: int, user) -> ProductionOrder:
    """Trong phạm vi xem, hoặc đang được giao duyệt đơn này (bảy bộ phận duyệt thường nằm ngoài phạm vi)."""
    order = get_scoped(db, ProductionOrder, ENTITY, oid, user, get_perm_profile(db, user), "read")
    if order is None:
        order = order_for_approver(db, oid, user)
    if order is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng sản xuất")
    return order


def _line_of(db: Session, order: ProductionOrder, line_id: int) -> ProductionOrderLine:
    """Dòng thuộc đúng đơn đã qua phạm vi."""
    line = (db.query(ProductionOrderLine)
            .filter(ProductionOrderLine.id == line_id, ProductionOrderLine.order_id == order.id).first())
    if line is None:
        raise HTTPException(404, "Không tìm thấy dòng đơn")
    return line


def _can(db: Session, order: ProductionOrder, user, action: str) -> bool:
    return _scope_flags(db, order, user, (action,))[action]


def _scope_flags(db: Session, order: ProductionOrder, user, actions: tuple[str, ...]) -> dict[str, bool]:
    """Người xem có khóa và đơn nằm trong phạm vi của từng hành động: một câu cho mọi hành động (mỗi điều kiện phạm vi
    là một cột đúng / sai của cùng một dòng)."""
    from sqlalchemy import case, literal

    profile = get_perm_profile(db, user)
    out = dict.fromkeys(actions, False)
    wanted = [a for a in actions if user_has_permission(db, user, ENTITY, a)]
    if not wanted:
        return out
    columns = []
    for action in wanted:
        cond = scope_condition(ProductionOrder, ENTITY, user, profile, action)
        columns.append(literal(1) if cond is None else case((cond, 1), else_=0))
    row = db.query(*columns).filter(ProductionOrder.id == order.id, ProductionOrder.is_deleted.is_(False)).first()
    if row is not None:
        out.update({a: bool(v) for a, v in zip(wanted, row)})
    return out


def _actions(db: Session, order: ProductionOrder, user, lines: list[ProductionOrderLine]) -> dict:
    """Khối nút mục 3.3. Chỉ hỏi phạm vi cho hành động người xem có khóa."""
    from app.modules.approval.pending_reader import is_pending_approver

    closed = order_service.is_closed(order)
    cancelled = order.status == int(ProductionOrderStatus.CANCELLED)
    flags = _scope_flags(db, order, user, ("write", "approve", "cancel"))
    can_write, can_approve_perm, can_cancel_perm = flags["write"], flags["approve"], flags["cancel"]
    approver = (order.approval_state == int(ProductionApprovalState.APPROVING)
                and is_pending_approver(db, ENTITY, order.id, user))
    split_reason = order_service.split_disabled_reason(order, len(lines))
    return {
        "can_edit": can_write and order_service.can_edit_whole(order),
        "can_submit": can_write and order_service.can_edit_whole(order) and bool(lines),
        "can_cancel": can_cancel_perm and not closed,
        "can_approve": approver, "can_return": approver,
        "can_split": can_write and not split_reason, "split_disabled_reason": split_reason,
        "can_close": can_write and order_service.can_close(order, lines),
        "can_reopen": can_cancel_perm and order.closed_at is not None,
        "can_change_status": (can_approve_perm and order.closed_at is None
                              and (not cancelled or can_cancel_perm)),
        "can_set_cancelled": can_cancel_perm and not closed,
        "can_edit_sent_date": (can_write and not closed
                               and order.approval_state == int(ProductionApprovalState.APPROVED)),
        #  Ngày đủ NVL và ngày dự kiến có hàng chỉ mở khi đã có ngày gửi đơn (phiếu M7-07).
        "can_edit_dates": can_write and not closed and order.sent_date is not None,
        "can_edit_texts": can_write,
        "can_edit_price": user_has_permission(db, user, "production_price", "write"),
        "can_upload": can_write,
        "can_create_order": user_has_permission(db, user, ENTITY, "create"),
    }


def _detail(db: Session, order: ProductionOrder, user, **extra) -> dict:
    out = order_query.detail(db, order, lambda lines: _actions(db, order, user, lines))
    out.update(extra)
    return out


def _short(db: Session, order: ProductionOrder, user, status_changed: dict | None, warnings: list | None = None) -> dict:
    """Ra của các đường sửa nhanh: gói chính kèm `status_changed` để màn báo trạng thái mới."""
    db.refresh(order)
    out = _detail(db, order, user, status_changed=status_changed)
    if warnings is not None:
        out["warnings"] = warnings
    return out


def _waiting_base(db: Session, user, **kw):
    """Dòng chờ lên đơn trong phạm vi công ty của khóa `production_order.create` (cột công ty của yêu cầu)."""
    if not user_has_permission(db, user, ENTITY, "create"):
        return None
    cond = scope_condition(ProductionRequest, ENTITY, user, get_perm_profile(db, user), "create")
    query = order_query.waiting_query(db, **kw)
    return query if cond is None else query.filter(cond)


def _request_line(db: Session, user, line_id: int) -> ProductionRequestLine:
    """Dòng yêu cầu trong phạm vi công ty của khóa `production_order.create` (thẻ Chờ lên đơn)."""
    cond = scope_condition(ProductionRequest, ENTITY, user, get_perm_profile(db, user), "create")
    query = (db.query(ProductionRequestLine)
             .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
             .filter(ProductionRequestLine.id == line_id, ProductionRequest.is_deleted.is_(False)))
    line = (query if cond is None else query.filter(cond)).first()
    if line is None or not user_has_permission(db, user, ENTITY, "create"):
        raise HTTPException(404, "Không tìm thấy dòng yêu cầu")
    return line


# ── danh sách, xuất, thẻ Chờ lên đơn, danh mục ───────────────────────────────


@router.get("")
def list_orders(filters: dict = Depends(_filters), status: str | None = None, page: dict = Depends(page_params),
                sort: tuple = Depends(sort_params), db: Session = Depends(get_db),
                user=Depends(require(ENTITY, "read"))):
    return success(order_query.list_orders(db, _base(db, user), _resolve_filters(db, user, filters),
                                           parse_int_list(status), page, sort, _waiting_base(db, user)))


EXPORT_COLUMNS = [
    Col("code", "Số đơn", width=14), Col("legacy_code", "Số đơn cũ", width=12),
    Col("order_date", "Ngày đơn", "date", 12), Col("processor_name", "Nơi gia công", width=28),
    Col("status_label", "Trạng thái", width=22), Col("warning_label", "Cảnh báo", width=10),
    Col("owner_name", "Người phụ trách", width=22), Col("sent_date", "Ngày gửi đơn NCC", "date", 14),
    Col("expected_date", "Ngày dự kiến NCC có hàng", "date", 14),
    Col("product_code", "Mã hàng", width=14), Col("product_name", "Tên hàng", width=30),
    Col("qty_ordered", "Số đặt", "qty", 12), Col("qty_sample", "Số mẫu Lab", "qty", 12),
    Col("qty_produced", "Đã sản xuất", "qty", 12), Col("qty_received", "Đã nhận về", "qty", 12),
]


@router.get("/export")
def export_orders(filters: dict = Depends(_filters), status: str | None = None, ids: str | None = None,
                  db: Session = Depends(get_db), user=Depends(require(ENTITY, "export"))):
    rows = order_query.export_rows(db, _base(db, user, "export"), _resolve_filters(db, user, filters),
                                   parse_int_list(status), parse_ids(ids))
    check_row_limit(len(rows))
    return xlsx_response("don-hang-san-xuat", EXPORT_COLUMNS, rows, "Đơn hàng sản xuất")


@router.get("/waiting-lines")
def waiting_lines(company_id: int | None = None, wish_processor_id: int | None = None, q: str = Query(""),
                  skipped: int = 0, page: dict = Depends(page_params), db: Session = Depends(get_db),
                  user=Depends(require(ENTITY, "create"))):
    query = _waiting_base(db, user, company_id=company_id, wish_processor_id=wish_processor_id, q=q,
                          skipped=bool(skipped))
    return success(order_query.waiting_lines(db, query, page, user_has_permission(db, user, ENTITY, "approve"),
                                             user_has_permission(db, user, ENTITY, "cancel")))


@router.post("/waiting-lines/{line_id}/skip")
def skip_waiting_line(line_id: int, data: ReasonIn, db: Session = Depends(get_db),
                      user=Depends(require(ENTITY, "approve"))):
    line = _request_line(db, user, line_id)
    order_service.skip_request_line(db, line, data.reason, user)
    return success({"request_line_id": line.id}, "Đã bỏ phần còn lại")


@router.post("/waiting-lines/{line_id}/restore")
def restore_waiting_line(line_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "cancel"))):
    line = _request_line(db, user, line_id)
    order_service.restore_request_line(db, line, user)
    return success({"request_line_id": line.id}, "Đã hoàn lại phần đã bỏ")


@router.get("/meta/statuses")
def meta_statuses(user=Depends(require(ENTITY, "read"))):
    return success(order_query.meta_statuses())


@router.get("/meta/processors")
def meta_processors(q: str = Query(""), db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(order_query.meta_processors(db, q))


@router.get("/meta/owners")
def meta_owners(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(order_query.meta_owners(db, _base(db, user)))


@router.get("/prefill")
def prefill(request_line_ids: str = Query(...), db: Session = Depends(get_db),
            user=Depends(require(ENTITY, "create"))):
    """Hỏi đích danh theo id: trả cả dòng không còn số chờ (trang sửa đơn cần `qty_remaining` thô, đã trừ mọi đơn kể cả
    đơn đang sửa, và `company_id`). Chỉ giữ dòng trong phạm vi công ty của khóa `create`."""
    ids = parse_int_list(request_line_ids)[:200]
    cond = scope_condition(ProductionRequest, ENTITY, user, get_perm_profile(db, user), "create")
    query = (db.query(ProductionRequestLine)
             .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
             .filter(ProductionRequestLine.id.in_(ids or [0]), ProductionRequest.is_deleted.is_(False)))
    found = {ln.id: ln for ln in (query if cond is None else query.filter(cond))}
    return success(order_query.prefill(db, [found[i] for i in ids if i in found]))


# ── một đơn ──────────────────────────────────────────────────────────────────


def _check_write_scope(db: Session, user, data: OrderIn, order: ProductionOrder | None, action: str):
    """Mọi dòng yêu cầu gửi lên phải nằm trong phạm vi lên đơn của người gọi (hoặc đã nối với chính đơn đang sửa); trả
    hàm kiểm đơn sau khi ghi còn trong phạm vi `action` (công ty đích). Hợp đồng 3.2, phiếu Q16."""
    from .model import ProductionOrderLineRequest

    ids = {ln.request_line_id for ln in data.lines if ln.request_line_id}
    allowed: set[int] = set()
    if ids:
        cond = scope_condition(ProductionRequest, ENTITY, user, get_perm_profile(db, user), "create")
        query = (db.query(ProductionRequestLine.id)
                 .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
                 .filter(ProductionRequestLine.id.in_(ids), ProductionRequest.is_deleted.is_(False)))
        allowed = {r[0] for r in (query if cond is None else query.filter(cond))}
        if order is not None:
            allowed |= {r[0] for r in db.query(ProductionOrderLineRequest.request_line_id)
                        .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
                        .filter(ProductionOrderLine.order_id == order.id)}
    errors = [{"field": f"lines[{i}].request_line_id",
               "message": f"Dòng {i}: dòng yêu cầu không có hoặc nằm ngoài phạm vi dữ liệu của bạn"}
              for i, ln in enumerate(data.lines, start=1) if ln.request_line_id and ln.request_line_id not in allowed]
    if errors:
        raise FieldErrors(errors)
    profile = get_perm_profile(db, user)
    return lambda saved: get_scoped(db, ProductionOrder, ENTITY, saved.id, user, profile, action) is not None


@router.post("")
def create_order(data: OrderIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    try:
        in_scope = _check_write_scope(db, user, data, None, "create")
        order, warnings, _ = order_service.save_order(db, None, data, user, in_scope)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": order.id, "code": order.code, "warnings": warnings}, f"Đã lưu đơn {order.code}")


@router.get("/{oid}")
def get_order(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(_detail(db, _readable(db, oid, user), user))


@router.put("/{oid}")
def update_order(oid: int, data: OrderIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        in_scope = _check_write_scope(db, user, data, order, "write")
        order, warnings, reset = order_service.save_order(db, order, data, user, in_scope)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_detail(db, order, user, warnings=warnings, approval_reset=reset), f"Đã lưu đơn {order.code}")


@router.patch("/{oid}")
def patch_order(oid: int, data: OrderPatchIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed = order_service.patch_order(db, order, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed), "Đã lưu")


@router.patch("/{oid}/dates")
def patch_dates(oid: int, data: OrderDatesIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed = order_service.patch_dates(db, order, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed), "Đã lưu ngày")


@router.patch("/{oid}/lines/{line_id}")
def patch_line(oid: int, line_id: int, data: OrderLinePatchIn, db: Session = Depends(get_db),
               user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed = order_service.patch_line(db, order, _line_of(db, order, line_id), data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed), "Đã lưu dòng")


@router.post("/{oid}/lines")
def add_line(oid: int, data: OrderLineIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        warnings, _ = order_service.add_line(db, order, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, None, warnings), "Đã thêm dòng")


@router.delete("/{oid}/lines/{line_id}")
def delete_line(oid: int, line_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    order_service.delete_line(db, order, _line_of(db, order, line_id), user)
    return success(_short(db, order, user, None), "Đã bỏ dòng")


@router.post("/{oid}/submit")
def submit_order(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        warnings = order_service.submit_order(db, order, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    message = "Chưa gửi được đơn" if warnings else f"Đã gửi duyệt đơn {order.code}"
    return success(_short(db, order, user, None, warnings), message)


@router.get("/{oid}/split-targets")
def split_targets(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    query = order_service.split_target_query(db, order).filter(
        ProductionOrder.id.in_(_base(db, user, "write").with_entities(ProductionOrder.id)))
    return success(order_query.split_targets(db, query))


@router.post("/{oid}/split")
def split_order(oid: int, data: OrderSplitIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    if data.target_order_id:
        _scoped(db, data.target_order_id, user, "write")
    target = order_service.split_order(db, order, data.line_ids, data.target_order_id, user)
    return success({"target_order_id": target.id, "target_order_code": target.code},
                   f"Đã chuyển dòng sang đơn {target.code}")


@router.post("/{oid}/status")
def set_status(oid: int, data: OrderStatusIn, db: Session = Depends(get_db),
               user=Depends(require(ENTITY, "approve"))):
    order = _scoped(db, oid, user, "approve")
    try:
        changed, warnings = order_service.set_status(db, order, data.status, data.reason, user,
                                                     _can(db, order, user, "cancel"))
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed, warnings), "Đã đổi trạng thái")


@router.post("/{oid}/status/auto")
def status_back_to_auto(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    order = _scoped(db, oid, user, "approve")
    changed = order_service.back_to_auto(db, order, user, _can(db, order, user, "cancel"))
    return success(_short(db, order, user, changed), "Đã trả về tự động")


@router.post("/{oid}/close")
def close_order(oid: int, data: OrderCloseIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed, warnings = order_service.close_order(db, order, data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed, warnings), f"Đã đóng đơn {order.code}")


@router.post("/{oid}/reopen")
def reopen_order(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "cancel"))):
    order = _scoped(db, oid, user, "cancel")
    changed = order_service.reopen_order(db, order, user)
    return success(_short(db, order, user, changed), f"Đã mở lại đơn {order.code}")
