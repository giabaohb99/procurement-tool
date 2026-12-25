# Phiếu kiểm tay: quản theo lô

Bản 0.2, 25/12/2026, Agent 6 viết theo [plan.md](plan.md) bản 0.3. **CHƯA chạy: tính năng chưa lập trình.** Chạy khi đợt 2 và đợt 3 đã lên dev.

## Mục đích

Hàng chưa kiểm không bị đem dùng, lô không đạt thì cả lô ra khỏi *Dùng được* đúng một lần, và mọi màn ghi cùng một số.

## Trước khi chạy

- Đọc [luật chung phiếu kiểm](../../kiem-thu/00-luat-chung-phieu-kiem.md). Không dùng dữ liệu để dành cho buổi demo ghi ở [phiếu tổng](../../kiem-thu/261225-phieu-kiem-kho-00-tong.md) mục 3.
- Điều phối chuẩn bị, người chạy không tự làm:

| Cần | Chi tiết |
|---|---|
| Một mã nguyên liệu riêng cho lượt này | Đơn vị Kg, bật *Theo dõi lô*, chưa có tồn. Dưới đây gọi là **mã M** |
| Một đơn mua mã M còn chờ giao từ 1.000 Kg, có giá | Để nhận hàng ở L1, L3, L4 |
| Hai kho | **Kho A** có ngăn *Lỗi*; **Kho B** chưa có ngăn *Lỗi* |
| Bốn tài khoản, mỗi tài khoản một trình duyệt đã đăng nhập sẵn | Thủ kho (cả hai kho), Lab, Quản lý sản xuất 1, Quản lý sản xuất 2 |
| Kho còn ngăn *Chờ kiểm* cũ | Đã gộp |

Số lô của lượt này bắt đầu bằng **KT-**. Chạy đúng thứ tự, vì bài sau dùng hàng của bài trước.

## Các bài

| # | Ai | Làm gì | Phải thấy gì |
|---|---|---|---|
| L0 | Quản lý sản xuất 2 | Mở KB16, *Tính đến ngày* = **hôm qua**, chép lại dòng Kho A | Có đủ bốn số Dùng được, Chờ kiểm, Lỗi, Chờ hủy để so ở L14 |
| L1 | Thủ kho | Hộp *Ghi lần nhận*, ngày nhận **hôm qua**: 500 Kg mã M vào Kho A, lô KT-01 300 Kg để nguyên *Chờ kiểm*, lô KT-02 200 Kg đổi thành *Dùng được* | Màn kho A, Kho tổng, tab Tồn kho của mã: Dùng được **200**, Chờ kiểm **300**, Lỗi 0, tổng **500**. Lab và Quản lý sản xuất có **một** chuông, nêu KT-01, không nêu KT-02 |
| L2 | Thủ kho | Lập phiếu nhập nháp 50 Kg, gõ lô mới KT-03, chọn *Dùng được*, Lưu rồi **Xóa nháp**. Lập phiếu nhập khác 50 Kg cũng lô KT-03, để *Chờ kiểm*, xác nhận | KT-03 là **Chờ kiểm**: lựa chọn của nháp đã xóa không dính lại. Chờ kiểm 350, tổng 550 |
| L3 | Thủ kho | Ghi lần nhận hôm nay, thêm 100 Kg vào lô KT-01 | Ô *Trạng thái lô* không cho chọn, câu báo hàng nhận thêm cũng chờ kiểm. Chờ kiểm **450**, tổng **650** |
| L4 | Thủ kho | Ghi lần nhận 10 Kg không gõ số lô | Có nhắc 10 Kg sẽ tính là dùng được; vẫn ghi được. Dùng được **210**, tổng **660** |
| L5 | Thủ kho | Phiếu xuất cho sản xuất 150 Kg, không chọn lô | Máy lấy KT-02, không lấy KT-01, KT-03. **Không** xác nhận, xóa nháp |
| L6 | Thủ kho | Phiếu xuất cho sản xuất 300 Kg, không chọn lô | Bị chặn vì thiếu 90 Kg; câu báo có nói còn **450** Kg ở lô chờ kiểm. Xóa nháp |
| L7 | Thủ kho | Phiếu xuất mẫu thử 5 Kg, tự chọn KT-01, xác nhận | Hộp chọn lô xếp KT-01 cuối, có nhãn *Chờ kiểm*. Có cảnh báo, đọc rồi xác nhận được. Chờ kiểm **445** |
| L7b | Thủ kho | Phiếu *Đổi lô, gộp lô* 10 Kg: (a) từ KT-01 sang KT-02; (b) sửa thành từ KT-01 sang số lô mới KT-04, chỉ **xem trước** | (a) bị chặn, câu báo nói KT-01 đang chờ kiểm. (b) xem trước ghi KT-04 sẽ chờ kiểm. Xóa nháp, số không đổi |
| L8 | Thủ kho | Chuyển 100 Kg lô KT-01 từ Kho A sang Kho B, nhận đủ | Có cảnh báo lô chờ kiểm. Lúc đang đi, 100 Kg **không** được tính là *đang tới* ở KB06. Tới nơi: Kho A chờ kiểm 345, Kho B chờ kiểm 100 |
| L9 | Lab | Mở chuông, vào *Chi tiết lô* KT-01. Ghi *Kết quả kiểm nghiệm*, đính một tệp | Ô số lô, ngày, nơi làm ra chỉ để đọc; không có nút *Đạt*, *Không đạt*; không thấy cột tiền ở KB05. Quản lý sản xuất có chuông |
| L10 | Quản lý sản xuất 1 | Mở KT-03, bấm **Đạt** | Không phiếu nào được lập. Kho A: chờ kiểm **295**, dùng được **260** |
| L11 | Quản lý sản xuất 1 | Mở KT-01, bấm *Không đạt*, **dừng ở hộp xem trước** | Hộp ghi: còn 395 Kg (Kho A 295, Kho B 100), **đã xuất 5** kèm số phiếu mẫu thử, Kho B chưa có ngăn *Lỗi*. Để trống lý do thì không bấm được |
| L12 | Quản lý sản xuất 1 và 2 | Cả hai mở sẵn hộp *Không đạt* của KT-01, gõ lý do, bấm **cùng lúc** | Đúng **một** phiếu *Phát hiện lỗi* 295 Kg ở Kho A, không nháp nào. Kho A lỗi **295**. Kho B: 100 Kg ở cột *Lỗi* dù chưa đổi ngăn, hộp ghi lý do và có nút *Chuyển phần còn lại*. Thủ kho có chuông |
| L13 | Bất kỳ | So số của mã M | Kho tổng, màn hai kho, màn tra cứu, tab Tồn kho của mã: Dùng được **260**, Chờ kiểm **0**, Lỗi **395**, tổng **655**. KB15 có đủ 395 (Kho A 295, Kho B 100). KB05 bật *Gồm hàng không lô* cộng ra 655. Phiếu *Phát hiện lỗi* có phiên duyệt và dòng lịch sử như phiếu lập tay |
| L14 | Quản lý sản xuất 2 | Mở lại KB16, *Tính đến ngày* = **hôm qua**, so dòng Kho A với số chép ở L0 | Dùng được tăng đúng 200 Kg nhân giá đơn mua, Lỗi tăng đúng 300 Kg nhân giá, Chờ kiểm không đổi, **không cột nào âm**. Dưới bảng có câu nói trạng thái lô lấy theo hôm nay |
| L15 | Thủ kho | Hủy lần nhận 300 Kg của KT-01 (bài L1) | Bị chặn, câu báo kể đúng số phiếu *Phát hiện lỗi* ở L12 |
| L16 | Quản lý sản xuất 1 | Mở KT-01, bấm *Kiểm lại đạt*. Rồi thử **Hủy** phiếu *Phát hiện lỗi* do mình bấm | Lô thành *Dùng được*; 295 Kg ở Kho A **vẫn ở** ngăn *Lỗi*, 100 Kg ở Kho B về *Dùng được*. Hủy thì bị từ chối, câu báo người hủy phải khác người lập |
| L17 | Quản lý sản xuất 1 | Từ hộp đó lập *Xử lý xong* 200 Kg ở Kho A | Kho A: dùng được **460**, lỗi **95** |
| L18 | Thủ kho | KB02, ô *Số lô* = KT-01; hoặc nút *Xem mọi phiếu của lô* | Đủ phiếu nhận 300, 100; xuất 5; chuyển đi và đến 100; chuyển lỗi 295; xử lý xong 200. Cộng tay ra **395** còn trong kho |

Số cuối lượt của mã M: Kho A dùng được 460, lỗi 95; Kho B dùng được 100; tổng **655**.

## Trả về

Theo mẫu ở luật chung: từng bài Đạt / Không đạt / Chưa chạy, số thấy được, ảnh chỗ sai, mã mọi phiếu đã lập. Không tự hủy phiếu.
