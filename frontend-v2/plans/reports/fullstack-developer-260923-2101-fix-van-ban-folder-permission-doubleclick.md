# Vá lỗi FRONTEND từ báo cáo rà soát — thư mục văn bản + bấm đúp

Nguồn: `plans/260923-1000-van-ban-thu-muc-nguoi-duyet/reports/code-reviewer-260923-2053-van-ban.md`
Phạm vi: mục H4 (gác quyền `doc_folder`), H5 (chặn bấm đúp nút Tạo), + vài LOW frontend không off-limits.
KHÔNG đụng backend, KHÔNG đụng file off-limits (folder-tree/contents/documents/grid/access/bulk-actions,
child-cards, drag-payload, use-item-selection, document-folder-api, document-folder-page.tsx).

## Việc đã làm

### 1. H4 — gác `can('doc_folder','read')`
- `hooks/use-document-folders.ts`: thêm `enabled` (mặc định `true`, tương thích ngược) vào `useDocFolderSearch`.
- `folder-picker.tsx`: `hasReadAccess = can('doc_folder','read')` gác cả `useDocFolderTree`/`useDocFolderSearch`; `return null` sau mọi hook nếu thiếu quyền — tự bảo vệ luôn 4 nơi dùng nó (kể cả `folder-bulk-actions.tsx` off-limits, vì sửa ở component dùng chung).
- `document-folder-filter-select.tsx`: cùng cách, `return null`.
- `folder-filter-control.tsx`: `return null` nếu thiếu quyền — không để trơ lại công tắc "gồm thư mục con" không gắn với ô nào.
- `document-main-info-fields.tsx`: gác cả cuộc gọi `useDocFolderTree` (thêm điều kiện `hasFolderReadAccess`) lẫn khối JSX «Lưu vào thư mục».
- `document-type-form.tsx`: bọc `FormField` «Thư mục mặc định» trong `can('doc_folder','read')` — ẩn cả nhãn+mô tả, không chỉ ô chọn.
- `document-folders-card.tsx`: `canEditFolders = canWrite && can('doc_folder','read')` gác nút «Sửa thư mục»; danh sách thư mục hiện tại VẪN hiện (đọc từ `folders` prop của văn bản, không qua API thư mục) — đúng yêu cầu "hiện được thì cứ hiện, không được thì ẩn hẳn field".

### 2. H5 — chặn bấm đúp nút Tạo (`document-create-page.tsx`)
Lỗi gốc: chốt cũ nằm trong `onClick` — nút `type="submit"` nên `onClick` không `preventDefault()`, form vẫn nộp lần hai. Sửa: dời chốt-kiểm-rồi-khóa vào **đầu `handleSubmit`** (chính submit handler, chạy đúng 1 lần/sự kiện submit) thay vì `onClick`. `onClick` (`requestCreate`) giờ chỉ ghi `submitModeRef`. `resetCreatingGuard()` thêm việc trả `submitModeRef` về `'compose'` (tránh Enter-submit kế tiếp mang mode cũ).
Test `document-create-page.test.tsx` (mới): render full page (mock hết hook/khối con không liên quan), 2 lần `fireEvent.click` liền tay không `await` giữa hai lần → `save.mutate` chỉ 1 lần. Đã verify test BẮT ĐƯỢC lỗi: tạm revert về logic cũ → test fail đúng "expected 1, got 2".

### 3. LOW không off-limits
- `document-folders-card.tsx` nút «Lưu», `folder-quick-create-form.tsx` (nút + Enter): thêm `useSingleFlight` (hook có sẵn, đã test riêng) chặn bấm đúp — CR-317.
- `search-snippet.tsx`: `bg-yellow-200` vỡ dark mode (chữ `text-foreground` sáng trên nền vàng nhạt ở dark = gần như không đọc được). Thêm `dark:bg-amber-400/25 dark:text-amber-200`. KHÔNG thêm token CSS mới vào `index.css`/theme system (rủi ro lớn hơn lợi — hệ đang hỗ trợ nhiều bảng màu qua `DERIVED_TOKENS`, thêm token cần cập nhật đồng bộ nhiều nơi ngoài phạm vi một LOW-finding).

### Bỏ qua có chủ ý
- M10, "nút áp dụng picker" cạnh `folder-bulk-actions.tsx:80`, `folder-access-form.tsx:152` — off-limits.
- Tệp vượt 200 dòng (`document-create-page.tsx` 681, `document-detail-page.tsx` 985, `outgoing-documents-tab.tsx` 545) — modularize không nằm trong 3 mục được giao, rủi ro đụng độ với agent đang dựng lại cây thư mục song song; để agent khác/đợt sau.

## File đã sửa/tạo
- Sửa: `hooks/use-document-folders.ts`, `components/folder-picker.tsx`, `components/document-folder-filter-select.tsx`,
  `components/folder-filter-control.tsx`, `components/document-main-info-fields.tsx`, `components/document-type-form.tsx`,
  `components/document-folders-card.tsx`, `components/folder-quick-create-form.tsx`, `components/search-snippet.tsx`,
  `pages/document-create-page.tsx`.
- Tạo: `pages/document-create-page.test.tsx`.

## Cổng kiểm
- `typecheck`: 0 lỗi.
- `lint`: 0 lỗi, 31 cảnh báo — KHÔNG cảnh báo mới (duy nhất cảnh báo chạm `document-main-info-fields.tsx` đã có sẵn ở HEAD trước khi sửa, xác nhận bằng `git show HEAD:...`).
- `npx vitest run src/modules/document`: 63 tệp — 62 xanh + 1 tệp lỗi (`document-scope-fields.test.tsx`, KHÔNG đụng tới trong đợt này) do timeout `userEvent` khi chạy full-suite dưới tải nặng (564s/63 tệp); chạy RIÊNG tệp đó thì cả 6 bài xanh — flaky sẵn có, không phải do thay đổi này.
- Test mới + `folder-picker.test.tsx` + `search-snippet.test.tsx` chạy riêng: 19/19 xanh.

## Câu hỏi còn treo
- Không.

**Status:** DONE
**Summary:** Gác `doc_folder.read` ở mọi nơi gọi API thư mục (item 1); chặn bấm đúp nút Tạo bằng cách dời chốt vào submit handler + test xác nhận bắt được lỗi (item 2); vá thêm 3 LOW không off-limits (2 nút thiếu chặn đúp CR-317, màu cứng vỡ dark mode). Typecheck/lint sạch, không cảnh báo mới.
