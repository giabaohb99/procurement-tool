"""Gọi API quản trị NetBird từ ERP — phần app nhân viên cần (peer, nhóm, setup key). Chép từ webvpn
`core/netbird_client.py`, cùng luật: khóa PAT gửi `Authorization: Token <pat>`, hết giờ ngắn (10 giây).

Cấu hình sửa nóng ở Cấu hình hệ thống → tab Webvpn: `netbird_api_base` + khóa bí mật `netbird_pat`.
Lỗi đổi sẵn sang khuôn lỗi app: thiếu khóa → 503 `netbird_not_configured`; NetBird lỗi / không tới → 502 `netbird_error`.
"""
import httpx

from app.core import app_settings

from .errors import VpnAppError
from .named_lock import LockBusy, named_lock

TIMEOUT_SECONDS = 10.0
#  Nhóm chung mọi máy nhân viên — setup key gắn sẵn nhóm này, y webvpn (`device_service.EMPLOYEES_GROUP`).
EMPLOYEES_GROUP = "employees"


class NetBirdError(VpnAppError):
    """NetBird trả lỗi hoặc không tới được. `upstream_status` = mã HTTP của NetBird (None nếu không tới)."""

    def __init__(self, message: str, upstream_status: int | None = None):
        super().__init__(502, "netbird_error", message)
        self.upstream_status = upstream_status


def _new_client() -> httpx.Client:
    pat = str(app_settings.get("netbird_pat") or "")
    if not pat:
        raise VpnAppError(503, "netbird_not_configured", "Máy chủ chưa cấu hình NetBird, vui lòng báo quản trị")
    base = str(app_settings.get("netbird_api_base") or "").rstrip("/")
    return httpx.Client(base_url=base, headers={"Authorization": f"Token {pat}"}, timeout=TIMEOUT_SECONDS)


def request(method: str, path: str, json: dict | None = None):
    try:
        with _new_client() as client:
            resp = client.request(method, path, json=json)
            resp.raise_for_status()
            return resp.json() if resp.content else None
    except httpx.HTTPStatusError as exc:
        raise NetBirdError(f"NetBird trả {exc.response.status_code} cho {method} {path}",
                           exc.response.status_code) from exc
    except httpx.HTTPError as exc:
        raise NetBirdError("Không kết nối được NetBird, vui lòng thử lại sau") from exc


# ── Peer ────────────────────────────────────────────────────────────────────

def list_peers() -> list[dict]:
    return request("GET", "/api/peers") or []


def get_peer_or_none(peer_id: str) -> dict | None:
    """None khi peer không còn (máy đã ghi danh lại thì có mã peer MỚI, mã cũ trả 404)."""
    try:
        return request("GET", f"/api/peers/{peer_id}")
    except NetBirdError as exc:
        if exc.upstream_status == 404:
            return None
        raise


def find_peer_by_ip(ip: str) -> dict | None:
    """Peer có IP NetBird trùng `ip` (chấp nhận dạng `100.x.y.z/16`) — app chỉ biết IP, không biết mã peer."""
    wanted = (ip or "").split("/")[0].strip()
    return next((p for p in list_peers() if p.get("ip") == wanted), None)


# ── Nhóm ────────────────────────────────────────────────────────────────────

def get_group(group_id: str) -> dict:
    return request("GET", f"/api/groups/{group_id}") or {}


def get_group_or_none(group_id: str) -> dict | None:
    try:
        return get_group(group_id)
    except NetBirdError as exc:
        if exc.upstream_status == 404:
            return None
        raise


def get_or_create_group(name: str) -> dict:
    found = next((g for g in (request("GET", "/api/groups") or []) if g.get("name") == name), None)
    return found or request("POST", "/api/groups", {"name": name, "peers": []})


def _peer_ids(group: dict) -> list[str]:
    #  Nhóm rỗng NetBird trả `peers: null` chứ không phải [].
    return [p["id"] for p in (group.get("peers") or [])]


def change_group_members(group_id: str, add: set[str] = frozenset(), remove: set[str] = frozenset()) -> bool:
    """Thêm / gỡ peer trong một nhóm. NetBird chỉ có PUT thay CẢ danh sách nên phải GET → sửa → PUT; làm trong khóa có
    tên theo nhóm để hai người nối / ngắt cùng lúc không ghi đè nhau (bản ghi sau làm sống lại peer bản trước vừa gỡ).
    Trả True nếu có ghi. Webvpn còn chạy song song thì vẫn có thể chen — vòng đối soát của việc nền vá chỗ đó."""
    try:
        with named_lock(f"vpn-nb-group:{group_id}", 15):
            group = get_group(group_id)
            ids = _peer_ids(group)
            wanted = [i for i in ids if i not in remove] + [i for i in add if i not in ids and i not in remove]
            if wanted == ids:
                return False
            request("PUT", f"/api/groups/{group_id}", {"name": group["name"], "peers": wanted})
            return True
    except LockBusy as exc:
        raise NetBirdError("Hệ thống đang bận cập nhật quyền mạng, vui lòng thử lại") from exc


def add_peer_to_group(group_id: str, peer_id: str) -> None:
    change_group_members(group_id, add={peer_id})


def remove_peer_from_group(group_id: str, peer_id: str) -> None:
    change_group_members(group_id, remove={peer_id})


# ── Setup key ───────────────────────────────────────────────────────────────

def create_setup_key(name: str, auto_groups: list[str], expires_in: int = 30 * 24 * 3600) -> dict:
    return request("POST", "/api/setup-keys", {"name": name, "type": "reusable", "expires_in": expires_in,
                                               "auto_groups": auto_groups}) or {}


def management_url() -> str:
    return str(app_settings.get("netbird_api_base") or "").rstrip("/")
