"""Khuôn lỗi của nhánh app nhân viên VPN — Y HỆT webvpn (`{"error", "message", "status_code"}` ở cấp ngoài cùng).

App máy bàn (`dego-ketoan/app-go/api.go` → `checkStatus`) đọc đúng hai khóa `error` + `message`; 403 `ip_blocked` có
nhánh riêng. Phong bì `{success, error:{...}}` của ERP làm app chỉ còn hiện "Lỗi máy chủ (4xx)", nên nhánh này có lớp
lỗi + bộ xử lý riêng (đăng ở `main.py`).
"""
from fastapi import Request
from fastapi.responses import JSONResponse


class VpnAppError(Exception):
    """Lỗi trả cho app nhân viên. `message` là câu tiếng Việt app hiện thẳng cho người dùng."""

    def __init__(self, status_code: int, error: str, message: str):
        super().__init__(message)
        self.status_code, self.error, self.message = status_code, error, message


def unauthorized(message: str = "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại") -> VpnAppError:
    return VpnAppError(401, "unauthorized", message)


def envelope(status_code: int, error: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code,
                        content={"error": error, "message": message, "status_code": status_code})


async def vpn_app_error_handler(_: Request, exc: VpnAppError) -> JSONResponse:
    return envelope(exc.status_code, exc.error, exc.message)
