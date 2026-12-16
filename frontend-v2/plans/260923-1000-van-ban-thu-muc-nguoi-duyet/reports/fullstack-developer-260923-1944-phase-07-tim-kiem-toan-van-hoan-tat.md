# Phase 07 — Tìm kiếm toàn văn — hoàn tất (nối tiếp agent bị stall)

## Trạng thái lúc nhận việc
Backend đã gần xong từ agent trước: `text_fold.py`, `search_model.py`,
`search_extract.py`, `search_index_service.py`, `search_service.py`,
`search_controller.py`, `search_tasks.py`, `scripts/reindex_documents.py`,
hook nối ở `document/service.py`/`version_service.py`/`attachment/controller.py`,
`test_van_ban_tim_toan_van.py` (33 bài), migration `747c71718181` đã áp. BB4
đã khai miễn trừ cho `search_controller.py`. Frontend: **chưa có gì** (không
`api`, không `hook`, không component, không nút bấm trong `outgoing-documents-tab.tsx`).

## Lỗi NGHIÊM TRỌNG phát hiện lúc kiểm tay MySQL (đã sửa)
Bước "kiểm tay FULLTEXT" phát hiện: MySQL bật sẵn `innodb_ft_enable_stopword`
với bảng từ dừng MẶC ĐỊNH (36 từ tiếng Anh: a/an/at/by/in/la/to/...) **áp cho
CẢ parser `ngram`**. Với `ngram_token_size=2`, ngram 2 ký tự khớp đúng một từ
dừng bị loại khỏi chỉ mục — và rất nhiều âm tiết Việt phổ biến sinh đúng ngram
đó: "văn"→"an", "bản"→"an", "toàn"→"to"+"an", "là"→chính là từ dừng.

Xác minh: `MATCH(...) AGAINST('+"van"' IN BOOLEAN MODE)` → **0 dòng** dù
`LIKE '%van%'` ra đúng. Tìm chính chữ "văn bản" gần như luôn rỗng.

Sửa hai chỗ:
1. `docker-compose.yml` dịch vụ `db` — thêm `--innodb-ft-enable-stopword=0`
   khởi động. Đây là biến GLOBAL, user `app` (local lẫn prod) chỉ có
   `GRANT ALL` phạm vi MỘT schema, không có SUPER/SYSTEM_VARIABLES_ADMIN nên
   **không set được lúc runtime** (đã thử, lỗi 1227) — bắt buộc đặt ở tham số
   khởi động mysqld, ảnh hưởng CẢ prod vì `docker-compose.production.yml`
   không override service `db`.
2. Migration mới `83679db84fd1_duoc_cr477_bo_tu_dung_ngram_van_ban.py` — DROP
   rồi TẠO LẠI bốn chỉ mục FULLTEXT (biến chỉ có tác dụng TẠI THỜI ĐIỂM
   CREATE/ALTER, không hồi tố).

Sau sửa: `quy che van ban` → 2 dòng (trước: 0). `nghi le -tet` → 2 dòng.
`"lich lam viec"` (cụm) → 1 dòng. Đã reindex lại 5 văn bản local, không lỗi.

⚠️ **Việc còn treo cho người deploy**: prod phải `docker compose up -d db`
(khởi động lại container `db`) SAU KHI pull code mới rồi mới
`alembic upgrade head` — đọc kỹ docstring migration `83679db84fd1` trước khi
chạy trên prod/dev-UAT, thứ tự sai là chỉ mục dựng lại vẫn dùng cấu hình cũ.

## Backend — việc còn lại đã làm
- Chạy `alembic current`/`heads` → một head `83679db84fd1`.
- Chạy `scripts/reindex_documents.py` (không cờ) trên dữ liệu local thật.
- Kiểm tay FULLTEXT bằng script Python trong container `api` (không dùng
  `mysql -e` với tiếng Việt — đúng luật CLAUDE.md), phát hiện + sửa lỗi trên.
- pytest: `test_van_ban_tim_toan_van.py` (33) + `test_text_fold.py` (16) +
  `test_help_center.py`/`test_van_ban_thu_muc*.py` (106) +
  `test_pham_vi_luat_bat_bien.py` — **172 passed, 2 failed** (cả hai KHÔNG
  liên quan: `purchase_cost_type` ở BB3, `employee/position_controller.py`
  + `legacy_datxe/controller.py` ở BB4 — không đụng file nào của phase này).
- `test_pham_vi_duong_vong.py` + `test_bo_ma_hanh_dong_cr358.py`: 3 lỗi cũ,
  không nhắc tới `document/search_*.py` ở bất kỳ dòng nào.

## Frontend — dựng mới toàn bộ
- `types/document-search.ts` — `DocumentSearchHit`/`DocumentSearchSnippet`/
  `DocumentSearchResult` (mở rộng `DocumentRecord`).
- `api/document-search-api.ts` — `documentSearchApi.search()`.
- `hooks/use-document-search.ts` — debounce 400ms + trần 2 ký tự riêng, độc
  lập debounce 350ms của `useUrlSearchParam`.
- `helpers/search-snippet-highlight.ts` (+ test 12 bài, tress-test: âm, vượt
  trần, chồng lấn, liền kề, đảo ngược, rỗng, không theo thứ tự) — tách khỏi
  `search-snippet.tsx` để tránh cảnh báo ESLint `react-refresh/only-export-
  components` (file component chỉ export component).
- `components/search-snippet.tsx` (+ test 5 bài, gồm bài kiểm KHÔNG chèn HTML
  — chuỗi giả `<script>` hiện ra như chữ, không có phần tử thật trong DOM).
- Sửa `hooks/use-documents.ts`: thêm `options.enabled` (mặc định `true`,
  tương thích ngược) — dùng để tắt song song khi màn đang ở chế độ tìm toàn văn.
- Sửa `constants/query-keys.ts`: thêm `document.search(params)`.
- Sửa `components/outgoing-documents-tab.tsx`: công tắc «Tìm cả nội dung»
  (URL param `full_text`, giữ qua `preserveParams`), gọi CẢ HAI hook mọi lượt
  render (luật hook cố định) rồi chọn qua `enabled`, hậu xử lý mảng cột của
  `useOutgoingDocumentColumns` để chèn `SearchSnippet` dưới ô «Tên văn bản»
  — **KHÔNG sửa `outgoing-document-columns.tsx`** (tránh đụng file phase 06
  đang chỉnh song song), câu rỗng riêng cho "gõ chưa đủ 2 ký tự" vs "không
  trúng gì".

## Phạm vi CHƯA làm (không thuộc brief của lần này)
- `folder-documents-table.tsx`/`folder-documents-filter-toolbar.tsx` (trang
  thư mục, phase 05) chưa có công tắc «Tìm cả nội dung» — brief chỉ giao
  `outgoing-documents-tab.tsx`. Có thể tái dùng `useDocumentSearch` +
  `SearchSnippet` sẵn có, chỉ cần thêm `folder_id`/`include_subfolders` vào
  tham số.
- Thẻ mobile (`DocumentCard`, dùng ở `mobileCard`) chưa hiện đoạn trích —
  bảng desktop có, khổ hẹp chỉ thấy tiêu đề như cũ.
- Bước "đo trên dữ liệu bản sao ~50k văn bản, <500ms" của mục 7 CHƯA làm —
  dữ liệu local chỉ có 5 văn bản, không đủ để đo hiệu năng thật.

## Cổng kiểm
- Backend: `alembic current`/`heads` 1 head · pytest liệt kê trên · kiểm tay
  MySQL FULLTEXT (script Python, không `mysql -e` tiếng Việt).
- Frontend: `npm run typecheck` 0 lỗi · `npm run lint` 0 lỗi, 31 cảnh báo
  (không cái nào của file mới/sửa trong phase này, giảm từ baseline vì tách
  file giúp KHÔNG thêm cảnh báo mới) · `npx vitest run src/modules/document
  src/shared/data-table src/shared/constants` → 66 tệp / 476 bài, xanh hết.

## Tệp đã tạo/sửa
Backend: `backend/app/modules/document/search_model.py` (bỏ bớt lớp thừa),
`backend/migrations/versions/83679db84fd1_duoc_cr477_bo_tu_dung_ngram_van_ban.py`
(mới), `docker-compose.yml` (thêm cờ mysqld).
Frontend: `src/modules/document/types/document-search.ts` (mới),
`src/modules/document/api/document-search-api.ts` (mới),
`src/modules/document/hooks/use-document-search.ts` (mới),
`src/modules/document/helpers/search-snippet-highlight.ts` (+ test, mới),
`src/modules/document/components/search-snippet.tsx` (+ test, mới),
`src/modules/document/hooks/use-documents.ts` (sửa, thêm `enabled`),
`src/shared/constants/query-keys.ts` (sửa, thêm `document.search`),
`src/modules/document/components/outgoing-documents-tab.tsx` (sửa).

## Không rõ / cần quyết định thêm
- Có cần chạy `format --write` để đưa các tệp mới vào chuẩn Prettier không —
  hiện `format:check` đang đỏ toàn repo (~381 tệp cũ), không đụng vào theo
  đúng chốt trong `testing.md`.
- Không tạo commit — theo đúng chỉ dẫn "Do not commit".

**Status:** DONE
