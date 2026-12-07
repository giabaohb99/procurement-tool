# YÊU CẦU PHI CHỨC NĂNG — KẾ TOÁN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

Bản nháp: đã có bảng gương (P2), chưa có API. Các dòng *Chưa đo* điền ở P3 đến P5 của
[kế hoạch](../plans/261205-vo-phan-he-ke-toan-duoc-cr-805/plan.md).

| Mã | Nhóm | Yêu cầu (đo được) | Cách kiểm | Hiện trạng |
|---|---|---|---|---|
| PCN-KT-01 | Hiệu năng | Ma trận quyền phân trang tại máy chủ; số truy vấn mỗi trang cố định, không tăng theo số máy chủ | Bài kiểm đếm truy vấn (P3) | Chưa đo |
| PCN-KT-02 | Phân quyền | Bốn khóa `vpn_access`, `vpn_server`, `vpn_device`, `vpn_session`; nằm trong `_SYS_ENTITIES` (Quản lý thu mua không tự có). Quyền / thiết bị / phiên lọc theo pháp nhân + phòng ban của nhân sự ERP (khuôn quỹ phép); người webvpn chưa khớp chỉ phạm vi `all` thấy; máy chủ `PUBLIC` có lý do | `test_vpn_bang_guong_cr805.py`, `test_pham_vi_luat_bat_bien.py` | Đạt ở tầng bảng (chưa có API) |
| PCN-KT-03 | Dữ liệu nhạy cảm | Không chép mật khẩu, token, khóa NetBird (PAT, setup key), quyền vai trò của webvpn; chỉ giữ id nhóm / chính sách | `test_vpn_bang_guong_cr805.py` (bảng người dùng không có cột bí mật) | Đạt ở tầng bảng |
| PCN-KT-04 | Giới hạn đầu vào | Cửa nhận: chuỗi dài quá cột thì sự kiện LỖI (không cắt ngầm); chữ trạng thái lạ thì LỖI (không rơi về mặc định). API P3: mọi `String(n)` có `max_length` ở schema | `test_vpn_webhook_cr805.py`; `test_canh_do_dai_o_chu_cr538.py` (P3) | Đạt ở cửa nhận |
| PCN-KT-05 | Nhật ký và truy vết | Cấp / thu hồi quyền, ngắt phiên, sửa máy chủ đều ghi `audit` | Bài kiểm P3 | Chưa đo |
| PCN-KT-06 | Lưu trữ và dọn dữ liệu | Phiên kết nối tăng nhanh: chốt thời gian giữ ở P5 | | Chưa đo |
| PCN-KT-07 | Sao lưu và khôi phục | Bảng VPN nằm trong DB `procurement`, theo bản sao lưu chung | | Chưa đo |
| PCN-KT-08 | Đồng thời | Webvpn thắng khi hai bên cùng sửa (so `remote_hash` + `sync_state`); UNIQUE(người, máy chủ) buộc lượt kéo gộp vào dòng ERP đang chờ đẩy; `remote_id` UNIQUE, cho nhiều NULL | `test_vpn_bang_guong_cr805.py` | Đạt ở tầng bảng; luật xung đột viết ở P5 |
| PCN-KT-09 | Tích hợp | Đồng bộ hai chiều, webvpn là chính. Webvpn bắn thay đổi sang cửa nhận ký HMAC (sai chữ ký / cầu dao tắt → 401, không ghi gì); mỗi sự kiện ghi `tab_sync_log` trước khi áp, trùng `event_id` bỏ qua, một sự kiện hỏng không làm hỏng cả lô (tối đa 200). App máy bàn KHÔNG đổi | `test_vpn_webhook_cr805.py` (19 ca) + chạy thử trên MySQL local | Đạt chiều nhận; chiều đẩy và đối chiếu chưa làm |
| PCN-KT-10 | Khả dụng và thiết bị | Ma trận trên điện thoại đổi sang thẻ theo nhân viên | Soát bằng `emulate` (P4) | Chưa đo |
| PCN-KT-11 | Pháp lý | Không áp dụng: không xử lý dữ liệu kế toán, chỉ quyền truy cập máy chủ | | — |
| PCN-KT-12 | Vận hành | Việc nền kéo phiên / thiết bị từ dego-ketoan (P5) phải khai `job_run/registry.py` | `test_so_viec_chay_ngam_cr703.py` | Chưa đo |
