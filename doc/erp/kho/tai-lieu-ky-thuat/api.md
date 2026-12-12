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

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 12/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `inventory`, `stock`, `catalog` (chỉ có đường gán thủ kho, bao-CR-810); danh mục dựng bằng `make_crud_router`: `/api/warehouses`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/inventory` | list inventory | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| POST | `/api/inventory/adjust` | adjust | `inventory.write` |  | tự dò: v2 `inventory` |
| GET | `/api/inventory/moves` | list moves | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/stock/balances` | Tồn kho hiện tại theo từng dòng tồn (màn Tồn kho của Kho sản xuất). | `stock.read` | `apply_scope`, `scope_condition` | tự dò: v2 `inventory` |
| GET | `/api/stock/docs` | Danh sách phiếu kho của sổ kho sản xuất, có lọc và phân trang. | `stock_doc.read` | `apply_scope` (pháp nhân đứng tên phiếu, người lập) | Màn danh sách phiếu kho (M1) |
| POST | `/api/stock/docs` | Tạo phiếu kho nháp kèm các dòng; cấp số phiếu (tiền tố + id), tồn chưa đổi. | `stock_doc.create` | Công ty của phiếu phải trong phạm vi của người tạo (ngoài: 403) | Màn phiếu kho (M2) |
| GET | `/api/stock/docs/{doc_id}` | Một phiếu kho kèm các dòng. | `stock_doc.read` | `get_scoped` (ngoài phạm vi: 404); giá của phiếu xuất, phiếu chuyển chỉ có khi giữ `stock_value.read` | Màn phiếu kho (M2) |
| PATCH | `/api/stock/docs/{doc_id}` | Sửa phiếu kho nháp; chỉ ghi các ô gửi lên, `lines` gửi lên là thay cả bộ dòng. | `stock_doc.write` | `get_scoped`; sau khi sửa phiếu vẫn phải trong phạm vi (403) | Màn phiếu kho (M2) |
| DELETE | `/api/stock/docs/{doc_id}` | Xóa phiếu kho nháp cùng các dòng. | `stock_doc.delete` |  | Màn danh sách phiếu kho (M1), màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/cancel` | Hủy một phiếu đã xác nhận: lập phiếu hủy ngược lại, xác nhận ngay; phiếu gốc chuyển đã hủy. | `stock_doc.cancel` | `get_scoped`; người hủy khác người lập (ô cấu hình `stock_distinct_confirmer`) | Màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/confirm` | Xác nhận phiếu kho: ghi sổ kho, đổi tồn; số phiếu giữ nguyên. | `stock_doc.approve` | `get_scoped`; lỗi chặn trả 400 mã `stock_doc_blocked`, danh sách ở `details`; ghi lùi quá ô `stock_backdate_days` (mặc định 7 ngày) cần thêm `stock.approve` | Màn phiếu kho (M2) |
| POST | `/api/stock/docs/{doc_id}/copy` | Sao chép một phiếu thành phiếu nháp mới (ngày hôm nay, cùng đầu phiếu và các dòng). | `stock_doc.create` | Phiếu nguồn trong phạm vi đọc, phiếu mới trong phạm vi tạo; chép từ phiếu đã hủy thì ghi `replaces_doc_id`; không chép phiếu hủy (400) | Màn phiếu kho (M2), nút *Sao chép* / *Lập lại từ phiếu này* |
| POST | `/api/stock/docs/{doc_id}/count-lines` | Lấy tồn sổ của kho vào phiếu điều chỉnh nháp (kiểm kê bản nhẹ): mỗi dòng tồn đang có hàng thêm một dòng đếm. | `stock.read`, `stock_doc.write` | Phiếu trong phạm vi ghi (`_load` + `_ensure_in_scope`); chỉ phiếu điều chỉnh nháp (400); không lấy dòng tồn đã có trên phiếu | Màn phiếu kho (M2), nút *Lấy tồn sổ của kho* |
| POST | `/api/stock/docs/{doc_id}/preview` | Xem trước một phiếu nháp: tồn trước, tồn sau từng dòng, lỗi chặn và cảnh báo. | `stock_doc.read` | `get_scoped`; số tiền chỉ có khi giữ `stock_value.read` | Màn phiếu kho (M2) |
| GET | `/api/stock/po-lines` | Dòng ĐMH cho ô chọn *Theo ĐMH* của phiếu kho, kèm các lần giao; không giá. | `stock_doc.create` | `is_company_in_scope` (công ty của phiếu trong phạm vi `stock_doc.create`; ngoài: danh sách rỗng); thiếu `company_id`: 400 | Màn phiếu kho (M2), ô chọn *Theo ĐMH* |
| POST | `/api/stock/po-lines/{po_item_id}/deliveries` | *Lần nhận mới*: tạo một lần giao nguồn 2 (ngoài kế hoạch), số nhận 0, kho thường của kho phiếu, để phiếu kho trỏ vào. | `stock_doc.create` | Như trên theo công ty của đơn (ngoài: 404); kho tổng, kho ngưng dùng, đơn nháp / từ chối / hủy: 400 | Màn phiếu kho (M2), *Lần nhận mới* |
| GET | `/api/stock/reasons` | Danh sách loại nhập xuất (cột Phân loại trên sheet), dùng cho ô chọn của phiếu kho và bộ lọc. | một trong: `stock_doc.read` / `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports` | Danh sách báo cáo kho kèm các ô lọc của từng báo cáo; giao diện dựng ô lọc theo đây. | `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports/{code}` | Một báo cáo kho theo bộ lọc: cột, các dòng (xếp, phân trang tại máy chủ), dòng tổng hoặc dòng kiểm, chú thích. | `stock.read` |  | tự dò: v2 `inventory` |
| GET | `/api/stock/reports/{code}/export` | Xuất Excel một báo cáo kho theo đúng bộ lọc và thứ tự đang xem. | `stock.export` |  | tự dò: v2 `inventory` |
| GET | `/api/warehouses` | Danh sách kho, có lọc và phân trang. | `warehouse.read` | `apply_scope` | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| POST | `/api/warehouses` | Thêm một dòng kho; chặn trùng mã, ghi nhật ký. | `warehouse.create` |  | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| GET | `/api/warehouses/export/csv` | Xuất kho ra tệp CSV theo bộ lọc đang chọn. | `warehouse.export` | `apply_scope` |  |
| POST | `/api/warehouses/import/csv` | Nhập kho hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `warehouse.import` | `scope_condition` |  |
| GET | `/api/warehouses/{oid}` | Xem một dòng kho theo id. | `warehouse.read` | `get_scoped` |  |
| PATCH | `/api/warehouses/{oid}` | Sửa một dòng kho; chỉ ghi các ô gửi lên, ghi nhật ký. | `warehouse.write` | `get_scoped` |  |
| DELETE | `/api/warehouses/{oid}` | Xóa một dòng kho; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `warehouse.delete` | `get_scoped` |  |
| GET | `/api/warehouses/{warehouse_id}/keepers` | Danh sách thủ kho được gán cho một kho. | `role.read` | Không lọc (quản trị phân quyền) | tự dò: v2 `inventory` |
| POST | `/api/warehouses/{warehouse_id}/keepers` | Gán một tài khoản làm thủ kho của kho này (gán kho tổng là gồm mọi kho con). | `role.write` | Không lọc; trùng (kho, người, công ty): 409; tài khoản ngưng hoạt động: 400 | tự dò: v2 `inventory` |
| DELETE | `/api/warehouses/{warehouse_id}/keepers/{keeper_id}` | Gỡ một dòng gán thủ kho khỏi kho. | `role.write` | Không lọc; dòng không thuộc kho: 404 | tự dò: v2 `inventory` |

## 2. Dữ liệu vào / ra chính

- **Ô chọn *Theo ĐMH*** (`GET /api/stock/po-lines`, bao-CR-810): tham số `company_id` (bắt buộc), `po_id` (lọc đúng một đơn, trước khi đếm và phân trang; không phải số: 400), `q`, phân trang. Mỗi dòng `po_id, po_code, misa_code, po_status, supplier_id,
  supplier_code, supplier_name, order_date, po_item_id, product_id, product_code, product_name, unit, unit_plan, warehouse_code,
  qty_order, progress_status, deliveries[]`; lần giao `id, delivery_no, warehouse_code, effective_warehouse_code, po_unit, unit_plan,
  ship_qty, received_qty, promised_date, received_date, created_source, created_source_label`. `unit_plan = {po_unit, stock_unit,
  needs_factor, suggested_factor}` tính cùng cách màn thủ kho (đơn vị dòng cho *Lần nhận mới*, đơn vị vận chuyển cho từng lần
  giao), nên hộp chọn không phải gọi API mã hàng (đòi `product.read`). `supplier_id` trống khi mã nhà cung cấp không còn trong
  danh mục. Không có trường giá nào. `POST .../deliveries` trả đúng một dòng lần giao như trên.

## 3. Lỗi riêng của phân hệ

Chưa có.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 12/12/2026 | bao-CR-810 | Thêm hai đường ô chọn *Theo ĐMH* của phiếu kho (`stock/po_lines_controller.py`, dòng có `product_id`) và ba đường gán thủ kho (`catalog/keeper_controller.py`). Ô chọn trả thêm `supplier_id` của đơn và `unit_plan` cho dòng, từng lần giao; nhận tham số `po_id` |
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
