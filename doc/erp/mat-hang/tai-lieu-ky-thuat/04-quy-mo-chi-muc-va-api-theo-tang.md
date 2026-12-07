# Quy mô 100 nghìn mã: kích thước bảng, chỉ mục, API gọi theo tầng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp, số ước tính; chờ đo thật ở mục 6 | D-025 |

Đi cùng [02](02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) (sản phẩm, thuộc tính) và [03](03-thiet-ke-don-vi-va-he-so-quy-doi.md)
(đơn vị, quy đổi). Giả định chủ dự án đặt: **100 nghìn mã** vật tư và hàng hóa, **có dữ liệu rác** (trùng, mã thử, mã ngưng).
Câu hỏi: các bảng khác lớn cỡ nào, đánh chỉ mục thế nào cho đúng, và API sản phẩm trả bao nhiêu thông tin là đủ.

## 1. Kích thước các bảng khi có 100 nghìn mã

Giả định: 30 % mã là rác hoặc đã ngưng; mỗi mã trung bình 10 thuộc tính, 2 nhà cung cấp, 2 đơn vị quy đổi; 30 % mã có tồn
ở trung bình 5 kho thuộc 2 công ty; nguyên liệu, bán thành phẩm, thành phẩm theo lô, trung bình 3 lô đang còn.

| Bảng | Số dòng ước tính | Dung lượng cả chỉ mục | Tăng theo |
|---|---|---|---|
| `tab_product` | 100 nghìn | 60 đến 100 MB | Số mã khai mới |
| `tab_attribute_value` | 1 triệu | 150 đến 250 MB | Số mã × số thuộc tính |
| `tab_attribute_value_log` | 1 đến 3 triệu mỗi năm | 300 MB mỗi năm | Số lần sửa; cất bớt sau 2 năm |
| `tab_product_supplier_code` | 200 nghìn | 40 MB | Số cặp mã |
| `tab_product_unit` | 200 nghìn | 20 MB | |
| `tab_attribute`, `tab_attribute_option` | vài trăm, 20 nghìn | Không đáng kể | |
| `tab_inventory` | 300 nghìn | 50 MB | Mã × kho × công ty |
| `tab_inventory_lot` | 1 triệu | 120 MB | Thêm chiều lô |
| `tab_inventory_move` | 100 đến 300 nghìn mỗi năm | 50 MB mỗi năm | Số lần nhập xuất, **bảng phình nhanh nhất về lâu dài** |

Kết luận: 100 nghìn mã vẫn là **cỡ nhỏ** với MySQL (tổng dưới 1 GB). Chậm hay nhanh không do số dòng, mà do **hình dạng câu
truy vấn**: câu quét cả bảng thì 100 nghìn dòng cũng chậm khi chạy mỗi lần gõ phím; câu đi đúng chỉ mục thì 10 triệu dòng
vẫn nhanh.

## 2. Dữ liệu rác ảnh hưởng gì và xử lý thế nào

| Loại rác | Ảnh hưởng | Xử lý |
|---|---|---|
| Mã thử, mã nhập nhầm chưa có chứng từ | Phình bảng, làm nhiễu ô tìm mã | Xóa được (đã có chặn xóa khi còn chứng từ trỏ tới) |
| Mã trùng đã có chứng từ | Hai mã cùng một hàng, tồn bị chia đôi, báo cáo sai | Không xóa, không đổi mã: **ngưng dùng** + cột `replaced_by_code` trỏ mã giữ lại; ô chọn mã gợi ý mã thay thế |
| Mã ngưng dùng | Hiện ra ở ô chọn mã | Ô chọn mã luôn lọc `is_active = 1`; chỉ mục ghép bắt đầu bằng cột này (mục 3) |
| Tên viết lộn xộn, có dấu không dấu | Tìm không ra, khó dò trùng | Cột `search_text` (tên + mã + tên hóa đơn, bỏ dấu, chữ thường) dựng lại mỗi lần lưu; dò trùng bằng `search_text` + bộ thuộc tính |

Không dựng chỉ mục riêng cho `is_active`: cột chỉ có hai giá trị nên chỉ mục một cột vô dụng, phải đi ghép với cột khác.

## 3. Câu truy vấn hay chạy và chỉ mục cho từng câu

Cột *Kỳ vọng* là kết quả `EXPLAIN` phải thấy khi đo (mục 6): `const` / `eq_ref` là trỏ thẳng một dòng, `ref` / `range` là đi
chỉ mục, `ALL` là quét cả bảng (không được có ở câu chạy thường xuyên).

| # | Câu | Chạy khi | Chỉ mục | Kỳ vọng |
|---|---|---|---|---|
| T1 | Tìm mã trong ô chọn (gõ chữ) | Mỗi lần gõ, nhiều nhất | `FULLTEXT (search_text) WITH PARSER ngram` (tiền lệ duoc-CR-477) + `code LIKE 'kw%'` đi chỉ mục unique `code` | `fulltext` / `range` |
| T2 | Lấy một mã theo mã (tự điền dòng chứng từ) | Mỗi dòng chứng từ | Unique `code` (đã có) | `const` |
| T3 | Lấy nhiều mã một lần (chứng từ 50 dòng) | Mở, nhập chứng từ | Unique `code`, câu `code IN (...)` | `range` |
| T4 | Danh sách theo phân loại, đang dùng, xếp theo mã | Màn danh sách | `(item_group_id, is_active, code)` | `ref`, không `filesort` |
| T5 | Biến thể của một sản phẩm cha | Mở sản phẩm có biến thể | `(parent_id)` | `ref` |
| T6 | Nạp thuộc tính của một mã / của 50 mã một trang | Mở mã, danh sách có cột thuộc tính | Unique `(source_type, source_id, attribute_id, value_option_id)`: cột đầu phục vụ luôn câu này | `ref` / `range` |
| T7 | Lọc theo thuộc tính số (dung tích 450 đến 500 ml) | Bộ lọc | `(attribute_id, value_num, source_type, source_id)` | `range`, phủ trọn (không đọc lại bảng) |
| T8 | Lọc theo thuộc tính chọn (màu trắng, cổ 28) | Bộ lọc | `(attribute_id, value_option_id, source_type, source_id)` | `ref`, phủ trọn |
| T9 | Tra ngược mã bên nhà cung cấp khi nạp báo giá, hóa đơn | Nạp tệp | `(supplier_id, supplier_item_code)` | `ref` |
| T10 | Mã bên các nhà cung cấp của một mã | Mở mã, lập đơn mua | `(product_id)` trên `tab_product_supplier_code` | `ref` |
| T11 | Tồn của một mã | Mở mã, ô tồn trên chứng từ | `product_code` trên `tab_inventory` (đã có) | `ref` |
| T12 | Lịch sử mua của một mã | Tab lịch sử | `(product_code, order_date)` (đã có) | `range` |

Luật chỉ mục:

- Bảng giá trị thuộc tính tối đa **bốn chỉ mục** (unique T6, T7, T8, một cho kiểu ref). Thêm nữa thì mỗi lần lưu mã chậm đi
  và bảng phình gấp đôi.
- Chỉ mục ghép đặt **cột lọc bằng** trước, **cột khoảng** sau, **cột cần trả về** cuối để phủ trọn câu.
- Mọi bảng danh sách có khóa phụ `id` khi xếp (luật sẵn có), nên chỉ mục xếp kết thúc bằng cột xếp.

### Chỗ đang yếu trong mã hiện tại

Soát `backend/app/modules/product/controller.py` ngày 07/12/2026:

| Chỗ | Đang làm | Ở 100 nghìn mã | Sửa |
|---|---|---|---|
| Ô tìm mã | `LIKE '%từ%'` trên bốn cột `code`, `name`, `hh_code`, `hh_name` | Quét cả bảng, **hai lần** mỗi phím gõ (đếm tổng + lấy trang) | T1; ô chọn mã bỏ câu đếm tổng |
| Ô chọn mã ở YCMH, kho | Gọi chung đường danh sách (`page_size = 30`) | Kéo theo câu đếm tổng và câu lấy ảnh đại diện mà ô chọn không cần | Đường `options` riêng (mục 4) |
| Danh sách | `count()` trên toàn câu lọc | Chấp nhận được khi có chỉ mục T4 | Giữ |

## 4. API sản phẩm gọi theo tầng

Nguyên tắc: **gọi cơ bản trước, cần thêm mới gọi thêm**. Mỗi tầng một hình dạng cố định; không có đường nào mặc định trả kèm
thuộc tính, tồn, nhà cung cấp.

| Tầng | Đường | Trả gì | Dùng ở | Câu truy vấn |
|---|---|---|---|---|
| 0. Lựa chọn | `GET /api/products/options?search=&limit=30` | `id, code, name, unit, product_kind, is_active, specs` | Ô chọn mã mọi chứng từ, MCP tìm mã | 1 (T1), không đếm tổng, không ảnh |
| 0b. Tra theo lô mã | `POST /api/products/lookup` nhận `codes[]` | Như tầng 0 cho từng mã | Mở chứng từ nhiều dòng, nạp Excel | 1 (T3), thay cho 50 lần gọi |
| 1. Danh sách | `GET /api/products` (đang có) | Cột cơ bản + tên phân loại + ảnh đại diện | Màn danh sách sản phẩm | 3 (đếm, trang, ảnh) |
| 2. Chi tiết | `GET /api/products/{id}` (đang có) | Mọi cột của `tab_product` | Mở một mã | 1 (T2) |
| 3. Phần kèm | `/{id}/attributes`, `/{id}/units`, `/{id}/supplier-codes`, `/{id}/variants`, `/{id}/stock`, `/{id}/purchase-history` (đang có) | Đúng một khối | Từng tab trên màn chi tiết, **chỉ gọi khi mở tab** | 1 mỗi đường |
| 4. Gộp có chủ ý | `GET /api/products?include=attributes,units` | Tầng 1 + khối được xin | Xuất Excel, MCP, báo cáo | 1 thêm cho mỗi khối, gom theo trang, không đọc từng mã |

Luật:

- `include` chỉ nhận danh sách khối khai sẵn; khối lạ trả lỗi 422. Mặc định không kèm gì.
- Hợp đồng `ProductOut` chỉ được **thêm** trường (luật sẵn có), nên tầng 0 là **đường mới** chứ không cắt bớt đường cũ.
- Giao diện: ô chọn mã giữ kết quả trong bộ nhớ đệm của TanStack Query vài phút; tab chi tiết dùng `enabled` theo tab đang
  mở.
- Chứng từ đã lập đọc bản chụp trên dòng, không gọi lại API sản phẩm.

## 5. Dọn bảng phình nhanh về lâu dài

- `tab_attribute_value_log` và `tab_inventory_move`: chốt kỳ theo tháng, dòng quá 24 tháng dời sang bảng lưu trữ cùng cấu trúc
  (báo cáo cũ đọc hai bảng). Chưa cần làm ở năm đầu.
- Không chia bảng (partition) khi chưa quá 10 triệu dòng.

## 6. Đo thật trước khi làm

Số ở mục 1, 3 là ước tính. Trước khi chốt, chạy trên máy local:

1. Script dựng dữ liệu thử: 100 nghìn mã (30 % ngưng dùng, 5 % trùng tên), 1 triệu dòng giá trị thuộc tính, 200 nghìn cặp mã
   nhà cung cấp, 300 nghìn dòng tồn.
2. Chạy `EXPLAIN ANALYZE` cho T1 đến T12, ghi kiểu truy cập, số dòng đọc, thời gian vào bảng kết quả trong tài liệu này.
3. Ngưỡng đạt: T1, T2, T3, T6 dưới 50 ms; T4, T7, T8 dưới 300 ms; không câu thường xuyên nào ra `ALL` hoặc `filesort`.
4. Câu nào trượt ngưỡng thì sửa chỉ mục hoặc câu, đo lại; tới ngưỡng mới viết migration thật.
