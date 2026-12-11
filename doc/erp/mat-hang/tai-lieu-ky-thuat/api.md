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

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 05/11/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `product`; danh mục dựng bằng `make_crud_router`: `/api/units`, `/api/item-groups`, `/api/brands`, `/api/product-brands` (thương hiệu hàng hóa, duoc-CR-809)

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
| GET | `/api/product-brands` | Danh sách thương hiệu hàng hóa, có lọc và phân trang. | `product.read` | `apply_scope` |  |
| POST | `/api/product-brands` | Thêm một dòng thương hiệu hàng hóa; chặn trùng mã, ghi nhật ký. | `product.create` |  |  |
| GET | `/api/product-brands/{oid}` | Xem một dòng thương hiệu hàng hóa theo id. | `product.read` | `get_scoped` |  |
| PATCH | `/api/product-brands/{oid}` | Sửa một dòng thương hiệu hàng hóa; chỉ ghi các ô gửi lên, ghi nhật ký. | `product.write` | `get_scoped` |  |
| DELETE | `/api/product-brands/{oid}` | Xóa một dòng thương hiệu hàng hóa; danh mục có xóa mềm thì chỉ đánh dấu, đang được nơi khác dùng thì chặn. | `product.delete` | `get_scoped` |  |
| GET | `/api/products` | list products | `product.read` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| POST | `/api/products` | create product | `product.create` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| DELETE | `/api/products` | bulk delete products | `product.delete` | `apply_scope` | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| GET | `/api/products/export/csv` | export products csv | `product.export` | `apply_scope` |  |
| POST | `/api/products/import/csv` | import products csv | `product.import` |  |  |
| GET | `/api/products/{pid}` | get product | `product.read` |  |  |
| PATCH | `/api/products/{pid}` | update product | `product.write` |  |  |
| DELETE | `/api/products/{pid}` | delete product | `product.delete` | `get_scoped` |  |
| POST | `/api/products/{pid}/status` | Đổi trạng thái sử dụng, thiết kế hoặc pháp lý của một mã sản phẩm. | `product.write` | `get_scoped` |  |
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

Tất cả trả 400 với câu tiếng Việt trong `error.message` (duoc-CR-809, P1 phần Sản phẩm):

| Đường | Khi nào |
|---|---|
| `PATCH /api/products/{pid}`, CSV, Excel | Đổi `code` của mã đã lưu; đổi đơn vị tồn (`stock_unit_id` hoặc chữ `unit`, kể cả về trống) khi mã đã có tồn hoặc biến động kho; `stock_unit_id`, `item_group_id`, `brand_id` không có thật; `item_role` ngoài bộ mã. Nhập Excel: các lỗi này thành LỖI TỪNG DÒNG (`sync_rejected`), lô vẫn chạy. Nhập CSV sản phẩm cũng vậy: dòng vi phạm bị từ chối riêng, thông điệp nêu *Từ chối N dòng*, các dòng khác vẫn ghi |
| `POST /api/products/{pid}/status` | Không gửi trạng thái nào; chuyển sang trạng thái xấu hơn (ngưng, cần in lại, bỏ, thiếu giấy tờ) mà thiếu `note` |
| `POST`, `PATCH /api/units`, CSV, Excel | Tên trùng khóa so (bỏ dấu, chữ thường, khoảng trắng); gốc thứ hai trong nhóm vật lý; `is_base` ở nhóm đếm / đóng gói hoặc hệ số khác 1; đơn vị đã dùng mà đổi hệ số đang có, đổi nhóm, bỏ cờ gốc. CSV chung bỏ riêng dòng vi phạm và nêu trong thông điệp |
| `PATCH`, CSV, Excel của `/api/item-groups` | Đổi tên phân loại NL, hoặc đặt tên khác thành NL |
| `DELETE /api/units`, `/api/item-groups`, `/api/product-brands` | Còn mã trỏ tới (bộ đếm nói rõ chỗ dùng; lỗi khóa ngoài lọt bộ đếm cũng trả 400, không 500) |
| `DELETE /api/products/{pid}`, `DELETE /api/products?ids=`, dòng *xóa* của CSV và Excel, hoàn tác lô Excel | Mã còn chứng từ (tồn, phát sinh kho, YCMH, ĐMH, nhập kho, lịch sử mua, báo giá): 400 nêu chỗ dùng. Xóa được thì dây ảnh đi theo. CSV chỉ hạ mã còn chứng từ xuống *ngưng*; hoàn tác lô từ chối CẢ LƯỢT khi một mã do lô tạo nay đã có chứng từ |

Ghi chú phạm vi `POST /api/products/{pid}/status`: gác `product.write` kể cả `legal_status` (chốt 11/12/2026, P6 tách khóa riêng). PATCH cũ KHÔNG nhận `biz_status`, `design_status`, `legal_status`; riêng `is_active` vẫn đồng bộ `biz_status`.


## 4. Bộ lọc danh sách

`GET /api/products` và `GET /api/products/export/csv` (duoc-CR-809): **mặc định chỉ trả loại mã 0, 1, 2** (Thu mua). Muốn thấy loại khác thì gửi `item_role=<số>`, `item_roles=3,4` hoặc `item_role__in=3,4,5` (tham số rỗng coi như không gửi). Tìm chữ `search` khớp mã, tên, mã HH, tên HH như cũ, cộng tên không dấu theo tên nhãn hiệu, tên hóa đơn (`search_text`). Cùng quy tắc loại mã cho xuất Excel chung, số đếm trang chủ và ba công cụ AI tìm mã. Các đường tra đúng mã (`GET /api/products/{pid}`, nhập, chống trùng, lịch sử mua, Giá NVL) KHÔNG lọc.

`GET /api/suppliers`: tham số `is_internal` (`true` / `false`) và `is_processor`; không gửi là không lọc. Giao diện v2 gửi `is_internal=false` ở ô chọn nhà cung cấp của đơn mua hàng và YCTT trắng.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 11/12/2026 | duoc-CR-809 | Thêm `POST /api/products/{pid}/status` và năm đường `/api/product-brands`; thêm luật đơn vị, bộ đồng bộ cột mã (mục 3) |
