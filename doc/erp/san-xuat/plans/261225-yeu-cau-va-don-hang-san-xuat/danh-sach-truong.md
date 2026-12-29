# Danh sách trường: Yêu cầu sản xuất và Đơn hàng sản xuất

| Phiên bản | Ngày | Người sửa | Nội dung | CR |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | NSU209 (A1 Điều phối) | Bản đầu: mọi trường của hai chứng từ, khung duyệt, công nợ, danh sách, bản in; đi kèm bản mẫu 2.7 | bao-CR-810 |
| 0.2 | 29/12/2026 | NSU209 (A1 Điều phối) | Ghi rõ bảng Vật tư đã xuất thuộc đợt 2 | bao-CR-810 |

Có 201 dòng trường. Tài liệu này là nguồn để thiết kế giao diện: đổi bố cục thì thoải mái, đổi hay bỏ trường thì phải sửa ở đây trước. Đối chiếu từ mục 18 của [plan.md](plan.md), bảng [ra-soat-kieu-o-va-quyen.md](ra-soat-kieu-o-va-quyen.md) và cột dữ liệu trên máy chủ. Bản mẫu bấm thử: [ban-mau-man-hinh.html](ban-mau-man-hinh.html).

## Nguyên tắc

| Mục | Nội dung |
|---|---|
| Được đổi | Bố cục, thứ tự, cách nhóm, màu, cỡ chữ, khoảng cách, biểu tượng, cách hiện (thẻ, bảng, thanh, dòng thời gian) |
| Không đổi | Tên trường, kiểu ô, ai được sửa, lúc nào sửa được. Muốn bỏ hay đổi tên trường nào thì ghi lại để hỏi trước |
| Đủ trường | Trường chưa có số liệu vẫn hiện nhãn và ghi rõ chưa có gì. Không ẩn trường vì đang trống, kể cả phiếu nháp |
| Một thông tin một chỗ | Mã phiếu và trạng thái chỉ nằm ở đầu trang, không lặp trong Thông tin chung |
| Ô nhập và số máy tính | Ô nhập có khung. Số máy tính và số đồng bộ là chữ thường có nhãn, không có khung |
| Sửa tại chỗ | Mở phiếu là sửa được ngay, không có nút Sửa. Đang khóa thì có một câu nói vì sao và nhờ ai mở |
| Ngày | Bấm vào bất kỳ chỗ nào của ô ngày là mở lịch |
| Số lượng | Gõ thùng thì ra chai, gõ chai thì ra thùng, theo quy cách |
| Bảng sản phẩm | Đã lên đơn, đã làm, đã nhận là cột số riêng. Dòng thời gian và thanh tiến độ nằm trong chi tiết dòng |
| Khung màn hình | Giữ thanh bên, đầu trang, thẻ xếp dọc như màn Đơn mua hàng của Thu mua. Không dùng tab, không dùng màu tím làm màu chính |
| Màn hình cần vẽ | Máy tính rộng 1440 và 1280; điện thoại 375 cho trang xem và trang duyệt |
| Trạng thái cần vẽ | Yêu cầu: tạo mới, nháp, chờ duyệt, bị trả lại, đang thực hiện. Đơn hàng: tạo mới, nháp, đang duyệt, đủ duyệt chưa gửi, đang làm có nhập kho, hoàn thành. Khung duyệt: đang tới lượt và chỉ xem |
| Số liệu trong bản mẫu | Là số liệu giả. Đổi vai người dùng ở dải vàng trên cùng |

## Cột trên sheet cố ý không đưa lên màn

- *Tháng, Năm, Quí*: lọc theo ngày thay cho ba cột này.
- *Số đơn cũ*: chỉ dùng khi chuyển số liệu từ sheet, chưa làm.
- *Duyệt* trong Thông tin chung: tình trạng duyệt đã nằm ở đầu trang và ở phần Lịch sử phê duyệt.

## 1. Yêu cầu sản xuất

### Đầu trang

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Số yêu cầu | Chỉ xem | Chữ | Máy cấp |  |  |  |
| Trạng thái | Chỉ xem | Nhãn, 7 trạng thái | Máy đặt |  |  | Nháp, Chờ duyệt, Bị trả lại, Đã duyệt chờ lên đơn, Đang thực hiện, Hoàn thành, Đã hủy |
| Lý do trả lại, lý do hủy | Chỉ xem | Chữ |  | Khi bị trả lại, đã hủy |  |  |
| Lý do đang khóa | Chỉ xem | Chữ |  | Khi không sửa được |  |  |

### Thông tin chung

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Công ty | Người nhập | Chọn danh mục | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Có |  |
| Thương hiệu | Người nhập | Chọn danh mục | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Khi gửi duyệt |  |
| Ghi chú | Người nhập | Chữ 500 | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  |  |
| Người lập | Chỉ xem | Chữ | Máy lấy |  |  |  |
| Phòng ban | Chỉ xem | Chữ | Máy lấy |  |  |  |
| Ngày giờ lập | Chỉ xem | Ngày giờ tới giây | Máy đặt |  |  |  |
| Yêu cầu sẵn kho sớm nhất | Chỉ xem | Ngày | Máy tính |  |  | Sớm nhất trong các dòng |
| Dự kiến có hàng muộn nhất | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  | Kèm sớm hay muộn mấy ngày |
| Số đơn hàng đã lên | Đồng bộ, chỉ xem | Số | Từ đơn hàng |  |  |  |
| Còn chờ lên đơn | Chỉ xem | Số dòng | Máy tính |  |  |  |

### Bảng sản phẩm

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Mã hàng | Người nhập | Chọn danh mục, có gõ tìm | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Có |  |
| Tên hàng | Chỉ xem | Chữ | Danh mục |  |  |  |
| Đơn vị tính | Chỉ xem | Chữ | Danh mục |  |  |  |
| Thùng | Người nhập | Số | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Khi gửi duyệt | Gõ thùng thì ra chai |
| Quy cách thùng | Người nhập | Số nguyên | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Khi gửi duyệt | Điền sẵn nếu mã đã có |
| Chai, gói | Người nhập | Số | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Khi gửi duyệt | Số gốc; gõ chai thì ra thùng |
| Ngày yêu cầu sẵn kho | Người nhập | Ngày | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Khi gửi duyệt |  |
| NCC đề xuất | Người nhập | Chọn danh mục nơi gia công | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  |  |
| Dự kiến có hàng | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  | Nhiều đơn thì lấy ngày muộn nhất |
| Đã lên đơn | Chỉ xem | Số | Máy cộng |  |  |  |
| NCC đã làm | Chỉ xem | Số | Máy cộng |  |  |  |
| Đã nhận về | Chỉ xem | Số trên số, thanh | Máy cộng |  |  |  |

### Chi tiết dòng: Kinh doanh ghi

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Loại yêu cầu | Người nhập | Chọn: Mới, Xử lý | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại | Có | Mặc định Mới |
| Mã BDM BTP | Người nhập | Chọn định mức, vẫn gõ được | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  |  |
| Giá bán thấp nhất theo CSBH | Người nhập | Số | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  | Chỉ ghi nhận, máy không kiểm |
| Vật tư khác | Người nhập | Chữ 500 | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  | Ngoài chai, túi, nhãn, thùng |
| NVL khách mang qua | Người nhập | Chữ 500 | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  |  |
| Yêu cầu khác | Người nhập | Chữ 500 | Người lập, Trưởng phòng Kinh doanh | Nháp, Bị trả lại |  |  |

### Chi tiết dòng: thời gian

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Gửi NCC | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  |  |
| NCC đủ NVL | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  |  |
| Dự kiến có hàng | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  |  |
| Nhận gần nhất | Đồng bộ, chỉ xem | Ngày | Từ đơn hàng |  |  |  |
| Yêu cầu sẵn kho | Chỉ xem | Ngày | Từ dòng yêu cầu |  |  |  |
| Số ngày sản xuất | Chỉ xem | Số ngày | Máy tính |  |  | Ngày sẵn kho trừ ngày lập |

### Chi tiết dòng: đồng bộ từ đơn hàng

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| NCC duyệt nhãn | Đồng bộ, chỉ xem | Chữ | Từ đơn hàng |  |  | Ví dụ Đã duyệt 1/2 đơn |
| Khảo sát VTBB | Đồng bộ, chỉ xem | Chữ | Từ đơn hàng |  |  |  |
| Đã dự trù nhãn | Đồng bộ, chỉ xem | Mã yêu cầu | Từ đơn hàng |  |  |  |
| Đã dự trù BTP | Đồng bộ, chỉ xem | Mã yêu cầu | Từ đơn hàng |  |  |  |
| Còn chờ lên đơn | Chỉ xem | Số | Máy tính |  |  |  |
| Đã bỏ, không lên đơn | Chỉ xem | Số | Máy tính |  |  | Không có thì ghi 0 |
| Theo từng đơn | Đồng bộ, chỉ xem | Bảng | Từ đơn hàng |  |  | Số đơn, nơi gia công, số đặt, dự kiến có hàng, đã làm, đã nhận |

### Chi tiết dòng: danh mục sản phẩm

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Tên pháp lý | Chỉ xem | Chữ | Danh mục |  |  |  |
| Phân loại | Chỉ xem | Chữ | Danh mục |  |  |  |

### Các phần khác của trang

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Đơn hàng sản xuất liên kết | Đồng bộ, chỉ xem | Bảng | Từ đơn hàng |  |  | Đơn, nơi gia công, mã hàng, trạng thái, cảnh báo, ngày gửi, dự kiến có hàng, số đặt, đã làm, đã nhận. Không có đơn giá |
| Nhập kho | Đồng bộ, chỉ xem | Bảng | Từ đơn hàng |  |  | Ngày, số phiếu, loại, mã hàng, số lượng, số lô, kho, đơn hàng |
| Lịch sử phê duyệt | Chỉ xem | Dòng thời gian | Máy ghi |  |  |  |
| Trao đổi | Người nhập | Chữ | Ai xem được đều viết được | Mọi lúc |  |  |
| Lịch sử thao tác | Chỉ xem | Bảng | Máy ghi |  |  |  |

## 2. Đơn hàng sản xuất

### Đầu trang

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Mã đơn hàng sản xuất | Chỉ xem | Chữ | Máy cấp |  |  |  |
| Trạng thái đơn | Người nhập | Nhãn, 18 trạng thái | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Máy tự đặt hoặc đổi tay; Hủy đơn chỉ Quản lý |
| Tình trạng duyệt | Chỉ xem | Chữ | Máy tính |  |  | Nháp, Đang duyệt 3/7, Đủ duyệt, Bị trả lại, Bị từ chối |
| Cần chú ý | Chỉ xem | Câu nhắc | Máy tính |  |  | Chỉ hiện khi có việc |

### Thông tin chung: nhập

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Công ty | Người nhập | Chọn danh mục | Chuyên viên, Quản lý sản xuất | Nháp, Bị trả lại, Bị từ chối | Có |  |
| Nơi gia công | Người nhập | Chọn danh mục | Chuyên viên, Quản lý sản xuất | Nháp, Bị trả lại, Bị từ chối | Có | Cả đơn một nơi |
| Người phụ trách | Người nhập | Chọn nhân sự | Quản lý sản xuất | Tới khi đơn đóng hoặc hủy | Có |  |
| Ngày gửi NCC | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Đơn đủ duyệt, chưa đóng |  |  |
| Ngày NCC đủ NVL | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Đơn chưa đóng |  |  |
| Ngày dự kiến có hàng | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Đơn chưa đóng |  | Kèm sớm hay muộn; chung cả đơn |
| Ghi chú đơn | Người nhập | Chữ 500 | Chuyên viên, Quản lý sản xuất | Mọi lúc |  |  |
| Ghi chú NCC | Người nhập | Chữ 500 | Chuyên viên, Quản lý sản xuất | Mọi lúc |  |  |
| Biến động kế hoạch | Người nhập | Chữ 1000 | Chuyên viên, Quản lý sản xuất | Mọi lúc |  | Diễn giải biến động kế hoạch sản xuất |

### Thông tin chung: chỉ xem

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Từ yêu cầu | Chỉ xem | Link | Máy lấy |  |  | Không có thì ghi Lập trực tiếp |
| Thương hiệu | Chỉ xem | Chữ | Từ yêu cầu |  |  |  |
| Người lập yêu cầu | Chỉ xem | Chữ | Từ yêu cầu |  |  |  |
| Tách từ đơn | Chỉ xem | Link | Máy lấy |  |  | Không có thì ghi Không |
| Ngày giờ lập đơn | Chỉ xem | Ngày giờ tới giây | Máy đặt |  |  |  |
| Yêu cầu sẵn kho | Chỉ xem | Ngày | Từ yêu cầu |  |  | Sớm nhất trong các dòng |
| Ngày đủ duyệt 7 bộ phận | Chỉ xem | Ngày | Máy lấy |  |  |  |
| Ngày đủ NVL theo bộ phận | Chỉ xem | Ngày | Máy lấy |  |  | Muộn nhất trong ngày đủ của Nguyên liệu và Vật tư bao bì |
| NCC nhập kho gần nhất | Chỉ xem | Ngày | Máy lấy |  |  | Ngày NCC sản xuất, nhập kho ngày cuối |
| Nhận hàng về gần nhất | Chỉ xem | Ngày, số trên số | Máy lấy |  |  |  |
| Số ngày gửi đơn NCC | Chỉ xem | Số ngày, nhãn Lưu ý hoặc Trễ đơn | Máy tính |  |  | Trên 3 ngày Lưu ý, trên 5 ngày Trễ đơn |
| Kiểm tra NCC | Chỉ xem | Đúng, Khác nơi đề xuất | Máy so |  |  | So với NCC Kinh doanh đề xuất |
| Có hóa đơn chưa nhận về | Chỉ xem | Số | Máy tính |  |  |  |
| Thuế suất nơi gia công | Chỉ xem | Phần trăm | Hồ sơ nơi gia công |  |  | Chỉ người xem được đơn giá |

### Bảng sản phẩm

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Mã hàng | Người nhập | Chọn danh mục | Chuyên viên, Quản lý sản xuất | Nháp, Bị trả lại, Bị từ chối | Có | Dòng từ yêu cầu thì khóa mã |
| Tên hàng | Chỉ xem | Chữ | Danh mục |  |  |  |
| Thùng | Người nhập | Số | Chuyên viên, Quản lý sản xuất | Nháp, Bị trả lại, Bị từ chối | Có |  |
| Quy cách thùng | Người nhập | Số nguyên | Chuyên viên, Quản lý sản xuất | Nháp, Bị trả lại, Bị từ chối | Có |  |
| Số đặt (chai, gói) | Người nhập | Số | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy | Có | Sửa được cả sau khi gửi NCC |
| Mẫu Lab | Người nhập | Số | Chuyên viên, Quản lý, Sự cố | Tới khi đơn đóng hoặc hủy |  |  |
| Yêu cầu sẵn kho | Chỉ xem | Ngày | Từ yêu cầu |  |  | Kèm còn mấy ngày |
| Đơn giá gia công | Người nhập | Số | Người có quyền đơn giá | Tới khi đơn đóng hoặc hủy |  | Ẩn với người không có quyền |
| Tạm tính | Chỉ xem | Tiền | Máy tính |  |  | Trước thuế |
| Đã sản xuất | Chỉ xem | Số | Máy cộng |  |  |  |
| Có hóa đơn | Chỉ xem | Số | Máy cộng |  |  |  |
| Đã nhận về | Chỉ xem | Số trên số, thanh | Máy cộng |  |  |  |
| Còn lại chưa SX | Chỉ xem | Số, nhãn | Máy tính |  |  | Chưa SX hết, SX đủ, SX vượt |
| Kinh doanh ghi (dưới dòng) | Chỉ xem | Chữ | Từ yêu cầu |  |  | Khi nháp: còn chờ, NCC đề xuất, loại, mã BDM, vật tư khác, NVL khách, yêu cầu khác |

### Chi tiết dòng: số lượng

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Gửi NCC | Chỉ xem | Số | Máy tính |  |  | Đặt cộng mẫu |
| Đã trả hàng | Chỉ xem | Số | Máy cộng |  |  |  |
| Hóa đơn chưa nhận về | Chỉ xem | Số | Máy tính |  |  |  |
| Ghi chú của Sản xuất | Người nhập | Chữ 500 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |

### Chi tiết dòng: nhãn và vật tư bao bì

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| NCC duyệt nhãn | Người nhập | Chọn: Chưa duyệt, Đã duyệt | Vật tư bao bì, Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Đồng bộ sang yêu cầu; đổi nơi gia công thì về Chưa duyệt |
| Khảo sát VTBB | Người nhập | Chọn: Chưa khảo sát, Đã khảo sát | Vật tư bao bì, Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Đồng bộ sang yêu cầu |
| Đã dự trù nhãn | Người nhập | Chữ 100, mã yêu cầu | Vật tư bao bì, Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Đồng bộ sang yêu cầu |
| Đã dự trù BTP | Người nhập | Chữ 100, mã yêu cầu | Nguyên liệu, Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Đồng bộ sang yêu cầu |

### Nhập kho nhiều lần (mỗi lần một dòng)

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Loại | Người nhập | Chọn 5 loại | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy | Có | Nhập thành phẩm, Nhập mẫu, Nhập dư, Nhận về kho, Trả hàng |
| Ngày | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy | Có |  |
| Số phiếu | Chỉ xem | Chữ | Máy cấp |  |  |  |
| Kho xuất | Chỉ xem | Chữ | Máy điền |  |  |  |
| Kho nhận | Chỉ xem | Chữ | Máy điền |  |  |  |
| SL (chai, gói) | Người nhập | Số | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy | Có |  |
| SL (thùng) | Chỉ xem | Số | Máy tính |  |  |  |
| Mã lô | Người nhập | Chữ 50 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Ngày sản xuất | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Hạn sử dụng | Chỉ xem | Ngày | Máy tính |  |  |  |
| HSD còn lại (ngày) | Chỉ xem | Số ngày | Máy tính |  |  |  |
| Số hóa đơn | Người nhập | Chữ | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Ngày hóa đơn | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Mã yêu cầu test Lab | Người nhập | Chữ 50 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Ngày gửi mẫu Lab | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Ngày Lab phản hồi | Người nhập | Ngày | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Kết quả Lab | Người nhập | Chọn: chưa có, Đạt, Không đạt | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Phương án khi không đạt | Người nhập | Chọn: Chưa có, Đã có phương án | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Biển số | Người nhập | Chữ 30 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Tài xế | Người nhập | Chữ 100 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Ghi chú | Người nhập | Chữ 500 | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  |  |
| Sổ kho | Chỉ xem | Nhãn | Máy đặt |  |  | Chưa tạo phiếu, Chờ cập nhật, Đã vào sổ |

### Các phần khác của đơn

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Vật tư đã xuất | Người nhập | Bảng | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | ĐỢT 2, chưa có trên màn thật; vẽ sẵn chỗ. Nhóm, mã, tên, số lượng, kho xuất, số phiếu |
| Chứng từ và tài liệu đính kèm | Người nhập | Tệp | Chuyên viên, Quản lý sản xuất | Tới khi đơn đóng hoặc hủy |  | Loại tệp, tên tệp, ngày, người đính |

## 3. Khung duyệt của bảy bộ phận

### Pháp lý

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Ngày sản xuất in trên bao bì | Người nhập | Ngày | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Đơn vị sản xuất trên nhãn | Người nhập | Chọn danh mục, vẫn gõ được | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Đơn vị NCC bán hàng | Người nhập | Chọn danh mục, vẫn gõ được | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Công ty nhận hóa đơn | Người nhập | Chọn danh mục, vẫn gõ được | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Công ty cấu thành | Người nhập | Chọn danh mục, vẫn gõ được | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Dòng hóa đơn | Người nhập | Chữ | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Rủi ro phải chấp nhận | Người nhập | Chữ | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Pháp lý | Tới lượt, trước khi duyệt |  |  |

### Nguyên liệu, BTP

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Tình trạng tồn | Người nhập | Chọn: Đủ tồn, Chuyển kho, Mua, Tồn NCC, Chờ phối BTP | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |
| Ngày đủ: nội bộ, thuế | Người nhập | Hai ô ngày | Chỉ Nguyên liệu, BTP | Cả sau khi đã duyệt |  |  |
| Mã định mức: nội bộ, thuế | Người nhập | Hai ô chọn, vẫn gõ được | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |
| Bán thành phẩm: ngày sản xuất, công thức, màu | Người nhập | Ngày và hai ô chữ | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |
| Cấu thành nội bộ: bên mình, khách hàng, NCC | Người nhập | Ba ô chữ | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |
| Cấu thành thuế: bên mình, NCC | Người nhập | Hai ô chữ | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Nguyên liệu, BTP | Tới lượt, trước khi duyệt |  |  |

### Vật tư bao bì

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  |  |
| Ngày đủ: nội bộ, thuế | Người nhập | Hai ô ngày | Chỉ Vật tư bao bì | Cả sau khi đã duyệt |  |  |
| Mã định mức: nội bộ, thuế | Người nhập | Hai ô chọn, vẫn gõ được | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  |  |
| Vật tư: Chai (xô, can), Nắp, Nhãn (túi), NDT, Thùng | Người nhập | Năm ô chữ | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  | Đổ vào mẫu in gửi NCC |
| Cấu thành nội bộ: bên mình, khách hàng, NCC | Người nhập | Ba ô chữ | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  |  |
| Cấu thành thuế: bên mình, NCC | Người nhập | Hai ô chữ | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Vật tư bao bì | Tới lượt, trước khi duyệt |  |  |

### Giá vốn

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ Giá vốn | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Giá vốn | Tới lượt, trước khi duyệt |  |  |

### Sự cố

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ Sự cố | Tới lượt, trước khi duyệt |  |  |
| Số mẫu Lab | Người nhập | Số | Chỉ Sự cố | Tới lượt, trước khi duyệt |  |  |
| Sự cố có liên quan | Người nhập | Chữ | Chỉ Sự cố | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Sự cố | Tới lượt, trước khi duyệt |  |  |

### QLDL

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ QLDL | Tới lượt, trước khi duyệt |  |  |
| Mã số chính sách giá | Người nhập | Chữ | Chỉ QLDL | Tới lượt, trước khi duyệt |  |  |
| Hóa đơn lấy từ NCC | Người nhập | Chữ | Chỉ QLDL | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ QLDL | Tới lượt, trước khi duyệt |  |  |

### Quản lý sản xuất

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Kết quả cho sản phẩm | Người nhập | Chọn: Duyệt, Chưa đủ TT duyệt, Hủy | Chỉ Quản lý sản xuất | Tới lượt, trước khi duyệt |  |  |
| Ghi chú | Người nhập | Chữ | Chỉ Quản lý sản xuất | Tới lượt, trước khi duyệt |  |  |

### Khi duyệt

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Ý kiến khi duyệt | Người nhập | Chữ | Bộ phận đang tới lượt | Lúc duyệt |  |  |
| Lý do trả lại, từ chối | Người nhập | Chữ | Bộ phận đang tới lượt | Lúc trả lại, từ chối | Có |  |
| Người duyệt, ngày giờ duyệt | Chỉ xem | Chữ | Máy ghi |  |  |  |

## 4. Công nợ nơi gia công

### Tổng

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Còn nợ | Chỉ xem | Tiền | Máy tính |  |  |  |
| Tổng phải trả | Chỉ xem | Tiền | Máy tính |  |  | Đã gồm thuế |
| Đã trả | Chỉ xem | Tiền | Máy tính |  |  |  |
| Đang đề nghị | Chỉ xem | Tiền | Máy tính |  |  |  |
| Chưa đề nghị | Chỉ xem | Tiền | Máy tính |  |  |  |
| Nhắc thiếu đơn giá | Chỉ xem | Câu nhắc | Máy tính |  |  | Đã nhập hàng mà chưa có đơn giá |

### Từng khoản phải trả

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Ngày nhập, phiếu nhập | Chỉ xem | Ngày, link | Máy lấy |  |  |  |
| Số hóa đơn | Chỉ xem | Chữ | Từ lần nhập |  |  |  |
| Sản phẩm | Chỉ xem | Chữ | Máy lấy |  |  |  |
| Số nhập, đơn giá | Chỉ xem | Số | Máy lấy |  |  |  |
| Trước thuế, thuế | Chỉ xem | Tiền | Máy tính |  |  |  |
| Thành tiền | Chỉ xem | Tiền | Máy tính |  |  |  |
| Thanh toán | Chỉ xem | Nhãn, link yêu cầu thanh toán | Từ Tài chính |  |  | Kèm người lập phiếu |

## 5. Danh sách và màn Tiến độ

### Danh sách yêu cầu

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Cột | Chỉ xem | Bảng |  |  |  | Số yêu cầu, Ngày lập, Công ty, Thương hiệu, Sản phẩm, Dự kiến có hàng, Đã nhận về (%), Trạng thái, Đang vướng, Người lập |
| Lọc | Người nhập | Ô lọc | Ai xem được | Mọi lúc |  | Tìm chữ, Đang vướng, Trạng thái, Công ty |

### Danh sách đơn hàng

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Cột | Chỉ xem | Bảng |  |  |  | Số đơn, Ngày đơn, Nơi gia công, Sản phẩm, Trạng thái, Cảnh báo, Gửi NCC, Dự kiến có hàng, Đặt, Đã SX, Đã nhận, Người phụ trách |
| Lọc | Người nhập | Ô lọc | Ai xem được | Mọi lúc |  | Tìm chữ, Đang duyệt, Đặt tay, Trạng thái, Nơi gia công, Cảnh báo |

### Chờ lên đơn

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Cột | Chỉ xem | Bảng |  |  |  | Yêu cầu, mã hàng, số cần, còn chờ, ngày sẵn kho, NCC đề xuất, thương hiệu |

### Tiến độ sản xuất

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Cột | Chỉ xem | Bảng |  |  |  | Mã ĐHSX, Mã YCSX, Công ty, Thương hiệu, Nơi gia công, Người phụ trách, Ngày đơn, Mã SP, Tên SP, ĐVT, SL đặt, Tiến độ, Ngày gửi NCC, Dự kiến có hàng, Loại phiếu, Số phiếu, Ngày phiếu, SL phiếu, Số lô, Kết quả Lab, Số HĐ, Ngày HĐ, Đã SX, Đã nhận về, Tình trạng nhận, Cảnh báo, Hồ sơ CT |

## 6. Bản in

### Đơn gửi nơi gia công (18 cột, bật tắt theo từng nơi)

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Mã sản phẩm | Chỉ xem | Chữ | Máy lấy từ đơn |  |  |  |
| Tên sản phẩm | Chỉ xem | Chữ | Máy lấy từ danh mục |  |  |  |
| Tên pháp lý | Chỉ xem | Chữ | Máy lấy từ danh mục |  |  |  |
| Công thức | Chỉ xem | Chữ | Máy lấy từ khung Nguyên liệu |  |  |  |
| Màu BTP | Chỉ xem | Chữ | Máy lấy từ khung Nguyên liệu |  |  |  |
| ĐVT | Chỉ xem | Chữ | Máy lấy từ danh mục |  |  |  |
| Quy cách thùng | Chỉ xem | Số | Máy lấy từ đơn |  |  |  |
| Số lượng (thùng) | Chỉ xem | Số | Máy lấy từ đơn |  |  |  |
| Số lượng thành phẩm, kể cả mẫu | Chỉ xem | Số | Máy lấy từ đơn |  |  |  |
| Ngày yêu cầu sẵn kho | Chỉ xem | Ngày | Máy lấy từ yêu cầu |  |  |  |
| Ghi chú | Chỉ xem | Chữ | Máy lấy từ yêu cầu |  |  |  |
| Cấu thành nội bộ | Chỉ xem | Chữ | Máy lấy từ khung Nguyên liệu và Vật tư bao bì |  |  |  |
| Cấu thành thuế | Chỉ xem | Chữ | Máy lấy từ khung Nguyên liệu và Vật tư bao bì |  |  |  |
| VTBB: Chai/Xô/Can | Chỉ xem | Chữ | Máy lấy từ khung Vật tư bao bì |  |  |  |
| VTBB: Nắp | Chỉ xem | Chữ | Máy lấy từ khung Vật tư bao bì |  |  |  |
| VTBB: Nhãn/Túi | Chỉ xem | Chữ | Máy lấy từ khung Vật tư bao bì |  |  |  |
| VTBB: NDT | Chỉ xem | Chữ | Máy lấy từ khung Vật tư bao bì |  |  |  |
| VTBB: Thùng | Chỉ xem | Chữ | Máy lấy từ khung Vật tư bao bì |  |  |  |

### Danh sách nhận hàng

| Tên trường | Ai điền | Kiểu ô | Người sửa hoặc nguồn | Lúc sửa được | Bắt buộc | Ghi chú |
|---|---|---|---|---|---|---|
| Cột | Chỉ xem | Bảng | Máy lấy từ đơn |  |  | Mã hàng, tên sản phẩm, tên pháp lý, ĐVT, số lượng thùng, số lượng lẻ, tổng thành phẩm, ngày sản xuất, ghi chú |
