# Phase 01: dữ liệu của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Dữ liệu mẫu: [`mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json).

Bản 0.3 làm gọn theo góp ý của chủ dự án: **bỏ bảng hồ sơ thành phẩm riêng** (các ô của thành phẩm nằm ngay trên bảng sản
phẩm); **chưa làm bộ tính chất theo phân loại**; **quy cách thùng là một số mặc định**, người dùng sửa số lượng trên từng
chứng từ; cụm tính chất chỉ còn ba bảng. Bản 0.4: **ruột là một dòng của định mức** và **nơi gia công nằm ở định mức và ở
tên pháp lý**, không phải cột của mã hàng. Phần bỏ lại đã có thiết kế ở tài liệu
[02](../../tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) và
[03](../../tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md), bật lên sau không phải đổi bảng đã làm (mục 9).

## Tổng quan: phần Sản phẩm gồm những bảng nào

**12 bảng, chia năm cụm: 4 bảng đã có (thêm cột) và 8 bảng mới.**

| Cụm | Bảng | Đã có hay mới | Một dòng là gì |
|---|---|---|---|
| **1. Mã** | `tab_product` | Đã có, thêm cột | Một mã: thành phẩm, vật tư, nguyên liệu. Thành phẩm dùng thêm ô thương hiệu, tên pháp lý và ba nhãn trạng thái |
| **2. Tính chất** | `tab_attribute` | Mới | Một tính chất (cổ chai, màu sắc, dài) |
| | `tab_attribute_option` | Mới | Một lựa chọn của tính chất kiểu chọn (cổ 45, màu trắng) |
| | `tab_attribute_value` | Mới | Một giá trị của một mã (mã CHT0151, cổ chai = 45) |
| **3. Nhà cung cấp** | `tab_supplier` | Đã có, thêm 2 cột | Một nhà cung cấp; có cờ là nơi gia công |
| | `tab_product_supplier_code` | Mới | Một cặp mã của mình với mã bên họ |
| **4. Định mức** | `tab_packaging_bom` | Đã có, thêm 1 cột | Định mức của một mã thành phẩm: quy cách thùng mặc định, nhà máy đóng hàng |
| | `tab_packaging_bom_part` | Đã có, thêm cột | Một dòng của định mức: ruột, chai, nắp, nhãn, thùng |
| **5. Pháp lý** | `tab_legal_name` | Mới | Một tên pháp lý |
| | `tab_legal_document` | Mới | Một giấy tờ có hạn |
| | `tab_legal_name_processor` | Mới | Một nơi gia công được phép sản xuất tên đó |
| | `tab_legal_name_brand` | Mới | Một thương hiệu được dùng tên đó |

Bảng dùng lại, không sửa: `tab_item_group` (phân loại), `tab_brand` (thương hiệu), `tab_unit` (đơn vị), `tab_company`.

```mermaid
erDiagram
    tab_product ||--o{ tab_attribute_value : "tính chất của mã"
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute ||--o{ tab_attribute_option : "lựa chọn"
    tab_product ||--o{ tab_product_supplier_code : "mã bên họ"
    tab_supplier ||--o{ tab_product_supplier_code : ""
    tab_supplier ||--o{ tab_packaging_bom : "nhà máy đóng hàng"
    tab_brand ||--o{ tab_product : "thương hiệu"
    tab_legal_name ||--o{ tab_product : "tên pháp lý"
    tab_product ||--o| tab_packaging_bom : "định mức (fg_code)"
    tab_packaging_bom ||--o{ tab_packaging_bom_part : "dòng vật tư"
    tab_product ||--o{ tab_packaging_bom_part : "vật tư (part_code)"
    tab_legal_name ||--o{ tab_legal_document : "giấy tờ"
    tab_legal_name ||--o{ tab_legal_name_processor : "nơi gia công được phép"
    tab_supplier ||--o{ tab_legal_name_processor : ""
    tab_legal_name ||--o{ tab_legal_name_brand : ""
    tab_brand ||--o{ tab_legal_name_brand : ""
```

**Tệp dữ liệu mẫu đi vào bảng nào.** Khóa trong JSON trùng tên cột:

| Khối trong JSON | Vào bảng | Khóa để nối | Ghi chú |
|---|---|---|---|
| `products` | `tab_product` | `code` | `brand`, `legal_name_code` đổi thành id |
| `attributes` | `tab_attribute`, `tab_attribute_option` | `code` | `options` tách thành các dòng lựa chọn |
| `attribute_values` | `tab_attribute_value` | `product_code` + mã tính chất | Số lưu theo đơn vị cố định của tính chất |
| `supplier_codes` | `tab_product_supplier_code` | `product_code` + `supplier_code` | |
| `packaging_boms` | `tab_packaging_bom`, `tab_packaging_bom_part` | `fg_code`; `part_code` | Dòng đầu của `parts` là **ruột**; `packing_processor_code` là nhà máy đóng hàng |
| `legal_names` | `tab_legal_name`, `tab_legal_document`, `tab_legal_name_processor`, `tab_legal_name_brand` | `code` | `documents`, `processors`, `brands` là ba bảng con |
| `processors` | `tab_supplier` | `code` | Chỉ bật cờ, không tạo trùng nhà cung cấp đã có |
| `production_card_example` | Không lưu | | Kết quả của đường tra cứu thẻ sản phẩm, ghép từ các bảng trên |
| `column_mapping` | Không lưu | | Hướng dẫn cho script nạp: cột nào của sheet vào cột nào |

## Mục lục

1. [Bảng sửa](#1-bảng-sửa)
2. [Bảng mới](#2-bảng-mới)
3. [Bộ mã](#3-bộ-mã)
4. [Danh sách tính chất ban đầu](#4-danh-sách-tính-chất-ban-đầu)
5. [Quy cách thùng và số lượng trên chứng từ](#5-quy-cách-thùng-và-số-lượng-trên-chứng-từ)
6. [Ánh xạ từ sheet](#6-ánh-xạ-từ-sheet)
7. [Cách nạp](#7-cách-nạp)
8. [Đường API và luật kiểm](#8-đường-api-và-luật-kiểm)
9. [Để sau, bật lên không đổi bảng đã làm](#9-để-sau-bật-lên-không-đổi-bảng-đã-làm)

## 1. Bảng sửa

Quy ước theo luật repo: khóa chính `id` BIGINT, loại và trạng thái là `SMALLINT` + `IntEnum`, nối bằng `product_code`, đổi
bảng bằng migration. Không bỏ cột nào đang có.

### 1.1 `tab_product`: thêm cột

Một bảng cho mọi mã. Cột **dùng chung**:

| Cột | Kiểu | Ghi chú |
|---|---|---|
| item_role | SMALLINT, mặc định 0, chỉ mục cùng `is_active` | `ItemRole`: thành phẩm, vật tư bao bì, nguyên liệu, bán thành phẩm. Migration điền sẵn theo phân loại; chưa đoán được giữ 0 |

Cột **chỉ thành phẩm dùng** (mã khác để trống):

| Cột | Kiểu | Ghi chú |
|---|---|---|
| brand_id | BIGINT, chỉ mục, mặc định 0 | Trỏ `tab_brand` |
| legal_name_id | BIGINT, chỉ mục, mặc định 0 | Trỏ `tab_legal_name`; 0 là chưa gắn. Cột chữ `legal_name` đã có giữ lại làm tên gõ trên sheet để đối chiếu |
| biz_status | SMALLINT | `FgBizStatus` |
| label_status | SMALLINT | `FgLabelStatus` |
| legal_status | SMALLINT | `FgLegalStatus`; tự tính khi đã gắn tên pháp lý có giấy tờ, còn lại người phụ trách tự chuyển |
| status_note | VARCHAR(500) | Ghi chú của lần đổi trạng thái gần nhất |
| design_note | VARCHAR(500) | Lưu ý sản phẩm |
| artwork_url | VARCHAR(500) | Đường dẫn hình vật tư bao bì |

**Không đặt trên mã hàng**, vì không phải thông tin của riêng mã:

| Thông tin | Vì sao không phải cột của mã | Đặt ở đâu |
|---|---|---|
| Lượng ruột, dòng công thức, chung ruột | Ruột là một thứ cấu thành như chai, nắp: *một chai cần bao nhiêu ruột* | Dòng **ruột** của định mức (mục 1.3) |
| Nơi gia công | Một mã có thể làm ở nhiều nơi | *Nhà máy đóng hàng* của định mức (mục 1.2); danh sách được phép ở tên pháp lý (mục 2.7); nơi làm thật chọn trên từng yêu cầu sản xuất |
| Công ty nhận hóa đơn đầu vào | Phụ thuộc luồng hóa đơn của từng đơn | Phần Pháp lý, chốt trên yêu cầu sản xuất |
| Quy cách (1L, 500ml) | Đã có sẵn | Cột chữ `specs` đang có |

- Mã thành phẩm (mã HH) trở thành **dòng thật** của `tab_product` với `item_role = 4`. Hiện mã HH mới chỉ là chuỗi ở cột
  `hh_code` và ở `tab_packaging_bom.fg_code`; hai chỗ đó giữ nguyên và từ nay trỏ được tới một dòng sản phẩm.
- Đơn vị của mã vẫn là cột chữ `unit` đang có (Chai, Cái, Kg).
- Hợp đồng dữ liệu trả về cho Thu mua chỉ **thêm trường**, không đổi trường cũ; ô chọn mã trên yêu cầu mua hàng lọc bỏ mã
  thành phẩm.
- Nhật ký đổi trạng thái ghi vào bảng nhật ký thao tác chung (`core/audit.py`).

### 1.2 `tab_packaging_bom`: thêm một cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| packing_processor_id | BIGINT, mặc định 0 | Nhà máy đóng hàng, trỏ `tab_supplier` có `is_processor` |

`carton_qty` đã có: **quy cách thùng mặc định** của mã hàng (mục 5). Nhà máy đóng hàng là **nơi gia công gợi ý** khi lập yêu
cầu sản xuất; người lập chọn lại được trong danh sách nơi được phép của tên pháp lý.

### 1.3 `tab_packaging_bom_part`: thêm cột, nới một ràng buộc

| Cột | Kiểu | Ghi chú |
|---|---|---|
| qty_per_fg | DECIMAL(18,6), mặc định 1 | Số lượng trên một thành phẩm. Thùng và nhãn dán thùng mặc định bằng 1 chia quy cách thùng |
| line_no | SMALLINT, mặc định 1 | Thứ tự dòng trong cùng một loại |
| unit | VARCHAR(10) | Đơn vị của số lượng: cái với bao bì; l, ml, kg, g với ruột |
| note | VARCHAR(255) | Ghi chú dòng. Với ruột: dạng, màu, dòng công thức gửi nơi gia công (*Nước vàng - Dòng V1*) |
| ref_fg_code | VARCHAR(50), chỉ mục | Chỉ dòng ruột: mã hàng có **cùng ruột** (chung ruột), dùng khi ruột chưa có mã riêng |

- `PackagingRole` thêm `BOX = 6` (hộp), `OTHER = 7` (vật tư khác) và `FILL = 8` (**ruột**).
- **Dòng ruột:** mỗi định mức một dòng; `qty_per_fg` là lượng ruột cho một thành phẩm (1 l, 500 ml, 80 g), lấy theo quy cách
  sản phẩm; `part_code` là mã bán thành phẩm, **để trống được** khi ruột chưa khai mã (phần lớn ruột do nơi gia công lo).
  Hai mã hàng chung ruột khi cùng `part_code`, hoặc khi mã này ghi `ref_fg_code` trỏ mã kia.
- Ràng buộc duy nhất đổi từ `(bom_id, part_type)` thành `(bom_id, part_type, line_no)`, vì *vật tư khác* có tới ba dòng.
  Mã nguồn đã ghi sẵn hướng nới này. Giá nguyên vật liệu đang chạy đọc bảng này nên phải chạy lại bài kiểm của cụm đó.

### 1.4 `tab_supplier`: thêm hai cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| is_processor | BOOL, mặc định sai | Là nơi gia công |
| is_internal | BOOL, mặc định sai | Nhà máy riêng của DEGO |

`code` của nhà cung cấp vốn là tên viết tắt, khớp cột *TÊN VIẾT TẮT* của sheet DM NSX.

## 2. Bảng mới

### 2.1 `tab_attribute`: danh sách tính chất

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50), unique | `co_chai`, `dung_tich`, `mau_sac` |
| name | VARCHAR(100) | Tên hiện trên màn: Cổ chai, Dung tích, Màu sắc |
| data_type | SMALLINT | `AttributeDataType`: 1 chữ · 2 số · 3 chọn · 4 có / không |
| unit_label | VARCHAR(10) | Đơn vị **cố định** hiện sau ô số: ml, g, cm. Trống với kiểu khác |
| suggest_for | VARCHAR(255) | Phân loại hay dùng tính chất này (Chai, Nắp, Thùng). Chỉ để màn **gợi ý sẵn ô** khi tạo mã; không ràng buộc |
| sort_order | INT | Thứ tự hiện trên màn |
| is_active | BOOL | Ngưng dùng thay cho xóa |

### 2.2 `tab_attribute_option`: lựa chọn của tính chất kiểu chọn

`attribute_id`, `code` (cố định), `label` (sửa được), `sort_order`, `is_active`. Unique `(attribute_id, code)`.

### 2.3 `tab_attribute_value`: giá trị tính chất của từng mã

| Cột | Kiểu | Ghi chú |
|---|---|---|
| source_type | SMALLINT, mặc định 1 | 1 là sản phẩm. Để sẵn cho đối tượng khác sau này (nhà cung cấp, thương hiệu) |
| source_id | BIGINT | id của mã |
| attribute_id | BIGINT | |
| value_text | VARCHAR(500) | Kiểu chữ |
| value_num | DECIMAL(18,4) | Kiểu số, theo đơn vị cố định của tính chất; kiểu có / không ghi 0 hoặc 1 |
| value_option_id | BIGINT, mặc định 0 | Kiểu chọn |

Unique `(source_type, source_id, attribute_id)`. Chỉ mục `(attribute_id, value_num)` và `(attribute_id, value_option_id)` để
lọc danh sách. Mọi nơi ghi đi qua một service `set_attribute_values`.

Một mã mang tính chất nào là tùy mã: có dòng giá trị thì có ô. Không có bảng *bộ theo phân loại*.

### 2.4 `tab_product_supplier_code`: mã theo nhà cung cấp, nơi gia công

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT, chỉ mục | |
| supplier_id | BIGINT | Nhà cung cấp vật tư hoặc nơi gia công |
| supplier_item_code | VARCHAR(100) | Mã bên họ |
| supplier_item_name | VARCHAR(255) | Tên bên họ, tên trên hóa đơn của họ |
| supplier_unit | VARCHAR(25) | Đơn vị bên họ |
| conversion_factor | DECIMAL(18,6), mặc định 1 | 1 đơn vị bên họ bằng bao nhiêu đơn vị của mình |
| is_default | BOOL | |
| status | SMALLINT | `SupplierCodeStatus`: 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| note | VARCHAR(500) | |

Unique `(supplier_id, supplier_item_code, product_id)`; chỉ mục `(supplier_id, supplier_item_code)` để tra ngược. Dùng ở ba
chỗ: đọc báo giá và hóa đơn của nhà cung cấp; in đơn gửi nơi gia công theo mã của họ; đổi bảng tồn nơi gia công gửi về mã
của mình khi đối chiếu.

### 2.5 `tab_legal_name`: tên pháp lý

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50), unique | Sinh từ tên: chữ hoa, bỏ dấu, nối gạch |
| name | VARCHAR(255), unique | |
| category | VARCHAR(50) | Thuốc BVTV, Phân bón, Chế phẩm |
| active_ingredient | VARCHAR(500) | Công thức pháp lý (hoạt chất, hàm lượng) |
| biz_status | SMALLINT | `LegalBizStatus` |
| ownership_type | SMALLINT | `LegalOwnership` |
| supply_mode | SMALLINT | `LegalSupplyMode` |
| document_url | VARCHAR(500) | Đường dẫn thư mục hồ sơ |
| note | VARCHAR(500) | |
| is_active | BOOL | |

### 2.6 `tab_legal_document`: giấy tờ của tên pháp lý

| Cột | Kiểu | Ghi chú |
|---|---|---|
| legal_name_id | BIGINT, chỉ mục | |
| doc_type | SMALLINT | `LegalDocType` |
| doc_no | VARCHAR(100) | |
| valid_from, valid_to | DATE NULL | Chỉ mục `valid_to` để quét cảnh báo |
| holder_name | VARCHAR(255) | Đơn vị đứng tên |
| counterparty_name | VARCHAR(255) | Bên còn lại (ủy quyền, hợp đồng) |
| note | VARCHAR(500) | |

Cảnh báo hạn **không lưu**, tính lúc đọc: *Còn hạn* khi còn trên 180 ngày, *Sắp hết hạn* khi còn từ 0 đến 180 ngày, *Hết
hạn* khi đã qua, *Chưa có* khi thiếu ngày. Ngưỡng 180 ngày theo ghi chú trên sheet, để ở cấu hình.

### 2.7 `tab_legal_name_processor`: nơi gia công được phép

`legal_name_id`, `supplier_id`, `relation_type` (`LegalRelation`), `invoice_flow` VARCHAR(255) (luồng hóa đơn), `note`.
Unique `(legal_name_id, supplier_id)`.

### 2.8 `tab_legal_name_brand`: thương hiệu được dùng

`legal_name_id`, `brand_id`. Unique cặp này.

## 3. Bộ mã

Khai ở `backend/app/core/status_catalog.py` + `code_sets.py`, sinh bản TypeScript bằng `gen_status_ts.py`. Nhãn tiếng Việt
là đề xuất, chờ Thiết kế và Pháp lý chốt.

| Bộ mã | Giá trị |
|---|---|
| `ItemRole` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `FgBizStatus` | 1 đang kinh doanh · 2 tạm ngưng · 3 ngưng kinh doanh |
| `FgLabelStatus` | 0 chưa có nhãn · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 nơi gia công đã duyệt · 4 cần in lại |
| `FgLegalStatus` | 0 chưa kiểm · 1 thiếu giấy tờ · 2 đủ pháp lý · 3 sắp hết hạn · 4 hết hạn |
| `AttributeDataType` | 1 chữ · 2 số · 3 chọn · 4 có / không |
| `SupplierCodeStatus` | 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| `LegalBizStatus` | 1 đang kinh doanh · 2 tạm ngưng · 3 ngưng |
| `LegalOwnership` | 0 chưa ghi · 1 sở hữu · 2 thuê tên độc quyền · 3 thuê tên đại trà · 4 độc quyền phân phối |
| `LegalSupplyMode` | 0 chưa ghi · 1 tự cấu thành · 2 mua thành phẩm |
| `LegalDocType` | 1 ủy quyền · 2 giấy đăng ký, lưu hành · 3 chứng nhận hợp quy · 4 công bố hợp quy · 5 thông báo tiếp nhận hợp quy · 6 hợp đồng nội bộ |
| `LegalRelation` | 1 sở hữu · 2 thuê tên · 3 độc quyền phân phối · 4 phân phối |
| `PackagingRole` (thêm) | 6 hộp · 7 vật tư khác · 8 ruột |

## 4. Danh sách tính chất ban đầu

Nạp bằng script (không để trong seed); người quản trị thêm dòng khi cần tính chất mới, không phải sửa phần mềm. Trên màn,
mỗi tính chất là **một ô bình thường** của mã; người dùng không thấy chữ *thuộc tính*.

| Tính chất | Kiểu | Đơn vị | Hay dùng cho |
|---|---|---|---|
| Chất liệu | Chọn | | Chai, nắp, nhãn |
| Hình dạng | Chọn | | Chai |
| Cổ chai | Chọn | | Chai, nắp, thùng |
| Dung tích | Số | ml | Chai, thùng |
| Trọng lượng | Số | g | Chai |
| Màu sắc | Chọn | | Chai, nắp, thùng |
| Có ganty | Có / không | | Chai, nắp |
| Dài, Rộng | Số | cm | Nhãn, thùng |
| Cao | Số | cm | Thùng |
| Mép dán | Số | cm | Nhãn |
| Số chai một thùng | Số | | Thùng |
| Dạng ruột | Chọn | | Thành phẩm |
| Màu ruột | Chọn | | Thành phẩm |

*Cổ chai* và *Dung tích* dùng chung cho chai, nắp, thùng nên so được với nhau. **Kiểm ghép trên định mức** tính từ đó, lệch
thì cảnh báo, không chặn:

| Kiểm | Điều kiện đạt |
|---|---|
| Chai với nắp | Cùng cổ chai |
| Chai với thùng | Dung tích của thùng trùng dung tích chai; số chai một thùng bằng quy cách thùng của mã hàng |

## 5. Quy cách thùng và số lượng trên chứng từ

Quy cách thùng và hệ số quy đổi thùng là **một thứ**: một thùng chứa bao nhiêu đơn vị.

1. Mỗi mã hàng có **một** quy cách thùng mặc định: `tab_packaging_bom.carton_qty` (đã có).
2. Trên chứng từ (yêu cầu sản xuất, phiếu kho), phần mềm **điền sẵn** quy cách mặc định; người dùng **sửa được** quy cách của
   lần đó (thùng 24, thùng 40) và tự nhập số thùng, số lẻ.
3. Dòng chứng từ lưu ba số người dùng nhập (số thùng, quy cách lần này, số lẻ) và **tổng theo đơn vị của mã**
   (= số thùng × quy cách + số lẻ). Kho và các phép tính chỉ dùng tổng.
4. Không có bảng quy đổi nhiều đơn vị ở giai đoạn này.

## 6. Ánh xạ từ sheet

Bảng đầy đủ từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu. Tóm tắt:

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.800 | `tab_product` (thành phẩm), tính chất ruột | Mã HH |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư bao bì), tính chất tách từ tên | Mã VTBB |
| Quản lý nhãn mác › DM CHAI, DM THÙNG, DM TÚINHÃN | chưa đếm | Tính chất của chai, nắp, thùng, nhãn | Mã VTBB |
| Quản lý nhãn mác › Bang chi tiet dinh muc | khoảng 4.600 | `tab_packaging_bom`, `tab_packaging_bom_part` | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | khoảng 370 | `tab_legal_name` và ba bảng con | Tên pháp lý |
| Dữ liệu đầu vào sản xuất › Data đồng bộ NCC GC; DM VTBB cột NCC VTBB | chưa đọc | `tab_product_supplier_code` | Mã của mình, mã bên họ |

Cột **bỏ** và lý do: cột tồn đầu kỳ, phát sinh, tồn cuối của DANH SÁCH TỔNG (số cũ, tồn thuộc phần Kho); bảy cột vật tư
cuối sheet đó (trùng sheet định mức); các cột tên vật tư ở sheet định mức (đã có mã); cột chất liệu bao bì, chất liệu nhãn,
loại thùng của mã hàng (đọc từ tính chất của vật tư). Cột **chưa ánh xạ**: *Đại diện pháp lý / hóa đơn*, chờ phần Pháp lý.

Ba sheet DM CHAI, DM THÙNG, DM TÚINHÃN và sheet *Data đồng bộ NCC GC* phải được ghi vào bản đồ tệp trước khi viết script.

## 7. Cách nạp

Script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số, chạy được nhiều lần.

1. **Thứ tự:** danh sách tính chất → nơi gia công → vật tư bao bì → tên pháp lý → thành phẩm → định mức → giá trị tính chất →
   mã theo nhà cung cấp.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. **Mã đã có thì cập nhật, chưa có thì tạo.** Không đổi, không tái dùng `product_code`.
4. **Không đè dữ liệu người dùng đã sửa trên ERP:** cột có nhật ký sửa tay sau lần nạp trước thì giữ, ghi vào báo cáo.
5. **Tách tính chất từ tên vật tư:** ưu tiên cột có sẵn ở DM CHAI, DM THÙNG, DM TÚINHÃN; thiếu thì dùng mẫu chữ trên tên
   (*cổ 45*, *1 lít*, *500ml*, *(110g)*, *45.5x35.5x27cm*, tên màu, *PET / HDPE*, *không ganty*). Giá trị tách **chắc** thì
   ghi thẳng; giá trị **không chắc** hoặc nằm ngoài danh sách lựa chọn thì không ghi, đưa vào báo cáo để Thiết kế soát. Việc
   soát làm trên báo cáo, không đưa dấu *chờ soát* lên màn.
6. **Báo cáo lệch** xuất ra tệp ngoài repo, gồm:
   - mã HH ở sheet định mức không có ở danh sách tổng và ngược lại;
   - mã vật tư ở định mức không có trong danh mục vật tư (ô báo `#N/A` trên sheet);
   - tên pháp lý ở danh sách tổng không khớp tên nào ở sheet pháp lý;
   - nơi gia công viết tắt không có trong danh mục;
   - hai sheet ghi khác nhau về cùng một mã (quy cách thùng, loại thùng);
   - định mức có chai và nắp lệch cổ, thùng lệch số chai;
   - tính chất tách không chắc.
7. **Tên mã gia công cho khách** chứa tên khách: nạp vào dữ liệu thật như trên sheet, nhưng không đưa vào tài liệu, bản phác,
   dữ liệu mẫu.
8. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 8. Đường API và luật kiểm

Thêm vào nhóm `product` và nhóm mới `legal-name`; mô tả tiếng Việt ở docstring, bảng `api.md` dựng lại bằng máy.

| Phương thức, đường | Mục đích | Quyền |
|---|---|---|
| `GET /api/products?item_role=&item_group=&attr[...]=` | Danh sách mã lọc theo loại mã, phân loại, tính chất | `product.read` |
| `GET, PATCH /api/products/{id}` (đã có) | Thêm các ô của thành phẩm và khối tính chất vào dữ liệu đọc, ghi | `product.read`, `product.write` |
| `POST /api/products/{id}/status` | Đổi một trong ba nhãn trạng thái kèm ghi chú | `product.write` |
| `GET /api/products/{code}/production-card` | Thẻ sản phẩm cho yêu cầu sản xuất | `product.read` |
| `GET /api/products/{code}/fill-group` | Các mã hàng chung ruột | `product.read` |
| `GET /api/products/{id}/substitutes` | Vật tư cùng phân loại khớp các tính chất chính | `product.read` |
| `GET, POST, PATCH /api/products/{id}/supplier-codes` | Mã theo nhà cung cấp của một mã | `product.read`, `product.write` |
| `GET /api/supplier-codes/lookup?supplier_id=&code=` | Tra ngược từ mã bên nhà cung cấp | `product.read` |
| `GET, POST, PATCH /api/attributes` | Danh sách tính chất và lựa chọn (người quản trị) | `product.read`, `setting.write` |
| `GET, POST, PATCH /api/legal-names` | Tên pháp lý kèm giấy tờ, nơi gia công, thương hiệu | `legal_name.read`, `legal_name.write` |
| `GET /api/legal-names/expiring?days=180` | Giấy tờ sắp hết hạn | `legal_name.read` |

`legal_name` là entity quyền mới: khai đủ các sổ đăng ký theo skill *them-entity-moi*. Định mức bao bì dùng tiếp các đường
sẵn có của cụm Giá nguyên vật liệu, thêm trường mới và kết quả kiểm ghép.

**Luật kiểm khi ghi:**

1. Các ô của thành phẩm chỉ ghi được trên mã `item_role = 4`. Dòng bao bì của định mức chỉ nhận mã vật tư bao bì; dòng
   ruột nhận mã bán thành phẩm hoặc để trống.
2. `ref_fg_code` của dòng ruột phải là mã thành phẩm khác chính nó và không tạo vòng.
3. `packing_processor_id` phải là nhà cung cấp có `is_processor`.
4. Đã gắn tên pháp lý thì nhà máy đóng hàng nên thuộc danh sách được phép; lệch thì **cảnh báo**, không chặn.
5. `qty_per_fg` lớn hơn 0; dòng thùng và nhãn dán thùng tự đề xuất 1 chia quy cách thùng.
6. Đổi trạng thái bắt buộc có ghi chú khi chuyển sang giá trị xấu hơn.
7. Giá trị tính chất đúng kiểu; kiểu chọn chỉ nhận lựa chọn đang dùng; tính chất và lựa chọn đang có giá trị chỉ ngưng
   dùng, không xóa.
8. Cặp mã nhà cung cấp ở trạng thái *chờ duyệt* chưa được dùng để tự đổi mã khi nạp tệp của họ.
9. Cột `String(n)` nhận từ người dùng có `max_length` ở schema.

## 9. Để sau, bật lên không đổi bảng đã làm

| Phần để sau | Khi nào cần | Cách bật |
|---|---|---|
| Bộ tính chất theo phân loại (mẫu), nhóm tính chất | Khi muốn bắt buộc nhập đủ ô theo phân loại | Thêm bảng mẫu; `suggest_for` chuyển thành dòng của mẫu |
| Chọn đơn vị trên ô số, dung tích dạng khoảng | Khi dữ liệu nhập lẫn nhiều đơn vị | Thêm cột đơn vị vào bảng giá trị; số đang lưu giữ nguyên |
| Quy đổi nhiều đơn vị theo mã (can, cuộn, kg) | Khi làm kho nguyên liệu | Thêm bảng quy đổi; quy cách thùng thành một dòng của bảng đó |
| Biến thể (gom nhiều mã dưới một mã cha) | Khi cần gom mã chung ruột | Thêm cột loại và mã cha vào bảng sản phẩm |
| Tính chất cho nhà cung cấp, thương hiệu | Khi làm hồ sơ nơi gia công | Dùng `source_type` khác 1, không thêm bảng |
| Tách hồ sơ thành phẩm ra bảng riêng | Chỉ khi bảng sản phẩm quá rộng | Chuyển cột, không đổi mã |
