"""In Đơn hàng sản xuất: đơn gửi nơi gia công (mẫu mặc định 18 cột, T30) và Danh sách hàng cần nhận (T33).

TỆP CỦA AGENT 3 (A1 giao toàn bộ phần in, 26/12/2026). Thiết kế: `doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/
thiet-ke-mau-in.md` bản 0.3 (chỉ bản cơ bản: mẫu mặc định, không mẫu riêng, không tệp nén).

Một bộ khóa (`HEADER_FIELDS`, `LINE_COLUMNS`) dùng chung cho hộp xem trước (JSON) và tệp Excel, để hai nơi không lệch nhau.
**Không có khóa nào về giá**: đơn giá gia công, giá vốn, giá bán thấp nhất không đi vào bản in gửi nơi gia công.

Năm cột vật tư bao bì lấy từ ô bộ phận Vật tư bao bì ghi khi duyệt (plan điều 25); chưa ghi thì để trống.
Danh sách hàng cần nhận (A1 chốt Q5 B): mỗi dòng đơn một dòng, đúng 10 cột của bản mẫu, ngày sản xuất mới nhất.
"""
from datetime import date
from decimal import Decimal
from io import BytesIO

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.export_xlsx import XLSX_MEDIA_TYPE, Col, build_xlsx_name, write_xlsx
from app.core.production_codes import ProductionApprovalState
from app.core.vn_time import vn_today

ZERO = Decimal("0")
DRAFT_BANNER = "BẢN NHÁP - chưa đủ duyệt"

#  Khóa đầu đơn (điền một lần), thiết kế mục 3.
HEADER_FIELDS: tuple[tuple[str, str], ...] = (
    ("so_don", "Số đơn"),
    ("ngay_don", "Ngày đơn"),
    ("ngay_gui", "Ngày gửi đơn NCC"),
    ("noi_gia_cong", "Nơi gia công"),
    ("cong_ty", "Công ty đặt"),
    ("thuong_hieu", "Thương hiệu"),
    ("nguoi_phu_trach", "Người phụ trách"),
    ("ghi_chu_ncc", "Ghi chú NCC"),
    ("tong_thung", "Tổng thùng"),
    ("tong_thanh_pham", "Tổng thành phẩm kể cả mẫu"),
)

#  18 cột của sheet GỬI ĐƠN NCC (plan mục 18.5), đúng thứ tự.
LINE_COLUMNS: tuple[Col, ...] = (
    Col("ma_san_pham", "Mã sản phẩm", width=14),
    Col("ten_san_pham", "Tên sản phẩm", width=30),
    Col("ten_phap_ly", "Tên pháp lý", width=30),
    Col("cong_thuc", "Công thức", width=18),
    Col("mau_btp", "Màu bán thành phẩm", width=16),
    Col("dvt", "ĐVT", width=8),
    Col("quy_cach_thung", "Quy cách thùng", "int", width=10),
    Col("so_thung", "Số lượng thùng", width=18),
    Col("so_thanh_pham", "Số lượng thành phẩm kể cả mẫu", "qty", width=14),
    Col("ngay_san_kho", "Ngày yêu cầu sẵn kho", "date", width=13),
    Col("ghi_chu", "Ghi chú", width=24),
    Col("cau_thanh_noi_bo", "Cấu thành nội bộ", width=30),
    Col("cau_thanh_thue", "Cấu thành thuế", width=30),
    Col("vtbb_chai", "Chai hoặc xô hoặc can", width=18),
    Col("vtbb_nap", "Nắp", width=16),
    Col("vtbb_nhan", "Nhãn hoặc túi", width=18),
    Col("vtbb_ndt", "NDT", width=14),
    Col("vtbb_thung", "Thùng", width=16),
)

#  Cột vật tư bao bì -> khóa ô của bộ phận VTBB (`dept_seed.SYSTEM_FIELDS["VTBB"]`, tệp của Agent 5).
PACKAGING_FIELDS = {"vtbb_chai": "pkg_bottle", "vtbb_nap": "pkg_cap", "vtbb_nhan": "pkg_label", "vtbb_ndt": "pkg_ndt",
                    "vtbb_thung": "pkg_carton"}
#  Hai cột cấu thành ghép từ các ô cấu thành của khối Nguyên liệu và khối Vật tư bao bì.
_COMPOSITION_PARTS = {
    "cau_thanh_noi_bo": (("comp_internal_own", "bên mình"), ("comp_internal_customer", "khách hàng"),
                         ("comp_internal_processor", "nơi gia công")),
    "cau_thanh_thue": (("comp_tax_own", "bên mình"), ("comp_tax_processor", "nơi gia công")),
}
_DEPT_LABELS = {"NVL": "NVL", "VTBB": "VTBB"}

#  10 cột của bản in Danh sách hàng cần nhận (plan mục 18.6, bản mẫu).
RECEIVING_COLUMNS: tuple[Col, ...] = (
    Col("stt", "STT", "int", width=6),
    Col("product_code", "Mã hàng", width=14),
    Col("product_name", "Tên sản phẩm", width=30),
    Col("legal_name", "Tên pháp lý", width=30),
    Col("unit_name", "ĐVT", width=8),
    Col("cartons", "Số lượng thùng", "qty", width=12),
    Col("loose", "Số lượng lẻ", "qty", width=12),
    Col("total", "Tổng thành phẩm", "qty", width=14),
    Col("latest_mfg_date", "Ngày sản xuất", "date", width=13),
    Col("note", "Ghi chú", width=24),
)


# ── Đơn gửi nơi gia công ──────────────────────────────────────────────────────────────────────────────

def build_print_context(db: Session, order) -> dict:
    """Dữ liệu in của một đơn: `draft`, `header` (khóa đầu đơn đã định dạng), `columns`, `rows` (giá trị thô cho ô Excel)
    và `rows_text` (chuỗi để hiện). Số truy vấn cố định, không truy vấn trong vòng lặp dòng."""
    from .model import ProductionOrderLine

    lines = (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)
             .order_by(ProductionOrderLine.line_no, ProductionOrderLine.id).all())
    products = _products(db, {ln.product_id for ln in lines})
    units = _unit_names(db, {ln.unit_id for ln in lines} | {p.stock_unit_id for p in products.values()})
    dept_data = _dept_data(db, [ln.id for ln in lines], ("NVL", "VTBB"))
    need_dates = _need_dates(db, [ln.id for ln in lines])
    names = _header_names(db, order, lines)

    rows, total_cartons, total_qty = [], 0, ZERO
    for ln in lines:
        product = products.get(ln.product_id)
        unit_name = units.get(ln.unit_id) or (units.get(product.stock_unit_id) if product else "") or ""
        send_qty = _dec(ln.qty_ordered) + _dec(ln.qty_sample)
        pack = int(ln.pack_size or 0)
        cartons, loose = divmod(send_qty, pack) if pack > 0 else (ZERO, send_qty)
        total_cartons += int(cartons)
        total_qty += send_qty
        nvl, vtbb = dept_data.get((ln.id, "NVL"), {}), dept_data.get((ln.id, "VTBB"), {})
        row = {
            "ma_san_pham": ln.product_code or (product.code if product else ""),
            "ten_san_pham": product.name if product else "",
            "ten_phap_ly": (product.legal_name or "") if product else "",
            "cong_thuc": _text(nvl.get("formula")),
            "mau_btp": _text(nvl.get("semi_color")),
            "dvt": unit_name,
            "quy_cach_thung": pack or None,
            "so_thung": _carton_text(int(cartons), loose, unit_name) if pack > 0 else "",
            "so_thung_chan": int(cartons),
            "so_le": loose,
            "so_thanh_pham": send_qty,
            "ngay_san_kho": need_dates.get(ln.id),
            "ghi_chu": ln.note or "",
        }
        for key, parts in _COMPOSITION_PARTS.items():
            row[key] = _composition({"NVL": nvl, "VTBB": vtbb}, parts)
        for key, field in PACKAGING_FIELDS.items():
            row[key] = _text(vtbb.get(field))
        rows.append(row)

    header = {
        "so_don": order.code or "",
        "ngay_don": _fmt_date(order.order_date),
        "ngay_gui": _fmt_date(order.sent_date),
        "noi_gia_cong": names["processor"],
        "cong_ty": names["company"],
        "thuong_hieu": names["brands"],
        "nguoi_phu_trach": names["owner"],
        "ghi_chu_ncc": order.processor_note or "",
        "tong_thung": _fmt_qty(Decimal(total_cartons)),
        "tong_thanh_pham": _fmt_qty(total_qty),
    }
    draft = int(order.approval_state or 0) != int(ProductionApprovalState.APPROVED)
    return {"draft": draft, "header": header, "columns": LINE_COLUMNS, "rows": rows,
            "totals": {"so_thung_chan": total_cartons, "so_thanh_pham": total_qty}}


def print_preview(db: Session, order) -> dict:
    """JSON cho hộp xem trước *In* (thiết kế mục 9): cùng bối cảnh và bộ khóa với tệp Excel."""
    ctx = build_print_context(db, order)
    return {
        "template_name": "Mẫu mặc định",
        "is_custom": False,
        "draft": ctx["draft"],
        "banner": DRAFT_BANNER if ctx["draft"] else "",
        "header": [{"key": key, "label": label, "value": ctx["header"][key]} for key, label in HEADER_FIELDS],
        "columns": [{"key": col.key, "label": col.label} for col in LINE_COLUMNS],
        "rows": [{col.key: _display(col, row.get(col.key)) for col in LINE_COLUMNS} for row in ctx["rows"]],
        "totals": {"so_thung": ctx["header"]["tong_thung"], "so_thanh_pham": ctx["header"]["tong_thanh_pham"]},
    }


def print_xlsx(db: Session, order) -> tuple[bytes, str]:
    """Tệp Excel đơn gửi nơi gia công theo mẫu mặc định. Trả (nội dung, tên tệp)."""
    ctx = build_print_context(db, order)
    header_lines = ([DRAFT_BANNER] if ctx["draft"] else []) + ["ĐƠN ĐẶT GIA CÔNG"] + [
        f"{label}: {ctx['header'][key]}" for key, label in HEADER_FIELDS if key not in ("tong_thung", "tong_thanh_pham")]
    rows = [dict(row) for row in ctx["rows"]]
    content = _finish_workbook(
        LINE_COLUMNS, rows, "Đơn gửi NCC", header_lines,
        total_row={"ma_san_pham": "Tổng", "so_thung": f"{ctx['totals']['so_thung_chan']} thùng",
                   "so_thanh_pham": ctx["totals"]["so_thanh_pham"]},
        sign_labels=("Người lập", "Xác nhận của nơi gia công"))
    return content, f"{order.code or order.id}-don-gui-ncc"


# ── Danh sách hàng cần nhận ───────────────────────────────────────────────────────────────────────────

def receiving_list(db: Session, order) -> dict:
    """Dòng đơn còn hàng ở kho nơi gia công (hop-dong-api 7.5): số còn = đã làm − đã nhận về (đã trừ phần trả hàng)."""
    from .model import ProductionOrderLine, ProductionReceipt

    lines = (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)
             .order_by(ProductionOrderLine.line_no, ProductionOrderLine.id).all())
    products = _products(db, {ln.product_id for ln in lines})
    units = _unit_names(db, {ln.unit_id for ln in lines} | {p.stock_unit_id for p in products.values()})
    latest = dict(db.query(ProductionReceipt.order_line_id, func.max(ProductionReceipt.mfg_date))
                  .filter(ProductionReceipt.order_id == order.id, ProductionReceipt.is_cancelled.is_(False),
                          ProductionReceipt.kind.in_((1, 2, 3)), ProductionReceipt.posted_qty > 0)
                  .group_by(ProductionReceipt.order_line_id).all())
    names = _header_names(db, order, [])
    items = []
    for ln in lines:
        remaining = _dec(ln.qty_produced) - _dec(ln.qty_received)
        if remaining <= 0:
            continue
        product = products.get(ln.product_id)
        pack = int(ln.pack_size or 0)
        cartons, loose = divmod(remaining, pack) if pack > 0 else (ZERO, remaining)
        items.append({
            "stt": len(items) + 1,
            "product_code": ln.product_code or (product.code if product else ""),
            "product_name": product.name if product else "",
            "legal_name": (product.legal_name or "") if product else "",
            "unit_name": units.get(ln.unit_id) or (units.get(product.stock_unit_id) if product else "") or "",
            "cartons": cartons, "loose": loose, "total": remaining,
            "latest_mfg_date": latest.get(ln.id),
            "note": "",
        })
    return {"header": {"so_don": order.code or "", "noi_gia_cong": names["processor"], "ngay_in": _fmt_date(vn_today()),
                       "bien_so": "", "tai_xe": ""},
            "items": items}


def receiving_list_json(db: Session, order) -> dict:
    data = receiving_list(db, order)
    return {"header": data["header"],
            "columns": [{"key": col.key, "label": col.label} for col in RECEIVING_COLUMNS],
            "items": [{**row, "cartons": _num(row["cartons"]), "loose": _num(row["loose"]), "total": _num(row["total"]),
                       "latest_mfg_date": row["latest_mfg_date"].isoformat() if row["latest_mfg_date"] else None}
                      for row in data["items"]]}


def receiving_list_xlsx(db: Session, order) -> tuple[bytes, str]:
    data = receiving_list(db, order)
    head = data["header"]
    header_lines = ["DANH SÁCH HÀNG HÓA CẦN NHẬN", f"Số đơn: {head['so_don']}", f"Nơi gia công: {head['noi_gia_cong']}",
                    f"Ngày in: {head['ngay_in']}", "Biển số xe: ", "Tài xế: "]
    content = _finish_workbook(RECEIVING_COLUMNS, data["items"], "DS nhận hàng", header_lines,
                               total_row=None, sign_labels=("Người giao", "Người nhận"))
    return content, f"{order.code or order.id}-ds-nhan-hang"


def xlsx_download(content: bytes, filename: str):
    from fastapi import Response

    return Response(content=content, media_type=XLSX_MEDIA_TYPE,
                    headers={"Content-Disposition": f'attachment; filename="{build_xlsx_name(filename)}"'})


# ── Phần chung ────────────────────────────────────────────────────────────────────────────────────────

def _finish_workbook(columns, rows, sheet_title: str, header_lines: list[str], *, total_row: dict | None,
                     sign_labels: tuple[str, str]) -> bytes:
    """Ghi bảng bằng `write_xlsx` (định dạng chung của ERP), rồi thêm hàng tổng, hai ô ký, khổ ngang, lặp tiêu đề khi in."""
    from openpyxl import load_workbook
    from openpyxl.styles import Font

    raw = BytesIO()
    write_xlsx(raw, list(columns), rows, sheet_title, header_lines=header_lines)
    raw.seek(0)
    wb = load_workbook(raw)
    ws = wb.active
    head_row = len(header_lines) + 2
    if total_row:
        r = ws.max_row + 1
        for i, col in enumerate(columns, start=1):
            if col.key in total_row:
                value = total_row[col.key]
                cell = ws.cell(row=r, column=i, value=float(value) if isinstance(value, Decimal) else value)
                cell.font = Font(bold=True)
                if isinstance(value, Decimal):
                    cell.number_format = "#,##0.###"
    r = ws.max_row + 3
    ws.cell(row=r, column=2, value=sign_labels[0]).font = Font(bold=True)
    ws.cell(row=r, column=max(len(columns) - 3, 4), value=sign_labels[1]).font = Font(bold=True)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.print_title_rows = f"{head_row}:{head_row}"
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


def _products(db: Session, ids: set) -> dict:
    from app.modules.product.model import Product

    ids = {i for i in ids if i}
    return {p.id: p for p in db.query(Product).filter(Product.id.in_(ids))} if ids else {}


def _unit_names(db: Session, ids: set) -> dict:
    from app.modules.catalog.model import Unit

    ids = {i for i in ids if i}
    return dict(db.query(Unit.id, Unit.name).filter(Unit.id.in_(ids)).all()) if ids else {}


def _dept_data(db: Session, line_ids: list[int], codes: tuple[str, ...]) -> dict:
    """(id dòng, mã bộ phận) -> các ô bộ phận ghi (`data` JSON)."""
    from .model import ProductionDept, ProductionOrderDeptInfo

    if not line_ids:
        return {}
    rows = (db.query(ProductionOrderDeptInfo.order_line_id, ProductionDept.code, ProductionOrderDeptInfo.data)
            .join(ProductionDept, ProductionDept.id == ProductionOrderDeptInfo.dept_id)
            .filter(ProductionOrderDeptInfo.order_line_id.in_(line_ids), ProductionDept.code.in_(codes)).all())
    return {(line_id, code): (data or {}) for line_id, code, data in rows}


def _need_dates(db: Session, line_ids: list[int]) -> dict:
    """Ngày yêu cầu sẵn kho của dòng đơn = ngày cần sớm nhất của các dòng yêu cầu nối với nó."""
    from .model import ProductionOrderLineRequest, ProductionRequestLine

    if not line_ids:
        return {}
    return dict(db.query(ProductionOrderLineRequest.order_line_id, func.min(ProductionRequestLine.need_date))
                .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
                .filter(ProductionOrderLineRequest.order_line_id.in_(line_ids))
                .group_by(ProductionOrderLineRequest.order_line_id).all())


def _header_names(db: Session, order, lines: list) -> dict:
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.product.model import ProductBrand
    from app.modules.supplier.model import Supplier

    processor = db.query(Supplier.name).filter(Supplier.id == order.processor_id).scalar() if order.processor_id else ""
    company = db.query(Company.name).filter(Company.id == order.company_id).scalar() if order.company_id else ""
    owner = (db.query(Employee.full_name).filter(Employee.id == order.owner_id).scalar()
             if getattr(order, "owner_id", None) else "")
    brand_ids = sorted({ln.brand_id for ln in lines if ln.brand_id})
    brands = ([name for (name,) in db.query(ProductBrand.name).filter(ProductBrand.id.in_(brand_ids))
               .order_by(ProductBrand.name)] if brand_ids else [])
    return {"processor": processor or "", "company": company or "", "owner": owner or "", "brands": ", ".join(brands)}


def _composition(blocks: dict, parts: tuple) -> str:
    """Ghép các ô cấu thành của hai khối: *NVL: bên mình X; nơi gia công Y | VTBB: bên mình Z*. Ô trống thì bỏ."""
    out = []
    for code, data in blocks.items():
        bits = [f"{label} {_text(data.get(key))}" for key, label in parts if _text(data.get(key))]
        if bits:
            out.append(f"{_DEPT_LABELS[code]}: " + "; ".join(bits))
    return " | ".join(out)


def _carton_text(cartons: int, loose: Decimal, unit_name: str) -> str:
    """*50 thùng 20 gói* (A1 chốt Q1 B); chia hết thì *50 thùng*."""
    text = f"{cartons:,} thùng".replace(",", ".")
    if loose:
        text += f" {_fmt_qty(loose)} {(unit_name or 'lẻ').lower()}"
    return text


def _display(col: Col, value) -> str | int | float | None:
    if value is None:
        return None
    if col.kind == "date":
        return _fmt_date(value)
    if col.kind in ("qty", "int"):
        return _fmt_qty(_dec(value))
    return value


def _text(value) -> str:
    return "" if value is None else str(value).strip()


def _fmt_date(value) -> str:
    return value.strftime("%d/%m/%Y") if isinstance(value, date) else ""


def _fmt_qty(value: Decimal) -> str:
    """Số để IN: dấu chấm nghìn, phẩy thập phân, bỏ số 0 thừa (5.020; 12,5)."""
    value = _dec(value)
    text = f"{int(value):,}" if value == value.to_integral_value() else f"{value.normalize():,f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def _num(value) -> str:
    """Số trong JSON: chuỗi thập phân như các đường khác của Sản xuất (`"3500.000"` → `"3500"`)."""
    value = _dec(value)
    return str(int(value)) if value == value.to_integral_value() else format(value.normalize(), "f")


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO
