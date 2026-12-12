# P5 phần Sản phẩm: mã theo nhà cung cấp

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 12/12/2026 | anh Được (NSU231) | Xong lập trình (đợt A, B; đã sửa theo [rà mã](reports/ra-ma-sau-lap-trinh.md): N1, N2, G1, G2, G4; chưa commit). Bản 0.2 đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (0 Chặn, N1 đến N5, sáu gợi ý) | duoc-CR-815-san-pham-p5-ma-theo-nha-cung-cap |

Trạng thái kế hoạch: **xong** (đợt A, B và sửa theo rà mã; chưa commit), bản 0.2 đã nhận đủ điểm của lượt rà cổng 2 (mục 11) (nhánh `feature-product`, không gộp `erp-v2` khi chưa xong). Số CR đã giữ chỗ ở
`change-log.md` (commit `01b015679`). Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) bản 1.2 mục 4.7 (bảng
`tab_product_supplier_code`; hai cột của `tab_supplier` đã làm ở P1), 5 (`SupplierCodeStatus`, `StockCondition` đã có từ P1), 8 (luật 1
phần cặp mã, luật 22), 9 (quyền đọc *một trong hai* `bom.read`, `supplier.read`; duyệt `product.approve`), 10.2 (chỉ mục), 11.5, 11.6
(Kho gọi `resolve_supplier_item`), 15.1 điểm 3 và 12; [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md) B13 (phần lõi);
[03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) dòng C22 trọn, F4 phần cặp mã, phần cặp mã của C1, E8 (nhà cung cấp, đơn
vị), A1, A3 đến A5, A8, A10, A14; bản chạy được [03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py) (B13-1 đến B13-3).
Thiết kế Kho bám vào: [sổ kho](../../../kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) mục 4.12 (dòng đối chiếu K3). Chi tiết:
[dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md) (không áp dụng), [kiểm thử](phase-03-kiem-thu.md). Khuôn:
[P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md) cùng [rà cổng 2](../261212-san-pham-p4-dinh-muc-duoc-cr-814/reports/ra-ke-hoach-cong-2.md) và
[rà mã](../261212-san-pham-p4-dinh-muc-duoc-cr-814/reports/ra-ma-sau-lap-trinh.md) của P4; [P3](../261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md),
[P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md).

## 1. Mục đích

Có **một bảng cặp mã** (mã của mình với mã bên nhà cung cấp, kèm tên, đơn vị và hệ số bên họ, theo tình trạng hàng) có luồng duyệt, và
**một hàm đổi mã** `resolve_supplier_item` mọi nơi gọi chung: nhận *nhà cung cấp, mã bên họ, tình trạng*, trả mã của mình **kèm hệ số
quy đổi và đơn vị bên họ**, chỉ dùng cặp đã duyệt. Đây là nền để thay sheet *đồng bộ mã với nơi gia công* (nạp ở P7) và để Kho K3 nạp
tệp tồn của nơi gia công. Chỉ backend; **không có màn** (màn là P9). Thu mua, Kho đang chạy, định mức P4 **không đổi hành vi**, trừ các
chỗ ở mục 4.

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| Bảng `tab_product_supplier_code`, hai cột sinh, hai khóa duy nhất cho luật 22 (quyết 3), bộ mã `SupplierCodeStatus` | Nạp cặp mã từ sheet, ánh xạ tên nhà cung cấp (P7) |
| Ghi: thêm, sửa, đặt mặc định, ngưng, mở lại, xóa; duyệt một hay nhiều cặp; luật 22 | Hàm chiều thuận *mã mình sang mã họ* (dùng `is_default`): làm khi đơn gia công cần in mã bên họ |
| `resolve_supplier_items` (một nhà cung cấp, nhiều mã, một truy vấn) và vỏ `resolve_supplier_item` một mã | Màn B13, tab *Mã theo nhà cung cấp* trên mã, màn duyệt (P9) |
| Đường đọc: danh sách (lõi B13), chi tiết một cặp | Xuất Excel B13, nhật ký B15 (P6, P9) |
| Chặn xóa: mã (năm đường), nhà cung cấp (năm đường, gồm dòng xóa Excel), đơn vị; chặn đổi đơn vị tồn của mã còn cặp chưa ngưng | Vai trò mẫu Sản xuất ai được duyệt cặp mã (P6) |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P5-01 | Migration `mancc815` chạy lại được: một bảng, hai cột sinh, ba khóa duy nhất, khóa ngoài; `lock_wait_timeout` ngay đầu; lên, lùi, lên | A1, A3 đến A5, A10 (phần cặp mã) |
| P5-02 | Bộ mã `SupplierCodeStatus` (tệp mới `core/supplier_code_codes.py`), sinh `statuses.ts` | A8 (phần cặp mã) |
| P5-03 | Thêm, sửa cặp: luật đặt mới, mặc định tự gán cho dòng đầu của bộ, sửa cặp đã duyệt ở ô then chốt thì về chờ duyệt, hệ số tự tính khi hai đơn vị cùng nhóm vật lý | C22 |
| P5-04 | Đặt mặc định, ngưng, mở lại, xóa; ngưng hay xóa dòng mặc định thì dòng kế tiếp của bộ tự nhận | C22 |
| P5-05 | Duyệt một hay nhiều cặp (tối đa 500, cả lô hoặc không gì): chặn cặp thứ hai trùng bộ *nhà cung cấp, mã bên họ, tình trạng* | C22 |
| P5-06 | `resolve_supplier_items` / `resolve_supplier_item`: chỉ cặp đã duyệt, bỏ qua mã rỗng, trả hệ số, đơn vị bên họ, đơn vị tồn của mình; lý do khi không đổi được | C22, mục 11.6 tệp 01 |
| P5-07 | Danh sách lõi B13 (lọc, xếp tại máy chủ), chi tiết một cặp; gác *một trong hai* `bom.read`, `supplier.read` | F4 (phần cặp mã) |
| P5-08 | Chặn xóa mã, nhà cung cấp, đơn vị đang có cặp; dòng xóa Excel nhà cung cấp đi qua bộ đếm; chặn đổi đơn vị tồn của mã còn cặp | C1, E8 (phần cặp mã) |

## 4. Khác với cách làm hiện tại (Thu mua, Kho cần biết)

| Chỗ | Trước | Sau P5 |
|---|---|---|
| Xóa mã (năm đường) | Theo bộ đếm P1 đến P4 | Thêm chặn khi mã có **cặp mã nhà cung cấp** (mọi trạng thái); câu báo nói *cặp mã nhà cung cấp* |
| Xóa nhà cung cấp: nút, xóa nhiều, CSV, hoàn tác lô Excel | Theo bộ đếm hiện có | Thêm chặn khi nhà cung cấp có cặp mã |
| Dòng *xóa* trong Excel danh mục Nhà cung cấp | **Xóa thẳng**, không qua bộ đếm (nhà cung cấp còn đơn mua hàng vẫn bị xóa vì đơn trỏ bằng chữ) | Đi qua bộ đếm như nút xóa: còn chứng từ hay cặp mã thì dòng đó báo lỗi, không xóa (quyết 15) |
| Xóa đơn vị, sửa hệ số đơn vị | Chặn khi mã, chứng từ, tính chất, định mức dùng | Chặn thêm khi là đơn vị bên họ của một cặp mã |
| Đổi đơn vị tồn của mã (mọi đường ghi) | Chặn khi đã có tồn, biến động kho | Chặn thêm khi mã còn cặp mã **chưa ngưng**: hệ số của cặp tính theo đơn vị tồn (quyết 13). Trống sang có vẫn luôn được |
| Màn Phân quyền | | **Không đổi**: không thêm khóa (quyết 1). Ai có `supplier.read` xem được **mọi** cặp mã: `_CATALOG_READ` của `seed.py` cấp `supplier.read` phạm vi `all` cho Trưởng phòng (`dept_head`, mọi phòng), Quản lý công ty (`company_head`), các vai Thu mua (`pur_staff`, `pur_dept_*`, `pur_admin`, Quản lý thu mua) và bốn vai trò Kho. Người chỉ có `product.read` thì không (câu chờ chốt 1) |

## 5. Xong khi

Mọi ca của C22 và phần cặp mã của C1, E8, F4, A1, A3 đến A5, A8, A10, A14 đạt theo [phase-03](phase-03-kiem-thu.md), gồm các ca (M) trên
MySQL 8.0 local (khóa ngoài thật, hai cột sinh và khóa duy nhất, so mã không phân biệt hoa thường theo collation `utf8mb4_unicode_ci`, duyệt
song song qua `TestClient` ra 400 không 500, migration lên / lùi / dừng giữa chừng); bài hợp đồng `resolve_supplier_item` cho Kho xanh;
ruff 0 lỗi; typecheck và lint `frontend-v2` 0 lỗi; `kiem_tai_lieu.py` không lỗi mới; bộ P1 đến P4 và cụm nhà cung cấp không đỏ thêm; agent
rà chấm trên mã thật. **Phần nợ:** mục 8.

## 6. Điều tự quyết (duyệt cùng kế hoạch)

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | **Không thêm khóa quyền**, dùng khóa có sẵn theo tệp 01 mục 9 và 15.1 điểm 3, 12: đọc gác `require_any(("bom","read"), ("supplier","read"))`; thêm, sửa, đặt mặc định, ngưng, mở lại, xóa gác `product.write` (cặp mã là dữ liệu của mã, cùng nếp giá trị tính chất P2); duyệt gác `product.approve` (cùng nếp từ điển tính chất P2). Lý do: cặp mã không có công thức, không có tiền; người cần đọc là Thu mua và Kho, đều đã có `supplier.read`; không phải khai thêm mười chỗ và bài đếm 97 giữ nguyên. Hệ quả đã nhận (rà N4): mọi Trưởng phòng, Quản lý công ty cũng đọc được tên, mã bên họ, đơn vị, hệ số của mọi cặp, vì `supplier.read` nằm trong `_CATALOG_READ` | Khóa mới `product_supplier_code`: khai mười chỗ như khóa `bom` của P4 (phase-01 mục 9 của P4), bài đếm 97 thành 98, nằm trong `_SYS_ENTITIES` hay không tùy ai được duyệt; đổi chín dòng `require` ở hai controller |
| 2 | Module riêng `backend/app/modules/product_supplier_code/` (tệp 01 mục 2 ghi đặt trong `product/`): `product/controller.py` đã 318 dòng, `product/service.py` đếm tham chiếu bằng nhập muộn nên module riêng tránh vòng nhập | Dời tệp vào `product/`, đổi đường nhập ở `main.py` và bài kiểm |
| 3 | Luật 22 do **cơ sở dữ liệu chặn**, không chỉ service: cột sinh `default_slot` (`CASE WHEN is_default = 1 THEN 1 END`) với unique `(product_id, supplier_id, stock_condition, default_slot)`; cột sinh `resolve_slot` (`CASE WHEN status = 2 AND supplier_item_code <> '' THEN 1 END`) với unique `(supplier_id, supplier_item_code, stock_condition, resolve_slot)`. `NULL` không đụng nhau nên chỉ dòng mặc định, dòng đã duyệt có mã mới bị so. Cùng cách ba cột sinh của `tab_bom` (đã chạy trên MySQL 8.0, 8.4, SQLite) | Bỏ hai cột sinh: chỉ service kiểm, hai người duyệt cùng lúc có thể ra hai cặp mơ hồ |
| 4 | Chỉ mục `(product_id, supplier_id)` của tệp 01 mục 10.2 **thay bằng** unique mặc định ở quyết 3 (cùng hai cột đầu, A5 cấm chỉ mục trùng lặp). Giữ unique thiết kế `(supplier_id, supplier_item_code, product_id, stock_condition)` và `(status)` | Giữ cả hai: thêm một chỉ mục, bài A5 khai ngoại lệ |
| 5 | `product_id`, `supplier_id`, `stock_condition` **không sửa** sau khi thêm (là bộ của dòng mặc định); muốn đổi thì xóa rồi thêm | Cho sửa: thêm nhánh chuyển cờ mặc định giữa hai bộ ở `write_service.py` |
| 6 | Sửa cặp **đã duyệt** ở ô then chốt (`supplier_item_code`, `supplier_unit_id`, `conversion_factor`) thì cặp về *chờ duyệt*, xóa `approved_at`, `approved_by`, câu trả nói rõ; sửa tên bên họ, ghi chú thì giữ trạng thái. Không thế thì người có `product.write` vượt được bước duyệt | Giữ trạng thái: bỏ một nhánh ở `write_service.py` |
| 7 | Vòng đời: thêm vào 1; duyệt 1 sang 2 (`product.approve`); ngưng 1 hoặc 2 sang 3 (`product.write`, ngưng làm *giảm* phạm vi đổi mã nên không cần duyệt); mở lại 3 sang 1 (phải duyệt lại); xóa được ở mọi trạng thái (cặp không bị bảng nào trỏ; Kho chép hệ số sang dòng của mình) | Chặn xóa cặp đã duyệt: một điều kiện ở `write_service.py` |
| 8 | Mặc định: dòng đầu chưa ngưng của bộ tự nhận; ngưng hay xóa dòng mặc định thì dòng kế tiếp của bộ tự nhận, ưu tiên **cặp đã duyệt** rồi mới tới cặp chờ duyệt, trong mỗi nhóm `id` nhỏ nhất (rà gợi ý 2: chiều thuận về sau đọc `is_default`) (không có thì bộ không có mặc định); dòng ngưng luôn `is_default` sai; đổi cờ đi từng bước có `flush` giữa (bẫy thứ tự `UPDATE` theo khóa chính của P4) | Không tự đôn: bỏ hàm `promote_next_default` |
| 9 | Mã bên họ: schema bỏ khoảng trắng hai đầu (kể cả khoảng trắng không ngắt) và **bỏ ký tự định dạng vô hình** (nhóm Unicode `Cf`, như U+200B) trước khi lưu; **so không phân biệt hoa thường, dấu** ở mọi chỗ. Bảng **ghim collation `utf8mb4_unicode_ci`** trong `create_table` (rà N2: máy chủ mặc định `utf8mb4_0900_ai_ci`, `procurement` đã có một bảng theo mặc định đó). Hàm `normalize_item_code` (một chỗ, bài học N3 của P4) được chỉnh **cho khớp collation đã ghim**: NFKD bỏ dấu, casefold, **không** gộp `Đ` với `D` (unicode_ci coi là hai chữ). Mã rỗng được lưu (họ chỉ có tên) nhưng không bao giờ dùng để đổi ngược | So phân biệt hoa thường: ghim `utf8mb4_bin` và bỏ hàm chuẩn hóa |
| 10 | Hàm đổi mã có **bản nhiều mã** `resolve_supplier_items(db, supplier_id, items)` (một truy vấn nạp mọi cặp chờ duyệt, đã duyệt của nhà cung cấp đó cho các tình trạng được hỏi, khớp trong Python), vỏ `resolve_supplier_item(...)` đúng chữ ký tệp 01 trả `SupplierItemMatch` hoặc `None`. Bản nhiều mã trả **lý do** khi không đổi được: `empty_code`, `pending_only` (chỉ có cặp chờ duyệt), `not_found`, `ambiguous` (các cặp đã duyệt khớp trỏ **từ hai `product_id` khác nhau** trở lên, đếm theo mã của mình chứ không theo số dòng, rà gợi ý 1), `bad_condition`. Tệp tồn của nơi gia công có hàng trăm dòng nên không gọi từng mã. Hỏi tới 500 mã thì câu lọc thêm `supplier_item_code IN (<mã thô>)` (collation đã ghim gộp hoa thường, dấu như hàm chuẩn hóa), nhiều hơn thì nạp mọi cặp của nhà cung cấp; vẫn một truy vấn (rà gợi ý 6) | Chỉ vỏ một mã: Kho gọi lặp, số truy vấn tăng theo dòng tệp |
| 11 | Tình trạng **4 (chờ kiểm)** khi đổi mã thì tra như 1 (cặp mã chỉ có 1, 2, 3; hàng chờ kiểm bên họ ghi bằng mã thường); 2 và 3 tra **đúng** tình trạng, không lùi về 1 | Lùi về 1 khi 2, 3 không có cặp riêng: một nhánh ở `resolve.py`, trả kèm `matched_condition` |
| 12 | Hệ số: `> 0`, tối đa đúng giá trị lớn nhất của cột `DECIMAL(18,6)` (`999999999999.999999`, bài học N6 của P4), tối đa 6 số lẻ. Khi `supplier_unit_id` và đơn vị tồn của mã cùng một nhóm vật lý (khối lượng, thể tích, dài, diện tích) đều có hệ số: không gửi hệ số thì **tự tính** `hệ số bên họ ÷ hệ số đơn vị tồn` làm tròn 6 số lẻ nửa lên (ra 0 thì 400 *chọn đơn vị khác*); gửi khác số tự tính thì **cảnh báo** `factor_differs_from_units`, vẫn lưu. Nhóm đếm, đóng gói (thùng 24 chai) không tự tính | Chặn thay vì cảnh báo: một dòng ở `unit_factor.py` |
| 13 | **Chặn đổi đơn vị tồn** (từ đơn vị này sang đơn vị khác hay về trống) của mã còn cặp mã chưa ngưng: hệ số của cặp tính theo đơn vị tồn, đổi đơn vị là đổi lượng Kho nhận. Một lời gọi thêm trong `_check_unit_change_allowed` của `product/sync_rules.py` (bộ nghe chung tám đường ghi); hàm đếm để ở module mới | Không chặn mà đưa cặp đã duyệt về chờ duyệt: hàm trong bộ nghe `before_flush` sửa dòng của bảng khác, phải soát nhật ký và thứ tự đẩy |
| 14 | Đặt mới (thêm cặp; sửa `supplier_unit_id`) mới kiểm *đang dùng*: mã không ở trạng thái ngưng (`biz_status` 3), nhà cung cấp `is_active`, đơn vị có thật; cặp cũ trỏ thứ nay đã ngưng gửi lại nguyên vẫn lưu được (bẫy N2 của P2). Nhà cung cấp **không** cần cờ nơi gia công (cặp mã áp cho cả nhà cung cấp vật tư bao bì) | Bắt nơi gia công: một điều kiện ở `write_rules.py` |
| 15 | Adapter Excel danh mục **Nhà cung cấp** thêm điểm cắm `before_delete` gọi `supplier.service.ensure_deletable` (khuôn `product_before_delete` của P1). Hiện dòng *xóa* xóa thẳng; khóa ngoài mới chỉ bị bắt thành câu chung *có thể đang được tham chiếu*, còn chứng từ trỏ bằng chữ (đơn mua hàng) thì không bị bắt | Bỏ: dòng xóa Excel vẫn xóa nhà cung cấp còn đơn mua hàng (lỗi cũ từ ai-CR-169) |
| 16 | Cặp mã chặn xóa mã ở **mọi trạng thái** (luật 1 của tệp 01 kể *cặp mã nhà cung cấp* là bảng trỏ), câu báo hướng người dùng xóa cặp trước | Coi cặp là dữ liệu của mã như giá trị tính chất: xóa cặp trong `delete_product_links` thay vì đếm |
| 17 | **Không khóa tên** (khác P4: không có đồ thị nhiều mã). Mọi câu đọc để quyết ghi là đọc khóa (`core.row_locking.lock_row`, `lock_rows`: bộ của dòng mặc định; lúc duyệt chỉ các cặp đã duyệt **cùng mã bên họ** với lô, gộp chung một câu với chính các dòng của lô theo `id` tăng, không khóa dải cả nhà cung cấp: rà N1 đo thấy khóa dải làm hai người duyệt hai mã khác nhau vẫn ra 1213); mọi `flush` qua `flush_or_conflict`, mọi commit qua `commit_or_conflict` (bài canh không `db.flush()` trần trong module). Hai người thêm dòng đầu của cùng một bộ: khóa khoảng của InnoDB ra 1213 thành 409, hay khóa duy nhất ra 400; không 500 | Thêm khóa tên theo nhà cung cấp: dùng `core.named_lock` như `bom/write_guard.py` |
| 18 | Duyệt nhiều cặp: tối đa 500 id, **cả lô hoặc không gì**; id đã duyệt thì bỏ qua (đếm), id đã ngưng hay không có thì 400; xung đột với cặp đã duyệt hay **giữa hai cặp trong cùng lô** thì 400 liệt kê tối đa 20 dòng. Một câu đọc khóa cho cả lô và các cặp đã duyệt cùng mã bên họ (quyết 17); số truy vấn cố định theo lô | Duyệt từng dòng, lô thành công một phần: trả danh sách kết quả từng id |
| 19 | Nhật ký: bộ theo dõi tự động ghi từng dòng của bảng (ghi ORM từng dòng); thêm **một** hành động `product_supplier_code` (*Đổi mã theo nhà cung cấp của sản phẩm*) ghi ở **cấp mã** (`record(db, uid, "product", product_id, ...)`) sau commit, tóm tắt (thêm, sửa, duyệt, ngưng, mở lại, xóa, đổi mặc định; kèm mã bên họ và tên nhà cung cấp), bọc `try/except` ghi log như `safe_record` của P4. Duyệt nhiều cặp: một dòng cho mỗi mã. **Không che** cột nào ở nhật ký thay đổi và nhật ký yêu cầu: cặp mã không có công thức, không có tiền | Che: thêm cột vào `_table_field_denylist` và khóa vào `logging_policy` |
| 20 | Đường đọc gác `require_any` nên phạm vi phải theo **khóa người đó giữ**: `apply_scope(..., "supplier", ...)` với người chỉ có `bom.read` ra `false()` (không grant nào) và danh sách rỗng. Hàm `pick_read_entity(db, user)` trả `"supplier"` nếu có `supplier.read`, không thì `"bom"` (`require_any` bảo đảm có một); **controller gọi thẳng** `apply_scope(query, Model, read_entity, ...)` và `get_scoped(..., read_entity, ...)` (cả hai PUBLIC nên kết quả như HỢP). Mỗi tệp controller tự chứa lời gọi `apply_scope` / `get_scoped` vì bài BB-4 đếm chuỗi theo **từng tệp** (rà N5); không xin miễn trừ | Gác một khóa: bỏ `pick_read_entity` |
| 21 | Tài liệu API ở `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md`, dòng `Mã backend:` thêm `product_supplier_code` | Dời sang Mặt hàng |
| 22 | Ngưng kèm ghi chú: ghi chú ngưng tối đa 200 ký tự, chép vào đầu `note`; **kiểm độ dài sau khi ghép trước khi ghi**, quá 500 thì 400 *ghi chú sau khi ghép dài quá 500 ký tự, rút gọn ghi chú cũ hay ghi chú ngưng* (rà N3: MySQL strict ném `DataError`, `flush_or_conflict` không bắt, ra 500). Không tự cắt chữ của người dùng | Tự cắt phần cuối ghi chú cũ: một nhánh ở `write_service.py` |

## 7. Câu chờ chốt (mặc định áp dụng nếu anh Được không đổi)

| # | Câu | Mặc định |
|---|---|---|
| 1 | Dùng khóa có sẵn thay vì khóa mới (quyết 1). Rủi ro thật (rà N4): `supplier.read` nằm trong `_CATALOG_READ` của `seed.py` nên ngoài Thu mua và bốn vai trò Kho, **mọi Trưởng phòng (`dept_head`) và Quản lý công ty (`company_head`) cũng đọc được mọi cặp mã** (tên, mã bên họ, đơn vị, hệ số; không có tiền, không có công thức) | **Chấp nhận** (đúng tệp 01 mục 15.1 điểm 12: *người có quyền định mức hoặc quyền nhà cung cấp*). Nếu đổi: thêm khóa riêng `product_supplier_code` như khóa `bom` của P4 (khai đủ các chỗ ở tệp 01 mục 9, bài đếm 97 thành 98, `_SYS_ENTITIES`), đổi gác đọc ở hai controller |
| 2 | Ai duyệt cặp mã trước khi P6 có vai trò mẫu Sản xuất | Người có `product.approve`: hôm nay là Quản lý thu mua và `admin` (Quản lý thu mua tự nhận mọi hành động trên khóa `product`) |
| 3 | Sửa mã bên họ, đơn vị, hệ số của cặp đã duyệt đưa cặp về chờ duyệt (quyết 6) | Có |
| 4 | Tình trạng *chờ kiểm* tra như *thường*; *lỗi*, *thu hồi* không lùi về *thường* khi không có cặp riêng (quyết 11) | Như quyết 11 |
| 5 | Chặn đổi đơn vị tồn của mã còn cặp chưa ngưng (quyết 13) | Chặn |
| 6 | Dòng xóa Excel nhà cung cấp đi qua bộ đếm (quyết 15, đổi hành vi cũ) | Có |

## 8. Phụ thuộc, nợ, rủi ro

Trước: P1 (`tab_supplier.is_active`, `StockCondition`, `tab_unit` có nhóm và hệ số, `stock_unit_id`, `biz_status`, bộ đếm năm đường xóa,
`product/sync_rules.py`), P4 (`flush_or_conflict`, `core/row_locking.py`, nếp bài canh). Không cần P2, P3. Sau: **Kho K3** gọi
`resolve_supplier_items` khi nạp tệp tồn của nơi gia công, chép `conversion_factor` và mã của mình sang `tab_stock_recon_line` (cột
`partner_unit` của Kho là chữ: lấy `supplier_unit_name` khi tệp không ghi); **P6** vai trò mẫu (ai duyệt), lịch sử của mã thấy cặp mã (F9),
nhật ký B15; **P7** nạp từ sheet *đồng bộ mã với nơi gia công* (chưa đọc, tệp 01 mục 16) vào chờ duyệt qua `write_service.create_pair` (không
chèn SQL thẳng), ánh xạ tên nhà cung cấp, rồi duyệt nhiều cặp; **P9** màn B13 (xuất Excel), tab trên trang mã, màn duyệt; **đơn gia công**
(sau này) cần hàm chiều thuận dùng `is_default`.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| **Một mã bên họ trỏ nhiều mã của mình** (hai người duyệt cùng lúc, hay sửa cặp đã duyệt) làm Kho đổi sai mã | Trung bình x Cao | Quyết 3 (khóa duy nhất trên cột sinh), quyết 6, quyết 17; kiểm trước bằng đọc khóa để câu báo nêu mã đang chiếm; ca (M-T) hai luồng duyệt hai cặp xung đột: một 200, một 400, **ca đối chứng bỏ cột sinh phải ra hai cặp** |
| **Trùng cặp mã** khác nhau chỉ ở hoa thường, dấu, khoảng trắng, ký tự vô hình: SQLite phân biệt, MySQL không; collation đổi theo môi trường nếu bảng không ghim | Trung bình x Trung bình | Quyết 9: ghim `utf8mb4_unicode_ci`, schema bỏ khoảng trắng và ký tự `Cf`, hàm chuẩn hóa chỉnh khớp collation. Hai chỗ lệch đã đo ở rà N2: `Đ` / `D` (unicode_ci tách; hàm chuẩn hóa nay cũng tách) và U+200B (unicode_ci gộp; schema nay bỏ trước khi lưu). Còn lệch chưa biết thì khóa duy nhất bắt, `flush_or_conflict` ra 400 câu chung, không 500; hàm đổi mã ra `ambiguous` thay vì đoán. Ca (M) ghi bảng đo của rà N2 làm kết quả mong đợi |
| **Hệ số, đơn vị bên họ** sai chiều hay mất nghĩa: hiểu ngược *1 bên họ bằng bao nhiêu bên mình*; 6.420 mã trống đơn vị tồn; đổi đơn vị tồn sau khi có cặp; đổi hệ số của đơn vị | Trung bình x Cao (Kho nhập sai số) | Docstring và tên trường ghi công thức `lượng của mình = lượng bên họ x conversion_factor`; quyết 12 (tự tính, cảnh báo lệch), quyết 13 (chặn đổi đơn vị tồn); đăng ký `supplier_unit_id` vào sổ `unit` nên hệ số đơn vị đã dùng bị khóa; mã trống đơn vị: cảnh báo `product_no_stock_unit`, hàm đổi mã trả `stock_unit_id = None` để Kho báo |
| **Xóa nhà cung cấp, mã, đơn vị có cặp** ra 500 hay xóa lọt (khóa ngoài RESTRICT trên MySQL; SQLite bộ kiểm không bật khóa ngoài) | Trung bình x Trung bình | Bộ đếm theo id ở `product/service`, `supplier/service`; sổ `unit`; quyết 15; năm đường xóa mỗi bảng cha một ca trên fixture `fk_db`; một ca (M) mỗi bảng cha; lỗi khóa ngoài lọt bộ đếm thành 400 |
| Bộ nghe `before_flush` của mã chạy ở mọi lần đẩy cả hệ; lời gọi đếm cặp làm chậm hay nổ vòng nhập | Thấp x Trung bình | Chỉ chạy khi `stock_unit_id` đổi từ có sang khác (thoát sớm như hiện nay); nhập muộn trong thân hàm; ca nhập Excel mã đổi đơn vị có cặp: dòng đó lỗi, lô không hỏng cả lượt |
| `require_any` cộng `apply_scope` một khóa làm danh sách rỗng với người chỉ có `bom.read`; BB-4 đỏ vì lời gọi phạm vi nằm ngoài tệp controller | Trung bình x Thấp | Quyết 20; ca người chỉ có `bom.read`, chỉ có `supplier.read`, chỉ có `product.read`, vai `dept_head`; chạy bài BB-4 không miễn trừ |
| Duyệt cả lô (P7) đụng khóa chết giả với người duyệt mã khác của cùng nhà cung cấp | Trung bình x Trung bình | Quyết 17: chỉ khóa cặp cùng mã bên họ, một câu theo `id` tăng; ca đồng thời *hai mã khác nhau đều 200* |
| Ghép ghi chú ngưng tràn cột thành 500 | Thấp x Thấp | Quyết 22; ca ghi chú 500 ký tự rồi ngưng kèm ghi chú |
| Duyệt nhiều cặp một lô quá lớn giữ khóa lâu | Thấp x Thấp | Trần 500; số truy vấn cố định (ca đếm 2 và 200 id) |
| Migration treo vì chờ khóa siêu dữ liệu trên `tab_product`, `tab_supplier`, `tab_unit` (khóa ngoài mới) | Thấp x Cao | `SET SESSION lock_wait_timeout = 60` ngay đầu `upgrade`; ca (M) giữ giao dịch đọc `tab_supplier` |
| Cột sinh làm `--autogenerate` trôi | Thấp x Trung bình | Migration viết tay; ca (M) autogenerate sau khi lên không sinh dòng nào chạm bảng mới |
| Sheet thật có cột khác thiết kế (chưa đọc), P7 phải đổi bảng | Trung bình x Trung bình | P5 bám đúng tệp 01 mục 4.7; P7 đọc sheet trước, thiếu cột thì migration riêng của P7 |
| Hai đầu migration: `origin/erp-v2` đã có `stock812`, `stock813` (Kho) mà nhánh này chưa có | Cao x Thấp | `alembic heads` ngay trước commit; gộp nhánh thì bản gộp (đã gặp cùng chỗ ở P4) |

Lùi: `alembic downgrade` bỏ `tab_product_supplier_code` (chưa có thì bỏ qua); revert commit. Không đổi cột nào của bảng cũ nên lùi không mất dữ
liệu ngoài bảng mới.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Rà cổng 2, sửa kế hoạch, anh Được duyệt | 0,5 ngày |
| 2 | Bộ mã, model, migration chạy lại được; lên, lùi, lên trên `procurement` và bản sao `prod_snap` | 0,75 ngày |
| 3 | Service thêm, sửa, mặc định, ngưng, mở lại, xóa; hệ số tự tính; luật đặt mới | 1,25 ngày |
| 4 | Duyệt nhiều cặp, kiểm mơ hồ; `resolve_supplier_items` và bài hợp đồng | 1 ngày |
| 5 | Đường đọc, ghép phạm vi, nhật ký; chặn xóa (mã, nhà cung cấp gồm Excel, đơn vị), chặn đổi đơn vị tồn | 1 ngày |
| 6 | Script (M) và ca đồng thời qua `TestClient` kèm đối chứng, cổng kiểm, tài liệu, agent rà mã | 1,25 ngày |

Tổng khoảng **5,75 ngày**. `down_revision`: chạy `alembic heads` ngay trước commit (hiện đầu là `dinhmuc814` trên `feature-product`).

**Dữ liệu thật:** P5 xong được **không cần** dữ liệu thật (sheet đồng bộ mã chưa đọc). Bài kiểm dùng mã giả số 9 của `03-truy-xuat.py`
(CHT9001, NAP9001, NLT9001, HH9036) và nhà cung cấp giả *Nơi gia công A (giả)* `NGC9001`, *Nhà cung cấp B (giả)* `NCC9002`; mã bên họ giả
dạng `A-001`, `A-001-L`. **Cấm** chép mã, tên nhà cung cấp, mã bên họ của sheet hay của khối `supplier_codes` trong tệp mẫu vào bài kiểm,
báo cáo; báo cáo chỉ ghi số đếm và thời gian.

## 10. Khác với chữ của thiết kế (tệp 01, 03)

Ghi vào tệp 01 mục 15.1 trong cùng commit với mã.

| Chỗ | Thiết kế ghi | Kế hoạch làm | Quyết |
|---|---|---|---|
| Chỗ để mã | `product/` | Module `product_supplier_code/` | 2 |
| Luật 22 *một mặc định*, *đổi ngược không mơ hồ* | Luật service | Thêm hai cột sinh và hai khóa duy nhất | 3 |
| Chỉ mục `(product_id, supplier_id)` | Có | Thay bằng unique mặc định cùng hai cột đầu | 4 |
| Hàm đổi mã | `resolve_supplier_item(nhà cung cấp, mã bên họ, tình trạng)` trả mã hoặc không có | Thêm bản nhiều mã kèm lý do; tình trạng 4 tra như 1 | 10, 11 |
| Đơn vị tồn của mã (luật 3) | Chặn đổi khi có tồn, biến động kho | Chặn thêm khi còn cặp mã chưa ngưng | 13 |
| Mặc định khi dòng mặc định ngưng, bị xóa | Không nói | Dòng chưa ngưng `id` nhỏ nhất tự nhận | 8 |
| Sửa cặp đã duyệt | Không nói | Ô then chốt đổi thì về chờ duyệt | 6 |
| Collation | Không nói | Ghim `utf8mb4_unicode_ci` cho bảng; mã bên họ bỏ ký tự vô hình trước khi lưu | 9 |
| Chép `product_code` lên bảng mới (luật 6.9 của cụm Sản xuất) | Tệp 01 mục 4.7 không có cột | **Không chép**: không bảng cũ nào nối vào bảng này bằng chuỗi mã; danh sách và hàm đổi mã nối `tab_product` lấy mã (rà gợi ý 4) | |

## 11. Sửa theo rà cổng 2 (bản 0.2)

| Mục rà | Sửa ở |
|---|---|
| N1 khóa dải khi duyệt ra 1213 giả | Quyết 17, 18; mục 8 (rủi ro); phase-01 mục 4.5; phase-03 mục 4 ca 1, ca 1b |
| N2 hướng lệch collation / Python, ghim collation | Quyết 9; mục 8, 10; phase-01 mục 3, 3.1, 4.1, 5; phase-03 dòng *Collation*, A1 |
| N3 ghép ghi chú ngưng tràn 500 | Quyết 22; phase-01 mục 4.3; phase-03 C22 (mặc định) |
| N4 phạm vi người đọc rộng hơn câu cũ | Mục 4, quyết 1, câu chờ chốt 1; phase-03 F4 (ca `dept_head`) |
| N5 BB-4 đếm theo từng tệp controller | Quyết 20; phase-01 mục 6, 7, 10 |
| Gợi ý 1 `ambiguous` theo mã của mình | Quyết 10; phase-01 mục 5; phase-03 R9b |
| Gợi ý 2 đôn mặc định ưu tiên cặp đã duyệt | Quyết 8; phase-01 mục 4.3; phase-03 C22 |
| Gợi ý 3 tên database tạm của script | Giữ nguyên (đã đủ) |
| Gợi ý 4 không chép `product_code` | Mục 10 |
| Gợi ý 5 kết quả chấp nhận của ca đồng thời 4, 5 | phase-03 mục 4 |
| Gợi ý 6 lọc `IN` khi hỏi ít mã | Quyết 10; phase-01 mục 5 |

## 12. Tiến độ lập trình (12/12/2026)

- [x] P5-01 migration `mancc815` chạy lại được (lên, lùi, lên, hai lần, dừng giữa chừng, collation sai, chờ khóa 1205 trên MySQL 8.0)
- [x] P5-02 bộ mã `SupplierCodeStatus`, `statuses.ts` sinh lại
- [x] P5-03, P5-04 thêm, sửa, đặt mặc định, ngưng, mở lại, xóa; hệ số tự tính; luật đặt mới
- [x] P5-05 duyệt một hay nhiều cặp (tối đa 500, cả lô hoặc không gì)
- [x] P5-06 `resolve_supplier_items` / `resolve_supplier_item` và bài hợp đồng cho Kho
- [x] P5-07 danh sách lõi B13, chi tiết; đọc gác `require_any(bom.read, supplier.read)`, phạm vi theo `pick_read_entity`; chín đường API, không thêm khóa quyền
- [x] P5-08 chặn xóa mã, nhà cung cấp (kể cả dòng xóa Excel), đơn vị bên họ; chặn đổi đơn vị tồn
- [x] Bài kiểm (S): ghi, duyệt, đổi mã, xóa và khóa, quyền và bài canh, API, quyền API; khai schema ở `test_canh_do_dai_o_chu_cr538.py`
- [x] Ca (M-W, M-T) trên MySQL: `kiem_san_pham_p5_mysql.py write` (migration, collation, ca đồng thời 1, 1b, 2, 3 qua service, ca 2, 3, 4, 5 qua `TestClient`, hai đối chứng đỏ); `measure`: đổi 2.000 mã dưới 200 ms, danh sách trang 50 dưới 100 ms
- [x] Tài liệu: `api.md`, tệp 01 (mục 4.7, 10.2, 11.6, 15.1 điểm 28 đến 33), tệp 03, README, change-log
- [x] Agent rà mã ([báo cáo](reports/ra-ma-sau-lap-trinh.md): 0 Chặn; N1, N2 đã sửa; G1, G2, G4 đã làm; G3, G5 ghi nhận)
- [x] N1 duyệt lô: id không có hoặc ngoài phạm vi cùng một câu, cả lô hoặc không gì (`approve_pairs(..., allowed=)`; bài `test_san_pham_p5_ra_ma_cr815.py`)
- [x] N2 `count_open_pairs` đọc khóa chia sẻ, khóa chết thành 409; ca MySQL hai phiên kèm đối chứng đỏ (`kiem_san_pham_p5_mysql_don_vi.py`)
- [x] G1 `before_delete` cho Excel Đơn vị tính; G2 ghi ở tệp 01 mục 11.6; G4 cặp đã ngưng không sửa ô then chốt (400, ghi ở `api.md`)
- [x] G6 `test_nhan_su_ncc_b03.py` đã được sửa (thêm `is_processor`, `is_internal` vào `_ncc`): sửa lỗi có sẵn từ P1 (duoc-CR-809), không do P5; khi commit `git add` riêng
- [x] Nợ ghi nhận (không làm ở P5): đường HTTP cho hàm đổi mã (P7 khi nạp tệp, P9 khi có màn thử đổi mã; thêm `POST /resolve` mỏng, gác `require_any`, trần 500 mục); G3 xét lại câu lỗi duyệt nếu `product` có phạm vi thật; G5 thứ tự khóa chưa thấy lỗi
- [x] Nhật ký task và commit do người điều phối
