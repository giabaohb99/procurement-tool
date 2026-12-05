# Thiết kế lưu sản phẩm: sản phẩm cha, biến thể, thuộc tính, nhóm thuộc tính, mẫu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 05/12/2026 | NSU209 (A1 Điều phối) | Nháp phác thảo, chờ chủ dự án chốt mục 9 | D-025 |

Bản phác thảo cấu trúc cơ sở dữ liệu cho sản phẩm có **biến thể** (để sau này bán hàng), kèm **thuộc tính**, **nhóm thuộc
tính**, **mẫu thuộc tính**, và giá trị thuộc tính gắn theo kiểu `source_type` + `source_id`. Tham khảo Saleor, ERPNext,
Akeneo PIM. Đọc trước: luật bất biến ở [mo-hinh-du-lieu-san-pham.md](mo-hinh-du-lieu-san-pham.md) mục 1, 10, 11 và
thiết kế thuộc tính đã chốt ở [01-thuoc-tinh-theo-phan-loai.md](01-thuoc-tinh-theo-phan-loai.md). Bản này **mở rộng** hai
tài liệu đó, không đi ngược; chỗ nào thay đổi ghi ở mục 8.

## 1. Bốn ý chính

1. **`tab_product` giữ nguyên là biến thể (SKU).** Không thêm bảng biến thể bên dưới. Thêm bảng **sản phẩm cha**
   `tab_product_family` ở TRÊN, mỗi SKU trỏ lên bằng một cột `family_id` để trống được. SKU không có cha là *sản phẩm đơn*.
2. **Thuộc tính là dữ liệu, giá trị lưu một bảng chung** `tab_attribute_value` theo `source_type` + `source_id`. Cùng một
   bảng lưu thuộc tính cho sản phẩm cha, biến thể, thương hiệu, nhà cung cấp...
3. **Thuộc tính khai phạm vi dùng** (`tab_attribute_scope`): *Màu* dùng được cho sản phẩm cha và biến thể, không dùng
   được cho nhà cung cấp. **Nhóm thuộc tính** để gom và hiện trên màn (Kích thước, Bao bì, Pháp lý...).
4. **Mẫu thuộc tính** (`tab_attribute_template`) là bộ thuộc tính dựng sẵn theo loại sản phẩm. Chọn mẫu thì bộ thuộc tính
   được **chép** vào sản phẩm mới. Biến thể chỉ được mang thuộc tính mà sản phẩm cha đã khai cho tầng biến thể: cha không
   có *Chiều cao* thì con cũng không có.

## 2. Các hệ lớn làm thế nào

| Ý | Saleor | ERPNext | Akeneo PIM | Bên mình chọn |
|---|---|---|---|---|
| Sản phẩm cha / biến thể | `Product` / `ProductVariant`; chỉ biến thể bán được | `Item` mẫu (`has_variants`) / `Item` biến thể (`variant_of`), cùng một bảng | `ProductModel` (1 đến 2 tầng) / `Product` | Cha `tab_product_family` / biến thể `tab_product` (bảng cũ) |
| Mẫu bộ thuộc tính | `ProductType`: hai danh sách, thuộc tính tầng sản phẩm và tầng biến thể | Bảng *thuộc tính biến thể* khai trên Item mẫu | `Family` + `FamilyVariant` (thuộc tính nào ở tầng nào, trục nào) | `tab_attribute_template` + dòng mẫu có cột `level` |
| Trục biến thể | `variant_selection` trên thuộc tính tầng biến thể | Mọi thuộc tính khai trên mẫu đều là trục | `axes` của FamilyVariant | Cờ `is_variant_axis` |
| Nhóm thuộc tính | Không có | Không có | `AttributeGroup` | `tab_attribute_group` |
| Thuộc tính dùng cho đối tượng khác | `Attribute.type`: loại sản phẩm hoặc loại trang | Chỉ cho Item | Chỉ cho sản phẩm | `tab_attribute_scope` theo `source_type` |
| Lưu giá trị | Bảng gán riêng từng loại đối tượng | Bảng con trên Item | Cột JSON trên sản phẩm | Một bảng chung `tab_attribute_value`, cột theo kiểu |
| Sinh biến thể | Tay | Sinh tổ hợp tự động, mã ghép từ viết tắt | Tay hoặc nhập | Sinh tổ hợp được, **mã cấp theo luật đặt mã, không ghép từ thuộc tính** |

Lấy của Saleor: chỉ biến thể là đơn vị giao dịch, sản phẩm đơn là cha có một con. Lấy của Akeneo: nhóm thuộc tính, và
khai rõ thuộc tính ở tầng cha hay tầng con (giá trị tầng cha con thừa hưởng, không sửa ở con). Lấy của ERPNext: sinh tổ
hợp biến thể từ trục. Không lấy JSON của Akeneo (không lọc, không đánh chỉ mục được, trái mục 11 tài liệu mô hình).

## 3. Sơ đồ bảng

```mermaid
erDiagram
    tab_attribute_group ||--o{ tab_attribute : "gom"
    tab_attribute ||--o{ tab_attribute_option : "giá trị chọn"
    tab_attribute ||--o{ tab_attribute_scope : "dùng cho source_type"
    tab_attribute_template ||--o{ tab_attribute_template_item : "gồm"
    tab_attribute ||--o{ tab_attribute_template_item : ""
    tab_item_group }o--o| tab_attribute_template : "mẫu mặc định"
    tab_product_family }o--o| tab_attribute_template : "tạo từ mẫu"
    tab_product_family ||--o{ tab_family_attribute : "bộ thuộc tính của cha"
    tab_attribute ||--o{ tab_family_attribute : ""
    tab_product_family ||--o{ tab_product : "biến thể (family_id)"
    tab_attribute ||--o{ tab_attribute_value : ""
    tab_attribute_value }o--|| ANY_SOURCE : "source_type + source_id"
```

`ANY_SOURCE` là sản phẩm cha, biến thể, thương hiệu, nhà cung cấp... tùy `source_type`.

## 4. Cấu trúc từng bảng

Quy ước chung theo luật repo: khóa chính `id` BIGINT, cột loại / trạng thái là `SMALLINT` + `IntEnum`, bảng nghiệp vụ có
AuditMixin, ngưng dùng bằng `is_active` chứ không xóa.

### 4.1 Bộ mã dùng chung (IntEnum)

| Bộ mã | Giá trị |
|---|---|
| `SourceType` | 1 sản phẩm cha (`tab_product_family`) · 2 biến thể / SKU (`tab_product`) · 3 thương hiệu (`tab_brand`) · 4 nhà cung cấp · 5 phân loại (`tab_item_group`). Thêm loại mới là thêm một số, không đổi số cũ |
| `AttributeDataType` | 1 text · 2 number · 3 range · 4 select · 5 multi_select · 6 bool · 7 ref · 8 date (giữ như mục 5.1 tài liệu 01, thêm date) |
| `AttributeLevel` | 1 tầng cha (giá trị chung, con thừa hưởng) · 2 tầng biến thể (mỗi con một giá trị) |

### 4.2 `tab_attribute_group`: nhóm thuộc tính

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50) unique | `kich_thuoc`, `bao_bi`, `phap_ly`, `cong_thuc` |
| name | VARCHAR(255) | Nhãn hiện trên màn |
| sort_order | INT | Thứ tự khối trên form |
| is_active | BOOL | |

Nhóm chỉ để gom và xếp trên màn, không mang luật. Luật *dùng cho đối tượng nào* nằm ở thuộc tính (mục 4.4), vì cùng một
nhóm *Kích thước* có thuộc tính dùng cho nhà cung cấp (khổ in tối đa) lẫn thuộc tính không dùng được.

### 4.3 `tab_attribute`: từ điển thuộc tính

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50) unique | `mau_sac`, `dung_tich`, `chieu_cao`, `co_chai` |
| name | VARCHAR(255) | |
| group_id | BIGINT | Trỏ `tab_attribute_group` |
| data_type | SMALLINT | `AttributeDataType` |
| base_unit | VARCHAR(25) | ml, g, cm; số luôn lưu theo đơn vị gốc |
| ref_entity | VARCHAR(50) | Chỉ khi `data_type = ref`: `brand`, `supplier`, `company`, `product`; khai trong sổ đăng ký ở mã |
| is_filterable | BOOL | Hiện ở bộ lọc danh sách |
| sort_order, is_active | | |

### 4.4 `tab_attribute_option`: giá trị chọn sẵn

`attribute_id`, `code` (cố định), `label` (sửa được), `sort_order`, `is_active`. Giữ như tài liệu 01.

### 4.5 `tab_attribute_scope`: thuộc tính dùng được cho đối tượng nào

| Cột | Kiểu | Ghi chú |
|---|---|---|
| attribute_id | BIGINT | |
| source_type | SMALLINT | `SourceType` |
| | | Unique `(attribute_id, source_type)` |

Ví dụ: *Màu sắc* có hai dòng (1 sản phẩm cha, 2 biến thể), không có dòng 4 nên không gắn được cho nhà cung cấp. *Dải
thể tích đóng gói* chỉ có dòng 4 (nhà cung cấp gia công). Chọn bảng con thay vì một cột bitmask để đọc và lọc dễ, thêm
loại đối tượng mới không phải đổi cột.

### 4.6 `tab_attribute_template` và `tab_attribute_template_item`: mẫu

`tab_attribute_template`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code, name | | `TP_MY_PHAM` *Thành phẩm mỹ phẩm*, `VTBB_CHAI` *Chai, nắp*, `NCC_GIA_CONG` |
| source_type | SMALLINT | Mẫu này dùng khi tạo loại đối tượng nào (sản phẩm cha, nhà cung cấp...) |
| is_active | BOOL | |

`tab_attribute_template_item`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| template_id, attribute_id | BIGINT | Unique cặp này |
| level | SMALLINT | `AttributeLevel`; chỉ có nghĩa với mẫu của sản phẩm cha |
| is_variant_axis | BOOL | Chỉ khi `level = 2` |
| is_required | BOOL | Mặc định không (theo chốt 2 của tài liệu 01) |
| default_option_id | BIGINT | Giá trị gợi ý |
| sort_order | INT | |

`tab_item_group` thêm cột `default_template_id`: chọn phân loại *Chai* thì mẫu `VTBB_CHAI` được chọn sẵn, người dùng đổi
được. Mẫu không bắt theo phân loại: một mẫu dùng cho nhiều phân loại, một phân loại có thể chọn mẫu khác.

### 4.7 `tab_product_family`: sản phẩm cha (tầng trên SKU)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| code | VARCHAR(50) unique | Mã họ, không đụng `product_code` |
| name | VARCHAR(255) | *Dầu gội bưởi* |
| item_group_id | BIGINT | |
| template_id | BIGINT | Mẫu đã dùng lúc tạo, chỉ để tra lại |
| description | TEXT | Thông tin cấp họ (mô tả chung, ảnh để bảng ảnh riêng) |
| is_active | BOOL | |

`tab_product` thêm đúng hai cột, cả hai để trống được, không bảng chứng từ nào phải sửa:

| Cột | Kiểu | Ghi chú |
|---|---|---|
| family_id | BIGINT NULL, có chỉ mục | Trống = sản phẩm đơn |
| variant_key | VARCHAR(255) NULL | Chuỗi chuẩn hóa từ giá trị các trục, ví dụ `dung_tich=300-300;mui=buoi`. Unique `(family_id, variant_key)` để chặn hai SKU trùng tổ hợp |

### 4.8 `tab_family_attribute`: bộ thuộc tính thật của từng sản phẩm cha

Cùng cột với `tab_attribute_template_item` nhưng thay `template_id` bằng `family_id`. Đây là **chỗ ràng buộc biến thể**:
biến thể chỉ được mang thuộc tính có dòng ở đây với `level = 2`. Lúc tạo sản phẩm cha từ mẫu, các dòng mẫu được chép sang;
sửa mẫu về sau không động tới sản phẩm đã tạo (luật 5 của tài liệu 01), muốn áp lại thì bấm *Áp mẫu*.

### 4.9 `tab_attribute_value`: giá trị, một bảng cho mọi đối tượng

| Cột | Kiểu | Ghi chú |
|---|---|---|
| source_type | SMALLINT | `SourceType` |
| source_id | BIGINT | id dòng của bảng tương ứng |
| attribute_id | BIGINT | |
| value_text | VARCHAR(500) | text |
| value_num | DECIMAL(18,4) | number, bool (0/1), cận dưới của range |
| value_num_max | DECIMAL(18,4) | cận trên của range |
| value_date | DATE | date |
| value_option_id | BIGINT, mặc định 0 | select; multi_select là nhiều dòng |
| value_ref_id | BIGINT | ref |

Khóa và chỉ mục:

- Unique `(source_type, source_id, attribute_id, value_option_id)`: thuộc tính một giá trị có đúng một dòng
  (`value_option_id = 0` hoặc một lựa chọn), multi_select mỗi lựa chọn một dòng.
- Chỉ mục `(source_type, source_id)` để nạp cả bộ của một đối tượng; `(attribute_id, value_num)`,
  `(attribute_id, value_option_id)`, `(attribute_id, value_ref_id)` để lọc.

Bảng lịch sử `tab_attribute_value_log` (source_type, source_id, attribute_id, giá trị cũ, giá trị mới, ai, lúc nào) giữ
luật đổi quy cách ở mục 4a tài liệu 01.

## 5. Luật kiểm khi ghi giá trị

Mọi nơi ghi (form, nhập Excel, MCP, script) đi qua **một service** `set_attribute_values(source_type, source_id, values)`.
Service kiểm theo thứ tự:

| # | Luật | Ví dụ bị chặn |
|---|---|---|
| L1 | Thuộc tính phải có dòng phạm vi cho `source_type` này | Gắn *Màu* cho nhà cung cấp |
| L2 | Giá trị phải đúng kiểu; số quy về đơn vị gốc; select phải là lựa chọn đang dùng của đúng thuộc tính | Gõ chữ vào *Dung tích* |
| L3 | Biến thể có cha: thuộc tính phải có trong `tab_family_attribute` của cha với `level = 2` | Cha không khai *Chiều cao* thì con không gắn được *Chiều cao* |
| L4 | Thuộc tính `level = 1` chỉ ghi ở cha; con đọc thừa hưởng, không ghi đè | Sửa *Thương hiệu* trên từng con |
| L5 | Biến thể phải có đủ giá trị các trục; tổ hợp trục không trùng con khác cùng cha (`variant_key`) | Hai SKU cùng 300 ml mùi bưởi |
| L6 | SKU không có cha (sản phẩm đơn): chỉ kiểm L1, L2; gắn thêm, bớt thuộc tính tự do như tài liệu 01 | |
| L7 | Bỏ thuộc tính khỏi cha khi còn con mang giá trị: chặn, báo số con đang dùng | |
| L8 | Thuộc tính, lựa chọn đang có giá trị: chỉ ngưng dùng, không xóa (`reference_guard`) | |

Không có khóa ngoại thật cho `source_id` (kiểu đa hình). Bù lại bằng: chỉ ghi qua service, đối tượng nguồn chỉ ngưng dùng
chứ không xóa, và một script soát dòng mồ côi chạy theo lịch. Repo vốn đã nối bằng chuỗi mã không khóa ngoại nên không lạ.

## 6. Ví dụ chạy

**Thành phẩm có biến thể.** Tạo sản phẩm cha *Dầu gội bưởi*, chọn mẫu `TP_MY_PHAM`:

| Thuộc tính | Tầng | Trục | Giá trị |
|---|---|---|---|
| Thương hiệu (ref brand) | cha | | Dego Organic |
| Dòng sản phẩm | cha | | Chăm sóc tóc |
| Dung tích (range, ml) | biến thể | có | 300 / 500 |
| Mùi (select) | biến thể | có | Bưởi |
| Số đăng ký lưu hành (text) | biến thể | | mỗi quy cách một số |

Chọn trục 300 và 500 ml, hệ sinh hai biến thể; mỗi biến thể là một dòng `tab_product` với mã cấp theo luật đặt mã
(`HH0223`, `HH0224`), không ghép từ thuộc tính. Mã hậu tố kiểu `HH0223.1` là biến thể thứ ba cùng cha, chỉ khác ở thuộc
tính không phải trục (ví dụ đổi nhà gia công) — câu 1.4 vòng 2 sẽ chốt luật này.

**Vật tư bao bì không cần cha.** Chai `CPT0234` tạo thẳng là sản phẩm đơn, chọn mẫu `VTBB_CHAI`: cổ 44, 500 ml, 45 g,
tròn, trắng, PET. Giữ nguyên cách tài liệu 01 đã chốt; về sau muốn gom *chai tròn PET các dung tích* thì thêm cha rồi gán
`family_id`, không đổi mã.

**Thuộc tính cho đối tượng khác.** Nhà cung cấp gia công mẫu `NCC_GIA_CONG`: *Dải thể tích chiết rót* (range),
*Công nghệ đóng gói* (multi_select). Thương hiệu: *Màu nhận diện* (select). Cùng bảng giá trị, cùng bộ lọc.

## 7. Cái gì KHÔNG để làm thuộc tính

Thuộc tính chỉ là thông tin **mô tả**. Những thứ có luật nghiệp vụ riêng, có lịch sử, hoặc là khóa nối thì là cột hay bảng
riêng (đúng tám khối ở [bản đồ sản phẩm](../../san-xuat/nghien-cuu/23-ban-do-san-pham-du-lieu-va-quy-trinh.md)):

| Không làm thuộc tính | Để ở đâu |
|---|---|
| Mã, tên, tên hóa đơn, tên pháp lý, đơn vị tính | Cột của `tab_product` (mục 4c tài liệu 01) |
| Giá, giá vốn | Bảng giá có hiệu lực riêng; cấm cột giá trên sản phẩm |
| Tồn kho, lô, tình trạng lỗi | Bảng tồn; thương hiệu trong khóa tồn là cột của dòng tồn, không đọc từ thuộc tính |
| Định mức, công thức | Bảng định mức có phiên bản |
| Mã của nơi gia công, quy đổi đơn vị theo nơi gia công | Bảng đối chiếu mã theo nhà cung cấp |
| Trạng thái duyệt mã | Cột SMALLINT trên dòng mã |

Lớp bán hàng sau này (kênh bán, giá bán, ảnh theo kênh) thêm bảng nối vào `tab_product` hoặc `tab_product_family`, không
đổi gì ở thiết kế này.

## 8. So với thiết kế đã duyệt

| Tài liệu cũ | Bản này |
|---|---|
| `tab_item_group_attribute` (bộ gợi ý theo phân loại) | Thay bằng mẫu `tab_attribute_template`; phân loại trỏ tới mẫu mặc định. Hành vi giữ nguyên: chép lúc tạo, sửa được từng mã |
| `tab_product_attribute` (giá trị chỉ cho SKU) | Tổng quát thành `tab_attribute_value` theo `source_type`; SKU là `source_type = 2` |
| Họ sản phẩm *hoãn đến khi có hai mã chung họ*, nối bằng `family_code` | Làm cùng đợt, nối bằng `family_id` theo luật 4.1 tài liệu mô hình (trỏ dòng bảng khác thì dùng ID). Điều kiện kích hoạt coi như đã đủ: mã hậu tố HH và nhu cầu bán hàng |
| Không có nhóm thuộc tính, không có phạm vi | Thêm `tab_attribute_group`, `tab_attribute_scope` |

Luật bất biến của `tab_product` giữ nguyên hết: vẫn là SKU, `product_code` không đổi, không thêm bảng biến thể bên dưới,
không cột giá.

## 9. Cần chốt

1. Gắn **phạm vi** ở từng thuộc tính (đề xuất) hay ở nhóm thuộc tính?
2. Thuộc tính tầng cha có cho **con ghi đè** không? Đề xuất không (giống Akeneo), cần khác thì tách thành thuộc tính tầng
   biến thể.
3. Mã hậu tố `HH0223.1` là biến thể cùng cha (đề xuất) hay sản phẩm riêng? Chờ câu 1.4 vòng 2.
4. Đợt đầu làm những `source_type` nào: đề xuất sản phẩm cha, biến thể, nhà cung cấp; thương hiệu và phân loại để sau.

## 10. Nguồn tham khảo

- Saleor: tài liệu *Products*, *Product types*, *Attributes* tại docs.saleor.io (mô hình Product, ProductVariant,
  ProductType với hai danh sách thuộc tính, `variant_selection`).
- ERPNext: tài liệu *Item Variants*, *Item Attribute* tại docs.erpnext.com (Item mẫu `has_variants`, `variant_of`, sinh
  biến thể theo tổ hợp).
- Akeneo PIM: tài liệu *Families*, *Family variants*, *Attribute groups* tại help.akeneo.com (thuộc tính theo tầng, trục
  biến thể, giá trị tầng cha thừa hưởng).
- Nội bộ: [mo-hinh-du-lieu-san-pham.md](mo-hinh-du-lieu-san-pham.md), [01-thuoc-tinh-theo-phan-loai.md](01-thuoc-tinh-theo-phan-loai.md),
  [nghiên cứu mặt hàng ERPNext](../nghien-cuu/00-nghien-cuu-mat-hang-erpnext.md).
