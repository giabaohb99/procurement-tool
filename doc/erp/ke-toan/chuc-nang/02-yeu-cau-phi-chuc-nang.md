# YÊU CẦU PHI CHỨC NĂNG — KẾ TOÁN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

Bản nháp ở đợt vỏ: chưa có bảng, chưa có API. Các dòng *Chưa đo* điền ở P2 đến P5 của
[kế hoạch](../plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md).

| Mã | Nhóm | Yêu cầu (đo được) | Cách kiểm | Hiện trạng |
|---|---|---|---|---|
| PCN-KT-01 | Hiệu năng | Ma trận quyền phân trang tại máy chủ; số truy vấn mỗi trang cố định, không tăng theo số máy chủ | Bài kiểm đếm truy vấn (P3) | Chưa đo |
| PCN-KT-02 | Phân quyền | Bốn khóa `vpn_access`, `vpn_server`, `vpn_device`, `vpn_session`; nằm trong `_SYS_ENTITIES` (Quản lý thu mua không tự có). Đợt vỏ khai phạm vi `PUBLIC` tạm, P2 đổi sang cột thật | `test_pham_vi_khai_du_b07.py`, `test_pham_vi_luat_bat_bien.py` | Đạt ở mức vỏ |
| PCN-KT-03 | Dữ liệu nhạy cảm | Không lưu khóa NetBird (PAT, setup key) trong DB ERP; chỉ giữ id nhóm / chính sách | Soát mã P2, P3 | Chưa đo |
| PCN-KT-04 | Giới hạn đầu vào | Mọi `String(n)` có `max_length` ở schema | `test_canh_do_dai_o_chu_cr538.py` (P3) | Chưa đo |
| PCN-KT-05 | Nhật ký và truy vết | Cấp / thu hồi quyền, ngắt phiên, sửa máy chủ đều ghi `audit` | Bài kiểm P3 | Chưa đo |
| PCN-KT-06 | Lưu trữ và dọn dữ liệu | Phiên kết nối tăng nhanh: chốt thời gian giữ ở P5 | | Chưa đo |
| PCN-KT-07 | Sao lưu và khôi phục | Bảng VPN nằm trong DB `procurement`, theo bản sao lưu chung | | Chưa đo |
| PCN-KT-08 | Đồng thời | UNIQUE(nhân viên, máy chủ) ở bảng quyền; bật / tắt cùng ô hai lần không tạo dòng trùng | Bài kiểm P2 | Chưa đo |
| PCN-KT-09 | Tích hợp | App máy bàn KHÔNG đổi, vẫn gọi backend dego-ketoan; đồng bộ chỉ đi giữa hai máy chủ, có sổ đồng bộ | P5 | Chưa đo |
| PCN-KT-10 | Khả dụng và thiết bị | Ma trận trên điện thoại đổi sang thẻ theo nhân viên | Soát bằng `emulate` (P4) | Chưa đo |
| PCN-KT-11 | Pháp lý | Không áp dụng: không xử lý dữ liệu kế toán, chỉ quyền truy cập máy chủ | | — |
| PCN-KT-12 | Vận hành | Việc nền kéo phiên / thiết bị từ dego-ketoan (P5) phải khai `job_run/registry.py` | `test_so_viec_chay_ngam_cr703.py` | Chưa đo |
