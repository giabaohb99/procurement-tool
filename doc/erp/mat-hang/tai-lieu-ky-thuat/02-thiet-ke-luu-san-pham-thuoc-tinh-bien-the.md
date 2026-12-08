# Thiết kế lưu sản phẩm: sản phẩm, biến thể, thuộc tính, nhóm thuộc tính, mẫu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 05/12/2026 | NSU209 (A1 Điều phối) | Nháp phác thảo, chờ chủ dự án chốt mục 9 | D-025 |

Bản phác thảo cấu trúc cơ sở dữ liệu cho sản phẩm có **biến thể** (để sau này bán hàng), kèm **thuộc tính**, **nhóm thuộc
tính**, **mẫu thuộc tính**, và giá trị thuộc tính gắn theo kiểu `source_type` + `source_id`. Tham khảo Saleor, ERPNext,
Akeneo PIM. Đọc trước: luật bất biến ở [mo-hinh-du-lieu-san-pham.md](mo-hinh-du-lieu-san-pham.md) mục 1, 10, 11 và
thiết kế thuộc tính đã chốt ở [01-thuoc-tinh-theo-phan-loai.md](01-thuoc-tinh-theo-phan-loai.md). Chỗ nào thay đổi so
với hai tài liệu đó ghi ở mục 8.

Bản 0.2 bỏ bảng `tab_product_family` của bản 0.1 theo góp ý của chủ dự án: sản phẩm và biến thể nằm **chung một bảng
`tab_product`**, phân biệt bằng cột loại; sản phẩm không có biến thể vẫn giao dịch và giữ tồn trực tiếp.

## 1. Bốn ý chính

1. **Một bảng `tab_product`, thêm cột `product_kind`** (cách của ERPNext): *sản phẩm đơn* (không biến thể, giao dịch và
   giữ tồn trực tiếp), *sản phẩm có biến thể* (chỉ gom và trưng bày, không giữ tồn), *biến thể* (trỏ lên cha bằng
   `parent_id`, giao dịch và giữ tồn). Mọi mã đang có là sản phẩm đơn, nên bảy bảng chứng từ nối bằng `product_code` không
   phải sửa dòng nào.
2. **Danh mục** dùng phân loại sẵn có (`tab_item_group`), nối bằng `item_group_id` như kế hoạch M1.
3. **Thuộc tính là dữ liệu, giá trị lưu một bảng chung** `tab_attribute_value` theo `source_type` + `source_id`. Thuộc tính
   khai **phạm vi dùng**: *Màu* dùng cho sản phẩm, không dùng cho nhà cung cấp. **Nhóm thuộc tính** để gom trên màn.
4. **Mẫu thuộc tính** là bộ dựng sẵn theo loại sản phẩm, chọn thì bộ thuộc tính được **chép** vào sản phẩm mới. Biến thể
   chỉ được mang thuộc tính mà sản phẩm cha đã khai cho tầng biến thể: cha không có *Chiều cao* thì con cũng không có.

## 2. Các hệ lớn làm thế nào

| Ý | Saleor | ERPNext | Akeneo PIM | Bên mình chọn |
|---|---|---|---|---|
| Sản phẩm / biến thể | Hai bảng `Product` / `ProductVariant`. Chỉ biến thể bán và giữ tồn; sản phẩm không biến thể vẫn ngầm có **một biến thể mặc định** | **Một bảng** `Item`: cờ `has_variants` cho sản phẩm cha, `variant_of` trỏ lên cha; Item thường bán thẳng | `ProductModel` / `Product` | **Một bảng** như ERPNext, cột `product_kind` + `parent_id` |
| Mẫu bộ thuộc tính | `ProductType`: hai danh sách, thuộc tính tầng sản phẩm và tầng biến thể | Bảng thuộc tính biến thể khai trên Item cha | `Family` + `FamilyVariant` | `tab_attribute_template` + dòng mẫu có cột `level` |
| Trục biến thể | `variant_selection` | Mọi thuộc tính khai trên cha | `axes` | Cờ `is_variant_axis` |
| Nhóm thuộc tính | Không có | Không có | `AttributeGroup` | `tab_attribute_group` |
| Thuộc tính cho đối tượng khác | Loại sản phẩm hoặc loại trang | Chỉ Item | Chỉ sản phẩm | `tab_attribute_scope` theo `source_type` |
| Lưu giá trị | Bảng gán riêng từng loại | Bảng con trên Item | Cột JSON | Một bảng chung, cột theo kiểu |
| Sinh biến thể | Tay | Sinh tổ hợp, mã ghép từ viết tắt | Tay hoặc nhập | Sinh tổ hợp được, **mã cấp theo luật đặt mã** |

Chọn một bảng như ERPNext vì hai lẽ: sản phẩm đơn bán thẳng được mà không cần biến thể ngầm, và hạt giao dịch vẫn là một
dòng `tab_product` duy nhất (luật bất biến không đổi). Lấy của Akeneo nhóm thuộc tính và luật giá trị tầng cha con thừa
hưởng. Không lấy JSON (không lọc, không đánh chỉ mục được).

## 3. Sơ đồ bảng

```mermaid
erDiagram
    tab_item_group ||--o{ tab_product : "danh mục (item_group_id)"
    tab_product ||--o{ tab_product : "biến thể (parent_id)"
    tab_attribute_group ||--o{ tab_attribute : "gom"
    tab_attribute ||--o{ tab_attribute_option : "giá trị chọn"
    tab_attribute ||--o{ tab_attribute_scope : "dùng cho source_type"
    tab_attribute_template ||--o{ tab_attribute_template_item : "gồm"
    tab_item_group }o--o| tab_attribute_template : "mẫu mặc định"
    tab_product ||--o{ tab_product_attribute_set : "bộ thuộc tính của sản phẩm cha"
    tab_product ||--o{ tab_product_supplier_code : "mã bên nhà cung cấp"
    tab_supplier ||--o{ tab_product_supplier_code : ""
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute_value }o--|| ANY_SOURCE : "source_type + source_id"
```

## 4. Cấu trúc từng bảng

Quy ước chung theo luật repo: khóa chính `id` BIGINT, cột loại / trạng thái là `SMALLINT` + `IntEnum`, bảng nghiệp vụ có
AuditMixin, ngưng dùng bằng `is_active` chứ không xóa.

### 4.1 Bộ mã dùng chung (IntEnum)

| Bộ mã | Giá trị |
|---|---|
| `ProductKind` | 1 sản phẩm đơn (mặc định, mọi mã cũ) · 2 sản phẩm có biến thể · 3 biến thể |
| `SourceType` | 1 sản phẩm (`tab_product`, mọi loại) · 2 thương hiệu (`tab_brand`) · 3 nhà cung cấp · 4 phân loại (`tab_item_group`). Thêm loại mới là thêm một số |
| `AttributeDataType` | 1 text · 2 number · 3 range · 4 select · 5 multi_select · 6 bool · 7 ref · 8 date |
| `AttributeLevel` | 1 tầng sản phẩm (giá trị chung, biến thể thừa hưởng) · 2 tầng biến thể (mỗi biến thể một giá trị) |

### 4.2 `tab_product`: thêm bốn cột, không bỏ cột nào

| Cột | Kiểu | Ghi chú |
|---|---|---|
| item_group_id | BIGINT, chỉ mục | Danh mục; đúng M1 của tài liệu mô hình |
| product_kind | SMALLINT, mặc định 1 | `ProductKind` |
| parent_id | BIGINT NULL, chỉ mục | Chỉ có khi `product_kind = 3`, trỏ tới dòng `product_kind = 2` |
| variant_key | VARCHAR(255) NULL | Chuỗi chuẩn hóa từ giá trị các trục, ví dụ `dung_tich=300-300;mui=buoi`. Unique `(parent_id, variant_key)` chặn hai biến thể trùng tổ hợp |

Luật theo loại:

| | Sản phẩm đơn (1) | Có biến thể (2) | Biến thể (3) |
|---|---|---|---|
| Có `product_code` | Có | Có | Có |
| Chọn được trên chứng từ (YCMH, ĐMH, nhận hàng, đơn bán) | Được | **Không** | Được |
| Giữ tồn kho, có giá | Được | **Không** | Được |
| Mang giá trị thuộc tính | Tự do trong phạm vi | Thuộc tính tầng 1 | Thuộc tính tầng 2 của cha |

### 4.2a Đổi loại về sau

Một nút *Tách thành sản phẩm có biến thể* chạy trọn trong một giao dịch:

| Trường hợp | Làm gì | Mã, tồn, lịch sử |
|---|---|---|
| Sản phẩm đơn **chưa** có chứng từ, chưa có tồn | Đổi thẳng loại 1 sang 2, rồi thêm biến thể | Không có gì phải giữ |
| Sản phẩm đơn **đã** có chứng từ hoặc tồn (thường gặp) | Tạo dòng mới loại 2 làm cha; mã cũ đổi loại 1 sang 3, `parent_id` trỏ cha, thành biến thể đầu tiên; thêm biến thể khác | Mã cũ giữ nguyên, tồn và lịch sử không đụng |
| Gom nhiều sản phẩm đơn đã có (chai 300 ml, chai 500 ml) | Tạo một cha, gán cả hai mã làm biến thể | Như trên |
| Ngược lại, biến thể tách ra đứng riêng | Bỏ `parent_id`, loại 3 sang 1 | Như trên |

Thuộc tính đi theo khi tách: bộ thuộc tính (`tab_product_attribute_set`) chuyển từ mã cũ lên cha; thuộc tính chọn làm
tầng sản phẩm thì **chép giá trị lên cha** rồi bỏ ở mã cũ; thuộc tính tầng biến thể ở lại mã cũ; người làm phải điền đủ
trục cho mã cũ trước khi lưu (L5). Biến thể tách ra đứng riêng thì chép các giá trị thừa hưởng từ cha xuống mã đó.
Mọi bước ghi vào `tab_attribute_value_log`.

### 4.3 `tab_attribute_group`: nhóm thuộc tính

`code` (`kich_thuoc`, `bao_bi`, `phap_ly`), `name`, `sort_order`, `is_active`. Chỉ để gom và xếp khối trên form, không
mang luật.

### 4.4 `tab_attribute`: từ điển thuộc tính

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50) unique | `mau_sac`, `dung_tich`, `chieu_cao`, `co_chai` |
| name | VARCHAR(255) | |
| group_id | BIGINT | Trỏ `tab_attribute_group` |
| data_type | SMALLINT | `AttributeDataType` |
| base_unit_id | BIGINT | Đơn vị gốc, trỏ `tab_unit`; số luôn lưu theo đơn vị này. Chủ dự án chốt 07/12/2026: nhập số + chọn đơn vị, xem [tài liệu 03](03-thiet-ke-don-vi-va-he-so-quy-doi.md) |
| ref_entity | VARCHAR(50) | Chỉ khi `data_type = ref`: `brand`, `supplier`, `company`, `product` |
| is_filterable | BOOL | |
| sort_order, is_active | | |

### 4.5 `tab_attribute_option`: giá trị chọn sẵn

`attribute_id`, `code` (cố định), `label` (sửa được), `sort_order`, `is_active`. Giữ như tài liệu 01.

### 4.6 `tab_attribute_scope`: thuộc tính dùng được cho đối tượng nào

`attribute_id`, `source_type`; unique cặp này. *Màu sắc* có dòng 1 (sản phẩm), không có dòng 3 nên không gắn được cho nhà
cung cấp. *Dải thể tích chiết rót* chỉ có dòng 3.

### 4.7 `tab_attribute_template` và `tab_attribute_template_item`: mẫu

`tab_attribute_template`: `code`, `name` (`TP_MY_PHAM`, `VTBB_CHAI`, `NCC_GIA_CONG`), `source_type`, `is_active`.

`tab_attribute_template_item`:

| Cột | Kiểu | Ghi chú |
|---|---|---|
| template_id, attribute_id | BIGINT | Unique cặp này |
| level | SMALLINT | `AttributeLevel`; chỉ có nghĩa khi dùng cho sản phẩm có biến thể |
| is_variant_axis | BOOL | Chỉ khi `level = 2` |
| is_required | BOOL | Mặc định không |
| default_option_id | BIGINT | Giá trị gợi ý |
| sort_order | INT | |

`tab_item_group` thêm `default_template_id`: chọn danh mục *Chai* thì mẫu `VTBB_CHAI` được chọn sẵn, đổi được.

### 4.8 `tab_product_attribute_set`: bộ thuộc tính của từng sản phẩm

Cùng cột với `tab_attribute_template_item`, thay `template_id` bằng `product_id`. Có cho sản phẩm loại 1 và 2, không có cho
biến thể (biến thể dùng bộ của cha). Đây là **chỗ ràng buộc biến thể**: biến thể chỉ được mang thuộc tính có dòng ở bộ của
cha với `level = 2`. Tạo sản phẩm từ mẫu thì chép dòng mẫu sang; sửa mẫu về sau không động tới sản phẩm đã tạo, muốn áp
lại thì bấm *Áp mẫu*.

### 4.9 `tab_attribute_value`: giá trị, một bảng cho mọi đối tượng

| Cột | Kiểu | Ghi chú |
|---|---|---|
| source_type | SMALLINT | `SourceType` |
| source_id | BIGINT | id dòng của bảng tương ứng |
| attribute_id | BIGINT | |
| value_text | VARCHAR(500) | text |
| value_num | DECIMAL(18,4) | number, bool (0/1), cận dưới của range |
| value_num_max | DECIMAL(18,4) | cận trên của range |
| value_unit_id | BIGINT | Đơn vị người nhập đã chọn, để hiện lại đúng (gõ 5 l lưu 5000 ml, hiện *5 l*) |
| value_date | DATE | date |
| value_option_id | BIGINT, mặc định 0 | select; multi_select là nhiều dòng |
| value_ref_id | BIGINT | ref |

- Unique `(source_type, source_id, attribute_id, value_option_id)`.
- Chỉ mục `(source_type, source_id)` để nạp cả bộ; `(attribute_id, value_num)`, `(attribute_id, value_option_id)`,
  `(attribute_id, value_ref_id)` để lọc.
- Bảng lịch sử `tab_attribute_value_log` giữ luật đổi quy cách ở mục 4a tài liệu 01.

### 4.10 `tab_product_supplier_code`: mã hàng theo nhà cung cấp

Một mã của mình mang nhiều mã ở nhiều nhà cung cấp: `SP0001` là `Item0001` ở NCC A, `sanpham001` ở NCC B. Tương đương
*Item Supplier* của ERPNext. Dùng khi đọc báo giá, hóa đơn, bảng đối chiếu tồn của nhà cung cấp và khi in đơn gửi họ.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT, chỉ mục | Chỉ mã loại 1 hoặc 3 (mã giao dịch được) |
| supplier_id | BIGINT | Trỏ `tab_supplier` |
| supplier_item_code | VARCHAR(100) | Mã bên nhà cung cấp |
| supplier_item_name | VARCHAR(255) | Tên bên nhà cung cấp, tên trên hóa đơn của họ |
| supplier_unit_id | BIGINT | Đơn vị tính bên họ, trỏ `tab_unit` |
| conversion_factor | DECIMAL(18,6), mặc định 1 | 1 đơn vị bên họ bằng bao nhiêu đơn vị của mình (1 kg = 250 cái thì ghi 250) |
| is_default | BOOL | Mã ưu tiên khi một mã của mình có nhiều mã ở cùng nhà cung cấp |
| status | SMALLINT | 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng (cặp mã do QLDL nhập, người chốt duyệt) |
| note | VARCHAR(500) | |

- Unique `(supplier_id, supplier_item_code, product_id)`: cho phép nhiều - nhiều đúng như kết quả vòng 1 (một mã bên họ ứng
  nhiều mã của mình và ngược lại).
- Chỉ mục `(supplier_id, supplier_item_code)` để tra ngược khi nạp tệp của nhà cung cấp.
- Ai ghi hệ số quy đổi: chờ câu 2.3, 2.4 vòng 2.

## 5. Luật kiểm khi ghi

Mọi nơi ghi (form, nhập Excel, MCP, script) đi qua **một service** `set_attribute_values(source_type, source_id, values)`.

| # | Luật | Ví dụ bị chặn |
|---|---|---|
| L1 | Thuộc tính phải có dòng phạm vi cho `source_type` này | Gắn *Màu* cho nhà cung cấp |
| L2 | Đúng kiểu; số quy về đơn vị gốc; select phải là lựa chọn đang dùng của đúng thuộc tính | Gõ chữ vào *Dung tích* |
| L3 | Biến thể: thuộc tính phải có trong bộ của cha với `level = 2` | Cha không khai *Chiều cao* thì con không gắn được |
| L4 | Thuộc tính `level = 1` chỉ ghi ở cha; biến thể đọc thừa hưởng, không ghi đè | Sửa *Thương hiệu* trên từng biến thể |
| L5 | Biến thể phải đủ giá trị các trục; tổ hợp trục không trùng biến thể khác cùng cha | Hai biến thể cùng 300 ml mùi bưởi |
| L6 | Sản phẩm đơn: chỉ kiểm L1, L2; thêm bớt thuộc tính tự do như tài liệu 01 | |
| L7 | Bỏ thuộc tính khỏi bộ của cha khi còn biến thể mang giá trị: chặn, báo số biến thể đang dùng | |
| L8 | Thuộc tính, lựa chọn đang có giá trị: chỉ ngưng dùng, không xóa | |
| L9 | Sản phẩm loại 2 không được chọn trên chứng từ, không có dòng tồn, không có giá: ô chọn mã ở mọi chứng từ lọc `product_kind <> 2` | Đặt mua *Dầu gội bưởi* chung chung |

Không có khóa ngoại thật cho `source_id` (kiểu đa hình); bù bằng: chỉ ghi qua service, đối tượng nguồn chỉ ngưng dùng
chứ không xóa, script soát dòng mồ côi chạy theo lịch.

## 6. Ví dụ chạy

**Bán thẳng, không biến thể.** Chai `CPT0234`, hay một thành phẩm chỉ có một quy cách: sản phẩm đơn (loại 1), chọn mẫu,
điền thuộc tính, nhập kho và bán trên chính mã đó. Đây là trường hợp của mọi mã hiện có.

**Có biến thể.** Tạo *Dầu gội bưởi* loại 2, chọn mẫu `TP_MY_PHAM`:

| Thuộc tính | Tầng | Trục | Giá trị |
|---|---|---|---|
| Thương hiệu (ref brand) | sản phẩm | | Dego Organic |
| Dòng sản phẩm | sản phẩm | | Chăm sóc tóc |
| Dung tích (range, ml) | biến thể | có | 300 / 500 |
| Mùi (select) | biến thể | có | Bưởi |
| Số đăng ký lưu hành (text) | biến thể | | mỗi quy cách một số |

Chọn trục 300 và 500 ml, hệ sinh hai dòng `tab_product` loại 3 có `parent_id` trỏ về *Dầu gội bưởi*, mã cấp theo luật đặt
mã (`HH0223`, `HH0224`). Nhập kho, bán, tồn đều trên hai mã này.

**Thuộc tính cho đối tượng khác.** Nhà cung cấp gia công mẫu `NCC_GIA_CONG`: *Dải thể tích chiết rót*, *Công nghệ đóng
gói*. Thương hiệu: *Màu nhận diện*. Cùng bảng giá trị, cùng bộ lọc.

## 6a. Hiệu năng khi dữ liệu nhiều

Lo ngại chính của kiểu lưu thuộc tính một bảng chung là phải nối nhiều bảng khi đọc. Cách giữ nhanh:

**Quy mô.** Vòng 1 cho số: khoảng 1.400 mã hàng hóa và 3.000 mã vật tư bao bì đang dùng, cộng nguyên liệu, bán thành phẩm,
dưới 10.000 mã. Mỗi mã khoảng 10 thuộc tính thì `tab_attribute_value` cỡ 100 nghìn dòng; gấp mười lần vẫn là bảng nhỏ với
MySQL khi có đúng chỉ mục.

| Việc | Cách đọc | Số câu truy vấn |
|---|---|---|
| Mở một mã | Một câu theo chỉ mục `(source_type, source_id)` | 1 |
| Danh sách 50 mã có cột thuộc tính | Một câu `source_id IN (50 id)`, gom trong service; cấm đọc từng mã một | 2 (danh sách + thuộc tính) |
| Lọc theo thuộc tính | Mỗi điều kiện một `EXISTS` theo chỉ mục `(attribute_id, value_num)` hoặc `(attribute_id, value_option_id)` | 1 |
| Chọn mã trên chứng từ, tự điền | Chỉ đọc cột của `tab_product` và chuỗi `specs` suy diễn, không nối bảng thuộc tính | 1 |
| Chứng từ đã lập | Đọc bản chụp trên dòng chứng từ, không nối danh mục | 0 câu thêm |
| Báo cáo nặng, tìm toàn văn | Bảng phẳng dựng sẵn `tab_product_attr_flat` (mỗi mã một dòng, mỗi thuộc tính hay lọc một cột), cập nhật trong cùng service ghi giá trị; chỉ dựng khi đo thấy chậm | 1 |

Luật giữ nhanh:

- Thứ hay dùng để lọc, nối, phân quyền (mã, tên, loại, phân loại, đơn vị, cha) là **cột thật**, không bao giờ là thuộc tính.
- Chuỗi `specs` trên `tab_product` là bản suy diễn từ thuộc tính (*Chai PET tròn 28 500 ml trắng*), ghi lại mỗi lần sửa thuộc
  tính; màn danh sách và ô chọn mã đọc chuỗi này.
- Trước khi nạp dữ liệu thật, dựng dữ liệu thử 100 nghìn mã, 1,5 triệu dòng giá trị, đo ba việc: mở một mã, trang danh sách
  50 dòng có ba bộ lọc thuộc tính, xuất Excel 10 nghìn dòng. Ngưỡng đạt: dưới 300 ms cho hai việc đầu.

## 7. Cái gì KHÔNG để làm thuộc tính

Thuộc tính chỉ là thông tin **mô tả**. Thứ có luật nghiệp vụ riêng, có lịch sử, hoặc là khóa nối thì là cột hay bảng riêng
(tám khối dữ liệu sản phẩm, xem [tài liệu Sản phẩm của Sản xuất](../../san-xuat/chuc-nang/11-san-pham.md)):

| Không làm thuộc tính | Để ở đâu |
|---|---|
| Mã, tên, tên hóa đơn, tên pháp lý, đơn vị tính, danh mục | Cột của `tab_product` |
| Giá, giá vốn | Bảng giá có hiệu lực riêng; cấm cột giá trên sản phẩm |
| Tồn kho, lô, tình trạng lỗi | Bảng tồn; thương hiệu trong khóa tồn là cột của dòng tồn |
| Định mức, công thức | Bảng định mức có phiên bản |
| Mã, tên, đơn vị, hệ số quy đổi bên nhà cung cấp | `tab_product_supplier_code` (mục 4.10) |
| Trạng thái duyệt mã | Cột SMALLINT trên dòng mã |

Lớp bán hàng sau này (kênh bán, giá bán, ảnh theo kênh) thêm bảng nối vào `tab_product`, không đổi thiết kế này.

## 8. So với thiết kế đã duyệt

| Tài liệu cũ | Bản này |
|---|---|
| Họ sản phẩm là bảng riêng `tab_product_family` ở trên, hoãn tới khi cần | Bỏ bảng riêng. Sản phẩm cha là dòng `tab_product` loại 2, biến thể là loại 3 trỏ `parent_id`, cùng bảng như ERPNext. Không trái luật cấm *thêm `tab_product_variant`*: hạt giao dịch vẫn là một dòng `tab_product`, mã cũ không đổi |
| `tab_item_group_attribute` (bộ gợi ý theo phân loại) | Thay bằng mẫu; phân loại trỏ tới mẫu mặc định. Hành vi giữ nguyên |
| `tab_product_attribute` (giá trị chỉ cho mã) | Tổng quát thành `tab_attribute_value` theo `source_type` |
| Không có nhóm thuộc tính, phạm vi | Thêm `tab_attribute_group`, `tab_attribute_scope` |

Việc phải làm thêm vì có loại 2: mọi ô chọn mã trên chứng từ (YCMH, ĐMH, nhận hàng, khảo sát, kho) lọc bỏ loại 2 (L9),
và báo cáo tồn, lịch sử mua có thể gom theo `parent_id`.

## 8a. Ảnh hưởng tới phân hệ Thu mua đang chạy

Soát mã `erp-v2` ngày 07/12/2026. Bản cũ `thumua.degoholding.vn` và bản mới `erp.degoholding.vn` dùng **chung một cơ sở dữ
liệu**, nên mọi thay đổi bảng ảnh hưởng cả hai.

| Nhóm | Chỗ | Ảnh hưởng | Phải làm |
|---|---|---|---|
| Không ảnh hưởng | Bảy bảng chứng từ nối bằng `product_code` (YCMH, ĐMH, nhận hàng, tồn, luân chuyển, lịch sử mua, phương án khảo sát) | Không đổi cột, không đổi mã | Không |
| Không ảnh hưởng | Chứng từ đã lập | Đọc bản chụp trên dòng | Không |
| Không ảnh hưởng | Đọc `specs`, `invoice_name`, `name` theo `code IN (...)` ở ĐMH, báo cáo, lịch sử mua | Cột giữ nguyên | Không |
| Không ảnh hưởng | Mã đang có | Thành sản phẩm đơn (`product_kind = 1`), chạy y như cũ | Không |
| Phải giữ đồng bộ | Cột chữ `item_group`: phạm vi quyền giá NVL (`packaging_cost/material_scope.py`), lọc tồn theo phân loại (`inventory/controller.py`), `sync_phanloai.py` | Đang so bằng **tên phân loại** | Giữ cột chữ, lưu mã thì ghi cả `item_group` lẫn `item_group_id`; đổi tên phân loại thì cập nhật cột chữ của các mã |
| Phải giữ đồng bộ | Cột chữ `unit` | Ô tự điền đơn vị khi chọn mã ở YCMH, ĐMH | Giữ cột chữ, đồng bộ với `stock_unit_id` |
| Sửa kèm | Hai cổng kiểm mã trên dòng YCMH (`purchase_request/line_status_service.py`, `purchase_request/option_service.py`) | Đang kiểm *có trong danh mục* và *đang dùng* | Thêm: chặn mã loại 2 (sản phẩm có biến thể, không giao dịch) |
| Sửa kèm | Hai nơi tự tạo mã khi nhập tệp (`import_tool/po_import.py`, `import_tool/catalog_import.py`) | Tạo mã chỉ với cột cũ | Điền `product_kind = 1`, `item_group_id` theo tên phân loại |
| Sửa kèm | Ô chọn mã bản cũ (`frontend/src/components/ProductPicker.tsx`, đang đóng băng) và công cụ MCP tìm mã | Gọi đường danh sách, sẽ thấy cả mã loại 2 | Đường danh sách nhận thêm tham số lọc loại; máy chủ vẫn chặn ở cổng kiểm nên chọn nhầm cũng không lưu được |
| Giữ nguyên hành vi | Ô tìm ở đường danh sách | Vẫn tìm kiểu chứa chữ như cũ | Tìm toàn văn chỉ áp cho đường `options` mới, không đổi kết quả tìm của bản cũ |
| Có lợi | Dọn đơn vị tính cho mã đang trống | Ô tự điền đơn vị có giá trị | Chứng từ cũ không đổi (bản chụp) |
| Triển khai | Migration thêm cột có mặc định | Bảng 7,5 nghìn dòng, chạy tức thì | Lên prod theo luật xác nhận trước khi đẩy |

## 9. Cần chốt

1. Phạm vi dùng gắn ở từng thuộc tính (đề xuất) hay ở nhóm thuộc tính?
2. Biến thể có được ghi đè giá trị tầng sản phẩm không? Đề xuất không.
3. Mã hậu tố `HH0223.1` là biến thể cùng cha (đề xuất) hay sản phẩm đơn riêng? Chờ câu 1.7, 1.8 vòng 2.
4. Danh mục dùng `tab_item_group` phẳng như hiện nay, hay cần cây nhiều tầng cho bán hàng (thêm `parent_id` vào
   `tab_item_group`)?

## 10. Nguồn tham khảo

- Saleor: tài liệu *Products*, *Product types*, *Attributes* tại docs.saleor.io.
- ERPNext: tài liệu *Item Variants*, *Item Attribute* tại docs.erpnext.com (Item `has_variants`, `variant_of`).
- Akeneo PIM: tài liệu *Families*, *Family variants*, *Attribute groups* tại help.akeneo.com.
- Nội bộ: [mo-hinh-du-lieu-san-pham.md](mo-hinh-du-lieu-san-pham.md), [01-thuoc-tinh-theo-phan-loai.md](01-thuoc-tinh-theo-phan-loai.md),
  [nghiên cứu mặt hàng ERPNext](../nghien-cuu/00-nghien-cuu-mat-hang-erpnext.md).
