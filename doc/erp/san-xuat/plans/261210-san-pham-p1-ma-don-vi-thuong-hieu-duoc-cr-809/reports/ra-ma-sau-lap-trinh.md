# Rà mã sau lập trình: P1 phần Sản phẩm (duoc-CR-809)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent rà mã độc lập | Hiệu lực | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Phạm vi: toàn bộ `git diff` chưa commit của P1 (42 tệp theo dõi) và các tệp mới của P1 (bỏ `packaging-bom-import-button.tsx`,
`backend/CLAUDE.md`). Đối chiếu plan bản 1.1, phase-01 đến 03, báo cáo đợt A, B, C. Không sửa mã, không commit.

**Kết luận: Gộp sau khi sửa mục Chặn.**

## 1. Đã chạy

| Lệnh | Kết quả |
|---|---|
| pytest từng tệp `test_san_pham_p1_*_cr809.py` (6 tệp) | 5 tệp xanh (28 + 37/1 bỏ qua + 22 + 16 + 26); **`seed_va_script` đỏ 1 ca** (mục 2.1) |
| pytest bài cũ bị sửa: cr726, cr538, cr189, cr191, `import_catalog`, `import_datxe_duyetdau`, `pham_vi_luat_bat_bien`, `search_product_cr069` | xanh hết |
| `ruff check app` + 3 script + migration | 0 lỗi |
| `kiem_tai_lieu.py` (KIEM_TAI_LIEU_ROOT=$PWD) | 0 lỗi mới |
| vitest `purchase-order-info-card.test.tsx`, `purchase-order-detail-page.test.tsx` (máy chủ) | 24 xanh |
| Ba bài thăm dò viết tạm trong `/tmp` của container (đã xóa) | tái hiện mục 2.1 (bỏ), 3.1, 3.2, 3.3 |
| Đọc `SHOW CREATE TABLE` của `prod_snap` và `procurement` | cột `unit`, `item_group` giữ collation, không có mặc định bị rơi; khóa ngoài, chỉ mục đúng tên |

Không chạy lại migration trên database tạm (đợt A đã làm lên / lùi / lên và dừng ở bước 5); rà migration bằng đọc mã (mục 5).

## 2. Chặn

### 2.1 Bài kiểm của chính P1 đang đỏ

`test/backend/test_san_pham_p1_seed_va_script_cr809.py:95` (`_ALLOWED`) và `:109`. Bài canh *không mã nào ghi `tab_product` vòng qua
ORM* bắt được `scripts/kiem_san_pham_p1_dot_c_mysql.py:80` (`UPDATE tab_product SET unit = 'lech chu' ...`), script thêm ở đợt C
mà không khai vào danh sách cho phép. Báo cáo đợt C chỉ chạy lại `loc_loai_ma` và `xoa_va_trang_thai` nên không thấy.

Tái hiện: `docker compose exec -T api python -m pytest test/backend/test_san_pham_p1_seed_va_script_cr809.py -q` ra `1 failed`.

Sửa: thêm `kiem_san_pham_p1_dot_c_mysql.py` vào `_ALLOWED` (cùng lý do với `kiem_san_pham_p1_mysql.py`: kịch bản kiểm, chạy trong
giao dịch hoàn tác, từ chối `procurement` / `prod_snap`). Sau đó chạy lại cả 6 tệp `*_cr809.py`.

## 3. Nên sửa

### 3.1 Hoàn tác lô Excel Đơn vị tính / Phân loại trả 500 khi đã có mã trỏ tới bằng id

`backend/app/modules/import_tool/catalog_import.py:346` và `:360` (adapter `UNIT`, `ITEM_GROUP` không khai `revert_blockers`),
`:778` (`db.delete(obj)` của nhánh hoàn tác), `backend/app/modules/import_tool/service.py:252` (không bắt lỗi),
`controller.py:214`.

Trước P1 không có khóa ngoài nên hoàn tác xóa đơn vị lặng lẽ; nay bộ đồng bộ gắn `stock_unit_id` / `item_group_id` ngay khi có mã
dùng tên đó, nên hoàn tác đụng khóa ngoài RESTRICT, `IntegrityError` bay thẳng lên thành 500 có mã sự cố.

Tái hiện (đã chạy, SQLite bật khóa ngoài): nhập Excel đơn vị `BAO2` / *Bao tải* (áp dụng) -> tạo mã `PX` với `unit="Bao tải"`
(bộ đồng bộ gắn id) -> `revert_batch` -> `IntegrityError: FOREIGN KEY constraint failed`. Cùng kết quả với lô Phân loại
(*Nhóm X*). Trên MySQL là lỗi 1451, cùng đường.

Sửa: khai `revert_blockers` cho hai adapter, dùng `reference_guard.count_references(db, "unit" | "item_group", obj)` cho dòng
`was_new = 1`, trả danh sách *tên: đang được dùng ở ...* (khuôn `product_revert_blockers`). Thêm một bài (S) với `fk_db`.

### 3.2 Bảng tra của bộ đồng bộ bị dựng lại ở MỖI dòng Excel, trái lời mô tả

`backend/app/modules/product/sync_rules.py:283` đến `:294` (`_drop_lookup` gắn vào `after_commit`, `after_rollback`,
`after_soft_rollback`), lời mô tả ở `:15` (*dựng một lần cho cả lô nhập Excel*).

Nhập Excel nay bọc từng dòng trong `begin_nested()`. Với SQLAlchemy 2.0 bản đang dùng, nhả / lùi savepoint cũng kích hoạt các hook
phiên này (đúng bẫy đã gặp ở bao-CR trước), nên `session.info` bị xóa sau mỗi dòng và dòng sau dựng lại cả bảng tra.

Tái hiện (đã chạy): nhập Excel 20 mã mới cùng đơn vị *Kg*, đếm câu `SELECT tab_unit.id, tab_unit.name` = **20** (kỳ vọng 1).
Mỗi lần dựng là 2 câu quét toàn bảng (`tab_unit`, `tab_item_group`); lô 5.000 dòng là khoảng 10.000 câu thừa. Bài
`test_batch_of_products_builds_lookup_once` chỉ thử MỘT lần flush nên không bắt được.

Sửa: trong `_drop_lookup` bỏ qua khi phiên còn giao dịch gốc (savepoint vừa nhả / lùi), ví dụ nhận thêm tham số transaction ở
`after_soft_rollback` và chỉ xóa khi `previous_transaction.nested` là False; với `after_commit` thì chỉ xóa khi
`not session.in_nested_transaction()`. Bảng tra vẫn bị bỏ khi phiên có đơn vị / phân loại đổi (đã có nhánh `lookup_dirty`). Thêm bài
đếm truy vấn cho đường Excel 20 dòng.

### 3.3 Bài lượt xem trước Excel xanh giả với dòng SỬA

`test/backend/test_san_pham_p1_dong_bo_cot_cr809.py:364` đến `:376` (`test_excel_row_rejected_by_sync_does_not_fail_batch[False]`).

pysqlite không phát `BEGIN` trước `SAVEPOINT`, nên `RELEASE` của savepoint ngoài cùng COMMIT luôn (chính lý do đợt B thêm
`_savepoint_that` vào hai bài cũ). Bài này không gọi `_savepoint_that` và chỉ khẳng định dòng TẠO (`NEW1`) không còn; dòng
tạo đó thoát chỉ vì savepoint của dòng bị từ chối (`ROLLBACK TO` không kèm `RELEASE`) còn treo.

Tái hiện (đã chạy): sau lượt xem trước, `SAFE1.name` = *An toàn đổi tên* (đã bị ghi), `NEW1` = 0. Mã P1 trên MySQL không rò
(ca (M) của đợt B), nhưng bài (S) sẽ vẫn xanh nếu sau này nhánh sửa thật sự rò.

Sửa: gọi `_savepoint_that(fk_db)` ở ca `apply=False` (dời hàm này về `san_pham_p1_factory_cr809.py` để dùng chung) và khẳng định
thêm `SAFE1.name == "An toàn"`.

### 3.4 Nợ của tiêu chí *Xong khi* chưa đóng

- `reports/lap-trinh-dot-c.md` mục 3.1 còn chỗ giữ `KẾT_QUA_E4`: chưa có kết quả bộ test liên quan (E4). Bộ nghe `before_flush`
  gắn ở lớp `Session` nên áp cho mọi bài kiểm của cả repo; phải có E4 xanh (hoặc danh sách lỗi có sẵn, kèm lý do) trước khi gộp.
- Tài liệu tệp 01 bản 1.2 mục 11, README phần Sản phẩm, change-log, nhật ký task chưa làm (đợt C mục 5 tự ghi).
- B1 phần *`stamp sanpham809` + `downgrade` lúc dở dang* chưa thử trên MySQL (nợ từ đợt A). Đọc mã thấy chiều lùi kiểm tồn tại
  từng bước nên chạy được (mục 5), nhưng mục 8 của plan đang hướng dẫn prod dùng đúng đường này.

## 4. Gợi ý

1. `backend/app/modules/product/item_role_filter.py:20`: `?item_role=abc` (không phải số) làm `has_item_role_param` trả True
   nên bỏ lọc mặc định, còn `apply_filters` lại bỏ qua giá trị không phải số: kết quả là KHÔNG lọc gì (hiện cả loại 3 đến 5).
   Không lộ dữ liệu (`product` là PUBLIC), nhưng là mở khi lỗi. Nên chỉ coi là *có tham số* khi giá trị là số / danh sách số.
2. `frontend-v2/src/modules/inventory/api/inventory-catalog-api.ts:49`: ô chọn mã của phân hệ Kho gọi `/api/products` không có
   `item_role`, nên khi Kho K1 nạp mã loại 3, 4 thì chính Kho không chọn được. Ghi vào việc của K1: gửi `item_roles` tường minh.
   Cùng loại: ô chọn sản phẩm của Hồ sơ (`dossier-reference-sources.ts:69`).
3. `backend/app/modules/product/controller.py:296`: nhập CSV sản phẩm có MỘT dòng đổi đơn vị của mã có tồn thì bộ đồng bộ ném
   400 ở `db.commit()` và cả tệp không ghi gì (Excel thì chỉ lỗi dòng đó). Đúng luật 3, nhưng khác cách Excel; nếu Thu mua hay nhập
   CSV thì nên bắt từng dòng như Excel, hoặc ít nhất ghi rõ trong HDSD.
4. Hoàn tác lô Excel sản phẩm cũ (trước P1) có snapshot chứa `code` viết khác hoa thường sẽ bị chặn *Không đổi được mã sản
   phẩm* (đợt B mục 4.6 đã ghi). Có thể bỏ khóa `code` khỏi snapshot lúc hoàn tác (`_apply_cols`) cho adapter có `dedupe`.
5. `backend/scripts/kiem_san_pham_p1_mysql.py:26`: chặn bằng danh sách cấm (`procurement`, `prod_snap`). Nếu database prod mang
   tên khác thì script (có `--chen-du-lieu-trung` ghi thật) không bị chặn. Đổi sang danh sách cho phép theo tiền tố (`sp_`, `rv_`).
6. `frontend-v2/src/modules/finance/pages/payment-request-detail-page.tsx:347`: ô chọn YCTT trắng gửi `is_internal: false`
   nhưng không có bài vitest nào canh (chỉ đơn mua hàng có). Thêm một ca cạnh tệp.
7. `backend/app/modules/product/sync_rules.py:120`: đổi tên một đơn vị / phân loại dùng cho hàng nghìn mã sẽ nạp đủ các mã đó
   vào ORM và ghi từng dòng nhật ký thay đổi trong một lượt gọi HTTP. Chấp nhận được ở P1 (đổi tên hiếm), nên ghi ngưỡng vào
   tài liệu.
8. `backend/scripts/update_invoice_name.py` sinh SQL thô sửa `invoice_name` nên `search_text` lệch; đã có
   `rebuild_product_search_text.py` nhưng chỉ ghi trong docstring của script mới, nên ghi thêm vào đầu `update_invoice_name.py`.
9. Database `sp_thu` đang có trên MySQL local, không thuộc lượt rà này và không có trong báo cáo đợt nào; nếu là của P1 thì xóa.

## 5. Điểm đã soát, không thấy lỗi

- **Migration `sanpham809`**: bước 0 chỉ đọc và `raise` trước mọi DDL; nhóm gộp là hợp của khóa so bỏ dấu, cách viết khác và
  so sánh của chính MySQL (`a.name = b.name`), nên `uq_tab_unit_name` ở bước 4 không thể vỡ. DML bước 3, 5 được commit ngầm bởi
  DDL ngay sau; bước 8 lỗi thì lùi sạch và chạy lại chỉ ghi dòng khác. `tab_unit.id` chưa bảng nào trỏ (đã grep), xóa dòng gộp an
  toàn. Bước 7 tạo chỉ mục trước khóa ngoài; `ALTER` nới `unit` / `item_group` giữ `NOT NULL` và collation (đối chiếu
  `SHOW CREATE TABLE`). Chiều lùi bỏ khóa ngoài trước chỉ mục, mọi bước kiểm tồn tại. Bản chụp `normalize_name_key`,
  `build_search_text`, `STANDARD_UNITS` khớp bản gốc (có bài so). Trên `prod_snap` 12 đơn vị, không trùng; 4 phân loại họ NL
  (`NL`, `NL NK`, `NL Icare`, `NL Nhập khẩu`), chỉ `NL` gắn loại 2 như plan quyết định 4.
- **Bộ đồng bộ**: gắn trước `install_change_tracker()` (có bài thứ tự); thoát sớm khi phiên không có `Product` / `Unit` /
  `ItemGroup`; mọi truy vấn trong hook nằm dưới `no_autoflush`, không flush đệ quy; `SessionLocal` là `autoflush=False`. Ngoại lệ
  ném ở `before_flush` không làm phiên hỏng (ném trước khi mở giao dịch flush). Luồng *tự tạo mã khi nhập đơn* (`po_import.ensure_product`)
  chỉ tạo mã mới nên không chạm chặn đổi mã / đổi đơn vị tồn; seed nạp đơn vị trước mã mẫu; không đường nào khác gán `Product.code`.
- **Hợp đồng trả về**: `ProductOut`, `UnitOut`, `SupplierOut` chỉ thêm trường; `create_product` với `exclude_unset` + mặc định
  của cột (ORM bỏ giá trị `None` khi INSERT cột có mặc định) không đẩy NULL xuống cột NOT NULL; `update_product` bỏ `None` của cột
  NOT NULL; `UnitUpdate` / `SupplierUpdate` chặn `null` tường minh thành 422.
- **Báo cáo Thu mua**: đổi chữ phân loại 1.122 mã không tách nhóm ở các báo cáo gom bằng dict Python (`report/controller.py:486`,
  `report/service.py:171`, `dashboard/controller.py:266`) vì dòng ĐMH / YCMH trên `prod_snap` vốn đã mang đúng *Nhãn Thùng*
  (9 và 12 dòng, không dòng nào viết thường).
- **Quyền**: `/api/product-brands` gác `product.*` qua `make_crud_router` (`apply_scope` / `get_scoped`, `product` là PUBLIC),
  nhật ký `product_brand` ánh xạ về khóa `product`; miễn trừ BB-4 có lý do đúng; `POST /api/products/{id}/status` gác
  `product.write` + `get_scoped(..., "write")`, ghi nhật ký `product_status` (có ở `action_catalog`). Không có entity mới nên
  không đụng SCOPE_FIELDS.
- **Năm đường xóa**: nút xóa, xóa nhiều (kiểm cả lô trước), CSV (còn chứng từ thì hạ ngưng), Excel (`before_delete` trong
  savepoint, lỗi thành dòng), hoàn tác (`revert_blockers` + dây ảnh) đều qua bộ đếm và xóa dây ảnh. `or_column` của
  `reference_guard` đếm một dòng một lần; xóa danh mục lọt bộ đếm thành 400 qua `commit_or_conflict`.
- **Lọc loại mã**: đường lấy theo id, tra đúng mã, nhập, lịch sử mua, Giá NVL không lọc (có bài canh soi mã); đo trên
  `prod_snap` 0 mã bị ẩn.
- **frontend-v2**: axios gửi `is_internal=false` thành chuỗi `false`, backend lọc `is_ == False`; `PurchaseOrderInfoCard`
  thêm lựa chọn *mã — tên* khi nhà cung cấp đang gắn vắng khỏi danh sách, không đổi giá trị đơn.

## 6. Câu hỏi còn mở

1. Database `sp_thu` trên MySQL local là của ai (mục 4.9)?
2. Kết quả E4 đang chạy trong container `api`: có lỗi nào do bộ nghe `before_flush` mới không (mục 3.4)?
