# 08. Lô, hạn dùng và số seri

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 21/12/2026 | NSU209 (Agent 5, A1 Điều phối giao) | Nháp. Đã sửa theo [biên bản rà](../kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md) (mục 12). Chờ chủ dự án duyệt rồi mới lập trình | bao-CR-810 |

Tệp này là **thiết kế, chưa lập trình**. Đợt **L1 (lô và hạn dùng)** viết tới mức lập trình được. Đợt **L2 (số seri)** chỉ là
phác thảo, **để sau** (mục 10). Tệp đi cùng các tài liệu sau:
- [01 cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md): mục 4.3 bảng lô; luật 6, 7, 10, 14;
- [05 màn hình](05-man-hinh.md);
- [06 thiết kế phần mềm](06-thiet-ke-phan-mem.md): quyền;
- [07 dữ liệu ban đầu](07-du-lieu-ban-dau-va-trien-khai.md);
- [kế hoạch](../plans/261221-lo-han-dung-so-seri/plan.md).

Từ ngữ theo [00](00-giai-thich-tu-ngu.md) (*ngăn*, *tình trạng hàng*). Mã hàng, nhà cung cấp, đơn giá trong tệp đều là số ví dụ.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng: đã có gì, thiếu gì](#2-hiện-trạng-đã-có-gì-thiếu-gì)
3. [Người dùng làm gì](#3-người-dùng-làm-gì)
4. [Khai ở mã hàng](#4-khai-ở-mã-hàng)
5. [Máy đặt lô khi trống số lô](#5-máy-đặt-lô-khi-trống-số-lô)
6. [Máy chọn lô khi xuất](#6-máy-chọn-lô-khi-xuất)
7. [Nhận hàng ĐMH nhiều lô](#7-nhận-hàng-đmh-nhiều-lô)
8. [Luật, dữ liệu, đường API, quyền](#8-luật-dữ-liệu-đường-api-quyền)
9. [Chỗ đụng trong mã nguồn và bài kiểm viết trước](#9-chỗ-đụng-trong-mã-nguồn-và-bài-kiểm-viết-trước)
10. [Đợt L2 số seri: phác thảo, để sau](#10-đợt-l2-số-seri-phác-thảo-để-sau)
11. [Để sau, điểm tự quyết, câu chưa chốt](#11-để-sau-điểm-tự-quyết-câu-chưa-chốt)
12. [Thay đổi](#12-thay-đổi)

## 1. Mục đích

Chủ dự án đã chốt: lô, hạn dùng và số seri là phần làm **đầu tiên** trong nhóm chức năng Kho còn thiếu. Đợt L1 làm xong thì:

1. Thủ kho nhận nguyên liệu, thành phẩm có lô **gõ được số lô, ngày sản xuất, hạn dùng ngay lúc nhận**. Mã hàng có khai số ngày
   hạn dùng thì hạn dùng tự điền (biên bản nghiệm thu NT-59).
2. Cùng một mã nhập hai lô giá khác nhau thì **mỗi lô giữ giá riêng** (NT-60). Báo cáo KB05 *Tồn theo lô và hạn dùng* có số thật
   (NT-72).
3. Khi xuất, máy **chọn lô hết hạn trước** để hàng cũ đi trước; người lập phiếu đổi được.
4. Hàng **không quản lô** (vật tư bao bì, phần lớn mã hiện nay) **không bị hỏi thêm ô nào**.

Đợt L2 (để sau) thêm: hàng có số seri tra được đang ở kho nào, đã xuất cho ai.

## 2. Hiện trạng: đã có gì, thiếu gì

| Phần | Đã có (erp-v2 ngày 21/12/2026) | Thiếu |
|---|---|---|
| Bảng lô | `tab_stock_lot` (`stock/model.py:57-76`): mã hàng, số lô, nơi làm ra lô (`supplier_id`), ngày sản xuất, hạn dùng, số CAS, ghi chú Lab, cờ *dùng được*. Khóa không trùng gồm mã, số lô, nơi làm ra | Không có đường API hay màn nào **tạo** lô |
| Sổ và dòng tồn | `lot_id` có trên dòng phiếu, sổ cái và dòng tồn. Dòng chuyển có `to_lot_id`. Khóa dòng tồn có `lot_key`, nên **giá bình quân đã tách theo lô**. Đi đường, kiểm kê, phiếu hủy đã chép lô | Ô Lô trên dòng phiếu chỉ đọc |
| Cờ ở mã hàng | `Product.track_lot`, `shelf_life_days`. `/api/products` và `StockProductOption` (`stock-catalog-api.ts:32`) đã trả hai cờ này | Màn sản phẩm v2 chỉ hiện, chưa sửa được. Phần Kho chưa dùng hai cờ |
| Luật | Luật 6 chặn lô không thuộc mã. Luật 10 cho đổi lô khi chuyển theo loại *Đổi lô, gộp lô* (`DOI_LO`). Luật 14 cảnh báo xuất lô quá hạn | Chưa có luật nào dùng cờ `track_lot` |
| Nhận hàng ĐMH | `ReceiptIn`, `record_receipt`. Một lần nhận là một phiếu một dòng | Chưa có ô lô. Ba chỗ của màn giả định một phiếu một dòng (mục 7) |
| Nạp tồn đầu kỳ | Mẫu B ở tệp 07 có cột số lô, ngày sản xuất, hạn dùng | `OpeningRow` không có cột lô (`opening_import.py:39-47`) |
| Báo cáo | KB05 (`report_service.build_lots`) | Nối trong với lô, nên tồn **không lô** của mã đã bật cờ không hiện |

DB local hiện có 0 mã bật `track_lot`, 0 mã có `shelf_life_days`, 0 lô, và 14 dòng tồn đều không lô.

## 3. Người dùng làm gì

Ví dụ xuyên suốt (số giả):

| Mã | Mô tả | Cờ |
|---|---|---|
| NL0001 | Bột nguyên liệu, đơn vị kg | *Quản lý lô* bật, *Số ngày hạn dùng* 730 |
| TP0001 | Chai thành phẩm 500 ml | *Quản lý lô* bật, chưa khai số ngày hạn dùng (hạn in trên nhãn từng lô) |
| VT0001 | Thùng carton | Không bật gì |

### 3.1 Nhận hàng theo ĐMH

Thủ kho mở *Nhận hàng theo ĐMH*, bấm dòng NL0001; hộp *Ghi lần nhận* mở như hiện nay. NL0001 quản lô nên hộp có thêm khối **Lô**
ngay dưới ô số lượng:

| Ô | Thủ kho gõ | Máy làm |
|---|---|---|
| Số lô | `A2612-07` (in trên bao) | Gõ tới đâu gợi ý lô đã có của mã này tới đó. Chọn lô cũ thì điền sẵn hai ngày |
| Ngày sản xuất | 05/12/2026 | |
| Hạn dùng | để trống | Tự điền **05/12/2028** (05/12/2026 + 730 ngày). Dòng nhỏ dưới ô: *tính từ ngày sản xuất + 730 ngày*. Sửa tay được |
| Số lượng của lô | 1.000 | Theo **đơn vị ĐMH** như ô số lượng. Mặc định bằng số lượng của lần nhận |

- **Không gõ ngày sản xuất:** máy **không đoán** hạn dùng. Ô hạn dùng để trống, dòng nhỏ ghi *Chưa có hạn dùng: gõ ngày sản xuất
  hoặc hạn in trên bao*. Tính từ ngày nhận sẽ cho hạn muộn hơn hạn thật, nên không làm.
- **Một lần nhận có hai lô:** xe giao 1.000 kg, trong đó 600 kg lô A2612-07 và 400 kg lô A2612-09.
  - Bấm *Thêm lô*, khối thứ hai hiện ra. Dưới hai khối ghi *Cộng 1.000 / 1.000 kg*.
  - Tổng các lô **không vượt** số lượng lần nhận.
  - Thiếu thì ghi *Còn 200 kg chưa có lô* và vẫn lưu được; phần thiếu vào lô máy đặt (mục 5).
- **Nhà sản xuất không in số lô:** để trống. Máy đặt **lô theo ngày nhận** `L261221` (mục 5) và ghi dòng nhỏ dưới ô Lô:
  *Máy đặt L261221; sửa ở KB05*. Đây là **ghi chú**, không phải cảnh báo, nên không phải bấm *đã đọc*.
- **Mã không quản lô** (VT0001): hộp giữ nguyên như bây giờ.

Danh sách lần nhận vẫn là **một dòng mỗi lần nhận**, dưới số lượng ghi các lô (*600 lô A2612-07, 400 lô A2612-09*). Mỗi lần nhận có
một nút *Hủy* và một nút *Sửa số nhận*. Lần nhận có hai lô thì hộp *Sửa số nhận* có một ô số cho từng lô (mục 7).

Kết quả với NT-60:

| Lần nhận | Lô | Số | Đơn giá | Giá trị dòng tồn |
|---|---|---|---|---|
| Thứ nhất | A2612-07 | 100 kg | 2.000 | 200.000 |
| Thứ hai | A2612-09 | 100 kg | 2.300 | 230.000 |

Kho có hai dòng tồn, mỗi lô một giá. Xuất 30 kg lô A2612-07 thì giá vốn là 30 × 2.000 = 60.000, không phải giá bình quân 2.150.

### 3.2 Phiếu nhập tay (không theo ĐMH)

- Cột **Lô** trên dòng phiếu nhập (đang chỉ đọc) trở thành ô sửa được. Ô chỉ hiện khi phiếu có ít nhất một mã quản lô.
- Bấm ô mở hộp nhỏ ba ô như 3.1. Gõ số lô mới thì máy tạo lô ngay (mục 8.3, tìm hoặc tạo); để trống thì máy đặt lô lúc xác nhận
  (mục 5).
- Nơi làm ra lô lấy từ ô đối tác của phiếu nếu có.
- Dòng của mã không quản lô thì ô Lô để trống, không bấm được.

### 3.3 Phiếu xuất, phiếu chuyển

Thủ kho chọn mã TP0001, gõ 250 chai. Ngăn đi đang có các dòng tồn sau:

| Lô | Hạn dùng | Còn | Máy chọn |
|---|---|---|---|
| (không lô, tồn cũ trước khi bật cờ) | | 40 | 40 |
| B0910 | 10/01/2027 (còn 20 ngày) | 120 | 120 |
| B1015 | 15/06/2027 | 300 | 90 |
| B1120 | 20/11/2027 | 300 | 0 |

Bấm **Lưu** khi chưa chọn lô: máy **tách dòng** theo thứ tự ở mục 6. Phiếu còn ba dòng 40 + 120 + 90, ô Lô của từng dòng ghi nhãn
*máy chọn*. Đổi lô: bấm ô Lô của dòng, hộp chọn liệt kê các dòng tồn còn hàng theo cùng thứ tự đó, mỗi dòng gồm số lô, hạn dùng,
còn bao nhiêu ngày, số còn. Lô hết hạn nằm cuối, chữ đỏ.

- Chọn lô đã hết hạn: vẫn lưu và xác nhận được, kèm cảnh báo *Lô B0910 của mã TP0001 đã quá hạn dùng* (luật 14 đang có).
- **Phiếu chuyển thường không đổi lô**: ô *Lô nhận* điền bằng lô đi. Chỉ phiếu chuyển loại **Đổi lô, gộp lô** mới đổi lô. Loại
  này dùng để gán lô cho tồn cũ, gộp hai lô, hay đổi lô máy đặt sang số thật đã có. Giá trị giữ nguyên, không sinh giá 0.
- Người lập không có quyền xem tồn (`stock.read`): hộp chọn lô chỉ hiện số lô và hạn dùng, không hiện số còn. Việc máy tách dòng
  vẫn để lộ số còn của từng lô; xem mục 6, giới hạn đã biết.

### 3.4 Kiểm kê

- Màn đếm có cột Lô khi mã quản lô; mỗi lô một dòng *số sổ / số đếm* (`count_service` đã đếm theo lô).
- Đếm thấy lô lạ chưa có trên sổ: bấm *Thêm dòng*, chọn hoặc gõ lô như 3.2. Số sổ là 0, chênh lệch là số đếm.
- Đơn giá dòng lô lạ: máy điền sẵn **giá bình quân của mã ở các lô khác cùng ngăn**; người có `stock_value.read` thấy và sửa được.
  Như vậy dòng tồn lô mới không mang giá trị 0.

### 3.5 Xem và sửa lô: dùng KB05

Không thêm mục menu. KB05 *Tồn theo lô và hạn dùng* đã là danh sách lô còn hàng, có lọc sắp hết hạn. Thêm:

| Thêm | Nội dung |
|---|---|
| Ba lọc | *Chưa có hạn dùng*, *Lô máy đặt*, *Chưa có lô* |
| Dòng *Chưa có lô* | Tồn không lô của mã đã bật cờ hiện thành dòng riêng (nối ngoài) |
| Bấm dòng | Mở **chi tiết lô**: sửa số lô, ngày sản xuất, hạn dùng, nơi làm ra, ghi chú Lab, bật tắt *Dùng được*. Mỗi lần sửa ghi nhật ký thao tác |

Đổi số lô máy đặt `L261221` thành `A2612-07` mà lô đó đã có (cùng mã, cùng nơi làm ra) thì máy báo *Lô A2612-07 đã có; gộp bằng
phiếu Đổi lô, gộp lô*, kèm nút mở phiếu chuyển điền sẵn.

### 3.6 Nạp tồn đầu kỳ

Script đọc ba cột số lô, ngày sản xuất, hạn dùng của mẫu B. Mã quản lô mà dòng trống lô thì nạp vào lô máy đặt `L<ngày chốt>`.

**Bật cờ *Quản lý lô* trước khi nạp**: nạp trước rồi mới bật thì mọi tồn cũ là tồn không lô.

## 4. Khai ở mã hàng

Cờ đặt theo **từng mã**, không theo phân loại. Khai ở màn sản phẩm, khối *Kho*. Người có quyền sửa sản phẩm bật tắt được.

| Cờ | Cột | Có chưa | Nghĩa |
|---|---|---|---|
| Quản lý lô | `track_lot` | Có | Dòng nhập trống lô thì máy đặt lô (mục 5). Xuất thì máy chọn lô hết hạn trước (mục 6) |
| Số ngày hạn dùng | `shelf_life_days` | Có | Hạn dùng = ngày sản xuất + số ngày. Không có ngày sản xuất thì để trống, không đoán |
| Quản lý số seri | `track_serial` | Thêm ở đợt L2 | Mục 10 |

- Không thêm cờ *quản hạn dùng* riêng: hạn dùng gắn với lô. Gõ số ngày hạn dùng mà *Quản lý lô* tắt thì màn nhắc *Hạn dùng chỉ ghi
  được khi bật Quản lý lô*. Chỉ nhắc, không chặn.
- **Bật cờ khi mã đã có tồn không lô:** không chặn. Tồn cũ vẫn là dòng không lô; máy xuất dòng này **trước** (mục 6). KB05 hiện
  dòng *Chưa có lô*. Gán lô bằng phiếu chuyển *Đổi lô, gộp lô*.
- **Tắt cờ khi đang có tồn theo lô:** không chặn. Máy vẫn chọn lô khi xuất, vì việc chọn lô xét dòng tồn, không xét cờ (mục 6).
  Dòng nhập mới thì không hỏi lô nữa.

## 5. Máy đặt lô khi trống số lô

| | |
|---|---|
| **Áp cho** | Dòng nhập trống lô của mã đang bật `track_lot`, chỉ trong bốn chỗ: phiếu nhập gõ tay, dòng điều chỉnh tăng gõ tay, phiếu lập từ màn Nhận hàng ĐMH, nạp tồn đầu kỳ |
| **Không áp cho** | Bên nhận của phiếu chuyển (lô đi theo hàng), dòng đếm, dòng nhận chuyến, phiếu hủy, phiếu tự sinh (`is_auto`, gồm phiếu mã 3 từ phần chênh ĐMH). Dòng phiếu mã 3 trống lô thì để là tồn không lô; KB05 hiện dòng *Chưa có lô* |
| **Số lô** | `L` + ngày của phiếu dạng `yyMMdd`, ví dụ `L261221`; nơi làm ra là đối tác của phiếu. Cùng ngày, cùng nơi làm ra thì vào chung một lô (đúng khóa không trùng) |
| **Lúc nào** | **Lúc xác nhận**, trong `_post_once` (mục 9), không lúc lưu nháp. Nháp bị xóa hay đổi ngày không để lại lô rác |
| **Cột lô** | `is_auto_no = true` |
| **Báo người dùng** | Ghi chú dưới ô Lô, **không** phải `Issue` mức cảnh báo, nên phiếu nhập tay không phải bấm *đã đọc*. Xem trước ghi *Máy sẽ đặt lô L261221* |
| **Hai phiếu cùng tạo một lô** | Chèn lô trùng khóa gặp `IntegrityError`: lùi cả giao dịch rồi `_Retry`. Lần chạy lại đọc thấy lô vừa có |

## 6. Máy chọn lô khi xuất

Mục này **đổi luật đã chốt ở tệp 01 mục 4.3**. Luật cũ: *Phiếu xuất sinh từ đơn: hệ thống không tự chọn lô; người phụ trách
chọn*. Xem câu mới ở mục 11.2, điểm 2.

| | |
|---|---|
| **Hàm** | `fill_lots_by_expiry(db, doc)` mới, trong tệp mới `stock/lot_service.py` |
| **Gọi ở đâu** | **Cuối** `create_doc` và `update_doc` (`stock/doc_service.py`): sau `apply_reason_bins`, `route_via_transit`, `apply_sub_conditions`, `apply_transfer_kind`, trước `_refresh_counts`. Đặt sau các hàm đó vì lúc này kho của phiếu đã là **ngăn đi** và tình trạng hàng đã đúng; gọi trong `_sync_lines` thì kho còn là kho vật lý và hỏi tồn theo lô ra 0 |
| **Loại phiếu** | Phiếu nháp loại xuất, chuyển; dòng giảm tồn gõ tay của phiếu điều chỉnh (`qty < 0`, không phải dòng đếm) |
| **Dòng được xét** | `lot_id` trống **và** `lot_source = 0` (chưa ai chọn) |
| **Không xét** | Phiếu `is_auto`. Phiếu lập từ đường nhận chuyến (`from_receive`). Dòng đếm (`counted_qty` có số). Dòng đã có lô, hoặc người đã chọn *không lô* (`lot_source = 1`). Dòng có `ref_line_id` (trả nhà cung cấp): lấy lô của dòng gốc, không tách |
| **Điều kiện tách** | Đúng khóa dòng tồn của dòng (công ty, ngăn đi, mã, thương hiệu, tình trạng hàng, chủ hàng) có **ít nhất một dòng tồn theo lô còn hàng**. Không xét cờ `track_lot` |
| **Thứ tự** | 1) Dòng tồn **không lô** (hàng cũ nhất). 2) Lô có hạn dùng, hạn gần trước. 3) Lô không có hạn, theo `created_at` của lô. 4) `lot_id` nhỏ trước |
| **Chia số** | Lần lượt lấy hết số còn của từng dòng tồn tới khi đủ. Không đủ thì phần thiếu cộng vào dòng tách cuối; luật 7 *Không đủ tồn* báo thiếu ở lô đó |
| **Dòng tách** | Dòng đầu giữ `id`, `line_no` cũ; dòng mới chèn ngay sau, các dòng phía sau đánh số lại. Mọi dòng tách có `lot_source = 2` |
| **Đơn vị giao dịch** | Dòng có `entry_unit_id` mà tách ra nhiều dòng: **bỏ đơn vị giao dịch**, ghi theo đơn vị tồn (`entry_unit_id`, `entry_qty` trống, `entry_factor = 1`), ghi chú dòng *đã đổi sang đơn vị tồn khi tách lô*. Lý do: chia `entry_qty` theo tỷ lệ cho số lẻ vô hạn |
| **Ô khác** | `qty_requested` chia theo cùng tỷ lệ như `qty`. `sale_amount` chia theo tỷ lệ, làm tròn đồng, dòng cuối nhận phần dư. `reservation_id`, `note`, giá bán giữ ở mọi dòng. Tệp đính kèm theo dòng ở lại dòng đầu |
| **Lưu lại** | Dòng `lot_source = 1` hay `2` không tách lại. Giao diện đặt về `lot_source = 0`, `lot_id` trống khi người dùng đổi mã, số lượng, thương hiệu hay tình trạng của dòng máy chọn. Máy chủ làm tương tự cho mọi dòng `lot_source = 2` khi kho của phiếu đổi |
| **Lúc xác nhận** | Không chọn lại dưới khóa. Dòng `lot_source = 2` thiếu tồn thì luật 7 chặn, câu báo thêm *Lô do máy chọn đã hết hàng; bấm Lưu để máy chọn lại* |

**Giới hạn đã biết.** Tách dòng làm lộ số còn của từng lô cho người không có `stock.read`. Ví dụ: dòng 120 cho biết lô B0910 còn
đúng 120. Chấp nhận như vậy.

Phương án nhỏ hơn, nếu chủ dự án muốn giữ luật cũ: máy chủ không tách; hộp chọn lô điền sẵn theo hạn gần trước, người lập bấm
Lưu là đồng ý.

## 7. Nhận hàng ĐMH nhiều lô

Giữ **một lần nhận = một phiếu**. Phiếu có một dòng mỗi lô, mọi dòng cùng `source_line_id` (lần giao).

| Chỗ | Hiện nay | Sửa |
|---|---|---|
| `ReceiptIn` (`goods_receipt/receiving_schema.py`) | Không có lô | Thêm `lots: list[ReceiptLotIn]`, tối đa 50. Mỗi lô gồm `lot_no` (`max_length=50`), `mfg_date`, `exp_date`, `qty` (đơn vị ĐMH, > 0). Tổng các `qty` không vượt `qty` của lần nhận. Danh sách trống là một lô máy đặt |
| `record_receipt` (`receiving_service.py:565`) | Bước 1 commit lần giao, bước 2 lập phiếu nháp, bước 3 xác nhận | Thêm **bước 1b** giữa bước 1 và bước 2: `lot_service.ensure_lots(db, product, supplier_id, lots)` trong một giao dịch ngắn riêng (chi tiết dưới bảng). Lô thừa khi bước sau hỏng thì không hại: ô gợi ý không hiện (mục 8.3) |
| `_create_receipt_doc` | Một dòng | Một dòng cho mỗi lô có số, `lot_source = 1`; thêm một dòng trống lô cho phần còn lại (mục 5 đặt lô lúc xác nhận). Mỗi dòng mang `entry_qty` của lô, cùng `entry_factor` khi hai đơn vị khác nhau (`receiving_service.py:712-717`) |
| `summarize_deliveries` (`stock/po_receipt_sync.py:892-903`) | Duyệt từng cặp (dòng, phiếu), `count += 1` mỗi dòng | **Gom theo `doc_id`**: cộng số các dòng của một phiếu, đếm một lần nhận cho mỗi phiếu. Phần tử `receipts` có thêm `lots: [{lot_no, qty}]` |
| `correct_receipt` (`receiving_service.py:790`) | Chặn phiếu nhiều dòng (804). Dựng lại `ReceiptIn` không có lô (835) | Nhận phiếu nhiều dòng khi **mọi dòng cùng `source_line_id`**. Thêm tham số `lots: [{lot_id, qty}]`. Phiếu một lô thì chép lô cũ sang lần ghi mới. Phiếu nhiều lô mà không gửi `lots` thì báo *Lần nhận có nhiều lô: sửa số từng lô*. `ReceiptIn` mới mang đủ số lô, ngày sản xuất, hạn dùng của lô cũ |
| `serialize_detail` (`receiving_serializer.py:146-157`) | Danh sách trắng, không trả cờ lô | Thêm `track_lot`, `shelf_life_days` của mã |
| Hộp *Ghi lần nhận*, *Sửa số nhận* | | Khối Lô (3.1). Hộp sửa có một ô số cho từng lô |

`ensure_lots` làm theo thứ tự:
1. Chuẩn hóa số lô: cắt khoảng trắng hai đầu, so không phân biệt hoa thường.
2. Đọc lô đã có.
3. Chèn lô thiếu; hạn dùng trống thì tính từ ngày sản xuất + `shelf_life_days`.
4. Commit.
5. Gặp `IntegrityError` (hai thủ kho cùng tạo một lô): rollback, đọc lại, thử thêm một lần. Lần hai vẫn hỏng thì báo 409 *Lô vừa
   được người khác tạo, bấm Ghi lại*.

Cách này không cần savepoint, đúng luật đầu `posting_service.py`.

## 8. Luật, dữ liệu, đường API, quyền

### 8.1 Luật

Số luật nối tiếp tệp 01 (đã tới luật 40). `Issue.rule` là số nguyên.

| Số | Luật | Mức | Câu báo |
|---|---|---|---|
| 41 | Hạn dùng trước ngày sản xuất (lúc tạo, sửa lô) | Cảnh báo | *Hạn dùng 01/01/2026 trước ngày sản xuất 05/12/2026* |
| 42 | Nhập vào lô đã hết hạn (hạn dùng trước ngày phiếu) | Cảnh báo | *Lô A2612-07 đã hết hạn dùng ngày ...* |
| 14 | Xuất lô quá hạn hoặc lô không dùng được | Cảnh báo (đang có) | Giữ nguyên |
| 6 | Lô không thuộc mã | Chặn (đang có) | Giữ nguyên |
| 7 | Không đủ tồn | Chặn (đang có) | Dòng `lot_source = 2` thêm *Lô do máy chọn đã hết hàng; bấm Lưu để máy chọn lại* |

Máy đặt lô (mục 5) và máy chọn lô (mục 6) là cách làm, không phải luật kiểm, nên không có số.

### 8.2 Dữ liệu

Chỉ **thêm** cột, không sửa dữ liệu đang có. Trạng thái dùng `SMALLINT` + enum ở `app/core/stock_codes.py`. Mọi thay đổi khai
trong `core/all_models.py` (module `stock` đã nạp).

| Bảng | Cột mới | Kiểu | Ghi chú |
|---|---|---|---|
| `tab_stock_lot` | `is_auto_no` | Boolean, mặc định `false` | Lô máy đặt. KB05 lọc được |
| `tab_stock_doc_line` | `lot_source` | SMALLINT, mặc định 0, enum `LotSource` | 0 chưa chọn · 1 người chọn (kể cả chọn *không lô*) · 2 máy chọn |

Lô không có `company_id`: một lô dùng chung mọi pháp nhân. Quyền sửa lô xử lý ở 8.4.

### 8.3 Đường API

| Đường | Việc |
|---|---|
| `GET /api/stock/lots?product_id&q` | Gợi ý số lô, **không có số tồn**. Chỉ trả lô đã có dòng sổ, hoặc lô do chính người gọi tạo. Lô gõ nhầm của người khác không hiện. Xếp hạn gần trước |
| `POST /api/stock/lots` | **Tìm hoặc tạo** bằng `ensure_lots` (mục 7). `lot_no` có `max_length=50`. Hạn dùng trống thì tính từ ngày sản xuất |
| `PATCH /api/stock/lots/{id}` | Sửa số lô, ngày, nơi làm ra, ghi chú Lab, *dùng được*. Trùng khóa thì 409 kèm câu ở 3.5. Ghi nhật ký |
| `GET /api/stock/balances` (sẵn có) | Hộp chọn lô khi xuất dùng đường này: lọc `product_id`, `warehouse_id`, `has_stock=1`. Thêm `exp_date`, `is_auto_no` vào mỗi dòng và tham số `order=expiry` (thứ tự mục 6) |
| `GET /api/stock/reports/KB05` (sẵn có) | Thêm ba lọc và dòng *Chưa có lô* (3.5) |
| Dòng phiếu | `_LINE_FIELDS` thêm `lot_source` |
| `ReceiptIn`, `correct_receipt` | Mục 7 |

Không thêm đường `in_stock` riêng cho lô; không thêm màn Lô riêng.

### 8.4 Quyền

Theo tệp 06 mục 3 (`/api/stock/lots`: xem `stock.read`, sửa `stock.write`), mở thêm cho thủ kho ở màn Nhận hàng. Không thêm entity.

| Đường | Quyền |
|---|---|
| `GET /lots` (không số tồn) | `stock_doc.read` **hoặc** `goods_receipt.write` |
| `POST /lots` | `stock_doc.create` **hoặc** `goods_receipt.write` |
| `PATCH /lots/{id}` | `stock.write`, và phạm vi phải phủ **mọi** pháp nhân đang giữ tồn của lô đó. Không phủ thì 403 *Lô đang có hàng ở pháp nhân X ngoài phạm vi của bạn* |
| `/balances` cho hộp chọn lô | `stock.read`, che tồn theo kho như hiện nay (`scope_guard.make_stock_visibility_check`). Không có quyền thì hộp dùng `GET /lots` (không số còn) |

## 9. Chỗ đụng trong mã nguồn và bài kiểm viết trước

| Chỗ | Tệp | Đổi gì |
|---|---|---|
| Lô | `stock/lot_service.py` (mới) | `ensure_lots`, `assign_auto_lots`, `fill_lots_by_expiry`, giá bình quân các lô khác cho dòng đếm lô lạ |
| Bảng | `stock/model.py`, migration, `core/stock_codes.py` (`LotSource`), `gen_status_ts` | `is_auto_no`, `lot_source` |
| Đường lô | `stock/controller.py` hoặc `stock/report_controller.py` | Ba đường `/lots`; `/balances` thêm `exp_date`, `order=expiry` |
| Lưu phiếu | `stock/doc_service.py` | `_LINE_FIELDS` thêm `lot_source`; gọi `fill_lots_by_expiry` cuối `create_doc` và `update_doc`; dòng có `ref_line_id` lấy lô dòng gốc |
| Xác nhận | `stock/posting_service.py` `_post_once` | Sau khi đọc có khóa phiếu và dòng, **trước** `_build_legs`: gọi `assign_auto_lots` (mục 5); trùng khóa thì `_Retry`. Xem trước chỉ báo, không tạo. Phiếu nhập tách theo ngăn (`receipt_split_service`) đi qua cùng đường nên không cần sửa riêng |
| Luật | `stock/rules.py` | Luật 41, 42; thêm câu cho luật 7 |
| Nhận hàng | `goods_receipt/receiving_schema.py`, `receiving_service.py` (`record_receipt`, `_create_receipt_doc`, `correct_receipt`), `receiving_serializer.py`, `stock/po_receipt_sync.py` (`summarize_deliveries`) | Mục 7 |
| Kiểm kê | `count_service.py`, màn đếm | Cột Lô; dòng lô lạ điền giá bình quân |
| Nạp tồn đầu kỳ | `stock/opening_import.py` | `OpeningRow` thêm ba cột lô. Tạo lô ở `apply_opening`, **không** ở `plan_opening` (chạy thử, chưa ghi) |
| Báo cáo | `report_service.build_lots` | Nối ngoài để có dòng *Chưa có lô*; ba lọc; bấm dòng mở chi tiết lô |
| Giao diện | `stock-doc-line-fields.tsx`, hộp *Ghi lần nhận*, *Sửa số nhận*, màn sản phẩm (ô sửa `track_lot`, `shelf_life_days`), KB05 | Ô Lô, hộp chọn lô, khối Lô, chi tiết lô |
| In | Phiếu nhập, xuất (tệp 04) | Cột lô, hạn dùng khi có |
| HDSD | `seed_help_kho.py`, tệp 09 | Bài *Nhập và xuất hàng có lô, hạn dùng* |
| Tệp 01 | Mục 4.3 | Sửa hai dòng luật khi chủ dự án duyệt (mục 11.2) |

**Bài kiểm viết trước** (TDD):

| Nhóm | Bài |
|---|---|
| Biên bản nghiệm thu | NT-59, NT-60, NT-72 thành bài đạt |
| Máy đặt lô | Nhập trống lô thì có lô `L<ngày>`, `is_auto_no`; không có cảnh báo phải bấm. Hai phiếu cùng ngày vào chung một lô. Hai giao dịch cùng tạo một lô thì một bên `_Retry` rồi thành công |
| Máy chọn lô | Ví dụ 3.3 ra đúng 40 + 120 + 90. Phiếu xuất lập ở kho vật lý tách đúng ngăn đi. Lưu lại không tách lại. Đổi kho thì chọn lại. Dòng có đơn vị giao dịch tách đúng. `sale_amount` cộng lại bằng số cũ |
| Không tách | Trả nhà cung cấp lấy lô của dòng gốc. Phiếu `is_auto`, phiếu hủy, dòng đếm, nhận chuyến không tách |
| Cờ | Tắt cờ khi còn tồn theo lô rồi xuất thì không gặp *Không đủ tồn* |
| Nhận hàng | Một lần nhận hai lô: một lần nhận, một nút Hủy, *Sửa số nhận* từng lô. Hai người cùng tạo một lô thì không có lỗi 500 |
| Kiểm kê | Lô lạ có giá bình quân, không phải 0 |
| Giữ hành vi cũ | Mã không quản lô: chạy lại bộ bài phiếu kho đang có |

## 10. Đợt L2 số seri: phác thảo, để sau

Để sau đến khi có mã thật cần seri (Q2 mặc định không bật mã nào). Giữ phần dưới làm tài liệu; trước khi mở L2 phải giải ba điểm
chặn của biên bản (C3, C3b, C3c).

**Người dùng.**

- **Nhập:** ô *Số seri* trên dòng của mã bật `track_serial`. Ba cách nhập dùng lẫn được: dán danh sách, quét mã vạch (Enter sau
  mỗi số), dải số (`SN-24001` đến `SN-24005` sinh 5 số). Đầu hộp đếm *Đã có 5 / 5 seri*.
- **Xuất:** chọn hoặc quét seri **đang ở đúng kho, ngăn, tình trạng hàng, lô** của dòng.
- **Tra:** màn *Số seri* tìm theo số, ra chỗ đứng hoặc *Đã xuất* kèm phiếu, ngày, đối tác. Bấm dòng xem lịch sử.

**Dữ liệu phác thảo.**

- `tab_product.track_serial`.
- `tab_stock_serial`: một dòng một cái.
  - Unique (`product_id`, `serial_no`).
  - Chỗ đứng hiện tại trùng khóa dòng tồn. Khi đã xuất **giữ `company_id`** (pháp nhân cuối), chỉ bỏ kho, ngăn, để người phạm vi
    công ty vẫn tra được *đã xuất cho ai*.
  - Ba cột `last_doc_id`, `last_doc_line_id`, `last_partner_id`.
  - Trạng thái chỉ còn *Trong kho*, *Đã xuất*, *Chưa nhập*. *Đang đi đường* suy từ ngăn Đang vận chuyển.
- `tab_stock_serial_line`: nối seri với dòng phiếu, nhiều nhiều.
  - Có `serial_no`, `serial_id` (điền lúc xác nhận) và `prev_snapshot`.
  - Bỏ cột `doc_id`, đọc qua `doc_line_id`, vì phiếu nhập tách theo ngăn dời dòng sang phiếu con.
- Luật S1 đến S7 (số nguyên, chẵn, không quá số lượng, một vật một chỗ, hủy phiếu khi seri đã đi tiếp) cấp số luật lúc mở L2.

**Ba việc phải giải trước khi lập trình L2.**

| Số | Việc |
|---|---|
| C3 | Khóa dòng seri: sau khi khóa dòng tồn, đọc seri của phiếu bằng `with_for_update()` theo thứ tự (`product_id`, `serial_no`). Seri mới chèn trùng khóa thì `_Retry` |
| C3b | Dòng giảm tồn thiếu seri: máy tự lấy seri cũ nhất của đúng khóa dòng tồn cho phần thiếu, kèm ghi chú *máy chọn seri*. Liệt kê từng đường máy tự lập dòng và seri đi theo thế nào: ghi nhận nội bộ, chuyển hủy, nhận chuyến, phiếu hủy. Cùng cách này gỡ được ca khách trả hàng mà lần xuất trước thiếu seri |
| C3c | `prev_snapshot` ghi đủ cột chỗ đứng, ba cột `last_*` và `lot_id`. Hủy phiếu tạo seri thì seri về *Chưa nhập*, không xóa |

Các điểm khác của L2 khi mở lại (biên bản N10, N11, G9, G10, G11):

- `serial_nos` tối đa 5.000 dòng và không quá số lượng dòng; chữ dán có trần kích thước; dải số có trần số sinh ra.
- Ô *Thực xuất* cho bỏ chọn seri cùng lúc giảm số.
- Tìm seri: tìm đúng hoặc theo đầu chuỗi trước.
- Phiếu hủy chép dòng nối để lịch sử thấy lần hủy.
- Tra seri theo `stock.read` có phạm vi pháp nhân.

## 11. Để sau, điểm tự quyết, câu chưa chốt

### 11.1 Để sau

| Việc | Vì sao |
|---|---|
| Số seri (đợt L2) | Mục 10 |
| Phong tỏa lô (chờ Lab, cấm xuất) | Tệp 01 đã xếp đợt 4. Tạm dùng cờ *dùng được* và cảnh báo luật 14 |
| Chặn xuất hàng hết hạn | Tệp 01 câu Q6 đã chốt cảnh báo, không chặn |
| Truy xuất lô nguyên liệu sang lô thành phẩm | Cần lệnh sản xuất |
| Hàm lượng thực tế theo lô, kết quả Lab đầy đủ | Theo thiết kế Sản phẩm; tạm dùng `lab_note` |
| Giữ hàng gắn lô | Đợt này máy chọn lô lúc lưu phiếu xuất |
| Lô cho vật tư bao bì | Không cần (tệp 01) |

### 11.2 Điểm tự quyết

| Số | Điểm | Đổi luật tệp 01? |
|---|---|---|
| 1 | Dòng nhập trống lô của mã quản lô (bốn chỗ ở mục 5): máy đặt lô theo ngày lúc xác nhận, ghi chú, không cảnh báo | **Có.** Tệp 01 mục 4.3 dòng *Mã bật `track_lot`* đổi thành: *Dòng nhập gõ tay, nhận hàng ĐMH, nạp tồn đầu kỳ trống lô thì máy đặt lô `L<ngày>`; bên nhận của phiếu chuyển, dòng đếm, phiếu hủy, phiếu tự sinh mang lô theo hàng. Dòng giảm tồn không bắt buộc có lô* |
| 2 | Dòng xuất, chuyển chưa chọn lô: máy chủ tách theo mục 6 lúc lưu, người đổi được | **Có.** Tệp 01 mục 4.3 dòng *Phiếu xuất sinh từ đơn* đổi thành: *Hệ thống tự chọn lô lúc lưu phiếu (không lô trước, rồi hạn gần trước); người lập đổi được* |
| 3 | Không thêm cờ quản hạn dùng riêng | Không |
| 4 | Không thêm entity. Quyền theo tệp 06, mở thêm cho `goods_receipt.write` ở gợi ý và tạo lô | Không |
| 5 | Hạn dùng không đoán từ ngày nhận | Không (đúng luật *thiếu thì bỏ qua, không đoán*) |

Chủ dự án gật thì sửa tệp 01 mục 4.3 cùng lúc với bước đầu của lập trình (kế hoạch L1.0).

### 11.3 Câu chưa chốt

Câu nào cũng có mặc định, không chặn lập trình.

| Số | Câu | Mặc định |
|---|---|---|
| Q1 | Bật *Quản lý lô* cho mã nào lúc đầu? | Nguyên liệu và thành phẩm có hạn dùng; vật tư bao bì không. Người quản mã tự bật. **Bật trước khi nạp tồn đầu kỳ.** Có script chỉ in danh sách mã ứng viên theo `item_role` (nguyên liệu, thành phẩm) để người quản mã tích; script không tự bật |
| Q2 | Hàng nào cần số seri? | Không bật mã nào. Đợt L2 để sau |
| Q3 | Lô máy đặt dạng `L` + năm tháng ngày được không? | Dùng dạng này. Ô chọn lô hiện nhãn *máy đặt* và nơi làm ra, vì cùng ngày có thể có hai lô `L261221` của hai nhà cung cấp |

## 12. Thay đổi

### Bản 0.2 (21/12/2026): sửa theo biên bản rà

Ba lỗi chặn:

| Mục biên bản | Xử lý |
|---|---|
| C1 chỗ tách sai | Mục 6: hàm riêng `fill_lots_by_expiry` gọi cuối `create_doc` và `update_doc`, sau bốn hàm đổi ngăn, tình trạng; tách đúng khóa dòng tồn |
| C1b phạm vi | Mục 6 dòng *Không xét*: trả nhà cung cấp lấy lô dòng gốc; không tách phiếu tự sinh, phiếu hủy, dòng đếm, nhận chuyến |
| C1c tồn không lô, tắt cờ | Dòng tồn không lô xếp trước; điều kiện tách xét dòng tồn, không xét cờ (mục 6, mục 4) |
| C1d cách chia, cờ máy chọn | Cột `lot_source` (0, 1, 2) thay cho Boolean, để phân biệt *chưa chọn* với *chọn không lô*. Chia `qty_requested`, `sale_amount`; bỏ đơn vị giao dịch khi tách; lúc xác nhận thiếu tồn thì luật 7 báo *bấm Lưu để chọn lại* |
| C1e đổi luật tệp 01 | Mục 6 đầu mục, mục 11.2 cột *Đổi luật tệp 01* ghi câu mới; sửa tệp 01 khi chủ dự án gật |
| C2 màn Nhận hàng | Mục 7: gom theo `doc_id` ở `summarize_deliveries`; `correct_receipt` nhận phiếu nhiều dòng cùng lần giao, sửa số từng lô, chép lô sang lần ghi mới; thêm bài kiểm ba chỗ |
| C2b trùng lô | Mục 7: `ensure_lots` giao dịch ngắn riêng ở bước 1b, bắt `IntegrityError` rồi đọc lại; lô máy đặt lúc xác nhận dùng `_Retry` |
| C3, C3b, C3c | Mục 10: ghi làm việc phải giải trước khi mở L2, kèm cách giải đề xuất; L2 để sau |

Điểm nên sửa:

| Mục | Xử lý |
|---|---|
| N1 | Máy đặt lô là ghi chú dưới ô Lô, không phải `Issue` (mục 5) |
| N2 | Máy đặt lô chỉ ở bốn chỗ; còn lại lô đi theo hàng (mục 5) |
| N3 | Lô máy đặt tạo lúc xác nhận. Gợi ý lô chỉ hiện lô đã có dòng sổ hoặc do chính người gọi tạo (mục 5, 8.3) |
| N4 | Thiếu ngày sản xuất thì không đoán hạn dùng; KB05 lọc *Chưa có hạn dùng* (3.1, 3.5) |
| N5 | Gán lô tồn cũ, gộp lô, sửa lô máy đặt dùng phiếu chuyển *Đổi lô, gộp lô*; câu 3.3 sửa *phiếu chuyển thường không đổi lô* |
| N6 | Đổi số lô trùng thì báo và mở phiếu *Đổi lô, gộp lô* điền sẵn (3.5) |
| N7 | KB05 nối ngoài, dòng *Chưa có lô*, lọc riêng (3.5) |
| N8 | Quyền theo tệp 06, mở thêm `goods_receipt.write` cho gợi ý và tạo lô; hộp chọn lô có số còn qua `/balances` có che tồn (8.4) |
| N9 | Sửa lô cần phạm vi phủ mọi pháp nhân đang giữ tồn lô đó (8.4) |
| N10 | Seri đã xuất giữ `company_id` (mục 10) |
| N11 | `lots` tối đa 50, `lot_no` 50 ký tự; trần cho seri ghi ở mục 10 |
| N12 | `receiving_serializer.py` vào chỗ đụng; `lots[].qty` theo đơn vị ĐMH, tổng không vượt; dòng tách mang `entry_qty` của lô (mục 7) |
| N13 | Dòng đếm lô lạ điền giá bình quân các lô khác cùng ngăn (3.4) |
| N14 | Enum ở `core/stock_codes.py`; luật đánh số 41, 42; bảng khai `core/all_models.py`. AuditMixin của bảng seri tính cả `updated_by` khi mở L2 |

Gợi ý:

| Mục | Xử lý |
|---|---|
| G1 | Bỏ cột `first_receipt_date`; lô không hạn xếp theo `created_at` |
| G2 | Hộp chọn lô dùng `/api/stock/balances`, thêm `exp_date`, `order=expiry`; `/lots` chỉ còn gợi ý số lô |
| G3 | Bỏ màn Lô riêng; KB05 bấm dòng mở chi tiết lô |
| G4 | L2 để sau |
| G5 | Bỏ trạng thái *Đang đi đường*; định nghĩa *Chưa nhập* thay *Đã hủy* (mục 10) |
| G6 | `ensure_lots` cắt khoảng trắng, so không phân biệt hoa thường |
| G7 | Phiếu nhập tay lấy nơi làm ra từ `partner_id` của phiếu |
| G8 | Ghi giới hạn đã biết ở mục 6 |
| G9, G10, G11 | Ghi vào mục 10 cho lúc mở L2 |

Không có điểm nào em không đồng ý. Có một chỗ chọn khác đề xuất: C1d đề xuất cờ Boolean `lot_auto`, em dùng `lot_source`
SMALLINT ba giá trị. Lý do: Boolean không phân biệt được *chưa ai chọn* với *người đã chọn không lô*, nên lưu lại vẫn tách lại
dòng người cố ý để không lô.

### Bản 0.1 (21/12/2026)

Bản đầu.
