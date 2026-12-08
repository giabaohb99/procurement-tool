"""Đọc bản gương VPN cho các màn Kế toán › Phân quyền kết nối (duoc-CR-805, bản CHỈ ĐỌC).

Dữ liệu là bản gương của webvpn (bên CHÍNH); sửa vẫn làm ở webvpn cho tới khi có chiều ERP đẩy sang. Mỗi hàm gom tên
(người, máy chủ, pháp nhân, phòng ban) bằng số truy vấn CỐ ĐỊNH — không truy vấn theo từng dòng.

Giờ trong bản gương là UTC (như webvpn) → trả kèm hậu tố `Z` để trình duyệt tự đổi sang giờ Việt Nam.
"""
from collections import defaultdict
from datetime import datetime

from sqlalchemy import false, func, or_
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.scoping import apply_scope
from app.modules.company.model import Company
from app.modules.department.model import Department
from app.modules.employee.model import Employee

from .login_devices import friendly_name, load_peer_index, summarize_login_devices
from .model import (VpnAccess, VpnAppSession, VpnDevice, VpnLink, VpnRemoteOrg, VpnRemoteUser, VpnServer,
                    VpnServerDomain, VpnSession)


def utc_text(value: datetime | None) -> str:
    return value.isoformat() + "Z" if value else ""


def _server_rows(db: Session) -> list[VpnServer]:
    return db.query(VpnServer).filter(VpnServer.is_deleted.is_(False)).order_by(VpnServer.name, VpnServer.id).all()


def _names(db: Session, model, ids) -> dict[int, str]:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    return dict(db.query(model.id, model.name).filter(model.id.in_(ids)).all())


def _people(db: Session, remote_user_ids) -> dict[int, dict]:
    """Thông tin hiển thị của người dùng webvpn: tên + mã NV + pháp nhân / phòng ban ERP (nếu đã khớp nhân sự)."""
    ids = {i for i in remote_user_ids if i}
    if not ids:
        return {}
    users = db.query(VpnRemoteUser).filter(VpnRemoteUser.id.in_(ids)).all()
    employees = {e.id: e for e in db.query(Employee).filter(
        Employee.id.in_({u.employee_id for u in users if u.employee_id})).all()} if users else {}
    companies = _names(db, Company, {e.company_id for e in employees.values()} | {u.company_id for u in users})
    departments = _names(db, Department, {e.department_id for e in employees.values()})
    out = {}
    for u in users:
        emp = employees.get(u.employee_id)
        out[u.id] = {
            "remote_user_id": u.id, "employee_id": u.employee_id, "employee_code": u.employee_code,
            "full_name": (emp.full_name if emp else "") or u.full_name, "email": u.email,
            "company_name": companies.get(emp.company_id if emp else u.company_id, ""),
            "department_name": departments.get(emp.department_id, "") if emp else "",
            "matched": bool(u.employee_id), "remote_status": u.remote_status,
            "remote_status_label": vc.VPN_USER_STATUS_LABELS.get(vc.VpnUserStatus(u.remote_status), "")
            if u.remote_status in {int(s) for s in vc.VpnUserStatus} else "",
        }
    return out


def list_servers(db: Session) -> list[dict]:
    servers = _server_rows(db)
    ids = [s.id for s in servers]
    domains, scopes = defaultdict(list), defaultdict(list)
    if ids:
        for d in db.query(VpnServerDomain).filter(VpnServerDomain.server_id.in_(ids),
                                                  VpnServerDomain.is_deleted.is_(False)).all():
            domains[d.server_id].append({"id": d.id, "name": d.name, "is_primary": d.is_primary,
                                         "is_auto": bool(d.is_auto)})
        links = db.query(VpnLink).filter(VpnLink.kind == int(vc.VpnLinkKind.SERVER_ORG), VpnLink.left_id.in_(ids),
                                         VpnLink.is_deleted.is_(False)).all()
        orgs = {o.id: o for o in db.query(VpnRemoteOrg).filter(
            VpnRemoteOrg.id.in_({link.right_id for link in links})).all()} if links else {}
        for link in links:
            org = orgs.get(link.right_id)
            if org:
                scopes[link.left_id].append({"id": org.id, "kind": org.kind, "kind_label": vc.VPN_ORG_KIND_LABELS.get(
                    vc.VpnOrgKind(org.kind), ""), "name": org.name, "code": org.code})
    allowed = dict(db.query(VpnAccess.server_id, func.count(VpnAccess.id)).filter(
        VpnAccess.is_allowed.is_(True), VpnAccess.is_deleted.is_(False)).group_by(VpnAccess.server_id).all())
    active = dict(db.query(VpnSession.server_id, func.count(VpnSession.id)).filter(
        VpnSession.status == int(vc.VpnSessionStatus.ACTIVE)).group_by(VpnSession.server_id).all())
    return [{"id": s.id, "remote_id": s.remote_id, "name": s.name, "host": s.host, "port": s.port,
             "status": s.status, "status_label": vc.VPN_ACTIVE_STATUS_LABELS.get(vc.VpnActiveStatus(s.status), ""),
             "description": s.description, "has_peer": bool(s.netbird_peer_id),
             "netbird_peer_id": s.netbird_peer_id or "",
             "domains": domains[s.id], "scopes": scopes[s.id],
             "allowed_count": int(allowed.get(s.id, 0)), "active_session_count": int(active.get(s.id, 0)),
             "sync_state": s.sync_state, "synced_at": utc_text(s.synced_at)} for s in servers]


def _filter_options(db: Session, scoped) -> dict:
    """Lựa chọn của ô lọc Công ty / Phòng ban: CHỈ những pháp nhân / phòng ban có người trong phạm vi được xem."""
    rows = scoped.with_entities(VpnRemoteUser.company_id, VpnRemoteUser.employee_id).all()
    dept_ids = {d for (d,) in db.query(Employee.department_id).filter(
        Employee.id.in_({e for _, e in rows if e})).all() if d} if rows else set()
    companies = _names(db, Company, {c for c, _ in rows})
    departments = _names(db, Department, dept_ids)
    return {"companies": [{"id": k, "name": v} for k, v in sorted(companies.items(), key=lambda x: x[1])],
            "departments": [{"id": k, "name": v} for k, v in sorted(departments.items(), key=lambda x: x[1])]}


def access_matrix(db: Session, user, profile: dict, *, search: str, server_id: int, only_granted: bool,
                  offset: int, limit: int, company_id: int = 0, department_id: int = 0,
                  connected: bool | None = None) -> dict:
    """Ma trận người dùng webvpn × máy chủ. Dòng lọc theo phạm vi `vpn_access` trên nhân sự ERP của người đó.

    Có `server_id` và người xem đọc được `vpn_session`: mỗi dòng kèm `session` = phiên ĐANG MỞ mới nhất của người đó
    tới máy này (lọc phạm vi `vpn_session`) — tab Người có quyền của trang máy chủ bày luôn trong một bảng, có nút Ngắt.
    `connected` (cần `server_id`) = True chỉ người đang nối tới máy đó, False chỉ người không nối. Thiếu quyền đọc phiên
    thì `session` luôn None và `connected=True` trả rỗng (không lộ ai đang nối qua đường này).
    """
    query = apply_scope(db.query(VpnRemoteUser), VpnRemoteUser, "vpn_access", user, profile)
    options = _filter_options(db, query)
    if company_id:
        query = query.filter(VpnRemoteUser.company_id == company_id)
    if department_id:
        query = query.filter(VpnRemoteUser.employee_id.in_(
            db.query(Employee.id).filter(Employee.department_id == department_id)))
    if server_id or only_granted:
        granted = db.query(VpnAccess.remote_user_id).filter(VpnAccess.is_allowed.is_(True),
                                                            VpnAccess.is_deleted.is_(False))
        if server_id:
            granted = granted.filter(VpnAccess.server_id == server_id)
        query = query.filter(VpnRemoteUser.id.in_(granted))
    active = None
    if server_id and _can_read(profile, "vpn_session"):
        active = apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile).filter(
            VpnSession.server_id == server_id, VpnSession.status == int(vc.VpnSessionStatus.ACTIVE))
        if connected is not None:
            online_users = VpnRemoteUser.id.in_(active.with_entities(VpnSession.remote_user_id))
            query = query.filter(online_users if connected else ~online_users)
    elif connected:
        query = query.filter(false())
    if search:
        like = f"%{search.strip()}%"
        query = query.filter(or_(VpnRemoteUser.full_name.ilike(like), VpnRemoteUser.employee_code.ilike(like),
                                 VpnRemoteUser.email.ilike(like)))
    total = query.count()
    rows = query.order_by(VpnRemoteUser.full_name, VpnRemoteUser.id).offset(offset).limit(limit).all()
    ids = [r.id for r in rows]
    cells = defaultdict(dict)
    sessions: dict[int, dict] = {}
    if ids:
        for a in db.query(VpnAccess).filter(VpnAccess.remote_user_id.in_(ids), VpnAccess.is_deleted.is_(False)).all():
            cells[a.remote_user_id][str(a.server_id)] = {"allowed": a.is_allowed, "sync_state": a.sync_state,
                                                        "granted_at": utc_text(a.granted_at)}
        if active is not None:
            for s in active.filter(VpnSession.remote_user_id.in_(ids)).order_by(
                    VpnSession.connected_at.desc(), VpnSession.id.desc()).all():
                sessions.setdefault(s.remote_user_id, {
                    "id": s.id, "connected_at": utc_text(s.connected_at), "client_ip": s.client_ip,
                    "device_name": s.device_name})
    people = _people(db, ids)
    servers = [{"id": s.id, "name": s.name, "port": s.port, "status": s.status} for s in _server_rows(db)]
    return {"servers": servers, "total": total, "filters": options,
            "items": [{**people.get(i, {"remote_user_id": i}), "cells": cells[i], "session": sessions.get(i)}
                      for i in ids]}


def list_devices(db: Session, user, profile: dict, *, offset: int, limit: int) -> dict:
    query = apply_scope(db.query(VpnDevice), VpnDevice, "vpn_device", user, profile)
    total = query.count()
    rows = query.order_by(VpnDevice.last_seen.desc(), VpnDevice.id.desc()).offset(offset).limit(limit).all()
    people = _people(db, {r.remote_user_id for r in rows})
    return {"total": total, "items": [
        {"id": r.id, "device_name": r.device_name, "virtual_ip": r.virtual_ip, "netbird_peer_id": r.netbird_peer_id,
         "last_seen": utc_text(r.last_seen), "person": people.get(r.remote_user_id)} for r in rows]}


def list_sessions(db: Session, user, profile: dict, *, status: int, offset: int, limit: int) -> dict:
    query = apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile)
    if status:
        query = query.filter(VpnSession.status == status)
    total = query.count()
    rows = query.order_by(VpnSession.connected_at.desc(), VpnSession.id.desc()).offset(offset).limit(limit).all()
    people = _people(db, {r.remote_user_id for r in rows})
    servers = _names(db, VpnServer, {r.server_id for r in rows})
    return {"total": total, "items": [
        {"id": r.id, "status": r.status,
         "status_label": vc.VPN_SESSION_STATUS_LABELS.get(vc.VpnSessionStatus(r.status), "")
         if r.status in {int(s) for s in vc.VpnSessionStatus} else "",
         "server_name": servers.get(r.server_id, ""), "connected_at": utc_text(r.connected_at),
         "disconnected_at": utc_text(r.disconnected_at), "duration_seconds": r.duration_seconds,
         "client_ip": r.client_ip, "device_name": r.device_name, "person": people.get(r.remote_user_id)}
        for r in rows]}


#  Trần mỗi danh sách của trang chi tiết một người: lịch sử dài hơn thì xem ở màn Phiên kết nối (có phân trang).
PERSON_HISTORY_LIMIT = 200


def _can(profile: dict, entity: str, action: str) -> bool:
    return bool((profile.get("perms_union") or {}).get(entity, {}).get(action))


def _can_read(profile: dict, entity: str) -> bool:
    return _can(profile, entity, "read")


def _ip_summary(sessions: list, app_sessions: list) -> list[dict]:
    """Gom IP truy cập từ phiên app + phiên kết nối: mỗi IP một dòng, lần cuối thấy, số lần, các thiết bị đã dùng IP đó."""
    seen: dict[str, dict] = {}
    for ip, at, device in ([(s.client_ip, s.connected_at, s.device_name) for s in sessions]
                           + [(a.client_ip, a.logged_in_at, a.device_name) for a in app_sessions]):
        if not ip:
            continue
        item = seen.setdefault(ip, {"ip": ip, "count": 0, "last_seen": None, "devices": set()})
        item["count"] += 1
        if at and (item["last_seen"] is None or at > item["last_seen"]):
            item["last_seen"] = at
        if device:
            item["devices"].add(device)
    rows = sorted(seen.values(), key=lambda x: x["last_seen"] or datetime.min, reverse=True)
    return [{"ip": r["ip"], "count": r["count"], "last_seen": utc_text(r["last_seen"]),
             "devices": sorted(r["devices"])} for r in rows]


def person_detail(db: Session, user, profile: dict, person: VpnRemoteUser) -> dict:
    """Trang chi tiết một người dùng webvpn: quyền theo máy chủ, đang kết nối, lịch sử đăng nhập app, lịch sử kết nối,
    thiết bị, IP. Phần phiên / thiết bị CHỈ trả khi người xem có quyền đọc khóa tương ứng (`null` = không có quyền),
    và vẫn đi qua `apply_scope` của khóa đó."""
    servers = {s.id: s for s in _server_rows(db)}
    grants = db.query(VpnAccess).filter(VpnAccess.remote_user_id == person.id, VpnAccess.is_deleted.is_(False)).all()
    by_server = {g.server_id: g for g in grants}
    access = [{"server_id": s.id, "server_name": s.name, "allowed": bool(by_server.get(s.id) and by_server[s.id].is_allowed),
               "granted_at": utc_text(by_server[s.id].granted_at) if s.id in by_server else "",
               "sync_state": by_server[s.id].sync_state if s.id in by_server else int(vc.VpnSyncState.SYNCED)}
              for s in servers.values()]
    out = {"person": _people(db, [person.id]).get(person.id), "remote_role": person.remote_role,
           "remote_role_label": vc.VPN_REMOTE_ROLE_LABELS.get(vc.VpnRemoteRole(person.remote_role), "")
           if person.remote_role in {int(r) for r in vc.VpnRemoteRole} else "",
           "access": access, "active_sessions": None, "sessions": None, "app_sessions": None, "devices": None,
           "ips": None, "login_devices": None}

    sessions, app_sessions = [], []
    if _can_read(profile, "vpn_session"):
        sessions = (apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile)
                    .filter(VpnSession.remote_user_id == person.id)
                    .order_by(VpnSession.connected_at.desc(), VpnSession.id.desc()).limit(PERSON_HISTORY_LIMIT).all())
        app_sessions = (apply_scope(db.query(VpnAppSession), VpnAppSession, "vpn_session", user, profile)
                        .filter(VpnAppSession.remote_user_id == person.id)
                        .order_by(VpnAppSession.logged_in_at.desc(), VpnAppSession.id.desc())
                        .limit(PERSON_HISTORY_LIMIT).all())

        def session_row(s):
            return {"id": s.id, "server_name": servers[s.server_id].name if s.server_id in servers else "",
                    "status": s.status, "status_label": _label(vc.VpnSessionStatus, vc.VPN_SESSION_STATUS_LABELS, s.status),
                    "connected_at": utc_text(s.connected_at), "disconnected_at": utc_text(s.disconnected_at),
                    "last_heartbeat_at": utc_text(s.last_heartbeat_at), "duration_seconds": s.duration_seconds,
                    "client_ip": s.client_ip, "client_virtual_ip": s.client_virtual_ip, "device_name": s.device_name}

        out["sessions"] = [session_row(s) for s in sessions]
        out["active_sessions"] = [r for r in out["sessions"] if r["status"] == int(vc.VpnSessionStatus.ACTIVE)]
        out["app_sessions"] = [
            {"id": a.id, "device_name": a.device_name, "client_ip": a.client_ip, "status": a.status,
             "status_label": _label(vc.VpnAppSessionStatus, vc.VPN_APP_SESSION_STATUS_LABELS, a.status),
             "logout_reason": a.logout_reason,
             "logout_reason_label": _label(vc.VpnLogoutReason, vc.VPN_LOGOUT_REASON_LABELS, a.logout_reason),
             "logged_in_at": utc_text(a.logged_in_at), "logged_out_at": utc_text(a.logged_out_at),
             "last_heartbeat_at": utc_text(a.last_heartbeat_at)} for a in app_sessions]
        #  Thiết bị đã đăng nhập (08/12/2026) + tên gọn của máy trong khúc IP — ghép ảnh chụp NetBird một truy vấn.
        peers = load_peer_index(db)
        out["ips"] = _ip_summary(sessions, app_sessions)
        for row in out["ips"]:
            row["devices"] = sorted({friendly_name(d, peers) for d in row["devices"]})
        out["login_devices"] = summarize_login_devices(sessions, app_sessions, peers, utc_text)
    if _can_read(profile, "vpn_device"):
        devices = (apply_scope(db.query(VpnDevice), VpnDevice, "vpn_device", user, profile)
                   .filter(VpnDevice.remote_user_id == person.id).order_by(VpnDevice.id.desc()).all())
        out["devices"] = [{"id": d.id, "device_name": d.device_name, "virtual_ip": d.virtual_ip,
                           "netbird_peer_id": d.netbird_peer_id, "last_seen": utc_text(d.last_seen)}
                          for d in devices]
    return out


def _label(enum_cls, labels: dict, value) -> str:
    """Nhãn của một mã; mã lạ / NULL thì chuỗi rỗng (không ném lỗi giữa trang chi tiết)."""
    try:
        return labels.get(enum_cls(value), "") if value is not None else ""
    except ValueError:
        return ""
