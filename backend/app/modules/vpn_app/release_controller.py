"""Đường cập nhật + bộ cài của app nhân viên VPN, ở gốc tên miền y webvpn (duoc-CR-805).

- `GET /app-updates/latest?current=` : app hỏi có bản mới không — 200 manifest hoặc 204.
- `GET /app-updates/download/{version}` / `GET /app-install/download` : chuyển (307) sang link R2 có hạn.
- `POST /app-updates` / `POST /app-install` : CI phát hành, gác bằng header `X-Release-Token`.
Đường GET KHÔNG cần đăng nhập (app hỏi cập nhật trước khi đăng nhập, tệp exe không chứa bí mật), như webvpn.
"""
from typing import Annotated

from fastapi import APIRouter, File, Form, Header, Request, UploadFile
from fastapi.responses import JSONResponse, RedirectResponse, Response
from pydantic import BaseModel, Field

from . import release_service as rs
from .errors import ROUTE_TAG, VpnAppError
from .guard import ensure_enabled

router = APIRouter(tags=[ROUTE_TAG])

#  Số phiên bản nằm trong tên tệp trên R2 — chỉ nhận chữ số, chữ cái, `.`, `-`, `+` (chặn `../`).
VERSION_PATTERN = r"^[0-9A-Za-z][0-9A-Za-z.+-]{0,31}$"


class ReleaseMeta(BaseModel):
    version: str = Field(min_length=1, max_length=32, pattern=VERSION_PATTERN)
    notes: str = Field(default="", max_length=2000)
    sha256: str = Field(min_length=64, max_length=64)


def _meta(version: str, sha256: str, notes: str = "") -> ReleaseMeta:
    try:
        return ReleaseMeta(version=version, sha256=sha256, notes=notes)
    except ValueError as exc:
        raise VpnAppError(422, "validation_error", "Phiên bản / mã băm / ghi chú không hợp lệ") from exc


def _public_base(request: Request) -> str:
    """Gốc tên miền app đang gọi. Api chạy sau đường hầm Cloudflare (không bật proxy-headers) nên đọc
    `X-Forwarded-Proto` để link tải là `https://` — thiếu thì app tải hỏng."""
    scheme = request.headers.get("x-forwarded-proto") or request.url.scheme
    return f"{scheme}://{request.headers.get('host') or request.url.netloc}"


@router.get("/app-updates/latest")
def vpn_app_latest_update(request: Request, current: str = "0.0.0"):
    """App hỏi có bản mới hơn `current` không: 200 `{version, notes, url, sha256}`, hoặc 204 khi đang mới nhất."""
    ensure_enabled()
    manifest = rs.latest_update(current[:32])
    if manifest is None:
        return Response(status_code=204)
    manifest["url"] = f"{_public_base(request)}/app-updates/download/{manifest['version']}"
    return JSONResponse(content=manifest)


@router.get("/app-updates/download/{version}")
def vpn_app_download_update(version: str):
    """Tải exe bản `version` — chuyển sang link R2 có hạn 1 giờ. Chưa phát hành bản đó → 404."""
    ensure_enabled()
    _meta(version, "0" * 64)
    manifest = rs.read_manifest(rs.UPDATE) or {}
    if str(manifest.get("version") or "") != version:
        raise VpnAppError(404, "not_found", "Release not found")
    return RedirectResponse(rs.download_url(rs.UPDATE, version), status_code=307)


@router.get("/app-install/download")
def vpn_app_download_installer():
    """Tải bộ cài mới nhất (kèm NetBird) — chuyển sang link R2 có hạn. Chưa phát hành → 404.

    CỐ Ý không gác cầu dao `vpn_app_mode`: nút Tải app ở trang Tổng quan Kế toán dùng đường này cả khi app còn chạy webvpn."""
    manifest = rs.read_manifest(rs.INSTALLER) or {}
    version = str(manifest.get("version") or "")
    if not version:
        raise VpnAppError(404, "not_found", "Chưa có bộ cài nào được phát hành")
    return RedirectResponse(rs.download_url(rs.INSTALLER, version), status_code=307)


async def _publish(kind: str, file: UploadFile, version: str, sha256: str, token: str, notes: str) -> JSONResponse:
    rs.ensure_release_token(token)
    meta = _meta(version, sha256, notes)
    data = await file.read()
    return JSONResponse(status_code=201, content=rs.publish(kind, token, meta.version, meta.sha256, meta.notes, data))


@router.post("/app-updates")
async def vpn_app_publish_update(file: Annotated[UploadFile, File()], version: Annotated[str, Form()],
                                 sha256: Annotated[str, Form()], x_release_token: Annotated[str, Header()],
                                 notes: Annotated[str, Form()] = ""):
    """CI phát hành exe tự cập nhật. Sai / thiếu khóa phát hành → 403; mã băm lệch → 400. Trả 201."""
    return await _publish(rs.UPDATE, file, version, sha256, x_release_token, notes)


@router.post("/app-install")
async def vpn_app_publish_installer(file: Annotated[UploadFile, File()], version: Annotated[str, Form()],
                                    sha256: Annotated[str, Form()], x_release_token: Annotated[str, Header()]):
    """CI phát hành bộ cài đầy đủ. Cùng khóa + cùng luật kiểm như `/app-updates`. Trả 201."""
    return await _publish(rs.INSTALLER, file, version, sha256, x_release_token, "")
