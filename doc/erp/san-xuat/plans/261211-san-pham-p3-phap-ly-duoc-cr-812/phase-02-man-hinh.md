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

## 3. Hợp đồng đã cam kết với màn Hạn giấy tờ của phần Kho / Hợp đồng (14/12/2026, duoc-CR-819)

Phía dựng màn **Hạn giấy tờ** mới (tin nhắn chuyển qua anh Được, tên người nhắn chưa ghi rõ, em tạm hiểu là phần Kho / Hợp đồng) sẽ đọc thêm đường danh sách giấy pháp lý sắp hết hạn của phần pháp lý. Hai điều thống nhất:

1. **Hạn hợp đồng gia công lấy từ phân hệ Hợp đồng**, không lấy từ giấy pháp lý. Giấy tờ loại *Hợp đồng với nơi gia công*
   (`LegalDocType.PROCESSOR_CONTRACT` = 7) trong hồ sơ pháp lý sản phẩm **vẫn do phần pháp lý quản, không đổi**: vẫn tạo, gia hạn, tính
   tình trạng hạn và hiện trong danh sách ở đây. Màn Hạn giấy tờ muốn khỏi đếm đôi thì tự bỏ loại 7 khỏi nguồn pháp lý (đường này chỉ lọc
   được MỘT loại qua `doc_type`, không có tham số loại trừ; cần thì báo để thêm, đừng tự lọc phía giao diện rồi đoán).
2. **Giữ nguyên đường `GET /api/legal-documents/expiring`**: tên đường, các tham số (`within_days`, `state`, `doc_type`,
   `only_in_business`, `page`, `size`), phong bì `{success, message, data}`, `data` gồm `total, page, size, within_days, items`, và mười tám
   khóa của mỗi dòng. Đổi tên hay đổi kiểu trả về là phá màn của người khác. **Bài canh:**
   `test/backend/test_san_pham_p3_khoa_hop_dong_expiring_cr819.py` ghim đủ bộ khóa và kiểu; bài đỏ nghĩa là có người đang phá hợp đồng
   này — thêm khóa MỚI thì sửa bài kèm lý do, bỏ / đổi tên / đổi kiểu khóa cũ thì báo phía màn Hạn giấy tờ trước.
