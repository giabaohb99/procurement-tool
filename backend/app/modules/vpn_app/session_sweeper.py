"""Việc nền 15 giây của nhánh app nhân viên: đóng phiên ERP hết hiệu lực rồi ĐỐI SOÁT nhóm nguồn NetBird với CSDL.

Hai bước, theo thứ tự:
1. Đóng phiên do ERP mở mà app im quá 30 giây (tắt app / mất mạng) hoặc không còn được phép (bị thu quyền, máy chủ
   ngừng, tài khoản khóa) — webvpn thu quyền chỉ cắt phiên CỦA NÓ.
2. Đối soát: với mỗi máy chủ ERP từng cấp quyền mạng trong 24 giờ, peer ERP đã cấp mà không còn phiên nào đang mở (của
   ERP lẫn của webvpn) thì gỡ khỏi nhóm nguồn; peer có phiên ERP đang mở mà vắng khỏi nhóm thì thêm lại. Bước này vá
   mọi chỗ lệch mà đường chính bỏ sót: gỡ hụt lúc NetBird chập chờn, phiên bị xóa theo dây chuyền khi webvpn xóa người /
   máy chủ, hai bên (ERP và webvpn lúc chạy song song) cùng ghi một nhóm.
"""
import logging
from datetime import timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.modules.vpn.model import VpnServer, VpnSession

from . import netbird_client as nb
from .errors import VpnAppError
from .session_service import REAP_AFTER_SECONDS, end_session, still_permitted
from .time_utils import utcnow

logger = logging.getLogger("app.vpn_app")

RECONCILE_WINDOW = timedelta(hours=24)
ACTIVE = int(vc.VpnSessionStatus.ACTIVE)


def end_expired_sessions(db: Session) -> int:
    """Bước 1. Đọc lại từng phiên ngay trước khi đóng: nhịp tới chen giữa lúc quét thì phiên đó được giữ."""
    cutoff = utcnow() - timedelta(seconds=REAP_AFTER_SECONDS)
    ids = [row.id for row in db.query(VpnSession.id).filter(VpnSession.status == ACTIVE,
                                                             VpnSession.remote_id.is_(None))]
    ended = 0
    for session_id in ids:
        session = db.get(VpnSession, session_id)
        db.refresh(session)
        if session.status != ACTIVE:
            continue
        if session.last_heartbeat_at is None or session.last_heartbeat_at < cutoff:
            end_session(db, session, vc.VpnSessionStatus.ENDED)
            ended += 1
        elif not still_permitted(db, session):
            end_session(db, session, vc.VpnSessionStatus.KILLED)
            ended += 1
    return ended


def reconcile_groups(db: Session) -> int:
    """Bước 2. Trả số nhóm đã sửa. Không có phiên ERP nào trong 24 giờ thì không gọi NetBird lần nào."""
    since = utcnow() - RECONCILE_WINDOW
    rows = (db.query(VpnSession.server_id, VpnSession.netbird_peer_id, VpnSession.status)
            .filter(VpnSession.remote_id.is_(None), VpnSession.netbird_peer_id != "",
                    or_(VpnSession.status == ACTIVE, VpnSession.disconnected_at >= since)).all())
    granted: dict[int, set[str]] = {}
    active_erp: dict[int, set[str]] = {}
    for server_id, peer_id, status in rows:
        granted.setdefault(server_id, set()).add(peer_id)
        if status == ACTIVE:
            active_erp.setdefault(server_id, set()).add(peer_id)
    changed = 0
    for server_id, peers in granted.items():
        server = db.get(VpnServer, server_id)
        if server is None or not server.netbird_src_group_id:
            continue
        #  Phiên của webvpn đang mở trên máy này giữ peer lại — không gỡ quyền người đang nối qua webvpn.
        mirror_active = {p for (p,) in db.query(VpnSession.netbird_peer_id).filter(
            VpnSession.server_id == server_id, VpnSession.status == ACTIVE, VpnSession.remote_id.isnot(None))}
        keep = active_erp.get(server_id, set())
        try:
            if nb.change_group_members(server.netbird_src_group_id, add=keep,
                                       remove=peers - keep - mirror_active):
                changed += 1
        except nb.NetBirdError as exc:
            if exc.upstream_status != 404:   # 404 = nhóm đã bị xóa cùng máy chủ, không còn gì để gỡ
                logger.warning("vpn_app: chưa đối soát được nhóm NetBird của máy chủ %s, vòng sau thử lại", server_id)
        except VpnAppError:
            logger.warning("vpn_app: chưa đối soát được nhóm NetBird của máy chủ %s, vòng sau thử lại", server_id)
    return changed
