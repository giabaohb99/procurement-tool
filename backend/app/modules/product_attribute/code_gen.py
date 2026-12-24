"""Sinh mã tự động cho thuộc tính và lựa chọn (duoc-CR-811, tệp 01 mục 4.6): MỘT hàm dùng chung.

Bỏ dấu, chữ thường, mọi đoạn ký tự ngoài `[a-z0-9]` thành một dấu `_`, bỏ `_` hai đầu; rỗng (tên toàn ký hiệu như *Ø*, *%*) thì dùng
mã mặc định (`attr` / `opt`). Cắt về `max_len` chừa chỗ cho hậu tố; trùng thì thêm `_2`, `_3`... So trùng bằng `fold` để khớp
cách so chữ không phân biệt hoa thường của MySQL (`Mau` và `mau` là một).
"""
import re

from app.core.text_fold import fold

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def slugify(text: str, default: str, max_len: int = 50, sep: str = "_", upper: bool = False) -> str:
    """Dạng mã của `text` chưa xét trùng, dài tối đa `max_len`. Mặc định chữ thường nối `_`; `sep="-", upper=True`
    cho mã tên pháp lý (duoc-CR-812: *Tên thử L9001* thành `TEN-THU-L9001`)."""
    slug = _NON_ALNUM.sub(sep, fold(text or "")).strip(sep)[:max_len].strip(sep)
    slug = slug.upper() if upper else slug
    return slug or default


def make_unique_code(text: str, taken: set[str], default: str, max_len: int = 50, sep: str = "_", upper: bool = False) -> str:
    """Mã duy nhất so với tập `taken` (đã `fold`). Hàm KHÔNG thêm mã mới vào `taken`: nơi gọi tự thêm khi dùng."""
    taken = {fold(c) for c in taken}
    base = slugify(text, default, max_len, sep, upper)
    if fold(base) not in taken:
        return base
    n = 2
    while True:
        suffix = f"{sep}{n}"
        cand = base[: max_len - len(suffix)].rstrip(sep) + suffix
        if fold(cand) not in taken:
            return cand
        n += 1
