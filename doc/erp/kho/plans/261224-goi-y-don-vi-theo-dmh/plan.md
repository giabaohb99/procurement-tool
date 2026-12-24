# Gợi ý đơn vị tồn cho mã chưa có đơn vị, theo ĐMH và lịch sử mua

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | NSU209 (Agent 5 viết) | Chờ A1 xem, Agent 4 rà với mã nguồn rồi mới lập trình | bao-CR-810, duoc-CR-809 |

## 1. Mục đích

Prod có 7.240 mã, trong đó 6.415 mã chưa có đơn vị tồn. Kho không lập được phiếu cho mã chưa có đơn vị, vì không biết số lượng
tính theo cái gì. Màn này giúp người dùng điền đơn vị cho các mã đó **nhanh và có căn cứ**:

- máy đọc các lần đã mua mã đó (dòng ĐMH, lịch sử mua cũ, sổ Misa) và đề xuất một đơn vị, kèm lý do;
- người dùng xem, sửa nếu cần, tick chọn rồi bấm **Ghi**;
- máy **không tự ghi**. Không có script ghi dữ liệu prod.

Ví dụ: mã HH00123 *Nắp chai nhựa* chưa có đơn vị. Có 12 dòng ĐMH ghi *Cái*, dòng gần nhất ở PO00850 ngày 03/12/2026, và 3 dòng
sổ Misa cũng ghi *Cái*. Màn hiện: Đơn vị gợi ý **Cái**, Lý do *15 lần mua đều ghi Cái; gần nhất PO00850 (03/12/2026)*. Người
dùng thấy đúng, tick, bấm Ghi. Từ lúc đó Kho lập phiếu cho HH00123 được, tính theo Cái.

## 2. Hiện trạng và số liệu

### 2.1 Số trên dev (đọc ngày 24/12/2026, chỉ SELECT)

Câu đếm ở Phụ lục A, chạy trên DB dev (dev là bản chép của prod nên số gần giống).

| Câu hỏi | Dev |
|---|---|
| Tổng số mã | 6.815 |
| Mã chưa có đơn vị | 6.414 |
| ... có ít nhất một dòng ĐMH | **68** |
| ... có ít nhất một nguồn (ĐMH, Excel lịch sử cũ, sổ Misa) | **2.698** |
| ... chỉ một đơn vị trong mọi nguồn | 2.673 (gần hết là *Cái*) |
| ... nhiều đơn vị khác nhau | 25 (phần lớn là *Bộ* và *Cái*) |
| ... không có nguồn nào | **3.716** |
| Một đơn vị và đơn vị đó thuộc nhóm đóng gói (Thùng, Bao, Hộp...) | 0 |
| Một đơn vị nhưng tên đó không có trong danh mục đơn vị | 0 |

**Điểm phải biết:** nếu chỉ đọc dòng ĐMH thì màn chỉ gợi ý được 68 mã, vì ĐMH trên hệ thống mới có ít. Phần lớn căn cứ nằm ở
lịch sử mua cũ nạp từ Excel và sổ chi tiết mua hàng Misa (cả hai đã nằm trong sổ giá `tab_product_price_ledger`). Vì vậy màn
đọc cả ba nguồn. Khoảng 3.700 mã không có căn cứ nào: màn vẫn liệt kê để người dùng chọn tay hoặc điền qua Excel.

### 2.2 Số trên prod

Chưa có. Câu đếm ở Phụ lục A chạy được trên prod như đang có (prod chưa có cột `stock_unit_id` nên câu chỉ xét chữ `unit`).
Nhờ A1 chạy, chỉ SELECT, rồi điền vào bảng này.

| Câu hỏi | Prod |
|---|---|
| Mã chưa có đơn vị | 6.415 (A1 đọc 24/12) |
| ... có ít nhất một dòng ĐMH | chờ A1 |
| ... có ít nhất một nguồn | chờ A1 |
| ... một đơn vị / nhiều đơn vị / không nguồn nào | chờ A1 |

### 2.3 Hệ thống hôm nay đã tự điền đơn vị ở một chỗ

Khi nhận hàng theo ĐMH, hàm `stock/po_receipt_sync.py::ensure_stock_unit` thấy mã chưa có đơn vị thì **tự lấy đơn vị trên
dòng ĐMH** (nếu tên đó có trong danh mục), ghi vào Sản phẩm và để nhật ký *Máy điền đơn vị từ ĐMH ...*. Chỗ này đúng khi ĐMH ghi
*Cái*, nhưng sai khi ĐMH ghi đơn vị mua là *Thùng* mà Kho đếm theo *Chai* (mục 5). Màn gợi ý giúp người dùng chốt đơn vị **trước**
khi hàng về, nên ít mã phải đi qua đường tự điền này. Có nên đổi hàm này không: xem mục 9, câu 2.

## 3. Người dùng và màn hình

### 3.1 Ai dùng

| Người | Làm gì trên màn | Quyền cần |
|---|---|---|
| Phòng Sản phẩm (người khai mã) | Xem gợi ý, chọn đơn vị, **Ghi**; nhập Excel đã sửa | `product` read + write |
| Thu mua | Xem, xuất Excel, góp ý (ví dụ báo mã nào mua theo Thùng) | `product` read |
| Kho | Xem mã nào còn thiếu trước khi nhận hàng, xuất Excel gửi Sản phẩm | `product` read |

Không thêm khóa quyền mới: đơn vị là dữ liệu của Sản phẩm, nên ai có quyền sửa Sản phẩm (`product` write) mới được ghi. Hôm nay vai
trò *Sản xuất — Quản lý sản xuất*, *Sản xuất — Lập định mức và khai mã* và quản trị có quyền này. Vai trò Kho đã có `product` read
(`_STOCK_CATALOG_READS` trong `seed.py`) nên thấy màn mà không cần cấp thêm.

### 3.2 Màn nằm ở đâu

Phân hệ **Kho**, mục menu mới **Mã chưa có đơn vị**, ngay dưới *Chi tiết một mã*. Mục chỉ hiện với người có `product` read.

Lý do đặt ở Kho, không đặt trong màn Sản phẩm: màn Sản phẩm là khu của anh Được (duoc-CR-809..825), đang sửa liên tục. Đặt màn
riêng ở Kho thì không đụng tệp của Được (mục 6.3). Người phòng Sản phẩm mở màn qua menu Kho, hoặc qua đường dẫn A1 gửi.

### 3.3 Bảng trên màn

Mỗi dòng là một mã chưa có đơn vị. Bảng ngoài có các cột:

| Cột | Ví dụ |
|---|---|
| Ô tick | |
| Mã | HH00123 |
| Tên | Nắp chai nhựa |
| Nhóm hàng | Bao bì |
| Đơn vị gợi ý | **Cái** |
| Lý do | 15 lần mua đều ghi Cái; gần nhất PO00850 (03/12/2026) |
| Đơn vị chọn | ô chọn từ danh mục đơn vị, sẵn giá trị gợi ý |

Ba kiểu dòng:

1. **Một đơn vị.** Ô *Đơn vị chọn* sẵn đơn vị gợi ý.
   - Ví dụ HH00123: Cái, lý do như trên.
2. **Nhiều đơn vị.** Cột gợi ý hiện hết, xếp theo số lần mua, nhiều nhất trước. Ô *Đơn vị chọn* **để trống**: người dùng phải tự
   chọn, máy không chọn hộ.
   - Ví dụ HH00456: *Cái (8 lần, gần nhất PO00850) · Bộ (2 lần, gần nhất PO00712)*.
3. **Không có căn cứ.** Cột gợi ý ghi *Chưa mua lần nào trên hệ thống*, ô chọn để trống.

Dòng có cảnh báo đóng gói (mục 5) có chữ cảnh báo màu vàng ngay dưới lý do, và **không** được chọn sẵn.

Bấm vào dòng mở popup chi tiết, đủ hết cột, kèm danh sách từng lần mua: nguồn (ĐMH / Excel cũ / Misa), số chứng từ, ngày, đơn
vị, số lượng, NCC. Danh sách lần mua giới hạn 20 lần gần nhất.

### 3.4 Lọc

- Ô tìm theo mã hoặc tên.
- Nhóm hàng.
- Kiểu dòng: *Tất cả* · *Một đơn vị* · *Nhiều đơn vị* · *Có cảnh báo đóng gói* · *Chưa mua lần nào*.

Đầu màn có dòng đếm, ví dụ: *Còn 6.415 mã chưa có đơn vị: 2.700 có gợi ý một đơn vị, 25 nhiều đơn vị, 3.690 chưa mua lần nào.*

### 3.5 Chọn và ghi

1. Người dùng tick từng dòng, hoặc bấm **Chọn nhanh các mã một đơn vị**. Nút này tick mọi dòng kiểu 1 đang hiện theo bộ lọc, **trừ**
   dòng có cảnh báo đóng gói.
2. Sửa ô *Đơn vị chọn* nếu thấy gợi ý sai.
3. Bấm **Ghi đơn vị**. Hộp xác nhận nói rõ: *Ghi đơn vị cho 120 mã. Sau khi ghi, đổi đơn vị của mã đã có tồn kho sẽ bị chặn. Ghi?*
4. Kết quả hiện ngay: *Đã ghi 118 mã. Bỏ qua 2 mã:* kèm từng lý do. Ví dụ *HH00789 vừa được người khác ghi đơn vị Chai lúc
   10:42, không ghi đè*. Dòng đã ghi biến khỏi bảng.

Mỗi lần ghi tối đa 500 mã. Dòng tick mà ô chọn còn trống thì nút Ghi báo *3 mã chưa chọn đơn vị* và không gửi.

### 3.6 Xuất và nhập Excel

Dành cho người muốn sửa ngoài, hoặc chuyển cho người khác điền.

- **Xuất Excel**: theo bộ lọc đang chọn. Cột: Mã, Tên, Nhóm hàng, Đơn vị gợi ý, Các đơn vị khác, Lý do, Cảnh báo, **Đơn vị chọn**.
  Cột Đơn vị chọn điền sẵn như trên màn; dòng nhiều đơn vị để trống.
- **Nhập Excel**: máy chỉ đọc hai cột *Mã* và *Đơn vị chọn*. Nhập xong **chưa ghi gì**: màn hiện kết quả đọc thành bảng xem
  trước, mỗi dòng một trạng thái:
  - *Sẵn sàng*: mã còn thiếu đơn vị, tên đơn vị có trong danh mục;
  - *Mã đã có đơn vị*: bỏ qua;
  - *Không tìm thấy mã*;
  - *Đơn vị chưa có trong danh mục*: kèm gợi ý thêm ở màn Đơn vị trước.

  Người dùng xem rồi bấm **Ghi đơn vị** như mục 3.5. Dòng Đơn vị chọn để trống bị bỏ qua, không báo lỗi.

## 4. Máy gợi ý thế nào

### 4.1 Nguồn đọc

| Nguồn | Bảng | Đọc | Ghi chú |
|---|---|---|---|
| Dòng ĐMH | `tab_po_item.unit` | ĐMH chưa hủy (`status <> 'cancelled'`) | Đơn vị **mua** trên dòng đơn |
| Lịch sử mua cũ (Excel) | `tab_product_price_ledger`, `source_type = 1` | mọi dòng | Dữ liệu trước khi có hệ thống |
| Sổ chi tiết mua hàng Misa | `tab_product_price_ledger`, `source_type = 3` | mọi dòng | |

Không đọc:

- `PODelivery.ship_unit` (Kiện, Chuyến): đơn vị này **chỉ để tính cước**, không phải đơn vị hàng. Không bao giờ đọc, có bài
  kiểm canh.
- Sổ giá `source_type = 2`: chính là dòng ĐMH, đọc nữa thì một lần mua bị đếm hai lần.
- Dòng YCMH: chỉ là đề nghị, chưa mua thật.
- `tab_purchase_history`, `tab_goods_receipt`: bản chép từ ĐMH và Excel cũ, đã có trong hai nguồn trên.

### 4.2 Ghép và gộp

- Ghép mã theo `UPPER(TRIM(code))`, giống câu đếm.
- Tên đơn vị trên chứng từ được quy về một đơn vị trong danh mục bằng đúng khóa so tên Sản phẩm dùng (`normalize_name_key`: bỏ
  dấu, không phân biệt hoa thường, gộp khoảng trắng). Như vậy *Cái*, *cái*, *Cai* là một.
- Mỗi đơn vị đếm số lần mua và ghi lại lần gần nhất (số chứng từ, ngày).
- Thứ tự gợi ý: nhiều lần mua trước; bằng nhau thì đơn vị có lần mua gần hơn đứng trước.
- Tên không có trong danh mục: vẫn hiện để người dùng biết, kèm chữ *chưa có trong danh mục đơn vị*. Không chọn được tên đó cho
  tới khi ai đó thêm nó ở màn Đơn vị (khu của Được).

### 4.3 Chữ ở cột Lý do

- Một đơn vị: *15 lần mua đều ghi Cái; gần nhất PO00850 (03/12/2026)*. Lần gần nhất là dòng Misa hoặc Excel cũ thì ghi *gần nhất
  sổ Misa 15/10/2025* / *gần nhất lịch sử mua cũ 02/03/2024*.
- Nhiều đơn vị: liệt kê từng đơn vị theo mẫu *Cái (8 lần, gần nhất PO00850)*, ngăn bằng dấu *·*.

## 5. Bẫy quy đổi: đơn vị mua chưa chắc là đơn vị tồn

Dòng ĐMH ghi theo cách NCC bán, ví dụ mua 10 *Thùng*. Kho lại đếm theo *Chai*, mỗi thùng 24 chai. Nếu lấy *Thùng* làm đơn vị tồn
thì mọi phiếu xuất lẻ từng chai đều sai. Máy không biết được ý người dùng, nên chỉ **nói rõ** cho người chọn.

Màn hiện cảnh báo khi gặp một trong các dấu hiệu sau:

| Dấu hiệu | Lấy từ đâu | Chữ hiện |
|---|---|---|
| Đơn vị gợi ý thuộc nhóm đóng gói | `tab_unit.category = PACKAGING` (Thùng, Bao, Kiện, Hộp, Chai...) | *Thùng là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì.* |
| Mã có cặp mã NCC khai quy cách | `tab_product_supplier_code.supplier_unit_id`, `conversion_factor` | *Mã NCC ABC-01 khai 1 Thùng = 24 đơn vị tồn.* |
| Kho từng nhận mã này theo quy cách | `pack_spec.latest_factors` (dòng phiếu cũ có hệ số) | *Kho từng nhận 1 Thùng = 24.* |

Dòng có cảnh báo:

- không được chọn sẵn;
- không bị nút **Chọn nhanh** tick;
- người dùng phải tự chọn đơn vị rồi tick.

Trên dev hôm nay không mã nào rơi vào trường hợp này (bảng 2.1), nhưng nhóm *Chai*, *Hộp*, *Bịch* đang được khai là đóng gói nên
prod có thể có.

Màn **không** tự quy đổi số lượng và **không** khai quy cách. Khai quy cách vẫn ở màn mã NCC hoặc lúc Kho nhận hàng, như hiện nay.

## 6. Ghi vào đâu

### 6.1 Cột ghi

- Ghi `product.stock_unit_id = <id đơn vị>` và `updated_by`, **qua ORM**: nạp đối tượng `Product`, gán, rồi `flush`.
- Không UPDATE SQL thẳng. Lý do: `product/sync_rules.py` chạy ở `before_flush`, thấy id đổi thì chép tên chuẩn của đơn vị vào cột
  chữ `unit`, nên chữ và id luôn khớp. Đặt từ trống sang có được phép (`_check_unit_change_allowed` chỉ chặn đổi từ id này sang
  id khác).

### 6.2 Không ghi đè

- Lúc ghi, máy đọc lại từng mã trong cùng giao dịch. Mã đã có đơn vị (id hoặc chữ) thì **bỏ qua**, báo *vừa được người khác ghi
  đơn vị X*.
- Mỗi lần bấm Ghi là một giao dịch. Một mã lỗi không làm hỏng các mã khác: mã lỗi vào danh sách *bỏ qua* kèm lý do, phần còn
  lại vẫn ghi.

### 6.3 Nhật ký

- Mỗi mã một dòng nhật ký: `audit.record(db, actor_id, "product", product.id, "update", ...)`, mã hành động `update` đã có sẵn.
  Ví dụ nội dung: *Ghi đơn vị tồn Cái từ màn gợi ý (15 lần mua đều ghi Cái; gần nhất PO00850)*.
- Dòng này hiện ở phần nhật ký của mã trên màn Sản phẩm như mọi lần sửa khác.

### 6.4 Chỗ chạm vào khu của Được

| Thứ của Được | Màn này làm gì | Có sửa tệp không |
|---|---|---|
| `product/model.py` (`Product`) | Đọc, gán `stock_unit_id`, `updated_by` | Không |
| `product/sync_rules.py` | Dựa vào để giữ chữ và id khớp | Không |
| `catalog` / `tab_unit` (màn Đơn vị) | Đọc danh mục, đọc `category` | Không |
| `product_supplier_code` | Đọc quy cách để cảnh báo | Không |
| Màn Sản phẩm `frontend-v2/src/modules/production/pages/product-*` | Không đụng | Không |

Mã mới nằm hết ở `backend/app/modules/stock/` và `frontend-v2/src/modules/inventory/`. Nếu sau này Được đổi luật ở `sync_rules`
(ví dụ chặn đặt từ trống), bài kiểm mục 8 sẽ đỏ, và hai bên bàn lại. Muốn thêm đường dẫn từ màn Sản phẩm sang màn này thì nhờ Được
thêm, không nằm trong plan này.

## 7. Đường gọi máy chủ (sơ bộ)

Tệp mới `stock/unit_suggest.py` (tính gợi ý) và `stock/unit_suggest_controller.py` (đường gọi):

| Đường | Quyền | Việc |
|---|---|---|
| `GET /api/stock/unit-suggestions` | `product` read | Danh sách có phân trang. Lọc `q`, `item_group`, `kind` (`one` / `many` / `packaging` / `none`). Kèm dòng đếm ở đầu màn |
| `GET /api/stock/unit-suggestions/{product_id}` | `product` read | Popup: đủ cột + 20 lần mua gần nhất |
| `GET /api/stock/unit-suggestions/export` | `product` export | Tệp Excel theo bộ lọc |
| `POST /api/stock/unit-suggestions/import` | `product` write | Đọc tệp, trả bảng xem trước. **Không ghi** |
| `POST /api/stock/unit-suggestions/apply` | `product` write | `{items: [{product_id, unit_id}]}`, tối đa 500. Trả `{written, skipped: [{code, reason}]}` |

Khối lượng: khoảng 6.400 mã thiếu và vài chục nghìn dòng nguồn. Gộp bằng một câu SQL nhóm theo mã rồi phân trang. Không cần bảng
mới, không cần migration.

Giao diện (một trang, bảng `DataTable`, popup dòng, hai nút Excel) đề xuất giao Agent 2. Máy chủ do Agent 5 làm.

## 8. Bài kiểm (viết trước, đỏ đúng lý do rồi mới lập trình)

Tệp `test/backend/test_kho_goi_y_don_vi_cr810.py`, chạy cả SQLite và MySQL:

1. Mã có 3 dòng ĐMH ghi *Cái*: gợi ý Cái, lý do có *3 lần* và số ĐMH gần nhất.
2. Mã có dòng *Cái* và dòng *Bộ*: trả cả hai, xếp theo số lần, không có đơn vị chọn sẵn.
3. ĐMH đã hủy không được đếm. Dòng sổ giá `source_type = 2` không đếm trùng với dòng ĐMH.
4. Dòng giao có `ship_unit = 'Kiện'`, dòng ĐMH ghi *Cái*: Kiện không xuất hiện ở bất kỳ đâu.
5. Đơn vị nhóm đóng gói: có cờ cảnh báo, không chọn sẵn, bộ lọc `packaging` bắt được.
6. *cái*, *Cái*, *Cai* gộp làm một. Tên không có trong danh mục thì hiện nhưng không có `unit_id`.
7. Mã đã có đơn vị không lên danh sách.
8. Ghi: `stock_unit_id` đúng, chữ `unit` bằng tên chuẩn, có một dòng nhật ký `product` với người ghi.
9. Mã vừa được người khác ghi đơn vị trước khi bấm: bỏ qua, đơn vị cũ giữ nguyên, có lý do.
10. Quyền: không có `product` write thì `apply` và `import` trả 403; có `product` read thì xem được.
11. Nhập Excel: trả bảng xem trước, DB không đổi; mã lạ và đơn vị lạ báo đúng trạng thái từng dòng.
12. Quá 500 mã một lần thì báo lỗi, không ghi phần nào.

Giao diện: bài vitest cho nút *Chọn nhanh* (bỏ dòng cảnh báo), dòng thiếu đơn vị chọn, và *nhập Excel không gọi apply*.

## 9. Câu cần A1 chốt

Mỗi câu có sẵn cách mặc định. A1 không trả lời thì làm theo mặc định.

1. **Số prod.** Nhờ A1 chạy câu ở Phụ lục A (chỉ SELECT) để điền bảng 2.2.
2. **Hàm tự điền khi nhận hàng (`ensure_stock_unit`).** Có nên thôi tự điền khi đơn vị ĐMH thuộc nhóm đóng gói không? Nếu thôi
   thì dòng nhận báo *Mã X chưa có đơn vị; chọn ở màn Mã chưa có đơn vị*.
   - Mặc định: **không đổi trong plan này**. Ghi thành việc riêng, A1 gật mới làm, vì nó đổi hành vi nhận hàng đang chạy.
3. **Người làm giao diện.** Mặc định Agent 2.

## 10. Đưa lên prod

- Đi cùng bản 2.35.0. Màn cần cột `stock_unit_id`, và migration của Sản phẩm (sanpham809) đi trong cùng bản.
- Không có migration riêng, không có script ghi dữ liệu. Dữ liệu prod do người dùng bấm Ghi trên màn.
- Thứ tự:
  1. Lên dev.
  2. Người phòng Sản phẩm thử trên dev với dữ liệu dev.
  3. Viết một bài HDSD ngắn (*Điền đơn vị cho mã chưa có đơn vị*).
  4. Lên prod với 2.35.0.
- Sau khi lên prod, A1 chạy lại câu đếm. Từ đó dòng đếm ở đầu màn cho biết còn bao nhiêu mã phải điền trước ngày Kho chạy thật.

## 11. Thứ tự làm

1. A1 xem plan; Agent 4 rà với mã nguồn.
2. Viết 12 bài kiểm máy chủ (đỏ đúng lý do).
3. `unit_suggest.py` (gợi ý, cảnh báo), rồi `apply`, rồi Excel.
4. Chạy bài kiểm ở SQLite và MySQL, cùng cụm bài kiểm Kho và Sản phẩm liên quan (`sync_rules`, quy đổi đơn vị).
5. Đẩy erp-v2, báo A1 dựng dev, giao Agent 2 làm giao diện theo hợp đồng mục 7.

## Phụ lục A. Câu đếm (chỉ SELECT)

Chạy được trên prod như hiện nay. Trên dev, nơi đã có `stock_unit_id`, câu này cho cùng kết quả vì dev không có mã nào chữ
trống mà id có, hoặc ngược lại (đã kiểm ngày 24/12).

```sql
WITH missing AS (
  SELECT p.id, UPPER(TRIM(p.code)) AS code FROM tab_product p WHERE TRIM(COALESCE(p.unit, '')) = ''
), src AS (
  SELECT UPPER(TRIM(i.product_code)) AS code, LOWER(TRIM(i.unit)) AS u, 'dmh' AS kind
    FROM tab_po_item i JOIN tab_purchase_order o ON o.id = i.po_id
   WHERE o.status <> 'cancelled' AND TRIM(i.unit) <> ''
  UNION ALL
  SELECT UPPER(TRIM(l.product_code)), LOWER(TRIM(l.unit)), IF(l.source_type = 1, 'excel_cu', 'misa')
    FROM tab_product_price_ledger l
   WHERE l.source_type IN (1, 3) AND TRIM(l.unit) <> ''
), per AS (
  SELECT m.id, COUNT(s.code) AS n_line, SUM(s.kind = 'dmh') AS n_dmh, COUNT(DISTINCT s.u) AS n_unit, MIN(s.u) AS u1
    FROM missing m LEFT JOIN src s ON s.code = m.code
   GROUP BY m.id
)
SELECT
  (SELECT COUNT(*) FROM tab_product) AS tong_ma,
  COUNT(*)                           AS thieu_don_vi,
  SUM(n_dmh > 0)                     AS co_dong_dmh,
  SUM(n_line > 0)                    AS co_nguon_bat_ky,
  SUM(n_unit = 1)                    AS mot_don_vi,
  SUM(n_unit > 1)                    AS nhieu_don_vi,
  SUM(n_line = 0)                    AS khong_nguon_nao,
  SUM(n_unit = 1 AND u1 IN (SELECT LOWER(TRIM(name)) FROM tab_unit WHERE category = 6))  AS mot_dv_la_bao_bi,
  SUM(n_unit = 1 AND u1 NOT IN (SELECT LOWER(TRIM(name)) FROM tab_unit))                 AS mot_dv_khong_co_trong_danh_muc
FROM per;
```

Câu này gộp tên đơn vị bằng `LOWER(TRIM())` và collation của MySQL, nên số *nhiều đơn vị* có thể cao hơn số trên màn một chút. Màn
gộp thêm bằng `normalize_name_key`.
