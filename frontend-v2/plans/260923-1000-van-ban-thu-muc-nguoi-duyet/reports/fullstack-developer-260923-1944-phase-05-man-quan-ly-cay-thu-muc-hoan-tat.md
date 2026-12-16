# Phase 05 — hoàn tất (tiếp nối agent bị stall)

**Trạng thái:** ✅ completed (đã cập nhật `plan.md` + `phase-05-...md`)

## Bối cảnh nhận việc

Agent trước dựng gần đủ toàn bộ phase 05 (khung cây, khung nội dung, tab phân quyền, hộp thoại,
kéo thả cơ bản, route/menu) rồi bị stall lúc chạy lint/vitest. Việc của tôi: rà lại theo checklist
spec, hoàn thiện phần còn thiếu, dọn cỡ tệp, chạy đủ ba cổng.

## Đã kiểm — đối chiếu Todo trong spec

| Hạng mục | Trạng thái trước | Việc đã làm |
|---|---|---|
| `shared/tree` + test | Có sẵn, đủ | Không đổi logic, chỉ TÁCH tệp (xem dưới) |
| API/hook/types | Có sẵn, đủ | — |
| Khung cây + thao tác (thêm con/đổi tên/chuyển/ngừng dùng/xóa, `my_level`, tìm giữ tổ tiên, F2, bàn phím) | Có sẵn, đủ | — |
| Khung nội dung (breadcrumb + thẻ con + bảng + lọc + `sub=1` + URL state) | Có sẵn, đủ | Tách toolbar lọc ra tệp riêng (cỡ tệp) |
| Hàng loạt (thêm/chuyển/gỡ + câu "đã X n · bị từ chối m") | Có sẵn, đủ | — |
| Tab phân quyền (mức mặc định + bảng kế thừa/khai tại đây + câu nhắc cố định) | Có sẵn, đủ | — |
| Kéo thả đổi cha | Có sẵn nhưng **THIẾU xác nhận khi nhánh có văn bản** | **Đã vá** — xem mục riêng dưới |
| Route/menu + màn hẹp (`Sheet`) | Có sẵn, đúng (gác `doc_folder.read`, không bỏ trống `entity`) | — |

## Vá: kéo-thả thiếu hộp xác nhận khi nhánh có văn bản

Spec: *"Chuyển nhánh có văn bản thì hỏi xác nhận"* — hộp thoại «Chuyển tới…»
(`folder-move-dialog.tsx`) đã làm đúng, nhưng đường KÉO THẢ THẬT trên cây
(`use-folder-drag-move.ts` → `onDropNode`) gọi thẳng `moveFolder.mutate` không hỏi gì, mất tính
nhất quán giữa hai đường tới cùng một hành động.

- `use-folder-drag-move.ts`: thêm state `pendingDrop` — thả hợp lệ mà
  `source.document_count_branch > 0` thì KHÔNG mutate ngay, chờ `confirmPendingDrop()`.
- `folder-tree-panel-dialogs.tsx`: thêm `AlertDialog` thứ tư (cùng câu cảnh báo với
  `folder-move-dialog.tsx` để hai đường không lệch chữ).
- `folder-tree-panel.tsx`: truyền `drag` xuống `FolderTreePanelDialogs`.

## Dọn cỡ tệp (luật <200 dòng)

Ba tệp vượt trần lúc nhận việc — tách, KHÔNG đổi hành vi (test cũ vẫn xanh nguyên):

- `shared/tree/tree-view.tsx` 281→176: tách `tree-row.tsx` (JSX một dòng cây) +
  `tree-keyboard-nav.ts` (hàm thuần `resolveTreeKeyAction`, thêm test riêng 13 case — Home/End,
  biên mảng, ArrowLeft/Right mở/đóng vs nhảy dòng).
- `folder-tree-item.tsx` 213→96: tách `folder-tree-actions-menu.tsx` (menu `⋯` theo `my_level`).
- `folder-documents-table.tsx` 206→160: tách `folder-documents-filter-toolbar.tsx` (5 ô lọc).

## Chưa làm — báo lead (đã ghi vào phase-05-...md § Chưa làm)

1. **Kéo-thả ĐỔI THỨ TỰ anh em** (`sort_order`) — `useReorderDocFolders` đã có sẵn hook nhưng
   chưa gọi ở đâu. `TreeView` dùng chung chỉ hỗ trợ "thả VÀO một node" (đổi cha), không có UI
   "thả giữa hai dòng". Không phải lỗ an toàn dữ liệu (đổi cha vẫn chạy đúng), chỉ thiếu tinh
   chỉnh thứ tự hiển thị — cân nhắc mở rộng `TreeView` sau nếu cần (ảnh hưởng cả phase 09).
2. **Kéo một DÒNG VĂN BẢN từ bảng thả vào nút cây** — `DataTable` chưa có API kéo THEO DÒNG (chỉ
   kéo CỘT). Đã có lối thay thế đủ dùng: tick chọn + "Thêm vào thư mục…"/"Chuyển tới…".
3. **Ô «Tìm cả nội dung»** — `hooks/use-document-search.ts` + `components/search-snippet.tsx`
   CHƯA tồn tại (phase 07 chưa làm), đúng như đã báo trước. Bảng văn bản trong thư mục hiện chỉ
   tìm theo siêu dữ liệu.
4. Todo "Bấm tay xác nhận" (3 cấp, chuyển nhánh, thư mục riêng tư khác pháp nhân, tìm "quyet
   dinh") — chưa bấm tay qua trình duyệt thật trong phiên này, để lại `[ ]`.

## Ghi chú khác

- Thấy tệp mới `components/document-folders-card.tsx` (untracked) không nằm trong sở hữu phase
  05 — không đụng vào, có vẻ agent phase 06/09 khác đang dựng song song.
- `folder-picker.tsx`/`folder-picker-results.tsx`/`folder-chip-list.tsx`/`folder-quick-create-form.tsx`
  thuộc phase 06 — chỉ đọc để tránh phá interface, không sửa.

## Cổng kiểm tra

- `npm run typecheck`: **0 lỗi**.
- `npm run lint`: **0 lỗi**, 31 warning — toàn bộ nằm ở tệp KHÔNG liên quan (`survey-detail-page.tsx`,
  `survey-request-detail-page.tsx`, `data-table-pagination.tsx`), không có warning mới ở
  `folder-*`/`tree-*`.
- `npx vitest run src/modules/document src/shared/tree`: **57 file · 421 test PASS** (gồm
  `tree-view.test.tsx` 25 test và `tree-keyboard-nav.test.ts` 13 test mới).
- Mọi tệp sở hữu của phase 05 đều <200 dòng.

## Tệp đã sửa/thêm

Sửa: `hooks/use-folder-drag-move.ts`, `components/folder-tree-panel-dialogs.tsx`,
`components/folder-tree-panel.tsx`, `components/folder-tree-item.tsx`,
`components/folder-documents-table.tsx`, `shared/tree/tree-view.tsx`.

Thêm: `components/folder-tree-actions-menu.tsx`, `components/folder-documents-filter-toolbar.tsx`,
`shared/tree/tree-row.tsx`, `shared/tree/tree-keyboard-nav.ts`, `shared/tree/tree-keyboard-nav.test.ts`.

Cập nhật kế hoạch: `plan.md` (phase 05 ☐→✅), `phase-05-man-quan-ly-cay-thu-muc.md` (Todo + mục
"Chưa làm").

## Không unresolved questions
