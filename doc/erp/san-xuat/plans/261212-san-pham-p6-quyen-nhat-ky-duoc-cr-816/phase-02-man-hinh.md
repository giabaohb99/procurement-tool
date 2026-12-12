# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 12/12/2026 | anh Được (NSU231) | Nháp — đã sửa theo rà cổng 2, chờ duyệt | duoc-CR-816-san-pham-p6-quyen-nhat-ky |

Thuộc [kế hoạch P6](plan.md).

## 1. Không áp dụng: P6 không có màn mới

Màn của phần Sản phẩm là P9 (README phần Sản phẩm). P6 **không thêm màn, không thêm mục menu, không cần bản phác**, không sửa tệp nào ở
`frontend-v2/`: không thêm khóa quyền (`permission-types.ts`, `permission-groups.ts` giữ nguyên), không thêm bộ mã (`statuses.ts` không sinh lại;
`formula_view` là mã hành động, nhãn trả từ backend qua `action_label`). Bốn vai trò mẫu tự hiện ở màn Phân quyền có sẵn (danh sách vai trò đọc
từ DB). Cổng: typecheck, lint cả cây; không khu vitest nào bị đụng.

## 2. Việc để P9 nhận (ghi để không sót)

| Cần | Thay sheet / tính năng | Gọi |
|---|---|---|
| B15 trong trang chi tiết mã, bản định mức, tên pháp lý: dòng thời gian hành động, mở ra thấy ô đổi, giá trị cũ, mới; ô che theo `mask_reason`: `no_permission` hiện *Không đủ quyền xem*, `not_stored` hiện *Không lưu giá trị (ghi trước 12/2026)*, không hiện ô trống; nút ẩn / hiện lượt *xem công thức* (`views`); `truncated` thì báo *còn thay đổi chưa hiện, xem ở Nhật ký hệ thống* | SX-SP-53 | `GET /api/product-history?object=&id=&before_id=&views=` |
| B15 màn tổng (lọc đối tượng, người, hành động, ngày) | SX-SP-53 | Màn Nhật ký hệ thống có sẵn (`/api/audit-logs`, `/api/system-logs`); thêm lối tắt lọc theo entity `bom`, `legal_name`, `product` nếu phòng cần |
| B12 ma trận nơi gia công được phép, hai chiều xem | Danh mục số 18 (phần theo tên pháp lý) | `GET /api/allowed-processors` |
| Ô chọn nơi gia công trên màn định mức, pháp lý | | `GET /api/processors/options` |
| Thẻ sản phẩm hiện *nơi được phép* (*không giới hạn* khi `unrestricted`) | Cột tự kéo trên phiếu yêu cầu | `GET /api/products/{pid}/card` khóa `allowed_processors` |
| In phiếu định mức B04, nút xuất Excel một bản | Danh mục số 62, 65, 78 | `GET /api/boms/{id}/print`, `/export` |
| So phiên bản B08 | SX-SP-34 | Gọi `GET /api/boms/{id}` cho hai bản (mỗi lượt đã ghi *xem công thức*); không tự so từ dữ liệu khác |
| Xuất B05 (`bom.export`), xuất B13 (`require_any(bom.export, supplier.export)`), xuất B10 (`legal_name.export`, đường P6 làm) | | Hai đường đầu P9 thêm theo khóa đã chốt ở quyết 7, ghi `tab_export_log` như đường B10 |
| Đổi trạng thái pháp lý của mã: ô chỉ sửa được khi có `legal_name.write`; gửi cả ba trường vẫn được (backend chỉ kiểm trường đổi giá trị) | | `POST /api/products/{pid}/status` |
| HDSD (seed_help) và nạp lại RAG cho các màn trên | | |

Màn **không** tự giấu dữ liệu thay backend: mọi chỗ che đã làm ở backend (luật *lược ở backend*, `system_log/controller.py`).
