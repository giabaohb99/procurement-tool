"""Đọc bản gương VPN cho các màn Kế toán › Phân quyền kết nối (duoc-CR-805, bản CHỈ ĐỌC).

Dữ liệu là bản gương của webvpn (bên CHÍNH); sửa vẫn làm ở webvpn cho tới khi có chiều ERP đẩy sang. Mỗi hàm gom tên
(người, máy chủ, pháp nhân, phòng ban) bằng số truy vấn CỐ ĐỊNH — không truy vấn theo từng dòng.

Giờ trong bản gương là UTC (như webvpn) → trả kèm hậu tố `Z` để trình duyệt tự đổi sang giờ Việt Nam.
"""
from collections import defaultdict
from datetime import datetime

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.scoping import apply_scope
from app.modules.company.model import Company
from app.modules.department.model import Department
from app.modules.employee.model import Employee

from .model import VpnAccess, VpnDevice, VpnLink, VpnRemoteOrg, VpnRemoteUser, VpnServer, VpnServerDomain, VpnSession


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
            domains[d.server_id].append({"name": d.name, "is_primary": d.is_primary})
        links = db.query(VpnLink).filter(VpnLink.kind == int(vc.VpnLinkKind.SERVER_ORG), VpnLink.left_id.in_(ids),
                                         VpnLink.is_deleted.is_(False)).all()
        orgs = {o.id: o for o in db.query(VpnRemoteOrg).filter(
            VpnRemoteOrg.id.in_({link.right_id for link in links})).all()} if links else {}
        for link in links:
            org = orgs.get(link.right_id)
            if org:
                scopes[link.left_id].append({"kind": org.kind, "kind_label": vc.VPN_ORG_KIND_LABELS.get(
                    vc.VpnOrgKind(org.kind), ""), "name": org.name, "code": org.code})
    allowed = dict(db.query(VpnAccess.server_id, func.count(VpnAccess.id)).filter(
        VpnAccess.is_allowed.is_(True), VpnAccess.is_deleted.is_(False)).group_by(VpnAccess.server_id).all())
    active = dict(db.query(VpnSession.server_id, func.count(VpnSession.id)).filter(
        VpnSession.status == int(vc.VpnSessionStatus.ACTIVE)).group_by(VpnSession.server_id).all())
    return [{"id": s.id, "remote_id": s.remote_id, "name": s.name, "host": s.host, "port": s.port,
             "status": s.status, "status_label": vc.VPN_ACTIVE_STATUS_LABELS.get(vc.VpnActiveStatus(s.status), ""),
             "description": s.description, "has_peer": bool(s.netbird_peer_id),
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
                  offset: int, limit: int, company_id: int = 0, department_id: int = 0) -> dict:
    """Ma trận người dùng webvpn × máy chủ. Dòng lọc theo phạm vi `vpn_access` trên nhân sự ERP của người đó."""
    query = apply_scope(db.query(VpnRemoteUser), VpnRemoteUser, "vpn_access", user, profile)
    options = _filter_options(db, query)
    if company_id:
        query = query.filter(VpnRemoteUser.company_id == company_id)
    if department_id:
        query = query.filter(VpnRemoteUser.employee_id.in_(
            db.query(Employee.id).filter(Employee.department_id == department_id)))
    if search:
        like = f"%{search.strip()}%"
        query = query.filter(or_(VpnRemoteUser.full_name.ilike(like), VpnRemoteUser.employee_code.ilike(like),
                                 VpnRemoteUser.email.ilike(like)))
    if server_id or only_granted:
        granted = db.query(VpnAccess.remote_user_id).filter(VpnAccess.is_allowed.is_(True),
                                                            VpnAccess.is_deleted.is_(False))
        if server_id:
            granted = granted.filter(VpnAccess.server_id == server_id)
        query = query.filter(VpnRemoteUser.id.in_(granted))
    total = query.count()
    rows = query.order_by(VpnRemoteUser.full_name, VpnRemoteUser.id).offset(offset).limit(limit).all()
    ids = [r.id for r in rows]
    cells = defaultdict(dict)
    if ids:
        for a in db.query(VpnAccess).filter(VpnAccess.remote_user_id.in_(ids), VpnAccess.is_deleted.is_(False)).all():
            cells[a.remote_user_id][str(a.server_id)] = {"allowed": a.is_allowed, "sync_state": a.sync_state,
                                                        "granted_at": utc_text(a.granted_at)}
    people = _people(db, ids)
    servers = [{"id": s.id, "name": s.name, "port": s.port, "status": s.status} for s in _server_rows(db)]
    return {"servers": servers, "total": total, "filters": options,
            "items": [{**people.get(i, {"remote_user_id": i}), "cells": cells[i]} for i in ids]}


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
