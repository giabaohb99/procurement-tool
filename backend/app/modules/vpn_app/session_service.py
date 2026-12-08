"""Phiên nối máy chủ của app nhân viên trên ERP — y `services/session_service.py` của webvpn.

Quyền mạng = peer của máy nhân viên nằm trong NHÓM NGUỒN (`access-srv-…`) của máy chủ: nối thì thêm vào, ngắt / mất tín
hiệu thì gỡ ra. Gỡ hụt nghĩa là đường hầm WireGuard VẪN SỐNG, nên `end_session` thử lại và nói thật kết quả.
Chỉ đụng phiên do ERP mở (`remote_id IS NULL`); phiên gương từ webvpn là việc của webvpn.
"""
import logging
import time
from datetime import timedelta

from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.modules.vpn.model import VpnAccess, VpnRemoteUser, VpnServer, VpnSession

from . import device_service
from . import netbird_client as nb
from .errors import VpnAppError
from .time_utils import utc_iso, utcnow

logger = logging.getLogger("app.vpn_app")

#  Cùng số với webvpn: quá 15 giây không nhịp là coi như rời mạng; quá 30 giây thì việc nền đóng phiên + gỡ quyền.
ONLINE_THRESHOLD_SECONDS = 15
REAP_AFTER_SECONDS = 30   # dùng ở `session_sweeper`
REVOKE_ATTEMPTS = 3
REVOKE_BACKOFF_SECONDS = 0.5

STATUS_TEXT = {int(vc.VpnSessionStatus.ACTIVE): "active", int(vc.VpnSessionStatus.ENDED): "ended",
               int(vc.VpnSessionStatus.KILLED): "killed"}


def _active(db: Session, user: VpnRemoteUser, server_id: int) -> VpnSession | None:
    return (db.query(VpnSession)
            .filter(VpnSession.remote_user_id == user.id, VpnSession.server_id == server_id,
                    VpnSession.status == int(vc.VpnSessionStatus.ACTIVE), VpnSession.remote_id.is_(None))
            .order_by(VpnSession.id.desc()).first())


def _is_online(session: VpnSession) -> bool:
    if session.status != int(vc.VpnSessionStatus.ACTIVE) or session.last_heartbeat_at is None:
        return False
    return session.last_heartbeat_at >= utcnow() - timedelta(seconds=ONLINE_THRESHOLD_SECONDS)


def _is_allowed(db: Session, user: VpnRemoteUser, server_id: int) -> bool:
    return _has_access(db, user.id, server_id)


def _has_access(db: Session, remote_user_id: int, server_id: int) -> bool:
    return db.query(VpnAccess.id).filter(
        VpnAccess.remote_user_id == remote_user_id, VpnAccess.server_id == server_id, VpnAccess.is_allowed.is_(True),
        VpnAccess.is_deleted.is_(False)).first() is not None


def still_permitted(db: Session, session: VpnSession) -> bool:
    """Phiên còn được giữ không: người còn hoạt động, còn quyền vào máy, máy chủ còn chạy. Kiểm ở mỗi nhịp và ở việc nền
    — webvpn thu quyền chỉ cắt phiên CỦA NÓ, phiên do ERP mở phải tự cắt."""
    user = db.get(VpnRemoteUser, session.remote_user_id)
    server = db.get(VpnServer, session.server_id)
    return (user is not None and not user.is_deleted and user.remote_status == int(vc.VpnUserStatus.ACTIVE)
            and server is not None and not server.is_deleted and server.status == int(vc.VpnActiveStatus.ACTIVE)
            and _has_access(db, session.remote_user_id, session.server_id))


def connect(db: Session, user: VpnRemoteUser, server_id: int, client_ip: str) -> tuple[VpnSession, str | None, int]:
    """Cho peer của máy nhân viên vào nhóm nguồn của máy chủ rồi mở phiên. Trả (phiên, IP NetBird máy chủ, cổng)."""
    if not _is_allowed(db, user, server_id):
        raise VpnAppError(403, "forbidden", "Not allowed to connect to this server")
    existing = _active(db, user, server_id)
    if existing is not None:
        if _is_online(existing):
            raise VpnAppError(409, "conflict", "Already connected to this server")
        end_session(db, existing, vc.VpnSessionStatus.ENDED)   # phiên cũ mất tín hiệu: đóng rồi nối mới
    server = db.get(VpnServer, server_id)
    if server is None or server.is_deleted:
        raise VpnAppError(404, "not_found", "Server not found")
    if server.status != int(vc.VpnActiveStatus.ACTIVE):
        raise VpnAppError(403, "forbidden", "Máy chủ đang ngừng hoạt động")
    if not server.netbird_src_group_id or nb.get_group_or_none(server.netbird_src_group_id) is None:
        raise VpnAppError(400, "bad_request", "Server is not provisioned in NetBird")
    device = device_service.active_device(db, user)
    if device is None:
        raise VpnAppError(400, "bad_request", "No NetBird device enrolled for this employee")
    #  IP máy chủ trước: máy chủ cấu hình sai thì dừng TRƯỚC khi cấp quyền, không để sót peer trong nhóm.
    server_peer = nb.get_peer_or_none(server.netbird_peer_id) if server.netbird_peer_id else None
    server_ip = (server_peer or {}).get("ip") or None
    peer = nb.get_peer_or_none(device.netbird_peer_id)
    if peer is None:
        raise VpnAppError(400, "bad_request", "Thiết bị NetBird không còn hợp lệ (máy đã đăng ký lại). "
                                              "Mở app để đăng ký lại thiết bị rồi kết nối lại.")
    client_vip = str(peer.get("ip") or device.virtual_ip or "")
    if client_vip and client_vip != device.virtual_ip:
        device.virtual_ip = client_vip[:45]
    now = utcnow()
    session = VpnSession(remote_user_id=user.id, employee_id=user.employee_id or 0, company_id=user.company_id or 0,
                         server_id=server.id, status=int(vc.VpnSessionStatus.ACTIVE), connected_at=now,
                         last_heartbeat_at=now, client_ip=(client_ip or "")[:45], client_virtual_ip=client_vip[:45],
                         server_virtual_ip=(server_ip or "")[:45], netbird_peer_id=device.netbird_peer_id,
                         device_name=device.device_name or "")
    #  Ghi phiên TRƯỚC rồi mới cấp quyền mạng: vòng đối soát chạy chen giữa thấy phiên đang mở nên giữ peer lại.
    db.add(session)
    db.commit()
    try:
        nb.add_peer_to_group(server.netbird_src_group_id, device.netbird_peer_id)
    except Exception:
        session.status = int(vc.VpnSessionStatus.ENDED)
        session.disconnected_at = utcnow()
        session.duration_seconds = 0
        db.commit()
        raise
    db.refresh(session)
    return session, server_ip, server.port or 0


def _owned(db: Session, user: VpnRemoteUser, session_id: int) -> VpnSession:
    session = db.get(VpnSession, session_id)
    if session is None or session.remote_id is not None:   # phiên gương của webvpn không do ERP quản
        raise VpnAppError(404, "not_found", "Session not found")
    if session.remote_user_id != user.id:
        raise VpnAppError(403, "forbidden", "Not your session")
    return session


def heartbeat(db: Session, user: VpnRemoteUser, session_id: int) -> VpnSession:
    """Phiên đã bị đóng phía máy chủ thì KHÔNG báo lỗi — trả về để app đọc `status != active` mà cập nhật màn."""
    session = _owned(db, user, session_id)
    if session.status != int(vc.VpnSessionStatus.ACTIVE):
        return session
    if not still_permitted(db, session):
        #  Bị thu quyền / máy chủ ngừng trong lúc đang nối: cắt NGAY ở nhịp này, không để đường hầm sống tới khi tắt app.
        end_session(db, session, vc.VpnSessionStatus.KILLED)
        return session
    session.last_heartbeat_at = utcnow()
    db.commit()
    return session


def disconnect(db: Session, user: VpnRemoteUser, session_id: int) -> VpnSession:
    session = _owned(db, user, session_id)
    if session.status != int(vc.VpnSessionStatus.ACTIVE):
        raise VpnAppError(409, "conflict", "Session is not active")
    end_session(db, session, vc.VpnSessionStatus.ENDED)
    return session


def _remove_with_retry(group_id: str, peer_id: str) -> bool:
    for attempt in range(1, REVOKE_ATTEMPTS + 1):
        try:
            nb.remove_peer_from_group(group_id, peer_id)
            return True
        except Exception:  # noqa: BLE001 — đóng phiên phải chạy tới cùng, không thì phiên kẹt "đang nối" mãi
            if attempt == REVOKE_ATTEMPTS:
                logger.exception("Gỡ peer %s khỏi nhóm %s THẤT BẠI — đường hầm có thể còn sống", peer_id, group_id)
                return False
            time.sleep(REVOKE_BACKOFF_SECONDS)
    return False


def end_session(db: Session, session: VpnSession, status: vc.VpnSessionStatus) -> bool:
    """Gỡ quyền mạng rồi đóng phiên. Trả True nếu ĐÃ gỡ được peer; False = phiên đóng nhưng đường hầm có thể còn."""
    server = db.get(VpnServer, session.server_id)
    peer_id = session.netbird_peer_id
    revoked = True
    if peer_id and (server is None or not server.netbird_src_group_id):
        logger.error("Không gỡ được peer %s: máy chủ %s không còn hoặc chưa có nhóm nguồn", peer_id, session.server_id)
        revoked = False
    elif peer_id:
        revoked = _remove_with_retry(server.netbird_src_group_id, peer_id)
    now = utcnow()
    session.status = int(status)
    session.disconnected_at = now
    session.duration_seconds = int((now - session.connected_at).total_seconds()) if session.connected_at else 0
    db.commit()
    return revoked


def to_out(session: VpnSession, *, virtual_ip: str | None = None, port: int | None = None) -> dict:
    duration = session.duration_seconds
    if session.status == int(vc.VpnSessionStatus.ACTIVE) and session.connected_at:
        duration = int((utcnow() - session.connected_at).total_seconds())
    return {"id": session.id, "employee_id": session.remote_user_id, "server_id": session.server_id,
            "connected_at": utc_iso(session.connected_at), "disconnected_at": utc_iso(session.disconnected_at),
            "duration_seconds": duration, "client_ip": session.client_ip or None,
            "status": STATUS_TEXT.get(session.status, "ended"), "last_heartbeat_at": utc_iso(session.last_heartbeat_at),
            "virtual_ip": virtual_ip, "port": port}
