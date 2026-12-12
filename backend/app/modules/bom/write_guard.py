"""Khóa tên và nhật ký sau commit của mọi đường GHI định mức (duoc-CR-814, plan quyết 4, 5, 19, 24).

Thứ tự bắt buộc: lấy khóa tên `<database>:bom_write` -> đọc khóa dòng cha -> kiểm, ghi, `flush_or_conflict` -> kiểm vòng lặp
-> `commit_or_conflict` -> NHẢ khóa -> `safe_record` nhật ký. Lỗi giữa chừng: `db.rollback()` rõ ràng ở nhánh `except` TRƯỚC khi
nhả khóa (quyết 24), để người đến sau không đọc dòng chưa rollback.

Khóa tên có phạm vi cả máy chủ MySQL nên tên kèm tên database (database tạm của bài kiểm cùng máy không chặn `procurement`). Nó
lấy trên KẾT NỐI RIÊNG (`core/named_lock.py`), vì kết nối của phiên `db` trả về pool sau commit. Hết chờ -> 409. SQLite của bộ
kiểm không có khóa tên: bỏ qua, chỉ ca MySQL chứng minh được.

⚠️ `get_scoped` với entity PUBLIC trả `db.get` (có thể lấy bản đã nằm trong identity map): đường ghi PHẢI `lock_row` (có
`populate_existing`), đừng bỏ.
"""
import logging
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.config import settings
from app.core.named_lock import LockBusy, named_lock

log = logging.getLogger("app.bom")
ENTITY = "bom"
BUSY_MESSAGE = "Đang có người khác lưu định mức, thử lại sau ít giây"


def lock_name() -> str:
    from app.core.database import engine
    return f"{engine.url.database}:bom_write"[:64]


@contextmanager
def bom_write_guard(db: Session):
    """Giữ khóa tên trong suốt phần ghi; lỗi thì `rollback` rồi mới nhả khóa."""
    try:
        with named_lock(lock_name(), settings.BOM_LOCK_WAIT_SECONDS):
            try:
                yield
            except BaseException:
                db.rollback()
                raise
    except LockBusy:
        raise HTTPException(409, BUSY_MESSAGE) from None


def safe_record(db: Session, user_id: int, bom_id: int, action: str, summary: str) -> None:
    """Một dòng `bom_change` / `bom_status` SAU commit (`record` tự commit). Lỗi nhật ký không thành 500: giao dịch đã xong."""
    try:
        record(db, user_id, ENTITY, bom_id, action, summary)
    except Exception:  # noqa: BLE001 — nhật ký hỏng không được làm hỏng việc đã ghi
        log.exception("Không ghi được nhật ký %s của bản định mức %s", action, bom_id)
