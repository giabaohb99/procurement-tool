"""Khung giao dịch và nhật ký sau commit của mọi đường GHI cặp mã nhà cung cấp (duoc-CR-815, plan quyết 17, 19).

Không có khóa tên (khác định mức: không có đồ thị nhiều mã): chỉ đọc khóa dòng (`core.row_locking`). Lỗi giữa chừng thì `rollback`
rõ ràng, để phiên không giữ trạng thái đã sửa dở. Nhật ký ghi ở CẤP MÃ (entity `product`) SAU commit, bọc `try/except`: nhật ký
hỏng không được làm hỏng việc đã ghi (khuôn `bom.write_guard.safe_record`).
"""
import logging
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.audit import record

log = logging.getLogger("app.product_supplier_code")
ENTITY = "product"


@contextmanager
def write_tx(db: Session):
    """Mọi lỗi (kể cả `HTTPException` sau khi đã sửa đối tượng) thì rollback rồi ném lại; khóa chết / hết giờ chờ khóa thành 409."""
    try:
        yield
    except OperationalError as exc:                  # khóa chết 1213 / hết giờ chờ khóa 1205 ném ngay ở câu đọc khóa: 409, không 500
        db.rollback()
        code = exc.orig.args[0] if getattr(exc, "orig", None) is not None and getattr(exc.orig, "args", None) else None
        if code in (1213, 1205):
            raise HTTPException(409, "Hệ thống đang bận ghi dữ liệu khác, thử lại sau ít giây") from None
        raise
    except BaseException:
        db.rollback()
        raise


def safe_record(db: Session, user_id: int, product_id: int, summary: str) -> None:
    """Một dòng `product_supplier_code` SAU commit (`record` tự commit)."""
    try:
        record(db, user_id, ENTITY, product_id, "product_supplier_code", summary)       # mã hằng: bài canh nhật ký đọc được
    except Exception:  # noqa: BLE001 — nhật ký hỏng không được làm hỏng việc đã ghi
        log.exception("Không ghi được nhật ký cặp mã nhà cung cấp của mã %s", product_id)
