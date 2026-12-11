# Lập trình đợt A: P2 tính chất của mã (duoc-CR-811)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent lập trình (fullstack-developer) | Xong đợt A, chưa commit, chưa push | duoc-CR-811-san-pham-p2-tinh-chat |

Phạm vi: bước 2 và 3 của [plan](../plan.md) mục 9 cộng P2-00 (sổ chặn xóa đơn vị). Không làm bước 4 và 5 (giá trị của mã, xóa cùng mã, lệnh soát mồ côi, `apply_attribute_filters`, D3).

## 1. Tệp thêm / sửa

Thêm (backend):
- `backend/app/modules/product_attribute/`: `model.py` (106 dòng, bốn model), `schema.py` (58), `service.py` (187, từ điển), `option_service.py` (94, lựa chọn), `group_set_service.py` (76, bộ ô), `controller.py` (130, 9 đường), `code_gen.py` (32), `seed_data.py` (64), `standard_seed.py` (147, `ensure_standard_attributes`).
- `backend/migrations/versions/sanpham811_san_pham_p2_tinh_chat.py` (down_revision `sanpham809`, đầu duy nhất, không có dữ liệu).
- `backend/scripts/kiem_san_pham_p2_mysql.py` (ca (M) đợt A, từ chối `procurement` / `prod_snap`).
- Bài kiểm: `test/backend/test_san_pham_p2_tu_dien_cr811.py` (31 ca), `test_san_pham_p2_seed_cr811.py` (14 ca, 1 bỏ qua trong container vì không thấy `doc/`), `test_san_pham_p2_migration_cr811.py` (6 ca).

Sửa:
- `core/product_codes.py`: `AttributeDataType`, `AttributeSourceType`, hai bộ mã, `ATTRIBUTE_CREATABLE_TYPES`, `ATTRIBUTE_USABLE_SOURCES`, `MAX_ATTRIBUTE_OPTIONS = 300`, `MAX_ATTRIBUTES_PER_PRODUCT = 60`.
- `core/all_models.py` (import model), `core/action_catalog.py` (`attribute_change`, `product_attribute`), `main.py` (đăng ký router).
- `modules/catalog/references.py`: sổ chặn `unit` thêm `Attribute.unit_id`, `AttributeValue.value_unit_id`; sổ `item_group` thêm `ItemGroupAttribute.item_group_id` (B2, Q2).
- `modules/audit/controller.py`: `PERMISSION_KEY_ALIAS["attribute"] = "product"` (một dòng, để nhật ký cấp tính chất gác bằng khóa `product`).
- `seed.py`, `seed_prod.py`: gọi `ensure_standard_attributes` (seed_prod bọc thêm `try`).
- `frontend-v2/src/shared/constants/statuses.ts`: sinh bằng `gen_status_ts.py` trên máy chủ, chỉ thêm 42 dòng (hai bộ mã).
- `test/backend/test_pham_vi_luat_bat_bien.py` (miễn trừ BB-4 chỉ cho `product_attribute/controller.py`, kèm lý do), `test_canh_do_dai_o_chu_cr538.py` (thêm module, `GroupAttributeSet` vào NO_TARGET).

## 2. Đã làm so với plan

- Bốn bảng, khóa duy nhất, chỉ mục đúng mục 10.2, khóa ngoài (`tab_item_group_attribute.item_group_id` RESTRICT theo quyết 14, `attribute_id` CASCADE). Chỉ mục đỡ khóa ngoài khai ngay trong model và migration nên MySQL không tự đẻ chỉ mục ẩn.
- Service từ điển: tên không trùng sau bỏ dấu, mã sinh (`code_gen`: rỗng thì `attr` / `opt`, cắt 50 chừa hậu tố, so bằng `fold`), chỉ kiểu 1, 2, 4, 6 (422 với số khác), đơn vị chỉ cho kiểu số và phải là đơn vị `is_base` của nhóm vật lý có hệ số (N3), khóa `data_type` / `unit_id` khi có giá trị hoặc `is_system`, đổi đơn vị chỉ trong cùng nhóm, xóa chỉ khi 0 giá trị và không `is_system`.
- Lựa chọn: chỉ kiểu chọn, trần 300, nhãn không trùng, xóa khi chưa dùng. Quyền: thêm = `product.write`; đổi nhãn / ngưng / xóa, mọi thao tác từ điển, gán bộ ô = `product.approve`; xem = `product.read`.
- Bộ ô: PUT thay cả bộ theo phần chênh, copy-from, trần 100 (422 ở schema), trùng id / id lạ / gán mới tính chất ngưng: 400.
- Nhật ký: bộ theo dõi tự động cấp bảng + một dòng `attribute_change` mỗi lần đổi (entity `attribute`, riêng bộ ô ghi ở entity `item_group`); không đổi gì thì không ghi.
- `GET /api/attributes`: hai câu `IN` cố định (có bài đếm truy vấn: 2 câu, không tăng khi từ 3 lên 33 tính chất).
- `ensure_standard_attributes` (B1, N5, N6): 15 tính chất, 31 lựa chọn, bộ ô theo họ tên (`Chai*`, `Nắp*`, `Nhãn*`, `Thùng*`, `Thành phẩm*`); mỗi tính chất / phân loại một savepoint; kiểm `code`, `name_key`, `label_key`; toàn hàm bọc, không ném lỗi; đánh dấu phiên bản `product_attribute_seed_version` trong `tab_setting`, chỉ đánh dấu khi không có tính chất nào bị bỏ vì thiếu đơn vị (lần sau thử lại).

## 3. Lệnh và kết quả

| Lệnh | Kết quả |
|---|---|
| `alembic heads` | đầu duy nhất `sanpham811` (đã `git fetch origin erp-v2`: không có commit mới để gộp) |
| `alembic upgrade head`, `downgrade sanpham809`, dừng giữa chừng `SANPHAM811_DUNG_SAU_BUOC=2` rồi `upgrade`, `upgrade` lần nữa trên `procurement` | đạt, không lỗi; hiện ở `sanpham811` (4 bảng rỗng) |
| Bản sao `sp_p2_kiem` chép từ `prod_snap` (6.881 mã, bản đầu `d5f7a9c1b3e2`): `upgrade head` (cả chuỗi tới P1 và P2, 15 giây), `downgrade -1`, dừng sau bước 3 rồi `upgrade`, `upgrade` lần hai, `downgrade -1`, `upgrade` | đạt hết |
| `python -m scripts.kiem_san_pham_p2_mysql` trên bản sao | 41 ca OK, 0 lệch (cấu trúc, `SHOW INDEX` không chỉ mục tự đẻ, `compare_metadata` 0 dòng chạm bốn bảng trên tổng 190 dòng trôi dạt cũ, so chữ `CO CHAI` / `co chai` và `CO_CHAI` / `co_chai`, khóa duy nhất `value_option_id = 0`, CASCADE và RESTRICT thật, sổ chặn ML và hệ số Lít, mã sinh, seed hai lần) |
| `python -m scripts.kiem_san_pham_p2_mysql --seed-prod` | `app.seed_prod` thật chạy 3 lần (lần 3 sau khi cố ý đổi tên `mau_sac`, thêm tên trùng, xóa đánh dấu): cả ba thoát 0; 15 tính chất, không chèn trùng tên |
| `python -m app.seed` (seed local) trên bản sao khác `sp_p2_seed` | thoát bình thường; 15 tính chất, 31 lựa chọn, 143 dòng bộ ô |
| Số liệu bản sao | seed trên cây phân loại thật (79 nhóm): 143 dòng bộ ô cho 26 phân loại thuộc họ `Chai`, `Nắp`, `Nhãn`, `Thùng`; không có nhóm `Thành phẩm` nên bỏ qua |
| `pytest test/backend/test_san_pham_p2_*_cr811.py` | 50 đạt, 1 bỏ qua |
| Canh: `test_canh_do_dai_o_chu_cr538`, `test_pham_vi_luat_bat_bien` (BB-4), `test_pham_vi_duong_vong`, `test_pham_vi_khai_du_b07`, `test_bo_ma_hanh_dong_cr358`, `test_dong_bo_giao_dien_v2`, `test_kho_danh_muc`, `test_san_pham_p1_*_cr809` | 384 đạt, 0 đỏ (`test_bo_ma_hanh_dong_cr358` đỏ lúc đầu vì gọi `record(..., ACTION)` bằng hằng; đã đổi sang chuỗi literal) |
| Lô rộng 55 tệp có đụng `/api/units`, `/api/item-groups`, `reference_guard`, seed, nhật ký | 1622 đạt, 5 đỏ: 4 ca `test_agent_hub.py` (biên bản họp từ tệp Telegram, trạng thái `error`) và 1 ca `test_assistant_gon_luot_dot2_cr192.py` (nội dung cẩm nang trong prompt). Không chạm mã của việc này; chưa so với cây sạch vì cây dùng chung (không `git stash`) |
| `python -m ruff check app` | All checks passed |

## 4. Lệch plan và lý do

1. Chia mã thành `service.py` + `option_service.py` + `group_set_service.py` + `standard_seed.py` + `seed_data.py` (plan chỉ khai `service.py`, `seed_data.py`) để mỗi tệp dưới 200 dòng.
2. KHÔNG tạo `unit_conversion.py` và `value_service.py` / `value_controller.py`: thuộc bước 4 (đợt B). Kiểm đơn vị gốc của tính chất kiểu số làm trong `service._check_unit`.
3. Thêm `PERMISSION_KEY_ALIAS["attribute"]` ở `audit/controller.py` (tệp ngoài danh sách của plan, một dòng): nếu không, nhật ký cấp tính chất không có khóa quyền để gác.
4. Khai sẵn `product_attribute` trong `action_catalog.py` dù đợt B mới dùng (cùng một lần sửa tệp).
5. Quy tắc tôi tự chọn khi plan chưa nói rõ: PUT bộ ô cho phép GIỮ tính chất đã ngưng nếu đã gán từ trước (chỉ chặn gán MỚI); copy-from bỏ qua tính chất ngưng của nguồn; danh sách trùng id: 400; đổi `data_type` sang loại không phải số thì đơn vị tự về trống; thêm lựa chọn vào tính chất đã ngưng vẫn được.
6. Đánh dấu phiên bản seed bằng `tab_setting` (khóa `product_attribute_seed_version`), không thêm bảng.
7. Chưa cập nhật tài liệu (`api.md`, tệp 01 mục 4.6, README, change-log, nhật ký task) vì plan đặt ở bước 6 "tài liệu cùng commit"; cũng chưa tick plan / phase.

## 5. Việc để lại cho đợt B

- `value_service.py`, `value_controller.py` (không được miễn trừ BB-4: phải gọi `get_scoped`), `unit_conversion.py` (`ROUND_HALF_UP`, trần `10**14`), khóa dòng mã `FOR UPDATE`, nhật ký `product_attribute` (mã đã khai).
- Mở rộng `delete_product_links` xóa giá trị cả năm đường, `scripts/scan_orphan_attribute_values.py`, `apply_attribute_filters`, D3; thêm vào `kiem_san_pham_p2_mysql.py` các ca 1 Lít = 1000, hai luồng, tràn, làm tròn nửa lên, `Mau` / `mau` đã có ở phần mã.
- Khai `test_canh_do_dai_o_chu_cr538.py` các schema giá trị (`value_text` 500); bài canh "không SQL thô lên `tab_attribute_value`" đã có sẵn và quét `app/`.
- Seed trên prod chạy ở lần deploy sau khi gộp: cần `product.approve` cho người quản lý từ điển (câu 1 mục 7 plan), `pur_staff` chỉ đọc.
- `test_tach_quyen_gia_nvl_cr792.py` không chạy được trong container (đường dẫn `backend/migrations` ở máy chủ); không liên quan.

## Câu hỏi còn mở

- Năm ca đỏ ở lô rộng (agent_hub, assistant): có sẵn trước việc này hay không, cần chạy lại trên cây sạch; tôi không có cách an toàn để làm trên cây dùng chung.

**Status:** DONE_WITH_CONCERNS
**Summary:** Đợt A xong: hai bộ mã, bốn model, migration `sanpham811` chạy lại được (lên, lùi, lên trên `procurement` và bản sao `prod_snap`), service từ điển / lựa chọn / bộ ô, quyền, sổ chặn đơn vị và phân loại, `ensure_standard_attributes` không bao giờ làm chết seed (đã chạy `seed_prod` thật 3 lần trên bản sao). Chưa commit, chưa push.
**Concerns/Blockers:** 5 ca đỏ ở lô rộng thuộc agent_hub / assistant, không liên quan mã mới nhưng chưa so với cây sạch; tài liệu và tick plan chưa làm (bước 6).
