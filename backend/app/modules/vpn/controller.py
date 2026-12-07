"""Đường ĐỌC bản gương VPN cho màn Kế toán › Phân quyền kết nối (duoc-CR-805, bản chỉ đọc).

Bốn đường, mỗi đường gác `require(<khóa>, "read")`; quyền / thiết bị / phiên lọc phạm vi bằng `apply_scope` trên nhân sự ERP
của người dùng webvpn (xem `core/scoping.py`), máy chủ là danh mục `PUBLIC` có lý do. Chưa có đường sửa: sửa vẫn làm ở
webvpn (bên chính) cho tới khi làm chiều ERP đẩy sang (phase 03 / 05 của kế hoạch).
"""
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import error, success
from app.core.scoping import get_scoped

from . import read_service
from .write_service import VpnWriteNotFound, set_access
from .model import VpnRemoteUser

router = APIRouter(prefix="/api/vpn", tags=["Kế toán - VPN"])


@router.get("/servers")
def get_vpn_servers(user=Depends(require("vpn_server", "read")), db: Session = Depends(get_db)):
    """Danh sách máy chủ kế toán (bản gương webvpn) kèm tên miền, phạm vi pháp nhân / phòng ban, số người có quyền.

    Quyền `vpn_server.read`. Danh mục không lọc phạm vi (máy chủ dùng chung nhiều pháp nhân).
    """
    return success(read_service.list_servers(db))


@router.get("/access/matrix")
def get_vpn_access_matrix(
    search: str = Query("", max_length=100),
    server_id: int = Query(0, ge=0),
    only_granted: bool = Query(False),
    company_id: int = Query(0, ge=0),
    department_id: int = Query(0, ge=0),
    user=Depends(require("vpn_access", "read")),
    db: Session = Depends(get_db),
    pg: dict = Depends(pagination),
):
    """Ma trận quyền kết nối: mỗi dòng một người dùng webvpn, mỗi cột một máy chủ (chỉ đọc).

    Quyền `vpn_access.read`; dòng lọc theo phạm vi trên nhân sự ERP của người đó (người chưa khớp nhân sự chỉ phạm vi
    `all` thấy). `server_id` / `only_granted` = chỉ người đang được bật quyền (trên máy chủ đó); `company_id` /
    `department_id` = pháp nhân / phòng ban ERP. Trả kèm `filters` (lựa chọn lọc trong phạm vi được xem).
    """
    data = read_service.access_matrix(db, user, get_perm_profile(db, user), search=search, server_id=server_id,
                                      only_granted=only_granted, offset=pg["offset"], limit=pg["limit"],
                                      company_id=company_id, department_id=department_id)
    return success({**data, "page": pg["page"], "page_size": pg["page_size"]})


@router.get("/people/{remote_user_id}")
def get_vpn_person(remote_user_id: int, user=Depends(require("vpn_access", "read")), db: Session = Depends(get_db)):
    """Chi tiết một nhân sự trên webvpn: quyền theo máy chủ, máy chủ đang kết nối, lịch sử đăng nhập app (thiết bị, IP),
    lịch sử kết nối máy chủ, danh sách thiết bị, tổng hợp IP.

    Quyền `vpn_access.read`; người ngoài phạm vi → 404 (`get_scoped`). Phần phiên chỉ có khi có `vpn_session.read`, phần
    thiết bị khi có `vpn_device.read` (thiếu quyền thì trả `null`), và mỗi phần vẫn lọc phạm vi theo khóa của nó.
    """
    profile = get_perm_profile(db, user)
    person = get_scoped(db, VpnRemoteUser, "vpn_access", remote_user_id, user, profile)
    if person is None:
        return error("Không tìm thấy nhân sự hoặc ngoài phạm vi được xem", code="not_found", status_code=404)
    return success(read_service.person_detail(db, user, profile, person))


class VpnAccessToggle(BaseModel):
    remote_user_id: int = Field(gt=0)
    server_id: int = Field(gt=0)
    allowed: bool


@router.put("/access")
def put_vpn_access(body: VpnAccessToggle, user=Depends(require("vpn_access", "write")), db: Session = Depends(get_db)):
    """Bật / tắt quyền nối một máy chủ kế toán cho một nhân sự (công tắc ở ma trận Quyền kết nối).

    Quyền `vpn_access.write`, chỉ với người trong phạm vi GHI (`get_scoped` action write; ngoài phạm vi → 404). Ghi vào ERP
    và đánh dấu CHỜ GỬI sang webvpn — quyền thật trên ứng dụng VPN chỉ đổi khi có chiều ERP gửi sang (phase 05).
    Trả ô vừa ghi `{allowed, sync_state, granted_at}`.
    """
    try:
        row = set_access(db, user, get_perm_profile(db, user), remote_user_id=body.remote_user_id,
                         server_id=body.server_id, allowed=body.allowed)
    except VpnWriteNotFound:
        return error("Không tìm thấy nhân sự / máy chủ hoặc ngoài phạm vi được sửa", code="not_found", status_code=404)
    return success({"allowed": row.is_allowed, "sync_state": row.sync_state,
                    "granted_at": read_service.utc_text(row.granted_at)},
                   message="Đã lưu, chờ gửi sang webvpn")


@router.get("/devices")
def get_vpn_devices(user=Depends(require("vpn_device", "read")), db: Session = Depends(get_db),
                    pg: dict = Depends(pagination)):
    """Thiết bị VPN (máy của nhân viên đã ghi danh NetBird), lần thấy gần nhất trước. Quyền `vpn_device.read`, lọc phạm vi."""
    data = read_service.list_devices(db, user, get_perm_profile(db, user), offset=pg["offset"], limit=pg["limit"])
    return success({**data, "page": pg["page"], "page_size": pg["page_size"]})


@router.get("/sessions")
def get_vpn_sessions(status: int = Query(0, ge=0, le=9), user=Depends(require("vpn_session", "read")),
                     db: Session = Depends(get_db), pg: dict = Depends(pagination)):
    """Phiên kết nối VPN, mới nhất trước; `status` lọc theo bộ mã `vpn_session_status` (0 = tất cả).

    Quyền `vpn_session.read`, lọc phạm vi trên nhân sự ERP của người nối.
    """
    data = read_service.list_sessions(db, user, get_perm_profile(db, user), status=status,
                                      offset=pg["offset"], limit=pg["limit"])
    return success({**data, "page": pg["page"], "page_size": pg["page_size"]})
