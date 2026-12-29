"""Trạng thái máy tự đặt của Đơn hàng sản xuất và hàm làm tươi đơn (plan mục 5.1, thiết kế dữ liệu mục 6).

Máy chỉ tự đặt sáu trạng thái; luật là một bảng, mỗi luật một hàm nhỏ, xét từ trên xuống, gặp luật đúng đầu tiên thì dừng. Bật
tự động thêm một trạng thái là thêm một dòng vào `AUTO_RULES`, không đụng luật khác.

Đơn đặt tay (`status_mode` 2) thì máy không đè cho tới khi người dùng bấm *Trả về tự động*; đơn *Hủy đơn* luôn là đặt tay.
`refresh_order` là chỗ duy nhất ghi các cột máy cộng của đơn (số dòng, ba tổng số lượng) và trạng thái tự động, rồi gọi hàm
tính lại yêu cầu cho các yêu cầu bị chạm. Không commit.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable

from sqlalchemy.orm import Session

from app.core.production_codes import (PRODUCTION_ORDER_STATUS_LABELS, DeptCommonState, ProductionOrderStatus,
                                       StatusChangeMode)

from .model import (ProductionDept, ProductionOrder, ProductionOrderDeptInfo, ProductionOrderLine,
                    ProductionOrderLineRequest, ProductionRequestLine, ProductionStatusLog)
from .recompute import recompute_requests

ZERO = Decimal("0")


@dataclass(frozen=True)
class OrderFacts:
    """Những gì luật tự động cần biết về đơn, đọc sẵn một lần."""

    closed: bool
    has_received: bool
    expected_date: object
    sent_date: object
    legal_missing: bool


def _completed(f: OrderFacts) -> bool:
    return f.closed


def _receiving(f: OrderFacts) -> bool:
    return f.has_received


def _scheduled(f: OrderFacts) -> bool:
    #  Plan điều 73: cần CẢ ngày gửi đơn và ngày dự kiến. Từ điều 72 đơn nháp, đơn đang duyệt ghi được ngày dự kiến; chưa gửi
    #  thì vẫn *Chưa gửi đơn* hoặc *Bổ sung Pháp lý*, xóa ngày gửi thì quay về.
    return f.sent_date is not None and f.expected_date is not None


def _no_schedule(f: OrderFacts) -> bool:
    return f.sent_date is not None


def _legal_supplement(f: OrderFacts) -> bool:
    return f.sent_date is None and f.legal_missing


AUTO_RULES: tuple[tuple[ProductionOrderStatus, Callable[[OrderFacts], bool]], ...] = (
    (ProductionOrderStatus.COMPLETED, _completed),
    (ProductionOrderStatus.RECEIVING, _receiving),
    (ProductionOrderStatus.SCHEDULED, _scheduled),
    (ProductionOrderStatus.NO_SCHEDULE, _no_schedule),
    (ProductionOrderStatus.LEGAL_SUPPLEMENT, _legal_supplement),
)


def auto_status(facts: OrderFacts) -> ProductionOrderStatus:
    for status, rule in AUTO_RULES:
        if rule(facts):
            return status
    return ProductionOrderStatus.NOT_SENT


def status_label(value: int | None) -> str:
    try:
        return PRODUCTION_ORDER_STATUS_LABELS[ProductionOrderStatus(value)]
    except (ValueError, TypeError):
        return ""


def legal_missing(db: Session, order_id: int) -> bool:
    """Pháp lý để ít nhất một dòng ở *Chưa đủ TT duyệt*."""
    from .dept_seed import LEGAL_DEPT

    row = (db.query(ProductionOrderDeptInfo.id)
           .join(ProductionDept, ProductionDept.id == ProductionOrderDeptInfo.dept_id)
           .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderDeptInfo.order_line_id)
           .filter(ProductionOrderLine.order_id == order_id, ProductionDept.code == LEGAL_DEPT,
                   ProductionOrderDeptInfo.state == int(DeptCommonState.NOT_ENOUGH))
           .first())
    return row is not None


def facts_of(db: Session, order: ProductionOrder) -> OrderFacts:
    return OrderFacts(closed=order.closed_at is not None, has_received=(order.qty_received_total or ZERO) > 0,
                      expected_date=order.expected_date, sent_date=order.sent_date,
                      legal_missing=legal_missing(db, order.id))


def write_log(db: Session, order: ProductionOrder, from_status: int, to_status: int, mode: StatusChangeMode,
              reason: str, actor_user: int, actor_employee: int | None) -> None:
    db.add(ProductionStatusLog(order_id=order.id, from_status=from_status or 0, to_status=to_status, mode=int(mode),
                               reason=(reason or "")[:500], actor_id=actor_employee or None, created_by=actor_user))


def request_ids_of_order(db: Session, order_id: int) -> list[int]:
    rows = (db.query(ProductionRequestLine.request_id).distinct()
            .join(ProductionOrderLineRequest, ProductionOrderLineRequest.request_line_id == ProductionRequestLine.id)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
            .filter(ProductionOrderLine.order_id == order_id))
    return [r[0] for r in rows]


def refresh_order(db: Session, order: ProductionOrder, *, actor_user: int = 0, actor_employee: int | None = None,
                  extra_request_ids: list[int] | None = None) -> dict | None:
    """Cộng lại số của đơn, đặt trạng thái tự động (nếu đơn đang tự động), tính lại các yêu cầu bị chạm.

    Trả `{"from_label", "to_label"}` khi trạng thái đổi, `None` khi không. `extra_request_ids` là các yêu cầu từng nối với
    đơn mà nay đã bỏ (dòng bị xóa, chuyển sang đơn khác) để chúng cũng được tính lại.
    """
    db.flush()
    lines = db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id).all()
    order.line_count = len(lines)
    order.qty_ordered_total = sum((ln.qty_ordered or ZERO for ln in lines), ZERO)
    order.qty_produced_total = sum((ln.qty_produced or ZERO for ln in lines), ZERO)
    order.qty_received_total = sum((ln.qty_received or ZERO for ln in lines), ZERO)
    #  Ngày gửi trước ngày đơn (đơn lập trễ trên ERP, A1 chốt cùng L24): số ngày gửi trễ coi là 0, không âm.
    order.send_delay_days = (max((order.sent_date - order.order_date).days, 0)
                             if order.sent_date and order.order_date else None)
    changed = None
    if order.status_mode == int(StatusChangeMode.AUTO) and order.status != int(ProductionOrderStatus.CANCELLED):
        new_status = int(auto_status(facts_of(db, order)))
        if new_status != order.status:
            changed = {"from_label": status_label(order.status), "to_label": status_label(new_status)}
            write_log(db, order, order.status, new_status, StatusChangeMode.AUTO, "", actor_user, actor_employee)
            order.status = new_status
            order.status_set_at = datetime.utcnow()
    recompute_requests(db, set(request_ids_of_order(db, order.id)) | set(extra_request_ids or []))
    return changed


#  Loại lần nhập cộng vào số nào của dòng đơn (thiết kế dữ liệu mục 7, bảng cuối).
_PRODUCED_KINDS = (1, 2, 3)      # nhập thành phẩm, nhập mẫu, nhập dư
_BRING_HOME_KIND = 4             # nhận về kho công ty
_RETURN_KIND = 5                 # trả hàng về kho nơi gia công


def apply_receipt_totals(db: Session, order_line_ids) -> list[dict]:
    """Chuỗi tính lại sau khi lần nhập vào sổ (thiết kế mục 6): cộng `posted_qty` của các lần nhập chưa bỏ vào bốn số của dòng
    đơn, ghi ngày nhập gần nhất của đơn, rồi `refresh_order` (số của đơn, trạng thái tự động, yêu cầu). Không commit.

    Hàm đồng bộ lần nhập (`receipt_sync.py`) gọi hàm này trong cùng giao dịch, sau khi đã ghi `posted_qty` và `state`.
    `qty_produced` = loại 1, 2, 3; `qty_invoiced` = loại 1, 2, 3 có số hóa đơn; `qty_received` = loại 4 trừ loại 5;
    `qty_returned` = loại 5. Trả cảnh báo công nợ (`payable_has_payment`) để luồng nhập kho báo người dùng.
    """
    from .model import ProductionReceipt

    ids = sorted({int(i) for i in order_line_ids if i})
    if not ids:
        return []
    db.flush()
    #  Khóa dòng đơn: hai lượt cộng cùng một dòng đi lần lượt. KHÔNG khóa các lần nhập (hàm đồng bộ đang giữ khóa lần nhập
    #  của nó và chờ khóa dòng này: khóa ngược chiều là khóa chéo). Gọi làm câu ĐẦU của một giao dịch mới thì câu đọc sau
    #  thấy mọi lần nhập đã ghi xong (MySQL REPEATABLE READ chụp ảnh ở câu đọc thường đầu tiên); xem `settle_line_totals`.
    lines = (db.query(ProductionOrderLine).filter(ProductionOrderLine.id.in_(ids))
             .order_by(ProductionOrderLine.id).with_for_update().all())
    sums = {ln.id: {"produced": ZERO, "invoiced": ZERO, "received": ZERO, "returned": ZERO} for ln in lines}
    for line_id, kind, qty, invoice_no in (
            db.query(ProductionReceipt.order_line_id, ProductionReceipt.kind,
                     ProductionReceipt.posted_qty, ProductionReceipt.invoice_no)
            #  Cộng `posted_qty` của MỌI lần nhập, kể cả lần đã bỏ mà phiếu chưa gỡ được (còn trong sổ kho); lần gỡ xong
            #  có `posted_qty` 0 nên tự ra ngoài (thiết kế 4.6, rà ráp của Agent 6).
            .filter(ProductionReceipt.order_line_id.in_(ids))):
        bucket = sums.get(line_id)
        if bucket is None:
            continue
        qty = qty or ZERO
        if kind in _PRODUCED_KINDS:
            bucket["produced"] += qty
            if (invoice_no or "").strip():
                bucket["invoiced"] += qty
        elif kind == _BRING_HOME_KIND:
            bucket["received"] += qty
        elif kind == _RETURN_KIND:
            bucket["received"] -= qty
            bucket["returned"] += qty
    order_ids = set()
    for ln in lines:
        bucket = sums[ln.id]
        ln.qty_produced, ln.qty_invoiced = bucket["produced"], bucket["invoiced"]
        ln.qty_received, ln.qty_returned = bucket["received"], bucket["returned"]
        order_ids.add(ln.order_id)
    #  Ngày nhập gần nhất tính trên MỌI dòng của đơn, không chỉ các dòng lượt này (lượt một dòng không kéo lùi ngày của đơn).
    #  *NCC nhập kho gần nhất* là ngày nơi gia công làm ra hàng: chỉ thành phẩm, mẫu, dư (A1 29/12: nhập thành phẩm 20/12, nhận về
    #  25/12 thì ra 20/12). Ngày nhận về kho công ty là trường riêng `last_return_date` (gói đơn tính lúc đọc).
    from sqlalchemy import func

    last_date = dict(db.query(ProductionReceipt.order_id, func.max(ProductionReceipt.doc_date))
                     .filter(ProductionReceipt.order_id.in_(order_ids or [0]), ProductionReceipt.posted_qty > 0,
                             ProductionReceipt.kind.in_(tuple(_PRODUCED_KINDS)))
                     .group_by(ProductionReceipt.order_id).all())
    for order in db.query(ProductionOrder).filter(ProductionOrder.id.in_(order_ids)):
        order.last_receipt_date = last_date.get(order.id)
        refresh_order(db, order)
    #  Công nợ nơi gia công (plan điều 25, 49): khoản phải trả đi theo `posted_qty` của lần nhập.
    from .payable_service import sync_payables

    return sync_payables(db, ids)


def settle_line_totals(db: Session, order_line_ids) -> list[dict]:
    """Cộng lại số của dòng đơn trong một giao dịch MỚI và commit (rà ráp lượt ba của Agent 6). Hàm đồng bộ cộng trong giao
    dịch của nó, có thể không thấy lần nhập người khác vừa ghi; lượt chốt này chạy sau cùng nên người xong sau cùng ra đúng số."""
    db.commit()
    warnings = apply_receipt_totals(db, order_line_ids)
    db.commit()
    return warnings
