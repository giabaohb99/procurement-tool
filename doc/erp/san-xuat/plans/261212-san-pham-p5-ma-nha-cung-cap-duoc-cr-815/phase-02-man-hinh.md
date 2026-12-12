# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp — chờ rà cổng 2 | duoc-CR-815-san-pham-p5-ma-theo-nha-cung-cap |

Thuộc [kế hoạch P5](plan.md).

## 1. Không áp dụng: P5 không có màn mới

Phần Sản phẩm làm backend và cơ sở dữ liệu trước; màn là P9 (README phần Sản phẩm). P5 **không thêm màn, không thêm mục menu, không cần bản
phác**. Tệp `frontend-v2/` duy nhất bị sửa: `shared/constants/statuses.ts` (sinh tự động, chỉ thêm bộ `SupplierCodeStatus`). Không thêm khóa
quyền nên `permission-types.ts`, `permission-groups.ts` giữ nguyên. Cổng: typecheck, lint cả cây; không có khu vitest nào bị đụng.

## 2. Việc để P9 nhận (ghi để không sót)

| Cần | Thay sheet | Gọi |
|---|---|---|
| B13: tra ngược mã nhà cung cấp, đủ bộ lọc ở tệp 02 (nhà cung cấp, mã bên họ gõ đúng hay đầu mã, mã của mình, tình trạng hàng, trạng thái cặp); xuất Excel (cần quyết khóa `export`, P6) | Sheet *đồng bộ mã với nơi gia công* (phần tra cứu) | `GET /api/product-supplier-codes` |
| Tab *Mã theo nhà cung cấp* trên trang chi tiết mã: bảng cặp của mã, thêm, sửa (cảnh báo *cặp sẽ về chờ duyệt* trước khi lưu ô then chốt), đặt mặc định, ngưng, mở lại, xóa; hiện cảnh báo `factor_differs_from_units`, `product_no_stock_unit` | Cùng sheet (phần nhập) | `GET ...?product_id=`, `POST`, `PATCH /{id}`, `DELETE /{id}`, `POST /{id}/set-default`, `/stop`, `/reopen` |
| Màn duyệt: danh sách cặp chờ duyệt, chọn nhiều rồi duyệt (tối đa 500), hiện danh sách dòng xung đột khi 400 | | `GET ...?status=1`, `POST /approve` |
| Ô nhập hệ số: hiện câu *1 <đơn vị bên họ> = <hệ số> <đơn vị tồn của mình>* để người nhập không hiểu ngược chiều; đơn vị cùng nhóm vật lý thì điền sẵn số tự tính | | Trả trong thân trả về của `POST`, `PATCH` |
| Ô chọn nhà cung cấp chỉ nhà cung cấp đang dùng | | Đường danh sách nhà cung cấp có sẵn, `is_active=true` |

Màn **không** được ẩn hay chặn vì cảnh báo hệ số, đơn vị (luật 7 của cụm Sản xuất); chặn chỉ ở luật toàn vẹn: trùng cặp, mơ hồ khi duyệt, số không
hợp lệ.
