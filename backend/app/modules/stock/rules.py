"""Luật kiểm một phiếu kho lúc xác nhận (bao-CR-810) — mục 7 của `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md`.

Mỗi luật một hàm nhỏ, trả các `Issue` mức *chặn* hoặc *cảnh báo* kèm câu báo; `check_doc_rules` gom lại. Xem trước và xác nhận
cùng gọi hàm này. Luật 7 (tồn không âm), luật 19 (ghi lùi) do hàm xác nhận phiếu tự kiểm vì cần số tồn đang tính.

Chưa có ở bước này, thêm khi tới phần của nó: luật 6 nửa *mã theo lô phải có lô* và luật 20, 27 (chờ cột của phần Sản phẩm);
luật 15, 16, 17 (giữ hàng, pháp lý: K2); luật 22 (cặp phiếu nội bộ: L5). Luật 23, 33, 34, 36 và phần sửa của luật 18, 21, 32:
chuyển hai bước (phase-02 mục 5.6).
"""
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.product_codes import ItemRole, ProductBizStatus
from app.core.stock_codes import (PoSyncMode, StockDocStatus, StockDocType, StockOwner, StockSourceType,
                                  SubWarehouseKind, TransferKind, WarehouseLevel, WarehouseType)
from app.core.vn_time import vn_today
from app.modules.catalog.model import Unit, Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids, warehouse_label
from app.modules.product.model import Product
from app.modules.purchase_order.model import PODelivery, POItem

from .model import StockDoc, StockDocLine, StockLot, StockPeriod, StockReason
from .reason_seed import REASON_OPENING, REASON_PURCHASE

BLOCK = "block"
WARN = "warn"
REASON_SUPPLIER_RETURN = "XUAT_TRA"
REASON_SCRAP = "XUAT_HUY"
REASONS_NEED_RECEIVER = frozenset({"XUAT_TANG", "XUAT_MAU"})
PERIOD_CLOSED = 2


@dataclass(frozen=True)
class Issue:
    rule: int
    level: str
    message: str
    line_no: int = 0
    #  Bản rà cụm (b) lượt 3 C2: câu có số tồn nêu kho của nó và câu thay khi người xem không có quyền xem tồn kho đó.
    warehouse_id: int | None = None
    masked_message: str = ""
    #  Câu có số tiền (luật 13 nêu giá bình quân): câu thay cho người không có `stock_value.read` của phiếu (D18).
    value_masked_message: str = ""

    @property
    def public_message(self) -> str:
        """Câu ghi vào nơi người khác đọc được (nhật ký ĐMH, dòng chờ, câu trả cho người bấm không rõ phạm vi): bản không số
        nếu có. Bản đủ số chỉ vào log máy chủ."""
        return self.masked_message or self.value_masked_message or self.message

    def as_dict(self, show_value: bool = True) -> dict:
        message = self.value_masked_message if (self.value_masked_message and not show_value) else self.message
        return {"rule": self.rule, "level": self.level, "message": message, "line_no": self.line_no}


@dataclass
class DocContext:
    """Thứ các luật cần, nạp một lần cho cả phiếu."""

    doc: StockDoc
    lines: list[StockDocLine]
    reason: StockReason | None
    warehouse: Warehouse | None
    to_warehouse: Warehouse | None
    products: dict[int, Product]
    lots: dict[int, StockLot]
    stock_unit_ids: dict[int, int | None]      # id mã -> id đơn vị tồn hiện tại
    is_reversal: bool = False
    #  Người xác nhận có quyền chốt sổ kho (`stock.approve`): được ghi lùi quá số ngày cấu hình (luật 19).
    may_backdate: bool = True
    #  Đang xác nhận (đã khóa): các câu đếm của chuyển hai bước đọc có khóa (`transit_service._locked`, bản rà phần A C1).
    lock: bool = False

    @property
    def reason_code(self) -> str:
        return self.reason.code if self.reason else ""


def distinct_confirmer_required() -> bool:
    """Ô cấu hình *người xác nhận phải khác người lập* (luật 21), mặc định bật."""
    return bool(app_settings.get("stock_distinct_confirmer"))


DEFAULT_BACKDATE_DAYS = 7


def backdate_limit_days() -> int:
    """Ô cấu hình *ghi lùi tối đa bao nhiêu ngày* (luật 19). Để trống = 7; 0 = không giới hạn."""
    raw = app_settings.get("stock_backdate_days")
    if raw is None or str(raw).strip() == "":
        return DEFAULT_BACKDATE_DAYS
    try:
        return max(int(raw), 0)
    except (TypeError, ValueError):
        return DEFAULT_BACKDATE_DAYS


#  Sổ số luật: MỘT số một luật (bảng đủ ở `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 7). Luật mới lấy số kế
#  tiếp sau số lớn nhất ở đây và khai vào sổ này; `test_so_luat_kho_khong_trung.py` canh
#  mọi số dùng trong phân hệ kho phải có ở sổ, sổ không có số trùng. 21/12/2026: luật Giữ hộ từng trùng số 31 với luật kiểm kê.
RULE_TITLES: dict[int, str] = {
    2: "Phiếu đủ công ty, kho, loại nhập xuất, dòng",
    3: "Kho ghi sổ được",
    4: "Mã quản tồn, có đơn vị",
    5: "Số lượng hợp lệ",
    6: "Lô của dòng nhập",
    7: "Tồn không âm",
    8: "Tháng đã chốt sổ",
    9: "Ngày không ở tương lai",
    10: "Dòng chuyển phải đổi kho, thương hiệu, tình trạng hoặc lô",
    11: "Chứng từ gốc",
    12: "Nhập mua không vượt lần giao",
    13: "Phiếu nhập chưa có giá",
    14: "Lô quá hạn hoặc không dùng được",
    18: "Dòng nối phiếu gốc",
    19: "Ghi lùi",
    21: "Người xác nhận khác người lập",
    23: "Kho trung chuyển",
    24: "Xuất trả không vượt đã nhập",
    25: "Một phiếu nhập tồn ban đầu",
    26: "Người nhận, biên bản, kho của phiếu",
    29: "Dòng đếm chưa có số đếm",
    30: "Một dòng tồn một dòng đếm",
    31: "Tồn sổ đổi sau lần lưu phiếu đếm",
    32: "Kiểu phiếu chuyển",
    33: "Chuyển giữa hai kho vật lý đi hai bước",
    34: "Cảnh báo phiếu gửi",
    35: "Ra khỏi kho con Hủy",
    36: "Biên bản tiêu hủy",
    37: "Ô thực xuất lúc xác nhận",
    38: "Mã ngưng dùng, tạm ngưng",
    39: "Vào kho con Hủy",
    40: "Ngăn lệch ngăn đi của loại",
    41: "Số seri trùng trong phiếu hoặc đang trong kho",
    42: "Số seri không đúng chỗ theo sổ seri",
    43: "Chủ hàng và kho con Giữ hộ",
    44: "Xuất bán thiếu đơn giá bán",
}


def _block(rule: int, message: str, line_no: int = 0) -> Issue:
    return Issue(rule, BLOCK, message, line_no)


def not_ordered_text(code: str) -> str:
    """Câu cảnh báo dòng ĐMH chưa tới bước Đã đặt hàng; màn Nhận hàng dùng đúng câu này để không báo hai lần (soát dev 21/12)."""
    return f"Mã {code}: dòng của đơn chưa tới bước Đã đặt hàng, vẫn ghi được"


def _warn(rule: int, message: str, line_no: int = 0) -> Issue:
    return Issue(rule, WARN, message, line_no)


def _check_header(ctx: DocContext) -> list[Issue]:
    """Luật 2, 9, 11: đủ công ty, kho, loại nhập xuất cùng loại phiếu, có dòng; ngày không ở tương lai; chứng từ gốc."""
    doc, out = ctx.doc, []
    if not doc.company_id:
        out.append(_block(2, "Phiếu chưa có công ty"))
    if not ctx.lines:
        out.append(_block(2, "Phiếu chưa có dòng nào"))
    if ctx.reason is None:
        out.append(_block(2, "Phiếu chưa chọn loại nhập xuất"))
    elif int(ctx.reason.doc_type) != int(doc.doc_type):
        out.append(_block(2, f"Loại nhập xuất \"{ctx.reason.name}\" không dùng cho loại phiếu này"))
    elif not ctx.reason.is_active and not ctx.is_reversal and not _is_from_po(doc) and not _is_from_production(doc):
        #  bao-CR-810: phiếu tự sinh từ ĐMH (mã 3) được miễn, để loại *Điều chỉnh theo đối chiếu* vẫn ẩn khỏi ô chọn.
        #  Phiếu tự sinh từ lần nhập đơn hàng sản xuất (nguồn 8) cũng miễn: *Nhập mẫu* ngưng dùng ở ô chọn (thiết kế dữ liệu
        #  Sản xuất mục 11 điểm 6, A1 chốt 26/12).
        out.append(_block(2, f"Loại nhập xuất \"{ctx.reason.name}\" đang ngưng dùng"))
    if doc.doc_date > vn_today():
        out.append(_block(9, "Ngày của phiếu không được ở tương lai"))
    if ctx.reason is not None and ctx.reason.needs_source and not ctx.is_reversal:
        #  Số chứng từ gõ bằng chữ là đủ: màn phiếu kho chỉ có ô chữ *Chứng từ gốc*, không gửi loại chứng từ (chạy thử demo 21/12).
        has_source = (doc.source_id and int(doc.source_type or 0) != int(StockSourceType.NONE)) or (doc.source_code or "").strip()
        if not has_source:
            out.append(_block(11, f"Loại \"{ctx.reason.name}\" bắt buộc có chứng từ gốc"))
    if int(doc.doc_type) == int(StockDocType.TRANSFER) and not doc.to_warehouse_id:
        out.append(_block(2, "Phiếu chuyển chưa có kho nhận"))
    return out


def _check_warehouses(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 3: kho bật sổ kho sản xuất, đang dùng, không phải kho tổng. Phiếu hủy được miễn."""
    if ctx.is_reversal:
        return []
    out = []
    for label, warehouse in (("Kho", ctx.warehouse), ("Kho nhận", ctx.to_warehouse)):
        if warehouse is None:
            continue
        if warehouse.is_group or int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB) != WarehouseLevel.SUB:
            #  bao-CR-810 phần A: chỉ kho con (cấp 2) có tồn; Kho tổng và kho vật lý chỉ cộng số.
            out.append(_block(3, f"{label} \"{warehouse.name}\" là kho tổng hoặc kho vật lý, không lập phiếu thẳng vào; chọn ngăn"))
        elif not warehouse.uses_stock_ledger:
            out.append(_block(3, f"{label} \"{warehouse_label(db, warehouse)}\" chưa bật sổ kho sản xuất"))
        elif not warehouse.is_active:
            out.append(_block(3, f"{label} \"{warehouse_label(db, warehouse)}\" đang ngưng dùng"))
    return out


def _check_held_owner(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 43 (bao-CR-810 phần A, plan mục 2.3, N10; trước 21/12 mang số 31, trùng luật kiểm kê nên đổi): hàng vào kho con Giữ hộ phải chọn chủ hàng (khách hoặc nơi gia công);
    hàng của người khác chỉ vào kho con Giữ hộ (Đang vận chuyển giữ chủ hàng của dòng). Phiếu hủy được miễn."""
    if ctx.is_reversal:
        return []
    doc_type = int(ctx.doc.doc_type)
    target = ctx.to_warehouse if doc_type == StockDocType.TRANSFER else ctx.warehouse
    if target is None or int(target.level if target.level is not None else WarehouseLevel.SUB) != WarehouseLevel.SUB:
        return []
    kind = int(target.sub_kind or 0)
    #  Kho con của Đang vận chuyển giữ chủ hàng của dòng (M2); loại địa điểm đọc theo kho vật lý cha (bản rà cụm a, N-a).
    from .warehouse_tree import site_type_of

    in_transit = site_type_of(db, target) == WarehouseType.TRANSIT
    if kind == SubWarehouseKind.NONE or doc_type == StockDocType.ISSUE or in_transit:
        return []
    out = []
    for line in ctx.lines:
        if doc_type == StockDocType.ADJUSTMENT and Decimal(str(line.qty or 0)) <= 0:
            continue
        own = int(line.owner_type or StockOwner.OWN) == StockOwner.OWN
        if kind == SubWarehouseKind.HELD and own:
            out.append(_block(43, f"Dòng {line.line_no}: kho \"{warehouse_label(db, target)}\" là kho Giữ hộ, chọn chủ hàng (khách hoặc nơi gia "
                                  "công)", line.line_no))
        elif kind != SubWarehouseKind.HELD and not own:
            out.append(_block(43, f"Dòng {line.line_no}: hàng của người khác chỉ vào ngăn Giữ hộ", line.line_no))
    return out


def _check_period(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 8: ngày của phiếu không rơi vào tháng đã chốt sổ của kho xuất, kho nhận."""
    period = f"{ctx.doc.doc_date:%Y%m}"
    out = []
    for warehouse in (ctx.warehouse, ctx.to_warehouse):
        if warehouse is None:
            continue
        closed = db.query(StockPeriod.id).filter(StockPeriod.warehouse_id == warehouse.id, StockPeriod.period == period,
                                                 StockPeriod.status == PERIOD_CLOSED).first()
        if closed:
            out.append(_block(8, f"Tháng {ctx.doc.doc_date:%m/%Y} của kho \"{warehouse_label(db, warehouse)}\" đã chốt sổ"))
    return out


_PRICED_PO_MODES = (int(PoSyncMode.STOCK_SCREEN), int(PoSyncMode.RECEIVING), int(PoSyncMode.FROM_PO))


NO_PRICE = "Mã {code} chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0"
NO_PRICE_HAS_AVG = ("Mã {code} chưa có giá mua (chưa từng mua, phiếu không theo ĐMH): giá trị tạm ghi 0; giá bình quân hiện là "
                    "{avg} đ / {unit}, sửa đơn giá nếu cần")
NO_PRICE_HAS_AVG_HIDDEN = ("Mã {code} chưa có giá mua (chưa từng mua, phiếu không theo ĐMH): giá trị tạm ghi 0; mã đã có giá bình "
                           "quân ở công ty này, nhờ người xem được giá kiểm đơn giá nếu cần")


def _avg_costs(db: Session, company_id: int, product_ids: set[int]) -> dict[int, Decimal]:
    """Giá bình quân hiện tại của hàng của mình theo mã trong một công ty: tổng giá trị chia tổng số các dòng tồn còn hàng. Chỉ để
    nêu trong câu luật 13 (A1 chốt 24/12, phương án A): KHÔNG dùng làm giá nhập, cách tính D18/D19 giữ nguyên."""
    from sqlalchemy import func

    from .model import StockBalance

    if not company_id or not product_ids:
        return {}
    rows = (db.query(StockBalance.product_id, func.sum(StockBalance.value), func.sum(StockBalance.qty))
            .filter(StockBalance.company_id == company_id, StockBalance.product_id.in_(product_ids), StockBalance.qty > 0,
                    StockBalance.owner_type == int(StockOwner.OWN))
            .group_by(StockBalance.product_id).all())
    return {pid: Decimal(value) / Decimal(qty) for pid, value, qty in rows if qty and value and Decimal(value) > 0}


def _vnd(amount: Decimal) -> str:
    return f"{int(amount.quantize(Decimal('1'))):,}".replace(",", ".")


def _no_price_warning(code: str, avg: Decimal | None, unit: str, line_no: int) -> Issue:
    """Luật 13. Mã đã có giá bình quân thì câu nêu số đó theo ĐƠN VỊ TỒN (màn cho gõ đơn giá theo đơn vị giao dịch, vd Thùng:
    thiếu đơn vị là người gõ sai N lần, biên bản rà 24/12 R3). Người không xem được giá thấy câu không số. Giá làm tròn ra 0 đ
    (dưới 0,5 đ) coi như chưa có (N9)."""
    if not avg or not unit or not int(avg.quantize(Decimal("1"))):
        return _warn(13, NO_PRICE.format(code=code), line_no)
    return Issue(13, WARN, NO_PRICE_HAS_AVG.format(code=code, avg=_vnd(avg), unit=unit), line_no,
                 value_masked_message=NO_PRICE_HAS_AVG_HIDDEN.format(code=code))


def _check_lines(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 4, 5, 6, 10, 13, 14, 29, 38 trên từng dòng."""
    doc, out = ctx.doc, []
    no_price: list[tuple[int, str, int, int]] = []   # luật 13: (chỗ trong `out`, mã, id mã, số dòng), điền sau vòng lặp
    doc_type = int(doc.doc_type)
    for line in ctx.lines:
        n = line.line_no
        product = ctx.products.get(line.product_id)
        code = product.code if product else line.product_code
        stock_unit_id = ctx.stock_unit_ids.get(line.product_id)
        if product is not None and not ctx.is_reversal:
            #  Luật 4 nửa *quản tồn* và luật 38 (bản rà tích hợp Sản phẩm - Kho N2, 16/12/2026): đặt ở đây nên mọi đường lập
            #  phiếu (màn, API, trợ lý AI, nhận theo ĐMH, nạp tồn ban đầu) cùng qua. Phiếu hủy không kiểm, để hủy được phiếu cũ.
            if int(product.item_role or 0) == int(ItemRole.FEE_SERVICE):
                out.append(_block(4, f"Mã {code} là phí, dịch vụ: không vào sổ kho", n))
            elif not product.is_stock_item:
                out.append(_block(4, f"Mã {code} không quản tồn (đã tắt ô *Có quản tồn kho* ở màn Sản phẩm)", n))
            elif doc_type == int(StockDocType.RECEIPT):
                status = int(product.biz_status or ProductBizStatus.IN_USE)
                if status == int(ProductBizStatus.STOPPED):
                    out.append(_warn(38, f"Mã {code} đang ngưng dùng mà vẫn nhập kho", n))
                elif status == int(ProductBizStatus.SUSPENDED):
                    out.append(_warn(38, f"Mã {code} đang tạm ngưng mà vẫn nhập kho", n))
        if stock_unit_id is None:
            out.append(_block(4, f"Mã {code} chưa có đơn vị tính", n))
        elif stock_unit_id != line.unit_id and not ctx.is_reversal:
            out.append(_block(4, f"Đơn vị tính của mã {code} đã đổi sau khi lập phiếu; lưu lại phiếu để lấy đơn vị mới", n))
        qty = Decimal(line.qty or 0)
        if doc_type != int(StockDocType.ADJUSTMENT) and qty <= 0:
            out.append(_block(5, f"Số lượng của mã {code} phải lớn hơn 0", n))
        for lot_id in (line.lot_id, line.to_lot_id if doc_type == int(StockDocType.TRANSFER) else None):
            lot = ctx.lots.get(lot_id) if lot_id else None
            if lot_id and (lot is None or lot.product_id != line.product_id):
                out.append(_block(6, f"Lô không thuộc mã {code}", n))
        if doc_type == int(StockDocType.TRANSFER):
            same = (doc.to_warehouse_id == doc.warehouse_id and line.to_brand_id == line.brand_id
                    and int(line.to_condition or 0) == int(line.condition) and line.to_lot_id == line.lot_id)
            if line.to_condition is None:
                out.append(_block(10, f"Dòng chuyển của mã {code} chưa ghi ngăn nhận", n))
            elif same:
                out.append(_block(10, f"Dòng chuyển của mã {code} không đổi kho, thương hiệu, tình trạng hàng hay lô", n))
        if doc_type == int(StockDocType.RECEIPT) and not ctx.is_reversal:
            zero_cost = bool(ctx.reason and ctx.reason.is_zero_cost)
            own = int(line.owner_type) == int(StockOwner.OWN)
            #  D19: dòng theo ĐMH không cảnh báo (giá ĐMH đổi thì sổ kho tự cập nhật); dòng khác máy đã điền giá mua gần nhất.
            by_po = int(doc.po_sync_mode or 0) in _PRICED_PO_MODES and bool(line.source_line_id)
            if own and not zero_cost and not by_po and not Decimal(line.unit_cost or 0):
                no_price.append((len(out), code, line.product_id, n))
                out.append(None)        # giữ chỗ: câu luật 13 vẫn theo thứ tự dòng (N10)
        if doc_type == int(StockDocType.ISSUE) and line.lot_id and not ctx.is_reversal:
            lot = ctx.lots.get(line.lot_id)
            if lot is not None and lot.exp_date and lot.exp_date < doc.doc_date:
                out.append(_warn(14, f"Lô {lot.lot_no} của mã {code} đã quá hạn dùng", n))
            elif lot is not None and not lot.is_usable:
                out.append(_warn(14, f"Lô {lot.lot_no} của mã {code} đang đánh dấu không dùng được", n))
        if (doc_type == int(StockDocType.ADJUSTMENT) and not ctx.is_reversal and line.book_qty is not None
                and line.counted_qty is None):
            out.append(_block(29, f"Dòng {n}: mã {code} là dòng đếm nhưng chưa nhập số đếm", n))
    if no_price:
        avgs = _avg_costs(db, int(doc.company_id or 0), {pid for _, _, pid, _ in no_price})
        unit_ids = {ctx.stock_unit_ids.get(pid) for _, _, pid, _ in no_price} - {None}
        names = dict(db.query(Unit.id, Unit.name).filter(Unit.id.in_(unit_ids)).all()) if unit_ids else {}
        for index, code, pid, n in no_price:
            out[index] = _no_price_warning(code, avgs.get(pid), names.get(ctx.stock_unit_ids.get(pid), ""), n)
    return out


def _check_count_lines(ctx: DocContext) -> list[Issue]:
    """Luật 30 (kiểm kê bản nhẹ): một dòng tồn đã có dòng đếm thì không có thêm dòng nào khác cùng dòng tồn đó trên phiếu.

    Hai dòng cùng dòng tồn thì cả hai cùng tính chênh theo một tồn sổ, hàng bị cộng trừ hai lần.
    """
    if int(ctx.doc.doc_type) != int(StockDocType.ADJUSTMENT) or ctx.is_reversal:
        return []
    groups: dict[tuple, list[StockDocLine]] = {}
    for line in ctx.lines:
        key = (line.product_id, line.brand_id, int(line.condition or 0), line.lot_id, int(line.owner_type or 0),
               int(line.owner_id or 0))
        groups.setdefault(key, []).append(line)
    out = []
    for group in groups.values():
        if len(group) > 1 and any(line.book_qty is not None for line in group):
            product = ctx.products.get(group[0].product_id)
            code = product.code if product else group[0].product_code
            numbers = ", ".join(str(line.line_no) for line in group)
            out.append(_block(30, f"Các dòng {numbers}: mã {code} trùng một dòng tồn (cùng thương hiệu, tình trạng hàng, lô, chủ "
                                 "hàng) mà có dòng đếm; giữ một dòng", group[1].line_no))
    return out


def _posted_qty_by_delivery(db: Session, delivery_ids: set[int], reason_code: str, exclude_doc_id: int) -> dict[int, Decimal]:
    """Tổng số lượng các dòng phiếu ĐANG HIỆU LỰC (đã xác nhận, không phải phiếu hủy) của một loại, theo lần giao."""
    if not delivery_ids:
        return {}
    rows = (db.query(StockDocLine.source_line_id, StockDocLine.qty)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .join(StockReason, StockReason.id == StockDoc.reason_id)
            .filter(StockDocLine.source_line_id.in_(delivery_ids), StockReason.code == reason_code,
                    StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER), StockDoc.id != exclude_doc_id).all())
    totals: dict[int, Decimal] = {}
    for delivery_id, qty in rows:
        totals[delivery_id] = totals.get(delivery_id, Decimal("0")) + Decimal(qty or 0)
    return totals


def _is_from_production(doc: StockDoc) -> bool:
    """Phiếu máy sinh từ lần nhập của đơn hàng sản xuất (`production/receipt_sync.py`): `is_auto`, nguồn 8."""
    return bool(doc.is_auto) and int(doc.source_type or 0) == int(StockSourceType.PRODUCTION_ORDER)


PRODUCTION_CHAIN_MESSAGE = "Phiếu do Đơn hàng sản xuất {code} sinh ra, muốn sửa thì sửa ở đơn"


def production_chain_block(db: Session, doc: StockDoc) -> str | None:
    """Câu chặn khi người dùng hủy / sửa / nhận tay một phiếu thuộc chuỗi do Đơn hàng sản xuất sinh (A1 giao 28/12, Agent 6
    dựng lại: phiếu NHẬN do `receive_once` lập cho phiếu gửi máy sinh mang `is_auto` = false nên quản lý kho hủy được, hàng
    treo ở Đang vận chuyển mà đơn vẫn ghi đã nhận). Thuộc chuỗi khi: chính phiếu là phiếu máy sinh nguồn 8, hoặc phiếu theo
    sau (nguồn 7) của một phiếu gửi như vậy. Xét theo nguồn nên kín cả phiếu đã có sẵn, không phải đánh dấu bù dữ liệu.
    Đường tự gỡ của Sản xuất (`allow_auto`) không gọi hàm này. Phiếu chuyển hai bước lập tay: không thuộc chuỗi, như cũ."""
    origin = doc
    if not _is_from_production(doc):
        if int(doc.source_type or 0) != int(StockSourceType.STOCK_DOC) or not doc.source_id:
            return None
        origin = db.get(StockDoc, doc.source_id)
        if origin is None or not _is_from_production(origin):
            return None
    return PRODUCTION_CHAIN_MESSAGE.format(code=(origin.source_code or "").strip() or f"#{origin.source_id}")


def _is_from_po(doc: StockDoc) -> bool:
    """Phiếu tự sinh từ phần chênh của ĐMH (`po_sync_mode` = 3, `is_auto`)."""
    return bool(doc.is_auto) and int(doc.po_sync_mode or 0) == int(PoSyncMode.FROM_PO)


def _check_deliveries(db: Session, ctx: DocContext) -> list[Issue]:
    """Phiếu nhập mua và phiếu trả nhà cung cấp so với lần giao của đơn mua hàng.

    Phiếu theo ĐMH (mã 1, 2: tự cộng, trừ số nhận của ĐMH lúc xác nhận) theo bảng luật mục 8.3 tài liệu Kho 03: chặn khi lần giao
    không thuộc đơn của phiếu hoặc khác công ty; còn lại chỉ cảnh báo. Phiếu mã 3 (sinh từ ĐMH) không qua các luật này. Phiếu cũ
    mã 0 giữ luật 12 cũ (tổng nhập kho không vượt số đã nhận).
    """
    doc = ctx.doc
    if ctx.is_reversal or int(doc.source_type or 0) != int(StockSourceType.PURCHASE_ORDER):
        return []
    if ctx.reason_code not in (REASON_PURCHASE, REASON_SUPPLIER_RETURN) or _is_from_po(doc):
        return []
    mine: dict[int, Decimal] = {}
    first_line: dict[int, StockDocLine] = {}
    for line in ctx.lines:
        if line.source_line_id:
            mine[line.source_line_id] = mine.get(line.source_line_id, Decimal("0")) + Decimal(line.qty or 0)
            first_line.setdefault(line.source_line_id, line)
    if not mine:
        return []
    delivery_ids = set(mine)
    deliveries = {d.id: d for d in db.query(PODelivery).filter(PODelivery.id.in_(delivery_ids)).all()}
    item_ids = {d.po_item_id for d in deliveries.values()}
    items = {i.id: i for i in db.query(POItem).filter(POItem.id.in_(item_ids)).all()} if item_ids else {}
    if int(doc.po_sync_mode or 0) == 0:
        return _check_deliveries_legacy(db, ctx, mine, first_line, deliveries, items)
    return _check_po_linked(db, ctx, first_line, deliveries, items)


def _check_po_linked(db: Session, ctx: DocContext, first_line: dict[int, StockDocLine], deliveries: dict, items: dict) -> list[Issue]:
    from app.modules.purchase_order.model import STATUS_AFTER_APPROVE, PurchaseOrder

    from .po_receipt_sync import _units_by_id, line_qty_in_po_unit, po_unit_of

    doc, out = ctx.doc, []
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == doc.source_id).first() if doc.source_id else None
    units = _units_by_id(db, {u for ln in ctx.lines for u in (ln.unit_id, ln.entry_unit_id)})
    codes = {(d.warehouse_code or "").strip() or ((items[d.po_item_id].warehouse_code or "").strip()
                                                  if d.po_item_id in items else "") for d in deliveries.values()}
    warehouses = {w.code.casefold(): w for w in db.query(Warehouse).filter(Warehouse.code.in_({c for c in codes if c})).all()}
    item_received: dict[int, Decimal] = {}
    for d in db.query(PODelivery.po_item_id, PODelivery.received_qty).filter(PODelivery.po_item_id.in_(set(items))).all():
        item_received[d[0]] = item_received.get(d[0], Decimal("0")) + Decimal(str(d[1] or 0))
    is_purchase = ctx.reason_code == REASON_PURCHASE
    warned_po = False
    for delivery_id, line in first_line.items():
        n = line.line_no
        product = ctx.products.get(line.product_id)
        code = product.code if product else line.product_code
        delivery = deliveries.get(delivery_id)
        item = items.get(delivery.po_item_id) if delivery else None
        if delivery is None or item is None:
            out.append(_block(12, f"Lần giao của mã {code} không còn trên đơn mua hàng", n))
            continue
        if po is None or delivery.po_id != po.id:
            out.append(_block(12, f"Lần giao của mã {code} không thuộc đơn {doc.source_code or doc.source_id} của phiếu", n))
            continue
        effective = (delivery.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
        po_warehouse = warehouses.get(effective.casefold()) if effective else None
        po_company = int(po.company_id or 0) or int(getattr(po_warehouse, "company_id", 0) or 0)
        if po_company and po_company != int(doc.company_id or 0):
            out.append(_block(12, f"Đơn {po.code} của công ty khác công ty của phiếu", n))
            continue
        if not warned_po and ((po.status or "") not in STATUS_AFTER_APPROVE):
            label = "đã hủy" if po.status == "cancelled" else "chưa duyệt hoặc bị từ chối"
            out.append(_warn(12, f"Đơn {po.code} {label}: số nhận trên đơn chỉ ghi khi đơn đã duyệt", n))
            warned_po = True
        if (item.progress_status or "") in ("", "not_ordered"):
            out.append(_warn(12, not_ordered_text(code), n))
        po_unit = po_unit_of(item)
        qty = sum((line_qty_in_po_unit(ln, None, po_unit, units) or Decimal("0")) for ln in ctx.lines
                  if ln.source_line_id == delivery_id)
        if any(line_qty_in_po_unit(ln, None, po_unit, units) is None for ln in ctx.lines if ln.source_line_id == delivery_id):
            out.append(_warn(12, f"Mã {code}: đơn vị phiếu khác đơn vị ĐMH ({po_unit or 'chưa ghi'}) nên máy không tự cộng vào số "
                                 "nhận của đơn; xác nhận xong, Thu mua sửa số nhận trên đơn cho đúng rồi người có quyền duyệt "
                                 "phiếu kho bấm Bỏ qua ở dòng chờ", n))
            qty = None
        if is_purchase:
            total = item_received.get(item.id, Decimal("0")) + (qty or Decimal("0"))
            if qty is not None and total > Decimal(str(item.qty_order or 0)):
                out.append(_warn(12, f"Mã {code}: tổng nhận của dòng sẽ là {total.normalize():f}, vượt số lượng đặt "
                                     f"{Decimal(str(item.qty_order or 0)).normalize():f}", n))
            if po_warehouse is not None and ctx.warehouse is not None and not _same_group(db, ctx.warehouse, po_warehouse):
                out.append(_warn(26, f"Mã {code}: kho của phiếu khác kho ghi trên lần giao ({warehouse_label(db, po_warehouse)})", n))
        elif qty is not None and qty > Decimal(str(delivery.received_qty or 0)):
            out.append(_warn(24, f"Mã {code}: trả nhà cung cấp {qty.normalize():f} nhiều hơn số đã nhận của lần giao "
                                 f"({Decimal(str(delivery.received_qty or 0)).normalize():f})", n))
    return out


def _same_group(db: Session, warehouse: Warehouse, po_warehouse: Warehouse) -> bool:
    """Kho phiếu là kho ghi trên lần giao, kho con của nó, hoặc cùng một kho tổng (kho thường và kho lỗi)."""
    if warehouse.id in get_descendant_ids(db, po_warehouse.id):
        return True
    return bool(warehouse.parent_id) and warehouse.parent_id == po_warehouse.parent_id


def _check_deliveries_legacy(db: Session, ctx: DocContext, mine: dict, first_line: dict, deliveries: dict,
                             items: dict) -> list[Issue]:
    """Luật 12, 24, nửa kho của luật 26 cho phiếu cũ không theo ĐMH (mã 0)."""
    doc = ctx.doc
    delivery_ids = set(mine)
    received = _posted_qty_by_delivery(db, delivery_ids, REASON_PURCHASE, doc.id)
    returned = _posted_qty_by_delivery(db, delivery_ids, REASON_SUPPLIER_RETURN, doc.id)
    out = []
    for delivery_id, qty in mine.items():
        line = first_line[delivery_id]
        product = ctx.products.get(line.product_id)
        code = product.code if product else line.product_code
        delivery = deliveries.get(delivery_id)
        if delivery is None:
            out.append(_block(12, f"Lần giao của mã {code} không còn trên đơn mua hàng", line.line_no))
            continue
        got, back = received.get(delivery_id, Decimal("0")), returned.get(delivery_id, Decimal("0"))
        if ctx.reason_code == REASON_PURCHASE:
            limit = Decimal(delivery.received_qty or 0)
            total = got + qty - back
            if total > limit:
                item = items.get(delivery.po_item_id)
                po_unit = ((item.unit if item else "") or "").strip().casefold()
                #  Đơn vị tồn theo id như dòng phiếu (plan Kho `261224-don-vi-ton-theo-id` bước 5), không theo chữ `unit`.
                stock_unit_id = ctx.stock_unit_ids.get(product.id) if product else None
                stock_unit = db.get(Unit, stock_unit_id) if stock_unit_id else None
                same_unit = stock_unit is not None and po_unit == (stock_unit.name or "").strip().casefold()
                message = (f"Mã {code}: lần giao đã nhận {limit.normalize():f}, các phiếu nhập kho đã có "
                           f"{(got - back).normalize():f}, phiếu này thêm {qty.normalize():f} là vượt")
                out.append(_block(12, message, line.line_no) if same_unit
                           else _warn(12, message + " (đơn vị của đơn mua hàng khác đơn vị tồn, kiểm lại)", line.line_no))
            if (delivery.warehouse_code or "").strip() and ctx.warehouse is not None:
                po_warehouse = db.query(Warehouse).filter(Warehouse.code == delivery.warehouse_code).first()
                if po_warehouse is not None and ctx.warehouse.id not in get_descendant_ids(db, po_warehouse.id):
                    out.append(_warn(26, f"Mã {code}: kho của phiếu khác kho ghi trên lần giao ({warehouse_label(db, po_warehouse)})",
                                     line.line_no))
        elif back + qty > got:
            out.append(_block(24, f"Mã {code}: trả nhà cung cấp {(back + qty).normalize():f} nhiều hơn đã nhập kho của lần "
                                  f"giao ({got.normalize():f})", line.line_no))
    return out


def _check_opening(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 25: mỗi kho + công ty chỉ một phiếu nhập tồn ban đầu đã xác nhận."""
    doc = ctx.doc
    if ctx.is_reversal or ctx.reason_code != REASON_OPENING:
        return []
    other = (db.query(StockDoc.code).filter(
        StockDoc.reason_id == doc.reason_id, StockDoc.warehouse_id == doc.warehouse_id, StockDoc.company_id == doc.company_id,
        StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None), StockDoc.id != doc.id).first())
    if other:
        return [_block(25, f"Kho này của công ty đã có phiếu nhập tồn ban đầu ({other[0]}); hủy phiếu đó hoặc lập phiếu điều chỉnh")]
    return []


def _check_people(ctx: DocContext, actor_id: int, enforce_maker_checker: bool) -> list[Issue]:
    """Luật 21 (người xác nhận khác người lập) và nửa người nhận của luật 26.

    phase-02 mục 5.6 (bản rà G15, lượt 2 N-c): thêm phiếu chuyển có KHO NHẬN là kho con Hủy, xét theo kho nhận chứ không theo
    loại nhập xuất, để phiếu lập tay vào Hủy với loại khác không lọt."""
    doc, out = ctx.doc, []
    needs_checker = bool(_checked_doc_kind(doc, ctx.reason_code, ctx.to_warehouse))
    if (enforce_maker_checker and needs_checker and not doc.is_auto and not ctx.is_reversal
            and doc.created_by and doc.created_by == actor_id and distinct_confirmer_required()):
        out.append(_block(21, "Phiếu điều chỉnh, phiếu xuất hủy và phiếu chuyển vào kho Chờ hủy phải do người khác người lập xác "
                              "nhận"))
    if ctx.reason_code in REASONS_NEED_RECEIVER and not (doc.receiver_name or "").strip() and not ctx.is_reversal:
        out.append(_warn(26, "Phiếu xuất cho tặng, mẫu thử chưa ghi người nhận"))
    return out


def _checked_doc_kind(doc: StockDoc, reason_code: str, to_warehouse: Warehouse | None) -> str:
    """Phiếu nào phải do người khác người lập xác nhận (luật 21): tên loại phiếu để nêu trong câu, chuỗi rỗng = không cần."""
    if int(doc.doc_type) == int(StockDocType.ADJUSTMENT):
        return "phiếu điều chỉnh"
    if reason_code == REASON_SCRAP:
        return "phiếu xuất hủy"
    if (int(doc.doc_type) == int(StockDocType.TRANSFER) and to_warehouse is not None
            and int(to_warehouse.sub_kind or 0) == int(SubWarehouseKind.SCRAP)):
        return "phiếu chuyển vào kho Chờ hủy"
    return ""


def maker_checker_confirm_error(db: Session, doc: StockDoc, actor_id: int) -> str | None:
    """Câu cho nút *Xác nhận* mờ ở màn phiếu (demo kho 21/12, N18): người đang xem là người lập phiếu nháp mà luật 21 bắt
    người khác xác nhận. Cùng điều kiện với `_check_people`; đường xác nhận vẫn tự chặn. None = không chặn."""
    if (int(doc.status) != int(StockDocStatus.DRAFT) or doc.is_auto or doc.reverses_doc_id
            or not doc.created_by or doc.created_by != actor_id or not distinct_confirmer_required()):
        return None
    reason = db.get(StockReason, doc.reason_id) if doc.reason_id else None
    to_warehouse = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    kind = _checked_doc_kind(doc, reason.code if reason else "", to_warehouse)
    return f"Người lập không tự xác nhận {kind}; nhờ người khác có quyền xác nhận" if kind else None


def _check_ref_lines(db: Session, ctx: DocContext) -> list[Issue]:
    """Dòng phiếu gốc (`ref_line_id`) của phiếu trả nhà cung cấp, phiếu điều chỉnh giá trị: phải là dòng của một phiếu NHẬP đã
    xác nhận, chưa hủy, CÙNG công ty và CÙNG mã. Thiếu chốt này thì giá nhập của công ty khác lộ qua xem trước và bị ghi sai vào
    sổ (lượt rà độc lập 11/12/2026)."""
    if ctx.is_reversal:
        return []
    ids = {ln.ref_line_id for ln in ctx.lines if ln.ref_line_id}
    if not ids:
        return []
    rows = {line.id: (line, doc) for line, doc in db.query(StockDocLine, StockDoc)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id).filter(StockDocLine.id.in_(ids)).all()}
    from .transit_service import is_send_doc
    from .warehouse_tree import is_transit_sub

    #  phase-02 mục 5.6 (luật 18 sửa): phiếu ở kho con Đang vận chuyển (phiếu nhận, hao hụt, điều chỉnh giá trị) trỏ dòng PHIẾU GỬI.
    at_transit = is_transit_sub(db, ctx.warehouse)
    out = []
    for line in ctx.lines:
        if not line.ref_line_id:
            continue
        found = rows.get(line.ref_line_id)
        common = (found is not None and found[1].company_id == ctx.doc.company_id and found[0].product_id == line.product_id
                  and int(found[1].status) == int(StockDocStatus.POSTED) and found[1].reverses_doc_id is None)
        ok = common and (int(found[1].doc_type) == int(StockDocType.RECEIPT) or (at_transit and is_send_doc(found[1])))
        if not ok:
            what = "phiếu nhập hoặc phiếu gửi" if at_transit else "phiếu nhập"
            out.append(_block(18, f"Dòng phiếu gốc phải là dòng của một {what} đã xác nhận, chưa hủy, cùng công ty và cùng mã",
                              line.line_no))
    return out


def _check_backdate(ctx: DocContext) -> list[Issue]:
    """Luật 19 nửa chặn: ngày của phiếu sớm hơn hôm nay quá số ngày cấu hình thì chỉ người có quyền chốt sổ kho xác nhận được.

    Phiếu hủy được miễn (hủy theo ngày gốc là việc của quyền hủy). Ghi lùi trong hạn vẫn chỉ cảnh báo như cũ.
    """
    limit = backdate_limit_days()
    if ctx.is_reversal or ctx.may_backdate or limit <= 0:
        return []
    earliest = vn_today() - timedelta(days=limit)
    if ctx.doc.doc_date >= earliest:
        return []
    return [_block(19, f"Ngày của phiếu ({ctx.doc.doc_date:%d/%m/%Y}) sớm hơn hôm nay quá {limit} ngày; chỉ người có quyền "
                       f"chốt sổ kho xác nhận được, hoặc sửa ngày từ {earliest:%d/%m/%Y} trở đi")]


def _check_transfer_kind(ctx: DocContext) -> list[Issue]:
    """Luật 32 (plan bản 0.5 mục 4.1, 05-man-hinh D15): *ghi nhận nội bộ* và *chuyển lỗi / hủy* chỉ trong cùng một kho vật lý;
    ghi nhận nội bộ không đưa hàng vào kho con Lỗi / Hủy; đưa hàng vào Lỗi / Hủy cùng kho vật lý phải là phiếu chuyển lỗi / hủy
    và có ghi lý do. Phiếu hủy được miễn."""
    from app.core.stock_codes import SUB_KIND_TO_DEFECT

    from .doc_service import expected_transfer_kind, same_site

    doc = ctx.doc
    kind = int(doc.transfer_kind or 0)
    if ctx.is_reversal:
        return []
    if int(doc.doc_type) != int(StockDocType.TRANSFER):
        return [_block(32, "Chỉ phiếu chuyển mới có kiểu ghi nhận nội bộ, chuyển lỗi / hủy, gửi đi, nhận chuyển tới")] if kind else []
    local_kinds = (int(TransferKind.INTERNAL), int(TransferKind.TO_DEFECT))
    if kind in local_kinds and not same_site(ctx.warehouse, ctx.to_warehouse):
        return [_block(32, "Ghi nhận nội bộ và phiếu chuyển lỗi / hủy chỉ dùng giữa hai ngăn của cùng một kho vật lý")]
    #  phase-02 mục 11.6: ghi nhận nội bộ chỉ cấm khi ĐƯA hàng vào Lỗi / Hủy; lấy ra khỏi Lỗi được; ra khỏi Hủy do luật 35 chặn.
    if (kind == int(TransferKind.INTERNAL) and ctx.to_warehouse is not None
            and int(ctx.to_warehouse.sub_kind or 0) in SUB_KIND_TO_DEFECT):
        return [_block(32, "Đưa hàng vào ngăn Lỗi, Hủy phải lập phiếu chuyển lỗi / hủy, không ghi nhận nội bộ")]
    if kind != expected_transfer_kind(doc, ctx.warehouse, ctx.to_warehouse):
        return [_block(32, "Kiểu phiếu chuyển không khớp kho đi, kho nhận (chuyển lỗi / hủy, gửi đi qua Đang vận chuyển); lưu lại "
                           "phiếu để máy xếp lại kiểu phiếu")]
    if kind == int(TransferKind.TO_DEFECT) and not (doc.note or "").strip():
        return [_block(32, "Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)")]
    return []


SCRAP_EXIT_ONLY = "Hàng ở ngăn Chờ hủy chỉ ra bằng phiếu xuất hủy kèm biên bản; không chuyển ngược lại được"


def _check_scrap_exit(ctx: DocContext) -> list[Issue]:
    """Luật 35 (phase-02 mục 11.4): kho đi là kho con Hủy thì chỉ phiếu xuất loại *Xuất hủy* (`XUAT_HUY`) hoặc phiếu điều chỉnh.
    Phiếu hủy được miễn (cổng hủy phiếu vào Hủy là quyền `stock_scrap.cancel` ở đường hủy); phiếu nhập là hàng VÀO, không xét."""
    if ctx.is_reversal or ctx.warehouse is None or int(ctx.warehouse.sub_kind or 0) != int(SubWarehouseKind.SCRAP):
        return []
    doc_type = int(ctx.doc.doc_type)
    if doc_type in (int(StockDocType.ADJUSTMENT), int(StockDocType.RECEIPT)):
        return []
    if doc_type == int(StockDocType.ISSUE) and ctx.reason_code == REASON_SCRAP:
        return []
    return [_block(35, SCRAP_EXIT_ONLY)]


def _check_reason_bin(ctx: DocContext) -> list[Issue]:
    """Luật 40 (cảnh báo, plan 261219 ô chọn kho theo kho vật lý mục 6 ý 4): phiếu xuất, chuyển, điều chỉnh lấy hàng ở ngăn khác
    ngăn đi của loại nhập xuất (phiếu nháp cũ lập trước khi máy suy ngăn, hoặc gọi thẳng API với một ngăn). Không chặn. Miễn
    phiếu hủy, phiếu máy sinh, kho cũ chưa xếp loại ngăn."""
    from .warehouse_tree import sub_kind_label

    doc, reason, source = ctx.doc, ctx.reason, ctx.warehouse
    if (ctx.is_reversal or doc.is_auto or int(doc.doc_type) == int(StockDocType.RECEIPT) or reason is None
            or not reason.from_sub_kind or source is None or not int(source.sub_kind or 0)
            or int(source.sub_kind) == int(reason.from_sub_kind)):
        return []
    return [_warn(40, f"Loại {reason.name} lấy hàng ở ngăn {sub_kind_label(int(reason.from_sub_kind))}, phiếu đang lấy ở ngăn "
                      f"{sub_kind_label(int(source.sub_kind))}; chọn lại Kho hoặc Loại nhập xuất rồi lưu để máy đặt đúng ngăn")]


SCRAP_ENTRY_ONLY = "Hàng vào kho Chờ hủy phải đi bằng phiếu hủy (Chuyển chờ hủy)"


def _check_scrap_entry(ctx: DocContext) -> list[Issue]:
    """Luật 39 (plan 261216 mục 2.4, 7 điểm 10): phiếu nhập, hoặc phiếu điều chỉnh có dòng tăng, vào kho con Hủy: chặn. Đường vào
    Hủy duy nhất là phiếu chuyển dạng hủy (luật 32). Miễn: phiếu hủy, phiếu máy sinh (`is_auto`, ví dụ điều chỉnh giá theo ĐMH),
    loại nhập tồn ban đầu, dòng kiểm kê (`book_qty` có giá trị)."""
    doc = ctx.doc
    if (ctx.is_reversal or doc.is_auto or ctx.reason_code == REASON_OPENING or ctx.warehouse is None
            or int(ctx.warehouse.sub_kind or 0) != int(SubWarehouseKind.SCRAP)):
        return []
    doc_type = int(doc.doc_type)
    if doc_type == int(StockDocType.RECEIPT):
        return [_block(39, SCRAP_ENTRY_ONLY)]
    if doc_type == int(StockDocType.ADJUSTMENT):
        for line in ctx.lines:
            if line.book_qty is None and Decimal(str(line.qty or 0)) > 0:
                return [_block(39, SCRAP_ENTRY_ONLY, line.line_no)]
    return []


# ── Chuyển hai bước (phase-02 mục 5.6) ───────────────────────────────────────────────────────────────

def _check_two_step(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 33: phiếu chuyển giữa hai kho con thuộc hai kho vật lý THƯỜNG khác nhau phải đi qua Đang vận chuyển. Kho đi là kho con
    của Kho cảng giữ một bước; phiếu hủy được miễn (phiếu một bước cũ vẫn hủy được)."""
    from .warehouse_tree import is_normal_site_sub, parent_site

    doc = ctx.doc
    if ctx.is_reversal or int(doc.doc_type) != int(StockDocType.TRANSFER):
        return []
    if not (is_normal_site_sub(db, ctx.warehouse) and is_normal_site_sub(db, ctx.to_warehouse)):
        return []
    if parent_site(db, ctx.warehouse).id == parent_site(db, ctx.to_warehouse).id:
        return []
    return [_block(33, "Chuyển giữa hai kho vật lý đi hai bước; bấm Lưu để máy chuyển phiếu sang dạng gửi qua Đang vận chuyển")]


def _check_transit(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 23: phiếu ra khỏi kho con Đang vận chuyển, phiếu điều chỉnh ở đó, và phiếu gửi phải có kho đến; không phiếu nhập thẳng
    vào đó. Phiếu hủy được miễn.

    Ở `/confirm` hàm xác nhận đã khóa đầu phiếu gửi (`transit_service.lock_send_doc`) trước khi gọi luật, nên số đếm ở đây là số
    sau khóa."""
    from .transit_service import is_send_doc, matches_receiving_side, send_line_states
    from .warehouse_tree import is_transit_sub, parent_site

    doc = ctx.doc
    if ctx.is_reversal:
        return []
    doc_type = int(doc.doc_type)
    if is_send_doc(doc):
        return [] if doc.dest_warehouse_id else [_block(23, "Phiếu gửi qua Đang vận chuyển chưa có kho đến; chọn Kho đến rồi lưu")]
    if not is_transit_sub(db, ctx.warehouse):
        return []
    if doc_type == int(StockDocType.RECEIPT):
        #  Bản rà phần A, N4: hàng chỉ vào Đang vận chuyển bằng phiếu gửi; phiếu nhập thẳng làm hàng trên đường không thuộc chuyến nào.
        return [_block(23, "Không lập phiếu nhập thẳng vào kho Đang vận chuyển; hàng vào đó chỉ bằng phiếu gửi")]
    out: list[Issue] = []
    if doc_type == int(StockDocType.ADJUSTMENT):
        for line in ctx.lines:
            if Decimal(str(line.qty or 0)) != 0 or line.book_qty is not None:
                out.append(_block(23, "Không điều chỉnh số lượng ở kho Đang vận chuyển; hàng thiếu thừa trên đường ghi khi nhận "
                                      "(hao hụt) hoặc ở kho đi", line.line_no))
            elif not line.ref_line_id:
                out.append(_block(23, "Điều chỉnh giá trị ở kho Đang vận chuyển phải trỏ dòng phiếu gửi (cột dòng phiếu gốc)",
                                  line.line_no))
        refs = {ln.ref_line_id for ln in ctx.lines if ln.ref_line_id}
        ref_lines = {r.id: r for r in db.query(StockDocLine).filter(StockDocLine.id.in_(refs)).all()} if refs else {}
        #  Bản rà phần A, C3: dòng điều chỉnh phải nằm đúng dòng tồn phía nhận của dòng gửi nó trỏ, ở đúng kho con Đang vận chuyển
        #  của phiếu gửi, cùng công ty; không thì tiền vào dòng tồn của chuyến khác mà tính cho chuyến này.
        for line in ctx.lines:
            sent = ref_lines.get(line.ref_line_id) if line.ref_line_id else None
            send = db.get(StockDoc, sent.doc_id) if sent is not None else None
            if not is_send_doc(send):
                continue          # luật 18 đã chặn dòng gốc không phải dòng phiếu gửi
            label = send.doc_no or send.code
            if doc.warehouse_id != send.to_warehouse_id or int(doc.company_id or 0) != int(send.company_id or 0):
                out.append(_block(23, f"Dòng {line.line_no}: điều chỉnh phải ở đúng kho Đang vận chuyển và công ty của phiếu gửi "
                                      f"{label}", line.line_no))
            if not matches_receiving_side(sent, line):
                out.append(_block(23, f"Dòng {line.line_no}: mã, thương hiệu, tình trạng hàng, lô, chủ hàng phải đúng phía nhận của "
                                      f"dòng gửi {sent.line_no} phiếu {label}", line.line_no))
        for ref_line in ref_lines.values():
            send = db.get(StockDoc, ref_line.doc_id)
            if not is_send_doc(send):
                continue
            state = send_line_states(db, send, exclude_doc_id=doc.id, lock=ctx.lock).get(ref_line.id)
            if state is not None and state.remaining <= 0:
                line_no = next(ln.line_no for ln in ctx.lines if ln.ref_line_id == ref_line.id)
                out.append(_block(23, f"Dòng gửi của phiếu {send.doc_no or send.code} đã nhận hết, không còn hàng ở Đang vận "
                                      "chuyển để điều chỉnh giá trị", line_no))
        return out
    if doc_type not in (int(StockDocType.TRANSFER), int(StockDocType.ISSUE)):
        return []
    send = (db.get(StockDoc, doc.source_id) if int(doc.source_type or 0) == int(StockSourceType.STOCK_DOC) and doc.source_id
            else None)
    if not is_send_doc(send) or int(send.status) != int(StockDocStatus.POSTED):
        return [_block(23, "Phiếu ra khỏi Đang vận chuyển phải có chứng từ gốc là một phiếu gửi đã xác nhận, chưa hủy")]
    if int(send.company_id or 0) != int(doc.company_id or 0):
        out.append(_block(23, "Phiếu ra khỏi Đang vận chuyển phải cùng công ty với phiếu gửi"))
    if doc.doc_date < send.doc_date:
        out.append(_block(23, f"Ngày phiếu không được sớm hơn ngày phiếu gửi ({send.doc_date:%d/%m/%Y})"))
    if doc_type == int(StockDocType.ISSUE) and not (ctx.reason is not None and ctx.reason.is_loss):
        out.append(_block(23, "Phiếu xuất ra khỏi Đang vận chuyển chỉ dùng loại hao hụt"))
    if doc_type == int(StockDocType.TRANSFER):
        dest_site = parent_site(db, db.get(Warehouse, send.dest_warehouse_id)) if send.dest_warehouse_id else None
        if dest_site is not None and parent_site(db, ctx.to_warehouse) is not None \
                and parent_site(db, ctx.to_warehouse).id != dest_site.id:
            out.append(_block(23, f"Ngăn nhận phải thuộc kho đến {dest_site.name} của phiếu gửi"))
    states = send_line_states(db, send, exclude_doc_id=doc.id, lock=ctx.lock)
    used: dict[int, Decimal] = {}
    for line in ctx.lines:
        state = states.get(line.ref_line_id) if line.ref_line_id else None
        if state is None:
            out.append(_block(23, f"Dòng {line.line_no}: phải trỏ một dòng của phiếu gửi {send.doc_no or send.code}",
                              line.line_no))
            continue
        sent = state.line
        if not matches_receiving_side(sent, line):
            out.append(_block(23, f"Dòng {line.line_no}: mã, thương hiệu, tình trạng hàng, lô, chủ hàng phải đúng phía nhận của dòng "
                                  "gửi", line.line_no))
        used[sent.id] = used.get(sent.id, Decimal("0")) + Decimal(str(line.qty or 0))
        if used[sent.id] > state.remaining:
            out.append(_block(23, f"Dòng {line.line_no}: mã {line.product_code} nhận và hao hụt vượt số còn phải nhận "
                                  f"({state.remaining.normalize():f})", line.line_no))
    return out


def _check_transit_warnings(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 34 (cảnh báo): phiếu gửi tới kho của công ty khác, thủ kho kho đến gán cho công ty khác, kho đến thiếu kho con Giữ hộ
    cho hàng giữ hộ. Phiếu hủy được miễn."""
    from app.modules.catalog.model import WarehouseKeeper

    from .transit_service import is_send_doc
    from .warehouse_tree import parent_site, sub_of_kind

    doc = ctx.doc
    if ctx.is_reversal or not is_send_doc(doc) or not doc.dest_warehouse_id:
        return []
    dest = db.get(Warehouse, doc.dest_warehouse_id)
    site = parent_site(db, dest)
    if site is None:
        return []
    out = []
    owner_company = int(site.company_id or 0)
    if owner_company and owner_company != int(doc.company_id or 0):
        out.append(_warn(34, f"Kho đến {site.name} thuộc công ty khác công ty của phiếu: đây là bán hàng nội bộ, cần hóa đơn"))
    keepers = db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id == site.id).all()
    if keepers and all(int(k.company_id or 0) and int(k.company_id) != int(doc.company_id or 0) for k in keepers):
        out.append(_warn(34, f"Thủ kho {site.name} được gán cho công ty khác nên không thấy phiếu; quản lý kho của công ty phiếu "
                             "sẽ nhận"))
    held = any(int(ln.owner_type or StockOwner.OWN) != int(StockOwner.OWN) for ln in ctx.lines)
    if held and sub_of_kind(db, site.id, int(SubWarehouseKind.HELD)) is None:
        out.append(_warn(34, "Kho đến chưa có ngăn Giữ hộ; thủ kho kho đến phải thêm trước khi nhận"))
    return out


def _check_scrap_attachment(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 36 (cảnh báo, phase-02 mục 11.4): phiếu xuất hủy chưa đính kèm biên bản tiêu hủy."""
    from app.modules.attachment.model import FileLink

    doc = ctx.doc
    if ctx.is_reversal or int(doc.doc_type) != int(StockDocType.ISSUE) or ctx.reason_code != REASON_SCRAP:
        return []
    has_file = db.query(FileLink.id).filter(FileLink.entity == "stock_doc", FileLink.entity_id == doc.id).first()
    return [] if has_file else [_warn(36, "Phiếu xuất hủy chưa đính kèm biên bản tiêu hủy")]


SALE_REASONS = frozenset({"XUAT_BAN_NB", "XUAT_BAN_GC"})


def _check_sale_price(ctx: DocContext) -> list[Issue]:
    """Luật 44 (cảnh báo, đối chiếu vòng 2 mục C2): phiếu xuất bán nội bộ, xuất bán cho nơi gia công có dòng trống *Đơn giá bán*.
    Không chặn: giá hai bên duyệt có khi về sau; phiếu in ra để trống ô giá của dòng đó. Mỗi dòng một câu, nêu số dòng và mã."""
    doc = ctx.doc
    if ctx.is_reversal or int(doc.doc_type) != int(StockDocType.ISSUE) or ctx.reason_code not in SALE_REASONS:
        return []
    out = []
    for line in ctx.lines:
        if line.sale_price is None:
            product = ctx.products.get(line.product_id)
            code = product.code if product else line.product_code
            out.append(_warn(44, f"Dòng {line.line_no}, mã {code}: chưa có đơn giá bán; phiếu in ra để trống giá của dòng này",
                             line.line_no))
    return out


def check_doc_rules(db: Session, ctx: DocContext, actor_id: int, *, enforce_maker_checker: bool = True) -> list[Issue]:
    """Mọi luật kiểm trước khi tính tồn. Trả cả lỗi chặn lẫn cảnh báo; nơi gọi tách theo `level`."""
    issues = _check_header(ctx)
    issues += _check_backdate(ctx)
    issues += _check_warehouses(db, ctx)
    issues += _check_held_owner(db, ctx)
    issues += _check_period(db, ctx)
    issues += _check_lines(db, ctx)
    issues += _check_count_lines(ctx)
    issues += _check_ref_lines(db, ctx)
    issues += _check_deliveries(db, ctx)
    issues += _check_opening(db, ctx)
    issues += _check_people(ctx, actor_id, enforce_maker_checker)
    issues += _check_transfer_kind(ctx)
    issues += _check_two_step(db, ctx)
    issues += _check_transit(db, ctx)
    issues += _check_transit_warnings(db, ctx)
    issues += _check_scrap_attachment(db, ctx)
    issues += _check_scrap_exit(ctx)
    issues += _check_scrap_entry(ctx)
    issues += _check_reason_bin(ctx)
    issues += _check_sale_price(ctx)
    return issues
