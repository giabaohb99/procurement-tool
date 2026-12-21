"""Luật riêng của danh mục Phân loại (duoc-CR-809): không đổi tên phân loại NL.

Quyền xem giá nguyên liệu (`packaging_cost/material_scope.py`) và luật "phân loại NL thì loại mã 2" nhận diện nguyên liệu
bằng CHÍNH chữ `NL`. Bộ đồng bộ lại lan tên phân loại xuống mã, nên đổi tên `NL` sẽ lặng lẽ đổi phạm vi giá nguyên liệu.
Chốt 11/12/2026: chặn hẳn (cả đổi tên khác thành `NL`). Thuần stdlib để dùng chung cho bộ đồng bộ, CSV chung, Excel.
"""
from .name_key import normalize_name_key

NL_GROUP_KEY = "nl"   # khóa so (bỏ dấu, chữ thường) của phân loại nguyên liệu


def is_nl_group_name(name: str | None) -> bool:
    return normalize_name_key(name) == NL_GROUP_KEY


def is_material_group_name(name: str | None) -> bool:
    """bao-CR-810: phân loại thuộc họ nguyên liệu — đúng chữ `NL` hoặc bắt đầu bằng `NL` rồi dấu cách (*NL NK*, *NL Icare*,
    *NL Nhập khẩu*). Chỉ dùng để gán loại mã Nguyên liệu cho mã TẠO MỚI; quyền xem giá nguyên liệu và luật cấm đổi tên vẫn
    nhận diện bằng đúng chữ `NL` (`is_nl_group_name`). `NLT...` liền chữ không tính."""
    key = normalize_name_key(name)
    return key == NL_GROUP_KEY or key.startswith(NL_GROUP_KEY + " ")


def check_item_group_rename(old_name: str | None, new_name: str | None) -> str | None:
    """Câu lỗi tiếng Việt nếu việc đổi tên đụng phân loại NL; None nếu được. Đổi chỉ khác hoa thường (NL thành nl) vẫn là đổi tên."""
    if (old_name or "") == (new_name or ""):
        return None
    if is_nl_group_name(old_name) or is_nl_group_name(new_name):
        return ("Không đổi tên phân loại NL (và không đặt tên khác thành NL): quyền xem giá nguyên liệu "
                "và loại mã đang nhận diện bằng đúng tên này")
    return None


def validate_item_group_row(db, existing, data: dict) -> str | None:
    """CSV chung (`validate_import_row`) và Excel danh mục (`validate_row`): dòng đổi tên phân loại NL thì bỏ riêng dòng đó
    (bộ đồng bộ `before_flush` cũng chặn, nhưng ở flush thì cả tệp CSV hỏng)."""
    new_name = (data.get("name") or "").strip()
    if existing is not None and new_name:
        return check_item_group_rename(existing.name, new_name)
    return None
