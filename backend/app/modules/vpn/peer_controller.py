"""Màn Thiết bị của Kế toán theo đúng trang Thiết bị của webvpn (duoc-CR-805): đọc sống thiết bị NetBird, đổi tên, xóa.

Lỗi chung: 502 `vpn_unavailable` (không gọi được webvpn / NetBird), 409 `vpn_one_way` (đổi tên / xóa khi đồng bộ một
chiều), 422 `vpn_rejected` (webvpn từ chối). Danh sách là của CẢ công ty nên người chỉ có phạm vi của mình bị 403.
"""
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import error, success

from . import peer_service
from .admin_controller import _run
from .command_client import VpnUnavailable
from .overview_service import is_personal_view

router = APIRouter(prefix="/api/vpn", tags=["Kế toán - VPN"])

PEER_ID_MAX = 255


def _forbidden_personal(db: Session, user):
    if is_personal_view(get_perm_profile(db, user)):
        return error("Danh sách thiết bị NetBird chỉ dành cho người quản lý thiết bị", code="forbidden",
                     status_code=403)
    return None


@router.get("/peers")
def get_vpn_peers(user=Depends(require("vpn_device", "read")), db: Session = Depends(get_db)):
    """Danh sách thiết bị NetBird đọc sống từ webvpn: tên, loại (máy chủ / thiết bị), người dùng, IP, trạng thái, OS,
    phiên bản, lần cuối online.

    Quyền `vpn_device.read`; người chỉ có phạm vi của mình → 403. Webvpn / NetBird không trả lời → 502 `vpn_unavailable`.
    """
    if (denied := _forbidden_personal(db, user)) is not None:
        return denied
    try:
        return success(peer_service.list_peers())
    except VpnUnavailable as exc:
        return error(f"Chưa đọc được thiết bị từ webvpn, thử lại sau: {exc}", code="vpn_unavailable", status_code=502)


class PeerRenameBody(BaseModel):
    name: str = Field(min_length=1, max_length=200)


@router.put("/peers/{peer_id}/name")
def put_vpn_peer_name(peer_id: str, body: PeerRenameBody, user=Depends(require("vpn_device", "write")),
                      db: Session = Depends(get_db)):
    """Đổi tên một thiết bị NetBird (lệnh `peer.rename` sang webvpn). Quyền `vpn_device.write`, không cho phạm vi của mình."""
    if (denied := _forbidden_personal(db, user)) is not None:
        return denied
    peer_id, name = peer_id.strip()[:PEER_ID_MAX], body.name.strip()
    return _run(lambda: peer_service.rename_peer(db, user, peer_id, name), "Đã đổi tên thiết bị")


@router.delete("/peers/{peer_id}")
def delete_vpn_peer(peer_id: str, name: str = Query("", max_length=200), user=Depends(require("vpn_device", "delete")),
                    db: Session = Depends(get_db)):
    """Xóa thiết bị khỏi NetBird (lệnh `peer.delete`); máy phải enroll lại mới kết nối được. Quyền `vpn_device.delete`."""
    if (denied := _forbidden_personal(db, user)) is not None:
        return denied
    peer_id = peer_id.strip()[:PEER_ID_MAX]
    return _run(lambda: peer_service.delete_peer(db, user, peer_id, name), "Đã xóa thiết bị")
