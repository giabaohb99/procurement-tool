# P5: Đồng bộ hai chiều với webvpn (dego-ketoan)

| | |
|---|---|
| Bản | 2.0 |
| Ngày | 07/12/2026 |
| Trạng thái | Đang làm — cửa nhận webhook xong 07/12/2026 |
| Phụ thuộc | P3 (P4 làm song song được) |
| Kế hoạch | [plan.md](plan.md) |

Bản 2.0 theo Q6: **webvpn chính, ERP phụ**, hai chiều. Cột dấu vết và bảng luật xử lý một dòng khi kéo về đã chốt ở
[phase 02 §2](phase-02-csdl-vpn.md); phase này viết mã chạy luật đó.

## Ràng buộc

- App máy bàn **không đổi** (Q3): đồng bộ chỉ đi giữa hai máy chủ.
- Webvpn tự lo NetBird như hiện nay; ERP không gọi NetBird.
- Khớp bản ghi bằng id webvpn (`remote_id`); khớp người với nhân sự ERP theo mã NV, lùi về email.

## Kênh

| Chiều | Cách | Ghi chú |
|---|---|---|
| **Nhận (webvpn → ERP), đường chính** | **Webhook**: webvpn bắn lô sự kiện sang `POST /api/sync/webvpn/events`, ký HMAC. **XONG 07/12/2026** (anh Được: *"bên erp phải viết 1 cái webhook để nhận được cái đồng bộ á"*) | Hợp đồng cho bên gửi: [api.md §6](../../tai-lieu-ky-thuat/api.md). Áp theo bảng luật phase 02 §2: chống trùng `event_id`, dựng dòng tạm khi cha chưa về, hồi sinh dòng đã xóa, gộp dòng ERP chưa có `remote_id`, xung đột thì webvpn thắng kèm cờ, xóa cha thì tự xóa dây chuyền |
| Đối chiếu trọn (lưới an toàn) | Việc nền Celery (vd mỗi đêm + bấm tay) gọi API đọc của webvpn, ký HMAC | Vá sự kiện bị mất khi một bên sập. Bảng có `updated_at` kéo theo con trỏ; bảng không có (quyền, liên kết, phiên đang mở) kéo TRỌN rồi so `remote_hash`. Lượt trọn không thấy dòng = webvpn đã xóa → xóa mềm. Dùng lại đúng `inbound_service.apply_event` của cửa nhận |
| Đẩy sang (ERP → webvpn) | Việc nền quét dòng `sync_state = 2` + yêu cầu chờ trong sổ (ngắt phiên, nhân sự nghỉ), gọi API ghi của webvpn | Webvpn nhận thì trả id mới (dòng tạo từ ERP) → điền `remote_id`, `sync_state = 1`. Từ chối → `sync_state = 3`, câu lỗi nguyên văn vào sổ |
| Xung đột | Theo bảng §2 phase 02: cả hai cùng đổi → webvpn thắng | Ghi sổ dòng cảnh báo kèm bản ERP bị bỏ, để người dùng ERP biết |

Sổ: nguồn mới `webvpn` ở `sync_log/registry.py` (công tắc bật / tắt, địa chỉ, khóa ký riêng). Việc nền khai
`job_run/registry.py`. Màn **Sổ đồng bộ** của Quản trị soi được lỗi.

## Nạp dữ liệu đầu

Lượt kéo TRỌN đầu tiên chính là lượt nạp (không viết script riêng): chạy tay với `--dry-run` in số dòng sẽ tạo và số người
không khớp nhân sự ERP, rồi chạy thật. Người không khớp vẫn vào bảng gương (`employee_id = 0`), danh sách để gán tay ở P3.

## Việc phía repo dego-ketoan

- **Bắn webhook sang ERP** mỗi khi một dòng đổi (sau khi commit), theo hợp đồng api.md §6; gửi lại có giãn cách khi
  lỗi. Nên dùng hàng đợi gửi trong DB webvpn (ghi sự kiện cùng giao dịch với dòng đổi) để không mất sự kiện khi sập giữa
  chừng.
- Thêm đường đọc cho lượt đối chiếu: từng bảng, lọc `updated_since` cho bảng có `updated_at`; ký HMAC.
- Thêm đường ghi cho ERP: máy chủ, phạm vi, tên miền, quyền (kèm cờ ngoài phạm vi), thiết bị, IP chặn, nhãn peer, ngắt
  phiên, ngừng người dùng. Chạy đúng luật webvpn hiện có (phạm vi, NetBird), trả id.
- Lệnh tạo nhận mã sự kiện (`event_id` của sổ ERP) và chạy lại vô hại: cùng mã thì trả id đã tạo (luật 3, phase 02 §2).
- Một tài khoản máy riêng cho ERP bên webvpn, để `granted_by` / `blocked_by` / nhật ký bên kia ghi đúng "ERP", kèm mã người
  dùng ERP thật trong yêu cầu.
- Nên sửa luôn ba lỗi luật cấp quyền đã thấy khi đọc mã (05/12): thu hẹp phạm vi máy chủ thu hồi cả quyền cấp tay; bật lại
  nhân viên đã ngừng thì quyền tự sống lại; nhập nhân sự bằng Excel không áp quyền mặc định.

## Câu hỏi phải chốt trước khi làm

1. Ai làm phía repo dego-ketoan (đường đọc / ghi cho ERP)?
2. Xem phiên gần thời gian thực ở ERP (vài giây) có cần không, hay một phút là đủ?
3. Tên DB thật của dego-ketoan trên VPS (`server/.env` không có trong repo)?
4. Webvpn có dọn phiên cũ sau một thời gian không? ERP giữ lịch sử phiên bao lâu (PCN-KT-06)?
5. Lệnh cấp quyền từ ERP đứng tên ai bên webvpn: tài khoản máy ERP, hay tài khoản webvpn của chính người bấm (khi đã khớp)?
   Luật "trưởng phòng chỉ cấp cho phòng mình" bên webvpn xét theo người đứng tên.
