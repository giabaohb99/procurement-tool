"""Đơn hàng CRM dùng tồn kho thành phẩm hay sản xuất (14/12/2026). Hàm không commit.

Mỗi dòng đơn hàng còn hàng tồn thì Kinh doanh **phải chọn** trước khi trình duyệt: *Dùng tồn kho* (kèm số lượng) hoặc *Không
dùng tồn, sản xuất toàn bộ*. Khi gửi đi:

- phần dùng tồn thành **phương án dùng tồn kho** (`finished_stock.plans`), Điều phối sản xuất duyệt;
- phần còn lại (`qty − stock_use_qty`) mới thành **đơn sản xuất**. Đơn lấy đủ từ tồn thì không sinh đơn sản xuất.

Điều phối trả lại phương án (kể cả đã duyệt) thì Kinh doanh gọi `change`: giảm / bỏ phần dùng tồn và số thiếu được cộng bù vào
đơn sản xuất đang chạy, hoặc sinh đơn sản xuất mới nếu chưa có.
"""
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.production_codes import ProductionRequestStatus as PR, ProductionStatus, SalesOrderStatus as S
from app.core.stock_codes import StockChoice, StockPlanStatus
from app.modules.finished_stock import lots, plans

from .model import SalesOrder, SalesOrderLine

_ZERO = Decimal(0)


def normalize(line_in, product_code: str, qty) -> tuple[int, Decimal]:
    """(lựa chọn, SL dùng tồn) của một dòng gửi lên. Không chọn dùng tồn thì số dùng tồn về 0; dùng tồn phải có số trong SL đặt."""
    choice, use = StockChoice(line_in.stock_choice), Decimal(line_in.stock_use_qty or 0)
    if choice != StockChoice.USE_STOCK:
        return int(choice), _ZERO
    if use <= 0:
        raise HTTPException(422, f"{product_code}: nhập số lượng dùng tồn kho")
    if use > Decimal(qty):
        raise HTTPException(422, f"{product_code}: số dùng tồn kho lớn hơn số lượng đặt")
    return int(choice), use


def stock_use(lines: list[SalesOrderLine]) -> dict[int, Decimal]:
    """{id dòng: SL lấy từ tồn} của các dòng Kinh doanh chọn dùng tồn."""
    return {ln.id: Decimal(ln.stock_use_qty) for ln in lines
            if ln.stock_choice == StockChoice.USE_STOCK and Decimal(ln.stock_use_qty or 0) > 0}


def to_produce(lines: list[SalesOrderLine]) -> dict[int, Decimal]:
    """{id dòng: SL phải sản xuất}."""
    use = stock_use(lines)
    return {ln.id: max(Decimal(ln.qty) - use.get(ln.id, _ZERO), _ZERO) for ln in lines}


def check(db: Session, so: SalesOrder, lines: list[SalesOrderLine]) -> list[dict]:
    """Tồn khả dụng của từng dòng đã lưu (phần phương án của chính đơn này vẫn tính là lấy được)."""
    rows = lots.check_lines(db, so.company_id, [(ln.product_code, Decimal(ln.qty)) for ln in lines], exclude_order_id=so.id)
    return [{"line_id": ln.id, "line_no": ln.line_no, **r} for ln, r in zip(lines, rows)]


def ensure_decided(db: Session, so: SalesOrder, lines: list[SalesOrderLine]) -> None:
    """Chốt trước khi trình duyệt: dòng còn hàng tồn phải có lựa chọn, và số dùng tồn không vượt số đang có."""
    undecided, over = [], []
    used: dict[str, Decimal] = {}
    for ln, r in zip(lines, check(db, so, lines)):
        if ln.stock_choice == StockChoice.UNDECIDED and r["available"] > 0:
            undecided.append(f"dòng {ln.line_no} ({ln.product_code}) còn {lots.fmt(r['available'])}")
        use = stock_use([ln]).get(ln.id, _ZERO)
        left = max(Decimal(str(r["free_total"])) - used.get(ln.product_code, _ZERO), _ZERO)
        if use > left:
            over.append(f"{ln.product_code} dùng {lots.fmt(use)}, còn {lots.fmt(left)}")
        used[ln.product_code] = used.get(ln.product_code, _ZERO) + use
    if undecided:
        raise HTTPException(422, "Còn hàng trong kho, chọn Dùng tồn kho hoặc Không dùng tồn trước khi trình: "
                                 + "; ".join(undecided[:10]))
    if over:
        raise HTTPException(422, "Hàng không đủ tồn kho: " + "; ".join(over[:10]) + ". Giảm số dùng tồn, phần thiếu đưa vào đơn "
                                 "sản xuất")


def _has_live_production(db: Session, so: SalesOrder):
    """Đơn sản xuất còn sống của đơn hàng (chưa bị từ chối / hủy), None nếu chưa có."""
    from app.modules.production_order.model import ProductionOrder

    if so.production_request_status not in (PR.UNCONFIRMED, PR.CONFIRMED) or not so.production_order_id:
        return None
    po = db.get(ProductionOrder, so.production_order_id)
    return None if po is None or po.is_deleted else po


def send(db: Session, so: SalesOrder, lines: list[SalesOrderLine], user, note: str = "") -> None:
    """Gửi phần dùng tồn sang Điều phối duyệt và phần còn lại thành đơn sản xuất. Phương án đang chạy thì giữ nguyên, chỉ gửi
    phần sản xuất."""
    from app.modules.production_order import service as po_service

    use, need = stock_use(lines), {i: q for i, q in to_produce(lines).items() if q > 0}
    plan = plans.of_order(db, so.id)
    if plan is not None and plan.status == StockPlanStatus.RETURNED:
        raise HTTPException(409, f"Điều phối đã trả lại phương án dùng tồn kho {plan.code}: chọn lại dùng tồn kho trước khi gửi")
    if not need and plan is not None:
        raise HTTPException(400, f"Đơn {so.code} lấy đủ từ tồn kho và đã gửi phương án {plan.code}")
    if need and not so.production_due:
        raise HTTPException(422, f"Đơn {so.code} chưa có Hạn sản xuất, chưa gửi được")
    if use and plan is None:
        plans.submit(db, so, use, lines, user, note)
    if need:
        po = po_service.create_from_sales_order(db, so, user, need)
        so.production_order_id = po.id
        so.production_request_status = int(PR.UNCONFIRMED)
        so.production_reject_reason = ""
        so.production_requested_at = datetime.now()
    so.updated_by, so.updated_at = user.id, datetime.now()   # đổi dòng mà đầu đơn giữ nguyên thì cột giờ không tự nhảy


def change(db: Session, so: SalesOrder, lines: list[SalesOrderLine], data, user) -> None:
    """Kinh doanh chọn lại dùng tồn kho trên đơn ĐÃ DUYỆT: khi chưa gửi đi, hoặc khi Điều phối trả lại phương án. Phần giảm
    dùng tồn được cộng bù vào đơn sản xuất (hay sinh đơn sản xuất nếu chưa có)."""
    from app.modules.production_order import service as po_service

    if so.status not in (S.APPROVED, S.IN_PROGRESS):
        raise HTTPException(400, "Chỉ chọn lại tồn kho trên đơn đã duyệt; đơn nháp thì sửa ngay ở dòng hàng")
    plan = plans.of_order(db, so.id)
    po = _has_live_production(db, so)
    if plan is not None and plan.status != StockPlanStatus.RETURNED:
        raise HTTPException(409, f"Phương án {plan.code} đang chờ duyệt hoặc đã duyệt; Điều phối trả lại thì mới chọn lại được")
    if plan is None and po is not None:
        raise HTTPException(409, "Đơn đã gửi sản xuất toàn bộ; thu hồi yêu cầu sản xuất rồi chọn lại")
    by_id = {ln.id: ln for ln in lines}
    for item in data.lines:
        ln = by_id.get(item.line_id)
        if ln is None:
            raise HTTPException(422, f"Dòng hàng #{item.line_id} không thuộc đơn này")
        ln.stock_choice, ln.stock_use_qty = normalize(item, ln.product_code, ln.qty)
        ln.updated_by = user.id
    db.flush()
    if plan is None:
        ensure_decided(db, so, lines)   # chưa gửi đi: chỉ ghi lựa chọn, bấm Gửi sau
        so.updated_by, so.updated_at = user.id, datetime.now()
        return
    use, need = stock_use(lines), to_produce(lines)
    if use:
        plans.submit(db, so, use, lines, user, data.note)
    else:
        plans.cancel(db, plan, user, data.note)
    if po is not None:
        po_service.apply_sales_quantities(db, po, so, lines, need, user)
    elif any(q > 0 for q in need.values()):
        send(db, so, lines, user)
    so.updated_by, so.updated_at = user.id, datetime.now()   # đổi dòng mà đầu đơn giữ nguyên thì cột giờ không tự nhảy


def release(db: Session, so: SalesOrder, user, reason: str = "") -> None:
    """Đơn hủy hoặc thu hồi: bỏ phương án, nhả hàng đang giữ. Đã xuất kho thì 409."""
    plan = plans.of_order(db, so.id)
    if plan is not None:
        plans.cancel(db, plan, user, reason)


def has_open_plan(db: Session, so_id: int) -> bool:
    """Còn phương án chưa xuất kho — đơn chưa được coi là hoàn thành dù sản xuất đã xong."""
    plan = plans.of_order(db, so_id)
    return plan is not None and plan.status != StockPlanStatus.ISSUED


def on_plan_approved(db: Session, plan) -> None:
    so = db.get(SalesOrder, plan.sales_order_id)
    if so is not None and so.status == S.APPROVED:
        so.status = int(S.IN_PROGRESS)


def on_plan_issued(db: Session, plan, rows) -> None:
    """Xuất kho xong: cộng SL đã giao lên dòng; phần sản xuất (nếu có) cũng xong thì đơn Hoàn thành."""
    for r in rows:
        ln = db.get(SalesOrderLine, r.sales_order_line_id)
        if ln is not None:
            ln.qty_delivered = Decimal(ln.qty_delivered or 0) + Decimal(r.qty)
    so = db.get(SalesOrder, plan.sales_order_id)
    if so is None or so.status != S.IN_PROGRESS:
        return
    from .service import lines_of

    waiting = any(q > 0 for q in to_produce(lines_of(db, so.id)).values()) and so.production_status != ProductionStatus.DONE
    if not waiting:
        so.status = int(S.COMPLETED)
