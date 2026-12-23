# RÀ ĐỘC LẬP: QUY ĐỔI ĐƠN VỊ KHI NHẬN HÀNG

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (một agent khác rà, chỉ đọc mã) |
| Trạng thái | Đã chốt |
| Rà bản nào | [Thiết kế bản 0.2](plan.md); cách xử lý từng phát hiện ở mục 9 của bản đó |

**KẾT LUẬN: hướng đúng, nhưng phải sửa bản 0.2 trước khi lập trình.**
- Mục 3 (Kiện / Chuyến) đúng, còn thiếu chỗ. Có hai chỗ nặng hơn cả ví dụ trong bản thiết kế.
- Đợt 1 làm được sau khi bổ sung danh sách ở mục 1 và các điểm N3, N8, N9, N11.
- Đợt 2 chưa làm được. Mục 5.4 (gửi kèm số tồn thì lấy số đó) hỏng ngay với giao diện đang chạy. Dòng cuối bảng 5.5 (đặt Thùng nhận Chai) không có chỗ lưu hệ số.

Cách rà: chỉ đọc mã ở `D:/tmp/wt-sxdh` (6d44a1810), không chạy thử, không vào DB. Số liệu dev / prod trong bản thiết kế không kiểm lại. Đường dẫn dưới đây tính từ `backend/app/modules/` và `frontend-v2/src/modules/`.

## 1. Mục 3: received_qty theo đơn vị nào

**Theo đơn vị của dòng đơn. Đã đọc mã xác nhận**, đều ở `purchase_order/delivery_service.py`:
- Dòng 290-291: đã nhận và còn lại là tổng số nhận so với SL đặt.
- Dòng 231: công nợ = số nhận × đơn giá dòng.
- Dòng 224, 228: phiếu nhập ngầm ghi `unit=it.unit`.

`ship_qty` ngoài so sánh chỉ dùng tính cước (`procurement/components/purchase-order-deliveries-table.tsx:650`).

**Các chỗ backend dùng sai:**

| Chỗ | Bản 0.2 đã nêu |
|---|---|
| `stock/po_receipt_sync.py:82` (`po_unit_of`), gọi ở dòng 150 (**giá**), 324, 568 (**phiếu tự sinh**), 899 (ba số đối chiếu) | Mới nêu hàm, chưa nêu hậu quả ở giá và phiếu tự sinh |
| `goods_receipt/receiving_service.py:633, 943, 1110` (ghi nhận, sửa số nhận, ghi vào sổ kho) | Chưa nêu riêng |
| `goods_receipt/receiving_service.py:349, 361`; `receiving_serializer.py:39, 105` | Có |
| `stock/po_lines_controller.py:49` (ô Theo ĐMH ở phiếu kho) | **Thiếu** |
| `stock/rules.py:416, 465` | Có |
| `stock/incoming_split.py:66`, gọi từ `stock_matrix.py:217` và `item_detail.py:256` | Có |
| `purchase_order/delivery_service.py:259-267` (`_delivery_status`): gửi 12 Kiện, nhận 5 Cái ra Giao thiếu; gửi 3 Kiện, nhận 5 trên 300 Cái ra Đã nhận | **Thiếu** |
| `purchase_order/delivery_service.py:53-63`: khóa đổi đơn vị vận chuyển sau khi nhận. Hết lý do, nên bỏ; đổi ĐVT dòng sau khi nhận đã bị chặn ở `item_service.py:149-156` | **Thiếu** |
| `assistant/tools/po_receipt_tool.py:463`: ghép lần giao bằng SL gửi = số nhận, không xét đơn vị | **Thiếu** |

**Frontend (`inventory/`):**
- `utils/receipt-form.ts:50, 262-266`
- `utils/po-line-pick.ts:47, 67`
- `components/po-line-picker-dialog.tsx:86-111, 141`
- `components/receipt-record-dialog.tsx:204, 270, 383, 402, 436`
- `components/receiving-item-card.tsx:276-281, 327, 334, 403`
- `components/stock-fill-dialog.tsx:34`
- `components/delivery-qc-dialog.tsx:107`
- `pages/receiving-detail-page.tsx:32`
- `types/po-line.ts:8`, `types/receiving.ts`
- `procurement/utils/purchase-order-delivery-base.ts:117` (`isShipUnitLocked`)

Tài liệu 03 mục 8.5 (dòng 489) đang quy định đúng cái luật sai này. Phải sửa tài liệu và các bài kiểm dựng lần giao Cuộn: `test_nhan_hang_o_loc_va_don_vi_cr810.py:46, 80` và `test_dong_bo_sua_sau_ra_cr810.py:169, 176`.

## 2. Phát hiện, xếp theo mức nặng

### Nặng

**N1. Lỗi Kiện làm phình tồn khi Thu mua gõ số nhận.** (đã đọc mã)
- Ví dụ: đặt 300 Cái, lần giao ghi Kiện, hệ số lần trước 100. Thu mua gõ đã nhận 300 thì phiếu tự sinh hiểu 300 Kiện × 100, **kho cộng 30.000 Cái** (`po_receipt_sync.py:568`, `408-423`).
- Chiều kho sang đơn: nhận 3 Kiện, giá 10.000 thì công nợ 30.000 thay vì 3.000.000, giá trị tồn cũng 30.000 cho 300 Cái (`po_line_costs` dòng 153-156).
- Sửa: `po_unit_of` trả `item.unit`. Lưu ý `_gone_delivery` (dòng 514) đã đặt cả hai đơn vị bằng nhau nên không vỡ.

**N2. Không phân biệt được sửa tay với máy khách cũ nếu chỉ dựa vào `qty`.** (đã đọc mã)
- Giao diện hiện **luôn gửi** `qty` kèm `entry_qty`, và số này là số cũ: đổi 10 thành 12 thùng thì `qty` vẫn 240 hoặc 0 (`stock-doc-form.ts` phần dựng dữ liệu gửi; `stock-doc-line-fields.tsx`, ô `entry_qty` chỉ cập nhật `entry_qty`).
- Theo mục 5.4, 12 thùng × 24 sẽ ghi 240 thay vì 288; dòng mới ghi 0.
- Sửa, không cần thêm cột:
  - Gửi một ô mới chỉ có trong hợp đồng API, ví dụ `qty_overridden: true`. Thiếu cờ thì máy nhân như cũ.
  - Dòng **đã lưu** mà không có cờ, nhưng đơn vị, số thùng, hệ số không đổi so với bản đang lưu, thì giữ `qty` đang lưu. Không có luật này, máy khách cũ mở phiếu 238 bấm Lưu là âm thầm về 240.
  - Muốn biết dòng có sửa tay không: so `qty` với `entry_qty × entry_factor`.

**N3. Đặt Thùng nhận Chai: không có chỗ lưu hệ số.** (dòng 4 bảng 5.5, đã đọc mã)
- Đếm bằng Chai trùng đơn vị tồn nên phiếu không mang hệ số 24. Lúc hủy, sửa số, đối chiếu, tính giá đều không đổi lại được (`line_qty_in_po_unit` trả None, `po_line_costs` bỏ dòng).
- Sai số cộng dồn: đặt 20 Thùng, nhận 6 lần 80 Chai, mỗi lần 3,333 thùng, tổng 19,998. Dung sai 0,001 không cứu được, **đơn kẹt ở Nhận một phần, công nợ thiếu 0,002 thùng**. Màn Nhận hàng và lọc Tiến độ còn không có dung sai (`receiving_serializer.py:71`, `receiving_service.py:331`, `purchase_progress/controller.py`).
- Sửa: bỏ dòng này. Đơn đặt theo đơn vị đóng gói thì bắt đếm theo đúng đơn vị đó, cộng ô Số vào kho sửa được. Thùng lẻ thì gõ 3,333, hoặc 3,334 ở lần cuối.

**N4. Thu mua giảm hoặc xóa số nhận sau khi thủ kho đã sửa tay.** (đã đọc mã)
- Đơn 10 Thùng, kho vào 238. Thu mua giảm về 0 thì máy trừ 10 × 24 = 240 (`po_receipt_sync.py:408-423`, 568-570): thiếu 2 nên bị chặn, hoặc lấy nhầm 2 cái của lần nhận khác.
- Tương tự với phiếu tự sinh: vào kho hệ số 24, sau đó mã này có lần nhận hệ số 36, Thu mua giảm 10 còn 8 thì máy hủy 240 rồi nhập lại 8 × 36 = **288** (dòng 680-703).
- Sửa: giảm thì dùng tỷ lệ thật của chính lần giao (238 / 10), về 0 thì trừ hết đúng 238. Nhập lại thì dùng hệ số của phiếu vừa hủy, không lấy hệ số gần nhất của mã.

**N5. Sửa số nhận làm mất số sửa tay.** (đã đọc mã, `receiving_service.py:943-1001`)
- Hàm này hủy phiếu rồi gọi `record_receipt` với số theo đơn vị đơn và hệ số cũ.
- Đơn Thùng, 10 Thùng / 238, sửa còn 9: ra 216, phần lệch 2 mất.
- Đơn Chai, 10 Thùng / 238, sửa còn 236: phiếu mới mất luôn 10 Thùng và quy cách 24.
- Phiếu nhiều lô chỉ chép hệ số của dòng đầu.
- Sửa: hộp Sửa số nhận mang cả hai số và quy cách, theo từng dòng.

**N6. Ô Thực xuất khi xác nhận phiếu xuất, chuyển.** (đã đọc mã)
- Máy chủ tính lại `entry_qty × hệ số` (`posting_service.py:248-250`). Phiếu 10 Thùng sửa còn 230, Thực xuất 9,9 ra 237,6, **lớn hơn số trên phiếu mà vẫn lọt** vì chỉ so số thùng (dòng 235-240).
- Giao diện cũng sai: tồn đúng 238, phiếu 10 Thùng / 238 bị báo Vượt tồn vì tính 240 (`utils/actual-qty.ts`, `actualQtyError`, `actualQtyAfter`).
- Sửa: dòng đã sửa tay thì Thực xuất hỏi theo đơn vị tồn.

**N7. Đơn giá và tiền khi sửa tay.** (đã đọc mã)
- Đơn theo Chai: đúng, tiền = 238 × giá, khớp công nợ.
- Đơn theo Thùng giá 240.000: thành tiền 2.400.000 đúng công nợ, nhưng đơn giá vẫn chia cho 24 = 10.000 (dòng 155), và 238 × 10.000 = 2.380.000, **lệch 20.000** trên bản in và báo cáo. Sửa: đơn giá = thành tiền / `qty`. `apply_entry_unit` (`doc_service.py:112-115`) cũng vậy.
- **Ca nguyên liệu rất hay gặp:** đặt 500 Kg, tồn Gram, đếm 20 Bao × 25 Kg. `po_line_costs` không khớp nhánh nào nên dòng không có giá, suy ra hàng vào kho giá trị 0. Phải thêm nhánh đổi Kg / Gram và **giữ thành tiền** để không lệch do làm tròn 4 số lẻ.

### Vừa

**N8. Máy có thể ghi Kiện làm đơn vị tồn của mã.** `ensure_stock_unit` (`po_receipt_sync.py:387`) điền đơn vị ĐMH vào mã chưa có đơn vị, mà lúc này đơn vị ĐMH là đơn vị vận chuyển. Bản thiết kế nêu 203 mã chưa khai. Chỉ xảy ra khi Kiện hoặc Chuyến có trong danh mục Đơn vị (chưa kiểm DB). Đợt 1 phải dò nhật ký *Máy điền đơn vị từ ĐMH* trên dev.
Sau khi sửa vẫn còn ca: mã trống đơn vị, đặt 10 Thùng thì đơn vị tồn thành Thùng, không chọn được 24 chai nữa. Nên hỏi đơn vị tồn ngay ở hộp nhận.

**N9. Báo cáo KB12 So phiếu nhập kho với đơn mua hàng so thẳng hai đơn vị khác nhau** (`stock/report_service.py:920-934`). Nhận 5 Kg, kho 5.000 Gram bị báo Số lượng khác và Giá khác. Bản thiết kế chưa nhắc.

**N10. Bấm Ghi lúc đang phát hành.** Người mở hộp bản cũ gửi `qty = 3, entry_factor = 100`. Máy chủ mới coi là 3 Cái và **im lặng bỏ hệ số** (`receiving_service.py:641-647`). Sửa: gửi hệ số mà không cần thì báo tải lại trang.

**N11. Mục 5.6 thiếu ba chỗ.**
- `stock_matrix.py:212` cộng SQL theo mã, phải gộp thêm theo ĐVT dòng.
- Bảng Đơn mua hàng có mã này (`item_detail.py:296-304`, `stock-item-page.tsx:1072-1093`) hiện số và đơn giá không kèm đơn vị; cộng cột sẽ hết khớp thẻ.
- Lần giao duy nhất 12 Kiện về kho B đã nhận 5 trên 2.000 Cái: không còn lần giao nào chưa nhận gì nên 1.995 nhảy về kho A. Thêm luật: không có thì về lần giao cuối cùng khác đơn vị.

**N12. Hẹn giao và lọc trễ hẹn chưa có luật mới.** Bản 0.2 nêu lỗi mà chưa nói sửa thế nào. Đề nghị: lần giao khác đơn vị coi là chưa xong khi chưa nhận gì, hoặc là lần giao cuối, và dòng còn phải nhận.

**N13. Câu *điền sẵn phần còn lại của dòng* gây thụt lùi.** Lần giao cùng đơn vị ghi gửi 500 trên 2.000 Cái thì nay điền 500, theo bản thiết kế thành 2.000. Chỉ áp cho lần giao khác đơn vị.

**N14. Kho chưa bật sổ hoặc mã không quản tồn** (nhánh `if not uses_ledger`): không có phiếu nên không lưu được 10 Thùng × 24, phải cộng 240 vào đơn. Đề nghị ẩn ô Quy cách ở ca này.

**N15. Chia lô theo số vào kho.** Đơn theo Thùng: 10 Thùng / 238 chia lô 100 và 138 thì số thùng là 4,202 và 5,798. Dòng cuối phải lấy phần dư để tổng đúng 10, kẻo công nợ lệch. Kiểm tổng lô và phần chưa lô (`receiving_service.py`, `_serial_parts`, `_lot_parts`; `lotErrors`, `unlotSerialError`) đều đang theo đơn vị đơn.

**N16. Sao chép phiếu** (`doc_service.py`, `copy_doc`) đi qua `apply_entry_unit` nên 238 thành 240.

### Chỗ đã rà, không vỡ
- Hủy và đảo phiếu: chép `qty` (`posting_service.py:1002`), đọc số thùng ở dòng gốc. Ca 10 đúng.
- Tách, gộp lô: đã xóa đơn vị giao dịch khi thành nhiều dòng (`lot_service.py:203-206`, `449-455`).
- Nhận chuyến, tách phiếu theo ngăn, kiểm kê, sổ kho, sổ seri chỉ dùng `qty`.
- Bản in chỉ in `qty` và `pack_qty`, **không in** 10 Thùng × 24.
- `po_price_sync` lấy tiền từ `amount` nên không tự đẻ chênh do sửa tay.

## 3. Nguồn danh sách quy cách (mục 5.3)

**Làm được, hai truy vấn nhỏ:**
```sql
SELECT l.entry_factor, COUNT(*) n, MAX(l.id) last_id, MAX(l.product_id = :pid) mine
FROM tab_stock_doc_line l JOIN tab_stock_doc d ON d.id = l.doc_id
WHERE l.entry_unit_id = :u AND l.unit_id = :stock_unit AND l.entry_factor > 0
  AND d.status = :posted AND d.reverses_doc_id IS NULL AND d.is_auto = 0
GROUP BY l.entry_factor ORDER BY mine DESC, n DESC LIMIT 50;
```
Riêng của mã thì thêm `l.product_id = :pid`, xếp `last_id DESC`. Nguồn 3: `SELECT carton_qty, COUNT(*) FROM tab_packaging_bom WHERE carton_qty > 0 GROUP BY carton_qty`.

- **Chỉ mục:** không có chỉ mục khai riêng. `entry_unit_id`, `product_id`, `unit_id` là khóa ngoài nên MySQL tự tạo chỉ mục (suy từ migration `stock810`, chưa EXPLAIN). Bảng nhỏ, đủ dùng, không cần thêm.
- **Quyền:** đọc bảng ở máy chủ không vướng `packaging_bom` vì quyền chỉ gác ở API. Đặt API mới dưới `goods_receipt` và `stock_doc`, chỉ trả con số, không trả mã. Danh sách **đơn vị** thì `/api/units` đòi `unit.read`; vai trò mẫu thủ kho có, vai trò trên prod chưa kiểm. Nên trả luôn trong API mới.
- **Phải lọc nguồn 3 theo đơn vị tồn** (Chai, Cái), không thì mã tồn Gram được gợi ý 1 Thùng = 40 Gram.
- `previous_factor` (dòng 379) đang tính cả phiếu nháp và đã hủy, phải sửa. Dữ liệu Kiện, Chuyến cũ trên dev sẽ lẫn vào danh sách nếu không dọn.
- Có công tắc `packaging_bom_source_shared` đổi nguồn sang `tab_bom`. Gợi ý ngày đầu nên để năm số cố định trong mã, bỏ phụ thuộc phần Giá nguyên liệu.

## 4. Mục 5.5, 5.6: ca làm sai số nhận, công nợ, trạng thái
- Sai: N3 (19,998), N4, N5, N7 (Kg / Gram theo Bao), N15.
- Đúng: đặt Chai nhận Thùng.
- **Cần chủ dự án biết:** đặt 20 Thùng, nhận 10 Thùng thiếu 2 chai thì đơn vẫn ghi 10 Thùng, **trả đủ tiền** và không để lại dấu thiếu trên đơn. Muốn trừ thì thủ kho sửa số thùng thành 9,917.

## 5. Gọn hơn, và ca nghiệm thu còn thiếu

**Gọn:**
- Bỏ dòng cuối bảng 5.5 (N3). Còn ba ca: đơn theo đơn vị tồn; đơn theo Kg / Lít; đơn theo đóng gói.
- Kg / Gram dùng lại hàm sẵn có `product_supplier_code/unit_factor.py`, `auto_factor`: máy tự điền hệ số 1.000, vẫn lưu đơn vị Kg, gần như không đụng phần giá.
- Dòng phiếu **đã có sẵn** hai ô Số thùng và Quy cách thùng (`pack_qty`, `pack_size`), chỉ để in, có trên giao diện và mẫu in. Thêm ô Quy cách nữa là hai ô trùng tên. Đề nghị máy điền hai ô cũ từ số vừa chọn khi đơn vị là Thùng (bản in có ngay SL thùng) và ẩn khỏi biểu mẫu.

**Ca thiếu:**
1. Thu mua gõ đã nhận 300 Cái trên lần giao ghi Kiện: kho cộng 300.
2. Thu mua giảm số nhận về 0 sau khi thủ kho sửa 238: kho về 0.
3. Sửa số nhận 10 còn 9 trên phiếu 238.
4. Lưu nháp lại không chạm gì, sao chép phiếu: vẫn 238.
5. Đổi 10 thành 12 thùng sau khi sửa tay: 288.
6. Phiếu xuất 10 Thùng / 238 khi tồn đúng 238.
7. Đặt 500 Kg, nhận 20 Bao × 25 Kg: đơn đủ 500 Kg, kho 500.000 Gram, tiền khớp công nợ.
8. Hai lô 100 và 138 của 10 Thùng.
9. Mã chưa có đơn vị tồn.
10. Kho chưa bật sổ.
11. KB12 không báo lệch giả.
12. Trả nhà cung cấp 10 Thùng khi tồn 238.
13. Sửa giá đơn sau khi nhận 238.

## 6. Tệp cần sửa

**Đợt 1, backend:**
- `stock/`: `po_receipt_sync.py`, `rules.py`, `incoming_split.py`, `stock_matrix.py`, `item_detail.py`, `warehouse_schema.py`, `report_service.py`, `po_lines_controller.py`
- `goods_receipt/`: `receiving_service.py`, `receiving_serializer.py`
- `purchase_order/delivery_service.py`, `assistant/tools/po_receipt_tool.py`

**Đợt 1, frontend:**
- `inventory/`: `utils/receipt-form.ts`, `utils/po-line-pick.ts`, `components/receipt-record-dialog.tsx`, `components/po-line-picker-dialog.tsx`, `components/receiving-item-card.tsx`, `types/po-line.ts`, `types/receiving.ts`, `types/stock-matrix.ts`, `types/warehouse-site.ts`, `pages/stock-item-page.tsx`, `pages/stock-lookup-page.tsx`, `pages/total-stock-page.tsx`, `components/site-stock-panel.tsx`
- `procurement/`: `utils/purchase-order-delivery-base.ts`, `components/purchase-order-deliveries-table.tsx`
- Tài liệu 03 mục 8.5, các bài kiểm liên quan, script dò dữ liệu dev (lần nhận theo Kiện, đơn vị mã bị điền nhầm)

N4 (dùng hệ số của chính lần giao khi giảm số nhận) cũng nên vào đợt 1, vì phần phiếu tự sinh sai từ bây giờ.

**Đợt 2, backend:**
- `goods_receipt/`: `receiving_schema.py`, `receiving_service.py` (ghi, chia lô, seri, sửa số nhận), `receiving_controller.py`
- `stock/`: `schema.py`, `doc_service.py`, `posting_service.py`, `controller.py`, `po_receipt_sync.py` (giá, giảm số), `model.py` (sửa ghi chú luật), thêm hàm và API danh sách quy cách

**Đợt 2, frontend (`inventory/`):**
- `components/`: `receipt-record-dialog.tsx`, `receipt-correct-dialog.tsx`, `receipt-lots-editor.tsx`, `po-line-picker-dialog.tsx`, `stock-doc-line-fields.tsx`, `stock-doc-line-dialog.tsx`, `stock-doc-lines-table.tsx`, thêm một ô chọn quy cách dùng chung
- `utils/`: `stock-doc-form.ts` (`effectiveQty` và dữ liệu gửi), `actual-qty.ts`, `receipt-form.ts`, `po-line-pick.ts`
- `types/`: `stock-doc.ts`, `receiving.ts`; và các tệp `api/`

## 7. Chỉ là suy đoán, chưa kiểm
- Kiện, Chuyến có trong danh mục Đơn vị hay không.
- Quyền `unit.read` của thủ kho trên prod.
- MySQL thực sự dùng chỉ mục nào.
- Giá trị 0 ở ca Bao suy từ đường mã, chưa chạy thử.
- Phiếu Kiện cũ trên dev, sau đợt 1, có thể tự sinh phiếu điều chỉnh giá trị khi Thu mua lưu lại đơn, vì cách tính giá đổi. Nên dọn dữ liệu thử trước khi dựng bản mới.
