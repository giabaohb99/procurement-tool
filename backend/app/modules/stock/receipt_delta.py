"""Bắt phần chênh số nhận của ĐMH để ghi sang sổ kho (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 8.2).

`snapshot(db, po)` chụp số nhận mọi lần giao NGAY SAU khi mở giao dịch mới và khóa đơn; `capture(db, po, before, ...)` chạy TRƯỚC
commit của nơi lưu và thêm một dòng `tab_po_receipt_delta` chiều ĐMH → kho (trạng thái *chờ*) cho mỗi lần giao có số đổi. Việc ghi
vào sổ chạy sau commit ở `po_receipt_sync.sync_po`.

`capture` KHÔNG BAO GIỜ ném lỗi: ngày hỏng thì lấy ngày lưu, thiếu thông tin thì vẫn ghi dòng để bước sau báo lỗi. Chỉ số lượng
sinh phần chênh; đổi kho, mã, ngày của lần giao đã vào sổ không tự chuyển hàng. Số giảm cùng lúc đổi kho thì phần
giảm ghi vào kho CŨ (nơi hàng đã vào sổ), số tăng ghi vào kho mới.

Nơi gọi: `update_po`, `po_import.run` (từng đơn), `_revert_po`. Không gọi ở chiều kho → ĐMH (`po_receipt_sync.apply_doc_to_po`,
chống vòng lặp), `create_po` (đơn nháp), sửa giá, đường ghi của kho chưa bật sổ.
"""
import logging
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.stock_codes import ReceiptDeltaDirection, ReceiptDeltaState
from app.core.vn_time import vn_today

from .po_receipt_sync import WRITABLE_PO_STATUSES as PO_RECEIPT_LIVE_STATUSES

logger = logging.getLogger("app.stock.receipt_delta")
ZERO = Decimal("0")


@dataclass(frozen=True)
class DeliveryState:
    """Số nhận và thông tin nhận diện của một lần giao lúc chụp."""

    delivery_id: int
    po_item_id: int
    delivery_no: int
    product_code: str
    warehouse_code: str          # kho hiệu lực: kho của lần giao, trống thì kho của dòng
    received_date: str
    received_qty: Decimal


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _read(db: Session, po_id: int, *, lock: bool) -> dict[int, DeliveryState]:
    from app.modules.purchase_order.model import PODelivery, POItem

    query = db.query(PODelivery).filter(PODelivery.po_id == po_id)
    if lock:
        query = query.with_for_update().populate_existing()
    deliveries = query.all()
    item_ids = {d.po_item_id for d in deliveries}
    items = {i.id: i for i in db.query(POItem).filter(POItem.id.in_(item_ids)).all()} if item_ids else {}
    out = {}
    for d in deliveries:
        item = items.get(d.po_item_id)
        warehouse = (d.warehouse_code or "").strip() or ((item.warehouse_code or "").strip() if item else "")
        out[d.id] = DeliveryState(d.id, d.po_item_id, int(d.delivery_no or 0), (item.product_code if item else "") or "",
                                  warehouse, (d.received_date or "").strip(), _dec(d.received_qty))
    return out


def snapshot(db: Session, po) -> dict[int, DeliveryState]:
    """Chụp số nhận mọi lần giao của đơn, đọc CÓ KHÓA lần giao (đơn đã được nơi gọi khóa trước)."""
    return _read(db, po.id, lock=True)


def _parse_date(text: str) -> date:
    try:
        return date.fromisoformat((text or "").strip()[:10])
    except ValueError:
        return vn_today()


def _stock_targets(db: Session, codes: set[str]) -> dict[str, str]:
    """Mã kho ghi trên ĐMH (viết thường) -> mã kho ghi vào dòng chờ; mã vắng mặt là không bắt phần chênh.

    Ngăn đã bật sổ: chính nó. Kho vật lý (màn ĐMH cố ý cho chọn, Q-I2 A1 chốt 25/12): ngăn Dùng được đang dùng của nó
    (`warehouse_tree.po_stock_bin`); chưa có ngăn đó hoặc ngăn chưa bật sổ mà kho vật lý có ngăn khác bật sổ thì VẪN ghi dòng chờ
    theo mã kho vật lý để bước đồng bộ báo cách gỡ, không im lặng. Kho tổng (lọt qua chép lịch sử mua, YCMH, Excel, MCP): ghi
    dòng chờ để báo. Kho chưa bật sổ, kho nhóm kiểu cũ: không bắt (số nhận không vào sổ kho sản xuất)."""
    from app.modules.catalog.model import Warehouse

    from .warehouse_tree import is_physical_site, is_total_warehouse, po_stock_bin, site_has_ledger

    codes = {c for c in codes if c}
    if not codes:
        return {}
    out: dict[str, str] = {}
    for warehouse in db.query(Warehouse).filter(Warehouse.code.in_(codes)).all():
        key = (warehouse.code or "").casefold()
        target = po_stock_bin(db, warehouse)
        if target is not None and target.uses_stock_ledger and not target.is_group:
            out[key] = target.code
        elif is_total_warehouse(warehouse) or (is_physical_site(warehouse) and warehouse.is_active
                                               and site_has_ledger(db, warehouse.id)):
            out[key] = warehouse.code      # vẫn ghi dòng chờ: bước đồng bộ báo cách gỡ
    return out


def _ids_with_auto_docs(db: Session, delivery_ids: set[int]) -> set[int]:
    """Lần giao đã có lịch sử phiếu tự sinh từ ĐMH (mã 3): mọi phiếu gốc (không tính phiếu hủy), nháp, đã xác nhận hay đã hủy."""
    from app.core.stock_codes import PoSyncMode

    from .model import StockDoc, StockDocLine

    if not delivery_ids:
        return set()
    rows = (db.query(StockDocLine.source_line_id).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDocLine.source_line_id.in_(delivery_ids), StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO),
                    StockDoc.reverses_doc_id.is_(None)).distinct().all())
    return {i for (i,) in rows}


def find_non_stock_codes(db: Session, codes: set[str]) -> set[str]:
    """Mã (viết thường) không vào sổ kho: loại *phí, dịch vụ* hoặc đã tắt *Có quản tồn kho* (luật 4, bản rà tích hợp N2)."""
    from sqlalchemy import or_

    from app.core.product_codes import ItemRole
    from app.modules.product.model import Product

    codes = {c for c in codes if c}
    if not codes:
        return set()
    rows = db.query(Product.code).filter(Product.code.in_(codes), or_(Product.item_role == int(ItemRole.FEE_SERVICE),
                                                                      Product.is_stock_item.is_(False))).all()
    return {(code or "").casefold() for (code,) in rows}


def capture(db: Session, po, before: dict[int, DeliveryState], actor_id: int, cause: int, *,
            removed: bool = False) -> int:
    """Thêm dòng phần chênh chiều ĐMH → kho cho mỗi lần giao có số nhận đổi so với `before`. Trả số dòng đã thêm.

    `removed=True`: coi như mọi lần giao của đơn đã mất (đơn sắp bị xóa mềm khi hoàn tác lô). Chạy TRƯỚC commit, cùng giao dịch
    với việc lưu. Không bao giờ ném lỗi.
    """
    try:
        return _capture(db, po, before, actor_id, cause, removed)
    except Exception:  # noqa: BLE001 — bắt phần chênh không được làm hỏng việc lưu đơn
        logger.exception("Không bắt được phần chênh số nhận của ĐMH %s", getattr(po, "code", "?"))
        return 0


def _capture(db: Session, po, before: dict[int, DeliveryState], actor_id: int, cause: int, removed: bool) -> int:
    from .model import PoReceiptDelta

    if getattr(po, "is_deleted", False):
        return 0
    #  Đơn chưa duyệt (vd. vừa *Hủy duyệt* về nháp) không bắt phần chênh, TRỪ lần giao đã có lịch sử phiếu tự sinh (kể cả đã
    #  hủy): bắt cả hai chiều, để giảm 10 -> 4 rồi tăng lại 4 -> 10 thì sổ kho cũng về 10; bỏ lần giao, bỏ dòng hàng trừ ra được.
    only_stocked = (po.status or "") not in PO_RECEIPT_LIVE_STATUSES
    db.flush()
    after = {} if removed else _read(db, po.id, lock=False)
    stocked = _ids_with_auto_docs(db, set(before)) if only_stocked else set()
    targets = _stock_targets(db, {s.warehouse_code for s in (*before.values(), *after.values())})
    non_stock = find_non_stock_codes(db, {s.product_code for s in (*before.values(), *after.values())})
    #  Mã không vào sổ kho thì không bắt phần chênh, trừ phần GIẢM của lần giao đã có phiếu tự sinh (mã đổi cờ sau khi đã nhập):
    #  phần đó vẫn phải trừ được khỏi sổ. Phần tăng thì luôn bỏ, vì phiếu nhập của nó sẽ bị luật 4 chặn.
    non_stock_with_docs = (_ids_with_auto_docs(db, {d for d, s in (*before.items(), *after.items())
                                                    if s.product_code.casefold() in non_stock}) if non_stock else set())
    today = vn_today()
    added = 0
    for delivery_id in sorted(set(before) | set(after)):
        old, new = before.get(delivery_id), after.get(delivery_id)
        delta = (new.received_qty if new else ZERO) - (old.received_qty if old else ZERO)
        if delta == 0 or (only_stocked and delivery_id not in stocked):
            continue
        state = new or old
        #  Phần GIẢM ghi vào kho cũ (hàng đang nằm ở đó); phần tăng ghi vào kho mới. Đổi kho mà không đổi số thì không sinh gì.
        warehouse_code = targets.get((old.warehouse_code if (delta < 0 and old is not None) else state.warehouse_code).casefold())
        if warehouse_code is None:
            continue           # kho chưa bật sổ hoặc kho nhóm kiểu cũ: số nhận không vào sổ kho sản xuất
        if state.product_code.casefold() in non_stock and (delta > 0 or delivery_id not in non_stock_with_docs):
            continue           # phí, dịch vụ, hàng không quản tồn: không vào sổ kho
        receipt_date = _parse_date(state.received_date) if state.received_date else today
        db.add(PoReceiptDelta(
            direction=int(ReceiptDeltaDirection.PO_TO_STOCK), po_id=po.id, po_item_id=state.po_item_id,
            delivery_id=delivery_id, delivery_no=state.delivery_no, product_code=state.product_code[:50],
            warehouse_code=warehouse_code[:50], receipt_date=receipt_date, qty_delta=delta, cause=int(cause),
            state=int(ReceiptDeltaState.PENDING), created_by=actor_id, updated_by=actor_id))
        added += 1
    if added:
        db.flush()
    return added
