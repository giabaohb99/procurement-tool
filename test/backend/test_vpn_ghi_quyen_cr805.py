"""duoc-CR-805 — gạt công tắc quyền kết nối trên ERP (`vpn/write_service.set_access`).

Ghi vào ERP + đánh dấu chờ gửi sang webvpn. Webvpn vẫn là bên chính: lượt nhận sau đó mà bên kia không đổi gì thì GIỮ bản
ERP; bên kia cũng đổi thì bản webvpn thắng. Người ngoài phạm vi GHI không gạt được.
"""
from datetime import datetime

import pytest

from app.core.vpn_codes import VpnSyncState
from app.modules.audit.model import AuditLog
from app.modules.vpn.inbound_service import apply_event
from app.modules.vpn.model import VpnAccess, VpnRemoteUser, VpnServer
from app.modules.vpn.write_service import VpnWriteNotFound, set_access


def _seed(db, world):
    server = VpnServer(name="MISA 1433", host="h", remote_id=16)
    db.add(server)
    users = {}
    for i, key in enumerate(("a1", "b1"), start=1):
        u = VpnRemoteUser(remote_id=i, full_name=f"Người {key}", employee_code=key.upper(),
                          employee_id=world.emp[key], company_id=world.co["B" if key == "b1" else "A"])
        db.add(u)
        users[key] = u
    db.commit()
    return server, users


def test_bat_quyen_moi_tao_dong_cho_gui_va_ghi_nhat_ky(db, world):
    server, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="company", actions=("read", "write"))
    row = set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=True)
    assert row.is_allowed and row.remote_id is None
    assert (row.sync_state, row.local_rev) == (VpnSyncState.PENDING_PUSH, 1)
    assert row.employee_id == world.emp["a1"]
    assert db.query(AuditLog).filter(AuditLog.action == "vpn_access_grant").count() == 1


def test_tat_roi_gat_trung_thi_khong_ghi_them(db, world):
    server, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=True)
    row = set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=False)
    assert row.is_allowed is False and row.local_rev == 2
    again = set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=False)
    assert again.local_rev == 2
    assert db.query(AuditLog).filter(AuditLog.entity == "vpn_access").count() == 2


def test_nguoi_ngoai_pham_vi_ghi_khong_gat_duoc(db, world):
    server, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="company", actions=("read", "write"))
    with pytest.raises(VpnWriteNotFound):
        set_access(db, actor.user, actor.profile(), remote_user_id=users["b1"].id, server_id=server.id, allowed=True)
    assert db.query(VpnAccess).count() == 0


def test_chi_co_quyen_doc_thi_khong_gat_duoc(db, world):
    server, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read",))
    with pytest.raises(VpnWriteNotFound):
        set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=True)


def test_webvpn_gui_lai_ban_khong_doi_thi_giu_o_vua_gat_tren_erp(db, world):
    server, users = _seed(db, world)
    grant = {"employee_id": 1, "server_id": 16, "allowed": True}
    apply_event(db, "access_grant", "upsert", 50, grant, datetime(2026, 12, 7, 1, 0))
    db.commit()
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    set_access(db, actor.user, actor.profile(), remote_user_id=users["a1"].id, server_id=server.id, allowed=False)
    apply_event(db, "access_grant", "upsert", 50, grant, datetime(2026, 12, 7, 2, 0))   # webvpn chưa đổi gì
    db.commit()
    row = db.query(VpnAccess).one()
    assert (row.is_allowed, row.sync_state) == (False, VpnSyncState.PENDING_PUSH)
