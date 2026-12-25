"""Tệp Excel mẫu để nhờ Trợ lý tạo nhiều mã sản phẩm (duoc-CR-905).

Ba trang: *Sản phẩm cần tạo* (chỉ có dòng tiêu đề), *Danh mục chọn* (nguồn của các ô chọn, lấy từ danh mục ĐANG dùng), *Hướng dẫn* (giải thích
từng cột và ví dụ). Khi tệp được gửi lại, máy chỉ đọc trang đầu (`excel_attachment.py`) nên ví dụ không bị tạo nhầm thành mã.
"""
from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter, quote_sheetname
from openpyxl.worksheet.datavalidation import DataValidation

from app.core.export_xlsx import HEAD_BG, HEAD_TEXT, guard_formula_row
from app.core.product_codes import ITEM_ROLE_LABELS, AttributeDataType
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.model import ProductBrand
from app.modules.product_attribute.attribute_read_service import list_attributes

from .excel_attachment import DATA_SHEET, GUIDE_SHEET, LIST_SHEET
from .tools.product_batch_tool import MAX_ROWS
from .tools.product_draft_input import ROLE_NAMES

FILENAME = "mau-tao-san-pham.xlsx"
TEXT_FORMAT = "@"               # mã hàng, mã vạch: giữ số 0 đầu, không đổi thành 8,93E+12
_HEAD_FONT = Font(bold=True, color=HEAD_TEXT)
_HEAD_FILL = PatternFill("solid", fgColor=HEAD_BG)


def _build_columns(db) -> list[tuple[str, int, str, list[str], str]]:
    """`(tiêu đề, bề rộng, giải thích, danh sách chọn, ví dụ)` theo thứ tự trên tệp."""
    names = lambda model: [n for (n,) in db.query(model.name).filter(model.is_active.is_(True)).order_by(model.name)]  # noqa: E731
    brands = [n for (n,) in db.query(ProductBrand.name).order_by(ProductBrand.name)]
    columns = [
        ("Mã hàng", 14, "Trống thì máy lấy số kế tiếp của phân loại. Mã không đổi được sau khi tạo.", [], ""),
        ("Tên hàng *", 40, "Bắt buộc.", [], "Nắp HDPE cổ 43 màu trắng"),
        ("Phân loại *", 20, "Bắt buộc với vật tư bao bì. Chọn trong danh sách.", names(ItemGroup), "Nắp Hdpe"),
        ("Loại mã", 18, "Trống thì máy suy theo phân loại.", [ITEM_ROLE_LABELS[r] for r in ROLE_NAMES.values()], ""),
        ("Đơn vị tính", 12, "Trống thì máy suy theo phân loại.", names(Unit), "Cái"),
        ("Thương hiệu", 18, "Không bắt buộc.", brands, ""),
        ("Dùng cho thành phẩm", 20, "Không bắt buộc. Ghi MÃ thành phẩm dùng bao bì này.", [], ""),
        ("Mã vạch", 18, "Không bắt buộc.", [], ""),
        ("Thông số kỹ thuật", 30, "Không bắt buộc. Phần không có cột riêng.", [], ""),
    ]
    samples = {"Chất liệu": "HDPE", "Cổ chai": "43", "Màu sắc": "Trắng"}
    for attr in list_attributes(db, is_active=True):
        kind, unit = attr["data_type"], attr["unit_name"]
        options = [o["label"] for o in attr["options"] if o["is_active"]] if kind == AttributeDataType.CHOICE else []
        note = "Thuộc tính, không bắt buộc. "
        if kind == AttributeDataType.NUMBER:
            note += f"Ghi số{f', đơn vị {unit}' if unit else ''}."
        elif kind == AttributeDataType.BOOLEAN:
            options, note = ["Có", "Không"], note + "Chọn Có hoặc Không."
        elif options:
            note += "Chọn trong danh sách."
        sample = samples.get(attr["name"], "")
        columns.append((f"{attr['name']} ({unit})" if unit else attr["name"], 16, note, options,
                        sample if not options or sample in options else ""))
    return columns


def _style_head(ws, count: int) -> None:
    for i in range(1, count + 1):
        cell = ws.cell(row=1, column=i)
        cell.font, cell.fill = _HEAD_FONT, _HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def build_product_template(db) -> bytes:
    columns = _build_columns(db)
    wb = Workbook()
    ws = wb.active
    ws.title = DATA_SHEET
    lists, guide = wb.create_sheet(LIST_SHEET), wb.create_sheet(GUIDE_SHEET)
    ws.append(guard_formula_row(ws, [c[0] for c in columns]))
    _style_head(ws, len(columns))
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = "C2"
    list_column = 0
    for i, (label, width, _, options, _) in enumerate(columns, start=1):
        letter = get_column_letter(i)
        ws.column_dimensions[letter].width = width
        if label in ("Mã hàng", "Mã vạch"):
            for row in range(2, MAX_ROWS + 2):
                ws.cell(row=row, column=i).number_format = TEXT_FORMAT
        if not options:
            continue
        list_column += 1
        source = get_column_letter(list_column)
        for row, value in enumerate([label, *options], start=1):
            cell = lists.cell(row=row, column=list_column, value=value)
            cell.data_type = "s"        # nhãn mở đầu bằng = + - @ không được thành công thức
        lists.column_dimensions[source].width = 26
        #  Danh sách đặt ở trang riêng vì ô chọn gõ thẳng chỉ chứa được 255 ký tự. Gõ ngoài danh sách thì nhắc, không chặn.
        rule = DataValidation(type="list", formula1=f"{quote_sheetname(LIST_SHEET)}!${source}$2:${source}${len(options) + 1}",
                              allow_blank=True, errorStyle="warning", showErrorMessage=True,
                              errorTitle="Ngoài danh mục", error="Giá trị này chưa có trong danh mục, Trợ lý sẽ hỏi lại.")
        ws.add_data_validation(rule)
        rule.add(f"{letter}2:{letter}{MAX_ROWS + 1}")
    _style_head(lists, list_column)
    for text in ("Cách dùng: điền trang đầu, mỗi hàng một sản phẩm, lưu lại rồi gửi cho Trợ lý AI và nhắn: tạo giúp các sản phẩm trong file này.",
                 f"Mỗi lượt tối đa {MAX_ROWS} sản phẩm. Trợ lý hiện bảng để xem lại, bấm Tạo thì mới có mã.",
                 "Giữ nguyên dòng tiêu đề. Cột không dùng thì để trống hoặc xóa đi."):
        guide.append([text])
    guide.append([])
    guide.append(["Cột", "Giải thích", "Ví dụ"])
    for cell in guide[guide.max_row]:
        cell.font, cell.fill = _HEAD_FONT, _HEAD_FILL
    for label, _, note, _, sample in columns:
        guide.append(guard_formula_row(guide, [label, note, sample]))
    for letter, width in (("A", 26), ("B", 70), ("C", 30)):
        guide.column_dimensions[letter].width = width
    out = BytesIO()
    wb.save(out)
    return out.getvalue()
