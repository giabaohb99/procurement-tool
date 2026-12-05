# KẾ TOÁN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

## Phân hệ này là gì

Phân hệ Kế toán của ERP v2 (thẻ **Kế toán**, đường `/accounting`). Cụm đầu tiên là **Phân quyền kết nối**: dời hệ cấp quyền
VPN NetBird của dego-ketoan (nhân viên nối vào máy chủ phần mềm kế toán) vào ERP, dùng lại nhân sự / pháp nhân / phòng ban
/ vai trò của ERP thay vì giữ bản riêng. Tách riêng khỏi phân hệ Tài chính (Công nợ, Yêu cầu thanh toán).

## Tới đâu rồi

| Mảng | Trạng thái | Ghi chú |
|---|---|---|
| Vỏ phân hệ: thẻ, menu, 4 khóa quyền VPN | Đang làm | duoc-CR-805 P1 |
| Bảng dữ liệu VPN | Chưa làm | P2 |
| API cấp quyền, luật phạm vi, thu hồi khi nghỉ việc | Chưa làm | P3 |
| Màn ma trận quyền, máy chủ, thiết bị, phiên | Chưa làm | P4 |
| Đồng bộ với dego-ketoan | Chốt sau | P5 |

Trong lúc chưa xong P5, việc cấp quyền thật vẫn làm ở trang quản trị VPN cũ (webvpn.degoholding.vn); app kết nối của
nhân viên không đổi.

## Đọc gì trước

| Muốn biết | Đọc |
|---|---|
| Làm được gì | [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) |
| Chạy tốt cỡ nào, ai được xem gì | [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) |
| Gọi API nào | [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) (chưa có đường nào) |
| Kế hoạch đang làm | [plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md](plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md) |
| Hướng dẫn người dùng | Chưa có (viết ở P4) |

## Mục lục

| Tệp | Nội dung | Trạng thái |
|---|---|---|
| [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) | Chức năng CN-KT-01..05 | Nháp |
| [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) | Yêu cầu phi chức năng | Nháp |
| [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) | Đường API | Nháp |
| [plans/261205-vo-phan-he-ke-toan-duoc-cr-805/](plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md) | Kế hoạch dời dego-ketoan, 5 phase | Đang làm |

## Mã nguồn

- Backend: chưa có (P3 tạo `backend/app/modules/vpn/`); khóa quyền ở `backend/app/core/permissions.py` (`vpn_*`)
- Giao diện v2: `frontend-v2/src/modules/accounting/`
- Hệ cũ: repo `dego-ketoan` (máy chủ FastAPI, web quản trị, app máy bàn Go/Wails)
