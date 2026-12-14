"""Giá ĐMH đổi thì sổ kho tự cập nhật (bao-CR-810 D19, `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md` dòng D19).

Giai đoạn đầu không ai sửa giá trên phiếu kho; giá trị hàng nhập theo ĐMH lấy theo giá dòng ĐMH. Khi giá dòng ĐMH đổi (nút *Sửa giá*,
*Lưu* đơn đổi giá dòng đã nhận, *Điều chỉnh giá*), máy lập ngầm một phiếu điều chỉnh chỉ đổi giá trị (`is_auto`, loại *Điều chỉnh
giá trị*, mỗi dòng `qty = 0` trỏ dòng nhập gốc, `amount` là phần chênh) cho từng phiếu nhập theo ĐMH đã xác nhận, chưa hủy, rồi
xác nhận ngay. Hàm xác nhận chia phần chênh theo luật có sẵn (tài liệu 01 mục 6.2): phần còn tồn vào giá trị tồn, phần đã xuất vào
chi phí (`expense_amount`). Dòng sổ cũ không sửa.

Phần chênh = giá trị theo giá ĐMH hiện tại − (giá trị lúc nhập + các lần điều chỉnh giá trị đã xác nhận trỏ vào dòng đó). Tính lại
từ đầu mỗi lần nên gọi bao nhiêu lần cũng đúng; khóa phiếu nhập trước khi tính để hai lần sửa giá cùng lúc không cộng đôi.

Móc ở `po_receipt_sync.sync_po` và cuối các hàm sửa giá của ĐMH, SAU commit của ĐMH; tự commit từng phiếu, nuốt mọi lỗi (ghi log):
không bao giờ chặn việc của Thu mua.
"""
import logging
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType, StockOwner, StockSourceType
from app.core.vn_time import vn_today

from .model import StockDoc, StockDocLine, StockReason

logger = logging.getLogger("app.stock.po_price_sync")

ZERO = Decimal("0")
CENT = Decimal("0.01")
REASON_VALUE = "DC_GIA_TRI"


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def value_adjustments(db: Session, line_ids) -> dict[int, tuple[Decimal, datetime | None]]:
    """Tổng phần chênh đã xác nhận (vào tồn + vào chi phí) của các phiếu điều chỉnh giá trị trỏ vào từng dòng nhập, kèm lúc máy cập
    nhật theo ĐMH gần nhất (chỉ phiếu ngầm). Phiếu điều chỉnh đã hủy không tính."""
    line_ids = {i for i in line_ids if i}
    if not line_ids:
        return {}
    rows = (db.query(StockDocLine.ref_line_id, StockDocLine.amount, StockDocLine.expense_amount, StockDoc.is_auto,
                     StockDoc.source_type, StockDoc.posted_at)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDocLine.ref_line_id.in_(line_ids), StockDocLine.qty == 0,
                    StockDoc.doc_type == int(StockDocType.ADJUSTMENT), StockDoc.status == int(StockDocStatus.POSTED),
                    StockDoc.reverses_doc_id.is_(None)).all())
    out: dict[int, tuple[Decimal, datetime | None]] = {}
    for ref, amount, expense, is_auto, source_type, posted_at in rows:
        total, last = out.get(ref, (ZERO, None))
        by_po = is_auto and int(source_type or 0) == int(StockSourceType.PURCHASE_ORDER)
        if by_po and posted_at is not None and (last is None or posted_at > last):
            last = posted_at
        out[ref] = (total + _dec(amount) + _dec(expense), last)
    return out


def base_amount(doc: StockDoc, line: StockDocLine) -> Decimal:
    """Giá trị hàng của dòng nhập lúc xác nhận, KHÔNG gồm phần chi phí kèm lần nhập (cùng công thức hàm xác nhận)."""
    if line.entry_qty is not None and line.amount is not None and not (_dec(doc.extra_cost) > 0 and doc.extra_cost_in_stock):
        return _dec(line.amount)
    return _money(_dec(line.qty) * _dec(line.unit_cost))


def _target(line: StockDocLine, cost: Decimal, amount: Decimal | None) -> Decimal:
    return amount if amount is not None else _money(_dec(line.qty) * cost)


def _receipt_doc_ids(db: Session, po_id: int) -> list[int]:
    from app.modules.purchase_order.model import PODelivery

    from .po_receipt_sync import _PRICED_MODES

    delivery_ids = db.query(PODelivery.id).filter(PODelivery.po_id == po_id)
    return [i for (i,) in db.query(StockDoc.id).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
            .filter(StockDocLine.source_line_id.in_(delivery_ids), StockDoc.doc_type == int(StockDocType.RECEIPT),
                    StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.po_sync_mode.in_(_PRICED_MODES)).distinct().order_by(StockDoc.id).all()]


def _sync_doc(db: Session, doc_id: int, po_id: int, po_code: str, actor_id: int) -> bool:
    """Một phiếu nhập: lập và xác nhận phiếu điều chỉnh giá trị nếu có phần chênh. KHÔNG commit. Trả True khi đã ghi."""
    from app.modules.purchase_order.model import PODelivery

    from . import doc_service, posting_service
    from .po_receipt_sync import po_line_costs

    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).with_for_update().populate_existing().one()
    if int(doc.status) != int(StockDocStatus.POSTED) or doc.reverses_doc_id:
        return False
    delivery_ids = {i for (i,) in db.query(PODelivery.id).filter(PODelivery.po_id == po_id).all()}
    lines = [ln for ln in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
             if ln.source_line_id in delivery_ids and int(ln.owner_type or 1) == int(StockOwner.OWN) and _dec(ln.qty) > 0]
    costs = po_line_costs(db, lines)
    done = value_adjustments(db, [ln.id for ln in lines])
    out_lines = []
    for line in lines:
        if line.id not in costs:
            continue        # không đổi được đơn vị: giữ nguyên như lúc nhập
        delta = _target(line, *costs[line.id]) - base_amount(doc, line) - done.get(line.id, (ZERO, None))[0]
        if abs(delta) >= CENT:
            out_lines.append({"product_id": line.product_id, "brand_id": line.brand_id, "condition": int(line.condition or 1),
                              "lot_id": line.lot_id, "owner_type": int(line.owner_type or 1), "owner_id": int(line.owner_id or 0),
                              "qty": ZERO, "amount": delta, "ref_line_id": line.id})
    if not out_lines:
        return False
    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_VALUE).scalar()
    if not reason_id:
        logger.warning("Thiếu loại nhập xuất %s, không cập nhật giá phiếu %s", REASON_VALUE, doc.id)
        return False
    adjust = doc_service.create_doc(db, {
        "doc_type": int(StockDocType.ADJUSTMENT), "company_id": doc.company_id, "warehouse_id": doc.warehouse_id,
        "reason_id": reason_id, "doc_date": vn_today(), "source_type": int(StockSourceType.PURCHASE_ORDER), "source_id": po_id,
        "source_code": (po_code or "")[:50], "is_auto": True, "po_sync_mode": 0,
        "note": f"Giá ĐMH {po_code} đổi: cập nhật giá trị phiếu nhập {doc.doc_no or doc.code}"[:500], "lines": out_lines,
    }, actor_id)
    result = posting_service.post_stock_doc(db, adjust.id, actor_id, acknowledged=True, enforce_maker_checker=False, retry=False)
    if not result.posted:
        logger.warning("Không cập nhật được giá trị phiếu nhập %s theo ĐMH %s: %s", doc_id, po_id,
                       "; ".join(i.message for i in result.errors))
        return False
    return True


def sync_po_prices(db: Session, po_id: int, actor_id: int) -> int:
    """Cập nhật giá trị các phiếu nhập theo ĐMH `po_id` theo giá hiện tại của đơn. Tự commit từng phiếu, nuốt mọi lỗi. Trả số
    phiếu điều chỉnh đã ghi. Gọi SAU commit của ĐMH."""
    from app.modules.purchase_order.model import PurchaseOrder

    try:
        db.commit()
        doc_ids = _receipt_doc_ids(db, po_id)
        if not doc_ids:
            return 0
        po_code = db.query(PurchaseOrder.code).filter(PurchaseOrder.id == po_id).scalar() or ""
        #  Mỗi phiếu một giao dịch mới mở bằng câu khóa phiếu nhập: ảnh chụp đọc của MySQL lập SAU khi có khóa, nên thấy phiếu
        #  điều chỉnh của lần sửa giá chạy song song vừa ghi xong (không cộng đôi).
        db.commit()
    except Exception:  # noqa: BLE001 — việc phụ sau commit của ĐMH không được làm hỏng việc chính
        db.rollback()
        logger.exception("Không đọc được phiếu nhập của ĐMH %s để cập nhật giá", po_id)
        return 0
    from .posting_service import RETRIES, ConcurrentWrite

    written = 0
    for doc_id in doc_ids:
        for _ in range(RETRIES):     # hai người cùng tạo một dòng tồn: giao dịch đã lùi, lập lại phiếu điều chỉnh
            try:
                if _sync_doc(db, doc_id, po_id, po_code, actor_id):
                    db.commit()
                    written += 1
                else:
                    db.rollback()
                break
            except ConcurrentWrite:
                continue
            except Exception:  # noqa: BLE001
                db.rollback()
                logger.exception("Cập nhật giá trị phiếu nhập %s theo ĐMH %s lỗi", doc_id, po_id)
                break
        else:
            logger.warning("Cập nhật giá trị phiếu nhập %s theo ĐMH %s: đang có người ghi cùng lúc, để lần sau", doc_id, po_id)
    return written


def auto_adjustment_ids(db: Session, receipt_doc_id: int) -> list[int]:
    """Các phiếu điều chỉnh giá trị NGẦM (theo ĐMH) đã xác nhận, chưa hủy, trỏ vào dòng của một phiếu nhập."""
    line_ids = db.query(StockDocLine.id).filter(StockDocLine.doc_id == receipt_doc_id)
    return [i for (i,) in db.query(StockDoc.id).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
            .filter(StockDocLine.ref_line_id.in_(line_ids), StockDoc.doc_type == int(StockDocType.ADJUSTMENT),
                    StockDoc.is_auto.is_(True), StockDoc.status == int(StockDocStatus.POSTED),
                    StockDoc.reverses_doc_id.is_(None)).distinct().order_by(StockDoc.id.desc()).all()]


def current_costs(db: Session, doc: StockDoc, lines: list[StockDocLine]) -> tuple[dict[int, tuple[Decimal, Decimal]], datetime | None]:
    """Dòng nhập đã xác nhận CÓ điều chỉnh giá trị: id dòng -> (đơn giá hiện tại, giá trị hiện tại) sau các lần điều chỉnh; kèm
    lúc máy cập nhật theo ĐMH gần nhất. Giá trị hiện tại gồm cả phần chi phí kèm lần nhập như lúc xác nhận. Dòng không có điều
    chỉnh nào thì không có trong kết quả (giá hiện tại là giá lúc nhập)."""
    adjustments = value_adjustments(db, [ln.id for ln in lines])
    latest = max((at for _, at in adjustments.values() if at is not None), default=None)
    out = {}
    for line in lines:
        if line.id not in adjustments:
            continue
        extra = adjustments[line.id][0]
        qty = _dec(line.qty)
        base = base_amount(doc, line) + extra
        out[line.id] = ((base / qty).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP) if qty else _dec(line.unit_cost),
                        _dec(line.amount) + extra)
    return out, latest
