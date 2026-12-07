"""Dòng thời gian "Hoạt động" của MỌI người — màn Kế toán › Phân quyền kết nối › Hoạt động (duoc-CR-805).

Khuôn y trang Hoạt động của webvpn: gộp ba loại sự kiện thành một dòng, mới nhất lên đầu:

* `connect` — một phiên kết nối máy chủ (`tab_vpn_session`), mốc là lúc nối;
* `login`   — mở app máy bàn (`tab_vpn_app_session.logged_in_at`);
* `logout`  — thoát / mất kết nối app (`logged_out_at`, chỉ phiên đã kết thúc).

Gộp và phân trang NGAY TRONG SQL (`UNION ALL` + `ORDER BY` + `LIMIT`) rồi mới nạp chi tiết của đúng một trang, nên số truy
vấn cố định, không phụ thuộc số dòng. Cả hai bảng gác cùng khóa `vpn_session` qua `apply_scope`.
Lọc theo máy chủ thì BỎ sự kiện app (đăng nhập app không gắn máy chủ nào) — giống webvpn.
"""
from datetime import date, datetime, time, timedelta

from sqlalchemy import func, literal, select, union, union_all
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.scoping import apply_scope
from app.core.vn_time import VN_OFFSET

from .model import VpnAppSession, VpnServer, VpnSession
from .read_service import _label, _names, _people, utc_text

def _utc_bounds(date_from: date | None, date_to: date | None) -> tuple[datetime | None, datetime | None]:
    """Đổi khoảng ngày Việt Nam [từ 00:00, đến 24:00) sang mốc UTC — giờ trong bản gương là UTC (như webvpn)."""
    start = datetime.combine(date_from, time.min) - VN_OFFSET if date_from else None
    end = datetime.combine(date_to + timedelta(days=1), time.min) - VN_OFFSET if date_to else None
    return start, end


def _in_range(query, column, start, end):
    query = query.filter(column.isnot(None))
    if start:
        query = query.filter(column >= start)
    if end:
        query = query.filter(column < end)
    return query


def _filter_options(db: Session, sessions, app_sessions) -> dict:
    """Lựa chọn của ô lọc: chỉ người / máy chủ CÓ hoạt động trong phạm vi được xem (không lộ tên ngoài phạm vi)."""
    user_ids = db.execute(union(sessions.with_entities(VpnSession.remote_user_id).statement,
                                app_sessions.with_entities(VpnAppSession.remote_user_id).statement)).scalars().all()
    server_ids = [r[0] for r in sessions.with_entities(VpnSession.server_id).distinct().all()]
    people = _people(db, user_ids)
    servers = _names(db, VpnServer, server_ids)
    return {
        "people": sorted(({"id": p["remote_user_id"], "name": p["full_name"] or p["employee_code"]}
                          for p in people.values()), key=lambda o: o["name"]),
        "servers": sorted(({"id": i, "name": n} for i, n in servers.items()), key=lambda o: o["name"]),
    }


def list_activity(db: Session, user, profile: dict, *, remote_user_id: int, server_id: int,
                  date_from: date | None, date_to: date | None, offset: int, limit: int) -> dict:
    """Một trang sự kiện hoạt động (mới nhất trước) + tổng số + lựa chọn ô lọc."""
    sessions = apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile)
    app_sessions = apply_scope(db.query(VpnAppSession), VpnAppSession, "vpn_session", user, profile)
    filters = _filter_options(db, sessions, app_sessions)

    if remote_user_id:
        sessions = sessions.filter(VpnSession.remote_user_id == remote_user_id)
        app_sessions = app_sessions.filter(VpnAppSession.remote_user_id == remote_user_id)
    start, end = _utc_bounds(date_from, date_to)
    parts = [_in_range(sessions.filter(VpnSession.server_id == server_id) if server_id else sessions,
                       VpnSession.connected_at, start, end)
             .with_entities(literal("connect").label("kind"), VpnSession.id.label("ref_id"),
                            VpnSession.connected_at.label("at")).statement]
    if not server_id:
        parts.append(_in_range(app_sessions, VpnAppSession.logged_in_at, start, end).with_entities(
            literal("login").label("kind"), VpnAppSession.id.label("ref_id"),
            VpnAppSession.logged_in_at.label("at")).statement)
        parts.append(_in_range(app_sessions, VpnAppSession.logged_out_at, start, end).with_entities(
            literal("logout").label("kind"), VpnAppSession.id.label("ref_id"),
            VpnAppSession.logged_out_at.label("at")).statement)
    events = union_all(*parts).subquery()
    total = db.execute(select(func.count()).select_from(events)).scalar() or 0
    page = db.execute(select(events.c.kind, events.c.ref_id, events.c.at)
                      .order_by(events.c.at.desc(), events.c.ref_id.desc(), events.c.kind)
                      .offset(offset).limit(limit)).all()

    session_ids = {r.ref_id for r in page if r.kind == "connect"}
    app_ids = {r.ref_id for r in page if r.kind != "connect"}
    session_rows = {s.id: s for s in db.query(VpnSession).filter(VpnSession.id.in_(session_ids)).all()} \
        if session_ids else {}
    app_rows = {a.id: a for a in db.query(VpnAppSession).filter(VpnAppSession.id.in_(app_ids)).all()} \
        if app_ids else {}
    people = _people(db, {s.remote_user_id for s in session_rows.values()}
                     | {a.remote_user_id for a in app_rows.values()})
    servers = _names(db, VpnServer, {s.server_id for s in session_rows.values()})

    items = []
    for kind, ref_id, at in page:
        row = session_rows.get(ref_id) if kind == "connect" else app_rows.get(ref_id)
        if row is None:   # dòng vừa bị xóa giữa hai câu truy vấn — bỏ, không làm vỡ cả trang
            continue
        item = {"key": f"{kind}-{ref_id}", "kind": kind, "at": utc_text(at), "status": row.status,
                "client_ip": row.client_ip, "device_name": row.device_name,
                "person": people.get(row.remote_user_id), "server_name": "", "duration_seconds": None,
                "logout_reason": 0, "logout_reason_label": ""}
        if kind == "connect":
            item.update(server_name=servers.get(row.server_id, ""), duration_seconds=row.duration_seconds)
        else:
            item.update(logout_reason=row.logout_reason or 0,
                        logout_reason_label=_label(vc.VpnLogoutReason, vc.VPN_LOGOUT_REASON_LABELS, row.logout_reason))
        items.append(item)
    return {"total": total, "items": items, "filters": filters}
