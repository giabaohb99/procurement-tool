# Rà mã giao diện: thương hiệu, thẻ kho, tồn bị giấu (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: ba commit frontend-v2 phân hệ Kho trên `erp-v2`.

| Commit | Người làm | Nội dung |
|---|---|---|
| `fd08dbef8` | Agent 5 | Hộp xác nhận gạch cột *Thay đổi* khi tồn bị giấu; thẻ nhận hàng đổi chữ thương hiệu trống; bổ sung bài kiểm |
| `a632196e6` | Agent 4 | Màn 7 (thẻ kho) đọc `is_reversal`, cột *Lý do* in nghiêng xám, có `reverses_doc_id` thì thành link phiếu gốc |
| `2ddb395cb` | Agent 5 | Bỏ chữ *Dùng chung* theo luật thương hiệu mới (L3); hằng chung `utils/stock-brand.ts` |

Tài liệu đã đối chiếu: `phase-01-chia-viec-va-api.md` (L3, L8), `reports/ra-ma-giao-dien-thu-kho-vong-2.md` mục 4,
`tai-lieu-ky-thuat/api.md`, `frontend-v2/.claude/rules/*.md`, `.claude/rules/chung-dat-ten-va-quy-uoc.md`. Đối chiếu thêm mã
máy chủ: `stock/item_detail.py`, `stock/doc_service.py`, `stock/receipt_brand.py`, `stock/stock_matrix.py`,
`stock/report_controller.py`, `stock/report_service.py`, `goods_receipt/receiving_service.py`, `receiving_serializer.py`.

## 1. Kết luận

| Commit | Kết luận |
|---|---|
| `fd08dbef8` | **ĐƯỢC NHẬN** (còn lỗi nhỏ 3.1, 3.2) |
| `a632196e6` | **ĐƯỢC NHẬN** (còn lỗi nhỏ 3.3) |
| `2ddb395cb` | **TRẢ LẠI**: một lỗi chặn (mục 2.1), sửa nhỏ, kèm sửa một bài kiểm |

## 2. Lỗi chặn

### 2.1. Phiếu nhập đã xác nhận có `brand_id` null ghi *Theo mã (chưa có thì DEGO)* (`2ddb395cb`)

- Chỗ: `components/stock-doc-line-fields.tsx:177-179` (`lineBrandLabel` trả `RECEIPT_BRAND_HINT` cho MỌI phiếu nhập có
  `brand_id` null), dùng ở chế độ chỉ xem `stock-doc-line-fields.tsx:264` và thẻ màn hẹp `stock-doc-lines-table.tsx:213`.
- Vì sao sai: câu gợi ý nghĩa là *máy chủ sẽ điền khi lưu*. Với phiếu đã xác nhận thì không còn lần lưu nào: dòng tồn đã ghi
  vào thương hiệu trống. Phiếu nhập lập trước luật L3 (`70c8dca1c`, chiều 14/12) đều để trống (*Dùng chung* cũ), nên trên prod
  mọi phiếu nhập cũ không chọn thương hiệu sẽ ghi gợi ý DEGO, trong khi màn tồn của chính hàng đó ghi *Chưa có thương hiệu*.
  Người xem đọc phiếu sẽ hiểu hàng đã vào DEGO.
- Kịch bản (đã xem trên localhost:8083, chỉ xem): mở `/inventory/docs/20098` (PN20098, *Đã xác nhận*, dòng mã id 1 không có
  thương hiệu, `brand_id` null trong DB) thì cột Thương hiệu ghi *Theo mã (chưa có thì DEGO)*. Dữ liệu local còn PN20066 cùng
  loại.
- Bài kiểm đang giữ hành vi sai: `stock-doc-line-fields.test.tsx:151` *receipt read-only with no brand yet: the same hint*.
- Hướng sửa gợi ý: chỉ ghi gợi ý khi dòng đang sửa được (`layout.receipt && editable`, tức phiếu nháp người có quyền sửa);
  chỉ xem thì ghi `NO_BRAND_LABEL`. Thẻ màn hẹp cần cùng điều kiện (truyền `editable` vào `StockDocLineCard`). Sửa bài kiểm
  dòng 151 thành ca phiếu nhập chỉ xem ghi *Chưa có thương hiệu*.

## 3. Lỗi nhỏ

### 3.1. `fd08dbef8`: cột *Thay đổi* chỉ gạch khi hai cột tồn null

`stock-confirm-dialog.tsx:81` tính `change` = null khi `before` hoặc `after` null, còn lại `toNumber(leg.qty_change) ?? 0`.
Khi máy chủ làm phần che theo bản rà vòng 2 mục 4.1 (che `qty_change` của dòng đếm), nếu chỉ `qty_change` null mà hai cột tồn
còn số thì cột vẫn ghi *0*. Nên coi `qty_change` null cũng là giấu (bỏ `?? 0`). Hiện máy chủ chưa che nên chưa xảy ra.

### 3.2. `fd08dbef8`: tên tệp bài kiểm

`components/stock-doc-hidden-stock.test.tsx` không nằm cạnh tệp cùng tên (luật `naming.md`: bài kiểm cạnh tệp nó kiểm). Hai ca
thẻ màn hẹp nên vào `stock-doc-lines-table.test.tsx`, ca tiêu đề hộp vào `stock-doc-line-dialog.test.tsx` (nếu chưa có thì
tạo). Nội dung bài kiểm tốt: kiểm đúng chữ *—*, câu di chuột, không tô đỏ, có ca đối chứng có số.

### 3.3. `a632196e6`: tên hàm danh từ

`pages/stock-item-page.tsx` hàm mới `reasonCell` là danh từ; luật *hàm là động từ* → `renderReasonCell`.

### 3.4. `2ddb395cb`: tên hàm danh từ

`lineBrandLabel` (xuất ra, `stock-doc-line-fields.tsx:177`) là danh từ → `formatLineBrand` hoặc `getLineBrandLabel`.
`formatBrandName` đạt.

### 3.5. `2ddb395cb`: chú thích mồ côi và chú thích còn chữ cũ

- `components/site-stock-panel.tsx:75`: dòng `/** Thương hiệu trống là hàng dùng chung (tệp 05 mục 4.2). */` còn lại sau khi xóa
  `brandText`, nay đứng trước `DASH` nên gắn nhầm vào hằng đó. Xóa.
- Chú thích còn *hàng dùng chung* cho `brand_id=0`: `site-stock-panel.tsx:63`, `utils/stock-matrix.ts:13` và `:102`,
  `utils/stock-report-params.ts:102` và `:127`, `api/stock-matrix-api.ts:26`. Không hiện ra màn, nên đổi cho khớp luật mới.

### 3.6. `2ddb395cb`: bài kiểm ô thương hiệu phiếu nhập không kiểm điều tên bài nói

`stock-doc-line-fields.test.tsx:144` *still lets the user pick another brand*: `brands` trong ngữ cảnh là mảng rỗng, không mở ô
chọn, không chọn gì. `queryByText('Dùng chung')` trên ô Radix đang đóng luôn đạt (mục chọn chưa vẽ ra), nên câu kiểm *không còn
mục Dùng chung* là rỗng. Nên truyền một thương hiệu, mở ô, kiểm danh sách mục và kiểm `update` nhận `{ brand_id: null }` khi chọn
mục gợi ý. Đã xem tay trên localhost: danh sách mục là *Theo mã (chưa có thì DEGO)*, DEGO, ABA, BAMBOO, DR XANH, IDA; không còn
*Dùng chung*.

Chưa có bài nào giữ việc phiếu nhập để trống gửi `brand_id: null`. Đọc mã thì đúng (mục 4), nên thêm một ca ở
`utils/stock-doc-form.test.ts` cho chắc.

### 3.7. `2ddb395cb`: hai màn tồn còn để trống chữ thương hiệu

Commit ghi *các màn tồn dùng hằng chung*, nhưng `pages/total-stock-page.tsx:378` và `pages/stock-lookup-page.tsx:293` vẫn ghi
`r.brand_name ?? ''` (dòng không thương hiệu để trống), khác màn kho (`site-stock-panel`) ghi *Chưa có thương hiệu*. Nên dùng
`formatBrandName` cho đồng bộ.

### 3.8. Có từ trước, nay lệch luật L3 (ghi nhận, không tính cho commit)

- `stock-doc-line-fields.tsx:243`: chọn mã ở dòng phiếu nhập điền `product.brand_id ?? line.brand_id`. Đổi từ mã A (có thương
  hiệu) sang mã B (không có) thì dòng giữ thương hiệu của A, gợi ý *Theo mã* không hiện, máy chủ không tự điền. Với phiếu nhập
  nên điền `product.brand_id ?? null`.
- Ô *Thương hiệu nhận* của phiếu chuyển: mục trống ghi *Chưa có thương hiệu* nhưng chọn nó đặt `to_brand_id` null, nghĩa là
  *giữ thương hiệu nguồn* (`effective = to_brand_id ?? brand_id`). Không chuyển sang thương hiệu trống được; chữ mục dễ hiểu nhầm.

## 4. Các điểm đã soát và đạt

| Điểm | Kết quả |
|---|---|
| Hộp xác nhận, cột *Thay đổi* (`fd08dbef8`) | `formatStockQty(null)` ghi *—*, có câu di chuột, không tô cam; bài kiểm kiểm cả chữ và `title` |
| Bài kiểm thẻ màn hẹp, tiêu đề hộp sửa dòng | Kiểm thật: chữ *Tồn trước —, tồn sau —*, `title`, không `text-destructive`, ca đối chứng có số không có `title`; hộp dòng kiểm đúng ba chỗ mang câu và không có chữ *thiếu* |
| Đổi ô công ty xóa câu lỗi gán | Bài mới gây 400, thấy `alert`, đổi ô công ty thì `alert` mất |
| Làm mới `receivingAll` sau khi gán | Bài theo dõi `invalidateQueries` với đúng `queryKeys.inventory.receivingAll()` |
| L8 thẻ kho (`a632196e6`) | Máy chủ `item_detail.py:141-158` gửi `reason` *Hủy phiếu <số>* và `is_reversal`; chưa gửi `reverses_doc_id`. Thiếu trường (undefined / null / 0) thì ra `<span>` xám nghiêng, không link vỡ; `is_reversal` thiếu thì chữ thường. Cột *Số phiếu* vẫn mở phiếu hủy. Bảng không có bấm dòng nên link trong ô không đụng hành vi khác. Xem trên localhost `/inventory/items/THI0002`: PX20085 *Hủy phiếu PX20079*, PC20087 *Hủy phiếu PC20064* in nghiêng xám, số phiếu mở `/inventory/docs/20085`, `/20087` |
| Phiếu nhập để trống gửi `brand_id` null | Ô chọn đổi mục `none` thành `null`; `buildDocPayload` gửi `brand_id: line.brand_id` (`utils/stock-doc-form.ts:345`); id thương hiệu thật luôn dương; điền sẵn từ đường dẫn (`readId`) bỏ `0`. Không gửi `0` hay chuỗi rỗng. Máy chủ (`doc_service.py:141`) trả 400 nếu nhận `0`, nên gửi null là bắt buộc và đúng |
| Sửa phiếu cũ có `brand_id` null | Nạp vào giữ null (`stock-doc-form.ts:183`), giao diện không tự đổi; lần lưu sau máy chủ điền theo L3 (đúng luật, không phải giao diện đổi ngầm) |
| Ô lọc thương hiệu id 0 | Giao diện gửi `brand_id=0`; máy chủ hiểu 0 là dòng tồn `brand_id` null ở `stock_matrix.py:317-320`, `report_controller.py:96`, `report_service.py:180`; màn nhận hàng lấy cả danh sách từ máy chủ (`receiving_service.py:269`, `:345`). Chữ *Chưa có thương hiệu* ở ô lọc tồn khớp nghĩa *dòng tồn không thương hiệu* |
| Phiếu xuất / chuyển / điều chỉnh | `brand_id` null ghi *Chưa có thương hiệu*; máy chủ chỉ điền thương hiệu cho phiếu nhập, nên chữ đúng |
| Định danh, chuỗi | Định danh tiếng Anh; chuỗi và chú thích tiếng Việt; không emoji, không ký tự ngoặc kép góc trong cả ba diff |

## 5. Chữ *Dùng chung* còn lại

Hiện ra màn (về thương hiệu):

- `components/internal-move-dialog.tsx:54`: đã biết, giao Agent 3.
- Máy chủ còn gửi chữ cũ, đã biết, giao Agent 2: `stock/report_controller.py:140`, `stock/report_service.py:194`,
  `goods_receipt/receiving_serializer.py:137`. Lưu ý chỗ thứ ba: máy chủ gửi `brand_name` *Dùng chung* (không trống) nên chữ
  dự phòng `RECEIPT_NO_BRAND_LABEL` ở thẻ nhận hàng chưa bao giờ hiện cho tới khi máy chủ sửa. Docstring
  `stock/receipt_brand.py:5` và `receiving_controller.py:28`, `:50` cũng còn chữ cũ.

Không phải thương hiệu, ngoài phạm vi: `production/components/bom-detail-panel.tsx:55`, `bom-version-table.tsx:19` (nơi làm
định mức). Còn lại là chú thích (mục 3.5) và dữ liệu giả trong bài kiểm (`receipt-record-dialog.test.tsx:57`,
`receiving-detail-page.test.tsx:101`, `utils/receipt-form.test.ts:51`, mô phỏng máy chủ hiện tại).

## 6. Kết quả cổng

Chạy trên cây chung (HEAD `6dd5cb2e1`, có cả ba commit) trong container `erp`:

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` | 0 lỗi |
| `npm run lint` | 0 lỗi, 30 cảnh báo cũ; `eslint src/modules/inventory src/modules/production` không cảnh báo nào |
| `npx vitest run src/modules/inventory src/modules/production` | 84 tệp, 809 bài đạt (394 giây); `site-form-dialog` không hết giờ lượt này nên không chạy riêng |

Không để lại `tsconfig.tsbuildinfo`. Xem trên localhost:8083 chỉ mở trang và mở ô chọn rồi đóng, không lưu gì.
