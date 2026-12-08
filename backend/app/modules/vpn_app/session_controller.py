"""Ghi danh máy + phiên nối máy chủ + phiên mở app của app nhân viên VPN, ở GỐC tên miền như webvpn (duoc-CR-805).

Thân trả về y webvpn (`DeviceOut`, `SetupKeyOut`, `SessionOut`, `AppSessionOut`), mở / ghi danh trả 201. Mọi đường đi
qua `current_user` (cầu dao → chặn IP → token app → danh sách thử).
"""
from typing import Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.client_ip import get_client_ip
from app.core.database import get_db
from app.core.limiter import limiter
from app.modules.vpn.model import VpnRemoteUser

from . import app_session_service, device_service, session_service
from .errors import ROUTE_TAG
from .guard import current_user

router = APIRouter(tags=[ROUTE_TAG])


class DeviceRegisterBody(BaseModel):
    netbird_peer_id: str | None = Field(default=None, max_length=255)
    netbird_ip: str | None = Field(default=None, max_length=45)
    device_name: str | None = Field(default=None, max_length=255)


class SessionConnectBody(BaseModel):
    server_id: int = Field(ge=1)


class AppSessionStartBody(BaseModel):
    device_name: str | None = Field(default=None, max_length=255)


class AppSessionEndBody(BaseModel):
    reason: Literal["explicit", "app_exit"] = "explicit"


def _created(content: dict) -> JSONResponse:
    return JSONResponse(status_code=201, content=content)


@router.post("/devices/setup-key")
@limiter.limit("5/minute")
def vpn_app_setup_key(request: Request, user: VpnRemoteUser = Depends(current_user)):
    """Cấp setup key NetBird để máy nhân viên ghi danh (tự vào nhóm `employees`), kèm địa chỉ NetBird. Trả 201."""
    return _created(device_service.issue_setup_key(user))


@router.post("/devices/register")
@limiter.limit("10/minute")
def vpn_app_register_device(request: Request, body: DeviceRegisterBody, user: VpnRemoteUser = Depends(current_user),
                            db: Session = Depends(get_db)):
    """Gắn peer NetBird (tra theo IP NetBird máy báo lên) với người đang đăng nhập. Peer là máy chủ → 400. Trả 201."""
    device = device_service.register(db, user, peer_id=body.netbird_peer_id, netbird_ip=body.netbird_ip,
                                     device_name=body.device_name)
    return _created(device_service.to_out(device))


@router.post("/sessions/connect")
@limiter.limit("20/minute")
def vpn_app_connect(body: SessionConnectBody, request: Request, user: VpnRemoteUser = Depends(current_user),
                    db: Session = Depends(get_db)):
    """Nối máy chủ: thêm peer máy nhân viên vào nhóm nguồn NetBird của máy chủ, mở phiên. Trả 201 kèm IP + cổng.

    Không có quyền → 403; đang nối và còn nhịp → 409; chưa ghi danh máy / máy chủ chưa cấu hình NetBird → 400.
    """
    session, virtual_ip, port = session_service.connect(db, user, body.server_id, get_client_ip(request))
    return _created(session_service.to_out(session, virtual_ip=virtual_ip, port=port))


@router.post("/sessions/{session_id}/heartbeat")
def vpn_app_session_heartbeat(session_id: int, user: VpnRemoteUser = Depends(current_user),
                              db: Session = Depends(get_db)):
    """Nhịp giữ phiên nối. Phiên đã bị đóng phía máy chủ thì vẫn 200, app đọc `status` để biết."""
    return JSONResponse(content=session_service.to_out(session_service.heartbeat(db, user, session_id)))


@router.post("/sessions/{session_id}/disconnect")
def vpn_app_disconnect(session_id: int, user: VpnRemoteUser = Depends(current_user), db: Session = Depends(get_db)):
    """Ngắt phiên nối: gỡ peer khỏi nhóm nguồn NetBird của máy chủ rồi đóng phiên. Phiên đã đóng → 409."""
    return JSONResponse(content=session_service.to_out(session_service.disconnect(db, user, session_id)))


@router.post("/app-sessions")
def vpn_app_start_app_session(request: Request, body: AppSessionStartBody | None = None,
                              user: VpnRemoteUser = Depends(current_user), db: Session = Depends(get_db)):
    """Báo app vừa mở (tên máy + IP). Trả 201 `{id, status}`."""
    row = app_session_service.start(db, user, device_name=body.device_name if body else None,
                                    client_ip=get_client_ip(request))
    return _created(app_session_service.to_out(row))


@router.post("/app-sessions/{session_id}/heartbeat")
def vpn_app_app_session_heartbeat(session_id: int, user: VpnRemoteUser = Depends(current_user),
                                  db: Session = Depends(get_db)):
    """Nhịp của phiên mở app; phiên đã đóng thì trả nguyên trạng thái."""
    return JSONResponse(content=app_session_service.to_out(app_session_service.heartbeat(db, user, session_id)))


@router.post("/app-sessions/{session_id}/end")
def vpn_app_end_app_session(session_id: int, body: AppSessionEndBody | None = None,
                            user: VpnRemoteUser = Depends(current_user), db: Session = Depends(get_db)):
    """Báo app đóng (`explicit` = đăng xuất, `app_exit` = tắt app)."""
    reason = body.reason if body else "explicit"
    return JSONResponse(content=app_session_service.to_out(app_session_service.end(db, user, session_id,
                                                                                   reason=reason)))
