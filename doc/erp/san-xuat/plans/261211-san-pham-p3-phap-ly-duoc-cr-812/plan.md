# P3 phần Sản phẩm: pháp lý

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 11/12/2026 | anh Được (NSU231) | Hiệu lực — anh Được duyệt 11/12/2026; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (3 Chặn, 11 Nên sửa, 12 Gợi ý) | duoc-CR-812-san-pham-p3-phap-ly |

Trạng thái kế hoạch: **xong trên nhánh `feature-product`** (duyệt 11/12/2026; rà mã [báo cáo](reports/ra-ma-sau-lap-trinh.md) 0 Chặn, N1 đến N6 đã sửa; làm trên nhánh `feature-product`, chưa gộp `erp-v2`). Số CR duoc-CR-812 đã
giữ chỗ ở `change-log.md` (commit `062015d92`). Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) bản 1.2 mục 4.0, 4.1 (cặp
`legal_name_id` / `legal_name`), 4.8 (năm bảng), 5 (chín bộ mã pháp lý), 6.8 (hàm kiểm), 8 (luật 5, 21), 9, 10, 11.4, 11.5, 15 (điều 8 đến 11, 13,
14); [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md) B10, B11; [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) dòng C5, C21, C25, D8,
F11, phần `legal_name` của F1, F2 và phần E8 (nhà cung cấp, công ty) P1 để lại; bản chạy được của hàm kiểm ở
[03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py). Chi tiết: [dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md),
[kiểm thử](phase-03-kiem-thu.md). Khuôn: [P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md),
[P2](../261211-san-pham-p2-tinh-chat-duoc-cr-811/plan.md) (bẫy rút từ các lượt rà của hai phần đó ở phase-01 mục 8).

Bản 1.1 nhận đủ B1 đến B3, N1 đến N11, G1 đến G12 của lượt rà; chỗ sửa ghi ở mục 10.

## 1. Mục đích

Đưa sheet *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)* lên cơ sở dữ liệu theo đúng hạt của nó (mỗi dòng sheet một **hồ sơ**, một tên nhiều hồ sơ), gắn mã
với tên pháp lý bằng khóa ngoài thật, và có **một hàm** trả tình trạng pháp lý của một mã (nhãn và câu cảnh báo) để thẻ sản phẩm, định mức
(P4) và yêu cầu sản xuất cùng gọi. Kiểm pháp lý **chỉ cảnh báo, không bao giờ chặn** (luật 7 của cụm Sản xuất). Chỉ backend; **không có màn**
(màn là P9). Thu mua, Kho, Giá nguyên vật liệu **không đổi hành vi**, trừ các chỗ ở mục 4.

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| Năm bảng `tab_legal_name`, `tab_legal_record`, `tab_legal_record_party`, `tab_legal_document`, `tab_legal_record_scope`; khóa ngoài, `CHECK` của phạm vi, chỉ mục mục 10.2 | Màn danh sách, chi tiết hồ sơ, B10 đủ bộ lọc, B11, B12 (P9) |
| Khóa ngoài `tab_product.legal_name_id` (P1 để cột trơn), dọn mồ côi trước khi gắn; luật đồng bộ `legal_name_id` với `legal_name` ở bộ `before_flush` | Khớp chữ `legal_name` đang có (850 mã, 86 tên trên `procurement`) sang id: P7 |
| Chín bộ mã pháp lý (`core/legal_codes.py`) | Nạp tên, hồ sơ từ sheet (P7) |
| Khóa quyền `legal_name` khai đủ các sổ (quyết 1, đã duyệt) | Khóa `bom`, vai trò mẫu của Sản xuất, tách `legal_status` sang `legal_name.write` (P6) |
| Service ghi tên, hồ sơ, bên, giấy tờ, phạm vi theo luật 21; gắn tên cho mã | Ô chọn nơi gia công rút gọn (F5), danh sách nơi được phép (F4), xuất tệp (F6): P6 |
| Hàm `check_product_legal` (mục 6.8, chạy được trên SQLite và MySQL) + đường đọc; hàm T7 giấy sắp hết hạn (D8); ô ngưỡng trên màn Cấu hình hệ thống | Kiểm nơi làm của dòng định mức (luật 13): P4 gọi hàm của P3 |
| Ba loại đối tượng tệp (`legal_document` riêng tư, `product_artwork`, `product_certificate`), đóng trọn F11 (quyết 8, đã duyệt) | Cột pháp lý trên danh sách mã (D1), ô chọn tên pháp lý rút gọn trên màn mã: P9 |
| Chặn xóa và chặn hoàn tác lô ở năm bảng cha (mã, nhà cung cấp, công ty, thương hiệu hàng hóa, tên pháp lý); dọn dòng trùng khi gộp công ty | |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P3-01 | Migration chạy lại được: năm bảng, `CHECK`, dọn mồ côi, khóa ngoài `legal_name_id` (dò theo cột, có `lock_wait_timeout`); lên, lùi, lên | A1, A4, A5, A9 (phần P3) |
| P3-02 | Chín bộ mã, sinh `statuses.ts`; khóa quyền `legal_name` ở mười một sổ, bài đếm 95 thành 96 | A8, F1 và F2 (phần `legal_name`) |
| P3-03 | Ghi tên pháp lý: mã tự sinh, tên không trùng sau bỏ dấu, `search_text`; xóa khi không mã nào gắn | C21 (phần tên) |
| P3-04 | Ghi hồ sơ, bên, phạm vi (phần chênh, **đọc khóa**), giấy tờ (ngày, gia hạn = giấy mới ngưng giấy cũ) | C21 |
| P3-05 | Gắn / bỏ tên pháp lý cho một hay nhiều mã; đồng bộ chữ; đổi tên lan xuống mã | C6 (phần pháp lý) |
| P3-06 | `check_product_legal`: bốn bước mục 6.8, chín giá trị hiện trên mã, câu cảnh báo nói rõ giấy nào; không đường nào trả lỗi chặn vì pháp lý | C5, C25 |
| P3-07 | T7: giấy hết hạn trong N ngày, đã hết hạn, đang gia hạn, kèm số mã bị ảnh hưởng; ngưỡng sửa được trên màn Cấu hình hệ thống | D8 |
| P3-08 | Tệp đính kèm: ba loại đối tượng, `legal_document` riêng tư, dây tệp đi theo khi xóa giấy / hồ sơ / tên / mã | F11 |
| P3-09 | Chặn xóa, chặn hoàn tác lô Công ty / Nhà cung cấp, câu báo *đang được dùng* (không 500) ở năm bảng cha, cả năm đường xóa mã | E8 (phần pháp lý) |

## 4. Khác với cách làm hiện tại (Thu mua cần biết)

| Chỗ | Trước | Sau P3 |
|---|---|---|
| Sửa chữ *Tên pháp lý* của mã (màn cũ, CSV, Excel) | Lưu nguyên chữ | Mã **đã gắn** tên pháp lý (id) thì chữ tự chép theo tên trong danh mục (anh Được duyệt 11/12); nhập Excel ghi thêm một dòng cảnh báo vào nhật ký lô để người nhập biết vì sao chữ không đổi. Mã chưa gắn: như cũ. Tới P7 / P9 mới có mã được gắn |
| Ai đổi được tên pháp lý trên mã | Người có `product.write` (sửa chữ) | Gắn id: người có `legal_name.write`, **kể cả khi không có** `product.write` (chữ chép theo) |
| Xóa mã, nhà cung cấp, công ty, thương hiệu hàng hóa; hoàn tác lô Excel Công ty / Nhà cung cấp | Theo bộ đếm P1 | Thêm chặn khi đang nằm trong hồ sơ pháp lý (bên, giấy tờ, phạm vi, công ty nhận hóa đơn); câu báo nói ở đâu |
| Xóa mã | Xóa dây ảnh và giá trị tính chất | Xóa thêm dây tệp thiết kế, tệp chứng nhận của mã (hai loại mới) |
| Gộp hai công ty trùng | Chuyển mọi cột công ty | Dòng bên / phạm vi của hồ sơ đã có công ty giữ thì bỏ dòng của bản trùng, không sinh dòng trùng |
| Hồ sơ *ngưng kinh doanh* (`LegalBizStatus` 3, 4) | | Vẫn tính vào nhãn pháp lý của mã (chỉ hồ sơ ngưng dùng bị loại), nhưng **không** vào danh sách nhắc gia hạn mặc định (T7 lọc hồ sơ đang kinh doanh; bỏ lọc được) |
| Màn Phân quyền | | Thêm khóa *Pháp lý sản phẩm*; Quản lý thu mua **không** tự nhận |
| Màn Cấu hình hệ thống | | Thêm ô *Báo giấy pháp lý sắp hết hạn trước (ngày)*, 1 đến 3650, để trống là 180 |

## 5. Xong khi

Mọi dòng C5, C21, C25, D8, F11 và phần pháp lý của E8, F1, F2 đạt theo [phase-03](phase-03-kiem-thu.md), gồm các ca (M) trên MySQL (khóa ngoài
thật, `CHECK`, so chữ không phân biệt dấu, khóa dòng qua `TestClient`, thời gian D8 trên dữ liệu tổng hợp có đuôi dài); bài P1
`test_legal_name_id_has_no_foreign_key` đã đảo; ruff 0 lỗi; typecheck và lint `frontend-v2` 0 lỗi; `kiem_tai_lieu.py` không lỗi mới; bộ E4 của P1 và
bộ P2 không đỏ thêm; agent rà chấm trên mã thật. **Phần nợ:** mục 8.

## 6. Điều tự quyết (quyết 1, 4, 8 anh Được đã duyệt 11/12/2026; còn lại duyệt cùng kế hoạch)

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | **Thêm khóa quyền `legal_name` ngay ở P3** (duyệt): `product.read` là quyền của mọi tài khoản, gác pháp lý bằng `product` là mở hồ sơ và bản quét giấy tờ cho cả công ty. `PUBLIC` ở `SCOPE_FIELDS` (thiết kế mục 9: không gác theo dòng), **không** khai ở `entity_models.py` (luật của tệp đó cho entity PUBLIC), nằm trong `_SYS_ENTITIES`; chưa vai trò mẫu nào ngoài `admin` | Gác bằng `product`: bỏ mười một chỗ khai ở phase-01 mục 7, đổi lại lộ hồ sơ |
| 2 | `legal_status` trên `POST /api/products/{pid}/status` vẫn gác `product.write` tới P6 (giữ chốt P1 câu 2) | Một nhánh kiểm `legal_name.write` khi thân có `legal_status` |
| 3 | Gắn tên pháp lý cho mã đi **đường riêng** `PUT /api/products/legal-name` (một hay nhiều mã, tối đa 500), gác `legal_name.write`; PATCH sản phẩm cũ **không** nhận `legal_name_id` | Thêm trường vào `ProductUpdate` (người có `product.write` gắn được) |
| 4 | Đồng bộ cặp (duyệt): đổi id thì chữ chép tên; id về trống thì **giữ** chữ cũ (khác hai cặp đơn vị, phân loại của P1, nơi id về trống thì xóa luôn chữ: chữ tên pháp lý là thứ Thu mua đang hiển thị ở 850 mã); đường cũ đổi chữ khi mã đang có id thì chữ tự chép theo tên, **không 400**; chỉ có chữ thì không tự tra id; đổi tên pháp lý lan xuống chữ của mọi mã đang trỏ | Đổi sang 400 là một nhánh ở `legal_name_sync.py` |
| 5 | Migration dọn mồ côi bằng cách **đặt NULL** (kèm log số đếm và tối đa 50 id mã), không `raise`: bảng tên vừa tạo rỗng nên mọi id khác NULL đều không có nghĩa; `start.prod.sh` có `set -e`. Đo 11/12: `procurement` 0 mã có id, `prod_snap` chưa có cột | `raise` trước DDL (API sẽ chết khi gặp dữ liệu bẩn) |
| 6 | Hàm kiểm theo SQL đã chạy thử: không `LATERAL`, `EXISTS` trong hàm gom, **ngày tính ở Python truyền làm tham số**. Chỉ xét hồ sơ và giấy `is_active`; `biz_status` của hồ sơ và `is_active` của tên **không** ảnh hưởng. Ngưỡng là tham số `warn_days` của hàm; controller đọc sổ cấu hình `legal_expiry_warn_days` **một lần**, kẹp về 1 đến 3650 (sổ cấu hình biến lỗi đọc thành 0) | Một điều kiện trong `legal_check.py` |
| 7 | Kết quả kiểm **không** gắn vào `GET /api/products` (giữ hành vi Thu mua); trả qua `POST /api/legal-checks` (tối đa 200 mã, một truy vấn gom). P9 gắn vào danh sách mới | Thêm một truy vấn gom vào danh sách mã |
| 8 | Khai **cả ba** loại đối tượng tệp ở P3, đóng trọn F11 (duyệt); `delete_product_links` xóa dây cả ba loại của mã (`entity.in_(...)`); ảnh đại diện vẫn chỉ đọc loại `product` | Dời `product_artwork`, `product_certificate` sang P6 |
| 9 | Bên và phạm vi lưu **cả bộ theo phần chênh** (`PUT`: có `id` thì sửa, không `id` thì thêm, vắng thì xóa); khóa dòng hồ sơ và **đọc bộ hiện có bằng đọc khóa** (`with_for_update()`), vì phiên đã đọc dữ liệu ở bước xác thực nên đọc thường sau khóa vẫn thấy ảnh chụp cũ. Giấy tờ thêm / sửa / xóa từng giấy, gia hạn = thêm giấy kèm `replaces_id` (giấy cũ ngưng trong cùng giao dịch) | Tách đường gia hạn riêng |
| 10 | `record_no` = lớn nhất cộng 1, đọc `MAX` bằng **đọc khóa** sau khi khóa dòng tên; chỉ mục **không** duy nhất (đúng mục 10.2) | Thêm unique `(legal_name_id, record_no)` |
| 11 | `code` của tên: gõ được; trống thì sinh từ tên (bỏ dấu, chữ HOA, ký tự khác chữ số thành `-`, trùng thêm `-2`; ví dụ tên giả *Tên thử L9001* sinh `TEN-THU-L9001`), mở rộng `product_attribute/code_gen.py` bằng tham số. Tên trùng kiểm bằng `normalize_name_key` trước khi ghi | Sinh mã kiểu chữ thường như P2 |
| 12 | `search_text` dựng bằng sự kiện mapper `before_insert` / `before_update` **chỉ của `LegalName`** (script P7 cũng đi qua) | Dựng ở service (script phải nhớ gọi) |
| 13 | Nhật ký: bộ theo dõi tự động cho năm bảng; thêm hành động `legal_change` ở cấp tên mỗi lần lưu có đổi và `product_legal_name` ở cấp mã khi gắn / bỏ tên; gọi `record(...)` **sau** commit của lần lưu (hàm này tự commit) để không nhả khóa dòng giữa chừng. Không ghi lượt xem | Bỏ dòng tóm tắt thì lịch sử của tên không thấy thay đổi ở bảng con |
| 14 | Tài liệu API ở `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (dòng `Mã backend: legal_name`), không ở Mặt hàng | Dời dòng `Mã backend` |
| 15 | Hoàn tác lô Excel Công ty / Nhà cung cấp có chặn (G2) làm luôn ở P3 vì chính bảng P3 gây ra khóa ngoài; gộp công ty dọn dòng bên / phạm vi trùng (G7) | Ghi nợ thì hoàn tác lô rơi 500 khi đụng hồ sơ |

## 7. Câu đã chốt (anh Được, 11/12/2026: theo mặc định)

| # | Câu | Chốt |
|---|---|---|
| 1 | Màn cũ / CSV sửa chữ tên pháp lý của mã đã gắn id | Chữ tự chép theo danh mục, không báo lỗi |
| 2 | Vai trò nào sửa pháp lý trước khi có ma trận P6 | Chỉ `admin`; anh Được cấp tay ở màn Phân quyền cho người phòng Pháp lý |
| 3 | Hồ sơ *ngưng kinh doanh* có bị loại khỏi phép kiểm | Không; chỉ hồ sơ ngưng dùng bị loại. T7 mặc định chỉ hồ sơ đang kinh doanh (ghi ở mục 4) |
| 4 | Một ngưỡng 180 ngày cho mọi loại giấy | Có, một số ở sổ cấu hình |
| 5 | Xóa tên pháp lý đang gắn mã | Chặn, chỉ ngưng dùng |

Câu mở cho P9 (không chặn P3): ô chọn tên pháp lý trên màn mã cho người không có `legal_name.read` (G8). Mặc định: P9 làm đường rút gọn chỉ trả id,
mã, tên, gác `product.read` (tên pháp lý in trên bao bì, không phải dữ liệu nhạy cảm).

## 8. Phụ thuộc, nợ, rủi ro

Trước: P1 (`legal_name_id`, `legal_status`, `tab_product_brand`, bộ `before_flush`, `delete_product_links`), P2 (`code_gen.py`, cùng nhánh). Sau:
P4 (gọi hàm kiểm cho luật 13, thẻ sản phẩm T4), P6 (khóa `bom`, vai trò mẫu, F4 đến F6, tách `legal_status`), P7 (nạp sheet; ánh xạ nơi gia công
mục 15.2 dòng 5 **và bật cờ `is_processor` trước khi nạp phạm vi**, vì API chỉ nhận nơi gia công; khớp chữ sang id; đo lại D8 trên dữ liệu thật;
B4), P9 (màn B10 đến B12, cột D1, ô chọn tên pháp lý rút gọn). P3 **không chặn Kho**.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Gắn khóa ngoài lên `tab_product` **treo** vì chờ khóa siêu dữ liệu (giao dịch dài của Celery, Adminer, bản `api` cũ); `lock_wait_timeout` mặc định một năm | Thấp x Cao | `SET SESSION lock_wait_timeout = 60` trước DDL bước 7 (hết hạn thì lỗi, chạy lại được); cách gỡ ghi trong docstring migration; ca (M) mở giao dịch rồi chạy migration. Thời gian chép đã đo: 109 ms trên 6.881 mã |
| Đọc phần chênh trên ảnh chụp cũ (repeatable-read) làm trùng `record_no`, trùng dòng bên / phạm vi | Trung bình x Trung bình | Đọc khóa (quyết 9, 10); ca (M) qua `TestClient` để phiên đã đọc dữ liệu trước khi vào service |
| SQLite xanh giả (khóa ngoài, so chữ có dấu, ngày, `ALTER ADD FOREIGN KEY`) | Trung bình x Cao | Fixture `fk_db`; ngày truyền tham số; bước dọn mồ côi tách hàm thuần để (S) kiểm; ca (M) cho `CHECK`, khóa ngoài, `unicode_ci` |
| Hàm kiểm lệch bản chạy thử (dòng giấy rỗng thành *thiếu ngày*; hồ sơ không giấy lấn hồ sơ hết hạn) | Trung bình x Cao | Ca C25 chép đủ 11 tình huống của `03-truy-xuat.py`, thêm ca trộn hồ sơ không giấy với hồ sơ hết hạn |
| Xóa giấy để lại dây tệp mồ côi (không khóa ngoài) | Trung bình x Trung bình | Một hàm xóa dây gọi ở mọi đường xóa; bài canh đếm dây mồ côi |
| Chạy đua xóa mã với thêm dòng phạm vi trỏ mã: lỗi khóa ngoài thành 500 | Thấp x Thấp | `commit_or_conflict` ở nút xóa và xóa nhiều; CSV, Excel đã bắt lỗi từng dòng; ca (M) |
| Đổi tên một tên pháp lý có nhiều trăm mã sinh nhiều trăm dòng nhật ký trong một lần lưu | Thấp x Thấp | Đo (M) với 1.000 mã; quá 1 giây thì đổi sang cập nhật gom kèm một dòng nhật ký tóm tắt |
| `CHECK` của phạm vi bị MySQL từ chối nếu ai đổi khóa ngoài sang `SET NULL` / `CASCADE` (lỗi 3823) | Thấp x Trung bình | Giữ `RESTRICT` (đã đo: MySQL nhận); ghi chú trong migration |

Lùi: `alembic downgrade` bỏ khóa ngoài `legal_name_id` (dò theo cột, giữ chỉ mục của P1) rồi năm bảng con trước cha; revert commit.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Rà cổng 2 (xong 11/12), sửa kế hoạch bản 1.1, anh Được duyệt (11/12) | xong |
| 2 | Bộ mã, khóa quyền đủ sổ, model, migration chạy lại được; lên, lùi, lên trên `procurement` và bản sao `prod_snap`; đảo bài P1 | 1,5 ngày |
| 3 | Service tên, hồ sơ, bên, phạm vi, giấy tờ (đọc khóa, gom `IN`); nhật ký; đường API | 1,75 ngày |
| 4 | Đồng bộ `legal_name_id`, gắn tên cho mã, lan tên; chặn xóa năm bảng cha, chặn hoàn tác lô, gộp công ty | 1,25 ngày |
| 5 | `check_product_legal` (tham số ngưỡng), `POST /api/legal-checks`, T7, ô ngưỡng ở màn Cấu hình; ca C25 kể cả ca trộn | 2 ngày |
| 6 | Tệp đính kèm ba loại, dọn dây tệp | 0,5 ngày |
| 7 | (M) qua `TestClient` và script hai chế độ, D8, cổng kiểm, tài liệu, agent rà mã | 2 ngày |

Tổng khoảng **9 ngày**. `down_revision`: chạy `alembic heads` ngay trước commit (hiện đầu là `sanpham811` trên `feature-product`).

**Dữ liệu thật:** P3 xong được **không cần** dữ liệu thật; (M) dùng dữ liệu tổng hợp đúng quy mô (khoảng 270 tên, 375 hồ sơ, 1.000 giấy, 6.000 mã
gắn tên, 300 dòng phạm vi, **có một tên trên 1.000 mã** cho đuôi dài). Đo D8 thêm một lần ở chế độ **chỉ đọc** trên database `sp_thu` (bản dựng từ
`01-schema.sql` rồi nạp thật 10/12, không có `alembic_version`): chỉ đo hình dạng truy vấn, không chứng minh migration. Tệp *Pháp lý sản phẩm* và bảng
ánh xạ nơi gia công nằm ở gói ngoài repo, dùng ở P7; **cấm** chép giá trị ô (tên, bên, số giấy) vào tài liệu, bài kiểm, báo cáo; chỉ ghi số đếm.

## 10. Sửa theo rà cổng 2 (bản 1.1)

| Mục rà | Sửa ở |
|---|---|
| B1 đọc khóa, ca (M) không xanh giả | Quyết 9, 10; phase-01 mục 3.2, 8; phase-03 ca *Phần chênh*, *Đồng thời (M)* |
| B2 đảo bài P1 khóa ngoài; giữ bài hợp đồng P1 | phase-01 mục 9; phase-03 ca *Cấu trúc*, *Hợp đồng* |
| B3 không khai `entity_models.py` | Quyết 1; phase-01 mục 7 (mười một chỗ) |
| N1 `best` bỏ hồ sơ không giấy | phase-01 mục 4; phase-03 C25 |
| N2 tham số `warn_days`, kẹp | Quyết 6; phase-01 mục 4; phase-03 C25, *Số truy vấn* |
| N3 ô ở `setting/service.py` | phase-01 mục 2.1; phase-03 ca *Cấu hình* |
| N4, N5 ca (M) qua `TestClient`; script hai chế độ | phase-01 mục 8; phase-03 mục 1, 2 |
| N6 `lock_wait_timeout` | Mục 8; phase-01 mục 2.1 |
| N7 dò khóa ngoài theo cột | phase-01 mục 2.1 |
| N8 gom `IN` theo chiều | phase-01 mục 3.2; phase-03 *Số truy vấn* |
| N9 trần lan tên | Mục 8; phase-01 mục 3.4; phase-03 (M) |
| N10 `apply_scope` thật ở controller gom số | phase-01 mục 6 |
| N11 README hàng P3, P6; tệp 03 F1, F2 | README phần Sản phẩm (đã sửa 11/12); phase-01 mục 9 (tệp 03 sửa cùng commit) |
| G1 đến G12 | G1 mục 8 + phase-01 3.5; G2, G7 quyết 15 + phase-01 3.5; G3 mục 8; G4 phase-01 3.2; G5 mục 4; G6 mục 4 + phase-01 3.4; G8 mục 7 + phase-02; G9, G12 phase-03; G10, G11 phase-01 3.4, 3.7 |
