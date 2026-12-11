# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 11/12/2026 | anh Được (NSU231) | Đã sửa theo rà cổng 2 | duoc-CR-<chưa cấp số> |

Thuộc [kế hoạch P2](plan.md).

## 1. P2 không có màn mới

Chủ dự án giao phần Sản phẩm chỉ làm backend và cơ sở dữ liệu trước; màn là P9. P2 **không thêm màn, không thêm mục menu, không cần bản phác**, không sửa
tệp nào của `frontend-v2/` ngoài `statuses.ts` (sinh tự động, chỉ thêm).

## 2. Việc để P9 nhận (ghi để không sót)

| Cần | Ghi chú |
|---|---|
| Màn quản lý từ điển tính chất, lựa chọn, bộ ô của từng phân loại (có nút chép bộ ô) | Gọi các đường mục 6 của phase-01; người dùng thấy *ô*, không thấy chữ *thuộc tính* |
| Khối ô tính chất trên màn mã: nhập số kèm chọn đơn vị cùng nhóm, ô có / không ba lựa chọn, nút thêm lựa chọn tại chỗ (`product.write`) | Gọi `GET`, `PATCH /api/products/{pid}/attributes` |
| Màn tra vật tư theo tính chất (B02): chọn phân loại trước, ô lọc theo kiểu, xếp theo một tính chất số | Cần thêm một đường mỏng gọi `apply_attribute_filters` |
| Nhật ký của mã hiện hành động *Đổi tính chất của sản phẩm* | Đã ghi ở P2 |
