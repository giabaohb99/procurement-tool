"""Bộ mã phân hệ Kế toán › Phân quyền kết nối (duoc-CR-805) — bản gương VPN của webvpn (dego-ketoan).

Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG. Webvpn lưu trạng thái bằng CHỮ (`active`, `ended`…); ERP lưu SMALLINT (luật R2), nên
mỗi bộ có thêm bảng dịch `*_BY_TEXT` cho mã đồng bộ dùng lúc kéo về và đẩy sang. Thêm giá trị mới bên webvpn mà quên khai
ở đây thì bài kiểm `test_vpn_bang_guong_cr805.py` (so với danh sách chữ webvpn đang dùng) đỏ.

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`.
Thiết kế: doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-02-csdl-vpn.md
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class VpnSyncState(IntEnum):
    """Dòng gương đang khớp webvpn hay còn thay đổi của ERP chưa sang — cột `sync_state` của mọi bảng `tab_vpn_*`."""

    SYNCED = 1        # hai bên khớp nhau
    PENDING_PUSH = 2  # người dùng ERP vừa sửa, chờ lượt đẩy sang webvpn
    PUSH_FAILED = 3   # lỗi TẠM (webvpn không trả lời, hết giờ, 5xx) — lượt đẩy sau thử lại
    PUSH_REJECTED = 4  # webvpn từ chối HẲN (sai dữ liệu, trùng khóa bên kia) — thôi thử lại, chờ người sửa; câu lỗi
    #                    nguyên văn ở dòng sổ `last_sync_log_id`. Người sửa lại trên ERP thì dòng về chờ đẩy (2).


class VpnOrgKind(IntEnum):
    """Loại tổ chức trong `tab_vpn_remote_org` (webvpn tách hai bảng `companies` / `departments`, ERP gộp một)."""

    COMPANY = 1
    DEPARTMENT = 2


class VpnLinkKind(IntEnum):
    """Loại liên kết trong `tab_vpn_link` — gộp năm bảng nối nhiều-nhiều của webvpn."""

    USER_ORG = 1            # người dùng ↔ công ty / phòng ban (`user_companies`, `user_departments`)
    SERVER_ORG = 2          # máy chủ ↔ công ty / phòng ban được dùng (`server_companies`, `server_departments`)
    COMPANY_DEPARTMENT = 3  # công ty ↔ phòng ban (`company_departments`)


class VpnMatchMethod(IntEnum):
    """Cách dòng gương được khớp sang bản ghi ERP (nhân sự / pháp nhân / phòng ban)."""

    UNMATCHED = 1  # chưa khớp được — cột ánh xạ = 0
    BY_CODE = 2    # trùng mã nhân viên / mã công ty / mã phòng
    BY_ALT_KEY = 3  # trùng khóa phụ: email (người) hoặc mã số thuế (công ty)
    MANUAL = 4     # người dùng ERP gán tay — lượt đồng bộ sau KHÔNG tự khớp đè


class VpnActiveStatus(IntEnum):
    """Đang dùng / ngừng — máy chủ, người dùng, công ty bên webvpn (cùng cặp chữ `active` / `inactive`)."""

    ACTIVE = 1
    INACTIVE = 2


class VpnUserStatus(IntEnum):
    """Trạng thái tài khoản BÊN WEBVPN — có thêm `suspended` (tạm khóa) mà máy chủ / công ty không có."""

    ACTIVE = 1
    INACTIVE = 2
    SUSPENDED = 3


class VpnRemoteRole(IntEnum):
    """Vai trò của người dùng BÊN WEBVPN (chỉ để hiển thị; quyền trên ERP vẫn theo ma trận vai trò ERP)."""

    ADMIN = 1
    DIRECTOR = 2
    CHIEF_ACCOUNTANT = 3
    MANAGER = 4
    STAFF = 5


class VpnSessionStatus(IntEnum):
    """Trạng thái phiên kết nối VPN tới máy chủ (`tab_vpn_session.status`)."""

    ACTIVE = 1  # đang nối
    ENDED = 2   # nhân viên ngắt, hoặc mất tín hiệu nên webvpn tự ngắt
    KILLED = 3  # người quản trị ngắt tay


class VpnAppSessionStatus(IntEnum):
    """Trạng thái một lần mở app máy bàn (`tab_vpn_app_session.status`)."""

    ACTIVE = 1
    ENDED = 2
    LOST = 3  # app không gửi tín hiệu nữa, webvpn tự đóng


class VpnLogoutReason(IntEnum):
    """Lý do đóng phiên app (`tab_vpn_app_session.logout_reason`, NULL khi còn mở)."""

    EXPLICIT = 1
    APP_EXIT = 2
    LOST_CONNECTION = 3


VPN_SYNC_STATE_LABELS = {VpnSyncState.SYNCED: "Đã khớp webvpn", VpnSyncState.PENDING_PUSH: "Chờ đẩy sang webvpn",
                         VpnSyncState.PUSH_FAILED: "Đẩy sang webvpn lỗi, sẽ thử lại",
                         VpnSyncState.PUSH_REJECTED: "Webvpn từ chối, cần sửa"}
VPN_ORG_KIND_LABELS = {VpnOrgKind.COMPANY: "Công ty", VpnOrgKind.DEPARTMENT: "Phòng ban"}
VPN_LINK_KIND_LABELS = {VpnLinkKind.USER_ORG: "Người dùng - tổ chức", VpnLinkKind.SERVER_ORG: "Máy chủ - tổ chức",
                        VpnLinkKind.COMPANY_DEPARTMENT: "Công ty - phòng ban"}
VPN_MATCH_METHOD_LABELS = {VpnMatchMethod.UNMATCHED: "Chưa khớp", VpnMatchMethod.BY_CODE: "Khớp theo mã",
                           VpnMatchMethod.BY_ALT_KEY: "Khớp theo email / mã số thuế", VpnMatchMethod.MANUAL: "Gán tay"}
VPN_ACTIVE_STATUS_LABELS = {VpnActiveStatus.ACTIVE: "Đang dùng", VpnActiveStatus.INACTIVE: "Ngừng"}
VPN_USER_STATUS_LABELS = {VpnUserStatus.ACTIVE: "Đang dùng", VpnUserStatus.INACTIVE: "Ngừng",
                          VpnUserStatus.SUSPENDED: "Tạm khóa"}
VPN_REMOTE_ROLE_LABELS = {VpnRemoteRole.ADMIN: "Quản trị", VpnRemoteRole.DIRECTOR: "Giám đốc",
                          VpnRemoteRole.CHIEF_ACCOUNTANT: "Kế toán trưởng", VpnRemoteRole.MANAGER: "Trưởng phòng",
                          VpnRemoteRole.STAFF: "Nhân viên"}
VPN_SESSION_STATUS_LABELS = {VpnSessionStatus.ACTIVE: "Đang nối", VpnSessionStatus.ENDED: "Đã ngắt",
                             VpnSessionStatus.KILLED: "Bị ngắt tay"}
VPN_APP_SESSION_STATUS_LABELS = {VpnAppSessionStatus.ACTIVE: "Đang mở", VpnAppSessionStatus.ENDED: "Đã thoát",
                                 VpnAppSessionStatus.LOST: "Mất kết nối"}
VPN_LOGOUT_REASON_LABELS = {VpnLogoutReason.EXPLICIT: "Đăng xuất", VpnLogoutReason.APP_EXIT: "Thoát app",
                            VpnLogoutReason.LOST_CONNECTION: "Mất kết nối"}

#  Bảng dịch CHỮ webvpn → số ERP. Chiều đẩy sang thì đảo ngược bằng `text_of(...)`.
#  Nguồn chữ: dego-ketoan/server/app/models (cột String(20) / String(30)) và bảng `roles.name` của webvpn.
#  Máy chủ + công ty: đúng hai chữ (schema webvpn `^(active|inactive)$`).
REMOTE_ACTIVE_STATUS_BY_TEXT = {"active": VpnActiveStatus.ACTIVE, "inactive": VpnActiveStatus.INACTIVE}
#  Người dùng: thêm `suspended` (schema webvpn `^(active|inactive|suspended)$`). Thiếu nó thì tài khoản tạm khóa kéo về
#  thành "đang dùng", và đẩy ngược sang là MỞ KHÓA tài khoản bên kia (rà mã duoc-CR-805 P2).
REMOTE_USER_STATUS_BY_TEXT = {"active": VpnUserStatus.ACTIVE, "inactive": VpnUserStatus.INACTIVE,
                              "suspended": VpnUserStatus.SUSPENDED}
REMOTE_ROLE_BY_TEXT = {"admin": VpnRemoteRole.ADMIN, "director": VpnRemoteRole.DIRECTOR,
                       "chief_accountant": VpnRemoteRole.CHIEF_ACCOUNTANT, "manager": VpnRemoteRole.MANAGER,
                       "staff": VpnRemoteRole.STAFF}
REMOTE_SESSION_STATUS_BY_TEXT = {"active": VpnSessionStatus.ACTIVE, "ended": VpnSessionStatus.ENDED,
                                 "killed": VpnSessionStatus.KILLED}
REMOTE_APP_SESSION_STATUS_BY_TEXT = {"active": VpnAppSessionStatus.ACTIVE, "ended": VpnAppSessionStatus.ENDED,
                                     "lost": VpnAppSessionStatus.LOST}
REMOTE_LOGOUT_REASON_BY_TEXT = {"explicit": VpnLogoutReason.EXPLICIT, "app_exit": VpnLogoutReason.APP_EXIT,
                                "lost_connection": VpnLogoutReason.LOST_CONNECTION}


def text_of(by_text: dict, code: int) -> str:
    """Đảo bảng dịch: số ERP → chữ webvpn (chiều đẩy sang). Số lạ thì trả chuỗi rỗng để nơi gọi chặn, không đoán."""
    for text, value in by_text.items():
        if int(value) == int(code):
            return text
    return ""


def _register(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name)
                                          for k, v in labels.items()]))


VPN_SYNC_STATE_SET = _register("vpn_sync_state", "Trạng thái đồng bộ webvpn", VPN_SYNC_STATE_LABELS)
VPN_ORG_KIND_SET = _register("vpn_org_kind", "Loại tổ chức webvpn", VPN_ORG_KIND_LABELS)
VPN_LINK_KIND_SET = _register("vpn_link_kind", "Loại liên kết webvpn", VPN_LINK_KIND_LABELS)
VPN_MATCH_METHOD_SET = _register("vpn_match_method", "Cách khớp sang ERP", VPN_MATCH_METHOD_LABELS)
VPN_ACTIVE_STATUS_SET = _register("vpn_active_status", "Trạng thái dùng (webvpn)", VPN_ACTIVE_STATUS_LABELS)
VPN_USER_STATUS_SET = _register("vpn_user_status", "Trạng thái tài khoản webvpn", VPN_USER_STATUS_LABELS)
VPN_REMOTE_ROLE_SET = _register("vpn_remote_role", "Vai trò bên webvpn", VPN_REMOTE_ROLE_LABELS)
VPN_SESSION_STATUS_SET = _register("vpn_session_status", "Trạng thái phiên kết nối VPN", VPN_SESSION_STATUS_LABELS)
VPN_APP_SESSION_STATUS_SET = _register("vpn_app_session_status", "Trạng thái phiên app kết nối",
                                       VPN_APP_SESSION_STATUS_LABELS)
VPN_LOGOUT_REASON_SET = _register("vpn_logout_reason", "Lý do đóng app kết nối", VPN_LOGOUT_REASON_LABELS)
