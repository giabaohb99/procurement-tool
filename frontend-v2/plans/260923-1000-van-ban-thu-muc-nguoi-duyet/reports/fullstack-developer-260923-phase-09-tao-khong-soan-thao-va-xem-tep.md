# Phase 09 — «Tạo, không soạn thảo» + tab Tệp + tạm tắt hạn xem tệp

Trạng thái: DONE (chưa bấm tay khổ hẹp — xem "Chưa làm" cuối báo cáo, thuộc phase 08).

## Backend

- `backend/app/core/config.py` — `DOC_ATTACHMENT_VIEW_WINDOW_ENABLED: bool = False`.
- `backend/app/core/app_settings.py` — REGISTRY thêm `doc_attachment_view_window_enabled`.
- `backend/app/modules/setting/service.py` — FIELDS thêm 1 mục nhóm `document`; `frontend-v2/src/modules/system/{types/setting.ts,pages/setting-page.tsx}` thêm group `document` (tab "Văn bản" trong Cấu hình hệ thống — không sửa gì khác ở màn đó).
- `backend/app/modules/document/attachment_window.py` — `view_window_expired()` đọc công tắc, TẮT thì luôn `False`. Một chỗ chặn duy nhất, `block_if_expired` và mọi chỗ gọi tự theo.
- `backend/app/modules/document/serializer.py` — `serialize_many` thêm `has_content` (bool, từ `content_html` đã nạp sẵn, không query thêm) và `attachment_view_window_enabled` (1 lần tra `app_settings` cho cả trang).
- `backend/app/modules/document/files_controller.py` (mới) — `GET /api/documents/{id}/attachments`: tệp MỌI phiên bản một truy vấn, kèm `version_id/version_no/is_current_version/created_by_name/created_at`. Quyền qua `_load` của `document/controller.py` (không lặp kiểm theo từng bản). Đăng ký trong `main.py` (additive, đã re-đọc trước khi sửa vì phase-04 đang sửa cùng file).

Test mới/sửa: `test/backend/test_han_xem_tep_dinh_kem.py` (11, sửa để tự BẬT công tắc — mặc định giờ TẮT), `test/backend/test_van_ban_tab_tep_theo_phien_ban.py` (8, mới). Chạy nhóm document/attachment (639 bài, loại trừ 2 cụm lỗi có sẵn không do tôi) + 4 route-order + excel: tất cả xanh.

**5 lỗi backend KHÔNG do tôi** (đã xác minh trước/sau đều đỏ như nhau — `test_cau_hinh_ai_cr429.py` 3 bài + `test_nhat_ky_cau_hinh_cr429.py` 1 bài đòi `service.save()` validate/luôn-ghi-nhật-ký, tính năng đó chưa viết trong `setting/service.py`, không liên quan trường tôi thêm; `test_kiem_nhiem_phong_ban.py` 1 bài `ImportError subject_pairs` — phase-04 đang dựng dở `access_service.py`).

## Frontend

- `shared/tree/` (MỚI, dựng vì làm trước phase 05): `tree-types.ts`, `flatten-tree.ts`, `filter-tree.ts`, `use-tree-expansion.ts`, `tree-view.tsx` — 41 test, đủ role=tree/treeitem, roving tabindex, ↑↓←→/Home/End/Enter/Space, `onFocusChange` (mới, tách khỏi `onSelect` — chỉ bàn phím kích).
- `components/attachment-viewer-pane.tsx` (mới, tách khỏi `attachment-viewer-dialog.tsx`) — thêm `onViewError` để báo lỗi ra ngoài (tab Tệp dùng đánh dấu khóa).
- `helpers/group-files-by-version.ts` + test (7), `helpers/pick-default-document-tab.ts` + test (6).
- `hooks/use-document-files.ts` — `useDocumentFiles`, `useUploadDocumentFile`.
- `components/document-file-tree.tsx`, `document-file-list.tsx` (DataTable, không phân trang), `document-file-viewer-layout.tsx` (trái xem/phải cây, Sheet khổ hẹp qua `useIsMobile`, trước/sau bỏ qua tệp khóa, không xem-được-tại-chỗ → báo + tải về thay vì gọi `/view` chắc lỗi), `document-files-tab.tsx` (rẽ 0/1/nhiều, URL `?file=` push khi mở từ danh sách/replace khi đổi tiếp — Back luôn về danh sách) + test (12).
- `document-create-page.tsx` — 2 nút submit thật (`type="submit"`, không đổi type qua lại), `onClick` chỉ ghi Ý ĐỊNH vào ref, validate+lưu chung 1 đường; 0 tệp + mode files → `confirm()`; mode files ép `content_html: ''` kể cả khi có mẫu đã ghi ở bước 1; double-click guard đặt trong `onClick` (đồng bộ) + reset ở `onInvalid`/hộp thoại đóng/lỗi mutate.
- `document-detail-page.tsx` — tab Tệp mới, tab mặc định tự chuyển 1 lần khi `record` tải xong và tab đang là 'compose' mặc định (không đè link/tab người dùng tự chọn).
- `shared/constants/{app-routes.ts,query-keys.ts}` — `documentFiles(id, linkId?)`, `document.files(id)`.
- `types/document-record.ts`, `api/document-api.ts` (`DocumentVersionFile`, `listAllAttachments`) — cập nhật 2 test mock cũ (`book-documents-tab.test.tsx`, `document-card.test.tsx`) cho khớp field mới.

Typecheck: 0 lỗi (cả cây). Lint: 0 lỗi, 31 cảnh báo — toàn bộ pre-existing, không cảnh báo mới từ code của tôi (đã soi riêng). Vitest `src/modules/document src/shared/tree`: 49 file / 344 bài xanh; `src/modules/system` thêm vào cũng xanh (69 file / 575 bài + 1 expected-fail có sẵn).

## API `shared/tree` cho phase 05

```ts
// tree-types.ts
interface TreeNode<T=unknown> { id: string|number; label: string; children?: TreeNode<T>[]; data?: T }

// tree-view.tsx
<TreeView<T>
  nodes={TreeNode<T>[]}
  ariaLabel="..."                      // bắt buộc
  selectedId={string|number|null}
  onSelect={(node) => void}            // click / Enter / Space
  onFocusChange={(node) => void}       // optional — ↑↓/Home/End/← lùi cha (KHÔNG kèm click)
  expandedIds={Set<string|number>}     // giữ ở useTreeExpansion()
  onToggleExpand={(id) => void}
  highlightIds={Set<string|number>}    // optional, tô sáng kết quả filterTree
  renderIcon={(node) => ReactNode}
  renderBadge={(node) => ReactNode}
  renderTrailing={(node) => ReactNode}
/>

useTreeExpansion({ defaultExpandedIds? }) => { expandedIds, isExpanded, toggle, expand, collapse, expandAncestors, expandAll, collapseAll }
filterTree(nodes, predicate) => { nodes, matchedIds }   // giữ tổ tiên của match, KHÔNG lộ hết subtree của cha khớp
flattenTree(nodes, isExpanded) => FlatTreeNode<T>[]
```

## Chưa làm / cần người khác tiếp

- Kịch bản bấm tay (8 ca, kể cả màn hẹp/emulate) — theo đúng plan.md, đây là việc của **phase 08** ("ghi vào phase 08"), tôi không có công cụ trình duyệt trong phiên này nên không tự kiểm được. Cấu trúc code đã cover đủ cả 8 ca (đối chiếu logic), nhưng cần người/agent có browser tool xác nhận thị giác thật, nhất là Sheet khổ hẹp.
- Chưa viết test riêng cho `document-file-tree.tsx` / `document-file-list.tsx` / `document-file-viewer-layout.tsx` / `attachment-viewer-pane.tsx` (chỉ có test cho `document-files-tab.tsx` — mock 2 component con để cô lập logic rẽ nhánh, đúng tinh thần "test cực đoan chỗ dễ sai" chứ không lặp lại việc TreeView/DataTable đã tự test). Nếu cần phủ sâu hơn thì đây là việc còn treo.
- `document-create-page.tsx`/`document-detail-page.tsx` không có test riêng (baseline vốn không có, do độ phức tạp mock — theo đúng hiện trạng repo).

**Status:** DONE
