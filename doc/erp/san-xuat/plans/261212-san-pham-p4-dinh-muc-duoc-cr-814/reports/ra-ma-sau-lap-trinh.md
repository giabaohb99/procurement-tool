# Rà mã P4 (duoc-CR-814) sau lập trình: lỗi tìm thấy và cách xử lý

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 12/12/2026 | agent rà mã độc lập, agent lập trình sửa | Đã sửa hết, chưa commit | duoc-CR-814-san-pham-p4-dinh-muc |

Mỗi mục có bài kiểm hành vi trong `test/backend/test_san_pham_p4_sua_theo_ra_ma_cr814.py` (trừ C1 nằm ở `test_san_pham_p4_xoa_va_bang_cr814.py`).

| Mục | Lỗi | Cách xử lý |
|---|---|---|
| C1 (chặn) | Nhật ký yêu cầu chỉ che khóa `lines`, mà thân `PUT /api/boms/{id}/lines` là `{"items": [...]}`: lượng, mã thành phần, hao hụt, tỷ trọng lộ | `_BOM_KEYS = {lines, items}`; bài kiểm chạy `mask_payload` thật trên thân PUT. Che thêm `density` của `tab_bom` ở bộ theo dõi thay đổi |
| N1 | Đổi mã thành phần của một dòng mà giữ ghim cũ thì ghim không được kiểm lại luật 14 | `check_line` coi ghim là đặt mới khi `component_id` đổi; bài kiểm qua API (400, giữ nguyên thì 200) |
| N2 | Thẻ sản phẩm thiếu `bom.read` vẫn trả nơi làm, mục đích, công ty của các bản và cho chọn `bom_id` | `boms` và `candidates` rỗng, `bom_id` tường minh thiếu quyền là 403; chỉ còn quy cách thùng, hộp của bản đã chọn |
| N3 | `lower(code)` trên MySQL không dùng được chỉ mục | So thẳng `code = ...` trên MySQL (collation không phân biệt hoa thường), giữ `lower()` cho SQLite; bài kiểm biên dịch câu lệnh MySQL |
| N4 | `RELEASE_LOCK` ném lỗi có thể che lỗi gốc | Bọc `try/except`, ghi log, `conn.invalidate()`; bài kiểm giả lập mất kết nối |
| N6 | Trần `qty` 10^12 và `base_qty` 10^14 tràn `Numeric(18,6)` / `(18,4)` | Dùng đúng giá trị lớn nhất của cột (`999999999999.999999`, `99999999999999.9999`), cả schema lẫn service; bài kiểm biên |
| Gợi ý | Hai dòng cùng mã ghim hai bản khác nhau bị gộp một | Khóa gộp thêm `pick.bom_id` (bài kiểm hai `child_bom_id`) |
| Gợi ý | Thiếu chữ cảnh báo `unit_missing`; hệ số đơn vị bằng 0 ra `BomOverflow` | Thêm chữ; hệ số trống hoặc 0 là `unit_no_factor` (bài kiểm hai chiều) |
| Gợi ý | `rg.register("bom")` không ai dùng (chặn xóa bản bị ghim nằm ở `delete_draft`) | Bỏ khỏi `references.py`; bỏ dòng kiểm tương ứng |
| Gợi ý | Danh sách `status` không có trần | `max_length=4` ở danh sách và tra ngược (bài kiểm 422) |
| Gợi ý | Script đo in cả nội dung lỗi | Chỉ in kiểu lỗi |
| Gợi ý | Tên bài soi `db.query(Bom` sai nghĩa | Đổi thành `test_no_bulk_delete_and_no_bare_orm_query_on_bom_in_services` |
| Tên tệp | Tám tệp `test_dinh_muc_cr814_*` | Đổi thành `test_san_pham_p4_<chủ đề>_cr814.py`; plan và phase-01, phase-03 sửa theo tên thật (kể cả năm tệp script) |
