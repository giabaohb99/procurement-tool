# TÀI LIỆU API — NHẬN HÀNG

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712, bao-CR-810 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 19/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `goods_receipt`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| PATCH | `/api/goods-receipt/deliveries/{delivery_id}` | Sửa kết quả kiểm của lần giao; kho chưa bật sổ thì sửa cả số nhận, ngày nhận (gửi kèm `base` là số gốc lúc tải màn). | `goods_receipt.write` | Lần giao thuộc kho mình hoặc đơn trong phạm vi ghi; ngoài: 404 | tự dò: v2 `inventory` |
| DELETE | `/api/goods-receipt/deliveries/{delivery_id}` | Xóa lần nhận ngoài kế hoạch (nguồn 2) còn trống: số nhận 0, không còn phiếu kho nào trỏ tới. | `goods_receipt.write` | Như PATCH; chỉ lần giao nguồn 2, số nhận 0, không phiếu nháp / đã xác nhận | tự dò: v2 `inventory` |
| GET | `/api/goods-receipt/deliveries/{delivery_id}/log` | Nhật ký một lần giao: ai ghi lần nhận, ai hủy lần nhận, ai sửa kết quả kiểm (cũ → mới), ai bỏ qua phần chờ, lúc nào. | `goods_receipt.read` |  | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/deliveries/{delivery_id}/stock-fill` | Ghi vào sổ kho phần ĐMH đã nhận mà sổ kho chưa có (lần giao *Lệch*): máy lập phần chênh ĐMH sang sổ kho rồi sinh phiếu nhập *Từ ĐMH*; Đã nhận trên ĐMH giữ nguyên. | `goods_receipt.write` |  | tự dò: v2 `inventory` |
| GET | `/api/goods-receipt/filter-options` | Kho của tôi và giá trị cho ô lọc của màn thủ kho (kho, công ty, thương hiệu), lấy từ chính các đơn người này thấy. | `goods_receipt.read` | Kho được gán (`tab_warehouse_keeper`, công ty khớp dòng gán) HỢP phạm vi `goods_receipt`; giá trị lấy từ chính các đơn thấy được | Màn thủ kho (ô lọc, ô chọn kho nhận) |
| GET | `/api/goods-receipt/purchase-orders` | Danh sách ĐMH chờ thủ kho nhận, không có cột tiền. | `goods_receipt.read` | Kho được gán (`tab_warehouse_keeper`, công ty khớp dòng gán) HỢP phạm vi `goods_receipt` (mục 4.2 tài liệu Kho 03) | tự dò: v2 `inventory` |
| GET | `/api/goods-receipt/purchase-orders/{po_id}` | Chi tiết một ĐMH ở màn thủ kho: dòng hàng, lần giao, lần nhận, ba số đối chiếu, phần chờ, kho chọn được. | `goods_receipt.read` | Kho được gán (`tab_warehouse_keeper`, công ty khớp dòng gán) HỢP phạm vi `goods_receipt`; thủ kho chỉ thấy dòng, lần giao kho mình; ngoài: 404 | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/purchase-orders/{po_id}/receipts` | Ghi một lần nhận: kho đã bật sổ thì máy lập và xác nhận phiếu nhập (ĐMH cộng số); chưa bật thì cộng thẳng vào lần giao. | `goods_receipt.write` | Khóa đơn, đọc lại; lần giao / kho nhận thuộc kho mình hoặc đơn trong phạm vi ghi | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/purchase-orders/{po_id}/stock-sync` | *Thử ghi lại sổ kho*: xác nhận phiếu nháp còn sót của màn thủ kho rồi chạy đồng bộ phần chờ của đơn. | `goods_receipt.write` | Đơn thấy được và ghi được (như ghi lần nhận) | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/receipt-deltas/{row_id}/pack` | *Chọn quy cách* cho phần chờ thiếu quy cách (`pending[].needs_pack`): máy chạy lại đồng bộ của nhóm đó với hệ số chọn, hàng vào sổ kho đúng một lần, Đã nhận trên ĐMH giữ nguyên; hệ số được nhớ làm quy cách của nhà cung cấp. | `goods_receipt.write` | Như ghi lần nhận (lần giao thuộc kho mình hoặc đơn trong phạm vi ghi; ngoài: 404, đơn khóa: 400) | Màn thủ kho (hộp Chọn quy cách) |
| POST | `/api/goods-receipt/receipt-deltas/{row_id}/skip` | Bỏ qua một phần chờ giữa ĐMH và sổ kho (người có quyền duyệt phiếu kho), bắt buộc lý do. | `stock_doc.approve` | `is_company_in_scope` theo công ty của đơn với `stock_doc.approve`; ngoài: 404 | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/receipts/{doc_id}/cancel` | Hủy một lần nhận: phiếu nhập theo ĐMH (mã 1, 2) ở kho mình; bắt buộc lý do. | `goods_receipt.write` | Phiếu mã 1, 2 loại `NHAP_MUA` ở kho mình hoặc đơn trong phạm vi ghi (kho khác: 400); không phải lần nhận theo ĐMH: 404 | tự dò: v2 `inventory` |
| POST | `/api/goods-receipt/receipts/{doc_id}/correct` | Sửa số nhận của một lần nhận: máy hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho, ngày, hệ số; bắt buộc lý do. | `goods_receipt.write` |  | tự dò: v2 `inventory` |

## 2. Dữ liệu vào / ra chính

Màn thủ kho nhận hàng theo ĐMH (bao-CR-810, thiết kế `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 5, 6.2). Dữ liệu
ra dựng bằng DANH SÁCH TRẮNG ở `goods_receipt/receiving_serializer.py`: không ô tiền, thuế, tỷ giá, hóa đơn, ghi chú tự do, tệp.

- **Danh sách** (`GET /purchase-orders`): `{total, items, message?}`; mỗi dòng `id, code, misa_code, supplier_code, supplier_name,
  company_id, company_name, order_date, status, warehouses[{code, name}], next_promised_date, full_lines, active_lines,
  receipt_state` (bộ mã `receipt_state`: 1 chờ nhận, 2 nhận một phần, 3 đã nhận đủ). `message` khi danh sách rỗng, người xem chưa
  được giao kho nào và không có phạm vi `goods_receipt` rộng hơn *Của mình*.
- **Ô lọc** (`GET /filter-options`): `{my_warehouses, warehouses, companies[{id, name}], brands[{id, name}]}`; kho gồm `id, code,
  name, is_defect, parent_id, parent_name, uses_stock_ledger, company_id` (`parent_name` là tên kho vật lý cha, kho không có cha là
  chuỗi rỗng; giao diện ghi *Kho vật lý › Kho con*; `my_warehouses` của chi tiết đơn cùng khuôn); thương hiệu `id` 0 là *Chưa có
  thương hiệu (nhập kho là DEGO)*. Người không có phạm vi rộng: kho,
  thương hiệu chỉ lấy từ dòng, lần giao thuộc kho mình.
- **Chi tiết** (`GET /purchase-orders/{po_id}`): đầu đơn (`id, code, misa_code, supplier_*, company_id, company_name, order_date,
  nspt, status, can_write, write_reasons, show_retry`), `items[]` (`id, product_code, product_name, spec, brand_id, brand_name,
  unit, warehouse_code, qty_order, qty_received, qty_remaining, progress_status, progress_label, is_not_ordered, can_write,
  write_reasons, unit_plan, deliveries[]`), `my_warehouses[]` (kho nhận chọn được theo công ty của đơn).
  Lần giao: `id, delivery_no, created_source, created_source_label, warehouse_code, effective_warehouse_code, carrier_name,
  ship_qty, po_unit, unit_plan, promised_date, received_qty, received_date, qc_result, receipt_count, last_receipt_date,
  receipts[], po_received_qty, stock_qty, pending_qty, before_ledger_qty, skipped_qty, pending[], is_mismatch, can_write,
  write_reasons, can_delete, stock_gap_qty, mismatch_hint` (`mismatch_hint`: chữ rê chuột nhãn *Lệch*, nói lệch bao nhiêu, vì sao, làm gì; rỗng khi không lệch). `unit_plan = {po_unit, po_unit_id, stock_unit, needs_factor, auto_factor, suggested_factor}` (`po_unit_id` null khi đơn vị trùng đơn vị kho hoặc không có trong danh mục) có ở cả dòng (đơn vị dòng) và
  TỪNG lần giao (đơn vị vận chuyển, trống thì đơn vị dòng). Lần nhận: `doc_id, doc_no, doc_date, status, qty, warehouse_code,
  warehouse_name, is_defect, source, source_label, kind, created_by_name, can_cancel`.
- **Ghi lần nhận** (`POST .../receipts`, `ReceiptIn`): `delivery_id?` (trống là lần nhận ngoài kế hoạch), `po_item_id`,
  `warehouse_code` (tối đa 50), `qty > 0` (đơn vị ĐMH), `receipt_date?` (trống là hôm nay), `qc_result?` (chữ tự do tối đa 20),
  `entry_factor?` (bắt buộc khi `needs_factor`). Kho nhận phải nằm trong `my_warehouses` của đơn, kể cả người ghi theo phạm vi
  (kho công ty khác: 400). Trả `{delivery_id, doc_id, doc_no, posted, warnings, sync_errors}`.
- **Sửa lần giao** (`PATCH /deliveries/{id}`): `qc_result?` (tối đa 20), `received_qty?`, `received_date?` (ngày `YYYY-MM-DD`, không ở
  tương lai; hai ô này chỉ cho kho chưa bật sổ và lần giao chưa có phiếu kho đã xác nhận còn hiệu lực),
  `base?` = số gốc lúc tải màn `{received_qty, received_date, qc_result}`; trần số nhận kiểm sau khi ghép số gốc. Trả
  `{delivery_id, warnings}`.
- **Hủy lần nhận / bỏ qua phần chờ**: thân `{reason}` bắt buộc, tối đa 255.
- **Thử ghi lại sổ kho** trả `{posted_drafts, errors, pending_count}`.
- **Chọn quy cách** (`POST /receipt-deltas/{row_id}/pack`): thân `{entry_factor}` (> 0, không thì 422). Trả `{doc_id, pending_count,
  errors}`. Dòng không còn chờ chọn quy cách (đã ghi, đã bỏ qua, lỗi khác): 400 *Dòng này không còn chờ chọn quy cách; tải lại màn để
  xem số mới*. Mỗi phần tử `pending[]` có `needs_pack` (true khi chiều ĐMH sang kho và lỗi là thiếu quy cách).

## 3. Lỗi riêng của phân hệ

- 400 `receipt_blocked`: hàm xác nhận phiếu chặn; `details` là kết quả ghi (`doc_id`, `doc_no` phiếu nháp nằm lại, `errors`).
- 400 câu thường: đơn chưa duyệt / hoàn thành / đang khóa, dòng hoàn thành / hủy, kho không được giao, kho tổng / ngưng dùng,
  số lượng không dương, ngày ở tương lai, thiếu hệ số đơn vị, tổng số vượt trần cột DECIMAL(18,3), sửa số nhận ở kho đã bật sổ,
  xóa lần giao còn số nhận hoặc còn phiếu, hủy lần nhận khi đơn hoàn thành / chưa duyệt / đang khóa.
- 404: đơn, dòng, lần giao, lần nhận không thấy được theo mục 4.2 (không lộ là có tồn tại).

## 4. Bộ lọc danh sách

`warehouse_code`, `company_id`, `brand_id` (0 là *Dùng chung*), `receipt_state` (1, 2, 3; hoặc `not_full` Chưa nhận đủ = 1 + 2,
`stock_gap` Lệch sổ kho = có lần giao `stock_gap_qty` > 0 theo cùng luật nút Ghi vào sổ kho: bỏ lần giao khóa vì đơn hoàn thành / chưa duyệt / khóa YCMH, dòng hoàn thành / hủy; không xét quyền ghi của người xem), `promised_from` / `promised_to`
(`YYYY-MM-DD`, sai dạng thì bỏ qua: đơn có lần giao CHƯA nhận đủ của dòng còn hiệu lực hẹn trong khoảng; Quá hẹn là chỉ
`promised_to` = hôm qua), `q` (số ĐMH, mã MISA, nhà cung cấp, mã hàng); xếp tại máy chủ `sort_by` = `code`, `misa_code`,
`supplier_name`, `company_name`, `order_date`, `progress`, `next_promised_date` (cùng luật cột *Hẹn giao gần nhất*: hẹn sớm nhất từ
hôm nay, không có thì hẹn muộn nhất đã qua; không hẹn xuống cuối, khóa phụ id); mặc định ngày đặt mới nhất trước.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 25/12/2026 | bao-CR-810 (A1: Q-I2 kho vật lý trên ĐMH, L8-11) | ĐMH ghi mã kho vật lý: phần chênh và đồng bộ dẫn về ngăn Dùng được của kho đó (`warehouse_tree.po_stock_bin`, cùng luật `route_receipt_line`), cả chiều giảm; kho vật lý chưa có ngăn Dùng được (mà có ngăn khác bật sổ) hoặc mã Kho tổng vẫn ghi dòng chờ kèm câu chỉ cách gỡ, không bỏ qua im lặng. `stock_gap_qty` tính theo ngăn đã dẫn nên nút *Ghi vào sổ kho* gỡ được phần nhận trước khi sửa. Mỗi lần giao thêm `mismatch_hint`. Không đổi đường |
| 25/12/2026 | bao-CR-810 (A1: nút Chọn quy cách) | Thêm `POST /api/goods-receipt/receipt-deltas/{row_id}/pack` (`{entry_factor}`, `goods_receipt.write`): chạy lại `po_receipt_sync` của nhóm (lần giao, kho) với hệ số chọn (`apply_group_with_factor`), không đổi Đã nhận trên ĐMH; bấm lại lần hai: 400. `pending[]` thêm `needs_pack`; `unit_plan` thêm `po_unit_id` để hỏi `GET /api/stock/pack-factors`. Phiếu nhập *Từ ĐMH* máy sinh nay được tính vào quy cách đã dùng (`pack_spec.posted_factor_query`), nên lần sau cùng nhà cung cấp máy tự dùng hệ số đó. Câu lỗi thiếu quy cách chỉ thẳng nút này |
| 21/12/2026 | bao-CR-810 (U1, U2 biên bản 261221) | `GET /api/goods-receipt/purchase-orders` thêm lọc `promised_from` / `promised_to`, `receipt_state` nhận thêm `not_full` và `stock_gap`, `sort_by` thêm `next_promised_date`. Không đổi khuôn trả |
| 19/12/2026 | bao-CR-810 (A1: Ghi vào sổ kho, phương án A) | Thêm `POST /api/goods-receipt/deliveries/{delivery_id}/stock-fill` (`{qty}`, `goods_receipt.write`): lần giao Lệch có Đã nhận mà sổ kho chưa có thì máy lập dòng phần chênh ĐMH sang sổ kho nguyên nhân mới 7 *Thủ kho ghi bù vào sổ* (`ReceiptDeltaCause.KEEPER_FILL`) rồi chạy đồng bộ sẵn có, sinh phiếu *Từ ĐMH* (mã 3, không cộng ngược vào ĐMH). `qty` trong (0, phần lệch]. `GET /api/goods-receipt/purchase-orders/{id}` mỗi lần giao thêm `stock_gap_qty` (= Đã nhận − Sổ kho − Chờ ghi − Trước bật sổ − Đã bỏ qua; 0 khi kho chưa bật sổ, mã không quản tồn hoặc lần giao bị khóa). Không đổi logic `po_receipt_sync.py` |
| 19/12/2026 | bao-CR-810 (A1: sửa số nhận PO00385) | Thêm `POST /api/goods-receipt/receipts/{doc_id}/correct` (`{qty, reason}`, `goods_receipt.write`): máy hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho, ngày, hệ số, dùng lại đúng đường hủy và ghi lần nhận (ĐMH trừ số cũ, cộng số mới; không đổi luật đồng bộ). Kiểm mọi điều kiện ghi trước khi hủy; hủy xong mà ghi hỏng thì 400 nói rõ lần cũ đã hủy. Ra như ghi lần nhận kèm `cancelled_doc_no`, `reversal_no`. Nhật ký lần giao thêm câu *Sửa số nhận phiếu X: a thành b ... (lý do)* |
| 19/12/2026 | bao-CR-810 (A1 việc 5: nhật ký lần giao) | Thêm `GET /api/goods-receipt/deliveries/{delivery_id}/log` (`goods_receipt.read`, phạm vi như màn thủ kho: không thấy ĐMH / lần giao thì 404) ra `{items: [{id, at, by, message}]}` mới nhất trước, tối đa 200 dòng: ai ghi lần nhận, hủy lần nhận, sửa kết quả kiểm / số nhận / ngày nhận (cũ → mới), xóa lần nhận ngoài kế hoạch, bỏ qua phần chờ. Dòng nhật ký `purchase_order` / `receive` từ nay gắn `parent = (po_delivery, id lần giao)`; dòng cũ chưa gắn được nhận theo câu (*lần giao N mã X*, *Hủy lần nhận phiếu ...*). Câu sửa lần giao liệt kê thay đổi thay cho câu chung. Không đổi khuôn trả của đường cũ |
| 15/12/2026 | bao-CR-810 phase-02 (rà B9) | Đồng bộ ĐMH sang kho (phần chênh dương) dùng cùng luật kho nhận như màn Nhận hàng (`stock/warehouse_tree.purchase_receipt_block`): ĐMH ghi kho con Hủy, Giữ hộ, Đang vận chuyển hay Kho tổng thì phần chênh nằm lại kèm câu lỗi, không lập phiếu. Câu báo Kho tổng nói đúng là Kho tổng |
| 15/12/2026 | bao-CR-810 phase-02 (bấm thử lớn lượt 2) | Ghi lần nhận vào kho thuộc kho hệ thống Đang vận chuyển hoặc Kho tổng (Kho cảng vẫn nhận): 400 kèm câu báo; `my_warehouses` không còn các kho đó |
| 16/12/2026 | bao-CR-810 nhập tự xếp kho con (plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/`) | Ô *Kho nhận* chọn kho vật lý: `my_warehouses` trả kho vật lý kèm `is_site: true`, `sub_kind`, `subs` (các kho con nhận được hàng mua, cùng dạng); kho cũ chưa xếp ba cấp giữ dạng cũ (`is_site: false`, `subs` rỗng). Ghi lần nhận nhận thêm `condition` (1 Bình thường, 2 Lỗi, 3 Thu hồi, 4 Chờ kiểm) thay ô *nhận vào kho lỗi*, và `warehouse_code` nhận mã kho vật lý: máy xếp kho con theo mã và tình trạng (`warehouse_tree.route_receipt_line`). Mỗi dòng ĐMH thêm `product_id` (null khi mã không có trong danh mục) để giao diện hỏi `POST /api/stock/receipt-route` |
| 15/12/2026 | bao-CR-810 (A1 giao) | Kho ở `my_warehouses` (chi tiết đơn, ô lọc) và `warehouses` (ô lọc) thêm `parent_name`: tên kho vật lý cha, không có cha là chuỗi rỗng. Một hàm dựng dòng kho chung `receiving_service.warehouse_row` |
| 12/12/2026 | bao-CR-810 | Thêm chín đường màn thủ kho nhận hàng theo ĐMH (`receiving_controller.py`) |
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
