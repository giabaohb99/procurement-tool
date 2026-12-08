"""Đăng nhập / làm mới / đăng xuất của app nhân viên trên ERP — cùng luật webvpn (`services/auth_service.py`)."""
from sqlalchemy.orm import Session

from app.modules.vpn.model import VpnRemoteUser

from . import passwords, tokens
from .errors import unauthorized
from .guard import ensure_allowed, find_by_identifier, is_active, user_from_token

#  Một câu cho cả "không có tài khoản" lẫn "sai mật khẩu" — không lộ tài khoản nào tồn tại.
WRONG_LOGIN = "Sai tài khoản hoặc mật khẩu"


def login(db: Session, identifier: str, password: str, mode: str) -> tuple[str, str]:
    user = find_by_identifier(db, identifier)
    if user is None or not passwords.verify(password, user.password_hash_enc):
        raise unauthorized(WRONG_LOGIN)
    if not is_active(user):
        raise unauthorized("Tài khoản đã bị khóa")
    ensure_allowed(user, mode)
    return tokens.issue_pair(user.id, user.app_token_version or 0)


def refresh(db: Session, refresh_token: str, mode: str) -> tuple[str, str]:
    """Xoay vòng như webvpn: mỗi lần làm mới cấp cặp token MỚI. Token đã thu hồi (`ver` lệch) → 401."""
    if not refresh_token:
        raise unauthorized("Thiếu phiên đăng nhập")
    user = user_from_token(db, refresh_token, "refresh")
    ensure_allowed(user, mode)
    return tokens.issue_pair(user.id, user.app_token_version or 0)


def logout(db: Session, user: VpnRemoteUser) -> None:
    """Thu hồi MỌI token đã cấp cho người này (tăng `app_token_version`) — JWT không có cách thu hồi nào khác."""
    user.app_token_version = (user.app_token_version or 0) + 1
    db.commit()
