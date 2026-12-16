# Phase 10A — Cây thư mục kiểu VS Code Explorer (phản hồi 23/09/2026)

**Trạng thái:** xong. Phạm vi: phản hồi 6 gạch đầu dòng của đại ca về `/document/folders` +
tin nhắn giữa chừng của lead (đổi nhãn menu «Phân quyền…» → «Chia sẻ…»).

## Bối cảnh phát hiện được

Trước khi sửa, đã đọc `shared/tree/*` và `folder-tree-*` — hóa ra một phiên làm việc TRƯỚC đó
(chưa commit, không có báo cáo) đã dựng SẴN phần lớn khung VS Code (chevron xoay, đường gióng
thụt lề, hàng 24px/13px, tiêu đề HOA + nút icon hiện khi rê chuột, đổi tên tại chỗ F2). Ảnh chụp
của đại ca khớp ĐÚNG với bản đó (ô tìm to + công tắc to luôn hiện, đếm mọi dòng kể cả 0) — không
phải bản cũ hơn. Việc còn lại chính là 6 yêu cầu, không phải dựng lại từ đầu.

## Đã làm

1. **Tiêu đề gọn** (`folder-tree-panel-header.tsx`): thêm nút icon *Tìm* (bật/tắt ô lọc gọn
   `h-7 text-xs`, Esc đóng+xóa từ khóa) và menu `⋯` (`DropdownMenu`) gom checkbox «Hiện thư mục
   ngừng dùng». Bỏ hẳn ô tìm to + `Switch` luôn hiện.
2. **`display_name`** (backend + frontend, có pytest): `folder_tree_service.py` thêm
   `_company_short_names` + `_display_label_of` — gốc pháp nhân ưu tiên `Company.short_name`,
   lùi về `name` (tên pháp lý đầy đủ, GIỮ NGUYÊN) nếu công ty chưa khai. `_node()` trả cả hai
   trường cho MỌI nơi gọi (`tree()` lẫn `get_detail()`). `DocFolderTreeNode.display_name` khai
   **tùy chọn** ở TS (không bắt buộc) — cố ý để không phá các nơi khác đang tự dựng object này
   bằng tay (test của module khác, `folder-picker.test.tsx`…) mà tôi không có quyền sửa.
   `build-folder-tree.ts` dùng `display_name || name` làm nhãn hiện trên cây; tooltip cả dòng
   (mới, `shared/tree` thêm prop `getTooltip`) dựng TÊN ĐẦY ĐỦ + đường dẫn từ gốc
   (`folder-tree-tooltip.ts`, đi bằng `parent_id`).
3. **Chevron trên MỌI thư mục + «(trống)»**: `TreeNode.expandable?: boolean` (shared/tree) —
   ép hiện chevron dù `children` rỗng/`undefined`; `build-folder-tree.ts` gắn `expandable: true`
   cho mọi node. `insert-folder-document-leaves.ts` chèn dòng «(trống)» mờ khi mở một thư mục
   không có cả thư mục con lẫn văn bản trực tiếp; dòng «Đang tải…» trong lúc nạp.
4. **Văn bản làm lá dưới thư mục**: `useFolderTreeDocumentLeaves` (`useQueries`, một truy vấn
   /folder ĐANG MỞ, `folder_id` + `include_subfolders=false` + `page_size=100`) +
   `insertFolderDocumentLeaves` chèn văn bản SAU thư mục con thật (kiểu VS Code: thư mục trước,
   tệp sau); vượt 100 thì lá cuối «Xem thêm n văn bản…» chọn đúng thư mục đó ở khung phải. Icon
   `FileText` tô màu theo `STATUS_VARIANTS` (cùng phân loại huy hiệu trạng thái, không bịa màu
   mới). Click/Enter một lá văn bản → điều hướng thẳng trang chi tiết (đơn giản hóa: KHÔNG tách
   "chọn" khỏi "mở" vì `TreeView` hiện dùng CHUNG `onSelect` cho cả click lẫn Enter — tách ra
   phải sửa `tree-keyboard-nav.ts` dùng chung với cây tệp phase 09, rủi ro không đáng cho một
   khác biệt UX nhỏ). Kéo lá văn bản dùng ĐÚNG hợp đồng liên khung
   `helpers/folder-drag-payload.ts` (đọc, không sửa file của Agent B) qua prop MỚI
   `TreeView.onDragStartEvent` (kèm `DragEvent` thật, khác `onDragStartNode` cũ không có
   `dataTransfer`).
5. **Icon màu + đếm chỉ hiện khi rê/chọn**: icon thư mục thêm `dark:` cho amber; `FolderCountBadge`
   ẩn hẳn khi `document_count_branch <= 0` (không còn số 0 gây rối), còn lại
   `opacity-0 group-hover:opacity-100 group-aria-selected:opacity-100`.
6. **Chọn full-bleed, không viền tròn dày**: bỏ `rounded-sm` khỏi `tree-row.tsx` (dòng tô sát
   hai mép khung, không phải "chip" nổi) + bỏ `px-1` bao ngoài ở `folder-tree-panel.tsx`.
   `bg-accent` (chọn) + `ring-1 ring-inset` (tiêu điểm bàn phím) giữ nguyên như thiết kế gốc,
   không đổi — đây vốn đã đúng đặc tả, khác biệt "viền tròn dày" trong ảnh chụp đến từ bo góc +
   không full-bleed, đã sửa ở trên.
7. **Tin nhắn lead giữa chừng**: đổi «Phân quyền…» → «Chia sẻ…» (icon `Share2`) trong
   `folder-tree-actions-menu.tsx`; hành vi bấm GIỮ NGUYÊN (`onAction('access')` → `?tab=access`,
   khung phải tự mở hộp Chia sẻ). Không đụng `pages/document-folder-page.tsx` — cơ chế `?tab=`
   đã đúng sẵn, không cần sửa.

## Modularization (giữ mọi tệp < 200 dòng)

Tách thêm 3 hook mới khỏi `folder-tree-panel.tsx` (đã sát 200 dòng trước khi thêm tính năng):
`use-folder-tree-search-box.ts` (state ô lọc gọn — CỐ Ý không giữ `inputRef` trong object trả
về, `react-hooks/refs` cảnh báo "Cannot access refs during render" nếu làm vậy), `use-folder-tree-drag.ts`
(gộp kéo-đổi-cha của `useFolderDragMove` với kéo lá văn bản), `use-persisted-folder-tree-expansion.ts`
(bọc `useTreeExpansion` + `localStorage`). Tách `use-tree-view-roving-focus.ts` khỏi
`tree-view.tsx` (222 → 185 dòng) cùng lý do.

## File đã sửa/tạo

**Backend:** `backend/app/modules/doc_catalog/folder_tree_service.py` (+ hàm `_company_short_names`/
`_display_label_of`, sửa `_node`/`tree`/`get_detail`) · `test/backend/test_van_ban_thu_muc.py`
(+1 test `display_name`).

**shared/tree:** `tree-types.ts` (+`expandable`) · `flatten-tree.ts` (+ dùng `expandable`, vá lỗi
`flattenTree(undefined,...)`) · `flatten-tree.test.ts` (+2 test) · `tree-view.tsx` (+`getTooltip`,
+`onDragStartEvent`, tách hook) · `tree-row.tsx` (+tooltip, bỏ `rounded-sm`) ·
`use-tree-row-dnd.ts` (+`onDragStartEvent`) · MỚI `use-tree-view-roving-focus.ts`.

**Module document — mới:** `helpers/folder-tree-tooltip.ts(+.test)` ·
`helpers/folder-tree-document-leaf-id.ts(+.test)` · `helpers/insert-folder-document-leaves.ts(+.test)` ·
`hooks/use-folder-tree-document-leaves.ts` · `hooks/use-folder-tree-nodes.ts` ·
`hooks/use-folder-tree-search-box.ts` · `hooks/use-folder-tree-drag.ts` ·
`hooks/use-persisted-folder-tree-expansion.ts` · `components/folder-tree-document-leaf-item.tsx`.

**Module document — sửa:** `types/document-folder.ts` (+`display_name?`) ·
`helpers/build-folder-tree.ts(+.test)` (label ưu tiên `display_name`, `expandable: true`) ·
`components/folder-tree-panel.tsx` (viết lại) · `components/folder-tree-panel-header.tsx` (viết lại) ·
`components/folder-tree-row-renderers.tsx` (+ lá văn bản, +`getTooltip`) ·
`components/folder-tree-item.tsx` (`FolderCountBadge` ẩn khi 0 + chỉ hiện hover/chọn) ·
`components/folder-tree-actions-menu.tsx` (nhãn «Chia sẻ…») ·
`components/folder-tree-panel.test.tsx` + `folder-tree-panel-shell.test.tsx` (bọc `MemoryRouter`,
mock `use-folder-tree-document-leaves` — `FolderTreePanel` giờ gọi `useNavigate()`).

## Cổng kiểm tra

- Backend: `pytest test/backend/test_van_ban_thu_muc*.py test/backend/test_pham_vi_khai_du_b07.py`
  → **75 + 28 pass**.
- `npm run typecheck` → **0 lỗi**.
- `npm run lint` → **0 lỗi, 31 cảnh báo** (đúng mức nền cũ, không cảnh báo mới ở tệp đã sửa).
- `npx vitest run src/modules/document src/shared/tree` → **78 tệp / 618 bài, xanh hết**
  (bao gồm 41 bài mới của phiên này).
- Bấm tay trên trình duyệt: KHÔNG có công cụ Chrome DevTools trong danh sách tool được cấp ở
  phiên này — dựa vào bộ test + đọc kỹ JSX/className thay thế, như luật dự phòng đã ghi trong
  yêu cầu.

## Việc CHƯA làm / đơn giản hóa có chủ đích

- Enter/click/double-click trên lá văn bản đều điều hướng NGAY (không tách "chọn" khỏi "mở") —
  lý do kỹ thuật ghi ở mục 4 trên. Nếu đại ca muốn tách hẳn, cần thêm một loại action mới cho
  `resolveTreeKeyAction`/`TreeView` (đụng cây tệp phase 09) — nên làm ở một lượt riêng có test
  canh cho document-file-tree.tsx.
- Không đổi `search_folders`/`breadcrumb_map` phía backend sang `display_name` — yêu cầu chỉ nói
  `GET /tree`; hai hàm kia dùng cho ô tìm thư mục/breadcrumb, giữ tên đầy đủ hợp lý hơn.
- Chưa chạm `pages/document-folder-page.tsx` dù lead cho phép — cơ chế `?tab=access` đã đúng sẵn.

## Câu hỏi còn để ngỏ

- Không có câu hỏi chặn — nếu muốn "chọn ≠ mở" cho lá văn bản thật sự tách bạch, cần đại ca
  duyệt việc đụng `tree-keyboard-nav.ts` (ảnh hưởng cả cây tệp phase 09).
