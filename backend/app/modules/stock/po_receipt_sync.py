"""Đồng bộ hai chiều số nhận giữa ĐMH và sổ kho sản xuất (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 8).

Chiều kho → ĐMH (`apply_doc_to_po`): móc ở cuối `posting_service._post_once`, CÙNG giao dịch với việc ghi sổ, cho phiếu
`po_sync_mode` 1 (kho lập ở màn phiếu kho) và 2 (màn thủ kho lập), kể cả phiếu hủy của chúng. Ghi thẳng `received_qty`, không bắt
phần chênh (chống vòng lặp). Ca không ghi ngay được (đơn chưa duyệt, đơn vị không đổi được, lần giao đã xóa, số sẽ âm) thì KHÔNG chặn
phiếu: thêm dòng chờ chiều 2.

Chiều ĐMH → kho (`apply_po_deltas`): các dòng chờ chiều 1 do `receipt_delta.capture` bắt, gom theo lần giao và kho, mỗi vòng một
giao dịch: lập phiếu nhập mã 3 (tự sinh), xác nhận, hủy phiếu mã 3 mới nhất khi số giảm, hoặc lập phiếu điều chỉnh giảm.

`sync_po` chạy cả hai loại dòng chờ, tự commit từng bước, nuốt mọi lỗi; chỉ gọi ở hàm ngoài cùng SAU commit cuối.

Thứ tự khóa: hàm xác nhận khóa dòng tồn trước, móc khóa đơn sau; không chỗ nào khóa đơn rồi mới khóa dòng tồn.
"""
import logging
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.core.stock_codes import (PoSyncMode, ReceiptDeltaCause, ReceiptDeltaDirection, ReceiptDeltaState, StockDocStatus,
                                  StockDocType, StockSourceType)
from app.core.vn_time import vn_today
from app.modules.catalog.model import Unit, Warehouse

from . import pack_spec
from .model import PoReceiptDelta, StockDoc, StockDocLine, StockLot, StockPeriod, StockReason
from .reason_seed import REASON_PURCHASE

logger = logging.getLogger("app.stock.po_receipt_sync")

ZERO = Decimal("0")
QTY_STEP = Decimal("0.001")          # ba số lẻ của cột số lượng
FACTOR_STEP = Decimal("0.000001")    # sáu số lẻ của cột hệ số
REASON_SUPPLIER_RETURN = "XUAT_TRA"
REASON_RECONCILE = "DC_DOI_CHIEU"
MAX_ROUNDS = 10
GENERIC_ERROR = "Lỗi hệ thống khi ghi sổ kho, báo quản trị"
UNIT_ERROR_PREFIX = "Đơn vị phiếu"
PACK_ERROR_PREFIX = "Số nhận trên đơn đã lưu nhưng chưa biết 1 "     # dòng chờ thiếu quy cách: màn hiện nút Chọn quy cách
#  Câu báo dòng chờ nói rõ ai làm gì (soát câu báo nhóm B, A1 chốt 25/12). Người bấm Bỏ qua: người có quyền duyệt phiếu kho.
SKIP_TAIL = "người có quyền duyệt phiếu kho bấm Bỏ qua ở dòng chờ này kèm lý do"
GONE_DELIVERY = f"Lần giao đã bị xóa nên phần chờ này không ghi được nữa: {SKIP_TAIL}"
GONE_PO = f"Đơn đã bị xóa nên phần chờ này không ghi được nữa: {SKIP_TAIL}"
PO_NOT_APPROVED = "Đơn chưa duyệt: máy tự ghi ở lần đồng bộ sau khi đơn được duyệt (hoặc bấm Thử ghi lại sổ kho)"
NO_COMPANY = "Đơn chưa có công ty và kho không gắn công ty: Thu mua chọn công ty cho đơn, rồi bấm Thử ghi lại sổ kho"
UNFINISHED = "Chưa ghi xong vào sổ kho, bấm Thử ghi lại sổ kho"


def unit_mismatch_message(doc_unit: str, po_unit: str) -> str:
    return (f"{UNIT_ERROR_PREFIX} kho ({doc_unit}) khác đơn vị trên đơn ({po_unit or 'chưa ghi'}) nên máy không tự cộng vào số "
            f"nhận của đơn: Thu mua sửa số nhận trên đơn cho đúng, rồi {SKIP_TAIL}. Bấm Thử ghi lại sổ kho không giải quyết được")


def short_received_message(have: Decimal, minus: Decimal) -> str:
    return (f"Phiếu kho trừ {_fmt(minus)} nhưng số nhận trên đơn chỉ còn {_fmt(have)}: Thu mua kiểm lại số nhận của lần giao; "
            f"đúng thì {SKIP_TAIL}")


def missing_unit_catalog_message(code: str, po_unit: str, retry: str) -> str:
    """Mã chưa có đơn vị tồn và đơn vị ĐMH không có trong danh mục (nhóm B mục 5): cùng đuôi việc phải làm theo đường ghi."""
    return (f"Mã {code} chưa có đơn vị tồn và đơn vị trên ĐMH ({po_unit or 'trống'}) không có trong danh mục đơn vị (thiếu đơn vị "
            f"thì nhờ người quản lý danh mục Đơn vị tính thêm). {retry}")
#  Đơn ở các trạng thái này thì số nhận có hiệu lực: chiều kho → ĐMH ghi ngay, chiều ĐMH → kho bắt phần chênh (`receipt_delta`).
#  Đơn đã hủy cũng tính: hàng đã về thì số nhận và sổ kho vẫn phải đúng.
WRITABLE_PO_STATUSES = ("approved", "partial", "received", "processing", "completed", "cancelled")
_LOCK_ERRORS = (1213, 1205)
_PENDING, _DONE, _SKIPPED = (int(ReceiptDeltaState.PENDING), int(ReceiptDeltaState.DONE), int(ReceiptDeltaState.SKIPPED))
_TO_STOCK, _TO_PO = int(ReceiptDeltaDirection.PO_TO_STOCK), int(ReceiptDeltaDirection.STOCK_TO_PO)
_SYNC_MODES = (int(PoSyncMode.STOCK_SCREEN), int(PoSyncMode.RECEIVING))
_PRICED_MODES = (*_SYNC_MODES, int(PoSyncMode.FROM_PO))


def _sync_error(errors, fallback: str, po_id: int, doc_id: int) -> "SyncError":
    """Rà lượt 4 N2: câu lỗi ghi vào dòng chờ và màn ĐMH là bản không số tồn (người xem đơn chưa chắc được xem tồn kho đó);
    bản đủ số chỉ vào log máy chủ."""
    if not errors:
        return SyncError(fallback)
    logger.warning("Đồng bộ ĐMH %s: phiếu kho %s không ghi được: %s", po_id, doc_id, errors[0].message)
    return SyncError(errors[0].public_message)


class SyncError(Exception):
    """Lỗi nghiệp vụ khi ghi phần chênh: câu báo hiện thẳng ở dòng chờ. `hint`: lời nhắc riêng cho người đang bấm (theo quyền
    của họ), chỉ ghép vào câu trả về ngay lúc bấm, KHÔNG lưu vào dòng chờ mà người khác đọc (biên bản rà 24/12 N7)."""

    def __init__(self, message: str, hint: str = ""):
        super().__init__(message)
        self.hint = hint


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _fmt(value: Decimal) -> str:
    text = f"{Decimal(value).normalize():f}"
    return text if text not in ("-0", "") else "0"


def _same(a: str | None, b: str | None) -> bool:
    return bool((a or "").strip()) and (a or "").strip().casefold() == (b or "").strip().casefold()


def is_lock_error(exc: Exception) -> bool:
    """Lỗi khóa của MySQL: 1213 kẹt khóa, 1205 chờ khóa quá lâu. Hàm xác nhận đổi thành `_Retry` để chạy lại cả lần."""
    orig = getattr(exc, "orig", None)
    args = getattr(orig, "args", ()) or ()
    return bool(args) and args[0] in _LOCK_ERRORS


def po_unit_of(item) -> str:
    """Đơn vị ĐMH của số nhận: LUÔN là đơn vị của dòng (mục 8.5). Đơn vị vận chuyển của lần giao (Kiện, Chuyến) chỉ để tính cước."""
    return (getattr(item, "unit", "") or "").strip()


def in_stock_unit(po_unit: str | None, stock_unit_name: str | None) -> bool:
    """Số theo đơn vị ĐMH đã là số theo đơn vị tồn: trùng tên, hoặc dòng đơn trống đơn vị (biên bản rà đợt 1 V2)."""
    return not (po_unit or "").strip() or _same(stock_unit_name, po_unit)


def common_factor(unit: Unit | None, stock_unit: Unit | None) -> Decimal | None:
    """1 `unit` bằng bao nhiêu đơn vị tồn theo hệ số chung ở Danh mục Đơn vị (Kg với Gram, Lít với ML); đơn vị đếm, đóng gói, khác
    nhóm hay chênh quá lớn thì None: phải có quy cách."""
    from app.modules.product_supplier_code.unit_factor import auto_factor

    try:
        return auto_factor(unit, stock_unit)
    except HTTPException:
        return None


def _units_by_id(db: Session, ids) -> dict[int, Unit]:
    """Đơn vị theo id, kèm MỌI đơn vị đo lường có hệ số chung (hơn chục dòng) để `line_qty_in_po_unit` đổi được Kg với Gram."""
    ids = {i for i in ids if i}
    return ({u.id: u for u in db.query(Unit).filter(or_(Unit.id.in_(ids), Unit.factor_to_base.isnot(None))).all()}
            if ids else {})


def line_qty_in_po_unit(line: StockDocLine, origin: StockDocLine | None, po_unit: str, units: dict[int, Unit]) -> Decimal | None:
    """Số của dòng phiếu theo đơn vị ĐMH (mục 8.5), không dấu. Dòng phiếu hủy đọc đơn vị giao dịch ở dòng gốc. Đơn Kg mà phiếu gõ
    theo Gram, theo Bao thì đổi từ số vào kho bằng hệ số chung. None: không đổi được."""
    source = origin if (origin is not None and not line.entry_unit_id) else line
    entry_unit = units.get(source.entry_unit_id) if source.entry_unit_id else None
    if entry_unit is not None and _same(entry_unit.name, po_unit) and source.entry_qty is not None:
        return abs(_dec(source.entry_qty))
    stock_unit = units.get(line.unit_id)
    if not (po_unit or "").strip() or (stock_unit is not None and _same(stock_unit.name, po_unit)):
        return abs(_dec(line.qty))
    factor = common_factor(next((u for u in units.values() if _same(u.name, po_unit)), None), stock_unit)
    return (abs(_dec(line.qty)) / factor).quantize(QTY_STEP, rounding=ROUND_HALF_UP) if factor else None


def _unit_label(line: StockDocLine, origin: StockDocLine | None, units: dict[int, Unit]) -> str:
    source = origin if (origin is not None and not line.entry_unit_id) else line
    unit = units.get(source.entry_unit_id) or units.get(line.unit_id)
    return unit.name if unit else "chưa rõ"


def normal_warehouse_of(db: Session, warehouse: Warehouse | None) -> Warehouse | None:
    """Kho thường của một kho: kho lỗi thì lấy ngăn Dùng được đang dùng của cùng kho vật lý (`usable_sub_of`, plan 261216 rút gọn
    kho con mục 3.2), không có thì chính nó. Ngăn đã gộp đi qua `resolve_active_sub` trước. Kho cũ chưa xếp ba cấp: kho anh em
    không lỗi, không nhóm, đang dùng."""
    from .warehouse_tree import parent_site, resolve_active_sub, usable_sub_of

    warehouse = resolve_active_sub(db, warehouse)
    if warehouse is None or not warehouse.is_defect or not warehouse.parent_id:
        return warehouse
    site = parent_site(db, warehouse)
    if site is not None and site.id != warehouse.id:
        return usable_sub_of(db, site.id) or warehouse
    sibling = (db.query(Warehouse).filter(Warehouse.parent_id == warehouse.parent_id, Warehouse.is_defect.is_(False),
                                          Warehouse.is_group.is_(False), Warehouse.is_active.is_(True))
               .order_by(Warehouse.id).first())
    return sibling or warehouse


# ── Giá ĐMH điền lúc xác nhận (mục 6.3) ──────────────────────────────────────────────────────────────

def po_line_costs(db: Session, lines: list[StockDocLine]) -> dict[int, tuple[Decimal, Decimal | None]]:
    """Giá chưa VAT của dòng ĐMH quy VND cho từng dòng phiếu nhập trỏ lần giao: id dòng -> (đơn giá theo đơn vị tồn, tiền khi dòng
    gõ theo đơn vị giao dịch, không thì None). Tiền = số theo đơn vị ĐMH × giá, khớp công nợ, không nhân lại từ đơn giá đã làm tròn.
    Dòng không đổi được đơn vị thì không có trong kết quả (không đoán)."""
    from app.modules.purchase_order.base_service import rate_of
    from app.modules.purchase_order.model import PODelivery, POItem

    targets = [ln for ln in lines if ln.source_line_id]
    if not targets:
        return {}
    deliveries = {d.id: d for d in db.query(PODelivery).filter(PODelivery.id.in_({ln.source_line_id for ln in targets})).all()}
    item_ids = {d.po_item_id for d in deliveries.values()}
    items = {i.id: i for i in db.query(POItem).filter(POItem.id.in_(item_ids)).all()} if item_ids else {}
    units = _units_by_id(db, {u for ln in targets for u in (ln.unit_id, ln.entry_unit_id)})
    out = {}
    for line in targets:
        delivery = deliveries.get(line.source_line_id)
        item = items.get(delivery.po_item_id) if delivery else None
        if item is None:
            continue
        price = _dec(item.price) * Decimal(str(rate_of(item)))
        po_unit = po_unit_of(item)
        entry_unit = units.get(line.entry_unit_id) if line.entry_unit_id else None
        stock_unit = units.get(line.unit_id)
        if entry_unit is not None and line.entry_qty is not None and _same(entry_unit.name, po_unit):
            #  Bản rà N7: đơn giá = thành tiền ÷ số vào kho. Số vào kho sửa tay (10 Thùng, 238 Chai) thì chia cho 24 là lệch tiền.
            amount = (_dec(line.entry_qty) * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            stock = abs(_dec(line.qty))
            factor = _dec(line.entry_factor) or Decimal("1")
            out[line.id] = (((abs(amount) / stock) if stock else (price / factor)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
                            amount)
        elif stock_unit is not None and _same(stock_unit.name, po_unit):
            out[line.id] = (price.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP), None)
        else:
            po_qty = line_qty_in_po_unit(line, None, po_unit, units)
            if po_qty is not None and _dec(line.qty):
                amount = (po_qty * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                out[line.id] = ((amount / abs(_dec(line.qty))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
                                amount if line.entry_qty is not None else None)
    return out


def is_po_priced(doc: StockDoc) -> bool:
    """Phiếu nhập mang giá ĐMH (mã 1, 2, 3), không phải phiếu hủy."""
    return (int(doc.doc_type) == int(StockDocType.RECEIPT) and not doc.reverses_doc_id
            and int(doc.po_sync_mode or 0) in _PRICED_MODES)


def fill_po_prices(db: Session, doc: StockDoc, lines: list[StockDocLine]) -> list[tuple[StockDocLine, object, object]]:
    """Điền `unit_cost` (và `amount` khi dòng gõ theo đơn vị giao dịch) cho dòng phiếu nhập mã 1, 2, 3 trỏ lần giao, bằng giá chưa
    VAT của dòng ĐMH quy VND. Trả danh sách (dòng, giá cũ, tiền cũ) để xem trước trả lại như cũ.

    Phiếu nháp KHÔNG mang giá ĐMH (người sửa phiếu không thấy, không gõ được); chỉ lúc xác nhận mới điền.
    """
    if not is_po_priced(doc):
        return []
    saved = []
    costs = po_line_costs(db, lines)
    for line in lines:
        if line.id in costs:
            saved.append((line, line.unit_cost, line.amount))
            line.unit_cost, line.amount = costs[line.id]
    return saved


_LAST_PRICE_STATUSES = ("approved", "partial", "received", "completed")    # cùng bộ `purchase_order.serializer._PO_APPROVED_STATUSES`
_LAST_PRICE_ROWS = 20


def last_purchase_costs(db: Session, products: dict[int, tuple[str, str]], company_id: int) -> dict[int, Decimal]:
    """Giá mua gần nhất chưa VAT quy VND của từng mã (D19), chỉ lấy dòng ĐMH có đơn vị trùng đơn vị tồn (khác đơn vị thì xét lần mua
    trước đó, không quy đổi). `products`: id mã -> (mã, tên đơn vị tồn). Chỉ ĐMH đã duyệt (đã duyệt, nhận một phần, đã nhận, hoàn
    tất) CÙNG công ty với phiếu (đơn không ghi công ty thì lấy công ty của kho trên dòng hoặc kho ghi riêng ở lần giao, kho con không ghi công ty theo kho
    vật lý cha: bản rà vòng 2 N3, vòng 3 N8); đơn bị trả lại, chờ duyệt, đã hủy, đơn của công ty khác không tính (bản rà D18/D19 C2). Mỗi mã
    xét tối đa `_LAST_PRICE_ROWS` dòng mới nhất."""
    from sqlalchemy.orm import aliased

    from app.modules.purchase_order.base_service import rate_of
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    #  Bản rà vòng 3 N8: kho của công ty gồm kho con không ghi công ty mà kho vật lý cha ghi; đơn không ghi công ty thì xét cả kho
    #  trên dòng lẫn kho ghi riêng ở lần giao.
    parent = aliased(Warehouse)
    company_codes = (select(Warehouse.code).select_from(Warehouse).outerjoin(parent, parent.id == Warehouse.parent_id)
                     .where(func.coalesce(func.nullif(Warehouse.company_id, 0), parent.company_id) == company_id))
    delivered_here = (select(PODelivery.id).where(PODelivery.po_item_id == POItem.id,
                                                  PODelivery.warehouse_code.in_(company_codes)).exists())
    out: dict[int, Decimal] = {}
    for pid, (code, unit) in products.items():
        if not code:
            continue
        rows = (db.query(POItem).join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
                .filter(POItem.product_code == code, POItem.price > 0, PurchaseOrder.status.in_(_LAST_PRICE_STATUSES),
                        or_(PurchaseOrder.company_id == company_id,
                            and_(func.coalesce(PurchaseOrder.company_id, 0) == 0,
                                 or_(POItem.warehouse_code.in_(company_codes), delivered_here))))
                .order_by(PurchaseOrder.order_date.desc(), POItem.id.desc()).limit(_LAST_PRICE_ROWS).all())
        item = next((it for it in rows if _same(it.unit, unit)), None)
        if item is not None:
            out[pid] = (_dec(item.price) * Decimal(str(rate_of(item)))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    return out


def fill_receipt_prices(db: Session, doc: StockDoc, lines: list[StockDocLine]) -> list[tuple[StockDocLine, object, object]]:
    """Giá máy điền lúc xác nhận phiếu nhập (D18, D19): dòng theo ĐMH lấy giá ĐMH; dòng hàng của mình còn trống giá thì lấy giá mua
    gần nhất của mã, không có thì 0 (luật 13 cảnh báo). Trả (dòng, giá cũ, tiền cũ) như `fill_po_prices`."""
    from app.core.stock_codes import StockOwner
    from app.modules.product.model import Product

    if int(doc.doc_type) != int(StockDocType.RECEIPT) or doc.reverses_doc_id:
        return []
    saved = fill_po_prices(db, doc, lines)
    priced = {id(line) for line, _, _ in saved}
    rest = [ln for ln in lines if id(ln) not in priced and ln.unit_cost is None
            and int(ln.owner_type or 1) == int(StockOwner.OWN) and not (is_po_priced(doc) and ln.source_line_id)]
    zero_cost = bool(doc.reason_id and db.query(StockReason.is_zero_cost).filter(StockReason.id == doc.reason_id).scalar())
    if not rest or zero_cost:
        return saved
    units = _units_by_id(db, {ln.unit_id for ln in rest})
    codes = dict(db.query(Product.id, Product.code).filter(Product.id.in_({ln.product_id for ln in rest})).all())
    costs = last_purchase_costs(db, {ln.product_id: (codes.get(ln.product_id, ln.product_code),
                                                     units[ln.unit_id].name if ln.unit_id in units else "") for ln in rest},
                                doc.company_id)
    for line in rest:
        saved.append((line, line.unit_cost, line.amount))
        line.unit_cost = costs.get(line.product_id, ZERO)
        if line.entry_qty is not None:
            line.amount = None          # tiền tính lại theo giá vừa điền, không giữ tiền cũ của đơn vị giao dịch
    return saved


# ── Kho → ĐMH (mục 8.3) ──────────────────────────────────────────────────────────────────────────────

def _apply_to_delivery(db: Session, delivery, item, signed: Decimal, on_date: date, warehouse: Warehouse | None, *,
                       is_receipt: bool) -> None:
    """Cộng số vào lần giao; nhập mua thì cập nhật ngày nhận, lần giao chưa có kho thì lấy kho thường của kho phiếu."""
    delivery.received_qty = _dec(delivery.received_qty) + signed
    if is_receipt:
        text = on_date.isoformat()
        if not (delivery.received_date or "").strip() or text > (delivery.received_date or ""):
            delivery.received_date = text
        if not (delivery.warehouse_code or "").strip() and not (item.warehouse_code or "").strip() and warehouse is not None:
            normal = normal_warehouse_of(db, warehouse)
            delivery.warehouse_code = normal.code if normal else warehouse.code


def _add_stock_pending(db: Session, doc: StockDoc, delivery_id: int, delivery, item, qty: Decimal, error: str, actor_id: int,
                       po_id: int, warehouse: Warehouse | None) -> None:
    db.add(PoReceiptDelta(
        direction=_TO_PO, po_id=po_id, po_item_id=(delivery.po_item_id if delivery else 0), delivery_id=delivery_id,
        delivery_no=int(delivery.delivery_no or 0) if delivery else 0,
        product_code=((item.product_code if item else "") or "")[:50],
        warehouse_code=((warehouse.code if warehouse else "") or "")[:50], receipt_date=doc.doc_date, qty_delta=qty,
        cause=int(ReceiptDeltaCause.DOC_PENDING), state=_PENDING, stock_doc_id=doc.id, error=error[:500],
        created_by=actor_id, updated_by=actor_id))


def apply_doc_to_po(db: Session, doc: StockDoc, lines: list[StockDocLine], actor_id: int, *, is_reversal: bool) -> list[int]:
    """Cộng (Nhập mua) hoặc trừ (Trả nhà cung cấp; phiếu hủy thì ngược lại) số nhận của lần giao mà dòng phiếu trỏ tới.

    Chạy trong giao dịch xác nhận, sau khi ghi sổ; KHÔNG tự commit, KHÔNG bắt phần chênh. Đọc lại đơn và lần giao CÓ KHÓA
    (`populate_existing`): luật kiểm đã nạp chúng vào phiên trước khi khóa. Trả id đơn đã đụng.
    """
    from app.modules.purchase_order.delivery_service import recompute_effects
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    if int(doc.po_sync_mode or 0) not in _SYNC_MODES:
        return []
    reason_code = db.query(StockReason.code).filter(StockReason.id == doc.reason_id).scalar() if doc.reason_id else None
    if reason_code not in (REASON_PURCHASE, REASON_SUPPLIER_RETURN):
        return []
    targets = [ln for ln in lines if ln.source_line_id]
    if not targets:
        return []
    sign = Decimal("1") if reason_code == REASON_PURCHASE else Decimal("-1")
    if is_reversal:
        sign = -sign
    po = (db.query(PurchaseOrder).filter(PurchaseOrder.id == doc.source_id).with_for_update().populate_existing().first()
          if doc.source_id else None)
    if po is None:
        logger.warning("Phiếu kho %s trỏ đơn %s không còn: bỏ qua đồng bộ sang ĐMH", doc.code, doc.source_id)
        return []
    #  Khóa và đọc lại MỌI lần giao, dòng hàng của đơn (không chỉ lần giao phiếu trỏ tới): `recompute_effects` tính lại cả đơn từ
    #  chúng, đọc bản cũ trong phiên là ghi đè số người khác vừa lưu.
    deliveries = {d.id: d for d in db.query(PODelivery).filter(PODelivery.po_id == po.id).order_by(PODelivery.id)
                  .with_for_update().populate_existing().all()}
    items = {i.id: i for i in db.query(POItem).filter(POItem.po_id == po.id).order_by(POItem.id)
             .with_for_update().populate_existing().all()}
    stray = {ln.source_line_id for ln in targets} - set(deliveries)
    if stray:                    # lần giao của đơn khác: chỉ để báo dòng chờ, không ghi
        deliveries.update({d.id: d for d in db.query(PODelivery).filter(PODelivery.id.in_(stray)).all()})
    ref_ids = {ln.ref_line_id for ln in targets if ln.ref_line_id}
    origins = {ln.id: ln for ln in db.query(StockDocLine).filter(StockDocLine.id.in_(ref_ids)).all()} if ref_ids else {}
    units = _units_by_id(db, {u for ln in (*targets, *origins.values()) for u in (ln.unit_id, ln.entry_unit_id)})
    warehouse = db.query(Warehouse).filter(Warehouse.id == doc.warehouse_id).first()
    changed = False
    for line in targets:
        delivery = deliveries.get(line.source_line_id)
        item = items.get(delivery.po_item_id) if delivery else None
        origin = origins.get(line.ref_line_id) if is_reversal else None
        if delivery is None or item is None or po.is_deleted or delivery.po_id != po.id:
            _add_stock_pending(db, doc, line.source_line_id, delivery, item, sign * _dec(line.qty), GONE_DELIVERY,
                               actor_id, po.id, warehouse)
            continue
        po_unit = po_unit_of(item)
        qty = line_qty_in_po_unit(line, origin, po_unit, units)
        if qty is None:
            message = unit_mismatch_message(_unit_label(line, origin, units), po_unit)
            _add_stock_pending(db, doc, delivery.id, delivery, item, sign * _dec(line.qty), message, actor_id, po.id, warehouse)
            continue
        signed = sign * qty
        if (po.status or "") not in WRITABLE_PO_STATUSES:
            _add_stock_pending(db, doc, delivery.id, delivery, item, signed, PO_NOT_APPROVED, actor_id, po.id, warehouse)
            continue
        have = _dec(delivery.received_qty)
        if have + signed < 0:
            _add_stock_pending(db, doc, delivery.id, delivery, item, signed,
                               short_received_message(have, -signed), actor_id, po.id, warehouse)
            continue
        _apply_to_delivery(db, delivery, item, signed, doc.doc_date, warehouse,
                           is_receipt=(reason_code == REASON_PURCHASE and not is_reversal))
        delivery.updated_by = actor_id
        changed = True
    if changed:
        db.flush()
        recompute_effects(db, po, actor_id)
    db.flush()
    return [po.id]


def doc_po_ids(db: Session, doc_ids) -> set[int]:
    """Các đơn mà phiếu (mã 1, 2) trỏ tới: nơi gọi chạy `after_receipt_saved` và `sync_po` cho chúng sau commit."""
    doc_ids = [i for i in doc_ids if i]
    if not doc_ids:
        return set()
    rows = (db.query(StockDoc.source_id).filter(StockDoc.id.in_(doc_ids), StockDoc.po_sync_mode.in_(_SYNC_MODES),
                                                 StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER)).all())
    return {sid for (sid,) in rows if sid}


def after_doc_saved(db: Session, po_ids, actor_id: int) -> None:
    """Sau commit của xác nhận / hủy phiếu mã 1, 2: việc phụ của ĐMH (tiến độ, YCMH, sổ giá, lịch sử mua) rồi `sync_po`."""
    from app.modules.purchase_order.edit_service import after_receipt_saved
    from app.modules.purchase_order.model import PurchaseOrder

    for po_id in sorted(set(po_ids)):
        try:
            po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
            if po is not None:
                after_receipt_saved(db, po, actor_id)
        except Exception:  # noqa: BLE001 — việc phụ sau commit không làm hỏng việc chính
            db.rollback()
            logger.exception("Việc phụ của ĐMH %s sau khi ghi sổ kho lỗi", po_id)
        sync_po(db, po_id, actor_id)


# ── ĐMH → kho (mục 8.4, 8.5, 8.6) ────────────────────────────────────────────────────────────────────

def previous_factor(db: Session, product_id: int, entry_unit_id: int, supplier_id: int | None) -> Decimal | None:
    """Hệ số lần trước của mã với đơn vị giao dịch này, CÙNG nhà cung cấp của ĐMH: dòng phiếu nhập ĐÃ XÁC NHẬN gần nhất, đơn vị tồn
    đúng đơn vị tồn hiện nay (biên bản rà đợt 1 V1, N-c; A1 chốt 25/12 thêm nhà cung cấp; cùng luật `incoming_split.stock_factors`)."""
    from app.modules.product.model import Product

    from .pack_spec import previous_factor as posted_previous_factor

    product = db.get(Product, product_id)
    return posted_previous_factor(db, product, entry_unit_id, supplier_id) if product is not None else None


def po_supplier_id(db: Session, supplier_code: str | None) -> int | None:
    """Id nhà cung cấp theo mã ghi trên ĐMH (ĐMH lưu mã, phiếu kho lưu id)."""
    from app.modules.supplier.model import Supplier

    code = (supplier_code or "").strip()
    return db.query(Supplier.id).filter(Supplier.code == code).scalar() if code else None


# Đơn vị chứa hàng: ĐMH ghi các đơn vị này thì nhận hàng KHÔNG tự lấy làm đơn vị tồn của mã chưa có đơn vị, vì gần như không bao giờ
# là đơn vị Kho đếm, và ghi nhầm thì khó sửa (luật 3 chặn đổi id khi mã đã có sổ). So bằng khóa tên chuẩn (`normalize_name_key`).
# Thêm bớt đơn vị: sửa đúng một chỗ này. A1 chốt 24/12 (phương án A): KHÔNG dùng cả nhóm *Đóng gói* của danh mục, vì nhóm đó có
# Chai, Hộp, Gói, Lon, Cuộn, Túi, Bịch, thường chính là đơn vị tồn; Xô, Can cũng hay là đơn vị tồn thật nên để ngoài.
CONTAINER_UNITS = ("Thùng", "Bao", "Kiện", "Pallet", "Lốc")


CONTAINER_UNIT_HINT = " Bạn chưa có quyền ghi ở màn Mã chưa có đơn vị: nhờ người khai mã chọn đơn vị."


def container_unit_message(code: str, unit_name: str, retry: str = "") -> str:
    """Câu báo trung tính khi ĐMH ghi đơn vị chứa hàng; lời nhắc theo quyền người bấm là `CONTAINER_UNIT_HINT`. `retry`: đuôi
    câu theo đường ghi (`unit_suggest.RETRY_RECORD` / `RETRY_SYNC`), trống là ghi lại lần nhận."""
    from .unit_suggest import RETRY_RECORD

    return (f"Mã {code} chưa có đơn vị tồn; ĐMH ghi {unit_name} là đơn vị đóng gói nên máy không tự điền. "
            f"{retry or RETRY_RECORD}")


def unit_by_name(db: Session, name: str) -> Unit | None:
    """Đơn vị danh mục theo tên trên chứng từ, cùng luật bộ đồng bộ Sản phẩm: so bằng `normalize_name_key` (không phân biệt
    hoa thường kể cả chữ có dấu, gộp khoảng trắng), trùng khóa thì đơn vị có trước (id nhỏ) thắng. Không dựa vào collation.
    Dùng chung khóa `unit_suggest.unit_key` (bỏ cả dấu rời U+0301) để màn Gợi ý đơn vị và lúc nhận hàng không lệch nhau."""
    from .unit_suggest import unit_key

    key = unit_key(name)
    if not key:
        return None
    return next((u for u in db.query(Unit).order_by(Unit.id) if unit_key(u.name) == key), None)


def _unit_screen_hint(db: Session, actor_id: int) -> str:
    """Lời nhắc thêm khi người bấm không có quyền ghi ở màn Mã chưa có đơn vị (`product.write`)."""
    from app.core.auth import user_has_permission
    from app.modules.user.model import User

    actor = db.get(User, actor_id) if actor_id else None
    return "" if actor is not None and user_has_permission(db, actor, "product", "write") else CONTAINER_UNIT_HINT


def ensure_stock_unit(db: Session, product, po_unit: str, actor_id: int, po_code: str, retry: str = "") -> Unit | None:
    """Mã chưa có id đơn vị tồn: điền đơn vị ĐMH khi tên đó có trong danh mục (ghi nhật ký). Trả đơn vị tồn.

    Không đè id đã có. Mã có chữ đơn vị mà chưa có id (chữ không khớp danh mục) thì id thắng: bộ đồng bộ Sản phẩm chép tên
    chuẩn đè lên chữ cũ. Đơn vị ĐMH là đơn vị chứa hàng (`CONTAINER_UNITS`) thì không điền, báo `SyncError` để người dùng chọn
    ở màn Mã chưa có đơn vị. Việc B (A1 chốt 25/12): chỉ điền khi `unit_suggest.receipt_auto_unit` cho đúng một đơn vị không cảnh
    báo (cùng luật chọn sẵn của màn đó), không thì `SyncError` nêu mã, lý do, chỗ bấm. Lần nhận ở ĐMH vẫn lưu; chỉ phần ghi sổ
    kho chờ, như ca Thùng. `retry`: đuôi câu báo theo đường ghi; trống là đường thủ kho (ghi lại lần nhận)."""
    from app.core.audit import record

    from .doc_service import resolve_stock_unit

    unit = resolve_stock_unit(db, product)
    if unit is not None or not po_unit:
        return unit
    unit = unit_by_name(db, po_unit)
    if unit is None:
        return None
    from app.modules.catalog.name_key import normalize_name_key

    if normalize_name_key(unit.name) in {normalize_name_key(n) for n in CONTAINER_UNITS}:
        raise SyncError(container_unit_message(product.code, unit.name, retry), hint=_unit_screen_hint(db, actor_id))
    from .unit_suggest import RETRY_RECORD, receipt_auto_unit

    unit, why = receipt_auto_unit(db, product, retry or RETRY_RECORD)     # Việc B: chỉ điền khi màn Mã chưa có đơn vị cũng chọn sẵn đúng một đơn vị
    if unit is None:
        raise SyncError(why, hint=_unit_screen_hint(db, actor_id))
    product.stock_unit_id = unit.id                                   # gán id; bộ đồng bộ Sản phẩm chép tên chuẩn vào chữ
    product.updated_by = actor_id
    db.flush()
    record(db, actor_id, "product", product.id, "update", f"Máy điền đơn vị từ ĐMH {po_code}: {unit.name}", commit=False)
    return unit


def stock_line_for(db: Session, product, po_unit: str, qty_po: Decimal, actor_id: int, po_code: str,
                   factor: Decimal | None = None, supplier_id: int | None = None) -> dict:
    """Dòng phiếu cho một số theo đơn vị ĐMH: trùng đơn vị tồn thì dùng thẳng, khác thì theo `factor` của chính lần giao, không có thì
    hệ số chung (Kg với Gram), rồi hệ số lần trước của mã CÙNG nhà cung cấp `supplier_id` (mục 8.5; A1 chốt 25/12)."""
    from .unit_suggest import RETRY_SYNC

    #  Đường đồng bộ theo số nhận trên ĐMH: số đã lưu trên đơn, người dùng bấm Thử ghi lại sổ kho chứ không ghi lại lần nhận.
    stock_unit = ensure_stock_unit(db, product, po_unit, actor_id, po_code, RETRY_SYNC)
    if stock_unit is None:
        raise SyncError(missing_unit_catalog_message(product.code, po_unit, RETRY_SYNC))
    if in_stock_unit(po_unit, stock_unit.name):
        return {"qty": qty_po}
    po_unit_row = unit_by_name(db, po_unit) if po_unit else None
    if po_unit_row is None:
        factor = None
    else:
        factor = factor or common_factor(po_unit_row, stock_unit) or previous_factor(db, product.id, po_unit_row.id, supplier_id)
    if factor is None:
        #  Nhóm A mục 1 (A1 chốt 25/12): số đã nằm trên đơn, ghi thêm lần nhận là cộng hai lần. Sửa số nhận không áp được vì phần
        #  chờ chưa có phiếu kho nào để sửa; đường đúng là nút Chọn quy cách trên dòng chờ (`PACK_ERROR_PREFIX` để màn nhận ra).
        raise SyncError(f"{PACK_ERROR_PREFIX}{po_unit or 'đơn vị ĐMH'} bằng bao nhiêu {stock_unit.name} của mã {product.code} với nhà "
                        "cung cấp này, nên chưa sang sổ kho: bấm Chọn quy cách trên dòng chờ ở màn Nhận hàng của đơn. Không ghi thêm "
                        "lần nhận, kẻo số nhận bị cộng hai lần")
    return {"entry_unit_id": po_unit_row.id, "entry_qty": qty_po, "entry_factor": factor}


def _brand_for(db: Session, product, warehouse_id: int) -> int | None:
    """Thương hiệu của dòng nhập: thương hiệu của mã, mã không có thì DEGO (`receipt_brand.resolve_receipt_brand`, một luật cho mọi
    lối nhập, bản rà vòng 3 C4)."""
    from .receipt_brand import resolve_receipt_brand

    return resolve_receipt_brand(db, product)


def _find_received_brand(db: Session, delivery_id: int, warehouse_id: int, product_id: int) -> tuple[bool, int | None]:
    """(có dòng nhập, thương hiệu) của lần nhập gần nhất (đã xác nhận, chưa hủy) của lần giao ở kho này. Bản rà giá vòng 4 N14:
    phiếu giảm số trừ đúng dòng tồn hàng đã vào, kể cả dòng nhập trước luật DEGO (thương hiệu trống). Plan 261216 rút gọn kho con
    mục 3.9: xét cả các ngăn đã gộp vào ngăn giữ (`merged_sub_ids`), vì phiếu nhập trước lần gộp còn trỏ ngăn thừa."""
    from .warehouse_tree import merged_sub_ids

    places = merged_sub_ids(db, warehouse_id) or {warehouse_id}
    row = (db.query(StockDocLine.brand_id).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
           .filter(StockDoc.doc_type == int(StockDocType.RECEIPT), StockDoc.status == int(StockDocStatus.POSTED),
                   StockDoc.reverses_doc_id.is_(None), StockDoc.warehouse_id.in_(places),
                   StockDocLine.source_line_id == delivery_id, StockDocLine.product_id == product_id)
           .order_by(StockDoc.id.desc(), StockDocLine.id.desc()).first())
    return (row is not None, row[0] if row is not None else None)


def _delivery_stock(db: Session, delivery_id: int, warehouse_id: int, po_unit: str) -> tuple[Decimal, Decimal] | None:
    """(số theo đơn vị ĐMH, số theo đơn vị tồn) mà các phiếu đã xác nhận, chưa hủy của lần giao đang để ở kho này. None: chưa có gì
    hoặc có dòng không đổi được đơn vị. Tỷ lệ của hai số là quy cách THẬT của lần giao, kể cả khi thủ kho đã sửa tay số vào kho."""
    from .warehouse_tree import merged_sub_ids

    places = merged_sub_ids(db, warehouse_id) or {warehouse_id}
    rows = (db.query(StockDocLine, StockDoc.doc_type)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER), StockDoc.warehouse_id.in_(places),
                    StockDocLine.source_line_id == delivery_id).all())
    units = _units_by_id(db, {u for ln, _ in rows for u in (ln.unit_id, ln.entry_unit_id)})
    in_po, in_stock = ZERO, ZERO
    for line, doc_type in rows:
        qty = line_qty_in_po_unit(line, None, po_unit, units)
        if qty is None:
            return None
        #  Phiếu xuất (trả nhà cung cấp) và dòng điều chỉnh giảm là hàng ra.
        sign = -1 if int(doc_type) == int(StockDocType.ISSUE) or _dec(line.qty) < 0 else 1
        in_po += sign * qty
        in_stock += sign * abs(_dec(line.qty))
    return (in_po, in_stock) if in_po > 0 and in_stock > 0 else None


def _cancelled_auto_factor(db: Session, delivery_id: int, warehouse_id: int) -> Decimal | None:
    """Quy cách của phiếu tự sinh vừa bị hủy: phần còn lại nhập lại phải đúng quy cách đó, không lấy quy cách gần nhất của mã."""
    from sqlalchemy.orm import aliased

    reversal = aliased(StockDoc)
    line = (db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .join(reversal, reversal.reverses_doc_id == StockDoc.id)
            .filter(StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO), StockDoc.doc_type == int(StockDocType.RECEIPT),
                    StockDoc.warehouse_id == warehouse_id, StockDocLine.source_line_id == delivery_id)
            .order_by(reversal.id.desc()).first())
    if line is None or not line.entry_unit_id or not _dec(line.entry_qty):
        return None
    return (abs(_dec(line.qty)) / abs(_dec(line.entry_qty))).quantize(FACTOR_STEP, rounding=ROUND_HALF_UP)


def _doc_date(db: Session, warehouse_id: int, wanted: date) -> tuple[date, str]:
    """Ngày phiếu tự sinh: ngày nhận; ngày ở tương lai hoặc tháng đã chốt sổ thì lấy hôm nay, ghi chú ngày thật."""
    from .rules import PERIOD_CLOSED

    today = vn_today()
    if wanted > today:
        return today, f"; ngày nhận thật {wanted:%d/%m/%Y}"
    closed = db.query(StockPeriod.id).filter(StockPeriod.warehouse_id == warehouse_id, StockPeriod.period == f"{wanted:%Y%m}",
                                             StockPeriod.status == PERIOD_CLOSED).first()
    if closed:
        return today, f"; ngày nhận thật {wanted:%d/%m/%Y} thuộc tháng đã chốt sổ"
    return wanted, ""


def _pending_groups(db: Session, po_id: int) -> list[tuple[int, str]]:
    rows = (db.query(PoReceiptDelta.delivery_id, PoReceiptDelta.warehouse_code)
            .filter(PoReceiptDelta.po_id == po_id, PoReceiptDelta.direction == _TO_STOCK, PoReceiptDelta.state == _PENDING)
            .order_by(PoReceiptDelta.id).all())
    seen, out = set(), []
    for delivery_id, code in rows:
        key = (delivery_id, (code or "").casefold())
        if key not in seen:
            seen.add(key)
            out.append((delivery_id, code or ""))
    return out


def _group_rows(db: Session, po_id: int, delivery_id: int, warehouse_code: str, *, lock: bool,
                only_ids: set[int] | None = None) -> list[PoReceiptDelta]:
    """Dòng chờ của một nhóm. `lock`: tìm id không khóa rồi khóa THEO KHÓA CHÍNH (khóa theo khoảng chỉ mục là khóa cả khoảng trống,
    chặn nơi khác thêm dòng chờ), đọc lại rồi lọc lại trạng thái. `only_ids`: chỉ các dòng đã khóa ở đầu vòng (dòng mới thêm giữa
    chừng để vòng sau)."""
    ids = [i for (i, code) in db.query(PoReceiptDelta.id, PoReceiptDelta.warehouse_code)
           .filter(PoReceiptDelta.po_id == po_id, PoReceiptDelta.direction == _TO_STOCK, PoReceiptDelta.state == _PENDING,
                   PoReceiptDelta.delivery_id == delivery_id).order_by(PoReceiptDelta.id).all()
           if (code or "").casefold() == warehouse_code.casefold() and (only_ids is None or i in only_ids)]
    if not ids:
        return []
    query = db.query(PoReceiptDelta).filter(PoReceiptDelta.id.in_(ids)).order_by(PoReceiptDelta.id)
    if lock:
        query = query.with_for_update().populate_existing()
    return [r for r in query.all() if int(r.state) == _PENDING]


def _reason_id(db: Session, code: str) -> int:
    reason_id = db.query(StockReason.id).filter(StockReason.code == code).scalar()
    if not reason_id:
        raise SyncError(f"Hệ thống thiếu loại nhập xuất {code}; báo quản trị hệ thống")
    return reason_id


def _gone_delivery(db: Session, row: PoReceiptDelta, warehouse: Warehouse):
    """Lần giao (hoặc cả dòng hàng) đã bị xóa: dựng lần giao, dòng hàng thay thế từ dòng chờ để phần chênh âm vẫn hủy được phiếu mã 3,
    hoặc điều chỉnh giảm. Mã hàng lấy ở dòng chờ, đơn vị lấy ở dòng phiếu mã 3 gần nhất của lần giao đó; không có thì không ghi được."""
    from types import SimpleNamespace

    line = (db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.warehouse_id == warehouse.id, StockDocLine.source_line_id == row.delivery_id)
            .order_by(StockDoc.id.desc()).first())
    unit = (_units_by_id(db, {line.entry_unit_id or line.unit_id}).get(line.entry_unit_id or line.unit_id)
            if line is not None else None)
    if unit is None:
        raise SyncError("Lần giao đã bị xóa và không còn phiếu tự sinh để lấy đơn vị; kho lập phiếu điều chỉnh tay rồi bấm Bỏ qua")
    delivery = SimpleNamespace(id=row.delivery_id, po_item_id=row.po_item_id, delivery_no=int(row.delivery_no or 0),
                               received_qty=0, is_gone=True)
    item = SimpleNamespace(id=row.po_item_id, product_code=row.product_code, unit=unit.name)
    return delivery, item


def _kho(label: str) -> str:
    """Tên kho đầu câu báo: tên đã bắt đầu bằng chữ Kho thì giữ, không thì thêm (tránh *Kho Kho tổng*)."""
    return label if label.casefold().startswith("kho") else f"Kho {label}"


def _load_group_context(db: Session, po_id: int, delivery_id: int, warehouse_code: str, rows: list[PoReceiptDelta], *,
                        allow_gone: bool = False, incoming: bool = False):
    """Đơn, lần giao, dòng hàng, kho, mã, công ty của một nhóm. `allow_gone`: lần giao / dòng hàng đã xóa vẫn dựng được (chỉ dùng
    cho phần chênh âm: hàng đã vào sổ thì phải trừ ra được). `incoming`: phần chênh dương, kho phải nhận được hàng mua theo
    cùng luật màn Nhận hàng (`warehouse_tree.purchase_receipt_block`, bản rà H: kho con Hủy từng lọt); phần chênh âm không
    kiểm để hàng đã lỡ vào vẫn trừ ra được. Mã kho của nhóm có thể là ngăn đã gộp (plan 261216 rút gọn kho con mục 3.2): đi qua
    `resolve_active_sub` để phần chênh vào ngăn giữ."""
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    delivery = db.query(PODelivery).filter(PODelivery.id == delivery_id).first()
    item = db.query(POItem).filter(POItem.id == delivery.po_item_id).first() if delivery else None
    from app.modules.catalog.warehouse_rules import warehouse_label as _label

    from .warehouse_tree import is_physical_site, is_total_warehouse, po_stock_bin

    found = db.query(Warehouse).filter(Warehouse.code == warehouse_code).first() if warehouse_code else None
    #  Kho vật lý ghi trên ĐMH dẫn về ngăn Dùng được (Q-I2, A1 chốt 25/12), cùng luật lúc bắt phần chênh: dòng chờ ghi theo mã
    #  kho vật lý vì lúc đó chưa có ngăn, thêm ngăn rồi bấm Thử ghi lại thì vào được.
    warehouse = po_stock_bin(db, found)
    #  "Kho đã tắt sổ" cũ gộp ba ca; tách để câu đúng ca và nói ai làm gì (nhóm B mục 7, A1 chốt 25/12).
    if warehouse is None:
        raise SyncError(f"Không tìm thấy kho {warehouse_code or '(trống)'} của lần giao: Thu mua sửa kho của lần giao trên đơn, "
                        f"hoặc {SKIP_TAIL}")
    if is_physical_site(warehouse):
        raise SyncError(f"{_kho(_label(db, warehouse))} là kho vật lý chưa có ngăn Dùng được đang dùng, máy không biết xếp hàng vào "
                        "ngăn nào: người quản lý kho thêm ngăn Dùng được ở màn Danh mục kho, rồi bấm Thử ghi lại sổ kho")
    if is_total_warehouse(warehouse):
        raise SyncError(f"{_kho(_label(db, warehouse))} là Kho tổng (chỉ cộng số, không giữ hàng): Thu mua đổi kho của lần giao trên "
                        "đơn sang một kho vật lý hoặc một ngăn, rồi bấm Thử ghi lại sổ kho")
    if warehouse.is_group:
        raise SyncError(f"Kho {_label(db, warehouse)} là kho nhóm, không ghi sổ thẳng vào được: Thu mua chọn một kho vật lý hoặc "
                        "một ngăn cho lần giao trên đơn, rồi bấm Thử ghi lại sổ kho")
    if not warehouse.uses_stock_ledger:
        raise SyncError(f"Kho {_label(db, warehouse)} đã tắt sổ kho: người quản lý kho bật lại sổ ở màn Kho rồi bấm Thử ghi lại sổ "
                        f"kho, hoặc {SKIP_TAIL}")
    if incoming:
        from app.modules.catalog.warehouse_rules import warehouse_label

        from .warehouse_tree import purchase_receipt_block, purchase_receipt_message

        block = purchase_receipt_block(warehouse, lambda wid: db.get(Warehouse, wid))
        if block:
            raise SyncError(purchase_receipt_message(block, warehouse_label(db, warehouse)))
    if po is None:
        raise SyncError(GONE_PO)
    if delivery is None or item is None:
        if not allow_gone:
            raise SyncError(GONE_DELIVERY)
        delivery, item = _gone_delivery(db, rows[0], warehouse)
    product = db.query(Product).filter(Product.code == item.product_code).first()
    if product is None:
        raise SyncError(f"Không tìm thấy mã {item.product_code} trong danh mục mã hàng")
    company_id = int(po.company_id or 0) or int(warehouse.company_id or 0)
    if not company_id:
        raise SyncError(NO_COMPANY)
    return po, delivery, item, warehouse, product, company_id


def _create_auto_doc(db: Session, po, delivery, item, warehouse, product, company_id: int, qty_po: Decimal, when: date,
                     actor_id: int, *, decrease: bool, factor: Decimal | None = None) -> StockDoc:
    """Phiếu mã 3 (mục 8.6): nhập mua số tăng, hoặc điều chỉnh giảm theo đối chiếu. Một dòng, một lần giao, chưa có giá.

    Số giảm trừ theo quy cách thật của chính lần giao (`_delivery_stock`); giảm hết thì trừ đúng số đã vào kho, không nhân lại."""
    from . import doc_service

    po_unit, all_stock = po_unit_of(item), None
    if decrease:
        inside = _delivery_stock(db, delivery.id, warehouse.id, po_unit)
        if inside is not None:
            factor = (inside[1] / inside[0]).quantize(FACTOR_STEP, rounding=ROUND_HALF_UP)
            all_stock = inside[1] if inside[0] == qty_po else None
    partner_id = po_supplier_id(db, po.supplier_code)
    line = stock_line_for(db, product, po_unit, qty_po, actor_id, po.code, factor, partner_id)
    if decrease:
        line = {k: (-v if k in ("qty", "entry_qty") else v) for k, v in line.items()}
    brand_id = _brand_for(db, product, warehouse.id)
    if decrease:
        found, received_brand = _find_received_brand(db, delivery.id, warehouse.id, product.id)
        if found:
            brand_id = received_brand
    line.update({"product_id": product.id, "brand_id": brand_id, "condition": 1, "source_line_id": delivery.id})
    doc_date, date_note = _doc_date(db, warehouse.id, when)
    have = _dec(delivery.received_qty)
    before = have + qty_po if decrease else have - qty_po
    data = {"doc_type": int(StockDocType.ADJUSTMENT if decrease else StockDocType.RECEIPT), "company_id": company_id,
            "warehouse_id": warehouse.id, "doc_date": doc_date,
            "reason_id": _reason_id(db, REASON_RECONCILE if decrease else REASON_PURCHASE),
            "partner_id": partner_id, "source_type": int(StockSourceType.PURCHASE_ORDER), "source_id": po.id,
            "source_code": (po.code or "")[:50], "is_auto": True, "po_sync_mode": int(PoSyncMode.FROM_PO),
            "note": (f"Tự sinh từ ĐMH {po.code} lần giao {delivery.delivery_no} "
                     + ("(lần giao đã bị xóa)" if getattr(delivery, "is_gone", False)
                        else f"(thu mua sửa {_fmt(before)} thành {_fmt(have)})") + date_note)[:500],
            "lines": [line]}
    doc = doc_service.create_doc(db, data, actor_id)
    if all_stock is not None and line.get("entry_unit_id"):
        #  Giảm hết: bù sai số làm tròn của hệ số vào dòng cuối (mã theo lô có thể đã tách nhiều dòng).
        made = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
        made[-1].qty = _dec(made[-1].qty) - all_stock - sum((_dec(ln.qty) for ln in made), ZERO)
        db.flush()
    return doc


def _mark_done(rows: list[PoReceiptDelta], actor_id: int, doc_id: int | None = None) -> None:
    for row in rows:
        row.state, row.error, row.updated_by = _DONE, "", actor_id
        if doc_id is not None:
            row.stock_doc_id = doc_id


def _latest_auto_receipt(db: Session, delivery_id: int, warehouse_id: int):
    """Phiếu nhập tự sinh gần nhất (chưa hủy) của lần giao ở ĐÚNG kho này, để hủy khi thu mua giảm số nhận.

    Cố ý KHÔNG xét các ngăn đã gộp (plan 261216 mục 3.9): hàng của phiếu nhập ở ngăn thừa đã dời sang ngăn giữ bằng phiếu gộp, nên
    hủy phiếu nhập đó bị chặn (*hàng của phiếu đã chuyển*). Không thấy phiếu ở ngăn giữ thì máy lập phiếu điều chỉnh giảm ở ngăn giữ,
    thương hiệu lấy theo lần nhập ở cả các ngăn đã gộp (`_find_received_brand`)."""
    return (db.query(StockDoc, StockDocLine).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
            .filter(StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO), StockDoc.doc_type == int(StockDocType.RECEIPT),
                    StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.warehouse_id == warehouse_id, StockDocLine.source_line_id == delivery_id)
            .order_by(StockDoc.id.desc()).first())


def _run_round(db: Session, po_id: int, delivery_id: int, warehouse_code: str, actor_id: int,
               factor: Decimal | None = None) -> bool:
    """Một vòng của một nhóm, một giao dịch. Trả False khi nhóm hết dòng chờ. `factor`: hệ số người dùng chọn ở nút *Chọn quy
    cách* cho phần tăng (thắng hệ số tự tìm)."""
    from . import posting_service

    db.commit()
    rows = _group_rows(db, po_id, delivery_id, warehouse_code, lock=True)
    if not rows:
        return False
    locked = {r.id for r in rows}
    attached = [r for r in rows if r.stock_doc_id]
    if attached:
        doc_id = attached[0].stock_doc_id
        doc = db.query(StockDoc).filter(StockDoc.id == doc_id).first()
        same = [r for r in rows if r.stock_doc_id == doc_id]
        if doc is None or int(doc.status) == int(StockDocStatus.CANCELLED):
            for r in same:
                r.stock_doc_id = None
            db.commit()
            return True
        if int(doc.status) == int(StockDocStatus.POSTED):
            _mark_done(same, actor_id)
            db.commit()
            return True
        try:
            #  retry=False: giao dịch này đang giữ khóa các dòng chờ của nhóm; kẹt khóa thì lùi cả vòng, tính lại ở vòng sau
            #  (không để hàm xác nhận lùi rồi tự làm lại khi đã mất khóa dòng chờ).
            result = posting_service.post_stock_doc(db, doc_id, actor_id, acknowledged=True, enforce_maker_checker=False,
                                                    may_backdate=True, retry=False)
        except posting_service.ConcurrentWrite:
            return True
        except HTTPException as exc:
            if exc.status_code in (400, 404, 409):
                db.rollback()
                return True          # bên khác vừa đổi phiếu: tính lại ở vòng sau
            raise
        if not result.posted:
            raise _sync_error(result.errors, "Phiếu chưa xác nhận được", po_id, doc_id)
        for r in db.query(PoReceiptDelta).filter(PoReceiptDelta.stock_doc_id == doc_id,
                                                  PoReceiptDelta.state == _PENDING).all():
            r.state, r.error, r.updated_by = _DONE, "", actor_id
        db.commit()
        _after_review_event(db, "start", doc_id, actor_id)
        return True
    total = sum((_dec(r.qty_delta) for r in rows), ZERO)
    if total == 0:
        _mark_done(rows, actor_id)
        db.commit()
        return True
    #  Lần giao đã xóa: dựng lần giao thay thế cho phần chênh âm, và cho phần dư dương còn lại sau khi hủy phiếu mã 3 (dòng
    #  *phần còn lại*: hàng đó vẫn nằm trong kho, phải nhập lại được).
    remainder_only = all(int(r.cause) == int(ReceiptDeltaCause.REMAINDER) for r in rows)
    gone_ok = total < 0 or remainder_only
    #  Dòng *phần còn lại* là hàng đã nằm trong kho từ trước (hủy phiếu cũ rồi nhập lại phần giữ): không kiểm kho nhận, kể
    #  cả khi kho đã đổi sang Hủy / ngưng dùng sau đó, không thì sổ trừ cả phiếu cũ mà không nhập lại (bản rà H).
    po, delivery, item, warehouse, product, company_id = _load_group_context(
        db, po_id, delivery_id, warehouse_code, rows, allow_gone=gone_ok, incoming=total > 0 and not remainder_only)
    when = max(r.receipt_date for r in rows)
    if total > 0:
        again = any(int(r.cause) == int(ReceiptDeltaCause.REMAINDER) for r in rows)
        doc = _create_auto_doc(db, po, delivery, item, warehouse, product, company_id, total, when, actor_id, decrease=False,
                               factor=factor or (_cancelled_auto_factor(db, delivery_id, warehouse.id) if again else None))
        rows = _group_rows(db, po_id, delivery_id, warehouse_code, lock=True, only_ids=locked)
        if any(r.stock_doc_id for r in rows):
            db.rollback()            # có người vừa gắn phiếu khác: tính lại
            return True
        for r in rows:
            r.stock_doc_id, r.updated_by = doc.id, actor_id
        db.commit()
        return True
    decrease = -total
    found = _latest_auto_receipt(db, delivery_id, warehouse.id)
    if found is not None:
        old_doc, old_line = found
        q = abs(_dec(old_line.entry_qty)) if old_line.entry_unit_id and old_line.entry_qty is not None else abs(_dec(old_line.qty))
        old_date = old_doc.doc_date
        try:
            result = posting_service.cancel_stock_doc(
                db, old_doc.id, actor_id, f"Thu mua giảm số nhận ĐMH {po.code} lần giao {delivery.delivery_no}", allow_auto=True,
                retry=False)
        except posting_service.ConcurrentWrite:
            return True          # đã lùi cả vòng: tính lại ở vòng sau
        except HTTPException as exc:
            if exc.status_code in (400, 404, 409):
                db.rollback()
                return True
            raise
        if not result.posted:
            raise _sync_error(result.errors, "Không hủy được phiếu tự sinh", po_id, old_doc.id)
        rows = _group_rows(db, po_id, delivery_id, warehouse_code, lock=True, only_ids=locked)
        _mark_done(rows, actor_id)
        cancelled_id = old_doc.id
        cancel_reason = f"Thu mua giảm số nhận ĐMH {po.code} lần giao {delivery.delivery_no}"
        rest = q - decrease
        if rest != 0:
            db.add(PoReceiptDelta(
                direction=_TO_STOCK, po_id=po_id, po_item_id=delivery.po_item_id or 0, delivery_id=delivery_id,
                delivery_no=int(delivery.delivery_no or 0), product_code=(item.product_code or "")[:50],
                warehouse_code=warehouse.code[:50], receipt_date=old_date if rest > 0 else when, qty_delta=rest,
                cause=int(ReceiptDeltaCause.REMAINDER), state=_PENDING, created_by=actor_id, updated_by=actor_id))
        db.commit()
        _after_review_event(db, "close", cancelled_id, actor_id, cancel_reason)
        return True
    doc = _create_auto_doc(db, po, delivery, item, warehouse, product, company_id, decrease, when, actor_id, decrease=True)
    rows = _group_rows(db, po_id, delivery_id, warehouse_code, lock=True, only_ids=locked)
    if any(r.stock_doc_id for r in rows):
        db.rollback()
        return True
    for r in rows:
        r.stock_doc_id, r.updated_by = doc.id, actor_id
    db.commit()
    return True


def _after_review_event(db: Session, kind: str, doc_id: int, actor_id: int, reason: str = "") -> None:
    """bao-CR-810 phase-02 mục 12 (bản rà duyệt C1, N1): phiếu máy xác nhận theo ĐMH mở phiên duyệt (luồng lọc bằng điều kiện
    `source_type`), phiếu máy hủy thì đóng phiên đang chạy. Gọi SAU commit; lỗi chỉ ghi log ở cầu nối."""
    from . import approval_bridge

    if kind == "start":
        approval_bridge.start_review(db, doc_id, actor_id)
    else:
        approval_bridge.close_review(db, doc_id, reason, actor_id)


def _write_group_error(db: Session, po_id: int, delivery_id: int, warehouse_code: str, message: str, actor_id: int) -> None:
    db.rollback()
    for r in _group_rows(db, po_id, delivery_id, warehouse_code, lock=True):
        r.error, r.updated_by = message[:500], actor_id
    db.commit()


def apply_po_deltas(db: Session, po_id: int, actor_id: int) -> list[str]:
    """Ghi các dòng chờ chiều ĐMH → kho của một đơn. Mỗi nhóm (lần giao, kho) tối đa 10 vòng, mỗi vòng một giao dịch. Trả lỗi."""
    errors = []
    db.commit()
    for delivery_id, warehouse_code in _pending_groups(db, po_id):
        errors += _run_group(db, po_id, delivery_id, warehouse_code, actor_id)
    return errors


def apply_group_with_factor(db: Session, po_id: int, delivery_id: int, warehouse_code: str, actor_id: int,
                            factor: Decimal) -> list[str]:
    """Nút *Chọn quy cách* trên dòng chờ thiếu quy cách (A1 chốt 25/12): chạy lại đúng một nhóm (lần giao, kho) với hệ số người
    dùng chọn cho phần tăng. Cùng vòng khóa như `apply_po_deltas`: bấm hai lần thì lần sau thấy phiếu đã gắn, không lập phiếu thứ
    hai. Số nhận trên ĐMH không đổi. Trả lỗi."""
    db.commit()
    return _run_group(db, po_id, delivery_id, warehouse_code, actor_id, factor=factor)


def _run_group(db: Session, po_id: int, delivery_id: int, warehouse_code: str, actor_id: int,
               factor: Decimal | None = None) -> list[str]:
    errors = []
    try:
        for _ in range(MAX_ROUNDS):
            if not _run_round(db, po_id, delivery_id, warehouse_code, actor_id, factor=factor):
                break
        else:
            db.commit()
            if _group_rows(db, po_id, delivery_id, warehouse_code, lock=False):
                raise SyncError(UNFINISHED)
    except SyncError as exc:
        errors.append(str(exc))
        _write_group_error(db, po_id, delivery_id, warehouse_code, str(exc), actor_id)
    except HTTPException as exc:
        errors.append(str(exc.detail))
        _write_group_error(db, po_id, delivery_id, warehouse_code, str(exc.detail), actor_id)
    except Exception:  # noqa: BLE001 — lỗi lạ chỉ ghi câu chung, chi tiết ở log
        logger.exception("Ghi phần chênh ĐMH %s lần giao %s kho %s lỗi", po_id, delivery_id, warehouse_code)
        errors.append(GENERIC_ERROR)
        _write_group_error(db, po_id, delivery_id, warehouse_code, GENERIC_ERROR, actor_id)
    return errors


def _is_purchase_doc(db: Session, row: PoReceiptDelta) -> bool:
    """Dòng chờ chiều kho → ĐMH sinh từ phiếu Nhập mua (không phải phiếu hủy): ghi được thì cập nhật cả ngày nhận. Phiếu hủy của
    phiếu trả nhà cung cấp cũng cộng số nhưng không phải lần nhận mới."""
    if _dec(row.qty_delta) <= 0 or not row.stock_doc_id:
        return False
    doc = db.query(StockDoc).filter(StockDoc.id == row.stock_doc_id).first()
    if doc is None or doc.reverses_doc_id:
        return False
    return db.query(StockReason.code).filter(StockReason.id == doc.reason_id).scalar() == REASON_PURCHASE


def retry_stock_rows(db: Session, po_id: int, actor_id: int) -> bool:
    """Dòng chờ chiều kho → ĐMH: mỗi dòng một giao dịch, kiểm lại ca gây chờ; hết lý do thì ghi số nhận. Trả True nếu có ghi.

    Dòng lệch đơn vị không tự chạy lại (xử lý tay rồi *Bỏ qua*).
    """
    from app.modules.purchase_order.delivery_service import recompute_effects
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    db.commit()
    ids = [i for (i,) in db.query(PoReceiptDelta.id).filter(PoReceiptDelta.po_id == po_id, PoReceiptDelta.direction == _TO_PO,
                                                             PoReceiptDelta.state == _PENDING).order_by(PoReceiptDelta.id).all()]
    changed = False
    for row_id in ids:
        try:
            db.commit()
            po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).with_for_update().populate_existing().first()
            row = (db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).with_for_update().populate_existing().first())
            if row is None or int(row.state) != _PENDING or (row.error or "").startswith(UNIT_ERROR_PREFIX):
                continue
            delivery = (db.query(PODelivery).filter(PODelivery.id == row.delivery_id).with_for_update().populate_existing()
                        .first())
            item = db.query(POItem).filter(POItem.id == delivery.po_item_id).first() if delivery else None
            qty = _dec(row.qty_delta)
            if po is None or po.is_deleted or delivery is None or item is None:
                row.error = GONE_DELIVERY
            elif (po.status or "") not in WRITABLE_PO_STATUSES:
                row.error = PO_NOT_APPROVED
            elif _dec(delivery.received_qty) + qty < 0:
                row.error = short_received_message(_dec(delivery.received_qty), -qty)
            else:
                warehouse = db.query(Warehouse).filter(Warehouse.code == row.warehouse_code).first()
                _apply_to_delivery(db, delivery, item, qty, row.receipt_date, warehouse, is_receipt=_is_purchase_doc(db, row))
                delivery.updated_by = actor_id
                db.flush()
                recompute_effects(db, po, actor_id)
                row.state, row.error = _DONE, ""
                changed = True
            row.updated_by = actor_id
            db.commit()
        except Exception:  # noqa: BLE001
            db.rollback()
            logger.exception("Ghi lại dòng chờ kho → ĐMH %s lỗi", row_id)
    return changed


def sync_po(db: Session, po_id: int, actor_id: int) -> list[str]:
    """Chạy dòng chờ chiều kho → ĐMH rồi chiều ĐMH → kho của một đơn. Tự commit từng bước; nuốt mọi lỗi (ghi log). Trả lỗi.

    CHỈ gọi ở hàm ngoài cùng, SAU commit cuối của nó (không gọi trong vòng nhập liệu, trong `_revert_po`). Cuối cùng cập nhật
    giá trị các phiếu nhập theo giá ĐMH hiện tại (`po_price_sync`, bao-CR-810 D19): *Lưu* đơn đổi giá dòng đã nhận đi qua đây.
    """
    try:
        db.commit()
        if retry_stock_rows(db, po_id, actor_id):
            from app.modules.purchase_order.edit_service import after_receipt_saved
            from app.modules.purchase_order.model import PurchaseOrder

            po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
            if po is not None:
                after_receipt_saved(db, po, actor_id)
        errors = apply_po_deltas(db, po_id, actor_id)
    except Exception:  # noqa: BLE001
        db.rollback()
        logger.exception("Đồng bộ số nhận ĐMH %s với sổ kho lỗi", po_id)
        errors = [GENERIC_ERROR]
    from .po_price_sync import sync_po_prices

    sync_po_prices(db, po_id, actor_id)     # tự nuốt lỗi
    return errors


def skip_delta(db: Session, row: PoReceiptDelta, actor_id: int, note: str) -> None:
    """Bỏ qua một dòng chờ (bắt buộc lý do). Dòng đang gắn phiếu nháp mã 3 thì xóa luôn phiếu nháp đó. KHÔNG tự commit."""
    from . import doc_service

    note = (note or "").strip()
    if not note:
        raise HTTPException(400, "Bỏ qua phải ghi lý do")
    if int(row.state) != _PENDING:
        raise HTTPException(400, "Dòng này không còn chờ ghi")
    if row.stock_doc_id:
        doc = db.query(StockDoc).filter(StockDoc.id == row.stock_doc_id).first()
        if (doc is not None and int(doc.status) == int(StockDocStatus.DRAFT)
                and int(doc.po_sync_mode or 0) == int(PoSyncMode.FROM_PO)):
            for other in db.query(PoReceiptDelta).filter(PoReceiptDelta.stock_doc_id == doc.id).all():
                other.stock_doc_id = None
            db.flush()
            doc_service.delete_doc(db, doc, allow_auto=True)
        if int(row.direction) == _TO_STOCK:
            row.stock_doc_id = None
    row.state, row.note, row.updated_by = _SKIPPED, note[:255], actor_id
    db.flush()


# ── Ba số đối chiếu (mục 8.8) ────────────────────────────────────────────────────────────────────────

def _add_pack(row: dict, line: StockDocLine, expected: Decimal | None, diff: Decimal | None) -> None:
    """Cộng số kiện, số kiện × quy cách, phần lệch của một dòng vào lần nhận; lần nhận nhiều lô cộng các dòng."""
    if row.get("entry_qty") is None or not pack_spec.has_pack(line):
        return
    row["entry_qty"] += float(abs(_dec(line.entry_qty)))
    if row["pack_expected_qty"] is not None and expected is not None:
        row["pack_expected_qty"] += float(expected)
        row["pack_diff_qty"] += float(diff)
    else:
        row["pack_expected_qty"] = row["pack_diff_qty"] = None


def summarize_deliveries(db: Session, deliveries: list, items: dict) -> dict[int, dict]:
    """Mỗi lần giao: số lần nhận, các lần nhận (phiếu kho trỏ tới, không giá), ba số đối chiếu, phần chờ, nhãn *Lệch*.

    `deliveries`: các `PODelivery`; `items`: id dòng -> `POItem`. Mọi số theo đơn vị ĐMH của dòng. Năm truy vấn cho cả đơn.
    """
    from app.modules.catalog.warehouse_rules import warehouse_labels

    from .doc_service import _user_names

    ids = [d.id for d in deliveries]
    if not ids:
        return {}
    pairs = (db.query(StockDocLine, StockDoc).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
             .filter(StockDocLine.source_line_id.in_(ids), StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER))
             .order_by(StockDoc.doc_date, StockDoc.id).all())
    reasons = dict(db.query(StockReason.id, StockReason.code).all()) if pairs else {}
    units = _units_by_id(db, {u for ln, _ in pairs for u in (ln.unit_id, ln.entry_unit_id)})
    warehouse_ids = {doc.warehouse_id for _, doc in pairs}
    warehouses = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_(warehouse_ids)).all()} if warehouse_ids else {}
    warehouse_names = warehouse_labels(db, warehouse_ids)
    people = _user_names(db, {doc.created_by for _, doc in pairs})
    lot_ids = {ln.lot_id for ln, _ in pairs if ln.lot_id}
    lots = {r.id: r for r in db.query(StockLot.id, StockLot.lot_no, StockLot.mfg_date, StockLot.exp_date)
            .filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
    deltas = db.query(PoReceiptDelta).filter(PoReceiptDelta.delivery_id.in_(ids)).order_by(PoReceiptDelta.id).all()
    from .serial_service import serials_by_line

    serials = serials_by_line(db, [ln.id for ln, _ in pairs])
    out = {}
    for d in deliveries:
        item = items.get(d.po_item_id)
        po_unit = po_unit_of(item)
        stock_qty, count, receipts = ZERO, 0, []
        stock_unit_qty, pack_diff, stock_unit_name = ZERO, ZERO, ""
        by_doc: dict[int, dict] = {}         # lô (08 mục 5): một phiếu nhiều dòng là MỘT lần nhận, số cộng các dòng
        for line, doc in pairs:
            if line.source_line_id != d.id or doc.reverses_doc_id:
                continue
            code = reasons.get(doc.reason_id, "")
            qty = line_qty_in_po_unit(line, None, po_unit, units)
            sign = -1 if code == REASON_SUPPLIER_RETURN or (int(doc.doc_type) == int(StockDocType.ADJUSTMENT)
                                                             and _dec(line.qty) < 0) else 1
            active = int(doc.status) == int(StockDocStatus.POSTED)
            if active and qty is not None:
                stock_qty += sign * qty
            unit_row = units.get(line.unit_id)
            stock_unit_name = stock_unit_name or (unit_row.name if unit_row else "")
            expected = pack_spec.expected_qty(line)
            line_diff = (abs(_dec(line.qty)) - expected) if expected is not None else None
            if active and code == REASON_PURCHASE:
                stock_unit_qty += abs(_dec(line.qty))
                pack_diff += line_diff or ZERO
            lot = lots.get(line.lot_id) if line.lot_id else None
            part = {"line_id": line.id, "lot_id": line.lot_id, "lot_no": lot.lot_no if lot else "",
                    "mfg_date": lot.mfg_date if lot else None, "exp_date": lot.exp_date if lot else None,
                    "qty": float(sign * qty) if qty is not None else None, "serial_nos": serials.get(line.id, []),
                    #  Số vào kho của lô theo đơn vị tồn, cùng dấu với `stock_qty` của lần nhận (biên bản rà lượt 2 N2-1).
                    "stock_qty": float(_dec(line.qty))}
            row = by_doc.get(doc.id)
            if row is not None:
                row["qty"] = None if row["qty"] is None or qty is None else row["qty"] + float(sign * qty)
                row["stock_qty"] += float(_dec(line.qty))
                row["lots"].append(part)
                _add_pack(row, line, expected, line_diff)
                continue
            if active and code == REASON_PURCHASE:
                count += 1
            warehouse = warehouses.get(doc.warehouse_id)
            row = {
                "doc_id": doc.id, "doc_no": doc.doc_no or doc.code, "doc_date": doc.doc_date, "doc_type": int(doc.doc_type),
                "reason_code": code, "status": int(doc.status), "po_sync_mode": int(doc.po_sync_mode or 0),
                "qty": float(sign * qty) if qty is not None else None, "stock_qty": float(_dec(line.qty)),
                "warehouse_id": doc.warehouse_id, "warehouse_code": warehouse.code if warehouse else "",
                "warehouse_name": warehouse_names.get(doc.warehouse_id, ""), "is_defect": bool(warehouse and warehouse.is_defect),
                "created_by_name": people.get(doc.created_by, "") if doc.created_by else "Hệ thống", "lots": [part],
                #  Quy cách của lần nhận (hợp đồng API quy đổi đợt 2 mục 7.2); lần nhận nhiều lô cộng các dòng.
                "stock_unit": unit_row.name if unit_row else "",
                "entry_unit_name": units[line.entry_unit_id].name if pack_spec.has_pack(line) and line.entry_unit_id in units else "",
                "entry_qty": None, "entry_factor": None, "pack_expected_qty": None, "pack_diff_qty": None, "pack_diff_text": ""}
            if pack_spec.has_pack(line):
                row.update({"entry_qty": 0.0, "entry_factor": float(_dec(line.entry_factor)) if _dec(line.entry_factor) > 0 else None,
                            "pack_expected_qty": 0.0 if expected is not None else None,
                            "pack_diff_qty": 0.0 if expected is not None else None})
                _add_pack(row, line, expected, line_diff)
            by_doc[doc.id] = row
            receipts.append(row)
        pending, before_ledger, skipped, rows = ZERO, ZERO, ZERO, []
        for r in deltas:
            if r.delivery_id != d.id:
                continue
            signed = _dec(r.qty_delta) if int(r.direction) == _TO_STOCK else -_dec(r.qty_delta)
            if int(r.state) == _PENDING:
                #  Dòng lệch đơn vị ghi số theo đơn vị tồn: không cộng lẫn vào *Chờ ghi* (đơn vị ĐMH), chỉ liệt kê.
                if not (int(r.direction) == _TO_PO and (r.error or "").startswith(UNIT_ERROR_PREFIX)):
                    pending += signed
                rows.append({"id": r.id, "direction": int(r.direction), "cause": int(r.cause), "qty_delta": float(r.qty_delta),
                             "warehouse_code": r.warehouse_code, "receipt_date": r.receipt_date, "error": r.error or "",
                             "stock_doc_id": r.stock_doc_id,
                             "needs_pack": int(r.direction) == _TO_STOCK and (r.error or "").startswith(PACK_ERROR_PREFIX)})
            elif int(r.state) == _SKIPPED:
                if int(r.cause) == int(ReceiptDeltaCause.BEFORE_LEDGER):
                    before_ledger += signed
                else:
                    skipped += signed
        for row in receipts:
            if row["pack_diff_qty"] is not None:
                row["pack_diff_text"] = pack_spec.diff_text(_dec(row["pack_diff_qty"]), row["stock_unit"], _dec(row["entry_qty"]),
                                                            row["entry_unit_name"], _dec(row["entry_factor"]))
        received = _dec(d.received_qty)
        diff_word = "thiếu" if pack_diff < 0 else "thừa"
        out[d.id] = {"stock_unit": stock_unit_name, "stock_unit_qty": float(stock_unit_qty), "pack_diff_qty": float(pack_diff),
                     #  Màn đơn mua: *Đã nhận 10 Thùng* kèm dòng nhỏ này để Thu mua thấy phần thiếu (plan quy đổi mục 10).
                     "pack_diff_text": (f"Kho thực nhập {pack_spec.fmt_qty(stock_unit_qty)} {stock_unit_name}, {diff_word} "
                                        f"{pack_spec.fmt_qty(abs(pack_diff))}" if abs(pack_diff) > pack_spec.TOLERANCE else ""),
                     "receipt_count": count, "receipts": receipts, "po_received_qty": float(received),
                     "stock_qty": float(stock_qty), "pending_qty": float(pending), "before_ledger_qty": float(before_ledger),
                     "skipped_qty": float(skipped), "pending": rows,
                     "is_mismatch": abs(received - (stock_qty + pending + before_ledger + skipped)) > Decimal("0.0005")}
    return out
