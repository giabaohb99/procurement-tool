# Phase 03 — Giao diện v2: phiếu tạm ứng và hai mẫu in

Ưu tiên P1 · chờ · khoảng 25 phút agent · Phụ thuộc: phase 01 · Song song với 02, 04, 05 · [Tổng quan](plan.md)

## Màn hình

**Danh sách** `/finance/advance-requests`, mục menu *Đề nghị tạm ứng* trong Tài chính, gác `advance_request.read`.
Cột: mã, ngày, ĐMH, công ty, người nhận, tổng, đã cấn trừ, đã hoàn, còn lại, trạng thái, người lập. Lọc theo trạng thái, công ty, người nhận, ĐMH, khoảng ngày, còn lại > 0. Sắp xếp tại máy chủ; có Xuất Excel. Bộ lọc *còn lại > 0* là danh sách theo dõi hoàn ứng, không cần báo cáo riêng.

**Chi tiết** `/finance/advance-requests/:id` và `/new?po=<id>`
- Đầu phiếu: ĐMH, công ty (chỉ xem), người nhận, hình thức, trưởng bộ phận, ghi chú.
- Bảng dòng dùng `LinesTable`: loại công nợ, loại chi phí, dòng hàng (hoặc *Cả đơn*), bên nhận tiền, diễn giải, số chứng từ, ngày, số tiền. Tiền hàng mặc định NCC của đơn.
- Tệp đính kèm dùng lại `DocumentAttachmentsCard`.
- Thẻ *Tình hình cấn trừ*: đang giữ bởi YCTT nào và ai lập, đã trừ, đã hoàn, còn lại; nút *Ghi nhận hoàn ứng* (nối API ở phase 02, ẩn cho tới khi có).
- Cảnh báo nếu ĐMH đã có YCTT trả trước, tránh ghi một khoản tiền hai nơi.
- Nút theo trạng thái và quyền; trả lại và bỏ ghi nhận thanh toán bắt buộc lý do.

**Lối vào từ ĐMH** (nút *Tạo đề nghị tạm ứng*) làm ở phase 04 vì tệp ĐMH thuộc phase đó.

## Mẫu in `/print/advance-request/:id`

Một trang, nút chuyển *Nội bộ* / *Thuế*, theo cách `payment-request-print-page.tsx` đang làm.

| Khối | Nội bộ | Thuế |
|---|---|---|
| Người đề nghị, chức vụ, bộ phận, trưởng phòng | In đủ | Để trống điền tay (đúng luật *Mẫu thuế* của YCTT) |
| Tiêu đề, mã, ngày, công ty, ĐMH | In | In |
| Bảng chi phí, cộng, bằng chữ | In | In |
| Hình thức thanh toán, tài khoản người nhận | In; không có quyền xem thì *kế toán tự điền* | Như bên trái |
| Ô ký, hồ sơ đính kèm (tên tệp) | In | In |

Số hiệu biểu mẫu để trống cho tới khi có mẫu của công ty (câu 4); không tự đặt.

## Tệp

- Tạo trong `modules/finance/`: `api/advance-request-api.ts`, `hooks/use-advance-requests.ts`, `types/advance-request.ts`, `config/advance-request-filter-fields.ts`, `pages/advance-request-{list,detail,print}-page.tsx`, `components/advance-request-{status-badge,lines-table,settlement-card,refund-dialog}.tsx`, bài kiểm đặt cạnh.
- Sửa: `finance/routes.tsx`, `app-routes.ts`, `query-keys.ts`, `app-router.tsx`, `print-route-access.ts`, `permission-message.ts`, `audit-log-filter-fields.ts`, `audit-log-entity-meta.ts`. `/finance` đã có trong `V2_PREFIXES`, chỉ kiểm lại.

## Các bước

1. Chốt kiểu dữ liệu theo API phase 01; trường của phase 02 khai tùy chọn.
2. Danh sách, chi tiết, hành động, bản in.
3. Chặn bấm đúp bằng `useRef`; nút trong `<form>` khai `type="button"`; ô chỉ xem dùng `ReadOnlyValue`.

## Bài kiểm

Nút theo từng trạng thái và quyền; tổng tiền; dòng thiếu bên nhận; bấm đúp chỉ gửi một lần; mẫu Thuế để trống đúng bốn trường; bank bị ẩn hiện *kế toán tự điền*; menu và route theo quyền.
Cổng: typecheck 0, lint 0 lỗi, vitest `src/modules/finance`, `src/app/router`, `src/shared/constants`, `src/shared/notifications`.

## Xong khi

Lập, duyệt, ghi nhận thanh toán và in được cả hai mẫu trên trình duyệt ở 1440 và 390 px.

## Rủi ro và quay lui

Mẫu in khác mẫu công ty đang dùng (khả năng cao, ảnh hưởng vừa): tách nội dung in thành component riêng để thay nhanh. Quay lui: bỏ mục menu và route, dữ liệu không đổi.
