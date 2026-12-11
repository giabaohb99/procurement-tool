# Lập trình đợt C: P1 phần Sản phẩm (duoc-CR-809), bước 7

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent lập trình | Hiệu lực | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Phạm vi: lọc loại mã mặc định ở các đường đọc của Thu mua; cờ `is_internal` ở danh sách nhà cung cấp và hai ô chọn frontend-v2; năm đường xóa mã đi qua bộ đếm, dây ảnh đi theo; xóa danh mục vướng khóa ngoài báo 400. Không commit, không push.

## 1. Tệp

Thêm: `backend/app/modules/product/item_role_filter.py` · `backend/app/modules/import_tool/product_import_hooks.py` · `backend/scripts/kiem_san_pham_p1_dot_c_mysql.py` · test `test/backend/test_san_pham_p1_loc_loai_ma_cr809.py`.

Sửa backend: `product/{service,controller,search_text}.py` · `core/reference_guard.py` · `catalog/references.py` · `import_tool/catalog_import.py` · `assistant/tools/{catalog,draft_tool,market_tool}.py` · `dashboard/controller.py` · `export_log/{registry,service}.py` · test `test_san_pham_p1_xoa_va_trang_thai_cr809.py` (thêm 13 ca) · `doc/erp/mat-hang/tai-lieu-ky-thuat/api.md`.

Sửa frontend-v2: `production/types/supplier.ts` · `procurement/pages/purchase-order-detail-page.tsx` · `procurement/components/purchase-order-info-card.tsx` · `finance/pages/payment-request-detail-page.tsx` · hai tệp test cạnh (`purchase-order-info-card.test.tsx`, `purchase-order-detail-page.test.tsx`).

## 2. Đã làm

- **Lọc loại mã** (`PURCHASING_ITEM_ROLES = (0,1,2)`): `apply_default_item_role_filter(query, request)` bỏ lọc khi có `item_role`, `item_roles`, `item_role__*` có giá trị (tham số rỗng coi như không có). `item_role` vào `FILTERABLE`. Áp ở: danh sách + xuất CSV sản phẩm, `product_search`, `_match_product` (chỉ nhánh tìm tên), `_resolve_product`, `_product_codes_for`, `data["products"]` của `/stats`, `product_total` / `product_inactive` / nhóm phân loại của `/production`, xuất Excel chung (adapter `product` thêm khóa `base_filter`, `run_export` gọi nếu có).
- **Tìm chữ**: giữ bốn `LIKE` cũ, thêm `OR search_text LIKE` chữ đã bỏ dấu với `contains(..., autoescape=True)` (`build_search_condition`, `fold_search_keyword`).
- **Không lọc** (có bài canh soi mã + ca hành vi): lấy theo id, tra đúng mã (`_check_catalog_code`, nhánh đúng mã của `_match_product`, mã truyền vào `_product_codes_for`), nhập CSV / Excel (CSV mã loại 4 có sẵn: cập nhật không tạo trùng), lịch sử mua, Giá NVL, `packaging_cost_tool`, `po_receipt_tool`.
- **Nhà cung cấp**: `is_internal` đã nằm trong `FILTERABLE` từ đợt A (kiểm lại bằng bài E7, không tham số = không lọc). frontend-v2 truyền `is_internal: false` đúng hai chỗ: ô chọn đơn mua hàng, ô chọn YCTT trắng. `PurchaseOrderInfoCard` thêm dòng "mã — tên" của nhà cung cấp đang gắn khi nó vắng khỏi danh sách (nhà máy riêng bị ẩn): trước đó `SearchSelect` chỉ hiện mã trần.
- **Năm đường xóa**: `delete_product_links`, `delete_product_with_links` ở `product/service.py`. Nút xóa; xóa nhiều (kiểm cả lô trước, rồi xóa dây ảnh từng mã); dòng *xóa* CSV (mã có chứng từ vẫn chỉ hạ xuống ngưng, mã tự do xóa cùng dây ảnh); dòng *xóa* Excel (`before_delete` của adapter `PRODUCT`: HTTPException thành lỗi dòng `delete_blocked` nêu chỗ dùng); hoàn tác lô (`revert_blockers` từ chối cả lượt kèm danh sách mã; `before_revert_delete` xóa dây ảnh của mã do lô tạo). CSV không có cột *Hành động* không gán `is_active` của mã có sẵn (có cột mà ô trống vẫn nghĩa là đang dùng).
- **Danh mục vướng khóa ngoài**: lỗi khóa ngoài thành 400 "đang được dùng" đã có từ đợt B (`commit_or_conflict` ở `delete_item`); đợt C thêm bộ đếm theo id: `Reference` có thêm `or_column` để mã trỏ đơn vị / phân loại bằng id lẫn bằng chữ chỉ đếm MỘT lần (xem mục 4.1).

## 3. Lệnh và kết quả

| Lệnh | Kết quả |
|---|---|
| pytest `test_san_pham_p1_loc_loai_ma_cr809.py` (16 ca) | xanh |
| pytest `test_san_pham_p1_xoa_va_trang_thai_cr809.py` (26 ca, 13 mới) | xanh |
| pytest `test_chot_xoa_danh_muc_cr189`, `..._chung_cr191` | xanh (19) |
| ruff `app`, scripts mới, test mới | 0 lỗi |
| pytest 217 tệp liên quan, chia 6 nhóm | xem mục 3.1: không lỗi do P1 |
| `npm run typecheck` (máy chủ; container `erp` không chạy) | chỉ còn lỗi cũ ở `packaging-bom-import-button.tsx` |
| `npx eslint` 6 tệp sửa | 0 lỗi |
| `npx vitest run src/modules/procurement src/modules/finance src/modules/production` | 231 tệp, 2.190 bài xanh |
| (M) `sp_p1_kiem` chép từ `prod_snap`, `alembic upgrade head`: `kiem_san_pham_p1_dot_c_mysql` | đạt: lọc mặc định, tìm không dấu, `%` không là ký tự đại diện trên MySQL, khóa ngoài thật chặn xóa đơn vị / phân loại khi lọt bộ đếm, Excel xóa 1 mã tự do (mất dây ảnh) + 1 mã có chứng từ (bị chặn), nút xóa, giao dịch hoàn tác sạch |
| (M) `kiem_san_pham_p1_mysql` chạy lại (hồi quy đợt B) | đạt |
| Đo trên bản sao: số mã bị ẩn bởi lọc mặc định | 0 (6.881 mã, cả 6.881 là loại 0 hoặc 2) |

Database tạm `sp_p1_kiem` đã xóa; `prod_snap` chỉ đọc.

### 3.1 Bộ test liên quan (E4)

Chạy trong container `api`, **225 tệp** chia 6 nhóm (lọc tên theo lệnh E4 của phase-03), `--timeout=120`. Bảng dưới là **lượt chạy lại sau cùng**, sau khi nhập CSV sản phẩm đổi sang ghi từng dòng (mục 8); lượt trước (217 tệp) cho kết quả tương đương.

| Nhóm | Kết quả | Lỗi |
|---|---|---|
| aa | 387 xanh, 1 đỏ, 3 lỗi | `test_assistant_gon_luot_dot2_cr192` (có sẵn, cẩm nang nhà máy); `test_agent_hub_bien_ban_khong_bia` x3 (thiếu Redis) |
| ab | 559 xanh, 1 lỗi | `test_bao_gia_nguon_va_khoa_duy_nhat_cr784` (thiếu `backend/migrations` trong container) |
| ac | 632 xanh, 1 đỏ, 1 lỗi | `test_document_dashboard_matran` (thiếu Redis); `test_dinh_muc_bao_bi_thanh_phan_cr784` (thiếu migration) |
| ad | 1.524 xanh, 2 đỏ | `test_nghi_nhieu_khoang_ngay_cr683` (`StopIteration` tìm migration; chạy riêng cũng đỏ); `test_pham_vi_luat_bat_bien::test_bb4...` đỏ **chỉ trong lượt này** vì agent P2 đang dựng controller mới (`product_attribute/` chưa commit); chạy lại riêng: 54 xanh |
| ae | 680 xanh, 2 bỏ qua | không |
| af | 302 xanh, 1 đỏ, 1 lỗi | `test_ycmh_dong_luu_ma_kho_cr759` (`FileNotFoundError` thư mục migration); `test_xoa_theo_lo_nhap_cr784` (thiếu migration) |

Tổng 4.084 bài xanh. **Không lỗi nào do P1**: lỗi còn lại là thiếu thư mục migration trong container, thiếu Redis, `cr192` có sẵn từ trước, và một ca BB-4 tạm thời do việc P2 đang làm trong cùng cây. Bộ nghe `before_flush` không làm đỏ bài nào ngoài P1.

## 4. Lệch plan

1. **Không thêm hai `Reference` riêng** (`stock_unit_id`, `item_group_id`) như phase-01 mục 7: thêm riêng đếm đôi cùng một mã ("2 chỗ" cho 1 sản phẩm) và làm đỏ bài canh cr191. Thay bằng trường `or_column` của `Reference`: một dòng khớp chữ hoặc id chỉ đếm một lần, câu báo lỗi giữ nguyên.
2. `PurchaseOrderInfoCard` sửa thêm (plan chỉ nói kiểm): thêm lựa chọn "mã — tên" cho nhà cung cấp đang gắn khi vắng khỏi danh sách.
3. Trên màn đơn mua hàng cùng một lần gọi `useSuppliers` còn nuôi danh sách xe vận chuyển và thẻ chi phí nhập khẩu; chúng cũng không thấy nhà máy riêng. Chấp nhận: nhà máy riêng không là đơn vị vận chuyển, và thẻ chi phí đã tự bù nhà cung cấp có trong chi phí.
4. Ca "lưu dòng YCMH với mã loại 4" kiểm bằng `_check_catalog_code` (cổng tra mã của YCMH), không dựng cả phiếu.
5. `before_revert_delete` là khóa adapter mới (plan nói gọi `before_delete`): `before_delete` đòi `ensure_deletable` đã được `revert_blockers` chặn từ trước, nên hoàn tác chỉ cần xóa dây ảnh.
6. Việc đợt B liệt kê mà chưa làm: `test_canh_do_dai_o_chu_cr538` khai schema ghi mới đã xanh (đợt B đã khai); tài liệu tệp 01, README phần Sản phẩm, change-log, nhật ký task **chưa làm** (nằm ngoài lệnh đợt này, để bước đóng CR).

## 5. Tình trạng dòng nghiệm thu P1 sau ba đợt

| Dòng | Tình trạng |
|---|---|
| A2, A10, A11, A12, A13 | Đạt (đợt A, M + S; A13 phần đồng bộ ở đợt B) |
| B1 | Đạt một phần: dừng ở bước 5 và chạy lại đạt; chưa thử `stamp sanpham809` + `downgrade` lúc dở dang (nợ từ đợt A) |
| C1 (phần P1) | Đạt: năm đường xóa + dây ảnh + `revert_blockers` (S + M cho Excel, nút xóa). Nợ ngoài P1: *có định mức* (P4), *giá trị tính chất* (P2) |
| C2, C3, C4, C5 (phần P1), C6, C20 | Đạt (đợt B) |
| E1, E2, E3 | Đạt (E3 đợt A; E1, E2 đợt C, S + M) |
| E4 | Đạt: không lỗi do P1 (mục 3.1) |
| E7 | Đạt (S: lọc phía backend; vitest: hai ô chọn gửi `is_internal=false`, đơn cũ vẫn hiện nhà cung cấp đang gắn) |
| E8 (phần P1) | Đạt (thương hiệu đợt B; đơn vị, phân loại đợt C, S + M). Nợ: nhà cung cấp, công ty (P3 đến P5) |
| Rà mã | Đã rà: `reports/ra-ma-sau-lap-trinh.md`, các mục cần sửa đã sửa ở mục 7 |
| Tài liệu và sổ | Điều phối đã làm trong commit `3aeea101f` (README phần Sản phẩm, plan.md, change-log, nhật ký task, `api.md` Mặt hàng; `kiem_tai_lieu.py` 0 lỗi mới). Tệp 01 bản 1.2 mục 11: để A1 tự cập nhật |
| Ghi chú ba chỗ phase-02 mục 3 | Chỉ ghi, đã có trong plan |

## 6. Câu hỏi còn mở

1. Container `erp` không chạy trên máy này nên frontend-v2 chạy typecheck, eslint, vitest ngay trên máy chủ (Node 22); kết quả khớp lệnh trong plan nhưng chưa chạy trong container.
2. Lỗi môi trường có sẵn không do P1: thiếu `backend/migrations` trong container (nhiều tệp `*_cr784`, `test_nghi_nhieu_khoang_ngay_cr683`, `test_ycmh_dong_luu_ma_kho_cr759`), thiếu Redis (`test_agent_hub_bien_ban_khong_bia`, ...), `test_assistant_gon_luot_dot2_cr192`.

## 7. Sửa theo rà mã (`ra-ma-sau-lap-trinh.md`)

| Mục | Sửa | Kiểm |
|---|---|---|
| 2.1 Chặn | `kiem_san_pham_p1_dot_c_mysql.py` vào `_ALLOWED` của bài canh soi mã, kèm lý do (kịch bản kiểm chạy trên database tạm, giao dịch hoàn tác, từ chối `procurement` / `prod_snap`) | 6 tệp `*cr809*` + cr189/cr191 + `test_import_catalog` + `test_import_datxe_duyetdau` + `test_pham_vi_luat_bat_bien`: 253 xanh, 1 bỏ qua (kiểm `statuses.ts`: container không có frontend-v2) |
| 3.1 | Adapter UNIT, ITEM_GROUP khai `revert_blockers` (`reference_revert_blockers` ở `import_tool/product_import_hooks.py`, dùng `reference_guard.count_references`): hoàn tác lô khi đơn vị / phân loại do lô tạo đã có mã trỏ thì từ chối cả lượt kèm danh sách, không còn `IntegrityError` 500 | 3 ca mới (hai adapter bị từ chối, một ca không vướng thì hoàn tác được), `fk_db` |
| 3.2 | `sync_rules.py`: bỏ ba hook `after_commit`, `after_rollback`, `after_soft_rollback`; thay bằng `after_transaction_end` chỉ xóa khi `transaction.parent is None` (giao dịch gốc) và `after_soft_rollback` (savepoint bị lùi). Nhả savepoint của dòng thành công không còn làm rơi bảng tra | Ca mới: nhập Excel 20 dòng cùng đơn vị, đúng 1 câu `SELECT` `tab_unit`; ca mới về hành vi nhả / lùi savepoint / kết thúc gốc |
| 3.3 | `savepoint_that` dời về `san_pham_p1_factory_cr809.py`; ca `[False]` gọi nó và khẳng định `SAFE1` không đổi, `THI0002` không đổi ở lượt xem trước | xanh |
| Gợi ý 4.1 | Tham số loại mã không phải số (`item_role=abc`, `item_roles=3,x`, `item_role__in=abc`, `item_role=1.5`) trả 422 ở danh sách và xuất CSV (`validate_item_role_params`). Chọn hàm kiểm riêng thay cho `Query(int)` để `?item_role=` rỗng vẫn coi như không có | 4 ca mới |
| 3.4 | Đường gỡ plan mục 8 thử trên `sp_p1_kiem` chép từ `prod_snap` (đã xóa): xem dưới | đạt |

Kết quả 3.4 (MySQL, `alembic_version` / số cột P1 trên `tab_product` / có `tab_product_brand`):

| Bước | Lệnh | Kết quả |
|---|---|---|
| A | `upgrade vpnreset805` | `vpnreset805`, 0 cột, không bảng thương hiệu |
| B | `SANPHAM809_DUNG_SAU_BUOC=5 alembic upgrade head` | dừng có lỗi `cố ý dừng sau bước 5`; `alembic_version` vẫn `vpnreset805`; bảng `tab_product_brand` đã tạo (DDL đã chạy), 0 cột mã |
| C | `alembic stamp sanpham809` rồi `alembic downgrade vpnreset805` | stamp được; downgrade chạy sạch về `vpnreset805`, bảng thương hiệu mất |
| D | `alembic upgrade head` | chạy đủ bước 0 đến 9 (bước 9: 0 đơn vị gộp, gán loại 2 cho 380 mã, 1.122 mã đổi chữ phân loại, 6.881 `search_text`); `sanpham809`, đủ 3 cột kiểm, có bảng thương hiệu |
| E | `kiem_san_pham_p1_mysql` + `kiem_san_pham_p1_dot_c_mysql` | cả hai đạt |

Chưa sửa (gợi ý còn lại của lượt rà, không thuộc yêu cầu lần này): 4.2 (ô chọn mã của Kho, Hồ sơ gửi `item_roles`; việc của K1 / P7), 4.3 (CSV hỏng cả tệp khi một dòng đổi đơn vị mã có tồn), 4.4, 4.5, 4.6 (vitest cho ô chọn YCTT trắng), 4.7, 4.8, 4.9 (`sp_thu`: database có sẵn trên MySQL local, không phải của P1). Tài liệu tệp 01, README, change-log, nhật ký task: điều phối làm.

## 8. Sửa thêm sau khi chốt (gợi ý 4.3 của lượt rà mã)

Nhập CSV sản phẩm (`POST /api/products/import/csv`) nay bọc từng dòng ghi trong một savepoint như nhập Excel: dòng vi phạm luật của bộ đồng bộ (đổi đơn vị tồn của mã có tồn, thương hiệu không có thật...) hoặc vướng khóa ngoài chỉ bị TỪ CHỐI RIÊNG, các dòng khác vẫn ghi; thông điệp trả về thêm phần *Từ chối N dòng: <mã>: <lý do>* (tối đa 10 dòng đầu). Trước đây một dòng như vậy làm hỏng cả tệp ở bước commit cuối. Mã nguồn: `product/controller.py` `import_products_csv`. Hai ca mới ở `test_san_pham_p1_xoa_va_trang_thai_cr809.py` (file có dòng bị từ chối, file sạch); 128 bài xanh ở các tệp P1 + `test_import_catalog`, 100 bài xanh ở các tệp CSV nhập / quyền; ruff 0 lỗi. Chưa commit.
