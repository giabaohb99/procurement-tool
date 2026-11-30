# BẢN MÔ TẢ SẢN PHẨM

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Team DX viết từ biểu mẫu; phòng Sản xuất chưa xác nhận |
| CR liên quan | — |

**Câu hỏi lớn:** phòng Sản xuất định nghĩa và quản lý sản phẩm như thế nào?

Đây là câu trả lời team DX đang có, viết lại từ các biểu mẫu đã nhận. Sau mỗi vòng trao đổi team DX cập nhật bản này; anh chị
đọc và ghi vào cột *Xác nhận*: **Đúng**, **Sai** (kèm sửa lại) hoặc **Thiếu** (kèm bổ sung). Sửa thẳng vào bảng cũng được. Khi
mọi dòng đều *Đúng* thì team DX dùng bản này để dựng phần mềm.

## Mục lục

1. [Định nghĩa](#1-định-nghĩa)
2. [Cấu trúc dữ liệu của từng loại](#2-cấu-trúc-dữ-liệu-của-từng-loại)
3. [Quan hệ giữa các loại](#3-quan-hệ-giữa-các-loại)
4. [Quy trình liên quan](#4-quy-trình-liên-quan)
5. [Báo cáo liên quan](#5-báo-cáo-liên-quan)
6. [Giá trị và giá](#6-giá-trị-và-giá)
7. [Nguyên tắc](#7-nguyên-tắc)
8. [Lịch sử xác nhận](#8-lịch-sử-xác-nhận)

## 1. Định nghĩa

| # | Khái niệm | Team DX đang hiểu | Xác nhận |
|---|---|---|---|
| 1.1 | Sản phẩm = mã hàng hóa (`HH`) | Một mã là một sản phẩm bán được: thương hiệu + khách hàng + tên nhãn hiệu + tên pháp lý + quy cách + quy cách thùng | |
| 1.2 | Tên pháp lý | Tên trên giấy đăng ký lưu hành, kèm thành phần đăng ký. Một tên pháp lý có nhiều tên nhãn hiệu, mỗi tên nhãn hiệu + quy cách là một mã hàng hóa | |
| 1.3 | Bán thành phẩm (ruột) | Phần thuốc hoặc phân đã phối xong, sẵn sàng sang chai. Một tên pháp lý có nhiều mã bán thành phẩm theo dòng V, màu, dạng | |
| 1.4 | Nguyên liệu | Đầu vào để phối bán thành phẩm, có hàm lượng hoạt chất | |
| 1.5 | Vật tư bao bì | Phần bao gói: chai, nắp, nhãn / túi, thùng, nhãn dán thùng, hộp, xô, can, lon, cốc đong, seal | |
| 1.6 | Định mức | Bảng ghi cần gì, bao nhiêu để ra một đơn vị. Có ba loại: bán thành phẩm, vật tư bao bì, thành phẩm | |
| 1.7 | Nơi gia công | Nhà cung cấp phối bán thành phẩm và đóng gói thành phẩm | |

## 2. Cấu trúc dữ liệu của từng loại

Cột *Ví dụ* nhờ anh chị điền một dòng mẫu (số liệu giả cũng được). Thông tin nào ghi ở sheet khác với nơi team DX thấy thì ghi
vào cột *Xác nhận*.

### 2.1 Mã hàng hóa

Team DX thấy ở: sổ *Quản lý nhãn mác* › *DANH SÁCH TỔNG*; tệp *DRIVE ĐẦU VÀO SX* › *Data HH*.

| # | Thông tin | Ví dụ | Xác nhận |
|---|---|---|---|
| a | Mã hàng hóa, tên hàng hóa | | |
| b | Thương hiệu, khách hàng | | |
| c | Tên pháp lý, tên nhãn hiệu | | |
| d | Mô tả ruột (màu, dạng) | | |
| đ | Quy cách sản phẩm (số + đơn vị g / ml), đơn vị tính (chai, gói, xô, can) | | |
| e | Quy cách thùng, quy cách hộp, quy cách bao | | |
| g | Nơi gia công mặc định | | |
| h | Công ty phân phối, công ty xuất hóa đơn, công ty nhận hóa đơn | | |
| i | Tình trạng in nhãn, trạng thái duyệt nhãn | | |
| k | Tình trạng (đang bán, tạm ngưng, ngưng) | | |

### 2.2 Vật tư bao bì

Team DX thấy ở: tệp *XUẤT NHẬP TỒN - VTBB* › *KHAI BÁO VTBB*, *DATA 2*; tệp *DRIVE ĐẦU VÀO SX* › *Data VTBB*.

| # | Áp dụng cho | Thông tin | Ví dụ | Xác nhận |
|---|---|---|---|---|
| a | Mọi vật tư | Mã, tên, tên trên hóa đơn, phân loại, đơn vị tính | | |
| b | Chai, nắp, xô, can, cốc đong | Chất liệu, hình dạng, kích thước (cao x đường kính), trọng lượng, cổ chai, màu | | |
| c | Chai, nắp, xô, can, cốc đong | Nhận diện riêng (logo, garanti), kích thước nhãn phù hợp, nhà cung cấp tham khảo | | |
| d | Nhãn, túi, bao, nhãn dán thùng | Chất liệu, thương hiệu / khách hàng, kích thước nhãn gồm mép dán | | |
| đ | Nhãn, túi, bao, nhãn dán thùng | Mã hàng hóa dùng nhãn này, tên pháp lý, thể tích / trọng lượng, nơi gia công nhận vật tư | | |
| e | Thùng, hộp | Quy cách sản phẩm, thương hiệu, kích thước phủ bì, kích thước lọt lòng, trọng lượng, số lớp, cán màng, màu | | |

### 2.3 Bán thành phẩm

Team DX thấy ở: tệp *XUẤT NHẬP TỒN NL, BTP* › *1.1 DS và dòng công thức BTP*; tệp *DRIVE ĐẦU VÀO SX* › *Data NLBTP*.

| # | Thông tin | Ví dụ | Xác nhận |
|---|---|---|---|
| a | Mã, tên, loại mã (`BTPR`, `BTPM`, `BTPNK`), đơn vị tính | | |
| b | Nhóm (thuốc bảo vệ thực vật / phân bón) | | |
| c | Tên pháp lý, thành phần đăng ký | | |
| d | Dòng V, màu, dạng ruột, dạng theo quy định (EC, SC, WP...), độ trong | | |
| đ | Tỷ trọng sau phối | | |
| e | Mã công thức Lab | | |

### 2.4 Nguyên liệu

Team DX thấy ở: tệp *DRIVE ĐẦU VÀO SX* › *Data NLBTP*.

| # | Thông tin | Ví dụ | Xác nhận |
|---|---|---|---|
| a | Mã, tên, loại mã (`NLT`, `NLNK`, `NA`), đơn vị tính | | |
| b | Hoạt chất, số CAS | | |
| c | Hàm lượng trên nhãn (số + đơn vị %, g/l, g/kg) | | |
| d | Dạng, màu, xuất xứ | | |
| đ | Hàm lượng thực tế theo từng lô nhập (ghi ở phiếu nhập, không ghi ở danh mục) | | |

### 2.5 Định mức

Team DX thấy ở: *3. BDM BTP*, *BDM VTBB*, *BDM TP*, *9. Phiếu BDM VTBB TP*; sổ *Quản lý nhãn mác* › *Bang chi tiet dinh muc*.

| # | Loại | Tính cho | Gồm | Xác nhận |
|---|---|---|---|---|
| a | Định mức bán thành phẩm | 1.000 kg hoặc 1.000 lít bán thành phẩm | Các nguyên liệu, hàm lượng, lượng cần dùng | |
| b | Định mức vật tư bao bì | 1 đơn vị thành phẩm | Các vật tư bao bì và số lượng mỗi loại | |
| c | Định mức thành phẩm | 1 đơn vị thành phẩm | Ruột + định mức vật tư bao bì + phí gia công, kèm bên nào chuẩn bị từng dòng | |

## 3. Quan hệ giữa các loại

| # | Team DX đang hiểu | Xác nhận |
|---|---|---|
| 3.1 | Một mã hàng hóa = một bán thành phẩm (ruột) + một bộ vật tư bao bì + phí gia công, nối với nhau qua định mức thành phẩm | |
| 3.2 | Một bán thành phẩm phối từ nhiều nguyên liệu, nối qua định mức bán thành phẩm | |
| 3.3 | Một tên pháp lý có nhiều mã bán thành phẩm và nhiều mã hàng hóa | |
| 3.4 | Một mã vật tư bao bì dùng được cho nhiều mã hàng hóa | |
| 3.5 | Một mã hàng hóa có thể có hai bộ định mức: bộ nội bộ và bộ thuế | |
| 3.6 | Mã của DEGO được đối chiếu với mã riêng của nơi gia công qua bảng đồng bộ mã | |

## 4. Quy trình liên quan

Team DX đang đếm được 9 quy trình.

| # | Quy trình | Team DX đang hiểu | Xác nhận |
|---|---|---|---|
| 4.1 | Khai báo mã mới | Kiểm trùng → lập mẫu khai báo → duyệt → Kế toán tạo mã trên Misa → đưa mã về danh mục | |
| 4.2 | Đưa công thức mới và test mẫu | Lab và nơi gia công thử công thức, test mẫu đạt thì chốt | |
| 4.3 | Lập định mức bán thành phẩm | Từ công thức đã chốt | |
| 4.4 | Lập định mức vật tư bao bì | Cho từng mã hàng hóa | |
| 4.5 | Lập định mức thành phẩm | Gộp ruột, bao bì, phí gia công | |
| 4.6 | Lập định mức thuế | Theo từng công ty nội bộ | |
| 4.7 | Khảo sát công nghệ | Gửi mẫu vật tư cho nơi gia công thử xem chạy được không | |
| 4.8 | Cọc nhãn | Theo dõi tiền cọc nhãn với nhà in | |
| 4.9 | Mẫu cho tặng | Theo dõi vật tư mẫu nhà cung cấp tặng | |

## 5. Báo cáo liên quan

Danh sách 8 báo cáo, bảng tra team DX thấy trong biểu mẫu nằm ở [câu hỏi mục 5](01-san-pham.md#5-báo-cáo-và-bảng-tra-đang-dùng).
Sau vòng 1 team DX chép bản đã sửa về đây, kèm báo cáo nào quan trọng và dùng để quyết việc gì.

## 6. Giá trị và giá

| # | Team DX đang hiểu | Xác nhận |
|---|---|---|
| 6.1 | Giá vốn thành phẩm = bán thành phẩm (hoặc nguyên liệu) + vật tư bao bì + phí phối trộn + phí sang chai đóng gói + phụ gia + chi phí khác, tính theo định mức | |
| 6.2 | Giá vốn bán thành phẩm = nguyên liệu cấu thành + phí phối + phụ gia + vận chuyển + chi phí khác | |
| 6.3 | Có hai lớp giá vốn: giá vốn sản xuất và giá vốn kinh doanh | |
| 6.4 | Giá nguyên liệu, bán thành phẩm, vật tư bao bì lấy từ giá nhập kho theo từng lần nhập | |
| 6.5 | Giá vốn phải được duyệt trước khi lập đơn gia công | |
| 6.6 | Chưa rõ: giá vốn đã chốt có được điều chỉnh không, ai điều chỉnh | |
| 6.7 | Chưa rõ: giá có phụ thuộc kho không; giá trị hàng tồn tính theo giá nào; có khi nào ghi giảm giá trị tồn | |

## 7. Nguyên tắc

| # | Team DX đang hiểu | Xác nhận |
|---|---|---|
| 7.1 | Mã không đổi và không dùng lại; đổi hàm lượng, chất liệu, kích thước hoặc màu là khai mã mới | |
| 7.2 | Mã phải được duyệt và có trên Misa rồi mới dùng trên đơn, phiếu kho, định mức | |
| 7.3 | Mã và tên đặt theo quy tắc đặt mã, không tự đặt | |
| 7.4 | Định mức có phiên bản; thay đổi thì lên phiên bản mới, có lý do và có duyệt | |
| 7.5 | Công thức và tên thật của phụ gia mã `NA` là bảo mật | |
| 7.6 | Thuốc bảo vệ thực vật tính theo hàm lượng; phân bón tính theo tỷ trọng | |
| 7.7 | Mỗi bộ phận tự cập nhật sheet mình quản và ghi lịch sử sửa đổi | |

## 8. Lịch sử xác nhận

| Lần | Ngày | Sau vòng | Nội dung | Người xác nhận |
|---|---|---|---|---|
| 0 | 30/11/2026 | — | Bản đầu, team DX viết từ biểu mẫu | chưa xác nhận |
