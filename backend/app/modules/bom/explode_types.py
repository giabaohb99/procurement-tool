"""Kiểu dữ liệu của hàm bung lượng `explode_bom` (duoc-CR-814). HỢP ĐỒNG VỚI KHO K2: tên và kiểu trường cố định (có bài kiểm)."""
from dataclasses import dataclass, field
from decimal import Decimal

MAX_OUTPUT_LINES = 5000       # quá thì `BomTooLarge`
MAX_NODES_PER_TIER = 2000     # số bản chọn ở một tầng, quá thì `BomTooLarge`
MAX_DEPTH = 10                # bung tới tầng 11 thì `BomTooDeep`
MAX_INPUT_QTY = Decimal(10) ** 9


@dataclass
class ExplodedLine:
    """Một dòng kết quả. `level` 1 = tầng trực tiếp của bản được gọi; tầng con luôn bằng tầng cha cộng 1."""

    level: int
    parent_product_id: int
    parent_product_code: str
    parent_bom_id: int
    component_id: int | None            # trống = dòng không mã (chỉ có `component_text`), không trừ kho, không bung tiếp
    component_code: str
    component_text: str
    line_roles: list[int]               # các vai đã cộng, vai đầu theo `line_no`
    supplied_by: int                    # đúng chữ của dòng
    qty: Decimal                        # đã làm tròn, theo `unit_id`
    unit_id: int | None
    unit_name: str
    is_stock_item: bool
    child_bom_id: int | None            # bản tầng dưới đã chọn
    effective_supplied_by: int          # kế thừa từ tổ tiên do khách (2) / nơi gia công (3) lo; để giá vốn và Kho không trừ nhầm
    warnings: list[str] = field(default_factory=list)   # mã cảnh báo của riêng dòng


@dataclass
class ExplodeResult:
    lines: list[ExplodedLine] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)   # {code, message, product_code}
