# Phase 03: kịch bản dùng thử phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 09/12/2026 | NSU209 (A1 Điều phối) | Tạm gác | — |

> **Tạm gác từ 09/12/2026.** Viết lại cùng màn hình, sau khi cơ sở dữ liệu ([`phase-01-du-lieu.md`](phase-01-du-lieu.md)
> bản 0.5) được duyệt.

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
| 14 | Mở thẻ của mã có nhà máy đóng hàng (ở định mức) ngoài danh sách nơi được phép | Có cảnh báo, không chặn |
| 15 | Mở định mức của hai mã chung ruột | Dòng đầu là ruột (lượng cho một thành phẩm, ghi chú dòng công thức); mỗi mã thấy mã kia ở danh sách cùng ruột |

## 5. Quy cách, quy cách thùng, mã nhà cung cấp

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 18 | Mở một mã chai, xem khối Quy cách | Có cổ chai, dung tích, màu, chất liệu như các ô bình thường; không thấy chữ *thuộc tính* |
| 19 | Sửa dung tích thành 500 (ml) | Lưu được; lọc *dung tích 500* ra mã này; nhật ký có dòng mới |
| 20 | Ở danh sách, chọn phân loại Chai, lọc cổ 45, dung tích 1000 | Ra đúng các mã chai cổ 45 dung tích 1000 ml |
| 21 | Từ một mã thùng, bấm *Tìm vật tư thay thế* | Ra các thùng cùng dung tích chai và số chai một thùng |
| 22 | Ở định mức, đổi nắp sang mã khác cổ | Dòng kiểm ghép báo lệch cổ; vẫn lưu được |
| 23 | Trên thẻ cho đơn, sửa *quy cách lần này* từ 20 thành 24, gõ thêm số lẻ | Tổng tính lại theo 24 cộng số lẻ; quy cách mặc định của mã không đổi |
| 24 | Sửa quy cách thùng mặc định của một mã từ 20 thành 24 | Lần lập sau điền sẵn 24; chứng từ đã lập giữ số cũ |
| 25 | Thêm một cặp mã với nơi gia công, tra ngược từ mã bên họ | Ra đúng mã của mình |
| 26 | Ở một mã thùng, bấm *Thêm thông tin*, chọn *Số lớp carton* (người quản trị đã khai trước) | Mã thùng có thêm ô đó, không cần cập nhật phần mềm |

## 6. Không làm hỏng phần đang chạy

| # | Việc | Kết quả mong đợi |
|---|---|---|
| 16 | Lập yêu cầu mua hàng, chọn mã vật tư | Như trước; ô chọn không hiện mã thành phẩm |
| 17 | Mở màn Giá nguyên vật liệu, xem định mức một mã | Số như trước khi thêm cột |
