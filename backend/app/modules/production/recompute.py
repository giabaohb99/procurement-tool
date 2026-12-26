"""Tính lại các số cộng sẵn của yêu cầu sản xuất (thiết kế dữ liệu mục 6).

Một chỗ duy nhất ghi các cột *máy cộng* của yêu cầu và dòng yêu cầu. Đơn đổi (lên đơn, sửa số đặt, hủy, đổi trạng thái) và lần
nhập vào sổ (lát d) đều gọi `recompute_requests` với id các yêu cầu bị chạm, trong cùng giao dịch, không tự commit.

Luật số (plan mục 15 điều 18, 19, 20):
- Phần của một dòng đơn dành cho dòng yêu cầu chia theo `qty` của bảng nối trên số đặt của dòng đơn (giai đoạn này một dòng
  đơn một dòng nối nên tỷ lệ là 1).
- Đơn đã hủy hoặc đã đóng (điều 20, 41): số đã nhận về **vẫn tính**; số đã lên đơn của nó chỉ còn bằng phần đã nhận, phần
  chưa nhận quay lại chờ lên đơn. Ví dụ đặt 2.100, nhận 500, đóng: 1.600 quay lại chờ.
- Số còn chờ lên đơn = `qty - qty_ordered - qty_skipped`.
- Phần trăm đã nhận về của yêu cầu = trung bình phần trăm từng dòng trên số còn hiệu lực, mỗi dòng chặn 100 (điều 28).
- Yêu cầu *Hoàn thành* khi mọi dòng xong (plan mục 5.2): không còn số chờ lên đơn (lên hết hoặc phần còn lại đã bỏ) và mọi
  đơn chứa dòng đã đóng hoặc đã hủy.
"""
from collections import defaultdict
from decimal import Decimal
from typing import Iterable

from sqlalchemy.orm import Session

from app.core.production_codes import (CLOSED_ORDER_STATUSES, ProductionOrderStatus, ProductionRequestStatus,
                                       RequestBlockedFlag)

from .model import ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionRequest, ProductionRequestLine

ZERO = Decimal("0")
QTY_STEP = Decimal("0.001")
#  Trạng thái đơn làm yêu cầu *đang vướng*, và bit tương ứng.
BLOCKING_ORDER_STATUSES = {
    ProductionOrderStatus.PAUSED: RequestBlockedFlag.PAUSED,
    ProductionOrderStatus.LEGAL_SUPPLEMENT: RequestBlockedFlag.LEGAL,
    ProductionOrderStatus.WAIT_PLAN: RequestBlockedFlag.WAIT_PLAN,
}
#  Yêu cầu ở ba trạng thái này thì máy tự chuyển giữa chúng; các trạng thái khác (nháp, chờ duyệt, trả lại, hủy) không đụng.
AUTO_REQUEST_STATUSES = {ProductionRequestStatus.APPROVED, ProductionRequestStatus.IN_PROGRESS,
                         ProductionRequestStatus.COMPLETED}


def waiting_qty(line: ProductionRequestLine) -> Decimal:
    """Số còn chờ lên đơn của dòng yêu cầu, không âm."""
    #  Ba số lẻ như mọi ô số lượng (số 0 không ra "0").
    return max((line.qty or ZERO) - (line.qty_ordered or ZERO) - (line.qty_skipped or ZERO), ZERO).quantize(QTY_STEP)


def received_pct(lines: list[ProductionRequestLine]) -> Decimal:
    """Plan điều 28: trung bình phần trăm đã nhận về của từng dòng, mỗi dòng chặn trên ở 100; không cộng số lượng các dòng
    vì khác đơn vị. Mẫu số là số còn hiệu lực (`qty - qty_skipped`, A1 chốt); dòng bỏ hết hoặc số lượng 0 không tính.
    Ví dụ dòng 5.000 nhận đủ, dòng 1.000 chưa nhận: 50,00. Dòng cần 5.000, bỏ 2.000, nhận 3.000: 100,00."""
    pcts = []
    for ln in lines:
        effective = (ln.qty or ZERO) - (ln.qty_skipped or ZERO)
        if effective > 0:
            pcts.append(min((ln.qty_received or ZERO) * 100 / effective, Decimal("100")))
    if not pcts:
        return ZERO
    return (sum(pcts, ZERO) / len(pcts)).quantize(Decimal("0.01"))


def _share(link_qty: Decimal, line_qty: Decimal) -> Decimal:
    if not line_qty or line_qty <= 0:
        return Decimal("1")
    return min((link_qty or ZERO) / line_qty, Decimal("1"))


def recompute_requests(db: Session, request_ids: Iterable[int]) -> None:
    """Tính lại số trên dòng, trạng thái máy, `blocked_mask`, `received_pct` của các yêu cầu. Không commit."""
    ids = sorted({int(i) for i in request_ids if i})
    if not ids:
        return
    db.flush()
    requests = {r.id: r for r in db.query(ProductionRequest).filter(ProductionRequest.id.in_(ids))}
    lines = db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id.in_(ids)).all()
    line_ids = [ln.id for ln in lines]
    links = []
    if line_ids:
        links = (db.query(ProductionOrderLineRequest.request_line_id, ProductionOrderLineRequest.qty,
                          ProductionOrderLine.qty_ordered, ProductionOrderLine.qty_produced,
                          ProductionOrderLine.qty_received, ProductionOrder.status)
                 .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
                 .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
                 .filter(ProductionOrderLineRequest.request_line_id.in_(line_ids),
                         ProductionOrder.is_deleted.is_(False))
                 .all())
    sums: dict[int, dict] = defaultdict(lambda: {"ordered": ZERO, "produced": ZERO, "received": ZERO,
                                                 "live": False, "open": False, "mask": 0})
    for request_line_id, link_qty, line_ordered, line_produced, line_received, order_status in links:
        share = _share(link_qty, line_ordered)
        received = (line_received or ZERO) * share
        bucket = sums[request_line_id]
        bucket["produced"] += (line_produced or ZERO) * share
        bucket["received"] += received
        if order_status in CLOSED_ORDER_STATUSES:
            #  Đơn đã hủy hoặc đã đóng (điều 20, 41): chỉ phần đã nhận về còn tính là đã lên đơn, phần thiếu quay lại chờ.
            bucket["ordered"] += min(received, link_qty or ZERO)
        else:
            bucket["ordered"] += link_qty or ZERO
            bucket["live"] = True
            bucket["open"] = bucket["open"] or order_status not in CLOSED_ORDER_STATUSES
            bucket["mask"] |= int(BLOCKING_ORDER_STATUSES.get(order_status, 0))

    by_request: dict[int, list[ProductionRequestLine]] = defaultdict(list)
    line_live: dict[int, bool] = {}
    line_open_order: dict[int, bool] = {}
    line_mask: dict[int, int] = {}
    for ln in lines:
        bucket = sums.get(ln.id)
        ln.qty_ordered = bucket["ordered"] if bucket else ZERO
        ln.qty_produced = bucket["produced"] if bucket else ZERO
        ln.qty_received = bucket["received"] if bucket else ZERO
        line_live[ln.id] = bool(bucket and bucket["live"])
        line_open_order[ln.id] = bool(bucket and bucket["open"])
        line_mask[ln.id] = bucket["mask"] if bucket else 0
        by_request[ln.request_id].append(ln)

    for rid, req in requests.items():
        req_lines = by_request.get(rid, [])
        open_status = req.status in (ProductionRequestStatus.APPROVED, ProductionRequestStatus.IN_PROGRESS)
        mask = 0
        for ln in req_lines:
            mask |= line_mask.get(ln.id, 0)
        req.blocked_mask = mask
        req.received_pct = received_pct(req_lines)
        if req.status in AUTO_REQUEST_STATUSES:
            done = bool(req_lines) and all(waiting_qty(ln) <= 0 and not line_open_order.get(ln.id)
                                           for ln in req_lines)
            if done:
                req.status = int(ProductionRequestStatus.COMPLETED)
            elif any(line_live.get(ln.id) or (ln.qty_received or ZERO) > 0 for ln in req_lines):
                req.status = int(ProductionRequestStatus.IN_PROGRESS)
            else:
                req.status = int(ProductionRequestStatus.APPROVED)
            open_status = req.status in (ProductionRequestStatus.APPROVED, ProductionRequestStatus.IN_PROGRESS)
        for ln in req_lines:
            ln.is_open = bool(open_status and waiting_qty(ln) > 0)
