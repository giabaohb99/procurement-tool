# TÀI LIỆU API — SẢN XUẤT

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 12/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `legal_name`, `bom`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/boms` | Danh sách bản định mức kèm số dòng và số dòng chưa có mã (lõi báo cáo B05). | `bom.read` | `apply_scope` |  |
| POST | `/api/boms` | Lập bản định mức NHÁP mới hẳn cho một mã (số bản tự tăng, mã `BDM_<mã>_<NN>` nếu không gõ tay). | `bom.create` |  |  |
| GET | `/api/boms/where-used` | Tra ngược một tầng: mã này là thành phần của những bản định mức nào (báo cáo B06). | `bom.read` | `scope_condition` |  |
| GET | `/api/boms/{bom_id}` | Chi tiết một bản kèm dòng (công thức một tầng) và cảnh báo tính lúc đọc. | `bom.read` | `get_scoped` |  |
| PATCH | `/api/boms/{bom_id}` | Sửa đầu phiếu theo trạng thái: nháp sửa mọi cột (trừ mã, số bản); hiệu lực chỉ `note`, `valid_to`; hết hiệu lực chỉ `note`. | `bom.write` | `get_scoped` |  |
| DELETE | `/api/boms/{bom_id}` | Xóa bản NHÁP (dòng đi theo). | `bom.delete` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/activate` | Cho bản nháp lên hiệu lực. | `bom.approve` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/explode` | Bung `qty` (đơn vị tồn của mã đầu ra, 0 đến 10^9) thành vật tư từng tầng, kèm số tầng, mã cha, bên lo. | `bom.read` | `get_scoped` |  |
| PUT | `/api/boms/{bom_id}/lines` | Lưu CẢ BỘ dòng của một bản nháp theo phần chênh: có `id` thì sửa, không `id` thì thêm, dòng cũ vắng mặt thì bỏ. | `bom.write` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/retire` | Cho bản đang hiệu lực hết hiệu lực; BẮT BUỘC ghi chú lý do (chép vào đầu ghi chú của bản). | `bom.approve` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/revise` | Lập bản thay NHÁP từ một bản đang hiệu lực (chép đầu phiếu và mọi dòng, giữ ghim và mã cùng ruột). | `bom.create` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/set-default` | Đặt bản đang hiệu lực làm mặc định của bộ (mã, nơi làm, mục đích, công ty); bản mặc định cũ thôi mặc định. | `bom.approve` | `get_scoped` |  |
| POST | `/api/legal-checks` | Kiểm pháp lý của tối đa 200 mã: nhãn, câu cảnh báo nói rõ giấy nào, kèm từng hồ sơ khi `detail`. | `legal_name.read` | `apply_scope` |  |
| GET | `/api/legal-documents/expiring` | Danh sách giấy pháp lý sắp hết hạn, đã hết hạn hoặc đang gia hạn, kèm số mã bị ảnh hưởng. | `legal_name.read` | `apply_scope` |  |
| PATCH | `/api/legal-documents/{did}` | Sửa giấy tờ (loại, số, ngày, vô hạn, đang gia hạn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-documents/{did}` | Xóa một giấy tờ pháp lý (dây tệp bản quét đi theo). | `legal_name.delete` |  |  |
| GET | `/api/legal-names` | Danh sách tên pháp lý kèm số hồ sơ và số mã đang gắn. | `legal_name.read` | `apply_scope` |  |
| POST | `/api/legal-names` | Tạo tên pháp lý. | `legal_name.create` |  |  |
| GET | `/api/legal-names/{name_id}` | Chi tiết một tên pháp lý kèm hồ sơ, bên, giấy tờ (cả giấy ngưng), phạm vi. | `legal_name.read` | `get_scoped` |  |
| PATCH | `/api/legal-names/{name_id}` | Đổi tên, loại, hoạt chất, ghi chú, ngưng / bật một tên pháp lý. | `legal_name.write` | `get_scoped` |  |
| DELETE | `/api/legal-names/{name_id}` | Xóa tên pháp lý chưa gắn mã nào (hồ sơ, bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` | `get_scoped` |  |
| POST | `/api/legal-names/{name_id}/records` | Thêm một hồ sơ pháp lý dưới một tên (số hồ sơ tự tăng). | `legal_name.create` | `get_scoped` |  |
| PATCH | `/api/legal-records/{rid}` | Sửa hồ sơ pháp lý (tình trạng kinh doanh, hình thức sở hữu, công ty nhận hóa đơn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-records/{rid}` | Xóa hồ sơ pháp lý (bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` |  |  |
| POST | `/api/legal-records/{rid}/documents` | Thêm giấy tờ vào hồ sơ; gửi kèm `replaces_id` là gia hạn (giấy cũ ngưng trong cùng giao dịch). | `legal_name.create` | `get_scoped` |  |
| PUT | `/api/legal-records/{rid}/parties` | Lưu cả bộ bên của hồ sơ theo phần chênh (có `id` là sửa, không `id` là thêm, vắng mặt là xóa). | `legal_name.write` |  |  |
| PUT | `/api/legal-records/{rid}/scopes` | Lưu cả bộ phạm vi của hồ sơ theo phần chênh; mỗi dòng đúng một thương hiệu, công ty, nơi gia công hoặc mã. | `legal_name.write` |  |  |
| PUT | `/api/products/legal-name` | Gắn một tên pháp lý cho một hay nhiều mã (tối đa 500), hoặc bỏ tên khi `legal_name_id` là null. | `legal_name.write` | `apply_scope` |  |
| GET | `/api/products/{product_id}/card` | Thẻ một mã: thương hiệu, đơn vị, bản định mức đang dùng kèm dòng, tình trạng pháp lý. | `product.read` | `get_scoped` |  |

## 2. Dữ liệu vào / ra chính

- Khóa quyền `legal_name` (PUBLIC ở phạm vi dòng; giấu bằng quyền, chỉ `admin` có sẵn). Chưa có màn: đường API do P4 (yêu cầu sản xuất, thẻ sản phẩm) và P9 (màn pháp lý) gọi.
- `PUT .../parties`, `PUT .../scopes`: lưu CẢ BỘ theo phần chênh (có `id` thì sửa, không `id` thì thêm, vắng mặt thì xóa); gửi lại y nguyên thì không ghi gì. Tối đa 50 bên, 200 dòng phạm vi. Mỗi dòng phạm vi đúng một trong thương hiệu, công ty, nơi gia công, mã.
- `POST /api/legal-checks`: `{product_ids (1 đến 200), company_id?, processor_id?, detail}` trả `{id mã: {display, label, warning, records?}}`. CHỈ cảnh báo, không bao giờ chặn. Ngưỡng *sắp hết hạn* đọc từ ô *Báo giấy pháp lý sắp hết hạn trước (ngày)* ở màn Cấu hình hệ thống (1 đến 3650, mặc định 180).
- `GET /api/legal-documents/expiring`: `within_days`, `state` (soon, expired, renewing, missing_date; lặp được), `doc_type`, `only_in_business`, `page`, `size` (tối đa 200). Mặc định chỉ hồ sơ đang kinh doanh.
- Tệp đính kèm đi qua `/api/attachments` chung với ba loại đối tượng mới: `legal_document` (bản quét giấy, riêng tư, gác `legal_name`), `product_artwork`, `product_certificate` (gác `product`), trần 50 MB.

### Định mức sản phẩm (duoc-CR-814, module `bom`)

- Khóa quyền `bom` (PUBLIC ở phạm vi dòng; giấu bằng quyền, chỉ `admin` có sẵn). `read` xem, bung, tra ngược, thẻ có dòng; `create` lập bản và bản thay; `write` sửa nháp và lưu dòng; `delete` xóa nháp; `approve` lên hiệu lực, đặt mặc định, cho hết hiệu lực. Chưa có màn (P9); người gọi là Kho K2 (hàm `explode_bom`, không qua HTTP), P7 (script nạp) và P8.
- Mọi đường ghi chạy trong khóa tên `<database>:bom_write` (`BOM_LOCK_WAIT_SECONDS`, mặc định 10 giây); hết chờ là 409. Lỗi khóa duy nhất, khóa ngoài lúc đẩy là 400, khóa chết là 409.
- `POST /api/boms`: `{product_id, code?, processor_id?, carton_qty, box_qty, base_qty, base_unit_id?, density?, purpose (1 nội bộ, 2 thuế), company_id?, valid_from?, valid_to?, note}`. Trả bản nháp kèm `lines` rỗng. Mã trống thì sinh `BDM_<mã>_<NN>`; trùng thì thử `NN + 1` tối đa 20 lần rồi 409.
- `PUT /api/boms/{id}/lines`: `{items: [{id?, line_no?, line_role, component_id?, component_text, component_bom_id?, qty?, qty_basis, unit_id?, density?, loss_pct?, supplied_by, same_as_product_id?, note}]}` tối đa 200 dòng. Trả bản kèm `changes {added, updated, removed}`; gửi lại y nguyên thì không ghi, không nhật ký.
- `POST /api/boms/{id}/revise` trả 201 khi lập mới, 200 khi đã có bản thay đang mở (trả chính bản đó). `POST .../retire` nhận `{note}` bắt buộc 1 đến 500 ký tự, trả `warnings` có `default_lost` khi bản vừa là mặc định.
- `POST /api/boms/{id}/explode`: `{qty (0 đến 10^9, theo đơn vị tồn của mã đầu ra), levels? (1 đến 10), order_brand_id?}` trả `{lines[], warnings[]}`; mỗi dòng có `level`, `parent_product_code`, `qty` (đã làm tròn sau khi cộng), `supplied_by`, `effective_supplied_by`, `child_bom_id`. Chỉ đọc.
- `GET /api/boms`: lọc `product_id`, `status` (lặp được), `processor_id` (0 là dùng chung), `purpose`, `company_id`, `is_default`, `q`; xếp `sort_by` (updated_at mặc định giảm dần, code, product_code, status, valid_from, version_no) và `sort_dir`; khóa lạ là 422. `GET /api/boms/where-used?component_id=`: mặc định chỉ bản hiệu lực; `status`, `default_only`, `processor_id`, `page`, `page_size` (50, tối đa 200).
- `GET /api/products/{id}/card?processor_id=&bom_id=`: gác `product.read`. Dòng và cảnh báo của bản chỉ trả khi có thêm `bom.read` (thiếu thì chỉ `carton_qty`, `box_qty`); nhãn và câu cảnh báo pháp lý trả cho mọi người, `records` chỉ khi có `legal_name.read`. Nhiều bản mặc định mà không chọn nơi làm thì trả `candidates` (xếp theo số bản), không trả dòng.
- Cảnh báo (`warnings`, tính lúc đọc, không lưu, không chặn): `missing_container`, `pack_qty_zero`, `internal_processor_line`, `processor_out_of_legal_scope`, `unit_category_mismatch`, `missing_density`, `unit_no_factor`, `component_no_stock_unit`, `product_no_stock_unit`, `neck_mismatch`, `carton_count_mismatch`, `component_inactive`, `component_paused`, `pinned_bom_retired`.
- Nhật ký yêu cầu che khóa `lines` của mọi đường `/api/boms*`; nhật ký thay đổi che `qty`, `loss_pct`, `density`, `component_*`, `same_as_product_id`, `note` của dòng.

## 3. Lỗi riêng của phân hệ

- 400: tên trùng sau bỏ dấu; mã gõ tay trùng; xóa tên còn mã gắn; ngày hết hạn trước ngày bắt đầu; dòng phạm vi không đúng một đối tượng, trùng dòng, nơi gia công chưa bật cờ, quan hệ ở dòng không phải nơi gia công; `replaces_id` của hồ sơ khác hoặc giấy đã ngưng; id mã không có hoặc ngoài phạm vi khi gắn tên; xóa mã, nhà cung cấp, công ty, thương hiệu hàng hóa đang nằm trong hồ sơ pháp lý.
- 422: chuỗi dài hơn cột, danh sách vượt trần, `document_url` không bắt đầu bằng http(s), ngày ngoài 1950 đến 2100, tham số T7 sai.
- Định mức: 400 khi vòng lặp hoặc chuỗi quá 10 tầng (câu lỗi nêu chuỗi mã), sửa cột bị khóa của bản đã hiệu lực (nêu tên cột), lưu dòng bản đã hiệu lực, lập bản thay từ bản không hiệu lực, lên hiệu lực bản không phải nháp, hết hiệu lực thiếu ghi chú, ghim bản sai mã, bung tràn số hoặc quá 5.000 dòng / 10 tầng, xóa mã / đơn vị / nhà cung cấp / công ty đang nằm trong định mức; 409 khi khóa ghi bị giữ quá thời gian chờ hoặc khóa chết; 422 khi `qty`, `levels`, độ dài chuỗi, số dòng quá 200 sai.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 11/12/2026 | duoc-CR-812 | Thêm đường pháp lý sản phẩm: tên, hồ sơ, bên, phạm vi, giấy tờ, gắn tên cho mã, kiểm pháp lý, giấy sắp hết hạn |
| 12/12/2026 | duoc-CR-814 | Thêm đường định mức sản phẩm: danh sách, tra ngược, chi tiết, lập, sửa, xóa nháp, lưu dòng, bản thay, lên hiệu lực, đặt mặc định, hết hiệu lực, bung lượng; thẻ sản phẩm `/api/products/{id}/card` |
