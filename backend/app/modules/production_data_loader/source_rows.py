"""Dòng trung gian giữa bộ đọc và bộ lập kế hoạch: theo MÃ trường chuẩn, chưa có id database."""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SourceRow:
    """Một dòng dữ liệu của một vai nguồn.

    raw      giá trị gốc theo trường (ô lỗi công thức KHÔNG có mặt ở đây, nằm ở `errors`)
    errors   trường -> loại lỗi công thức (`#N/A`...); ô lỗi coi như ô thiếu
    dirty    trường có ký tự lạ đã làm sạch (L20)
    """

    role: str
    row_no: int
    raw: dict[str, Any] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)
    dirty: set[str] = field(default_factory=set)
    extra_text_cols: int = 0           # số ô có chữ ngoài các trường đã nhận (để biết dòng có nội dung)

    def text(self, name: str) -> str:
        """Chữ đã dọn của trường (rỗng nếu thiếu hoặc lỗi)."""
        from .cell_values import clean_text
        return clean_text(self.raw.get(name))[0]

    def has_content(self) -> bool:
        return bool(self.raw) or bool(self.errors) or self.extra_text_cols > 0


@dataclass
class SheetResult:
    """Kết quả đọc một vai: sheet đã chọn, bản đồ cột, dòng, và các cột không trường nào nhận (L15)."""

    role: str
    sheet_name: str
    header_row: int
    rows: list[SourceRow]
    field_columns: dict[str, int]
    unmapped_columns: int
    total_rows: int


class SourceError(Exception):
    """Lỗi cấu trúc nguồn khiến phải DỪNG (thiếu trường bắt buộc, cột mơ hồ, khối đổi bố cục, tệp hỏng)."""
