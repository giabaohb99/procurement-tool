# Phiếu kiểm Kho 1: Nhận hàng theo ĐMH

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
- **Nút ghi được bấm ở phiếu này:** **Xác nhận** trong hộp *Ghi lần nhận* ở dòng N10 và **Sửa số nhận** ở dòng N11, cả hai chỉ trên mã **CHT0117** của **DEMO-DMH-QC00**. Mọi dòng khác không ghi.

## Mục đích

Thủ kho tìm đúng đơn đang chờ, ghi được số thực nhận, và sửa được khi đếm sai. Đường: Kho › Nhận hàng theo ĐMH.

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
| N1 | Ô *Tìm số ĐMH, mã MISA, nhà cung cấp, mã hàng…*: gõ *DEMO-DMH-QC00* | Đúng một dòng; Kho nhận *Dego Cần Thơ*, Tiến độ nhận *Nhận một phần*. Đổi sang gõ *CHT0117*: danh sách có cả QC00 và QC01 |
| N2 | Gõ *DEMO-DMH*, lần lượt chọn ô *Tiến độ nhận*: Chờ nhận, Nhận một phần, Chưa nhận đủ, Đã nhận đủ, Lệch sổ kho. Ghi số dòng từng lần | *Chờ nhận* có đủ TM02, NM01, NM02, QC01. *Nhận một phần* có TM01, QC00, NM03. Số dòng *Chưa nhận đủ* bằng tổng hai lần trên. *Đã nhận đủ* không có đơn nào trong bảy đơn này. Thiếu một trong bốn đơn đầu ở *Chờ nhận*: **báo Điều phối ngay**, đơn để dành đã bị đụng |
| N3 | Xóa ô tìm. Ô *Hẹn giao*: Hẹn hôm nay, Hẹn tuần này, Quá hẹn, rồi Chọn khoảng ngày… 01/12/2026 đến 10/12/2026 | Ô này lọc theo **từng lần giao chưa nhận đủ**, nên cột *Hẹn giao gần nhất* có thể ghi ngày khác khoảng đã chọn. Mỗi lần mở ba đơn đầu: đơn nào cũng có ít nhất một lần giao chưa nhận đủ, ngày hẹn nằm trong khoảng (*Quá hẹn*: trước hôm nay). Không dòng nào *Đã nhận đủ*. Nếu cột ghi ngày ngoài khoảng làm người xem khó hiểu thì ghi vào mục Trả về số 4 |
| N4 | Lần lượt chọn một giá trị ở *Kho nhận*, *Công ty*, *Thương hiệu*, mỗi lần một ô rồi trả về *Tất cả* | Kho nhận, Công ty: mười dòng đầu có cột tương ứng đúng giá trị. Thương hiệu: mở một đơn, có ít nhất một mã thuộc thương hiệu đó. Trả về *Tất cả* thì số dòng về như trước khi lọc |
| N5 | Bấm tiêu đề cột *Ngày đặt* hai lần, rồi *Hẹn giao gần nhất* hai lần; mỗi lần sang trang 2 | Ngày xếp tăng rồi giảm; dòng đầu trang 2 nối tiếp dòng cuối trang 1, không quay lại từ đầu |

## Một đơn

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| N6 | Mở DEMO-DMH-QC00 | Tiêu đề *Nhận hàng DEMO-DMH-QC00*. CPT0234: Đặt 20, Đã nhận 10, Còn lại 10 (Thùng). CHT0117: Đặt 2.000, Đã nhận 1.000, Còn lại 1.000 (Cái) |
| N7 | Khối CPT0234, xem dòng lần giao đã nhận | Có *Kho thực nhập 1.995 Cái, thiếu 5* và số phiếu PN00063; bấm số phiếu thì mở đúng phiếu, Quay lại về đúng đơn này |
| N8 | Đọc tên các nút ở lần nhận đã ghi. **CHỈ NHÌN, KHÔNG BẤM** | Có *Sửa số nhận*, *Hủy lần nhận*. Không có *Ghi vào sổ kho* hay *Thử ghi lại sổ kho* ở lần nhận đã có số phiếu |
| N9 | Khối CPT0234 › **Ghi lần nhận** (nút mở hộp). Đọc, rồi bấm **Đóng** | Hộp mở sẵn phần nhập theo quy cách, *Đơn vị đóng gói* khóa *Thùng*, Kho nhận *Dego Cần Thơ*. Đóng xong khối mã vẫn 20 / 10 / 10 |
| N10 | Trước hết mở Kho › Tồn kho, tìm CHT0117, ghi **A** (Dego Cần Thơ) và **L** (Kho Lab Dego). Quay lại QC00, khối CHT0117 › **Ghi lần nhận**: Kho nhận *Dego Cần Thơ*, Dùng được, Số lượng **500**, kết quả **Đạt**, có ô ghi chú thì gõ *[DEMO] kiểm toàn Kho*; bấm **Xác nhận** | Thông báo *Đã ghi lần nhận* kèm số PN; khối mã thành Đã nhận **1.500**, Còn lại **500**. Ghi số PN |
| N11 | Đúng lần nhận vừa ghi › **Sửa số nhận**: số mới **480**, lý do *[DEMO] kiểm toàn Kho, đếm lại* ; bấm **Sửa số nhận** | Thông báo *Đã sửa số nhận, phiếu mới PN…*; Đã nhận **1.480**, Còn lại **520**; phiếu cũ trạng thái *Đã hủy*. Tồn CHT0117 ở Dego Cần Thơ bằng **A + 480** |
| N12 | Mở DEMO-DMH-NM03, khối NAP0029 › **Ghi lần nhận**: Số lượng 1.000; **Thêm lô**, gõ số lô *DEMO-K01*, số lượng 600. Đọc câu dưới bảng lô. Bấm **Đóng** | Câu báo còn **400** Cái chưa gán lô và máy ghi phần này thành hàng không lô. Đóng xong đơn vẫn Đã nhận 11.500, Còn lại 8.500 |

## Bề rộng

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| N13 | 1024: danh sách, đơn QC00, hộp Ghi lần nhận của CPT0234 (rồi **Đóng**) | Trang không kéo ngang được, chỉ bảng cuộn ngang trong khung. Nút Xác nhận và Đóng của hộp nhìn thấy mà không phải kéo ngang |
| N14 | 1440: như N13 | Đọc đủ các cột từ Số ĐMH tới Tiến độ nhận; không chữ nào đè lên nhau. Không màn nào có cột *Thao tác* ở danh sách đơn |

## Trả về

1. Bảng kết quả: mã dòng, **Đạt / Không đạt / Không kiểm được**, chữ và số thật đọc trên màn.
2. Mỗi dòng Không đạt: nguyên văn chữ trên màn, đường dẫn trang, ảnh; có lỗi gọi máy chủ thì ghi đường gọi, mã lỗi, giờ máy.
3. Ghi A, L, số PN lập ở N10 và số PN mới ở N11; phiếu 3 đến 6 dùng các số này.
4. Chỗ khó hiểu với người dùng dù chạy đúng: ghi riêng, không tính Không đạt.
