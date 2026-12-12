# Phase 02. Màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 11/12/2026 | anh Được (NSU231) | Hiệu lực — anh Được duyệt 11/12/2026; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-812-san-pham-p3-phap-ly |

Thuộc [kế hoạch P3](plan.md).

## 1. P3 không có màn mới

Phần Sản phẩm làm backend và cơ sở dữ liệu trước; màn là P9 (README phần Sản phẩm). P3 **không thêm màn, không thêm mục menu, không cần bản
phác**. Tệp `frontend-v2/` bị sửa: `shared/constants/statuses.ts` (sinh tự động, chỉ thêm chín bộ mã), `core/authorization/permission-types.ts`
và `modules/system/config/permission-groups.ts` (khóa quyền `legal_name` hiện ở màn Phân quyền, nhóm *Pháp lý sản phẩm*). Cổng: typecheck, lint cả
cây; `npx vitest run src/modules/system` (khu vừa đụng).

## 2. Việc để P9 nhận (ghi để không sót)

| Cần | Thay sheet | Gọi |
|---|---|---|
| B10: danh sách hồ sơ gom theo tên, đủ bộ lọc ở tệp 02 (bên, phạm vi, tình trạng hạn, công ty nhận hóa đơn), mở một dòng ra các bên, giấy tờ (cả giấy ngưng), phạm vi, các mã hồ sơ áp cho | *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)* | `GET /api/legal-names`, `GET /api/legal-names/{id}`; P9 thêm đường danh sách theo hồ sơ nếu cần lọc theo bên |
| Biểu mẫu tên, hồ sơ, bên, phạm vi, giấy tờ; nút *Gia hạn* (thêm giấy mới thay giấy cũ); ô tải bản quét của từng giấy | cùng sheet | các đường phase-01 mục 6, `/api/attachments` loại `legal_document` |
| B11: giấy sắp hết hạn, đã hết hạn, đang gia hạn kèm số mã bị ảnh hưởng; hiện rõ **loại giấy** từng dòng | cột cảnh báo hạn của sheet | `GET /api/legal-documents/expiring` |
| B12: ma trận nơi gia công được phép (cần quyền một trong hai `legal_name.read`, `bom.read`) | *ĐỦ ĐK SX, BB* (phần theo tên pháp lý) | P6 làm đường đọc và ô chọn nơi gia công rút gọn (F4, F5) |
| Trên màn mã: ô chọn tên pháp lý, nhãn tình trạng (chín giá trị) kèm câu cảnh báo; cột pháp lý trên danh sách mã mới (D1) | | `PUT /api/products/legal-name`, `POST /api/legal-checks` |
| Ô chọn tên pháp lý rút gọn cho người không có `legal_name.read` (rà cổng 2 G8): chỉ trả id, mã, tên; mặc định gác `product.read` (tên pháp lý in trên bao bì, không nhạy cảm) | | P9 thêm một đường mỏng |
| Ô *Báo giấy pháp lý sắp hết hạn trước (ngày)* ở màn Cấu hình hệ thống | | Đã có từ P3 (dòng `FIELDS` ở `setting/service.py`), màn Cấu hình tự hiện |
| Ô tải tệp thiết kế, tệp chứng nhận của mã | | `/api/attachments` loại `product_artwork`, `product_certificate` |

Màn **không** được chặn lưu hay chặn lên đơn vì tình trạng pháp lý: chỉ hiện nhãn và câu cảnh báo (luật 7 của cụm Sản xuất).
