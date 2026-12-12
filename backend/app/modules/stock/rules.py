"""Luật kiểm một phiếu kho lúc xác nhận (bao-CR-810) — mục 7 của `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md`.

Mỗi luật một hàm nhỏ, trả các `Issue` mức *chặn* hoặc *cảnh báo* kèm câu báo; `check_doc_rules` gom lại. Xem trước và xác nhận
cùng gọi hàm này. Luật 7 (tồn không âm), luật 19 (ghi lùi) do hàm xác nhận phiếu tự kiểm vì cần số tồn đang tính.

Chưa có ở bước này, thêm khi tới phần của nó: luật 6 nửa *mã theo lô phải có lô* và luật 20, 27 (chờ cột của phần Sản phẩm);
luật 15, 16, 17 (giữ hàng, pháp lý: K2); luật 22 (cặp phiếu nội bộ: L5); luật 23 (kho trung chuyển: L4).
"""
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.stock_codes import StockDocStatus, StockDocType, StockOwner, StockSourceType
from app.core.vn_time import vn_today
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids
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

    def as_dict(self) -> dict:
        return {"rule": self.rule, "level": self.level, "message": self.message, "line_no": self.line_no}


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


def _block(rule: int, message: str, line_no: int = 0) -> Issue:
    return Issue(rule, BLOCK, message, line_no)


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
    elif not ctx.reason.is_active and not ctx.is_reversal:
        out.append(_block(2, f"Loại nhập xuất \"{ctx.reason.name}\" đang ngưng dùng"))
    if doc.doc_date > vn_today():
        out.append(_block(9, "Ngày của phiếu không được ở tương lai"))
    if ctx.reason is not None and ctx.reason.needs_source and not ctx.is_reversal:
        has_source = int(doc.source_type or 0) != int(StockSourceType.NONE) and (doc.source_id or (doc.source_code or "").strip())
        if not has_source:
            out.append(_block(11, f"Loại \"{ctx.reason.name}\" bắt buộc có chứng từ gốc"))
    if int(doc.doc_type) == int(StockDocType.TRANSFER) and not doc.to_warehouse_id:
        out.append(_block(2, "Phiếu chuyển chưa có kho nhận"))
    return out


def _check_warehouses(ctx: DocContext) -> list[Issue]:
    """Luật 3: kho bật sổ kho sản xuất, đang dùng, không phải kho tổng. Phiếu hủy được miễn."""
    if ctx.is_reversal:
        return []
    out = []
    for label, warehouse in (("Kho", ctx.warehouse), ("Kho nhận", ctx.to_warehouse)):
        if warehouse is None:
            continue
        if warehouse.is_group:
            out.append(_block(3, f"{label} \"{warehouse.name}\" là kho tổng, không lập phiếu thẳng vào; chọn kho con"))
        elif not warehouse.uses_stock_ledger:
            out.append(_block(3, f"{label} \"{warehouse.name}\" chưa bật sổ kho sản xuất"))
        elif not warehouse.is_active:
            out.append(_block(3, f"{label} \"{warehouse.name}\" đang ngưng dùng"))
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
            out.append(_block(8, f"Tháng {ctx.doc.doc_date:%m/%Y} của kho \"{warehouse.name}\" đã chốt sổ"))
    return out


def _check_lines(ctx: DocContext) -> list[Issue]:
    """Luật 4, 5, 6, 10, 13, 14, 29 trên từng dòng."""
    doc, out = ctx.doc, []
    doc_type = int(doc.doc_type)
    for line in ctx.lines:
        n = line.line_no
        product = ctx.products.get(line.product_id)
        code = product.code if product else line.product_code
        stock_unit_id = ctx.stock_unit_ids.get(line.product_id)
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
                out.append(_block(10, f"Dòng chuyển của mã {code} chưa ghi tình trạng bên nhận", n))
            elif same:
                out.append(_block(10, f"Dòng chuyển của mã {code} không đổi kho, thương hiệu, tình trạng hay lô", n))
        if doc_type == int(StockDocType.RECEIPT) and not ctx.is_reversal:
            zero_cost = bool(ctx.reason and ctx.reason.is_zero_cost)
            own = int(line.owner_type) == int(StockOwner.OWN)
            if own and not zero_cost and not Decimal(line.unit_cost or 0):
                out.append(_warn(13, f"Mã {code} nhập chưa có giá; giá trị ghi 0, bổ sung sau bằng phiếu điều chỉnh giá trị", n))
        if doc_type == int(StockDocType.ISSUE) and line.lot_id and not ctx.is_reversal:
            lot = ctx.lots.get(line.lot_id)
            if lot is not None and lot.exp_date and lot.exp_date < doc.doc_date:
                out.append(_warn(14, f"Lô {lot.lot_no} của mã {code} đã quá hạn dùng", n))
            elif lot is not None and not lot.is_usable:
                out.append(_warn(14, f"Lô {lot.lot_no} của mã {code} đang đánh dấu không dùng được", n))
        if (doc_type == int(StockDocType.ADJUSTMENT) and not ctx.is_reversal and line.book_qty is not None
                and line.counted_qty is None):
            out.append(_block(29, f"Dòng {n}: mã {code} là dòng đếm nhưng chưa nhập số đếm", n))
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
            out.append(_block(30, f"Các dòng {numbers}: mã {code} trùng một dòng tồn (cùng thương hiệu, tình trạng, lô, chủ "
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


def _check_deliveries(db: Session, ctx: DocContext) -> list[Issue]:
    """Luật 12, 24, nửa kho của luật 26: phiếu nhập mua và phiếu trả nhà cung cấp so với lần giao của đơn mua hàng."""
    doc = ctx.doc
    if ctx.is_reversal or int(doc.source_type or 0) != int(StockSourceType.PURCHASE_ORDER):
        return []
    if ctx.reason_code not in (REASON_PURCHASE, REASON_SUPPLIER_RETURN):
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
                po_unit = ((delivery.ship_unit or (item.unit if item else "")) or "").strip().casefold()
                same_unit = bool(product) and po_unit == (product.unit or "").strip().casefold()
                message = (f"Mã {code}: lần giao đã nhận {limit.normalize():f}, các phiếu nhập kho đã có "
                           f"{(got - back).normalize():f}, phiếu này thêm {qty.normalize():f} là vượt")
                out.append(_block(12, message, line.line_no) if same_unit
                           else _warn(12, message + " (đơn vị của đơn mua hàng khác đơn vị tồn, kiểm lại)", line.line_no))
            if (delivery.warehouse_code or "").strip() and ctx.warehouse is not None:
                po_warehouse = db.query(Warehouse).filter(Warehouse.code == delivery.warehouse_code).first()
                if po_warehouse is not None and ctx.warehouse.id not in get_descendant_ids(db, po_warehouse.id):
                    out.append(_warn(26, f"Mã {code}: kho của phiếu khác kho ghi trên lần giao ({po_warehouse.name})",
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
    """Luật 21 (người xác nhận khác người lập) và nửa người nhận của luật 26."""
    doc, out = ctx.doc, []
    needs_checker = int(doc.doc_type) == int(StockDocType.ADJUSTMENT) or ctx.reason_code == REASON_SCRAP
    if (enforce_maker_checker and needs_checker and not doc.is_auto and not ctx.is_reversal
            and doc.created_by and doc.created_by == actor_id and distinct_confirmer_required()):
        out.append(_block(21, "Phiếu điều chỉnh và phiếu xuất hủy phải do người khác người lập xác nhận"))
    if ctx.reason_code in REASONS_NEED_RECEIVER and not (doc.receiver_name or "").strip() and not ctx.is_reversal:
        out.append(_warn(26, "Phiếu xuất cho tặng, mẫu thử chưa ghi người nhận"))
    return out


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
    out = []
    for line in ctx.lines:
        if not line.ref_line_id:
            continue
        found = rows.get(line.ref_line_id)
        ok = (found is not None and found[1].company_id == ctx.doc.company_id and found[0].product_id == line.product_id
              and int(found[1].doc_type) == int(StockDocType.RECEIPT) and int(found[1].status) == int(StockDocStatus.POSTED)
              and found[1].reverses_doc_id is None)
        if not ok:
            out.append(_block(18, "Dòng phiếu gốc phải là dòng của một phiếu nhập đã xác nhận, chưa hủy, cùng công ty và cùng mã",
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


def check_doc_rules(db: Session, ctx: DocContext, actor_id: int, *, enforce_maker_checker: bool = True) -> list[Issue]:
    """Mọi luật kiểm trước khi tính tồn. Trả cả lỗi chặn lẫn cảnh báo; nơi gọi tách theo `level`."""
    issues = _check_header(ctx)
    issues += _check_backdate(ctx)
    issues += _check_warehouses(ctx)
    issues += _check_period(db, ctx)
    issues += _check_lines(ctx)
    issues += _check_count_lines(ctx)
    issues += _check_ref_lines(db, ctx)
    issues += _check_deliveries(db, ctx)
    issues += _check_opening(db, ctx)
    issues += _check_people(ctx, actor_id, enforce_maker_checker)
    return issues
