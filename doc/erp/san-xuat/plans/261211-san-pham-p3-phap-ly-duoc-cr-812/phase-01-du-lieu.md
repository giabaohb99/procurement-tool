# Phase 01. Dữ liệu và luật ghi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 11/12/2026 | anh Được (NSU231) | Hiệu lực — anh Được duyệt 11/12/2026; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-812-san-pham-p3-phap-ly |

Thuộc [kế hoạch P3](plan.md). Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) mục 4.0, 4.1, 4.8, 5, 6.8, 8, 9, 10.2, 10.3 (T7), 11.4, 11.5;
bản chạy được [01-schema.sql](../../san-pham/du-lieu/chay-thu/01-schema.sql) (năm bảng pháp lý) và [03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py)
(hàm 3). Cột và kiểu **lấy đúng tệp 01 mục 4.8**, tệp này không chép lại; chỉ ghi chỗ phải quyết khi viết mã.

## 1. Bộ mã (`backend/app/core/legal_codes.py`, tệp mới)

Chín bộ theo tệp 01 mục 5, số đúng như thiết kế (không đổi, không tái dùng): `LegalCategory`, `LegalBizStatus`, `LegalOwnership`, `LegalSupplyMode`,
`LegalDocType`, `LegalRelation`, `LegalPartyRole`, `LegalExpiryState` (0 đến 5, số lớn hơn là xấu hơn), `ProductLegalDisplay` (0 đến 8). Mỗi bộ
`IntEnum` + `register(CodeSet(...))`; thêm **một dòng** `from app.core import legal_codes` ở `core/code_sets.py`; chạy `scripts/gen_status_ts.py`
sinh `frontend-v2/src/shared/constants/statuses.ts` (chỉ thêm). Hằng phụ: `NO_EXPIRY_DOC_TYPES = {3, 4}` (chứng nhận, công bố hợp quy không ngày hết
là còn hạn; số 5 *thông báo tiếp nhận* **có** xét hạn, chủ dự án chốt 10/12).

`ProductLegalStatus` (0, 1, 2) đã có ở `product_codes.py` từ P1, giữ nguyên.

## 2. Bảng (module mới `backend/app/modules/legal_name/`)

Năm model trong `model.py`, khai ở `core/all_models.py`; `AuditMixin`; khóa chính BIGINT. `model.py` **chỉ import `core.base_model`** (như
`product/model.py`), khóa ngoài sang `tab_product`, `tab_company`, `tab_supplier`, `tab_product_brand` viết bằng chuỗi; nhờ vậy `product/legal_name_sync.py`
import `LegalName` ở đầu tệp không tạo vòng import (`core/database.py` nạp `sync_rules.py` lúc khởi động). Tệp dưới 200 dòng mỗi tệp:
`model.py`, `schema.py`, `schema_record.py`, `name_service.py`, `record_service.py` (hồ sơ, bên, phạm vi), `document_service.py`, `product_link_service.py`
(gắn tên cho mã), `legal_check.py` (hàm 6.8), `expiry_service.py` (T7), `file_links.py` (dọn dây tệp), `references.py` (sổ chặn xóa),
`controller.py` (tên), `record_controller.py`, `document_controller.py`, `check_controller.py`.

| Bảng | Khóa ngoài | Chỉ mục (mục 10.2) | Ghi chú khi viết mã |
|---|---|---|---|
| `tab_legal_name` | | unique `code`, unique `name`, `category` | `search_text` 800 dựng bằng sự kiện mapper `before_insert` / `before_update` của **riêng** lớp này: `fold(name + " " + active_ingredient)` cắt 800 |
| `tab_legal_record` | `legal_name_id` CASCADE; `invoice_in_company_id` -> `tab_company` RESTRICT | `(legal_name_id, record_no)`, unique `source_ref`, `biz_status` | `source_ref` NULL được (nhiều NULL không đụng unique ở cả MySQL và SQLite) |
| `tab_legal_record_party` | `legal_record_id` CASCADE; `company_id`, `supplier_id` RESTRICT | `(legal_record_id, party_role)`, `company_id`, `supplier_id` | |
| `tab_legal_document` | `legal_record_id` CASCADE; `supplier_id` RESTRICT | `(legal_record_id, doc_type)`, `valid_to` | |
| `tab_legal_record_scope` | `legal_record_id` CASCADE; `brand_id` -> `tab_product_brand`, `company_id`, `supplier_id`, `product_id` -> `tab_product` RESTRICT | năm chỉ mục đơn | `CHECK ck_legal_scope_one`: `(brand_id IS NOT NULL) + (company_id IS NOT NULL) + (supplier_id IS NOT NULL) + (product_id IS NOT NULL) = 1` (rà cổng 2 đã đo: MySQL nhận cùng `RESTRICT`, chèn dòng không đối tượng báo 3819). **Không** đổi bốn khóa ngoài này sang `SET NULL` / `CASCADE`: MySQL cấm cột trong `CHECK` mang hành động tham chiếu (lỗi 3823) |

Model khai `relationship(cascade="all, delete-orphan")` từ tên xuống hồ sơ, từ hồ sơ xuống bên, giấy tờ, phạm vi, song song với `ondelete="CASCADE"`
(tệp 01 mục 4.0): xóa luôn qua ORM để bộ theo dõi ghi từng dòng con; **cấm** `query.delete()` trên năm bảng này (bài canh soi mã, phase-03).

`tab_product.legal_name_id` (P1: BIGINT NULL, chỉ mục `ix_tab_product_legal_name`, không khóa ngoài) thêm `ForeignKey("tab_legal_name.id",
ondelete="RESTRICT")` ở `product/model.py`. Chỉ mục sẵn có đỡ khóa ngoài, không tạo thêm (đã đo: gắn khóa ngoài không sinh chỉ mục mới).

Schema: mọi `String(n)` nhận từ người dùng có `max_length` (`name` 255, `code` 50, `active_ingredient` 500, `note` 500 / 255, `party_name` 255,
`doc_no` 100, `renewal_note` 255, `document_url` 500, `source_ref` 100); ngày là `date` (422 khi sai); danh sách bên tối đa 50, phạm vi tối đa 200,
mã gắn tên tối đa 500, mã kiểm tối đa 200 (`max_length` ở schema, luật `backend-input-limits.md`). `document_url` chỉ nhận chuỗi rỗng hoặc bắt đầu
`http://` / `https://` (422 khác đi; P9 hiện thành liên kết, chặn kiểu `javascript:`). Khai các schema ghi ở `test_canh_do_dai_o_chu_cr538.py`.

### 2.1 Migration `phaply812` (một tệp viết tay, không import `app`, khuôn `sanpham811`)

Chạy lại được; mỗi bước kiểm tồn tại trước khi làm; log `phaply812 bước N xong`; biến `PHAPLY812_DUNG_SAU_BUOC=N` chỉ dùng khi kiểm.

| Bước | Việc |
|---|---|
| 1 đến 5 | Tạo năm bảng theo thứ tự cha trước (tên, hồ sơ, bên, giấy tờ, phạm vi); mỗi bảng một câu `create_table` gồm khóa ngoài, chỉ mục và `CHECK` (bảng có rồi thì chỉ bù chỉ mục thiếu) |
| 6 | **Dọn mồ côi**, viết thành hàm thuần `_clear_orphan_legal_name_ids(conn) -> int` nhận kết nối (để (S) kiểm riêng): đếm `tab_product.legal_name_id IS NOT NULL AND NOT IN (SELECT id FROM tab_legal_name)`; lớn hơn 0 thì `UPDATE ... SET legal_name_id = NULL` đúng các dòng đó, log số đếm và tối đa 50 id mã (quyết 5). Không có dòng nào thì bỏ qua |
| 7 | Gắn khóa ngoài nếu chưa có. **Dò theo cặp (cột, bảng được trỏ)** `(("legal_name_id",), "tab_legal_name")` bằng `insp.get_foreign_keys`, dùng lại khuôn `_fk_names` / `have_fk` của `sanpham809`, không dò theo tên (DB dựng bằng `create_all` + `stamp head` có tên khóa tự sinh). Trước DDL, trên MySQL: `SET SESSION lock_wait_timeout = 60` (mặc định một năm: một giao dịch dài giữ `tab_product` làm `start.prod.sh` treo chứ không lỗi). Hết hạn thì lỗi, chạy lại được; docstring ghi cách gỡ: `SHOW PROCESSLIST`, tìm giao dịch giữ khóa, dừng nó rồi khởi động lại `api` |

Lùi: bỏ khóa ngoài `legal_name_id` (dò theo cột như trên; **giữ** chỉ mục của P1, bỏ chỉ mục đỡ khóa ngoài trước là lỗi 1553); rồi bỏ phạm vi, giấy tờ,
bên, hồ sơ, tên; thứ chưa có thì bỏ qua. Không có dữ liệu ban đầu, không có dấu phiên bản ở `tab_setting` (tránh bẫy N3 của P2).

**Ngưỡng sắp hết hạn** khai ba chỗ: `core/config.py` `LEGAL_EXPIRY_WARN_DAYS: int = 180`; `core/app_settings.REGISTRY` khóa `legal_expiry_warn_days`
(int); `modules/setting/service.py` `FIELDS` thêm một ô theo khuôn `labor_contract_warn_days` (`group: "system"`, `type: "int"`, `min: 1`, `max: 3650`,
nhãn *Báo giấy pháp lý sắp hết hạn trước (ngày)*, gợi ý *Để trống = 180*). Màn Lưu gửi mọi ô nên ô trống phải được nhận (như các ô sẵn có).

## 3. Luật ghi

### 3.1 Tên pháp lý (`name_service.py`)

| Việc | Luật | Quyền |
|---|---|---|
| Tạo | `name` không rỗng; trùng tên sau `normalize_name_key` -> 400 (kiểm trước, vì MySQL `utf8mb4_unicode_ci` coi khác dấu là trùng còn SQLite thì không); `code` trống thì sinh: mở rộng `slugify` / `make_unique_code` của P2 bằng hai tham số `sep="-"`, `upper=True` (mặc định giữ hành vi P2), mã mặc định `LN`; `code` gõ tay trùng (so `fold`) -> 400; `category` thuộc bộ mã | `legal_name.create` |
| Sửa | Đổi tên kiểm trùng như trên; đổi tên **lan xuống** chữ `legal_name` của mọi mã trỏ id này (mục 3.4) | `legal_name.write` |
| Ngưng | `is_active = false`: tên ẩn ở ô chọn (P9); không ảnh hưởng hàm kiểm (quyết 6) | `legal_name.write` |
| Xóa | Còn mã trỏ (`tab_product.legal_name_id`) -> 400 nêu số mã (sổ `legal_name` ở `references.py`); không thì dọn dây tệp của mọi giấy (mục 3.6), xóa qua ORM, hồ sơ và bảng con đi theo; commit bằng `commit_or_conflict` | `legal_name.delete` |

### 3.2 Hồ sơ, bên, phạm vi (`record_service.py`)

**Luật khóa (B1).** Engine chạy REPEATABLE-READ và mỗi yêu cầu đã đọc người dùng, quyền, bản ghi cha ở bước xác thực **trước** khi vào service, nên ảnh
chụp đã lập. Khóa dòng cha rồi đọc thường vẫn thấy ảnh cũ. Vì vậy **mọi câu đọc dùng để tính ghi đều là đọc khóa** (`select(...).with_for_update()`):
dòng cha, `MAX(record_no)`, bộ bên / phạm vi hiện có. Lấy kết quả khóa dòng cha, `None` thì 404 trước khi đọc gì thêm.

- **Hồ sơ:** tạo dưới tên (`POST /api/legal-names/{id}/records`); khóa dòng tên bằng đọc khóa, rồi `select(func.max(LegalRecord.record_no))
  .where(legal_name_id == id).with_for_update()`; `record_no = max + 1`. Bộ mã đúng số; `invoice_in_company_id` có thật và đang dùng khi **đặt
  mới**. Không khóa duy nhất nào theo bên nhận (hai hồ sơ cùng tên, cùng bên nhận hợp lệ). Xóa hồ sơ: dọn dây tệp các giấy rồi xóa ORM.
- **Bên** (`PUT /api/legal-records/{rid}/parties`, cả bộ theo phần chênh, quyết 9): đọc khóa dòng hồ sơ, rồi đọc khóa các dòng bên của hồ sơ; phần tử
  có `id` phải thuộc hồ sơ này (khác -> 400); `party_role` thuộc bộ mã; `party_name` trống mà có `company_id` / `supplier_id` thì chép tên từ danh mục;
  cả ba trống -> 400. Công ty, nhà cung cấp phải đang dùng **chỉ khi đặt mới**; dòng cũ gửi lại nguyên giá trị thì bỏ qua kiểm (bẫy N2 của P2).
- **Phạm vi** (`PUT /api/legal-records/{rid}/scopes`, cùng khuôn, cùng luật khóa): mỗi dòng **đúng một** trong `brand_id`, `company_id`, `supplier_id`,
  `product_id` (400, cơ sở dữ liệu chặn thêm bằng `CHECK`); không trùng dòng trong cùng hồ sơ (cùng chiều, cùng id) -> 400 (khóa duy nhất không chặn
  được vì NULL); `supplier_id` phải là nhà cung cấp có `is_processor` khi đặt mới (400; luật kế hoạch thêm, P7 phải bật cờ trước khi nạp);
  `relation_type` khác 0 chỉ cho dòng nơi gia công (400). Thương hiệu, mã phải có thật.
- **Gom truy vấn (N8):** kiểm *có thật, đang dùng* gom id theo từng chiều rồi một truy vấn `IN` mỗi chiều (công ty, nhà cung cấp, thương hiệu, mã);
  số truy vấn của một `PUT` không tăng theo số dòng.
- Không có phần tử nào đổi thì không ghi gì. Có đổi: commit (`commit_or_conflict`) rồi một dòng `legal_change` (mục 3.7).

### 3.3 Giấy tờ (`document_service.py`)

| Việc | Luật |
|---|---|
| Thêm | `doc_type` thuộc bộ mã; `valid_to` không trước `valid_from` (400, luật 21); `is_perpetual` thì `valid_to` được trống; `supplier_id` có thật |
| Gia hạn | Thân thêm có `replaces_id`: đọc khóa giấy đó, phải thuộc **cùng hồ sơ**, đang dùng; trong cùng giao dịch đặt `is_active = false` cho giấy cũ (tệp 01: gia hạn xong là thêm dòng mới và ngưng dòng cũ) |
| Sửa | Như thêm; sửa `is_renewing`, `renewal_note` tự do |
| Xóa | Dọn dây tệp `legal_document` của giấy rồi xóa ORM |

Ngày không phải ngày (ô *x* trên sheet) là việc của script P7 (giấy không ngày, chữ vào `note`); API chỉ nhận ngày hợp lệ.

### 3.4 Gắn tên cho mã và đồng bộ chữ

**Đường gắn** `PUT /api/products/legal-name` (`product_link_service.py`): thân `{product_ids: [..] (1 đến 500), legal_name_id: int | null}`; gác
`legal_name.write`; mã lấy bằng `apply_scope` của `product` (PUBLIC, nhưng giữ cửa; mọi tài khoản có `product.read`); id lạ -> 400 nêu số id không có;
tên phải có thật (ngưng vẫn gắn được, câu trả kèm cảnh báo). Commit rồi mỗi mã đổi thật ghi một dòng `product_legal_name` (`record(...,
commit=False)` trong vòng, một commit cuối); mã không đổi không ghi. Đường định tuyến không va `/{pid}` (router sản phẩm không có `PUT /{pid}`, rà cổng 2
đã soát).

**Đồng bộ ở bộ `before_flush` của P1** (đúng với tám đường ghi). `sync_rules.py` đã 306 dòng nên luật mới nằm ở tệp mới `product/legal_name_sync.py`,
`sync_rules.py` chỉ thêm hai lời gọi:

| Trường hợp | Kết quả |
|---|---|
| `legal_name_id` mới hoặc đổi sang id khác NULL | `session.get(LegalName, id)`; không có -> 400 *Không có tên pháp lý với id ...*; `legal_name` = tên |
| `legal_name_id` về NULL | Giữ chữ `legal_name` cũ (quyết 4; **khác** `_sync_pair` của đơn vị, phân loại, nơi id về trống xóa luôn chữ) |
| Chỉ chữ `legal_name` đổi, mã đang có id | Chép lại chữ theo tên của id (id thắng, không 400). Nhập Excel danh mục: thêm một dòng **cảnh báo** vào nhật ký lô (cơ chế `counts["warning"]` sẵn có của `catalog_import.py`) *Mã đã gắn tên pháp lý, chữ giữ theo danh mục* (G6) |
| Chỉ chữ đổi, mã không có id | Giữ chữ, **không** tự tra id (tệp 01 mục 4.1) |
| `LegalName.name` đổi trong phiên | Lan xuống `legal_name` của mọi mã trỏ id đó, vòng ORM (khuôn lan tên đơn vị). Trần dự kiến: dữ liệu thật trung bình khoảng 21 mã mỗi tên, tên lớn nhất vài trăm; ca (M) đo 1.000 mã, quá 1 giây thì đổi sang `UPDATE` gom kèm một dòng nhật ký tóm tắt (N9) |

Điều kiện thoát sớm của `_before_flush` thêm: phiên có `LegalName` bị sửa. Mã không đụng `legal_name_id` / `legal_name` thì không truy vấn gì thêm.
Tra cứu bọc `no_autoflush` (đã có).

### 3.5 Chặn xóa, hoàn tác lô, gộp công ty (luật 1 và mục 11.5)

| Bảng cha | Chỗ trỏ mới | Đăng ký ở |
|---|---|---|
| Mã | `tab_legal_record_scope.product_id` | `product/service.count_references`: thêm một mục đếm theo **id** (tra id từ mã như khuôn nhà cung cấp). Cả năm đường xóa đều qua hàm này (nút, xóa nhiều, CSV hạ xuống ngưng, Excel, hoàn tác lô) |
| Nhà cung cấp | bên, giấy tờ, phạm vi | `supplier/service.count_references` (khuôn bao-CR-810) |
| Công ty | bên, phạm vi, `tab_legal_record.invoice_in_company_id` | `legal_name/references.py`: `register("company", ...)`; `main.py` import tệp này lúc khởi động (khuôn `stock/references.py`) |
| Thương hiệu hàng hóa | phạm vi | `register("product_brand", ...)` cùng tệp |
| Tên pháp lý | `tab_product.legal_name_id` | `register("legal_name", "Tên pháp lý", ...)` |

- **Commit khi xóa mã (G1):** nút xóa (`product/service.delete_product`) và xóa nhiều (`product/controller.py`) đổi `db.commit()` sang `commit_or_conflict`
  để lỗi khóa ngoài lọt (chạy đua với thêm dòng phạm vi) thành 400. CSV và Excel đã bọc từng dòng trong savepoint có bắt lỗi; ca kiểm xác nhận.
- **Hoàn tác lô Công ty / Nhà cung cấp (G2):** adapter Excel của hai danh mục ở `import_tool/catalog_import.py` thêm `revert_blockers`: Công ty dùng
  `reference_revert_blockers("company", Company)` sẵn có (đọc sổ `reference_guard`, gồm cả Kho và pháp lý); Nhà cung cấp thêm một hàm chặn gọi
  `supplier/service.count_references` (Nhà cung cấp không dùng sổ chung).
- **Gộp công ty (G7):** `company/merge_service.py` tự dò cột có chữ `compan` nên `invoice_in_company_id`, `company_id` của bên và phạm vi được chuyển;
  nhưng có thể sinh hai dòng phạm vi (hoặc bên) trùng cùng hồ sơ, cùng công ty. Thêm nhánh xử lý riêng như `tab_department_company`: dòng nào hồ sơ đã có
  công ty giữ thì xóa dòng của bản trùng, còn lại thì chuyển; ghi vào docstring của tệp đó.

### 3.6 Tệp đính kèm (mục 11.4, F11)

| Chỗ | Sửa |
|---|---|
| `core/file_registry.FILE_POLICY` | `"product_artwork": ("product", _DOC \| _IMG, 50)`, `"product_certificate": ("product", _DOC \| _IMG, 50)`, `"legal_document": ("legal_name", _DOC \| _IMG, 50)` |
| `PRIVATE_ENTITIES` | thêm `legal_document` (bản quét giấy pháp lý, cùng lý do `dossier`) |
| `core/attachment_scope.parent_records` | `product_artwork`, `product_certificate` -> `Product, [entity_id]`; `legal_document` -> `LegalDocument` **có kiểm tồn tại** (khuôn `customs_pesticide`: giấy đã xóa thì 404) |
| `product/service.delete_product_links` | xóa dây của **ba** loại: đổi `FileLink.entity == ENTITY` thành `FileLink.entity.in_(("product", "product_artwork", "product_certificate"))` |
| `legal_name/file_links.py` | `delete_document_links(db, doc_ids)`: xóa `FileLink` loại `legal_document` của các giấy; gọi ở xóa giấy, xóa hồ sơ, xóa tên (trước khi ORM xóa) |

Ảnh đại diện ở danh sách mã vẫn lọc `FileLink.entity == "product"` (`product/controller.py`), không đổi.

### 3.7 Nhật ký và hành động mới (`core/action_catalog.py`)

`legal_change` *Đổi hồ sơ pháp lý* (ghi `record(db, uid, "legal_name", name_id, "legal_change", <tóm tắt>)` mỗi lần lưu hồ sơ, bên, giấy, phạm vi có
đổi) và `product_legal_name` *Gắn tên pháp lý cho mã*. `record(...)` mặc định tự commit (`core/audit.py`): gọi **sau** commit của lần lưu, hoặc
`commit=False` khi còn trong giao dịch, để không nhả khóa dòng giữa chừng (G11). Bộ theo dõi thay đổi tự ghi từng dòng của năm bảng (điều kiện: ghi ORM
từng dòng, sửa theo id).

## 4. Hàm kiểm pháp lý (`legal_check.py`, mục 6.8)

```
check_product_legal(db, product_ids, company_id=None, processor_id=None, today=None, warn_days=180, detail=False) -> dict[int, LegalCheck]
LegalCheck: display (ProductLegalDisplay), label, warning (câu tiếng Việt, rỗng khi còn hạn / không áp dụng),
            records (khi detail: từng hồ sơ: id, record_no, state, applies, excluded_by [chiều], documents [loại, số, ngày hết, state, is_renewing])
```

- **Ngưỡng (N2):** hàm **không** đọc sổ cấu hình; `warn_days` là tham số. Controller (và P4, yêu cầu sản xuất) gọi `read_legal_warn_days()` một lần,
  ngoài phần tính: đọc `app_settings.get("legal_expiry_warn_days")`, kẹp về `[1, 3650]`, giá trị 0 hay lỗi thì về 180. Bài kiểm truyền thẳng tham số,
  không đụng bộ nhớ đệm cấu hình.
- Một biểu thức tình trạng giấy dựng ở **một** hàm Python `doc_state_expr(today, warn_until)` dùng chung cho hàm kiểm, phần chi tiết và T7. Mở đầu bằng
  *không có dòng giấy thì trả NULL* (bẫy `LEFT JOIN` của mục 6.8). `warn_until = today + timedelta(days=warn_days)`; còn hạn khi `valid_to > warn_until`
  (biên 181 ngày còn hạn, 180 sắp hết), sắp hết khi `valid_to >= today`, quá hạn có `is_renewing` là 4, còn lại 5; vô hạn là 1; không `valid_to`
  thì loại 3, 4 là 1, loại khác là 3.
- Hồ sơ: `COALESCE(MAX(state), 0)` trên giấy `is_active` của hồ sơ `is_active`. Chọn hồ sơ: điều kiện phạm vi bốn chiều viết bằng `EXISTS` đặt
  thẳng trong `SUM(CASE ...)`, `MIN(CASE ...)` (không `LATERAL`). Chiều mã luôn có giá trị; chiều thương hiệu lấy `product.brand_id` (NULL là dùng
  chung: bỏ qua chiều); công ty, nơi làm theo tham số.
- **Ba số của mỗi mã (N1), đúng `03-truy-xuat.py`:** `n_rec` = số hồ sơ đang dùng của tên; `n_app` = số hồ sơ áp cho mã, **đếm cả hồ sơ không giấy**;
  `best` = `MIN(state)` **chỉ trên hồ sơ áp có `state > 0`** (hồ sơ không giấy không được lấn hồ sơ hết hạn).
- Hiện trên mã (bước 4): không id hoặc `n_rec = 0` -> `legal_status`; `n_app = 0` -> 8; `best` trống (hồ sơ áp đều không giấy) -> `legal_status`;
  còn lại `best + 2`. `legal_status` không bao giờ bị ghi bởi hàm này.
- **Số truy vấn cố định**: một truy vấn gom cho mọi `product_ids`; `detail=True` thêm đúng hai (hồ sơ kèm cờ áp dụng, giấy tờ của các hồ sơ đó).
- Câu cảnh báo (mục 6.8: nói rõ giấy nào): với 4 đến 7 là giấy xấu nhất của hồ sơ tốt nhất (*loại giấy, số, hết hạn ngày dd/mm/yyyy, hồ sơ số*);
  với 8 là các chiều đã loại (*nơi làm ngoài phạm vi của các hồ sơ*). Không bao giờ ném lỗi chặn.
- *Hôm nay* mặc định `core/vn_time.vn_today()`; tham số `today` chỉ cho bài kiểm.

Đường đọc `POST /api/legal-checks` (thân `{product_ids (1 đến 200), company_id?, processor_id?, detail: bool}`), gác `legal_name.read`, trả `{pid: LegalCheck}`.

## 5. T7: giấy sắp hết hạn (`expiry_service.py`, D8, B11 phần lõi)

`GET /api/legal-documents/expiring?within_days=180&state=soon|expired|renewing|missing_date&doc_type=&only_in_business=true&page=&size=`
(`within_days` 1 đến 3650, `size` tối đa 200; sai thì 422), gác `legal_name.read`, xếp `valid_to` tăng dần rồi `id`, ô trống xuống cuối
(`core/sort_order.py`). Chỉ giấy và hồ sơ đang dùng; mặc định chỉ hồ sơ `biz_status = 1` (bỏ được bằng `only_in_business=false`). Ba truy vấn cố định:
trang giấy (nối hồ sơ, tên), tổng số, **số mã bị ảnh hưởng** của các hồ sơ trong trang = mã mang tên đó, hồ sơ áp cho mã (chiều mã, thương hiệu), và
`best` của mã qua **mọi** hồ sơ áp dụng xấu hơn còn hạn (B11: mã còn một hồ sơ khác còn hạn thì không tính). Dùng lại biểu thức và tham số ngưỡng của
mục 4.

## 6. Đường API (tag `legal-name`, docstring tiếng Việt, câu đầu là tóm tắt)

| Đường | Quyền | Ghi chú |
|---|---|---|
| `GET /api/legal-names` | `legal_name.read` | Lọc `q` (`code LIKE 'x%' OR search_text LIKE '%x%'`, chữ dưới 2 ký tự bỏ qua), `category`, `is_active`; phân trang, xếp tại máy chủ (tên, mã, loại), kèm số hồ sơ và số mã bằng truy vấn gom `IN` |
| `GET /api/legal-names/{id}` | `legal_name.read` | Tên, hồ sơ, bên, giấy tờ (cả giấy ngưng) kèm tình trạng, phạm vi; số truy vấn cố định |
| `POST`, `PATCH`, `DELETE /api/legal-names[/{id}]` | `create` / `write` / `delete` | Mục 3.1 |
| `POST /api/legal-names/{id}/records`, `PATCH`, `DELETE /api/legal-records/{rid}` | `create` / `write` / `delete` | Mục 3.2 |
| `PUT /api/legal-records/{rid}/parties`, `PUT /api/legal-records/{rid}/scopes` | `legal_name.write` | Mục 3.2 |
| `POST /api/legal-records/{rid}/documents`, `PATCH`, `DELETE /api/legal-documents/{did}` | `create` / `write` / `delete` | Mục 3.3 |
| `GET /api/legal-documents/expiring` | `legal_name.read` | Mục 5 |
| `POST /api/legal-checks` | `legal_name.read` | Mục 4 |
| `PUT /api/products/legal-name` | `legal_name.write` | Mục 3.4; khai router riêng trong module `legal_name` |

**Phạm vi ở từng controller (N10).** Bài BB-4 đếm chuỗi trong mọi `*controller*.py`; P3 không xin miễn trừ nên mỗi tệp phải có lời gọi lọc **thật**:

| Tệp | Lời gọi |
|---|---|
| `controller.py` | Danh sách: `apply_scope(query(LegalName), LegalName, "legal_name", ...)`; một bản ghi: `get_scoped(db, LegalName, "legal_name", id, ...)` |
| `record_controller.py` | `get_scoped(db, LegalRecord, "legal_name", rid, ...)` |
| `document_controller.py` | Một giấy: `get_scoped(db, LegalDocument, "legal_name", did, ...)`; `expiring`: truy vấn trang giấy bọc `apply_scope(..., LegalDocument, "legal_name", ...)` |
| `check_controller.py` | Loại id mã lạ / ngoài phạm vi trước khi tính: `apply_scope(query(Product.id).filter(Product.id.in_(ids)), Product, "product", user, profile, "read")`; gắn tên cũng lọc mã cùng cách |

Các lời gọi là lọc thật dù hai entity đang PUBLIC (ngày đổi khai phạm vi là siết theo). `get_scoped` nhận lớp model trực tiếp nên **không** cần khai
`entity_models.py`. Lỗi khóa duy nhất lọt qua thành 400 bằng `commit_or_conflict`. Tệp đính kèm đi qua đường `/api/attachments` chung, không thêm đường.

## 7. Khóa quyền `legal_name`: mười một chỗ phải khai (thiết kế mục 9, phần không thuộc `bom`)

| # | Chỗ | Việc |
|---|---|---|
| 1 | `core/permissions.py` | Thêm vào `ENTITIES` và nhãn *Pháp lý sản phẩm (tên, hồ sơ, giấy tờ)* |
| 2 | `core/scoping.py` | `"legal_name": PUBLIC`; lý do ở `BB3_PUBLIC_CO_LY_DO` của `test_pham_vi_luat_bat_bien.py` |
| 3 | `seed.py` | Thêm vào `_SYS_ENTITIES` kèm chú thích (Quản lý thu mua không tự nhận); `admin` có đủ nhờ `ensure_admin_role` mỗi lần deploy |
| 4 | Bài đếm | `test_pham_vi_khai_du_b07.py` 95 thành 96; chạy `test_dong_bo_giao_dien_v2.py`, `test_quan_tri_tu_sua_quyen_cr523.py`, `test_quyen_xuat_nhap_cr660.py` |
| 5 | `frontend-v2/src/core/authorization/permission-types.ts`, `modules/system/config/permission-groups.ts` | Thêm `'legal_name'`; nhóm `production-legal` *Pháp lý sản phẩm* cạnh `production-stock` |
| 6 | `core/action_catalog.py` | Hai hành động mục 3.7 |
| 7 | `test_canh_do_dai_o_chu_cr538.py` | Khai module `legal_name` và các schema ghi |
| 8 | `test_pham_vi_duong_vong.py` | Không `db.get` trần trong controller mới |
| 9 | `file_registry.py`, `attachment_scope.py` | Mục 3.6 |
| 10 | `reference_guard` | Mục 3.5 |
| 11 | `core/all_models.py` | Năm model |

**Không khai** `core/entity_models.py` (B3): docstring của tệp đó chốt *entity khai `PUBLIC` ở `SCOPE_FIELDS` KHÔNG có mặt ở đây*, `model_of(...) is None`
nghĩa là *không lọc theo dòng* (`audit/controller.py` đọc theo nghĩa đó); `scope_factory.ENTITY_MODEL_PATHS` phía bài kiểm cũng bỏ entity PUBLIC.

## 8. Bẫy rút từ P1, P2 (đã gặp thật)

| Bẫy | Áp vào P3 |
|---|---|
| `start.prod.sh` có `set -e`: migration dở dang hay seed ném lỗi làm `api` chết lặp | Migration chạy lại được từng bước, không `raise` sau DDL; P3 **không có seed** |
| DDL chờ khóa siêu dữ liệu vô hạn | `lock_wait_timeout = 60` trước bước 7 |
| SQLite của bộ kiểm không bật khóa ngoài, so chữ phân biệt dấu, ngày là chữ, không chạy `ALTER ADD FOREIGN KEY` | Fixture `fk_db` (khuôn `san_pham_p1_factory_cr809.py`); ngày truyền tham số; bước 6 tách hàm thuần; ca (M) cho phần SQLite không chứng minh được, (S) đạt không tính là xong phần khóa ngoài |
| MySQL repeatable-read: phiên đã đọc ở bước xác thực, đọc thường sau `FOR UPDATE` vẫn thấy ảnh chụp cũ (P2 rà mã N1; bộ nhớ dự án CR-628, CR-676, CR-717) | **Bản thân câu đọc phải là đọc khóa** (`with_for_update()`), đổi thứ tự không đủ; ca (M) đi qua `TestClient` (hoặc đọc một bảng khác trước) để phiên có ảnh chụp trước khi vào service |
| Gửi lại nguyên giá trị cũ trỏ thứ đã ngưng làm 400 cả lần lưu (P2 rà mã N2) | Chỉ kiểm *đang dùng* khi đặt mới |
| Bài canh BB-4 đếm chuỗi, kiểm cả chiều ngược: miễn trừ thừa là đỏ | Mọi controller gọi `get_scoped` / `apply_scope` thật (mục 6), không xin miễn trừ |
| Script (M) ghi thật nằm trong image prod; `sp_thu` là bản nạp thật dựng lại lâu (P2 rà mã G5; rà cổng 2 N5) | `kiem_san_pham_p3_mysql.py` hai chế độ: `write` chỉ nhận database tên bắt đầu `sp_p3_` hoặc `rv_` (loại `sp_thu` tường minh); `measure` là hàm riêng, mở phiên `SET SESSION TRANSACTION READ ONLY`, không có đường tới `CREATE`, `ALTER`, `INSERT`, `UPDATE`, `DELETE`, `alembic` |
| Xóa trơn `db.commit()` gặp khóa ngoài thành 500 (P2 rà mã G6) | `commit_or_conflict` ở mọi đường xóa của P3 và ở nút xóa, xóa nhiều mã |
| MySQL lỗi 1553 khi bỏ chỉ mục đỡ khóa ngoài | Lùi bỏ khóa ngoài, giữ chỉ mục P1 |
| Tìm khóa ngoài theo tên hỏng trên DB dựng bằng `create_all` | Dò theo (cột, bảng được trỏ) như `sanpham809` |
| Migration repo gần như không import `app` | Chụp hằng số trong migration, bài kiểm so với model |
| Hai đầu migration khi cụm Kho cùng nhánh thêm bản | `alembic heads` ngay trước commit, hai đầu thì gộp |
| Bài canh đã có khẳng định trạng thái cũ (P1 `test_legal_name_id_has_no_foreign_key`) | Đảo trong cùng commit (mục 9) |

## 9. Danh sách tệp

**Thêm:** `backend/app/core/legal_codes.py`; `backend/app/modules/legal_name/*.py` (mục 2); `backend/migrations/versions/phaply812_san_pham_p3_phap_ly.py`;
`backend/app/modules/product/legal_name_sync.py`; `backend/scripts/kiem_san_pham_p3_mysql.py`; sáu tệp bài kiểm (phase-03).

**Sửa:** `core/{code_sets,all_models,action_catalog,permissions,scoping,file_registry,attachment_scope,app_settings,config}.py` (**không**
`entity_models.py`); `modules/setting/service.py` (ô ngưỡng); `product/{model,service,controller,sync_rules}.py`; `product_attribute/code_gen.py` (tham số
`sep`, `upper`, giữ mặc định cũ); `supplier/service.py`; `company/merge_service.py` (dòng bên / phạm vi trùng); `import_tool/catalog_import.py` (chặn hoàn
tác lô Công ty / Nhà cung cấp, dòng cảnh báo khi chữ tên pháp lý bị chép lại); `main.py` (router, import `references`); `seed.py` (`_SYS_ENTITIES`);
`frontend-v2/src/shared/constants/statuses.ts` (sinh), `permission-types.ts`, `permission-groups.ts`; các bài canh ở mục 7.

**Sửa bài kiểm đã có (B2):** `test/backend/test_san_pham_p1_don_vi_cr809.py::test_legal_name_id_has_no_foreign_key` **đảo** thành khẳng định CÓ khóa
ngoài (đổi tên bài, ví dụ `test_legal_name_id_has_foreign_key_after_p3`): với `fk_db`, `Product(legal_name_id=<id lạ>)` ném `IntegrityError`, `NULL` lưu
được, id có thật lưu được. `test_san_pham_p1_bo_ma_va_cot_cr809.py` (khóa `legal_name_id` có ở `ProductOut`, không có ở schema ghi) **giữ nguyên** và
phải xanh: đúng quyết 3.

**Tài liệu cùng commit:** `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (dòng `Mã backend: legal_name`, chạy `scripts/dung_bang_api.py`); tệp 01 mục 4.8 và
15 (ghi điều tự quyết); tệp 03 dòng F1, F2 chú thích *phần `legal_name` xong ở P3*, dòng F11 ghi *P3*; README phần Sản phẩm (hàng P3, P6 đã sửa
11/12; cổng P3 khi xong); `change-log.md`, `nhat-ky-task.md`.
