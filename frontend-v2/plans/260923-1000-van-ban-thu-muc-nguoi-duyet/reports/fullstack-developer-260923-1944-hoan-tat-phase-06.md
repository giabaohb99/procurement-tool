# Phase 06 — Chọn thư mục khi tạo văn bản + lọc — hoàn tất phần còn dở

Agent trước bị đơ giữa chừng (platform stream stall). Báo cáo này ghi lại
trạng thái ĐÃ DÒ được lúc bắt đầu, phần đã LÀM THÊM, và phần CÒN CHẶN.

## Đã có sẵn từ trước (không đụng, chỉ xác nhận đúng)

- `folder-picker.tsx` + `folder-picker.test.tsx` (13 test) + `folder-chip-list.tsx`
  + `default-folder-hint.ts`/test (9 test) — đầy đủ, đúng luật lọc `my_level >=
  Đóng góp` + đúng pháp nhân, chọn một/nhiều, ngôi sao thư mục chính, nút «Tạo
  thư mục mới».
- `types/document-folder.ts`, `api/document-folder-api.ts`,
  `hooks/use-document-folders.ts` — đủ API (tree/search/setDocumentFolders/
  link/unlink hàng loạt), đủ type, đủ invalidate cache.
- «Thư mục mặc định» của loại văn bản — `document-type-form.tsx` (ô
  `FolderPicker multiple=false`) + `document-type-schema.ts` +
  `types/document-type.ts` (`default_folder_id`) — xong hoàn chỉnh, có mô tả
  đúng luật rơi về thư mục pháp nhân khi khác pháp nhân/ngừng dùng.
- `document-main-info-fields.tsx` đã có sẵn prop `folderPicker` (điều khiển từ
  ngoài) + xử lý đổi loại/đổi pháp nhân đúng luật — CHỈ THIẾU nơi TRUYỀN prop
  đó vào (trang tạo chưa truyền).
- Backend: `doc_catalog/folder_tree_service.py` đã trả `my_level` từng nút cho
  cả `tree()`/`search_folders()`, gộp trong CÙNG một `effective_levels()` (không
  N+1). `document/schema.py` (`DocumentCreate`/`DocumentUpdate`) đã nhận
  `folder_ids`/`primary_folder_id`; `document/service.py` đã gọi
  `folder_link_service.set_folders` + kiểm mức Đóng góp
  (`_ensure_folder_contribute`) cho thư mục MỚI thêm. Cửa hẹp
  `PUT /api/documents/{id}/folders` (`folder_document_link_controller.py`) đã
  đăng ký trong `main.py`.

Tóm lại: lúc bắt đầu, hạ tầng (API/hook/type/backend) đã xong 100%; phần THIẾU
là chỗ NỐI vào hai trang tạo/chi tiết và bảng danh sách.

## Đã làm thêm trong lượt này

1. **Màn tạo** (`document-create-page.tsx`) — thêm state
   `folderIds/primaryFolderId/folderTouched`, đọc `?folder_id=` trên URL làm
   giá trị đầu (ưu tiên cao nhất theo đúng yêu cầu, coi như đã "tự chọn" để đổi
   loại văn bản không ghi đè), truyền `folderPicker` vào
   `<DocumentMainInfoFields>`, gửi `folder_ids`/`primary_folder_id` trong cả
   hai lượt lưu (`goNext` bước 1 — nơi DUY NHẤT ô này còn hiện; và
   `createDocument` — đồng bộ lại cho chắc, không phải nguồn sự thật thứ hai).
2. **Thẻ thư mục ở chi tiết** — tạo mới `components/document-folders-card.tsx`:
   liệt kê `record.folders[]` (đường dẫn bấm được →
   `appRoutes.document.folderDetail`, sao vàng cho thư mục chính), nút «Sửa thư
   mục» (theo `canWrite`, KHÔNG theo trạng thái văn bản) mở hộp thoại chứa lại
   `FolderPicker`, lưu qua `useSetDocumentFolders` (`PUT .../folders`) — cố ý
   đứng NGOÀI `documentRecordSchema`/autosave nên không cần dirty-tracking
   riêng: trường này vốn không tồn tại trong payload của form chính, autosave
   không có gì để gửi đè. Đã gắn vào tab «Thông tin» của
   `document-detail-page.tsx`, ngay sau thẻ Chữ ký, trước thẻ Phạm vi.
3. **Cột «Thư mục» ở danh sách** — thêm vào
   `outgoing-document-columns.tsx`: `primary_folder_path` (đã lọc quyền từ
   backend) + badge `+n` (đếm thư mục phụ TRÊN CHÍNH mảng đã lọc quyền, không
   lộ số thư mục người xem không thấy), `defaultHidden` cùng lối cột «Sổ».

## Còn chặn — KHÔNG làm trong lượt này, có lý do rõ

**Bộ lọc nâng cao «Thư mục»** và **hành động hàng loạt «Thêm vào thư mục…»**
ở màn danh sách (`outgoing-documents-tab.tsx`) — hai việc còn lại của Todo #5:

- File đó KHÔNG nằm trong "File Ownership" của phase-06, và brief giao việc
  nói rõ một agent khác đang làm tính năng tìm toàn văn (phase 07) TRÊN CHÍNH
  file đó. File hiện tại (đọc, không sửa) rất dài (371 dòng), canh pixel từng
  centimet cho khổ hẹp (nhiều comment "⚠️ số học sát" về bề rộng ô tìm ở 393px/
  360px) — sửa mù vào khu vực đó rủi ro vỡ layout đã tinh chỉnh, mà không có
  cách nào coordinate trực tiếp với agent kia trong phiên này.
- Về mặt kỹ thuật, `folder_id`/`include_subfolders` KHÔNG lọc được qua cơ chế
  filter chung (`DOCUMENT_LIST_FILTER_FIELDS` + `ConditionalFilter`): engine đó
  luôn gắn hậu tố operator vào tên param (`folder_id__eq=`), trong khi backend
  `_list_query` đọc thẳng `folder_id`/`include_subfolders` từ query string GỐC,
  ngoài whitelist `FILTERABLE` (đã ghi rõ trong comment
  `api/document-api.ts:DocumentListParams`). Nghĩa là bắt buộc phải là MỘT Ô
  RIÊNG (không phải một dòng trong `DOCUMENT_LIST_FILTER_FIELDS`), gắn thẳng
  vào `outgoing-documents-tab.tsx` cùng lối `typeSelect`/`statusSelect` hiện
  có, đồng bộ URL qua `useUrlParamState` và thêm `folder_id`/`include_subfolders`
  vào mảng `preserveParams` của `FILTER_CONFIG`.
- Hành động hàng loạt còn chặn nặng hơn: `shared/data-table/*` (không thuộc sở
  hữu phase-06) hiện KHÔNG có cơ chế chọn nhiều dòng/checkbox nào cả (đã grep
  toàn bộ thư mục, không có `rowSelection`/`selectable`) — building nó là một
  thay đổi hạ tầng CHUNG ảnh hưởng mọi bảng trong app, vượt hẳn phạm vi phase
  06. `useLinkDocumentsToFolder()` (hàm ghi) đã có sẵn từ phase 03/05, chỉ
  thiếu tầng chọn dòng + toolbar để gọi nó.

**Đề xuất cho phase 08 (hoặc một lượt riêng sau khi outgoing-documents-tab.tsx
rảnh)**: (a) thêm ô lọc thư mục kiểu `FolderPicker multiple=false` + checkbox
"Gồm thư mục con" ngay cạnh `typeSelect`/`statusSelect`, đẩy `folder_id`/
`include_subfolders` thẳng vào `useDocuments(...)` (đã có type sẵn, không cần
sửa `document-api.ts`); (b) hoãn bulk action tới khi `shared/data-table` có
row-selection, hoặc làm một dialog riêng "Thêm nhiều văn bản vào thư mục" mở
từ trang Quản lý cây thư mục (đã có `folder-bulk-actions.tsx` làm mẫu) thay vì
từ bảng Văn bản.

## Kiểm tra

- `npm run typecheck` — **0 lỗi**.
- `npm run lint` — **0 lỗi**, 31 cảnh báo đều CŨ, không dính file nào tôi sửa
  (đã grep xác nhận).
- `npx vitest run src/modules/document src/shared/tree` — **421/421 xanh**
  (57 file), không có test nào hỏng do thay đổi này.
- Không đụng file backend nào trong lượt này → không chạy pytest.

## File đã sửa/tạo

- Sửa: `frontend-v2/src/modules/document/pages/document-create-page.tsx`
- Sửa: `frontend-v2/src/modules/document/pages/document-detail-page.tsx`
- Sửa: `frontend-v2/src/modules/document/components/outgoing-document-columns.tsx`
- Tạo: `frontend-v2/src/modules/document/components/document-folders-card.tsx`

## Todo phase-06 — cập nhật

- [x] `folder-picker` + test (đã có sẵn từ trước)
- [x] Màn tạo (làm thêm trong lượt này)
- [x] Thư mục mặc định của loại (đã có sẵn từ trước)
- [x] Thẻ thư mục ở chi tiết (làm thêm trong lượt này)
- [~] Cột + lọc + hàng loạt — CỘT xong; LỌC + HÀNG LOẠT còn chặn, xem mục trên

**Status:** DONE_WITH_CONCERNS
**Concerns:** 2/3 phần của Todo #5 (lọc thư mục + hành động hàng loạt) chưa làm
vì đụng file ngoài phạm vi sở hữu (`outgoing-documents-tab.tsx`, đang có agent
khác sửa) và hạ tầng thiếu (`shared/data-table` chưa có row-selection). Đã ghi
rõ giải pháp kỹ thuật cụ thể để phase 08 hoặc lượt sau làm tiếp nhanh.
