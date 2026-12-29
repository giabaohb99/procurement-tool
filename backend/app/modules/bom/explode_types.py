"""Kiểu dữ liệu của hàm bung lượng `explode_bom` (duoc-CR-814). HỢP ĐỒNG VỚI KHO K2: tên và kiểu trường cố định (có bài kiểm)."""
from dataclasses import dataclass, field
from decimal import Decimal

MAX_OUTPUT_LINES = 5000       # quá thì `BomTooLarge`
MAX_NODES_PER_TIER = 2000     # số bản chọn ở một tầng, quá thì `BomTooLarge`
MAX_DEPTH = 10                # bung tới tầng 11 thì `BomTooDeep`
MAX_INPUT_QTY = Decimal(10) ** 9

WARN_TEXT = {
    "pack_qty_zero": "Dòng theo thùng / hộp nhưng quy cách bằng 0, dòng không ra lượng",
    "unit_category_mismatch": "Đơn vị của dòng khác nhóm đơn vị tồn của thành phần, giữ đơn vị của dòng",
    "missing_density": "Thiếu tỷ trọng để đổi thể tích sang khối lượng, giữ đơn vị của dòng",
    "unit_no_factor": "Đơn vị chưa có hệ số quy đổi, giữ đơn vị của dòng",
    "component_no_stock_unit": "Thành phần chưa có đơn vị tồn, giữ đơn vị của dòng",
    "product_no_stock_unit": "Mã được làm ra chưa có đơn vị tồn, dùng nguyên lượng cần làm",
    "unit_missing": "Dòng chưa có đơn vị để đổi, giữ nguyên lượng",
    "pinned_bom_retired": "Bản ghim đã hết hiệu lực và chuỗi thay thế bị đứt, đã chọn theo bản mặc định",
}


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
    net_qtys: list[Decimal] = field(default_factory=list)   # song song với `lines`: lượng CHƯA kể hao hụt của chính dòng đó, đã làm tròn
    loss_pcts: list[Decimal] = field(default_factory=list)  # song song với `lines`: hao hụt (%) đã áp
