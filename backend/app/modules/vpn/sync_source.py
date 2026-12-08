"""Khai hệ nguồn `webvpn` (dego-ketoan) vào sổ đồng bộ dùng chung `tab_sync_log` (duoc-CR-805).

Webvpn là bên CHÍNH, ERP là bên PHỤ. Webvpn đẩy thay đổi sang cửa nhận `POST /api/sync/webvpn/events` (ký HMAC,
`core/sync_signature.py`); chiều ERP → webvpn làm ở P5 và dùng chung khóa ký này.

Ba khóa cấu hình (sửa nóng trên màn Cấu hình hệ thống, rơi về `.env` khi trống):
* `sync_webvpn_enabled` — cầu dao. TẮT thì cửa nhận từ chối mọi lời gọi, không cần deploy.
* `sync_webvpn_secret`  — khóa ký chung hai đầu, KHÁC NHAU giữa dev và prod, không commit.
* `sync_webvpn_api_base` — gốc API webvpn cho chiều đẩy sang (P5), vd https://apivpn.degoholding.vn
"""
from app.modules.sync_log.registry import SyncSource, register_source

SOURCE_WEBVPN = "webvpn"
#: Lượt nạp ảnh chụp trọn (lượt nạp đầu, sau này là lượt đối chiếu) — `vpn/snapshot_loader.py`.
JOB_LOAD_SNAPSHOT = "load_snapshot"

#: Mã loại sự kiện webvpn gửi sang (tên bảng webvpn ở số ít) → nhãn trên màn Sổ đồng bộ.
WEBVPN_ENTITY_LABELS = {
    "company": "Công ty (webvpn)",
    "department": "Phòng ban (webvpn)",
    "user": "Người dùng (webvpn)",
    "user_company": "Người dùng - công ty",
    "user_department": "Người dùng - phòng ban",
    "server": "Máy chủ kế toán",
    "server_company": "Máy chủ - công ty",
    "server_department": "Máy chủ - phòng ban",
    "company_department": "Công ty - phòng ban",
    "server_domain": "Tên miền máy chủ",
    "access_grant": "Quyền kết nối",
    "device": "Thiết bị VPN",
    "session": "Phiên kết nối",
    "app_session": "Phiên mở app",
    "blocked_ip": "IP bị chặn",
    "peer_server_label": "Nhãn peer máy chủ",
}

#: Cờ cảnh báo riêng của nguồn — dòng sổ THÀNH CÔNG vẫn mang được cờ.
WARN_CONFLICT = "vpn_conflict"           # hai bên cùng sửa, webvpn thắng, bản ERP bị bỏ
WARN_STUB_PARENT = "vpn_stub_parent"     # sự kiện trỏ tới bản ghi cha chưa về, đã dựng dòng tạm
WARN_UNMATCHED = "vpn_unmatched"         # người dùng / tổ chức webvpn chưa khớp được nhân sự ERP

register_source(SyncSource(
    code=SOURCE_WEBVPN,
    label="Webvpn (dego-ketoan)",
    enabled_setting="sync_webvpn_enabled",
    secret_setting="sync_webvpn_secret",
    base_url_setting="sync_webvpn_api_base",
    entities=WEBVPN_ENTITY_LABELS,
    jobs={JOB_LOAD_SNAPSHOT: "Nạp ảnh chụp dữ liệu webvpn"},
    extra_warnings={
        WARN_CONFLICT: "Hai bên cùng sửa, giữ bản webvpn",
        WARN_STUB_PARENT: "Bản ghi cha chưa về, đã dựng dòng tạm",
        WARN_UNMATCHED: "Chưa khớp được nhân sự ERP",
    },
))
