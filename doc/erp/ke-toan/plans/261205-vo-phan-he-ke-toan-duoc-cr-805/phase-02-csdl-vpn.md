# P2: Cơ sở dữ liệu VPN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Trạng thái | Chưa làm |
| Phụ thuộc | P1 |
| Kế hoạch | [plan.md](plan.md) |

## Nguyên tắc

- Mọi bảng trỏ vào **nhân sự ERP** bằng `employee_id` (`tab_employee.id`), không có bảng người dùng riêng.
- Trạng thái / loại là **SMALLINT + IntEnum** (luật R2). Bên dego-ketoan đang lưu chữ (`active`, `ended`...), khi đồng bộ thì đổi mã.
- Mỗi bảng có `legacy_id` (id bên dego-ketoan, UNIQUE, cho phép NULL) để P5 khớp hai bên mà không cần bảng ánh xạ riêng.
- Không FK cứng tới bảng nhân sự (theo nếp ERP: id BIGINT, `0` = chưa gán).
- Một migration duy nhất, gọt sạch phần autogenerate trôi dạt.

## Sáu bảng

**`tab_vpn_server`**: máy chủ kế toán (AuditMixin)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| name | String(255) | |
| host | String(255) | |
| port | Integer | mặc định 1433 |
| status | SMALLINT | `VpnServerStatus`: 1 đang chạy · 2 ngừng |
| description | Text | |
| netbird_peer_id, netbird_dst_group_id, netbird_src_group_id, netbird_policy_id | String(64) | giữ nguyên nghĩa bên dego |
| dns_label | String(63) | |
| legacy_id | BIGINT UNIQUE NULL | |

**`tab_vpn_server_scope`**: máy chủ thuộc pháp nhân / phòng ban nào (gộp hai bảng `server_companies` + `server_departments`)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| server_id | BIGINT | |
| dim | SMALLINT | `VpnScopeDim`: 1 pháp nhân · 2 phòng ban |
| value | BIGINT | `tab_company.id` hoặc `tab_department.id` |
| | | UNIQUE(server_id, dim, value) |

**`tab_vpn_server_domain`**: tên miền của máy chủ
`server_id`, `name` String(255) UNIQUE, `is_primary`, `is_auto`, `netbird_zone_id`, `netbird_record_id`, `legacy_id`.

**`tab_vpn_access`**: quyền kết nối (thay `access_grants`)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| employee_id, server_id | BIGINT | UNIQUE(employee_id, server_id) |
| is_allowed | Boolean | thu hồi thì đặt false, không xóa dòng |
| source | SMALLINT | `VpnAccessSource`: 1 tự cấp theo phạm vi · 2 cấp tay · 3 cấp ngoài phạm vi |
| granted_by, granted_at | BIGINT, DateTime | |
| revoked_by, revoked_at | BIGINT, DateTime | |
| revoke_reason | SMALLINT | `VpnRevokeReason`: 1 thu hồi tay · 2 ra ngoài phạm vi · 3 máy chủ ngừng · 4 nghỉ việc |
| legacy_id | BIGINT UNIQUE NULL | |

`source` là cột MỚI so với dego-ketoan: bên đó không biết dòng nào là cấp tay, nên lần thu hẹp phạm vi tự động xóa luôn
quyền cấp ngoại lệ. Ở ERP, thu hồi tự động chỉ đụng dòng `source = 1`.

**`tab_vpn_device`**: thiết bị (peer NetBird) của nhân viên
`employee_id`, `netbird_peer_id` String(64) UNIQUE, `device_name`, `virtual_ip` String(45), `last_seen_at`, `legacy_id`.

**`tab_vpn_session`**: phiên kết nối (do máy ghi, không AuditMixin)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| employee_id, server_id, device_id | BIGINT | |
| status | SMALLINT | `VpnSessionStatus`: 1 đang nối · 2 đã ngắt · 3 bị ngắt tay · 4 mất tín hiệu |
| connected_at, disconnected_at, last_heartbeat_at | DateTime | |
| duration_seconds | Integer | |
| client_ip, client_virtual_ip, server_virtual_ip | String(45) | |
| device_name | String(255) | ảnh chụp lúc nối |
| legacy_id | BIGINT UNIQUE NULL | |
| | | INDEX(employee_id, status), INDEX(server_id, status) |

**Hoãn tới P5:** `app_sessions` (phiên app), `blocked_ips`, `peer_server_labels`. Còn tùy câu hỏi treo 4 ở `plan.md`.

## Bộ mã

File `backend/app/core/vpn_codes.py` khai 5 IntEnum ở trên, theo mẫu `job_run_codes.py`. Thêm một dòng import vào
`code_sets.py`, rồi chạy `python -m scripts.gen_status_ts` trên host (container `api` không có `frontend-v2/`).

## Phạm vi dữ liệu (đổi 4 dòng PUBLIC của P1)

| Khóa | Lọc theo | Cách |
|---|---|---|
| `vpn_access` | pháp nhân / phòng ban **của nhân viên** được cấp | Soi cách các bảng có `employee_id` đang lọc (đơn nghỉ phép) rồi làm theo. Nếu `SCOPE_FIELDS` không nối được sang `tab_employee` thì khai thêm khả năng nối, KHÔNG chép `company_id` vào bảng |
| `vpn_session` | như `vpn_access`, và `owner` = chính nhân viên đó | |
| `vpn_device` | như `vpn_session` | |
| `vpn_server` | pháp nhân / phòng ban trong `tab_vpn_server_scope` | Máy chủ không gán phạm vi thì chỉ người phạm vi `all` thấy |

Việc này cần thêm `ENTITY_MODEL_PATHS` cho 4 khóa, và bài kiểm `test_pham_vi_luat_bat_bien.py`.

## Tệp

- Tạo `backend/app/modules/vpn/model.py` (một phân hệ backend `vpn`, 6 model). Khai trong `core/all_models.py`.
- Tạo `backend/app/core/vpn_codes.py`, sửa `code_sets.py`, sinh lại `frontend-v2/src/shared/constants/statuses.ts`.
- Migration `backend/migrations/versions/<rev>_vpn_tables.py`.
- Sửa `core/scoping.py`, `core/entity_models.py`.
- Bài kiểm: `test/backend/test_vpn_bang_va_pham_vi_cr<NNN>.py` (tạo bảng, UNIQUE, phạm vi lọc đúng theo pháp nhân / phòng ban).

## Xong khi

- [ ] **Trước khi có bảng nào:** gỡ 4 dòng `PUBLIC` của `vpn_*` ở `scoping.py` sang cột thật, gỡ 4 dòng miễn trừ BB-3 ở
  `test_pham_vi_luat_bat_bien.py`, khai `entity_models.py` + `test/backend/scope_factory.py`. Còn `PUBLIC` mà có bảng là
  ai có `vpn_access.read` cũng thấy ma trận quyền của mọi pháp nhân (rà mã duoc-CR-805).
- [ ] Khai query key của phân hệ ở `frontend-v2/src/shared/constants/query-keys.ts` khi có hook gọi API đầu tiên.
- [ ] `alembic upgrade head` chạy sạch, `alembic heads` chỉ một đầu.
- [ ] Bài kiểm phạm vi: người phạm vi `dept` chỉ thấy quyền của nhân viên phòng mình.
- [ ] `gen_status_ts --check` sạch.
