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

Mã backend: `product`; danh mục dựng bằng `make_crud_router`: `/api/units`, `/api/item-groups`, `/api/brands`, `/api/product-brands` (thương hiệu hàng hóa, duoc-CR-809); tính chất của mã (duoc-CR-811, module `product_attribute`): `/api/attributes`, `/api/item-groups/{id}/attributes`, `/api/products/{pid}/attributes`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/attributes` | Danh sách tính chất kèm lựa chọn. | `product.read` | PUBLIC |  |
| POST | `/api/attributes` | Tạo tính chất mới trong từ điển. | `product.approve` | PUBLIC |  |
| PATCH | `/api/attributes/{attribute_id}` | Đổi tên, ngưng / bật, đổi thứ tự một tính chất. | `product.approve` | PUBLIC |  |
| DELETE | `/api/attributes/{attribute_id}` | Xóa tính chất chưa ai dùng (xóa kèm lựa chọn và dòng gán bộ ô). | `product.approve` | PUBLIC |  |
| POST | `/api/attributes/{attribute_id}/options` | Thêm một lựa chọn cho tính chất kiểu chọn. | `product.write` | PUBLIC |  |
| PATCH | `/api/attributes/{attribute_id}/options/{option_id}` | Đổi nhãn, ngưng / bật, đổi thứ tự một lựa chọn. | `product.approve` | PUBLIC |  |
| DELETE | `/api/attributes/{attribute_id}/options/{option_id}` | Xóa lựa chọn chưa mã nào dùng. | `product.approve` | PUBLIC |  |
| GET | `/api/item-groups/{group_id}/attributes` | Bộ ô của một phân loại, theo thứ tự hiện. | `product.read` | PUBLIC |  |
| PUT | `/api/item-groups/{group_id}/attributes` | Thay cả bộ ô của phân loại bằng danh sách id tính chất theo thứ tự. | `product.approve` | PUBLIC |  |
| POST | `/api/item-groups/{group_id}/attributes/copy-from/{other_id}` | Chép bộ ô từ phân loại khác sang phân loại này (thay hoàn toàn). | `product.approve` | PUBLIC |  |
| GET | `/api/products/{pid}/attributes` | Bộ ô tính chất của mã kèm giá trị đã nhập. | `product.read` | `get_scoped` |  |
| PATCH | `/api/products/{pid}/attributes` | Lưu giá trị tính chất của mã theo phần chênh (tối đa 60 phần tử, một giao dịch). | `product.write` | `get_scoped` |  |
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
| GET | `/api/products` | Danh sách mã sản phẩm, có lọc số chính xác, tìm chữ, sắp xếp và phân trang; `with_total=false` bỏ câu đếm. | `product.read` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| POST | `/api/products` | Tạo một mã sản phẩm mới: mã tự bỏ khoảng trắng và viết hoa, loại mã bắt buộc (1 đến 5). | `product.create` |  | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| DELETE | `/api/products` | bulk delete products | `product.delete` | `apply_scope` | tự dò: v2 `dossier`, v2 `inventory`, v2 `procurement`, v2 `production` |
| GET | `/api/products/code-check` | Kiểm một mã hàng sắp tạo: trả mã sau chuẩn hóa và mã đã có nếu trùng (kèm id, tên). | `product.create` | không lọc (mã là duy nhất cả bảng) | v2 `production` (trang Thêm sản phẩm, rời ô Mã hàng và lúc bấm Tạo) |
| GET | `/api/products/code-suggestion` | Gợi ý mã kế tiếp theo tiền tố trội của các mã cùng phân loại (hoặc cùng loại mã); không suy ra được thì `code` null. | `product.create` | không lọc | v2 `production` (trang Thêm sản phẩm) |
| GET | `/api/products/export` | Xuất Excel danh mục Sản phẩm theo đúng bộ lọc và thứ tự của danh sách (kể cả `item_role`, `has_active_bom`). | `product.export` | `apply_scope` |  |
| POST | `/api/products/bulk/status` | Đổi trạng thái sử dụng của nhiều mã (`ids` tối đa 500, `biz_status`, `note`), đổi hết hoặc không đổi mã nào; trả `changed`, `unchanged` (duoc-CR-909). | `product.write` | `apply_scope` |  |
| POST | `/api/products/bulk/delete-check` | Xem trước việc xóa nhiều mã: `deletable` và `blocked` kèm lý do; không xóa gì, xóa thật qua `DELETE /api/products?ids=` (duoc-CR-909). | `product.delete` | `apply_scope` |  |
| GET | `/api/products/export/csv` | export products csv | `product.export` | `apply_scope` |  |
| POST | `/api/products/import/csv` | import products csv | `product.import` |  |  |
| GET | `/api/products/{pid}` | get product | `product.read` |  |  |
| PATCH | `/api/products/{pid}` | update product | `product.write` |  |  |
| DELETE | `/api/products/{pid}` | delete product | `product.delete` | `get_scoped` |  |
| POST | `/api/products/{pid}/status` | Đổi trạng thái sử dụng, thiết kế hoặc pháp lý của một mã sản phẩm. | `product.write` | `get_scoped` |  |
| GET | `/api/units` | Danh sách đơn vị tính, có lọc (tên, mã, trạng thái, nhóm `category`) và phân trang; mỗi dòng kèm `base_unit_name`. | `unit.read` | `apply_scope` | tự dò: v2 `procurement`, v2 `production` |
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
| `POST /api/products` (bao-CR-810) | Mã trùng (không phân biệt hoa thường, so SAU khi bỏ khoảng trắng và viết hoa): 400, `error.code = "product_code_exists"`, `error.details = {id, code, name}` của mã có sẵn, câu *Mã hàng NAP0189 đã có: Nắp xanh. Mở mã đó để dùng lại, hoặc đặt mã khác.* Thiếu `item_role` hoặc gửi 0: nhận, mã vào *Chưa phân loại* (giao diện cũ thumua không gửi ô này); ô bắt buộc chỉ ở giao diện v2. `item_role` lạ: 422. Mã rỗng sau khi bỏ khoảng trắng hoặc dài quá 50 ký tự: 422 gọi đúng tên ô *Mã hàng* |
| `POST /api/products/{pid}/status` | Không gửi trạng thái nào; chuyển sang trạng thái xấu hơn (ngưng, cần in lại, bỏ, thiếu giấy tờ) mà thiếu `note` |
| `POST`, `PATCH /api/units`, CSV, Excel | Tên trùng khóa so (bỏ dấu, chữ thường, khoảng trắng); gốc thứ hai trong nhóm vật lý; `is_base` ở nhóm đếm / đóng gói hoặc hệ số khác 1; đơn vị đã dùng mà đổi hệ số đang có, đổi nhóm, bỏ cờ gốc. CSV chung bỏ riêng dòng vi phạm và nêu trong thông điệp |
| `PATCH`, CSV, Excel của `/api/item-groups` | Đổi tên phân loại NL, hoặc đặt tên khác thành NL |
| `DELETE /api/units`, `/api/item-groups`, `/api/product-brands` | Còn mã trỏ tới (bộ đếm nói rõ chỗ dùng; lỗi khóa ngoài lọt bộ đếm cũng trả 400, không 500) |
| `DELETE /api/products/{pid}`, `DELETE /api/products?ids=`, dòng *xóa* của CSV và Excel, hoàn tác lô Excel | Mã còn chứng từ (tồn, phát sinh kho, YCMH, ĐMH, nhập kho, lịch sử mua, báo giá): 400 nêu chỗ dùng. Xóa được thì dây ảnh và giá trị tính chất đi theo. CSV chỉ hạ mã còn chứng từ xuống *ngưng*; hoàn tác lô từ chối CẢ LƯỢT khi một mã do lô tạo nay đã có chứng từ |
| `POST`, `PATCH /api/product-brands` | `default_company_id` trỏ công ty không có thật, kể cả `0`: *Công ty mặc định không tồn tại* (duoc-CR-915). Khi sửa: gửi `null` là bỏ trống lại, không gửi là giữ nguyên |
| `PATCH /api/products/{pid}/attributes` | Sai kiểu (chữ cho tính chất số...); lựa chọn của tính chất khác hoặc đã ngưng; đơn vị khác nhóm đo lường, thiếu hệ số quy đổi, hoặc gửi đơn vị cho số đếm; số sau khi đổi về đơn vị gốc từ 10^14 trở lên (*vượt giới hạn*); đặt giá trị cho tính chất đã ngưng (chỉ xóa được); quá 60 tính chất có giá trị mỗi mã. Thân sai hình dạng (không đúng một trong `value` / `option_id` / `clear`, số âm hoặc quá 10^9, chữ quá 500 ký tự, trùng tính chất, quá 60 phần tử): 422. Số lưu theo đơn vị gốc của tính chất, làm tròn 4 số lẻ nửa lên; `input_number` hiện lại ở đơn vị người đã nhập. Hoàn tác lô Excel đã xóa mã dựng lại mã mới thì giá trị tính chất đã xóa KHÔNG phục hồi (cùng tình trạng dây ảnh) |

Ghi chú phạm vi `POST /api/products/{pid}/status`: gác `product.write` kể cả `legal_status` (chốt 11/12/2026, P6 tách khóa riêng). PATCH cũ KHÔNG nhận `biz_status`, `design_status`, `legal_status`; riêng `is_active` vẫn đồng bộ `biz_status`.

**Luật tạo mã mới (bao-CR-810, biên bản đánh giá 21/12/2026).** Chỉ áp cho `POST /api/products` (schema `ProductCreateRequest`):
mã bỏ mọi khoảng trắng rồi viết hoa (gạch ngang của mã kế toán giữ nguyên); `item_role` bắt buộc, nhận 1 đến 5. Bộ nạp dữ liệu Misa
vẫn dùng `ProductCreate` (mã giữ nguyên, loại mã tùy chọn); mã đã có trong DB không đổi. Mã mới có phân loại *NL* hoặc bắt đầu
*NL* rồi dấu cách (*NL NK*, *NL Icare*, *NL Nhập khẩu*) thì máy đặt loại mã Nguyên liệu; mã cũ vẫn theo luật đúng chữ *NL*.
Gợi ý mã (`code-suggestion`): tiền tố là phần chữ đứng đầu chiếm từ 60% số mã trong phạm vi (ít nhất ba mã dạng chữ liền rồi số
liền), số kế tiếp giữ độ rộng của mã lớn nhất và nhảy qua mọi mã đã có; mã gợi ý không được giữ chỗ.
Giao diện cũ `frontend/` (thumua) tạo mã qua cùng đường này mà KHÔNG gửi `item_role`: máy chủ vẫn nhận, mã vào *Chưa
phân loại*. Ô Loại mã bắt buộc chỉ nằm ở giao diện v2.

## 4. Bộ lọc danh sách

`GET /api/products` và `GET /api/products/export/csv` (duoc-CR-809): **mặc định chỉ trả loại mã 0, 1, 2** (Thu mua). Muốn thấy loại khác thì gửi `item_role=<số>`, `item_roles=3,4` hoặc `item_role__in=3,4,5` (tham số rỗng coi như không gửi). Tìm chữ `search` khớp mã, tên, mã HH, tên HH như cũ, cộng tên không dấu theo tên nhãn hiệu, tên hóa đơn (`search_text`). Cùng quy tắc loại mã cho xuất Excel chung, số đếm trang chủ và ba công cụ AI tìm mã. Các đường tra đúng mã (`GET /api/products/{pid}`, nhập, chống trùng, lịch sử mua, Giá NVL) KHÔNG lọc.

**Trường tùy chọn của danh sách và xuất Excel (duoc-CR-824, đợt 3a; chỉ thêm, không gửi thì như cũ):** `GET /api/products?include=bom,legal&has_active_bom=true|false`. `include=bom` thêm `has_active_bom` (mã có ít nhất một bản định mức hiệu lực, chỉ có / không, chỉ cần `product.read`). `include=legal` thêm `legal_display` (0 đến 8, chín giá trị tính từ giấy tờ qua `check_product_legal`) và `legal_display_label`; CHỈ có giá trị khi người gọi có `legal_name.read`, thiếu quyền thì hai khóa là `null` (không rò, không báo lỗi). Khóa lạ trong `include` là 422. Tính theo lô cho cả trang (hai truy vấn, không N+1); danh sách mã không đi qua `catalog_read_cache` nên không có đệm lệch quyền. `has_active_bom` lọc độc lập với `include` (`EXISTS` trên `tab_bom (product_id, status = 3)`). **`GET /api/products/export`** (xlsx, tối đa 30.000 dòng, quá là 400; đang có 2 lượt xuất khác chạy là 429; đọc từng khối 2.000 mã và ghi dần xuống đĩa qua `core/export_stream.py`, duoc-CR-908; khai TRÊN `/{pid}`): nhận đúng bộ lọc, `search`, `item_role` (không gửi thì chỉ loại 0, 1, 2 như danh sách), `has_active_bom`, `sort_by`, `sort_dir`; hoặc `ids=12,15` (tối đa 8.000 ký tự, duoc-CR-909) để chỉ xuất các mã đã tích, khi đó bỏ qua bộ lọc nhưng vẫn theo phạm vi và thứ tự, chuỗi không có số nào là 400; cần `product.export`, phạm vi theo hành động `export`; luôn có cột *Có định mức*, thêm cột *Pháp lý (tính từ giấy tờ)* chỉ khi người xuất có `legal_name.read`; ghi `tab_export_log` (`entity = "product"`, `file_id = 0`, bộ lọc dạng chữ). Màn *Xuất dữ liệu* chung (`/api/exports/run?entity=product`) và `export/csv` giữ nguyên.

**Lọc số của `GET /api/products` và xuất CSV (duoc-CR-823).** `brand_id`, `item_group_id`, `legal_name_id`, `biz_status`, `design_status`, `legal_status`, `item_role` so khớp **chính xác**; mỗi tham số nhận một giá trị, danh sách `1,2` hoặc tham số lặp (`?item_role=1&item_role=2`), tối đa 50 giá trị. Sai kiểu (không phải số nguyên) là **422**, không bỏ qua im lặng; tham số rỗng coi như không gửi. `0` là giá trị thật; ở ba cột khóa ngoài (`brand_id`, `item_group_id`, `legal_name_id`) `-1` nghĩa là *chưa gắn* (`IS NULL`). Id lạ cho kết quả rỗng. Dạng toán tử (`brand_id__in`, `item_role__ne`...) vẫn chạy. `item_group` (chữ) giữ lại nhưng so khớp **bằng** (không còn LIKE giữa chuỗi: "Nhóm 3" không kéo "Nhóm 30"); muốn chính xác tuyệt đối dùng `item_group_id`. `search` nay là MỘT điều kiện trên `search_text` (đã bỏ dấu, gộp mã, tên, tên thương mại, tên hóa đơn, mã HH, tên HH), `%` và `_` gõ vào là chữ thường. `with_total=false` (mặc định `true`) bỏ câu đếm, `total` trả `null`: dành cho ô chọn mã.

**Bộ nhớ đệm đọc danh mục (duoc-CR-823).** `GET /api/units`, `/api/item-groups`, `/api/product-brands`, `/api/attributes`, `/api/suppliers` đệm trong Redis theo khóa có phiên bản (`core/catalog_read_cache.py`), TTL 60 giây; mọi ghi vào bảng của nhóm tăng phiên bản sau commit. Không Redis thì không đệm máy chủ. Quyền vẫn kiểm trước khi vào đệm (403 vẫn là 403); không đệm thẻ, chi tiết bản, bung lượng, where-used, lịch sử, thống kê xem công thức, nơi được phép.

`default_company_name` của `/api/product-brands` lấy bằng một truy vấn cho cả trang, nên người thiếu `company.read` vẫn đọc được tên. Danh sách này nằm trong bộ đệm ở trên: đổi tên công ty thì tên hiện chậm tối đa 60 giây.

`GET /api/suppliers`: tham số `is_internal` (`true` / `false`) và `is_processor`; không gửi là không lọc. Giao diện v2 gửi `is_internal=false` ở ô chọn nhà cung cấp của đơn mua hàng và YCTT trắng.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 11/12/2026 | duoc-CR-809 | Thêm `POST /api/products/{pid}/status` và năm đường `/api/product-brands`; thêm luật đơn vị, bộ đồng bộ cột mã (mục 3) |
| 11/12/2026 | duoc-CR-811 | Thêm mười đường từ điển tính chất, lựa chọn, bộ ô (đợt A) và `GET`, `PATCH /api/products/{pid}/attributes` (đợt B); xóa mã xóa luôn giá trị tính chất; lệnh soát `scripts/scan_orphan_attribute_values.py` |
| 14/12/2026 | duoc-CR-823 | `GET /api/products` và xuất CSV: mở lọc số chính xác (`brand_id`, `item_group_id`, `legal_name_id`, `biz_status`, `design_status`, `legal_status`, `item_role` nhiều giá trị), sai kiểu 422, `item_group` khớp bằng, `search` một điều kiện, thêm `with_total`; đệm đọc danh mục có phiên bản |
| 26/12/2026 | duoc-CR-915 | `/api/product-brands` nhận và trả thêm `default_company_id` (trống là `null`), trả thêm `default_company_name`; không thêm đường |
