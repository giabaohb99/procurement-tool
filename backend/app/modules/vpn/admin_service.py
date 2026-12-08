"""Thao tác quản trị VPN trên ERP (đồng bộ HAI CHIỀU, duoc-CR-805): ngắt phiên, máy chủ, tên miền, chặn IP.

Mỗi thao tác gửi NGAY một lệnh sang webvpn (`command_client.send_command`) và chờ kết quả — webvpn chạy đúng service của
nó (NetBird, luật phạm vi, tự cấp quyền mặc định khi đổi phạm vi máy chủ) rồi bắn sự kiện về cửa nhận, nên bản gương ERP
đổi theo sau vài giây. ERP KHÔNG tự sửa bản gương ở đây: sửa tay rồi webvpn trả về khác là hai bên lệch.

Id nhận vào là id BẢN GƯƠNG của ERP; đổi sang id webvpn (`remote_id`) trước khi gửi. Dòng chưa có `remote_id` (chưa từng
đồng bộ) → `VpnWriteNotFound`. Nhật ký nghiệp vụ ghi sau khi webvpn đã áp.
"""
from sqlalchemy.orm import Session

from app.core import vpn_codes as vc
from app.core.audit import record
from app.core.scoping import get_scoped
from app.modules.sync_log.constants import SyncAction

from .command_client import send_command
from .model import VpnBlockedIp, VpnRemoteOrg, VpnServer, VpnServerDomain, VpnSession
from .read_service import utc_text
from .write_service import VpnWriteNotFound

STATUS_TEXT = {int(vc.VpnActiveStatus.ACTIVE): "active", int(vc.VpnActiveStatus.INACTIVE): "inactive"}


def _live(db: Session, model, row_id: int):
    """Dòng bản gương còn sống và đã có id webvpn, không thì `VpnWriteNotFound`."""
    row = db.get(model, row_id)
    if row is None or getattr(row, "is_deleted", False) or not row.remote_id:
        raise VpnWriteNotFound()
    return row


def _org_remote_ids(db: Session, ids: list[int], kind: vc.VpnOrgKind) -> list[int]:
    """Id công ty / phòng ban bản gương → id webvpn. Thiếu một cái là lỗi (đừng lặng lẽ bỏ phạm vi người dùng chọn)."""
    if not ids:
        return []
    rows = db.query(VpnRemoteOrg).filter(VpnRemoteOrg.id.in_(set(ids)), VpnRemoteOrg.kind == int(kind),
                                         VpnRemoteOrg.is_deleted.is_(False), VpnRemoteOrg.remote_id.isnot(None)).all()
    if len(rows) != len(set(ids)):
        raise VpnWriteNotFound()
    return sorted(r.remote_id for r in rows)


# ── Đọc phục vụ biểu mẫu ────────────────────────────────────────────────────

def list_orgs(db: Session) -> dict:
    """Công ty / phòng ban bên webvpn (bản gương) cho ô chọn phạm vi máy chủ."""
    rows = (db.query(VpnRemoteOrg).filter(VpnRemoteOrg.is_deleted.is_(False), VpnRemoteOrg.remote_id.isnot(None))
            .order_by(VpnRemoteOrg.name, VpnRemoteOrg.id).all())
    pick = [{"id": r.id, "name": r.name, "code": r.code} for r in rows]
    return {"companies": [p for p, r in zip(pick, rows) if r.kind == int(vc.VpnOrgKind.COMPANY)],
            "departments": [p for p, r in zip(pick, rows) if r.kind == int(vc.VpnOrgKind.DEPARTMENT)]}


def list_blocked_ips(db: Session) -> list[dict]:
    rows = (db.query(VpnBlockedIp).filter(VpnBlockedIp.is_deleted.is_(False))
            .order_by(VpnBlockedIp.id.desc()).all())
    return [{"id": r.id, "ip": r.ip, "reason": r.reason, "blocked_at": utc_text(r.remote_updated_at or r.created_at)}
            for r in rows]


# ── Phiên kết nối ───────────────────────────────────────────────────────────

class VpnRevokePending(Exception):
    """Phiên ERP đã đóng nhưng NetBird chưa gỡ được peer — đường hầm có thể còn sống tới lượt đối soát kế tiếp."""


def kill_session(db: Session, user, profile: dict, session_id: int) -> None:
    """Ngắt một phiên đang nối (webvpn gỡ quyền NetBird của phiên đó). Phạm vi GHI của `vpn_session`."""
    row = get_scoped(db, VpnSession, "vpn_session", session_id, user, profile, action="write")
    if row is None:
        raise VpnWriteNotFound()
    if not row.remote_id:
        #  Phiên do ERP mở (app nhân viên trỏ về ERP): ERP tự gỡ peer khỏi nhóm NetBird, không qua webvpn.
        if row.status != int(vc.VpnSessionStatus.ACTIVE):
            raise VpnWriteNotFound()
        from app.modules.vpn_app.session_service import end_session
        revoked = end_session(db, row, vc.VpnSessionStatus.KILLED)
        record(db, user.id, "vpn_session", row.id, "vpn_session_kill",
               f"Ngắt phiên kết nối #{row.id} (phiên ERP)" + ("" if revoked else " — gỡ quyền NetBird hụt"))
        if not revoked:
            raise VpnRevokePending()
        return
    send_command(db, command_type="session.kill", data={"session_id": row.remote_id}, entity="session",
                 local_id=row.id, remote_id=row.remote_id)
    record(db, user.id, "vpn_session", row.id, "vpn_session_kill", f"Ngắt phiên kết nối #{row.remote_id} từ ERP")


# ── Chặn IP ─────────────────────────────────────────────────────────────────

def block_ip(db: Session, user, ip: str, reason: str) -> None:
    result = send_command(db, command_type="blocked_ip.block", data={"ip": ip, "reason": reason},
                          entity="blocked_ip", action=int(SyncAction.CREATE))
    record(db, user.id, "vpn_session", int(result.get("block_id") or 0), "vpn_ip_block",
           f"Chặn IP {ip}" + (f": {reason}" if reason else ""))


def unblock_ip(db: Session, user, block_id: int) -> None:
    row = _live(db, VpnBlockedIp, block_id)
    send_command(db, command_type="blocked_ip.unblock", data={"block_id": row.remote_id}, entity="blocked_ip",
                 local_id=row.id, remote_id=row.remote_id, action=int(SyncAction.DELETE))
    record(db, user.id, "vpn_session", row.id, "vpn_ip_unblock", f"Bỏ chặn IP {row.ip}")


# ── Máy chủ + tên miền ──────────────────────────────────────────────────────

def _server_data(db: Session, fields: dict) -> dict:
    """Trường biểu mẫu ERP → dữ liệu lệnh webvpn (đổi id phạm vi, đổi mã trạng thái sang chữ của webvpn)."""
    data = {k: v for k, v in fields.items() if k in ("name", "host", "port", "description", "netbird_peer_id")}
    if "company_ids" in fields:
        data["company_ids"] = _org_remote_ids(db, fields["company_ids"], vc.VpnOrgKind.COMPANY)
    if "department_ids" in fields:
        data["department_ids"] = _org_remote_ids(db, fields["department_ids"], vc.VpnOrgKind.DEPARTMENT)
    if "status" in fields:
        data["status"] = STATUS_TEXT[int(fields["status"])]
    return data


def create_server(db: Session, user, fields: dict) -> None:
    send_command(db, command_type="server.create", data=_server_data(db, fields), entity="server",
                 action=int(SyncAction.CREATE))
    record(db, user.id, "vpn_server", 0, "create", f"Thêm máy chủ kế toán {fields.get('name')} từ ERP")


def update_server(db: Session, user, server_id: int, fields: dict) -> None:
    row = _live(db, VpnServer, server_id)
    send_command(db, command_type="server.update", data={"server_id": row.remote_id, **_server_data(db, fields)},
                 entity="server", local_id=row.id, remote_id=row.remote_id)
    record(db, user.id, "vpn_server", row.id, "update", f"Sửa máy chủ kế toán {row.name} từ ERP")


def delete_server(db: Session, user, server_id: int) -> None:
    row = _live(db, VpnServer, server_id)
    send_command(db, command_type="server.delete", data={"server_id": row.remote_id}, entity="server",
                 local_id=row.id, remote_id=row.remote_id, action=int(SyncAction.DELETE))
    record(db, user.id, "vpn_server", row.id, "delete", f"Xóa máy chủ kế toán {row.name} từ ERP")


def _domain_of(db: Session, server: VpnServer, domain_id: int) -> VpnServerDomain:
    domain = _live(db, VpnServerDomain, domain_id)
    if domain.server_id != server.id:
        raise VpnWriteNotFound()
    return domain


def attach_domain(db: Session, user, server_id: int, label: str) -> None:
    server = _live(db, VpnServer, server_id)
    send_command(db, command_type="server_domain.attach", data={"server_id": server.remote_id, "label": label},
                 entity="server_domain", action=int(SyncAction.CREATE))
    record(db, user.id, "vpn_server", server.id, "vpn_domain_attach", f"Thêm tên miền {label} cho {server.name}")


def set_primary_domain(db: Session, user, server_id: int, domain_id: int) -> None:
    server = _live(db, VpnServer, server_id)
    domain = _domain_of(db, server, domain_id)
    send_command(db, command_type="server_domain.set_primary",
                 data={"server_id": server.remote_id, "domain_id": domain.remote_id}, entity="server_domain",
                 local_id=domain.id, remote_id=domain.remote_id)
    record(db, user.id, "vpn_server", server.id, "vpn_domain_primary",
           f"Đặt {domain.name} làm tên miền chính của {server.name}")


def detach_domain(db: Session, user, server_id: int, domain_id: int) -> None:
    server = _live(db, VpnServer, server_id)
    domain = _domain_of(db, server, domain_id)
    send_command(db, command_type="server_domain.detach",
                 data={"server_id": server.remote_id, "domain_id": domain.remote_id}, entity="server_domain",
                 local_id=domain.id, remote_id=domain.remote_id, action=int(SyncAction.DELETE))
    record(db, user.id, "vpn_server", server.id, "vpn_domain_detach", f"Gỡ tên miền {domain.name} khỏi {server.name}")
