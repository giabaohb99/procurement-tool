"""Công tắc nguồn định mức của cụm Giá nguyên vật liệu (duoc-CR-825, phase 02 mục 2).

`packaging_bom_source_shared` (toàn cục, MẶC ĐỊNH TẮT): tắt thì sáu hàm đọc lấy `tab_packaging_bom`, bật thì lấy bản định mức hiệu lực ở
`tab_bom` (xem `shared_bom_reader.py`). Đọc MỘT lần mỗi lượt gọi HTTP: prod chạy nhiều tiến trình với bộ đệm cấu hình 30 giây, một phản hồi
gọi ba hàm (Lịch sử chế độ sản phẩm) có thể cắt ngang ranh giới đệm và trộn hai nguồn. Lần đọc đầu lưu vào ô `packaging_bom_shared` của
`RequestContext`; ngoài lượt gọi HTTP (script, việc nền) thì đọc thẳng mỗi lần.

`force_bom_source(True/False)` ép nguồn trong một khối (công cụ đối chiếu so hai nguồn cùng phiên; không đụng ô nhớ của lượt gọi).
"""
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from app.core import app_settings
from app.core.request_context import get_context

SETTING_KEY = "packaging_bom_source_shared"
_forced: ContextVar[bool | None] = ContextVar("packaging_bom_source_forced", default=None)


def _read_setting() -> bool:
    """Đọc thô cấu hình (DB đè `.env`, thiếu thì `False`). Tách riêng để bài kiểm thay được."""
    return bool(app_settings.get(SETTING_KEY))


def is_shared_bom_source(db=None) -> bool:
    """`True` khi cụm Giá nguyên vật liệu đang đọc định mức bảng chung. `db` giữ cho chữ ký thống nhất, không dùng."""
    forced = _forced.get()
    if forced is not None:
        return forced
    ctx = get_context()
    if ctx is None:
        return _read_setting()
    if ctx.packaging_bom_shared is None:
        ctx.packaging_bom_shared = _read_setting()
    return ctx.packaging_bom_shared


@contextmanager
def force_bom_source(shared: bool) -> Iterator[None]:
    """Trong khối này mọi hàm đọc dùng đúng nguồn `shared`, bất kể cấu hình."""
    token = _forced.set(bool(shared))
    try:
        yield
    finally:
        _forced.reset(token)
