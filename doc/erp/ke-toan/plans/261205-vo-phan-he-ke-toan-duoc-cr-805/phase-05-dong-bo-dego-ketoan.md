# P5: Đồng bộ với dego-ketoan (chốt sau)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Trạng thái | Chốt sau (quyết định Q4) |
| Phụ thuộc | P4 + trả lời câu hỏi treo 1 đến 4 của [plan.md](plan.md) |

Phase này mới là phase làm cho ERP có hiệu lực thật. Ghi sẵn phương án đề nghị để lúc chốt khỏi soi lại từ đầu.

## Ràng buộc

- App máy bàn **không đổi** (Q3). App gọi `apivpn.degoholding.vn` với đường dẫn, cookie `refresh_token` (Path `/auth`) và
  dạng lỗi riêng, đã đóng cứng trong tệp exe. Mọi đồng bộ phải đi giữa **hai máy chủ**, không đi qua app.
- dego-ketoan nối và ngắt NetBird lúc nhân viên bấm Kết nối; nó cần thấy đúng `access_grants.allowed` của nó.
- Nhân viên khớp hai bên theo **mã NV** (`users.employee_code` ↔ `tab_employee.code`), dự phòng theo email.

## Phương án đề nghị: ERP là nguồn của cấu hình, dego-ketoan là nguồn của phiên

| Dữ liệu | Chiều | Cách |
|---|---|---|
| Máy chủ, phạm vi, tên miền | ERP → dego | ERP gọi API ký HMAC (`core/sync_signature.py`) sang dego mỗi khi sửa; dego tự lo NetBird như hiện nay |
| Quyền kết nối | ERP → dego | như trên, theo từng ô |
| Nhân sự (người mới, nghỉ việc, đổi phòng) | ERP → dego | cùng kênh; dego bỏ màn Nhân sự / Phòng ban / Công ty |
| Phiên, thiết bị | dego → ERP | việc nền Celery mỗi phút kéo về, hoặc dego đẩy sang. Chỉ đọc ở ERP |
| Ngắt phiên từ ERP | ERP → dego | gọi API kill của dego |

Mỗi lượt ghi vào sổ đồng bộ (`sync_log`, thêm nguồn `dego_ketoan` ở `sync_log/registry.py`) để màn **Sổ đồng bộ** của
Quản trị soi được lỗi. Việc nền mới phải khai `job_run/registry.py`.

## Nạp dữ liệu đầu (làm một lần, trước khi bật đồng bộ)

Script `backend/scripts/nap_vpn_tu_dego_ketoan.py`: đọc DB `dego_ketoan`, ghi vào 6 bảng VPN kèm `legacy_id`. Có
`--dry-run` (in số dòng khớp / không khớp nhân viên). Nhân viên không khớp mã thì in danh sách để người sửa tay, không tự tạo.

## Việc phía repo dego-ketoan

- Thêm đường nhận đồng bộ có ký HMAC.
- Khóa các màn sửa trên webvpn (chỉ còn xem), để tránh hai nơi cùng sửa.

## Câu hỏi phải chốt trước khi làm

Xem mục "Câu hỏi còn treo" của `plan.md`. Thêm hai câu:
1. Có cần xem phiên gần thời gian thực ở ERP (vài giây) không, hay một phút là đủ?
2. Tên DB thật của dego-ketoan trên VPS (`server/.env` không có trong repo) là gì?
