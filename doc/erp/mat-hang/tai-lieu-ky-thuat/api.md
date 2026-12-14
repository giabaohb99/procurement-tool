# TÀI LIỆU API — MẶT HÀNG

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`), nhóm (tag) `brand`, `item_group`, `product`, `unit`.
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 10/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `product`; danh mục dựng bằng `make_crud_router`: `/api/units`, `/api/item-groups`, `/api/brands`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/brands` | Danh sách thương hiệu / Bộ phận, có lọc và phân trang. | `brand.read` | `apply_scope` |  |
| POST | `/api/brands` | Thêm một dòng thương hiệu / Bộ phận; chặn trùng mã, ghi nhật ký. | `brand.create` |  |  |
| GET | `/api/brands/export/csv` | Xuất thương hiệu / Bộ phận ra tệp CSV theo bộ lọc đang chọn. | `brand.export` | `apply_scope` |  |
| POST | `/api/brands/import/csv` | Nhập thương hiệu / Bộ phận hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `brand.import` | `scope_condition` |  |
| GET | `/api/brands/{oid}` | Xem một dòng thương hiệu / Bộ phận theo id. | `brand.read` | `get_scoped` |  |
| PATCH | `/api/brands/{oid}` | Sửa một dòng thương hiệu / Bộ phận; chỉ ghi các ô gửi lên, ghi nhật ký. | `brand.write` | `get_scoped` |  |
| DELETE | `/api/brands/{oid}` | Xóa một dòng thương hiệu / Bộ phận; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `brand.delete` | `get_scoped` |  |
| GET | `/api/item-groups` | Danh sách phân loại VTBB/NL, có lọc và phân trang. | `item_group.read` | `apply_scope` | tự dò: v2 `inventory`, v2 `procurement`, v2 `production` |
| POST | `/api/item-groups` | Thêm một dòng phân loại VTBB/NL; chặn trùng mã, ghi nhật ký. | `item_group.create` |  | tự dò: v2 `inventory`, v2 `procurement`, v2 `production` |
| GET | `/api/item-groups/export/csv` | Xuất phân loại VTBB/NL ra tệp CSV theo bộ lọc đang chọn. | `item_group.export` | `apply_scope` |  |
| POST | `/api/item-groups/import/csv` | Nhập phân loại VTBB/NL hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `item_group.import` | `scope_condition` |  |
| GET | `/api/item-groups/{oid}` | Xem một dòng phân loại VTBB/NL theo id. | `item_group.read` | `get_scoped` |  |
| PATCH | `/api/item-groups/{oid}` | Sửa một dòng phân loại VTBB/NL; chỉ ghi các ô gửi lên, ghi nhật ký. | `item_group.write` | `get_scoped` |  |
| DELETE | `/api/item-groups/{oid}` | Xóa một dòng phân loại VTBB/NL; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `item_group.delete` | `get_scoped` |  |
| POST | `/api/product-status-changes/{change_id}/approve` | Duyệt yêu cầu đổi trạng thái: mã chuyển sang trạng thái đích. | `product.approve` |  | tự dò: v2 `production` |
| POST | `/api/product-status-changes/{change_id}/cancel` | Người gửi tự hủy bỏ yêu cầu đổi trạng thái còn mở (chờ duyệt, hoặc đang được yêu cầu chỉnh sửa). | `product.write` |  | tự dò: v2 `production` |
| POST | `/api/product-status-changes/{change_id}/reject` | Hủy bỏ yêu cầu đổi trạng thái (bắt buộc ghi chú), kể cả yêu cầu đang chờ người gửi chỉnh sửa: mã giữ trạng thái cũ. | `product.approve` |  | tự dò: v2 `production` |
| POST | `/api/product-status-changes/{change_id}/return` | Yêu cầu chỉnh sửa (bắt buộc ghi chú): trả về người gửi, mã giữ trạng thái cũ; người gửi sửa rồi gửi lại. | `product.approve` |  | tự dò: v2 `production` |
| GET | `/api/products` | Danh sách sản phẩm / vật tư, lọc theo cột, nhóm mã hàng, Nhóm VTHH, yêu cầu chờ duyệt; tìm theo mã hoặc tên. | `product.read` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| POST | `/api/products` | Tạo sản phẩm / vật tư. | `product.create` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| DELETE | `/api/products` | bulk delete products | `product.delete` | `apply_scope` | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| GET | `/api/products/export/csv` | export products csv | `product.export` | `apply_scope` |  |
| GET | `/api/products/export/xlsx` | Xuất Excel danh sách sản phẩm / vật tư theo đúng bộ lọc, ô tìm và thứ tự đang áp trên màn danh sách. | `product.export` | `apply_scope` | tự dò: v2 `production` |
| POST | `/api/products/import/csv` | import products csv | `product.import` |  |  |
| GET | `/api/products/meta/code-available` | Kiểm mã sản phẩm còn trống không (so không phân biệt hoa thường) — ô Mã sản phẩm gọi khi rời ô, trước khi lưu. | `product.read` |  | tự dò: v2 `production` |
| GET | `/api/products/{pid}` | Chi tiết một sản phẩm / vật tư, kèm loại mã và `code_edit` (chỉ Quản trị hệ thống sửa được mã; kèm nơi mã đang dùng). | `product.read` |  |  |
| PATCH | `/api/products/{pid}` | Sửa sản phẩm / vật tư (không đổi trạng thái). | `product.write` |  |  |
| DELETE | `/api/products/{pid}` | delete product | `product.delete` | `get_scoped` |  |
| GET | `/api/products/{pid}/outsource-history` | Nhận hàng gia công của một mã thành phẩm: các lệnh gia công, NCC, SL đặt / có hàng / đã nhập kho, ngày nhận, lô. | `outsource_order.read` | `apply_scope` | v2 `production` (trang sản phẩm) |
| GET | `/api/products/{pid}/packaging` | Bao bì và định mức của một mã: thành phần định mức bao bì, vật tư liên kết, thành phẩm đang dùng mã này. | `product.read` |  | v2 `production` (trang sản phẩm) |
| GET | `/api/products/{pid}/status-changes` | Lịch sử đổi trạng thái của một mã: từ, sang, lý do, người gửi, người duyệt, kết quả; mới nhất trước. | `product.read` |  | tự dò: v2 `production`, v2 dùng chung |
| POST | `/api/products/{pid}/status-changes` | Gửi đổi trạng thái kèm lý do. | `product.write` |  | tự dò: v2 `production`, v2 dùng chung |
| GET | `/api/products/{pid}/stock` | Tồn kho của một mã: tồn hiện tại theo pháp nhân và kho, tồn đầu kỳ / nhập / xuất / cuối kỳ của tháng chọn. | `inventory.read` | `apply_scope` | tự dò: v2 `production` |
| GET | `/api/units` | Danh sách đơn vị tính, có lọc và phân trang. | `unit.read` | `apply_scope` | tự dò: v2 `procurement`, v2 `production` |
| POST | `/api/units` | Thêm một dòng đơn vị tính; chặn trùng mã, ghi nhật ký. | `unit.create` |  | tự dò: v2 `procurement`, v2 `production` |
| GET | `/api/units/export/csv` | Xuất đơn vị tính ra tệp CSV theo bộ lọc đang chọn. | `unit.export` | `apply_scope` |  |
| POST | `/api/units/import/csv` | Nhập đơn vị tính hàng loạt từ tệp CSV (thêm, sửa, xóa theo cột hành động). | `unit.import` | `scope_condition` |  |
| GET | `/api/units/{oid}` | Xem một dòng đơn vị tính theo id. | `unit.read` | `get_scoped` |  |
| PATCH | `/api/units/{oid}` | Sửa một dòng đơn vị tính; chỉ ghi các ô gửi lên, ghi nhật ký. | `unit.write` | `get_scoped` |  |
| DELETE | `/api/units/{oid}` | Xóa một dòng đơn vị tính; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `unit.delete` | `get_scoped` |  |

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
| 08/12/2026 | chưa cấp (kế hoạch 261207) | Thêm hai đường khối trang sản phẩm `/packaging`, `/stock`; bộ thuộc tính loại mã nhận thêm trường `section` (nhóm hiển thị) |
| 08/12/2026 | chưa cấp (kế hoạch 261207) | Thêm `/outsource-history` và ba đường Định mức thành phẩm `/finished-bom`; thông số NCC gia công nhận thêm cờ `consume_whole_packs` (trừ theo thùng chẵn) |
| 09/12/2026 | chưa cấp (kế hoạch 261207) | Thêm `/api/products/export/xlsx` cho nút Xuất Excel; danh sách và tệp xuất dùng chung một bộ lọc |
