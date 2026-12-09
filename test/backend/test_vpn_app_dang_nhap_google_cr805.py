"""duoc-CR-805 (09/12/2026) — app nhân viên VPN đăng nhập bằng Google (anh Được: "đăng nhập bằng google như bên erp").

Google giả ở đúng hai chỗ gọi mạng (`httpx.post` đổi mã, `verify_id_token` kiểm chữ ký). Ca chặn: email chưa có tài
khoản VPN mà vẫn vào được (không được tự tạo), email chưa xác minh, chuyển hướng không phải loopback (mã rơi ra máy lạ),
chưa cấu hình mà app vẫn hiện nút, người ngoài danh sách thử.
"""
import pytest
from fastapi.testclient import TestClient

from app.core import app_settings
from app.core import vpn_codes as vc
from app.core.config import settings
from app.core.database import get_db
from app.main import app
from app.modules.employee.model import Employee
from app.modules.vpn.model import VpnRemoteUser
from app.modules.vpn_app import google_login_service

BODY = {"code": "4/abc", "code_verifier": "v" * 43, "redirect_uri": "http://127.0.0.1:53682/callback"}


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code, self._payload, self.text = status_code, payload, str(payload)

    def json(self):
        return self._payload


@pytest.fixture
def google(monkeypatch):
    state = {"email": "tho@dego.vn", "verified": True, "exchange_status": 200, "calls": []}

    def fake_post(url, timeout, data):
        state["calls"].append(data)
        return FakeResponse(state["exchange_status"], {"id_token": "jwt"} if state["exchange_status"] == 200 else {})
    monkeypatch.setattr(google_login_service.httpx, "post", fake_post)
    monkeypatch.setattr(google_login_service, "verify_id_token",
                        lambda token: {"email": state["email"], "email_verified": state["verified"]})
    real_get = app_settings.get
    values = {"vpn_app_google_client_id": "123.apps.googleusercontent.com", "vpn_app_google_client_secret": "bi-mat"}
    monkeypatch.setattr(app_settings, "get", lambda key: values[key] if key in values else real_get(key))
    state["values"] = values
    return state


@pytest.fixture
def client(db, monkeypatch, google):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "primary", raising=False)
    app.dependency_overrides[get_db] = lambda: db
    from app.core.limiter import limiter
    limiter.reset()
    with TestClient(app, base_url="https://apivpn.test") as c:
        yield c
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def person(db):
    user = VpnRemoteUser(remote_id=48, employee_code="NV048", full_name="Thảo Thơ", email="Tho@Dego.vn",
                         remote_status=int(vc.VpnUserStatus.ACTIVE))
    db.add(user)
    db.commit()
    return user


def test_cau_hinh_tra_client_id_chua_cau_hinh_thi_404(client, google):
    assert client.get("/auth/google/config").json() == {"client_id": "123.apps.googleusercontent.com"}
    google["values"]["vpn_app_google_client_secret"] = ""
    resp = client.get("/auth/google/config")
    #  404 đúng khuôn webvpn → app ẩn nút Google (máy chủ webvpn không có đường này cũng trả 404).
    assert resp.status_code == 404 and resp.json()["error"] == "google_not_configured"


def test_dang_nhap_google_cap_token_va_cookie(client, person, google):
    resp = client.post("/auth/google", json=BODY)
    assert resp.status_code == 200, resp.text
    assert resp.json()["access_token"] and "path=/auth" in resp.headers["set-cookie"].lower()
    #  Khóa bí mật do ERP gửi sang Google, app không cầm; PKCE được chuyển nguyên.
    sent = google["calls"][0]
    assert sent["client_secret"] == "bi-mat" and sent["code_verifier"] == BODY["code_verifier"]
    me = client.get("/users/me", headers={"Authorization": f"Bearer {resp.json()['access_token']}"})
    assert me.json()["employee_code"] == "NV048"


def test_khop_qua_email_cong_viec_cua_nhan_su_erp(client, db, google):
    emp = Employee(code="NSU265", full_name="Trần Minh Được", email="duoc@degoholding.vn")
    db.add(emp)
    db.flush()
    db.add(VpnRemoteUser(remote_id=7, employee_code="NSU265", full_name="Được", email="khac@gmail.com",
                         employee_id=emp.id, remote_status=int(vc.VpnUserStatus.ACTIVE)))
    db.commit()
    google["email"] = "Duoc@DegoHolding.vn"
    assert client.post("/auth/google", json=BODY).status_code == 200


def test_tu_choi_email_chua_cap_chua_xac_minh_tai_khoan_khoa(client, person, google, db):
    google["email"] = "nguoi-la@gmail.com"
    resp = client.post("/auth/google", json=BODY)
    assert resp.status_code == 401 and "chưa được cấp tài khoản VPN" in resp.json()["message"]
    assert db.query(VpnRemoteUser).count() == 1   # không tự tạo tài khoản
    google["email"], google["verified"] = "tho@dego.vn", False
    assert client.post("/auth/google", json=BODY).status_code == 401
    google["verified"] = True
    person.remote_status = int(vc.VpnUserStatus.SUSPENDED)
    db.commit()
    assert client.post("/auth/google", json=BODY).status_code == 401


def test_chuyen_huong_khong_phai_loopback_va_ma_het_han(client, person, google):
    bad = client.post("/auth/google", json={**BODY, "redirect_uri": "https://ke-gian.com/callback"})
    assert bad.status_code == 400 and not google["calls"]   # không gửi mã đi đâu cả
    google["exchange_status"] = 400
    resp = client.post("/auth/google", json=BODY)
    assert resp.status_code == 401 and resp.json()["error"] == "unauthorized"


def test_ngoai_danh_sach_thu_thi_503(client, person, monkeypatch):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "pilot", raising=False)
    monkeypatch.setattr(settings, "VPN_APP_PILOT_CODES", "NSU265", raising=False)
    resp = client.post("/auth/google", json=BODY)
    assert resp.status_code == 503 and resp.json()["error"] == "vpn_app_disabled"
