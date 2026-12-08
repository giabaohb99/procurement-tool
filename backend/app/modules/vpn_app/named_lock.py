"""Khóa CÓ TÊN của MySQL (`GET_LOCK`) cho nhánh app nhân viên — đứng vững qua nhiều tiến trình (2 tiến trình uvicorn +
celery -c 2 trên prod cùng sửa một nhóm NetBird). Gắn với một KẾT NỐI RIÊNG lấy thẳng từ engine (khóa gắn kết nối, mà
kết nối của phiên `db` có thể trả về pool giữa chừng). SQLite của bộ test không có khóa có tên → bỏ qua.
"""
from contextlib import contextmanager

from sqlalchemy import text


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
            conn.execute(text("SELECT RELEASE_LOCK(:n)"), {"n": key})
