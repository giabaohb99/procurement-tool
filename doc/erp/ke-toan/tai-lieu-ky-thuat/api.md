# TÀI LIỆU API — KẾ TOÁN

| | |
|---|---|
| Bản | 1.5 |
| Ngày | 07/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

Mã backend: `vpn`

**Tra tham số đầy đủ:** trang `/api/docs` (chỉ mở ở dev `https://deverp.degoholding.vn/api/docs` và local
`http://localhost:8000/api/docs`; prod tắt), nhóm (tag) `Kế toán - VPN`. Tệp này giữ phần Swagger không nói được:
**quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| POST | `/api/sync/webvpn/events` | Nhận một lô sự kiện thay đổi từ webvpn và áp vào bản gương VPN của ERP. | công khai | — | Máy chủ webvpn (dego-ketoan) |
| PUT | `/api/vpn/access` | Bật / tắt quyền nối một máy chủ kế toán cho một nhân sự (công tắc ở ma trận Quyền kết nối). | `vpn_access.write` | `get_scoped` action write (ngoài phạm vi → 404) | tự dò: v2 `accounting` |
| PUT | `/api/vpn/access/bulk` | Cấp / thu quyền kết nối HÀNG LOẠT: mọi cặp người × máy chủ đã chọn ở ma trận Quyền kết nối. | `vpn_access.write` (+ `vpn_access.approve` khi `allow_out_of_scope`) | phạm vi GHI từng người (`get_scoped`); người ngoài phạm vi bị bỏ qua, đếm `not_found`; ≤ 200 người, ≤ 500 ô; một chiều → 409 | v2 `accounting` thanh chọn của màn Quyền kết nối |
| GET | `/api/vpn/access/matrix` | Ma trận quyền kết nối: mỗi dòng một người dùng webvpn, mỗi cột một máy chủ (chỉ đọc). Kèm `server_id` và có `vpn_session.read` thì mỗi dòng có `session` (phiên đang mở tới máy đó); `connected=true/false` lọc người đang / không kết nối tới máy đó. | `vpn_access.read` | `apply_scope` trên nhân sự ERP của người dùng webvpn | tự dò: v2 `accounting` |
| POST | `/api/vpn/accounts` | Cấp tài khoản app VPN cho một nhân sự ERP (webvpn tạo người dùng, cấy quyền mặc định, gửi mail đặt mật khẩu). | `vpn_access.create` | nhân sự trong phạm vi XEM `employee` (`get_scoped`, ngoài → 404); hồ sơ chưa đủ → 422 `vpn_account_invalid`; gửi lệnh `user.create` sang webvpn | v2 `accounting` nút Cấp tài khoản VPN ở màn Quyền kết nối |
| GET | `/api/vpn/accounts/candidates` | Nhân sự ERP đang làm để chọn cấp tài khoản app VPN, kèm lý do chưa cấp được. | `vpn_access.create` | `apply_scope` trên `employee` (phạm vi XEM nhân sự của người bấm) | v2 `accounting` hộp Cấp tài khoản VPN |
| GET | `/api/vpn/activity` | Dòng thời gian hoạt động của mọi người: kết nối máy chủ + đăng nhập / đăng xuất app, mới nhất trước. | `vpn_session.read` | `apply_scope` trên cả phiên kết nối lẫn phiên app; ô lọc chỉ liệt kê người / máy chủ có hoạt động trong phạm vi | tự dò: v2 `accounting` |
| GET | `/api/vpn/blocked-ips` | Danh sách IP đang bị chặn đăng nhập VPN (bản gương webvpn), mới nhất trước. | `vpn_session.read` | không lọc (danh sách IP chặn toàn hệ); người chỉ có phạm vi `own` → 403 | tự dò: v2 `accounting` |
| POST | `/api/vpn/blocked-ips` | Chặn một địa chỉ IP: webvpn từ chối đăng nhập / kết nối từ IP đó. | `vpn_session.write` | không lọc; gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| DELETE | `/api/vpn/blocked-ips/{block_id}` | Bỏ chặn một địa chỉ IP. | `vpn_session.write` | không lọc; gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| GET | `/api/vpn/devices` | Thiết bị VPN (máy của nhân viên đã ghi danh NetBird), lần thấy gần nhất trước. | `vpn_device.read` | `apply_scope` (như trên) | không còn màn gọi (màn Thiết bị đổi sang `/peers`) |
| GET | `/api/vpn/peers` | Danh sách thiết bị NetBird (tên, loại máy chủ / thiết bị, người dùng, IP, trạng thái, OS, phiên bản, lần cuối online) đọc từ ảnh chụp trong ERP, chụp lại ngay nếu gọi được webvpn. | `vpn_device.read` | không lọc (cả công ty); người chỉ có phạm vi `own` → 403; trả `{items, captured_at, live, error}` — webvpn không trả lời vẫn 200 với `live = false` và lần chụp gần nhất (bảng `tab_vpn_peer`, Celery chụp mỗi 5 phút) | v2 `accounting` màn Thiết bị |
| PUT | `/api/vpn/peers/{peer_id}/name` | Đổi tên một thiết bị NetBird (lệnh `peer.rename` sang webvpn). | `vpn_device.write` | không lọc; phạm vi `own` → 403; gửi lệnh sang webvpn | v2 `accounting` màn Thiết bị |
| DELETE | `/api/vpn/peers/{peer_id}` | Xóa thiết bị khỏi NetBird (lệnh `peer.delete`); máy phải enroll lại mới kết nối được. | `vpn_device.delete` | không lọc; phạm vi `own` → 403; gửi lệnh sang webvpn | v2 `accounting` màn Thiết bị |
| GET | `/api/vpn/orgs` | Công ty / phòng ban bên webvpn (bản gương) cho ô chọn phạm vi máy chủ. | `vpn_server.read` | không lọc (danh mục tổ chức webvpn) | tự dò: v2 `accounting` |
| GET | `/api/vpn/overview` | Số liệu trang Tổng quan Kế toán: máy chủ, người có quyền, thiết bị, đang kết nối, tình trạng đồng bộ webvpn. | một trong: `vpn_access.read` / `vpn_server.read` / `vpn_device.read` / `vpn_session.read` | mỗi khối gác bằng quyền đọc của khóa đó (thiếu quyền = bỏ hẳn khóa), số lọc `apply_scope` của khóa đó; máy chủ không lọc. Mọi quyền đọc `vpn_*` chỉ ở phạm vi `own` (không có `vpn_server`) → `mode = personal`, chỉ trả `me` (tài khoản webvpn của chính mình) + `app` (link tải app) | tự dò: v2 `accounting` |
| GET | `/api/vpn/people/{remote_user_id}` | Chi tiết một nhân sự trên webvpn: quyền theo máy chủ, máy chủ đang kết nối, lịch sử đăng nhập app (thiết bị, IP), lịch sử kết nối máy chủ, danh sách thiết bị, tổng hợp IP. | `vpn_access.read` | `get_scoped` (ngoài phạm vi → 404); phần phiên / thiết bị theo phạm vi khóa của nó | tự dò: v2 `accounting` |
| GET | `/api/vpn/servers` | Danh sách máy chủ kế toán (bản gương webvpn) kèm tên miền, phạm vi pháp nhân / phòng ban, số người có quyền. | `vpn_server.read` | không lọc (`PUBLIC` có lý do) | tự dò: v2 `accounting` |
| POST | `/api/vpn/servers` | Thêm máy chủ kế toán: webvpn tạo nhóm / chính sách NetBird và tự cấp quyền cho người thuộc phạm vi. | `vpn_server.create` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| PATCH | `/api/vpn/servers/{server_id}` | Sửa máy chủ kế toán (tên, địa chỉ, cổng, mô tả, trạng thái, phạm vi công ty / phòng ban). | `vpn_server.write` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| DELETE | `/api/vpn/servers/{server_id}` | Xóa máy chủ kế toán (webvpn dọn NetBird, xóa quyền / phiên / tên miền của máy). | `vpn_server.delete` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| POST | `/api/vpn/servers/{server_id}/domains` | Thêm tên miền cho máy chủ (nhãn, webvpn tạo bản ghi DNS). | `vpn_server.write` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| DELETE | `/api/vpn/servers/{server_id}/domains/{domain_id}` | Gỡ một tên miền khỏi máy chủ (webvpn xóa bản ghi DNS). | `vpn_server.write` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| POST | `/api/vpn/servers/{server_id}/domains/{domain_id}/primary` | Đặt một tên miền làm tên hiển thị chính của máy chủ. | `vpn_server.write` | không lọc (`PUBLIC`); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| GET | `/api/vpn/sessions` | Phiên kết nối VPN, mới nhất trước; `status` lọc theo bộ mã `vpn_session_status` (0 = tất cả). | `vpn_session.read` | `apply_scope` (như trên) | chưa màn nào gọi (màn Phiên kết nối dùng `/api/vpn/activity` từ 07/12/2026) |
| POST | `/api/vpn/sessions/{session_id}/kill` | Ngắt một phiên kết nối đang mở (webvpn gỡ đường nối NetBird của phiên đó). | `vpn_session.write` | `get_scoped` action write (ngoài phạm vi → 404); gửi lệnh sang webvpn | tự dò: v2 `accounting` |
| GET | `/api/vpn/sync-mode` | Chế độ đồng bộ với webvpn: `enabled` (cầu dao nhận), `two_way` (ERP được sửa và gửi sang). | một trong: `vpn_access.read` / `vpn_server.read` / `vpn_device.read` / `vpn_session.read` | không lọc (cờ hệ thống) | tự dò: v2 `accounting` |

Cửa nhận ghi *công khai* ở cột Quyền vì không có vé người dùng; nó gác bằng chữ ký HMAC + cầu dao (§3, §6.1).
Các đường `GET /api/vpn/*` đọc bản gương; `PUT /api/vpn/access` ghi ERP rồi gửi lệnh sang webvpn ngay ở nền (vòng định kỳ mỗi phút vá chỗ hở) — hợp đồng lệnh ở §7. Chế độ MỘT chiều (tắt ô **Đồng bộ hai chiều với webvpn** ở Cấu hình) thì `PUT` trả 409.

## 2. Dữ liệu vào / ra chính

Xem §6 (hợp đồng cửa nhận).

## 3. Lỗi riêng của phân hệ

| Mã HTTP | Khi nào | Câu báo |
|---|---|---|
| 401 `sync_unauthorized` | Sai chữ ký, lệch giờ quá 5 phút, sai `X-Sync-Source`, cầu dao `sync_webvpn_enabled` tắt, chưa cấu hình khóa | Lý do ngắn, cố ý không nói sai ở đâu. KHÔNG ghi gì xuống DB |
| 400 `sync_bad_body` | Thân không phải JSON, thiếu mảng `events`, mảng rỗng, quá 200 sự kiện | |
| 411 / 413 | Thiếu `Content-Length` / thân quá 2MB — chặn TRƯỚC khi đọc thân | Chia lô nhỏ hơn |
| 409 `vpn_one_way` | `PUT /api/vpn/access` khi đang đồng bộ một chiều | Bật Đồng bộ hai chiều ở Cấu hình hệ thống, hoặc sửa quyền ở webvpn |
| 502 `vpn_unavailable` | Thao tác gửi lệnh (ngắt phiên, chặn IP, máy chủ, tên miền) mà không gọi được webvpn | Lệnh CHƯA chạy, bấm lại sau |
| 422 `vpn_rejected` | Webvpn nhận lệnh nhưng từ chối; lý do của webvpn trong `message`, mã trong `details.code` (`not_found`, `conflict`, `bad_request`, `validation_error`, `out_of_scope_grant`, lỗi NetBird) | Ví dụ thêm tên miền khi máy chủ chưa gắn thiết bị |
| 403 `forbidden` | `PUT /api/vpn/access` có `allow_out_of_scope` mà thiếu `vpn_access.approve` | |
| 422 `vpn_bad_range` | `GET /api/vpn/activity` có Từ ngày sau Đến ngày | |
| 200, từng sự kiện `status = 4` | Một sự kiện sai dữ liệu (chữ trạng thái lạ, chuỗi dài quá cột, thiếu `remote_id`) | Câu lỗi nguyên văn trong `message` và trong sổ đồng bộ |

## 4. Bộ lọc danh sách

`GET /api/vpn/activity`: `remote_user_id`, `server_id` (có thì bỏ sự kiện đăng nhập / đăng xuất app vì app không gắn
máy chủ), `date_from` / `date_to` dạng `yyyy-mm-dd` tính theo **ngày Việt Nam** trọn ngày (máy chủ đổi sang UTC), `page`,
`page_size`. Gộp ba loại sự kiện bằng `UNION ALL` và phân trang ngay trong SQL. Các bộ lọc ma trận quyền ở `/access/matrix`.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 05/12/2026 | duoc-CR-805 | Tạo tệp, chưa có đường |
| 07/12/2026 | duoc-CR-805 | Thêm cửa nhận `POST /api/sync/webvpn/events` |
| 07/12/2026 | duoc-CR-805 | Thêm `PUT /api/vpn/access`: gạt công tắc quyền kết nối — ghi ERP, chờ gửi sang webvpn |
| 07/12/2026 | duoc-CR-805 | Thêm `GET /api/vpn/people/{remote_user_id}`: chi tiết một nhân sự (quyền, đang kết nối, lịch sử đăng nhập app, lịch sử kết nối, thiết bị, IP) |
| 07/12/2026 | duoc-CR-805 | `/access/matrix` thêm `session` (phiên đang mở tới máy `server_id`) và bộ lọc `connected` để tab Người có quyền của máy chủ bày phiên và nút Ngắt trong cùng một bảng, bỏ chế độ Đang kết nối riêng |
| 07/12/2026 | duoc-CR-805 | Thêm 4 đường đọc `GET /api/vpn/servers`, `/access/matrix` (lọc công ty / phòng ban / máy chủ), `/devices`, `/sessions` |
| 07/12/2026 | duoc-CR-805 | Đồng bộ HAI CHIỀU: ERP gửi lệnh `access_grant.set` sang webvpn (§7); thêm `GET /api/vpn/sync-mode`; `PUT /api/vpn/access` trả 409 khi một chiều |
| 08/12/2026 | duoc-CR-805 | Sự kiện `user` mang `password_hash`; ERP cất bản mã hóa Fernet (`password_hash_enc`), một chiều webvpn → ERP |
| 08/12/2026 | duoc-CR-805 | `GET /api/vpn/peers` đọc ảnh chụp `tab_vpn_peer` (không còn 502 khi webvpn tắt), trả `{items, captured_at, live, error}` |
| 08/12/2026 | duoc-CR-805 | Thêm `POST /api/vpn/accounts` + `GET /api/vpn/accounts/candidates`: cấp tài khoản app VPN cho nhân sự ERP (lệnh `user.create`, vai trò Nhân viên, mật khẩu ban đầu = mã NV) |
| 07/12/2026 | duoc-CR-805 | Thêm thao tác gửi lệnh sang webvpn: ngắt phiên, chặn / bỏ chặn IP (`/blocked-ips`), thêm / sửa / ngừng / xóa máy chủ, thêm / đặt chính / gỡ tên miền; `GET /api/vpn/orgs`; `PUT /api/vpn/access` gửi NGAY, trả `push`, nhận `allow_out_of_scope` |
| 07/12/2026 | duoc-CR-805 | Thêm `GET /api/vpn/overview`: số liệu trang Tổng quan (máy chủ, người có quyền, đang kết nối, đăng nhập hôm nay, thiết bị, đồng bộ webvpn) |
| 07/12/2026 | duoc-CR-805 | Thêm `GET /api/vpn/activity`: dòng thời gian Hoạt động của mọi người (màn Phiên kết nối); `GET /api/vpn/sessions` không còn màn gọi |
| 07/12/2026 | duoc-CR-805 | `PATCH /api/vpn/servers/{id}` nhận thêm `netbird_peer_id` (ô Thiết bị ở trang chi tiết máy chủ) và cho gỡ hết công ty (`company_ids: []`); `GET /api/vpn/servers` trả thêm `netbird_peer_id` và `domains[].is_auto` |
| 07/12/2026 | duoc-CR-805 | Thêm `PUT /api/vpn/access/bulk`: cấp / thu quyền hàng loạt, mỗi ô đi đúng đường gạt lẻ, gửi webvpn theo lô 100 lệnh, trả số đếm + mọi ô lỗi kèm id |
| 07/12/2026 | duoc-CR-805 | Màn Thiết bị theo trang Thiết bị webvpn: thêm `GET /api/vpn/peers` (đọc sống NetBird qua `GET {webvpn}/erp-sync/peers` ký HMAC), `PUT /api/vpn/peers/{peer_id}/name`, `DELETE /api/vpn/peers/{peer_id}` (lệnh `peer.rename` / `peer.delete`) |
| 07/12/2026 | duoc-CR-805 | Sau rà mã: bắt buộc `occurred_at` (chốt thứ tự), chạy lại sự kiện cùng mã khi lần trước lỗi, chặn thân > 2MB, lọc ô bí mật khỏi sổ, không đồng bộ người dùng |
| 08/12/2026 | duoc-CR-805 | Thêm 17 đường app nhân viên VPN ở GỐC tên miền (§8) + đường phát hành bản app; `POST /api/vpn/sessions/{id}/kill` tự đóng phiên do ERP mở (gỡ peer NetBird ngay, không qua webvpn) |
| 09/12/2026 | duoc-CR-805 | Thêm `GET /auth/google/config` + `POST /auth/google`: app nhân viên đăng nhập bằng Google (§8) |

## 6. Hợp đồng cửa nhận — dành cho bên viết webvpn

Webvpn là bên CHÍNH. Mỗi khi một dòng đổi bên đó (tạo, sửa, xóa), webvpn bắn sự kiện sang ERP. ERP áp vào bản gương;
hai bên cùng sửa thì bản webvpn thắng.

### 6.1. Ký

```
X-Sync-Source:    webvpn
X-Sync-Timestamp: <giây Unix lúc gửi>
X-Sync-Signature: hex(HMAC-SHA256(SYNC_WEBVPN_SECRET, "<timestamp>./api/sync/webvpn/events.<nguyên văn body>"))
```

Ký trên đúng chuỗi body gửi đi (đừng ký một bản JSON rồi gửi bản khác). Đồng hồ hai máy lệch quá 5 phút là bị từ chối.
Khóa đặt ở `.env` hai đầu (ERP: `SYNC_WEBVPN_SECRET` hoặc màn Cấu hình hệ thống), dev khác prod.

### 6.2. Thân yêu cầu

```json
{"events": [
  {"event_id": "chuỗi duy nhất ≤ 64 ký tự", "occurred_at": "2026-12-07T01:00:00Z",
   "entity": "server", "action": "upsert", "remote_id": 7,
   "data": {"id": 7, "name": "MISA Cty A", "host": "10.0.0.7", "port": 1433, "status": "active",
            "updated_at": "2026-12-07T00:59:00"}}
]}
```

- Tối đa **200 sự kiện** và **2MB** một lần, bắt buộc header `Content-Length`. `action`: `upsert` (tạo hoặc sửa, gửi
  NGUYÊN dòng) hoặc `delete`.
- **`occurred_at` BẮT BUỘC**, giờ UTC tới **micro giây** (lúc thay đổi được commit bên webvpn). ERP dùng nó chốt thứ tự:
  sự kiện cũ hơn bản đã áp bị bỏ qua (`status = 5`), nên lệnh tạo cũ gửi lại sau lệnh xóa không làm dòng sống lại.
- `event_id` chống trùng. Mỗi lần dòng đổi phải là mã MỚI. Gửi lại CÙNG mã: lần trước thành công / bỏ qua thì ERP trả lại
  kết quả cũ (`status = 5`, đúng `local_id`); lần trước LỖI hoặc còn treo quá 5 phút thì ERP chạy lại.
- `remote_id` = id của dòng bên webvpn. Bảng nối (không có id riêng) để `null`, khóa nằm trong `data`.
- `data` đặt tên cột y như model webvpn. Khóa thừa bị bỏ qua. **Đừng gửi token, khóa NetBird**. Khóa có chữ `password` /
  `hash` / `token` / `secret` / `key` luôn bị bỏ trước khi ghi sổ đồng bộ. Riêng sự kiện `user` **gửi kèm `password_hash`**
  (argon2, từ 08/12/2026): ERP cất bản MÃ HÓA Fernet ở `tab_vpn_remote_user.password_hash_enc` để ngày ngắt webvpn kiểm
  được mật khẩu cũ; không API nào trả cột đó; sự kiện thiếu khóa này thì ERP giữ bản đang có.
- **Không đồng bộ người dùng** (anh Được chốt 07/12/2026, ERP dùng nhân sự của mình): sự kiện `user` / `company` /
  `department` chỉ để ERP biết id webvpn ứng với nhân sự / pháp nhân / phòng ban nào (khớp theo mã NV / mã công ty / mã
  phòng, lùi về email / mã số thuế); `user_company`, `user_department`, `company_department` được nhận rồi bỏ qua.
- Giờ: chuỗi ISO; không múi giờ thì hiểu là UTC (như cột DATETIME bên webvpn).
- Không cần đúng thứ tự: quyền tới trước người dùng thì ERP dựng dòng tạm, sự kiện người dùng tới sau điền vào.
- Xóa dây chuyền (ON DELETE CASCADE) bên webvpn KHÔNG cần gửi từng dòng con: ERP tự xóa theo khi nhận `delete` của
  người dùng / máy chủ / công ty / phòng ban.

### 6.3. Loại sự kiện và khóa `data` ERP đọc

| `entity` | Bảng webvpn | Khóa trong `data` |
|---|---|---|
| `company` | `companies` | `code`, `name`, `tax_code`, `status` (`active` / `inactive`) |
| `department` | `departments` | `code`, `name` |
| `user` | `users` | `employee_code`, `full_name`, `email`, `phone`, `title`, `role` (**TÊN** vai trò: `admin` / `director` / `chief_accountant` / `manager` / `staff`), `status` (`active` / `inactive` / `suspended`), `password_hash` (argon2, ERP cất bản mã hóa) |
| `server` | `servers` | `name`, `host`, `port`, `status`, `description`, `netbird_dst_group_id`, `netbird_src_group_id`, `netbird_policy_id`, `netbird_peer_id`, `dns_label` |
| `server_domain` | `server_domains` | `server_id`, `name`, `is_primary`, `is_auto`, `netbird_zone_id`, `netbird_record_id` |
| `access_grant` | `access_grants` | `employee_id`, `server_id`, `allowed`, `granted_by`, `granted_at` |
| `device` | `devices` | `employee_id`, `netbird_peer_id`, `device_name`, `virtual_ip`, `last_seen` |
| `session` | `sessions` | `employee_id`, `server_id`, `status` (`active` / `ended` / `killed`), `connected_at`, `disconnected_at`, `last_heartbeat_at`, `duration_seconds`, `client_ip`, `client_virtual_ip`, `server_virtual_ip`, `netbird_peer_id`, `device_name` |
| `app_session` | `app_sessions` | `employee_id`, `device_name`, `client_ip`, `status` (`active` / `ended` / `lost`), `logout_reason` (`explicit` / `app_exit` / `lost_connection` / null), `logged_in_at`, `logged_out_at`, `last_heartbeat_at` |
| `blocked_ip` | `blocked_ips` | `ip`, `reason`, `blocked_by` |
| `peer_server_label` | `peer_server_labels` | `netbird_peer_id`, `labeled_by` |
| `server_company` / `server_department` | bảng nối | `server_id` + `company_id` / `department_id` |
| `user_company` / `user_department` / `company_department` | bảng nối | ERP nhận rồi bỏ qua (`status = 5`) |

Mọi bảng có `updated_at` thì gửi kèm (ERP giữ làm mốc). `employee_id` / `granted_by` / `blocked_by` / `labeled_by` là id
**người dùng webvpn**; `employee_id` của quyền / thiết bị / phiên và `server_id` của quyền / phiên / tên miền là BẮT BUỘC
(thiếu thì sự kiện lỗi, không chèn dòng mồ côi). Phiên chỉ đổi nhịp tim (`last_heartbeat_at`) thì ERP bỏ qua — không cần bắn mỗi 5 giây.

### 6.4. Câu trả lời và gửi lại

```json
{"success": true, "message": "Đã xử lý 2 sự kiện", "data": {"results": [
  {"event_id": "…", "status": 3, "local_id": 41, "sync_log_id": 9001, "message": "Đã tạo"},
  {"event_id": "…", "status": 4, "local_id": 0, "sync_log_id": 9002, "message": "Giá trị lạ status='paused' …"}
]}}
```

| `status` | Nghĩa | Bên gửi làm gì |
|---|---|---|
| 3 | Đã áp | xong |
| 5 | Bỏ qua (trùng `event_id`, không có gì đổi, hoặc giữ bản ERP đang chờ đẩy) | xong |
| 4 | Lỗi dữ liệu / lỗi hệ thống | sửa rồi gửi lại với `event_id` MỚI; lỗi hệ thống thì gửi lại y nguyên |
| HTTP 401 / 400 / 5xx / mất kết nối | Cả lô chưa vào | gửi lại cả lô, giãn cách tăng dần (vd 10 giây, 1 phút, 5 phút…) |

Cửa nhận không bảo đảm nhận được mọi thứ (webvpn hoặc ERP có thể sập lúc bắn). P5 thêm một lượt **đối chiếu trọn**
định kỳ để vá chỗ hở; webhook là đường chính, đối chiếu là lưới an toàn.

Mã nguồn: `backend/app/modules/vpn/webhook_controller.py`, `inbound_service.py`, `inbound_mappers.py`, `inbound_refs.py`,
`matching.py`, `sync_source.py`. Bài kiểm: `test/backend/test_vpn_webhook_cr805.py`.

## 7. Lệnh ERP gửi sang webvpn (đồng bộ hai chiều)

Chỉ chạy khi bật ô **Đồng bộ hai chiều với webvpn** (`sync_webvpn_two_way`) cùng cầu dao, khóa và địa chỉ webvpn ở §6.
Webvpn phải đặt `ERP_SYNC_MODE=two_way`; đặt `one_way` thì webvpn trả 409 `one_way_mode` và ERP ghi ô thành *gửi lỗi*.

- **Gọi:** `POST {sync_webvpn_api_base}/erp-sync/commands`, ký y như §6.1 nhưng `X-Sync-Source: erp`, đường ký là
  `/erp-sync/commands`. Tối đa 100 lệnh một lô.
- **Loại lệnh** (webvpn chạy qua đúng service của nó; kết quả `applied` kèm id vừa tạo / vừa đụng):

  | `type` | `data` (id webvpn) | Khóa kết quả thêm |
  |---|---|---|
  | `access_grant.set` | `user_id, server_id, allowed, allow_out_of_scope?` | `grant_id, allowed` |
  | `session.kill` | `session_id` | `session_id` |
  | `server.create` | `name, host, port?, description?, company_ids (≥1), department_ids?` | `server_id` |
  | `server.update` | `server_id` + trường cần đổi (`status` = `active` / `inactive`, phạm vi thay toàn bộ) | `server_id` |
  | `server.delete` | `server_id` | `server_id` |
  | `server_domain.attach` / `set_primary` / `detach` | `server_id, label` / `server_id, domain_id` | `server_id, domain_id` |
  | `blocked_ip.block` / `unblock` | `ip, reason?` / `block_id` | `block_id` |
  | `peer.rename` / `peer.delete` | `peer_id, name` / `peer_id` (mã peer NetBird) | `peer_id` |
  | `user.create` | `employee_code, full_name, email, company_ids (≥1), department_ids (≥1), phone?` — vai trò Nhân viên, mật khẩu = mã NV, cấy quyền mặc định, gửi mail cấp tài khoản; trùng email / mã → `conflict` | `user_id` |

  Ô quyền gửi NỀN theo lô (dưới đây); các lệnh còn lại gửi NGAY một lệnh và chờ kết quả (`command_client.send_command`),
  `command_id = erp-<type>-<ngẫu nhiên>`. ERP không tự sửa bản gương sau các lệnh này — chờ sự kiện webvpn bắn về.
- **Thân:** `{"commands": [{"command_id": "erp-access-<id dòng>-r<local_rev>", "type": "access_grant.set",
  "data": {"user_id": <id người dùng webvpn>, "server_id": <id máy chủ webvpn>, "allowed": true|false}}]}`.
  `command_id` cố định theo phiên bản của ô nên gửi lại sau lỗi mạng không áp hai lần (webvpn nhớ lệnh đã chạy).
- **Trả:** `{"results": [{"command_id", "status": "applied" | "rejected" | "error", "grant_id", "message"}]}`.
  `applied` → ô về *đã khớp* (điền `remote_id` từ `grant_id` nếu ô do ERP tạo); `rejected` (ngoài phạm vi, máy chủ
  ngừng…) → *webvpn từ chối hẳn*, ô TRẢ VỀ giá trị cũ, không thử lại; `error` / lỗi mạng / HTTP khác 200 → *gửi lỗi*, vòng sau thử lại.
- **Chốt bằng so-rồi-đổi** trên `local_rev`: người dùng gạt tiếp lúc lệnh đang bay thì ô vẫn chờ gửi bản mới.
- Webvpn áp xong sẽ bắn lại sự kiện `access_grant` qua cửa nhận §6 — ERP nhận ra bản vọng lại nên không báo xung đột.
- Ô do ERP tạo (chưa có ở webvpn) mà đang TẮT thì không gửi, coi như đã khớp.
- Đi gửi: NGAY trong `PUT /api/vpn/access` (người gạt thấy liền kết quả) + Celery beat `vpn-push-pending` mỗi phút vá ô gửi lỗi. Mỗi lệnh một dòng sổ đồng bộ chiều
  gửi đi.

- **Đọc sống thiết bị** (không phải lệnh, chạy cả khi một chiều): `GET {sync_webvpn_api_base}/erp-sync/peers`, ký như
  trên với đường ký `/erp-sync/peers` và thân rỗng. Trả `{"peers": [{id, name, hostname, ip, connected, os, version,
  last_seen, user_name, user_email, is_server}]}`; `is_server` = admin đánh dấu máy chủ hoặc peer nằm trong nhóm
  `srv-<id>`. NetBird lỗi → 502 `netbird_unavailable`.

Mã nguồn: `backend/app/modules/vpn/command_client.py`, `outbound_push.py`, `admin_service.py`, `admin_controller.py`,
`peer_service.py`, `peer_controller.py`, `tasks.py`.
Bài kiểm: `test/backend/test_vpn_gui_lenh_cr805.py`, `test_vpn_thao_tac_quan_tri_cr805.py`.
Bên webvpn (repo dego-ketoan): `app/controllers/erp_sync_controller.py`, `app/services/erp_sync_command_service.py`,
hàng đợi gửi `app/services/erp_sync_capture.py` + `app/core/erp_sync_dispatcher.py`.

## 8. Đường app nhân viên VPN gọi thẳng ERP (thay backend webvpn)

Phân hệ `backend/app/modules/vpn_app/`, router KHÔNG tiền tố `/api` — phục vụ qua một tên miền trỏ thẳng vào api ERP
(ngày chuyển: `apivpn.degoholding.vn`). Hợp đồng chép từ `dego-ketoan/app-go/api.go` + backend webvpn, **không được lệch**:

- Lỗi `{"error", "message", "status_code"}` ở cấp ngoài cùng (kể cả 422 khuôn dữ liệu, 429 quá trần); 403 `ip_blocked`
  app hiểu riêng. Thành công trả JSON trần, không bọc `data`. Giờ là UTC có `Z`.
- Cầu dao `vpn_app_mode` (Cấu hình hệ thống → tab Webvpn): `off` mọi đường trả 503 `vpn_app_disabled` (trừ tải bộ cài
  và phát hành) · `pilot` chỉ mã NV trong `vpn_app_pilot_codes` · `primary` mọi người.
- NetBird: `netbird_api_base` + khóa bí mật `netbird_pat` ở cùng tab. Thiếu khóa → 503 `netbird_not_configured`;
  NetBird lỗi → 502 `netbird_error`.

| Đường | Đăng nhập | Trả về |
|---|---|---|
| `POST /auth/login` `{identifier, password}` | Không | `{access_token, token_type}` + cookie `refresh_token` (Path=/auth, 7 ngày); 10 lần / phút |
| `GET /auth/google/config` | Không | `{client_id}` của OAuth client Desktop app; chưa cấu hình → 404 `google_not_configured` (app ẩn nút Google) |
| `POST /auth/google` `{code, code_verifier, redirect_uri}` | Không | Như `/auth/login`. ERP đổi `code` lấy `id_token` (khóa bí mật chỉ ở ERP), email đã xác minh phải khớp email tài khoản VPN hoặc email công việc của nhân sự ERP đã ánh xạ; không tự tạo tài khoản; `redirect_uri` chỉ nhận `http://127.0.0.1:<cổng>`; 10 lần / phút |
| `POST /auth/refresh` | Cookie | Cặp token mới, xoay cookie |
| `POST /auth/logout` | Có | `{ok}`; tăng `app_token_version` (thu hồi mọi token) |
| `POST /auth/forgot-password/verify` `{identifier}` | Không | `{reset_token, masked_email, expires_in_minutes}`; OTP 6 số CHỈ gửi qua email; 404 không thấy, 429 quá 3 lượt / giờ / người hoặc 10 / giờ / IP |
| `POST /auth/forgot-password/verify-otp` `{reset_token, otp}` | Không | `{ok}`; sai → 400 kèm số lần còn; sai 5 lần → 429 và hủy phiên |
| `POST /auth/forgot-password/reset` `{reset_token, new_password}` | Không | `{ok}`; chỉ chạy khi OTP đã khớp; đăng xuất mọi máy, đóng mọi phiên nối ERP, gửi thư báo |
| `GET /users/me` | Có | `{id, employee_code, full_name, email, title, phone, status, role}` |
| `GET /users/me/servers` | Có | Máy chủ được phép kèm `domains`, `dns_name` (tên miền chính) |
| `POST /devices/setup-key` | Có | 201 `{id, key, name, expires, management_url}` — setup key dùng lại, 30 ngày, tự vào nhóm `employees` |
| `POST /devices/register` `{netbird_ip, device_name}` | Có | 201 `{id, employee_id, netbird_peer_id, device_name, virtual_ip, last_seen}`; peer là máy chủ (`srv-<id>`) → 400; không thấy peer → 400 mở đầu "Không tìm thấy peer" (app dựa vào tiền tố này để ghi danh lại) |
| `POST /sessions/connect` `{server_id}` | Có | 201 phiên + `virtual_ip`, `port`; thêm peer vào nhóm nguồn NetBird; 403 không có quyền, 409 đang nối, 400 chưa ghi danh máy |
| `POST /sessions/{id}/heartbeat` | Có | Phiên; đã bị đóng thì vẫn 200 kèm `status` |
| `POST /sessions/{id}/disconnect` | Có | Phiên; gỡ peer khỏi nhóm nguồn |
| `POST /app-sessions` `{device_name}` | Có | 201 `{id, status}` |
| `POST /app-sessions/{id}/heartbeat` | Có | `{id, status}` |
| `POST /app-sessions/{id}/end` `{reason: explicit / app_exit}` | Có | `{id, status}` |
| `GET /app-updates/latest?current=` | Không | 200 `{version, notes, url, sha256}` hoặc 204 khi đang mới nhất |
| `GET /app-updates/download/{version}`, `GET /app-install/download` | Không | 307 sang link R2 có hạn 1 giờ |
| `POST /app-updates`, `POST /app-install` (multipart `file, version, sha256, notes`, header `X-Release-Token`) | Khóa phát hành | 201 `{version, sha256, size}`; khóa `vpn_app_release_token` trống = tắt phát hành |

Việc nền `vpn_app.reap_stale_sessions` (15 giây, một lượt một lúc): phiên do ERP mở im quá 30 giây hoặc hết quyền
(thu quyền, máy chủ ngừng, tài khoản khóa) thì đóng + gỡ peer, phiên app thành `lost`; rồi đối soát nhóm nguồn của mỗi
máy chủ ERP từng cấp quyền trong 24 giờ (gỡ peer không còn phiên mở, thêm lại peer có phiên ERP đang mở). Chỉ quản dòng
`remote_id IS NULL`; phiên gương đang mở của webvpn giữ peer lại. Sửa nhóm NetBird đi trong khóa có tên MySQL theo nhóm.

Mã nguồn: `backend/app/modules/vpn_app/`. Bài kiểm: `test/backend/test_vpn_app_dang_nhap_cr805.py`,
`test_vpn_app_may_va_phien_cr805.py`, `test_vpn_app_quen_mat_khau_cap_nhat_cr805.py`.
