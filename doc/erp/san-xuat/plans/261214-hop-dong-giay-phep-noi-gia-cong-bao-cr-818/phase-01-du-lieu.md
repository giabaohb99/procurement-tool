# Phase 01: dữ liệu và máy chủ

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.2: mục 8 thay script nạp tệp phòng gửi bằng **nhập Excel cho phòng tự làm** (khung `import_tool`) và **dữ liệu giả cho dev**.

Kế hoạch: [plan.md](plan.md). Số quyết nói ở tệp này là số ở plan mục 6.

## 1. Tổng quan thay đổi

| Loại | Tên | Ghi chú |
|---|---|---|
| Sửa bảng (chỉ thêm cột) | `tab_contract` | Ba cột mới, mặc định không đổi gì dòng cũ |
| Bảng mới | `tab_supplier_license` | Giấy phép của nhà cung cấp, dùng cho nơi gia công |
| Bộ mã mới | `SupplierLicenseType` | `core/supplier_license_codes.py`, khai `status_catalog`, sinh `statuses.ts` |
| Ô cấu hình mới | `processor_expiry_warn_days` | `core/app_settings.py` + `modules/setting/service.py`, nhóm `system`, 1 đến 3650, trống là 90 |
| Loại đính kèm mới | `supplier_license` | `core/file_registry.py` (cha `supplier`), `core/attachment_scope.py` (lớp 2 theo nhà cung cấp) |
| Mô-đun mới | `backend/app/modules/processor_check/` | `expiry.py`, `license_service.py`, `license_controller.py`, `check_service.py`, `check_controller.py`, `due_service.py` |
| Migration | `procgc818` | Nối sau đầu hiện tại (`alembic heads` ngay trước commit) |
| Mã đối tượng nhập mới | `ImportModule.PROCESSOR_CONTRACT = 7`, `ImportModule.SUPPLIER_LICENSE = 8` | Dải 3 đến 9 dành cho nghiệp vụ; khai thêm ở `import-meta.ts` của frontend-v2 |
| Bộ chuyển nhập | `backend/app/modules/processor_check/license_import.py`, `contract_import.py` | Cắm vào `ADAPTERS` + `_MODULE_GUARDS` của `import_tool` |
| Dữ liệu giả | `doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json` | Vài nơi gia công giả, đủ các ca hạn |
| Script demo | `backend/scripts/seed_demo_processor_docs.py` | Nạp / gỡ dữ liệu giả trên dev |

**Không sửa** mã của `legal_name`, `allowed_processor`, `product`; chỉ gọi hàm công khai của chúng.

## 2. Bảng

### 2.1 `tab_contract`: ba cột thêm

| Cột | Kiểu | Mặc định | Ý nghĩa |
|---|---|---|---|
| `is_processing` | BOOL NOT NULL | `0` | Hợp đồng gia công (quyết 1) |
| `is_renewing` | BOOL NOT NULL | `0` | Đang làm thủ tục gia hạn / ký lại |
| `renewal_note` | VARCHAR(255) NOT NULL | `''` | Ghi chú gia hạn (ví dụ *đã gửi bản ký lại ngày 10/01*) |

Chỉ mục: `ix_tab_contract_processing (is_processing, end_date)` cho màn hạn và chuông.

Migration bước tích sẵn (quyết 2), chạy lại được:

```sql
UPDATE tab_contract c JOIN tab_supplier s ON s.code = c.party_code
SET c.is_processing = 1
WHERE c.party_type = 'supplier' AND s.is_processor = 1 AND c.is_processing = 0;
```

Ghi số dòng đã tích vào log. Lùi: bỏ chỉ mục rồi ba cột (không cần trả dữ liệu).

Schema: `ContractCreate` / `ContractUpdate` thêm ba trường, `renewal_note` khai `max_length=255` (luật trần đầu vào). Khi tạo mà thân
**không gửi** `is_processing` thì máy chủ tự đặt theo cờ `is_processor` của nhà cung cấp; gửi rõ `false` thì giữ `false`.

### 2.2 `tab_supplier_license` (mới)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BIGINT PK | |
| `supplier_id` | BIGINT NOT NULL, FK `tab_supplier.id` **RESTRICT** | Nơi gia công |
| `license_type` | SMALLINT NOT NULL | `SupplierLicenseType` |
| `license_name` | VARCHAR(255) NOT NULL `''` | Tên giấy khi loại là *Khác*, hoặc tên ghi trên giấy |
| `license_no` | VARCHAR(100) NOT NULL `''` | Số giấy |
| `issuer` | VARCHAR(255) NOT NULL `''` | Nơi cấp |
| `issued_date` | DATE NULL | Ngày cấp |
| `valid_to` | DATE NULL | Ngày hết hạn; trống + `is_perpetual = 0` là *thiếu ngày* |
| `is_perpetual` | BOOL NOT NULL `0` | Giấy không có hạn |
| `is_renewing` | BOOL NOT NULL `0` | Đang gia hạn |
| `renewal_note` | VARCHAR(255) NOT NULL `''` | |
| `replaces_id` | BIGINT NULL, FK `tab_supplier_license.id` **SET NULL** | Giấy cũ mà giấy này thay (quyết 6) |
| `note` | VARCHAR(500) NOT NULL `''` | |
| `is_active` | BOOL NOT NULL `1` | Giấy đang dùng; giấy đã được thay hoặc ngưng là `0` |
| `created_at/by`, `updated_at/by` | AuditMixin | |

Chỉ mục: `ix_supplier_license_supplier (supplier_id, is_active)`, `ix_supplier_license_valid_to (valid_to)`,
`ux_supplier_license_replaces (replaces_id)` **duy nhất** (một giấy chỉ bị thay một lần; MySQL cho nhiều NULL).

Ràng buộc ở service (không `CHECK`): `valid_to >= issued_date` khi cả hai có; năm trong 1990 đến 2100; `replaces_id` phải cùng
`supplier_id` và đang `is_active`.

### 2.3 Bộ mã `SupplierLicenseType` (bộ tạm, chờ phòng gửi loại đang theo dõi)

| Số | Nhãn | Xét hạn |
|---|---|---|
| 1 | Giấy chứng nhận đăng ký doanh nghiệp | Không (mặc định *không có hạn*) |
| 2 | Giấy chứng nhận đủ điều kiện sản xuất phân bón | Có |
| 3 | Giấy chứng nhận đủ điều kiện sản xuất thuốc bảo vệ thực vật | Có |
| 4 | Giấy chứng nhận hệ thống quản lý chất lượng (ISO, GMP) | Có |
| 5 | Giấy phép môi trường | Có |
| 6 | Giấy chứng nhận phòng cháy chữa cháy | Có |
| 9 | Khác (ghi tên ở `license_name`) | Có |

Số đã cấp không đổi, không dùng lại. Loại *không xét hạn* chỉ đặt sẵn `is_perpetual` khi tạo, người dùng sửa được.

## 3. Tình trạng hạn (quyết 7)

Một hàm thuần ở `processor_check/expiry.py`, dùng chung cho hợp đồng gia công và giấy phép, trả số của `LegalExpiryState`
(import từ `core/legal_codes.py`, không sửa tệp đó):

```text
expiry_state(valid_to, is_perpetual, is_renewing, today, warn_until) -> int
  is_perpetual                      -> VALID (1)
  valid_to trống                    -> MISSING_DATE (3)
  valid_to > warn_until             -> VALID (1)
  today <= valid_to <= warn_until   -> EXPIRING_SOON (2)
  valid_to < today và is_renewing   -> EXPIRED_RENEWING (4)
  valid_to < today                  -> EXPIRED (5)
days_left = valid_to - today (âm là đã quá), trống khi không có ngày
```

Kèm bản biểu thức SQL `expiry_state_expr(...)` cho màn hạn gộp và chuông; bài kiểm so hai bản trên cùng bộ ca (cách P3 làm với
`doc_state_expr` / `doc_state_value`). `today` là giờ Việt Nam (`vn_today()`), truyền làm tham số; `warn_until = today + N` với N đọc
**một lần** ở nơi gọi qua `read_processor_warn_days()` (kẹp 1 đến 3650, trống / 0 / hỏng thì 90).

Hợp đồng: `end_date` là chuỗi; đổi bằng `parse_contract_date(s)`; sai dạng coi như trống (*thiếu ngày*). Hợp đồng `signed = false`
hoặc `status` là `liquidated` / `cancelled` **không** tính là hợp đồng hiệu lực (quyết 10) nhưng vẫn hiện ở danh sách hợp đồng của
nơi gia công kèm nhãn.

Đường danh sách và chi tiết hợp đồng thêm ba trường **chỉ đọc** (thêm, không đổi trường cũ): `days_left`, `processor_expiry`
(chỉ có khi `is_processing`, theo ngưỡng 90), `processor_expiry_label`. Trường `expiry` cũ (ngưỡng 30) giữ nguyên.

## 4. Hàm kiểm dùng chung (HGP-08)

```text
check_processor(db, supplier_id, product_ids=[], company_id=None, on_date=None) -> ProcessorCheck
```

| Bước | Đọc | Ra cảnh báo |
|---|---|---|
| 1 Nơi gia công | `tab_supplier` theo id | Không tồn tại: 404 ở đường API. Không có cờ `is_processor`: dòng thông tin *nhà cung cấp chưa được đánh dấu là nơi gia công* |
| 2 Hợp đồng | Hợp đồng `is_processing = 1` của `party_code` nơi đó, chưa xóa mềm | Chọn hợp đồng tốt nhất (quyết 9). Không có: vàng *chưa có hợp đồng gia công còn hiệu lực*. Sắp hết: vàng *còn N ngày*. Hết hạn đang gia hạn: vàng. Hết hạn: đỏ. Chỉ có hợp đồng của công ty khác: vàng *đứng tên công ty khác* |
| 3 Giấy phép | `tab_supplier_license` đang dùng của nơi đó | Mỗi giấy sắp hết / hết hạn / thiếu ngày một dòng. Không có giấy nào: dòng thông tin (quyết 11) |
| 4 Pháp lý sản phẩm | `check_product_legal(db, product_ids, company_id, processor_id=supplier_id, today=on_date, warn_days=read_legal_warn_days())` | Mỗi mã có nhãn sắp hết hạn, hết hạn, thiếu giấy, không có hồ sơ áp: một dòng, lấy câu `warning` của P3 |
| 5 Nơi được phép | `list_allowed_processors(db, product_ids, company_id)` | Mã có giới hạn nơi làm mà nơi này không nằm trong danh sách: vàng *nơi gia công chưa có trong danh sách được phép của hồ sơ pháp lý* |

Kết quả:

```json
{
  "supplier": {"id": 12, "code": "GC-A", "name": "Nơi gia công A", "is_processor": true},
  "on_date": "2026-12-14",
  "level": "warn",
  "items": [
    {"group": "contract", "level": "warn", "code": "contract_expiring",
     "message": "Hợp đồng HD00041 hết hạn ngày 10/02/2027, còn 58 ngày",
     "ref": {"type": "contract", "id": 41}, "days_left": 58},
    {"group": "license", "level": "danger", "code": "license_expired",
     "message": "Giấy chứng nhận đủ điều kiện sản xuất phân bón số 123/GCN đã hết hạn ngày 01/12/2026",
     "ref": {"type": "supplier_license", "id": 7}, "days_left": -13}
  ]
}
```

- `level` tổng = mức cao nhất của các dòng: `ok` < `info` < `warn` < `danger`.
- `group`: `supplier`, `contract`, `license`, `product_legal`, `allowed_processor`. `code`: bộ cố định (bảng mã ở `check_service.py`
  và sinh sang TypeScript) để màn đơn lọc hay đếm, không dò chữ.
- **Không có giá trị nào làm chặn**: đường API luôn 200 khi đầu vào hợp lệ.
- Số truy vấn cố định: một nhà cung cấp, một hợp đồng, một giấy phép, hai của pháp lý (bất kể số mã); có bài đếm.
- Trần: tối đa 200 mã một lần (như `POST /api/legal-checks`), vượt thì 422.

## 5. Đường API

| Phương thức | Đường | Quyền | Mục đích |
|---|---|---|---|
| GET | `/api/suppliers/{sid}/licenses` | `supplier.read` | Giấy của một nhà cung cấp; `?include_inactive=true` lấy cả giấy đã thay |
| POST | `/api/suppliers/{sid}/licenses` | `supplier.write` | Thêm giấy |
| PATCH | `/api/supplier-licenses/{id}` | `supplier.write` | Sửa giấy đang dùng |
| POST | `/api/supplier-licenses/{id}/renew` | `supplier.write` | Gia hạn: thân là giấy mới; giấy cũ ngưng trong cùng giao dịch, khóa dòng giấy cũ (`with_for_update`) |
| POST | `/api/supplier-licenses/{id}/deactivate` | `supplier.write` | Ngưng giấy (ghi lý do vào `note`) |
| DELETE | `/api/supplier-licenses/{id}` | `supplier.delete` | Chỉ xóa được giấy chưa bị thay và chưa thay giấy nào; xóa kèm dây tệp |
| POST | `/api/processor-checks` | `supplier.read` | Hàm kiểm HGP-08 (thân: `supplier_id`, `product_ids`, `company_id`, `on_date`) |
| GET | `/api/processor-documents/due` | `supplier.read` **hoặc** `contract.read` | Màn hạn gộp HGP-06: phần hợp đồng chỉ có khi có `contract.read` (lọc `apply_scope`), phần giấy phép khi có `supplier.read` |

Đường cũ `/api/contracts*` chỉ thêm ba trường vào thân và ba trường đọc (mục 3); thêm tham số lọc `is_processing=true|false`,
`company_id`, giá trị mới của `expiry`: `renewing` (đang gia hạn), `no_end` (không có ngày hết hạn). Khi gửi kèm `is_processing=true`
thì `expiry=expiring_soon|valid` tính theo mốc 90; không gửi thì giữ mốc 30 như cũ. Bộ lọc của màn hạn gộp ở phase-02 mục 8.

Mọi đường mới có docstring tiếng Việt và `tags=["processor_check"]`; `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` dựng lại bằng
`dung_bang_api.py` (giữ đúng tệp của Sản xuất, `git restore` tệp phân hệ khác).

## 6. Chuông (HGP-07)

Sửa khối hợp đồng ở `alert/controller.py` **chỉ ở nhánh `is_processing`**: hợp đồng gia công dùng ngưỡng 90 và nhãn *HĐ gia công sắp
hết hạn: còn N ngày*; key giữ khuôn `contract:{id}:{mức}` để *Đánh dấu làm hết* cũ vẫn ăn. Hợp đồng đang gia hạn: vàng, không đỏ.
Thêm khối giấy phép (`supplier.read`), key `supplier_license:{id}:{mức}`; quá 3 giấy cùng một nơi thì gộp một dòng. Hợp đồng thường:
không đổi một chữ.

## 7. Nhật ký và xóa

- Bộ theo dõi tự động cho `tab_supplier_license`; hành động `supplier_license` (thêm, sửa, gia hạn, ngưng, xóa) ghi `record(...)` sau
  commit.
- Xóa nhà cung cấp còn giấy phép: chặn bằng khóa ngoài RESTRICT và câu báo *đang có N giấy phép* (thêm vào bộ đếm *đang được dùng*
  của nhà cung cấp; không 500).

## 8. Phòng tự nhập và dữ liệu giả

### 8.1 Nhập Excel cho phòng tự làm (HGP-09)

Dùng khung `import_tool` có sẵn (quyết 14): người dùng tải tệp ở hộp *Nhập Excel*, chọn *Chạy thử* hay *Ghi thật*, xem nhật ký
từng dòng ở trang chi tiết lô (`/api/imports/{bid}/logs`), *Ghi thật* từ lô chạy thử (`/commit`), *Hoàn tác* (`/revert`). Tệp mẫu tải
ở `/api/imports/template?module=...` có dòng tiêu đề, dòng hướng dẫn và ô chọn cho cột có bộ mã. Chỉ thêm hai bộ chuyển, không sửa thân
khung.

| Đối tượng | Sheet mẫu | Cột (dấu * là bắt buộc) | Khóa chống trùng | Luật riêng (`validate_row` / `apply_row`) |
|---|---|---|---|---|
| 7 *Hợp đồng gia công* | `Hop dong gia cong` | Mã hợp đồng *, Tên hợp đồng *, Mã nơi gia công *, Công ty ký (mã) *, Loại hợp đồng, Ngày bắt đầu, Ngày hết hạn, Đã ký (1/0), Đang gia hạn (1/0), Ghi chú gia hạn, Ghi chú | `code` | Nơi gia công phải là nhà cung cấp có trên hệ thống (lạ thì lỗi dòng); luôn ghi `is_processing = 1`, `party_type = supplier`, tên bên ký lấy theo mã như `_fill_party`; trùng mã đã có thì cập nhật (quyết 16), chạy thử ghi mức *cảnh báo* *đã có, sẽ cập nhật*; ngày sai dạng hoặc hết hạn trước ngày bắt đầu là lỗi dòng |
| 8 *Giấy phép nơi gia công* | `Giay phep` | Mã nơi gia công *, Loại giấy * (chọn từ danh sách nhãn), Tên giấy, Số giấy *, Nơi cấp, Ngày cấp, Ngày hết hạn, Không thời hạn (1/0), Đang gia hạn (1/0), Ghi chú | (nhà cung cấp, loại, số giấy) của giấy đang dùng | Loại *Khác* thì bắt buộc Tên giấy; không thời hạn thì bỏ ngày hết hạn; cùng nhà cung cấp và loại đã có giấy đang dùng **khác số** thì không tự thay: ghi giấy mới, cảnh báo dòng *nên dùng Gia hạn trên màn để nối giấy cũ* |

- Gác: `import.create` / `import.read` như mọi lô, cộng `_MODULE_GUARDS` (quyết 15): đối tượng 7 cần `contract.create` hoặc
  `contract.write`, hoàn tác cần `contract.write`; đối tượng 8 cần `supplier.write`, hoàn tác cần `supplier.write`.
- Hoàn tác: dòng tạo mới thì xóa (giấy phép đã gắn tệp hoặc đã được gia hạn thì `revert_blockers` từ chối cả lượt với câu rõ); dòng
  cập nhật hợp đồng thì trả giá trị cũ từ `ImportChange`.
- Trần: 2 000 dòng mỗi tệp (`max_rows`). Không đọc tệp quét; tệp đính kèm sau trên màn.
- Không viết script nạp dữ liệu thật: phòng tự làm, đội phần mềm không nhận tệp.

### 8.2 Dữ liệu giả cho dev (HGP-10)

Tệp `doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json`: tên và số đều bịa, mã mở đầu `DEMO-`. Ngày ghi bằng **số ngày
lệch so với ngày chạy** (`end_offset_days`, `valid_to_offset_days`) để ca không trôi (quyết 17). Bộ ca tối thiểu:

| Ca | Hợp đồng | Giấy phép |
|---|---|---|
| Còn xa hạn (trên 90 ngày) | có | có |
| Còn dưới 90 ngày | có | có |
| Đúng biên 90 ngày | | có |
| Đã hết hạn | có | có |
| Hết hạn, đang gia hạn | có (kèm ghi chú) | có |
| Thiếu ngày hết hạn | | có |
| Không thời hạn | | có (đăng ký doanh nghiệp) |
| Đã được thay (giấy cũ + giấy mới nối `replaces_id`) | | có |
| Chưa ký / đã thanh lý | có | |
| Đứng tên công ty khác | có | |
| Nơi gia công chưa có hợp đồng, chưa có giấy | một nơi | |

Script `backend/scripts/seed_demo_processor_docs.py <tệp.json> [--apply] [--remove]`:

- Mặc định chạy thử: in số nhà cung cấp, hợp đồng, giấy sẽ tạo. `--apply` mới ghi; chạy lại không tạo trùng (khóa theo mã `DEMO-`).
- Tạo nhà cung cấp giả (`is_processor = 1`), hợp đồng gia công, giấy phép; công ty ký lấy theo mã công ty có trên máy (tệp ghi
  `company_code`; `null` thì lấy công ty đầu tiên theo `id`, `__second__` thì lấy công ty thứ hai để dựng ca *đứng tên công ty khác*;
  không đủ công ty thì bỏ ca đó và in cảnh báo).
- `--remove` gỡ mọi dòng có mã `DEMO-` theo thứ tự giấy phép → hợp đồng → nhà cung cấp; in số dòng đã gỡ.
- Từ chối chạy khi `settings.APP_ENV == "prod"` (in câu báo, thoát mã 2). Không đính tệp quét giả.
- Bài kiểm (S): nạp tệp demo vào SQLite, kiểm từng ca ra đúng nhãn ở bảng trên; `--remove` xong còn 0 dòng `DEMO-`; chạy lại `--apply`
  không thêm dòng.

## 9. Bẫy đã biết (rút từ P1 đến P3, bao-CR-810)

- SQLite của bộ kiểm không ép khóa ngoài, không ép độ dài chuỗi, so ngày như chuỗi: ca khóa ngoài và ngày chạy thêm trên MySQL qua
  `TestClient`.
- `record(...)` tự commit: gọi sau commit chính, không gọi giữa lúc giữ khóa dòng.
- Không dùng `begin_nested` (SQLite của bộ kiểm không lùi savepoint đã nhả).
- Thêm loại đính kèm phải khai cả `file_registry.py` và `attachment_scope.py`, thiếu lớp 2 là lộ tệp theo id.
