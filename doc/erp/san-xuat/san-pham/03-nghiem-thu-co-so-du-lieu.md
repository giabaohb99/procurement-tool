# 03. Nghiệm thu cơ sở dữ liệu phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.8 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Thuộc bộ tài liệu [Sản phẩm của phân hệ Sản xuất gia công](README.md). Đối tượng nghiệm thu: cấu trúc và dữ liệu mô tả ở
[01. Cơ sở dữ liệu](01-co-so-du-lieu.md), phục vụ được các báo cáo ở [02. Báo cáo và bộ lọc](02-bao-cao-va-bo-loc.md).

## Mục đích

Chốt trước **thế nào là xong phần cơ sở dữ liệu**, để người làm biết phải đạt gì và người duyệt biết phải kiểm gì. Mỗi dòng
có cách kiểm cụ thể và kết quả mong đợi; không có dòng nào nghiệm thu bằng cảm nhận.

## Mục lục

1. [Phạm vi nghiệm thu](#1-phạm-vi-nghiệm-thu)
2. [Điều kiện để bắt đầu](#2-điều-kiện-để-bắt-đầu)
3. [A. Cấu trúc và migration](#3-a-cấu-trúc-và-migration)
4. [B. Dữ liệu nạp](#4-b-dữ-liệu-nạp)
5. [C. Luật kiểm khi ghi](#5-c-luật-kiểm-khi-ghi)
6. [D. Truy vấn và chỉ mục](#6-d-truy-vấn-và-chỉ-mục)
7. [E. Không làm hỏng phần đang chạy](#7-e-không-làm-hỏng-phần-đang-chạy)
8. [F. Quyền và nhật ký](#8-f-quyền-và-nhật-ký)
9. [G. Tài liệu](#9-g-tài-liệu)
10. [Biên bản](#10-biên-bản)

## 1. Phạm vi nghiệm thu

**Trong phạm vi:** 15 bảng (3 bảng thêm cột, 12 bảng mới), 20 bộ mã, migration, script nạp, tầng service ghi dữ liệu (luật
kiểm), các đường API đọc đủ để chạy bảy truy vấn T1 đến T7, quyền và nhật ký.

**Ngoài phạm vi** (nghiệm thu riêng ở phần sau): màn hình của phần Sản phẩm; yêu cầu sản xuất; kho; tiền; các phần *để sau*
ở mục 14 của tệp cơ sở dữ liệu; việc chuyển Giá nguyên vật liệu sang đọc định mức chung.

**Mức đạt:** mọi dòng nhóm A, C, D, E, F đạt. Nhóm B đạt khi số liệu khớp và báo cáo lệch đã được bộ phận phụ trách nhận. Nhóm
G đạt trước khi đẩy mã. Dòng không đạt mà chủ dự án cho nợ thì ghi vào biên bản kèm hạn xử lý.

## 2. Điều kiện để bắt đầu

| # | Điều kiện |
|---|---|
| 1 | Bản thiết kế cơ sở dữ liệu ở trạng thái *Hiệu lực* (chủ dự án đã duyệt) |
| 2 | Phòng Sản xuất đã chốt nguồn định mức bao bì chuẩn (điều cần chốt số 2 của tệp cơ sở dữ liệu); chưa chốt thì nhóm B nghiệm thu với định mức ở trạng thái nháp |
| 3 | Có bản sao dữ liệu dev mới để chạy migration và nạp |
| 4 | Tệp nguồn (bản chép các sheet) lưu ngoài repo, ghi ngày chép |

## 3. A. Cấu trúc và migration

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| A1 | Đủ 12 bảng mới, đúng tên | `SHOW TABLES` so với mục 2 của tệp cơ sở dữ liệu | |
| A2 | Ba bảng đã có thêm đủ cột: sản phẩm 15, đơn vị 5, nhà cung cấp 2; cột cũ không đổi tên, không đổi kiểu | `SHOW COLUMNS` trước và sau | |
| A3 | Cả 12 bảng mới có năm cột chuẩn (`id`, `created_at`, `created_by`, `updated_at`, `updated_by`) | Bài kiểm soi model | |
| A4 | Mọi cột `_id` trỏ bảng khác có khóa ngoài thật, cho `NULL`, chặn xóa; dòng con xóa theo đầu phiếu. Hai ngoại lệ: `source_id` và `value_option_id` của `tab_attribute_value` | Truy vấn `information_schema.KEY_COLUMN_USAGE`, so với mục 4 | |
| A5 | Đủ khóa duy nhất và chỉ mục theo mục 10.2; không có chỉ mục trùng lặp | `SHOW INDEX` từng bảng | |
| A6 | Cột sinh `default_key` chặn được hai bản mặc định trùng bộ | Chèn hai bản hiệu lực, mặc định, cùng mã, nơi làm, mục đích, công ty: lần hai bị cơ sở dữ liệu từ chối | |
| A7 | Chỉ mục FULLTEXT dùng bộ tách ngram trên `search_text` của sản phẩm và tên pháp lý | `SHOW CREATE TABLE` | |
| A8 | 20 bộ mã khai ở `status_catalog.py`, đăng ký `code_sets.py`; bản TypeScript sinh bằng script, không viết tay; `BomLineRole` 1 đến 5 trùng số `PackagingRole` | Bài kiểm canh bộ mã; so hai bộ số | |
| A9 | Migration chạy lên được trên bản sao dev **có dữ liệu thật**, và chạy lùi được về trước khi thêm | `alembic upgrade head`, `alembic downgrade` một bước, `upgrade` lại | |
| A10 | Chỉ có một đầu migration | `alembic heads` ra đúng một dòng | |
| A11 | Điền lùi đúng: `item_role` theo phân loại; `item_group_id`, `stock_unit_id` theo tên khớp; `biz_status` theo `is_active`; `search_text` có nội dung; số mã đang có không đổi | Đếm trước và sau; đếm mã có `is_active` lệch `biz_status` bằng 0 | |
| A12 | Đơn vị đang có được **gán** nhóm và hệ số, không sinh dòng trùng nghĩa; mỗi nhóm vật lý đúng một đơn vị gốc | Đếm đơn vị theo tên không trùng; đếm đơn vị gốc theo nhóm | |
| A13 | Model mới khai trong `all_models.py`; `alembic revision --autogenerate` sau khi lên đầu không sinh thay đổi nào | Chạy autogenerate, tệp sinh ra rỗng | |
| A14 | Cột chữ nhận từ người dùng có `max_length` ở schema | Bài kiểm giới hạn đầu vào: gửi chuỗi quá dài nhận 422, không phải 500 | |

## 4. B. Dữ liệu nạp

Số mong đợi lấy từ tệp nguồn chép ngày 08/12/2026; nạp lại từ bản chép mới thì ghi lại số mới vào biên bản.

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| B1 | Script chạy thử (`--dry-run`) in số dòng thêm, sửa, bỏ mà không ghi gì | Đếm dòng các bảng trước và sau khi chạy thử: không đổi | |
| B2 | Mã hàng: khoảng 11.800 dòng nguồn; số nạp + số bỏ (kèm lý do) = số dòng nguồn | Báo cáo của script | |
| B3 | Vật tư bao bì: khoảng 1.000 dòng nguồn; mã đã có ở ERP được cập nhật, không sinh mã trùng | Đếm mã trùng `code` bằng 0 | |
| B4 | Tên pháp lý: khoảng 370 tên; giấy tờ, nơi được phép, thương hiệu nạp vào ba bảng con | Đếm theo bảng; soát tay 10 tên bất kỳ so với sheet | |
| B5 | Định mức: mỗi mã hàng có định mức ở nguồn ra một bản, trạng thái **nháp**; số dòng khớp số ô có mã ở nguồn | Đếm; soát tay 10 mã so với sheet | |
| B6 | Dòng ruột của mã hàng được sinh, lượng theo quy cách sản phẩm | Soát tay 10 mã | |
| B7 | Nơi gia công: khoảng 15 nơi được bật cờ; nhà máy riêng có cờ nội bộ | Danh sách so với sheet | |
| B8 | Chạy script **lần hai** trên cùng tệp nguồn: không thêm dòng nào, không đổi ô nào | Số *thêm* và *sửa* của lần hai bằng 0 | |
| B9 | Ô người dùng đã sửa tay trên ERP sau lần nạp trước không bị đè | Sửa tay một ô, nạp lại, ô giữ nguyên | |
| B10 | Báo cáo lệch xuất ra tệp ngoài repo, đủ bảy loại ở mục 13 của tệp cơ sở dữ liệu | Mở tệp, đủ bảy mục | |
| B11 | Dữ liệu mẫu trong repo nạp được vào cơ sở dữ liệu trống, ra đúng số dòng ghi trong tệp mẫu | Bài kiểm nạp [tệp mẫu](du-lieu/mau-san-pham.json) | |
| B12 | Không có tên khách hàng thành thương hiệu; không có giá, tên người trong tài liệu và dữ liệu mẫu | Soát bảng thương hiệu; soát tệp mẫu | |
| B13 | Báo cáo B16 (dữ liệu chưa sạch) chạy được sau nạp; số từng loại lỗi ghi vào biên bản và giao bộ phận soát | Chạy báo cáo | |

## 5. C. Luật kiểm khi ghi

Mỗi luật ở mục 8 của tệp cơ sở dữ liệu có **ít nhất một bài kiểm tự động**: một ca đúng đi qua, một ca sai bị chặn (hoặc
được cảnh báo) với câu báo tiếng Việt nói rõ lý do.

| Mã | Luật (số ở mục 8) | Ca phải có | Đạt |
|---|---|---|---|
| C1 | 1. Mã không đổi, không tái dùng; mã đang được dùng không xóa | Đổi mã bị chặn; xóa mã có định mức bị chặn và báo đang dùng ở đâu | |
| C2 | 2. `is_active` khớp `biz_status` | Chuyển *ngưng* thì `is_active` sai; chuyển lại thì đúng | |
| C3 | 3. Khóa đơn vị tồn khi đã có tồn | Mã có biến động kho đổi đơn vị bị chặn | |
| C4 | 4. Đổi trạng thái xấu hơn phải có ghi chú | Thiếu ghi chú bị chặn; có ghi chú thì vào nhật ký | |
| C5 | 5. Thành phần là mã đang dùng; không mã thì phải có mô tả | Dòng trống cả mã lẫn mô tả bị chặn | |
| C6 | 6. Không vòng lặp | Vòng trực tiếp và vòng qua ba tầng đều bị chặn | |
| C7 | 7. Một bản mặc định mỗi bộ | Đặt bản thứ hai làm mặc định thì bản cũ tự thôi mặc định; hai nơi làm khác nhau cùng có mặc định | |
| C8 | 8. Bản hiệu lực không sửa tại chỗ | Sửa dòng của bản hiệu lực sinh phiên bản mới ở trạng thái nháp, bản cũ nguyên vẹn | |
| C9 | 9. Giới hạn số | Lượng âm, hao hụt 150 %, `base_qty` bằng 0 bị chặn | |
| C10 | 10. Dòng theo thùng | Quy cách thùng bằng 0 mà có dòng theo thùng bị chặn | |
| C11 | 11. Nơi làm | Nơi làm không có cờ nơi gia công bị chặn; nơi không thuộc danh sách được phép của tên pháp lý ra cảnh báo | |
| C12 | 12. Ghim bản tầng dưới | Ghim bản định mức của mã khác bị chặn | |
| C13 | 13. Đơn vị và tỷ trọng | Dòng lít, thành phần tồn kg, có tỷ trọng: tính ra kg đúng; thiếu tỷ trọng ra cảnh báo | |
| C14 | 14. Kiểm ghép | Chai cổ 45 với nắp cổ 47 ra cảnh báo | |
| C15 | 15. Giá trị tính chất | Gõ 1 lít lưu 1000 và hiện lại 1 lít; gõ đơn vị khác nhóm bị chặn; lựa chọn của tính chất khác bị chặn | |
| C16 | 16. Ngưng thay cho xóa | Xóa lựa chọn đang có giá trị bị chặn; đổi kiểu tính chất hệ thống bị chặn | |
| C17 | 17. Đơn vị gốc | Thêm đơn vị gốc thứ hai cho một nhóm bị chặn | |
| C18 | 18. Ngày giấy tờ | Ngày hết trước ngày bắt đầu bị chặn; giấy vô hạn không cần ngày hết | |
| C19 | 19. Cặp mã chờ duyệt | Cặp chờ duyệt không được dùng để tự đổi mã | |
| C20 | Tính lượng nhiều tầng (mục 6.2) | 2.000 chai, ruột 1 lít, tỷ trọng 1,05: ra 2.100 kg ruột và nguyên liệu theo định mức của ruột; cộng tổng rồi mới làm tròn | |
| C21 | Cảnh báo hạn tính lúc đọc (mục 4.8) | Giấy còn 181 ngày: còn hạn; 180 ngày: sắp hết hạn; hôm qua: hết hạn; vô hạn: còn hạn; thiếu ngày: chưa có | |
| C22 | Người dùng tự tạo tính chất và lựa chọn (mục 4.6) | Người có quyền sửa mã tạo được lựa chọn mới ngay khi nhập; người chỉ có quyền xem thì không | |

## 6. D. Truy vấn và chỉ mục

Chạy trên bản sao dev **sau khi nạp đủ dữ liệu** (khoảng 20.000 mã, 30.000 dòng định mức). Thời gian đo ở tầng cơ sở dữ liệu.

| Mã | Truy vấn | Phải đạt | Đạt |
|---|---|---|---|
| D1 | T1 danh sách mã theo loại, phân trang 50 | `EXPLAIN`: dùng chỉ mục loại mã, không sắp xếp ngoài, không quét cả bảng; dưới 100 ms | |
| D2 | T2 tìm chữ không dấu | Dùng FULLTEXT; gõ đầu mã dùng unique `code`; dưới 200 ms | |
| D3 | T3 lọc ba tính chất cùng lúc | Mỗi điều kiện đi trên chỉ mục tính chất; dưới 200 ms | |
| D4 | T4 thẻ sản phẩm | Đúng năm truy vấn, không tăng theo số dòng định mức; tổng dưới 50 ms | |
| D5 | T5 bung định mức ba tầng | Đệ quy dừng đúng; dưới 100 ms cho một mã | |
| D6 | T6 tra ngược vật tư dùng ở 500 mã | Dùng `(component_id, bom_id)`; dưới 100 ms | |
| D7 | T7 giấy tờ hết hạn trong 180 ngày kèm mã bị ảnh hưởng | Quét khoảng trên `(valid_to, is_perpetual)`; dưới 200 ms | |
| D8 | Mọi danh sách ở tệp 02 | Phân trang và xếp tại máy chủ; có khóa phụ `id`; ô trống xuống cuối; không truy vấn lặp theo dòng (đếm số truy vấn của một trang không tăng theo số dòng) | |
| D9 | Mỗi bộ lọc ở mục 5 của tệp 02 | Có chỉ mục tương ứng và `EXPLAIN` cho thấy được dùng | |
| D10 | Xuất Excel 20.000 mã | Đọc theo lô; bộ nhớ tiến trình không tăng theo số dòng; cùng thứ tự với màn | |

Kết quả `EXPLAIN` của D1 đến D7 dán vào thư mục `reports/` của kế hoạch làm phần này.

## 7. E. Không làm hỏng phần đang chạy

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| E1 | Các đường đọc cũ của sản phẩm mặc định chỉ trả loại mã 0, 1, 2: danh sách, ô chọn mã hai giao diện, công cụ AI tìm mã, số đếm trang chủ, xuất CSV | Bài kiểm từng đường: sau khi nạp mã hàng, số dòng trả về bằng trước khi nạp | |
| E2 | Hợp đồng dữ liệu của sản phẩm chỉ thêm trường | So schema trả về trước và sau: không mất, không đổi kiểu trường nào | |
| E3 | Bài kiểm sẵn có của Sản phẩm, Thu mua (yêu cầu mua hàng, đơn mua hàng, nhận hàng), Kho | Chạy theo thư mục: xanh | |
| E4 | Cụm Giá nguyên vật liệu không đổi hành vi; hai bảng định mức bao bì cũ không bị đụng | Bài kiểm của cụm xanh; số dòng hai bảng cũ không đổi qua migration và nạp | |
| E5 | Quyền xem giá nguyên liệu vẫn nhận đúng mã nguyên liệu; mã nguyên liệu luôn có phân loại `NL` và loại mã 2 | Bài kiểm canh hai cột khớp | |
| E6 | Nhà máy riêng không hiện ở ô chọn nhà cung cấp của đơn mua hàng và công nợ | Bài kiểm ô chọn | |
| E7 | Xóa sản phẩm, xóa đơn vị, dòng *xóa* trong tệp nhập CSV báo *đang được dùng ở đâu* thay vì lỗi khóa ngoài | Bài kiểm ba đường | |
| E8 | Hai giao diện (bản cũ và bản mới) mở màn Sản phẩm, lập yêu cầu mua hàng, đơn mua hàng bình thường trên dev | Bấm thử trên dev | |
| E9 | Cổng kiểm mã: ruff 0 lỗi; typecheck và lint giao diện 0 lỗi | Chạy cổng | |

## 8. F. Quyền và nhật ký

| Mã | Điều phải đạt | Cách kiểm | Đạt |
|---|---|---|---|
| F1 | Hai khóa quyền mới `bom`, `legal_name` khai đủ các sổ đăng ký; phạm vi khai `PUBLIC` | Bài kiểm canh phạm vi và sổ quyền xanh | |
| F2 | Người không có `bom.read` không đọc được dòng định mức qua bất kỳ đường nào (kể cả thẻ sản phẩm, tra ngược) | Bài kiểm từng đường | |
| F3 | Ô chọn nơi gia công chỉ trả mã và tên, gác bằng `bom.read`, không cần quyền xem nhà cung cấp | Bài kiểm: người không có `supplier.read` vẫn chọn được; dữ liệu trả về không có trường nào khác | |
| F4 | Tạo, sửa, ngưng, đổi trạng thái ở cả 12 bảng mới và các cột mới của ba bảng cũ đều vào nhật ký thay đổi với giá trị cũ và mới | Bài kiểm mỗi bảng một ca | |
| F5 | Xem định mức có dòng nguyên liệu hoặc phụ gia ghi một dòng nhật ký *xem* (người, lúc, bản định mức) | Bài kiểm | |
| F6 | Xuất tệp ghi nhật ký xuất | Bài kiểm | |
| F7 | Danh mục dùng chung mọi công ty: người của hai công ty khác nhau thấy cùng danh sách mã, định mức nội bộ, tên pháp lý | Bài kiểm | |
| F8 | Sau khi đổi vai trò mẫu, bộ nhớ đệm quyền được xóa | Bài kiểm sẵn có của phân quyền | |

## 9. G. Tài liệu

| Mã | Điều phải đạt | Đạt |
|---|---|---|
| G1 | Tệp cơ sở dữ liệu khớp với cấu trúc thật sau migration (tên cột, kiểu, chỉ mục); chỗ đổi khi làm đã sửa lại trong tệp | |
| G2 | Tệp báo cáo và bộ lọc khớp với các đường API đọc đã làm | |
| G3 | `api.md` của phân hệ có dòng cho từng đường mới; mỗi đường có docstring tiếng Việt | |
| G4 | Tài liệu yêu cầu chức năng và phi chức năng của phân hệ cập nhật trạng thái các tính năng đã có dữ liệu | |
| G5 | Ba tài liệu thiết kế cũ của phân hệ Mặt hàng có ghi chú trỏ về tệp cơ sở dữ liệu ở phần đã được thay | |
| G6 | Luật riêng (nếu phát sinh bẫy khi làm) ghi vào `.claude/rules/`; cổng kiểm tài liệu 0 lỗi mới | |
| G7 | Sổ thay đổi có mục CR; nhật ký task có mục của từng phiên | |

## 10. Biên bản

Điền khi nghiệm thu; lưu vào thư mục `reports/` của kế hoạch làm phần này.

| Mục | Nội dung |
|---|---|
| Ngày nghiệm thu | |
| Môi trường | Bản sao dev, ngày chép dữ liệu; tệp nguồn chép ngày |
| Mã nguồn | Nhánh, commit |
| Số liệu nạp | Mã hàng · vật tư · tên pháp lý · định mức · dòng định mức · số bỏ kèm lý do |
| Kết quả từng nhóm | A · B · C · D · E · F · G: số dòng đạt trên tổng |
| Dòng chưa đạt được cho nợ | Mã dòng · lý do · hạn xử lý · người nhận |
| Số lỗi dữ liệu giao bộ phận soát | Theo từng loại của báo cáo B16 |
| Người nghiệm thu | Chủ dự án; đại diện phòng Sản xuất (phần dữ liệu nạp) |
| Kết luận | Đạt · Đạt có nợ · Chưa đạt |
