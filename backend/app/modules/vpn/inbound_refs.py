"""Tra id ERP từ id webvpn, và xóa dây chuyền — phần dùng chung của cửa nhận webvpn (duoc-CR-805).

Webhook không bảo đảm thứ tự: quyền kết nối của người dùng X có thể tới TRƯỚC sự kiện tạo X. Thay vì từ chối (bên kia
thử lại mãi), ERP dựng một **dòng tạm** chỉ có `remote_id` (mã băm rỗng = chưa thấy dữ liệu), sự kiện của X tới sau thì
điền vào đúng dòng đó. Dòng sổ của sự kiện con mang cờ `vpn_stub_parent` để tra được.

Tra luôn tính cả dòng ĐÃ XÓA MỀM (luật 1 của thiết kế): webvpn hoàn tác xóa thì gửi lại đúng id cũ.
"""
from datetime import datetime

from sqlalchemy import delete, update
from sqlalchemy.orm import Session

from app.core.vpn_codes import VpnLinkKind, VpnOrgKind, VpnSyncState

from .model import (VpnAccess, VpnAppSession, VpnDevice, VpnLink, VpnRemoteOrg, VpnRemoteUser, VpnServer,
                    VpnServerDomain, VpnSession)


class RefResolver:
    """Đổi id webvpn → id ERP trong lúc dịch MỘT sự kiện. `stubbed` = đã phải dựng dòng tạm cho cha."""

    def __init__(self, db: Session):
        self.db = db
        self.stubbed = False

    def _resolve(self, model, remote_id: int | None, stub: bool, **match) -> int:
        if not remote_id:
            return 0
        row = self.db.query(model).filter(model.remote_id == remote_id, *[
            getattr(model, k) == v for k, v in match.items()]).first()
        if row is not None:
            return row.id
        if not stub:
            #  Người đứng tên cấp / chặn chưa về: ghi 0 (không rõ), không dựng dòng tạm cho một cột chỉ để hiển thị.
            return 0
        row = model(remote_id=remote_id, **match)
        self.db.add(row)
        self.db.flush()
        self.stubbed = True
        return row.id

    def user(self, remote_id: int | None, stub: bool = True) -> int:
        return self._resolve(VpnRemoteUser, remote_id, stub)

    def server(self, remote_id: int | None, stub: bool = True) -> int:
        return self._resolve(VpnServer, remote_id, stub)

    def company(self, remote_id: int | None, stub: bool = True) -> int:
        return self._resolve(VpnRemoteOrg, remote_id, stub, kind=int(VpnOrgKind.COMPANY))

    def department(self, remote_id: int | None, stub: bool = True) -> int:
        return self._resolve(VpnRemoteOrg, remote_id, stub, kind=int(VpnOrgKind.DEPARTMENT))


def soft_delete_where(db: Session, model, *conditions) -> int:
    """Xóa mềm hàng loạt theo lệnh của webvpn — dòng đã khớp (bên chính đã quyết), không chờ đẩy gì."""
    result = db.execute(update(model).where(model.is_deleted.is_(False), *conditions).values(
        is_deleted=True, deleted_at=datetime.utcnow(), deleted_by=0, sync_state=int(VpnSyncState.SYNCED)))
    return int(result.rowcount or 0)


def cascade_delete(db: Session, entity: str, local_id: int) -> None:
    """Webvpn xóa bản ghi cha thì bên đó xóa dây chuyền (ON DELETE CASCADE) mà KHÔNG gửi sự kiện cho từng dòng con —
    ERP phải tự làm theo. Phiên do máy ghi nên xóa cứng (luật 6); còn lại xóa mềm."""
    if entity == "user":
        soft_delete_where(db, VpnAccess, VpnAccess.remote_user_id == local_id)
        soft_delete_where(db, VpnDevice, VpnDevice.remote_user_id == local_id)
        soft_delete_where(db, VpnLink, VpnLink.kind == int(VpnLinkKind.USER_ORG), VpnLink.left_id == local_id)
        db.execute(delete(VpnSession).where(VpnSession.remote_user_id == local_id))
        db.execute(delete(VpnAppSession).where(VpnAppSession.remote_user_id == local_id))
    elif entity == "server":
        soft_delete_where(db, VpnAccess, VpnAccess.server_id == local_id)
        soft_delete_where(db, VpnServerDomain, VpnServerDomain.server_id == local_id)
        soft_delete_where(db, VpnLink, VpnLink.kind == int(VpnLinkKind.SERVER_ORG), VpnLink.left_id == local_id)
        db.execute(delete(VpnSession).where(VpnSession.server_id == local_id))
    elif entity in ("company", "department"):
        soft_delete_where(db, VpnLink, VpnLink.kind != int(VpnLinkKind.COMPANY_DEPARTMENT),
                          VpnLink.right_id == local_id)
        soft_delete_where(db, VpnLink, VpnLink.kind == int(VpnLinkKind.COMPANY_DEPARTMENT),
                          (VpnLink.left_id == local_id) | (VpnLink.right_id == local_id))
