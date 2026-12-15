"""Cổng sao lưu của đường ghi local (duoc-CR-822, rà mã N6): không có bản sao lưu mới thì KHÔNG ghi.

Hoặc người chạy đưa `--da-sao-luu <tệp>` (tệp trong container, mới tạo trong `MAX_AGE_HOURS` giờ, kết thúc bằng dòng `Dump completed` của mysqldump),
hoặc bộ nạp tự gọi `mysqldump` (khách `mysql-community-client` có sẵn trong container api) ghi ra thư mục báo cáo NGOÀI repo, quyền 0600.
Mật khẩu chỉ truyền qua biến môi trường `MYSQL_PWD` của tiến trình con, không vào dòng lệnh, không in ra.
"""
import os
import subprocess
import time
from datetime import datetime

from .source_rows import SourceError

MAX_AGE_HOURS = 24
DUMP_MARK = b"Dump completed"


def _looks_complete(path: str) -> bool:
    size = os.path.getsize(path)
    if size <= 0:
        return False
    with open(path, "rb") as fh:
        fh.seek(max(0, size - 400))
        return DUMP_MARK in fh.read()


def check_provided(path: str, now: float | None = None, max_age_hours: int = MAX_AGE_HOURS) -> str:
    """Tệp sao lưu người chạy đưa: tồn tại, không rỗng, mới, kết thúc đúng dấu mysqldump. Trả đường đã `realpath`."""
    if not os.path.isfile(path):
        raise SourceError("TỪ CHỐI: không thấy tệp sao lưu --da-sao-luu")
    age = ((now if now is not None else time.time()) - os.path.getmtime(path)) / 3600
    if age > max_age_hours or age < -1:
        raise SourceError(f"TỪ CHỐI: tệp sao lưu cũ hơn {max_age_hours} giờ, tạo bản mới")
    if not _looks_complete(path):
        raise SourceError("TỪ CHỐI: tệp sao lưu rỗng hoặc chưa kết thúc bằng dòng Dump completed của mysqldump")
    return os.path.realpath(path)


def make_backup(out_dir: str, database: str, run=subprocess.run) -> str:
    """Tự chạy mysqldump toàn bộ `database` vào `out_dir`. Lỗi: xóa tệp dở và SourceError (không lộ mật khẩu)."""
    from app.core.config import settings

    path = os.path.join(out_dir, f"sao-luu-{database}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.sql")
    cmd = ["mysqldump", "-h", str(settings.DB_HOST), "-P", str(settings.DB_PORT), "-u", str(settings.DB_USER), "--single-transaction",
           "--no-tablespaces", "--routines", "--triggers", "--default-character-set=utf8mb4", database]
    old = os.umask(0o077)
    try:
        with open(path, "wb") as fh:
            try:
                result = run(cmd, stdout=fh, stderr=subprocess.PIPE, env={**os.environ, "MYSQL_PWD": str(settings.DB_PASSWORD)}, check=False)
            except OSError as exc:
                raise SourceError(f"TỪ CHỐI: không chạy được mysqldump ({type(exc).__name__}); tự sao lưu rồi đưa --da-sao-luu") from exc
    finally:
        os.umask(old)
    if result.returncode != 0 or not _looks_complete(path):
        os.remove(path)
        raise SourceError(f"TỪ CHỐI: mysqldump lỗi (mã {result.returncode}), chưa có bản sao lưu; tự sao lưu rồi đưa --da-sao-luu")
    return path


def ensure_backup(out_dir: str, database: str, provided: str | None = None, run=None) -> str:
    """Đường tệp sao lưu hợp lệ (đưa vào hoặc tự tạo)."""
    return check_provided(provided) if provided else make_backup(out_dir, database, run or subprocess.run)
