# P5: Đồng bộ hai chiều với webvpn (dego-ketoan)

| | |
|---|---|
| Bản | 2.0 |
| Ngày | 07/12/2026 |
| Trạng thái | Đang làm — cửa nhận webhook xong 07/12/2026; gạt công tắc trên ERP (ghi + chờ đẩy) xong 07/12/2026, chưa có lượt đẩy |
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
| Đẩy sang (ERP → webvpn) | Việc nền quét dòng `sync_state = 2` (ô quyền do ERP tạo — `remote_id` NULL — mà đang TẮT thì bỏ qua, coi như đã khớp: bên kia vốn không có quyền đó) + yêu cầu chờ trong sổ (ngắt phiên, nhân sự nghỉ), gọi API ghi của webvpn | Webvpn nhận thì trả id mới (dòng tạo từ ERP) → điền `remote_id`, `sync_state = 1`. Từ chối → `sync_state = 3`, câu lỗi nguyên văn vào sổ |
| Xung đột | Theo bảng §2 phase 02: cả hai cùng đổi → webvpn thắng | Ghi sổ dòng cảnh báo kèm bản ERP bị bỏ, để người dùng ERP biết |

Sổ: nguồn mới `webvpn` ở `sync_log/registry.py` (công tắc bật / tắt, địa chỉ, khóa ký riêng). Việc nền khai
`job_run/registry.py`. Màn **Sổ đồng bộ** của Quản trị soi được lỗi.

## Nạp dữ liệu đầu

**Đã làm 07/12/2026 vào ERP LOCAL** (anh Được chốt: đọc webvpn prod chỉ đọc, nạp vào máy local). Hai bước:

1. Xuất CHỈ ĐỌC bên webvpn: `backend/scripts/xuat_anh_chup_webvpn.py` chạy trong container `dego-ketoan-backend` trên VPS
   180.93.2.176 (phiên DB `READ ONLY`, dùng cấu hình DB của chính webvpn, không lấy mật khẩu / token). Ra tệp JSON ảnh chụp.
2. Nạp vào ERP: `python -m scripts.nap_vpn_tu_webvpn <tệp> --dry-run` rồi chạy thật. Dùng đúng lõi áp sự kiện của webhook
   (`vpn/snapshot_loader.py`), mọi dòng mang mốc `exported_at` nên webhook thật tới sau luôn thắng. Nạp lại vô hại.

Kết quả lần đầu: 13 công ty + 17 phòng ban (30/30 khớp ERP), 46 người dùng (35 khớp nhân sự trong DB local mẫu), 3 máy chủ,
4 tên miền, 3 liên kết phạm vi, 68 quyền kết nối, 6 thiết bị, 43 phiên, 39 phiên app; 0 lỗi, 0 dòng tạm; số dòng khớp
nguồn từng bảng. Tệp ảnh chụp đã xóa.

**Nạp DEV 07/12/2026** (anh Được bảo, sau khi dựng dev ở `7733868b`): cùng hai bước, ảnh chụp mới 10:40 UTC; số dòng như
trên, 0 lỗi, dòng sổ đồng bộ #110133. Chỉ **1/46** người khớp nhân sự: DB dev có email nhân sự khác prod (46 email webvpn
chỉ trùng 1). Sẽ tự khớp đủ khi nạp prod hoặc khi webvpn dùng mã NV chung (Q9). Chưa nạp prod. Đồng bộ webvpn ↔ dev chưa
bật (cầu dao `SYNC_WEBVPN_ENABLED` tắt) — dữ liệu dev đứng yên ở mốc ảnh chụp.

## Việc phía repo dego-ketoan

**LÊN PROD 08/12/2026 (bản 2.31.0, anh Được bảo "lên production test luôn").** Webvpn nối ERP PROD hai chiều
(`ERP_SYNC_URL=https://erp.degoholding.vn`, khóa ký mới; prod bật `sync_webvpn_*`); nối dev đã TẮT (dev tắt
`sync_webvpn_enabled` + `sync_webvpn_two_way`). Nạp ảnh chụp vào prod: 37/46 người khớp nhân sự, 0 lỗi (sổ #149273). Thử
trọn trên prod với NSU265: cấp tài khoản → webvpn tự cấp MISA 1455 → gạt MISA 1433 từ ERP (xác nhận ngoài phạm vi) →
đăng nhập bằng mã NV thấy hai máy; rồi XÓA tài khoản thử (webvpn + bản gương ERP). Bẫy gặp khi dọn: xóa bằng script chạy
riêng trong container webvpn KHÔNG bắn sự kiện (bộ bắt thay đổi chỉ gắn trong `create_app`) — phải xóa qua web / API, hoặc
xếp tay sự kiện xóa vào `erp_sync_outbox`.

*Mục cũ (đã thay bằng mục trên):* nối webvpn THẬT với ERP DEV, hai chiều (08/12/2026, để thử bằng app thật). Webvpn `d573837` trên VPS
(`ERP_SYNC_MODE=two_way`, `ERP_SYNC_URL=https://deverp.degoholding.vn`; `.env` cũ sao ở `~/backup-env/` trên VPS); dev bật
`sync_webvpn_*` ở Cấu hình hệ thống, gốc `https://apivpn.degoholding.vn`. Đã kiểm hai chiều có chữ ký và nạp lại ảnh chụp
(không lệch). **Thao tác trên deverp là thao tác THẬT**: cấp tài khoản gửi mail thật, gạt quyền đổi quyền VPN thật. Thử
xong thì tắt: dev tắt `sync_webvpn_enabled` + `sync_webvpn_two_way`, VPS đặt `ERP_SYNC_MODE=off` rồi khởi động lại `backend`.
Lên prod ERP thì đổi `ERP_SYNC_URL` sang `https://erp.degoholding.vn` với khóa ký MỚI.

**Đã commit + đẩy 07/12/2026** (`4f1dfbd` trên `main` của dego-ketoan): hàng đợi gửi, cửa nhận lệnh, chế độ
`ERP_SYNC_MODE`, migration `c9e1a2b3d4f5`. Đẩy `main` KHÔNG tự deploy (chỉ tag `v*` mới chạy CI phát hành app). Đã lên VPS
07/12/2026 (anh Được bảo): build lại riêng `backend`, migration chạy khi khởi động, `ERP_SYNC_MODE` chưa đặt nên là
`off` — webvpn chạy như cũ, không gửi không nhận. Bật đồng bộ khi ERP prod có cửa nhận: đặt `ERP_SYNC_*` trong
`server/.env` rồi khởi động lại `backend`.

- **Bắn webhook sang ERP** mỗi khi một dòng đổi (sau khi commit), theo hợp đồng api.md §6; gửi lại có giãn cách khi
  lỗi. Nên dùng hàng đợi gửi trong DB webvpn (ghi sự kiện cùng giao dịch với dòng đổi) để không mất sự kiện khi sập giữa
  chừng.
- Thêm đường đọc cho lượt đối chiếu: từng bảng, lọc `updated_since` cho bảng có `updated_at`; ký HMAC.
- Thêm đường ghi cho ERP: máy chủ, phạm vi, tên miền, quyền (kèm cờ ngoài phạm vi), thiết bị, IP chặn, nhãn peer, ngắt
  phiên, ngừng người dùng. Chạy đúng luật webvpn hiện có (phạm vi, NetBird), trả id.
- Lệnh tạo nhận mã sự kiện (`event_id` của sổ ERP) và chạy lại vô hại: cùng mã thì trả id đã tạo (luật 3, phase 02 §2).
- Một tài khoản máy riêng cho ERP bên webvpn, để `granted_by` / `blocked_by` / nhật ký bên kia ghi đúng "ERP", kèm mã người
  dùng ERP thật trong yêu cầu.
- Đổi mã nhân viên / email của người dùng webvpn sang đúng mã nhân sự ERP (`NSU…`) và email công việc trên hồ sơ ERP
  (quyết định Q9). Đổi xong thì bắn sự kiện `user` (hoặc nạp lại ảnh chụp) là ERP tự khớp lại và chụp lại pháp nhân.
- Nên sửa luôn ba lỗi luật cấp quyền đã thấy khi đọc mã (05/12): thu hẹp phạm vi máy chủ thu hồi cả quyền cấp tay; bật lại
  nhân viên đã ngừng thì quyền tự sống lại; nhập nhân sự bằng Excel không áp quyền mặc định.

## Câu hỏi phải chốt trước khi làm

1. Ai làm phía repo dego-ketoan (đường đọc / ghi cho ERP)?
2. Xem phiên gần thời gian thực ở ERP (vài giây) có cần không, hay một phút là đủ?
3. Tên DB thật của dego-ketoan trên VPS (`server/.env` không có trong repo)?
4. Webvpn có dọn phiên cũ sau một thời gian không? ERP giữ lịch sử phiên bao lâu (PCN-KT-06)?
5. Lệnh cấp quyền từ ERP đứng tên ai bên webvpn: tài khoản máy ERP, hay tài khoản webvpn của chính người bấm (khi đã khớp)?
   Luật "trưởng phòng chỉ cấp cho phòng mình" bên webvpn xét theo người đứng tên.
