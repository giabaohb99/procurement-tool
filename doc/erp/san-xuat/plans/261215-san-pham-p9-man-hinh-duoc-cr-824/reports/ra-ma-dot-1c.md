# Rà mã độc lập duoc-CR-824 đợt 1c (màn Tên pháp lý, tab Giấy sắp hết hạn, tab Pháp lý trên mã)

Phạm vi: 24 tệp mới + 8 tệp sửa trong `frontend-v2/src` (production, shared/constants), 11 tệp test, doc phase-03, change-log, nhật ký. Backend không đổi.
Không ghi giá trị dữ liệu thật vào báo cáo này.

## Kết quả chạy

- `tsc --noEmit`: chỉ còn 1 lỗi cũ ở `procurement/components/packaging-bom-import-button.tsx` (tệp CHƯA theo dõi, không thuộc 1c; đừng `git add` nó cùng 1c).
- `eslint src/modules/production src/shared`: 0 lỗi, 1 cảnh báo cũ (`data-table-pagination.tsx`).
- `vitest` production + shared/crud + data-table + app + core/authorization + shared/constants: 139 tệp, 1184 xanh, 1 expected fail (có sẵn).
- pytest `..._expiring_cr819` + `..._ten_phap_ly_api_cr824`: 5 xanh.
- `git diff --name-only`: KHÔNG có `processor-documents-page.tsx`, `processor-api.ts`, không có `statuses.ts` (không viết tay danh sách trạng thái; `LEGAL_*` import từ bộ sinh).
- Tệp đều dưới 200 dòng (lớn nhất `types/legal.ts` 228 dòng, toàn khai kiểu: chấp nhận được). Không emoji, không ngoặc kép góc, tên kebab-case.

## CHẶN

Không có.

## NÊN SỬA

1. **Gia hạn không buộc có ngày hiệu lực hoặc "Vô hạn".** `utils/legal-document-form.ts:62-70` (`validateDocumentForm`) cho lưu giấy mới không ngày; hộp gia hạn (`legal-document-renew-dialog.tsx:31-41`) gửi `replaces_id` nên giấy CŨ bị ngưng ngay, giấy mới ở tình trạng "Thiếu ngày". Hồ sơ mất cảnh báo hạn mà không ai hay. Sửa: ở chế độ gia hạn, thiếu `valid_to` và không bật Vô hạn thì chặn bằng câu tiếng Việt (hoặc `confirm` rõ), kèm bài kiểm.
2. **Gia hạn gác bằng `legal_name.create` nhưng có tác dụng GHI lên giấy cũ.** `legal-document-table.tsx:44` hiện "Gia hạn" khi `canCreate`; backend `document_controller.py` cũng chỉ đòi `create` rồi `document_service.create_document` đặt `old.is_active = False`. Người chỉ có `create` (không `write`) ngưng được giấy bất kỳ của hồ sơ qua gia hạn, trong khi nút Ngưng thường đòi `write`. Backend không đổi ở 1c nên chỉ ghi nhận; hỏi chủ BE (CR-812) có chủ ý không, nếu không thì BE đòi thêm `write` khi có `replaces_id` và FE gác `canCreate && canWrite`. Cùng lúc ở bước 2 hộp dùng `canManage={can('legal_name','write')}` nên người chỉ có `create` gia hạn xong không tải nổi bản quét.
3. **Năm hộp dùng `max-h-[90vh] overflow-y-auto` lên `DialogContent`**, trái lời dặn ở `shared/ui/dialog.tsx:73-77` (hai khung cuộn lồng nhau, từng làm chết con lăn ở hộp Quản lý dự án): `legal-document-form-dialog.tsx:57`, `legal-document-renew-dialog.tsx:48`, `legal-parties-dialog.tsx:~51`, `legal-scopes-dialog.tsx:~55`, `legal-product-link-dialog.tsx:~48`. Ở 390px hộp Gia hạn cao hơn màn, nút Lưu nằm cuối vùng cuộn. Sửa: bỏ hai lớp đó (overlay đã cuộn), ghim `DialogFooter` bằng `sticky bottom-0 bg-background pt-2` (đứng trong `Content` là `relative`, sticky ăn theo overlay). Kiểm bằng emulate 390 (không resize), nhớ nút trợ lý AI (`assistant-widget.tsx`, fixed) không che nút Lưu: chừa `pr-16` như `bom-save-bar.tsx:21` nếu cần.
4. **Không có bài kiểm tầng HTTP cho hợp đồng tham số.** Mọi test mock cả module `../api/legal-api` (`legal-name-list-page.test.tsx:12`, `product-legal-tab.test.tsx:21`...), nên `state` lặp (`state=soon&state=expired` nhờ `paramsSerializer.indexes=null` ở `http-client.ts:22`), `item_role=0,1,2,3,4,5`, thân `PUT /api/products/legal-name` chưa được ghim. Đọc mã thì đúng (backend nhận cả dạng lặp lẫn dấu phẩy), nhưng nên thêm một bài dùng adapter axios giả để ghim URL thật của `listLegalDocumentsExpiring` và `linkProducts`.
5. **Mục việc phase-03 §7 đánh `[x]` "chụp ảnh 1440 + 390 gửi duyệt (quyết 16)"** nhưng `reports/` chưa có ảnh hay ghi nhận duyệt. Hoặc bổ sung ảnh, hoặc bỏ dấu `[x]` và ghi "chờ ảnh" (như 1a, 1b đã làm).

## GỢI Ý

6. **Số trang / cỡ trang không nguyên gõ tay làm 422**: `legal-expiring-table.tsx:51-54` và `legal-name-list-table.tsx` (`Number(...) || 1` nhận 1.5). Thêm `Number.isInteger`. Phần `within`, `state`, `dtype` đã kẹp tốt.
7. **Cột Loại xếp theo mã số, hiện nhãn** (`legal-name-list-table.tsx`, khóa `category`): luật §8 `chung-dat-ten-va-quy-uoc.md` đòi xếp theo giá trị đang hiện. Nếu thứ tự mã không trùng thứ tự nhãn thì lệch; hoặc đưa vào `code_rank_sql`, hoặc tắt `sortable` cho cột này.
8. **Báo lỗi có thể hiện đôi**: `http-client.ts:92` đã `toast.error` cho mọi POST/PATCH/PUT/DELETE lỗi (trừ `_silent`), các hộp lại `toast.error(extractErrorMessage(error))` nữa. Cùng kiểu với 1b nên là nếp chung của nhánh; chỉ cần mở một lỗi thật trên dev xem sonner có gộp không, nếu hiện đôi thì sửa cả cụm sau (không riêng 1c).
9. **Xóa tên rồi `navigate`**: `legal-name-detail-page.tsx:75-77`, `refresh()` làm mới `allLegal` nên trang đang mở gọi lại `GET /legal-names/{id}` của tên vừa xóa (404, im vì là GET) trước khi đổi trang. Vô hại; nếu muốn sạch thì `navigate` trước rồi mới invalidate, hoặc `removeQueries` cho khóa chi tiết.
10. `?tab=` lạ ở trang tên (`useUrlParamState('tab')`) làm không tab nào hiện nội dung; kẹp về `records`.
11. Bảng Giấy sắp hết hạn: câu rỗng cố định ("Không có giấy ... với bộ lọc này"); chấp nhận được vì mặc định máy chủ đã là "cần chú ý". Nếu muốn đủ yêu cầu "rỗng vì lọc vs chưa có" thì tách khi `states/doc_type/within` khác mặc định.
12. Ô công ty trong thẻ hồ sơ khi người xem thiếu `company.read` hiện `#id` (`legal-record-card.tsx`): lộ id nội bộ, không nhạy cảm; có thể thay bằng "Đã chọn (không đủ quyền xem tên)".

## Điểm đã soi và ĐẠT

- **Quyền**: mục menu `legal_name` gác cả `/production/legal-names` và `/:id` (`routes.tsx`), `routes.test.ts` ghim gõ thẳng URL thiếu `read` bị chặn, chỉ `create/write/export` không thay `read`. Nút Thêm tên/Sửa/Ngưng/Xóa/Gia hạn theo `create/write/delete`; Xuất Excel theo `export` và chỉ hiện ở tab tên. Tab Pháp lý trên mã dùng `permission: legal_name.read` (khung CRUD đã bỏ tab cả khi gõ `?tab=legal`). Nút đổi `legal_status` gác `legal_name.write`, khớp `status_controller.py:59`. Hạng mục thiếu quyền không gọi API: thương hiệu/mã cần `product.read`, công ty cần `company.read` (`use-legal-ref-options.ts`), tab Mã đang gắn cần `product.read`.
- **Tệp quét riêng tư**: `legal_document` nằm trong nhóm riêng tư của `file_registry.py` (không trả `url` kho); FE chỉ dùng `DocumentAttachmentsCard` nên không có liên kết thẳng tới kho, xem/tải qua `/api/attachments/{id}`. Loại tệp và 50 MB do BACKEND kiểm (`file_registry.py:99`, `_DOC | _IMG`), không chỉ giao diện. Toast không chứa số giấy; số giấy chỉ nằm trong hộp xác nhận trên màn.
- **Nhầm dữ liệu**: Gia hạn một giao dịch phía BE (khóa giấy cũ, cùng hồ sơ, đang dùng, rồi ngưng); bước 2 hỏng/đóng hộp thì giấy mới vẫn đã lưu, giấy cũ đã ngưng, dòng giấy mới có nút Bản quét để tải sau (đúng như hộp nói). Gia hạn hai lần hay bấm đúp: `useSingleFlight` + nút khóa khi `isPending`, lần hai máy chủ trả 400 "đã ngưng dùng" hiện nguyên văn. Ngày dùng `DatePicker` chuẩn (chuỗi `yyyy-mm-dd`, không qua `new Date`), kẹp 1950-2100, hết hạn trước bắt đầu bị chặn cả hai phía. Sửa giấy gửi `null` tường minh khi xóa ngày / bật Vô hạn (`legal-document-patch.ts`, có test). Ô trống khác 0 (không có ô số trong 1c). Đổi `legal_status` đẩy nguyên câu lỗi backend, chỉ gửi `legal_status` + `note`. Bỏ tên gửi `legal_name_id: null`. Enter không lưu ở mọi hộp.
- **B11**: hàm riêng `listLegalDocumentsExpiring`, không đụng `processor-api.ts`; tham số chỉ `within_days` (1-3650), `state` (4 giá trị, lọc giá trị lạ), `doc_type`, `only_in_business`, `page`, `size` (kẹp 200); đổi lọc ghi một lượt URL kèm bỏ `epage` (về trang 1); khóa URL riêng (`epage/esize/dtype/within/states/allbiz`) không đè tab tên. Tab chỉ dựng khi được chọn nên không gọi thừa.
- **Hiệu năng**: chi tiết tên một lượt gọi (cả giấy); nút Bản quét không gọi API cho tới khi bấm (không N+1); danh mục công ty dùng chung một khóa cache cho mọi thẻ hồ sơ; kiểm pháp lý của mã một lượt khi mở tab; 5 truy vấn danh mục `staleTime` 5 phút. Mốc 0,4 giây / 200 giấy do tác giả đo ở bản chạy thật; tôi không đo lại.
- **Nợ BE-3, `scan_count`, cột thương hiệu, `invoice_in_company_name`**: ghi rõ ở phase-03 và nhật ký; giao diện KHÔNG giả lọc phía client (lọc chỉ `q/category/is_active`, gửi cho máy chủ), nút Bản quét luôn hiện, không có cột thương hiệu. Câu mô tả trên màn không hứa lọc theo bên/phạm vi.
- **Bài kiểm**: dữ liệu giả (`legal-test-fixtures.ts` mang tên "thử", mã `PL-T`), không dữ liệu thật; không tệp tạm của 1c trong cây (các tệp chưa theo dõi khác là của việc khác).
- **Màn của anh Bảo**: không trùng việc (đây là góc theo tên/giấy, của anh là theo nơi gia công); `refresh` làm mới cả `legalExpiring()` nên hai màn không lệch; link chéo bằng `?doc=&#record-` hoạt động một chiều.

## Câu hỏi còn mở

- Mục NÊN SỬA 2 có chủ ý của BE không (gia hạn đòi `create` nhưng ngưng giấy cũ)?
- Bước 2 của Gia hạn cho người chỉ có `create` thấy ngăn tệp không tải được: chấp nhận hay đổi quyền?

**Status:** DONE_WITH_CONCERNS
**Summary:** Không có điểm chặn; 5 điểm nên sửa (gia hạn không buộc ngày, quyền gia hạn mượn `create`, 5 hộp cuộn lồng nhau và nút Lưu không ghim ở 390, thiếu bài HTTP, ảnh duyệt chưa có), 7 gợi ý.
**Concerns/Blockers:** Chưa đo lại tốc độ và chưa xem 390px bằng mắt (chỉ đọc mã); lỗi tsc còn lại thuộc tệp ngoài 1c.
