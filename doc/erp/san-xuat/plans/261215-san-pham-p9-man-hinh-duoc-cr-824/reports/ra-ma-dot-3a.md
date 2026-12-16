# Báo cáo đợt 3a (chỉ máy chủ), duoc-CR-824

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 16/12/2026 | agent (fullstack) | Xong, chờ rà mã | duoc-CR-824-san-pham-p9-man-hinh |

## Đã làm
- BE-1 `GET /api/products`: `include=bom,legal` (khóa lạ 422, tối đa 30 ký tự) + lọc `has_active_bom`. `has_active_bom` một truy vấn cho cả trang; `legal_display` + nhãn qua `check_product_legal` (một truy vấn, chia lô 1.000), `null` khi thiếu `legal_name.read`. Danh sách mã KHÔNG qua `catalog_read_cache` nên không có đệm lệch quyền. Tệp: `product/list_include.py`, `controller.py`.
- BE-7 `GET /api/products/export` (mới, `product.export`): cùng bộ lọc, `search`, `item_role`, `has_active_bom`, sắp xếp; mặc định 0, 1, 2 nếu không gửi `item_role`; cột *Pháp lý* chỉ khi có `legal_name.read`. Khối `product` ở `export_log/registry.py` giữ ghim 0, 1, 2 (màn Xuất dữ liệu chung, dump cả bảng); `export/csv` giữ nguyên.
- BE-5 `GET /api/boms/export`: đúng 14 tham số của danh sách (không phân trang), `bom.export` + `bom.read`, 17 cột B05, trần 5.000, ghi `export_log` (`entity=bom`). Không xuất dòng công thức nên không ghi dấu xem công thức.
- BE-6 `GET /api/product-supplier-codes/export`: `bom.export` hoặc `supplier.export` VÀ một khóa đọc; phạm vi theo khóa xuất (`pick_export_entity`).
- Dùng chung: `export_log/xlsx_log.py` (dựng xlsx + ghi nhật ký); `ENTITY_LABELS_EXTRA` thêm nhãn `bom`, `product_supplier_code`.
- BE-3, BE-4 không làm (phase-05 không bắt buộc).

## Kiểm
- Bài mới `test_san_pham_p9_ra_ma_dot_3a_cr824.py`: 19 bài xanh (hợp đồng, quyền, rò pháp lý, đếm truy vấn không tăng theo trang, trần dòng, 422, nhật ký).
- Ca MySQL `test_san_pham_p9_ra_ma_dot_3a_mysql_cr824.py` (DB tạm `sp_cr824ra_*`, 13.449 mã, đã xóa): đếm khớp; trang 50 dòng kèm hai cột p95 8,9 ms; lọc `has_active_bom=false` p95 37 ms; `include` cho 5.000 mã p95 97 ms. Chạy ở tầng hàm (không qua HTTP); phase-05 không nêu ngưỡng cụ thể, dùng 300 ms/trang.
- Bài canh: 58 tệp (quyền, phạm vi, export, P4, P5, P6, CR-823, công cụ AI) 911 xanh; 2 bài đếm đường API đỏ đúng chỗ thêm đường nên đã sửa kèm lý do: P4 15 thành 16 (`/api/boms/export`, thêm kiểm khai trước `/{bom_id}`), P5 9 thành 10 (`/export` của cặp mã). Chạy lại xanh.
- ruff app: còn 1 lỗi cũ F401 ở `stock/stock_matrix.py`. `kiem_tai_lieu.py`: 0 lỗi mới.
- `gen_status_ts`: không đụng bộ mã.

## Lưu ý cho 3b (frontend)
- Danh sách mã: `fixedListParams` thêm `include: 'bom,legal'`; cột Pháp lý trống khi `legal_display` là `null`; lọc nhanh gửi `has_active_bom=true|false`.
- Nút xuất mã gọi `/api/products/export` (không phải `export/csv`), truyền đúng `params` của bảng gồm `item_role`.
- Còn lại của 3b: hai cột danh sách mã, tab tệp thiết kế / chứng nhận, màn Mã nhà cung cấp B13 gộp màn duyệt, lối tắt nhật ký B15, ẩn khối Hoạt động, ba nút Xuất Excel.

## Vấn đề chưa giải quyết
- `api.md`: `dung_bang_api.py --kiem` báo 8 tệp lệch từ trước (không riêng của tôi), nên KHÔNG chạy ghi để khỏi đè phân hệ khác; đã thêm tay hàng bảng + ghi chú ở `san-xuat/api.md` và `mat-hang/api.md` (câu mục đích khớp docstring). Ảnh `procurement-tool-api:latest` cũ thiếu `jwt`, chạy `--kiem` phải qua container `api` đang chạy.
- Xuất mã: vẫn giữ `Xuất dữ liệu` chung ghim 0, 1, 2; cần anh Được xác nhận nếu muốn mở luôn ở đó.
- Chưa gộp `origin/erp-v2` (xem tin báo của agent chính).
