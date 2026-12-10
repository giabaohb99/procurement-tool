# 01. Cơ sở dữ liệu phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.8 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Thuộc bộ tài liệu [Sản phẩm của phân hệ Sản xuất gia công](README.md). Đi cùng:
[danh sách báo cáo và bộ lọc](02-bao-cao-va-bo-loc.md) (căn cứ của mục chỉ mục),
[tài liệu nghiệm thu](03-nghiem-thu-co-so-du-lieu.md), [dữ liệu mẫu](du-lieu/mau-san-pham.json).

Bản 0.8 viết lại sau một lượt soát độc lập (đối chiếu mã nguồn đang chạy và nghiệp vụ của phòng Sản xuất) và các quyết định
của chủ dự án ngày 09 và 10/12. So với bản 0.7: thương hiệu tách thành **bảng riêng có khóa ngoài**; định mức cho phép **nhiều
bản hiệu lực** theo nơi làm, có tỷ trọng, mã định mức, quy cách thùng; **bỏ bảng quy cách đóng gói**; tính chất theo đúng bộ
mã của thiết kế cũ, có bộ ô gán sẵn theo phân loại và cho người dùng tự tạo nhãn; thêm mục quyền và nhật ký, mục chiến lược
truy vấn và chỉ mục, mục ảnh hưởng tới phần đang chạy, mục khác với thiết kế cũ.

## Mục lục

1. [Tám nguyên tắc](#1-tám-nguyên-tắc)
2. [Danh sách bảng](#2-danh-sách-bảng)
3. [Sơ đồ quan hệ](#3-sơ-đồ-quan-hệ)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Năm trường hợp mẫu](#6-năm-trường-hợp-mẫu)
7. [Tệp dữ liệu mẫu đi vào bảng nào](#7-tệp-dữ-liệu-mẫu-đi-vào-bảng-nào)
8. [Luật kiểm khi ghi](#8-luật-kiểm-khi-ghi)
9. [Quyền, nhật ký, nhiều công ty](#9-quyền-nhật-ký-nhiều-công-ty)
10. [Chiến lược truy vấn và chỉ mục](#10-chiến-lược-truy-vấn-và-chỉ-mục)
11. [Ảnh hưởng tới phần đang chạy](#11-ảnh-hưởng-tới-phần-đang-chạy)
12. [Khác với thiết kế cũ](#12-khác-với-thiết-kế-cũ)
13. [Ánh xạ từ sheet và cách nạp](#13-ánh-xạ-từ-sheet-và-cách-nạp)
14. [Để sau, bật lên không đổi bảng đã làm](#14-để-sau-bật-lên-không-đổi-bảng-đã-làm)
15. [Điều cần chốt](#15-điều-cần-chốt)

## 1. Tám nguyên tắc

1. **Mọi mã bình đẳng.** Thành phẩm, bán thành phẩm, vật tư bao bì, nguyên liệu, phí đều là một dòng của `tab_product` và
   dùng **cùng một bộ cột**. Không có cột hay bảng riêng cho một loại mã.
2. **Loại mã chỉ là nhãn.** `item_role` dùng để lọc và gợi ý, không quyết định mã được có gì. Việc mã có quản tồn, có theo
   lô hay không ghi bằng **cờ riêng**, không suy từ loại mã.
3. **Vai của một mã do quan hệ quyết định.** Mã là *thứ được làm ra* khi nó có định mức; là *thành phần* khi nó nằm trong
   dòng định mức của mã khác. Bán thành phẩm là cả hai.
4. **Một bảng định mức chung, nhiều tầng, nhiều bản.** Một mã có thể có nhiều bản định mức cùng hiệu lực (khác nơi làm, khác
   quy cách thùng, khác lô nguyên liệu); chứng từ chọn một bản, bản *mặc định* được điền sẵn.
5. **Thông tin không của riêng mã thì không nằm trên mã.** Lượng ruột, tỷ trọng, quy cách thùng, nơi làm nằm trên **định
   mức**. Nơi được phép làm nằm trên **tên pháp lý**. Khách hàng, luồng hóa đơn nằm trên **chứng từ**.
6. **Cột thật cho thứ để tính hoặc để nối; tính chất cho thứ mô tả.** Thêm một tính chất là thêm dòng dữ liệu, không thêm
   cột. Người dùng tự tạo tính chất và lựa chọn mới ngay trên màn.
7. **Bảng mới nối bằng id, có khóa ngoài thật.** Cột nối để `NULL` khi chưa có (không dùng số 0). Chép thêm `product_code` ở
   chỗ cần đọc nhanh và cần nối với chứng từ cũ đang nối bằng chuỗi mã.
8. **Giữ luật chung của ERP:** `product_code` không đổi, không tái dùng; loại và trạng thái là `SMALLINT` + `IntEnum`, số đã
   cấp không đổi nghĩa; đổi bảng bằng migration; không đặt cột giá lên sản phẩm; không thêm bảng biến thể bên dưới.

## 2. Danh sách bảng

**15 bảng làm ở giai đoạn này: 3 bảng đã có (thêm cột) và 12 bảng mới.**

| Cụm | Bảng | Đã có hay mới | Một dòng là gì |
|---|---|---|---|
| **1. Mã** | `tab_product` | Đã có, thêm 15 cột | Một mã, bất kể loại |
| | `tab_unit` | Đã có, thêm 5 cột | Một đơn vị, kèm nhóm và hệ số quy đổi |
| | `tab_product_brand` | Mới | Một thương hiệu hàng hóa |
| **2. Định mức** | `tab_bom` | Mới | Một bản định mức của một mã: làm ra mã đó cần những gì, ở đâu, đóng thùng bao nhiêu |
| | `tab_bom_line` | Mới | Một thành phần của định mức: mã nào, bao nhiêu, bên nào lo |
| **3. Tính chất** | `tab_attribute` | Mới | Một tính chất (cổ chai, màu sắc, dài) |
| | `tab_attribute_option` | Mới | Một lựa chọn của tính chất kiểu chọn (cổ 45, *450 - 500 ml*) |
| | `tab_attribute_value` | Mới | Một giá trị của một mã |
| | `tab_item_group_attribute` | Mới | Phân loại này có sẵn ô tính chất này |
| **4. Nhà cung cấp** | `tab_supplier` | Đã có, thêm 2 cột | Một nhà cung cấp; có cờ là nơi gia công |
| | `tab_product_supplier_code` | Mới | Một cặp mã của mình với mã bên họ |
| **5. Pháp lý** | `tab_legal_name` | Mới | Một tên pháp lý (tên đăng ký) |
| | `tab_legal_document` | Mới | Một giấy tờ có hạn của tên pháp lý |
| | `tab_legal_name_processor` | Mới | Một nơi gia công được phép sản xuất tên đó |
| | `tab_legal_name_brand` | Mới | Một thương hiệu được dùng tên đó |

**Dùng lại, không đổi cấu trúc:** `tab_file`, `tab_file_link` (hình ảnh và tệp của mọi mã; chỉ khai thêm loại tệp, mục 11.4),
`tab_item_group` (phân loại), `tab_company` (công ty trong holding).

**Không đụng:** `tab_brand` (thực chất là *bộ phận đặt hàng* của Thu mua, không phải thương hiệu hàng hóa);
`tab_packaging_bom`, `tab_packaging_bom_part` (định mức bao bì của cụm Giá nguyên vật liệu, mục 11.2).

## 3. Sơ đồ quan hệ

```mermaid
erDiagram
    tab_product_brand ||--o{ tab_product : "thương hiệu"
    tab_unit ||--o{ tab_product : "đơn vị tồn"
    tab_item_group ||--o{ tab_product : "phân loại"
    tab_legal_name ||--o{ tab_product : "tên pháp lý"
    tab_product ||--o{ tab_bom : "được làm ra theo"
    tab_supplier ||--o{ tab_bom : "nơi làm"
    tab_bom ||--o{ tab_bom_line : "gồm"
    tab_product ||--o{ tab_bom_line : "là thành phần"
    tab_bom ||--o{ tab_bom_line : "ghim bản tầng dưới"
    tab_unit ||--o{ tab_bom_line : "đơn vị của lượng"
    tab_product ||--o{ tab_attribute_value : "tính chất"
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute ||--o{ tab_attribute_option : "lựa chọn"
    tab_item_group ||--o{ tab_item_group_attribute : "ô gán sẵn"
    tab_attribute ||--o{ tab_item_group_attribute : ""
    tab_product ||--o{ tab_product_supplier_code : "mã bên họ"
    tab_supplier ||--o{ tab_product_supplier_code : ""
    tab_legal_name ||--o{ tab_legal_document : "giấy tờ"
    tab_legal_name ||--o{ tab_legal_name_processor : "nơi được phép"
    tab_supplier ||--o{ tab_legal_name_processor : ""
    tab_legal_name ||--o{ tab_legal_name_brand : ""
    tab_product_brand ||--o{ tab_legal_name_brand : ""
    tab_product ||--o{ tab_file_link : "hình, tệp"
```

`tab_product` nối với định mức **hai lần**: là thứ được làm ra (đầu định mức) và là thành phần (dòng định mức). Nhờ vậy
định mức xếp nhiều tầng mà không cần bảng riêng cho từng loại mã.

## 4. Chi tiết từng bảng

### 4.0 Quy ước chung

**Năm cột chuẩn** có ở cả 12 bảng mới (`AuditMixin`), các bảng dưới không lặp lại: `id` BIGINT tự tăng, `created_at`,
`created_by`, `updated_at`, `updated_by`. Ba bảng đã có cũng có sẵn năm cột này.

**Khóa ngoài:** mọi cột đuôi `_id` trỏ sang bảng khác là khóa ngoài thật, `ON DELETE RESTRICT`, cho `NULL` khi chưa có. Dòng
con của một đầu phiếu (`tab_bom_line`, `tab_attribute_option`, ba bảng con của tên pháp lý) dùng `ON DELETE CASCADE` theo đầu
phiếu. Hai ngoại lệ, đều ở `tab_attribute_value` (mục 4.6): `source_id` là khóa đa hình; `value_option_id` dùng số 0 thay
cho `NULL` vì nằm trong khóa duy nhất (MySQL không chặn trùng khi có `NULL`). Hai cột này không có khóa ngoài, service kiểm.

**Kiểu số:** lượng của định mức `DECIMAL(18,6)`; hệ số đơn vị `DECIMAL(24,10)`; tỷ trọng `DECIMAL(10,4)`. Tồn kho hiện làm
tròn 3 số lẻ, nên phép tính lượng cần **cộng tổng rồi mới làm tròn**, không làm tròn từng dòng.

**Chuỗi:** cột chữ nhận từ người dùng có `max_length` ở schema (luật giới hạn đầu vào).

### 4.1 `tab_product` (đã có, thêm 15 cột)

Cột đang có, giữ nguyên: `code`, `name`, `invoice_name`, `legal_name` (chữ), `item_group` (chữ), `unit` (chữ), `hh_code`,
`hh_name`, `specs`, `is_active`.

Cột thêm, **mã nào cũng dùng được**:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| item_role | SMALLINT, mặc định 0 | Loại mã, chỉ là nhãn (`ItemRole`) |
| item_group_id | BIGINT NULL, khóa ngoài | Phân loại theo id; cột chữ `item_group` giữ và đồng bộ khi lưu |
| stock_unit_id | BIGINT NULL, khóa ngoài | Đơn vị tồn; cột chữ `unit` giữ, bằng `tab_unit.name`, đồng bộ khi lưu |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu của mã, trỏ `tab_product_brand`. **`NULL` là dùng chung** |
| legal_name_id | BIGINT NULL, khóa ngoài | Tên pháp lý mã này mang |
| trade_name | VARCHAR(255) | Tên nhãn hiệu (tên thương mại in trên bao bì), tách khỏi tên mã để tìm được |
| tax_code | VARCHAR(50) | Mã tương ứng trên sổ thuế, hóa đơn. Tên trên hóa đơn đã có ở `invoice_name` |
| biz_status | SMALLINT, mặc định 1 | Trạng thái sử dụng (`ProductBizStatus`). Luật đồng bộ: `is_active` sai khi và chỉ khi `biz_status` là *ngưng* |
| design_status | SMALLINT, mặc định 0 | Trạng thái thiết kế, in ấn (`ProductDesignStatus`); 0 là không áp dụng |
| legal_status | SMALLINT, mặc định 0 | Trạng thái pháp lý **do người phụ trách chuyển tay** (`ProductLegalStatus`): 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ. Phần *sắp hết hạn, hết hạn* không lưu, tính lúc đọc (mục 4.8) |
| is_stock_item | BOOL, mặc định có | Có quản tồn. Mã phí, mã chi phí nhập khẩu để *không* |
| track_lot | BOOL, mặc định không | Quản lý theo lô (nguyên liệu, bán thành phẩm) |
| shelf_life_days | INT NULL | Hạn dùng mặc định tính từ ngày sản xuất |
| design_note | VARCHAR(500) | Lưu ý về thiết kế, in ấn |
| search_text | VARCHAR(600) | Chuỗi tìm kiếm đã bỏ dấu, chữ thường: mã + tên + tên nhãn hiệu + tên trên hóa đơn. Hệ thống tự dựng khi lưu |

Ghi chú:

- **Mã hàng (mã HH) trở thành dòng thật** của bảng này. Cột `hh_code` cũ giữ nguyên, thôi ghi mới.
- **Thương hiệu:** mã hàng và vật tư in riêng (nhãn, túi) ghi thương hiệu; bán thành phẩm, chai, nắp, thùng dùng chung để
  `NULL`. Thương hiệu *sở hữu tồn kho* là chiều của phần Kho, không phải cột này. Hướng về sau: khi một mã cần gắn **nhiều**
  thương hiệu thì thêm bảng liên kết mã với thương hiệu; cột này khi đó là thương hiệu chính.
- **Khách hàng không nằm trên mã.** Mã gia công cho khách: khách ghi trên yêu cầu sản xuất.
- **Không có cột**: quy cách thùng, tỷ trọng, lượng ruột, nơi gia công (đều ở định mức); hình ảnh (bảng tệp đính kèm).
- Migration điền lùi: `item_role` theo phân loại; `item_group_id`, `stock_unit_id` theo tên khớp; `biz_status` theo
  `is_active`; `search_text` từ các cột chữ. Các cột số có `server_default`.

### 4.2 `tab_unit` (đã có, thêm 5 cột): đơn vị và quy đổi vật lý

Chỗ chứa quy đổi **cm và m, l và ml, kg và g**. Bảng đang có `code`, `name`, `is_active`; hiện lấy tên làm mã và chứng từ nối
đơn vị bằng **tên**.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| category | SMALLINT, mặc định 0 | Nhóm đơn vị (`UnitCategory`) |
| symbol | VARCHAR(25) | Ký hiệu hiện trên màn: ml, l, kg, cm |
| factor_to_base | DECIMAL(24,10) NULL | 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm. Để trống với nhóm đếm và đóng gói |
| is_base | BOOL | Đơn vị gốc của nhóm; mỗi nhóm vật lý đúng một |
| must_be_whole | BOOL | Chặn số lẻ trên chứng từ và làm tròn lên khi tính lượng cần (cái, chai, thùng) |

- **Không tạo đơn vị trùng nghĩa:** migration **gán** nhóm và hệ số cho dòng đang có theo tên (Gram, Kg, ML, Lít, Cái, Thùng,
  Hộp, Cuộn...); chỉ thêm dòng mới cho đơn vị chưa có (mm, cm, m, m2, Chai).
- Đổi cùng nhóm: `số đích = số nguồn × hệ số nguồn ÷ hệ số đích`. 28 cm = 280 mm; 435 g = 0,435 kg.
- **Khác nhóm không tự đổi.** Riêng thể tích sang khối lượng đổi bằng **tỷ trọng** ghi trên định mức của mã thành phần (mục
  4.4).
- Hai tầng quy đổi: vật lý dùng chung ở đây; riêng từng mã (một thùng bao nhiêu chai) ở cột `carton_qty` của định mức.

### 4.3 `tab_product_brand` (mới): thương hiệu hàng hóa

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(25), unique | IDA, ABA |
| name | VARCHAR(100) | Tên hiện trên màn |
| order_dept_code | VARCHAR(25) | Mã *bộ phận đặt hàng* tương ứng ở `tab_brand` của Thu mua (ID, AB), để đối chiếu; không phải khóa ngoài |
| is_active | BOOL | |

Tách khỏi `tab_brand` vì bảng đó chứa cả Nhà máy, Lab, Sản xuất là bộ phận đặt hàng, không phải thương hiệu.

### 4.4 `tab_bom` (mới): bản định mức của một mã

Trả lời: *để làm ra mã này, ở nơi này, đóng thùng cỡ này, cần những gì*.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | Mã định mức để gọi tên và in lên phiếu. Nạp thì giữ mã cũ của phòng; lập mới thì tự sinh |
| product_id | BIGINT, khóa ngoài | Mã được làm ra |
| product_code | VARCHAR(50) | Bản chép mã |
| version_no | INT, mặc định 1 | Số phiên bản trong mã đó |
| status | SMALLINT | `BomStatus`: 1 nháp · 2 chờ duyệt · 3 hiệu lực · 4 hết hiệu lực |
| is_default | BOOL | Bản điền sẵn trên chứng từ cho bộ *mã, nơi làm, mục đích, công ty* của nó |
| processor_id | BIGINT NULL, khóa ngoài | Nơi làm theo bản này (nhà máy đóng hàng, nơi phối). `NULL` là dùng được ở mọi nơi |
| carton_qty | INT, mặc định 0 | **Quy cách thùng**: số đơn vị của mã trong một thùng theo bản này; 0 là không đóng thùng |
| base_qty | DECIMAL(18,4), mặc định 1 | Định mức tính cho bao nhiêu đơn vị của mã được làm ra (1 chai; 1.000 kg) |
| base_unit_id | BIGINT, khóa ngoài | Đơn vị của `base_qty` |
| density | DECIMAL(10,4) NULL | **Tỷ trọng** của mã được làm ra theo bản này (kg trên một lít). Dùng khi định mức tầng trên ghi lượng ruột theo thể tích mà ruột tồn theo khối lượng |
| purpose | SMALLINT, mặc định 1 | `BomPurpose`: 1 nội bộ · 2 thuế |
| company_id | BIGINT NULL, khóa ngoài | Chỉ bản thuế: công ty của bộ định mức đó. Bản nội bộ để `NULL` |
| valid_from, valid_to | DATE NULL | Khoảng hiệu lực |
| note | VARCHAR(500) | |
| import_batch_id | BIGINT NULL | Lô nhập đã tạo dòng này |
| default_key | VARCHAR(100), cột sinh, unique | Bằng `product_id-processor_id-purpose-company_id` (cột trống tính là 0) khi bản đang hiệu lực và là mặc định, ngược lại `NULL`. Cơ sở dữ liệu tự chặn hai bản mặc định trùng bộ |

- Unique `(product_id, version_no)`; unique `code`.
- **Nhiều bản cùng hiệu lực là bình thường**: cùng mã làm ở hai nơi với vật tư khác nhau; đóng thùng 20 và thùng 24; ruột có
  bản cho nguyên liệu 95 % và bản cho nguyên liệu 97,8 %. Chứng từ **chọn bản**; bản mặc định được điền sẵn.
- **Đổi quy cách thùng là bản khác**, vì mã vỏ thùng cũng đổi. Trên chứng từ, người dùng vẫn sửa được số lượng và số lẻ; muốn
  đóng quy cách khác thì chọn bản định mức của quy cách đó.
- Sửa thành phần của bản đang hiệu lực: hệ thống lập phiên bản mới ở trạng thái nháp; chứng từ đã lập giữ bản đã dùng.
- Bản **thuế** để sẵn cột; dữ liệu nạp ở giai đoạn sổ thuế.

### 4.5 `tab_bom_line` (mới): thành phần của định mức

| Cột | Kiểu | Nghĩa |
|---|---|---|
| bom_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng |
| line_role | SMALLINT | Vai của dòng (`BomLineRole`): ruột, bao bì chứa, nắp, nhãn, thùng, nguyên liệu, phí... |
| component_id | BIGINT NULL, khóa ngoài | Mã thành phần, **bất kỳ mã nào**. `NULL` khi thành phần chưa có mã |
| component_code | VARCHAR(50) | Bản chép mã, hệ thống tự ghi |
| component_text | VARCHAR(255) | Mô tả khi chưa có mã, hoặc dòng công thức gửi nơi gia công (*Nước vàng - Dòng V1*) |
| component_bom_id | BIGINT NULL, khóa ngoài | **Ghim bản định mức của thành phần** (ruột dùng bản nào). `NULL` là dùng bản mặc định của thành phần |
| qty | DECIMAL(18,6) NULL | Lượng cần, tính theo `qty_basis`. Chỉ được để trống khi bên lo là nơi gia công và dòng không có mã |
| qty_basis | SMALLINT, mặc định 1 | `BomQtyBasis`: 1 cho `base_qty` đơn vị đầu ra · 2 cho **một thùng** (dòng thùng, nhãn dán thùng, phụ kiện theo thùng) |
| unit_id | BIGINT NULL, khóa ngoài | Đơn vị của `qty`; mặc định là đơn vị tồn của mã thành phần |
| loss_pct | DECIMAL(5,2), mặc định 0 | Hao hụt cho phép, % |
| supplied_by | SMALLINT, mặc định 0 | Bên lo thành phần này (`BomSupplier`) |
| same_as_product_id | BIGINT NULL, khóa ngoài | Chỉ dòng ruột chưa có mã: mã hàng có **cùng ruột** |
| note | VARCHAR(255) | |

- Unique `(bom_id, line_no)`. Sửa dòng thì xóa và chèn lại trong một giao dịch, tránh đụng khóa khi đổi chỗ hai dòng.
- Một vai có nhiều dòng được (hai nhãn, ba vật tư khác).
- **Đổi đơn vị khi trừ kho:** lượng ghi theo `unit_id` của dòng, đổi về đơn vị tồn của mã thành phần bằng `tab_unit`. Dòng
  ghi **thể tích** mà thành phần tồn theo **khối lượng** (ruột 1 l, tồn kg): nhân `density` của bản định mức thành phần đang
  dùng. Thiếu tỷ trọng thì **cảnh báo**, chưa trừ kho tự động được.
- Dòng vai phí (11, 12, 13) và mã không quản tồn: không kiểm đơn vị tồn, không trừ kho; chỉ dùng cho giá vốn.
- Mã thành phần chưa có đơn vị tồn: chỉ cảnh báo (phần lớn mã cũ đang trống đơn vị, mục 11.3).

### 4.6 Bốn bảng tính chất (mới)

Người dùng thấy đây là **các ô bình thường** của mã (cổ chai, dung tích, màu sắc); chữ *thuộc tính* không hiện trên màn.

`tab_attribute`: danh sách tính chất.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | `co_chai`, `dung_tich`, `mau_sac` |
| name | VARCHAR(100) | Tên ô hiện trên màn |
| data_type | SMALLINT | `AttributeDataType`, giữ đúng số của thiết kế cũ. Giai đoạn này dùng: 1 chữ · 2 số · 4 chọn · 6 có / không |
| unit_id | BIGINT NULL, khóa ngoài | Đơn vị gốc để lưu số (dung tích ml, kích thước mm, trọng lượng g). Chỉ kiểu số |
| is_system | BOOL | Tính chất có sẵn của hệ thống (dung tích, cổ chai...): không đổi kiểu, không xóa. Tính chất người dùng tự tạo để *không* |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |

`tab_attribute_option`: `attribute_id` (khóa ngoài, xóa theo đầu), `code` (cố định), `label` (sửa được), `sort_order`,
`is_active`. Unique `(attribute_id, code)`.

`tab_attribute_value`: giá trị của từng mã.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type | SMALLINT, mặc định 1 | `SourceType`: 1 sản phẩm. Để sẵn cho đối tượng khác (thương hiệu, nhà cung cấp, phân loại) |
| source_id | BIGINT | id của mã. Khóa đa hình, không có khóa ngoài; bù bằng: chỉ ghi qua một service, mã có giá trị thì không xóa được, có lệnh soát dòng mồ côi |
| attribute_id | BIGINT, khóa ngoài | |
| value_text | VARCHAR(500) | Kiểu chữ |
| value_num | DECIMAL(18,4) NULL | Kiểu số, **luôn theo đơn vị gốc** của tính chất; kiểu có / không ghi 0 hoặc 1 |
| value_unit_id | BIGINT NULL, khóa ngoài | Đơn vị **người nhập đã chọn**, để màn hiện lại đúng (gõ 1 l thì lưu 1000, hiện 1 l) |
| value_option_id | BIGINT, mặc định 0 | Kiểu chọn; 0 khi không phải kiểu chọn. Không có khóa ngoài (lý do ở mục 4.0); service kiểm lựa chọn thuộc đúng tính chất |

Unique `(source_type, source_id, attribute_id, value_option_id)`: giữ được khả năng chọn nhiều về sau.

`tab_item_group_attribute`: `item_group_id`, `attribute_id` (đều khóa ngoài), `sort_order`. Unique cặp. Tạo mã thuộc phân
loại nào thì màn **bày sẵn các ô** của phân loại đó; không bắt buộc nhập; mã vẫn thêm, bớt ô được.

Luật riêng (chủ dự án chốt 10/12):

- **Tính chất đo lường có sẵn phải là số**: dung tích, trọng lượng, dài, rộng, cao, mép dán. Người nhập gõ số và chọn đơn
  vị; hệ thống lưu theo đơn vị gốc nên lọc và so được.
- **Khoảng** (ví dụ *450 - 500 ml*) không phải kiểu số: người dùng tự tạo một tính chất kiểu chọn (ví dụ *Khoảng dung tích*)
  và gõ nhãn của lựa chọn. Nhãn không quy đổi được; người dùng tự giữ dữ liệu cho đúng.
- **Tạo ngay trên màn:** ai có quyền sửa mã thì thêm được tính chất mới, lựa chọn mới ngay tại ô đang nhập.

### 4.7 `tab_supplier` (đã có, thêm 2 cột) và `tab_product_supplier_code` (mới)

`tab_supplier` thêm `is_processor` BOOL (là nơi gia công) và `is_internal` BOOL (nhà máy riêng của DEGO).

`tab_product_supplier_code`: mã của mình ứng với mã bên nhà cung cấp hoặc nơi gia công. Mã nào cũng khai được.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài | |
| supplier_id | BIGINT, khóa ngoài | |
| supplier_item_code | VARCHAR(100) | Mã bên họ; để rỗng được khi họ chỉ có tên |
| supplier_item_name | VARCHAR(255) | Tên bên họ, tên trên hóa đơn của họ |
| supplier_unit_id | BIGINT NULL, khóa ngoài | Đơn vị bên họ |
| conversion_factor | DECIMAL(18,6), mặc định 1 | 1 đơn vị bên họ bằng bao nhiêu đơn vị tồn của mình |
| stock_condition | SMALLINT, mặc định 1 | `StockCondition`: 1 thường · 2 lỗi · 3 đổ thu. Nơi gia công đặt mã riêng cho hàng lỗi, hàng đổ thu |
| is_default | BOOL | Mã ưu tiên trong cùng cặp *mã của mình, nhà cung cấp, tình trạng* |
| status | SMALLINT | `SupplierCodeStatus`: 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| approved_at, approved_by | DATETIME NULL, BIGINT NULL | Lúc duyệt và người duyệt |
| note | VARCHAR(500) | |

Unique `(supplier_id, supplier_item_code, product_id, stock_condition)`.

### 4.8 Bốn bảng pháp lý (mới)

Tên pháp lý là **một hồ sơ dùng chung**: nhiều mã cùng trỏ một tên.

`tab_legal_name`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | Sinh từ tên (chữ hoa, bỏ dấu, nối gạch); trùng thì thêm hậu tố số |
| name | VARCHAR(255), unique | |
| category | SMALLINT | `LegalCategory` |
| active_ingredient | VARCHAR(500) | Công thức pháp lý (hoạt chất, hàm lượng) |
| biz_status | SMALLINT | `LegalBizStatus` |
| ownership_type | SMALLINT | `LegalOwnership` |
| supply_mode | SMALLINT | `LegalSupplyMode` (nghĩa của ô này trên sheet chờ phòng xác nhận) |
| invoice_in_company_id | BIGINT NULL, khóa ngoài | Công ty nhận hóa đơn đầu vào |
| document_url | VARCHAR(500) | Đường dẫn thư mục hồ sơ |
| search_text | VARCHAR(600) | Chuỗi tìm kiếm đã bỏ dấu: tên + hoạt chất |
| note | VARCHAR(500) | |
| is_active | BOOL | |

`tab_legal_document`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_name_id | BIGINT, khóa ngoài, xóa theo đầu | |
| doc_type | SMALLINT | `LegalDocType` |
| doc_no | VARCHAR(100) | |
| valid_from, valid_to | DATE NULL | |
| is_perpetual | BOOL | Giấy **vô hạn**: luôn *còn hạn*, không xét `valid_to` |
| holder_name | VARCHAR(255) | Đơn vị đứng tên |
| holder_company_id | BIGINT NULL, khóa ngoài | Khi đơn vị đứng tên là công ty trong holding |
| supplier_id | BIGINT NULL, khóa ngoài | Khi giấy tờ gắn với một nơi gia công (hợp đồng với nơi đó) |
| counterparty_name | VARCHAR(255) | Bên còn lại (ủy quyền, hợp đồng) |
| note | VARCHAR(500) | |
| is_active | BOOL | Ngưng thay cho xóa, để giữ lịch sử giấy tờ |

`tab_legal_name_processor`: `legal_name_id`, `supplier_id` (đều khóa ngoài), `relation_type` (`LegalRelation`), `note`,
`is_active`. Unique `(legal_name_id, supplier_id)`.

`tab_legal_name_brand`: `legal_name_id`, `brand_id` (đều khóa ngoài). Unique cặp.

**Cảnh báo hạn không lưu, tính lúc đọc**, cho từng giấy và gộp cho tên pháp lý (lấy giấy xấu nhất): *Còn hạn* khi vô hạn hoặc
còn trên 180 ngày; *Sắp hết hạn* khi còn từ 0 đến 180 ngày; *Hết hạn* khi đã qua; *Chưa có* khi thiếu ngày. Ngưỡng để ở cấu
hình. Trạng thái pháp lý hiện trên một mã = phần tính này (khi mã có tên pháp lý có giấy tờ), hoặc `legal_status` chuyển tay
(khi chưa có).

**Bán thành phẩm dùng cho nhiều tên pháp lý** (hai tên chung một ruột): không gắn `legal_name_id` cho ruột; tên pháp lý của
ruột **suy qua các mã hàng dùng nó** trong định mức.

## 5. Bộ mã

Khai ở `backend/app/core/status_catalog.py` + `code_sets.py`, sinh bản TypeScript bằng `gen_status_ts.py`. Số đã cấp không
đổi nghĩa. Nhãn pháp lý lấy theo danh sách ô chọn của tệp thật.

| Bộ mã | Giá trị |
|---|---|
| `ItemRole` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `ProductBizStatus` | 1 đang dùng · 2 tạm ngưng · 3 ngưng |
| `ProductDesignStatus` | 0 không áp dụng · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 đã duyệt · 4 đã in · 5 cần in lại · 6 bỏ |
| `ProductLegalStatus` | 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ (chỉ phần chuyển tay; *sắp hết hạn, hết hạn* tính lúc đọc) |
| `UnitCategory` | 0 chưa phân nhóm · 1 đếm · 2 khối lượng · 3 thể tích · 4 chiều dài · 5 diện tích · 6 đóng gói |
| `BomStatus` | 1 nháp · 2 chờ duyệt · 3 hiệu lực · 4 hết hiệu lực |
| `BomPurpose` | 1 nội bộ · 2 thuế |
| `BomLineRole` | 1 bao bì chứa (chai, can, xô, túi) · 2 nắp · 3 nhãn · 4 nhãn dán thùng · 5 thùng · 6 hộp · 7 vật tư khác · 8 ruột (bán thành phẩm) · 9 nguyên liệu · 10 phụ gia · 11 phí phối · 12 phí đóng gói · 13 chi phí khác |
| `BomQtyBasis` | 1 theo đơn vị đầu ra · 2 theo một thùng |
| `BomSupplier` | 0 chưa ghi · 1 bên mình · 2 khách · 3 nơi gia công |
| `AttributeDataType` | 1 chữ · 2 số · 3 khoảng · 4 chọn · 5 chọn nhiều · 6 có / không · 7 liên kết · 8 ngày (3, 5, 7, 8 chưa dùng) |
| `SourceType` | 1 sản phẩm · 2 thương hiệu · 3 nhà cung cấp · 4 phân loại (2, 3, 4 chưa dùng) |
| `StockCondition` | 1 thường · 2 lỗi · 3 đổ thu |
| `SupplierCodeStatus` | 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| `LegalCategory` | 1 thuốc BVTV · 2 phân bón · 3 chế phẩm · 4 nguyên liệu |
| `LegalBizStatus` | 1 đang kinh doanh · 2 chưa kinh doanh · 3 ngưng kinh doanh (sau 6 tháng không có đơn) · 4 ngưng sử dụng · 5 cập nhật khi có nhu cầu |
| `LegalOwnership` | 0 chưa ghi · 1 sở hữu · 2 thuê tên độc quyền · 3 thuê tên đại trà · 4 độc quyền phân phối · 5 mua hàng thành phẩm · 6 nhận ủy quyền từ khách · 7 nhận ủy quyền từ khách có gia hạn pháp lý |
| `LegalSupplyMode` | 0 chưa ghi · 1 tự cấu thành · 2 mua thành phẩm |
| `LegalDocType` | 1 ủy quyền · 2 giấy đăng ký, lưu hành · 3 chứng nhận hợp quy · 4 công bố hợp quy · 5 thông báo tiếp nhận hợp quy · 6 hợp đồng nội bộ · 7 hợp đồng với nơi gia công |
| `LegalRelation` | 1 sở hữu · 2 phân phối · 3 thuê tên · 4 nhận ủy quyền |

`BomLineRole` 1 đến 5 trùng số với `PackagingRole` đang chạy (chai, nắp, nhãn, nhãn dán thùng, thùng).

## 6. Năm trường hợp mẫu

Dữ liệu ở [tệp mẫu](du-lieu/mau-san-pham.json); mã có số 9 đứng đầu phần số là dữ liệu giả.

### 6.1 Thành phẩm HH5036

| Bảng | Dòng |
|---|---|
| `tab_product` | HH5036; loại mã thành phẩm; thương hiệu IDA; tên pháp lý Mekongvil 5SC; tên nhãn hiệu *IDA VIL (vàng)*; đơn vị tồn Chai |
| `tab_bom` | `BDM_HH5036_01`: phiên bản 1, hiệu lực, mặc định, nơi làm Hà Long, **quy cách thùng 20**, tính cho 1 Chai |
| `tab_bom_line` | Ruột: 1 l, chưa có mã, *Nước vàng - Dòng V1*, cùng ruột với HH5103 · Chai CHT0151: 1 · Nắp NAP0157: 1 · Nhãn NHG5036: 1 · Nhãn dán thùng NHG5036: 1 cho một thùng · Thùng THC0078: 1 cho một thùng |
| `tab_attribute_value` | Dạng ruột: nước · Màu ruột: vàng |
| `tab_file_link` | Hình sản phẩm |

### 6.2 Bán thành phẩm cũng là thứ được làm ra (BTPR9001, giả)

| Bảng | Dòng |
|---|---|
| `tab_product` | BTPR9001; loại mã bán thành phẩm; thương hiệu để trống (dùng chung); đơn vị tồn Kg; quản lý theo lô |
| `tab_bom` | `BDM_BTPR9001_01`: tính cho **1.000 Kg**, nơi làm Hà Long, **tỷ trọng 1,05** |
| `tab_bom_line` | Nguyên liệu NLT9001: 52,6 kg, bên mình lo · Nguyên liệu NLT9002: 947,4 kg, nơi gia công lo · Phí phối PPT9001: 1.000 kg |

Khi ruột đã có mã, dòng ruột của HH5036 ghi `component_id` trỏ BTPR9001: **hai tầng**. Đơn 2.000 chai cần 2.000 l ruột, nhân
tỷ trọng 1,05 ra **2.100 kg** ruột trừ kho; 2.100 kg ruột lại cần nguyên liệu theo định mức của ruột.

### 6.3 Vật tư bao bì có thương hiệu, tên pháp lý, hình ảnh (NHG5036)

| Bảng | Dòng |
|---|---|
| `tab_product` | NHG5036; loại mã vật tư bao bì; thương hiệu IDA; tên pháp lý Mekongvil 5SC; trạng thái thiết kế *đã duyệt* |
| `tab_attribute_value` | Chất liệu: giấy cán bóng · Dài 28 cm · Rộng 13 cm · Mép dán 1,5 cm (lưu 280, 130, 15 mm) |
| `tab_file_link` | Tệp thiết kế nhãn |
| `tab_product_supplier_code` | Mã bên nhà in, mã bên nơi gia công |
| `tab_bom` (nếu cần) | Vật tư ghép từ thứ khác (bộ chai kèm nắp, túi cắt từ cuộn màng) thì lập định mức cho chính mã vật tư đó |

### 6.4 Nguyên liệu (NLT9001, giả)

Một dòng `tab_product` loại mã nguyên liệu, phân loại giữ `NL`, quản lý theo lô; gắn được tên pháp lý riêng, đính giấy chứng
nhận bằng bảng tệp, khai mã bên nhà cung cấp. Nguyên liệu pha sẵn từ nguyên liệu khác thì lập định mức cho nó.

### 6.5 Một mã, hai nơi làm, hai quy cách thùng

Mã hàng X làm ở Hà Long (thùng 20, chai của bên mình) và ở Basel (thùng 24, chai của nơi gia công):

| Bản định mức | Nơi làm | Quy cách thùng | Mặc định | Khác nhau ở |
|---|---|---|---|---|
| `BDM_X_01` | Hà Long | 20 | Có (cho Hà Long) | Chai CHT0151 bên mình lo; thùng 20 chai |
| `BDM_X_02` | Basel | 24 | Có (cho Basel) | Chai do nơi gia công lo, không có mã; thùng 24 chai |

Cả hai cùng hiệu lực. Yêu cầu sản xuất chọn nơi làm thì bản mặc định của nơi đó được điền sẵn.

## 7. Tệp dữ liệu mẫu đi vào bảng nào

Mỗi khối của [tệp mẫu](du-lieu/mau-san-pham.json) có dòng `_table` ghi bảng đích; khóa của từng dòng trùng tên cột. Tệp ghi
**mã** ở mọi chỗ nối (đuôi `_code`); script nạp đổi thành id.

| Khối trong JSON | Vào bảng | Khóa để nối |
|---|---|---|
| `units` | `tab_unit` | `name` |
| `product_brands` | `tab_product_brand` | `code` |
| `products` | `tab_product` | `code` |
| `attributes` | `tab_attribute`, `tab_attribute_option` (mảng `options`) | `code` |
| `item_group_attributes` | `tab_item_group_attribute` | tên phân loại + mã tính chất |
| `attribute_values` | `tab_attribute_value` | `product_code` + `attribute_code` |
| `boms` | `tab_bom`, `tab_bom_line` (mảng `lines`) | `code` của định mức; `component_code` |
| `supplier_codes` | `tab_product_supplier_code` | `product_code` + `supplier_code` |
| `legal_names` | `tab_legal_name` và ba bảng con (`documents`, `processors`, `brand_codes`) | `code` |
| `processors` | `tab_supplier` (chỉ bật cờ) | `code` |
| `files` | `tab_file`, `tab_file_link` | mã của đối tượng |
| `production_card_example`, `column_mapping` | Không lưu | |

## 8. Luật kiểm khi ghi

**Mã**

1. `product_code` không đổi, không tái dùng. Mã đang được trỏ tới (định mức, tính chất, mã nhà cung cấp, chứng từ) không xóa
   được, chỉ ngưng; màn báo rõ đang được dùng ở đâu.
2. `is_active` và `biz_status` luôn khớp nhau; chỉ service ghi, không ghi lẻ từng cột.
3. Đơn vị tồn bị khóa khi mã đã có tồn hoặc biến động kho.
4. Đổi trạng thái sang giá trị xấu hơn (ngưng, cần in lại, bỏ, thiếu giấy tờ) bắt buộc có ghi chú; ghi chú vào nhật ký.

**Định mức**

5. Mã được làm ra và mã thành phần là mã đang dùng. `component_id` để trống thì `component_text` phải có nội dung.
6. **Không vòng lặp:** một mã không nằm trong định mức của chính nó, trực tiếp hay qua nhiều tầng. Kiểm khi lưu, giới hạn 10
   tầng.
7. Mỗi bộ *mã, nơi làm, mục đích, công ty* có **tối đa một bản mặc định** đang hiệu lực (cơ sở dữ liệu chặn bằng
   `default_key`). Bản hiệu lực đầu tiên của bộ tự thành mặc định.
8. Bản đang hiệu lực không sửa thành phần tại chỗ: sửa là lập phiên bản mới. Bản đã có chứng từ dùng không xóa, không xóa
   theo lô nhập.
9. `qty` lớn hơn 0 (trừ trường hợp được để trống ở mục 4.5); `base_qty` lớn hơn 0; `loss_pct` từ 0 đến 100.
10. Dòng thùng và nhãn dán thùng tự đề xuất `qty = 1`, `qty_basis = 2`. `carton_qty` bằng 0 thì không có dòng `qty_basis = 2`.
11. `processor_id` là nhà cung cấp có `is_processor`. Nơi làm là nhà máy riêng (`is_internal`) thì dòng không ghi *nơi gia
    công lo* (cảnh báo). Mã có tên pháp lý mà nơi làm không thuộc danh sách được phép thì cảnh báo, không chặn.
12. `component_bom_id` phải là bản định mức của đúng mã ở `component_id`.
13. Đơn vị của dòng cùng nhóm với đơn vị tồn của thành phần; thể tích với khối lượng thì cần tỷ trọng. Thiếu thì cảnh báo.
14. Kiểm ghép từ tính chất, lệch thì cảnh báo: bao bì chứa và nắp cùng cổ chai; dung tích ghi ở thùng trùng dung tích bao bì
    chứa; số chai một thùng của mã thùng bằng `carton_qty`.

**Tính chất, đơn vị, pháp lý, mã nhà cung cấp**

15. Giá trị đúng kiểu; số đổi về đơn vị gốc, đơn vị người nhập phải cùng nhóm với đơn vị gốc; kiểu chọn chỉ nhận lựa chọn
    đang dùng của đúng tính chất.
16. Tính chất và lựa chọn đang có giá trị chỉ ngưng dùng, không xóa. Tính chất có sẵn của hệ thống không đổi kiểu.
17. Mỗi nhóm đơn vị vật lý đúng một đơn vị gốc, hệ số bằng 1; đơn vị đã có dữ liệu dùng thì không sửa hệ số.
18. Giấy tờ: `valid_to` không trước `valid_from`; giấy vô hạn không cần `valid_to`.
19. Cặp mã nhà cung cấp ở trạng thái *chờ duyệt* chưa được dùng để tự đổi mã khi nạp tệp của họ.

## 9. Quyền, nhật ký, nhiều công ty

**Nguyên tắc (chủ dự án chốt 10/12):** ai có quyền thì xem được; mọi lượt xem phần nhạy cảm và mọi lượt sửa đều **ghi nhật
ký**. Không thêm lớp gác theo dòng.

| Khóa quyền | Áp cho | Phạm vi dữ liệu | Ghi chú |
|---|---|---|---|
| `product` (đã có) | Mã, quy cách và tính chất của mã, mã nhà cung cấp, danh sách tính chất | Dùng chung, không lọc | Sửa mã thì sửa được tính chất và tạo lựa chọn mới |
| `bom` (mới) | Định mức mọi tầng | Dùng chung, không lọc | Tách khỏi `product` vì định mức của ruột là công thức phối |
| `legal_name` (mới) | Tên pháp lý, giấy tờ, nơi được phép | Dùng chung, không lọc | |
| `supplier` (đã có) | Cờ nơi gia công | Như hiện nay | Ô chọn nơi gia công đi **đường riêng chỉ trả mã và tên**, gác bằng `bom.read`, để người Sản xuất không cần quyền xem hồ sơ nhà cung cấp (tài khoản ngân hàng, điều khoản) |

Hai khóa mới khai đủ các sổ đăng ký theo skill *them-entity-moi*; phạm vi khai `PUBLIC`.

**Nhật ký:**

| Việc | Ghi ở đâu |
|---|---|
| Tạo, sửa, ngưng, đổi trạng thái (giá trị cũ và mới) | Bộ theo dõi thay đổi sẵn có (`core/change_tracker.py`) cho cả 12 bảng mới |
| Hành động kèm ghi chú (đổi trạng thái, duyệt cặp mã, chuyển bản định mức sang hiệu lực) | `core/audit.py`, truyền ghi chú vào |
| **Xem** định mức có dòng nguyên liệu, phụ gia (công thức phối) | `core/audit.py`, hành động *xem*, ghi người, lúc, bản định mức |
| Xuất tệp định mức, danh mục | Nhật ký xuất tệp sẵn có |

**Nhiều công ty:** danh mục dùng **chung cho mọi công ty trong holding**; không bảng nào lọc theo công ty. Cột công ty chỉ có
ở chỗ dữ liệu thật sự thuộc một công ty: `tab_bom.company_id` (bộ định mức thuế), `tab_legal_name.invoice_in_company_id`,
`tab_legal_document.holder_company_id`.

## 10. Chiến lược truy vấn và chỉ mục

Căn cứ: 16 báo cáo và màn tra cứu ở [02-bao-cao-va-bo-loc.md](02-bao-cao-va-bo-loc.md); mỗi chỉ mục dưới đây phục vụ ít nhất
một bộ lọc ở đó.

### 10.1 Quy mô dự kiến

| Bảng | Số dòng ban đầu | Sau ba năm (ước) |
|---|---|---|
| `tab_product` | khoảng 20.000 (7.500 đang có + 11.800 mã hàng + vật tư mới) | 40.000 |
| `tab_bom` | khoảng 5.000 | 20.000 (có phiên bản) |
| `tab_bom_line` | khoảng 30.000 | 150.000 |
| `tab_attribute_value` | khoảng 10.000 | 100.000 |
| `tab_product_supplier_code` | vài nghìn | 20.000 |
| Bốn bảng pháp lý | 400 tên, khoảng 2.000 giấy tờ | 5.000 |

Đây là dữ liệu **nhỏ**. Chiến lược: chỉ mục đúng theo bộ lọc, không phân vùng, không bảng tổng hợp, không bộ nhớ đệm riêng.
Chỉ mục thừa làm chậm ghi và nạp, nên chỉ đánh cái có bộ lọc dùng.

### 10.2 Chỉ mục

| Bảng | Chỉ mục | Phục vụ |
|---|---|---|
| `tab_product` | `(item_role, is_active, code)` | Danh sách theo loại mã, xếp theo mã, phân trang không sắp xếp lại |
| | `(item_group_id, is_active, code)` | Lọc theo phân loại |
| | `(brand_id, item_role)` | Lọc theo thương hiệu |
| | `(legal_name_id)` | Mã theo tên pháp lý; lan cảnh báo hạn |
| | `(biz_status, design_status)` | Mã chưa đủ điều kiện lên đơn |
| | FULLTEXT `(search_text)` bộ tách ngram | Ô tìm theo mã, tên, tên nhãn hiệu, không dấu |
| `tab_bom` | unique `(code)`, unique `(product_id, version_no)`, unique `(default_key)` | Tra theo mã định mức; bản mặc định |
| | `(product_id, status, is_default)` | Các bản của một mã; thẻ sản phẩm |
| | `(processor_id, status)` | Mã làm ở một nơi gia công |
| | `(status, updated_at)` | Định mức đổi trong kỳ; bản chờ duyệt |
| `tab_bom_line` | unique `(bom_id, line_no)` | Đọc các dòng của một bản |
| | `(component_id, bom_id)` | Tra ngược: mã này nằm trong định mức của những mã nào |
| | `(component_bom_id)`, `(same_as_product_id)` | Bản tầng dưới đang được ghim ở đâu; các mã cùng ruột |
| `tab_attribute_value` | unique `(source_type, source_id, attribute_id, value_option_id)` | Nạp cả bộ ô của một mã |
| | `(attribute_id, value_option_id, source_id)` | Lọc theo tính chất kiểu chọn (cổ 45), phủ truy vấn |
| | `(attribute_id, value_num, source_id)` | Lọc theo tính chất kiểu số (dung tích từ, đến) |
| `tab_item_group_attribute` | unique `(item_group_id, attribute_id)` | Bộ ô của một phân loại |
| `tab_product_supplier_code` | unique `(supplier_id, supplier_item_code, product_id, stock_condition)` | Tra ngược từ mã bên họ (dùng hai cột đầu) |
| | `(product_id, supplier_id)`, `(status)` | Mã bên họ của một mã; cặp chờ duyệt |
| `tab_legal_name` | unique `(code)`, unique `(name)`, `(biz_status, category)`, FULLTEXT `(search_text)` | Danh sách và tìm tên pháp lý |
| `tab_legal_document` | `(legal_name_id, doc_type)` | Giấy tờ của một tên |
| | `(valid_to, is_perpetual)` | Quét giấy sắp hết hạn |
| `tab_legal_name_processor` | unique `(legal_name_id, supplier_id)`, `(supplier_id)` | Nơi được phép của một tên; tên được làm ở một nơi |
| `tab_legal_name_brand` | unique `(legal_name_id, brand_id)`, `(brand_id)` | |
| `tab_unit` | `(category, is_base)` | Đơn vị cùng nhóm cho ô chọn đơn vị |

Khóa ngoài nào chưa có chỉ mục riêng thì MySQL tự tạo; không khai trùng.

### 10.3 Bảy truy vấn chính và cách chạy

| # | Truy vấn | Cách chạy | Kế hoạch mong đợi |
|---|---|---|---|
| T1 | Danh sách mã theo loại, phân loại, thương hiệu, phân trang | Lọc trên `tab_product`, xếp theo `code` trùng thứ tự chỉ mục; chỉ lấy cột của danh sách; nhãn trạng thái pháp lý lấy bằng **một** truy vấn gom hạn theo các tên pháp lý của trang đó | `ref` hoặc `range` trên chỉ mục loại mã; không sắp xếp ngoài |
| T2 | Tìm theo chữ | `MATCH(search_text) AGAINST` chế độ boolean; chuỗi ngắn hơn 2 ký tự hoặc trông như mã thì `code LIKE 'x%'` | `fulltext`; hoặc `range` trên unique `code` |
| T3 | Lọc theo tính chất (chai cổ 45, 1.000 ml, trắng) | Mỗi điều kiện một `EXISTS` trên `tab_attribute_value`; bắt đầu từ điều kiện chọn lọc nhất | `ref` trên chỉ mục tính chất, chỉ đọc chỉ mục |
| T4 | Thẻ sản phẩm của một mã (truy vấn nóng nhất, mỗi dòng yêu cầu gọi một lần) | Năm truy vấn theo khóa, không lặp theo dòng: mã theo `code` → bản mặc định theo `default_key` → các dòng theo `bom_id` kèm mã thành phần → giấy tờ theo `legal_name_id` → nơi được phép | Toàn `const`, `eq_ref`, `ref`; dưới 50 dòng đọc |
| T5 | Bung định mức nhiều tầng; kiểm vòng lặp | `WITH RECURSIVE` đi theo `component_id`, chọn bản tầng dưới bằng `component_bom_id` hoặc bản mặc định, dừng ở 10 tầng | `ref` trên `(bom_id, line_no)` mỗi tầng |
| T6 | Tra ngược vật tư dùng ở đâu | `tab_bom_line` theo `component_id`, nối `tab_bom` đang hiệu lực | `ref` trên `(component_id, bom_id)` |
| T7 | Giấy tờ sắp hết hạn và các mã bị ảnh hưởng | `tab_legal_document` theo khoảng `valid_to`, nối tên pháp lý, nối mã theo `legal_name_id` | `range` trên `(valid_to, is_perpetual)` |

### 10.4 Luật viết truy vấn

1. Danh sách **phân trang và xếp tại máy chủ**, luôn có khóa phụ `id`; ô trống xuống cuối (dùng `core/sort_order.py`).
2. Danh sách không `SELECT *`: chỉ lấy cột hiện; phần chi tiết (định mức, tính chất, giấy tờ) nạp khi mở mã.
3. Không truy vấn lặp theo dòng: gom id của một trang rồi lấy phần phụ bằng một truy vấn `IN`.
4. Lọc theo tính chất dùng `EXISTS`, không nối rồi gom nhóm.
5. Xuất tệp đọc theo lô 1.000 dòng theo khóa chính, không nạp hết vào bộ nhớ.
6. Mọi truy vấn của mục 10.3 phải qua `EXPLAIN` khi nghiệm thu: không quét cả bảng trên bảng hơn 1.000 dòng, không sắp xếp
   ngoài cho danh sách mặc định.

## 11. Ảnh hưởng tới phần đang chạy

### 11.1 Thu mua

Thêm khoảng 11.800 mã hàng, cùng bán thành phẩm và phí, vào `tab_product` sẽ làm đầy các màn Thu mua nếu không lọc. Luật:

- Các **đường đọc cũ** (danh sách sản phẩm, ô chọn mã của hai giao diện, công cụ AI tìm mã và lập nháp, số đếm trang chủ, xuất
  CSV) **mặc định chỉ trả mã có `item_role` là 0, 1, 2** (chưa phân loại, vật tư bao bì, nguyên liệu). Muốn thấy loại khác phải
  truyền tham số. Giao diện bản cũ không phải sửa.
- Màn Sản phẩm của Sản xuất truyền tham số để thấy mọi loại.
- Hợp đồng dữ liệu trả về chỉ **thêm trường**.

### 11.2 Định mức bao bì của Giá nguyên vật liệu

`tab_packaging_bom`, `tab_packaging_bom_part` đang được cụm Giá nguyên vật liệu dùng thật. Chủ dự án xác nhận 10/12: **dữ liệu
trong hai bảng này chưa chính thống, phải nhập chuẩn lại**.

**Cụm đó đang đọc và ghi thế nào** (soát mã nguồn 10/12):

- Mọi chỗ tính toán (tác động giá, tổng hợp theo sản phẩm, bảng giá, giá gần nhất, lịch sử theo sản phẩm, công cụ trợ lý) đọc
  định mức qua **năm hàm ở hai tệp**: `load_bom_rows`, `usage_by_code`, `component_codes_query` (`bom_parts_service.py`) và
  `build_bom_pairs`, `count_bom_products` (`history_product_pairs.py`). Không chỗ nào khác tự truy vấn hai bảng.
- Ghi qua ba đường: màn nhập, nhập Excel, xóa theo lô nhập.
- Cách tính đang giả định: **mỗi mã hàng một định mức; mỗi vai một mã; mỗi vai dùng đúng 1 đơn vị**; riêng nhãn dán thùng và
  thùng chia cho quy cách thùng.

**Hướng xử lý: chuyển một lần ở đúng năm hàm đọc, có công tắc, không chép dữ liệu.**

| Bước | Việc | Ai |
|---|---|---|
| 1 | Bảng định mức chung là **nơi nhập chuẩn từ đầu**. Không chép dữ liệu cũ sang, không chép ngược về, không ghi kép | Phòng Sản xuất nhập, script nạp từ sheet chuẩn |
| 2 | Giá nguyên vật liệu **tiếp tục chạy trên hai bảng cũ như hiện nay**. Không thêm tính năng mới vào màn định mức bao bì cũ | Người giữ cụm |
| 3 | Viết bản thứ hai của năm hàm đọc, lấy từ bảng chung; chọn nguồn bằng **một công tắc cấu hình** (mặc định: bảng cũ). Kết quả trả về giữ hình dạng cũ nên các màn Giá nguyên vật liệu không phải sửa; riêng định mức có nhiều dòng cùng vai cần mở rộng hàm tính chi phí `compute_product_cost` | Người giữ cụm, cùng người làm phần Sản phẩm |
| 4 | Bật công tắc trên dev, so từng màn với nguồn cũ; mã lệch xem ở báo cáo B14 của tệp 02. Lệch đã giải thích hết thì bật trên prod | Người giữ cụm, chủ dự án duyệt |
| 5 | Khóa màn nhập và nhập Excel của định mức bao bì cũ (chỉ xem); sau một kỳ chạy ổn thì bỏ hai bảng cũ, ba đường ghi và công tắc | Người giữ cụm |

**Quy tắc đọc từ bảng chung ở bước 3** (ba chỗ hai cấu trúc khác nhau):

| Khác nhau | Quy tắc |
|---|---|
| Bảng chung cho một mã **nhiều bản hiệu lực** (theo nơi làm) | Giá nguyên vật liệu lấy bản mặc định, mục đích nội bộ, nơi làm *dùng chung*; không có thì lấy bản mặc định có mã định mức nhỏ nhất. Muốn xem chi phí theo từng nơi làm là tính năng mới, làm sau |
| Bảng chung cho **nhiều dòng cùng vai** (hai nhãn) và có **lượng** từng dòng | Chi phí của vai = tổng *lượng × giá* các dòng của vai đó; dòng tính theo thùng chia cho quy cách thùng. Với định mức mỗi vai một dòng, lượng 1 thì ra đúng số cũ |
| Bảng chung có **vai ngoài năm vai bao bì** (hộp, vật tư khác, ruột, phí) | Giai đoạn chuyển chỉ đọc vai 1 đến 5 để số không đổi nghĩa. Cộng thêm hộp và vật tư khác là quyết định riêng của người giữ cụm |

**Điều kiện bật công tắc trên prod:** mọi mã hàng đang có định mức ở bảng cũ đều có bản hiệu lực ở bảng chung, hoặc được
phòng xác nhận là không còn dùng; bài kiểm của cụm Giá nguyên vật liệu xanh ở cả hai vị trí công tắc.

Trong lúc chưa bật có **hai nguồn tách rời**. Để phòng không phải nhập hai nơi: bảng cũ **đóng băng** theo dữ liệu hiện có, mọi
định mức mới và mọi sửa đổi chỉ làm ở bảng chung; vì vậy khoảng thời gian giữa bước 1 và bước 4 cần ngắn.

### 11.3 Đơn vị

Phần lớn mã đang có để trống đơn vị, và đơn vị hiện nối bằng tên. Thứ tự: gán nhóm và hệ số cho đơn vị đang có → script đề
xuất đơn vị tồn theo phân loại → Thu mua và Thiết kế soát → điền `stock_unit_id`. Trước khi xong, luật đơn vị ở dòng định mức
chỉ **cảnh báo**. Đăng ký ba cột đơn vị mới vào bộ chặn xóa đơn vị.

### 11.4 Tệp đính kèm

Bảng không đổi, nhưng phải khai thêm ở mã nguồn: loại tệp `product_image`, `product_artwork`, `product_certificate`,
`legal_scan`; chính sách cho tệp thiết kế và bản quét (PDF, ảnh, kích thước lớn hơn mức ảnh sản phẩm hiện nay); đối tượng
`legal_name`; ảnh đại diện ở danh sách chỉ lấy loại `product_image`.

### 11.5 Xóa mã, quyền giá nguyên liệu, nhà cung cấp

- Sản phẩm hiện cho xóa hẳn khi không chứng từ nào dùng. Thêm các bảng mới vào bộ đếm tham chiếu để báo *đang được dùng ở
  đâu* thay vì lỗi khóa ngoài; dòng *xóa* trong tệp nhập CSV cũng qua bộ đếm này.
- Quyền xem giá nguyên liệu đang nhận diện nguyên liệu bằng **phân loại `NL`**. Giai đoạn này giữ nguyên: mã nguyên liệu nạp
  với phân loại `NL` và `item_role = 2`; bài kiểm canh hai cột luôn khớp.
- Nhà máy riêng (`is_internal`) không hiện ở ô chọn nhà cung cấp của đơn mua hàng và công nợ.

## 12. Khác với thiết kế cũ

Ba tài liệu trước của phân hệ Mặt hàng:
[01](../../mat-hang/tai-lieu-ky-thuat/01-thuoc-tinh-theo-phan-loai.md) (02/11),
[02](../../mat-hang/tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) (05/12),
[03](../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) (07/12).

**Giữ đúng theo bản cũ:** số của `UnitCategory`, `AttributeDataType`, `SourceType`; cờ `must_be_whole`; khóa duy nhất của
giá trị tính chất; đơn vị bên nhà cung cấp trỏ bảng đơn vị; phân loại theo id; người nhập tự chọn đơn vị (07/12); ai sửa được
mã thì sửa được tính chất (02/11); không nạp dữ liệu khi chưa chốt kiến trúc (02/11).

**Thay đổi, có quyết định mới:**

| # | Thiết kế cũ | Bản này | Quyết định |
|---|---|---|---|
| 1 | Dung tích luôn là khoảng (01, 02/11) | Dung tích là **một số**; khoảng là nhãn người dùng tự tạo | Chủ dự án, 10/12 |
| 2 | Bộ thuộc tính theo phân loại, mẫu nhiều tầng, bộ riêng của từng sản phẩm (01, 02) | Một bảng nhỏ *phân loại có sẵn ô nào*; không mẫu, không bộ riêng | Chủ dự án, 09 và 10/12 |
| 3 | Thương hiệu, khách hàng là thuộc tính kiểu liên kết tới `tab_brand` (01) | Thương hiệu là **cột**, trỏ bảng thương hiệu riêng; khách hàng không nằm trên mã | Chủ dự án, 10/12 |
| 4 | Quy đổi theo mã ở `tab_product_unit`; thùng là một dòng hệ số (03) | Quy cách thùng là cột của **định mức**, đúng cách phòng đang ghi; bảng quy đổi theo mã để sau | Chủ dự án, 10/12 |
| 5 | Biến thể: cột loại, mã cha, khóa biến thể (02) | Chưa thêm cột nào; để sau | Chủ dự án, 09/12 |
| 6 | Nhóm thuộc tính, phạm vi dùng thuộc tính (02) | Chưa làm; `source_type` giữ sẵn | Chủ dự án, 09/12 |
| 7 | Nối bằng chuỗi `product_code`, không khóa ngoài vào `tab_product` (mô hình dữ liệu sản phẩm) | Bảng mới nối bằng id có khóa ngoài; bảy bảng chứng từ cũ không đổi | Chủ dự án, 09 và 10/12 |

Ba tài liệu cũ giữ làm nguồn cho các phần *để sau*; phần đã được thay ghi chú trỏ về tệp này khi kế hoạch được duyệt.

## 13. Ánh xạ từ sheet và cách nạp

Bảng từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu; kiểm kê sheet của tệp *Quản lý nhãn mác* ở
[tài liệu nghiên cứu 21](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md). Tóm tắt:

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.800 | `tab_product` (mã hàng), tính chất ruột, dòng ruột | Mã HH |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư), tính chất tách từ tên | Mã VTBB |
| Quản lý nhãn mác › DM CHAI, DM THÙNG, DM TÚINHÃN | chưa đếm | Tính chất của chai, nắp, thùng, nhãn | Mã VTBB |
| Định mức bao bì (nguồn chờ phòng chốt: *Bang chi tiet dinh muc* hay *BDM VTBB*) | khoảng 4.600 | `tab_bom`, `tab_bom_line` | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | khoảng 370 | Bốn bảng pháp lý | Tên pháp lý |
| Dữ liệu đầu vào sản xuất › khai báo mã NL, BTP; đồng bộ mã với nơi gia công | chưa đọc | `tab_product`, `tab_product_supplier_code` | Mã |
| Sổ xuất nhập tồn NL, BTP › BDM BTP | chưa nạp | `tab_bom`, `tab_bom_line` của bán thành phẩm | Mã BTP |

Hai dòng cuối nạp khi làm kho nguyên liệu; bảng đã sẵn chỗ.

Cách nạp (script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số, chạy được nhiều lần):

1. **Thứ tự:** đơn vị → thương hiệu → danh sách tính chất và bộ ô theo phân loại → nơi gia công → tên pháp lý → mã → định mức
   → giá trị tính chất → mã theo nhà cung cấp.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. Mã đã có thì cập nhật, chưa có thì tạo. Không đè ô người dùng đã sửa tay trên ERP sau lần nạp trước.
4. **Định mức nạp ở trạng thái nháp** cho tới khi phòng chốt nguồn; người phụ trách soát rồi chuyển hiệu lực.
5. **Dòng ruột** của mã hàng sinh từ danh sách tổng: lượng theo quy cách sản phẩm, mô tả theo cột nguyên liệu; chưa có mã.
6. **Thương hiệu:** ánh xạ giá trị trên sheet về mã thương hiệu bằng bảng ánh xạ do Kinh doanh xác nhận; tên khách **không**
   nạp thành thương hiệu. Nhãn, túi in riêng lấy thương hiệu và tên pháp lý của mã hàng dùng nó trong định mức.
7. **Tách tính chất từ tên vật tư:** ưu tiên cột có sẵn ở DM CHAI, DM THÙNG, DM TÚINHÃN; thiếu thì dùng mẫu chữ trên tên. Giá
   trị không chắc không ghi, đưa vào báo cáo để Thiết kế soát.
8. **Báo cáo lệch** xuất ra tệp ngoài repo: mã ở định mức không có ở danh mục; tên pháp lý không khớp; nơi gia công viết tắt
   không có; hai sheet ghi khác nhau về cùng một mã; chai và nắp lệch cổ; tính chất tách không chắc; mã thiếu đơn vị.
9. Tên mã gia công cho khách chứa tên khách: nạp như trên sheet, không đưa vào tài liệu và dữ liệu mẫu.
10. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 14. Để sau, bật lên không đổi bảng đã làm

| Phần để sau | Khi nào cần | Cách bật |
|---|---|---|
| Hàm lượng theo dòng của định mức ruột (hoạt chất, hàm lượng yêu cầu, hàm lượng thực của nguyên liệu) | Khi làm công thức phối | Bảng phụ một dòng cho mỗi dòng định mức; không đổi `tab_bom_line` |
| Duyệt định mức (người duyệt, ngày duyệt, lý do đổi, đơn đầu tiên dùng) | Khi phòng duyệt trên ERP | Thêm cột vào `tab_bom`; trạng thái *chờ duyệt* đã có số |
| Dữ liệu định mức thuế | Khi làm sổ thuế | Nạp dòng `purpose = 2`; cột đã có |
| Chính sách hao hụt theo nơi gia công, thương hiệu, nhóm vật tư | Khi tính lượng gửi và đối chiếu kho | Bảng chính sách; `loss_pct` trên dòng là số ghi đè |
| Quy tắc sinh mã theo tiền tố, mã gốc của mã hậu tố | Khi cho khai mã mới trên ERP | Bảng quy tắc; thêm cột mã gốc trên `tab_product` |
| Duyệt nhãn theo **từng nơi gia công**, tình trạng in theo nơi | Khi làm quy trình nhãn | Bảng riêng; `design_status` trên mã là số tổng hợp |
| Phụ gia che tên thật | Trước khi nạp công thức | Cột tên thật có quyền riêng |
| Một mã nhiều thương hiệu | Khi có mã dùng chung có chọn lọc | Bảng liên kết mã với thương hiệu |
| Quy đổi nhiều đơn vị theo mã (mua theo kg, tồn theo cái), mã vạch theo tầng | Khi làm kho nguyên liệu | Bảng quy đổi theo mã như thiết kế 03 |
| Biến thể; kiểu khoảng, chọn nhiều, liên kết, ngày; tính chất cho đối tượng khác | Khi bán hàng | Thêm cột loại và mã cha; các số của bộ mã đã giữ chỗ |
| Luồng hóa đơn theo mã hàng và nơi làm | Phần Pháp lý, yêu cầu sản xuất | Bảng riêng theo cặp mã và nơi làm |
| Mã thuế khác nhau theo từng công ty | Khi làm sổ thuế | Bảng mã theo công ty; `tax_code` là giá trị chung |

## 15. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Duyệt bản 0.8: tám nguyên tắc, 15 bảng, mục 9 đến 12 | Chủ dự án |
| 2 | Nguồn định mức bao bì chuẩn: sheet *Bang chi tiet dinh muc* hay *BDM VTBB* (phòng trả lời một đằng, tệp đang chạy kéo một nẻo). Đã hỏi ở vòng 2 câu 4.5 | Phòng Sản xuất |
| 3 | Định mức bao bì và định mức thành phẩm là hai chứng từ riêng (hai mã định mức) hay gộp một như bản này. Đã hỏi ở vòng 2 câu 4.6 | Phòng Sản xuất |
| 4 | Nghĩa của ô *Hình thức* trên sheet pháp lý (tự cấu thành, mua thành phẩm): theo tên pháp lý hay theo mã hàng. Đã có ở vòng 3 câu 3.1 | Phòng Sản xuất, Pháp lý |
| 5 | Bảng ánh xạ giá trị thương hiệu trên sheet về mã thương hiệu | Kinh doanh |
| 6 | Danh sách tính chất có sẵn và bộ ô của từng phân loại; danh sách lựa chọn ban đầu | Thiết kế, Điều phối VTBB |
| 7 | Hướng chuyển Giá nguyên vật liệu sang đọc định mức chung (mục 11.2): đồng ý năm bước, ba quy tắc đọc, thời điểm bật công tắc | Chủ dự án, người giữ cụm đó |
| 8 | Đầu mối soát đơn vị tồn cho các mã đang trống | Thu mua, Thiết kế |
