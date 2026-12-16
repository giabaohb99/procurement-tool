# Rà soát mã — Văn bản: thư mục · người duyệt dự kiến · tìm toàn văn · tab Tệp

Ngày 23/09/2026 · nhánh `erp-v2` · mã chưa commit · chỉ đọc, KHÔNG sửa mã.

## Phạm vi
- Backend: `doc_catalog/folder_*` (19 tệp), `document/{search_*,files_controller,approval_preview_controller,service,serializer,controller}.py`, `approval/preview_service.py`, `core/subject_match.py`, 4 migration, `seed.py`.
- Frontend: `modules/document/**` (tệp mới + diff), `shared/tree`, `shared/hooks/use-row-selection`.
- Chưa chạy test/typecheck/lint (theo luật tiết kiệm tài nguyên) — chỉ đọc mã.

## Đánh giá chung
Nền làm tốt: 404 thay 403 thống nhất, `EXISTS` thay `JOIN`, snippet trả offset (không HTML), AGAINST dùng bind param, sort theo whitelist, lọc thư mục con ẩn khỏi nhánh cha, `primary_folder_path` rỗng khi thiếu `user`. Lỗ lớn nhất nằm ở **ghi đè thư mục** (xóa mất liên kết ẩn), **quyền quản trị thư mục cấp quá rộng qua seed**, và **đường tạo văn bản không gắn thư mục / không lập chỉ mục**.

---

## CRITICAL

### C1. Lưu thư mục của văn bản XÓA MẤT liên kết tới thư mục người sửa không thấy
- `doc_catalog/folder_link_service.py:80` (`set_folders` xóa HẾT link rồi ghi lại) ·
  `components/document-folders-card.tsx:54,61` (nháp dựng từ `folders` — đã bị serializer lọc theo người xem) ·
  `document/service.py:337-339` (PATCH có `folder_ids`) · `folder_link_bulk_service.py:151-152` (mode `replace`).
- Kịch bản: văn bản nằm ở «Hợp đồng» + «Ban GĐ/Mật» (Riêng tư). Văn thư có `document.write` mở «Sửa thư mục», chỉ thấy «Hợp đồng», bấm Lưu → PUT `{folder_ids:[Hợp đồng]}` → dòng nối «Ban GĐ/Mật» bị xóa im lặng, thư mục chính có thể đổi. Cùng bệnh với `pickWritableProfile` (CR-315). «Chuyển (replace)» hàng loạt cũng vậy.
- Sửa: ở backend, tính `hidden = existing − visible_ids(user)` rồi **giữ nguyên** các link đó (và giữ `is_primary` nếu chính đang nằm trong phần ẩn); chỉ thay phần giao với phần người gọi thấy. Chặn luôn việc GỠ một thư mục mà người gọi không có ĐÓNG GÓP (hiện chỉ kiểm thư mục MỚI thêm). Thêm bài kiểm «thấy một phần → lưu → link ẩn còn nguyên».

### C2. Seed cấp `doc_folder.write` phạm vi `all` → quản trị thư mục MỌI pháp nhân, vượt cả ACL cấm
- `seed.py:437` (`vanban_sua`: `doc_folder` write `"all"`) · `seed.py:249` (`_PUR_MANAGER_PERMS` quét ENTITIES, `doc_folder` không nằm trong `_SYS_ENTITIES`) · `folder_access_service.py:136,142,154`.
- `_company_reach(..., "doc_folder", "write")` với scope `all` → `None` = mọi pháp nhân → bước 4 cho **MANAGE mọi thư mục**, bỏ qua dòng CẤM. Kết quả: mọi người soạn văn bản của Cty A (document scope `company`) thấy toàn bộ tên thư mục của Cty B, đọc được danh sách ACL (`effective_access`), đổi tên/xóa/dời/cấp quyền cho chính mình trên thư mục riêng tư của Cty B. Quản lý thu mua cũng thế (hệt bài học `employee_sensitive`).
- Sửa: seed `vanban_sua` → `doc_folder` scope `"company"`; thêm `"doc_folder"` vào `_SYS_ENTITIES`; cân nhắc giao `admin_reach ∩ doc_reach` để quyền quản trị không vượt phạm vi đọc văn bản. Trên prod (D-018) phải rà tay các vai trò đang có.

---

## HIGH

### H1. Hai đường tạo văn bản không gắn thư mục, không lập chỉ mục → văn bản «mồ côi», không tìm được
- `document/duplicate_service.py:36` (POST `/{id}/copy`) · `document/excerpt_service.py:46` (bản trích): không gọi `set_folders`/`ensure_not_orphan`, không `queue_reindex`. `clone_service.py:156` có `ensure_not_orphan` nhưng thiếu `queue_reindex`.
- Vi phạm luật «mọi văn bản ≥ 1 thư mục»; bản sao/bản trích không hiện ở cây, không có trong tìm toàn văn cho tới khi chạy script.
- Sửa: gọi `folder_link_service.ensure_not_orphan` (hoặc chép link thư mục của bản gốc cho bản sao) + `queue_reindex` ở cả ba. Thêm bài kiểm canh «mọi `Document(` phải có link» (quét mọi đường tạo).

### H2. Bỏ sót hook lập chỉ mục trên đường đổi số hiệu / ban hành / đổi phiên bản
- `document/service.py:351` `update_issue_number`, `:603` `approve` (cấp `issue_number` + `assign_book_number` + `switch_current`), `:909` `switch_current`, `:919` `activate_due_versions`.
- Kịch bản: văn bản ban hành xong có số «08/2026/TB-…» → tìm theo số hiệu KHÔNG ra (chỉ mục còn meta lúc nháp, không số); phiên bản mới có hiệu lực → nội dung/tệp chỉ mục vẫn là bản cũ → snippet body `len` lệch → `None`, hoặc trúng chữ đã bị thay.
- Sửa: `queue_reindex` sau commit ở 4 chỗ trên (và `revoke`, `send_back` nếu đổi trạng thái có trong meta). Cân nhắc beat định kỳ reindex văn bản có `updated_at > indexed_at`.

### H3. Tạo văn bản COMMIT trước khi kiểm thư mục → 400 nhưng văn bản đã tạo (có thể đã ăn số sổ)
- `document/service.py:218-226` commit → `set_folders` → `_validate_folder_for_doc` (`folder_link_service.py:57-66`) ném 400 khi thư mục khác pháp nhân / ngừng dùng; `_company_root_id` ném 400 khi `company_id=0` (schema `DocumentCreate.company_id: int` không `gt=0`; migration bỏ qua văn bản `company_id=0`).
- Kịch bản: `?folder_id=` từ trang thư mục trỏ thư mục Cty A nhưng người dùng chọn Cty B; hoặc đơn nghỉ phép `leave/approval_bridge.py:370` với `obj.company_id=0` → phiếu văn bản tạo xong, API trả lỗi, người dùng bấm lại → bản trùng. Với nghỉ phép có thể làm VỠ luồng gửi đơn.
- Sửa: dời toàn bộ kiểm tra (`_validate_folder_for_doc` + tồn tại gốc pháp nhân) lên TRƯỚC `db.add(doc)`; ghi link trong CÙNG transaction (flush, không commit giữa chừng). Quyết định rõ cho `company_id=0` (chặn ở schema `gt=0` hoặc thư mục «Chưa gắn pháp nhân»).

### H4. Frontend gọi `/api/doc-folders/*` không gác quyền — prod (D-018) chưa ai có `doc_folder.read`
- `components/document-folder-filter-select.tsx:43`, `components/folder-picker.tsx:65`, `document-main-info-fields.tsx:107` gọi `useDocFolderTree` không `can('doc_folder','read')`.
- Seed chỉ cấp qua `setdefault` — trên prod vai trò cũ không tự có → mở danh sách/màn tạo văn bản là ăn toast 403. Đúng bẫy CLAUDE.md «tab mượn dữ liệu phân hệ khác phải tự tắt khi thiếu quyền».
- Sửa: truyền `enabled: can('doc_folder','read')`, ẩn ô chọn thư mục + cột/lọc khi thiếu; ghi bước deploy `SEED_FORCE_SYNC=true` một lần (hoặc tick tay) vào kế hoạch phase 08.

### H5. Chống bấm đúp ở nút «Tạo…» không có tác dụng
- `pages/document-create-page.tsx:347-352`: `requestCreate` chỉ `return` khi cờ đang bật nhưng nút là `type="submit"` → form VẪN submit → `handleSubmit` → `proceedToCreate` → `createDocument` lần 2 (bấm đúp trong cùng tick trước khi `disabled` kịp render). Nhấn Enter không đi qua `onClick` nên `submitModeRef` giữ giá trị cũ.
- Sửa: kiểm `creatingRef` ngay đầu `proceedToCreate`/`createDocument` (hoặc `e.preventDefault()` trong `onClick` khi đang bận); đặt `submitModeRef` mặc định lại `'compose'` sau mỗi lượt.

---

## MEDIUM

### M1. Hiệu năng `effective_levels` + đếm văn bản trên cây
- `folder_access_service.py:130` nạp TOÀN BỘ `tab_doc_folder` mỗi lần gọi; một request danh sách gọi 3 lần (`folder_link_query.py:30`, `folder_link_bulk_service.py:58,96`); vòng lặp gọi N lần: `folder_controller.py:117-121` (reorder), `folder_document_link_controller.py:46-49`, `document/service.py:141-146`.
- `folder_tree_service.py:72-95`: kéo MỌI cặp (folder, document) nhìn thấy về Python mỗi lần mở cây, rồi vòng O(n²) theo `path`.
- Sửa: memo theo request (truyền `levels` xuống, hoặc cache trên `request.state`); đếm trực tiếp bằng `GROUP BY folder_id`; đếm nhánh bằng cách cộng mỗi link vào các tổ tiên trong `path` (O(links × depth)), hoặc SQL join `path LIKE`.
- `get_detail` (`folder_tree_service.py:168`) truyền `[folder]` → `document_count_branch` luôn = đếm trực tiếp (sai số).

### M2. Tìm toàn văn: trần cứng cắt kết quả lặng lẽ
- `search_service.py:63,137` `SCOPE_LIMIT=20000` lấy 20k id KHÔNG sắp → `IN (20000 tham số)`; `:58,166` `CANDIDATE_LIMIT=2000` không sắp theo điểm → kết quả tốt nhất có thể rơi mất, `total` sai.
- Sửa: đẩy điều kiện phạm vi thành subquery/`EXISTS` thay list id; `ORDER BY MATCH(...) DESC` trước `LIMIT`; khi chạm trần trả cờ `truncated` để giao diện nói rõ.

### M3. Xem trước người duyệt cho phép dò sơ đồ tổ chức ngoài phạm vi
- `document/approval_preview_controller.py:77-100`: chỉ cần `document.create`; `company_id`, `department_id`, `owner/drafter/signer_employee_id` tùy ý, không kiểm thuộc phạm vi người gọi → lộ tên người duyệt/quản lý trực tiếp (APPROVER_LEVEL_UP) của bất kỳ nhân viên / pháp nhân nào, tên luồng.
- Sửa: chặn `company_id` ngoài `_company_reach(profile,"document","create")`; kiểm nhân sự tồn tại + trong phạm vi `employee.read` (hoặc ít nhất cùng pháp nhân); `source_document_id` phải đọc được.

### M4. `FolderLinkIn.model_post_init` ném `ValueError` → 500, không phải 422
- `doc_catalog/folder_schema.py:61-63`. Pydantic v2 không bọc lỗi của `model_post_init` thành `ValidationError`.
- Sửa: `mode: Literal["add","replace"]` hoặc `@field_validator`.

### M5. Danh sách không trần độ dài
- `FolderLinkIn/FolderUnlinkIn.document_ids`, `FolderReorderIn.items`, `DocumentFolderSetIn.folder_ids`, `DocumentCreate/Update.folder_ids` không `max_length`; `move_documents` commit + `access_service.can` TỪNG văn bản (`folder_link_bulk_service.py:145-157`) → 10k id = 10k commit + N×(can). Sửa: `Field(max_length=500)` (hoặc theo trang), nạp văn bản một lượt `IN`.

### M6. Dời / ngừng dùng thư mục kéo theo nhánh con người thao tác KHÔNG thấy
- `folder_move_service.py:53-61`, `folder_service.py:89-96`: quản lý ở cha dời/lưu trữ luôn thư mục con Riêng tư của người khác. `folder_naming.py:35-37` câu «Thư mục «X» đã tồn tại» là ô dò tên anh em ẩn. `folder_service.py:177-185` báo «còn thư mục con / còn văn bản» lộ sự tồn tại (docstring nói cố ý — cần đại ca chốt lại theo luật «thấy một phần»).
- Sửa tối thiểu: chặn dời/lưu trữ khi nhánh có thư mục mà người gọi không đạt MANAGE; câu trùng tên chung chung khi anh em trùng là thư mục ẩn.

### M7. Đua ghi khi dời thư mục (vòng lặp cây)
- `folder_move_service.py:37-67`: kiểm tiền tố rồi mới UPDATE, không khóa dòng. Hai lệnh dời chéo (A→con của B, B→con của A) cùng lúc qua được kiểm → vòng `path` hỏng.
- Sửa: `SELECT ... FOR UPDATE` trên thư mục + cha mới (hoặc khóa cả gốc pháp nhân) trước khi kiểm.

### M8. Gốc pháp nhân có thể nhân đôi
- `folder_root_service.py:25-41` check-then-insert, không có unique `(company_id, kind=COMPANY)`; gọi từ seed + `create_company` + `_company_root_id` tự vá → hai gốc cho một công ty khi chạy song song. Sửa: unique index có điều kiện (MySQL: cột sinh `root_company_id = IF(kind=1, company_id, NULL)` + UNIQUE).

### M9. Sửa lỗi stopword chỉ bền tới lần dựng lại chỉ mục kế tiếp
- `83679db84fd1_...py`: đúng cho DDL hiện tại, nhưng `mysqldump`/khôi phục bản sao lưu, `OPTIMIZE TABLE` có rebuild, hay migration ALTER COPY sau này đều dựng lại FULLTEXT với session mặc định (stopword BẬT) → «văn bản» lại tìm ra 0 dòng, không ai báo lỗi.
- Sửa: ghi vào `quy-trinh-nhanh-va-deploy.md` + quy trình khôi phục; thêm kiểm sức khỏe (health check / script) truy vấn `+"van"` trên văn bản mẫu; cân nhắc đặt `innodb_ft_enable_stopword=0` ở cấu hình server prod nếu được.

### M10. Chọn hàng không xóa khi đổi thư mục / bộ lọc
- `components/folder-documents-table.tsx:54`, `folder-contents-panel.tsx:110` (không `key={folderId}`): chọn 5 văn bản ở thư mục A, bấm sang B, «Chuyển tới…» → áp cho văn bản của A đang không nhìn thấy. Sửa: `key={folderId}` hoặc `clear()` khi `filterChanged`.
- `folder-documents-table.tsx:62` gọi `setPage` (ghi URL) ngay trong render → cảnh báo «update while rendering», dễ vòng lặp điều hướng. Dùng `usePageResetOnFilterChange` như `book-documents-tab.tsx:86`.

### M11. Đường dự phòng `queue_reindex` đồng bộ chạy trong request
- `search_index_service.py:209-215`: broker sập → tải + phân tích PDF/xlsx tới 20MB mỗi tệp ngay trong request API; lỗi đọc tệp (`_read_attachment_bytes` không bọc try) → 500 SAU khi văn bản đã commit. `_extract_pdf` không trần số trang (PDF bom CPU).
- Sửa: fallback chỉ ghi meta/body (bỏ file_text, để task sau bù), bọc try toàn bộ; trần số trang/thời gian cho PDF.

---

## LOW

- `folder_access_view_service.py:120` + `folder_tree_service.py:135-159`: breadcrumb/`effective_access` hiện tên thư mục TỔ TIÊN kể cả khi không thấy (luật 5 phase 04 cho phép) — ghi rõ trong HDSD, vì người được chia xuyên pháp nhân sẽ thấy tên cây của pháp nhân kia.
- `document/files_controller.py:32-78`: liệt kê tệp của MỌI phiên bản (kể cả bản nháp/bị trả) cho người chỉ đọc; không gọi `view_window_expired` (khi bật lại công tắc, tên tệp vẫn lộ dù không mở được). Xác nhận ý đồ.
- `document/service.py:338`: `_existing_folder_ids` gọi trong list-comprehension → 1 query / phần tử.
- `folder_link_bulk_service.py:176-183`: `bulk_unlink` tính «đã gỡ» cả văn bản vốn không nằm trong thư mục. Đua `add` → vi phạm `uq_document_folder_link` → 500.
- Nút không có `useRef` chặn bấm đúp (CR-317): `document-folders-card.tsx:139`, `folder-access-form.tsx:152`, `folder-bulk-actions.tsx:80` (+ nút áp dụng picker), `folder-quick-create-form.tsx:64` (tạo trùng tên do check-then-insert).
- `search-snippet.tsx:34` `bg-yellow-200` mã màu cứng — vỡ dark mode (luật styling), dùng token.
- Tệp vượt 200 dòng do đợt này phình thêm: `document-create-page.tsx` (681, +226), `document-detail-page.tsx` (985, +70), `outgoing-documents-tab.tsx` (545, +228); tệp mới `folder-tree-service.py` 212, `search_service.py` 363, `preview_service.py` 260, `search_index_service.py` 215.
- `document/controller.py:191`: `?folder_id=abc` bị bỏ qua im lặng (trả toàn bộ) — nên trả rỗng/422 cho khớp «thư mục không thấy = rỗng».
- Migration `e4a1c9d572b6`: downgrade không dọn gì thêm (ổn); upgrade bỏ qua văn bản `company_id=0` → mồ côi có chủ ý nhưng chưa có báo cáo đếm.

---

## Quan sát tích cực
- `ensure_level` 404/403 đúng luật; `folder_documents_condition` giao `visible_ids` trong SQL; `EXISTS` chống nhân dòng.
- Tìm kiếm: bind param + lọc toán tử BOOLEAN MODE, không SQLi; khớp chính xác chạy lại Python; snippet dựng `<mark>` bằng React, không `dangerouslySetInnerHTML`.
- Sort whitelist 4 cột; `SCOPE_FIELDS` khai `doc_folder: PUBLIC` + entity trong `ENTITIES`/TS; enum SMALLINT (R2) đúng; `max_length` khớp `String(n)` ở schema thư mục/ACL.
- `subject_match` tách chung cho ACL văn bản + thư mục, không chép logic; preview duyệt dùng lại hàm thuần của `instance_service`.

## Việc nên làm (thứ tự)
1. C1 giữ link ẩn + chặn gỡ khi thiếu ĐÓNG GÓP (backend) + bài kiểm.
2. C2 hạ scope seed + `_SYS_ENTITIES` + rà vai trò prod.
3. H1/H2 bổ sung `ensure_not_orphan` + `queue_reindex` ở mọi đường tạo/ban hành/đổi số.
4. H3 kiểm thư mục trước commit, một transaction; quyết `company_id=0`.
5. H4 gác `can('doc_folder','read')` + bước deploy D-018.
6. H5 sửa chặn bấm đúp màn tạo.
7. M1/M2 hiệu năng trước khi lên prod dữ liệu thật; M3–M11 theo sau.

## Câu hỏi còn treo
- «Thấy một phần»: báo «còn thư mục con / còn văn bản» khi xóa, và breadcrumb tổ tiên không thấy — đại ca có chấp nhận lộ SỰ TỒN TẠI/TÊN không?
- Người chỉ đọc có được xem tệp của phiên bản nháp/bị trả ở tab Tệp không?
- Văn bản `company_id=0` (và đơn nghỉ phép của nhân sự chưa gắn pháp nhân) đi vào thư mục nào?
- `doc_folder.write` có nên tự cho MANAGE vượt dòng CẤM ở pháp nhân KHÁC pháp nhân đọc văn bản?

**Status:** DONE_WITH_CONCERNS
**Summary:** 2 Critical (xóa link thư mục ẩn khi lưu; seed cấp quản trị thư mục toàn hệ vượt ACL cấm), 5 High (văn bản mồ côi/không chỉ mục, thiếu hook reindex, commit trước kiểm thư mục, thiếu gác quyền doc_folder ở UI, chặn bấm đúp vô hiệu).
**Concerns/Blockers:** Chưa chạy test/typecheck; chưa kiểm MySQL thật cho M2/M9.
