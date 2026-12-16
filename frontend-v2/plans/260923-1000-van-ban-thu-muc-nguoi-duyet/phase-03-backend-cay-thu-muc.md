# Phase 03 — Backend cây thư mục

**Ưu tiên:** cao (chặn 04–07) · **Trạng thái:** ✅ xong (duoc-CR-475, 23/09/2026) · **Phụ thuộc:** không

## Bối cảnh
- Mẫu cây: `backend/app/modules/help_center/service.py` — `get_tree` (:21), `next_sort_order` (:55), `_validate_new_parent` (:84), xóa nhánh (:148-176), gập dấu `_fold` (:213)
- `backend/app/modules/document/model.py` — `tab_document` (`company_id` :174, `doc_type_id` :172)
- `backend/app/modules/doc_catalog/model.py` — `DocType` (chỗ thêm `default_folder_id`)
- `backend/app/modules/company/model.py` — `short_name` (:20)
- `backend/app/core/permissions.py`, `core/scoping.py`, `core/all_models.py`, `app/seed.py` (`_SYS_ENTITIES`), `app/seed_prod.py`
- Mẫu R2/QĐ-11: `work/model.py:34-155`

## Yêu cầu
- **Một cây chung.** Tầng gốc là **thư mục pháp nhân** — mỗi `Company` một thư mục hệ thống, tự sinh, không xóa/chuyển được; tên đọc từ pháp nhân (đổi tên pháp nhân là cây đổi theo).
- Thư mục thường chỉ nằm **dưới** một thư mục pháp nhân (không tạo ngang hàng gốc); sâu tối đa **6 cấp** tính cả gốc.
- Một văn bản nằm ở **nhiều** thư mục; một trong số đó là **thư mục chính** (hiện ở cột/breadcrumb).
- **Thư mục mặc định:** `DocType.default_folder_id` (tùy chọn). Lưu văn bản mà không chọn thư mục → vào thư mục mặc định của loại (nếu thuộc đúng pháp nhân của văn bản và đang dùng) → nếu không thì vào **thư mục pháp nhân**.
- Không văn bản mồ côi: gỡ thư mục cuối cùng → tự quay về thư mục pháp nhân. Đổi pháp nhân của văn bản mà nó chỉ đang ở thư mục pháp nhân cũ → chuyển sang thư mục pháp nhân mới.
- CRUD thư mục: tạo, đổi tên, mô tả, sắp thứ tự anh em, chuyển cha (trong cùng pháp nhân), ngừng dùng/khôi phục, xóa.
- Gắn/gỡ văn bản vào thư mục (một hoặc hàng loạt), đặt thư mục chính.
- Lọc `/api/documents` theo thư mục, có/không gồm thư mục con.

## Kiến trúc

**`tab_doc_folder`** (`doc_catalog/folder_model.py`)
| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | int PK | |
| company_id | int, idx | pháp nhân của cả nhánh (gốc kế thừa xuống) |
| parent_id | int, idx | `0` = gốc (chỉ thư mục pháp nhân) |
| kind | SMALLINT (`FolderKind`: 1 pháp nhân · 2 thường) | thư mục pháp nhân `kind=1`, duy nhất theo `company_id` |
| name | String(150) | rỗng với `kind=1` (tên lấy từ `Company`); thường thì duy nhất trong anh em (so gập dấu) |
| code | String(50) | tùy chọn |
| description | String(500) | |
| path | String(255), idx | `/1/5/9/` |
| depth | SMALLINT | 1…6 |
| sort_order | int | |
| status | SMALLINT (`FolderStatus`: 1 đang dùng · 2 ngừng dùng) | |
| default_access | SMALLINT | dùng ở phase 04 |
| created_by/updated_by/timestamps | | |

**`tab_document_folder_link`** (`doc_catalog/folder_link_model.py`)
`id` · `document_id` (idx) · `folder_id` (idx) · `is_primary` bool · `created_by` · `created_at` · UNIQUE(`document_id`, `folder_id`). Mỗi văn bản đúng một dòng `is_primary=1` (kiểm ở service + test).

**`tab_doc_type.default_folder_id`** int default 0.

**Service** (tách theo trách nhiệm, mỗi tệp < 200 dòng)
- `folder_service.py`: create/update/rename (tên trùng, độ sâu, cha đang dùng, cùng pháp nhân), `move` (chặn vòng bằng `path`, kiểm độ sâu cả nhánh, cập nhật `path/depth` cả nhánh bằng một `UPDATE ... LIKE prefix%` trong cùng giao dịch; cấm đổi pháp nhân và cấm chuyển thư mục pháp nhân), `reorder`, `archive` (cả nhánh), `delete` (chặn khi còn con hoặc còn văn bản — đếm toàn hệ, không lọc quyền), `ensure_company_roots(db)` (tạo thư mục pháp nhân còn thiếu — gọi trong seed + khi tạo pháp nhân mới).
- `folder_tree_service.py`: `tree(db, user)` = 1 truy vấn thư mục + 1 truy vấn cặp `(folder_id, document_id)` của văn bản xem được → số đếm **trực tiếp** và **cả nhánh (khử trùng văn bản)** cộng dồn trong Python; `breadcrumb(ids)` cho cả trang một lượt; `search_folders(q)` gập dấu, trả đường dẫn đầy đủ, trần 50. Có test đếm truy vấn.
- `folder_link_service.py`: `set_folders(doc, folder_ids, primary_id)`, `add/remove`, `move_documents(doc_ids, folder_id, mode=add|replace)`, `resolve_default(doc)`, `ensure_not_orphan(doc)`, `on_company_change(doc, old_company_id)`. Kiểm ACL **từng văn bản** (`access_service.ensure_can(write)`) + quyền đóng góp của thư mục (phase 04). Lô hàng loạt trả `{moved, denied:[{id, reason}]}`, ghi `audit.record` từng văn bản.
- Hook vào `document/service.py` lúc tạo/cập nhật/đổi pháp nhân, và vào đường tạo bản sao (`clone_service`) — bản sao vào thư mục pháp nhân của pháp nhân đích.

**API** `/api/doc-folders` (`doc_catalog/folder_controller.py`)
| Method | Đường |
|---|---|
| GET | `/tree?include_archived=` |
| GET | `/search?q=` |
| GET | `/{id}` (kèm `breadcrumb`, quyền hiệu lực của tôi) |
| POST | `` · PATCH `/{id}` · POST `/{id}/move` · POST `/reorder` · DELETE `/{id}` |
| POST | `/documents/link` `{document_ids, folder_id, mode}` · `/documents/unlink` |
| PUT | `/api/documents/{id}/folders` `{folder_ids, primary_id}` |

**Mở rộng `GET /api/documents`**: `folder_id` + `include_subfolders=1` → `EXISTS (link JOIN folder WHERE folder.path LIKE prefix%)` (EXISTS để văn bản ở 2 thư mục con không ra 2 dòng). Serializer thêm `folders:[{id, name}]`, `primary_folder_path` (một truy vấn cho cả trang). Tạo/sửa văn bản nhận `folder_ids` + `primary_folder_id`.

**Quyền**: ENTITIES +`doc_folder` («Thư mục văn bản»), `SCOPE_FIELDS["doc_folder"] = PUBLIC` (lọc thật nằm ở phase 04, không qua `apply_scope`); không vào `_SYS_ENTITIES` — xác nhận Quản lý thu mua có nên có không; seed `read` mọi vai trò, `create/write/delete` cho vai trò văn thư. Sửa số entity ở `test_pham_vi_khai_du_b07.py`.

**Migration** (gọt tay): 2 bảng + cột `default_folder_id` + chỉ mục; **bước dữ liệu**: tạo thư mục pháp nhân cho mọi `tab_company`, rồi `INSERT ... SELECT` gắn mọi văn bản vào thư mục pháp nhân của nó (`is_primary=1`). Văn bản `company_id=0` → vào thư mục pháp nhân đầu tiên? **Không đoán** — đếm trước trên bản sao prod, nếu có thì ghi rõ cách xử lý trong migration.

**Schema**: `max_length` khớp `String(n)` (CR-316).

## Tệp
- Tạo: `doc_catalog/folder_model.py`, `folder_link_model.py`, `folder_constants.py`, `folder_schema.py`, `folder_service.py`, `folder_tree_service.py`, `folder_link_service.py`, `folder_controller.py`, migration, `test/backend/test_van_ban_thu_muc.py`, `test_van_ban_thu_muc_gan.py`
- Sửa: `document/model.py` (quan hệ), `schema.py`, `serializer.py`, `controller.py`, `service.py`, `clone_service.py`; `doc_catalog/model.py` + `schema.py` (DocType); `company` service (sinh thư mục khi tạo pháp nhân); `core/permissions.py`, `core/scoping.py`, `core/all_models.py`, `app/main.py`, `app/seed.py`, `app/seed_prod.py`

## Các bước
1. Model + `all_models` → autogenerate → gọt → thêm bước dữ liệu.
2. `folder_service` + test (tên trùng, sâu 7 chặn, vòng A→B→C→A chặn, chuyển nhánh path đúng, không chuyển được thư mục pháp nhân/ra khác pháp nhân, xóa bị chặn, ngừng dùng cả nhánh).
3. `folder_link_service` + test (mặc định theo loại → pháp nhân, không mồ côi, đúng một thư mục chính, đổi pháp nhân, bản sao, lô có dòng bị từ chối).
4. `folder_tree_service` + test (đếm khử trùng, số truy vấn cố định).
5. API + router + quyền + seed; lọc `/api/documents`.
6. `upgrade head` local, seed, gọi thử `/docs`.

## Todo
- [x] Model + migration (kèm nạp dữ liệu cũ) — `e4a1c9d572b6`, xem báo cáo
- [x] folder_service + test — tách thêm `folder_naming.py`/`folder_move_service.py`/`folder_root_service.py` để giữ < 200 dòng/tệp
- [x] folder_link_service + mặc định + test — tách thêm `folder_link_bulk_service.py`
- [x] folder_tree_service + test
- [x] API + quyền + seed
- [x] `/api/documents` lọc thư mục/nhánh + serializer

Báo cáo đầy đủ (hình dạng JSON, quyết định, điểm nối cho phase 04):
`reports/fullstack-developer-260923-1549-phase-03-backend-cay-thu-muc.md`.

## Thành công khi
- Sau migration: mọi văn bản có đúng 1 thư mục chính; mỗi pháp nhân có đúng 1 thư mục gốc.
- Lọc cả nhánh dùng chỉ mục `path` (`EXPLAIN`).

## Rủi ro
- Bảng nối làm danh sách nhân dòng → luôn dùng `EXISTS`, có test.
- SQLite không ép `VARCHAR`, không kiểm được `UPDATE ... CONCAT` giống MySQL → viết biểu thức qua `func.concat`/`func.substr` của SQLAlchemy, kiểm lại trên MySQL local bằng tay.

## Bảo mật
- Gắn văn bản phải qua **cả hai** cửa: quyền sửa văn bản + quyền đóng góp của thư mục.
