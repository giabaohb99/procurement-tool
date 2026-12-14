# Phase 01: dữ liệu và máy chủ

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.6 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Đã duyệt (rà vòng 4), đang viết mã | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.5 (rà vòng 3): hai vai trò mẫu gán cùng nhau, thêm vai trò `processing_contract_owner` (mục 7, C8); đường `processor-flag` chỉ bật
(mục 2.4, S7); hàm lọc loại 7 chép đủ nhánh, bài canh ép đi qua hàm (mục 4.1, S8); hoàn tác kiểm phạm vi từng dòng (mục 9.1, S9);
chi tiết hợp đồng trả `can_edit` (mục 7, S10).

Kế hoạch: [plan.md](plan.md). Số quyết nói ở tệp này là số ở plan mục 6. Bản 0.3 sửa theo [báo cáo rà](reports/ra-ke-hoach.md) vòng 1
(C1 đến C6); bản 0.4 sửa theo vòng 2 (C7, S1 đến S6, G1, G3). Bảng đối chiếu từng điểm ở plan mục 10.

## 1. Tổng quan thay đổi

| Loại | Tên | Ghi chú |
|---|---|---|
| Sửa bảng (chỉ thêm cột) | `tab_contract` | Ba cột mới, mặc định không đổi gì dòng cũ. **Không** tích sẵn trong migration (C1: cờ nơi gia công trên prod toàn 0) |
| Bảng mới | `tab_supplier_license` | Giấy phép của nhà cung cấp, dùng cho nơi gia công |
| Khóa quyền mới | `supplier_license` | read, create, write, delete; theo skill `them-entity-moi`, đủ bảy sổ; `SCOPE_FIELDS` là `PUBLIC` (C3) |
| Bộ mã mới | `SupplierLicenseType` | `core/supplier_license_codes.py`, import ở `core/code_sets.py`, sinh `statuses.ts` |
| Ô cấu hình mới | `processor_expiry_warn_days` | `core/app_settings.py` + `core/config.py` + `modules/setting/service.py`, nhóm `system`, 1 đến 3650, trống là 90 |
| Loại đính kèm mới | `supplier_license` | `core/file_registry.py` (cha `supplier_license`, riêng tư), `core/attachment_scope.py` (tra có kiểm tồn tại) |
| Mô-đun mới | `backend/app/modules/processor_check/` | `model.py`, `schema.py`, `expiry.py`, `license_service.py`, `license_controller.py`, `contract_flag_service.py`, `check_service.py`, `check_controller.py`, `due_service.py` |
| Sửa khung nhập (nhỏ, chung) | `import_tool/controller.py` | Thêm bước gác `view` vào `_guard_module` cho xem lô, nhật ký, danh sách lô (C5) |
| Mã đối tượng nhập mới | `ImportModule.PROCESSOR_CONTRACT = 7`, `ImportModule.SUPPLIER_LICENSE = 8` | Dải 3 đến 9 dành cho nghiệp vụ; khai thêm ở `import-meta.ts` |
| Bộ chuyển nhập | `processor_check/contract_import.py`, `license_import.py` | Cắm vào `ADAPTERS` + `_MODULE_GUARDS` |
| Dữ liệu giả | `doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json` | Bốn nơi gia công giả, đủ các ca hạn |
| Script demo | `backend/scripts/seed_demo_processor_docs.py` | Nạp / gỡ dữ liệu giả, chỉ chạy được trên dev hay local (C6) |
| Migration | `procgc818` | Nối sau đầu hiện tại (`alembic heads` ngay trước commit) |

**Không sửa** mã của `legal_name`, `allowed_processor`, `product`; chỉ gọi hàm công khai của chúng.

## 2. Bảng

### 2.1 `tab_contract`: ba cột thêm

| Cột | Kiểu | Mặc định | Ý nghĩa |
|---|---|---|---|
| `is_processing` | BOOL NOT NULL | `0` | Hợp đồng gia công (quyết 1) |
| `is_renewing` | BOOL NOT NULL | `0` | Đang làm thủ tục gia hạn / ký lại |
| `renewal_note` | VARCHAR(255) NOT NULL | `''` | Ghi chú gia hạn (ví dụ *đã gửi bản ký lại ngày 10/01*) |

Chỉ mục: `ix_tab_contract_processing (is_processing, end_date)` cho màn hạn và chuông. Lùi: bỏ chỉ mục rồi ba cột.

Migration **không** tích sẵn (C1, D1): cờ `is_processor` sinh ở `sanpham809` (duoc-CR-809, **P1**), chưa ai bật, câu tích sẵn sẽ tích
0 dòng trên prod. Thay bằng đường đánh dấu trên màn (mục 2.4).

Schema `ContractCreate` / `ContractUpdate` thêm ba trường (`renewal_note` trần 255). Khi tạo mà thân **không gửi** `is_processing` thì
máy chủ tự đặt theo cờ `is_processor` của nhà cung cấp; gửi rõ `false` thì giữ `false`. Giao diện chỉ gửi trường này khi người dùng
đã chạm ô (N3: biểu mẫu CRUD gửi đủ trường, ô bên ký là ô chữ `party_code`).

### 2.2 `tab_supplier_license` (mới)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BIGINT PK | |
| `supplier_id` | BIGINT NOT NULL, FK `tab_supplier.id` **RESTRICT** | Nơi gia công |
| `license_type` | SMALLINT NOT NULL | `SupplierLicenseType` |
| `license_name` | VARCHAR(255) NOT NULL `''` | Tên giấy khi loại là *Khác* |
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
`ux_supplier_license_replaces (replaces_id)` **duy nhất**. Mọi cột chữ có trần ở schema và ở cột mẫu Excel (G7).

Ràng buộc ở service: `valid_to >= issued_date` khi cả hai có; năm 1990 đến 2100; loại *Khác* bắt buộc tên giấy; `replaces_id` cùng
`supplier_id` và giấy cũ đang dùng.

### 2.3 Bộ mã `SupplierLicenseType` (bộ tạm; loại lạ chọn *Khác*, phòng báo tên loại khi cần thêm mã)

| Số | Nhãn | Xét hạn |
|---|---|---|
| 1 | Giấy chứng nhận đăng ký doanh nghiệp | Không (mặc định *không có hạn*) |
| 2 | Giấy chứng nhận đủ điều kiện sản xuất phân bón | Có |
| 3 | Giấy chứng nhận đủ điều kiện sản xuất thuốc bảo vệ thực vật | Có |
| 4 | Giấy chứng nhận hệ thống quản lý chất lượng (ISO, GMP) | Có |
| 5 | Giấy phép môi trường | Có |
| 6 | Giấy chứng nhận phòng cháy chữa cháy | Có |
| 9 | Khác (ghi tên ở `license_name`) | Có |

### 2.4 Đường riêng cho phòng Sản xuất (C1, C3, C7, S2, S6)

Phòng có `contract.write` chỉ phạm vi `own` (hợp đồng mình tạo, mục 7), nên với hợp đồng Thu mua tạo, phòng đi ba đường riêng. Cả ba gác
`supplier_license.write`; hai đường hợp đồng thêm điều kiện hợp đồng nằm trong phạm vi **đọc** của người gọi
(`apply_scope(..., "contract", ..., "read")`), ngoài phạm vi là 404.

| Đường | Việc |
|---|---|
| `PATCH /api/contracts/{cid}/processing-flags` | Đổi `is_processing`, `is_renewing`, `renewal_note`, và **`end_date`** (gia hạn, C7) của một hợp đồng |
| `POST /api/suppliers/{sid}/processing-contracts/mark` | Đánh dấu cả các hợp đồng chưa tích của một nơi gia công (nút *Đánh dấu cả N*); trả số đã đánh dấu |
| `PATCH /api/suppliers/{sid}/processor-flag` | **Chỉ bật** `is_processor` của nhà cung cấp, không ghi cột nào khác (S2, S7). Schema `is_processor: Literal[True]`; gửi `false` là 422 *Tắt cờ nơi gia công ở biểu mẫu nhà cung cấp (cần quyền sửa nhà cung cấp)*. Tắt cờ đổi màn định mức (`bom/header_service.py`), ma trận nơi được phép (`allowed_processor/matrix_service.py`) và hồ sơ pháp lý của P1, P3, nên vẫn chỉ qua biểu mẫu, gác `supplier.write` như cũ. Đã bật rồi gọi lại: 200, không đổi gì |

Luật bắt buộc của mã (S6, V2.2):
- Mỗi đường một **schema riêng** chỉ các trường trên, `model_config = ConfigDict(extra="forbid")`: gửi `name`, `company_id`, `signed`,
  `party_code`... là 422. **Không** dùng lại `ContractUpdate` / `SupplierUpdate`, **không** vòng `setattr` theo `model_dump`, **không**
  gọi `_fill_party`.
- `end_date` chỉ nhận khi hợp đồng **đã có** `is_processing = 1` trước lời gọi; dạng `YYYY-MM-DD`, không sớm hơn `start_date`. Ghi
  `end_date` mới thì tự đặt `is_renewing = 0` (trừ khi thân gửi rõ `is_renewing`). Hợp đồng chưa có cờ mà gửi `end_date`: 422 *Chỉ
  sửa được ngày hết hạn của hợp đồng gia công*.
- `is_renewing = 1` trên hợp đồng `is_processing = 0` (sau khi áp thân): 422, để không đổi kết quả lọc `expiry=renewing` của Thu mua.
- Đường *mark* lọc phạm vi **ngay trong câu UPDATE** (`UPDATE ... WHERE party_type = supplier AND party_code = :code AND is_processing
  = 0 AND is_deleted = 0 AND <điều kiện apply_scope>`), không đếm trước rồi cập nhật theo nhà cung cấp trần; số trả về là `rowcount`.

Nhật ký: `record(..., "contract", id, "update", câu)` (ghi rõ ngày hết hạn cũ, mới khi gia hạn) và `record(..., "supplier", sid,
"update", "Đánh dấu nơi gia công")` sau commit. Đường `PATCH /api/contracts/{cid}` cũ vẫn nhận ba trường mới cho người được sửa hợp đồng
đó theo phạm vi của họ.

## 3. Tình trạng hạn (quyết 7)

Hàm thuần ở `processor_check/expiry.py`, tên động từ (G4): `compute_expiry_state(valid_to, is_perpetual, is_renewing, today,
warn_until)` trả số `LegalExpiryState` (import từ `core/legal_codes.py`, không sửa tệp đó):

```text
  is_perpetual                      -> VALID (1)
  valid_to trống                    -> MISSING_DATE (3)
  valid_to > warn_until             -> VALID (1)
  today <= valid_to <= warn_until   -> EXPIRING_SOON (2)
  valid_to < today và is_renewing   -> EXPIRED_RENEWING (4)
  valid_to < today                  -> EXPIRED (5)
days_left = valid_to - today (âm là đã quá), trống khi không có ngày
```

Bản SQL `expiry_state_expr(...)` cho màn hạn gộp, chuông, lọc và xếp. Hợp đồng: `end_date` là chuỗi; bản Python đổi bằng
`parse_contract_date`, bản SQL chỉ nhận chuỗi **đúng dạng** (dài 10, ký tự 5 và 8 là `-`), còn lại là *thiếu ngày* (N13), nên hai bản
cùng kết quả cả với dòng sai dạng. `today` là `vn_today()`; ngưỡng đọc **một lần** qua `read_processor_warn_days()`.

Hợp đồng **không tính là hiệu lực** (quyết 10, N7): `signed = false`, hoặc `status` là `expired` (người dùng đã đánh dấu), `liquidated`,
`cancelled`. Vẫn hiện trong danh sách hợp đồng của nơi gia công kèm nhãn.

Đường danh sách và chi tiết hợp đồng thêm các trường **chỉ đọc**: `is_processing`, `is_renewing`, `renewal_note`, `days_left`,
`processor_expiry` (chỉ có khi `is_processing`, theo ngưỡng 90), `processor_expiry_label`. Trường `expiry` cũ giữ nguyên.

**Lọc và xếp theo đúng nhãn đang hiện (N1):** tham số `expiry` và khóa xếp cột *Hiệu lực* (`sort_expressions._expiry_rank`) rẽ nhánh
`case(is_processing ...)`: dòng gia công tính theo mốc 90, dòng thường theo mốc 30 như cũ, **không phụ thuộc** chip lọc. Dòng thường ra
đúng kết quả cũ. Giá trị mới của `expiry`: `renewing` (hết hạn và `is_renewing`), `no_end` (không có ngày hết hạn). Tham số mới:
`is_processing=true|false` (nhánh riêng như `signed`, không vào `FILTERABLE`, G6), `company_id`.

Hợp đồng cũ tính hạn bằng `datetime.now()` (giờ máy chủ), phần mới bằng `vn_today()`: từ 0 đến 7 giờ sáng hai trường có thể lệch một
ngày. Không sửa phần cũ (G8), ghi ở plan mục 4.

## 4. Hàm kiểm dùng chung (HGP-08)

```text
check_processor(db, user, supplier_id, product_ids=[], company_id=None, on_date=None) -> dict
```

| Bước | Đọc | Ra cảnh báo |
|---|---|---|
| 1 Nơi gia công | `tab_supplier` theo id | Không tồn tại: 404. Chưa có cờ `is_processor`: dòng thông tin `supplier_not_processor` |
| 2 Hợp đồng | Hợp đồng `is_processing = 1` của `party_code` nơi đó, `party_type = supplier`, chưa xóa mềm | Chọn hợp đồng tốt nhất (quyết 9). Không có hợp đồng hiệu lực: vàng `contract_missing` (câu nói rõ có hợp đồng chưa ký / đã thanh lý nếu có). Sắp hết: vàng `contract_expiring`. Hết hạn đang gia hạn: vàng `contract_renewing`. Hết hạn: đỏ `contract_expired`. Chỉ có hợp đồng của công ty khác: vàng `contract_other_company`. Hợp đồng có `company_id = 0`: thông tin `contract_company_unknown` (N7) |
| 3 Giấy phép | `tab_supplier_license` đang dùng của nơi đó | Mỗi giấy sắp hết / hết hạn / đang gia hạn / thiếu ngày một dòng. Không có giấy nào: thông tin `license_none` (quyết 11) |
| 4 Pháp lý sản phẩm | `product_ids` lọc qua `apply_scope(..., "product", ..., "read")`; `check_product_legal(db, ids, company_id, processor_id=supplier_id, today=on_date, warn_days=read_legal_warn_days(), detail=True)`, rồi **bỏ giấy loại 7** (mục 4.1) | Mỗi mã nhãn **1 và 4 đến 8** (`ProductLegalDisplay`: 1 thiếu giấy tờ, 4 sắp hết hạn, 5 thiếu ngày, 6 hết hạn đang gia hạn, 7 hết hạn, 8 không hồ sơ áp dụng) một dòng `product_legal_*` |
| 5 Nơi được phép | `list_allowed_processors(db, ids, company_id, warn_days=read_legal_warn_days())` | Mã có giới hạn nơi làm mà nơi này không nằm trong danh sách: vàng `processor_not_allowed` |

**Quyền (C2, A1 chốt):** đường gác `supplier.read`.
- Phần pháp lý sản phẩm: người **có** `legal_name.read` nhận câu đầy đủ của P3 (loại giấy, số giấy, số hồ sơ). Người **không có** chỉ
  nhận nhãn và câu chung (*Mã HH0101: pháp lý sản phẩm sắp hết hạn*), không số giấy, không số hồ sơ, `ref` trống.
- Phần nơi được phép: chỉ trả khi có `bom.read` hoặc `legal_name.read` (cùng cổng `GET /api/allowed-processors`); thiếu thì một dòng
  thông tin `legal_hidden` *Không đủ quyền xem nơi được phép của hồ sơ pháp lý*.
- Hợp đồng ngoài phạm vi công ty của người gọi (không có `contract.read`, hoặc có mà `apply_scope` loại): câu không kèm mã hợp đồng
  (*Có hợp đồng gia công đứng tên công ty khác, còn hạn tới 10/02/2027*), `ref` trống (N6). Cùng luật cho dải tình trạng ở tab giấy phép.

**Một nguyên nhân một dòng (N4):** mã mà `check_product_legal` ra nhãn 8 *chưa có hồ sơ áp dụng* chỉ vì chiều nơi gia công
(`excluded_by == ["processor"]`) **và** bước 5 ra `processor_not_allowed` thì chỉ giữ dòng `processor_not_allowed`.

Kết quả:

```json
{
  "supplier": {"id": 12, "code": "DEMOGCA", "name": "Nơi gia công A (giả)", "is_processor": true},
  "on_date": "2026-12-14",
  "level": "warn",
  "items": [
    {"group": "contract", "level": "warn", "code": "contract_expiring",
     "message": "Hợp đồng DEMOHD02 hết hạn ngày 10/02/2027, còn 58 ngày",
     "ref": {"type": "contract", "id": 41}, "days_left": 58}
  ]
}
```

- `level` tổng = mức cao nhất của các dòng: `ok` < `info` < `warn` < `danger`.
- `group`: `supplier`, `contract`, `license`, `product_legal`, `allowed_processor`. `code`: bộ cố định khai ở `check_service.py`.
- **Không có giá trị nào làm chặn**: luôn 200 khi đầu vào hợp lệ.
- Số truy vấn **không tăng theo số mã** (N5): có trần cố định (nhà cung cấp, hợp đồng, giấy phép, lọc phạm vi mã, một của pháp lý, tối
  đa hai của nơi được phép); bài kiểm so số truy vấn với 1 mã và 200 mã.
- Trần 200 mã một lần, vượt thì 422.

### 4.1 Bỏ giấy loại 7 khỏi nhóm pháp lý sản phẩm (quyết 18)

Hạn hợp đồng gia công chỉ lấy từ `tab_contract`. P3 không có tham số bỏ loại giấy, và CR này không sửa mã P3, nên `check_service`
lọc trên kết quả `detail=True`:
- Mã nào không có giấy `doc_type = 7` (`LegalDocType.PROCESSOR_CONTRACT`) trong các hồ sơ áp dụng: dùng nguyên `display`, `warning`
  của P3.
- Mã có giấy loại 7: bỏ các giấy đó khỏi từng hồ sơ, tính lại tình trạng hồ sơ bằng `record_state` (hàm công khai của P3), rồi chọn
  nhãn trong một hàm nhỏ `_drop_processor_contract_docs(check, drop_types)` ở `check_service.py`, chú thích nguồn luật là
  `legal_check._assemble`. Hàm chép **đủ mọi nhánh** của `_assemble`, đúng thứ tự xét của P3, không chỉ bước *nhãn = tình trạng + 2*:
  1. mã **chưa có hồ sơ nào** (danh sách hồ sơ rỗng, gồm cả mã chưa gắn tên pháp lý): nhãn trạng thái tay của mã (`legal_status`),
     không câu. Xét **trước** nhánh 2 (S13);
  2. có hồ sơ mà không hồ sơ nào áp dụng (`excluded_by`): nhãn 8, câu *chưa có hồ sơ áp dụng (loại bởi: ...)* kê chiều theo thứ tự P3;
  3. có hồ sơ áp dụng nhưng mọi hồ sơ tình trạng 0 (ví dụ hồ sơ **chỉ có** giấy loại 7, bỏ đi thì không còn giấy): rơi khỏi nhóm chọn,
     dùng nhãn trạng thái tay của mã;
  4. còn lại: hồ sơ áp dụng chọn bằng `min` theo khóa **(tình trạng, `record_no`)** (hai hồ sơ cùng tình trạng thì lấy hồ sơ số nhỏ
     hơn), nhãn = tình trạng + 2, có câu khi nhãn từ 4 *sắp hết hạn* trở lên;
  5. cuối hàm, áp **mọi nhánh**: nhãn 1 *thiếu giấy tờ* mà chưa có câu thì câu *Mã đang được đánh dấu thiếu giấy tờ pháp lý*.
  Câu giấy xấu nhất chép đúng `_worst_document_sentence` (S13): chọn giấy bằng `max` theo khóa (tình trạng, ngày hết hạn **sớm nhất**,
  ngày trống xếp cuối); tên = nhãn loại giấy + số giấy; tiền tố *Giấy* **bỏ** khi nhãn loại đã mở đầu bằng *Giấy*; bốn mẫu câu theo
  tình trạng; đuôi *(hồ sơ số N)*. Che theo quyền như bảng trên. Ở bản `detail`, `valid_to` đã là chuỗi ISO nên không gọi lại được
  `_worst_document_sentence` (cần `date`); hàm đổi chuỗi về ngày trước khi lập câu. `legal_status` của mã lấy kèm khi lọc phạm vi mã ở
  bước 4 (cùng truy vấn), không thêm truy vấn theo mã.
- Bài kiểm canh (S8, S13): ép **mọi** mã đi qua `_drop_processor_contract_docs` với `drop_types` rỗng (không bỏ giấy nào) trên các mã
  đủ nhãn **1 và 4 đến 8** và đủ năm nhánh trên, gồm ba mã: một mã chưa có hồ sơ nào; một mã có hai hồ sơ áp dụng cùng tình trạng;
  một hồ sơ có hai giấy cùng tình trạng khác ngày hết hạn. Kết quả phải **trùng** `check_product_legal` (bắt lệch khi P3 đổi luật).
  Thêm các ca có giấy loại 7: hồ sơ có loại 7 cùng giấy khác; hồ sơ **chỉ có** loại 7 (phase-03 C24, C25).
- Khi P3 thêm tham số bỏ loại giấy thì xóa hàm này (plan quyết 18, cột *Nếu đổi*).

## 5. Đường API

| Phương thức | Đường | Quyền | Mục đích |
|---|---|---|---|
| GET | `/api/suppliers/{sid}/licenses` | `supplier_license.read` | Giấy của một nhà cung cấp; `?include_inactive=true` lấy cả giấy đã thay |
| POST | `/api/suppliers/{sid}/licenses` | `supplier_license.create` | Thêm giấy |
| PATCH | `/api/supplier-licenses/{id}` | `supplier_license.write` | Sửa giấy đang dùng; đánh dấu *đang gia hạn* cũng đi đường này |
| POST | `/api/supplier-licenses/{id}/renew` | `supplier_license.write` | Gia hạn: giấy cũ ngưng trong cùng giao dịch, khóa dòng giấy cũ |
| POST | `/api/supplier-licenses/{id}/deactivate` | `supplier_license.write` | Ngưng giấy (ghi lý do vào `note`) |
| DELETE | `/api/supplier-licenses/{id}` | `supplier_license.delete` | Chỉ giấy lẻ (chưa thay, chưa bị thay); xóa kèm dây tệp |
| PATCH | `/api/contracts/{cid}/processing-flags` | `supplier_license.write` + phạm vi đọc hợp đồng | Mục 2.4 (ba cột mới + `end_date`) |
| POST | `/api/suppliers/{sid}/processing-contracts/mark` | `supplier_license.write` + phạm vi đọc hợp đồng | Mục 2.4 |
| PATCH | `/api/suppliers/{sid}/processor-flag` | `supplier_license.write` | Mục 2.4, chỉ **bật** `is_processor` |
| POST | `/api/processor-checks` | `supplier.read` | Hàm kiểm HGP-08 |
| GET | `/api/processor-documents/due` | `supplier_license.read` **hoặc** `contract.read` | Màn hạn gộp HGP-06 (mục 5.1) |

Đường cũ `/api/contracts*` chỉ thêm trường (mục 3). Mọi đường mới có docstring tiếng Việt, `tags=["processor_check"]`;
`doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` dựng lại bằng `dung_bang_api.py`.

### 5.1 Màn hạn gộp

Tham số: `q` (mã hợp đồng, số giấy, tên nơi gia công), `state` (lặp được; mặc định *cần chú ý* = sắp hết, thiếu ngày, đang gia hạn, hết
hạn), `kind` (`contract` | `license` | `license:<số loại>`), `supplier_id`, `company_id` (chỉ áp dòng hợp đồng), `within_days` (mặc
định ô cấu hình), `page`, `size`, `sort_by`, `sort_dir`. Phần hợp đồng chỉ có khi có `contract.read` (lọc `apply_scope`), phần giấy phép
khi có `supplier_license.read`. Trả thêm bốn số đếm cho bốn ô số đầu màn. Xếp mặc định ngày hết hạn tăng dần, ô trống cuối, khóa phụ
`id`. Không có xuất Excel (D5).

Giấy pháp lý sản phẩm (N11): người có `legal_name.read` thấy thêm nhóm *Giấy pháp lý sản phẩm* trên màn; giao diện gọi đường có sẵn
`GET /api/legal-documents/expiring` (P3), máy chủ của CR này không gộp. Giao diện **bỏ các dòng `doc_type = 7`** trước khi hiện (quyết 18,
không xin đổi API); số đếm của nhóm này đếm sau khi bỏ.

## 6. Chuông (HGP-07)

Khối hợp đồng ở `alert/controller.py`: nhánh `is_processing` dùng ngưỡng 90, nhãn *HĐ gia công sắp hết hạn: còn N ngày*. Hết hạn mà
đang gia hạn dùng mức riêng trong key: `contract:{id}:renewing` (N8), để người đã ẩn dòng *sắp hết hạn* vẫn thấy dòng mới. Thêm khối
giấy phép (`supplier_license.read`), key `supplier_license:{id}:{warn|renewing|danger}`. Không gộp dòng (D2). Hợp đồng thường: không
đổi một chữ. Thẻ Tổng quan `contract_expiring` vẫn 30 ngày (G9, ghi ở plan mục 4).

## 7. Quyền và giao quyền (C3, C7)

Khóa `supplier_license` (read, create, write, delete), khai đủ bảy sổ theo skill `them-entity-moi`; `SCOPE_FIELDS` là `PUBLIC`
(giấy phép là hồ sơ của nhà cung cấp, nhà cung cấp cũng `PUBLIC`). Loại đính kèm `supplier_license` cha là khóa này, riêng tư.

Bảng quyền mỗi dòng là một cặp (vai trò, entity) với **một** phạm vi chung cho mọi hành động (`role/model.py`; seed khai
`entity: ([hành động], phạm vi)`), nên một vai trò không mang được *`contract` read, create phạm vi công ty* cùng *`contract` write phạm
vi `own`* (C8). Tách thành **hai vai trò mẫu**, quản trị gán **cùng nhau** cho người phòng Sản xuất; quyền hợp theo từng vai trò
(`_grant_scope_condition` lấy phạm vi của vai trò có hành động đó), nên đọc, tạo theo công ty, sửa chỉ hợp đồng mình lập.

| Vai trò mẫu (`STD_ROLES` ở `seed.py`) | Nhận thêm |
|---|---|
| `stock_coordinator` (Điều phối kho, có sẵn) | `supplier_license` read, create, write; `contract` read, create phạm vi `company` |
| `stock_manager` (Quản lý sản xuất, có sẵn) | `supplier_license` read, create, write, delete; `contract` read, create phạm vi `company` |
| `processing_contract_owner` (**mới**), tên *Sản xuất — Sửa hợp đồng mình lập* | **Chỉ** `contract` write phạm vi `own` |
| `admin` | đủ (như mọi khóa) |

Vai trò mới **không cần entity mới** (dùng `contract` có sẵn); khai một mục trong `STD_ROLES` cạnh bốn vai trò Kho, kèm chú thích
bao-CR-818. Tên vai trò chỉ xuất hiện ở `seed.py`, nhưng trong tệp đó có **hai chỗ** phải khai (S12): mục `STD_ROLES` và một dòng
`ROLE_DESCRIPTIONS["processing_contract_owner"]` = *Sửa hợp đồng gia công do chính mình lập; gán kèm vai trò Kho sản xuất* (seed điền
qua `fill_role_description`; màn vai trò theo bao-CR-428 dựa vào câu mô tả). Không giao `contract.delete` cho vai trò nào của phòng.

Ghi cho người viết mã: thêm khóa `supplier_license` làm đỏ bốn bài đếm `len(ENTITIES) == 97` (`test_pham_vi_khai_du_b07.py`,
`test_san_pham_p4_quyen_va_canh_cr814.py`, `test_san_pham_p5_quyen_api_cr815.py`, `test_san_pham_p6_vai_tro_mau_cr816.py`): **nâng số**
lên 98 theo skill `them-entity-moi`, không bỏ bài. `can_edit` dùng chung đúng điều kiện của `_in_scope(..., "write")` ở
`contract/controller.py` để nút và đường `PATCH` không lệch nhau.

Phạm vi `own` của `contract` là `created_by = người gọi` (`SCOPE_FIELDS["contract"]` có khóa `owner`, `core/scoping.py`). Hệ quả, kiểm
lại khi viết mã:
- Người có cả hai vai trò: tạo hợp đồng (màn, Excel) trong công ty mình; sửa chỉ hợp đồng mình lập.
- Hợp đồng Thu mua tạo: phòng chỉ đọc (trong công ty) và đi ba đường riêng ở mục 2.4.
- Chỉ có vai trò Kho, thiếu vai trò mới: tạo được, không sửa được (kể cả hợp đồng mình lập), HDSD nhắc quản trị gán đủ hai vai trò.
- Thu mua không bị ảnh hưởng (vai trò Thu mua giữ nguyên).
- Có `contract.create` thì phòng cũng tạo được hợp đồng không gia công (bỏ tích ô); không chặn (luật linh hoạt), HDSD ghi phòng chỉ nhập
  hợp đồng gia công (G7).

Giao diện biết được sửa hay không qua trường **`can_edit`** (S10): `GET /api/contracts/{cid}` trả thêm `can_edit` (bool, tính bằng
`apply_scope(..., "contract", user, "write")` trên đúng hợp đồng đó, một truy vấn `exists`); chỉ thêm trường, không đổi trường cũ.
Danh sách không trả trường này (bấm dòng mới mở chi tiết, D16). Nút *Sửa* trên chi tiết hiện khi `can_edit = true`.

Nhập Excel cần thêm `import` read, create, delete; vai trò mẫu Sản xuất **không** tự nhận (quản trị gán khi phòng bắt đầu nhập),
ghi ở bài HDSD. Seed không ghi đè phân quyền đã sửa trên prod: khi lên prod, A1 hỏi chủ dự án trước khi bật `SEED_FORCE_SYNC` hay gán tay.

## 8. Nhật ký và xóa

- Giấy phép: thêm, sửa, gia hạn, ngưng, xóa ghi `record(..., "supplier", supplier_id, "create" | "update" | "delete", câu)` sau commit.
- Xóa nhà cung cấp còn giấy phép: `supplier/service.count_references` đếm thêm *giấy phép nơi gia công*, câu báo thay cho lỗi khóa ngoài.

## 9. Phòng tự nhập và dữ liệu giả

### 9.1 Nhập Excel (HGP-09)

Dùng khung `import_tool` (quyết 14). Có **sửa thân khung ở mức nhỏ, chung mọi đối tượng** (C5, S5): thêm bước `view` vào
`_guard_module`:
- `_guard_module(..., "view")` **trả qua** khi đối tượng không khai `view` (cùng khuôn bước `file` hiện có), nên đối tượng cũ y cũ.
- Gọi ở `GET /api/imports/{bid}` và `GET /api/imports/{bid}/logs`.
- `GET /api/imports`: loại các lô thuộc đối tượng mà người xem thiếu quyền `view` **ngay trong câu SQL, trước `q.count()`**
  (`import_tool/service.py` đếm rồi mới phân trang; lọc sau khi lấy trang sẽ sai tổng và ra trang rỗng). Cách làm: tính tập mô-đun
  người xem được xem (mô-đun không khai `view` luôn được), thêm `WHERE module IN (...)`.
- `distinct_creators` (danh sách người tạo cho ô lọc) lọc cùng tập mô-đun đó (G3).
- Thêm mô-đun 7, 8 vào `_SUBSYSTEM_MODULES` (phân hệ Sản xuất) để lọc theo phân hệ ra đúng.
- Bài kiểm nhập Nhân sự, định mức bao bì, danh mục cũ phải xanh nguyên (K27).

| Bước | Đối tượng 7 *Hợp đồng gia công* | Đối tượng 8 *Giấy phép nơi gia công* |
|---|---|---|
| `create` (tải lên, ghi thật) | `contract.create` **hoặc** `supplier_license.write`; từng dòng gác lại theo loại dòng (bên dưới) | `supplier_license.create` |
| `revert` | Như `create` (cộng `import.delete` của lớp khung) | `supplier_license.delete` (cộng `import.delete`) |
| `file` (tải tệp gốc) | `contract.read` | `supplier_license.read` |
| `view` (xem lô, nhật ký) | `contract.read` | `supplier_license.read` |

**Đối tượng 7, hợp đồng gia công (quyết 16, C4, C7, A1 chốt):**
- Cột: Mã hợp đồng *, Tên hợp đồng *, Mã nơi gia công *, Công ty ký (mã) *, Loại hợp đồng, Ngày bắt đầu, Ngày hết hạn, Đã ký (1/0),
  Đang gia hạn (1/0), Ghi chú gia hạn, Ghi chú. Trần độ dài theo cột của bảng.
- **Dòng mới (mã chưa có)**: cần `contract.create`, thiếu thì lỗi dòng *Bạn chưa được tạo hợp đồng mới*. Tạo hợp đồng `is_processing = 1`,
  `party_type = supplier`, tên bên ký lấy theo mã (`_fill_party`), `created_by` là người nhập; kiểm phạm vi tạo của dòng
  (`apply_scope(..., "contract", ..., "create")` sau `flush`), ngoài phạm vi là lỗi dòng.
- **Dòng trùng mã đúng một hợp đồng chưa xóa mềm**: cần `supplier_license.write` và hợp đồng trong phạm vi **đọc**; **chỉ đổi ba cột
  mới và `end_date`** (`end_date` chỉ đổi khi ô trong tệp có giá trị và khác giá trị đang có). Tên, công ty ký, loại, ngày bắt đầu, đã ký,
  ghi chú giữ nguyên dù ô trong tệp khác; chạy thử ghi *chỉ đánh dấu gia công, không đổi nội dung hợp đồng* (kèm *ngày hết hạn: cũ → mới*
  khi đổi). Ngoài phạm vi đọc: lỗi dòng.
  - **Luật ngày hết hạn dùng chung với nút Gia hạn hợp đồng** (rà mã cụm 3, C1 C2): cả hai lối gọi một hàm
    `contract_flag_service.apply_new_end_date`. Ngày hết hạn phải từ ngày bắt đầu trở đi (sai là lỗi dòng, hợp đồng giữ nguyên);
    ngày đổi mà ô *Đang gia hạn* bỏ trống thì bỏ cờ đang gia hạn và ghi chú gia hạn cũ (đã ký lại xong); ngày không đổi thì giữ.
  - *Đang gia hạn* = 1 mà hợp đồng không có ngày hết hạn (dòng mới hay mã đã có) là lỗi dòng (N3).
  - **Cố ý khác đường riêng** (N1): bộ nhập bật cờ gia công VÀ đổi `end_date` trong cùng một dòng, kể cả hợp đồng chưa đánh
    dấu; đường `processing-flags` chỉ cho đổi `end_date` khi hợp đồng đã có cờ trước lời gọi (C7). Đây là quyết 16 và K23 (b),
    lượt rà sau không bắt lại.
  - Mỗi hợp đồng tạo hay đánh dấu có một dòng nhật ký thao tác *Nhập Excel lô #N: ...* (N2); chạy thử không ghi.
- **Mã trùng nhiều hợp đồng**: lỗi dòng, không chọn bừa. Hợp đồng đã xóa mềm không được dò.
- Hoàn tác (S3):
  - Dòng cập nhật: trả lại **bốn cột** (ba cột mới, `end_date`) về giá trị chụp lúc ghi.
  - Dòng tạo mới: **xóa mềm** (`mark_deleted`), **không xét `delete_block_reason`** (hợp đồng gia công nhập vào phần lớn đã ký và đang
    hiệu lực, xét hàm đó thì gần như không hoàn tác được), với điều kiện: do chính lô tạo, chưa sửa sau lô, chưa có tệp, và **trạng
    thái ký không đổi sau lô** (đã ký từ lúc nhập vẫn hoàn tác được; chưa ký lúc nhập mà sau đó được ký thì không). Cách hiểu câu A1
    *chỉ hoàn tác được khi hợp đồng chưa ký* ghi ở plan mục 10.2.
  - `revert_blockers` từ chối **cả lượt** khi có một dòng vi phạm: hợp đồng bị sửa sau lô (`updated_at` mới hơn lúc ghi lô), có tệp
    đính kèm, trạng thái ký đổi sau lô, hoặc **dòng ngoài phạm vi của người bấm hoàn tác** (S9; khung `revert` chỉ gác `import.delete`
    và cổng mô-đun, không xét người tạo lô): dòng tạo mới phải nằm trong `apply_scope(..., "contract", user, "write")`, dòng cập nhật
    phải trong phạm vi **đọc** và người bấm có `supplier_license.write`. Câu báo nêu mã hợp đồng và lý do (*ngoài phạm vi của bạn*).
    Như thế người phòng Sản xuất công ty A không hoàn tác được lô có hợp đồng công ty B, cũng không xóa mềm hợp đồng người khác lập.
- Tắt `allow_delete` và `template_action_col` (không có cột *Hành động* xóa theo mã).

**Đối tượng 8, giấy phép:**
- Cột: Mã nơi gia công *, Loại giấy * (ô chọn nhãn), Tên giấy, Số giấy *, Nơi cấp, Ngày cấp, Ngày hết hạn, Không thời hạn (1/0), Đang gia
  hạn (1/0), Ghi chú. Khóa chống trùng (nhà cung cấp, loại, số giấy) của giấy đang dùng: trùng thì cập nhật giấy đó.
- Loại *Khác* bắt buộc Tên giấy; không thời hạn thì bỏ ngày hết hạn; cùng nhà cung cấp và loại đã có giấy đang dùng **khác số** thì ghi
  giấy mới kèm cảnh báo *nên dùng Gia hạn trên màn để nối giấy cũ*.
- Hoàn tác: dòng tạo xóa (kèm dây tệp); `revert_blockers` từ chối cả lượt khi giấy đã gắn tệp, đã được gia hạn, bị sửa sau lô, hoặc
  nằm ngoài phạm vi `apply_scope(..., "supplier_license", user, "delete")` của người bấm (S9). `supplier_license` là `PUBLIC` nên hôm
  nay điều kiện này luôn qua; vẫn gọi để khi đổi phạm vi khóa này thì hoàn tác tự đúng.
- Trần 2 000 dòng mỗi tệp. Không đọc tệp quét.

Không viết script nạp dữ liệu thật: phòng tự làm, đội phần mềm không nhận tệp.

### 9.2 Dữ liệu giả cho dev (HGP-10)

Tệp JSON: tên và số đều bịa, mã mở đầu `DEMO` **viết liền** (G17: `DEMOGCA`, `DEMOHD01`). Ngày ghi bằng số ngày lệch so với ngày chạy.

| Ca | Hợp đồng | Giấy phép |
|---|---|---|
| Còn xa hạn (trên 90 ngày) | có | có |
| Còn dưới 90 ngày | có | có |
| Đúng biên 90 ngày | | có |
| Đã hết hạn | có | có |
| Hết hạn, đang gia hạn | có (kèm ghi chú) | có |
| Thiếu ngày hết hạn | | có |
| Không thời hạn | | có (đăng ký doanh nghiệp) |
| Đã được thay | | có |
| Chưa ký / đã thanh lý | có | |
| Đứng tên công ty khác | có | |
| Nơi gia công chưa có hợp đồng, chưa có giấy | một nơi | |

Script `backend/scripts/seed_demo_processor_docs.py <tệp.json> --db <tên DB> [--apply] [--remove]`:

- **Chặn bằng danh sách trắng (C6), áp cho cả `--apply` và `--remove`:** chỉ chạy khi `APP_ENV == "dev"`, hoặc `APP_ENV` rỗng **và**
  `DEV_MODE` bật (máy local). Bắt buộc `--db` khớp tên DB đang nối (`settings.DB_NAME`) và **từ chối** khi tên đó là tên DB prod (hằng
  trong script: `procurement`). Sai một điều kiện thì in câu báo, thoát mã 2, không ghi gì. Câu báo nói rõ **cách sửa** (G1): *Chạy
  lại với --db <tên DB đang nối, xem DB_NAME trong .env>*; khi tên đang nối trùng tên DB prod (máy local để mặc định `procurement`
  theo `.env.example`): *Máy local đang dùng tên DB giống prod; đổi DB_NAME trong .env sang tên khác (ví dụ procurement_local) rồi
  chạy lại*.
- Mặc định chạy thử: in số dòng sẽ tạo. `--apply` mới ghi; chạy lại không tạo trùng.
- Tạo nhà cung cấp giả (`is_processor = 1`), hợp đồng gia công, giấy phép; công ty ký theo `company_code` (`null` là công ty đầu tiên
  theo `id`, `__second__` là công ty thứ hai; thiếu thì bỏ ca, in cảnh báo). Ô cấu hình khác 90 thì in cảnh báo ca biên 90 sẽ trôi (G16).
- `--remove`: gỡ giấy phép (kèm dây tệp) → hợp đồng `DEMO` (xóa cứng, chỉ dữ liệu giả) → nhà cung cấp `DEMO`. Nhà cung cấp còn tham
  chiếu theo `count_references` (người thử đã lập khảo sát, đơn trên dev) thì **bỏ qua và báo**, không lỗi khóa ngoài, không để mồ côi (N14).

## 10. Bẫy đã biết

- SQLite của bộ kiểm không ép khóa ngoài, không ép độ dài chuỗi, so ngày như chuỗi: ca khóa ngoài và ngày chạy thêm trên MySQL.
- `record(...)` tự commit: gọi sau commit chính, không gọi lúc giữ khóa dòng.
- Không dùng `begin_nested` trong mã mới.
- Thêm loại đính kèm phải khai cả `file_registry.py` và `attachment_scope.py`, thiếu lớp 2 là lộ tệp theo id.
- `alert/controller.py` dùng `datetime.now()` cho khối cũ; khối mới dùng `vn_today()`.
