# Phiếu kiểm Kho 4: Kho tổng và Tồn kho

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
- **Nút ghi được bấm ở phiếu này:** **không có nút nào**. Nút *Chuyển hủy* được bấm ở T11 vì chỉ mở hộp; trong hộp **không bấm Lập phiếu**.

## Mục đích

Quản lý trả lời được *còn bao nhiêu, ở đâu, của công ty nào* trong một phút. Chạy trước **phiếu 1 và 3**.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

## Kho tổng (Kho › Kho tổng)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| T1 | Đọc năm ô số đầu màn | Đủ năm ô: mã còn hàng, giá trị tồn (ghi rõ không gồm Chờ hủy), trong đó hàng lỗi, mã dưới mức tối thiểu, phiếu đang vận chuyển. Số phiếu đang vận chuyển bằng số N ở nút *Đang vận chuyển (N)* của màn Phiếu kho |
| T2 | Ô *Tìm mã, tên hàng, số seri...*: *THC0004*; bấm mũi tên đầu dòng | Tổng **3.650**. Dòng con: Dego Cần Thơ 3.000; Kho Lab Dego dùng được 620, Lỗi 30. Cộng dòng con bằng tổng |
| T3 | Tìm *CHT0117*, mở dòng | Đúng dòng cuối bảng *Chuỗi số* ở phiếu tổng: Dego Cần Thơ A + 380, Kho Lab L + 70, Lỗi + 5 |
| T4 | Xóa ô tìm. Lần lượt chọn một giá trị ở Công ty, Loại mã, Phân loại hàng, Thương hiệu, *Có hàng ở kho*; rồi tick *Chỉ mã thiếu*, *Chỉ mã có lỗi* | Mỗi lần số dòng giảm hoặc giữ nguyên, mười dòng đầu đúng điều kiện. *Chỉ mã có lỗi* có THC0004. *Chỉ mã thiếu* mà trống thì phải có câu *không có mã nào khớp*, không phải trang trắng |
| T5 | Bảng *Đang vận chuyển*: tick rồi bỏ tick *Chỉ quá 7 ngày*; bấm một dòng | Khi tick chỉ còn chuyến trên 7 ngày, nhãn đỏ. Bấm dòng mở đúng phiếu chuyển |
| T6 | Bấm **Phóng to** rồi **Thu nhỏ**; bấm mã THC0004 | Bảng phủ hết màn rồi về như cũ, ô lọc không mất. Bấm mã mở Chi tiết một mã của THC0004 |

## Tồn kho (Kho › Tồn kho)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| T7 | *Xem theo*: Theo mã, tìm *THC0004* | Tổng 3.650, bằng T2 |
| T8 | *Theo kho*, vẫn tìm *THC0004* | Các dòng cộng lại 3.650; mỗi dòng ghi rõ kho và công ty |
| T9 | *Chỉ Lỗi*, *Chỉ Chờ hủy*, *Chỉ Giữ hộ*, mỗi lần xóa ô tìm | *Chỉ Lỗi* có THC0004 30 và CHT0117 ở Kho Lab Dego. Mỗi cách xem chỉ có hàng của đúng ngăn đó; trống thì có câu giải thích |
| T10 | *Theo kho*, tìm *HH00005* | Kho Lab Dego: dòng DEGO **7**. Nếu PN00071 chưa hủy thì có thêm dòng IDA **5**, tách riêng, không cộng chung vào dòng DEGO |
| T11 | *Theo kho*, bỏ tìm: **Chọn để chuyển hủy**, tick một dòng, **Chuyển hủy**, đọc hộp, **Đóng**, **Thôi chọn chuyển hủy** | Hộp *Lập phiếu chuyển hủy* có dòng vừa tick, ô chọn ngăn Chờ hủy, ô Lý do. Kho không có ngăn Chờ hủy thì nút Chuyển hủy mờ và rê chuột nói vì sao. Không có phiếu mới ở màn Phiếu kho |
| T12 | Ô tìm gõ *DEMO-IT004* rồi Enter | Mở thẳng Chi tiết một mã HH00005, ô Seri ghi DEMO-IT004 |
| T13 | Quay lại, gõ *DEMO-IT001* rồi Enter; sau đó gõ *DEMO-KHONGCO-99* | Seri đã bán vẫn đưa tới trang mã HH00005 (mở thẳng hoặc qua dòng *đã ra khỏi kho* kèm liên kết). Seri không có: câu không tìm thấy, không báo lỗi đỏ |

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| T14 | 1024: hai màn trên, mở một dòng con | Năm ô số xuống dòng gọn; trang không kéo ngang được; chữ số không bị cắt thành *…* |
| T15 | 1440: như T14 | Cột mã, tên, tồn, giá trị đọc được cùng lúc. Bảng dài thì tiêu đề cột đứng yên khi cuộn |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Lượt này không lập phiếu nào. Nếu lỡ tay lập hay ghi, báo ngay mã phiếu.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
