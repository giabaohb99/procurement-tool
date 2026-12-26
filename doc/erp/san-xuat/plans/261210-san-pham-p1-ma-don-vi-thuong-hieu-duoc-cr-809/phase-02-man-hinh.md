# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 10/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Thuộc [kế hoạch P1](plan.md).

## 1. P1 không có màn mới

Chủ dự án giao phần Sản phẩm chỉ làm backend và cơ sở dữ liệu; màn của phần Sản phẩm là P9. P1 **không thêm màn, không thêm
mục menu, không cần bản phác**. Màn Sản phẩm, Đơn vị tính, Nhà cung cấp đang có (giao diện cũ và frontend-v2) chạy như cũ: dữ
liệu trả về chỉ thêm trường (E3), schema ghi chỉ thêm trường tùy chọn.

Thay đổi người dùng có thể thấy mà không do màn mới gây ra: mục 4 của [plan.md](plan.md).

## 2. Phần E7 ở frontend-v2

Mục tiêu (mặc định của câu chờ chốt 1 ở plan.md mục 7): nhà máy riêng (`is_internal`) không hiện ở **ô chọn** nhà cung cấp khi
lập đơn mua hàng và khi lập YCTT trắng; danh sách nhà cung cấp và ô **lọc** của các màn danh sách vẫn thấy đủ. Backend không lọc
mặc định (giao diện cũ đã đóng băng dùng chung đường này).

| Tệp | Sửa |
|---|---|
| `frontend-v2/src/modules/production/types/supplier.ts` | Thêm `is_processor?: boolean`, `is_internal?: boolean` vào kiểu `Supplier` |
| `frontend-v2/src/modules/procurement/pages/purchase-order-detail-page.tsx` | `useSuppliers({ page_size: 1000, is_active: true, is_internal: false }, ...)` (khoảng dòng 253) |
| `frontend-v2/src/modules/finance/pages/payment-request-detail-page.tsx` | Như trên ở ô chọn của YCTT trắng (khoảng dòng 346) |
| `frontend-v2/src/shared/constants/statuses.ts` | Sinh lại bằng `gen_status_ts.py`, không sửa tay |

Không sửa: `purchase-order-list-page.tsx`, `payable-list-page.tsx` (ô lọc), `ref-filter-options.ts`, `payable-filter-fields.ts`,
các màn `frontend/`. Nếu chủ dự án chọn ẩn rộng hơn ở câu 1, thêm cùng tham số ở: `purchase-request-process-card.tsx` (khoảng dòng
403, 682), `purchase-request-choose-card.tsx` (96), `survey-request-process-card.tsx` (566), `survey-detail-page.tsx` (173), ô chọn
nhà cung cấp của `packaging-quote-dialog.tsx`.

Kiểm khi làm:

1. Ô chọn nhà cung cấp ở đơn mua hàng vẫn hiện tên nhà cung cấp **đang gắn** trên đơn cũ nếu nhà cung cấp đó không có trong
   danh sách (đọc thẳng `PurchaseOrderInfoCard`; nếu nó tra tên từ danh sách thì thêm dòng đang chọn vào danh sách truyền xuống).
   Lúc gộp chưa có nhà cung cấp nào bật cờ nên không ai thấy khác.
2. `npm run typecheck`, `npm run lint` cả cây 0 lỗi; `npx vitest run src/modules/procurement src/modules/finance
   src/modules/production` xanh (bài nào giả lập `useSuppliers` với tham số cố định thì sửa cùng commit).

## 3. Màn và ô chọn để sau (ghi để phần sau nhận)

| Cần | Chỗ | Hạn |
|---|---|---|
| Ô chọn mã của Kho v2 truyền `item_role__in` (mọi mã có quản tồn) | `frontend-v2/src/modules/inventory/api/inventory-catalog-api.ts` (`listProducts`, khoảng dòng 50) | Khi Kho K1 làm ô chọn, hoặc trước P7 |
| Ô tham chiếu Sản phẩm của Hồ sơ truyền tham số để thấy mọi loại như hiện nay | `frontend-v2/src/modules/dossier/types/dossier-reference-sources.ts` (khóa `product`, khoảng dòng 64 đến 70) | **Trước P7** (khi nạp khoảng 11.800 mã hàng loại 4). Đã làm ở duoc-CR-915 |
| Màn Tồn kho v1 nạp 2.000 mã để tra tên: mã loại 3 đến 5 sẽ mất tên | `frontend/src/pages/Inventory.tsx` (khoảng dòng 103), giao diện đóng băng: chỉ sửa lỗi | Trước P7; sửa nhỏ một tham số hoặc chấp nhận vì tồn kho cũ không có mã hàng |
| Hộp đổi trạng thái gọi `POST /api/products/{id}/status`, bắt ghi chú khi xấu hơn | Màn Sản phẩm của Sản xuất | Đã làm: trạng thái sử dụng ở duoc-CR-881, thiết kế ở duoc-CR-915 |
| Danh mục Thương hiệu hàng hóa (`/api/product-brands`) | `/production/product-brands` | Đã làm ở duoc-CR-915 |
| Năm cột mới của Đơn vị tính (nhóm, ký hiệu, hệ số, gốc, số nguyên) | Màn Đơn vị tính v2 | Đã làm ở duoc-CR-915, trừ ô ký hiệu |
| Hai cờ nơi gia công, nhà máy riêng trên màn Nhà cung cấp | Màn Nhà cung cấp v2 | Đã làm: nơi gia công ở bao-CR-818, nhà máy nội bộ ở duoc-CR-915 |
