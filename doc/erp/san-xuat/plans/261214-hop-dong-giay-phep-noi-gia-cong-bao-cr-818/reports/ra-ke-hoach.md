# Rà kế hoạch: hợp đồng và giấy phép nơi gia công (cổng 2)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | Agent rà kế hoạch (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: kế hoạch **bản 0.2** (commit `d6e7eb695`): [plan.md](../plan.md), [phase-01](../phase-01-du-lieu.md),
[phase-02](../phase-02-man-hinh.md), [phase-03](../phase-03-kiem-thu.md), [bản phác](../mockup-hop-dong-giay-phep.html),
[dữ liệu giả](../../../du-lieu/hop-dong-giay-phep-gia-cong-demo.json). Chỉ đọc mã trên nhánh `erp-v2`, không chạy DB. Số dòng dưới đây
là của bản 0.2.

Mã đã đối chiếu: `backend/app/modules/contract/` (`model.py`, `schema.py`, `controller.py`, `sort_expressions.py`), `supplier/`,
`legal_name/` (`legal_check.py`, `legal_state.py`, `check_controller.py`, `document_controller.py`), `allowed_processor/`,
`import_tool/` (`controller.py`, `service.py`, `catalog_import.py`, `model.py`), `alert/controller.py`, `dashboard/controller.py`,
`assistant/tools/catalog.py`, `assistant/tools/erp_read_tool.py`, `core/scoping.py`, `core/permissions.py`, `core/legal_codes.py`,
`core/status_codes.py`, `core/app_settings.py`, `core/config.py`, `core/code_sets.py`, `core/file_registry.py`, `seed.py`,
`docker-compose.production.yml`, `docker-compose.dev.yml`; giao diện `frontend-v2/src/modules/production/config/contract-crud.tsx`,
`supplier-crud.tsx`, `components/supplier-contracts-table.tsx`, `shared/crud/`.

## 1. Tóm tắt

Bản 0.2 đã sửa đúng hướng ba chỗ lớn của bản 0.1: bỏ đòi phòng gửi dữ liệu, thêm đường tự nhập Excel trên khung `import_tool`, thêm
dữ liệu giả cho dev, bỏ cột nút ở bảng giấy phép. Tên hàm, bảng, cột kế hoạch nhắc tới đều có thật (`_fill_party`, `expiry_state`,
`doc_state_expr`, `doc_state_value`, `read_legal_warn_days`, `vn_today`, `LegalExpiryState`, `POST /api/legal-checks` trần 200 mã,
ô `legal_expiry_warn_days`, `_MODULE_GUARDS`, `ImportModule` còn trống số 7 và 8, `settings.APP_ENV`).

Còn sáu lỗi chặn: cờ *nơi gia công* vẫn không có chỗ bật trên màn (C1); đường kiểm mới vượt cổng quyền pháp lý sản phẩm (C2); quyền
ghi giấy phép gác `supplier.write` (C3); nhập Excel cập nhật hợp đồng Thu mua đang có thì lách phạm vi công ty, khớp mã không duy nhất
và hoàn tác đè sửa đổi về sau (C4); gác hai lớp của lô nhập chưa khớp mã thật, lộ tệp gốc và nhật ký (C5); script demo chặn prod bằng
danh sách đen `APP_ENV == "prod"` lách được (C6).

## 2. Lỗi chặn (phải sửa trước khi duyệt)

### C1. Cờ nơi gia công không có chỗ bật; bước tích sẵn trong migration sẽ tích 0 dòng

- `plan.md:90` (quyết 2, vẫn ghi *cờ có từ P3*), `plan.md:66`, `plan.md:115` (đường nhập tay: *Bật cờ nơi gia công ở Nhà cung cấp*),
  `phase-01-du-lieu.md:44-46`, `phase-01-du-lieu.md:51-52`, `phase-02-man-hinh.md:32`, `phase-02-man-hinh.md:113,119` (chỉ thêm ô
  **lọc** *Nơi gia công*, không thêm ô **nhập**).
- Thực tế mã:
  - Biểu mẫu nhà cung cấp `supplier-crud.tsx:189-315` **không có** ô *nơi gia công*; kế hoạch P1 dời ô này sang P9
    (`plans/261210-san-pham-p1-.../phase-02-man-hinh.md:53`).
  - Cột `tab_supplier.is_processor` sinh ở `sanpham809` (duoc-CR-809, P1), chưa có trên `main`, không migration hay script nào bật
    cờ. Khi lên prod, câu `UPDATE ... s.is_processor = 1` chạy trên bảng toàn số 0 nên **tích 0 dòng**.
  - Mẫu Excel nhà cung cấp (`ImportModule.SUPPLIER = 13`) cũng không có cột này trong kế hoạch.
- Lý do: đường *nhập tay* mục 7 không làm được; ô tự tích, dải *chưa được đánh dấu*, dòng `supplier_not_processor` đều dựa vào một
  cờ không ai bật được trên màn.
- Sửa: thêm ô tích *Nơi gia công* vào biểu mẫu nhà cung cấp trong CR này (hoặc ghi rõ P9 phải xong trước, kèm lịch); bỏ bước tích
  sẵn khỏi migration và ca K02; thay bằng: khi bật cờ cho một nhà cung cấp có hợp đồng chưa tích, màn nhắc *Có N hợp đồng của nơi này
  chưa đánh dấu hợp đồng gia công* kèm nút *Đánh dấu cả N*. Sửa *từ P3* thành *từ P1*.

### C2. Đường kiểm mới vượt cổng quyền của pháp lý sản phẩm

- `plan.md:96` (quyết 8), `phase-01-du-lieu.md:132-133`, `phase-01-du-lieu.md:170`: `POST /api/processor-checks` gác **chỉ**
  `supplier.read` rồi gọi `check_product_legal` và `list_allowed_processors` cho `product_ids` người gọi gửi.
- Thực tế mã: `POST /api/legal-checks` gác `legal_name.read` và lọc mã qua `apply_scope` của `product`
  (`legal_name/check_controller.py:27,33`); `GET /api/allowed-processors` gác `bom.read` hoặc `legal_name.read`
  (`allowed_processor/controller.py:20`); `legal_name` cố ý chỉ `admin` có (`core/scoping.py:393-394`). Câu `warning` của P3 chứa loại
  giấy, **số giấy**, ngày hết hạn, **số hồ sơ** (`legal_check.py`, `_worst_document_sentence`). `supplier.read` thì vai trò kho Sản xuất
  và mọi vai trò Thu mua đều có (`seed.py:180-181, 802`).
- Sửa: hai nhóm `product_legal` và `allowed_processor` chỉ trả khi có `legal_name.read` (nhóm nơi được phép: `bom.read` hoặc
  `legal_name.read`, cùng cổng `allowed-processors`); thiếu thì một dòng *thông tin* *Không đủ quyền xem pháp lý sản phẩm*. Lọc
  `product_ids` qua `apply_scope` của `product`. Thêm ca kiểm.

### C3. Quyền ghi giấy phép gác `supplier.write`

- `plan.md:93` (quyết 5), `plan.md:103` (quyết 15), `plan.md:138`, `phase-01-du-lieu.md:164-169,208-209`,
  `phase-02-man-hinh.md:107-108`.
- Thực tế mã: vai trò mẫu của phòng (`stock_coordinator`, `stock_manager`, `seed.py:802-812`) chỉ có `supplier.read`, không có
  `contract.*`, không có `import.*`. Muốn phòng tự thêm hay nhập Excel giấy phép thì phải giao `supplier.write`, tức sửa được **số tài
  khoản, ngân hàng, mã số thuế** của nhà cung cấp mà Thu mua dùng để trả tiền (`supplier-crud.tsx:290-307`); `supplier` nằm trong
  `SENSITIVE_PROCUREMENT_ENTITIES` (`core/permissions.py:356`).
- Sửa: khóa quyền riêng `supplier_license` (read, create, write, delete) theo skill `them-entity-moi`, `SCOPE_FIELDS` là `PUBLIC` kèm
  chú thích; `_MODULE_GUARDS` của đối tượng 8 gác khóa này. Thêm một mục *Giao quyền* ở phase-01: vai trò nào nhận khóa nào
  (`supplier_license`, `contract.read` phạm vi công ty, `import.read/create/delete`), ai được tích *hợp đồng gia công* và hệ quả của
  `contract.write`. Cân nhắc một đường riêng chỉ ghi ba cột mới của hợp đồng, gác `supplier_license.write`, để phòng không cần
  `contract.write` trên hợp đồng Thu mua.

### C4. Quyết 16: nhập Excel trùng mã thì cập nhật hợp đồng Thu mua đang có

Trả lời câu hỏi của A1: **có** đổi dữ liệu Thu mua prod ngoài ý muốn, và hoàn tác **không** chắc trả đúng giá trị cũ.

- `plan.md:104` (quyết 16), `plan.md:137`, `phase-01-du-lieu.md:205`, `phase-01-du-lieu.md:210-211`, `phase-03-kiem-thu.md:41` (K23).
- Đổi dữ liệu Thu mua ngoài ý muốn:
  1. **Lách phạm vi công ty.** Khung nhập không lọc phạm vi dữ liệu: `catalog_import.py` không gọi `apply_scope` ở đâu cả. Người có
     `contract.write` phạm vi công ty A nhập một dòng trùng mã hợp đồng của công ty B là sửa được, và tạo được hợp đồng đứng tên công
     ty B; trong khi đường `PATCH` và `POST` chặn đúng hai việc này (`contract/controller.py:168-184` `_in_scope`,
     `controller.py:254-262` kiểm phạm vi sau `flush`).
  2. **Mã không duy nhất.** `tab_contract.code` là `String(50)` không chỉ mục duy nhất (`contract/model.py:19`), người dùng gõ tự do
     (`contract-crud.tsx:209-218`). Khung dò trùng bằng `.first()` (`catalog_import.py:551,661`) nên khi hai hợp đồng cùng mã sẽ sửa
     một dòng bất kỳ.
  3. **Gồm cả hợp đồng đã xóa mềm.** Lệnh dò không lọc `is_deleted` (ai-CR-177): dòng trùng mã một hợp đồng đã xóa sẽ cập nhật dòng
     đã xóa, người dùng không thấy kết quả.
  4. **Ghi đè cột Thu mua.** Bộ cột mẫu gồm tên, công ty ký, loại, ngày, đã ký, ghi chú; kế hoạch không nói ô trống trong tệp có ghi đè
     thành rỗng hay không.
- Hoàn tác không trả đúng:
  1. `catalog_import.revert` (`catalog_import.py:777-810`) áp lại bản chụp cột cũ **không kiểm** dòng đã đổi sau lô: Thu mua sửa
     ngày hết hạn hay đổi trạng thái *Thanh lý* sau khi phòng nhập, phòng bấm *Hoàn tác* thì các sửa đổi đó mất lặng lẽ. Kế hoạch chỉ
     khai `revert_blockers` cho giấy phép (`phase-01-du-lieu.md:210`), không cho hợp đồng.
  2. Dòng hợp đồng **tạo mới** bị `db.delete` cứng (`catalog_import.py:799-802`), trái luật xóa mềm của hợp đồng và bỏ qua
     `delete_block_reason` (hợp đồng đã ký thì không được xóa, `contract/controller.py:286-304`); tệp hợp đồng đính kèm sau khi nhập
     thành mồ côi.
- Sửa (chọn một, ghi vào quyết 16):
  - **Cách gọn, nghiêng về cách này**: trùng mã thì **chỉ** được đổi ba cột mới (`is_processing`, `is_renewing`, `renewal_note`), các
    cột của Thu mua giữ nguyên, chạy thử ghi rõ *chỉ đánh dấu gia công, không đổi nội dung hợp đồng*.
  - Hoặc trùng mã là lỗi dòng (phương án dự phòng đã ghi ở cột *Nếu đổi*).
  - Cả hai cách đều cần: kiểm phạm vi từng dòng bằng `apply_scope(..., "contract", ..., "write"/"create")`; trùng nhiều dòng hoặc
    trùng dòng đã xóa thì lỗi dòng; `revert_blockers` cho hợp đồng (dòng đã sửa sau lô theo `updated_at`, có tệp đính kèm, đã ký sau lô)
    từ chối cả lượt; xóa dòng mới bằng `mark_deleted`; `allow_delete` tắt và `template_action_col` tắt cho đối tượng 7 (khung mặc định
    bật cột *Hành động* xóa theo mã, `catalog_import.py:826-827`). K23 thêm ca: khác công ty, trùng hai dòng, dòng đã xóa, sửa sau lô
    rồi hoàn tác.

### C5. Gác hai lớp của lô nhập chưa khớp mã `import_tool`

Trả lời câu hỏi của A1: bước **tải lên** và **ghi thật** đúng khuôn (lớp `import.create` rồi `_guard_module(..., "create")`,
`import_tool/controller.py:103-104,228-229`), còn hai chỗ sai và một chỗ hở.

- `plan.md:103` (quyết 15), `phase-01-du-lieu.md:208-209`, `phase-02-man-hinh.md:107-108`, `phase-03-kiem-thu.md:42` (K24).
- **Hoàn tác cần `import.delete`**, không phải `import.create/read`: `revert_import` gọi `_guard(db, user, "delete")` rồi bước `revert`
  (`controller.py:212-213`). Giao quyền đúng như kế hoạch viết thì nút *Hoàn tác* trả 403. Vai trò mẫu có `import` hiện chỉ có Admin
  thu mua (`seed.py:468`, `read, create, delete`) và quản lý thu mua.
- **Xem lô, nhật ký từng dòng, danh sách lô chỉ gác `import.read`**, không có bước gác theo đối tượng (`controller.py:128-183`). Nhật ký
  của đối tượng 7 sẽ có mã hợp đồng, tên nơi gia công và các ô đổi (quyết 16), tức ai có `import.read` (Admin thu mua) đọc được.
- **Tải tệp gốc** chỉ gác thêm khi đối tượng khai bước `file` (`controller.py:244`, hiện chỉ Nhân sự). Kế hoạch không khai, nên ai có
  `import.read` tải được nguyên tệp Excel hợp đồng, giấy phép của phòng, đúng loại dữ liệu chủ dự án dặn là nhạy cảm.
- Sửa: quyết 15 ghi đủ ba bước `create`, `revert` (kèm `import.delete`), `file` cho cả 7 và 8 (`file` gác `contract.read` /
  `supplier_license.read`); thêm bước `view` vào `_guard_module` cho `get_import`, `get_import_logs` và lọc `list_imports` theo đối tượng
  được xem. Việc này **sửa thân khung**, trái câu *chỉ thêm hai bộ chuyển, không sửa thân khung* (`phase-01-du-lieu.md:199-201`): ghi rõ
  là có sửa, kèm bài kiểm Nhân sự cũ vẫn xanh. K24 thêm ca: thiếu `import.delete` thì hoàn tác 403; có `import.read` mà thiếu quyền đối
  tượng thì không tải được tệp gốc, không đọc được nhật ký.

### C6. Script demo chặn prod bằng danh sách đen, lách được

Trả lời câu hỏi của A1: chặn dựa vào `settings.APP_ENV == "prod"` (`phase-01-du-lieu.md:241`, `plan.md:105,136`, K20) **không đủ**.

- `APP_ENV` chỉ được đặt ở môi trường của **một** service: `api` trong `docker-compose.production.yml:52`. Hai service `celery-worker`
  và `celery-beat` của prod (`docker-compose.production.yml:170,189`) đọc cùng `.env` (cùng DB prod) mà không có `APP_ENV`; chạy script
  trong container worker là lọt.
- `docker compose run -e APP_ENV= api python scripts/...`, hoặc chạy từ máy khác trỏ DB prod qua đường hầm, cũng lọt; deploy quên
  `-f docker-compose.production.yml` (bẫy đã biết) thì `APP_ENV` rỗng. `core/config.py:54` mặc định rỗng; mọi giá trị khác `prod` đều
  cho qua.
- `--remove` cũng là lệnh ghi (xóa nhà cung cấp, hợp đồng, giấy theo tiền tố) nên cùng phải chặn.
- Sửa: **danh sách trắng**: chỉ chạy khi `APP_ENV == "dev"`, hoặc `APP_ENV` rỗng **và** `DEV_MODE` bật (máy local); thêm lớp hai dựa
  vào chính DB: bắt gõ `--db <tên DB>` khớp `settings.DB_NAME` và từ chối khi tên đó là tên DB prod (ghi hằng trong script); áp cho cả
  `--apply` và `--remove`. K20 đổi thành ba ca: `APP_ENV = prod`; `APP_ENV` rỗng và `DEV_MODE` tắt; `--db` không khớp. Cả ba từ chối,
  thoát mã 2.

## 3. Nên sửa

| # | Tệp:dòng | Lỗi | Lý do và cách sửa |
|---|---|---|---|
| N1 | `phase-01-du-lieu.md:173-175`, `phase-02-man-hinh.md:24`, `phase-02-man-hinh.md:117` | Bản 0.2 cho lọc `expiry` theo mốc 90 **khi** gửi `is_processing=true`; không bật chip thì danh sách trộn vẫn hiện nhãn 90 ngày cho hợp đồng gia công nhưng lọc 30. Xếp cột *Hiệu lực* (`sort_expressions.py:_expiry_rank`) vẫn 30 ở mọi trường hợp | Lọc *Sắp hết hạn* khi không bật chip bỏ sót hợp đồng gia công 31 đến 90 ngày đang mang nhãn vàng; xếp không theo chữ đang hiện (luật 8). Rẽ nhánh `case(is_processing ...)` ở cả lọc và xếp, không phụ thuộc chip (chỉ đổi dòng `is_processing = 1`) |
| N2 | `phase-02-man-hinh.md:38-56`, `mockup-hop-dong-giay-phep.html:172,179-182` | Tab mới chứa khối hợp đồng trong khi chi tiết nhà cung cấp **đã có** tab *Hợp đồng* (`supplier-crud.tsx:317-322`). Bản phác vẽ sai bộ tab (*Thông tin, Tệp đính kèm, ...*) | Hai nơi hiện cùng hợp đồng. Thêm tab *Giấy phép* riêng (dải tình trạng ở đầu tab); tab *Hợp đồng* cũ chỉ thêm cột *Còn lại*. Chỉ hiện tab khi là nơi gia công hoặc đã có giấy, để Thu mua không thấy dòng *chưa được đánh dấu* ở mọi nhà cung cấp. Vẽ đúng bộ tab thật |
| N3 | `phase-01-du-lieu.md:51-52`, `phase-02-man-hinh.md:32`, `mockup-hop-dong-giay-phep.html` khung B | Ô bên ký là **ô chữ** `party_code` (`contract-crud.tsx:233-246`), biểu mẫu CRUD gửi đủ trường, ô tích mặc định sẽ gửi `false` rõ | Nhánh *không gửi thì máy chủ tự đặt* không chạy từ màn. Chốt: giao diện không gửi trường khi người dùng chưa chạm ô (hoặc tra mã khi rời ô chữ). Bản phác vẽ ô chọn *Đối tác* là sai |
| N4 | `phase-01-du-lieu.md:132-133`, `phase-03-kiem-thu.md:58-59` | Bước 4 gọi `check_product_legal(..., processor_id=supplier_id)`: hồ sơ giới hạn nơi khác bị loại, mã ra nhãn 8 kèm câu *loại bởi: nơi gia công* (`legal_check.py`, `_assemble`); bước 5 lại ra `processor_not_allowed` cho cùng mã | Một nguyên nhân hai dòng vàng. Gộp một dòng; thêm ca |
| N5 | `phase-01-du-lieu.md:157`, `plan.md:139`, `phase-03-kiem-thu.md:61` (C13) | *Hai truy vấn của pháp lý* sai: `check_product_legal` một, `list_allowed_processors` **hai** (cái thứ hai chỉ chạy khi có hồ sơ áp, `allowed_processor/service.py:65-75`); cộng lọc phạm vi mã (C2) và tra tên công ty | C13 *bằng nhau* giòn. Ghi trần cố định và kiểm *không tăng theo số mã* |
| N6 | `plan.md:96` (quyết 8), `phase-03-kiem-thu.md:64` (C16) | Hàm kiểm trả mã hợp đồng, công ty ký, ngày của hợp đồng ngoài phạm vi công ty người gọi | Phạm vi `company` của hợp đồng là cố ý (`core/scoping.py:58-62`). Ngoài phạm vi thì câu không kèm mã (*Có hợp đồng gia công đứng tên công ty khác, còn hạn tới ...*), `ref` trống. Dải ở tab nhà cung cấp hiện mã hợp đồng trong khi bảng hợp đồng bị ẩn vì thiếu `contract.read`: cùng sửa |
| N7 | `plan.md:97-98` (quyết 9, 10) | Chưa xử lý `company_id = 0` (mặc định biểu mẫu, `contract-crud.tsx:256-265`) và `status = expired` do người dùng đánh dấu | `company_id = 0` là *chưa rõ công ty ký* (thông tin), không phải *công ty khác*. Quyết 10 nói rõ `expired` có tính hiệu lực không |
| N8 | `phase-01-du-lieu.md:182-185` | Hết hạn đang gia hạn dùng mức vàng nên key `contract:{id}:warn` trùng key *sắp hết hạn* | Key kèm mức để dòng đã ẩn nổi lại khi leo thang (`alert/controller.py:33-36`); ai đã ẩn dòng *sắp hết hạn* sẽ không thấy dòng *hết hạn, đang gia hạn*. Dùng mức riêng (`:renewing`) cho hợp đồng và giấy phép |
| N9 | `phase-02-man-hinh.md:58-62` | Hộp *Gia hạn* gộp hai việc bằng một ô tích đổi chế độ (*chỉ đánh dấu đang gia hạn*) | Tích ô đó thì các ô số giấy, ngày, tệp trên cùng hộp vô nghĩa. Khung chi tiết giấy đã có chân nút: tách thêm nút *Đánh dấu đang gia hạn* mở hộp nhỏ chỉ có ghi chú |
| N10 | `phase-02-man-hinh.md:74` | Màn hạn giấy tờ bấm dòng giấy phép mở tab nhà cung cấp, người dùng phải tìm lại dòng | Mở thẳng khung *Chi tiết giấy phép* của giấy đó (bớt một bước, đúng luật ba bước) |
| N11 | `plan.md:42`, `plan.md:70` | Mục đích *giấy tờ pháp lý sản phẩm* chỉ phủ qua hàm kiểm; màn nhập là P9, ghi giấy gác `legal_name.*` chỉ `admin` | Phòng chưa tự nhập được giấy pháp lý sản phẩm tới P9. Ghi phụ thuộc và lịch P9 ở mục 8. Đề xuất màn hạn giấy tờ gộp thêm loại *Giấy pháp lý sản phẩm* khi có `legal_name.read`, dùng đường có sẵn có `within_days` (`legal_name/document_controller.py:36-46`), để một chỗ đếm ngược cho cả ba loại đúng câu KH-5.1 |
| N12 | `plan.md:85-105` (mục 6 thiếu một quyết) | `LegalDocType.PROCESSOR_CONTRACT = 7` *Hợp đồng với nơi gia công* (`core/legal_codes.py:62`) đã cho lưu hợp đồng gia công như một giấy của hồ sơ pháp lý | Một hợp đồng có thể nhập hai nơi, hàm kiểm báo hai lần. Thêm quyết: `tab_contract` là nguồn hạn hợp đồng gia công; giấy loại 7 trong hồ sơ pháp lý dùng vào việc gì; báo anh Được |
| N13 | `phase-01-du-lieu.md:110,114`, `phase-03-kiem-thu.md:23` (K05) | Bản Python coi `end_date` sai dạng là *thiếu ngày*, bản SQL so chuỗi (`'2026/12/01' < '2026-12-14'`) | K05 *hai bản cùng kết quả* sẽ lệch. Bản SQL chỉ nhận chuỗi đúng dạng (dài 10, ký tự 5 và 8 là `-`), còn lại *thiếu ngày*; thêm dòng sai dạng vào K05 |
| N14 | `phase-01-du-lieu.md:240`, `phase-03-kiem-thu.md` (K19) | `--remove` gỡ nhà cung cấp `DEMO-` mà không kiểm tham chiếu chuỗi (khảo sát, ĐMH, công nợ người thử tạo trên dev nối theo mã nhà cung cấp, `supplier/service.py:53-83`); hợp đồng demo gỡ cứng hay xóa mềm chưa nói | Gỡ theo thứ tự có kiểm `count_references`; còn tham chiếu thì báo và bỏ qua dòng đó thay vì lỗi khóa ngoài hay để mồ côi |

## 4. Ghi nhận

| # | Tệp:dòng | Ghi nhận |
|---|---|---|
| G1 | `phase-01-du-lieu.md:80` | Tiêu đề mục 2.3 còn chữ *chờ phòng gửi loại đang theo dõi*; đổi cho khớp `plan.md:118-120` (phòng chỉ báo tên loại khi cần) |
| G2 | `plan.md:100` | `read_legal_warn_days` ở `legal_name/legal_state.py:28` (chú thích `core/app_settings.py:119` ghi nhầm `legal_check`) |
| G3 | `phase-01-du-lieu.md:133` | `list_allowed_processors` không nhận `today`, nhận `warn_days` bằng tên; truyền `warn_days` cho nhất quán (không ảnh hưởng câu hỏi *có trong danh sách*) |
| G4 | `phase-01-du-lieu.md:100` | Hàm mới `expiry_state(...)` trùng tên `contract.controller.expiry_state` và là danh từ; đặt tên động từ, ví dụ `compute_expiry_state` |
| G5 | `phase-01-du-lieu.md:17` | Bộ mã mới phải import trong `core/code_sets.py` (như `legal_codes`, dòng 32) mới vào `gen_status_ts.py` |
| G6 | `phase-01-du-lieu.md:173` | Lọc `is_processing` làm nhánh riêng như `signed` (`contract/controller.py:131-136,210-212`); đưa vào `FILTERABLE` sẽ thành `LIKE` |
| G7 | `phase-01-du-lieu.md:51,61-71` | `max_length` cho mọi cột chữ mới, không chỉ `renewal_note`; cột mẫu Excel cùng trần |
| G8 | `phase-01-du-lieu.md:111` | Hợp đồng cũ dùng `datetime.now()` (giờ máy chủ UTC), phần mới dùng `vn_today()`: từ 0 tới 7 giờ sáng `expiry` và `processor_expiry` của cùng hợp đồng có thể lệch một ngày. Không sửa phần cũ; ghi vào bảng *Khác* và bài kiểm |
| G9 | `plan.md:64-71` | Thẻ Tổng quan `contract_expiring` vẫn 30 ngày (`dashboard/controller.py:357,486`); ghi vào bảng *Khác* |
| G10 | `mockup-hop-dong-giay-phep.html` khung A | Bộ cột khung A khác màn thật (*Bên ký kết, Loại hợp đồng, Ngày ký, Hiệu lực, Trạng thái ký, Trạng thái*); vẽ theo màn thật cộng phần thêm để duyệt đúng |
| G11 | `phase-02-man-hinh.md:92` | *Lý do vẫn gửi đơn* bắt buộc khi có dòng đỏ là chặn mềm; ngoài phạm vi, để phần đơn hàng quyết lại theo luật 7 |
| G12 | `plan.md:77-78`, `phase-03-kiem-thu.md` (T03) | Công cụ MCP chọn trường tường minh (`assistant/tools/catalog.py:128-140`, `erp_read_tool.py:183-186`): thêm cột không đổi kết quả. Hợp đồng không có đường xuất Excel ở máy chủ |
| G13 | `plan.md:69` | Nhà cung cấp đã có loại đính kèm `supplier` dùng cho ĐKKD, hồ sơ năng lực (`core/file_registry.py:28`); bài HDSD nói cách chuyển sang mục giấy phép |
| G14 | `plan.md:30-31` | Thêm một dòng cho tệp thống kê hợp đồng NCC GC vào `chuc-nang/04-danh-muc-bao-cao.md` (màn thay thế: màn hạn giấy tờ) để không sót theo luật 4.2 |
| G15 | `phase-02-man-hinh.md`, bản phác khung A | Chip *GC* là chữ viết tắt; dùng *Gia công* |
| G16 | dữ liệu giả, `L03` | Ca *đúng biên 90 ngày* phụ thuộc ô cấu hình đang 90 trên dev; đổi ô là ca trôi. Script in cảnh báo khi ô khác 90 |
| G17 | dữ liệu giả | Mã nhà cung cấp `DEMO-GC-A` có gạch ngang; luật mã viết liền (`core/code_format.py`) chưa áp cho nhà cung cấp nên không lỗi, nhưng nếu sau này áp thì sửa tiền tố thành `DEMO` |

## 5. Chỗ dư (không phục vụ mục đích, có thể bỏ)

| # | Tệp:dòng | Phần | Vì sao bỏ được |
|---|---|---|---|
| D1 | `plan.md:90`, `phase-01-du-lieu.md:44-46`, `phase-03-kiem-thu.md:20` | Bước tích sẵn trong migration, ca K02 | Tích 0 dòng trên prod (C1) |
| D2 | `phase-01-du-lieu.md:182-183` | Gộp chuông khi quá 3 giấy cùng một nơi | Chưa có dữ liệu cho thấy cần |
| D3 | `phase-02-man-hinh.md:47-48` | Khối hợp đồng trong tab mới | Trùng tab *Hợp đồng* có sẵn (N2) |
| D4 | `plan.md:92`, `plan.md:70` | Ô cấu hình mới cùng lúc đề xuất đặt ngưỡng pháp lý 90 | Hai ô cùng nghĩa *3 tháng*; giữ ô mới, để ngưỡng pháp lý cho anh Được tự quyết. Không chặn |
| D5 | `phase-02-man-hinh.md` khung D | Xuất Excel của màn hạn giấy tờ | Không nằm trong mục đích; làm sau nếu phòng cần |
| D6 | `plan.md:104` | Cập nhật hợp đồng trùng mã qua Excel | Mục đích chỉ cần *đánh dấu* hợp đồng gia công; sửa nội dung hợp đồng Thu mua qua Excel là thêm rủi ro không cần (C4) |

## 6. Đi qua bản phác theo vai người dùng

Vai: **nhân viên phòng Sản xuất** (Điều phối, QLDL) và **quản lý sản xuất** (QLSX), với quyền mẫu hiện có (`stock_coordinator`,
`stock_manager`: chỉ `supplier.read`, không `contract`, không `import`).

| Khung | Việc hằng ngày và số bước | Chữ / cờ kỹ thuật | Cột Thao tác | Vướng |
|---|---|---|---|---|
| A Danh sách hợp đồng | Xem hợp đồng gia công sắp hết: mở màn, bấm chip: 2 bước, đạt | Không; chip *GC* viết tắt (G15) | Không (CRUD bấm dòng, `crud-list-page.tsx:330`) | QLSX không vào được (thiếu `contract.read`, C3). Lọc *Hạn* khi tắt chip lệch nhãn (N1). Bộ cột vẽ khác màn thật (G10) |
| B Biểu mẫu hợp đồng | Đánh dấu đang gia hạn: mở hợp đồng, Sửa, tích và ghi chú, Lưu: 4 bước | Không lộ cờ | Không áp | Ô bên ký thật là ô chữ (N3). Nên có nút *Đánh dấu đang gia hạn* trên chi tiết hợp đồng để còn 3 bước |
| C Nơi gia công | Gia hạn: mở nhà cung cấp, tab, bấm dòng giấy, *Gia hạn*, Lưu: 4 bước kể cả chuyển tab | Không | **Đạt ở bản 0.2**: bảng giấy phép bấm dòng mở khung chi tiết | Nhân viên không thấy nút nào (thiếu `supplier.write`, C3). Không bật được cờ nơi gia công (C1). Tab trùng tab Hợp đồng (N2). Hộp gia hạn hai chế độ (N9) |
| D Hạn giấy tờ | Xem cái gì sắp hết: mở màn, bấm ô số: 2 bước, đạt. Xử lý một giấy: bấm dòng rồi phải tìm lại dòng ở tab (N10) | Không | Không, đạt | Chưa gồm giấy pháp lý sản phẩm (N11) |
| E Chuông, mẫu đơn | Chuông: bấm dòng mở đúng chỗ: 1 bước, đạt | Không | Không áp | Ẩn dòng *sắp hết hạn* làm mất dòng *hết hạn, đang gia hạn* (N8). Ô lý do bắt buộc là chặn mềm (G11) |
| F Nhập Excel | Tải mẫu, chạy thử, ghi thật: 3 bước, đạt | Không; câu lỗi bằng lời thường | Không áp | Phòng không có `import.*` nên không thấy nút; hoàn tác cần `import.delete` (C5). Dòng trùng mã hợp đồng Thu mua sẽ sửa hợp đồng đó (C4) |

## 7. Đối chiếu các điểm được giao

| Điểm | Kết quả |
|---|---|
| 1 Tên hàm, cột, bảng có thật | Có thật hết. Giả định sai: cờ nơi gia công bật được trên màn và có từ P3 (C1), ô bên ký là ô chọn (N3), *hai truy vấn của pháp lý* (N5), mã hợp đồng là khóa duy nhất để nhập Excel (C4), hoàn tác chỉ cần `import.create/read` (C5) |
| 2 Đổi hành vi Thu mua | Thêm cột, migration, MCP, chuông nhánh thường: không đổi. Lệch: cột *Hiệu lực* trộn ngưỡng (N1), đồng hồ (G8), thẻ Tổng quan (G9). **Nhập Excel trùng mã sửa hợp đồng Thu mua, lách phạm vi, hoàn tác đè sửa đổi** (C4) |
| 3 Hàm kiểm chung | Đầu vào, đầu ra, mức, bộ mã hợp lý; gọi lại luật P3 đúng cách, không chép. Cần sửa: cổng quyền pháp lý (C2), lộ hợp đồng ngoài phạm vi (N6), `company_id = 0` và `status = expired` (N7), cảnh báo đôi (N4), số truy vấn (N5) |
| 4 Bảng giấy phép | Khóa ngoài RESTRICT, `replaces_id` SET NULL kèm chỉ mục duy nhất, gia hạn một giao dịch có khóa dòng: hợp lý. Bộ mã tạm dùng được (G1) |
| 5 Quyền gác bằng `supplier` | Đọc thì được; ghi thì không hợp (C3) |
| 6 Vai người dùng | Mục 6 |
| 7 Dữ liệu phòng phải gửi | **Đã sửa ở bản 0.2** (dữ liệu giả, nhập tay, nhập Excel); còn một chữ sót (G1) và các lỗi của đường nhập (C4, C5), đường nhập tay thiếu ô cờ (C1) |
| 8 Chỗ dư | Mục 5 |
| A1 hỏi: quyết 16 | Có đổi dữ liệu Thu mua ngoài ý muốn; hoàn tác không chắc trả đúng giá trị cũ (C4) |
| A1 hỏi: gác hai lớp | Đúng ở bước tải lên và ghi thật; sai ở hoàn tác (`import.delete`); hở ở xem lô, nhật ký, tệp gốc (C5) |
| A1 hỏi: script demo | Chặn bằng `APP_ENV == "prod"` lách được qua worker, `run -e`, đường hầm, deploy thiếu tệp compose (C6) |

Kết luận: **trả lại**.

## Vòng 2 (14/12/2026)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 (rà vòng 2) | 14/12/2026 | Agent rà kế hoạch (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Rà bản 0.3 (commit bb6ac0e78, merge 7421e8cb4) đối chiếu mã nguồn. Chỉ ghi phần này, không sửa tệp khác, không commit.

### V2.1 Sáu lỗi chặn vòng 1

| Mã | Tình trạng | Căn cứ |
|---|---|---|
| C1 | Đã sửa. Bỏ tích sẵn, thêm ô *Nơi gia công* ở biểu mẫu nhà cung cấp. Còn phụ thuộc Thu mua bật ô (xem V2.3 S2) | phase-01:42; phase-02:51-54; plan:126-127 |
| C2 | Đã sửa. Hàm kiểm che chi tiết pháp lý khi thiếu `legal_name.read`, nơi được phép dùng cổng cũ, sản phẩm lọc theo `apply_scope`, hợp đồng ngoài phạm vi chỉ hiện câu không mã | phase-01 mục 4; phase-02:66-67 |
| C3 | Đã sửa về thiết kế (hai đường riêng, gác `supplier_license.write` cộng phạm vi đọc). Có ca K28 khóa việc gửi kèm `name`. Lỗ còn lại ở V2.2 | phase-01:87-98, 190-191; phase-03:47 |
| C4 | Phần lớn đã sửa: chỉ đổi ba cột, kiểm phạm vi ghi, trùng mã là lỗi, bỏ dòng xóa mềm, hoàn tác chỉ trả ba cột, có `revert_blockers`. Còn một chỗ hoàn tác dòng tạo mới gần như luôn bị từ chối (V2.3 S3) | phase-01:250-264 |
| C5 | Đã sửa về thiết kế. Bước `view` không đổi hành vi đối tượng cũ nếu làm đúng (V2.2) | phase-01:21, 241-250; phase-03:45 |
| C6 | Đã sửa: danh sách trắng `APP_ENV == "dev"` hoặc rỗng cộng `DEV_MODE`, bắt `--db` khớp `settings.DB_NAME`, từ chối tên DB prod. Ghi nhận ở V2.4 G1 | phase-01:294-298 |

### V2.2 Trả lời hai câu soi kỹ

**C3, người chỉ có `supplier_license` có sửa được cột Thu mua không?** Theo kế hoạch thì không, với điều kiện mã làm đúng ba việc
mà kế hoạch chưa viết thành chữ:
- Đường `PATCH /api/contracts/{cid}/processing-flags` phải dùng schema riêng chỉ ba trường, nên đặt `extra="forbid"` hoặc bỏ qua
  trường lạ; **không** dùng lại `ContractUpdate` rồi `setattr` vòng `model_dump(exclude_unset=True)` như đường `PATCH /{cid}` cũ
  (`contract/controller.py`, vòng setattr của hàm cập nhật), và **không** gọi `_fill_party`. Ca K28 (phase-03:47) đã khóa trường
  `name`; nên thêm một ca gửi `end_date`, `company_id`, `signed` để chắc schema riêng.
- Đường `POST /api/suppliers/{sid}/processing-contracts/mark` phải lọc `apply_scope(..., "contract", ..., "read")` **trong câu
  UPDATE**, không đếm trước rồi cập nhật theo `supplier_id` trần; nếu không, nút *Đánh dấu cả N* chạm cả hợp đồng ngoài phạm vi.
- `is_renewing` đặt trên hợp đồng không gia công vẫn làm đổi kết quả lọc `expiry=renewing` của Thu mua. Nên để đường mới từ chối
  `is_renewing = 1` khi `is_processing = 0` (ghi nhận).

**C5, bước `view` có đổi hành vi đối tượng nhập cũ không?** Không, nếu: (a) `_guard_module(..., "view")` trả qua khi đối tượng không
khai `view` (như khuôn `file` hiện có); (b) danh sách lô loại đối tượng thiếu quyền **trong câu SQL trước `q.count()`**
(`import_tool/service.py:110-140` đếm rồi mới phân trang; lọc sau khi lấy trang sẽ sai tổng và trang rỗng); (c) thêm mô-đun 7, 8 vào
`_SUBSYSTEM_MODULES` để lọc theo phân hệ ra đúng. Hàm `distinct_creators` vẫn liệt kê người tạo của mọi lô, lộ tên người nhập hợp
đồng gia công cho người không xem được lô (ghi nhận). Kế hoạch nói *bài kiểm nhập Nhân sự và định mức bao bì cũ phải xanh nguyên*
(phase-01:243) là đúng cổng; nên ghi rõ ý (b) vào mục 9.1.

### V2.3 Điểm mới

**Chặn**

- **C7. Phòng không tự nhập được hợp đồng gia công, cũng không tự cập nhật được hạn khi gia hạn.** phase-01:221-230 chỉ giao vai trò
  Sản xuất `contract.read`, không `contract.create`, không `contract.write`. Hệ quả đối chiếu mã:
  1. Nhập tay (plan:122): chỉ *đánh dấu* hợp đồng Thu mua đã nhập. Hợp đồng chỉ có trên Drive của phòng (plan:37) thì phòng không có
     đường tạo trên màn.
  2. Nhập Excel đối tượng 7 gác `create` bằng `contract.create` (phase-01:247; phase-02:125), vai trò mẫu không có, plan:128 chỉ dặn
     quản trị gán `import`. Kể cả dòng trùng mã chỉ đánh dấu ba cột cũng bị gác bằng `contract.create`.
  3. Khi hợp đồng gia hạn, ngày hết hạn mới là cột của bảng hợp đồng; đường `processing-flags` chỉ ghi ba cột mới, nên phòng phải
     nhờ Thu mua sửa `end_date` cho mỗi lần gia hạn. Vòng nhắc hạn 90 ngày không đóng được bởi chính người nhận nhắc.
  Như vậy HGP-09 (plan:66) và nguyên tắc *phòng tự nhập sau khi phần mềm xong* (plan:116-119) không đạt với vai trò mẫu.
  Hướng sửa gợi ý (A1 chọn): giao vai trò Sản xuất `contract.create` phạm vi công ty và `contract.write` phạm vi `own`
  (`core/scoping.py:62` có sẵn chiều `owner = created_by`), như thế phòng sửa được hợp đồng mình tạo mà không chạm hợp đồng Thu mua;
  hợp đồng Thu mua đã có thì vẫn đi đường đánh dấu. Đối tượng 7: dòng mới gác `contract.create`, dòng trùng mã gác
  `supplier_license.write` cộng phạm vi đọc (như mục 2.4) thay vì `contract.create`. Nếu chủ dự án muốn Thu mua là nơi duy nhất nhập
  hợp đồng thì phải viết rõ thành quyết định và sửa HGP-09, plan mục 7, khung F cho khớp.

**Nên sửa**

- **S1.** Lọc `expiry` rẽ nhánh theo `is_processing` (phase-01 mục 3) cũng đổi kết quả công cụ MCP `erp_read` tài nguyên hợp đồng
  (`erp_read_tool.py:183-186` gọi thẳng `contract.controller.list_` với lọc `expiry`), trong khi nhãn `expiry_label` của tool vẫn
  theo 30 ngày. T03 (phase-03:103) chỉ kể ba công cụ, thiếu `erp_read`. Thêm vào T03.
- **S2.** Tab *Giấy phép* chỉ hiện khi nhà cung cấp đã có cờ hoặc đã có giấy (phase-02:62-65), cờ lại cần `supplier.write` của Thu mua
  (plan:126-127). Nơi gia công mới thì phòng phải chờ Thu mua bật ô mới thêm được giấy đầu tiên trên màn. Gợi ý: hiện tab cho người
  có `supplier_license.write` bất kể cờ, hoặc thêm đường riêng bật `is_processor` gác `supplier_license.write` theo đúng khuôn C3.
- **S3.** Hoàn tác dòng tạo mới của đối tượng 7 xóa mềm *theo `delete_block_reason`* (phase-01:261-263). Hàm này
  (`contract/controller.py:182-200`) chặn mọi hợp đồng đã ký, hoặc `active` đã tới ngày bắt đầu. Hợp đồng gia công nhập từ Excel hầu
  hết đã ký và đang hiệu lực, nên *Hoàn tác cả lô* gần như luôn bị từ chối, trái với lời hứa ở khung F (phase-02:121). Gợi ý: dòng do
  chính lô tạo, chưa sửa sau lô, chưa có tệp thì cho xóa mềm, không xét `delete_block_reason`.
- **S4.** Quyết 18 (plan:112) **có tạo hai nguồn cho cùng một hạn** khi một hợp đồng gia công vừa nằm ở `tab_contract`, vừa được nhập
  làm giấy loại 7 trong hồ sơ pháp lý P3 (`core/legal_codes.py`, `LegalDocType.PROCESSOR_CONTRACT = 7`) với `valid_to` riêng:
  - hàm kiểm báo hai lần qua nhóm *Hợp đồng* và nhóm *Pháp lý sản phẩm*, và khi một bên gia hạn mà bên kia chưa thì hai câu ngược nhau;
  - màn hạn D liệt kê hai lần, vì bảng giấy pháp lý đọc `GET /api/legal-documents/expiring`
    (`legal_name/document_controller.py:28-46`) không có tham số bỏ loại 7.
  Không chặn vì hai nơi khác mục đích và kế hoạch đã báo anh Được (plan:114). Nên thêm: câu HDSD *gia hạn hợp đồng thì sửa ở màn Hợp
  đồng, giấy loại 7 trong hồ sơ pháp lý là bản nộp cơ quan*; ở màn hạn D gắn nhãn *(hồ sơ pháp lý)* cho dòng loại 7; và ghi phương
  án dài hạn ở cột *Hướng khác* làm việc kế khi P3 mở lại.
- **S5.** Mục 9.1 nên ghi rõ cách lọc lô ở máy chủ (V2.2 ý b) và mô-đun 7, 8 vào `_SUBSYSTEM_MODULES` (V2.2 ý c).
- **S6.** Mục 2.4 nên ghi rõ schema riêng `extra="forbid"`, không `_fill_party`, và lọc phạm vi trong câu UPDATE của đường *mark*
  (V2.2 câu C3).

**Ghi nhận**

- **G1.** Tên DB: theo nhật ký triển khai, prod là `procurement`, dev VPS là `procurement_dev`; `.env.example` mặc định
  `DB_NAME=procurement`. Hằng *tên DB prod* trong script sẽ chặn luôn máy local nào để tên mặc định. Chấp nhận được (an toàn hơn),
  chỉ cần câu báo lỗi hướng dẫn đổi tên DB local.
- **G2.** `APP_ENV: prod` chỉ đặt ở dịch vụ `api` (`docker-compose.production.yml:52`); worker và beat không có. Với danh sách trắng
  mới, `APP_ENV` rỗng còn cần `DEV_MODE` bật, prod không bật, nên chạy nhầm trong worker vẫn bị chặn. Đạt.
- **G3.** `distinct_creators` của danh sách lô không lọc theo `view` (V2.2).
- **G4.** Mặc định số ngày của `/api/legal-documents/expiring` là 180, màn hạn truyền cửa sổ 90 ngày theo kế hoạch; khớp.
- **G5.** Tiền lệ P3 ở `bom/card_service.py:60-100` trả câu cảnh báo pháp lý kể cả khi thiếu `legal_name.read`; kế hoạch 0.3 che chặt
  hơn tiền lệ, không lỗi của CR này.
- **G6.** N1 đến N14 còn lại: đã lướt bảng plan mục 10, các điểm đều có chỗ sửa tương ứng trong phase; không thấy điểm nào bị bỏ ngoài
  S1 (N1 lan sang `erp_read`) và S4 (N12, quyết 18).

### V2.4 Đi lại các khung theo vai người dùng

| Vai | Khung | Đi được | Vướng |
|---|---|---|---|
| Điều phối kho (`stock_coordinator`) | A Hợp đồng: chi tiết, nút *Đánh dấu hợp đồng gia công* | Có, nếu hợp đồng Thu mua đã nhập và trong phạm vi công ty | Không tạo được hợp đồng mới; gia hạn không sửa được ngày hết hạn (C7) |
| Điều phối kho | B Nhà cung cấp: tab Hợp đồng, cột *Còn lại*, *Đánh dấu cả N* | Có | Ô *Nơi gia công* cần Thu mua bật (S2) |
| Điều phối kho | C tab *Giấy phép*, khung chi tiết bấm cả dòng | Có, không cột nút (đúng D16) | Tab ẩn tới khi Thu mua bật cờ (S2) |
| Quản lý sản xuất (`stock_manager`) | C xóa giấy phép | Có (`supplier_license.delete`) | — |
| Điều phối kho, có `legal_name.read` | D màn hạn: bảng hợp đồng + bảng giấy pháp lý | Có | Một hợp đồng có thể hiện hai lần (S4) |
| Điều phối kho, không `legal_name.read` | D, E hàm kiểm | Có, chi tiết pháp lý bị che (C2 đạt) | — |
| Điều phối kho, được gán `import` | F nhập Excel giấy phép (đối tượng 8) | Có | — |
| Điều phối kho, được gán `import` | F nhập Excel hợp đồng (đối tượng 7) | **Không**: nút không hiện vì thiếu `contract.create` | C7 |
| Thu mua (Admin thu mua) | A, B cũ | Y như cũ; chỉ thêm ô, thêm cột | Lọc *Sắp hết hạn* đổi nghĩa cho hợp đồng gia công, cũng lan sang `erp_read` (S1) |
| Thu mua | F đối tượng 7 | Có nếu có `contract.create`; hoàn tác lô tạo mới gần như luôn bị từ chối | S3 |
| Quản trị | Script dữ liệu giả | Chỉ chạy ở dev, local; prod bị chặn hai lớp | G1 |

### V2.5 Kết luận vòng 2

C1 đến C6 đã sửa đủ ở mức thiết kế. Còn **một lỗi chặn mới, C7**: với vai trò mẫu, phòng Sản xuất không tự tạo được hợp đồng gia công
(trên màn lẫn Excel) và không tự sửa được ngày hết hạn khi gia hạn, trái HGP-09 và nguyên tắc phòng tự nhập. S1 đến S6 nên sửa cùng
lượt nhưng không chặn.

Kết luận vòng 2: **trả lại** (lỗi chặn: C7).

## Vòng 3 (14/12/2026)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 (rà vòng 3) | 14/12/2026 | Agent rà kế hoạch (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Rà bản 0.4 (commit 6350b067d, merge ded753f91), đọc từ `origin/erp-v2` vì cây làm việc chưa kéo. Số dòng dưới đây là số dòng của
bản 0.4 trên `origin/erp-v2`. Chỉ ghi phần này, không sửa tệp khác, không commit.

### V3.1 C7 đối chiếu mã

**Phạm vi `own` của `contract` có lọc theo `created_by` không?** Có. `SCOPE_FIELDS["contract"]` khai
`{"company": "company_id", "owner": "created_by"}` (`core/scoping.py:62`). Nhánh `own` (`core/scoping.py:765-768`) ra điều kiện
`Contract.created_by == user.id`; nhánh cộng `requester_id` không áp vì `Contract` không có cột đó. Trả lời câu A1 hỏi thêm: nếu
entity **có** trong `SCOPE_FIELDS` mà không khai `owner` lẫn `self` thì `own` **rơi về công ty chính** (`own_fallback`,
`core/scoping.py:795`), không ra `false()` cũng không ra *thấy hết*; chỉ khi entity **vắng hẳn** khỏi `SCOPE_FIELDS` mới ra `false()`
(`core/scoping.py:631`). Với `contract` thì đúng ý kế hoạch.

**Nhưng một vai trò không mang được hai phạm vi cho cùng một entity.** Xem lỗi chặn C8 ở V3.5.

Các ý còn lại của C7:

| Ý | Kết quả | Căn cứ |
|---|---|---|
| `processing-flags` ghi ba cột mới và `end_date`; `end_date` chỉ nhận khi hợp đồng đã có cờ | Đạt về chữ | phase-01:95, 103-105; K32 phase-03:54 |
| Schema riêng `extra="forbid"`, không `ContractUpdate`, không vòng `setattr`, không `_fill_party` | Đạt; K28 thử từng trường lạ, mong 422 | phase-01:100-102; phase-03:50 |
| Đường *mark* lọc phạm vi trong câu UPDATE, trả `rowcount` | Đạt | phase-01:107-108 |
| `is_renewing = 1` trên hợp đồng không gia công: 422 | Đạt; K31 | phase-01:106; phase-03:53 |
| Excel đối tượng 7 gác hai kiểu: dòng mới cần `contract.create` cộng phạm vi tạo sau `flush`; dòng trùng mã cần `supplier_license.write` cộng phạm vi đọc, chỉ đổi ba cột và `end_date` | Đạt; cổng mô-đun là `contract.create` **hoặc** `supplier_license.write` rồi gác lại từng dòng | phase-01:286, 294-300 |
| K33 vai trò Sản xuất tạo, sửa, xóa hợp đồng; K34 Thu mua không đổi | Ca đúng ý. K33 phải dựng vai trò **bằng seed thật**, không tự dựng quyền trong bài, mới bắt được C8 | phase-03:55-56 |

Ghi nhận về `end_date`: điều kiện *đã có cờ trước lời gọi* chặn được gửi một lần (K32 c), nhưng phòng gọi hai lần (bật cờ, rồi gửi
`end_date`) là sửa được ngày hết hạn của bất kỳ hợp đồng Thu mua nào trong phạm vi đọc. Đây là đánh đổi A1 đã chọn (đánh dấu hợp đồng
Thu mua là quyết 2); nhật ký ghi ngày cũ và mới (phase-01:110) nên truy được. Không chặn.

### V3.2 Đường `PATCH /api/suppliers/{sid}/processor-flag`

- **Phạm vi:** `supplier` là `PUBLIC` (`core/scoping.py:120`), nên đường này không có lọc dòng; ai có `supplier_license.write` bật, tắt
  được cờ của **mọi** nhà cung cấp mọi công ty. Đúng với cách nhà cung cấp đang dùng chung, chấp nhận được.
- **Lộ cột khác:** không, nếu schema riêng `extra="forbid"` như phase-01:100-101; K35 (c) gửi `bank_account`, `tax_code` mong 422
  (phase-03:57). Đạt.
- **Nên sửa (S7): tắt cờ đụng phân hệ của anh Được.** `is_processor` đang được đọc ở `bom/header_service.py:71` (đổi nơi làm của định
  mức sẽ báo 400 *Nơi làm phải là nhà cung cấp được đánh dấu nơi gia công*), `allowed_processor/matrix_service.py:25` (nơi bị tắt cờ
  biến khỏi ma trận nơi được phép) và `legal_name/record_party_scope_service.py:139`. Phòng tắt nhầm một nơi đang có định mức là làm đổi
  màn của P1 và P3. Gợi ý: đường hẹp chỉ cho **bật**; tắt thì vẫn qua biểu mẫu nhà cung cấp (`supplier.write`), hoặc tắt kèm câu cảnh báo
  số định mức, số dòng nơi được phép đang trỏ tới (cảnh báo, không chặn, đúng luật dự án). Thêm một ý vào K35.

### V3.3 Quyết 18, lớp lọc giấy loại 7

Hướng đúng: `tab_contract` thành nguồn hạn duy nhất của hợp đồng gia công; hàm kiểm lọc trên kết quả `detail=True`
(phase-01:194-205), màn hạn bỏ dòng loại 7 ở giao diện (phase-01:234-236; phase-02:106). Hết lo hai nguồn của vòng 2 (S4). Hai chỗ:

- **Nên sửa (S8): bài canh C24 đang tự so với chính nó.** phase-01:198-199 nói mã **không có** giấy loại 7 thì *dùng nguyên* `display`,
  `warning` của P3; C24 (phase-03:86) lại chạy trên dữ liệu không có giấy loại 7. Vậy C24 so kết quả P3 với kết quả P3, không bao giờ đi
  qua `_drop_processor_contract_docs`, nên không bắt được lệch luật như phase-01:204 mong. Sửa: bài canh ép đi qua hàm tính lại (bỏ một
  tập rỗng giấy) trên 20 mã đủ nhãn 5 đến 8, so với P3; thêm hai ca có giấy loại 7: (a) hồ sơ có loại 7 cùng giấy khác, (b) hồ sơ **chỉ
  có** loại 7.
- **Ghi nhận:** ca (b) trên là ca dễ sai. Bỏ hết giấy thì `record_state` ra 0, hồ sơ rơi khỏi `best_pool`, và `_assemble`
  (`legal_name/legal_check.py:96-124`) đi nhánh `best_rec is None` lấy nhãn trạng thái tay của mã, cộng nhánh *thiếu giấy tờ* có câu
  riêng. Hàm của CR này phải chép đủ các nhánh đó, không chỉ bước *nhãn = tình trạng + 2*. Lưu ý thêm: ở bản `detail`, `valid_to` đã
  thành chuỗi ISO, nên không gọi lại được `_worst_document_sentence` (hàm riêng của P3, lại cần `date`); kế hoạch tự lập câu là đúng.

### V3.4 S3, hoàn tác khi đã ký sẵn

Câu chữ phase-01:302-309 khớp cách hiểu A1 đã chấp nhận: dòng tạo mới xóa mềm **không xét `delete_block_reason`**, với điều kiện do
chính lô tạo, chưa sửa sau lô, chưa có tệp, trạng thái ký không đổi sau lô; đã ký từ lúc nhập vẫn hoàn tác được. K24 (phase-03:46)
khớp: ca (a) đã ký sẵn và đang hiệu lực thì hoàn tác được; (b) sửa ngày sau lô, (c) ký sau lô, (d) có tệp thì từ chối cả lượt. Ca (c)
cũng bị `updated_at` bắt, hai điều kiện trùng nhau nhưng không mâu thuẫn. Đạt.

Một ý **nên sửa (S9)** ở cùng chỗ: `POST /api/imports/{bid}/revert` (`import_tool/controller.py:207-217`) chỉ gác `import.delete` và
cổng mô-đun, **không** kiểm người hoàn tác có phải người tạo lô, cũng không lọc phạm vi từng dòng. Với đối tượng 7, cổng `revert` là
*như `create`* (phase-01:287), tức `contract.create` hoặc `supplier_license.write`. Một người phòng Sản xuất công ty A, được gán
`import.delete`, hoàn tác được lô của người khác: xóa mềm hợp đồng công ty B và trả bốn cột của hợp đồng Thu mua về giá trị cũ, dù
không có `contract.delete`. `revert_blockers` của đối tượng 7 nên thêm điều kiện: mọi dòng của lô phải nằm trong phạm vi ghi
(`apply_scope(..., "contract", ..., "write")`) của người hoàn tác với dòng tạo mới, và phạm vi đọc cộng `supplier_license.write` với
dòng cập nhật. Thêm một ý vào K26 hoặc K24.

### V3.5 Điểm mới

**Chặn**

- **C8. Vai trò mẫu Sản xuất không thể vừa `contract` read, create phạm vi công ty vừa `contract` write phạm vi `own`.** phase-01:252-253
  ghi cả hai cho cùng `stock_coordinator` và `stock_manager`. Mã không chở được điều đó:
  - `tab_permission` mỗi dòng là một cặp (vai trò, entity) với **một** cột `scope` chung mọi hành động (`role/model.py:23-41`);
  - seed khai `entity: ([hành động], phạm vi)` trong một dict, mỗi entity một khóa (`seed.py:193`, `seed.py:804-808`);
  - `_grant_scope_condition` lấy phạm vi của grant (vai trò) có hành động đó (`core/scoping.py:1109-1146`).
  Người viết mã buộc phải chọn một: để `company` thì phòng sửa được **mọi** hợp đồng Thu mua của công ty qua `PATCH /api/contracts/{cid}`
  (`contract/controller.py:168-179` chỉ lọc phạm vi `write` rồi `setattr` mọi trường), mở lại đúng lỗ C3; để `own` thì phòng không đọc
  được hợp đồng Thu mua, mất đường đánh dấu và màn hạn. K33 (c) và (d) không thể cùng đạt với một vai trò.
  Hướng sửa gợi ý: tách thành **hai vai trò mẫu** gán cùng nhau. Vai trò Kho giữ `contract` read, create phạm vi `company`; thêm một vai
  trò mới, ví dụ `processing_contract_owner` *Sản xuất: sửa hợp đồng mình tạo*, chỉ `contract` write phạm vi `own`. Hợp theo grant cho
  đúng ý: đọc, tạo theo công ty; ghi chỉ hợp đồng mình tạo. Cập nhật phase-01 mục 7, plan mục 7, bài HDSD (quản trị gán cả hai), và K33
  dựng người dùng bằng đúng hai vai trò seed.

**Nên sửa**

- **S7.** Đường `processor-flag` chỉ bật, hoặc tắt kèm cảnh báo (V3.2).
- **S8.** Bài canh C24 phải đi qua hàm tính lại, thêm hai ca có giấy loại 7 (V3.3).
- **S9.** Hoàn tác lô đối tượng 7 kiểm phạm vi từng dòng của người hoàn tác (V3.4).
- **S10.** Nút *Sửa* trên chi tiết hợp đồng *ẩn với hợp đồng người khác tạo khi chỉ có phạm vi người tạo* (phase-02:37-38, 163), nhưng
  `_out` của hợp đồng (`contract/controller.py:83-97`) không trả `created_by` hay cờ quyền sửa, và quyền ở giao diện chỉ biết *có
  `contract.write`*. Kế hoạch cần nói cách giao diện biết: thêm trường `can_edit` vào kết quả chi tiết (tính bằng `apply_scope(...,
  "write")`, chỉ thêm, không đổi trường cũ). Thiếu thì phòng thấy nút *Sửa* trên hợp đồng Thu mua rồi lưu ra 404.

**Ghi nhận**

- **G7.** Có `contract.create`, phòng cũng tạo được hợp đồng **không** gia công trên màn Hợp đồng của Thu mua (bỏ tích ô). Chấp nhận
  được (theo luật linh hoạt, không chặn); bài HDSD nên nói phòng chỉ nhập hợp đồng gia công.
- **G8.** `PATCH /api/contracts/{cid}` cũ không kiểm lại phạm vi sau khi đổi `company_id`; người phạm vi `own` đổi được công ty ký của
  hợp đồng mình tạo sang công ty ngoài phạm vi tạo. Lỗ có sẵn từ trước, không do CR này; báo A1 để mở việc riêng nếu cần.
- **G9.** Bảng plan mục 10.2 và các điểm S1, S2, S5, S6, G1, G3 của vòng 2: đã có chỗ sửa tương ứng (T03 thêm `erp_read`; tab *Giấy
  phép* và đường `processor-flag`; lọc lô trong SQL trước `q.count()`, `distinct_creators` lọc cùng tập, mô-đun 7, 8 vào
  `_SUBSYSTEM_MODULES` ở phase-01:273-282; câu hướng dẫn `--db` ở K20).

### V3.6 Đi lại vai người dùng (chỉ các khung đổi ở bản 0.4)

| Vai | Việc | Đi được | Vướng |
|---|---|---|---|
| Điều phối kho, hai vai trò sau khi sửa C8 | Thêm hợp đồng gia công trên màn, nhập Excel dòng mới | Có | — |
| Điều phối kho | *Gia hạn hợp đồng* trên hợp đồng mình tạo hoặc hợp đồng Thu mua đã đánh dấu | Có (`processing-flags`) | — |
| Điều phối kho | Mở chi tiết hợp đồng Thu mua | Đọc được, có nút đánh dấu, gia hạn | Nút *Sửa* có thể hiện nhầm (S10) |
| Điều phối kho | Bật *Nơi gia công* cho nơi mới, thêm giấy phép đầu tiên | Có (`processor-flag`), không chờ Thu mua | Tắt nhầm đụng định mức (S7) |
| Điều phối kho, có `import.delete` | Hoàn tác lô hợp đồng | Có, kể cả lô của người khác | S9 |
| Điều phối kho, có `legal_name.read` | Màn hạn: bảng pháp lý sản phẩm | Không còn dòng loại 7 trùng | — |
| Thu mua | Màn Hợp đồng, Nhà cung cấp | Y như cũ (K34) | — |

### V3.7 Kết luận vòng 3

C7 đã sửa đúng hướng về đường riêng, schema, Excel và hoàn tác; quyết 18 và S3 đạt. Còn **một lỗi chặn, C8**: cách giao quyền
*`contract` read, create phạm vi công ty cộng write phạm vi `own` trên cùng một vai trò* không biểu diễn được trong bảng quyền, và làm
theo cách dễ nhất (để `company`) là mở lại lỗ C3. Sửa bằng hai vai trò mẫu là xong, không đổi thiết kế khác. S7 đến S10 nên sửa cùng
lượt nhưng không chặn.

Kết luận vòng 3: **trả lại** (lỗi chặn: C8).

## Vòng 4 (14/12/2026)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.5 (rà vòng 4) | 14/12/2026 | Agent rà kế hoạch (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Rà bản 0.5 (commit 012254d1c, merge f152346e2), chỉ ba chỗ A1 giao. Số dòng là của bản 0.5. Chỉ ghi phần này, không sửa tệp khác,
không commit.

### V4.1 C8 ở phase-01 mục 7

| Ý | Kết quả | Căn cứ |
|---|---|---|
| `stock_coordinator`, `stock_manager` giữ `contract` read, create phạm vi `company` | Đạt | phase-01:269-270 |
| Vai trò mới `processing_contract_owner` chỉ `contract` write phạm vi `own`; quản trị gán cùng nhau; thiếu vai trò mới thì tạo được, không sửa được | Đạt | phase-01:262-281 |
| Có cả hai vai trò thì `apply_scope(..., "write")` ra đúng `own` | **Đạt.** `_grant_scope_condition` bỏ qua grant không có hành động đang xét (`if not p or not p.get(action): continue`, `core/scoping.py:1123-1126`), nên grant `company` của vai trò Kho (không có `write`) không mở rộng `write`; chỉ còn grant `own` của vai trò mới, ra `Contract.created_by == user.id` (`core/scoping.py:765-768`). Vai trò nền `employee` không có `contract` (bài canh `test_pham_vi_hop_dong_cr117.py:198`), nên không có grant thứ ba chen vào | mã |
| `can_edit` tính bằng `apply_scope(..., "write")` trên đúng hợp đồng, một `exists`, chỉ ở chi tiết | Đạt. Nên dùng chung đúng điều kiện của `_in_scope(..., "write")` (`contract/controller.py:64`) để nút và đường `PATCH` không lệch nhau | phase-01:286-288 |

**Sổ phải khai cho vai trò mới.** Câu *tên vai trò chỉ xuất hiện ở `seed.py`, không có sổ nào khác* (phase-01:274-275) **đúng về tệp**:
grep `stock_coordinator` cả `backend` lẫn `frontend-v2/src` chỉ ra `seed.py`; giao diện không có bảng nhãn mã vai trò. Nhưng trong
`seed.py` còn **một sổ thứ hai** là `ROLE_DESCRIPTIONS` (`seed.py:902`), seed điền mô tả cho vai mới qua `fill_role_description`
(`seed.py:942-955`). Không bắt buộc (bốn vai Kho cũng chưa có mô tả) nhưng màn vai trò theo bao-CR-428 dựa vào câu mô tả; vai trò mới
tên khó hiểu nếu thiếu. Ghi ở S12.

Ba điều có lợi đã kiểm:
- `seed_prod` tạo vai còn thiếu từ `STD_ROLES` mà không cần `SEED_FORCE_SYNC` (`seed.py:966-990`), nên vai mới tự có trên prod; quyền
  thêm vào hai vai Kho đã có thì không tự áp. Kế hoạch đã ghi A1 hỏi chủ dự án (phase-01:291). Đúng.
- Bài canh bậc phạm vi `test_pham_vi_thu_mua.py:860` duyệt mọi `STD_ROLES`: `contract` có `company` và `owner`, nên cả `company`
  lẫn `own` không bị báo. Xanh.
- **Ghi nhận cho người viết mã:** khóa `supplier_license` mới làm đỏ bốn bài đếm `len(ENTITIES) == 97`
  (`test_pham_vi_khai_du_b07.py:224`, `test_san_pham_p4_quyen_va_canh_cr814.py:20`, `test_san_pham_p5_quyen_api_cr815.py:77`,
  `test_san_pham_p6_vai_tro_mau_cr816.py:28`). Đây là việc của skill `them-entity-moi` (phase-01:259), không phải lỗi kế hoạch; nhắc
  để khỏi sửa nhầm thành *bỏ bài*.

### V4.2 Ca K33 (g, h), K35 (d, e), K36

- **K33 (g)** `can_edit` `true` với hợp đồng mình lập, `false` với hợp đồng Thu mua; **(h)** chỉ `stock_coordinator` sửa hợp đồng mình
  lập ra 403. Người dùng dựng bằng đúng hai vai trò seed (phase-03:58). Đạt, bắt được C8 nếu ai gộp lại một vai trò.
- **K35 (d)** gửi `is_processor = false`: 422, chỉ sang biểu mẫu nhà cung cấp, cờ giữ 1; **(e)** bật lại nơi đã bật: 200, không ghi nhật
  ký thừa (phase-03:60). Đạt, khớp S7.
- **K36** hoàn tác lô kiểm phạm vi từng dòng (phase-03:61): dòng công ty B, dòng tạo mới do người khác lập đều làm từ chối cả lượt; lô
  đối tượng 8 qua. Đạt, khớp S9.

### V4.3 C24, C25, C26 và hàm chép nhánh của `_assemble`

C24 nay ép mọi mã đi qua `_drop_processor_contract_docs` với `drop_types` rỗng (phase-01:214-216; phase-03:90); C25 thêm ba ca loại 7,
C26 khóa số truy vấn (phase-03:91-92). Hướng đúng. Đối chiếu từng nhánh `_assemble` (`legal_name/legal_check.py:96-124`) với danh sách
phase-01:206-210:

| Nhánh của P3 | Kế hoạch | Lệch |
|---|---|---|
| `name_id is None or not records`: nhãn tay, không câu (dòng 105-106), xét **trước** nhánh *không hồ sơ áp dụng* | **Không nêu** | Có. Hàm nhận mã có `records = []` mà đi thẳng nhánh *không hồ sơ áp dụng* thì ra nhãn 8 thay vì nhãn tay. Đường thật không chạm (mã không có giấy loại 7 dùng nguyên P3), nhưng C24 ép mọi mã qua hàm, nên phải có nhánh này và một mã *chưa có hồ sơ* trong 20 mã |
| `not applying`: nhãn 8, câu kê chiều loại (dòng 107-110) | Có | Không |
| `best_rec is None`: nhãn tay (dòng 111-112) | Có | Không |
| Còn lại: `best_rec = min(..., key=(state, record_no))`, nhãn = tình trạng + 2, câu khi nhãn từ 4 (dòng 101-102, 113-115) | Có, nhưng không nói khóa phụ `record_no` | Nhỏ: hai hồ sơ cùng tình trạng thì câu phải nêu hồ sơ số nhỏ hơn |
| Câu giấy xấu nhất: `max` theo (tình trạng, ngày hết hạn sớm nhất, ngày trống xếp cuối), tiền tố *Giấy* bỏ khi nhãn loại đã mở đầu bằng *Giấy* (dòng 79-93) | Nói *cùng mẫu câu* | Nhỏ: phải chép cả khóa xếp và luật tiền tố |
| Cuối hàm: nhãn 1 *thiếu giấy tờ* mà chưa có câu thì câu riêng (dòng 120-121), áp **mọi nhánh** | Nêu ở nhánh *nhãn tay* | Không, nếu áp ở cuối như P3 |

C24 cần thêm: một mã chưa có hồ sơ nào, một mã có hai hồ sơ áp dụng cùng tình trạng, một hồ sơ có hai giấy cùng tình trạng khác ngày.

**Lệch số nhãn ở phase-01:162.** Bảng hàm kiểm ghi *mỗi mã nhãn 5 đến 8 một dòng `product_legal_*`*. Theo `ProductLegalDisplay`
(`core/legal_codes.py:95-106`): 1 thiếu giấy tờ, 4 sắp hết hạn, 5 thiếu ngày, 6 hết hạn đang gia hạn, 7 hết hạn, 8 không hồ sơ áp
dụng. Làm đúng chữ *5 đến 8* thì **mất cảnh báo sắp hết hạn** (nhãn 4), đúng việc chính của CR, và mất cả nhãn 1; trong khi ví dụ câu
ngay dưới (*pháp lý sản phẩm sắp hết hạn*, phase-01:166) và C25 (a), (c) lại mong nhãn 4 và 1. Sửa chữ thành *nhãn 1 và 4 đến 8*
(hoặc đúng tập A1 muốn) ở phase-01:162 và phase-01:215. Ghi ở S11.

### V4.4 Điểm còn lại

**Chặn:** không có.

**Nên sửa (sửa chữ trong kế hoạch, không cần rà lại vòng nữa):**
- **S11.** phase-01:162 và 215: tập nhãn ra dòng `product_legal_*` là *1 và 4 đến 8*, không phải *5 đến 8* (V4.3).
- **S12.** Thêm một dòng `ROLE_DESCRIPTIONS["processing_contract_owner"]`, ví dụ *Sửa hợp đồng gia công do chính mình lập; gán kèm vai
  trò Kho sản xuất*; sửa câu phase-01:274-275 cho đúng là hai chỗ trong `seed.py`.
- **S13.** phase-01:206-210 thêm nhánh *mã chưa có hồ sơ: nhãn tay* đứng trước nhánh *không hồ sơ áp dụng*; nêu khóa phụ `record_no` và
  khóa xếp giấy của câu; C24 thêm ba mã ở V4.3.

**Ghi nhận:**
- `can_edit` và `PATCH` dùng chung một điều kiện phạm vi (V4.1).
- Bốn bài đếm 97 entity sẽ đỏ khi thêm `supplier_license`; nâng số theo skill `them-entity-moi`.
- Người dùng có thêm một vai trò khác mang `contract` write phạm vi `company` (ví dụ ai đó kiêm Thu mua) thì quyền sửa hợp lên theo vai
  rộng hơn; đó là đúng luật hợp quyền, không phải lỗ.

### V4.5 Kết luận vòng 4

C8 đã sửa đúng với mã: hai vai trò, hợp quyền theo grant cho `write` ra đúng `own`, `can_edit` tính cùng điều kiện. K33, K35, K36 đúng ý.
C24 đến C26 đúng hướng. Không còn lỗi chặn; S11 đến S13 là sửa chữ trong kế hoạch, làm trước khi viết mã hoặc ngay đầu P1, không cần
rà thêm vòng. Riêng S11 phải sửa trước khi viết `check_service`, vì làm đúng chữ hiện tại là mất cảnh báo sắp hết hạn của pháp lý sản
phẩm.

Kết luận vòng 4: **được duyệt** (kèm nên sửa S11, S12, S13).
