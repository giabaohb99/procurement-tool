"""Giá ĐMH đổi thì sổ kho tự cập nhật (bao-CR-810 D19, `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md` dòng D19).

Giai đoạn đầu không ai sửa giá trên phiếu kho; giá trị hàng nhập theo ĐMH lấy theo giá dòng ĐMH. Khi giá dòng ĐMH đổi (nút *Sửa giá*,
*Lưu* đơn đổi giá dòng đã nhận, *Điều chỉnh giá*), máy lập ngầm một phiếu điều chỉnh chỉ đổi giá trị (`is_auto`, loại *Điều chỉnh
giá trị*, mỗi dòng `qty = 0` trỏ dòng nhập gốc, `amount` là phần chênh) cho từng phiếu nhập theo ĐMH đã xác nhận, chưa hủy, rồi
xác nhận ngay.

Chia phần chênh (A1 chốt 14/12/2026, bản rà D18/D19 vòng 2 C3 + N1; chủ dự án chốt lại mục 1, 2 ngày 15/12/2026, hướng B):
1. Phần còn tồn = phần chênh × tỷ lệ còn lại của dòng tồn của CHÍNH phiếu nhập (cùng kho, thương hiệu, tình trạng, lô với dòng
   nhập): số còn = số nhập × min(1, tồn hiện tại của dòng tồn / tổng số nhập của MỌI dòng nhập theo ĐMH, của MỌI ĐMH, vào cùng
   dòng tồn đó). Giao nhiều lần, một phiếu hai dòng, hay hai ĐMH khác nhau cùng vào một dòng tồn thì các lần chia nhau hàng còn lại
   theo số nhập, không lần nào coi trọn dòng tồn là của mình (bản rà vòng 6 C1, vòng 7 C1). Phiếu nhập giá tay không tính vào tổng.
   Phần còn lại (hàng đã xuất, đã chuyển đi) vào chi phí.
2. Phần còn tồn chia theo số lượng trong các dòng tồn đó. Dòng tồn khác cùng mã cùng công ty (hàng ngoài ĐMH ở kho khác, hàng đã
   chuyển sang kho khác) KHÔNG đổi giá trị. Không lần theo từng phiếu chuyển (để sau).
3. Giá giảm: mỗi dòng tồn chỉ giảm tới hết giá trị đang có (không âm); phần vượt vào chi phí.
4. Bất biến: vào tồn + vào chi phí = phần chênh (= (giá mới − giá cũ) × số nhập khi chưa có phiếu tay).
5. Mỗi lần chia phần chênh CỦA LẦN NÀY theo dòng tồn đang có (thuật toán vòng 3; A1 chọn hướng 2 sau bản rà vòng 4 C5, 14/12/2026).
   Phần bị kẹp ở bước 3 ghi riêng ở khóa của chính dòng bị kẹp (ghi chú `posting_service.PO_CLAMP_NOTE`, vào chi phí). Lần tăng sau,
   phần dương chia cho một dòng còn hàng trước hết **hoàn** phần bị kẹp còn treo của dòng đó (đưa lại vào chi phí, cũng ghi chú kẹp),
   chỉ phần dư mới vào giá trị dòng. Phần kẹp còn treo tính theo (ĐMH, dòng tồn): đi lại mọi dòng kẹp và dòng hoàn của
   ĐMH đó ở khóa đó theo thứ tự ghi, không cho xuống dưới 0 (dòng hoàn mồ côi khi phiếu nhập đã kẹp bị hủy thì bỏ qua); mọi dòng nhập
   của ĐMH tăng vào dòng tồn đó đều hoàn nó trước (bản rà vòng 7 C2, vòng 8 C1 + C2). ĐMH khác không đụng phần kẹp này. Sửa giá A → B → A khi tồn không đổi thì mọi dòng tồn và chi phí về như cũ (bản rà vòng 3 N6).
   Hàng ra giữa hai lần sửa giá thì phần đã ghi đi theo hàng; lần sau chỉ chia trên phần còn lại (bản rà vòng 4 C5). Phần kẹp ghi
   trước 15/12 ở dòng tồn khác nay không còn được chia nên không hoàn nữa. Phần kẹp gắn
   theo KHÓA dòng tồn (kho, thương hiệu, tình trạng, lô), không theo lượt hàng: chỉ bỏ qua khi lúc tăng giá dòng đó không còn hàng.
   Dòng hết hàng rồi nhập lại hàng khác cùng khóa thì phần kẹp cũ vẫn treo và được hoàn khi dòng nhận phần chia dương (bản rà vòng 5
   N19: số ra gần đúng hơn, không làm dòng âm).
6. GH1, giới hạn đã biết của hướng B (bản rà vòng 6 N1, vòng 9; để hướng C *lần theo từng phiếu* xử lý): hàng đi rồi về cùng
   dòng tồn thì giá trị không về đúng giá ĐMH. Ca hủy phiếu xuất lập trước lần sửa giá: ĐMH 100 cái giá 1.000, xuất 50, sửa 1.200
   (HL 50 cái = 60.000, 10.000 vào chi phí), hủy phiếu xuất (50 cái về theo giá lúc xuất): HL 100 cái = 110.000, đúng ra 120.000;
   sửa về 1.000: HL 90.000, chi phí còn +10.000. Ca chuyển đi rồi chuyển về: Ví dụ 60 cái giá 1.000 ở HL; chuyển hết sang BS; sửa giá 1.200 (12.000 vào chi phí
   vì hàng đã đi); chuyển 60 cái về HL (60.000); sửa về 1.000: HL 60 cái còn 48.000 (800 / cái), chi phí +12.000. Ca nặng: lúc hàng
   ở BS sửa 2.000, chuyển về, sửa 0 rồi về 1.000 thì HL 60 cái còn 0 đồng. Bất biến, không âm, sổ khớp vẫn giữ.
7. Giới hạn đã biết khác (bản rà vòng 8 N2, vòng 9; A1 quyết không sửa đợt này, để hướng C; đều hiếm, bất biến, không âm, sổ
   khớp vẫn giữ). Bộ dựng chung: ĐMH A 60 + ĐMH B 40 cùng HL, tặng 200 giá 0, xuất 150 (HL 150 cái = 50.000).
   GH2: ĐMH đã bị kẹp, sau đó dòng tồn có hàng mới vào (nên
   có giá trị), rồi chính ĐMH đó sửa giá lên rồi xuống: lần lên hoàn phần kẹp vào chi phí, lần xuống không kẹp lại vì dòng còn giá
   trị nên trừ thẳng vào dòng. Bộ dựng chung; A sửa 0 (kẹp 10.000); nhập tay 50 cái giá 1.000 (HL 200 cái = 50.000); A sửa 500
   rồi về 0: HL còn 40.000, đúng ra 50.000.
   GH3: hai ĐMH cùng dòng tồn cùng bị kẹp rồi một ĐMH tăng lại thì số giữa chừng phụ thuộc đường đi. Bộ dựng chung; A sửa 0 (kẹp
   10.000), B sửa 0 (kẹp 40.000), A về 1.000: HL 50.000 trong lúc B vẫn giá 0 (chỉ B sửa 0 thì HL 10.000). B về 1.000 thì HL về đúng.
   GH4: hủy phiếu nhập đã kẹp mà phần kẹp của nó đã được phiếu nhập khác cùng ĐMH hoàn: dòng hoàn mồ côi bỏ qua, phần đã hoàn nằm
   lại ở chi phí. Một ĐMH hai phiếu 60 + 40 cùng HL, tặng 200, xuất 150; sửa 0, sửa 500, hủy phiếu 2, sửa 1.000: HL 110 cái =
   30.000, tổng ĐMH (-20.000, +20.000); hủy phiếu 2 ngay ở giá 1.000 thì HL 36.666,67. Đi một vòng sau đó vẫn về 30.000.
   GH5: hủy phiếu nhập rút hàng theo giá bình quân, nên mang theo một phần tiền sửa giá của ĐMH khác cùng dòng tồn: bộ dựng chung,
   A sửa 0, B sửa 1.100, hủy phiếu nhập A: HL 90 cái = 32.400 (không phải 30.000). Không thuộc riêng D19.
   GH6 (đã đóng bằng N1 vòng 9): hai người sửa giá CÙNG một ĐMH có hai phiếu nhập cùng dòng tồn, hoặc một phiếu nhập theo ĐMH xác
   nhận vào cùng dòng tồn đúng lúc. Mọi lối ghi vào dòng tồn đó đều giữ khóa dòng tồn tới lúc commit, mà phiếu ngầm khóa dòng tồn
   trước mọi câu đọc thường, nên phần kẹp và tổng số nhập đọc được là số sau lần ghi kia.
Mỗi phiếu nhập một phiếu ngầm, ở kho của phiếu nhập (dòng vào tồn, dòng kẹp và dòng chi phí `posting_service.PO_EXPENSE_NOTE`). Dòng
sổ cũ không sửa.

Phần chênh = giá trị theo giá ĐMH hiện tại − (giá trị lúc nhập + các phiếu NGẦM theo ĐMH đã xác nhận trỏ vào dòng đó). Phiếu điều
chỉnh người lập tay không tính vào và không bị máy bù lại. Chênh dưới 1 đồng thì bỏ qua (lệch do làm tròn). Tính lại từ đầu mỗi lần
nên gọi bao nhiêu lần cũng đúng; khóa phiếu nhập rồi khóa ghi các dòng tồn của mã ở kho của phiếu nhập theo CÙNG thứ tự khóa với hàm xác nhận phiếu
(`BalanceKey.order`, bản rà vòng 3 N7) trước khi tính; kẹt khóa thì như ghi cùng lúc (`ConcurrentWrite`), thử lại.

Móc ở `po_receipt_sync.sync_po` và cuối các hàm sửa giá của ĐMH, SAU commit của ĐMH; tự commit từng phiếu, nuốt mọi lỗi: không bao
giờ chặn việc của Thu mua. Phiếu ngầm của một phiếu nhập không ghi được thì bỏ qua phiếu đó, các phiếu nhập khác của ĐMH vẫn ghi
(L2a; vòng `skip` theo kho giữ lại phòng khi về sau một phiếu nhập có phiếu ngầm ở nhiều kho); lần lưu đơn sau tính lại phần còn
thiếu. Mỗi lần không ghi được: log `app.stock.po_price_sync` mức warning + một dòng nhật ký `stock_sync_failed` vào chính ĐMH (L2b,
A1 chọn A); nơi gọi trong cùng yêu cầu dùng `failed_since` để nối câu báo cho người bấm.
"""
import logging
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType, StockOwner, StockSourceType
from app.core.vn_time import vn_today

from .model import StockBalance, StockDoc, StockDocLine, StockReason

logger = logging.getLogger("app.stock.po_price_sync")

ZERO = Decimal("0")
CENT = Decimal("0.01")
ONE = Decimal("1")
REASON_VALUE = "DC_GIA_TRI"
#  Chữ cũ của `posting_service.PO_CLAMP_NOTE` (14/12/2026, trước khi đổi câu cho đúng cả lần hoàn): phiếu ngầm đã ghi bằng chữ này
#  vẫn tính là phần kẹp.
_CLAMP_NOTE_BEFORE_1512 = "Phần giảm vượt giá trị dòng tồn: vào chi phí"


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def value_adjustments(db: Session, line_ids, *, auto_only: bool = False) -> dict[int, tuple[Decimal, datetime | None]]:
    """Tổng phần chênh đã xác nhận (vào tồn + vào chi phí) của các phiếu điều chỉnh giá trị trỏ vào từng dòng nhập, kèm lúc máy cập
    nhật theo ĐMH gần nhất (chỉ phiếu ngầm). Phiếu điều chỉnh đã hủy không tính. `auto_only`: chỉ phiếu ngầm theo ĐMH."""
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
        by_po = bool(is_auto) and int(source_type or 0) == int(StockSourceType.PURCHASE_ORDER)
        if auto_only and not by_po:
            continue
        total, last = out.get(ref, (ZERO, None))
        if by_po and posted_at is not None and (last is None or posted_at > last):
            last = posted_at
        out[ref] = (total + _dec(amount) + _dec(expense), last)
    return out


def base_amount(doc: StockDoc, line: StockDocLine, doc_lines: list[StockDocLine]) -> Decimal:
    """Giá trị hàng của dòng nhập lúc xác nhận, KHÔNG gồm phần chi phí kèm lần nhập (cùng công thức hàm xác nhận).

    Dòng gõ theo đơn vị giao dịch giữ tổng tiền chứng từ: không nhân lại từ đơn giá đã làm tròn 4 số lẻ (bản rà D18/D19 lỗi nhỏ 1).
    Có chi phí kèm tính vào tồn thì bỏ phần chi phí kèm theo tỷ lệ giá trị như lúc chia (`doc_lines`: mọi dòng của phiếu nhập)."""
    if line.entry_qty is None or line.amount is None:
        return _money(_dec(line.qty) * _dec(line.unit_cost))
    extra = _dec(doc.extra_cost)
    if extra <= 0 or not doc.extra_cost_in_stock:
        return _dec(line.amount)
    total = sum((_dec(ln.amount) for ln in doc_lines if int(ln.owner_type or 1) == int(StockOwner.OWN) and _dec(ln.qty) > 0),
                ZERO)
    if total <= extra:
        #  Mọi dòng giá 0 lúc nhập: `_extra_cost_shares` chia chi phí kèm theo số lượng, giá trị hàng là 0 (bản rà vòng 2 N4).
        return ZERO
    return _money(_dec(line.amount) * (total - extra) / total)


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


def _build_row_key(row) -> tuple:
    """Khóa so một dòng tồn với dòng phiếu ngầm đã ghi (kho, thương hiệu, tình trạng, lô; cùng công ty, hàng của mình)."""
    return (row.warehouse_id, row.brand_id, int(row.condition or 1), row.lot_id)


def _lock_on_hand(db: Session, keys) -> dict[int, list[StockBalance]]:
    """Khóa ghi các dòng tồn theo khóa `keys` (`posting_service.BalanceKey`), theo `BalanceKey.order` như
    `posting_service._lock_balances` (bản rà vòng 3 N7). Mỗi dòng tìm THẲNG bằng câu đọc có khóa theo khóa của nó, không có câu đọc
    thường nào trước đó (bản rà vòng 9 N1: câu tìm id bằng đọc thường lập ảnh chụp REPEATABLE READ trước khi khóa). Không tạo dòng
    thiếu; dòng không có hoặc đã hết hàng thì bỏ. Trả mã -> các dòng còn hàng. Kẹt khóa: `ConcurrentWrite`."""
    from sqlalchemy.exc import OperationalError

    from .po_receipt_sync import is_lock_error
    from .posting_service import BalanceKey, ConcurrentWrite

    out: dict[int, list[StockBalance]] = {}
    try:
        for key in sorted(set(keys), key=BalanceKey.order):
            row = db.query(StockBalance).filter(*key.filters(StockBalance)).with_for_update().populate_existing().first()
            if row is not None and _dec(row.qty) > 0:
                out.setdefault(row.product_id, []).append(row)
    except OperationalError as exc:
        if is_lock_error(exc):
            db.rollback()
            raise ConcurrentWrite() from None
        raise
    return out


def _sum_clamped_by_key(db: Session, po_id: int, company_id: int, warehouse_ids: set[int], keep_id: int,
                        product_ids: set[int]) -> dict[int, dict[tuple, Decimal]]:
    """Mã -> khóa dòng tồn -> phần bị kẹp còn treo (số dương) của ĐMH `po_id` ở kho này: đi lại mọi dòng ghi chú kẹp (kẹp ghi âm,
    hoàn ghi dương) của các phiếu NGẦM theo ĐMH đó đã xác nhận, chưa hủy, theo thứ tự ghi, không cho xuống dưới 0.

    Theo (ĐMH, khóa), không gộp qua ĐMH khác: ĐMH không gây kẹp đi một vòng giá thì dòng tồn phải về như cũ (bản rà vòng 8 C1).
    Không cho xuống dưới 0: hủy phiếu nhập đã kẹp thì dòng kẹp hủy theo, dòng hoàn do dòng nhập khác ghi còn lại (mồ côi); cộng ròng
    thì phần dương đó bù mất lần kẹp sau (bản rà vòng 8 C2). Các dòng nhập của cùng ĐMH vẫn dùng chung (bản rà vòng 7 C2).

    `warehouse_ids`: tập ngăn đã gộp của kho phiếu nhập (`warehouse_tree.merged_sub_ids`, plan 261216 rút gọn kho con mục 3.9);
    khóa gộp về ngăn giữ `keep_id` vì hàng của ngăn thừa đã dời sang đó."""
    from .posting_service import PO_CLAMP_NOTE

    if not product_ids:
        return {}
    rows = (db.query(StockDocLine.product_id, StockDoc.warehouse_id, StockDocLine.brand_id, StockDocLine.condition,
                     StockDocLine.lot_id, StockDocLine.amount, StockDocLine.expense_amount)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.source_id == po_id, StockDoc.company_id == company_id, StockDoc.warehouse_id.in_(warehouse_ids),
                    StockDocLine.product_id.in_(product_ids), StockDocLine.qty == 0,
                    StockDocLine.note.in_((PO_CLAMP_NOTE, _CLAMP_NOTE_BEFORE_1512)),
                    StockDoc.doc_type == int(StockDocType.ADJUSTMENT), StockDoc.status == int(StockDocStatus.POSTED),
                    StockDoc.reverses_doc_id.is_(None), StockDoc.is_auto.is_(True),
                    StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER))
            .order_by(StockDocLine.id).all())
    pending: dict[int, dict[tuple, Decimal]] = {}
    for product_id, wh_id, brand_id, condition, lot_id, amount, expense in rows:
        bucket = pending.setdefault(product_id, {})
        key = (keep_id if wh_id in warehouse_ids else wh_id, brand_id, int(condition or 1), lot_id)
        bucket[key] = max(ZERO, bucket.get(key, ZERO) - _dec(amount) - _dec(expense))
    return {pid: {key: v for key, v in bucket.items() if v > 0} for pid, bucket in pending.items()}


def _sum_receipt_qty_by_key(db: Session, company_id: int, warehouse_ids: set[int], keep_id: int,
                            product_ids: set[int]) -> dict[tuple, Decimal]:
    """Tổng số nhập theo khóa dòng tồn (công ty, kho, mã, thương hiệu, tình trạng, lô) của MỌI dòng nhập có giá theo ĐMH, của MỌI ĐMH
    (phiếu nhập đã xác nhận, chưa hủy, `po_sync_mode` có giá theo ĐMH; hàng của mình). Để các lần nhận cùng vào một dòng tồn chia
    nhau hàng còn lại (bản rà vòng 6 C1, vòng 7 C1). Phiếu nhập giá tay không tính. Lọc theo tập ngăn đã gộp `warehouse_ids`, khóa
    gộp về ngăn giữ `keep_id` (plan 261216 rút gọn kho con mục 3.9)."""
    from .po_receipt_sync import _PRICED_MODES

    if not product_ids:
        return {}
    rows = (db.query(StockDocLine.product_id, StockDocLine.brand_id, StockDocLine.condition, StockDocLine.lot_id,
                     StockDocLine.qty)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.company_id == company_id, StockDoc.warehouse_id.in_(warehouse_ids),
                    StockDocLine.product_id.in_(product_ids), StockDocLine.source_line_id.isnot(None),
                    StockDocLine.owner_type == int(StockOwner.OWN), StockDocLine.qty > 0,
                    StockDoc.doc_type == int(StockDocType.RECEIPT), StockDoc.status == int(StockDocStatus.POSTED),
                    StockDoc.reverses_doc_id.is_(None), StockDoc.po_sync_mode.in_(_PRICED_MODES)).all())
    out: dict[tuple, Decimal] = {}
    for product_id, brand_id, condition, lot_id, qty in rows:
        key = (company_id, keep_id, product_id, brand_id, int(condition or 1), lot_id)
        out[key] = out.get(key, ZERO) + _dec(qty)
    return out


def _receipt_key(doc: StockDoc, line: StockDocLine, keep_id: int) -> tuple:
    return (doc.company_id, keep_id, line.product_id, line.brand_id, int(line.condition or 1), line.lot_id)


def _is_own_row(row: StockBalance, line: StockDocLine, merged: set[int]) -> bool:
    """Dòng tồn mà chính dòng nhập đã vào (cùng thương hiệu, tình trạng, lô; kho trong tập ngăn đã gộp của kho phiếu nhập, plan
    261216 rút gọn kho con mục 3.9: phiếu nhập cũ trỏ ngăn thừa, hàng đã dời sang ngăn giữ)."""
    return (row.warehouse_id in merged and row.brand_id == line.brand_id
            and int(row.condition or 1) == int(line.condition or 1) and row.lot_id == line.lot_id)


def _take_by_qty(rows: list[StockBalance], need: Decimal) -> list[tuple[StockBalance, Decimal]]:
    """Chia `need` cái cho các dòng theo tỷ lệ số lượng (tổng số lượng các dòng >= need)."""
    total = sum((_dec(r.qty) for r in rows), ZERO)
    if need <= 0 or total <= 0:
        return []
    return [(r, need * _dec(r.qty) / total) for r in rows]


def _build_balance_item(row: StockBalance, line: StockDocLine, amount: Decimal, note: str = "") -> dict:
    item = {"product_id": row.product_id, "brand_id": row.brand_id, "condition": int(row.condition or 1), "lot_id": row.lot_id,
            "owner_type": int(StockOwner.OWN), "owner_id": 0, "qty": ZERO, "amount": amount, "ref_line_id": line.id}
    if note:
        item["note"] = note
    return item


def _split(doc: StockDoc, line: StockDocLine, delta: Decimal, rows: list[StockBalance], clamped: dict[tuple, Decimal],
           planned: dict[int, Decimal], received_into_key: Decimal, merged: set[int], keep_id: int) -> dict[int, list[dict]]:
    """Chia phần chênh của LẦN NÀY của một dòng nhập: kho -> các dòng phiếu ngầm (luật ở đầu tệp).

    `clamped`: khóa dòng tồn -> phần bị kẹp còn treo của ĐMH này ở dòng tồn (dùng chung cho mọi dòng nhập cùng mã của phiếu
    nhập này, cập nhật khi kẹp hoặc hoàn). `planned`: id dòng tồn -> phần đã chia cho dòng đó trong
    cùng phiếu nhập (để kẹp giá trị đúng khi hai dòng nhập cùng mã). `received_into_key`: tổng số nhập của mọi dòng nhập theo ĐMH
    (mọi ĐMH) vào cùng dòng tồn (`_sum_receipt_qty_by_key`). `merged`, `keep_id`: tập ngăn đã gộp và ngăn giữ của kho phiếu nhập
    (plan 261216 rút gọn kho con mục 3.9); phần vào chi phí đặt ở ngăn giữ (ngăn thừa đã tắt, luật 3 chặn)."""
    from .posting_service import PO_CLAMP_NOTE, PO_EXPENSE_NOTE

    #  Chủ dự án chốt 15/12/2026 (hướng B, N2 kiểm thử lần 2): chỉ dòng tồn của CHÍNH phiếu nhập nhận phần chênh; dòng tồn khác
    #  cùng mã cùng công ty (hàng ngoài ĐMH, hàng đã chuyển đi) không đổi giá trị.
    own = [r for r in rows if _is_own_row(r, line, merged)]
    receipt_qty = _dec(line.qty)
    own_qty = sum((_dec(r.qty) for r in own), ZERO)
    #  Vòng 6 C1: các dòng nhập cùng vào một dòng tồn chia nhau hàng còn lại theo số nhập.
    received = max(received_into_key, receipt_qty)
    kept = receipt_qty * min(ONE, own_qty / received) if received > 0 else ZERO
    stock_part = _money(delta * kept / receipt_qty) if receipt_qty > 0 and kept > 0 else ZERO
    takes = [(r, t) for r, t in _take_by_qty(own, kept) if t > 0]
    out: dict[int, list[dict]] = {}
    written = ZERO
    used = ZERO
    for index, (row, take) in enumerate(takes):
        share = stock_part - used if index == len(takes) - 1 else _money(stock_part * take / kept)
        used += share
        items = out.setdefault(row.warehouse_id, [])
        if share < 0:
            floor = -(_dec(row.value) + planned.get(row.id, ZERO))      # không để giá trị tồn âm (C3)
            if share < floor:
                #  Phần vượt vào chi phí, ghi ở khóa của chính dòng này để lần tăng sau hoàn đúng dòng (C5 hướng 2).
                items.append(_build_balance_item(row, line, share - floor, PO_CLAMP_NOTE))
                clamped[_build_row_key(row)] = clamped.get(_build_row_key(row), ZERO) + floor - share
                written += share - floor
                share = floor
        elif share > 0:
            back = min(share, clamped.get(_build_row_key(row), ZERO))
            if back > 0:
                #  Hoàn phần bị kẹp còn treo của dòng này trước (N6): phần đó trả lại chi phí, không vào giá trị dòng.
                items.append(_build_balance_item(row, line, back, PO_CLAMP_NOTE))
                clamped[_build_row_key(row)] -= back
                written += back
                share -= back
        if share != 0:
            planned[row.id] = planned.get(row.id, ZERO) + share
            items.append(_build_balance_item(row, line, share))
            written += share
        if not items:
            out.pop(row.warehouse_id, None)
    expense = delta - written
    if expense != 0:
        out.setdefault(keep_id, []).append({
            "product_id": line.product_id, "brand_id": line.brand_id, "condition": int(line.condition or 1),
            "lot_id": line.lot_id, "owner_type": int(StockOwner.OWN), "owner_id": 0, "qty": ZERO, "amount": expense,
            "ref_line_id": line.id, "note": PO_EXPENSE_NOTE})
    return out


def _merge_group_locked(db: Session, warehouse_id: int) -> tuple[set[int], int]:
    """(tập ngăn đã gộp, ngăn giữ) của kho phiếu nhập (plan 261216 rút gọn kho con mục 3.9): phiếu nhập cũ có thể trỏ ngăn thừa đã
    gộp, dòng tồn của nó nay ở ngăn giữ. Đọc kho bằng câu có khóa chia sẻ (không lập ảnh chụp trước khi khóa dòng tồn, bản rà vòng
    9 N1). DB chưa gộp: chỉ chính kho phiếu."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES, SubWarehouseKind, WarehouseLevel
    from app.modules.catalog.model import Warehouse

    from .warehouse_tree import plan_merge_group

    def locked(*filters):
        return db.query(Warehouse).filter(*filters).with_for_update(read=True).populate_existing().all()

    found = locked(Warehouse.id == warehouse_id)
    warehouse = found[0] if found else None
    site = None
    if warehouse is not None and warehouse.parent_id and int(warehouse.level if warehouse.level is not None else 2) == \
            int(WarehouseLevel.SUB):
        parents = locked(Warehouse.id == warehouse.parent_id)
        parent = parents[0] if parents else None
        if (parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE)
                and int(parent.warehouse_type or 0) not in SYSTEM_SITE_TYPES):
            site = parent
    if warehouse is not None and int(warehouse.sub_kind or 0) not in (int(SubWarehouseKind.USABLE),
                                                                      int(SubWarehouseKind.PENDING_QC)):
        site = None
    siblings = locked(Warehouse.parent_id == site.id, Warehouse.level == int(WarehouseLevel.SUB)) if site is not None else []
    merged, keep_id = plan_merge_group(warehouse, site, siblings)
    return (merged or {warehouse_id}), (keep_id or warehouse_id)


class _WarehouseFailed(Exception):
    """Phiếu ngầm của một kho không xác nhận được; giao dịch đã lùi."""

    def __init__(self, warehouse_id: int, message: str, public: str = ""):
        super().__init__(message)
        self.warehouse_id = warehouse_id
        self.message = message
        self.public = public or message     # rà lượt 4 N2: bản không số tồn, ghi vào nhật ký ĐMH


def _sync_doc(db: Session, doc_id: int, po_id: int, po_code: str, actor_id: int, skip: set[int],
              created: list[int] | None = None) -> bool:
    """Một phiếu nhập: lập và xác nhận các phiếu điều chỉnh giá trị (mỗi kho một phiếu, trừ các kho trong `skip`) nếu có phần chênh.
    KHÔNG commit. Trả True khi đã ghi; một kho không xác nhận được thì ném `_WarehouseFailed` (giao dịch đã lùi). `created` nhận id
    các phiếu điều chỉnh đã xác nhận (mở phiên duyệt sau commit)."""
    from app.modules.purchase_order.model import PODelivery

    from . import doc_service, posting_service
    from .po_receipt_sync import po_line_costs

    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).with_for_update().populate_existing().one()
    if int(doc.status) != int(StockDocStatus.POSTED) or doc.reverses_doc_id:
        return False
    #  Bản rà vòng 8 N1, vòng 9 N1: khóa dòng tồn TRƯỚC mọi câu đọc thường. Ảnh chụp đọc của MySQL (REPEATABLE READ) lập ở câu đọc
    #  thường đầu tiên; phần kẹp và tổng số nhập đọc dữ liệu của phiếu nhập khác mà chỉ khóa dòng tồn nối tiếp được, nên ảnh chụp
    #  phải lập sau khóa đó. Ba bước đầu đều là câu đọc có khóa (không lập ảnh chụp): phiếu nhập (ghi), dòng phiếu nhập (chia sẻ;
    #  phiếu đã khóa nên không đổi), rồi các dòng tồn mà dòng nhập đã vào (hướng B chỉ chia cho các dòng này), tìm thẳng theo khóa.
    from .posting_service import BalanceKey

    doc_lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no)
                 .with_for_update(read=True).all())
    merged, keep_id = _merge_group_locked(db, doc.warehouse_id)
    keys = [BalanceKey(doc.company_id, wid, ln.product_id, ln.brand_id, int(ln.condition or 1), ln.lot_id,
                       int(StockOwner.OWN), 0)
            for ln in doc_lines if ln.source_line_id and int(ln.owner_type or 1) == int(StockOwner.OWN) and _dec(ln.qty) > 0
            for wid in sorted(merged)]
    if not keys:
        return False
    on_hand = _lock_on_hand(db, keys)
    delivery_ids = {i for (i,) in db.query(PODelivery.id).filter(PODelivery.po_id == po_id).all()}
    lines = [ln for ln in doc_lines
             if ln.source_line_id in delivery_ids and int(ln.owner_type or 1) == int(StockOwner.OWN) and _dec(ln.qty) > 0]
    costs = po_line_costs(db, lines)
    done = value_adjustments(db, [ln.id for ln in lines], auto_only=True)
    deltas = []
    for line in lines:
        if line.id not in costs:
            continue        # không đổi được đơn vị: giữ nguyên như lúc nhập
        delta = _target(line, *costs[line.id]) - base_amount(doc, line, doc_lines) - done.get(line.id, (ZERO, None))[0]
        if abs(delta) >= ONE:   # lệch dưới 1 đồng là do làm tròn
            deltas.append((line, delta))
    if not deltas:
        return False
    product_ids = {line.product_id for line, _ in deltas}
    clamped = _sum_clamped_by_key(db, po_id, doc.company_id, merged, keep_id, product_ids)
    received = _sum_receipt_qty_by_key(db, doc.company_id, merged, keep_id, product_ids)
    planned: dict[int, Decimal] = {}
    by_warehouse: dict[int, list[dict]] = {}
    for line, delta in deltas:
        for warehouse_id, items in _split(doc, line, delta, on_hand.get(line.product_id, []),
                                          clamped.setdefault(line.product_id, {}), planned,
                                          received.get(_receipt_key(doc, line, keep_id), ZERO), merged, keep_id).items():
            if warehouse_id not in skip:
                by_warehouse.setdefault(warehouse_id, []).extend(items)
    if not by_warehouse:
        return False
    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_VALUE).scalar()
    if not reason_id:
        raise _WarehouseFailed(0, "hệ thống thiếu loại nhập xuất Điều chỉnh giá trị; báo quản trị hệ thống")     # 0: mọi kho
    for warehouse_id in sorted(by_warehouse):
        adjust = doc_service.create_doc(db, {
            "doc_type": int(StockDocType.ADJUSTMENT), "company_id": doc.company_id, "warehouse_id": warehouse_id,
            "reason_id": reason_id, "doc_date": vn_today(), "source_type": int(StockSourceType.PURCHASE_ORDER), "source_id": po_id,
            "source_code": (po_code or "")[:50], "is_auto": True, "po_sync_mode": 0,
            "note": f"Giá ĐMH {po_code} đổi: cập nhật giá trị phiếu nhập {doc.doc_no or doc.code}"[:500],
            "lines": by_warehouse[warehouse_id],
        }, actor_id)
        result = posting_service.post_stock_doc(db, adjust.id, actor_id, acknowledged=True, enforce_maker_checker=False,
                                                retry=False)
        if not result.posted:
            db.rollback()
            raise _WarehouseFailed(warehouse_id, "; ".join(i.message for i in result.errors) or "không xác nhận được",
                                   "; ".join(i.public_message for i in result.errors))
        if created is not None:
            created.append(adjust.id)
    return True


FAILED_ACTION = "stock_sync_failed"     # khai ở `core/action_catalog.py`


def _report_failure(db: Session, po_id: int, po_code: str, actor_id: int, doc_label: str, warehouse: str, why: str,
                    public_why: str = "") -> None:
    """L2b: log mức warning + một dòng nhật ký vào chính ĐMH (tab Lịch sử của đơn). Không làm hỏng việc chính. Rà lượt 4 N2:
    nhật ký ĐMH ghi `public_why` (không số tồn) nếu có, log ghi `why` đủ số."""
    from app.core.audit import record

    logger.warning("Không cập nhật được giá trị kho của phiếu nhập %s (%s) theo ĐMH %s: %s", doc_label, warehouse, po_id, why)
    try:
        record(db, actor_id, "purchase_order", po_id, "stock_sync_failed",
               f"Chưa cập nhật được giá trị kho theo giá mới: phiếu nhập {doc_label}, {warehouse}: {public_why or why}"[:4000],
               doc_code=po_code or "")
    except Exception:  # noqa: BLE001
        db.rollback()
        logger.exception("Không ghi được nhật ký lỗi cập nhật giá kho của ĐMH %s", po_id)


def _warehouse_label(db: Session, warehouse_id: int) -> str:
    from app.modules.catalog.warehouse_rules import warehouse_labels

    if not warehouse_id:
        return "mọi kho"
    return warehouse_labels(db, [warehouse_id]).get(warehouse_id, f"kho #{warehouse_id}")


def sync_po_prices(db: Session, po_id: int, actor_id: int) -> int:
    """Cập nhật giá trị các phiếu nhập theo ĐMH `po_id` theo giá hiện tại của đơn. Tự commit từng phiếu, nuốt mọi lỗi. Trả số
    phiếu nhập đã ghi. Gọi SAU commit của ĐMH. Kho nào không ghi được thì bỏ kho đó, chạy lại phiếu nhập với các kho còn lại."""
    from app.modules.purchase_order.model import PurchaseOrder

    try:
        db.commit()
        doc_ids = _receipt_doc_ids(db, po_id)
        if not doc_ids:
            return 0
        po_code = db.query(PurchaseOrder.code).filter(PurchaseOrder.id == po_id).scalar() or ""
        labels = {i: (n or c) for i, n, c in db.query(StockDoc.id, StockDoc.doc_no, StockDoc.code).filter(StockDoc.id.in_(doc_ids))}
        #  Mỗi phiếu một giao dịch mới mở bằng câu khóa phiếu nhập: ảnh chụp đọc của MySQL lập SAU khi có khóa, nên thấy phiếu
        #  điều chỉnh của lần sửa giá chạy song song vừa ghi xong (không cộng đôi).
        db.commit()
    except Exception:  # noqa: BLE001 — việc phụ sau commit của ĐMH không được làm hỏng việc chính
        db.rollback()
        logger.exception("Không đọc được phiếu nhập của ĐMH %s để cập nhật giá", po_id)
        return 0
    from sqlalchemy.exc import OperationalError

    from .po_receipt_sync import is_lock_error
    from .posting_service import RETRIES, ConcurrentWrite, is_lock_conflict

    written = 0
    for doc_id in doc_ids:
        skip: set[int] = set()
        retries = 0
        while True:
            created: list[int] = []
            try:
                if _sync_doc(db, doc_id, po_id, po_code, actor_id, skip, created):
                    db.commit()
                    written += 1
                    #  bao-CR-810 phase-02 mục 12.2 (bản rà duyệt N1): phiếu điều chỉnh máy lập theo ĐMH mở phiên sau commit.
                    from . import approval_bridge

                    for adjust_id in created:
                        approval_bridge.start_review(db, adjust_id, actor_id)
                else:
                    db.rollback()
                break
            except (ConcurrentWrite, OperationalError) as exc:
                #  Hai người cùng tạo một dòng tồn, hoặc kẹt khóa 1213 ngay ở câu chèn phiếu (bản rà lại phần A lượt 3, L3-H2):
                #  lùi rồi lập lại phiếu điều chỉnh. Chờ khóa quá lâu (1205): không chạy lại, báo như ghi cùng lúc.
                db.rollback()
                if isinstance(exc, OperationalError) and not is_lock_conflict(exc):
                    if not is_lock_error(exc):
                        logger.exception("Cập nhật giá trị phiếu nhập %s theo ĐMH %s lỗi", doc_id, po_id)
                        _report_failure(db, po_id, po_code, actor_id, labels.get(doc_id, str(doc_id)), "mọi kho",
                                        "lỗi hệ thống (chi tiết ở nhật ký máy chủ); báo quản trị hệ thống")
                        break
                    retries = RETRIES
                retries += 1
                if retries >= RETRIES:
                    _report_failure(db, po_id, po_code, actor_id, labels.get(doc_id, str(doc_id)), "mọi kho",
                                    "đang có người ghi kho cùng lúc; bấm Lưu đơn lại để thử")
                    break
            except _WarehouseFailed as failed:
                _report_failure(db, po_id, po_code, actor_id, labels.get(doc_id, str(doc_id)),
                                _warehouse_label(db, failed.warehouse_id), failed.message, failed.public)
                if not failed.warehouse_id or failed.warehouse_id in skip:
                    break
                skip.add(failed.warehouse_id)     # L2a: bỏ kho lỗi, các kho khác vẫn ghi
            except Exception as exc:  # noqa: BLE001
                db.rollback()
                if getattr(exc, "status_code", None) == 409:     # 1205 ở hàm xác nhận (L3-H1): báo như ghi cùng lúc
                    _report_failure(db, po_id, po_code, actor_id, labels.get(doc_id, str(doc_id)), "mọi kho",
                                    "đang có người ghi kho cùng lúc; bấm Lưu đơn lại để thử")
                    break
                logger.exception("Cập nhật giá trị phiếu nhập %s theo ĐMH %s lỗi", doc_id, po_id)
                _report_failure(db, po_id, po_code, actor_id, labels.get(doc_id, str(doc_id)), "mọi kho",
                                "lỗi hệ thống (chi tiết ở nhật ký máy chủ); báo quản trị hệ thống")
                break
    return written


def audit_mark(db: Session) -> int:
    """Id dòng nhật ký lớn nhất hiện tại: nơi gọi lấy trước khi sửa giá để biết lượt này có lỗi cập nhật kho không."""
    from sqlalchemy import func

    from app.modules.audit.model import AuditLog

    return int(db.query(func.max(AuditLog.id)).scalar() or 0)


def failed_since(db: Session, po_id: int, mark: int) -> bool:
    """Từ mốc `audit_mark` có dòng nhật ký `stock_sync_failed` nào của ĐMH không."""
    from app.modules.audit.model import AuditLog

    return db.query(AuditLog.id).filter(AuditLog.entity == "purchase_order", AuditLog.entity_id == po_id,
                                        AuditLog.action == FAILED_ACTION, AuditLog.id > mark).first() is not None


STOCK_FAILED_NOTE = "Chưa cập nhật được giá trị kho, xem Lịch sử của đơn."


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
        base = base_amount(doc, line, lines) + extra
        out[line.id] = ((base / qty).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP) if qty else _dec(line.unit_cost),
                        _dec(line.amount) + extra)
    return out, latest
