# P3: API đọc bản gương và ghi ý muốn sửa

| | |
|---|---|
| Bản | 2.0 |
| Ngày | 07/12/2026 |
| Trạng thái | Chưa làm |
| Phụ thuộc | P2 |
| Kế hoạch | [plan.md](plan.md) |

Bản 2.0 thay bản 1.0 theo Q6 (webvpn chính): ERP **không** chạy luật cấp quyền. API đọc bản gương, và mọi thao tác sửa chỉ
ghi lên dòng gương + đánh dấu **chờ đẩy** (`sync_state = 2`, `local_changed_at`); P5 đẩy sang, webvpn quyết định, lượt kéo
sau mang kết quả thật về. Webvpn từ chối thì dòng về `sync_state = 3` kèm câu lỗi trong sổ đồng bộ.

## Đường API (`/api/vpn`, tag `Kế toán - VPN`)

| Đường | Quyền | Việc |
|---|---|---|
| `GET /servers` · `GET /servers/{id}` | `vpn_server.read` | máy chủ + phạm vi (`tab_vpn_link` kind 2) + tên miền |
| `POST /servers` · `PATCH /servers/{id}` · `DELETE /servers/{id}` | `vpn_server.create/write/delete` | ghi gương, chờ đẩy |
| `PUT /servers/{id}/scope` | `vpn_server.write` | thay tập liên kết kind 2 (thêm dòng chờ đẩy, xóa mềm dòng bỏ) |
| `GET /access/matrix` | `vpn_access.read` | ma trận: dòng = người dùng webvpn (lọc phạm vi, phân trang tại máy chủ), cột = máy chủ |
| `PUT /access` | `vpn_access.write` | bật / tắt một ô; có dòng rồi thì sửa `is_allowed`, chưa có thì tạo dòng `remote_id` NULL. Cấp ngoài phạm vi (theo luật webvpn) cần `vpn_access.approve`, gửi kèm cờ để webvpn nhận |
| `GET /devices` · `PATCH /devices/{id}` · `DELETE /devices/{id}` | `vpn_device.*` | đổi tên / xóa thiết bị |
| `GET /sessions` · `GET /sessions/active` · `GET /app-sessions` | `vpn_session.read` | chỉ đọc |
| `POST /sessions/{id}/kill` | `vpn_session.delete` | KHÔNG sửa dòng phiên; ghi yêu cầu ngắt vào sổ đồng bộ |
| `GET /blocked-ips` · `POST` · `DELETE /{id}` | `vpn_session.read/delete` | như webvpn (`session:kill`) |
| `GET /remote-users` · `PATCH /remote-users/{id}/match` | `vpn_access.read` / `vpn_access.approve` | xem người webvpn chưa khớp, gán tay sang nhân sự ERP (`match_method = 4`) |
| `GET /sync-status` | một khóa `vpn_*` bất kỳ | đếm dòng chờ đẩy / đẩy lỗi theo bảng, lượt kéo cuối |

Mọi đường: `require(...)` + `apply_scope(...)`, lấy một dòng bằng `get_scoped(...)`, docstring tiếng Việt, ghi
`audit.record(...)` (mã hành động khai ở `core/action_catalog.py`), mọi `String(n)` có `max_length`.

## Đánh dấu chờ đẩy

Bộ nghe `before_flush` trên các model gương (khuôn `legacy_datxe/erp_ownership.py`): cột nghiệp vụ đổi **ngoài** lượt đồng
bộ (`is_sync_in_progress()` sai) thì đặt `sync_state = 2`, `local_changed_at = now`. Cột ánh xạ ERP (`employee_id`,
`company_id`, `erp_id`, `match_method`) và cột dấu vết KHÔNG tính là thay đổi cần đẩy.

## Khớp nhân sự

Hàm `match_remote_user` / `match_remote_org`: theo mã (mã NV ↔ `tab_employee.code`, mã công ty / phòng), lùi về email /
mã số thuế, không khớp thì để 0. Dòng `match_method = 4` (gán tay) không bao giờ bị khớp tự động đè. Chạy mỗi lượt kéo và
khi hồ sơ nhân sự ERP đổi mã / email / công ty (chụp lại `company_id` trên quyền, thiết bị, phiên).

## Nghỉ việc bên ERP

ERP không tự thu hồi (webvpn chính). `lock_linked_users()` ghi một **yêu cầu** vào sổ đồng bộ "nhân sự X đã nghỉ" để P5 đẩy
sang webvpn; webvpn quyết định ngừng tài khoản / thu hồi quyền.

## Vai trò mẫu

| Vai trò | Quyền |
|---|---|
| Kế toán trưởng (mới) | 4 khóa VPN đủ hành động, phạm vi `all`, có `vpn_access.approve` |
| Trưởng phòng (`dept_head`) | thêm `vpn_access` read/write, `vpn_session` read, phạm vi `dept` |

Prod không tự nhận, phải tick tay rồi ghi change-log.

## Tệp

`backend/app/modules/vpn/`: `schema.py`, `service.py`, `matching.py`, `pending_listener.py`, `controller.py`; đăng ký router
ở `main.py`. Sửa `employee/service.py`, `seed.py`, `core/action_catalog.py`. Viết `doc/erp/ke-toan/tai-lieu-ky-thuat/api.md`.

## Bài kiểm

`test/backend/test_vpn_api_cr805.py`: sửa qua API thì dòng thành chờ đẩy, sửa trong lượt đồng bộ thì không; trưởng phòng
không thấy / không bật được người phòng khác; người chưa khớp chỉ phạm vi `all` thấy; gán tay không bị khớp tự động đè;
ngắt phiên không sửa dòng phiên mà ghi sổ. Thêm module vào `test_canh_do_dai_o_chu_cr538.py`.
