# YÊU CẦU CHỨC NĂNG — KẾ TOÁN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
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
| CN-KT-01 | Quyền kết nối: ma trận nhân viên x máy chủ, bật / tắt từng ô, cấp ngoài phạm vi | Kế toán trưởng, trưởng phòng | `/accounting/vpn-access` | Chưa (đã có trang trống) | duoc-CR-805 |
| CN-KT-02 | Máy chủ kế toán: thêm / sửa / ngừng, phạm vi pháp nhân / phòng ban, tên miền | Kế toán trưởng | `/accounting/vpn-servers` | Chưa (đã có trang trống) | duoc-CR-805 |
| CN-KT-03 | Thiết bị VPN của nhân viên | Kế toán trưởng | `/accounting/vpn-devices` | Chưa (đã có trang trống) | duoc-CR-805 |
| CN-KT-04 | Phiên kết nối: đang nối, lịch sử, ngắt phiên | Kế toán trưởng, trưởng phòng | `/accounting/vpn-sessions` | Chưa (đã có trang trống) | duoc-CR-805 |
| CN-KT-05 | Tổng quan phân hệ | Ai có một khóa `vpn_*` bất kỳ | `/accounting` | Đang làm (chỉ lối vào, chưa số liệu) | duoc-CR-805 |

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
