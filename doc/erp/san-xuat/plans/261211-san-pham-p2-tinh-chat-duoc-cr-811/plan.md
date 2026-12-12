# P2 phần Sản phẩm: tính chất của mã

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 11/12/2026 | anh Được (NSU231) | Anh Được duyệt 11/12/2026, bốn câu mục 6 và 7 theo mặc định; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (3 mục Chặn, 10 Nên sửa); đang lập trình | duoc-CR-811-san-pham-p2-tinh-chat |

Trạng thái kế hoạch: **xong trên nhánh `feature-product`** (duyệt theo mặc định 11/12/2026, số CR duoc-CR-811; chưa gộp `erp-v2` theo chốt của anh Được 11/12; báo cáo [đợt A](reports/lap-trinh-dot-a.md), [đợt B](reports/lap-trinh-dot-b.md), [rà mã](reports/ra-ma-sau-lap-trinh.md)). Bản 0.3 nhận B1 đến B3, N1 đến N10 và các gợi ý G1 đến G8 của lượt rà. Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) mục 4.6 (bốn bảng và luật),
8 (luật 1, 18, 19), 9 (quyền, nhật ký), 10 (chỉ mục, T3), 15 (điều đã tự quyết 3, 8); [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md)
dòng C17, C18, C19, C26, D3; dữ liệu mẫu [mau-san-pham.json](../../san-pham/du-lieu/mau-san-pham.json) (khối `attributes`, `item_group_attributes`,
`attribute_values`). Chi tiết: [dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md), [kiểm thử](phase-03-kiem-thu.md).
Kế hoạch này viết theo khuôn [P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md) (đã gộp `erp-v2` 11/12/2026).

## 1. Mục đích

Cho mỗi mã có các **ô mô tả** (cổ chai, dung tích, màu, có ganty...) lưu bằng dữ liệu chứ không bằng cột, để Thiết kế và Điều phối VTBB
tra vật tư theo tính chất (báo cáo B02) và để P7 nạp 13.027 giá trị từ các sheet DM CHAI, DM THÙNG, DM TÚINHÃN. Chỉ backend, cơ sở dữ liệu và
bộ dữ liệu ban đầu; **không có màn** (màn là P9). Thu mua, Kho, Giá nguyên vật liệu **không đổi hành vi**: P2 chỉ thêm bảng, đường API mới và
một việc phụ vào đường xóa mã.

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| Bốn bảng `tab_attribute`, `tab_attribute_option`, `tab_attribute_value`, `tab_item_group_attribute`, chỉ mục, khóa ngoài | Màn quản lý từ điển, màn nhập ô của mã, màn tra B02 (P9) |
| Hai bộ mã `AttributeDataType`, `AttributeSourceType` (đủ số, chỉ dùng 1, 2, 4, 6 và nguồn 1) | Kiểu khoảng, chọn nhiều, liên kết, ngày; nguồn thương hiệu, nhà cung cấp, phân loại (số đã giữ chỗ) |
| Service: lưu giá trị theo phần chênh, đổi về đơn vị gốc, luật từ điển, trần 300 / 60 | Gộp hai tính chất, hai lựa chọn trùng (để sau, trước mắt ngưng cái thừa) |
| Đường API từ điển, lựa chọn, bộ ô theo phân loại, giá trị của mã; gác `product.read / write / approve` | Khóa quyền mới (P6 chỉ thêm `bom`, `legal_name`) |
| Bộ dữ liệu ban đầu `ensure_standard_attributes` (**15** tính chất hệ thống, 31 lựa chọn, bộ ô theo họ phân loại) gọi ở seed, không bao giờ làm API chết | Nạp giá trị của 13.027 mã từ Sheets (P7) |
| Hàm lọc theo tính chất `apply_attribute_filters` (T3, D3) | Đường API và ô lọc B02 (P9, cùng báo cáo) |
| Đăng ký đơn vị vào sổ chặn xóa / khóa hệ số (`catalog/references.py`) | Gán `item_group_id` cho 269 mã chữ `Chai` và 304 mã `ICARE` còn trống (câu hỏi gửi Thu mua, mục 7) |
| Giá trị tính chất đi theo mã khi xóa (năm đường xóa của P1) | Kiểm ghép từ tính chất (chai và nắp cùng cổ, mục 6 luật 17): P4 |
| Lệnh soát giá trị mồ côi (C26) | |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P2-01 | Migration bốn bảng chạy lại được, có lên và lùi; hai bộ mã; sinh `statuses.ts` | A2 (phần P2) |
| P2-00 | Đăng ký `tab_attribute.unit_id`, `tab_attribute_value.value_unit_id` vào sổ chặn xóa đơn vị: đơn vị đang dùng không xóa, không đổi hệ số, nhóm, cờ gốc | C18, C20 |
| P2-02 | Từ điển tính chất: tạo (mã tự sinh, hậu tố khi trùng), đổi tên, ngưng; không trùng tên sau bỏ dấu; khóa kiểu và đơn vị khi đã có giá trị; xóa chỉ khi chưa dùng | C18 |
| P2-03 | Lựa chọn: thêm (`product.write`), đổi nhãn / ngưng (`product.approve`), trần 300, không trùng nhãn sau bỏ dấu | C18, C19 |
| P2-04 | Bộ ô theo phân loại: gán, bỏ, thứ tự, chép từ phân loại khác (`product.approve`) | C19 |
| P2-05 | Giá trị của mã: đọc đủ bộ ô, lưu theo phần chênh trong một lần, đúng kiểu, đổi số về đơn vị gốc, chặn đơn vị khác nhóm, lựa chọn của tính chất khác hoặc đã ngưng; trần 60; một dòng mỗi tính chất; ghi một dòng nhật ký cấp mã | C17 |
| P2-06 | Xóa mã xóa luôn giá trị (cả năm đường); lệnh soát giá trị trỏ mã không còn | C1 phần tính chất, C26 |
| P2-07 | `apply_attribute_filters`: nhiều điều kiện `EXISTS`, khoảng số đổi về đơn vị gốc, ba điều kiện dưới 200 ms | D3 |
| P2-08 | Bộ dữ liệu ban đầu, gọi ở `seed.py` và `seed_prod.py`: kiểm trước cả ba khóa, từng tính chất một savepoint, không bao giờ ném lỗi; chạy một lần cho mỗi phiên bản bộ dữ liệu, không nạp lại thứ người dùng đã bỏ | Mục 15 tệp 01, câu 3 |

## 4. Khác với cách làm hiện tại (Thu mua cần biết)

Không có: P2 chỉ thêm. Màn Sản phẩm, ô chọn mã, báo cáo cũ không đổi. Hai thay đổi người dùng có thể thấy: (1) xóa mã nay xóa thêm giá trị
tính chất (chưa có dữ liệu thì không thấy gì); (2) thêm bốn bảng và đường `/api/attributes`, `/api/products/{id}/attributes` trên `/api/docs`.

## 5. Xong khi

Mọi dòng C17, C18, C19, C26, D3 và phần tính chất của C1 đạt theo [phase-03](phase-03-kiem-thu.md), gồm các ca (M) trên MySQL (so chữ không phân
biệt hoa thường, khóa duy nhất có `value_option_id = 0`, khóa ngoài thật, thời gian D3); ruff 0 lỗi; `kiem_tai_lieu.py` không lỗi mới; bộ E4 của P1
(các tệp Sản phẩm, Thu mua, Kho, nhập tệp) không đỏ thêm; agent rà chấm trên mã thật. **Phần nợ:** màn và ô lọc (P9), nạp giá trị (P7), kiểm ghép (P4).

## 6. Điều tự quyết (chờ duyệt)

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | Ai quản lý từ điển: `product.approve`; thêm lựa chọn: `product.write` (câu 3 và 8 của mục 15 tệp 01) | Một dòng `require` ở mỗi đường |
| 2 | Hàm lọc theo tính chất làm ở service, **chưa mở đường API**: B02 là việc của P9; D3 đo trên hàm | P9 thêm một đường mỏng gọi hàm |
| 3 | Bộ dữ liệu ban đầu nạp bằng hàm `ensure_standard_attributes` (khuôn `ensure_standard_units` của P1), **không nạp trong migration**; chỉ thêm tính chất / bộ ô còn thiếu, không đè | Chuyển vào migration thì phải chụp dữ liệu như `sanpham809` |
| 4 | `tab_attribute_value.source_id` không có khóa ngoài (khóa đa hình, mục 3 tệp 01); toàn vẹn giữ bằng service xóa cùng mã và lệnh soát C26 | Thêm khóa ngoài khi chỉ còn nguồn sản phẩm |
| 5 | Xóa mã: mở rộng `delete_product_links` của P1 để xóa cả giá trị (một chỗ, cả năm đường đi theo) | Tách hàm nếu P3, P4 cần xóa thêm |
| 6 | Nhật ký: bộ theo dõi tự động ghi từng dòng; thêm **một** hành động `product_attribute` ở cấp mã cho mỗi lần lưu | Bỏ dòng tóm tắt thì lịch sử mã thiếu phần tính chất |
| 7 | Tính chất của hệ thống (`is_system`): không xóa, không đổi `data_type`, `unit_id`; vẫn đổi tên, ngưng, thêm lựa chọn | Một điều kiện ở service |
| 8 | Không thêm bảng nhật ký giá trị riêng, không nhóm thuộc tính, không cờ *lọc được* (chủ dự án chốt 09/12, mục 15 dòng 6) | Chủ dự án |
| 9 | Sau rà (B1): seed kiểm `code`, `name_key`, `label_key`; từng tính chất một `begin_nested`, bắt `IntegrityError`; toàn hàm bọc, chỉ log. `seed_prod` có `set -e` nên **không được** để seed làm chết API | Bỏ bọc thì một tên trùng làm container `api` chết lặp |
| 10 | Sau rà (B2): đơn vị đăng ký vào sổ chặn; đổi hệ số, nhóm, cờ gốc của đơn vị đã có tính chất hoặc giá trị: 400 | Một dòng ở `references.py` |
| 11 | Sau rà (B3): bộ ô gán theo **họ tên** (phân loại có tên bắt đầu `Chai` nhận bộ `Chai`; `Nắp*`, `Nhãn*`, `Thùng*` tương tự), bảng ánh xạ tường minh trong `seed_data.py`; không có nhóm `Thành phẩm` thì bỏ qua. Danh sách nhóm cho chủ dự án duyệt ở bước 3 | Sửa bảng ánh xạ |
| 12 | Sau rà (N1): kiểu chọn đổi lựa chọn bằng `UPDATE value_option_id` tại chỗ; `PUT` khóa dòng mã `SELECT ... FOR UPDATE` rồi mới đọc giá trị | Bỏ khóa thì hai luồng cùng lưu ra hai dòng |
| 13 | Sau rà (N2, N3): kiểm trần **sau** đổi đơn vị (`abs < 10**14`, 400); làm tròn `ROUND_HALF_UP` như MySQL; tính chất kiểu số chỉ nhận đơn vị `is_base` làm đơn vị gốc; đơn vị nhập thiếu hệ số: 400 | Sửa `unit_conversion.py` |
| 14 | Sau rà (Q2, Q3): xóa phân loại đang có bộ ô bị chặn như đơn vị (bộ ô là cấu hình đã dựng); `GET` giá trị của mã trả cả tính chất ngưng có giá trị kèm `is_active = false` | Đổi sang CASCADE thì bỏ một Reference |

## 7. Câu đã chốt (11/12/2026: theo mặc định) và câu còn mở

| # | Câu | Mặc định sẽ làm |
|---|---|---|
| 1 | Vai trò nào đang có `product.approve` trên prod? `seed_prod` không đè phân quyền cũ, nên nếu Thu mua / Điều phối VTBB chưa có thì chưa ai tạo được tính chất mới | Admin có; báo anh Được cấp thêm cho người quản lý từ điển trên màn Phân quyền sau khi gộp |
| 2 | Cho nhập tính chất ở mã đang `biz_status` ngưng không? | Cho (chỉ cảnh báo, theo nguyên tắc kiểm chỉ cảnh báo) |
| 3 | Số lẻ của kiểu số: lưu 4 chữ số lẻ (DECIMAL(18,4)) có đủ cho *mm*, *g*, *ml*? | Đủ; quá 4 số lẻ thì làm tròn nửa lên |
| 4 | **Còn mở (Q1):** 269 mã chữ `Chai` và 304 mã `ICARE` chưa có `item_group_id` (phân loại `Chai`, `Thành phẩm` không có trong danh mục): xử lý ở đâu? | Ngoài P2; gửi Thu mua. Bộ ô gán theo họ tên, nên mã này chưa thấy ô cho tới khi có phân loại |
| 5 | **Còn mở (Q5):** vai trò nào nhập tính chất ở P9? Chỉ `admin`, `pur_admin`, `pur_manager` có `product.write` / `approve`; `pur_staff` chỉ đọc | Ghi cho P9; P2 không đổi phân quyền |
| 6 | Số CR của P2 | Điều phối cấp và **đẩy lên `origin/erp-v2` ngay** trước khi lập trình (bài học trùng số 758 / 761) |

## 8. Phụ thuộc, rủi ro, cách gỡ

Trước: P1 (đã gộp): `tab_unit.category`, `factor_to_base`, `tab_item_group`, `delete_product_links`. Sau: P6 (quyền, nhật ký xem), P7 (nạp giá trị), P9
(màn). P2 **không chặn Kho**.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đổi đơn vị sai (lít sang ml) làm lệch số | Trung bình x Cao | Bài kiểm bảng chuyển đổi cho mọi cặp đơn vị chuẩn cùng nhóm; ca (M) 1 lít lưu 1000 |
| Khóa duy nhất có `value_option_id = 0` ở MySQL | Thấp x Trung bình | Ca (M); dùng số 0 thay `NULL` đúng thiết kế |
| Lọc nhiều `EXISTS` chậm khi nạp 13.000 giá trị | Thấp x Trung bình | D3 đo trên dữ liệu tổng hợp 100.000 dòng; chỉ mục theo mục 10.2 |
| Hai người cùng tạo một tính chất | Thấp x Thấp | Khóa duy nhất `name_key` thành 400 qua `commit_or_conflict` |
| Seed làm API khởi động chết (`set -e`) | Thấp x **Cao** | Quyết 9; ca (S) và (M) chạy `seed_prod` hai lần với dữ liệu xung đột |
| Đổi hệ số đơn vị làm số đã lưu sai âm thầm | Thấp x **Cao** | Quyết 10; ca (S) sửa hệ số Lít khi đã có giá trị: 400 |

Gỡ khi migration kẹt: các bước chạy lại được và kiểm tồn tại trước khi tạo (khuôn `sanpham809`); lùi bỏ bốn bảng theo thứ tự con trước cha.
Lùi phiên bản: `alembic downgrade` một bước rồi revert commit.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Chủ dự án duyệt, rà cổng 2 (xong 11/12), sửa kế hoạch; cấp và giữ số CR (duoc-CR-811, đẩy 11/12) | xong |
| 2 | Hai bộ mã, model, schema, migration chạy lại được; lên, lùi, lên trên `procurement` và bản sao `prod_snap` | 0,75 ngày |
| 3 | Service từ điển, lựa chọn, bộ ô; luật quyền; `ensure_standard_attributes` + seed | 1 ngày |
| 4 | Service giá trị của mã (đổi đơn vị, phần chênh, trần), nhật ký cấp mã, xóa cùng mã, lệnh soát | 1 ngày |
| 5 | `apply_attribute_filters`, D3 trên dữ liệu tổng hợp, ca (M) | 0,5 ngày |
| 6 | Cổng kiểm, E4, tài liệu, agent rà sau làm, gộp `erp-v2` | 1 ngày |

Tổng khoảng **6,5 ngày** sau khi nhận thêm việc của lượt rà (seed an toàn, sổ chặn đơn vị, khóa dòng, ca (M) bổ sung); ngày gộp tính từ lúc có số CR. `down_revision`: chạy `alembic heads` ngay trước commit (cụm Kho cùng nhánh có thể thêm đầu mới); hai đầu thì gộp.
