"""Việc đêm của báo cáo sản phẩm (duoc-CR-916): 05:10 giờ VN ghi số của ngày. Lỡ một đêm thì đường thiếu một điểm, không dựng lại được."""
import logging

from app.core import all_models  # noqa: F401 — nạp đủ model cho worker (cấu hình mapper cần mọi lớp)
from app.core.celery_app import celery_app
from app.core.database import SessionLocal

from .daily_service import record_day

log = logging.getLogger("app.product_report.tasks")


@celery_app.task(name="product_report.record_day")
def record_day_task() -> dict:
    db = SessionLocal()
    try:
        result = record_day(db)
        log.info("Báo cáo sản phẩm, ghi số trong ngày: %s", result)
        return result
    finally:
        db.close()
