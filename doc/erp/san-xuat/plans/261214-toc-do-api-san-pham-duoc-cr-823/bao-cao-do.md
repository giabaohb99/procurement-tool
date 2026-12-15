# Báo cáo đo tốc độ API phần Sản phẩm (duoc-CR-823)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | duoc | Hiệu lực (đo hiện trạng) | duoc-CR-823 |

Ngày đo 14/12/2026, nhánh `feature-product`, đo HIỆN TRẠNG (không có trước / sau). Chưa sửa mã nghiệp vụ, chưa thêm migration, chưa commit.

## 1. Cách đo và giới hạn

- MySQL 8.0.46 thật, database tạm `rv_perf_cr823` (dựng bằng `mysqldump --no-data` từ `procurement` rồi `alembic upgrade head` tới `gopfv821`). Dữ liệu tổng hợp mã giả `ZZPERF*`, không chép dữ liệu thật; chỉ ĐỌC `sp_thu` để lấy phân bố (14.551 mã: 7.365 loại 1, 687 loại 2, 5.502 loại 4; 9 thương hiệu; 84 nhóm; 4.358 bản; 24.624 dòng định mức). Đã xóa database tạm sau đo; cờ `slow_query_log` của máy chủ MySQL đã bật tạm để soi rồi trả về như cũ.
- Hai quy mô: **30.000 mã** (gấp ~2 lần P7) và **60.000 mã** (gấp ~4 lần). Ở 60.000 mã: 18.000 bản định mức, 151.000 dòng, 20.000 cặp mã nhà cung cấp (một nhà cung cấp giữ ~1.000 cặp), 330.000 giá trị tính chất, 1.300 hồ sơ pháp lý, 2.600 giấy, 100.000 dòng nhật ký, 300.000 dòng thay đổi, 30.000 phiên xem công thức (6.000 trên một bản nóng). Bản nóng có 100 dòng; 300 chuỗi 3 tầng; một mã chai nằm trong ~25% số bản.
- Đo qua `TestClient` trong tiến trình (đi hết middleware, `require()`, `apply_scope`, `get_perm_profile`; chỉ thay `get_current_user` bằng người thử có vai trò thật; mạng và giải mã token không tính). Mỗi ca 30 lời gọi tham số khác nhau, hai lượt: lạnh (tham số mới) rồi nóng (lặp lại). Bộ đệm InnoDB cả hai lượt đã ấm sau khi nạp dữ liệu, nên "lạnh" chỉ là lạnh theo tham số, không phải lạnh đĩa. Số câu SQL là số `SELECT` đếm bằng sự kiện `before_cursor_execute`.
- Đo đồng thời: uvicorn thật (2 tiến trình, như `start.prod.sh`), token phiên thật, 20 và 50 luồng đọc không nghỉ (vòng kín) 25 giây. Máy khách chạy cùng container, nên số phía máy khách hơi bi quan.
- Môi trường: Docker trên Mac; container db bị trần `cpus: 2`, `mem_limit 1g`, `innodb_buffer_pool_size` 256 MB. Số tuyệt đối trên VPS khác sẽ khác; số TƯƠNG ĐỐI và hình dạng (quét toàn bảng, sắp xếp 60.000 dòng) thì giữ nguyên.
- Không đo được: render bảng 200 dòng trong trình duyệt thật (không có trình duyệt tự động trong phiên này); số lượt gọi API khi mở trang chi tiết chỉ soi theo mã (mục 6).

Tệp đo: `backend/scripts/kiem_toc_do_san_pham_cr823*.py` (dữ liệu, ca đo, chỉ mục, số câu, đồng thời).

## 2. Bảng số đo từng đường (ms, nóng; "p95" lấy từ 30 lời gọi)

Mục tiêu: danh sách, lọc, tìm p95 < 300 ms ở gấp 2 thật; thẻ, chi tiết < 100 ms; số câu SQL cố định.

| Mã | Đường | 30k p50 | 30k p95 | 60k p50 | 60k p95 | Số SQL | Đạt |
|---|---|---|---|---|---|---|---|
| P01 | `GET /api/products` mặc định Thu mua, 20 dòng | 10 | 12 | 12 | 12 | 3 | đạt |
| P02 | list 50 dòng, trang sâu 400 đến 430 | 25 | 26 | 25 | 26 | 3 | đạt |
| P03 | list `item_role=4` | 23 | 26 | 12 | 36 | 3 | đạt |
| P04 | list xếp theo 15 cột x 2 chiều | 36 | 67 | 59 | **146** | 3 | đạt, dốc theo số mã |
| P05 | tìm `search=` (30 từ khóa) | 28 | 56 | 44 | 95 | 2-3 | đạt, dốc |
| P06 | tìm `search=` kèm loại mã mặc định | 30 | 53 | 37 | 81 | 2-3 | đạt |
| P07 | lọc `is_active` + `item_role` + `item_group` | 24 | 27 | 31 | 34 | 3 | đạt |
| P08 | lọc `unit` + `name` (LIKE) | 38 | 45 | 48 | 55 | 3 | đạt |
| P09 | lọc `hh_code` (LIKE) | 28 | 31 | 48 | 49 | 2-3 | đạt |
| P10 | lọc `name__contains` | 19 | 21 | 26 | 34 | 3 | đạt |
| P11 | lọc `brand_id` / `biz_status` | 12 | 13 | 14 | 14 | 3 | **KHÔNG CÓ LỌC** (mục 3.1) |
| P12 | list `page_size=5000` | 299 | 438 | 296 | 436 | 3 | **không đạt** |
| P13 | `GET /api/products/{id}` | 5 | 7 | 5 | 5 | 1 | đạt |
| P14 | `GET /api/products/export/csv` (toàn bộ, không phân trang) | 777 | 815 | 1.552 | 1.688 | 1 | **không đạt**, tuyến tính |
| C01 | thẻ sản phẩm đủ quyền | 8 | 11 | 12 | 14 | 16-22 | đạt (số câu có dao động, mục 3.5) |
| C02 | thẻ thiếu `bom.read` | 8 | 9 | 7 | 8 | 4-6 | đạt |
| C03 | `/products/{id}/attributes` | 8 | 10 | 7 | 10 | 5 | đạt |
| C04 | `/api/attributes` | 14 | 17 | 13 | 15 | 2 | đạt |
| B01 | `GET /api/boms` 20 dòng | 16 | 16 | 22 | 26 | 6 | đạt |
| B02 | list bản trang sâu + `status=3` | 20 | 20 | 17 | 20 | 6 | đạt |
| B03 | list bản xếp 6 khóa | 18 | 27 | 24 | 42 | 6 | đạt |
| B04 | list bản `q=` | 13 | 15 | 19 | 23 | 6 | đạt |
| B05 | list bản lọc mặc định / mục đích | 13 | 14 | 15 | 16 | 6 | đạt |
| B06 | list bản của một mã | 7 | 8 | 7 | 7 | 5-6 | đạt |
| B07 | where-used mã chai (~25% bản, ~4.500 dòng) | 17 | 19 | 17 | 19 | 4 | đạt |
| B08 | where-used mã thường | 5 | 6 | 5 | 6 | 2-4 | đạt |
| B09 | chi tiết bản 100 dòng | 16 | 17 | 17 | 20 | 12 | đạt |
| B10 | chi tiết bản thường | 9 | 11 | 9 | 11 | 11-15 | đạt |
| B11 | bung 3 tầng | 15 | 17 | 17 | 21 | 11 | đạt |
| B12 | bung bản 100 dòng | 16 | 17 | 17 | 18 | 11 | đạt |
| B13 | `formula-view-stats` bản nóng 6.000 phiên | 68 | 71 | 68 | 78 | 6 | đạt, nhưng DB quét hết bảng phiên (mục 3.4) |
| S01 | cặp mã mặc định (không lọc) | 67 | 74 | 123 | **303** | 5 | đạt ở 10.000 cặp, **không đạt ở 20.000** |
| S02 | cặp CHỜ DUYỆT toàn hệ | 20 | 21 | 33 | 34 | 5 | đạt |
| S03 | cặp xếp 8 khóa | 33 | 53 | 54 | 97 | 5 | đạt |
| S04 | cặp `q=` + mã bên họ | 22 | 32 | 36 | 59 | 2-5 | đạt |
| S05 | cặp theo `supplier_id` | 8 | 10 | 10 | 11 | 5 | đạt |
| S06 | cặp `q=` giữa chuỗi | 27 | 35 | 48 | 55 | 2-5 | đạt |
| R01 | `resolve_supplier_items` 500 mã (gọi thẳng) | 5 | 6 | 6 | 7 | 1 | đạt |
| L01 | tên pháp lý | 8 | 9 | 8 | 9 | 4 | đạt |
| L02 | tên pháp lý `q=` | 7 | 8 | 7 | 8 | 4 | đạt |
| L03 | giấy sắp hết hạn | 16 | 17 | 16 | 17 | 5 | đạt |
| L04 | ma trận nơi được phép (3.900 dòng phạm vi nhà cung cấp) | - | - | 36 | 42 | 2 | đạt |
| L05 | ô chọn nơi gia công | 5 | 5 | 5 | 5 | 1 | đạt |
| H01 | lịch sử bản nóng (5.000 dòng xem) `views=all` | 9 | 9 | 9 | 13 | 7 | đạt |
| H02 | lịch sử bản nóng `views=none` | 10 | 11 | 11 | 13 | 4 | đạt |
| H03 | lịch sử mã thường | 6 | 7 | 6 | 9 | 2-4 | đạt |
| D01-D05 | danh mục ô chọn (nhóm, đơn vị, thương hiệu, nhà cung cấp 1.000) | 5-24 | 6-25 | 5-24 | 6-25 | 2 | đạt |
| A01 | lọc tính chất một lựa chọn (gọi thẳng service, chưa có đường API) | 4 | 4 | 5 | 6 | 3 | đạt |
| A02 | lọc khoảng số | 4 | 4 | 6 | 6 | 3 | đạt |
| A03 | lọc có / không | 7 | 7 | 12 | 14 | 3 | đạt |
| A04 | ba điều kiện AND | 3 | 4 | 4 | 4 | 3 | đạt |

Ghi chú: ở mức đo 3 và 20 luồng đồng thời các số này KHÔNG giữ được (mục 4). Đường lịch sử, định mức, pháp lý, cặp mã đều nằm dưới 100 ms ở mọi quy mô thử, trừ S01 ở 20.000 cặp.

Số câu SQL cố định theo cỡ trang: `/api/products` 3 câu ở cỡ trang 5, 20, 50, 200 (lần đầu 6 do nạp hồ sơ quyền, bộ đệm quyền 60 giây); `/api/boms` 6; `/api/product-supplier-codes` 5; `/api/legal-names` 4; giấy sắp hết hạn 5; ma trận nơi được phép 2. Bản 100 dòng 12 câu, bản ~8 dòng 11 đến 15 câu: không tăng theo số dòng.

## 3. Phát hiện (có bằng chứng)

### 3.1 Danh sách sản phẩm KHÔNG lọc được theo nhiều cột P1 đến P3 (lỗi chức năng, ảnh hưởng "lọc nhanh")

`FILTERABLE = [code, name, item_group, unit, hh_code, hh_name, is_active, item_role]`. Đã thử gửi từng tham số: `brand_id`, `biz_status`, `legal_status`, `design_status`, `item_group_id`, `legal_name_id`, `stock_unit_id`, và dạng `brand_id__eq`: `total` vẫn 30.000, không lọc gì, không báo lỗi. Hậu quả: màn không thể lọc theo thương hiệu, nhóm (id), trạng thái sử dụng / thiết kế / pháp lý, tên pháp lý. Các cột này ĐÃ có chỉ mục: thử SQL tương đương trên 60.000 mã chạy 0,1 đến 2 ms (mục 5.2), nên chỉ thiếu phần mở tham số, không thiếu chỉ mục.

Hai lỗi liên quan cùng hàm `apply_filters`:
- `?item_role=1,2` được `validate_item_role_params` chấp nhận nhưng bị `apply_filters` âm thầm BỎ QUA (cột số chỉ nhận số nguyên đơn): kết quả = tất cả loại (30.000). Dạng đúng hiện là `item_roles=1,2` (16.427 dòng).
- `?item_group=Nhóm hàng thử 3` là LIKE `%...%` trên chữ: trả 4.031 dòng (khớp cả "Nhóm hàng thử 30..39"), đúng ra ~357. Giao diện đang lọc nhóm bằng chữ này (`product-crud.tsx` nguồn `valueKey: 'name'`).

### 3.2 Hai đường chi phí tuyến tính theo số mã

- **Sắp xếp theo cột (P04)** và **trang đầu khi lọc `item_role`**: `ORDER BY CASE ... TRIM(col) ...` làm mọi sắp xếp theo cột chữ thành `Using filesort` trên toàn bảng. 60.000 mã: ~84 ms một câu `SELECT *` trang 50 (tên, đơn vị), 63 ms (mã HH). Thử viết lại "nối hoãn" (chọn `id` đã xếp trước, lấy dòng sau): còn 47 ms và 32 ms. Cột số NOT NULL (vd `item_role`) bỏ `CASE` không đổi gì (39,6 và 39,8 ms): chi phí nằm ở filesort, không ở `CASE`.
- **Tìm chữ (P05, P06)**: 5 điều kiện `LIKE '%...%'` (mã, tên, mã HH, tên HH, `search_text`), không chỉ mục nào dùng được. Từ khóa hiếm (`zzperf059999`): 56 ms câu trang + 36 ms câu đếm ở 60.000 mã. Từ khóa phổ biến: câu trang 1 đến 5 ms (dừng sớm sau 20 dòng) nhưng câu đếm vẫn 32 đến 38 ms. Cột `search_text` ĐÃ chứa mã, tên, tên hóa đơn, mã HH, tên HH (bỏ dấu) và collation `utf8mb4_unicode_ci` không phân biệt dấu / hoa thường: thử chỉ giữ MỘT điều kiện trên `search_text` thì 45 ms và 21 ms (từ khóa hiếm), phổ biến 4 ms và 18 ms: gần một nửa, cùng kết quả khi `search_text` đã dựng đủ cho mọi dòng (chưa kiểm dữ liệu thật: xem câu hỏi 2).
- **Không có chỉ mục tìm chữ khả thi**: thử `FULLTEXT ... WITH PARSER ngram` trên `search_text` (dựng 2,8 s; có `innodb_ft_enable_stopword = 0` như luật bẫy từ dừng): từ khóa hiếm 77 ms và đếm 67 ms, CHẬM hơn LIKE; chỉ nhanh hơn ở từ phổ biến ("nap" đếm 8,5 ms so với 32 ms). Kết luận: không làm FULLTEXT cho danh sách mã ở quy mô này. Tìm theo đầu mã dùng được chỉ mục `code`: `code LIKE 'ZZPERF0599%'` 0,7 ms.

### 3.3 Danh sách cặp mã nhà cung cấp theo thứ tự mặc định (S01)

Thứ tự mặc định `supplier.code, supplier_item_code` (kèm `CASE` ô trống cuối và `id`) nối 3 bảng rồi `Using temporary; Using filesort` trên toàn bộ cặp. 10.000 cặp: 67 ms; 20.000 cặp: 123 ms p50, p95 303 ms (vượt mục tiêu). Thử bỏ `CASE`, bỏ khóa phụ `id`, `STRAIGHT_JOIN`: 48 ms xuống 34 đến 40 ms, vẫn filesort (chỉ mục `uq_tab_psc_pair` bắt đầu bằng `supplier_id`, không phải `supplier.code`). Trang sâu (offset 15.000) 122 đến 143 ms. Nếu số cặp thật là "hàng nghìn" (vài nghìn) thì không phải vấn đề; chỉ là điểm nóng khi vượt ~15.000 cặp.

### 3.4 `formula-view-stats` quét hết bảng phiên

B13: 68 ms ở 30.000 phiên (6.000 phiên của bản). EXPLAIN: bảng dẫn xuất `nxt` đọc toàn bộ `ix_fvs_user_started` (30.016 dòng) cho mọi người từng xem bản trong kỳ; câu con `DISTINCT user_id` quét toàn bảng (`ALL`, 30.016). Chi phí tuyến tính theo tổng số phiên, kỳ tối đa 450 ngày: 300.000 phiên ước ~0,7 s (suy ra, chưa đo). Đường chỉ cho người duyệt, tần suất thấp.

### 3.5 Đường ĐỌC có ghi dữ liệu

- Thẻ sản phẩm (C01), chi tiết bản (B09, B10), bung lượng (B11, B12), where-used: gọi `log_detail_views` / `log_lines_views` ghi dòng `formula_view` vào `tab_audit_log` (SAVEPOINT, `SELECT now()`, chống lặp 10 phút). Vì thế số câu của thẻ đầy đủ là 16 đến 22 thay vì 4 đến 6 như thẻ thiếu `bom.read`. Mỗi lượt xem là một giao dịch ghi (có dao động số câu 11 đến 15 giữa các lượt vì chống lặp).
- Middleware `request_middleware` ghi MỘT dòng `tab_request_log` cho MỌI lượt GET (đo: 14.923 dòng GET trong phiên đo) kèm bắt và phân tích thân phản hồi. Một người dùng đo ngoài: tắt ghi cho GET chỉ bớt 2 ms mỗi lượt ở một luồng (13,4 xuống 10,9 ms). Nhưng xem mục 4: dưới tải đồng thời, `COMMIT` là mục tốn thời gian lớn nhất.

## 4. Đo đồng thời (HTTP thật, 60.000 mã)

Bộ truy vấn hỗn hợp theo trọng số: 30% list mã, 15% tìm chữ, 10% xếp theo cột, 10% thẻ, 10% list bản, 5% where-used, 10% list cặp mã, 5% lịch sử, 5% giấy sắp hết hạn.

| Số luồng | Thông lượng | p50 tổng | p95 tổng | p99 | Lỗi |
|---|---|---|---|---|---|
| 1 | 25 lời gọi/s | 18 ms | 109 ms | 123 ms | 0 |
| 20 | 29 đến 35/s | 392 đến 492 ms | 1.403 đến 2.504 ms | 3.2 đến 3.7 s | 0 |
| 50 | 33/s | 894 ms | 4.717 ms | 6.5 s | 0 |

- Thông lượng KHÔNG tăng theo số luồng: đã bão hòa ở ~30 đến 35 lời gọi/s. `docker stats` giữa lượt: **db 218% CPU (trần 2 CPU), api 69%** ⇒ nút cổ chai là CPU của MySQL, không phải Python, không phải khóa. `Max_used_connections` 51 (bể kết nối 10+15 mỗi tiến trình, trần 151) và 0 lỗi, không có lỗi hết chỗ trong bể.
- Nhật ký chậm (câu > 15 ms, 20 luồng, 20 giây, tổng 127 s thời gian câu): `COMMIT` 28,6 s (239 lần, trung bình **120 ms** mỗi lần); câu danh sách cặp chờ duyệt xếp mặc định 18,3 s (37 lần, 496 ms); `item_role=? ORDER BY id DESC LIMIT offset` 13,8 s (68 lần, 203 ms; 16.000 dòng duyệt mỗi lần); danh sách mã (đếm) 19,7 s (105 lần, 188 ms); tìm chữ 8,3 s (31 lần); mỗi câu xếp theo cột chữ 0,6 đến 1 s (60.050 dòng duyệt, sắp xếp 60.000). `COMMIT` chậm do ghi nhật ký mỗi lượt GET và dấu *xem công thức* đồng loạt, fsync dồn trên Docker Mac; ở VPS có đĩa khác sẽ khác (chưa đo).
- Diễn giải: 20 luồng đọc liên tục không nghỉ tương đương hàng trăm người dùng thao tác thật (mỗi người vài giây một lượt). Với 20 đến 100 người dùng nội bộ, tải thực nhỏ hơn nhiều. Nhưng thông lượng trần ~30 lời gọi/s cho thấy chỉ cần ~10 người bấm tìm hoặc xếp cột cùng một lúc, p95 đã chạm hàng trăm ms, vì mỗi câu xếp / tìm ăn ~40 đến 90 ms CPU của một trong 2 lõi.

## 5. EXPLAIN các câu chậm

### 5.1 Xếp theo cột chữ (60.000 mã)
`tab_product | type ALL | rows 29663 (30k) | Using filesort`. Mỗi sắp xếp đọc cả bảng, mỗi dòng rộng (`search_text` 1.200 ký tự, tên, mô tả).

### 5.2 Lọc theo cột có chỉ mục nhưng API chưa mở (câu tương đương, 60.000 mã, ms)
| Điều kiện | trang 50 | COUNT | Chỉ mục |
|---|---|---|---|
| `brand_id=3 AND item_role=4` | 0,3 | 0,2 | `ix_tab_product_brand_role` |
| `item_group_id=5 AND is_active=1` | 0,2 | 0,1 | `ix_tab_product_group_active_code` |
| `biz_status=2` | 1,8 | 0,5 | `ix_tab_product_biz_design` |
| `design_status=3 AND biz_status=1` | 1,0 | 1,4 | `ix_tab_product_biz_design` |
| `legal_name_id IS NOT NULL` | 19,5 | 0,6 | `ix_tab_product_legal_name` |
| `legal_status=1` | 1,1 | 11,4 | KHÔNG có; thêm `(legal_status, id)` thử tạm: 1,1 và 1,7 |

### 5.3 Chỉ mục đã có đang dùng tốt
Danh sách mặc định: `ix_tab_product_role_active_code` (range, covering cho đếm). Định mức: `ix_tab_bom_line_component`, `ix_tab_bom_line_bom_no`, `uq_tab_bom_product_version`, `ix_tab_bom_updated_at` (thứ tự mặc định đi ngược chỉ mục 0,8 ms). Lịch sử: `ix_tab_audit_log_entity_id`, `ix_tab_change_log_request_id` (phân vùng). Tính chất: `uq_tab_attribute_value_key`, `ix_tab_attribute_value_opt`, `ix_tab_attribute_value_num`. Cặp mã: `uq_tab_psc_pair` (500 mã `IN`), `ix_tab_psc_status`. Không có bảng nào quét toàn bộ khi lọc theo cột có chỉ mục.

### 5.4 Cỡ dữ liệu ở 60.000 mã
`tab_product` 13,5 MB dữ liệu + 18,6 MB chỉ mục; `tab_attribute_value` 29,6 + 67,1 MB (330.000 dòng); `tab_change_log` 28,6 + 93,6 MB (300.000); `tab_bom_line` 17,5 + 21,6 MB. Tổng ~330 MB, vừa vặn trong buffer pool 256 MB của bản dev; prod cần kiểm cỡ buffer pool (chưa biết).

## 6. Giao diện (soi mã, không đo trình duyệt)

- Danh sách mã dùng `CrudListPage` + `useCrudList`: `placeholderData: keepPreviousData` (có), ô tìm debounce 350 ms qua `useUrlSearchParam` (có), `usePageResetOnFilterChange` về trang 1 khi đổi lọc (có), phân trang phía máy chủ 20 dòng mặc định (10 / 20 / 50 / 100 chọn được; trần 100 dòng nên không có nguy cơ vẽ 5.000 dòng trên bảng danh sách), `staleTime` mặc định 30 giây (`query-client.ts`), `refetchOnWindowFocus: false`. Danh mục ô chọn (`useCrudOptions`) `staleTime` 5 phút.
- Ô chọn mã ở Thu mua và Kho gọi `/api/products?page_size=30&search=...&is_active=true` mỗi lần gõ (sau debounce): đây là đường được gọi NHIỀU NHẤT, và mỗi lần chạy CẢ câu đếm (17 đến 38 ms ở 60.000 mã) dù ô chọn không dùng `total`.
- Trang chi tiết mã mở tab Radix: `TabsContent` chỉ dựng tab đang xem, nên mở trang chi tiết gọi `GET /api/products/{id}` rồi chỉ gọi thêm cho tab đang mở: tab Định mức 2 lượt (`/api/boms?product_id=..&page_size=200` `staleTime` 5 phút, rồi `/api/boms/{id}` bản đang chọn `staleTime` 5 phút) + nhịp `formula-view-sessions` mỗi 30 giây khi tab hiện; tab Mã nhà cung cấp 1 lượt (`staleTime` 30 giây mặc định); tab Lịch sử 1 lượt (`useInfiniteQuery`, `staleTime` 30 giây, `limit` 50). Không thấy bắn dồn nhiều lượt khi mở trang.
- Không đo: thời gian vẽ 200 dòng bảng. `shared/data-table` không có ảo hóa; với trần 100 dòng/trang chưa phải điểm nghẽn.

## 7. Bộ nhớ đệm hiện có (đối chiếu)

`get_perm_profile` (`_PERM_CACHE` 60 giây trong tiến trình, gọi `perm_cache_clear` khi sửa quyền); `core/report_cache.py` (middleware ASGI, Redis, chỉ danh sách trắng `/summary`, khóa theo `sha256(token)` nên cache từng phiên, TTL `REPORT_CACHE_TTL` 60 giây, mở khi Redis hỏng thì bỏ qua); `modules/customs/read_cache.py` (Redis, TTL 300 giây, số đếm có thể lệch tối đa TTL). Không có cache nào cho phần Sản phẩm. Redis có trong `docker-compose.yml` nhưng không chạy trong phiên này (nhật ký ghi "Redis không phản hồi", chế độ bỏ qua).

## 8. Kết luận đo

- Ở **gấp 2 thật (30.000 mã)** mọi đường API đo được đạt mục tiêu (p95 < 300 ms cho danh sách / lọc / tìm; < 100 ms cho thẻ / chi tiết), trừ hai đường tải lớn không phân trang (P12 `page_size=5000` 438 ms; P14 xuất CSV toàn bộ 815 ms).
- Ở **gấp 4 (60.000 mã)** thêm một đường vượt: danh sách cặp mã mặc định (303 ms) khi cặp lên 20.000; sắp xếp theo cột chữ ở 146 ms đang dốc (ngoại suy tuyến tính: 120.000 mã ~300 ms, chưa đo).
- Số truy vấn cố định theo cỡ trang: **đạt** cho mọi đường đo.
- Không có quét toàn bảng khi lọc theo cột có chỉ mục: **đạt** (các cột chỉ mục có sẵn đều dùng chỉ mục). Tìm theo chữ vẫn LIKE `%...%` quét toàn bảng (nhưng dừng sớm nếu từ khóa phổ biến); FULLTEXT không có lợi.
- Điểm yếu lớn nhất không phải từng đường mà là **tải đồng thời**: MySQL (2 CPU) bão hòa ở ~30 lời gọi/s của bộ truy vấn hỗn hợp, `COMMIT` ghi nhật ký GET chiếm 22% thời gian câu chậm.
- Lỗi chức năng phát hiện khi đo: mục 3.1 (lọc không áp dụng, `item_role=1,2` bị bỏ qua, `item_group` LIKE khớp nhầm).

## Câu hỏi chưa rõ

1. Cấu hình MySQL thật của prod (số lõi, `innodb_buffer_pool_size`, `innodb_flush_log_at_trx_commit`, đĩa) chưa biết; số tuyệt đối ở trên đo trên Docker dev (2 CPU, 256 MB).
2. `search_text` đã được dựng đủ cho MỌI mã thật (kể cả mã nạp trước P1) chưa? Nếu có dòng trống thì chưa thể bỏ bốn LIKE cũ.
3. Số cặp mã nhà cung cấp và số phiên xem công thức thật sau 6 tháng là bao nhiêu (quyết định S01, B13 có cần xử lý hay không)?
4. Trình duyệt thật: thời gian vẽ bảng và mở trang chi tiết chưa đo.
