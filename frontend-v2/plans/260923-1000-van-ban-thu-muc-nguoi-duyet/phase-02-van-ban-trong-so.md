# Phase 02 — Văn bản trong sổ

**Ưu tiên:** cao · **Trạng thái:** ☐ · **Phụ thuộc:** không

## Bối cảnh
- `frontend-v2/src/modules/document/pages/document-book-detail-page.tsx` — chỉ có `DocumentBookForm` + `BookCounterCard`; comment :90-93 ghi bảng cũ bị gỡ 25/08 (CR-175, commit `89d04519` — xem lại bản cũ trước khi dựng)
- `backend/app/modules/document/controller.py:106-171` — `_list_query`, `FILTERABLE` đã có `book_id`; luôn `order_by id desc`
- `frontend-v2/src/modules/document/hooks/use-documents.ts:129` — `useDocuments(params)`
- `components/outgoing-document-columns.tsx` — cột văn bản đi, có `book_number_display`
- `config/document-list-filter-fields.ts:85` — bộ lọc `book_id`, đọc URL dạng `book_id__eq=`

## Yêu cầu
- Trang chi tiết sổ có **tab «Văn bản trong sổ»** (tab còn lại: «Thông tin sổ» = form + bộ đếm). Nhớ tab ở `?tab=`.
- Bảng: Số trong sổ · Số/ký hiệu · Trích yếu · Loại · Ngày ban hành · Trạng thái · Người soạn. Mặc định **sắp theo `book_seq_no` giảm dần**, lọc theo **năm** (mặc định năm hiện tại, dùng chung năm với bộ đếm), ô tìm `q`, phân trang thật.
- Bấm dòng → `appRoutes.document.documentDetail(id)`.
- Nút «Mở ở màn Văn bản» → `/document/documents?book_id__eq=<id>` (có bộ lọc nâng cao đầy đủ).
- Thẻ sổ ở màn danh sách (`document-book-card.tsx`) và số "đã cấp" ở bộ đếm bấm được → nhảy thẳng tab này.
- Bảng rỗng phân biệt *rỗng vì lọc* với *sổ chưa có văn bản*.

## Kiến trúc
- Backend: thêm tham số `sort` vào `GET /api/documents`, **danh sách trắng** `id | book_seq_no | issue_date | created_at` + `-` giảm dần; mặc định giữ `id desc`. Lọc `book_year` (thêm vào `FILTERABLE`).
- Frontend: component `components/book-documents-tab.tsx` = `useDocuments({book_id, book_year, q, sort:'-book_seq_no', page, page_size})` + `DataTable`; tái dùng định nghĩa cột từ `outgoing-document-columns.tsx` (tách hàm dựng cột nếu cần, không chép). `usePageResetOnFilterChange` khi đổi năm/tìm.
- Không có quyền `document.read` → không mount tab, hiện câu giải thích (không để ăn toast 403).

## Tệp
- Tạo: `components/book-documents-tab.tsx` (+ test)
- Sửa: `backend/.../document/controller.py`, `document-book-detail-page.tsx`, `document-book-card.tsx`, `book-counter-card.tsx`, `shared/constants/app-routes.ts` (helper `bookDetail(id, tab)`), `hooks/use-documents.ts` (kiểu tham số `sort`)

## Các bước
1. Backend `sort` + `book_year` + test (tham số lạ → 422 hoặc bỏ qua, không SQL injection qua tên cột).
2. Dựng tab + bảng; gắn liên kết từ thẻ sổ và bộ đếm.
3. Ghi change-log: yêu cầu 23/09 **thay** quyết định 25/08 (bỏ bảng) — ghi lý do để người sau không gỡ lại.

## Todo
- [ ] `sort` + `book_year` ở API
- [ ] Tab «Văn bản trong sổ»
- [ ] Liên kết từ thẻ sổ / bộ đếm
- [ ] Ghi change-log đè quyết định 25/08

## Thành công khi
- Bấm sổ → tab văn bản → bấm dòng → vào chi tiết văn bản; Back quay đúng tab + trang cũ.

## Rủi ro
- Văn bản cũ có `book_id` nhưng `book_seq_no` rỗng → sắp `NULLS LAST` (MySQL: `ORDER BY book_seq_no IS NULL, book_seq_no DESC`).
- Thành viên sổ không có `document.read` không xem được tab này — **chốt giữ nguyên** (đại ca 23/09). Tab tự ẩn + câu giải thích, không để ăn toast 403.

## Bảo mật
- Vẫn qua `documents_query` + `visible_condition`: văn bản mật trong sổ không lộ với người không đủ quyền; số đếm "đã cấp" ở bộ đếm là số của sổ, không phải số mình xem được — ghi chú dưới bảng nếu hai số lệch.
