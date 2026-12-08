"""duoc-CR-805 (08/12/2026) — ERP trả lời app nhân viên VPN, P5: Quên mật khẩu (OTP qua email) + máy chủ cập nhật app.

Ca chặn là các lỗ đã từng có ở webvpn: đặt lại mật khẩu khi CHƯA nhập đúng OTP (biết email là chiếm được tài khoản),
OTP lộ trong phản hồi, dò OTP không giới hạn, mật khẩu đổi rồi mà máy cũ vẫn chạy. Phần cập nhật: CI phát hành bằng khóa
rỗng được, số phiên bản có `../` thành đường ghi tệp, app hỏi cập nhật nhận phong bì ERP thay vì 204.
"""
import hashlib
import re

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from app.core import app_settings, storage
from app.core import vpn_codes as vc
from app.core.app_settings import encrypt
from app.core.config import settings
from app.core.database import get_db
from app.main import app
from app.modules.notification.model import EmailLog
from app.modules.vpn.model import VpnRemoteUser
from app.modules.vpn_app import password_reset_mailer, passwords

PASSWORD = "MatKhau@123"
NEW_PASSWORD = "MatKhauMoi@456"


@pytest.fixture
def sent(monkeypatch):
    """Thư bị chặn lại ở đây thay vì đi SMTP — đọc được mã OTP như người dùng đọc hòm thư."""
    box = []

    def fake_queue(db, background_tasks, event, to_email, subject, body):
        db.add(EmailLog(event=event, to_email=to_email, subject=subject, status="pending", created_by=0))
        db.commit()
        box.append({"event": event, "to": to_email, "body": body})
    monkeypatch.setattr(password_reset_mailer, "_queue", fake_queue)
    return box


@pytest.fixture
def client(db, monkeypatch, sent):
    monkeypatch.setattr(settings, "VPN_APP_MODE", "primary", raising=False)
    app.dependency_overrides[get_db] = lambda: db
    from app.core.limiter import limiter
    limiter.reset()
    with TestClient(app, base_url="https://apivpn.test") as c:
        yield c
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def person(db):
    user = VpnRemoteUser(remote_id=48, employee_code="NV048", full_name="Thảo Thơ", email="duocm.169@gmail.com",
                         remote_status=int(vc.VpnUserStatus.ACTIVE),
                         password_hash_enc=encrypt(PasswordHasher().hash(PASSWORD)))
    db.add(user)
    db.commit()
    return user


def start(client, identifier="NV048"):
    return client.post("/auth/forgot-password/verify", json={"identifier": identifier})


def otp_of(mail) -> str:
    return re.search(r">(\d{6})<", mail["body"]).group(1)


def test_ba_buoc_doi_mat_khau_va_thu_hoi_moi_may(client, person, sent, db):
    old_access = client.post("/auth/login", json={"identifier": "NV048", "password": PASSWORD}).json()["access_token"]
    resp = start(client)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["masked_email"] == "du****69@gmail.com" and body["expires_in_minutes"] == 10
    otp = otp_of(sent[0])
    #  OTP CHỈ đi qua thư — không nằm trong phản hồi.
    assert otp not in resp.text and sent[0]["event"] == "vpn_password_otp"
    ok = client.post("/auth/forgot-password/verify-otp", json={"reset_token": body["reset_token"], "otp": otp})
    assert ok.json() == {"ok": True}
    done = client.post("/auth/forgot-password/reset", json={"reset_token": body["reset_token"],
                                                           "new_password": NEW_PASSWORD})
    assert done.json() == {"ok": True}
    db.refresh(person)
    assert passwords.verify(NEW_PASSWORD, person.password_hash_enc)
    assert sent[-1]["event"] == "vpn_password_changed"
    #  Máy đang đăng nhập bằng mật khẩu cũ bị đăng xuất; mật khẩu cũ hết dùng được.
    assert client.get("/users/me", headers={"Authorization": f"Bearer {old_access}"}).status_code == 401
    assert client.post("/auth/login", json={"identifier": "NV048", "password": PASSWORD}).status_code == 401
    assert client.post("/auth/login", json={"identifier": "NV048", "password": NEW_PASSWORD}).status_code == 200
    #  Phiên đặt lại dùng đúng một lần.
    again = client.post("/auth/forgot-password/reset", json={"reset_token": body["reset_token"],
                                                            "new_password": "KhacNua@789"})
    assert again.status_code == 400


def test_chua_nhap_otp_thi_khong_doi_duoc_mat_khau(client, person, db):
    token = start(client).json()["reset_token"]
    resp = client.post("/auth/forgot-password/reset", json={"reset_token": token, "new_password": NEW_PASSWORD})
    assert resp.status_code == 400 and resp.json()["error"] == "bad_request"
    db.refresh(person)
    assert passwords.verify(PASSWORD, person.password_hash_enc)


def test_sai_otp_nam_lan_thi_huy_phien(client, person, sent):
    token = start(client).json()["reset_token"]
    wrong = "000000" if otp_of(sent[0]) != "000000" else "111111"
    for left in (4, 3, 2, 1):
        resp = client.post("/auth/forgot-password/verify-otp", json={"reset_token": token, "otp": wrong})
        assert resp.status_code == 400 and f"còn {left} lần" in resp.json()["message"]
    assert client.post("/auth/forgot-password/verify-otp",
                       json={"reset_token": token, "otp": wrong}).status_code == 429
    #  Phiên đã hủy: nhập đúng mã cũng không mở lại được.
    assert client.post("/auth/forgot-password/verify-otp",
                       json={"reset_token": token, "otp": otp_of(sent[0])}).status_code == 400


def test_khong_thay_tai_khoan_404_qua_tran_429_otp_sai_khuon_422(client, person):
    resp = start(client, "khong-co-ai")
    assert resp.status_code == 404 and resp.json()["error"] == "not_found" and "success" not in resp.json()
    for _ in range(3):
        assert start(client).status_code == 200
    assert start(client).status_code == 429   # quá 3 lượt / giờ / người
    bad = client.post("/auth/forgot-password/verify-otp", json={"reset_token": "x", "otp": "12ab"})
    #  Lỗi khuôn dữ liệu cũng phải theo khuôn webvpn — app chỉ đọc `error` + `message` ở cấp ngoài.
    assert bad.status_code == 422 and bad.json()["error"] == "validation_error" and bad.json()["message"]


# ── Máy chủ cập nhật ────────────────────────────────────────────────────────

@pytest.fixture
def bucket(monkeypatch):
    files: dict[str, bytes] = {}

    def upload(fileobj, key, content_type=""):
        files[key] = fileobj.read()
        return key

    def download(key):
        if key not in files:
            raise FileNotFoundError(key)
        return files[key]
    monkeypatch.setattr(storage, "upload_fileobj", upload)
    monkeypatch.setattr(storage, "download_bytes", download)
    monkeypatch.setattr(storage, "presigned_url", lambda key, expires=600, download_name="": f"https://r2.test/{key}")
    real_get = app_settings.get
    monkeypatch.setattr(app_settings, "get",
                        lambda key: "khoa-phat-hanh" if key == "vpn_app_release_token" else real_get(key))
    return files


def publish(client, version="1.5.0", data=b"MZ-exe", token="khoa-phat-hanh", sha=None, path="/app-updates"):
    return client.post(path, headers={"X-Release-Token": token},
                       data={"version": version, "sha256": sha or hashlib.sha256(data).hexdigest(), "notes": "Sửa lỗi"},
                       files={"file": ("app.exe", data, "application/octet-stream")})


def test_phat_hanh_roi_app_hoi_cap_nhat(client, bucket):
    assert client.get("/app-updates/latest?current=1.4.0").status_code == 204   # chưa phát hành gì
    resp = publish(client)
    assert resp.status_code == 201 and resp.json()["size"] == len(b"MZ-exe")
    latest = client.get("/app-updates/latest?current=1.4.9", headers={"X-Forwarded-Proto": "https"})
    assert latest.status_code == 200
    assert latest.json() == {"version": "1.5.0", "notes": "Sửa lỗi", "sha256": hashlib.sha256(b"MZ-exe").hexdigest(),
                             "url": "https://apivpn.test/app-updates/download/1.5.0"}
    assert client.get("/app-updates/latest?current=v1.5.0").status_code == 204
    dl = client.get("/app-updates/download/1.5.0", follow_redirects=False)
    assert dl.status_code == 307 and dl.headers["location"].endswith("/vpn-app/DegoKetoan-1.5.0.exe")
    assert client.get("/app-updates/download/1.4.0", follow_redirects=False).status_code == 404


def test_phat_hanh_sai_khoa_sai_ma_bam_sai_so_phien_ban(client, bucket):
    assert publish(client, token="sai").status_code == 403
    assert publish(client, sha="0" * 64).status_code == 400
    assert publish(client, version="../../etc").status_code == 422
    assert bucket == {}
    installer = publish(client, version="1.5.0", data=b"setup", path="/app-install")
    assert installer.status_code == 201
    dl = client.get("/app-install/download", follow_redirects=False)
    assert dl.status_code == 307 and dl.headers["location"].endswith("/vpn-app/DegoKetoanSetup-1.5.0.exe")
