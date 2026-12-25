# Phiếu kiểm Kho 6: Báo cáo kho và so số giữa các màn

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
- **Nút ghi được bấm ở phiếu này:** **Không tải tệp về máy.** Nút **Xuất Excel** chỉ bấm một lần ở R12 và chỉ đọc phản hồi mạng; khung trình duyệt hỏi lưu tệp thì bấm hủy. **Không bấm Ghim**: ghim lưu theo tài khoản dùng chung.

## Mục đích

Kế toán tin được con số: báo cáo nào cũng khớp sổ, và cùng một mã thì mọi màn ra một số. Chạy **sau cùng**, khi không còn ai ghi phiếu.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

## Tổng quan và từng báo cáo

Mỗi báo cáo: đi hết các ô lọc trên màn, mỗi ô chọn thử một giá trị rồi trả lại. Ô lọc nào chọn xong mà bảng không đổi, dù trong
bảng có dòng khác giá trị đó, thì tính Không đạt và ghi tên ô. Đường: Kho › Báo cáo kho.

| # | Báo cáo | Bấm / gõ | Phải thấy gì |
|---|---|---|---|
| R1 | Tổng quan | Đọc bốn ô số, ba biểu đồ; bấm từng ô và từng biểu đồ, mỗi lần quay lại | *Mã đang tồn* có số; *Cần đặt thêm* mở KB06, *Lỗi và chờ hủy* mở KB15, *Phiếu 90 ngày* mở KB14; ba biểu đồ mở KB16, KB03, KB15. Biểu đồ là cột hoặc đường |
| R2 | Ô chọn mẫu | Gõ *misa*; gõ *hết hạn* | *misa* ra KB03, KB14; *hết hạn* ra KB05 |
| R3 | KB03 | Kỳ 01/12/2026 đến hôm nay, Mã hàng THC0004; đổi *Một dòng là* qua bốn cách | Từng dòng: Đầu kỳ + Nhập mua + Nhập khác - Xuất cho sản xuất - Xuất khác + Chuyển đến - Chuyển đi + Điều chỉnh = Cuối kỳ. *Trong đó hao hụt* đã nằm trong Xuất khác, đừng trừ thêm lần nữa. Tổng cuối kỳ **3.650** ở cả bốn cách xem. Cách xem theo kho có dòng *Đang vận chuyển* với hao hụt **20** (lỗi cũ N15: 20 thùng không hiện ở đâu). Đặt *Theo mã* hoặc *Mã Misa* thì chuyển giữa hai kho tự trừ nhau, Chuyển đến và Chuyển đi có thể bằng 0: không phải lỗi |
| R4 | KB02 | Cùng kỳ, mã CHT0117; rồi lọc thêm Loại phiếu, Tình trạng hàng, Số phiếu | Có đủ mọi phiếu phiếu 1 và 3 đã xác nhận; **không** có phiếu kiểm kê nháp |
| R5 | KB14 | Cùng kỳ, Công ty DEGO HOLDING; bật rồi tắt *Hiện cả chuyển trong cùng kho vật lý* | Bật thì số dòng bằng hoặc nhiều hơn. Không có phiếu nháp |
| R6 | KB16 | Tính đến hôm nay | Tổng bằng tổng các kho; từng kho bằng tổng các ngăn. So giá trị với ô *Giá trị tồn* của Kho tổng: lệch thì phải đúng bằng cột Chờ hủy (KB16 gồm Chờ hủy, Kho tổng thì không) |
| R7 | KB15 | Ngăn *Lỗi*, rồi *Chờ hủy* | Có THC0004 30 ở Kho Lab Dego; CHT0117 đúng số lỗi ở phiếu 3 |
| R8 | KB05 | Mã NAP0029; thử *Hết hạn trong số ngày tới* 300, *Chỉ lô đã hết hạn*, *Chưa có hạn dùng*, *Gồm hàng không lô* | Lô DEMO-T22 2.500. *Chỉ lô đã hết hạn* không có lô này. *Gồm hàng không lô* thêm dòng 1.000 |
| R9 | KB06, KB07 | KB06: bỏ tick *Chỉ dòng cần đặt thêm*. KB07: đổi *Nhóm* | KB06 mở vào là đang tick; bỏ tick thì nhiều dòng hơn hoặc bằng. KB07 chia nhóm theo số ngày, tổng các nhóm bằng tổng tồn |
| R10 | KB08, KB12 | KB08: đổi *Chủ hàng*, *Cách xem*. KB12: đi hết các *Loại lệch* | Trống thì có câu giải thích. KB12 có dòng nào thì mở được ĐMH và phiếu của dòng đó |
| R11 | KB13 | Mở khi chưa chọn kho; chọn Kho tổng, mã THC0004; tick *Chỉ hàng đang đi đường* | Chưa chọn thì có câu bảo chọn kho, không báo lỗi. Chọn xong tồn cuối **3.650**, phần chuyển nội bộ không làm đổi tổng |
| R12 | KB03 | **Xuất Excel** một lần với bộ lọc ở R3, rồi đọc phản hồi mạng của lần bấm đó; không lưu, không mở tệp | Mã trả về **200**, kiểu tệp là bảng tính (*spreadsheetml*), kích thước khác 0; màn không báo lỗi. Ghi lại ba số đó. Nội dung tệp không kiểm ở phiếu này, chủ dự án mở tệp nếu cần |

## So số giữa các màn

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| R13 | Điền bảng dưới cho ba mã, tất cả ở mức Kho tổng, cùng ngày | Bốn cột của mỗi dòng **bằng nhau**. Lệch bất kỳ ô nào là lỗi chặn demo |

| Mã | Kho tổng | Tồn kho (Theo mã) | Chi tiết một mã | KB03 cuối kỳ |
|---|---|---|---|---|
| THC0004 | | | | |
| CHT0117 | | | | |
| HH00005 | | | | |

KB03 tính cả hàng ở ngăn Chờ hủy và Giữ hộ nếu ô *Tình trạng hàng* để trống; ba màn kia tách riêng. Mã có hàng ở hai ngăn đó thì
cộng cho cùng một nghĩa rồi hãy so, và ghi rõ đã cộng gì.

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| R14 | 1024: Tổng quan, KB03, KB16 | Ba biểu đồ vẫn nhìn thấy cột (lỗi cũ N16: chỉ còn tên kho). Bảng cuộn trong khung |
| R15 | 1440: như R14, thêm KB02 | Ô lọc không đẩy bảng xuống khỏi màn đầu; tiêu đề cột đọc đủ chữ |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Lượt này không lập phiếu nào. Nếu lỡ tay lập hay ghi, báo ngay mã phiếu.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
