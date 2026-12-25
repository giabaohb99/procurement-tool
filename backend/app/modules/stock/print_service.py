"""Dữ liệu in một phiếu kho theo mẫu (bao-CR-810 phase-02 mục 13; `GET /api/stock/docs/{id}/print`). Chỉ đọc.

Máy chủ quyết mẫu mở sẵn, các mẫu đổi được, bộ tờ, cột, dòng, ô ký; luôn gửi đủ tên, ảnh, giờ. Ba chế độ in (có chữ ký, không chữ
ký, mẫu thuế) giao diện tự xóa (mục 13.3). Ô tiền chỉ có khi người in có `stock_value.read` trong phạm vi công ty của phiếu và công
tắc *In giá* bật (mục 13.8); người gọi truyền `value_allowed` đã tính bằng luật phạm vi của đường phiếu kho.

Hợp đồng: `schema.StockDocPrintOut`.
"""
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.product_codes import STOCK_CONDITION_LABELS, StockCondition
from app.core.stock_codes import (TRANSIT_SHORTAGE_ACTION_LABELS, StockDocStatus, StockDocType, StockPrintCopyKind,
                                  StockPrintTemplate, SubWarehouseKind, TransferKind, TransitShortageAction, WarehouseType)
from app.modules.catalog.model import Unit, Warehouse
from app.modules.catalog.warehouse_rules import warehouse_labels
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand

from . import pack_spec
from . import print_signature_cells as sig
from .model import StockDoc, StockDocLine, StockLot, StockReason
from .rules import SALE_REASONS   # một sổ lý do bán cho bản in và luật 44

T = StockPrintTemplate
ZERO = Decimal("0")
MONEY_KEYS = ("unit_cost", "amount", "sale_price", "sale_amount")
TEMPLATE_NOT_ALLOWED = "Mẫu in này không dùng cho phiếu này"
IN_TRANSIT_FOOTER = "Bản đi đường, in lúc xuất kho; bản lưu là bản in sau khi nhận hàng"
EXPENSE_REASONS = frozenset({"XUAT_CP", "XUAT_HAO"})

#  Cột của bảng theo mẫu (mục 13.6, 13.7); khóa lấy trong các trường của `PrintLineOut`. `brand_label` chỉ thêm khi phiếu có dòng
#  đổi thương hiệu; ô tiền bỏ khỏi danh sách khi không in giá.
COLUMNS = {
    T.ISSUE_REQUEST: ["no", "product_name", "product_code", "unit_name", "qty_requested", "qty", "unit_cost", "amount", "note"],
    T.RECEIPT_REQUEST: ["no", "product_name", "product_code", "unit_name", "qty_requested", "qty", "unit_cost", "amount", "note"],
    T.TRANSFER_REQUEST: ["no", "product_name", "product_code", "unit_name", "qty_requested", "qty", "unit_cost", "amount",
                         "note"],
    T.EXPENSE_REQUEST: ["no", "product_name", "product_code", "unit_name", "qty", "unit_cost", "amount", "note"],
    T.INTERNAL_SALE: ["no", "request_date", "product_code", "product_name", "unit_name", "qty", "sale_price", "sale_amount"],
    T.SCRAP_TRANSFER: ["no", "product_code", "product_name", "unit_name", "qty", "condition_label", "to_condition_label",
                       "lot_no", "unit_cost", "amount", "note"],
    T.GENERIC: ["no", "product_code", "product_name", "unit_name", "qty", "unit_cost", "amount", "note"],
}
ISSUE_SHEET_COLUMNS = ["no", "product_code", "product_name", "unit_name", "qty_requested", "qty", "pack_qty", "mfg_date",
                       "lot_no", "unit_cost", "amount", "note"]
RECEIPT_SHEET_COLUMNS = ["no", "product_code", "product_name", "unit_name", "qty", "usable_qty", "defect_qty", "diff_qty",
                         "shortage_action_label", "target_sub_name", "pack_qty", "lot_no", "unit_cost", "amount", "note"]
TITLES = {
    T.ISSUE_REQUEST: "PHIẾU ĐỀ NGHỊ XUẤT KHO",
    T.RECEIPT_REQUEST: "PHIẾU ĐỀ NGHỊ NHẬP KHO",
    T.TRANSFER_REQUEST: "PHIẾU ĐỀ NGHỊ CHUYỂN KHO",
    T.EXPENSE_REQUEST: "PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ",
    T.INTERNAL_SALE: "PHIẾU ĐỀ NGHỊ XUẤT BÁN HÀNG NỘI BỘ",
}


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _day(value: date | None) -> str:
    return value.strftime("%d/%m/%Y") if value else ""


def _is_draft(doc: StockDoc) -> bool:
    return int(doc.status) == int(StockDocStatus.DRAFT)


def _is_cancelled(doc: StockDoc) -> bool:
    return int(doc.status) == int(StockDocStatus.CANCELLED)


def _number(doc: StockDoc) -> str:
    return doc.doc_no or doc.code or ""


def _reason_code(db: Session, doc: StockDoc) -> str:
    if not doc.reason_id:
        return ""
    return db.query(StockReason.code).filter(StockReason.id == doc.reason_id).scalar() or ""


def send_of(db: Session, doc: StockDoc) -> StockDoc | None:
    """Phiếu gửi của chuyến mà phiếu nhận / phiếu hao hụt này thuộc về; phiếu khác: None."""
    from .doc_service import is_receive_made
    from .transit_service import is_send_doc

    if not is_receive_made(db, doc):
        return None
    send = db.get(StockDoc, doc.source_id)
    return send if is_send_doc(send) else None


# ── Mẫu mở sẵn, mẫu đổi được (mục 13.2) ──────────────────────────────────────────────────────────────────────────────

def templates_for(db: Session, doc: StockDoc) -> list[int]:
    """Mẫu mở sẵn đứng đầu, tiếp theo các mẫu đổi được (cột *Đổi được*)."""
    doc_type, kind = int(doc.doc_type), int(doc.transfer_kind or 0)
    if doc.reverses_doc_id or doc_type == int(StockDocType.ADJUSTMENT):
        return [T.GENERIC]
    if doc_type == int(StockDocType.RECEIPT):
        return [T.RECEIPT_REQUEST, T.GENERIC]
    if doc_type == int(StockDocType.ISSUE):
        code = _reason_code(db, doc)
        if code in EXPENSE_REASONS:
            return [T.EXPENSE_REQUEST, T.ISSUE_REQUEST, T.GENERIC]
        if code in SALE_REASONS:
            return [T.INTERNAL_SALE, T.ISSUE_REQUEST, T.GENERIC]
        return [T.ISSUE_REQUEST, T.EXPENSE_REQUEST, T.INTERNAL_SALE, T.GENERIC]
    if kind in (int(TransferKind.SEND), int(TransferKind.RECEIVE)):
        return [T.TRANSIT_PAIR, T.TRANSFER_REQUEST]
    if kind == int(TransferKind.TO_DEFECT):
        return [T.SCRAP_TRANSFER, T.TRANSFER_REQUEST]
    if kind == int(TransferKind.INTERNAL):
        return [T.GENERIC]          # ghi nhận nội bộ không có nút in; gõ đường dẫn vẫn in mẫu chung
    return [T.TRANSFER_REQUEST, T.GENERIC]


# ── Đầu trang, người đề nghị, công tắc *In giá* ──────────────────────────────────────────────────────────────────────

def _company(db: Session, company_id: int | None) -> dict:
    row = db.get(Company, company_id) if company_id is not None else None     # id 0 là công ty thật (Dego Organic)
    if row is None:
        return {"name": "", "address": "", "tax_code": ""}
    return {"name": row.name or "", "address": row.address or "", "tax_code": row.tax_code or ""}


def _requester(db: Session, doc: StockDoc) -> dict:
    """Nhân sự yêu cầu (`requested_by`, id nhân sự), không có thì người lập; bộ phận, chức vụ, trưởng phòng từ hồ sơ."""
    from app.core.audit import resolve_actor_profile
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee

    if doc.requested_by:
        emp = db.get(Employee, doc.requested_by)
        if emp is not None:
            dept = db.get(Department, emp.department_id) if emp.department_id else None
            return {"name": emp.full_name or "", "department": dept.name if dept else "", "position": emp.position or "",
                    "manager_name": (dept.manager_name or "") if dept else ""}
    if doc.is_auto or not doc.created_by:
        return {"name": "", "department": "", "position": "", "manager_name": ""}
    profile = resolve_actor_profile(db, doc.created_by)
    return {"name": profile["name"] or "", "department": profile["department"], "position": profile["position"],
            "manager_name": profile["manager"]}


def _touches_processor(db: Session, warehouse_ids) -> bool:
    """Kho (hoặc kho vật lý chứa nó) thuộc loại *Nơi gia công*."""
    from .warehouse_tree import parent_site

    for wid in {w for w in warehouse_ids if w}:
        warehouse = db.get(Warehouse, wid)
        site = parent_site(db, warehouse) or warehouse
        if site is not None and int(site.warehouse_type or 0) == int(WarehouseType.PROCESSOR):
            return True
    return False


# ── Dòng ────────────────────────────────────────────────────────────────────────────────────────────────────────────

class _Catalog:
    """Tên mã, đơn vị, thương hiệu, lô cho mọi dòng in một lần."""

    def __init__(self, db: Session, lines: list[StockDocLine]):
        def names(model, ids, column="name"):
            ids = {i for i in ids if i}
            return dict(db.query(model.id, getattr(model, column)).filter(model.id.in_(ids)).all()) if ids else {}

        self.products = names(Product, {ln.product_id for ln in lines})
        self.units = names(Unit, {u for ln in lines for u in (ln.unit_id, ln.entry_unit_id)})
        self.brands = names(ProductBrand, {b for ln in lines for b in (ln.brand_id, ln.to_brand_id)})
        lot_ids = {ln.lot_id for ln in lines if ln.lot_id}
        self.lots = ({i: (no, mfg, exp) for i, no, mfg, exp in
                      db.query(StockLot.id, StockLot.lot_no, StockLot.mfg_date, StockLot.exp_date)
                      .filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {})

    def brand_label(self, ln: StockDocLine) -> str:
        if not ln.to_brand_id or ln.to_brand_id == ln.brand_id:
            return ""
        return f"{self.brands.get(ln.brand_id, '') or 'Chưa có thương hiệu'} → {self.brands.get(ln.to_brand_id, '')}"


def _has_brand_change(lines: list[StockDocLine]) -> bool:
    return any(ln.to_brand_id and ln.to_brand_id != ln.brand_id for ln in lines)


def _sale_amount(ln: StockDocLine):
    """Thành tiền bán: số đã lưu, không có thì số lượng × giá bán (như màn chi tiết)."""
    if ln.sale_amount is not None:
        return ln.sale_amount
    if ln.sale_price is None:
        return None
    return (_dec(ln.qty) * _dec(ln.sale_price)).quantize(Decimal("0.01"))


def _effect_sign(doc: StockDoc) -> int:
    """Chiều tồn của phiếu nhập / xuất (+1 vào, -1 ra; phiếu hủy đảo chiều phiếu gốc); phiếu chuyển 0 (không ghi dấu)."""
    flip = -1 if doc.reverses_doc_id else 1
    doc_type = int(doc.doc_type)
    if doc_type == int(StockDocType.RECEIPT):
        return flip
    if doc_type == int(StockDocType.ISSUE):
        return -flip
    return 0


def _sign_generic(row: dict, ln: StockDocLine, doc: StockDoc) -> None:
    """Mẫu 8 *Số lượng (có dấu)*: số lượng và thành tiền theo chiều tồn. Phiếu điều chỉnh lưu số lượng có dấu nhưng thành tiền
    trị tuyệt đối (dòng chỉ đổi giá trị thì tiền đã đúng dấu); phiếu nhập, xuất, phiếu hủy lưu số dương."""
    amount = _dec(ln.amount) if ln.amount is not None else None
    if int(doc.doc_type) == int(StockDocType.ADJUSTMENT):
        qty = _dec(ln.qty) * (-1 if doc.reverses_doc_id else 1)
        if qty and amount is not None:
            amount = abs(amount) * (1 if qty > 0 else -1)
    else:
        sign = _effect_sign(doc)
        if not sign:
            return
        qty = abs(_dec(ln.qty)) * sign
        amount = abs(amount) * sign if amount is not None else None
    row["amount"] = amount
    if row["qty"] is not None:
        row["qty"] = qty


def _line(cat: _Catalog, ln: StockDocLine, no: int, doc: StockDoc, *, draft: bool) -> dict:
    lot_no, mfg, exp = cat.lots.get(ln.lot_id, ("", None, None))
    qty = _dec(ln.qty)
    return {
        "no": no, "product_code": ln.product_code or "", "product_name": cat.products.get(ln.product_id, ""),
        "unit_name": cat.units.get(ln.unit_id, ""), "brand_label": cat.brand_label(ln),
        "condition_label": STOCK_CONDITION_LABELS.get(int(ln.condition or 0), ""),
        "to_condition_label": STOCK_CONDITION_LABELS.get(int(ln.to_condition or 0), "") if ln.to_condition else "",
        "qty_requested": ln.qty_requested if ln.qty_requested is not None else qty,
        "qty": None if draft else qty,                     # phiếu nháp: cột thực để trống viết tay
        "pack_qty": ln.pack_qty, "lot_no": lot_no or "", "mfg_date": mfg, "exp_date": exp,
        "unit_cost": ln.unit_cost, "amount": ln.amount, "sale_price": ln.sale_price,
        "sale_amount": _sale_amount(ln),
        "request_date": doc.doc_date,                  # mẫu 5: phiếu đề nghị là tờ yêu cầu, dòng không có ngày riêng
        "entry_qty": ln.entry_qty if pack_spec.has_pack(ln) else None,
        "entry_unit_name": cat.units.get(ln.entry_unit_id, "") if pack_spec.has_pack(ln) else "",
        #  Câu thiếu, thừa so với quy cách in sau ghi chú của thủ kho, không ghi đè (plan quy đổi mục 10).
        "note": "; ".join(t for t in (ln.note or "", _pack_note(cat, ln)) if t),
    }


def _pack_note(cat: "_Catalog", ln: StockDocLine) -> str:
    """Câu thiếu / thừa khi lệch; khớp thì vẫn ghi quy cách *10 Thùng × 100* để người đọc tờ in biết hàng đóng thế nào (rà N24)."""
    info = pack_spec.line_pack_info(ln, cat.units)
    if info["pack_diff_text"] or info["pack_expected_qty"] is None:
        return info["pack_diff_text"]
    return f"{pack_spec.fmt_qty(ln.entry_qty)} {cat.units.get(ln.entry_unit_id, '')} × {pack_spec.fmt_qty(info['entry_factor'])}"


def _doc_lines(db: Session, doc: StockDoc) -> list[StockDocLine]:
    return (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())


def _columns(base: list[str], *, brand_change: bool, show_value: bool) -> list[str]:
    cols = list(base)
    if brand_change and "brand_label" not in cols:
        cols.insert(cols.index("unit_name") + 1, "brand_label")
    return [c for c in cols if show_value or c not in MONEY_KEYS]


def _finish_sheet(sheet: dict, *, show_value: bool) -> dict:
    lines = sheet["lines"]
    if not show_value:
        for line in lines:
            line.update(dict.fromkeys(MONEY_KEYS))
    qtys = [line["qty"] for line in lines if line.get("qty") is not None]
    sheet["total_qty"] = sum(qtys, ZERO) if qtys else None
    amount_key = "sale_amount" if "sale_amount" in sheet["columns"] else "amount"
    amounts = [line[amount_key] for line in lines if line.get(amount_key) is not None]
    sheet["total_amount"] = sum((_dec(a) for a in amounts), ZERO) if (show_value and amounts) else None
    return sheet


def _sheet(key: str, title: str, **values) -> dict:
    return {"key": key, "title": title, "subtitle": "", "number_line": "", "related_line": "", "date_line": "", "to_label": "",
            "footer_line": "", "receive_note": "", "columns": [], "lines": [], "total_qty": None, "total_amount": None,
            "signature_cells": [], **values}


# ── Bộ hai tờ (mẫu 6, mục 13.6) ──────────────────────────────────────────────────────────────────────────────────────

def _followups(db: Session, send: StockDoc) -> tuple[list[StockDoc], list[StockDoc]]:
    """(phiếu nhận, phiếu hao hụt) đang hiệu lực của chuyến, theo thứ tự xác nhận."""
    from .transit_service import followup_docs

    docs = followup_docs(db, send)
    return ([d for d in docs if int(d.doc_type) != int(StockDocType.ISSUE)],
            [d for d in docs if int(d.doc_type) == int(StockDocType.ISSUE)])


def _pair_cells(db: Session, maker_doc: StockDoc, send: StockDoc | None, receipts: list[StockDoc], signers: dict) -> list[dict]:
    """Sáu ô của bộ hai tờ, cùng thứ tự ở cả hai tờ: cùng một người giữ hai kho thì vẫn hai ô. *Người nhận hàng* để trống ký tay (C4)."""
    return [sig.maker_cell(db, maker_doc),
            sig.poster_cell(db, sig.KEEPER_OUT, "Thủ kho xuất", [send]),
            sig.poster_cell(db, sig.KEEPER_IN, "Thủ kho nhập", receipts),
            sig.cell(sig.RECEIVER_BLANK, "Người nhận hàng"),
            sig.review_cell(db, signers, sig.ACCOUNTANT, "Kế toán"),
            sig.review_cell(db, signers, sig.HEAD, "Trưởng bộ phận")]


def _receipt_lines_from_send(db: Session, send: StockDoc, cat: _Catalog, receipts: list[StockDoc], labels: dict,
                             *, received: bool, draft: bool) -> list[dict]:
    """Tờ phiếu nhập kho in từ phiếu gửi: một dòng mỗi dòng gửi, số nhận cộng mọi phiếu nhận, hao hụt của chuyến."""
    from .transit_service import send_line_states

    states = send_line_states(db, send)
    by_product: dict[int, list[int]] = {}
    for state in states.values():
        by_product.setdefault(state.line.product_id, []).append(state.line.id)
    target_of: dict[int, list[str]] = {}
    for rec in receipts:
        name = labels.get(rec.to_warehouse_id, "")
        for rln in _doc_lines(db, rec):
            #  Phiếu nhận cũ lập tay không trỏ dòng gửi: gắn theo mã hàng.
            for ref_id in ([rln.ref_line_id] if rln.ref_line_id else by_product.get(rln.product_id, [])):
                if name and name not in target_of.setdefault(ref_id, []):
                    target_of[ref_id].append(name)
    out = []
    for no, state in enumerate(states.values(), start=1):
        ln = state.line
        row = _line(cat, ln, no, send, draft=draft)         # phiếu gửi nháp: cột thực để trống như tờ xuất
        got = state.received + state.defect
        if received:
            action = (TransitShortageAction.LOSS if state.lost > 0
                      else TransitShortageAction.IN_TRANSIT if state.remaining > 0 else None)
            unit_cost = _dec(ln.unit_cost) if ln.unit_cost is not None else None
            row.update({
                "usable_qty": state.received, "defect_qty": state.defect, "diff_qty": state.sent - got,
                "shortage_action_label": TRANSIT_SHORTAGE_ACTION_LABELS.get(action, "") if action else "",
                "target_sub_name": "; ".join(target_of.get(ln.id, [])),
                "amount": (unit_cost * got).quantize(Decimal("0.01")) if unit_cost is not None else None,
            })
        else:                                          # chưa nhận: cột nhận và thành tiền theo số nhận để trống viết tay
            row["amount"] = None
        out.append(row)
    return out


def _receive_doc_lines(db: Session, doc: StockDoc, cat: _Catalog) -> list[dict]:
    """Tờ phiếu nhập kho in từ một phiếu nhận: số của riêng phiếu đó; phiếu nhận vào Lỗi có số ở cột *Nhận lỗi*."""
    target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
    into_defect = target is not None and int(target.sub_kind or 0) == int(SubWarehouseKind.DEFECT)
    out = []
    for no, ln in enumerate(_doc_lines(db, doc), start=1):
        row = _line(cat, ln, no, doc, draft=_is_draft(doc))
        qty = _dec(ln.qty)
        defect = into_defect or int(ln.to_condition or 0) == int(StockCondition.DEFECT)
        ref = db.get(StockDocLine, ln.ref_line_id) if ln.ref_line_id else None
        row.update({"qty": _dec(ref.qty) if ref is not None else None,
                    "usable_qty": ZERO if defect else qty, "defect_qty": qty if defect else ZERO,
                    "target_sub_name": ""})
        out.append(row)
    return out


def _pair_sheets(db: Session, doc: StockDoc, ctx: dict) -> tuple[list[dict], int | None]:
    """Mẫu 6: in từ phiếu gửi ra hai tờ; in từ phiếu nhận chỉ tờ phiếu nhập của chính nó. Trả (tờ, `copy_kind`)."""
    send = doc if int(doc.transfer_kind or 0) == int(TransferKind.SEND) else send_of(db, doc)
    trip_no = _number(send) if send is not None else ""
    subtitle = f"Chuyển kho giữa hai kho vật lý, chuyến {trip_no}" if trip_no else "Chuyển kho giữa hai kho vật lý"
    show = ctx["show_value"]
    if send is None or doc.id != send.id:              # phiếu nhận: một tờ
        cat = _Catalog(db, _doc_lines(db, doc))
        signers = sig.review_signers(db, send.id if send is not None else doc.id)
        sheet = _sheet("receipt", "PHIẾU NHẬP KHO", subtitle=subtitle, number_line=ctx["number_line"],
                       date_line=ctx["date_line"], to_label=ctx["labels"].get(doc.to_warehouse_id, ""),
                       receive_note=doc.note or "",
                       columns=_columns(RECEIPT_SHEET_COLUMNS, brand_change=ctx["has_brand_change"], show_value=show),
                       lines=_receive_doc_lines(db, doc, cat),
                       signature_cells=_pair_cells(db, send or doc, send, [doc], signers))
        return [_finish_sheet(sheet, show_value=show)], int(StockPrintCopyKind.ARCHIVE)

    lines = _doc_lines(db, send)
    cat = _Catalog(db, lines)
    receipts, losses = _followups(db, send) if not _is_draft(send) else ([], [])
    #  Kho con nhận thật của từng phiếu nhận (*AGRI › Hàng DEGO; AGRI › Lỗi*): tên tra thêm, đầu đường chỉ tra kho của phiếu gửi.
    ctx["labels"].update(warehouse_labels(db, {d.to_warehouse_id for d in receipts}))
    draft = _is_draft(send)
    closed = bool(receipts or losses)                  # chuyến chỉ có hao hụt (mất hết dọc đường) cũng đã khép
    if draft or _is_cancelled(send):                   # phiếu gửi đã hủy: không còn hàng đi đường
        copy_kind = None
    else:
        copy_kind = int(StockPrintCopyKind.ARCHIVE if closed else StockPrintCopyKind.IN_TRANSIT)
    footer = IN_TRANSIT_FOOTER if copy_kind == int(StockPrintCopyKind.IN_TRANSIT) else ""
    signers = sig.review_signers(db, send.id)
    cells = _pair_cells(db, send, send, receipts, signers)
    dest_label = ctx["labels"].get(send.dest_warehouse_id, "")
    issue = _sheet("issue", "PHIẾU XUẤT KHO", subtitle=subtitle, number_line=ctx["number_line"], date_line=ctx["date_line"],
                   to_label=dest_label, footer_line=footer,
                   columns=_columns(ISSUE_SHEET_COLUMNS, brand_change=ctx["has_brand_change"], show_value=show),
                   lines=[_line(cat, ln, no, send, draft=draft) for no, ln in enumerate(lines, start=1)],
                   signature_cells=cells)
    related = []
    if receipts:
        related.append("nhận: " + ", ".join(_number(d) for d in receipts))
    if losses:
        related.append("hao hụt: " + ", ".join(_number(d) for d in losses))
    dates = []
    for d in receipts or losses:
        if _day(d.doc_date) not in dates:
            dates.append(_day(d.doc_date))
    targets = []
    for d in receipts:
        name = ctx["labels"].get(d.to_warehouse_id, "")
        if name and name not in targets:
            targets.append(name)
    receipt = _sheet("receipt", "PHIẾU NHẬP KHO", subtitle=subtitle, number_line=ctx["number_line"],
                     related_line=" · ".join(related),
                     date_line=", ".join(dates) if dates else "Ngày nhận: ..../..../........",
                     to_label="; ".join(targets) or dest_label, footer_line=footer,
                     receive_note="; ".join(dict.fromkeys(d.note.strip() for d in receipts if (d.note or "").strip())),
                     columns=_columns(RECEIPT_SHEET_COLUMNS, brand_change=ctx["has_brand_change"], show_value=show),
                     lines=_receipt_lines_from_send(db, send, cat, receipts, ctx["labels"], received=closed, draft=draft),
                     signature_cells=cells)
    return [_finish_sheet(issue, show_value=show), _finish_sheet(receipt, show_value=show)], copy_kind


# ── Mẫu một tờ (mục 13.7) ────────────────────────────────────────────────────────────────────────────────────────────

def _single_cells(db: Session, template: int, doc: StockDoc, send: StockDoc | None) -> list[dict]:
    #  Phiếu tách theo kho con ký theo phiên của phiếu gốc (plan 261216 mục 7 điểm 8).
    signers = sig.review_signers(db, send.id if send is not None else (doc.group_doc_id or doc.id))
    keeper = sig.poster_cell(db, sig.KEEPER, "Thủ kho", [doc])
    if template == T.ISSUE_REQUEST:
        return [sig.maker_cell(db, doc, "Người lập phiếu"), sig.text_cell(sig.RECEIVER, "Người nhận hàng", doc.receiver_name),
                keeper, sig.cell(sig.RELATED_DEPT, "Bộ phận liên quan"), sig.review_cell(db, signers, sig.HEAD, "Trưởng bộ phận")]
    if template == T.RECEIPT_REQUEST:
        deliverer = (doc.deliverer_name or "").strip() or " ".join(
            p for p in ((doc.driver_name or "").strip(), (doc.vehicle_no or "").strip()) if p)
        return [sig.maker_cell(db, doc, "Người lập phiếu"), sig.text_cell(sig.DELIVERER, "Người giao hàng", deliverer),
                keeper, sig.review_cell(db, signers, sig.HEAD, "Trưởng bộ phận")]
    if template == T.TRANSFER_REQUEST:
        if int(doc.transfer_kind or 0) == int(TransferKind.SEND):
            receipts, _ = _followups(db, doc)
            keeper_out = sig.poster_cell(db, sig.KEEPER_OUT, "Thủ kho xuất", [doc])
            keeper_in = sig.poster_cell(db, sig.KEEPER_IN, "Thủ kho nhập", receipts)
        else:                                          # một bước: một người bấm cho cả hai đầu
            keeper_out = sig.poster_cell(db, sig.KEEPER_OUT, "Thủ kho xuất", [send or doc])
            keeper_in = sig.poster_cell(db, sig.KEEPER_IN, "Thủ kho nhập", [doc])
        return [sig.review_cell(db, signers, sig.HEAD, "Trưởng bộ phận"), sig.maker_cell(db, send or doc, "Người lập phiếu"),
                keeper_out, keeper_in, sig.cell(sig.RECEIVER_BLANK, "Người nhận hàng"),
                sig.review_cell(db, signers, sig.ACCOUNTANT, "Kế toán")]
    if template == T.EXPENSE_REQUEST:
        return [sig.review_cell(db, signers, sig.DIRECTOR, "Giám đốc"),
                sig.review_cell(db, signers, sig.ACCOUNTANT, "TP/BP liên quan"),
                sig.review_cell(db, signers, sig.HEAD, "TP/BP đề xuất"), sig.maker_cell(db, doc)]
    if template == T.INTERNAL_SALE:
        #  C4: Bộ phận liên quan, Người nhận hàng để trống ký tay; Thủ kho in người bấm như các mẫu khác (A1 25/12).
        return [sig.review_cell(db, signers, sig.APPROVER, "Người duyệt"), sig.cell(sig.RELATED_DEPT, "Bộ phận liên quan"),
                sig.maker_cell(db, doc), keeper, sig.cell(sig.RECEIVER_BLANK, "Người nhận hàng")]
    if template == T.SCRAP_TRANSFER:
        return [sig.maker_cell(db, doc), keeper, sig.cell(sig.INSPECTOR, "Người kiểm hàng"),
                sig.review_cell(db, signers, sig.HEAD, "Trưởng bộ phận")]
    return [sig.maker_cell(db, doc), sig.poster_cell(db, sig.CONFIRMER, "Người xác nhận", [doc]),
            sig.review_cell(db, signers, sig.ACCOUNTANT, "Kế toán")]


def _single_title(db: Session, template: int, doc: StockDoc) -> str:
    if template in TITLES:
        return TITLES[template]
    if template == T.SCRAP_TRANSFER:
        target = db.get(Warehouse, doc.to_warehouse_id) if doc.to_warehouse_id else None
        kind = int(target.sub_kind or 0) if target is not None else 0
        return "PHIẾU CHUYỂN HÀNG CHỜ HỦY" if kind == int(SubWarehouseKind.SCRAP) else "PHIẾU CHUYỂN HÀNG LỖI"
    if doc.reverses_doc_id:
        return "PHIẾU HỦY"
    if int(doc.doc_type) == int(StockDocType.ADJUSTMENT):
        return "PHIẾU ĐIỀU CHỈNH KHO"
    return "PHIẾU KHO"


def internal_purchase_of(db: Session, doc: StockDoc) -> StockDoc | None:
    """Phiếu *Nhập mua nội bộ* trỏ về phiếu xuất bán nội bộ này (chứng từ gốc là phiếu kho, `source_id` = id phiếu xuất), đang
    hiệu lực (đã xác nhận, không phải phiếu hủy); nhiều phiếu thì lấy phiếu xác nhận sau cùng. Chưa có: None (mẫu 5 để trống
    *Kho nhận*)."""
    from app.core.stock_codes import StockSourceType

    return (db.query(StockDoc).join(StockReason, StockReason.id == StockDoc.reason_id)
            .filter(StockDoc.source_type == int(StockSourceType.STOCK_DOC), StockDoc.source_id == doc.id,
                    StockDoc.doc_type == int(StockDocType.RECEIPT), StockDoc.status == int(StockDocStatus.POSTED),
                    StockDoc.reverses_doc_id.is_(None), StockReason.code == "NHAP_MUA_NB")
            .order_by(StockDoc.posted_at.desc(), StockDoc.id.desc()).first())


def _single_sheet(db: Session, template: int, doc: StockDoc, ctx: dict) -> dict:
    send = send_of(db, doc)
    subtitle = ""
    if template == T.EXPENSE_REQUEST and send is not None:
        subtitle = (f"Chuyến {_number(send)}, từ {ctx['site_labels'].get(send.warehouse_id, '')} "
                    f"tới {ctx['site_labels'].get(send.dest_warehouse_id, '')}")
    to_label = ctx["to_label"]
    if template == T.INTERNAL_SALE:                   # Kho nhận: kho của phiếu nhập mua nội bộ trỏ về; chưa có thì trống
        purchase = internal_purchase_of(db, doc)
        to_label = warehouse_labels(db, [purchase.warehouse_id]).get(purchase.warehouse_id, "") if purchase else ""
    group = _group_members(db, doc)
    lines, sub_of_line = _doc_lines(db, doc), {}
    columns = COLUMNS[template]
    related_line = ""
    if group:
        #  In phiếu gốc của nhóm phiếu nhập tách theo kho con: một tờ gồm mọi dòng cả nhóm, thêm cột *Kho con nhận*; *Nhập tại
        #  kho* là kho vật lý (plan 261216 mục 2.3). Phiếu con in riêng phiếu đó.
        from .warehouse_tree import parent_site

        labels = {d.id: d.warehouse_id for d in group}
        names = dict(db.query(Warehouse.id, Warehouse.name).filter(Warehouse.id.in_(set(labels.values()))).all())
        lines = sorted((ln for d in group for ln in _doc_lines(db, d)), key=lambda ln: (int(ln.line_no or 0), ln.id))
        sub_of_line = {ln.id: names.get(labels.get(ln.doc_id), "") for ln in lines}
        columns = list(columns)
        columns.insert(columns.index("unit_name") + 1, "target_sub_name")
        site = parent_site(db, db.get(Warehouse, doc.warehouse_id))
        if site is not None:
            to_label = site.name
        related_line = "gồm: " + ", ".join(_number(d) for d in group)
    cat = _Catalog(db, lines)
    draft = _is_draft(doc)
    brand_change = ctx["has_brand_change"] and template in (T.TRANSFER_REQUEST, T.SCRAP_TRANSFER)
    rows = []
    for no, ln in enumerate(lines, start=1):
        row = _line(cat, ln, no, doc, draft=draft)
        if group:
            row["target_sub_name"] = sub_of_line.get(ln.id, "")
        rows.append(row)
    sheet = _sheet("main", _single_title(db, template, doc), subtitle=subtitle, number_line=ctx["number_line"],
                   related_line=related_line, date_line=ctx["date_line"], to_label=to_label,
                   columns=_columns(columns, brand_change=brand_change, show_value=ctx["show_value"]),
                   lines=rows, signature_cells=_single_cells(db, template, doc, send))
    if template == T.GENERIC:
        for row, ln in zip(sheet["lines"], lines):
            _sign_generic(row, ln, doc)
    return _finish_sheet(sheet, show_value=ctx["show_value"])


def _group_members(db: Session, doc: StockDoc) -> list[StockDoc]:
    """Phiếu gốc của nhóm phiếu nhập tách theo kho con: mọi phiếu cùng nhóm (phiếu gốc đứng đầu). Phiếu khác, phiếu con: rỗng."""
    from .receipt_split_service import group_docs, is_group_parent

    if doc.reverses_doc_id or int(doc.doc_type) != int(StockDocType.RECEIPT) or not is_group_parent(db, doc):
        return []
    return group_docs(db, doc)


# ── Đường dữ liệu in ─────────────────────────────────────────────────────────────────────────────────────────────────

def build_print(db: Session, doc: StockDoc, template: int | None, show_value: bool | None, *, value_allowed: bool) -> dict:
    """Dữ liệu in (`schema.StockDocPrintOut`). Người gọi đã tra phạm vi `print`; mẫu không đổi sang được: 400."""
    from .warehouse_tree import parent_site

    allowed = templates_for(db, doc)
    chosen = int(template) if template is not None else int(allowed[0])
    if chosen not in allowed:
        raise HTTPException(400, TEMPLATE_NOT_ALLOWED)
    send = doc if int(doc.transfer_kind or 0) == int(TransferKind.SEND) and not doc.reverses_doc_id else send_of(db, doc)
    is_issue = int(doc.doc_type) == int(StockDocType.ISSUE)
    #  Phiếu nhận: kho đi của chuyến. Phiếu hao hụt: kho con Đang vận chuyển mà nó thực xuất (kho của chính phiếu).
    from_id = send.warehouse_id if (send is not None and send.id != doc.id and not is_issue) else doc.warehouse_id
    if send is not None and send.id == doc.id:
        to_id = doc.dest_warehouse_id
    elif int(doc.doc_type) == int(StockDocType.RECEIPT):
        to_id = doc.warehouse_id                       # phiếu nhập lưu kho ở `warehouse_id` (mẫu 2 *Nhập tại kho*)
    else:
        to_id = doc.to_warehouse_id
    ids = {doc.warehouse_id, doc.to_warehouse_id, doc.dest_warehouse_id, from_id, to_id}
    if send is not None:
        ids |= {send.warehouse_id, send.dest_warehouse_id}
    labels = warehouse_labels(db, ids)
    site_labels = {}
    for wid in {send.warehouse_id, send.dest_warehouse_id} if send is not None else set():
        site = parent_site(db, db.get(Warehouse, wid)) if wid else None
        site_labels[wid] = site.name if site is not None else labels.get(wid, "")
    default_on = not (chosen == T.TRANSIT_PAIR or _touches_processor(db, ids))
    show = bool(value_allowed) and (default_on if show_value is None else bool(show_value))
    draft = _is_draft(doc)
    lines = _doc_lines(db, doc) if send is None or send.id != doc.id else _doc_lines(db, send)
    ctx = {"show_value": show, "labels": labels, "site_labels": site_labels, "has_brand_change": _has_brand_change(lines),
           "number_line": _number(doc) + (" (nháp)" if draft else ""),
           "date_line": _day(doc.doc_date) + (" (nháp)" if draft else ""), "to_label": labels.get(to_id, "") if to_id else ""}
    if chosen == T.TRANSIT_PAIR:
        sheets, copy_kind = _pair_sheets(db, doc, ctx)
    else:
        sheets, copy_kind = [_single_sheet(db, chosen, doc, ctx)], None
    reason_name = db.query(StockReason.name).filter(StockReason.id == doc.reason_id).scalar() if doc.reason_id else ""
    counter = db.get(Company, doc.counter_company_id) if doc.counter_company_id else None
    origin = db.get(StockDoc, doc.reverses_doc_id) if doc.reverses_doc_id else None
    trip = send if (send is not None and send.id != doc.id) else None
    return {
        "template": chosen, "templates": [int(t) for t in allowed],
        "company": _company(db, doc.company_id if doc.company_id is not None else (send.company_id if send is not None else None)),
        "doc": {
            "code": doc.code or "", "doc_no": doc.doc_no or "", "is_draft": draft, "is_cancelled": _is_cancelled(doc),
            "copy_kind": copy_kind,
            "doc_date": doc.doc_date, "doc_type": int(doc.doc_type), "transfer_kind": int(doc.transfer_kind or 0),
            "reason_name": reason_name or "", "source_code": doc.source_code or "", "invoice_no": doc.invoice_no or "",
            "note": doc.note or "", "cost_note": doc.cost_note or "", "driver_name": doc.driver_name or "",
            "vehicle_no": doc.vehicle_no or "", "receiver_name": doc.receiver_name or "",
            "deliverer_name": doc.deliverer_name or "", "delivery_address": doc.delivery_address or "",
            "counter_company_name": counter.name if counter is not None else "", "print_note": doc.print_note or "",
            "reverses_doc_no": _number(origin) if origin is not None else "",
            "send_doc_id": trip.id if trip is not None else None, "send_doc_no": _number(trip) if trip is not None else "",
        },
        "requester": _requester(db, send if send is not None else doc),
        "from_label": labels.get(from_id, ""), "to_label": labels.get(to_id, "") if to_id else "",
        "show_value": show, "value_toggle": {"allowed": bool(value_allowed), "default_on": default_on},
        "has_brand_change": ctx["has_brand_change"], "sheets": sheets,
    }
