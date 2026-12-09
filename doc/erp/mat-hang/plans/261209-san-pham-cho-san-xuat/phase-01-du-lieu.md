# Phase 01: cơ sở dữ liệu của phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.7 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | — |

Kế hoạch: [`plan.md`](plan.md). Dữ liệu mẫu: [`mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json).

Bản 0.5 viết lại từ gốc theo góp ý của chủ dự án: các bản trước coi *thành phẩm* là một loại đặc biệt (có cột riêng, có định
mức riêng), nên không trả lời được ba câu: bán thành phẩm cũng là thứ được làm ra thì sao; vật tư, nguyên liệu cũng có tên
pháp lý, hình ảnh thì sao; chúng có định mức riêng thì sao. Bản này bỏ cách nghĩ đó.

Bản 0.6 sửa bốn điểm chủ dự án nêu: ghi rõ **cột thời gian** của mọi bảng (mục 4.0); thương hiệu bằng 0 là dùng chung; quy
cách đóng gói tách ra **bảng riêng** vì một mã có thể có nhiều quy cách (mục 4.5); định mức nối thành phần bằng **id**, không
bằng chuỗi mã (mục 4.4).

Bản 0.7 thêm chỗ chứa **quy đổi đơn vị vật lý** (cm và m, l và ml, kg và g): bảng đơn vị sẵn có thêm nhóm và hệ số (mục
4.2); định mức, tính chất và mã trỏ đơn vị bằng id.

## Mục lục

1. [Bảy nguyên tắc](#1-bảy-nguyên-tắc)
2. [Danh sách bảng](#2-danh-sách-bảng)
3. [Sơ đồ quan hệ](#3-sơ-đồ-quan-hệ)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Bốn trường hợp mẫu](#6-bốn-trường-hợp-mẫu)
7. [Tệp dữ liệu mẫu đi vào bảng nào](#7-tệp-dữ-liệu-mẫu-đi-vào-bảng-nào)
8. [Luật kiểm khi ghi](#8-luật-kiểm-khi-ghi)
9. [Bảng định mức bao bì đang chạy](#9-bảng-định-mức-bao-bì-đang-chạy)
10. [Ánh xạ từ sheet và cách nạp](#10-ánh-xạ-từ-sheet-và-cách-nạp)
11. [Để sau, bật lên không đổi bảng đã làm](#11-để-sau-bật-lên-không-đổi-bảng-đã-làm)
12. [Điều cần chốt](#12-điều-cần-chốt)

## 1. Bảy nguyên tắc

1. **Mọi mã bình đẳng.** Thành phẩm, bán thành phẩm, vật tư bao bì, nguyên liệu, phí đều là một dòng của `tab_product` và
   dùng **cùng một bộ cột**. Không có cột nào chỉ dành cho thành phẩm, không có bảng riêng cho một loại mã.
2. **Loại mã chỉ là nhãn.** `item_role` dùng để lọc danh sách và gợi ý, **không quyết định** mã được có gì. Mã nào cũng có thể
   có thương hiệu, tên pháp lý, hình ảnh, tính chất, mã bên nhà cung cấp, định mức.
3. **Vai của một mã do quan hệ quyết định, không do loại mã.** Mã là *thứ được làm ra* khi nó có định mức; là *thành phần*
   khi nó nằm trong dòng định mức của mã khác. Bán thành phẩm vừa là thứ được làm ra (phối từ nguyên liệu) vừa là thành phần
   (ruột của thành phẩm).
4. **Một bảng định mức chung, nhiều tầng.** Định mức của thành phẩm có dòng ruột; ruột có định mức riêng gồm nguyên liệu;
   một vật tư cũng có thể có định mức riêng. Cùng hai bảng cho mọi trường hợp.
5. **Thông tin không của riêng mã thì không nằm trên mã.** Lượng ruột là dòng của định mức. Nơi gia công nằm trên định mức
   (làm ở đâu) và trên tên pháp lý (nơi nào được phép); nơi làm thật chọn trên từng yêu cầu sản xuất.
6. **Cột thật cho thứ để tính hoặc để nối; tính chất cho thứ mô tả.** Thêm một tính chất mới (cổ chai, số lớp carton) là thêm
   dòng dữ liệu, không thêm cột.
7. **Bảng mới nối bằng id**, có chép thêm `product_code` để đọc và để nối với các chứng từ cũ đang nối bằng chuỗi mã.
   **Giữ luật chung của ERP:** `product_code` không đổi, không tái dùng; loại và trạng thái
   là `SMALLINT` + `IntEnum`; đổi bảng bằng migration; không đặt cột giá lên sản phẩm; không thêm bảng biến thể bên dưới.

## 2. Danh sách bảng

**14 bảng làm ở giai đoạn này: 3 bảng đã có (thêm cột) và 11 bảng mới.** Dùng lại nguyên trạng 4 bảng.

| Cụm | Bảng | Đã có hay mới | Một dòng là gì |
|---|---|---|---|
| **1. Mã** | `tab_product` | Đã có, thêm 9 cột | Một mã, bất kể loại |
| | `tab_unit` | Đã có, thêm 4 cột | Một đơn vị, kèm nhóm và hệ số quy đổi (1 l = 1000 ml) |
| | `tab_product_pack` | Mới | Một quy cách đóng gói của một mã (thùng 20 chai, bao 25 kg) |
| **2. Định mức** | `tab_bom` | Mới | Một bản định mức của một mã: làm ra mã đó cần những gì |
| | `tab_bom_line` | Mới | Một thành phần của định mức: mã nào, bao nhiêu |
| **3. Tính chất** | `tab_attribute` | Mới | Một tính chất (cổ chai, màu sắc, dài) |
| | `tab_attribute_option` | Mới | Một lựa chọn của tính chất kiểu chọn (cổ 45, màu trắng) |
| | `tab_attribute_value` | Mới | Một giá trị của một mã (mã CHT0151, cổ chai = 45) |
| **4. Nhà cung cấp** | `tab_supplier` | Đã có, thêm 2 cột | Một nhà cung cấp; có cờ là nơi gia công |
| | `tab_product_supplier_code` | Mới | Một cặp mã của mình với mã bên họ |
| **5. Pháp lý** | `tab_legal_name` | Mới | Một tên pháp lý (tên đăng ký) |
| | `tab_legal_document` | Mới | Một giấy tờ có hạn của tên pháp lý |
| | `tab_legal_name_processor` | Mới | Một nơi gia công được phép sản xuất tên đó |
| | `tab_legal_name_brand` | Mới | Một thương hiệu được dùng tên đó |

**Dùng lại, không sửa:**

| Bảng | Dùng làm gì |
|---|---|
| `tab_file`, `tab_file_link` | **Hình ảnh và tệp của mọi mã** (hình sản phẩm, tệp thiết kế nhãn, giấy chứng nhận). Đã có sẵn, nối theo `entity` + `entity_id`, có thứ tự hiện |
| `tab_brand` | Thương hiệu |
| `tab_item_group` | Phân loại (Chai, Nhãn, Thuốc trừ bệnh) |

**Không sửa ở giai đoạn này:** `tab_packaging_bom`, `tab_packaging_bom_part` (định mức bao bì của cụm Giá nguyên vật liệu đang
chạy thật). Quan hệ với bảng định mức chung ở mục 9.

## 3. Sơ đồ quan hệ

```mermaid
erDiagram
    tab_unit ||--o{ tab_product : "đơn vị tồn"
    tab_unit ||--o{ tab_bom_line : "đơn vị của lượng"
    tab_unit ||--o{ tab_attribute : "đơn vị của tính chất"
    tab_product ||--o{ tab_product_pack : "quy cách đóng gói"
    tab_product ||--o{ tab_bom : "được làm ra theo"
    tab_bom ||--o{ tab_bom_line : "gồm"
    tab_product ||--o{ tab_bom_line : "là thành phần"
    tab_supplier ||--o{ tab_bom : "nơi làm"
    tab_product ||--o{ tab_attribute_value : "tính chất"
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute ||--o{ tab_attribute_option : "lựa chọn"
    tab_product ||--o{ tab_product_supplier_code : "mã bên họ"
    tab_supplier ||--o{ tab_product_supplier_code : ""
    tab_brand ||--o{ tab_product : "thương hiệu"
    tab_legal_name ||--o{ tab_product : "tên pháp lý"
    tab_legal_name ||--o{ tab_legal_document : "giấy tờ"
    tab_legal_name ||--o{ tab_legal_name_processor : "nơi được phép"
    tab_supplier ||--o{ tab_legal_name_processor : ""
    tab_legal_name ||--o{ tab_legal_name_brand : ""
    tab_brand ||--o{ tab_legal_name_brand : ""
    tab_product ||--o{ tab_file_link : "hình, tệp"
    tab_file ||--o{ tab_file_link : ""
```

Điểm chính: `tab_product` nối với `tab_bom` **hai lần**. Một lần là thứ được làm ra (đầu định mức), một lần là thành phần
(dòng định mức). Nhờ vậy định mức xếp được nhiều tầng mà không cần bảng riêng cho từng loại mã.

## 4. Chi tiết từng bảng

### 4.0 Cột có ở mọi bảng

**Cả 11 bảng mới đều có năm cột chuẩn của ERP** (`AuditMixin` trong `core/base_model.py`); các bảng dưới không lặp lại:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| id | BIGINT, tự tăng | Khóa chính |
| created_at | DATETIME | Lúc tạo dòng, máy chủ tự ghi |
| created_by | BIGINT | Người tạo |
| updated_at | DATETIME | Lúc sửa gần nhất, máy chủ tự ghi |
| updated_by | BIGINT | Người sửa gần nhất |

`tab_product` và `tab_supplier` đã có sẵn năm cột này. Ngoài ra còn các **mốc thời gian nghiệp vụ** ghi ở từng bảng:

| Bảng | Cột thời gian nghiệp vụ |
|---|---|
| `tab_bom` | `valid_from`, `valid_to` (khoảng hiệu lực của phiên bản) |
| `tab_legal_document` | `valid_from`, `valid_to` (hạn giấy tờ) |
| `tab_product_supplier_code` | `approved_at`, `approved_by` (lúc duyệt cặp mã) |
| `tab_product` | `status_changed_at` (lần đổi trạng thái gần nhất) |

Ai đổi gì, lúc nào, giá trị cũ và mới ghi ở nhật ký thao tác chung (`core/audit.py`), không lặp vào từng bảng.

Quy ước khác: số lượng của định mức `DECIMAL(18,6)`; chuỗi nhận từ người dùng có `max_length` ở schema.

### 4.1 `tab_product` (đã có, thêm 9 cột)

Cột đang có, giữ nguyên: `code`, `name`, `invoice_name`, `legal_name` (chữ), `item_group`, `unit`, `hh_code`, `hh_name`,
`specs`, `is_active`.

Cột thêm, **mã nào cũng dùng được**, để trống hoặc 0 khi không áp dụng:

| Cột | Kiểu | Nghĩa | Ví dụ |
|---|---|---|---|
| item_role | SMALLINT, mặc định 0 | Loại mã, chỉ là nhãn (`ItemRole`) | 4 thành phẩm, 1 vật tư bao bì |
| brand_id | BIGINT, mặc định 0 | Thương hiệu của mã; **0 là dùng chung** | Mã hàng, nhãn in riêng: ghi thương hiệu. Bán thành phẩm, chai, nắp, thùng dùng chung: 0 |
| legal_name_id | BIGINT, mặc định 0 | Tên pháp lý mã này mang | Mã hàng, ruột và nhãn của nó cùng trỏ *Mekongvil 5SC* |
| biz_status | SMALLINT, mặc định 1 | Trạng thái kinh doanh, sử dụng (`ProductBizStatus`) | Đang dùng, tạm ngưng, ngưng |
| design_status | SMALLINT, mặc định 0 | Trạng thái thiết kế, in ấn (`ProductDesignStatus`); 0 là không áp dụng | Nhãn: nơi gia công đã duyệt |
| legal_status | SMALLINT, mặc định 0 | Trạng thái pháp lý (`ProductLegalStatus`); 0 là không áp dụng. Tự tính khi mã đã gắn tên pháp lý có giấy tờ; chưa gắn thì người phụ trách tự chuyển | Đủ pháp lý |
| status_note | VARCHAR(500) | Ghi chú của lần đổi trạng thái gần nhất | |
| status_changed_at | DATETIME NULL | Lúc đổi trạng thái gần nhất | |
| stock_unit_id | BIGINT, mặc định 0 | **Đơn vị tồn** của mã, trỏ `tab_unit`. Cột chữ `unit` đang có giữ nguyên và đồng bộ khi lưu. Khóa đổi khi mã đã có tồn hoặc biến động kho | Chai, Cái, kg |
| design_note | VARCHAR(500) | Lưu ý về thiết kế, in ấn | Chỉnh nhãn in lại từ một mã cũ |

Chỉ mục thêm: `(item_role, is_active, code)`, `(brand_id)`, `(legal_name_id)`.

Ghi chú:

- **Quy cách đóng gói không nằm trên bảng này**: một mã có thể có nhiều quy cách, xem bảng 4.5.
- Thương hiệu trên mã khác với thương hiệu **sở hữu tồn kho**: chai dùng chung (`brand_id = 0`) vẫn được kho ghi tồn theo
  từng thương hiệu; chiều đó thuộc khóa tồn của phần Kho, không thuộc bảng sản phẩm.
- **Mã hàng (mã HH) trở thành dòng thật** của bảng này. Hiện mã HH mới chỉ là chuỗi ở cột `hh_code`; cột đó giữ nguyên.
- **Hình ảnh không có cột**: dùng `tab_file_link` với `entity = 'product'`, `doc_type` phân biệt *hình sản phẩm*, *tệp thiết
  kế*, *giấy chứng nhận*.
- Cột chữ `legal_name` đang có giữ làm tên gõ trên sheet, để đối chiếu khi `legal_name_id` chưa gắn được.
- Nhật ký đổi trạng thái ghi vào bảng nhật ký thao tác chung (`core/audit.py`).
- Hợp đồng dữ liệu trả cho Thu mua chỉ **thêm trường**. Ô chọn mã ở yêu cầu mua hàng **không tự lọc bỏ** loại mã nào (thành
  phẩm cũng có khi mua nguyên chiếc); lọc theo `item_role` là lựa chọn của người dùng.

### 4.2 `tab_unit` (đã có, thêm 4 cột): đơn vị và quy đổi vật lý

Đây là chỗ chứa quy đổi **cm và m, l và ml, kg và g**. Bảng đang có `code`, `name`, `is_active`. Thêm:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| category | SMALLINT, mặc định 0 | Nhóm đơn vị (`UnitCategory`): đếm, khối lượng, thể tích, chiều dài, đóng gói |
| symbol | VARCHAR(25) | Ký hiệu hiện trên màn: ml, l, kg, cm |
| factor_to_base | DECIMAL(24,10) NULL | 1 đơn vị này bằng bao nhiêu **đơn vị gốc của nhóm**. Để trống với nhóm đếm và đóng gói |
| is_base | BOOL | Đơn vị gốc của nhóm; mỗi nhóm vật lý đúng một đơn vị gốc |

Dữ liệu ban đầu (nạp bằng script):

| Mã | Ký hiệu | Nhóm | Hệ số về gốc | Là gốc |
|---|---|---|---|---|
| G | g | Khối lượng | 1 | Có |
| KG | kg | Khối lượng | 1.000 | |
| TAN | tấn | Khối lượng | 1.000.000 | |
| ML | ml | Thể tích | 1 | Có |
| L | l | Thể tích | 1.000 | |
| MM | mm | Chiều dài | 1 | Có |
| CM | cm | Chiều dài | 10 | |
| M | m | Chiều dài | 1.000 | |
| CAI | cái | Đếm | (trống) | |
| CHAI | chai | Đóng gói | (trống) | |
| THUNG | thùng | Đóng gói | (trống) | |

- **Đổi giữa hai đơn vị cùng nhóm:** `số đích = số nguồn × hệ số nguồn ÷ hệ số đích`. Ví dụ 435 g ra kg: 435 × 1 ÷ 1.000 =
  0,435 kg; 28 cm ra mm: 28 × 10 ÷ 1 = 280 mm. Thêm một đơn vị mới (gallon, tạ) là thêm **một dòng**, không sửa phần mềm.
- **Khác nhóm thì không tự đổi** (kg sang l cần tỷ trọng; cái sang kg cần khối lượng một cái). Cần thì khai theo từng mã ở
  bảng quy cách đóng gói (mục 4.5) hoặc ghi lượng theo đúng đơn vị tồn của mã.
- **Hai tầng quy đổi, hai bảng:** quy đổi vật lý dùng chung toàn hệ nằm ở đây; quy đổi riêng của từng mã (1 thùng = 20
  chai, 1 bao = 25 kg) nằm ở `tab_product_pack`. Nhóm *đóng gói* không có hệ số chung vì thùng mã này 20, mã kia 40.
- Hệ số đã có dữ liệu dùng thì không sửa; ghi sai thì ngưng đơn vị đó và tạo đơn vị mới.

### 4.3 `tab_bom` (mới): bản định mức của một mã

Trả lời câu: *để làm ra mã này cần những gì*. Mã nào cũng có thể có định mức.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài, chỉ mục | Mã được làm ra. **Đây là khóa nối** |
| product_code | VARCHAR(50), chỉ mục | Bản chép mã, để đọc và để nối với chứng từ cũ đang nối bằng chuỗi mã |
| version_no | INT, mặc định 1 | Số phiên bản. Đổi thành phần thì lập phiên bản mới, không sửa đè bản đang hiệu lực |
| status | SMALLINT | `BomStatus`: 1 nháp · 2 hiệu lực · 3 hết hiệu lực |
| base_qty | DECIMAL(18,4), mặc định 1 | Định mức tính cho bao nhiêu đơn vị của mã được làm ra |
| base_unit | VARCHAR(25) | Đơn vị của `base_qty`, chép từ đơn vị của mã lúc lập |
| processor_id | BIGINT, mặc định 0 | Nơi làm theo định mức này (nhà máy đóng hàng, nơi phối); 0 là chưa ghi. Trỏ `tab_supplier` |
| valid_from | DATE NULL | Ngày bắt đầu hiệu lực |
| valid_to | DATE NULL | Ngày hết hiệu lực; hệ thống ghi khi phiên bản sau thay thế |
| note | VARCHAR(500) | |
| import_batch_id | BIGINT, mặc định 0 | Lô nhập đã tạo hoặc sửa dòng này |

- Unique `(product_id, version_no)`.
- Mỗi mã **tối đa một** bản ở trạng thái *hiệu lực* (kiểm ở service).
- `base_qty` cho phép hai cách ghi quen dùng: thành phẩm ghi cho **1 chai**, ruột ghi cho **1.000 kg**.

### 4.4 `tab_bom_line` (mới): thành phần của định mức

| Cột | Kiểu | Nghĩa |
|---|---|---|
| bom_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng |
| line_role | SMALLINT | Vai của dòng trong định mức (`BomLineRole`): ruột, bao bì chứa, nắp, nhãn, thùng, nguyên liệu, phí... |
| component_id | BIGINT NULL, khóa ngoài | Mã thành phần, **là bất kỳ mã nào** trong `tab_product`. **Đây là khóa nối.** Để trống (NULL) khi thành phần chưa có mã |
| component_code | VARCHAR(50), mặc định rỗng | Bản chép mã của thành phần, để đọc và xuất tệp; hệ thống tự ghi theo `component_id` |
| component_text | VARCHAR(255) | Mô tả khi chưa có mã, hoặc ghi chú công thức (*Nước vàng - Dòng V1*) |
| qty | DECIMAL(18,6) | Lượng cần, tính theo `qty_basis` |
| qty_basis | SMALLINT, mặc định 1 | `BomQtyBasis`: 1 cho `base_qty` đơn vị đầu ra · 2 cho **một kiện đóng gói** (thùng, bao). Dòng thùng và nhãn dán thùng dùng 2: một thùng cần 1 vỏ thùng, dù thùng 20 hay thùng 24 |
| unit_id | BIGINT | Đơn vị của `qty`, trỏ `tab_unit`; mặc định là đơn vị tồn của mã thành phần |
| loss_pct | DECIMAL(5,2), mặc định 0 | Hao hụt cho phép, % |
| supplied_by | SMALLINT, mặc định 0 | Bên lo thành phần này (`BomSupplier`): chưa ghi · bên mình · khách · nơi gia công |
| same_as_product_id | BIGINT NULL, chỉ mục | Chỉ dòng ruột chưa có mã: mã hàng có **cùng ruột** |
| note | VARCHAR(255) | |

- Unique `(bom_id, line_no)`.
- Chỉ mục `(component_id, line_role, bom_id)`: tra ngược *mã này đang nằm trong định mức của những mã nào*.
- **Vì sao nối bằng id:** có ràng buộc khóa ngoài nên không trỏ tới mã không tồn tại; nối nhanh và chỉ mục nhỏ hơn chuỗi;
  kiểm vòng lặp nhiều tầng chạy trên số. Bản chép `component_code` không lệch được vì `product_code` không bao giờ đổi. Tệp
  nhập và tệp dữ liệu mẫu vẫn ghi **mã** (id khác nhau giữa máy thử và máy thật); script đổi mã thành id lúc nạp.
- Một vai có nhiều dòng được (hai nhãn, ba vật tư khác); không ràng buộc mỗi vai một dòng.
- Lượng của dòng ghi theo `unit_id` của dòng. Trước khi trừ kho, phép tính **đổi về đơn vị tồn của mã thành phần** bằng hệ số
  ở `tab_unit` (mục 4.2). Ví dụ ruột tồn theo kg, định mức ghi 435 g thì trừ 0,435 kg. Đơn vị của dòng phải **cùng nhóm**
  với đơn vị tồn của mã thành phần; khác nhóm thì chặn lưu.

### 4.5 `tab_product_pack` (mới): quy cách đóng gói của một mã

Một mã có **nhiều** quy cách đóng gói; một dòng là mặc định. Mã nào cũng khai được: mã hàng đóng thùng, chai rỗng đóng kiện,
nguyên liệu đóng bao, phuy.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài, chỉ mục | Mã được đóng gói |
| name | VARCHAR(100) | Tên hiện trên màn: *Thùng 20 chai*, *Bao 25 kg* |
| pack_unit | VARCHAR(25) | Tên kiện: Thùng, Kiện, Bao, Phuy |
| qty_per_pack | DECIMAL(18,4) | Một kiện chứa bao nhiêu đơn vị của mã |
| pack_product_id | BIGINT NULL | Mã vật tư làm vỏ kiện (mã thùng), nếu có |
| is_default | BOOL | Quy cách điền sẵn trên chứng từ; mỗi mã đúng một dòng mặc định |
| is_active | BOOL | Ngưng dùng thay cho xóa |
| note | VARCHAR(255) | |

- Unique `(product_id, name)`.
- **Trên chứng từ** (yêu cầu sản xuất, phiếu kho): phần mềm điền sẵn quy cách mặc định; người dùng chọn quy cách khác của
  mã hoặc **gõ tay số lượng một kiện của lần đó**. Dòng chứng từ lưu: quy cách đã chọn (nếu có), số lượng một kiện lần này,
  số kiện, số lẻ, và **tổng theo đơn vị của mã**. Kho và các phép tính chỉ dùng tổng.
- **Định mức đi theo quy cách thật:** dòng thùng và nhãn dán thùng ghi `qty_basis = 2` (một thùng cần một vỏ thùng), nên
  số vỏ thùng cần = số kiện của chứng từ, đúng cả khi lần đó đóng khác quy cách mặc định.
- Hiện tên mã hàng trên sheet có sẵn quy cách thùng (*... - 1L - 20*), tức phòng đang tách **mỗi quy cách một mã hàng**;
  nạp dữ liệu thì mỗi mã hàng có một dòng quy cách mặc định. Bảng này cho phép nhiều quy cách khi phòng cần.
- Đây cũng là chỗ mở rộng thành quy đổi nhiều đơn vị sau này (mục 11).

### 4.6 `tab_attribute`, `tab_attribute_option`, `tab_attribute_value` (mới)

`tab_attribute`: danh sách tính chất.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | `co_chai`, `dung_tich`, `mau_sac` |
| name | VARCHAR(100) | Tên hiện trên màn: Cổ chai, Dung tích, Màu sắc |
| data_type | SMALLINT | `AttributeDataType`: 1 chữ · 2 số · 3 chọn · 4 có / không |
| unit_id | BIGINT, mặc định 0 | Đơn vị **lưu** của tính chất kiểu số, trỏ `tab_unit` (dung tích lưu theo ml, kích thước theo mm, trọng lượng theo g). Màn hiện ký hiệu của đơn vị này sau ô số |
| suggest_for | VARCHAR(255) | Phân loại hay dùng tính chất này; chỉ để màn gợi ý sẵn ô khi tạo mã, không ràng buộc |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |

`tab_attribute_option`: `attribute_id`, `code` (cố định), `label` (sửa được), `sort_order`, `is_active`. Unique
`(attribute_id, code)`.

`tab_attribute_value`: giá trị của từng mã.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type | SMALLINT, mặc định 1 | 1 là sản phẩm. Để sẵn cho đối tượng khác sau này (nhà cung cấp, thương hiệu) |
| source_id | BIGINT | id của mã |
| attribute_id | BIGINT | |
| value_text | VARCHAR(500) | Kiểu chữ |
| value_num | DECIMAL(18,4) | Kiểu số, luôn theo đơn vị lưu của tính chất, nên lọc và so được giữa các mã; kiểu có / không ghi 0 hoặc 1 |
| value_option_id | BIGINT, mặc định 0 | Kiểu chọn |

Unique `(source_type, source_id, attribute_id)`. Chỉ mục `(attribute_id, value_num)`, `(attribute_id, value_option_id)` để
lọc danh sách. Tệp nhập ghi đơn vị khác đơn vị lưu (28 cm trong khi lưu theo mm) thì script đổi bằng hệ số của `tab_unit`
trước khi ghi. Mã nào có dòng giá trị thì có ô đó; không có bảng *bộ theo phân loại*.

### 4.7 `tab_supplier` (đã có, thêm 2 cột) và `tab_product_supplier_code` (mới)

`tab_supplier` thêm `is_processor` BOOL (là nơi gia công) và `is_internal` BOOL (nhà máy riêng của DEGO). Cột `code` vốn là
tên viết tắt, khớp sheet danh mục nơi sản xuất.

`tab_product_supplier_code`: mã của mình ứng với mã bên nhà cung cấp hoặc nơi gia công. **Mã nào cũng khai được.**

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, chỉ mục | |
| supplier_id | BIGINT | |
| supplier_item_code | VARCHAR(100) | Mã bên họ |
| supplier_item_name | VARCHAR(255) | Tên bên họ, tên trên hóa đơn của họ |
| supplier_unit | VARCHAR(25) | Đơn vị bên họ |
| conversion_factor | DECIMAL(18,6), mặc định 1 | 1 đơn vị bên họ bằng bao nhiêu đơn vị của mình |
| is_default | BOOL | |
| status | SMALLINT | `SupplierCodeStatus`: 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| approved_at, approved_by | DATETIME NULL, BIGINT | Lúc duyệt và người duyệt cặp mã |
| note | VARCHAR(500) | |

Unique `(supplier_id, supplier_item_code, product_id)`; chỉ mục `(supplier_id, supplier_item_code)` để tra ngược.

### 4.8 Bốn bảng pháp lý (mới)

Tên pháp lý là **một hồ sơ dùng chung**: nhiều mã cùng trỏ một tên (mã hàng, ruột của nó, nhãn in tên đó, nguyên liệu có
đăng ký riêng).

`tab_legal_name`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | Sinh từ tên: chữ hoa, bỏ dấu, nối gạch |
| name | VARCHAR(255), unique | |
| category | VARCHAR(50) | Thuốc BVTV, Phân bón, Chế phẩm, Nguyên liệu |
| active_ingredient | VARCHAR(500) | Công thức pháp lý (hoạt chất, hàm lượng) |
| biz_status | SMALLINT | `LegalBizStatus` |
| ownership_type | SMALLINT | `LegalOwnership` |
| supply_mode | SMALLINT | `LegalSupplyMode` |
| document_url | VARCHAR(500) | Đường dẫn thư mục hồ sơ |
| note | VARCHAR(500) | |
| is_active | BOOL | |

`tab_legal_document`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_name_id | BIGINT, chỉ mục | |
| doc_type | SMALLINT | `LegalDocType` |
| doc_no | VARCHAR(100) | |
| valid_from, valid_to | DATE NULL | Chỉ mục `valid_to` để quét cảnh báo |
| holder_name | VARCHAR(255) | Đơn vị đứng tên |
| counterparty_name | VARCHAR(255) | Bên còn lại (ủy quyền, hợp đồng) |
| note | VARCHAR(500) | |

Cảnh báo hạn **không lưu**, tính lúc đọc: *Còn hạn* khi còn trên 180 ngày, *Sắp hết hạn* khi còn từ 0 đến 180 ngày, *Hết
hạn* khi đã qua, *Chưa có* khi thiếu ngày. Ngưỡng để ở cấu hình. Bản quét của giấy tờ đính bằng `tab_file_link`.

`tab_legal_name_processor`: `legal_name_id`, `supplier_id`, `relation_type` (`LegalRelation`), `invoice_flow` VARCHAR(255),
`note`. Unique `(legal_name_id, supplier_id)`.

`tab_legal_name_brand`: `legal_name_id`, `brand_id`. Unique cặp này.

## 5. Bộ mã

Khai ở `backend/app/core/status_catalog.py` + `code_sets.py`, sinh bản TypeScript bằng `gen_status_ts.py`. Nhãn tiếng Việt
là đề xuất.

| Bộ mã | Giá trị |
|---|---|
| `ItemRole` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `ProductBizStatus` | 1 đang dùng · 2 tạm ngưng · 3 ngưng |
| `ProductDesignStatus` | 0 không áp dụng · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 đã duyệt · 4 cần in lại |
| `ProductLegalStatus` | 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ pháp lý · 3 sắp hết hạn · 4 hết hạn |
| `BomStatus` | 1 nháp · 2 hiệu lực · 3 hết hiệu lực |
| `BomLineRole` | 1 bao bì chứa (chai, can, xô, túi) · 2 nắp · 3 nhãn · 4 nhãn dán thùng · 5 thùng · 6 hộp · 7 vật tư khác · 8 ruột (bán thành phẩm) · 9 nguyên liệu · 10 phụ gia · 11 phí gia công |
| `BomSupplier` | 0 chưa ghi · 1 bên mình · 2 khách · 3 nơi gia công |
| `BomQtyBasis` | 1 theo đơn vị đầu ra · 2 theo một kiện đóng gói |
| `UnitCategory` | 0 chưa phân nhóm · 1 đếm · 2 khối lượng · 3 thể tích · 4 chiều dài · 5 đóng gói |
| `AttributeDataType` | 1 chữ · 2 số · 3 chọn · 4 có / không |
| `SupplierCodeStatus` | 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| `LegalBizStatus` | 1 đang kinh doanh · 2 tạm ngưng · 3 ngưng |
| `LegalOwnership` | 0 chưa ghi · 1 sở hữu · 2 thuê tên độc quyền · 3 thuê tên đại trà · 4 độc quyền phân phối |
| `LegalSupplyMode` | 0 chưa ghi · 1 tự cấu thành · 2 mua thành phẩm |
| `LegalDocType` | 1 ủy quyền · 2 giấy đăng ký, lưu hành · 3 chứng nhận hợp quy · 4 công bố hợp quy · 5 thông báo tiếp nhận hợp quy · 6 hợp đồng nội bộ |
| `LegalRelation` | 1 sở hữu · 2 thuê tên · 3 độc quyền phân phối · 4 phân phối |

`BomLineRole` 1 đến 5 **trùng số** với `PackagingRole` đang chạy (chai, nắp, nhãn, nhãn dán thùng, thùng), để chuyển dữ liệu
định mức bao bì sang không phải đổi mã vai.

## 6. Bốn trường hợp mẫu

Cùng một cấu trúc trả lời cả bốn. Dữ liệu ở tệp mẫu; mã có số 9 đứng đầu phần số là dữ liệu giả.

### 6.1 Thành phẩm HH5036

| Bảng | Dòng |
|---|---|
| `tab_product` | HH5036; loại mã thành phẩm; thương hiệu IDA Global; tên pháp lý Mekongvil 5SC; đơn vị Chai |
| `tab_product_pack` | *Thùng 20 chai*: 20 chai một thùng, vỏ thùng THC0078, mặc định |
| `tab_bom` | HH5036, phiên bản 1, hiệu lực, tính cho 1 Chai, nơi làm Hà Long |
| `tab_bom_line` | Ruột: 1 l, chưa có mã, *Nước vàng - Dòng V1*, cùng ruột với HH5103 · Chai CHT0151: 1 · Nắp NAP0157: 1 · Nhãn NHG5036: 1 · Nhãn dán thùng NHG5036: 1 **cho một thùng** · Thùng THC0078: 1 **cho một thùng** |
| `tab_attribute_value` | Dạng ruột: nước · Màu ruột: vàng |
| `tab_file_link` | Hình sản phẩm |

### 6.2 Bán thành phẩm cũng là thứ được làm ra (BTPR9001, giả)

| Bảng | Dòng |
|---|---|
| `tab_product` | BTPR9001; loại mã bán thành phẩm; thương hiệu 0 (dùng chung); **cùng tên pháp lý** Mekongvil 5SC; đơn vị Kg |
| `tab_bom` | BTPR9001, phiên bản 1, tính cho **1.000 Kg**, nơi làm Hà Long |
| `tab_bom_line` | Nguyên liệu NLT9001: 52,6 kg, bên mình lo · Nguyên liệu NLT9002: 947,4 kg, nơi gia công lo · Phí gia công PPT9001: 1.000 kg |

Khi ruột đã có mã, dòng ruột của HH5036 ghi `component_id` trỏ BTPR9001. Lúc đó có **hai tầng**: HH5036 cần 1 l ruột
BTPR9001; BTPR9001 cần nguyên liệu. Không thêm bảng, không đổi cột.

### 6.3 Vật tư bao bì có thương hiệu, tên pháp lý, hình ảnh (NHG5036)

| Bảng | Dòng |
|---|---|
| `tab_product` | NHG5036; loại mã vật tư bao bì; **thương hiệu IDA Global** (nhãn riêng của thương hiệu); **tên pháp lý Mekongvil 5SC** (nhãn in tên đó); trạng thái thiết kế *đã duyệt* |
| `tab_attribute_value` | Chất liệu: giấy cán bóng · Dài 28 cm · Rộng 13 cm · Mép dán 1,5 cm |
| `tab_file_link` | Tệp thiết kế nhãn |
| `tab_product_supplier_code` | Mã bên nhà in, mã bên nơi gia công |
| `tab_bom` (nếu cần) | Vật tư ghép từ thứ khác (bộ chai kèm nắp, túi cắt từ cuộn màng) thì lập định mức cho chính mã vật tư đó |

Giấy tờ của tên pháp lý sắp hết hạn thì **mọi mã trỏ tên đó** cùng được báo: mã hàng, ruột, nhãn.

### 6.4 Nguyên liệu (NLT9001, giả)

Một dòng `tab_product` loại mã nguyên liệu; hai dòng `tab_product_pack` (*Bao 25 kg* mặc định, *Phuy 200 kg*); có thể gắn tên pháp lý riêng (giấy phép, hợp quy
của nguyên liệu), đính giấy chứng nhận bằng `tab_file_link`, khai mã bên nhà cung cấp. Nguyên liệu pha sẵn từ nguyên liệu khác
thì lập định mức cho nó như mục 6.2.

## 7. Tệp dữ liệu mẫu đi vào bảng nào

Khóa trong JSON trùng tên cột.

| Khối trong JSON | Vào bảng | Khóa để nối | Ghi chú |
|---|---|---|---|
| `units` | `tab_unit` | `code` | Nhóm, ký hiệu, hệ số về đơn vị gốc |
| `products` | `tab_product` | `code` | Mọi loại mã cùng một bộ khóa; `brand`, `legal_name_code`, `stock_unit` đổi thành id |
| `product_packs` | `tab_product_pack` | `product_code` + `name` | `pack_product_code` đổi thành id |
| `boms` | `tab_bom`, `tab_bom_line` | `product_code` + `version_no`; `component_code` | Tệp ghi **mã**; script đổi `product_code`, `component_code`, `same_as_product_code`, `processor_code` thành id lúc nạp |
| `attributes` | `tab_attribute`, `tab_attribute_option` | `code` | `options` tách thành các dòng lựa chọn |
| `attribute_values` | `tab_attribute_value` | `product_code` + mã tính chất | |
| `supplier_codes` | `tab_product_supplier_code` | `product_code` + `supplier_code` | |
| `files` | `tab_file`, `tab_file_link` (đã có) | `product_code` | |
| `legal_names` | `tab_legal_name`, `tab_legal_document`, `tab_legal_name_processor`, `tab_legal_name_brand` | `code` | `documents`, `processors`, `brands` là ba bảng con |
| `processors` | `tab_supplier` | `code` | Chỉ bật cờ, không tạo trùng nhà cung cấp đã có |
| `production_card_example` | Không lưu | | Kết quả ghép từ các bảng trên khi tra một mã |
| `column_mapping` | Không lưu | | Hướng dẫn cho script nạp |

## 8. Luật kiểm khi ghi

**Định mức**

1. Mã được làm ra và mã thành phần đều là mã đang dùng trong `tab_product`; `component_id` để trống thì `component_text`
   phải có nội dung.
2. **Không vòng lặp:** một mã không được nằm trong định mức của chính nó, trực tiếp hay qua nhiều tầng. Kiểm khi lưu, giới
   hạn độ sâu 10 tầng.
3. Mỗi mã tối đa một bản *hiệu lực*. Sửa thành phần của bản hiệu lực thì hệ thống lập phiên bản mới ở trạng thái *nháp*; chuyển
   *hiệu lực* thì bản cũ sang *hết hiệu lực*. Chứng từ đã lập giữ phiên bản đã dùng.
4. `qty` lớn hơn 0; `base_qty` lớn hơn 0; `loss_pct` từ 0 đến 100.
5. Dòng thùng và nhãn dán thùng tự đề xuất `qty = 1`, `qty_basis = 2` (cho một kiện); mã vỏ thùng gợi ý theo
   `pack_product_id` của quy cách mặc định.
6. `processor_id` phải là nhà cung cấp có `is_processor`. Mã đã gắn tên pháp lý mà nơi làm không thuộc danh sách được phép
   của tên đó thì **cảnh báo**, không chặn.
7. `same_as_product_id` chỉ dùng ở dòng ruột chưa có mã; khi dòng đã có `component_id` thì hai mã cùng ruột khi cùng
   `component_id`.
8. Kiểm ghép từ tính chất, lệch thì cảnh báo: bao bì chứa và nắp cùng cổ chai; dung tích ghi ở thùng trùng dung tích bao bì
   chứa; số chai một thùng của mã thùng bằng `qty_per_pack` của quy cách dùng vỏ thùng đó.

**Mã, tính chất, pháp lý**

9. `product_code` không đổi, không tái dùng. Mã đã có chứng từ không xóa, chỉ ngưng.
9a. Mỗi mã có đúng một quy cách đóng gói mặc định khi đã khai quy cách; quy cách đã dùng trên chứng từ chỉ ngưng, không xóa.
10. Giá trị tính chất đúng kiểu; kiểu chọn chỉ nhận lựa chọn đang dùng; tính chất và lựa chọn đang có giá trị chỉ ngưng dùng.
11. Đổi trạng thái sang giá trị xấu hơn (ngưng, cần in lại, thiếu giấy tờ) bắt buộc có ghi chú.
12. `legal_status` do hệ thống tính khi mã có `legal_name_id` và tên đó có giấy tờ; lúc đó không cho đổi tay.
13. Cặp mã nhà cung cấp ở trạng thái *chờ duyệt* chưa được dùng để tự đổi mã khi nạp tệp của họ.
14. Mỗi nhóm đơn vị vật lý có đúng một đơn vị gốc, hệ số gốc bằng 1; hệ số lớn hơn 0. Chỉ đổi được giữa hai đơn vị cùng
    nhóm; đơn vị đã có dữ liệu dùng thì không sửa hệ số, không xóa.
15. Đơn vị tồn của mã bị khóa khi mã đã có tồn hoặc biến động kho.

## 9. Bảng định mức bao bì đang chạy

`tab_packaging_bom` và `tab_packaging_bom_part` là định mức bao bì của cụm **Giá nguyên vật liệu**, đang chạy thật (tám tệp mã
đọc hai bảng này). Chúng là **một trường hợp con** của định mức chung: đầu ra là mã hàng, thành phần là năm vai bao bì.

Đề xuất đi bốn bước để không làm vỡ phần đang chạy và không giữ hai nguồn lâu dài:

| Bước | Việc | Giai đoạn |
|---|---|---|
| 1 | Tạo `tab_bom`, `tab_bom_line`. Chép dữ liệu định mức bao bì đang có sang (script chạy lại được), mã vai giữ nguyên số | Giai đoạn này |
| 2 | **Nguồn ghi là bảng chung.** Service ghi định mức chung ghi lại năm vai bao bì sang hai bảng cũ trong cùng giao dịch, để Giá nguyên vật liệu vẫn đọc như trước. Màn định mức bao bì cũ chuyển sang gọi service chung | Giai đoạn này |
| 3 | Chuyển các truy vấn của Giá nguyên vật liệu sang đọc bảng chung (lọc `line_role` 1 đến 5) | Làm cùng người giữ cụm đó |
| 4 | Bỏ hai bảng cũ | Sau khi bước 3 chạy ổn |

Cho tới hết bước 3, hai bảng cũ chỉ là **bản chép để đọc**, không ai ghi thẳng vào. Quy cách thùng: nguồn là
dòng mặc định của `tab_product_pack`; cột `carton_qty` của bảng cũ được chép theo ở bước 2.

## 10. Ánh xạ từ sheet và cách nạp

Bảng từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu. Tóm tắt:

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.800 | `tab_product` (mã hàng), tính chất ruột, dòng ruột của `tab_bom_line` | Mã HH |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư bao bì), tính chất tách từ tên | Mã VTBB |
| Quản lý nhãn mác › DM CHAI, DM THÙNG, DM TÚINHÃN | chưa đếm | Tính chất của chai, nắp, thùng, nhãn | Mã VTBB |
| Quản lý nhãn mác › Bang chi tiet dinh muc | khoảng 4.600 | `tab_bom`, `tab_bom_line` | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | khoảng 370 | Bốn bảng pháp lý | Tên pháp lý |
| Dữ liệu đầu vào sản xuất › các sheet khai báo mã NL, BTP; Data đồng bộ NCC GC | chưa đọc | `tab_product` (nguyên liệu, bán thành phẩm), `tab_product_supplier_code` | Mã |
| Sổ xuất nhập tồn NL, BTP › BDM BTP | chưa nạp | `tab_bom`, `tab_bom_line` của bán thành phẩm | Mã BTP |

Hai dòng cuối không bắt buộc ở giai đoạn này: bảng đã sẵn chỗ, nạp khi làm kho nguyên liệu.

Cách nạp (script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số, chạy được nhiều lần):

1. **Thứ tự:** đơn vị → danh sách tính chất → nơi gia công → tên pháp lý → mã (vật tư, mã hàng) → quy cách đóng gói → định mức → giá
   trị tính chất → mã theo nhà cung cấp.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. Mã đã có thì cập nhật, chưa có thì tạo. Không đè ô người dùng đã sửa tay trên ERP sau lần nạp trước.
4. **Dòng ruột** của mã hàng sinh từ sheet danh sách tổng: lượng theo cột quy cách sản phẩm (1L thành 1 l), mô tả theo cột
   nguyên liệu; `component_id` để trống.
5. **Thương hiệu và tên pháp lý của vật tư:** nhãn, túi in riêng cho một mã hàng thì lấy theo mã hàng dùng nó trong định mức;
   vật tư dùng cho nhiều thương hiệu thì để trống (dùng chung).
6. **Tách tính chất từ tên vật tư:** ưu tiên cột có sẵn ở DM CHAI, DM THÙNG, DM TÚINHÃN; thiếu thì dùng mẫu chữ trên tên.
   Giá trị không chắc không ghi, đưa vào báo cáo để Thiết kế soát.
7. **Báo cáo lệch** xuất ra tệp ngoài repo: mã ở định mức không có ở danh mục; tên pháp lý không khớp; nơi gia công viết tắt
   không có; hai sheet ghi khác nhau về cùng một mã; chai và nắp lệch cổ; tính chất tách không chắc.
8. Tên mã gia công cho khách chứa tên khách: nạp như trên sheet, không đưa vào tài liệu và dữ liệu mẫu.
9. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 11. Để sau, bật lên không đổi bảng đã làm

| Phần để sau | Khi nào cần | Cách bật |
|---|---|---|
| Luồng duyệt định mức, người duyệt | Khi phòng muốn duyệt định mức trên ERP | Thêm cột người duyệt, ngày duyệt vào `tab_bom`; `status` đã có sẵn |
| Nhiều định mức hiệu lực cho một mã theo nơi làm | Khi cùng mã đóng ở hai nơi bằng vật tư khác nhau | Nới luật *một bản hiệu lực* thành *một bản hiệu lực cho mỗi nơi làm* |
| Định mức riêng cho sổ thuế | Khi làm sổ thuế song song | Thêm cột loại sổ vào `tab_bom` |
| Quy đổi nhiều đơn vị theo mã (mua theo kg, tồn theo cái) | Khi làm kho nguyên liệu | Mở rộng `tab_product_pack`: thêm cờ dùng khi mua, khi bán; không thêm bảng |
| Bộ tính chất bắt buộc theo phân loại | Khi muốn ép nhập đủ ô | Thêm bảng mẫu; `suggest_for` chuyển thành dòng của mẫu |
| Người dùng chọn đơn vị ngay trên ô số của tính chất (gõ 1 l thay cho 1000 ml) | Khi phòng muốn nhập theo đơn vị quen tay | Thêm cột đơn vị đã nhập vào bảng giá trị; số đang lưu giữ nguyên vì đã theo đơn vị lưu |
| Biến thể (gom nhiều mã dưới một mã cha) | Khi cần gom mã chung ruột | Thêm cột loại và mã cha vào `tab_product` |
| Cờ mua được, bán được, sản xuất được | Khi cần chặn chọn nhầm mã trên chứng từ | Thêm ba cột có / không vào `tab_product` |
| Tính chất cho nhà cung cấp, thương hiệu | Khi làm hồ sơ nơi gia công | Dùng `source_type` khác 1, không thêm bảng |

## 12. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Duyệt bảy nguyên tắc và danh sách 14 bảng | Chủ dự án |
| 2 | Bảng định mức chung mới và bốn bước chuyển định mức bao bì đang chạy (mục 9), hay mở rộng thẳng hai bảng cũ | Chủ dự án, người giữ cụm Giá nguyên vật liệu |
| 3 | Định mức có phiên bản ngay từ đầu (đề xuất có, vì phòng đã có quy định lập bản mới khi đổi) | Chủ dự án |
| 4 | Mã hàng tiếp tục tách mỗi quy cách thùng một mã như hiện nay, hay gom về một mã có nhiều quy cách đóng gói | Kinh doanh, Thiết kế |
| 5 | Danh sách giá trị của ba trạng thái và của vai dòng định mức | Thiết kế, Pháp lý, Điều phối |
| 6 | Vật tư in riêng (nhãn, túi) có luôn mang thương hiệu và tên pháp lý của mã hàng dùng nó không | Thiết kế |
| 7 | Ai được sửa mã, định mức, tên pháp lý, mã nhà cung cấp trên ERP | Phòng Sản xuất |
