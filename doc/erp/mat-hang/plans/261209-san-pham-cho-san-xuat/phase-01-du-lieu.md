# Phase 01: dữ liệu của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Dữ liệu mẫu: [`mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json).
Bản 0.2 thêm thuộc tính, đơn vị và quy đổi, mã theo nhà cung cấp. Ba phần này **đã có thiết kế cột** ở tài liệu
[02](../../tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) và
[03](../../tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md); tệp này chỉ ghi **làm bảng nào ở giai đoạn này** và phần
riêng của Sản xuất, không chép lại cột. Làm xong thì phần còn giá trị rút về `doc/erp/mat-hang/tai-lieu-ky-thuat/`.

## Tổng quan: phần Sản phẩm gồm những bảng nào

**23 bảng, chia sáu cụm: 7 bảng đã có (6 bảng thêm cột, 1 bảng giữ nguyên) và 16 bảng mới.** Mỗi cụm đứng riêng được, nên sau này nâng cấp một cụm
(thêm biến thể, thêm phiên bản định mức, thêm loại giấy tờ) không phải sửa cụm khác.

| Cụm | Bảng | Đã có hay mới | Một dòng là gì |
|---|---|---|---|
| **1. Mã** | `tab_product` | Đã có, thêm cột | Một mã: thành phẩm, vật tư, nguyên liệu |
| | `tab_item_group` | Đã có, thêm 1 cột | Một phân loại (Chai, Nhãn, Thuốc trừ bệnh) |
| | `tab_brand` | Đã có, không sửa | Một thương hiệu |
| **2. Đơn vị** | `tab_unit` | Đã có, thêm cột | Một đơn vị (chai, thùng, ml, kg) |
| | `tab_product_unit` | Mới | Một quy đổi của một mã (1 thùng = 20 chai) |
| **3. Thuộc tính** | `tab_attribute_group` | Mới | Một nhóm để gom ô trên màn (Bao bì, Kích thước, Ruột) |
| | `tab_attribute` | Mới | Một thuộc tính (cổ chai, màu, dài) |
| | `tab_attribute_option` | Mới | Một lựa chọn của thuộc tính kiểu chọn (cổ 45, màu trắng) |
| | `tab_attribute_scope` | Mới | Thuộc tính dùng được cho loại đối tượng nào |
| | `tab_attribute_template`, `tab_attribute_template_item` | Mới | Bộ thuộc tính dựng sẵn của một phân loại và từng dòng của bộ |
| | `tab_product_attribute_set` | Mới | Thuộc tính mà một mã đang mang |
| | `tab_attribute_value`, `tab_attribute_value_log` | Mới | Một giá trị (mã CHT0151, cổ chai = 45) và lịch sử đổi |
| **4. Nhà cung cấp** | `tab_supplier` | Đã có, thêm 2 cột | Một nhà cung cấp; có cờ là nơi gia công |
| | `tab_product_supplier_code` | Mới | Một cặp mã của mình với mã bên họ |
| **5. Thành phẩm và định mức** | `tab_product_fg` | Mới | Hồ sơ của một mã thành phẩm |
| | `tab_packaging_bom` | Đã có, thêm 1 cột | Định mức bao bì của một mã thành phẩm |
| | `tab_packaging_bom_part` | Đã có, thêm 2 cột | Một dòng vật tư của định mức |
| **6. Pháp lý** | `tab_legal_name` | Mới | Một tên pháp lý |
| | `tab_legal_document` | Mới | Một giấy tờ có hạn |
| | `tab_legal_name_processor` | Mới | Một nơi gia công được phép sản xuất tên đó |
| | `tab_legal_name_brand` | Mới | Một thương hiệu được dùng tên đó |

```mermaid
erDiagram
    tab_item_group ||--o{ tab_product : "phân loại"
    tab_unit ||--o{ tab_product : "đơn vị tồn"
    tab_product ||--o{ tab_product_unit : "quy đổi"
    tab_unit ||--o{ tab_product_unit : ""
    tab_product ||--o{ tab_attribute_value : "giá trị thuộc tính"
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute ||--o{ tab_attribute_option : "lựa chọn"
    tab_item_group }o--o| tab_attribute_template : "bộ mặc định"
    tab_attribute_template ||--o{ tab_attribute_template_item : "gồm"
    tab_product ||--o{ tab_product_supplier_code : "mã bên họ"
    tab_supplier ||--o{ tab_product_supplier_code : ""
    tab_product ||--o| tab_product_fg : "hồ sơ thành phẩm"
    tab_brand ||--o{ tab_product_fg : ""
    tab_supplier ||--o{ tab_product_fg : "nơi gia công mặc định"
    tab_legal_name ||--o{ tab_product_fg : "tên pháp lý"
    tab_product ||--o| tab_packaging_bom : "định mức (fg_code)"
    tab_packaging_bom ||--o{ tab_packaging_bom_part : "dòng vật tư"
    tab_product ||--o{ tab_packaging_bom_part : "vật tư (part_code)"
    tab_legal_name ||--o{ tab_legal_document : "giấy tờ"
    tab_legal_name ||--o{ tab_legal_name_processor : "nơi gia công được phép"
    tab_supplier ||--o{ tab_legal_name_processor : ""
    tab_legal_name ||--o{ tab_legal_name_brand : ""
    tab_brand ||--o{ tab_legal_name_brand : ""
```

**Tệp dữ liệu mẫu đi vào bảng nào.** Mỗi khối của
[`mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json) ứng với một hoặc vài bảng; khóa trong JSON trùng tên
cột:

| Khối trong JSON | Vào bảng | Khóa để nối | Ghi chú |
|---|---|---|---|
| `products` | `tab_product` | `code` | `stock_unit` đổi thành `stock_unit_id`, `item_group` thành `item_group_id` |
| `finished_goods` | `tab_product_fg` | `product_code` | `brand`, `legal_name_code`, `default_processor_code` đổi thành id |
| `units` | `tab_unit` | `code` | |
| `product_units` | `tab_product_unit` | `product_code` + `unit` | Dòng *thùng* là nguồn của quy cách thùng |
| `attributes` | `tab_attribute`, `tab_attribute_group`, `tab_attribute_option`, `tab_attribute_scope` | `code` | `options` tách thành các dòng lựa chọn |
| `attribute_templates` | `tab_attribute_template`, `tab_attribute_template_item`, cột `default_template_id` của `tab_item_group` | `code` | |
| `attribute_values` | `tab_attribute_value`, `tab_product_attribute_set` | `product_code` + mã thuộc tính | Số đổi về đơn vị gốc; `unit` giữ lại để hiện đúng như đã nhập |
| `supplier_codes` | `tab_product_supplier_code` | `product_code` + `supplier_code` | |
| `packaging_boms` | `tab_packaging_bom`, `tab_packaging_bom_part` | `fg_code`; `part_code` | |
| `legal_names` | `tab_legal_name`, `tab_legal_document`, `tab_legal_name_processor`, `tab_legal_name_brand` | `code` | `documents`, `processors`, `brands` là ba bảng con |
| `processors` | `tab_supplier` | `code` | Chỉ bật cờ, không tạo trùng nhà cung cấp đã có |
| `production_card_example` | Không lưu | | Kết quả của đường tra cứu thẻ sản phẩm, ghép từ các bảng trên |
| `column_mapping` | Không lưu | | Hướng dẫn cho script nạp: cột nào của sheet vào cột nào |

**Vì sao dễ nâng cấp:**

1. Thêm một tính chất mới là thêm **dòng** ở cụm 3, không thêm cột, không sửa phần mềm.
2. Thêm một loại đối tượng mang thuộc tính (thương hiệu, nhà cung cấp) là thêm một giá trị `source_type`, dùng lại nguyên cụm 3.
3. Biến thể để sẵn cột (`product_kind`, `parent_id`); bật lên không đổi mã, tồn, chứng từ cũ.
4. Mọi bảng nối nhau bằng `product_code` hoặc id; bảy bảng chứng từ đang chạy của Thu mua không phải sửa.
5. Định mức, pháp lý, đơn vị nằm ở cụm riêng: thêm phiên bản định mức hay loại giấy tờ mới chỉ đụng cụm đó.

## Mục lục

1. [Bảng sửa](#1-bảng-sửa)
2. [Bảng mới](#2-bảng-mới)
3. [Bộ mã](#3-bộ-mã)
4. [Bộ thuộc tính theo phân loại](#4-bộ-thuộc-tính-theo-phân-loại)
5. [Ánh xạ từ sheet](#5-ánh-xạ-từ-sheet)
6. [Cách nạp](#6-cách-nạp)
7. [Đường API](#7-đường-api)
8. [Luật kiểm khi ghi](#8-luật-kiểm-khi-ghi)

## 1. Bảng sửa

Quy ước theo luật repo: khóa chính `id` BIGINT, loại và trạng thái là `SMALLINT` + `IntEnum`, nối bằng `product_code`, đổi
bảng bằng migration. Không bỏ cột nào đang có.

### 1.1 `tab_product`: thêm cột

| Cột | Kiểu | Ghi chú | Nguồn thiết kế |
|---|---|---|---|
| item_role | SMALLINT, mặc định 0, chỉ mục cùng `is_active` | `ItemRole`: loại mã. Migration điền sẵn theo phân loại; mã chưa đoán được giữ 0 | Tệp này |
| item_group_id | BIGINT, chỉ mục | Phân loại theo id; quyết định bộ thuộc tính | Tài liệu 02 mục 4.2 |
| stock_unit_id | BIGINT, mặc định 0 | Đơn vị tồn; cột chữ `unit` giữ và đồng bộ khi lưu | Tài liệu 03 mục 3 |
| product_kind, parent_id, variant_key | SMALLINT, BIGINT, VARCHAR | Để sẵn cho biến thể; mọi mã hiện là sản phẩm đơn | Tài liệu 02 mục 4.2 |
| search_text, replaced_by_code | VARCHAR | Ô tìm nhanh; mã thay thế khi ngưng | Kế hoạch đợt nền sản phẩm P1 |

Mã thành phẩm (mã HH) trở thành **dòng thật** của `tab_product` với `item_role = 4`. Hiện mã HH mới chỉ là chuỗi ở cột
`hh_code` và ở `tab_packaging_bom.fg_code`; hai chỗ đó giữ nguyên và từ nay trỏ được tới một dòng sản phẩm.

`item_role` (thành phẩm hay vật tư) và `product_kind` (đơn hay có biến thể) là **hai trục khác nhau**, không gộp.

### 1.2 `tab_unit`: thêm cột

`category`, `symbol`, `factor_to_base`, `is_base`, `must_be_whole` theo tài liệu 03 mục 2. Đơn vị vật lý (ml, l, g, kg, mm, cm)
đổi nhau theo hệ số chung; đơn vị đóng gói (chai, thùng, cuộn, can) không có hệ số chung, khai theo từng mã ở bảng 2.7.

### 1.3 `tab_packaging_bom`: thêm một cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| packing_processor_id | BIGINT, mặc định 0 | Nhà máy đóng hàng, trỏ `tab_supplier` có `is_processor` |

`carton_qty` (quy cách thùng) giữ để cụm Giá nguyên vật liệu đang chạy không đổi, nhưng **nguồn** từ nay là dòng quy đổi
*thùng* của mã ở bảng 2.7; lưu quy đổi thì chép sang `carton_qty`.

### 1.4 `tab_packaging_bom_part`: thêm hai cột, nới một ràng buộc

| Cột | Kiểu | Ghi chú |
|---|---|---|
| qty_per_fg | DECIMAL(18,6), mặc định 1 | Số lượng trên một thành phẩm. Thùng và nhãn dán thùng mặc định bằng 1 chia quy cách thùng |
| line_no | SMALLINT, mặc định 1 | Thứ tự dòng trong cùng một loại |

- `PackagingRole` thêm `BOX = 6` (hộp) và `OTHER = 7` (vật tư khác).
- Ràng buộc duy nhất đổi từ `(bom_id, part_type)` thành `(bom_id, part_type, line_no)`, vì *vật tư khác* có tới ba dòng.
  Mã nguồn đã ghi sẵn hướng nới này. Giá nguyên vật liệu đang chạy đọc bảng này nên phải chạy lại bài kiểm của cụm đó.

### 1.5 `tab_supplier`: thêm hai cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| is_processor | BOOL, mặc định sai | Là nơi gia công |
| is_internal | BOOL, mặc định sai | Nhà máy riêng của DEGO |

`code` của nhà cung cấp vốn là tên viết tắt, khớp cột *TÊN VIẾT TẮT* của sheet DM NSX.

### 1.6 `tab_item_group`: thêm một cột

`default_template_id`: bộ thuộc tính mặc định của phân loại (tài liệu 02 mục 4.7).

## 2. Bảng mới

### 2.1 `tab_product_fg`: hồ sơ thành phẩm

Một dòng cho mỗi mã có `item_role = 4`. Có AuditMixin. Chỉ giữ **cột dùng để tính hoặc để nối**; phần mô tả (dạng và màu
ruột) là thuộc tính; chất liệu bao bì, chất liệu nhãn, loại thùng không lưu ở đây mà đọc từ vật tư trong định mức.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT, unique | Trỏ `tab_product` |
| product_code | VARCHAR(50), unique | Chép sẵn để nối nhanh |
| brand_id | BIGINT, chỉ mục | Trỏ `tab_brand` |
| legal_name_id | BIGINT, chỉ mục, mặc định 0 | Trỏ `tab_legal_name`; 0 là chưa gắn |
| legal_name_text | VARCHAR(255) | Tên gõ trên sheet, giữ để đối chiếu khi chưa gắn được |
| net_qty | DECIMAL(18,4) | Lượng ruột trong một đơn vị (1, 500, 80) |
| net_unit_id | BIGINT | Đơn vị của lượng ruột (l, ml, kg, g), trỏ `tab_unit` |
| fill_formula_note | VARCHAR(255) | Dòng công thức gửi nơi gia công (*Dòng V1 - Nước vàng*) |
| fill_ref_code | VARCHAR(50), chỉ mục | Mã hàng dùng chung ruột; rỗng nếu là mã gốc |
| default_processor_id | BIGINT | Nơi gia công mặc định |
| input_invoice_company_id | BIGINT | Công ty nhận hóa đơn đầu vào, trỏ `tab_company` |
| biz_status | SMALLINT | `FgBizStatus` |
| label_status | SMALLINT | `FgLabelStatus` |
| legal_status | SMALLINT | `FgLegalStatus`; tự tính khi đã gắn tên pháp lý có giấy tờ, còn lại người phụ trách tự chuyển |
| status_note | VARCHAR(500) | Ghi chú của lần đổi trạng thái gần nhất |
| design_note | VARCHAR(500) | Lưu ý sản phẩm |
| artwork_url | VARCHAR(500) | Đường dẫn hình vật tư bao bì |

Nhật ký đổi trạng thái ghi vào bảng nhật ký thao tác chung (`core/audit.py`), không tạo bảng riêng.

### 2.2 `tab_legal_name`: tên pháp lý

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

### 2.3 `tab_legal_document`: giấy tờ của tên pháp lý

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

### 2.4 `tab_legal_name_processor`: nơi gia công được phép

`legal_name_id`, `supplier_id`, `relation_type` (`LegalRelation`), `invoice_flow` VARCHAR(255) (luồng hóa đơn, ví dụ
*nơi gia công sang thương hiệu*), `note`. Unique `(legal_name_id, supplier_id)`.

### 2.5 `tab_legal_name_brand`: thương hiệu được dùng

`legal_name_id`, `brand_id`. Unique cặp này.

### 2.6 Thuộc tính: bảy bảng theo tài liệu 02

Làm đủ bảy bảng ở tài liệu 02 mục 4.3 đến 4.9: `tab_attribute_group`, `tab_attribute`, `tab_attribute_option`,
`tab_attribute_scope`, `tab_attribute_template` + `tab_attribute_template_item`, `tab_product_attribute_set`,
`tab_attribute_value` (kèm `tab_attribute_value_log`). Cột theo đúng tài liệu 02; riêng đơn vị của thuộc tính theo tài liệu 03
mục 5 (`base_unit_id`, `value_unit_id`).

Ở giai đoạn này chỉ dùng cho `source_type = 1` (sản phẩm) và chỉ **tầng sản phẩm** (chưa có biến thể). Mọi nơi ghi đi qua một
service `set_attribute_values` như tài liệu 02 mục 5.

### 2.7 `tab_product_unit`: quy đổi theo mã

Theo tài liệu 03 mục 3: `product_id`, `unit_id`, `factor` (1 đơn vị này bằng bao nhiêu đơn vị tồn), `is_purchase_default`,
`is_sale_default`, `barcode`. Dòng đơn vị tồn hệ số 1 tự thêm. Ví dụ: mã hàng tồn theo *chai*, dòng *thùng* hệ số 20.

### 2.8 `tab_product_supplier_code`: mã theo nhà cung cấp, nơi gia công

Theo tài liệu 02 mục 4.10 và tài liệu 03 mục 4: `product_id`, `supplier_id`, `supplier_item_code`, `supplier_item_name`,
`supplier_unit_id`, `conversion_factor`, `is_default`, `status`, `note`. Một mã của mình ứng nhiều mã bên họ và ngược lại.
Dùng ở ba chỗ: đọc báo giá và hóa đơn của nhà cung cấp vật tư; in đơn gửi nơi gia công theo mã của họ; đổi bảng tồn nơi gia
công gửi về mã của mình khi đối chiếu (phần Kho).

## 3. Bộ mã

Khai ở `backend/app/core/status_catalog.py` + `code_sets.py`, sinh bản TypeScript bằng `gen_status_ts.py`. Nhãn tiếng Việt
dưới đây là đề xuất, chờ Thiết kế và Pháp lý chốt (điều cần chốt số 3).

| Bộ mã | Giá trị |
|---|---|
| `ItemRole` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `FgBizStatus` | 1 đang kinh doanh · 2 tạm ngưng · 3 ngưng kinh doanh |
| `FgLabelStatus` | 0 chưa có nhãn · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 nơi gia công đã duyệt · 4 cần in lại |
| `FgLegalStatus` | 0 chưa kiểm · 1 thiếu giấy tờ · 2 đủ pháp lý · 3 sắp hết hạn · 4 hết hạn |
| `LegalBizStatus` | 1 đang kinh doanh · 2 tạm ngưng · 3 ngưng |
| `LegalOwnership` | 0 chưa ghi · 1 sở hữu · 2 thuê tên độc quyền · 3 thuê tên đại trà · 4 độc quyền phân phối |
| `LegalSupplyMode` | 0 chưa ghi · 1 tự cấu thành · 2 mua thành phẩm |
| `LegalDocType` | 1 ủy quyền · 2 giấy đăng ký, lưu hành · 3 chứng nhận hợp quy · 4 công bố hợp quy · 5 thông báo tiếp nhận hợp quy · 6 hợp đồng nội bộ |
| `LegalRelation` | 1 sở hữu · 2 thuê tên · 3 độc quyền phân phối · 4 phân phối |
| `PackagingRole` (thêm) | 6 hộp · 7 vật tư khác |
| `ProductKind`, `SourceType`, `AttributeDataType`, `AttributeLevel` | Theo tài liệu 02 mục 4.1 |
| `UnitCategory`, `SupplierCodeStatus` | Theo tài liệu 03 mục 2 và tài liệu 02 mục 4.10 |

## 4. Bộ thuộc tính theo phân loại

Từ điển thuộc tính và năm bộ đầu tiên. Nạp bằng script (không để trong seed), sửa được trên màn cấu hình. Danh sách lựa chọn
lấy từ giá trị đang có trên sheet; chờ Thiết kế và Điều phối VTBB soát (điều cần chốt số 7).

| Phân loại | Bộ | Thuộc tính (kiểu) | Dùng để |
|---|---|---|---|
| Chai, can, xô, lon | `VTBB_CHAI` | Chất liệu (chọn) · Hình dạng (chọn) · **Cổ chai** (chọn) · **Dung tích** (khoảng, ml) · Trọng lượng (số, g) · Màu (chọn) · Có ganty (có / không) | Ghép nắp, ghép thùng, tìm chai thay thế |
| Nắp | `VTBB_NAP` | Chất liệu · **Cổ chai** · Màu · Có ganty | Ghép với chai cùng cổ |
| Nhãn, túi | `VTBB_NHAN` | Chất liệu (chọn) · Dài, Rộng, Mép dán (số, mm) | Đặt in, kiểm vừa chai |
| Thùng | `VTBB_THUNG` | Dài, Rộng, Cao (số, mm) · **Số chai một thùng** (số) · Cổ chai · **Dung tích** của chai chứa · Màu | Ghép với chai, tìm thùng thay thế |
| Thành phẩm | `TP_THUOC_PHAN_BON` | Dạng ruột (chọn: nước, bột, hạt, cốm, sữa) · Màu ruột (chọn) | Lọc, in lên đơn gửi nơi gia công |

- *Cổ chai* và *Dung tích* là **một thuộc tính dùng chung** cho chai, nắp, thùng; nhờ vậy so được giữa các phân loại.
- Thuộc tính kiểu số có đơn vị gốc (ml, g, mm); người nhập chọn đơn vị nào cũng được, máy đổi về đơn vị gốc để lọc và so.
- Dung tích luôn lưu dạng khoảng; một giá trị thì cận dưới bằng cận trên (1 lít là 1000 đến 1000 ml).
- Phân loại khác (hộp, màng co, nguyên liệu) chưa có bộ: mã vẫn dùng được, thuộc tính thêm sau bằng dữ liệu.

**Luật kiểm ghép trên định mức** (SP-13), tính từ thuộc tính, lệch thì cảnh báo, không chặn:

| Kiểm | Điều kiện đạt |
|---|---|
| Chai với nắp | Cùng *cổ chai* |
| Chai với thùng | *Dung tích* của thùng trùng dung tích chai; *số chai một thùng* bằng quy cách thùng của mã hàng |
| Chai với thành phẩm | Dung tích chai không nhỏ hơn lượng ruột của mã hàng (khi cùng nhóm đơn vị) |

## 5. Ánh xạ từ sheet

Bảng đầy đủ từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu. Tóm tắt:

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.800 | `tab_product` (thành phẩm), `tab_product_fg`, `tab_product_unit`, thuộc tính ruột | Mã HH |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư bao bì), thuộc tính tách từ tên | Mã VTBB |
| Quản lý nhãn mác › DM CHAI, DM THÙNG, DM TÚINHÃN | chưa đếm | Thuộc tính của chai, nắp, thùng, nhãn (có sẵn cột dung tích, cổ, kích thước) | Mã VTBB |
| Quản lý nhãn mác › Bang chi tiet dinh muc | khoảng 4.600 | `tab_packaging_bom`, `tab_packaging_bom_part` | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | khoảng 370 | `tab_legal_name` và ba bảng con | Tên pháp lý |
| Dữ liệu đầu vào sản xuất › Data đồng bộ NCC GC; DM VTBB cột NCC VTBB | chưa đọc | `tab_product_supplier_code` | Mã của mình, mã bên họ |

Cột **bỏ** và lý do: cột tồn đầu kỳ, phát sinh, tồn cuối của DANH SÁCH TỔNG (số cũ, tồn thuộc phần Kho); bảy cột vật tư
cuối sheet đó (trùng sheet định mức); các cột tên vật tư ở sheet định mức (đã có mã); cột chất liệu bao bì, chất liệu nhãn,
loại thùng của mã hàng (đọc từ thuộc tính của vật tư). Cột **chưa ánh xạ**: *Đại diện pháp lý / hóa đơn*, chờ phần Pháp lý.

Ba sheet DM CHAI, DM THÙNG, DM TÚINHÃN và sheet *Data đồng bộ NCC GC* phải được ghi vào bản đồ tệp trước khi viết script
(luật màn bám sheet).

## 6. Cách nạp

Script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số, chạy được nhiều lần.

1. **Thứ tự:** đơn vị và từ điển thuộc tính → nơi gia công → vật tư bao bì → tên pháp lý → thành phẩm, hồ sơ, quy đổi → định
   mức → thuộc tính → mã theo nhà cung cấp.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. **Mã đã có thì cập nhật, chưa có thì tạo.** Không đổi, không tái dùng `product_code`.
4. **Không đè dữ liệu người dùng đã sửa trên ERP:** cột có nhật ký sửa tay sau lần nạp trước thì giữ, ghi vào báo cáo.
5. **Đơn vị tồn:** mã hàng lấy cột *ĐVT chính*; vật tư lấy theo phân loại (chai, nắp, nhãn, thùng tồn theo *cái*; màng, túi
   cuộn cần phòng xác nhận). Mã chưa chắc để trống và ghi báo cáo. Mã đã có tồn hoặc biến động kho thì không đổi đơn vị.
6. **Tách thuộc tính từ tên** (vật tư): ưu tiên cột có sẵn ở DM CHAI, DM THÙNG, DM TÚINHÃN; thiếu thì dùng mẫu chữ trên tên
   (*cổ 45*, *1 lít*, *500ml*, *(110g)*, *45.5x35.5x27cm*, tên màu, *PET / HDPE*, *không ganty*). Mỗi giá trị ghi nguồn
   (*cột sheet* hay *tách từ tên*) và mức chắc; giá trị không chắc không ghi vào bảng giá trị mà ra báo cáo để Thiết kế soát.
   Giá trị ngoài danh sách lựa chọn không tự thêm lựa chọn mới, ra báo cáo.
7. **Báo cáo lệch** xuất ra tệp ngoài repo, gồm:
   - mã HH ở sheet định mức không có ở danh sách tổng và ngược lại;
   - mã vật tư ở định mức không có trong danh mục vật tư (ô báo `#N/A` trên sheet);
   - tên pháp lý ở danh sách tổng không khớp tên nào ở sheet pháp lý (so sau khi bỏ dấu, chữ hoa, khoảng trắng);
   - nơi gia công viết tắt không có trong danh mục;
   - hai sheet ghi khác nhau về cùng một mã (quy cách thùng, loại thùng);
   - định mức có chai và nắp lệch cổ, thùng lệch số chai (sau khi có thuộc tính).
8. **Tên mã gia công cho khách** chứa tên khách: nạp vào dữ liệu thật như trên sheet, nhưng không đưa vào tài liệu, bản phác,
   dữ liệu mẫu.
9. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 7. Đường API

Thêm vào nhóm `product` và các nhóm mới `legal-name`, `attribute`; mô tả tiếng Việt ở docstring, bảng `api.md` dựng lại bằng
máy.

| Phương thức, đường | Mục đích | Quyền |
|---|---|---|
| `GET /api/products?item_role=&item_group_id=&attr[...]=` | Danh sách mã lọc theo loại mã, phân loại, thuộc tính | `product.read` |
| `GET /api/products/{code}/production-card` | Thẻ sản phẩm cho yêu cầu sản xuất: hồ sơ, đơn vị, pháp lý, định mức, nơi gia công, kết quả kiểm | `product.read` |
| `GET, PATCH /api/products/{id}/fg` | Đọc, sửa hồ sơ thành phẩm | `product.read`, `product.write` |
| `POST /api/products/{id}/fg/status` | Đổi một trong ba nhãn trạng thái kèm ghi chú | `product.write` |
| `GET /api/products/{code}/fill-group` | Các mã hàng chung ruột | `product.read` |
| `GET, PUT /api/products/{id}/attributes` | Đọc, ghi giá trị thuộc tính của một mã | `product.read`, `product.write` |
| `GET /api/products/{id}/substitutes` | Vật tư cùng phân loại khớp các thuộc tính chính | `product.read` |
| `GET, PUT /api/products/{id}/units` | Đơn vị tồn và quy đổi của một mã | `product.read`, `product.write` |
| `GET, POST, PATCH /api/products/{id}/supplier-codes` | Mã theo nhà cung cấp của một mã | `product.read`, `product.write` |
| `GET /api/supplier-codes/lookup?supplier_id=&code=` | Tra ngược từ mã bên nhà cung cấp ra mã của mình | `product.read` |
| `GET, POST, PATCH /api/attributes`, `/api/attribute-templates` | Từ điển thuộc tính, bộ theo phân loại | `attribute.read`, `attribute.write` |
| `GET, POST, PATCH /api/legal-names` | Tên pháp lý kèm giấy tờ, nơi gia công, thương hiệu | `legal_name.read`, `legal_name.write` |
| `GET /api/legal-names/expiring?days=180` | Giấy tờ sắp hết hạn | `legal_name.read` |

`legal_name` và `attribute` là entity quyền mới: khai đủ các sổ đăng ký theo skill *them-entity-moi*. Định mức bao bì dùng
tiếp các đường sẵn có của cụm Giá nguyên vật liệu, thêm trường mới và kết quả kiểm ghép vào dữ liệu trả về.

## 8. Luật kiểm khi ghi

1. Chỉ mã `item_role = 4` mới có hồ sơ thành phẩm; chỉ mã `item_role = 1` mới đứng ở dòng định mức.
2. `fill_ref_code` phải là mã thành phẩm khác chính nó và không tạo vòng.
3. `default_processor_id` và `packing_processor_id` phải là nhà cung cấp có `is_processor`.
4. Đã gắn tên pháp lý thì nơi gia công mặc định nên thuộc danh sách được phép của tên đó; lệch thì **cảnh báo**, không chặn.
5. `qty_per_fg` lớn hơn 0; dòng thùng và nhãn dán thùng tự đề xuất 1 chia quy cách thùng.
6. Đổi trạng thái bắt buộc có ghi chú khi chuyển sang giá trị xấu hơn (ngưng kinh doanh, cần in lại, thiếu giấy tờ).
7. Giá trị thuộc tính theo luật L1, L2, L6, L8 của tài liệu 02 mục 5: thuộc tính phải khai dùng cho sản phẩm; đúng kiểu, số
   đổi về đơn vị gốc, kiểu chọn chỉ nhận lựa chọn đang dùng; mã đơn thêm bớt thuộc tính tự do (bộ theo phân loại chỉ là gợi
   ý); thuộc tính và lựa chọn đang có giá trị chỉ ngưng dùng, không xóa.
8. Đơn vị tồn bị khóa khi mã đã có tồn hoặc biến động kho; đơn vị đếm (cái, chai, thùng) không nhận số lẻ trên chứng từ.
9. Cặp mã nhà cung cấp ở trạng thái *chờ duyệt* chưa được dùng để tự đổi mã khi nạp tệp của họ.
10. Cột `String(n)` nhận từ người dùng có `max_length` ở schema (luật giới hạn đầu vào).
