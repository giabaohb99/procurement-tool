# Lập trình đợt B: P2 tính chất của mã (duoc-CR-811)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent lập trình (fullstack-developer) | Xong đợt B, chưa commit, chưa push (nhánh `feature-product`) | duoc-CR-811-san-pham-p2-tinh-chat |

Phạm vi: bước 4 và 5 của [plan](../plan.md) mục 9.

## 1. Tệp thêm / sửa

Thêm (`backend/app/modules/product_attribute/`): `unit_conversion.py` (66 dòng), `value_service.py` (~125), `value_read_service.py` (~65), `value_controller.py` (~55, hai đường, có `get_scoped`), `attribute_filter_service.py` (~105, `apply_attribute_filters`, chưa mở API).
Thêm khác: `backend/scripts/scan_orphan_attribute_values.py` (C26), `backend/scripts/kiem_san_pham_p2_gia_tri_mysql.py` (ca (M) đợt B; tách khỏi `kiem_san_pham_p2_mysql.py` đã 276 dòng); bài kiểm `test_san_pham_p2_gia_tri_cr811.py` (25 ca), `test_san_pham_p2_xoa_ma_cr811.py` (9), `test_san_pham_p2_loc_cr811.py` (5).
Sửa: `schema.py` (+`AttributeValueInput`, `AttributeValuesPatch`), `main.py` (đăng ký router, 2 dòng), `product/service.py` (`delete_product_links` xóa giá trị bằng vòng ORM), `test_canh_do_dai_o_chu_cr538.py` (hai schema vào NO_TARGET kèm lý do), `test_pham_vi_luat_bat_bien.py` (chỉ sửa chữ lý do), `doc/erp/mat-hang/tai-lieu-ky-thuat/api.md` (12 dòng đường, lỗi riêng, thay đổi gần đây).
BB-4: `value_controller.py` gọi `get_scoped`, KHÔNG miễn trừ; không thêm `db.get` ở controller nên `test_pham_vi_duong_vong` không đổi.

## 2. Đã làm

- `unit_conversion`: `số gốc = nhập × hệ số(nhập) ÷ hệ số(gốc)`, `ROUND_HALF_UP` 4 số lẻ, trần `abs < 10^14` kiểm SAU đổi (400 "vượt giới hạn"), khác nhóm 400, thiếu hệ số 400, hiện lại `input_number` ở đơn vị người nhập. Số vào qua chuỗi (không lệch nhị phân).
- `PATCH /api/products/{pid}/attributes` (`product.write`, `get_scoped`): phần chênh tối đa 60 phần tử; mỗi phần tử đúng một trong `value` / `option_id` / `clear` (`value: null` cũng là xóa); khóa dòng mã `FOR UPDATE` rồi đọc dòng giá trị cũng bằng `FOR UPDATE` (MySQL RR); kiểu chọn `UPDATE value_option_id` tại chỗ, dòng thừa của dữ liệu cũ bị dọn; lựa chọn khác tính chất / đã ngưng: 400; tính chất ngưng chỉ xóa; trần 60 đếm sau khi áp phần chênh; không đổi thì không ghi và không ghi nhật ký; có đổi thì đúng một dòng `product_attribute`. Soạn câu nhật ký trước commit (tránh một truy vấn mỗi tính chất do dòng hết hạn).
- `GET`: bộ ô của phân loại + tính chất đã có giá trị (kể cả ngưng, `is_active=false`); ngưng mà chưa có giá trị thì không trả (lệch nhẹ plan, xem mục 5). Số truy vấn cố định (có bài đếm cho cả GET và PATCH).
- Xóa mã: năm đường qua `delete_product_links` (nút, xóa nhiều, CSV, Excel, hoàn tác lô) xóa giá trị nguồn 1; nguồn khác giữ nguyên.
- `scan_orphan_attribute_values` (chỉ đếm; `--delete` xóa đúng dòng mồ côi nguồn 1).
- `apply_attribute_filters(db, query, conditions)`: `option_in`, `num_between` (đổi giới hạn về đơn vị gốc, một đầu để trống được), `bool` (yes / no / unset = `NOT EXISTS`); mỗi điều kiện một `EXISTS`, AND, không nối bảng; sai kiểu / đơn vị 400.

## 3. Lệnh và kết quả

| Lệnh | Kết quả |
|---|---|
| `pytest test_san_pham_p2_*_cr811.py` (+ P1 `*_cr809.py`, BB-4, đường vòng, B07, độ dài cr538, bộ mã hành động cr358, đồng bộ giao diện v2, kho danh mục) | 445 đạt, 2 bỏ qua, 0 đỏ |
| `pytest` search_product, status_catalog, so_gia / lich_su / tong_hop theo sản phẩm | 173 đạt, 1 bỏ qua |
| `python -m ruff check app` (+ hai script mới) | 0 lỗi |
| `KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py` | 0 lỗi mới (6 lỗi nền cũ; 1 dòng nền đã hết, chưa chạy `--cap-nhat-nen`) |
| (M) `kiem_san_pham_p2_gia_tri_mysql` trên bản sao `sp_p2_b` chép từ `prod_snap` (alembic head) | tất cả OK: 1 Lít lưu 1000.0000 nhớ đơn vị Lít; lưu lại một dòng; `0.00005` Gram lưu `0.0001`; 10^9 Tấn sang Gram 400 và dòng cũ nguyên; hai luồng cùng đổi lựa chọn, mã chưa có dòng: 20/20 vòng đúng một dòng, không lỗi; xóa mã xóa giá trị |
| Đối chứng khóa | Tạm bỏ hai `with_for_update`: 20/20 vòng LỆCH (hai dòng). Đã khôi phục khóa |

D3 (M): 6.881 mã, 100.922 giá trị tổng hợp (15 tính chất: chọn, số, có / không + 12 chữ). Ba điều kiện (chọn trong 3/10 lựa chọn, số 200 đến 1500 ML, có = yes): **8,2 ms** toàn bảng mã (298 mã), **8,4 ms** có lọc phân loại (264 mã), trung vị 5 lần, ngưỡng 200 ms. EXPLAIN: `ix_tab_attribute_value_opt` / `_num` dạng range / ref. Bản sao tạm và dữ liệu D3 đã xóa (lúc dọn DB `sp_p2_b` báo đã không còn).

## 4. Tình trạng dòng nghiệm thu P2 sau hai đợt

| Dòng | Tình trạng |
|---|---|
| C17 giá trị, đổi đơn vị, kiểu, trần, làm tròn | Đạt (S) + (M) |
| C18 từ điển | Đạt (đợt A) |
| C19 quyền | Đạt cho từ điển (đợt A) và `product.read` / `write` ở giá trị mã (đợt B) |
| C1 phần tính chất (năm đường xóa) | Đạt (S): nút, xóa nhiều, CSV, Excel, hoàn tác lô; (M) đã đo đường ORM xóa mã. Ca (M) Excel riêng chưa làm (cùng hàm `delete_product_links`) |
| C26 lệnh soát | Đạt (S) + (M): bản sao `sp_p2_b` 0 mồ côi, thoát 0. Lượt kiểm lại cuối đợt B: ca (M) chạy lại đều OK, D3 8,5 ms và 8,9 ms |
| D3 | Đạt (M), 8 ms |
| T3 | Đạt (S) |
| Hai luồng, tràn, nửa lên, 1 Lít | Đạt (M) |
| Số truy vấn cố định, nhật ký một dòng, không đổi thì không ghi | Đạt (S) |
| Cấu trúc, migration, seed, sổ chặn | Đạt (đợt A) |
| E4 (bộ P1 Sản phẩm / Kho / nhập tệp) | Đạt phần đã chạy; **nợ** lô rộng 55 tệp cũ chạy lại trên cây hiện tại |
| Tài liệu: tệp 01 mục 4.6, README, change-log, nhật ký task | **Nợ** (bước 6); `api.md` đã làm |
| Agent rà sau làm, gộp | **Nợ** (bước 6, và gộp theo ghi nhớ nhánh `feature-product`) |

## 5. Lệch plan

1. Script (M) đợt B là tệp riêng `kiem_san_pham_p2_gia_tri_mysql.py`, không nối vào `kiem_san_pham_p2_mysql.py`.
2. `value_read_service.py` tách khỏi `value_service.py` (dưới 200 dòng).
3. Thân PATCH dùng `items[]` với `value` / `option_id` / `unit_id` / `clear` (plan viết `{attribute_id, value, clear}`; `option_id` và `unit_id` tách riêng cho rõ kiểu).
4. GET không trả tính chất của bộ ô đã ngưng mà chưa có giá trị.
5. Ca (M) Excel hoàn tác và `seed_prod` đợt B chưa thêm (không đổi so với đợt A).

## 6. Điều cần chú ý

- **Thân JSON có `NaN` / `Infinity` trần làm bộ xử lý 422 chung (`main.py`, `validation_exception_handler`) bị `ValueError` ở bước dựng JSON, ra 500.** Có sẵn từ trước, không riêng P2 (`details=errors` mang lại chính giá trị nan). Schema của P2 vẫn từ chối `nan` / `inf` ở tầng pydantic (bài kiểm tầng schema). Cần ai sở hữu `main.py` vá (loại bỏ `input` không JSON được khỏi `details`).
- Hoàn tác lô Excel đã xóa mã dựng lại mã mới thì giá trị tính chất không phục hồi (đã ghi vào `api.md`).
- `note` / `doc_code`: dòng nhật ký `product_attribute` ghi `doc_code` = mã sản phẩm.

**Status:** DONE_WITH_CONCERNS
**Summary:** Đợt B xong: giá trị tính chất của mã (đổi đơn vị, nửa lên, trần sau đổi, khóa dòng mã, nhật ký), xóa cùng mã ở năm đường, lệnh soát C26, `apply_attribute_filters` với D3 8 ms trên 100.922 giá trị; 445 + 173 bài đạt, ruff 0 lỗi, ca (M) đạt kể cả hai luồng (có đối chứng). Chưa commit, chưa push.
**Concerns/Blockers:** NaN trần trong thân JSON làm bộ xử lý 422 chung trả 500 (sẵn có, ngoài tệp được giao); còn nợ bước 6 (tài liệu tệp 01 / README / change-log / nhật ký, agent rà, E4 lô rộng, gộp).
