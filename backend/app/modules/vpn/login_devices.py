"""Thiết bị một người đã ĐĂNG NHẬP app / kết nối (trang chi tiết nhân sự VPN, anh Được 08/12/2026: "show thiết bị mà user
họ đăng nhập").

Nguồn là lịch sử phiên app + phiên kết nối (tên máy NetBird dạng `degomarketing.netbird.selfhosted`), gom theo máy, rồi
ghép với ảnh chụp NetBird (`tab_vpn_peer`) để có tên gọn, hệ điều hành, phiên bản, Online / Offline. Không dùng
`tab_vpn_device`: đó là sổ ghi danh của webvpn (một máy nhiều dòng, dòng cũ không tự bỏ, không biết ai đang đăng nhập).
"""
from datetime import datetime

from sqlalchemy.orm import Session

from .peer_snapshot_model import VpnPeerSnapshot


def device_key(device_name: str | None) -> str:
    """Khóa so khớp một máy: phần trước dấu chấm đầu, chữ thường (`DegoMarketing` ~ `degomarketing.netbird.selfhosted`)."""
    return (device_name or "").strip().split(".", 1)[0].lower()


def load_peer_index(db: Session) -> dict[str, VpnPeerSnapshot]:
    """Ảnh chụp NetBird theo khóa máy — so cả tên lẫn hostname (người dùng có thể đổi tên máy trên NetBird)."""
    index: dict[str, VpnPeerSnapshot] = {}
    for row in db.query(VpnPeerSnapshot):
        for key in (device_key(row.hostname), device_key(row.name)):
            if key:
                index.setdefault(key, row)
    return index


def friendly_name(device_name: str, peers: dict[str, VpnPeerSnapshot]) -> str:
    """Tên gọn để hiện: tên trên NetBird nếu có trong ảnh chụp, không thì phần đầu của tên máy."""
    peer = peers.get(device_key(device_name))
    return (peer.name if peer and peer.name else device_name.split(".", 1)[0]) if device_name else ""


def summarize_login_devices(sessions: list, app_sessions: list, peers: dict[str, VpnPeerSnapshot],
                            to_text) -> list[dict]:
    """Gom theo máy: số lần đăng nhập app, lần cuối (đăng nhập app hoặc nối máy chủ), các IP đã dùng; máy mới dùng
    gần nhất đứng đầu. `to_text` đổi datetime UTC sang chuỗi của API (truyền vào để khỏi vòng import)."""
    seen: dict[str, dict] = {}

    def touch(device: str, at: datetime | None, ip: str, is_login: bool) -> None:
        key = device_key(device)
        if not key:
            return
        item = seen.setdefault(key, {"device_name": device, "logins": 0, "last_seen": None, "ips": set()})
        if is_login:
            item["logins"] += 1
        if at and (item["last_seen"] is None or at > item["last_seen"]):
            item["last_seen"] = at
        if ip:
            item["ips"].add(ip)

    for a in app_sessions:
        touch(a.device_name, a.logged_in_at, a.client_ip, True)
    for s in sessions:
        touch(s.device_name, s.connected_at, s.client_ip, False)

    out = []
    for key, item in sorted(seen.items(), key=lambda kv: kv[1]["last_seen"] or datetime.min, reverse=True):
        peer = peers.get(key)
        out.append({
            "device_name": item["device_name"],
            "name": friendly_name(item["device_name"], peers),
            "os": peer.os if peer else "",
            "version": peer.version if peer else "",
            "virtual_ip": peer.ip if peer else "",
            #  None = máy không còn trên NetBird (đã gỡ) hoặc chưa chụp lần nào — màn hiện "Không rõ", đừng đoán Offline.
            "online": bool(peer.connected) if peer else None,
            "captured_at": to_text(peer.captured_at) if peer else "",
            "logins": item["logins"],
            "last_seen": to_text(item["last_seen"]),
            "ips": sorted(item["ips"]),
        })
    return out
