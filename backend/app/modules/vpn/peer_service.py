"""Thiết bị NetBird ĐỌC SỐNG từ webvpn cho màn Thiết bị của ERP (duoc-CR-805, anh Được 07/12/2026: "follow theo UI như
webvpn"): trạng thái online, OS, phiên bản app, lần cuối online, chủ sở hữu NetBird và cờ máy chủ — những thứ bản gương
`tab_vpn_device` không có vì webvpn cũng chỉ đọc sống từ NetBird. Đổi tên / xóa đi bằng lệnh hai chiều như mọi thao tác
quản trị khác.
"""
from datetime import datetime

import httpx
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, build_signature
from app.modules.sync_log.constants import SyncAction
from app.modules.sync_log.registry import get_source

from .command_client import TIMEOUT_SECONDS, VpnUnavailable, send_command
from .sync_source import SOURCE_WEBVPN

PEERS_PATH = "/erp-sync/peers"
PEER_KEYS = ("id", "name", "hostname", "ip", "connected", "os", "version", "last_seen", "user_name", "user_email",
             "is_server")


def list_peers() -> list[dict]:
    """Gọi `GET {webvpn}/erp-sync/peers` (ký HMAC). Chỉ đọc nên chạy cả khi đồng bộ một chiều; lỗi → `VpnUnavailable`."""
    source = get_source(SOURCE_WEBVPN)
    if source is None or not source.is_ready() or not source.base_url():
        raise VpnUnavailable("chưa cấu hình webvpn ở Cấu hình hệ thống")
    timestamp = str(int(datetime.now().timestamp()))
    headers = {HEADER_SOURCE: "erp", HEADER_TIMESTAMP: timestamp,
               HEADER_SIGNATURE: build_signature(source.secret(), timestamp, PEERS_PATH, "")}
    try:
        resp = httpx.get(source.base_url() + PEERS_PATH, headers=headers, timeout=TIMEOUT_SECONDS)
    except httpx.HTTPError as exc:
        raise VpnUnavailable(f"không gọi được webvpn: {exc}") from exc
    if resp.status_code != 200:
        raise VpnUnavailable(f"webvpn trả {resp.status_code}: {resp.text[:300]}")
    try:
        peers = resp.json().get("peers")
    except ValueError as exc:
        raise VpnUnavailable("webvpn trả dữ liệu không đọc được") from exc
    if not isinstance(peers, list):
        raise VpnUnavailable("webvpn trả dữ liệu không đọc được")
    return [{key: p.get(key) for key in PEER_KEYS} for p in peers if isinstance(p, dict) and p.get("id")]


def rename_peer(db: Session, user, peer_id: str, name: str) -> None:
    send_command(db, command_type="peer.rename", data={"peer_id": peer_id, "name": name}, entity="device")
    record(db, user.id, "vpn_device", 0, "vpn_peer_rename", f"Đổi tên thiết bị NetBird {peer_id} thành {name}")


def delete_peer(db: Session, user, peer_id: str, name: str = "") -> None:
    send_command(db, command_type="peer.delete", data={"peer_id": peer_id}, entity="device",
                 action=int(SyncAction.DELETE))
    record(db, user.id, "vpn_device", 0, "vpn_peer_delete", f"Xóa thiết bị NetBird {name or peer_id}")
