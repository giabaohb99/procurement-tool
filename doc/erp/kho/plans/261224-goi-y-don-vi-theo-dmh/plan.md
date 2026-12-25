# Gợi ý đơn vị tồn cho mã chưa có đơn vị, theo ĐMH và lịch sử mua

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | NSU209 (Agent 5 viết) | Thay bằng 0.2 | bao-CR-810, duoc-CR-809 |
| 0.2 | 24/12/2026 | NSU209 (Agent 5) | Sửa theo biên bản rà [ra-plan.md](ra-plan.md) của Agent 4: P1 quyền (mục 3.1, 7), P2 tập mã (mục 3.0, 4.1, 6.2), P3 ghi từng mã bằng savepoint (mục 6.2), P4 quyền Excel (mục 7), P5 bỏ dấu hiệu 3 (mục 5), S1-S5, bài 13-18 (mục 8). Thay bằng 0.3 | bao-CR-810, duoc-CR-809 |
| 0.3 | 24/12/2026 | NSU209 (Agent 5, A1 chốt) | A1 chốt: gác `stock` read cộng `product` read (mục 3.1); số ĐMH / NCC theo `purchase_order` read; xuất theo quyền xem; số prod (mục 2.2); điền nhanh theo nhóm (mục 3.5); `ensure_stock_unit` để sau (mục 9). Thay bằng 0.4 | bao-CR-810, duoc-CR-809 |
| 0.4 | 24/12/2026 | NSU209 (Agent 5, A1 chốt lại) | A1 sửa lại quyền: theo đúng bản 0.2, xem khi có `product` write HOẶC `stock` read; số ĐMH theo `purchase_order` read, tên NCC theo `supplier` read (mục 3.1, 7). `item_group` là tên nhóm như các màn Kho khác (mục 7). Đang lập trình máy chủ | bao-CR-810, duoc-CR-809 |
| 0.5 | 24/12/2026 | NSU209 (Agent 5, A1 giao) | Máy chủ đã lập trình (a40bb0e17, xếp dòng ba1436613). Làm việc gác mục 9 câu 2: nhận hàng theo ĐMH không tự điền đơn vị chứa hàng (Thùng, Bao, Kiện, Pallet, Lốc), báo người dùng chọn ở màn này (mục 2.3). Thay bằng 0.6 | bao-CR-810, duoc-CR-809 |
| 0.6 | 25/12/2026 | NSU209 (Agent 6 viết theo mã Agent 5, A1 chốt) | Việc B (549875858): lúc nhận hàng máy chỉ tự điền khi màn này cũng chọn sẵn đúng một đơn vị; thay phương án A của bản 0.5 (mục 2.3, bài 19-23 mục 8, mục 9 câu 2 và 4) | bao-CR-810, duoc-CR-809 |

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

A1 chạy câu ở Phụ lục A trên prod ngày 24/12/2026, chỉ SELECT.

| Câu hỏi | Prod |
|---|---|
| Tổng số mã | 7.240 |
| Mã chưa có đơn vị | 6.415 |
| ... có ít nhất một dòng ĐMH | **203** |
| ... có ít nhất một nguồn (ĐMH, Excel lịch sử cũ, sổ Misa) | **2.722** |
| ... chỉ một đơn vị | 2.691 |
| ... nhiều đơn vị khác nhau | 31 |
| ... không có nguồn nào | **3.693** |
| Một đơn vị mà tên không có trong danh mục | 0 |
| Một đơn vị thuộc nhóm đóng gói | 2 (so theo tên, xem ghi chú Phụ lục A) |

Prod giống dev: chỉ ĐMH thì quá ít (203 / 6.415), nên A1 đồng ý đọc thêm sổ giá nguồn 1 và 3. 3.693 mã không có nguồn nào điền
bằng cách điền nhanh theo nhóm (mục 3.5).

### 2.3 Hệ thống hôm nay đã tự điền đơn vị ở một chỗ

**Lúc viết bản 0.1:** khi nhận hàng theo ĐMH, hàm `stock/po_receipt_sync.py::ensure_stock_unit` thấy mã chưa có đơn vị thì **tự lấy đơn vị trên
dòng ĐMH** (nếu tên đó có trong danh mục), ghi vào Sản phẩm và để nhật ký *Máy điền đơn vị từ ĐMH ...*. Chỗ này đúng khi ĐMH ghi
*Cái*, nhưng sai khi ĐMH ghi đơn vị mua là *Thùng* mà Kho đếm theo *Chai* (mục 5). Màn gợi ý giúp người dùng chốt đơn vị **trước**
khi hàng về, nên ít mã phải đi qua đường tự điền này. Có nên đổi hàm này không: xem mục 9, câu 2.

**Luật đang chạy (bản 0.6, Việc B, 549875858):** máy chỉ tự điền khi màn *Mã chưa có đơn vị* cũng chọn sẵn đúng một đơn vị cho mã đó, tức
mọi lần mua ghi cùng một đơn vị, đơn vị có trong danh mục, không có cảnh báo nào của mục 5. Hai nơi dùng chung một hàm
(`unit_suggest.receipt_auto_unit`, đọc kết quả `build_rows`), nên không lệch nhau. Tự điền thì vẫn ghi nhật ký *Máy điền đơn vị từ ĐMH ...*.

| Mã chưa có đơn vị, các lần mua (kể cả đơn đang nhận) | Lúc nhận hàng |
|---|---|
| 5 lần đều ghi *Cái* | Máy điền *Cái*, ghi sổ kho luôn |
| Đơn đang nhận ghi *Thùng* (hoặc Bao, Kiện, Pallet, Lốc) | Không điền. Câu báo như bản 0.5: *ĐMH ghi Thùng là đơn vị đóng gói nên máy không tự điền* |
| 3 lần đều ghi *Chai* (Hộp, Gói, Lon, Túi, Bịch, Cuộn, Xô, Can cũng vậy) | Không điền. Lý do: *Chai là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì.* |
| 4 lần ghi *Cái*, 1 lần ghi *Hộp* | Không điền. Lý do: *các lần mua ghi nhiều đơn vị khác nhau (Cái, Hộp).* |
| Đều ghi *Cái*, nhưng một cặp mã NCC khai 1 Cái = 12 đơn vị tồn | Không điền. Lý do nêu quy cách đó, không nêu mã NCC |

Câu báo gồm *Mã X chưa có đơn vị tồn và máy không tự điền: <lý do>* (ca Thùng, Bao... giữ câu của bản 0.5) và phần việc phải làm, tùy đường
ghi (09f6b18be, f41d10c21). Lý do dài quá 180 ký tự thì cắt, để phần việc phải làm không bị mất. Người không có quyền `product` write thấy thêm *Bạn chưa
có quyền ghi ở màn Mã chưa có đơn vị: nhờ người khai mã chọn đơn vị.* Câu báo không nêu số đơn, tên nhà cung cấp.

| Đường ghi | Kết quả | Câu báo kết bằng |
|---|---|---|
| Thủ kho bấm **Ghi lần nhận** | Máy từ chối (400), không lưu gì | *Lần nhận này chưa được lưu: vào Kho › Mã chưa có đơn vị chọn đơn vị tồn cho mã, rồi ghi lại lần nhận.* |
| Thu mua gõ số đã nhận trên ĐMH | Số trên đơn đã lưu, phần sổ kho nằm chờ | *Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ: vào Kho › Mã chưa có đơn vị chọn đơn vị tồn cho mã, máy tự sang sổ phần chờ (nút Thử ghi lại sổ kho ở màn Nhận hàng chỉ để dự phòng). Không ghi lại lần nhận, kẻo số nhận bị cộng hai lần.* |

**Ghi đơn vị xong máy tự sang sổ phần chờ** (f41d10c21, A1 chốt): `apply` ghi đơn vị trước, rồi chạy lại từng đơn có phần nhận đang chờ của mã
vừa ghi. Đơn nào vướng thì phần đó chờ tiếp kèm lý do mới, đơn vị vừa ghi vẫn giữ, đơn khác không bị chặn. Ví dụ đơn ghi 10 *Chai*: chọn *Chai* thì
sổ kho vào 10 *Chai*; chọn *Cái* mà chưa có quy cách Chai sang Cái thì còn chờ. Trả thêm `receipt_sync` {`posted`, `pending`, `reason`} và
câu `message`: *Đã ghi đơn vị cho 3 mã. 2 lần nhận đang chờ đã sang sổ kho. 1 lần nhận còn chờ: lý do*. Màn hiện câu này là việc của giao diện
(ngày 25/12 màn còn hiện *Đã ghi N mã*). Nút **Thử ghi lại sổ kho**, lần lưu đơn, lần nhận kế của đơn là đường dự phòng.

Vì sao đổi: đơn vị tồn ghi sai thì sau khi có phiếu kho không sửa được nữa. Màn gợi ý đã coi *Chai* là chưa chắc, mà lúc nhận hàng máy lại tự
điền *Chai* thì hai nơi nói ngược nhau. Giá phải trả: mã đóng gói mua lần đầu phải có người chọn đơn vị trước khi vào sổ. Trên prod
ngày 24/12 (mục 2.2) số mã có lịch sử mua rơi vào ca này ít: 31 mã nhiều đơn vị, 2 mã một đơn vị nhóm đóng gói; chưa đếm mã có cặp mã NCC
khai quy cách. 3.693 mã chưa có nguồn nào thì tùy đơn vị trên đơn đầu tiên.

**Bản 0.5 (đã thay, giữ để tra):** ĐMH ghi đơn vị chứa hàng (`CONTAINER_UNITS`: Thùng, Bao, Kiện, Pallet, Lốc, so bằng khóa tên chuẩn) thì máy KHÔNG
tự điền; lần nhận báo *Mã X chưa có đơn vị tồn; ĐMH ghi Thùng là đơn vị đóng gói nên máy không tự điền. Vào Kho › Mã chưa có
đơn vị để chọn đơn vị tồn rồi ghi lại lần nhận*; người nhận không có `product` write (hoặc đường máy đồng bộ) thì câu thêm
*(bạn chưa có quyền ghi ở màn đó: nhờ người khai mã chọn đơn vị)*. A1 chốt phương án A: không chặn theo cả nhóm *Đóng gói*
của danh mục (nhóm đó trên dev có Chai, Hộp, Gói, Lon, Cuộn, Túi, Bịch, Xô, Can, thường chính là đơn vị tồn); lúc đó các đơn vị này vẫn
tự điền, nhật ký *Máy điền đơn vị từ ĐMH* giữ. Danh sách nằm ở một hằng số có chú thích, thêm bớt một chỗ.

## 3. Người dùng và màn hình

### 3.1 Ai dùng

| Người | Làm gì trên màn | Quyền cần |
|---|---|---|
| Phòng Sản phẩm (người khai mã) | Xem gợi ý, chọn đơn vị, **Ghi**; nhập Excel đã sửa | `product` write (ghi), `product` import (nhập Excel) |
| Kho | Xem mã nào còn thiếu trước khi nhận hàng, xuất Excel gửi Sản phẩm | `stock` read |
| Thu mua | Xem, xuất Excel, góp ý (ví dụ báo mã nào mua theo Thùng) | cần `product` write hoặc `stock` read; không có thì nhận tệp Excel từ Kho / Sản phẩm |

**Ai thấy màn (A1 chốt lại ở bản 0.4, theo đúng bản 0.2):** người có `product` write **hoặc** `stock` read. Không gác bằng `product`
read: vai *Nhân sự* của mọi nhân viên có `product` read (`seed.py` 307-309) để lập yêu cầu mua, gác bằng nó thì cả công ty thấy phân
hệ Kho (P1 của biên bản rà). Bản 0.3 ghi *`stock` read cộng `product` read*: A1 báo là nhầm, bỏ.

**Ai thấy số chứng từ và NCC:** số ĐMH chỉ hiện khi có `purchase_order` read, tên NCC chỉ hiện khi có `supplier` read. Thiếu quyền thì
cột Lý do và popup chỉ ghi *N lần mua, gần nhất ngày ...*, không có số chứng từ / không có NCC.

Không thêm khóa quyền mới: đơn vị là dữ liệu của Sản phẩm, nên ai có quyền sửa Sản phẩm (`product` write) mới được ghi. Hôm nay vai
trò *Sản xuất — Quản lý sản xuất*, *Sản xuất — Lập định mức và khai mã* và quản trị có quyền này.

### 3.2 Màn nằm ở đâu

Phân hệ **Kho**, mục menu mới **Mã chưa có đơn vị**, ngay dưới *Chi tiết một mã*. Mục hiện với người có `product` write hoặc `stock` read (mục 3.1).

Lý do đặt ở Kho, không đặt trong màn Sản phẩm: màn Sản phẩm là khu của anh Được (duoc-CR-809..825), đang sửa liên tục. Đặt màn
riêng ở Kho thì không đụng tệp của Được (mục 6.3). Người phòng Sản phẩm mở màn qua menu Kho, hoặc qua đường dẫn A1 gửi.

### 3.3 Bảng trên màn

Mỗi dòng là một mã **chưa có đơn vị tồn**, tức `stock_unit_id` trống, đúng cách Kho đọc (plan `261224-don-vi-ton-theo-id`). Mã có
chữ ĐVT mà id trống (chữ lạ, chưa khớp danh mục) cũng lên màn, kèm dòng *chữ đang ghi: X, chưa khớp danh mục*.

Không lên màn, không vào dòng đếm: mã không quản tồn (`is_stock_item = False`) và mã phí, dịch vụ (`item_role = FEE_SERVICE`), vì Kho
không lập phiếu cho chúng (luật 4). Mã ngưng dùng (`is_active = False`) mặc định ẩn, có ô lọc để hiện.

Bảng ngoài có các cột:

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
- **Đơn vị gợi ý** (Cái, Bộ, Kg...). Cách nhanh nhất với dữ liệu này: lọc *Cái*, liếc tên, rồi ghi cả loạt.
- Hiện cả mã ngưng dùng (mặc định tắt).
- Cỡ trang theo bảng chung của ERP (10 / 20 / 50 / 100), mặc định 50.

Đầu màn có dòng đếm, ví dụ: *Còn 6.415 mã chưa có đơn vị: 2.700 có gợi ý một đơn vị, 25 nhiều đơn vị, 3.690 chưa mua lần nào.*

### 3.5 Chọn và ghi

1. Người dùng tick từng dòng, hoặc bấm **Chọn nhanh các mã một đơn vị**. Nút này lấy mọi dòng kiểu 1 của **bộ lọc** (mọi trang, không
   chỉ trang đang xem), **trừ** dòng có cảnh báo đóng gói, tối đa 500 mã. Máy chủ trả danh sách id. Ví dụ: lọc *Cái* có 2.691 mã,
   bấm thì chọn 500 mã đầu, hộp xác nhận ghi *500 trong 2.691 mã*.
2. Sửa ô *Đơn vị chọn* nếu thấy gợi ý sai. Ô này là ô gõ tìm trong danh mục, chỉ dựng khi bấm vào (dựng sẵn hàng trăm ô chọn đầy
   đủ danh mục thì màn nặng).
3. Bấm **Ghi đơn vị**. Hộp xác nhận nói rõ: *Ghi đơn vị cho 120 mã. Sau khi ghi, đổi đơn vị của mã đã có tồn kho sẽ bị chặn. Ghi?*
4. Kết quả hiện ngay: *Đã ghi 118 mã. Bỏ qua 2 mã:* kèm từng lý do. Ví dụ *HH00789 vừa được người khác ghi đơn vị Chai lúc
   10:42, không ghi đè*. Dòng đã ghi biến khỏi bảng.
5. **Điền nhanh theo nhóm** (cho mã chưa mua lần nào, prod có 3.693 mã): lọc theo Nhóm hàng (ví dụ *Nắp*), tick các dòng, chọn
   một đơn vị ở ô **Điền cho các dòng đã tick** (ví dụ *Cái*), bấm Áp dụng. Máy chỉ điền ô *Đơn vị chọn* trên màn, chưa ghi gì;
   người dùng liếc lại rồi bấm **Ghi đơn vị** như bước 3. Ô này cũng dùng được cho dòng có gợi ý, nhưng không đè dòng người dùng
   đã tự chọn tay.
6. Bảng tải lại và dòng đếm tính lại theo bộ lọc: *Đã ghi 118 mã, còn 2.573 mã một đơn vị*. Người dùng bấm Chọn nhanh tiếp; 2.691 mã
   mất khoảng 6 lượt.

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
| Dòng ĐMH | `tab_po_item.unit` | ĐMH không ở `cancelled`, `rejected`, `draft`; dòng không ở `progress_status = 'cancelled'` | Đơn vị **mua** trên dòng đơn |
| Lịch sử mua cũ (Excel) | `tab_product_price_ledger`, `source_type = 1` | mọi dòng | Dữ liệu trước khi có hệ thống |
| Sổ chi tiết mua hàng Misa | `tab_product_price_ledger`, `source_type = 3` | mọi dòng | |

Không đọc:

- `PODelivery.ship_unit` (Kiện, Chuyến): đơn vị này **chỉ để tính cước**, không phải đơn vị hàng. Không bao giờ đọc, có bài
  kiểm canh. Ngược lại, dòng ĐMH hay dòng sổ giá ghi *Kiện* ở cột `unit` thì vẫn đếm: đó là đơn vị mua thật.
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

Dòng có cảnh báo:

- không được chọn sẵn;
- không bị nút **Chọn nhanh** tick;
- người dùng phải tự chọn đơn vị rồi tick.

Bản 0.1 có dấu hiệu thứ ba (*Kho từng nhận theo quy cách*, `pack_spec.latest_factors`). Bỏ ở bản 0.2: hàm đó chỉ đọc dòng phiếu có
đơn vị tồn bằng đơn vị tồn hiện nay, mà mã chưa có đơn vị tồn thì chưa có dòng phiếu nào (P5 của biên bản rà).

Trên dev hôm nay không mã nào rơi vào trường hợp này (bảng 2.1), nhưng nhóm *Chai*, *Hộp*, *Bịch* đang được khai là đóng gói nên
prod có thể có. Thành phẩm đếm theo *Chai* là đúng mà vẫn dính cảnh báo: xem câu 4 ở mục 9.

Màn **không** tự quy đổi số lượng và **không** khai quy cách. Khai quy cách vẫn ở màn mã NCC hoặc lúc Kho nhận hàng, như hiện nay.

## 6. Ghi vào đâu

### 6.1 Cột ghi

- Ghi `product.stock_unit_id = <id đơn vị>` và `updated_by`, **qua ORM**: nạp đối tượng `Product`, gán, rồi `flush`.
- Không UPDATE SQL thẳng. Lý do: `product/sync_rules.py` chạy ở `before_flush`, thấy id đổi thì chép tên chuẩn của đơn vị vào cột
  chữ `unit`, nên chữ và id luôn khớp. Đặt từ trống sang có được phép (`_check_unit_change_allowed` chỉ chặn đổi từ id này sang
  id khác).

### 6.2 Không ghi đè

- Kiểm trước từng mã: mã còn `stock_unit_id` trống, còn quản tồn, không phải phí / dịch vụ, đơn vị chọn còn trong danh mục. Không
  đạt thì vào danh sách *bỏ qua* kèm lý do.
- Đọc lại mã bằng `with_for_update()`. Hai người cùng bấm Ghi một mã thì người sau thấy đã có id và **bỏ qua**, báo *vừa được người
  khác ghi đơn vị X*. Chỉ xét id: mã có chữ mà id trống vẫn được ghi (chữ thành tên chuẩn).
- Ghi từng mã trong `begin_nested()` (savepoint). Một mã làm bộ đồng bộ ném lỗi thì chỉ savepoint của mã đó lùi, mã đó vào danh sách
  *bỏ qua*; các mã còn lại vẫn ghi. Cả lần bấm commit một lần ở cuối.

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
| `GET /api/stock/unit-suggestions` | `product` write hoặc `stock` read | Danh sách có phân trang. Lọc `q`, `item_group`, `kind` (`one` / `many` / `packaging` / `none`), `unit_id` (đơn vị gợi ý), `include_inactive`, `page_size` từ 1 tới 200 (bảng chung của ERP có 10 / 20 / 50 / 100, mặc định 50). Kèm dòng đếm ở đầu màn |
| `GET /api/stock/unit-suggestions/quick-pick` | như trên | Chọn nhanh: tối đa 500 id mã kiểu một đơn vị, không cảnh báo, theo bộ lọc; kèm tổng số mã khớp |
| `GET /api/stock/unit-suggestions/{product_id}` | như trên | Popup: đủ cột + 20 lần mua gần nhất. Lần mua từ ĐMH ngoài phạm vi `purchase_order` read chỉ được đếm ở `hidden_purchases`, không trả chi tiết (chốt 25/12/2026, ab5613183); tên NCC theo `supplier` read |
| `GET /api/stock/unit-suggestions/export` | như trên | Tệp Excel theo bộ lọc: mã, tên, đơn vị gợi ý, lý do; không giá. Lý do theo cùng luật quyền như popup |
| `POST /api/stock/unit-suggestions/import` | `product` import | Đọc tệp, trả bảng xem trước. **Không ghi** |
| `POST /api/stock/unit-suggestions/apply` | `product` write | `{items: [{product_id, unit_id}]}`, tối đa 500. Trả `{written, skipped: [{code, reason}], remaining}` (`remaining` là dòng đếm mới theo bộ lọc) |

Khai `quick-pick` và `export` **trước** `/{product_id}` trong router, nếu không FastAPI hiểu chữ đó là id và trả 422 (Agent 4).

Quyền gác màn là `product` write **hoặc** `stock` read, làm bằng một hàm gác nhỏ trong controller, không thêm khóa quyền mới.
Giao diện gác mục menu bằng cùng điều kiện. `item_group` là **tên** nhóm hàng, so không phân biệt hoa thường, giống ô lọc Phân loại của
Tồn kho / Kho tổng (`stock_matrix.py`), không phải id. Điền nhanh theo nhóm chỉ là việc trên màn, không cần đường máy chủ riêng.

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
13. Vai *Nhân sự* (chỉ `product` read) không thấy màn (403). Có `stock` read mà thiếu `purchase_order` read thì không có số ĐMH; thiếu
    `supplier` read thì không có tên NCC (lý do, popup, tệp Excel); lý do chỉ còn *N lần mua, gần nhất ngày ...*.
14. Mã `is_stock_item = False` và mã phí, dịch vụ không lên danh sách, không vào dòng đếm. Mã ngưng dùng chỉ hiện khi bật ô lọc.
15. Mã có chữ lạ mà `stock_unit_id` trống vẫn lên danh sách, kèm *chữ đang ghi*, và ghi được (chữ thành tên chuẩn).
16. ĐMH `rejected` / `draft`, dòng `progress_status = 'cancelled'` không đếm. Dòng sổ giá nguồn 1 / 3 ghi *Kiện* thì vẫn đếm.
17. Ghi 3 mã, 1 mã lỗi (đơn vị chọn vừa bị xóa khỏi danh mục): 2 mã còn lại vẫn ghi, mã lỗi có lý do.
18. Chọn nhanh theo bộ lọc trả tối đa 500 id, bỏ dòng có cảnh báo, kèm tổng số mã khớp.

Việc B (bản 0.6), ở `test/backend/test_nhan_hang_ghi_lan_nhan_cr810.py`:

19. ĐMH ghi *Chai* (nhóm đóng gói), thủ kho ghi lần nhận: 400, câu báo có lý do và tên màn, mã vẫn trống đơn vị, không có phiếu kho.
20. Mã mua theo *Hộp* và *Cái*: không tự điền, lý do nêu cả hai đơn vị, có lời nhắc *nhờ người khai mã* khi không có quyền ghi.
21. Mua đều *Cái* nhưng cặp mã NCC khai 1 Cái = 12: không tự điền, câu báo không lộ mã NCC.
22. Một đơn vị, không cảnh báo: vẫn tự điền, có đúng một dòng nhật ký.
23. *Thùng* và các đơn vị chứa hàng khác: giữ câu báo của bản 0.5.

Giao diện: bài vitest cho nút *Chọn nhanh* (bỏ dòng cảnh báo), dòng thiếu đơn vị chọn, và *nhập Excel không gọi apply*.

## 9. Câu cần A1 chốt

Mỗi câu có sẵn cách mặc định. A1 không trả lời thì làm theo mặc định.

1. **Số prod.** Xong, A1 chạy 24/12 (bảng 2.2).
2. **Hàm tự điền khi nhận hàng (`ensure_stock_unit`).** A1 chốt: **không đổi trong plan này**. Việc để sau: thôi tự điền khi đơn vị
   ĐMH thuộc nhóm đóng gói, dòng nhận báo *Mã X chưa có đơn vị; chọn ở màn Mã chưa có đơn vị*. Prod hôm nay có 2 mã một đơn vị
   thuộc nhóm đóng gói (so theo tên), nên rủi ro nhỏ. Bản 0.5 làm với đơn vị chứa hàng;
   **bản 0.6 (Việc B, A1 chốt 25/12)** làm trọn: theo đúng luật chọn sẵn của màn này (mục 2.3).
3. **Người làm giao diện.** A1 chốt Agent 2, theo hợp đồng mục 7, sau khi Agent 4 rà plan đạt.
4. **Chai, Hộp, Bịch đang thuộc nhóm đóng gói.** Thành phẩm đếm theo Chai sẽ dính cảnh báo và bị loại khỏi Chọn nhanh. Mặc định:
   giữ cảnh báo như mục 5. Từ bản 0.6 cảnh báo này cũng làm máy thôi tự điền lúc nhận hàng, nên đổi mặc định ở đây là đổi cả hai nơi. Khi có số prod (mục 2.2), nếu nhiều mã một đơn vị rơi vào nhóm này thì đổi thành chỉ cảnh báo khi có
   thêm dấu hiệu 2 (cặp mã NCC khai quy cách).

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

**Ghi chú prod 24/12/2026:** prod chưa có cột `tab_unit.category` (đi cùng bản Sản phẩm), nên dòng `mot_dv_la_bao_bi` báo lỗi
1054. A1 thay bằng so tên: `u1 IN ('thùng','bao','hộp','kiện','cuộn','bịch','lốc','pallet','can','phuy')`, ra 2 mã. Sau khi lên
2.35.0 thì câu gốc chạy được.

Câu này gộp tên đơn vị bằng `LOWER(TRIM())` và collation của MySQL, nên số *nhiều đơn vị* có thể cao hơn số trên màn một chút. Màn
gộp thêm bằng `normalize_name_key`.
