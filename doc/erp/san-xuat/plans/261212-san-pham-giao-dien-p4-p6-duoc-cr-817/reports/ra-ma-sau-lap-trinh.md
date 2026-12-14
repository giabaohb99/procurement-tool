# Rà mã sau lập trình CR-817 (đợt 2 và 3)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-817 |

Sáu lỗi do agent rà mã nêu, đã sửa ở frontend-v2, chưa commit.

| # | Lỗi | Cách xử lý | Bài kiểm |
|---|---|---|---|
| 1 | Toast lỗi hiện đôi ở định mức (interceptor toast, màn toast thêm) | `api/bom-api.ts` thêm `_silent` cho activate, setDefault, retire, explode; màn giữ toast riêng | `bom-api.test.ts` (config có `_silent`); `bom-lifecycle-actions.test.tsx` (409 thật qua `httpClient`, đúng 1 toast; bỏ `_silent` thì đỏ) |
| 2 | Mỗi dòng cặp mã dựng 7 mutation, một `useSingleFlight`, một hộp Ngưng | `use-supplier-code-row-handlers.ts` giữ một bộ ở tab, một `once` chung với nút Duyệt, một `stopTarget`; `row-actions` chỉ vẽ menu | tab: một bộ mutation cho 4 dòng; Xóa hai dòng không song song; hộp Ngưng chung gửi đúng dòng |
| 3 | Nút Thêm cặp mã và nạp danh mục không gác quyền | Nút Thêm cần `product.write` + `supplier.read` + `unit.read`; hộp không nạp khi thiếu quyền (đơn vị hiện của cặp vẫn hiện); màn Duyệt ẩn ô lọc nhà cung cấp khi thiếu `supplier.read`; cache 5 phút; page_size 1000 (nhà cung cấp) và 500 (đơn vị) | tab: thiếu một trong hai khóa đọc thì không có nút Thêm |
| 4 | Ô hệ số trống lúc sửa ghi nhầm "tự tính" | Sửa ghi *Để trống: giữ nguyên*, thêm vẫn *tự tính* | `product-supplier-code-form-dialog.test.tsx` |
| 5 | Duyệt lô không hỏi lại | Hơn 1 cặp: hộp *Duyệt N cặp đã chọn?*, Hủy thì không duyệt và giữ tick; một dòng duyệt thẳng | tab và `use-approve-supplier-codes.test.tsx` |
| 6 | Vượt 500 cặp thì `return` im lặng | Toast *Mỗi lần duyệt tối đa 500 cặp*, không gọi API; kiểm đặt trong hook dùng chung | `use-approve-supplier-codes.test.tsx` (501 và đúng 500) |

## Chưa làm được

- Bấm tay ca lỗi vòng đời trên Vite host: chặn mạng bằng `network route --abort` không có tác dụng và ca lỗi thật khó dựng; bài `bom-lifecycle-actions.test.tsx` chạy interceptor thật nên thay thế.
- Ảnh chụp (25 tệp PNG) đã dời ra ngoài repo (`$CLAUDE_JOB_DIR/tmp/cr817-anh`), không commit.

## Dữ liệu thử local

Đã xóa 6 cặp mã và 2 nhà cung cấp ZZ-NCC-A, ZZ-NCC-B. Bản định mức của ZZ-CR817-X, ZZ-CR817-Y (id 1 đến 4) không xóa được, nay đều Hết hiệu lực. Mã giả ZZ-CR817-* (X, Y, NL1, NL2, CHAI, NAP) còn nguyên.
