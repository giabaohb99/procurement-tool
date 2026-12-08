# Thiết kế đơn vị tính và hệ số quy đổi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp phác thảo, chờ chủ dự án chốt mục 7 | D-025 |

Đi cùng [02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md](02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md). Nguồn so sánh:
ERPNext (UOM, UOM Conversion Factor, bảng `uoms` trên Item, xem [nghiên cứu mặt hàng mục 2.4](../nghien-cuu/00-nghien-cuu-mat-hang-erpnext.md)),
Odoo (nhóm đơn vị và tỷ lệ so với đơn vị gốc của nhóm).

Chủ dự án chốt 07/12/2026: thuộc tính đo lường (dung tích, khối lượng, kích thước) **nhập số và chọn đơn vị**, không gõ chữ
tự do; hệ quy về đơn vị gốc để lọc và so trùng.

## 1. Ba tầng quy đổi

| Tầng | Câu hỏi nó trả lời | Ví dụ | Bảng |
|---|---|---|---|
| 1. Chung toàn hệ | Đơn vị vật lý đổi nhau thế nào | 1 l = 1000 ml; 1 gallon = 3785,411784 ml; 1 kg = 1000 g | `tab_unit` (thêm cột) |
| 2. Theo từng mã hàng | Mã này đóng gói thế nào, đổi sang đơn vị tồn ra sao | Mã `HH0223`: 1 thùng = 24 chai; nguyên liệu `NLT012`: 1 can = 25 kg | `tab_product_unit` (mới) |
| 3. Theo nhà cung cấp | Đơn vị bên họ đổi sang đơn vị tồn của mình ra sao | NCC B bán theo kg, mình tồn theo cái: 1 kg = 250 cái | `tab_product_supplier_code` (đã có ở tài liệu 02, đổi cột đơn vị) |

Thứ tự tìm hệ số khi lập chứng từ: tầng 3 (nếu chứng từ có nhà cung cấp) → tầng 2 → tầng 1. Không tìm ra thì chặn lưu, báo
*chưa khai quy đổi*.

Tầng 1 chỉ dùng cho đơn vị **vật lý**. *Thùng, hộp, bao, cuộn* không có hệ số chung (thùng mã này 24 chai, mã kia 12 chai), nên
luôn khai ở tầng 2.

## 2. Tầng 1: `tab_unit` thêm cột

Bảng đang có `code`, `name`, `is_active`. Thêm:

| Cột | Kiểu | Ghi chú |
|---|---|---|
| category | SMALLINT | `UnitCategory`: 1 đếm · 2 khối lượng · 3 thể tích · 4 chiều dài · 5 diện tích · 6 đóng gói |
| symbol | VARCHAR(25) | Ký hiệu hiện trên màn: ml, l, gal, kg |
| factor_to_base | DECIMAL(24,10) NULL | 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm. Nhóm đếm và đóng gói để trống |
| is_base | BOOL | Đúng một đơn vị gốc mỗi nhóm: g, ml, mm, cái |
| must_be_whole | BOOL | Chặn số lẻ trên chứng từ (cái, chai, thùng) |

Đổi giữa hai đơn vị cùng nhóm: `số_đích = số_nguồn × factor_nguồn ÷ factor_đích`. Cách của Odoo: không cần bảng cặp
đơn vị như ERPNext, thêm một đơn vị là thêm một dòng.

Dữ liệu mẫu:

| code | symbol | category | factor_to_base | is_base |
|---|---|---|---|---|
| ML | ml | 3 thể tích | 1 | có |
| L | l | 3 thể tích | 1000 | |
| GAL | gal | 3 thể tích | 3785,411784 | |
| G | g | 2 khối lượng | 1 | có |
| KG | kg | 2 khối lượng | 1000 | |
| CM | cm | 4 chiều dài | 10 | |
| CAI | cái | 1 đếm | 1 | có |
| THUNG | thùng | 6 đóng gói | (trống) | |

## 3. Tầng 2: `tab_product_unit` (mới)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT | Chỉ mã giao dịch được (loại 1, 3) |
| unit_id | BIGINT | |
| factor | DECIMAL(18,6) | 1 đơn vị này bằng bao nhiêu **đơn vị tồn** của mã. Dòng đơn vị tồn luôn có hệ số 1, tự thêm |
| is_purchase_default | BOOL | Đơn vị mặc định khi lập đơn mua |
| is_sale_default | BOOL | Đơn vị mặc định khi bán |
| barcode | VARCHAR(50) | Mã vạch của tầng đóng gói (mã thùng khác mã chai); để trống được |

Unique `(product_id, unit_id)`. Cho phép khác nhóm vật lý trên từng mã: nguyên liệu tồn theo kg mà mua theo can thì khai
*1 can = 25 kg* ở đây (hệ số đã gồm tỷ trọng).

Đơn vị tồn của mã: thêm cột `tab_product.stock_unit_id` BIGINT. Giữ cột chữ `unit` cũ (hợp đồng `ProductOut` chỉ thêm
trường) và đồng bộ hai cột khi lưu. **Khóa đổi đơn vị tồn** khi mã đã có dòng tồn hoặc biến động kho, như ERPNext.

Lưu ý hiện trạng: nghiên cứu mặt hàng đếm được **94 %** mã đang để trống ĐVT. Phải dọn ĐVT tồn kho trước khi bật quy đổi
(đề xuất, duyệt, nạp theo lô), nếu không tầng 2 không có gốc để tính.

## 4. Tầng 3: sửa `tab_product_supplier_code`

Đổi `supplier_unit VARCHAR` thành `supplier_unit_id BIGINT`; `conversion_factor` giữ nghĩa *1 đơn vị bên họ bằng bao nhiêu
đơn vị tồn của mình*. Để trống thì lấy theo tầng 2 rồi tầng 1.

## 5. Thuộc tính đo lường dùng đơn vị

- `tab_attribute.base_unit` (chữ) đổi thành `base_unit_id` trỏ `tab_unit`. Màn sản phẩm hiện ô số và ô chọn đơn vị, ô chọn
  chỉ liệt kê các đơn vị **cùng nhóm** với đơn vị gốc (dung tích chỉ ra ml, l, gal).
- `tab_attribute_value` thêm `value_unit_id`: đơn vị người nhập đã chọn. `value_num` luôn lưu theo đơn vị gốc để lọc và so
  trùng; màn hiện lại đúng đơn vị đã nhập (gõ 5 l thì lưu 5000 ml, hiện lại *5 l*).
- Ví dụ: Dung tích 5 l → `value_num = 5000`, `value_unit_id = L`; 10 gal → `value_num = 37854,11784`, `value_unit_id = GAL`.

## 5a. Đơn vị gốc là gì, thuộc tính nào quy đổi được

**Đơn vị gốc chỉ là đơn vị máy dùng để lưu, người dùng không thấy và không phải chọn.** Người nhập chọn đơn vị nào cũng
được (dữ liệu phòng gửi ghi cm thì chọn cm, ghi m thì chọn m); máy đổi về đơn vị gốc để lưu, nhờ vậy *chai cao 20 cm* và
*chai cao 210 mm* so được với nhau và lọc *cao từ 19 đến 22 cm* ra cả hai. Chọn mm hay cm làm gốc chỉ là việc kỹ thuật,
kết quả như nhau; mặc định chọn đơn vị nhỏ nhất thường dùng (g, ml, mm, cái) để ít số lẻ.

**Thuộc tính quy đổi được** là thuộc tính kiểu số hoặc khoảng **có khai `base_unit_id`**. Nhóm của đơn vị gốc quyết định ô
chọn đơn vị liệt kê gì:

| Thuộc tính | data_type | base_unit_id | Ô chọn đơn vị | Quy đổi |
|---|---|---|---|---|
| Dung tích | range | ml | ml, l, gal | Có |
| Chiều cao, kích thước thùng | number | mm | mm, cm, m | Có |
| Trọng lượng | number | g | g, kg | Có |
| Số lớp carton | number | (trống) | Không hiện | Không, số đếm trơn |
| Màu, size, cổ chai | select | (trống) | Không hiện | Không, chọn trong danh sách |
| Ghi chú quy cách | text | (trống) | Không hiện | Không |

Đổi đơn vị gốc của thuộc tính đã có giá trị thì bị chặn (phải đổi kèm toàn bộ giá trị), nên khai đúng ngay lúc tạo thuộc tính.

## 5b. Quy cách thùng và lượng cho đơn theo cách phòng đang tính

Nguồn: tài liệu phòng cập nhật 07/12/2026, tổng hợp ở
[`25-tong-hop-tai-lieu-phong-san-xuat-0712.md`](../../san-xuat/nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.3, 3.4.

| Phòng đang làm | Trong thiết kế này |
|---|---|
| Mã hàng hóa có *ĐVT thành phẩm* (Chai), *số thành phẩm mỗi thùng* (40), *số mỗi hộp*; ghi trên định mức vật tư | Tầng 2 của mã hàng hóa: đơn vị tồn *chai*, dòng *thùng* hệ số 40, dòng *hộp* nếu có. Thùng khai `must_be_whole` |
| Số chai = số thùng × số chai một thùng | `convert_qty` từ thùng sang chai theo tầng 2 |
| Lượng bán thành phẩm = số chai × dung tích × (1 + % hao hụt) | **Không phải quy đổi đơn vị**: đi qua định mức thành phẩm (dòng bán thành phẩm, lượng trên một chai) và hao hụt của định mức hoặc của đơn |
| Vật tư cộng 2 % hao hụt, thùng làm tròn lên | Hao hụt thuộc định mức; làm tròn lên áp cho đơn vị `must_be_whole` khi tính lượng cần |
| Quy cách ghi chữ *Chai · 40/thùng · 250 ml* | Dung tích là thuộc tính đo lường (mục 5a); số chai một thùng là hệ số tầng 2, không ghi lẫn vào tên |

Một mã hàng hóa có thể có nhiều định mức (mã định mức đuôi `_01`, `_02`); số chai một thùng hiện ghi trên từng định mức nên có
thể khác nhau giữa các định mức của cùng mã. Cần hỏi: số chai một thùng cố định theo mã hàng hóa, hay đổi theo định mức.

## 6. Luật cho chứng từ mới (Sản xuất, kho, bán)

Mỗi dòng chứng từ lưu **bốn số**: `unit_id` + `qty` (theo đơn vị giao dịch), `conversion_factor`, `stock_qty` = `qty ×
conversion_factor`. Sổ kho chỉ đọc `stock_qty`. Hệ số chép vào dòng lúc lập (bản chụp), sửa bảng quy đổi về sau không đổi
chứng từ cũ. Chứng từ thu mua đang chạy không sửa trong đợt này.

## 7. Cần chốt

1. Đơn vị gốc mỗi nhóm (máy dùng để lưu, người dùng không thấy): g, ml, mm, cái. Chủ dự án chốt 07/12/2026: người nhập tự chọn đơn vị theo dữ liệu phòng gửi.
2. Ai được khai quy đổi tầng 2 cho từng mã: người khai mã (đề xuất) hay chỉ QLSX? Ai ghi hệ số tầng 3: chờ câu 2.3, 2.4, 2.6, 2.10 vòng 2 (quy cách thùng của mã hàng hóa đã có từ tài liệu phòng, xem mục 5b). Đơn vị đếm tồn từng nhóm mã, số lẻ, tỷ trọng, đơn vị trong định mức, đơn vị thông số đo: chờ mục 2 vòng 2 ([`04-cau-hoi-vong-2.md`](../../san-xuat/chuc-nang/cau-hoi/04-cau-hoi-vong-2.md)).
3. Dọn ĐVT cho 94 % mã đang trống làm trước, cùng đợt với cột loại sản phẩm?
