# KHO: LÔ, HẠN DÙNG VÀ SỐ SERI

| | |
|---|---|
| Bản | 0.6 (23/12: thêm mục 4.1 mã thùng; 0.5: chủ dự án chốt seri chỉ làm phần cơ bản, phần nâng cao để sau) |
| Ngày | 22/12/2026 |
| Người phụ trách | Agent 5 (A1 Điều phối giao) |
| Trạng thái | Hiệu lực |
| Trạng thái kế hoạch | đang làm (chủ dự án duyệt hướng 21/12/2026) |
| CR liên quan | bao-CR-810 (Kho) |
| Thiết kế | [08 Lô, hạn dùng và số seri](../../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) bản 0.4 |
| Hợp đồng API cụm seri | [hop-dong-api-seri.md](hop-dong-api-seri.md) (Agent 5 máy chủ, Agent 2 giao diện, chốt 21/12/2026) |
| Nguồn | Chủ dự án chốt lô, hạn dùng, seri là phần làm đầu tiên trong nhóm chức năng còn thiếu; ngày 21/12 chốt *mọi mã đều có thể có lô và seri, tùy chọn, chưa ràng buộc*. Biên bản [chấm 122 tình huống](../../kiem-thu/261221-cham-122-tinh-huong-nghiem-thu.md) NT-59, NT-60, NT-72; [biên bản rà thiết kế](../../kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md) |

## 1. Mục đích

Mọi mã hàng có thêm các ô tùy chọn: lô, ngày sản xuất, hạn dùng, số seri. Mỗi lô giữ giá riêng. Lúc xuất, dòng không chọn lô thì máy
tự lấy lô hạn gần nhất (luật tạm, chờ câu 9.1 vòng 3), người xuất đổi được. Tra được seri đang ở đâu, đã xuất cho ai. Để trống thì mọi thứ như hiện nay, không thêm câu hỏi hay cảnh báo nào.

## 2. Một đợt, hai cụm việc

Lô và seri gộp một đợt (08 mục 10, quyết định 7). Cụm lô làm trước vì cụm seri dùng chung ô dòng phiếu và màn Nhận hàng.

| Bước | Việc | Chủ | Xong khi |
|---|---|---|---|
| 0 | Viết bài kiểm trước theo 08 mục 9 | Backend | Bài đỏ đúng chỗ thiếu. Cụm lô bước 1 đã viết trước; các bước sau viết bài trước ở từng cụm |
| **Cụm lô** | | | |
| 1 | Migration cột `tab_stock_doc_line.lot_source`, enum `LotSource`. `stock/lot_service.py`: `ensure_lots` (chuẩn hóa, giao dịch ngắn, bắt trùng khóa, 409), `lot_pick_order`, `fill_lots_by_expiry` (08 mục 4.1) gọi cuối `create_doc`, `update_doc` và lúc xác nhận; ba đường `/api/stock/lots`, quyền theo 08 mục 7.2 | Backend | **Xong 21/12/2026** (cụm A): migration `stock827`, `lot_controller.py`, chia lại ở đường xác nhận; 20 bài `test_kho_lo_chon_theo_han_cr810.py` xanh |
| 2 | Nhận hàng ĐMH: `ReceiptIn.lots`, bước 1b, `_create_receipt_doc` nhiều dòng, `summarize_deliveries` gom theo phiếu, `correct_receipt` sửa từng lô, `receiving_serializer` trả `shelf_life_days` | Backend | **Xong phần máy chủ 21/12/2026** (cụm B): `ReceiptIn.lots`, bước 1b `_lot_parts`, phiếu mỗi lô một dòng, tổng hợp gom theo phiếu kèm `lots`, sửa số từng lô, `shelf_life_days`; 7 bài `test_nhan_hang_nhieu_lo_cr810.py` xanh. Ô seri của lần nhận làm ở cụm seri; hộp trên màn ở bước 5 |
| 3 | `/balances` thêm `exp_date`, `order=expiry`; KB05 hai lọc, nối ngoài, chi tiết lô | Backend | **Xong 21/12/2026** (cụm C): `lot_service.pick_order_sql` giữ thứ tự gợi ý; KB05 lọc *Chưa có hạn dùng*, *Gồm hàng không lô* (nối ngoài, dòng ghi *(không lô)*), mỗi dòng có `lot_id` để mở chi tiết lô (sửa bằng `PATCH /api/stock/lots` của cụm A) |
| 4 | Kiểm kê: dòng lô lạ có giá bình quân. Nạp tồn đầu kỳ: ba cột lô, tạo lô ở `apply_opening` | Backend | **Xong 21/12/2026** (cụm C): `lot_service.new_lot_unit_cost` điền giá ở `refresh_count_lines`; `OpeningRow` ba cột lô, script đọc cột *Số lô*, *Ngày sản xuất*, *Hạn dùng* nếu có; 5 bài `test_kho_lo_cum_c_cr810.py` xanh |
| 5 | Giao diện: khối Lô ở *Ghi lần nhận*, *Sửa số nhận*; ô Lô sửa được ở dòng phiếu; hộp gợi ý lô, nhãn *máy chọn*; chi tiết lô từ KB05; ô sửa `shelf_life_days` ở màn sản phẩm | Giao diện | **Xong mã 21/12/2026** (cụm D, Agent 2 làm khối Lô của hộp nhận hàng; Agent 5 làm phần còn lại): ô Lô sửa được ở dòng phiếu (`stock-lot-picker.tsx`, dòng lấy ra đọc `/balances?order=expiry`, dòng nhập tạo lô mới), nhãn *máy chọn* và câu dưới bảng; bấm dòng KB05 mở chi tiết lô (`stock-lot-dialog.tsx`, `GET /api/stock/lots/{id}` mới); cột Hạn dùng ở bảng tồn kho con. Chờ: soát 1440 và 1024 trên dev; ô `shelf_life_days` ở màn sản phẩm chưa làm |
| **Cụm seri** | | | |
| 6 | Migration hai bảng seri, enum `StockSerialStatus` ở `core/stock_codes.py`, `gen_status_ts`; khai `core/all_models.py` | Backend | `alembic heads` một đầu. **Xong 22/12/2026**: `tab_stock_serial`, `tab_stock_serial_line`, migration `stock828`, `STOCK_SERIAL_STATUS` trong `statuses.ts` |
| 7 | `stock/serial_service.py`: tách chữ dán, sinh dải số (giới hạn 08 mục 7.3); `serial_nos` trên dòng phiếu và `ReceiptIn`; ghi bảng nối lúc lưu nháp | Backend | Bài tách, dải số, giới hạn xanh. **Xong 22/12/2026** (hợp đồng mục 8.5): lưu nháp phiếu và lần nhận ĐMH, P4, P5, N2–N5, phần chặn của P1, `POST /api/stock/serials/parse` (kéo từ bước 9 lên); 29 bài `test_kho_seri_cum_67_cr810.py` xanh |
| 8 | Xác nhận và hủy: khóa seri theo thứ tự, luật 41, 42 cảnh báo, đổi chỗ đứng, `prev_snapshot`, *Chưa nhập*, phiếu hủy chép dòng nối. Nhận chuyến chép dòng nối: **bỏ**, thuộc phần để sau (mục 4) | Backend | Bài seri ở 08 mục 9 xanh; bộ bài phiếu kho cũ vẫn xanh. **Xong 22/12/2026** (hợp đồng mục 8.6): `stock/serial_posting.py`, lô theo seri và tách dòng, T1, T3; bài `test_kho_seri_cum_8_cr810.py` và bài đồng thời trên MySQL `test_kho_seri_dong_thoi_cr810_mysql.py` |
| 9 | Đường `/api/stock/serials` (tìm, lịch sử, parse); nạp tồn đầu kỳ cột seri | Backend | Seri đã ra khỏi kho tra được theo pháp nhân. **Xong 22/12/2026** (hợp đồng mục 8.7): `stock/serial_lookup.py`, cột *Số seri* ở `import_stock_opening.py`; bài `test_kho_seri_cum_9_cr810.py` |
| 10 | Giao diện: hộp seri (dán, quét, dải số), hộp chọn seri khi xuất, màn *Số seri* và lịch sử | Giao diện | Quét thử bằng bàn phím (Enter sau mỗi số). **Làm dở 21/12/2026** (Agent 2). Xong: hộp nhập seri dùng chung `serial-input-dialog.tsx` (dán, quét, dải số; `parse` lỗi thì tách tại chỗ; trần 5.000 một dòng), ô seri ở *Ghi lần nhận* (phần không lô và từng lô; trần 20.000 một lần nhận, P5), thẻ nhận hàng hiện seri (93e1940cd); màn *Số seri* `/inventory/serials` và hộp lịch sử. Dữ liệu giả chỉ trong bài kiểm (`receipt-record-dialog.test.tsx`, `receiving-item-card.test.tsx`, `stock-serial-list-page.test.tsx`), mã chạy không có dữ liệu giả. Ngày 22/12: ô *Số seri* trên dòng phiếu kho (`stock-doc-serial-cell.tsx`): P1 (dòng lấy ra có seri, chưa lô: ghi *máy không chọn lô theo hạn, lấy lô theo seri*; câu máy chọn lô dưới bảng không tính dòng có seri), P3 (dòng lấy ra, chân chuyển: hộp không ghi *đang ở …*), P4 (cờ `serials_changed`: không đụng thì không gửi, xóa hết gửi `[]`), P5 (trần 20.000 một phiếu báo trước khi lưu), không có ở phiếu kiểm kê, dòng nhập máy xếp vào kho con chưa dùng sổ kho ghi *không ghi seri* (N4), phiếu chỉ xem hiện số seri, hộp chi tiết dòng bày danh sách. Hộp chọn seri đang trong kho cho dòng lấy hàng ra (`serial-stock-picker.tsx`): đánh dấu là thêm, bỏ dấu là bỏ; gửi `status=1` cùng pháp nhân, kho của phiếu và mã, thương hiệu, lô, chủ hàng của dòng (`brand_id=0` chưa có thương hiệu, `lot_id=0` khi người chọn *Không lô*; lô máy chọn hay chưa có lô thì không gửi `lot_id`, vì lô đổi theo seri); không gửi tình trạng vì máy chủ đặt theo ngăn của phiếu; thiếu `stock.read` thì chỉ gõ. Câu nhắc `save_warnings` hiện sau khi lưu. Còn: soát trên dev với máy chủ cụm 8, 9. P2: hộp nhận chuyến không có ô seri (đã chốt, không làm). |
| **Chung** | | | |
| 11 | Trang in: cột lô, hạn dùng. *Trang phụ liệt kê seri để sau* (seri nâng cao, mục 4) | Giao diện | So mẫu in tệp 04 |
| 12 | HDSD: bài *Lô, hạn dùng khi nhập và xuất*, bài *Số seri*; sinh lại tệp 09; ghi sổ | Tài liệu | `kiem_tai_lieu` không lỗi mới. **Xong bài 22/12/2026**: bài ô Lô (mục 18 tệp 09, Agent 3), bài Số seri (mục 19, Agent 2). Còn: ảnh bài Số seri, chạy seed trên dev |

## 3. Thứ tự và phụ thuộc

- Bước 0 trước tiên. Bước 1 → bước 2, 3, 4 làm song song → bước 5.
- Bước 6 làm được ngay sau bước 0. Bước 7 → 8 → 9 → 10.
- Bước 11, 12 làm cuối.
- Tệp chung: `doc_service.py`, `posting_service.py`, `rules.py`, `receiving_service.py`, `po_receipt_sync.py`,
  `stock-doc-line-fields.tsx`. Fetch và gộp trước khi sửa; giữ tệp lâu thì báo A1.

## 4. Việc để sau

08 mục 11.1. Không còn câu chưa chốt (Q1 đến Q3 đóng theo quyết định 21/12).

**Seri nâng cao, để sau** (chủ dự án chốt 22/12/2026: seri làm phần cơ bản là đủ, chưa làm nâng cao):

- In seri trên trang in phiếu (trang phụ liệt kê seri).
- Seri khi chuyển kho hai bước (hộp nhận chuyến không có ô seri, như P2).
- Seri trong kiểm kê (ô seri vẫn ẩn ở dòng kiểm kê).

Phần cơ bản vẫn làm đủ: ô seri ở *Ghi lần nhận* và dòng phiếu kho nhập, xuất, chuyển một bước; hộp chọn seri khi xuất; màn *Số seri* và lịch sử; máy chủ bước 6 đến 9.

### 4.1. Quét thùng mà cần seri chai: mã thùng

Hướng xử lý, **chờ phòng Sản xuất trả lời câu 9.6 đến 9.8** của bộ câu hỏi vòng 3 rồi mới làm.

Seri chai trong thùng chỉ biết được nếu lúc đóng thùng đã có người ghi lại. Ba ca:

| Thực tế | Cách làm | Hệ thống |
|---|---|---|
| Có danh sách thùng nào chứa chai nào (nhà máy quét lúc đóng thùng, hoặc nhà cung cấp gửi tệp) | Nạp danh sách, sau đó chỉ quét mã thùng | Cần làm **mã thùng** |
| Số trên chai trong thùng liền nhau, nhãn thùng ghi từ số đến số | Gõ dải số lúc nhập | Đã có |
| Không ai ghi lại | Nhập theo số chai và lô; chai nào xuất lẻ mới quét seri chai đó | Đã có: seri chưa có trong sổ vẫn xuất được, chỉ cảnh báo |

**Mã thùng (nếu làm):** mỗi thùng có mã, mã hàng, lô, số chai lúc đầu, số chai còn lại, danh sách seri chai (có thì ghi). Bốn thao tác:

1. Nhập: quét mã thùng, máy lấy số chai và seri từ danh sách đã nạp.
2. Xuất nguyên thùng: quét mã thùng, xuất hết số chai còn lại và mọi seri bên trong.
3. Xuất lẻ: chọn *Lấy từ thùng T001*, gõ 3 hoặc quét 3 chai; thùng còn 21, chuyển sang *thùng lẻ*.
4. Đóng thùng ở nhà máy: quét 24 chai rồi quét mã thùng để nối với nhau.

Tồn kho vẫn đếm bằng chai; mã thùng chỉ cho biết chai nằm ở đâu, không phải một mã hàng khác.

## 5. Tiến độ

| Ngày | Việc |
|---|---|
| 21/12/2026 | Bản 0.1 thiết kế và kế hoạch |
| 21/12/2026 | Rà độc lập: *sửa rồi lập trình*. Bản 0.2 sửa theo biên bản |
| 21/12/2026 | Chủ dự án chốt *mọi mã đều có thể có lô và seri, tùy chọn, chưa ràng buộc*. Bản 0.3: bỏ cờ, bỏ máy đặt lô và máy chọn lô, seri chỉ cảnh báo, gộp một đợt |
| 21/12/2026 | Chủ dự án chọn A: máy tự chọn lô hạn gần nhất khi xuất (tạm). Bản 0.4; bắt đầu lập trình cụm lô |
| 21/12/2026 | Cụm lô xong mã và đã đẩy: A, B, C máy chủ; D giao diện (c0d11d925) và sửa rà D1 (d30071892). Cụm seri: hợp đồng API chốt ở [hop-dong-api-seri.md](hop-dong-api-seri.md) (P1–P5, N1–N7 mục 8.3); giao diện phần 1 (Agent 2, 93e1940cd) đã đẩy; máy chủ bước 6–9 làm từ 22/12 theo thứ tự cụm 6–7, 8, 9 |
| 22/12/2026 | Chủ dự án chốt seri chỉ làm phần cơ bản; ba phần nâng cao (in seri, seri khi chuyển hai bước, seri trong kiểm kê) để sau, ghi ở mục 4. Bản 0.5 |
| 22/12/2026 | Máy chủ seri cụm 6–7 xong và đã đẩy (hai bảng, lưu nháp, `parse`), hợp đồng bản 1.1 mục 8.5. Còn cụm 8 (xác nhận, hủy, luật 41, 42, lô theo seri, P2) và cụm 9 (`/serials`, lịch sử, nạp tồn đầu kỳ) |
| 22/12/2026 | Máy chủ seri cụm 8 xong: ghi sổ seri lúc xác nhận và hủy, luật 41, 42, lô theo seri, phiếu gửi hai bước bỏ seri; hợp đồng bản 1.2 mục 8.6. Còn cụm 9 |
| 22/12/2026 | Máy chủ seri cụm 9 xong: tra seri, lịch sử, cột seri ở nạp tồn đầu kỳ; hợp đồng bản 1.3 mục 8.7. Phần máy chủ của seri cơ bản đã đủ; còn giao diện (bước 10), HDSD (bước 12) |
| 22/12/2026 | Bước 11 xong phần giao diện: bản in có số lô, hạn dùng; cách bày từng mẫu ở tệp 04 mục 3. Hạn dùng hiện khi máy chủ trả thêm `exp_date` ở dòng in |
