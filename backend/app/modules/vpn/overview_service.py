"""Số liệu trang Tổng quan phân hệ Kế toán › Phân quyền kết nối (duoc-CR-805).

Khuôn y `/api/dashboard/overview`: mỗi khối gác bằng quyền ĐỌC của chính khóa đó và BỎ HẲN khóa khi thiếu quyền (giao diện
đọc `?? null`, không hiện thẻ). Số trong khối đi qua `apply_scope` của khóa đó nên trưởng phòng chỉ đếm người phòng mình.
Số truy vấn cố định — không truy vấn theo từng dòng.
"""
from datetime import datetime, time

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core import vpn_codes as vc
from app.core.scoping import apply_scope
from app.core.vn_time import VN_OFFSET, vn_today
from app.modules.sync_log.constants import SyncDirection
from app.modules.sync_log.model import SyncLog
from app.modules.sync_log.registry import get_source

from . import read_service
from .online_service import online_people
from .model import VpnAccess, VpnAppSession, VpnDevice, VpnRemoteUser, VpnServer, VpnSession
from .outbound_push import is_two_way
from .read_service import _can_read, _names, _people, utc_text
from .sync_source import SOURCE_WEBVPN

#  Bảng "Giám sát truy cập" bày tối đa bấy nhiêu phiên đang mở; quá số này thì xem ở màn Phiên kết nối.
ACTIVE_SESSION_LIMIT = 50
#  Tên app nhân viên — trùng `VITE_APP_NAME` của webvpn (trang /download bên đó).
APP_NAME = "Dego Ketoan"
#  Khóa lọc theo nhân sự (`self` trong SCOPE_FIELDS) — phạm vi `own` trên các khóa này = chỉ của chính mình.
PERSONAL_ENTITIES = ("vpn_access", "vpn_device", "vpn_session")
PENDING_STATES = (int(vc.VpnSyncState.PENDING_PUSH), int(vc.VpnSyncState.PUSH_FAILED))


def _servers_block(db: Session) -> dict:
    counts = dict(db.query(VpnServer.status, func.count()).filter(VpnServer.is_deleted.is_(False))
                  .group_by(VpnServer.status).all())
    return {"total": sum(counts.values()), "active": counts.get(int(vc.VpnActiveStatus.ACTIVE), 0)}


def _access_block(db: Session, user, profile: dict) -> dict:
    scoped = apply_scope(db.query(VpnAccess), VpnAccess, "vpn_access", user, profile).filter(
        VpnAccess.is_deleted.is_(False))
    allowed = scoped.filter(VpnAccess.is_allowed.is_(True))
    states = dict(scoped.with_entities(VpnAccess.sync_state, func.count()).group_by(VpnAccess.sync_state).all())
    return {
        "people": allowed.with_entities(func.count(func.distinct(VpnAccess.remote_user_id))).scalar() or 0,
        "grants": allowed.count(),
        #  Đã sửa trên ERP mà chưa sang webvpn (chờ gửi + gửi lỗi tạm) / webvpn từ chối hẳn — cần người xem lại.
        "pending": sum(states.get(s, 0) for s in PENDING_STATES),
        "rejected": states.get(int(vc.VpnSyncState.PUSH_REJECTED), 0),
    }


def _sync_block(db: Session) -> dict:
    source = get_source(SOURCE_WEBVPN)
    last = (db.query(SyncLog.finished_at).filter(SyncLog.source == SOURCE_WEBVPN,
                                                 SyncLog.direction == int(SyncDirection.INBOUND),
                                                 SyncLog.finished_at != "")
            .order_by(SyncLog.id.desc()).limit(1).scalar())
    #  `finished_at` là chuỗi giờ Việt Nam không kèm múi (xem sync_log.service.now_text) → gắn +07:00 cho trình duyệt.
    return {"enabled": bool(source and source.is_enabled()), "two_way": is_two_way(),
            "last_received_at": f"{last}+07:00" if last else ""}


def _sessions_block(db: Session, user, profile: dict) -> dict:
    active = apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile).filter(
        VpnSession.status == int(vc.VpnSessionStatus.ACTIVE))
    rows = active.order_by(VpnSession.connected_at.desc(), VpnSession.id.desc()).limit(ACTIVE_SESSION_LIMIT).all()
    apps = apply_scope(db.query(VpnAppSession), VpnAppSession, "vpn_session", user, profile)
    today_start_utc = datetime.combine(vn_today(), time.min) - VN_OFFSET
    people = _people(db, {r.remote_user_id for r in rows})
    servers = _names(db, VpnServer, {r.server_id for r in rows})
    return {
        #  Gom theo người cho khối Giám sát truy cập (08/12/2026); `active` giữ cho nơi khác còn đọc.
        **online_people(db, user, profile),
        "active_count": active.count(),
        "app_online": apps.filter(VpnAppSession.status == int(vc.VpnAppSessionStatus.ACTIVE)).count(),
        "logins_today": apps.filter(VpnAppSession.logged_in_at >= today_start_utc).count(),
        "active": [{"id": r.id, "server_name": servers.get(r.server_id, ""), "connected_at": utc_text(r.connected_at),
                    "client_ip": r.client_ip, "device_name": r.device_name, "person": people.get(r.remote_user_id)}
                   for r in rows],
    }


def _app_block() -> dict:
    """Cụm tải app nhân viên — bộ cài Windows do webvpn phát (`GET /app-install/download`, công khai)."""
    url = (app_settings.get("webvpn_app_download_url") or "").strip()
    base = (app_settings.get("sync_webvpn_api_base") or "").strip().rstrip("/")
    if not url and base:
        url = f"{base}/app-install/download"
    return {"name": APP_NAME, "download_url": url}


def is_personal_view(profile: dict) -> bool:
    """Người xem chỉ được xem CỦA MÌNH: không có khóa quản trị `vpn_server`, và mọi vai trò cho đọc một khóa
    `vpn_access` / `vpn_device` / `vpn_session` đều ở phạm vi `own` (lọc theo nhân sự của chính người đó)."""
    if _can_read(profile, "vpn_server"):
        return False
    scopes = [perms[entity].get("scope") for grant in profile.get("grants") or []
              for entity in PERSONAL_ENTITIES
              if (perms := grant.get("perms") or {}).get(entity, {}).get("read")]
    return bool(scopes) and all(s == "own" for s in scopes)


def _me_block(db: Session, user, profile: dict) -> dict | None:
    """Tài khoản webvpn của chính người xem (khớp theo nhân sự ERP), dạng trang chi tiết một người nhưng chỉ giữ máy
    chủ ĐƯỢC PHÉP. Chưa khớp (chưa có tài khoản webvpn, hoặc tài khoản ERP không gắn nhân sự) → `None`."""
    employee_id = getattr(user, "employee_id", 0) or 0
    if not employee_id:
        return None
    person = (db.query(VpnRemoteUser).filter(VpnRemoteUser.employee_id == employee_id,
                                             VpnRemoteUser.is_deleted.is_(False))
              .order_by(VpnRemoteUser.id.desc()).first())
    if person is None:
        return None
    detail = read_service.person_detail(db, user, profile, person)
    detail["access"] = [a for a in detail["access"] if a["allowed"]]
    return detail


def get_overview(db: Session, user, profile: dict) -> dict:
    """Trang Tổng quan. `mode` = `personal` (nhân viên chỉ có phạm vi của mình → khối `me` + cụm tải app) hoặc
    `admin` (các khối số liệu người xem có quyền: `servers`, `access` + `sync`, `devices`, `sessions`, + cụm tải app)."""
    if is_personal_view(profile):
        return {"mode": "personal", "me": _me_block(db, user, profile), "app": _app_block()}
    out: dict = {"mode": "admin", "app": _app_block()}
    if _can_read(profile, "vpn_server"):
        out["servers"] = _servers_block(db)
    if _can_read(profile, "vpn_access"):
        out["access"] = _access_block(db, user, profile)
        out["sync"] = _sync_block(db)
    if _can_read(profile, "vpn_device"):
        out["devices"] = {"total": apply_scope(db.query(VpnDevice), VpnDevice, "vpn_device", user, profile)
                          .filter(VpnDevice.is_deleted.is_(False)).count()}
    if _can_read(profile, "vpn_session"):
        out["sessions"] = _sessions_block(db, user, profile)
    return out
