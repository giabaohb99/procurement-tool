"""duoc-CR-805 (08/12/2026) — ERP trả lời app nhân viên VPN, P2-P4: ghi danh máy, nối / ngắt máy chủ, phiên mở app.

NetBird giả trong bộ nhớ thay ở đúng tầng `netbird_client.request`, nên phần GET-sửa-PUT của nhóm cũng được kiểm. Mỗi ca
là một cách hỏng thật: nối xong mà peer không vào nhóm nguồn (không vào được MISA), ngắt / mất tín hiệu mà peer còn
trong nhóm (đường hầm vẫn sống), ghi danh nhầm máy chủ làm máy nhân viên, phiên gương của webvpn bị ERP đóng nhầm.
"""
from datetime import timedelta

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from app.core import vpn_codes as vc
from app.core.app_settings import encrypt
from app.core.config import settings
from app.core.database import get_db
from app.main import app
from app.modules.vpn.model import VpnAccess, VpnAppSession, VpnDevice, VpnRemoteUser, VpnServer, VpnSession
from app.modules.vpn_app import netbird_client, session_service, session_sweeper
from app.modules.vpn_app.time_utils import utcnow

PASSWORD = "MatKhau@123"
REAL_REQUEST = netbird_client.request
SRC_GROUP = "grp-access-16"


class FakeNetBird:
    """NetBird tối giản: peer, nhóm (PUT thay cả danh sách), setup key."""

    def __init__(self):
        self.peers = {"peer-nv": {"id": "peer-nv", "ip": "100.71.0.8", "groups": [{"name": "employees"}]},
                      "peer-misa": {"id": "peer-misa", "ip": "100.71.0.2", "groups": [{"name": "srv-16-misa-1433"}]}}
        self.groups = {SRC_GROUP: {"id": SRC_GROUP, "name": "access-srv-16-misa-1433", "peers": None},
                       "grp-emp": {"id": "grp-emp", "name": "employees", "peers": [{"id": "peer-nv"}]}}
        self.keys = []
        self.fail_put = False

    def members(self, group_id):
        return [p["id"] for p in (self.groups[group_id]["peers"] or [])]

    def request(self, method, path, json=None):
        parts = path.strip("/").split("/")   # ["api", "peers", "<id>"]
        kind, ident = parts[1], (parts[2] if len(parts) > 2 else None)
        store = self.peers if kind == "peers" else self.groups
        if method == "GET" and ident is None:
            return list(store.values())
        if method == "GET":
            if ident not in store:
                raise netbird_client.NetBirdError("404", 404)
            return store[ident]
        if method == "PUT" and kind == "groups":
            if self.fail_put:
                raise netbird_client.NetBirdError("NetBird sập", 500)
            self.groups[ident] = {"id": ident, "name": json["name"], "peers": [{"id": i} for i in json["peers"]]}
            return self.groups[ident]
        if method == "POST" and kind == "setup-keys":
            self.keys.append(json)
            return {"id": "k1", "key": "SETUP-KEY", "name": json["name"], "expires": "2027-01-07T00:00:00Z"}
        raise AssertionError(f"Không ngờ gọi {method} {path}")


@pytest.fixture
def netbird(monkeypatch):
    fake = FakeNetBird()
    monkeypatch.setattr(netbird_client, "request", fake.request)
    monkeypatch.setattr(session_service, "REVOKE_BACKOFF_SECONDS", 0)
    return fake


@pytest.fixture
def client(db, monkeypatch, netbird):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "primary", raising=False)
    app.dependency_overrides[get_db] = lambda: db
    from app.core.limiter import limiter
    limiter.reset()
    with TestClient(app, base_url="https://apivpn.test") as c:
        yield c
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def world(db):
    user = VpnRemoteUser(remote_id=48, employee_code="NV048", full_name="Thảo Thơ", email="tho@dego.vn",
                         employee_id=7, company_id=3, remote_status=int(vc.VpnUserStatus.ACTIVE),
                         password_hash_enc=encrypt(PasswordHasher().hash(PASSWORD)))
    server = VpnServer(remote_id=16, name="MISA 1433", host="100.85.220.34", port=1433,
                       status=int(vc.VpnActiveStatus.ACTIVE), netbird_src_group_id=SRC_GROUP,
                       netbird_peer_id="peer-misa")
    db.add_all([user, server])
    db.flush()
    db.add(VpnAccess(remote_id=1, remote_user_id=user.id, server_id=server.id, is_allowed=True))
    db.commit()
    return user, server


@pytest.fixture
def headers(client, world):
    token = client.post("/auth/login", json={"identifier": "NV048", "password": PASSWORD}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def register(client, headers, ip="100.71.0.8"):
    return client.post("/devices/register", json={"netbird_ip": ip, "device_name": "DEGO-KT01"}, headers=headers)


def test_cap_setup_key_vao_nhom_employees(client, headers, netbird, world):
    resp = client.post("/devices/setup-key", headers=headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["key"] == "SETUP-KEY" and body["management_url"] == "https://netbird.degoholding.vn"
    assert netbird.keys[0]["auto_groups"] == ["grp-emp"] and netbird.keys[0]["type"] == "reusable"


def test_ghi_danh_may_theo_ip_va_chan_may_chu(client, headers, world, db):
    resp = register(client, headers)
    assert resp.status_code == 201, resp.text
    assert {k: resp.json()[k] for k in ("employee_id", "netbird_peer_id", "virtual_ip", "device_name")} == {
        "employee_id": world[0].id, "netbird_peer_id": "peer-nv", "virtual_ip": "100.71.0.8",
        "device_name": "DEGO-KT01"}
    device = db.query(VpnDevice).one()
    assert (device.employee_id, device.company_id, device.remote_id) == (7, 3, None)
    #  Máy MISA (nằm trong `srv-16-…`) không được ghi danh làm máy nhân viên.
    bad = register(client, headers, ip="100.71.0.2")
    assert bad.status_code == 400 and "máy chủ hệ thống" in bad.json()["message"]
    #  app-go nhận ra "peer đã bị xóa" qua đúng tiền tố này để tự ghi danh lại.
    gone = register(client, headers, ip="100.71.9.9")
    assert gone.status_code == 400 and gone.json()["message"].startswith("Không tìm thấy peer")


def test_noi_them_peer_vao_nhom_nguon_ngat_thi_go(client, headers, netbird, db):
    register(client, headers)
    resp = client.post("/sessions/connect", json={"server_id": db.query(VpnServer).one().id}, headers=headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert (body["status"], body["virtual_ip"], body["port"]) == ("active", "100.71.0.2", 1433)
    assert body["connected_at"].endswith("Z")
    assert netbird.members(SRC_GROUP) == ["peer-nv"]
    beat = client.post(f"/sessions/{body['id']}/heartbeat", headers=headers)
    assert beat.status_code == 200 and beat.json()["status"] == "active"
    #  Đang nối và còn nhịp → 409, không mở phiên thứ hai.
    assert client.post("/sessions/connect", json={"server_id": body["server_id"]}, headers=headers).status_code == 409
    out = client.post(f"/sessions/{body['id']}/disconnect", headers=headers)
    assert out.status_code == 200 and out.json()["status"] == "ended"
    assert netbird.members(SRC_GROUP) == []
    #  Phiên đã đóng: nhịp vẫn 200 kèm trạng thái để app tự cập nhật màn.
    assert client.post(f"/sessions/{body['id']}/heartbeat", headers=headers).json()["status"] == "ended"


def test_khong_co_quyen_hoac_chua_ghi_danh_may(client, headers, db, world):
    server = world[1]
    resp = client.post("/sessions/connect", json={"server_id": server.id}, headers=headers)
    assert resp.status_code == 400 and resp.json()["error"] == "bad_request"   # chưa ghi danh máy
    db.query(VpnAccess).update({"is_allowed": False})
    db.commit()
    resp = client.post("/sessions/connect", json={"server_id": server.id}, headers=headers)
    assert resp.status_code == 403 and resp.json()["error"] == "forbidden"


def test_viec_nen_dong_phien_mat_tin_hieu_va_go_quyen(client, headers, netbird, db):
    register(client, headers)
    sid = client.post("/sessions/connect", json={"server_id": db.query(VpnServer).one().id}, headers=headers).json()["id"]
    app_sid = client.post("/app-sessions", json={"device_name": "DEGO-KT01"}, headers=headers).json()["id"]
    #  Phiên gương của webvpn (remote_id có giá trị) im lâu cũng KHÔNG được ERP đóng — đó là việc của webvpn.
    mirror = VpnSession(remote_id=900, remote_user_id=1, server_id=1, status=int(vc.VpnSessionStatus.ACTIVE),
                        connected_at=utcnow() - timedelta(hours=1), last_heartbeat_at=utcnow() - timedelta(hours=1),
                        netbird_peer_id="peer-x")
    db.add(mirror)
    old = utcnow() - timedelta(seconds=45)
    db.query(VpnSession).filter(VpnSession.id == sid).update({"last_heartbeat_at": old})
    db.query(VpnAppSession).filter(VpnAppSession.id == app_sid).update({"last_heartbeat_at": old})
    db.commit()
    from app.modules.vpn_app import app_session_service
    assert session_sweeper.end_expired_sessions(db) == 1 and app_session_service.reap_stale(db) == 1
    assert netbird.members(SRC_GROUP) == []
    db.refresh(mirror)
    assert mirror.status == int(vc.VpnSessionStatus.ACTIVE)
    app_row = db.get(VpnAppSession, app_sid)
    assert (app_row.status, app_row.logout_reason) == (int(vc.VpnAppSessionStatus.LOST),
                                                       int(vc.VpnLogoutReason.LOST_CONNECTION))


def test_go_quyen_hut_thi_bao_that(client, headers, netbird, db):
    register(client, headers)
    sid = client.post("/sessions/connect", json={"server_id": db.query(VpnServer).one().id}, headers=headers).json()["id"]
    netbird.fail_put = True
    row = db.get(VpnSession, sid)
    #  Phiên vẫn đóng (không kẹt "đang nối"), nhưng hàm phải trả False để màn quản trị cảnh báo đường hầm còn sống.
    assert session_service.end_session(db, row, vc.VpnSessionStatus.KILLED) is False
    assert row.status == int(vc.VpnSessionStatus.KILLED)
    assert netbird.members(SRC_GROUP) == ["peer-nv"]   # đường hầm còn sống
    #  NetBird hồi lại: vòng đối soát của việc nền gỡ nốt peer mà phiên đã đóng.
    netbird.fail_put = False
    assert session_sweeper.reconcile_groups(db) == 1
    assert netbird.members(SRC_GROUP) == []


def test_bi_thu_quyen_luc_dang_noi_thi_cat_ngay(client, headers, netbird, db):
    register(client, headers)
    sid = client.post("/sessions/connect", json={"server_id": db.query(VpnServer).one().id}, headers=headers).json()["id"]
    #  Webvpn thu quyền chỉ cắt phiên CỦA NÓ; bản gương đổi `is_allowed` — nhịp kế tiếp phải cắt phiên ERP.
    db.query(VpnAccess).update({"is_allowed": False})
    db.commit()
    beat = client.post(f"/sessions/{sid}/heartbeat", headers=headers)
    assert beat.status_code == 200 and beat.json()["status"] == "killed"
    assert netbird.members(SRC_GROUP) == []


def test_viec_nen_cat_phien_het_quyen_khi_app_khong_gui_nhip(client, headers, netbird, db, world):
    register(client, headers)
    client.post("/sessions/connect", json={"server_id": world[1].id}, headers=headers)
    world[1].status = int(vc.VpnActiveStatus.INACTIVE)   # máy chủ bị ngừng trong lúc đang nối
    db.commit()
    assert session_sweeper.end_expired_sessions(db) == 1
    assert netbird.members(SRC_GROUP) == []


def test_webvpn_xoa_nguoi_dung_khong_lam_mat_dau_peer(client, headers, netbird, db, world):
    from app.modules.vpn.inbound_refs import cascade_delete
    register(client, headers)
    sid = client.post("/sessions/connect", json={"server_id": world[1].id}, headers=headers).json()["id"]
    cascade_delete(db, "user", world[0].id)
    db.commit()
    #  Phiên ERP không bị xóa cứng theo dây chuyền — chỉ đóng, để đối soát còn biết peer nào cần gỡ.
    assert db.get(VpnSession, sid).status == int(vc.VpnSessionStatus.KILLED)
    assert session_sweeper.reconcile_groups(db) == 1
    assert netbird.members(SRC_GROUP) == []


def test_doi_soat_khong_go_peer_dang_noi_qua_webvpn(client, headers, netbird, db, world):
    register(client, headers)
    sid = client.post("/sessions/connect", json={"server_id": world[1].id}, headers=headers).json()["id"]
    client.post(f"/sessions/{sid}/disconnect", headers=headers)
    #  Cùng máy đó đang nối qua webvpn (phiên gương đang mở) — webvpn đã thêm peer vào nhóm, ERP không được gỡ.
    netbird.groups[SRC_GROUP]["peers"] = [{"id": "peer-nv"}]
    db.add(VpnSession(remote_id=901, remote_user_id=world[0].id, server_id=world[1].id, netbird_peer_id="peer-nv",
                      status=int(vc.VpnSessionStatus.ACTIVE), connected_at=utcnow(), last_heartbeat_at=utcnow()))
    db.commit()
    assert session_sweeper.reconcile_groups(db) == 0
    assert netbird.members(SRC_GROUP) == ["peer-nv"]


def test_phien_app_mo_nhip_dong_va_khong_dung_phien_nguoi_khac(client, headers, db):
    resp = client.post("/app-sessions", json={"device_name": "DEGO-KT01"}, headers=headers)
    assert resp.status_code == 201 and resp.json()["status"] == "active"
    sid = resp.json()["id"]
    assert client.post(f"/app-sessions/{sid}/heartbeat", headers=headers).json() == {"id": sid, "status": "active"}
    end = client.post(f"/app-sessions/{sid}/end", json={"reason": "app_exit"}, headers=headers)
    assert end.json()["status"] == "ended"
    assert db.get(VpnAppSession, sid).logout_reason == int(vc.VpnLogoutReason.APP_EXIT)
    other = VpnAppSession(remote_user_id=999, status=int(vc.VpnAppSessionStatus.ACTIVE), logged_in_at=utcnow())
    db.add(other)
    db.commit()
    resp = client.post(f"/app-sessions/{other.id}/heartbeat", headers=headers)
    assert resp.status_code == 403 and resp.json()["error"] == "forbidden"


def test_thieu_khoa_netbird_thi_503(client, headers, monkeypatch):
    from app.core import app_settings
    real_get = app_settings.get
    monkeypatch.setattr(netbird_client, "request", REAL_REQUEST)   # bỏ NetBird giả, đi đúng đường gọi thật
    monkeypatch.setattr(app_settings, "get", lambda key: "" if key == "netbird_pat" else real_get(key))
    resp = client.post("/devices/setup-key", headers=headers)
    assert resp.status_code == 503 and resp.json()["error"] == "netbird_not_configured"
