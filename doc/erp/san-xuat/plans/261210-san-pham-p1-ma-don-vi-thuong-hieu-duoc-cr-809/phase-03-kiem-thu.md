# Phase 03. Kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 10/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Thuộc [kế hoạch P1](plan.md). Dòng nghiệm thu theo [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md). P1 không có
màn nên không có kịch bản dùng thử của phòng; kiểm bằng bài kiểm tự động (S) và script trên MySQL (M).

- **(S)** pytest SQLite trong bộ nhớ, mọi tệp dùng fixture tự bật `PRAGMA foreign_keys=ON` khai ở tệp dựng dữ liệu chung
  `test/backend/san_pham_p1_factory_cr809.py` (khuôn `so_gia_factory_cr784.py`): bật khóa ngoài, tạo đơn vị, phân loại, thương
  hiệu, mã, dòng tồn, dây ảnh, tệp Excel nhỏ trong bộ nhớ.
- **(M)** MySQL 8 trên **database tạm chép từ `prod_snap`** (mục 3), xóa sau. SQLite so chữ phân biệt hoa thường, nên mọi ca
  phụ thuộc so chữ (gộp trùng, CSV khác hoa thường, mã viết thường ở Excel) phải có bản (M); bài (S) của các ca đó chỉ kiểm phần
  logic Python.

## 1. Bài kiểm ứng với dòng tệp 03

| Dòng | Ca kiểm | Tệp | Nơi |
|---|---|---|---|
| A2 | 15 cột mã, 5 cột đơn vị, 2 cột nhà cung cấp; `unit`, `item_group` dài 100; không cột cũ nào đổi tên | `kiem_san_pham_p1_mysql.py` | M |
| A10 | Một đầu migration; autogenerate không sinh dòng nào chạm đúng bốn tên bảng P1; `SHOW INDEX FROM tab_product` không có chỉ mục tự đẻ ngoài sáu chỉ mục đã khai (N5) | Mục 3; `kiem_san_pham_p1_mysql.py` | M |
| A11 | Không trùng tên theo khóa so; có `uq_tab_unit_name`; mỗi nhóm 2 đến 5 đúng một gốc hệ số 1. (M) chèn sẵn *kg*, *KG*, *Kg * (dấu cách cuối), *Lit*, *gr*, một cặp chỉ khác *Đ*/*D* trước khi `upgrade`: gộp đúng, mã đổi chữ theo tên giữ lại. (S) `merge_duplicate_units` phần Python; bản chụp bảng đơn vị chuẩn trong migration bằng `catalog/standard_units.py` | `kiem_san_pham_p1_mysql.py`; `test_san_pham_p1_don_vi_cr809.py` | M, S |
| A12 | Số mã trước bằng sau; 0 mã lệch `is_active`/`biz_status`; `search_text` khác rỗng; in số mã không khớp tên và **số mã đổi chữ phân loại (mong đợi 1.122)**. (S) `backfill_products`: khớp khác hoa thường, dấu, khoảng trắng; khớp theo mã phân loại; chữ lạ để NULL | `kiem_san_pham_p1_mysql.py`; `test_san_pham_p1_bo_ma_va_cot_cr809.py` | M, S |
| A13 | 0 mã phân loại `NL` mà `item_role` khác 2, sau migration **và** sau khi tạo, sửa qua PATCH, CSV, Excel. Đổi tên phân loại *NL* (CSV danh mục, Excel) bị chặn, đặt tên khác thành *NL* bị chặn (N2) | `kiem_san_pham_p1_mysql.py`; `test_san_pham_p1_dong_bo_cot_cr809.py` | M, S |
| C1 (phần P1) | PATCH không đổi được mã; gán `code` trên mã đã lưu: 400; xóa mã chỉ có ảnh: được, dây ảnh mất theo ở **cả năm đường** (nút, xóa nhiều, CSV, Excel, hoàn tác lô); mã có dòng YCMH bị chặn ở năm đường; hoàn tác lô có mã đã vào chứng từ: từ chối cả lượt, kèm danh sách mã (`revert_blockers`). Nợ: *có định mức* (P4), *giá trị tính chất* (P2) | `test_san_pham_p1_xoa_va_trang_thai_cr809.py` | S |
| C2 | Bảng hai chiều mục 4.1 tệp 01 qua: đường đổi trạng thái, PATCH, nhập CSV, nhập Excel, tạo bằng ORM, hàm tự tạo của `po_import`. CSV không có cột *Hành động* không làm mã ngưng sống lại. PATCH gửi lại `is_active=true` của mã tạm ngưng giữ 2 | `test_san_pham_p1_dong_bo_cot_cr809.py` | S |
| C2, C3 (B2) | Tệp Excel danh mục có một dòng đổi đơn vị tồn của mã có tồn và một dòng `brand_id` lạ giữa các dòng hợp lệ: lô xong, hai dòng báo `sync_rejected`, các dòng khác đã ghi; cùng tệp ở lượt xem trước không làm lô FAILED. (M) tệp có mã viết thường của mã có sẵn: cập nhật bình thường, `code` trong DB giữ nguyên hoa thường | `test_san_pham_p1_dong_bo_cot_cr809.py`; `kiem_san_pham_p1_mysql.py` | S, M |
| C3 | Trống sang có: được dù có `tab_inventory_move`; đổi sang đơn vị khác khi có tồn: 400, cả khi gửi chữ `unit` ở PATCH, CSV; gửi `stock_unit_id: null` khi có tồn: 400; đổi chữ khác hoa thường cùng đơn vị: được | `test_san_pham_p1_don_vi_cr809.py` | S |
| C4 | Đổi trạng thái sang ngưng, cần in lại, bỏ, thiếu giấy tờ mà thiếu ghi chú: 400; có ghi chú: lưu, nhật ký có `product_status` kèm ghi chú; sang trạng thái tốt hơn không cần ghi chú; PATCH `is_active=false` không ghi chú: lưu được | `test_san_pham_p1_xoa_va_trang_thai_cr809.py` | S |
| C5 (phần P1) | `legal_status` chuyển tay 1 và 2 lưu được; không đường nào của P1 chặn vì pháp lý. Nợ: hàm kiểm pháp lý (P3) | `test_san_pham_p1_xoa_va_trang_thai_cr809.py` | S |
| C6 | Gửi `stock_unit_id`: chữ chép theo; gửi `stock_unit_id: null` (mã chưa có tồn): xóa cả chữ; gửi chữ *kg* khi có *Kg*: id được điền, chữ thành *Kg*; gửi **mã** phân loại: id được điền, chữ thành tên; chữ lạ: giữ chữ, id NULL; đổi tên đơn vị (PATCH và CSV danh mục): chữ trên mã đổi theo; đổi tên phân loại qua CSV: như trên; `search_text` dựng lại khi đổi tên nhãn hiệu | `test_san_pham_p1_dong_bo_cot_cr809.py` | S |
| C20 | Gốc thứ hai trong nhóm: 400; `is_base` ở nhóm đếm: 400; sửa hệ số, đổi nhóm, bỏ cờ gốc của đơn vị đã dùng: 400; hệ số trống sang có: được; `factor_to_base` vượt `10**13` hoặc quá 10 số lẻ: `ValidationError` (N11); trùng khóa so qua POST, qua CSV chung (dòng mới, và hai dòng trùng trong cùng tệp), qua Excel danh mục **cả nhánh sửa đổi tên sang tên đã có** (N10): bị chặn, CSV báo bỏ dòng, Excel báo lỗi dòng, không 500. (M) CSV dòng *kg* khi có *Kg*: thành cập nhật đổi hoa thường tên, không thêm dòng | `test_san_pham_p1_don_vi_cr809.py`; `kiem_san_pham_p1_mysql.py` | S, M |
| E1 | Không tham số: danh sách, xuất CSV, `product_search`, `_match_product`, `_resolve_product`, số đếm trang chủ, xuất Excel chung không trả mã loại 3; có `item_role__in=3` hoặc `item_roles=3,4` thì thấy; tìm chữ có `%` không khớp mọi dòng (`autoescape`) | `test_san_pham_p1_loc_loai_ma_cr809.py` | S |
| E2 | `GET /api/products/{id}` của mã loại 4: được; nhập CSV một mã loại 4 đã có: cập nhật, không tạo trùng; lưu dòng YCMH với mã loại 4: được | `test_san_pham_p1_loc_loai_ma_cr809.py` | S |
| E3 | Khóa của `ProductOut` (gồm `legal_name_id`), `UnitOut`, `SupplierOut` sau P1 chứa đủ khóa trước P1 (danh sách khóa cũ chép cứng) | `test_san_pham_p1_bo_ma_va_cot_cr809.py` | S |
| E4 | Bài kiểm sẵn có chạy theo tệp liên quan: xanh (mục 2) | Có sẵn | S |
| E7 | `GET /api/suppliers?is_internal=false` không trả nhà máy riêng; không tham số trả đủ | `test_san_pham_p1_loc_loai_ma_cr809.py` | S |
| E8 (phần P1) | Bật khóa ngoài: xóa đơn vị, phân loại đang có mã trỏ id: 400 kèm chỗ dùng; xóa thương hiệu có mã: 400 câu nói *Thương hiệu hàng hóa*, đếm theo sổ `product_brand` chứ không theo `product` (N4); lỗi khóa ngoài lọt bộ đếm (gỡ tạm đăng ký trong bài) vẫn 400. (M) một ca mỗi bảng cha; thương hiệu: chèn một thương hiệu và một mã trỏ tới trong giao dịch rồi thử xóa (prod chưa có thương hiệu). Nợ: nhà cung cấp, công ty (P3 đến P5) | `test_san_pham_p1_xoa_va_trang_thai_cr809.py`; `kiem_san_pham_p1_mysql.py` | S, M |
| B1 | Đặt `SANPHAM809_DUNG_SAU_BUOC=5`, `upgrade`: dừng có lỗi; bỏ biến, `upgrade` lại: xong, số đếm như chạy một lượt. Cũng thử `stamp sanpham809` + `downgrade` khi đang dở | Mục 3 | M |

Thêm, không gắn dòng 03 nhưng giữ cho luật của P1 không mục:

- Thứ tự bộ nghe: trong `Session.dispatch.before_flush`, bộ đồng bộ đứng trước `change_tracker._before_flush`.
- Thoát sớm (N1): flush một bản ghi không liên quan (vd phòng ban) không chạy truy vấn nào của bộ đồng bộ (đếm truy vấn bằng sự
  kiện `before_cursor_execute`); nhập 50 dòng Excel sản phẩm chỉ dựng bảng tra một lần.
- Bài canh soi mã: không tệp nào trong `backend/app`, `backend/scripts` có `update(Product`, `insert(Product`,
  `query(Product)` nối `.update(` hay `.delete(`, `bulk_insert_mappings`/`bulk_update_mappings` với `Product`, `UPDATE tab_product `
  (có dấu cách, không bắt `tab_product_*`), trừ `update_invoice_name.py`.
- Bộ mã: sáu bộ có trong `status_catalog`; `docker compose exec -T api python -m scripts.gen_status_ts --check` báo khớp.
- Độ dài ô chữ: `trade_name` 256, `tax_code` 51, `design_note` 501, `symbol` 26, mã thương hiệu 26 ký tự: `ValidationError`;
  khai schema ghi mới ở `test_canh_do_dai_o_chu_cr538.py`.
- Bài canh BB-4 (`test_pham_vi_luat_bat_bien.py`) xanh với `product/brand_controller.py` trong danh sách miễn trừ.
- Mô tả API: `/api/product-brands` trên `/api/docs` ghi *thương hiệu hàng hóa*, không ghi *sản phẩm*.
- Seed: chạy `seed` trên SQLite trống: có đơn vị chuẩn, mã mẫu có `stock_unit_id`.

Năm tệp bài kiểm mới (trong `test/backend/`): `test_san_pham_p1_bo_ma_va_cot_cr809.py`, `test_san_pham_p1_dong_bo_cot_cr809.py`,
`test_san_pham_p1_don_vi_cr809.py`, `test_san_pham_p1_loc_loai_ma_cr809.py`, `test_san_pham_p1_xoa_va_trang_thai_cr809.py`.

## 2. Lệnh chạy (S)

```bash
docker compose exec -T api python -m pytest test/backend/test_san_pham_p1_bo_ma_va_cot_cr809.py \
  test/backend/test_san_pham_p1_dong_bo_cot_cr809.py test/backend/test_san_pham_p1_don_vi_cr809.py \
  test/backend/test_san_pham_p1_loc_loai_ma_cr809.py test/backend/test_san_pham_p1_xoa_va_trang_thai_cr809.py -q --timeout=120

# E4 và bài canh: chỉ các tệp chạm vùng vừa sửa (không quét cả test/backend; trần 2GB của api)
docker compose exec -T api sh -c 'python -m pytest -q --timeout=120 \
  $(ls test/backend/test_*.py | grep -E "product|san_pham|catalog|danh_muc|don_vi|supplier|nha_cung_cap|import|nhap|inventory|kho|crud|xoa|pham_vi|do_dai_o_chu|bo_ma|dashboard|trang_chu|export|xuat|assistant|tro_ly|dinh_muc_bao_bi|seed")'

docker compose exec -T api sh -c "pip install -q ruff && python -m ruff check app"
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
docker compose exec -T erp npm run typecheck && docker compose exec -T erp npm run lint
docker compose exec -T erp npx vitest run src/modules/procurement src/modules/finance src/modules/production
```

Danh sách lọc theo tên ở lệnh E4 phải soát lại lúc làm (đếm số tệp khớp, bổ sung tệp của YCMH, ĐMH, khảo sát có tự điền mã).

## 3. Lệnh chạy (M) trên bản sao `prod_snap`

```bash
P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD)
U=$(docker compose exec -T api printenv DB_USER)
docker compose exec -T db sh -c "mysql -uroot -p$P -e 'DROP DATABASE IF EXISTS sp_p1_kiem; CREATE DATABASE sp_p1_kiem CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p1_kiem.* TO \"$U\"@\"%\"'"
docker compose exec -T db sh -c "mysqldump -uroot -p$P --single-transaction prod_snap | mysql -uroot -p$P sp_p1_kiem"
K="docker compose exec -T -e DB_NAME=sp_p1_kiem api"

$K alembic upgrade vpnreset805                       # đi từ d5f7a9c1b3e2 tới ngay trước P1
$K python -m scripts.kiem_san_pham_p1_mysql --chen-du-lieu-trung   # chèn tên đơn vị trùng (A11, N7), ghi số đếm trước
$K sh -c 'SANPHAM809_DUNG_SAU_BUOC=5 alembic upgrade head'          # B1: phải dừng có lỗi
$K alembic upgrade head                              # B1: chạy lại phải xong
$K python -m scripts.kiem_san_pham_p1_mysql         # A2, A11 đến A13, C2/C3 Excel mã viết thường, C20 CSV, E8, SHOW INDEX
$K sh -c 'alembic revision --autogenerate -m a10 --rev-id a10tmp \
  && grep -nE "[\"'\''](tab_product|tab_unit|tab_supplier|tab_product_brand)[\"'\'']" migrations/versions/a10tmp_a10.py; \
  rm -f migrations/versions/a10tmp_a10.py'
$K alembic downgrade -1
$K alembic upgrade head                              # lên, lùi, lên lại
$K python -m scripts.kiem_san_pham_p1_mysql
docker compose exec -T db sh -c "mysql -uroot -p$P -e 'DROP DATABASE sp_p1_kiem'"
```

Mong đợi: lệnh `grep` của A10 không in dòng nào; script exit 0 cả hai lần; thời gian `upgrade` của riêng `sanpham809` dưới 60
giây. Ghi số đếm (chỉ số, không tên mã) vào biên bản ở mục 10 của tệp 03. `core/config.py` là `BaseSettings` nên `-e DB_NAME=...`
đổi được database của cả alembic lẫn script (đã soát 10/12). Các ca (M) có ghi dữ liệu (chèn trùng, thử xóa, nhập Excel, CSV) chỉ
chạy trên `sp_p1_kiem`; script từ chối chạy khi `DB_NAME` là `procurement` hay `prod_snap`.

Cũng chạy lên, lùi, lên một lần trên database dev `procurement` local (bước 3 của plan), không chèn dữ liệu.
