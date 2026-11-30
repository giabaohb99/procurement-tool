# CÂU HỎI SẢN PHẨM 2 — QUYẾT ĐỊNH CẤU TRÚC VÀ QUYỀN HẠN

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cách trả lời và ý nghĩa các loại câu (H, T, S, Q, R, D): xem [`README.md`](README.md). Số trong ngoặc *(0.1: ...)* là số câu ở bản phụ lục cũ, để tra ngược.

## 1S. Câu quyết định cấu trúc (phải chốt trước khi thiết kế)

| # | Khu vực | Câu hỏi | Phương án | Đề xuất |
|---|---|---|---|---|
| S1 | Chủ danh mục mã hàng | Khi lên ERP, mã hàng sinh ra ở đâu? (0.1: B1) | **A:** ERP là gốc — có phiếu khai báo và duyệt trên ERP, xuất tệp cho kế toán nhập Misa. **B:** Misa vẫn là gốc — ERP chỉ nhập về và bổ sung thuộc tính. | A, vì thuộc tính sản xuất không có chỗ trên Misa |
| S2 | Mã mới hay phiên bản mới | Đổi chai sang màu khác, đổi thùng, đổi NCC in nhãn: trường hợp nào khai mã HH mới, trường hợp nào chỉ lên phiên bản BĐM VTBB? Mã có hậu tố (`HH0223.1`) là biến thể bao bì của cùng sản phẩm hay sản phẩm khác? (0.1: B8, D3) | **A:** mỗi tổ hợp bao bì là một mã HH riêng. **B:** một mã HH, nhiều phiên bản BĐM. | Cần ba ví dụ thật: một lần đã khai mã mới, một lần chỉ đổi BĐM, một mã có hậu tố |
| S3 | Khóa của bảng định mức | BĐM thành phẩm theo mã HH, hay theo mã HH + NCC gia công? Cùng một mã HH làm ở hai NCC có cấu thành khác nhau (NCC này lo thùng, NCC kia không) thì là hai BĐM hay hai mã HH? (0.1: B6) | **A:** một mã HH có nhiều BĐM, mỗi BĐM gắn một NCC. **B:** mỗi NCC một mã HH. | A |
| S4 | Phiên bản định mức | Một thành phẩm có nhiều phiên bản BĐM **cùng hiệu lực** không (ví dụ theo lô nguyên liệu khác hàm lượng)? (0.1: A7) | **A:** mỗi lúc chỉ một phiên bản hiệu lực. **B:** nhiều phiên bản cùng hiệu lực, chọn theo lô. | A cho VTBB và thành phẩm; BTP xin ví dụ thật |
| S5 | Bộ nội bộ và bộ thuế | Bộ thuế khác bộ nội bộ ở đâu: khác mã vật tư, khác số lượng, hay chỉ khác công ty đứng tên và luồng hóa đơn? Khi nào thì chỉ còn một bảng dùng chung? (0.1: A8, B5) | **A:** hai bảng định mức riêng. **B:** một bảng, thêm cột công ty đứng tên. | Cần một ví dụ thật mà hai bộ khác nhau |
| S6 | Mã của nhà cung cấp | Bảng đồng bộ mã DEGO – mã NCC dùng vào những việc nào: nhận hàng, đối chiếu tồn kho, in đơn gửi NCC? Một mã của DEGO có thể ứng với **nhiều** mã của cùng một NCC không, và ngược lại? Đơn vị tính hai bên có khác nhau không? NCC nào dùng luôn mã DEGO? (0.1: B19, C18) | **A:** mỗi cặp (NCC, mã NCC) ứng đúng một mã DEGO. **B:** cho phép nhiều – nhiều kèm hệ số quy đổi. | A; nếu có ngoại lệ xin ví dụ |
| S7 | Thuộc tính theo loại hàng | Mỗi loại hàng (NL, BTP, chai, nắp, nhãn, thùng, HH) có những thuộc tính nào **bắt buộc**, thuộc tính nào là danh sách chọn (màu, độ trong, hình dạng, chất liệu), ai được thêm giá trị mới vào danh sách? | Trả lời bằng bảng: loại hàng × thuộc tính × bắt buộc hay không × nhập tay hay chọn | Lấy sheet *Nháp chung* và *Admin* làm bản nháp, phòng Sản xuất sửa trên đó |

## 1Q. Quyền hạn

Xin điền bảng dưới (T = tạo, S = sửa, D = duyệt, X = chỉ xem, để trống = không thấy). Danh sách vai trò lấy từ sheet *Nháp chung*.

| Dữ liệu | Admin | Thu mua | ĐP NL/BTP | ĐP VTBB | ĐP TP | QLDL | Pháp lý | Thiết kế | Lab | QLSX | Giá vốn | Kinh doanh | P TCKT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Danh mục chọn chung | | | | | | | | | | | | | |
| Mã NL, BTP | | | | | | | | | | | | | |
| Mã VTBB | | | | | | | | | | | | | |
| Mã HH | | | | | | | | | | | | | |
| BĐM BTP (có lượng nguyên liệu) | | | | | | | | | | | | | |
| BĐM VTBB | | | | | | | | | | | | | |
| BĐM thành phẩm | | | | | | | | | | | | | |
| Bảng đồng bộ mã NCC | | | | | | | | | | | | | |
| Giá mua, giá vốn | | | | | | | | | | | | | |

Ba câu đi kèm bảng (cũng thuộc nhóm phải chốt trước khi thiết kế):

- **Q1. Bảo mật công thức:** ai được xem (a) lượng nguyên liệu trong BĐM BTP, (b) dòng công thức phía NCC, (c) tên thật của
  mã phụ gia `NA`. Kinh doanh có được xem BĐM VTBB và cấu thành không? (0.1: A10, B20)
- **Q2. Các ô ký trên phiếu BĐM** (duyệt bao bì, duyệt pháp lý, duyệt giá, kế toán trưởng): thành các bước duyệt trên hệ thống, hay
  chỉ QLSX duyệt trên hệ thống rồi in ra ký giấy? Đề xuất: giai đoạn đầu chỉ QLSX duyệt trên hệ thống. (0.1: B7)
- **Q3. NCC gia công** có được xem hoặc xác nhận BĐM trên ERP không, hay vẫn gửi tệp qua Zalo? Đề xuất: giai đoạn đầu vẫn gửi
  tệp, ERP xuất tệp theo mẫu. (0.1: B26)
