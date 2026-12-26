# Hướng dẫn bấm thử trên dev: Yêu cầu và Đơn hàng sản xuất

Viết cho chủ dự án tự bấm. Số ở cột *Phải thấy* lấy từ dữ liệu thật trên dev ngày 26/12/2026 (bản dev 72cd2fa4b). Tra mọi ca khác ở [bang-tra-du-lieu-thu-dev.md](bang-tra-du-lieu-thu-dev.md).

## Mục lục

1. [Trước khi bấm](#1-trước-khi-bấm)
2. [Phần A: chỉ xem](#2-phần-a-chỉ-xem)
3. [Phần B: đi trọn một luồng](#3-phần-b-đi-trọn-một-luồng)
4. [Phần C: thử quyền](#4-phần-c-thử-quyền)
5. [Chưa thử được, đừng tính là lỗi](#5-chưa-thử-được-đừng-tính-là-lỗi)
6. [Báo lỗi thế nào](#6-báo-lỗi-thế-nào)

## 1. Trước khi bấm

- Đổi tài khoản bằng menu đổi tài khoản nhanh, nhóm Sản xuất. Mật khẩu bằng chính mã.
- Ba màn nằm trong phân hệ Sản xuất, nhóm Đơn hàng: *Yêu cầu sản xuất*, *Đơn hàng sản xuất*, *Tiến độ sản xuất*.
- Làm Phần A trước Phần B. Bấm duyệt, sửa, đóng một chứng từ mẫu thì ca đó đổi trạng thái, và nạp lại dữ liệu thử **không** đưa nó về như cũ.
- Cảnh báo trễ tính theo ngày thật: từ 28/12, đơn DHSX00012 tự chuyển từ *Lưu ý* sang *Trễ đơn*.

## 2. Phần A: chỉ xem

| Bài | Tài khoản | Mở | Phải thấy | Đạt |
|---|---|---|---|---|
| A1 | SX_KD | YCSX00008 | *Bị trả lại*, có lý do trả lại | |
| A2 | SX_KD | YCSX00015 | Dòng SXDEMO01 cần 6.000, đã lên đơn 5.000 ở hai đơn: DHSX00004 (3.000) và DHSX00010 (2.000) | |
| A3 | SX_KD | YCSX00018 | *Hoàn thành*; cần 240, đã nhận 240 | |
| A4 | SX_CV | YCSX00011 | Dòng SXDEMO04 ghi *đã bỏ 384* dưới cột Đã lên đơn, lý do xem ở thẻ *Lịch sử thao tác*; dòng SXDEMO03 còn chờ 500 | |
| A5 | SX_CV | DHSX00003 | Lưới bảy bộ phận: *Đang duyệt 4/7*; còn chờ Sự cố, QLDL, Quản lý sản xuất | |
| A6 | SX_CV | DHSX00004 | *Đủ duyệt 7/7*. Bấm *In*: xem trước hai dòng, SXDEMO01 **3.020** kể cả 20 mẫu (30 thùng 20 chai) và SXDEMO02 960 (40 thùng), tổng 70 thùng, 3.980 thành phẩm; tải được tệp Excel | |
| A7 | SX_CV | DHSX00007 | Pháp lý, Nguyên liệu, Vật tư bao bì ghi *Giữ kết quả* | |
| A8 | SX_CV | DHSX00012, DHSX00013 | *Lưu ý* và *Trễ đơn* | |
| A9 | SX_CV | DHSX00014 | Bảng Sản phẩm đặt 6.000; bấm số yêu cầu ở ô *Từ yêu cầu* thì dòng SXDEMO01 chỉ cần 5.000; ô Kiểm tra NCC ghi *Sai NCC* | |
| A10 | SX_CV | DHSX00028, bấm cây viết ở dòng 1 | Sáu lần nhập. Đặt 5.000, mẫu 20, đã sản xuất 4.574, có hóa đơn 3.000, đã nhận về 1.900 (nhận 2.000, trả lại 100). Lần 1 Lab đạt, lần 4 Lab không đạt | |
| A11 | SX_CV | DHSX00028, thẻ Nhập kho, nút *Danh sách nhận hàng* | Dòng 1 cần nhận **2.654**, không tính 20 gói mẫu; dòng 2 cần nhận 450 | |
| A12 | SX_QL | DHSX00027 | *Tạm ngưng*, dải ghi ai đặt tay và lý do, có nút *Trả về tự động* | |
| A13 | SX_CV2 | DHSX00033, thẻ Công nợ | Ba khoản: 600, 10, 30 gói nhân 1.000 đ. Trước thuế 640.000, thuế 8% là 51.200, phải trả **691.200 đ** | |
| A14 | SX_CV2 | DHSX00034, thẻ Công nợ | 500 gói nhân 2.500 đ, cộng thuế 8%, phải trả **1.350.000 đ**; có yêu cầu thanh toán YCTT00199 còn nháp | |
| A15 | SX_CV | Màn Tiến độ sản xuất, lọc đơn DHSX00028 | Mỗi lần nhập một dòng; số khớp bài A10; xuất được Excel | |

## 3. Phần B: đi trọn một luồng

Tạo chứng từ mới, không đụng dữ liệu mẫu. Công ty chọn DEGO Holding.

| Bước | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| B1 | SX_KD | Tạo yêu cầu: mã SXDEMO01, quy cách 100, 10 thùng; để trống thương hiệu rồi *Gửi duyệt* | Báo đỏ ngay ô thương hiệu, chưa gửi | |
| B2 | SX_KD | Điền đủ, *Gửi duyệt* | Chờ duyệt; số cần là 1.000 | |
| B3 | SX_TPKD | Trang cá nhân, *Việc cần làm*, mở yêu cầu, duyệt | Link mở đúng yêu cầu; duyệt xong thành *Đã duyệt, chờ lên đơn* | |
| B4 | SX_CV | Đơn hàng sản xuất, thẻ *Chờ lên đơn*, tick dòng, *Lên đơn*, chọn nơi gia công, lưu | Số đặt điền sẵn 1.000; yêu cầu chuyển *Đang thực hiện* | |
| B5 | SX_CV | *Gửi duyệt* | Chỉ Pháp lý có việc | |
| B6 | SX_PL | Thẻ Lịch sử phê duyệt, ô Pháp lý, *Duyệt*: mở hộp thông tin Pháp lý, bấm *Lưu và duyệt*; còn ô trống thì bấm *Vẫn duyệt* | *Đang duyệt 1/7*; sáu bộ phận có việc cùng lúc | |
| B7 | SX_NL, SX_VT, SX_GV, SX_SC, SX_DL, SX_QL | Ghi vài ô rồi *Lưu và duyệt* | Còn ô trống thì hỏi *Vẫn duyệt?*; người cuối duyệt xong thành *Đủ duyệt 7/7* | |
| B8 | SX_CV | Ghi *Ngày gửi đơn NCC*, rồi *Ngày dự kiến NCC có hàng* | Trạng thái tự chuyển *Chưa có lịch SX*, rồi *Đã có lịch SX* | |
| B9 | SX_CV | Popup dòng: thêm *Nhập thành phẩm* 600, đóng popup, xác nhận | Hỏi một lần trước khi tạo phiếu kho; đơn *Đang nhận hàng*; đã sản xuất 600 | |
| B10 | SX_CV | Thêm *Nhận về kho* 400 | Đã nhận về 400; tồn kho công ty tăng 400 ngay | |
| B11 | SX_CV | Sửa lần nhập 600 thành 700 | Đã sản xuất 700; vẫn chỉ một lần nhập thành phẩm | |
| B12 | SX_CV | *Đóng đơn*, ghi lý do nhận thiếu | Đơn *Hoàn thành*; **600** (1.000 trừ 400 đã nhận) quay lại *Chờ lên đơn* | |
| B13 | SX_CV | Thẻ *Chờ lên đơn*, *Bỏ phần còn lại*, ghi lý do | Yêu cầu thành *Hoàn thành* | |

## 4. Phần C: thử quyền

| Bài | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| C1 | SX_KD2 (phòng B) | Mở danh sách yêu cầu | Không có yêu cầu nào của phòng A, ví dụ YCSX00008 | |
| C2 | SX_KD | Nhìn menu Sản xuất | Không có mục *Đơn hàng sản xuất* | |
| C3 | SX_NONE | Nhìn menu | Không có ba màn này | |
| C4 | SX_CV | Mở DHSX00033 | Không thấy đơn giá và thẻ Công nợ | |
| C5 | SX_CV | Mở *Đổi trạng thái* của một đơn | Không chọn được *Hủy đơn*; SX_QL thì chọn được | |

## 5. Chưa thử được, đừng tính là lỗi

- **Bên Sản xuất lập yêu cầu thanh toán** từ thẻ Công nợ: quyền đang làm.
- **Lưu nhiều lần nhập một lượt** phải chờ vài giây, chưa hiện tiến độ ghi sổ.
- **Hai người cùng sửa một đơn:** bản sửa đã có, chưa lên dev.
- **YCSX00014** kẹt ở chờ duyệt: trưởng phòng B chưa có trên dev.
- **DHSX00030** (đóng đơn nhận thiếu) đúng về trạng thái, nhưng không thấy phần thiếu quay lại *Chờ lên đơn*, vì dòng yêu cầu của nó đã bị các đơn mẫu khác đặt vượt. Thử ca này bằng bước B12.
- **Lần nhập ghi sổ lỗi:** dev chưa có ca này.

## 6. Báo lỗi thế nào

Gửi A1 ba thứ: mã bài (ví dụ A10), số chứng từ, và màn đang ra gì. Kèm ảnh chụp thì càng nhanh.
