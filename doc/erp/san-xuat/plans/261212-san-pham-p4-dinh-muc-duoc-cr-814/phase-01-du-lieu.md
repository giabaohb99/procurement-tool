# Phase 01. Dữ liệu, luật ghi và ba hàm tính

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 12/12/2026 | anh Được (NSU231) | Nháp — đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-814-san-pham-p4-dinh-muc |

Thuộc [kế hoạch P4](plan.md). Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) mục 4.0, 4.4, 4.5, 5, 6.5 đến 6.7, 8, 9, 10.2, 10.3 (T4, T5, T5b, T6),
11.2, 11.3, 11.5, 11.6; bản chạy được [01-schema.sql](../../san-pham/du-lieu/chay-thu/01-schema.sql) (hai bảng định mức) và
[03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py) (`pick_bom`, `explode`, T5b). Cột và kiểu **lấy đúng tệp 01 mục 4.4, 4.5**, tệp này
không chép lại; chỉ ghi chỗ phải quyết khi viết mã. Số *quyết N* trỏ mục 6 của plan.

## 1. Bộ mã (`backend/app/core/bom_codes.py`, tệp mới)

Năm bộ theo tệp 01 mục 5, số đúng thiết kế (không đổi, không tái dùng): `BomStatus` (1 đến 4), `BomPurpose` (1, 2), `BomLineRole` (1 đến 13), `BomQtyBasis`
(1 đến 3), `BomSupplier` (0 đến 3). Mỗi bộ `IntEnum` + `register(CodeSet(...))` theo khuôn `legal_codes.py`; một dòng `from app.core import bom_codes` ở
`core/code_sets.py`; chạy `scripts/gen_status_ts.py` sinh `frontend-v2/src/shared/constants/statuses.ts` (chỉ thêm). Hằng phụ: `NOT_RETIRED = (1, 2, 3)`,
`PACKAGING_ROLES = (1, 2, 3, 4, 5)`, `COST_ROLES = (11, 12, 13)`. Bài canh khẳng định `BomLineRole` 1 đến 5 trùng số `PackagingRole` của
`packaging_price_codes.py` (A8).

## 2. Bảng (module mới `backend/app/modules/bom/`)

Hai model trong `model.py`, khai ở `core/all_models.py`; `AuditMixin`; khóa chính BIGINT. `model.py` **chỉ import `core.base_model`**, khóa ngoài sang
`tab_product`, `tab_supplier`, `tab_unit`, `tab_company` viết bằng chuỗi (khuôn P3, tránh vòng import khi `product/service.py` đếm tham chiếu). Mỗi tệp dưới
200 dòng: `model.py`, `schema.py` (đầu phiếu), `schema_line.py`, `header_service.py` (lập, sửa, xóa nháp), `line_service.py` (lưu dòng phần chênh),
`line_rules.py` (luật 6, 10, 14 đến 16 của từng dòng), `lifecycle_service.py` (bản thay, hiệu lực, mặc định, hết hiệu lực), `write_guard.py` (khóa tên +
lời gọi kiểm vòng lặp), `cycle_check.py`, `pick.py`, `quantity_math.py` (đổi đơn vị, làm tròn), `explode.py`, `warnings.py`, `card_service.py`,
`where_used_service.py`, `list_service.py`, `serializer.py`, `references.py`, `controller.py`, `lifecycle_controller.py`, `explode_controller.py`,
`card_controller.py`.

| Bảng | Khóa ngoài | Chỉ mục (mục 10.2) | Ghi chú khi viết mã |
|---|---|---|---|
| `tab_bom` | `product_id`, `replaces_bom_id` (tự trỏ), `processor_id` -> `tab_supplier`, `base_unit_id` -> `tab_unit` (NOT NULL), `company_id` -> `tab_company`; tất cả RESTRICT | unique `uq_tab_bom_code (code)`, unique `(product_id, version_no)`, unique `(replaces_bom_id)`, unique `uq_tab_bom_default (default_slot, processor_key, purpose, company_key)`, `(processor_id, status)`, `(updated_at)` | Ba cột sinh khai `Computed("CASE WHEN status = 3 AND is_default = 1 THEN product_id END", persisted=False)`, `Computed("COALESCE(processor_id, 0)", ...)`, `Computed("COALESCE(company_id, 0)", ...)` (khuôn `document/version_model.py`). Không bao giờ gán ba cột này. `import_batch_id` BIGINT mặc định 0, không khóa ngoài (ngoại lệ mục 4.0) |
| `tab_bom_line` | `bom_id` CASCADE; `component_id`, `same_as_product_id` -> `tab_product`, `component_bom_id` -> `tab_bom`, `unit_id` -> `tab_unit`; RESTRICT | `(bom_id, line_no)` **không** unique, `(component_id, line_role, bom_id)`, `(component_bom_id)`, `(same_as_product_id)` | Không khai chỉ mục trùng khóa ngoài (mục 10.2: MySQL tự tạo khi thiếu) |

Model khai `relationship(cascade="all, delete-orphan")` từ bản xuống dòng, song song `ondelete="CASCADE"`; xóa luôn qua ORM để bộ theo dõi ghi từng
dòng con; **cấm** `query.delete()` trên hai bảng (bài canh soi mã, phase-03).

Schema (luật `backend-input-limits.md`, bài học P1 N11): `code` 64 (cột VARCHAR(64), quyết 16), `note` đầu phiếu 500, `component_text` 255, `note` dòng 255 (`max_length`); số dùng
`Decimal` có `max_digits` / `decimal_places` đúng cột (`qty` 18,6 `gt=0` `le=10**12`; `base_qty` 18,4 `gt=0`; `density` 10,4 `gt=0`; `loss_pct` 5,2 từ
0 đến 100); `carton_qty`, `box_qty` 0 đến 1.000.000; `line_no` 1 đến 32.767; `NaN`, `Infinity` là 422; tối đa **200 dòng** một bản; `valid_to` không trước
`valid_from` (400). Khai các schema ghi ở `test_canh_do_dai_o_chu_cr538.py`; schema chỉ mang số / cờ (yêu cầu bung, đặt mặc định) khai `NO_TARGET` kèm lý do.

### 2.1 Migration `dinhmuc814` (một tệp viết tay, không import `app`, khuôn `phaply812`)

Chạy lại được; mỗi bước kiểm tồn tại trước khi làm; log `dinhmuc814 bước N xong`; biến `DINHMUC814_DUNG_SAU_BUOC=N` chỉ dùng khi kiểm. **Ngay đầu `upgrade`**,
trên MySQL: `SET SESSION lock_wait_timeout = 60` (đợt A của P3 đo: bước tạo bảng có khóa ngoài tới `tab_product` cũng chờ khóa siêu dữ liệu; mặc định một năm
làm `start.prod.sh` treo chứ không lỗi). Docstring ghi cách gỡ: `SHOW PROCESSLIST`, dừng giao dịch giữ khóa, khởi động lại `api`.

| Bước | Việc |
|---|---|
| 1 | Tạo `tab_bom` (`code` VARCHAR(64)) bằng **một** câu `create_table` gồm ba cột sinh, khóa ngoài, khóa duy nhất, chỉ mục (bảng có rồi thì chỉ bù chỉ mục thiếu, khuôn `_INDEXES` của `phaply812`) |
| 2 | Tạo `tab_bom_line` cùng cách |

Không có dữ liệu ban đầu, không có seed, không có dấu phiên bản ở `tab_setting` (bẫy N3 của P2). Lùi: bỏ `tab_bom_line` rồi `tab_bom`; thứ chưa có thì bỏ qua.
Không dùng `raise` sau DDL. Chuỗi trong migration chỉ chữ ASCII (khuôn `phaply812`).

## 3. Luật ghi

### 3.1 Khóa tên và đọc khóa (`write_guard.py`, quyết 4, 5)

Mọi đường ghi định mức (lập bản, sửa đầu phiếu, lưu dòng, bản thay, hiệu lực, mặc định, hết hiệu lực, xóa nháp) chạy trong `with bom_write_lock():` bọc
`core.named_lock.named_lock(f"{engine.url.database}:bom_write"[:64], settings.BOM_LOCK_WAIT_SECONDS)` (tên theo database: `GET_LOCK` có phạm vi cả máy chủ MySQL, rà N2). Khóa lấy trên **kết nối riêng** từ engine (khóa gắn kết nối; kết nối của phiên `db`
về pool sau commit, lấy trên đó là rò khóa sang yêu cầu khác). Thứ tự bắt buộc: lấy khóa tên → đọc khóa dòng cha → kiểm, ghi, `flush_or_conflict` → kiểm vòng lặp (nếu
có) → `commit_or_conflict` → nhả khóa tên ở `finally` → `record(...)` nhật ký bọc `try/except` ghi log (quyết 19). Lỗi giữa chừng: `db.rollback()`
ở nhánh `except` **trước** khi nhả khóa (quyết 24). Hết chờ: 409 *Đang có người khác lưu định mức, thử lại sau ít giây*. SQLite
(bộ kiểm) không có khóa tên: bỏ qua, chỉ (M) chứng minh.

**`flush_or_conflict` (rà B1, quyết 21):** `IntegrityError` và `OperationalError` 1213 / 1205 ném ở `flush` chứ không chờ tới `commit` (ví dụ xóa mã
song song: đường xóa mã không giữ khóa tên). Hàm đặt ở `core/crud.py` cạnh `commit_or_conflict`: bắt, `rollback`, 400 (khóa duy nhất, khóa ngoài) hay 409
(1213, 1205). Mọi `flush` trong `app/modules/bom/` đi qua nó; bài canh soi mã cấm `db.flush()` trần trong thư mục này.

**Đọc khóa (bài học B1 của P3):** phiên đã đọc người dùng, quyền ở bước xác thực **trước** khi chờ khóa tên nên ảnh chụp repeatable-read đã lập; khóa tên không
làm mới ảnh chụp. Vì vậy mọi câu đọc dùng để quyết ghi là đọc khóa: dòng bản (`lock_row`), `MAX(version_no)` của mã, các dòng hiện có (`lock_rows`), bản
đang mặc định của bộ, bản thay đang mở của một bản, và **mọi câu của kiểm vòng lặp** (`with_for_update(read=True)`, tức `FOR SHARE`). `lock_row` /
`lock_rows` của `legal_name/locking.py` dời về `core/row_locking.py` (tệp cũ giữ một dòng nhập lại để P3 không đổi); `named_lock` của
`vpn_app/named_lock.py` dời về `core/named_lock.py` cùng cách (quyết 5).

### 3.2 Lập bản, sửa đầu phiếu, xóa nháp (`header_service.py`)

| Việc | Luật | Quyền |
|---|---|---|
| Lập | Mã được làm ra có thật và **đang dùng** (luật 6); `version_no` = `MAX` đọc khóa + 1; `code` trống thì sinh `BDM_<mã>_<NN>` (quyết 16): mã sinh đã có (so không phân biệt hoa thường, đọc khóa) thì thử `NN + 1`, tối đa 20 lần rồi 409; gõ tay thì so trùng không phân biệt hoa thường (400); `base_unit_id` mặc định đơn vị tồn của mã, mã trống đơn vị mà thân không gửi thì 400; `base_unit_id` khác nhóm đơn vị tồn của mã thì 400 (luật 15; mã trống đơn vị thì cảnh báo); `processor_id` phải là nhà cung cấp `is_processor` (luật 13, 400); `purpose = 2` phải có `company_id`, `purpose = 1` phải trống (luật 11); trạng thái 1, `is_default` sai | `bom.create` |
| Sửa đầu phiếu | Trạng thái 1 hoặc 2: mọi cột trừ `product_id`, `version_no`, `status`, `is_default`, `replaces_bom_id`; bản thay không đổi `processor_id`, `purpose`, `company_id` (quyết 12). Trạng thái 3: chỉ `note`, `valid_to`; cột khác 400 nêu tên cột (mục 4.4). Trạng thái 4: chỉ `note`. Kiểm *đang dùng* (nơi làm, công ty) **chỉ khi đặt mới** (bẫy N2 của P2) | `bom.write` |
| Xóa nháp | Chỉ trạng thái 1, 2; còn dòng nơi khác **ghim** bản này thì 400 nêu số dòng (sổ `bom` ở `references.py`); xóa ORM, dòng đi theo; `replaces_bom_id` tự giải phóng; `commit_or_conflict` | `bom.delete` |

### 3.3 Lưu dòng (`line_service.py`, `line_rules.py`)

`PUT /api/boms/{id}/lines` gửi **cả bộ** theo phần chênh (khuôn `PUT parties` của P3): phần tử có `id` thì sửa theo id, không `id` thì thêm, vắng thì xóa
ORM. Chỉ bản trạng thái 1, 2 (bản 3 khóa mọi dòng, mục 4.4). Đọc khóa dòng bản rồi đọc khóa các dòng hiện có; `id` không thuộc bản này -> 400. Không có
gì đổi thì không ghi, không nhật ký. `component_code` tự chép theo mã; `unit_id` trống thì lấy đơn vị tồn của thành phần.

| Luật (mục 8) | Kiểm | Khi |
|---|---|---|
| 6 | `component_id` trống thì `component_text` phải có chữ (400). Thành phần **đang dùng** (400) | Đặt mới (dòng mới hoặc đổi `component_id`) |
| 10 | `qty` > 0; được trống **chỉ** khi `supplied_by = 3` và không có mã (400) | Mọi lần lưu |
| 14 | `component_bom_id` là bản của đúng `component_id` (400), và đang hiệu lực (quyết 13, 400) | Đặt mới |
| 15 | Đơn vị dòng khác nhóm đơn vị tồn thành phần mà không phải cặp thể tích, khối lượng: **cảnh báo** (mục 11.3 tệp 01: trước khi đơn vị sạch chỉ cảnh báo) | Mục 4 |
| 16 | `same_as_product_id` chỉ ở dòng vai 8 không có mã (400); không trỏ chính mã được làm ra (400); mã đích không được có dòng vai 8 mang `same_as_product_id` trong bản chưa hết hiệu lực nào (400, *trỏ thành chuỗi*); và mã được làm ra không được đang là đích của dòng `same_as` khác (400, chiều ngược) | Đặt mới |

**Gom truy vấn (khuôn N8 của P3):** kiểm *có thật, đang dùng* gom id theo từng chiều (mã thành phần, mã cùng ruột, bản ghim, đơn vị) rồi một truy vấn `IN`
mỗi chiều; số truy vấn của một lần lưu không tăng theo số dòng (ca đếm 2 dòng và 200 dòng). Sau khi `flush`: kiểm vòng lặp (mục 3.5), rồi commit, rồi một
dòng `bom_change` (*Thêm a, sửa b, bỏ c dòng*, không lượng, không mã).

### 3.4 Vòng đời (`lifecycle_service.py`, mục 4.4 tệp 01)

| Việc | Hệ thống làm | Quyền |
|---|---|---|
| Lập bản thay (`POST /api/boms/{id}/revise`) | Chỉ từ bản trạng thái 3 (bản 1, 2: 400 *chỉ lập bản sửa từ bản đang hiệu lực*). Đọc khóa bản thay đang mở (`replaces_bom_id = id`, trạng thái 1 hoặc 2): có thì **trả bản đó**, không lập thêm. Không có: chép đầu phiếu (trừ `code`, `version_no`, `status`, `is_default`) và mọi dòng (giữ `line_no`, ghim, mã cùng ruột), `replaces_bom_id = id`, trạng thái 1. Bản 4 -> 400 *bản đã hết hiệu lực, sửa từ bản đang hiệu lực* | `bom.create` |
| Lên hiệu lực (`POST /{id}/activate`) | Từ 1 hoặc 2 (quyết 3). Trong một giao dịch, theo thứ tự: (1) có `replaces_bom_id`: đọc khóa bản cũ, sang 4, nhớ cờ mặc định, xóa cờ; **flush**; (2) bản mới sang 3, nhận cờ nếu bản cũ đang mặc định **hoặc** bộ chưa có bản mặc định (đọc khóa bản mặc định của bộ); **flush**; (3) kiểm vòng lặp; (4) thành phần đã ngưng: cảnh báo, không chặn | `bom.approve` |
| Đặt mặc định (`POST /{id}/set-default`) | Chỉ bản 3. Đọc khóa bản đang mặc định của cùng bộ, xóa cờ, **flush**, đặt cờ bản này; kiểm vòng lặp lại (luật 7) | `bom.approve` |
| Hết hiệu lực (`POST /{id}/retire`, thân `note` bắt buộc 1 đến 500 ký tự, quyết 18) | Chỉ bản 3; sang 4, xóa cờ; bộ mất bản mặc định thì câu trả kèm cảnh báo | `bom.approve` |

Rời trạng thái 3 thì xóa cờ ở **mọi** nhánh. Không có đường từ 4 về 3. Mọi lần đổi ghi `bom_status` sau commit. Đổi nhiều cột có khóa duy nhất trong cùng một
lần đẩy là cấm: SQLAlchemy xếp `UPDATE` theo khóa chính, không theo thứ tự viết (ca (S) bản mới có id nhỏ hơn bản cũ).

### 3.5 Kiểm vòng lặp (`cycle_check.py`, luật 7, quyết 6, 7)

```
check_bom_graph(db, product_id, lock=True) -> None   # 400 khi có vòng hoặc quá 10 tầng
```

- Cạnh: mã P chứa mã C khi có dòng `component_id = C` thuộc một bản của P **chưa hết hiệu lực** (1, 2, 3: mọi nơi làm, cả nháp). Ghim không đổi cạnh.
- **Chiều xuống:** tầng 0 = {P}; tầng k+1 = mọi `component_id` của các bản chưa hết hiệu lực của các mã ở tầng k (một câu `SELECT DISTINCT ... JOIN tab_bom
  ... WHERE b.product_id IN (...) AND b.status <> 4 AND l.component_id IS NOT NULL`, đi trên unique `(product_id, version_no)` rồi `(bom_id, line_no)`).
  Gặp P ở tầng nào là vòng: 400 nêu chuỗi mã (giữ một mã cha cho mỗi mã khi gặp lần đầu ở tầng đó). Quá 10 tầng thì câu lỗi nêu chuỗi mã đã đi tới
  tầng 11 (dữ liệu nạp ngoài API có vòng ở nơi khác thì người dùng lần ra được). Tập của từng tầng tính riêng, **không** bỏ mã đã gặp ở
  tầng trước, nên số tầng là chuỗi **dài nhất**.
- **Chiều lên:** cùng cách ngược theo `component_id IN (...)` (chỉ mục `(component_id, line_role, bom_id)`). Tầng lên dài nhất cộng tầng xuống dài nhất lớn
  hơn 10 thì 400 *chuỗi định mức quá 10 tầng*.
- Mỗi tầng một truy vấn, tối đa 10 xuống cộng 10 lên; `lock=True` thì mọi câu `with_for_update(read=True)`; chế độ đo chỉ đọc (script M) gọi `lock=False`.
- Gọi sau `flush` (thấy dòng của chính lần lưu) ở lưu dòng, lên hiệu lực, đặt mặc định. Lập bản thay chép đúng các cạnh đã có nên không gọi. Đổi ghim
  không có lời gọi riêng: ghim không đổi cạnh theo mã, và đổi ghim chỉ xảy ra trong lưu dòng (lệch chữ luật 7, plan mục 10).

## 4. Cảnh báo tính lúc đọc (`warnings.py`, quyết 15)

```
collect_bom_warnings(db, bom, lines) -> list[{code, message, line_no?}]
```

Gọi ở trả lời mọi lần ghi và ở `GET /api/boms/{id}`; không lưu. Số truy vấn cố định: một câu đơn vị, một câu mã thành phần (đơn vị tồn, `item_role`,
`is_active`, `biz_status`), một câu bản đã chọn của thành phần (tỷ trọng), một câu giá trị tính chất `co_chai` / `so_chai_mot_thung` của thành phần vai 1, 2, 5
(qua `tab_attribute.code`), một câu hàm kiểm pháp lý khi có `processor_id`.

| Mã cảnh báo | Điều kiện | Luật |
|---|---|---|
| `missing_container` | Mã được làm ra là thành phẩm, không có dòng vai 1 (quyết 14) | 4.5 |
| `pack_qty_zero` | Có dòng theo thùng mà `carton_qty = 0`, hoặc theo hộp mà `box_qty = 0` | 12 |
| `internal_processor_line` | Nơi làm có `is_internal` mà có dòng `supplied_by = 3` | 13 |
| `processor_out_of_legal_scope` | `check_product_legal([pid], processor_id=..., detail=True)` ra 8 và chiều bị loại có *nơi gia công* | 13 |
| `unit_category_mismatch`, `missing_density`, `component_no_stock_unit`, `product_no_stock_unit` | Mục 3.3 luật 15; tỷ trọng tìm theo dòng rồi bản đã chọn của thành phần (mục 5) | 15 |
| `neck_mismatch` | Dòng vai 1 và vai 2 đều có `co_chai`, khác lựa chọn | 17 |
| `carton_count_mismatch` | Dòng vai 5 có `so_chai_mot_thung` khác `carton_qty` | 17 |
| `component_inactive`, `component_paused` | Thành phần ngưng / tạm ngưng | 6 |
| `pinned_bom_retired` | Ghim trỏ bản đã hết hiệu lực (B09) | 6.6 |

Thiếu giá trị tính chất thì không cảnh báo (dữ liệu cổ chai mới có 82 trên 575 chai). Không cảnh báo nào chặn lưu.

## 5. Chọn bản (`pick.py`, mục 6.6, quyết 8)

```
pick_boms(db, product_ids, processor_id=None, purpose=1, company_id=None, pins=None, mode="exact") -> dict[int, BomPick]
pick_bom(...) -> BomPick          # vỏ một mã
BomPick: bom_id | None, candidates: list[int] (xếp version_no tăng; chỉ chế độ "card"), warnings: list[str]
```

- **Một truy vấn** nạp mọi bản (mọi trạng thái) của các mã: `id, product_id, status, is_default, processor_id, purpose, company_id, replaces_bom_id,
  version_no, density, carton_qty, box_qty, base_qty, base_unit_id`; chọn trong Python. Mỗi mã chỉ vài bản nên rẻ.
- Bước 1 (có ghim): bản ghim trạng thái 3 thì lấy; không thì đi theo chuỗi *bản thay của bản ghim* (bản có `replaces_bom_id` trỏ nó) trong cùng mã tới bản 3;
  đứt thì cảnh báo *bản ghim đã hết hiệu lực và chuỗi thay thế bị đứt* rồi sang bước 2. Trần 20 bước nhảy.
- `mode="exact"` (bung, P8): bước 2 bản mặc định đúng bộ (`processor_id`, `purpose`, `company_id`); bước 3 bản mặc định nơi làm *dùng chung*; bước 4 *không có*
  kèm lý do, **không đoán**. `processor_id` trống nghĩa là dùng chung (đi thẳng bước 3).
- `mode="card"` (thẻ, chưa biết nơi làm): mọi bản mặc định đang hiệu lực cùng `purpose`, `company_id`: một bản thì lấy; nhiều thì `bom_id = None`,
  `candidates` xếp `version_no` tăng (P8 lấy bản đầu theo mục 11.2); không có thì *không có*.
- Chỉ xét bản trạng thái 3 có `is_default` (khóa duy nhất bảo đảm một bản mỗi bộ).

## 6. Bung lượng (`explode.py`, `quantity_math.py`, mục 6.7, quyết 9 đến 11)

```
explode_bom(db, bom_id, qty, *, levels=None, order_brand_id=None) -> ExplodeResult
ExplodeResult: lines: list[ExplodedLine], warnings: list[{code, message}]
ExplodedLine: level (1 = tầng trực tiếp), parent_product_id, parent_product_code, parent_bom_id, component_id | None, component_code,
              component_text, line_roles (các vai đã cộng, vai đầu theo line_no), supplied_by, qty (Decimal đã làm tròn), unit_id, unit_name,
              is_stock_item, child_bom_id | None (bản tầng dưới đã chọn), effective_supplied_by (quyết 23), warnings
```

- Đầu vào `qty` theo **đơn vị tồn** của mã đầu ra (lớn hơn 0, tối đa 10^9). `levels=1` chỉ trả tầng trực tiếp (Kho K2 chỉ giữ, xuất tầng này); `None` là mọi
  tầng. `order_brand_id` nhận và **chưa dùng**: hao hụt trống tính 0 tới Kho K3 (mục 11.6), docstring ghi rõ.
- Bước 1: đổi `Q` từ đơn vị tồn sang `base_unit_id` cùng nhóm bằng hệ số; khác nhóm hoặc mã trống đơn vị thì dùng `Q` nguyên và cảnh báo.
- Bước 2 đến 4, **nhân trước chia sau**: theo đầu ra `Q_base × qty × (100 + loss) ÷ (base_qty × 100)`; theo thùng `Q × qty × (100 + loss) ÷ (carton_qty ×
  100)` (`Q` theo đơn vị tồn, số thùng để lẻ); theo hộp tương tự. `loss_pct` trống là 0. `qty` trống: không ra lượng. Quy cách bằng 0: bỏ dòng, cảnh báo.
- Bước 5 (`quantity_math.convert`, công thức viết thẳng ở docstring: `lượng x hệ số nguồn / 1000 x tỷ trọng x 1000 / hệ số đích` với ML, Gram là gốc): cùng nhóm dùng hệ số; thể tích sang khối lượng nhân tỷ trọng, khối lượng sang thể tích chia (quyết 11); tỷ trọng lấy
  `density` của dòng rồi `density` của bản thành phần **đã chọn** (mục 5, chế độ `exact`, nơi làm, mục đích, công ty của **bản cha**); thiếu tỷ trọng hay
  khác nhóm khác: giữ đơn vị dòng, cảnh báo. Đơn vị nhóm vật lý có `factor_to_base` trống: không đổi, cảnh báo.
- Bước 6: cộng theo **(bản cha, mã thành phần, bên lo)**; cùng mã khác bên lo là hai dòng. Dòng không mã không cộng, giữ chữ mô tả, không bung tiếp.
- Bước 7 (quyết 10): đơn vị tồn (dòng không mã: đơn vị dòng) có `must_be_whole` thì `quantize(1e-9, ROUND_HALF_UP)` rồi làm tròn lên số nguyên; còn lại
  `quantize(0.001, ROUND_HALF_UP)`. Không bao giờ để `ROUND_HALF_EVEN` mặc định.
- Bước 8: thành phần có bản chọn được thì lấy lượng **sau bước 7** làm `Q` của tầng dưới; hao hụt nhân dồn. Không chọn được bản: không bung tiếp, không cảnh
  báo (vật tư mua không có định mức là bình thường); bản ghim đứt chuỗi thì cảnh báo.
- Truy vấn: một câu bản gốc kèm đơn vị tồn mã đầu ra, một câu bảng đơn vị (toàn bảng, nhỏ), rồi mỗi tầng hai câu (các bản của thành phần có mã qua
  `pick_boms`; dòng của các bản đã chọn kèm mã thành phần). Đọc thường (hàm chỉ đọc, chạy được trong giao dịch của Kho, không commit, không lấy khóa tên).
- **Tràn và trần (quyết 10, 22):** mọi phép tính trong `decimal.localcontext(prec=60)`; `InvalidOperation` hay lượng vượt 10^15 ở bất kỳ bước nào thì
  `BomOverflow`; quá 5.000 dòng đầu ra hoặc quá 2.000 bản chọn ở một tầng thì `BomTooLarge`. Khử nhiễu 9 số lẻ có giới hạn đã biết: một lượng thật
  2,0000000004 thành 2.
- `effective_supplied_by`: bên lo của dòng; tổ tiên nào là 2 hay 3 thì lấy giá trị của tổ tiên gần nhất đó.
- Tầng thứ 11 thì ném `BomTooDeep`. Ba lỗi đều là lớp con `BomExplodeError`, đường API trả 400. Hàm **không bao giờ** ghi.

## 7. Đọc: danh sách, chi tiết, thẻ, tra ngược

| Hàm | Truy vấn | Ghi chú |
|---|---|---|
| `list_boms` (lõi B05) | Trang `tab_bom` nối mã, nơi làm; một câu gom số dòng và số dòng chưa có mã (không tính dòng nơi gia công lo) theo các bản trong trang | Lọc `product_id`, `status` (nhiều), `processor_id` (có `0` là *dùng chung*), `purpose`, `company_id`, `is_default`, `q` (mã định mức, mã sản phẩm `LIKE 'x%'`, chữ dưới 2 ký tự bỏ qua); xếp tại máy chủ `updated_at` (mặc định giảm), `code`, `product_code`, `status` (theo dòng đời `core/code_rank_sql.py`), `valid_from`; ô trống xuống cuối, khóa phụ `id` (`core/sort_order.py`); trang tối đa 200 |
| `get_bom_detail` (B04 một tầng) | Bản, dòng kèm mã thành phần, đơn vị; cộng cảnh báo mục 4 | Số truy vấn cố định khi bản có 5 và 50 dòng |
| `get_product_card` (T4, B03, quyết 17) | Mã kèm thương hiệu, đơn vị, tên pháp lý (1) · các bản hiệu lực của mã (1) · chọn bản trong Python theo `processor_id` / `bom_id` truyền vào hay chế độ `card` · dòng của bản đã chọn kèm mã thành phần (1, chỉ khi có `bom.read`) · `check_product_legal(detail=có legal_name.read)` (1) | Số truy vấn cố định với 5 và 50 dòng; không trả nơi được phép |
| `where_used` (T6, B06 một tầng) | Một câu `tab_bom_line` theo `component_id` nối `tab_bom` (mặc định trạng thái 3, tùy chọn chỉ bản mặc định, nơi làm) nối mã; một câu đếm | Phân trang 50, xếp theo mã sản phẩm rồi `id`; nhiều tầng để P9 (dùng lại chiều lên của `cycle_check`) |

## 8. Đường API (tag `bom`, docstring tiếng Việt, câu đầu là tóm tắt)

| Đường | Quyền | Ghi chú |
|---|---|---|
| `GET /api/boms` | `bom.read` | Mục 7 |
| `GET /api/boms/{id}` | `bom.read` | Mục 7 |
| `POST /api/boms`, `PATCH /api/boms/{id}`, `DELETE /api/boms/{id}` | `create` / `write` / `delete` | Mục 3.2 |
| `PUT /api/boms/{id}/lines` | `bom.write` | Mục 3.3 |
| `POST /api/boms/{id}/revise` | `bom.create` | Mục 3.4 |
| `POST /api/boms/{id}/activate`, `/set-default`, `/retire` | `bom.approve` | Mục 3.4 |
| `POST /api/boms/{id}/explode` (thân `qty`, `levels`) | `bom.read` | Mục 6 |
| `GET /api/boms/where-used?component_id=` | `bom.read` | Mục 7; khai **trước** `/{id}` trong router để không bị bắt làm id |
| `GET /api/products/{pid}/card?processor_id=&bom_id=` | `product.read` | Mục 7; router riêng trong module `bom` |

**Phạm vi ở từng controller (BB-4 đếm chuỗi, không xin miễn trừ):** `controller.py` danh sách `apply_scope(query(Bom), Bom, "bom", ...)`, một bản
`get_scoped(db, Bom, "bom", id, ...)`; `lifecycle_controller.py`, `explode_controller.py` lấy bản bằng `get_scoped`; `where-used` bọc `apply_scope` lên truy
vấn trang; `card_controller.py` lấy mã bằng `get_scoped(db, Product, "product", pid, ...)`. Không `db.get` trần (bài `test_pham_vi_duong_vong.py`). Lỗi khóa duy
nhất, khóa ngoài lọt thành 400 bằng `commit_or_conflict`.

## 9. Khóa quyền `bom`: mười chỗ phải khai (quyết 1, mục 9 tệp 01 phần `bom`)

| # | Chỗ | Việc |
|---|---|---|
| 1 | `core/permissions.py` | Thêm `bom` vào `ENTITIES`, nhãn *Định mức sản phẩm (mọi tầng, kể cả công thức ruột)* |
| 2 | `core/scoping.py` | `"bom": PUBLIC`; lý do ở `BB3_PUBLIC_CO_LY_DO` của `test_pham_vi_luat_bat_bien.py` |
| 3 | `seed.py` | Thêm vào `_SYS_ENTITIES` kèm chú thích (Quản lý thu mua không tự nhận); `admin` đủ nhờ `ensure_admin_role` |
| 4 | Bài đếm | `test_pham_vi_khai_du_b07.py` 96 thành 97; chạy `test_dong_bo_giao_dien_v2.py`, `test_quan_tri_tu_sua_quyen_cr523.py`, `test_quyen_xuat_nhap_cr660.py` |
| 5 | `frontend-v2/src/core/authorization/permission-types.ts`, `modules/system/config/permission-groups.ts` | Thêm `'bom'`; nhóm mới `production-bom` *Định mức sản phẩm* cạnh `production-legal` |
| 6 | `core/action_catalog.py` | `bom_change`, `bom_status` (quyết 19) |
| 7 | `test_canh_do_dai_o_chu_cr538.py` | Khai module `bom`, schema ghi; `NO_TARGET` cho schema chỉ mang số / cờ. Tên schema `BomCreate` của module mới không đụng `BomCreate` của `packaging_cost` (bài ghép theo module, `packaging_cost` khai tay) |
| 8 | `test_pham_vi_duong_vong.py` | Không `db.get` trần trong controller mới |
| 9 | `reference_guard`; `core/change_tracker._table_field_denylist` | Mục 10.1; che cột `tab_bom_line` (quyết 19, mục 9 tệp 01 chỗ 13) |
| 10 | `core/all_models.py` | Hai model |

**Không khai** `core/entity_models.py` (entity PUBLIC, bài học B3 của P3). Thêm `core/logging_policy.sensitive_keys_for_path`: đường bắt đầu `/api/boms` che khóa
`lines` (quyết 19). `core/config.py`: `BOM_LOCK_WAIT_SECONDS: int = 10`.

## 10. Chặn xóa, tham chiếu, nhật ký

### 10.1 Sổ chặn xóa (luật 1, mục 11.3, 11.5)

| Bảng cha | Chỗ trỏ mới | Đăng ký ở |
|---|---|---|
| Mã | `tab_bom.product_id` (*bản định mức*), `tab_bom_line.component_id` (*dòng định mức*), `tab_bom_line.same_as_product_id` (*dòng định mức cùng ruột*); mọi trạng thái | `product/service.count_references`: thêm ba mục đếm theo **id** (đã tra id từ mã ở khuôn P3). Cả năm đường xóa đi qua hàm này |
| Đơn vị | `tab_bom.base_unit_id`, `tab_bom_line.unit_id` | `bom/references.py`: `register("unit", ...)` (nối thêm vào sổ của `catalog/references.py`); nhờ đó `unit_rules` khóa luôn hệ số, nhóm của đơn vị đã dùng trong định mức (bài học B2 của P2) |
| Nhà cung cấp | `tab_bom.processor_id` | `supplier/service.count_references` (khuôn P3: tra id từ mã) |
| Công ty | `tab_bom.company_id` | `register("company", ...)` |
| Bản định mức | `tab_bom_line.component_bom_id` (ghim) | `register("bom", "Bản định mức", ...)`; chứng từ yêu cầu sản xuất sau này nối thêm vào đây |

`main.py` import `bom/references.py` lúc khởi động (khuôn `stock/references.py`, `legal_name/references.py`). Hoàn tác lô Excel Đơn vị, Công ty, Nhà cung cấp đã
dùng `reference_revert_blockers` / `supplier_revert_blockers` (P1, P3) nên tự nhận chỗ trỏ mới; ca kiểm xác nhận không 500. Gộp công ty: `merge_service` tự dò
cột có chữ `compan` nên `tab_bom.company_id` được chuyển; bản thuế chưa có dữ liệu nên không sinh trùng bộ mặc định (rủi ro ghi ở nợ sổ thuế).

### 10.2 Nhật ký

Bộ theo dõi tự động ghi từng dòng hai bảng (điều kiện: ghi ORM từng dòng, sửa dòng theo id, mục 3.3); cột công thức của `tab_bom_line` bị che theo
quyết 19 (bài kiểm đối chiếu tên cột che với model). `record(db, uid, "bom", bom_id, "bom_change" |
"bom_status", <tóm tắt không có lượng, không có mã>)` gọi **sau** commit và sau khi nhả khóa tên (`record` tự commit, `core/audit.py`). Không ghi lượt xem
(hành động *xem công thức* là P6, F10).

## 11. Bẫy rút từ P1, P2, P3 (đã gặp thật)

| Bẫy | Áp vào P4 |
|---|---|
| `start.prod.sh` có `set -e`: migration dở dang hay seed ném lỗi làm `api` chết lặp | Migration chạy lại được từng bước, không `raise` sau DDL; P4 không có seed |
| DDL chờ khóa siêu dữ liệu vô hạn; đặt `lock_wait_timeout` trước bước cuối vẫn chờ ở bước tạo bảng | Đặt ngay đầu `upgrade` |
| MySQL repeatable-read: đọc thường sau `FOR UPDATE` hay sau `GET_LOCK` vẫn thấy ảnh chụp lập ở bước xác thực (P2 rà mã N1, P3 rà cổng 2 B1) | Mục 3.1: bản thân câu đọc là đọc khóa; ca (M-T) qua `TestClient` kèm đối chứng tắt đọc khóa phải đỏ |
| Khóa tên gắn kết nối; kết nối phiên về pool sau commit | Kết nối riêng (`core/named_lock.py`), nhả ở `finally` sau commit |
| SQLite xanh giả (khóa ngoài, khóa dòng, khóa tên, so chữ không dấu, `ROUND_HALF_EVEN` lưu số thực) | `fk_db`; ca (M) cho phần SQLite không chứng minh được; (S) đạt không tính là xong phần khóa ngoài và đồng thời |
| Gửi lại nguyên giá trị cũ trỏ thứ đã ngưng làm 400 cả lần lưu (P2 rà mã N2) | Mọi luật *đang dùng*, *đang hiệu lực* chỉ kiểm khi đặt mới |
| Bài canh BB-4 đếm chuỗi, kiểm cả chiều ngược; entity PUBLIC không khai `entity_models.py` (P3 B3) | Mục 8, 9 |
| Script (M) ghi thật nằm trong image prod; `sp_thu` là bản nạp thật (P2 G5, P3 N5) | `kiem_san_pham_p4_mysql.py`: `write` chỉ nhận database tên bắt đầu `sp_p4_` hoặc `rv_`, từ chối `sp_thu`, `procurement`, `prod_snap` **trước** khi mở kết nối, đòi `--db` trùng `DB_NAME`; `measure` mở phiên `SET SESSION TRANSACTION READ ONLY`, tự thử ghi (phải 1792), gọi hàm với `lock=False`; tài khoản `app` không vào được `sp_thu` thì chạy `DB_USER=root` vẫn trong phiên chỉ đọc |
| Script (M) chèn `tab_product` bằng SQL thô làm đỏ bài canh P1 `_ALLOWED` (P1 rà mã 2.1, P3 đợt B) | Khai `kiem_san_pham_p4_mysql*.py` vào `_ALLOWED` của `test_san_pham_p1_seed_va_script_cr809.py` kèm lý do trong cùng commit |
| `db.commit()` trơn gặp khóa ngoài thành 500 (P2 G6, P3 G1) | `commit_or_conflict` ở mọi đường ghi, xóa của P4 |
| Nhật ký lộ dữ liệu sau khóa quyền riêng (P3 rà mã N2) | Quyết 19: che `lines` ở nhật ký yêu cầu và cột công thức ở bộ theo dõi; đường AI, in, xuất là F3 ở P6 |
| `IntegrityError` ở `flush` thành 500 (bộ nhớ rà CR-758; rà cổng 2 B1) | `flush_or_conflict` + bài canh không `flush` trần |
| `delete_product_links` / `count_references` là chỗ chung của năm đường xóa (P1, P3) | Một chỗ sửa (mục 10.1), ca kiểm đủ năm đường |
| Hai đầu migration khi nhánh khác thêm bản | `alembic heads` ngay trước commit |
| Tên mẫu thật trong kế hoạch, bài kiểm (P3 G12) | Chỉ mã giả số 9 của `03-truy-xuat.py`, nơi gia công giả *Nơi gia công A (giả)* |

## 12. Danh sách tệp

**Thêm:** `backend/app/core/bom_codes.py`; `backend/app/core/row_locking.py`, `backend/app/core/named_lock.py`; `backend/app/modules/bom/*.py` (mục 2);
`backend/migrations/versions/dinhmuc814_san_pham_p4_dinh_muc.py`; `backend/scripts/kiem_san_pham_p4_mysql.py`, `kiem_san_pham_p4_mysql_ca.py` (cùng bốn tệp phụ `_dong_thoi` tám ca, `_khung` người dùng tạm và chạy hai luồng, `_do` dữ liệu tổng hợp D4 đến D7); tám tệp bài
kiểm và một tệp dựng dữ liệu (phase-03).

**Sửa:** `core/{code_sets,all_models,action_catalog,permissions,scoping,config,logging_policy,change_tracker,crud}.py` (**không** `entity_models.py`);
`legal_name/locking.py`, `vpn_app/named_lock.py` (nhập lại từ `core`, hành vi giữ nguyên); `product/service.py` (`count_references`); `supplier/service.py`
(`count_references`); `main.py` (bốn router, import `bom.references`); `seed.py` (`_SYS_ENTITIES`); `frontend-v2/src/shared/constants/statuses.ts` (sinh),
`permission-types.ts`, `permission-groups.ts`; các bài canh ở mục 9 và `_ALLOWED` ở mục 11. **Không đụng** `packaging_cost/`, `stock/`.

**Tài liệu cùng commit:** `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (dòng `Mã backend:` thêm `bom`, chạy `scripts/dung_bang_api.py`); tệp 01 mục 10.3
(T5b theo quyết 6), 4.4 (`code` 64), 11.6 (tên hàm `app.modules.bom.explode.explode_bom`, cột *Có từ phần* ghi P4 xong), 15.1 (các chỗ lệch ở plan mục 10);
tệp 03 dòng F1, F2 (đã ghi *phần `bom` làm ở P4* từ 12/12, khi xong đổi thành *xong*); README phần Sản phẩm (hàng P4 cổng; hàng P6 đã sửa 12/12); `change-log.md`, `nhat-ky-task.md`.
