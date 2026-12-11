# Rà mã sau lập trình: P2 tính chất của mã (duoc-CR-811)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent rà mã (code-reviewer), độc lập | Xong, không sửa mã | duoc-CR-811-san-pham-p2-tinh-chat |

Phạm vi: commit `07e8f46e3` (đợt A) và `c7a2a80af` (đợt B; lúc bắt đầu rà còn là thay đổi chưa commit, nội dung trùng khớp) trên
nhánh `feature-product`. Đối chiếu plan bản 0.3, phase-01..03, hai báo cáo lập trình, tệp 01 mục 4.6, 8, 9, 10, 15 và tệp 03 C17,
C18, C19, C26, D3.

**Kết luận: *Được gộp*.** Không có mục Chặn. Ba mục Nên sửa (N1 đến N3) rẻ, nên vá trước khi P2 lên prod hoặc trước khi P9 dựng
màn nhập ô.

## 1. Đã chạy

| Lệnh | Kết quả |
|---|---|
| `pytest test_san_pham_p2_*_cr811.py` (6 tệp) | 89 đạt, 1 bỏ qua |
| Canh và P1: `test_bo_ma_hanh_dong_cr358`, `test_canh_do_dai_o_chu_cr538`, `test_import_catalog`, `test_kho_danh_muc`, `test_pham_vi_duong_vong`, `test_pham_vi_khai_du_b07`, `test_pham_vi_luat_bat_bien`, `test_san_pham_p1_*_cr809` | 377 đạt, 1 bỏ qua |
| `ruff check app` + ba script P2 | 0 lỗi |
| Bài dò tạm trong `/tmp` của container (SQLite, đã xóa) | xác nhận N1, N2, N3, G1, G2, G3 bên dưới |
| Đối chiếu `seed_data.py` với `mau-san-pham.json` qua `/repo` | khớp cả 15 tính chất và 5 họ bộ ô |
| Tên phân loại của `prod_snap` (79 nhóm, chỉ đọc) qua `family_of` | 26 nhóm khớp họ (10 Chai, 10 Nhãn, 3 Nắp, 3 Thùng); không nhóm nào khớp nhầm vì bỏ dấu |

## 2. Chặn

Không có.

Đã soát và không thấy lỗi: migration `sanpham811` (mỗi bảng một câu `create_table`, chạy lại chỉ bù chỉ mục, không `raise` sau DDL
ngoài cờ kiểm); `ensure_standard_attributes` (savepoint từng tính chất / phân loại, kiểm `code` + `name_key` + `label_key`, bọc
ngoài cùng có `rollback`, `seed_prod` bọc thêm `try`); quyền (`product.approve` cho từ điển, đổi nhãn / ngưng / xóa lựa chọn, bộ ô;
`product.write` cho thêm lựa chọn và lưu giá trị; GET / PATCH giá trị gọi `get_scoped`, `value_controller.py` không miễn trừ BB-4);
sổ chặn `unit` (`Attribute.unit_id`, `AttributeValue.value_unit_id`) và `item_group` (`ItemGroupAttribute.item_group_id`), nên
`unit_rules` khóa hệ số / nhóm / cờ gốc và hoàn tác lô Excel Đơn vị / Phân loại không đụng khóa ngoài; năm đường xóa mã đều qua
`delete_product_links`; `apply_attribute_filters` chỉ thêm `EXISTS` lên truy vấn của nơi gọi nên không mở thêm dữ liệu.

## 3. Nên sửa

### N1. Lưu giá trị chạy đua với xóa mã để lại giá trị mồ côi (và có khi 500)

- `backend/app/modules/product_attribute/value_service.py:34`: kết quả `SELECT ... FOR UPDATE` dòng mã bị bỏ qua. Mã đã bị xóa
  giữa `get_scoped` và lúc khóa thì hàm vẫn chèn giá trị cho `source_id` không còn, commit, rồi `record(..., product.id)` ở dòng 141
  làm mới đối tượng đã xóa: `ObjectDeletedError`, 500, nhưng dòng mồ côi ĐÃ ghi.
- `backend/app/modules/product/service.py:117`: `delete_product_links` đọc giá trị bằng `SELECT` thường. MySQL repeatable-read: ảnh
  chụp lập từ `ensure_deletable` nên không thấy giá trị một PATCH vừa commit; `DELETE` mã chờ khóa dòng mã của PATCH rồi chạy tiếp,
  để lại giá trị mồ côi. Hai thứ tự khóa ngược nhau (xóa: giá trị rồi mã; PATCH: mã rồi giá trị) còn có thể ra deadlock 1213, 500.
- Ca tái hiện (đã chạy, SQLite): nạp mã, `DELETE FROM tab_product WHERE id = :i` trong cùng giao dịch, gọi
  `save_product_values(db, p, [AttributeValueInput(attribute_id=a.id, value="x")], 1)`: ném `ObjectDeletedError`, đếm
  `tab_attribute_value` của mã đã mất = 1.
- Sửa: `_load_context` lấy kết quả khóa, `None` thì 404 trước khi đọc gì thêm; `delete_product_links` khóa dòng mã trước
  (`with_for_update`) và đọc giá trị bằng `.with_for_update()` để đọc bản mới nhất. Ảnh hưởng thấp (cần hai người thao tác cùng
  giây; lệnh soát C26 dọn được), nhưng mồ côi làm `count_values` đếm sai nên chặn nhầm xóa tính chất / lựa chọn.

### N2. Gửi lại nguyên giá trị đang có của lựa chọn hoặc tính chất đã ngưng là 400 cả lần lưu

- `value_service.py:61` (`opt.is_active`) và `:104` (`attr.is_active`) kiểm trước khi so với dòng đang có.
- Ca tái hiện (đã chạy): mã có Màu = Đỏ; ngưng lựa chọn Đỏ; PATCH `[{màu, option_id: Đỏ}, {ghi chú, value: "mới"}]` ra 400
  *Lựa chọn "Đỏ" đã ngưng dùng*, ghi chú cũng không lưu. Tương tự khi ngưng cả tính chất: 400 *đã ngưng dùng, chỉ xóa được giá trị*.
- Vì sao đáng sửa: plan chọn *trước mắt ngưng cái thừa* thay cho gộp lựa chọn (mục 3, dòng Không làm), nên ngưng lựa chọn đang dùng
  là thao tác thường. Biểu mẫu P9 gần như chắc gửi cả bộ ô (khuôn biểu mẫu của v2 gửi mọi trường), khi đó mọi mã mang lựa chọn đã
  ngưng không lưu được nữa. Sửa: phần tử có `target` trùng dòng đang có (`_same`) thì bỏ qua trước khi xét `is_active`; chỉ chặn khi
  ĐẶT MỚI. Thêm một bài kiểm.

### N3. Lùi `sanpham811` rồi lên lại thì từ điển rỗng vĩnh viễn

- `backend/migrations/versions/sanpham811_san_pham_p2_tinh_chat.py:186`: `downgrade` bỏ bốn bảng nhưng giữ dòng
  `tab_setting.skey = 'product_attribute_seed_version'`. Lần deploy sau `upgrade` dựng bảng rỗng, `ensure_standard_attributes` thấy
  phiên bản 1 đã đánh dấu (`standard_seed.py:89`) và thoát: không còn 15 tính chất hệ thống cho tới khi tăng `SEED_VERSION`.
- Ca tái hiện (đã chạy, mô phỏng bằng xóa hết dòng ba bảng): seed lần hai trả `{attributes: 0, options: 0, group_links: 0}`, đếm
  `tab_attribute` = 0. Các lần "lên, lùi, lên" trong báo cáo đợt A không chạy seed sau lần lên cuối nên không thấy.
- Sửa: trong `downgrade` thêm `DELETE FROM tab_setting WHERE skey = 'product_attribute_seed_version'` (chữ ASCII, an toàn),
  bài kiểm migration khẳng định dòng đó mất. Chỉ đụng khi quay đầu bằng `alembic downgrade`; khôi phục bằng sao lưu thì không sao.

## 4. Gợi ý

- **G1. Seed ở trạng thái thử lại dựng lại bộ ô người dùng đã bỏ.** `standard_seed.py:100` coi phân loại "chưa có bộ ô" là chưa
  gán. Khi thiếu một đơn vị gốc (chưa đánh dấu phiên bản), mỗi lần deploy gán lại bộ ô cho phân loại người dùng vừa làm rỗng
  (dò: thiếu ML gốc, `Chai Pet` nhận 6 ô, xóa hết, seed lần hai gán lại 6). Prod hiện đủ ML / Gram / mm nên không rơi vào trạng
  thái này; nếu muốn chắc, ghi danh sách phân loại đã xử lý vào `tab_setting` hoặc chỉ gán bộ ô ở lần chạy đánh dấu phiên bản.
- **G2. `to_base_value` ném `decimal.InvalidOperation` (500) với số rất lớn.** `unit_conversion.py:61` `quantize` trước khi kiểm
  trần; `Decimal("1e30")` vỡ ngữ cảnh 28 chữ số. API giá trị đã chặn ở schema (`<= 10**9`) nên không tới được; `AttributeFilter.min /
  max` (`attribute_filter_service.py`) không có trần, nên khi P9 mở đường lọc phải thêm `le=` hoặc kiểm trần trước `quantize`.
  Cũng ở P9: `AttributeFilter(**c)` ném `ValidationError` (500) chứ không 400; `_value_exists` tương quan với `Product.id` nên truy
  vấn dùng `aliased(Product)` sẽ thành điều kiện không tương quan (lọc vô hiệu).
- **G3. `NaN` / `Infinity` trần trong thân JSON ra 500 (câu hỏi 7 của người giao).** Xác nhận có sẵn, không do P2: `POST
  /api/products` với `{"code":"X1","name":NaN}` cũng 500 (`ValueError: Out of range float values are not JSON compliant`), vì
  `validation_exception_handler` (`backend/app/main.py:303`) trả `details=errors` mang nguyên `input`. Không ghi được gì (lỗi ở bước
  dựng câu 422), chỉ là 500 kèm mã sự cố thay cho 422. Mức thấp, vá riêng một CR ở `main.py` (lọc `input` / `ctx` không JSON được).
- **G4. Bài kiểm xanh giả nhẹ.** `test_san_pham_p2_gia_tri_cr811.py:268` tên là *ẩn mã ngoài phạm vi* nhưng chỉ kiểm chuỗi
  `get_scoped` có trong mã nguồn và `product` là PUBLIC (hôm nay đúng là không có gì để lọc; đổi tên cho khỏi hiểu nhầm). Chú thích
  *1000 ML nhập lại là 1 Lít: vẫn không đổi* trong `test_one_log_per_changing_save...` không khớp lệnh bên dưới (gửi 2 Lít, chờ có
  đổi). `test_san_pham_p2_seed_cr811.py:180` luôn bỏ qua trong container vì tìm `doc/` ở `/doc`; container có `/repo` (mount chỉ
  đọc) nên thêm đường dự phòng `/repo/doc/...` thì bài này chạy thật (tôi đã so tay: khớp).
- **G5. Script ca (M) dùng danh sách CẤM thay vì danh sách CHO.** `kiem_san_pham_p2_mysql.py:30`, `kiem_san_pham_p2_gia_tri_mysql.py:37`
  chỉ chặn `procurement`, `prod_snap`; script GHI THẬT và nằm trong image `api` của prod. Đổi sang chỉ cho tên bắt đầu `sp_` / `rv_`.
- **G6. Xóa tính chất / lựa chọn commit trơn.** `service.py:150`, `option_service.py:93` dùng `db.commit()`; giá trị chèn đúng lúc
  giữa bước đếm và commit làm khóa ngoài RESTRICT ném `IntegrityError`, 500. Đổi sang `commit_or_conflict` như các hàm khác.
- **G7. Chi phí ghi lịch sử khi nạp nhiều.** `tab_attribute_value` được bộ theo dõi ghi từng dòng (quyết 6) và `delete_product_links`
  xóa bằng vòng ORM một truy vấn mỗi mã. Đủ cho P2; P7 (nạp giá trị 13.027 mã, khoảng 100.000 dòng) nên đo trước, bao-CR-810 vừa
  phải bỏ ghi lịch sử của sổ kho vì đúng lý do này.

## 5. Ghi chú vận hành

- Seed gán bộ ô cho 26 phân loại thật trên prod; từ đó các phân loại này và ba đơn vị ML, Gram, mm không xóa được nữa (đúng quyết 10,
  14), người quản lý danh mục sẽ gặp câu chặn mới.
- `origin/erp-v2` đang có `07e8f46e3` rồi revert `a2107289d`. Nếu bản dev đã deploy `erp-v2` lúc còn `07e8f46e3` thì DB dev đứng ở
  `sanpham811` trong khi `erp-v2` không còn tệp migration đó: `alembic upgrade` báo không tìm thấy bản, `start.prod.sh` có `set -e`
  nên `api` dev chết lặp. Cần xác nhận (xem câu hỏi). DB local `procurement` cũng đang ở `sanpham811`: đổi sang `erp-v2` ở local sẽ
  gặp đúng lỗi này.

## Câu hỏi còn mở

1. Bản dev (deverp) có từng deploy `erp-v2` lúc chứa `07e8f46e3` không? Nếu có thì `alembic_version` dev đang là `sanpham811` và cần
   xử lý trước lần deploy `erp-v2` tiếp theo.
2. Biểu mẫu P9 sẽ gửi phần chênh hay cả bộ ô? Quyết định mức của N2.
3. Có còn database `sp_thu` trên MySQL local (không phải của lượt rà này) là bản sao tạm cần dọn không?

**Status:** DONE
**Summary:** Rà độc lập đợt A + B của duoc-CR-811: không có mục Chặn, ba mục Nên sửa (chạy đua lưu giá trị với xóa mã để lại mồ côi; gửi lại lựa chọn / tính chất đã ngưng chặn cả lần lưu; downgrade giữ dấu phiên bản seed làm từ điển rỗng khi lên lại), bảy gợi ý; 89 + 377 bài đạt, ruff 0 lỗi. Kết luận *Được gộp*.
**Concerns/Blockers:** DB dev có thể đứng ở `sanpham811` sau revert trên `erp-v2` (chưa kiểm được vì không được đụng dev); lỗi `NaN` 500 có sẵn ở `main.py`, không do P2.
