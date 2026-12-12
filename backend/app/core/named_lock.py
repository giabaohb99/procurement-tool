"""Khóa CÓ TÊN của MySQL (`GET_LOCK`) dùng chung (dời từ `vpn_app/named_lock.py`, duoc-CR-814 quyết 5).

Đứng vững qua nhiều tiến trình (2 tiến trình uvicorn + celery -c 2 trên prod cùng sửa một thứ). Gắn với một KẾT NỐI RIÊNG lấy
thẳng từ engine (khóa gắn kết nối, mà kết nối của phiên `db` có thể trả về pool giữa chừng sau commit). SQLite của bộ test không
có khóa có tên nên bỏ qua. `GET_LOCK` có phạm vi cả máy chủ MySQL: tên khóa phải kèm tên database nếu nhiều database chung máy.
"""
import logging
from contextlib import contextmanager

from sqlalchemy import text

log = logging.getLogger("app.named_lock")


class LockBusy(Exception):
    """Không lấy được khóa trong thời gian chờ."""


@contextmanager
def named_lock(name: str, wait_seconds: int):
    from app.core.database import engine
    if engine.dialect.name != "mysql":
        yield
        return
    key = name[:64]   # MySQL giới hạn tên khóa 64 ký tự
    with engine.connect() as conn:
        if conn.execute(text("SELECT GET_LOCK(:n, :w)"), {"n": key, "w": wait_seconds}).scalar() != 1:
            raise LockBusy(key)
        try:
            yield
        finally:
            try:
                conn.execute(text("SELECT RELEASE_LOCK(:n)"), {"n": key})
            except Exception:  # noqa: BLE001 — nhả khóa hỏng (mất kết nối) không được che lỗi gốc; bỏ kết nối để MySQL tự nhả khóa
                log.warning("Không nhả được khóa %s, bỏ kết nối", key)
                conn.invalidate()
