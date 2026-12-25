"""Xuất Excel (.xlsx) cho các màn danh sách — CR-068.

Dùng chung cho Yêu cầu mua hàng, Yêu cầu báo giá, Đơn mua hàng và Tiến độ mua hàng:
mỗi màn khai báo bộ cột (`Col`) rồi gọi `xlsx_response`. Quy ước chung:

- Số giữ nguyên KIỂU SỐ (không kèm chữ "đ") để cộng / lọc / pivot ngay trong Excel.
- Ngày lưu dạng chuỗi 'YYYY-MM-DD' được đổi sang kiểu ngày của Excel (hiện dd/mm/yyyy),
  còn `created_at` là mốc UTC nên phải quy về giờ VN cho khớp màn hình.
- Dòng tiêu đề in đậm, CHỮ ĐEN trên nền xanh nhạt, đóng băng để cuộn vẫn thấy.

Phạm vi dữ liệu và việc che cột nhạy cảm KHÔNG xử lý ở đây — mỗi màn tự dựng câu truy vấn
đã qua `apply_scope` rồi mới đưa dòng vào đây.
"""
from datetime import date, datetime, timedelta
from decimal import Decimal
from io import BytesIO
from typing import Any, Iterable, NamedTuple

from fastapi import HTTPException
from fastapi.responses import Response
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

MAX_ROWS = 5000
"""Trần số dòng cho một lần xuất — vượt thì bắt lọc bớt hoặc tự tick chọn."""

VN_OFFSET = timedelta(hours=7)
XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

#  DÒNG TIÊU ĐỀ: chữ ĐEN trên nền xanh nhạt (khách báo 25/08/2026).
#  Bản cũ là chữ TRẮNG trên nền xanh đậm `1F3864`. Đẹp khi mọi thứ nguyên vẹn,
#  nhưng chữ trắng chỉ đọc được KHI CÒN NỀN: file đi qua một vòng chuyển đổi
#  (mở bằng Google Sheets / LibreOffice, dán sang bảng khác, xem trước trong
#  Outlook) là nền rơi trước, chữ trắng ở lại — người nhận thấy hàng tiêu đề
#  trắng trơn, phải bấm từng ô đọc thanh công thức mới biết cột nào là cột nào.
#  Chữ đen thì mất nền vẫn đọc được, nên chọn phía hỏng-mà-vẫn-dùng-được.
HEAD_TEXT = "000000"
HEAD_BG = "D9E2F3"

_FORMATS = {
    "money": "#,##0",          # tiền: thành tiền, tổng tiền
    "price": "#,##0.####",     # đơn giá giữ 4 số lẻ (theo migration d4b9e7c1a305)
    "qty": "#,##0.###",        # số lượng giữ 3 số lẻ
    "int": "#,##0",
    # bao-CR (P03 báo cáo Haravan): giá trị LƯU SẴN theo thang 0-100 (vd 42.5 = "42.5%"),
    # định dạng CHỮ "%" gắn thẳng vào chuỗi định dạng nên KHÔNG nhân lại 100 như toán tử % thật.
    "percent": '0.0"%"',
    # duoc-CR-657: số thập phân thuần (ngày, tỷ lệ) — None là "chưa có số", để RỖNG chứ không phải 0.
    "decimal": "#,##0.00",
    "date": "dd/mm/yyyy",
    "datetime": "dd/mm/yyyy hh:mm",
}
_RIGHT = {"money", "price", "qty", "int", "percent", "decimal"}

#  M5 — ký tự mở đầu khiến Excel/LibreOffice/Google Sheets hiểu một Ô CHUỖI là công thức.
_FORMULA_TRIGGER_CHARS = ("=", "+", "-", "@", "\t", "\r")


def guard_formula_row(ws, values) -> list:
    """Một dòng cho `ws.append(...)` mà ô CHUỖI mở đầu bằng = + - @ (hay tab / xuống dòng) không bị Excel chạy như công
    thức (bao-CR-723 / BM-033). Giá trị giữ NGUYÊN — chỉ ép kiểu ô về chuỗi, nên tệp xuất nạp lại vẫn ra đúng chữ.
    Dùng được cho cả sổ thường lẫn sổ `write_only` (openpyxl nhận ô dựng sẵn trong `append`)."""
    out = []
    for v in values:
        if isinstance(v, str) and v[:1] in _FORMULA_TRIGGER_CHARS:
            c = WriteOnlyCell(ws, value=v)
            c.data_type = "s"
            out.append(c)
        else:
            out.append(v)
    return out


def guard_workbook(wb):
    """Rà cả sổ (sổ thường, KHÔNG phải `write_only`) ngay trước khi lưu: ô nào openpyxl đã tự suy thành công thức
    (chuỗi mở đầu bằng `=`) thì ép về chuỗi — giữ nguyên chữ (bao-CR-726 / BM-033). Dùng cho các bộ dựng sổ tự đặt ô
    (báo cáo Excel, tệp mẫu nhập, sổ tải về) thay vì vá từng `ws.cell`. Chuỗi mở đầu bằng + - @ openpyxl đã lưu là
    chuỗi nên vô hại. CHÚ Ý: sổ nào cố ý ghi công thức thật thì KHÔNG được gọi hàm này. Trả lại chính `wb`."""
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f" and isinstance(c.value, str):
                    c.data_type = "s"
    return wb


class Col(NamedTuple):
    """Một cột trong file xuất. `kind` quyết định định dạng ô Excel."""

    key: str
    label: str
    kind: str = "text"   # text | money | price | qty | int | percent | date | datetime | bool
    width: int = 16
    #  Cột THAM CHIẾU: giá trị (id) được đổi sang MÃ của bảng đích để import lại
    #  được. "company" | "department" | "employee" | "self" (cùng bảng, vd parent).
    ref: str | None = None


def parse_ids(ids: str | None) -> list[int]:
    """'12, 15,x' -> [12, 15]. Rỗng -> [] (nghĩa là xuất theo bộ lọc, không theo tick chọn)."""
    if not ids:
        return []
    return [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]


def pick_columns(spec: Iterable[Col], wanted: str | None, always: Iterable[str] = ()) -> list[Col]:
    """Lọc bộ cột theo danh sách key người dùng đang hiện trên bảng (`cols=a,b,c`).

    Giữ ĐÚNG THỨ TỰ người dùng thấy trên màn hình. Key lạ thì bỏ qua (bảng đổi cột,
    localStorage cũ...). Không truyền gì -> lấy trọn bộ cột khai báo.
    `always` là các cột luôn xuất dù có hiện trên bảng hay không (vd cụm dòng hàng).
    """
    spec = list(spec)
    by_key = {c.key: c for c in spec}
    keys = [k.strip() for k in (wanted or "").split(",") if k.strip()]
    if not keys:
        return spec
    out = [by_key[k] for k in keys if k in by_key]
    seen = {c.key for c in out}
    out += [by_key[k] for k in always if k in by_key and k not in seen]
    return out or spec


def check_row_limit(n: int, limit: int | None = None) -> None:
    """`limit`: màn danh mục lớn (mã hàng) tự khai trần riêng, các màn khác giữ `MAX_ROWS`."""
    limit = MAX_ROWS if limit is None else limit
    if n > limit:
        raise HTTPException(400, f"Kết quả {n:,} dòng, vượt mức {limit:,} dòng cho một lần xuất — "
                                 f"hãy lọc bớt hoặc tự tick chọn các phiếu cần xuất")


def _to_date(v: Any):
    """Chuỗi 'YYYY-MM-DD' -> date của Excel. Giá trị lạ trả nguyên văn để không nuốt dữ liệu."""
    if isinstance(v, (datetime, date)):
        return v
    s = str(v or "").strip()
    if not s:
        return None
    try:
        return datetime.strptime(s[:10], "%Y-%m-%d").date()
    except ValueError:
        return s


def _to_datetime(v: Any):
    """`created_at` lưu UTC (naive) -> quy về giờ VN cho khớp với màn hình."""
    if isinstance(v, datetime):
        return v + VN_OFFSET
    return _to_date(v)


def cell_value(col: Col, row: dict) -> Any:
    v = row.get(col.key)
    if col.kind in ("money", "price", "qty", "int", "percent", "decimal"):
        if v is None:
            #  Review khung báo cáo P03 (28/09/2026): CHỈ kind="percent" coi `None` là "chưa
            #  có dữ liệu" (mẫu số 0 của một chỉ số dẫn xuất — xem `report_compute.compute_
            #  derived`) nên để RỖNG thay vì 0 (0% từng đọc nhầm thành "-100% so với kỳ
            #  trước"). Các kind số khác GIỮ NGUYÊN quy None/"" về 0 như mọi màn xuất khác.
            return "" if col.kind in ("percent", "decimal") else 0
        if v == "":
            return 0
        return float(v) if isinstance(v, Decimal) else v
    if col.kind == "date":
        return _to_date(v)
    if col.kind == "datetime":
        return _to_datetime(v)
    if col.kind == "bool":
        #  "Có"/"Không" (không để trống): import lại đọc đúng False, không nhầm mặc định.
        return "Có" if v else "Không"
    return "" if v is None else str(v)


def response_filename(response: Response) -> str:
    """Tên tệp THẬT (kèm ngày) mà `xlsx_response` đã gắn vào tiêu đề tải về — để nhật ký xuất ghi đúng tên người dùng nhận."""
    disposition = response.headers.get("content-disposition", "")
    return disposition.split('filename="', 1)[1].rstrip('"') if 'filename="' in disposition else ""


def _number_format(col: Col, val: Any, tidy_numbers: bool) -> str | None:
    """Định dạng ô. `tidy_numbers`: số lượng / đơn giá tròn thì dùng `#,##0`, vì `#,##0.###` làm Excel hiện `100.` (dấu chấm
    thừa cuối số)."""
    fmt = _FORMATS.get(col.kind)
    if tidy_numbers and col.kind in ("qty", "price") and isinstance(val, (int, float)) and float(val).is_integer():
        return "#,##0"
    return fmt


def build_xlsx_name(filename: str) -> str:
    """Tên tệp tải về: gắn `-DDMMYYYY.xlsx` theo ngày xuất (giờ VN), cùng lối đặt tên với phiếu in (CR-057)."""
    return f"{filename}-{(datetime.utcnow() + VN_OFFSET).strftime('%d%m%Y')}.xlsx"


def _style_cell(cell, *, number_format: str | None = None, right: bool = False, bold: bool = False):
    if number_format:
        cell.number_format = number_format
    if right:
        cell.alignment = Alignment(horizontal="right")
    if bold:
        cell.font = Font(bold=True)
    return cell


def write_xlsx(target, columns: list[Col], rows: Iterable[dict], sheet_title: str = "", *,
               header_lines: list[str] | None = None, total_keys: Iterable[str] = (),
               tidy_numbers: bool = False) -> int:
    """Ghi sổ Excel xuống `target` (đường dẫn hoặc tệp đang mở) kiểu GHI DẦN, trả số dòng dữ liệu (duoc-CR-908).

    `rows` có thể là bộ sinh: mỗi dòng ghi xong là bỏ, RAM không tăng theo số dòng. Chế độ `write_only` của openpyxl bắt
    khai độ rộng cột và dòng cố định TRƯỚC dòng đầu tiên; vùng lọc tự động thì đặt cuối, lúc đã biết dòng cuối.
    Ba tham số tùy chọn: xem `xlsx_response`.
    """
    wb = Workbook(write_only=True)
    ws = wb.create_sheet((sheet_title or "Du lieu")[:31])
    head_row = len(header_lines) + 2 if header_lines else 1
    for i, col in enumerate(columns, start=1):
        ws.column_dimensions[get_column_letter(i)].width = col.width
    ws.freeze_panes = f"A{head_row + 1}"
    totals = dict.fromkeys(total_keys, 0)
    count = 0
    #  Kiểu ô dựng một lần cho mỗi (định dạng, canh phải) rồi dùng lại; dựng riêng từng ô thì chậm hẳn.
    styles: dict[tuple[str | None, bool], Any] = {}

    try:
        for i, text in enumerate(header_lines or []):
            c = WriteOnlyCell(ws, value=text)
            c.data_type = "s"
            if i == 0:
                c.font = Font(bold=True, size=13)
            ws.append([c])
        if header_lines:
            ws.append([])

        head_font = Font(bold=True, color=HEAD_TEXT)
        head_fill = PatternFill("solid", fgColor=HEAD_BG)
        head_cells = []
        for col in columns:
            c = WriteOnlyCell(ws, value=col.label)
            c.font, c.fill = head_font, head_fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            head_cells.append(c)
        ws.append(head_cells)

        for row in rows:
            cells = []
            for col in columns:
                val = cell_value(col, row)
                if col.key in totals and isinstance(val, (int, float)) and not isinstance(val, bool):
                    totals[col.key] += val
                key = (_number_format(col, val, tidy_numbers), col.kind in _RIGHT)
                #  M5 (review khung báo cáo P03, 28/09/2026): openpyxl tự suy CHUỖI mở đầu bằng =/+/-/@ hay tab/CR thành
                #  công thức; ép lại 's' để Excel/LibreOffice hiện NGUYÊN VĂN. Áp cho MỌI cột chữ vì tên NCC, phòng ban,
                #  ghi chú đều do người dùng gõ tay.
                risky = isinstance(val, str) and val[:1] in _FORMULA_TRIGGER_CHARS
                if risky or key != (None, False):
                    c = WriteOnlyCell(ws, value=val)
                    if risky:
                        c.data_type = "s"
                    if key not in styles:
                        styles[key] = _style_cell(WriteOnlyCell(ws), number_format=key[0], right=key[1])._style
                    c._style = styles[key]
                    cells.append(c)
                else:
                    cells.append(val)
            ws.append(cells)
            count += 1

        if totals and count:
            ws.append(_build_total_cells(ws, columns, totals, tidy_numbers))
        ws.auto_filter.ref = f"A{head_row}:{get_column_letter(max(len(columns), 1))}{head_row + count}"
        wb.save(target)
    except BaseException:
        #  openpyxl giữ trang đang ghi ở một tệp tạm riêng, chỉ tự xóa lúc tiến trình thoát: hỏng giữa chừng thì dọn ngay.
        _discard_sheet(ws)
        raise
    return count


def _build_total_cells(ws, columns: list[Col], totals: dict, tidy_numbers: bool) -> list:
    """Dòng *Tổng* cuối bảng: ô chữ đầu tiên ghi *Tổng*, các cột trong `totals` ghi số đã cộng dồn."""
    cells: list = []
    label_done = False
    for col in columns:
        if col.key in totals:
            total = totals[col.key]
            cells.append(_style_cell(WriteOnlyCell(ws, value=total), right=True, bold=True,
                                     number_format=_number_format(col, total, tidy_numbers) or "#,##0"))
        elif not label_done:
            cells.append(_style_cell(WriteOnlyCell(ws, value="Tổng"), bold=True))
            label_done = True
        else:
            cells.append(None)
    return cells


def _discard_sheet(ws) -> None:
    try:
        ws.close()
        ws._writer.cleanup()
    except Exception:  # noqa: BLE001 — đang xử lý một lỗi khác, không để việc dọn che mất lỗi gốc
        pass


def xlsx_response(filename: str, columns: list[Col], rows: Iterable[dict], sheet_title: str = "", *,
                  header_lines: list[str] | None = None, total_keys: Iterable[str] = (),
                  tidy_numbers: bool = False) -> Response:
    """Dựng file .xlsx và trả về cho trình duyệt tải xuống.

    `filename` chưa gồm đuôi và ngày (`build_xlsx_name` tự gắn). Danh sách tới hàng chục nghìn dòng thì dùng
    `core/export_stream.py`: hàm này vẫn giữ cả tệp đã nén trong RAM.

    Ba tham số tùy chọn (bao-CR-810, soát Báo cáo kho 21/12/2026); không truyền thì tệp y như cũ:
    - `header_lines`: khối chữ đầu tệp (dòng đầu in đậm là tên báo cáo; sau đó kỳ, bộ lọc, người xuất, giờ xuất), cách
      một dòng trống rồi tới dòng tiêu đề cột. Cố định khung và bộ lọc tự động đặt ở dòng tiêu đề cột.
    - `total_keys`: các cột được cộng ở dòng *Tổng* cuối bảng (ô chữ đầu tiên ghi *Tổng*); dòng tổng nằm ngoài vùng lọc
      tự động để sắp xếp trong Excel không kéo nó vào giữa.
    - `tidy_numbers`: số lượng, đơn giá tròn không hiện dấu chấm thừa.
    """
    buf = BytesIO()
    write_xlsx(buf, columns, rows, sheet_title, header_lines=header_lines, total_keys=total_keys,
               tidy_numbers=tidy_numbers)
    return Response(
        content=buf.getvalue(), media_type=XLSX_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{build_xlsx_name(filename)}"'},
    )
