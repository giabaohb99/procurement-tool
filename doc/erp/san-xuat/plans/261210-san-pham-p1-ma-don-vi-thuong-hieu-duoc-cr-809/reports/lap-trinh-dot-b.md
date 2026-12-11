# Lập trình đợt B: P1 phần Sản phẩm (duoc-CR-809), bước 5 và 6

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent lập trình | Hiệu lực | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Phạm vi: bộ đồng bộ `before_flush`, luật đơn vị (CRUD chung, CSV chung, Excel), CRUD `/api/product-brands`, `POST /api/products/{id}/status`, nhập Excel lỗi từng dòng (B2), `ensure_standard_units` bản ORM + đổi thứ tự seed, script dựng lại `search_text`, tài liệu `api.md`. Không làm bước 7 (đợt C). Không commit, không push.

## 1. Tệp

Thêm: `product/{sync_rules,brand_controller,status_controller}.py` · `catalog/{unit_rules,item_group_rules}.py` · `scripts/rebuild_product_search_text.py` · test `test_san_pham_p1_{dong_bo_cot,xoa_va_trang_thai,seed_va_script}_cr809.py`.

Sửa: `core/{database,crud,action_catalog}.py` · `product/schema.py` (thêm `ProductStatusChange`) · `catalog/{controller,standard_units}.py` (`ensure_standard_units` ORM) · `audit/controller.py` (alias `product_brand` thành khóa `product`) · `import_tool/catalog_import.py` · `main.py` · `seed.py` · `seed_prod.py` · `scripts/kiem_san_pham_p1_mysql.py` (thêm `verify_write_paths`) · test đợt A (`san_pham_p1_factory_cr809.py` thêm fixture `no_sync`; `test_san_pham_p1_{bo_ma_va_cot,don_vi}_cr809.py` thêm ca đợt B và dùng `no_sync`; `test_chot_xoa_danh_muc_cr189.py` đổi chuỗi canh `guard_entity`; `test_pham_vi_luat_bat_bien.py` miễn trừ BB-4) · `doc/erp/mat-hang/tai-lieu-ky-thuat/api.md`.

## 2. Đã làm

- **Bộ đồng bộ** gắn trước `install_change_tracker()`; thoát sớm khi phiên không có Product / Unit / ItemGroup (bài đếm: flush kho không SELECT nào); bảng tra trong `session.info`, dựng một lần cho 50 mã (1 SELECT mỗi bảng), bỏ khi commit / rollback / savepoint rollback; phiên có đơn vị / phân loại đổi dùng bảng tra tạm. Luật: chặn đổi `code`; `biz_status` <-> `is_active`; id <-> chữ (id thắng, id về trống xóa chữ, chữ tra tên rồi mã phân loại); luật 3 (tồn / biến động kho, cả khi đổi chữ hay về trống); `brand_id` phải có thật; `item_role` thuộc bộ mã, NL ép 2; `search_text`; lan tên đơn vị / phân loại xuống mã; chặn đổi tên phân loại NL (và đặt tên khác thành NL). Bài kiểm thứ tự: bộ nghe đứng trước bộ theo dõi, nhật ký thấy cột `stock_unit_id` suy ra.
- **Luật đơn vị** một lõi `check_unit_change` ở bốn chỗ: `before_create`, `before_update`, `validate_import_row` (tham số mới của `make_crud_router`, cũng gắn cho phân loại để CSV bỏ riêng dòng đổi tên NL), `validate_row` của adapter Excel `UNIT` (thêm `natural_key: name`) và `ITEM_GROUP`.
- **`make_crud_router`**: thêm `validate_import_row`, `reference_entity`, `api_label`; `delete_item` và CSV commit qua `commit_or_conflict` (khóa ngoài lọt bộ đếm thành 400); CSV báo riêng "Bỏ qua N dòng vi phạm luật".
- **Thương hiệu** `/api/product-brands` (khóa `product`, `audit_entity=product_brand`, sổ chặn xóa `product_brand`, không CSV, miễn trừ BB-4 kèm lý do).
- **Đường trạng thái** `POST /api/products/{pid}/status` gác `product.write` (cả `legal_status`), ghi chú bắt buộc khi xấu hơn (chỉ xét khi giá trị thật sự đổi), nhật ký `product_status`.
- **Excel B2**: nhánh sửa bỏ khóa `dedupe`, snapshot không chứa `code`; mỗi dòng sửa / tạo bọc `begin_nested()`, `HTTPException` và `IntegrityError` thành lỗi dòng `sync_rejected` (cả lượt xem trước); `rule_rejected` cho luật đơn vị / NL.
- **Seed**: đơn vị + phân loại nạp trước mã mẫu; `ensure_standard_units(db)` chỉ chạy khi bảng đơn vị rỗng (không dựng lại đơn vị người dùng đã xóa); `seed_prod.py` cũng gọi khi bảng rỗng.

## 3. Lệnh và kết quả

| Lệnh | Kết quả |
|---|---|
| pytest 3 tệp mới + 2 tệp đợt A (bo_ma_va_cot, don_vi) + BB-4 + chốt xóa cr189/191 | xanh (dong_bo_cot 28, don_vi 22, xoa_va_trang_thai 14, seed_va_script 8, BB-4 xanh) |
| ruff `app` + scripts mới | 0 lỗi |
| `kiem_tai_lieu.py` (KIEM_TAI_LIEU_ROOT=$PWD) | 0 lỗi mới |
| (M) trên `sp_p1_kiem` chép từ `prod_snap` (đã xóa): `kiem_san_pham_p1_mysql` | đạt: B2 Excel mã viết thường (cập nhật 1, giữ hoa thường, lô DONE), C20 tên `kg` khớp `Kg` (đổi hoa thường) và dòng mới `KG ` bị chặn, C6 lan tên xuống 2 mã, C3 chặn đổi đơn vị tồn, E8 sổ `product_brand` |
| pytest 204 tệp liên quan (product, catalog, import, supplier, audit, thay đổi, phạm vi, xuất, trợ lý, seed...) chia 6 nhóm | còn 15 lỗi, SAU KHI sửa 6 lỗi do đợt này (mục 4.7) thì chỉ còn lỗi môi trường / có sẵn, xem mục 6 |
| pytest lại sau sửa: `test_san_pham_p1_*` + BB-4 + cr538 + cr726 + import_catalog + import_datxe + cr189/191 | 284 xanh, 1 lỗi môi trường (`test_kiem_tai_lieu_cr712` trong container; `kiem_tai_lieu.py` chạy trên máy chủ: 0 lỗi mới) |
| (M) bổ sung: xem trước dòng tạo mới không ghi dòng nào trên MySQL | đạt (`kiem_san_pham_p1_mysql` exit 0, database tạm đã xóa) |

## 4. Lệch plan

1. **`before_delete` / `revert_blockers` của adapter `PRODUCT` và năm đường xóa chưa làm**: phase-01 mục 5.6 đặt chung với B2 nhưng đúng là bước 7 (đợt C), theo chỉ đạo không làm.
2. Ca Excel "dòng `brand_id` lạ" của phase-03 không có: adapter Excel không có cột thương hiệu. Thay bằng dòng đổi đơn vị tồn của mã có tồn (đủ chứng minh lỗi dòng không làm hỏng lô).
3. Bảng tra của bộ đồng bộ **không thấy đơn vị / phân loại đang chờ trong cùng phiên** (chưa có id); mã tham chiếu chúng giữ chữ và id trống đến lần ghi sau. Nhập đơn vị và mã trong cùng một tệp không xảy ra ở P1.
4. Thêm `product_brand` vào `PERMISSION_KEY_ALIAS` của `audit/controller.py` (nếu không, nhật ký thương hiệu mất quyền xem), `product_status` vào `action_catalog.py`, `seed_prod.py` (plan chỉ nhắc `seed.py`).
5. Các bài đợt A dựng trạng thái trước migration bằng ORM (mã chưa có id, loại 0, lệch trạng thái) nên phải tắt bộ đồng bộ bằng fixture `no_sync`; một khẳng định `search_text` rỗng đổi thành `sp1 san pham`.
7. Bài có sẵn phải sửa vì đợt này: `test_chot_xoa_danh_muc_cr189` (chuỗi canh `guard_entity`), `test_canh_do_dai_o_chu_cr538` (khai `ProductStatusChange` vào `NO_TARGET`), `test_bao_mat_xuat_cong_thuc_cr726` (đặt bốn tên đơn vị khác nhau vì nay duy nhất), `test_import_catalog` và `test_import_datxe_duyetdau` (thêm `_savepoint_that`: pysqlite không phát `BEGIN` trước `SAVEPOINT` nên lượt xem trước rò dữ liệu trên SQLite; MySQL không bị, đã kiểm ở ca (M)).
6. Mã nhập Excel cũ có snapshot chứa `code` viết khác hoa thường (lô trước P1 đã đổi hoa thường mã) khi hoàn tác sẽ bị chặn đổi mã; hiếm, chưa xử lý.

## 5. Việc để lại cho đợt C

`item_role_filter.py` + lọc loại mã ở sáu đường đọc (kèm `item_role` vào `FILTERABLE`, tìm `OR search_text LIKE`); `is_internal` ở danh sách nhà cung cấp và hai ô chọn frontend-v2; năm đường xóa (`delete_product_with_links`, `before_delete` + `revert_blockers` của adapter `PRODUCT`, hạ xuống ngưng ở CSV, CSV không có cột Hành động không đụng `is_active`); `Reference(Product, stock_unit_id / item_group_id)` vào `catalog/references.py` (hiện bộ đếm vẫn đếm theo chữ `unit` / `item_group`); `test_canh_do_dai_o_chu_cr538` khai schema ghi mới; tài liệu tệp 01, README phần Sản phẩm, change-log, nhật ký task; hướng dẫn sử dụng không liên quan P1.

## 6. Câu hỏi còn mở

1. Lỗi còn lại không do đợt này (đều ở nhóm tệp chạy trong container): `StopIteration` / `FileNotFoundError` tìm `backend/migrations` (`test_bao_gia_nguon_va_khoa_duy_nhat_cr784`, `test_dinh_muc_bao_bi_thanh_phan_cr784`, `test_xoa_theo_lo_nhap_cr784`, `test_nghi_nhieu_khoang_ngay_cr683`, `test_ycmh_dong_luu_ma_kho_cr759`); không có Redis trong container (`test_document_dashboard_matran`, bốn ca `test_pham_vi_ban_hanh_theo_phap_nhan`, ba ca `test_agent_hub_bien_ban_khong_bia`); `test_assistant_gon_luot_dot2_cr192` (cẩm nang nhà máy); `test_pham_vi_duong_vong::test_a1_bang_65_lan_db_get` (do `vpn/controller.py` của duoc-CR-805, chưa phân loại).
2. `seed_prod.py` chỉ nạp đơn vị chuẩn khi bảng rỗng: đủ cho DB dựng mới, anh Được xác nhận.
