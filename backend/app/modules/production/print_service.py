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
    ("tong_thung", "Tổng số thùng chẵn"),
    ("tong_thanh_pham", "Tổng thành phẩm kể cả mẫu"),
)

#  Cột STT rồi 18 cột của sheet GỬI ĐƠN NCC (plan mục 18.5), nhãn đúng bản mẫu đã duyệt (`PCOLS`, Agent 4 rà 26/12).
LINE_COLUMNS: tuple[Col, ...] = (
    Col("stt", "STT", "int", width=6),
    Col("ma_san_pham", "Mã sản phẩm", width=14),
    Col("ten_san_pham", "Tên sản phẩm", width=30),
    Col("ten_phap_ly", "Tên pháp lý", width=30),
    Col("cong_thuc", "Công thức", width=18),
    Col("mau_btp", "Màu BTP", width=16),
    Col("dvt", "ĐVT", width=8),
    Col("quy_cach_thung", "Quy cách thùng", "int", width=10),
    Col("so_thung", "Số lượng (thùng)", width=18),
    Col("so_thanh_pham", "Số lượng thành phẩm, kể cả mẫu", "qty", width=14),
    Col("ngay_san_kho", "Ngày yêu cầu sẵn kho", "date", width=13),
    Col("ghi_chu", "Ghi chú", width=24),
    Col("cau_thanh_noi_bo", "Cấu thành nội bộ", width=30),
    Col("cau_thanh_thue", "Cấu thành thuế", width=30),
    Col("vtbb_chai", "VTBB: Chai/Xô/Can", width=18),
    Col("vtbb_nap", "VTBB: Nắp", width=16),
    Col("vtbb_nhan", "VTBB: Nhãn/Túi", width=18),
    Col("vtbb_ndt", "VTBB: NDT", width=14),
    Col("vtbb_thung", "VTBB: Thùng", width=16),
)

#  Cột vật tư bao bì -> khóa ô của bộ phận VTBB (`dept_seed.SYSTEM_FIELDS["VTBB"]`, tệp của Agent 5).
PACKAGING_FIELDS = {"vtbb_chai": "pkg_bottle", "vtbb_nap": "pkg_cap", "vtbb_nhan": "pkg_label", "vtbb_ndt": "pkg_ndt",
                    "vtbb_thung": "pkg_carton"}
#  Hai cột cấu thành theo bản mẫu: *Bên mình: a, b; Khách hàng: c; NCC: d*, mỗi bên ghép giá trị của khối Nguyên liệu và
#  khối Vật tư bao bì.
_COMPOSITION_PARTS = {
    "cau_thanh_noi_bo": (("comp_internal_own", "Bên mình"), ("comp_internal_customer", "Khách hàng"),
                         ("comp_internal_processor", "NCC")),
    "cau_thanh_thue": (("comp_tax_own", "Bên mình"), ("comp_tax_processor", "NCC")),
}

#  10 cột của bản in Danh sách hàng cần nhận (plan mục 18.6, bản mẫu).
RECEIVING_COLUMNS: tuple[Col, ...] = (
    Col("stt", "STT", "int", width=6),
    Col("product_code", "Mã HH", width=14),
    Col("product_name", "Tên sản phẩm", width=30),
    Col("legal_name", "Tên pháp lý", width=30),
    Col("unit_name", "ĐVT", width=8),
    Col("cartons", "Số lượng thùng", "qty", width=12),
    Col("loose", "Số lượng lẻ chai, gói", "qty", width=12),
    Col("total", "Tổng thành phẩm", "qty", width=14),
    Col("latest_mfg_date", "Ngày sản xuất", "date", width=13),
    Col("note", "Ghi chú", width=24),
)


# ── Đơn gửi nơi gia công ──────────────────────────────────────────────────────────────────────────────

def build_print_context(db: Session, order) -> dict:
    """Dữ liệu in của một đơn: `draft`, `header` (khóa đầu đơn đã định dạng), `columns`, `rows` (giá trị thô cho ô Excel)
    và `rows_text` (chuỗi để hiện). Số truy vấn cố định, không truy vấn trong vòng lặp dòng."""
    lines = _order_lines(db, order.id)
    dept_data = _dept_data(db, [ln.id for ln, _names in lines], ("NVL", "VTBB"))
    need_dates = _need_dates(db, [ln.id for ln, _names in lines])
    names = _header_names(db, order, {names["brand_name"] for _ln, names in lines if names["brand_name"]})

    rows, total_cartons, total_qty = [], 0, ZERO
    for index, (ln, info) in enumerate(lines, start=1):
        unit_name = info["unit_name"]
        send_qty = _dec(ln.qty_ordered) + _dec(ln.qty_sample)
        pack = int(ln.pack_size or 0)
        cartons, loose = divmod(send_qty, pack) if pack > 0 else (ZERO, send_qty)
        total_cartons += int(cartons)
        total_qty += send_qty
        nvl, vtbb = dept_data.get((ln.id, "NVL"), {}), dept_data.get((ln.id, "VTBB"), {})
        row = {
            "stt": index,
            "ma_san_pham": ln.product_code or info["product_code"],
            "ten_san_pham": info["product_name"],
            "ten_phap_ly": info["legal_name"],
            "cong_thuc": _text(nvl.get("formula")),
            "mau_btp": _text(nvl.get("semi_color")),
            "dvt": unit_name,
            "quy_cach_thung": pack,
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
    head = ctx["header"]
    header_lines = ([DRAFT_BANNER] if ctx["draft"] else []) + [
        "ĐƠN ĐẶT HÀNG GIA CÔNG",
        f"Số: {head['so_don']} · Ngày: {head['ngay_gui'] or _fmt_date(vn_today())}",
        f"Kính gửi: {head['noi_gia_cong']}",
    ] + [f"{label}: {head[key]}" for key, label in HEADER_FIELDS
         if key in ("ngay_don", "cong_ty", "thuong_hieu", "nguoi_phu_trach", "ghi_chu_ncc")]
    rows = [dict(row) for row in ctx["rows"]]
    content = _finish_workbook(
        LINE_COLUMNS, rows, "Đơn gửi NCC", header_lines,
        total_row={"ma_san_pham": "Tổng", "so_thung": f"{ctx['totals']['so_thung_chan']} thùng chẵn",
                   "so_thanh_pham": ctx["totals"]["so_thanh_pham"]},
        sign_labels=("Bên đặt hàng", "Nơi gia công xác nhận"))
    return content, f"{order.code or order.id}-don-gui-ncc"


# ── Danh sách hàng cần nhận ───────────────────────────────────────────────────────────────────────────

def receiving_list(db: Session, order) -> dict:
    """Dòng đơn còn hàng ở kho nơi gia công (phiếu T33, bản mẫu `oPick`): số cần nhận = nhập thành phẩm + nhập dư − nhận về
    + trả hàng, theo số đã vào sổ của các lần nhập chưa bỏ. **Không tính nhập mẫu** (mẫu đi Lab, không về kho công ty).
    Ngày sản xuất: mới nhất của lần nhập thành phẩm hoặc nhập dư."""
    from .model import ProductionReceipt

    lines = _order_lines(db, order.id)
    sums: dict[int, Decimal] = {}
    latest: dict[int, date] = {}
    sign = {1: 1, 3: 1, 4: -1, 5: 1}
    for line_id, kind, qty, mfg in (
            db.query(ProductionReceipt.order_line_id, ProductionReceipt.kind, func.sum(ProductionReceipt.posted_qty),
                     func.max(ProductionReceipt.mfg_date))
            .filter(ProductionReceipt.order_id == order.id, ProductionReceipt.is_cancelled.is_(False),
                    ProductionReceipt.kind.in_(tuple(sign)))
            .group_by(ProductionReceipt.order_line_id, ProductionReceipt.kind).all()):
        sums[line_id] = sums.get(line_id, ZERO) + sign[int(kind)] * _dec(qty)
        if int(kind) in (1, 3) and _dec(qty) > 0 and mfg and (line_id not in latest or mfg > latest[line_id]):
            latest[line_id] = mfg
    names = _header_names(db, order, set())
    items = []
    for ln, info in lines:
        remaining = sums.get(ln.id, ZERO)
        if remaining <= 0:
            continue
        pack = int(ln.pack_size or 0)
        cartons, loose = divmod(remaining, pack) if pack > 0 else (ZERO, remaining)
        items.append({
            "stt": len(items) + 1,
            "product_code": ln.product_code or info["product_code"],
            "product_name": info["product_name"],
            "legal_name": info["legal_name"],
            "unit_name": info["unit_name"],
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
    write_xlsx(raw, list(columns), rows, sheet_title, header_lines=header_lines, tidy_numbers=True)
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


def _order_lines(db: Session, order_id: int) -> list[tuple]:
    """Các dòng đơn kèm tên (mã, tên, tên pháp lý của sản phẩm; đơn vị của dòng, không có thì đơn vị tồn; thương hiệu) —
    MỘT câu nối trái theo khóa chính."""
    from sqlalchemy.orm import aliased

    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product, ProductBrand

    from .model import ProductionOrderLine

    line_unit, stock_unit = aliased(Unit), aliased(Unit)
    rows = (db.query(ProductionOrderLine, Product.code, Product.name, Product.legal_name, line_unit.name,
                     stock_unit.name, ProductBrand.name)
            .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
            .outerjoin(line_unit, line_unit.id == ProductionOrderLine.unit_id)
            .outerjoin(stock_unit, stock_unit.id == Product.stock_unit_id)
            .outerjoin(ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id)
            .filter(ProductionOrderLine.order_id == order_id)
            .order_by(ProductionOrderLine.line_no, ProductionOrderLine.id).all())
    return [(ln, {"product_code": code or "", "product_name": name or "", "legal_name": legal or "",
                  "unit_name": unit or stock or "", "brand_name": brand or ""})
            for ln, code, name, legal, unit, stock, brand in rows]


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


def _header_names(db: Session, order, brands: set[str]) -> dict:
    """Tên nơi gia công, công ty, người phụ trách — MỘT câu nối trái từ đơn."""
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.supplier.model import Supplier

    from .model import ProductionOrder

    row = (db.query(Supplier.name, Company.name, Employee.full_name)
           .select_from(ProductionOrder)
           .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
           .outerjoin(Company, Company.id == ProductionOrder.company_id)
           .outerjoin(Employee, Employee.id == ProductionOrder.owner_id)
           .filter(ProductionOrder.id == order.id).first()) or ("", "", "")
    return {"processor": row[0] or "", "company": row[1] or "", "owner": row[2] or "",
            "brands": ", ".join(sorted(brands))}


def _composition(blocks: dict, parts: tuple) -> str:
    """Bản mẫu: *Bên mình: a, b; Khách hàng: c; NCC: d* — mỗi bên ghép giá trị của khối NVL rồi VTBB; bên trống thì bỏ."""
    out = []
    for key, label in parts:
        values = [_text(data.get(key)) for data in blocks.values() if _text(data.get(key))]
        if values:
            out.append(f"{label}: {', '.join(values)}")
    return "; ".join(out)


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
