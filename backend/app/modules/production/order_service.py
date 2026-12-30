"""Ghi Đơn hàng sản xuất: lập, sửa, sửa nhanh, ngày mốc, dòng, gửi duyệt, tách, đổi trạng thái, đóng, mở lại; bỏ phần còn lại của
dòng yêu cầu (hop-dong-api.md mục 6.2, 6.3, 6.5–6.8).

Controller đã gác quyền và phạm vi; ở đây là luật nghiệp vụ. Lỗi kiểm dữ liệu gom hết rồi trả một lần (`FieldErrors`); cảnh báo
không chặn lưu (`warnings`). Mọi thay đổi số hay trạng thái đi qua `order_status.refresh_order` để các cột máy cộng của đơn và
của yêu cầu chỉ có một chỗ ghi.
"""
from collections import Counter
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.production_codes import (ProductionApprovalState, ProductionOrderStatus, ProductionReceiptState,
                                       ProductionRequestStatus, StatusChangeMode)
from app.core.vn_time import vn_today

from app.core.auth import user_has_permission

from . import line_checks
from . import order_approval_bridge as bridge
from .common import (FieldErrors, bump_content, check_fresh, employee_of_user, lock_fresh, lock_order_tree,
                     require_reason)
from .model import (ProductionOrder, ProductionOrderDeptInfo, ProductionOrderLine, ProductionOrderLineRequest,
                    ProductionReceipt, ProductionRequest, ProductionRequestLine)
from .order_status import auto_status, facts_of, refresh_order, status_label, write_log
from .recompute import recompute_requests, waiting_qty
from .schema import OrderDatesIn, OrderIn, OrderLineIn, OrderLinePatchIn, OrderPatchIn

ENTITY = "production_order"
ZERO = Decimal("0")
#  Sửa cả đơn (nút *Sửa*, `PUT`) khi đơn còn nháp, bị trả lại hoặc bị từ chối (plan 0.7, A1 chốt 2).
EDITABLE_APPROVAL = (ProductionApprovalState.NOT_SUBMITTED, ProductionApprovalState.RETURNED,
                     ProductionApprovalState.REJECTED)
#  Thêm, bỏ dòng lẻ khi chưa gửi duyệt hoặc bị trả lại (mục 6.5).
LINE_EDIT_APPROVAL = (ProductionApprovalState.NOT_SUBMITTED, ProductionApprovalState.RETURNED)
#  Dòng yêu cầu lên đơn được khi yêu cầu đã duyệt và chưa xong.
ORDERABLE_REQUEST_STATUSES = (ProductionRequestStatus.APPROVED, ProductionRequestStatus.IN_PROGRESS)
#  Hai trạng thái không chọn tay: *Hoàn thành* đi qua *Đóng đơn*.
NOT_MANUAL_STATUSES = frozenset({ProductionOrderStatus.COMPLETED})


def _actor(user) -> int:
    return getattr(user, "id", 0) or 0


def _employee_id(db: Session, user) -> int | None:
    employee = employee_of_user(db, user)
    return employee.id if employee else None


def is_closed(order: ProductionOrder) -> bool:
    return order.closed_at is not None or order.status == int(ProductionOrderStatus.CANCELLED)


def ensure_open(order: ProductionOrder) -> None:
    if order.status == int(ProductionOrderStatus.CANCELLED):
        raise HTTPException(409, "Đơn đã hủy")
    if order.closed_at is not None:
        raise HTTPException(409, "Đơn đã đóng. Quản lý sản xuất mở lại đơn rồi mới sửa được")


def can_edit_whole(order: ProductionOrder) -> bool:
    return not is_closed(order) and order.approval_state in EDITABLE_APPROVAL


def line_ids_with_receipts(db: Session, line_ids: list[int]) -> set[int]:
    """Dòng đã có lần nhập vào sổ (khớp sổ, hoặc từng vào sổ và còn số) thì không bỏ được."""
    if not line_ids:
        return set()
    rows = (db.query(ProductionReceipt.order_line_id).distinct()
            .filter(ProductionReceipt.order_line_id.in_(line_ids), ProductionReceipt.is_cancelled.is_(False),
                    (ProductionReceipt.state == int(ProductionReceiptState.POSTED)) | (ProductionReceipt.posted_qty > 0)))
    return {r[0] for r in rows}


def order_has_receipts(db: Session, order_id: int) -> bool:
    line_ids = [r[0] for r in db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id == order_id)]
    return bool(line_ids_with_receipts(db, line_ids))


# ── lập và sửa cả đơn ────────────────────────────────────────────────────────


def _validate(db: Session, data: OrderIn, order: ProductionOrder | None) -> tuple[list[dict], dict, dict, dict, dict]:
    """Kiểm đầu và dòng. Trả (lỗi, sản phẩm, dòng yêu cầu, yêu cầu, số đã nối của chính đơn này theo dòng yêu cầu)."""
    from app.modules.company.model import Company
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    errors: list[dict] = []
    if db.get(Company, data.company_id) is None:
        errors.append({"field": "company_id", "message": "Chưa chọn công ty"})
    processor = db.get(Supplier, data.processor_id)
    if processor is None or not processor.is_processor or not processor.is_active:
        errors.append({"field": "processor_id", "message": "Nơi gia công không có trong danh mục nơi gia công đang dùng"})
    if not data.lines:
        errors.append({"field": "lines", "message": "Đơn chưa có sản phẩm nào"})
    product_ids = {ln.product_id for ln in data.lines}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(product_ids))} if product_ids else {}
    rl_ids = [ln.request_line_id for ln in data.lines if ln.request_line_id]
    req_lines = ({rl.id: rl for rl in db.query(ProductionRequestLine).filter(ProductionRequestLine.id.in_(rl_ids))}
                 if rl_ids else {})
    requests = ({r.id: r for r in db.query(ProductionRequest)
                 .filter(ProductionRequest.id.in_({rl.request_id for rl in req_lines.values()}))}
                if req_lines else {})
    own_links: dict[int, Decimal] = {}
    if order is not None and rl_ids:
        for rl_id, qty in (db.query(ProductionOrderLineRequest.request_line_id, ProductionOrderLineRequest.qty)
                           .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
                           .filter(ProductionOrderLine.order_id == order.id,
                                   ProductionOrderLineRequest.request_line_id.in_(rl_ids))):
            own_links[rl_id] = own_links.get(rl_id, ZERO) + (qty or ZERO)
    seen = Counter(rl_ids)
    for i, ln in enumerate(data.lines, start=1):
        prefix = f"lines[{i}]"
        if ln.product_id not in products:
            errors.append({"field": f"{prefix}.product_id", "message": f"Dòng {i}: mã hàng không có trong danh mục"})
        if ln.qty_ordered <= 0:
            errors.append({"field": f"{prefix}.qty_ordered", "message": f"Dòng {i}: chưa có số đặt"})
        if not ln.request_line_id:
            continue
        rl = req_lines.get(ln.request_line_id)
        req = requests.get(rl.request_id) if rl else None
        if rl is None or req is None or req.is_deleted:
            errors.append({"field": f"{prefix}.request_line_id", "message": f"Dòng {i}: dòng yêu cầu không còn"})
        elif req.status not in ORDERABLE_REQUEST_STATUSES and ln.request_line_id not in own_links:
            errors.append({"field": f"{prefix}.request_line_id",
                           "message": f"Dòng {i}: yêu cầu {req.code} chưa duyệt hoặc đã xong, không lên đơn được"})
        elif rl.product_id != ln.product_id:
            errors.append({"field": f"{prefix}.product_id",
                           "message": f"Dòng {i}: mã hàng phải đúng mã của dòng yêu cầu ({rl.product_code})"})
        if seen[ln.request_line_id] > 1:
            errors.append({"field": f"{prefix}.request_line_id",
                           "message": f"Dòng {i}: một dòng yêu cầu chỉ lên một dòng trong một đơn"})
    return errors, products, req_lines, requests, own_links


def _warnings(data: OrderIn, products: dict, req_lines: dict, requests: dict, own_links: dict) -> list[dict]:
    """Cảnh báo không chặn: đặt vượt số còn chờ, khác nơi gia công đề xuất, khác công ty, trùng mã."""
    out: list[dict] = []
    for i, ln in enumerate(data.lines, start=1):
        rl = req_lines.get(ln.request_line_id) if ln.request_line_id else None
        if rl is None:
            continue
        #  Số còn được lên cho đơn này, KHÔNG chặn dưới ở 0 trước khi cộng lại phần của chính đơn (đơn đã đặt vượt vẫn nhắc).
        waiting = max(remaining_raw(rl) + own_links.get(rl.id, ZERO), ZERO)
        if ln.qty_ordered > waiting:
            out.append({"code": "over_request", "field": f"lines[{i}].qty_ordered",
                        "message": f"Dòng {i}: đặt {_num(ln.qty_ordered)}, còn chờ {_num(waiting)}"})
        if rl.wish_processor_id and rl.wish_processor_id != data.processor_id:
            out.append({"code": "processor_mismatch", "field": f"lines[{i}].request_line_id",
                        "message": f"Dòng {i}: nơi gia công khác nơi Kinh doanh đề xuất"})
        req = requests.get(rl.request_id)
        if req is not None and req.company_id != data.company_id:
            out.append({"code": "company_mismatch", "field": f"lines[{i}].request_line_id",
                        "message": f"Dòng {i}: yêu cầu {req.code} thuộc công ty khác công ty của đơn"})
    counts = Counter(ln.product_id for ln in data.lines)
    for product_id, n in counts.items():
        if n > 1 and product_id in products:
            out.append({"code": "duplicate_product", "field": "lines",
                        "message": f"Mã {products[product_id].code} có {n} dòng trong đơn"})
    return out


def remaining_raw(rl: ProductionRequestLine) -> Decimal:
    """Số duyệt trừ đã lên đơn trừ đã bỏ, chưa chặn dưới (âm khi đã lên vượt)."""
    return (rl.qty or ZERO) - (rl.qty_ordered or ZERO) - (rl.qty_skipped or ZERO)


def over_ordered_warnings(db: Session, order: ProductionOrder) -> list[dict]:
    """Nhắc (không chặn) khi dòng yêu cầu nối với đơn đã lên vượt số duyệt, ví dụ khôi phục đơn đã hủy sau khi đã lên đơn khác."""
    rows = (db.query(ProductionRequestLine, ProductionRequest.code)
            .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
            .join(ProductionOrderLineRequest, ProductionOrderLineRequest.request_line_id == ProductionRequestLine.id)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
            .filter(ProductionOrderLine.order_id == order.id).all())
    out = []
    for rl, code in rows:
        if remaining_raw(rl) < 0:
            out.append({"code": "over_request",
                        "message": f"Yêu cầu {code}, mã {rl.product_code}: đã lên đơn {_num(rl.qty_ordered or ZERO)} "
                                   f"trên {_num(rl.qty or ZERO)} được duyệt"})
    return out


def _num(value: Decimal) -> str:
    """5000.000 -> 5.000 (chữ cảnh báo đọc như trên màn)."""
    text = f"{value.normalize():f}" if value == value.to_integral() else f"{value:f}"
    whole, _, frac = text.partition(".")
    whole = f"{int(whole):,}".replace(",", ".")
    return f"{whole},{frac.rstrip('0')}" if frac.rstrip("0") else whole


def _set_link(db: Session, line: ProductionOrderLine, request_line_id: int | None, qty: Decimal,
              existing_links: dict[int, list[ProductionOrderLineRequest]], dropped_rl_ids: set[int]) -> None:
    """Một dòng đơn một dòng nối (giai đoạn này). Đổi dòng yêu cầu thì bỏ nối cũ."""
    links = existing_links.get(line.id, []) if line.id else []
    for link in links:
        if link.request_line_id != request_line_id:
            dropped_rl_ids.add(link.request_line_id)
            db.delete(link)
    keep = next((link for link in links if link.request_line_id == request_line_id), None)
    if request_line_id:
        if keep is None:
            db.add(ProductionOrderLineRequest(order_line_id=line.id, request_line_id=request_line_id, qty=qty))
        else:
            keep.qty = qty


def _request_ids_of_lines(db: Session, request_line_ids: set[int]) -> list[int]:
    if not request_line_ids:
        return []
    return [r[0] for r in db.query(ProductionRequestLine.request_id).distinct()
            .filter(ProductionRequestLine.id.in_(request_line_ids))]


def check_request_lines_in_scope(db: Session, user, data: OrderIn, order: ProductionOrder | None) -> None:
    """Plan điều 34: mọi dòng yêu cầu gửi lên phải nằm trong phạm vi lên đơn (`production_order.create`) của người gọi, hoặc
    đã nối với chính đơn đang sửa. Kiểm TRƯỚC mọi luật số để lỗi không lộ số chờ hay mã yêu cầu ngoài phạm vi."""
    from app.core.auth import get_perm_profile
    from app.core.scoping import scope_condition

    ids = {ln.request_line_id for ln in data.lines if ln.request_line_id}
    if not ids:
        return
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


def order_in_scope(db: Session, user, order: ProductionOrder, action: str) -> bool:
    from app.core.auth import get_perm_profile
    from app.core.scoping import get_scoped

    return get_scoped(db, ProductionOrder, ENTITY, order.id, user, get_perm_profile(db, user), action) is not None


def normalize_lines(db: Session, items: list[OrderLineIn]) -> None:
    """Hợp đồng 0.9, L11, L12: quy mọi dòng về `qty_ordered` và điền sẵn quy cách trước khi kiểm.

    - Dòng không gửi `pack_size`: dòng từ yêu cầu lấy quy cách của dòng yêu cầu (ở `_fill_line`, giữ như cũ); dòng ngoài yêu
      cầu lấy quy cách gần nhất của mã như `meta/pack-sizes` (chưa có thì để trống, `_fill_line` giữ số đang lưu).
    - `qty_ordered` trống: lấy `qty`; không có thì `qty_carton` nhân quy cách (quy cách đã biết); vẫn không có thì 0."""
    from .request_query import suggested_pack_sizes

    need = [it.product_id for it in items if it.pack_size is None and not it.request_line_id]
    suggested = {r["product_id"]: r["pack_size"] for r in suggested_pack_sizes(db, need)} if need else {}
    req_packs = {}
    wanted = [it.request_line_id for it in items if it.request_line_id and it.pack_size is None]
    if wanted:
        req_packs = dict(db.query(ProductionRequestLine.id, ProductionRequestLine.pack_size)
                         .filter(ProductionRequestLine.id.in_(wanted)))
    for it in items:
        if it.pack_size is None and not it.request_line_id and suggested.get(it.product_id):
            it.pack_size = int(suggested[it.product_id])
        if it.qty_ordered is None:
            pack = it.pack_size or req_packs.get(it.request_line_id or 0) or 0
            if it.qty is not None:
                it.qty_ordered = it.qty
            elif it.qty_carton is not None and pack >= 1:
                it.qty_ordered = (it.qty_carton * Decimal(pack)).quantize(Decimal("0.001"))
            else:
                it.qty_ordered = ZERO


def save_order(db: Session, order: ProductionOrder | None, data: OrderIn, user, *,
               commit: bool = True, can_write_price: bool = False) -> tuple[ProductionOrder, list, bool]:
    """Lập (`order` là None) hoặc sửa cả đơn. Trả (đơn, cảnh báo, `approval_reset`). Mọi đường ghi dòng (lập, sửa, thêm dòng)
    đi qua đây nên kiểm phạm vi ở đây: dòng yêu cầu trước khi kiểm số; công ty đích sau khi ghi (chưa commit), đơn phải còn
    trong phạm vi ghi, không thì báo theo ô `company_id` và nơi gọi lùi giao dịch (plan điều 34, phiếu Q16, Q28)."""
    actor = _actor(user)
    employee_id = _employee_id(db, user)
    #  Nhiều người cùng lên đơn một dòng yêu cầu: khóa đơn (khi sửa) rồi các dòng yêu cầu làm câu đầu giao dịch, để số còn chờ
    #  và câu nhắc vượt số tính trên bản mới nhất (điều kiện xong mục kiểm nhiều người cùng lúc).
    order_id = order.id if order is not None else None
    if order_id:
        lock_order_tree(db, [order_id])   # dòng đơn rồi đầu đơn, cùng chiều ghi sổ lần nhập
        db.query(ProductionRequestLine.id).filter(
            ProductionRequestLine.id.in_(sorted({ln.request_line_id for ln in data.lines if ln.request_line_id}) or [0])
        ).order_by(ProductionRequestLine.id).with_for_update().all()
        order = db.get(ProductionOrder, order_id)
        check_fresh(order, data.content_version)   # plan điều 61 L25: màn cầm bản cũ thì 409, không đổi gì
    else:
        lock_fresh(db, ProductionRequestLine, [ln.request_line_id for ln in data.lines if ln.request_line_id])
    if order is not None and not can_edit_whole(order):
        raise HTTPException(409, "Chỉ sửa cả đơn khi đơn chưa gửi duyệt, bị trả lại hoặc bị từ chối")
    check_request_lines_in_scope(db, user, data, order)
    normalize_lines(db, data.lines)
    errors, products, req_lines, requests, own_links = _validate(db, data, order)
    if errors:
        raise FieldErrors(errors)
    warnings = _warnings(data, products, req_lines, requests, own_links)
    creating = order is None
    approval_reset = False
    head_changes = ""
    if creating:
        order = ProductionOrder(created_by=actor, owner_id=employee_id, status=int(ProductionOrderStatus.NOT_SENT),
                                status_mode=int(StatusChangeMode.AUTO),
                                approval_state=int(ProductionApprovalState.NOT_SUBMITTED))
        db.add(order)
    else:
        order_processor_before = order.processor_id
        head_changes = _head_change_text(db, order, data)
        payee_changed = order.processor_id != data.processor_id or order.company_id != data.company_id
        #  Chỉ có nghĩa với đơn đã từng gửi duyệt (bị trả lại hoặc bị từ chối); đơn chưa gửi thì chưa có gì để duyệt lại.
        approval_reset = (order.approval_state != int(ProductionApprovalState.NOT_SUBMITTED)
                          and (order.processor_id != data.processor_id or order.company_id != data.company_id))
    order.company_id = data.company_id
    order.processor_id = data.processor_id
    if order.order_date is None:
        #  L24 (plan điều 61): máy đặt ngày đơn là hôm nay khi lập, giữ ngày cũ khi sửa; ngày gửi lên bị bỏ qua.
        order.order_date = vn_today()
    order.note = data.note
    if data.processor_note is not None:     # hợp đồng 0.9 (điều 67): không gửi là giữ nguyên
        order.processor_note = data.processor_note
    if data.plan_change_note is not None:
        order.plan_change_note = data.plan_change_note
    order.updated_by = actor
    processor_changed = not creating and order_processor_before != data.processor_id
    if not creating:
        bump_content(order)   # L25: mỗi lượt lưu ra số mới, kể cả khi chỉ đổi dòng
    db.flush()
    if creating:
        order.code = f"DHSX{order.id:05d}"
    if processor_changed:
        #  Nhãn do nơi gia công duyệt: đổi nơi thì mọi dòng về Chưa duyệt (hợp đồng 0.9 mục 6.11). Làm trước khi ghi dòng để ô
        #  `label_approval` gửi kèm trong lần lưu này (nếu có quyền) vẫn được ghi đè lên.
        if line_checks.reset_label_approval(db, order.id):
            warnings.append({"code": "label_reset", "field": "processor_id",
                             "message": "Đổi nơi gia công nên duyệt nhãn của mọi dòng về Chưa duyệt"})
            head_changes += ", duyệt nhãn về Chưa duyệt"
    allowed = line_checks.allowed_fields(db, data.company_id, user,
                                         writer=user_has_permission(db, user, ENTITY, "write"))
    dropped, line_notes, priced = _save_lines(db, order, data.lines, products, req_lines, requests, actor,
                                              allowed=allowed, can_write_price=can_write_price)
    if priced:
        from .payable_service import sync_payables

        warnings.extend(sync_payables(db, priced))
    if approval_reset:
        _unlock_dept_infos(db, order.id)
        order.approval_restart = True
        head_changes += ", duyệt lại từ đầu"
    if not order_in_scope(db, user, order, "create" if creating else "write"):
        raise FieldErrors([{"field": "company_id", "message": "Công ty của đơn nằm ngoài phạm vi dữ liệu của bạn"}])
    if not creating and payee_changed:
        #  Công nợ gia công đi theo công ty và nơi gia công của đơn (rà của Agent 4).
        from .payable_service import resync_order

        warnings.extend(resync_order(db, order))
    refresh_order(db, order, actor_user=actor, actor_employee=employee_id,
                  extra_request_ids=_request_ids_of_lines(db, dropped))
    if creating:
        record(db, actor, ENTITY, order.id, "create", "Lập đơn", doc_code=order.code or "", commit=False)
    else:
        record(db, actor, ENTITY, order.id, "update", "Sửa đơn" + head_changes, doc_code=order.code or "",
               commit=False)
    for note in line_notes:   # đơn giá, bốn ô nhãn: mỗi dòng đổi một câu lịch sử
        record(db, actor, ENTITY, order.id, "update", note, doc_code=order.code or "", commit=False)
    if not commit:     # nơi gọi ghi thêm rồi commit một lần (nhân bản, plan điều 58)
        db.flush()
        return order, warnings, approval_reset
    db.commit()
    db.refresh(order)
    return order, warnings, approval_reset


def _head_change_text(db: Session, order: ProductionOrder, data: OrderIn) -> str:
    """Nhật ký sửa đơn ghi rõ đổi nơi gia công, công ty (việc làm đơn phải duyệt lại từ đầu)."""
    from app.modules.company.model import Company
    from app.modules.supplier.model import Supplier

    parts = []
    if order.processor_id != data.processor_id:
        names = dict(db.query(Supplier.id, Supplier.name).filter(
            Supplier.id.in_([order.processor_id, data.processor_id])).all())
        parts.append(f"nơi gia công {names.get(order.processor_id, '')} -> {names.get(data.processor_id, '')}")
    if order.company_id != data.company_id:
        names = dict(db.query(Company.id, Company.name).filter(
            Company.id.in_([order.company_id, data.company_id])).all())
        parts.append(f"công ty {names.get(order.company_id, '')} -> {names.get(data.company_id, '')}")
    return (": " + "; ".join(parts)) if parts else ""


def _save_lines(db: Session, order: ProductionOrder, items: list[OrderLineIn], products: dict, req_lines: dict,
                requests: dict, actor: int, *, allowed: list[str] = (), can_write_price: bool = False
                ) -> tuple[set[int], list[str], list[int]]:
    """Thêm, sửa, bỏ dòng theo danh sách gửi lên. Trả (id các dòng yêu cầu bị bỏ nối để tính lại, câu lịch sử của đơn giá và
    bốn ô nhãn, id dòng đổi đơn giá để tính lại công nợ)."""
    existing = {ln.id: ln for ln in db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)}
    sent_ids = {item.id for item in items if item.id}
    if sent_ids - set(existing):
        raise FieldErrors([{"field": "lines", "message": "Có dòng không thuộc đơn này, tải lại trang rồi sửa lại"}])
    removed = [lid for lid in existing if lid not in sent_ids]
    blocked = line_ids_with_receipts(db, removed)
    if blocked:
        codes = ", ".join(existing[lid].product_code for lid in sorted(blocked))
        raise FieldErrors([{"field": "lines", "message": f"Không bỏ được dòng đã có lần nhập vào sổ: {codes}"}])
    links_by_line: dict[int, list[ProductionOrderLineRequest]] = {}
    if existing:
        for link in db.query(ProductionOrderLineRequest).filter(
                ProductionOrderLineRequest.order_line_id.in_(list(existing))):
            links_by_line.setdefault(link.order_line_id, []).append(link)
    dropped: set[int] = set()
    for lid in removed:
        _delete_line(db, existing[lid], links_by_line.get(lid, []), dropped)
    db.flush()
    for ln in existing.values():
        if ln.id in sent_ids:
            ln.line_no = (ln.line_no or 0) + 1000
    db.flush()
    notes: list[str] = []
    priced: list[int] = []
    for no, item in enumerate(items, start=1):
        line = existing.get(item.id) if item.id else None
        if line is None:
            line = ProductionOrderLine(order_id=order.id, created_by=actor, note="", label_approval=0,
                                       packaging_survey=0, label_plan_ref="", semi_plan_ref="")
            db.add(line)
        line.line_no = no
        line.updated_by = actor
        req_line = req_lines.get(item.request_line_id or 0)
        _fill_line(line, item, products.get(item.product_id), req_line, requests)
        if not item.id and req_line is not None:
            line_checks.prefill_from_request(line, req_line)
        changes = line_checks.apply(line, item.model_dump(include=set(line_checks.FIELDS)), list(allowed))
        price_changed = can_write_price and item.unit_price is not None and line.unit_price != item.unit_price
        if price_changed:
            #  Câu riêng, ĐÚNG khuôn của đường đơn giá (`payable_service.set_price`) để luật che nhật ký
            #  (`core.change_log_read_policy`, đầu câu *Đơn giá gia công dòng*) giấu với người không xem được đơn giá (rà Agent 3).
            old = line.unit_price
            notes.append(f"Đơn giá gia công dòng {no} ({line.product_code}): {_num(old) if old is not None else '(trống)'} -> "
                         f"{_num(item.unit_price)}")
            line.unit_price = item.unit_price
        db.flush()
        if price_changed:
            priced.append(line.id)
        if changes:
            notes.append(f"Dòng {no} ({line.product_code}): " + "; ".join(changes))
        _set_link(db, line, item.request_line_id, item.qty_ordered, links_by_line, dropped)
    return dropped, notes, priced


def _fill_line(line: ProductionOrderLine, item: OrderLineIn, product, req_line, requests: dict) -> None:
    if line.product_id != item.product_id and product is not None:
        line.unit_id = product.stock_unit_id
    line.product_id = item.product_id
    line.product_code = product.code if product is not None else line.product_code
    if line.unit_id is None and product is not None:
        line.unit_id = product.stock_unit_id
    if item.pack_size:
        line.pack_size = item.pack_size
    elif req_line is not None:
        line.pack_size = req_line.pack_size
    elif not line.pack_size:
        line.pack_size = 1
    if req_line is not None:
        req = requests.get(req_line.request_id)
        line.brand_id = req.brand_id if req is not None else line.brand_id
    line.qty_ordered = item.qty_ordered
    line.qty_sample = item.qty_sample
    if item.note is not None:   # hợp đồng 0.9: không gửi là giữ nguyên ghi chú của Sản xuất
        line.note = item.note


def _delete_line(db: Session, line: ProductionOrderLine, links: list[ProductionOrderLineRequest],
                 dropped: set[int]) -> None:
    """Bỏ dòng cùng dòng nối và phần các bộ phận đã ghi (không trông vào xóa dây chuyền của database)."""
    for link in links:
        dropped.add(link.request_line_id)
        db.delete(link)
    db.query(ProductionOrderDeptInfo).filter(ProductionOrderDeptInfo.order_line_id == line.id).delete(
        synchronize_session=False)
    db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id).delete(synchronize_session=False)
    db.delete(line)


def _unlock_dept_infos(db: Session, order_id: int) -> None:
    """Đổi nơi gia công hoặc công ty: bảy bộ phận duyệt lại từ đầu, mở khóa mọi phần bộ phận ghi (plan mục 15, A1 chốt 11)."""
    line_ids = db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id == order_id)
    db.query(ProductionOrderDeptInfo).filter(ProductionOrderDeptInfo.order_line_id.in_(line_ids)).update(
        {ProductionOrderDeptInfo.locked_at: None}, synchronize_session=False)


# ── sửa nhanh ở mọi bước ─────────────────────────────────────────────────────


def patch_order(db: Session, order: ProductionOrder, data: OrderPatchIn, user, *,
                can_edit_owner: bool = True) -> dict | None:
    """Sửa nhanh đầu đơn. L14 (plan điều 70): chỉ Quản lý sản xuất (`can_edit_owner`: có `cancel` trong phạm vi) đổi người
    phụ trách, chọn trong người có quyền ghi đơn của công ty; đơn đã đóng, đã hủy thì không đổi người phụ trách, ghi chú vẫn
    sửa được. Ngày đơn không sửa ở đây (L24)."""
    from .status_box import owner_candidates

    actor = _actor(user)
    #  L24 (plan điều 61): ngày đơn do máy đặt lúc lập, không sửa qua đường này; giá trị gửi lên bị bỏ qua.
    fields = data.model_fields_set - {"order_date"}
    owner_change = "owner_id" in fields and data.owner_id != order.owner_id
    if owner_change and not can_edit_owner:
        raise HTTPException(403, "Chỉ Quản lý sản xuất đổi người phụ trách")
    if owner_change:
        #  Khóa dòng rồi đầu đơn như đóng, hủy đơn (rà Agent 5): lượt đóng, hủy song song đi trước thì lượt này thấy đơn đã đóng.
        order_id = order.id
        lock_order_tree(db, [order_id])
        order = db.get(ProductionOrder, order_id)
        owner_change = data.owner_id != order.owner_id
    if owner_change and is_closed(order):
        raise HTTPException(409, "Đơn đã đóng hoặc đã hủy: không đổi người phụ trách; ghi chú vẫn sửa được")
    errors = []
    if owner_change and (not data.owner_id
                         or data.owner_id not in {p["id"] for p in owner_candidates(db, order)}):
        errors.append({"field": "owner_id", "message": "Chọn người có quyền ghi đơn của công ty này"})
    if errors:
        raise FieldErrors(errors)
    owner_note = ""
    if owner_change:
        from app.modules.employee.model import Employee

        names = dict(db.query(Employee.id, Employee.full_name).filter(
            Employee.id.in_([i for i in (order.owner_id, data.owner_id) if i] or [0])))
        owner_note = (f" (người phụ trách {names.get(order.owner_id, '(trống)') if order.owner_id else '(trống)'} -> "
                      f"{names.get(data.owner_id, '')})")
    for name in ("owner_id", "plan_change_note", "processor_note", "note"):
        if name in fields and (name != "owner_id" or owner_change):
            value = getattr(data, name)
            if name in ("plan_change_note", "processor_note", "note"):
                value = value or ""
            setattr(order, name, value)
    order.updated_by = actor
    bump_content(order)   # L25: đầu đơn là nội dung sửa được
    if owner_change:
        #  Khoản phải trả thuộc phòng của người phụ trách đơn (điều 49): đổi người là khoản đi theo.
        from .payable_service import resync_order

        resync_order(db, order)
    changed = refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user))
    record(db, actor, ENTITY, order.id, "update",
           "Sửa thông tin đơn: " + ", ".join(HEAD_LABELS.get(f, f) for f in sorted(fields)) + owner_note,
           doc_code=order.code or "", commit=False)
    db.commit()
    return changed


DATE_LABELS = {"sent_date": "Ngày gửi đơn NCC", "material_ready_date": "Ngày đủ NVL",
               "expected_date": "Ngày dự kiến NCC có hàng"}
HEAD_LABELS = {"owner_id": "người phụ trách", "order_date": "ngày đơn", "plan_change_note": "ghi chú đổi kế hoạch",
               "processor_note": "ghi chú của nơi gia công", "note": "ghi chú"}


def _day(value) -> str:
    return value.strftime("%d/%m/%Y") if value else "(trống)"


def patch_dates(db: Session, order: ProductionOrder, data: OrderDatesIn, user) -> tuple[dict | None, list[dict]]:
    """Ba ngày mốc. Ngày gửi chỉ nhận khi đơn đủ duyệt; ghi ngày gửi thì máy tính số ngày trễ gửi. Hai ngày sau khi chưa có
    ngày gửi thì nhắc, không chặn (plan điều 26, A1 chốt ở điều 34–37)."""
    actor = _actor(user)
    ensure_open(order)
    fields = data.model_fields_set
    errors = []
    if "sent_date" in fields and data.sent_date is not None:
        if order.approval_state != int(ProductionApprovalState.APPROVED):
            errors.append({"field": "sent_date", "message": "Đơn chưa đủ duyệt nên chưa ghi được ngày gửi đơn"})
        elif data.sent_date > vn_today():
            errors.append({"field": "sent_date", "message": "Ngày gửi đơn không được sau hôm nay"})
    sent_after = data.sent_date if "sent_date" in fields else order.sent_date
    #  A1 chốt cùng L24: ngày đơn do máy đặt nên người lập đơn trễ (đã gửi nơi gia công trước khi lập trên ERP) vẫn ghi được
    #  ngày gửi thật; trước ngày đơn chỉ nhắc, số ngày gửi trễ âm coi là 0 (`order_status`).
    early = ("sent_date" in fields and data.sent_date is not None and order.order_date is not None
             and data.sent_date < order.order_date)
    warnings = [{"code": "sent_before_order", "field": "sent_date",
                 "message": f"Ngày gửi đơn {data.sent_date:%d/%m/%Y} trước ngày đơn {order.order_date:%d/%m/%Y}: đơn "
                            "lập trên ERP sau khi đã gửi nơi gia công, số ngày gửi trễ tính là 0"}] if early else []
    warnings += [{"code": "no_sent_date", "field": name,
                 "message": "Đơn chưa có ngày gửi đơn NCC; ngày này thường ghi sau khi đã gửi đơn"}
                for name in ("material_ready_date", "expected_date")
                if name in fields and getattr(data, name) is not None and sent_after is None]
    if errors:
        raise FieldErrors(errors)
    date_changes = []
    for name in ("sent_date", "material_ready_date", "expected_date"):
        if name in fields and getattr(order, name) != getattr(data, name):
            date_changes.append(f"{DATE_LABELS[name]} {_day(getattr(order, name))} -> {_day(getattr(data, name))}")
        if name in fields:
            setattr(order, name, getattr(data, name))
    order.updated_by = actor
    bump_content(order)   # L25: ngày mốc là nội dung sửa được
    changed = refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user))
    record(db, actor, ENTITY, order.id, "update", "Sửa ngày mốc: " + ("; ".join(date_changes) or "không đổi"),
           doc_code=order.code or "", commit=False)
    db.commit()
    return changed, warnings


#  Plan điều 36: người đang giữ việc duyệt nhánh Sự cố sửa được số mẫu Lab dù không có quyền ghi đơn.
INCIDENT_BRANCH = "SU_CO"


def patch_line(db: Session, order: ProductionOrder, line: ProductionOrderLine, data: OrderLinePatchIn,
               user, *, can_write: bool = True, branch_codes: list[str] | None = None) -> dict | None:
    """Sửa số đặt, số mẫu, ghi chú của dòng ở mọi bước, không phải duyệt lại, có nhật ký (plan mục 15, câu 10).

    Không có quyền ghi đơn mà đang giữ việc duyệt nhánh Sự cố thì chỉ sửa được số mẫu (điều 36). Sửa số đặt lúc đơn đang
    duyệt thì báo những người đã duyệt (điều 21, 36)."""
    actor = _actor(user)
    ensure_open(order)
    fields = data.model_fields_set
    if not can_write:
        if INCIDENT_BRANCH not in (branch_codes or []) or not fields <= {"qty_sample"}:
            raise HTTPException(403, "Bạn chỉ sửa được số mẫu Lab khi đang duyệt phần Sự cố của đơn")
    if "qty_ordered" in fields and (data.qty_ordered is None or data.qty_ordered <= 0):
        raise FieldErrors([{"field": "qty_ordered", "message": "Số đặt phải lớn hơn 0"}])
    changes = []
    if "qty_ordered" in fields and data.qty_ordered != line.qty_ordered:
        changes.append(f"số đặt {_num(line.qty_ordered or ZERO)} -> {_num(data.qty_ordered)}")
        line.qty_ordered = data.qty_ordered
        for link in db.query(ProductionOrderLineRequest).filter(ProductionOrderLineRequest.order_line_id == line.id):
            link.qty = data.qty_ordered
    if "qty_sample" in fields and data.qty_sample is not None and data.qty_sample != line.qty_sample:
        changes.append(f"số mẫu {_num(line.qty_sample or ZERO)} -> {_num(data.qty_sample)}")
        line.qty_sample = data.qty_sample
    if "note" in fields:
        line.note = data.note or ""
    line.updated_by = actor
    bump_content(order)   # L25: dòng là nội dung sửa được
    changed = refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user))
    summary = f"Sửa dòng {line.line_no} ({line.product_code}): " + ("; ".join(changes) or "ghi chú")
    record(db, actor, ENTITY, order.id, "update", summary, doc_code=order.code or "", commit=False)
    if "qty_ordered" in fields and changes and order.approval_state == int(ProductionApprovalState.APPROVING):
        notify_approved(db, order, f"Đơn {order.code}: {summary}", actor)
    db.commit()
    return changed


def notify_approved(db: Session, order: ProductionOrder, body: str, actor: int) -> int:
    """Báo những người đã duyệt (hoặc được giữ kết quả) trong phiên đang chạy của đơn. Trả số thông báo đã ghi."""
    from app.modules.approval.instance_model import TASK_APPROVED, TASK_KEPT, ApprovalTask
    from app.modules.notification.model import Notification
    from app.modules.user.model import User

    instance = bridge.running_instance(db, order.id)
    if instance is None:
        return 0
    employee_ids = {r[0] for r in db.query(ApprovalTask.assignee_employee_id)
                    .filter(ApprovalTask.instance_id == instance.id,
                            ApprovalTask.status.in_((TASK_APPROVED, TASK_KEPT)))}
    users = db.query(User.id).filter(User.employee_id.in_(employee_ids), User.is_active.is_(True)).all() \
        if employee_ids else []
    for (user_id,) in users:
        db.add(Notification(user_id=user_id, title="Đơn hàng sản xuất đổi số đặt khi đang duyệt", body=body,
                            link=f"/production/orders/{order.id}", created_by=actor))
    return len(users)


def add_line(db: Session, order: ProductionOrder, item: OrderLineIn, user) -> tuple[list, dict | None]:
    """Thêm một dòng khi chưa gửi duyệt hoặc bị trả lại. Dùng chung luật của trang sửa đơn."""
    if is_closed(order) or order.approval_state not in LINE_EDIT_APPROVAL:
        raise HTTPException(409, "Chỉ thêm dòng khi đơn chưa gửi duyệt hoặc bị trả lại")
    current = [OrderLineIn(id=ln.id, request_line_id=_link_of(db, ln.id), product_id=ln.product_id,
                           qty_ordered=ln.qty_ordered, qty_sample=ln.qty_sample, pack_size=ln.pack_size, note=ln.note)
               for ln in _lines(db, order.id)]
    item = item.model_copy(update={"id": None})
    body = OrderIn(company_id=order.company_id, processor_id=order.processor_id, order_date=order.order_date,
                   note=order.note, lines=[*current, item])
    _, warnings, _ = save_order(db, order, body, user)
    return [w for w in warnings if w["field"].startswith(f"lines[{len(body.lines)}]") or w["field"] == "lines"], None


def delete_line(db: Session, order: ProductionOrder, line: ProductionOrderLine, user) -> None:
    if is_closed(order) or order.approval_state not in LINE_EDIT_APPROVAL:
        raise HTTPException(409, "Chỉ bỏ dòng khi đơn chưa gửi duyệt hoặc bị trả lại")
    actor = _actor(user)
    if order.line_count <= 1 or db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id).count() <= 1:
        raise HTTPException(400, "Đơn phải còn ít nhất một dòng")
    if line_ids_with_receipts(db, [line.id]):
        raise HTTPException(409, "Dòng đã có lần nhập vào sổ nên không bỏ được")
    dropped: set[int] = set()
    links = db.query(ProductionOrderLineRequest).filter(ProductionOrderLineRequest.order_line_id == line.id).all()
    code, no = line.product_code, line.line_no
    _delete_line(db, line, links, dropped)
    db.flush()
    _renumber(db, order.id)
    refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user),
                  extra_request_ids=_request_ids_of_lines(db, dropped))
    record(db, actor, ENTITY, order.id, "update", f"Bỏ dòng {no} ({code})", doc_code=order.code or "", commit=False)
    db.commit()


def _lines(db: Session, order_id: int) -> list[ProductionOrderLine]:
    return (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order_id)
            .order_by(ProductionOrderLine.line_no).all())


def _link_of(db: Session, line_id: int) -> int | None:
    row = (db.query(ProductionOrderLineRequest.request_line_id)
           .filter(ProductionOrderLineRequest.order_line_id == line_id).first())
    return row[0] if row else None


def _renumber(db: Session, order_id: int) -> None:
    lines = _lines(db, order_id)
    for ln in lines:
        ln.line_no = (ln.line_no or 0) + 1000
    db.flush()
    for no, ln in enumerate(lines, start=1):
        ln.line_no = no
    db.flush()


# ── gửi duyệt ────────────────────────────────────────────────────────────────


def submit_order(db: Session, order: ProductionOrder, user, content_version: int | None = None) -> list[dict]:
    """Gửi duyệt cả đơn. Chưa khai luồng thì không chặn: đơn ở lại *chưa gửi duyệt*, trả cảnh báo `no_flow`. `content_version` là
    số màn đọc lúc tải (plan điều 61 L25): khác số đang lưu thì 409."""
    actor = _actor(user)
    lock_order_tree(db, [order.id])   # hai người cùng gửi, hoặc một người lưu một người gửi, đi lần lượt
    check_fresh(order, content_version)
    ensure_open(order)
    if order.approval_state not in EDITABLE_APPROVAL:
        raise HTTPException(409, "Đơn đang duyệt hoặc đã đủ duyệt")
    lines = _lines(db, order.id)
    errors = []
    if not lines:
        errors.append({"field": "lines", "message": "Đơn chưa có sản phẩm nào"})
    for ln in lines:
        if (ln.qty_ordered or ZERO) <= 0:
            errors.append({"field": f"lines[{ln.line_no}].qty_ordered", "message": f"Dòng {ln.line_no}: chưa có số đặt"})
    if errors:
        raise FieldErrors(errors)
    previous = order.approval_state
    order.approval_state = int(ProductionApprovalState.APPROVING)
    order.updated_by = actor
    db.flush()
    if not bridge.submit_for_approval(db, order, actor):
        order.approval_state = previous
        db.commit()
        return [{"code": "no_flow",
                 "message": "Chưa khai luồng duyệt cho Đơn hàng sản xuất nên đơn chưa được gửi. Nhờ quản trị khai luồng "
                            "ở màn Luồng phê duyệt rồi bấm Gửi duyệt lại."}]
    record(db, actor, ENTITY, order.id, "submit", "Gửi duyệt", doc_code=order.code or "", commit=False)
    db.commit()
    return []


# ── tách đơn ─────────────────────────────────────────────────────────────────


def split_target_query(db: Session, order: ProductionOrder):
    """Đơn đích hợp lệ: cùng công ty, cùng nơi gia công, chưa gửi, chưa gửi duyệt, chưa hủy, chưa đóng."""
    return (db.query(ProductionOrder)
            .filter(ProductionOrder.id != order.id, ProductionOrder.is_deleted.is_(False),
                    ProductionOrder.company_id == order.company_id,
                    ProductionOrder.processor_id == order.processor_id, ProductionOrder.sent_date.is_(None),
                    ProductionOrder.approval_state == int(ProductionApprovalState.NOT_SUBMITTED),
                    ProductionOrder.status != int(ProductionOrderStatus.CANCELLED),
                    ProductionOrder.closed_at.is_(None)))


def split_disabled_reason(order: ProductionOrder, line_count: int) -> str:
    if is_closed(order):
        return "Đơn đã đóng hoặc đã hủy"
    if order.sent_date is not None:
        return "Đơn đã gửi nơi gia công nên không tách được"
    if line_count < 2:
        return "Đơn chỉ có một dòng"
    return ""


def split_order(db: Session, order: ProductionOrder, line_ids: list[int], target_id: int | None,
                user) -> ProductionOrder:
    actor = _actor(user)
    employee_id = _employee_id(db, user)
    order_id = order.id
    lock_order_tree(db, [order_id, target_id])   # hai người cùng tách một đơn đi lần lượt; dòng trước đầu đơn
    order = db.get(ProductionOrder, order_id)
    lines = _lines(db, order.id)
    reason = split_disabled_reason(order, len(lines))
    if reason:
        raise HTTPException(409, reason)
    moving = [ln for ln in lines if ln.id in set(line_ids)]
    if len(moving) != len(set(line_ids)):
        raise HTTPException(400, "Có dòng không thuộc đơn này, tải lại trang rồi chọn lại")
    if len(moving) == len(lines):
        raise HTTPException(400, "Phải giữ lại ít nhất một dòng ở đơn gốc")
    if target_id:
        target = split_target_query(db, order).filter(ProductionOrder.id == target_id).first()
        if target is None:
            raise HTTPException(400, "Đơn đích phải cùng công ty, cùng nơi gia công, chưa gửi và chưa gửi duyệt")
    else:
        target = ProductionOrder(company_id=order.company_id, processor_id=order.processor_id,
                                 order_date=order.order_date, owner_id=order.owner_id, note=order.note,
                                 split_from_id=order.id, created_by=actor, status=int(ProductionOrderStatus.NOT_SENT),
                                 status_mode=int(StatusChangeMode.AUTO),
                                 approval_state=int(ProductionApprovalState.NOT_SUBMITTED))
        db.add(target)
        db.flush()
        target.code = f"DHSX{target.id:05d}"
    if target_id:
        moving_rl = {r[0] for r in db.query(ProductionOrderLineRequest.request_line_id).filter(
            ProductionOrderLineRequest.order_line_id.in_([ln.id for ln in moving]))}
        clash = (db.query(ProductionOrderLine.product_code)
                 .join(ProductionOrderLineRequest, ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id)
                 .filter(ProductionOrderLine.order_id == target.id,
                         ProductionOrderLineRequest.request_line_id.in_(moving_rl or {0})).first())
        if clash is not None:
            raise FieldErrors([{"field": "target_order_id",
                                "message": f"Đơn đích đã có dòng {clash[0]} của cùng dòng yêu cầu; chọn đơn khác "
                                           "hoặc tách sang đơn mới"}])
    start_no = (db.query(ProductionOrderLine.line_no).filter(ProductionOrderLine.order_id == target.id)
                .order_by(ProductionOrderLine.line_no.desc()).limit(1).scalar() or 0)
    for offset, ln in enumerate(moving, start=1):
        ln.order_id = target.id
        ln.line_no = start_no + 1000 + offset
        ln.updated_by = actor
    db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id.in_([ln.id for ln in moving])).update(
        {ProductionReceipt.order_id: target.id}, synchronize_session=False)
    #  Plan điều 35: phần các bộ phận đã ghi đi theo dòng nhưng mở khóa, đơn đích duyệt lại.
    db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.order_line_id.in_([ln.id for ln in moving])).update(
        {ProductionOrderDeptInfo.locked_at: None}, synchronize_session=False)
    db.flush()
    for offset, ln in enumerate(sorted(moving, key=lambda x: x.line_no), start=1):
        ln.line_no = start_no + offset
    _renumber(db, order.id)
    bump_content(order)   # L25: dòng của cả hai đơn đổi (bốn ô nhãn đi theo dòng, cùng nơi gia công nên giữ nguyên)
    if target_id:
        bump_content(target)
    refresh_order(db, order, actor_user=actor, actor_employee=employee_id)
    refresh_order(db, target, actor_user=actor, actor_employee=employee_id)
    moved = ", ".join(ln.product_code for ln in moving)
    record(db, actor, ENTITY, order.id, "update", f"Tách dòng {moved} sang đơn {target.code}",
           doc_code=order.code or "", commit=False)
    record(db, actor, ENTITY, target.id, "update", f"Nhận dòng {moved} tách từ đơn {order.code}",
           doc_code=target.code or "", commit=False)
    db.commit()
    db.refresh(target)
    return target


# ── trạng thái tay, trả về tự động, đóng, mở lại ────────────────────────────


def set_status(db: Session, order: ProductionOrder, status: int, reason: str, user,
               can_cancel: bool) -> tuple[dict | None, list[dict]]:
    """Đổi trạng thái tay kèm lý do. *Hủy đơn* và mọi thay đổi trên đơn đã hủy cần quyền hủy (Quản lý sản xuất)."""
    from .status_box import reason_required

    actor = _actor(user)
    employee_id = _employee_id(db, user)
    try:
        target = ProductionOrderStatus(status)
    except ValueError:
        raise FieldErrors([{"field": "status", "message": "Trạng thái không có trong danh sách"}]) from None
    #  Plan điều 70: lý do chỉ bắt buộc với Tạm ngưng, Chờ phương án, Hủy đơn.
    reason = require_reason(reason) if reason_required(target) else (reason or "").strip()
    order_id = order.id
    lock_order_tree(db, [order_id])   # hủy đơn trong lúc người khác lưu lần nhập: lượt lưu chờ rồi thấy đơn đã hủy
    order = db.get(ProductionOrder, order_id)
    if target in NOT_MANUAL_STATUSES:
        raise FieldErrors([{"field": "status", "message": "Hoàn thành đi qua nút Đóng đơn"}])
    cancelling = target == ProductionOrderStatus.CANCELLED
    if (cancelling or order.status == int(ProductionOrderStatus.CANCELLED)) and not can_cancel:
        raise HTTPException(403, "Chỉ Quản lý sản xuất hủy đơn hoặc đổi trạng thái đơn đã hủy")
    if order.closed_at is not None:
        raise HTTPException(409, "Đơn đã đóng. Quản lý sản xuất mở lại đơn rồi mới đổi trạng thái")
    warnings = []
    if cancelling and order_has_receipts(db, order.id):
        warnings.append({"code": "has_receipts",
                         "message": "Đơn đã có hàng nhập vào sổ. Số đã nhận về vẫn tính vào tiến độ yêu cầu, "
                                    "phần chưa nhận quay lại Chờ lên đơn"})
    before = order.status
    changed = None
    if before != int(target):
        changed = {"from_label": status_label(before), "to_label": status_label(int(target))}
    #  Điều 70: nhớ trạng thái tự động lúc đặt tay, để về sau nhắc khi tiến độ đã sang bước khác (không tự đè).
    db.flush()
    auto_now = int(auto_status(facts_of(db, order)))
    write_log(db, order, before, int(target), StatusChangeMode.MANUAL, reason, actor, employee_id)
    order.status = int(target)
    order.status_mode = int(StatusChangeMode.MANUAL)
    order.status_auto_at_manual = auto_now
    order.status_reason = reason.strip()[:500]
    order.status_set_by = employee_id
    order.status_set_at = datetime.utcnow()
    order.updated_by = actor
    if cancelling:
        bridge.withdraw_if_running(db, order, actor, reason)
    refresh_order(db, order, actor_user=actor, actor_employee=employee_id)
    if cancelling:
        record(db, actor, ENTITY, order.id, "cancel", reason.strip(), doc_code=order.code or "", commit=False)
    else:
        record(db, actor, ENTITY, order.id, "update", f"Đổi trạng thái sang {status_label(int(target))}"
               + (f": {reason}" if reason else ""), doc_code=order.code or "", commit=False)
    db.commit()
    return changed, warnings


def back_to_auto(db: Session, order: ProductionOrder, user, can_cancel: bool) -> tuple[dict | None, list[dict]]:
    """Bỏ đặt tay, máy tính lại ngay. Khôi phục đơn đã hủy mà dòng yêu cầu đã lên đơn khác thì nhắc vượt số."""
    actor = _actor(user)
    employee_id = _employee_id(db, user)
    if order.status == int(ProductionOrderStatus.CANCELLED) and not can_cancel:
        raise HTTPException(403, "Chỉ Quản lý sản xuất trả về tự động cho đơn đã hủy")
    if order.status_mode == int(StatusChangeMode.AUTO):
        raise HTTPException(409, "Đơn đang ở trạng thái tự động")
    before = order.status
    db.flush()
    new_status = int(auto_status(facts_of(db, order)))
    write_log(db, order, before, new_status, StatusChangeMode.BACK_TO_AUTO, "", actor, employee_id)
    order.status = new_status
    order.status_mode = int(StatusChangeMode.AUTO)
    order.status_auto_at_manual = None
    order.status_reason = ""
    order.status_set_by = None
    order.status_set_at = datetime.utcnow()
    order.updated_by = actor
    refresh_order(db, order, actor_user=actor, actor_employee=employee_id)
    record(db, actor, ENTITY, order.id, "update", f"Trả về tự động: {status_label(order.status)}",
           doc_code=order.code or "", commit=False)
    warnings = over_ordered_warnings(db, order) if before == int(ProductionOrderStatus.CANCELLED) else []
    db.commit()
    if before == order.status:
        return None, warnings
    return {"from_label": status_label(before), "to_label": status_label(order.status)}, warnings


def fully_received(lines: list[ProductionOrderLine]) -> bool:
    """Nhận về đủ tính theo số đặt; số mẫu Lab không tính (plan mục 5.1)."""
    return bool(lines) and all((ln.qty_received or ZERO) >= (ln.qty_ordered or ZERO) for ln in lines)


def can_close(order: ProductionOrder, lines: list[ProductionOrderLine]) -> bool:
    """Đóng đơn khi đã nhận về ít nhất một phần; đơn chưa nhận gì hoặc đã hủy thì không (phiếu M7-01b, T27)."""
    return not is_closed(order) and any((ln.qty_received or ZERO) > 0 for ln in lines)


def close_order(db: Session, order: ProductionOrder, reason: str, user) -> tuple[dict | None, list[dict]]:
    order_id = order.id
    lock_order_tree(db, [order_id])   # hai người cùng bấm thì người sau thấy bản người trước; dòng trước đầu đơn
    order = db.get(ProductionOrder, order_id)
    actor = _actor(user)
    ensure_open(order)
    lines = _lines(db, order.id)
    if not can_close(order, lines):
        raise HTTPException(409, "Đơn chưa nhận về hàng nào. Không làm nữa thì Quản lý sản xuất chọn Hủy đơn")
    full = fully_received(lines)
    if not full and not (reason or "").strip():
        raise FieldErrors([{"field": "reason", "message": "Đơn chưa nhận về đủ nên phải ghi lý do đóng"}])
    warnings = []
    mismatch = [ln.product_code for ln in lines
                if len({ln.qty_produced or ZERO, ln.qty_invoiced or ZERO, ln.qty_received or ZERO}) > 1]
    if mismatch:
        warnings.append({"code": "numbers_mismatch",
                         "message": "Số đã sản xuất, có hóa đơn, đã nhận về chưa khớp nhau ở: " + ", ".join(mismatch)})
    order.closed_at = datetime.utcnow()
    order.close_reason = (reason or "").strip()[:500]
    order.status_mode = int(StatusChangeMode.AUTO)
    order.status_auto_at_manual = None
    order.status_reason = ""
    order.status_set_by = None
    order.updated_by = actor
    changed = refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user))
    record(db, actor, ENTITY, order.id, "update", "Đóng đơn" + (f": {order.close_reason}" if order.close_reason else ""),
           doc_code=order.code or "", commit=False)
    db.commit()
    return changed, warnings


def reopen_order(db: Session, order: ProductionOrder, user) -> tuple[dict | None, list[dict]]:
    """Mở lại đơn đã đóng: phần thiếu lại tính là đã lên đơn (điều 41); dòng yêu cầu đã lên nơi khác thì nhắc vượt."""
    order_id = order.id
    lock_order_tree(db, [order_id])   # hai người cùng bấm thì người sau thấy bản người trước; dòng trước đầu đơn
    order = db.get(ProductionOrder, order_id)
    actor = _actor(user)
    if order.closed_at is None:
        raise HTTPException(409, "Đơn chưa đóng")
    order.closed_at = None
    order.close_reason = ""
    order.status_mode = int(StatusChangeMode.AUTO)
    order.status_set_by = None
    order.updated_by = actor
    changed = refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user))
    record(db, actor, ENTITY, order.id, "update", "Mở lại đơn", doc_code=order.code or "", commit=False)
    warnings = over_ordered_warnings(db, order)
    db.commit()
    return changed, warnings


# ── bỏ phần còn lại của dòng yêu cầu ─────────────────────────────────────────


def skip_request_line(db: Session, line: ProductionRequestLine, reason: str, user) -> None:
    """Bỏ đúng số còn chờ lúc bấm (plan điều 19)."""
    line_id = line.id
    lock_fresh(db, ProductionRequestLine, [line_id])   # hai người cùng bấm thì người sau thấy bản người trước
    line = db.get(ProductionRequestLine, line_id)
    actor = _actor(user)
    reason = require_reason(reason)
    req = db.get(ProductionRequest, line.request_id)
    if req is None or req.status not in ORDERABLE_REQUEST_STATUSES:
        raise HTTPException(409, "Yêu cầu chưa duyệt hoặc đã xong")
    waiting = waiting_qty(line)
    if waiting <= 0:
        raise HTTPException(409, "Dòng không còn số chờ lên đơn")
    line.qty_skipped = (line.qty_skipped or ZERO) + waiting
    line.skip_reason = reason.strip()[:500]
    line.skipped_by = _employee_id(db, user)
    line.skipped_at = datetime.utcnow()
    line.updated_by = actor
    recompute_requests(db, [line.request_id])
    record(db, actor, "production_request", line.request_id, "update",
           f"Bỏ phần còn lại {_num(waiting)} của dòng {line.line_no} ({line.product_code}): {line.skip_reason}",
           doc_code=req.code or "", commit=False)
    db.commit()


def restore_request_line(db: Session, line: ProductionRequestLine, user) -> None:
    line_id = line.id
    lock_fresh(db, ProductionRequestLine, [line_id])   # hai người cùng bấm thì người sau thấy bản người trước
    line = db.get(ProductionRequestLine, line_id)
    actor = _actor(user)
    if (line.qty_skipped or ZERO) <= 0:
        raise HTTPException(409, "Dòng không có phần đã bỏ")
    req = db.get(ProductionRequest, line.request_id)
    restored = line.qty_skipped
    line.qty_skipped = ZERO
    line.skip_reason = ""
    line.skipped_by = None
    line.skipped_at = None
    line.updated_by = actor
    recompute_requests(db, [line.request_id])
    record(db, actor, "production_request", line.request_id, "update",
           f"Hoàn lại phần đã bỏ {_num(restored)} của dòng {line.line_no} ({line.product_code})",
           doc_code=(req.code if req else "") or "", commit=False)
    db.commit()


COPY_MAX_LINES = 200   # bằng trần dòng của OrderIn / RequestIn


def copy_order(db: Session, src: ProductionOrder, user) -> ProductionOrder:
    """Nhân bản (plan điều 58): lập đơn NHÁP mới qua đúng `save_order` (kiểm công ty trong phạm vi tạo, mã hàng, nơi gia công
    như bấm Lưu). Dòng KHÔNG gắn yêu cầu cũ, nên số đã lên đơn của yêu cầu không đổi. Chép công ty, nơi gia công, ghi chú; ở
    dòng: mã, thương hiệu, đơn vị, quy cách, số đặt, số mẫu, ghi chú; đơn giá chỉ khi người bấm có `production_price.read`.
    Ngày đơn hôm nay, người phụ trách là người bấm. Ghi lịch sử hai bên."""
    from .schema import OrderIn, OrderLineIn

    lines = _lines(db, src.id)
    if len(lines) > COPY_MAX_LINES:
        raise FieldErrors([{"field": "lines", "message": f"Đơn có {len(lines)} dòng, quá {COPY_MAX_LINES} dòng của một "
                                                         "đơn nên không nhân bản được; lập đơn mới rồi chép từng phần"}])
    data = OrderIn(company_id=src.company_id, processor_id=src.processor_id, order_date=vn_today(), note=src.note or "",
                   lines=[OrderLineIn(product_id=ln.product_id, qty_ordered=ln.qty_ordered or 0,
                                      qty_sample=ln.qty_sample or 0, pack_size=max(int(ln.pack_size or 1), 1),
                                      note=ln.note or "") for ln in lines])
    from app.modules.supplier.model import Supplier

    processor = db.get(Supplier, src.processor_id)
    if processor is None or not processor.is_processor or not processor.is_active:
        #  Câu báo nêu đúng nơi gia công (A1 28/12), thay câu chung của trang lập. Mã hàng ngừng dùng vẫn ra nháp như trang lập.
        name = f"{processor.code} {processor.name}".strip() if processor is not None else str(src.processor_id)
        raise FieldErrors([{"field": "processor_id",
                            "message": f"Nơi gia công {name} đã khóa hoặc không còn là nơi gia công; chọn nơi khác ở trang lập đơn"}])
    #  Một giao dịch (rà Agent 4): lập đơn chưa commit, ghi thương hiệu, đơn vị, đơn giá và lịch sử, rồi mới commit; hỏng giữa
    #  chừng thì không để lại đơn nháp thiếu thông tin.
    new, _warnings, _reset = save_order(db, None, data, user, commit=False)
    from .common import price_in_scope

    with_price = price_in_scope(db, user, src.id, "read")   # phạm vi công ty của khóa đơn giá (A1 chốt 29/12)
    actor = _actor(user)
    for target, origin in zip(_lines(db, new.id), lines):
        #  Hàm lập lấy thương hiệu theo yêu cầu, đơn vị theo mã; dòng nhân bản không gắn yêu cầu nên giữ đúng của dòng gốc.
        target.brand_id = origin.brand_id
        target.unit_id = origin.unit_id or target.unit_id
        if with_price and origin.unit_price is not None:
            target.unit_price = origin.unit_price
        target.updated_by = actor
    record(db, actor, ENTITY, src.id, "update", f"Nhân bản thành đơn {new.code}", doc_code=src.code or "", commit=False)
    record(db, actor, ENTITY, new.id, "update", f"Nhân bản từ đơn {src.code}", doc_code=new.code or "", commit=False)
    db.commit()
    db.refresh(new)
    return new
