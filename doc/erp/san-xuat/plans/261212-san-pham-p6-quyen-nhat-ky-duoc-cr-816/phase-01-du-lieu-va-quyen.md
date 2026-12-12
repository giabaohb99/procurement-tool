# Phase 01. Dữ liệu và quyền

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 12/12/2026 | anh Được (NSU231) | Nháp — đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md), chờ duyệt | duoc-CR-816-san-pham-p6-quyen-nhat-ky |

Thuộc [kế hoạch P6](plan.md). Số *quyết N* trỏ bảng mục 6 của `plan.md`.

## 1. Không có bảng mới, không migration, không khóa mới

- Không thêm, không sửa bảng; không có bản Alembic (quyết 12), trừ ngoại lệ có điều kiện: (M-D) đo thấy câu lịch sử không dùng chỉ mục thì thêm
  chỉ mục `(entity, entity_id, id)` trên `tab_audit_log` bằng một migration chạy lại được (kiểm tồn tại trước, `lock_wait_timeout = 60` đầu
  `upgrade`, tạo chỉ mục `ALGORITHM=INPLACE, LOCK=NONE`).
- `ENTITIES` giữ **97**. Không đụng `SCOPE_FIELDS`, `BB3_PUBLIC_CO_LY_DO`, `permission-types.ts`, `permission-groups.ts`.
- Thêm mã hành động `formula_view` (*Xem công thức*, nhóm XEM, khối `_VIEW` của `core/action_catalog.py`).

## 2. Vai trò mẫu (P6-01, quyết 1)

Thêm vào `backend/app/seed.py` sau khối bốn vai Kho (bao-CR-810), **trước** ba vòng `setdefault` cuối tệp (`dossier_type`, `work_schedule`,
`doc_folder`). Ký hiệu: R read, C create, W write, D delete, A approve, P print, E export. Phạm vi mọi dòng `all` (bốn khóa đều PUBLIC).

| Khóa | `mfg_manager` Quản lý sản xuất | `mfg_bom_editor` Lập định mức và khai mã | `mfg_legal` Pháp lý | `mfg_bom_viewer` Xem định mức |
|---|---|---|---|---|
| `bom` | R C W D A P E | R C W D P E | R P | R P |
| `legal_name` | R P E | R | R C W D P E | R |
| `product` | R C W A | R C W | R | R |
| `supplier`, `unit`, `item_group`, `warehouse`, `department`, `company` | R (qua `_CATALOG_READ`) | R | R | R |

- Khai `STD_ROLES["mfg_manager"] = {"name": ..., "perms": {**_CATALOG_READ, "product": ..., "bom": ..., "legal_name": ...}}` (dòng `product`
  đặt **sau** `**_CATALOG_READ`).
- Bốn vòng `setdefault` giữa tệp (Công việc, Nghỉ phép, Đặt phòng, Duyệt dấu) chạy trước nên **không** với tới bốn vai mới (như vai Kho); ba vòng
  cuối tệp cấp `dossier_type.read`, `work_schedule.read`, `doc_folder.read` (bài `test_lich_lam_viec_bo_ma_va_quyen`, `test_loai_ho_so` đòi).
  Bài kiểm khóa ma trận đúng bảng trên cộng ba khóa đó.
- `ROLE_DESCRIPTIONS` thêm bốn câu.
- `product.approve` ở `mfg_manager`: duyệt cặp mã, quản lý từ điển tính chất. `legal_name.write` ở `mfg_legal`: kể cả đổi `legal_status`.
- Không sửa `_SYS_ENTITIES`, không sửa `seed_prod.py`.
- **Một giao dịch cho vai mới** trong `seed_standard_roles`: `db.add(role); db.flush()` (không `commit`), thêm các `Permission`, rồi
  `fill_role_description` (hàm này commit: đổi thành nhận cờ `commit=False` hoặc gọi sau khi gán mô tả trực tiếp), một `db.commit()`. Nhánh vai
  **đã có** giữ nguyên (D-018). Lý do: hôm nay `Role` commit trước, quyền commit sau; sập giữa hai lần thì vai rỗng mà lần sau coi là *đã có*.
- Idempotent: chạy lần hai không tạo dòng nào; vai `mfg_*` đã sửa tay giữ nguyên (cờ tắt). Bật `SEED_FORCE_SYNC` thì vòng nạp quyền **chèn lại**
  dòng quyền đã bị gỡ **hẳn** (không ghi đè dòng còn): ghi vào câu chờ chốt 2, ca (M-S).

## 3. Chính sách đọc nhật ký (P6-02, quyết 2, 3, 4)

### 3.1 Dòng dữ liệu

```
ghi:  service -> flush -> change_tracker._collect (che lúc ghi: tab_user, tab_employee*, tab_labor_contract, tab_legal_*; KHÔNG còn tab_bom*)
       -> after_commit -> flush_changes -> tab_change_log (giá trị thật của tab_bom_line)
đọc:  [Nhật ký hệ thống: danh sách, chi tiết] [GET /api/audit-logs] [GET /api/product-history]
       -> gates = viewer_gates(db, user)   (một lần mỗi lượt; user None -> rỗng = đóng)
       -> câu hành động: audit_message_for_viewer(action, message, gates)
       -> dòng thay đổi: mask_changes_for_viewer(rows, gates)
       -> gói trả về
```

### 3.2 Tệp mới `backend/app/core/change_log_read_policy.py`

| Tên | Nội dung |
|---|---|
| `READ_GATED_COLUMNS` | Bảng -> (các cặp quyền, đủ một cặp là được xem; tập cột). `tab_bom_line`: (`bom.read`; `qty`, `loss_pct`, `density`, `component_id`, `component_code`, `component_text`, `same_as_product_id`, `note`); `tab_bom`: (`bom.read`; `density`). Đúng tám cột P4 đã che |
| `READ_GATED_TABLES` | `tab_product_supplier_code`: (`bom.read` hoặc `supplier.read`); thiếu thì bỏ cả dòng thay đổi |
| `READ_GATED_ACTIONS` | `product_supplier_code`: (`bom.read` hoặc `supplier.read`), câu chung *Đổi mã theo nhà cung cấp (không đủ quyền xem chi tiết)*; `legal_change`: (`legal_name.read`), câu chung *Đổi hồ sơ pháp lý (không đủ quyền xem chi tiết)* |
| `REQUIRED_PAIRS` | Hợp mọi cặp quyền ở ba bảng trên, sinh tự động (gợi ý 3: thêm bảng gác chỉ khai một dòng) |
| `viewer_gates(db, user) -> frozenset` | Các cặp trong `REQUIRED_PAIRS` người xem giữ (dùng hồ sơ quyền có bộ đệm) |
| `audit_message_for_viewer(action, message, gates) -> str` | Trả câu gốc hoặc câu chung; không phụ thuộc tên khóa (`message` hay `summary`) |
| `blocked_actions(gates) -> set[str]` | Hành động bị gác với người này (cho ô tìm) |
| `mask_change_row(row: dict, gates) -> dict \| None` | Một dòng đã `serialize_change`; trả bản đã che hoặc `None` (bỏ) |
| `mask_changes_for_viewer(rows, gates) -> list[dict]` | Vòng qua hàm trên |

Luật che một dòng thay đổi: bảng trong `READ_GATED_TABLES` mà thiếu cổng: bỏ. `op = 2` và `field` thuộc cột gác: thiếu quyền thì `before_value =
after_value = None`, `is_masked = True`, `mask_reason = "no_permission"`. `op = 1, 3`: khóa thuộc cột gác trong `snapshot_json` thành `"***"`,
`mask_reason = "no_permission"`. Dòng đã `is_masked` sẵn trong bảng (ghi từ P4 tới P6, hay cột che lúc ghi): `mask_reason = "not_stored"` (người
có quyền không bị báo *không đủ quyền* nhầm). Không che: `mask_reason = None`.

### 3.3 Sửa ở chỗ đọc

| Tệp | Sửa |
|---|---|
| `core/change_tracker.py` | Bỏ `tab_bom`, `tab_bom_line` khỏi `_table_field_denylist`; chú thích trỏ sang chính sách đọc |
| `modules/system_log/service.py` | `build_page`: tính `gates` một lần, `summary` lấy qua `audit_message_for_viewer(audit.action, audit.message, gates)` trước `serialize_row`. `build_detail`: `audit[]` qua `audit_message_for_viewer` **ở mọi nhánh** (kể cả `with_change_log = False`); `changes` (chỉ khi `with_change_log`) qua `mask_changes_for_viewer` sau `_hide_archive_changes`; `serialize_change` thêm `mask_reason`. `viewer = None`: đóng |
| `modules/audit/controller.py` | `_format` dùng `audit_message_for_viewer`. Ô `search`: điều kiện thành `or_(and_(AuditLog.message.like(k), AuditLog.action.notin_(blocked_actions(gates))), AuditLog.entity.like(k))` khi tập bị gác khác rỗng |
| `core/logging_policy.py` | **Không** sửa: che `lines`, `items` của `/api/boms` lúc ghi giữ nguyên |

Bài canh (phase-03 mục 3): quét `backend/app` tìm `before_value`, `after_value`, `snapshot_json`, `serialize_change`; danh sách trắng có lý do:
`core/change_tracker.py` (ghi), `core/change_log_read_policy.py`, `modules/change_log/model.py`, `modules/system_log/service.py`,
`modules/product_history/`, `modules/audit/tasks.py` (gói lưu trữ tháng, hệ quả đã nhận), `modules/capability/cycle_sources.py` (chỉ cột
`status`), `backend/scripts/che_lai_nhat_ky_dinh_muc.py` (ngoài `app/`, không quét).

### 3.4 Script che lại khi lùi `backend/scripts/che_lai_nhat_ky_dinh_muc.py`

`--from <YYYY-MM-DD>` (bắt buộc) `[--apply]`. Mặc định chỉ đếm (in số dòng sẽ sửa theo bảng, op). `--apply`: theo lô 2.000 dòng theo `id`, với
`table_name IN ('tab_bom', 'tab_bom_line')` và `created_at >= from`: `op = 2` mà `field` thuộc cột gác thì `before_value = after_value = NULL`,
`is_masked = 1`; `op = 1, 3` thì thay khóa thuộc cột gác trong `snapshot_json` bằng `"***"` (đọc, sửa, ghi bằng Python, không `JSON_SET` để chạy
được cả SQLite trong bài kiểm). Chạy lại được (dòng đã che bỏ qua). Không động gói lưu trữ đã đẩy đi. Đi qua SQLAlchemy, không `mysql -e`.

## 4. Đường lịch sử theo bản ghi (P6-03, quyết 5)

Module mới `backend/app/modules/product_history/`: `controller.py`, `service.py`, `parent_resolver.py` (quy dòng con về cha), `schema.py`. Đăng ký ở
`main.py`, tag `product-history`.

`GET /api/product-history?object=product|bom|legal_name&id=<id>&before_id=<id>&limit=50&views=all|none|only`

| Tham số | Kiểu, trần |
|---|---|
| `object` | `Literal["product", "bom", "legal_name"]` (khác thì 422) |
| `id` | `int`, `ge=1` |
| `before_id` | `int | None`, `ge=1` |
| `limit` | `int`, 1 đến 200, mặc định 50 |
| `views` | `Literal["all", "none", "only"]`, mặc định `all`: lọc `action = 'formula_view'` |

| Đối tượng | Quyền | Bản ghi | Entity hành động | Bảng chính | Bảng con và khóa cha |
|---|---|---|---|---|---|
| `product` | `product.read` | `get_scoped(Product, "product", ..., "read")` | `product` | `tab_product` | `tab_attribute_value` (`source_type = 1`, `source_id`), `tab_product_supplier_code` (`product_id`; gác quyết 4) |
| `bom` | `bom.read` | `get_scoped(Bom, "bom", ..., "read")` | `bom` | `tab_bom` | `tab_bom_line` (`bom_id`) |
| `legal_name` | `legal_name.read` | `get_scoped(LegalName, "legal_name", ..., "read")` | `legal_name` | `tab_legal_name` | `tab_legal_record` (`legal_name_id`); `tab_legal_record_party`, `tab_legal_document`, `tab_legal_record_scope` (`legal_record_id`, thuộc tập hồ sơ của tên) |

Dependency `require_any(("product","read"), ("bom","read"), ("legal_name","read"))`; quyền theo `object` kiểm trong thân (`user_has_permission`).
Không có bản ghi: 404 (mã / bản đã xóa cứng cũng 404: ghi ở `api.md`).

Truy vấn (cố định):

1. `tab_audit_log`: `entity`, `entity_id = id`, `id < before_id`, lọc `views`, `ORDER BY id DESC LIMIT limit + 1`.
2. `tab_change_log`: `request_id IN (<request_id khác rỗng của trang>)`, `table_name IN (<bảng chính, bảng con>)`, `ORDER BY id`, `LIMIT 2001`
   (quá 2.000: cắt, `truncated = true`).
3. Tập id con hiện có của cha: `bom` một câu (`tab_bom_line.id` theo `bom_id`); `product` hai câu (giá trị tính chất, cặp mã của mã); `legal_name`
   một câu hồ sơ (`id` theo `legal_name_id`) rồi một câu gộp ba bảng con theo `legal_record_id IN` (UNION ALL, có cột tên bảng).
4. `resolve_user_names`.

Quy về cha (trong Python, `parent_resolver.py`): bảng chính giữ `row_id = id`. Bảng con: `op = 1, 3` đọc khóa cha trong `snapshot_json` (các cột
khóa cha không nằm trong cột che, kiểm cho từng bảng ở bài canh); khớp cha thì giữ và **ghi nhận id** dòng con đó. `op = 2` giữ nếu `row_id` thuộc tập
id con hiện có hoặc tập id đã ghi nhận ở bước trên (dòng con đã bị xóa sau đó mà lượt thêm, xóa có trong lô). Hai tầng của `legal_name`: hồ sơ quy
về tên; bên, giấy, phạm vi quy về tập hồ sơ (hiện có cộng ghi nhận). Không quy được thì bỏ.

Trả về `{items: [{id, at, by, by_id, action, action_label, message, changes: [{table_name, row_id, op, op_label, field, before_value, after_value,
snapshot_json, is_masked, mask_reason}]}], next_before_id, truncated}`. Câu hành động qua `audit_message_for_viewer`, dòng thay đổi qua
`mask_changes_for_viewer`. Xếp mới nhất trước, cố định.

Giới hạn ghi ở `api.md`: thay đổi không kèm dòng hành động (nhập Excel danh mục, script nạp gộp, việc nền `request_id` rỗng) không hiện; bản ghi
đã xóa cứng 404; lượt gọi chạm hơn 500 ô chỉ có dòng gộp của bộ theo dõi.

## 5. Xem công thức (P6-04, quyết 6, 11, 14)

`core/audit.py`: tách phần dựng `AuditLog` của `record` thành `_build_audit_row(...)` (hành vi `record` không đổi); thêm
`record_many(db, user_id, entity, entity_ids, action, message_of=None) -> int`: dựng các dòng, `db.add_all`, **một** `flush`,
`bump_audit_count(n)`, không commit (nơi gọi commit). `test_bo_ma_hanh_dong_cr358.py`: `RECORD_FUNCS = ("record", "audit_record",
"record_many")` (mã ở vị trí 4, khớp chữ ký); sổ `DYNAMIC_ACTION_SITES` **không** đổi (lời gọi duy nhất truyền hằng `"formula_view"`; thân
`record_many` gọi `_build_audit_row`, không nằm trong `RECORD_FUNCS`).

Tệp mới `backend/app/modules/bom/formula_view_log.py`:

| Hàm | Việc |
|---|---|
| `FORMULA_ROLES = {BomLineRole.RAW_MATERIAL, BomLineRole.ADDITIVE}` | Vai 9, 10 |
| `formula_bom_ids_from_lines(...)` | Id bản có dòng vai 9, 10 từ dữ liệu **đã dựng** để trả (không truy vấn thêm) |
| `log_formula_views(db, user_id, bom_ids, via)` | Bỏ trùng; một câu đọc `now = db.scalar(select(func.now()))` và các `entity_id` đã có `formula_view` của `user_id` với `created_at >= now - 10 phút` trong tập (đồng hồ cơ sở dữ liệu, tránh lệch múi giờ giữa Python và MySQL); bỏ chúng; tối đa 100 bản (dòng cuối *và N bản khác*); `record_many(db, user_id, "bom", ids, "formula_view", ...)`, `db.commit()`. Lỗi: `rollback`, ghi log, không ném; phiên còn dùng được |

| Đường đọc (ghi) | Lấy dòng từ | `via` |
|---|---|---|
| `GET /api/boms/{id}` | Dòng của bản trong gói trả | *mở chi tiết* |
| `POST /api/boms/{id}/explode` | `ExplodeResult.lines` (`parent_bom_id`, `line_roles`) | *bung lượng* |
| `GET /api/products/{pid}/card` | Dòng của bản được chọn, chỉ khi trả dòng | *thẻ sản phẩm* |
| `GET /api/boms/where-used` | Bản cha có dòng vai 9, 10 trong kết quả | *tra ngược* |
| `GET /api/boms/{id}/print`, `/export` | Như in, xuất | *in*, *xuất tệp* |

| Đường ghi (miễn, lý do: đã có `bom_change` / `bom_status` và nhật ký thay đổi cùng lượt; trả lại chính bản người đó vừa có quyền sửa) | Tệp |
|---|---|
| `POST /api/boms`, `PATCH /{id}`, `PUT /{id}/lines` | `bom/controller.py` |
| `POST /{id}/revise`, `/activate`, `/set-default`, `/retire` (qua `_result`) | `bom/lifecycle_controller.py` |

Bài canh: quét `app/modules/bom/*controller*.py`, mọi hàm route gọi `serialize_bom_detail`, `get_product_card`, `explode_bom`, `where_used` phải có
tên trong `FORMULA_VIEW_ROUTES` (ghi) hoặc `FORMULA_VIEW_EXEMPT` (miễn kèm lý do); tệp ngoài `modules/bom` nhập một trong bốn hàm đó phải gọi
`log_formula_views` hoặc có tên trong danh sách miễn (nợ Kho không rơi thầm). Hiện chưa có người gọi ngoài.

`usage_profile/daily_sources.py` Q4 thêm `AuditLog.action != "formula_view"` (quyết 14).

## 6. In, xuất (P6-05, quyết 7)

| Đường | Quyền | Phạm vi | Ra | Nhật ký |
|---|---|---|---|---|
| `GET /api/boms/{id}/print?levels=1\|all&qty=` | `require("bom", "print")` + trong thân `bom.read` | `get_scoped(Bom, "bom", ..., "print")` | Dữ liệu phiếu B04: đầu phiếu, dòng (một tầng) hoặc `ExplodeResult` (mọi tầng, nhân theo `qty`); cảnh báo | `record(..., "print")` + `formula_view` |
| `GET /api/boms/{id}/export?levels=1\|all&qty=` | `require("bom", "export")` + `bom.read` | như trên, `"export"` | Excel (`core/export_xlsx.py`), `dinh-muc-<mã bản>.xlsx` | `tab_export_log` (`entity = "bom"`, `filter_summary` = mã bản, tầng, lượng) + `formula_view` |
| `GET /api/legal-names/export?<bộ lọc danh sách>` | `legal_name.export` | `apply_scope(..., "legal_name", ..., "export")` | Excel B10 theo đúng bộ lọc, thứ tự của `GET /api/legal-names`, tối đa 5.000 dòng (quá: 400 *thu hẹp bộ lọc*) | `tab_export_log` (`entity = "legal_name"`, `filter_summary` tối đa 2.000 ký tự) |

Tệp: `modules/bom/print_export_controller.py`, `modules/bom/print_export_service.py`; đường xuất tên pháp lý khai trong
`modules/legal_name/controller.py` **trên** `/{name_id}` (bẫy thứ tự đường, mục 11), thân dựng Excel ở tệp mới `modules/legal_name/export_service.py`.
`qty`: `Decimal`, `> 0`, `le` 10^9, tối đa 6 số lẻ; `levels` `Literal`. `tab_export_log` ghi theo khuôn `usage_profile/list_export.py`
(`file_id = 0`), cùng giao dịch với commit của `formula_view`.

## 7. Nơi được phép (P6-06, quyết 8, 9)

Module mới `backend/app/modules/allowed_processor/`: `service.py`, `controller.py`, `schema.py`.

`list_allowed_processors(db, product_ids, company_id=None) -> dict[int, AllowedProcessors]`:

| Trường | Nghĩa |
|---|---|
| `has_records` | Có ít nhất một hồ sơ đang dùng áp cho mã |
| `unrestricted` | Không hồ sơ nào áp, **hoặc** một hồ sơ áp không có dòng phạm vi nơi gia công |
| `processors` | `[{supplier_id, code, name, legal_record_id, record_no, relation_type, relation_label, expiry_state, is_renewing}]` |

Luật áp hồ sơ: dùng lại phần dựng hồ sơ và xét chiều `product`, `brand`, `company` của `legal_name/legal_check.py` (tách hàm dùng chung, không chép);
bỏ chiều `processor`. Tình trạng hạn lấy từ cùng hàm P3. Hai truy vấn cố định cho cả lô mã.

| Đường | Quyền | Ra |
|---|---|---|
| `GET /api/processors/options?q=&limit=50` | `require_any(bom.read, legal_name.read)` | `[{id, code, name}]` của nhà cung cấp `is_processor = 1`, `is_active = 1`; `q` `max_length=100`; `limit` 1 đến 50; xếp tên rồi `id` |
| `GET /api/allowed-processors?processor_id=&legal_name_id=&relation_type=&name_type=&biz_status=&page=&page_size=&sort_by=&sort_dir=` | `require_any(bom.read, legal_name.read)` | B12 lõi: dòng (nơi gia công, tên pháp lý, số hồ sơ, quan hệ, tình trạng hạn, ghi chú); nhóm `unrestricted_records` khi lọc theo tên. Xếp tại máy chủ theo `processor_name`, `legal_name`, `record_no` (`build_blank_last_order` + `with_stable_tiebreak`); khóa lạ 422; `page_size` tối đa 200 |
| `GET /api/products/{pid}/card` (đã có) | `product.read` | Thêm `allowed_processors` chỉ khi người xem có `bom.read` hoặc `legal_name.read` |

Cột `note` của dòng phạm vi bị che lúc ghi ở nhật ký thay đổi, nhưng đọc ở B12 với người có quyền là dữ liệu bình thường. BB-4: controller của module
mới khai miễn trừ ở `test_pham_vi_luat_bat_bien.py` với lý do *nhà cung cấp và tên pháp lý đều PUBLIC, cổng là `require_any`* (kiểm cấu trúc bài
trước: đếm chuỗi theo **tệp**).

## 8. Tách `legal_status` (P6-07, quyết 10)

`modules/product/status_controller.py`:

```
@router.post("/{pid}/status")  user=Depends(require_any(("product","write"), ("legal_name","write")))
  obj = get_scoped(db, Product, "product", pid, user, profile, "read")   # mã PUBLIC; 404 nếu không có
  changed = {tên trường gửi lên mà giá trị khác getattr(obj, tên)}
  "legal_status" in changed  -> cần legal_name.write
  "biz_status"/"design_status" in changed -> cần product.write
  thiếu -> 403 "Thiếu quyền <nhãn khóa> để đổi <tên trạng thái>"
  phần sau giữ nguyên (apply_status_change: 400 khi không gửi trường nào, ghi chú khi xấu hơn; commit; record "product_status")
```

Gửi lại nguyên giá trị không đòi quyền, không 403 oan khi màn gửi cả ba trường. Docstring sửa câu *gác `product.write` kể cả `legal_status`*. Không
đường ghi nào khác nhận `legal_status` (đã soát: PATCH, CSV, Excel không có).

## 9. Không gom `safe_record` (quyết 11)

Giữ `bom/write_guard.safe_record` và `product_supplier_code/journal.safe_record` như cũ. Việc ghi nhiều dòng một lần đi qua `record_many` (mục 5).

## 10. Tệp sửa, tạo (chủ sở hữu duy nhất: người làm P6)

| Loại | Tệp |
|---|---|
| Tạo | `core/change_log_read_policy.py`; `modules/product_history/{__init__,controller,service,parent_resolver,schema}.py`; `modules/allowed_processor/{__init__,controller,service,schema}.py`; `modules/bom/formula_view_log.py`, `print_export_controller.py`, `print_export_service.py`; `modules/legal_name/export_service.py`; `backend/scripts/kiem_san_pham_p6_mysql.py`, `backend/scripts/che_lai_nhat_ky_dinh_muc.py` |
| Sửa | `seed.py`; `core/action_catalog.py`; `core/audit.py`; `core/change_tracker.py`; `modules/system_log/service.py`; `modules/audit/controller.py`; `modules/bom/{controller,explode_controller,card_controller,card_service}.py`; `modules/product/status_controller.py`; `modules/legal_name/controller.py` (đường xuất), `modules/legal_name/legal_check.py` (tách hàm dùng chung); `modules/usage_profile/daily_sources.py`; `main.py` |
| Bài kiểm sửa | `test_san_pham_p1_xoa_va_trang_thai_cr809.py` (hàm `_client` cấp `product` rồi gửi `legal_status`: các ca dòng 36, 65 đến 68, tham số `("legal_status", 1)`: cấp thêm `legal_name.write` cho ca pháp lý, thêm ca chỉ `product.write` đổi `legal_status` ra 403); `test_san_pham_p3_kiem_phap_ly_cr812.py` (dòng 306: cấp thêm `legal_name.write`); `test_san_pham_p3_quyen_va_bang_cr812.py` (dòng 67) và `test_san_pham_p4_quyen_va_canh_cr814.py` (dòng 24): tập vai có khóa **bằng** `{admin, mfg_manager, mfg_bom_editor, mfg_legal, mfg_bom_viewer}`; `test_san_pham_p4_xoa_va_bang_cr814.py` (dòng 182 đến 186: che lúc ghi thành che lúc đọc); `test_bo_ma_hanh_dong_cr358.py` (`RECORD_FUNCS` thêm `record_many`); `test_pham_vi_luat_bat_bien.py` (BB-4: khai `allowed_processor/controller.py`); `test_canh_do_dai_o_chu_cr538.py` (schema mới) |
| Không đụng | `seed_prod.py`, `core/permissions.py`, `core/scoping.py`, `core/logging_policy.py`, `bom/write_guard.py`, `product_supplier_code/journal.py`, `frontend-v2/` |

Không tệp nào vượt 200 dòng (`card_service.py` 76, `bom/controller.py` 133 dòng hôm nay).

## 11. Bẫy đã soát trong mã (12/12/2026)

| Bẫy | Chỗ, cách tránh |
|---|---|
| Đường đọc giá trị nhật ký: `system_log.build_detail`; `audit/tasks.py` đóng gói lên kho ngoài; `capability/cycle_sources.py` đọc cột `status` | Bài canh danh sách trắng (mục 3.3) |
| Danh sách Nhật ký hệ thống trả câu hành động ở khóa `summary`, không phải `message` | `audit_message_for_viewer` nhận `(action, message)`, gọi trước `serialize_row` |
| `build_detail` trả `audit[]` cả khi không có `change_log.read` | Che câu ở mọi nhánh |
| Ô `search` của `/api/audit-logs` chạy `LIKE` trên `message` trước khi che: dò được mã bên họ | Loại hành động bị gác khỏi vế `message` (mục 3.3) |
| `legal_change` có số giấy, đọc được qua nhánh `is_system_admin` (`audit.read` / `setting.read`) | `READ_GATED_ACTIONS` |
| Dòng P4 đã `is_masked` báo *không đủ quyền* nhầm | `mask_reason` |
| `PUT /api/products/legal-name` ghi N dòng `product_legal_name` trong một lượt; lưu tính chất, duyệt cặp mã nhiều mã cùng dạng | Quy dòng con về cha (mục 4) |
| `record` flush mỗi dòng; 100 dòng là 100 vòng | `record_many`, một flush |
| `test_bo_ma_hanh_dong_cr358` quét theo tên hàm (`RECORD_FUNCS`) và sổ `DYNAMIC_ACTION_SITES` | Thêm `record_many` vào `RECORD_FUNCS`; không gom `safe_record` |
| `created_at` của nhật ký là `server_default now()` (đồng hồ MySQL) | Mốc chống lặp lấy `SELECT NOW()` |
| `usage_profile` Q4 đếm mọi dòng hành động của người | Loại `formula_view` |
| `seed_standard_roles` commit vai trước, quyền sau | Một giao dịch cho vai mới |
| Vòng `setdefault` chỉ với tới vai khai trước nó | Vị trí khai (mục 2); bài kiểm khóa ma trận |
| BB-4 đếm chuỗi phạm vi theo **từng tệp controller** | `product_history` gọi `get_scoped` thật; `allowed_processor` khai miễn trừ có lý do |
| `require_any` + phạm vi một khóa ra `false()` (P5) | `product_history` dùng đúng khóa của `object`; trạng thái mã đọc bằng `"read"` |
| `GET /api/legal-names/export` khớp nhầm `/{name_id}` (không `:int`, FastAPI 422) nếu khai sau | Khai trong `legal_name/controller.py` phía trên; ca `GET` ra Excel, `PATCH` / `DELETE` `/export` ra 405 / 422 không trúng nhầm |
| `tab_audit_log` chỉ có chỉ mục đơn (`entity`, `entity_id`, `request_id`, `created_at`) | (M-D) `EXPLAIN`; ngoại lệ chỉ mục (mục 1) |
| GET thành công không đệm thân trả về; POST thành công chỉ giữ tóm tắt id | Bung (POST) không lộ dòng qua nhật ký yêu cầu |

## 12. Tài liệu sửa cùng commit với mã

`doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (bảy đường mới, đường trạng thái mã đổi quyền, giới hạn đường lịch sử, trần `formula_view`, dòng `Mã
backend:`; chạy `dung_bang_api.py`); tệp 01 mục 9 (vai trò mẫu, che lúc đọc, nơi được phép gác `legal_name.read`), 15.1 điểm 34 trở đi (quyết 1
đến 14, câu chờ chốt 10), sửa điểm 12 và 27; tệp 02 B03, B12, B15 và **mục 6 điểm 5 (dòng 334)**; tệp 03 dòng F3 đến F10, F12; README phần Sản phẩm
hàng P6; `doc/tai-lieu-ky-thuat/nhat-ky-va-phien-dang-nhap.md` (che lúc đọc, chính sách đọc, `mask_reason`, người thiếu `change_log.read` vẫn thấy câu
đã che); `doc/tai-lieu-ky-thuat/phan-quyen/thiet-ke-phan-quyen.md` (bốn vai trò mẫu); `change-log.md`, `nhat-ky-task.md`.
