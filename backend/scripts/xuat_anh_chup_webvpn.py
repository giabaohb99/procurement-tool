"""Xuất CHỈ ĐỌC ảnh chụp dữ liệu quản lý máy chủ của webvpn (dego-ketoan) ra JSON (duoc-CR-805).

Script này chạy BÊN WEBVPN, trong container `dego-ketoan-backend` (dùng chính cấu hình DB của nó, không in mật khẩu DB ra
đâu), KHÔNG chạy trong ERP. Phiên DB đặt `READ ONLY`: lỡ có câu ghi thì MySQL chặn. Không lấy token, khóa; `password_hash` (argon2) lấy để ERP cất bản mã hóa (08/12/2026).

    ssh -i ~/.ssh/id_ed25519_vps -p 51251 degosysadmin@180.93.2.176 \\
        'docker exec -i dego-ketoan-backend python -' < backend/scripts/xuat_anh_chup_webvpn.py > /tmp/<thư mục riêng>/snapshot.json

Rồi nạp vào ERP bằng `scripts/nap_vpn_tu_webvpn.py` (chạy `--dry-run` trước). Tệp ảnh chụp có email / số điện thoại:
để ngoài repo, xóa sau khi nạp.
"""
import json
import sys
from datetime import date, datetime

from sqlalchemy import text

from app.core.database import SessionLocal  # module của WEBVPN, không phải của ERP

QUERIES = {
    "company": "SELECT id, code, name, tax_code, status, updated_at FROM companies",
    "department": "SELECT id, code, name, updated_at FROM departments",
    #  Người dùng chỉ để ERP ÁNH XẠ id webvpn → nhân sự ERP (không đồng bộ người dùng). Vai trò lấy TÊN.
    #  `password_hash` (argon2) đi kèm từ 08/12/2026 để ERP cất bản mã hóa (ngày ngắt webvpn kiểm được mật khẩu cũ).
    "user": ("SELECT u.id, u.employee_code, u.full_name, u.email, u.phone, u.title, u.status, r.name AS role, "
             "u.password_hash, u.updated_at FROM users u JOIN roles r ON r.id = u.role_id"),
    "server": ("SELECT id, name, host, port, status, description, netbird_dst_group_id, netbird_src_group_id, "
               "netbird_policy_id, netbird_peer_id, dns_label, updated_at FROM servers"),
    "server_domain": ("SELECT id, server_id, name, is_primary, is_auto, netbird_zone_id, netbird_record_id, updated_at "
                      "FROM server_domains"),
    "server_company": "SELECT server_id, company_id FROM server_companies",
    "server_department": "SELECT server_id, department_id FROM server_departments",
    "access_grant": "SELECT id, employee_id, server_id, allowed, granted_by, granted_at FROM access_grants",
    "device": "SELECT id, employee_id, netbird_peer_id, device_name, virtual_ip, last_seen, updated_at FROM devices",
    "session": ("SELECT id, employee_id, server_id, connected_at, disconnected_at, duration_seconds, client_ip, "
                "client_virtual_ip, server_virtual_ip, netbird_peer_id, device_name, status, last_heartbeat_at "
                "FROM sessions"),
    "app_session": ("SELECT id, employee_id, device_name, client_ip, logged_in_at, logged_out_at, last_heartbeat_at, "
                    "status, logout_reason FROM app_sessions"),
    "blocked_ip": "SELECT id, ip, reason, blocked_by, updated_at FROM blocked_ips",
    "peer_server_label": "SELECT id, netbird_peer_id, labeled_by, updated_at FROM peer_server_labels",
}


def to_plain(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (bytes, bytearray)):
        return bool(value[0]) if len(value) == 1 else value.decode()
    return value


def main() -> None:
    db = SessionLocal()
    db.execute(text("SET SESSION TRANSACTION READ ONLY"))
    db.execute(text("START TRANSACTION READ ONLY"))
    out = {"exported_at": to_plain(db.execute(text("SELECT UTC_TIMESTAMP(6)")).scalar()), "tables": {}}
    for name, sql in QUERIES.items():
        out["tables"][name] = [{k: to_plain(v) for k, v in row._mapping.items()} for row in db.execute(text(sql))]
        print(f"{name}: {len(out['tables'][name])}", file=sys.stderr)
    db.rollback()
    json.dump(out, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":   # `python -` (đọc từ stdin) cũng là __main__
    main()
