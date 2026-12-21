# Biên bản rà thiết kế Lô, hạn dùng và số seri

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (agent rà độc lập, A1 giao) | Hiệu lực, chờ người thiết kế sửa | bao-CR-810 |

## 1. Phạm vi và cách rà

Rà bản thiết kế [08 Lô, hạn dùng và số seri](../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) bản 0.1 và
[kế hoạch 261221](../plans/261221-lo-han-dung-so-seri/plan.md), commit 55c1732a4 (có trên `origin/erp-v2`), so với mã nguồn
`erp-v2` ở c1fb226c9. Đọc: tệp 01, 05, 06, 07 của bộ thiết kế sổ kho; luật `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md`;
mã `stock/` (`model.py`, `doc_service.py`, `posting_service.py`, `rules.py`, `receipt_split_service.py`, `po_receipt_sync.py`,
`opening_import.py`, `report_service.py`, `report_controller.py`, `count_service.py`, `transit_receive_service.py`,
`scrap_service.py`), `goods_receipt/receiving_*.py`, `product/model.py`, `product/schema.py`, màn `frontend-v2/src/modules/inventory/`.
Chạy thử trên DB local `dego-erp`: 0 mã bật `track_lot`, 0 mã có `shelf_life_days`, 0 lô, 14 dòng tồn còn hàng đều không lô.

Ký hiệu `08:270` là dòng 270 của tệp 08; đường dẫn mã tính từ `backend/app/modules/`.

## 2. Kết luận

**SỬA RỒI LẬP TRÌNH.** Móng lô có sẵn và thiết kế đọc đúng phần lớn mã (khóa dòng tồn có lô, đi đường chép lô, kiểm kê theo lô).
Ba chỗ người thiết kế đề nghị soi đều có lỗi phải sửa trước khi viết mã: (a) đặt sai chỗ trong `doc_service`, (b) chưa khóa dòng
seri nên một seri vẫn vào hai nơi được, (c) tách dòng phiếu nhập làm vỡ ba chỗ màn Nhận hàng đang giả định một phiếu một dòng.
Đợt L1 (lô) làm được ngay sau khi sửa C1, C2 và các điểm nên sửa của L1; đợt L2 (seri) nên để sau (G4).

## 3. Phát hiện

### 3.1 Chặn

| Số | Chỗ trong thiết kế | Bằng chứng trong mã | Đề xuất |
|---|---|---|---|
| C1 | (a) Tách dòng theo hạn gần trước *trong bước lưu dòng của `doc_service`* (08:270, plan L1.3) | `create_doc` gọi `_sync_lines` (`stock/doc_service.py:340`) **trước** `apply_reason_bins` (343, đổi kho vật lý thành ngăn đi), `route_via_transit` (344) và `apply_sub_conditions` (345, đổi tình trạng theo ngăn); `update_doc` cùng thứ tự (391 rồi 393 đến 396). Lúc `_sync_lines` chạy, phiếu xuất lập ở kho vật lý vẫn mang id kho vật lý, mà dòng tồn chỉ nằm ở ngăn: hỏi tồn theo lô sẽ ra 0, không tách được hoặc tách sai tình trạng | Tách bằng một bước riêng (vd `fill_lots_by_expiry(db, doc)`) gọi **cuối** `create_doc` / `update_doc`, sau `apply_transfer_kind`, trước `_refresh_counts`. Tách trong đúng khóa dòng tồn của dòng (công ty, ngăn, mã, thương hiệu, tình trạng, chủ hàng), chỉ đổi lô |
| C1b | (a) Phạm vi luật L2: *dòng làm giảm tồn của mã quản lô mà trống lô* (08:179) | Nhiều đường lập dòng giảm tồn không qua tay người chọn lô: trả nhà cung cấp có `ref_line_id` trỏ dòng nhập gốc (`posting_service.py:585-590`, giá theo dòng gốc); phiếu mã 3 tự sinh từ phần chênh ĐMH (`po_receipt_sync`); dòng nhận của chuyến (`transit_receive_service.py:82-84` đã chép `to_lot_id`); dòng đếm của phiếu điều chỉnh (`count_service.py:110-117` đã theo lô); phiếu hủy (`posting_service.py:972-973`) | Ghi rõ L2 **chỉ** áp cho dòng xuất, chuyển, điều chỉnh giảm gõ tay. Dòng có `ref_line_id` lấy lô của dòng gốc; phiếu `is_auto`, phiếu hủy, dòng đếm, dòng do nút Nhận hàng lập: không tách |
| C1c | (a) Thứ tự chọn lô (3.3), cờ *quản lô* là điều kiện | Không nói dòng tồn **không lô** (`lot_key = 0`, tồn cũ trước khi bật cờ, mục 4 cho phép giữ) xếp ở đâu. Tắt cờ khi còn tồn theo lô (08:168): dòng xuất trống lô sẽ trừ khóa `lot_id NULL`, gặp luật 7 *Không đủ tồn* dù kho còn hàng | Dòng không lô xếp **trước** (hàng cũ nhất). L2 chạy khi khóa dòng tồn của mã ở ngăn đó có tồn theo lô, **không phụ thuộc cờ** |
| C1d | (a) Tách một dòng thành nhiều dòng | Dòng có `entry_qty`, `entry_factor` (`model.py:173-175`), `sale_amount`, `reservation_id`, `qty_requested`, tệp đính kèm theo dòng. Dòng trống lô sau khi máy chọn dòng tồn không lô vẫn là `lot_id NULL`, không phân biệt được *chưa chọn* với *đã chọn không lô*, nên mỗi lần lưu lại tách lại. Tồn đổi giữa lúc lưu và lúc xác nhận thì lô máy chọn hết hàng, luật 7 chặn | Ghi rõ cách chia: dòng tách bỏ đơn vị giao dịch (ghi theo đơn vị tồn) hoặc chia `entry_qty` theo tỷ lệ; chia `sale_amount`; giữ `reservation_id`. Thêm cờ dòng *lô do máy chọn* (`lot_auto`, Boolean) để: lưu lại không tách lại dòng người đã chọn; lúc xác nhận dòng `lot_auto` thiếu tồn thì máy chọn lại dưới khóa, hoặc câu báo nói rõ *lưu lại phiếu để máy chọn lại lô* |
| C1e | (a) Mâu thuẫn tài liệu đã chốt | Tệp 01 mục 4.3 (`01-co-so-du-lieu-so-kho.md`, bảng luật dưới dòng 327): *Phiếu xuất sinh từ đơn: hệ thống không tự chọn lô; người phụ trách chọn, màn gợi ý lô hết hạn trước*; cùng bảng: mã bật `track_lot` thì dòng tăng tồn *phải có lô* | Điểm tự quyết 1 và 2 đổi luật đã chốt: ghi vào tệp 01 cùng lúc (sửa hai dòng đó) và nêu trong mục 10 là *đổi luật tệp 01*, để chủ dự án gật một lần |
| C2 | (c) `record_receipt` tách dòng phiếu nhập theo lô (08:264, plan L1.4) | Ba chỗ của màn Nhận hàng giả định **một phiếu một dòng**: (1) `summarize_deliveries` duyệt từng cặp (dòng, phiếu) và `count += 1` mỗi dòng (`stock/po_receipt_sync.py:892-903`): phiếu hai lô thành hai lần nhận, hai nút Hủy cùng một phiếu, số lần nhận sai; (2) `correct_receipt` chặn phiếu nhiều dòng (`goods_receipt/receiving_service.py:804`) nên *Sửa số nhận* hỏng với mọi lần nhận có hai lô; (3) `correct_receipt` dựng lại `ReceiptIn` không có lô (835-836), lần nhận mới mất số lô thật, rơi vào lô máy đặt | Gom theo `doc_id` trong `summarize_deliveries` (cộng số các dòng của một phiếu). `correct_receipt`: nhận phiếu nhiều dòng cùng `source_line_id`, chép lô sang lần ghi mới (hoặc để hộp *Sửa số nhận* sửa từng lô). Thêm bài kiểm cho cả ba |
| C2b | (c) Tìm hoặc tạo lô trong `record_receipt` | `record_receipt` chỉ bắt `SyncError` quanh bước lập phiếu (`receiving_service.py:646-651`). Hai thủ kho cùng ghi lô mới trùng (mã, số lô, nơi làm ra): bên sau gặp `IntegrityError` của `uq_tab_stock_lot_product_lot_supplier` (`stock/model.py:62`), trả 500. Luật đầu `posting_service.py:10` cấm savepoint, lùi là lùi cả giao dịch | Tạo lô bằng một giao dịch ngắn riêng, commit trước bước lập phiếu (lô thừa không hại); gặp trùng khóa thì lùi giao dịch đó và đọc lại lô. Số lô chuẩn hóa trước khi tìm (G6) |
| C3 | (b) Đổi chỗ seri trong giao dịch xác nhận; S4, S5 *làm lại lúc xác nhận với số liệu mới nhất* (08:245-247) | Thiết kế không nói khóa dòng seri. Hai phiếu nhập cùng seri đã xuất (khách trả) vào hai kho khác nhau đụng hai khóa dòng tồn khác nhau, không chờ nhau; cả hai đọc seri *Đã xuất*, cả hai qua S4, dòng tồn hai nơi cùng +1, seri chỉ một chỗ. Khóa duy nhất (`product_id`, `serial_no`) chỉ chặn trùng dòng, không chặn trùng chỗ. Luật đầu `posting_service.py:7-8`: đọc thường trên MySQL không thấy phiếu người khác vừa ghi | Ghi rõ: sau khi khóa dòng tồn, đọc seri của phiếu bằng `with_for_update()` theo thứ tự cố định (`product_id`, `serial_no`); seri mới chèn mà trùng khóa thì `_Retry`; kẹt khóa 1213 đã có đường chạy lại (`check_lock_error`). Xem trước đọc không khóa |
| C3b | (b) S2 thiếu seri chỉ cảnh báo, và bài canh *seri Trong kho không vượt số tồn* (08:252-253) | Thiết kế không nói dòng **xuất** thiếu seri thì seri nào rời kho. Seri không chọn vẫn *Trong kho* trong khi dòng tồn đã giảm: bài canh đỏ ngay ca đầu. Thêm các đường máy tự lập dòng không có seri: ghi nhận nội bộ (`stock/controller.py:331`), chuyển hủy (`scrap_service.py:62-63`), nhận chuyến (`transit_receive_service.py:82-84`), phiếu hủy (`posting_service.py:1114-1116` chỉ chép `_COPY_LINE_FIELDS`) | Chọn một trong hai và ghi vào 08: (i) dòng giảm tồn của mã quản seri thì máy tự lấy seri cũ nhất của đúng khóa dòng tồn cho phần thiếu, cảnh báo *máy chọn seri*; hoặc (ii) đổi bài canh thành *seri Trong kho không vượt tồn + số đã xuất thiếu seri*. Liệt kê từng đường tự lập dòng và nói seri đi theo thế nào |
| C3c | (b) Hủy phiếu trả seri về `prev_snapshot` (08:194, 08:243) | `prev_snapshot` chỉ ghi *chỗ đứng và tình trạng*. Thiếu `last_doc_id`, `last_doc_line_id`, `last_partner_id`, `lot_id`: hủy phiếu sau thì S7 của phiếu trước đọc `last_doc_id` sai. Seri do chính phiếu nhập tạo (snapshot trống) hủy xong thành gì: trạng thái 4 *Đã hủy* chưa được định nghĩa (08:227). Phiếu nhập tách theo ngăn chuyển dòng sang phiếu con (`receipt_split_service.py:146`, `line.doc_id = child.id`), cột `doc_id` của bảng nối bị lệch | Snapshot ghi đủ mọi cột chỗ đứng + ba cột `last_*` + `lot_id`. Định nghĩa: hủy phiếu tạo seri thì seri về trạng thái *Chưa nhập* (hoặc giữ dòng, `status` riêng), không xóa vì bảng nối trỏ tới. Bỏ cột `doc_id` của `tab_stock_serial_line` (đọc qua `doc_line_id`) hoặc cập nhật nó ở `_split_once` |

C3 đến C3c chỉ chặn đợt L2. Nếu theo G4 để L2 lại thì ghi ba điểm này vào 08 làm việc phải giải trước khi mở L2.

### 3.2 Nên sửa

| Số | Chỗ trong thiết kế | Bằng chứng trong mã | Đề xuất |
|---|---|---|---|
| N1 | L1 *cảnh báo* khi máy đặt lô (08:178) | Mọi cảnh báo phải bấm *đã đọc* mới xác nhận được: `if errors or (warnings and not acknowledged)` (`posting_service.py:913`). Phiếu nhập tay nào thiếu số lô cũng bị hỏi | L1 là **ghi chú** trên dòng (chữ dưới ô Lô), không phải `Issue` mức cảnh báo. Màn Nhận hàng đã gửi `acknowledged=True` (`receiving_service.py:696`) nên không hỏi, phiếu tay thì có |
| N2 | L1 phạm vi *dòng làm tăng tồn* | Bên nhận của phiếu chuyển, dòng đếm tăng, phiếu hủy, phiếu mã 3 tự sinh, dòng nhận chuyến đều là dòng tăng tồn. Tự đặt lô cho `to_lot_id` của phiếu chuyển là đổi lô khi chuyển, trái 3.3 | L1 chỉ cho phiếu nhập gõ tay, nhận theo ĐMH, nạp tồn đầu kỳ, dòng điều chỉnh tăng gõ tay. Còn lại giữ lô đi theo hàng |
| N3 | L1 tạo lô lúc lưu; ô Lô gọi `POST /api/stock/lots` | Lô tạo lúc lưu nháp hay lúc gõ trong hộp ở lại khi nháp bị xóa, đổi số; tên `L<ngày phiếu>` lệch khi người lập đổi ngày phiếu sau khi lưu. Ô gợi ý lô (`GET /api/stock/lots?q`) sẽ hiện lô rác, lô gõ nhầm | Lô máy đặt tạo **lúc xác nhận** (trong `_post_once`, trùng khóa thì `_Retry`). Lô người gõ tạo lúc lưu được, nhưng ô gợi ý chỉ hiện lô đã có dòng sổ hoặc đang nằm trên phiếu nháp của chính người đó |
| N4 | Hạn dùng *tính từ ngày nhận* khi thiếu ngày sản xuất (08:160) | Luật dự án mục 1 điểm 6: *thiếu thông tin thì hệ thống bỏ qua, không đoán*. Hàng nhận về đã sản xuất từ trước, hạn tính từ ngày nhận luôn muộn hơn hạn thật; gợi ý hạn gần trước và luật 14 cảnh báo sai theo hướng nguy hiểm | Thiếu ngày sản xuất thì để trống hạn dùng, dòng nhỏ *Chưa có hạn dùng: gõ ngày sản xuất hoặc hạn in trên bao*. KB05 có lọc *Chưa có hạn dùng* |
| N5 | Đổi lô, gán lô cho tồn cũ bằng **phiếu điều chỉnh** (08:109, 08:167, 08:306) | Đã có loại phiếu chuyển `DOI_LO` *Đổi lô, gộp lô* (`stock/reason_seed.py:47`; tệp 07 dòng 59); luật 10 cho phép đổi lô khi chuyển (`rules.py:234-240`). Phiếu chuyển giữ nguyên giá trị (`posting_service.py:607-610`). Phiếu điều chỉnh tăng vào lô mới không có giá và dòng tồn lô đó chưa từng có hàng thì ghi giá trị 0 (`posting_service.py:615-619`): giá theo lô sai | Gán lô cho tồn cũ, gộp lô, sửa lô máy đặt về số thật đã có: dùng phiếu chuyển loại *Đổi lô, gộp lô*. Sửa câu 3.3 thành *phiếu chuyển thường không đổi lô; loại Đổi lô, gộp lô thì đổi* |
| N6 | Màn Lô sửa số lô máy đặt (3.7) | Đổi `L261221` thành `A2612-07` mà lô `A2612-07` cùng mã, cùng nơi làm ra đã có: trùng khóa `uq_tab_stock_lot_product_lot_supplier` | Câu báo *Lô A2612-07 đã có; gộp bằng phiếu Đổi lô, gộp lô* kèm nút mở phiếu điền sẵn |
| N7 | KB05 *giữ, thêm lọc lô máy đặt tạm* (08:287) | `build_lots` nối trong `join(StockLot, ...)` (`stock/report_service.py:579`): dòng tồn **không lô** của mã đã bật cờ (mục 4 cho giữ) không bao giờ hiện, thủ kho không biết còn hàng chưa gán lô | Mã bật `track_lot` mà có dòng tồn không lô thì KB05 hiện dòng *Chưa có lô* (nối ngoài) và có lọc riêng |
| N8 | Quyền: *dùng lại `stock_doc`* cho mọi đường lô và seri (08:257-268) | Tệp 06 dòng 103 và 118 đã chốt: xem lô `stock.read`, sửa lô `stock.write` (sửa = danh mục loại nhập xuất, mức tối thiểu, lô). Hộp chọn lô trả số còn theo kho: đó là số tồn, mọi chỗ khác che bằng `stock.read` + `scope_guard.make_stock_visibility_check` (`stock/controller.py:141-152`). Thủ kho ở màn Nhận hàng giữ `goods_receipt.write` (`receiving_controller.py:70`), có thể không có `stock_doc.read` nên không gọi được ô gợi ý lô | Theo 06: `GET` lô kèm số còn → `stock.read` có che tồn theo kho; `PATCH` lô → `stock.write`; ô gợi ý số lô (không số tồn) mở cho `stock_doc.read` **hoặc** `goods_receipt.write`; tra seri → `stock.read` theo pháp nhân. Vẫn không thêm entity |
| N9 | Lô không có pháp nhân | `StockLot` không có `company_id` (`stock/model.py:57-76`): một lô dùng chung mọi pháp nhân. Người có `stock.write` ở pháp nhân A sửa hạn dùng, cờ *dùng được* của lô đang nằm ở kho pháp nhân B | `PATCH` lô chỉ cho người có phạm vi trên **mọi** pháp nhân đang giữ tồn lô đó; không thì 403 kèm câu nêu pháp nhân |
| N10 | `tab_stock_serial` *trống chỗ đứng khi đã xuất* (08:228) | Phạm vi `stock` lọc theo `company_id` (`core/scoping.py:393`). Seri đã xuất mất `company_id` thì người phạm vi công ty không tra được *đã xuất cho ai*, đúng việc chính của màn Số seri | Giữ `company_id` (pháp nhân cuối cùng) khi đã xuất, chỉ để trống kho, ngăn |
| N11 | Dữ liệu vào: `serial_nos: [str]`, `lots: [...]`, `POST /api/stock/serials/parse` | Luật `.claude/rules/backend-input-limits.md`: chuỗi phải có `max_length` khớp `String(n)`, danh sách phải có trần số dòng | `serial_no` `max_length=80`; `serial_nos` tối đa 5.000 và không quá số lượng dòng; `lots` tối đa 50; chữ dán vào `parse` có trần kích thước; dải số có trần số sinh ra |
| N12 | Nhận hàng ĐMH: ô khối Lô hiện khi mã quản lô; `lots[].qty` *mặc định bằng số lượng của lần nhận* | `serialize_detail` của màn Nhận hàng không trả `track_lot`, `shelf_life_days` (`goods_receipt/receiving_serializer.py:146-157`), danh sách trắng nên phải thêm tay. `ReceiptIn.qty` là **đơn vị ĐMH** (`receiving_schema.py:22`), phiếu ghi `entry_qty` × `entry_factor` khi hai đơn vị khác nhau (`receiving_service.py:712-717`) | Ghi `receiving_serializer.py` vào bảng chỗ đụng mục 8. Ghi rõ `lots[].qty` theo đơn vị ĐMH như `qty`, tổng các lô không vượt `qty`; mỗi dòng phiếu tách mang `entry_qty` của lô, cùng `entry_factor` |
| N13 | Kiểm kê: lô lạ *số sổ 0, chênh lệch là số đếm* (3.4) | Dòng đếm tăng vào dòng tồn lô mới: không đơn giá và dòng tồn chưa có hàng thì giá trị 0, chỉ cảnh báo luật 13 (`posting_service.py:615-619`) | Dòng lô lạ điền sẵn đơn giá = giá bình quân của mã ở các lô khác cùng ngăn (sửa được) |
| N14 | Tên trong thiết kế lệch mã | Enum seri khai ở `core/statuses` (08:279): không có thư mục đó; bộ mã Kho nằm ở `app/core/stock_codes.py`, đăng ký qua `core/code_sets.py:31`. Luật đặt số *L1 đến L4, S1 đến S7* nhưng `Issue.rule` là số nguyên (`stock/rules.py:38`), tệp 01 đã tới luật 40. AuditMixin có cả `updated_by` (08:231 chỉ ghi ba cột) | Enum `StockSerialStatus` ở `stock_codes.py`. Đặt số luật 41 trở đi, giữ L1, S1 làm tên gọi trong tài liệu. Bảng mới khai trong `core/all_models.py` (`all_models.py:131-132` đã nạp module `stock`) |

### 3.3 Gợi ý

| Số | Chỗ trong thiết kế | Bằng chứng | Đề xuất |
|---|---|---|---|
| G1 | Cột `first_receipt_date` (08:212) | Ngày nhập đã có ở `StockBalance.last_in_date` (`stock/model.py:248`) và `StockLot.created_at`; cột riêng phải giữ đúng khi ghi lùi, khi hủy | Bỏ; xếp lô không hạn theo `created_at` của lô |
| G2 | `GET /api/stock/lots?in_stock=1` cho hộp chọn lô (08:261) | `GET /api/stock/balances` đã lọc `product_id`, `warehouse_id` (gồm ngăn con), `has_stock`, trả `lot_id`, `lot_no`, có phạm vi và che tiền (`stock/report_controller.py:174-250`) | Hộp chọn lô dùng `/balances` thêm `exp_date` và cách xếp hạn gần trước; `/lots` chỉ còn ô gợi ý số lô |
| G3 | Màn mới *Lô và hạn dùng* (3.7) | KB05 đã là danh sách lô còn hàng có lọc sắp hết hạn (`report_service.py:577-611`) | Bấm dòng KB05 mở chi tiết lô sửa được; không thêm mục menu |
| G4 | Đợt L2 seri | Q2 mặc định *không bật mã nào*; chưa có ca thật; C3 đến C3c còn mở | Làm L1 trước, L2 để sau đến khi có mã cần seri; giữ mục 3.5, 6.3 làm tài liệu |
| G5 | Trạng thái seri 2 *Đang đi đường*, 4 *Đã hủy* | Trạng thái 2 suy được từ kho là ngăn của Đang vận chuyển (`warehouse_tree.is_transit_sub`); 4 chưa có nghĩa | Bỏ 2; định nghĩa lại 4 (xem C3c) |
| G6 | Tìm hoặc tạo lô theo số lô gõ | Cột `lot_no` so theo collation MySQL (không phân biệt hoa thường), còn so trong Python thì có | Cắt khoảng trắng hai đầu, so không phân biệt hoa thường trước khi tạo |
| G7 | Phiếu nhập tay *để trống nơi làm ra* (08:214) | Phiếu nhập tay vẫn có `partner_id` (`stock/model.py:102`) | Lấy `partner_id` của phiếu nếu có |
| G8 | Tách dòng làm lộ số tồn | Dòng 120 + 130 cho người không có `stock.read` biết lô B0910 còn đúng 120 | Chấp nhận, ghi vào 08 là giới hạn đã biết |
| G9 | Ô *Thực xuất* lúc xác nhận (luật 37) với mã quản seri | Giảm số thực xuất mà số seri đã chọn nhiều hơn thì S3 chặn ngay lúc xác nhận (`posting_service.py:209-254`) | Hộp xác nhận cho bỏ chọn seri cùng lúc giảm số |
| G10 | Tra seri 100 nghìn dòng | Ô tìm gõ một phần (`24003`) là `LIKE '%...%'`, không dùng chỉ mục (`serial_no`), quét cả bảng | Đủ nhanh ở 100 nghìn dòng; tìm đúng hoặc theo đầu chuỗi trước, chỉ quét khi không ra |
| G11 | Lịch sử seri qua phiếu hủy | Phiếu hủy không có dòng bảng nối | Phiếu hủy chép dòng bảng nối của phiếu gốc để lịch sử thấy cả lần hủy |

## 4. Trả lời các câu hỏi rà

**Tên bảng, cột, hàm, đường API.** Khớp: `tab_stock_lot` và các cột (`stock/model.py:57-76`), `lot_id` / `to_lot_id` trên dòng
phiếu, sổ, dòng tồn; `lot_key` (`model.py:251`); `Product.track_lot`, `shelf_life_days` (`product/model.py:69-70`, schema
`le=36500`); luật 6, 10, 14 (`rules.py:230-253`; luật 14 chỉ xét phiếu xuất, đúng chữ *xuất* của 08); `build_lots`;
`ReceiptIn`; `record_receipt`; `_LINE_FIELDS`; `count_service`, `transit_receive_service` đã theo lô. Lệch: N14 (`core/statuses`,
số luật), N8 (quyền khác tệp 06), N12 (`receiving_serializer.py` thiếu trong bảng chỗ đụng), C1 (chỗ đặt trong `doc_service`).
Một điểm 08 viết thiếu nhưng có lợi: `StockProductOption` đã có `track_lot` (`stock-catalog-api.ts:32`) và `/api/products` đã
trả `track_lot`, `shelf_life_days` (`product/schema.py:126-127`); phần máy chủ của bước L1.5 coi như xong, chỉ thêm kiểu
TypeScript và ô sửa ở màn sản phẩm (màn v2 hiện chỉ hiện, không sửa được hai cờ).

**Luật sổ kho đã chốt.**
- Sổ chỉ thêm dòng: không phá. `tab_stock_serial` là bảng trạng thái như `tab_stock_balance`, dựng lại được từ bảng nối.
- Ghi lùi ngày: lô không đổi gì. Seri đổi chỗ theo thứ tự xác nhận, không theo ngày phiếu; chấp nhận được vì S5 chặn xuất seri
  chưa vào.
- Hủy phiếu: lô ổn (phiếu hủy chép `lot_id`, `posting_service.py:972-973`, và đi ngược dòng sổ gốc). Seri: xem C3c.
- Giá theo khóa dòng tồn: lô nằm trong khóa nên giá tách theo lô đúng NT-60. Hai chỗ làm sai giá: gán lô bằng phiếu điều chỉnh
  (N5) và đếm lô lạ (N13).
- Phạm vi theo pháp nhân: lô không có pháp nhân (N9); seri đã xuất mất pháp nhân (N10); hộp chọn lô phải che tồn (N8).
- Che tiền: không đường mới nào trả tiền; giữ nguyên khi dùng `/balances` (G2).

**Khóa và giao dịch.** Lô: an toàn nếu tạo lô ngoài giao dịch xác nhận hoặc bắt trùng khóa bằng `_Retry` (C2b, N3); dòng tồn mới
của lô mới đã có đường `_Retry` (`posting_service.py:350-366`). Seri: chưa kín (C3). Hiệu năng: KB05 lọc `qty > 0` rồi nối lô
theo khóa chính, chỉ mục `ix_tab_stock_lot_exp_date` phục vụ lọc hạn; số dòng tồn theo lô nhỏ, không lo. Seri: khóa duy nhất
(`product_id`, `serial_no`) đủ cho kiểm S4, S5, S6 theo danh sách; chỉ mục (`warehouse_id`, `product_id`, `status`) đủ cho hộp chọn;
lịch sử theo `serial_id` có chỉ mục khóa ngoài; tìm một phần xem G10.

**Dữ liệu cũ.** 14 dòng tồn local đều không lô; tồn đầu kỳ nạp hiện bỏ qua lô (`OpeningRow` không có cột lô,
`opening_import.py:39-47`). Ba việc: (1) bật cờ cho mã trước khi nạp tồn đầu kỳ, không thì mọi tồn cũ là không lô (Q1);
(2) tạo lô ở `apply_opening`, không ở `plan_opening` vì `plan_opening` là chạy thử *chưa ghi* (`opening_import.py:138-140`);
`apply_opening` xóa nháp cũ rồi lập lại (236-241) nên lô tự đặt theo `L<ngày chốt>` không nhân bản vì cùng khóa; (3) mã bật cờ
khi đã có tồn không lô: thiết kế không chặn là đúng, cần N7 để thấy phần chưa có lô và N5 để gán lô.

**Người dùng.** Hỏi thừa: N1 (bấm *đã đọc* cho mỗi phiếu nhập tay thiếu lô). Chặn vô lý: C1c (tắt cờ rồi xuất bị *Không đủ tồn*),
C2 (*Sửa số nhận* hỏng với lần nhận hai lô). Đoán thay người dùng: N4. Phần còn lại hợp luật *ít hỏi, chỉ cảnh báo*: L3, L4, S2
là cảnh báo; S1, S3 đến S7 là luật toàn vẹn (một vật một chỗ) nên chặn đúng. Lưu ý S4 khi hàng khách trả mà lần xuất trước thiếu
seri: thủ kho bị chặn không lối ra; C3b (i) giải luôn ca này.

**Làm dư.** G1, G2, G3, G5; cả đợt L2 khi chưa có mã cần seri (G4).

## 5. Năm điểm tự quyết

| Số | Điểm | Nhận xét |
|---|---|---|
| 1 | Trống số lô thì máy đặt lô theo ngày | **Đồng ý hướng** (không chặn, không để tồn không lô). Sửa: không là cảnh báo phải bấm (N1); chỉ cho dòng nhập gõ tay và nhận hàng (N2); tạo lúc xác nhận (N3); hạn dùng không đoán từ ngày nhận (N4); đổi luật tệp 01 mục 4.3 phải ghi (C1e) |
| 2 | Xuất không chọn lô thì máy tách theo hạn gần trước lúc lưu, ở máy chủ | **Đồng ý làm ở máy chủ**, nhưng sai chỗ và thiếu phạm vi (C1 đến C1d); trái tệp 01 mục 4.3 *hệ thống không tự chọn lô* (C1e). Nếu chủ dự án muốn giữ luật cũ thì phương án nhỏ hơn: máy chủ không tách, hộp chọn lô điền sẵn theo hạn gần trước, người lập bấm Lưu là đồng ý |
| 3 | Thiếu seri cảnh báo, một seri hai nơi chặn | **Đồng ý mức**, nhưng thiếu cách xử lý dòng xuất thiếu seri, làm bài canh tự mâu thuẫn (C3b); thiếu khóa (C3) |
| 4 | Chỉ thêm `track_serial`, không cờ quản hạn dùng riêng | **Đồng ý.** Câu nhắc ở màn sản phẩm khi gõ số ngày hạn mà tắt quản lô là đúng luật chỉ nhắc |
| 5 | Không thêm entity, dùng `stock_doc` | **Đồng ý không thêm entity**, không đồng ý gom hết vào `stock_doc`: theo tệp 06 xem lô có số tồn là `stock.read`, sửa lô là `stock.write`; ô gợi ý số lô mở thêm cho `goods_receipt.write` (N8, N9) |

## 6. Ba câu chưa chốt

| Số | Mặc định | Nhận xét |
|---|---|---|
| Q1 | Nguyên liệu và thành phẩm có hạn dùng bật quản lô, người quản mã tự bật | Hợp lý. DB local đang 0 mã bật, 0 mã có số ngày hạn dùng, nên ngày lên dev không ai thấy chức năng. Thêm vào mặc định: bật cờ **trước** khi nạp tồn đầu kỳ; một script chỉ in danh sách mã ứng viên (theo `item_role` nguyên liệu, thành phẩm) để người quản mã tích, không tự bật |
| Q2 | Không bật mã nào cho seri | Hợp lý; vì vậy đợt L2 nên để sau (G4) |
| Q3 | Lô máy đặt dạng `L` + năm tháng ngày | Được. Ô chọn lô hiện kèm nhãn *máy đặt* (`is_auto_no`) và nơi làm ra, vì cùng ngày có thể có hai lô `L261221` của hai nhà cung cấp (khóa có `supplier_key`) |

## 7. Việc người thiết kế cần làm trước khi lập trình

1. Sửa 08 theo C1 đến C2b, N1 đến N14; ghi phần đổi luật vào tệp 01 mục 4.3 (C1e).
2. Quyết G4 (để L2 lại hay không); nếu giữ L2 thì giải C3 đến C3c.
3. Bổ sung bài kiểm viết trước: màn Nhận hàng một lần nhận hai lô (số lần nhận, Hủy, Sửa số nhận); phiếu xuất lập ở kho vật lý
   tách đúng ngăn; trả nhà cung cấp lấy lô của dòng gốc; tắt cờ rồi xuất; hai người cùng tạo một lô.
