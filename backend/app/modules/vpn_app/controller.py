"""Các đường app nhân viên VPN gọi, đặt ở GỐC tên miền như webvpn (P1: đăng nhập + hồ sơ) — duoc-CR-805, 08/12/2026.

Phục vụ qua một tên miền trỏ thẳng vào api ERP (ngày chuyển là `apivpn.degoholding.vn`). Thân trả về là JSON trần y
webvpn, lỗi đi `VpnAppError` → `{"error", "message", "status_code"}`. Hợp đồng đọc từ `dego-ketoan/app-go/api.go`.
"""
from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.modules.vpn.model import VpnRemoteUser

from . import auth_service, google_login_service, password_reset_mailer, password_reset_service, profile_service, tokens
from .errors import ROUTE_TAG, VpnAppError
from .guard import current_user, ensure_enabled, ensure_ip_allowed

router = APIRouter(tags=[ROUTE_TAG])


class LoginBody(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=255)


class GoogleLoginBody(BaseModel):
    #  `code` + `code_verifier` (PKCE) + `redirect_uri` loopback mà app vừa dùng ở trang đăng nhập Google.
    code: str = Field(min_length=1, max_length=2048)
    code_verifier: str = Field(min_length=43, max_length=128)
    redirect_uri: str = Field(min_length=1, max_length=255)


class ForgotVerifyBody(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    #  Trang web của webvpn gửi cờ này; app không gửi. ERP không phục vụ trang web đó nên nhận cho khớp rồi bỏ qua.
    require_dashboard_access: bool = False


class ForgotOtpBody(BaseModel):
    reset_token: str = Field(min_length=1, max_length=255)
    #  Đúng 6 chữ số — chặn ở khuôn để mã rác không tốn một lượt thử.
    otp: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class ForgotResetBody(BaseModel):
    reset_token: str = Field(min_length=1, max_length=255)
    new_password: str = Field(min_length=8, max_length=128)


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


@router.get("/auth/google/config")
def vpn_app_google_config():
    """App hỏi có bật đăng nhập bằng Google không: 200 `{client_id}` (app dựng trang đăng nhập Google), chưa bật → 404.

    App cũ / máy chủ webvpn không có đường này cũng trả 404 → app ẩn nút Google, không ai gặp lỗi.
    """
    ensure_enabled()
    if not google_login_service.is_configured():
        raise VpnAppError(404, "google_not_configured", "Máy chủ chưa bật đăng nhập bằng Google")
    return JSONResponse(content={"client_id": google_login_service.client_id()})


@router.post("/auth/google")
@limiter.limit("10/minute")
def vpn_app_google_login(request: Request, body: GoogleLoginBody, db: Session = Depends(get_db)):
    """Đăng nhập app bằng Google: ERP đổi `code` lấy `id_token`, khớp email với tài khoản VPN, cấp token như `/auth/login`.

    Email chưa có tài khoản VPN / tài khoản khóa → 401; IP bị chặn → 403 `ip_blocked`; chưa bật → 404.
    """
    mode = ensure_enabled()
    ensure_ip_allowed(request, db)
    user = google_login_service.login(db, body.code, body.code_verifier, body.redirect_uri, mode)
    access, refresh = tokens.issue_pair(user.id, user.app_token_version or 0)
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


@router.post("/auth/forgot-password/verify")
@limiter.limit("10/minute")
def vpn_app_forgot_verify(request: Request, body: ForgotVerifyBody, background_tasks: BackgroundTasks,
                          db: Session = Depends(get_db)):
    """Quên mật khẩu bước 1: tra tài khoản (email / mã NV), gửi mã OTP 6 số qua email, trả phiên đặt lại.

    Trả `{reset_token, masked_email, expires_in_minutes}` — KHÔNG bao giờ kèm OTP. Không thấy → 404; khóa → 403;
    quá 3 lần / giờ / người hoặc 10 lần / giờ / IP → 429.
    """
    mode = ensure_enabled()
    ip = ensure_ip_allowed(request, db)
    token, user, otp = password_reset_service.start(db, body.identifier, ip, mode)
    password_reset_mailer.queue_otp(db, background_tasks, email=user.email, full_name=user.full_name, otp=otp,
                                    minutes=password_reset_service.TTL_MINUTES)
    return JSONResponse(content={"reset_token": token, "masked_email": password_reset_service.mask_email(user.email),
                                 "expires_in_minutes": password_reset_service.TTL_MINUTES})


@router.post("/auth/forgot-password/verify-otp")
@limiter.limit("20/minute")
def vpn_app_forgot_verify_otp(request: Request, body: ForgotOtpBody, db: Session = Depends(get_db)):
    """Quên mật khẩu bước 2: đối chiếu OTP. Sai → 400 kèm số lần còn lại; sai 5 lần → 429 và phiên bị hủy."""
    ensure_enabled()
    ensure_ip_allowed(request, db)
    password_reset_service.verify_otp(db, body.reset_token, body.otp)
    return JSONResponse(content={"ok": True})


@router.post("/auth/forgot-password/reset")
@limiter.limit("10/minute")
def vpn_app_forgot_reset(request: Request, body: ForgotResetBody, background_tasks: BackgroundTasks,
                         db: Session = Depends(get_db)):
    """Quên mật khẩu bước 3: đặt mật khẩu mới (chỉ khi OTP đã khớp), đăng xuất mọi máy, đóng mọi phiên nối, gửi thư báo."""
    ensure_enabled()
    ip = ensure_ip_allowed(request, db)
    user = password_reset_service.reset(db, body.reset_token, body.new_password)
    password_reset_mailer.queue_changed(db, background_tasks, email=user.email, full_name=user.full_name,
                                        employee_code=user.employee_code, client_ip=ip)
    return JSONResponse(content={"ok": True})
