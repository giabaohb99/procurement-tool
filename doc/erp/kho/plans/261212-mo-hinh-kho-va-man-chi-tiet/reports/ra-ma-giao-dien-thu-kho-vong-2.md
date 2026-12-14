# Rà mã giao diện thủ kho vòng 2: commit 938cc560f và f9503fd8d (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `938cc560f` và `f9503fd8d` (phần `frontend-v2/src/modules/inventory/` và một tệp `production/`), cây chung ở
`7df9154bc`. Merge Sản phẩm trong cây chung không thuộc lượt rà này. Đối chiếu: [ra-ma-giao-dien-thu-kho.md](ra-ma-giao-dien-thu-kho.md) mục 3.2 đến 3.6 và [ra-ma-cum-b-luot-3.md](ra-ma-cum-b-luot-3.md)
mục N1 (giao diện hiện 0 khi `qty_before` / `qty_after` null) cùng ghi chú giao diện cuối mục 8.

## 1. Kết luận

**ĐƯỢC NHẬN** cả hai commit. Không có lỗi chặn. Mọi mục bản rà trước nêu đã làm thật và đúng; còn bốn lỗi nhỏ ở mục 4, trong
đó mục 4.1 là điều kiện phía máy chủ khi làm phần che tồn sổ (C2 lượt 3), cần người làm máy chủ biết trước.

## 2. Lỗi chặn

Không có.

## 3. Soát từng mục của commit 938cc560f

| Mục | Kết quả |
|---|---|
| Đổi tên hàm sang động từ | `buildScopeNotice` (`utils/stock-scope.ts:9`), `formatKeeperPlace` (`utils/site-keepers.ts:12`). Grep `frontend-v2/src`, `frontend-v2/docs`, `doc/` (trừ các bản rà): không còn chỗ nào gọi `scopeNotice` / `keeperPlace`. Đạt |
| Câu lỗi gán tắt khi đổi ô | `components/warehouse-keepers-tab.tsx:106-113`: `pickUser` và `pickCompany` đều xóa `failure`. Bài 409 kiểm câu kho con nguyên văn rồi đổi ô tài khoản thì `role="alert"` mất; bỏ `setFailure('')` ở `pickUser` là bài đỏ. Đạt (ô công ty không có bài, xem 4.3) |
| Một hằng `SILENT` | `api/request-options.ts`. Trước commit có sáu chỗ gọi (`receipts` ở nhận hàng; `preview`, `confirm`, `cancel`, `internal-move` ở phiếu kho; gán thủ kho), sau commit đúng sáu chỗ đó, không thêm không bớt. `apiPost` chuyển nguyên `config` cho axios, axios ghép ra đối tượng mới nên dùng chung một đối tượng không đổi hành vi. Đạt |
| Dời `WarehouseKeeper` | Hai kiểu nằm ở `types/warehouse-site.ts:263-282`, `types/receiving.ts` không còn; bốn tệp nhập theo chỗ mới. Đạt |
| `scope_message` danh sách phiếu kho | `components/stock-doc-table.tsx:403-409` ưu tiên câu máy chủ hơn ba câu bảng rỗng; kiểu `WithScopeMessage<PaginatedResult<StockDoc>>` ở `api/stock-api.ts:23`. Bài mới ở `stock-doc-table.test.tsx`. Đạt |
| `scope_message` màn nhận hàng | `pages/receiving-list-page.tsx:160-166`: `scope_message` trước, `message` cũ sau, rồi câu lọc / chưa có. Bài kiểm có cả hai trường cùng lúc, khẳng định chỉ câu mới hiện. Đạt |
| `scope_message` tab Tồn kho sản phẩm | `production/components/product-stock-tab.tsx`: thêm một dòng nhập và đổi một câu, không đổi luồng quyền / tải / lỗi. Bài cũ của tab giữ nguyên, thêm một bài; `buildScopeNotice` không bị giả lập nên bài kiểm chạy hàm thật. Gọn, không phá bài bên Sản xuất. Đạt |
| Tồn bị giấu ghi dấu gạch | `mapPreviewByLine` (`utils/stock-doc-form.ts`) bỏ `?? 0`, `LineStockView.before` / `after` cho `null`, thiếu chỉ tính khi `after !== null && after < 0`. Bốn chỗ vẽ: ô dòng phiếu (`stock-doc-line-fields.tsx` ca `qty_before` / `qty_after`), thẻ màn hẹp (`stock-doc-lines-table.tsx:225-231`), mô tả hộp sửa dòng (`stock-doc-line-dialog.tsx:158-162`), hộp xác nhận (`stock-confirm-dialog.tsx:79-99`, ô đỏ chỉ khi `after !== null`). Đều ghi *—* kèm câu di chuột *Không có quyền xem tồn kho này*. Đạt |
| Còn chỗ nào đọc `qty_before` / `qty_after` ra 0 hay NaN | Grep `qty_before`, `qty_after`, `.before`, `.after`, `shortage`, `mapPreviewByLine`, `result.lines` ở `src/modules/inventory` và `src/modules/production` (trừ bài kiểm): chỉ còn hai nơi tiêu thụ kết quả xem trước (`mapPreviewByLine` và hộp xác nhận), cả hai đã sửa. Không còn `?? 0` trên hai trường này, không có phép cộng trừ nào trên giá trị null. `available` không có trong hai phân hệ. Riêng `qty_change` vẫn `?? 0`, xem 4.1 |
| Bài kiểm có kiểm thật | Hộp xác nhận: trả `?? 0` lại thì ô ra *0* thay *—*, bài đỏ. Ô dòng phiếu: trả về `formatQuantity` thì ô rỗng, không có câu di chuột, bài đỏ. Hàm ghép: khẳng định `{ before: null, after: null, shortage: 0 }`. Bảng thủ kho vẽ lại sau khi gán: khẳng định chỉ một lần đọc `/api/stock/sites/10/keepers`, đổi sang `invalidateQueries` là bài đỏ. Đạt |
| Đặt tên, chữ | Định danh tiếng Anh, hàm động từ (`buildScopeNotice`, `formatKeeperPlace`, `formatStockQty`, `hidesStock`, `pickUser`, `pickCompany`), hằng `HIDDEN_STOCK_HINT`. Chuỗi và chú thích tiếng Việt. Quét toàn bộ diff hai commit: không emoji, không ngoặc kép góc. Đạt |

## 4. Lỗi nhỏ

### 4.1. Dòng đếm có tồn sổ bị giấu vẫn lộ tồn sổ qua cột *Thay đổi* (điều kiện cho phía máy chủ)

`f9503fd8d` để trống ô chênh lệch của dòng đếm khi tồn sổ bị giấu, nhưng hộp xác nhận vẫn ghi `qty_change` của dòng
(`components/stock-confirm-dialog.tsx:81`, `toNumber(leg.qty_change) ?? 0`). Với dòng đếm, `qty_change` = số đếm trừ tồn sổ, mà số
đếm người xem tự gõ, nên tồn sổ = số đếm trừ *Thay đổi*. Kịch bản: thủ kho không có quyền xem tồn ở kho X, mở phiếu điều chỉnh ở
kho X có dòng đếm, gõ đếm 7, xem trước: cột *Thay đổi* ghi *-3*, suy ra tồn sổ 10.

Hiện máy chủ chưa giấu `book_qty` (C2 lượt 3 chưa làm: `doc_service.py:596` còn tính `is_count_line` bằng `ln.book_qty is not
None`, `_apply_count_mode` luôn điền tồn sổ), nên lỗi chưa xảy ra. Khi làm phần che phía máy chủ cần đủ ba điều:

- `is_count_line` tính TRƯỚC khi che `book_qty`, không thì dòng bị giấu về giao diện thành dòng gõ chênh tay và `hidesBookQty`
  không bao giờ bật;
- che luôn `qty` của dòng đếm đó trong `GET` phiếu (cùng công thức với chênh lệch);
- che `qty_change` của dòng đếm ở `preview` / `confirm` / `_blocked`. Khi đó giao diện phải sửa thêm dòng 81 của hộp xác nhận:
  `?? 0` sẽ ghi *0* cho số bị giấu, nên ghi *—* như hai cột tồn (dùng `formatStockQty`).

### 4.2. Bài kiểm còn thiếu ở hai chỗ vẽ tồn bị giấu

Thẻ màn hẹp (`stock-doc-lines-table.tsx:225-231`) và mô tả hộp sửa dòng (`stock-doc-line-dialog.tsx:158-162`) không có bài nào
cho ca null. Cả hai dùng chung `formatStockQty` đã có bài, nên rủi ro thấp; ghi lại để bổ sung khi đụng tới.

### 4.3. Ô công ty và dọn bộ nhớ màn nhận hàng chưa có bài

Bài 409 chỉ đổi ô tài khoản; `pickCompany` xóa câu lỗi không có bài nào giữ. Mục 3.6 bản rà trước còn một phần chưa phủ: sau khi
gán, `invalidateQueries(receivingAll)` (`hooks/use-site-keepers.ts:24`) không có bài.

### 4.4. Câu di chuột gắn cả dòng khi chỉ một số bị giấu

Thẻ màn hẹp và mô tả hộp sửa dòng gắn `title` cho cả cụm *Tồn trước ..., tồn sau ...* khi một trong hai số null. Máy chủ che theo
kho nên thực tế hai số cùng null; chỉ là ghi chú, không cần sửa.

## 5. Commit f9503fd8d: tồn sổ dòng đếm bị giấu (`hidesBookQty`)

| Điểm | Kết quả |
|---|---|
| Hàm | `utils/stock-doc-form.ts:229-231`: đúng khi dòng đếm, đã lưu (`id !== undefined`) và `book_qty === null`. `StockDocLineDraft.id` là `id?: number`, dòng mới từ `emptyLine` không có `id`, dòng nạp từ máy chủ luôn có (`lineFromDoc`). Tồn sổ 0 không bị coi là giấu. Đúng |
| Cột *Tồn sổ* | `stock-doc-line-fields.tsx:276-284`: dòng bị giấu ghi *—* chữ mờ kèm *Không có quyền xem tồn kho này*; dòng có số ghi số như cũ; đếm mù (`layout.hideBook`) vẫn trống. Đúng |
| Cột chênh lệch | `stock-doc-line-fields.tsx:439`: bị giấu thì để trống, không ra *Lưu để tính* (sẽ sai vì dòng đã lưu) và không ra số. Dòng đếm mới chưa lưu vẫn *Lưu để tính* / *Chưa đếm*. Đúng |
| Chỗ khác lộ tồn sổ trên giao diện | Thẻ màn hẹp và tiêu đề hộp sửa dòng ghi số đếm cho dòng đếm, không ghi `qty`. Biểu mẫu gửi lên chỉ `is_count_line` + `counted_qty`, không gửi `book_qty` / số chênh. Còn hộp xác nhận, xem 4.1 |
| Dòng đã lưu đổi sang dòng đếm chưa lưu lại | Giao diện không có nút đổi một dòng đã lưu thành dòng đếm (ô số đếm chỉ hiện khi `is_count_line`), nên không có ca dòng có `id` mà tồn sổ null vì chưa tính. Máy chủ cũng luôn điền tồn sổ (kể cả 0) khi lưu dòng đếm (`doc_service.py:227-228`), khớp chú thích của hàm |
| Bài kiểm | Hàm: bốn ca (giấu, tồn sổ 0, dòng chưa lưu, dòng không đếm). Ô: ba ca (giấu thì *—* và chênh trống; có số thì ghi *10* và *-3*; dòng mới vẫn *Lưu để tính*). Bỏ `hidesBookQty` ở ca `qty` thì ô ra *Lưu để tính*, bài đỏ. Kiểm thật |
| Đặt tên, chữ | `hidesBookQty` là động từ, tiếng Anh; chú thích và chuỗi tiếng Việt; không emoji, không ngoặc kép góc |

Kết luận phần này: **ĐƯỢC NHẬN**, phụ thuộc phía máy chủ như mục 4.1.

## 6. Kết quả cổng

| Cổng | Lệnh | Kết quả |
|---|---|---|
| Kiểu | `docker compose exec -T erp npm run typecheck` | 0 lỗi |
| Lint | `docker compose exec -T erp npm run lint` | 0 lỗi, 30 cảnh báo, không cảnh báo nào ở `src/modules/inventory` hay `src/modules/production` |
| Bài kiểm | `docker compose exec -T erp npx vitest run src/modules/inventory src/modules/production` | 82 tệp, 797 bài đạt (lần này hộp Thêm kho `site-form-dialog` không hết giờ) |

Ghi chú: lượt chạy đầu bắt đầu 16:19, trước khi `f9503fd8d` vào cây (16:22), nên ra 1 đỏ `hidesBookQty is not a function` (tệp bài
đã đổi, tệp mã đã nạp trước). Chạy lại ba tệp liên quan (47 bài đạt) rồi chạy lại đủ ba cổng trên `7df9154bc`, đầu và cuối lượt
cùng mã: kết quả như bảng trên. Không để lại `tsconfig.tsbuildinfo`, cây không có tệp lạ ngoài `backend/CLAUDE.md` có từ trước.
