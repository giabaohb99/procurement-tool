# Báo cáo triển khai Phase 02 — Văn bản trong sổ (duoc-CR-474)

## Trạng thái: DONE

## Tệp đã sửa/tạo

Backend:
- `backend/app/modules/document/controller.py` — thêm `sort` (whitelist `id | book_seq_no | issued_at | created_at`, `-` = giảm dần, mặc định `id desc`) + `book_year` vào `FILTERABLE`. Tái dùng `core.base_controller.apply_sort` (đã có sẵn, hỗ trợ `nulls_last`) thay vì viết ORDER BY tay.
- `test/backend/test_van_ban_trong_so.py` (mới, 12 bài) — whitelist sort, tên lạ bị bỏ qua an toàn (kể cả chuỗi tiêm SQL), NULLS LAST cả hai chiều sắp, lọc `book_year` không lẫn `issue_year`, `visible_condition` vẫn lọc dù có sort/book_year.

Frontend:
- `frontend-v2/src/modules/document/components/book-documents-tab.tsx` (mới) — tab bảng, `useDocuments({book_id, book_year, q, sort:'-book_seq_no', page, page_size})`, tự ẩn khi `!can('document','read')` (không mount, không gọi API).
- `frontend-v2/src/modules/document/components/book-documents-tab.test.tsx` (mới, 9 bài).
- `frontend-v2/src/modules/document/components/outgoing-document-columns.tsx` — tách `docCodeText()` + `effectiveStatusBadge()` (export), dùng lại ở cả bảng Văn bản đi lẫn tab mới — không chép logic "Chưa cấp số" / badge hiệu lực.
- `frontend-v2/src/modules/document/helpers/recent-book-years.ts` (+ test) — tách `recentBookYears()` khỏi `book-counter-card.tsx` để hai tab dùng chung DANH SÁCH NĂM, và để tránh cảnh báo lint `react-refresh/only-export-components`.
- `frontend-v2/src/modules/document/components/book-counter-card.tsx` — «Đã cấp trong năm» thành liên kết bấm được → `bookDetail(id,'documents')`.
- `frontend-v2/src/modules/document/components/document-book-card.tsx` — chỉ thêm chú thích (không đổi hành vi — xem mục "Quyết định" bên dưới).
- `frontend-v2/src/modules/document/pages/document-book-detail-page.tsx` — 2 tab (`?tab=info|documents` qua `useUrlParamState`); `actions` tự dựng, nút Lưu chỉ hiện ở tab `info` (tránh bẫy nút Lưu trỏ `form=` đã unmount — cùng họ lỗi với `document-detail-page.tsx`); comment cũ ở dòng 90-93 (CR-175, "không dựng lại bảng") đã thay bằng lý do KHÔNG gỡ lại tab lần nữa.
- `frontend-v2/src/modules/document/pages/document-book-page.tsx` — `detailPath` đổi đích sang tab `documents` (xem "Quyết định").
- `frontend-v2/src/modules/document/hooks/use-documents.ts` — thêm `DocumentBookSortParams` (sort/book_year) cục bộ, hợp (`&`) vào `DocumentListParams` — KHÔNG sửa `document-api.ts` (ngoài phạm vi sở hữu, agent khác đang đụng).
- `frontend-v2/src/shared/constants/app-routes.ts` — `bookDetail(id, tab?)`.

## Quyết định / diễn giải mơ hồ (đọc trước khi review)

1. **Cột "Ngày ban hành" → dùng `effective_date`, không phải `issued_at`.** Backend có cột `issued_at` (đúng cột sổ VBĐ sắp theo) nhưng **serializer chưa trả nó ra frontend**, và sửa serializer.py nằm ngoài phạm vi cho phép ("chỉ controller.py + test"). Cột hiển thị dùng `effective_date` (label "Ngày hiệu lực"), tái dùng đúng field/label đã có ở `outgoing-document-columns.tsx`. Backend vẫn SẮP theo `book_seq_no`/`issued_at` đúng whitelist — chỉ cột HIỂN THỊ lệch. Cờ cho lead: muốn hiện đúng "Ngày ban hành" (issued_at) thì cần một agent khác thêm field vào `serializer.py` + `DocumentRecord`.
2. **"Thẻ sổ bấm được → nhảy thẳng tab văn bản"** buộc phải sửa `document-book-page.tsx` (`detailPath`), NGOÀI danh sách tệp được giao rõ ràng. Lý do kỹ thuật: `DocumentBookCard` không tự giữ link (luật "không nút lồng nút" đã ghi sẵn trong file — `DataTableMobileCards` bọc cả thẻ trong một `<button>`), và `detailPath` là MỘT hàm dùng chung cho cả dòng bảng desktop lẫn thẻ mobile (`DataTable`→`DataTableMobileCards` nhận cùng `onRowClick`). Không có cách tách hai đích khác nhau cho hai khổ màn mà không sửa `shared/data-table` (quá rộng, không thuộc scope). Đã đổi `detailPath` để cả bảng lẫn thẻ cùng nhảy vào tab `documents` — có thể cần lead duyệt lại quyết định UX này (desktop giờ cũng vào thẳng tab văn bản thay vì tab thông tin sổ khi bấm dòng).
3. **`change-log.md`** — bước 3 của phase ("ghi change-log đè quyết định 25/08") CHƯA làm: không nằm trong tệp được giao sở hữu, và nhiều phase song song (01/03/09) đang sửa tài liệu chung — tránh xung đột, đề nghị gộp vào phase-08 (kiểm thử & tài liệu) hoặc lead tự thêm một dòng. Lý do "không gỡ lại tab" đã ghi thẳng vào code (JSDoc đầu `book-documents-tab.tsx`, dẫn `89d04519`) nên rủi ro người sau xóa nhầm đã giảm nhiều dù chưa có dòng changelog.
4. **"Trích yếu"** map theo field `title` (không phải `summary`) — theo đúng quy ước đã có ở `document-list-filter-fields.ts` (`{name:'title', label:'Trích yếu'}`), không phải tự đặt ra.

## Sự cố kỹ thuật gặp trong lúc làm (đã sửa)
- Lint bắt lỗi mới `react-refresh/only-export-components` khi export `recentYears` thẳng từ `book-counter-card.tsx` → tách file helper riêng (`recent-book-years.ts`), 0 cảnh báo mới (baseline giữ nguyên 31).
- `DataTable` tự gọi `useQueryClient()` (nút Tải lại) VÀ `useSearchParams()` (nút Xóa lọc) → test phải bọc `QueryClientProvider` thật + `MemoryRouter` thật (chỉ mock `useNavigate`, không mock trần cả module).
- `importOriginal<typeof import('react-router-dom')>()` bị ESLint chặn (`consistent-type-imports` cấm `import()` type annotation) → đổi sang `import * as ReactRouterDom` + `importOriginal<typeof ReactRouterDom>()`.

## Sửa theo phản hồi của lead (sau khi báo cáo lần đầu)
Lead báo `sort` chen giữa `effective_to` và `pg` làm lệch lời gọi VỊ TRÍ của
`test_pham_vi_van_thu.py::test_b9_nhom_xuat_excel_va_danh_sach_ra_cung_mot_tap`
(`list_documents(req, "", None, None, PAGE, db, user)`). Đã sửa:
- Dời `sort` xuống **CUỐI** danh sách tham số của `list_documents` (sau `user`) — giữ nguyên thứ tự vị trí cũ, ghi rõ lý do bằng comment tại chỗ để không ai chèn tham số mới vào giữa nữa.
- Lộ thêm một lỗi ẩn: gọi trực tiếp (không qua HTTP) mà THIẾU hẳn `sort` thì tham số vẫn là đối tượng `Query(...)` của FastAPI (chỉ HTTP thật mới phân giải thành chuỗi) — `_sort_from_param` gọi thẳng `.strip()` nên nổ `AttributeError`. Vá bằng `isinstance(sort, str)` trước khi xử lý.
- Thêm 2 bài kiểm regression vào `test_van_ban_trong_so.py`: `test_sort_khong_phai_chuoi_khong_lam_no` (đơn vị, ba loại input không-phải-chuỗi) và `test_list_documents_goi_truc_tiep_thieu_tham_so_sort_khong_loi` (ghim đúng HÌNH DẠNG lời gọi 7 tham số vị trí như file của lead, không đòi số liệu cụ thể — chỉ cần không nổ).
- `test_pham_vi_van_thu.py` — **31/31 pass** (trước đó 1 fail).

## Kết quả kiểm tra (sau khi vá)
- Backend: `test_van_ban_trong_so.py` **14/14 pass** · `test_pham_vi_van_thu.py` **31/31 pass** · gộp cả `test_document_access.py` + `test_xuat_excel_van_ban.py` + `test_thu_tu_route_van_ban.py` + `test_document_phase1_seed.py` — **84/84 pass**.
- Frontend: `npm run typecheck` — **0 lỗi**. `npm run lint` — **0 lỗi, 31 cảnh báo** (đúng baseline trước khi sửa, không thêm mới). `npx vitest run src/modules/document` — **49 file / 320 bài, tất cả pass** (bao gồm cả test do agent phase-01 vừa thêm — không đụng nhau).

## Không chạm
Không sửa `document-create-page.tsx`, `document-detail-page.tsx`, `document-api.ts`, hay bất kỳ tệp backend nào khác `document/controller.py` + test mới — đúng ranh giới sở hữu được giao. Không commit.

## Câu hỏi còn treo cho lead
1. Cột "Ngày ban hành" — chấp nhận tạm dùng `effective_date` hay cần một agent khác mở `issued_at` ra serializer để đúng chữ trong spec?
2. Bấm dòng/thẻ Sổ (cả desktop lẫn mobile) nay vào THẲNG tab «Văn bản trong sổ» thay vì tab «Thông tin sổ» — xác nhận đây đúng ý muốn, không phải chỉ riêng khổ hẹp?
3. Ai ghi dòng change-log duoc-CR-474 (đè quyết định CR-175) — gộp vào phase-08 hay lead tự thêm?
