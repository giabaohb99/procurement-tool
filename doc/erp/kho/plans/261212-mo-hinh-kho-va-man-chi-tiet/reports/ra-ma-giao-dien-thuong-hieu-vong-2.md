# Rà mã giao diện: thương hiệu dòng phiếu, vòng 2 (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `0a8c02c69` (Agent 5, frontend-v2 phân hệ Kho), sửa theo bản rà vòng 1
`ra-ma-giao-dien-thuong-hieu-the-kho.md` (trả lại `2ddb395cb`, lỗi nhỏ của `fd08dbef8`, `a632196e6`).

## 1. Kết luận

**ĐƯỢC NHẬN.** Lỗi chặn 2.1 của vòng 1 đã đóng ở mọi chỗ hiện thương hiệu của dòng phiếu. Mọi lỗi nhỏ vòng 1 đã sửa đúng. Còn
hai lỗi nhỏ mới (mục 3), không chặn.

## 2. Lỗi chặn

Không có.

### 2.1. Đối chiếu lỗi chặn vòng 1: đã đóng

| Chỗ hiện thương hiệu dòng phiếu | Mã | Kết quả |
|---|---|---|
| Ô bảng, chỉ xem | `stock-doc-line-fields.tsx:275` `formatLineBrand(brands, line.brand_id)` (mặc định `NO_BRAND_LABEL`) | Đạt. Xem trên localhost `/inventory/docs/20098` (PN20098 *Đã xác nhận*, khổ 1440): cột Thương hiệu ghi *Chưa có thương hiệu* |
| Ô bảng, đang sửa | `:268-273` mục trống `getEmptyBrandLabel(layout.receipt, editable)` | Đạt. Màn lập phiếu nhập mới: ô ghi *Theo mã (chưa có thì DEGO)*; phiếu chuyển mới: *Chưa có thương hiệu* |
| Thẻ màn hẹp | `stock-doc-lines-table.tsx:170`, `:214` truyền `getEmptyBrandLabel(receipt, editable)` vào thẻ | Đạt. PN20098 khổ 800: thẻ ghi *THI0002 · Chưa có thương hiệu · Dùng được* |
| Hộp sửa dòng | `stock-doc-line-dialog.tsx:117-128` gọi chung `renderStockDocLineField` với `editable` của trang | Đạt. Mở hộp dòng 1 PN20098: *Thương hiệu: Chưa có thương hiệu* |
| Hộp xác nhận | `stock-confirm-dialog.tsx` không hiện thương hiệu | Không áp dụng |
| Bản in | frontend-v2 không có bản in phiếu kho (chỉ trường `print_note`) | Không áp dụng |

`editable` của bảng và hộp là `canSaveDraft` (`stock-doc-detail-page.tsx:823`, `:863`): phiếu đã xác nhận luôn chỉ xem. Phiếu nháp
người không có quyền sửa xem thấy *Chưa có thương hiệu*: đúng với dữ liệu, vì máy chủ điền thương hiệu mỗi lần lưu phiếu nhập
(`doc_service.py:145-148`, `receipt_brand.resolve_receipt_brand`), nên nháp đã lưu chỉ còn `brand_id` null ở phiếu cũ trước luật L3.

### 2.2. Đối chiếu lỗi nhỏ vòng 1

| Mục vòng 1 | Kết quả |
|---|---|
| 3.1 `qty_change` null ghi 0 | Đạt: `stock-confirm-dialog.tsx:82` bỏ `?? 0`; bài kiểm mới kiểm ô *Thay đổi* ghi *—* kèm câu di chuột khi chỉ `qty_change` null, hai cột tồn còn số |
| 3.2 tên tệp bài kiểm | Đạt: `stock-doc-hidden-stock.test.tsx` không còn; ca thẻ ở `stock-doc-lines-table.test.tsx`, ca tiêu đề hộp ở `stock-doc-line-dialog.test.tsx` (mới), nội dung giữ nguyên |
| 3.3 `reasonCell` | Đạt: `renderReasonCell` (`stock-item-page.tsx:708`, `:875`) |
| 3.4 `lineBrandLabel` | Đạt: `formatLineBrand` (động từ *format*) và `getEmptyBrandLabel` (động từ *get*); không còn chỗ nào gọi tên cũ |
| 3.5 chú thích | Đạt: bỏ chú thích mồ côi ở `site-stock-panel.tsx`; sáu chú thích *hàng dùng chung* đổi thành *hàng chưa có thương hiệu* (`site-stock-panel.tsx:63`, `stock-matrix.ts:13`, `:102`, `stock-report-params.ts:102`, `:127`, `stock-matrix-api.ts:26`). Còn dư một dòng trống, xem 3.1 |
| 3.6 bài kiểm ô thương hiệu | Đạt, xem mục 4 |
| 3.7 hai màn tồn | Đạt: `total-stock-page.tsx:379`, `stock-lookup-page.tsx:294` dùng `formatBrandName` |
| 3.8 đổi mã ở phiếu nhập | Đạt: `stock-doc-line-fields.tsx:254` `product.brand_id ?? (layout.receipt ? null : line.brand_id)` |
| 3.8 mục trống phiếu chuyển | Đạt: hằng `KEEP_SOURCE_BRAND_LABEL` *Giữ thương hiệu nguồn* (`stock-brand.ts:17`); màn lập phiếu chuyển mới ghi đúng chữ này ở ô *Thương hiệu nhận*. Chỉ xem vẫn ghi thương hiệu thực nhận (`formatLineBrand(brands, effective)`), đúng |

## 3. Lỗi nhỏ

### 3.1. Dư một dòng trống ở `site-stock-panel.tsx`

Xóa chú thích mồ côi để lại hai dòng trống liền nhau (`components/site-stock-panel.tsx:74-75`, sau `ENTRY_TRAIL_KINDS`). Lint
không bắt. Xóa một dòng khi sửa tệp này lần tới.

### 3.2. Đổi mã hàng thì thương hiệu chọn tay bị ghi đè (ghi lại hành vi, để chủ dự án cân nhắc)

Hành vi hiện tại khi chọn lại mã ở một dòng đã chọn thương hiệu tay:

| Loại phiếu | Mã mới có thương hiệu | Mã mới chưa có thương hiệu |
|---|---|---|
| Phiếu nhập | Thay bằng thương hiệu của mã mới | Về trống, ô ghi gợi ý *Theo mã (chưa có thì DEGO)* |
| Phiếu xuất / chuyển / điều chỉnh | Thay bằng thương hiệu của mã mới | Giữ thương hiệu đã có trên dòng |

Đánh giá: với phiếu nhập là hợp lý, thương hiệu gắn theo mã (L3); người lập thấy ngay ô đổi chữ, chọn lại được, và thường chọn mã
trước rồi mới chọn thương hiệu. Không đề xuất đổi. Riêng phiếu xuất / chuyển / điều chỉnh (có từ trước, ngoài commit này): giữ
thương hiệu của mã cũ cho mã mới chưa có thương hiệu có thể trỏ tới một dòng tồn không có (ví dụ xuất mã C với thương hiệu ABA
của mã B), máy chủ sẽ báo thiếu hàng lúc xác nhận. Nếu thấy bất tiện thì cho phiếu khác cũng về trống như phiếu nhập; chưa phải lỗi
vì người lập vẫn thấy và sửa được ô.

Bài kiểm có giữ cả hai nhánh: *receipt: switching to a product without brand clears...* và *issue: switching product keeps...*.

## 4. Bài kiểm

| Bài | Kiểm thật? |
|---|---|
| `stock-doc-line-fields.test.tsx` *receipt draft left blank* | Có: truyền hai thương hiệu, bấm mở ô Radix, kiểm đủ danh sách mục `['Theo mã (chưa có thì DEGO)', 'DEGO', 'ABA']` (không còn *Dùng chung* vì danh sách so khớp toàn bộ), bấm ABA và kiểm `update({ brand_id: 4 })` |
| *picking the hint item sends brand_id null* | Có: dòng đang là 1, chọn mục gợi ý, kiểm `update({ brand_id: null })` |
| *confirmed receipt with no brand* | Có: chỉ xem ghi *Chưa có thương hiệu*, không có chữ *Theo mã* hay *DEGO* (ca này thay bài cũ giữ hành vi sai) |
| Đổi mã ở phiếu nhập / phiếu xuất | Có: thay ô chọn mã bằng nút giả chọn mã B `brand_id: null`, kiểm `update` nhận `brand_id` null / 4 |
| Mục trống phiếu chuyển | Có: ô ghi *Giữ thương hiệu nguồn*, mở ô thấy mục cùng chữ |
| `stock-doc-lines-table.test.tsx` thẻ phiếu nhập | Có: cùng dòng không thương hiệu, `editable={false}` ghi *Chưa có thương hiệu ·*, `editable` ghi *Theo mã (chưa có thì DEGO) ·* |
| `stock-doc-form.test.ts` `buildDocPayload` | Có: dòng trống gửi `brand_id` null (không 0, không chuỗi rỗng), dòng có 4 gửi 4 |
| `stock-confirm-dialog.test.tsx` `qty_change` null | Có: ô tồn sau ghi 10, ô *Thay đổi* ghi *—* và có `title` |

Hộp sửa dòng chưa có ca riêng cho thương hiệu chỉ xem, nhưng hộp gọi chung `renderStockDocLineField` đã có bài; đã xem tay trên
localhost, đủ.

## 5. Quy ước

Định danh tiếng Anh, hàm mới là động từ (`formatLineBrand`, `getEmptyBrandLabel`, `renderReasonCell`), hằng `KEEP_SOURCE_BRAND_LABEL`
viết hoa; chuỗi và chú thích tiếng Việt; tên bài kiểm tiếng Anh như tệp xung quanh. Trong diff không có emoji, không có ký tự ngoặc
kép góc. Tài liệu `phase-01-chia-viec-va-api.md` và sổ task `nhat-ky-task.md` có ghi phần sửa, chỉ mô tả việc.

## 6. Kết quả cổng

Chạy trong container `erp` trên cây chung (HEAD lúc chạy `b0b63e6d7`, có `0a8c02c69`; các tệp của commit không đổi sau đó).

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` | 1 lỗi: `site-form-dialog.tsx(264,84)` TS2345, của commit khác (Agent 3), đã biết và đã giao sửa; không tính cho commit này |
| `npm run lint` | 0 lỗi, 30 cảnh báo cũ; `eslint src/modules/inventory` không cảnh báo nào |
| `npx vitest run src/modules/inventory src/modules/production` | 85 tệp, 839 bài đạt (549 giây) |

Không để lại `tsconfig.tsbuildinfo`. Xem trên localhost:8083: mở PN20098 (khổ 800 và 1440, mở hộp dòng rồi đóng), màn lập phiếu
nhập mới và phiếu chuyển mới, chỉ đọc chữ, không lưu gì; khổ màn đã trả về mặc định.
