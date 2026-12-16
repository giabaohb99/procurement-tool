# Phase 06 — Chọn thư mục khi tạo văn bản + lọc ở màn Văn bản

**Ưu tiên:** cao · **Trạng thái:** ✅ · **Phụ thuộc:** 03, 04 (dùng `shared/tree` của 05 — làm song song thì phase này sở hữu `folder-picker.tsx`)

## Bối cảnh
- `components/document-main-info-fields.tsx:272` — ô «Vào sổ» (đặt ô thư mục ngay dưới)
- `schemas/document-record-schema.ts`, `helpers/document-form-defaults.ts`
- `pages/document-create-page.tsx`, `pages/document-detail-page.tsx`, `hooks/use-document-autosave.ts`
- `components/document-type-form.tsx` (thêm thư mục mặc định của loại)
- `config/document-list-filter-fields.ts`, `components/outgoing-document-columns.tsx`

## Yêu cầu
- **Màn tạo, bước 1 — ô «Lưu vào thư mục»** (chọn **nhiều**):
  - Popover có ô tìm: không gõ thì hiện cây, gõ thì danh sách phẳng kèm đường dẫn (`/api/doc-folders/search`). Chỉ liệt kê thư mục mức ≥ Đóng góp, đang dùng, **thuộc pháp nhân của văn bản**.
  - Đã chọn hiện thành chip đường dẫn; chip đầu là **thư mục chính** (bấm ngôi sao để đổi).
  - Giá trị đầu: `?folder_id=` trên URL > thư mục mặc định của loại văn bản > để trống.
  - **Để trống thì nói thành câu**: *«Không chọn → văn bản sẽ vào thư mục ‹Tên pháp nhân›»* (hoặc tên thư mục mặc định của loại) — đừng để người dùng tưởng văn bản mất tích.
  - Đổi loại văn bản khi người dùng chưa tự chọn → đổi theo mặc định mới; đã tự chọn thì giữ nguyên.
  - Đổi pháp nhân → gỡ các thư mục khác pháp nhân + câu báo.
  - Nút nhỏ «Tạo thư mục mới» khi có quyền.
- **Thiết lập loại văn bản:** ô «Thư mục mặc định» (một thư mục; để trống = thư mục pháp nhân).
- **Màn chi tiết:** thẻ «Thư mục» liệt kê các thư mục (đường dẫn bấm được → trang thư mục), nút «Sửa thư mục» khi có quyền sửa văn bản. Đổi thư mục **không** bị khóa theo trạng thái văn bản (đã ban hành vẫn sắp xếp lại được) — đi đường `PUT /api/documents/{id}/folders`, không đi `update` thường.
- **Màn Văn bản:** cột «Thư mục» (thư mục chính + «+n»), bộ lọc nâng cao «Thư mục» (chọn cây + «gồm thư mục con»), hành động hàng loạt «Thêm vào thư mục…».

## Kiến trúc
- `components/folder-picker.tsx` (dùng `shared/tree/tree-view` chế độ chọn) + `folder-chip-list.tsx`.
- Schema form: `folder_ids: number[]`, `primary_folder_id: number | null`.
- `helpers/default-folder-hint.ts` — hàm thuần dựng câu «sẽ vào thư mục …» (có test).
- Autosave: đảm bảo không gửi `folder_ids` cũ đè lên thay đổi làm ở chỗ khác → chỉ gửi khi trường này bẩn (dirty).

## Tệp
- Tạo: `components/folder-picker.tsx` (+ test), `folder-chip-list.tsx`, `components/document-folders-card.tsx`, `helpers/default-folder-hint.ts` (+ test)
- Sửa: `document-main-info-fields.tsx`, `document-record-schema.ts`, `document-form-defaults.ts`, `document-create-page.tsx`, `document-detail-page.tsx`, `use-document-autosave.ts`, `document-type-form.tsx` + schema/type, `document-list-filter-fields.ts`, `outgoing-document-columns.tsx`, `types/document-record.ts`

## Các bước
1. `folder-picker` + chip + câu mặc định.
2. Gắn vào màn tạo (URL, mặc định theo loại, đổi pháp nhân).
3. Ô mặc định ở thiết lập loại văn bản.
4. Thẻ thư mục ở chi tiết.
5. Cột + lọc + hàng loạt ở danh sách.
6. typecheck · lint · `vitest run src/modules/document src/shared/tree`.

## Todo
- [x] `folder-picker` + test
- [x] Màn tạo
- [x] Thư mục mặc định của loại
- [x] Thẻ thư mục ở chi tiết
- [x] Cột + lọc + hàng loạt (cột + lọc + hàng loạt xong 23/09 tối — xem cập nhật dưới)

### Cập nhật 23/09/2026 (tối) — lọc + hàng loạt (2/3 phần còn treo trước đó)
Báo cáo trước để lại 2 việc do đụng file ngoài phạm vi sở hữu (`outgoing-documents-tab.tsx`, lúc
đó phase 07 đang sửa song song) — nay cả hai đã xong, phase 07 đã rảnh file:
- **Bộ lọc «Thư mục»**: `components/document-folder-filter-select.tsx` (popover chọn MỘT thư mục,
  tái dùng `FolderPickerResults`, KHÔNG lọc theo `my_level` như `folder-picker.tsx` — thấy thư mục
  trong bộ lọc không mở quyền đọc văn bản, danh sách vẫn lọc bằng quyền văn bản riêng) +
  `components/folder-filter-control.tsx` (gộp ô chọn + công tắc «Gồm thư mục con» thành MỘT phần
  tử, cùng khuôn `typeSelect`/`fullTextSwitch`). Sentinel «tất cả» = `-1` (`FOLDER_FILTER_ALL`),
  KHÔNG dùng `0` (CR-322 — id thư mục thật luôn > 0, nhưng đừng trưng dụng một giá trị có thể là id
  thật làm mốc). Đi đường Ô RIÊNG (`folder_id`/`folder_sub` trên URL, thêm vào `preserveParams`),
  KHÔNG qua `DOCUMENT_LIST_FILTER_FIELDS`/`ConditionalFilter` — engine đó gắn hậu tố toán tử vào
  tên param (`folder_id__eq=`), backend `_list_query` đọc thẳng tên gốc ngoài whitelist
  `FILTERABLE` (đã ghi rõ trong `document-api.ts`).
- **Hành động hàng loạt «Thêm vào thư mục…»**: `shared/hooks/use-row-selection.ts` (hook chọn
  nhiều dòng, dùng chung) + `shared/data-table/selection-column.tsx` (cột «Chọn» factory, dùng
  chung) — trích ra từ `folder-document-columns.tsx` (đã tồn tại từ phase 05) để KHÔNG chép JSX
  checkbox lần hai. `folder-bulk-actions.tsx` nới `currentFolderId/currentFolderName` (bắt buộc)
  thành `currentFolder?` (tùy chọn) — có giá trị thì đủ ba nút (trang thư mục), bỏ trống thì chỉ
  còn «Thêm vào thư mục…» (màn Văn bản, không có khái niệm "thư mục đang xem").

## Thành công khi
- Tạo văn bản không chọn thư mục → nằm trong thư mục pháp nhân (hoặc mặc định của loại); chọn 2 thư mục → hiện ở cả hai, số đếm mỗi nơi tăng 1, số đếm thư mục cha **chỉ tăng 1**.

## Bảo mật
- Backend kiểm thư mục tồn tại, đúng pháp nhân, mức ≥ Đóng góp; không tin id từ URL.
