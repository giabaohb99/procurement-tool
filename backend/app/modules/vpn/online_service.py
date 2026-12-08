"""Khối Giám sát truy cập ở Tổng quan Kế toán, gom THEO NGƯỜI (anh Được 08/12/2026: "user có quyền vào 3 server ... danh
sách này không biết đang đăng nhập vào server nào, ai; có thao tác nhanh chặn").

Một dòng một người đang online = đang mở app (phiên app ACTIVE) và / hoặc đang nối máy chủ (phiên kết nối ACTIVE). Dòng
mang máy đang dùng (tên gọn ghép ảnh chụp NetBird), IP, giờ đăng nhập, và danh sách máy chủ đang nối (id phiên để ngắt
từng máy). Cùng phạm vi `vpn_session` như phần còn lại của Tổng quan.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.scoping import apply_scope

from .login_devices import friendly_name, load_peer_index
from .model import VpnAppSession, VpnServer, VpnSession
from .read_service import _names, _people, utc_text

#  Trần số NGƯỜI trả về (người dùng thật ~50); `online_count` luôn là số thật.
ONLINE_PEOPLE_LIMIT = 100


def online_people(db: Session, user, profile: dict) -> dict:
    """`{online_count, online: [...]}` — người mới hoạt động gần nhất đứng đầu."""
    sessions = (apply_scope(db.query(VpnSession), VpnSession, "vpn_session", user, profile)
                .filter(VpnSession.status == int(vc.VpnSessionStatus.ACTIVE))
                .order_by(VpnSession.connected_at.desc(), VpnSession.id.desc()).all())
    apps = (apply_scope(db.query(VpnAppSession), VpnAppSession, "vpn_session", user, profile)
            .filter(VpnAppSession.status == int(vc.VpnAppSessionStatus.ACTIVE))
            .order_by(VpnAppSession.logged_in_at.desc(), VpnAppSession.id.desc()).all())
    by_person: dict[int, dict] = {}

    def entry(remote_user_id: int) -> dict:
        return by_person.setdefault(remote_user_id, {"remote_user_id": remote_user_id, "device_name": "",
                                                     "client_ip": "", "since": None, "servers": []})

    for a in apps:   # phiên app mới nhất của người đó quyết định máy / IP / giờ đăng nhập
        item = entry(a.remote_user_id)
        if not item["device_name"]:
            item.update(device_name=a.device_name, client_ip=a.client_ip, since=a.logged_in_at)
    for s in sessions:
        item = entry(s.remote_user_id)
        item["servers"].append(s)
        if not item["device_name"]:
            item.update(device_name=s.device_name, client_ip=s.client_ip)
    for item in by_person.values():
        #  Không thấy phiên app (dữ liệu cũ / app chưa báo): lấy lúc nối máy chủ SỚM nhất làm giờ bắt đầu.
        if item["since"] is None:
            item["since"] = min((s.connected_at for s in item["servers"] if s.connected_at), default=None)

    rows = sorted(by_person.values(), key=lambda x: max([x["since"] or datetime.min]
                                                         + [s.connected_at or datetime.min for s in x["servers"]]),
                  reverse=True)[:ONLINE_PEOPLE_LIMIT]
    people = _people(db, {r["remote_user_id"] for r in rows})
    server_names = _names(db, VpnServer, {s.server_id for r in rows for s in r["servers"]})
    peers = load_peer_index(db)
    return {
        "online_count": len(by_person),
        "online": [{
            "remote_user_id": r["remote_user_id"],
            "person": people.get(r["remote_user_id"]),
            "device_name": r["device_name"],
            "device_label": friendly_name(r["device_name"], peers),
            "client_ip": r["client_ip"],
            "since": utc_text(r["since"]),
            "servers": [{"session_id": s.id, "server_name": server_names.get(s.server_id, ""),
                         "connected_at": utc_text(s.connected_at)}
                        for s in sorted(r["servers"], key=lambda s: server_names.get(s.server_id, ""))],
        } for r in rows],
    }
