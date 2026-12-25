# Phiếu kiểm Kho 5: Chi tiết một mã, lô, số seri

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
- **Nút ghi được bấm ở phiếu này:** **không có nút nào**.

## Mục đích

Một mã đi đâu, vào từ phiếu nào, còn ở kho nào: xem một chỗ là đủ. Mở từ Kho › Tồn kho bằng cách bấm mã. Chạy sau **phiếu 1 và 3**.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

| # | Mã | Bấm / gõ | Phải thấy gì |
|---|---|---|---|
| M1 | THC0004 | Mở trang, đọc các ô số | *Đang xem tại: Kho tổng (mọi kho)*; tồn **3.650**; giá trị tồn bằng tồn nhân giá bình quân (lệch dưới 1 đồng mỗi cái do làm tròn) |
| M2 | THC0004 | *Đang xem tại*: chọn Kho Lab Dego, rồi Dego Cần Thơ | Kho Lab: 620 dùng được, 30 lỗi. Cần Thơ: 3.000. Ô số, bảng số lượng và bảng phiếu cùng đổi theo kho |
| M3 | THC0004 | Trả về Kho tổng; đổi ô *Công ty* sang một công ty không có hàng này, rồi trả lại | Tồn về 0 hoặc trống kèm câu giải thích, trang không hỏng; trả lại thì 3.650 |
| M4 | THC0004 | *Hàng vào ra*: lần lượt 90 ngày, Quý này, 6 tháng, Năm nay, Tự chọn 01/12 đến 25/12/2026 | Biểu đồ là cột hoặc đường, đổi theo kỳ. Kỳ Tự chọn có cột ở tuần 21/12. *Tiền trong kỳ* đổi cùng kỳ |
| M5 | THC0004 | Bấm cột tuần có ngày 21/12 | Mở Sổ giao dịch lọc sẵn đúng mã và đúng tuần đó; có PN00027, PC00030, PX00034 |
| M6 | THC0004 | *Phiếu kho của mã này*: đọc cột tồn sau của dòng mới nhất; bấm *Xem cũ hơn*, *Xem mới hơn* | Tồn sau của dòng mới nhất bằng **3.650**. Hai nút lật đúng thứ tự ngày, không lặp dòng |
| M7 | THC0004 | *Đơn mua hàng có mã này* | Có DEMO-DMH-TM01. Đơn giá cỡ 18.828 đồng, **không phải 1** (lỗi cũ N12). Chỉ liệt kê phiếu nhập của mã này: có PN00027, không có PN00028, PN00029 |
| M8 | CHT0117 | Đọc bảng số lượng và phiếu kho của mã | Số ở từng kho đúng dòng cuối bảng *Chuỗi số*. Bảng phiếu có đủ các phiếu phiếu 1 và 3 đã lập, tồn sau giảm đúng 5 ở phiếu hao hụt và 20 ở phiếu xuất |
| M9 | NAP0029 | Xem tồn theo lô ở Dego Cần Thơ | Lô DEMO-T22 **2.500**, không lô **1.000**; lô DEMO-T21 đã xuất hết không còn trong tồn. Hạn dùng ghi kèm số ngày còn lại |
| M10 | HH00005 | Khối *Số seri của mã này*: lọc lần lượt *Trong kho*, *Đã ra khỏi kho*, *Chưa nhập* | Trong kho: DEMO-IT004 đến 010 (**7**). Đã ra: DEMO-IT001 đến 003 và seri dữ liệu N4 (DEMO-N4-01), cộng **4**. Số ở ô *Có seri trong kho* khớp |
| M11 | HH00005 | Bấm dòng DEMO-IT001, đọc hộp lịch sử, đóng. Ở bảng phiếu, ô *Lọc theo số seri* gõ DEMO-IT001 | Hộp có hai dòng: PX00070 *Từ Kho Lab Dego*, PN00069 *Vào Kho Lab Dego*. Bảng phiếu chỉ còn hai phiếu đó |
| M12 | HH00005 | 1024: cuộn hết trang; mở hộp lịch sử seri | Trang không kéo ngang được; biểu đồ còn cột (không chỉ còn tên trục); hộp lịch sử đọc hết được |
| M13 | THC0004 | 1440: cuộn hết trang | Các khối không đè nhau, tiêu đề khối đọc hiểu được mà không cần giải thích |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Lượt này không lập phiếu nào. Nếu lỡ tay lập hay ghi, báo ngay mã phiếu.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
