# Màn Lô hàng, đợt 1

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 29/12/2026 | NSU209 (A1 Điều phối) | Chủ dự án thêm: lọc theo thời gian và sắp xếp theo cột ở các bảng tồn kho (mục 5.2, 5.3) | bao-CR-810 |
| 0.2 | 29/12/2026 | NSU209 (A1 Điều phối) | Chốt mười điểm Agent 4 rà hợp đồng (mục 9) | bao-CR-810 |
| 0.1 | 29/12/2026 | NSU209 (A1 Điều phối) | Chủ dự án duyệt làm đợt 1, giao song song | bao-CR-810 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Phạm vi](#2-phạm-vi)
3. [Màn hình](#3-màn-hình)
4. [Nhập số lô trên phiếu kho](#4-nhập-số-lô-trên-phiếu-kho)
5. [Phân trang, sắp xếp, lọc thời gian ở các bảng](#5-phân-trang-sắp-xếp-lọc-thời-gian-ở-các-bảng)
6. [Hợp đồng dữ liệu](#6-hợp-đồng-dữ-liệu)
7. [Chia việc](#7-chia-việc)
8. [Điều kiện xong](#8-điều-kiện-xong)
9. [Điểm đã chốt sau khi rà hợp đồng](#9-điểm-đã-chốt-sau-khi-rà-hợp-đồng)

## 1. Mục đích

Hôm nay muốn biết kho A có bao nhiêu lô, hay một mã có bao nhiêu lô, phải đi vòng qua Báo cáo kho, mẫu KB05. Làm xong đợt này thì:

- mở menu Kho, bấm **Lô hàng** là thấy các lô còn hàng; chọn kho là biết kho đó có bao nhiêu lô;
- mở chi tiết một mã là thấy **Các lô của mã này**;
- lập phiếu nhập chỉ cần gõ số lô, máy tự tìm hoặc tạo lô;
- bảng dài ở trang chi tiết không kéo mãi mới hết.

## 2. Phạm vi

Đợt 1 chỉ gom lại và cho nhập nhanh hơn, **không đổi cách tính tồn, không đổi cách máy lấy lô**, không thêm cột vào bảng lô.

Không làm đợt này: trạng thái *Chờ kiểm, Dùng được, Lỗi* của lô ([Quản theo lô](../261225-quan-theo-lo/plan.md), đợt 2 và 3); nối lô nguyên liệu, bên nhận, mã truy xuất, QR; bảng lô ở trang Sản phẩm của phân hệ Sản xuất (chờ chủ dự án nói phần điều chỉnh Sản phẩm); chặn khi thiếu số lô.

## 3. Màn hình

### 3.1 Danh sách Lô hàng

Menu Kho, nhóm *Tồn kho*, sau *Tồn kho*. Quyền xem tồn kho như KB05.

- Bốn ô số: **Lô còn hàng**, **Sắp hết hạn (30 ngày)**, **Đã hết hạn**, **Không dùng được**. Bấm ô nào thì lọc theo ô đó. Số theo đúng bộ lọc kho, công ty, mã đang chọn.
- Mỗi lô **một dòng**, dù nằm ở mấy kho. Cột: Số lô, Mã hàng, Tên hàng, Nơi làm ra, Ngày sản xuất, Hạn dùng (kèm số ngày còn, màu như màn một kho), Tồn và đơn vị, Đang ở (tên kho; từ hai kho trở lên ghi *2 kho*, rê chuột thấy từng kho), Số seri, Tình trạng.
- Lọc: ô tìm (số lô, mã, tên hàng), Kho, Công ty, Nơi làm ra, Tình trạng, tick *Gồm lô đã hết hàng*. Chọn kho vật lý thì gồm mọi ngăn của kho; cột Tồn chỉ tính kho đang chọn.
- Sắp xếp mặc định: hạn dùng gần nhất trước, chưa ghi hạn nằm cuối. Không hiện tiền. Bấm dòng mở chi tiết, không có cột thao tác. Xuất Excel dùng KB05 đang có, đặt đường dẫn sang KB05 với cùng bộ lọc.

### 3.2 Chi tiết một lô

Trang riêng, các thẻ xếp dọc:

1. **Thông tin lô**: số lô, mã và tên hàng, nơi làm ra, ngày sản xuất, hạn dùng, số CAS, dùng được, ghi chú Lab, ghi chú. Nút *Sửa* mở đúng hộp Chi tiết lô đang có, cùng quyền và luật.
2. **Đang ở đâu**: kho, ngăn, tình trạng hàng, thương hiệu, công ty, tồn, số seri; dòng Tổng.
3. **Số seri của lô** (chỉ hiện khi có).
4. **Phiếu kho của lô**: ngày, số phiếu, lý do, nhập, xuất, tồn sau của lô, kho; bấm số phiếu mở phiếu.
5. **Lịch sử thao tác** của lô.

### 3.3 Các lô của mã này

Thẻ mới ở *Chi tiết một mã* của Kho, ngay sau thẻ *Số lượng ở …*. Theo đúng ô Đang xem tại, Công ty, Thương hiệu. Cột: Số lô, Nơi làm ra, Hạn dùng, Kho, Tồn. Đầu thẻ ghi *2 lô còn hàng*. Dòng cuối **Chưa ghi lô** là phần tồn không gắn lô, để tổng của thẻ bằng tồn của mã. Mã chưa có lô nào thì ghi *Mã này chưa ghi lô nào*. Bấm dòng mở chi tiết lô.

## 4. Nhập số lô trên phiếu kho

**Đang có:** ô Lô ở phiếu nhập cho chọn lô cũ, hoặc gõ số mới, điền ngày rồi bấm *Tạo lô …*. **Đổi:** gõ thẳng số lô vào ô rồi nhấn Enter hoặc rời ô.

| Gõ số lô | Máy làm |
|---|---|
| Trùng một lô đã có (không phân biệt chữ hoa, chữ thường), nơi làm ra không chọi với phiếu | Gắn lô đó, hiện hạn dùng |
| Trùng số nhưng của nơi làm ra khác, hoặc ở nhiều nơi làm ra | Hiện các lô trùng để chọn, kèm lựa chọn *Tạo lô mới cho nơi này*; không tự đoán |
| Chưa có | Gắn nhãn *Lô mới*, hiện ô Ngày sản xuất, Hạn dùng (không bắt buộc); lưu phiếu thì máy tạo lô |
| Gần giống một lô đã có (chỉ khác dấu gạch, dấu chấm, khoảng trắng) | Nhắc *Có phải lô L-0512 không?*, người dùng quyết |
| Để trống | Không lô, như cũ |

- Chỉ áp cho phiếu **nhập** và dòng tăng của điều chỉnh. Phiếu **xuất, chuyển** chỉ chọn lô đang có hàng, gõ số không có thì báo *Kho này không có lô …*, không tạo lô.
- Nhận hàng theo ĐMH và lần nhập của Đơn hàng sản xuất đã nhập số lô thẳng, giữ như cũ.
- Lô mới tạo lúc lưu phiếu, không tạo lúc đang gõ, để gõ sai rồi xóa thì không để lại lô rác.

## 5. Phân trang, sắp xếp, lọc thời gian ở các bảng

### 5.1 Phân trang

Áp cho *Chi tiết một mã* và trang chi tiết lô: *Phiếu kho của mã này*, *Số lượng ở …*, *Các lô của mã này*, *Số seri của mã này*, *Đơn mua hàng có mã này*, *Phiếu kho của lô*.

- Mặc định **10 dòng** một trang, chọn được 10, 20, 50. Dưới bảng ghi *1–10 trong 247*, nút trước, sau và số trang; dùng thành phần phân trang chung của ERP.
- Bảng dữ liệu nhiều (phiếu kho, seri, lô) phân trang ở **máy chủ**. Đổi trang chỉ tải lại bảng đó, không nhảy về đầu trang.
- *Phiếu kho của mã này* bỏ *Xem cũ hơn / Xem mới hơn*; trang 1 là phiếu mới nhất; cột *Tồn sau* phải đúng ở mọi trang. Đổi bộ lọc thì về trang 1.
- Bảng từ 10 dòng trở xuống thì không hiện thanh phân trang. Dòng Tổng luôn là tổng của tất cả, không phải của trang.

### 5.2 Sắp xếp theo cột

Bấm tiêu đề cột: tăng, giảm, rồi về mặc định; dùng tiêu đề sắp xếp của bảng dữ liệu chung. Bảng phân trang ở máy chủ thì **máy chủ sắp xếp trên toàn bộ**, không chỉ trong trang; đổi cách sắp xếp thì về trang 1. Giá trị trống luôn nằm cuối. Bằng nhau thì xếp tiếp theo id để trang không nhảy dòng.

| Bảng | Cột sắp xếp được | Mặc định |
|---|---|---|
| Danh sách Lô hàng | Số lô, Mã hàng, Ngày sản xuất, Hạn dùng, Tồn | Hạn dùng gần trước |
| Các lô của mã này | Số lô, Nơi làm ra, Hạn dùng, Kho, Tồn | Hạn dùng gần trước |
| Phiếu kho của mã, của lô | Ngày, Số phiếu, Nhập, Xuất | Ngày mới trước |
| Số lượng ở … và ngăn riêng | Kho, Tồn, Vào gần nhất | Như hiện nay |
| Số seri của mã, của lô | Seri, Lô, Lần đi gần nhất | Như hiện nay |
| Đơn mua hàng có mã này | Ngày đặt, Số đơn, Còn về | Ngày mới trước |
| Kho tổng, Tồn tại kho này | Mã, Tên, các cột số | Như hiện nay |

Cột **Tồn sau** không sắp xếp được: nó là số tồn ngay sau phiếu đó theo thứ tự thời gian. Sắp theo cột khác thì *Tồn sau* của từng phiếu vẫn giữ nguyên số, dưới bảng ghi *Tồn sau tính theo thứ tự ngày*. Dòng *Tồn đầu kỳ* chỉ hiện khi đang xếp theo ngày.

### 5.3 Lọc theo thời gian

Dùng ô chọn khoảng ngày chung, có sẵn *Tháng này, Tháng trước, 90 ngày, Năm nay, Tự chọn* và nút xóa. Khoảng đang chọn nằm trên đường dẫn để gửi cho người khác mở ra y như vậy.

| Bảng | Lọc theo ngày gì |
|---|---|
| Phiếu kho của mã, của lô | Ngày phiếu. Trang chi tiết mã đang có một ô khoảng ngày: dùng chung một giá trị, không để hai ô chọi nhau; ô phải nằm ngay trên bảng |
| Danh sách Lô hàng | Hai ô: *Hạn dùng* và *Ngày sản xuất* |
| Đơn mua hàng có mã này | Ngày đặt |
| Số seri | Ngày của lần đi gần nhất |
| Tồn kho, Kho tổng, Số lượng ở … | Là số tồn hiện tại nên không lọc theo kỳ. Màn *Tồn kho* thêm ô *Nhập gần nhất* (từ, đến) để tìm hàng mới về hoặc nằm lâu. Muốn tồn tại một ngày cũ thì dùng báo cáo KB03 |

## 6. Hợp đồng dữ liệu

**Chung cho mọi đường có phân trang (0.3):** thêm `sort` (tên cột, có dấu trừ là giảm; tên ngoài danh sách thì 400; riêng hai màn cũ *Tồn kho*, *Kho tổng* về cách xếp mặc định như trước và trả lại cách xếp đang dùng, để đường dẫn đã lưu không hỏng) và khoảng ngày `date_from, date_to` (tính cả hai đầu). `lot-list` dùng `exp_from, exp_to, mfg_from, mfg_to`. Màn *Tồn kho* thêm `last_in_from, last_in_to`.

Quyền `stock.read`, cùng phạm vi công ty và kho với KB05. Lô ngoài phạm vi trả 404. Không trả tiền ở mọi đường dưới đây.

**`GET /api/stock/lot-list`**: `q, warehouse_id, company_id, supplier_id, product_id, state (in_stock | expiring | expired | unusable | no_expiry), include_empty, sort, page=1, page_size=20 (tối đa 100)`

```json
{"items":[{"id":12,"lot_no":"DEMO-L01","product":{"id":5,"code":"NAP0070","name":"...","unit":"Cái"},
 "supplier":{"id":9,"name":"..."},"mfg_date":null,"exp_date":"2027-01-10","days_left":12,"qty":297,
 "sites":[{"id":5,"name":"Dego Cần Thơ","qty":297}],"site_count":1,"serial_count":0,"is_usable":true}],
 "total":8,"page":1,"page_size":20,
 "summary":{"in_stock":8,"expiring":2,"expired":1,"unusable":0}}
```

**`GET /api/stock/lots/{id}/detail`**: các ô của `GET /lots/{id}` cộng `qty_total`, `balances[] {site, warehouse, condition, condition_label, brand, company, qty, counted, serial_count}` (dòng Chờ hủy, Giữ hộ vẫn liệt kê, `counted: false`; `qty_total` chỉ cộng dòng `counted`), `can_edit`.

**`GET /api/stock/lots/{id}/moves?page&page_size=10`**: `items[] {id, doc_id, doc_code, doc_date, reason, warehouse, qty_in, qty_out, counted, balance_after}` (`id` là id dòng sổ, khóa dòng duy nhất vì phiếu chuyển ra hai dòng cùng `doc_id`), mới nhất trước, `total`. `sort`: `doc_date` (mặc định `-doc_date`), `doc_code`, `qty_in`, `qty_out`, có dấu trừ là giảm; `balance_after` theo thứ tự thời gian, không đổi khi lọc ngày hay sắp theo cột khác.

**`GET /api/stock/items/{product_code}/lots?warehouse_id&company_id&brand_id&page&page_size=10`**: `items[] {lot_id, lot_no, supplier, exp_date, days_left, warehouse, qty}`, `total`, `lot_count`, `no_lot_qty`, `total_qty`.

**`GET /api/stock/lots/match?product_id&lot_no&supplier_id`** (Agent 3): `exact[]`, `similar[]`, mỗi mục `{id, lot_no, supplier, exp_date}`; màn gọi khi rời ô để nhắc, không gọi từng phím.

**Bảng phiếu của mã:** đường chi tiết mã đang có nhận `page, page_size`; tách riêng thành đường chỉ trả bảng phiếu để đổi trang không tính lại cả trang.

**Dòng phiếu kho:** khi lưu, dòng nhập nhận thêm `lot_no, lot_mfg_date, lot_exp_date` lúc `lot_id` trống. Máy chủ tìm theo mã và số lô đã chuẩn hóa, luật ở mục 9 điểm 1 và 3; không quyết được thì 409 `lot_ambiguous` kèm `line_no` và `candidates[]`, người dùng chọn xong thì màn gửi `lot_id` hoặc `lot_create_new: true`. Phiếu xuất, chuyển gửi `lot_no` không có hàng thì 400 nêu dòng.

## 7. Chia việc

| Ai | Làm | Tệp chính |
|---|---|---|
| Agent 5 (máy chủ) | `lot-list`, `lots/{id}/detail`, `lots/{id}/moves` | `stock/lot_controller.py`, tệp dịch vụ mới cho danh sách lô |
| Agent 3 (máy chủ) | Lưu phiếu nhận `lot_no`; `items/{code}/lots`; phân trang, sắp xếp, lọc ngày bảng phiếu, seri, ĐMH ở chi tiết mã; `last_in_from/to` và sắp xếp cho Tồn kho, Kho tổng; dữ liệu thử | `stock/doc_service`, `stock/lot_service.py`, `stock/item_detail.py`, tệp seed |
| Agent 2 (màn hình) | Menu, danh sách Lô hàng, trang chi tiết lô; sắp xếp ở Kho tổng, ô *Nhập gần nhất* ở Tồn kho | trang mới, `routes.tsx`, menu Kho |
| Agent 6 (màn hình) | Thẻ *Các lô của mã này*, phân trang, sắp xếp, lọc ngày các bảng chi tiết mã và màn một kho, ô Lô gõ thẳng trên phiếu; HDSD | `stock-item-page.tsx`, `stock-lot-picker.tsx`, tài liệu 09 và seed |
| Agent 4 (kiểm thử) | Phiếu kiểm viết trước, rà từng phần, bấm thật trên dev | phiếu kiểm trong thư mục này |
| A1 | Khóa hợp đồng, dựng dev, báo chủ dự án | plan này |

Màn hình dựng trước bằng dữ liệu mẫu theo mục 6. Muốn đổi hợp đồng thì sửa mục 6 trước rồi nhắn bên kia.

## 8. Điều kiện xong

1. Tổng tồn các lô cộng *Chưa ghi lô* bằng tồn của mã, ở mọi kho và mọi bộ lọc.
2. Số lô đếm ở màn Lô hàng bằng số lô khác nhau của KB05 cùng bộ lọc.
3. Người chỉ có một kho hoặc một công ty không thấy lô, tồn, phiếu của nơi khác, kể cả gõ thẳng đường dẫn.
4. *Tồn sau* ở mọi trang của bảng phiếu khớp sổ giao dịch KB02.
5. Hai người cùng lưu phiếu với một số lô mới chỉ ra một lô (kiểm trên MySQL).
6. Tốc độ với 50.000 lô và 1 triệu dòng sổ: danh sách dưới 300 ms, tối đa 8 câu truy vấn; đổi trang một bảng dưới 200 ms.
   **Số đo 29/12 (Agent 5, mã c8a071262, MySQL 8.4, 50.000 lô, 75.000 dòng tồn, 1 triệu dòng sổ; lần chậm thứ hai trong năm lần):**

   | Đường | Thời gian | Số câu |
   |---|---|---|
   | Danh sách trang 1, mặc định | 229 ms | 7 |
   | Danh sách trang 500 (đổi trang) | 237 ms | 7 |
   | Danh sách sắp theo Tồn giảm / ngày sản xuất giảm | 298 / 214 ms | 7 |
   | Danh sách lọc một kho / sắp hết hạn / khoảng hạn | 84 / 173 / 199 ms | 7-9 |
   | Chi tiết một lô | 5 ms | 7 |
   | Phiếu kho của lô (3.000 dòng sổ), trang 1 / trang 300 / sắp theo Xuất / lọc ngày | 20-32 ms | 3 |

   Đổi trang danh sách khoảng 230 ms, chưa đạt mốc 200 ms. Lý do: mỗi lần gọi vẫn cộng tồn theo lô hai lần trên toàn bộ dòng tồn,
   một cho bốn ô số, một cho trang (khoảng 95 ms mỗi lần, đã có chỉ mục phủ `stock830`). Thử gộp bốn ô vào câu lấy trang bằng hàm
   cửa sổ thì chậm hơn nhiều (1,4 giây) nên bỏ. Cách còn lại là thêm tham số bỏ bốn ô số khi chỉ đổi trang, khi đó màn phải giữ số
   cũ. A1 chốt 29/12 **giữ 230 ms, chưa thêm tham số**: 50.000 lô còn xa dữ liệu thật (dev đang dưới mười lô), khi nào chậm thật mới làm.
7. Sắp xếp và lọc ngày đúng trên toàn bộ dữ liệu, không chỉ trang đang xem; đi hết các trang thì không trùng, không sót dòng.
8. Phiếu kho, nhận hàng, seri, máy chọn lô chạy y như cũ; bài kiểm cũ không đỏ.
9. Dữ liệu thử trên dev đủ ca: một lô ở hai kho; một mã nhiều hơn 10 lô; hết hạn, sắp hết hạn, chưa ghi hạn; không dùng được; hết hàng; hai nơi làm ra trùng số lô; lô có seri; mã có phần chưa ghi lô; mã có hơn 30 phiếu. Kèm bảng tra và bài bấm thử.

## 9. Điểm đã chốt sau khi rà hợp đồng

1. **Thế nào là cùng một số lô.** Bỏ khoảng trắng hai đầu, gộp khoảng trắng giữa, không phân biệt hoa thường: giống nhau là **cùng lô** (đúng cách `lot_service` và khóa duy nhất đang chạy). Bỏ hết ký tự không phải chữ, số mà giống nhau thì là **gần giống**, chỉ nhắc.
2. **Cột Tồn của lô** tính đúng như tồn của mã ở *Chi tiết một mã*: không gồm ngăn Chờ hủy, Giữ hộ. Lô chỉ còn hàng ở hai ngăn đó thì coi là hết hàng, chỉ hiện khi tick *Gồm lô đã hết hàng*. Thẻ *Đang ở đâu* của chi tiết lô vẫn liệt kê mọi ngăn, hai ngăn đó ghi *không tính vào tồn*. So với KB05 thì bỏ hai ngăn đó ra rồi mới so.
3. **Nơi làm ra.** Phiếu có nhà cung cấp X: có lô đúng (mã, số lô, X) thì gắn; chỉ có lô của nơi khác hoặc lô chưa ghi nơi làm ra thì hỏi: dùng lô đó, hay tạo lô mới cho X. Phiếu không có nhà cung cấp: đúng một lô thì gắn, từ hai lô thì hỏi.
4. **Ngoài phạm vi** là không có dòng tồn và không có dòng sổ nào trong phạm vi xem tồn của người đó. Trả 404 ở ba đường mới và ở cả `GET /lots/{id}` đang có; riêng lô chưa có dòng sổ thì người tạo ra nó vẫn mở được, như `GET /lots`. Người có phạm vi xem tồn toàn hệ mở được mọi lô, kể cả lô chưa có dòng sổ (A1 đồng ý 29/12).
5. **Bốn ô số** tính theo mọi bộ lọc, trừ *Tình trạng* và *Gồm lô đã hết hàng*.
6. **Sắp hết hạn** là còn từ 0 tới 30 ngày, không gồm lô đã hết hạn. So với KB05 thì trừ phần đã hết hạn.
7. **Phiếu kho của lô** theo cùng luật với *Phiếu kho của mã này*, chỉ thêm điều kiện lô. *Tồn sau* là tồn của lô trên các kho người xem thấy, tính như ô tồn của lô (chốt 2): không gồm Chờ hủy, Giữ hộ. Dòng chỉ chạm hai ngăn đó vẫn liệt kê, mang `counted: false`, Tồn sau không đổi; dòng mới nhất bằng `qty_total` của chi tiết lô. Bảng phiếu của mã dùng cùng luật, cùng hàm `counted_rows` (A1 giao L-4, 29/12). Phiếu chuyển giữa hai kho hiện hai dòng.
8. **Lúc tạo lô.** Tạo lúc lưu nháp. Xóa nháp, hoặc đổi dòng sang lô khác, thì máy xóa lô cũ khi nó chưa có dòng sổ và không còn dòng phiếu, lần nhận nào trỏ tới. Có chỗ khác vừa dùng thì để yên, không báo lỗi.
9. **Xuất Excel** sang KB05 chỉ mang theo Kho, Công ty, Mã hàng, Số lô; tên nút là *Xem và xuất ở KB05*. Không thêm ô lọc cho KB05 đợt này.
10. **Các lô của mã này:** mỗi dòng là một lô ở một kho vật lý. Dòng *Chưa ghi lô* và dòng Tổng nằm ở chân bảng, trang nào cũng thấy. `sort` của `lot-list`: mười giá trị, năm cột của mục 5.2, mỗi cột tăng và giảm (thêm dấu trừ): `exp_date` (mặc định), `lot_no`, `product_code`, `mfg_date`, `qty`.
11. **Nhắc trùng số lô** (`lots/match` và hộp hỏi lúc lưu) liệt kê lô cùng số ở mọi kho, mọi công ty, vì khóa lô dùng chung cả hệ. Chỉ trả số lô, ngày, nơi làm ra; chỉ khi gửi đủ số lô; chỉ cho người được lập, sửa phiếu kho hoặc nhận hàng.
