# Phase 01. Dữ liệu và luật ghi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 11/12/2026 | anh Được (NSU231) | Đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-<chưa cấp số> |

Thuộc [kế hoạch P2](plan.md). Căn cứ: tệp 01 mục 4.6, 8 (luật 1, 18, 19), 9, 10.2, 10.3 (T3), 10.4, 15.

## 1. Bộ mã (`backend/app/core/product_codes.py`, thêm vào tệp có sẵn của P1)

| Bộ | Số | Ghi chú |
|---|---|---|
| `AttributeDataType` | 1 chữ · 2 số · 3 khoảng · 4 chọn · 5 chọn nhiều · 6 có / không · 7 liên kết · 8 ngày | Chỉ 1, 2, 4, 6 được tạo ở P2; 3, 5, 7, 8 giữ chỗ, API từ chối (422) |
| `AttributeSourceType` | 1 sản phẩm · 2 thương hiệu · 3 nhà cung cấp · 4 phân loại | Chỉ 1 dùng; số khác từ chối |

Đăng ký ở `core/code_sets.py`, chạy `scripts/gen_status_ts.py` sinh `frontend-v2/src/shared/constants/statuses.ts` (chỉ thêm). Số đã cấp không đổi.

## 2. Bảng (module mới `backend/app/modules/product_attribute/`: `model.py`, `schema.py`, `service.py` (từ điển), `value_service.py` (giá trị của mã), `controller.py` (từ điển, lựa chọn, bộ ô), `value_controller.py` (giá trị của mã), `code_gen.py`, `unit_conversion.py`, `seed_data.py`; mỗi tệp dưới 200 dòng)

Cột, kiểu, khóa duy nhất đúng theo tệp 01 mục 4.6; model khai trong `core/all_models.py`; bảng con có `ondelete="CASCADE"`.

| Bảng | Khóa ngoài | Chỉ mục (mục 10.2) |
|---|---|---|
| `tab_attribute` | `unit_id` -> `tab_unit.id` (RESTRICT) | unique `code`, unique `name_key` |
| `tab_attribute_option` | `attribute_id` -> `tab_attribute.id` (CASCADE) | unique `(attribute_id, code)`, unique `(attribute_id, label_key)` |
| `tab_attribute_value` | `attribute_id` -> `tab_attribute.id` (RESTRICT), `value_unit_id` -> `tab_unit.id` (RESTRICT); `source_id` **không** khóa ngoài (đa hình) | unique `(source_type, source_id, attribute_id, value_option_id)`; `(attribute_id, value_option_id, source_type, source_id)`; `(attribute_id, value_num, source_type, source_id)` |
| `tab_item_group_attribute` | `item_group_id` -> `tab_item_group.id` (**RESTRICT**, quyết 14: phân loại có bộ ô không xóa được), `attribute_id` (CASCADE) | unique `(item_group_id, attribute_id)` |

Bảng nghiệp vụ mang `created_at/by`, `updated_at/by` (AuditMixin); khóa chính `id` BIGINT. Cột `String(n)` có `max_length` ở schema
(`code` 50, `name` 100, `label` 100, `value_text` 500) và bài canh `test_canh_do_dai_o_chu_cr538.py` khai schema ghi mới.
`value_num` DECIMAL(18,4). Schema giới hạn số **người nhập** `abs <= 10**9` (422); service kiểm lại **sau khi đổi về đơn vị gốc** `abs < 10**14` (400 "vượt giới hạn"), vì Tấn đổi sang Gram nhân 10**6 (MySQL 1264 trả 500). Danh sách đầu vào của `PATCH` giá trị tối đa 60 phần tử, của bộ ô tối đa 100 (`max_length` ở schema).
Model khai `relationship(cascade="all, delete-orphan")` cho `Attribute.options` (xóa qua ORM để nhật ký ghi từng dòng) song song với `ondelete`.

### 2.1 Migration `<mã-p2>` (một tệp, viết tay, `down_revision` = đầu hiện tại của `erp-v2` lúc viết)

Chạy lại được: mỗi bước kiểm tồn tại (bảng, chỉ mục) trước khi tạo; log `bước N xong`. Thứ tự lên: `tab_attribute`, `tab_attribute_option`, `tab_attribute_value`,
`tab_item_group_attribute`, chỉ mục. Lùi: bảng con trước cha; bỏ qua thứ chưa có. **Không có dữ liệu** trong migration (câu tự quyết 3). Không `raise` giữa
chừng (bảng mới, không có kiểm trùng trước DDL).

## 3. Luật ghi (`service.py`)

### 3.1 Từ điển tính chất

| Việc | Luật | Quyền |
|---|---|---|
| Tạo | `name_key = normalize_name_key(name)` không trùng (400); `code` tự sinh bằng **một hàm dùng chung** `product_attribute/code_gen.py`: bỏ dấu, chữ thường, `[^a-z0-9]+` thành `_`, rỗng thì `attr` / `opt`, cắt 50 ký tự chừa chỗ hậu tố, trùng (so bằng `fold`) thì `_2`, `_3`; `data_type` thuộc {1, 2, 4, 6}; `unit_id` chỉ khi kiểu 2, và đơn vị phải là **đơn vị gốc `is_base`** của nhóm 2 đến 5 (có `factor_to_base`) hoặc để trống (số đếm) | `product.approve` |
| Đổi tên | Trùng `name_key` -> 400; `is_system` vẫn đổi được tên | `product.approve` |
| Đổi `data_type`, `unit_id` | Cấm khi đã có giá trị (kể cả tính chất người dùng tạo) và cấm với `is_system`; đổi đơn vị chỉ trong cùng nhóm | `product.approve` |
| Ngưng / bật | `is_active`; ngưng ẩn ô ở mọi mã, giá trị vẫn lưu | `product.approve` |
| Xóa | Chỉ khi 0 giá trị và không `is_system`; còn giá trị -> 400 nêu số mã đang dùng. Dòng gán bộ ô của tính chất đó xóa cùng (CASCADE). Mọi thay đổi từ điển ghi nhật ký: bộ theo dõi tự động cấp bảng, cộng một dòng hành động `attribute_change` ở cấp tính chất (khai ở `action_catalog.py`) | `product.approve` |

### 3.2 Lựa chọn

Chỉ cho tính chất kiểu 4. Thêm: `label_key` không trùng trong tính chất, `code` tự sinh; tối đa 300 lựa chọn mỗi tính chất (400). Đổi nhãn, ngưng: `product.approve`;
thêm: `product.write`. Xóa: chỉ khi 0 giá trị dùng; không thì chỉ ngưng.

### 3.3 Bộ ô theo phân loại

`PUT /api/item-groups/{id}/attributes` thay cả bộ (danh sách `attribute_id` theo thứ tự); `POST .../copy-from/{other_id}` chép bộ ô từ phân loại khác (thay hoàn toàn).
Không bắt buộc nhập ô gán sẵn. Gán tính chất đã ngưng bị từ chối. Phân loại đang có bộ ô: xóa phân loại bị chặn 400 (đăng ký `Reference(ItemGroupAttribute, "item_group_id", "bộ ô tính chất")` ở `catalog/references.py`).

### 3.4 Giá trị của mã (`PATCH /api/products/{pid}/attributes`: cập nhật theo phần chênh)

Thân: danh sách tối đa 60 phần tử `{attribute_id, value, clear}`: `value` đa hình theo kiểu (chữ, số kèm `unit_id`, `option_id`, `true / false`); `clear: true` xóa giá trị; **đúng một** trong `value` hoặc `clear` (validator, `exclude_unset`). Trường vắng nghĩa là không đụng. Service **khóa dòng mã `SELECT ... FOR UPDATE` trước** (kiểm phạm vi rồi khóa; MySQL repeatable-read nên đọc giá trị SAU khi khóa), nạp **một lần** các dòng hiện có và các tính chất liên quan (`IN`), so với thân, rồi thêm / sửa / xóa **theo phần chênh** trong một giao dịch.

| Kiểu | Luật |
|---|---|
| Chữ | `value_text` không rỗng, tối đa 500 |
| Số | `unit_id` thiếu thì mặc định đơn vị gốc của tính chất (không 400); đơn vị nhập phải **cùng `category`** và có `factor_to_base` (thiếu: 400 "đơn vị chưa có hệ số quy đổi"); `value_num = nhập * factor_to_base(đơn vị nhập) / factor_to_base(đơn vị gốc)` bằng `Decimal`, làm tròn 4 số lẻ **`ROUND_HALF_UP`** (khớp MySQL, SQLite không cho thấy lệch); gõ 1 Lít lưu 1000 (ML) và hiện lại 1 l; tính chất không có đơn vị (số đếm) thì `value_unit_id` phải trống; không `NaN`, không vô cực, không âm (422) |
| Chọn (4) | `option_id` thuộc đúng tính chất, đang dùng; có dòng cũ thì **`UPDATE value_option_id` tại chỗ** (không xóa rồi thêm), nên luôn **một** dòng. DB không tự giữ điều này (khóa duy nhất có `value_option_id`), vì thế cần khóa dòng mã ở trên và ca (M) hai luồng |
| Có / không (6) | `true` -> dòng `value_num = 1`; `false` -> dòng `0`; `null` -> xóa dòng (chưa ghi) |
| Chung | Tính chất phải đang dùng (ngưng thì chỉ được xóa giá trị); tối đa 60 giá trị mỗi mã (400); mã `get_scoped(..., "write")` |

Lỗi vi phạm khóa duy nhất lọt qua (hai người cùng lưu) thành 400 qua `commit_or_conflict`. Ghi nhật ký: bộ theo dõi thay đổi tự động ghi từng dòng; thêm **một**
`record(db, user.id, "product", pid, "product_attribute", <tóm tắt>)` mỗi lần lưu có thay đổi (khai mã `product_attribute` = *Đổi tính chất của sản phẩm* ở `core/action_catalog.py`).
Không có thay đổi thì không ghi. `GET /api/products/{pid}/attributes` trả bộ ô: mọi tính chất của phân loại của mã (theo `tab_item_group_attribute`) cộng tính chất đã có giá trị (kể cả đã ngưng, kèm `is_active = false`; ẩn ô là việc của giao diện),
kèm giá trị, đơn vị đã nhập, nhãn lựa chọn (hợp đồng chỉ thêm trường).

### 3.5 Xóa mã và soát mồ côi

`product/service.delete_product_links` (P1) thêm xóa `tab_attribute_value` có `source_type = 1` và `source_id = obj.id` (vòng ORM, tối đa 60 dòng mỗi mã, để bộ theo dõi ghi từng dòng): cả năm đường xóa đi theo (nút, xóa nhiều, CSV,
Excel, hoàn tác lô). Bài canh cũ của P1 giữ nguyên. Hoàn tác lô Excel đã xóa mã dựng lại mã mới thì giá trị tính chất không phục hồi (cùng tình trạng dây ảnh): ghi vào tài liệu API.
Lệnh `backend/scripts/scan_orphan_attribute_values.py` (chỉ đọc, `--delete` mới xóa, in số đếm không in tên): liệt kê giá trị
có `source_type = 1` mà `source_id` không còn trong `tab_product`.

### 3.6 Hàm lọc `apply_attribute_filters(query, conditions)` (service, T3)

`conditions`: danh sách `{attribute_id, kind: option_in | num_between | bool, ...}`; mỗi điều kiện một `EXISTS (SELECT 1 FROM tab_attribute_value ...)` trên chỉ mục mục 10.2;
số: `value_num BETWEEN` sau khi đổi giới hạn người gõ về đơn vị gốc; có / không có ba lựa chọn (có, không, chưa ghi = `NOT EXISTS`). Nhiều điều kiện nối AND. Không nối bảng giá trị
trừ khi **xếp** theo một tính chất kiểu số (mục 10.4 luật 4).

## 4. Dữ liệu ban đầu

`seed_data.py` giữ **15 tính chất hệ thống và 31 lựa chọn** chép từ `du-lieu/mau-san-pham.json` (khối `attributes`), **bỏ `khoang_dung_tich`** (`is_system: false`, ví dụ do người dùng tự tạo; `seed_prod` không nạp dữ liệu mẫu)
và bảng ánh xạ bộ ô theo **họ tên phân loại** (quyết 11): `Chai*` nhận bộ `Chai`, `Nắp*`, `Nhãn*`, `Thùng*` tương tự; không có nhóm `Thành phẩm` trong danh mục thật nên bỏ qua. Đo trên `prod_snap` và `procurement`: danh mục chỉ có
nhóm con (`Chai Pet`, `Chai Hdpe`...), không có nhóm `Chai`.

`ensure_standard_attributes(db)` **không bao giờ ném lỗi ra ngoài** (`seed_prod` chạy mỗi lần deploy với `set -e`):
1. Mỗi tính chất trong một `begin_nested()`; bắt `IntegrityError`, `HTTPException`; thất bại chỉ log.
2. Trước khi chèn kiểm cả `code`, `name_key` và `(attribute_id, label_key)`; trùng khóa tên mà khác `code` thì bỏ qua và log, không chèn.
3. **Một lần mỗi phiên bản bộ dữ liệu**: ghi một dòng đánh dấu (`tab_setting` hoặc bảng cấu hình sẵn có, chọn lúc làm) với số phiên bản; đã có đánh dấu thì thoát. Nhờ vậy lựa chọn đã xóa, bộ ô người dùng đã bỏ, phân loại mới tạo trùng tên không bị nạp lại mỗi lần deploy.
4. Bộ ô chỉ gán cho phân loại khớp họ tên và **chưa có bộ ô nào** tại lần nạp; đơn vị gốc tra theo tên (*ML*, *Gram*, *mm*), thiếu thì bỏ tính chất đó và log.
Trả `{attributes, options, group_links, skipped}`. Gọi trong `seed.py` (sau đơn vị chuẩn) và `seed_prod.py`. Thêm tính chất mới vào bộ dữ liệu thì tăng phiên bản.

## 5. Danh sách tệp

**Thêm:** `backend/app/modules/product_attribute/{model,schema,service,value_service,controller,value_controller,code_gen,unit_conversion,seed_data}.py`; `backend/migrations/versions/<mã-p2>_san_pham_p2_tinh_chat.py`;
`backend/scripts/scan_orphan_attribute_values.py`, `backend/scripts/kiem_san_pham_p2_mysql.py`; năm tệp bài kiểm (phase-03).
**Sửa:** `core/{product_codes,all_models,action_catalog}.py` (`code_sets.py` không cần sửa: đã nạp `product_codes`); `catalog/references.py` (đăng ký đơn vị, phân loại); `main.py` (đăng ký router); `product/service.py` (`delete_product_links`); `seed.py`, `seed_prod.py`;
`frontend-v2/src/shared/constants/statuses.ts` (sinh); `test/backend/test_pham_vi_luat_bat_bien.py` (miễn trừ BB-4 chỉ cho `controller.py` của từ điển, lý do: dùng chung khóa `product` là PUBLIC; **`value_controller.py` có `get_scoped` nên không miễn trừ**, bài canh kiểm cả chiều ngược);
`test/backend/test_canh_do_dai_o_chu_cr538.py`.
**Tài liệu cùng commit:** `doc/erp/mat-hang/tai-lieu-ky-thuat/api.md` (dòng `Mã backend:` thêm `/api/attributes`, `/api/item-groups/{id}/attributes`, `/api/products/{pid}/attributes`),
tệp 01 mục 4.6 (ghi điều tự quyết), README phần Sản phẩm, change-log, nhật ký task.

## 6. Đường API (gác `product`)

| Đường | Quyền | Ghi chú |
|---|---|---|
| `GET /api/attributes` | `product.read` | Lọc `is_active`, `item_group_id`; kèm lựa chọn |
| `POST /api/attributes`, `PATCH /api/attributes/{id}`, `DELETE /api/attributes/{id}` | `product.approve` | Luật mục 3.1 |
| `POST /api/attributes/{id}/options` | `product.write` | Thêm lựa chọn |
| `PATCH`, `DELETE /api/attributes/{id}/options/{oid}` | `product.approve` | Đổi nhãn, ngưng, xóa khi chưa dùng |
| `GET /api/item-groups/{id}/attributes` | `product.read` | |
| `PUT /api/item-groups/{id}/attributes`, `POST .../copy-from/{other_id}` | `product.approve` | |
| `GET`, `PATCH /api/products/{pid}/attributes` | `product.read` / `product.write` | `get_scoped`; tệp `value_controller.py` |

Mỗi đường có docstring tiếng Việt và `tags=["product-attribute"]`; dòng đầu docstring là tóm tắt cho `/api/docs`.
