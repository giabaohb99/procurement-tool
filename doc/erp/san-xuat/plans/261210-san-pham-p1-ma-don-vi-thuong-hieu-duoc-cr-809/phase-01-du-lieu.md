# Phase 01. Dữ liệu: cột, bảng, bộ mã, migration, luật ghi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 10/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Thuộc [kế hoạch P1](plan.md). Căn cứ: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) mục 1, 4.0 đến 4.3, 4.7, 5, 8
(luật 1 đến 5, 20), 9, 10.2, 11.1, 11.3, 11.5, 11.6, 15. Đối chiếu mã nguồn ngày 10/12/2026 trên `erp-v2` `45ed27a11`.

## 1. Hiện trạng đo được (ảnh hưởng cách làm)

| Điều | Số đo | Hệ quả |
|---|---|---|
| `tab_product` | 6.803 mã (dev), 6.881 (`prod_snap`); 6.424 / 6.420 trống đơn vị; 381 / 380 phân loại `NL`; 0 mã ngưng | Sau P1 gần như mọi mã có `stock_unit_id` trống: phần Kho phải biết |
| `tab_unit` | 11 (dev), 12 (prod: Cái, Bộ, Kg, Lít, ML, Gram, Cuộn, Bịch, Cây, Thùng, Hộp, Xấp); 0 trùng sau chuẩn hóa | Nhánh gộp trùng không có dữ liệu thật để thử: phải thử bằng dữ liệu chèn sẵn (phase-03, ca M) |
| Chữ `unit` không khớp danh mục | 0 mã; 0 mã đổi chữ khi chép tên chuẩn | |
| Chữ `item_group` không khớp danh mục | 685 (dev), 678 (prod): *ICARE* 302, *Chai* 269, *Can* 34, *Bao* 15, *Túi* 14, ... | `item_group_id` để trống, đếm và báo; không tự tạo phân loại |
| Chữ `item_group` **bị đổi** khi chép tên chuẩn | **1.122 mã** prod: *Nhãn thùng* thành *Nhãn Thùng* (1.090), *Nhãn phụ* thành *Nhãn Phụ* (32) | Ghi ở mục 4 của plan.md; log ở bước 9 của migration |
| Collation bốn bảng | `utf8mb4_unicode_ci` (PAD SPACE: *Kg * bằng *Kg*) | Một hàm chuẩn hóa tên dùng chung (mục 5.0); nhóm trùng hợp cả hai cách so |
| `tab_inventory`, `tab_inventory_move` (nối `product_code`) | 129 / 143 dòng (prod) | Luật 3 chỉ xét được hai bảng này ở P1; bảng của Kho thêm vào sau |
| `alembic_version` | dev `vpnreset805`, `prod_snap` `d5f7a9c1b3e2` | Kiểm trên bản sao prod đi qua mọi migration mới hơn |
| Khởi động prod | `backend/start.prod.sh` có `set -e`, gọi `command.upgrade(cfg, "head")`; DB trống thì `create_all` + `stamp head` | Migration lỗi là API không lên; DB mới dựng không chạy bước 5 nên seed phải tự nạp đơn vị chuẩn |
| Trôi dạt autogenerate trên bốn bảng P1 | 0 trong 185 dòng (dev, theo lượt rà) | A10 so được bằng `grep` đúng tên bảng |

## 2. Bộ mã (tệp mới `backend/app/core/product_codes.py`)

Thuần stdlib, khuôn `pr_return_codes.py`: `IntEnum` + bảng nhãn + `register(CodeSet(...))`; thêm một dòng import ở
`core/code_sets.py`; chạy `python -m scripts.gen_status_ts` sinh lại `frontend-v2/src/shared/constants/statuses.ts`.

| Bộ mã | Tên trong sổ | Giá trị (số không đổi nghĩa) |
|---|---|---|
| `ItemRole` | `item_role` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `ProductBizStatus` | `product_biz_status` | 1 đang dùng · 2 tạm ngưng · 3 ngưng |
| `ProductDesignStatus` | `product_design_status` | 0 không áp dụng · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 đã duyệt · 4 đã in · 5 cần in lại · 6 bỏ |
| `ProductLegalStatus` | `product_legal_status` | 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ (chuyển tay) |
| `UnitCategory` | `unit_category` | 0 chưa phân nhóm · 1 đếm · 2 khối lượng · 3 thể tích · 4 chiều dài · 5 diện tích · 6 đóng gói |
| `StockCondition` | `stock_condition` | 1 thường · 2 lỗi · 3 thu hồi (đổ thu) · 4 chờ kiểm |

Hằng dùng chung trong cùng tệp: `PURCHASING_ITEM_ROLES = (0, 1, 2)`; `WORSE_BIZ = {3}`, `WORSE_DESIGN = {5, 6}`,
`WORSE_LEGAL = {1}` (luật 4); `PHYSICAL_UNIT_CATEGORIES = {2, 3, 4, 5}`.

## 3. Cột và bảng

### 3.1 `tab_product` (`backend/app/modules/product/model.py`)

Nới `item_group` `String(50)` lên `String(100)`, `unit` `String(25)` lên `String(100)`; sửa cả `Str50`/`Str25` ở
`ProductBase`, `ProductUpdate` thành `Str100`.

| Cột | Kiểu SQLAlchemy | Mặc định | Ghi chú |
|---|---|---|---|
| item_role | `SmallInteger` | `0`, `server_default="0"` | |
| item_group_id | `BigInteger`, `ForeignKey("tab_item_group.id", ondelete="RESTRICT")`, NULL | NULL | |
| stock_unit_id | `BigInteger`, `ForeignKey("tab_unit.id", ondelete="RESTRICT")`, NULL | NULL | Chỉ mục riêng khai tường minh |
| brand_id | `BigInteger`, `ForeignKey("tab_product_brand.id", ondelete="RESTRICT")`, NULL | NULL | NULL là dùng chung |
| legal_name_id | `BigInteger`, NULL, **không khóa ngoài** | NULL | Trả ra ở `ProductOut`, không nhận ghi ở P1; P3 thêm khóa ngoài |
| trade_name | `String(255)` | `""` | |
| tax_code | `String(50)` | `""` | |
| biz_status | `SmallInteger` | `1`, `server_default="1"` | |
| design_status | `SmallInteger` | `0`, `server_default="0"` | |
| legal_status | `SmallInteger` | `0`, `server_default="0"` | |
| is_stock_item | `Boolean` | `True`, `server_default` true | |
| track_lot | `Boolean` | `False` | |
| shelf_life_days | `Integer`, NULL | NULL | Schema `ge=0, le=36500` |
| design_note | `String(500)` | `""` | |
| search_text | `String(1200)` | `""` | Hệ thống tự dựng, không nhận từ API, không trả ra |

Chỉ mục (`__table_args__`, tên tường minh): `ix_tab_product_role_active_code (item_role, is_active, code)`,
`ix_tab_product_group_active_code (item_group_id, is_active, code)`, `ix_tab_product_brand_role (brand_id, item_role)`,
`ix_tab_product_stock_unit (stock_unit_id)`, `ix_tab_product_legal_name (legal_name_id)`,
`ix_tab_product_biz_design (biz_status, design_status)`. Ba chỉ mục có cột đầu là cột khóa ngoài làm chỉ mục đỡ khóa ngoài; vì
vậy migration **tạo chỉ mục trước, khóa ngoài sau** để MySQL không tự đẻ chỉ mục ẩn (A5, A10).

Thuộc tính nhãn trên model (luật R2 *trả số kèm nhãn*): `item_role_label`, `biz_status_label`, `design_status_label`,
`legal_status_label`.

### 3.2 `tab_unit` (`backend/app/modules/catalog/model.py`)

| Cột | Kiểu | Mặc định | Schema |
|---|---|---|---|
| category | `SmallInteger` | `0` | Thuộc `UnitCategory` |
| symbol | `String(25)` | `""` | `Str25` |
| factor_to_base | `Numeric(24, 10)`, NULL | NULL | `Field(None, gt=0, le=10**13, max_digits=24, decimal_places=10)` (tránh MySQL 1264 thành 500) |
| is_base | `Boolean` | `False` | |
| must_be_whole | `Boolean` | `False` | |

`name` thêm `unique=True` (`uq_tab_unit_name`); chỉ mục `ix_tab_unit_category_base (category, is_base)`. Schema
`UnitCreate`/`UnitUpdate`/`UnitOut` thêm năm trường.

### 3.3 `tab_supplier` (`backend/app/modules/supplier/model.py`)

`is_processor`, `is_internal` `Boolean` mặc định `False`. Thêm vào `SupplierCreate`, `SupplierUpdate` (tùy chọn), `SupplierOut`;
thêm `"is_processor", "is_internal"` vào `service.FILTERABLE`. Không đụng `supplier_type`.

### 3.4 `tab_product_brand` (mới, khai trong `backend/app/modules/product/model.py`)

`ProductBrand(Base, AuditMixin)`: `code String(25) unique`, `name String(100)`, `order_dept_code String(25) default ""`,
`is_active Boolean default True`. Schema `ProductBrandCreate/Update/Out` ở `product/schema.py`. Router
`backend/app/modules/product/brand_controller.py`: `make_crud_router("/api/product-brands", "product", ProductBrand, ...,
["code", "name", "is_active"], reference_entity="product_brand", api_label="thương hiệu hàng hóa",
audit_entity="product_brand")`, không mở CSV. Sổ chặn xóa `register("product_brand", "Thương hiệu hàng hóa",
[Reference(Product, "brand_id", "mã sản phẩm")])` khai cùng tệp (Kho khai nối thêm). Đăng ký router ở `app/main.py`; thêm
`"product/brand_controller.py"` vào `BB4_CONTROLLER_MIEN_TRU` của `test/backend/test_pham_vi_luat_bat_bien.py` (lý do: khóa
`product` PUBLIC, phạm vi đi qua `make_crud_router`).

### 3.5 Ba tham số mới của `make_crud_router` (`core/crud.py`), mặc định giữ hành vi cũ

| Tham số | Mặc định | Dùng |
|---|---|---|
| `reference_entity` | bằng `entity` | Khóa sổ chặn xóa mà `delete_item` và dòng CSV *xóa* gọi `reference_guard.ensure_deletable` |
| `api_label` | `_label(entity)` | Câu mô tả đường API trên `/api/docs` |
| `validate_import_row(db, existing, data) -> str \| None` | `None` | Gọi ở mỗi dòng CSV trước khi ghi (cả nhánh sửa và tạo); trả câu lỗi thì bỏ dòng, đếm *bỏ qua*, ghi câu vào thông điệp |

Cùng tệp: `delete_item` bắt `IntegrityError` khi commit thành 400 *Đang được dùng ở nơi khác, chỉ có thể ngưng dùng*; CSV chung
đổi `db.commit()` cuối thành `commit_or_conflict`.

## 4. Migration `backend/migrations/versions/sanpham809_san_pham_p1.py`

Sinh bằng `alembic revision --autogenerate` rồi **gọt tay** chỉ giữ thay đổi của P1. `revision = "sanpham809"`, `down_revision`
= đầu hiện hành sau `git merge origin/erp-v2` (hiện `vpnreset805`). Tệp **không import `app`** (khuôn chung của repo: 1 trên 383
migration import `app`): tự chứa một bản chụp hàm chuẩn hóa tên và bảng đơn vị chuẩn; bài kiểm so bản chụp này với
`catalog/standard_units.py` để không lệch.

### 4.1 Nguyên tắc chạy lại được (B1)

- MySQL tự commit sau mỗi câu DDL, nên lỗi giữa chừng để lại lược đồ dở dang mà `alembic_version` chưa đổi.
- **Bước 0 chỉ đọc, chạy trước mọi DDL**: dựng nhóm gộp đơn vị và chứng minh sau gộp không còn trùng theo cả hai cách so (mục
  4.4); không chứng minh được thì `raise` với danh sách tên, **khi chưa đụng gì**.
- Mỗi bước kiểm tồn tại bằng `sa.inspect(bind)` trước khi làm (có bảng, cột, chỉ mục, khóa ngoài, unique thì bỏ qua); bước dữ
  liệu viết để chạy lần hai không đổi gì thêm (gộp: không còn nhóm; chèn đơn vị: có rồi thì bỏ; điền lùi: chỉ ghi dòng có giá
  trị khác).
- Sau mỗi bước log `sanpham809 bước N xong`. Biến môi trường `SANPHAM809_DUNG_SAU_BUOC=N` (chỉ dùng khi kiểm) cố ý `raise` sau
  bước N, để ca (M) thử *dừng giữa chừng rồi chạy lại*.
- Dữ liệu lệch khác (không khớp tên, chữ bị đổi, mã `NL` gắn loại 2) chỉ đếm và log, không `raise` (điều tự quyết 7).

### 4.2 Các bước

| Bước | Lên | Ghi chú |
|---|---|---|
| 0 | Kiểm trùng đơn vị, chỉ đọc (mục 4.4) | `raise` ở đây là lỗi duy nhất được phép |
| 1 | Tạo `tab_product_brand` | |
| 2 | `tab_unit`: thêm năm cột | |
| 3 | Gộp trùng đơn vị (mục 4.4) | Trước unique |
| 4 | Tạo `uq_tab_unit_name`, `ix_tab_unit_category_base` | |
| 5 | `ensure_standard_units`: gán nhóm, hệ số, gốc, số nguyên theo bảng mục 4.2 tệp 01; chèn đơn vị chưa có với `code` bằng tên, `created_by = 0`, `created_at` bằng giờ chạy | So bằng hàm chuẩn hóa |
| 6 | `tab_supplier`: thêm hai cờ | |
| 7 | `tab_product`: nới hai cột chữ, thêm 15 cột (`server_default`), **sáu chỉ mục rồi mới ba khóa ngoài** | |
| 8 | Điền lùi `tab_product` (mục 4.5) | Lô 1.000 dòng, `executemany` |
| 9 | Log tổng: đơn vị gộp, chèn, gán nhóm; mã điền id, không khớp, **đổi chữ phân loại (mong đợi 1.122 trên prod)**, gắn loại 2 | |

Lùi (mỗi bước cũng kiểm tồn tại): **bỏ ba khóa ngoài trước, rồi sáu chỉ mục** (MySQL 1553 nếu bỏ chỉ mục đang đỡ khóa ngoài),
rồi 15 cột; cắt `unit`, `item_group` về 25, 50 ký tự bằng `UPDATE ... LEFT()` trước khi thu cột (log số dòng bị cắt); bỏ hai cờ
nhà cung cấp; bỏ unique, chỉ mục và năm cột đơn vị; bỏ `tab_product_brand`. **Không** xóa đơn vị chèn ở bước 5 (vô hại, tránh
xóa nhầm đơn vị người dùng tự tạo cùng tên); **không** dựng lại đơn vị đã gộp ở bước 3. Hai điều này ghi trong docstring.

### 4.3 Gỡ khi kẹt

1. Log `api`: bước cuối có dòng `sanpham809 bước N xong`; câu lỗi kế tiếp là bước hỏng.
2. `SELECT version_num FROM alembic_version`: còn đầu cũ là chưa xong.
3. Lỗi ở bước 0 (trùng đơn vị không gộp được): chưa có gì đổi; sửa tên đơn vị trên màn Đơn vị tính rồi khởi động lại.
4. Lỗi ở bước khác: sửa nguyên nhân rồi khởi động lại; các bước đã xong tự bỏ qua.
5. Cần lùi hẳn khi đang dở: `alembic stamp sanpham809` rồi `alembic downgrade <đầu cũ>`; chiều lùi bỏ qua thứ chưa có.
6. Cần API lên ngay: quay về image trước; mã cũ chạy được trên lược đồ đã thêm cột (mọi cột mới có mặc định, unique tên đơn vị
   không cản mã cũ trừ khi tạo trùng tên).

### 4.4 Gộp trùng đơn vị (`merge_duplicate_units(conn)`, thuần)

1. Đọc mọi dòng `tab_unit`. Khóa so = `normalize_name_key(name)` (mục 5.0). Nhóm = hợp (union-find) của: cùng khóa so; cùng nhóm
   `GROUP BY name` của MySQL; cách viết khác ở bảng mục 4.2 tệp 01 (*g, gr* về *Gram*; *kg* về *Kg*; *ml* về *ML*; *L, lit* về
   *Lít*; *Túi/Gói* về *Túi*).
2. Mỗi nhóm giữ một dòng: tên đúng bảng chuẩn nếu có, không thì `id` nhỏ nhất. Bước 0 dùng đúng hàm này ở chế độ chỉ tính, và
   kiểm tập tên còn lại không trùng theo khóa so lẫn theo MySQL (`SELECT ... WHERE name IN (...) GROUP BY name HAVING COUNT(*)>1`).
3. Sửa `tab_product.unit` của mã đang mang tên bị bỏ thành tên giữ lại. Chứng từ cũ giữ chữ cũ.
4. Xóa dòng bị bỏ. `tab_unit.id` hiện không có bảng nào trỏ theo id.

### 4.5 Điền lùi `tab_product` (`backfill_products(conn)`, thuần)

| Cột | Cách điền |
|---|---|
| `stock_unit_id` | Khóa so của `unit` tra bảng khóa so của `tab_unit.name`; khớp thì gán id và chép tên chuẩn vào `unit`; không khớp để NULL, đếm |
| `item_group_id` | Như trên với `tab_item_group`, tra theo **tên rồi tới mã** phân loại (ô Excel cho gõ mã); khớp thì chép tên chuẩn |
| `item_role` | Khóa so của phân loại bằng `nl` thì 2, còn lại 0 |
| `biz_status` | `1` nếu `is_active`, ngược lại `3` |
| `search_text` | Bản chụp của `build_product_search_text` (mục 5.2) |

Hai hàm 4.4, 4.5 nhận `conn` để bài kiểm SQLite nạp tệp migration và gọi thẳng (khuôn `test_dinh_muc_bao_bi_thanh_phan_cr784.py`).

## 5. Luật ghi

### 5.0 Một hàm chuẩn hóa tên

`normalize_name_key(text) = fold(text)`, cắt hai đầu, gộp khoảng trắng liền nhau. Dùng cho gộp trùng, điền lùi, bộ đồng bộ,
`unit_rules`, kiểm trùng dòng Excel; khai ở `backend/app/modules/catalog/name_key.py` (thuần stdlib, gọi `core/text_fold.fold`).

### 5.1 Bộ đồng bộ (tệp mới `backend/app/modules/product/sync_rules.py`)

`install_product_sync_listener()` gắn `event.listen(Session, "before_flush", _before_flush)` (kiểm `event.contains`), gọi ở
`core/database.py` **ngay trước** `install_change_tracker()`. Đầu tệp chỉ import model (`Product`, `ProductBrand`, `Unit`,
`ItemGroup`); service, `reference_guard`, model kho import trong thân hàm để khỏi vòng import. Mọi truy vấn bọc
`with session.no_autoflush`; không chạy câu `UPDATE`.

**Thoát sớm (N1):** duyệt `session.new` và `session.dirty` một lần; không có `Product`, `Unit`, `ItemGroup` thì `return` ngay (bộ
nghe chạy ở mọi flush của cả hệ). **Bảng tra** `{khóa so: id}` (đơn vị; phân loại theo tên và theo mã) để trong
`session.info["product_sync_lookup"]`, dựng lần đầu cần, **bỏ** khi phiên có `Unit`/`ItemGroup` mới hoặc đổi tên, và đè bằng
các dòng đang chờ trong phiên. Nhập Excel 7.000 dòng chỉ dựng bảng tra một lần.

Thứ tự trong một lượt:

1. `ItemGroup` có `name` đổi mà khóa so tên cũ hoặc tên mới bằng `nl`: 400 *Không đổi tên phân loại NL: quyền xem giá nguyên
   liệu và loại mã đang nhận diện bằng tên này* (N2, câu chờ chốt 3).
2. **Lan tên**: `Unit`/`ItemGroup` có `name` đổi: nạp `Product` có `stock_unit_id` / `item_group_id` bằng id đó, gán chữ bằng tên mới.
3. Với mỗi `Product` trong `session.new` hoặc `session.dirty`:

| Việc | Luật |
|---|---|
| `code` | Mã đã lưu mà `code` đổi: 400 *Không đổi được mã sản phẩm* |
| `biz_status` ↔ `is_active` | Mới: `biz_status` trống thì lấy theo `is_active` (`False` thành 3, còn lại 1); rồi `is_active = biz_status != 3`. Sửa: `biz_status` đổi thì nó thắng; chỉ `is_active` đổi: `False` thành 3, `True` khi đang 3 thành 1, `True` khi 1, 2 giữ |
| `item_group_id` ↔ `item_group` | id đổi sang số: id không tồn tại thì 400, có thì chép tên. id **gửi tường minh về NULL**: xóa luôn chữ. Chỉ chữ đổi: tra bảng (tên, rồi mã), khớp thì gán id và chép tên chuẩn, không khớp thì giữ chữ, id NULL |
| `stock_unit_id` ↔ `unit` | Như trên, cộng **luật 3**: id cũ khác NULL và id mới khác id cũ (kể cả về NULL) mà mã có dòng ở `tab_inventory` hoặc `tab_inventory_move` (theo `code`): 400 *Mã X đã có tồn hoặc biến động kho, không đổi được đơn vị tồn*. Chữ đổi mà tra ra đúng id cũ thì được |
| `brand_id` | Khác NULL mà không có dòng `tab_product_brand`: 400 |
| `item_role` | Ngoài `ItemRole`: 400. Phân loại có khóa so `nl` thì ép 2 |
| `search_text` | Mã mới hoặc một trong sáu cột nguồn đổi: dựng lại |

Lỗi ném `HTTPException(400, ...)`: đường HTTP trả 400; nhập Excel bắt thành lỗi dòng (mục 5.6); script, Celery thấy ngoại lệ.

### 5.2 `search_text` (tệp mới `backend/app/modules/product/search_text.py`, thuần stdlib)

`build_product_search_text(code, name, trade_name, invoice_name, hh_code, hh_name) -> str`: nối các phần khác rỗng, `fold`, gộp
khoảng trắng, cắt 1.200 ký tự. Dùng cho bộ đồng bộ, script dựng lại; migration giữ bản chụp.

### 5.3 Luật đơn vị (tệp mới `backend/app/modules/catalog/unit_rules.py`)

Một hàm lõi `check_unit_change(db, current: Unit | None, merged: dict) -> str | None` xét trên giá trị **gộp** `obj + values`;
bốn chỗ gọi: `before_create`, `before_update` của `unit_router`; `validate_import_row` của CSV chung; khóa `validate_row` của
adapter `ImportModule.UNIT` ở `catalog_import.py` (cả nhánh sửa lẫn tạo, N10).

| Luật | Kiểm |
|---|---|
| Tên không trùng | Khóa so khác mọi dòng khác trong DB **và các dòng `Unit` đang chờ trong phiên** (dòng trùng trong cùng tệp; phiên `autoflush=False`) |
| Một gốc mỗi nhóm vật lý | `is_base` chỉ ở nhóm 2 đến 5, khi đó `factor_to_base` bằng 1 và nhóm chưa có gốc khác |
| Đơn vị đã dùng (sổ tham chiếu `unit` khác rỗng) | Đổi `factor_to_base` đang có giá trị, đổi `category`, bỏ cờ `is_base`: 400. Hệ số trống sang có: được |
| Đường CSV chung | `csv_headers` chỉ có mã, tên. Trên MySQL dòng tên khác hoa thường **khớp dòng có sẵn** (`Model.name == ...` so không phân biệt hoa thường) nên thành *cập nhật đổi hoa thường tên* và lan xuống mã, không tạo dòng mới; dòng mà tên mới trùng khóa so với một dòng **khác** thì bị bỏ |
| Đường Excel danh mục | Thêm `"natural_key": "name"` và `validate_row` cho adapter `UNIT`; lỗi thành lỗi dòng |

### 5.4 Đường đổi trạng thái (tệp mới `backend/app/modules/product/status_controller.py`)

`POST /api/products/{pid}/status`, `require("product", "write")`, lấy mã bằng `get_scoped`. Thân `ProductStatusChange`
(`biz_status`, `design_status`, `legal_status` tùy chọn, thuộc bộ mã; `note: Str500 = ""`). Đổi sang tập *xấu hơn* mà
`note.strip()` rỗng: 400 *Cần ghi chú khi chuyển sang trạng thái này*. Ghi qua ORM, `record(db, user.id, "product", pid,
"product_status", note)`; khai mã `product_status` (*Đổi trạng thái sản phẩm*) ở `core/action_catalog.py`. PATCH cũ **không**
nhận ba cột trạng thái.

### 5.5 Schema sản phẩm (`backend/app/modules/product/schema.py`)

- `ProductCreate`/`ProductUpdate` thêm (tùy chọn): `item_role`, `item_group_id`, `stock_unit_id`, `brand_id`, `trade_name: Str255`,
  `tax_code: Str50`, `is_stock_item`, `track_lot`, `shelf_life_days`, `design_note: Str500`. **Không** có `legal_name_id`,
  `search_text`, ba trạng thái.
- `ProductOut` chỉ **thêm** trường: các cột trên, **`legal_name_id`** (chỉ đọc), ba trạng thái và bốn nhãn. Không `search_text`.
- `core/text_limits.py` `FIELD_LABELS` thêm nhãn `trade_name`, `tax_code`, `design_note`, `symbol`, `order_dept_code`.

### 5.6 Nhập Excel danh mục (`backend/app/modules/import_tool/catalog_import.py`, B2)

- Nhánh cập nhật (khoảng dòng 614 đến 623): vòng `setattr` **bỏ khóa `dedupe`** (`code`); ảnh chụp cũ giữ nguyên. Áp cho mọi
  adapter (trước đây chỉ đổi được hoa thường của mã, vì tìm bằng so chữ không phân biệt hoa thường).
- Mỗi dòng ghi (sửa, tạo) bọc `with db.begin_nested():` quanh phần gán và `db.flush()`; bắt `HTTPException` và `IntegrityError`
  thành `log(r, LogLevel.ERROR, "sync_rejected", câu lỗi, ref_key=code)`, đếm *bỏ qua*, sang dòng sau. Áp cho cả lượt xem trước.
- Adapter `PRODUCT` thêm `before_delete(db, obj)` = `ensure_deletable` + `delete_product_links` (mục 7) cho nhánh `DELETE_SENTINEL`;
  lỗi thành lỗi dòng như hiện có.

## 6. Đường đọc: lọc loại mã

Tệp mới `backend/app/modules/product/item_role_filter.py`: `apply_default_item_role_filter(query, request=None)` thêm
`Product.item_role.in_(PURCHASING_ITEM_ROLES)` khi `request` không có `item_role`, `item_roles` (dạng số nhiều,
`base_controller.py` biến thành `IN`) hay `item_role__*`. Thêm `"item_role"` vào `product/service.FILTERABLE`.

| Đường | Tệp | Xử lý |
|---|---|---|
| Danh sách, xuất CSV sản phẩm | `product/controller.py` `list_products`, `export_products_csv` | Lọc mặc định; tìm chữ thêm `OR search_text.like(..., autoescape=True)` |
| Công cụ AI tìm mã | `assistant/tools/catalog.py` `product_search` | Lọc |
| Công cụ AI lập nháp | `assistant/tools/draft_tool.py` `_match_product` | Lọc nhánh tìm theo tên; nhánh đúng mã giữ |
| Công cụ AI tra thị trường | `assistant/tools/market_tool.py` `_resolve_product`, chỗ gom mã theo tên (khoảng dòng 395) | Lọc |
| Số đếm, biểu đồ trang chủ | `dashboard/controller.py` (`data["products"]`, `product_total`, `product_inactive`, nhóm theo phân loại) | Lọc |
| Xuất Excel chung | `export_log/registry.py` adapter `product` thêm khóa `base_filter`; `export_log/service.py run_export` gọi nếu có | Lọc |

Không lọc (giữ nguyên, có bài E2): lấy một mã theo id, nhập CSV, Excel, nhập đơn, nhập khảo sát, tự điền dòng YCMH, ĐMH, lịch
sử mua, báo cáo dòng, Giá nguyên vật liệu, phạm vi tệp, `po_receipt_tool`, `packaging_cost_tool`. Ba chỗ **phải truyền tham số
loại mã ở phần sau** ghi ở phase-02 mục 3.

## 7. Đường xóa (N3)

Hai hàm ở `product/service.py`: `delete_product_links(db, obj)` xóa `FileLink` có `entity == "product"` và `entity_id == obj.id`
(không `db.delete(obj)`); `delete_product_with_links(db, obj)` = `ensure_deletable` + `delete_product_links` + `db.delete(obj)`.
Không commit.

| Đường xóa | Chỗ | Sửa |
|---|---|---|
| Nút xóa | `product/service.delete_product` | `delete_product_with_links` |
| Xóa nhiều | `product/controller.bulk_delete_products` | Như trên từng mã (vẫn kiểm cả lô trước) |
| Dòng *xóa* CSV | `product/controller.import_products_csv` | Giữ hạ xuống *ngưng* khi đang dùng; không thì `delete_product_with_links`. Tệp **không có cột** *Hành động* thì không gán `is_active` |
| Dòng *xóa* Excel | `catalog_import.py` nhánh `DELETE_SENTINEL` | Khóa `before_delete` của adapter `PRODUCT` (mục 5.6) |
| Hoàn tác lô nhập | `catalog_import.py revert` + hook sẵn có `revert_blockers` (`import_tool/service.py`, khoảng dòng 234) | Adapter `PRODUCT` khai `revert_blockers`: mã do lô tạo mà nay có chứng từ thì từ chối **cả lượt** kèm danh sách mã (khuôn ai-CR-169); nhánh `was_new` của `revert` gọi `before_delete` của adapter trước `db.delete` để dây ảnh đi theo |

Danh mục: `catalog/references.py` thêm `Reference(Product, "stock_unit_id", "sản phẩm (đơn vị tồn)")` vào `unit` và
`Reference(Product, "item_group_id", "sản phẩm (phân loại)")` vào `item_group`; `delete_item` bắt `IntegrityError` (mục 3.5).

## 8. Điểm giữ nguyên cho phần Kho (mục 11.6 tệp 01)

Không đổi tên, kiểu, nghĩa: `stock_unit_id`, `is_stock_item`, `track_lot`, `shelf_life_days`, `item_role`, `brand_id`;
`tab_unit.category`, `factor_to_base`, `is_base`, `must_be_whole`; `tab_supplier.is_processor`, `is_internal`; bảng
`tab_product_brand` và sổ chặn xóa `product_brand`; bộ mã `StockCondition` bốn số. Muốn đổi thì báo chủ dự án trước.

## 9. Seed và script

- `backend/app/modules/catalog/standard_units.py` (mới): bảng đơn vị chuẩn và `ensure_standard_units(db)` (ORM); `seed.py` gọi
  sau khi nạp `units.json`, và **đổi thứ tự**: nạp đơn vị (khoảng dòng 1627) trước sản phẩm mẫu (khoảng dòng 1589) để mã mẫu có
  `stock_unit_id`. DB dựng bằng `create_all` + `stamp head` vì vậy cũng có đơn vị chuẩn sau lần seed đầu.
- `backend/scripts/rebuild_product_search_text.py`: dựng lại `search_text` mọi mã (lô 1.000, `--dry-run`). Chạy sau
  `update_invoice_name.py`.
- `backend/scripts/kiem_san_pham_p1_mysql.py`: các ca (M) của phase-03 mục 3; đọc `DB_NAME` từ môi trường; exit 1 nếu lệch.

## 10. Danh sách tệp

**Thêm:** `backend/app/core/product_codes.py`; `backend/app/modules/product/{sync_rules,search_text,item_role_filter,
brand_controller,status_controller}.py`; `backend/app/modules/catalog/{unit_rules,name_key,standard_units}.py`;
`backend/migrations/versions/sanpham809_san_pham_p1.py`; hai script ở mục 9; năm tệp bài kiểm và một tệp dựng dữ liệu (phase-03).

**Sửa:** `backend/app/core/{code_sets,database,crud,action_catalog,text_limits}.py`;
`backend/app/modules/product/{model,schema,service,controller}.py`; `backend/app/modules/catalog/{model,schema,controller,
references}.py`; `backend/app/modules/supplier/{model,schema,service}.py`; `backend/app/modules/import_tool/catalog_import.py`;
`backend/app/modules/assistant/tools/{catalog,draft_tool,market_tool}.py`; `backend/app/modules/dashboard/controller.py`;
`backend/app/modules/export_log/{registry,service}.py`; `backend/app/main.py`; `backend/app/seed.py`;
`frontend-v2/src/shared/constants/statuses.ts` (sinh); tệp frontend-v2 ở [phase-02](phase-02-man-hinh.md); hai bài canh
`test/backend/test_canh_do_dai_o_chu_cr538.py` (khai schema ghi mới), `test/backend/test_pham_vi_luat_bat_bien.py` (miễn trừ BB-4).

**Tài liệu sửa cùng commit:** `doc/erp/mat-hang/tai-lieu-ky-thuat/api.md` (dòng `Mã backend:` thêm `/api/product-brands`, chạy
`scripts/dung_bang_api.py`), `doc/erp/thu-mua/tai-lieu-ky-thuat/api.md` (tham số `is_internal`), tệp 01 (`legal_name_id` chưa
khóa ngoài ở P1, luật đồng bộ dời P3; chặn đổi tên phân loại NL), README phần Sản phẩm (cổng P1), `change-log`, `nhat-ky-task.md`.
