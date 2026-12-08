"""Việc nền của nhánh app nhân viên trên ERP (duoc-CR-805): mỗi 15 giây đóng phiên mất tín hiệu / hết quyền, gỡ quyền
NetBird và đối soát nhóm nguồn với CSDL (`session_sweeper`).

Không có vòng này thì tắt app / rớt mạng KHÔNG đồng nghĩa mất quyền: peer nằm lại trong nhóm nguồn của máy chủ tới lần
nối sau. Cùng nhịp với webvpn (`core/session_reaper.py`: quét 15 giây, đóng phiên im quá 30 giây).
Chỉ đụng phiên do ERP mở (`remote_id IS NULL`), nên chạy cả khi cầu dao `vpn_app_mode` đang Tắt cũng vô hại.
"""
import logging

from app.core.celery_app import celery_app

logger = logging.getLogger("app.vpn_app")


@celery_app.task(name="vpn_app.reap_stale_sessions")
def reap_stale_sessions_task() -> None:
    from app.core.database import SessionLocal

    from . import app_session_service, session_sweeper
    from .named_lock import LockBusy, named_lock
    db = SessionLocal()
    try:
        #  Một lượt một lúc (celery -c 2 + NetBird chậm có thể làm hai lượt chồng nhau): lượt sau thấy khóa thì bỏ qua.
        with named_lock("vpn-app-sweeper", 0):
            ended = session_sweeper.end_expired_sessions(db)
            lost = app_session_service.reap_stale(db)
            fixed = session_sweeper.reconcile_groups(db)
        if ended or lost or fixed:
            logger.info("vpn_app: đóng %s phiên nối, %s phiên app mất tín hiệu, sửa %s nhóm NetBird", ended, lost, fixed)
    except LockBusy:
        pass
    except Exception:  # noqa: BLE001 — vòng sau thử lại
        db.rollback()
        logger.exception("vpn_app: lượt dọn phiên mất tín hiệu hỏng")
    finally:
        db.close()
