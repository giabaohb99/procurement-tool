"""Phiếu kho NHÁP: tạo, sửa, xóa, đọc (bao-CR-810, bước L2).

Tệp này KHÔNG ghi sổ kho và bảng tồn; việc đó chỉ thuộc `posting_service.py`. Phiếu nháp nhận gần như mọi thứ (luật 1 ở mục 7
của thiết kế): ở đây chỉ kiểm thứ làm hỏng dữ liệu nếu để lọt (cột `_id` trỏ dòng không có, mã chưa có đơn vị tính). Luật
nghiệp vụ còn lại kiểm lúc xác nhận.
"""
from uuid import uuid4
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.product_codes import STOCK_CONDITION_LABELS
from app.core.stock_codes import (STOCK_DOC_STATUS_LABELS, STOCK_DOC_TYPE_LABELS, STOCK_OWNER_LABELS, SUB_KIND_TO_DEFECT,
                                  TRANSFER_KIND_LABELS, LotSource, PoSyncMode, StockDocStatus, StockDocType, StockSourceType,
                                  SubWarehouseKind, TransferKind, WarehouseLevel)
from app.core.vn_time import vn_today
from app.modules.catalog.model import Unit, Warehouse
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from . import lot_service, pack_spec, serial_service
from .model import StockDoc, StockDocLine, StockLot, StockReason

DRAFT_CODE_PREFIXES = {int(StockDocType.RECEIPT): "PN", int(StockDocType.ISSUE): "PX", int(StockDocType.TRANSFER): "PC",
                       int(StockDocType.ADJUSTMENT): "PD"}
#  Cột số lượng là DECIMAL(18,3): phần nguyên tối đa 15 chữ số.
MAX_QTY = Decimal(10) ** 15
ZERO = Decimal("0")
_LINE_FIELDS = ("brand_id", "condition", "lot_id", "owner_type", "owner_id", "to_brand_id", "to_condition", "to_lot_id", "qty",
                "pack_qty", "pack_size", "unit_cost", "amount", "sale_price", "source_line_id", "qty_requested",
                "entry_unit_id", "entry_qty", "entry_factor", "vat_rate", "sale_amount", "expense_amount", "ref_line_id",
                "aged_from", "counted_qty", "note")
_DOC_LABELS = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}
_STATUS_LABELS = {int(k): v for k, v in STOCK_DOC_STATUS_LABELS.items()}
_TRANSFER_KIND_LABELS = {int(k): v for k, v in TRANSFER_KIND_LABELS.items()}
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
_OWNER_LABELS = {int(k): v for k, v in STOCK_OWNER_LABELS.items()}


# ── Đơn vị tồn của mã ────────────────────────────────────────────────────────────────────────────────

def resolve_stock_unit(db: Session, product: Product, units: dict[int, Unit] | None = None) -> Unit | None:
    """Đơn vị tồn của một mã: đọc khóa ngoài `stock_unit_id` (duoc-CR-809), KHÔNG tra tên trong cột chữ `unit`, không có đường
    dự phòng theo chữ (A1 chốt 24/12/2026, plan Kho `261224-don-vi-ton-theo-id`). Id trống là mã chưa có đơn vị tồn.

    `units` là bảng tra {id: Unit} của `_unit_map` cho nơi gọi nhiều mã một lúc. Mọi nơi khác gọi hàm này.
    """
    unit_id = product.stock_unit_id
    if unit_id is None:
        return None
    if units is not None:
        return units.get(unit_id)
    return db.get(Unit, unit_id)


def _unit_map(db: Session) -> dict[int, Unit]:
    return {u.id: u for u in db.query(Unit).all()}


def missing_unit_message(code: str) -> str:
    """Câu báo chung khi mã chưa có đơn vị tồn (lưu phiếu, kiểm kê, nạp tồn đầu)."""
    return f"mã {code} chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm"


# ── Số phiếu ─────────────────────────────────────────────────────────────────────────────────────────

def placeholder_code() -> str:
    """Số giữ chỗ lúc chèn phiếu, trước khi có id; `assign_doc_code` thay ngay trong cùng giao dịch."""
    return f"tmp-{uuid4().hex}"[:30]


def assign_doc_code(doc: StockDoc) -> None:
    """Số phiếu = tiền tố loại phiếu + id năm chữ số (`PN00031`, `PX00032`), cấp một lần lúc tạo, giữ nguyên khi xác nhận.

    Chủ dự án chốt 11/12/2026 cho gọn: bỏ số tạm theo tháng và số chính thức liên tục theo công ty, loại phiếu, năm.
    Phiếu phải đã flush để có id.
    """
    doc.code = f"{DRAFT_CODE_PREFIXES[int(doc.doc_type)]}{int(doc.id):05d}"


# ── Kiểm tồn tại của các cột trỏ ─────────────────────────────────────────────────────────────────────

def _require(db: Session, model, row_id, message: str):
    if row_id is None:
        return None
    row = db.query(model).filter(model.id == row_id).first()
    if row is None:
        raise HTTPException(400, message)
    return row


def _check_header(db: Session, values: dict) -> None:
    _require(db, Company, values.get("company_id"), "Công ty không tồn tại")
    _require(db, Company, values.get("counter_company_id"), "Công ty bên kia không tồn tại")
    _require(db, Warehouse, values.get("warehouse_id"), "Kho không tồn tại")
    _require(db, Warehouse, values.get("to_warehouse_id"), "Kho nhận không tồn tại")
    _require(db, Warehouse, values.get("dest_warehouse_id"), "Kho đích của chuyến hàng không tồn tại")
    _require(db, Supplier, values.get("partner_id"), "Nhà cung cấp, nơi gia công không tồn tại")
    _require(db, StockReason, values.get("reason_id"), "Loại nhập xuất không tồn tại")


def apply_entry_unit(values: dict, old_line: StockDocLine | None = None, where: str = "Dòng") -> dict:
    """Đơn vị giao dịch: người lập gõ theo đơn vị trên chứng từ (20 cuộn, 1 cuộn = 5.000 cái, 1.500.000 một cuộn).

    Có `entry_qty` thì số vào kho (đơn vị tồn) theo luật giữ số sửa tay (hợp đồng API quy đổi đợt 2 mục 4, bản rà N2):
    1. `qty_overridden`: giữ `qty` gửi lên (10 Thùng × 24, đếm được 238);
    2. dòng đang có (`old_line`) mà đơn vị, số kiện, quy cách không đổi: giữ `qty` đang lưu, để bản giao diện cũ lưu lại không về 240;
    3. còn lại `entry_qty × entry_factor`.
    `entry_factor` None có đơn vị giao dịch là *không quy cách*: lưu 0, bắt buộc `qty_overridden`. Có `entry_unit_cost` thì tiền
    = `entry_qty × entry_unit_cost`, đơn giá = tiền ÷ số vào kho (N7). Không có `entry_qty` thì giữ số gõ thẳng theo đơn vị tồn.
    """
    values = dict(values)
    overridden = bool(values.pop("qty_overridden", False))
    entry_cost = values.pop("entry_unit_cost", None)
    #  PATCH chỉ gửi ô đổi: ô vắng của dòng đang có lấy theo dòng đó.
    unit_id = values.get("entry_unit_id", old_line.entry_unit_id if old_line is not None else None)
    raw = values["entry_factor"] if "entry_factor" in values else (old_line.entry_factor if old_line is not None else 1)
    no_pack = unit_id is not None and (raw is None or (old_line is not None and "entry_factor" not in values and not raw))
    factor = ZERO if no_pack else Decimal(str(raw or 1))
    if "entry_factor" in values or values.get("entry_qty") is not None:
        values["entry_factor"] = factor
    if values.get("entry_qty") is None:
        return values
    entry_qty = Decimal(str(values["entry_qty"]))
    if no_pack and not overridden:
        raise HTTPException(400, f"{where}: không quy cách thì gõ số vào kho")
    if overridden:
        qty = Decimal(str(values.get("qty") or 0))
    elif (old_line is not None and old_line.entry_qty is not None and old_line.entry_unit_id == unit_id
          and Decimal(str(old_line.entry_qty)) == entry_qty and Decimal(str(old_line.entry_factor or 0)) == factor):
        qty = Decimal(str(old_line.qty or 0))
    else:
        qty = entry_qty * factor
    if abs(qty) >= MAX_QTY:
        raise HTTPException(400, "Số lượng sau khi quy đổi theo hệ số quá lớn")
    values["qty"] = qty.quantize(Decimal("0.001"))
    if entry_cost is not None:
        #  Giữ ĐÚNG tổng tiền theo chứng từ (10.000 thùng × 50.000 = 500.000.000), không nhân lại từ đơn giá đã làm tròn.
        amount = (entry_qty * Decimal(str(entry_cost))).quantize(Decimal("0.01"))
        values["amount"] = amount
        values["unit_cost"] = ((abs(amount) / abs(values["qty"])) if values["qty"]
                               else Decimal(str(entry_cost)) / (factor or 1)).quantize(Decimal("0.0001"))
    return values


def _is_inbound_line(doc: StockDoc, values: dict) -> bool:
    """Dòng đưa hàng VÀO một dòng tồn theo thương hiệu người lập chọn: dòng phiếu nhập; dòng phiếu điều chỉnh tăng gõ tay (dòng đếm
    giữ thương hiệu của dòng tồn sổ, dòng giảm trừ đúng dòng đang có nên không đoán)."""
    doc_type = int(doc.doc_type)
    if doc_type == int(StockDocType.RECEIPT):
        return True
    if doc_type != int(StockDocType.ADJUSTMENT) or values.get("is_count_line") or values.get("counted_qty") is not None:
        return False
    try:
        return Decimal(str(values.get("qty") or 0)) > 0
    except (ArithmeticError, ValueError):
        return False


def _sync_lines(db: Session, doc: StockDoc, lines: list[dict], actor_id: int) -> None:
    """Thay cả bộ dòng của một phiếu nháp. Mã chưa có đơn vị tính thì chặn: dòng phiếu phải mang đơn vị tồn."""
    current = {line.id: line for line in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()}
    product_ids = {line["product_id"] for line in lines}
    products = ({p.id: p for p in db.query(Product).filter(Product.id.in_(product_ids)).all()} if product_ids else {})
    brand_ids = {v for line in lines for v in (line.get("brand_id"), line.get("to_brand_id")) if v is not None}
    lot_ids = {v for line in lines for v in (line.get("lot_id"), line.get("to_lot_id")) if v is not None}
    unit_ids = {line["entry_unit_id"] for line in lines if line.get("entry_unit_id") is not None}
    brands = {r[0] for r in db.query(ProductBrand.id).filter(ProductBrand.id.in_(brand_ids)).all()} if brand_ids else set()
    lots = dict(db.query(StockLot.id, StockLot.product_id).filter(StockLot.id.in_(lot_ids)).all()) if lot_ids else {}
    entry_unit_names = dict(db.query(Unit.id, Unit.name).filter(Unit.id.in_(unit_ids)).all()) if unit_ids else {}
    entry_units = set(entry_unit_names)
    units = _unit_map(db)
    dego_id: int | None = None      # id DEGO tra một lần cho cả phiếu (0 = danh mục chưa có), bản rà giá vòng 4 N17

    kept: set[int] = set()
    old_serials = serial_service.serials_by_line(db, current)
    serials: list[tuple[StockDocLine, list[str]]] = []     # seri gửi lên của từng dòng, ghi sau khi dòng mới có id
    for line_no, values in enumerate(lines, start=1):
        where = f"Dòng {line_no}"
        product = products.get(values["product_id"])
        if product is None:
            raise HTTPException(400, f"{where}: mã hàng không tồn tại")
        unit = resolve_stock_unit(db, product, units)
        if unit is None:
            raise HTTPException(400, f"{where}: {missing_unit_message(product.code)} trước khi lập phiếu")
        for key in ("brand_id", "to_brand_id"):
            if values.get(key) is not None and values[key] not in brands:
                raise HTTPException(400, f"{where}: thương hiệu không tồn tại")
        old_line = current.get(values.get("id"))
        if (values.get("brand_id") is None and _is_inbound_line(doc, values)
                and not (old_line is not None and old_line.book_qty is not None)):
            #  L3 (bản rà vòng 3 C4): dòng nhập bỏ trống thương hiệu thì lấy thương hiệu của mã, không có thì DEGO; cùng hàm với
            #  nhận theo ĐMH và nạp tồn ban đầu (`receipt_brand.resolve_receipt_brand`). Bản rà giá vòng 4 N15: cả dòng điều chỉnh
            #  tăng gõ tay (không phải dòng đếm).
            from .receipt_brand import find_default_brand_id, resolve_receipt_brand

            if dego_id is None and not product.brand_id:
                dego_id = find_default_brand_id(db) or 0
            brand_id = resolve_receipt_brand(db, product, default_id=dego_id)
            if brand_id is not None:
                values = {**values, "brand_id": brand_id}
        for key in ("lot_id", "to_lot_id"):
            if values.get(key) is not None and values[key] not in lots:
                raise HTTPException(400, f"{where}: lô không tồn tại")
            #  An toàn dữ liệu (bấm dev 4f67e69df, A1 29/12): lô phải là lô của chính mã trên dòng, ở mọi loại phiếu và nhận hàng
            #  (mọi đường lập phiếu đều qua hàm này).
            if values.get(key) is not None and lots[values[key]] != product.id:
                raise HTTPException(400, f"{where}: lô không thuộc mã {product.code}")
        if values.get("entry_unit_id") is not None and values["entry_unit_id"] not in entry_units:
            raise HTTPException(400, f"{where}: đơn vị giao dịch không tồn tại")

        line_id = values.get("id")
        if line_id is not None:
            line = current.get(line_id)
            if line is None:
                raise HTTPException(400, f"{where}: dòng không thuộc phiếu này")
            kept.add(line_id)
        else:
            line = StockDocLine(doc_id=doc.id, created_by=actor_id)
            db.add(line)
        if values.get("ref_line_id") is not None:
            ref = (db.query(StockDocLine.id).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
                   .filter(StockDocLine.id == values["ref_line_id"], StockDoc.company_id == doc.company_id).first())
            if ref is None or values["ref_line_id"] == line_id:
                raise HTTPException(400, f"{where}: dòng phiếu gốc không tồn tại trong các phiếu của công ty này")
        values = apply_entry_unit(values, current.get(line_id) if line_id is not None else None, where)
        if values.get("entry_unit_id") is not None and values.get("entry_qty") is not None:
            #  Hai ô in *Số thùng*, *Quy cách thùng* máy điền khi đơn vị đếm là Thùng (plan quy đổi mục 9).
            values.update(pack_spec.carton_fields(entry_unit_names.get(values["entry_unit_id"]), values["entry_qty"],
                                                  values["entry_factor"]))
        is_new = line_id is None
        line.line_no = line_no
        line.product_id, line.product_code, line.unit_id = product.id, product.code, unit.id
        #  Dòng ĐANG CÓ chỉ ghi các ô được gửi lên: màn nào không hiển thị ô nào (ngày hàng về của tồn ban đầu, lô, chủ hàng...)
        #  thì lưu lại phiếu cũng không làm mất ô đó (lượt rà giao diện 11/12/2026). Dòng mới thì ô không gửi lấy mặc định.
        before = {key: getattr(line, key) for key in ("brand_id", "to_brand_id", "lot_id", "to_lot_id")}
        for key in _LINE_FIELDS:
            if is_new or key in values:
                setattr(line, key, values.get(key))
        if int(doc.doc_type) == int(StockDocType.TRANSFER):
            #  Chuyển kho không đổi thương hiệu, không đổi lô (A1 chốt 14/12/2026; bản rà vòng 3 mục 1): ô bên nhận trống thì lấy
            #  bên gửi, ghi ngay lúc lưu để dòng phiếu đúng điều sẽ vào sổ (`posting_service._line_key` đọc thẳng ô bên nhận).
            #  Dòng đang theo bên gửi thì theo tiếp khi đổi bên gửi; ô bên nhận ghi rõ (phiếu *Chuyển thương hiệu*) thì giữ.
            for src, dst in (("brand_id", "to_brand_id"), ("lot_id", "to_lot_id")):
                #  Gửi lại đúng ô bên nhận cũ (biểu mẫu giữ nguyên ô không hiển thị) vẫn là *đang theo bên gửi* (bản rà vòng 4 N4-2).
                if getattr(line, dst) is None or (before[dst] == before[src] and values.get(dst, before[dst]) == before[dst]):
                    setattr(line, dst, getattr(line, src))
        _apply_lot_source(line, values, before["lot_id"], is_new)
        defaults = {"condition": 1, "owner_type": 1, "owner_id": 0, "source_line_id": 0, "qty": Decimal("0"),
                    "entry_factor": Decimal("1"), "note": ""}
        for key, default in defaults.items():
            if is_new or key in values:
                value = values.get(key)
                setattr(line, key, default if value is None or (key != "qty" and not value) else value)
        if line.entry_unit_id and values.get("entry_qty") is not None and values.get("entry_factor") == ZERO:
            line.entry_factor = ZERO            # không quy cách (hợp đồng quy đổi đợt 2 mục 1)
        line.expense_amount = None          # phần đưa vào chi phí chỉ do hàm xác nhận tính
        keeps_amount = (int(doc.doc_type) == int(StockDocType.ADJUSTMENT) and not line.qty) or (
            int(doc.doc_type) == int(StockDocType.RECEIPT) and line.entry_qty is not None)
        if not keeps_amount:
            line.amount = None
        _apply_count_mode(doc, line, values, is_new, where)
        if values.get("serial_nos") is not None:
            #  Hợp đồng seri mục 1, P4: không gửi thì giữ, gửi `[]` thì xóa hết.
            cleaned = serial_service.clean_line_serials(values["serial_nos"], where)
            if cleaned and line.book_qty is not None:
                raise HTTPException(400, f"{where}: dòng kiểm kê chưa ghi số seri")
            if (int(line.lot_source or 0) == int(LotSource.AUTO)
                    and [serial_service.serial_key(x) for x in cleaned] != [serial_service.serial_key(x) for x in old_serials.get(line_id, [])]):
                #  Bộ seri của dòng đổi (thêm, bớt, xóa hết) thì bỏ lô máy đã chọn: còn seri thì `fill_lots_by_serial` lấy lại theo sổ
                #  seri, hết seri thì chọn theo hạn (P1, V6). Seri không đổi thì giữ, kẻo mỗi lần lưu lại chia dòng khác đi.
                line.lot_id, line.lot_source = None, int(LotSource.NONE)
                if int(doc.doc_type) == int(StockDocType.TRANSFER):
                    line.to_lot_id = None
            serials.append((line, cleaned))
        if (int(doc.doc_type) == int(StockDocType.RECEIPT) and int(doc.po_sync_mode or 0) and line.source_line_id):
            #  bao-CR-810 (tài liệu Kho 03 mục 6.3): dòng nhập trỏ lần giao của ĐMH không mang giá lúc nháp; giá ĐMH điền lúc xác
            #  nhận. Người sửa phiếu không gõ được giá cho dòng này.
            line.unit_cost, line.amount = None, None
        line.updated_by = actor_id
    dropped = [line for line_id, line in current.items() if line_id not in kept]
    serial_service.delete_for_lines(db, [line.id for line in dropped])
    for line in dropped:
        db.delete(line)
    if dropped:
        #  Dòng bị bỏ thì gỡ luôn tệp của dòng. Đặt cuối hàm, sau mọi bước kiểm: tệp không còn ai dùng bị xóa khỏi kho lưu
        #  trữ ngay, nên không được để một lỗi kiểm phía sau làm lùi giao dịch mà tệp đã mất.
        from app.modules.attachment.service import delete_attachments_for

        delete_attachments_for(db, [("stock_doc_line", line.id) for line in dropped], commit=False)
    if serials:
        db.flush()
        for line, cleaned in serials:
            serial_service.save_line_serials(db, line, cleaned, actor_id)
        db.flush()
        serial_service.check_doc_total(db, doc.id)


def _apply_lot_source(line: StockDocLine, values: dict, old_lot_id: int | None, is_new: bool) -> None:
    """Ai chọn lô (08 mục 4, 4.1). Gửi `lot_source` thì theo đó (chọn *Không lô* là người chọn). Không gửi: dòng mới có lô là
    người chọn; dòng đang có đổi lô thì là người chọn, xóa lô thì về *chưa chọn* để máy chọn lại; không đổi lô thì giữ."""
    sent = values.get("lot_source")
    if sent is not None:
        source = int(sent)
    elif is_new or ("lot_id" in values and values["lot_id"] != old_lot_id):
        source = int(LotSource.USER) if line.lot_id is not None else int(LotSource.NONE)
    else:
        source = int(line.lot_source or 0)
    if source == int(LotSource.AUTO) and line.lot_id is None:
        source = int(LotSource.NONE)        # *máy chọn* mà không có lô là dữ liệu hỏng: cho máy chọn lại
    line.lot_source = source


def _apply_count_mode(doc: StockDoc, line: StockDocLine, values: dict, is_new: bool, where: str) -> None:
    """Kiểm kê bản nhẹ: dòng là DÒNG ĐẾM (có `book_qty`) hay dòng gõ chênh tay kiểu cũ.

    Gửi `is_count_line` thì theo đó; không gửi thì dòng có số đếm là dòng đếm, dòng đang có giữ nguyên loại. Tồn sổ và chênh của
    dòng đếm do `count_service.refresh_count_lines` tính ngay sau khi lưu; dòng đếm không mang số tiền người lập gõ.
    """
    wants_count = values.get("is_count_line")
    if wants_count is None:
        wants_count = line.counted_qty is not None or (not is_new and line.book_qty is not None)
    if not wants_count:
        line.book_qty = None
        line.counted_qty = None
        return
    if int(doc.doc_type) != int(StockDocType.ADJUSTMENT):
        raise HTTPException(400, f"{where}: số đếm, dòng đếm chỉ dùng cho phiếu điều chỉnh")
    if line.book_qty is None:
        line.book_qty = Decimal("0")
    line.amount = None


# ── Tạo, sửa, xóa phiếu nháp ─────────────────────────────────────────────────────────────────────────

#  Ô của dòng KHÔNG chép sang phiếu mới: id dòng; phần đưa vào chi phí do hàm xác nhận tính; giá đơn vị giao dịch không lưu.
#  Seri không chép (N3 hợp đồng seri): chép thì gần như chắc trùng, luật 41 báo cả phiếu.
_COPY_SKIP_LINE_KEYS = frozenset({"id", "expense_amount", "entry_unit_cost", "serial_nos"})


def _group_copy_source(db: Session, source: StockDoc, header: dict, lines: list[StockDocLine]) -> list[StockDocLine]:
    """Sao chép phiếu gốc của nhóm phiếu nhập tách theo kho con (plan 261216, bản rà gói A mục 3): chép đủ dòng của cả nhóm theo
    `line_no` gốc, đặt kho là kho vật lý và chi phí kèm là tổng của cả nhóm, để lần xác nhận sau máy xếp lại. Phiếu con chép như
    phiếu thường (chỉ dòng của nó, ở kho con của nó). `header` sửa tại chỗ."""
    from .receipt_split_service import group_docs, is_group_parent
    from .warehouse_tree import parent_site

    if int(source.doc_type) != int(StockDocType.RECEIPT) or not is_group_parent(db, source):
        return lines
    docs = group_docs(db, source)
    site = parent_site(db, db.get(Warehouse, source.warehouse_id))
    if site is not None:
        header["warehouse_id"] = site.id
    header["extra_cost"] = sum((Decimal(str(d.extra_cost or 0)) for d in docs), Decimal(0))
    return (db.query(StockDocLine).filter(StockDocLine.doc_id.in_([d.id for d in docs]))
            .order_by(StockDocLine.line_no, StockDocLine.id).all())


def copy_doc(db: Session, source: StockDoc, actor_id: int) -> StockDoc:
    """Sao chép một phiếu thành phiếu NHÁP mới, ngày hôm nay, cùng đầu phiếu và các dòng. Nơi gọi tự commit.

    Chép từ phiếu đã hủy thì phiếu mới ghi `replaces_doc_id` (*thay cho phiếu nào*), đúng việc *hủy rồi lập lại* của ERPNext.
    Không chép phiếu hủy (phiếu ngược của phiếu khác) vì lập lại nó là ghi ngược lần hai.
    """
    from .schema import StockDocCreate, StockDocLineIn

    if source.reverses_doc_id:
        raise HTTPException(400, "Không sao chép phiếu hủy; sao chép phiếu gốc nếu cần lập lại")
    mode = int(source.po_sync_mode or 0)
    if mode in (int(PoSyncMode.RECEIVING), int(PoSyncMode.FROM_PO)):
        #  bao-CR-810: phiếu của màn thủ kho, phiếu tự sinh từ ĐMH mang giá ĐMH; chép ra là lộ giá và cộng ĐMH lần hai.
        raise HTTPException(400, "Phiếu gắn với lần nhận của ĐMH nên không sao chép được. Sửa số thì bấm Sửa số nhận ở màn Nhận hàng "
                                 "(phiếu máy sinh theo đơn: Thu mua sửa số nhận trên ĐMH); chỉ ghi lần nhận mới khi hàng thật sự "
                                 "về thêm")
    if int(source.transfer_kind or 0) == int(TransferKind.RECEIVE) or is_receive_made(db, source):
        #  phase-02 mục 5.4: phiếu nhận, phiếu hao hụt do nút *Nhận hàng* lập trỏ đúng dòng gửi; chép ra là nhận hai lần.
        raise HTTPException(400, "Phiếu nhận, phiếu hao hụt của chuyến hàng không sao chép được; bấm Nhận hàng ở phiếu gửi")
    header = {key: getattr(source, key) for key in StockDocCreate.model_fields if key not in ("lines", "doc_date")
              and hasattr(source, key)}
    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == source.id).order_by(StockDocLine.line_no, StockDocLine.id).all()
    lines = _group_copy_source(db, source, header, lines)
    #  Phiếu mã 1 và mọi phiếu nhập (bao-CR-810 D19: giá nhập do máy điền lúc xác nhận): chép không kèm giá.
    skip = _COPY_SKIP_LINE_KEYS | ({"unit_cost", "amount"} if mode or int(source.doc_type) == int(StockDocType.RECEIPT) else set())
    line_keys = [k for k in StockDocLineIn.model_fields if k not in skip]
    payload = StockDocCreate(**header, lines=[{**{k: getattr(ln, k) for k in line_keys if hasattr(ln, k)},
                                               #  N16: chép đúng số vào kho đã sửa tay, không nhân lại; quy cách 0 là *không quy cách*.
                                               "qty_overridden": pack_spec.is_overridden(ln),
                                               "entry_factor": pack_spec.line_pack_info(ln, {})["entry_factor"],
                                               "is_count_line": ln.book_qty is not None,
                                               #  Số đếm là của lần đếm cũ: phiếu chép giữ dòng đếm, để trống số đếm.
                                               "counted_qty": None} for ln in lines])
    doc = create_doc(db, payload.model_dump(), actor_id)
    if int(source.status) == int(StockDocStatus.CANCELLED):
        doc.replaces_doc_id = source.id
        db.flush()
    return doc


def ensure_draft(doc: StockDoc, verb: str) -> None:
    if doc.is_auto:
        raise HTTPException(400, f"Phiếu do hệ thống sinh từ chứng từ khác, không {verb} ở đây; đổi ở chứng từ gốc")
    if int(doc.status) != int(StockDocStatus.DRAFT):
        raise HTTPException(400, f"Chỉ {verb} được phiếu nháp")


def create_doc(db: Session, data: dict, actor_id: int, *, from_receive: bool = False) -> StockDoc:
    """Tạo phiếu nháp (xem `_create_doc`); lưu hỏng thì gỡ lô vừa tạo từ số lô gõ thẳng."""
    created: list[int] = []
    with lot_service.drop_created_on_error(db, created):
        return _create_doc(db, data, actor_id, created, from_receive=from_receive)


def _create_doc(db: Session, data: dict, actor_id: int, created: list[int], *, from_receive: bool = False) -> StockDoc:
    """Tạo phiếu nháp kèm các dòng. Nơi gọi tự commit, và phải gọi hàm này TRƯỚC mọi lần ghi khác của giao dịch.

    `from_receive=True` chỉ cho đường *Nhận hàng* (`transit_receive_service`): được lập phiếu đi ra khỏi Đang vận chuyển.
    """
    values = dict(data)
    lines = values.pop("lines", None) or []
    source_sub_kind = values.pop("source_sub_kind", None)
    _check_header(db, values)
    #  Số lô gõ thẳng (Lô hàng đợt 1): tìm hoặc tạo lô TRƯỚC mọi lần ghi của phiếu (`ensure_lots` tự commit).
    created += lot_service.resolve_typed_lots(db, lines, doc_type=int(values.get("doc_type") or 0),
                                              warehouse_id=values.get("warehouse_id"), partner_id=values.get("partner_id"),
                                              actor_id=actor_id)
    values["doc_date"] = values.get("doc_date") or vn_today()
    if "po_sync_mode" not in values:
        values["po_sync_mode"] = default_po_sync_mode(db, values.get("source_type"), values.get("reason_id"))
    doc = StockDoc(**values, status=int(StockDocStatus.DRAFT), code=placeholder_code(), created_by=actor_id,
                   updated_by=actor_id)
    db.add(doc)
    db.flush()
    assign_doc_code(doc)
    _sync_lines(db, doc, lines, actor_id)
    db.flush()
    if not from_receive:
        apply_reason_bins(db, doc, values, source_sub_kind=source_sub_kind, previous_warehouse_id=None, reason_changed=False)
    route_via_transit(db, doc, frozenset(values), from_receive=from_receive)
    apply_sub_conditions(db, doc)
    apply_transfer_kind(db, doc)
    serial_service.drop_transit_serials(db, doc)
    if not from_receive:
        lot_service.fill_lots_by_expiry(db, doc)
    _refresh_counts(db, doc)
    return doc


#  Ô còn sửa được sau khi phiếu đã xác nhận (mục 4.4 và quy ước 3 ở mục 16 của thiết kế): chỉ là chữ để in và đối chiếu.
POSTED_EDITABLE_FIELDS = frozenset({"note", "print_note", "invoice_no", "invoice_date", "ext_order_code", "sales_order_code", "cost_note",
                                    "driver_name", "vehicle_no", "receiver_name", "deliverer_name", "delivery_address"})
#  Phiếu nhập máy sinh theo ĐMH đã xác nhận: chỉ mở hai ô hóa đơn để kế toán ghi khi hóa đơn về sau (A1 chốt 25/12).
AUTO_PO_EDITABLE_FIELDS = frozenset({"invoice_no", "invoice_date"})


def _is_auto_po_receipt(doc: StockDoc) -> bool:
    return (bool(doc.is_auto) and int(doc.status) == int(StockDocStatus.POSTED) and not doc.reverses_doc_id
            and int(doc.doc_type) == int(StockDocType.RECEIPT)
            and int(doc.source_type or 0) == int(StockSourceType.PURCHASE_ORDER))


def update_doc(db: Session, doc: StockDoc, values: dict, actor_id: int) -> StockDoc:
    """Sửa phiếu (xem `_update_doc`); lưu hỏng thì gỡ lô vừa tạo từ số lô gõ thẳng."""
    created: list[int] = []
    with lot_service.drop_created_on_error(db, created):
        return _update_doc(db, doc, values, actor_id, created)


def _update_doc(db: Session, doc: StockDoc, values: dict, actor_id: int, created: list[int]) -> StockDoc:
    """Sửa phiếu: nháp thì ghi các ô gửi lên; đã xác nhận thì chỉ nhận các ô chữ được phép. Nơi gọi tự commit."""
    values = dict(values)
    lines = values.pop("lines", None)
    source_sub_kind = values.pop("source_sub_kind", None)
    if _is_auto_po_receipt(doc):
        if lines is not None or source_sub_kind is not None or not set(values) <= AUTO_PO_EDITABLE_FIELDS:
            raise HTTPException(400, "Phiếu do máy sinh theo ĐMH: chỉ sửa được số và ngày hóa đơn; số lượng, giá đổi ở ĐMH")
        for key, value in values.items():
            setattr(doc, key, value if value is not None or key == "invoice_date" else "")
        doc.updated_by = actor_id
        db.flush()
        return doc
    if int(doc.status) == int(StockDocStatus.POSTED) and not doc.is_auto:
        from .rules import production_chain_block

        chain = production_chain_block(db, doc)       # phiếu nhận của phiếu gửi do Sản xuất sinh (A1 28/12)
        if chain:
            raise HTTPException(400, chain)
        locked = sorted(set(values) - POSTED_EDITABLE_FIELDS)
        if locked or lines is not None:
            raise HTTPException(400, "Phiếu đã xác nhận: chỉ sửa được ghi chú, số và ngày hóa đơn, mã đơn, tài xế, số xe, người nhận, "
                                     "người giao, địa chỉ giao. Muốn đổi số lượng, giá thì hủy phiếu rồi lập lại")
        if (int(doc.transfer_kind or 0) == int(TransferKind.TO_DEFECT) and "note" in values
                and not (values["note"] or "").strip()):
            raise HTTPException(400, "Phiếu chuyển lỗi / hủy phải giữ lý do (ô Ghi chú)")   # bản rà vòng 4 N4-4
        for key, value in values.items():
            setattr(doc, key, value if value is not None or key == "invoice_date" else "")   # ngày: null là xóa trắng
        doc.updated_by = actor_id
        db.flush()
        return doc
    ensure_draft(doc, "sửa")
    for key in ("company_id", "warehouse_id", "doc_date"):
        if key in values and values[key] is None:
            raise HTTPException(400, "Công ty, kho và ngày của phiếu không được để trống")
    _check_header(db, values)
    if lines is not None:     # số lô gõ thẳng: tìm hoặc tạo lô trước khi ghi gì vào phiếu (Lô hàng đợt 1)
        created += lot_service.resolve_typed_lots(
            db, lines, doc_type=int(values.get("doc_type") or doc.doc_type or 0),
            warehouse_id=values.get("warehouse_id", doc.warehouse_id),
            partner_id=values.get("partner_id", doc.partner_id), actor_id=actor_id)
        doc = db.get(StockDoc, doc.id)     # `ensure_lots` có thể đã commit: nạp lại phiếu
    old_key = (int(doc.source_type or 0), int(doc.reason_id or 0))
    previous_warehouse_id, previous_company_id = doc.warehouse_id, doc.company_id
    reason_changed = "reason_id" in values and int(values["reason_id"] or 0) != int(doc.reason_id or 0)
    for key, value in values.items():
        setattr(doc, key, value)
    #  Chỉ tính lại mã theo ĐMH khi chứng từ gốc hoặc loại nhập xuất THẬT SỰ đổi: phiếu nháp cũ mã 0 sửa ghi chú vẫn là mã 0
    #  (giữ luật cũ, tài liệu Kho 03 mục 13.3 điểm h).
    if (int(doc.po_sync_mode or 0) in (0, int(PoSyncMode.STOCK_SCREEN))
            and (int(doc.source_type or 0), int(doc.reason_id or 0)) != old_key):
        doc.po_sync_mode = default_po_sync_mode(db, doc.source_type, doc.reason_id)
    doc.updated_by = actor_id
    if lines is not None:
        old_lots = _line_lot_ids(db, doc.id)
        _sync_lines(db, doc, lines, actor_id)
        db.flush()
        lot_service.drop_orphan_lots(db, old_lots - _line_lot_ids(db, doc.id))   # dòng đổi sang lô khác: gỡ lô rác (mục 9.8)
    db.flush()
    apply_reason_bins(db, doc, values, source_sub_kind=source_sub_kind, previous_warehouse_id=previous_warehouse_id,
                      reason_changed=reason_changed)
    route_via_transit(db, doc, frozenset(values))
    apply_sub_conditions(db, doc)   # đổi kho cũng đổi tình trạng theo loại kho con mới
    apply_transfer_kind(db, doc)
    serial_service.drop_transit_serials(db, doc)
    if doc.warehouse_id != previous_warehouse_id or doc.company_id != previous_company_id:
        lot_service.reset_auto_lots(db, doc)      # lô máy chọn ở kho cũ không còn đúng: chọn lại ở kho mới
    lot_service.fill_lots_by_expiry(db, doc)
    _refresh_counts(db, doc)     # đổi ngày, kho, công ty cũng làm tồn sổ của dòng đếm đổi theo
    return doc


def _is_in_site_choice(db: Session, values: dict, site: Warehouse) -> bool:
    """Phiếu chuyển của loại có ngăn đến: kho đến GỬI LÊN lần này trống hoặc cùng kho vật lý thì là chuyển trong một kho. Kho
    đến cũ đang lưu không tính (đổi sang loại chuyển trong một kho thì giao diện ẩn ô Kho đến, máy đặt lại)."""
    from .warehouse_tree import parent_site

    chosen_id = values.get("dest_warehouse_id") or values.get("to_warehouse_id")
    if not chosen_id:
        return True
    chosen_site = parent_site(db, db.get(Warehouse, chosen_id))
    return chosen_site is not None and chosen_site.id == site.id


def apply_reason_bins(db: Session, doc: StockDoc, values: dict, *, source_sub_kind: int | None,
                      previous_warehouse_id: int | None, reason_changed: bool) -> None:
    """Loại nhập xuất quyết định ngăn đi và ngăn đến (plan `doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md` mục 4,
    6). Chạy TRƯỚC `route_via_transit`. Phiếu vẫn lưu ngăn ở `warehouse_id` như trước, nên sổ, xác nhận, hủy, in không đổi.

    Chỉ chạy với phiếu xuất, chuyển, điều chỉnh nháp lập tay: bỏ qua phiếu nhập, phiếu máy sinh (`is_auto`), phiếu hủy, ghi nhận
    nội bộ (nơi gọi bỏ qua đường *Nhận hàng*). Chạy khi ô Kho gửi lên là kho vật lý, khi loại nhập xuất vừa đổi, khi có
    `source_sub_kind`, hoặc phiếu chuyển của loại có ngăn đến đang thiếu kho nhận. Các đường đặt sẵn ngăn (chuyển hủy, ghi nhận nội
    bộ, phiếu tự sinh) gửi ngăn và không gửi `source_sub_kind` nên không bị ghi đè.

    Ngăn đi = ngăn đi của loại; loại để trống thì `source_sub_kind`; không gửi thì giữ ngăn đang lưu nếu cùng kho vật lý, còn lại
    Dùng được. Loại có ngăn đến (Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy) và kho đến gửi lên trống hoặc cùng kho vật
    lý: kho nhận = ngăn đến của cùng kho vật lý, một bước. Kho đến là kho vật lý khác: giữ cách cũ (`route_via_transit`).
    Kho thiếu ngăn cần: 400 (`resolve_doc_bin`).
    """
    from app.core.stock_codes import WarehouseType

    from .warehouse_tree import is_physical_site, parent_site, resolve_doc_bin

    doc_type = int(doc.doc_type)
    if (doc_type == int(StockDocType.RECEIPT) or int(doc.status) != int(StockDocStatus.DRAFT) or doc.is_auto
            or doc.reverses_doc_id or int(doc.transfer_kind or 0) == int(TransferKind.INTERNAL) or not doc.warehouse_id):
        return
    current = db.get(Warehouse, doc.warehouse_id)
    site = parent_site(db, current)
    if site is None or int(site.warehouse_type or 0) == int(WarehouseType.TRANSIT):
        return
    reason = db.get(StockReason, doc.reason_id) if doc.reason_id else None
    to_kind = reason.to_sub_kind if reason is not None and doc_type == int(StockDocType.TRANSFER) else None
    needs_target = bool(to_kind) and not doc.to_warehouse_id
    if not (("warehouse_id" in values and is_physical_site(current)) or reason_changed or source_sub_kind is not None
            or needs_target):
        return
    previous = db.get(Warehouse, previous_warehouse_id) if previous_warehouse_id else None
    previous_site = parent_site(db, previous)
    keep = (previous if previous is not None and previous.id != site.id and previous.is_active
            and previous_site is not None and previous_site.id == site.id else None)
    from_kind = (reason.from_sub_kind if reason is not None else None) or source_sub_kind
    if from_kind is None:
        from_kind = int(keep.sub_kind or 0) if keep is not None else 0
        from_kind = from_kind or int(SubWarehouseKind.USABLE)
    if keep is not None and int(keep.sub_kind or 0) == int(from_kind):
        source = keep            # kho có hai ngăn cùng loại: giữ đúng ngăn người lập đã chọn trước
    else:
        source = resolve_doc_bin(db, site.id, int(from_kind))
    doc.warehouse_id = source.id
    if to_kind and _is_in_site_choice(db, values, site):
        doc.to_warehouse_id, doc.dest_warehouse_id = resolve_doc_bin(db, site.id, int(to_kind)).id, None
    db.flush()


def _derived(db: Session, warehouse: Warehouse | None, current: int | None) -> int | None:
    """Tình trạng máy ghi theo loại kho con; `None` là giữ nguyên (kho cũ chưa xếp loại, kho con của Đang vận chuyển).
    Loại địa điểm đọc theo kho vật lý cha (bản rà cụm a, N-a), không theo cột của chính kho con."""
    from app.core.stock_codes import WarehouseType

    from .warehouse_tree import derive_condition, site_type_of

    if warehouse is None or site_type_of(db, warehouse) == int(WarehouseType.TRANSIT):
        return None
    return derive_condition(int(warehouse.sub_kind or 0), current)


def apply_sub_conditions(db: Session, doc: StockDoc) -> None:
    """bao-CR-810 phần A (plan mục 2.3, C3): loại kho con quyết định tình trạng của dòng; người dùng không chọn tay.

    Phiếu nhập, xuất, điều chỉnh: `condition` theo kho của phiếu. Phiếu chuyển: `condition` theo kho đi, `to_condition` theo kho
    nhận; kho nhận là Đang vận chuyển thì `to_condition` = `condition` (hàng đi đường giữ tình trạng ở kho đi; không giữ tình trạng
    nhận của Kho đến cũ khi đổi Kho đến, bản rà phần A N2). Kho cũ chưa xếp loại giữ nguyên như trước.
    """
    from .warehouse_tree import is_transit_sub

    if int(doc.status) != int(StockDocStatus.DRAFT):
        return
    source = db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None
    target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    is_transfer = int(doc.doc_type) == int(StockDocType.TRANSFER)
    into_transit = is_transfer and is_transit_sub(db, target)
    for line in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all():
        derived = _derived(db, source, line.condition)
        if derived is not None:
            line.condition = derived
        if into_transit:
            line.to_condition = line.condition
        elif is_transfer:
            to_derived = _derived(db, target, line.to_condition or line.condition)
            line.to_condition = to_derived if to_derived is not None else (line.to_condition or line.condition)
    db.flush()


def same_site(source: Warehouse | None, target: Warehouse | None) -> bool:
    """Hai kho con cùng một kho vật lý (cấp 2, cùng cha). Kho cũ chưa xếp (không cha) không tính là cùng."""
    return (source is not None and target is not None and source.parent_id is not None
            and source.parent_id == target.parent_id
            and int(source.level if source.level is not None else -1) == int(WarehouseLevel.SUB)
            and int(target.level if target.level is not None else -1) == int(WarehouseLevel.SUB))


def touches_defect(source: Warehouse | None, target: Warehouse | None) -> bool:
    """Kho con ĐẾN là Lỗi / Hủy, hoặc kho con ĐI là Hủy (phase-02 mục 11.6): lấy hàng ra khỏi Lỗi không còn là chuyển lỗi / hủy
    mà là ghi nhận nội bộ (hoặc phiếu chuyển thường khi lập tay)."""
    if target is not None and int(target.sub_kind or 0) in SUB_KIND_TO_DEFECT:
        return True
    return source is not None and int(source.sub_kind or 0) == int(SubWarehouseKind.SCRAP)


def needs_scrap_cancel(db: Session, doc: StockDoc) -> bool:
    """Phiếu chuyển đã xác nhận, không phải phiếu hủy, có kho nhận là kho con Hủy: hủy phiếu cần thêm `stock_scrap.cancel`
    (mục 11.5). Xét theo kho nhận, không theo kiểu phiếu, để phiếu cũ mã 0 vào Hủy cũng qua cổng (bản rà G14)."""
    if (int(doc.doc_type) != int(StockDocType.TRANSFER) or doc.reverses_doc_id or int(doc.status) != int(StockDocStatus.POSTED)
            or not doc.to_warehouse_id):
        return False
    target = db.get(Warehouse, doc.to_warehouse_id)
    return target is not None and int(target.sub_kind or 0) == int(SubWarehouseKind.SCRAP)


def expected_transfer_kind(doc: StockDoc, source: Warehouse | None, target: Warehouse | None) -> int:
    """Kiểu phiếu chuyển máy tự xếp (plan bản 0.5 mục 4.1; phase-02 mục 5.4: chỗ DUY NHẤT xếp mã). *Ghi nhận nội bộ* chỉ do
    đường ghi nhận đặt, giữ nguyên.

    Kho đi là kho con của Đang vận chuyển: *nhận chuyển tới* (4). Kho nhận là kho con của Đang vận chuyển và kho đi là kho con
    của kho vật lý thường: *gửi đi* (3). Cùng kho vật lý mà kho con đến HOẶC kho con đi là Lỗi / Hủy (đưa vào, hay lấy hàng
    sửa xong ra dùng) là *chuyển lỗi / hủy*: bắt lý do, qua bước xác nhận (bản rà vòng 4 N4-1, A1 chốt 14/12/2026). phase-02 mục
    11.6: chỉ kho con ĐẾN là Lỗi / Hủy, hoặc kho con ĐI là Hủy; lấy hàng ra khỏi Lỗi là phiếu chuyển thường."""
    from sqlalchemy.orm import object_session

    from .warehouse_tree import is_normal_site_sub, is_transit_sub

    if int(doc.doc_type) != int(StockDocType.TRANSFER):
        return int(TransferKind.NORMAL)
    db = object_session(source) if source is not None else None
    if db is not None and is_transit_sub(db, source):
        return int(TransferKind.RECEIVE)
    if db is not None and is_transit_sub(db, target) and is_normal_site_sub(db, source):
        return int(TransferKind.SEND)
    if int(doc.transfer_kind or 0) == int(TransferKind.INTERNAL):
        return int(TransferKind.INTERNAL)
    if same_site(source, target) and touches_defect(source, target):
        return int(TransferKind.TO_DEFECT)
    return int(TransferKind.NORMAL)


LEAVE_TRANSIT_ONLY_BY_RECEIVE = "Phiếu ra khỏi Đang vận chuyển chỉ lập bằng nút Nhận hàng ở phiếu gửi"


def is_receive_made(db: Session, doc: StockDoc) -> bool:
    """Dấu *lập bằng nút Nhận hàng* (phase-02 mục 5.1, bản rà N4): phiếu chuyển / phiếu xuất có chứng từ gốc là phiếu kho khác và
    kho đi là kho con của Đang vận chuyển. Phiếu điều chỉnh giá trị trỏ phiếu gửi KHÔNG phải phiếu nhận (bản rà phần A, C2).
    Không thêm cột."""
    from .transit_service import FOLLOWUP_TYPES
    from .warehouse_tree import is_transit_sub

    if (int(doc.source_type or 0) != int(StockSourceType.STOCK_DOC) or not doc.warehouse_id
            or int(doc.doc_type) not in FOLLOWUP_TYPES):
        return False
    return is_transit_sub(db, db.get(Warehouse, doc.warehouse_id))


def route_via_transit(db: Session, doc: StockDoc, sent: frozenset = frozenset(), *, from_receive: bool = False) -> None:
    """Máy xếp phiếu lúc lưu (phase-02 mục 5.4): CHỈ đặt kho (`to_warehouse_id`, `dest_warehouse_id`); mã kiểu phiếu do
    `apply_transfer_kind` ghi ngay sau.

    Kho đến người dùng chọn ở `dest_warehouse_id`; giao diện cũ chỉ gửi `to_warehouse_id` thì đó là Kho đến. `sent` là các ô
    vừa gửi lên (lúc sửa: ô không gửi giữ nguyên). Kho đi là kho con của Đang vận chuyển: chặn, trừ đường *Nhận hàng*.
    """
    from app.core.stock_codes import SubWarehouseKind, WarehouseType

    from .warehouse_tree import first_transit_sub, is_sub_of_type, is_transit_sub, parent_site, route_receipt_line

    if int(doc.status) != int(StockDocStatus.DRAFT) or doc.reverses_doc_id or not doc.warehouse_id:
        return
    doc_type = int(doc.doc_type)
    source = db.get(Warehouse, doc.warehouse_id)
    if is_transit_sub(db, source) and doc_type in (int(StockDocType.TRANSFER), int(StockDocType.ISSUE)):
        if not from_receive:
            raise HTTPException(400, LEAVE_TRANSIT_ONLY_BY_RECEIVE)
        return
    if doc_type != int(StockDocType.TRANSFER) or from_receive or int(doc.transfer_kind or 0) == int(TransferKind.INTERNAL):
        return
    target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    dest = db.get(Warehouse, doc.dest_warehouse_id) if doc.dest_warehouse_id else None
    if dest is not None and "dest_warehouse_id" in sent:
        choice = dest
    elif is_transit_sub(db, target):
        #  Phiếu gửi đã xếp (sửa ô khác), hoặc cách cũ chọn tay kho con Đang vận chuyển: giữ nguyên (thiếu kho đến thì luật 23
        #  chặn lúc xác nhận).
        return
    else:
        choice = target
    if choice is None:
        return
    source_site, choice_site = parent_site(db, source), parent_site(db, choice)
    if source_site is None or choice_site is None:
        #  Kho cũ chưa xếp (cấp 2 không cha): như trước đây, một bước (mục 10).
        doc.to_warehouse_id, doc.dest_warehouse_id = choice.id, None
        db.flush()
        return
    is_choice_site = choice.id == choice_site.id
    choice_type = int(choice_site.warehouse_type or 0)
    if choice_type in (int(WarehouseType.TRANSIT), int(WarehouseType.PORT)):
        raise HTTPException(400, "Kho đến không được là kho hệ thống (Đang vận chuyển, Kho cảng)")
    if is_sub_of_type(db, source, int(WarehouseType.PORT)):
        #  Hàng từ Kho cảng về: một bước, thủ kho kho đến xác nhận (mục 3.5, bản rà C4).
        if is_choice_site:
            first = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).first()
            product = db.get(Product, first.product_id) if first is not None else None
            #  Plan 261216 mục 7 điểm 6: một hàm xếp kho con cho mọi lối nhập (theo mã và chủ hàng của dòng đầu; tình trạng ở
            #  kho đến do loại kho con quyết như trước).
            choice = route_receipt_line(db, choice_site.id, product, None, first.owner_type if first is not None else None)
        doc.to_warehouse_id, doc.dest_warehouse_id = choice.id, None
        db.flush()
        return
    if choice_site.id == source_site.id:
        if is_choice_site:
            raise HTTPException(400, f"Kho đến là chính kho vật lý {source_site.name}: chọn ngăn nhận")
        doc.to_warehouse_id, doc.dest_warehouse_id = choice.id, None
        db.flush()
        return
    if not is_choice_site and int(choice.sub_kind or 0) in (int(SubWarehouseKind.SCRAP), int(SubWarehouseKind.HELD)):
        raise HTTPException(400, "Kho đến không được là ngăn Chờ hủy hoặc Giữ hộ của kho vật lý khác; chọn kho vật lý hoặc ngăn "
                                 "khác")
    transit = first_transit_sub(db)
    if transit is None:
        raise HTTPException(400, "Chưa có ngăn của kho Đang vận chuyển để gửi hàng giữa hai kho vật lý; thêm ở màn Danh mục kho")
    doc.to_warehouse_id, doc.dest_warehouse_id = transit.id, choice.id
    db.flush()


def apply_transfer_kind(db: Session, doc: StockDoc) -> None:
    """Phiếu nháp: đưa hàng vào kho con Lỗi / Hủy trong cùng kho vật lý là *chuyển lỗi / hủy*; đổi kho thì xếp lại."""
    if int(doc.status) != int(StockDocStatus.DRAFT):
        return
    source = db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None
    target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    doc.transfer_kind = expected_transfer_kind(doc, source, target)
    db.flush()


def _refresh_counts(db: Session, doc: StockDoc) -> None:
    from .count_service import refresh_count_lines   # nạp muộn: count_service nạp tệp này

    refresh_count_lines(db, doc)


def delete_doc(db: Session, doc: StockDoc, *, allow_auto: bool = False) -> None:
    """Xóa phiếu nháp cùng các dòng (luật 18: chỉ xóa được phiếu nháp). Nơi gọi tự commit.

    `allow_auto=True` chỉ dùng cho nút *Bỏ qua* phần chờ của ĐMH: xóa phiếu nháp tự sinh (mã 3) đang gắn dòng chờ.
    """
    from app.modules.attachment.service import delete_attachments_for
    from app.modules.comment.service import delete_comments_of_doc

    if allow_auto and doc.is_auto:
        if int(doc.status) != int(StockDocStatus.DRAFT):
            raise HTTPException(400, "Chỉ xóa được phiếu nháp")
    else:
        ensure_draft(doc, "xóa")
    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    lot_ids = {ln.lot_id for ln in lines} | {ln.to_lot_id for ln in lines}
    serial_service.delete_for_lines(db, [ln.id for ln in lines])
    # Gỡ tệp đính kèm của phiếu và của từng dòng, đi chung giao dịch (nơi gọi commit):
    # để lại thì liên kết tệp mồ côi trỏ vào id không còn tồn tại.
    delete_attachments_for(db, [("stock_doc", doc.id)] + [("stock_doc_line", ln.id) for ln in lines], commit=False)
    delete_comments_of_doc(db, "stock_doc", doc.id)
    # Xóa từng dòng bằng `db.delete` (không xóa hàng loạt) để lớp lịch sử thay đổi ghi được.
    for line in lines:
        db.delete(line)
    db.delete(doc)
    db.flush()
    lot_service.drop_orphan_lots(db, lot_ids)      # xóa nháp: lô gõ sai chưa ai dùng thì gỡ (Lô hàng 0.2 mục 9.8)


def _line_lot_ids(db: Session, doc_id: int) -> set[int]:
    rows = db.query(StockDocLine.lot_id, StockDocLine.to_lot_id).filter(StockDocLine.doc_id == doc_id).all()
    return {i for row in rows for i in row if i}


# ── Dữ liệu trả ra ───────────────────────────────────────────────────────────────────────────────────

def _names(db: Session, model, ids: set, column: str = "name") -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    return dict(db.query(model.id, getattr(model, column)).filter(model.id.in_(ids)).all())


#  Ô tiền của dòng phiếu: chỉ người có `stock_value.read` trong phạm vi công ty của phiếu mới thấy (bao-CR-810 D18: thủ kho không
#  thấy, không nhập tiền; giá bán cũng là tiền).
MONEY_LINE_KEYS = ("unit_cost", "amount", "expense_amount", "sale_price", "sale_amount", "current_unit_cost", "current_amount")


def default_po_sync_mode(db: Session, source_type, reason_id) -> int:
    """Phiếu *Nhập mua*, *Trả nhà cung cấp* có chứng từ gốc là ĐMH lập ở màn phiếu kho: mã 1 (xác nhận, hủy thì cộng, trừ ĐMH)."""
    from .reason_seed import REASON_PURCHASE

    if int(source_type or 0) != int(StockSourceType.PURCHASE_ORDER) or not reason_id:
        return 0
    code = db.query(StockReason.code).filter(StockReason.id == reason_id).scalar()
    return int(PoSyncMode.STOCK_SCREEN) if code in (REASON_PURCHASE, "XUAT_TRA") else 0


def _user_names(db: Session, user_ids: set) -> dict[int, str]:
    """Tên người lập, người xác nhận: họ tên nhân sự gắn với tài khoản, không có thì email. Một truy vấn mỗi bảng."""
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    user_ids = {u for u in user_ids if u}
    if not user_ids:
        return {}
    users = db.query(User.id, User.employee_id, User.email).filter(User.id.in_(user_ids)).all()
    employee_ids = {e for _, e, _ in users if e}
    employees = (dict(db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(employee_ids)).all())
                 if employee_ids else {})
    return {uid: employees.get(eid) or email or f"Tài khoản #{uid}" for uid, eid, email in users}


def _site_names(db: Session, warehouse_ids: set) -> dict[int, str]:
    """Tên kho vật lý chứa mỗi kho con (màn danh sách hiện *Kho vật lý › Kho con*): `warehouse_rules.list_site_names`."""
    from app.modules.catalog.warehouse_rules import list_site_names

    return list_site_names(db, warehouse_ids)


def serialize_docs(db: Session, docs: list[StockDoc], show_value) -> list[dict]:
    """Đầu phiếu kèm nhãn và tên, cho danh sách. Gom mỗi danh mục một truy vấn cho cả trang.

    `show_value`: True / False cho mọi phiếu, hoặc tập id các phiếu người xem được thấy giá. Tổng tiền, chi phí kèm lần nhập chỉ có
    ở phiếu người xem được thấy giá.
    """
    if not docs:
        return []
    warehouse_ids = {w for d in docs for w in (d.warehouse_id, d.to_warehouse_id, d.dest_warehouse_id)}
    warehouses = _names(db, Warehouse, warehouse_ids)
    kinds = _names(db, Warehouse, warehouse_ids, "sub_kind")
    levels = _names(db, Warehouse, warehouse_ids, "level")

    def sub_kind_of(warehouse_id):
        """Loại kho con (`SubWarehouseKind`) của kho đi / đến; null khi trống hoặc không phải kho con (kho vật lý, Kho tổng)."""
        if not warehouse_id or int(levels.get(warehouse_id) if levels.get(warehouse_id) is not None else -1) != int(
                WarehouseLevel.SUB):
            return None
        return int(kinds.get(warehouse_id) or 0)

    parent_ids = _names(db, Warehouse, warehouse_ids, "parent_id")
    parent_levels = _names(db, Warehouse, set(parent_ids.values()), "level")

    def site_id_of(warehouse_id):
        """Id kho vật lý (cấp 1) của kho đi / đến: chính nó nếu là kho vật lý; null khi kho cũ chưa xếp, Kho tổng, trống."""
        level = levels.get(warehouse_id) if warehouse_id else None
        if level is None:
            return None
        if int(level) == int(WarehouseLevel.SITE):
            return warehouse_id
        parent = parent_ids.get(warehouse_id)
        if int(level) == int(WarehouseLevel.SUB) and parent and parent_levels.get(parent) is not None \
                and int(parent_levels[parent]) == int(WarehouseLevel.SITE):
            return parent
        return None

    sites = _site_names(db, warehouse_ids)
    companies = _names(db, Company, {c for d in docs for c in (d.company_id, d.counter_company_id)})
    partners = _names(db, Supplier, {d.partner_id for d in docs})
    reasons = _names(db, StockReason, {d.reason_id for d in docs})
    doc_ids = [d.id for d in docs]
    line_stats = {doc_id: (count, total) for doc_id, count, total in
                  db.query(StockDocLine.doc_id, func.count(StockDocLine.id), func.sum(StockDocLine.amount))
                  .filter(StockDocLine.doc_id.in_(doc_ids)).group_by(StockDocLine.doc_id).all()}
    #  Phiếu hủy trỏ phiếu gốc, phiếu gốc biết phiếu hủy của nó: hai chiều để màn hiện nhãn và liên kết.
    origin_ids = {v for d in docs for v in (d.reverses_doc_id, d.replaces_doc_id) if v}
    origins = ({i: no or code for i, no, code in db.query(StockDoc.id, StockDoc.doc_no, StockDoc.code)
                .filter(StockDoc.id.in_(origin_ids)).all()} if origin_ids else {})
    reversals = {origin: (i, no or code) for i, origin, no, code in
                 db.query(StockDoc.id, StockDoc.reverses_doc_id, StockDoc.doc_no, StockDoc.code)
                 .filter(StockDoc.reverses_doc_id.in_(doc_ids)).all()}
    #  Phiếu đã hủy biết các phiếu lập lại thay cho nó (sao chép từ phiếu đã hủy).
    replacements: dict[int, list[dict]] = {}
    for i, replaced, no, code in (db.query(StockDoc.id, StockDoc.replaces_doc_id, StockDoc.doc_no, StockDoc.code)
                                  .filter(StockDoc.replaces_doc_id.in_(doc_ids)).order_by(StockDoc.id).all()):
        replacements.setdefault(replaced, []).append({"id": i, "doc_no": no or code})
    people = _user_names(db, {u for d in docs for u in (d.created_by, d.posted_by)})
    from .transit_service import in_transit_send_ids, is_send_doc, lost_qty_by_send

    send_ids = [d.id for d in docs if is_send_doc(d) and int(d.status) == int(StockDocStatus.POSTED)]
    moving = {i for (i,) in db.execute(in_transit_send_ids(db, send_ids)).all()} if send_ids else set()
    lost = lost_qty_by_send(db, [i for i in send_ids if i not in moving])
    today = vn_today()
    rows = []
    for d in docs:
        row = {c.name: getattr(d, c.name) for c in StockDoc.__table__.columns}
        row.update({
            "doc_type_label": _DOC_LABELS.get(int(d.doc_type), ""),
            "status_label": _STATUS_LABELS.get(int(d.status), ""),
            "transfer_kind_label": _TRANSFER_KIND_LABELS.get(int(d.transfer_kind or 0), ""),
            "warehouse_name": warehouses.get(d.warehouse_id, ""),
            "to_warehouse_name": warehouses.get(d.to_warehouse_id, ""),
            "warehouse_site_name": sites.get(d.warehouse_id, ""),
            "to_warehouse_site_name": sites.get(d.to_warehouse_id, ""),
            "dest_warehouse_name": warehouses.get(d.dest_warehouse_id, ""),
            #  Phiếu gửi còn nháp chưa có khối `transit`: màn lấy tên kho đến ở đây (Agent 2 nhờ, 22/12).
            "dest_warehouse_site_name": sites.get(d.dest_warehouse_id, ""),
            #  phase-02 (bản rà hợp đồng N1): loại kho con nhận (`SubWarehouseKind`); phiếu chuyển vào kho con Hủy đã xác nhận
            #  thì hủy phải có thêm `stock_scrap.cancel` (mục 11.5), xét theo kho nhận, không theo kiểu phiếu.
            #  Plan 261216 (bản phác duyệt): giao diện hiện *Kho X* thay cho *Kho X › Dùng được* khi loại là Dùng được.
            "warehouse_kind": sub_kind_of(d.warehouse_id),
            "to_warehouse_kind": sub_kind_of(d.to_warehouse_id),
            "dest_warehouse_kind": sub_kind_of(d.dest_warehouse_id),
            #  Plan 261219 ô chọn kho theo kho vật lý: ô Kho của phiếu hiện kho vật lý chứa ngăn đã lưu.
            "warehouse_site_id": site_id_of(d.warehouse_id),
            "to_warehouse_site_id": site_id_of(d.to_warehouse_id),
            "cancel_needs_scrap": (int(d.doc_type) == int(StockDocType.TRANSFER) and not d.reverses_doc_id
                                   and int(d.status) == int(StockDocStatus.POSTED)
                                   and int(kinds.get(d.to_warehouse_id) or 0) == int(SubWarehouseKind.SCRAP)),
            #  phase-02 mục 4 (bản rà hợp đồng N2): trạng thái chuyến và số ngày của phiếu gửi đã xác nhận; phiếu khác null.
            "transit_state": ((1 if d.id in moving else 2) if d.id in send_ids else None),
            "transit_days": (today - d.doc_date).days if d.id in send_ids else None,
            #  N9 (demo 21/12): tổng hao hụt của chuyến đã xong (0 khi không hao hụt), null với phiếu khác và chuyến đang đi.
            "transit_lost_qty": (lost.get(d.id, Decimal(0)) if d.id in send_ids and d.id not in moving else None),
            "company_name": companies.get(d.company_id, ""),
            "counter_company_name": companies.get(d.counter_company_id, ""),
            "partner_name": partners.get(d.partner_id, ""),
            "reason_name": reasons.get(d.reason_id, ""),
            "line_count": int(line_stats.get(d.id, (0, None))[0]),
            "can_see_value": d.id in show_value if isinstance(show_value, (set, frozenset)) else bool(show_value),
            "reverses_doc_no": origins.get(d.reverses_doc_id, "") if d.reverses_doc_id else "",
            "reversed_by_doc_id": reversals.get(d.id, (None, ""))[0],
            "reversed_by_doc_no": reversals.get(d.id, (None, ""))[1],
            "replaces_doc_no": origins.get(d.replaces_doc_id, "") if d.replaces_doc_id else "",
            "replaced_by_docs": replacements.get(d.id, []),
            #  Phiếu do script nạp hoặc hệ thống sinh không có người lập (created_by = 0).
            "created_by_name": people.get(d.created_by, "") if d.created_by else "Hệ thống",
            "posted_by_name": people.get(d.posted_by, "") if d.posted_by else "",
        })
        row["total_amount"] = line_stats.get(d.id, (0, None))[1] if row["can_see_value"] else None
        if not row["can_see_value"]:
            row["extra_cost"] = None
        rows.append(row)
    return rows


def serialize_doc(db: Session, doc: StockDoc, show_value: bool, hide_stock: bool = False) -> dict:
    """Một phiếu kèm các dòng. Không có quyền xem giá trị kho thì mọi ô tiền bị bỏ trống ngay ở đây.

    `hide_stock` (bản rà cụm b lượt 3 C2, người xem không có `stock.read` ở kho của phiếu): dòng đếm trả `book_qty` và `qty`
    (= đếm trừ sổ) là null; cờ `is_count_line` vẫn tính theo dữ liệu thật trước khi che.

    Phiếu nhập đã xác nhận (bao-CR-810 D19): `unit_cost` / `amount` là giá lúc nhập; `current_unit_cost` / `current_amount` là giá
    sau các lần điều chỉnh giá trị (máy cập nhật theo giá ĐMH); đầu phiếu `price_updated_at` là lúc máy cập nhật gần nhất.
    """
    from .po_price_sync import current_costs

    row = serialize_docs(db, [doc], show_value)[0]
    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no, StockDocLine.id).all()
    current, updated_at = {}, None
    if (int(doc.doc_type) == int(StockDocType.RECEIPT) and not doc.reverses_doc_id
            and int(doc.status) in (int(StockDocStatus.POSTED), int(StockDocStatus.CANCELLED))):
        current, updated_at = current_costs(db, doc, lines)
    row["price_updated_at"] = updated_at if show_value else None
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_({ln.product_id for ln in lines})).all()} if lines else {}
    units = _names(db, Unit, {u for ln in lines for u in (ln.unit_id, ln.entry_unit_id)})
    brands = _names(db, ProductBrand, {b for ln in lines for b in (ln.brand_id, ln.to_brand_id)})
    lot_ids = {lot for ln in lines for lot in (ln.lot_id, ln.to_lot_id) if lot}
    lot_rows = {r.id: r for r in db.query(StockLot.id, StockLot.lot_no, StockLot.exp_date)
                .filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
    lots = {k: r.lot_no for k, r in lot_rows.items()}
    serials = serial_service.serials_by_line(db, [ln.id for ln in lines])
    out_lines = []
    for ln in lines:
        item = {c.name: getattr(ln, c.name) for c in StockDocLine.__table__.columns}
        product = products.get(ln.product_id)
        item.update({
            "product_name": product.name if product else "",
            "unit_name": units.get(ln.unit_id, ""),
            "entry_unit_name": units.get(ln.entry_unit_id, ""),
            **pack_spec.line_pack_info(ln, units),          # sửa tay, thiếu, thừa (hợp đồng quy đổi đợt 2 mục 7.1)
            "brand_name": brands.get(ln.brand_id, ""),
            "to_brand_name": brands.get(ln.to_brand_id, ""),
            "lot_no": lots.get(ln.lot_id, ""),
            "to_lot_no": lots.get(ln.to_lot_id, ""),
            "exp_date": lot_rows[ln.lot_id].exp_date if ln.lot_id in lot_rows else None,   # hạn dùng của lô (08 mục 4)
            "condition_label": _CONDITION_LABELS.get(int(ln.condition or 0), ""),
            "to_condition_label": _CONDITION_LABELS.get(int(ln.to_condition or 0), ""),
            "owner_type_label": _OWNER_LABELS.get(int(ln.owner_type or 0), ""),
            "is_count_line": ln.book_qty is not None,
            "serial_nos": serials.get(ln.id, []),      # seri của dòng theo thứ tự đã lưu (hợp đồng seri mục 1)
        })
        if hide_stock and ln.book_qty is not None:
            item["book_qty"] = item["qty"] = None
        item["current_unit_cost"], item["current_amount"] = current.get(ln.id, (ln.unit_cost, ln.amount))
        if not show_value:
            item.update(dict.fromkeys(MONEY_LINE_KEYS))
        out_lines.append(item)
    row["lines"] = out_lines
    #  phase-02 (bao-CR-810) mục 6: khối `transit` (`schema.TransitBlockOut`, phiếu gửi / phiếu nhận) và `review`
    #  (`schema.ReviewBlockOut`, phiên duyệt mới nhất). Bước 0 chỉ chốt khóa; phần A và phần duyệt điền số.
    row["transit"] = None
    row["review"] = None
    return row
