"""Lô và hạn dùng (bao-CR-810) — thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 4, 4.1.

Hai việc:
- `ensure_lots`: tìm hoặc tạo lô bằng một giao dịch NGẮN RIÊNG (tự commit). Hai người cùng tạo một lô thì bên sau gặp trùng khóa,
  lùi giao dịch đó rồi đọc lại; không savepoint (luật đầu `posting_service.py`).
- Máy chọn lô khi xuất (LUẬT TẠM, chủ dự án chọn A ngày 21/12/2026, chờ phòng Sản xuất trả lời câu 9.1 vòng 3). MỌI luật chọn lô
  nằm ở tệp này: `lot_pick_order` giữ thứ tự, `fill_lots_by_expiry` giữ phạm vi và cách chia, `refresh_auto_lots` chia lại
  lúc xác nhận. Phòng trả lời khác thì chỉ sửa ở đây; không nơi nào khác tự xếp lô.
"""
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import case, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.stock_codes import LotSource, StockDocStatus, StockDocType, StockOwner

from .model import StockBalance, StockDoc, StockDocLine, StockLot

LOT_NO_MAX = 50
SPLIT_NOTE = "đã đổi sang đơn vị tồn khi tách lô"
ZERO = Decimal("0")


# ── Tìm hoặc tạo lô ─────────────────────────────────────────────────────────────────────────────────

def normalize_lot_no(value) -> str:
    """Cắt khoảng trắng hai đầu. So trùng không phân biệt hoa thường làm ở câu truy vấn."""
    return (value or "").strip()


def _find_lot(db: Session, product_id: int, supplier_id: int | None, lot_no: str) -> StockLot | None:
    return (db.query(StockLot)
            .filter(StockLot.product_id == product_id, func.coalesce(StockLot.supplier_id, 0) == int(supplier_id or 0),
                    func.lower(StockLot.lot_no) == lot_no.lower())
            .order_by(StockLot.id).first())


def expiry_from(mfg_date: date | None, shelf_life_days: int | None) -> date | None:
    """Hạn dùng = ngày sản xuất + số ngày hạn dùng của mã. Thiếu một trong hai thì không đoán (08 mục 3.1)."""
    if mfg_date is None or not shelf_life_days:
        return None
    return mfg_date + timedelta(days=int(shelf_life_days))


def _clean_items(items: list[dict]) -> list[dict]:
    out = []
    for item in items:
        lot_no = normalize_lot_no(item.get("lot_no"))
        if not lot_no:
            raise HTTPException(400, "Số lô không được để trống")
        if len(lot_no) > LOT_NO_MAX:
            raise HTTPException(400, f"Số lô dài quá {LOT_NO_MAX} ký tự")
        out.append({**item, "lot_no": lot_no})
    return out


def ensure_lots(db: Session, product, supplier_id: int | None, items: list[dict], actor_id: int = 0) -> list[StockLot]:
    """Tìm hoặc tạo từng lô của một mã, trả theo đúng thứ tự `items` (`lot_no`, `mfg_date`, `exp_date`). TỰ COMMIT.

    Lô đã có thì chỉ điền ô ngày đang trống, không ghi đè. Gọi ở đầu một giao dịch của nơi gọi (mọi thứ chưa commit trước đó cũng
    được commit theo). Trùng khóa hai lần liên tiếp thì 409.
    """
    clean = _clean_items(items)
    for attempt in range(2):
        try:
            found: list[StockLot] = []
            for item in clean:
                lot = _find_lot(db, product.id, supplier_id, item["lot_no"])
                mfg, exp = item.get("mfg_date"), item.get("exp_date")
                exp = exp or expiry_from(mfg, getattr(product, "shelf_life_days", None))
                if lot is None:
                    lot = StockLot(product_id=product.id, product_code=product.code or "", lot_no=item["lot_no"],
                                   supplier_id=supplier_id, mfg_date=mfg, exp_date=exp, created_by=actor_id,
                                   updated_by=actor_id)
                    db.add(lot)
                    db.flush()
                else:
                    if lot.mfg_date is None and mfg is not None:
                        lot.mfg_date = mfg
                    if lot.exp_date is None and exp is not None:
                        lot.exp_date = exp
                found.append(lot)
            ids = [lot.id for lot in found]
            db.commit()
            return [db.get(StockLot, lot_id) for lot_id in ids]
        except IntegrityError:
            db.rollback()
            if attempt == 1:
                raise HTTPException(409, "Lô vừa được người khác tạo, bấm Ghi lại") from None
    raise AssertionError("không tới được đây")


# ── Giá dòng đếm lô lạ ──────────────────────────────────────────────────────────────────────────────

COST_STEP = Decimal("0.0001")


def new_lot_unit_cost(db: Session, company_id: int, warehouse_id: int, product_id: int) -> Decimal | None:
    """Đơn giá điền sẵn cho dòng đếm lô lạ (08 mục 3.4): giá bình quân của mã ở các dòng tồn hàng công ty đang còn hàng, cùng
    công ty, cùng ngăn. Không có dòng nào thì `None` (hàm xác nhận dùng luật cũ)."""
    qty, value = (db.query(func.sum(StockBalance.qty), func.sum(StockBalance.value))
                  .filter(StockBalance.company_id == company_id, StockBalance.warehouse_id == warehouse_id,
                          StockBalance.product_id == product_id, StockBalance.owner_type == int(StockOwner.OWN),
                          StockBalance.qty > 0).one())
    if not qty:
        return None
    return (Decimal(str(value or 0)) / Decimal(str(qty))).quantize(COST_STEP, rounding=ROUND_HALF_UP)


# ── Máy chọn lô khi xuất (luật tạm) ──────────────────────────────────────────────────────────────────

def lot_pick_order(rows: list[StockBalance], lots: dict[int, StockLot], on_date: date) -> list[StockBalance]:
    """Thứ tự máy lấy (08 mục 4.1): lô còn hạn (hạn >= ngày phiếu) hạn gần trước; lô không hạn, lô cũ trước; dòng tồn không
    lô; lô đã hết hạn, hạn gần trước. Cùng hạng thì `lot_id` nhỏ trước."""
    far = date.max

    def key(row: StockBalance):
        lot = lots.get(row.lot_id) if row.lot_id else None
        if lot is None:
            return (2, far, 0)
        if lot.exp_date is None:
            return (1, far, lot.id)
        if lot.exp_date >= on_date:
            return (0, lot.exp_date, lot.id)
        return (3, lot.exp_date, lot.id)

    return sorted(rows, key=key)


def pick_order_sql(on_date: date) -> list:
    """Cùng thứ tự `lot_pick_order` viết bằng SQL, cho hộp gợi ý lô (`/balances?order=expiry`, 08 mục 3.3). Câu truy vấn phải
    nối ngoài `StockLot` theo `StockBalance.lot_id`. Đổi thứ tự thì đổi cả hai hàm."""
    rank = case((StockBalance.lot_id.is_(None), 2), (StockLot.exp_date.is_(None), 1), (StockLot.exp_date >= on_date, 0),
                else_=3)
    return [rank, StockLot.exp_date, StockBalance.lot_id, StockBalance.id]


def _is_outbound(doc: StockDoc, line: StockDocLine) -> bool:
    doc_type = int(doc.doc_type)
    if doc_type in (int(StockDocType.ISSUE), int(StockDocType.TRANSFER)):
        return True
    return doc_type == int(StockDocType.ADJUSTMENT) and line.book_qty is None and Decimal(line.qty or 0) < 0


def _is_candidate(doc: StockDoc, line: StockDocLine) -> bool:
    if line.lot_id is not None or int(line.lot_source or 0) != int(LotSource.NONE):
        return False
    if line.book_qty is not None or line.ref_line_id is not None or not Decimal(line.qty or 0):
        return False
    if int(doc.doc_type) == int(StockDocType.TRANSFER) and line.to_lot_id is not None:
        return False        # *Đổi lô, gộp lô*: cố ý lấy tồn không lô gán vào lô khác
    return _is_outbound(doc, line)


def _key(doc: StockDoc, line: StockDocLine) -> tuple:
    return (line.product_id, line.brand_id, int(line.condition or 1), int(line.owner_type or 1), int(line.owner_id or 0))


def _balances(db: Session, doc: StockDoc, key: tuple) -> list[StockBalance]:
    product_id, brand_id, condition, owner_type, owner_id = key
    brand = StockBalance.brand_id.is_(None) if brand_id is None else StockBalance.brand_id == brand_id
    return (db.query(StockBalance)
            .filter(StockBalance.company_id == doc.company_id, StockBalance.warehouse_id == doc.warehouse_id,
                    StockBalance.product_id == product_id, brand, StockBalance.condition == condition,
                    StockBalance.owner_type == owner_type, StockBalance.owner_id == owner_id, StockBalance.qty > 0)
            .all())


_COPY_SKIP = {"id", "created_at", "updated_at"}


def _clone(line: StockDocLine) -> StockDocLine:
    values = {c.name: getattr(line, c.name) for c in StockDocLine.__table__.columns if c.name not in _COPY_SKIP}
    return StockDocLine(**values)


def _share(total: Decimal | None, part: Decimal, whole: Decimal, places: str) -> Decimal | None:
    if total is None or not whole:
        return None if total is None else ZERO
    return (Decimal(total) * part / whole).quantize(Decimal(places), rounding=ROUND_HALF_UP)


def _split(db: Session, line: StockDocLine, parts: list[tuple[int | None, Decimal]], sign: int,
           is_transfer: bool) -> list[StockDocLine]:
    """Ghi lô và số cho dòng gốc theo phần đầu; mỗi phần sau là một dòng mới chép dòng gốc. Trả các dòng mới."""
    whole = abs(Decimal(line.qty))
    requested, sale = line.qty_requested, line.sale_amount
    multi = len(parts) > 1
    out: list[StockDocLine] = []
    req_left = None if requested is None else Decimal(requested)
    sale_left = None if sale is None else Decimal(sale)
    for index, (lot_id, take) in enumerate(parts):
        target = line if index == 0 else _clone(line)
        last = index == len(parts) - 1
        target.lot_id, target.lot_source = lot_id, int(LotSource.AUTO)
        if is_transfer:
            target.to_lot_id = lot_id          # chuyển kho không đổi lô: lô nhận theo lô đi
        target.qty = take * sign
        if multi:
            if target.entry_unit_id is not None:
                target.note = (f"{target.note}; {SPLIT_NOTE}" if target.note else SPLIT_NOTE)[:255]
            target.entry_unit_id, target.entry_qty, target.entry_factor = None, None, Decimal("1")
            if requested is not None:
                share = req_left if last else _share(requested, take, whole, "0.001")
                target.qty_requested, req_left = share, req_left - share
            if sale is not None:
                share = sale_left if last else _share(sale, take, whole, "1")
                target.sale_amount, sale_left = share, sale_left - share
        if index > 0:
            db.add(target)
            out.append(target)
    return out


def fill_lots_by_expiry(db: Session, doc: StockDoc) -> None:
    """Dòng giảm tồn chưa ai chọn lô thì máy lấy lô hạn gần nhất, cần nhiều lô thì tách dòng (08 mục 4.1). Không commit.

    Gọi CUỐI `create_doc` / `update_doc`, khi kho của phiếu đã là ngăn đi và tình trạng hàng đã đúng.
    """
    if int(doc.status) != int(StockDocStatus.DRAFT) or doc.is_auto or not doc.company_id:
        return
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    _take_ref_lots(db, lines)
    #  P1 hợp đồng seri: dòng có seri thì máy không chọn lô theo hạn (lô theo sổ seri, làm ở bước xác nhận).
    from .serial_service import line_ids_with_serials

    with_serials = line_ids_with_serials(db, [ln.id for ln in lines])
    candidates = [ln for ln in lines if ln.id not in with_serials and _is_candidate(doc, ln)]
    if not candidates:
        return
    on_date = doc.doc_date
    #  Hàng dòng khác của phiếu đã giữ (người chọn, hoặc máy chọn ở lần lưu trước) trừ trước.
    used: dict[tuple, Decimal] = {}
    for ln in lines:
        if ln in candidates or not _is_outbound(doc, ln) or ln.book_qty is not None:
            continue
        slot = _key(doc, ln) + (ln.lot_id,)
        used[slot] = used.get(slot, ZERO) + abs(Decimal(ln.qty or 0))
    added: dict[int, list[StockDocLine]] = {}
    cache: dict[tuple, tuple[list[StockBalance], dict[int, StockLot]]] = {}
    for line in candidates:
        key = _key(doc, line)
        if key not in cache:
            rows = _balances(db, doc, key)
            lot_ids = {r.lot_id for r in rows if r.lot_id}
            lots = {lot.id: lot for lot in db.query(StockLot).filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
            cache[key] = (lot_pick_order(rows, lots, on_date), lots)
        ordered, _ = cache[key]
        if not any(r.lot_id for r in ordered):
            continue                       # ngăn không có lô nào của mã: dòng giữ không lô như trước
        sign = -1 if Decimal(line.qty) < 0 else 1
        need = abs(Decimal(line.qty))
        parts: list[tuple[int | None, Decimal]] = []
        for row in ordered:
            if need <= 0:
                break
            slot = key + (row.lot_id,)
            free = Decimal(row.qty) - used.get(slot, ZERO)
            if free <= 0:
                continue
            take = min(free, need)
            parts.append((row.lot_id, take))
            used[slot] = used.get(slot, ZERO) + take
            need -= take
        if need > 0:
            if parts:
                lot_id, take = parts[-1]
                parts[-1] = (lot_id, take + need)
            else:
                parts.append((ordered[0].lot_id, need))     # mọi lô đã bị dòng khác giữ hết: luật 7 báo thiếu
            slot = key + (parts[-1][0],)
            used[slot] = used.get(slot, ZERO) + need
        added[line.id] = _split(db, line, parts, sign, int(doc.doc_type) == int(StockDocType.TRANSFER))
    _renumber(db, lines, added)


def _take_ref_lots(db: Session, lines: list[StockDocLine]) -> None:
    """Dòng trỏ dòng phiếu gốc (trả nhà cung cấp) mà chưa có lô: lấy lô của dòng gốc, coi như người chọn."""
    refs = {ln.ref_line_id for ln in lines if ln.ref_line_id and ln.lot_id is None and not int(ln.lot_source or 0)}
    if not refs:
        return
    lots = dict(db.query(StockDocLine.id, StockDocLine.lot_id).filter(StockDocLine.id.in_(refs)).all())
    for ln in lines:
        if ln.ref_line_id in lots and ln.lot_id is None and not int(ln.lot_source or 0):
            ln.lot_id, ln.lot_source = lots[ln.ref_line_id], int(LotSource.USER)


def _renumber(db: Session, lines: list[StockDocLine], added: dict[int, list[StockDocLine]]) -> None:
    number = 0
    for ln in lines:
        number += 1
        ln.line_no = number
        for extra in added.get(ln.id, []):
            number += 1
            extra.line_no = number
    db.flush()


def reset_auto_lots(db: Session, doc: StockDoc) -> None:
    """Kho của phiếu đổi: mọi dòng máy chọn về *chưa chọn* (gộp lại theo từng mã) để lần lưu này chọn lại."""
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id, StockDocLine.lot_source == int(LotSource.AUTO))
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    groups: dict[tuple, list[StockDocLine]] = {}
    for ln in lines:
        groups.setdefault(_key(doc, ln) + (ln.reservation_id,), []).append(ln)
    for group in groups.values():
        _merge(db, group)


def _merge(db: Session, group: list[StockDocLine]) -> None:
    head = group[0]
    if len(group) > 1 and any(ln.entry_unit_id is not None for ln in group):
        #  Rà mã lô R1 (21/12): dòng gộp mang tổng số theo đơn vị tồn; giữ `entry_qty` của dòng đầu thì `qty` lệch `entry_qty ×
        #  entry_factor`, lần lưu sau giao diện gửi lại `entry_qty` cũ là mất phần của các dòng đã gộp. Đổi hẳn sang đơn vị tồn như
        #  lúc tách (08 mục 4.1, dòng *Đơn vị giao dịch*).
        if SPLIT_NOTE not in (head.note or ""):
            head.note = (f"{head.note}; {SPLIT_NOTE}" if head.note else SPLIT_NOTE)[:255]
        head.entry_unit_id, head.entry_qty, head.entry_factor = None, None, Decimal("1")
    for other in group[1:]:
        head.qty = Decimal(head.qty) + Decimal(other.qty)
        if head.qty_requested is not None or other.qty_requested is not None:
            head.qty_requested = Decimal(head.qty_requested or 0) + Decimal(other.qty_requested or 0)
        if head.sale_amount is not None or other.sale_amount is not None:
            head.sale_amount = Decimal(head.sale_amount or 0) + Decimal(other.sale_amount or 0)
        db.delete(other)
    #  Dòng máy chọn có lô nhận theo lô đi (chỉ phiếu chuyển): trả cả hai về trống.
    head.lot_id, head.to_lot_id, head.lot_source = None, None, int(LotSource.NONE)
    db.flush()


def doc_lines_outbound(db: Session, doc: StockDoc) -> list[StockDocLine]:
    """Mọi dòng giảm tồn (không phải dòng đếm) của phiếu."""
    return [ln for ln in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
            if ln.book_qty is None and _is_outbound(doc, ln)]


def refresh_auto_lots(db: Session, doc_id: int) -> bool:
    """Lúc xác nhận (08 mục 4.1): nhóm dòng máy chọn nào có lô không còn đủ hàng thì gộp lại và chia lại theo tồn mới nhất.

    Gọi ở giao dịch ĐỌC của đường xác nhận, trước khi mở giao dịch xác nhận (hàm xác nhận phải bắt đầu giao dịch mới để thấy
    dữ liệu mới nhất). Không commit. Trả True khi có đổi.
    """
    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).first()
    if doc is None or int(doc.status) != int(StockDocStatus.DRAFT):
        return False
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id, StockDocLine.lot_source == int(LotSource.AUTO))
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    if not lines:
        return False
    groups: dict[tuple, list[StockDocLine]] = {}
    for ln in lines:
        groups.setdefault(_key(doc, ln) + (ln.reservation_id,), []).append(ln)
    #  Rà mã lô R2 (21/12): số một lô phải đủ cho MỌI dòng giảm tồn của phiếu lấy lô đó (dòng người chọn, dòng máy chọn của nhóm
    #  giữ chỗ khác), không chỉ dòng máy chọn của nhóm đang xét; thiếu mà không chia lại thì luật 7 chặn dù lô khác còn hàng.
    taken: dict[tuple, Decimal] = {}
    for ln in doc_lines_outbound(db, doc):
        slot = _key(doc, ln) + (ln.lot_id,)
        taken[slot] = taken.get(slot, ZERO) + abs(Decimal(ln.qty or 0))
    changed = False
    for key, group in groups.items():
        rows = {r.lot_id: Decimal(r.qty) for r in _balances(db, doc, key[:5])}
        lots = {ln.lot_id for ln in group}
        if all(rows.get(lot_id, ZERO) >= taken.get(key[:5] + (lot_id,), ZERO) for lot_id in lots):
            continue
        _merge(db, group)
        changed = True
    if changed:
        fill_lots_by_expiry(db, doc)
    return changed
