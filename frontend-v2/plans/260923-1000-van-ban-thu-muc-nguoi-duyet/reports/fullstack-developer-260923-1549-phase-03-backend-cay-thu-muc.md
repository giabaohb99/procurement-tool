# Phase 03 — Backend cây thư mục — Báo cáo triển khai

Status: DONE

## Tệp đã tạo

`backend/app/modules/doc_catalog/`:
- `folder_constants.py` (66d) — `FolderKind`, `FolderStatus`, `FolderAccessLevel` (khai sớm cho phase 04), `MAX_DEPTH=6`, `COMPANY_ROOT_DEFAULT_ACCESS`, `LINK_MODE_*`.
- `folder_model.py` (65d) — `DocFolder` (`tab_doc_folder`), không FK (cùng quy ước `doc_catalog`).
- `folder_link_model.py` (36d) — `DocumentFolderLink` (`tab_document_folder_link`), UNIQUE(document_id, folder_id).
- `folder_schema.py` (72d) — `FolderCreate/Update/MoveIn/ReorderIn/LinkIn/UnlinkIn`, `DocumentFolderSetIn`.
- `folder_naming.py` (45d) — gập dấu + kiểm tên trùng anh em (tách khỏi `folder_service` để < 200 dòng).
- `folder_root_service.py` (47d) — `ensure_company_roots(db, actor=0)`.
- `folder_service.py` (183d) — CRUD thư mục thường: create/update (rename+archive cascade+restore)/reorder/delete.
- `folder_move_service.py` (71d) — `move_folder` (rebalance path/depth cả nhánh bằng 1 UPDATE).
- `folder_tree_service.py` (191d) — `tree`, `breadcrumb_map`, `get_detail`, `search_folders`, đếm trực tiếp+cả nhánh khử trùng. Điểm nối ACL: `_visible_folder_ids()` (hiện trả `None`).
- `folder_link_service.py` (167d) — `resolve_default`, `set_folders`, `add`, `remove`, `ensure_not_orphan`, `on_company_change`.
- `folder_link_bulk_service.py` (122d) — `folders_for_documents`, `primary_folder_path_for_documents` (cho serializer), `move_documents`, `bulk_unlink` (hàng loạt, trả `{moved, denied}`).
- `folder_link_query.py` (36d) — `folder_documents_condition(db, folder_id, include_subfolders)` — EXISTS, dùng ở `document/controller.py`.
- `folder_controller.py` (160d) — router `/api/doc-folders` + `document_folder_router` (`/api/documents/{id}/folders`).

Test: `test/backend/test_van_ban_thu_muc.py` (33 ca — CRUD/move/archive/delete/tree/search), `test/backend/test_van_ban_thu_muc_gan.py` (18 ca — resolve_default/orphan/primary/company-change/clone/batch). Cả hai + `test_pham_vi_khai_du_b07.py` = **61 passed**.

Migration: `backend/migrations/versions/e4a1c9d572b6_duoc_cr475_thu_muc_van_ban.py` (viết tay theo mẫu `05a62d38a47a`/`c5e2a8b31d47`, không autogenerate+trim — xác nhận KHÔNG lệch bằng cách chạy `alembic revision --autogenerate` sau khi upgrade và grep không thấy `doc_folder`/`default_folder_id` trong diff, rồi xóa file chẩn đoán). `down_revision = 05a62d38a47a`, head mới `e4a1c9d572b6`. Test round-trip: `upgrade head` → `downgrade -1` → `upgrade head` sạch, dữ liệu backfill lại đúng (14 thư mục pháp nhân, 5 liên kết văn bản, 0 văn bản mồ côi trên DB local).

⚠️ Đếm `company_id=0`/NULL trên local: **0/5 văn bản** — bước dữ liệu ghi rõ trong migration là CỐ Ý bỏ qua nhóm đó (không có ở local để kiểm chứng cách xử lý nào đúng); phải đếm lại trên dev-UAT/prod trước khi upgrade.

## Tệp đã sửa

- `document/model.py` — chỉ thêm đoạn chú thích "quan hệ" gần `book_id` (không thêm cột/`relationship`, quan hệ hoàn toàn qua bảng nối).
- `document/schema.py` — `DocumentCreate`/`DocumentUpdate` thêm `folder_ids: list[int] | None`, `primary_folder_id: int | None`; `DocumentOut` thêm `folders: list[dict] = []`, `primary_folder_path: str = ""`.
- `document/serializer.py` — `serialize_many` nạp `folder_link_bulk_service.folders_for_documents` + `primary_folder_path_for_documents` (mỗi thứ đúng 1 câu SQL JOIN cho cả trang) rồi gắn vào từng dòng.
- `document/service.py` — `create_document` loại `folder_ids`/`primary_folder_id` khỏi payload ORM rồi gọi `folder_link_service.set_folders` sau khi có `doc.id`; `update_document` bắt `company_id` đổi → `on_company_change`, và áp `folder_ids` nếu form gửi kèm (SAU khi đổi company); `delete_document` dọn `DocumentFolderLink` mồ côi (không FK, không ai dọn hộ).
- `document/clone_service.py` — `create_clones` gọi `folder_link_service.ensure_not_orphan(db, clone, actor)` ngay sau khi có `clone.id` → bản sao tự vào thư mục pháp nhân của pháp nhân nhận.
- `document/controller.py` (**SHARED**, đã có agent khác vừa thêm `sort` + `approval_preview_router` khi tôi sửa) — chỉ thêm MỘT khối trong `_list_query`, đọc thẳng `request.query_params.get("folder_id"/"include_subfolders")`, KHÔNG đổi chữ ký hàm nào để tránh đụng việc đang làm song song.
- `doc_catalog/model.py` — `DocType.default_folder_id: BigInteger default=0`.
- `doc_catalog/schema.py` — `DocTypeCreate/Update` thêm `default_folder_id` (đi qua `make_crud_router` sẵn có, không cần sửa `controller.py`).
- `company/service.py` — `create_company` gọi `folder_root_service.ensure_company_roots(db, user_id)` sau khi tạo pháp nhân.
- `core/permissions.py` — thêm entity `doc_folder` + nhãn "Văn thư › Cây thư mục".
- `core/scoping.py` — `SCOPE_FIELDS["doc_folder"] = PUBLIC` kèm ghi chú giải thích vì sao (không phải "quên khai" — lọc thật nằm ở `folder_tree_service`, phase 04 thay).
- `core/all_models.py` — nạp `folder_model`/`folder_link_model` cho alembic autogenerate.
- `app/main.py` (**SHARED**) — thêm import + `include_router` cho `doc_folder_router` + `document_folder_router`, đặt cạnh `doc_type_router`.
- `app/seed.py` — `doc_folder` thêm vào `vanban_xem` (chỉ đọc) + `vanban_sua` (đủ CRUD); vòng `setdefault` cuối tệp cấp `read` cho MỌI vai trò (cùng vị trí với vòng `dossier_type`, sau cả `hr_leave`/`coffee_*`); `run()` gọi `ensure_company_roots(db)` sau `seed_document_phase1`. **Quyết định:** KHÔNG thêm `doc_folder` vào `_SYS_ENTITIES` — theo đúng cách `document`/`document_book`/`doc_type` đang làm, nên `pur_manager` tự có đủ quyền qua `_PUR_MANAGER_PERMS` (nhất quán với các khóa Văn thư khác, không phải một lỗ riêng).
- `app/seed_prod.py` — gọi `ensure_company_roots(db)` sau `bootstrap_admin_account`.
- `test/backend/test_pham_vi_khai_du_b07.py` — cập nhật đếm ENTITIES/SCOPE_FIELDS 66→67, thêm đoạn docstring giải thích `doc_folder`.

## API — hình dạng JSON (frontend cần)

Tất cả bọc trong `{success, message, data}` như chuẩn chung.

### `GET /api/doc-folders/tree?include_archived=`
`data` = mảng PHẲNG (client tự dựng cây theo `parent_id`, giống `help_center`):
```json
{
  "id": 5, "company_id": 1, "parent_id": 0, "kind": 1, "kind_label": "Thư mục pháp nhân",
  "name": "CÔNG TY TNHH DEGO HOLDING", "code": "", "path": "/5/", "depth": 1,
  "sort_order": 0, "status": 1, "status_label": "Đang dùng",
  "document_count": 3, "document_count_branch": 12
}
```
`name` của thư mục pháp nhân = tên Company (đọc lúc trả về, không lưu). `document_count` = trực tiếp trong thư mục; `document_count_branch` = cả nhánh, đã khử trùng văn bản nằm ở nhiều thư mục con. Cả hai đã lọc theo quyền ĐỌC văn bản của người gọi (`document/access_service.visible_condition`) — **thư mục hiện ra nhưng số đếm có thể là 0** nếu người xem không đọc được văn bản bên trong.

### `GET /api/doc-folders/search?q=`
`data` = mảng, mỗi phần tử:
```json
{"id": 9, "name": "Hợp đồng", "company_id": 1,
 "path_display": "CÔNG TY TNHH DEGO HOLDING / Hợp đồng", "breadcrumb": [{"id":5,"name":"CÔNG TY..."},{"id":9,"name":"Hợp đồng"}]}
```
Trần 50 kết quả, gập dấu (không phân biệt hoa/thường/dấu).

### `GET /api/doc-folders/{id}`
Như node của `/tree` + `description` + `breadcrumb: [{id, name}]`. **CHƯA có** `my_level`/`effective_access` — đó là việc của phase 04.

### `POST /api/doc-folders` — body `FolderCreate`
```json
{"parent_id": 5, "name": "Hợp đồng", "code": "", "description": "", "sort_order": null}
```
`parent_id` bắt buộc > 0. Trả node chi tiết, 201.

### `PATCH /api/doc-folders/{id}` — body `FolderUpdate`
`{"name", "code", "description", "sort_order", "status"}` (tất cả optional). `status: 1` đang dùng, `2` ngừng dùng (kéo cả nhánh khi ngừng; khôi phục chỉ đúng thư mục đó, không tự bật lại con).

### `POST /api/doc-folders/{id}/move` — `{"new_parent_id": 7}`
### `POST /api/doc-folders/reorder` — `{"items": [{"id":1,"sort_order":1}, ...]}` (phải cùng cha)
### `DELETE /api/doc-folders/{id}` — chặn nếu còn con hoặc còn văn bản (đếm toàn hệ, không theo quyền người xóa).

### `POST /api/doc-folders/documents/link` — `{"document_ids":[1,2], "folder_id": 9, "mode": "add"|"replace"}`
### `POST /api/doc-folders/documents/unlink` — `{"document_ids":[1,2], "folder_id": 9}`
Cả hai trả: `{"moved": [1,2], "denied": [{"id": 3, "reason": "Không tìm thấy hoặc không có quyền"}]}`. `moved` là DANH SÁCH id (không phải số đếm).

### `PUT /api/documents/{id}/folders` — `{"folder_ids": [9, 12], "primary_id": 9}`
Đặt lại TOÀN BỘ thư mục của một văn bản. `data` trả về = `[{id, name, is_primary}, ...]` của văn bản đó (không phải object thư mục).

### Mở rộng `GET /api/documents`
Thêm hai query param KHÔNG có trong `FILTERABLE` whitelist (đọc trực tiếp trong `_list_query`): `folder_id` (int) + `include_subfolders` (`"1"`/`"true"`). Không truyền `folder_id` thì hành vi cũ giữ nguyên 100%.

### `DocumentOut` / serializer thêm
```json
"folders": [{"id": 9, "name": "Hợp đồng", "is_primary": true}],
"primary_folder_path": "CÔNG TY TNHH DEGO HOLDING / Hợp đồng"
```
`folders[].name` đã tự rơi về tên Company khi đó là thư mục pháp nhân (không cần frontend tự xử lý chuỗi rỗng).

### Tạo/sửa văn bản (`POST /api/documents`, `PATCH /api/documents/{id}`)
Nhận thêm `folder_ids: number[] | null` + `primary_folder_id: number | null`. Bỏ trống ở TẠO → tự vào thư mục mặc định của loại (`DocType.default_folder_id`, nếu còn dùng + đúng pháp nhân) rồi mới tới thư mục pháp nhân. Bỏ trống ở SỬA → **không đụng thư mục hiện tại** (khác lúc tạo).

### `DocType` (`/api/doc-types`, generic CRUD có sẵn)
Thêm field `default_folder_id: number = 0` vào Create/Update/Out — không có màn riêng, đi qua form Loại văn bản hiện có.

## Quyền

Entity mới `doc_folder` (ENTITIES 66→67, `SCOPE_FIELDS["doc_folder"] = PUBLIC`). Seed: MỌI vai trò có `read`; `vanban_sua` có thêm `create/write/delete`; `admin`/`pur_manager` tự có đủ qua cơ chế sẵn có. **Chưa có ACL theo thư mục** (phase 04) — ai có `doc_folder.read` thấy TOÀN BỘ cây kể cả nhánh pháp nhân không thuộc phạm vi mình; số đếm văn bản vẫn đúng vì lọc riêng qua `document.access_service`.

## Điểm nối cho phase 04 (đã thiết kế sẵn, chưa cắm)

1. `folder_tree_service._visible_folder_ids(db, user) -> set[int] | None` — hiện `return None`. Phase 04 thay THÂN hàm này bằng `folder_access_service.effective_levels(...)` lọc mức ≥ VIEW; mọi hàm public trong `folder_tree_service.py` đã gọi qua đúng một điểm này (`tree`, `search_folders`).
2. `DocFolder.default_access` đã có cột (SMALLINT, nullable), `FolderAccessLevel` (0 Riêng tư·1 Xem·2 Đóng góp·3 Quản lý) đã khai ở `folder_constants.py`; thư mục pháp nhân được gán `CONTRIBUTE=2` lúc tự sinh. Thư mục thường tạo mới có `default_access=NULL` (chưa khai, kế thừa).
3. `folder_controller.py` mọi route gác bằng `require("doc_folder", ...)` — phase 04 cần THÊM `ensure_level(...)` sau đó (không thay `require`), và đổi `get_folder_or_404` → 404 khi không thấy (hiện tại 404 chỉ xảy ra khi ID không tồn tại, đúng luật tạm thời).
4. `folder_link_service`/`folder_link_bulk_service` mới kiểm quyền SỬA văn bản (`access_service.can(..., "write")`) — CHƯA kiểm quyền ĐÓNG GÓP của thư mục đích. Phase 04 cần cộng thêm cửa đó ở `add`, `set_folders`, `move_documents`.

## Quyết định không đoán / đã ghi lại

- Đếm `company_id=0` trên local = 0/5 văn bản → migration bỏ qua nhóm đó tường minh trong SQL (`WHERE d.company_id IS NOT NULL AND d.company_id <> 0`), ghi rõ lý do trong docstring migration, dặn đếm lại trước khi lên dev-UAT/prod.
- `doc_folder` KHÔNG vào `_SYS_ENTITIES` (giữ `pur_manager` có quyền) — theo đúng khuôn `document`/`document_book`/`doc_type`, coi cây thư mục là một phần nghiệp vụ Văn thư chứ không phải quản trị hệ thống.
- Ownership `ensure_company_roots` đặt ở `folder_root_service.py` thay vì `folder_service.py` như tên gợi ý trong đặc tả — thuần lý do 200-dòng/tệp (spec §"Service" cũng đòi "mỗi tệp < 200 dòng"); mọi lời gọi ngoài module đều qua `from app.modules.doc_catalog.folder_root_service import ensure_company_roots`, dễ tìm bằng grep.
- Route `PUT /api/documents/{id}/folders` đặt trong `folder_controller.py` (router riêng `document_folder_router`, prefix `/api/documents`) thay vì sửa `document/controller.py`, vì file đó đang có agent khác chỉnh song song — tránh xung đột, và tách quyền hạn rõ ràng (đây là API do phase 03 sở hữu).

## Kiểm thử

- Type/compile: `py_compile` sạch toàn bộ tệp mới+sửa.
- Unit: `test_van_ban_thu_muc.py` (33) + `test_van_ban_thu_muc_gan.py` (18) + `test_pham_vi_khai_du_b07.py` (10) = **61 passed**.
- Hồi quy có chủ đích (không chạy toàn bộ suite theo đúng giới hạn tài nguyên máy): `test_cay_tai_lieu_ban_clone/test_clone_phap_nhan_con/test_clone_tu_sinh_khi_ban_hanh/test_ke_hoach_clone/test_sao_chep_van_ban/test_document_version/test_document_access/test_van_ban_chong_xss/test_xuat_excel_van_ban/test_document_quan_he_cha_con/test_document_revoke_keeps_number` = 150 passed; `test_van_ban_trong_so/test_van_ban_xem_truoc_nguoi_duyet/test_nguoi_duyet_doc_duoc_van_ban/test_thu_tu_route_van_ban` (phase 01+02, kiểm không đụng việc song song) = 39 passed; `test_khoa_quyen_van_thu_theo_man_hinh/test_ho_so_nhan_su_dot1/test_document_phase1_seed/test_document_numbering_rule/test_document_template/test_document_import` = 56 passed.
- **1 lỗi PHÁT HIỆN nhưng KHÔNG PHẢI do phase 03**: `test_pham_vi_van_thu.py::test_b9_nhom_xuat_excel_va_danh_sach_ra_cung_mot_tap` gọi `doc_controller.list_documents(...)` bằng đối số VỊ TRÍ, lệch vì agent phase 02 vừa thêm tham số `sort` vào chữ ký hàm (`document/controller.py`) mà chưa cập nhật test này. Xác nhận bằng traceback (lỗi ở `get_perm_profile(db, user)` do `user` nhận nhầm object `Depends`, xảy ra TRƯỚC khi chạm tới logic của tôi) + `git diff --stat` cho thấy `test_pham_vi_van_thu.py` không có thay đổi. Cần agent phase 02 (hoặc ai chạm `sort`) sửa lời gọi test đó — không thuộc phạm vi/quyền sở hữu tệp của tôi.
- Migration: `upgrade head` → `downgrade -1` → `upgrade head` sạch; `alembic revision --autogenerate` sau khi ở head xác nhận không còn lệch nào liên quan `doc_folder`/`default_folder_id` (grep rỗng), phần lệch ~650 dòng còn lại là nợ kỹ thuật cũ của repo, không đụng tới.

## Việc còn treo / theo dõi

1. `test_pham_vi_van_thu.py::test_b9_...` — báo cho agent phase 02 (duoc-CR-474, tham số `sort`) sửa lời gọi vị trí.
2. Chưa xác nhận số liệu `company_id=0` trên dev-UAT/prod trước khi deploy migration này.
3. `duplicate_service.duplicate()` (nút «Sao chép», khác clone) KHÔNG được hook — nằm ngoài "Sửa" của cả spec phase 03 lẫn quyền sở hữu tệp của tôi; văn bản sao chép qua đường đó tạm thời không có thư mục cho tới khi ai đó sửa nó lần đầu (lúc đó `update_document` cũng KHÔNG tự thêm thư mục nếu `folder_ids` không được gửi). Nên cân nhắc thêm hook này ở một phase sau nếu route `/copy` thực sự cần nằm trong luật "không mồ côi".

**Status: DONE**
