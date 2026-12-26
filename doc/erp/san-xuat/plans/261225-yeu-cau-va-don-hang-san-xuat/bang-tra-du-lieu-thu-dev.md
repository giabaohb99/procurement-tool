# Bảng tra dữ liệu thử trên dev: Yêu cầu và Đơn hàng sản xuất

Bảng này để chủ dự án cầm mà kiểm trên dev. Số chứng từ là số thật trên dev sau lượt nạp ngày 26/12/2026 (bản dev 72cd2fa4b). Cách tạo bộ dữ liệu và danh sách ca gốc ở [du-lieu-mau-dev.md](du-lieu-mau-dev.md).

**Cách dùng.** Đăng nhập dev, mở menu đổi tài khoản nhanh, nhóm Sản xuất, chọn tài khoản ở cột thứ ba (mật khẩu bằng chính mã). Vào Sản xuất, mục Yêu cầu sản xuất hoặc Đơn hàng sản xuất, tìm theo số chứng từ. Mọi chứng từ thử có chữ DEMO trong ghi chú và thuộc công ty DEGO Holding.

**Chưa có trên dev:** ca lần nhập ghi sổ lỗi (để thấy nút làm lại), vì trên dev nơi gia công nào cũng đã có kho bật sổ.

**Ca đang kẹt có chủ ý:** yêu cầu của phòng Kinh doanh B đã gửi nhưng phòng B chưa có trưởng phòng trong bộ tài khoản thử; lượt dựng sau sẽ thêm tài khoản trưởng phòng B.

| Số chứng từ | Ca minh họa | Tài khoản nên mở |
|---|---|---|
| YCSX00006 | Yêu cầu nháp thiếu ô (chưa có thương hiệu, quy cách 0) | SX_KD |
| YCSX00007 | Yêu cầu chờ Trưởng phòng duyệt | SX_TPKD (hộp Chờ tôi duyệt) |
| YCSX00008 | Yêu cầu bị trả lại, có lý do | SX_KD |
| YCSX00009 | Yêu cầu bị từ chối (về trạng thái trả lại, nhật ký ghi từ chối) | SX_KD |
| YCSX00010 | Yêu cầu đã duyệt, chờ lên đơn (ba dòng) | SX_CV (thẻ Chờ lên đơn) |
| YCSX00011 | Yêu cầu đã duyệt, một dòng đã bỏ phần còn lại kèm lý do | SX_CV |
| YCSX00012 | Yêu cầu đã hủy | SX_KD |
| YCSX00013 | Yêu cầu của phòng Kinh doanh B (nháp) | SX_KD2 |
| YCSX00014 | Yêu cầu của phòng B đã gửi (phòng B chưa có trưởng phòng: phiên duyệt kẹt, xem màn quản trị duyệt) | SX_KD2 |
| YCSX00015 | Yêu cầu đã duyệt, nguồn nhiều đơn, một dòng lên hai đơn | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00016 | Yêu cầu đã duyệt, nguồn đơn duyệt nhiều nhánh | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00017 | Yêu cầu đã duyệt, nguồn đơn có hàng về | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00018 | Yêu cầu đã duyệt, nguồn đơn đã đóng, yêu cầu hoàn thành | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00019 | Yêu cầu đã duyệt, nguồn đơn có dòng vướng (Tạm ngưng, Bổ sung Pháp lý) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00020 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00021 | Yêu cầu đã duyệt, nguồn các đơn trạng thái tay (tiếp) | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| YCSX00022 | Yêu cầu đã duyệt, nguồn đơn cảnh báo, đổi nơi gia công | SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu) |
| DHSX00001 | Đơn nháp, chưa gửi duyệt | SX_CV |
| DHSX00002 | Đơn đang duyệt 1/7 (Pháp lý đã duyệt, sáu bộ phận đang chờ) | SX_NL / SX_VT ... (Chờ tôi duyệt) |
| DHSX00003 | Đơn đang duyệt 4/7 (Pháp lý, NVL, VTBB, Giá vốn đã duyệt; Sự cố, QLDL, QLSX chờ) | SX_SC |
| DHSX00004 | Đơn đủ duyệt 7/7, đủ bảy khối bộ phận đã ghi, chưa gửi nơi gia công (Chưa gửi đơn) | SX_CV (nút In) |
| DHSX00005 | Đơn bị trả lại (Giá vốn trả lại; Pháp lý, NVL đã duyệt giữ kết quả) | SX_CV |
| DHSX00006 | Đơn bị từ chối; đơn KHÔNG từ yêu cầu | SX_CV |
| DHSX00007 | Đơn gửi lại sau trả lại, giữ nhánh đã duyệt (Pháp lý, NVL, VTBB hiện Giữ kết quả lần trước) | SX_CV |
| DHSX00008 | Đơn đổi nơi gia công sau trả lại nên duyệt lại từ đầu cả bảy bộ phận | SX_PL |
| DHSX00009 | Đơn Bổ sung Pháp lý (Pháp lý ghi Chưa đủ TT duyệt); dòng yêu cầu YC14 vướng | SX_PL |
| DHSX00010 | Đơn Chưa có lịch SX (đã gửi nơi gia công, chưa có ngày dự kiến) | SX_CV |
| DHSX00011 | Đơn Đã có lịch SX (có ngày dự kiến có hàng) | SX_CV |
| DHSX00012 | Đơn cảnh báo Lưu ý: đủ duyệt, ngày đơn lùi 4 ngày, chưa gửi | SX_CV |
| DHSX00013 | Đơn cảnh báo Trễ đơn: đủ duyệt, ngày đơn lùi 6 ngày, chưa gửi | SX_CV |
| DHSX00014 | Đơn đặt vượt số yêu cầu (6.000 trên 5.000) và nơi gia công khác nơi Kinh doanh đề xuất | SX_CV |
| DHSX00015 | Đơn nhiều dòng đã tách một dòng sang đơn mới | SX_CV |
| DHSX00016 | Đơn tách ra từ đơn nhiều dòng (một dòng chuyển sang đơn mới) | SX_CV |
| DHSX00017 | Đơn đặt tay Chờ nhập kho NL/BTP: chờ nguyên liệu về kho nơi gia công | SX_QL |
| DHSX00018 | Đơn đặt tay Thành phẩm dở dang: đang sản xuất dở | SX_QL |
| DHSX00019 | Đơn đặt tay Hàng sẵn kho: hàng đã sẵn ở kho nơi gia công | SX_QL |
| DHSX00020 | Đơn đặt tay Đã lấy hàng, chờ kq test ngoại dạng: đã lấy hàng, chờ kết quả test | SX_QL |
| DHSX00021 | Đơn đặt tay Chờ phương án: chờ phương án xử lý lô | SX_QL |
| DHSX00022 | Đơn đặt tay Chờ lấy hoá đơn: chờ nơi gia công xuất hóa đơn | SX_QL |
| DHSX00023 | Đơn đặt tay Đủ điều kiện giao hàng: đủ điều kiện giao | SX_QL |
| DHSX00024 | Đơn đặt tay Kiểm tra nhãn: kiểm tra nhãn mới | SX_QL |
| DHSX00025 | Đơn đặt tay Chờ Ký BB nhãn: chờ ký biên bản nhãn | SX_QL |
| DHSX00026 | Đơn đặt tay TP lẻ tồn kho NCC: còn thành phẩm lẻ ở nơi gia công | SX_QL |
| DHSX00027 | Đơn đặt tay Tạm ngưng: tạm ngưng theo yêu cầu của Kinh doanh (dòng yêu cầu YC14 vướng) | SX_QL |
| DHSX00028 | Đơn Đang nhận hàng: đủ năm loại lần nhập, một dòng nhiều lần nhập, lần nhập đã sửa số, lần nhập đã bỏ, Lab đạt và không đạt, có và chưa có hóa đơn, ba số đã làm / có hóa đơn / đã nhận về lệch nhau | SX_CV (popup dòng) |
| DHSX00029 | Đơn đã đóng, nhận đủ (Hoàn thành); yêu cầu YC13 hoàn thành | SX_KD (yêu cầu YC13) |
| DHSX00030 | Đơn đã đóng, nhận thiếu (phần thiếu về lại Chờ lên đơn) | SX_CV |
| DHSX00031 | Đơn hủy khi đã có hàng về (số đã nhập vẫn tính vào tiến độ) | SX_QL |
| DHSX00032 | Đơn đã hủy rồi mở lại (trả về tự động) | SX_QL |
| DHSX00033 | Công nợ: đơn giá ghi trước, khoản phải trả cho nhập thành phẩm, nhập mẫu, nhập dư | SX_CV2 (thẻ Công nợ) |
| DHSX00034 | Công nợ: đơn giá ghi SAU khi đã có lần nhập (khoản tính lại); có yêu cầu thanh toán nguồn Gia công | SX_CV2 (thẻ Công nợ) |
| YCTT00199 | Yêu cầu thanh toán nguồn Gia công của đơn DH31 (nháp) | SX_CV2 / Tài chính |
