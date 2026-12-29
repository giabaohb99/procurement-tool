"""Việc đêm của định mức (duoc-CR-918): đổi bản mặc định đã hết hạn sang bản kế tiếp. Chạy lại bao nhiêu lần cũng được."""
import logging

from app.core import all_models  # noqa: F401 — nạp đủ model cho worker (cấu hình mapper cần mọi lớp)
from app.core.celery_app import celery_app
from app.core.database import SessionLocal

from .validity import roll_over_expired

log = logging.getLogger("app.bom.tasks")


@celery_app.task(name="bom.roll_over_expired")
def roll_over_expired_task() -> dict:
    db = SessionLocal()
    try:
        result = roll_over_expired(db)
        log.info("Định mức hết hạn, tự đổi bản mặc định: %s", result)
        return result
    finally:
        db.close()
