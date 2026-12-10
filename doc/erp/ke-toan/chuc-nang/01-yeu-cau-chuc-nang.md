# YÊU CẦU CHỨC NĂNG — KẾ TOÁN

| | |
|---|---|
| Bản | 1.5 |
| Ngày | 10/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

Bản nháp: mới có vỏ phân hệ. Luật chi tiết của từng chức năng lấy từ hệ dego-ketoan và ghi ở
[kế hoạch](../plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md) (phase 03); điền vào mục 3 khi làm xong P3, P4.

## 1. Người dùng và vai trò

| Vai trò (mã vai trò) | Làm gì trong phân hệ |
|---|---|
| Quản trị hệ thống (`admin`) | Mọi việc |
| Kế toán trưởng (chưa tạo, P3) | Cấp / thu hồi quyền kết nối cho mọi người, kể cả ngoài phạm vi; quản lý máy chủ; ngắt phiên |
| Trưởng phòng (`dept_head`, P3 thêm quyền) | Cấp quyền kết nối cho nhân viên phòng mình, trong phạm vi máy chủ |
| Nhân viên | Nối VPN bằng app máy bàn Dego Ketoan. Chỉ vào phân hệ khi được phân quyền Kế toán (quyền xem phạm vi *Của mình*); khi đó chỉ thấy **Tổng quan riêng của chính mình**: máy chủ được phép, hoạt động, thiết bị, IP và cụm tải app — không thấy dữ liệu của người khác, không cấp quyền. Không gán thì không thấy menu Kế toán (quản trị gán tay, không vai trò chuẩn nào có sẵn quyền VPN) |

## 2. Danh sách chức năng

| Mã | Chức năng | Ai dùng | Màn / nơi dùng | Trạng thái | CR |
|---|---|---|---|---|---|
| CN-KT-01 | Quyền kết nối: ma trận nhân viên x máy chủ, bật / tắt từng ô (gửi sang webvpn khi đồng bộ hai chiều), tick chọn nhiều người rồi cấp / thu quyền hàng loạt cho một hoặc mọi máy chủ, chi tiết từng người, cấp ngoài phạm vi | Kế toán trưởng, trưởng phòng (cấp ngoài phạm vi cần quyền duyệt) | `/accounting/vpn-access` | Có | duoc-CR-805 |
| CN-KT-02 | Máy chủ kế toán: danh sách, thêm, ngừng / mở lại, xóa; bấm một máy mở trang chi tiết y webvpn — thẻ Thông tin sửa tại chỗ (tên, thiết bị NetBird chọn từ danh sách sống, địa chỉ tự điền theo IP thiết bị, cổng SQL, ghi chú), thẻ Phạm vi truy cập (tab Công ty / Phòng ban, mỗi tab tự lưu), thẻ Tên miền (gán nhãn, đặt hiển thị, gỡ), cảnh báo Mất thiết bị; chia hai tab Thông tin (gồm cả Tên miền) · Người có quyền (bảng người đang được bật quyền vào máy, tìm + lọc Công ty / Phòng ban / Phiên + phân trang, một bảng duy nhất, cột Phiên có IP, thiết bị, giờ nối và nút Ngắt cho người đang kết nối, thu quyền tại chỗ) | Kế toán trưởng | `/accounting/vpn-servers`, `/accounting/vpn-servers/:id` | Có | duoc-CR-805 |
| CN-KT-03 | Thiết bị: y trang Thiết bị webvpn, đọc sống NetBird (tên, loại máy chủ / thiết bị, người dùng, IP, Online / Offline, OS, phiên bản, lần cuối online); lọc tìm tên / tên máy / IP, loại, trạng thái, OS, phiên bản; đổi tên, xóa thiết bị (gửi lệnh sang webvpn) | Kế toán trưởng (người chỉ có phạm vi của mình xem thiết bị của mình ở Tổng quan) | `/accounting/vpn-devices` | Có | duoc-CR-805 |
| CN-KT-04 | Phiên kết nối: dòng thời gian Hoạt động của mọi người (kết nối máy chủ, đăng nhập / đăng xuất app), lọc nhân sự / máy chủ / khoảng ngày; ngắt phiên đang nối; chặn / bỏ chặn địa chỉ IP | Kế toán trưởng, trưởng phòng | `/accounting/vpn-sessions` | Có | duoc-CR-805 |
| CN-KT-05 | Tổng quan phân hệ: số máy chủ đang chạy, nhân sự có quyền, đang kết nối, đăng nhập hôm nay, thiết bị; ô tải app nhân viên (bộ cài Windows do webvpn phát) cuối dải số liệu; khối Giám sát truy cập (ai đang nối, ngắt ngay trên dòng); khối Hoạt động có lọc nhân sự / máy chủ / khoảng ngày + phân trang; tự làm mới 15 giây. Nhân viên chỉ có phạm vi của mình thấy bản riêng: hồ sơ VPN, máy chủ được phép, hoạt động, thiết bị / IP của chính mình + cụm tải app | Ai có một khóa `vpn_*` bất kỳ (mỗi khối theo quyền của khóa đó) | `/accounting` | Có | duoc-CR-805 |
| CN-KT-06 | Đồng bộ với webvpn: một chiều (webvpn → ERP, công tắc ERP khóa) hoặc hai chiều (sửa quyền ở ERP gửi sang webvpn); webvpn là bên chính, xung đột thì webvpn thắng | Quản trị hệ thống (ô **Đồng bộ hai chiều với webvpn** ở Cấu hình) | `/system/settings` | Có | duoc-CR-805 |

## 3. Chi tiết từng chức năng

Chưa viết. Xem phase 03 và 04 của kế hoạch.

## 4. Luồng trạng thái chứng từ (nếu có)

Không áp dụng: phân hệ không có chứng từ duyệt.

## 5. Câu hỏi còn mở

| # | Câu hỏi | Ai trả lời | Hạn |
|---|---|---|---|
| 1 | Đồng bộ chiều nào giữa ERP và dego-ketoan | Anh Được | Trước P5 |
| 2 | Ai làm NetBird khi thêm máy chủ: ERP hay dego-ketoan | Anh Được | Trước P5 |
| 3 | Có tắt hẳn backend dego-ketoan về sau không | Anh Được | Trước P5 |
