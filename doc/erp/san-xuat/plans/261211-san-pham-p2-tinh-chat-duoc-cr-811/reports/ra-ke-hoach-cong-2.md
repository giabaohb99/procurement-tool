# Rà độc lập cổng 2: kế hoạch P2 phần Sản phẩm (tính chất của mã)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent rà (code-reviewer) | Hiệu lực | duoc-CR-<chưa cấp số> |

Đối tượng: `plan.md`, `phase-01-du-lieu.md`, `phase-02-man-hinh.md`, `phase-03-kiem-thu.md` bản 0.1/0.2. Đối chiếu: tệp 01 (4.0, 4.6, 5, 8, 9, 10, 11.3, 11.5, 15), tệp 03, `mau-san-pham.json`,
mã `erp-v2` (đầu `571e26d6a`), MySQL local `prod_snap` và `procurement` (chỉ đọc). Đo D3 trên database tạm `zz_p2_review_tmp` (đã xóa).

**Kết luận: Đạt sau khi sửa các mục Chặn (3 mục).** Kế hoạch bám thiết kế tốt: bốn bảng, khuôn khóa, quyền, trần 300/60, năm đường xóa đều đúng với mã thật.
Ba điểm làm hỏng chạy thật (khởi động prod, đổi hệ số đơn vị âm thầm sai số liệu, dữ liệu ban đầu không phủ nhóm Chai) phải sửa kế hoạch trước khi lập trình.

## 1. Số đo và điều đã kiểm đúng

| Điều | Kết quả | Ý nghĩa |
|---|---|---|
| `product.approve` có trong ma trận | Có: `ACTIONS` chứa `approve` cho mọi entity (`core/permissions.py:225`); `prod_snap.tab_permission`: `admin`, `pur_admin`, `pur_manager` có `can_approve = 1` trên `product`; `pur_staff` chỉ đọc; chưa dòng nào của mã dùng `require("product","approve")` | Trả lời câu 1 mục 7: ba vai trò có, không chỉ admin. `pur_staff` không có cả `write` nên không thêm được lựa chọn |
| Năm đường xóa đều qua `delete_product_links` | Nút `service.py:117-121`; xóa nhiều `controller.py:101`; CSV `controller.py:265`; Excel `product_import_hooks.py:27`; hoàn tác lô `:34` | Mục 3.5 đúng, một chỗ sửa là đủ cả năm |
| Bộ đồng bộ `before_flush` P1 va chạm bảng mới | Không: chỉ hoạt động khi phiên có `Product`/`Unit`/`ItemGroup` (`sync_rules.py:230-262`), thoát sớm với bảng khác | Không cần sửa |
| `change_tracker` tự theo dõi bảng mới | Có: mọi bảng ngoài `NO_LOG_TABLES` (`change_tracker.py:296-323`); chỉ ghi khi có `get_context()` nên seed / script không ghi | Đúng mục 6 của plan; xóa hàng loạt `query.delete()` thì KHÔNG ghi (xem G2) |
| Công thức đổi đơn vị | `số gốc = nhập × factor(nhập) ÷ factor(gốc)` đúng với `tab_unit` (ML 1, Lít 1000, Gram 1, Kg 1000, Tấn 1.000.000, mm 1, cm 10, m 1000, m2 1); 24 đơn vị trong `procurement` đều đã có nhóm. Đơn vị gốc của tính chất không phải `is_base` vẫn đúng công thức | OK, nhưng xem N2, N3 |
| Đơn vị ML, Gram, mm đủ trong `tab_unit` | Có trong `procurement` (id 5, 6, 13) và `standard_units.py:30-35`; `prod_snap` chưa có cột `category` (chưa qua P1) nên chỉ đủ sau migration P1 | P2 phải chạy sau P1, đã đúng |
| D3 lọc ba tính chất | 6.881 mã, 113.536 giá trị, ba `EXISTS` (chọn, khoảng số, có/không): 12 ms (có lọc phân loại), 18 ms (toàn bảng); `EXPLAIN`: `eq_ref`/`ref` trên khóa duy nhất `(source_type, source_id, attribute_id, value_option_id)`, "Using index" | Ngưỡng 200 ms dư xa. Hai chỉ mục phụ (`ix_opt`, `ix_num`) không được truy vấn tương quan dùng: chỉ cần khi sau này lọc từ phía giá trị (đếm theo tính chất) |
| MySQL ghi `DECIMAL(18,4)` | `0.00005` thành `0.0001` (nửa lên), `0.00004` thành `0.0000`; số > 10^14 báo 1264 (đã đo, strict mode) | Xem N2 |
| Khóa DB không ép "một dòng mỗi tính chất" ở kiểu chọn | Đã chèn hai dòng cùng `(mã, tính chất)` khác `value_option_id`: DB nhận cả hai | Phải do service giữ (xem N1) |
| Collation | `utf8mb4_unicode_ci`; `name_key`/`label_key` qua `fold()` là ASCII thường nên so chữ MySQL không lệch với so của Python; `code` sinh chữ thường | Ca (M) `Cổ chai`/`co chai` đủ cho phần tên; còn thiếu ca cho `code` (N6) |

## 2. Chặn

### B1. `ensure_standard_attributes` có thể làm API không khởi động lại được (`seed_prod`)

- `start.prod.sh:2` có `set -e`, dòng 47 `python -m app.seed_prod` không bọc `try`. Mỗi lần deploy chạy lại.
- Plan phase-01 mục 4 chỉ kiểm trùng theo `code`. Nhưng `tab_attribute.name_key` và `(attribute_id, label_key)` cũng unique. Ca thật: người dùng đổi tên tính chất `mau` thành *Màu sắc* (mã `mau` giữ nguyên), hoặc thêm lựa chọn nhãn *HDPE* mã `hdpe_2`; lần deploy sau, seed chèn `mau_sac` / `hdpe` trùng `name_key` / `label_key` thì `IntegrityError`, container `api` chết lặp, sửa tay trên prod.
- Cách sửa: trong `ensure_standard_attributes` kiểm trước theo **cả ba khóa** (`code`, `name_key`, `label_key`); trùng khóa tên mà khác `code` thì bỏ qua và log, không chèn; mỗi tính chất trong savepoint (`begin_nested`) và bắt `IntegrityError`; toàn hàm không bao giờ ném ra ngoài. Thêm ca (S): có sẵn tính chất tên *Màu sắc* mã `mau` rồi chạy hàm, kết quả 0 lỗi; ca khởi động `seed_prod` với dữ liệu xung đột.

### B2. Đơn vị đang dùng làm đơn vị tính chất không được vào sổ chặn xóa / khóa hệ số (`catalog/references.py`)

- Tệp 01 mục 11.3 (dòng 1018-1021) và 11.5 nói rõ: `tab_attribute.unit_id`, `tab_attribute_value.value_unit_id` phải đăng ký vào bộ chặn xóa đơn vị. Plan phase-01 mục 5 **không** liệt kê `catalog/references.py`.
- Hậu quả 1: xóa đơn vị đang là đơn vị của tính chất (khóa ngoài RESTRICT) ra lỗi khóa ngoài DB thay vì câu "đang được dùng" (design 11.5: bộ CRUD chung để thành 500).
- Hậu quả 2 (nặng hơn, âm thầm): luật đơn vị chặn đổi hệ số / nhóm / cờ gốc chỉ khi `reference_guard.count_references(db, "unit", ...)` có kết quả (`unit_rules.py:93`, sổ ở `references.py:37-44`). Không đăng ký thì sửa `Lít` từ 1000 sang số khác vẫn qua, trong khi `value_num` đã lưu theo hệ số cũ: mọi giá trị 1 Lít (lưu 1000 ML) thành sai mà không báo.
- Cách sửa: thêm vào `references.py` hai `Reference(Attribute, "unit_id", "tính chất")` và `Reference(AttributeValue, "value_unit_id", "giá trị tính chất")` cho `unit`; thêm ca (S): có giá trị nhập bằng Lít, sửa hệ số Lít thì 400; xóa ML đang là đơn vị gốc của *Dung tích* thì 400 câu "đang được dùng". Cũng chốt hộ mục 11.5 cho phân loại (xem Q2).

### B3. Dữ liệu ban đầu không phủ nhóm Chai (ánh xạ phân loại theo tên đúng một tên)

- Plan: bộ ô chỉ gán cho phân loại "có thật theo tên". Đo thật: trong `prod_snap.tab_item_group` (79 dòng) và `procurement` (73 dòng) **chỉ có `Nắp`, `Nhãn`, `Thùng`**; **không có `Chai` và `Thành phẩm`** (hai trong năm tên của `mau-san-pham.json` khối `item_group_attributes`). Chỉ có các nhóm con `Chai Pet`, `Chai Hdpe`, `Chai Nhôm`, `Chai Pape`, `Chai khác`...
- Và 269 mã có chữ phân loại `Chai` nhưng `item_group_id` NULL (không có dòng nhóm `Chai`), cùng 304 mã `ICARE` (đo trên `procurement.tab_product`): `GET /products/{pid}/attributes` ("tính chất của phân loại của mã") trả rỗng cho đúng nhóm có nhiều tính chất nhất (cổ chai, dung tích, trọng lượng, ganty).
- Bài kiểm "bộ ô cho các phân loại có thật" sẽ xanh giả (chỉ chạy trên fixture có sẵn tên `Chai`).
- Cách sửa: (a) chọn một trong hai và ghi vào plan: bảng ánh xạ tường minh trong `seed_data.py` (`Chai` gán cho nhóm tên bắt đầu `Chai`, `Nắp` cho `Nắp*`, `Nhãn` cho `Nhãn*`, `Thùng` cho `Thùng*`...; chủ dự án duyệt danh sách nhóm), hoặc (b) chấp nhận chỉ 3 nhóm và ghi rõ "Chai, Thành phẩm do người quản lý chép bộ ô (P9)"; (c) gửi sang P1 / Thu mua câu hỏi 269 mã `Chai` và 304 mã `ICARE` chưa có `item_group_id`. Thêm ca (S) với fixture mô phỏng đúng cây nhóm thật (`Chai Pet`, không có `Chai`).

## 3. Nên sửa

| # | Phát hiện | Chứng cứ | Cách sửa |
|---|---|---|---|
| N1 | Kiểu chọn: DB không giữ được "một dòng mỗi tính chất". Plan cho phép "xóa dòng cũ rồi thêm"; hai người cùng lưu hai lựa chọn khác nhau cho cùng mã đều thành công, ra hai dòng (đã đo). Thêm bẫy RR của MySQL: đọc dòng cũ bằng `SELECT` thường sau khi đã đọc mã (snapshot cũ) | phase-01 mục 3.4 dòng "Chọn (4)"; bộ nhớ `mysql-rr-lock-then-plain-select` | `UPDATE value_option_id` tại chỗ (không xóa rồi thêm) cho dòng có sẵn; câu đầu của `PUT` khóa dòng mã `SELECT ... FOR UPDATE` (rồi mới đọc các dòng giá trị, hoặc đọc chúng cũng bằng `FOR UPDATE`); `get_scoped` nằm TRƯỚC khóa sẽ tạo snapshot, nên thay bằng kiểm phạm vi + khóa trong cùng một câu hoặc đọc giá trị `with_for_update`. Thêm ca (M) hai luồng đổi lựa chọn cùng lúc: còn đúng một dòng |
| N2 | Tràn `DECIMAL(18,4)` sau đổi đơn vị: trần 10^13 đặt TRƯỚC khi nhân hệ số; Tấn thành Gram nhân 10^6, Kg thành Gram 10^3, m thành mm 10^3 nên 10^13 Tấn là 10^19: MySQL 1264 (đã đo). `DataError` có bộ xử lý chung (`main.py:305`) nhưng thông báo là chữ chung, nhật ký sự cố | phase-01 mục 2 ("tối đa 10**13 ở schema"), mục 3.4 | Kiểm trần SAU đổi: `abs(value) < 10**14` (400 câu rõ "vượt giới hạn"); schema giữ trần đầu vào nhỏ hơn (ví dụ 10^9). Thêm ca (S) và (M) Tấn lớn |
| N3 | Làm tròn: `Decimal.quantize` mặc định `ROUND_HALF_EVEN`, MySQL nửa lên (đo: `0.00005` thành `0.0001`). SQLite lưu số thực nên bài (S) không thấy lệch. Thêm: đơn vị nhóm vật lý có `factor_to_base` NULL không bị luật đơn vị cấm (`unit_rules.py:63-70` chỉ buộc hệ số khi `is_base`), chia cho `None` là lỗi 500 | phase-01 mục 3.4 ("làm tròn 4 số lẻ"); phase-03 C17 | Ghi rõ `ROUND_HALF_UP` trong `unit_conversion.py`; nhánh hệ số rỗng trả 400 "đơn vị chưa có hệ số quy đổi"; khi tạo tính chất kiểu số kiểm đơn vị gốc có `factor_to_base`; cân nhắc chỉ cho đơn vị `is_base` (mọi tính chất chuẩn đều là ML, Gram, mm) để khỏi mất độ chính xác 4 số lẻ khi gốc là đơn vị lớn (mm sang m) |
| N4 | Bài canh BB-4 sẽ đỏ vì "miễn trừ thừa": plan khai miễn trừ cho `product_attribute/controller.py` nhưng cùng tệp gọi `get_scoped` ở `/products/{pid}/attributes`. `test_bb4...` kiểm cả chiều ngược (`stale`, `test_pham_vi_luat_bat_bien.py:486`) | phase-01 mục 5, dòng sửa `test_pham_vi_luat_bat_bien.py` | Tách hai tệp: `controller.py` (từ điển, lựa chọn, bộ ô: miễn trừ, lý do `product` PUBLIC) và `value_controller.py` (giá trị theo mã, có `get_scoped`: không miễn trừ); hoặc không miễn trừ gì nếu mọi đường đều gọi hàm phạm vi. Cũng giữ mỗi tệp dưới 200 dòng |
| N5 | Khuôn dữ liệu ban đầu mâu thuẫn nguồn: json có **16** tính chất nhưng `khoang_dung_tich` mang `is_system: false` và `_explain: "ví dụ tính chất do người dùng tự tạo"` (32 lựa chọn tổng, 31 nếu bỏ nó). Plan đặt `is_system = true` cho cả 16 và nạp vào prod; `seed_prod` cam kết không nạp dữ liệu mẫu | `mau-san-pham.json` khối `attributes`; phase-01 mục 4; docstring `seed_prod.py:1-20` | Seed 15 tính chất hệ thống + 31 lựa chọn; bỏ `khoang_dung_tich` (hoặc cho vào `seed.py` local nhưng không vào prod, `is_system = false`). Sửa số trong ca "16 tính chất, lựa chọn đúng số" |
| N6 | Seed không đè được ý người dùng khi: (a) người dùng cố ý bỏ hết bộ ô của một nhóm (nhóm có 0 dòng) thì lần deploy sau lại gán; (b) xóa một lựa chọn chưa dùng của tính chất hệ thống thì lần deploy sau lại chèn lại (plan: "thêm lựa chọn còn thiếu theo `code`"); (c) nhóm đổi tên, hoặc nhóm mới tạo tên `Chai` thì tự nhận bộ ô | phase-01 mục 4 ("chưa có bộ ô nào"); mục 3 plan P2-08 | Chỉ gán bộ ô và lựa chọn cho tính chất **vừa tạo trong lần chạy này**, hoặc ghi cờ "đã nạp bản N" (bảng cấu hình / một dòng trong `tab_setting`) để chạy một lần mỗi phiên bản bộ dữ liệu. Thêm ca (S): bỏ hết bộ ô rồi chạy lại, vẫn trống |
| N7 | Sinh mã: tài liệu chỉ nêu hậu tố `_2` cho tính chất, chưa nói: tên toàn ký hiệu (ví dụ *Ø*, *%*) cho mã rỗng; hai nhãn lựa chọn khác nhau cho cùng mã (*A-B* và *A B*); cắt về 50 ký tự rồi thêm hậu tố; so `code` không phân biệt hoa thường ở MySQL còn SQLite thì phân biệt | phase-01 mục 3.1, 3.2 | Hàm sinh mã dùng chung: bỏ dấu, chữ thường, `[^a-z0-9]+` thành `_`, rỗng thì `attr`/`opt`, cắt 50 chừa chỗ cho hậu tố, kiểm trùng theo `fold`. Ca (S) cho từng nhánh |
| N8 | Hợp đồng API mơ hồ: (a) mục 3.1 "ngưng ẩn ô ở mọi mã" nhưng mục 3.4 GET "cộng tính chất đã có giá trị" (có trả tính chất ngưng không?); (b) `PUT` nhưng ngữ nghĩa là cập nhật từng phần; (c) "`null` để xóa" lẫn với "trường vắng" (kiểu có/không có ba trạng thái *có/không/chưa ghi*) | phase-01 mục 3.1, 3.4 | (a) trả cả tính chất ngưng có giá trị kèm `is_active=false`, ô ẩn là việc của giao diện; (b) dùng `PATCH` hoặc ghi rõ "phần chênh"; (c) mỗi phần tử `{attribute_id, value}` một trường `value` đa hình hoặc cờ `clear: true`, validator đúng một giá trị; dùng `exclude_unset`. Thêm trần `max_length=60` cho danh sách đầu vào và trần cho `PUT /item-groups/{id}/attributes` ở schema (luật `backend-input-limits.md`), không chỉ ở service |
| N9 | Cổng nhập đơn vị: plan bắt `value_unit_id` khi tính chất có đơn vị, gửi thiếu là 400; giao diện P9 nên mặc định đơn vị gốc | phase-01 mục 3.4 | Thiếu thì mặc định đơn vị của tính chất (không 400), hoặc ghi rõ trong tài liệu API |
| N10 | Nhật ký cho thay đổi từ điển: chỉ có dòng tự động ở cấp bảng (`id` dòng con), không có dòng hành động ở cấp "tính chất" như quy tắc tệp 01 mục 9 cho bảng con | tệp 01 dòng 837-838; plan mục 6 quyết 6 chỉ ghi cấp mã | Gợi ý nhẹ: `record(db, user.id, "product", attr_id, "attribute_change", ...)` hoặc chấp nhận chỉ nhật ký tự động; ghi quyết định |

## 4. Gợi ý

| # | Gợi ý |
|---|---|
| G1 | Xóa tính chất / lựa chọn: design 4.0 đòi cả `ON DELETE CASCADE` ở DB **và** `relationship(cascade="all, delete-orphan")` ở model, xóa qua ORM để nhật ký ghi từng dòng; plan chỉ nêu `ondelete`. Thêm quan hệ ở `Attribute.options` và `ItemGroup`-phía bộ ô (không import ngược vòng) |
| G2 | `delete_product_links` hiện xóa dây ảnh bằng `.delete(synchronize_session=False)` (`service.py:112-114`). Mở rộng cho giá trị: xóa bằng vòng ORM (tối đa 60 dòng mỗi mã) để `change_tracker` ghi được, hoặc ghi rõ lý do chấp nhận mất vết (đã có dòng `delete` ở cấp mã) |
| G3 | `core/code_sets.py` không cần sửa: `product_codes` đã được nạp ở dòng 30. Chỉ khai thêm hai bộ trong `product_codes.py`, rồi `gen_status_ts.py` |
| G4 | Hoàn tác lô Excel mà lô đó đã xóa mã (`was_new = 2`) dựng lại mã mới thì giá trị tính chất đã xóa không phục hồi (cùng tình trạng với dây ảnh); ghi vào tài liệu |
| G5 | Giữ số CR: dải số chung mọi tiền tố, plan còn `<chưa cấp số>`; đặt chỗ và đẩy lên `origin/erp-v2` trước khi lập trình (bài học CR-758/761) |
| G6 | `down_revision` phải lấy lúc viết: hiện đầu là `sanpham809`, nhưng cụm Kho (bao-CR-810) cùng nhánh có thể thêm đầu mới; chạy `alembic heads` ngay trước commit, hai đầu thì gộp migration |
| G7 | Mẫu `mau-san-pham.json` khối `attribute_values` lưu `value_num` theo **đơn vị người nhập** (1000 Lít, 280 cm) khác cách lưu thật (đơn vị gốc); P7 phải đổi qua `unit_conversion`, ghi vào tài liệu P7 |
| G8 | Danh mục tối đa 300 lựa chọn × số tính chất: `GET /api/attributes` kèm lựa chọn phải lấy bằng MỘT truy vấn `IN`, thêm ca đếm truy vấn như dòng "thoát sớm" của phase-03 |

## 5. Ca (M) đã đủ chưa

Chưa đủ. Plan có: 1 Lít lưu 1000, khóa duy nhất `value_option_id = 0`, `name_key` trùng, khóa ngoài thật, thời gian D3. Cần thêm: (1) hai luồng đổi lựa chọn cùng mã (N1); (2) tràn sau đổi đơn vị 1264 (N2); (3) làm tròn nửa lên `0.00005` (N3); (4) xóa đơn vị đang dùng 400, sửa hệ số 400 (B2); (5) `seed_prod` hai lần liên tiếp và với dữ liệu xung đột (B1, N6); (6) `ON DELETE CASCADE` thật khi xóa tính chất có bộ ô và lựa chọn, `RESTRICT` khi xóa tính chất có giá trị; (7) migration chạy hai lần liền (kiểm tồn tại) và lùi; (8) so `code` hoa/thường (`Mau` / `mau`). SQLite xanh giả ở: khóa ngoài (nếu không `fk_db`), kiểu số thập phân, độ dài `VARCHAR`, so chữ phân biệt hoa thường.

## 6. Ước lượng, thứ tự, rủi ro

- Ước lượng plan 4,75 ngày. Sau khi thêm B1-B3, N1-N9 và (M) bổ sung: khoảng **6 đến 6,5 ngày** (bước 3 dữ liệu ban đầu +0,5; bước 4 giá trị +0,5; (M) và cổng +0,5).
- Thứ tự bước hợp lý, giữ: bộ mã, model, migration, từ điển, giá trị, lọc, kiểm. Thêm vào bước 2-3: sổ `references.py` (B2) ngay khi có model. Lệnh soát C26 và `apply_attribute_filters` không phụ thuộc nhau, làm song song được.
- Rủi ro còn lại cao nhất: seed khởi động prod (B1); đổi hệ số đơn vị sai âm thầm (B2). Lùi: migration chỉ bốn bảng mới, lùi an toàn khi chưa có giá trị.

## 7. Điều chưa rõ

- Q1. Ánh xạ nhóm: danh sách phân loại thật nào nhận bộ ô `Chai`, `Nắp`, `Nhãn`, `Thùng`, `Thành phẩm`, và 269 mã `Chai` (và 304 mã `ICARE`) chưa có `item_group_id` xử lý ở P1 hay ở đâu?
- Q2. Xóa phân loại đang có bộ ô: design 4.0 nói `CASCADE`, design 11.5 nói đăng ký vào bộ chặn xóa phân loại. Chọn một (đề xuất: chặn như đơn vị, vì bộ ô là cấu hình người quản lý đã dựng).
- Q3. Tính chất ngưng có hiện ở GET của mã không (N8a).
- Q4. Ai đổi nhãn, ngưng lựa chọn: plan chọn `product.approve` (thiết kế chỉ nói thêm lựa chọn là `write`); chủ dự án xác nhận.
- Q5. `pur_staff` có `product.read` nhưng không `write`: người nhập tính chất ở P9 là vai trò nào (chỉ ba vai trò có `write`)?

**Status:** DONE_WITH_CONCERNS
**Summary:** Kế hoạch P2 bám thiết kế, đối chiếu khớp mã thật (năm đường xóa, quyền, tracker, D3 12-18 ms), kết luận Đạt sau khi sửa 3 mục Chặn và 10 mục Nên sửa; báo cáo ghi tại tệp này.
**Concerns:** Ba mục Chặn (seed làm API chết, đơn vị chưa đăng ký sổ chặn nên đổi hệ số âm thầm sai số, dữ liệu ban đầu không phủ nhóm Chai); chưa sửa mã nguồn nào; database tạm đã xóa.
