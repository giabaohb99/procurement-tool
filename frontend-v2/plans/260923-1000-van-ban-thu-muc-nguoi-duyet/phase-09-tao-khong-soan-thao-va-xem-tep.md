# Phase 09 — «Tạo, không soạn thảo» + màn xem tệp đính kèm có cây tệp

**Ưu tiên:** cao · **Trạng thái:** ☐ · **Phụ thuộc:** không bắt buộc (dùng `shared/tree` của phase 05; làm trước 05 thì phase này dựng `shared/tree`)

## Bối cảnh
- `pages/document-create-page.tsx` — bước cuối chỉ có **một** nút «Tạo và soạn thảo» (:470-477); `createDocument` (:310) lưu → `sendQueued` (tải tệp lên) → `navigate(documentDetail(id))` (:327)
- `pages/document-detail-page.tsx` — tab `compose · info · versions · links · approval`, mặc định `compose` (`useUrlParamState('tab','compose')` :116)
- `components/document-attachment-list.tsx` — tệp treo vào **PHIÊN BẢN** (`entity='document_version'`), tải/xem đi đường riêng tư
- `components/attachment-viewer-dialog.tsx` (208 dòng) — xem trong trang qua `GET /api/attachments/{id}/view` (kiểm quyền + hạn xem), ảnh `<img>`, PDF `<iframe>`, Word → HTML (`viewAsHtml`), **watermark** tên người xem + giờ + số hiệu văn bản
- `helpers/inline-viewable.ts` — `isImage`, `isPdf`, `viewAsHtml`, `canPreviewInline`

## Yêu cầu
**Màn tạo — hai nút ở bước cuối**
- «Tạo và soạn thảo» (giữ nguyên, vào tab Soạn thảo).
- **«Tạo, không soạn thảo»** — cho văn bản chỉ gồm tệp có sẵn (bản scan, văn bản đến, hợp đồng đã ký). Lưu + tải tệp xong thì mở thẳng **tab Tệp** của văn bản.
- Chọn nút này mà chưa đính kèm tệp nào → hỏi xác nhận *«Văn bản chưa có tệp nào và cũng không soạn thảo — vẫn tạo?»* (không cấm: có văn bản chỉ lưu bản giấy).
- Không dùng mẫu nội dung khi tạo theo nút này (không gửi `content_html` của mẫu).

**Màn chi tiết — tab mới «Tệp»** (`?tab=files`)
- **0 tệp:** trạng thái rỗng + nút tải tệp lên (khi có quyền sửa).
- **1 tệp:** mở **thẳng khung xem** tệp đó, chiếm cả bề rộng; không bày danh sách.
- **Nhiều tệp:** hiện **danh sách tệp** (tên · loại · dung lượng · phiên bản · người tải · ngày; bấm dòng để xem, nút tải về). Bấm một tệp → **màn xem chi tiết**:
  - **Trái:** khung xem tệp (dùng chung ruột của `attachment-viewer-dialog`, giữ watermark + kiểm hạn xem).
  - **Phải:** **cây tệp** — nhóm theo phiên bản (*Bản 2.0 · đang dùng* › tệp…; *Bản 1.0* › tệp…), tệp đang xem tô đậm; bấm tệp khác là đổi khung xem không rời trang; ↑↓ chuyển tệp. Chỉ có một phiên bản thì cây phẳng (không có nút cha thừa).
  - Thanh trên: tên tệp · «Tệp n/N» · nút trước/sau · tải về · «Về danh sách».
  - Trạng thái trên URL: `?tab=files&file=<linkId>` — dán link là mở đúng tệp; Back quay về danh sách.
- Tệp không xem được trong trang (zip, dwg…) → khung xem hiện câu giải thích + nút tải về, cây vẫn dùng bình thường.
- Hết hạn xem tệp (`attachment_view_until`) → khung xem báo hạn, không lộ nội dung (backend đã chặn, giao diện nói thành lời).
- **Tab mặc định khi mở văn bản:** văn bản **không có nội dung soạn thảo** (bản hiện tại `content_html` rỗng) **và có tệp** → mở tab Tệp thay vì trang giấy trắng. Suy ra từ dữ liệu, **không thêm cột** — văn bản cũ tạo theo kiểu chỉ-tệp cũng hưởng.
- Màn hẹp: cây tệp thành `Sheet` mở bằng nút «Danh sách tệp».

**TẠM TẮT hạn xem tệp** (đại ca chốt 23/09/2026: *«tạm thời tắt, cho xem thoải mái»*)
- Thêm công tắc ở màn **Cấu hình hệ thống**: `doc_attachment_view_window_enabled` (bool, **mặc định TẮT**), nhóm Văn bản — cùng khuôn `pr_options_enabled` (`core/app_settings.py` + `setting/service.py`, đổi có hiệu lực ngay, không deploy).
- **Một chỗ chặn duy nhất:** `attachment_window.view_window_expired()` trả `False` khi công tắc tắt → `block_if_expired` (đường `/view` + `/download` ở `attachment/controller.py:612`) và mọi chỗ khác tự mở theo. Không rải `if` ra nhiều nơi.
- **Không xóa dữ liệu:** cột `attachment_view_until` và ngày đã khai giữ nguyên; bật lại là hạn cũ có hiệu lực ngay.
- Giao diện: công tắc tắt → **ẩn** ô «Xem tệp đính kèm tới ngày» (`document-extra-info-fields.tsx:285`) và không hiện câu báo hết hạn ở khung xem. Không ẩn thì người khai tưởng mình đang khóa được tệp.
- Bài kiểm: tắt → quá hạn vẫn xem/tải được; bật → quá hạn trả 403 như cũ; đổi công tắc có hiệu lực không cần khởi động lại.
- Kịch bản 6 bên dưới đổi thành: *tắt công tắc → tệp quá hạn vẫn xem được; bật → bị chặn*.

## Kiến trúc
- Backend: **không đổi** nếu API danh sách đính kèm đã lọc được theo nhiều phiên bản; nếu không, thêm `GET /api/documents/{id}/attachments` trả tệp của **mọi phiên bản** kèm `version_label`, `is_current_version` (một truy vấn, qua `ensure_can(read)` của văn bản). Và serializer văn bản trả thêm `has_content` (bool) để chọn tab mặc định không phải tải cả `content_html`.
- Frontend (`modules/document/`):
  - Tách ruột xem từ `attachment-viewer-dialog.tsx` → `components/attachment-viewer-pane.tsx`; hộp thoại cũ gọi lại pane (DRY, không chép logic watermark/blob).
  - `components/document-files-tab.tsx` — rẽ 0 / 1 / nhiều tệp.
  - `components/document-file-list.tsx` — bảng danh sách (`DataTable`).
  - `components/document-file-viewer-layout.tsx` — khung xem trái + cây phải.
  - `components/document-file-tree.tsx` — dùng `shared/tree/tree-view`.
  - `helpers/group-files-by-version.ts` (hàm thuần: gom theo phiên bản, 1 phiên bản → phẳng, sắp bản mới trước) + `helpers/pick-default-document-tab.ts` (hàm thuần).
  - `hooks/use-document-files.ts`.
  - Màn tạo: thêm nút thứ hai; `createDocument(values, { compose: boolean })` → điều hướng `documentDetail(id)` + `?tab=files` hoặc `compose`.

## Tệp
- Tạo: `attachment-viewer-pane.tsx`, `document-files-tab.tsx`, `document-file-list.tsx`, `document-file-viewer-layout.tsx`, `document-file-tree.tsx`, `hooks/use-document-files.ts`, `helpers/group-files-by-version.ts` (+ test), `helpers/pick-default-document-tab.ts` (+ test), `document-files-tab.test.tsx`
- Sửa: `attachment-viewer-dialog.tsx`, `document-create-page.tsx`, `document-detail-page.tsx`, `shared/constants/app-routes.ts` (helper `documentFiles(id, linkId?)`), `query-keys.ts`; backend `document/serializer.py` (+ đường API nếu cần)

## Các bước
1. Tách `attachment-viewer-pane` khỏi hộp thoại; hộp thoại cũ vẫn chạy y như trước.
2. Hàm thuần + test (0/1/nhiều tệp, 1 phiên bản, nhiều phiên bản, tệp trùng tên, tab mặc định).
3. (Nếu cần) API tệp theo văn bản + `has_content`.
4. Tab «Tệp»: danh sách → xem chi tiết + cây, URL state, trước/sau, bàn phím.
5. Nút «Tạo, không soạn thảo» + xác nhận khi 0 tệp + chọn tab mặc định.
6. Màn hẹp (`emulate`), bấm tay.

## Todo
- [ ] Công tắc tạm tắt hạn xem tệp (mặc định tắt) + ẩn ô ngày + test
- [ ] Tách khung xem dùng chung
- [ ] Hàm thuần + test
- [ ] API tệp theo văn bản / `has_content` (nếu thiếu)
- [ ] Tab Tệp: danh sách + xem + cây
- [ ] Nút «Tạo, không soạn thảo»
- [ ] Tab mặc định theo nội dung
- [ ] Màn hẹp + bấm tay

## Kịch bản kiểm (bấm tay, ghi vào phase 08)
1. Tạo văn bản, đính **1 PDF**, bấm «Tạo, không soạn thảo» → mở thẳng khung xem PDF, có watermark.
2. Tạo văn bản đính **3 tệp** (PDF, ảnh, docx) → danh sách 3 dòng → bấm ảnh → khung xem ảnh + cây bên phải 3 tệp, ảnh tô đậm → bấm docx trong cây → đổi khung xem, URL đổi `file=` → Back về danh sách.
3. Tạo không tệp → hộp xác nhận → tạo xong tab Tệp rỗng có nút tải lên.
4. Mở lại văn bản ở (1) từ màn danh sách → vào thẳng tab Tệp, không phải trang giấy trắng.
5. Văn bản có phiên bản 2.0 thêm tệp → cây chia hai nhóm *Bản 2.0 · đang dùng* / *Bản 1.0*.
6. Văn bản có «xem tệp tới ngày» là hôm qua: công tắc **tắt** (mặc định) → xem/tải bình thường, ô ngày bị ẩn; **bật** công tắc → khung xem báo hết hạn, không hiện nội dung.
7. Tài khoản không có quyền đọc văn bản dán link `?tab=files&file=…` → không thấy tệp.
8. Bấm đúp «Tạo, không soạn thảo» → chỉ ra **một** văn bản (bẫy CR-317).

## Rủi ro
- `attachment-viewer-dialog` đang được dùng chỗ khác → tách pane phải giữ nguyên hành vi; chạy test cũ của thư mục.
- Tải blob nhiều tệp liên tiếp khi bấm nhanh trong cây → pane `key` theo tệp + thu hồi `blob:` URL khi rời (đã có sẵn trong dialog, giữ nguyên).

## Thấy một phần tệp
Rẽ 0 / 1 / nhiều theo số tệp **xem được**, không theo tổng. Tệp trả 403 khi mở (quyền đổi giữa chừng, hoặc sau này có quyền theo từng tệp) → khung xem hiện «Bạn không có quyền xem tệp này», cây đánh dấu biểu tượng khóa, trước/sau bỏ qua, các tệp khác xem bình thường. Luật chung ở phase 04 §«Thấy một phần».

## Bảo mật
- Chỉ xem qua `/api/attachments/{id}/view` (kiểm quyền + hạn xem), không dùng `url` thẳng của kho.
- Watermark giữ nguyên ở mọi chỗ xem.
