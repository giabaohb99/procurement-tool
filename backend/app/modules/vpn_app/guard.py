"""Ba chốt chung của mọi đường app nhân viên trên ERP: cầu dao (`vpn_app_mode`), chặn IP (bản gương IP bị chặn của
webvpn), và người đang gọi (token app `aud = vpn-app`).

Chế độ (Cấu hình hệ thống → tab Webvpn): `off` = 503 mọi đường · `pilot` = chỉ mã NV trong `vpn_app_pilot_codes` ·
`primary` = mọi người dùng VPN (ngày ngắt webvpn).
"""
from fastapi import Depends, Request
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core import vpn_codes as vc
from app.core.client_ip import get_client_ip
from app.core.database import get_db
from app.modules.vpn.model import VpnBlockedIp, VpnRemoteUser

from . import tokens
from .errors import VpnAppError, unauthorized

MODES = ("off", "pilot", "primary")
DISABLED_MESSAGE = "Máy chủ chưa mở cho app nhân viên, vui lòng dùng máy chủ cũ"


def current_mode() -> str:
    mode = str(app_settings.get("vpn_app_mode") or "off").strip().lower()
    return mode if mode in MODES else "off"


def pilot_codes() -> set[str]:
    raw = str(app_settings.get("vpn_app_pilot_codes") or "")
    return {c.strip().lower() for c in raw.replace(";", ",").split(",") if c.strip()}


def ensure_enabled() -> str:
    mode = current_mode()
    if mode == "off":
        raise VpnAppError(503, "vpn_app_disabled", DISABLED_MESSAGE)
    return mode


def ensure_allowed(user: VpnRemoteUser, mode: str) -> None:
    """Chế độ thử: người ngoài danh sách thử bị chặn như chưa mở (không lộ tài khoản có tồn tại hay không)."""
    if mode == "pilot" and (user.employee_code or "").strip().lower() not in pilot_codes():
        raise VpnAppError(503, "vpn_app_disabled", DISABLED_MESSAGE)


def normalize_ip(ip: str) -> str:
    text = (ip or "").strip().lower()
    return text[7:] if text.startswith("::ffff:") and text.count(".") == 3 else text


def ensure_ip_allowed(request: Request, db: Session) -> str:
    """403 `ip_blocked` y webvpn nếu IP người gọi nằm trong danh sách chặn (app có màn báo riêng cho mã này)."""
    ip = get_client_ip(request)
    caller = normalize_ip(ip)
    blocked = {normalize_ip(r.ip) for r in db.query(VpnBlockedIp.ip).filter(VpnBlockedIp.is_deleted.is_(False))}
    if caller and caller in blocked:
        raise VpnAppError(403, "ip_blocked", "IP của bạn đã bị chặn")
    return ip


def find_by_identifier(db: Session, identifier: str) -> VpnRemoteUser | None:
    """Đăng nhập bằng email (không phân biệt hoa thường) HOẶC mã NV — y webvpn."""
    ident = (identifier or "").strip()
    if not ident:
        return None
    return (db.query(VpnRemoteUser)
            .filter(VpnRemoteUser.is_deleted.is_(False),
                    or_(func.lower(VpnRemoteUser.email) == ident.lower(), VpnRemoteUser.employee_code == ident))
            .order_by(VpnRemoteUser.id).first())


def is_active(user: VpnRemoteUser) -> bool:
    return user.remote_status == int(vc.VpnUserStatus.ACTIVE)


def user_from_token(db: Session, token: str, kind: str) -> VpnRemoteUser:
    decoded = tokens.decode(token, kind) if token else None
    if decoded is None:
        raise unauthorized()
    remote_user_id, version = decoded
    user = db.get(VpnRemoteUser, remote_user_id)
    if user is None or user.is_deleted:
        raise unauthorized("Tài khoản không còn tồn tại")
    if not is_active(user):
        raise unauthorized("Tài khoản đã bị khóa")
    if version != (user.app_token_version or 0):
        raise unauthorized()
    return user


def current_user(request: Request, db: Session = Depends(get_db)) -> VpnRemoteUser:
    """Phụ thuộc của mọi đường cần đăng nhập: cầu dao → chặn IP → token truy cập → danh sách thử."""
    mode = ensure_enabled()
    ensure_ip_allowed(request, db)
    header = request.headers.get("authorization") or ""
    token = header[7:].strip() if header.lower().startswith("bearer ") else ""
    user = user_from_token(db, token, "access")
    ensure_allowed(user, mode)
    return user
