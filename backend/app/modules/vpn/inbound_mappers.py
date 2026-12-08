"""Dịch một sự kiện webvpn → cột của bảng gương (duoc-CR-805). Hợp đồng đủ: doc/erp/ke-toan/tai-lieu-ky-thuat/api.md §6.

`data` của sự kiện là NGUYÊN dòng bên webvpn, đặt tên cột như bên đó (`employee_id` = id người dùng webvpn, `status`
là chữ). Mỗi hàm dịch chỉ đọc đúng các khóa nó cần — khóa lạ (kể cả `password_hash` nếu bên kia lỡ gửi) bị bỏ qua.

Luật chung, sai là bản gương hỏng âm thầm:
* Chữ trạng thái lạ → `ValueError` (sự kiện đó LỖI, ghi sổ), KHÔNG rơi về mặc định. Rơi về mặc định là tài khoản tạm
  khóa hiện thành "đang dùng".
* Chuỗi dài quá cột → `ValueError`, không cắt (cắt là âm thầm sai dữ liệu, MySQL thì trả 500).
* NULL và chuỗi rỗng là một (luật 4 của thiết kế): mọi ô chữ về `""`.
* Giờ: chuỗi ISO; có múi giờ thì đổi về UTC rồi bỏ múi — bảng gương giữ giờ UTC như webvpn.
"""
import hashlib
from datetime import datetime, timezone

from app.core import vpn_codes as vc


def text(data: dict, key: str, max_len: int, *, required: bool = False) -> str:
    value = data.get(key)
    if isinstance(value, (dict, list)):
        raise ValueError(f"{key} phải là chữ, không phải đối tượng / mảng")
    value = "" if value is None else str(value).strip()
    if required and not value:
        raise ValueError(f"Thiếu {key}")
    if len(value) > max_len:
        raise ValueError(f"{key} dài {len(value)} ký tự, quá trần {max_len}")
    return value


def integer(data: dict, key: str) -> int | None:
    value = data.get(key)
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise ValueError(f"{key} phải là số")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{key} phải là số") from exc


def boolean(data: dict, key: str, default: bool = False) -> bool:
    value = data.get(key)
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if value in (0, 1):
        return bool(value)
    raise ValueError(f"{key} phải là true / false")


def moment(data: dict, key: str) -> datetime | None:
    value = data.get(key)
    if value in (None, ""):
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{key} không phải giờ ISO: {value!r}") from exc
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def code(by_text: dict, data: dict, key: str, *, required: bool = True) -> int | None:
    raw = data.get(key)
    if raw in (None, "") and not required:
        return None
    value = by_text.get(str(raw or "").strip())
    if value is None:
        raise ValueError(f"Giá trị lạ {key}={raw!r} (nhận: {', '.join(sorted(by_text))})")
    return int(value)


def owner(resolve, data: dict, key: str) -> int:
    """Id cha BẮT BUỘC (người dùng / máy chủ của một quyền, phiên…). Thiếu thì sự kiện lỗi, không chèn dòng mồ côi."""
    remote_id = integer(data, key)
    if not remote_id:
        raise ValueError(f"Thiếu {key}")
    return resolve(remote_id)


# ── Hàm dịch từng loại sự kiện. `refs` dựng id ERP từ id webvpn (tạo dòng tạm nếu cha chưa về). ──

def map_company(data, refs):
    return {"kind": int(vc.VpnOrgKind.COMPANY), "code": text(data, "code", 50), "name": text(data, "name", 255),
            "tax_code": text(data, "tax_code", 20),
            "remote_status": code(vc.REMOTE_ACTIVE_STATUS_BY_TEXT, data, "status")}


def map_department(data, refs):
    return {"kind": int(vc.VpnOrgKind.DEPARTMENT), "code": text(data, "code", 50),
            "name": text(data, "name", 255)}


def _raw_password_hash(data: dict) -> str:
    raw = data.get("password_hash")
    return raw.strip() if isinstance(raw, str) and raw.strip() and len(raw) <= 255 else ""


def password_column(data: dict) -> dict:
    """Mã băm mật khẩu trong sự kiện người dùng → cột ghi xuống (bản MÃ HÓA Fernet). Không có khóa = giữ bản đang có."""
    raw = _raw_password_hash(data)
    if not raw:
        return {}
    from app.core.app_settings import encrypt
    return {"password_hash_enc": encrypt(raw)}


def password_fingerprint(data: dict) -> dict:
    """Cộng vào dấu vân tay nội dung: Fernet ra chuỗi khác nhau mỗi lần nên cột mã hóa nằm ngoài dấu vân tay; dùng
    SHA-256 của mã băm gốc để đổi mật khẩu vẫn được nhận là "có thay đổi"."""
    raw = _raw_password_hash(data)
    return {"password_fp": hashlib.sha256(raw.encode()).hexdigest()} if raw else {}


def map_user(data, refs):
    #  Webvpn lưu `role_id`; bên gửi phải gửi kèm TÊN vai trò ở khóa `role` (khóa dữ liệu bên đó, không đổi theo nhãn).
    return {**password_column(data), "employee_code": text(data, "employee_code", 50), "full_name": text(data, "full_name", 255),
            "email": text(data, "email", 255), "phone": text(data, "phone", 20), "title": text(data, "title", 100),
            "remote_role": code(vc.REMOTE_ROLE_BY_TEXT, data, "role"),
            "remote_status": code(vc.REMOTE_USER_STATUS_BY_TEXT, data, "status")}


def map_server(data, refs):
    return {"name": text(data, "name", 255), "host": text(data, "host", 255), "port": integer(data, "port"),
            "status": code(vc.REMOTE_ACTIVE_STATUS_BY_TEXT, data, "status"),
            "description": text(data, "description", 255),
            "netbird_dst_group_id": text(data, "netbird_dst_group_id", 255),
            "netbird_src_group_id": text(data, "netbird_src_group_id", 255),
            "netbird_policy_id": text(data, "netbird_policy_id", 255),
            "netbird_peer_id": text(data, "netbird_peer_id", 255), "dns_label": text(data, "dns_label", 255)}


def map_server_domain(data, refs):
    return {"server_id": owner(refs.server, data, "server_id"), "name": text(data, "name", 255, required=True),
            "is_primary": boolean(data, "is_primary"), "is_auto": boolean(data, "is_auto"),
            "netbird_zone_id": text(data, "netbird_zone_id", 255),
            "netbird_record_id": text(data, "netbird_record_id", 255)}


def map_access_grant(data, refs):
    return {"remote_user_id": owner(refs.user, data, "employee_id"),
            "server_id": owner(refs.server, data, "server_id"),
            "is_allowed": boolean(data, "allowed", default=True),
            "granted_by_remote_user_id": refs.user(integer(data, "granted_by"), stub=False),
            "granted_at": moment(data, "granted_at")}


def map_device(data, refs):
    return {"remote_user_id": owner(refs.user, data, "employee_id"),
            "netbird_peer_id": text(data, "netbird_peer_id", 255), "device_name": text(data, "device_name", 255),
            "virtual_ip": text(data, "virtual_ip", 45), "last_seen": moment(data, "last_seen")}


def map_session(data, refs):
    return {"remote_user_id": owner(refs.user, data, "employee_id"),
            "server_id": owner(refs.server, data, "server_id"),
            "status": code(vc.REMOTE_SESSION_STATUS_BY_TEXT, data, "status"),
            "connected_at": moment(data, "connected_at"), "disconnected_at": moment(data, "disconnected_at"),
            "last_heartbeat_at": moment(data, "last_heartbeat_at"),
            "duration_seconds": integer(data, "duration_seconds"), "client_ip": text(data, "client_ip", 45),
            "client_virtual_ip": text(data, "client_virtual_ip", 45),
            "server_virtual_ip": text(data, "server_virtual_ip", 45),
            "netbird_peer_id": text(data, "netbird_peer_id", 255), "device_name": text(data, "device_name", 255)}


def map_app_session(data, refs):
    return {"remote_user_id": owner(refs.user, data, "employee_id"), "device_name": text(data, "device_name", 255),
            "client_ip": text(data, "client_ip", 45),
            "status": code(vc.REMOTE_APP_SESSION_STATUS_BY_TEXT, data, "status"),
            "logout_reason": code(vc.REMOTE_LOGOUT_REASON_BY_TEXT, data, "logout_reason", required=False),
            "logged_in_at": moment(data, "logged_in_at"), "logged_out_at": moment(data, "logged_out_at"),
            "last_heartbeat_at": moment(data, "last_heartbeat_at")}


def map_blocked_ip(data, refs):
    return {"ip": text(data, "ip", 45, required=True), "reason": text(data, "reason", 255),
            "blocked_by_remote_user_id": refs.user(integer(data, "blocked_by"), stub=False)}


def map_peer_server_label(data, refs):
    return {"netbird_peer_id": text(data, "netbird_peer_id", 255, required=True),
            "labeled_by_remote_user_id": refs.user(integer(data, "labeled_by"), stub=False)}


#: Cột KHÔNG đưa vào mã băm: đổi mỗi 5 giây mà không phải thay đổi nghiệp vụ (luật 6 của thiết kế).
HASH_EXCLUDED = frozenset({"last_heartbeat_at", "password_hash_enc"})
