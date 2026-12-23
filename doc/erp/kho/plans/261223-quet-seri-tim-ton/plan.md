# Tìm theo số seri ở ô tìm màn Tồn kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 23/12/2026 | NSU209 (A1) | Thay bằng 0.2 | bao-CR-810 |
| 0.2 | 23/12/2026 | NSU209 (A1, chủ dự án chốt trong chat) | Giao làm | bao-CR-810 |
| 0.3 | 23/12/2026 | NSU209 (A1, chủ dự án duyệt bản vẽ trong chat) | Thêm mục 4: các chỗ seri ở trang chi tiết mã; chờ rà với mã nguồn | bao-CR-810 |
| 0.4 | 23/12/2026 | Agent 4 (rà với mã nguồn) | Thêm mục 5: bảy chỗ chỉnh sau khi rà mục 2, 4 với mã nguồn; mục 5 thắng chỗ nào khác mục 2, 4 | bao-CR-810 |

Bản 0.2: chủ dự án chốt *không cần màn mới*. Chỉ thêm điều kiện số seri vào ô tìm sẵn có; bỏ khung seri, bỏ chuyển sang màn
Số seri, bỏ luật chỉ tra khi bấm Enter của bản 0.1.

## 1. Mục đích

Quét (hoặc gõ) số seri vào ô tìm màn **Kho › Tồn kho** (và **Kho tổng**) là ra đúng mã hàng của seri đó, đúng thương hiệu; ra một
dòng thì mở luôn trang chi tiết mã sẵn có để xem lịch sử vào ra.

Ví dụ: quét *DEMO-IT004*, bảng còn một dòng HH00005 (ICARE Chanh Trà Xanh 500ml) đúng thương hiệu của seri; máy mở trang chi tiết
mã HH00005 đã lọc thương hiệu đó.

Ngoài phạm vi: mã vạch sản phẩm. Ô Mã vạch ở danh mục Sản phẩm do Được làm; có trường đó rồi cắm thêm vào cùng ô tìm (đợt sau).

## 2. Cách chạy

- Ô tìm vẫn lọc theo mã, tên hàng như cũ, **thêm**: chuỗi gõ trùng đúng một số seri trong sổ seri (bỏ khoảng trắng hai đầu, không
  phân biệt hoa thường, so như `serial_key`) thì giữ các dòng có mã và thương hiệu của seri đó. Chỉ seri trong phạm vi kho người
  xem được.
- Kết quả còn đúng **một** dòng mà chuỗi tìm là số seri thì mở `/inventory/items/<mã>?brand_id=<thương hiệu, 0 nếu chưa có>`.
  Không tự mở khi tìm theo mã, tên (giữ như cũ).
- Trang chi tiết mã nhận `brand_id` từ URL (thêm ô lọc Thương hiệu cạnh Kho, Công ty) và lọc ô số đầu trang, Số lượng ở các kho,
  Tiền trong kỳ, Hàng vào ra, Phiếu kho của mã này; bảng ĐMH không lọc.

## 3. Chia việc

| Ai | Việc |
|---|---|
| Agent 5 | Máy chủ: `q` ở bảng Tồn kho, Kho tổng (`stock_matrix._match_product`) khớp thêm số seri (tra một lần mỗi lần gọi, không tra từng dòng); trả cờ cho biết dòng khớp nhờ seri (vd `matched_serial`); `GET /api/stock/items/{code}` nhận `brand_id`. pytest |
| Agent 2 | Giao diện: một dòng khớp seri thì mở chi tiết mã kèm `brand_id`; ô Thương hiệu ở trang chi tiết mã; chữ gợi ý ô tìm thêm *số seri*; vitest; một đoạn trong bài HDSD Tồn kho |
| Agent 4 | Rà mã |
| A1 | Dựng dev, thử DEMO-IT004, DEMO-IT001, DEMO-SN005 |

## 4. Các chỗ seri ở trang chi tiết mã (bản 0.3)

Chủ dự án duyệt bản vẽ 23/12/2026 (ví dụ HH00005 vừa quét DEMO-IT004) và thêm: *dòng số seri lọc được, chỗ phiếu kho cũng vậy*.
Mọi chỗ dưới đây chỉ hiện khi mã đã từng có seri trong sổ seri; mã không seri thì trang y như cũ. Theo đúng lọc Kho, Công ty,
Thương hiệu đang chọn ở đầu trang và phạm vi kho người xem.

| Số | Chỗ | Nội dung |
|---|---|---|
| S1 | Đầu trang | Ô **Thương hiệu** (mục 2). Mở trang nhờ quét seri thì URL có `serial=<số>`: đầu trang có ô ghi số seri đó kèm nút x bỏ (bỏ thì xóa `serial`, giữ thương hiệu) |
| S2 | Ô số đầu trang | Ô mới **Có seri trong kho**: *7 / 247* (số seri đang Trong kho / tồn kho tổng đang xem), dòng phụ *3 đã ra* |
| S3 | Bảng Số lượng ở các kho | Cột **Có seri** mỗi dòng ngăn: số seri đang ở ngăn đó, kèm dải gọn (*IT004 → IT010*); 0 thì ghi *0 (chưa ghi)* |
| S4 | Khối mới **Số seri của mã này**, ngay dưới bảng Số lượng ở các kho | Bảng: Seri, Đang ở (nhãn Trong kho / Đã ra + kho), Lô, Phiếu gần nhất (link), Đối tác. Ô **lọc**: tìm seri (đúng số hoặc đầu chuỗi), trạng thái, kho. Có `serial` trên URL thì dòng đó lên đầu, có viền. Bấm dòng mở hộp lịch sử seri ngay trên trang (dùng lại hộp của màn Số seri). Phân trang như màn Số seri |
| S5 | Bảng Phiếu kho của mã này | Cột **Số seri** mỗi phiếu: seri của mã này trên phiếu, liền số gộp dải (*IT001 → IT003*), nhiều quá thì *IT001 → IT010 và 5 seri khác*, bấm mở hộp xem đủ. Ô **lọc Số seri** trên bảng: gõ một số thì chỉ còn các phiếu có seri đó (lịch sử vào ra của một cái). Có `serial` trên URL thì ô này điền sẵn |

Chia việc bản 0.3: Agent 5 máy chủ (đếm seri theo ngăn cho S2, S3; danh sách seri theo mã có lọc cho S4 — có thể dùng lại
`GET /api/stock/serials` với `product_id`; seri theo phiếu và lọc `serial` cho bảng phiếu ở `GET /api/stock/items/{code}` cho S5),
Agent 2 giao diện S1–S5 + HDSD, Agent 4 rà thiết kế với mã nguồn TRƯỚC khi làm, rồi rà mã sau.

## 5. Chỉnh sau khi rà với mã nguồn (bản 0.4)

Rà mục 2 và mục 4 với `stock_matrix.py`, `item_detail.py`, `item_flow.py`, `serial_lookup.py`, `serial_service.py`, `model.py`,
`stock-item-page.tsx`, `stock-serial-list-page.tsx` (erp-v2 124edae5d). Chỗ nào ở đây khác mục 2, 4 thì theo mục này.

| Số | Chỗ | Mã đang có | Chỉnh |
|---|---|---|---|
| R1 | Mục 2: một seri ra một mã | Khóa duy nhất sổ seri là (mã, seri): cùng một số có thể ở hai mã | Giữ các dòng của **mọi** cặp (mã, thương hiệu) có seri trùng. Ra hai dòng trở lên thì không tự mở, như tìm theo tên |
| R2 | Mục 2: cách tra | `_match_product` chạy cho từng dòng và được gọi ở nhiều chỗ, có cả ô số của chi tiết mã (`_kpi` gửi `q` = mã hàng) | Tra một lần ở `build_lookup`, `build_total_matrix`, `build_site_matrix` bằng phép so bằng trên `serial_no` (có chỉ mục `ix_tab_stock_serial_serial_no`; cột `_ci` của MySQL đã bỏ hoa thường), ra tập (mã, thương hiệu) rồi đưa vào `_match_product` qua một khóa riêng của `params`. Không tra trong `_kpi`, `sub_rows` của chi tiết mã. Không đọc cả bảng seri để so `serial_key` bằng Python |
| R3 | Mục 2: seri đã ra | Bảng Tồn kho chỉ có dòng còn tồn (`qty != 0`). Seri đã ra không còn kho (`warehouse_id` trống). Thủ kho phạm vi *của mình* lọc theo cột kho nên không thấy seri đã ra | Seri đã ra vẫn lọc theo mã, thương hiệu gần nhất của nó. Mã đã hết tồn thì bảng trống: chữ báo *Seri X đã ra khỏi kho* kèm link màn Số seri `?q=X`. Thủ kho không tra được seri đã ra: ghi rõ ở HDSD, không sửa phạm vi |
| R4 | Mục 2: lọc `brand_id` ở chi tiết mã | `sub_rows` đã lọc theo `brand_id` có trong `params` (qua `_match_product`). Chưa lọc: `_kpi` (dựng `query` riêng, không chép `brand_id`), `_ledger_query`, `transit_lines` (có sẵn tham số `brand_id`, đang truyền `None`), `_period_expense` (đọc dòng phiếu, lọc được bằng `StockDocLine.brand_id`) | Thêm ở bốn chỗ đó; `brand_id=0` là `IS NULL` như `list_serials`. Biểu đồ **Hàng vào ra** là đường riêng `GET /api/stock/items/{code}/flow` (`item_flow.py`): Agent 5 thêm `brand_id` ở đó, Agent 2 truyền vào `StockItemFlowCard` |
| R5 | S2, S4: *đã ra* khi lọc kho | Seri đã ra không có kho nên lọc theo kho là mất hết | Dòng phụ *3 đã ra* chỉ hiện khi xem ở Kho tổng. S4 lọc theo kho thì ô trạng thái chỉ còn *Trong kho*. Tử và mẫu của S2 cùng phạm vi kho, công ty, thương hiệu với ô số đang xem |
| R6 | S3, S5: dải gọn | Chưa có hàm gộp dải (`serial_posting._names` chỉ cắt *N số đầu và X số khác*) | Một hàm gộp dải ở máy chủ dùng chung S3 và S5: chỉ gộp số **liền nhau** (cùng đầu chữ, đuôi số tăng 1, như `expand_range`), trả tối đa 3 dải kèm số seri còn lại; không trả cả nghìn số. S3 đếm một câu `GROUP BY warehouse_id, brand_id, company_id` lọc `product_id`, `status = 1` (đi theo chỉ mục `uq_tab_stock_serial_product_serial`); khóa nhóm trùng khóa dòng của bảng Số lượng ở các kho (`by_company`) |
| R7 | S5: lọc seri ở bảng Phiếu kho | Bảng này là sổ kho theo kỳ (mặc định từ ngày 1 của tháng), mỗi dòng một dòng sổ, có cột Tồn sau và dòng Tồn đầu kỳ, phân trang 50 dòng | Cột Số seri: nối `StockLedger.doc_line_id` với `StockSerialLine.doc_line_id` (có chỉ mục), chỉ cho các dòng của trang đang xem. Phiếu hủy đã chép seri của phiếu gốc nên cũng hiện. Lọc `serial`: lấy danh sách dòng phiếu từ `serial_history` (đã trả `line_id`), bỏ giới hạn kỳ, lọc sau khi đã tính Tồn sau để số tồn vẫn đúng, ẩn dòng Tồn đầu kỳ |

Dùng lại, không làm mới:

- S4 dùng lại nguyên bảng màn Số seri: tách cột, ô tìm, ô trạng thái và `SerialHistoryDialog` thành một khối dùng chung cho hai
  nơi; ở trang chi tiết mã thì ẩn cột Mã hàng. `GET /api/stock/serials` đã đủ lọc `product_id`, `warehouse_id` (gồm kho con),
  `brand_id`, `company_id`, `status`, `q` (đúng số hoặc đầu chuỗi): **S4 không cần sửa máy chủ**. Dòng `serial` lên đầu: gọi thêm
  một lần `q=<seri>&product_id=` không lọc kho, ghép lên đầu trang 1, bỏ dòng trùng ở dưới.
- *Chỉ hiện khi mã đã từng có seri*: `GET /api/stock/items/{code}` trả thêm cờ `has_serials` (một câu `EXISTS` theo `product_id`),
  không phải gọi danh sách seri mới biết.
- Hiệu năng: mọi câu seri ở trang chi tiết đều lọc `product_id` trước. Sổ vài nghìn seri một mã thì S2 và S3 là hai câu đếm, S4
  phân trang ở máy chủ, S5 chỉ đọc seri của tối đa 50 dòng sổ. Không có chỗ nào phải tải hết seri của mã về giao diện.
