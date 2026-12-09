"""Đăng nhập app nhân viên VPN bằng Google — cùng ý "Đăng nhập bằng Google" của ERP, theo luồng app máy bàn của Google.

App mở trình duyệt hệ thống tới trang đăng nhập Google (OAuth client loại "Desktop app", chuyển hướng về
`http://127.0.0.1:<cổng>` app tự nghe, kèm PKCE), nhận `code` rồi gửi lên đây cùng `code_verifier`. ERP đổi `code` lấy
`id_token` bằng khóa bí mật của client (khóa chỉ nằm ở ERP, không nằm trong tệp exe), kiểm chữ ký + người nhận + email đã
xác minh, rồi khớp email với tài khoản VPN. Không có tài khoản VPN khớp → từ chối, KHÔNG tự tạo (cấp tài khoản vẫn đi đường
quản trị).

Cấu hình: Cấu hình hệ thống → tab Webvpn, ô `vpn_app_google_client_id` + khóa bí mật `vpn_app_google_client_secret`.
"""
import logging
import re

import httpx
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core import app_settings
from app.modules.employee.model import Employee
from app.modules.vpn.model import VpnRemoteUser

from .errors import VpnAppError, unauthorized
from .guard import ensure_allowed, is_active

logger = logging.getLogger("app.vpn_app")

TOKEN_URL = "https://oauth2.googleapis.com/token"
TIMEOUT_SECONDS = 10.0
#  Chỉ nhận chuyển hướng về chính máy người dùng (luồng loopback của app máy bàn).
LOOPBACK_REDIRECT = re.compile(r"^http://127\.0\.0\.1:\d{2,5}(/[A-Za-z0-9/_-]*)?$")
NOT_LINKED = "Email Google này chưa được cấp tài khoản VPN, vui lòng liên hệ Phòng Công nghệ (DX Team)"


def client_id() -> str:
    return str(app_settings.get("vpn_app_google_client_id") or "").strip()


def is_configured() -> bool:
    return bool(client_id() and app_settings.get("vpn_app_google_client_secret"))


def _exchange_code(code: str, code_verifier: str, redirect_uri: str) -> str:
    """Đổi `code` lấy `id_token` ở Google. Lỗi phía Google (mã hết hạn, dùng lại, lệch PKCE) → 401."""
    try:
        resp = httpx.post(TOKEN_URL, timeout=TIMEOUT_SECONDS, data={
            "code": code, "code_verifier": code_verifier, "redirect_uri": redirect_uri,
            "client_id": client_id(), "client_secret": str(app_settings.get("vpn_app_google_client_secret") or ""),
            "grant_type": "authorization_code"})
    except httpx.HTTPError as exc:
        raise VpnAppError(502, "google_unavailable", "Không kết nối được Google, vui lòng thử lại") from exc
    if resp.status_code != 200:
        logger.info("vpn_app: Google từ chối đổi mã (%s): %s", resp.status_code, resp.text[:200])
        raise unauthorized("Phiên đăng nhập Google không hợp lệ hoặc đã hết hạn, vui lòng thử lại")
    token = (resp.json() or {}).get("id_token")
    if not token:
        raise unauthorized("Google không trả thông tin tài khoản, vui lòng thử lại")
    return token


def verify_id_token(token: str) -> dict:
    """Kiểm chữ ký Google + `aud` = client của app. Tách hàm để bài kiểm thay được (không gọi mạng)."""
    from google.auth.transport import requests as google_requests
    from google.oauth2 import id_token
    try:
        return id_token.verify_oauth2_token(token, google_requests.Request(), client_id(), clock_skew_in_seconds=60)
    except ValueError as exc:
        raise unauthorized("Thông tin đăng nhập Google không hợp lệ") from exc


def find_user_by_email(db: Session, email: str) -> VpnRemoteUser | None:
    """Khớp theo email của tài khoản VPN, hoặc email công việc của nhân sự ERP đã ánh xạ — y cách ERP khớp Google."""
    wanted = email.strip().lower()
    employee_ids = [e for (e,) in db.query(Employee.id).filter(func.lower(Employee.email) == wanted)]
    conditions = [func.lower(VpnRemoteUser.email) == wanted]
    if employee_ids:
        conditions.append(VpnRemoteUser.employee_id.in_(employee_ids))
    return (db.query(VpnRemoteUser).filter(VpnRemoteUser.is_deleted.is_(False), or_(*conditions))
            .order_by(VpnRemoteUser.id).first())


def login(db: Session, code: str, code_verifier: str, redirect_uri: str, mode: str) -> VpnRemoteUser:
    if not is_configured():
        raise VpnAppError(404, "google_not_configured", "Máy chủ chưa bật đăng nhập bằng Google")
    if not LOOPBACK_REDIRECT.match(redirect_uri or ""):
        raise VpnAppError(400, "bad_request", "Địa chỉ chuyển hướng không hợp lệ")
    info = verify_id_token(_exchange_code(code, code_verifier, redirect_uri))
    email = str(info.get("email") or "")
    if not email or not info.get("email_verified"):
        raise unauthorized("Tài khoản Google chưa xác minh email")
    user = find_user_by_email(db, email)
    if user is None:
        raise unauthorized(NOT_LINKED)
    if not is_active(user):
        raise unauthorized("Tài khoản đã bị khóa")
    ensure_allowed(user, mode)
    return user
