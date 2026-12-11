"""Khóa so tên đơn vị / phân loại — MỘT hàm dùng chung (duoc-CR-809).

Thuần stdlib + `core/text_fold`. Dùng cho gộp trùng đơn vị, điền lùi `tab_product`, bộ đồng bộ, luật đơn vị
và kiểm trùng dòng Excel. MySQL collation `utf8mb4_unicode_ci` là PAD SPACE nên *Kg * bằng *Kg*; cắt hai đầu ở đây
để hai cách so không lệch nhau. Migration `sanpham809` giữ một bản chụp của hàm này (tệp migration không import `app`);
bài kiểm so hai bản.
"""
from app.core.text_fold import fold


def normalize_name_key(text: str | None) -> str:
    """Bỏ dấu, chữ thường, cắt hai đầu, gộp khoảng trắng liền nhau thành một dấu cách."""
    return " ".join(fold(text or "").split())
