# Chạy toàn bộ bài kiểm giao diện (frontend-v2) ngày 25/12/2026

| Mục | Nội dung |
|---|---|
| Ngày | 25/12/2026 |
| Người chạy | Agent 2 |
| Nhánh | erp-v2, đầu b3154aa45 lúc chạy |
| Máy | container `procurement-tool-erp` (Node, thư mục mã gắn từ ổ Windows) |
| CR | bao-CR-810 |

## 1. Con số chính thức

| Cổng | Lệnh | Kết quả |
|---|---|---|
| Kiểu (TypeScript) | `npx tsc --noEmit --incremental false` | 0 lỗi |
| Lint | `npx eslint src --quiet` | 0 lỗi |
| vitest cả bộ | `npx vitest run` | 1229 tệp, 11851 bài: 11833 đạt, 2 đánh dấu sẽ hỏng (expected fail), **16 đỏ ở 11 tệp**. Thời gian 1422 giây |

## 2. Phân loại 16 bài đỏ

Chạy lại riêng 11 tệp đỏ, rồi chạy lại lần nữa với `--testTimeout=60000` để tách lỗi thật khỏi lỗi hết giờ.

Kết quả: chạy riêng 11 tệp còn 14 bài đỏ ở 7 tệp; chạy với thời hạn 60 giây chỉ còn **9 bài đỏ ở 3 tệp** (mục 2.2). Các bài còn lại là hết giờ.

### 2.1 Hết giờ do máy chậm (không phải lỗi mã)

Chạy riêng từng tệp thì đạt. Khi chạy cả bộ, máy bận nên bài vượt mức 5 giây mặc định. Các tệp có bài đỏ vì hết giờ:

| Tệp | Bài |
|---|---|
| procurement: danh sách đề nghị thanh toán | bấm đúp |
| inventory: tra tồn, hàng hủy | stock-lookup-scrap |
| report: tab dòng YCMH | sắp xếp |
| production: bom-editor | G4 |
| production: hai trang in bao bì | mỗi trang một bài |
| report: report-access-dialog | ô 501 ký tự |
| report: report-catalog-hr | nạp trang đợt 4 |
| report: report-catalog | every loader resolves |

Ba bài chỉ nạp trang (`report-catalog-hr` đợt 4 và khóa 30, `report-catalog` "every loader resolves") vẫn hết giờ khi máy lạnh dù chạy riêng. Đã cho ba bài này thời hạn riêng 120 giây, vì chúng chỉ nạp mã trang, không chờ gì khác.

### 2.2 Lỗi thật: 9 bài ở 3 tệp, đã sửa

| Tệp | Bài | Nguyên nhân | Cách sửa |
|---|---|---|---|
| `src/modules/hr/components/employee-work-history-form-dialog.test.tsx` | M6, dòng CHÍNH khác hiệu lực muộn hơn | Bài dùng ngày cố định `2026-12-01` làm "ngày muộn hơn hôm nay". Từ tháng 12/2026 ngày đó không còn muộn hơn, nên hộp hỏi lại hiện ra | Tính ngày theo lúc chạy: hôm nay cộng 30 ngày |
| `src/modules/production/pages/attribute-template-page.test.tsx` | 7 bài (không tìm thấy *Nắp PET*, *Tên mẫu*, *Thêm mẫu*) | Hai trang nạp rời (danh sách, trang mẫu). Lượt biên dịch đầu mất 10 đến 20 giây, bài đầu hết giờ, các bài sau chạy khi trang chưa nạp xong | Nạp trước hai trang trong `beforeAll` (thời hạn 120 giây), không tính vào thời hạn từng bài |
| `src/modules/report/config/report-catalog.test.ts` | khóa quyền trùng mục menu gốc | Từ bao-CR-739, mục *Chi tiết YC mua hàng* ở Thu mua mở cho `report` HOẶC `purchase_request` (khai `entities`, không khai `entity`). Bài chỉ đọc `entity`, nên rơi về khóa của cả phân hệ | Bài đọc cả `entities`: khóa của báo cáo chỉ cần nằm trong danh sách khóa của mục đó |

Mã chạy thật không đổi. Chỉ sửa bài kiểm.

## 3. Kiểm lại sau khi sửa

| Phạm vi | Kết quả |
|---|---|
| Ba tệp lỗi thật, máy lạnh, thời hạn mặc định | 38 bài đạt |
| `src/modules/report/config` (7 tệp) | 55 bài đạt |
| tsc | 0 lỗi |
| eslint các tệp đã sửa | 0 lỗi |

## 4. Ghi chú cho lần chạy sau

- Máy này chạy cả bộ mất khoảng 24 phút. Nên chạy với `--testTimeout=30000` để không lẫn lỗi hết giờ với lỗi thật.
- Bài nào phụ thuộc ngày, đừng dùng ngày cố định. Tính theo ngày chạy.
