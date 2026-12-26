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
    return f.expected_date is not None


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
    order.send_delay_days = (order.sent_date - order.order_date).days if order.sent_date and order.order_date else None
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
