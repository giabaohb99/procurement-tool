# P2: Cơ sở dữ liệu VPN (bản gương đồng bộ hai chiều)

| | |
|---|---|
| Bản | 2.1 |
| Ngày | 07/12/2026 |
| Trạng thái | **Xong** 07/12/2026 |
| Phụ thuộc | P1 |
| Kế hoạch | [plan.md](plan.md) |

Bản 2.0 thay bản 1.0 (05/12) theo quyết định Q6 ngày 07/12/2026: **đồng bộ hai chiều, webvpn (dego-ketoan) là CHÍNH, ERP
là PHỤ**. Bảng ERP vì thế là **bản gương** của webvpn kèm dấu vết đồng bộ, không phải nơi giữ luật cấp quyền.

## 1. Nguyên tắc

1. **Webvpn thắng.** Hai bên cùng sửa một dòng giữa hai lượt đồng bộ thì giữ bản webvpn; bản ERP bị đè và ghi một dòng
   xung đột vào sổ đồng bộ. Luật cấp quyền (phạm vi, ai cấp cho ai, thu hồi khi đổi phòng) **chạy ở webvpn**; ERP không
   tự suy ra quyền, chỉ đẩy ý muốn của người dùng ERP sang và nhận lại kết quả.
2. **Khóa khớp là id bên webvpn** (`remote_id`), không khớp theo tên / mã. Dòng ERP tạo mà chưa đẩy sang thì `remote_id`
   NULL (MySQL cho nhiều NULL trong cột UNIQUE, khác chuỗi rỗng — xem `LegacyIdMixin`).
3. **Bản gương không ép ràng buộc của bên chính.** Tên miền, IP chặn, peer NetBird chỉ đánh index, không UNIQUE: thứ tự
   dòng đổ về trong một lượt kéo có thể tạm trùng, và xóa mềm rồi tạo lại cùng giá trị sẽ đụng khóa. Webvpn giữ luật
   duy nhất. Ngoại lệ có chủ ý: cặp (người, máy chủ) của quyền kết nối, buộc mã đồng bộ gộp đúng dòng.
4. **Nối nội bộ bằng id ERP**, không bằng id webvpn: quyền kết nối trỏ `tab_vpn_server.id`, không trỏ id máy chủ bên kia.
   Đổi id bên kia (dựng lại máy chủ) chỉ sửa một cột `remote_id`.
5. **Nhân sự ERP chỉ là ánh xạ.** Người dùng / công ty / phòng ban của webvpn có bảng gương riêng, mỗi dòng mang cột ánh
   xạ sang `tab_employee` / `tab_company` / `tab_department` (0 = chưa khớp). Người bên webvpn không có trong ERP vẫn đồng
   bộ được quyền của họ.
6. **Không chép bí mật.** Không chép `password_hash`, token, khóa NetBird (PAT, setup key), quyền vai trò của webvpn.
7. **Trạng thái là SMALLINT** (luật R2). Webvpn lưu chữ (`active`, `ended`…); bảng dịch nằm ở `core/vpn_codes.py`.
8. **Xóa là xóa mềm** (`SoftDeleteMixin`): webvpn xóa thì đánh dấu, ERP xóa thì đánh dấu + chờ đẩy. `apply_scope` tự loại.

## 2. Dấu vết đồng bộ trên mỗi dòng (`VpnSyncMixin`)

| Cột | Kiểu | Nghĩa |
|---|---|---|
| `remote_id` | BIGINT NULL | id bên webvpn. UNIQUE khai ở từng bảng (bảng tổ chức UNIQUE theo cặp loại + id) |
| `remote_hash` | CHAR(64) | băm SHA-256 phần dữ liệu nghiệp vụ bên webvpn ở lần kéo cuối. Kéo về mà băm không đổi thì bỏ qua; bảng webvpn không có `updated_at` thì đây là cách DUY NHẤT biết dòng có đổi |
| `remote_updated_at` | DATETIME NULL | `updated_at` bên webvpn (giờ UTC, giữ nguyên để so con trỏ). NULL với bảng bên kia không có cột này |
| `synced_at` | DATETIME NULL | lần cuối hai bên khớp nhau |
| `sync_state` | SMALLINT | `VpnSyncState`: 1 đã khớp · 2 chờ đẩy sang webvpn · 3 đẩy lỗi tạm (thử lại) · 4 webvpn từ chối hẳn (thôi thử, chờ người sửa; sửa lại trên ERP thì về 2) |
| `local_changed_at` | DATETIME NULL | lúc người dùng ERP sửa (ngoài lượt đồng bộ) — để hiển thị, không dùng phân xử |
| `local_rev` | INT | số phiên bản ERP, +1 mỗi lần người dùng ERP sửa. **Thẻ so-rồi-đổi**: đẩy bản ở phiên bản N, xong chỉ `UPDATE … SET sync_state = 1 WHERE id = ? AND local_rev = N`; người dùng sửa chen lúc lệnh đang bay thì câu đó không trúng, bản mới vẫn chờ đẩy. Lượt kéo chép đè cũng ràng `local_rev` đã đọc |
| `last_sync_log_id` | BIGINT | dòng sổ `tab_sync_log` gần nhất của bản ghi này (màn hình bấm sang xem lỗi) |
| `remote_event_at` | DATETIME(6) NULL | `occurred_at` của sự kiện webvpn đã áp gần nhất — **chốt thứ tự**: sự kiện cũ hơn bị bỏ qua; dòng đã xóa giữ mốc nên lệnh tạo cũ tới muộn không hồi sinh nó (migration `vpnorder805`) |
| `pushed_hash` | CHAR(64) | băm bản ERP đã đẩy lần cuối (P5 điền); webvpn gửi lại đúng bản đó trong lúc ERP đã sửa tiếp thì không phải xung đột |

**Luật xử lý khi kéo một dòng về** (P5 viết mã, ghi trước ở đây để bảng đủ cột):

| Bên ERP | Băm webvpn so với `remote_hash` | Làm gì |
|---|---|---|
| đã khớp | giống | bỏ qua |
| đã khớp | khác | chép đè bản webvpn |
| chờ đẩy / đẩy lỗi | giống (webvpn chưa đổi) | giữ bản ERP, lượt đẩy sau gửi tiếp |
| chờ đẩy / đẩy lỗi | khác (cả hai cùng đổi) | **xung đột: webvpn thắng**, chép đè, ghi sổ cảnh báo kèm bản ERP bị bỏ |
| (không có dòng) | — | tạo dòng mới `sync_state = 1` |
| có dòng, lượt kéo TRỌN không thấy | — | webvpn đã xóa: xóa mềm. **Trừ** dòng ERP tạo chưa từng sang (`remote_id` NULL, chờ đẩy; dòng TẠM do cửa nhận dựng có `remote_id` nhưng `remote_hash` rỗng) — không thì một ô vừa cấp bị xóa trước khi kịp đẩy |

**Mười luật đi kèm** (rà mã 07/12/2026; P5 phải theo):

1. **Tra dòng tính cả dòng đã xóa mềm, rồi HỒI SINH thay vì chèn mới.** Webvpn có nút hoàn tác xóa, chèn lại đúng id cũ;
   liên kết bị gỡ rồi gắn lại trùng bộ ba. Chèn mới là đụng UNIQUE.
2. **Dòng ERP tạo (`remote_id` NULL) gộp theo khóa nghiệp vụ** khi lượt kéo thấy dòng bên kia cùng khóa: quyền theo (người,
   máy chủ), IP chặn theo `ip`, nhãn peer theo `netbird_peer_id`, tên miền theo `name`, liên kết theo bộ ba. Không gộp thì
   đẻ hai dòng gương, còn lượt đẩy đụng khóa duy nhất bên webvpn mãi mãi.
3. **Lệnh tạo đẩy sang phải chạy lại vô hại**: gửi kèm `event_id` của dòng sổ; webvpn nhận lại cùng mã thì trả id cũ. Máy chủ
   không có cột duy nhất nào nên đây là chốt duy nhất chống tạo trùng khi mất câu trả lời.
4. **Chuẩn hóa trước khi băm**: NULL và chuỗi rỗng là một; giờ về chuỗi ISO UTC; bỏ cột ánh xạ ERP và cột dấu vết. Không thì
   dòng đổi qua đổi lại mỗi lượt dù không ai sửa.
5. **Danh sách cột được ĐẨY khai riêng từng bảng.** Cột webvpn tự điền khi dựng NetBird (`netbird_*`, `dns_label`, `is_auto`)
   chỉ kéo, không đẩy — gương để chuỗi rỗng ở chỗ bên kia là NULL, đẩy nguyên dòng là xóa mất cấu hình NetBird.
6. **Phiên kết nối / phiên app**: băm KHÔNG gồm `last_heartbeat_at` (đổi mỗi 5 giây); kéo phiên mới theo `remote_id` tăng
   dần + kéo lại các phiên đang mở bên ERP; webvpn xóa phiên (xóa dây chuyền khi xóa người / máy chủ) thì ERP **xóa cứng**
   (hai bảng này không có xóa mềm, do máy ghi).
7. **Khớp lại người dùng sang nhân sự ERP** (tự động hoặc gán tay) thì chụp lại `employee_id` / `company_id` trên MỌI quyền,
   thiết bị, phiên của người đó (index `remote_user_id` có sẵn). Hồ sơ nhân sự ERP đổi pháp nhân cũng chụp lại ngay (P3 móc
   vào `update_employee`): bậc `company` của phạm vi đọc ảnh chụp, chỉ bậc `dept` đọc phòng hiện tại.
8. **Từ chối hẳn thì thôi thử**: lỗi dữ liệu / trùng khóa bên webvpn → `sync_state = 4`; lỗi mạng / 5xx → 3 và thử lại có
   giãn cách, quá trần số lần (`tab_sync_log.attempt_count`) thì cũng về 4.
9. **Con trỏ kéo dần dùng `>=`** rồi bỏ trùng theo `remote_id` (DATETIME chỉ tới giây). Liên kết không làm đổi `updated_at`
   của người dùng / máy chủ bên webvpn, nên bảng liên kết luôn kéo trọn.
10. **Mất câu trả lời của lệnh đẩy** thì lượt kéo sau thấy như xung đột (dữ liệu vẫn đúng); ghi sổ mức thông tin, không mức
    cảnh báo, khi bản webvpn trùng đúng bản ERP đã đẩy.

**Hàng đợi đẩy sang** dùng chính `tab_sync_log` (nguồn `webvpn`, chiều gửi đi, trạng thái chờ), không thêm bảng. Con trỏ
kéo dần nằm ở dòng lượt chạy của sổ (`cursor_from` / `cursor_to`). Cờ "đang trong lượt đồng bộ" dùng lại
`sync_log.service.is_sync_in_progress()` như đồng bộ đặt xe, để bộ nghe phân biệt người sửa với máy sửa.

## 3. Mười một bảng

Ký hiệu chiều: **←** chỉ kéo từ webvpn · **⇄** hai chiều.

### 3.1. Gương tổ chức và người dùng của webvpn

**`tab_vpn_remote_org`** ← công ty + phòng ban của webvpn (gộp hai bảng `companies`, `departments`)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| kind | SMALLINT | `VpnOrgKind`: 1 công ty · 2 phòng ban. UNIQUE(kind, remote_id) |
| code | String(50) | |
| name | String(255) | |
| tax_code | String(20) | chỉ công ty |
| remote_status | SMALLINT | `VpnActiveStatus` |
| erp_id | BIGINT | `tab_company.id` / `tab_department.id`; 0 = chưa khớp. Cột ERP, KHÔNG đẩy sang |
| match_method | SMALLINT | `VpnMatchMethod`: 1 chưa khớp · 2 theo mã · 3 theo mã số thuế / email · 4 gán tay |

**`tab_vpn_remote_user`** ← người dùng webvpn (giữ email + điện thoại của mọi người webvpn: P3 KHÔNG được trả bảng này
qua `vpn_access` mà không lọc phạm vi)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| employee_code | String(50) | index |
| full_name | String(255) | |
| email | String(255) | index |
| phone, title | String(20), String(100) | |
| remote_role | SMALLINT | `VpnRemoteRole`: 1 admin · 2 giám đốc · 3 kế toán trưởng · 4 trưởng phòng · 5 nhân viên |
| remote_status | SMALLINT | `VpnUserStatus`: 1 đang dùng · 2 ngừng · 3 **tạm khóa** (chỉ người dùng có) |
| employee_id | BIGINT | `tab_employee.id`; 0 = chưa khớp. Cột ERP, KHÔNG đẩy |
| company_id | BIGINT | pháp nhân chính của nhân sự ERP lúc khớp (chụp lại mỗi lượt), cho bộ lọc phạm vi |
| match_method | SMALLINT | `VpnMatchMethod` |

**`tab_vpn_link`** ⇄ mọi liên kết nhiều-nhiều của webvpn, một bảng
| Cột | Kiểu | Ghi chú |
|---|---|---|
| kind | SMALLINT | `VpnLinkKind`: 1 người dùng - tổ chức · 2 máy chủ - tổ chức · 3 công ty - phòng ban |
| left_id | BIGINT | kind 1: `tab_vpn_remote_user.id` · kind 2: `tab_vpn_server.id` · kind 3: tổ chức loại công ty |
| right_id | BIGINT | luôn là `tab_vpn_remote_org.id` (kind 3: tổ chức loại phòng ban) |
| | | UNIQUE(kind, left_id, right_id); không có `remote_id` (bên kia là khóa ghép) |

Gộp năm bảng nối của webvpn (`user_companies`, `user_departments`, `server_companies`, `server_departments`,
`company_departments`) thành một: cách đồng bộ y hệt nhau (kéo trọn tập theo từng `left_id`, so tập), một bảng là một
đường mã.

### 3.2. Máy chủ

**`tab_vpn_server`** ⇄ (AuditMixin, xóa mềm)
`name` String(255) · `host` String(255) · `port` Integer NULL · `status` SMALLINT `VpnActiveStatus` · `description`
String(255) · `netbird_dst_group_id`, `netbird_src_group_id`, `netbird_policy_id`, `netbird_peer_id`, `dns_label` String(255).
UNIQUE(remote_id).

**`tab_vpn_server_domain`** ⇄ (AuditMixin, xóa mềm)
`server_id` · `name` String(255) (index, không UNIQUE) · `is_primary` · `is_auto` · `netbird_zone_id`, `netbird_record_id`
String(255). UNIQUE(remote_id).

### 3.3. Quyền kết nối và thiết bị

**`tab_vpn_access`** ⇄ (AuditMixin, xóa mềm) — thay `access_grants`
| Cột | Kiểu | Ghi chú |
|---|---|---|
| remote_user_id | BIGINT | `tab_vpn_remote_user.id` |
| server_id | BIGINT | `tab_vpn_server.id`. UNIQUE(remote_user_id, server_id) |
| is_allowed | Boolean | thu hồi = false, không xóa dòng (giống webvpn) |
| granted_by_remote_user_id | BIGINT | người cấp bên webvpn, 0 = không rõ |
| granted_at | DATETIME NULL | |
| employee_id, company_id | BIGINT | chép từ `tab_vpn_remote_user` mỗi lượt, cho bộ lọc phạm vi |

Cột `source` / `revoke_reason` của bản 1.0 bị BỎ: webvpn không có hai cột đó nên ERP không biết đúng giá trị; ba lỗi
luật cấp quyền đã thấy phải sửa ở repo webvpn (ghi ở phase 05).

**`tab_vpn_device`** ⇄ (AuditMixin, xóa mềm)
`remote_user_id` · `employee_id` · `company_id` · `netbird_peer_id` String(255) index · `device_name` String(255) ·
`virtual_ip` String(45) · `last_seen` DATETIME NULL. UNIQUE(remote_id).

### 3.4. Phiên và vận hành

**`tab_vpn_session`** ← phiên kết nối (máy ghi, không AuditMixin)
`remote_user_id` · `employee_id` · `company_id` · `server_id` · `status` SMALLINT `VpnSessionStatus` (1 đang nối · 2 đã
ngắt · 3 bị ngắt tay) · `connected_at`, `disconnected_at`, `last_heartbeat_at` · `duration_seconds` · `client_ip`,
`client_virtual_ip`, `server_virtual_ip` String(45) · `netbird_peer_id`, `device_name` String(255).
UNIQUE(remote_id); index (employee_id, status), (server_id, status), (status, connected_at).
Ngắt phiên từ ERP KHÔNG sửa dòng này: đẩy một yêu cầu ngắt qua sổ đồng bộ, webvpn ngắt rồi lượt kéo sau mang trạng thái về.

**`tab_vpn_app_session`** ← phiên mở app máy bàn (máy ghi)
`remote_user_id` · `employee_id` · `company_id` · `device_name` String(255) · `client_ip` String(45) · `logged_in_at`,
`logged_out_at`, `last_heartbeat_at` · `status` SMALLINT `VpnAppSessionStatus` (1 đang mở · 2 đã thoát · 3 mất kết nối) ·
`logout_reason` SMALLINT NULL `VpnLogoutReason` (1 đăng xuất · 2 thoát app · 3 mất kết nối). UNIQUE(remote_id).

**`tab_vpn_blocked_ip`** ⇄ (AuditMixin, xóa mềm) — `ip` String(45) index · `reason` String(255) · `blocked_by_remote_user_id`.

**`tab_vpn_peer_label`** ⇄ (AuditMixin, xóa mềm) — `netbird_peer_id` String(255) index · `labeled_by_remote_user_id`.

### 3.5. Không chép

`roles`, `permissions`, `role_permissions`, `user_permissions` (quyền quản trị webvpn, ERP có ma trận riêng) ·
`audit_logs`, `import_batches` (nhật ký riêng của webvpn) · `departments.manager_id`, `companies.address` /
`representative` / `note` (bảng tổ chức chỉ kéo, ERP đã có dữ liệu nhân sự của mình) · `account_setup_tokens`, `password_reset_tokens` và
`users.password_hash` (bí mật) · bản phát hành app (tệp trên đĩa của webvpn).

## 4. Bộ mã (`backend/app/core/vpn_codes.py`)

`VpnSyncState` · `VpnOrgKind` · `VpnLinkKind` · `VpnMatchMethod` · `VpnActiveStatus` · `VpnUserStatus` · `VpnRemoteRole` · `VpnSessionStatus`
· `VpnAppSessionStatus` · `VpnLogoutReason`, kèm bảng dịch chữ webvpn sang số (`REMOTE_*_BY_TEXT`) để mã đồng bộ P5 dùng.
Cột `kind` của bảng tổ chức và bảng liên kết mặc định 0 (không phải mã hợp lệ) để quên gán là lộ ra. Đăng ký ở `code_sets.py`, sinh `frontend-v2/src/shared/constants/statuses.ts` bằng `gen_status_ts.py` chạy trên host.

## 5. Phạm vi dữ liệu (thay `PUBLIC` tạm của P1)

| Khóa | Model | Lọc |
|---|---|---|
| `vpn_access` | `tab_vpn_access` | `{"company": "company_id", "self": "employee_id", "dept_via_employee": "employee_id"}` — khuôn quỹ phép |
| `vpn_device` | `tab_vpn_device` | như trên |
| `vpn_session` | `tab_vpn_session` | như trên (`tab_vpn_app_session` cùng khóa, cùng cột) |
| `vpn_server` | — | **giữ `PUBLIC` có lý do**: danh mục máy chủ không thuộc một pháp nhân (một máy chủ dùng chung nhiều công ty qua `tab_vpn_link`), khóa `vpn_server` chỉ cấp cho kế toán trưởng / quản trị. Người chỉ có `vpn_access` thấy máy chủ qua cột của ma trận, không qua khóa này |

Dòng chưa khớp nhân sự ERP (`employee_id = 0`) chỉ người phạm vi `all` thấy.

## 6. Tệp

- Tạo `backend/app/core/vpn_codes.py`; sửa `backend/app/core/code_sets.py`.
- Tạo `backend/app/modules/vpn/__init__.py`, `model.py` (mixin + 11 model); khai trong `core/all_models.py`.
- Migration `backend/migrations/versions/<rev>_vpn_mirror_tables.py` (một tệp, gọt sạch phần autogenerate trôi dạt).
- Sửa `core/scoping.py`, `core/entity_models.py`, `test/backend/scope_factory.py`, `test_pham_vi_luat_bat_bien.py`
  (gỡ 3 miễn trừ, sửa lý do của `vpn_server`).
- Sinh lại `frontend-v2/src/shared/constants/statuses.ts`.
- Bài kiểm `test/backend/test_vpn_bang_guong_cr805.py`.

## 7. Xong khi

- [x] Ba khóa `vpn_access`, `vpn_device`, `vpn_session` lọc theo cột thật; `vpn_server` PUBLIC có lý do; khai đủ
  `entity_models.py` + `scope_factory.py` (rà mã duoc-CR-805: không để PUBLIC khi đã có bảng).
- [x] `alembic upgrade head` chạy sạch trên MySQL local, `downgrade` lùi được, `alembic heads` một đầu.
- [x] Bài kiểm: UNIQUE đúng chỗ (cặp quyền, cặp loại + id tổ chức, liên kết); nhiều dòng `remote_id` NULL cùng tồn tại;
  người phạm vi `dept` chỉ thấy quyền của nhân viên phòng mình; dòng chưa khớp chỉ phạm vi `all` thấy; dòng xóa mềm không
  hiện qua `apply_scope`; bảng dịch chữ webvpn phủ đủ mọi giá trị bên kia đang dùng.
- [x] `gen_status_ts --check` sạch.
- [ ] Query key của phân hệ khai khi có hook gọi API đầu tiên (P4), không phải ở phase này.
