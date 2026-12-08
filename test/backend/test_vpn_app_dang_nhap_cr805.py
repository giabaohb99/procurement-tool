"""duoc-CR-805 (08/12/2026) — ERP trả lời app nhân viên VPN, P1: đăng nhập / làm mới / đăng xuất / hồ sơ / máy chủ.

Hợp đồng lấy từ `dego-ketoan/app-go/api.go`. Mỗi ca là một cách app hỏng ÂM THẦM nếu lệch: lỗi bọc phong bì ERP (app chỉ
còn hiện "Lỗi máy chủ (401)"), cookie làm mới sai đường (app bắt đăng nhập lại mỗi lần mở), token ERP dùng lẫn được,
đăng xuất mà token cũ vẫn chạy, người ngoài danh sách thử đăng nhập được khi webvpn còn là nguồn chính.
"""
import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from app.core.app_settings import encrypt
from app.core.config import settings
from app.core.database import get_db
from app.core.vpn_codes import VpnActiveStatus, VpnUserStatus
from app.main import app
from app.modules.vpn.model import VpnAccess, VpnBlockedIp, VpnRemoteUser, VpnServer, VpnServerDomain
from app.modules.vpn_app import tokens

PASSWORD = "MatKhau@123"


@pytest.fixture
def client(db, monkeypatch):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "primary", raising=False)
    monkeypatch.setattr(settings, "VPN_APP_PILOT_CODES", "", raising=False)
    app.dependency_overrides[get_db] = lambda: db
    from app.core.limiter import limiter
    limiter.reset()   # trần 10 lần đăng nhập / phút tính chung mọi bài trong cùng tiến trình
    #  App gọi qua HTTPS (cookie `secure`) — TestClient phải đi https mới giữ lại cookie.
    with TestClient(app, base_url="https://apivpn.test") as c:
        yield c
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def person(db):
    user = VpnRemoteUser(remote_id=48, employee_code="NV048", full_name="Thảo Thơ", email="Tho@Dego.vn",
                         remote_status=int(VpnUserStatus.ACTIVE),
                         password_hash_enc=encrypt(PasswordHasher().hash(PASSWORD)))
    db.add(user)
    db.commit()
    return user


def login(client, identifier="NV048", password=PASSWORD):
    return client.post("/auth/login", json={"identifier": identifier, "password": password})


def assert_webvpn_error(resp, status, error):
    #  App đọc `error` + `message` ở CẤP NGOÀI CÙNG — phong bì {success, error:{...}} của ERP làm hỏng câu báo.
    assert resp.status_code == status, resp.text
    body = resp.json()
    assert body["error"] == error and body["message"] and body["status_code"] == status and "success" not in body


def test_cau_dao_tat_va_ngoai_danh_sach_thu_thi_503(client, person, monkeypatch):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "off", raising=False)
    assert_webvpn_error(login(client), 503, "vpn_app_disabled")
    monkeypatch.setattr(settings, "VPN_APP_MODE", "pilot", raising=False)
    monkeypatch.setattr(settings, "VPN_APP_PILOT_CODES", "NSU265, nv999", raising=False)
    assert_webvpn_error(login(client), 503, "vpn_app_disabled")
    monkeypatch.setattr(settings, "VPN_APP_PILOT_CODES", "NSU265; nv048", raising=False)
    assert login(client).status_code == 200


def test_dang_nhap_bang_ma_nv_hoac_email_tra_token_va_cookie_dung_duong(client, person):
    for identifier in ("NV048", "tho@dego.vn"):
        resp = login(client, identifier)
        assert resp.status_code == 200, resp.text
        assert resp.json()["access_token"] and resp.json()["token_type"] == "bearer"
        cookie = resp.headers["set-cookie"].lower()
        #  App ghim cookie ở `/auth` tính từ gốc tên miền (`cookieURL`) — sai đường là mất phiên mỗi lần mở app.
        assert "refresh_token=" in cookie and "path=/auth" in cookie and "httponly" in cookie and "secure" in cookie


def test_sai_mat_khau_khong_co_tai_khoan_tai_khoan_khoa_thi_401(client, person, db):
    assert_webvpn_error(login(client, password="sai"), 401, "unauthorized")
    assert_webvpn_error(login(client, identifier="khong-co"), 401, "unauthorized")
    #  Cùng một câu cho hai ca — không lộ tài khoản nào tồn tại.
    assert login(client, password="sai").json()["message"] == login(client, identifier="x").json()["message"]
    person.remote_status = int(VpnUserStatus.SUSPENDED)
    db.commit()
    assert_webvpn_error(login(client), 401, "unauthorized")


def test_chua_dong_bo_ma_bam_thi_khong_dang_nhap_duoc(client, person, db):
    person.password_hash_enc = ""
    db.commit()
    assert_webvpn_error(login(client), 401, "unauthorized")


def test_ip_bi_chan_thi_403_ip_blocked(client, person, db):
    db.add(VpnBlockedIp(remote_id=1, ip="testclient"))
    db.commit()
    assert_webvpn_error(login(client), 403, "ip_blocked")


def test_lam_moi_xoay_cookie_dang_xuat_thu_hoi_moi_token(client, person):
    access = login(client).json()["access_token"]
    refreshed = client.post("/auth/refresh")
    assert refreshed.status_code == 200 and refreshed.json()["access_token"]
    assert "refresh_token=" in refreshed.headers["set-cookie"]
    out = client.post("/auth/logout", headers={"Authorization": f"Bearer {access}"})
    assert out.status_code == 200 and out.json() == {"ok": True}
    #  Đăng xuất là thu hồi thật: cả token truy cập cũ lẫn cookie làm mới cũ đều 401.
    assert_webvpn_error(client.get("/users/me", headers={"Authorization": f"Bearer {access}"}), 401, "unauthorized")
    client.cookies.set("refresh_token", tokens.issue_pair(person.id, 0)[1], domain="apivpn.test", path="/auth")
    assert_webvpn_error(client.post("/auth/refresh"), 401, "unauthorized")


def test_token_cua_erp_hoac_token_lam_moi_khong_dung_thay_token_truy_cap(client, person):
    from app.core.auth import create_access_token
    erp_token = create_access_token(person.id)
    assert_webvpn_error(client.get("/users/me", headers={"Authorization": f"Bearer {erp_token}"}), 401, "unauthorized")
    refresh_token = tokens.issue_pair(person.id, 0)[1]
    assert_webvpn_error(client.get("/users/me", headers={"Authorization": f"Bearer {refresh_token}"}), 401,
                        "unauthorized")


def test_ho_so_va_may_chu_dung_khuon_webvpn(client, person, db):
    s1 = VpnServer(remote_id=16, name="MISA 1433", host="100.85.220.34", port=1433, status=int(VpnActiveStatus.ACTIVE))
    s2 = VpnServer(remote_id=17, name="MISA 1444", host="100.85.220.34", port=1444, status=int(VpnActiveStatus.ACTIVE))
    s3 = VpnServer(remote_id=19, name="MISA 1455", host="100.85.220.34", port=1455, status=int(VpnActiveStatus.ACTIVE))
    db.add_all([s1, s2, s3])
    db.flush()
    db.add_all([
        VpnAccess(remote_id=1, remote_user_id=person.id, server_id=s1.id, is_allowed=True),
        VpnAccess(remote_id=2, remote_user_id=person.id, server_id=s2.id, is_allowed=False),   # đã thu quyền
        VpnAccess(remote_id=3, remote_user_id=person.id, server_id=s3.id, is_allowed=True),
        VpnServerDomain(remote_id=1, server_id=s1.id, name="netviet.vpn.degoholding.vn", is_primary=False),
        VpnServerDomain(remote_id=2, server_id=s1.id, name="misa-1433.vpn.degoholding.vn", is_primary=True),
    ])
    db.commit()
    headers = {"Authorization": f"Bearer {login(client).json()['access_token']}"}
    me = client.get("/users/me", headers=headers).json()
    assert {k: me[k] for k in ("id", "employee_code", "full_name", "email", "status")} == {
        "id": person.id, "employee_code": "NV048", "full_name": "Thảo Thơ", "email": "Tho@Dego.vn", "status": "active"}
    servers = client.get("/users/me/servers", headers=headers).json()
    assert [s["name"] for s in servers] == ["MISA 1433", "MISA 1455"]
    first = servers[0]
    #  `dns_name` = tên miền CHÍNH (app sao chép chính tên này); máy chưa có tên miền thì None → app dùng host.
    assert (first["id"], first["host"], first["port"], first["dns_name"]) == (
        s1.id, "100.85.220.34", 1433, "misa-1433.vpn.degoholding.vn")
    assert servers[1]["dns_name"] is None
