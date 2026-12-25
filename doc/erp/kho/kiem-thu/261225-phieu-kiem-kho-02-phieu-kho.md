# Phiếu kiểm Kho 2: Phiếu kho, danh sách, chi tiết, bản in

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md); dữ liệu dùng được và để dành ở
[phiếu tổng](261225-phieu-kiem-kho-00-tong.md) mục 3.

- Trên phiếu, ĐMH, lần nhận **không do lượt này lập**, KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Rút phiên
  duyệt, Xác nhận, Xác nhận xuất, Xác nhận vào sổ, Ghi lần nhận, Ghi vào sổ kho, Thử ghi lại sổ kho, Ghi, Lưu, Hủy phiếu, Hủy
  lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh**. Nút **Duyệt** duyệt ngay khi bấm (CN-KHO-24).
- **Sao chép**, **Lập lại từ phiếu này**, **Lấy tồn sổ của kho**, **Lưu và kiểm tồn**, **Ghim** cũng là nút ghi, dù tên nghe như
  nút xem.
- Không hủy, không xóa phiếu nào, kể cả phiếu lượt này lập. Ghi mã phiếu vào mục *Trả về* để Điều phối dọn.
- Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh*, không đăng xuất. Không đụng tab không do mình mở.
- Hộp thoại mở ra để xem thì đóng bằng nút **X** hoặc **Đóng**.
- **Nút ghi được bấm ở phiếu này:** **không có nút nào**. **In phiếu** được bấm vì chỉ mở trang xem ở tab mới; không bấm *In / Lưu PDF* trong trang đó.

## Mục đích

Kế toán và thủ kho tìm ra một phiếu bằng bất cứ thứ gì họ nhớ, và đọc phiếu hiểu ngay. Đường: Kho › Phiếu kho. Cả phiếu này chỉ đọc.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

## Danh sách

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| P1 | Ô *Tìm số phiếu, hóa đơn, mã hàng, ghi chú…* (vẫn tìm được theo số chứng từ gốc): lần lượt *PN00063*; *DEMO-DMH-QC00*; *CPT0234* | Lần 1 có PN00063. Lần 2 có PN00063 và PN00064. Lần 3 có PN00063 (tìm theo mã hàng trong phiếu) |
| P2 | Mở lại màn từ menu, đọc ô *Trạng thái*; gõ *PN00065*. Đổi sang *Mọi trạng thái*, rồi *Đã hủy* | Mở vào là *Nháp và đã xác nhận*, không thấy PN00065. Hai lần sau thấy, nhãn *Đã hủy* |
| P3 | Xóa ô tìm; ô *Loại phiếu*: lần lượt Phiếu nhập, xuất, chuyển, điều chỉnh | Mười dòng đầu có số chính thức bắt đầu đúng PN, PX, PC, PD (phiếu nháp mang số tạm thì xem cột *Loại phiếu*) |
| P4 | Loại phiếu *Phiếu chuyển*: đi hết các giá trị của *Kiểu chuyển*, một giá trị *Kho đến*. Bỏ lọc, bấm nút *Đang vận chuyển (N)* | Mỗi lựa chọn ra danh sách khớp tên. Nút: số dòng bằng **N**, mọi dòng mang nhãn *Đang vận chuyển · … ngày*; bấm lần nữa thì tắt lọc |
| P5 | Lần lượt chọn một giá trị ở *Loại nhập xuất*, *Kho*, *Công ty*, *Nhà cung cấp*, *Người lập* (chọn *Phiếu tôi lập*) rồi bỏ | Mười dòng đầu có cột tương ứng đúng giá trị; *Phiếu tôi lập* thì cột Người lập chỉ có tên tài khoản đang dùng |
| P6 | *Ngày phiếu* từ 21/12/2026 đến 21/12/2026 | Mọi dòng có ngày 21/12/2026; thấy PC00030 và PX00034 |
| P7 | Bấm tiêu đề cột *Ngày*, *Loại phiếu*, *Trạng thái* (ba cột xếp được), mỗi lần sang trang 2; sau đó mở một phiếu, bấm Quay lại | Thứ tự đúng qua hai trang. Quay lại thì ô lọc, ô tìm và trang còn như trước |

## Chi tiết

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| P8 | Mở PN00063 | Dòng CPT0234: Số thực **1.995**, dưới có *Thiếu 5 Cái so với 10 Thùng × 200*; đơn giá **2.005,0125**, dưới ghi lúc nhập 2.000; chứng từ gốc DEMO-DMH-QC00, bấm được |
| P9 | Bấm vào dòng CPT0234 mở hộp chi tiết dòng, đọc, **Đóng** | Hộp có đủ mọi cột của bảng ngoài, thêm Số thùng 10, Quy cách thùng 200. Thiếu cột nào so với bảng ngoài thì ghi tên cột, tính Không đạt |
| P10 | Mở PX00068 | Hai dòng NAP0029: lô DEMO-T21 **7.000**, lô DEMO-T22 **1.000** |
| P11 | Mở PC00030 | Nhãn chuyến ghi *Đã nhận xong (hao hụt 20)*, không ghi *Đã nhận đủ*. Từ phiếu này đi tới được PC00031, PC00032, PX00033 |
| P12 | Mở một phiếu *Đã xác nhận* do chính NSU209 lập (ví dụ PX00068), tìm chữ về hủy. **CHỈ NHÌN, KHÔNG BẤM** | Không có nút Hủy phiếu bấm được; có câu *Người lập không tự hủy phiếu này; nhờ người khác có quyền hủy* |
| P13 | PN00063 › **In phiếu**. Ở trang in đổi *Mẫu in*, bật rồi tắt *In giá*, đổi có / không chữ ký. Đóng tab | Bản in có SL thực nhập 1.995 và ghi chú *Thiếu 5 Cái so với 10 Thùng × 200*. Tắt *In giá* thì không còn đơn giá, thành tiền ở bất kỳ đâu trên bản in. Chữ không tràn khỏi khổ giấy |

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| P14 | 1024: danh sách; PN00063; PC00030; PD00035 (chỉ mở xem) | Trang không kéo ngang được. Thanh nút đầu phiếu xuống dòng, không nút nào nằm ngoài màn (lỗi cũ N6 của kịch bản demo, dễ gặp nhất ở PD00035) |
| P15 | 1440: như P14 | Không chữ đè nhau; danh sách không có cột *Thao tác* |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Lượt này không lập phiếu nào. Nếu lỡ tay lập hay ghi, báo ngay mã phiếu.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
