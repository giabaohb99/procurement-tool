# Phase 03. Kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 12/12/2026 | anh Được (NSU231) | Đã lập trình đợt A và B (chưa commit), chờ agent rà mã; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-815-san-pham-p5-ma-theo-nha-cung-cap |

Thuộc [kế hoạch P5](plan.md). Dòng nghiệm thu theo [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md). P5 không có màn nên không có
kịch bản dùng thử của phòng.

| Ký hiệu | Nơi chạy |
|---|---|
| (S) | pytest SQLite, fixture `fk_db` bật khóa ngoài (`san_pham_p1_factory_cr809.py`) cộng tệp dựng dữ liệu `san_pham_p5_factory_cr815.py`. Không chứng minh được: khóa dòng, so chữ không phân biệt hoa thường của collation MySQL, cột sinh trên MySQL; (S) đạt **không** tính là xong các phần đó |
| (M-T) | `TestClient` của ứng dụng nối MySQL 8 thật (database tạm `sp_p5_<ngày>` hoặc `rv_*` chép từ `prod_snap`, xóa sau). Mỗi yêu cầu qua bước xác thực nên phiên đã đọc trước khi vào service |
| (M-W) | `kiem_san_pham_p5_mysql.py write --db sp_p5_<ngày>`: migration lên / lùi / lên, chèn thẳng SQL. Chỉ nhận tên bắt đầu `sp_p5_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị từ chối trước khi mở kết nối |
| (M-R) | `kiem_san_pham_p5_mysql.py measure --db <tên>`: chỉ đọc, phiên `READ ONLY`, chỉ in thời gian và số đếm |

Dữ liệu trong bài kiểm là **giả**: mã số 9 của `03-truy-xuat.py` (CHT9001, NAP9001 Cái; NLT9001 Kg; HH9036 Chai), thêm VTK9001 (trống đơn vị tồn),
HH9099 (ngưng); nhà cung cấp `NGC9001` *Nơi gia công A (giả)*, `NCC9002` *Nhà cung cấp B (giả)*, `NCC9003` (đã ngưng); mã bên họ `A-001`, `A-001-L`,
`A-002`. Không chép mã, tên, mã bên họ nào của sheet thật hay của khối `supplier_codes` trong tệp mẫu.

## 1. Dữ liệu dựng sẵn (`san_pham_p5_factory_cr815.py`)

| Thứ | Dựng |
|---|---|
| Đơn vị | Cái, Thùng (đếm / đóng gói); Gram (gốc), Kg (1.000), Tấn (1.000.000); ML (gốc), Lít (1.000) |
| Cặp mẫu B13 (đối chiếu `03-truy-xuat.py`) | CHT9001 với `NGC9001` mã `A-001` tình trạng 1, đã duyệt · NAP9001 với `NGC9001` mã `A-002` tình trạng 1, chờ duyệt · CHT9001 với `NGC9001` mã `A-001-L` tình trạng 2, đã duyệt |

Hai lối dựng: qua **service** (ca luật ghi) và chèn **ORM thẳng** (chỉ để dựng thứ service cấm, như hai cặp đã duyệt mơ hồ, rồi kiểm hàm đổi mã).

## 2. Hàm đổi mã (C22, hợp đồng cho Kho)

Tệp `test_san_pham_p5_doi_ma_cr815.py`, (S).

| # | Ca | Mong đợi |
|---|---|---|
| R1 | `resolve_supplier_item(NGC9001, "A-001")` | CHT9001, hệ số 1, đơn vị bên họ trống (B13-1) |
| R2 | `"A-002"` (cặp chờ duyệt) | `None`; bản nhiều mã ra `pending_only` (B13-2) |
| R3 | `"A-001-L"`, tình trạng 2 | CHT9001 (B13-3); `"A-001"` tình trạng 2: `not_found` (không lùi về 1, quyết 11) |
| R4 | `"A-001"` tình trạng 4 | CHT9001 (tra như 1) |
| R5 | `"  a-001 "` | CHT9001 (bỏ khoảng trắng, không phân biệt hoa thường); khóa kết quả giữ đúng chuỗi đưa vào |
| R6 | `""`, `"   "` | `empty_code` |
| R7 | Tình trạng 0, 5 | `bad_condition` |
| R8 | Cặp đã ngưng | `not_found` |
| R9 | Hai cặp đã duyệt cùng khóa trỏ hai mã (dựng ORM thẳng, giả dữ liệu cũ) | `ambiguous`, không chọn mã nào |
| R9b | Hai cặp đã duyệt khớp cùng đầu vào nhưng trỏ **cùng** một mã của mình: dựng ORM thẳng trên SQLite (khóa duy nhất của SQLite phân biệt hoa thường) `A-001` và `a-001`, cùng CHT9001, cùng `NGC9001`, tình trạng 1 | Khớp CHT9001, không `ambiguous` (đếm theo `product_id`, rà gợi ý 1) |
| R14 | Hỏi 3 mã và 600 mã (quá ngưỡng 500 của câu lọc `IN`) | Cùng kết quả cho các mã chung; mỗi lần một truy vấn |
| R10 | Cặp `Thùng` hệ số 24 (thùng 24 cái) | `conversion_factor` `Decimal("24")`, `supplier_unit_name` *Thùng*, `stock_unit_name` *Cái* |
| R11 | Cặp của VTK9001 (trống đơn vị tồn) | Khớp, `stock_unit_id` là `None` |
| R12 | Bản nhiều mã 2 và 500 đầu vào | Cùng số truy vấn (một) |
| R13 | Nhà cung cấp khác (`NCC9002`) với `"A-001"` | `not_found`: không lẫn nhà cung cấp |

Bài **hợp đồng cho Kho**: `SupplierItemMatch` và `SupplierItemMiss` có đúng các trường ở phase-01 mục 5 (tên, kiểu); `conversion_factor` là `Decimal`;
hàm không ghi gì (đếm câu `INSERT`, `UPDATE` bằng 0), không commit (chạy trong giao dịch người gọi mở rồi `rollback` vẫn sạch). Đối chiếu: chép ba
kiểm B13-1 đến B13-3 của `03-truy-xuat.py` thành bài kiểm, ra đúng kết quả.

## 3. Ca kiểm theo dòng nghiệm thu

| Dòng | Ca kiểm | Tệp | Nơi |
|---|---|---|---|
| C22 (mặc định) | Cặp đầu của bộ tự thành mặc định; cặp thứ hai không; bộ khác tình trạng có mặc định riêng. Đôn mặc định khi bộ còn một cặp chờ duyệt `id` nhỏ và một cặp đã duyệt `id` lớn: cặp **đã duyệt** nhận (rà gợi ý 2). Cặp có `note` đủ 500 ký tự rồi ngưng kèm ghi chú: 400 *dài quá 500 ký tự sau khi ghép*, không ghi gì (S và M-T: không 500); ngưng không ghi chú: 200; ghi chú ngưng 201 ký tự: 422 (rà N3). Đặt mặc định cặp thứ hai: cặp cũ mất cờ, không vấp khóa duy nhất, **kể cả khi cặp mới có `id` nhỏ hơn** (dựng ORM). Ngưng cặp mặc định: cặp chưa ngưng `id` nhỏ nhất nhận cờ; xóa cặp mặc định: như trên; bộ chỉ còn cặp ngưng: không ai có cờ. Đặt mặc định cặp đã ngưng: 400. Chèn thẳng hai dòng mặc định cùng bộ: cơ sở dữ liệu từ chối | `test_san_pham_p5_ghi_cr815.py` | S, M-W |
| C22 (thêm, sửa) | Trùng cặp (cùng mã bên họ, mã, nhà cung cấp, tình trạng): 400; khác hoa thường, khoảng trắng: 400 (S bằng chuẩn hóa; M-T qua API trên MySQL). Tình trạng 4: 422. Mã ngưng, nhà cung cấp ngưng khi thêm: 400; cặp cũ của mã nay ngưng sửa `note`: 200 kèm cảnh báo. Sửa `product_id`, `supplier_id`, `stock_condition`: không nhận (thân không có trường). Sửa `supplier_item_code` / `supplier_unit_id` / `conversion_factor` của cặp đã duyệt: về 1, `approved_at` trống; sửa `supplier_item_name`, `note`: giữ 2. Gửi lại y nguyên: không ghi, không nhật ký. Mã bên họ rỗng: lưu được, hai cặp rỗng cùng bộ: 400 | `test_san_pham_p5_ghi_cr815.py` | S, M-T |
| C22 (hệ số) | Bên họ Kg, đơn vị tồn Gram, không gửi hệ số: 1000; gửi 999: lưu, cảnh báo `factor_differs_from_units`. Bên họ Gram, đơn vị tồn Tấn: 0.000001; bên họ Gram, tồn của một mã đơn vị giả hệ số 10^9: 400 *chọn đơn vị khác* (ra 0). Thùng sang Cái gửi 24: không cảnh báo. Mã trống đơn vị: cảnh báo `product_no_stock_unit`. Hệ số 0, âm, 7 số lẻ, `NaN`, lớn hơn `999999999999.999999`: 422 | `test_san_pham_p5_ghi_cr815.py` | S |
| C22 (duyệt) | Duyệt cặp chờ: 2, có người và ngày duyệt. Duyệt cặp thứ hai trùng bộ *nhà cung cấp, mã bên họ, tình trạng* trỏ mã khác: 400 nêu mã đang chiếm, không ghi gì cả lô. Hai cặp trong **cùng lô** xung đột: 400. Cùng mã bên họ khác tình trạng: được. Cặp mã rỗng: duyệt được, không đụng ai. Lô có id đã duyệt: bỏ qua, đếm; id đã ngưng hay không có: 400. 501 id: 422. Chèn thẳng hai dòng đã duyệt mơ hồ: cơ sở dữ liệu từ chối (`uq_tab_psc_resolve`). Ngưng cặp đã duyệt rồi duyệt cặp kia: được. Mở lại cặp ngưng: 1, phải duyệt lại | `test_san_pham_p5_duyet_cr815.py` | S, M-W |
| C1 (phần cặp mã) | Có bật khóa ngoài: xóa mã có cặp (mọi trạng thái) qua **cả năm đường** (nút, xóa nhiều, CSV hạ xuống ngưng, Excel xóa dòng, hoàn tác lô): bị chặn, câu nói *cặp mã nhà cung cấp*. Xóa hết cặp rồi xóa mã: được | `test_san_pham_p5_xoa_va_khoa_cr815.py` | S, M-W |
| E8 (phần cặp mã) | Xóa nhà cung cấp có cặp qua nút, xóa nhiều, CSV (hạ ngưng), **dòng xóa Excel** (lỗi dòng nói *cặp mã nhà cung cấp*, không xóa; thêm ca nhà cung cấp còn **đơn mua hàng** cũng bị chặn ở Excel, quyết 15), hoàn tác lô: bị chặn, không 500. Xóa đơn vị là đơn vị bên họ: 400; sửa hệ số, nhóm của đơn vị đó: 400 (`unit_rules`); hoàn tác lô Đơn vị: từ chối cả lượt. Lỗi khóa ngoài lọt bộ đếm (gỡ tạm đăng ký trong bài) ở nút xóa nhà cung cấp: 400 hoặc câu chung, không 500 | `test_san_pham_p5_xoa_va_khoa_cr815.py` | S, M-W (một ca mỗi bảng cha) |
| Đơn vị tồn (quyết 13) | Mã có cặp chờ duyệt đổi đơn vị tồn Cái sang Thùng qua PATCH, CSV, Excel: 400 (Excel: lỗi dòng đó, các dòng khác vẫn ghi); cặp đã ngưng hết: đổi được; trống sang có: luôn được | `test_san_pham_p5_xoa_va_khoa_cr815.py` | S |
| F4 (phần cặp mã) | Người chỉ có `product.read`: 403 ở `GET /api/product-supplier-codes*`. Chỉ `bom.read`: 200 **có dòng** (không rỗng, quyết 20); chỉ `supplier.read`: 200 có dòng. Vai `dept_head` dựng theo `STD_ROLES` của `seed.py`: 200 có dòng (hệ quả đã nhận của câu chờ chốt 1, rà N4: bài đỏ là dấu hiệu ai đó đổi `_CATALOG_READ`, phải đọc lại câu chờ chốt). Thêm, sửa, xóa, đặt mặc định, ngưng, mở lại thiếu `product.write`: 403; duyệt thiếu `product.approve`: 403. `admin` đủ. Bài đếm khóa quyền vẫn 97; BB-4 xanh không miễn trừ, có kiểm chuỗi `apply_scope` / `get_scoped` trong **từng** tệp `controller.py`, `action_controller.py` (rà N5) | `test_san_pham_p5_quyen_va_canh_cr815.py` | S |
| A3 đến A5, A8, A14 (phần cặp mã) | (S) soi model: năm cột chuẩn, khóa ngoài RESTRICT, ba khóa duy nhất và chỉ mục `status` đúng tên, hai cột sinh `persisted=False`, không có chỉ mục `(product_id, supplier_id)` thừa. Bộ mã `SupplierCodeStatus` 1 đến 3 khai, đăng ký, `statuses.ts` sinh lại không lệch. Độ dài: mã bên họ 101, tên 256, ghi chú 501: 422; khai schema ở `test_canh_do_dai_o_chu_cr538.py`. Bài soi mã: không `db.flush()` / `db.commit()` trần, không `query.delete()` trong `app/modules/product_supplier_code/` | `test_san_pham_p5_quyen_va_canh_cr815.py` | S, M-T (chuỗi dài hơn cột) |
| A1, A4, A5, A9, A10 | (M-W) `SHOW TABLES`, `KEY_COLUMN_USAGE`, `SHOW INDEX` khớp phase-01 mục 3; `SHOW TABLE STATUS` và `information_schema.COLUMNS` cho collation `utf8mb4_unicode_ci` kể cả khi database tạm dựng với mặc định `utf8mb4_0900_ai_ci`; bảng dựng sẵn sai collation thì bước 2 sửa; lên, lùi, lên trên `procurement` và bản sao `prod_snap`; chạy hai lần liền; **dừng sau bước 1** rồi chạy lại; DB dựng bằng `create_all` + `stamp` lùi được; `--autogenerate` sau khi lên không sinh dòng nào chạm bảng mới; giữ giao dịch đọc `tab_supplier` rồi chạy migration: lỗi 1205 sau khoảng 60 giây, không treo | `kiem_san_pham_p5_mysql.py` | M-W |
| Collation (M, rà N2) | Kết quả mong đợi là bảng đo ở phase-01 mục 4.1. Qua API: `A-001` rồi `a-001`, `Á-001`, `A-001 ` (khoảng trắng cuối), `A-001` + khoảng trắng không ngắt: 400 cả bốn. `D-1` rồi `Đ-1` (và chiều ngược): **cả hai lưu được** (hai mã khác nhau ở cả collation lẫn hàm), hàm đổi mã phân biệt được. `A-001` + U+200B: schema bỏ ký tự vô hình nên lưu thành `A-001` và vấp trùng: 400 câu rõ của service. Chèn thẳng SQL `A-001` + U+200B (lách schema) rồi duyệt hai cặp đó cho hai mã: khóa duy nhất bắt, 400 câu chung, không 500. So hàm `normalize_item_code` với `SELECT 'x' = 'y' COLLATE utf8mb4_unicode_ci` trên đủ các cặp của bảng: khớp hết | `kiem_san_pham_p5_mysql.py` | M-T |
| Danh sách (B13 lõi) | Mỗi bộ lọc một ca (`supplier_item_code` đúng và đầu mã; `%`, `_` trong chữ tìm được thoát; chữ một ký tự bỏ qua); mọi khóa xếp khai được đều xếp được (bài *mọi khóa cột đều xếp được*), ô trống xuống cuối cả hai chiều, khóa phụ `id`, khóa lạ 422; mặc định theo mã nhà cung cấp rồi mã bên họ; cột người duyệt có tên | `test_san_pham_p5_doc_cr815.py` | S |
| Nhật ký | Thêm, sửa có đổi, đặt mặc định, ngưng, mở lại, xóa: một dòng `product_supplier_code` ở **cấp mã** (entity `product`) sau commit; gửi y nguyên: không dòng; duyệt một lô ba cặp của hai mã: hai dòng. Nhật ký thay đổi có dòng của `tab_product_supplier_code` kèm giá trị cũ và mới. `record` ném lỗi sau commit: yêu cầu vẫn 200, có dòng log. `test_bo_ma_hanh_dong_cr358.py` xanh | `test_san_pham_p5_ghi_cr815.py` | S |
| Bài canh flush | `flush_or_conflict` bắt khóa duy nhất ở bước đổi cờ mặc định (dựng ORM thẳng để vấp): 400, phiên đã `rollback` | `test_san_pham_p5_quyen_va_canh_cr815.py` | S |
| Số truy vấn | Làm nóng bộ nhớ đệm cấu hình, quyền **trước** phần đếm. Danh sách 5 và 50 dòng: cùng số; duyệt 2 và 200 id: cùng số câu đọc; chi tiết: cố định | `test_san_pham_p5_doc_cr815.py` | S |
| E4, E5 | Bộ P1 đến P4, nhà cung cấp, nhập danh mục, Kho đã có không đỏ thêm (lệnh mục 5) | bộ có sẵn | S |
| Script (M) | `write --db sp_thu` / `procurement` / `prod_snap`: thoát lỗi trước khi mở kết nối ghi; `measure`: mọi câu trong phiên `READ ONLY` (thử chèn phải lỗi 1792); `_ALLOWED` của bài P1 có tên script nếu chèn `tab_product` bằng SQL thô | `test_san_pham_p5_quyen_va_canh_cr815.py` (phần kiểm tên); `kiem_san_pham_p5_mysql.py` | S, M-R |

## 4. Đồng thời (M-T, qua `TestClient`, hai luồng, mỗi luồng một phiên đã xác thực)

| # | Ca | Mong đợi | Đối chứng (bản thử tắt, phải **đỏ**) |
|---|---|---|---|
| 1 | Cùng lúc duyệt hai cặp chờ cùng *nhà cung cấp, mã bên họ, tình trạng*, khác mã của mình | Một 200, một **400 hoặc 409** (1213 ra 409 theo quyết 17); cơ sở dữ liệu chỉ một cặp đã duyệt | Migration bản thử bỏ `uq_tab_psc_resolve`, tắt đọc khóa ở bước 2: ra hai cặp đã duyệt trong 6 vòng chạy |
| 1b (rà N1) | Cùng lúc duyệt hai cặp chờ của cùng nhà cung cấp, **mã bên họ khác nhau**; thêm biến thể mỗi luồng một lô 200 cặp không giao nhau (giả P7) | **Cả hai 200**, 10 vòng chạy không vòng nào ra 409 | Bản thử dùng câu khóa dải cả nhà cung cấp (bản 0.1): ra 1213 / 409 |
| 2 | Cùng lúc thêm hai cặp đầu tiên của cùng một bộ | Không 500 (409 do 1213, hay 400 do khóa duy nhất); đúng một dòng mặc định | Thay `flush_or_conflict` bằng `flush` trần: 500 |
| 3 | Cùng lúc đặt mặc định hai cặp khác nhau của cùng bộ | Đúng một mặc định, không 500 | Tắt đọc khóa dòng đang mặc định: 500 vì khóa duy nhất |
| 4 | Xóa mã song song với thêm cặp của mã đó | Chấp nhận: (xóa 200, thêm 400 khóa ngoài) hoặc (xóa 400 *đang dùng*, thêm 200) hoặc một bên 409 (1213); không 500; cuối cùng không có cặp mồ côi | |
| 5 | Ngưng cặp mặc định song song với thêm cặp mới cùng bộ | Chấp nhận: hai 200, hoặc một 200 và một 409 (1213); không 500; bộ có **tối đa một** mặc định, và có đúng một nếu còn cặp chưa ngưng | |

## 5. Lệnh chạy

```bash
docker compose exec -T api python -m pytest test/backend/test_san_pham_p5_*_cr815.py -q --timeout=120
# Canh chung và bộ đã có (chia nhóm, không quét cả test/backend):
docker compose exec -T api python -m pytest test/backend/test_pham_vi_khai_du_b07.py test/backend/test_pham_vi_luat_bat_bien.py \
  test/backend/test_pham_vi_duong_vong.py test/backend/test_canh_do_dai_o_chu_cr538.py test/backend/test_bo_ma_hanh_dong_cr358.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_san_pham_p1_*_cr809.py test/backend/test_san_pham_p4_*_cr814.py \
  test/backend/test_import_catalog.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend -q --timeout=120 -k "supplier or ncc"     # cụm nhà cung cấp
docker compose exec -T api sh -c "pip install -q ruff && python -m ruff check app"
docker compose exec -T erp npm run typecheck && docker compose exec -T erp npm run lint
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
```

(M): tạo database `sp_p5_<ngày>` từ `prod_snap`; `python -m scripts.kiem_san_pham_p5_mysql write --db sp_p5_<ngày>` (migration, ca M-W, ca M-T
mục 4, ca collation); `python -m scripts.kiem_san_pham_p5_mysql measure --db sp_p5_<ngày>` (hàm đổi mã 2.000 mã trên 5.000 cặp tổng hợp dưới
200 ms; danh sách trang 50 dưới 100 ms); xóa database tạm. Kết quả dán vào `reports/` (chỉ thời gian và số đếm).
