"""Dọn dấu *bản nháp đã xác nhận* (`tab_assistant_once`) quá 90 ngày — chạy theo lịch celery-beat (bao-CR-810)."""
import app.core.all_models  # noqa: F401 — đăng ký toàn bộ mapper
from app.core.celery_app import celery_app
from app.core.database import SessionLocal


@celery_app.task(name="assistant.once_cleanup")
def once_cleanup_task() -> dict:
    from .once import cleanup

    db = SessionLocal()
    try:
        return {"deleted": cleanup(db)}
    finally:
        db.close()
