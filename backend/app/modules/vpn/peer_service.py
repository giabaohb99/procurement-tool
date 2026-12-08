"""Thiết bị NetBird cho màn Thiết bị của ERP (duoc-CR-805, anh Được 07/12/2026: "follow theo UI như webvpn"): trạng thái
online, OS, phiên bản app, lần cuối online, chủ sở hữu NetBird và cờ máy chủ — những thứ `tab_vpn_device` (sổ ghi danh của
webvpn) không có.

08/12/2026 (anh Được: "tab_vpn_device bên ERP cũng có, sao lại gọi ngược qua bên kia"): màn đọc từ ẢNH CHỤP trong ERP
(`tab_vpn_peer`). Mỗi lần mở màn / bấm Làm mới và mỗi 5 phút (Celery) ERP chụp lại từ webvpn; webvpn không trả lời thì màn
vẫn hiện lần chụp gần nhất kèm `live = false` (đổi tên / xóa khóa lại vì phải đi qua NetBird). Đổi tên / xóa đi bằng lệnh
hai chiều như mọi thao tác quản trị khác.
"""
import logging
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, build_signature
from app.modules.sync_log.constants import SyncAction
from app.modules.sync_log.registry import get_source

from .command_client import TIMEOUT_SECONDS, VpnUnavailable, send_command
from .peer_snapshot_model import VpnPeerSnapshot
from .read_service import utc_text
from .sync_source import SOURCE_WEBVPN

LOGGER = logging.getLogger(__name__)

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


#  Trần cột của `tab_vpn_peer` — cắt khi ghi để một giá trị lạ từ NetBird không làm hỏng cả lượt chụp.
SNAPSHOT_TEXT_LIMITS = {"name": 255, "hostname": 255, "ip": 45, "os": 100, "version": 50, "user_name": 255,
                        "user_email": 255, "last_seen": 40}


def capture_peers(db: Session) -> int:
    """Chụp lại danh sách NetBird vào `tab_vpn_peer` (thay toàn bộ). Trả số thiết bị.

    Webvpn không trả lời → `VpnUnavailable` và bảng GIỮ NGUYÊN lần chụp cũ (không xóa trắng vì một lần mạng chập chờn).
    """
    peers = list_peers()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    existing = {row.peer_id: row for row in db.query(VpnPeerSnapshot)}
    seen: set[str] = set()
    for peer in peers:
        peer_id = str(peer["id"])[:64]
        if peer_id in seen:
            continue
        seen.add(peer_id)
        row = existing.get(peer_id)
        if row is None:
            row = VpnPeerSnapshot(peer_id=peer_id)
            db.add(row)
        for key, limit in SNAPSHOT_TEXT_LIMITS.items():
            setattr(row, key, str(peer.get(key) or "")[:limit])
        row.connected = bool(peer.get("connected"))
        row.is_server = bool(peer.get("is_server"))
        row.captured_at = now
    for peer_id, row in existing.items():
        if peer_id not in seen:
            db.delete(row)
    db.commit()
    return len(seen)


def _snapshot_item(row: VpnPeerSnapshot) -> dict:
    """Một dòng chụp → đúng khuôn `PEER_KEYS` mà màn hình đã dùng (chuỗi rỗng → None như khi đọc sống)."""
    item = {key: (getattr(row, key) or None) for key in SNAPSHOT_TEXT_LIMITS}
    return {"id": row.peer_id, **item, "connected": row.connected, "is_server": row.is_server}


def get_peer_list(db: Session) -> dict:
    """Màn Thiết bị: chụp lại nếu gọi được webvpn, rồi LUÔN đọc từ bảng chụp.

    Trả `{items, captured_at, live, error}`: `live = false` nghĩa là webvpn không trả lời, `items` là lần chụp gần nhất
    (rỗng nếu chưa chụp lần nào), `error` là lý do để màn hiện cho người xem.
    """
    live, reason = True, ""
    try:
        capture_peers(db)
    except VpnUnavailable as exc:
        db.rollback()
        live, reason = False, str(exc)
    rows = db.query(VpnPeerSnapshot).order_by(VpnPeerSnapshot.name, VpnPeerSnapshot.id).all()
    captured = max((row.captured_at for row in rows), default=None)
    return {"items": [_snapshot_item(row) for row in rows], "captured_at": utc_text(captured), "live": live,
            "error": reason}


def capture_in_background() -> None:
    """Vòng định kỳ (Celery beat, 5 phút) — phiên DB riêng, không bao giờ ném lỗi."""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        capture_peers(db)
    except VpnUnavailable as exc:
        db.rollback()
        LOGGER.info("vpn peers: chưa chụp được thiết bị NetBird (%s), giữ lần chụp cũ", exc)
    except Exception:  # noqa: BLE001
        db.rollback()
        LOGGER.exception("vpn peers: lượt chụp thiết bị NetBird hỏng, vòng sau thử lại")
    finally:
        db.close()


def rename_peer(db: Session, user, peer_id: str, name: str) -> None:
    send_command(db, command_type="peer.rename", data={"peer_id": peer_id, "name": name}, entity="device")
    record(db, user.id, "vpn_device", 0, "vpn_peer_rename", f"Đổi tên thiết bị NetBird {peer_id} thành {name}")


def delete_peer(db: Session, user, peer_id: str, name: str = "") -> None:
    send_command(db, command_type="peer.delete", data={"peer_id": peer_id}, entity="device",
                 action=int(SyncAction.DELETE))
    record(db, user.id, "vpn_device", 0, "vpn_peer_delete", f"Xóa thiết bị NetBird {name or peer_id}")
