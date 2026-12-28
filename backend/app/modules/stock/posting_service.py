"""Hàm xác nhận phiếu kho và phiếu hủy (bao-CR-810) — TỆP DUY NHẤT được ghi vào `tab_stock_ledger` và `tab_stock_balance`.

Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 6 (bảy bước, cách tính tiền từng dòng sổ, ví dụ số) và
mục 7 (luật). Xem trước (`preview_stock_doc`) chạy đúng phép tính của xác nhận nhưng không ghi gì.

Ba điều phải giữ khi sửa:
- Thứ tự trong một lần xác nhận: giành phiếu → đọc CÓ KHÓA phiếu, dòng → khóa các dòng tồn theo thứ tự cố định → mới đọc thường
  (luật, danh mục). Đọc thường trước khi khóa thì trên MySQL sẽ không thấy phiếu người khác vừa ghi xong.
- Mọi phép cộng trừ số lượng và tiền làm bằng `Decimal` trong Python; không viết phép tính bằng SQL (SQLite của bộ kiểm lưu số thực).
- Không dùng savepoint: sai thì lùi CẢ giao dịch (`db.rollback()`), nên nơi gọi phải gọi hàm ở đầu giao dịch của mình. Hàm
  không tự commit.
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import and_, func, or_
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.core.product_codes import StockCondition
from app.core.stock_codes import STOCK_OWNER_LABELS, PoSyncMode, StockDocStatus, StockDocType, StockOwner, StockSourceType
from app.core.vn_time import vn_today
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import warehouse_labels
from app.modules.product.model import Product, ProductBrand

from . import count_service, doc_service, pack_spec, po_receipt_sync, rules, serial_posting
from .model import StockBalance, StockDoc, StockDocLine, StockLedger, StockLot, StockReason
from .reason_seed import REASON_OPENING
from .rules import BLOCK, DocContext, Issue

#  Phiếu điều chỉnh giá trị ngầm theo ĐMH (`po_price_sync`): máy đã chia sẵn phần vào tồn / vào chi phí. Dòng mang ghi chú này là
#  phần đưa thẳng vào chi phí; dòng khác của phiếu đó vào trọn giá trị dòng tồn của nó. Người không lập được phiếu `is_auto`.
PO_EXPENSE_NOTE = "Phần hàng đã xuất: vào chi phí"
#  Phần giảm vượt giá trị đang có của một dòng tồn (dòng bị kẹp ở 0), cũng đưa thẳng vào chi phí, ghi ở khóa của CHÍNH dòng tồn bị
#  kẹp. Tách khỏi `PO_EXPENSE_NOTE` vì dòng chi phí của hàng đã xuất nằm ở khóa dòng tồn của chính lần nhận: chung một ghi chú thì
#  lần tăng giá sau không phân biệt được phần nào là phần bị kẹp cần hoàn về dòng, phần nào là của hàng đã đi (bản rà D18/D19 vòng 4
#  C5, A1 chọn cách tách 14/12/2026).
#  Một ghi chú cho cả hai chiều: lần giảm ghi phần vượt (số âm), lần tăng ghi phần hoàn lại (số dương); bản rà kiểm thử N1, 15/12.
PO_CLAMP_NOTE = "Phần kẹp ở dòng tồn (giảm vượt giá trị hoặc hoàn lại): vào chi phí"

CENT = Decimal("0.01")
COST_STEP = Decimal("0.0001")
ZERO = Decimal("0")
_RETRIES = 3
_RECEIPT, _ISSUE, _TRANSFER, _ADJUSTMENT = (int(StockDocType.RECEIPT), int(StockDocType.ISSUE), int(StockDocType.TRANSFER),
                                            int(StockDocType.ADJUSTMENT))
_OWN = int(StockOwner.OWN)


RETRIES = _RETRIES
BUSY = "Đang có người ghi cùng lúc, bấm lại"


class ConcurrentWrite(Exception):
    """Hai giao dịch cùng tạo một dòng tồn: giao dịch đã lùi, nơi gọi lập lại cả bước (`post_stock_doc(retry=False)`)."""


def _mysql_code(exc: Exception) -> int | None:
    args = getattr(getattr(exc, "orig", None), "args", ()) or ()
    return args[0] if args else None


def is_lock_conflict(exc: Exception) -> bool:
    """Kẹt khóa MySQL (1213) ở BẤT KỲ câu nào của lượt ghi (bản rà lại phần A, K1 đến K3): khóa chia sẻ đếm chuyến khóa cả
    khoảng trống chỉ mục, hai lượt nhận hai chuyến khác nhau có thể kẹt nhau ở câu chèn phiếu. MySQL lùi ngay một bên: lùi giao
    dịch và chạy lại cả lượt."""
    return isinstance(exc, OperationalError) and _mysql_code(exc) == 1213


def check_lock_error(db: Session, exc: Exception) -> None:
    """Phân loại lỗi `OperationalError` của một lượt ghi: 1213 thì trả về để nơi gọi chạy lại; 1205 (chờ khóa quá
    `innodb_lock_wait_timeout`, 50 giây) thì lùi và trả 409 NGAY, vì chạy lại ba lượt có thể quá thời gian chờ của proxy (bản rà
    lại phần A lượt 3, L3-H1); lỗi khác ném lại."""
    if is_lock_conflict(exc):
        return
    if isinstance(exc, OperationalError) and _mysql_code(exc) == 1205:
        db.rollback()
        raise HTTPException(409, BUSY) from None
    raise exc


class _Retry(Exception):
    """Đụng người khác vừa tạo cùng dòng tồn hoặc cùng bộ đếm: lùi giao dịch rồi làm lại từ đầu."""


def money(value) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


@dataclass(frozen=True)
class BalanceKey:
    """Tám thông tin tách một dòng tồn."""

    company_id: int
    warehouse_id: int
    product_id: int
    brand_id: int | None
    condition: int
    lot_id: int | None
    owner_type: int
    owner_id: int

    def order(self) -> tuple:
        return (self.company_id, self.warehouse_id, self.product_id, self.brand_id or 0, self.condition, self.lot_id or 0,
                self.owner_type, self.owner_id)

    def filters(self, model) -> list:
        return [model.company_id == self.company_id, model.warehouse_id == self.warehouse_id,
                model.product_id == self.product_id,
                model.brand_id.is_(None) if self.brand_id is None else model.brand_id == self.brand_id,
                model.condition == self.condition,
                model.lot_id.is_(None) if self.lot_id is None else model.lot_id == self.lot_id,
                model.owner_type == self.owner_type, model.owner_id == self.owner_id]


@dataclass
class Leg:
    """Một lần làm đổi một dòng tồn. Dòng phiếu nhập, xuất, điều chỉnh có một; dòng phiếu chuyển có hai."""

    line: StockDocLine
    key: BalanceKey
    qty: Decimal                       # có dấu: dương là vào, âm là ra, 0 là chỉ đổi giá trị
    kind: str                          # receipt · issue · transfer_out · transfer_in · adjust · reversal
    fixed_amount: Decimal | None = None   # phiếu hủy: số tiền gốc phải giữ (dòng vào), hoặc số tiền điều chỉnh giá trị bị đảo
    is_transfer_leg: bool = False


@dataclass
class PostResult:
    posted: bool
    doc: StockDoc | None = None
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    lines: list[dict] = field(default_factory=list)

    def as_dict(self, show_value: bool = True) -> dict:
        lines = self.lines if show_value else [{k: v for k, v in ln.items() if k != "amount"} for ln in self.lines]
        return {"posted": self.posted, "errors": [i.as_dict(show_value) for i in self.errors],
                "warnings": [i.as_dict(show_value) for i in self.warnings], "lines": lines}


@dataclass
class TransitMoney:
    """Tiền đi theo chuyến của một phiếu (phase-02 mục 5.5), tính trước khi dựng các lần đổi tồn."""

    out_fixed: dict[int, Decimal] = field(default_factory=dict)      # id dòng -> số tiền dòng ra (phiếu nhận, hao hụt)
    value_ratio: dict[int, Decimal] = field(default_factory=dict)    # id dòng điều chỉnh giá trị -> tỷ lệ vào tồn
    reversal_fixed_out: bool = False                                  # phiếu hủy của phiếu gửi / nhận / hao hụt


def _transit_money(db: Session, doc: StockDoc, lines: list[StockDocLine], *, lock: bool) -> TransitMoney:
    """Đọc phần còn lại của các dòng gửi mà phiếu trỏ tới. `lock=True` (xác nhận): khóa đầu phiếu gửi TRƯỚC khi đếm, cùng chỗ
    khóa với đường nhận và đường hủy (mục 6, bản rà C3)."""
    from app.core.stock_codes import TransferKind

    from .transit_service import is_send_doc, lock_send_doc, send_line_states
    from .warehouse_tree import is_transit_sub

    plan = TransitMoney()
    if doc.reverses_doc_id:
        plan.reversal_fixed_out = (int(doc.transfer_kind or 0) in (int(TransferKind.SEND), int(TransferKind.RECEIVE))
                                   or doc_service.is_receive_made(db, doc))
        return plan
    if not is_transit_sub(db, db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None):
        return plan
    doc_type = int(doc.doc_type)
    if doc_type in (_TRANSFER, _ISSUE):
        if int(doc.source_type or 0) != int(StockSourceType.STOCK_DOC) or not doc.source_id:
            return plan
        send = lock_send_doc(db, doc.source_id) if lock else db.get(StockDoc, doc.source_id)
        if not is_send_doc(send):
            return plan
        states = send_line_states(db, send, exclude_doc_id=doc.id, lock=lock)
        left = {line_id: [st.remaining, st.remaining_value] for line_id, st in states.items()}
        for line in lines:
            if line.ref_line_id not in left:
                continue
            qty, (rest_qty, rest_value) = _dec(line.qty), left[line.ref_line_id]
            if rest_qty <= 0 or rest_value <= 0:
                amount = ZERO
            elif qty >= rest_qty:
                amount = rest_value               # lần làm số còn phải nhận về 0: lấy hết phần giá trị còn lại
            else:
                amount = money(rest_value * qty / rest_qty)
            plan.out_fixed[line.id] = amount
            left[line.ref_line_id] = [rest_qty - qty, rest_value - amount]
    elif doc_type == _ADJUSTMENT:
        ref_ids = {ln.ref_line_id for ln in lines if ln.ref_line_id and not _dec(ln.qty)}
        sends = {d for (d,) in db.query(StockDocLine.doc_id).filter(StockDocLine.id.in_(ref_ids)).all()} if ref_ids else set()
        for send_id in sorted(sends):
            send = lock_send_doc(db, send_id) if lock else db.get(StockDoc, send_id)
            if not is_send_doc(send):
                continue
            states = send_line_states(db, send, exclude_doc_id=doc.id, lock=lock)
            for line in lines:
                state = states.get(line.ref_line_id)
                if state is not None and state.sent > 0:
                    plan.value_ratio[line.id] = max(ZERO, min(Decimal("1"), state.remaining / state.sent))
    return plan


def _actual_qty_issues(db: Session, doc: StockDoc, lines: list[StockDocLine],
                       actual: dict[int, tuple[Decimal | None, Decimal | None]]) -> list[Issue]:
    """Luật 37 (phase-02 mục 3.2, G19, G20): ô *Thực xuất* của hộp xác nhận, `actual[id dòng] = (qty, entry_qty)` (một trong
    hai). Ghi số vào dòng trong CÙNG giao dịch xác nhận (lùi theo giao dịch nếu bị chặn), giữ `qty_requested` là số đề nghị.
    Dòng có đơn vị giao dịch gửi `entry_qty`, máy tính lại `qty = entry_qty × entry_factor`; dòng khác gửi `qty` (đơn vị tồn)."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES

    from .warehouse_tree import parent_site

    source_site = parent_site(db, db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None)
    from_source = (int(doc.doc_type) in (_ISSUE, _TRANSFER) and not doc.reverses_doc_id
                   and not (source_site is not None and int(source_site.warehouse_type or 0) in SYSTEM_SITE_TYPES))
    if not from_source:
        return [Issue(37, BLOCK, "Phiếu này không sửa số thực xuất lúc xác nhận")]
    by_id = {ln.id: ln for ln in lines}
    errors = []
    for line_id, (qty, entry_qty) in actual.items():
        line = by_id.get(line_id)
        if line is None:
            errors.append(Issue(37, BLOCK, "Dòng thực xuất không thuộc phiếu này"))
            continue
        #  Bản rà quy đổi N6: dòng có số vào kho sửa tay (10 Thùng, 238 Chai) hoặc không quy cách thì Thực xuất hỏi theo đơn vị
        #  tồn; nhân lại từ số thùng là lệch số trên phiếu.
        by_entry = line.entry_unit_id is not None and line.entry_qty is not None and not pack_spec.is_overridden(line)
        if by_entry != (entry_qty is not None):
            if pack_spec.has_pack(line) and not by_entry:
                errors.append(Issue(37, BLOCK, f"Dòng {line.line_no}: số vào kho đã sửa tay, gửi Thực xuất theo đơn vị tồn",
                                    line.line_no))
                continue
            #  Chỉ màn bản cũ gửi lệch kiểu số (nhóm C mục 11): không nêu tên trường, bảo tải lại trang.
            errors.append(Issue(37, BLOCK, f"Dòng {line.line_no}: màn hình đang là bản cũ, tải lại trang rồi nhập lại ô Thực xuất",
                                line.line_no))
            continue
        value, on_doc = (_dec(entry_qty), _dec(line.entry_qty)) if by_entry else (_dec(qty), _dec(line.qty))
        if value <= 0:
            errors.append(Issue(37, BLOCK, f"Dòng {line.line_no}: số thực xuất phải lớn hơn 0; bỏ hẳn dòng thì sửa phiếu",
                                line.line_no))
        elif value > on_doc:
            errors.append(Issue(37, BLOCK, f"Dòng {line.line_no}: số thực xuất {_fmt(value)} lớn hơn số trên phiếu "
                                           f"{_fmt(on_doc)}", line.line_no))
    if errors:
        return errors
    for line_id, (qty, entry_qty) in actual.items():
        line = by_id[line_id]
        if line.qty_requested is None:
            line.qty_requested = line.qty
        if entry_qty is not None:
            line.entry_qty = _dec(entry_qty)
            line.qty = (_dec(entry_qty) * _dec(line.entry_factor or 1)).quantize(Decimal("0.001"))
        else:
            line.qty = _dec(qty)
    db.flush()
    return []


# ── Dựng các lần đổi tồn của một phiếu ───────────────────────────────────────────────────────────────

def _line_key(doc: StockDoc, line: StockDocLine, *, receiving: bool = False) -> BalanceKey:
    if receiving:
        return BalanceKey(doc.company_id, doc.to_warehouse_id, line.product_id, line.to_brand_id,
                          int(line.to_condition or StockCondition.NORMAL), line.to_lot_id, int(line.owner_type), int(line.owner_id))
    return BalanceKey(doc.company_id, doc.warehouse_id, line.product_id, line.brand_id, int(line.condition), line.lot_id,
                      int(line.owner_type), int(line.owner_id))


def _build_legs(doc: StockDoc, lines: list[StockDocLine], original_rows: list[StockLedger] | None,
                qty_by_line: dict[int, Decimal] | None = None, money_plan: "TransitMoney | None" = None) -> list[Leg]:
    """Các lần đổi tồn của phiếu. `qty_by_line` (id dòng -> số chênh) thay số đã lưu của dòng đếm khi xem trước.

    `money_plan` (phase-02 mục 5.5): số tiền CỐ ĐỊNH cho dòng ra của phiếu nhận, phiếu hao hụt (theo phần còn lại của dòng gửi)
    và cho dòng ra của phiếu hủy của phiếu gửi, phiếu nhận, phiếu hao hụt (đúng số của dòng sổ gốc)."""
    plan = money_plan or TransitMoney()
    if original_rows is not None:
        #  Phiếu hủy: ngược dấu từng dòng sổ của phiếu gốc, đi NGƯỢC thứ tự ghi (bên nhận của phiếu chuyển trả hàng ra trước).
        by_line_no = {ln.line_no: ln for ln in lines}
        legs = []
        for row, origin_line_no in reversed(original_rows):
            line = by_line_no.get(origin_line_no) or lines[0]
            key = BalanceKey(row.company_id, row.warehouse_id, row.product_id, row.brand_id, int(row.condition), row.lot_id,
                             int(row.owner_type), int(row.owner_id))
            qty = -_dec(row.qty)
            fixed = -_dec(row.amount) if qty >= 0 else (_dec(row.amount) if plan.reversal_fixed_out else None)
            legs.append(Leg(line, key, qty, "reversal", fixed, bool(row.is_transfer_leg)))
        return legs
    legs = []
    doc_type = int(doc.doc_type)
    for line in lines:
        qty = qty_by_line[line.id] if qty_by_line and line.id in qty_by_line else _dec(line.qty)
        if doc_type == _RECEIPT:
            legs.append(Leg(line, _line_key(doc, line), qty, "receipt"))
        elif doc_type == _ISSUE:
            legs.append(Leg(line, _line_key(doc, line), -qty, "issue", plan.out_fixed.get(line.id)))
        elif doc_type == _TRANSFER:
            legs.append(Leg(line, _line_key(doc, line), -qty, "transfer_out", plan.out_fixed.get(line.id), is_transfer_leg=True))
            legs.append(Leg(line, _line_key(doc, line, receiving=True), qty, "transfer_in", is_transfer_leg=True))
        else:
            if line.book_qty is not None and qty == 0:
                continue        # dòng đếm khớp sổ (hoặc chưa đếm, luật chặn riêng): không đổi tồn, không sinh dòng sổ
            legs.append(Leg(line, _line_key(doc, line), qty, "adjust"))
    return legs


# ── Kiểm kê bản nhẹ: dòng đếm của phiếu điều chỉnh ───────────────────────────────────────────────────

def _count_lines(doc: StockDoc, lines: list[StockDocLine]) -> list[StockDocLine]:
    """Dòng đếm (có tồn sổ) của phiếu điều chỉnh thường; phiếu hủy và loại phiếu khác không có."""
    if int(doc.doc_type) != _ADJUSTMENT or doc.reverses_doc_id:
        return []
    return [line for line in lines if line.book_qty is not None]


def _count_diffs(db: Session, doc: StockDoc, lines: list[StockDocLine], current: dict[BalanceKey, Decimal], *,
                 lock: bool) -> dict[int, tuple[Decimal, Decimal]]:
    """id dòng đếm -> (tồn sổ cuối ngày của phiếu, chênh = số đếm - tồn sổ). Chưa có số đếm thì chênh 0.

    Tồn sổ ngày D = tồn hiện tại (`current`, đọc có khóa lúc xác nhận) trừ tổng các dòng sổ của dòng tồn đó có ngày sau D. Phần
    trừ đọc bằng MỘT truy vấn cho mọi mã của các dòng đếm (dùng chung với `count_service`).
    """
    later = count_service.sum_ledger_after(db, doc.company_id, doc.warehouse_id, doc.doc_date,
                                           {line.product_id for line in lines}, lock=lock)
    out = {}
    for line in lines:
        key = _line_key(doc, line)
        six = (key.product_id, key.brand_id, key.condition, key.lot_id, key.owner_type, key.owner_id)
        book = current.get(key, ZERO) - later.get(six, ZERO)
        out[line.id] = (book, _dec(line.counted_qty) - book if line.counted_qty is not None else ZERO)
    return out


def _count_drift_warnings(lines: list[StockDocLine], diffs: dict[int, tuple[Decimal, Decimal]], doc: StockDoc) -> list[Issue]:
    """Luật 31: tồn sổ ngày của phiếu đã đổi so với lần lưu gần nhất, tức có phát sinh tới ngày đó được ghi SAU lần lưu.

    Số đếm sẽ hút cả phát sinh đó vào chênh: đúng nếu đếm sau phát sinh, sai nếu đếm trước. Máy không biết người đếm lúc nào,
    nên cảnh báo (bấm đã đọc mới xác nhận được). Lưu lại phiếu thì tồn sổ được lấy lại và cảnh báo hết.
    """
    out = []
    for line in lines:
        if line.counted_qty is None or line.book_qty is None or _dec(line.book_qty) == diffs[line.id][0]:
            continue
        #  N19 (demo 21/12): người xác nhận khác người đếm và màn còn ghi số của lần lưu, nên câu báo nêu đủ số cũ, số mới và
        #  chênh sẽ ghi; chỉ báo chung *tồn sổ đã đổi* thì người xác nhận bấm đã đọc mà không thấy chênh -2 thành +298.
        saved_book, (book, diff) = _dec(line.book_qty), diffs[line.id]
        saved_diff = _dec(line.counted_qty) - saved_book
        out.append(Issue(31, rules.WARN, f"Dòng {line.line_no}: mã {line.product_code} có phát sinh tới ngày "
                                         f"{doc.doc_date:%d/%m/%Y} được ghi sau lần lưu phiếu đếm: tồn sổ lúc lưu "
                                         f"{_fmt(saved_book)}, nay {_fmt(book)}; xác nhận sẽ ghi chênh {_signed(diff)} (lúc "
                                         f"lưu {_signed(saved_diff)}). Đếm trước phát sinh đó thì lưu lại phiếu để lấy lại "
                                         f"tồn sổ rồi soát số đếm", line.line_no))
    return out


def _signed(value: Decimal) -> str:
    """Số chênh có dấu trong câu báo: *+15*, *-5*, *0*."""
    return f"+{_fmt(value)}" if value > 0 else _fmt(value)


# ── Đọc và khóa ──────────────────────────────────────────────────────────────────────────────────────

def _lock_balances(db: Session, keys: list[BalanceKey], actor_id: int, product_codes: dict[int, str]) -> dict[BalanceKey, StockBalance]:
    """Bước 2: tạo dòng tồn còn thiếu (số 0) rồi khóa, theo MỘT thứ tự cố định để hai phiếu không khóa chéo nhau."""
    rows: dict[BalanceKey, StockBalance] = {}
    for key in sorted(set(keys), key=BalanceKey.order):
        row = db.query(StockBalance).filter(*key.filters(StockBalance)).with_for_update().populate_existing().first()
        if row is None:
            row = StockBalance(company_id=key.company_id, warehouse_id=key.warehouse_id, product_id=key.product_id,
                               product_code=product_codes.get(key.product_id, ""), brand_id=key.brand_id,
                               condition=key.condition, lot_id=key.lot_id, owner_type=key.owner_type, owner_id=key.owner_id,
                               qty=ZERO, value=ZERO, avg_cost=ZERO, created_by=actor_id, updated_by=actor_id)
            db.add(row)
            try:
                db.flush()
            except IntegrityError:
                raise _Retry() from None
        rows[key] = row
    return rows


def _read_balances(db: Session, keys: list[BalanceKey]) -> dict[BalanceKey, StockBalance | None]:
    return {key: db.query(StockBalance).filter(*key.filters(StockBalance)).first() for key in set(keys)}


def _build_context(db: Session, doc: StockDoc, lines: list[StockDocLine], is_reversal: bool,
                   may_backdate: bool = True) -> DocContext:
    product_ids = {ln.product_id for ln in lines}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(product_ids)).all()} if product_ids else {}
    lot_ids = {v for ln in lines for v in (ln.lot_id, ln.to_lot_id) if v}
    lots = {lot.id: lot for lot in db.query(StockLot).filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
    units = doc_service._unit_map(db)
    stock_unit_ids = {}
    for pid, product in products.items():
        unit = doc_service.resolve_stock_unit(db, product, units)
        stock_unit_ids[pid] = unit.id if unit else None
    reason = db.query(StockReason).filter(StockReason.id == doc.reason_id).first() if doc.reason_id else None
    warehouse = db.query(Warehouse).filter(Warehouse.id == doc.warehouse_id).first()
    to_warehouse = (db.query(Warehouse).filter(Warehouse.id == doc.to_warehouse_id).first()
                    if doc.to_warehouse_id and int(doc.doc_type) == _TRANSFER else None)
    return DocContext(doc=doc, lines=lines, reason=reason, warehouse=warehouse, to_warehouse=to_warehouse, products=products,
                      lots=lots, stock_unit_ids=stock_unit_ids, is_reversal=is_reversal,
                      may_backdate=may_backdate)


def _original_rows(db: Session, doc: StockDoc, *, lock: bool) -> list[tuple[StockLedger, int]] | None:
    """Phiếu hủy: các dòng sổ của phiếu gốc kèm số thứ tự dòng phiếu gốc. Phiếu thường: None."""
    if not doc.reverses_doc_id:
        return None
    query = (db.query(StockLedger, StockDocLine.line_no).join(StockDocLine, StockDocLine.id == StockLedger.doc_line_id)
             .filter(StockLedger.doc_id == doc.reverses_doc_id).order_by(StockLedger.id))
    if lock:
        query = query.with_for_update(read=True)   # MySQL không nhận `LOCK IN SHARE MODE OF ...`: khóa đọc cả hai bảng
    return [(row, line_no) for row, line_no in query.all()]


# ── Tính số lượng và tiền (mục 6.2) ──────────────────────────────────────────────────────────────────

def _out_amount(qty_out: Decimal, have_qty: Decimal, have_value: Decimal) -> Decimal:
    """Dòng xuất: theo giá trị hiện có ÷ tồn hiện có, không vượt giá trị hiện có; đưa tồn về 0 thì lấy hết giá trị."""
    if have_qty <= 0 or have_value <= 0:
        return ZERO
    if qty_out >= have_qty:
        return have_value
    return min(money(qty_out * have_value / have_qty), have_value)


def _extra_cost_weight(line: StockDocLine, qty: Decimal) -> Decimal:
    """Trọng số chia chi phí kèm của một dòng nhập: thành tiền đã lưu (dòng nhập theo đơn vị nhập), không thì số x đơn giá."""
    return (_dec(line.amount) if line.entry_qty is not None and line.amount is not None
            else money(qty * _dec(line.unit_cost)))


def _spread_extra_cost(extra: Decimal, items: list[tuple[object, Decimal, Decimal]]) -> dict:
    """Chia `extra` theo tỷ lệ trọng số; `items` = (khóa, số lượng, trọng số). Tổng trọng số 0 thì theo số lượng. Phần lẻ do làm
    tròn về mục CUỐI CÓ TRỌNG SỐ, không về mục giá 0 (mục đó mà nhận -0,01 thì giá trị tồn âm). Trả khóa -> phần."""
    if not items:
        return {}
    weights = [weight for _, _, weight in items]
    if sum(weights) == 0:
        weights = [qty for _, qty, _ in items]
    total = sum(weights)
    if total <= 0:
        return {}
    last = max(i for i, w in enumerate(weights) if w > 0)
    shares, used = {}, ZERO
    for index, ((key, _, _), weight) in enumerate(zip(items, weights)):
        if weight <= 0:
            continue
        share = extra - used if index == last else money(extra * weight / total)
        shares[key] = share
        used += share
    return shares


def _extra_cost_shares(doc: StockDoc, legs: list[Leg], zero_cost: bool) -> dict[int, Decimal]:
    """Chia chi phí kèm lần nhập cho các dòng nhập theo tỷ lệ giá trị (tổng giá trị 0 thì theo số lượng); dòng cuối nhận phần lẻ."""
    extra = _dec(doc.extra_cost)
    if extra <= 0 or not doc.extra_cost_in_stock or zero_cost:
        return {}
    eligible = [leg for leg in legs if leg.kind == "receipt" and leg.key.owner_type == _OWN and leg.qty > 0]
    return _spread_extra_cost(extra, [(id(leg), leg.qty, _extra_cost_weight(leg.line, leg.qty)) for leg in eligible])


def split_extra_cost(db: Session, doc: StockDoc, groups: list[list[StockDocLine]]) -> list[Decimal] | None:
    """Chi phí kèm của phiếu nhập chia cho từng nhóm dòng TRƯỚC khi tách phiếu (plan 261216, bản rà gói A mục 1): chia theo đúng
    trọng số của `_extra_cost_shares` trên MỌI dòng của phiếu rồi cộng theo nhóm; tổng các phần đúng bằng `extra_cost`. Mỗi phiếu
    của nhóm mang phần của mình nên lúc xác nhận, hàm chia trong từng phiếu ra cùng giá trị tồn của từng nhóm.

    Trả None khi không có gì để chia theo tồn (không có chi phí, chi phí không tính vào tồn, loại giá 0, không dòng nào của
    mình): nơi gọi giữ hành vi cũ, chi phí nằm nguyên ở phiếu gốc."""
    extra = _dec(doc.extra_cost)
    if extra <= 0 or not doc.extra_cost_in_stock:
        return None
    reason = db.get(StockReason, doc.reason_id) if doc.reason_id else None
    if reason is not None and reason.is_zero_cost:
        return None
    items = []
    for index, lines in enumerate(groups):
        for line in lines:
            qty = _dec(line.qty)
            if int(line.owner_type or _OWN) == _OWN and qty > 0:
                items.append(((index, line.id if line.id is not None else id(line)), qty, _extra_cost_weight(line, qty)))
    shares = _spread_extra_cost(extra, items)
    if not shares:
        return None
    out = [ZERO for _ in groups]
    for (index, _), share in shares.items():
        out[index] += share
    return out


def _company_phrase(name: str) -> str:
    """*công ty X*; tên đã bắt đầu bằng chữ Công ty thì giữ nguyên (L8-12: tránh *công ty CÔNG TY TNHH ...*)."""
    return name if name.casefold().startswith("công ty") else f"công ty {name}"


def _describe(key: BalanceKey, names: dict, *, with_company: bool = True) -> str:
    brand = names["brands"].get(key.brand_id, "") if key.brand_id else "chưa có"   # A1 chốt 14/12: bỏ chữ *dùng chung*
    warehouse = str(names["warehouses"].get(key.warehouse_id, key.warehouse_id))
    #  Tên kho thường đã có chữ *Kho* ở đầu ("Kho VTBB của nhà máy..."): không thêm lần nữa.
    warehouse = warehouse if warehouse.casefold().startswith("kho") else f"kho {warehouse}"
    #  Soát dev 21/12 (g): câu nêu ngăn (Dùng được, Lỗi...) để người lập biết thiếu ở ngăn nào; tên đã kết thúc bằng tên ngăn
    #  (*Kho Lab Dego › Lỗi*) thì không ghi lại.
    bin_label = names.get("bins", {}).get(key.warehouse_id, "")
    if bin_label and not warehouse.casefold().endswith(bin_label.casefold()):
        warehouse = f"{warehouse} (ngăn {bin_label})"
    text = f"mã {names['products'].get(key.product_id, key.product_id)}, {warehouse}, thương hiệu {brand}"
    if key.condition != int(StockCondition.NORMAL):
        text += f", tình trạng hàng {names['conditions'].get(key.condition, key.condition)}"
    #  Soát câu báo nhóm C mục 13 (A1 chốt 25/12): tồn tách theo lô và chủ hàng; không nêu thì người dùng thấy kho có 100 mà câu
    #  báo tồn 0, tưởng máy sai.
    if key.lot_id:
        text += f", lô {names.get('lots', {}).get(key.lot_id) or 'không rõ số'}"
    if int(key.owner_type or 0) and int(key.owner_type) != int(StockOwner.OWN):
        label = STOCK_OWNER_LABELS.get(StockOwner(int(key.owner_type)), "") or "không phải của mình"
        text += f", hàng {label.lower()}"
    #  Tồn tính riêng từng công ty (A1 chốt 19/12): câu báo nêu công ty để người dùng không hiểu nhầm *kho có hàng mà báo 0*.
    company = names.get("companies", {}).get(key.company_id) if with_company else None
    return f"{text}, {_company_phrase(company)}" if company else text


def _other_company_stock(db: Session, key: BalanceKey) -> list[tuple[int, str, Decimal]]:
    """Công ty KHÁC đang có cùng mã, thương hiệu, tình trạng, chủ hàng ở cùng kho: [(id, tên công ty, tồn)], nhiều trước. Chỉ
    đọc, dùng làm gợi ý trong câu *Không đủ tồn*; luật chặn tồn âm vẫn xét riêng công ty của phiếu."""
    from app.modules.company.model import Company

    brand = StockBalance.brand_id.is_(None) if key.brand_id is None else StockBalance.brand_id == key.brand_id
    lot = StockBalance.lot_id.is_(None) if key.lot_id is None else StockBalance.lot_id == key.lot_id
    rows = (db.query(Company.id, Company.name, func.sum(StockBalance.qty))
            .join(Company, Company.id == StockBalance.company_id)
            .filter(StockBalance.warehouse_id == key.warehouse_id, StockBalance.product_id == key.product_id, brand, lot,
                    StockBalance.condition == key.condition, StockBalance.owner_type == key.owner_type,
                    StockBalance.owner_id == key.owner_id, StockBalance.company_id != key.company_id, StockBalance.qty > 0)
            .group_by(Company.id, Company.name).all())
    return sorted(((cid, name, _dec(qty)) for cid, name, qty in rows), key=lambda r: -r[2])


def _other_stock_hint(db: Session, actor_id: int):
    """Hàm gợi ý công ty khác cho câu *Không đủ tồn* của người bấm `actor_id`: [(tên công ty, tồn hoặc None)]. Số chỉ ghi khi
    người bấm có phạm vi `stock.read` trên đúng công ty đó ở kho đó (A1 19/12: làm chặt); không thì None = chỉ ghi tên. Chỉ
    chạy khi có câu thiếu tồn."""
    from app.modules.user.model import User

    from .scope_guard import stock_scope_allows

    loaded: dict = {}

    def hint(key: BalanceKey) -> list[tuple[str, Decimal | None]]:
        if "viewer" not in loaded:      # nạp lười: chỉ khi đã có câu thiếu tồn, không đọc thêm trước khi khóa
            loaded["viewer"] = db.get(User, actor_id) if actor_id else None
        viewer = loaded["viewer"]
        out = []
        for company_id, name, qty in _other_company_stock(db, key):
            visible = viewer is not None and stock_scope_allows(db, viewer, company_id, key.warehouse_id)
            out.append((name, qty if visible else None))
        return out

    return hint


def _shortage_text(key: BalanceKey, names: dict, have: Decimal, need: Decimal,
                   others: list[tuple[str, Decimal | None]]) -> str:
    """Câu *Không đủ tồn* đủ số (L8-12, A1 chốt 25/12): *...thương hiệu DEGO, của Công ty IDA: tồn 7, cần 1.012; kho còn 5 của
    công ty khác (Công ty ABA), tồn tính riêng từng công ty*. Không lặp chữ *công ty*. Người bấm không xem được tồn công ty kia thì
    chỉ ghi *kho còn hàng của công ty khác (tên)*, không lộ số."""
    company = names.get("companies", {}).get(key.company_id)
    whose = f", của {_company_phrase(company)}" if company else ""
    text = f"Không đủ tồn: {_describe(key, names, with_company=False)}{whose}: tồn {_fmt(have)}, cần {_fmt(need)}"
    if others:
        if all(qty is not None for _, qty in others):
            total = sum((qty for _, qty in others), ZERO)
            detail = others[0][0] if len(others) == 1 else ", ".join(f"{name} {_fmt(qty)}" for name, qty in others)
            text += f"; kho còn {_fmt(total)} của công ty khác ({detail})"
        else:
            text += f"; kho còn hàng của công ty khác ({', '.join(name for name, _ in others)})"
        text += ", tồn tính riêng từng công ty"
    return text


def _fmt(value: Decimal) -> str:
    """Số lượng trong câu báo theo kiểu Việt Nam (A1 giao 21/12): dấu chấm ngăn nghìn, dấu phẩy thập phân, bỏ số 0 thừa.
    Vd 9999999 -> *9.999.999*; 1234.50 -> *1.234,5*; -0 -> *0*."""
    text = f"{value.normalize():f}"
    if text in ("-0", "", "0"):
        return "0"
    sign = "-" if text.startswith("-") else ""
    whole, _, frac = text.lstrip("-").partition(".")
    whole = f"{int(whole):,}".replace(",", ".")
    return f"{sign}{whole},{frac}" if frac else f"{sign}{whole}"


def _simulate(doc: StockDoc, legs: list[Leg], state: dict[BalanceKey, list], ctx: DocContext, ref_lines: dict[int, StockDocLine],
              names: dict, ref_extra: dict[int, Decimal] | None = None,
              value_ratio: dict[int, Decimal] | None = None,
              other_stock=None) -> tuple[list[dict], list[Issue], list[Issue], list[dict]]:
    """Bước 4: đi từng lần đổi tồn theo thứ tự, tính tiền, kiểm tồn không âm. `state[key] = [tồn, giá trị]` bị sửa tại chỗ.

    `ref_extra`: id dòng nhập gốc -> tổng các lần điều chỉnh giá trị đã xác nhận (giá trả nhà cung cấp theo giá hiện tại).
    Trả (dòng sổ sẽ ghi, lỗi chặn, cảnh báo, bảng tồn trước và sau cho màn xem trước).
    """
    ref_extra = ref_extra or {}
    value_ratio = value_ratio or {}
    other_stock = other_stock or (lambda _key: [])
    po_split = (bool(doc.is_auto) and int(doc.doc_type) == _ADJUSTMENT
                and int(doc.source_type or 0) == int(StockSourceType.PURCHASE_ORDER))
    zero_cost = bool(ctx.reason and ctx.reason.is_zero_cost)
    shares = _extra_cost_shares(doc, legs, zero_cost)
    reason_code = ctx.reason_code
    ledger, errors, warnings, views = [], [], [], []
    transfer_amount: dict[int, Decimal] = {}
    for leg in legs:
        line, key = leg.line, leg.key
        have_qty, have_value = state[key]
        own = key.owner_type == _OWN
        qty = leg.qty
        amount = ZERO
        expense = None
        if qty < 0:
            need = -qty
            if need > have_qty:
                errors.append(Issue(7, BLOCK, _shortage_text(key, names, have_qty, need, other_stock(key)),
                                    line.line_no, key.warehouse_id, f"Không đủ tồn: {_describe(key, names)}"))
                continue
            if leg.kind == "issue" and reason_code == rules.REASON_SUPPLIER_RETURN and line.ref_line_id in ref_lines:
                ref = ref_lines[line.ref_line_id]
                ref_qty = _dec(ref.qty)
                #  Giá trả theo giá hiện tại của dòng nhập (gồm các lần điều chỉnh giá trị theo ĐMH), bản rà D18/D19 lỗi nhỏ 5.
                price = (_dec(ref.amount) + ref_extra.get(ref.id, ZERO)) / ref_qty if ref_qty > 0 else ZERO
                amount = have_value if need >= have_qty else min(money(need * price), have_value)
            elif leg.fixed_amount is not None:
                #  phase-02 mục 5.5: dòng ra của phiếu nhận, hao hụt theo phần còn lại của dòng gửi; dòng ra của phiếu hủy phiếu
                #  gửi / nhận / hao hụt theo đúng dòng sổ gốc. Chặn trên bằng giá trị đang có.
                amount = max(ZERO, min(leg.fixed_amount, have_value))
            else:
                amount = _out_amount(need, have_qty, have_value)
            amount = -amount
        elif qty > 0:
            if not own:
                amount = ZERO
            elif leg.kind == "receipt":
                #  Nhập theo đơn vị giao dịch: dùng tổng tiền đã giữ lúc lưu (số lượng × giá một đơn vị giao dịch), không nhân
                #  lại từ đơn giá đã làm tròn 4 số lẻ.
                base = (_dec(line.amount) if line.entry_qty is not None and line.amount is not None
                        else money(qty * _dec(line.unit_cost)))
                amount = ZERO if zero_cost else base + shares.get(id(leg), ZERO)
            elif leg.kind == "transfer_in" or (leg.kind == "reversal" and leg.is_transfer_leg):
                #  Chuyển hàng giữ nguyên giá trị, kể cả khi hủy phiếu chuyển: số tổng của kho tổng không được đổi
                #  (chủ dự án chốt 10/12/2026), nên bên nhận lại đúng số tiền vừa trừ ra ở bên giao lại.
                amount = transfer_amount.get(line.id, ZERO)
            elif leg.kind == "reversal":
                amount = leg.fixed_amount or ZERO
            elif line.unit_cost is not None:
                amount = money(qty * _dec(line.unit_cost))
            elif have_qty > 0:
                amount = money(qty * have_value / have_qty)
            else:
                warnings.append(Issue(13, rules.WARN, f"Điều chỉnh tăng {_describe(key, names)} chưa có giá và dòng tồn chưa "
                                                      "từng có hàng: giá trị ghi 0", line.line_no))
        else:
            #  Chỉ đổi giá trị: phiếu điều chỉnh giá trị, hoặc phiếu hủy của nó.
            if leg.kind == "reversal":
                amount = leg.fixed_amount or ZERO
                expense = ZERO
                if have_qty <= 0:
                    #  Hàng đã hết: phần đảo không còn chỗ nằm trong giá trị tồn, đưa sang chi phí.
                    expense, amount = amount, ZERO
            else:
                if line.amount is None:
                    errors.append(Issue(5, BLOCK, "Dòng điều chỉnh giá trị chưa nhập số tiền chênh lệch", line.line_no))
                    continue
                if not own:
                    errors.append(Issue(5, BLOCK, "Hàng không phải của mình thì không điều chỉnh giá trị", line.line_no))
                    continue
                total_diff = _dec(line.amount)
                ref = ref_lines.get(line.ref_line_id) if line.ref_line_id else None
                ref_qty = _dec(ref.qty) if ref is not None else ZERO
                if po_split:
                    #  Máy đã chia sẵn (`po_price_sync`, hướng B 15/12: chỉ dòng tồn của chính phiếu nhập); dòng ghi chú chi phí / kẹp vào chi phí.
                    ratio = ZERO if (line.note or "") in (PO_EXPENSE_NOTE, PO_CLAMP_NOTE) or have_qty <= 0 else Decimal("1")
                elif line.id in value_ratio:
                    #  phase-02 mục 5.5 (N-b): trỏ dòng gửi: phần vào tồn theo số còn phải nhận ÷ số gửi, không theo dòng tồn
                    #  chung của mọi chuyến ở Đang vận chuyển.
                    ratio = value_ratio[line.id] if have_qty > 0 else ZERO
                elif ref_qty > 0:
                    ratio = min(Decimal("1"), have_qty / ref_qty)
                else:
                    ratio = Decimal("1") if have_qty > 0 else ZERO
                amount = money(total_diff * ratio)
                expense = total_diff - amount
            if have_value + amount < 0:
                errors.append(Issue(5, BLOCK, f"Điều chỉnh làm giá trị tồn âm: {_describe(key, names)}", line.line_no))
                continue
        new_qty, new_value = have_qty + qty, have_value + amount
        if new_qty == 0 and new_value != 0 and qty != 0:
            amount -= new_value          # không để sót tiền lẻ khi tồn về 0
            new_value = ZERO
        if leg.is_transfer_leg and qty < 0:
            #  Bên nhận (kể cả bên nhận của phiếu hủy) nhận đúng số bên giao trừ ra SAU bước gom tiền lẻ (bản rà lượt 2 C-a):
            #  tổng tiền hai bên của một phiếu chuyển bằng nhau, Kho tổng không mất đồng nào.
            transfer_amount[line.id] = -amount
        state[key] = [new_qty, new_value]
        views.append({"line_id": line.id, "line_no": line.line_no, "product_id": key.product_id, "warehouse_id": key.warehouse_id,
                      "brand_id": key.brand_id, "condition": key.condition, "lot_id": key.lot_id, "owner_type": key.owner_type,
                      "qty_before": have_qty, "qty_change": qty, "qty_after": new_qty, "amount": amount})
        ledger.append({"leg": leg, "qty": qty, "amount": amount, "expense": expense,
                       "unit_cost": (abs(amount) / abs(qty)).quantize(COST_STEP, rounding=ROUND_HALF_UP) if qty else ZERO})
    return ledger, errors, warnings, views


def _ledger_after(db: Session, key: BalanceKey, since: date, *, lock: bool) -> list[tuple[date, Decimal]]:
    query = db.query(StockLedger.doc_date, StockLedger.qty).filter(*key.filters(StockLedger), StockLedger.doc_date >= since)
    if lock:
        query = query.with_for_update(read=True)
    return [(d, _dec(q)) for d, q in query.all()]


def _check_dates(db: Session, doc: StockDoc, ledger: list[dict], before: dict[BalanceKey, Decimal], names: dict, *,
                 lock: bool) -> tuple[list[Issue], list[Issue]]:
    """Bước 5 và luật 19: với dòng tồn bị giảm, số dư cuối mỗi ngày từ ngày của phiếu trở đi không được âm; ghi lùi thì cảnh báo."""
    net: dict[BalanceKey, Decimal] = {}
    for item in ledger:
        net[item["leg"].key] = net.get(item["leg"].key, ZERO) + item["qty"]
    errors, warnings = [], []
    for key, change in net.items():
        existing = _ledger_after(db, key, doc.doc_date, lock=lock)
        later = [d for d, _ in existing if d > doc.doc_date]
        if later:
            warnings.append(Issue(19, rules.WARN, f"Phiếu ghi lùi ngày: {_describe(key, names)} đã có giao dịch tới ngày "
                                                  f"{max(later):%d/%m/%Y}; giá trị theo kỳ có thể lệch"))
        if change >= 0 or not later:
            continue
        by_date: dict[date, Decimal] = {doc.doc_date: change}
        for d, q in existing:
            by_date[d] = by_date.get(d, ZERO) + q
        running = before[key] - sum(q for _, q in existing)      # số dư trước ngày của phiếu
        for d in sorted(by_date):
            running += by_date[d]
            if running < 0:
                errors.append(Issue(7, BLOCK, f"Ghi lùi làm tồn âm ngày {d:%d/%m/%Y}: {_describe(key, names)}: thiếu "
                                              f"{_fmt(-running)}", 0, key.warehouse_id,
                                    f"Ghi lùi làm tồn âm ngày {d:%d/%m/%Y}: {_describe(key, names)}"))
                break
    return errors, warnings


def _names(db: Session, keys: list[BalanceKey], ctx: DocContext) -> dict:
    from app.core.product_codes import STOCK_CONDITION_LABELS
    from app.core.stock_codes import SUB_WAREHOUSE_KIND_LABELS, SubWarehouseKind, WarehouseLevel
    from app.modules.company.model import Company

    warehouse_ids = {k.warehouse_id for k in keys}
    #  Loại ngăn của các kho con phiếu đụng tới, cho câu báo (*ngăn Dùng được*); kho cũ chưa xếp ba cấp không có ngăn.
    bins = ({wid: SUB_WAREHOUSE_KIND_LABELS.get(SubWarehouseKind(int(kind)), "")
             for wid, kind in db.query(Warehouse.id, Warehouse.sub_kind)
             .filter(Warehouse.id.in_(warehouse_ids), Warehouse.level == int(WarehouseLevel.SUB), Warehouse.sub_kind > 0).all()}
            if warehouse_ids else {})
    brand_ids = {k.brand_id for k in keys if k.brand_id}
    company_ids = {k.company_id for k in keys if k.company_id}
    lot_ids = {k.lot_id for k in keys if k.lot_id}
    return {
        "lots": dict(db.query(StockLot.id, StockLot.lot_no).filter(StockLot.id.in_(lot_ids)).all()) if lot_ids else {},
        "companies": dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {},
        "products": {pid: p.code for pid, p in ctx.products.items()},
        "warehouses": warehouse_labels(db, warehouse_ids),     # L7: kho con kèm tên kho vật lý
        "brands": dict(db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_(brand_ids)).all()) if brand_ids else {},
        "conditions": {int(k): v for k, v in STOCK_CONDITION_LABELS.items()},
        "bins": bins,
    }


def _ref_lines(db: Session, lines: list[StockDocLine]) -> dict[int, StockDocLine]:
    ids = {ln.ref_line_id for ln in lines if ln.ref_line_id}
    return {ln.id: ln for ln in db.query(StockDocLine).filter(StockDocLine.id.in_(ids)).all()} if ids else {}


def _evaluate(db: Session, doc: StockDoc, lines: list[StockDocLine], legs: list[Leg], state: dict[BalanceKey, list],
              actor_id: int, *, enforce_maker_checker: bool, lock: bool, is_reversal: bool, may_backdate: bool = True,
              value_ratio: dict[int, Decimal] | None = None):
    """Bước 3 đến 5 dùng chung cho xem trước và xác nhận. `state` là tồn và giá trị hiện có của các dòng tồn phiếu đụng tới."""
    ctx = _build_context(db, doc, lines, is_reversal, may_backdate)
    ctx.lock = lock
    issues = rules.check_doc_rules(db, ctx, actor_id, enforce_maker_checker=enforce_maker_checker)
    errors = [i for i in issues if i.level == BLOCK]
    warnings = [i for i in issues if i.level != BLOCK]
    names = _names(db, [leg.key for leg in legs], ctx)
    before = {key: Decimal(values[0]) for key, values in state.items()}
    ledger, views = [], []
    if not errors:
        refs = _ref_lines(db, lines)
        ref_extra = {}
        if refs and rules.REASON_SUPPLIER_RETURN == ctx.reason_code:
            from .po_price_sync import value_adjustments

            ref_extra = {i: total for i, (total, _) in value_adjustments(db, refs).items()}
        ledger, sim_errors, sim_warnings, views = _simulate(doc, legs, state, ctx, refs, names, ref_extra, value_ratio,
                                                            other_stock=_other_stock_hint(db, actor_id))
        errors += sim_errors
        warnings += sim_warnings
    if not errors:
        date_errors, date_warnings = _check_dates(db, doc, ledger, before, names, lock=lock)
        errors += date_errors
        warnings += date_warnings
    return ctx, ledger, errors, warnings, views


# ── Xem trước ────────────────────────────────────────────────────────────────────────────────────────

def preview_stock_doc(db: Session, doc: StockDoc, actor_id: int, *, may_backdate: bool = True,
                      lines: list[StockDocLine] | None = None) -> PostResult:
    """Tồn trước, tồn sau từng dòng, lỗi chặn và cảnh báo của một phiếu NHÁP. Không ghi gì, không khóa gì.

    `lines` (plan 261216 mục 7 điểm 1): xem trước một nhóm dòng của phiếu nhập ở kho vật lý, đã xếp ảo vào một kho con; trống là
    mọi dòng của phiếu."""
    if int(doc.status) != int(StockDocStatus.DRAFT):
        raise HTTPException(400, "Chỉ xem trước được phiếu nháp")
    if lines is None:
        lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
                 .order_by(StockDocLine.line_no, StockDocLine.id).all())
    plan = _transit_money(db, doc, lines, lock=False)
    legs = _build_legs(doc, lines, None, money_plan=plan)
    counted = _count_lines(doc, lines)
    keys = [leg.key for leg in legs] + [_line_key(doc, line) for line in counted]
    state = {key: [_dec(row.qty) if row else ZERO, _dec(row.value) if row else ZERO]
             for key, row in _read_balances(db, keys).items()}
    if counted:
        #  Chênh của dòng đếm tính lại theo sổ mới nhất, chỉ trong bộ nhớ: xem trước không ghi gì.
        diffs = _count_diffs(db, doc, counted, {key: values[0] for key, values in state.items()}, lock=False)
        legs = _build_legs(doc, lines, None, {line_id: qty for line_id, (_, qty) in diffs.items()}, plan)
        drift = _count_drift_warnings(counted, diffs, doc)
    else:
        drift = []
    #  bao-CR-810 (tài liệu Kho 03 mục 8.3): phiếu theo ĐMH điền giá ĐMH TRONG BỘ NHỚ như lúc xác nhận, để không cảnh báo
    #  luật 13 nhầm; không ghi gì (tắt tự đẩy, xong thì bỏ giá vừa điền).
    with db.no_autoflush:
        priced = po_receipt_sync.fill_receipt_prices(db, doc, lines)
        _, _, errors, warnings, views = _evaluate(db, doc, lines, legs, state, actor_id, enforce_maker_checker=True,
                                                  lock=False, is_reversal=False, may_backdate=may_backdate,
                                                  value_ratio=plan.value_ratio)
        serials = serial_posting.prepare(db, doc, lines, actor_id, lock=False)
    for line, _, _ in priced:
        db.expire(line, ["unit_cost", "amount"])
    warnings = drift + warnings + serials.warnings
    return PostResult(posted=False, doc=doc, errors=errors, warnings=warnings, lines=views)


# ── Xác nhận ─────────────────────────────────────────────────────────────────────────────────────────

def _write(db: Session, doc: StockDoc, ctx: DocContext, ledger: list[dict], balances: dict[BalanceKey, StockBalance],
           state: dict[BalanceKey, list], actor_id: int, now: datetime, is_reversal: bool) -> None:
    opening = ctx.reason_code == REASON_OPENING
    line_amounts: dict[int, Decimal] = {}
    line_expense: dict[int, Decimal] = {}
    for item in ledger:
        leg: Leg = item["leg"]
        key, line = leg.key, leg.line
        if item["expense"] is not None:
            line_expense[line.id] = item["expense"]
        line_amounts.setdefault(line.id, item["amount"])       # dòng chuyển: lấy lần đầu (bên giao)
        if item["qty"] == 0 and item["amount"] == 0:
            continue                                            # điều chỉnh giá trị mà hàng đã xuất hết: sổ kho không đổi
        db.add(StockLedger(
            doc_id=doc.id, doc_line_id=line.id, doc_type=int(doc.doc_type), reason_id=doc.reason_id, doc_date=doc.doc_date,
            posted_at=now, company_id=key.company_id, warehouse_id=key.warehouse_id, product_id=key.product_id,
            product_code=ctx.products[key.product_id].code if key.product_id in ctx.products else line.product_code,
            brand_id=key.brand_id, lot_id=key.lot_id, condition=key.condition, owner_type=key.owner_type, owner_id=key.owner_id,
            qty=item["qty"], unit_cost=item["unit_cost"], amount=item["amount"], is_transfer_leg=leg.is_transfer_leg,
            is_reversal=is_reversal, created_by=actor_id, updated_by=actor_id))
        row = balances[key]
        if not is_reversal and int(doc.doc_type) != _ADJUSTMENT:
            if item["qty"] > 0:
                seen = line.aged_from if opening and line.aged_from else doc.doc_date
                row.last_in_date = max(row.last_in_date, seen) if row.last_in_date else seen
            elif item["qty"] < 0 and not (leg.is_transfer_leg and doc.to_warehouse_id == doc.warehouse_id):
                row.last_out_date = max(row.last_out_date, doc.doc_date) if row.last_out_date else doc.doc_date
    for key, (qty, value) in state.items():
        row = balances[key]
        row.qty, row.value = qty, value
        if qty > 0:
            row.avg_cost = (value / qty).quantize(COST_STEP, rounding=ROUND_HALF_UP)
        row.updated_by = actor_id
    for line in ctx.lines:
        qty = abs(_dec(line.qty))
        if line.book_qty is not None and not qty and not is_reversal:
            line.amount = ZERO              # dòng đếm khớp sổ: không đổi tồn, không có tiền
            continue
        if int(doc.doc_type) == _ADJUSTMENT and not qty:
            #  Dòng chỉ đổi giá trị (và phiếu hủy của nó): giữ ĐÚNG DẤU phần vào giá trị tồn và phần đưa vào chi phí.
            expense = line_expense.get(line.id, ZERO)
            if is_reversal and line.ref_line_id:
                origin = db.query(StockDocLine.expense_amount).filter(StockDocLine.id == line.ref_line_id).scalar()
                expense -= _dec(origin)
            line.amount = line_amounts.get(line.id, ZERO)
            line.expense_amount = expense
            continue
        if line.id not in line_amounts:
            continue
        amount = abs(line_amounts[line.id])
        if int(doc.doc_type) in (_ISSUE, _TRANSFER) or is_reversal or (int(doc.doc_type) == _ADJUSTMENT and line.unit_cost is None):
            line.unit_cost = (amount / qty).quantize(COST_STEP, rounding=ROUND_HALF_UP) if qty else ZERO
        line.amount = amount


def _post_once(db: Session, doc_id: int, actor_id: int, acknowledged: bool, enforce_maker_checker: bool,
               may_backdate: bool = True, actual_qty: dict[int, tuple[Decimal | None, Decimal | None]] | None = None) -> PostResult:
    #  Bước 1: giành phiếu. Hai người bấm xác nhận cùng lúc thì người sau dừng ở đây.
    claimed = (db.query(StockDoc).filter(StockDoc.id == doc_id, StockDoc.status == int(StockDocStatus.DRAFT))
               .update({StockDoc.status: int(StockDocStatus.POSTED)}, synchronize_session=False))
    if claimed != 1:
        db.rollback()
        exists = db.query(StockDoc.id).filter(StockDoc.id == doc_id).first()
        raise HTTPException(404 if not exists else 409,
                            "Không tìm thấy phiếu kho" if not exists else "Phiếu không còn là nháp: đã được xác nhận hoặc hủy")
    #  Bước 2: đọc có khóa phiếu, dòng, dòng sổ gốc (nếu là phiếu hủy); rồi khóa các dòng tồn theo thứ tự cố định.
    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).with_for_update().populate_existing().one()
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).order_by(StockDocLine.line_no, StockDocLine.id)
             .with_for_update().populate_existing().all())
    original = _original_rows(db, doc, lock=True)
    is_reversal = original is not None
    on_doc = {line.id: _dec(line.qty) for line in lines} if actual_qty else {}
    if actual_qty:
        #  Ô *Thực xuất* (luật 37, G19): ghi TRONG hàm xác nhận, sau khi khóa dòng; bị chặn thì lùi cùng giao dịch.
        actual_errors = _actual_qty_issues(db, doc, lines, actual_qty)
        if actual_errors:
            db.rollback()
            return PostResult(posted=False, errors=actual_errors)
    #  phase-02 mục 5.5, 6: khóa đầu phiếu gửi rồi mới đếm phần còn lại của chuyến.
    plan = _transit_money(db, doc, lines, lock=True)
    legs = _build_legs(doc, lines, original, money_plan=plan)
    counted = _count_lines(doc, lines) if not is_reversal and doc.company_id else []
    product_codes = {ln.product_id: ln.product_code for ln in lines}
    lock_keys = [leg.key for leg in legs] + [_line_key(doc, line) for line in counted]
    balances = _lock_balances(db, lock_keys, actor_id, product_codes) if doc.company_id else {}
    state = {key: [_dec(row.qty), _dec(row.value)] for key, row in balances.items()}
    if counted:
        #  Kiểm kê: tồn sổ và chênh tính lại DƯỚI KHÓA, vì giữa lúc lưu nháp và lúc này có thể có phiếu khác đã ghi vào.
        #  Ghi luôn vào dòng phiếu (bị lùi cùng giao dịch nếu phiếu bị chặn) để phiếu đã xác nhận giữ đúng số đã dùng.
        diffs = _count_diffs(db, doc, counted, {key: values[0] for key, values in state.items()}, lock=True)
        drift = _count_drift_warnings(counted, diffs, doc)      # so với số đã lưu, nên tính TRƯỚC khi ghi đè dưới đây
        for line in counted:
            line.book_qty, line.qty = diffs[line.id]
        legs = _build_legs(doc, lines, original, money_plan=plan)
    else:
        drift = []
    if not doc.company_id:
        legs = []
    if not is_reversal:
        #  bao-CR-810 (tài liệu Kho 03 mục 6.3; D18, D19): phiếu theo ĐMH (mã 1, 2, 3) không mang giá lúc nháp, giá ĐMH điền ở đây;
        #  dòng nhập khác còn trống giá lấy giá mua gần nhất của mã, không có thì 0.
        po_receipt_sync.fill_receipt_prices(db, doc, lines)
    #  Sổ seri khóa SAU dòng tồn (thiết kế 08 mục 6.3); seri chỉ sinh cảnh báo. Hai phiếu cùng chèn một số mới thì làm lại.
    serials = serial_posting.SerialPlan()
    if not is_reversal and doc.company_id:
        try:
            serials = serial_posting.prepare(db, doc, lines, actor_id, lock=True, on_doc=on_doc)
        except IntegrityError:
            raise _Retry() from None
    #  Bước 3 đến 5.
    ctx, ledger, errors, warnings, views = _evaluate(db, doc, lines, legs, state, actor_id,
                                                     enforce_maker_checker=enforce_maker_checker, lock=True,
                                                     is_reversal=is_reversal, may_backdate=may_backdate,
                                                     value_ratio=plan.value_ratio)
    warnings = drift + warnings + serials.warnings
    if errors or (warnings and not acknowledged):
        db.rollback()
        return PostResult(posted=False, errors=errors, warnings=warnings, lines=views)
    #  Bước 4 (ghi) và bước 7.
    now = datetime.utcnow()
    _write(db, doc, ctx, ledger, balances, state, actor_id, now, is_reversal)
    try:
        db.flush()    # đẩy bảng tồn trước khi ghi số phiếu: lỗi ràng buộc tồn âm bắt riêng ở dưới
    except (IntegrityError, OperationalError) as exc:
        #  Lưới cuối: ràng buộc tồn và giá trị tồn không âm của bảng tồn (MySQL và SQLite báo hai loại lỗi khác nhau).
        db.rollback()
        if "ck_tab_stock_balance" in str(exc):
            return PostResult(posted=False, errors=[Issue(7, BLOCK, "Phiếu làm tồn hoặc giá trị tồn âm, xem trước lại")])
        raise
    if is_reversal:
        warnings = warnings + serial_posting.revert(db, doc, lines, actor_id)
    else:
        serial_posting.apply(db, doc, serials, actor_id)
    #  bao-CR-810 (tài liệu Kho 03 mục 8.3): phiếu mã 1, 2 (kể cả phiếu hủy của chúng) cộng, trừ số nhận của ĐMH TRONG CÙNG giao
    #  dịch. Dòng tồn đã khóa ở trên, đơn khóa sau. Lỗi khóa của MySQL thì làm lại cả lần xác nhận.
    try:
        po_receipt_sync.apply_doc_to_po(db, doc, lines, actor_id, is_reversal=is_reversal)
    except OperationalError as exc:
        if po_receipt_sync.is_lock_error(exc):
            raise _Retry() from None
        raise
    doc.doc_no = doc.code
    doc.posted_at, doc.posted_by, doc.updated_by = now, actor_id, actor_id
    db.flush()
    return PostResult(posted=True, doc=doc, warnings=warnings, lines=views)


def post_stock_doc(db: Session, doc_id: int, actor_id: int, *, acknowledged: bool = False,
                   enforce_maker_checker: bool = True, may_backdate: bool = True, retry: bool = True,
                   actual_qty: dict[int, tuple[Decimal | None, Decimal | None]] | None = None) -> PostResult:
    """Xác nhận một phiếu nháp: ghi sổ kho, cập nhật tồn, cấp số chính thức. KHÔNG tự commit.

    Trả `posted=False` kèm danh sách lỗi chặn, hoặc kèm cảnh báo khi chưa có cờ `acknowledged` (đã đọc cảnh báo); khi đó giao
    dịch đã bị lùi, phiếu vẫn là nháp, không dòng sổ nào được ghi.

    `retry=False` cho nơi lập phiếu và xác nhận trong CÙNG giao dịch (phiếu nháp chưa commit): gặp hai người cùng tạo một dòng tồn
    thì lùi giao dịch (phiếu nháp mất theo) rồi ném `ConcurrentWrite` để nơi gọi lập lại từ đầu, không thử lại trên phiếu đã mất.

    `actual_qty` (id dòng -> (qty, entry_qty)): ô *Thực xuất* của hộp xác nhận (luật 37); giao diện gửi lại ở lần bấm sau cảnh báo (G19).
    """
    for attempt in range(_RETRIES):
        try:
            return _post_once(db, doc_id, actor_id, acknowledged, enforce_maker_checker, may_backdate, actual_qty)
        except (_Retry, OperationalError) as exc:
            if isinstance(exc, OperationalError):
                check_lock_error(db, exc)
            db.rollback()
            if not retry:
                raise ConcurrentWrite() from None
            if attempt == _RETRIES - 1:
                raise HTTPException(409, BUSY) from None
    raise AssertionError("không tới được đây")


# ── Hủy phiếu (mục 6.4) ──────────────────────────────────────────────────────────────────────────────

_COPY_DOC_FIELDS = ("doc_type", "reason_id", "company_id", "warehouse_id", "to_warehouse_id", "partner_id", "source_type",
                    "source_id", "source_code", "counter_company_id", "dest_warehouse_id", "po_sync_mode", "transfer_kind")
_COPY_LINE_FIELDS = ("line_no", "product_id", "product_code", "brand_id", "condition", "lot_id", "owner_type", "owner_id",
                     "to_brand_id", "to_condition", "to_lot_id", "qty", "unit_id", "source_line_id", "reservation_id")


def _receipt_cancel_hint(db: Session, origin_id: int, origin_label: str) -> str:
    """L5 chạy thử 14/12: hủy phiếu nhập mà hàng đã đi: nêu các phiếu đã lấy hàng ra từ đúng dòng tồn của phiếu nhập sau khi nhập
    (chưa hủy), không thì nêu kho đang thiếu."""
    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == origin_id).all()
    warehouse_id = db.query(StockDoc.warehouse_id).filter(StockDoc.id == origin_id).scalar()
    start = db.query(func.max(StockLedger.id)).filter(StockLedger.doc_id == origin_id).scalar() or 0
    conds = [and_(StockLedger.warehouse_id == warehouse_id,
                  StockLedger.product_id == ln.product_id,
                  (StockLedger.brand_id == ln.brand_id) if ln.brand_id else StockLedger.brand_id.is_(None),
                  StockLedger.condition == int(ln.condition or 1),
                  (StockLedger.lot_id == ln.lot_id) if ln.lot_id else StockLedger.lot_id.is_(None),
                  StockLedger.owner_type == int(ln.owner_type or 1), StockLedger.owner_id == int(ln.owner_id or 0))
             for ln in lines if _dec(ln.qty) > 0]
    takers = []
    if conds:
        takers = [n or c for (n, c) in db.query(StockDoc.doc_no, StockDoc.code)
                  .join(StockLedger, StockLedger.doc_id == StockDoc.id)
                  .filter(StockLedger.id > start, StockLedger.qty < 0, or_(*conds),
                          StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None))
                  .group_by(StockDoc.id, StockDoc.doc_no, StockDoc.code).order_by(StockDoc.id).limit(6).all()]
    if takers:
        shown = ", ".join(takers[:5]) + (" ..." if len(takers) > 5 else "")
        return (f"Không hủy được phiếu nhập {origin_label}: hàng của phiếu đã chuyển hoặc xuất ở {shown}; hủy các phiếu đó trước "
                "rồi hủy phiếu nhập")
    where = warehouse_labels(db, [warehouse_id]).get(warehouse_id, "kho nhập")
    return f"Không hủy được phiếu nhập {origin_label}: {where} không còn đủ hàng của phiếu; đưa hàng về đủ rồi hủy"


def _transit_cancel_block(db: Session, origin: StockDoc) -> str | None:
    """Chặn hủy của chuyển hai bước (phase-02 mục 9), chạy SAU câu giành phiếu và khóa đầu phiếu gửi:
    - phiếu gửi còn phiếu nhận, phiếu hao hụt hoặc phiếu điều chỉnh giá trị đang hiệu lực trỏ về nó;
    - phiếu điều chỉnh giá trị trỏ dòng gửi mà chuyến đã nhận hoặc hao hụt SAU nó (N-j: phần vào tồn đã đi theo hàng);
    - phiếu nhận, phiếu hao hụt: chỉ khóa đầu phiếu gửi (xếp hàng với đường nhận)."""
    from .transit_service import followup_docs, is_send_doc, lock_send_doc, value_adjustment_docs

    def codes(docs):
        shown = [d.doc_no or d.code for d in docs[:5]]
        return ", ".join(shown) + (" ..." if len(docs) > 5 else "")

    if is_send_doc(origin):
        lock_send_doc(db, origin.id)
        followups = followup_docs(db, origin, lock=True)
        if followups:
            return f"Phiếu gửi đã có phiếu nhận {codes(followups)}; hủy các phiếu nhận trước"
        adjustments = value_adjustment_docs(db, origin, lock=True)
        if adjustments:
            return f"Phiếu gửi đã có điều chỉnh giá trị {codes(adjustments)}; hủy phiếu điều chỉnh trước"
        return None
    if doc_service.is_receive_made(db, origin):
        lock_send_doc(db, origin.source_id)
        return None
    if int(origin.doc_type) != _ADJUSTMENT:
        return None
    ref_ids = [r for (r,) in db.query(StockDocLine.ref_line_id).filter(StockDocLine.doc_id == origin.id,
                                                                       StockDocLine.ref_line_id.isnot(None)).all()]
    send_ids = sorted({d for (d,) in db.query(StockDocLine.doc_id).filter(StockDocLine.id.in_(ref_ids)).all()}) if ref_ids else []
    last_row = db.query(func.max(StockLedger.id)).filter(StockLedger.doc_id == origin.id).scalar()
    for send_id in send_ids:
        send = lock_send_doc(db, send_id)
        if not is_send_doc(send) or last_row is None:
            continue
        later = [d for d in followup_docs(db, send, lock=True)
                 if (db.query(func.min(StockLedger.id)).filter(StockLedger.doc_id == d.id).with_for_update(read=True)
                     .scalar() or 0) > last_row]
        if later:
            return (f"Chuyến {send.doc_no or send.code} đã nhận hàng sau điều chỉnh {origin.doc_no or origin.code} "
                    f"({codes(later)}); hủy các phiếu nhận trước")
    return None


SAME_CANCELLER = "Người hủy phiếu phải khác người lập phiếu"


def four_eyes_cancel_error(db: Session, doc: StockDoc, actor_id: int) -> str | None:
    """Luật 4 mắt của hủy phiếu: công tắc `distinct_confirmer_required` bật thì người hủy phải khác người lập. Miễn: phiếu
    máy sinh, phiếu do màn thủ kho lập (mã 2, thủ kho tự hủy được lần nhận mình ghi, tài liệu Kho 03 mục 5.2), phiếu do nút
    *Nhận hàng* lập (phase-02 mục 7.1). Dùng chung cho đường hủy và nút *Hủy phiếu*. None = không chặn."""
    if (doc.created_by and doc.created_by == actor_id and not doc.is_auto
            and int(doc.po_sync_mode or 0) != int(PoSyncMode.RECEIVING) and rules.distinct_confirmer_required()
            and not doc_service.is_receive_made(db, doc)):
        return SAME_CANCELLER
    return None


def _cancel_once(db: Session, doc_id: int, actor_id: int, reason_text: str, on_date: date | None, allow_auto: bool,
                 cascade_group: bool = True) -> PostResult:
    claimed = (db.query(StockDoc).filter(StockDoc.id == doc_id, StockDoc.status == int(StockDocStatus.POSTED),
                                         StockDoc.reverses_doc_id.is_(None))
               .update({StockDoc.status: int(StockDocStatus.CANCELLED)}, synchronize_session=False))
    if claimed != 1:
        db.rollback()
        origin = db.query(StockDoc).filter(StockDoc.id == doc_id).first()
        if origin is None:
            raise HTTPException(404, "Không tìm thấy phiếu kho")
        if origin.reverses_doc_id:
            raise HTTPException(400, "Phiếu hủy không hủy được; muốn làm lại thì lập phiếu mới")
        raise HTTPException(400, "Chỉ hủy được phiếu đã xác nhận và chưa bị hủy")
    origin = db.query(StockDoc).filter(StockDoc.id == doc_id).with_for_update().populate_existing().one()
    if not allow_auto:
        from .rules import production_chain_block

        chain = production_chain_block(db, origin)      # phiếu nhận của phiếu gửi do Sản xuất sinh (A1 28/12)
        if chain:
            db.rollback()
            raise HTTPException(400, chain)
    if origin.is_auto and not allow_auto:
        db.rollback()
        raise HTTPException(400, "Phiếu do hệ thống sinh từ chứng từ khác, không hủy ở đây; đổi ở chứng từ gốc")
    why = four_eyes_cancel_error(db, origin, actor_id)
    if why:
        db.rollback()
        raise HTTPException(400, why)
    why = _transit_cancel_block(db, origin)
    if why:
        db.rollback()
        raise HTTPException(400, why)
    group_warnings: list[Issue] = []
    if cascade_group and int(origin.doc_type) == int(StockDocType.RECEIPT):
        #  Plan 261216 mục 7 điểm 7: phiếu nhập tách theo kho con hủy CẢ NHÓM trong cùng giao dịch (mọi lối hủy đi qua đây). Một
        #  phiếu không hủy được thì cả giao dịch lùi, cả nhóm giữ nguyên.
        from .receipt_split_service import posted_group_member_ids

        label = origin.doc_no or origin.code
        #  Cảnh báo của phiếu con (seri đã đi tiếp) trả chung với phiếu được bấm (rà cụm 8, V5).
        for member_id in posted_group_member_ids(db, origin):
            result = _cancel_once(db, member_id, actor_id, f"Hủy cả nhóm theo phiếu {label}: {reason_text}"[:255], on_date,
                                  allow_auto, cascade_group=False)
            if not result.posted:
                return result
            group_warnings += result.warnings
    if int(origin.doc_type) == int(StockDocType.RECEIPT):
        #  bao-CR-810 D19: hủy phiếu nhập thì hủy luôn các phiếu điều chỉnh giá trị máy lập theo giá ĐMH trỏ vào nó, cùng giao
        #  dịch, mới nhất trước. Một phiếu không hủy được thì cả giao dịch lùi, phiếu nhập giữ nguyên.
        from .po_price_sync import auto_adjustment_ids

        for adjust_id in auto_adjustment_ids(db, origin.id):
            result = _cancel_once(db, adjust_id, actor_id, f"Hủy theo phiếu nhập {origin.doc_no or origin.code}", None, True)
            if not result.posted:
                return result
    today = vn_today()
    reversal = StockDoc(**{name: getattr(origin, name) for name in _COPY_DOC_FIELDS},
                        code=doc_service.placeholder_code(), status=int(StockDocStatus.DRAFT),
                        doc_date=on_date or today, reverses_doc_id=origin.id, is_auto=origin.is_auto,
                        note=f"Hủy phiếu {origin.doc_no or origin.code}: {reason_text}"[:500],
                        created_by=actor_id, updated_by=actor_id)
    db.add(reversal)
    db.flush()
    doc_service.assign_doc_code(reversal)
    for line in db.query(StockDocLine).filter(StockDocLine.doc_id == origin.id).order_by(StockDocLine.line_no).all():
        db.add(StockDocLine(doc_id=reversal.id, **{name: getattr(line, name) for name in _COPY_LINE_FIELDS},
                            ref_line_id=line.id, created_by=actor_id, updated_by=actor_id))
    db.flush()
    serial_posting.copy_links_for_reversal(db, reversal.id, actor_id)
    origin_id, origin_label, origin_type = origin.id, origin.doc_no or origin.code, int(origin.doc_type)
    result = _post_once(db, reversal.id, actor_id, True, False)
    if not result.posted:
        #  `_post_once` đã lùi cả giao dịch: phiếu gốc vẫn là đã xác nhận.
        if origin_type == int(StockDocType.RECEIPT) and any(i.message.startswith("Không đủ tồn") for i in result.errors):
            result.errors.insert(0, Issue(7, BLOCK, _receipt_cancel_hint(db, origin_id, origin_label)))
        return result
    origin.updated_by = actor_id
    db.flush()
    result.warnings = result.warnings + group_warnings
    return result


def cancel_stock_doc(db: Session, doc_id: int, actor_id: int, reason_text: str, on_date: date | None = None, *,
                     allow_auto: bool = False, retry: bool = True) -> PostResult:
    """Hủy một phiếu đã xác nhận: lập phiếu hủy ngược lại và xác nhận ngay; phiếu gốc chuyển *đã hủy*. KHÔNG tự commit.

    `on_date` trống là lấy ngày hủy. Tồn sẽ âm (hàng đã xuất đi), tháng đã chốt... thì bị chặn như mọi phiếu khác; khi đó giao
    dịch bị lùi và phiếu gốc giữ nguyên.

    `retry=False` (cùng nghĩa với `post_stock_doc`) cho nơi gọi hủy trong một giao dịch đã ghi những bước khác (đồng bộ lần
    nhập của Sản xuất): gặp hai người cùng ghi thì lùi giao dịch rồi ném `ConcurrentWrite` để nơi gọi làm lại TỪ ĐẦU. Tự
    thử lại ở đây thì lần lùi đã cuốn mất các bước trước mà nơi gọi không biết (Agent 6 bắt 28/12: sổ kho lệch với đơn).
    """
    reason_text = (reason_text or "").strip()
    if not reason_text:
        raise HTTPException(400, "Hủy phiếu phải ghi lý do")
    for attempt in range(_RETRIES):
        try:
            return _cancel_once(db, doc_id, actor_id, reason_text, on_date, allow_auto)
        except (_Retry, OperationalError) as exc:
            if isinstance(exc, OperationalError):
                check_lock_error(db, exc)
            db.rollback()
            if not retry:
                raise ConcurrentWrite() from None
            if attempt == _RETRIES - 1:
                raise HTTPException(409, BUSY) from None
    raise AssertionError("không tới được đây")


def max_ledger_id(db: Session) -> int:
    return int(db.query(func.max(StockLedger.id)).scalar() or 0)
