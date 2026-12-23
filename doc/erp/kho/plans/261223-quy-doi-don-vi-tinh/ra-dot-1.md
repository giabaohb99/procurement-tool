# RÀ ĐỘC LẬP: QUY ĐỔI ĐƠN VỊ ĐỢT 1 (39281c0ad)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (Agent 4 rà, không phải người viết mã) |
| Trạng thái | Nháp |
| Rà bản nào | 39281c0ad trên erp-v2; đối chiếu [plan.md](plan.md) bản 0.4 (mục 3, 5.1, 5.5, 5.6, 9 các dòng Đợt 1) và [ra-doc-lap.md](ra-doc-lap.md) (N1, N4, N7 phần Kg / Gram, N8 đến N13) |

**KẾT LUẬN: không có lỗi nặng. Hai lỗi vừa (V1, V2) nên sửa trước khi nạp dữ liệu thật, ba điểm nhỏ. Không chặn demo.**

- Mục 3 đã sửa đủ chỗ ra-doc-lap mục 1 liệt kê: số nhận luôn theo đơn vị dòng ở hộp Ghi lần nhận, phiếu tự sinh, giá, luật 12, sửa số nhận, ghi vào
  sổ kho, ô Theo ĐMH của phiếu kho, trạng thái lần giao, hẹn giao, lọc trễ hẹn, trợ lý, khóa đổi đơn vị vận chuyển (đã bỏ).
- Tiền, công nợ và trạng thái đơn không bị đổi sai ở các ca đã thử: Kiện, Chuyến, Kg với Gram, Lít với ML, giảm số nhận về 0 và giảm một phần.
- Màn Tồn kho tổng, trang mã hàng, KB06 và KB12 ra đúng ở các ca của bài kiểm. Chỉ đọc mã giao diện và chạy bài kiểm, chưa bấm trên dev (phần 2).

Đường dẫn dưới đây tính từ `backend/app/modules/`.

## 1. Lỗi vừa

### V1. Phiếu tự sinh lấy hệ số của phiếu nháp hoặc phiếu đã hủy

**Ca thử:**
- Mã tồn theo Cái. Có một phiếu nhập đã xác nhận, 1 Thùng = 24.
- Sau đó có người lập phiếu nháp gõ nhầm 1 Thùng = 36, chưa xác nhận.
- Đơn đặt theo Thùng. Thu mua gõ đã nhận 2 Thùng: kho cộng **72 Cái**, đúng ra 48.

**Nguyên nhân:**
- `stock/po_receipt_sync.py:403` (`previous_factor`) lấy dòng phiếu mới nhất có cùng đơn vị giao dịch, không xét trạng thái phiếu: nháp, đã hủy,
  phiếu hủy đều được tính.
- `stock_line_for` (dòng 448) dùng hàm này khi không có hệ số của chính lần giao.
- Trong khi đó *ĐMH đang về* đã lấy hệ số của phiếu nhập **đã xác nhận** gần nhất (`stock/incoming_split.py`, `stock_factors`). Cùng một mã, hai màn
  ra hai hệ số.

Ca gợi ý ở hộp Ghi lần nhận (`unit_plan`, `suggested_factor`) cũng đi qua hàm này, nhưng thủ kho còn nhìn thấy và sửa được. Phiếu tự sinh thì không
ai nhìn, số sai đi thẳng vào sổ kho.

**Đề nghị:** cho `previous_factor` dùng chung điều kiện với `stock_factors`: phiếu nhập đã xác nhận, `reverses_doc_id` trống, và dòng có đơn vị tồn
đúng là đơn vị tồn hiện nay của mã. Thêm bài kiểm theo ca trên.

### V2. Dòng đơn trống đơn vị

**Ca thử:** dòng đơn 100, cột đơn vị để trống, mã tồn theo Cái.

| Chỗ | Hiện nay |
|---|---|
| Hộp Ghi lần nhận | Hỏi *1 đơn vị = ? Cái*, câu báo ghi *Đơn vị ĐMH (trống)* |
| Ghi lần nhận không gửi hệ số | 400 |
| Trang mã hàng, Tồn kho tổng | *ĐMH đang về* 0, thêm dòng *100 (chưa ghi đơn vị) chưa quy đổi* |

- Hộp hỏi hệ số đã có từ trước. Phần *chưa quy đổi* thì mới: trước bản này 100 vẫn cộng vào *ĐMH đang về*.
- Có thể mã gửi kèm hệ số vẫn không ghi được, vì không có dòng đơn vị nào để làm đơn vị giao dịch. Chưa thử.
- Chưa kiểm dữ liệu thật có bao nhiêu dòng đơn để trống đơn vị.

**Đề nghị:** coi dòng trống đơn vị là theo đơn vị tồn của mã, như lần giao trống đơn vị vận chuyển đã được coi là theo đơn vị dòng. Sửa ở ba hàm cho
cùng một luật:

- `goods_receipt/receiving_service.py`: `unit_plan`
- `stock/incoming_split.py`: `stock_factors`
- `stock/po_receipt_sync.py`: `line_qty_in_po_unit`

Trước khi sửa, đếm số dòng trống đơn vị trên dev và prod để biết ca này có hay gặp không.

## 2. Điểm nhỏ

### N-a. Lần giao gửi theo Chuyến đã nhận một phần, phần còn lại đã có lần giao khác cùng đơn vị

**Ca thử:** dòng 300 Cái.

- Lần 1 gửi 1 Chuyến, đã nhận 100.
- Lần 2 gửi 200 Cái, chưa nhận.

Hiện nay cả hai lần giao ghi *còn thiếu 200*, lần 1 mang nhãn *Giao thiếu*. Hộp Ghi lần nhận chọn lần 1 cũng điền sẵn 200.

Đúng luật N12 đã chốt, nhưng lệch với cách chia ở plan mục 5.6: lần giao khác đơn vị chỉ nhận phần còn lại **sau khi trừ các lần giao tính được**.

**Đề nghị:** ở `purchase_order/base_service.py`, `open_delivery_qtys`, lấy phần còn lại của dòng trừ phần còn thiếu của các lần giao cùng đơn vị,
không âm. Sửa cả `_still_open_sql` cho cùng luật.

### N-b. MySQL coi *cai* và *Cái* là một, Python coi là hai

**Ca thử, chạy trên MySQL 8 thật:** dòng 300 Cái. Lần giao ghi đơn vị vận chuyển *cai* (gõ thiếu dấu), gửi 50, đã nhận 50, hẹn 3 ngày trước.

- Cột *Hẹn giao gần nhất* tính bằng Python: ghi ngày hẹn.
- Lọc *hẹn đến hôm qua* tính bằng SQL: không ra đơn này.
- Trên SQLite hai chỗ khớp nhau.

Nguyên nhân: `_still_open_sql` so bằng `lower(trim())` theo collation `utf8mb4_unicode_ci`, bỏ qua dấu. `is_shipped_in_line_unit` so bằng `casefold`,
giữ dấu. Chỉ xảy ra khi đơn vị vận chuyển gõ sai dấu.

**Đề nghị:** so bằng collation nhị phân ở phía SQL, ví dụ `collate("utf8mb4_bin")` khi chạy MySQL. Hoặc chuẩn hóa `ship_unit` theo tên trong danh mục
lúc Thu mua lưu đơn.

### N-c. Hệ số đang về không xét đơn vị tồn của dòng phiếu

`stock_factors` lấy dòng phiếu nhập gần nhất theo mã và đơn vị giao dịch, nhưng không lọc `unit_id` bằng đơn vị tồn hiện nay của mã. Mã đổi đơn
vị tồn sau khi đã có phiếu thì hệ số cũ bị dùng lại. Gộp vào phần sửa V1.

### Ghi nhận, không cần sửa

- Script dò `scripts/list_receipts_in_ship_unit.py` chỉ bắt phiếu có đơn vị giao dịch trùng đơn vị vận chuyển **hiện nay** của lần giao. Từ bản này Thu
  mua đổi được đơn vị vận chuyển sau khi đã nhận, nên lần dò sau có thể sót. Điều phối đã chạy trên dev ngay sau khi lên bản và ra 0 phiếu, 0 mã. Không
  cần chạy lại.
- Bài `test_script_do_du_lieu_chi_doc` tìm script theo `parents[2]`, nên chỉ chạy được khi thư mục `backend` nằm cạnh `test`. Gắn `backend` vào `/app`
  như các lệnh kiểm khác thì bài báo không thấy tệp. Không phải lỗi của mã chạy.

## 3. Bảy điểm người viết còn ngờ

| # | Điểm | Kết quả rà |
|---|---|---|
| 1 | Dọn dữ liệu dev | Điều phối chạy script trên dev: 0 phiếu, 0 mã. Không cần dọn |
| 2 | Hộp bản cũ | Đúng. Hộp cũ gửi 3 Kiện kèm hệ số 100 thì bị chặn, báo tải lại trang, không ghi gì. Hộp cũ gửi đúng hệ số 1.000 cho Kg thì ghi được. Có bài kiểm cả kho đã bật sổ và kho chưa bật sổ |
| 3 | Dòng đơn trống đơn vị | V2 |
| 4 | Nhãn Giao thiếu | N-a |
| 5 | Hệ số gợi ý tính cả nháp | Nặng hơn chỗ gợi ý: phiếu tự sinh cũng dùng (V1) |
| 6 | SQL hẹn giao mới chạy SQLite | Đã chạy cả tệp bài trên MySQL 8: đạt. Chỉ lệch khi đơn vị gõ sai dấu (N-b) |
| 7 | Các ca thiếu của ra-doc-lap đợt 1 | Có bài cho N1 (thiếu 1), N4, N7 (thiếu 7), N8 (thiếu 9), N9 (thiếu 11), N10, N11, N12, N13 |

## 4. Đã thử

- Tệp bài của người viết `test_quy_doi_don_vi_nhan_hang_cr810.py`: SQLite đạt hết. MySQL 8 tạm: đạt hết trừ bài script, hỏng vì cách gắn
  thư mục (mục 2).
- Bài dò của người rà (V1, V2, N-a, N-b, và sửa số nhận phiếu Kg vào Gram) chạy cả SQLite và MySQL, đã xóa sau khi ghi biên bản. Số ở
  mục 1, 2 là số in ra từ các bài đó. Ca sửa số nhận: 5 Kg sửa còn 4 Kg, kho còn 4.000 Gram, đúng.
- Bài máy chủ của Nhận hàng, đồng bộ đơn và sổ kho, giá kho theo ĐMH, báo cáo kho, trợ lý ghi lần nhận, hẹn giao, Kho tổng (29 tệp): 269 đạt, 1 hỏng là bài script nói ở mục 2.
- Giao diện: phân hệ Kho và phần lần giao của Thu mua 2.012 bài đạt; typecheck 0 lỗi.

## 5. Soát trên dev (b78b3de72)

Chỉ xem và mở hộp, không bấm Xác nhận trên đơn nào.

| Chỗ | Kết quả |
|---|---|
| Nhận hàng, lọc *Chưa nhận đủ* + *Quá hẹn* | 12 đơn. Đơn nào cũng có *Hẹn giao gần nhất* là ngày đã qua; có PO00346 |
| PO00346 (dòng THC0308 đặt 300 Cái, lần giao 1 ghi 3 Kiện, chưa nhận) | Bảng lần giao ghi *SL giao 3 Kiện*, *Đã nhận 0 Cái*. Hộp Ghi lần nhận: lần giao *còn thiếu 300 Cái*, ô *Số lượng (Cái)* điền sẵn 300, câu *Lần giao ghi 3 Kiện. Nhập số nhận theo Cái.*, không hỏi hệ số. Đúng plan 5.1 |
| Trang mã THC0308 | *ĐMH đang về* 300; bảng đơn mua ghi *Đặt 300 Cái*, *Còn về 300 Cái*. Mã chưa có đơn vị tồn nên hệ số 1, đúng luật |
| Kho tổng, tìm THC0308 | Cột *ĐMH đang về* 300, khớp trang mã. Trang đầu Kho tổng không có dòng nào *chưa quy đổi* |
| KB12 | Có cột ĐVT mới. 2 dòng *Chưa có phiếu nhập*: PO02398 và PO02401, cùng mã THC0004, Kho Lab Dego, đã nhận 500 và 4.099 Cái, chưa có phiếu nhập kho. Không có dòng *Số lượng khác* hay *Giá khác*, nên bản này không sinh lệch giả do đơn vị |

Hai dòng KB12 trên là dữ liệu thử của dev (nhận theo đơn nhưng chưa sinh phiếu). Chưa rõ có từ trước bản này hay không; không liên quan quy đổi vì
cùng đơn vị Cái.
