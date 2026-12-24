# Phase 04 — Giao diện v2: cấn trừ tạm ứng trên YCTT

Ưu tiên P1 · chờ · khoảng 25 phút agent · Phụ thuộc: phase 02 · Song song với 03, 05 · [Tổng quan](plan.md)

## Hộp tạo YCTT từ ĐMH

Sửa `purchase-order-payment-dialog.tsx`. Giữ ba tab công nợ; thêm:

1. Ô lọc *Dòng hàng*: một, nhiều hoặc tất cả. Chọn dòng hàng là tick các khoản công nợ của dòng đó.
2. Khối *Tạm ứng đã chi*: mã PĐNTU, chi phí, bên nhận, số tạm ứng, còn lại, ô *Trừ lần này* (mặc định theo gợi ý, sửa giảm được). Dòng đang bị giữ hiện mã YCTT.
3. Tổng kết:

```
Nợ đã chọn                    10.800.000
Trừ tạm ứng                   -4.000.000
Trừ tiền trả trước ở NCC               0
Công ty chi thêm               6.800.000
```

Khi dư: *Công ty chi thêm 0* và *Còn phải hoàn lại công ty 1.200.000 — ghi nhận ở phiếu PDNTU00012*.
Thứ tự: trừ tạm ứng trước (gắn đúng đơn), rồi mới tới tiền treo cấp NCC trên phần nợ còn lại.
4. Bỏ trừ hoặc trừ thấp hơn mức gợi ý thì hiện ô lý do.
5. Máy chủ báo 409: tải lại gợi ý, giữ các ô đang chọn, không tự gửi lại.

Màn tạo YCTT từ Công nợ (`/finance/payment-requests/new?payables=`) dùng chung khối này.

## Chi tiết và bản in YCTT

- Bảng dòng thêm cột *Trừ tạm ứng*; thẻ tổng hiện tổng trước trừ, trừ tạm ứng, còn chi; liên kết sang PĐNTU.
- Nháp sửa được phần trừ. Phiếu 0 đồng: nút *Ghi nhận đã chi* đổi thành *Hoàn tất cấn trừ*, cùng API.
- Bản in 002/BM/PKT khi có tạm ứng: bảng đề nghị in tổng trước trừ tạm ứng; bảng *Đã tạm ứng/thanh toán* điền mã, ngày, diễn giải, số đề nghị, số trừ; *Còn lại phải thanh toán* và *Bằng chữ* theo số chi thêm. Khi chi thêm bằng 0 và tạm ứng còn dư thì tick *Phải hoàn lại cho Công ty*, in số còn dư.
- YCTT không có tạm ứng: bản in giữ nguyên.

## Màn ĐMH

Thêm nút *Tạo đề nghị tạm ứng* và thẻ danh sách PĐNTU của đơn (mã, người nhận, tổng, còn lại, trạng thái), gác `advance_request`.

## Tệp

- Tạo: `finance/components/advance-offset-panel.tsx`, `finance/utils/advance-offset-totals.ts`, `finance/hooks/use-advance-offsets.ts`, `procurement/components/purchase-order-advance-requests-card.tsx`, bài kiểm.
- Sửa: `purchase-order-payment-dialog.tsx`, `purchase-order-detail-page.tsx`, `use-purchase-order-payment.ts`, `payment-request-{detail,print,list}-page.tsx`, `payment-request-lines-table.tsx`, `payment-request-refresh-dialog.tsx`, `finance/types/payment-request.ts`.

Không sửa tệp nào của phase 03. Liên kết sang PĐNTU dùng hằng đường dẫn và kiểu dữ liệu do phase 03 tạo: chạy song song thì phase 03 đẩy hai tệp đó trước. Các tệp trang đã dài hơn 1.000 dòng: phần mới nằm ở component riêng.

## Bài kiểm

Hàm tổng: thiếu, đủ, dư, nhiều phiếu, kèm tiền treo, tạm ứng sửa giảm, số lẻ. Hộp: bỏ tick công nợ thì bỏ phần trừ; 409 tải lại; không quyền đọc vẫn tạo được YCTT và hiện câu lỗi máy chủ nếu còn tạm ứng. Bản in: ba trường hợp và phiếu không tạm ứng.
Cổng: typecheck, lint, vitest `src/modules/finance` và `src/modules/procurement`.

## Xong khi

Ba ví dụ ở phase 02 chạy đủ trên trình duyệt, số ở hộp tạo, chi tiết, bản in và công nợ trùng nhau.

## Rủi ro và quay lui

Người dùng nhầm tạm ứng với tiền treo (khả năng vừa, ảnh hưởng cao): hai khối tách riêng, ghi rõ *nhân sự đang giữ* và *nhà cung cấp đang giữ*. Quay lui: ẩn khối, không gửi `advances`; phải ghi lý do khi gửi duyệt nếu luật 9 còn bật.
