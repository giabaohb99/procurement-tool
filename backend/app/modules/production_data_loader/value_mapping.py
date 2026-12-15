"""Tệp ánh xạ giá trị (JSON ngoài repo) cộng mặc định trong mã (duoc-CR-822, phase 01 mục 3.3).

Mặc định trong mã chỉ chứa NHÃN PHÂN LOẠI chung (tình trạng, hình thức sở hữu, loại pháp lý...), không có tên hàng hóa hay công ty.
Khối nào tệp không có thì dùng mặc định và vào danh sách `defaulted` (loại lệch L16). Khóa của mọi khối là chữ đã bỏ dấu, chữ thường.
"""
import json
import os

from .header_dictionary import MAPPING_BLOCKS
from .sheet_reader import norm
from .source_rows import SourceError

# (đoạn chữ cần có trong ô trạng thái, tình trạng sử dụng, trạng thái thiết kế); xét theo thứ tự, khớp đầu tiên thắng
DEFAULT_STATUS_RULES = (("tam ngung", 2, 0), ("ngung", 3, 0), ("da in", 1, 4), ("chua in", 1, 1))

DEFAULTS: dict = {
    "sheet_hints": {}, "headers": {}, "brand": {}, "processor_alias": {}, "internal_processors": [], "role_by_group": {},
    "role_by_prefix": {"hh": 4}, "unit_alias": {"gr": "g", "gam": "g", "lit": "l", "tui/goi": "tui"},
    "status_text": {t: [b, d] for t, b, d in DEFAULT_STATUS_RULES},
    "legal_category": {"thuoc bvtv": 1, "phan bon": 2, "che pham": 3, "che pham sinh hoc": 4, "che pham diet con trung": 5},
    "ownership": {"so huu": 1, "thue ten doc quyen": 2, "thue dai tra": 3, "doc quyen phan phoi": 4, "mua hang thanh pham": 5,
                  "nhan uq tu khach": 6, "nhan uq tu khach, co gia han phap ly": 7},
    "relation": {"so huu": 1, "phan phoi": 2, "thue ten": 3, "nhan uq": 4},
    "biz_text": {"dang kd": 1, "chua kd": 2, "ngung kd": 3, "ngung su dung": 4, "cap nhat khi co nhu cau": 5},
    "supply_mode": {"tu cau thanh": 1, "mua thanh pham": 2},
}
_LIST_BLOCKS = {"internal_processors"}


class ValueMapping:
    """Các khối ánh xạ đã gộp mặc định; `defaulted` là các khối thiếu trong tệp (L16)."""

    def __init__(self, blocks: dict, defaulted: list[str]):
        self.blocks = blocks
        self.defaulted = defaulted

    def get(self, name: str) -> dict:
        return self.blocks[name]

    def lookup(self, name: str, text: str):
        """Tra khóa đã chuẩn hóa trong khối; không thấy -> None."""
        return self.blocks[name].get(norm(text))

    def status_for(self, text: str) -> tuple[int, int] | None:
        """(tình trạng sử dụng, trạng thái thiết kế) theo đoạn chữ; không khớp -> None."""
        key = norm(text)
        for token, pair in self.blocks["status_text"].items():
            if token in key:
                return int(pair[0]), int(pair[1])
        return None


def _normalize_keys(name: str, value):
    if name in _LIST_BLOCKS:
        return [norm(v) for v in value]
    if name in ("sheet_hints",):
        return dict(value)
    if name == "headers":
        return {k: tuple(norm(a) for a in v) for k, v in value.items()}
    return {norm(k): v for k, v in value.items()}


def load_mapping(path: str | None) -> ValueMapping:
    """Đọc tệp ánh xạ; sai kiểu khối là SourceError (dừng), thiếu khối là dùng mặc định."""
    data: dict = {}
    if path:
        if not os.path.isfile(path):
            raise SourceError("không thấy tệp ánh xạ")
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            raise SourceError(f"tệp ánh xạ không đọc được ({type(exc).__name__})") from exc
        if not isinstance(data, dict):
            raise SourceError("tệp ánh xạ phải là một đối tượng JSON")
    blocks: dict = {}
    defaulted: list[str] = []
    for name in MAPPING_BLOCKS:
        want = list if name in _LIST_BLOCKS else dict
        if name in data:
            if not isinstance(data[name], want):
                raise SourceError(f"khối ánh xạ {name} sai kiểu (cần {want.__name__})")
            blocks[name] = _normalize_keys(name, data[name])
        else:
            blocks[name] = _normalize_keys(name, DEFAULTS[name])
            defaulted.append(name)
    return ValueMapping(blocks, defaulted)
