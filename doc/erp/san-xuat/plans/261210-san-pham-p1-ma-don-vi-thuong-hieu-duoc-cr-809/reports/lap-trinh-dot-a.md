# Lập trình đợt A: P1 phần Sản phẩm (duoc-CR-809), bước 2, 3, 4

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent lập trình | Hiệu lực | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Phạm vi: sáu bộ mã, model + schema + migration `sanpham809`, gộp trùng đơn vị, điền lùi, ca (M) và bài (S). Chưa làm (đợt B): bước 5 đến 8 (bộ đồng bộ `before_flush`, luật đơn vị ở CRUD, CRUD thương hiệu, đường đổi trạng thái, lọc loại mã, xóa, seed, tài liệu). Không commit, không push.

## 1. Tệp

Thêm: `backend/app/core/product_codes.py` · `backend/app/modules/catalog/{name_key,standard_units}.py` · `backend/app/modules/product/search_text.py` · `backend/migrations/versions/sanpham809_san_pham_p1.py` · `backend/scripts/kiem_san_pham_p1_mysql.py` · `test/backend/{san_pham_p1_factory_cr809,test_san_pham_p1_bo_ma_va_cot_cr809,test_san_pham_p1_don_vi_cr809}.py`.

Sửa: `core/code_sets.py` (+1 dòng) · `product/{model,schema,service}.py` · `catalog/{model,schema}.py` · `supplier/{model,schema,service}.py` · `frontend-v2/src/shared/constants/statuses.ts` (sinh, chỉ thêm 114 dòng, 67 bộ mã).

## 2. Điểm lệch / bổ sung so với plan

1. `product/service.py`: `create_product` đổi `model_dump()` thành `model_dump(exclude_unset=True)`; `update_product` bỏ qua `null` gửi lên cột NOT NULL (chỉ `item_group_id`, `stock_unit_id`, `brand_id`, `shelf_life_days` nhận `null`). Lý do: schema mới có trường tùy chọn mặc định `None`; không sửa thì tạo mã gửi NULL xuống cột NOT NULL (500). Plan chưa ghi.
2. `UnitUpdate` / `SupplierUpdate`: thêm validator từ chối `null` tường minh cho cột NOT NULL mới (422 thay vì 500). `UnitCreate/Update.category` giới hạn `0..6`.
3. `ProductCreate/Update.item_role` kiểu `ItemRole` (ngoài bộ mã là 422). Luật "NL thì ép 2" vẫn thuộc bộ đồng bộ đợt B.
4. `Unit.name` khai `UniqueConstraint(name="uq_tab_unit_name")` thay `unique=True` để tên khớp migration.
5. Migration viết tay hoàn toàn (không giữ nền autogenerate vì 1.095 dòng trôi dạt). Thêm log `bước 3` (số nhóm gộp) ngoài log tổng ở bước 9. Dữ liệu của bước 5 bị rollback khi `raise` (MySQL chỉ commit DML khi gặp DDL kế tiếp), bước 3 thì đã commit; cả hai chạy lại không đổi thêm gì.
6. `ensure_standard_units` chỉ gán nhóm cho dòng còn `category = 0` (không đè sửa tay khi chạy lại); đơn vị chỉ có cách viết khác (vd `gr`, không có `Gram`) được gán thuộc tính chuẩn, không chèn thêm dòng `Gram`. Không điền `symbol` (tệp 01 không bảng ký hiệu).
7. `ensure_standard_units(db)` bản ORM cho seed và đổi thứ tự seed chưa làm (đợt B, mục 9 phase-01); đợt A chỉ có bảng dữ liệu `STANDARD_UNITS` và bản chụp trong migration (hai bản được bài kiểm so nhau).
8. Điền lùi `item_group_id` / `stock_unit_id` chỉ xét dòng đang NULL và có chữ (chạy lại không đè). `item_role` chỉ nâng NL lên 2, không hạ. `biz_status` chỉ sửa dòng lệch `is_active` (giữ 2 tạm ngưng).
9. Bài (S) ở container: tệp factory tìm thư mục migration ở `/app/migrations` (backend mount vào `/app`) ngoài đường `backend/migrations` của máy chủ.

## 3. Lệnh đã chạy và kết quả

| Lệnh | Kết quả |
|---|---|
| `python3 -m scripts.gen_status_ts` (máy chủ; trong container báo không thấy frontend-v2) | ghi 67 bộ mã; diff chỉ thêm |
| `alembic heads` | `sanpham809` một đầu (down = `vpnreset805`) |
| `alembic upgrade head` / `downgrade -1` / `upgrade head` trên `procurement` | xong cả ba chiều, 6 giây mỗi lần lên; sau lùi `tab_product` về 50/25 ký tự, không còn chỉ mục mới |
| Quy trình (M) trên `sp_p1_kiem` chép từ `prod_snap` (`/tmp/flow.sh`, đã xóa DB tạm) | đạt, xem mục 4 |
| `pytest test_san_pham_p1_bo_ma_va_cot_cr809.py test_san_pham_p1_don_vi_cr809.py` | 51 xanh, 1 bỏ qua (kiểm `statuses.ts`: container không có thư mục frontend-v2; chạy trên máy chủ nếu cần) |
| `pytest` 41 tệp liên quan (product, catalog, supplier, bộ mã, canh độ dài, seed, phạm vi...) | xanh, trừ 1 đỏ có sẵn: `test_pham_vi_luat_bat_bien.py::test_bb4...` do 4 controller `vpn/*`, `vpn_app/*` (CR-805), không liên quan đợt này |
| `ruff check app scripts/kiem_san_pham_p1_mysql.py migrations/versions/sanpham809...` | 0 lỗi |

## 4. Số liệu (M) trên bản sao prod_snap

- Đầu vào: 6.881 mã, 12 đơn vị; chèn thêm 7 đơn vị trùng (*kg, KG, Kg␣, Lit, gr, Đôi, Doi*) và đổi 3 mã sang `gr`, 2 mã sang `KG`.
- B1: `SANPHAM809_DUNG_SAU_BUOC=5` dừng có lỗi, `alembic_version` còn `vpnreset805`; bỏ biến, `upgrade` lại xong, `sanpham809`. Thời gian chạy lại 6 giây (dưới 60). Chưa thử `stamp sanpham809` + `downgrade` lúc dở dang.
- A11: bước 3 gộp 4 nhóm (Kg, Lít, Gram, Đôi), bỏ 6 dòng, 9 dòng mã khớp được sửa chữ; còn 26 đơn vị (12 + 7 - 6 + 13 chèn), 0 trùng theo khóa so lẫn `GROUP BY name`, có `uq_tab_unit_name`, bốn nhóm 2 đến 5 đúng một gốc hệ số 1, đủ 24 đơn vị chuẩn, 0 mã còn mang chữ bị bỏ (kiểm `BINARY`). Lần lên đầu: gán nhóm 11, chèn 13.
- A12: 6.881 mã trước và sau; 0 mã lệch `is_active` / `biz_status`; 0 `search_text` rỗng; khớp đơn vị 461, không khớp 0; khớp phân loại 6.196, **không khớp 678**; **đổi chữ phân loại 1.122** (đúng kỳ vọng); đổi chữ đơn vị 0 sau gộp.
- A13: 380 mã `NL` gắn `item_role = 2`, 0 mã `NL` khác 2.
- A2: đủ 15 cột, 5 cột đơn vị, 2 cột nhà cung cấp, `unit`/`item_group` dài 100.
- A10: autogenerate sau khi lên đầu: 0 dòng nhắc `tab_product`, `tab_unit`, `tab_supplier` (1.095 dòng trôi dạt có sẵn ở bảng khác, không đụng); `SHOW INDEX` đúng sáu chỉ mục khai + PRIMARY + `code` + `ix_tab_product_hh_code`, 0 chỉ mục tự đẻ; đúng 3 khóa ngoài.
- E8 (mức khóa ngoài): xóa đơn vị, phân loại, thương hiệu đang có mã trỏ đều bị MySQL chặn.
- Lên, lùi, lên trên `sp_p1_kiem`: đạt; lần lên thứ hai chạy lại gán 24 đơn vị (nhóm bị bỏ khi lùi), chèn 0 (không trùng).
- Dev `procurement`: 6.803 mã, khớp phân loại 6.111 (không khớp 685), gán loại 2 cho 381, đổi chữ phân loại 1.122, đổi chữ đơn vị 1; hiện đang ở `sanpham809`.

## 5. Việc để lại cho đợt B

Bộ đồng bộ `before_flush` (+ `session.info` bảng tra, chặn đổi `code`, ép NL = 2, chặn đổi tên phân loại NL), lan tên, `unit_rules` và bốn chỗ gọi, tham số mới của `make_crud_router`, router thương hiệu + sổ chặn xóa `product_brand` + miễn trừ BB-4, đường đổi trạng thái, lọc loại mã, cờ `is_internal` ở ô chọn frontend-v2, năm đường xóa, nhập Excel từng dòng, `seed.py` + `ensure_standard_units(db)` ORM, `rebuild_product_search_text.py`, tài liệu (`api.md`, tệp 01, README, change-log, nhật ký), ca (M) còn lại (Excel mã viết thường, CSV `kg`/`Kg`, thương hiệu CRUD). Cần rà bài canh độ dài ô chữ `test_canh_do_dai_o_chu_cr538.py` khi khai schema ghi mới (hiện vẫn xanh). `legal_name_id` đã có chỉ mục, trả ở `ProductOut`, không nhận ghi.

## 6. Câu hỏi còn mở

1. Trên dev có 1 mã đổi chữ đơn vị khi điền lùi (prod 0): chấp nhận, hay cần xem mã nào?
2. Bước 9 chỉ log; muốn thêm bảng ghi vết số liệu migration thì báo.
