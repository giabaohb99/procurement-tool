# ERP trả lời thẳng app nhân viên VPN (thay backend webvpn)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 08/12/2026 |
| Người phụ trách | Anh Được (agent lập) |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | đang làm (P1-P5 xong, còn P6-P7) |
| CR liên quan | duoc-CR-805 |

## Mục tiêu

Anh Được 08/12/2026: *"viết api đó bên erp đi để nữa đổi api endpoint là chạy thôi"*. ERP có đủ 17 đường mà app nhân viên
(`dego-ketoan/app-go`) đang gọi ở webvpn, **y đường dẫn, dữ liệu vào / ra, khuôn lỗi**, để ngày ngắt webvpn chỉ cần trỏ
`apivpn.degoholding.vn` về ERP, nhân viên đăng nhập lại bằng mật khẩu đang dùng (mã băm đã đồng bộ, `password_hash_enc`).

## Hợp đồng app (đọc từ `app-go/api.go`, 08/12/2026) — không được lệch

- 17 đường ở **GỐC tên miền**, không tiền tố: `/auth/login · /auth/refresh · /auth/logout ·
  /auth/forgot-password/{verify, verify-otp, reset} · /users/me · /users/me/servers · /devices/setup-key ·
  /devices/register · /sessions/connect · /sessions/{id}/disconnect · /sessions/{id}/heartbeat · /app-sessions ·
  /app-sessions/{id}/heartbeat · /app-sessions/{id}/end · /app-updates/latest` (+ tải bộ cài).
- Cookie `refresh_token` httpOnly, **Path=/auth** tính từ gốc tên miền (app ghim `u.Path = "/auth"`). Đặt dưới tiền tố
  là app không gửi lại cookie → nhân viên đăng nhập lại mỗi lần mở app. ⇒ phục vụ bằng một TÊN MIỀN trỏ thẳng vào api ERP.
- Lỗi: `{"error": <mã>, "message": <câu>, "status_code": n}` ở cấp ngoài cùng; 403 `ip_blocked` app hiểu riêng. KHÔNG
  dùng phong bì `{success, error:{...}}` của ERP. Thành công: JSON trần như webvpn (không bọc `data`).

## Quyết định

| # | Quyết định |
|---|---|
| D1 | Phân hệ mới `backend/app/modules/vpn_app/`, router KHÔNG tiền tố `/api`, mỗi đường trả `JSONResponse` tự dựng (né bộ xử lý lỗi chung của ERP) |
| D2 | Token riêng của app: JWT ký bằng khóa ERP, có `aud = "vpn-app"`, `sub` = id `tab_vpn_remote_user`, `ver` = cột mới `app_token_version` (đăng xuất / đổi mật khẩu tăng số này) |
| D3 | Kiểm mật khẩu argon2 trên `password_hash_enc` (giải mã Fernet). Đổi mật khẩu qua Quên mật khẩu → ghi mã băm mới vào đó |
| D4 | Cầu dao `vpn_app_mode` ở Cấu hình hệ thống: `off` (mặc định — mọi đường trả 503) · `pilot` (chỉ tài khoản trong danh sách thử) · `primary` (ngày chuyển, ERP là nguồn) |
| D5 | Trong lúc webvpn còn là nguồn chính, ERP KHÔNG tự ghi NetBird cho người ngoài danh sách thử; ngày chuyển thì tắt đồng bộ webvpn rồi bật `primary` |

## Các phase

| Phase | Nội dung | Trạng thái |
|---|---|---|
| P1 | Khung `vpn_app` + cầu dao + khuôn lỗi + chặn IP + `/auth/login · refresh · logout` + `/users/me · /users/me/servers` | Xong 08/12 (8 bài kiểm) |
| P2 | Gọi NetBird từ ERP (khóa PAT ở Cấu hình hệ thống) + `/devices/setup-key · /devices/register` | Xong 08/12 |
| P3 | `/sessions/connect · disconnect · heartbeat` + việc nền dọn phiên mất tín hiệu (15 giây) | Xong 08/12 |
| P4 | `/app-sessions` (mở, nhịp, kết thúc) | Xong 08/12 (P2-P4: 13 bài kiểm, sau rà mã) |
| P5 | Quên mật khẩu (OTP qua mail ERP) + `/app-updates/latest` + phát bộ cài (lưu R2) | Xong 08/12 (6 bài kiểm) |
| P6 | Thử 1 máy qua tên miền thử → chuyển hẳn (`apivpn` → ERP, tắt đồng bộ, `primary`) | Đang làm — 09/12 prod đã sẵn phía máy chủ (api vào mạng `proxy-tier`, khóa NetBird chép từ webvpn, chế độ Thử cho NV048); chờ tên miền `apivpn-erp` trên Cloudflare → `procurement-tool-api-1:8000` |
| P5b | Đăng nhập bằng Google trên app nhân viên (09/12, anh Được: *"đăng nhập bằng google như bên erp"*): app mở trình duyệt hệ thống, luồng Desktop app + PKCE + cổng 127.0.0.1, ERP đổi mã và khớp email | Xong 09/12 (6 bài kiểm); chờ tạo OAuth client Desktop app + phát hành bản app mới |
| P7 | Phía QUẢN TRỊ tự chạy không cần webvpn (xem mục dưới) — điều kiện để TẮT HẲN webvpn | Chưa |

## Việc còn lại trước ngày tắt hẳn webvpn (P6 + P7)

17 đường app đã đủ, nhưng các thao tác QUẢN TRỊ trên ERP vẫn đang gửi lệnh sang webvpn (`vpn/command_client.py`).
Webvpn tắt thì những thao tác này hỏng, nên phải làm P7 trước khi tắt:

- Thêm / sửa / ngừng / xóa máy chủ (tạo nhóm `srv-` / `access-srv-`, chính sách, tên miền DNS NetBird), chặn / bỏ chặn
  IP, đổi tên / xóa thiết bị NetBird, ngắt phiên gương của webvpn, cấp tài khoản app (lệnh `user.create`).
- Màn Thiết bị đang chụp NetBird qua webvpn (`vpn/peer_service.list_peers`) → đổi sang gọi NetBird thẳng.
- Gạt công tắc quyền thì KHÔNG hỏng: ERP ghi bảng của mình trước, app qua ERP đọc chính bảng đó.

P6 cần: khai `netbird_pat` + `vpn_app_release_token` ở Cấu hình; một tên miền thử trỏ vào api ERP; trên prod `email_enabled`
và SMTP chạy (dev đặt `EMAIL_HARD_OFF` nên không thử được Quên mật khẩu ở dev); CI phát hành lại bản app hiện hành lên
ERP (hoặc chép `latest.json` + exe từ webvpn lên R2) trước khi đổi `apivpn`.

Lúc thử song song: người thử đổi mật khẩu qua ERP thì lượt đồng bộ sau từ webvpn có thể ghi đè mã băm cũ lên (webvpn
vẫn là nguồn của cột này) → người thử đổi mật khẩu bên webvpn, không đổi qua ERP.

## Rủi ro

- Lệch hợp đồng một chữ là app hỏng âm thầm → mỗi đường có bài kiểm so đúng khuôn JSON của webvpn.
- Thử song song khi webvpn còn chạy: hai bên cùng gỡ / thêm máy vào nhóm NetBird → chỉ thử bằng tài khoản riêng (D4/D5).
- Tên miền: cần thêm một tên miền thử trỏ thẳng vào api ERP (đường hầm Cloudflare) cho P6.
