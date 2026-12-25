# Phiếu kiểm Kho 3: chuyển kho, nhận hàng đi đường, xuất, kiểm kê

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
- **Nút ghi được bấm ở phiếu này:** **Lưu và kiểm tồn, Lưu nháp, Xác nhận xuất, Xác nhận, Đồng ý xác nhận, Nhận hàng, Xác nhận nhận hàng, Lấy tồn sổ của kho**, chỉ trên phiếu do chính lượt này lập. Phiếu kiểm kê ở phần 3 **để Nháp**, không xác nhận. Mọi phiếu ghi chú *[DEMO] kiểm toàn Kho lượt N*. Nút *Lưu và kiểm tồn* đổi tên thành **Kiểm tồn** khi phiếu không có gì chưa lưu: cùng một nút.

## Mục đích

Hàng đi từ kho này sang kho kia, hư và mất dọc đường, xuất cho sản xuất, rồi kiểm kê: sổ phải đúng sau **từng** việc. Chạy sau **phiếu 1** (cần 480 Cái CHT0117 vừa nhận và hai số A, L).

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

## Phần 1. Chuyển kho hai bước

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| C1 | Phiếu kho › **Tạo phiếu** › *Phiếu chuyển*. Loại *Chuyển kho*, Công ty *DEGO HOLDING*, Kho giao *Dego Cần Thơ*, Kho đến *Kho Lab Dego*, dòng CHT0117, Số thực **100**. **Lưu và kiểm tồn** | Dưới Kho đến có câu nói rõ đi hai bước, hàng sang *Đang vận chuyển* khi xác nhận xuất. Phiếu thành Nháp có số tạm; kiểm tồn không báo thiếu |
| C2 | **Xác nhận xuất**, đọc hộp, **Đồng ý xác nhận** | Trong hộp: Tồn trước **A + 480**, Tồn sau **A + 380**. Xong: nhãn *Đang vận chuyển · 0 ngày*, có nút Nhận hàng. Ghi số PC |
| C3 | Kho › Tồn kho, tìm CHT0117 | Dego Cần Thơ **A + 380**; Kho Lab Dego vẫn **L**. Ở Kho tổng: tổng của mã không đổi so với trước C2 |
| C4 | Phiếu PC vừa lập › **Nhận hàng**. Trước khi gõ gì, đọc hộp; gõ Nhận dùng được **90**, Nhận lỗi **5** | Hai ô nhận ban đầu để trống. Gõ xong: *Còn thiếu* **5**, hai lựa chọn *Vẫn còn đang đi* và *Hao hụt* |
| C5 | Chọn **Hao hụt**, đọc khung *Máy sẽ lập…*, bấm **Xác nhận nhận hàng** | Khung liệt kê ba việc: 90 vào Kho Lab, 5 vào ngăn Lỗi, hao hụt 5. Xong: thông báo đủ ba số phiếu; nhãn phiếu gửi *Đã nhận xong (hao hụt 5)*. Ghi ba số |
| C6 | Kho › Tồn kho, tìm CHT0117 | Kho Lab Dego dùng được **L + 90**; Lỗi tăng 5; Dego Cần Thơ vẫn **A + 380** |

## Phần 2. Xuất cho sản xuất

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| C7 | **Tạo phiếu** › *Phiếu xuất*. Loại *Xuất sản xuất theo đơn*, Công ty *DEGO HOLDING*, Kho *Kho Lab Dego*, CHT0117 Số thực **20**, **để trống Chứng từ gốc**. **Lưu và kiểm tồn**, rồi **Xác nhận** | Ô Chứng từ gốc có dấu *. Hộp *Chưa xác nhận được phiếu* nêu thiếu chứng từ gốc và chỉ có nút Đóng, **không** có *Đồng ý xác nhận*. Đóng hộp |
| C8 | Sửa Số thực thành **999999**, **Lưu và kiểm tồn** | Báo thiếu tồn, có số đang có (**L + 90**). Phiếu vẫn Nháp |
| C9 | Sửa lại Số thực **20**, Chứng từ gốc *DEMO-LSX-K1*; **Lưu và kiểm tồn**, **Xác nhận**, đọc hộp, **Đồng ý xác nhận** | Hộp ghi Thực xuất **20** (không phải 999999), Tồn trước **L + 90**, Tồn sau **L + 70**. Xong có số PX chính thức. Ghi số |

## Phần 3. Kiểm kê, dừng ở Nháp

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| C10 | **Tạo phiếu** › *Phiếu điều chỉnh*, loại *Điều chỉnh theo kiểm kê*, Công ty *DEGO HOLDING*, Kho *Kho Lab Dego*, Ghi chú *[DEMO] kiểm toàn Kho lượt N* (Kho Lab còn PD00035 để dành cho demo, ghi chú để khỏi nhầm hai phiếu); **Lưu nháp**; **Lấy tồn sổ của kho** | Có câu nhắc người khác người lập phải xác nhận. Máy thêm dòng cho hàng dùng được đang có; dòng CHT0117 Tồn sổ **L + 70**; mọi ô Số đếm trống, ghi *Chưa đếm* |
| C11 | Bật **Ẩn tồn sổ**, gõ Số đếm CHT0117 bằng tồn sổ trừ **2**; tắt **Ẩn tồn sổ**; **Lưu nháp** | Lúc bật không nhìn thấy tồn sổ ở đâu trong bảng. Tắt ra: Số chênh **-2**. Các dòng khác vẫn *Chưa đếm*. Tải lại trang: số đếm còn nguyên. Không gõ gì vào dòng có lô, seri để dành (HH00005). **Không xác nhận phiếu này** |

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| C12 | 1024: mở phiếu kiểm kê ở C10 và phiếu chuyển ở C2 | Mọi nút đầu phiếu nằm trong màn; ô Số đếm gõ được không phải kéo trang ngang |
| C13 | 1440: như C12; mở hộp chi tiết của dòng CHT0117 ở phiếu kiểm kê | Hộp có đủ Tồn sổ, Số đếm, Số chênh và các cột khác của bảng ngoài |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Mã mọi phiếu lập ra (PC gửi, ba phiếu lúc nhận, PX, PD nháp) để Điều phối dọn; **phiếu kiểm kê nháp ở C10 phải hủy trước buổi demo**, kẻo lẫn với PD00035; điền số thật vào bảng *Chuỗi số* ở phiếu tổng.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
