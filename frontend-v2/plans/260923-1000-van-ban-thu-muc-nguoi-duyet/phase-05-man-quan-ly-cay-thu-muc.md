# Phase 05 — Trang quản lý cây thư mục

**Ưu tiên:** cao · **Trạng thái:** ✅ · **Phụ thuộc:** 03, 04 (ô tìm toàn văn gắn thêm khi 07 xong)

## Bối cảnh
- Mẫu sidebar cây: `frontend-v2/src/modules/work/components/work-sidebar-tree.tsx`
- Dòng cây thụt lề: `modules/document/components/document-tree-node.tsx`
- UI tham khảo để port (app riêng): `help-center/src/components/{move-article-dialog,help-breadcrumb,help-search-box}.tsx`
- Kéo thả: `@dnd-kit` (`work/utils/kanban-drop.ts`)
- Chọn chủ thể phân quyền: `components/document-access-dialog.tsx`, `access-subject-chips.tsx` (dùng lại)
- `DataTable` (đọc `docs/ui/table.md`), cột `components/outgoing-document-columns.tsx`
- Menu `modules/document/routes.tsx`; đường dẫn `shared/constants/app-routes.ts`

## Yêu cầu
Route `/document/folders` (menu «Thư mục văn bản», cạnh «Sổ văn bản», gác `doc_folder.read`). Hai khung:

**Khung trái — cây**
- Tầng gốc = các pháp nhân mình thấy (biểu tượng `Building2`), bên dưới là thư mục (`Folder`/`FolderOpen`, `FolderLock` khi riêng tư). Tổ tiên chỉ-hiện-tên tô mờ, không bấm thao tác.
- Ô tìm thư mục gập dấu: lọc cây giữ tổ tiên, tự mở nhánh, tô phần khớp; Esc xóa.
- Mỗi nút: tên + số văn bản cả nhánh (mình đọc được).
- Menu chuột phải / nút `⋯` theo `my_level`: Thêm thư mục con · Đổi tên tại chỗ · Chuyển tới… · Phân quyền… · Ngừng dùng/Khôi phục · Xóa. Thư mục pháp nhân chỉ có Thêm con + Phân quyền.
- Kéo thả thư mục (chuyển cha / đổi thứ tự); đích không hợp lệ (chính nó, con cháu, khác pháp nhân, vượt 6 cấp, mức < 2) tô đỏ và không nhận. Chuyển nhánh có văn bản thì hỏi xác nhận.
- Nhớ mở/gập ở `localStorage`; công tắc «Hiện thư mục ngừng dùng».
- Bàn phím: ↑↓ ←→ Enter, F2 đổi tên; `role="tree"`/`treeitem`, `aria-expanded`.

**Khung phải — thư mục đang chọn**
- Breadcrumb + tên + mô tả + huy hiệu mức quyền của tôi + nút «Tạo văn bản tại đây» (`/document/documents/new?folder_id=`).
- Tab **Văn bản**: thư mục con dạng thẻ; bảng văn bản với ô tìm (siêu dữ liệu; bật «Tìm cả nội dung» khi phase 07 xong), công tắc **«Gồm thư mục con»** (mặc định bật), lọc loại/trạng thái/năm; cột «Thư mục» khi gồm con; tick nhiều dòng → **Thêm vào thư mục… / Chuyển tới… / Gỡ khỏi thư mục này**; kéo dòng thả vào nút cây = thêm vào thư mục đó. Báo kết quả «đã chuyển n · bị từ chối m (lý do)».
- Tab **Phân quyền** (chỉ mức Quản lý): chọn «Mức mặc định cho người trong pháp nhân» (Riêng tư/Xem/Đóng góp); bảng quyền gồm dòng **kế thừa** (chỉ đọc, ghi «kế thừa từ ‹thư mục›») và dòng khai tại đây (thêm/sửa/thu hồi, cho/cấm, hiệu lực từ–đến). Câu nhắc cố định: *«Quyền thư mục không cho đọc văn bản — người được cấp vẫn chỉ thấy văn bản họ có quyền xem.»*
- URL: `?folder=<id|all>&tab=&q=&sub=1&page=`.
- Rỗng phân biệt *thư mục chưa có văn bản* / *không khớp tìm kiếm*.
- Màn hẹp: cây thành `Sheet` mở bằng nút «Thư mục».

## Kiến trúc
- **`shared/tree/`** (mới, dùng chung, không chứa gì của văn bản): `tree-view.tsx`, `use-tree-expansion.ts`, `filter-tree.ts` (hàm thuần: lọc giữ tổ tiên), `flatten-tree.ts`.
- **`modules/document/`**:
  - `api/document-folder-api.ts`, `types/document-folder.ts`, `hooks/use-document-folders.ts`, `hooks/use-document-folder-access.ts`
  - `components/folder-tree-panel.tsx`, `folder-tree-item.tsx`, `folder-form-dialog.tsx`, `folder-move-dialog.tsx`, `folder-contents-panel.tsx`, `folder-documents-table.tsx`, `folder-bulk-actions.tsx`, `folder-access-tab.tsx`, `folder-access-form.tsx`
  - `helpers/folder-drop-target.ts` (hàm thuần), `helpers/folder-level-label.ts`
  - `pages/document-folder-page.tsx`
- Query key ở `shared/constants/query-keys.ts`; chuyển/gắn xong invalidate cây + documents.
- Mutation chống bấm đúp bằng `useRef`; nút trong form `type="button"` (bẫy CR-317).

## Các bước
1. `shared/tree` + test hàm thuần (rỗng, 1 nút, 6 cấp, dấu tiếng Việt, giữ tổ tiên).
2. API/hook/types.
3. Khung cây + thao tác + hộp thoại.
4. Khung nội dung + bảng + URL + thao tác hàng loạt.
5. Tab phân quyền.
6. Kéo thả.
7. Route/menu/quyền; màn hẹp kiểm bằng `emulate`.
8. Bấm tay: 3 cấp, chuyển nhánh, thư mục riêng tư với tài khoản khác pháp nhân, tìm «quyet dinh».

## Todo
- [x] `shared/tree` + test
- [x] API/hook/types
- [x] Khung cây + thao tác
- [x] Khung nội dung + hàng loạt
- [x] Tab phân quyền
- [x] Kéo thả (đổi cha + hỏi xác nhận khi nhánh có văn bản + đổi thứ tự anh em cùng cha, xem cập nhật 23/09 tối)
- [x] Route/menu + màn hẹp
- [ ] Bấm tay xác nhận (còn nợ — chưa dựng được UI thật để bấm tay trong phiên này)

## Chưa làm (báo cho lead)
- **Kéo một DÒNG VĂN BẢN từ bảng thả vào nút cây** = thêm vào thư mục đó — `DataTable`
  (`shared/data-table`) chưa có API kéo THEO DÒNG (chỉ có kéo cột để đổi vị trí/độ rộng). Người
  dùng vẫn làm được việc tương đương bằng tick chọn + nút "Thêm vào thư mục…"/"Chuyển tới…"
  (`folder-bulk-actions.tsx`). Lead đã chốt: KHÔNG cần làm (bulk action đã đủ).

### Cập nhật 23/09/2026 (tối) — đã xong cả hai mục còn treo
- **Kéo-thả ĐỔI THỨ TỰ anh em cùng cha** — `shared/tree` thêm `resolve-drop-zone.ts` (hàm thuần,
  có test) + `use-tree-row-drop-zone.ts` chia MỘT dòng thành 3 vùng thả theo con trỏ (mép trên/dưới
  = đổi thứ tự, giữa = đổi cha, vẽ vạch chỉ báo) khi cả hai khả năng cùng hợp lệ trên một dòng;
  `TreeView` thêm `canReorderWith`/`onReorderDrop`. Luật hợp lệ ở
  `helpers/folder-drop-target.ts::isValidFolderReorderTarget` (cùng cha + QUẢN LÝ trên cha chung —
  khác hẳn đổi cha, đọc đúng `_ensure_reorder_access` ở `folder_controller.py`) +
  `reorderSiblingIds` (tính lại thứ tự mảng, cả hai đều có test). `use-folder-drag-move.ts` gọi
  `useReorderDocFolders` gửi lại `sort_order` cho TOÀN BỘ anh em (không chỉ hai dòng đổi chỗ — backend
  nhận số thật, không "chen" được giữa hai số nguyên liền kề).
- **Ô tìm cả nội dung ở trang thư mục** — `folder-documents-table.tsx` +
  `folder-documents-filter-toolbar.tsx` đã gắn công tắc, dùng `useDocumentSearch` +
  `SearchSnippet` (phase 07), kèm `folder_id`/`include_subfolders` của thư mục đang xem.

## Thành công khi
- Cây 500 thư mục dựng < 200ms, lọc tức thời.
- Mọi thao tác làm được bằng chuột phải, nút `⋯` và bàn phím.

## Rủi ro
- Tệp trang phình → tách panel như trên, mỗi tệp < 200 dòng.
- Kéo thả nhầm → luôn có hộp thoại «Chuyển tới…» thay thế + xác nhận khi chuyển nhánh.

## Bảo mật
- Giao diện chỉ đọc `my_level`; không tự tính quyền. Backend chặn thật.
