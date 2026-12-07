# YÊU CẦU CHỨC NĂNG — KẾ TOÁN

| | |
|---|---|
| Bản | 1.2 |
| Ngày | 07/12/2026 |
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
| Nhân viên | Không vào phân hệ; nối VPN bằng app máy bàn |

## 2. Danh sách chức năng

| Mã | Chức năng | Ai dùng | Màn / nơi dùng | Trạng thái | CR |
|---|---|---|---|---|---|
| CN-KT-01 | Quyền kết nối: ma trận nhân viên x máy chủ, bật / tắt từng ô (gửi sang webvpn khi đồng bộ hai chiều), chi tiết từng người, cấp ngoài phạm vi | Kế toán trưởng, trưởng phòng (cấp ngoài phạm vi cần quyền duyệt) | `/accounting/vpn-access` | Có | duoc-CR-805 |
| CN-KT-02 | Máy chủ kế toán: thêm / sửa / ngừng, phạm vi pháp nhân / phòng ban, tên miền | Kế toán trưởng | `/accounting/vpn-servers` | Có (gắn thiết bị NetBird cho máy chủ vẫn làm ở webvpn) | duoc-CR-805 |
| CN-KT-03 | Thiết bị VPN của nhân viên | Kế toán trưởng | `/accounting/vpn-devices` | Có (chỉ xem) | duoc-CR-805 |
| CN-KT-04 | Phiên kết nối: dòng thời gian Hoạt động của mọi người (kết nối máy chủ, đăng nhập / đăng xuất app), lọc nhân sự / máy chủ / khoảng ngày; ngắt phiên đang nối; chặn / bỏ chặn địa chỉ IP | Kế toán trưởng, trưởng phòng | `/accounting/vpn-sessions` | Có | duoc-CR-805 |
| CN-KT-05 | Tổng quan phân hệ: số máy chủ đang chạy, nhân sự có quyền, đang kết nối, đăng nhập hôm nay, thiết bị; khối Đang kết nối, Đồng bộ webvpn (chế độ, lần nhận cuối, ô chờ gửi / bị từ chối), Hoạt động gần đây; tự làm mới 30 giây | Ai có một khóa `vpn_*` bất kỳ (mỗi khối theo quyền của khóa đó) | `/accounting` | Có | duoc-CR-805 |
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
