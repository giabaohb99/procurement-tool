"""Đường THAO TÁC quản trị VPN trên ERP (đồng bộ hai chiều, duoc-CR-805): ngắt phiên, chặn IP, máy chủ, tên miền.

Mỗi đường gửi NGAY một lệnh sang webvpn và trả kết quả cho người bấm (`admin_service`). Lỗi chung của cả nhóm:

* 409 `vpn_one_way` — đang đồng bộ một chiều (tắt ô "Đồng bộ hai chiều với webvpn") hoặc chưa cấu hình webvpn;
* 502 `vpn_unavailable` — không gọi được webvpn, lệnh CHƯA chạy;
* 422 `vpn_rejected` — webvpn từ chối, câu lý do của webvpn nằm trong `message`, mã lý do trong `details.code`;
* 404 — không có dòng / ngoài phạm vi / dòng chưa từng đồng bộ sang webvpn;
* 422 `vpn_account_invalid` — hồ sơ nhân sự chưa đủ để cấp tài khoản VPN (đường `/accounts`).
"""
import ipaddress

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import error, success

from . import account_service, admin_service
from .overview_service import is_personal_view
from .account_service import VpnAccountInvalid
from .command_client import VpnOneWay, VpnRejected, VpnUnavailable
from .write_service import VpnWriteNotFound

router = APIRouter(prefix="/api/vpn", tags=["Kế toán - VPN"])

MAX_SCOPE_IDS = 100


def _run(action, done_message: str):
    """Chạy một thao tác gửi lệnh, đổi các lỗi đã biết thành phong bì lỗi có câu báo rõ."""
    try:
        action()
    except VpnOneWay:
        return error("Đang đồng bộ một chiều (webvpn → ERP) hoặc chưa cấu hình webvpn: bật Đồng bộ hai chiều ở Cấu hình "
                     "hệ thống để thao tác trên ERP", code="vpn_one_way", status_code=409)
    except VpnUnavailable as exc:
        return error(f"Chưa gửi được sang webvpn, thử lại sau: {exc}", code="vpn_unavailable", status_code=502)
    except VpnRejected as exc:
        return error(f"Webvpn từ chối: {exc.message}", code="vpn_rejected", status_code=422, details={"code": exc.code})
    except VpnAccountInvalid as exc:
        return error(exc.message, code="vpn_account_invalid", status_code=422)
    except VpnWriteNotFound:
        return error("Không tìm thấy, ngoài phạm vi được sửa, hoặc chưa đồng bộ sang webvpn", code="not_found",
                     status_code=404)
    except admin_service.VpnRevokePending:
        return error("Đã đóng phiên nhưng chưa gỡ được quyền mạng trên NetBird; hệ thống tự gỡ lại trong khoảng 15 giây",
                     code="vpn_revoke_pending", status_code=502)
    return success(None, message=done_message)


# ── Phiên kết nối + chặn IP ─────────────────────────────────────────────────

@router.post("/sessions/{session_id}/kill")
def kill_vpn_session(session_id: int, user=Depends(require("vpn_session", "write")), db: Session = Depends(get_db)):
    """Ngắt một phiên kết nối đang mở (webvpn gỡ đường nối NetBird của phiên đó).

    Quyền `vpn_session.write`, phạm vi GHI (`get_scoped`; ngoài phạm vi → 404). Phiên đã kết thúc → 422 `vpn_rejected`.
    """
    profile = get_perm_profile(db, user)
    return _run(lambda: admin_service.kill_session(db, user, profile, session_id), "Đã ngắt phiên kết nối")


class BlockIpBody(BaseModel):
    ip: str = Field(min_length=2, max_length=45)
    reason: str = Field(default="", max_length=255)

    @field_validator("ip")
    @classmethod
    def check_ip(cls, value: str) -> str:
        try:
            return str(ipaddress.ip_address(value.strip()))
        except ValueError as exc:
            raise ValueError("Địa chỉ IP không hợp lệ") from exc


@router.get("/blocked-ips")
def get_vpn_blocked_ips(user=Depends(require("vpn_session", "read")), db: Session = Depends(get_db)):
    """Danh sách IP đang bị chặn đăng nhập VPN (bản gương webvpn), mới nhất trước. Quyền `vpn_session.read`.

    Danh sách là của CẢ công ty nên người chỉ có phạm vi của mình (Tổng quan bản nhân viên) bị chặn 403.
    """
    if is_personal_view(get_perm_profile(db, user)):
        return error("Danh sách IP bị chặn chỉ dành cho người quản lý phiên kết nối", code="forbidden", status_code=403)
    return success(admin_service.list_blocked_ips(db))


@router.post("/blocked-ips")
def post_vpn_blocked_ip(body: BlockIpBody, user=Depends(require("vpn_session", "write")),
                        db: Session = Depends(get_db)):
    """Chặn một địa chỉ IP: webvpn từ chối đăng nhập / kết nối từ IP đó. Quyền `vpn_session.write`."""
    return _run(lambda: admin_service.block_ip(db, user, body.ip, body.reason.strip()), f"Đã chặn IP {body.ip}")


@router.delete("/blocked-ips/{block_id}")
def delete_vpn_blocked_ip(block_id: int, user=Depends(require("vpn_session", "write")),
                          db: Session = Depends(get_db)):
    """Bỏ chặn một địa chỉ IP. Quyền `vpn_session.write`."""
    return _run(lambda: admin_service.unblock_ip(db, user, block_id), "Đã bỏ chặn IP")


# ── Máy chủ + tên miền ──────────────────────────────────────────────────────

class ServerCreateBody(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    host: str = Field(min_length=1, max_length=255)
    port: int | None = Field(default=None, ge=1, le=65535)
    description: str = Field(default="", max_length=255)
    #  Id công ty / phòng ban BẢN GƯƠNG (`GET /api/vpn/orgs`). Webvpn bắt buộc ít nhất một công ty.
    company_ids: list[int] = Field(min_length=1, max_length=MAX_SCOPE_IDS)
    department_ids: list[int] = Field(default_factory=list, max_length=MAX_SCOPE_IDS)


class ServerUpdateBody(BaseModel):
    """Chỉ trường được gửi mới đổi; danh sách phạm vi gửi lên là THAY TOÀN BỘ."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    host: str | None = Field(default=None, min_length=1, max_length=255)
    port: int | None = Field(default=None, ge=1, le=65535)
    description: str | None = Field(default=None, max_length=255)
    #  Bộ mã `vpn_active_status`: 1 đang dùng · 2 ngừng (webvpn thu hồi mọi quyền và ngắt phiên của máy đó).
    status: int | None = Field(default=None, ge=1, le=2)
    #  Mã peer NetBird của máy MISA (ô Thiết bị ở trang chi tiết); chuỗi rỗng = bỏ gắn.
    netbird_peer_id: str | None = Field(default=None, max_length=255)
    #  Rỗng được (gỡ hết công ty = máy "chưa phân loại", như webvpn) — chỉ khi TẠO webvpn mới bắt ít nhất một công ty.
    company_ids: list[int] | None = Field(default=None, max_length=MAX_SCOPE_IDS)
    department_ids: list[int] | None = Field(default=None, max_length=MAX_SCOPE_IDS)


class DomainBody(BaseModel):
    #  NHÃN (`misa`), không phải tên miền đầy đủ — webvpn ghép với vùng DNS đã cấu hình.
    label: str = Field(min_length=1, max_length=63)


@router.get("/orgs")
def get_vpn_orgs(user=Depends(require("vpn_server", "read")), db: Session = Depends(get_db)):
    """Công ty / phòng ban bên webvpn (bản gương) cho ô chọn phạm vi máy chủ. Quyền `vpn_server.read`."""
    return success(admin_service.list_orgs(db))


@router.post("/servers")
def post_vpn_server(body: ServerCreateBody, user=Depends(require("vpn_server", "create")),
                    db: Session = Depends(get_db)):
    """Thêm máy chủ kế toán: webvpn tạo nhóm / chính sách NetBird và tự cấp quyền cho người thuộc phạm vi.

    Quyền `vpn_server.create`. Id công ty / phòng ban không có bên webvpn → 404.
    """
    fields = body.model_dump()
    return _run(lambda: admin_service.create_server(db, user, fields), f"Đã thêm máy chủ {body.name}")


@router.patch("/servers/{server_id}")
def patch_vpn_server(server_id: int, body: ServerUpdateBody, user=Depends(require("vpn_server", "write")),
                     db: Session = Depends(get_db)):
    """Sửa máy chủ kế toán (tên, thiết bị NetBird, địa chỉ, cổng, mô tả, trạng thái, phạm vi công ty / phòng ban).

    Quyền `vpn_server.write`. Ngừng máy chủ = webvpn thu hồi mọi quyền vào máy và ngắt phiên đang mở; đổi phạm vi =
    webvpn thu hồi người rơi ra và tự cấp cho người mới vào.
    """
    fields = body.model_dump(exclude_unset=True)
    return _run(lambda: admin_service.update_server(db, user, server_id, fields), "Đã lưu máy chủ")


@router.delete("/servers/{server_id}")
def delete_vpn_server(server_id: int, user=Depends(require("vpn_server", "delete")), db: Session = Depends(get_db)):
    """Xóa máy chủ kế toán (webvpn dọn NetBird, xóa quyền / phiên / tên miền của máy). Quyền `vpn_server.delete`."""
    return _run(lambda: admin_service.delete_server(db, user, server_id), "Đã xóa máy chủ")


@router.post("/servers/{server_id}/domains")
def post_vpn_server_domain(server_id: int, body: DomainBody, user=Depends(require("vpn_server", "write")),
                           db: Session = Depends(get_db)):
    """Thêm tên miền cho máy chủ (nhãn, webvpn tạo bản ghi DNS). Quyền `vpn_server.write`."""
    label = body.label.strip()
    return _run(lambda: admin_service.attach_domain(db, user, server_id, label), "Đã thêm tên miền")


@router.post("/servers/{server_id}/domains/{domain_id}/primary")
def post_vpn_server_domain_primary(server_id: int, domain_id: int, user=Depends(require("vpn_server", "write")),
                                   db: Session = Depends(get_db)):
    """Đặt một tên miền làm tên hiển thị chính của máy chủ. Quyền `vpn_server.write`."""
    return _run(lambda: admin_service.set_primary_domain(db, user, server_id, domain_id), "Đã đặt tên miền chính")


@router.delete("/servers/{server_id}/domains/{domain_id}")
def delete_vpn_server_domain(server_id: int, domain_id: int, user=Depends(require("vpn_server", "write")),
                             db: Session = Depends(get_db)):
    """Gỡ một tên miền khỏi máy chủ (webvpn xóa bản ghi DNS). Quyền `vpn_server.write`."""
    return _run(lambda: admin_service.detach_domain(db, user, server_id, domain_id), "Đã gỡ tên miền")


# ── Cấp tài khoản app VPN cho nhân sự ERP ───────────────────────────────────

class AccountCreateBody(BaseModel):
    employee_id: int = Field(ge=1)


@router.get("/accounts/candidates")
def get_vpn_account_candidates(user=Depends(require("vpn_access", "create")), db: Session = Depends(get_db)):
    """Nhân sự ERP đang làm để chọn cấp tài khoản app VPN, kèm lý do chưa cấp được.

    Quyền `vpn_access.create`; danh sách lọc theo phạm vi XEM `employee` của người bấm. `blocker` rỗng = cấp được;
    khác rỗng = đã có tài khoản / thiếu email / công ty hoặc phòng ban chưa có bên webvpn.
    """
    return success(account_service.list_candidates(db, user, get_perm_profile(db, user)))


@router.post("/accounts")
def post_vpn_account(body: AccountCreateBody, user=Depends(require("vpn_access", "create")),
                     db: Session = Depends(get_db)):
    """Cấp tài khoản app VPN cho một nhân sự ERP (webvpn tạo người dùng, cấy quyền mặc định, gửi mail đặt mật khẩu).

    Quyền `vpn_access.create`, nhân sự phải trong phạm vi XEM `employee` (ngoài phạm vi → 404). Hồ sơ chưa đủ → 422
    `vpn_account_invalid`. Người mới hiện ở ma trận Quyền kết nối sau vài giây (webvpn bắn sự kiện về).
    """
    profile = get_perm_profile(db, user)
    return _run(lambda: account_service.create_account(db, user, profile, body.employee_id),
                "Đã cấp tài khoản VPN, webvpn đã gửi mail đặt mật khẩu cho nhân sự")
