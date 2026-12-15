# TÀI LIỆU API — KHO

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`), nhóm (tag) `inventory`, `warehouse`, `stock` (sổ kho của Sản xuất gia công, bao-CR-810).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 15/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `inventory`, `stock`, `catalog` (chỉ có đường gán thủ kho, bao-CR-810); danh mục dựng bằng `make_crud_router`: `/api/warehouses`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/inventory` | list inventory | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| POST | `/api/inventory/adjust` | adjust | `inventory.write` |  | tự dò: v2 `inventory` |
| GET | `/api/inventory/moves` | list moves | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/stock/balances` | Tồn kho hiện tại theo từng dòng tồn (màn Tồn kho của Kho sản xuất). | `stock.read` | `apply_scope`, `scope_condition` | tự dò: v2 `inventory` |
| GET | `/api/stock/docs` | Danh sách phiếu kho của sổ kho sản xuất, có lọc và phân trang. | `stock_doc.read` | `apply_scope` (pháp nhân đứng tên phiếu, người lập); `sort_by=extra_cost` chỉ nhận khi có `stock_value.read` phạm vi toàn bộ, thiếu thì bỏ khóa, xếp mặc định | Màn danh sách phiếu kho (M1) |
| POST | `/api/stock/docs` | Tạo phiếu kho nháp kèm các dòng; cấp số phiếu (tiền tố + id), tồn chưa đổi. | `stock_doc.create` | Công ty của phiếu phải trong phạm vi của người tạo (ngoài: 403) | Màn phiếu kho (M2) |
| POST | `/api/stock/docs/internal-move` | Ghi nhận nội bộ (plan bản 0.5 mục 4.1, 05-man-hinh D15): chuyển giữa hai kho con của CÙNG một kho vật lý. | `stock_doc.create` | Công ty trong phạm vi tạo (403); kho con đi hoặc đến là Lỗi / Hủy, khác kho vật lý, thiếu tồn: 400 `stock_doc_blocked` (luật 32, 7), không để lại phiếu; hai người cùng ghi tạo một dòng tồn thì máy lập lại cả phiếu, quá ba lần: 409 *Đang có người ghi cùng lúc, bấm lại* | Màn 2, nút *Ghi nhận* |
| POST | `/api/stock/docs/scrap-draft` | Chuyển hủy nhanh: lập một phiếu chuyển dạng hủy NHÁP từ các dòng tồn đã chọn của một kho con (phase-02 mục 11.3). | `stock_doc.create` | Phạm vi tạo của `stock_doc` (thủ kho: kho con đi thuộc kho mình); bước 0 trả 501 |  |
| GET | `/api/stock/docs/{doc_id}` | Một phiếu kho kèm các dòng. | `stock_doc.read` | `get_scoped` (ngoài phạm vi: 404); thiếu `stock_value.read` trong phạm vi công ty của phiếu thì mọi ô tiền `null`, mọi loại phiếu (D18) | Màn phiếu kho (M2) |
| PATCH | `/api/stock/docs/{doc_id}` | Sửa phiếu kho nháp; chỉ ghi các ô gửi lên, `lines` gửi lên là thay cả bộ dòng. | `stock_doc.write` | `get_scoped`; sau khi sửa phiếu vẫn phải trong phạm vi (403) | Màn phiếu kho (M2) |
| DELETE | `/api/stock/docs/{doc_id}` | Xóa phiếu kho nháp cùng các dòng. | `stock_doc.delete` |  | Màn danh sách phiếu kho (M1), màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/cancel` | Hủy một phiếu đã xác nhận: lập phiếu hủy ngược lại, xác nhận ngay; phiếu gốc chuyển đã hủy. | `stock_doc.cancel` | `get_scoped`; người hủy khác người lập (ô cấu hình `stock_distinct_confirmer`) | Màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/confirm` | Xác nhận phiếu kho: ghi sổ kho, đổi tồn; số phiếu giữ nguyên. | `stock_doc.approve` | `get_scoped`; lỗi chặn trả 400 mã `stock_doc_blocked`, danh sách ở `details`; ghi lùi quá ô `stock_backdate_days` (mặc định 7 ngày) cần thêm `stock.approve` | Màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/copy` | Sao chép một phiếu thành phiếu nháp mới (ngày hôm nay, cùng đầu phiếu và các dòng). | `stock_doc.create` | Phiếu nguồn trong phạm vi đọc, phiếu mới trong phạm vi tạo; chép từ phiếu đã hủy thì ghi `replaces_doc_id`; không chép phiếu hủy (400) | Màn phiếu kho (M2), nút *Sao chép* / *Lập lại từ phiếu này* |
| POST | `/api/stock/docs/{doc_id}/count-lines` | Lấy tồn sổ của kho vào phiếu điều chỉnh nháp (kiểm kê bản nhẹ): mỗi dòng tồn đang có hàng thêm một dòng đếm. | `stock.read`, `stock_doc.write` | Phiếu trong phạm vi ghi (`_load` + `_ensure_in_scope`); chỉ phiếu điều chỉnh nháp (400); không lấy dòng tồn đã có trên phiếu | Màn phiếu kho (M2), nút *Lấy tồn sổ của kho* |
| POST | `/api/stock/docs/{doc_id}/preview` | Xem trước một phiếu nháp: tồn trước, tồn sau từng dòng, lỗi chặn và cảnh báo. | `stock_doc.read` | `get_scoped`; số tiền chỉ có khi giữ `stock_value.read` | Màn phiếu kho (M2) |
| GET | `/api/stock/docs/{doc_id}/print` | Dữ liệu in một phiếu kho theo mẫu (phase-02 mục 13.9). | `stock_doc.print` | `scope_guard.load_scoped_doc(..., "print")`, ngoài phạm vi 404; bước 0 trả 501 |  |
| POST | `/api/stock/docs/{doc_id}/receive` | Nhận hàng của một phiếu gửi đã xác nhận (chuyển hai bước, phase-02 mục 6, 8). | `stock_doc.approve` | Phiếu gửi trong phạm vi đọc (`get_scoped`); luật nhận `get_receive_error` ở phần A; bước 0 trả 501 |  |
| POST | `/api/stock/docs/{doc_id}/start-review` | Gửi kiểm duyệt lại: mở phiên duyệt cho phiếu đã xác nhận khi phiên mới nhất không còn chạy (phase-02 mục 12.3). | `stock_doc.approve` | Phiếu trong phạm vi đọc (`get_scoped`); bước 0 trả 501 |  |
| GET | `/api/stock/items/{product_code}` | Chi tiết một mã ở một kho vật lý (`site_id`) hoặc Kho tổng: số theo kho con, tiền trong kỳ, nhập xuất, ĐMH. | `stock.read` | Như trên; ĐMH cần thêm `purchase_order.read`, `payment_request.read` và quyền tiền, lọc `apply_scope` của `purchase_order` và `company_id`; YCTT lọc `apply_scope` của `payment_request` | Màn chi tiết mã |
| GET | `/api/stock/lookup` | Tra tồn: `mode=item` mỗi mã một dòng, `mode=sub` mỗi mã mỗi kho con một dòng (có giữ hộ, hủy). | `stock.read` | Như trên | Màn tra cứu tồn |
| GET | `/api/stock/po-lines` | Dòng ĐMH cho ô chọn *Theo ĐMH* của phiếu kho, kèm các lần giao; không giá. | `stock_doc.create` | `is_company_in_scope` (công ty của phiếu trong phạm vi `stock_doc.create`; ngoài: danh sách rỗng); thiếu `company_id`: 400 | Màn phiếu kho (M2), ô chọn *Theo ĐMH* |
| POST | `/api/stock/po-lines/{po_item_id}/deliveries` | *Lần nhận mới*: tạo một lần giao nguồn 2 (ngoài kế hoạch), số nhận 0, kho thường của kho phiếu, để phiếu kho trỏ vào. | `stock_doc.create` | Như trên theo công ty của đơn (ngoài: 404); kho tổng, kho ngưng dùng, đơn nháp / từ chối / hủy: 400 | Màn phiếu kho (M2), *Lần nhận mới* |
| GET | `/api/stock/reasons` | Danh sách loại nhập xuất (cột Phân loại trên sheet), dùng cho ô chọn của phiếu kho và bộ lọc. | một trong: `stock_doc.read` / `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports` | Danh sách báo cáo kho kèm các ô lọc của từng báo cáo; giao diện dựng ô lọc theo đây. | `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports/{code}` | Một báo cáo kho theo bộ lọc: cột, các dòng (xếp, phân trang tại máy chủ), dòng tổng hoặc dòng kiểm, chú thích. | `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports/{code}/export` | Xuất Excel một báo cáo kho theo đúng bộ lọc và thứ tự đang xem. | `stock.export` |  | tự dò: v2 `inventory` |
| POST | `/api/stock/sites` | Tạo kho vật lý; không gửi kho con thì máy tạo kho con theo mẫu của loại địa điểm. | `warehouse.create` | Không lọc; loại 1..3 (422 ngoài khoảng); Nơi gia công thiếu nơi gia công: 400; trùng mã: 409 | Màn sửa kho |
| PATCH | `/api/stock/sites/{site_id}` | Sửa thông tin, địa chỉ, liên hệ của kho vật lý; kho con chép theo công ty, nơi gia công. | `warehouse.write` | Kho hệ thống: 400; đổi công ty khi kho con đã có phiếu: 400 | Màn sửa kho |
| GET | `/api/stock/sites/{site_id}/keepers` | Thủ kho của một kho vật lý (thấy mọi kho con), kể cả dòng gán cũ còn ở kho con. | `role.read` | Không lọc (quản trị phân quyền); không phải kho vật lý: 404 | Màn sửa kho (cụm b) |
| POST | `/api/stock/sites/{site_id}/keepers` | Gán một tài khoản làm thủ kho của kho vật lý (gồm mọi kho con); công ty trống là nhận hàng của mọi công ty. | `role.write` | Kho hệ thống: 400; tài khoản, công ty không có, tài khoản ngưng: 400; trùng (kho, người, công ty): 409 | Màn sửa kho (cụm b) |
| DELETE | `/api/stock/sites/{site_id}/keepers/{keeper_id}` | Gỡ một dòng gán thủ kho của kho vật lý hoặc của một kho con của nó. | `role.write` | Dòng gán không thuộc kho vật lý này: 404 | Màn sửa kho (cụm b) |
| GET | `/api/stock/sites/{site_id}/matrix` | Tồn một kho vật lý: mỗi mã một dòng, số theo từng kho con; `sub_id` thì tồn riêng một kho con. | `stock.read` | Tồn và phiếu đang vận chuyển: `scope_condition` của `stock` (công ty); *ĐMH đang về*: `apply_scope` của `purchase_order` và `company_id` gửi lên (thiếu `purchase_order.read` thì 0); tiền null khi thiếu `stock_value.read` | Màn tồn kho vật lý |
| POST | `/api/stock/sites/{site_id}/subs` | Thêm một kho con vào kho vật lý; mã trống thì máy gợi ý theo mã kho vật lý và loại. | `warehouse.create` | Kho hệ thống: 400 | Màn sửa kho |
| PATCH | `/api/stock/subs/{sub_id}` | Sửa kho con: tên, thứ tự, ngừng dùng, phân loại hàng nhận; mã và loại chỉ đổi khi chưa có phiếu. | `warehouse.write` | Kho con của kho hệ thống: 400 | Màn sửa kho |
| DELETE | `/api/stock/subs/{sub_id}` | Xóa kho con chưa có phiếu; có phiếu rồi thì chỉ ngừng dùng. | `warehouse.delete` | Đã có phiếu: 400 (chỉ ngừng dùng) | Màn sửa kho |
| GET | `/api/stock/total-matrix` | Tồn Kho tổng: mỗi mã một dòng, số theo từng kho vật lý, Đang vận chuyển, Kho cảng, thiếu so với mức. | `stock.read` | Như trên | Màn Kho tổng |
| GET | `/api/stock/total-matrix/expand` | Mở một dòng của Kho tổng: số theo kho con và các phiếu đang chuyển của một mã. | `stock.read` | Như trên | Màn Kho tổng |
| GET | `/api/stock/transit-docs` | Phiếu gửi còn hàng ở Đang vận chuyển, số ngày trên đường; `only_late=1` chỉ phiếu quá `late_days` (mặc định 7). | `stock.read` | Như trên | Màn Kho tổng |
| GET | `/api/stock/warehouse-tree` | Cây kho: Kho tổng, các kho vật lý kèm kho con, hai kho hệ thống; số mã còn hàng, số mã thiếu của mỗi kho. | `warehouse.read` | Danh mục kho không lọc; số mã, giá trị theo phạm vi `stock`; `short_count` null khi thiếu `stock.read`; tiền của kho vật lý chỉ có khi giữ `stock_value.read` cho mọi công ty của kho | Màn cây kho, màn sửa kho (bao-CR-810 phần A) |
| GET | `/api/warehouses` | Danh sách kho, có lọc và phân trang. | `warehouse.read` | `apply_scope` | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| POST | `/api/warehouses` | Thêm một dòng kho; chặn trùng mã, ghi nhật ký. | `warehouse.create` | Từ bao-CR-810 phần A luôn trả 400 *Tạo kho ở màn Danh sách kho mới (Kho > Thiết lập)*; tạo kho ở `POST /api/stock/sites` | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| GET | `/api/warehouses/export/csv` | Xuất kho ra tệp CSV theo bộ lọc đang chọn. | `warehouse.export` | `apply_scope` |  |
| POST | `/api/warehouses/import/csv` | Nhập kho hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `warehouse.import` | `scope_condition`; từ bao-CR-810 phần A dòng mới và dòng kho hệ thống bị bỏ qua kèm câu báo |  |
| GET | `/api/warehouses/{oid}` | Xem một dòng kho theo id. | `warehouse.read` | `get_scoped` |  |
| PATCH | `/api/warehouses/{oid}` | Sửa một dòng kho; chỉ ghi các ô gửi lên, ghi nhật ký. | `warehouse.write` | `get_scoped` |  |
| DELETE | `/api/warehouses/{oid}` | Xóa một dòng kho; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `warehouse.delete` | `get_scoped` |  |
| GET | `/api/warehouses/{warehouse_id}/keepers` | Danh sách thủ kho được gán cho một kho. | `role.read` | Không lọc (quản trị phân quyền) |  |
| POST | `/api/warehouses/{warehouse_id}/keepers` | Gán một tài khoản làm thủ kho của kho này (gán kho tổng là gồm mọi kho con). | `role.write` | Không lọc; trùng (kho, người, công ty): 409; tài khoản ngưng hoạt động: 400; từ cụm b kho con đã xếp vào kho vật lý: 400 *Gán thủ kho ở kho vật lý <tên> (<mã>)*, kho cũ chưa xếp gán như trước |  |
| DELETE | `/api/warehouses/{warehouse_id}/keepers/{keeper_id}` | Gỡ một dòng gán thủ kho khỏi kho. | `role.write` | Không lọc; dòng không thuộc kho: 404 |  |

## 2. Dữ liệu vào / ra chính

- **Ô chọn *Theo ĐMH*** (`GET /api/stock/po-lines`, bao-CR-810): tham số `company_id` (bắt buộc), `po_id` (lọc đúng một đơn, trước khi đếm và phân trang; không phải số: 400), `q`, phân trang. Mỗi dòng `po_id, po_code, misa_code, po_status, supplier_id,
  supplier_code, supplier_name, order_date, po_item_id, product_id, product_code, product_name, unit, unit_plan, warehouse_code,
  qty_order, progress_status, deliveries[]`; lần giao `id, delivery_no, warehouse_code, effective_warehouse_code, po_unit, unit_plan,
  ship_qty, received_qty, promised_date, received_date, created_source, created_source_label`. `unit_plan = {po_unit, stock_unit,
  needs_factor, suggested_factor}` tính cùng cách màn thủ kho (đơn vị dòng cho *Lần nhận mới*, đơn vị vận chuyển cho từng lần
  giao), nên hộp chọn không phải gọi API mã hàng (đòi `product.read`). `supplier_id` trống khi mã nhà cung cấp không còn trong
  danh mục. Không có trường giá nào. `POST .../deliveries` trả đúng một dòng lần giao như trên.

- **Ghi nhận nội bộ** (`POST /api/stock/docs/internal-move`, D15): vào `InternalMoveIn {company_id, from_sub_id, to_sub_id, doc_date?,
  note, lines[{product_id, brand_id?, condition, lot_id?, owner_type, owner_id, qty}]}`; máy lập phiếu chuyển `transfer_kind` = 1
  và xác nhận ngay trong một giao dịch (không nháp, không duyệt, không bắt lý do); ra như đường xác nhận (`posted`, `warnings`,
  `lines`, `doc`), 201.
- **Giá trên phiếu kho** (bao-CR-810 phần A, 05-man-hinh D18 + D19):
  - Không ai gõ giá phiếu nhập qua `POST` / `PATCH /api/stock/docs`, kể cả người có `stock_value.read`: máy chủ bỏ `unit_cost`,
    `entry_unit_cost`, `amount` của dòng phiếu nhập (mọi lý do, kể cả *Nhập tồn ban đầu*, *Nhập thành phẩm* lập trên màn). Lúc xác
    nhận máy điền: dòng theo ĐMH lấy giá dòng ĐMH; dòng khác lấy giá mua gần nhất của mã (dòng ĐMH trạng thái đã duyệt / nhận một phần / đã nhận / hoàn
    tất, CÙNG công ty với phiếu, cùng đơn vị tồn, giá lớn hơn 0, quy theo tỷ giá; đơn bị trả lại, chờ duyệt, đơn công ty khác không tính), chưa có thì 0 kèm cảnh báo luật 13 *Mã ... chưa có giá: mã chưa từng mua và phiếu không theo ĐMH,
    giá trị tạm ghi 0*. Lý do *không tính giá* giữ 0, không cảnh báo. Script nạp tồn ban đầu giữ giá của nó (không qua API).
  - Người thiếu `stock_value.read` trong phạm vi công ty của phiếu: máy chủ bỏ qua `unit_cost`, `entry_unit_cost`, `amount`,
    `sale_price`, `sale_amount`, `vat_rate`, `expense_amount` của dòng và `extra_cost` của đầu phiếu; phiếu trả về có mọi ô tiền
    `null` (`unit_cost`, `amount`, `expense_amount`, `sale_price`, `sale_amount`, `current_unit_cost`, `current_amount`, đầu phiếu
    `total_amount`, `extra_cost`, `price_updated_at`), mọi loại phiếu. Dòng đang có mà không gửi ô tiền thì giữ số đã lưu: kế toán
    điền giá bán rồi thủ kho lưu lại phiếu không làm mất số. Người có quyền vẫn nhập qua API giá bán và số tiền điều chỉnh giá trị.
  - Giá dòng ĐMH đổi (nút *Sửa giá*, *Điều chỉnh giá* sau duyệt, *Lưu* đơn đổi giá dòng đã nhận): sau khi ĐMH đã lưu, máy lập ngầm
    một phiếu điều chỉnh giá trị (`is_auto`, lý do *Điều chỉnh giá trị*, `source_type` 1 = ĐMH, mỗi dòng `qty` 0, `ref_line_id` trỏ
    dòng nhập gốc, `amount` là phần chênh) cho từng phiếu nhập theo ĐMH đã xác nhận, chưa hủy, rồi xác nhận ngay. Chia phần chênh:
    phần còn tồn = số nhập × min(1, tồn hiện tại của các dòng tồn của CHÍNH phiếu nhập (cùng kho, thương hiệu, tình trạng, lô) /
    tổng số nhập của mọi dòng nhập theo ĐMH, mọi ĐMH, vào cùng dòng tồn; phiếu nhập giá tay không tính), chia theo số lượng trong các dòng đó (chủ dự án chốt 15/12/2026,
    hướng B; giao nhiều lần vào cùng dòng tồn thì các lần chia nhau hàng còn lại, bản rà vòng 6 C1). Dòng tồn khác cùng mã cùng công ty (hàng ngoài ĐMH,
    hàng đã chuyển sang kho / kho con khác) không đổi giá trị; phần ứng với hàng đã xuất hoặc đã chuyển đi vào chi phí (dòng có ghi
    chú *Phần hàng đã xuất: vào chi phí*, `expense_amount`). Giá giảm thì mỗi dòng chỉ giảm tới hết giá trị đang có. Vào tồn + vào
    chi phí luôn bằng phần chênh.
    Mỗi lần chia phần chênh CỦA LẦN ĐÓ theo dòng tồn đang có (bản rà vòng 4 C5, A1 chọn hướng 2). Phần giảm vượt giá trị của một dòng
    vào chi phí ở dòng ghi chú *Phần kẹp ở dòng tồn (giảm vượt giá trị hoặc hoàn lại): vào chi phí*, đặt ở khóa của chính dòng bị kẹp; lần tăng sau, phần
    chia cho dòng đó (nếu còn hàng) trước hết hoàn phần bị kẹp còn treo về chi phí, phần dư mới vào giá trị dòng. Phần kẹp còn treo tính
    theo (ĐMH, dòng tồn): đi lại các dòng kẹp và dòng hoàn của ĐMH đó ở khóa đó theo thứ tự ghi, không xuống dưới 0; mọi dòng nhập
    của ĐMH tăng vào dòng tồn đó đều hoàn nó trước, ĐMH khác không đụng (bản rà vòng 7 C2, vòng 8 C1 + C2). Sửa giá A → B → A
    khi tồn không đổi thì mọi dòng tồn và chi phí về như cũ (N6); hàng ra giữa hai lần sửa thì phần đã ghi đi theo hàng. Phiếu điều
    chỉnh người lập tay giữ nguyên, máy không bù.
    Chênh dưới 1 đồng thì bỏ qua. Lỗi ở bước này không chặn việc của Thu mua: kho lỗi bị bỏ qua, các kho khác vẫn ghi; ghi log và
    một dòng nhật ký `stock_sync_failed` trên ĐMH; `PATCH /api/purchase-orders/{id}`, `POST .../reprice`, `POST .../adjust-prices`
    trả 200 kèm câu *Chưa cập nhật được giá trị kho, xem Lịch sử của đơn.* Hủy phiếu nhập thì máy hủy luôn các phiếu ngầm đó trong cùng giao dịch (phiếu hủy của phiếu ngầm
    mang ngày hôm nay). Trả nhà cung cấp theo dòng nhập gốc lấy giá hiện tại của dòng đó (gồm các lần điều chỉnh giá trị).
  - Sao chép phiếu (`POST /api/stock/docs/{id}/copy`) bởi người thiếu `stock_value.read`: phiếu mới bỏ mọi ô tiền như đường tạo.
  - `GET /api/stock/docs/{id}` của phiếu nhập: `unit_cost` / `amount` là giá lúc nhập; mỗi dòng có `current_unit_cost` /
    `current_amount` (giá sau các lần điều chỉnh giá trị; không có điều chỉnh thì bằng giá lúc nhập), đầu phiếu `price_updated_at`
    (lúc máy cập nhật theo ĐMH gần nhất, `null` nếu chưa lần nào). Màn ghi *giá đã cập nhật theo ĐMH ngày ...* theo trường này.
- **Phạm vi *của mình* của `stock` / `stock_doc`** (bao-CR-810 cụm b, D13 / G5, `core/scoping.KEEPER_SCOPED_ENTITIES`,
  `catalog/warehouse_rules.keeper_scope_cond`): *kho mình* như màn thủ kho (kho của dòng gán, dòng gán ở kho con đã xếp tính lên kho
  vật lý cha, cùng các kho con tới ba tầng), khớp công ty của dòng gán (trống là mọi công ty). Tồn, sổ, phiếu đang vận chuyển trong
  phạm vi `stock`: chỉ dòng ở kho mình; chưa được giao kho thì rỗng, KHÔNG lùi về phạm vi công ty. Phiếu kho trong phạm vi
  `stock_doc`: phiếu mình lập HỢP phiếu có kho đi hoặc kho đến là kho mình; chưa được giao kho thì chỉ phiếu mình lập. Phạm vi
  `assigned`, `proc` của hai khóa này rơi về *của mình* như cũ. Các đường tồn (`sites/{id}/matrix`, `total-matrix`, `lookup`,
  `items/{product_code}`) trả thêm `scope_message`: *Chưa được giao kho nào* khi mọi quyền đọc `stock` của người xem là *của mình* và
  họ chưa có dòng gán thủ kho nào; còn lại `null`. Script chỉ đọc `backend/scripts/kho_dem_pham_vi_own.py` đếm người bị ảnh hưởng.
  Cụm b lượt 3: *kho mình* là một câu SQL đệ quy (`warehouse_rules.keeper_warehouses`), hết cây kho; cột kho của phiếu gồm cả kho
  đến thật `dest_warehouse_id`. Người chỉ có phạm vi *của mình* (`own`, `assigned`, `proc`) trên `stock_doc`: lập, sửa, xác nhận
  phiếu khi kho đi, kho nhận hoặc kho đến thật thuộc kho mình; sửa, xóa, hủy chỉ phiếu mình lập; sai luật trả 403 kèm câu báo (phiếu
  ngoài phạm vi xem vẫn 404). `POST /api/stock/docs/{id}/count-lines` cần kho của phiếu trong phạm vi `stock.read` (403); `POST
  /api/stock/docs/{id}/preview` trả `qty_before` / `qty_after` null ở dòng có kho ngoài phạm vi `stock.read`. KB06 (màn và xuất
  Excel) của người chỉ có phạm vi *của mình* trên `stock`: chỉ mức của kho mình. `scope_message` chỉ khác null khi mọi quyền đọc là
  `own`, `assigned`, `proc`.
  Ba đường danh sách cũng trả `scope_message` (cùng chữ *Chưa được giao kho nào*): `GET /api/stock/balances` cùng luật bốn đường
  tồn (mọi quyền đọc `stock` là *của mình*, chưa gán kho); `GET /api/stock/docs` theo quyền đọc `stock_doc`, và chỉ khi người đó
  chưa lập phiếu nào (người chưa gán kho vẫn thấy phiếu mình lập; không xét ô lọc nên câu không bật tắt theo bộ lọc);
  `GET /api/goods-receipt/purchase-orders` theo luật sẵn có của màn thủ kho (danh sách rỗng, chưa gán kho, không có phạm vi
  `goods_receipt` rộng hơn *của mình*), trường `message` câu dài giữ nguyên. Còn lại `null`.
- **Nhật ký thay đổi của phiếu kho** (bản rà D18/D19 lỗi nhỏ 8): `core/change_log_read_policy.READ_GATED_COLUMNS` che `unit_cost`,
  `amount`, `expense_amount`, `sale_price`, `sale_amount` của `tab_stock_doc_line` và `extra_cost` của `tab_stock_doc` với người thiếu
  `stock_value.read`. Hạn chế đã biết: cổng xét theo khóa quyền, không theo phạm vi công ty; đường đọc nhật ký (Nhật ký hệ thống)
  không lọc theo phạm vi phiếu, nên người có `stock_value.read` ở công ty A đọc được giá trong nhật ký phiếu kho công ty B nếu họ
  mở được Nhật ký hệ thống.
- **Mô hình kho ba cấp** (bao-CR-810 phần A, thiết kế `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/`). Bộ mã ở
  `backend/app/core/stock_codes.py`, bản TypeScript ở `frontend-v2/src/shared/constants/statuses.ts`:
  - `warehouse_level` (`WarehouseLevel`): 0 Kho tổng, 1 Kho vật lý, 2 Kho con. Chỉ cấp 2 có tồn và nhận phiếu.
  - `sub_warehouse_kind` (`SubWarehouseKind`): 0 không phải kho con, 1 Dùng được, 2 Chờ kiểm, 3 Lỗi, 4 Giữ hộ, 5 Hủy.
  - `warehouse_type` đổi nhãn thành loại địa điểm: 1 Nhà máy, 2 Nơi gia công, 3 Thương mại, 4 Đang vận chuyển, thêm 5 Kho cảng.
  - Cột mới của `tab_warehouse` (migration `stock815`): `level`, `sub_kind`, `ward`, `province`, `contact_email`,
    `receiving_hours`, `sort_order`; ghi chú giao hàng dùng `note`. `GET /api/warehouses` trả thêm các cột này (chỉ đọc).
  - Luật loại kho con ở kho hệ thống: kho con `VANCHUYEN1` *Hàng đang đi đường* không mang loại (`sub_kind` 0); ở Đang vận chuyển,
    tình trạng và chủ hàng của dòng tồn quyết định. Kho cảng theo luật kho thường: `KHOCANG1`, `KHOCANGQ` có loại. Kho con hệ thống mang
    `warehouse_type` của cha (4 / 5). Các bảng tồn trả `sub_kind = null` chỉ ở dòng Đang vận chuyển.
  - Dòng máy tạo: `KHOTONG` (cấp 0); `VANCHUYEN` (cấp 1) với kho con `VANCHUYEN1`; `KHOCANG` (cấp 1) với hai kho con `KHOCANG1`
    *Hàng về cảng* (Dùng được) và `KHOCANGQ` *Chờ thông quan* (Chờ kiểm). Kho có trước giữ `level` = 2, `sub_kind` = 0 tới khi script
    chuyển dữ liệu cũ xếp lại.
  - Bảng mới `tab_warehouse_item_group` (`warehouse_id`, `item_group_id`, duy nhất theo cặp): kho con nhận phân loại hàng nào (plan
    bản 0.4 mục 2.3, M1). Ghi qua `item_group_ids` của đường kho con.
- **Dạng trả về của các đường mục 3.2 phase-01** (đường đang dựng, chưa có trong bảng mục 1). Lớp Pydantic ở
  `backend/app/modules/stock/warehouse_schema.py`; tên trường theo đề xuất của người dựng màn 3 / 7 / 8. Chung: danh sách trả
  `items` + `total` + `kpi`, tham số `page`, `page_size`, `sort_by`, `sort_dir`; mã hàng mỗi dòng có `product_id, product_code,
  product_name, brand_id, brand_name, unit_name, group_name`; **mọi trường tiền là `null` khi thiếu `stock_value.read`**; ĐMH
  đang về (`incoming_qty`) không cộng vào tồn nào; **`incoming_qty` và `reorder_qty` là `null` khi thiếu `purchase_order.read`**
  (cờ `can_see_incoming` ở gốc của màn 2, 3, 7, 8; giao diện hiện ô trống, không hiện 0); kho con Giữ hộ không có giá trị. Dòng gộp nhiều công ty (màn 3, 7, 8, tham số
  `company_id`) chỉ có tiền khi người xem được xem tiền mọi công ty trong dòng. Tên số theo plan bản 0.4 mục 3.1: *Đang tới*
  `arriving_qty`, *Thiếu so với mức* `short_qty`, *Cần đặt thêm* `reorder_qty`.
  **Luật xếp** (mọi đường có `sort_by`): ô trống (null, chuỗi rỗng) luôn xuống cuối dù xếp tăng hay giảm; dòng bằng nhau xếp theo khóa
  phụ cố định (`product_id`, `brand_id`, `site_id`, `sub_id`, tình trạng, lô, chủ hàng, `id`) nên trang 1, 2, 3 không lặp, không sót
  dòng. Truy vấn tồn có `order_by(id)`. Cùng nghĩa với `core/sort_order.py` (`with_stable_tiebreak`, `build_blank_last_order`); làm
  trong bộ nhớ vì dòng được gộp sau truy vấn.
  **Mức tối thiểu**: mức có thương hiệu so với đúng dòng thương hiệu đó; mức chung (không thương hiệu) mang ở một dòng của mã chưa có mức
  riêng (cờ `level_common` = true ở dòng đó, giao diện ghi *mức chung*) và so với tổng *dùng được + đang tới* của mọi dòng chưa có mức
  riêng. Ví dụ IDA 30, ABA 50, mức chung 60: không thiếu. Mức chung chỉ có hiệu lực khi mã còn ít nhất một thương hiệu chưa có mức riêng,
  hoặc mã chưa có dòng tồn nào, kể cả khi đã có mức riêng của một thương hiệu (khi đó máy dựng một dòng không thương hiệu để báo
  thiếu); mọi dòng tồn đã có mức riêng thì bỏ qua mức chung. Dòng chỉ có hàng giữ hộ không tính là dòng tồn và không mang mức chung; riêng dòng giữ hộ KHÔNG có thương hiệu thì mức chung vẫn gắn vào dòng không thương hiệu đó (cùng khóa mã + thương hiệu trống), số thiếu vẫn đúng vì hàng giữ hộ không cộng vào dùng được. *Đang tới* tính theo từng dòng gửi (mã, thương hiệu, tình trạng, chủ hàng): phiếu nhận vượt dòng này không bù cho dòng thiếu
  của cùng phiếu; luật cấm nhận vượt số gửi của từng dòng làm ở cụm (c). Màn 1
  (`short_count`), màn 2, màn 3, màn 7, màn 8 cùng một hàm. *Đang tới* của kho vật lý hiện chỉ gồm phiếu gửi tới kho đó; CHƯA cộng
  Kho cảng › Hàng về cảng có kho đích (dòng tồn ở Kho cảng chưa mang kho đích, làm ở cụm c). Kho tổng thì đã cộng.

| Đường | Lớp trả về | Ghi chú |
|---|---|---|
| `GET /api/stock/warehouse-tree` | `WarehouseTreeOut {total, sites[], system_sites[]}` | Mỗi kho vật lý `SiteOut`: thông tin, địa chỉ, `kind` (`total` / `site` / `transit` / `port`), `subs[]` (`SubOut`: `counted`, `misa_code`, `alias`, `item_group_ids`, `item_group_names`, `uses_stock_ledger`, `has_stock`, `has_docs`, `item_count` = số mã đang có tồn), `item_count`, `short_count`, `value` |
| `POST /api/stock/sites` | vào `SiteCreate`, ra `SiteOut` | `warehouse_type` 1..3; `subs` trống thì máy tạo theo mẫu loại địa điểm; mã kho con trống thì máy gợi ý (mã kho + `Q` / `L` / `H` / `G`) |
| `PATCH /api/stock/sites/{id}` | vào `SiteUpdate`, ra `SiteOut` | Không đổi mã, loại; kho hệ thống: 400 |
| `POST /api/stock/sites/{id}/subs` · `PATCH /api/stock/subs/{id}` · `DELETE /api/stock/subs/{id}` | vào `SubCreate` / `SubUpdate`, ra `SubOut` | Đổi mã, loại, xóa chỉ khi chưa có phiếu; `item_group_ids` gửi lên là thay cả bộ; `misa_code` trống thì lấy của kho vật lý |
| `GET /api/stock/sites/{id}/matrix` | `SiteMatrixOut {site, subs[], items[], total, kpi, can_see_value}` | Dòng `SiteMatrixRow`: `by_sub {"<sub_id>": qty}`, `on_hand_qty`, `usable_qty`, `pending_qc_qty`, `defect_qty`, `scrap_qty`, `held_qty`, `arriving_qty`, `incoming_qty`, `min_qty`, `short_qty`, `avg_cost`, `value`, `scrap_value`. Có `sub_id` thì dòng là `SubStockRow` (tình trạng, lô, chủ hàng `owner_type` / `owner_id` / `owner_name`: tên công ty của dòng khi là của mình, tên nhà cung cấp gia công khi là của nơi gia công, trống khi là của khách hoặc không tra được; lần nhập / xuất gần nhất; `last_in_doc_id`, `last_in_doc_code`, `last_in_reason` của lần vào gần nhất: cùng công ty, cùng kho con, cùng mã và thương hiệu, trong
phạm vi `stock` của người xem; dòng của phiếu hủy không tính). Dòng có `level_common`; gốc có `can_see_incoming`. Lọc `q, product_group, brand_id, sub_id, short, defect, pending_qc, incoming`; ở cách xem kho con (`sub_id`): `short=1` giữ mã thiếu so với mức của kho vật lý, `defect=1` giữ dòng tình trạng Lỗi (hoặc kho con Lỗi), `pending_qc=1` giữ dòng Chờ kiểm / Thu hồi (hoặc kho con Chờ kiểm) |
| `GET /api/stock/total-matrix` | `TotalMatrixOut {sites[], items[], total, kpi, can_see_value}` | `sites[]` là thứ tự cột (`ColumnOut`: `kind` `site` / `transit` / `port`). Dòng `TotalMatrixRow`: `by_site`, `transit_qty`, `port_qty`, `total_qty`, `total_value`, `usable_qty`, `pending_qc_qty`, `defect_qty`, `defect_value`, `scrap_qty`, `arriving_qty`, `incoming_qty`, `min_qty`, `short_qty`, `reorder_qty`, `held_qty` (giữ hộ, không cộng vào `total_qty`), `level_common`; gốc có `can_see_incoming`. `kpi`: `items_in_stock, total_value, defect_value, defect_items, short_items, transit_docs, transit_late_docs`. Lọc `q, company_id, product_group, brand_id, site_id, sub_kind, short, defect`; `sub_kind=4` giữ mã có hàng giữ hộ; không lọc `sub_kind=4` thì mã chỉ có hàng giữ hộ (không tồn, hủy, mức, đang về) không hiện |
| `GET /api/stock/total-matrix/expand?product_code=&brand_id=&company_id=` | `TotalExpandOut {subs[], transit[]}` | Mở một dòng màn 3. `brand_id=0` là hàng dùng chung (không thương hiệu); bỏ `brand_id` thì máy trả số của mọi thương hiệu, nên giao diện luôn gửi. `company_id` (0 hợp lệ) lọc cùng công ty với bảng. `subs[]` có dòng kho con *Hàng đang đi đường* (`site_kind` `transit`) mang số đang vận chuyển; `transit[]` là các phiếu tạo nên số đó, chỉ để xem, không cộng thêm |
| `GET /api/stock/transit-docs?late_days=7&only_late=1&company_id=&site_id=` | `TransitDocsOut {items[], total}` | Dòng: `id, code, from_site_id, from_name, to_site_id, to_name, shipped_at, item_count, days, is_late, direction`. Có `site_id` thì chỉ phiếu đi hoặc đến kho vật lý đó (so theo id) và `direction` = `out` (đi từ kho đang xem) / `in` (đến kho đang xem); không có `site_id` thì `direction` null |
| `GET /api/stock/lookup?mode=item\|sub` | `LookupOut {mode, sites[], items[], total, kpi, can_see_value}` | `sites[]` cho ô lọc Kho (`ColumnOut`). `item`: `LookupItemRow` (có `held_qty`, `level_common`); `sub`: `LookupSubRow` (dòng Đang vận chuyển / Kho cảng có `sub_kind` null, `site_kind`); `kpi.total_value` không gồm kho con Hủy (như `item`). `sub` nhận thêm `short` (mã thiếu so với mức của kho vật lý chứa dòng, cùng luật màn 2), `defect`, `pending_qc` (dòng có hàng lỗi / chờ kiểm); `kpi.short_items` = số cặp (kho vật lý, mã) đang thiếu trong các dòng. Lọc `q, company_id, product_group, brand_id, site_id, sub_kind`; xếp `sort_by` theo khóa của dòng (`product_code`, `total_qty`, `value` ở `item`; `product_code`, `qty`, `value` ở `sub`). Gốc có `can_see_incoming` |
| `GET /api/stock/items/{product_code}?site_id=&date_from=&date_to=` | `ItemDetailOut` | `product, site (null = Kho tổng), sites[], kpi, subs[], transit[], period (null khi thiếu quyền tiền; `in_value` / `out_value` chỉ dòng có số lượng, `adjust_value` là tổng có dấu của dòng chỉ đổi giá trị như phiếu điều chỉnh giá trị và giá theo ĐMH, `expense_value` là phần vào chi phí của các dòng điều chỉnh trong kỳ, `closing_value` = đầu kỳ + nhập − xuất + `adjust_value`), can_see_incoming (`kpi.incoming_qty`, `kpi.reorder_qty` null khi false), moves[], moves_total, purchase_orders (null khi thiếu quyền tiền)`. `moves[]` phân trang (`page`, `page_size` mặc định 50, trần 500): trang 1 là các dòng MỚI nhất của kỳ, trang 2 là các dòng ngay trước đó; trong trang xếp cũ trước (ngày chứng từ, giờ vào sổ, `id` tăng dần) để cột Tồn sau đọc từ trên xuống. Mỗi dòng có `id`; dòng của phiếu hủy có `is_reversal = true` và `reverses_doc_id` (id phiếu gốc, null ở dòng thường). `moves_opening_qty` / `moves_opening_value` là tồn trước dòng đầu của trang (tiền null khi thiếu quyền tiền); tồn đầu kỳ ở `period`. `transit[]` có `from_site_id`, `to_site_id`; có `site_id` thì chỉ gồm phiếu đi / đến kho đó (so theo id) và có `direction` (`out` / `in`) |
| `POST /api/stock/subs/{id}/qc-done` (cụm c) | vào `QcDoneIn {doc_date?, note, source_doc_id?, to_usable_sub_id?, to_defect_sub_id?, lines[{company_id, product_id, brand_id?, lot_id?, owner_type=1, owner_id=0, passed_qty, failed_qty}]}`, ra `QcDoneOut {docs[{id, code, to_sub_id, line_count}]}` | Kho con phải là Chờ kiểm. Kho đến mặc định: kho con Dùng được / Lỗi đứng đầu của cùng kho vật lý. Máy tách một phiếu chuyển cho mỗi (công ty, kho đến) theo C1, cùng `source_type` = phiếu kho, `source_id` = `source_doc_id` (hoặc phiếu đầu nhóm); lập và xác nhận trong một giao dịch, một phiếu lỗi thì không phiếu nào vào sổ. `passed_qty + failed_qty` > 0 và không vượt tồn của dòng; chủ hàng khác mình bị luật 31 chặn. Quyền `stock_doc.create` + `stock_doc.approve` |
| `GET /api/stock/sites/{id}/keepers` · `POST` (vào `{user_id, company_id?, note}`) · `DELETE /api/stock/sites/{id}/keepers/{keeper_id}` (cụm b) | ra danh sách như `/api/warehouses/{id}/keepers` (`id, warehouse_id, warehouse_name, user_id, user_name, company_id, company_name, note`) | Gán thủ kho theo kho vật lý, thủ kho thấy mọi kho con; thay tab Thủ kho cũ. Quyền `role.read` / `role.write`. Hai đường gán (mới theo kho vật lý, cũ `/api/warehouses/{id}/keepers`) chung luật `keeper_service.ensure_assignable`: Kho tổng, kho hệ thống cùng kho con của chúng: 400; kho con đã xếp: 400 kèm tên kho vật lý cha (chỉ đường cũ gặp). Nhận hàng mua (`/api/goods-receipt/...`) chỉ vào kho con Dùng được, Chờ kiểm, Lỗi hoặc kho cũ chưa xếp; Giữ hộ, Hủy: 400. Danh sách gồm cả dòng gán cũ còn ở kho con (`warehouse_name` là tên kho con), gỡ được ở đây. Gán ở kho vật lý mà người đó còn dòng gán cũ ở một kho con của nó: 409 *Người này đã được gán ở kho con <tên> (<mã>): gỡ ở đó trước hoặc chạy script dời dòng gán lên kho vật lý* (không xét công ty). *Kho mình* của thủ kho = kho vật lý được gán cùng mọi kho con; dòng gán ở kho con đã xếp tính lên cả kho vật lý cha; bỏ luật cũ cộng kho lỗi cùng kho tổng theo `is_defect`. Script `backend/scripts/kho_doi_thu_kho.py` dời dòng gán ở kho con lên kho vật lý (mặc định chỉ in, `--apply` mới ghi, có nhật ký; DB dev / prod phải xin chủ dự án) |
| `POST /api/stock/docs/{id}/receive` (phase-02 mục 6, 8; thay khung `ReceiveIn` của phase-01) | vào `TransitReceiveIn {doc_date?, to_sub_id, note?, lines[{line_id, usable_qty, defect_qty, shortage_action?}]}`, ra `TransitReceiveOut {docs[{id, doc_no, doc_type, transfer_kind}], warnings[{rule, level, message, line_no}], send}` | `line_id` là dòng của phiếu gửi. `usable_qty` vào `to_sub_id`, `defect_qty` vào kho con Lỗi của kho đến. `shortage_action` (`TransitShortageAction`: 1 vẫn còn đang đi, 2 hao hụt) bắt buộc khi `usable_qty + defect_qty` nhỏ hơn số còn phải nhận. `send` là phiếu gửi dạng `GET /docs/{id}`. Bước 0 trả 501 |
| `POST /api/stock/docs/{id}/confirm` (thêm, phase-02 mục 3.2) | vào thêm `lines?[{line_id, qty}]` (`ConfirmLineIn`, ô *Thực xuất*) | `qty` lớn hơn 0, không lớn hơn số trên phiếu, không vượt tồn (luật 37); dòng có đơn vị giao dịch thì gõ theo đơn vị đó. Bấm lần hai sau cảnh báo gửi lại `lines`. Bước 0: có `lines` thì 501 |
| `GET /api/stock/docs/{id}` (thêm, phase-02 mục 6, 12) | ra thêm `transit` (`TransitBlockOut {state, days, dest_site_id, dest_site_name, send_doc_id, send_doc_no, lines[{line_id, sent_qty, received_qty, defect_qty, lost_qty, remaining_qty, default_sub_id}], followups[{id, doc_no, doc_type, transfer_kind, to_warehouse_name, doc_date, posted_by_name, status}], can_receive}`) và `review` (`ReviewBlockOut {instance_id, state, can_restart, my_task_id, changed_after_approval}`) | `transit` chỉ phiếu gửi (mã 3) và phiếu nhận (mã 4); `state` là `TransitState` (1 đang vận chuyển, 2 đã nhận đủ). Bước 0: hai khóa luôn null |
| `POST /api/stock/docs/scrap-draft` (phase-02 mục 11.3) | vào `ScrapDraftIn {company_id, from_sub_id, to_sub_id?, doc_date?, note, lines[{product_id, brand_id, condition, lot_id, owner_type, owner_id, qty}]}`, ra phiếu nháp dạng `GET /docs/{id}` | `note` (lý do) bắt buộc, tối đa 500. Loại nhập xuất `CHUYEN_HUY` (*Chuyển chờ hủy*), kho nhận là kho con Hủy cùng kho vật lý. Bước 0 trả 501 |
| `POST /api/stock/docs/{id}/start-review` (phase-02 mục 12.3) | ra `ReviewBlockOut` | Bước 0 trả 501 |
| `GET /api/stock/docs/{id}/print?template=&show_value=` (phase-02 mục 13.9) | ra `StockDocPrintOut {template, templates[], company{name, address, tax_code}, doc{code, doc_no, is_draft, copy_kind, doc_date, doc_type, transfer_kind, reason_name, source_code, invoice_no, note, cost_note, driver_name, vehicle_no, receiver_name, deliverer_name, delivery_address, counter_company_name}, requester{name, department, position}, from_label, to_label, show_value, value_toggle{allowed, default_on}, has_brand_change, sheets[{key, title, subtitle, number_line, date_line, to_label, footer_line, columns[], lines[], total_qty, total_amount, signature_cells[{key, role, name, signature, signed_at}]}]}` | `template` là `StockPrintTemplate` (1 đến 8, mục 13.2), số khác: 400. Dòng in: `no, product_code, product_name, unit_name, brand_label, qty_requested, qty, usable_qty, defect_qty, diff_qty, shortage_action_label, target_sub_name, pack_qty, lot_no, mfg_date, unit_cost, amount, note`; ô tiền null khi không in giá. `copy_kind`: 1 bản lưu, 2 bản đi đường (chỉ mẫu 6). Ô *Người lập* có `signed_at` null. Bước 0 trả 501 |

## 3. Lỗi riêng của phân hệ

Chưa có.

## 4. Bộ lọc danh sách

- `GET /api/stock/docs` (bao-CR-810 D15): lọc thêm `transfer_kind`; không gửi thì ẩn phiếu ghi nhận nội bộ (kiểu 1). Mỗi phiếu có
  `transfer_kind`, `transfer_kind_label`, `warehouse_site_name`, `to_warehouse_site_name` (tên kho vật lý chứa kho con; rỗng khi là
  kho vật lý, kho cũ chưa xếp hoặc kho con của kho hệ thống).
  Cụm b lượt 4: người có cả grant *của mình* lẫn grant rộng được làm khi grant rộng thấy phiếu HOẶC luật kho mình cho phép (vế
  *phiếu mình lập* không mở công ty, kho khác; grant công ty mà người đó không gắn công ty nào thì không phủ gì). Phiếu chuyển do
  thủ kho kho giao xác nhận (nguồn là kho con của kho hệ thống thì thủ kho kho nhận). Gắn, gỡ tệp đính kèm phiếu kho với phạm vi
  *của mình*: chỉ phiếu mình lập. `POST /api/stock/po-lines/{id}/deliveries` với phạm vi *của mình*: kho phải thuộc kho mình (403).
  Che tồn ở kho ngoài phạm vi `stock.read`: `preview`, `confirm`, `cancel`, `internal-move` trả `qty_before` / `qty_after` /
  `qty_change` null và câu *Không đủ tồn* / *Ghi lùi làm tồn âm* không kèm số (cả `error.message` lẫn `details`); phiếu có dòng
  đếm ở kho đó: tạo, sửa phiếu nháp, sao chép trả 403; đọc phiếu thì dòng đếm có `book_qty`, `qty` null, `is_count_line` vẫn đúng.
  `GET /api/stock/docs?warehouse_id=` khớp kho đi, kho nhận hoặc kho đến thật. `POST /api/stock/sites/{id}/keepers`: 409 khi còn
  dòng gán cũ CÙNG công ty ở kho con; gán ở kho con mà kho vật lý cha đã có dòng gán cùng người, cùng công ty cũng 409.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 15/12/2026 | bao-CR-810 phase-02 bước 0 | Khai hợp đồng: thêm `POST /docs/{id}/receive` (`TransitReceiveIn`, thay khung `ReceiveIn` cũ), `POST /docs/scrap-draft`, `POST /docs/{id}/start-review`, `GET /docs/{id}/print`; `confirm` nhận thêm `lines` (*Thực xuất*); `GET /docs/{id}` thêm khóa `transit`, `review` (null tới phần A). Bộ mã `transfer_kind` 3, 4, `transit_shortage_action`, `transit_state`, `stock_print_template`; loại nhập xuất `CHUYEN_HUY`; khóa quyền `stock_scrap.cancel`. Đường mới trả 501 tới khi có logic |
| 15/12/2026 | bao-CR-810 phần A (owner_name) | `SubStockRow` thêm `owner_name` theo `owner_type` (một hàm dùng chung `stock/owner_names.list_owner_names`) |
| 15/12/2026 | bao-CR-810 phần A (rà lượt 4 N2) | Nhận hàng ĐMH (`POST /api/goods-receipt/purchase-orders/{po_id}/receipts`, hủy lần nhận, *Thử ghi lại*): câu thiếu tồn của kho ngoài phạm vi `stock.read` của người bấm trả bản không số (như màn Kho). Câu lỗi đồng bộ ghi vào dòng chờ, màn ĐMH và nhật ký ĐMH luôn là bản không số; bản đủ số chỉ ở log máy chủ. Không đổi đường, không đổi khuôn trả. |
| 14/12/2026 | bao-CR-810 phần A (cụm b lượt 4) | Hai grant: grant rộng HOẶC luật kho mình; phiếu chuyển do thủ kho kho giao xác nhận; tệp đính kèm chỉ phiếu mình lập với phạm vi của mình; *Lần nhận mới* chỉ kho mình; che tồn chung ở `preview` / `confirm` / `cancel` / `internal-move` (thêm `qty_change`, câu thiếu tồn bỏ số); dòng đếm ở kho ngoài phạm vi tồn: 403 khi tạo, sửa, sao chép, đọc thì `book_qty` / `qty` null; lọc `warehouse_id` gồm kho đến thật; gán thủ kho 409 theo công ty, chặn cả chiều kho con; thẻ kho thêm `reverses_doc_id`; `brand_name` của dòng tồn không thương hiệu là *Chưa có thương hiệu*, của dòng nhận hàng mã chưa có thương hiệu là *Chưa có thương hiệu (nhập kho là DEGO)* (bỏ *Dùng chung*); dòng điều chỉnh tăng gõ tay bỏ trống thương hiệu lấy thương hiệu của mã, không có thì DEGO |
| 15/12/2026 | bao-CR-810 phần A (thẻ kho, chạy thử giá kho G1, G3) | `GET /api/stock/items/{product_code}`: khối `period` thêm `adjust_value` (dòng chỉ đổi giá trị, không còn cộng vào `in_value` / `out_value`) và `expense_value` (phần vào chi phí của dòng điều chỉnh trong kỳ); `closing_value` cộng `adjust_value`. Lịch sử ĐMH của *Sửa giá sau duyệt* bỏ tiền tố lặp |
| 15/12/2026 | bao-CR-810 phần A (giá, rà vòng 8) | Phần kẹp còn treo tính theo (ĐMH, dòng tồn), không gộp qua ĐMH khác (C1); đi lại theo thứ tự ghi, không xuống dưới 0, nên dòng hoàn mồ côi sau khi hủy phiếu nhập đã kẹp không bù mất lần kẹp sau (C2). Phiếu ngầm khóa dòng tồn trước mọi câu đọc thường (N1). Không đổi đường, không đổi khuôn trả |
| 15/12/2026 | bao-CR-810 phần A (giá, rà vòng 7) | Tổng số nhập theo dòng tồn cộng mọi ĐMH: hai ĐMH khác nhau cùng vào một dòng tồn thì chia nhau hàng còn lại (C1). Phần kẹp còn treo tính theo dòng tồn, mọi dòng nhập và mọi ĐMH tăng vào dòng đó đều hoàn nó trước (C2). Không đổi đường, không đổi khuôn trả |
| 15/12/2026 | bao-CR-810 phần A (giá, rà vòng 6) | Giao nhiều lần (hoặc một phiếu hai dòng) cùng vào một dòng tồn: các lần chia nhau hàng còn lại theo số nhập, không lần nào coi trọn dòng tồn là của mình (C1). Phiếu ngầm chỉ khóa dòng tồn ở kho của phiếu nhập (G1). Giới hạn đã biết: hàng chuyển đi rồi chuyển về không về đúng giá ĐMH (N1, để hướng C) |
| 15/12/2026 | bao-CR-810 phần A (giá, hướng B) | Phiếu ngầm theo ĐMH chỉ chia phần chênh cho dòng tồn của chính phiếu nhập; hàng ngoài ĐMH và hàng đã chuyển sang kho khác không đổi giá trị, phần của hàng đã chuyển đi vào chi phí. Ghi chú phần kẹp đổi thành *Phần kẹp ở dòng tồn (giảm vượt giá trị hoặc hoàn lại): vào chi phí* (N1 kiểm thử lần 2) |
| 14/12/2026 | bao-CR-810 phần A (giá vòng 5, C5) | Phiếu ngầm theo ĐMH quay về chia phần chênh của từng lần (bỏ cách cộng dồn của vòng 4, sai khi có hàng ra giữa hai lần sửa); phần bị kẹp ghi ở dòng ghi chú riêng *Phần giảm vượt giá trị dòng tồn: vào chi phí* tại khóa dòng bị kẹp và được hoàn ở lần tăng sau. Seed khai thương hiệu DEGO khi danh mục chưa có (N13) |
| 14/12/2026 | bao-CR-810 phần A (giá vòng 4) | Phiếu ngầm theo ĐMH chia trên phần chênh cộng dồn, ghi phần khác so với các phiếu ngầm đã ghi (N6); khóa dòng tồn theo thứ tự của hàm xác nhận (N7); giá mua gần nhất của đơn không ghi công ty xét cả kho ở lần giao và kho vật lý cha (N8); câu báo phiếu kho (chưa bật sổ, ngưng dùng, Giữ hộ, chốt sổ) gọi kho con *Kho vật lý › Kho con* (N11) |
| 14/12/2026 | bao-CR-810 phần A (giá vòng 3, C4) | Mọi lối nhập lấy thương hiệu của mã, mã chưa có thì DEGO (`stock/receipt_brand.resolve_receipt_brand`): nhận theo ĐMH, màn thủ kho, phiếu nhập lập tay bỏ trống, nạp tồn ban đầu. `GET /api/goods-receipt/filter-options` id thương hiệu 0 đổi tên *Chưa có thương hiệu (nhập kho là DEGO)* |
| 14/12/2026 | bao-CR-810 phần A (cụm b lượt 3, phần 2) | Thêm `scope_message` ở `GET /api/stock/docs`, `GET /api/stock/balances`, `GET /api/goods-receipt/purchase-orders`; `POST /api/stock/sites/{id}/keepers` trả 409 khi người đó còn dòng gán cũ ở kho con |
| 14/12/2026 | bao-CR-810 phần A (cụm b lượt 3) | Phạm vi *của mình* tính cả kho đến thật; lập, sửa, xác nhận phiếu chỉ ở kho mình, sửa, xóa, hủy chỉ phiếu mình lập (403 kèm câu báo); `count-lines` cần tồn trong phạm vi, `preview` che tồn ở kho ngoài phạm vi; KB06 lọc theo kho mình; `scope_message` không báo khi có quyền rộng hơn |
| 14/12/2026 | bao-CR-810 phần A (giá vòng 3) | Phiếu ngầm theo ĐMH vào dòng tồn của phiếu nhập trước, giá giảm không làm giá trị tồn âm; lỗi một kho không bỏ cả lượt, có nhật ký `stock_sync_failed` trên ĐMH và câu báo ở ba đường sửa ĐMH; dòng nhập một luật thương hiệu (thương hiệu của mã, không thì DEGO: sửa ở lượt C4 cùng ngày); câu báo hủy phiếu nhập nêu phiếu đã lấy hàng; câu báo gọi kho con kèm kho vật lý; thẻ kho thêm `is_reversal`, dòng phiếu hủy ghi *Hủy phiếu <số>* |
| 14/12/2026 | bao-CR-810 phần A (cụm b lượt 2) | Phạm vi *của mình* của `stock` / `stock_doc` theo kho được giao làm thủ kho (D13 / G5); `scope_message` ở các đường tồn; nhật ký phiếu kho che cột tiền với người thiếu `stock_value.read`; hai đường gán thủ kho chung một luật (Kho tổng, kho hệ thống: 400); nhận hàng mua không vào kho Giữ hộ, Hủy |
| 14/12/2026 | bao-CR-810 phần A (rà D18/D19) | Phiếu ngầm theo ĐMH chia phần còn tồn theo tổng tồn của mã ở mọi kho cùng công ty, mỗi kho một phiếu, phần còn lại một dòng vào chi phí (C1); giá mua gần nhất chỉ ĐMH đã duyệt cùng công ty (C2); chênh dưới 1 đồng bỏ qua, phiếu tay không bị bù, trả nhà cung cấp theo giá hiện tại, phiếu hủy của phiếu ngầm mang ngày hôm nay; sao chép phiếu bỏ ô tiền và không xếp theo `extra_cost` khi thiếu quyền |
| 14/12/2026 | bao-CR-810 phần A (rà vòng 4) | Bỏ cột `transfer_kind` thêm nhầm ở `StockReason` (C1). Ghi nhận nội bộ chỉ đi giữa các kho con không phải Lỗi / Hủy; chuyển ra khỏi Lỗi / Hủy cùng kho vật lý cũng là chuyển lỗi / hủy (N4-1). Phiếu chuyển: gửi lại đúng ô bên nhận cũ thì bên nhận vẫn theo bên gửi mới (N4-2). `internal-move` lập lại cả phiếu khi hai người cùng tạo dòng tồn, quá ba lần trả 409 (N4-3). Phiếu chuyển lỗi / hủy đã xác nhận không sửa ghi chú thành rỗng (N4-4) |
| 14/12/2026 | bao-CR-810 phần A (D18, D19) | Phiếu nhập qua API không nhận giá gõ tay; máy điền giá ĐMH hoặc giá mua gần nhất, chưa có thì 0 (câu luật 13 mới). Người thiếu `stock_value.read` không nhập, không thấy ô tiền nào ở mọi loại phiếu (bỏ miễn trừ phiếu nhập thường); ô tiền vắng mặt khi lưu thì giữ số đã lưu. Giá ĐMH đổi thì máy lập ngầm phiếu điều chỉnh giá trị; hủy phiếu nhập hủy luôn phiếu ngầm. Chi tiết phiếu nhập thêm `price_updated_at`, `current_unit_cost`, `current_amount`. `SubStockRow` thêm `company_id`, `lot_id`, `owner_id` |
| 14/12/2026 | bao-CR-810 phần A (D15) | Thêm `POST /api/stock/docs/internal-move` (ghi nhận nội bộ). Phiếu kho có `transfer_kind` (bộ mã `TransferKind`, migration `stock820`) và `transfer_kind_label`; phiếu chuyển vào kho con Lỗi / Hủy cùng kho vật lý máy xếp là chuyển lỗi / hủy, bắt ghi lý do (luật 32). `GET /api/stock/docs` ẩn ghi nhận nội bộ khi không gửi `transfer_kind`. Phiếu chuyển: `to_brand_id` / `to_lot_id` trống thì lấy `brand_id` / `lot_id` ngay lúc lưu. `ItemKpi` (màn 7) thêm `level_common`. Danh sách phiếu thêm `warehouse_site_name`, `to_warehouse_site_name`. Mức chung vẫn áp khi mã chưa có dòng tồn dù có mức riêng (N3-1); dòng chỉ giữ hộ không mang mức chung (G3-2) |
| 14/12/2026 | bao-CR-810 phần A (rà cụm a vòng 2) | `last_in_doc_*` của cách xem kho con lọc theo công ty, phạm vi `stock`, bỏ dòng phiếu hủy (C6, G2-3). Mức chung bỏ qua khi mọi thương hiệu đã có mức riêng; cờ `level_common` ở dòng màn 2, 3, 8. *Đang tới* theo từng dòng gửi. `incoming_qty` / `reorder_qty` null khi thiếu `purchase_order.read`, cờ `can_see_incoming` ở gốc màn 2, 3, 7, 8. Màn 7 trang trống trả tồn đầu kỳ ở `moves_opening_*`. `PATCH /api/warehouses/{id}` không đổi loại của kho con (400). Migration `stock819` (thay cho sửa `stock818`) |
| 14/12/2026 | bao-CR-810 phần A (rà cụm a, rà phần C vòng 2) | Phạm vi: phiếu đang vận chuyển (`transit-docs`, *Đang tới*, `transit[]`) lọc phạm vi `stock`; *ĐMH đang về* và ĐMH màn 7 lọc phạm vi `purchase_order` + `company_id`, YCTT lọc phạm vi `payment_request`. Mức chung so với tổng các thương hiệu chưa có mức riêng; `short_count` màn 1 trừ đang tới, null khi thiếu `stock.read`. Sổ màn 7: trang 1 mới nhất, trong trang cũ trước, thêm `moves_opening_qty` / `moves_opening_value` và `id` của dòng. `from_site_id` / `to_site_id` trên `transit[]` và `transit-docs`. `lookup?mode=sub` không cộng Hủy vào `total_value`. `PATCH /api/stock/sites/{id}` bỏ qua `name` / `is_active` null. `POST /api/warehouses` và dòng mới của CSV không tạo kho (400). `lookup?mode=sub` nhận `short`, `defect`, `pending_qc` và trả đúng `short_items`. `SubStockRow` thêm `last_in_doc_id`, `last_in_doc_code`, `last_in_reason` (05-man-hinh D6). Phiếu ghi tình trạng và luật 31 đọc loại địa điểm theo kho cha; `stock818` chép loại 4 / 5 xuống kho con hệ thống |
| 14/12/2026 | bao-CR-810 phần A (rà phần C) | Sổ màn 7 (`moves[]`) xếp cũ trước, khóa phụ `id`. `direction` (`out` / `in`) trên `transit[]` màn 7 và dòng `transit-docs`; `transit-docs` nhận `site_id`. Luật xếp chung: ô trống xuống cuối, khóa phụ cố định (mục 2). `held_qty` ở dòng `total-matrix` và `lookup?mode=item`; `total-matrix` nhận `sub_kind=4` (lọc Giữ hộ). Cách xem kho con nhận `short`, `defect`, `pending_qc` |
| 14/12/2026 | bao-CR-810 phần A | `GET /api/warehouses` trả thêm `purchasable` (ô chọn kho YCMH / ĐMH chỉ lấy dòng có cờ: kho vật lý thường, kho cũ chưa xếp; không Kho tổng, Kho cảng, Đang vận chuyển, kho con). Danh mục kho cũ, CSV không sửa / xóa dòng hệ thống và kho con của chúng, không tạo loại 4 / 5 (400). `SubOut.item_count`. Kho con `VANCHUYEN1` không mang loại kho con (`sub_kind` 0, migration `stock818`). Ghi hợp đồng `qc-done` và gán thủ kho theo kho vật lý (mục 2, chưa có đường) |
| 12/12/2026 | bao-CR-810 phần A cụm (a) | Thêm 11 đường `/api/stock/warehouse-tree`, `sites`, `subs`, `matrix`, `total-matrix`, `lookup`, `items` (mục 1). `/api/warehouses` POST / PATCH bỏ qua `parent_id`, `is_group`, `uses_stock_ledger`, `is_defect` (máy tự đặt theo cấp và loại kho con); kho hệ thống không sửa, không xóa (400). `product_group` nhận số loại mã (`ItemRole` 1..4) hoặc tên nhóm hàng; `brand_id=0` là hàng dùng chung; `company_id=0` hợp lệ. Mọi dòng bảng tồn có thêm `item_role`. Luật 31: kho con Giữ hộ chỉ nhận hàng của khách / nơi gia công, kho con khác chỉ nhận hàng của mình. Tình trạng dòng phiếu do loại kho con quyết định |
| 12/12/2026 | bao-CR-810 phần A | Bộ mã cấp kho, loại kho con, thêm Kho cảng; bảy cột mới của `tab_warehouse` (migration `stock815`) và ba dòng kho máy tạo; hợp đồng dạng trả về của bộ màn kho ba cấp (mục 2). Đường `total-matrix/expand` tách riêng, `transit-docs` nhận `late_days` / `only_late` |
| 12/12/2026 | bao-CR-810 | Thêm hai đường ô chọn *Theo ĐMH* của phiếu kho (`stock/po_lines_controller.py`, dòng có `product_id`) và ba đường gán thủ kho (`catalog/keeper_controller.py`). Ô chọn trả thêm `supplier_id` của đơn và `unit_plan` cho dòng, từng lần giao; nhận tham số `po_id` |
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
