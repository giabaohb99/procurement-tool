# Hoàn tất phần còn lại phase 05/06/07 — bộ lọc thư mục, hàng loạt, kéo-thả đổi thứ tự, tìm toàn văn ở trang thư mục

## Bối cảnh nhận việc
Ba việc còn treo sau các lượt trước (đọc từ phase-05/06/07-...md §"Chưa làm"):
1. Màn Văn bản (`outgoing-documents-tab.tsx`): bộ lọc nâng cao «Thư mục» + hàng loạt «Thêm vào thư mục…».
2. Trang thư mục (`folder-documents-table.tsx`): gắn công tắc «Tìm cả nội dung».
3. `shared/tree`: kéo-thả ĐỔI THỨ TỰ anh em cùng cha (chỉ có đổi cha).

## 1. Kéo-thả đổi thứ tự anh em (`shared/tree`, generic)
- `resolve-drop-zone.ts` (mới, hàm THUẦN + test): tính vùng thả `before/into/after`
  theo tỉ lệ Y con trỏ trong dòng — không đổi hành vi cũ khi chỉ "đổi cha" hợp lệ
  (luôn `into`), chia đôi khi chỉ "đổi thứ tự" hợp lệ, chia ba (mép 30%) khi cả
  hai cùng hợp lệ trên một dòng (ca hay gặp nhất: kéo qua một anh em).
- `use-tree-row-drop-zone.ts` (mới): state `hoverZone` + listener `dragend`/`drop`
  dọn vệt kẹt lại khi thả ngoài cửa sổ. Tách khỏi `tree-row.tsx` để giữ < 200 dòng.
- `tree-row.tsx`: vẽ vạch chỉ báo (`<span aria-hidden>`) ở mép khi hover
  before/after, ẩn tô nền "into" lúc đó. `onDrop` tính lại vùng NGAY LÚC THẢ từ
  chính sự kiện (không đọc `hoverZone`) — cần thiết vì `TreeView` test cũ bắn
  thẳng `drop` không qua `dragover`.
- `tree-view.tsx`: thêm `canReorderWith`/`onReorderDrop`, tùy chọn, không phá
  API cũ (`document-file-tree.tsx` phase 09 không truyền vẫn chạy y nguyên).
- **Phát hiện lúc viết test**: `fireEvent.drop(el, {clientY})` của
  `@testing-library/dom` trong bản đang dùng KHÔNG gán được `clientY` (dựng
  bằng `Event` gốc, không phải `MouseEvent`) — xác minh bằng script debug.
  Test phải tự dựng `Event` rồi `Object.defineProperty(event, 'clientY', ...)`
  trước khi `fireEvent(el, event)`.
- `modules/document/helpers/folder-drop-target.ts`: thêm `isValidFolderReorderTarget`
  (cùng cha + QUẢN LÝ trên **cha chung**, khác hẳn đổi cha — đọc đúng
  `_ensure_reorder_access` ở `folder_controller.py`) + `reorderSiblingIds` (tính
  lại mảng thứ tự, thuần, có test rìa: kéo chính nó, thiếu id, mảng rỗng).
- `use-folder-drag-move.ts`: thêm `canReorderWith`/`onReorderDrop`, gọi
  `useReorderDocFolders` gửi `sort_order` cho **TOÀN BỘ** anh em (không chỉ hai
  dòng đổi chỗ) — backend nhận số nguyên thật, không "chen" được giữa hai số
  liền kề. `folder-tree-panel.tsx` truyền hai prop này vào `TreeView`.

## 2. Bộ lọc «Thư mục» + hàng loạt ở màn Văn bản
- `shared/hooks/use-row-selection.ts` (mới, test riêng) +
  `shared/data-table/selection-column.tsx` (mới, factory cột «Chọn», test riêng)
  — trích từ cột/state đã có sẵn trong `folder-document-columns.tsx`/
  `folder-documents-table.tsx` (phase 05) để KHÔNG chép JSX checkbox lần hai.
  Đã refactor lại cả hai chỗ đó để dùng chung.
- `folder-bulk-actions.tsx`: `currentFolderId/currentFolderName` (bắt buộc) →
  `currentFolder?` (tùy chọn). Có giá trị → đủ 3 nút (trang thư mục); bỏ trống →
  chỉ «Thêm vào thư mục…» (màn Văn bản, không có "thư mục đang xem").
- `document-folder-filter-select.tsx` (mới): popover chọn MỘT thư mục, tái
  dùng `FolderPickerResults` của `folder-picker.tsx` nhưng KHÔNG lọc theo
  `my_level`/pháp nhân (thấy thư mục để LỌC không mở quyền đọc văn bản — danh
  sách vẫn lọc bằng quyền văn bản riêng). Sentinel «tất cả» = **`-1`**
  (`FOLDER_FILTER_ALL`), không dùng `0` (CR-322).
- `folder-filter-control.tsx` (mới): gộp ô chọn + công tắc «Gồm thư mục con».
- `outgoing-documents-tab.tsx`: thêm `folder_id`/`folder_sub` lên URL (thêm vào
  `preserveParams`), đi đường Ô RIÊNG như `typeSelect`/`fullTextSwitch` — KHÔNG
  qua `DOCUMENT_LIST_FILTER_FIELDS`/`ConditionalFilter` vì backend
  `_list_query` đọc `folder_id`/`include_subfolders` thẳng từ query string gốc,
  ngoài whitelist `FILTERABLE` (engine kia luôn gắn hậu tố `__eq` vào tên
  param). Thêm cột «Chọn» + `FolderBulkActions` — bọc thêm một tầng `<div>`
  NGOÀI `Card` (không nhét vào trong) vì `Card` có `-mx-3 -mt-3` kéo thanh công
  cụ `DataTable` lên sát mép ở khổ hẹp; chèn thứ gì vào trước `DataTable` bên
  trong `Card` sẽ bị thanh đó đè lên.
- Tách `MIN_QUERY_LENGTH` từ hằng cục bộ của `outgoing-documents-tab.tsx` thành
  `export` ở `use-document-search.ts` — dùng chung cho cả hai màn, tránh chép
  số tay (mốc phải khớp `ngram n=2` của backend).

## 3. Tìm toàn văn ở trang thư mục
- `folder-documents-table.tsx`: thêm `full_text` (URL) gọi CẢ HAI hook
  (`useDocuments`/`useDocumentSearch`) mọi lượt render, chọn qua `enabled` —
  đúng lối `outgoing-documents-tab.tsx`. `sharedParams` gồm
  `folder_id`/`include_subfolders` của thư mục đang xem + lọc loại/trạng
  thái/năm hiện có. Chèn `SearchSnippet` dưới ô «Tên văn bản» khi bật. Ba câu
  rỗng khác nhau: chưa đủ ký tự · lọc không khớp · thư mục chưa có văn bản.
- `folder-documents-filter-toolbar.tsx`: thêm công tắc «Tìm cả nội dung».

## Cổng kiểm tra (chạy trong container `erp`)
- `npm run typecheck`: **0 lỗi**.
- `npm run lint`: **0 lỗi, 31 cảnh báo** — đúng baseline cũ (đối chiếu bằng
  `grep` danh sách tệp có cảnh báo, không tệp nào tôi sửa lọt vào ngoài một
  cảnh báo `react-hooks/exhaustive-deps` tôi tự gây ra rồi tự sửa bằng cách
  destructure `useRowSelection()` thẳng thay vì giữ đối tượng `selection`).
- `npx vitest run src/modules/document src/shared/tree src/shared/data-table
  src/shared/hooks`: **81 tệp / 616 bài — xanh hết** (không có bài nào hỏng do
  thay đổi này; test mới: `resolve-drop-zone` 6, `use-tree-row-drop-zone`
  (gián tiếp qua `tree-view.test.tsx` +8 bài mới), `folder-drop-target` +16
  bài mới (reorder), `use-row-selection` 9, `selection-column` 7).

## Tệp đã sửa/tạo
Tạo: `shared/tree/resolve-drop-zone.ts(+test)`, `shared/tree/use-tree-row-drop-zone.ts`,
`shared/hooks/use-row-selection.ts(+test)`, `shared/data-table/selection-column.tsx(+test)`,
`modules/document/components/document-folder-filter-select.tsx`,
`modules/document/components/folder-filter-control.tsx`.

Sửa: `shared/tree/tree-row.tsx`, `shared/tree/tree-view.tsx`,
`shared/tree/tree-view.test.tsx`, `shared/data-table/index.ts`,
`modules/document/helpers/folder-drop-target.ts(+test)`,
`modules/document/hooks/use-folder-drag-move.ts`,
`modules/document/hooks/use-document-search.ts` (export `MIN_QUERY_LENGTH`),
`modules/document/components/folder-tree-panel.tsx`,
`modules/document/components/folder-document-columns.tsx`,
`modules/document/components/folder-documents-table.tsx`,
`modules/document/components/folder-documents-filter-toolbar.tsx`,
`modules/document/components/folder-bulk-actions.tsx`,
`modules/document/components/outgoing-documents-tab.tsx`.

Kế hoạch: `plan.md` (phase 06/07 ☐→✅), `phase-05-...md`, `phase-06-...md`,
`phase-07-...md` (Todo + ghi chú cập nhật).

## Mối lo còn lại (báo lead)
- `outgoing-documents-tab.tsx` đã **545 dòng** (460 trước lượt này, +85) — vượt
  xa luật <200 dòng. ĐÃ trích ra được `folder-filter-control.tsx` +
  `document-folder-filter-select.tsx` + `selection-column.tsx` +
  `use-row-selection.ts` để hạn chế phần phình thêm, nhưng không dám tách tiếp
  phần `toolbar={...}` (JSX canh pixel dày đặc, nhiều comment "⚠️ số học sát"
  cho khổ 360-393px) vì không có trình duyệt thật để kiểm lại sau khi tách —
  rủi ro vỡ layout khổ hẹp mà không phát hiện được qua `vitest`/`tsc`. Hai
  lượt trước (phase 06, phase 07) cũng để nguyên với lý do tương tự.
- Bấm tay qua trình duyệt thật (kéo-thả đổi thứ tự, bộ lọc thư mục, tìm toàn
  văn ở trang thư mục) **chưa làm** trong phiên này — chỉ kiểm bằng
  typecheck/lint/vitest. Đề nghị bấm tay trước khi coi phase 05/06/07 đóng hẳn.
- Đo hiệu năng tìm toàn văn trên ~50k văn bản (mục còn lại của phase 07) vẫn
  chưa làm — không đủ dữ liệu ở local, không thuộc phạm vi giao việc lần này.

## Không có câu hỏi treo

**Status:** DONE
