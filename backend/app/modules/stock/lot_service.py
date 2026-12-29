"""Lô và hạn dùng (bao-CR-810) — thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 4, 4.1.

Hai việc:
- `ensure_lots`: tìm hoặc tạo lô bằng một giao dịch NGẮN RIÊNG (tự commit). Hai người cùng tạo một lô thì bên sau gặp trùng khóa,
  lùi giao dịch đó rồi đọc lại; không savepoint (luật đầu `posting_service.py`).
- Máy chọn lô khi xuất (LUẬT TẠM, chủ dự án chọn A ngày 21/12/2026, chờ phòng Sản xuất trả lời câu 9.1 vòng 3). MỌI luật chọn lô
  nằm ở tệp này: `lot_pick_order` giữ thứ tự, `fill_lots_by_expiry` giữ phạm vi và cách chia, `refresh_auto_lots` chia lại
  lúc xác nhận. Phòng trả lời khác thì chỉ sửa ở đây; không nơi nào khác tự xếp lô.
"""
from contextlib import contextmanager
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import case, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.stock_codes import LotSource, StockDocStatus, StockDocType, StockOwner

from . import serial_service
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


# ── Gõ thẳng số lô trên dòng phiếu (màn Lô hàng đợt 1, plan 261229 mục 4, 6) ───────────────────────────

TYPED_LOT_KEYS = ("lot_no", "lot_mfg_date", "lot_exp_date", "lot_create_new")


def typed_lot_key(value) -> str:
    """Số lô để so CÙNG LÔ (plan 0.2 mục 9 điểm 1): bỏ khoảng trắng hai đầu, gộp khoảng trắng giữa; so không phân biệt hoa
    thường ở câu truy vấn."""
    return " ".join((value or "").split())


class LotAmbiguous(HTTPException):
    """409 `lot_ambiguous`: số lô gõ không quyết được (trùng nhiều nơi làm ra, hoặc chỉ có lô của nơi làm ra khác với nhà cung
    cấp trên phiếu). `response()` trả phong bì lỗi kèm `details {line_no, lot_no, candidates[], can_create_new}`; người dùng
    chọn xong thì màn gửi lại `lot_id`, hoặc `lot_create_new: true` để tạo lô mới cho nơi làm ra của phiếu."""

    def __init__(self, line_no: int, lot_no: str, candidates: list[dict], can_create_new: bool):
        #  L-5 (bấm dev, A1 29/12): phiếu không có nhà cung cấp (và phiếu xuất, chuyển) không nói *nơi làm ra khác*.
        text = ("số lô {} đã có ở nơi làm ra khác, chọn đúng lô" if can_create_new
                else "có nhiều lô cùng số {}, chọn một lô").format(lot_no)
        super().__init__(409, f"Dòng {line_no}: {text}")
        self.line_no, self.lot_no, self.candidates, self.can_create_new = line_no, lot_no, candidates, can_create_new

    def response(self):
        from app.core.response import error

        return error(str(self.detail), code="lot_ambiguous", status_code=409,
                     details={"line_no": self.line_no, "lot_no": self.lot_no, "candidates": self.candidates,
                              "can_create_new": self.can_create_new})


def _candidate(lot: StockLot, suppliers: dict) -> dict:
    return {"id": lot.id, "lot_no": lot.lot_no, "exp_date": lot.exp_date, "mfg_date": lot.mfg_date,
            "supplier": {"id": lot.supplier_id, "name": suppliers.get(lot.supplier_id, "")} if lot.supplier_id else None}


def _supplier_names(db: Session, lots: list[StockLot]) -> dict:
    from app.modules.supplier.model import Supplier

    ids = {lot.supplier_id for lot in lots if lot.supplier_id}
    return dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(ids or {0})).all())


def _may_create(doc_type: int, line: dict) -> bool:
    """Chỉ phiếu NHẬP và dòng TĂNG của điều chỉnh (kể cả dòng đếm: lô lạ) được tạo lô; xuất, chuyển chỉ chọn lô có hàng."""
    if doc_type == int(StockDocType.RECEIPT):
        return True
    if doc_type == int(StockDocType.ADJUSTMENT):
        return line.get("counted_qty") is not None or Decimal(str(line.get("qty") or 0)) > 0
    return False


def resolve_typed_lots(db: Session, lines: list[dict], *, doc_type: int, warehouse_id: int | None,
                       partner_id: int | None, actor_id: int) -> list[int]:
    """Dòng gửi `lot_no` mà `lot_id` trống: sửa tại chỗ thành `lot_id` (plan 261229 mục 4, 6; mục 9 điểm 1, 3).

    Phiếu nhập, dòng tăng của điều chỉnh:
    - phiếu có nhà cung cấp X: có lô đúng (mã, số lô, X) thì gắn; chỉ có lô của nơi khác hoặc chưa ghi nơi làm ra thì
      `LotAmbiguous` (chọn lô đó, hoặc tạo lô mới cho X); chưa có lô nào thì tạo cho X;
    - phiếu không có nhà cung cấp: đúng một lô (của bất kỳ nơi nào, kể cả chưa ghi nơi) thì gắn, từ hai lô thì
      `LotAmbiguous`, chưa có thì tạo;
    - `lot_create_new: true` (người dùng đã chọn ở hộp hỏi): tạo / dùng lô của chính X.
    Phiếu xuất, chuyển chỉ nhận lô đang có hàng ở kho của phiếu: một lô thì gắn, không có thì 400 nêu dòng, nhiều thì hỏi.
    Lô mới tạo qua `ensure_lots` (TỰ COMMIT, hai người cùng tạo chỉ ra một lô): gọi TRƯỚC mọi lần ghi của phiếu (đầu
    `create_doc` / `update_doc`). Dòng không gõ số lô giữ nguyên, máy chọn lô khi xuất (`fill_lots_by_expiry`) không đổi.
    Trả id các lô VỪA TẠO ở lượt này, để `drop_created_on_error` gỡ khi lưu phiếu hỏng."""
    from app.modules.product.model import Product

    from .warehouse_tree import load_tree

    typed = []
    for index, line in enumerate(lines, start=1):
        raw = {key: line.pop(key, None) for key in TYPED_LOT_KEYS}
        lot_no = typed_lot_key(raw["lot_no"])
        if line.get("lot_id") or not lot_no:
            continue
        if len(lot_no) > LOT_NO_MAX:
            raise HTTPException(400, f"Dòng {index}: số lô dài quá {LOT_NO_MAX} ký tự")
        typed.append((index, line, lot_no, raw["lot_mfg_date"], raw["lot_exp_date"], bool(raw["lot_create_new"])))
    if not typed:
        return []
    stocked_ids: set[int] | None = None
    to_create: list[tuple] = []
    for index, line, lot_no, mfg, exp, create_new in typed:
        found = (db.query(StockLot).filter(StockLot.product_id == line["product_id"],
                                           func.lower(StockLot.lot_no) == lot_no.lower())
                 .order_by(StockLot.id).all())
        if not _may_create(doc_type, line):
            if stocked_ids is None:
                tree = load_tree(db)
                wids = (tree.sub_ids(warehouse_id) or [warehouse_id]) if warehouse_id else []
                stocked_ids = {lot_id for (lot_id,) in db.query(StockBalance.lot_id).filter(
                    StockBalance.warehouse_id.in_(wids or [0]), StockBalance.qty > 0,
                    StockBalance.lot_id.isnot(None)).distinct()}
            found = [lot for lot in found if lot.id in stocked_ids]
            if not found:
                raise HTTPException(400, f"Dòng {index}: kho này không có lô {lot_no}")
            if len(found) > 1:
                raise LotAmbiguous(index, lot_no, [_candidate(lot, _supplier_names(db, found)) for lot in found], False)
            line["lot_id"] = found[0].id
            continue
        if partner_id:
            own = [lot for lot in found if int(lot.supplier_id or 0) == int(partner_id)]
            if own:
                line["lot_id"] = own[0].id
            elif create_new or not found:
                to_create.append((line, lot_no, mfg, exp))
            else:
                raise LotAmbiguous(index, lot_no, [_candidate(lot, _supplier_names(db, found)) for lot in found], True)
        #  Phiếu không có nhà cung cấp (chốt 3, Agent 4 rà 29/12): lô chưa ghi nơi làm ra KHÔNG được coi là lô của phiếu.
        elif not found:
            to_create.append((line, lot_no, mfg, exp))
        elif len(found) == 1:
            line["lot_id"] = found[0].id
        else:
            raise LotAmbiguous(index, lot_no, [_candidate(lot, _supplier_names(db, found)) for lot in found], False)
    created: list[int] = []
    for line, lot_no, mfg, exp in to_create:
        product = db.get(Product, line["product_id"])
        if product is None:
            raise HTTPException(400, "Không thấy mã hàng của dòng")
        existed = _find_lot(db, product.id, partner_id or None, lot_no) is not None
        lot = ensure_lots(db, product, partner_id or None, [{"lot_no": lot_no, "mfg_date": mfg, "exp_date": exp}],
                          actor_id)[0]
        line["lot_id"] = lot.id
        if not existed:
            created.append(lot.id)
    return created


@contextmanager
def drop_created_on_error(db: Session, created: list[int]):
    """Lưu phiếu hỏng sau khi `resolve_typed_lots` đã tạo lô (đã commit): bỏ phần dở của phiếu rồi gỡ các lô vừa tạo ở lượt
    này mà chưa ai dùng, để lỗi ở dòng khác không để lại lô rác (Agent 4 rà 29/12, mục 3)."""
    try:
        yield
    except Exception:
        if created:     # không tạo lô thì để nguyên như cũ, nơi gọi tự lo giao dịch
            db.rollback()
            if drop_orphan_lots(db, created):
                db.commit()
        raise


def _alnum_key(value: str) -> str:
    return "".join(ch for ch in (value or "").lower() if ch.isalnum())


def match_lots(db: Session, product_id: int, lot_no: str, visible) -> dict:
    """`GET /api/stock/lots/match` (plan 0.2 mục 6, 9 điểm 1): `exact` là các lô CÙNG SỐ (bỏ khoảng trắng hai đầu, gộp khoảng
    trắng giữa, không phân biệt hoa thường) của mã, mọi nơi làm ra; `similar` là lô GẦN GIỐNG (bỏ hết ký tự không phải chữ, số
    thì giống nhau) mà không cùng số, để màn nhắc *Có phải lô … không?*. `visible`: điều kiện lô người xem được thấy (cùng luật
    gợi ý lô). Mỗi danh sách tối đa 20."""
    key = typed_lot_key(lot_no)
    if not key:
        return {"exact": [], "similar": []}
    base = db.query(StockLot).filter(StockLot.product_id == product_id, visible)
    exact = base.filter(func.lower(StockLot.lot_no) == key.lower()).order_by(StockLot.id).limit(20).all()
    target = _alnum_key(key)
    similar = []
    if target:
        exact_ids = {lot.id for lot in exact}
        for lot in base.order_by(StockLot.id):
            if lot.id not in exact_ids and _alnum_key(lot.lot_no) == target:
                similar.append(lot)
                if len(similar) >= 20:
                    break
    names = _supplier_names(db, exact + similar)
    return {"exact": [_candidate(lot, names) for lot in exact], "similar": [_candidate(lot, names) for lot in similar]}


def drop_orphan_lots(db: Session, lot_ids) -> int:
    """Xóa các lô không còn ai dùng (plan 0.2 mục 9 điểm 8): không dòng sổ, không dòng tồn, không dòng phiếu (`lot_id`,
    `to_lot_id`), không số seri, chưa ai chăm (tệp đính kèm, sửa tay, CAS, ghi chú Lab, ghi chú, cờ không dùng được). Gọi sau khi xóa phiếu nháp hoặc đổi dòng sang lô khác, để số lô gõ sai không thành lô rác.
    Lô còn chỗ dùng thì để yên, không báo lỗi. Không commit."""
    from .model import StockLedger, StockSerial

    ids = {int(i) for i in lot_ids if i}
    if not ids:
        return 0
    db.flush()
    used = set()
    for column in (StockLedger.lot_id, StockBalance.lot_id, StockDocLine.lot_id, StockDocLine.to_lot_id,
                   StockSerial.lot_id):
        used |= {lot_id for (lot_id,) in db.query(column).filter(column.in_(ids)).distinct()}
    from app.modules.attachment.model import FileLink
    from app.modules.audit.model import AuditLog

    left = ids - used
    #  Lô người dùng đã chăm thì giữ (A1 chốt 29/12): có tệp đính kèm, hoặc đã sửa tay ở hộp Chi tiết lô (nhật ký `stock_lot`
    #  update), hoặc đã ghi CAS, ghi chú Lab, ghi chú, hoặc đã đánh dấu không dùng được.
    touched = {i for (i,) in db.query(FileLink.entity_id).filter(FileLink.entity == "stock_lot", FileLink.entity_id.in_(left or {0}))}
    touched |= {i for (i,) in db.query(AuditLog.entity_id).filter(AuditLog.entity == "stock_lot", AuditLog.action == "update",
                                                                   AuditLog.entity_id.in_(left or {0}))}
    count = 0
    for lot in db.query(StockLot).filter(StockLot.id.in_((left - touched) or {0})).all():
        if (lot.cas_no or "").strip() or (lot.lab_note or "").strip() or (lot.note or "").strip() or lot.is_usable is False:
            continue
        db.delete(lot)
        count += 1
    db.flush()
    return count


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


class _LotStock:
    """Số còn từng lô ở ngăn đi của phiếu, trừ dần theo phần các dòng đã giữ. Dùng chung cho cách chia theo hạn và theo seri."""

    def __init__(self, db: Session, doc: StockDoc, lines: list[StockDocLine], skip: list[StockDocLine]):
        self.db, self.doc = db, doc
        self._used: dict[tuple, Decimal] = {}
        self._rows: dict[tuple, list[StockBalance]] = {}
        skipped = {ln.id for ln in skip}
        #  Hàng dòng khác của phiếu đã giữ (người chọn, hoặc máy chọn ở lần lưu trước) trừ trước.
        for ln in lines:
            if ln.id not in skipped and _is_outbound(doc, ln) and ln.book_qty is None:
                self.hold(_key(doc, ln), ln.lot_id, abs(Decimal(ln.qty or 0)))

    def hold(self, key: tuple, lot_id: int | None, qty: Decimal) -> None:
        slot = key + (lot_id,)
        self._used[slot] = self._used.get(slot, ZERO) + qty

    def ordered(self, key: tuple) -> list[StockBalance]:
        """Dòng tồn còn hàng theo thứ tự máy lấy (`lot_pick_order`)."""
        if key not in self._rows:
            rows = _balances(self.db, self.doc, key)
            lot_ids = {r.lot_id for r in rows if r.lot_id}
            lots = {lot.id: lot for lot in self.db.query(StockLot).filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
            self._rows[key] = lot_pick_order(rows, lots, self.doc.doc_date)
        return self._rows[key]

    def free(self, key: tuple, lot_id: int | None) -> Decimal:
        """Số còn của lô sau khi trừ phần đã giữ; giữ quá thì ra số âm."""
        have = sum((Decimal(r.qty) for r in self.ordered(key) if r.lot_id == lot_id), ZERO)
        return have - self._used.get(key + (lot_id,), ZERO)

    def take(self, key: tuple, need: Decimal) -> tuple[list[tuple[int | None, Decimal]], Decimal]:
        """Lấy `need` lần lượt theo thứ tự hạn và giữ luôn phần đã lấy. Trả (các phần, số còn thiếu)."""
        parts: list[tuple[int | None, Decimal]] = []
        for row in self.ordered(key):
            if need <= 0:
                break
            free = self.free(key, row.lot_id)
            if free <= 0:
                continue
            part = min(free, need)
            parts.append((row.lot_id, part))
            self.hold(key, row.lot_id, part)
            need -= part
        return parts, need


def fill_lots_by_expiry(db: Session, doc: StockDoc) -> None:
    """Dòng giảm tồn chưa ai chọn lô thì máy lấy lô hạn gần nhất, cần nhiều lô thì tách dòng (08 mục 4.1). Không commit.

    Gọi CUỐI `create_doc` / `update_doc`, khi kho của phiếu đã là ngăn đi và tình trạng hàng đã đúng.
    """
    if int(doc.status) != int(StockDocStatus.DRAFT) or doc.is_auto or not doc.company_id:
        return
    lines = _doc_lines(db, doc.id)
    _take_ref_lots(db, lines)
    #  P1 hợp đồng seri: dòng có seri lấy lô theo sổ seri. Làm trước để số đã giữ trừ khỏi lô.
    if fill_lots_by_serial(db, doc, lines):
        lines = _doc_lines(db, doc.id)
    with_serials = serial_service.line_ids_with_serials(db, [ln.id for ln in lines])
    candidates = [ln for ln in lines if ln.id not in with_serials and _is_candidate(doc, ln)]
    if not candidates:
        return
    stock = _LotStock(db, doc, lines, candidates)
    added: dict[int, list[StockDocLine]] = {}
    for line in candidates:
        key = _key(doc, line)
        ordered = stock.ordered(key)
        if not any(r.lot_id for r in ordered):
            continue                       # ngăn không có lô nào của mã: dòng giữ không lô như trước
        parts, short = stock.take(key, abs(Decimal(line.qty)))
        if short > 0:
            #  Thiếu hàng: dồn vào lô cuối (mọi lô đã bị dòng khác giữ hết thì lô đầu), luật 7 báo thiếu.
            lot_id, take = parts.pop() if parts else (ordered[0].lot_id, ZERO)
            parts.append((lot_id, take + short))
            stock.hold(key, lot_id, short)
        added[line.id] = _split(db, line, parts, -1 if Decimal(line.qty) < 0 else 1, int(doc.doc_type) == int(StockDocType.TRANSFER))
    _renumber(db, lines, added)


def _doc_lines(db: Session, doc_id: int) -> list[StockDocLine]:
    return (db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())


def fill_lots_by_serial(db: Session, doc: StockDoc, lines: list[StockDocLine]) -> bool:
    """P1 (hợp đồng seri mục 8.3, 8.8): dòng giảm tồn có seri lấy lô theo sổ seri. Trả True khi có đổi. Không commit.

    - Chỉ tính seri đang trong kho ở đúng pháp nhân, kho vật lý của phiếu. Mỗi lô lấy đúng SỐ SERI thuộc lô đó (seri không lô thì lấy
      phần không lô); phần còn lại của dòng máy chia theo hạn như dòng không seri, nên ghi thêm seri không làm phiếu đủ tồn bị chặn (V1).
      Hai phần rơi vào cùng một lô thì gộp một dòng.
    - Seri khác (chưa có trong sổ, ở nơi khác) đi theo lô có nhiều seri nhất, không chiếm số lượng. Không seri nào biết lô thì cả
      dòng chia theo hạn, seri nằm ở phần đầu (A1 chốt 22/12: seri là tùy chọn, seri lạ không được làm luật 7 chặn khi kho còn hàng).
    - Lô ghi ở sổ seri đã hết hàng ở ngăn này (đã xuất bằng phiếu không ghi seri, hoặc dòng khác giữ hết) thì seri đó coi như chưa rõ lô:
      phần của nó chia theo hạn, luật 42 nhắc khác lô (Y2, A1 chốt 22/12). Cả ngăn thiếu hàng thì luật 7 vẫn chặn.
    - Seri thuộc nhiều lô mà nhiều hơn số lượng thì máy không đoán được cách chia: để không lô, ghi chú lúc lưu.
    - Dòng máy đã chọn lô mà lô đó còn đủ hàng thì giữ, trừ khi seri thuộc lô khác đang còn hàng. Lô của seri đã hết thì không xét, kẻo
      lô mới nhập hạn gần hơn làm phiếu đã in đổi lô (Y4). Người đã chọn lô (kể cả *Không lô*) thì không đụng.
    """
    is_transfer = int(doc.doc_type) == int(StockDocType.TRANSFER)
    auto, none = int(LotSource.AUTO), int(LotSource.NONE)
    targets = [ln for ln in lines if _is_outbound(doc, ln) and ln.book_qty is None and ln.ref_line_id is None and Decimal(ln.qty or 0)
               and (int(ln.lot_source or 0) == auto or _is_candidate(doc, ln))]
    serials = serial_service.serials_by_line(db, [ln.id for ln in targets])
    targets = [ln for ln in targets if serials.get(ln.id)]
    if not targets:
        return False
    groups_of = {ln.id: _serial_lots(db, doc, ln, serials[ln.id]) for ln in targets}
    everything = _LotStock(db, doc, lines, [])
    todo = []
    for ln in targets:
        key = _key(doc, ln)
        in_stock = {lot_id for lot_id in groups_of[ln.id] if everything.free(key, lot_id) > 0}
        if int(ln.lot_source or 0) != auto or not in_stock <= {ln.lot_id} or everything.free(key, ln.lot_id) < 0:
            todo.append(ln)
    if not todo:
        return False
    stock = _LotStock(db, doc, lines, todo)
    in_ledger, unclear, fixed_of = dict(groups_of), set(), {}
    for ln in todo:
        key, need = _key(doc, ln), abs(Decimal(ln.qty))
        #  Bỏ lô hết hàng TRƯỚC khi xét nhiều lô: dòng đã chia lúc lưu mà tính cả lô đó thì lúc xác nhận thành không rõ lô.
        groups_of[ln.id] = groups = {lot_id: part for lot_id, part in groups_of[ln.id].items() if stock.free(key, lot_id) > 0}
        if len(groups) > 1 and sum(map(len, groups.values())) > need:
            unclear.add(ln.id)
        fixed_of[ln.id] = {} if ln.id in unclear else _fixed_parts(stock, key, groups, need)
    changed = False
    added: dict[int, list[StockDocLine]] = {}
    for line in todo:
        mine, groups, fixed = serials[line.id], groups_of[line.id], fixed_of[line.id]
        key, need = _key(doc, line), abs(Decimal(line.qty))
        if line.id in unclear:
            serial_service.add_save_warning(doc, f"Dòng {line.line_no}: số seri thuộc nhiều lô và nhiều hơn số lượng, "
                                                 "chọn lô cho dòng này")
            main, parts = None, {None: need}
            stock.hold(key, None, need)
        else:
            taken, short = stock.take(key, need - sum(fixed.values(), ZERO))
            parts = dict(fixed)
            for lot_id, qty in taken:
                parts[lot_id] = parts.get(lot_id, ZERO) + qty
            #  Dòng chính nhận cả seri chưa rõ lô và phần thiếu hàng (luật 7 báo): lô có nhiều seri nhất, không có thì lô lấy đầu tiên;
            #  ngăn không còn gì thì lô theo sổ seri.
            if fixed:
                main = max(fixed, key=lambda lot_id: len(groups[lot_id]))
            elif parts:
                main = next(iter(parts))
            else:
                known, ordered = in_ledger[line.id], stock.ordered(key)
                main = ordered[0].lot_id if ordered else max(known, key=lambda lot_id: len(known[lot_id]), default=None)
            parts[main] = parts.get(main, ZERO) + short
            stock.hold(key, main, short)
        before = (line.lot_id, abs(Decimal(line.qty)))
        new = _split(db, line, list(parts.items()), -1 if Decimal(line.qty) < 0 else 1, is_transfer)
        if new:
            db.flush()
            elsewhere = {serial for lot_id in fixed if lot_id != main for serial in groups[lot_id]}
            for target, lot_id in zip([line, *new], parts):
                own = [s for s in mine if s not in elsewhere] if lot_id == main else groups.get(lot_id, []) if lot_id in fixed else []
                serial_service.save_line_serials(db, target, own, line.updated_by or 0)
            added[line.id] = new
        elif line.lot_id is None:
            line.lot_source = none
        changed = changed or bool(new) or before != (line.lot_id, need)
    if added:
        _renumber(db, lines, added)
    db.flush()
    return changed


def _serial_lots(db: Session, doc: StockDoc, line: StockDocLine, mine: list[str]) -> dict[int | None, list[str]]:
    """Lô theo sổ seri -> các seri của dòng thuộc lô đó; seri không rõ lô thì vắng mặt."""
    known = serial_service.lots_in_ledger(db, doc, line.product_id, mine)
    groups: dict[int | None, list[str]] = {}
    for serial in mine:
        key = serial_service.serial_key(serial)
        if key in known:
            groups.setdefault(known[key], []).append(serial)
    return groups


def _fixed_parts(stock: _LotStock, key: tuple, groups: dict[int | None, list[str]], need: Decimal) -> dict[int | None, Decimal]:
    """Phần mỗi lô lấy theo seri, giữ luôn ở `stock`; rỗng là không seri nào rõ lô. `groups` chỉ gồm lô còn hàng ở ngăn này; không lấy
    quá số còn của lô, phần thiếu chia theo hạn."""
    fixed = {lot_id: min(Decimal(len(part)), need, stock.free(key, lot_id)) for lot_id, part in groups.items()}
    for lot_id, qty in fixed.items():
        stock.hold(key, lot_id, qty)
    return fixed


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
    #  Dòng có seri không gộp (gộp là xóa dòng, mất seri): bỏ lô từng dòng, `fill_lots_by_serial` lấy lại ở kho mới.
    with_serials = serial_service.line_ids_with_serials(db, [ln.id for ln in lines])
    groups: dict[tuple, list[StockDocLine]] = {}
    for ln in lines:
        if ln.id in with_serials:
            _merge(db, [ln])
        else:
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
    changed = False
    if not doc.is_auto and doc.company_id:
        #  Dòng có seri: lấy lại lô theo sổ seri mới nhất (phiếu nháp lưu trước khi seri được nhập, hoặc seri vừa đổi lô).
        changed = fill_lots_by_serial(db, doc, _doc_lines(db, doc.id))
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id, StockDocLine.lot_source == int(LotSource.AUTO))
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    with_serials = serial_service.line_ids_with_serials(db, [ln.id for ln in lines])
    lines = [ln for ln in lines if ln.id not in with_serials]
    if not lines:
        return changed
    groups: dict[tuple, list[StockDocLine]] = {}
    for ln in lines:
        groups.setdefault(_key(doc, ln) + (ln.reservation_id,), []).append(ln)
    #  Rà mã lô R2 (21/12): số một lô phải đủ cho MỌI dòng giảm tồn của phiếu lấy lô đó (dòng người chọn, dòng máy chọn của nhóm
    #  giữ chỗ khác), không chỉ dòng máy chọn của nhóm đang xét; thiếu mà không chia lại thì luật 7 chặn dù lô khác còn hàng.
    taken: dict[tuple, Decimal] = {}
    for ln in doc_lines_outbound(db, doc):
        slot = _key(doc, ln) + (ln.lot_id,)
        taken[slot] = taken.get(slot, ZERO) + abs(Decimal(ln.qty or 0))
    merged = False
    for key, group in groups.items():
        rows = {r.lot_id: Decimal(r.qty) for r in _balances(db, doc, key[:5])}
        lots = {ln.lot_id for ln in group}
        if all(rows.get(lot_id, ZERO) >= taken.get(key[:5] + (lot_id,), ZERO) for lot_id in lots):
            continue
        _merge(db, group)
        merged = True
    if merged:
        fill_lots_by_expiry(db, doc)
    return changed or merged
