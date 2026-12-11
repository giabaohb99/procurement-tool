# P1 phần Sản phẩm: mã, đơn vị, thương hiệu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 11/12/2026 | anh Được (NSU231) | Hiệu lực — anh Được duyệt 11/12/2026, ba câu mục 7 theo mặc định; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Trạng thái kế hoạch: **xong** (duyệt 11/12/2026, gộp `erp-v2` 11/12/2026; báo cáo [đợt A](reports/lap-trinh-dot-a.md), [đợt B](reports/lap-trinh-dot-b.md), [đợt C](reports/lap-trinh-dot-c.md), [rà mã](reports/ra-ma-sau-lap-trinh.md)). Thiết kế gốc: [01 cơ sở dữ liệu bản 1.2](../../san-pham/01-co-so-du-lieu.md),
[03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md). Chi tiết: [dữ liệu](phase-01-du-lieu.md),
[màn hình](phase-02-man-hinh.md), [kiểm thử](phase-03-kiem-thu.md). Bản 1.1 sửa B1, B2, N1 đến N12 và nhận 12 gợi ý của lượt rà.

## 1. Mục đích

Dựng nền cột trên mã để phần Kho tạo được bảng có khóa ngoài thật, mà Thu mua và Giá nguyên vật liệu **không đổi hành vi**.
P1 không thay sheet nào trực tiếp; là nền cho sheet *DANH SÁCH TỔNG* (nạp ở P7). Chỉ backend, cơ sở dữ liệu, một chỗ sửa nhỏ ở
frontend-v2 (E7).

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| 15 cột mới, nới 2 cột chữ của `tab_product`; 5 cột và unique tên của `tab_unit`; 2 cờ của `tab_supplier`; bảng `tab_product_brand` | Bảng `tab_legal_name`, khóa ngoài và luật đồng bộ của `legal_name_id` (P3) |
| Sáu bộ mã: `ItemRole`, `ProductBizStatus`, `ProductDesignStatus`, `ProductLegalStatus`, `UnitCategory`, `StockCondition` (đủ 4 số) | 17 bộ mã còn lại (phần dùng chúng) |
| Bộ đồng bộ `before_flush` cho tám đường ghi; lan tên đơn vị, phân loại xuống mã | Hàm kiểm pháp lý (P3); kiểm *có định mức* khi xóa (P4); tính chất (P2) |
| Luật đơn vị; CRUD thương hiệu; đường đổi trạng thái; lỗi bộ đồng bộ ở nhập Excel thành lỗi từng dòng | Gắn `item_role` theo bảng ánh xạ thật, bật cờ nơi gia công (script sau, khi có dữ liệu) |
| Lọc loại mã 0, 1, 2 ở các đường đọc của Thu mua; tham số ẩn nhà máy riêng | Màn Sản phẩm của Sản xuất (P9); nút *tìm cả mã hàng* |
| Năm đường xóa mã đi qua bộ đếm, dây ảnh đi theo; lỗi khóa ngoài khi xóa danh mục thành 400 | Bộ chặn xóa nhà cung cấp, công ty theo bảng mới (P3 đến P5) |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P1-01 | Migration chạy lại được: kiểm trùng chỉ đọc trước mọi DDL; cột, bảng, chỉ mục, bộ mã; gộp trùng đơn vị; điền lùi | A2, A10 đến A13 |
| P1-02 | Đồng bộ `biz_status` với `is_active`, id với cột chữ, `search_text`, NL thành loại 2 | C2, C6, A13 |
| P1-03 | Luật đơn vị (gốc, hệ số, nhóm, trùng tên) ở CRUD, CSV chung, Excel; chặn đổi đơn vị tồn; chặn đổi tên phân loại NL | C3, C20 |
| P1-04 | `POST /api/products/{id}/status` bắt ghi chú khi chuyển xấu hơn | C4, C5 (phần P1) |
| P1-05 | CRUD `/api/product-brands`, gác khóa `product`, sổ chặn xóa riêng `product_brand` | E8 (thương hiệu) |
| P1-06 | Lọc loại mã mặc định ở sáu đường đọc; giữ nguyên đường tra đúng mã | E1, E2, E3 |
| P1-07 | Cờ `is_processor`, `is_internal`; tham số `is_internal` ở danh sách nhà cung cấp; hai ô chọn ở frontend-v2 | E7 |
| P1-08 | Năm đường xóa mã đi qua bộ đếm, dây ảnh đi theo; xóa danh mục vướng khóa ngoài báo 400 | C1 (phần P1), E8 |

## 4. Khác với cách làm hiện tại (Thu mua cần biết)

| Hiện nay | Sau P1 |
|---|---|
| Phân loại trên 1.122 mã viết *Nhãn thùng* (1.090), *Nhãn phụ* (32) | Thành đúng tên danh mục *Nhãn Thùng*, *Nhãn Phụ*; YCMH mới chép chữ mới. Lọc, báo cáo không đổi (so chữ không phân biệt hoa thường); nhật ký thay đổi không ghi (migration không qua ORM), số này có trong log migration |
| Tìm mã theo mã, tên, mã HH, tên HH có dấu | Thêm tìm không dấu và theo tên nhãn hiệu, tên hóa đơn (tập kết quả chỉ lớn lên) |
| Nhập lại CSV sản phẩm bật lại mã đã ngưng | Tệp không có cột *Hành động* thì giữ nguyên trạng thái mã |
| Nhập Excel danh mục với mã viết thường lặng lẽ đổi hoa thường của mã có sẵn | Giữ nguyên mã có sẵn; dòng vi phạm luật mới chỉ báo lỗi dòng đó, lô vẫn chạy |
| Xóa mã qua Excel danh mục không xét chứng từ | Bị chặn như nút xóa, báo đang dùng ở đâu |
| Tạo được đơn vị *kg* khi đã có *Kg*; đổi tên phân loại tự do | Bị chặn; danh mục đơn vị có thêm khoảng 12 đơn vị chuẩn; không đổi tên được phân loại *NL* (và không đặt tên khác thành *NL*) |
| Ô chọn mã thấy mọi mã | Chỉ loại 0, 1, 2 (lúc gộp chưa mã nào loại 3 đến 5, đo trên `prod_snap`: 0 mã bị ẩn) |

## 5. Xong khi

Mọi dòng A2, A10 đến A13, C1 (phần P1), C2, C3, C4, C5 (phần P1), C6, C20, E1 đến E4, E7, E8 (phần P1) đạt theo
[phase-03](phase-03-kiem-thu.md), gồm các ca (M) chống xanh giả của SQLite; ruff 0 lỗi; `kiem_tai_lieu.py` không lỗi mới;
typecheck, lint frontend-v2 0 lỗi; agent rà chấm trên mã thật. **Phần nợ:** C1 phần *có định mức* sang P4, phần *giá trị tính
chất* sang P2; C5 phần hàm kiểm pháp lý sang P3; E8 phần nhà cung cấp, công ty sang P3 đến P5.

## 6. Điều đã tự quyết

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | `POST /api/products/{id}/status` tối thiểu, gác `product.write` (xem câu chờ chốt 2) | Một dòng `require` ở `status_controller.py` |
| 2 | E7: `is_internal` vào `FILTERABLE` (mặc định không lọc); frontend-v2 truyền `is_internal: false` ở ô chọn đơn mua hàng và YCTT trắng (xem câu chờ chốt 1) | Thêm tham số ở các ô chọn khác, danh sách ở câu 1 |
| 3 | Lọc mặc định `item_role IN (0,1,2)` khi không có `item_role`, `item_roles`, `item_role__*` | Một hằng `PURCHASING_ITEM_ROLES` |
| 4 | Điền lùi `item_role`: chỉ phân loại `NL` thành 2, còn lại 0 (lệch tệp 01 với *NL NK*, *NL Icare*: ghi nợ) | Script gắn loại theo bảng ánh xạ khi Thu mua xác nhận |
| 5 | A10 hiểu là *autogenerate không sinh thay đổi cho bốn bảng của P1*; migration gọt tay | Việc dọn trôi dạt riêng, ngoài CR này |
| 6 | Kiểm (M) trên database tạm chép từ `prod_snap`, xóa sau | Đổi tên database nguồn trong lệnh |
| 7 | Migration **chạy lại được**: kiểm trùng đơn vị chỉ đọc **trước mọi DDL**, không chắc thì `raise` khi chưa đụng gì; mọi bước kiểm tồn tại trước khi tạo; dữ liệu lệch khác (không khớp tên, chữ đổi) chỉ đếm và log | Muốn dừng cứng ở chỗ khác thì thêm `raise` vào hàm kiểm trước DDL, không đặt giữa các bước |
| 8 | Luật *phân loại NL thì loại 2* đặt trong bộ đồng bộ; kèm chặn đổi tên phân loại NL (câu chờ chốt 3) | Bỏ một nhánh trong `sync_rules.py` |
| 9 | Hệ số đơn vị trống sang có được; đổi hệ số, đổi nhóm, bỏ cờ gốc của đơn vị đã dùng bị chặn | Một điều kiện trong `unit_rules.py` |
| 10 | Chặn đổi `code` ở bộ đồng bộ **giữ nguyên**; nhập Excel không gán lại khóa `dedupe` và bọc từng dòng trong `begin_nested()`, lỗi của bộ đồng bộ thành lỗi dòng (cả lượt xem trước) | Bỏ bọc dòng thì lô Excel hỏng cả lô như cũ |
| 11 | Tìm chữ: giữ bốn `LIKE` cũ, thêm `OR search_text LIKE` chữ đã bỏ dấu (`autoescape`) | Sửa một biểu thức |
| 12 | `legal_name_id`: BIGINT NULL có chỉ mục, không khóa ngoài; **có trả ra** ở `ProductOut` (chỉ thêm trường), **không nhận ghi** ở P1 | P3 thêm khóa ngoài và trường ghi |
| 13 | `make_crud_router` thêm ba tham số tùy chọn, mặc định giữ hành vi cũ: `validate_import_row` (kiểm dòng CSV, cả dòng chờ trong phiên), `reference_entity` (sổ chặn xóa), `api_label` (nhãn mô tả API) | Bỏ tham số thì luật đơn vị ở CSV và nhãn thương hiệu phải viết tay |

## 7. Câu đã chốt (11/12/2026: theo mặc định)

| # | Câu hỏi | Mặc định sẽ làm |
|---|---|---|
| 1 | E7 ẩn nhà máy riêng chỉ ở hai ô chọn (đơn mua hàng, YCTT trắng) hay cả ô chọn nhà cung cấp ở xử lý YCMH, chọn NCC, xử lý YCBG, phiếu khảo sát, báo giá bao bì? *Công nợ* ở tệp 01 có phải YCTT trắng? | Chỉ hai ô chọn |
| 2 | `legal_status` ở đường đổi trạng thái gác bằng `product.write` ở P1, hay tách khóa ngay? | `product.write`; tách `legal_name.write` ở P6 |
| 3 | Đổi tên phân loại *NL* sau P1: chặn hẳn hay cho đổi kèm cảnh báo? | Chặn hẳn (cả đổi tên khác thành *NL*) |

## 8. Phụ thuộc, rủi ro, cách gỡ khi kẹt

Trước: thiết kế bản 1.2, bản sao `prod_snap`, `erp-v2` mới nhất (đầu migration lúc viết `vpnreset805`; lúc gộp 11/12 nối sau `stock810` của phần Kho, bao-CR-810, bảng `tab_product_brand` do `stock810` tạo). Sau: **P1 chặn Kho K1**;
P2 đến P5 dùng cột của P1; Kho khai nối thêm vào sổ chặn xóa `product_brand`.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Migration lỗi giữa chừng lúc khởi động (`start.prod.sh` có `set -e`), API khởi động lặp chết | Thấp x Cao | Kiểm trước DDL; mọi bước chạy lại được; ca (M) cố ý dừng ở bước 5 rồi chạy lại |
| Bộ nghe chạy ở mọi flush của cả hệ | Chắc chắn x Trung bình | Thoát ngay khi phiên không có `Product`, `Unit`, `ItemGroup`; bảng tra để trong `session.info` |
| Bộ đồng bộ chạy sau bộ theo dõi thay đổi | Trung bình x Trung bình | Gắn trước `install_change_tracker()`; bài kiểm thứ tự |
| SQLite so chữ phân biệt hoa thường nên bài (S) xanh giả | Cao x Trung bình | Ca (M) chèn sẵn tên trùng, mã viết thường (phase-03 mục 3) |
| 678 mã prod có phân loại chữ không có trong danh mục | Chắc chắn x Thấp | Đếm, báo; Thu mua thêm phân loại sau |

**Cách gỡ khi prod (hoặc dev) kẹt ở migration `sanpham809`:** (1) xem log `api`: mỗi bước in `sanpham809 bước N xong`; (2)
`SELECT version_num FROM alembic_version` còn đầu cũ là migration chưa xong; (3) đọc câu lỗi: nếu là kiểm trùng đơn vị thì chưa
đụng gì, sửa tên đơn vị trên màn rồi khởi động lại; lỗi khác thì sửa nguyên nhân rồi khởi động lại, các bước đã xong tự bỏ qua;
(4) cần lùi hẳn: `alembic stamp sanpham809` rồi `alembic downgrade stock810` (chiều lùi cũng kiểm tồn tại); (5) cần API lên
ngay: quay về image trước, mã cũ chạy được trên lược đồ đã thêm cột (cột mới đều có mặc định). Chi tiết ở phase-01 mục 4.3.

## 9. Các bước

| # | Việc | Ước lượng | Ngày |
|---|---|---|---|
| 1 | Chủ dự án duyệt bản 1.1, trả lời ba câu mục 7 | 0,5 ngày | 11/12 |
| 2 | Sáu bộ mã, sinh `statuses.ts` | 0,25 ngày | 14/12 |
| 3 | Model, schema, migration cấu trúc chạy lại được; lên, lùi, lên trên `procurement` local | 1 ngày | 14/12 đến 15/12 |
| 4 | Gộp đơn vị, điền lùi; các ca (M) trên bản sao `prod_snap` | 0,75 ngày | 15/12 |
| 5 | Bộ đồng bộ, `search_text`, lan tên; C2, C6 | 1 ngày | 16/12 |
| 6 | Luật đơn vị, thương hiệu, đường đổi trạng thái, nhập Excel từng dòng (C3, C4, C20, B2) | 0,75 ngày | 17/12 |
| 7 | Lọc loại mã, cờ nhà cung cấp, hai ô chọn frontend-v2; năm đường xóa (E1 đến E3, E7, C1, E8) | 0,75 ngày | 17/12 |
| 8 | Cổng kiểm, E4, tài liệu, agent rà sau làm, merge vào `erp-v2` | 1 ngày | 18/12 |

Tổng khoảng **6 ngày**. **Ngày dự kiến gộp: thứ Sáu 18/12/2026**, nếu bản 1.1 được duyệt trong 11/12; trễ bao nhiêu lùi bấy
nhiêu. Lùi phiên bản: `alembic downgrade` một bước rồi revert commit; chưa lên `main`.
