# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp — chờ rà cổng 2 | duoc-CR-814-san-pham-p4-dinh-muc |

Thuộc [kế hoạch P4](plan.md).

## 1. Không áp dụng: P4 không có màn mới

Phần Sản phẩm làm backend và cơ sở dữ liệu trước; màn là P9 (README phần Sản phẩm). P4 **không thêm màn, không thêm mục menu, không cần bản phác**. Tệp
`frontend-v2/` bị sửa: `shared/constants/statuses.ts` (sinh tự động, chỉ thêm năm bộ mã định mức), `core/authorization/permission-types.ts` và
`modules/system/config/permission-groups.ts` (khóa quyền `bom` hiện ở màn Phân quyền, nhóm *Định mức sản phẩm*). Cổng: typecheck, lint cả cây;
`npx vitest run src/modules/system` (khu vừa đụng).

## 2. Việc để P9 nhận (ghi để không sót)

| Cần | Thay sheet | Gọi |
|---|---|---|
| B05: danh sách định mức đủ bộ lọc ở tệp 02 (loại mã của sản phẩm, có dòng chưa có mã, là bản thay, khoảng ngày sửa), xuất Excel `bom.export` | *Bang chi tiet dinh muc* (phần tra cứu) | `GET /api/boms` (P9 thêm tham số còn thiếu) |
| B04: phiếu định mức một mã, biểu mẫu sửa đầu phiếu và bảng dòng (ô chọn mã thành phần thấy **mọi** loại mã có quản tồn, truyền `item_role__in`), nút *Lập bản sửa*, *Lên hiệu lực*, *Đặt mặc định*, *Hết hiệu lực* (hộp ghi chú bắt buộc); hiện cảnh báo của từng dòng; bung theo số lượng; in `bom.print` | *Bang chi tiet dinh muc* | `GET/PATCH /api/boms/{id}`, `PUT .../lines`, `POST .../revise`, `.../activate`, `.../set-default`, `.../retire`, `.../explode` |
| B03: thẻ sản phẩm trên trang chi tiết mã và trên dòng yêu cầu sản xuất (khi có nhiều bản mặc định thì cho chọn) | | `GET /api/products/{pid}/card` |
| B06 nhiều tầng, B07, B08 (so hai phiên bản từng dòng), B09, B14, B16 | Các sheet tra cứu ở tệp 02 | Một tầng: `GET /api/boms/where-used`; nhiều tầng dùng lại chiều lên của `cycle_check.py` |
| Ô chọn nơi gia công rút gọn, danh sách nơi được phép (B12) | | P6 (F4, F5) |
| Cột *có định mức* trên danh sách mã mới (T1) | | Một truy vấn gom `EXISTS` theo các mã của trang (P9) |

Màn **không** được chặn lưu hay chặn lên đơn vì cảnh báo định mức (thiếu chai, lệch cổ, nơi làm ngoài phạm vi pháp lý): chỉ hiện câu cảnh báo (luật 7 của
cụm Sản xuất). Chặn chỉ ở luật toàn vẹn: vòng lặp, quá 10 tầng, khóa duy nhất, số không hợp lệ.
