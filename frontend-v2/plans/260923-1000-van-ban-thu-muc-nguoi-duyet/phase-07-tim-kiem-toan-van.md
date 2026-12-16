# Phase 07 — Tìm kiếm toàn văn

**Ưu tiên:** cao · **Trạng thái:** ✅ (backend + cả hai màn xong; còn nợ đo hiệu
năng 50k văn bản, xem Todo) · **Phụ thuộc:** 03 (lọc theo thư mục), 04 (lọc thư mục thấy được)

## Bối cảnh
- `backend/app/modules/document/controller.py:106-149` — `_list_query`, `q` = LIKE 6 cột
- `backend/app/modules/document/version_model.py:118` — `content_html` (nội dung soạn thảo)
- `backend/app/modules/document/attachment_window.py` — `view_window_expired(doc)` (hạn xem tệp)
- `backend/app/modules/help_center/service.py:213` — `_fold` gập dấu
- `backend/app/modules/assistant/rag/tasks.py` — mẫu tác vụ Celery; `requirements.txt` có `python-docx`, `openpyxl`, `celery`, **chưa có `pypdf`**
- `backend/app/modules/document/access_service.py:220` — `visible_condition`

## Yêu cầu
- Tìm một ô duy nhất, trúng cả: số/ký hiệu, trích yếu, từ khóa, tóm tắt, người ký, loại, **nội dung soạn thảo** (bản mới nhất), **chữ trong tệp đính kèm** (docx, xlsx, pdf có lớp chữ, txt).
- **Không phân biệt dấu/hoa thường**: «quyet dinh» = «Quyết định»; «đ» = «d».
- Tìm cụm trong ngoặc kép (`"hợp đồng lao động"`), loại trừ bằng `-từ`.
- Kết quả: xếp theo độ khớp (trúng tiêu đề/số > trúng nội dung > trúng tệp), mỗi dòng kèm **đoạn trích** có tô từ khóa và nhãn «trúng trong: Nội dung / Tệp ‹tên tệp›».
- Kết hợp được với thư mục (+ gồm con), loại, trạng thái, pháp nhân, khoảng ngày.
- Cập nhật chỉ mục trong vòng vài giây sau khi lưu văn bản / thêm-xóa tệp.

## Kiến trúc
**Bảng `tab_document_search`** (`document/search_model.py`) — dữ liệu dẫn xuất:
`document_id` PK · `meta_text` (MEDIUMTEXT) · `body_text` (MEDIUMTEXT) · `file_text` (MEDIUMTEXT) · `file_names` (JSON: `[{attachment_id, name, start, end}]` để biết đoạn trích thuộc tệp nào) · `source_hash` (String 64) · `indexed_at`.
- Chữ lưu **đã gập dấu + chữ thường** → không phụ thuộc collation MySQL. Chữ gốc để dựng đoạn trích đọc lại từ nguồn khi cần (hoặc lưu thêm cột gốc nếu đo thấy chậm — quyết ở bước đo).
- `FULLTEXT (meta_text, body_text, file_text) WITH PARSER ngram` — ngram (n=2) để không rơi từ 2 chữ cái («hd», «qd», «le»); parser mặc định bỏ từ < 3 ký tự. Thêm 3 chỉ mục FULLTEXT riêng từng cột để tính điểm theo trọng số.
- Trần: `file_text` tối đa ~1MB/văn bản, mỗi tệp tối đa 20MB mới trích.

**Trích chữ** `document/search_extract.py`: html → text (bỏ thẻ), docx (`python-docx`, cả bảng), xlsx (`openpyxl`, chỉ giá trị, read-only), pdf (**thêm `pypdf`** vào `requirements.txt` → `docker compose up --build api`), txt/csv. Tệp hỏng/có mật khẩu → bỏ qua, ghi log, không làm hỏng cả lượt.

**Dựng chỉ mục** `document/search_index_service.py`:
- `reindex(db, document_id)` — dựng lại toàn bộ dòng; bỏ qua nếu `source_hash` không đổi.
- Gọi qua tác vụ Celery `reindex_document.delay(id)` sau commit ở: tạo/sửa văn bản, lưu phiên bản, thêm/xóa tệp đính kèm của văn bản, xóa văn bản (xóa dòng). Celery không chạy → gọi đồng bộ ở chế độ dự phòng (cờ cấu hình), không để chỉ mục lặng lẽ cũ.
- Script `python -m app.scripts.reindex_documents [--all|--since]` để dựng lần đầu và chữa cháy.

**Tìm** `document/search_service.py` + `GET /api/documents/search`:
- Gập dấu câu tìm → dựng biểu thức BOOLEAN MODE (cụm, loại trừ; lọc ký tự đặc biệt của FULLTEXT để không lỗi cú pháp).
- `WHERE MATCH(...) AGAINST(...)` **AND** `visible_condition` **AND** các bộ lọc sẵn có (tái dùng `_list_query`, không chép) + lọc thư mục (phase 03/04).
- Điểm = `3×meta + 2×body + 1×file`; phân trang.
- Đoạn trích dựng ở backend (±80 ký tự quanh lần trúng đầu, trả `{text, highlights:[[start,end]]}` — **không trả HTML**).
- Gọi đúng `view_window_expired()` (không tự so ngày): công tắc hạn xem **đang tắt** (chốt 23/09, phase 09) → tìm và trả đoạn trích từ tệp thoải mái; bật lại → tệp quá hạn không xét `file_text`, không trả đoạn trích.
- SQLite (test): nhánh dự phòng LIKE trên cột đã gập dấu — logic dựng câu tìm và đoạn trích vẫn kiểm được; FULLTEXT kiểm tay trên MySQL local.

**Giao diện**
- Màn Văn bản: ô tìm có công tắc **«Tìm cả nội dung»**; bật thì gọi `/api/documents/search`, bảng thêm dòng đoạn trích dưới trích yếu (`<mark>` dựng từ `highlights`) + nhãn nơi trúng.
- Trang thư mục (phase 05): cùng công tắc, tự kèm `folder_id` + `include_subfolders`.
- `components/search-snippet.tsx` (hàm thuần dựng đoạn tô sáng từ offset — có test, chống chèn HTML).
- Hook `use-document-search.ts` debounce 400ms, tối thiểu 2 ký tự.

## Tệp
- Tạo: `document/search_model.py`, `search_extract.py`, `search_index_service.py`, `search_service.py`, `search_controller.py`, `search_tasks.py`, `app/scripts/reindex_documents.py`, migration, `test/backend/test_van_ban_tim_toan_van.py`; FE `api` + `hooks/use-document-search.ts`, `components/search-snippet.tsx` (+ test), `helpers/fold-vietnamese.ts` nếu FE cần tô sáng không dấu
- Sửa: `requirements.txt` (+`pypdf`), `document/service.py`, `version_service.py`, đường tải/xóa tệp đính kèm (entity `document`), `core/all_models.py`, `app/main.py`; FE `outgoing-documents-tab.tsx`, `folder-documents-table.tsx`, `query-keys.ts`

## Các bước
1. Chuyển `_fold` về `app/core/text_fold.py` (help-center gọi lại) + test gập dấu (đ/Đ, tổ hợp dấu NFD vs NFC).
2. Model + migration (FULLTEXT ngram viết tay trong migration, autogenerate không sinh).
3. Trích chữ + test với tệp mẫu nhỏ trong `test/backend/fixtures/`.
4. Dựng chỉ mục + hook + Celery + script; chạy `reindex --all` local, đo thời gian.
5. Dịch vụ tìm + API + test (dấu, cụm, loại trừ, ký tự đặc biệt `+-*"()<>~@`, rỗng, 1 ký tự, 500 ký tự, văn bản mật không lọt, tệp hết hạn không lọt đoạn trích, kết hợp thư mục).
6. Giao diện 2 màn.
7. Đo trên dữ liệu bản sao: < 500ms cho 50k văn bản.

## Todo
- [x] `core/text_fold.py` + test
- [x] Bảng + FULLTEXT ngram — kèm sửa lỗi từ dừng tiếng Anh nuốt ngram Việt
      (migration `83679db84fd1` + `docker-compose.yml` tắt
      `innodb_ft_enable_stopword`, xem báo cáo triển khai 23/09)
- [x] Trích chữ (html/docx/xlsx/pdf/txt) + `pypdf`
- [x] Dựng chỉ mục + Celery + script
- [x] API tìm + đoạn trích + test bảo mật
- [x] Giao diện màn Văn bản (`outgoing-documents-tab.tsx`)
- [x] Giao diện trang thư mục (phase 05) — xong 23/09 tối:
      `folder-documents-table.tsx`/`folder-documents-filter-toolbar.tsx` gắn công tắc «Tìm cả nội
      dung», tự kèm `folder_id`/`include_subfolders` của thư mục đang xem, dùng lại đúng
      `useDocumentSearch`/`SearchSnippet` sẵn có (không chép). `MIN_QUERY_LENGTH` đưa ra khỏi
      `use-document-search.ts` (export) để cả hai màn dùng chung một mốc, không chép số tay lần hai.
- [ ] Đo hiệu năng trên dữ liệu bản sao ~50k văn bản — chưa có dữ liệu quy mô
      đó ở local để đo

**Không OCR** (chốt 23/09): PDF scan không có lớp chữ → `file_text` rỗng cho tệp đó; kết quả tìm vẫn trúng qua siêu dữ liệu. Giao diện không cần báo gì thêm.

## Rủi ro
- `ngram` làm chỉ mục to và có thể trúng nhiễu (cặp chữ lẻ) → tìm bằng cụm (`"..."`) cho từng từ người dùng gõ; đo chất lượng trên dữ liệu thật trước khi chốt.
- Trích PDF lớn chiếm CPU container api → chạy ở Celery, có trần kích thước + thời gian.
- Chỉ mục cũ khi hook bị bỏ sót → cột `indexed_at` + script `--since` + bài kiểm gọi từng đường lưu.

## Bảo mật
- Mọi kết quả qua `visible_condition`; đoạn trích chỉ từ nguồn người dùng được xem.
- Đoạn trích trả offset, giao diện dựng `<mark>` bằng React — không `dangerouslySetInnerHTML`.
- Câu tìm đưa vào `AGAINST` qua tham số ràng buộc, đã lọc toán tử.
