"""Chuẩn hóa mã bên nhà cung cấp (duoc-CR-815, plan quyết 9). MỘT chỗ duy nhất cho mọi phép so mã bên họ trong Python.

Hai hàm:
  * `clean_item_code`      thứ được LƯU: bỏ khoảng trắng hai đầu (cả khoảng trắng không ngắt) và ký tự định dạng vô hình (nhóm
                           Unicode `Cf`, như U+200B). Giữ nguyên hoa thường, dấu.
  * `normalize_item_code`  thứ để SO: thêm bỏ dấu kết hợp, casefold. KHÔNG gộp `Đ` với `D` và `ı` với `i`.
Chỉnh để KHỚP collation đã ghim `utf8mb4_unicode_ci` (bảng đo của rà N2 trên MySQL 8.0): khác hoa thường, dấu, chữ toàn khổ, `ß`/`SS`,
khoảng trắng cuối thì bằng nhau; `D`/`Đ`, `i`/`ı` thì khác. Dùng cho SQLite (phân biệt mọi thứ) và để câu báo lỗi rõ trước khi khóa
duy nhất của MySQL bắt.
"""
import unicodedata


def clean_item_code(code: object) -> str:
    """Mã đem lưu: bỏ ký tự `Cf` rồi bỏ khoảng trắng hai đầu. `None` -> rỗng."""
    text = "" if code is None else str(code)
    return "".join(ch for ch in text if unicodedata.category(ch) != "Cf").strip()


def normalize_item_code(code: object) -> str:
    """Khóa so mã bên họ (rỗng nếu chỉ có khoảng trắng / ký tự vô hình)."""
    text = clean_item_code(code).casefold()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.casefold().strip()
