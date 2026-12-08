"""duoc-CR-805 — thao tác quản trị VPN trên ERP gửi lệnh sang webvpn (`vpn/admin_service.py`, `outbound_push.py`).

Giả câu trả lời của webvpn bằng cách thay `httpx.post`. Mỗi ca là một cách sai âm thầm: gửi nhầm id ERP thay vì id
webvpn, ngắt được phiên ngoài phạm vi, webvpn từ chối mà ERP báo thành công, ô quyền bị từ chối vẫn hiện "đang bật".
"""
import json
from datetime import datetime

import httpx
import pytest

from app.core.config import settings
from app.core.vpn_codes import VpnOrgKind, VpnSessionStatus, VpnSyncState
from app.modules.vpn import admin_service, command_client, outbound_push
from app.modules.vpn.command_client import VpnOneWay, VpnRejected, VpnUnavailable
from app.modules.vpn.model import (VpnAccess, VpnRemoteOrg, VpnRemoteUser, VpnServer, VpnServerDomain,
                                   VpnSession)
from app.modules.vpn.write_service import VpnWriteNotFound


@pytest.fixture
def two_way(monkeypatch):
    for key, value in {"SYNC_WEBVPN_ENABLED": True, "SYNC_WEBVPN_SECRET": "k", "SYNC_WEBVPN_TWO_WAY": True,
                       "SYNC_WEBVPN_API_BASE": "http://webvpn.test"}.items():
        monkeypatch.setattr(settings, key, value, raising=False)


def _answer(monkeypatch, make_result, sent: list | None = None):
    def fake_post(url, content, headers, timeout):
        body = json.loads(content)
        if sent is not None:
            sent.extend(body["commands"])
        return httpx.Response(200, json={"results": [make_result(c) for c in body["commands"]]})
    monkeypatch.setattr(command_client.httpx, "post", fake_post)


def _applied(extra=None):
    return lambda c: {"command_id": c["command_id"], "status": "applied", **(extra or {})}


def _session(db, world, key="a1"):
    u = VpnRemoteUser(remote_id=7, full_name=key, employee_id=world.emp[key], company_id=world.co["B" if key == "b1" else "A"])
    db.add(u)
    db.flush()
    s = VpnSession(remote_id=501, remote_user_id=u.id, employee_id=u.employee_id, company_id=u.company_id, server_id=1,
                   status=int(VpnSessionStatus.ACTIVE), connected_at=datetime.utcnow())
    db.add(s)
    db.commit()
    return s


def test_ngat_phien_gui_id_webvpn(db, world, two_way, monkeypatch):
    s = _session(db, world)
    sent = []
    _answer(monkeypatch, _applied({"session_id": 501}), sent)
    actor = world.grant("a2", "vpn_session", scope="all", actions=("read", "write"))
    admin_service.kill_session(db, actor.user, actor.profile(), s.id)
    assert sent == [{"command_id": sent[0]["command_id"], "type": "session.kill", "data": {"session_id": 501}}]


def test_ngat_phien_ngoai_pham_vi_ghi_thi_khong_gui(db, world, two_way, monkeypatch):
    s = _session(db, world, key="b1")
    _answer(monkeypatch, lambda c: pytest.fail("không được gửi"))
    actor = world.grant("a2", "vpn_session", scope="company", actions=("read", "write"))
    with pytest.raises(VpnWriteNotFound):
        admin_service.kill_session(db, actor.user, actor.profile(), s.id)


def test_webvpn_tu_choi_thi_bao_ly_do_khong_bao_thanh_cong(db, world, two_way, monkeypatch):
    s = _session(db, world)
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "rejected", "message": "Phiên đã kết thúc",
                                    "code": "conflict"})
    actor = world.grant("a2", "vpn_session", scope="all", actions=("read", "write"))
    with pytest.raises(VpnRejected) as caught:
        admin_service.kill_session(db, actor.user, actor.profile(), s.id)
    assert (caught.value.message, caught.value.code) == ("Phiên đã kết thúc", "conflict")


def test_loi_mang_va_mot_chieu(db, world, two_way, monkeypatch):
    def boom(*a, **k):
        raise httpx.ConnectError("không tới")
    monkeypatch.setattr(command_client.httpx, "post", boom)
    with pytest.raises(VpnUnavailable):
        admin_service.block_ip(db, world.grant("a2", "vpn_session").user, "1.2.3.4", "")
    monkeypatch.setattr(settings, "SYNC_WEBVPN_TWO_WAY", False, raising=False)
    with pytest.raises(VpnOneWay):
        admin_service.block_ip(db, world.grant("a2", "vpn_session").user, "1.2.3.4", "")


def test_tao_may_chu_doi_id_pham_vi_sang_id_webvpn(db, world, two_way, monkeypatch):
    co = VpnRemoteOrg(kind=int(VpnOrgKind.COMPANY), remote_id=31, name="DEGO")
    dept = VpnRemoteOrg(kind=int(VpnOrgKind.DEPARTMENT), remote_id=42, name="Kế toán")
    db.add_all([co, dept])
    db.commit()
    sent = []
    _answer(monkeypatch, _applied({"server_id": 9}), sent)
    user = world.grant("a2", "vpn_server").user
    admin_service.create_server(db, user, {"name": "MISA", "host": "10.0.0.5", "port": 1433, "description": "",
                                           "company_ids": [co.id], "department_ids": [dept.id]})
    assert sent[0]["data"]["company_ids"] == [31] and sent[0]["data"]["department_ids"] == [42]
    #  Chọn nhầm phòng ban vào ô công ty (hoặc id không có) thì chặn, không lặng lẽ bỏ phạm vi đó đi.
    with pytest.raises(VpnWriteNotFound):
        admin_service.create_server(db, user, {"name": "X", "host": "h", "company_ids": [dept.id]})


def test_ngung_may_chu_gui_chu_inactive_va_ten_mien_phai_cua_dung_may(db, world, two_way, monkeypatch):
    a, b = VpnServer(name="A", remote_id=1), VpnServer(name="B", remote_id=2)
    db.add_all([a, b])
    db.flush()
    dom = VpnServerDomain(server_id=b.id, remote_id=70, name="b.dego.local")
    db.add(dom)
    db.commit()
    sent = []
    _answer(monkeypatch, _applied(), sent)
    user = world.grant("a2", "vpn_server").user
    admin_service.update_server(db, user, a.id, {"status": 2})
    assert sent[0]["data"] == {"server_id": 1, "status": "inactive"}
    with pytest.raises(VpnWriteNotFound):
        admin_service.detach_domain(db, user, a.id, dom.id)   # tên miền của máy B, gửi kèm id máy A


def test_o_quyen_bi_tu_choi_ngoai_pham_vi_thi_tra_ve_gia_tri_cu(db, two_way, monkeypatch):
    user, server = VpnRemoteUser(remote_id=3, full_name="Ba"), VpnServer(name="MISA", remote_id=16)
    db.add_all([user, server])
    db.flush()
    row = VpnAccess(remote_user_id=user.id, server_id=server.id, is_allowed=True,
                    sync_state=int(VpnSyncState.PENDING_PUSH), local_rev=1)
    db.add(row)
    db.commit()
    sent = []
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "rejected",
                                    "message": "Ngoài phạm vi máy chủ", "code": "out_of_scope_grant"}, sent)
    stats = outbound_push.push_pending(db, only_row_id=row.id)
    db.refresh(row)
    assert stats["rows"][row.id]["code"] == "out_of_scope_grant"
    assert (row.is_allowed, row.sync_state) == (False, VpnSyncState.PUSH_REJECTED)
    assert "allow_out_of_scope" not in sent[0]["data"]
    #  Gạt lại kèm xác nhận ngoài phạm vi: lệnh mang cờ.
    row.is_allowed, row.sync_state, row.local_rev = True, int(VpnSyncState.PENDING_PUSH), 2
    db.commit()
    _answer(monkeypatch, _applied({"grant_id": 5}), sent)
    outbound_push.push_pending(db, only_row_id=row.id, allow_out_of_scope=True)
    db.refresh(row)
    assert sent[-1]["data"]["allow_out_of_scope"] is True and row.sync_state == VpnSyncState.SYNCED


def test_nhan_vien_pham_vi_cua_minh_khong_xem_duoc_ip_bi_chan_ca_cong_ty(db, world):
    from app.modules.vpn.admin_controller import get_vpn_blocked_ips
    own = world.grant("a1", "vpn_session", scope="own")
    assert get_vpn_blocked_ips(user=own.user, db=db).status_code == 403
    boss = world.grant("a2", "vpn_session", scope="company")
    assert get_vpn_blocked_ips(user=boss.user, db=db).status_code == 200


# ── Màn Thiết bị đọc sống NetBird qua webvpn (theo trang Thiết bị webvpn) ──────

def test_thiet_bi_doc_song_ky_hmac_va_chi_giu_cot_cua_trang_thiet_bi(db, world, two_way, monkeypatch):
    from app.modules.vpn import peer_service
    from app.modules.vpn.peer_controller import get_vpn_peers
    seen = {}

    def fake_get(url, headers, timeout):
        seen.update(url=url, headers=headers)
        return httpx.Response(200, json={"peers": [
            {"id": "p1", "name": "DegoMarketing", "ip": "100.85.27.15", "connected": False, "os": "Windows 11",
             "version": "0.74.7", "is_server": False, "groups": [{"name": "srv-1"}], "secret": "x"},
            {"name": "khong co id"},
        ]})
    monkeypatch.setattr(peer_service.httpx, "get", fake_get)
    boss = world.grant("a2", "vpn_device", scope="company")
    resp = get_vpn_peers(user=boss.user, db=db)
    data = json.loads(resp.body)["data"]
    rows = data["items"]
    assert seen["url"] == "http://webvpn.test/erp-sync/peers" and seen["headers"]["X-Sync-Source"] == "erp"
    assert data["live"] is True and data["captured_at"]
    assert len(rows) == 1 and rows[0]["name"] == "DegoMarketing" and rows[0]["is_server"] is False
    assert "groups" not in rows[0] and "secret" not in rows[0]


def test_thiet_bi_nhan_vien_pham_vi_cua_minh_bi_403_va_webvpn_hong_van_200_khong_co_ban_chup(db, world, two_way,
                                                                                          monkeypatch):
    from app.modules.vpn import peer_service
    from app.modules.vpn.peer_controller import get_vpn_peers
    monkeypatch.setattr(peer_service.httpx, "get", lambda *a, **k: pytest.fail("không được gọi webvpn"))
    own = world.grant("a1", "vpn_device", scope="own")
    assert get_vpn_peers(user=own.user, db=db).status_code == 403

    def boom(*a, **k):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(peer_service.httpx, "get", boom)
    boss = world.grant("a2", "vpn_device", scope="company")
    resp = get_vpn_peers(user=boss.user, db=db)
    #  08/12: không còn 502 — màn đọc ảnh chụp; chưa chụp lần nào thì rỗng kèm lý do.
    data = json.loads(resp.body)["data"]
    assert resp.status_code == 200 and data["live"] is False and data["items"] == [] and "down" in data["error"]


def test_doi_ten_va_xoa_thiet_bi_gui_lenh_peer(db, world, two_way, monkeypatch):
    from app.modules.vpn import peer_service
    sent = []
    _answer(monkeypatch, _applied({"peer_id": "p1"}), sent)
    actor = world.grant("a2", "vpn_device", scope="all", actions=("read", "write", "delete"))
    peer_service.rename_peer(db, actor.user, "p1", "May ke toan")
    peer_service.delete_peer(db, actor.user, "p1", "May ke toan")
    assert [(c["type"], c["data"]) for c in sent] == [
        ("peer.rename", {"peer_id": "p1", "name": "May ke toan"}), ("peer.delete", {"peer_id": "p1"})]


def test_trang_chi_tiet_may_chu_gui_thiet_bi_va_go_het_cong_ty(db, world, two_way, monkeypatch):
    from app.modules.vpn.admin_controller import ServerUpdateBody
    server = VpnServer(name="MISA", remote_id=5)
    db.add(server)
    db.commit()
    sent = []
    _answer(monkeypatch, _applied(), sent)
    user = world.grant("a2", "vpn_server").user
    body = ServerUpdateBody(netbird_peer_id="peer-abc", host="100.85.220.34", company_ids=[])
    admin_service.update_server(db, user, server.id, body.model_dump(exclude_unset=True))
    assert sent[0]["data"] == {"server_id": 5, "netbird_peer_id": "peer-abc", "host": "100.85.220.34",
                               "company_ids": []}
    with pytest.raises(ValueError):
        ServerUpdateBody(netbird_peer_id="x" * 256)
