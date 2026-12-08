"""duoc-CR-805 — cấp / thu quyền kết nối HÀNG LOẠT (`PUT /api/vpn/access/bulk`, ma trận Quyền kết nối).

Giả webvpn bằng cách thay `httpx.post`. Các ca: gửi đủ cặp người × máy chủ, cặp bị từ chối trả về giá trị cũ và báo tên,
người ngoài phạm vi GHI bị bỏ qua chứ không làm hỏng cả lượt, lô lớn chia theo 100 lệnh, trần đầu vào.
"""
import json

import httpx
import pytest
from pydantic import ValidationError

from app.core.config import settings
from app.core.vpn_codes import VpnSyncState
from app.modules.vpn import command_client
from app.modules.vpn.access_bulk_service import bulk_set_access
from app.modules.vpn.controller import VpnAccessBulk, put_vpn_access_bulk
from app.modules.vpn.model import VpnAccess, VpnRemoteUser, VpnServer


@pytest.fixture
def two_way(monkeypatch):
    for key, value in {"SYNC_WEBVPN_ENABLED": True, "SYNC_WEBVPN_SECRET": "k", "SYNC_WEBVPN_TWO_WAY": True,
                       "SYNC_WEBVPN_API_BASE": "http://webvpn.test"}.items():
        monkeypatch.setattr(settings, key, value, raising=False)


def _answer(monkeypatch, make_result, posts: list):
    def fake_post(url, content, headers, timeout):
        body = json.loads(content)
        posts.append(body["commands"])
        return httpx.Response(200, json={"results": [make_result(c) for c in body["commands"]]})
    monkeypatch.setattr(command_client.httpx, "post", fake_post)


def _applied(c):
    return {"command_id": c["command_id"], "status": "applied", "grant_id": 1000 + len(c["command_id"])}


def _people(db, world, count, company="A"):
    rows = [VpnRemoteUser(remote_id=100 + i, full_name=f"Nguoi {i}", employee_code=f"NV{i:03d}",
                          employee_id=world.emp["a1"], company_id=world.co[company]) for i in range(count)]
    db.add_all(rows)
    db.flush()
    return rows


def _servers(db, count):
    rows = [VpnServer(name=f"MISA {i}", remote_id=200 + i) for i in range(count)]
    db.add_all(rows)
    db.commit()
    return rows


def test_cap_dong_loat_gui_du_moi_cap_va_lan_hai_khong_gui_lai(db, world, two_way, monkeypatch):
    people, servers = _people(db, world, 2), _servers(db, 2)
    posts = []
    _answer(monkeypatch, _applied, posts)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    summary = bulk_set_access(db, actor.user, actor.profile(), remote_user_ids=[p.id for p in people],
                              server_ids=[s.id for s in servers], allowed=True)
    assert (summary["total"], summary["applied"], summary["unchanged"], summary["errors"]) == (4, 4, 0, [])
    assert len(posts) == 1 and {(c["data"]["user_id"], c["data"]["server_id"]) for c in posts[0]} == {
        (u.remote_id, s.remote_id) for u in people for s in servers}
    assert db.query(VpnAccess).filter(VpnAccess.is_allowed.is_(True),
                                      VpnAccess.sync_state == int(VpnSyncState.SYNCED)).count() == 4
    #  Bấm lại cùng lệnh: mọi ô đã đúng và đã khớp → không gửi gì nữa.
    again = bulk_set_access(db, actor.user, actor.profile(), remote_user_ids=[p.id for p in people],
                            server_ids=[s.id for s in servers], allowed=True)
    assert (again["unchanged"], len(posts)) == (4, 1)


def test_cap_bi_tu_choi_thi_tra_ve_gia_tri_cu_va_bao_ten_nguoi_may_chu(db, world, two_way, monkeypatch):
    people, servers = _people(db, world, 2), _servers(db, 1)
    posts = []
    reject_user = people[1].remote_id
    _answer(monkeypatch, lambda c: _applied(c) if c["data"]["user_id"] != reject_user else {
        "command_id": c["command_id"], "status": "rejected", "code": "out_of_scope_grant",
        "message": "Ngoài phạm vi máy chủ"}, posts)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    summary = bulk_set_access(db, actor.user, actor.profile(), remote_user_ids=[p.id for p in people],
                              server_ids=[servers[0].id], allowed=True)
    assert (summary["applied"], summary["rejected"]) == (1, 1)
    assert summary["errors"] == [{"remote_user_id": people[1].id, "server_id": servers[0].id, "person": "Nguoi 1", "employee_code": "NV001", "server": "MISA 0",
                                  "status": "rejected", "code": "out_of_scope_grant",
                                  "message": "Ngoài phạm vi máy chủ"}]
    row = db.query(VpnAccess).filter(VpnAccess.remote_user_id == people[1].id).one()
    assert (row.is_allowed, row.sync_state) == (False, VpnSyncState.PUSH_REJECTED)


def test_nguoi_ngoai_pham_vi_ghi_bi_bo_qua_khong_hong_ca_luot(db, world, two_way, monkeypatch):
    inside = _people(db, world, 1, company="A")
    outside = [VpnRemoteUser(remote_id=900, full_name="Ngoai", employee_id=world.emp["b1"], company_id=world.co["B"])]
    db.add_all(outside)
    db.flush()
    servers = _servers(db, 1)
    posts = []
    _answer(monkeypatch, _applied, posts)
    actor = world.grant("a2", "vpn_access", scope="company", actions=("read", "write"))
    summary = bulk_set_access(db, actor.user, actor.profile(), remote_user_ids=[inside[0].id, outside[0].id],
                              server_ids=[servers[0].id], allowed=True)
    assert (summary["applied"], summary["not_found"]) == (1, 1)
    assert [c["data"]["user_id"] for c in posts[0]] == [inside[0].remote_id]


def test_lo_lon_chia_theo_100_lenh_mot_lan_goi(db, world, two_way, monkeypatch):
    people, servers = _people(db, world, 75), _servers(db, 2)
    posts = []
    _answer(monkeypatch, _applied, posts)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    summary = bulk_set_access(db, actor.user, actor.profile(), remote_user_ids=[p.id for p in people],
                              server_ids=[s.id for s in servers], allowed=True)
    assert summary["applied"] == 150 and [len(p) for p in posts] == [100, 50]


def test_tran_dau_vao_va_mot_chieu(db, world, monkeypatch):
    with pytest.raises(ValidationError):
        VpnAccessBulk(remote_user_ids=list(range(1, 201)), server_ids=[1, 2, 3], allowed=True)   # 600 ô > 500
    with pytest.raises(ValidationError):
        VpnAccessBulk(remote_user_ids=[0], server_ids=[1], allowed=True)
    with pytest.raises(ValidationError):
        VpnAccessBulk(remote_user_ids=[], server_ids=[1], allowed=True)
    assert VpnAccessBulk(remote_user_ids=[3, 3, 4], server_ids=[1], allowed=True).remote_user_ids == [3, 4]
    monkeypatch.setattr(settings, "SYNC_WEBVPN_TWO_WAY", False, raising=False)
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "write"))
    body = VpnAccessBulk(remote_user_ids=[1], server_ids=[1], allowed=True)
    assert put_vpn_access_bulk(body, user=actor.user, db=db).status_code == 409
