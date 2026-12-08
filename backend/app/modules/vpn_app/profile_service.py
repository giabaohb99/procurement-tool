"""`/users/me` và `/users/me/servers` của app nhân viên — y khuôn `UserOut` / `EmployeeServerOut` của webvpn."""
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.modules.vpn.model import VpnAccess, VpnRemoteUser, VpnServer, VpnServerDomain

_ROLE_TEXT = {int(code): text for text, code in vc.REMOTE_ROLE_BY_TEXT.items()}
_USER_STATUS_TEXT = {int(vc.VpnUserStatus.ACTIVE): "active", int(vc.VpnUserStatus.INACTIVE): "inactive",
                     int(vc.VpnUserStatus.SUSPENDED): "suspended"}
_SERVER_STATUS_TEXT = {int(vc.VpnActiveStatus.ACTIVE): "active", int(vc.VpnActiveStatus.INACTIVE): "inactive"}


def me(user: VpnRemoteUser) -> dict:
    return {"id": user.id, "employee_code": user.employee_code, "full_name": user.full_name, "email": user.email,
            "title": user.title or None, "phone": user.phone or None,
            "status": _USER_STATUS_TEXT.get(user.remote_status, "active"), "role": _ROLE_TEXT.get(user.remote_role)}


def my_servers(db: Session, user: VpnRemoteUser) -> list[dict]:
    """Máy chủ người này đang có quyền (ô quyền bật, chưa xóa), xếp theo tên — y `list_allowed_servers` của webvpn."""
    servers = (db.query(VpnServer)
               .join(VpnAccess, VpnAccess.server_id == VpnServer.id)
               .filter(VpnAccess.remote_user_id == user.id, VpnAccess.is_allowed.is_(True),
                       VpnAccess.is_deleted.is_(False), VpnServer.is_deleted.is_(False))
               .order_by(VpnServer.name, VpnServer.id).all())
    domains: dict[int, list[VpnServerDomain]] = {}
    if servers:
        for d in (db.query(VpnServerDomain)
                  .filter(VpnServerDomain.server_id.in_([s.id for s in servers]), VpnServerDomain.is_deleted.is_(False))
                  .order_by(VpnServerDomain.id)):
            domains.setdefault(d.server_id, []).append(d)
    out, seen = [], set()
    for s in servers:
        if s.id in seen:
            continue
        seen.add(s.id)
        items = domains.get(s.id, [])
        primary = next((d.name for d in items if d.is_primary), items[0].name if items else None)
        out.append({"id": s.id, "name": s.name, "host": s.host, "port": s.port,
                    "status": _SERVER_STATUS_TEXT.get(s.status, "active"), "description": s.description or None,
                    "domains": [{"id": d.id, "name": d.name, "is_primary": d.is_primary, "is_auto": d.is_auto}
                                for d in items],
                    "dns_name": primary})
    return out
