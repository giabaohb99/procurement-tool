"""Đồng bộ một lần nhập của đơn hàng sản xuất sang phiếu kho (lát d; thiết kế dữ liệu mục 7; hop-dong-api mục 7.2b).

TỆP CỦA AGENT 3 (bảng chia khu của A1): Agent 5 giữ chữ ký `sync_receipt` / `SyncResult` và gọi qua chữ ký này. Tệp chỉ GỌI
hàm có sẵn của phần Kho (`doc_service.create_doc`, `posting_service.post_stock_doc` / `cancel_stock_doc`,
`lot_service.ensure_lots`), không sửa mã Kho.

Cách so (lần nhập là nơi DUY NHẤT đổi được phiếu của nó — phiếu `is_auto` không hủy được ở màn phiếu kho):

* Phiếu đang hiệu lực của lần nhập = phiếu nguồn 8 đã xác nhận, chưa bị hủy, không phải phiếu đảo, có dòng
  `source_line_id` = id lần nhập. Số đã vào sổ (`posted_qty`) = tổng số theo đơn vị của dòng đơn trên các dòng đó.
* Khóa phiếu = (loại phiếu, loại nhập xuất, kho, kho nhận, ngày, mã, lô). Lần nhập khác khóa của phiếu đang hiệu lực, hoặc
  số giảm, thì hủy mọi phiếu đó (sinh phiếu đảo) rồi lập một phiếu theo số mới. Cùng khóa mà số tăng thì lập phiếu chênh.
  Cùng khóa cùng số thì chỉ chép số / ngày hóa đơn (hai ô in) sang các phiếu đó.
* Lần nhập đã bỏ, hoặc số 0: hủy mọi phiếu đang hiệu lực; bỏ thì `state` 3, số 0 thì `state` 2 với `posted_qty` 0.

Thứ tự trong MỘT giao dịch: lập phiếu nháp mới (Kho đòi `create_doc` là lần ghi đầu của giao dịch), hủy phiếu cũ, xác nhận
phiếu mới, ghi bốn cột của lần nhập, gọi `order_status.apply_receipt_totals`, commit. Kho lùi cả giao dịch khi hủy hay xác
nhận lỗi, nên hoặc đủ cả, hoặc không gì đổi; khi đó mở giao dịch mới chỉ ghi `state` 4 và câu lỗi.

Đơn vị: số của lần nhập theo đơn vị của dòng đơn. Trùng đơn vị tồn của mã (hoặc dòng đơn để trống đơn vị) thì ghi thẳng;
khác thì ghi theo đơn vị giao dịch với hệ số chung ở danh mục Đơn vị (Kg với Gram), không có thì theo quy cách của dòng đơn
(`pack_size` lớn hơn 1); vẫn không có thì báo lỗi, không đoán. Lô: tìm hoặc tạo theo (mã, nơi gia công, số lô).
"""
import logging
import random
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.production_codes import ProductionReceiptKind, ProductionReceiptState
from app.core.vn_time import vn_today
from app.core.stock_codes import StockDocStatus, StockDocType, StockSourceType

logger = logging.getLogger(__name__)

ZERO = Decimal("0")
ERROR_MAX = 500

#  Loại lần nhập -> (loại phiếu, mã loại nhập xuất, kho của phiếu lấy từ ô nào, kho nhận lấy từ ô nào).
KIND_PLAN = {
    int(ProductionReceiptKind.FINISHED): (StockDocType.RECEIPT, "NHAP_TP", "to_warehouse_id", None),
    int(ProductionReceiptKind.SAMPLE): (StockDocType.RECEIPT, "NHAP_MAU", "to_warehouse_id", None),
    int(ProductionReceiptKind.SURPLUS): (StockDocType.RECEIPT, "NHAP_DU", "to_warehouse_id", None),
    int(ProductionReceiptKind.BRING_HOME): (StockDocType.TRANSFER, "CHUYEN_KHO", "from_warehouse_id", "to_warehouse_id"),
    int(ProductionReceiptKind.RETURN): (StockDocType.TRANSFER, "CHUYEN_KHO", "from_warehouse_id", "to_warehouse_id"),
}
KIND_LABELS = {1: "nhập thành phẩm", 2: "nhập mẫu", 3: "nhập dư", 4: "nhận về kho", 5: "trả hàng"}


@dataclass(frozen=True)
class SyncResult:
    """Kết quả đồng bộ một lần nhập, trả về đúng một phần tử `receipts[]` của hợp đồng 7.2."""

    receipt_id: int
    state: int                 # `ProductionReceiptState`: 1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ, 4 ghi sổ lỗi
    posted_qty: Decimal
    stock_doc_id: int | None
    stock_doc_code: str
    sync_error: str            # rỗng khi không lỗi; câu tiếng Việt cho người dùng, tối đa 500 ký tự


class _SyncFail(Exception):
    """Lỗi nghiệp vụ: câu báo người dùng, ghi vào `sync_error`."""


class _UndoRetry(Exception):
    """Lập lại cả phiếu chuyển với phiếu gỡ mang ngày GỐC bị Kho chặn: làm lại cả lượt với ngày gỡ khớp phiếu mới."""


class _Busy(Exception):
    """Đụng giao dịch khác (khóa chéo, chờ khóa quá hạn, hai người cùng tạo một dòng tồn): lùi rồi tự thử lại."""


BUSY_MESSAGE = "Kho đang có người cùng ghi sổ đúng dòng tồn này: bấm làm lại"
ATTEMPTS = 4
_LOCK_ERRORS = (1205, 1213)   # chờ khóa quá hạn, khóa chéo


@dataclass(frozen=True)
class _Plan:
    """Phiếu mà lần nhập CẦN có: khóa so với phiếu đang hiệu lực và dữ liệu để lập."""

    doc_type: int
    reason_id: int
    warehouse_id: int
    to_warehouse_id: int | None
    doc_date: date
    product_id: int
    lot_id: int | None


def sync_receipt(db: Session, receipt_id: int, actor_user_id: int) -> SyncResult:
    """Đưa sổ kho khớp với một lần nhập. Mỗi lần gọi là MỘT giao dịch riêng: hàm tự commit khi xong, tự rollback khi lỗi.

    Nơi gọi (Agent 5, `POST .../receipts` và nút làm lại) đã commit giao dịch 1 trước khi gọi, gọi lần lượt từng lần nhập
    có `state` 1 hoặc 4, không bọc nhiều lần gọi trong một giao dịch.

    Lỗi nghiệp vụ (kho chưa bật sổ, tháng đã chốt, không đủ tồn...) KHÔNG ném ra: rollback, mở giao dịch mới chỉ ghi
    `state` 4 và `sync_error`, rồi trả kết quả. Chỉ lỗi lập trình mới được ném.
    """
    from .model import ProductionReceipt

    db.commit()                      # nơi gọi đã commit; chắc chắn không cuốn theo gì của nó khi Kho lùi giao dịch
    receipt = db.get(ProductionReceipt, receipt_id)
    if receipt is None:
        return SyncResult(receipt_id, int(ProductionReceiptState.FAILED), ZERO, None, "", "Không tìm thấy lần nhập")
    aligned_undo = False
    attempt = 0          # chỉ đếm lượt đụng giao dịch khác; lượt làm lại vì ngày gỡ (`_UndoRetry`, tối đa một lần) không tính
    while True:
        try:
            return _sync(db, receipt, actor_user_id, aligned_undo)
        except _UndoRetry:
            #  Ngày gốc không đi được (hàng đã đi tiếp ở kho đến, hoặc Kho xếp phiếu gốc trước phiếu gỡ trong cùng ngày):
            #  lùi rồi làm lại cả lượt với ngày gỡ khớp phiếu mới (`_undo_date`).
            db.rollback()
            if aligned_undo:     # không xảy ra (`_UndoRetry` chỉ ném ở lượt ngày gốc); phòng vòng lặp vô hạn
                return _record_failure(db, receipt_id, BUSY_MESSAGE, actor_user_id)
            aligned_undo = True
            receipt = db.get(ProductionReceipt, receipt_id)
            if receipt is None:
                return SyncResult(receipt_id, int(ProductionReceiptState.FAILED), ZERO, None, "", "Không tìm thấy lần nhập")
            continue
        except _SyncFail as fail:
            db.rollback()
            return _record_failure(db, receipt_id, _return_hint(db, receipt_id, str(fail)), actor_user_id)
        except (_Busy, OperationalError, HTTPException) as exc:
            if isinstance(exc, OperationalError) and not _is_lock_error(exc):
                raise
            if isinstance(exc, HTTPException):
                if exc.status_code >= 500:
                    raise
                if exc.status_code != 409:
                    return _record_failure(db, receipt_id, _http_message(exc), actor_user_id)
            #  Đụng giao dịch khác: lùi, chờ một chút rồi làm lại từ đầu (đọc lại lần nhập). Hết lượt thì ghi lỗi để bấm
            #  làm lại, KHÔNG để lọt 500: lần nhập đã lưu ở bước 1, lỗi 500 làm người dùng lưu lại thành hai lần nhập.
            db.rollback()
            attempt += 1
            if attempt >= ATTEMPTS:
                return _record_failure(db, receipt_id, BUSY_MESSAGE, actor_user_id)
            time.sleep(random.uniform(0.05, 0.2) * attempt)
            receipt = db.get(ProductionReceipt, receipt_id)
            if receipt is None:
                return SyncResult(receipt_id, int(ProductionReceiptState.FAILED), ZERO, None, "", "Không tìm thấy lần nhập")


def _sync(db: Session, receipt, actor_id: int, aligned_undo: bool = False) -> SyncResult:
    from app.modules.stock import posting_service

    from .model import ProductionOrder, ProductionOrderLine

    order = db.get(ProductionOrder, receipt.order_id)
    line = db.get(ProductionOrderLine, receipt.order_line_id)
    if order is None or line is None:
        raise _SyncFail("Không tìm thấy đơn hoặc dòng đơn của lần nhập")

    removing = bool(receipt.is_cancelled) or _dec(receipt.qty) <= 0
    seen = _plan_inputs(receipt)
    plan = None if removing else _plan_for(db, receipt, order, line, actor_id)   # có thể commit (tạo lô) — trước mọi lần ghi
    receipt_id, order_line_id = receipt.id, receipt.order_line_id

    #  Khóa dòng lần nhập là câu ĐẦU TIÊN của giao dịch ghi sổ: MySQL REPEATABLE READ chụp ảnh ở câu đọc thường đầu tiên,
    #  nên mọi câu đọc sau khi chờ khóa (kể cả trong hàm Kho) thấy phiếu mà lượt làm lại chạy song song vừa lập.
    db.commit()
    receipt = _lock_receipt(db, receipt_id, order_line_id)
    if _plan_inputs(receipt) != seen:
        #  NL06 (Agent 4 rà 26/12): người khác sửa loại / kho / ngày / lô / bỏ lần nhập giữa lúc tính kế hoạch và lúc khóa.
        #  Kế hoạch đã cũ: lùi rồi làm lại từ đầu với bản mới, không lập phiếu theo khóa cũ.
        raise _Busy("lần nhập vừa được sửa")
    _guard_line_moves(db, receipt, ZERO if removing else _dec(receipt.qty))
    live = _live_docs(db, receipt.id)
    reason = f"Đơn {order.code or order.id} lần nhập {receipt.receipt_no}"

    undo_mode = "fallback" if aligned_undo else "original"
    if removing:
        #  Mới trước cũ sau: phiếu chuyển ngược phần chênh (lập sau) gỡ trước phiếu xuôi của nó. Gỡ đúng ngày phiếu gốc
        #  trước (A1 28/12: tồn từng ngày và số cuối tháng gửi Kế toán đúng); Kho chặn thì làm lại với ngày hôm nay.
        with _undo_or_retry(aligned_undo):
            for doc, _qty in reversed(live):
                _cancel(posting_service, db, doc, actor_id,
                        f"{reason}: {'bỏ lần nhập' if receipt.is_cancelled else 'số về 0'}", mode=undo_mode, qty=_qty)
        state = ProductionReceiptState.REMOVED if receipt.is_cancelled else ProductionReceiptState.POSTED
        return _finish(db, receipt, state, ZERO, None, actor_id)

    qty = _dec(receipt.qty)
    #  Phiếu chuyển của lần nhập có thể có phiếu NGƯỢC chiều (lập khi giảm số, xem dưới): trừ vào số đã ghi.
    back_plan = replace(plan, warehouse_id=plan.to_warehouse_id, to_warehouse_id=plan.warehouse_id) \
        if plan.to_warehouse_id else None
    forward = [(doc, q) for doc, q in live if _same_key(db, doc, plan)]
    backward = [(doc, q) for doc, q in live if back_plan is not None and _same_key(db, doc, back_plan)]
    same_key = bool(forward) and len(forward) + len(backward) == len(live)
    posted = sum((q for _d, q in forward), ZERO) - sum((q for _d, q in backward), ZERO)
    if same_key and qty == posted:
        for doc, _q in forward:
            _copy_invoice(doc, receipt, actor_id)
        return _finish(db, receipt, ProductionReceiptState.POSTED, posted, forward[-1][0], actor_id)

    if same_key and qty > posted:
        new_doc = _create(db, plan, receipt, order, line, qty - posted, actor_id)
        _post(posting_service, db, new_doc, actor_id, plan.to_warehouse_id)
        return _finish(db, receipt, ProductionReceiptState.POSTED, qty, new_doc, actor_id)

    if same_key and back_plan is not None and ZERO < qty < posted:
        #  Giảm số lần nhận về / trả hàng: chuyển NGƯỢC đúng phần chênh thay vì hủy cả phiếu rồi lập lại (Agent 6 bắt 26/12,
        #  kb13): nhập 3.000, nhận về 2.000, trả 300 — kho công ty còn 1.700, hủy phiếu 2.000 trước là thiếu tồn giữa chừng
        #  dù kết quả cuối (nhận về 1.500, công ty còn 1.200) hợp lệ. Thiếu thật (giảm dưới phần đã đi tiếp) thì Kho vẫn chặn.
        label = KIND_LABELS.get(int(receipt.kind or 0), "lần nhập")
        back_doc = _create(db, back_plan, receipt, order, line, posted - qty, actor_id,
                           f": chuyển ngược phần giảm {_qty_text(posted - qty)} (sửa số {label} "
                           f"{_qty_text(posted)} -> {_qty_text(qty)})")
        _post(posting_service, db, back_doc, actor_id, back_plan.to_warehouse_id)
        return _finish(db, receipt, ProductionReceiptState.POSTED, qty, forward[-1][0], actor_id)

    #  Số giảm, hoặc đổi loại / kho / ngày / lô: lập phiếu mới (nháp) trước — Kho đòi `create_doc` là lần ghi đầu.
    #  Thứ tự để tồn không âm giữa chừng (Agent 5 bắt 26/12: nhập 3.000, đã nhận về 2.500 rồi giảm nhận về còn 1.500 và
    #  thành phẩm còn 2.000 — hủy phiếu 3.000 trước thì kho nơi gia công chỉ còn 1.500):
    #  * phiếu NHẬP: xác nhận phiếu mới trước (tồn tăng), rồi mới hủy phiếu cũ;
    #  * phiếu CHUYỂN: hủy phiếu cũ trước (hàng về lại kho đi), rồi mới xác nhận phiếu mới.
    new_doc = _create(db, plan, receipt, order, line, qty, actor_id)
    if plan.doc_type == int(StockDocType.RECEIPT):
        #  Phiếu NHẬP: ghi mới trước rồi gỡ cũ (không thiếu khi hàng đã nhận về một phần). Gỡ ngày gốc trước, dự phòng hôm nay.
        with _undo_or_retry(aligned_undo):
            _post(posting_service, db, new_doc, actor_id, plan.to_warehouse_id)
            for doc, _q in live:
                _cancel(posting_service, db, doc, actor_id, f"{reason}: sửa lần nhập", mode=undo_mode, qty=_q)
    else:
        #  Phiếu gỡ mang NGÀY GỐC trước (A1 28/12: báo cáo tồn theo từng ngày đúng ở mọi ngày); Kho chặn thì cả lượt làm lại
        #  với ngày gỡ khớp phiếu mới (`_undo_date`, Agent 6 T47). Tháng đã chốt: ngày hôm nay như cũ.
        with _undo_or_retry(aligned_undo):
            if _post_transfer_first(db, plan, line, live, qty):
                #  Agent 4 rà 28/12: đổi ngày / kho / lô của lần nhận về sau khi đã có trả hàng và phiếu ngược (F2.000,
                #  B500): hủy cũ trước thì kho công ty thiếu giữa chừng. Thử trên số tồn hiện có, đi được thì chuyển mới
                #  trước rồi gỡ cũ (cũ trước mới sau).
                _post(posting_service, db, new_doc, actor_id, plan.to_warehouse_id)
                for doc, _q in live:
                    _cancel(posting_service, db, doc, actor_id, f"{reason}: sửa lần nhập", mode=undo_mode,
                            new_date=plan.doc_date, qty=_q)
            else:
                for doc, _q in reversed(live):
                    _cancel(posting_service, db, doc, actor_id, f"{reason}: sửa lần nhập", mode=undo_mode,
                            new_date=plan.doc_date, qty=_q)
                _post(posting_service, db, new_doc, actor_id, plan.to_warehouse_id)
    return _finish(db, receipt, ProductionReceiptState.POSTED, qty, new_doc, actor_id)


@contextmanager
def _undo_or_retry(aligned_undo: bool):
    """Lượt gỡ ngày gốc bị Kho chặn thì báo `_UndoRetry` để cả lượt làm lại với ngày dự phòng (một lần)."""
    try:
        yield
    except _SyncFail as fail:
        #  Chỉ lỗi tồn âm theo NGÀY mới đổi được bằng ngày gỡ; thiếu tồn hiện tại thì ngày nào cũng thiếu (Agent 4 rà 28/12).
        if not aligned_undo and "Ghi lùi" in str(fail):
            raise _UndoRetry() from None
        raise


def _post_transfer_first(db: Session, plan: _Plan, line, live: list[tuple], qty: Decimal) -> bool:
    """Phiếu chuyển lập lại cả phiếu: chọn thứ tự để tồn không âm giữa chừng. Mô phỏng trên tồn hiện có của các ngăn liên
    quan: thứ tự mặc định (gỡ cũ mới trước, rồi chuyển mới) đi được thì giữ; không thì thử chuyển mới trước rồi gỡ cũ (cũ
    trước). Cả hai không đi được thì giữ mặc định để Kho báo đúng chỗ thiếu. Mã theo lô hoặc dòng khác đơn vị tồn: giữ mặc
    định (không mô phỏng được chính xác)."""
    from sqlalchemy import func

    from app.modules.product.model import Product
    from app.modules.stock.model import StockBalance

    product = db.get(Product, plan.product_id)
    if product is None or getattr(product, "track_lot", False) \
            or (line.unit_id and product.stock_unit_id and int(line.unit_id) != int(product.stock_unit_id)):
        return False
    moves_old = [(int(doc.warehouse_id), int(doc.dest_warehouse_id or doc.to_warehouse_id or 0), q) for doc, q in live]
    if any(not dst for _src, dst, _q in moves_old):
        return False
    new_move = (plan.warehouse_id, plan.to_warehouse_id, qty)
    ids = {w for src, dst, _q in moves_old + [new_move] for w in (src, dst)}
    balance = dict.fromkeys(ids, ZERO)
    for wid, total in (db.query(StockBalance.warehouse_id, func.sum(StockBalance.qty))
                       .filter(StockBalance.product_id == product.id, StockBalance.warehouse_id.in_(ids))
                       .group_by(StockBalance.warehouse_id)):
        balance[int(wid)] = _dec(total)

    def feasible(steps) -> bool:
        stock = dict(balance)
        for src, dst, q in steps:
            if stock.get(src, ZERO) < q:
                return False
            stock[src] = stock.get(src, ZERO) - q
            stock[dst] = stock.get(dst, ZERO) + q
        return True

    undo = [(dst, src, q) for src, dst, q in moves_old]          # gỡ một phiếu = chuyển ngược số của nó
    if feasible(list(reversed(undo)) + [new_move]):
        return False
    return feasible([new_move] + undo)


# ── Dựng phiếu ───────────────────────────────────────────────────────────────────────────────────────────

def _plan_for(db: Session, receipt, order, line, actor_id: int) -> _Plan:
    from app.modules.product.model import Product
    from app.modules.stock.model import StockReason

    shape = KIND_PLAN.get(int(receipt.kind or 0))
    if shape is None:
        raise _SyncFail(f"Loại lần nhập {receipt.kind} chưa ghi được sổ kho")
    doc_type, reason_code, wh_field, to_field = shape
    label = KIND_LABELS.get(int(receipt.kind), "lần nhập")
    warehouse_id = getattr(receipt, wh_field) or None
    to_warehouse_id = getattr(receipt, to_field) or None if to_field else None
    if not warehouse_id or (to_field and not to_warehouse_id):
        raise _SyncFail(f"Lần {label} chưa có đủ kho"
                        + (" xuất và kho nhận" if to_field else " nhận")
                        + ": nơi gia công chưa có kho bật sổ hoặc chưa chọn kho")
    if to_field and int(warehouse_id) == int(to_warehouse_id):
        raise _SyncFail(f"Lần {label}: kho xuất và kho nhận trùng nhau")
    reason = db.query(StockReason).filter(StockReason.code == reason_code).first()
    if reason is None:
        raise _SyncFail(f"Danh mục chưa có loại nhập xuất {reason_code}")
    product = db.get(Product, line.product_id)
    if product is None:
        raise _SyncFail(f"Không tìm thấy mã {line.product_code} trong danh mục mã hàng")
    lot_id = _lot_id(db, product, order.processor_id, receipt, actor_id)
    return _Plan(int(doc_type), reason.id, int(warehouse_id), int(to_warehouse_id) if to_warehouse_id else None,
                 receipt.doc_date, product.id, lot_id)


def _lot_id(db: Session, product, processor_id: int, receipt, actor_id: int) -> int | None:
    """Lô của dòng phiếu. Mã theo lô mà lần nhập trống số lô thì báo lỗi; mã không theo lô thì bỏ qua số lô (nếu có)."""
    from app.modules.stock import lot_service

    lot_no = lot_service.normalize_lot_no(receipt.lot_no)
    if not lot_no:
        if getattr(product, "track_lot", False):
            raise _SyncFail(f"Mã {product.code} quản theo lô: lần nhập phải có số lô")
        return None
    if not getattr(product, "track_lot", False):
        return None
    lots = lot_service.ensure_lots(db, product, processor_id or None,
                                   [{"lot_no": lot_no, "mfg_date": receipt.mfg_date, "exp_date": receipt.exp_date}],
                                   actor_id)
    return lots[0].id


def _unit_fields(db: Session, product, line, qty: Decimal) -> dict:
    """Số của dòng phiếu theo đơn vị tồn của mã (xem docstring tệp)."""
    from app.modules.catalog.model import Unit
    from app.modules.stock.po_receipt_sync import common_factor

    stock_unit_id = getattr(product, "stock_unit_id", None)
    if not stock_unit_id:
        raise _SyncFail(f"Mã {product.code} chưa có đơn vị tồn kho: chọn ở màn Mã chưa có đơn vị rồi làm lại")
    if not line.unit_id or int(line.unit_id) == int(stock_unit_id):
        return {"qty": qty}
    order_unit, stock_unit = db.get(Unit, line.unit_id), db.get(Unit, stock_unit_id)
    factor = common_factor(order_unit, stock_unit)
    if factor is None and int(line.pack_size or 0) > 1:
        factor = Decimal(int(line.pack_size))
    if factor is None:
        raise _SyncFail(f"Chưa biết 1 {getattr(order_unit, 'name', 'đơn vị của dòng đơn')} bằng bao nhiêu "
                        f"{getattr(stock_unit, 'name', 'đơn vị tồn')} của mã {product.code}: ghi quy cách trên dòng đơn "
                        "rồi làm lại")
    return {"entry_unit_id": int(line.unit_id), "entry_qty": qty, "entry_factor": factor}


def _create(db: Session, plan: _Plan, receipt, order, line, qty: Decimal, actor_id: int, note_extra: str = ""):
    from app.modules.product.model import Product
    from app.modules.stock import doc_service
    from app.modules.stock.receipt_brand import resolve_receipt_brand

    product = db.get(Product, plan.product_id)
    brand_id = line.brand_id or resolve_receipt_brand(db, product)
    stock_line = {**_unit_fields(db, product, line, qty), "product_id": product.id, "product_code": product.code or "",
                  "brand_id": brand_id, "condition": 1, "lot_id": plan.lot_id, "source_line_id": receipt.id}
    data = {"doc_type": plan.doc_type, "company_id": order.company_id, "warehouse_id": plan.warehouse_id,
            "doc_date": plan.doc_date, "reason_id": plan.reason_id,
            "source_type": int(StockSourceType.PRODUCTION_ORDER), "source_id": order.id,
            "source_code": (order.code or "")[:50], "is_auto": True, "po_sync_mode": 0,
            "invoice_no": (receipt.invoice_no or "")[:255], "invoice_date": receipt.invoice_date,
            "note": (f"Tự sinh từ đơn {order.code or order.id} dòng {line.line_no} lần nhập {receipt.receipt_no}"
                     + note_extra)[:500],
            "lines": [stock_line]}
    if plan.doc_type == int(StockDocType.RECEIPT):
        data["partner_id"] = order.processor_id or None
    if plan.to_warehouse_id:
        data["to_warehouse_id"] = plan.to_warehouse_id
    return doc_service.create_doc(db, data, actor_id)


def _post(posting_service, db: Session, doc, actor_id: int, to_sub: int | None) -> None:
    """Xác nhận phiếu. Phiếu chuyển giữa hai kho vật lý khác nhau bị Kho xếp thành phiếu GỬI vào *Đang vận chuyển*
    (`doc_service.route_via_transit`): nhận luôn trong cùng lượt bằng đúng đường *Nhận hàng* của Kho, để hàng tới ngăn kho
    đích như số *đã nhận về* trên đơn (Agent 5 bắt 26/12: đơn ghi đã nhận 2.000 mà tồn kho công ty bằng 0)."""
    from app.modules.stock.posting_service import ConcurrentWrite
    from app.modules.stock.transit_service import is_send_doc

    try:
        result = posting_service.post_stock_doc(db, doc.id, actor_id, acknowledged=True, enforce_maker_checker=False,
                                                may_backdate=True, retry=False)
    except ConcurrentWrite:
        raise _Busy() from None
    if not result.posted:
        raise _SyncFail(_issue_message(result.errors, "Phiếu kho chưa xác nhận được"))
    db.refresh(doc)
    if is_send_doc(doc):
        if not to_sub:
            raise _SyncFail("Không xác định được ngăn kho đến của phiếu gửi")
        _receive_all(db, doc, to_sub, actor_id)


def _receive_all(db: Session, send, to_sub: int, actor_id: int) -> None:
    """Nhận đủ mọi dòng của phiếu gửi vào ngăn đích lần nhập đã chọn, cùng ngày — đúng đường nút *Nhận hàng* (Agent 5, chủ
    khu Kho, chốt 26/12; plan điều 47). Gọi `receive_once` chứ không `receive`: `receive` tự lùi giao dịch rồi thử lại, mà
    giao dịch này còn giữ phiếu gửi vừa lập; vòng thử lại của `sync_receipt` đã bao cả lượt."""
    from app.modules.stock import transit_receive_service
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.posting_service import ConcurrentWrite
    from app.modules.stock.schema import TransitReceiveIn, TransitReceiveLineIn

    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == send.id).order_by(StockDocLine.line_no).all()
    data = TransitReceiveIn(doc_date=send.doc_date, to_sub_id=to_sub, note=(send.note or "")[:500],
                            lines=[TransitReceiveLineIn(line_id=ln.id, usable_qty=abs(_dec(ln.qty))) for ln in lines])
    try:
        result = transit_receive_service.receive_once(db, send.id, data, actor_id, may_backdate=True)
    except ConcurrentWrite:
        raise _Busy() from None
    if not result.posted:
        raise _SyncFail(_issue_message(result.errors, "Phiếu nhận ở kho đến chưa xác nhận được"))


def _cancel(posting_service, db: Session, doc, actor_id: int, reason: str, *, mode: str | None = None, new_date=None,
            qty: Decimal | None = None) -> None:
    """Hủy phiếu (sinh phiếu đảo). Phiếu GỬI đã nhận thì hủy các phiếu nhận của nó trước, rồi mới hủy phiếu gửi.
    `mode` "original": gỡ ở ngày của chính phiếu gốc. "fallback" (lượt làm lại khi Kho chặn ngày gốc): gỡ ở ngày khớp
    phiếu thay thế `new_date` nếu có (`_undo_date`), không thì ngày hôm nay, kèm ghi chú khoảng ngày tồn lệch. Trống là
    ngày hôm nay như cũ. Tháng đã chốt luôn về ngày hôm nay, không ghi chú."""
    from app.modules.stock.model import StockDoc

    original_date = _undo_date(db, doc, doc.doc_date) if doc.doc_date else None    # None: tháng gốc đã chốt
    if mode == "original":
        on_date = original_date
    elif mode == "fallback":
        on_date = _undo_date(db, doc, new_date) if new_date else None
    else:
        on_date = None
    if mode in ("original", "fallback") and doc.doc_date and on_date != doc.doc_date \
            and (mode == "fallback" or original_date is None):
        #  Gỡ không đúng ngày gốc (A1 28/12): ghi rõ để đếm được bao nhiêu ca báo cáo tồn theo ngày lệch, lệch từ ngày nào
        #  tới ngày nào. Hai lý do: Kho chặn ngày gốc (lượt dự phòng), hoặc tháng gốc đã chốt sổ (Agent 6 bắt 28/12).
        until = (on_date or vn_today()) - timedelta(days=1)
        when = f"ngày {on_date:%d/%m/%Y}" if on_date else "ngày hôm nay"
        span = (f"; báo cáo tồn từ ngày {doc.doc_date:%d/%m/%Y} tới {until:%d/%m/%Y} lệch {_qty_text(qty)}"
                if qty is not None and until >= doc.doc_date else "")
        why = (f"tháng {doc.doc_date:%m/%Y} đã chốt sổ" if original_date is None
               else "Kho không cho ghi lùi về ngày gốc")
        reason = f"{reason}; gỡ {when} vì {why}{span}"

    if doc.dest_warehouse_id:
        received = (db.query(StockDoc)
                    .filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC), StockDoc.source_id == doc.id,
                            StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None))
                    .order_by(StockDoc.id.desc()).all())
        for child in received:
            _cancel_one(posting_service, db, child, actor_id, reason, on_date)
    _cancel_one(posting_service, db, doc, actor_id, reason, on_date)


def _cancel_one(posting_service, db: Session, doc, actor_id: int, reason: str, on_date=None) -> None:
    from app.modules.stock.posting_service import ConcurrentWrite

    try:
        result = posting_service.cancel_stock_doc(db, doc.id, actor_id, reason[:500], on_date, allow_auto=True,
                                                  retry=False)
    except ConcurrentWrite:
        raise _Busy() from None     # giao dịch đã lùi cả lượt: `sync_receipt` làm lại từ đầu, không ghi nửa chừng
    if not result.posted:
        raise _SyncFail(_issue_message(result.errors, f"Không hủy được phiếu kho {doc.doc_no or doc.code}"))


def _undo_date(db: Session, doc, new_date):
    """Ngày của phiếu gỡ khi LẬP LẠI cả phiếu CHUYỂN: ngày muộn hơn giữa phiếu gốc và phiếu thay thế, khi tháng đó còn mở
    ở mọi kho của phiếu. Agent 6 bắt 28/12: nhận về hết 5.000 ngày 22/12 rồi sửa sang 23/12, phiếu gỡ ghi hôm nay thì từ
    23/12 tới hôm nay sổ có hai lần xuất 5.000, Kho báo ghi lùi làm tồn âm dù kết quả cuối hợp lệ. Gỡ cùng ngày với phiếu
    mới (sửa sang ngày muộn hơn) thì không có khoảng hở. Sửa sang ngày sớm hơn: trả None (ngày hôm nay).
    Tháng đã chốt thì trả None: Kho lấy ngày hôm nay như cũ. Không nới luật Kho: phiếu gỡ vẫn qua đủ kiểm tồn theo ngày."""
    from app.modules.stock.model import StockPeriod
    from app.modules.stock.rules import PERIOD_CLOSED

    if doc.doc_date is None or new_date is None:
        return None
    if new_date < doc.doc_date:
        #  Agent 6 đo 28/12: gỡ trước ngày gốc một hôm trừ kho đến vào ngày chưa có hàng (28 sang 22, 22 sang 21...). Sửa
        #  sang ngày sớm hơn mà ngày gốc không đi được thì gỡ ngày hôm nay như bản trước 8c1fbdda4.
        return None
    when = new_date
    ids = {int(w) for w in (doc.warehouse_id, doc.to_warehouse_id, doc.dest_warehouse_id) if w}
    closed = (db.query(StockPeriod.id).filter(StockPeriod.warehouse_id.in_(ids or {0}),
                                              StockPeriod.period.in_({f"{doc.doc_date:%Y%m}", f"{when:%Y%m}"}),
                                              StockPeriod.status == PERIOD_CLOSED).first())
    return None if closed else when


def _copy_invoice(doc, receipt, actor_id: int) -> None:
    """Hai ô hóa đơn là chữ để in, sửa được sau xác nhận (thiết kế mục 7): chép thẳng, không lập lại phiếu."""
    invoice_no = (receipt.invoice_no or "")[:255]
    if (doc.invoice_no or "") != invoice_no or doc.invoice_date != receipt.invoice_date:
        doc.invoice_no, doc.invoice_date, doc.updated_by = invoice_no, receipt.invoice_date, actor_id


# ── Đọc phiếu đang hiệu lực ────────────────────────────────────────────────────────────────────────────

def _live_docs(db: Session, receipt_id: int) -> list[tuple]:
    """(phiếu, số theo đơn vị dòng đơn) của các phiếu nguồn 8 còn hiệu lực có dòng trỏ lần nhập này, cũ trước mới sau.

    `source_line_id` của phiếu theo Đơn mua hàng là id lần giao, trùng dãy số, nên luôn kèm `source_type` 8 của đầu phiếu."""
    from app.modules.stock.model import StockDoc, StockDocLine

    query = (db.query(StockDoc, StockDocLine)
             .join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
             .filter(StockDoc.source_type == int(StockSourceType.PRODUCTION_ORDER),
                     StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                     StockDocLine.source_line_id == receipt_id)
             .order_by(StockDoc.id, StockDocLine.line_no).populate_existing())
    #  KHÔNG khóa đọc ở đây (Agent 6 đo 26/12): lần nhập mới chưa có phiếu thì `LOCK IN SHARE MODE` giữ khóa khoảng trống ở
    #  cuối index `source_line_id`; hai giao dịch cùng giữ rồi cùng chèn dòng phiếu là khóa chéo (1213), kể cả hai đơn khác
    #  nhau. Đọc thường là đủ: câu đầu tiên của giao dịch là khóa dòng lần nhập (`_lock_receipt`, ngay sau `commit`), MySQL
    #  chụp ảnh ở câu đọc thường đầu tiên SAU đó nên vẫn thấy phiếu mà lượt làm lại trước đã commit.
    rows = query.all()
    by_doc: dict[int, list] = {}
    docs: dict[int, object] = {}
    for doc, ln in rows:
        docs[doc.id] = doc
        qty = _dec(ln.entry_qty) if ln.entry_unit_id and ln.entry_qty is not None else _dec(ln.qty)
        by_doc.setdefault(doc.id, []).append(abs(qty))
    return [(docs[doc_id], sum(parts, ZERO)) for doc_id, parts in by_doc.items()]


def _same_key(db: Session, doc, plan: _Plan) -> bool:
    """Phiếu đang hiệu lực có đúng khóa mà lần nhập cần không. Phiếu gửi (qua Đang vận chuyển) so kho đến bằng kho vật lý
    đích của nó (`dest_warehouse_id`) với kho vật lý chứa ngăn lần nhập chọn."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockDocLine

    first = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).first()
    if first is None:
        return False
    if doc.dest_warehouse_id:
        #  Kho ghi ngăn người chọn vào `dest_warehouse_id` (phiếu cũ có thể ghi kho vật lý): nhận cả hai.
        chosen = db.get(Warehouse, plan.to_warehouse_id) if plan.to_warehouse_id else None
        target_ok = chosen is not None and int(doc.dest_warehouse_id) in (chosen.id, int(chosen.parent_id or 0))
    else:
        target_ok = (doc.to_warehouse_id or None) == (plan.to_warehouse_id or None)
    return (target_ok and int(doc.doc_type) == plan.doc_type and int(doc.reason_id or 0) == plan.reason_id
            and int(doc.warehouse_id or 0) == plan.warehouse_id and doc.doc_date == plan.doc_date
            and int(first.product_id) == plan.product_id and (first.lot_id or None) == (plan.lot_id or None))


# ── Kết thúc ──────────────────────────────────────────────────────────────────────────────────────────

def _plan_inputs(receipt) -> tuple:
    """Các ô của lần nhập quyết định bỏ hay giữ và khóa phiếu cần có (`_plan_for`). Số lượng đọc lại sau khóa nên không
    nằm ở đây, chỉ dấu của nó (về 0 là bỏ)."""
    return (bool(receipt.is_cancelled), _dec(receipt.qty) <= 0, int(receipt.kind or 0), receipt.order_line_id,
            receipt.from_warehouse_id, receipt.to_warehouse_id, receipt.doc_date, receipt.lot_no or "",
            receipt.mfg_date, receipt.exp_date)


def _lock_receipt(db: Session, receipt_id: int, order_line_id: int):
    """Khóa tới hết giao dịch theo THỨ TỰ CHUNG đã chốt với Agent 5 (A1 26/12): dòng đơn → lần nhập → phiếu kho, sổ tồn.
    `save_batch` và `apply_receipt_totals` cũng khóa dòng đơn trước, nên không có chiều ngược gây khóa chéo; hai lượt làm lại
    cùng một lần nhập xếp hàng, không lập hai phiếu. SQLite ghi tuần tự sẵn."""
    from .model import ProductionOrderLine, ProductionReceipt

    if db.bind is not None and db.bind.dialect.name in ("mysql", "postgresql"):
        db.query(ProductionOrderLine.id).filter(ProductionOrderLine.id == order_line_id).with_for_update().first()
        return (db.query(ProductionReceipt).filter(ProductionReceipt.id == receipt_id)
                .populate_existing().with_for_update().one())
    return db.query(ProductionReceipt).filter(ProductionReceipt.id == receipt_id).populate_existing().one()


def _finish(db: Session, receipt, state, posted: Decimal, doc, actor_id: int) -> SyncResult:
    from . import order_status

    receipt.state = int(state)
    receipt.posted_qty = posted
    receipt.stock_doc_id = doc.id if doc is not None else None
    receipt.sync_error = ""
    if hasattr(receipt, "updated_by"):
        receipt.updated_by = actor_id
    db.flush()
    order_status.apply_receipt_totals(db, [receipt.order_line_id])
    db.commit()
    code = (doc.doc_no or doc.code or "") if doc is not None else ""
    return SyncResult(receipt.id, int(state), posted, receipt.stock_doc_id, code, "")


def _record_failure(db: Session, receipt_id: int, message: str, actor_id: int) -> SyncResult:
    """Lùi giao dịch đang dở rồi ghi lỗi trong giao dịch MỚI. Số trên đơn giữ nguyên (`posted_qty` không đổi)."""
    from .model import ProductionReceipt

    db.rollback()
    message = (message or "Ghi sổ kho lỗi").strip()[:ERROR_MAX]
    receipt = db.get(ProductionReceipt, receipt_id)
    if receipt is None:
        return SyncResult(receipt_id, int(ProductionReceiptState.FAILED), ZERO, None, "", message)
    receipt.state = int(ProductionReceiptState.FAILED)
    receipt.sync_error = message
    if hasattr(receipt, "updated_by"):
        receipt.updated_by = actor_id
    db.commit()
    logger.info("Lần nhập %s ghi sổ kho lỗi: %s", receipt_id, message)
    code = ""
    if receipt.stock_doc_id:
        from app.modules.stock.model import StockDoc

        doc = db.get(StockDoc, receipt.stock_doc_id)
        code = (doc.doc_no or doc.code or "") if doc is not None else ""
    return SyncResult(receipt.id, receipt.state, _dec(receipt.posted_qty), receipt.stock_doc_id, code, message)


def _guard_line_moves(db: Session, receipt, new_qty: Decimal) -> None:
    """Luật mức dòng đơn (Agent 4 bắt trên dev 28/12): tổng TRẢ HÀNG của dòng không vượt tổng NHẬN VỀ. Không dựa vào tồn
    kho: kho công ty còn hàng cùng mã của đơn khác thì phiếu ngược vẫn đi được và *đã nhận về* thành số âm.

    Chỉ xét khi lần này làm lệch thêm (giảm / bỏ nhận về, thêm / tăng trả hàng). Lần khác của dòng đang chờ ghi sổ (cùng
    lượt lưu) tính theo số SẼ có theo hướng có lợi: trả hàng lấy số nhỏ hơn, nhận về lấy số lớn hơn giữa số đã ghi và số
    mới, để một lượt vừa giảm nhận về vừa bỏ trả hàng không bị chặn oan dù lần nào ghi sổ trước. Gọi sau khi đã khóa dòng."""
    from .model import ProductionReceipt

    kind = int(receipt.kind or 0)
    home, back = int(ProductionReceiptKind.BRING_HOME), int(ProductionReceiptKind.RETURN)
    posted = _dec(receipt.posted_qty)
    if not ((kind == home and new_qty < posted) or (kind == back and new_qty > posted)):
        return
    homes = returns = ZERO
    home_rows = []
    for other in db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == receipt.order_line_id,
                                                    ProductionReceipt.id != receipt.id,
                                                    ProductionReceipt.kind.in_((home, back))):
        target = ZERO if other.is_cancelled else _dec(other.qty)
        done = _dec(other.posted_qty)
        if int(other.kind) == home:
            homes += max(done, target)
            if max(done, target) > 0:
                home_rows.append(other.id)
        else:
            returns += min(done, target)
    if kind == home:
        if returns > homes + new_qty:
            raise _SyncFail(reduce_home_message(returns, single_home=not home_rows))
    elif returns + new_qty > homes:
        raise _SyncFail(return_over_message(homes))


def reduce_home_message(returned: Decimal, single_home: bool = False) -> str:
    """Câu khi giảm / bỏ NHẬN VỀ xuống dưới số đã trả lại nơi gia công. Dùng chung lúc ghi sổ (đây) và lúc lưu
    (`receipt_service.save_batch`, Agent 5) để hai lớp chặn nói cùng một câu."""
    source = " từ lần nhận về này" if single_home else ""
    return f"Không giảm được: {_qty_text(returned)} đã trả lại nơi gia công{source}; bỏ hoặc giảm Trả hàng trước"


def return_over_message(received: Decimal) -> str:
    """Câu khi thêm / tăng TRẢ HÀNG vượt số đã nhận về của dòng (dùng chung lúc ghi sổ và lúc lưu)."""
    return f"Không trả được: dòng này mới nhận về {_qty_text(received)}; trả hàng không vượt số đã nhận về"


def _return_hint(db: Session, receipt_id: int, message: str) -> str:
    """Câu báo dễ hiểu khi giảm / bỏ lần NHẬN VỀ bị Kho chặn vì thiếu tồn ở kho công ty mà nguyên nhân là hàng đã TRẢ lại
    nơi gia công (A1 chốt 28/12). Chỉ đổi câu khi phần thiếu nằm gọn trong số đã trả của dòng; thiếu vì hàng đã xuất đi
    chỗ khác thì giữ nguyên câu của Kho. Trả hàng gắn với dòng chứ không với lần nhận về cụ thể: chỉ ghi *từ lần nhận về
    này* khi dòng có đúng một lần nhận về còn hiệu lực. Mã theo lô hoặc dòng đơn khác đơn vị tồn: giữ câu của Kho."""
    from sqlalchemy import func

    from app.modules.product.model import Product
    from app.modules.stock.model import StockBalance

    from .model import ProductionOrderLine, ProductionReceipt

    if "Không đủ tồn" not in (message or ""):
        return message
    receipt = db.get(ProductionReceipt, receipt_id)
    if receipt is None or int(receipt.kind or 0) != int(ProductionReceiptKind.BRING_HOME) or not receipt.to_warehouse_id:
        return message
    line = db.get(ProductionOrderLine, receipt.order_line_id)
    product = db.get(Product, line.product_id) if line is not None else None
    if product is None or getattr(product, "track_lot", False) \
            or (line.unit_id and product.stock_unit_id and int(line.unit_id) != int(product.stock_unit_id)):
        return message
    want = ZERO if receipt.is_cancelled else _dec(receipt.qty)
    reduce_by = _dec(receipt.posted_qty) - want
    siblings = db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id,
                                                   ProductionReceipt.posted_qty > 0).all()
    returned = sum((_dec(r.posted_qty) for r in siblings if int(r.kind or 0) == int(ProductionReceiptKind.RETURN)), ZERO)
    on_hand = _dec(db.query(func.coalesce(func.sum(StockBalance.qty), 0))
                   .filter(StockBalance.warehouse_id == receipt.to_warehouse_id,
                           StockBalance.product_id == product.id).scalar())
    gap = reduce_by - on_hand
    if reduce_by <= 0 or returned <= 0 or gap <= 0 or gap > returned:
        return message
    homes = [r for r in siblings if int(r.kind or 0) == int(ProductionReceiptKind.BRING_HOME)]
    return reduce_home_message(returned, single_home=len(homes) == 1 and homes[0].id == receipt.id)


def _qty_text(value: Decimal) -> str:
    """1.500 / 12,5 theo cách viết số của màn (chấm ngăn nghìn, phẩy thập phân)."""
    text = f"{value.normalize():,f}" if value == value.to_integral() else f"{value:,.3f}".rstrip("0")
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def _issue_message(errors, fallback: str) -> str:
    """Câu lỗi không kèm số tồn (người xem đơn chưa chắc được xem tồn kho đó), như đồng bộ Đơn mua hàng."""
    if not errors:
        return fallback
    logger.warning("Ghi sổ lần nhập sản xuất lỗi: %s", errors[0].message)
    return getattr(errors[0], "public_message", "") or errors[0].message


def _is_lock_error(exc: OperationalError) -> bool:
    code = getattr(getattr(exc, "orig", None), "args", (None,))[0]
    return code in _LOCK_ERRORS


def _http_message(exc: HTTPException) -> str:
    detail = exc.detail
    if isinstance(detail, str):
        return detail
    if isinstance(detail, dict):
        return str(detail.get("message") or detail.get("detail") or "Ghi sổ kho lỗi")
    return "Ghi sổ kho lỗi"


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO
