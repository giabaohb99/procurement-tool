# Phiếu kiểm Kho 7: Danh mục kho, Loại nhập xuất, Mã chưa có đơn vị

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
- **Nút ghi được bấm ở phiếu này:** **không có nút nào**. *Thêm kho*, *Sửa kho*, *Gán thủ kho*, *Sửa ngăn riêng*, *Nhập Excel* được bấm để mở hộp xem, đóng ngay, không bấm Lưu, không chọn tệp.

## Mục đích

Người thiết lập nhìn là biết kho nào, ngăn nào, loại phiếu nào đang dùng, và mã nào còn thiếu đơn vị. Cả phiếu này chỉ đọc.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 (thiết kế, phiếu kiểm). **CHƯA chạy** |
| Tài khoản | NSU209, đang đăng nhập sẵn trong khung trình duyệt |
| Trước khi chạy | Ghi mã build ERP và agent-hub ở chân trang, ngày giờ bắt đầu, và xem điều kiện ở phiếu tổng mục 2 |
| Bề rộng | Mặc định 1440 x 900. Dòng ghi 1024 thì đổi khung sang 1024 x 768, xong đổi lại |

## Danh mục kho (Kho › Danh mục kho)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| D1 | Ô *Tìm mã, tên, mã liên kết, địa chỉ…*: *Cần Thơ*; rồi *Lab* | Ra Dego Cần Thơ, Kho Lab Dego; cột Công ty của cả hai là *DEGO HOLDING* (điều kiện K3) |
| D2 | Xóa tìm. Lần lượt lọc Loại địa điểm (có *Kho hệ thống*), Công ty, Tỉnh / thành, Trạng thái *Ngừng dùng*, ô tick mã thiếu | Mười dòng đầu đúng điều kiện. Mở vào mặc định là *Đang dùng* |
| D3 | Bấm dòng Kho Lab Dego | Ba thẻ Thông tin chung, Địa chỉ và liên hệ, Ngăn riêng; ô số từng ngăn; bảng *Tồn tại kho này* có THC0004 dùng được 620, Lỗi 30 |
| D4 | Bảng *Tồn tại kho này*: lọc Loại mã, Phân loại, Thương hiệu; bấm ô số *Lỗi*; bấm **Xem cả kho** | Bấm ô Lỗi: bảng chỉ còn hàng lỗi, có tên và mã ngăn. *Xem cả kho* trả về như cũ |
| D5 | **Chờ bản sửa của Agent 2.** Khi đang xem ngăn Lỗi: bấm **Mở sổ giao dịch của ngăn**, quay lại; đọc tên các cột; bấm con số ở cột *Số lượng* của dòng THC0004 | Nút mở sổ lọc sẵn đúng ngăn. Bảng **không có** cột *Thao tác*. Bấm số thì mở Sổ giao dịch lọc sẵn đúng ngăn và đúng mã THC0004. Dev chưa có bản sửa (còn cột *Thao tác*) thì ghi *Chờ bản sửa*, không tính Không đạt |
| D6 | Kho Lab Dego: mở hộp **Sửa kho**, **Gán thủ kho**, **Sửa ngăn riêng**, **Chuyển giữa ngăn**; mỗi hộp đọc rồi đóng | Hộp đọc hiểu được, không có tên cột hay mã kỹ thuật. Đóng xong trang không đổi gì |
| D7 | Danh mục › bấm dòng *Kho tổng* | Mở màn Kho tổng, không mở trang chi tiết trống |

## Loại nhập xuất (Kho › Loại nhập xuất)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| D8 | Tìm *kiểm kê*; lần lượt lọc Loại phiếu, Trạng thái, Đổi ngăn | Có *Điều chỉnh theo kiểm kê*. *Hệ thống, khóa* và *Sửa được* cộng lại bằng tổng số loại |
| D9 | Mở *Xuất sản xuất theo đơn*, đọc, đóng | Có câu ví dụ nói hàng đi từ ngăn nào tới đâu. *Thông tin kỹ thuật* tách riêng, không lẫn vào phần chính |
| D10 | Mở một loại *Sửa được*, đổi thử một ô, bấm đóng, chọn **Bỏ thay đổi**; mở lại | Có câu hỏi với *Ở lại sửa tiếp* / *Bỏ thay đổi*. Mở lại thấy giá trị cũ. **Không bấm Lưu, không bấm Ngừng dùng** |

## Mã chưa có đơn vị (Kho › Mã chưa có đơn vị)

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| D11 | Đọc câu tóm tắt đầu màn | *Còn … mã chưa có đơn vị: … có gợi ý một đơn vị, … nhiều đơn vị, … chưa mua lần nào*; ba số sau cộng lại bằng số đầu |
| D12 | *Kiểu dòng* qua bốn giá trị; một *Phân loại hàng*; một *Đơn vị gợi ý*; ô *Tìm mã hoặc tên hàng…* | Số dòng ở *Một đơn vị*, *Nhiều đơn vị*, *Chưa mua lần nào* bằng ba số của D11 khi không lọc gì khác. Các lần còn lại mười dòng đầu đúng điều kiện |
| D13 | Bấm một dòng *Nhiều đơn vị*, đọc hộp, đóng | Có lý do gợi ý và bảng *Các lần mua gần nhất* (số chứng từ, ngày, đơn vị, số lượng); đơn vị gợi ý khớp với bảng đó. Dưới bảng có câu *N lần mua khác ngoài phạm vi xem của bạn* thì không phải lỗi: các lần đó vẫn tính vào gợi ý, nên lúc này không so được khớp hoàn toàn |
| D14 | Đọc các nút Xuất Excel, Nhập Excel, Chọn nhanh, Áp dụng, Ghi đơn vị. **CHỈ NHÌN**, riêng **Nhập Excel** mở hộp rồi đóng | *Ghi đơn vị* mờ khi chưa chọn mã nào. Hộp *Nhập Excel đơn vị* ghi rõ nhập xong **chưa ghi gì** |

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| D15 | 1024 rồi 1440: cả ba màn và chi tiết Kho Lab Dego | Trang không kéo ngang được ở cả hai bề rộng. Ở 1024 các ô lọc xuống dòng, không đè lên bảng |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Lượt này không lập phiếu nào. Nếu lỡ tay lập hay ghi, báo ngay mã phiếu.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
