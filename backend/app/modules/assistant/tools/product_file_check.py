"""Đối chiếu dòng AI chép với đúng ô trong tệp Excel (duoc-CR-905).

Thử thật 25/12: tệp ghi phân loại *Không có thật*, AI tự đổi thành *Nắp Hdpe* dù đã dặn chép nguyên văn. Lời dặn không đủ nên máy so lại các ô
quyết định mã hàng rồi NÊU RA; không tự sửa, vì có khi chính người dùng nhờ đổi.
"""
from __future__ import annotations

from app.modules.catalog.name_key import normalize_name_key

from .product_spec_common import cut

FILE_ROWS_ARG = "_file_rows"     # tham số ẩn do máy gắn, model không thấy
MAX_FILE_ROWS = 2000
#  Tiêu đề cột (đã bỏ dấu, bỏ dấu sao) ra ô của bản nháp.
_FIELD_BY_HEADER = {
    "ten hang": "name", "ten san pham": "name", "ten vat tu": "name", "ten hang hoa": "name",
    "ma hang": "code", "ma san pham": "code", "ma vat tu": "code", "phan loai": "item_group", "phan loai hang": "item_group",
    "don vi tinh": "unit", "dvt": "unit", "thuong hieu": "brand", "ma vach": "barcode", "barcode": "barcode"}
_LABELS = {"code": "mã hàng", "item_group": "phân loại", "unit": "đơn vị tính", "brand": "thương hiệu", "barcode": "mã vạch"}


def _fold(text) -> str:
    return normalize_name_key(str(text or "")).replace(" ", "")


def parse_file_rows(text: str) -> list[dict]:
    """Các dòng của bảng có cột tên hàng trong chữ đọc từ Excel (`excel_attachment.read_excel_text`). Không thấy bảng thì trả rỗng."""
    rows, fields = [], []
    for line in text.splitlines():
        number, mark, body = line.partition(": ")
        if not mark or not number.isdigit():
            fields = []                      # sang trang tính khác thì tìm lại dòng tiêu đề
            continue
        cells = [c.strip() for c in body.split(" | ")]
        headers = [_FIELD_BY_HEADER.get(normalize_name_key(c.replace("*", " "))) for c in cells]
        if "name" in headers and len({h for h in headers if h}) > 1:
            fields = headers
        elif fields and len(cells) <= len(fields):   # ô có sẵn dấu | làm lệch cột: bỏ qua dòng đó
            row = {f: c for f, c in zip(fields, cells) if f and c}
            if row.get("name"):
                rows.append(row)
    return rows[:MAX_FILE_ROWS]


def find_changed_cells(item: dict, file_rows: list[dict]) -> list[str]:
    """Ô nào của dòng này khác với tệp. Tên trùng nhiều dòng thì khớp một dòng bất kỳ là được."""
    same_name = [r for r in file_rows if _fold(r.get("name")) == _fold(item["name"])]
    changed = []
    for field, label in _LABELS.items():
        cells = [r[field] for r in same_name if r.get(field)]
        if cells and len(cells) == len(same_name) and _fold(item[field]) not in {_fold(c) for c in cells}:
            now = f"AI đổi thành \"{cut(item[field], 80)}\"" if item[field] else "AI chưa đọc"
            changed.append(f"File ghi {label} \"{cut(cells[0], 80)}\", {now}")
    return changed
