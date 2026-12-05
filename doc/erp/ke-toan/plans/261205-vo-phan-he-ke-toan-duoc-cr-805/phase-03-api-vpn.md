# P3: API VPN và luật cấp quyền

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Trạng thái | Chưa làm |
| Phụ thuộc | P2 |
| Kế hoạch | [plan.md](plan.md) |

## Phạm vi

API quản trị cho web ERP. **Không** có API cho app máy bàn (app vẫn gọi dego-ketoan, quyết định Q3). **Không** gọi
NetBird ở phase này (câu hỏi treo 2 của `plan.md`).

## Đường API (`/api/vpn`, tag `Kế toán - VPN`)

| Đường | Quyền | Việc |
|---|---|---|
| `GET /servers` · `GET /servers/{id}` | `vpn_server.read` | danh sách / chi tiết, kèm phạm vi + tên miền |
| `POST /servers` · `PATCH /servers/{id}` · `DELETE /servers/{id}` | `vpn_server.create/write/delete` | |
| `PUT /servers/{id}/scope` | `vpn_server.write` | thay danh sách pháp nhân / phòng ban |
| `GET /access/matrix` | `vpn_access.read` | ma trận: dòng = nhân viên (lọc, phân trang tại máy chủ), cột = máy chủ |
| `PUT /access` | `vpn_access.write` | bật / tắt một ô `{employee_id, server_id, allowed, allow_out_of_scope}` |
| `GET /access/out-of-scope` | `vpn_access.read` | quyền đang bật nhưng đã ra ngoài phạm vi |
| `GET /devices` · `DELETE /devices/{id}` | `vpn_device.read/delete` | |
| `GET /sessions` · `GET /sessions/active` | `vpn_session.read` | |
| `POST /sessions/{id}/kill` | `vpn_session.delete` | ở P3 chỉ đổi trạng thái trong ERP; ngắt thật cần P5 |

Mọi đường: `require(...)` + `apply_scope(...)`, lấy một dòng bằng `get_scoped(...)`, trả `success(...)`, có docstring
tiếng Việt, ghi `audit.record(...)` với mã hành động khai ở `core/action_catalog.py`.

## Luật cấp quyền (chép từ dego-ketoan, sửa ba lỗi đã thấy)

1. **Khớp phạm vi**: máy chủ khớp nhân viên theo phòng ban trước, rồi tới pháp nhân. Máy chủ không gán phạm vi coi là
   "chưa phân loại". Nhân viên kiêm nhiệm (`tab_employee_concurrent` có `counts_scope`) được tính như thành viên.
2. **Ngoài phạm vi**: từ chối với mã lỗi riêng, trừ khi gửi `allow_out_of_scope=true` VÀ có `vpn_access.approve`.
   Dòng được ghi `source = 3`.
3. **Ai được cấp cho ai**: thay rank vai trò của dego bằng phạm vi ERP. Người được `vpn_access.write` ở phạm vi `dept` chỉ
   cấp được cho nhân viên phòng mình (trưởng phòng); phạm vi `all` thì cấp cho mọi người (kế toán trưởng).
4. **Tự cấp mặc định**: khi tạo máy chủ hoặc mở rộng phạm vi máy chủ, tạo dòng `source = 1` cho nhân viên khớp phạm vi.
   Khi thu hẹp phạm vi, thu hồi chỉ các dòng `source = 1` (dego đang thu hồi cả quyền cấp tay: lỗi số 1).
5. **Máy chủ ngừng**: thu hồi mọi dòng, `revoke_reason = 3`.
6. **Nghỉ việc**: móc vào `lock_linked_users()` trong `employee/service.py`, cạnh `_revoke_bot_access`. Thu hồi mọi quyền
   với `revoke_reason = 4`. Bật lại nhân viên KHÔNG tự trả quyền (dego đang trả: lỗi số 2).
7. **Đổi phòng ban / pháp nhân**: ERP chưa có hook. Thêm một lời gọi đánh giá lại phạm vi ở `update_employee` khi
   `company_id` / `department_id` đổi (dego không áp quyền mặc định khi nhập Excel: lỗi số 3, phía ERP gọi chung một hàm
   cho cả tạo tay lẫn nhập).

Sau mỗi lần sửa quyền: `perm_cache_clear` không cần (đây là dữ liệu nghiệp vụ, không phải vai trò).

## Vai trò mẫu (`STD_ROLES` trong `seed.py`)

| Vai trò | Quyền |
|---|---|
| Kế toán trưởng | 4 khóa VPN đủ hành động, phạm vi `all`, có `vpn_access.approve` |
| Trưởng phòng (đã có) | thêm `vpn_access` read/write, `vpn_session` read, phạm vi `dept` |

Prod không tự nhận, phải tick tay rồi ghi change-log.

## Tệp

`backend/app/modules/vpn/` thêm `schema.py` (mọi `String(n)` có `max_length`), `service.py`, `access_rules.py` (luật 1 đến 5,
tách riêng cho dễ kiểm), `controller.py`. Đăng ký router trong `main.py`. Sửa `employee/service.py` (luật 6, 7), `seed.py`,
`core/action_catalog.py`. Viết `doc/erp/ke-toan/tai-lieu-ky-thuat/api.md`.

## Bài kiểm

`test/backend/test_vpn_cap_quyen_cr<NNN>.py`: khớp phạm vi, ngoài phạm vi cần `approve`, trưởng phòng không cấp được cho
phòng khác, thu hẹp phạm vi không đụng quyền cấp tay, nghỉ việc thu hồi hết, bật lại không trả quyền, máy chủ ngừng thu hồi hết.
Thêm module vào `test_canh_do_dai_o_chu_cr538.py`.
