# TÀI LIỆU API — KHO

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`), nhóm (tag) `inventory`, `warehouse`.
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 14/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `inventory`, `finished_stock`; danh mục dựng bằng `make_crud_router`: `/api/warehouses`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/finished-lots` | Tồn thành phẩm theo lô, mỗi lô ở mỗi kho một dòng: số lô, lệnh sản xuất, ngày SX, HSD, đơn vị sản xuất, kho, tồn, đang giữ cho đơn hàng, khả dụng. | `finished_lot.read` |  | tự dò: v2 `inventory` |
| POST | `/api/finished-lots` | Khai lô cho hàng tồn: nhập thêm tồn đầu, hoặc `from_unassigned` gắn số lô cho hàng đang có mà chưa khai lô. 409 khi lô trùng hay số gắn vượt số chưa khai lô; 403 khi công ty ngoài phạm vi. | `finished_lot.create` |  | tự dò: v2 `inventory` |
| GET | `/api/finished-lots/pick-options` | Công ty chọn được khi khai lô: mọi công ty nếu phạm vi Tất cả, không thì chỉ công ty của mình; kèm công ty mặc định. | `finished_lot.read` |  | tự dò: v2 `inventory` |
| GET | `/api/finished-lots/summary` | Tồn gộp theo công ty × mã thành phẩm: tồn, đang giữ, khả dụng, hết hạn, chưa khai lô, đang sản xuất, mức tối thiểu. | `finished_lot.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/finished-lots/unassigned` | Hàng thành phẩm đang có trong sổ mà chưa khai số lô, theo công ty × kho × mã — để khai lô. | `finished_lot.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/finished-lots/{lot_id}` | Một lô: nguồn gốc, tồn từng kho, sổ nhập / xuất, các đơn hàng đang giữ hoặc đã lấy. 404 khi ngoài phạm vi. | `finished_lot.read` |  | tự dò: v2 `inventory` |
| PATCH | `/api/finished-lots/{lot_id}` | Sửa số lô, ngày sản xuất, hạn sử dụng, ghi chú. 422 khi hạn trước ngày sản xuất. | `finished_lot.write` |  | tự dò: v2 `inventory` |
| GET | `/api/inventory` | list inventory | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| POST | `/api/inventory/adjust` | adjust | `inventory.write` |  | tự dò: v2 `inventory` |
| GET | `/api/inventory/moves` | list moves | `inventory.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/stock-plans` | Phương án dùng tồn kho của các đơn hàng, chờ duyệt trước. | `stock_plan.read` | `apply_scope` | tự dò: v2 `inventory` |
| GET | `/api/stock-plans/{plan_id}` | Một phương án kèm các lô lấy hàng và `problems` (lô hết hạn, kho không còn đủ). 404 khi ngoài phạm vi. | `stock_plan.read` |  | tự dò: v2 `inventory` |
| POST | `/api/stock-plans/{plan_id}/approve` | Điều phối sản xuất duyệt, kèm đổi lô / kho giao nếu cần. 403 khi tự duyệt phương án mình gửi; 409 khi lô hết hạn hoặc kho không còn đủ; 422 khi tổng các lô khác số Kinh doanh đã chọn. | `stock_plan.approve` |  | tự dò: v2 `inventory` |
| GET | `/api/stock-plans/{plan_id}/decisions` | Sổ vết quyết định: gửi, duyệt, trả lại kèm lý do, xuất kho. | `stock_plan.read` |  |  |
| POST | `/api/stock-plans/{plan_id}/issue` | Xuất kho giao khách: trừ tồn đúng lô, cộng SL đã giao lên đơn hàng. 409 khi chưa luân chuyển về kho giao. | `stock_plan.write` |  | tự dò: v2 `inventory` |
| GET | `/api/stock-plans/{plan_id}/pick-options` | Các lô / kho điều phối chọn thay được cho từng mã của phương án. | `stock_plan.approve` |  | tự dò: v2 `inventory` |
| POST | `/api/stock-plans/{plan_id}/return` | Trả lại Kinh doanh chọn lại, kể cả khi đã duyệt (chưa xuất kho). | `stock_plan.approve` |  | tự dò: v2 `inventory` |
| POST | `/api/stock-plans/{plan_id}/transfer` | Luân chuyển hàng về kho giao (phương án đã duyệt). | `stock_plan.write` |  | tự dò: v2 `inventory` |
| GET | `/api/warehouses` | Danh sách kho, có lọc và phân trang. | `warehouse.read` | `apply_scope` | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| POST | `/api/warehouses` | Thêm một dòng kho; chặn trùng mã, ghi nhật ký. | `warehouse.create` |  | tự dò: v2 `inventory`, v2 `procurement`, v2 dùng chung |
| GET | `/api/warehouses/export/csv` | Xuất kho ra tệp CSV theo bộ lọc đang chọn. | `warehouse.export` | `apply_scope` |  |
| POST | `/api/warehouses/import/csv` | Nhập kho hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `warehouse.import` | `scope_condition` |  |
| GET | `/api/warehouses/{oid}` | Xem một dòng kho theo id. | `warehouse.read` | `get_scoped` |  |
| PATCH | `/api/warehouses/{oid}` | Sửa một dòng kho; chỉ ghi các ô gửi lên, ghi nhật ký. | `warehouse.write` | `get_scoped` |  |
| DELETE | `/api/warehouses/{oid}` | Xóa một dòng kho; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `warehouse.delete` | `get_scoped` |  |

## 2. Dữ liệu vào / ra chính

Chưa có — người phụ trách điền các trường mang luật nghiệp vụ.

## 3. Lỗi riêng của phân hệ

Chưa có.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
