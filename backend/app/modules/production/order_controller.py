"""Đường gọi Đơn hàng sản xuất `/api/production-orders` (hop-dong-api.md mục 6). Controller chỉ nhận, gác, gọi, trả.

Đường tĩnh (`/waiting-lines`, `/meta/...`, `/prefill`, `/export`) khai TRƯỚC `/{oid}`: đường có tham số nuốt mọi chuỗi.
Quyền theo mục 3.1: `create`/`write` lập, sửa, tách, gửi duyệt; `approve` đổi trạng thái tay, trả về tự động, bỏ phần còn lại;
`cancel` hủy đơn, mở lại đơn đã đóng, hoàn lại phần đã bỏ, đổi trạng thái đơn đã hủy.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.export_xlsx import Col, check_row_limit, parse_ids, xlsx_response
from app.core.production_codes import ProductionApprovalState, ProductionOrderStatus
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped, scope_condition

from . import dept_service, line_checks, order_query, order_service, receipt_service
from .common import (FieldErrors, LockConflictRoute, employee_of_user, page_params, parse_int_list, price_in_company,
                     price_in_scope, sort_params)
from .model import ProductionOrder, ProductionOrderLine, ProductionRequest, ProductionRequestLine
from .order_approval_bridge import ENTITY, order_for_approver
from .schema import (DeptApproveIn, DeptReadyDatesIn, DeptSaveIn, FreshIn, OrderCloseIn, OrderDatesIn, OrderIn, OrderLineChecksIn,
                     OrderLineIn, OrderLinePatchIn, OrderPatchIn, OrderSplitIn, OrderStatusIn, PriceIn, ReasonIn,
                     ReceiptBatchIn)

#  Trần xuất một lần, cùng mức với Tiến độ sản xuất (hợp đồng 7.6, đo của Agent 3).
EXPORT_LIMIT = 10_000

router = APIRouter(prefix="/api/production-orders", tags=["production_order"], route_class=LockConflictRoute)


def _filters(q: str = Query(""), processor_id: int | None = None, warning: str | None = None,
             owner_id: int | None = None, date_from: date | None = None, date_to: date | None = None,
             approving: int = 0, before_send: int | None = None, manual: int = 0, my_approval: int = 0, company_id: int | None = None) -> dict:
    return {"q": q, "processor_id": processor_id, "warning": warning, "owner_id": owner_id, "date_from": date_from,
            "date_to": date_to, "approving": bool(approving), "before_send": before_send, "manual": bool(manual), "company_id": company_id,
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
    flags = _flags(db, order, user, [(ENTITY, a) for a in actions])
    return {a: flags[(ENTITY, a)] for a in actions}


def _flags(db: Session, order: ProductionOrder, user, pairs: list[tuple[str, str]]) -> dict[tuple[str, str], bool]:
    """Như `_scope_flags` cho nhiều khóa (đơn, đơn giá): mỗi cặp (khóa, hành động) một cột của cùng MỘT câu."""
    from sqlalchemy import case, literal

    profile = get_perm_profile(db, user)
    out = dict.fromkeys(pairs, False)
    wanted = [p for p in pairs if user_has_permission(db, user, p[0], p[1])]
    if not wanted:
        return out
    columns = []
    for entity, action in wanted:
        cond = scope_condition(ProductionOrder, entity, user, profile, action)
        columns.append(literal(1) if cond is None else case((cond, 1), else_=0))
    row = db.query(*columns).filter(ProductionOrder.id == order.id, ProductionOrder.is_deleted.is_(False)).first()
    if row is not None:
        out.update({p: bool(v) for p, v in zip(wanted, row)})
    return out


PRICE_READ, PRICE_WRITE = ("production_price", "read"), ("production_price", "write")


def _actions(db: Session, order: ProductionOrder, user, lines: list[ProductionOrderLine]) -> dict:
    """Khối nút mục 3.3. Chỉ hỏi phạm vi cho hành động người xem có khóa."""
    from app.modules.approval.pending_reader import is_pending_approver

    closed = order_service.is_closed(order)
    cancelled = order.status == int(ProductionOrderStatus.CANCELLED)
    #  Một câu cho ba việc của đơn và hai việc của đơn giá (phạm vi công ty của khóa đơn giá, A1 chốt 29/12).
    flags = _flags(db, order, user, [(ENTITY, "write"), (ENTITY, "approve"), (ENTITY, "cancel"), PRICE_READ, PRICE_WRITE])
    can_write, can_approve_perm, can_cancel_perm = (flags[(ENTITY, "write")], flags[(ENTITY, "approve")],
                                                    flags[(ENTITY, "cancel")])
    approver = (order.approval_state == int(ProductionApprovalState.APPROVING)
                and is_pending_approver(db, ENTITY, order.id, user))
    split_reason = order_service.split_disabled_reason(order, len(lines))
    return {
        "can_edit": can_write and order_service.can_edit_whole(order),
        "can_submit": can_write and order_service.can_edit_whole(order) and bool(lines),
        "can_cancel": can_cancel_perm and not closed,
        "can_approve": approver, "can_return": approver,
        #  Lý do khóa nút chỉ trả cho người có quyền ghi (người chỉ xem không thấy nút, hợp đồng mục 2).
        "can_split": can_write and not split_reason, "split_disabled_reason": split_reason if can_write else "",
        "can_close": can_write and order_service.can_close(order, lines),
        "can_reopen": can_cancel_perm and order.closed_at is not None,
        "can_change_status": (can_approve_perm and order.closed_at is None
                              and (not cancelled or can_cancel_perm)),
        "can_set_cancelled": can_cancel_perm and not closed,
        "can_edit_owner": can_cancel_perm and not closed,   # L14: Quản lý SX, đơn chưa đóng, chưa hủy
        "can_edit_sent_date": (can_write and not closed
                               and order.approval_state == int(ProductionApprovalState.APPROVED)),
        #  Ngày đủ NVL và ngày dự kiến: chưa có ngày gửi thì máy nhắc, không chặn (điều 26).
        "can_edit_dates": can_write and not closed,
        "can_edit_texts": can_write,
        "can_edit_price": not closed and flags[PRICE_WRITE],
        "can_view_price": flags[PRICE_READ],
        "can_upload": can_write,
        "can_create_order": user_has_permission(db, user, ENTITY, "create"),
        "can_copy": user_has_permission(db, user, ENTITY, "create"),   # plan điều 58
    }


def _price_writable(db: Session, order: ProductionOrder, user) -> bool:
    """Có `production_price.write` phủ công ty của đơn (plan điều 61, L22)."""
    return price_in_scope(db, user, order.id, "write")


def _decorate_lines(db: Session, order: ProductionOrder, user, lines: list[dict], writer: bool, see_price: bool) -> None:
    """Hợp đồng 0.9: `can_set_checks` (mảng tên ô, mục 6.11) cho từng dòng; bỏ `unit_price` khi người xem không có quyền đơn giá
    phủ công ty của đơn. `writer`, `see_price`: nơi gọi đã tính theo phạm vi (không hỏi lại)."""
    allowed = line_checks.allowed_fields(db, order.company_id, user, writer=writer,
                                         closed=order_service.is_closed(order))
    for line in lines:
        line["can_set_checks"] = list(allowed)
        if not see_price:
            line.pop("unit_price", None)


def _detail(db: Session, order: ProductionOrder, user, **extra) -> dict:
    out = order_query.detail(db, order, lambda lines: _actions(db, order, user, lines))
    _decorate_lines(db, order, user, out["lines"], writer=out["actions"]["can_edit_texts"],   # can_edit_texts = có write
                    see_price=out["actions"]["can_view_price"])
    if not out["actions"]["can_view_price"]:
        out.pop("processor_vat_rate", None)   # điều 72: thuế suất chỉ cho người xem được đơn giá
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
    out = order_query.list_orders(db, _base(db, user), _resolve_filters(db, user, filters),
                                  parse_int_list(status), page, sort, _waiting_base(db, user))
    out["can_copy"] = user_has_permission(db, user, ENTITY, "create")   # plan điều 58: nút Nhân bản ở danh sách
    return success(out)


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
    check_row_limit(len(rows), EXPORT_LIMIT)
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
    try:
        order_service.skip_request_line(db, line, data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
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
    #  Thuế suất là thông tin của nơi gia công, không theo công ty của đơn: chỉ cần có khóa đọc đơn giá (đơn chưa lập).
    return success(order_query.meta_processors(db, q, with_vat=user_has_permission(db, user, "production_price", "read")))


@router.get("/meta/companies")
def meta_companies(db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Ô Công ty ở trang tạo, sửa đơn: chỉ công ty người xem lập đơn được."""
    return success(order_query.creatable_companies(db, user, get_perm_profile(db, user)))


@router.get("/meta/owners")
def meta_owners(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(order_query.meta_owners(db, _base(db, user)))


@router.get("/meta/dept-lookup")
def meta_dept_lookup(source: str = Query(...), q: str = Query("", max_length=100), product_id: int | None = None,
                     db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Gợi ý cho ô chọn có gõ tìm của khung bộ phận (plan điều 61, L15; hợp đồng 6.9)."""
    return success(dept_service.dept_lookup(db, user, source, q, product_id))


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


@router.post("")
def create_order(data: OrderIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    try:
        order, warnings, _ = order_service.save_order(
            db, None, data, user, can_write_price=price_in_company(db, user, data.company_id, "write"))
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": order.id, "code": order.code, "content_version": order.content_version, "warnings": warnings},
                   f"Đã lưu đơn {order.code}")


@router.post("/{oid}/copy", status_code=201)
def copy_order(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Nhân bản (plan điều 58, hợp đồng 8.5): bản gốc phải xem được theo phạm vi người bấm, không thì 404."""
    src = _readable(db, oid, user)
    try:
        new = order_service.copy_order(db, src, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": new.id, "code": new.code}, f"Đã nhân bản thành đơn nháp {new.code}", 201)


@router.get("/{oid}")
def get_order(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(_detail(db, _readable(db, oid, user), user))


@router.put("/{oid}")
def update_order(oid: int, data: OrderIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        #  Đơn giá xét công ty SAU khi lưu (PUT đổi công ty thì theo công ty mới, rà Agent 3) và công ty hiện tại của đơn.
        can_price = _price_writable(db, order, user) and price_in_company(db, user, data.company_id, "write")
        order, warnings, reset = order_service.save_order(db, order, data, user, can_write_price=can_price)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_detail(db, order, user, warnings=warnings, approval_reset=reset), f"Đã lưu đơn {order.code}")


@router.patch("/{oid}")
def patch_order(oid: int, data: OrderPatchIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed = order_service.patch_order(db, order, data, user,
                                            can_edit_owner=_can(db, order, user, "cancel"))   # L14: Quản lý SX
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed), "Đã lưu")


@router.patch("/{oid}/dates")
def patch_dates(oid: int, data: OrderDatesIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        changed, warnings = order_service.patch_dates(db, order, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed, warnings), "Đã lưu ngày")


@router.patch("/{oid}/lines/{line_id}")
def patch_line(oid: int, line_id: int, data: OrderLinePatchIn, db: Session = Depends(get_db),
               user=Depends(require(ENTITY, "read"))):
    """Người có quyền ghi đơn sửa mọi ô; người đang duyệt nhánh Sự cố chỉ sửa số mẫu (plan điều 36)."""
    from app.modules.approval.steps_service import my_branch_codes

    order = _readable(db, oid, user)
    can_write = _can(db, order, user, "write")
    employee = employee_of_user(db, user)
    codes = [] if can_write else my_branch_codes(db, ENTITY, order.id, employee.id if employee else 0)
    if not can_write and order_service.INCIDENT_BRANCH not in codes:
        raise HTTPException(403, "Bạn không có quyền sửa dòng của đơn này")
    from .order_rules import below_received_warning

    line = _line_of(db, order, line_id)
    #  L13: hạ số đặt dưới số đã nhận về chỉ nhắc (tính trước khi lưu, trên số đang có).
    warning = below_received_warning(line, data.qty_ordered) if "qty_ordered" in data.model_fields_set else None
    try:
        changed = order_service.patch_line(db, order, line, data, user, can_write=can_write, branch_codes=codes)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, changed, [warning] if warning else []), "Đã lưu dòng")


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
def submit_order(oid: int, data: FreshIn | None = None, db: Session = Depends(get_db),
                 user=Depends(require(ENTITY, "write"))):
    order = _scoped(db, oid, user, "write")
    try:
        warnings = order_service.submit_order(db, order, user, data.content_version if data else None)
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
    try:
        target = order_service.split_order(db, order, data.line_ids, data.target_order_id, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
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


@router.get("/{oid}/status-options")
def get_status_options(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Hộp đổi trạng thái (plan điều 70, hợp đồng 6.7): nhóm, câu giải thích, trạng thái hợp với đơn lúc này."""
    from . import status_box

    order = _scoped(db, oid, user, "approve")
    return success(status_box.status_options(db, order, _can(db, order, user, "cancel")))


@router.get("/{oid}/owner-options")
def get_owner_options(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Người có quyền ghi đơn của công ty để chọn người phụ trách (plan điều 70, L14; hợp đồng 6.5)."""
    from . import status_box

    order = _scoped(db, oid, user, "write")
    return success(status_box.owner_candidates(db, order))


@router.post("/{oid}/status/auto")
def status_back_to_auto(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    order = _scoped(db, oid, user, "approve")
    changed, warnings = order_service.back_to_auto(db, order, user, _can(db, order, user, "cancel"))
    return success(_short(db, order, user, changed, warnings), "Đã trả về tự động")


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
    changed, warnings = order_service.reopen_order(db, order, user)
    return success(_short(db, order, user, changed, warnings), f"Đã mở lại đơn {order.code}")


# ── khung ghi của bộ phận (mục 6.9) ──────────────────────────────────────────
#  Quyền: `production_order.read` để mở; sửa, duyệt, trả lại, từ chối theo việc duyệt đang giữ của nhánh (bảy bộ phận duyệt
#  thường nằm ngoài phạm vi dữ liệu nên đọc qua đường lùi người duyệt).


def _rows(data) -> list[dict]:
    return [r.model_dump() for r in data.rows]


def _dept_readable(db: Session, oid: int, user, dept) -> ProductionOrder:
    """Như `_readable`, thêm người được giao nhánh của bộ phận trên phiên mới nhất: khối đã duyệt thì việc của họ không còn
    treo, mà họ vẫn phải mở khung để sửa ngày đủ (plan điều 61, L16)."""
    try:
        return _readable(db, oid, user)
    except HTTPException:
        order = dept_service.order_for_member(db, oid, user, dept.code)
        if order is None:
            raise
        return order


@router.get("/{oid}/depts/{code}")
def get_dept_frame(oid: int, code: str, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    dept = dept_service.dept_or_404(db, code)
    order = _dept_readable(db, oid, user, dept)
    return success(dept_service.frame(db, order, dept, user))


@router.patch("/{oid}/depts/{code}/ready-dates")
def save_dept_ready_dates(oid: int, code: str, data: DeptReadyDatesIn, db: Session = Depends(get_db),
                          user=Depends(require(ENTITY, "read"))):
    """Sửa hai ngày đủ sau khi khối đã duyệt, chỉ người được giao nhánh (plan điều 61, L16; hợp đồng 6.9)."""
    dept = dept_service.dept_or_404(db, code)
    order = _dept_readable(db, oid, user, dept)
    rows = [r.model_dump(exclude_unset=True) for r in data.rows]
    try:
        changed = dept_service.save_ready_dates(db, order, dept, rows, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"changed": changed}, "Đã lưu ngày đủ")


@router.put("/{oid}/depts/{code}")
def save_dept_frame(oid: int, code: str, data: DeptSaveIn, db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "read"))):
    order = _readable(db, oid, user)
    dept = dept_service.dept_or_404(db, code)
    try:
        warnings = dept_service.save_rows(db, order, dept, _rows(data), user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Phần này vừa được lưu ở nơi khác, tải lại rồi làm lại") from None
    db.commit()
    return success({**dept_service.frame(db, order, dept, user), "warnings": warnings}, "Đã lưu")


@router.post("/{oid}/depts/{code}/approve")
def approve_dept(oid: int, code: str, data: DeptApproveIn, db: Session = Depends(get_db),
                 user=Depends(require(ENTITY, "read"))):
    order = _readable(db, oid, user)
    dept = dept_service.dept_or_404(db, code)
    try:
        warnings = dept_service.approve(db, order, dept, _rows(data), data.comment, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Phần này vừa được lưu ở nơi khác, tải lại rồi làm lại") from None
    db.refresh(order)
    return success({**dept_service.frame(db, order, dept, user), "warnings": warnings}, "Đã lưu và duyệt")


@router.post("/{oid}/depts/{code}/return")
def return_dept(oid: int, code: str, data: ReasonIn, db: Session = Depends(get_db),
                user=Depends(require(ENTITY, "read"))):
    order = _readable(db, oid, user)
    try:
        dept_service.send_back(db, order, dept_service.dept_or_404(db, code), data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": order.id}, "Đã trả lại để sửa")


@router.post("/{oid}/depts/{code}/reject")
def reject_dept(oid: int, code: str, data: ReasonIn, db: Session = Depends(get_db),
                user=Depends(require(ENTITY, "read"))):
    order = _readable(db, oid, user)
    try:
        dept_service.reject(db, order, dept_service.dept_or_404(db, code), data.reason, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success({"id": order.id}, "Đã từ chối đơn")


# ── lần nhập kho (mục 7.1–7.3) ───────────────────────────────────────────────


@router.get("/{oid}/lines/{line_id}")
def get_line_popup(oid: int, line_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Popup dòng đơn (M8): dòng, kho điền sẵn, quyền, mọi lần nhập kể cả đã bỏ."""
    from app.modules.approval.steps_service import my_branch_codes

    order = _readable(db, oid, user)
    found = receipt_service.line_base(db, order, line_id)
    if found is None:
        raise HTTPException(404, "Không tìm thấy dòng đơn")
    flags = _flags(db, order, user, [(ENTITY, "write"), PRICE_READ])   # một câu, giữ ngưỡng năm câu của popup
    can_write = flags[(ENTITY, "write")]
    is_open = not order_service.is_closed(order)
    incident = False
    if not can_write:
        employee = employee_of_user(db, user)
        incident = order_service.INCIDENT_BRANCH in my_branch_codes(db, ENTITY, order.id, employee.id if employee else 0)
    #  `can_retry_receipts`: nút *Ghi sổ tiếp* / *Làm lại* (đường retry gác `production_order.write` theo phạm vi đơn).
    actions = {"can_edit_receipts": can_write and is_open, "can_edit_qty": can_write and is_open,
               "can_edit_sample": is_open and (can_write or incident), "can_retry_receipts": can_write}
    base = dict(found[1])   # đã có bốn ô nhãn, `request_info` (hợp đồng 0.9)
    _decorate_lines(db, order, user, [base], writer=can_write, see_price=flags[PRICE_READ])
    return success(receipt_service.line_popup(db, order, base, actions))


@router.patch("/{oid}/lines/{line_id}/checks")
def set_line_checks(oid: int, line_id: int, data: OrderLineChecksIn, db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "read"))):
    """Bốn ô duyệt nhãn, khảo sát, dự trù của một dòng (hợp đồng 0.9 mục 6.11). Xem được đơn rồi mới xét ô nào đổi được."""
    order = _readable(db, oid, user)
    line = _line_of(db, order, line_id)
    try:
        line_checks.set_checks(db, order, line, data.model_dump(exclude_none=True), user,
                               writer=_can(db, order, user, "write"))
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    return success(_short(db, order, user, None, []), "Đã lưu")


@router.post("/{oid}/lines/{line_id}/receipts")
def save_receipts(oid: int, line_id: int, data: ReceiptBatchIn, db: Session = Depends(get_db),
                  user=Depends(require(ENTITY, "write"))):
    """Lưu một lượt các lần nhập của dòng: kiểm và ghi trong một giao dịch, rồi đồng bộ sổ kho từng lần một."""
    order = _scoped(db, oid, user, "write")
    line = _line_of(db, order, line_id)
    try:
        out = receipt_service.save_batch(db, order, line, data, user)
    except FieldErrors as exc:
        db.rollback()
        return exc.response()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Dòng vừa có người lưu lần nhập, tải lại rồi làm lại") from None
    failed = out["summary"]["failed"]
    return success(out, f"Đã lưu; {failed} lần nhập ghi sổ lỗi" if failed else "Đã lưu các lần nhập")


@router.post("/{oid}/receipts/{receipt_id}/retry")
def retry_receipt(oid: int, receipt_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    from .model import ProductionReceipt

    order = _scoped(db, oid, user, "write")
    receipt = (db.query(ProductionReceipt)
               .filter(ProductionReceipt.id == receipt_id, ProductionReceipt.order_id == order.id).first())
    if receipt is None:
        raise HTTPException(404, "Không tìm thấy lần nhập")
    return success(receipt_service.retry(db, order, receipt, user), "Đã làm lại")


@router.get("/{oid}/receipts")
def get_order_receipts(oid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    return success(receipt_service.order_receipts(db, _readable(db, oid, user)))


# ── công nợ nơi gia công (mục 8.1) ───────────────────────────────────────────
#  Đơn giá và tiền chỉ người có `production_price` thấy (plan mục 11); đơn vẫn qua phạm vi xem của khóa đơn.


def _price_readable(db: Session, oid: int, user) -> ProductionOrder:
    """Xem được đơn, và khóa đơn giá phủ công ty của đơn (A1 chốt 29/12); ngoài phạm vi đơn giá thì 404 như không có đơn."""
    order = _readable(db, oid, user)
    if not price_in_scope(db, user, order.id, "read"):
        raise HTTPException(404, "Không tìm thấy đơn hàng sản xuất")
    return order


@router.get("/{oid}/payables")
def get_payables(oid: int, db: Session = Depends(get_db), user=Depends(require("production_price", "read"))):
    from . import payable_service

    order = _price_readable(db, oid, user)
    data = payable_service.card(db, order)
    data["can_create_payment_request"] = payable_service.can_create_request(db, order, user)
    return success(data)


@router.get("/{oid}/payment-request-prefill")
def payment_request_prefill(oid: int, db: Session = Depends(get_db),
                            user=Depends(require("production_price", "read"))):
    from . import payable_service

    return success(payable_service.prefill(db, _price_readable(db, oid, user)))


@router.patch("/{oid}/lines/{line_id}/price")
def set_line_price(oid: int, line_id: int, data: PriceIn, db: Session = Depends(get_db),
                   user=Depends(require("production_price", "write"))):
    from . import payable_service

    order = _readable(db, oid, user)
    #  Plan điều 61, L22: khóa đơn giá xét phạm vi công ty của chính nó; đơn đã đóng, đã hủy thì không sửa.
    if get_scoped(db, ProductionOrder, "production_price", order.id, user, get_perm_profile(db, user), "write") is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng sản xuất")
    order_service.ensure_open(order)
    warnings = payable_service.set_price(db, order, _line_of(db, order, line_id), data.unit_price, user)
    return success({"warnings": warnings}, "Đã lưu đơn giá gia công")
