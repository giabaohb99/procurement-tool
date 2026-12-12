# Phase 03. Kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 12/12/2026 | anh Được (NSU231) | Đã chạy đợt A, B và lượt sửa theo rà mã (xem mục 6) | duoc-CR-816-san-pham-p6-quyen-nhat-ky |

Thuộc [kế hoạch P6](plan.md). Dòng nghiệm thu theo [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) F3 đến F10, F12 (F1, F2 giữ
đạt). P6 không có màn nên không có kịch bản dùng thử của phòng.

| Ký hiệu | Nơi chạy |
|---|---|
| (S) | pytest SQLite, fixture `fk_db` (`san_pham_p1_factory_cr809.py`) cộng tệp dựng dữ liệu mới `san_pham_p6_factory_cr816.py` (dùng lại factory P3, P4, P5). Ca nhật ký thay đổi chạy **qua `TestClient`** để có `request_id` và đi đủ `after_commit` của bộ theo dõi |
| (M-S) | `kiem_san_pham_p6_mysql.py seed --db sp_p6_<ngày>`: database tạm dựng từ lược đồ `procurement` cộng `tab_role`, `tab_permission` chép từ `prod_snap`; chạy `seed_prod.run()`. Chỉ nhận tên bắt đầu `sp_p6_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị từ chối **trước khi** mở kết nối. Báo cáo chỉ in số đếm và mã `mfg_%`, **không** in tên vai trò. Bước cuối `DROP DATABASE` (cờ `--keep` để giữ khi gỡ lỗi) |
| (M-D) | `kiem_san_pham_p6_mysql.py history --db sp_p6_<ngày>`: chèn dữ liệu tổng hợp (200.000 dòng `tab_change_log`, 50.000 dòng `tab_audit_log` trong đó một bản phổ biến có 5.000 dòng `formula_view` và 300 lượt sửa, các bản khác thưa) rồi gọi đường lịch sử qua `TestClient`; in thời gian, số câu SQL, `EXPLAIN`. Xóa database tạm cuối lượt |
| (M-R) | `kiem_san_pham_p6_mysql.py roles --db prod_snap`: **chỉ đọc**, phiên `READ ONLY`, in số vai trò mã `mfg_%` (mong 0) và số dòng quyền trên `bom`, `legal_name` theo mã vai trò; không in tên người, tên vai trò |

Dữ liệu giả: mã số 9 (HH9036 thành phẩm, HH9037, HH9038 thêm cho ca nhiều mã, BTPR9001 ruột, NLT9001 nguyên liệu, PGT9001 phụ gia, CHT9001 chai,
NAP9001 nắp), bản `BDM_HH9036_01` (chỉ vật tư bao bì và ruột), `BDM_BTPR9001_01` (có NLT9001 vai 9, PGT9001 vai 10); nơi gia công `NGC9001` *Nơi
gia công A (giả)*, `NGC9002` *Nơi gia công B (giả)*; *Tên pháp lý giả 01* có hai hồ sơ (một có phạm vi `NGC9001`, một không có dòng nơi gia công);
cặp mã `A-001`. Không chép dữ liệu thật.

## 1. Người dùng dựng sẵn

| Ký hiệu | Quyền |
|---|---|
| U0 | Chỉ vai *Nhân sự* (`product.read`) |
| UB | `product.read`, `bom.read` |
| UL | `product.read`, `legal_name.read` |
| US | `product.read`, `supplier.read` (như Trưởng phòng) |
| UA | `audit.read`, **không** `change_log.read`, không `bom.read`, `supplier.read`, `legal_name.read` |
| UT | `setting.read` (nhánh `is_system_admin` cũ), không ba khóa trên |
| UC | `audit.read`, `change_log.read`, **không** `bom.read` |
| UCB | `audit.read`, `change_log.read`, `bom.read` |
| UP | `bom.print`, `bom.export` **không** `bom.read`; UPR: `bom.read` không `print`, `export` |
| ULW | `legal_name.read`, `legal_name.write`, không `product.write` |
| UPW | `product.write`, không `legal_name.write` |
| Hai công ty | Hai người cùng vai *Nhân sự* + `bom.read`, `legal_name.read`, thuộc hai công ty khác nhau (F12) |

## 2. Ca kiểm theo dòng nghiệm thu

| Dòng | Ca kiểm | Tệp | Nơi |
|---|---|---|---|
| F1, F2 | `ENTITIES` vẫn 97 = `SCOPE_FIELDS`; `bom`, `legal_name` trong `_SYS_ENTITIES`; `pur_manager` không có hai khóa; tập vai có `bom` / `legal_name` **bằng** `{admin, mfg_manager, mfg_bom_editor, mfg_legal, mfg_bom_viewer}` (đảo hai bài P3, P4) | `test_san_pham_p6_vai_tro_mau_cr816.py` + hai bài cũ | S |
| P6-01 | Ma trận bốn vai đúng phase-01 mục 2 cộng `dossier_type`, `work_schedule`, `doc_folder` đọc; `mfg_bom_viewer` **không** có `bom.export`; mỗi vai có mô tả trong `ROLE_DESCRIPTIONS`; seed hai lần không thêm dòng; vai `mfg_manager` đã sửa tay (bỏ `approve` trên `bom`) chạy lại giữ bản sửa; giả lập lỗi khi thêm quyền của vai mới: không còn vai rỗng (một giao dịch) | `test_san_pham_p6_vai_tro_mau_cr816.py` | S, M-S |
| F3 (API) | U0, US, UL gọi `GET /api/boms`, `/{id}`, `/where-used`, `POST /{id}/explode`, `/print`, `/export`: 403. UP gọi `/print`, `/export`: 403 (thiếu `bom.read`); UPR: 403 (thiếu `print`, `export`) | `test_san_pham_p6_quyen_duong_cr816.py` | S |
| F3 (thẻ) | U0 gọi thẻ HH9036: có quy cách thùng, **không** có khóa `lines`, không có `allowed_processors`; UB có `lines` | như trên | S |
| F3 (nhật ký thay đổi) | Sửa lượng NLT9001 qua `PUT /api/boms/{id}/lines`. `tab_change_log` thẳng: có `before_value`, `after_value` thật. Chi tiết Nhật ký hệ thống: UC thấy `qty` với giá trị `null`, `is_masked = true`, `mask_reason = "no_permission"`; UCB thấy số thật, `mask_reason = null`. Dòng thêm (`op = 1`): UC thấy `snapshot_json.qty = "***"`, `line_role` thật. Dòng dựng kiểu P4 (`is_masked = true` sẵn): UCB thấy `mask_reason = "not_stored"`, UC cũng `not_stored`. `viewer = None`: che | `test_san_pham_p6_che_nhat_ky_cr816.py` | S |
| F3 (nhật ký yêu cầu) | Thân `PUT /api/boms/{id}/lines` trong `tab_request_log` vẫn che `items` | như trên | S |
| F3 (script lùi) | `che_lai_nhat_ky_dinh_muc.py --from <hôm nay>`: không `--apply` thì không sửa gì, in số dòng; `--apply` thì dòng `op = 2` cột gác thành `NULL`, `is_masked = 1`, chụp JSON có `"***"`, cột khác và bảng khác giữ; chạy lại lần hai sửa 0 dòng | như trên | S |
| F3 (AI) | Bài canh: `app/modules/assistant`, `agent_hub`, `agent_gateway` không nhập `app.modules.bom`, không nhắc `tab_bom`, `BomLine`; danh sách trắng `erp_read` không có tài nguyên định mức; danh mục dữ liệu của trợ lý không có bảng định mức. Ghi rõ ngoài phạm vi: kênh truy vấn quản trị của bot | `test_san_pham_p6_canh_cr816.py` | S |
| F3 (xuất chung) | Sổ nhập xuất chung (`ImportModule`, `make_crud_router` có xuất, `export_log/registry.py`) không có `tab_bom`, `tab_bom_line` | như trên | S |
| F4 (câu hành động) | Thêm cặp `A-001` cho HH9036. U0 đọc `/api/audit-logs?entity=product&entity_id=<HH9036>`: câu chung, không chứa `A-001`, không chứa tên `NGC9001`; US, UB thấy câu đầy đủ. UA, UT đọc **danh sách** `/api/system-logs` (khóa `summary`) và **chi tiết** (`audit[]`, UA không có `change_log.read`): câu chung. UA gọi `/api/audit-logs?search=A-001`: 0 dòng; US: có dòng | `test_san_pham_p6_che_nhat_ky_cr816.py` | S |
| F4 (`legal_change`) | Thêm giấy số `GIẢ-P6-01` vào hồ sơ. UT đọc `/api/audit-logs?entity=legal_name`, danh sách và chi tiết Nhật ký hệ thống: không thấy `GIẢ-P6-01`; tìm `GIẢ-P6` 0 dòng; người có `legal_name.read` thấy | như trên | S |
| F4 (lịch sử mã, cặp mã) | `object=product`: U0 không thấy dòng `tab_product_supplier_code`; UB (không `supplier.read`) thấy; US thấy | `test_san_pham_p6_lich_su_cr816.py` | S |
| F4 (nơi được phép) | U0, US gọi `/api/allowed-processors`: 403; UB, UL: 200 không rỗng | `test_san_pham_p6_noi_duoc_phep_cr816.py` | S |
| F5 | `/api/processors/options`: U0, US 403; UB, UL 200; khóa mỗi phần tử đúng `{id, code, name}`; không trả nhà cung cấp không phải nơi gia công, nhà cung cấp ngưng; `q` 101 ký tự 422; `limit` 51 422 | như trên | S |
| F4, F5 (hàm) | HH9036 có hồ sơ phạm vi `NGC9001` và hồ sơ không có dòng nơi gia công: `unrestricted = True`, `processors` có `NGC9001`; bỏ hồ sơ thứ hai: `unrestricted = False`; mã không tên pháp lý: `has_records = False`, `unrestricted = True`; hồ sơ giới hạn thương hiệu khác: không áp; 2 và 200 mã cùng số truy vấn (hai); tình trạng hạn trùng `check_product_legal` | như trên | S |
| F4 (B12) | Lọc `processor_id`, `legal_name_id`; xếp ba khóa hai chiều, ô trống xuống cuối, khóa phụ `id`; khóa lạ 422; `page_size` 201 422; nhóm `unrestricted_records` khi lọc theo tên | như trên | S |
| F4 (thẻ) | UB, UL thấy `allowed_processors`; U0, US không có khóa | như trên | S |
| F6 | `/print`, `/export` một bản: người có `bom.read` + `print` / `export`: 200; Excel mở được, có dòng NLT9001; in ghi một dòng `print`; xuất ghi một dòng `tab_export_log` (`entity = "bom"`, `filter_summary` có mã bản). `/api/legal-names/export`: UL (không `export`) 403; có `legal_name.export` 200, đúng bộ lọc, thứ tự của danh sách; 5.001 dòng 400; `tab_export_log` có bộ lọc. `PATCH`, `DELETE` `/api/legal-names/export`: 405 hoặc 422, không trúng đường sửa, xóa tên | `test_san_pham_p6_in_xuat_cr816.py` | S |
| F7 | Mỗi bảng một ca qua `TestClient`: tạo, sửa, xóa ra dòng `op = 1, 2, 3` với giá trị cũ, mới (trừ cột che lúc ghi của bảng pháp lý): `tab_product_brand`, `tab_bom`, `tab_bom_line`, `tab_attribute`, `tab_attribute_option`, `tab_attribute_value`, `tab_item_group_attribute`, `tab_product_supplier_code`, `tab_legal_name`, `tab_legal_record`, `tab_legal_record_party`, `tab_legal_document`, `tab_legal_record_scope`; cột mới của `tab_product`, `tab_unit`, `tab_supplier`. Ngoài phạm vi (ghi rõ): đường script, nhập liệu gộp (`actor_kind = 3`) | `test_san_pham_p6_nhat_ky_bang_cr816.py` | S |
| F7 (dòng con) | Xóa bản nháp ba dòng: ba dòng `op = 3` của `tab_bom_line`; xóa hồ sơ có bên, giấy, phạm vi: mỗi dòng con một `op = 3`; xóa tính chất có lựa chọn, bộ ô: dòng con `op = 3`; xóa mã có giá trị tính chất: dòng `tab_attribute_value` `op = 3`. Bài canh: không `query(...).delete(`, `bulk_`, `execute(delete(` trên 13 bảng trong `app/` | như trên + `test_san_pham_p6_canh_cr816.py` | S |
| F8 | Bản 5 dòng, sửa lượng dòng 3 qua `PUT /lines` (gửi lại đủ 5): đúng **một** dòng `op = 2` (`tab_bom_line`, `qty`) | `test_san_pham_p6_nhat_ky_bang_cr816.py` | S |
| F9 (bản) | `object=bom`: dòng `bom_change` kèm dòng `tab_bom_line` của lượt đó; UB thấy giá trị; lập bản thay rồi xem lịch sử bản cũ: không thấy dòng của bản mới; thêm một dòng rồi xóa nó ở lượt sau: lượt sửa giữa (op 2) vẫn quy được về bản nhờ id học từ op 1 | `test_san_pham_p6_lich_su_cr816.py` | S |
| F9 (mã) | `object=product`: lưu tính chất: `product_attribute` kèm `tab_attribute_value`; thêm cặp mã: `product_supplier_code` kèm `tab_product_supplier_code` (người có cổng); đổi trạng thái: `product_status` kèm `tab_product` | như trên | S |
| F9 (nhiều cha một lượt, C2) | Một lượt `PUT /api/products/legal-name` cho HH9036, HH9037, HH9038: lịch sử HH9036 chỉ có dòng `tab_product` của HH9036. Một lượt lưu tính chất nhiều mã (hay duyệt cặp mã của hai mã): lịch sử mã 1 không có dòng con của mã 2. Một lượt sửa hai hồ sơ của hai tên pháp lý (dựng qua service trong cùng `request_id` giả): lịch sử tên 1 không có bên, giấy của tên 2 | như trên | S |
| F9 (đường) | `object` lạ 422; `id` không có 404; bản đã xóa cứng 404; U0 `object=bom` 403; UB `object=legal_name` 403; `before_id` ra đúng trang kế, `next_before_id` rỗng ở trang cuối; `limit` 201 422; `views=none` không có `formula_view`, `views=only` chỉ có nó; dòng hành động `request_id` rỗng: có mặt, `changes` rỗng; dựng 2.001 dòng thay đổi trong trang: `truncated = true`; số câu SQL trang 3 dòng bằng trang 50 dòng | như trên | S, M-D |
| F10 | UB mở `BDM_BTPR9001_01`: một `formula_view`, *mở chi tiết*; mở `BDM_HH9036_01` (chỉ bao bì, ruột): không ghi. Mở lại ngay: không ghi thêm (chống lặp); dựng dòng cũ 11 phút trước: ghi. Bung HH9036 mọi tầng: một dòng cho `BDM_BTPR9001_01`. Thẻ BTPR9001 với UB: ghi; U0: không ghi. Tra ngược NLT9001: ghi cho bản cha. In, xuất: ghi. 150 bản có công thức một lượt: đúng 100 dòng, dòng cuối *và 50 bản khác*, **một** câu `INSERT` (đếm câu). Bảy đường ghi trả `lines` (tạo, sửa, lưu dòng, lập bản thay, lên hiệu lực, đặt mặc định, hết hiệu lực): không ghi `formula_view`. Gọi `explode_bom` thẳng: không ghi. Giả lập `flush` lỗi: đường vẫn 200, `tab_change_log` của lượt vẫn ghi (phiên dùng tiếp được). `usage_profile` gom ngày không đếm `formula_view` | `test_san_pham_p6_xem_cong_thuc_cr816.py` | S |
| F10 (canh) | Mọi hàm route trong `modules/bom/*controller*.py` gọi `serialize_bom_detail`, `get_product_card`, `explode_bom`, `where_used` nằm trong `FORMULA_VIEW_ROUTES` hoặc `FORMULA_VIEW_EXEMPT`; tệp ngoài `modules/bom` nhập bốn hàm đó phải gọi `log_formula_views` hoặc có tên miễn; `test_bo_ma_hanh_dong_cr358` thấy `formula_view` qua `record_many` | `test_san_pham_p6_canh_cr816.py` | S |
| F12 | Hai người hai công ty gọi danh sách mã, danh sách định mức, danh sách tên pháp lý, B12, ô chọn nơi gia công: cùng tập id | `test_san_pham_p6_quyen_duong_cr816.py` | S |
| P6-07 | ULW gửi `{legal_status: 2}` (đổi): 200, ghi `product_status`; ULW gửi `{biz_status: 3, note}` (đổi): 403 nói thiếu quyền sửa sản phẩm; ULW gửi cả ba trường, chỉ `legal_status` khác hiện tại: 200; UPW gửi cả ba, `legal_status` giữ nguyên, `biz_status` đổi: 200; UPW đổi `legal_status`: 403 nói thiếu quyền pháp lý; người có cả hai đổi cả ba: 200; không khóa nào: 403 ở dependency. Bài P1 (`test_san_pham_p1_xoa_va_trang_thai_cr809.py`), P3 (`test_san_pham_p3_kiem_phap_ly_cr812.py:306`) sửa theo và xanh | `test_san_pham_p6_trang_thai_phap_ly_cr816.py` + hai bài cũ | S |

## 3. Bài canh

| Canh | Tệp | Bắt gì |
|---|---|---|
| Đường đọc giá trị nhật ký | `test_san_pham_p6_canh_cr816.py` | Tệp trong `app/` có `before_value`, `after_value`, `snapshot_json`, `serialize_change` ngoài danh sách trắng (phase-01 mục 3.3) |
| Chính sách đủ cột | như trên | Cột của `READ_GATED_COLUMNS` có thật trên model; `tab_bom`, `tab_bom_line` **không** còn trong `_table_field_denylist`; khóa cha dùng ở `parent_resolver` (`bom_id`, `product_id`, `source_id`, `legal_name_id`, `legal_record_id`) không nằm trong cột che lúc ghi hay lúc đọc của bảng đó |
| AI, xuất chung, xóa hàng loạt, đường ghi / người gọi ngoài của định mức | như trên | Mục 2 dòng F3 (AI), F3 (xuất chung), F7 (dòng con), F10 (canh) |
| BB-4 | `test_pham_vi_luat_bat_bien.py` | Controller mới không gọi phạm vi mà không khai |
| Độ dài ô chữ | `test_canh_do_dai_o_chu_cr538.py` | Schema mới có trần |
| Mã hành động | `test_bo_ma_hanh_dong_cr358.py` (`RECORD_FUNCS` thêm `record_many`) | `formula_view` có nhãn; sổ chỗ động không đổi |
| Đếm khóa | `test_pham_vi_khai_du_b07.py`, bài P4 | 97 không đổi |
| Mọi đường có gác, có mô tả | `test_san_pham_p6_quyen_duong_cr816.py` (khuôn `test_every_route_has_vietnamese_docstring_tag_and_permission_line` của P5) | Bảy đường mới và đường trạng thái mã: dependency `require` / `require_any`, docstring tiếng Việt, `tags` |

## 4. Ca MySQL

| # | Ca | Mong đợi |
|---|---|---|
| 1 | (M-R) đọc `prod_snap` | 0 vai `mfg_%`; số dòng quyền `bom`, `legal_name` theo mã vai trò |
| 2 | (M-S) `seed_prod.run()` hai lần trên `sp_p6_*` | Lần một thêm đúng bốn vai và đúng số dòng quyền; lần hai thêm 0; mọi vai có sẵn: số dòng và cờ quyền không đổi (so trước, sau từng dòng); không ngoại lệ |
| 3 | (M-S) sửa tay `mfg_manager` (bỏ một cờ) rồi chạy lại | Giữ bản sửa |
| 4 | (M-S) gỡ hẳn dòng `legal_name` của `mfg_bom_editor`, bật `SEED_FORCE_SYNC=true` chạy một lần | Dòng đó được chèn lại (hành vi đã ghi ở câu chờ chốt 2); các dòng còn lại không đổi |
| 5 | (M-D) đường lịch sử bản phổ biến (5.000 `formula_view`, 300 lượt sửa) và bản thưa trên 200.000 dòng nhật ký | Dưới 150 ms mỗi trang 50 (`views=all` và `views=none`); số câu SQL bằng ca (S); `EXPLAIN` câu `tab_audit_log` dùng chỉ mục (không quét ngược khóa chính), câu `tab_change_log` dùng `request_id`. Không đạt: làm ngoại lệ chỉ mục `(entity, entity_id, id)` (phase-01 mục 1) rồi đo lại |
| 6 | (M-D) che lúc đọc với `snapshot_json` kiểu JSON và `request_id` `BINARY(16)` của MySQL | Cùng kết quả ca F3 (nhật ký thay đổi) và F9 (nhiều cha một lượt) của (S) |
| 7 | (M-D) chống lặp `formula_view` với đồng hồ MySQL | Mở hai lần trong 10 phút: một dòng; dòng cũ đặt `created_at` lùi 11 phút: ghi thêm |
| 8 | Dọn | `DROP DATABASE sp_p6_*` (và `rv_*` nếu dùng) sau mỗi lượt; báo cáo ghi đã xóa |

Không có ca đồng thời: P6 không có luật ghi mới.

## 5. Lệnh chạy

```bash
docker compose exec -T api python -m pytest test/backend/test_san_pham_p6_*_cr816.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_san_pham_p1_xoa_va_trang_thai_cr809.py \
  test/backend/test_san_pham_p3_kiem_phap_ly_cr812.py test/backend/test_san_pham_p3_quyen_va_bang_cr812.py \
  test/backend/test_san_pham_p4_quyen_va_canh_cr814.py test/backend/test_san_pham_p4_xoa_va_bang_cr814.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_pham_vi_luat_bat_bien.py test/backend/test_pham_vi_khai_du_b07.py \
  test/backend/test_bo_ma_hanh_dong_cr358.py test/backend/test_canh_do_dai_o_chu_cr538.py test/backend/test_man_nhat_ky_he_thong_cr407.py \
  test/backend/test_lich_lam_viec_bo_ma_va_quyen.py test/backend/test_loai_ho_so.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_san_pham_p4_*_cr814.py test/backend/test_san_pham_p5_*_cr815.py -q --timeout=120
docker compose exec -T api sh -c "pip install -q ruff && python -m ruff check app"
docker compose exec -T api python scripts/kiem_san_pham_p6_mysql.py roles --db prod_snap
docker compose exec -T api python scripts/kiem_san_pham_p6_mysql.py seed --db sp_p6_1212
docker compose exec -T api python scripts/kiem_san_pham_p6_mysql.py history --db sp_p6_1212
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
```

Pytest chia nhóm như trên (trần bộ nhớ container `api`); không chạy cả `test/backend`. Bài `usage_profile` liên quan Q4 (chọn theo tên tệp có
`usage_profile` hay `cr641`) chạy thêm một lượt.

## 6. Kết quả chạy (12/12/2026)

Bài P6 (`test_san_pham_p6_*_cr816.py`, 12 tệp, gồm `ra_ma` cho các điểm N1 đến N5 và gợi ý): xanh. Bài canh liên quan (BB-4, B07, cr358, cr538, nhật ký hệ thống, bất biến phạm vi), bộ P1 đến P5, hồ sơ cách làm
việc (cr641), đồng bộ giao diện v2: xanh sau khi sửa ba bài P4 theo hành vi mới. Ruff `app` và hai script: 0 lỗi. (M) trên `sp_p6_1212` (đã xóa): seed hai lần,
vai sửa tay, `SEED_FORCE_SYNC` chèn lại dòng đã gỡ, che lúc đọc với JSON và BINARY(16), chống lặp theo đồng hồ MySQL, một câu chèn cho 100 dòng, đo đường lịch sử
(5,3 ms, `EXPLAIN` dùng chỉ mục): đạt. (M-R) chưa chạy theo chỉ đạo.
