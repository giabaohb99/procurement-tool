# CÂU HỎI PHẦN SẢN PHẨM

| | |
|---|---|
| Bản | 0.3 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

## Mục lục

1. [Dữ liệu sản phẩm đang lưu ở đâu](#1-dữ-liệu-sản-phẩm-đang-lưu-ở-đâu)
2. [Quy trình thao tác](#2-quy-trình-thao-tác)
3. [Mã hàng và phiên bản](#3-mã-hàng-và-phiên-bản)
4. [Định mức](#4-định-mức)
5. [Mã của nhà cung cấp](#5-mã-của-nhà-cung-cấp)
6. [Thuộc tính sản phẩm](#6-thuộc-tính-sản-phẩm)
7. [Quyền hạn và bảo mật](#7-quyền-hạn-và-bảo-mật)
8. [Quy tắc đặt mã](#8-quy-tắc-đặt-mã)
9. [Công thức và cách tính](#9-công-thức-và-cách-tính)
10. [Khảo sát, cọc nhãn, mẫu tặng](#10-khảo-sát-cọc-nhãn-mẫu-tặng)
11. [Dữ liệu nạp ban đầu](#11-dữ-liệu-nạp-ban-đầu)

Mục 1 đến 7 cần trả lời trước khi thiết kế. Mục 8 đến 11 trả lời sau cũng được.

## 1. Dữ liệu sản phẩm đang lưu ở đâu

Căn cứ: tệp *DRIVE ĐẦU VÀO SX 11.09.2026 (chốt)*.

- **1.1** Một sản phẩm hiện gồm những nhóm dữ liệu nào? Danh sách đang hiểu: mã nguyên liệu / bán thành phẩm, mã vật tư bao bì, mã
  hàng hóa, pháp lý, nhà cung cấp gia công, định mức, giá. Còn thiếu nhóm nào?
- **1.2** Sheet *Data NLBTP* gần như trống. Danh mục nguyên liệu, bán thành phẩm bản gốc đang nằm ở đâu?
- **1.3** Sheet *Data HH* trống. Mã hàng hóa bản gốc là sổ *Quản lý nhãn mác IDA GROUP* (sheet *DANH SÁCH TỔNG*) hay nơi khác?
- **1.4** Sheet *Data VTBB* (khoảng 4.000 dòng) có phải bản gốc của vật tư bao bì không? Hai khối cột trái và phải trong sheet khác
  nhau thế nào?
- **1.5** Tệp này không có sheet định mức. Ba loại bảng định mức (bán thành phẩm, vật tư bao bì, thành phẩm) bản gốc nằm ở tệp nào?
- **1.6** Tệp này không có sheet giá. Giá nguyên liệu, bán thành phẩm, vật tư bao bì đang giữ ở đâu?
- **1.7** Sheet *Data thu mua*: từ nay lấy thẳng từ ERP Thu mua, bỏ sheet này được không?
- **1.8** Sheet *Data pháp lý*: một tên pháp lý ứng với nhiều mã hàng hóa đúng không? Hai bên nối với nhau bằng gì?
- **1.9** Sheet *Data TP* có 17 nhà cung cấp gia công: đã đủ chưa?
- **1.10** Trong các tệp đã gửi, sheet nào là sổ dữ liệu, sheet nào là mẫu khai báo, sheet nào là mẫu in?

## 2. Quy trình thao tác

Căn cứ: mục 5 của tài liệu [`11-san-pham.md`](../11-san-pham.md). Xin đánh dấu đúng, sai, thiếu bước nào.

- **2.1** Khai báo mã mới: bộ phận phát sinh → kiểm trùng → lập mẫu khai báo → duyệt → gửi P TCKT → tạo mã trên Misa → kéo mã về sổ.
  Thứ tự này đúng không? Bước nào làm qua Zalo, bước nào trên sheet?
- **2.2** Ba loại bảng định mức có luôn lập theo thứ tự bán thành phẩm → vật tư bao bì → thành phẩm không? Sản phẩm mua trọn gói
  thì bỏ bước nào?
- **2.3** Công thức mới và test mẫu có bắt buộc xong trước khi khai mã bán thành phẩm không?
- **2.4** Bảng định mức thuế: ai lập, lập lúc nào, sản phẩm nào cũng có không?
- **2.5** Việc ghi nhận *mã hàng này làm ở nhà cung cấp này* đang nằm ở đâu: trên định mức, trên đơn hay ở bảng đồng bộ mã?
- **2.6** Khi đổi chai, đổi nhãn, đổi nhà in của một sản phẩm đang bán: ai báo, sửa ở sheet nào, đơn đang chạy xử lý ra sao?

## 3. Mã hàng và phiên bản

- **3.1** Khi lên ERP, mã hàng sinh ra ở đâu: (A) ERP là gốc, xuất tệp cho kế toán nhập Misa; (B) Misa vẫn là gốc, ERP nhập về?
- **3.2** Đổi màu chai, đổi thùng, đổi nhà in nhãn: trường hợp nào khai mã hàng hóa mới, trường hợp nào chỉ lên phiên bản định mức?
  Xin ba ví dụ thật.
- **3.3** Mã có hậu tố như `HH0223.1` là biến thể bao bì của cùng sản phẩm hay sản phẩm khác?

## 4. Định mức

- **4.1** Định mức thành phẩm theo mã hàng hóa, hay theo mã hàng hóa + nhà cung cấp gia công? Cùng một mã làm ở hai nơi có cấu
  thành khác nhau thì ghi thế nào?
- **4.2** Một thành phẩm có nhiều phiên bản định mức cùng hiệu lực không (ví dụ theo lô nguyên liệu khác hàm lượng)?
- **4.3** Bộ thuế khác bộ nội bộ ở đâu: khác mã vật tư, khác số lượng, hay chỉ khác công ty đứng tên? Xin một ví dụ thật.
- **4.4** Hao hụt ghi trên dòng định mức hay giữ ở chính sách nhà cung cấp?
- **4.5** Định mức bán thành phẩm có cần đủ dung môi, phụ gia, chất mang không, hay chỉ hoạt chất chính như sổ hiện tại?
- **4.6** Định mức bao bì Thu mua đã nhập trên ERP có được coi là bản đã duyệt của Sản xuất không?
- **4.7** Phân bón và thuốc bảo vệ thực vật dùng chung một mẫu định mức bán thành phẩm không? Xin một mẫu của phân bón.

## 5. Mã của nhà cung cấp

- **5.1** Bảng đồng bộ mã DEGO – mã nhà cung cấp dùng vào việc nào: nhận hàng, đối chiếu tồn kho, in đơn gửi nhà cung cấp?
- **5.2** Một mã của DEGO có thể ứng với nhiều mã của cùng một nhà cung cấp không, và ngược lại?
- **5.3** Đơn vị tính hai bên có khác nhau không?
- **5.4** Bảng hiện mới có Hà Long. Các nhà cung cấp còn lại đang đối chiếu bằng gì, ai nhập, họ có gửi danh mục mã không?
- **5.5** Nhà cung cấp nào dùng luôn mã của DEGO?

## 6. Thuộc tính sản phẩm

- **6.1** Mỗi loại hàng (nguyên liệu, bán thành phẩm, chai, nắp, nhãn, thùng, hàng hóa) có những thuộc tính nào bắt buộc?
- **6.2** Thuộc tính nào là danh sách chọn (màu, độ trong, hình dạng, chất liệu), ai được thêm giá trị mới?
- **6.3** *Kích thước lọt lòng* của thùng: ai nhập, có bắt buộc trước khi duyệt định mức không?
- **6.4** Các danh sách chọn ở sheet *Admin* có phải bản gốc duy nhất không? Tên viết tắt (`CTY.`, `TH.`, `BP.`) có khớp Misa không?

## 7. Quyền hạn và bảo mật

- **7.1** Với từng loại dữ liệu (mã nguyên liệu / bán thành phẩm, mã vật tư bao bì, mã hàng hóa, ba loại định mức, bảng mã nhà cung
  cấp, giá): ai tạo, ai sửa, ai duyệt, ai chỉ xem?
- **7.2** Ai được xem lượng nguyên liệu trong định mức bán thành phẩm, dòng công thức phía nhà cung cấp, tên thật của mã phụ gia `NA`?
- **7.3** Kinh doanh có được xem định mức bao bì và cấu thành không?
- **7.4** Các ô ký trên phiếu định mức (bao bì, pháp lý, giá, kế toán trưởng) thành bước duyệt trên hệ thống, hay chỉ QLSX duyệt rồi
  in ra ký giấy?
- **7.5** Nhà cung cấp gia công có được xem hoặc xác nhận định mức trên ERP không, hay vẫn gửi tệp?

## 8. Quy tắc đặt mã

- **8.1** Tiền tố mã định mức theo quy trình (`BDMBTP_`, `BDMVT_`, `BDMTP_`) hay theo sổ đang dùng (`VT_`, `BĐMTP_` có dấu)?
- **8.2** Mã định mức bán thành phẩm do hệ thống sinh (mã bán thành phẩm + số phiên bản) thay cho viết tắt tự đặt được không?
- **8.3** BTPM dự kiến bỏ năm 2027: các mã đang dùng chuyển sang BTPR thế nào?
- **8.4** *Phí phạt*, *Chiết khấu*, *BTPNL* có trong sổ khai báo nhưng không có trong quy tắc: có phải loại mã chính thức không?
- **8.5** Mã đơn vị xuất hóa đơn thiếu số III: đã bỏ hay sót?

## 9. Công thức và cách tính

- **9.1** Giá nguyên liệu trong bán thành phẩm ở sheet *3.1* đang chia cho lượng cần phối. Công thức đúng là chia cho 1.000 phải không?
- **9.2** Tỷ lệ chênh lệch khi test mẫu: chuẩn là chia cho hàm lượng đăng ký đúng không? Hàm lượng trên 500 g/kg dùng sai số tuyệt
  đối ±25 g/kg?
- **9.3** Thuốc dạng lỏng đăng ký theo g/l thì định mức tính trên 1.000 lít hay 1.000 kg? Ai cấp tỷ trọng, khi nào phải có?
- **9.4** Sai số phối chế *tối đa 50% ngưỡng Nhà nước* áp cho mọi sản phẩm hay một số? Ai duyệt ngoại lệ?
- **9.5** Định mức thành phẩm ghi lượng ruột theo thể tích trên nhãn hay theo thể tích chốt đóng (ví dụ 440 ml cho chai 450 ml)? Phần
  chênh hạch toán cho ai?

## 10. Khảo sát, cọc nhãn, mẫu tặng

- **10.1** Số bộ mẫu gửi khảo sát công nghệ (11 bộ / 4–5 bộ) cố định theo nhà cung cấp hay tùy lần? Kết quả có hạn hiệu lực không?
- **10.2** Cọc nhãn: sổ ghi ba nhà cung cấp, quy trình ghi bốn. Danh sách đúng? Tiền cọc tính theo mã nhãn hay theo hợp đồng?
- **10.3** Mẫu cho tặng đạt và được dùng thật thì chuyển sang mã chính thức bằng bước nào?

## 11. Dữ liệu nạp ban đầu

- **11.1** Sheet *Bang chi tiet dinh muc* của sổ nhãn mác còn được cập nhật không? Dòng `#N/A` là chưa khai hay mã đã ngưng?
- **11.2** *VTBB khác 1–3* gồm những loại nào ngoài cốc đong, seal?
- **11.3** Tồn nhãn nhập chung vào kho vật tư bao bì, hay Thiết kế tiếp tục quản riêng?
- **11.4** Các bảng định mức đang hiệu lực để nạp lần đầu: gửi tệp nào, tính đến ngày nào?
- **11.5** Mẫu in phiếu định mức đang dùng: xin bản mới nhất.
