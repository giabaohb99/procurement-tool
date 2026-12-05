# TÀI LIỆU API — KẾ TOÁN

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

Mã backend: chưa có (P3 sẽ tạo gói `vpn`, tiền tố `/api/vpn`)

**Tra tham số đầy đủ:** trang `/api/docs` (chỉ mở ở dev `https://deverp.degoholding.vn/api/docs` và local
`http://localhost:8000/api/docs`; prod tắt), nhóm (tag) `Kế toán - VPN` khi P3 xong. Tệp này giữ phần Swagger không nói
được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

## 1. Bảng đường API

Đợt vỏ (duoc-CR-805 P1) chưa có đường API nào. Danh sách dự kiến ở phase 03 của
[kế hoạch](../plans/261205-vo-phan-he-ke-toan-duoc-cr-805/phase-03-api-vpn.md).

## 2. Dữ liệu vào / ra chính

Chưa có.

## 3. Lỗi riêng của phân hệ

Chưa có.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 05/12/2026 | duoc-CR-805 | Tạo tệp, chưa có đường |
