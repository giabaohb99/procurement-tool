# 08. Lô, hạn dùng và số seri

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (Agent 5, A1 Điều phối giao) | Nháp, chờ một agent khác rà so với mã nguồn rồi mới trình chủ dự án | bao-CR-810 |

Tệp này là **thiết kế, chưa lập trình**. Đi cùng [01 cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md) (mục 4.3 bảng lô, luật
6, 10, 14), [05 màn hình](05-man-hinh.md), [07 dữ liệu ban đầu](07-du-lieu-ban-dau-va-trien-khai.md) và
[kế hoạch](../plans/261221-lo-han-dung-so-seri/plan.md). Từ ngữ theo [00](00-giai-thich-tu-ngu.md): *ngăn*, *tình trạng hàng*.
Mọi mã hàng, nhà cung cấp và đơn giá trong tệp là số ví dụ, không phải dữ liệu thật.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng: đã có gì, thiếu gì](#2-hiện-trạng-đã-có-gì-thiếu-gì)
3. [Người dùng làm gì](#3-người-dùng-làm-gì)
4. [Khai ở mã hàng](#4-khai-ở-mã-hàng)
5. [Luật](#5-luật)
6. [Dữ liệu](#6-dữ-liệu)
7. [Đường API](#7-đường-api)
8. [Chỗ đụng trong mã nguồn](#8-chỗ-đụng-trong-mã-nguồn)
9. [Để sau](#9-để-sau)
10. [Điểm tự quyết và câu chưa chốt](#10-điểm-tự-quyết-và-câu-chưa-chốt)

## 1. Mục đích

Chủ dự án chốt: lô, hạn dùng và số seri là phần làm **đầu tiên** trong nhóm chức năng Kho còn thiếu. Làm xong thì:

1. Thủ kho nhận nguyên liệu, thành phẩm có lô **gõ được số lô, ngày sản xuất, hạn dùng ngay lúc nhận**; hạn dùng tự điền khi
   mã hàng có số ngày hạn dùng (biên bản nghiệm thu NT-59).
2. Cùng một mã nhập hai lô giá khác nhau thì **mỗi lô giữ giá riêng** (NT-60), báo cáo KB05 *Tồn theo lô và hạn dùng* có số thật.
3. Khi xuất, máy **gợi ý lô hết hạn trước** để hàng cũ đi trước, người dùng đổi được.
4. Hàng có số seri (một số một cái) **tra được đang ở kho nào, đã xuất cho ai, ngày nào**.
5. Hàng **không quản lô** (vật tư bao bì, phần lớn mã hiện nay) **không bị hỏi thêm ô nào**; màn hình giữ như bây giờ.

Không làm ở đợt này: phong tỏa lô, chặn xuất hàng hết hạn, truy xuất lô nguyên liệu sang lô thành phẩm qua sản xuất (mục 9).

## 2. Hiện trạng: đã có gì, thiếu gì

| Phần | Đã có (mã nguồn erp-v2 ngày 21/12/2026) | Thiếu |
|---|---|---|
| Bảng lô | `tab_stock_lot` (`stock/model.py`, `StockLot`): mã hàng, số lô, nơi làm ra lô (`supplier_id`), ngày sản xuất, hạn dùng, số CAS, ghi chú Lab, cờ *dùng được*; khóa không trùng (mã, số lô, nơi làm ra) | Không có đường API hay màn nào **tạo** lô |
| Sổ và dòng tồn | `lot_id` trên dòng phiếu, sổ cái, dòng tồn; `to_lot_id` cho dòng chuyển; dòng tồn khóa theo `COALESCE(lot_id, 0)` nên **giá bình quân đã tách theo lô** | Dòng phiếu chỉ chọn được lô có sẵn bằng id; màn chỉ hiện cột *Lô* chỉ đọc |
| Cờ ở mã hàng | `Product.track_lot` (mặc định tắt) và `Product.shelf_life_days` (0 đến 36.500), sửa được qua API sản phẩm, màn sản phẩm sản xuất hiện *Quản lý lô*, *HSD* | Phần Kho **chưa đọc** hai cờ này ở đâu cả |
| Luật | Luật 6 chặn lô không thuộc mã; luật 10 so cả lô khi chuyển; luật 14 cảnh báo xuất lô quá hạn hoặc lô đánh dấu không dùng được | Không luật nào nói *mã quản lô thì dòng nhập phải có lô* |
| Nhận hàng ĐMH | `ReceiptIn` (`goods_receipt/receiving_schema.py`): kho, tình trạng hàng, số lượng, ngày, kết quả kiểm | Không có ô lô, ngày sản xuất, hạn dùng |
| Nạp tồn đầu kỳ | Mẫu B ở tệp 07 đã ghi cột số lô, ngày sản xuất, hạn dùng | `stock/opening_import.py` **bỏ qua** ba cột đó |
| Kiểm kê | `count_service.py` đếm theo khóa có lô | Màn đếm chưa hiện lô |
| Báo cáo | KB05 (`report_service.build_lots`): còn bao nhiêu ngày, lọc sắp hết hạn, đã hết hạn, không dùng được | Không có số vì chưa có lô nào |
| Số seri | Không có gì | Toàn bộ |

Kết luận: phần lô **đã có móng** (bảng, khóa tồn, giá theo lô, luật, báo cáo); việc chính là **đường vào** (tạo lô lúc nhận,
chọn lô lúc xuất) và **cờ theo mã**. Số seri là phần mới.

## 3. Người dùng làm gì

Ví dụ xuyên suốt (số giả):

- **NL0001** bột nguyên liệu, đơn vị kg, *Quản lý lô* bật, *Số ngày hạn dùng* 730.
- **TP0001** chai thành phẩm 500 ml, *Quản lý lô* bật, chưa khai số ngày hạn dùng (hạn in trên nhãn từng lô).
- **TB0001** máy bơm định lượng, đơn vị cái, *Quản lý số seri* bật.
- **VT0001** thùng carton, không bật gì.

### 3.1 Nhận hàng theo ĐMH

Thủ kho mở *Nhận hàng theo ĐMH*, bấm dòng NL0001, hộp *Ghi lần nhận* như hiện nay. Vì NL0001 quản lô nên hộp có thêm một khối
**Lô** ngay dưới ô số lượng:

| Ô | Thủ kho gõ | Máy làm |
|---|---|---|
| Số lô | `A2612-07` (in trên bao) | Gõ tới đâu gợi ý lô đã có của mã này tới đó; chọn lô cũ thì điền sẵn hai ngày |
| Ngày sản xuất | 05/12/2026 | |
| Hạn dùng | để trống | Tự điền **05/12/2028** (05/12/2026 + 730 ngày), dòng nhỏ dưới ô: *tính từ ngày sản xuất + 730 ngày*; sửa tay được |
| Số lượng của lô | 1.000 | Mặc định bằng số lượng của lần nhận |

Một lần nhận có **hai lô** (xe giao 1.000 kg, 600 kg lô A2612-07 và 400 kg lô A2612-09): bấm *Thêm lô*, khối thứ hai hiện ra;
dưới hai khối ghi *Cộng 1.000 / 1.000 kg*. Lệch thì ghi *Còn 200 kg chưa có lô* màu vàng, vẫn lưu được (mục 5, luật L1).

Nhà sản xuất không in số lô: để trống ô số lô. Máy đặt **lô theo ngày nhận** `L261221` và ghi câu vàng *Chưa có số lô của nhà
sản xuất; máy đặt L261221, sửa được ở màn Lô*. Như vậy tồn của mã quản lô luôn nằm trong một lô, KB05 không có dòng *không lô*.

Mã **không** quản lô (VT0001): hộp giữ nguyên như bây giờ, không có khối Lô.

Kết quả với NT-60: lần nhận thứ nhất 100 kg lô A2612-07 giá 2.000, lần thứ hai 100 kg lô A2612-09 giá 2.300. Kho có hai dòng
tồn, mỗi lô một giá: 100 × 2.000 = 200.000 và 100 × 2.300 = 230.000. Xuất 30 kg lô A2612-07 thì giá vốn là 30 × 2.000 = 60.000,
không phải giá bình quân 2.150.

### 3.2 Phiếu nhập tay (không theo ĐMH)

Cột **Lô** trên dòng phiếu nhập (đang chỉ đọc) trở thành ô gõ, **chỉ hiện khi phiếu có ít nhất một mã quản lô**. Bấm ô mở hộp nhỏ
ba ô như 3.1 (số lô, ngày sản xuất, hạn dùng). Dòng của mã không quản lô thì ô Lô xám, ghi *Không quản lô*.

### 3.3 Phiếu xuất, phiếu chuyển

Thủ kho chọn mã TP0001, gõ 250 chai. Kho đang có ba lô:

| Lô | Hạn dùng | Còn | Máy chọn |
|---|---|---|---|
| B0910 | 10/01/2027 (còn 20 ngày) | 120 | 120 |
| B1015 | 15/06/2027 | 300 | 130 |
| B1120 | 20/11/2027 | 300 | 0 |

Bấm **Lưu** khi chưa chọn lô: máy **tách dòng theo hạn dùng gần trước**, phiếu còn hai dòng: 120 chai lô B0910 và 130 chai lô
B1015, kèm câu xanh *Máy chọn lô hết hạn trước; đổi được*. Muốn lấy lô khác thì bấm ô Lô của dòng, hộp chọn liệt kê các lô còn
hàng, **xếp hạn dùng gần trước**, mỗi lô một dòng: số lô, hạn dùng, còn bao nhiêu ngày, số còn. Lô đã hết hạn nằm cuối, chữ đỏ.

- Chọn lô đã hết hạn: vẫn lưu và xác nhận được, câu vàng *Lô B0910 của mã TP0001 đã quá hạn dùng* (luật 14 đang có).
- Lô không có hạn dùng xếp sau lô có hạn, rồi theo ngày nhập cũ trước.
- Dòng chuyển: lô đi theo hàng, ô *Lô nhận* điền bằng lô đi; không cho đổi lô khi chuyển (đổi lô là việc của phiếu điều chỉnh).
- Xuất theo đơn đặt hàng (giữ hàng): máy chọn lô như trên lúc lập phiếu xuất, giữ hàng chưa gắn lô (đợt này).

### 3.4 Kiểm kê

Màn đếm có cột Lô khi mã quản lô: mỗi lô một dòng *số sổ / số đếm*. Đếm thấy lô lạ chưa có trên sổ: bấm *Thêm dòng*, gõ lô như
3.2; số sổ 0, chênh lệch là số đếm.

### 3.5 Số seri

**Nhập.** Dòng TB0001 số lượng 5 có thêm ô **Số seri** (chỉ hiện khi mã quản số seri). Bấm vào mở hộp, ba cách nhập, dùng lẫn
được:

| Cách | Người dùng làm | Ví dụ |
|---|---|---|
| Dán danh sách | Dán cột seri từ Excel, mỗi dòng một số, dấu phẩy hoặc khoảng trắng cũng được | Dán 5 dòng `SN-24001` đến `SN-24005` |
| Quét mã vạch | Con trỏ ở ô quét, súng quét gõ số rồi Enter; mỗi lần quét thêm một dòng, kêu *bíp* trùng thì báo đỏ ngay dòng đó | Quét 5 tem trên thùng |
| Dải số | Gõ số đầu và số cuối, máy sinh dãy giữ nguyên phần chữ và số chữ số | `SN-24001` đến `SN-24005` sinh 5 số |

Đầu hộp đếm *Đã có 5 / 5 seri*. Seri trùng trong danh sách, hoặc seri đang nằm trong kho rồi, gạch đỏ kèm lý do. Đủ 5 thì nút
*Xong* sáng. Thiếu (3 / 5) vẫn lưu được, câu vàng *Còn 2 cái chưa có seri*; bổ sung sau ở màn Số seri.

**Xuất.** Dòng xuất TB0001 số lượng 2: ô Số seri mở hộp liệt kê seri **đang ở đúng kho, đúng ngăn, đúng tình trạng hàng** của
dòng; tích chọn hoặc quét. Quét một seri đang ở kho khác thì báo đỏ *SN-24003 đang ở Kho cảng, không ở kho này*.

**Tra.** Màn **Số seri** (menu Kho, cạnh *Tồn kho*): ô tìm gõ `24003`, ra một dòng:

| Seri | Mã | Lô | Đang ở | Tình trạng | Lần đi gần nhất |
|---|---|---|---|---|---|
| SN-24003 | TB0001 | | Đã xuất | | PX00031 ngày 18/12/2026, xuất cho *Đại lý X* |

Bấm dòng mở lịch sử: mọi phiếu đã đi qua, ngày, kho đi, kho đến, người lập. Một seri chỉ có một chỗ đứng tại một lúc.

### 3.6 Nạp tồn đầu kỳ

Mẫu B (tệp 07) đã có cột số lô, ngày sản xuất, hạn dùng; nay script đọc thật ba cột đó và thêm cột **số seri** (nhiều số cách
nhau bằng dấu phẩy, hoặc dải `SN-24001..SN-24005`). Mã quản lô mà dòng trống lô thì nạp vào lô tự đặt `L<ngày chốt>` như 3.1.

### 3.7 Màn Lô

Menu Kho thêm **Lô và hạn dùng** (dùng lại khung KB05): danh sách lô còn hàng, lọc mã, kho, *sắp hết hạn trong N ngày*. Bấm dòng
mở chi tiết lô: sửa số lô (khi máy đặt tạm), ngày sản xuất, hạn dùng, nơi làm ra, ghi chú Lab, bật tắt *Dùng được*. Mỗi lần sửa
ghi nhật ký thao tác. Màn không có cột Thao tác (luật danh sách chung).

## 4. Khai ở mã hàng

Cờ theo **từng mã**, không theo phân loại. Khai ở màn sản phẩm (khối *Kho*), người có quyền sửa sản phẩm bật tắt.

| Cờ | Cột | Có chưa | Nghĩa |
|---|---|---|---|
| Quản lý lô | `track_lot` | Có | Dòng nhập phải có lô (máy tự đặt khi trống); xuất được chọn lô và gợi ý hạn gần trước |
| Số ngày hạn dùng | `shelf_life_days` | Có | Có thì hạn dùng tự điền = ngày sản xuất + số ngày (không có ngày sản xuất thì tính từ ngày nhận). Trống thì gõ tay |
| Quản lý số seri | `track_serial` | **Thêm mới** | Mỗi đơn vị một số seri; số lượng trên dòng phải là số nguyên |

- Seri và lô bật cùng được (máy cùng lô có seri riêng từng cái).
- Không thêm cờ *quản hạn dùng* riêng: hạn dùng gắn với lô, mã có hạn thì bật *Quản lý lô*. Màn sản phẩm: gõ số ngày hạn dùng mà
  *Quản lý lô* đang tắt thì hiện nhắc *Hạn dùng chỉ ghi được khi bật Quản lý lô* (nhắc, không chặn lưu).
- **Bật cờ khi mã đã có tồn không lô**: không chặn. Tồn cũ vẫn là dòng *không lô*; xuất ra từ dòng đó được. Màn sản phẩm báo *Mã
  này đang có 1.200 kg không có lô; gán lô bằng phiếu điều chỉnh nếu cần*.
- **Tắt cờ khi đang có tồn theo lô**: không chặn, tồn theo lô giữ nguyên; dòng mới không hỏi lô nữa.
- Bật *Quản lý số seri* khi mã đã có tồn: hàng cũ coi như *chưa có seri*, màn Số seri có nút *Gắn seri cho hàng đang có*.

## 5. Luật

Theo luật chung của dự án: kiểm nghiệp vụ chỉ **cảnh báo**; chỉ **chặn** khi dữ liệu không thể đúng (một vật ở hai nơi, số
âm). Số luật nối tiếp bảng luật tệp 01.

| Số | Luật | Mức | Câu báo |
|---|---|---|---|
| L1 | Dòng làm **tăng** tồn của mã quản lô mà trống lô | Tự đặt lô `L<ngày phiếu>`, cảnh báo | *Chưa có số lô của nhà sản xuất; máy đặt L261221* |
| L2 | Dòng làm **giảm** tồn của mã quản lô mà trống lô | Tự tách theo hạn gần trước khi lưu; còn thiếu thì báo như luật thiếu tồn đang có | *Máy chọn lô hết hạn trước; đổi được* |
| L3 | Hạn dùng trước ngày sản xuất | Cảnh báo | *Hạn dùng 01/01/2026 trước ngày sản xuất 05/12/2026* |
| L4 | Nhập lô đã hết hạn (hạn dùng trước ngày phiếu) | Cảnh báo | *Lô A2612-07 đã hết hạn dùng ngày ...* |
| 14 | Xuất lô quá hạn hoặc lô không dùng được | Cảnh báo (đang có) | giữ nguyên |
| 6 | Lô không thuộc mã | Chặn (đang có) | giữ nguyên |
| S1 | Mã quản seri: số lượng lẻ | Chặn ở ô số lượng | *TB0001 quản số seri, số lượng phải là số nguyên* |
| S2 | Số seri trên dòng ít hơn số lượng | Cảnh báo, vẫn xác nhận | *Còn 2 cái chưa có seri* |
| S3 | Số seri trên dòng nhiều hơn số lượng | Chặn | *Có 6 seri cho 5 cái* |
| S4 | Nhập seri đang nằm trong một kho (cùng mã) | Chặn | *SN-24003 đang ở Kho cảng* |
| S5 | Xuất, chuyển seri không đang ở đúng kho, ngăn, tình trạng hàng, lô của dòng | Chặn | *SN-24003 đang ở Kho cảng, không ở kho này* |
| S6 | Một seri hai lần trên cùng phiếu | Chặn | *SN-24003 có ở dòng 1 và dòng 3* |
| S7 | Hủy phiếu mà seri của phiếu đã đi tiếp bằng phiếu sau | Chặn | *SN-24003 đã đi tiếp bằng PX00035; hủy phiếu đó trước* |

S3 đến S7 là chặn vì một cái máy không thể ở hai nơi; S2 không chặn vì hàng có thể về trước, tem về sau.

Hủy phiếu đã xác nhận: lô không đổi; seri trả về chỗ trước phiếu (đọc `prev_snapshot` ở bảng nối, mục 6.3). Seri đã đi tiếp
bằng phiếu sau thì hủy phiếu trước bị chặn với câu *SN-24003 đã đi tiếp bằng PX00035; hủy phiếu đó trước* (luật S7, chặn).

## 6. Dữ liệu

Luật chung: trạng thái là `SMALLINT` + enum; chỉ **thêm** bảng và cột, không sửa dữ liệu đang có.

### 6.1 `tab_product`: thêm một cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `track_serial` | `Boolean`, mặc định `false` | Cạnh `track_lot`, `shelf_life_days` |

### 6.2 `tab_stock_lot`: giữ bảng, thêm hai cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `is_auto_no` | `Boolean`, mặc định `false` | Lô máy tự đặt theo ngày (L1); màn Lô lọc được để thủ kho sửa số thật |
| `first_receipt_date` | `Date`, null được | Ngày nhập đầu tiên, để xếp lô không có hạn dùng (3.3) |

Khóa không trùng giữ nguyên (mã, số lô, nơi làm ra). Ô *nơi làm ra* lấy từ nhà cung cấp của ĐMH khi nhận theo ĐMH; phiếu nhập
tay để trống. Cùng số lô của hai nhà cung cấp là hai lô.

### 6.3 Bảng mới cho số seri

**`tab_stock_serial`**, một dòng một cái:

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BigInteger | |
| `product_id`, `product_code` | | |
| `serial_no` | String(80) | Không trùng trong một mã: unique (`product_id`, `serial_no`) |
| `lot_id` | null được | Seri thuộc lô nào, khi mã quản cả hai |
| `status` | SMALLINT, enum `StockSerialStatus` | 1 Trong kho · 2 Đang đi đường · 3 Đã xuất · 4 Đã hủy |
| `company_id`, `warehouse_id`, `brand_id`, `condition`, `owner_type`, `owner_id` | | Chỗ đứng hiện tại, **trùng khóa dòng tồn**; trống khi đã xuất |
| `last_doc_id`, `last_doc_line_id` | | Phiếu gần nhất làm seri đổi chỗ |
| `last_partner_id` | null được | Đã xuất cho ai (lấy `partner_id` của phiếu xuất) |
| `created_at`, `updated_at`, `created_by` | | AuditMixin |

Chỉ mục: (`warehouse_id`, `product_id`, `status`) cho hộp chọn seri khi xuất; (`serial_no`) cho ô tìm.

**`tab_stock_serial_line`**, nối seri với dòng phiếu (**nhiều nhiều**: một dòng nhiều seri, một seri qua nhiều phiếu):

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BigInteger | |
| `doc_id`, `doc_line_id` | FK | |
| `serial_no` | String(80) | Số seri người dùng gõ, có ngay từ lúc lưu nháp |
| `serial_id` | FK `tab_stock_serial`, null được | Điền lúc xác nhận phiếu |
| `prev_snapshot` | JSON, null được | Chỗ đứng và tình trạng của seri ngay trước khi phiếu ghi sổ, để hủy phiếu trả về đúng chỗ |

Unique (`doc_line_id`, `serial_no`). Phiếu nháp chỉ ghi bảng nối. **Xác nhận** phiếu mới tạo dòng `tab_stock_serial` (seri nhập
lần đầu) hoặc đổi `status` và chỗ đứng của nó, cùng giao dịch với ghi sổ cái. Như vậy seri trên phiếu nháp bị xóa không để lại
rác, và kiểm S4, S5 làm lại lúc xác nhận với số liệu mới nhất.

### 6.4 Không cần bảng mới cho lô

Tồn theo lô đã là `tab_stock_balance` (khóa có `lot_key`), lịch sử lô là `tab_stock_ledger` lọc `lot_id`. Không thêm bảng tồn
theo seri: số cái trong kho của một mã vẫn là dòng tồn; `tab_stock_serial` chỉ trả lời *cái nào*. Bài kiểm canh: đếm seri
*Trong kho* theo khóa tồn không vượt số tồn (ít hơn được, vì S2).

## 7. Đường API

Quyền dùng lại `stock_doc`, không thêm entity.

| Đường | Quyền | Việc |
|---|---|---|
| `GET /api/stock/lots?product_id&q&warehouse_id&in_stock` | `stock_doc.read` | Gợi ý lô khi gõ; `in_stock=1` trả kèm số còn theo kho, xếp hạn gần trước (dùng cho hộp chọn 3.3) |
| `POST /api/stock/lots` | `stock_doc.create` | **Tìm hoặc tạo** theo khóa (mã, số lô, nơi làm ra); điền hạn dùng từ `shelf_life_days` khi trống |
| `PATCH /api/stock/lots/{id}` | `stock_doc.write` | Sửa số lô, ngày, nơi làm ra, ghi chú Lab, *dùng được*; ghi nhật ký |
| `ReceiptIn` thêm `lots: [{lot_no, mfg_date, exp_date, qty}]` và `serial_nos: [str]` | như nhận hàng | `record_receipt` tìm hoặc tạo lô, tách dòng phiếu nhập theo lô |
| Dòng phiếu ghi thêm `serial_nos: [str]` | như phiếu | Lưu nháp ghi bảng nối; kiểm S3, S6 ngay |
| `POST /api/stock/serials/parse` | `stock_doc.read` | Nhận chữ dán hoặc dải số, trả danh sách đã tách, đánh dấu trùng, đang ở đâu |
| `GET /api/stock/serials?q&product_id&warehouse_id&status` | `stock_doc.read` | Màn Số seri, hộp chọn seri khi xuất |
| `GET /api/stock/serials/{id}/history` | `stock_doc.read` | Lịch sử phiếu của một seri |

Tách dòng theo hạn gần trước (L2) làm ở **máy chủ**, trong bước lưu dòng của `doc_service`, để mọi đường lập phiếu (màn hình,
nhập Excel, công cụ AI) cùng một kết quả. Màn hình chỉ hiển thị kết quả trả về.

## 8. Chỗ đụng trong mã nguồn

| Chỗ | Tệp | Đổi gì |
|---|---|---|
| Mã hàng | `product/model.py`, `product/schema.py`, màn sản phẩm (khối Kho), `StockProductOption` trong `inventory/.../stock-catalog-api.ts` | Thêm `track_serial`; trả `track_lot`, `track_serial`, `shelf_life_days` cho ô chọn mã của Kho |
| Lô | `stock/model.py` (`StockLot`), service mới `stock/lot_service.py`, controller | Hai cột, ba đường lô |
| Seri | `stock/model.py`, `stock/serial_service.py` mới, `core/statuses` + `gen_status_ts` | Hai bảng, enum, đường seri |
| Nhận hàng ĐMH | `goods_receipt/receiving_schema.py`, `receiving_service.record_receipt`, hộp *Ghi lần nhận* | Khối Lô, ô Số seri; tách dòng phiếu nhập theo lô |
| Phiếu nhập, xuất, chuyển | `stock/doc_service.py` (`_LINE_FIELDS`, lưu dòng), `stock-doc-line-fields.tsx` | Ô Lô sửa được, hộp chọn lô, tách L2, ô Số seri |
| Luật | `stock/rules.py` | L1 đến L4, S1 đến S7 |
| Ghi sổ | `stock/posting_service.py` | Đổi chỗ seri cùng giao dịch; hủy phiếu trả seri về chỗ cũ |
| Đi đường | `transit_service.py`, `transit_receive_service.py` | Seri chuyển sang *Đang đi đường* rồi *Trong kho* ở kho nhận; lô đã theo `to_lot_id` |
| Kiểm kê | `count_service.py`, màn đếm | Hiện cột Lô; thêm dòng lô lạ |
| Nạp tồn đầu kỳ | `stock/opening_import.py`, tệp 07 mẫu B | Đọc số lô, ngày sản xuất, hạn dùng, số seri |
| Báo cáo | `report_service.build_lots` (KB05) | Giữ; thêm lọc *lô máy đặt tạm* |
| In | phiếu in nhập, xuất (tệp 04) | Cột lô, hạn dùng khi có; trang phụ liệt kê seri khi có |
| HDSD | `seed_help_kho.py`, tệp 09 | Bài *Nhập và xuất hàng có lô, hạn dùng*, bài *Số seri* |

Bài kiểm (viết trước khi lập trình, theo TDD): NT-59, NT-60 thành bài đạt; NT-72 có số liệu; thêm bài cho L1 đến L4, S1 đến S7,
tách theo hạn gần trước (ví dụ 3.3 cho ra đúng 120 + 130), hủy phiếu trả seri về chỗ cũ, chuyển qua đi đường giữ lô và seri,
mã không quản lô không đổi hành vi (chạy lại bộ bài phiếu kho hiện có).

## 9. Để sau

| Việc | Vì sao để sau |
|---|---|
| Phong tỏa lô (chờ Lab, cấm xuất) | Tệp 01 đã xếp đợt 4; tạm dùng cờ *dùng được* + cảnh báo luật 14 |
| Chặn xuất hàng hết hạn | Tệp 01 câu Q6 đã chốt cảnh báo, không chặn |
| Truy xuất lô nguyên liệu sang lô thành phẩm | Cần lệnh sản xuất (phần Sản xuất chưa có) |
| Hàm lượng thực tế theo lô, kết quả Lab đầy đủ | Theo thiết kế Sản phẩm; tạm dùng `lab_note` |
| Giữ hàng gắn lô | Đợt này chọn lô lúc lập phiếu xuất |
| Lô cho vật tư bao bì | Không cần (tệp 01) |
| Tem QR, seri bảo hành, seri cho thùng thành phẩm | Chưa có nhu cầu cụ thể |
| Đổi lô của hàng đang có (gán lô cho tồn cũ) | Dùng phiếu điều chỉnh hiện có; chức năng riêng làm khi có ca thật |

## 10. Điểm tự quyết và câu chưa chốt

Điểm em tự quyết (đổi được nếu chủ dự án muốn khác):

1. Trống số lô thì **máy đặt lô theo ngày**, không chặn, không để tồn *không lô*.
2. Xuất không chọn lô thì **máy tách theo hạn gần trước lúc lưu**, ở máy chủ.
3. Seri: thiếu seri thì cảnh báo; một seri ở hai nơi thì chặn.
4. Không thêm cờ quản hạn dùng riêng; hạn dùng đi theo lô.
5. Không thêm entity quyền; dùng `stock_doc`.

Câu chưa chốt (đều có mặc định, không chặn việc lập trình):

| Số | Câu | Mặc định nếu chưa trả lời |
|---|---|---|
| Q1 | Bật *Quản lý lô* cho những mã nào lúc đầu? | Nguyên liệu và thành phẩm có hạn dùng; vật tư bao bì không. Người quản mã tự bật |
| Q2 | Hàng nào thật sự cần số seri? | Không bật mã nào; chức năng sẵn sàng khi cần |
| Q3 | Lô máy tự đặt có dạng `L` + năm tháng ngày (`L261221`) được không? | Dùng dạng này |
