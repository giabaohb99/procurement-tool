"""`/devices/setup-key` + `/devices/register` của app nhân viên — y `services/device_service.py` của webvpn.

Máy nhân viên ghi danh NetBird bằng setup key (tự vào nhóm `employees`), rồi báo IP NetBird của nó để ERP tra ra mã peer
và ghi vào `tab_vpn_device`. `/sessions/connect` dùng đúng dòng này để biết thêm peer nào vào nhóm của máy chủ.
"""
import re

from sqlalchemy.orm import Session

from app.modules.vpn.model import VpnDevice, VpnRemoteUser

from . import netbird_client as nb
from .errors import VpnAppError
from .time_utils import utc_iso

#  Nhóm đích của máy chủ (`srv-<id>-...`) — peer nằm trong nhóm này là MÁY CHỦ, không được ghi danh làm máy nhân viên.
_SERVER_GROUP = re.compile(r"^srv-(\d+)(?:-.*)?$")
#  app-go (`peerStale`) nhận ra ca "peer đã bị xóa" qua đúng TIỀN TỐ câu này để tự ghi danh lại — không được đổi chữ.
PEER_NOT_FOUND = ("Không tìm thấy peer khớp máy này — kiểm tra thành phần mạng đã kết nối và đang online chưa.")
SERVER_PEER = ("Máy này đang được cấu hình làm máy chủ hệ thống, không thể đăng ký làm thiết bị nhân viên. "
               "Vui lòng liên hệ Phòng Công nghệ (DX Team) để được hỗ trợ.")


def bad_request(message: str) -> VpnAppError:
    return VpnAppError(400, "bad_request", message)


def issue_setup_key(user: VpnRemoteUser) -> dict:
    """Setup key dùng lại được (một người nhiều máy), hạn 30 ngày, tự vào nhóm `employees`; kèm địa chỉ NetBird để app
    chạy `netbird up --management-url`."""
    group = nb.get_or_create_group(nb.EMPLOYEES_GROUP)
    key = nb.create_setup_key(name=f"employee-{user.id}", auto_groups=[group["id"]])
    return {"id": str(key.get("id") or ""), "key": str(key.get("key") or ""), "name": str(key.get("name") or ""),
            "expires": key.get("expires"), "management_url": nb.management_url()}


def _reject_server_peer(peer: dict) -> None:
    for group in peer.get("groups") or []:
        if _SERVER_GROUP.match(str(group.get("name") or "")):
            raise bad_request(SERVER_PEER)


def register(db: Session, user: VpnRemoteUser, *, peer_id: str | None, netbird_ip: str | None,
             device_name: str | None) -> VpnDevice:
    """Gắn peer NetBird với người đang đăng nhập. Peer đã có dòng (máy đổi chủ / ghi danh lại) thì trỏ về người này
    và làm mới IP — y webvpn."""
    if peer_id:
        peer = nb.get_peer_or_none(peer_id)
        if peer is None:
            raise bad_request(PEER_NOT_FOUND)
    else:
        if not netbird_ip:
            raise bad_request("Cần netbird_peer_id hoặc netbird_ip")
        peer = nb.find_peer_by_ip(netbird_ip)
        if peer is None:
            raise bad_request(PEER_NOT_FOUND)
        peer_id = str(peer["id"])
    _reject_server_peer(peer)
    device = (db.query(VpnDevice)
              .filter(VpnDevice.netbird_peer_id == peer_id, VpnDevice.is_deleted.is_(False))
              .order_by(VpnDevice.id.desc()).first())
    if device is None:
        device = VpnDevice(netbird_peer_id=peer_id)
        db.add(device)
    device.remote_user_id = user.id
    device.employee_id = user.employee_id or 0
    device.company_id = user.company_id or 0
    device.device_name = (device_name or "")[:255]
    device.virtual_ip = str(peer.get("ip") or "")[:45]
    db.commit()
    db.refresh(device)
    return device


def active_device(db: Session, user: VpnRemoteUser) -> VpnDevice | None:
    """Máy dùng khi nối: dòng ghi danh MỚI NHẤT còn mã peer — y `get_active_for_employee` của webvpn."""
    return (db.query(VpnDevice)
            .filter(VpnDevice.remote_user_id == user.id, VpnDevice.netbird_peer_id != "",
                    VpnDevice.is_deleted.is_(False))
            .order_by(VpnDevice.id.desc()).first())


def to_out(device: VpnDevice) -> dict:
    return {"id": device.id, "employee_id": device.remote_user_id, "netbird_peer_id": device.netbird_peer_id or None,
            "device_name": device.device_name or None, "virtual_ip": device.virtual_ip or None,
            "last_seen": utc_iso(device.last_seen)}
