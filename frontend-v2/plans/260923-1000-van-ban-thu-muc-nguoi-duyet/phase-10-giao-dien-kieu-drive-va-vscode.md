# Phase 10 — Làm lại giao diện: nội dung kiểu Google Drive · cây kiểu VS Code · phân quyền chọn nhiều

**Ưu tiên:** cao · **Trạng thái:** ☐ · **Phụ thuộc:** 05, 06, 07 (đã xong) · **CR:** duoc-CR-476 (bổ sung)

Yêu cầu đại ca 23/09/2026 tối: *«UI làm như gg drive, cây thư mục như của vscode, phân quyền cho chọn nhiều chứ không từng đợt»*.

## A. Cây thư mục kiểu VS Code Explorer (khung trái)
- Hàng **thấp, dày** (24px), chữ 13px, chevron `ChevronRight` xoay 90° khi mở, icon `Folder`/`FolderOpen` (`Building2` cho thư mục pháp nhân, `FolderLock` khi riêng tư).
- **Đường gióng thụt lề** (indent guide) dọc cho từng cấp; gióng của nhánh đang chọn đậm hơn.
- Tiêu đề khung kiểu VS Code: `THƯ MỤC` chữ hoa nhỏ + nút icon khi rê chuột: *Thư mục mới* · *Thu gọn tất cả* · *Làm mới*. Ô lọc nhỏ ngay dưới (gõ là lọc, giữ tổ tiên, tô phần khớp).
- Rê chuột lên dòng → hiện nút `+` (thư mục con) và `⋯` ở mép phải; số văn bản mờ nhỏ bên phải.
- **Đổi tên tại chỗ**: F2 hoặc bấm đúp tên → ô nhập ngay trong dòng; Enter lưu, Esc hủy, mất focus = lưu.
- Tạo thư mục mới: dòng nhập **tạm** xuất hiện ngay dưới cha (như VS Code «New Folder»), không mở hộp thoại.
- Phân biệt *đang chọn* (nền đậm) với *đang focus bàn phím* (viền).
- Kéo thả: thả **vào** (tô nền) / **giữa** (vạch kẻ) như đã có; **nhận thả văn bản/thư mục kéo từ khung phải** (xem hợp đồng kéo thả dưới).
- Khung trái **kéo giãn được** bề ngang (tay nắm ở mép, 200–480px, nhớ `localStorage`); gập hẳn bằng nút.
- `shared/tree` giữ **generic** — mọi thứ trên là tùy chọn qua props; màn tệp (phase 09) hưởng luôn giao diện mới.

## B. Khung nội dung kiểu Google Drive (khung phải)
- **Thanh trên:** breadcrumb (bấm được, dài thì gập giữa thành `…` mở menu) · ô «Tìm trong thư mục» (kèm công tắc *Tìm cả nội dung*, *Gồm thư mục con*) · nút **`+ Mới`** (menu: *Thư mục mới* · *Văn bản mới tại đây* · *Văn bản từ tệp có sẵn* → màn tạo với `folder_id`) · chuyển **Lưới / Danh sách** (nhớ `localStorage`) · sắp xếp (Tên · Ngày sửa · Loại, tăng/giảm) · nút `ⓘ` bật/tắt khung chi tiết.
- **Hai khối** như Drive: *Thư mục* (thẻ ngang: icon + tên + số văn bản) rồi *Văn bản*.
  - Lưới: thẻ văn bản có dải màu/icon theo loại, tiêu đề 2 dòng, số hiệu, huy hiệu trạng thái, ngày sửa; kết quả tìm toàn văn hiện đoạn trích.
  - Danh sách: dùng `DataTable` (Tên · Số hiệu · Loại · Trạng thái · Ngày sửa · Người soạn).
- **Chọn như Drive:** bấm = chọn một; Ctrl/⌘ + bấm = thêm/bớt; Shift + bấm = chọn dải; ô tick hiện khi rê chuột; bấm đúp = mở (thư mục → vào thư mục; văn bản → chi tiết). Esc bỏ chọn; Ctrl/⌘ + A chọn hết trang.
- Có chọn → thanh trên đổi thành **thanh thao tác**: «n mục đã chọn» · *Thêm vào thư mục…* · *Chuyển tới…* · *Gỡ khỏi thư mục này* · *Chi tiết* · `✕`. Kết quả vẫn «đã chuyển n · bị từ chối m».
- **Menu chuột phải** trên từng mục: Mở · Đổi tên (thư mục) · Chuyển tới… · Phân quyền (thư mục) · Xem chi tiết · Xóa — ẩn theo `my_level` / quyền văn bản.
- **Khung chi tiết** bên phải (như Drive): thư mục → đường dẫn, số văn bản, mức quyền của tôi, tóm tắt «Ai có quyền» + nút *Quản lý quyền*; văn bản → số hiệu, loại, trạng thái, các thư mục chứa nó, người soạn, nút *Mở*.
- **Kéo thả:** kéo thẻ văn bản/thư mục thả lên thẻ thư mục hoặc nút cây bên trái = chuyển/thêm vào (kéo nhiều khi đang chọn nhiều).
- Trạng thái rỗng kiểu Drive: icon lớn mờ + câu + nút hành động; vẫn phân biệt *thư mục trống* / *không khớp tìm kiếm* / *không có văn bản bạn xem được*.
- Màn hẹp: cây vào `Sheet`, lưới 2 cột, khung chi tiết thành `Sheet` đáy.

**Hợp đồng kéo thả giữa hai khung** (A và B cùng tuân): `dataTransfer` kiểu `application/x-doc-folder-items`, giá trị JSON `{ "documentIds": number[], "folderIds": number[], "sourceFolderId": number | null }`. Thả lên thư mục đích: văn bản → gọi *thêm vào thư mục* (giữ Alt/Option = *chuyển*, tức gỡ khỏi `sourceFolderId`); thư mục → đổi cha. Hằng số + hàm đọc/ghi đặt ở `modules/document/helpers/folder-drag-payload.ts` (bên B tạo, có test).

## C. Phân quyền kiểu hộp «Chia sẻ» của Drive — chọn nhiều một lần
- Một ô **chọn nhiều** (chip) trộn đủ 4 loại đối tượng: Người · Phòng ban · Pháp nhân · Vai trò (gõ để tìm, có nhãn loại trên chip), dán được nhiều.
- Cạnh ô: chọn **mức** (Xem · Đóng góp · Quản lý) + **Cho / Cấm** + (mở rộng) hiệu lực từ–đến + lý do → một nút **«Cấp quyền»** cấp cho **cả danh sách** trong một lần.
- Dưới: danh sách **«Người có quyền»**: mỗi dòng đổi mức ngay tại chỗ (menu thả), nút gỡ; dòng **kế thừa** mờ, ghi «Kế thừa từ ‹thư mục›», không sửa được tại đây (có link tới thư mục gốc của quyền).
- Khối **«Quyền chung»** như Drive: *Mọi người trong pháp nhân*: Riêng tư / Xem / Đóng góp (`default_access`).
- Câu nhắc giữ nguyên: *quyền thư mục không cho đọc văn bản*.

**Backend:** `POST /api/doc-folders/{id}/access/bulk` `{subjects:[{subject_kind, subject_id}], level, effect, valid_from, valid_to, reason}` — một giao dịch; đối tượng đã có quyền đang hiệu lực → cập nhật mức thay vì tạo trùng; trần 200 đối tượng/lần; trả `{created, updated, skipped:[{subject, reason}]}`; ghi audit từng dòng; quyền Quản lý như đường đơn lẻ. `PATCH /api/doc-folders/{id}/access/{access_id}` `{level}` để đổi mức tại chỗ. Test: trùng lặp, trần, không đủ quyền, chủ thể không tồn tại, cấm + cho cùng lúc.

## Phân chia
- **Agent A (cây + khung trang):** `src/shared/tree/*`, `components/folder-tree-*`, `pages/document-folder-page.tsx` (bố cục 2–3 khung, kéo giãn, Sheet màn hẹp), dùng helper kéo thả của B.
- **Agent B (nội dung + chia sẻ + backend bulk):** `components/folder-contents-*` / `folder-documents-*` / `folder-child-cards` / `folder-bulk-actions` / mới `folder-grid-*`, `folder-details-panel`, `folder-item-context-menu`, `helpers/folder-drag-payload.ts`, `hooks/use-item-selection.ts`, `components/folder-access-*` (+ `folder-share-dialog`), `api/document-folder-api.ts`, `hooks/use-document-folder-access.ts`, backend `doc_catalog/folder_access_*`.

## Todo
- [ ] A: cây VS Code + khung trang kéo giãn + nhận thả
- [ ] B: helper kéo thả + chọn kiểu Drive + lưới/danh sách + thanh thao tác + menu chuột phải + khung chi tiết
- [ ] B: hộp chia sẻ chọn nhiều + API bulk/PATCH + test
- [ ] Ba cổng frontend + pytest
- [ ] Bấm tay trên trình duyệt (Chrome DevTools)
