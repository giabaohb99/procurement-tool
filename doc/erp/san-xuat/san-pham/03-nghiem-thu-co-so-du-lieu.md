# 03. Nghiệm thu cơ sở dữ liệu phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 10/12/2026 | NSU209 (A1 Điều phối) | Chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Thuộc bộ tài liệu [Sản phẩm của phân hệ Sản xuất gia công](README.md). Đối tượng nghiệm thu: cấu trúc và dữ liệu mô tả ở
[01. Cơ sở dữ liệu](01-co-so-du-lieu.md), phục vụ được các báo cáo ở [02. Báo cáo và bộ lọc](02-bao-cao-va-bo-loc.md).

## Mục đích

Chốt trước **thế nào là xong phần cơ sở dữ liệu**, để người làm biết phải đạt gì và người duyệt biết phải kiểm gì. Mỗi dòng
có cách kiểm cụ thể và kết quả mong đợi; không có dòng nào nghiệm thu bằng cảm nhận. Tệp này cũng là **bảng kiểm của agent rà**
sau khi mỗi phần lập trình xong (xem cách làm ở [README](README.md)).

## Mục lục

1. [Phạm vi nghiệm thu](#1-phạm-vi-nghiệm-thu)
2. [Điều kiện để bắt đầu](#2-điều-kiện-để-bắt-đầu)
3. [A. Cấu trúc và migration](#3-a-cấu-trúc-và-migration)
4. [B. Dữ liệu nạp](#4-b-dữ-liệu-nạp)
5. [C. Luật kiểm khi ghi và ba quy tắc tính](#5-c-luật-kiểm-khi-ghi-và-ba-quy-tắc-tính)
6. [D. Truy vấn](#6-d-truy-vấn)
7. [E. Không làm hỏng phần đang chạy](#7-e-không-làm-hỏng-phần-đang-chạy)
8. [F. Quyền, nhật ký, tệp đính kèm](#8-f-quyền-nhật-ký-tệp-đính-kèm)
9. [G. Tài liệu](#9-g-tài-liệu)
10. [Biên bản](#10-biên-bản)

## 1. Phạm vi nghiệm thu

**Trong phạm vi:** 16 bảng (3 bảng thêm cột, 13 bảng mới), 23 bộ mã, migration, script nạp, tầng service ghi dữ liệu (22 luật
kiểm), ba hàm dùng chung (chọn bản định mức, bung lượng, tình trạng hạn), các đường API đọc đủ để chạy bảy truy vấn, quyền,
nhật ký, tệp đính kèm.

**Ngoài phạm vi** (nghiệm thu riêng ở phần sau): màn hình của phần Sản phẩm; yêu cầu sản xuất; kho; tiền; các phần *để sau*
ở mục 14 của tệp cơ sở dữ liệu; việc chuyển Giá nguyên vật liệu sang đọc định mức chung (mục 11.2 bước 3 đến 5).

**Mức đạt:** mọi dòng nhóm A, C, D, E, F đạt. Nhóm B đạt khi số liệu khớp và báo cáo lệch đã được bộ phận phụ trách nhận. Nhóm
G đạt trước khi đẩy mã. Dòng không đạt mà chủ dự án cho nợ thì ghi vào biên bản kèm hạn xử lý.

**Hai nơi chạy bài kiểm:**

| Ký hiệu | Nơi chạy | Dùng cho |
|---|---|---|
| (S) | Bộ kiểm tự động trên SQLite, có fixture bật khóa ngoài | Luật ghi, công thức, quyền |
| (M) | Script kiểm trên MySQL của bản sao dev | Thứ SQLite không chứng minh được: khóa ngoài thật, cột sinh, bảng so chữ, độ dài cột, thời gian truy vấn |

## 2. Điều kiện để bắt đầu

| # | Điều kiện |
|---|---|
| 1 | Bản thiết kế cơ sở dữ liệu ở trạng thái *Hiệu lực* (chủ dự án đã duyệt) |
| 2 | Chủ dự án đã xem các điểm tự quyết ở mục 15 của tệp cơ sở dữ liệu; điểm nào đổi thì sửa luật tương ứng trước khi làm |
| 3 | Phòng Sản xuất đã chốt nguồn định mức bao bì chuẩn; chưa chốt thì nhóm B nghiệm thu với định mức ở trạng thái nháp |
| 4 | Có bản sao dữ liệu dev mới để chạy migration và nạp |
| 5 | Tệp nguồn (bản chép các sheet) lưu ngoài repo, ghi ngày chép |

## 3. A. Cấu trúc và migration

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| A1 | Đủ 13 bảng mới, đúng tên | (M) `SHOW TABLES` so với mục 2 của tệp cơ sở dữ liệu | |
| A2 | Ba bảng đã có thêm đủ cột: sản phẩm 15, đơn vị 5, nhà cung cấp 2; hai cột chữ `unit`, `item_group` của sản phẩm nới lên 100; cột cũ không đổi tên | (M) `SHOW COLUMNS` trước và sau | |
| A3 | Cả 13 bảng mới có năm cột chuẩn | (S) Bài kiểm soi model | |
| A4 | Mọi cột `_id` trỏ bảng khác có khóa ngoài thật, cho `NULL`, chặn xóa; dòng con xóa theo đầu phiếu. Đúng ba ngoại lệ ở mục 4.0 | (M) Truy vấn `information_schema.KEY_COLUMN_USAGE` | |
| A5 | Đủ khóa duy nhất và chỉ mục theo mục 10.2; không có chỉ mục trùng lặp; không có chỉ mục toàn văn | (M) `SHOW INDEX` từng bảng | |
| A6 | Ba cột sinh của định mức chặn được hai bản mặc định trùng bộ; hai bản mặc định khác nơi làm của cùng mã thì được | (M) và (S): chèn thử. Đã chạy thử trước ngày 10/12/2026, đạt | |
| A7 | `replaces_bom_id` unique: bản thứ hai cùng thay một bản bị cơ sở dữ liệu từ chối | (M) và (S) | |
| A8 | 23 bộ mã khai ở tệp bộ mã của từng cụm, đăng ký ở `code_sets.py`; bản TypeScript sinh bằng script; `BomLineRole` 1 đến 5 trùng số `PackagingRole` | (S) Bài canh bộ mã | |
| A9 | Migration chạy lên được trên bản sao dev có dữ liệu thật và chạy lùi được | (M) `alembic upgrade head`, lùi một bước, lên lại | |
| A10 | Chỉ có một đầu migration; chạy `--autogenerate` sau khi lên đầu không sinh thay đổi nào (kể cả với ba cột sinh) | (M) | |
| A11 | Đơn vị: không còn hai dòng trùng tên sau chuẩn hóa; có unique tên; mỗi nhóm vật lý đúng một đơn vị gốc; đơn vị đang có được gán nhóm, không sinh dòng trùng nghĩa | (M) Đếm | |
| A12 | Điền lùi: `item_group_id`, `stock_unit_id` khớp theo tên đã chuẩn hóa (khớp bằng mã Python, không bằng SQL); `item_role` theo bảng ánh xạ; `biz_status` theo `is_active`; `search_text` có nội dung; số mã không đổi | (M) Đếm trước và sau; số mã lệch `is_active` với `biz_status` bằng 0; số mã không khớp tên được báo ra | |
| A13 | Mọi mã phân loại `NL` có `item_role = 2` | (M) Đếm bằng 0 mã lệch; (S) bài canh | |
| A14 | Cột chữ nhận từ người dùng có `max_length`; chuỗi quá dài nhận 422 | (S) Bài canh độ dài ô chữ đã khai module mới; (M) thử một chuỗi dài hơn cột | |

## 4. B. Dữ liệu nạp

Số mong đợi lấy từ tệp nguồn chép ngày 08/12/2026; nạp từ bản chép mới thì ghi số mới vào biên bản.

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| B1 | Chạy thử (`--dry-run`) in số dòng thêm, sửa, bỏ mà không ghi gì | Đếm dòng các bảng trước và sau | |
| B2 | Mã hàng: khoảng 11.800 dòng nguồn; số nạp + số bỏ (kèm lý do) = số dòng nguồn. Dòng sản phẩm vào tính chất, **không** vào phân loại | Báo cáo của script; số dòng `tab_item_group` không tăng vì mã hàng | |
| B3 | Vật tư bao bì: khoảng 1.000 dòng nguồn; mã đã có được cập nhật, không sinh mã trùng | Đếm | |
| B4 | Pháp lý: 262 tên, 366 hồ sơ (mỗi dòng sheet một hồ sơ, không gộp); các bên, giấy tờ, phạm vi nơi gia công treo đúng hồ sơ; ô bên nhận ghi nhiều tên tách thành nhiều dòng bên. Nạp lần hai không sinh hồ sơ trùng (theo dấu vết dòng nguồn). Ô ngày không phải ngày được đếm và đưa vào báo cáo lệch | Đếm; soát tay 10 tên có nhiều hồ sơ | |
| B5 | Định mức: mỗi mã hàng có định mức ở nguồn ra một bản **nháp**; số dòng khớp số ô có mã ở nguồn | Đếm; soát tay 10 mã | |
| B6 | Dòng ruột của mã hàng được sinh, lượng theo quy cách sản phẩm | Soát tay 10 mã | |
| B7 | Nơi gia công được bật cờ; nhà máy riêng có cờ nội bộ | Danh sách so với sheet | |
| B8 | Chạy script **lần hai** trên cùng tệp: không thêm, không sửa dòng nào | Số thêm và sửa bằng 0 | |
| B9 | Mã đã có trên ERP: script chỉ điền ô đang trống; ô đã có giá trị giữ nguyên, trừ khi chạy với cờ ghi đè nêu tên cột | Sửa tay một ô, nạp lại, ô giữ nguyên; chạy với cờ thì ô đổi | |
| B10 | Nguồn đổi sau khi bản định mức đã hiệu lực: script tạo bản thay ở trạng thái nháp, không sửa bản hiệu lực | Đổi một ô ở tệp thử, nạp lại | |
| B11 | Báo cáo lệch xuất ra tệp ngoài repo, đủ tám loại ở mục 13 | Mở tệp | |
| B12 | Dữ liệu mẫu trong repo nạp được vào cơ sở dữ liệu trống, ra đúng số dòng ghi trong tệp mẫu | (S) Bài kiểm nạp [tệp mẫu](du-lieu/mau-san-pham.json) | |
| B13 | Không có tên khách hàng thành thương hiệu; không có giá, tên người trong tài liệu và dữ liệu mẫu | Soát | |
| B14 | Báo cáo B16 (dữ liệu chưa sạch) chạy được sau nạp; số từng loại lỗi ghi vào biên bản và giao bộ phận soát | Chạy báo cáo | |

## 5. C. Luật kiểm khi ghi và ba quy tắc tính

Mỗi luật ở mục 8 của tệp cơ sở dữ liệu có **ít nhất một bài kiểm tự động**: một ca đúng đi qua, một ca sai bị chặn hoặc được
cảnh báo, câu báo tiếng Việt nói rõ lý do.

| Mã | Luật (số ở mục 8) | Ca phải có | Đạt |
|---|---|---|---|
| C1 | 1. Không đổi mã; xóa mã | Đổi mã bị chặn. Xóa mã chỉ có giá trị tính chất và ảnh: xóa được, dòng con đi theo. Xóa mã có định mức: bị chặn, báo đang dùng ở đâu. Thử ở **cả năm đường xóa** | Phần có định mức: đạt ở P4. Phần cặp mã nhà cung cấp: đạt ở P5 (duoc-CR-815, 12/12/2026), đã rà mã |
| C2 | 2. `is_active` khớp `biz_status` ở mọi đường ghi | Bảng hai chiều ở mục 4.1, thử qua: đường API mới, PATCH của màn cũ, nhập CSV, nhập Excel, tự tạo từ đơn. Nhập CSV không có cột trạng thái không làm mã *ngưng* sống lại | |
| C3 | 3. Đơn vị tồn | Trống sang có: được dù đã có tồn. Đơn vị này sang đơn vị khác khi đã có biến động kho: bị chặn, kể cả sửa cột chữ ở màn cũ | |
| C4 | 4. Ghi chú khi đổi trạng thái xấu hơn | Đường API của Sản xuất thiếu ghi chú bị chặn. Màn cũ bỏ tick *hoạt động* vẫn lưu được | |
| C5 | 5. Kiểm pháp lý **không chặn** | Mã có giấy hết hạn, mã chưa có hồ sơ áp dụng, nơi làm ngoài phạm vi: đều lưu được, đều trả nhãn và câu cảnh báo; không đường nào trả lỗi chặn vì pháp lý | |
| C6 | Đồng bộ cột chữ với id (mục 4.1) | Gửi id: chữ chép theo. Màn cũ gửi chữ khớp tên (khác hoa thường): id được điền. Gửi chữ lạ: giữ chữ, id trống. Đổi tên đơn vị trong danh mục: chữ trên các mã đổi theo | |
| C7 | 6. Thành phần | Dòng trống cả mã lẫn mô tả bị chặn | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C8 | 7. Không vòng lặp, xét theo mã | Vòng trực tiếp; vòng qua ba tầng; vòng chỉ xuất hiện qua một bản **không mặc định**; vòng xuất hiện khi **đổi bản mặc định**; vòng qua bản nháp. Chuỗi 11 tầng bị chặn | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C9 | 8. Một bản mặc định mỗi bộ | Đặt bản thứ hai làm mặc định: bản cũ thôi mặc định, không vấp khóa duy nhất. Hai nơi làm cùng có mặc định | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C10 | 9. Vòng đời bản (mục 4.4) | Sửa bản hiệu lực sinh bản nháp có `replaces_bom_id`. Sửa lần nữa mở lại bản nháp đó. Lên hiệu lực: bản cũ hết hiệu lực, cờ mặc định chuyển sang. Bản rời hiệu lực bị xóa cờ. Cột đầu phiếu của bản hiệu lực bị khóa trừ ba cột cho phép | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C11 | 10, 11. Giới hạn số; mục đích và công ty | Lượng âm, hao hụt 150 %, `base_qty` bằng 0 bị chặn. Bản thuế thiếu công ty bị chặn; bản nội bộ có công ty bị chặn | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C12 | 12. Dòng theo thùng, theo hộp | Quy cách thùng bằng 0 mà có dòng theo thùng: lưu được, có cảnh báo, bung không ra lượng | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C13 | 13. Nơi làm | Nơi làm không có cờ nơi gia công bị chặn; nơi không thuộc danh sách được phép ra cảnh báo | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C14 | 14, 16. Ghim; cùng ruột | Ghim bản của mã khác bị chặn. `same_as_product_id` trỏ thành chuỗi bị chặn | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C15 | 15. Đơn vị và tỷ trọng | `base_unit_id` khác nhóm với đơn vị tồn của mã đầu ra bị chặn. Dòng lít, thành phần tồn kg, thiếu tỷ trọng: cảnh báo | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C16 | 17. Kiểm ghép | Chai cổ 45 với nắp cổ 47 ra cảnh báo | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C17 | 18. Giá trị tính chất | Gõ 1 lít lưu 1000 và hiện lại 1 lít. Đơn vị khác nhóm bị chặn. Lựa chọn của tính chất khác bị chặn. Lựa chọn **đã ngưng** bị chặn. Lưu lần hai kiểu chọn: vẫn một dòng | |
| C18 | 19. Từ điển tính chất | Xóa tính chất hoặc lựa chọn đang có giá trị bị chặn. Đổi kiểu, đổi đơn vị của tính chất đã có giá trị bị chặn, kể cả tính chất người dùng tạo. Tạo tính chất trùng tên sau bỏ dấu bị chặn; mã tự sinh có hậu tố khi trùng | |
| C19 | Quyền của tính chất (mục 4.6) | Người có quyền sửa mã thêm được lựa chọn; không tạo được tính chất mới. Người có quyền duyệt tạo, ngưng, đổi tên được | |
| C20 | 20. Đơn vị | Thêm đơn vị gốc thứ hai cho một nhóm bị chặn; sửa hệ số của đơn vị đã dùng bị chặn; trùng tên bị chặn. Thử cả đường nhập CSV chung | |
| C21 | 21. Giấy tờ, phạm vi hồ sơ | Ngày hết trước ngày bắt đầu bị chặn. Dòng phạm vi trỏ hai đối tượng cùng lúc hoặc không trỏ gì bị chặn. Hai hồ sơ cùng tên, cùng bên nhận: lưu được. Một hồ sơ nhiều bên nhận: lưu được | |
| C22 | 22. Cặp mã nhà cung cấp | Dòng đầu của bộ tự thành mặc định. Duyệt cặp thứ hai trùng bộ *nhà cung cấp, mã bên họ, tình trạng* bị chặn. `resolve_supplier_item` không dùng cặp chờ duyệt, bỏ qua mã rỗng | Đạt ở P5 (duoc-CR-815, 12/12/2026): bài (S) SQLite và ca (M) MySQL 8.0 (khóa duy nhất, collation ghim, duyệt song song qua `TestClient` kèm đối chứng đỏ); đã rà mã, sửa N1, N2 |
| C23 | **Chọn bản định mức** (mục 6.6) | Bản ghim; bản ghim hết hiệu lực đi theo chuỗi thay; đúng nơi làm; lùi về bản dùng chung; không có thì trả *không có*, không đoán. Bung tầng dưới lấy nơi làm của bản cha | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C24 | **Bung lượng** (mục 6.7) | Ra đúng bảng số của hai ca 2.000 chai và 802 chai (thùng 41, nhãn 843, nguyên liệu 44,294 kg và 797,806 kg). Tỷ trọng trên dòng thắng tỷ trọng của bản. Hao hụt nhân dồn hai tầng. Dòng không mã trả chữ và lượng | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| C25 | **Kiểm pháp lý** (mục 6.8) | Từng giấy: biên 181, 180, 0 ngày, hôm qua; vô hạn; hết hạn có cờ đang gia hạn; chứng nhận hợp quy không ngày hết: còn hạn; loại khác thiếu ngày: thiếu ngày; giấy đã ngưng không tính. Hồ sơ: lấy giấy xấu nhất. Chọn hồ sơ: hồ sơ không có phạm vi áp cho mọi mã của tên; hồ sơ giới hạn thương hiệu A không áp cho mã thương hiệu B; đầu vào không có công ty thì bỏ qua chiều công ty. Mã có hai hồ sơ, một hết hạn một còn hạn: ra **còn hạn**. Không hồ sơ nào áp: *chưa có hồ sơ áp dụng*. Chín giá trị hiện trên mã. *Hôm nay* theo giờ Việt Nam | |
| C26 | Soát dòng mồ côi | Lệnh soát tìm ra giá trị tính chất trỏ mã không còn | |

## 6. D. Truy vấn

Chạy (M) trên bản sao dev **sau khi nạp đủ dữ liệu** (khoảng 20.000 mã, 30.000 dòng định mức). Đo **thời gian** ở tầng cơ sở dữ
liệu; `EXPLAIN` chỉ để chẩn đoán khi vượt ngưỡng.

| Mã | Truy vấn | Phải đạt | Đạt |
|---|---|---|---|
| D1 | T1 danh sách mã theo loại, phân trang 50, có cột tình trạng pháp lý | Dưới 150 ms | |
| D2 | T2 tìm chữ không dấu | Tìm *nap*, *ida*, *aba*, *chai* đều ra dòng; dưới 300 ms | |
| D3 | T3 lọc ba tính chất cùng lúc | Dưới 200 ms | |
| D4 | T4 thẻ sản phẩm | Số truy vấn cố định khi định mức có 5 dòng và khi có 50 dòng; tổng dưới 50 ms | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| D5 | T5 bung định mức ba tầng | Mỗi tầng một truy vấn; dưới 100 ms cho một mã | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| D6 | T5b kiểm vòng lặp khi lưu | Dưới 100 ms | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| D7 | T6 tra ngược vật tư dùng ở 500 mã | Dưới 100 ms | Đạt ở P4 (duoc-CR-814, 12/12/2026), chờ agent rà mã |
| D8 | T7 giấy tờ hết hạn trong 180 ngày kèm mã bị ảnh hưởng | Dưới 200 ms | |
| D9 | B09 mã chưa đủ điều kiện (mọi loại thiếu) | Dưới 1 giây | |
| D10 | Mọi danh sách ở tệp 02 | Phân trang và xếp tại máy chủ; có khóa phụ `id`; ô trống xuống cuối; số truy vấn của một trang không tăng theo số dòng | |
| D11 | Xuất Excel 20.000 mã có bộ lọc | Đọc theo lô; bộ nhớ không tăng theo số dòng; cùng thứ tự với màn; có dòng nhật ký xuất kèm bộ lọc | |

Kết quả đo dán vào thư mục `reports/` của kế hoạch làm phần này.

## 7. E. Không làm hỏng phần đang chạy

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| E1 | Nhóm đường **lọc mặc định** ở mục 11.1 không trả mã có loại ngoài 0, 1, 2 khi không truyền tham số; truyền `item_role__in` thì thấy loại khác | (S) Bài kiểm từng đường: danh sách, xuất CSV, công cụ AI tìm mã và lập nháp, số đếm trang chủ, xuất Excel chung | |
| E2 | Nhóm đường **không được lọc** vẫn thấy mọi mã | (S) Nhập CSV một mã hàng đã có: không tạo trùng. Lưu dòng yêu cầu mua hàng với mã loại 4: được. Lấy một mã theo id: được | |
| E3 | Hợp đồng dữ liệu của sản phẩm chỉ thêm trường | So schema trả về trước và sau | |
| E4 | Bài kiểm sẵn có của Sản phẩm, Thu mua, Kho, nhập tệp | Chạy theo thư mục: xanh | |
| E5 | Cụm Giá nguyên vật liệu không đổi hành vi; hai bảng định mức bao bì cũ không bị đụng | Bài kiểm của cụm xanh; số dòng hai bảng cũ không đổi | |
| E6 | Quyền xem giá nguyên liệu vẫn nhận đúng mã nguyên liệu | (S) Bài canh: mã phân loại `NL` luôn có loại mã 2 | |
| E7 | Nhà máy riêng không hiện ở ô chọn nhà cung cấp của đơn mua hàng và công nợ trên **giao diện mới**; đường danh sách nhà cung cấp không lọc mặc định | (S) Bài kiểm tham số | |
| E8 | Năm đường xóa sản phẩm và các bộ chặn xóa của đơn vị, phân loại, nhà cung cấp, công ty báo *đang được dùng ở đâu*, không ra lỗi 500 | (S) có bật khóa ngoài; (M) thử một ca mỗi bảng cha | Phần cặp mã: đạt ở P5 (duoc-CR-815): xóa mã, nhà cung cấp (kể cả dòng xóa của Excel), đơn vị bên họ (kể cả dòng xóa của Excel), bị chặn, không 500; đã rà mã |
| E9 | Hai giao diện mở màn Sản phẩm, lập yêu cầu mua hàng, đơn mua hàng bình thường trên dev; ô chọn mã không hiện mã hàng | Bấm thử trên dev | |
| E10 | Ảnh đại diện của mã cũ vẫn hiện | Bấm thử trên dev | |
| E11 | Cổng kiểm mã: ruff 0 lỗi; typecheck và lint giao diện 0 lỗi | Chạy cổng | |

## 8. F. Quyền, nhật ký, tệp đính kèm

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| F1 | Hai khóa quyền `bom`, `legal_name` khai đủ mười ba chỗ ở mục 9; bài canh đếm khóa quyền và bài canh phạm vi xanh | (S) | Phần `legal_name` xong ở P3 (duoc-CR-812, 96 khóa); phần `bom` xong ở P4 (duoc-CR-814, 97 khóa; chờ agent rà mã) |
| F2 | Vai trò Quản lý thu mua **không** tự nhận quyền trên `bom`, `legal_name` sau khi seed | (S) | Phần `legal_name` xong ở P3 (duoc-CR-812); phần `bom` xong ở P4 (duoc-CR-814; chờ agent rà mã) |
| F3 | Người không có `bom.read` không đọc được dòng định mức qua: API định mức, thẻ sản phẩm, tra ngược, phiếu in, xuất tệp, nhật ký thay đổi (bị che trường), công cụ AI | (S) Mỗi đường một ca | Đã lập trình ở P6 (duoc-CR-816; đã qua lượt rà mã): API định mức, thẻ, tra ngược, in, xuất đều 403 khi thiếu `bom.read`; nhật ký che LÚC ĐỌC (`change_log_read_policy`; thân yêu cầu `/api/boms*` che `lines`, `items`, `density`), cả Nhật ký hệ thống, `/api/audit-logs`, đường lịch sử; bài canh AI và xuất chung. **Ngoài phạm vi, ghi thành nợ:** kênh truy vấn quản trị của bot đọc được mọi bảng, kể cả `tab_change_log` nay có giá trị công thức (có từ trước, không đổi ở P6); giá trị công thức nằm lâu trong `tab_change_log` và gói lưu trữ tháng (đã chấp nhận, 15.1 điểm 35) |
| F4 | Cặp mã nhà cung cấp và nơi được phép không đọc được chỉ với `product.read` | (S) | Phần cặp mã: đạt ở P5 (duoc-CR-815): chỉ `product.read` bị 403; chỉ `bom.read` hay chỉ `supplier.read` đọc được, không rỗng; vai `dept_head` đọc được (hệ quả đã nhận của câu chờ chốt 1 kế hoạch P5). Phần nơi được phép và nhật ký cặp mã: đạt ở P6 (duoc-CR-816; đã qua lượt rà mã): chỉ `product.read` bị 403 ở ma trận B12; `bom.read` hoặc `legal_name.read` đọc được; câu hành động cặp mã và `legal_change` che theo cổng đọc |
| F5 | Ô chọn nơi gia công chỉ trả mã và tên; vào được bằng `bom.read` hoặc `legal_name.read`, không cần quyền nhà cung cấp | (S) | Đã lập trình ở P6 (duoc-CR-816): `GET /api/processors/options` chỉ `{id, code, name}`, gác `bom.read` hoặc `legal_name.read` |
| F6 | Quyền in, xuất của định mức và xuất của tên pháp lý được gác đúng | (S) | Đã lập trình ở P6 (duoc-CR-816): in cần `bom.read` + `bom.print`, xuất cần `bom.read` + `bom.export`, xuất tên pháp lý `legal_name.export`; ghi `tab_export_log` |
| F7 | Tạo, sửa, ngưng, xóa ở 13 bảng mới và cột mới của ba bảng cũ vào nhật ký thay đổi với giá trị cũ và mới, **kể cả dòng con bị xóa theo đầu phiếu** | (S) Mỗi bảng một ca | Đã lập trình ở P6 (duoc-CR-816): bài `test_san_pham_p6_nhat_ky_bang_cr816.py` (thêm, sửa, xóa của các bảng; dòng con theo đầu phiếu mang khóa cha). **Ngoài phạm vi:** đường script, nhập liệu gộp (`actor_kind = 3`) |
| F8 | Sửa một dòng định mức chỉ sinh nhật ký của dòng đó (không phải xóa hết rồi thêm hết) | (S) | Đã lập trình ở P6 (duoc-CR-816): lưu lại 5 dòng, đổi một lượng thì chỉ dòng đó đổi (ô `qty` kèm `updated_by` của AuditMixin); bốn dòng kia không có dòng nhật ký |
| F9 | Lịch sử của một mã thấy thay đổi ở tính chất và cặp mã; lịch sử của một bản định mức thấy thay đổi ở dòng | (S) | Đã lập trình ở P6 (duoc-CR-816): `GET /api/product-history` cho mã, bản, tên pháp lý; dòng con quy về đúng cha; đo MySQL dưới 10 ms mỗi trang 50 |
| F10 | Hành động *xem công thức* được ghi khi mở, bung, so phiên bản, in, xuất một bản có dòng nguyên liệu hoặc phụ gia; không ghi với bản chỉ có vật tư bao bì | (S) | Đã lập trình ở P6 (duoc-CR-816): `formula_view` ở sáu đường đọc, chống lặp 10 phút theo (người, bản), tối đa 100 bản mỗi lượt; bản chỉ bao bì, ruột không ghi; so phiên bản qua hai lượt mở |
| F11 | Ba loại đối tượng tệp mới nhận đúng loại tệp và trần 50 MB; `legal_document` là riêng tư; ảnh sản phẩm giữ trần 5 MB | (S) Bài canh loại tệp và phạm vi tệp | Xong ở P3 (duoc-CR-812): `legal_document`, `product_artwork`, `product_certificate`; xóa mã, giấy, hồ sơ, tên dọn dây tệp |
| F12 | Danh mục dùng chung mọi công ty | (S) Người của hai công ty thấy cùng danh sách | Đã lập trình ở P6 (duoc-CR-816): hai người hai công ty cùng quyền thấy cùng id ở danh sách mã, định mức, tên pháp lý, ma trận nơi được phép, ô chọn nơi gia công |

## 9. G. Tài liệu

| Mã | Điều phải đạt | Đạt |
|---|---|---|
| G1 | Tệp cơ sở dữ liệu khớp với cấu trúc thật sau migration; chỗ đổi khi làm đã sửa lại trong tệp | |
| G2 | Tệp báo cáo và bộ lọc khớp với các đường API đọc đã làm | |
| G3 | `api.md` của phân hệ có dòng cho từng đường mới; mỗi đường có docstring tiếng Việt | |
| G4 | Tài liệu yêu cầu chức năng và phi chức năng của phân hệ cập nhật trạng thái | |
| G5 | Ba tài liệu thiết kế cũ của phân hệ Mặt hàng có ghi chú trỏ về tệp cơ sở dữ liệu | |
| G6 | Câu *không có khóa ngoài nào trỏ vào bảng sản phẩm* trong `CLAUDE.md` và tài liệu mô hình dữ liệu sản phẩm đã sửa | |
| G7 | Skill *them-entity-moi* cập nhật đủ mười ba chỗ; bẫy mới ghi vào `.claude/rules/`; cổng kiểm tài liệu 0 lỗi mới | |
| G8 | Sổ thay đổi có mục CR; nhật ký task có mục của từng phiên | |

## 10. Biên bản

Điền khi nghiệm thu; lưu vào thư mục `reports/` của kế hoạch làm phần này.

| Mục | Nội dung |
|---|---|
| Ngày nghiệm thu | |
| Môi trường | Bản sao dev, ngày chép dữ liệu; tệp nguồn chép ngày |
| Mã nguồn | Nhánh, commit |
| Số liệu nạp | Mã hàng · vật tư · tên pháp lý · hồ sơ pháp lý · định mức · dòng định mức · số bỏ kèm lý do |
| Kết quả từng nhóm | A · B · C · D · E · F · G: số dòng đạt trên tổng |
| Dòng chưa đạt được cho nợ | Mã dòng · lý do · hạn xử lý · người nhận |
| Số lỗi dữ liệu giao bộ phận soát | Theo từng loại của báo cáo B16 |
| Agent rà độc lập | Tên phiên rà, ngày, số điểm tìm thấy và đã xử lý |
| Người nghiệm thu | Chủ dự án; đại diện phòng Sản xuất (phần dữ liệu nạp) |
| Kết luận | Đạt · Đạt có nợ · Chưa đạt |
