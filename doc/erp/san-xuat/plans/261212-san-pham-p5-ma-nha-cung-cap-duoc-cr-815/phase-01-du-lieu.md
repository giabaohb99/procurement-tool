# Phase 01. Dữ liệu, luật ghi và hàm đổi mã

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 12/12/2026 | anh Được (NSU231) | Đã lập trình đợt A và B (chưa commit), chờ agent rà mã; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-815-san-pham-p5-ma-theo-nha-cung-cap |

Thuộc [kế hoạch P5](plan.md). Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) mục 4.0, 4.7, 5, 8 (luật 1, 3, 22), 9, 10.2, 10.4, 11.5,
11.6; bản chạy được [01-schema.sql](../../san-pham/du-lieu/chay-thu/01-schema.sql) (bảng `tab_product_supplier_code`) và
[03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py) (hàm `resolve`, B13-1 đến B13-3). Cột và kiểu **lấy đúng tệp 01 mục 4.7**,
tệp này không chép lại; chỉ ghi chỗ phải quyết khi viết mã. Số *quyết N* trỏ mục 6 của plan.

## 1. Đã có từ P1 (không làm lại)

| Thứ | Ở đâu |
|---|---|
| `tab_supplier.is_processor`, `is_internal` (A2 phần nhà cung cấp) | `supplier/model.py`, migration `sanpham809` |
| `StockCondition` 1 đến 4, nhãn của Kho (*Dùng được*, *Lỗi*, *Thu hồi*, *Chờ kiểm*) | `core/product_codes.py` |
| `tab_unit.category`, `factor_to_base`; `tab_product.stock_unit_id`, `biz_status` | P1 |
| `flush_or_conflict`, `commit_or_conflict` | `core/crud.py` (P4) |
| `lock_row`, `lock_rows` | `core/row_locking.py` (P4) |

## 2. Bộ mã (`backend/app/core/supplier_code_codes.py`, tệp mới)

`SupplierCodeStatus` 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng (tệp 01 mục 5, số không đổi, không tái dùng), `IntEnum` + `register(CodeSet(...))`
khuôn `legal_codes.py`; một dòng nhập ở `core/code_sets.py`; chạy `scripts/gen_status_ts.py` sinh `frontend-v2/src/shared/constants/statuses.ts`
(chỉ thêm). Tệp riêng vì `product_codes.py` đã 188 dòng. Hằng phụ: `PAIR_CONDITIONS = (1, 2, 3)` (cặp mã không nhận 4), `NOT_STOPPED = (1, 2)`.
Thứ tự dòng đời trùng thứ tự số nên xếp theo `status` ở danh sách là đúng luật 8 của quy ước (vẫn đi qua `core/code_rank_sql.py` cho đồng nhất).

## 3. Bảng (module mới `backend/app/modules/product_supplier_code/`, quyết 2)

Model trong `model.py`, khai ở `core/all_models.py`; `AuditMixin`; khóa chính BIGINT. `model.py` chỉ nhập `core.base_model`, khóa ngoài sang
`tab_product`, `tab_supplier`, `tab_unit` viết bằng chuỗi (khuôn P3, P4: tránh vòng nhập khi `product/service.py`, `supplier/service.py`
đếm tham chiếu). Mỗi tệp dưới 200 dòng: `model.py`, `schema.py`, `normalize.py` (hàm `normalize_item_code`), `unit_factor.py` (tự tính hệ
số, cảnh báo), `write_rules.py` (luật đặt mới, trùng cặp, mơ hồ), `write_service.py` (thêm, sửa, xóa, mặc định, ngưng, mở lại),
`approve_service.py`, `resolve.py`, `list_service.py`, `serializer.py`, `scope.py` (hàm `pick_read_entity`, quyết 20), `references.py`,
`unit_guard.py` (đếm cặp chưa ngưng cho bộ nghe đơn vị tồn), `controller.py`, `action_controller.py` (duyệt, ngưng, mở lại, đặt mặc định).

| Cột | Kiểu (tệp 01) | Ghi chú khi viết mã |
|---|---|---|
| `product_id`, `supplier_id` | BIGINT NOT NULL, khóa ngoài RESTRICT | Không sửa sau khi thêm (quyết 5) |
| `supplier_item_code` | VARCHAR(100) NOT NULL mặc định `''`, collation `utf8mb4_unicode_ci` (ghim, quyết 9) | Schema bỏ khoảng trắng hai đầu (cả khoảng trắng không ngắt) và ký tự định dạng vô hình nhóm `Cf` (U+200B...); rỗng được |
| `supplier_item_name` | VARCHAR(255) NOT NULL mặc định `''` | |
| `supplier_unit_id` | BIGINT NULL, khóa ngoài RESTRICT | |
| `conversion_factor` | DECIMAL(18,6) NOT NULL mặc định 1 | `lượng của mình (đơn vị tồn) = lượng bên họ x conversion_factor`; ghi đúng câu này ở docstring model và hàm đổi mã |
| `stock_condition` | SMALLINT NOT NULL mặc định 1 | Chỉ 1, 2, 3 (400 nếu 4); không sửa sau khi thêm |
| `is_default` | BOOL NOT NULL mặc định sai | Service gán, không nhận từ thân yêu cầu |
| `status` | SMALLINT NOT NULL mặc định 1 | Đổi chỉ qua đường hành động |
| `approved_at`, `approved_by` | DATETIME NULL, BIGINT NULL | `approved_by` không khóa ngoài (như `created_by`). Giờ theo hàm giờ AuditMixin đang dùng |
| `note` | VARCHAR(500) NOT NULL mặc định `''` | Mọi chỗ **ghép** chữ vào `note` (ngưng kèm ghi chú) kiểm độ dài sau khi ghép trước khi ghi (quyết 22) |
| `default_slot` (mới, quyết 3) | Cột sinh ảo `CASE WHEN is_default = 1 THEN 1 END` | `Computed(..., persisted=False)` khuôn `bom/model.py`; không bao giờ gán |
| `resolve_slot` (mới, quyết 3) | Cột sinh ảo `CASE WHEN status = 2 AND supplier_item_code <> '' THEN 1 END` | Như trên |

| Chỉ mục | Tên | Phục vụ |
|---|---|---|
| unique `(supplier_id, supplier_item_code, product_id, stock_condition)` | `uq_tab_psc_pair` | Không trùng cặp; tra ngược theo nhà cung cấp, mã bên họ (B13); đỡ khóa ngoài `supplier_id` |
| unique `(product_id, supplier_id, stock_condition, default_slot)` | `uq_tab_psc_default` | Một mặc định mỗi bộ; cặp của một mã (thay chỉ mục `(product_id, supplier_id)`, quyết 4); đỡ khóa ngoài `product_id` |
| unique `(supplier_id, supplier_item_code, stock_condition, resolve_slot)` | `uq_tab_psc_resolve` | Đổi ngược không mơ hồ; hàm đổi mã |
| `(status)` | `ix_tab_psc_status` | Cặp chờ duyệt |

`supplier_unit_id` để MySQL tự tạo chỉ mục khóa ngoài (tệp 01 mục 10.2). Độ dài khóa: `VARCHAR(100)` utf8mb4 400 byte cộng ba số, dưới 3.072.
Unique trên MySQL theo collation **ghim** `utf8mb4_unicode_ci` (không để bảng kế thừa mặc định của database hay máy chủ: máy chủ mặc định
`utf8mb4_0900_ai_ci`, khác ở khoảng trắng cuối và `Đ`, rà N2) nên **không phân biệt hoa thường, có dấu hay không**, bỏ khoảng trắng cuối (PAD SPACE),
bỏ qua ký tự vô hình, nhưng **phân biệt `Đ` với `D`**. SQLite phân biệt mọi thứ: service chuẩn hóa trước (mục 4.1).

Schema (luật `backend-input-limits.md`): `supplier_item_code` `max_length=100`, `supplier_item_name` 255, `note` 500; `conversion_factor`
`Decimal` `max_digits=18`, `decimal_places=6`, `gt=0`, `le=Decimal("999999999999.999999")`; `NaN`, `Infinity` 422; `stock_condition` thuộc
`PAIR_CONDITIONS` (422); danh sách id duyệt 1 đến 500 phần tử. Khai các schema ghi ở `test_canh_do_dai_o_chu_cr538.py`; schema chỉ mang id (duyệt)
khai `NO_TARGET` kèm lý do. Thân sửa (`PairUpdate`) không có `product_id`, `supplier_id`, `stock_condition`, `status`, `is_default`.

### 3.1 Migration `mancc815` (một tệp viết tay, không nhập `app`, khuôn `dinhmuc814`)

Chạy lại được; mỗi bước kiểm tồn tại trước khi làm; log `mancc815 bước N xong`; biến `MANCC815_DUNG_SAU_BUOC=N` chỉ dùng khi kiểm. **Ngay đầu
`upgrade`**, trên MySQL: `SET SESSION lock_wait_timeout = 60`; docstring ghi cách gỡ (`SHOW PROCESSLIST`, dừng giao dịch giữ khóa, khởi động lại
`api`).

| Bước | Việc |
|---|---|
| 1 | Tạo `tab_product_supplier_code` bằng **một** câu `create_table(..., mysql_charset="utf8mb4", mysql_collate="utf8mb4_unicode_ci")` gồm hai cột sinh, ba khóa ngoài, ba khóa duy nhất, chỉ mục `status` |
| 2 | Bảng có rồi (dựng bằng `create_all` + `stamp`, hay chạy dở) thì bù chỉ mục thiếu (khuôn `_INDEXES` của `dinhmuc814`) và **kiểm collation cột** `supplier_item_code` qua `information_schema.COLUMNS`: khác `utf8mb4_unicode_ci` thì `ALTER TABLE ... MODIFY supplier_item_code VARCHAR(100) NOT NULL DEFAULT '' COLLATE utf8mb4_unicode_ci` (bảng mới, nhỏ) |

Không có dữ liệu ban đầu, không seed, không dấu phiên bản ở `tab_setting`. Lùi: bỏ bảng nếu có. Không `raise` sau DDL. Chuỗi trong migration chỉ
chữ ASCII.

## 4. Luật ghi (`write_rules.py`, `write_service.py`, `approve_service.py`)

### 4.1 Chuẩn hóa mã bên họ (`normalize.py`, quyết 9)

```
normalize_item_code(code: str) -> str   # bỏ ký tự Cf, bỏ khoảng trắng hai đầu, NFKD bỏ dấu kết hợp, casefold; KHÔNG gộp Đ với D
```

Hàm được chỉnh **cho khớp collation đã ghim**, theo bảng đo của rà N2 trên MySQL 8.0.46:

| Cặp | `utf8mb4_unicode_ci` | Hàm chuẩn hóa (bản 0.2) |
|---|---|---|
| `A-001` / `a-001`, `Á-001`, chữ toàn khổ, `Ạ`, `Ơ`, `Ư`, `ß` / `SS` | bằng | bằng |
| `A-001` / `A-001 ` (khoảng trắng cuối), khoảng trắng không ngắt | bằng | bằng (schema và hàm đều bỏ) |
| `D-1` / `Đ-1` | khác | khác (bản 0.1 gộp `đ` thành `d`: sai hướng, đã bỏ) |
| `a` / `a` + U+200B | bằng | bằng (schema và hàm bỏ ký tự `Cf`) |
| `i` / `ı` | khác | khác |

Dùng ở **mọi** chỗ so mã bên họ trong Python: kiểm trùng cặp khi thêm, sửa; kiểm mơ hồ khi duyệt; khớp đầu vào của hàm đổi mã. Câu SQL chỉ lọc
theo `supplier_id`, `stock_condition`, `status` (không lọc theo chữ mã) rồi so trong Python, nên SQLite và MySQL ra cùng kết quả; khóa duy nhất của
MySQL là lưới cuối. Lệch còn lại chưa biết: nếu MySQL coi bằng mà hàm không thì khóa duy nhất bắt thay service, `flush_or_conflict` ra 400 câu
chung, không 500; nếu hàm coi bằng mà MySQL không thì service chặn chặt hơn (400 câu rõ), hàm đổi mã ra `ambiguous` thay vì đoán. Ca (M) ghi bảng
trên làm kết quả mong đợi (phase-03 dòng *Collation*). Ngoại lệ có chủ ý: câu đọc khóa lúc duyệt và câu lọc `IN` của hàm đổi mã khi hỏi ít mã lọc theo
chữ mã thô, dựa vào collation đã ghim để gộp các biến thể (mục 4.5, 5).

### 4.2 Thêm, sửa, xóa

Thứ tự mọi đường ghi: đọc khóa dòng (`lock_row`) và bộ liên quan (`lock_rows`) → kiểm → ghi → `flush_or_conflict` → `commit_or_conflict` →
`safe_record` (quyết 19). Bài canh: không `db.flush()` trần, không `db.commit()` trần, không `query.delete()` trong module.

| Việc | Luật | Quyền |
|---|---|---|
| Thêm (`POST /api/product-supplier-codes`) | Mã có thật, không ngưng (`biz_status` khác 3); nhà cung cấp có thật, `is_active`; `supplier_unit_id` có thật nếu gửi (quyết 14). `stock_condition` trong 1, 2, 3. Đọc khóa bộ *(mã, nhà cung cấp, tình trạng)* mọi trạng thái: trùng mã bên họ sau chuẩn hóa thì 400 *cặp này đã có* nêu id; bộ chưa có dòng chưa ngưng nào thì dòng mới `is_default` đúng. Hệ số theo mục 4.4. Trạng thái 1 | `product.write` |
| Sửa (`PATCH /{id}`) | Đọc khóa dòng; đổi `supplier_item_code` thì kiểm trùng trong bộ (trừ chính nó); đổi `supplier_unit_id` thì kiểm *có thật* (đặt mới); dòng trạng thái 2 đổi `supplier_item_code`, `supplier_unit_id` hay `conversion_factor` thì về 1, xóa `approved_at`, `approved_by` (quyết 6), câu trả *Cặp đã về chờ duyệt*. Gửi lại y nguyên: không ghi, không nhật ký | `product.write` |
| Xóa (`DELETE /{id}`) | Mọi trạng thái (quyết 7); dòng đang mặc định thì sau khi xóa, `flush`, đôn dòng kế tiếp (mục 4.3) | `product.write` |

### 4.3 Mặc định, ngưng, mở lại (`action_controller.py`)

| Việc | Hệ thống làm | Quyền |
|---|---|---|
| Đặt mặc định (`POST /{id}/set-default`) | Chỉ dòng chưa ngưng. Đọc khóa dòng đang mặc định của bộ, xóa cờ, **flush**, đặt cờ dòng này, **flush**. Đã mặc định: không ghi | `product.write` |
| Ngưng (`POST /{id}/stop`, thân `note` tùy chọn tối đa 200 ký tự, chép vào đầu `note` dạng `Ngưng: <ghi chú>` rồi xuống dòng rồi ghi chú cũ) | Ghép xong dài quá 500 thì 400 trước khi ghi (quyết 22, rà N3). Từ 1 hoặc 2 sang 3; xóa cờ, **flush**; đang mặc định thì đôn dòng kế tiếp (quyết 8) | `product.write` |
| Mở lại (`POST /{id}/reopen`) | Từ 3 sang 1 (phải duyệt lại); bộ chưa có mặc định thì nhận cờ. Mã đã ngưng hay nhà cung cấp đã ngưng: 400 (đặt mới) | `product.write` |

`promote_next_default(db, product_id, supplier_id, condition, exclude_id)` một chỗ: chọn trong các dòng chưa ngưng của bộ, **đã duyệt trước, chờ
duyệt sau**, mỗi nhóm `id` nhỏ nhất (quyết 8); gọi sau khi dòng cũ đã mất cờ và đã `flush` (thứ tự `UPDATE` theo khóa chính, bẫy của P4).

### 4.4 Hệ số và đơn vị (`unit_factor.py`, quyết 12)

| Trường hợp | Làm |
|---|---|
| Đơn vị bên họ và đơn vị tồn của mã cùng nhóm vật lý (2 khối lượng, 3 thể tích, 4 dài, 5 diện tích), cả hai có `factor_to_base` | Hệ số tự tính `factor_to_base(bên họ) ÷ factor_to_base(đơn vị tồn)`, `ROUND_HALF_UP` 6 số lẻ. Thân không gửi hệ số thì lấy số này (ra 0 thì 400 *chọn đơn vị khác*); gửi khác thì cảnh báo `factor_differs_from_units` |
| Đơn vị bên họ trùng đơn vị tồn | Như trên (số tự tính là 1) |
| Nhóm đếm, đóng gói, khác nhóm, thiếu hệ số đơn vị, không gửi đơn vị bên họ | Hệ số theo thân, mặc định 1; không cảnh báo |
| Mã trống đơn vị tồn | Lưu được, cảnh báo `product_no_stock_unit` (hệ số chưa có nghĩa tới khi mã có đơn vị) |

Cảnh báo tính lúc ghi và lúc đọc chi tiết bằng một hàm `collect_pair_warnings(db, pairs)` (số truy vấn cố định), không lưu. Thêm: mã đã ngưng
(`product_stopped`), nhà cung cấp đã ngưng (`supplier_inactive`) trên cặp cũ.

### 4.5 Duyệt (`approve_service.py`, `POST /api/product-supplier-codes/approve`, thân `ids`, quyết 18)

1. Đọc **không khóa** các id để biết nhà cung cấp, tình trạng, mã bên họ thô của lô (chỉ để dựng câu khóa).
2. **Một** câu `lock_rows` theo `id` tăng (cùng chiều cho mọi luồng, rà N1): `id IN (<lô>)` **hoặc** (`supplier_id IN (<nhà cung cấp của lô>)`,
   `supplier_item_code IN (<mã thô khác rỗng của lô>)`, `stock_condition IN (...)`, `status = 2`). Chỉ khóa các cặp cùng mã bên họ (collation đã ghim gộp
   hoa thường, dấu), **không** khóa dải cả nhà cung cấp: rà N1 đo khóa dải làm hai người duyệt hai mã khác nhau của cùng nhà cung cấp vẫn ra 1213;
   lọc theo mã thì cả hai xong. Sau khi khóa đọc lại trạng thái các dòng của lô (bản mới nhất). Thiếu id: 400 nêu id. Trạng thái 3: 400. Trạng thái 2:
   bỏ qua, đếm. Tập khóa có thể thừa (tích chéo nhà cung cấp và mã), so đúng ở bước 3.
3. Với mỗi dòng: khóa so `(supplier_id, normalize(code), condition)`; đã có cặp duyệt trỏ **mã khác**: lỗi *Mã bên họ X của <nhà cung cấp>
   (tình trạng Y) đã trỏ mã Z; ngưng cặp đó trước*; hai dòng trong cùng lô cùng khóa mà khác mã: lỗi *hai cặp trong lô cùng mã bên họ*.
   Có lỗi thì 400 liệt kê tối đa 20, không ghi gì.
4. Sang 2, `approved_at`, `approved_by`; `flush_or_conflict` (khóa duy nhất `uq_tab_psc_resolve` là lưới cuối khi chạy song song); commit; mỗi mã
   một dòng nhật ký.

Không kiểm *mã đang dùng* lúc duyệt (cặp của mã tạm ngưng vẫn duyệt được; mã ngưng thì cảnh báo). Số truy vấn: một câu đọc thường, một câu đọc khóa, cộng ghi;
không tăng theo số id ngoài phần `UPDATE`.

### 4.6 Chặn đổi đơn vị tồn của mã (`unit_guard.py`, quyết 13)

`count_open_pairs(session, product_id) -> int` (đếm cặp trạng thái 1, 2). `product/sync_rules._check_unit_change_allowed` thêm **một** lời gọi
(nhập muộn) sau kiểm tồn kho: lớn hơn 0 thì 400 *Mã X đang có N cặp mã nhà cung cấp quy đổi theo đơn vị tồn này; ngưng các cặp đó trước khi đổi
đơn vị*. Hàm đó đã thoát sớm khi đơn vị cũ trống hay không đổi, nên chỉ thêm một truy vấn khi đổi thật. `sync_rules.py` 315 dòng: chỉ thêm lời
gọi, không thêm luật vào tệp.

## 5. Hàm đổi mã (`resolve.py`, quyết 10, 11)

```
resolve_supplier_items(db, supplier_id: int, items: Iterable[tuple[str, int]]) -> dict[tuple[str, int], SupplierItemMatch | SupplierItemMiss]
resolve_supplier_item(db, supplier_id, supplier_item_code, stock_condition=1) -> SupplierItemMatch | None    # vỏ, đúng chữ ký tệp 01
SupplierItemMatch: pair_id, product_id, product_code, product_name, product_biz_status, stock_unit_id | None, stock_unit_name,
                   supplier_unit_id | None, supplier_unit_name, conversion_factor: Decimal, stock_condition (tình trạng đã tra)
SupplierItemMiss: reason ("empty_code" | "pending_only" | "not_found" | "ambiguous" | "bad_condition"), message (tiếng Việt)
```

- Khóa của kết quả là **đúng chuỗi và tình trạng người gọi đưa vào** (để Kho ghép lại dòng tệp).
- Tình trạng 4 tra như 1; 1, 2, 3 tra đúng; số khác ra `bad_condition`. Mã rỗng sau khi bỏ khoảng trắng: `empty_code`.
- **Một truy vấn**: cặp của `supplier_id` với `stock_condition IN (...)`, `status IN (1, 2)`, `supplier_item_code <> ''`, nối mã (mã, tên,
  `biz_status`, đơn vị tồn) và hai đơn vị (`LEFT JOIN`); hỏi tới 500 mã thì thêm `supplier_item_code IN (<mã thô>)` (collation đã ghim), nhiều hơn
  thì nạp mọi cặp của nhà cung cấp (rà gợi ý 6). Khớp trong Python theo `normalize_item_code`: các cặp đã duyệt khớp trỏ **một** `product_id` thì
  ra `SupplierItemMatch` (nhiều dòng cùng mã của mình không phải mơ hồ); từ hai `product_id` khác nhau: `ambiguous` (rà gợi ý 1); không cặp duyệt nhưng có cặp chờ: `pending_only`; không gì: `not_found`.
- Đọc thường, không khóa, không ghi, không commit: chạy được trong giao dịch của Kho. Docstring ghi công thức hệ số và câu *mã trống đơn vị tồn thì
  `stock_unit_id` là None, nơi gọi tự báo*.
- Ngưỡng: 2.000 mã đầu vào trên một nhà cung cấp có 5.000 cặp: dưới 200 ms (đo ở M-R). Hợp đồng cố định tên trường, kiểu (bài hợp đồng cho Kho).

## 6. Đọc (`list_service.py`, `scope.py`)

| Hàm | Truy vấn | Ghi chú |
|---|---|---|
| `list_pairs` (lõi B13) | Trang `tab_product_supplier_code` nối mã, nhà cung cấp, đơn vị bên họ; một câu gom tên người duyệt theo các id của trang | Lọc `supplier_id`, `product_id`, `supplier_item_code` (đúng hay đầu mã `LIKE 'x%'`, thoát `%` `_`; chữ dưới 2 ký tự bỏ qua), `q` (đầu mã của mình), `stock_condition` (nhiều), `status` (nhiều, `max_length=3`); xếp tại máy chủ: `supplier_code` (mặc định, rồi `supplier_item_code`), `supplier_item_code`, `supplier_item_name`, `product_code`, `stock_condition`, `status`, `conversion_factor`, `updated_at`; ô trống xuống cuối, khóa phụ `id` (`core/sort_order.py`); khóa lạ 422; trang tối đa 200 |
| `get_pair_detail` | Một dòng kèm mã, nhà cung cấp, hai đơn vị; cộng cảnh báo mục 4.4 | Số truy vấn cố định |

**Phạm vi (quyết 20, rà N5):** `scope.pick_read_entity(db, user)` trả `"supplier"` nếu người đó có `supplier.read`, không thì `"bom"`. Trong
`controller.py`: danh sách gọi thẳng `apply_scope(query, ProductSupplierCode, read_entity, user, profile)`, chi tiết gọi thẳng `get_scoped(db,
ProductSupplierCode, read_entity, id, user, profile)` (cả hai khóa PUBLIC nên ra như HỢP; gác một khóa cố định thì người chỉ có `bom.read` nhận
`false()`, danh sách rỗng). Thêm, sửa, xóa trong `controller.py` và mọi đường ở `action_controller.py` lấy dòng bằng `get_scoped(db, ProductSupplierCode,
"product", id, user, profile, "write")` gọi **ngay trong tệp controller** rồi `lock_row` ở service; duyệt lọc lô bằng `apply_scope(..., "product", ...,
"approve")` trong `action_controller.py`.

## 7. Đường API (tag `product_supplier_code`, docstring tiếng Việt, câu đầu là tóm tắt)

| Đường | Quyền | Ghi chú |
|---|---|---|
| `GET /api/product-supplier-codes` | `bom.read` hoặc `supplier.read` | Mục 6 |
| `GET /api/product-supplier-codes/{id}` | như trên | Mục 6 |
| `POST /api/product-supplier-codes`, `PATCH /{id}`, `DELETE /{id}` | `product.write` | Mục 4.2 |
| `POST /api/product-supplier-codes/approve` | `product.approve` | Mục 4.5; khai **trước** `/{id}` trong router |
| `POST /{id}/set-default`, `/{id}/stop`, `/{id}/reopen` | `product.write` | Mục 4.3 |

Không có đường HTTP cho hàm đổi mã (Kho gọi hàm Python; màn B13 dùng danh sách có lọc). BB-4 (`_SCOPE_CALLS` đọc văn bản **từng** tệp
`*controller*.py`): cả `controller.py` lẫn `action_controller.py` tự chứa lời gọi `apply_scope` / `get_scoped` (mục 6), không để trong `scope.py`, không
xin miễn trừ; không `db.get` trần (`test_pham_vi_duong_vong.py`). Không khóa quyền mới nên **không** đụng
`ENTITIES`, `SCOPE_FIELDS`, `seed.py`, `permission-types.ts`, `permission-groups.ts`, bài đếm 97.

## 8. Chặn xóa, tham chiếu, nhật ký

| Bảng cha | Chỗ trỏ mới | Đăng ký ở |
|---|---|---|
| Mã | `tab_product_supplier_code.product_id`, mọi trạng thái (quyết 16) | `product/service.count_references`: thêm mục *cặp mã nhà cung cấp* đếm theo id (nhánh `if product_id` đã có). Năm đường xóa đi qua hàm này |
| Nhà cung cấp | `tab_product_supplier_code.supplier_id` | `supplier/service.count_references` (nhánh `if supplier_id` đã có). Đường: nút, xóa nhiều, CSV (hạ xuống ngưng), hoàn tác lô Excel (`supplier_revert_blockers`), và **dòng xóa Excel**: thêm `"before_delete": supplier_before_delete` cho adapter `ImportModule.SUPPLIER` ở `catalog_import.py`, hàm đặt cạnh `product_before_delete` ở `product_import_hooks.py` (quyết 15) |
| Đơn vị | `tab_product_supplier_code.supplier_unit_id` | `product_supplier_code/references.py`: `rg.register("unit", ...)`; `main.py` nhập tệp này lúc khởi động (khuôn `bom/references.py`); nhờ đó `unit_rules` khóa hệ số, nhóm của đơn vị đã dùng và hoàn tác lô Đơn vị tự nhận |

Nhật ký: bộ theo dõi tự động ghi từng dòng (ghi ORM từng dòng, sửa theo id); `core/action_catalog.py` thêm `product_supplier_code` (*Đổi mã theo nhà
cung cấp của sản phẩm*, nhóm sửa); `record(db, uid, "product", product_id, "product_supplier_code", <tóm tắt>)` sau commit, bọc `try/except` (hàm
`safe_record` riêng tám dòng trong module; gom về `core` để P6 quyết). Không che cột (quyết 19).

## 9. Bẫy rút từ P1 đến P4 (đã gặp thật)

| Bẫy | Áp vào P5 |
|---|---|
| `IntegrityError`, 1213 ném ở `flush` chứ không ở `commit` (P4 rà B1) | Mọi `flush` qua `flush_or_conflict`; bài canh soi mã |
| MySQL repeatable-read: đọc thường sau khi xác thực thấy ảnh chụp cũ (P3 B1, P4) | Mọi câu đọc để quyết ghi là `lock_row` / `lock_rows`; ca (M-T) duyệt song song kèm đối chứng |
| SQLite xanh giả: khóa ngoài, khóa dòng, so chữ không phân biệt hoa thường, cột sinh trên MySQL thật | Fixture `fk_db`; ca (M) cho so chữ, cột sinh, khóa ngoài; (S) đạt không tính là xong các phần đó |
| SQLAlchemy xếp `UPDATE` theo khóa chính trong một lần đẩy, đụng khóa duy nhất (P4) | Đổi cờ mặc định từng bước có `flush` giữa; ca (S) dòng mới `id` nhỏ hơn dòng cũ |
| Gửi lại nguyên giá trị cũ trỏ thứ đã ngưng làm 400 cả lần lưu (P2 rà mã N2) | Luật *đang dùng* chỉ khi đặt mới (quyết 14) |
| Trần số vượt độ rộng cột `Numeric` (P4 rà mã N6) | `le` đúng giá trị lớn nhất của `DECIMAL(18,6)` ở schema và service |
| `require_any` cộng `apply_scope` một khóa ra rỗng (`false()` khi không grant) | Quyết 20 |
| BB-4 đếm chuỗi theo từng tệp controller (rà N5) | Mỗi controller gọi thẳng `apply_scope` / `get_scoped` |
| Khóa dải trong RR làm khóa chết giả giữa hai mã khác nhau (rà N1, đo trên MySQL 8.0.46) | Câu khóa lúc duyệt lọc theo mã bên họ, một câu theo `id` tăng |
| Bảng mới kế thừa collation mặc định của môi trường (`procurement` đã có một bảng `0900_ai_ci`, rà N2) | Ghim collation trong `create_table`, bước 2 kiểm và sửa |
| Ghép chữ vào cột có trần ném `DataError`, không qua `flush_or_conflict` (rà N3) | Kiểm độ dài sau khi ghép |
| `start.prod.sh` có `set -e`; DDL chờ khóa siêu dữ liệu vô hạn | Migration chạy lại được, không `raise` sau DDL, `lock_wait_timeout` ngay đầu |
| `count_references` là chỗ chung của năm đường xóa; đường Excel danh mục có thể không qua bộ đếm (P1) | Một chỗ cho mã, một chỗ cho nhà cung cấp, cộng `before_delete` Excel nhà cung cấp |
| Bộ nghe `before_flush` lớp `Session` chạy mọi lần đẩy cả hệ; một lỗi làm hỏng cả lô Excel (P1 rà cổng 2) | Lời gọi chỉ chạy khi đơn vị tồn đổi thật; ném `HTTPException` 400 như luật 3 đang có |
| Script (M) ghi thật nằm trong image prod; `sp_thu` là bản nạp thật | `kiem_san_pham_p5_mysql.py`: `write` chỉ nhận database tên bắt đầu `sp_p5_` hoặc `rv_`, từ chối `sp_thu`, `procurement`, `prod_snap` **trước** khi mở kết nối, đòi `--db` trùng `DB_NAME`; `measure` mở phiên `READ ONLY` (thử chèn phải lỗi 1792). Chèn `tab_product` bằng SQL thô thì khai `_ALLOWED` của `test_san_pham_p1_seed_va_script_cr809.py` kèm lý do |
| Nhật ký lỗi sau commit thành 500 (P4 rà N6c) | `safe_record` |
| Tên mẫu thật trong kế hoạch, bài kiểm (P3 G12) | Chỉ mã giả số 9, nhà cung cấp giả |
| Hai đầu migration khi nhánh khác thêm bản | `alembic heads` ngay trước commit |

## 10. Danh sách tệp

**Thêm:** `backend/app/core/supplier_code_codes.py`; `backend/app/modules/product_supplier_code/*.py` (mục 3);
`backend/migrations/versions/mancc815_san_pham_p5_ma_nha_cung_cap.py`; `backend/scripts/kiem_san_pham_p5_mysql.py` (tách `_ca.py` nếu quá 200 dòng);
sáu tệp bài kiểm và một tệp dựng dữ liệu (phase-03).

**Sửa:** `core/{code_sets,all_models,action_catalog}.py`; `product/service.py` (`count_references`); `product/sync_rules.py` (một lời gọi);
`supplier/service.py` (`count_references`); `import_tool/product_import_hooks.py` (`supplier_before_delete`), `import_tool/catalog_import.py` (một
khóa adapter); `main.py` (hai router, nhập `product_supplier_code.references`); `frontend-v2/src/shared/constants/statuses.ts` (sinh); bài
`test_canh_do_dai_o_chu_cr538.py`, `_ALLOWED` nếu có. **Không đụng** `core/permissions.py`, `scoping.py`, `entity_models.py`, `seed.py`, `bom/`,
`stock/`.

**Tài liệu cùng commit:** `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (dòng `Mã backend:` thêm `product_supplier_code`, chạy
`scripts/dung_bang_api.py`); tệp 01 mục 4.7 (hai cột sinh, chỉ mục), 10.2, 11.6 (tên hàm `app.modules.product_supplier_code.resolve.resolve_supplier_item`,
cột *Có từ phần* ghi P5 xong), 15.1 (các chỗ lệch ở plan mục 10); tệp 03 dòng C22, F4 khi xong; README phần Sản phẩm (hàng P5); `change-log.md`,
`nhat-ky-task.md`.
