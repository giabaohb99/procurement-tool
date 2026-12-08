"""Các đường app nhân viên VPN gọi, đặt ở GỐC tên miền như webvpn (P1: đăng nhập + hồ sơ) — duoc-CR-805, 08/12/2026.

Phục vụ qua một tên miền trỏ thẳng vào api ERP (ngày chuyển là `apivpn.degoholding.vn`). Thân trả về là JSON trần y
webvpn, lỗi đi `VpnAppError` → `{"error", "message", "status_code"}`. Hợp đồng đọc từ `dego-ketoan/app-go/api.go`.
"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.modules.vpn.model import VpnRemoteUser

from . import auth_service, profile_service, tokens
from .guard import current_user, ensure_enabled, ensure_ip_allowed

router = APIRouter(tags=["Kế toán - App nhân viên VPN"])


class LoginBody(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=255)


def _with_refresh_cookie(content: dict, refresh_token: str) -> JSONResponse:
    resp = JSONResponse(content=content)
    resp.set_cookie(tokens.REFRESH_COOKIE, refresh_token, httponly=True, secure=True, samesite="lax",
                    path=tokens.REFRESH_COOKIE_PATH, max_age=tokens.REFRESH_DAYS * 86400)
    return resp


@router.post("/auth/login")
@limiter.limit("10/minute")
def vpn_app_login(request: Request, body: LoginBody, db: Session = Depends(get_db)):
    """App nhân viên VPN đăng nhập bằng email hoặc mã NV + mật khẩu (mã băm đồng bộ từ webvpn).

    Trả `{access_token, token_type}` + cookie `refresh_token` (Path=/auth). Sai → 401; IP bị chặn → 403 `ip_blocked`;
    cầu dao tắt / ngoài danh sách thử → 503 `vpn_app_disabled`.
    """
    mode = ensure_enabled()
    ensure_ip_allowed(request, db)
    access, refresh = auth_service.login(db, body.identifier, body.password, mode)
    return _with_refresh_cookie({"access_token": access, "token_type": "bearer"}, refresh)


@router.post("/auth/refresh")
def vpn_app_refresh(request: Request, db: Session = Depends(get_db)):
    """Làm mới phiên app bằng cookie `refresh_token`; xoay vòng cookie mỗi lần. Token đã thu hồi → 401."""
    mode = ensure_enabled()
    ensure_ip_allowed(request, db)
    access, refresh = auth_service.refresh(db, request.cookies.get(tokens.REFRESH_COOKIE, ""), mode)
    return _with_refresh_cookie({"access_token": access, "token_type": "bearer"}, refresh)


@router.post("/auth/logout")
def vpn_app_logout(user: VpnRemoteUser = Depends(current_user), db: Session = Depends(get_db)):
    """Đăng xuất app: thu hồi mọi token của người này và xóa cookie làm mới."""
    auth_service.logout(db, user)
    resp = JSONResponse(content={"ok": True})
    resp.delete_cookie(tokens.REFRESH_COOKIE, path=tokens.REFRESH_COOKIE_PATH, httponly=True, secure=True,
                       samesite="lax")
    return resp


@router.get("/users/me")
def vpn_app_me(user: VpnRemoteUser = Depends(current_user)):
    """Hồ sơ người đang đăng nhập app (id, mã NV, họ tên, email, chức danh, điện thoại, trạng thái, vai trò)."""
    return JSONResponse(content=profile_service.me(user))


@router.get("/users/me/servers")
def vpn_app_my_servers(user: VpnRemoteUser = Depends(current_user), db: Session = Depends(get_db)):
    """Máy chủ người đang đăng nhập được nối (kèm tên miền chính `dns_name`), xếp theo tên."""
    return JSONResponse(content=profile_service.my_servers(db, user))
