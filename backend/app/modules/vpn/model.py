"""Bảng gương VPN của webvpn (dego-ketoan) — phân hệ Kế toán › Phân quyền kết nối (duoc-CR-805 P2).

Mười một bảng, chiều đồng bộ ghi đầu mỗi lớp (← chỉ kéo về · ⇄ hai chiều). Thiết kế đủ (vì sao gộp bảng, vì sao không
UNIQUE cột nghiệp vụ, cột nào không đẩy sang): doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-02-csdl-vpn.md

Luật chung:
* Nối nội bộ bằng id ERP (`server_id` = `tab_vpn_server.id`, `remote_user_id` = `tab_vpn_remote_user.id`), id webvpn chỉ
  nằm ở `remote_id`. Không FK cứng, theo nếp ERP (0 = chưa gán).
* `employee_id` / `company_id` trên quyền, thiết bị, phiên là ẢNH CHỤP từ `tab_vpn_remote_user` mỗi lượt đồng bộ — chỉ để
  `apply_scope` lọc theo pháp nhân / phòng ban của nhân sự ERP (khuôn quỹ phép). 0 = người webvpn chưa khớp nhân sự ERP.
* Không UNIQUE cột nghiệp vụ (tên miền, IP, peer): webvpn giữ luật duy nhất; bản gương chỉ đánh index.
"""
from datetime import datetime

from sqlalchemy import (BigInteger, Boolean, DateTime, Index, Integer, SmallInteger, String, UniqueConstraint,
                        func)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin
from app.core.vpn_codes import VpnActiveStatus, VpnMatchMethod, VpnRemoteRole, VpnUserStatus

from .sync_mixin import VpnSyncMixin


def _remote_id() -> Mapped[int | None]:
    """id bên webvpn; NULL = dòng ERP tạo, chưa đẩy sang (MySQL cho nhiều NULL trong cột UNIQUE)."""
    return mapped_column(BigInteger, nullable=True)


# ── Gương tổ chức và người dùng của webvpn ────────────────────────────────────

class VpnRemoteOrg(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """← Công ty + phòng ban bên webvpn (gộp `companies` và `departments`). Cột `erp_id` là ánh xạ của ERP, không đẩy."""

    __tablename__ = "tab_vpn_remote_org"

    remote_id: Mapped[int | None] = _remote_id()
    #  `VpnOrgKind`. Mặc định 0 (không phải mã hợp lệ) có chủ ý: quên gán thì lộ ra ngay, không âm thầm thành "công ty".
    kind: Mapped[int] = mapped_column(SmallInteger, default=0)
    code: Mapped[str] = mapped_column(String(50), default="", index=True)
    name: Mapped[str] = mapped_column(String(255), default="")
    tax_code: Mapped[str] = mapped_column(String(20), default="")  # chỉ công ty
    remote_status: Mapped[int] = mapped_column(SmallInteger, default=int(VpnActiveStatus.ACTIVE))
    #  `tab_company.id` (kind 1) hoặc `tab_department.id` (kind 2); 0 = chưa khớp.
    erp_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    match_method: Mapped[int] = mapped_column(SmallInteger, default=int(VpnMatchMethod.UNMATCHED))

    #  id công ty và id phòng ban bên webvpn trùng dải số → khóa khớp là CẶP (loại, id).
    __table_args__ = (UniqueConstraint("kind", "remote_id", name="uq_vpn_remote_org_kind_remote"),)


class VpnRemoteUser(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """← Người dùng webvpn. KHÔNG chép mật khẩu / token. `employee_id`, `company_id`, `match_method` là cột ERP."""

    __tablename__ = "tab_vpn_remote_user"

    remote_id: Mapped[int | None] = _remote_id()
    employee_code: Mapped[str] = mapped_column(String(50), default="", index=True)
    full_name: Mapped[str] = mapped_column(String(255), default="")
    email: Mapped[str] = mapped_column(String(255), default="", index=True)
    phone: Mapped[str] = mapped_column(String(20), default="")
    title: Mapped[str] = mapped_column(String(100), default="")
    remote_role: Mapped[int] = mapped_column(SmallInteger, default=int(VpnRemoteRole.STAFF))
    remote_status: Mapped[int] = mapped_column(SmallInteger, default=int(VpnUserStatus.ACTIVE))  # có Tạm khóa
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)  # tab_employee.id; 0 = chưa khớp
    company_id: Mapped[int] = mapped_column(BigInteger, default=0)  # pháp nhân chính của nhân sự ERP, chụp mỗi lượt
    match_method: Mapped[int] = mapped_column(SmallInteger, default=int(VpnMatchMethod.UNMATCHED))
    #  Mã băm mật khẩu (argon2) của webvpn, MÃ HÓA thêm bằng khóa Fernet của ERP (`app_settings.encrypt`) — chép về để
    #  ngày ngắt webvpn ERP tự kiểm được mật khẩu cũ (anh Được 08/12/2026: "đồng bộ luôn mk"). Một chiều webvpn → ERP.
    #  KHÔNG API / nhật ký / sổ đồng bộ / trợ lý AI nào được đọc cột này; rỗng = chưa nhận.
    password_hash_enc: Mapped[str] = mapped_column(String(512), default="")
    #  Phiên bản token của app nhân viên khi ERP trả lời app (`modules/vpn_app`): đăng xuất / đổi mật khẩu tăng số này,
    #  mọi token cũ (mang `ver` cũ) bị từ chối. Cột của ERP, không đồng bộ.
    app_token_version: Mapped[int] = mapped_column(Integer, default=0)

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_remote_user_remote"),)


class VpnLink(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Mọi liên kết nhiều-nhiều của webvpn (`VpnLinkKind`). Bên kia là khóa ghép nên không có `remote_id`.

    kind 1 người dùng - tổ chức: left = `tab_vpn_remote_user.id` · kind 2 máy chủ - tổ chức: left = `tab_vpn_server.id`
    · kind 3 công ty - phòng ban: left = tổ chức loại công ty. `right_id` luôn là `tab_vpn_remote_org.id`.
    """

    __tablename__ = "tab_vpn_link"

    kind: Mapped[int] = mapped_column(SmallInteger, default=0)  # VpnLinkKind; 0 = quên gán, lộ ra ngay
    left_id: Mapped[int] = mapped_column(BigInteger, default=0)
    right_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)

    __table_args__ = (UniqueConstraint("kind", "left_id", "right_id", name="uq_vpn_link_kind_left_right"),)


# ── Máy chủ ───────────────────────────────────────────────────────────────────

class VpnServer(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Máy chủ phần mềm kế toán. Phạm vi pháp nhân / phòng ban nằm ở `tab_vpn_link` kind 2."""

    __tablename__ = "tab_vpn_server"

    remote_id: Mapped[int | None] = _remote_id()
    name: Mapped[str] = mapped_column(String(255), default="")
    host: Mapped[str] = mapped_column(String(255), default="")
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)  # webvpn mặc định 1433 (SQL Server)
    status: Mapped[int] = mapped_column(SmallInteger, default=int(VpnActiveStatus.ACTIVE))
    description: Mapped[str] = mapped_column(String(255), default="")
    netbird_dst_group_id: Mapped[str] = mapped_column(String(255), default="")
    netbird_src_group_id: Mapped[str] = mapped_column(String(255), default="")
    netbird_policy_id: Mapped[str] = mapped_column(String(255), default="")
    netbird_peer_id: Mapped[str] = mapped_column(String(255), default="")
    dns_label: Mapped[str] = mapped_column(String(255), default="")

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_server_remote"),)


class VpnServerDomain(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Tên miền của máy chủ. `name` chỉ index (webvpn giữ luật duy nhất toàn hệ)."""

    __tablename__ = "tab_vpn_server_domain"

    remote_id: Mapped[int | None] = _remote_id()
    server_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    name: Mapped[str] = mapped_column(String(255), default="", index=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    is_auto: Mapped[bool] = mapped_column(Boolean, default=False)
    netbird_zone_id: Mapped[str] = mapped_column(String(255), default="")
    netbird_record_id: Mapped[str] = mapped_column(String(255), default="")

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_server_domain_remote"),)


# ── Quyền kết nối và thiết bị ─────────────────────────────────────────────────

class VpnAccess(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Quyền nối VPN của một người vào một máy chủ (thay `access_grants`). Thu hồi = `is_allowed` false, giữ dòng.

    UNIQUE(người, máy chủ) là CHỦ Ý: ERP cấp một ô đang chờ đẩy mà webvpn cũng vừa tạo cùng ô thì lượt kéo phải GỘP vào
    dòng ERP (điền `remote_id`), không đẻ dòng thứ hai.
    """

    __tablename__ = "tab_vpn_access"

    remote_id: Mapped[int | None] = _remote_id()
    remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    server_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    is_allowed: Mapped[bool] = mapped_column(Boolean, default=True)
    granted_by_remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    granted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)

    __table_args__ = (
        UniqueConstraint("remote_id", name="uq_vpn_access_remote"),
        UniqueConstraint("remote_user_id", "server_id", name="uq_vpn_access_user_server"),
    )


class VpnDevice(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Máy của nhân viên đã ghi danh NetBird. ERP chỉ đổi tên / xóa; ghi danh luôn đi từ app máy bàn qua webvpn."""

    __tablename__ = "tab_vpn_device"

    remote_id: Mapped[int | None] = _remote_id()
    remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    netbird_peer_id: Mapped[str] = mapped_column(String(255), default="", index=True)
    device_name: Mapped[str] = mapped_column(String(255), default="")
    virtual_ip: Mapped[str] = mapped_column(String(45), default="")
    last_seen: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_device_remote"),)


# ── Phiên và vận hành ─────────────────────────────────────────────────────────

class VpnSession(Base, VpnSyncMixin):
    """← Phiên kết nối VPN (máy ghi, không AuditMixin). Ngắt từ ERP = đẩy YÊU CẦU qua sổ đồng bộ, không sửa dòng này."""

    __tablename__ = "tab_vpn_session"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    remote_id: Mapped[int | None] = _remote_id()
    remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    server_id: Mapped[int] = mapped_column(BigInteger, default=0)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)  # VpnSessionStatus
    connected_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    disconnected_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    client_ip: Mapped[str] = mapped_column(String(45), default="")
    client_virtual_ip: Mapped[str] = mapped_column(String(45), default="")
    server_virtual_ip: Mapped[str] = mapped_column(String(45), default="")
    netbird_peer_id: Mapped[str] = mapped_column(String(255), default="")
    device_name: Mapped[str] = mapped_column(String(255), default="")  # ảnh chụp lúc nối

    __table_args__ = (
        UniqueConstraint("remote_id", name="uq_vpn_session_remote"),
        Index("ix_vpn_session_employee_status", "employee_id", "status"),
        Index("ix_vpn_session_server_status", "server_id", "status"),
        Index("ix_vpn_session_status_connected", "status", "connected_at"),
        #  Khớp lại người dùng sang nhân sự ERP thì phải chụp lại `employee_id` / `company_id` mọi phiên của người đó.
        Index("ix_vpn_session_remote_user", "remote_user_id"),
    )


class VpnAppSession(Base, VpnSyncMixin):
    """← Một lần mở app máy bàn (máy ghi). Cùng khóa quyền `vpn_session`, cùng cột lọc phạm vi."""

    __tablename__ = "tab_vpn_app_session"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    remote_id: Mapped[int | None] = _remote_id()
    remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    device_name: Mapped[str] = mapped_column(String(255), default="")
    client_ip: Mapped[str] = mapped_column(String(45), default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1)  # VpnAppSessionStatus
    logout_reason: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)  # VpnLogoutReason; NULL khi còn mở
    logged_in_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    logged_out_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("remote_id", name="uq_vpn_app_session_remote"),
        Index("ix_vpn_app_session_employee_status", "employee_id", "status"),
        Index("ix_vpn_app_session_remote_user", "remote_user_id"),
        #  Lượt kéo lấy lại các phiên app ĐANG MỞ bên ERP (bảng không có `updated_at` bên kia).
        Index("ix_vpn_app_session_status_login", "status", "logged_in_at"),
    )


class VpnBlockedIp(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ IP bị chặn khỏi webvpn (kể cả trang đăng nhập của app). Gác bằng `vpn_session.delete` như webvpn."""

    __tablename__ = "tab_vpn_blocked_ip"

    remote_id: Mapped[int | None] = _remote_id()
    ip: Mapped[str] = mapped_column(String(45), default="", index=True)
    reason: Mapped[str] = mapped_column(String(255), default="")
    blocked_by_remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_blocked_ip_remote"),)


class VpnPeerLabel(Base, AuditMixin, SoftDeleteMixin, VpnSyncMixin):
    """⇄ Đánh dấu một peer NetBird là MÁY CHỦ (chỉ để màn Thiết bị lọc, không ảnh hưởng quyền)."""

    __tablename__ = "tab_vpn_peer_label"

    remote_id: Mapped[int | None] = _remote_id()
    netbird_peer_id: Mapped[str] = mapped_column(String(255), default="", index=True)
    labeled_by_remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0)

    __table_args__ = (UniqueConstraint("remote_id", name="uq_vpn_peer_label_remote"),)
