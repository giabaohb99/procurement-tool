"""Token của app nhân viên khi ERP trả lời thay webvpn: JWT HS256 ký bằng khóa ERP, `aud = "vpn-app"` để token của
ERP (màn quản trị) và token app không dùng lẫn được. `sub` = id `tab_vpn_remote_user`, `ver` = `app_token_version`
(đăng xuất / đổi mật khẩu tăng số này → token cũ bị chối). Thời hạn như webvpn: truy cập 30 phút, làm mới 7 ngày.
"""
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings

AUDIENCE = "vpn-app"
ACCESS_MINUTES = 30
REFRESH_DAYS = 7
REFRESH_COOKIE = "refresh_token"
#  App ghim cookie ở đường `/auth` tính từ GỐC tên miền (`app-go/api.go` → `cookieURL`) — đổi là app mất phiên.
REFRESH_COOKIE_PATH = "/auth"


def _issue(remote_user_id: int, version: int, kind: str, ttl: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(remote_user_id), "type": kind, "ver": version, "aud": AUDIENCE, "iat": now, "exp": now + ttl}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def issue_pair(remote_user_id: int, version: int) -> tuple[str, str]:
    return (_issue(remote_user_id, version, "access", timedelta(minutes=ACCESS_MINUTES)),
            _issue(remote_user_id, version, "refresh", timedelta(days=REFRESH_DAYS)))


def decode(token: str, kind: str) -> tuple[int, int] | None:
    """`(remote_user_id, ver)` nếu token đúng loại, đúng `aud`, còn hạn; không thì `None`."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG], audience=AUDIENCE)
    except jwt.PyJWTError:
        return None
    if payload.get("type") != kind:
        return None
    try:
        return int(payload.get("sub")), int(payload.get("ver", 0))
    except (TypeError, ValueError):
        return None
