# Phase 03: kịch bản dùng thử phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Kịch bản viết theo việc hằng ngày, người của phòng tự làm trên dev sau khi nạp dữ liệu.

## 1. Kiểm dữ liệu sau khi nạp

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 1 | Đếm số mã thành phẩm, vật tư, định mức, tên pháp lý trên ERP | Khớp số dòng của sheet trừ các dòng trong báo cáo lệch |
| 2 | Lấy 20 mã hàng của 97 đơn đang chạy, mở thẻ cho đơn | Tên pháp lý, quy cách thùng, chai, nắp, nhãn, thùng khớp dòng tương ứng ở sheet điều phối |
| 3 | Mở báo cáo lệch | Mỗi dòng lệch có mã, sheet nguồn, lý do; phòng xác nhận dòng nào sửa ở nguồn |

## 2. Thiết kế

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 4 | Tìm một mã hàng theo tên, lọc theo thương hiệu | Ra đúng mã trong dưới 2 giây |
| 5 | Mở tab Định mức bao bì, đổi mã thùng | Tên thùng đổi theo; nhật ký có dòng mới |
| 6 | Bấm *Lấy nhãn chính dán thùng* | Dòng nhãn dán thùng nhận cùng mã nhãn, số lượng 1 chia quy cách thùng |
| 7 | Đổi nhãn trạng thái *Nhãn* sang *Cần in lại* không ghi chú | Bị chặn, yêu cầu ghi chú |
| 8 | Từ một mã chai, mở *Dùng ở đâu* | Ra đủ các mã hàng đang dùng chai đó |

## 3. Pháp lý

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 9 | Bấm *Sắp hết hạn trong 180 ngày* | Ra đúng các tên có giấy tờ hết hạn trong 180 ngày tới |
| 10 | Thêm một dòng giấy tờ có ngày hết hạn đã qua | Nhãn *Hết hạn*; mã hàng dùng tên này đổi nhãn pháp lý theo |
| 11 | Thêm nơi gia công được phép thứ tư cho một tên | Lưu được (sheet giới hạn ba) |
| 12 | Gắn tên pháp lý cho một mã hàng đang trống | Tab Pháp lý của mã hiện giấy tờ; nhãn pháp lý tự tính |

## 4. Điều phối và Kinh doanh

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 13 | Mở thẻ cho đơn của một mã ngưng kinh doanh | Kết quả kiểm *kinh doanh* báo lỗi |
| 14 | Mở thẻ của mã có nơi gia công mặc định ngoài danh sách được phép | Có cảnh báo, không chặn |
| 15 | Mở hai mã chung ruột | Mỗi mã thấy mã kia ở khối *chung ruột* |

## 5. Thuộc tính, đơn vị, mã nhà cung cấp

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 18 | Mở một mã chai, xem tab Thuộc tính | Có đủ ô của bộ Chai; giá trị máy tách có dấu *chờ soát* |
| 19 | Sửa dung tích: gõ 1, chọn đơn vị l | Lưu được; lọc *dung tích 1000 ml* vẫn ra mã này |
| 20 | Ở danh sách, chọn phân loại Chai, lọc cổ 45, dung tích 1 l | Ra đúng các mã chai cổ 45 dung tích 1 lít |
| 21 | Từ một mã thùng, bấm *Tìm vật tư thay thế* | Ra các thùng cùng dung tích chai và số chai một thùng |
| 22 | Ở định mức, đổi nắp sang mã khác cổ | Dòng kiểm ghép báo lệch cổ; vẫn lưu được |
| 23 | Thêm dòng quy đổi *thùng = 24* cho một mã hàng | Thẻ cho đơn đổi số thùng ra chai theo 24; quy cách thùng của định mức đổi theo |
| 24 | Đổi đơn vị tồn của mã đã có tồn | Bị chặn |
| 25 | Thêm một cặp mã với nơi gia công, tra ngược từ mã bên họ | Ra đúng mã của mình |
| 26 | Vào cấu hình, thêm thuộc tính *số lớp carton* vào bộ Thùng | Mã thùng hiện thêm ô đó, không cần cập nhật phần mềm |

## 6. Không làm hỏng phần đang chạy

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 16 | Lập yêu cầu mua hàng, chọn mã vật tư | Như trước; ô chọn không hiện mã thành phẩm |
| 17 | Mở màn Giá nguyên vật liệu, xem định mức một mã | Số như trước khi thêm cột |
