# KẾ TOÁN

| | |
|---|---|
| Bản | 1.3 |
| Ngày | 10/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

## Phân hệ này là gì

Phân hệ Kế toán của ERP v2 (thẻ **Kế toán**, đường `/accounting`). Cụm đầu tiên là **Phân quyền kết nối**: dời hệ cấp quyền
VPN NetBird của dego-ketoan (nhân viên nối vào máy chủ phần mềm kế toán) vào ERP. Đồng bộ **hai chiều, webvpn là chính,
ERP là phụ** (chốt 07/12/2026): bảng ERP là bản gương của webvpn, người dùng / công ty / phòng ban bên webvpn được ánh xạ
sang nhân sự ERP. Tách riêng khỏi phân hệ Tài chính (Công nợ, Yêu cầu thanh toán).

## Tới đâu rồi

| Mảng | Trạng thái | Ghi chú |
|---|---|---|
| Vỏ phân hệ: thẻ, menu, 4 khóa quyền VPN | Xong | duoc-CR-805 P1 |
| Bảng gương VPN (11 bảng, dấu vết đồng bộ hai chiều, webvpn là chính) | Xong, đã nạp dữ liệu webvpn | P2 |
| API đọc bản gương, ghi ý muốn sửa (chờ đẩy), khớp nhân sự ERP | Xong | P3 |
| Màn Quyền kết nối, Máy chủ kế toán, Thiết bị, Phiên kết nối, Tổng quan (quản trị và bản riêng của nhân viên); thao tác ngắt phiên, chặn IP, cấp tài khoản VPN; giao diện điện thoại dạng thẻ | Xong, chạy trên dev | P4 |
| Cửa nhận webhook `POST /api/sync/webvpn/events` + đồng bộ hai chiều (chọn được một chiều / hai chiều) | Xong | P5 |
| Nạp ảnh chụp dữ liệu webvpn (script xuất chỉ đọc + script nạp) | Xong | P5 |
| Đối chiếu trọn định kỳ giữa hai bên | Chưa làm | P5 |
| Hướng dẫn sử dụng (8 bài) và cẩm nang Trợ lý AI `ke-toan-vpn` | Xong, đã nạp trên dev 10/12/2026 | — |

Nhân viên chỉ vào phân hệ khi được phân quyền Kế toán và khi đó chỉ thấy Tổng quan riêng của chính mình; app kết nối
của nhân viên không đổi.

## Đọc gì trước

| Muốn biết | Đọc |
|---|---|
| Làm được gì | [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) |
| Chạy tốt cỡ nào, ai được xem gì | [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) |
| Bảng dữ liệu, dấu vết đồng bộ, luật xung đột | [phase 02 của kế hoạch](plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-02-csdl-vpn.md) |
| Gọi API nào | [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) |
| Kế hoạch đang làm | [plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md](plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md) |
| Hướng dẫn người dùng | Trung tâm trợ giúp, thẻ **Hướng dẫn sử dụng Kế toán – Quyền kết nối VPN** (8 bài); tài liệu song song [chuc-nang/10-quyen-ket-noi-vpn.md](chuc-nang/10-quyen-ket-noi-vpn.md) |

## Mục lục

| Tệp | Nội dung | Trạng thái |
|---|---|---|
| [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) | Chức năng CN-KT-01..05 | Nháp |
| [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) | Yêu cầu phi chức năng | Nháp |
| [chuc-nang/10-quyen-ket-noi-vpn.md](chuc-nang/10-quyen-ket-noi-vpn.md) | Tài liệu chức năng Quyền kết nối VPN, song song bài HDSD (`seed_help_ke_toan_vpn.py`) và cẩm nang trợ lý `ke-toan-vpn` | Nháp |
| [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) | Đường API | Nháp |
| [plans/261205-vo-phan-he-ke-toan-duoc-cr-805/](plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md) | Kế hoạch dời dego-ketoan, 5 phase | Đang làm |

## Mã nguồn

- Backend: `backend/app/modules/vpn/` (bảng gương + dấu vết đồng bộ), bộ mã `backend/app/core/vpn_codes.py`, khóa quyền `vpn_*` ở `backend/app/core/permissions.py`
- Giao diện v2: `frontend-v2/src/modules/accounting/`
- Hệ cũ: repo `dego-ketoan` (máy chủ FastAPI, web quản trị, app máy bàn Go/Wails)
