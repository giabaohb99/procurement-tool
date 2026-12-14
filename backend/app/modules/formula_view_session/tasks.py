"""Việc đêm của phép đo thời lượng xem công thức (duoc-CR-818): đóng phiên treo, rồi xóa phiên quá `RETENTION_DAYS` ngày.

04:25 giờ VN (không trùng 04:20, 04:30, 04:45). Xóa theo lô (khóa ngắn) bằng `purge_in_batches` của hồ sơ cách làm việc; bảng phiên KHÔNG
gói lên R2, xóa là mất hẳn. `dry_run=True` chỉ đếm."""
import logging
from datetime import timedelta

from sqlalchemy import func, select, update

from app.core import all_models  # noqa: F401 — nạp đủ model cho worker (cấu hình mapper cần mọi lớp)
from app.core.bom_codes import FormulaViewEndReason
from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.modules.usage_profile.tasks_cleanup import BATCH_SIZE, MAX_BATCHES, purge_in_batches

from . import clock
from .model import FormulaViewSession as S
from .rules import RETENTION_DAYS, STALE_SECONDS

log = logging.getLogger("app.formula_view_session.tasks")


def _close_stale(db, cutoff, batch_size: int = BATCH_SIZE) -> int:
    """Phiên còn `OPEN` mà nhịp cuối cũ hơn `cutoff` thành `TIMEOUT`, `ended_at = last_beat_at`. Theo lô id."""
    closed = 0
    for _ in range(MAX_BATCHES):
        ids = list(db.scalars(select(S.id).where(S.end_reason == int(FormulaViewEndReason.OPEN), S.last_beat_at < cutoff)
                              .order_by(S.id).limit(batch_size)))
        if not ids:
            break
        db.execute(update(S).where(S.id.in_(ids), S.end_reason == int(FormulaViewEndReason.OPEN))
                   .values(end_reason=int(FormulaViewEndReason.TIMEOUT), ended_at=S.last_beat_at)
                   .execution_options(synchronize_session=False))
        db.commit()
        closed += len(ids)
    return closed


def close_and_purge(db, dry_run: bool = False, batch_size: int = BATCH_SIZE) -> dict:
    now = clock.db_now(db)
    stale_cut = now - timedelta(seconds=STALE_SECONDS)
    purge_cut = now - timedelta(days=RETENTION_DAYS)
    if dry_run:
        stale = db.scalar(select(func.count()).select_from(S).where(
            S.end_reason == int(FormulaViewEndReason.OPEN), S.last_beat_at < stale_cut)) or 0
        old = db.scalar(select(func.count()).select_from(S).where(S.started_at < purge_cut)) or 0
        return {"status": "dry_run", "stale": stale, "expired": old}
    closed = _close_stale(db, stale_cut, batch_size)
    deleted = purge_in_batches(db, S, S.started_at < purge_cut, S.id, batch_size=batch_size)
    return {"status": "success", "closed": closed, "deleted": deleted}


@celery_app.task(name="formula_view.close_and_purge")
def close_and_purge_task(dry_run: bool = False) -> dict:
    db = SessionLocal()
    try:
        result = close_and_purge(db, dry_run=dry_run)
        log.info("Đo thời lượng xem công thức, việc đêm: %s", result)
        return result
    finally:
        db.close()
