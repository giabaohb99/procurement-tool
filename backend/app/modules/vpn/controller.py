"""Đường ĐỌC bản gương VPN cho màn Kế toán › Phân quyền kết nối (duoc-CR-805, bản chỉ đọc).

Bốn đường, mỗi đường gác `require(<khóa>, "read")`; quyền / thiết bị / phiên lọc phạm vi bằng `apply_scope` trên nhân sự ERP
của người dùng webvpn (xem `core/scoping.py`), máy chủ là danh mục `PUBLIC` có lý do. Chưa có đường sửa: sửa vẫn làm ở
webvpn (bên chính) cho tới khi làm chiều ERP đẩy sang (phase 03 / 05 của kế hoạch).
"""
from datetime import date

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, require_any
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import error, success
from app.core.scoping import get_scoped

from . import access_bulk_service, activity_service, overview_service, read_service
from .outbound_push import is_two_way, push_pending
from .sync_source import SOURCE_WEBVPN
from .write_service import VpnWriteNotFound, set_access
from app.modules.sync_log.registry import get_source
from .model import VpnAccess, VpnRemoteUser

router = APIRouter(prefix="/api/vpn", tags=["Kế toán - VPN"])

#  Trang Tổng quan + chế độ đồng bộ: ai đọc được một khóa `vpn_*` bất kỳ cũng cần (nút thao tác của mọi màn khóa theo nó).
_ANY_VPN_READ = require_any(("vpn_access", "read"), ("vpn_server", "read"), ("vpn_device", "read"),
                            ("vpn_session", "read"))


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
    connected: bool | None = Query(None),
    user=Depends(require("vpn_access", "read")),
    db: Session = Depends(get_db),
    pg: dict = Depends(pagination),
):
    """Ma trận quyền kết nối: mỗi dòng một người dùng webvpn, mỗi cột một máy chủ (chỉ đọc).

    Quyền `vpn_access.read`; dòng lọc theo phạm vi trên nhân sự ERP của người đó (người chưa khớp nhân sự chỉ phạm vi
    `all` thấy). `server_id` / `only_granted` = chỉ người đang được bật quyền (trên máy chủ đó); `company_id` /
    `department_id` = pháp nhân / phòng ban ERP. Trả kèm `filters` (lựa chọn lọc trong phạm vi được xem). Có `server_id`
    và quyền `vpn_session.read`: mỗi dòng kèm `session` (phiên đang mở tới máy đó);
    `connected` = true / false lọc người đang / không kết nối tới máy đó.
    """
    data = read_service.access_matrix(db, user, get_perm_profile(db, user), search=search, server_id=server_id,
                                      only_granted=only_granted, offset=pg["offset"], limit=pg["limit"],
                                      company_id=company_id, department_id=department_id, connected=connected)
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
    #  Cấp cho người NGOÀI phạm vi pháp nhân / phòng ban của máy chủ — cần thêm quyền `vpn_access.approve`.
    allow_out_of_scope: bool = False


@router.put("/access")
def put_vpn_access(body: VpnAccessToggle, user=Depends(require("vpn_access", "write")), db: Session = Depends(get_db)):
    """Bật / tắt quyền nối một máy chủ kế toán cho một nhân sự (công tắc ở ma trận Quyền kết nối).

    Quyền `vpn_access.write`, chỉ với người trong phạm vi GHI (`get_scoped` action write; ngoài phạm vi → 404);
    `allow_out_of_scope` cần thêm `vpn_access.approve` (thiếu → 403). Ghi ERP rồi gửi NGAY sang webvpn, trả
    `{allowed, sync_state, granted_at, push: {status, code, message}}` — `status` là `applied` (webvpn đã áp),
    `rejected` (webvpn từ chối, ô trả về giá trị cũ; `code = out_of_scope_grant` khi người đó ngoài phạm vi máy chủ),
    `failed` (không gọi được webvpn, vòng `vpn.push_pending` mỗi phút gửi lại) hoặc `skipped`.
    Chế độ MỘT chiều (tắt "Hai chiều") → 409 `vpn_one_way`.
    """
    if not is_two_way():
        return error("Đang đồng bộ một chiều (webvpn → ERP): bật Đồng bộ hai chiều ở Cấu hình hệ thống để sửa quyền "
                     "trên ERP", code="vpn_one_way", status_code=409)
    profile = get_perm_profile(db, user)
    if body.allow_out_of_scope and not read_service._can(profile, "vpn_access", "approve"):
        return error("Cần quyền duyệt Quyền kết nối để cấp cho người ngoài phạm vi máy chủ", code="forbidden",
                     status_code=403)
    try:
        row = set_access(db, user, profile, remote_user_id=body.remote_user_id, server_id=body.server_id,
                         allowed=body.allowed)
    except VpnWriteNotFound:
        return error("Không tìm thấy nhân sự / máy chủ hoặc ngoài phạm vi được sửa", code="not_found", status_code=404)
    row_id = row.id
    stats = push_pending(db, only_row_id=row_id, allow_out_of_scope=body.allow_out_of_scope)
    push = stats["rows"].get(row_id) or {"status": "skipped", "code": "", "message": ""}
    db.expire_all()
    row = db.get(VpnAccess, row_id)
    messages = {"applied": "Webvpn đã áp", "rejected": f"Webvpn từ chối: {push['message']}",
                "failed": "Đã lưu, chưa gửi được sang webvpn — hệ thống sẽ gửi lại"}
    return success({"allowed": row.is_allowed, "sync_state": row.sync_state,
                    "granted_at": read_service.utc_text(row.granted_at), "push": push},
                   message=messages.get(push["status"], "Đã lưu"))


class VpnAccessBulk(BaseModel):
    remote_user_ids: list[int] = Field(min_length=1, max_length=200)
    server_ids: list[int] = Field(min_length=1, max_length=50)
    allowed: bool
    allow_out_of_scope: bool = False

    @field_validator("remote_user_ids", "server_ids")
    @classmethod
    def check_ids(cls, value: list[int]) -> list[int]:
        if any(i <= 0 for i in value):
            raise ValueError("Mã phải là số dương")
        return list(dict.fromkeys(value))

    @model_validator(mode="after")
    def check_pairs(self):
        if len(self.remote_user_ids) * len(self.server_ids) > access_bulk_service.MAX_PAIRS:
            raise ValueError(f"Tối đa {access_bulk_service.MAX_PAIRS} ô một lượt (số người × số máy chủ)")
        return self


@router.put("/access/bulk")
def put_vpn_access_bulk(body: VpnAccessBulk, user=Depends(require("vpn_access", "write")),
                        db: Session = Depends(get_db)):
    """Cấp / thu quyền kết nối HÀNG LOẠT: mọi cặp người × máy chủ đã chọn ở ma trận Quyền kết nối.

    Quyền `vpn_access.write`; người ngoài phạm vi GHI bị bỏ qua (đếm `not_found`), không chặn cả lượt. `allow_out_of_scope`
    cần thêm `vpn_access.approve` (thiếu → 403). Tối đa 200 người, 500 ô. Trả `{total, applied, rejected, failed, unchanged,
    not_found, errors: [{remote_user_id, server_id, person, employee_code, server, status, code, message}]}`. Một chiều → 409 `vpn_one_way`.
    """
    if not is_two_way():
        return error("Đang đồng bộ một chiều (webvpn → ERP): bật Đồng bộ hai chiều ở Cấu hình hệ thống để sửa quyền "
                     "trên ERP", code="vpn_one_way", status_code=409)
    profile = get_perm_profile(db, user)
    if body.allow_out_of_scope and not read_service._can(profile, "vpn_access", "approve"):
        return error("Cần quyền duyệt Quyền kết nối để cấp cho người ngoài phạm vi máy chủ", code="forbidden",
                     status_code=403)
    summary = access_bulk_service.bulk_set_access(
        db, user, profile, remote_user_ids=body.remote_user_ids, server_ids=body.server_ids, allowed=body.allowed,
        allow_out_of_scope=body.allow_out_of_scope)
    verb = "cấp" if body.allowed else "thu"
    return success(summary, message=f"Đã {verb} {summary['applied']} ô, webvpn từ chối {summary['rejected']}, "
                                    f"chưa gửi được {summary['failed']}, không đổi {summary['unchanged']}")


@router.get("/sync-mode")
def get_vpn_sync_mode(user=Depends(_ANY_VPN_READ)):
    """Chế độ đồng bộ với webvpn: `enabled` (cầu dao nhận), `two_way` (ERP được sửa và gửi sang). Giao diện dùng để khóa /
    mở công tắc quyền kết nối và các nút thao tác. Cần quyền đọc một khóa `vpn_*` bất kỳ."""
    source = get_source(SOURCE_WEBVPN)
    return success({"enabled": bool(source and source.is_enabled()), "two_way": is_two_way()})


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


@router.get("/activity")
def get_vpn_activity(remote_user_id: int = Query(0, ge=0), server_id: int = Query(0, ge=0),
                     date_from: date | None = Query(None), date_to: date | None = Query(None),
                     user=Depends(require("vpn_session", "read")), db: Session = Depends(get_db),
                     pg: dict = Depends(pagination)):
    """Dòng thời gian hoạt động của mọi người: kết nối máy chủ + đăng nhập / đăng xuất app, mới nhất trước.

    Lọc theo người (`remote_user_id`), máy chủ (`server_id` — có thì bỏ sự kiện app), khoảng ngày Việt Nam
    (`date_from` / `date_to`, tính trọn ngày). Trả kèm `filters` (người / máy chủ có hoạt động trong phạm vi).
    Quyền `vpn_session.read`, lọc phạm vi trên nhân sự ERP của người dùng webvpn. Từ ngày sau Đến ngày → 422.
    """
    if date_from and date_to and date_from > date_to:
        return error("Từ ngày phải trước hoặc bằng Đến ngày", code="vpn_bad_range", status_code=422)
    data = activity_service.list_activity(db, user, get_perm_profile(db, user), remote_user_id=remote_user_id,
                                          server_id=server_id, date_from=date_from, date_to=date_to,
                                          offset=pg["offset"], limit=pg["limit"])
    return success({**data, "page": pg["page"], "page_size": pg["page_size"]})


@router.get("/overview")
def get_vpn_overview(user=Depends(_ANY_VPN_READ), db: Session = Depends(get_db)):
    """Số liệu trang Tổng quan Kế toán: máy chủ, người có quyền, thiết bị, đang kết nối, tình trạng đồng bộ webvpn.

    Cần quyền đọc ít nhất một khóa `vpn_*`. Mỗi khối gác bằng quyền đọc của chính khóa đó, thiếu quyền thì BỎ HẲN khóa
    (`servers` · `access` + `sync` · `devices` · `sessions`); số trong khối lọc theo phạm vi của khóa đó.

    `mode`: `admin` như trên; `personal` khi mọi vai trò cho đọc `vpn_access` / `vpn_device` / `vpn_session` đều ở phạm
    vi `own` và không có `vpn_server` — chỉ trả `me` (tài khoản webvpn của chính người xem, `null` khi chưa khớp). Cả hai
    chế độ đều có `app` (`name`, `download_url` bộ cài app nhân viên; rỗng = chưa cấu hình).
    """
    return success(overview_service.get_overview(db, user, get_perm_profile(db, user)))
