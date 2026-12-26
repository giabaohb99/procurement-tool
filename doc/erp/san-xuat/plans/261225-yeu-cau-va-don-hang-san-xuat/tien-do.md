# Tiến độ: Yêu cầu sản xuất và Đơn hàng sản xuất

Bảng này để chủ dự án nắm nhanh việc đang ở đâu. A1 cập nhật mỗi khi có một mốc (một phần được đẩy, rà xong, dựng dev). Chi tiết nằm ở [plan.md](plan.md), [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md), [phieu-kiem.md](phieu-kiem.md).

**Cập nhật gần nhất:** 26/12/2026, khoảng 12:35.

## 1. Nhìn nhanh

Chữ dùng trong bảng: *Xong* là đã đẩy lên erp-v2; *Rà đạt* là Agent 4 đã rà và không còn lỗi chặn; *Dữ liệu mẫu* là màn chạy được nhưng chưa nối máy chủ.

| Phần việc | Máy chủ | Màn hình | Agent 4 rà | Trên dev |
|---|---|---|---|---|
| **Duyệt nhiều nhánh** (Pháp lý trước, sáu bộ phận cùng lúc) | **Xong, đã đẩy** (ff3319188). Agent 3 báo 1.345 bài duyệt cũ đạt, 43 bài mới đạt | Có ô khai cách chạy và mã nhánh ở màn khai luồng | Agent 4 chạy lại bộ 1.860 bài của mốc sáng và rà | Chưa. Chỉ lên dev sau khi Agent 4 rà đạt, vì chạm tám loại chứng từ đang dùng |
| **Yêu cầu sản xuất** (danh sách, chi tiết, tạo và sửa, popup dòng) | Xong, hai sửa nhỏ đã đẩy (chờ Agent 4 kiểm lại) | Xong bốn màn, **đã nối máy chủ thật**; Agent 6 đã bấm thử ba vai trên máy chủ tạm ở máy | Rà đạt; thử ráp thật 27 lượt gọi khớp | **Đã lên dev** (bản 390bdee57), 15 tài khoản thử đã có; Agent 4 đang bấm thật theo phiếu kiểm |
| **Đơn hàng sản xuất** tới bước gửi nơi gia công | Xong phần một (lập, sửa, lên đơn, tách, trạng thái). Ba lỗi chặn, lỗ phạm vi công ty, múi giờ đã sửa. Còn khung bộ phận ghi và in mẫu | Xong danh sách, thẻ Chờ lên đơn, trang tạo và sửa, trang chi tiết, các hộp Tách đơn, Đổi trạng thái, Đóng và Mở lại (dữ liệu mẫu, phần gọi máy chủ đã viết sẵn). Còn popup dòng, khung bộ phận ghi, lưới bảy bộ phận đọc nhánh thật | Màn danh sách và Chờ lên đơn rà đạt. API phần một: sau sửa **rà đạt** (55 bài, tám đường ghi đều chặn vượt phạm vi công ty). Trang tạo, sửa và chi tiết đơn: lỗi chặn đã sửa, chưa kiểm lại. **Agent 6 đang thử ráp các màn Đơn hàng với máy chủ thật** (rà chéo, vì Agent 4 dồn việc) | Chưa |
| **Nhập kho** (lần nhập sinh phiếu kho, số dồn về đơn và yêu cầu) | Chưa bắt đầu | Chưa bắt đầu | Chưa | Chưa |
| **Tiến độ sản xuất**, bản in danh sách hàng cần nhận, công nợ nơi gia công | Chưa bắt đầu | Xong màn Tiến độ (dữ liệu mẫu) | Chưa | Chưa |
| **Kiểm thử** | Phiếu kiểm bản 0.13; kịch bản sinh dữ liệu lớn và đo tốc độ đã sẵn; bộ bài kiểm duyệt cũ của tám loại chứng từ đã chạy xong làm mốc: **không có bài đỏ có sẵn** (các bài đỏ lúc chạy đều do môi trường thử thiếu Redis, chạy lại đủ môi trường thì đạt hết) | | | |

## 2. Ai đang làm gì

| Agent | Đang làm | Việc kế |
|---|---|---|
| Agent 5 (máy chủ) | Nối Đơn hàng vào bộ máy duyệt nhiều nhánh; khung bộ phận ghi; chữ ký hàm nhập kho cho Agent 3 | Luồng bảy bộ phận trong dữ liệu thử của dev; in mẫu |
| Agent 3 (máy chủ) | Chờ chữ ký hàm từ Agent 5 để viết hàm đồng bộ lần nhập sang phiếu kho | In đơn cơ bản |
| Agent 2 (màn hình) | Lưới bảy bộ phận đọc nhánh thật; khung bộ phận ghi | Popup dòng đơn (phần sửa số đặt); bật các màn Đơn hàng sang máy chủ thật khi Agent 6 thử ráp đạt |
| Agent 6 (màn hình) | Thử ráp các màn Đơn hàng của Agent 2 với máy chủ thật (rà chéo) | Nối màn Tiến độ khi có API |
| Agent 4 (kiểm thử) | Bấm thật phần Yêu cầu trên dev; chạy lại 1.860 bài duyệt trên mã có phần duyệt nhiều nhánh | Rà phần duyệt nhiều nhánh; rà các hộp của đơn |

## 3. Mốc kế tiếp

1. **Chủ dự án bấm thử phần Yêu cầu sản xuất trên dev.** Đăng nhập bằng tài khoản thử (mật khẩu bằng chính mã), ví dụ SX_KD lập yêu cầu, SX_TPKD duyệt. Nút Lên đơn còn tắt, các màn Đơn hàng và Tiến độ còn dữ liệu mẫu, có dải nhắc.
2. Agent 4 rà phần duyệt nhiều nhánh (đã đẩy); Agent 5 nối Đơn hàng vào đó.
3. Các màn Đơn hàng chuyển sang máy chủ thật, rồi dựng dev phần Đơn hàng sản xuất.

## 4. Đang chờ chủ dự án

- Bấm thử phần Yêu cầu sản xuất trên dev và báo chỗ chưa đúng ý.
- Phiên Agent 3 và Agent 6 hiện nhãn chờ trả lời một hộp hỏi.
- Xem các điều A1 chốt thay ở plan mục 15, điều 11 tới 39; thấy sai thì báo. Điều đáng xem nhất: điều 14 (đổi nơi gia công hoặc công ty thì bảy bộ phận duyệt lại), 19 (nút Bỏ phần còn lại), 30 (Quản lý làm được mọi việc của Chuyên viên), 33 (thương hiệu bắt buộc khi gửi duyệt).

## 5. Việc đã gác

- Chuyển đơn đang làm dở từ sheet sang ERP: làm sau, theo ý chủ dự án ngày 26/12. Bản phác giữ ở [thiet-ke-chuyen-don-tu-sheet.md](thiet-ke-chuyen-don-tu-sheet.md).
- Lát 2: mẫu in riêng theo nơi gia công, tải bộ hồ sơ, phiếu xuất vật tư từ đơn.

## 6. Nhật ký mốc

| Ngày giờ | Mốc |
|---|---|
| 25/12 | Chủ dự án duyệt bản mẫu màn hình |
| 26/12 sáng | Có đủ thiết kế dữ liệu, tài liệu API; chia việc theo tính năng cho năm agent |
| 26/12 | Khung giao diện chung; bảng dữ liệu và ba khóa quyền; bốn màn Yêu cầu; màn Tiến độ |
| 26/12 | API Yêu cầu sản xuất, rà đạt, thử ráp thật khớp |
| 26/12 | Màn danh sách đơn, thẻ Chờ lên đơn, trang tạo và sửa đơn; API Đơn hàng phần một |
| 26/12 khoảng 12:15 | Phần duyệt nhiều nhánh của Agent 3 lên erp-v2 (chưa lên dev) |
| 26/12 khoảng 11:35 | **Phần Yêu cầu sản xuất lên dev** (bản 390bdee57); 15 tài khoản thử, luồng duyệt một bước, 9 nơi gia công, 5 mã thành phẩm mẫu |
