# CÂU HỎI SẢN PHẨM 1 — HIỆN TRẠNG DỮ LIỆU VÀ THAO TÁC

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cách trả lời và ý nghĩa các loại câu (H, T, S, Q, R, D): xem [`README.md`](README.md). Số trong ngoặc *(0.1: ...)* là số câu ở bản phụ lục cũ, để tra ngược.

## 1H. Hiện trạng dữ liệu: một sản phẩm gồm những gì, đang nằm ở đâu

Đọc tệp **DRIVE ĐẦU VÀO SX 11.09.2026 (chốt)** thì thấy đủ các nhóm dữ liệu về mã hàng, nhà cung cấp, hàng hóa, nhưng không thấy
chỗ nào nối chúng lại thành một sản phẩm hoàn chỉnh, và khó phân biệt sheet nào là dữ liệu gốc, sheet nào là mẫu khai báo, sheet
nào là việc phải làm. Bảng dưới là cách hiểu hiện tại. **Xin xác nhận từng dòng**: sheet đó có đúng là nơi giữ bản gốc không, ai
đang nhập, còn dùng không.

| # | Nhóm dữ liệu | Hiểu là | Sheet trong tệp ĐẦU VÀO SX | Số dòng thấy được | Ai nhập (theo sheet *Mục lục*) | Cần xác nhận |
|---|---|---|---|---|---|---|
| H1 | Danh mục chọn chung | Công ty nội bộ, bộ phận / thương hiệu, kho, đơn vị tính, phân loại nhập xuất, màu, độ trong, hình dạng | *Admin* | khoảng 40 | Admin | Đây có phải bản gốc duy nhất của các danh sách chọn không? Tên viết tắt (`CTY.`, `TH.`, `BP.`) có khớp Misa không? |
| H2 | Mã nguyên liệu, bán thành phẩm | Mã NL kỹ thuật, BTP ruột, BTP mua và thuộc tính (tên pháp lý, dòng, dạng, màu, thành phần, hàm lượng) | *Data NLBTP* | gần như trống | Điều phối NL/BTP | Sheet trống: bản gốc đang nằm ở tệp nào? Hay danh mục NL / BTP hiện chỉ có trên Misa? |
| H3 | Mã vật tư bao bì | Chai, nắp, nhãn, thùng, hộp, cốc, seal và thông số (chất liệu, hình dạng, hình ảnh, NCC tham khảo) | *Data VTBB* | khoảng 4.000 | Điều phối VTBB | Đây là bản gốc của VTBB? Hai khối cột trong sheet (trái và phải) khác nhau thế nào? |
| H4 | Mã hàng hóa (thành phẩm) | Một mã HH = một sản phẩm bán được | *Data HH* | trống | Thiết kế | Bản gốc là sổ **Quản lý nhãn mác IDA GROUP** (sheet *DANH SÁCH TỔNG*, hơn 11.000 mã) hay sheet này? (0.1: B2, D1) |
| H5 | Thông tin thu mua | Mã, tên, ĐVT, NCC, đơn vị vận chuyển, lượng mua tối thiểu, thời gian mua | *Data thu mua* | khoảng 150 | Thu mua | Mục lục ghi *Thu mua chuyển qua app nên chưa biết trích dữ liệu*: từ nay lấy thẳng từ ERP Thu mua, bỏ sheet này được không? |
| H6 | Pháp lý sản phẩm | Tên thương phẩm, hoạt chất, giấy ủy quyền, hạn, hình thức sở hữu | *Data pháp lý (Tổng)* | khoảng 370 | Pháp lý | Một tên pháp lý ứng với nhiều mã HH đúng không? Khóa nối giữa pháp lý và mã hàng là tên pháp lý hay mã nào khác? |
| H7 | Nhà cung cấp gia công | Thông tin NCC, nhóm sản phẩm được phép, thời gian làm việc, người điều phối | *Data TP* | khoảng 17 | Điều phối TP | Danh sách NCC GC đầy đủ là 17 đơn vị này? |
| H8 | Chính sách NCC gia công | Số ngày sản xuất, phí lưu kho, % hao hụt, chính sách nhận hàng theo từng NCC | *Data NCC GC* | khoảng 150 | QLDL | Chính sách đặt theo NCC, theo NCC + nhóm vật tư, hay theo NCC + mã hàng? |
| H9 | Bảng đồng bộ mã với NCC | Mã, tên của DEGO đối với mã, tên của NCC | *Data đồng bộ NCC GC* | khoảng 1.700, mới có Hà Long | QLDL (ghi *chưa chốt*) | Xem câu S6. Các NCC còn lại hiện đối chiếu bằng gì? (0.1: B19) |
| H10 | Mã chi phí và phí gia công | Chi phí nhập khẩu, phí phối trộn, phí sang chai đóng gói, BTP cấu thành | *Data QLDL* | khoảng 1.000 | QLDL | Các mã phí này có gắn vào từng mã HH không, hay chỉ gắn vào đơn? |
| H11 | Bảng định mức (BĐM) | BĐM BTP, BĐM VTBB, BĐM thành phẩm | **không có sheet nào trong tệp này** | — | Điều phối NL/BTP, Điều phối VTBB, QLDL | Bản gốc của ba loại BĐM đang nằm ở tệp nào? Sổ nhãn mác có sheet *Bang chi tiet dinh muc*: đó có phải BĐM VTBB chính thức không? |
| H12 | Giá NL / BTP / VTBB | Giá mua, giá khảo sát, chi phí vận chuyển | **không có sheet nào trong tệp này** | — | Điều phối, Giá vốn | Đang nằm ở *Drive QL Giá vốn*? Có coi là một phần của sản phẩm không, hay là dữ liệu của mua hàng? |

Câu chung cho cả bảng: **có nhóm dữ liệu nào của một sản phẩm mà bảng trên chưa kể không?**

## 1T. Hiện trạng thao tác: ai làm gì, theo thứ tự nào

Tài liệu [`11`](../11-san-pham.md) mục 5 đã ghi lại quy trình theo cách hiểu từ các sheet. Xin đọc và đánh dấu **đúng / sai / thiếu**:

| # | Quy trình (mục trong tài liệu 11) | Điều cần xác nhận |
|---|---|---|
| T1 | 5.1 Khai báo mã mới: bộ phận phát sinh → kiểm trùng → lập mẫu khai báo → duyệt → gửi P TCKT → P TCKT tạo mã trên Misa → kéo mã về sổ | Thứ tự này đúng với thực tế không? Bước nào đang làm qua Zalo, bước nào trên sheet? Bao lâu thì có mã? |
| T2 | 5.3, 5.4, 5.5 Lập BĐM BTP → BĐM VTBB → BĐM thành phẩm | Ba loại BĐM có luôn lập theo thứ tự đó không? Sản phẩm mua trọn gói từ NCC thì bỏ bước nào? |
| T3 | 5.2 Công thức mới và test mẫu | Bước này có bắt buộc trước khi khai mã BTP không, hay chạy song song? |
| T4 | 5.6 Lập BĐM thuế | Ai lập, lập lúc nào, có phải sản phẩm nào cũng có không? |
| T5 | Nối mã hàng với NCC gia công | Khi một mã HH được giao cho một NCC làm, việc ghi nhận *mã này làm ở NCC này* nằm ở đâu: trên BĐM, trên đơn, hay ở bảng đồng bộ mã? |
| T6 | Thay đổi sau khi đã dùng | Khi đổi chai, đổi nhãn, đổi NCC in của một sản phẩm đang bán: ai báo, sửa ở sheet nào, các đơn đang chạy xử lý ra sao? |
| T7 | Sheet nào là mẫu, sheet nào là sổ | Trong các tệp đã gửi, sheet có tiền tố *Data* là sổ dữ liệu, sheet đánh số (1., 2., 3....) là thao tác theo quy trình, sheet *Phiếu* là mẫu in — hiểu như vậy đúng không? |
