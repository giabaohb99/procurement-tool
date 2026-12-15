"""Mô hình kế hoạch: loại lệch L01..L21, một dòng lệch, bộ đếm theo bảng và theo dòng nguồn (duoc-CR-822, phase 03 mục 1.1).

Kế hoạch chỉ ĐẾM và GHI NHẬN lệch; không có id database. Hành động mỗi dòng nguồn: ADD / UPDATE (chỉ điền ô trống) / SKIP / REJECT.
"""
from collections import Counter
from dataclasses import dataclass

ADD, UPDATE, SKIP, REJECT = "ADD", "UPDATE", "SKIP", "REJECT"
LEVEL_DROP, LEVEL_BLANK, LEVEL_WARN, LEVEL_INFO = "bỏ dòng", "để trống", "cảnh báo", "thông tin"

# mã -> (tên loại, bộ phận soát)
LOAI: dict[str, tuple[str, str]] = {
    "L01": ("Mã ở định mức không có ở danh mục", "Điều phối VTBB"),
    "L02": ("Tên pháp lý không khớp, trùng khóa tên khác mã, mã đã gắn tên khác", "Pháp lý"),
    "L03": ("Nơi gia công không khớp", "Điều phối"),
    "L04": ("Hai nguồn ghi khác nhau về một mã (sheet với sheet, sheet với DB)", "Thiết kế, Thu mua"),
    "L05": ("Loại mã không suy được", "Thu mua"),
    "L06": ("Phân loại không có trong danh mục", "Thu mua"),
    "L07": ("Mã thiếu đơn vị, đơn vị lạ", "Thu mua, Thiết kế"),
    "L08": ("Tính chất không chắc, lặp, lệch cỡ", "Thiết kế"),
    "L09": ("Ô ngày không phải ngày, ô ngày lỗi", "Pháp lý"),
    "L10": ("Số không phải số", "Điều phối VTBB"),
    "L11": ("Đã có trên DB, nguồn khác, không đụng", "Người giữ dữ liệu"),
    "L12": ("Giá trị không vào được cột mã (sở hữu tự do, link, công ty lạ, thương hiệu lạ)", "Pháp lý"),
    "L13": ("Chữ dài hơn ràng buộc schema, thiếu giá trị bắt buộc, ô kiểu lạ", "Người nhập sheet"),
    "L14": ("Khối thiết kế ghi trống mà nay có chữ", "Người viết thiết kế"),
    "L15": ("Cột không trường nào nhận", "Người viết từ điển"),
    "L16": ("Đang dùng ánh xạ mặc định", "Người chạy"),
    "L17": ("Hết trần thử lại khi bận", "Người chạy"),
    "L18": ("Service từ chối", "Theo câu lỗi"),
    "L19": ("Mã sai khuôn, mã lặp, ô lỗi ở cột khóa, dòng có chữ mà không mã", "Người nhập sheet"),
    "L20": ("Ký tự lạ đã làm sạch", ""),
    "L21": ("Ô lỗi công thức Excel (#N/A, #REF!...) hoặc chữ giữ chỗ ở cột tên / đơn vị / tùy chọn", "Người nhập sheet"),
}

# trường KHÔNG in giá trị ở báo cáo (công thức pháp lý, nguyên liệu, quy cách, hàm lượng)
NO_PRINT_FIELDS = frozenset({"formula", "spec", "ingredient", "active_ingredient"})


@dataclass(frozen=True)
class Disc:
    loai: str
    level: str
    role: str
    row_no: int
    key: str
    column: str
    detail: str = ""
    value: str = ""
    action: str = ""


class Plan:
    """Gom toàn bộ đầu ra của bộ lập kế hoạch."""

    def __init__(self) -> None:
        self.discs: list[Disc] = []
        self.entity_ops: Counter = Counter()          # (bảng, hành động) -> số
        self.row_ops: dict[str, Counter] = {}         # vai -> hành động của dòng nguồn
        self.row_total: Counter = Counter()           # vai -> số dòng nguồn có nội dung
        self.reject_by: Counter = Counter()           # (vai, loại, cột) -> số dòng bị loại
        self.stats: Counter = Counter()               # số riêng (vd dòng sạch đủ tên + ĐVT + phân loại)
        self.notes: list[str] = []                    # dòng ghi chú toàn cục (thiếu nguồn...)
        self.artifacts: dict = {}                     # đầu ra trung gian cho bộ ghi: cands, processors... (không có ở bản chạy thử cũ)

    def disc(self, loai: str, level: str, role: str, row_no: int, key: str, column: str, detail: str = "", value: str = "",
             action: str = "") -> None:
        self.discs.append(Disc(loai, level, role, row_no, key, column, detail, value, action))

    def reject(self, loai: str, role: str, row_no: int, key: str, column: str, detail: str = "", value: str = "") -> None:
        """Dòng bị loại: ghi lệch kèm đếm theo (vai, loại, cột)."""
        self.disc(loai, LEVEL_DROP, role, row_no, key, column, detail, value, REJECT)
        self.reject_by[(role, loai, column)] += 1
        self.row_op(role, REJECT)

    def row_op(self, role: str, op: str) -> None:
        self.row_ops.setdefault(role, Counter())[op] += 1

    def entity(self, table: str, op: str, n: int = 1) -> None:
        self.entity_ops[(table, op)] += n

    def counts_by_loai(self) -> Counter:
        return Counter(d.loai for d in self.discs)
