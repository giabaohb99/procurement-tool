"""Ghi từ ERP vào bản gương VPN (duoc-CR-805) — gạt công tắc ở ma trận Quyền kết nối.

Webvpn vẫn là bên CHÍNH: ứng dụng VPN của nhân viên đọc quyền bên webvpn, nên gạt ở ERP CHƯA đổi quyền thật cho tới khi
có chiều ERP gửi sang (phase 05). Dòng vừa gạt mang dấu vết chờ đẩy (`sync_state = 2`, `local_rev + 1`,
`local_changed_at`) — lượt nhận từ webvpn sau đó, nếu bên kia không đổi gì, GIỮ bản ERP (bảng luật §2 phase 02); nếu bên
kia cũng đổi thì bản webvpn thắng và sổ đồng bộ ghi xung đột.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.scoping import get_scoped
from app.core.vpn_codes import VpnSyncState

from .model import VpnAccess, VpnRemoteUser, VpnServer

ENTITY = "vpn_access"


class VpnWriteNotFound(LookupError):
    """Người / máy chủ không tồn tại hoặc ngoài phạm vi GHI của người bấm — controller trả 404."""


def _mark_pending(row, now: datetime) -> None:
    row.sync_state = int(VpnSyncState.PENDING_PUSH)
    row.local_rev = int(row.local_rev or 0) + 1
    row.local_changed_at = now


def set_access(db: Session, user, profile: dict, *, remote_user_id: int, server_id: int, allowed: bool) -> VpnAccess:
    """Bật / tắt quyền nối một máy chủ cho một người. Không đổi gì thì trả nguyên dòng, không ghi nhật ký."""
    person = get_scoped(db, VpnRemoteUser, ENTITY, remote_user_id, user, profile, action="write")
    server = db.get(VpnServer, server_id)
    if person is None or server is None or server.is_deleted:
        raise VpnWriteNotFound()

    now = datetime.utcnow()
    row = (db.query(VpnAccess).filter(VpnAccess.remote_user_id == person.id, VpnAccess.server_id == server.id)
           .with_for_update().first())
    if row is None:
        row = VpnAccess(remote_user_id=person.id, server_id=server.id, is_allowed=allowed,
                        employee_id=person.employee_id, company_id=person.company_id,
                        granted_at=now if allowed else None, created_by=user.id, updated_by=user.id)
        _mark_pending(row, now)
        db.add(row)
    else:
        if not row.is_deleted and bool(row.is_allowed) == allowed:
            return row
        row.is_deleted, row.deleted_at, row.deleted_by = False, None, 0
        row.is_allowed = allowed
        if allowed:
            row.granted_at = now
        row.updated_by = user.id
        _mark_pending(row, now)
    db.flush()
    record(db, user.id, ENTITY, row.id, "vpn_access_grant" if allowed else "vpn_access_revoke",
           f"{'Bật' if allowed else 'Tắt'} quyền {server.name} cho {person.full_name} ({person.employee_code}) "
           f"trên ERP, chờ gửi sang webvpn", commit=False)
    db.commit()
    db.refresh(row)
    return row
