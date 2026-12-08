"""Phiên mở app (đang bật app nhân viên hay không) — y `services/app_session_service.py` của webvpn.

App mở thì `POST /app-sessions`, mỗi nhịp `/heartbeat`, đóng thì `/end` (lý do `explicit` = bấm đăng xuất, `app_exit` =
tắt app). App thôi gửi nhịp quá 30 giây thì việc nền đánh dấu `lost`. Màn Giám sát truy cập đọc chính bảng này.
"""
from datetime import timedelta

from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.modules.vpn.model import VpnAppSession, VpnRemoteUser

from .errors import VpnAppError
from .session_service import REAP_AFTER_SECONDS
from .time_utils import utcnow

STATUS_TEXT = {int(vc.VpnAppSessionStatus.ACTIVE): "active", int(vc.VpnAppSessionStatus.ENDED): "ended",
               int(vc.VpnAppSessionStatus.LOST): "lost"}
REASON_CODE = {"explicit": vc.VpnLogoutReason.EXPLICIT, "app_exit": vc.VpnLogoutReason.APP_EXIT}


def start(db: Session, user: VpnRemoteUser, *, device_name: str | None, client_ip: str) -> VpnAppSession:
    now = utcnow()
    row = VpnAppSession(remote_user_id=user.id, employee_id=user.employee_id or 0, company_id=user.company_id or 0,
                        device_name=(device_name or "")[:255], client_ip=(client_ip or "")[:45],
                        status=int(vc.VpnAppSessionStatus.ACTIVE), logged_in_at=now, last_heartbeat_at=now)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _owned(db: Session, user: VpnRemoteUser, session_id: int) -> VpnAppSession:
    row = db.get(VpnAppSession, session_id)
    if row is None or row.remote_id is not None:   # phiên gương của webvpn không do ERP quản
        raise VpnAppError(404, "not_found", "App session not found")
    if row.remote_user_id != user.id:
        raise VpnAppError(403, "forbidden", "Not your app session")
    return row


def heartbeat(db: Session, user: VpnRemoteUser, session_id: int) -> VpnAppSession:
    """Phiên đã đóng thì trả nguyên trạng thái (app đọc `status` để biết), không báo lỗi."""
    row = _owned(db, user, session_id)
    if row.status == int(vc.VpnAppSessionStatus.ACTIVE):
        row.last_heartbeat_at = utcnow()
        db.commit()
    return row


def _mark_ended(row: VpnAppSession, status: vc.VpnAppSessionStatus, reason: vc.VpnLogoutReason) -> None:
    row.status = int(status)
    row.logout_reason = int(reason)
    row.logged_out_at = utcnow()


def end(db: Session, user: VpnRemoteUser, session_id: int, *, reason: str) -> VpnAppSession:
    row = _owned(db, user, session_id)
    if row.status == int(vc.VpnAppSessionStatus.ACTIVE):
        _mark_ended(row, vc.VpnAppSessionStatus.ENDED, REASON_CODE[reason])
        db.commit()
    return row


def reap_stale(db: Session) -> int:
    cutoff = utcnow() - timedelta(seconds=REAP_AFTER_SECONDS)
    stale = (db.query(VpnAppSession)
             .filter(VpnAppSession.status == int(vc.VpnAppSessionStatus.ACTIVE), VpnAppSession.remote_id.is_(None),
                     VpnAppSession.last_heartbeat_at < cutoff).all())
    for row in stale:
        _mark_ended(row, vc.VpnAppSessionStatus.LOST, vc.VpnLogoutReason.LOST_CONNECTION)
    if stale:
        db.commit()
    return len(stale)


def to_out(row: VpnAppSession) -> dict:
    return {"id": row.id, "status": STATUS_TEXT.get(row.status, "ended")}
