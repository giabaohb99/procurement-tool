# Rà mã vpn_app P2-P5 (08/12/2026) và cách xử lý

| # | Mức | Phát hiện | Xử lý |
|---|---|---|---|
| C1 | Chặn | Webvpn xóa người / máy chủ thì phiên ERP bị xóa cứng theo dây chuyền, peer kẹt lại trong nhóm NetBird | `inbound_refs.close_erp_sessions`: phiên ERP chỉ đóng (KILLED), không xóa; đối soát gỡ peer |
| C2 | Chặn | Thu quyền / ngừng máy chủ không cắt phiên ERP đang nối | `still_permitted` kiểm ở mỗi nhịp + việc nền; hết quyền thì đóng KILLED và gỡ peer |
| C3 | Chặn | GET-sửa-PUT nhóm NetBird bị ghi đè khi nhiều tiến trình cùng sửa | Khóa có tên MySQL theo nhóm (`named_lock`), việc nền một lượt một lúc, ghi phiên TRƯỚC khi cấp quyền, vòng đối soát nhóm (`session_sweeper.reconcile_groups`) |
| S1 | Nên sửa | Gỡ quyền hụt không bao giờ thử lại | Đối soát 15 giây gỡ mọi peer ERP đã cấp trong 24 giờ mà không còn phiên mở |
| S2 | Nên sửa | Quản trị ngắt phiên ERP báo thành công dù gỡ hụt | Trả 502 `vpn_revoke_pending` kèm câu rõ |
| S3 | Nên sửa | Đếm OTP sai thủng trần khi gọi song song | UPDATE cộng dồn có điều kiện, kiểm số dòng |
| S4 | Nên sửa | Phát hành đọc tệp trước khi kiểm khóa | `ensure_release_token` trước `file.read()` |
| S5 | Nên sửa | Không có trần gọi cho setup-key / register / connect | 5 / 10 / 20 lần mỗi phút |
| S6 | Nên sửa | Dọn phiên sau đặt lại mật khẩu không bọc lỗi | Bọc try, ghi log |
| S7 | Nên sửa | `register` sửa dòng gương của webvpn | Giữ (gộp theo mã peer giống cửa nhận); ghi nhận |

Gợi ý nhỏ chưa làm: dọn bảng `tab_vpn_password_reset`, `connect` đồng thời tạo hai phiên, gốc link cập nhật đọc từ
header `Host`.

Câu hỏi còn mở: nhóm `employees` trên NetBird có nằm trong chính sách truy cập nào không (nếu có, setup key dùng lại
không thu hồi khi khóa tài khoản là lỗ thật).
