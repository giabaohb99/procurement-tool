# 01. Cơ sở dữ liệu phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.6 (cập nhật theo trả lời vòng 2) | 25/12/2026 | NSU209 (A1 Điều phối) | Hiệu lực (chủ dự án cho dựng cơ sở dữ liệu ngày 10/12/2026, sửa dần khi làm) | Cấp số CR khi bắt đầu làm; duoc-CR-816 (P6: quyền, nhật ký, mục 9 và 15.1 điểm 34 đến 41); duoc-CR-818 (bảng phiên xem công thức, 15.1 điểm 43) |

## Cập nhật theo trả lời vòng 2 (bản 1.6, 25/12/2026)

Phòng Sản xuất trả lời xong vòng 2 ngày 24/12/2026 ([nguyên văn](../nghien-cuu/29-tra-loi-vong-2-2412.md), [đối chiếu với ERP](../nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md)). Bảng này chỉ ghi các ý **không trái**
quyết định cũ; các ý trái quyết định cũ nằm ở mục *Chờ chủ dự án quyết* của bản đối chiếu, tài liệu này chưa đổi theo. Chỗ nào mục này nói
khác thân tài liệu thì **theo mục này**.

| Câu | Phần được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| 8.3, 4.4 | Mục 4 (`loss_pct`), mục 11.6 và 14 (chính sách hao hụt) | Chính sách hao hụt theo nơi gia công chỉ là **ngưỡng so sánh** khi quyết toán và đối chiếu, không cộng vào lượng gửi nơi gia công | Giữ nguyên bảng, cột và hàm bung lượng. `loss_pct` trống là không cộng; dòng nào có ghi thì hàm vẫn nhân, nên phiếu định mức dùng để gửi hàng phải để trống ô này |
| 1.7, 1.8 | Mã hậu tố | Không tạo mã hậu tố mới; mã cũ giữ để tra | Chưa cần cột mã gốc cho mã mới; chỉ cần nếu muốn nối mã hậu tố cũ về mã gốc |

## Cập nhật theo trả lời sửa 11–12/12 (bản 1.4, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| SP-2.3 | Mục 4 (`biz_status`, `design_status`), mục 5 (`ProductBizStatus`) | Bốn trạng thái: thêm **Chờ duyệt** (mã mới lập, chưa được lên đơn) vào trước *Đang dùng*; *Ngưng hẳn* chỉ khi hết tồn và hết công nợ. Việc nơi gia công duyệt nhãn theo dõi trên đơn, không trên mã | `ProductBizStatus` thêm một số mới (không đổi số cũ 1, 2, 3; số mới là 4 *Chờ duyệt*), mã đang dùng giữ 1. Giá trị *Chờ nơi gia công duyệt* của `design_status` chuyển sang đơn hàng gia công. Đụng mã Sản phẩm (duoc-CR), chờ chủ dự án |
| SP-1.4 | Mục 4 (`is_stock_item`) | BTPCT không quản tồn | Khi tạo mã loại BTPCT thì mặc định `is_stock_item` = không; dữ liệu nạp cũng vậy |
| SP-1.9 | Định mức thuế | Phần khách mang qua chỉ tính là công ty chuẩn bị khi có hóa đơn mua lại | Dòng định mức thuế có chiều bên chuẩn bị; ghi khi làm phần định mức thuế |

Thuộc bộ tài liệu [Sản phẩm của phân hệ Sản xuất gia công](README.md). Đi cùng:
[danh sách báo cáo và bộ lọc](02-bao-cao-va-bo-loc.md) (căn cứ của mục chỉ mục),
[tài liệu nghiệm thu](03-nghiem-thu-co-so-du-lieu.md), [dữ liệu mẫu](du-lieu/mau-san-pham.json).

Bản 0.9 sửa theo **lượt rà độc lập ngày 10/12** (ba agent, mỗi agent một cụm, đối chiếu mã nguồn đang chạy và tệp thật):
11 điểm chặn và 29 điểm nên sửa, xử lý từng điểm ở mục 16. Thay đổi lớn so với bản 0.8: định mức có **dòng dõi phiên bản** và
**một quy tắc chọn bản** dùng chung; có **công thức bung lượng** chốt từng bước; pháp lý thêm tầng **hồ sơ pháp lý**; đồng bộ
cột trên mã đặt ở **một chỗ mọi đường ghi đều đi qua**; bỏ chỉ mục toàn văn; liệt kê đủ đường đọc, đường ghi, đường xóa của phần
đang chạy.

Bản 0.10 (cùng ngày) thiết kế lại cụm Pháp lý theo hướng chủ dự án chốt: **ít phải hỏi nhất, linh động nhất**. Mọi quan hệ của
pháp lý là nhiều với nhiều (hồ sơ với các bên, với thương hiệu, công ty, nơi gia công, mã); thiếu thông tin thì bỏ qua; kiểm
pháp lý **chỉ cảnh báo, không bao giờ chặn** lưu hay chặn lên đơn.

Bản 1.0 (cùng ngày) là bản trình duyệt: các điểm còn treo được **tự quyết theo nguyên tắc ít hỏi** và gom về mục 15; các giả
định về cơ sở dữ liệu đã **chạy thử trên MySQL 8.4 và SQLite**, kết quả ở mục 16.

Bản 1.2 (cùng ngày) thêm **ba điểm phần Kho cần** sau khi thiết kế Kho được rà: hàm bung lượng trả kèm số tầng và mã cha; hàm
đổi mã nhà cung cấp trả kèm hệ số và đơn vị bên họ; bộ mã tình trạng hàng thêm số 4 *chờ kiểm* (mục 4.7, 5, 6.7, 11.6). Không
đổi bảng nào.

Bản 1.1 (cùng ngày) sửa theo lượt **chạy thử với dữ liệu thật**: dựng đủ 16 bảng trên một database riêng, nạp tệp *Quản lý nhãn
mác* và *Pháp lý sản phẩm* bản 08/12, chạy ba hàm tính và 14 báo cáo (mục 16). Đổi: cách tách sheet danh sách tổng theo tiền
tố mã và nguồn định mức (mục 13); thêm đơn vị (mục 4.2); bảng ánh xạ tên nơi gia công (mục 15.2); hai bẫy khi viết truy vấn
pháp lý và cách hiện giấy hết hạn (mục 6.8); thêm mục 11.6 nói phần Kho bám vào những gì của phần Sản phẩm.

## Mục lục

1. [Mười nguyên tắc](#1-mười-nguyên-tắc)
2. [Danh sách bảng](#2-danh-sách-bảng)
3. [Sơ đồ quan hệ](#3-sơ-đồ-quan-hệ)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Trường hợp mẫu và ba quy tắc tính dùng chung](#6-trường-hợp-mẫu-và-ba-quy-tắc-tính-dùng-chung)
7. [Tệp dữ liệu mẫu đi vào bảng nào](#7-tệp-dữ-liệu-mẫu-đi-vào-bảng-nào)
8. [Luật kiểm khi ghi](#8-luật-kiểm-khi-ghi)
9. [Quyền, nhật ký, nhiều công ty](#9-quyền-nhật-ký-nhiều-công-ty)
10. [Chiến lược truy vấn và chỉ mục](#10-chiến-lược-truy-vấn-và-chỉ-mục)
11. [Ảnh hưởng tới phần đang chạy](#11-ảnh-hưởng-tới-phần-đang-chạy)
12. [Khác với thiết kế cũ](#12-khác-với-thiết-kế-cũ)
13. [Ánh xạ từ sheet và cách nạp](#13-ánh-xạ-từ-sheet-và-cách-nạp)
14. [Để sau](#14-để-sau)
15. [Điều đã tự quyết và dữ liệu cần cung cấp](#15-điều-đã-tự-quyết-và-dữ-liệu-cần-cung-cấp)
16. [Kết quả rà độc lập và cách xử lý](#16-kết-quả-rà-độc-lập-và-cách-xử-lý)

## 1. Mười nguyên tắc

1. **Mọi mã bình đẳng.** Thành phẩm, bán thành phẩm, vật tư bao bì, nguyên liệu, phí đều là một dòng của `tab_product` và
   dùng **cùng một bộ cột**. Không có cột hay bảng riêng cho một loại mã.
2. **Loại mã chỉ là nhãn.** `item_role` dùng để lọc và gợi ý, không quyết định mã được có gì. Việc mã có quản tồn, có theo
   lô hay không ghi bằng **cờ riêng**, không suy từ loại mã.
3. **Vai của một mã do quan hệ quyết định.** Mã là *thứ được làm ra* khi nó có định mức; là *thành phần* khi nó nằm trong
   dòng định mức của mã khác. Bán thành phẩm là cả hai.
4. **Một bảng định mức chung, nhiều tầng, nhiều bản.** Một mã có thể có nhiều bản định mức cùng hiệu lực (khác nơi làm, khác
   quy cách thùng); chứng từ chọn một bản, bản *mặc định* được điền sẵn. Chỗ nào cần chọn bản đều gọi **một hàm** (mục 6.6).
5. **Thông tin không của riêng mã thì không nằm trên mã.** Lượng ruột, tỷ trọng, quy cách thùng, nơi làm nằm trên **định
   mức**. Nơi được phép làm nằm trên **pháp lý**. Khách hàng, luồng hóa đơn nằm trên **chứng từ**.
6. **Cột thật cho thứ để tính hoặc để nối; tính chất cho thứ mô tả.** Thêm một tính chất là thêm dòng dữ liệu, không thêm
   cột. Người dùng tự thêm lựa chọn ngay trên màn.
7. **Bảng mới nối bằng id, có khóa ngoài thật.** Cột nối để `NULL` khi chưa có (không dùng số 0). Chép thêm `product_code` ở
   chỗ cần đọc nhanh và cần nối với chứng từ cũ đang nối bằng chuỗi mã.
8. **Luật phải đúng với mọi đường ghi.** Bảng sản phẩm đang có tám đường ghi (màn, CSV, Excel, tự tạo từ đơn, seed, script).
   Luật đồng bộ cột đặt ở **tầng ORM** (một chỗ mọi đường đi qua), không trông vào việc *chỉ service ghi* (mục 11.1).
9. **Giữ luật chung của ERP:** `product_code` không đổi; loại và trạng thái là `SMALLINT` + `IntEnum`, số đã cấp không đổi
   nghĩa; đổi bảng bằng migration; không đặt cột giá lên sản phẩm; không thêm bảng biến thể bên dưới.
10. **Ít phải hỏi nhất: chỗ nào có thể là nhiều với nhiều thì thiết kế nhiều với nhiều ngay.** Khi dữ liệu thật cho thấy một
    quan hệ có thể một hoặc nhiều (một tên pháp lý nhiều bên thuê, một hồ sơ áp cho nhiều thương hiệu), dùng bảng liên kết
    thay cho một cột, để không phải hỏi lại phòng và không phải đổi bảng về sau. Thiếu thông tin thì hệ thống **bỏ qua**, không
    đoán và không chặn.

## 2. Danh sách bảng

**16 bảng làm ở giai đoạn này: 3 bảng đã có (thêm cột) và 13 bảng mới.**

| Cụm | Bảng | Đã có hay mới | Một dòng là gì |
|---|---|---|---|
| **1. Mã** | `tab_product` | Đã có, thêm 15 cột, nới 2 cột chữ | Một mã, bất kể loại |
| | `tab_unit` | Đã có, thêm 5 cột, thêm unique tên | Một đơn vị, kèm nhóm và hệ số quy đổi |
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
| | `tab_legal_record` | Mới | Một **hồ sơ pháp lý** của tên đó (một dòng của sheet pháp lý); **mỗi pháp lý đúng một hồ sơ** (duoc-CR-919) |
| | `tab_legal_name_product` | Mới (duoc-CR-919) | Mã nào gắn pháp lý nào; một mã nhiều pháp lý, một pháp lý nhiều mã |
| | `tab_legal_record_party` | Mới | Một bên của hồ sơ (bên cho thuê, bên nhận thuê tên); một hồ sơ có nhiều bên |
| | `tab_legal_document` | Mới | Một giấy tờ có hạn của hồ sơ |
| | `tab_legal_record_scope` | Mới | Hồ sơ áp cho ai: một thương hiệu, một công ty, một nơi gia công hoặc một mã |

**Bảng thêm sau giai đoạn đầu (không nằm trong 13 bảng mới, dòng A1 của tệp 03 giữ nguyên):** `tab_formula_view_session` (duoc-CR-818,
`backend/app/modules/formula_view_session/`, migration `fvsess818`): một phiên xem công thức của một người trên một bản định mức, bảng máy ghi
(không `AuditMixin`), không khóa ngoài. Chi tiết ở mục 15.1 điểm 43.

**Dùng lại, không đổi cấu trúc:** `tab_file`, `tab_file_link` (khai thêm ba loại đối tượng, mục 11.4), `tab_item_group`,
`tab_company`.

**Không đụng:** `tab_brand` (thực chất là *bộ phận đặt hàng* của Thu mua); `tab_packaging_bom`, `tab_packaging_bom_part` (định
mức bao bì của cụm Giá nguyên vật liệu, mục 11.2).

**Chỗ để mã nguồn:**

| Thư mục `backend/app/modules/` | Bảng |
|---|---|
| `product/` (đã có) | `tab_product`, `tab_product_brand`, `tab_product_supplier_code` |
| `catalog/` (đã có) | `tab_unit` |
| `product_attribute/` (mới) | Bốn bảng tính chất |
| `bom/` (mới) | `tab_bom`, `tab_bom_line`, hàm chọn bản, hàm bung lượng |
| `legal_name/` (mới) | Năm bảng pháp lý, hàm tính tình trạng hạn |

## 3. Sơ đồ quan hệ

```mermaid
erDiagram
    tab_product_brand ||--o{ tab_product : "thương hiệu"
    tab_unit ||--o{ tab_product : "đơn vị tồn"
    tab_item_group ||--o{ tab_product : "phân loại"
    tab_legal_name ||--o{ tab_product : "tên pháp lý"
    tab_product ||--o{ tab_bom : "được làm ra theo"
    tab_supplier ||--o{ tab_bom : "nơi làm"
    tab_bom ||--o{ tab_bom : "thay bản trước"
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
    tab_legal_name ||--o| tab_legal_record : "hồ sơ"
    tab_legal_name ||--o{ tab_legal_name_product : "gắn cho"
    tab_product ||--o{ tab_legal_name_product : "có pháp lý"
    tab_legal_record ||--o{ tab_legal_record_party : "các bên"
    tab_legal_record ||--o{ tab_legal_document : "giấy tờ"
    tab_legal_record ||--o{ tab_legal_record_scope : "áp cho"
    tab_product_brand ||--o{ tab_legal_record_scope : ""
    tab_supplier ||--o{ tab_legal_record_scope : ""
    tab_product ||--o{ tab_legal_record_scope : ""
    tab_product ||--o{ tab_file_link : "hình, tệp"
```

## 4. Chi tiết từng bảng

### 4.0 Quy ước chung

**Năm cột chuẩn** có ở cả 13 bảng mới (`AuditMixin`), các bảng dưới không lặp lại: `id` BIGINT tự tăng, `created_at`,
`created_by`, `updated_at`, `updated_by`. Khóa chính của các bảng đã có (`tab_product`, `tab_unit`, `tab_item_group`,
`tab_supplier`, `tab_company`) đều là BIGINT nên khóa ngoài khớp kiểu.

**Khóa ngoài:** mọi cột đuôi `_id` trỏ sang bảng khác là khóa ngoài thật, `ON DELETE RESTRICT`, cho `NULL` khi chưa có. **Ba
ngoại lệ** không có khóa ngoài, service kiểm:

| Cột | Lý do |
|---|---|
| `tab_attribute_value.source_id` | Khóa đa hình |
| `tab_attribute_value.value_option_id` | Dùng số 0 thay `NULL` vì nằm trong khóa duy nhất (MySQL không chặn trùng khi có `NULL`) |
| `tab_bom.import_batch_id` | Theo nếp cũ của bảng lô nhập: số 0 là không thuộc lô nào |

**Dòng con xóa theo đầu phiếu** (`tab_bom_line`, `tab_attribute_option`, `tab_item_group_attribute`, các bảng con của pháp
lý): khai **cả hai** `ON DELETE CASCADE` ở cơ sở dữ liệu và `relationship(cascade="all, delete-orphan")` ở model. Mã luôn xóa
qua ORM để nhật ký thay đổi ghi được từng dòng con; cấm `query.delete()` hàng loạt trên các bảng này.

**Kiểu số:** lượng của định mức `DECIMAL(18,6)`; hệ số đơn vị `DECIMAL(24,10)`; tỷ trọng `DECIMAL(10,4)`. Tồn kho làm tròn 3 số
lẻ; phép tính lượng theo mục 6.7.

**Chuỗi:** cột chữ nhận từ người dùng có `max_length` ở schema. Bảng dưới ghi độ dài cho mọi cột chữ.

**Bài kiểm:** bộ kiểm backend chạy SQLite và **không bật khóa ngoài**. Bài kiểm của phần này dùng một fixture bật
`PRAGMA foreign_keys=ON`; riêng nhóm chạy trên MySQL ghi ở tệp nghiệm thu.

### 4.1 `tab_product` (đã có, thêm 15 cột)

Cột đang có: `code` (50), `name` (255), `invoice_name` (255), `legal_name` (chữ), `item_group` (chữ, 50), `unit` (chữ, 25),
`hh_code`, `hh_name`, `specs`, `is_active`. **Nới** `item_group` lên 100 và `unit` lên 100 cho bằng độ dài tên trong danh mục
(tránh lỗi khi chép tên xuống).

Cột thêm, **mã nào cũng dùng được**:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| item_role | SMALLINT, mặc định 0 | Loại mã, chỉ là nhãn (`ItemRole`) |
| item_group_id | BIGINT NULL, khóa ngoài | Phân loại theo id |
| stock_unit_id | BIGINT NULL, khóa ngoài | Đơn vị tồn |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu của mã, trỏ `tab_product_brand`. **`NULL` là dùng chung** |
| legal_name_id | BIGINT NULL, khóa ngoài | Pháp lý **chính** của mã (cái gắn đầu tiên, chữ của nó Thu mua đang hiển thị). Đủ mọi pháp lý nằm ở `tab_legal_name_product` |
| trade_name | VARCHAR(255) | Tên nhãn hiệu (tên thương mại in trên bao bì) |
| tax_code | VARCHAR(50) | Mã tương ứng trên sổ thuế, hóa đơn |
| biz_status | SMALLINT, mặc định 1 | Trạng thái sử dụng (`ProductBizStatus`) |
| design_status | SMALLINT, mặc định 0 | Trạng thái thiết kế, in ấn (`ProductDesignStatus`); 0 là không áp dụng |
| legal_status | SMALLINT, mặc định 0 | Trạng thái pháp lý **do người phụ trách chuyển tay** (`ProductLegalStatus`), chỉ dùng khi mã chưa có giấy tờ trên hệ thống (mục 6.8). Nhãn TAY, tách khỏi nhãn máy tính từ giấy tờ; giữ cả hai (16/12/2026) |
| is_stock_item | BOOL, mặc định có | Có quản tồn. Mã phí để *không* |
| track_lot | BOOL, mặc định không | Quản lý theo lô |
| shelf_life_days | INT NULL | Hạn dùng mặc định tính từ ngày sản xuất |
| design_note | VARCHAR(500) | Lưu ý về thiết kế, in ấn |
| search_text | VARCHAR(1200) | Chuỗi tìm kiếm đã bỏ dấu, chữ thường: mã + tên + tên nhãn hiệu + tên trên hóa đơn + `hh_code` + `hh_name`. Hệ thống tự dựng, cắt ở 1.200 ký tự |

**Luật đồng bộ, cài bằng sự kiện `before_flush` của ORM** (đã có tiền lệ ở bộ theo dõi thay đổi), nên đúng với cả tám đường ghi:

| Cặp cột | Luật |
|---|---|
| `biz_status` ↔ `is_active` | Đổi `biz_status`: `is_active` sai khi và chỉ khi là *ngưng* (3). Chỉ đổi `is_active` (đường cũ): `false` thì `biz_status` thành 3; `true` khi đang 3 thì thành 1; `true` khi đang 1 hoặc 2 thì giữ nguyên |
| `item_group_id` ↔ `item_group` | Có id thì **id thắng**, cột chữ là tên chép. Đường cũ chỉ gửi chữ: tra id theo tên đã chuẩn hóa (bỏ dấu, chữ thường, cắt khoảng trắng, bằng `core/text_fold`); không khớp thì giữ chữ, id để `NULL`, mã hiện ở báo cáo B16 |
| `stock_unit_id` ↔ `unit` | Như trên |
| `legal_name_id` ↔ `legal_name` | Có id thì cột chữ là tên chép. Đường cũ ghi chữ thì không tự tra id (tên pháp lý chỉ gắn ở màn mới) |
| `search_text` | Dựng lại mỗi khi một trong sáu cột nguồn đổi |

Đổi tên một đơn vị hoặc một phân loại trong danh mục thì **lan xuống** cột chữ của các mã đang trỏ tới nó (theo khuôn lan tên
sẵn có của hồ sơ nhân sự).

Ghi chú:

- **Mã hàng (mã HH) trở thành dòng thật** của bảng này. Phần Sản xuất không đọc, không ghi `hh_code`, `hh_name`; các đường cũ
  của Thu mua vẫn ghi hai cột đó như hiện nay. Theo kế hoạch của anh Bảo (`doc/erp/mat-hang/tai-lieu-ky-thuat/01-thuoc-tinh-theo-phan-loai.md`)
  hai cột này *thuộc tầng thành phẩm, giữ nguyên*: ô gõ tay, không khóa ngoài, không liên kết tự động tới mã thành phẩm thật (duoc-CR-832, 16/12/2026,
  anh Được chốt giữ nguyên, thêm chú thích ở form Thêm / Sửa sản phẩm).
  **Đề xuất, chưa làm:** về sau thay cặp ô gõ tay này bằng một ô chọn mã thành phẩm (loại mã 4) thật từ bảng sản phẩm để hết nhập trùng và có thể
  đối chiếu; cần Thu mua chốt vì ĐMH đang đọc `hh_code`, `hh_name` từ mã vật tư.
- **Mã *tạm ngưng* vẫn `is_active = true`**, nên Thu mua vẫn chọn và mua được; tạm ngưng chỉ là cảnh báo cho Sản xuất (mục 15).
- **Thương hiệu:** mã hàng và vật tư in riêng ghi thương hiệu; bán thành phẩm, chai, nắp, thùng dùng chung để `NULL`. Thương
  hiệu *sở hữu tồn kho* là chiều của phần Kho.
- **Khách hàng không nằm trên mã.**
- **Không có cột**: quy cách thùng, tỷ trọng, lượng ruột, nơi gia công (đều ở định mức); hình ảnh (bảng tệp đính kèm).
- **Dòng sản phẩm** (cột trên sheet DANH SÁCH TỔNG) **không nạp vào phân loại**, vì `tab_item_group` là phân loại vật tư của
  Thu mua (kèm số ngày quy định, dùng ở ô chọn yêu cầu mua hàng và biểu đồ trang chủ). Mã hàng mang phân loại *Thành phẩm*;
  dòng sản phẩm là một tính chất kiểu chọn.

**Điền lùi trong migration** (khớp bằng Python, không khớp bằng SQL vì bảng so chữ coi *HO* bằng *HỘ*):

| Cột | Cách điền |
|---|---|
| `item_group_id`, `stock_unit_id` | Theo tên đã chuẩn hóa; không khớp để `NULL` và đếm |
| `item_role` | Theo **bảng ánh xạ phân loại sang loại mã** (tệp dữ liệu riêng, lập từ danh mục phân loại thật, Thu mua xác nhận); phân loại không có trong bảng thì 0 |
| `biz_status` | 1 nếu `is_active`, ngược lại 3 |
| `search_text` | Dựng từ sáu cột nguồn |

Mọi mã phân loại `NL` phải có `item_role = 2` (quyền xem giá nguyên liệu đang nhận diện bằng đúng chữ `NL`). Chiều ngược lại
không bắt buộc: các phân loại *NL NK*, *NL Icare* được gắn loại mã nguyên liệu, còn quyền xem giá **giữ nguyên như hiện nay**
(mục 15).

### 4.2 `tab_unit` (đã có, thêm 5 cột): đơn vị và quy đổi vật lý

Bảng đang có `code` (unique), `name` (**chưa unique**), `is_active`. Dòng seed có mã bằng tên; dòng tạo trên màn mang mã `DVT…`.
Chứng từ nối đơn vị bằng **tên**.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| category | SMALLINT, mặc định 0 | Nhóm đơn vị (`UnitCategory`) |
| symbol | VARCHAR(25) | Ký hiệu hiện trên màn: ml, l, kg, cm |
| factor_to_base | DECIMAL(24,10) NULL | 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm. Để trống với nhóm đếm, đóng gói, chưa phân nhóm |
| is_base | BOOL | Đơn vị gốc của nhóm; mỗi nhóm vật lý đúng một |
| must_be_whole | BOOL | Lượng theo đơn vị này làm tròn lên số nguyên khi bung định mức (mục 6.7) và chặn số lẻ trên **chứng từ mới của Sản xuất, Kho**. Chứng từ Thu mua không đổi |

**Thứ tự trong migration:**

1. Liệt kê đơn vị trùng tên sau chuẩn hóa (*Kg* và *kg*); gộp về một dòng, sửa cột chữ của các mã đang dùng tên bị bỏ.
2. Thêm unique cho `name`.
3. Gán nhóm và hệ số theo bảng dưới; đơn vị không có trong bảng để nhóm 0.
4. Thêm dòng mới cho đơn vị chưa có.

| Tên (kèm cách viết khác gộp về) | Nhóm | Hệ số về gốc | Gốc | Số nguyên |
|---|---|---|---|---|
| Gram (g, gr) | 2 khối lượng | 1 | Có | |
| Kg (kg) | 2 | 1000 | | |
| Tấn | 2 | 1000000 | | |
| ML (ml) | 3 thể tích | 1 | Có | |
| Lít (L, lit) | 3 | 1000 | | |
| mm (mới) | 4 chiều dài | 1 | Có | |
| cm (mới) | 4 | 10 | | |
| m (mới) | 4 | 1000 | | |
| m2 (mới) | 5 diện tích | 1 | Có | |
| Cái, Bộ, Cây, Viên | 1 đếm | | | Có |
| Chai (mới), Thùng, Hộp, Bịch, Cuộn, Túi (cách viết *Túi/Gói* trên sheet gộp về đây), Can, Xô, Gói (mới), Lon (mới), Bao (mới) | 6 đóng gói | | | Có |

- Đổi cùng nhóm: `số đích = số nguồn × hệ số nguồn ÷ hệ số đích`.
- **Khác nhóm không tự đổi.** Riêng thể tích sang khối lượng đổi bằng **tỷ trọng** ghi trên định mức (mục 6.7).
- Luật đơn vị gốc và khóa hệ số cài bằng chốt trước khi tạo, trước khi sửa của bộ CRUD chung **và** ở đường nhập CSV chung
  (đường này hiện bỏ qua hai chốt đó).

### 4.3 `tab_product_brand` (mới): thương hiệu hàng hóa

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(25), unique | IDA, ABA |
| name | VARCHAR(100) | Tên hiện trên màn |
| order_dept_code | VARCHAR(25) | Mã *bộ phận đặt hàng* tương ứng ở `tab_brand` của Thu mua (ID, AB), để đối chiếu; không phải khóa ngoài |
| is_active | BOOL | |

Gác bằng khóa quyền `product` (không dùng khóa `brand`, khóa đó là của bộ phận đặt hàng).

### 4.4 `tab_bom` (mới): bản định mức của một mã

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(64), unique | Mã định mức (nới từ 50 ở P4: `BDM_` + mã 50 ký tự + `_NN` đã 57). Tự sinh `BDM_<mã sản phẩm>_<NN>`, NN là `version_no` hai chữ số (từ 100 thì ba); trùng một mã đã có thì thử NN + 1 tối đa 20 lần rồi 409. Người có quyền sửa được khi còn nháp (để giữ mã cũ của phòng) |
| product_id | BIGINT, khóa ngoài | Mã được làm ra |
| product_code | VARCHAR(50) | Bản chép mã |
| version_no | INT | Số thứ tự của bản **trong mã đó**, đếm mọi bản (cả bản thay thế lẫn bản cho nơi làm khác). Chỉ để phân biệt và sinh mã, không mang nghĩa dòng dõi |
| replaces_bom_id | BIGINT NULL, khóa ngoài, unique | **Bản mà bản này thay thế.** `NULL` là bản mới hẳn (nơi làm khác, quy cách thùng khác). Unique: một bản chỉ có một bản thay |
| status | SMALLINT | `BomStatus`: 1 nháp · 2 chờ duyệt · 3 hiệu lực · 4 hết hiệu lực. **Cột này quyết định bản có đang dùng được không** |
| is_default | BOOL | Bản điền sẵn cho bộ *mã, nơi làm, mục đích, công ty* của nó. Chỉ có nghĩa khi `status = 3`; rời trạng thái 3 thì hệ thống xóa cờ |
| processor_id | BIGINT NULL, khóa ngoài | Nơi làm theo bản này. `NULL` là dùng được ở mọi nơi |
| carton_qty | INT, mặc định 0 | **Quy cách thùng**: số đơn vị tồn của mã trong một thùng; 0 là không đóng thùng |
| box_qty | INT, mặc định 0 | **Quy cách hộp**: số đơn vị tồn của mã trong một hộp; 0 là không đóng hộp |
| base_qty | DECIMAL(18,4), mặc định 1 | Định mức tính cho bao nhiêu đơn vị của mã được làm ra (1 chai; 1.000 kg) |
| base_unit_id | BIGINT, khóa ngoài | Đơn vị của `base_qty`; phải **cùng nhóm** với đơn vị tồn của mã được làm ra |
| density | DECIMAL(10,4) NULL | **Tỷ trọng** của mã được làm ra theo bản này (kg trên một lít) |
| purpose | SMALLINT, mặc định 1 | `BomPurpose`: 1 nội bộ · 2 thuế |
| company_id | BIGINT NULL, khóa ngoài | Bắt buộc khi `purpose = 2`; phải trống khi `purpose = 1` |
| valid_from, valid_to | DATE NULL | Thời hạn của bản (đổi nghĩa ngày 28/12/2026, duoc-CR-918; trước đó chỉ để in và tra). Trống là không giới hạn; ngày cuối vẫn còn dùng |
| note | VARCHAR(500) | |
| import_batch_id | BIGINT, mặc định 0 | Lô nhập đã tạo dòng này |
| default_slot | BIGINT, cột sinh | `CASE WHEN status = 3 AND is_default = 1 THEN product_id END` |
| processor_key | BIGINT, cột sinh | `COALESCE(processor_id, 0)` |
| company_key | BIGINT, cột sinh | `COALESCE(company_id, 0)` |

- Unique `(product_id, version_no)`; unique `code`; unique `replaces_bom_id`.
- Unique `(default_slot, processor_key, purpose, company_key)`: cơ sở dữ liệu tự chặn hai bản mặc định trùng bộ. Ba cột sinh
  chỉ dùng `CASE` và `COALESCE` (kiểu ảo, như cột sinh đang chạy ở bảng lượt duyệt), nên chạy được cả trên SQLite của bài kiểm.
- **Nhiều bản cùng hiệu lực là bình thường**: cùng mã làm ở hai nơi; đóng thùng 20 và thùng 24.
- **Đổi quy cách thùng là bản khác**, vì mã vỏ thùng cũng đổi.

**Vòng đời một bản:**

| Việc | Hệ thống làm |
|---|---|
| Lập bản mới hẳn | `replaces_bom_id` trống; trạng thái nháp |
| Sửa một bản đang hiệu lực | Không sửa tại chỗ. Lập bản nháp chép từ bản đó, `replaces_bom_id` trỏ bản đó. Bản đó đã có bản thay đang nháp hoặc chờ duyệt thì mở bản thay ấy, không lập thêm |
| Bản nháp bị bỏ | Xóa hẳn được (chưa chứng từ nào dùng); `replaces_bom_id` được giải phóng |
| Chuyển bản lên hiệu lực | Trong **một giao dịch**, theo thứ tự: (1) nếu có `replaces_bom_id`: bản cũ sang *hết hiệu lực*, xóa `is_default` của bản cũ, ghi lại bản cũ có đang mặc định không; (2) đẩy xuống cơ sở dữ liệu; (3) bản mới sang *hiệu lực*, nhận `is_default` nếu bản cũ đang mặc định, hoặc nếu bộ của nó chưa có bản mặc định nào; (4) kiểm vòng lặp lại |
| Bản mặc định quá `valid_to` | Việc đêm (00:10, chạy lại 04:10) chuyển cờ sang bản kế tiếp cùng bộ: đang hiệu lực, đã tới `valid_from`, còn hạn; ưu tiên bản thay của chính nó, rồi ngày bắt đầu mới nhất, rồi `version_no` lớn nhất. Bản cũ sang *hết hiệu lực*. **Chưa có bản kế tiếp thì giữ bản cũ**, giao diện báo *Quá hạn*. Sửa `valid_to` hay lên hiệu lực thì áp ngay |
| Bản thay có `valid_from` ở tương lai | Lên hiệu lực nhưng chưa nhận cờ; `valid_to` của bản cũ đặt về hôm trước ngày đó, tới ngày máy tự đổi |
| Đặt một bản làm mặc định | Bản đang mặc định của cùng bộ bị xóa cờ trước, đẩy xuống, rồi mới đặt cờ bản mới; kiểm vòng lặp lại |
| Cột khóa khi đã hiệu lực | Mọi cột đầu phiếu và mọi dòng, trừ `note`, `valid_to`, `is_default` |
| Dòng định mức nơi khác đang **ghim** bản cũ | Giữ nguyên chỗ ghim; khi chọn bản, hệ thống đi theo chuỗi thay thế tới bản đang hiệu lực (mục 6.6); báo cáo B09 liệt kê chỗ ghim bản đã hết hiệu lực |

Mọi lần ghi định mức (lưu dòng, chuyển trạng thái, đổi mặc định, đổi ghim) chạy trong một **khóa tên** của cơ sở dữ liệu
(`GET_LOCK`), để hai người lưu cùng lúc không tạo vòng lặp hay hai bản thay cùng một bản.

Bản **thuế** để sẵn cột; dữ liệu nạp ở giai đoạn sổ thuế.

### 4.5 `tab_bom_line` (mới): thành phần của định mức

| Cột | Kiểu | Nghĩa |
|---|---|---|
| bom_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng. Chỉ mục thường `(bom_id, line_no)`, **không unique**, để đổi chỗ hai dòng không vướng |
| line_role | SMALLINT | Vai của dòng (`BomLineRole`) |
| component_id | BIGINT NULL, khóa ngoài | Mã thành phần, **bất kỳ mã nào**. `NULL` khi thành phần chưa có mã |
| component_code | VARCHAR(50) | Bản chép mã, hệ thống tự ghi |
| component_text | VARCHAR(255) | Mô tả khi chưa có mã, hoặc dòng công thức gửi nơi gia công |
| component_bom_id | BIGINT NULL, khóa ngoài | **Ghim bản định mức của thành phần**. `NULL` là để hệ thống chọn theo mục 6.6 |
| qty | DECIMAL(18,6) NULL | Lượng cần, tính theo `qty_basis`. Chỉ được để trống khi bên lo là nơi gia công và dòng không có mã |
| qty_basis | SMALLINT, mặc định 1 | `BomQtyBasis`: 1 cho `base_qty` đơn vị đầu ra · 2 cho **một thùng** · 3 cho **một hộp** |
| unit_id | BIGINT NULL, khóa ngoài | Đơn vị của `qty`; mặc định là đơn vị tồn của mã thành phần |
| density | DECIMAL(10,4) NULL | Tỷ trọng **ghi đè cho dòng này**, dùng khi thành phần chưa có định mức riêng (ruột mua ngoài, ruột chưa khai, nguyên liệu lỏng) |
| loss_pct | DECIMAL(5,2) NULL | Hao hụt cho phép, %. `NULL` là không cộng, tính là 0 (vòng 2 câu 8.3: lượng gửi không cộng hao hụt; chính sách chung chỉ để so sánh) |
| supplied_by | SMALLINT, mặc định 0 | Bên lo thành phần này (`BomSupplier`). *Bên mình* là công ty và thương hiệu của **đơn** dùng định mức, không ghi trên dòng |
| same_as_product_id | BIGINT NULL, khóa ngoài | Chỉ dòng ruột chưa có mã: mã hàng có **cùng ruột**. Phải trỏ về mã gốc (mã mà dòng ruột của nó không trỏ tiếp sang mã khác) |
| note | VARCHAR(255) | |

- Sửa dòng thì **cập nhật theo id**, không xóa rồi chèn lại (giữ nhật ký từng dòng và chỗ bám cho bảng phụ về sau).
- Một vai có nhiều dòng được (hai nhãn, ba vật tư khác).
- **Vai của cột *Nhãn chai / túi* trên sheet:** mã thuộc phân loại túi (túi đựng thay chai) vào vai 1 *bao bì chứa*; mã nhãn
  vào vai 3. Mỗi định mức nên có ít nhất một dòng vai 1; thiếu thì cảnh báo. Vai là dữ liệu trên dòng, sửa được (mục 15).
- Dòng vai phí (11, 12, 13) và mã không quản tồn: không kiểm đơn vị tồn, không trừ kho; chỉ dùng cho giá vốn.

### 4.6 Bốn bảng tính chất (mới)

Trên màn gọi là **thuộc tính** (duoc-CR-886, trước đó tài liệu gọi là *tính chất*): khối *Thuộc tính* ở trang mã và màn quản lý
*Sản xuất › Danh mục › Thuộc tính sản phẩm*. Phân loại nào được gắn thuộc tính thì mã thuộc phân loại đó có sẵn ô để nhập.

`tab_attribute`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | `co_chai`, `dung_tich`. Tự sinh từ tên bỏ dấu; trùng thì thêm hậu tố số (`mau`, `mau_2`) |
| name | VARCHAR(100) | Tên ô hiện trên màn |
| name_key | VARCHAR(100), unique | Tên đã bỏ dấu, chữ thường: chặn hai tính chất trùng tên |
| data_type | SMALLINT | `AttributeDataType`. Giai đoạn này dùng: 1 chữ · 2 số · 4 chọn · 6 có / không |
| unit_id | BIGINT NULL, khóa ngoài | Đơn vị gốc để lưu số. Chỉ kiểu số; số đếm thuần thì để trống |
| is_system | BOOL | Tính chất có sẵn của hệ thống |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |

`tab_attribute_option`: `attribute_id` (khóa ngoài, xóa theo đầu), `code` VARCHAR(50), `label` VARCHAR(100), `label_key`
VARCHAR(100), `sort_order` INT, `is_active` BOOL. Unique `(attribute_id, code)` và `(attribute_id, label_key)`.

`tab_attribute_value`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type | SMALLINT, mặc định 1 | `AttributeSourceType`: 1 sản phẩm |
| source_id | BIGINT | id của mã |
| attribute_id | BIGINT, khóa ngoài | |
| value_text | VARCHAR(500) | Kiểu chữ |
| value_num | DECIMAL(18,4) NULL | Kiểu số, **luôn theo đơn vị gốc**; kiểu có / không ghi 0 hoặc 1 |
| value_unit_id | BIGINT NULL, khóa ngoài | Đơn vị **người nhập đã chọn**. Phải trống khi tính chất không có đơn vị |
| value_option_id | BIGINT, mặc định 0 | Kiểu chọn; 0 khi không phải kiểu chọn |

Unique `(source_type, source_id, attribute_id, value_option_id)`.

`tab_item_group_attribute`: `item_group_id`, `attribute_id` (khóa ngoài, xóa theo đầu ở cả hai phía), `sort_order`. Unique cặp.
Phân loại thật của vật tư rải thành nhiều nhóm nhỏ (*Chai*, *Chai Pet*, *Chai Hdpe*...): bộ ô gán cho **từng** phân loại; màn
quản lý có nút chép bộ ô từ phân loại khác.

**Luật của tính chất** (đủ để viết API):

| Việc | Luật |
|---|---|
| Kiểu chọn (4) là chọn **một** | Lưu giá trị mới thì service thay dòng cũ; mỗi mã một dòng cho mỗi tính chất |
| Kiểu có / không | *Có* là dòng giá trị 1, *không* là dòng giá trị 0, *chưa ghi* là không có dòng. Ô lọc có ba lựa chọn tương ứng |
| Số đo lường có sẵn | Dung tích, trọng lượng, dài, rộng, cao, mép dán là kiểu số; người nhập gõ số và chọn đơn vị cùng nhóm |
| Khoảng | Không phải kiểu số: là một tính chất kiểu chọn do người dùng tạo, nhãn tự gõ, không quy đổi |
| Thêm **lựa chọn** mới khi đang nhập | Ai có `product.write` |
| Tạo **tính chất** mới, đổi tên, ngưng, gán cho phân loại | Ai có `product.approve` (người quản lý từ điển). Ngưng một tính chất ẩn ô của mọi mã nên không giao cho mọi người sửa mã |
| Đổi `data_type`, `unit_id` | Cấm khi tính chất đã có giá trị, **kể cả tính chất người dùng tạo** |
| Trần | Một tính chất tối đa 300 lựa chọn; một mã tối đa 60 giá trị |
| Gộp hai lựa chọn trùng | Ai có `product.approve` (duoc-CR-886): mã đang dùng chuyển sang lựa chọn đích, lựa chọn thừa bị xóa, ghi một dòng nhật ký |
| Gộp hai tính chất trùng | Để sau; trước mắt ngưng cái thừa |
| Xóa mã | Giá trị tính chất là dữ liệu **của mã**, service xóa cùng mã (mục 8 luật 1) |

### 4.7 `tab_supplier` (đã có, thêm 2 cột) và `tab_product_supplier_code` (mới)

`tab_supplier` thêm `is_processor` BOOL (là nơi gia công) và `is_internal` BOOL (nhà máy riêng của DEGO).

`tab_product_supplier_code`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài | |
| supplier_id | BIGINT, khóa ngoài | |
| supplier_item_code | VARCHAR(100), collation `utf8mb4_unicode_ci` ghim | Mã bên họ; để rỗng được khi họ chỉ có tên. Bỏ khoảng trắng hai đầu và ký tự định dạng vô hình trước khi lưu; so không phân biệt hoa thường, dấu |
| supplier_item_name | VARCHAR(255) | Tên bên họ |
| supplier_unit_id | BIGINT NULL, khóa ngoài | Đơn vị bên họ |
| conversion_factor | DECIMAL(18,6), mặc định 1 | 1 đơn vị bên họ bằng bao nhiêu đơn vị tồn của mình: `lượng của mình = lượng bên họ x conversion_factor`. Lớn nhất đúng `999999999999.999999`; tự tính khi hai đơn vị cùng nhóm vật lý (xem 15.1 điểm 33) |
| stock_condition | SMALLINT, mặc định 1 | `StockCondition`: 1 thường · 2 lỗi · 3 thu hồi (ruột lấy lại từ hàng lỗi; phòng gọi là *đổ thu*). Bảng này **chỉ nhận 1, 2, 3**; số 4 *chờ kiểm* là của phần Kho |
| is_default | BOOL | Mã ưu tiên khi đổi **từ mã mình sang mã họ**, trong bộ *mã mình, nhà cung cấp, tình trạng* |
| status | SMALLINT, mặc định 1 | `SupplierCodeStatus`: 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng. Tạo tay và nạp đều vào *chờ duyệt* |
| approved_at, approved_by | DATETIME NULL, BIGINT NULL | |
| note | VARCHAR(500) | |

Hai cột **sinh ảo** (P5, duoc-CR-815; chỉ để cơ sở dữ liệu chặn, không bao giờ gán): `default_slot` = `CASE WHEN is_default = 1 THEN 1 END` và
`resolve_slot` = `CASE WHEN status = 2 AND supplier_item_code <> '' THEN 1 END`. Ba khóa duy nhất: `uq_tab_psc_pair`
`(supplier_id, supplier_item_code, product_id, stock_condition)`; `uq_tab_psc_default` `(product_id, supplier_id, stock_condition, default_slot)`;
`uq_tab_psc_resolve` `(supplier_id, supplier_item_code, stock_condition, resolve_slot)`; cộng chỉ mục `ix_tab_psc_status`. `NULL` không đụng nhau nên chỉ
dòng mặc định, dòng đã duyệt có mã bị so: hai luật dưới đây do **cơ sở dữ liệu chặn**, không chỉ service. Bảng ghim `utf8mb4_unicode_ci` (không kế thừa
mặc định máy chủ `utf8mb4_0900_ai_ci`): so mã không phân biệt hoa thường, dấu, khoảng trắng cuối; `Đ` khác `D`.

| Luật | Nội dung |
|---|---|
| Một mặc định | Mỗi bộ *mã mình, nhà cung cấp, tình trạng* tối đa một dòng `is_default`; dòng đầu tiên của bộ tự thành mặc định. Ngưng hay xóa dòng mặc định thì dòng chưa ngưng kế tiếp nhận cờ (ưu tiên cặp đã duyệt, rồi `id` nhỏ nhất). Khóa duy nhất `uq_tab_psc_default` |
| Đổi ngược không mơ hồ | Trong các cặp **đã duyệt** có mã bên họ không rỗng: mỗi bộ *nhà cung cấp, mã bên họ, tình trạng* chỉ trỏ **một** mã mình. Duyệt cặp thứ hai trùng bộ thì bị chặn. Khóa duy nhất `uq_tab_psc_resolve` là lưới cuối khi hai người duyệt cùng lúc |
| Mã bên họ rỗng | Không dùng để đổi ngược; hàm đổi mã bỏ qua và báo |
| Duyệt cặp mã | Ai có `product.approve`; duyệt 1 đến 500 cặp, cả lô hoặc không gì. Sửa mã bên họ, đơn vị hay hệ số của cặp đã duyệt thì cặp về chờ duyệt |
| Hàm dùng chung | `resolve_supplier_item(nhà cung cấp, mã bên họ, tình trạng)` trả mã mình **kèm hệ số quy đổi và đơn vị bên họ**, hoặc không có; chỉ dùng cặp đã duyệt. **Đã làm (P5, duoc-CR-815)** ở `app.modules.product_supplier_code.resolve`, kèm bản nhiều mã `resolve_supplier_items` trả lý do khi không đổi được |

### 4.8 Năm bảng pháp lý (mới): nhiều với nhiều, chỉ cảnh báo

**Dữ liệu thật** (bản chép 08/12): sheet pháp lý có 366 dòng nhưng chỉ 262 tên. 54 tên lặp 2 đến 6 dòng; mỗi dòng có *bên cho
thuê ủy quyền*, *bên nhận thuê tên*, giấy tờ và hạn riêng. Trong 54 tên đó: 36 tên mỗi dòng một bên nhận thuê khác nhau, 15 tên
các dòng cùng một bên nhận, 3 tên lẫn lộn. Sheet danh sách mã hàng không có cột nào nói mã thuộc dòng nào.

**Cách thiết kế để không phải hỏi:** không giả định một tên có một hay nhiều bên, một hồ sơ áp cho một hay nhiều thương hiệu.
Mọi quan hệ là nhiều với nhiều; ngoài tên pháp lý, không có ràng buộc duy nhất nào bắt dữ liệu phải theo một khuôn.

| Quan hệ | Lưu ở |
|---|---|
| Một pháp lý có đúng một hồ sơ; cùng tên mà nhiều bên thuê là nhiều pháp lý trùng tên, khác mã | `tab_legal_record`, unique `legal_name_id` |
| Một hồ sơ có nhiều bên; một bên có mặt ở nhiều hồ sơ | `tab_legal_record_party` |
| Một hồ sơ có nhiều giấy tờ | `tab_legal_document` |
| Một hồ sơ áp cho nhiều thương hiệu, công ty, nơi gia công, mã; mỗi thứ đó có nhiều hồ sơ | `tab_legal_record_scope` |
| Một mã gắn nhiều pháp lý; nhiều mã chung một pháp lý | `tab_legal_name_product` (pháp lý chính ở `tab_product.legal_name_id`) |

`tab_legal_name`: tên dùng chung.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(50), unique | Sinh từ tên; trùng thì thêm hậu tố số |
| name | VARCHAR(255), unique | |
| category | SMALLINT | `LegalCategory` |
| active_ingredient | VARCHAR(500) | Công thức pháp lý (hoạt chất, hàm lượng) |
| search_text | VARCHAR(800) | Tên + hoạt chất, đã bỏ dấu |
| note | VARCHAR(500) | |
| is_active | BOOL | |

`tab_legal_record`: một hồ sơ pháp lý, tương ứng một dòng của sheet.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_name_id | BIGINT, khóa ngoài, xóa theo đầu | |
| record_no | INT | Số thứ tự của hồ sơ trong tên đó, để gọi tên trên màn (*Mekongvil 5SC, hồ sơ 2*) |
| biz_status | SMALLINT | `LegalBizStatus` |
| ownership_type | SMALLINT | `LegalOwnership` |
| supply_mode | SMALLINT | `LegalSupplyMode` |
| invoice_in_company_id | BIGINT NULL, khóa ngoài | Công ty nhận hóa đơn đầu vào |
| document_url | VARCHAR(500) | Đường dẫn thư mục hồ sơ |
| source_ref | VARCHAR(100) NULL, unique | Dấu vết dòng nguồn do script nạp tạo, để nạp lại không sinh hồ sơ trùng. Hồ sơ nhập tay để trống |
| note | VARCHAR(500) | Gồm cả *lý do thuê*, ghi chú tự do trên sheet |
| is_active | BOOL | |

Không có khóa duy nhất theo bên nhận: hai hồ sơ của cùng một tên, cùng một bên nhận vẫn hợp lệ (15 tên đang như vậy).

`tab_legal_record_party`: các bên của hồ sơ.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_record_id | BIGINT, khóa ngoài, xóa theo đầu | |
| party_role | SMALLINT | `LegalPartyRole`: bên cho thuê, ủy quyền · bên nhận thuê tên · đơn vị đứng tên đăng ký · khác |
| party_name | VARCHAR(255) | Tên như ghi trên giấy |
| company_id | BIGINT NULL, khóa ngoài | Khi bên đó là công ty trong holding |
| supplier_id | BIGINT NULL, khóa ngoài | Khi bên đó là một nhà cung cấp, nơi gia công đã có trong danh mục |
| note | VARCHAR(255) | |

Ô *bên nhận thuê tên* trên sheet ghi nhiều tên thì tách thành nhiều dòng.

`tab_legal_document`: giấy tờ của hồ sơ.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_record_id | BIGINT, khóa ngoài, xóa theo đầu | |
| doc_type | SMALLINT | `LegalDocType` |
| doc_no | VARCHAR(100) | |
| issued_date | DATE NULL | Ngày cấp, ngày đánh giá, ngày công bố |
| valid_from, valid_to | DATE NULL | |
| is_perpetual | BOOL | Giấy **vô hạn** |
| is_renewing | BOOL | **Đang gia hạn, đang ký**: giấy đã hết hoặc sắp hết hạn nhưng việc gia hạn đang làm |
| renewal_note | VARCHAR(255) | Đang ở bước nào, dự kiến xong khi nào |
| supplier_id | BIGINT NULL, khóa ngoài | Khi giấy tờ gắn với một nơi gia công |
| note | VARCHAR(500) | Gồm cả chữ ghi trong ô ngày của sheet khi ô đó không phải ngày |
| is_active | BOOL | **Gia hạn xong là thêm dòng mới và ngưng dòng cũ**; dòng đã ngưng không vào phép tính hạn |

`tab_legal_record_scope`: hồ sơ áp cho ai. Mỗi dòng trỏ **đúng một** đối tượng.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| legal_record_id | BIGINT, khóa ngoài, xóa theo đầu | |
| brand_id | BIGINT NULL, khóa ngoài | Một thương hiệu |
| company_id | BIGINT NULL, khóa ngoài | Một công ty phân phối |
| supplier_id | BIGINT NULL, khóa ngoài | Một nơi gia công được phép sản xuất |
| product_id | BIGINT NULL, khóa ngoài | Một mã cụ thể |
| relation_type | SMALLINT, mặc định 0 | `LegalRelation`, chỉ dùng cho dòng nơi gia công |
| note | VARCHAR(255) | |

Cách đọc phạm vi, xét **từng chiều** (thương hiệu, công ty, nơi gia công, mã):

| Hồ sơ | Nghĩa |
|---|---|
| Không có dòng nào ở một chiều | **Không giới hạn** chiều đó |
| Có các dòng ở một chiều | Chỉ áp cho các đối tượng được liệt kê |
| Không có dòng phạm vi nào | Áp cho mọi mã mang tên pháp lý đó. Đây là trạng thái ngay sau khi nạp từ sheet, vì sheet không ghi thương hiệu |

Cách tính tình trạng hạn và cách dùng phạm vi ở mục 6.8. **Bán thành phẩm dùng cho nhiều tên pháp lý**: không gắn tên cho ruột;
tên pháp lý của ruột suy qua các mã hàng dùng nó.

## 5. Bộ mã

23 bộ. Mỗi cụm một tệp `backend/app/core/<tên>_codes.py` khai `IntEnum` kèm `register(CodeSet(...))`, thêm một dòng import ở
`core/code_sets.py`, rồi chạy `gen_status_ts.py` sinh bản TypeScript. Số đã cấp không đổi nghĩa.

| Bộ mã | Giá trị |
|---|---|
| `ItemRole` | 0 chưa phân loại · 1 vật tư bao bì · 2 nguyên liệu · 3 bán thành phẩm · 4 thành phẩm · 5 phí, dịch vụ |
| `ProductBizStatus` | 1 đang dùng · 2 tạm ngưng · 3 ngưng |
| `ProductDesignStatus` | 0 không áp dụng · 1 đang thiết kế · 2 chờ nơi gia công duyệt · 3 đã duyệt · 4 đã in · 5 cần in lại · 6 bỏ |
| `ProductLegalStatus` | 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ (chuyển tay) |
| `LegalExpiryState` | 0 không có giấy tờ · 1 còn hạn · 2 sắp hết hạn · 3 thiếu ngày · 4 hết hạn, đang gia hạn · 5 hết hạn (số lớn hơn là xấu hơn; tính lúc đọc) |
| `ProductLegalDisplay` | 0 không áp dụng · 1 thiếu giấy tờ · 2 đủ · 3 còn hạn · 4 sắp hết hạn · 5 thiếu ngày · 6 hết hạn, đang gia hạn · 7 hết hạn · 8 chưa có hồ sơ áp dụng (giá trị hiện trên mã, tính lúc đọc) |
| `UnitCategory` | 0 chưa phân nhóm · 1 đếm · 2 khối lượng · 3 thể tích · 4 chiều dài · 5 diện tích · 6 đóng gói |
| `BomStatus` | 1 nháp · 2 chờ duyệt · 3 hiệu lực · 4 hết hiệu lực |
| `BomPurpose` | 1 nội bộ · 2 thuế |
| `BomLineRole` | 1 bao bì chứa (chai, can, xô, túi) · 2 nắp · 3 nhãn · 4 nhãn dán thùng · 5 thùng · 6 hộp · 7 vật tư khác · 8 ruột (bán thành phẩm) · 9 nguyên liệu · 10 phụ gia · 11 phí phối · 12 phí đóng gói · 13 chi phí khác |
| `BomQtyBasis` | 1 theo đơn vị đầu ra · 2 theo một thùng · 3 theo một hộp |
| `BomSupplier` | 0 chưa ghi · 1 bên mình · 2 khách · 3 nơi gia công |
| `AttributeDataType` | 1 chữ · 2 số · 3 khoảng · 4 chọn · 5 chọn nhiều · 6 có / không · 7 liên kết · 8 ngày (3, 5, 7, 8 chưa dùng) |
| `AttributeSourceType` | 1 sản phẩm · 2 thương hiệu · 3 nhà cung cấp · 4 phân loại (2, 3, 4 chưa dùng) |
| `StockCondition` | 1 thường · 2 lỗi · 3 thu hồi (ruột lấy lại từ hàng lỗi; phòng gọi là *đổ thu*) · 4 chờ kiểm (số 4 do phần Kho dùng cho hàng nhập chưa kiểm; cặp mã nhà cung cấp không dùng) |
| `SupplierCodeStatus` | 1 chờ duyệt · 2 đã duyệt · 3 ngưng dùng |
| `LegalCategory` | 1 thuốc BVTV · 2 phân bón · 3 chế phẩm · 4 chế phẩm sinh học · 5 chế phẩm diệt côn trùng · 9 khác |
| `LegalBizStatus` | 1 đang kinh doanh · 2 chưa kinh doanh · 3 ngưng kinh doanh (sau 6 tháng không có đơn) · 4 ngưng sử dụng · 5 cập nhật khi có nhu cầu |
| `LegalOwnership` | 0 chưa ghi · 1 sở hữu · 2 thuê tên độc quyền · 3 thuê tên đại trà · 4 độc quyền phân phối · 5 mua hàng thành phẩm · 6 nhận ủy quyền từ khách · 7 nhận ủy quyền từ khách có gia hạn pháp lý |
| `LegalSupplyMode` | 0 chưa ghi · 1 tự cấu thành · 2 mua thành phẩm |
| `LegalDocType` | 1 ủy quyền · 2 giấy đăng ký, lưu hành · 3 chứng nhận hợp quy · 4 công bố hợp quy · 5 thông báo tiếp nhận hợp quy · 6 hợp đồng nội bộ · 7 hợp đồng với nơi gia công |
| `LegalRelation` | 0 chưa ghi · 1 sở hữu · 2 phân phối · 3 thuê tên · 4 nhận ủy quyền |
| `LegalPartyRole` | 1 bên cho thuê, ủy quyền · 2 bên nhận thuê tên · 3 đơn vị đứng tên đăng ký · 9 khác |

`BomLineRole` 1 đến 5 trùng số với `PackagingRole` đang chạy. `AttributeSourceType`, `AttributeDataType`, `UnitCategory` giữ
đúng số của thiết kế cũ (riêng tên bộ đầu đổi từ *SourceType* để khỏi lẫn với bộ mã nguồn giá đang có).

## 6. Trường hợp mẫu và ba quy tắc tính dùng chung

Dữ liệu ở [tệp mẫu](du-lieu/mau-san-pham.json); mã có số 9 đứng đầu phần số là dữ liệu giả.

### 6.1 Thành phẩm HH5036

| Bảng | Dòng |
|---|---|
| `tab_product` | HH5036; loại mã thành phẩm; thương hiệu IDA; tên pháp lý Mekongvil 5SC; đơn vị tồn Chai |
| `tab_bom` | `BDM_HH5036_01`: hiệu lực, mặc định, nơi làm Hà Long, **quy cách thùng 20**, tính cho 1 Chai |
| `tab_bom_line` | Ruột: 1 l, chưa có mã, *Nước vàng - Dòng V1*, cùng ruột với HH5103 · Chai CHT0151: 1 · Nắp NAP0157: 1 · Nhãn NHG5036: 1 · Nhãn dán thùng NHG5036: 1 cho một thùng · Thùng THC0078: 1 cho một thùng |
| `tab_attribute_value` | Dạng ruột: nước · Màu ruột: vàng |

### 6.2 Bán thành phẩm cũng là thứ được làm ra (BTPR9001, giả)

| Bảng | Dòng |
|---|---|
| `tab_product` | BTPR9001; loại mã bán thành phẩm; dùng chung; đơn vị tồn Kg; quản lý theo lô |
| `tab_bom` | `BDM_BTPR9001_01`: tính cho **1.000 Kg**, nơi làm dùng chung, **tỷ trọng 1,05** |
| `tab_bom_line` | Nguyên liệu NLT9001: 52,6 kg, bên mình lo · Nguyên liệu NLT9002: 947,4 kg, nơi gia công lo · Phí phối PPT9001: 1.000 kg |

### 6.3 Vật tư bao bì có thương hiệu, tên pháp lý, hình ảnh (NHG5036)

Một dòng `tab_product` loại mã vật tư bao bì, thương hiệu IDA, tên pháp lý Mekongvil 5SC, trạng thái thiết kế *đã duyệt*; tính
chất chất liệu, dài 28 cm, rộng 13 cm, mép dán 1,5 cm (lưu 280, 130, 15 mm); tệp thiết kế nhãn; mã bên nhà in. Vật tư ghép từ
thứ khác thì lập định mức cho chính nó.

### 6.4 Nguyên liệu (NLT9001, giả)

Một dòng `tab_product` loại mã nguyên liệu, phân loại giữ `NL`, quản lý theo lô; gắn được tên pháp lý riêng, giấy chứng nhận,
mã bên nhà cung cấp, định mức riêng nếu pha sẵn từ nguyên liệu khác.

### 6.5 Một mã, hai nơi làm, hai quy cách thùng; rồi sửa một bản

| Bản | `version_no` | Thay bản | Nơi làm | Thùng | Trạng thái | Mặc định |
|---|---|---|---|---|---|---|
| `BDM_X_01` | 1 | | Hà Long | 20 | Hết hiệu lực | |
| `BDM_X_02` | 2 | | Basel | 24 | Hiệu lực | Có (cho Basel) |
| `BDM_X_03` | 3 | `BDM_X_01` | Hà Long | 20 | Hiệu lực | Có (cho Hà Long) |

Bản 01 và 02 là hai bản mới hẳn cho hai nơi. Bản 03 là lần sửa của bản 01 (đổi mã nắp): khi lên hiệu lực nó đẩy bản 01 sang hết
hiệu lực và nhận cờ mặc định của Hà Long. Lịch sử của một bản đi theo chuỗi `replaces_bom_id`, không theo số phiên bản.

### 6.6 Quy tắc chọn bản định mức (một hàm, mọi nơi cùng gọi)

Đầu vào: mã cần chọn bản; nơi làm; mục đích; công ty; bản ghim (nếu có). Đầu ra: một bản, hoặc *không có* kèm lý do.

| Bước | Lấy | Ghi chú |
|---|---|---|
| 1 | Bản ghim | Nếu bản ghim đã hết hiệu lực: đi theo chuỗi bản thay thế tới bản đang hiệu lực; chuỗi đứt thì sang bước 2 và cảnh báo |
| 2 | Bản mặc định đang hiệu lực của đúng bộ *mã, nơi làm, mục đích, công ty* | |
| 3 | Bản mặc định đang hiệu lực có nơi làm *dùng chung* (`NULL`), cùng mục đích, công ty | |
| 4 | Không có | Trả *không có*, **không đoán**. Nơi gọi hiện cảnh báo |

- Bung tầng dưới: nơi làm, mục đích, công ty lấy **của bản cha**.
- Thẻ sản phẩm không truyền nơi làm: mã chỉ có một bản mặc định thì lấy bản đó; có nhiều thì trả danh sách để người dùng chọn.
- Gọi ở: thẻ sản phẩm (B03), phiếu định mức và bung lượng (B04), tra ngược nhiều tầng (B06), mã chưa đủ điều kiện (B09), đối
  chiếu định mức cũ (B14), sáu hàm đọc của Giá nguyên vật liệu (mục 11.2).

### 6.7 Công thức bung lượng

Đầu vào: bản định mức đã chọn; lượng cần làm `Q` theo đơn vị tồn của mã đầu ra.

| Bước | Công thức |
|---|---|
| 1 | Đổi `Q` sang đơn vị của `base_qty` bằng hệ số đơn vị (hai đơn vị cùng nhóm) |
| 2 | Dòng theo đơn vị đầu ra: `lượng = Q ÷ base_qty × qty × (1 + hao hụt ÷ 100)` |
| 3 | Dòng theo thùng: `lượng = (Q ÷ carton_qty) × qty × (1 + hao hụt ÷ 100)`. Số thùng **để lẻ**, chưa làm tròn |
| 4 | Dòng theo hộp: như bước 3 với `box_qty` |
| 5 | Đổi `lượng` từ đơn vị của dòng về đơn vị tồn của thành phần. Cùng nhóm: dùng hệ số. Thể tích sang khối lượng: nhân tỷ trọng, lấy theo thứ tự `density` của dòng → `density` của bản thành phần đã chọn theo mục 6.6. Thiếu tỷ trọng: giữ đơn vị của dòng và gắn cảnh báo |
| 6 | **Cộng** các dòng cùng *mã thành phần, bên lo* trong một lần bung |
| 7 | **Làm tròn sau khi cộng**: đơn vị tồn có `must_be_whole` thì làm tròn lên số nguyên; còn lại làm tròn 3 số lẻ |
| 8 | Thành phần có định mức: lấy lượng **sau bước 7** làm `Q` của tầng dưới, chọn bản theo mục 6.6, lặp lại. Hao hụt vì vậy **nhân dồn** qua các tầng |

- Hao hụt `NULL` tính là 0. Dòng `qty` trống không ra lượng.
- Dòng không có mã: vẫn trả dòng kèm chữ mô tả và lượng theo đơn vị của dòng; không trừ kho, không bung tiếp.
- Một mã xuất hiện ở hai vai (nhãn và nhãn dán thùng) được cộng thành một lượng nếu cùng bên lo.
- Mỗi lần bung là cho **một dòng của một đơn**; hai đơn bung riêng, không cộng trước khi làm tròn.
- Bung bằng mã Python, mỗi tầng một truy vấn lấy các bản và dòng của cả tầng; dừng và **báo lỗi** khi quá 10 tầng.

**Ví dụ kiểm (dùng làm số mong đợi của bài kiểm):** HH5036, ruột đã có mã BTPR9001.

| Thành phần | 2.000 chai | 802 chai |
|---|---|---|
| Ruột BTPR9001 | 2.000 l × 1,05 = 2.100 kg | 802 l × 1,05 = 842,1 kg |
| Chai CHT0151, nắp NAP0157 | 2.000 | 802 |
| Nhãn NHG5036 (nhãn + nhãn dán thùng) | 2.000 + 100 = 2.100 | 802 + 40,1 = 842,1 → **843** |
| Thùng THC0078 | 100 | 40,1 → **41** |
| Nguyên liệu NLT9001 | 110,46 kg | 44,294 kg |
| Nguyên liệu NLT9002 | 1.989,54 kg | 797,806 kg |
| Phí phối PPT9001 | 2.100 kg | 842,1 kg |

### 6.8 Quy tắc kiểm pháp lý (một hàm, chỉ cảnh báo)

**Kết quả của hàm này không bao giờ chặn lưu, chặn lên đơn hay chặn sản xuất.** Nó chỉ ra một nhãn và một câu cảnh báo. Giấy
đã hết hạn mà việc gia hạn đang làm thì vẫn lên đơn được; người lập đơn ghi lý do đi tiếp (phần yêu cầu sản xuất).

*Hôm nay* lấy theo giờ Việt Nam (`core/vn_time.vn_today`) và truyền vào truy vấn. Ngưỡng *sắp hết hạn* 180 ngày, để ở cấu hình.

**Bước 1. Tình trạng của một giấy** (chỉ giấy `is_active`):

| Trường hợp | Tình trạng |
|---|---|
| `is_perpetual` | Còn hạn |
| Có `valid_to`, còn trên 180 ngày | Còn hạn |
| Có `valid_to`, còn từ 0 đến 180 ngày | Sắp hết hạn |
| Có `valid_to`, đã qua, `is_renewing` | Hết hạn, đang gia hạn |
| Có `valid_to`, đã qua | Hết hạn |
| Không có `valid_to`, loại chứng nhận hoặc công bố hợp quy (sheet chỉ ghi ngày cấp) | Còn hạn |
| Không có `valid_to`, các loại khác | Thiếu ngày |

*Thông báo tiếp nhận hợp quy* có ngày hết hạn trên sheet nên **được xét hạn như giấy khác** (chủ dự án chốt 10/12/2026). Với dữ
liệu thật, trong các hồ sơ đang kinh doanh có 38 giấy đã hết hạn thì 30 là loại này; vì vậy màn và báo cáo phải **hiện rõ
giấy nào** (loại giấy, số, ngày hết) làm hồ sơ rơi vào *hết hạn*, không chỉ hiện nhãn chung.

**Bước 2. Tình trạng của một hồ sơ:** không có giấy nào đang dùng → *không có giấy tờ*; có → lấy giấy **xấu nhất** theo thứ tự
*hết hạn* > *hết hạn, đang gia hạn* > *thiếu ngày* > *sắp hết hạn* > *còn hạn*.

**Bước 3. Chọn hồ sơ áp cho một mã.** Đầu vào: mã (cho biết tên pháp lý và thương hiệu); tùy chọn thêm công ty và nơi làm
(khi gọi từ một đơn).

| Bước | Việc |
|---|---|
| a | Lấy hồ sơ đang dùng của **mọi pháp lý** gắn trên mã (`tab_legal_name_product`) |
| b | Với từng chiều (mã, thương hiệu, công ty, nơi gia công): hồ sơ **có** dòng phạm vi ở chiều đó, và đầu vào **có** giá trị ở chiều đó, mà giá trị không nằm trong các dòng → loại hồ sơ. Đầu vào **không có** giá trị ở chiều đó (chưa biết công ty, chưa chọn nơi làm) → bỏ qua chiều đó, không loại |
| c | Còn lại từ một hồ sơ trở lên: kết quả là tình trạng **tốt nhất** trong các hồ sơ còn lại (chỉ cần một hồ sơ còn hạn là mã làm được), kèm danh sách từng hồ sơ để xem |
| d | Không còn hồ sơ nào: kết quả *chưa có hồ sơ áp dụng* |

**Bước 4. Giá trị hiện trên mã** (`ProductLegalDisplay`):

| Mã | Giá trị hiện |
|---|---|
| Không gắn tên pháp lý | `legal_status` chuyển tay (0, 1, 2) |
| Tên pháp lý chưa có hồ sơ nào, hoặc các hồ sơ áp dụng đều không có giấy tờ | `legal_status` chuyển tay |
| Không hồ sơ nào áp cho mã | Chưa có hồ sơ áp dụng |
| Còn lại | Tình trạng tốt nhất ở bước 3 |

Hệ quả với dữ liệu nạp từ sheet: hồ sơ chưa có dòng phạm vi nào nên **mọi mã của một tên đều dùng chung các hồ sơ của tên đó**,
không ai phải chọn hồ sơ cho từng mã. Khi Pháp lý muốn chặt hơn (hồ sơ này chỉ của thương hiệu A) thì thêm dòng phạm vi, kết quả
tự đổi, không phải sửa bảng hay sửa mã.

Lọc và xếp theo tình trạng ở danh sách: nối với bảng dẫn xuất gom `tab_legal_document` theo `legal_record_id` (vài trăm dòng),
không cần lưu lại.

**Giữ hai nhãn pháp lý, nói rõ nguồn (chủ dự án chốt 16/12/2026, duoc-CR-829).** Một mã có thể mang hai nhãn khác nhau và cả hai
đều đúng nghĩa của mình: *Tình trạng giấy tờ (máy tính)* suy ra từ hồ sơ và giấy (`ProductLegalDisplay`, hàm kiểm của mục này) và
*Trạng thái pháp lý (người phụ trách đặt)* là cột `legal_status` người phụ trách chuyển tay, **không** đổi theo giấy. Không gộp về
một nguồn. Việc làm rõ chỉ ở nhãn và chú thích: tab *Pháp lý* của mã ghi tên từng dòng kèm chú thích khi rê chuột; ô lọc, cột bảng,
hộp đổi trạng thái và lịch sử sửa đều ghi *(người phụ trách đặt)*; đường `GET /api/products` ghi trong mô tả rằng lọc `legal_status`
có thể bỏ sót mã có giấy hết hạn. Danh sách mã chưa có cột hay ô lọc theo nhãn máy tính; nếu sau này thêm thì phải ghi nguồn ngay
trong tiêu đề, hoặc cho lọc theo cả hai.

**Hai bẫy khi viết truy vấn này** (gặp thật lúc chạy thử):

| Bẫy | Cách viết đúng |
|---|---|
| Gom giấy tờ theo hồ sơ bằng `LEFT JOIN`: hồ sơ không có giấy nào vẫn ra một dòng rỗng, biểu thức tình trạng coi dòng đó là giấy *thiếu ngày* | Biểu thức tình trạng của giấy mở đầu bằng điều kiện *không có dòng giấy thì trả rỗng*; hồ sơ không có giấy ra tình trạng 0 |
| `LATERAL` chạy trên MySQL nhưng không chạy trên SQLite của bộ kiểm | Điều kiện phạm vi viết bằng `EXISTS` đặt thẳng trong hàm gom (`SUM(CASE WHEN ...)`, `MIN(CASE WHEN ...)`) |

Bản chạy được của cả hàm này, kèm 11 tình huống kiểm, nằm ở [script chạy thử](du-lieu/chay-thu/03-truy-xuat.py).

## 7. Tệp dữ liệu mẫu đi vào bảng nào

Mỗi khối của [tệp mẫu](du-lieu/mau-san-pham.json) có dòng `_table` ghi bảng đích. Tệp ghi **mã hoặc tên** ở mọi chỗ nối; script
nạp đổi thành id.

| Khối trong JSON | Vào bảng | Khóa để nối |
|---|---|---|
| `units` | `tab_unit` | `name` (unique sau khi dọn) |
| `product_brands` | `tab_product_brand` | `code` |
| `products` | `tab_product` | `code` |
| `attributes` | `tab_attribute`, `tab_attribute_option` (mảng `options`) | `code` |
| `item_group_attributes` | `tab_item_group_attribute` | tên phân loại + mã tính chất |
| `attribute_values` | `tab_attribute_value` | `product_code` + `attribute_code` |
| `boms` | `tab_bom`, `tab_bom_line` (mảng `lines`) | `code` của định mức; `component_code` |
| `supplier_codes` | `tab_product_supplier_code` | `product_code` + `supplier_code` + tình trạng |
| `legal_names` | `tab_legal_name`; mảng `records` vào `tab_legal_record` kèm `parties`, `documents`, `scopes` | `code` của tên; `record_no` |
| `processors` | `tab_supplier` (chỉ bật cờ) | `code` |
| `files` | `tab_file`, `tab_file_link` | loại đối tượng + mã |
| `production_card_example`, `explode_example`, `column_mapping` | Không lưu | |

## 8. Luật kiểm khi ghi

**Mã**

1. `product_code` không đổi. Xóa mã: giá trị tính chất và liên kết tệp là dữ liệu của mã, xóa cùng mã; mã đang được **bảng
   khác** trỏ tới (định mức, dòng định mức, cặp mã nhà cung cấp, chứng từ) thì không xóa được, chỉ ngưng, màn báo đang dùng ở
   đâu. Luật này áp cho **cả năm đường xóa** (mục 11.5).
2. `is_active` và `biz_status` luôn khớp theo bảng ở mục 4.1, ở mọi đường ghi.
3. Đơn vị tồn: đổi từ **trống sang có** luôn được; đổi từ đơn vị này sang đơn vị khác bị chặn khi mã đã có tồn hoặc biến
   động kho. Áp cho cả cột chữ `unit` ở đường cũ.
4. Đổi trạng thái sang giá trị xấu hơn (ngưng, cần in lại, bỏ, thiếu giấy tờ) qua **đường API đổi trạng thái của Sản xuất**
   bắt buộc có ghi chú. Đường cũ (màn Thu mua, CSV, Excel) không có ô ghi chú nên không bắt.
5. **Kiểm pháp lý chỉ cảnh báo, không bao giờ chặn**: mã thiếu hồ sơ, giấy hết hạn, nơi làm ngoài phạm vi đều lưu được và lên
   đơn được (mục 6.8).

**Định mức**

6. Mã được làm ra và mã thành phần là mã đang dùng. `component_id` để trống thì `component_text` phải có nội dung.
7. **Không vòng lặp, xét theo mã**: đi từ mã được làm ra qua dòng định mức của **mọi bản chưa hết hiệu lực** (mọi nơi làm, cả
   bản nháp), không được quay lại chính nó. Kiểm khi lưu dòng, khi chuyển hiệu lực, khi đổi mặc định, khi đổi ghim. Quá 10
   tầng thì **chặn**.
8. Mỗi bộ *mã, nơi làm, mục đích, công ty* có tối đa một bản mặc định đang hiệu lực (cơ sở dữ liệu chặn).
9. Bản đang hiệu lực không sửa tại chỗ (mục 4.4). Mỗi bản có tối đa một bản thay. Bản đã có chứng từ dùng không xóa.
10. `qty` lớn hơn 0 (trừ trường hợp được để trống); `base_qty` lớn hơn 0; `loss_pct` trống hoặc từ 0 đến 100.
11. `purpose = 2` thì phải có `company_id`; `purpose = 1` thì `company_id` trống.
12. Dòng `qty_basis = 2` mà `carton_qty = 0`, dòng `qty_basis = 3` mà `box_qty = 0`: **cảnh báo** (không chặn, để nạp được dữ
    liệu đang có); khi bung, dòng đó không ra lượng.
13. `processor_id` là nhà cung cấp có `is_processor`. Nơi làm là nhà máy riêng thì dòng không ghi *nơi gia công lo* (cảnh
    báo). Nơi làm ngoài phạm vi của mọi hồ sơ pháp lý áp cho mã thì cảnh báo.
14. `component_bom_id` phải là bản định mức của đúng mã ở `component_id`.
15. `base_unit_id` cùng nhóm với đơn vị tồn của mã được làm ra (chặn). Đơn vị của dòng cùng nhóm với đơn vị tồn của thành
    phần, hoặc thể tích với khối lượng (cảnh báo khi thiếu tỷ trọng, khi khác nhóm, khi thành phần chưa có đơn vị tồn).
16. `same_as_product_id` trỏ về mã gốc, không trỏ thành chuỗi.
17. Kiểm ghép từ tính chất, lệch thì cảnh báo: bao bì chứa và nắp cùng cổ chai; số chai một thùng của mã thùng bằng `carton_qty`.

**Tính chất, đơn vị, pháp lý, mã nhà cung cấp**

18. Giá trị đúng kiểu; số đổi về đơn vị gốc; đơn vị người nhập cùng nhóm với đơn vị gốc; kiểu chọn chỉ nhận lựa chọn **đang
    dùng** của đúng tính chất; mỗi mã một dòng cho mỗi tính chất.
19. Tính chất và lựa chọn đang có giá trị chỉ ngưng, không xóa. Tính chất đã có giá trị không đổi kiểu, không đổi đơn vị.
    Không trùng tên sau khi bỏ dấu.
20. Mỗi nhóm đơn vị vật lý đúng một đơn vị gốc, hệ số bằng 1; đơn vị đã có dữ liệu dùng thì không sửa hệ số; tên đơn vị không trùng.
21. Giấy tờ: `valid_to` không trước `valid_from`. Mỗi dòng phạm vi của hồ sơ pháp lý trỏ đúng một đối tượng (một trong bốn
    cột), không trùng dòng trong cùng hồ sơ.
22. Cặp mã nhà cung cấp: một mặc định mỗi bộ; cặp đã duyệt không trùng bộ *nhà cung cấp, mã bên họ, tình trạng*; cặp chờ
    duyệt không được hàm đổi mã dùng.

## 9. Quyền, nhật ký, nhiều công ty

**Nguyên tắc (chủ dự án chốt 10/12):** ai có quyền thì xem được; mọi lượt xem phần nhạy cảm và mọi lượt sửa đều ghi nhật ký.
Không thêm lớp gác theo dòng.

| Khóa quyền | Áp cho | Ghi chú |
|---|---|---|
| `product` (đã có) | Mã, tính chất của mã, thương hiệu, danh sách tính chất | `write`: sửa mã, thêm lựa chọn. `approve`: quản lý từ điển tính chất, duyệt cặp mã nhà cung cấp |
| `bom` (mới) | Định mức mọi tầng | Tách khỏi `product` vì định mức của ruột là công thức phối |
| `legal_name` (mới) | Tên pháp lý, hồ sơ pháp lý, các bên, giấy tờ, phạm vi áp dụng, nơi được phép | `write` gồm cả đổi **giá trị** `legal_status` trên mã (đổi `biz_status`, `design_status` cần `product.write`; gửi lại nguyên giá trị không đòi quyền). `export`: xuất danh sách tên pháp lý (B10) |
| `supplier` (đã có) | Cờ nơi gia công | |

Lưu ý quan trọng khi cài:

- **`product.read` là quyền của mọi tài khoản** (vai trò mặc định). Vì vậy danh sách cặp mã nhà cung cấp (B13) và danh sách nơi
  được phép làm **không** gác bằng `product.read`. Cặp mã nhà cung cấp gác *một trong hai* `bom.read`, `supplier.read`; **nơi được phép**
  (ma trận B12, thẻ sản phẩm) gác *một trong hai* `bom.read`, `legal_name.read` — **không** nhận `supplier.read` (ma trận có số hồ sơ,
  quan hệ, hạn; `supplier.read` nằm trong `_CATALOG_READ` của mọi vai danh mục). Sửa ở duoc-CR-816, xem 15.1 điểm 12 và 34.
- Ô chọn nơi gia công đi **đường riêng chỉ trả mã và tên**, gác bằng *một trong hai* `bom.read`, `legal_name.read` (đã có tiền
  lệ ô chọn rút gọn ở Đặt xe và Giá nguyên vật liệu).
- Vai trò Quản lý thu mua đang **tự nhận mọi hành động trên khóa quyền mới**. `bom` và `legal_name` phải đưa vào danh sách
  khóa hệ thống của seed để không bị cấp tự động.
- **Bốn vai trò mẫu** (duoc-CR-816, P6; seed chỉ tạo khi thiếu, **chưa gán ai**, vai đã có trên database không đổi): `mfg_manager`
  (Quản lý sản xuất), `mfg_bom_editor` (Lập định mức và khai mã), `mfg_legal` (Pháp lý), `mfg_bom_viewer` (Xem định mức, không `bom.export`).
  Ma trận ở `seed.py` (`STD_ROLES`), mô tả ở `ROLE_DESCRIPTIONS`. Người quản trị gán ở màn Phân quyền sau khi triển khai.
- 16 báo cáo ở tệp 02 không phải báo cáo của phân hệ Báo cáo, không cần khóa xem từng báo cáo.

**Mười ba chỗ phải khai khi thêm hai khóa `bom`, `legal_name`** (skill *them-entity-moi* đang ghi thiếu):

| # | Chỗ |
|---|---|
| 1 | `core/permissions.py`: danh sách khóa và nhãn |
| 2 | `core/scoping.py`: phạm vi `PUBLIC` |
| 3 | Bài canh đếm khóa quyền: 92 thành 94 |
| 4 | Bài canh luật bất biến của phạm vi: lý do `PUBLIC` và danh sách controller miễn trừ |
| 5 | `seed.py`: vai trò mẫu và danh sách khóa hệ thống |
| 6 | Giao diện v2: kiểu khóa quyền và nhóm quyền *Sản xuất* |
| 7 | `core/action_catalog.py`: hành động mới, gồm hành động *xem công thức* |
| 8 | Bài canh độ dài ô chữ: khai module và bảng mới |
| 9 | Bài canh đường vòng lấy bản ghi theo id, nếu controller có `db.get` |
| 10 | `core/file_registry.py` và `core/attachment_scope.py` (mục 11.4) |
| 11 | `core/reference_guard.py` và sổ tham chiếu của danh mục (mục 11.5) |
| 12 | `core/all_models.py`: khai model của ba module mới |
| 13 | Bộ che trường của nhật ký thay đổi cho dòng định mức (xem dưới) |

**Nhật ký:**

| Việc | Ghi ở đâu, lưu ý |
|---|---|
| Tạo, sửa, ngưng, đổi trạng thái | Bộ theo dõi thay đổi **tự động** ở tầng ORM cho mọi bảng mới, không phải khai. Điều kiện: ghi qua ORM từng dòng (mục 4.0), sửa dòng theo id, lưu tính chất theo phần chênh |
| Thay đổi ở bảng con (tính chất, cặp mã, dòng định mức) | Nhật ký thay đổi chỉ biết bảng và id của dòng con. Mỗi lần lưu ghi thêm **một dòng hành động ở cấp mã hoặc cấp định mức** tóm tắt thay đổi, để lịch sử của một mã thấy đủ |
| Hành động kèm ghi chú | `core/audit.py` |
| **Xem công thức** | Hành động `formula_view` (nhóm XEM), ghi ở **sáu đường đọc** trả dòng vai nguyên liệu (9) hoặc phụ gia (10): mở chi tiết, bung lượng, thẻ sản phẩm (khi trả dòng), tra ngược, in, xuất một bản. So phiên bản qua hai lượt mở. Bảy đường ghi không ghi (đã có `bom_change` / `bom_status`). **Chống lặp:** một dòng mỗi (người, bản) trong 10 phút (đồng hồ MySQL), tối đa 100 bản mỗi lượt, một câu chèn. Không đếm vào hồ sơ cách làm việc |
| Giá trị cũ và mới của dòng định mức trong nhật ký thay đổi | **Lưu giá trị thật** và che **lúc đọc** (không che lúc ghi như P4): `core/change_log_read_policy.py`; ai thiếu `bom.read` thấy `null` kèm `mask_reason`. Mọi đường trả giá trị nhật ký đi qua chính sách này (bài canh quét `app/`). Đường lịch sử theo bản ghi `GET /api/product-history` cho người có quyền thấy "đổi từ bao nhiêu sang bao nhiêu" |
| Xuất tệp có bộ lọc | Ghi `tab_export_log` (`entity`, `row_count`, `filename`, `filter_summary`, `file_id = 0`, không lưu tệp); không dùng đường xuất chung vì đường đó nạp cả bảng |
| Nạp bằng script | Ghi một dòng tổng hợp cho mỗi lần nạp: tệp nguồn, số thêm, sửa, bỏ |

**Nhiều công ty:** danh mục dùng chung cho mọi công ty trong holding. Cột công ty chỉ có ở `tab_bom.company_id` (bộ định mức
thuế), `tab_legal_record.invoice_in_company_id`, cột công ty của các bên và của phạm vi hồ sơ pháp lý.

## 10. Chiến lược truy vấn và chỉ mục

Căn cứ: 16 báo cáo ở [02-bao-cao-va-bo-loc.md](02-bao-cao-va-bo-loc.md).

### 10.1 Quy mô dự kiến

| Bảng | Số dòng ban đầu | Sau ba năm (ước) |
|---|---|---|
| `tab_product` | khoảng 20.000 | 40.000 |
| `tab_bom` | khoảng 5.000 | 20.000 |
| `tab_bom_line` | khoảng 30.000 | 150.000 |
| `tab_attribute_value` | khoảng 10.000 | 100.000 |
| `tab_product_supplier_code` | vài nghìn | 20.000 |
| Năm bảng pháp lý | 262 tên, 366 hồ sơ, khoảng 2.000 giấy tờ | 5.000 |

Dữ liệu **nhỏ**. Chiến lược: chỉ mục đúng theo bộ lọc, không phân vùng, không bảng tổng hợp, không bộ nhớ đệm riêng, **không
chỉ mục toàn văn**.

**Vì sao bỏ chỉ mục toàn văn:** tiền lệ ở phân hệ Văn bản cho thấy bộ tách ngram bỏ các cụm chứa từ dừng một chữ, nên những từ
hay tìm nhất (*nap*, *ida*, *aba*, *bao*) có thể ra 0 dòng; chỉ mục phải dựng lại với từ dừng tắt sau mỗi lần khôi phục; bài
kiểm SQLite không chạy được. Với 40.000 dòng, tìm `LIKE` trên `search_text` đủ nhanh và không có bẫy nào trong số đó.

### 10.2 Chỉ mục

| Bảng | Chỉ mục | Phục vụ |
|---|---|---|
| `tab_product` | `(item_role, is_active, code)` | Danh sách theo loại mã |
| | `(item_group_id, is_active, code)` | Lọc theo phân loại; điểm vào của lọc theo tính chất |
| | `(brand_id, item_role)` | Lọc theo thương hiệu |
| | `(legal_name_id)` | Mã theo tên pháp lý; lan cảnh báo hạn |
| | `(biz_status, design_status)` | Mã chưa đủ điều kiện lên đơn |
| `tab_unit` | unique `(name)`, `(category, is_base)` | Khóa tên; đơn vị cùng nhóm |
| `tab_bom` | unique `(code)`, unique `(product_id, version_no)`, unique `(replaces_bom_id)`, unique `(default_slot, processor_key, purpose, company_key)` | Tra theo mã định mức; các bản của một mã; chuỗi thay thế; bản mặc định |
| | `(processor_id, status)` | Mã làm ở một nơi gia công |
| | `(updated_at)` | Danh sách định mức xếp theo ngày sửa |
| `tab_bom_line` | `(bom_id, line_no)` | Đọc các dòng của một bản |
| | `(component_id, line_role, bom_id)` | Tra ngược; đếm số sản phẩm dùng một vật tư cho Giá nguyên vật liệu |
| | `(component_bom_id)`, `(same_as_product_id)` | Chỗ ghim; các mã cùng ruột |
| `tab_attribute` | unique `(code)`, unique `(name_key)` | |
| `tab_attribute_option` | unique `(attribute_id, code)`, unique `(attribute_id, label_key)` | |
| `tab_attribute_value` | unique `(source_type, source_id, attribute_id, value_option_id)` | Nạp cả bộ ô của một mã |
| | `(attribute_id, value_option_id, source_type, source_id)` | Lọc theo tính chất kiểu chọn |
| | `(attribute_id, value_num, source_type, source_id)` | Lọc theo tính chất kiểu số |
| `tab_item_group_attribute` | unique `(item_group_id, attribute_id)` | Bộ ô của một phân loại |
| `tab_product_supplier_code` | unique `(supplier_id, supplier_item_code, product_id, stock_condition)` | Tra ngược từ mã bên họ (B13) |
| | unique `(product_id, supplier_id, stock_condition, default_slot)`, unique `(supplier_id, supplier_item_code, stock_condition, resolve_slot)` | Một mặc định mỗi bộ; đổi ngược không mơ hồ; cặp của một mã. Chỉ mục `(product_id, supplier_id)` của bản cũ **thay bằng** khóa duy nhất đầu tiên (cùng hai cột đầu) |
| | `(status)` | Cặp chờ duyệt |
| `tab_legal_name` | unique `(code)`, unique `(name)`, `(category)` | |
| `tab_legal_record` | unique `(legal_name_id)`, unique `(source_ref)`, `(biz_status)` | Mỗi pháp lý một hồ sơ; nạp lại không trùng |
| `tab_legal_name_product` | unique `(product_id, legal_name_id)`, `(legal_name_id)` | Pháp lý của mã; mã của pháp lý |
| `tab_legal_record_party` | `(legal_record_id, party_role)`, `(company_id)`, `(supplier_id)` | Các bên của hồ sơ; hồ sơ của một bên |
| `tab_legal_document` | `(legal_record_id, doc_type)`, `(valid_to)` | Giấy tờ của một hồ sơ; giấy sắp hết hạn |
| `tab_legal_record_scope` | `(legal_record_id)`, `(brand_id)`, `(company_id)`, `(supplier_id)`, `(product_id)` | Phạm vi của một hồ sơ; hồ sơ áp cho một thương hiệu, công ty, nơi gia công, mã |

Khóa ngoài nào chưa có chỉ mục riêng thì MySQL tự tạo; không khai trùng.

### 10.3 Bảy truy vấn chính và cách chạy

| # | Truy vấn | Cách chạy |
|---|---|---|
| T1 | Danh sách mã theo loại, phân loại, thương hiệu, phân trang | Lọc trên `tab_product`; chỉ lấy cột của danh sách; tình trạng pháp lý và *có định mức* lấy bằng một truy vấn gom cho các mã của trang |
| T2 | Tìm theo chữ | `code LIKE 'chữ%' OR search_text LIKE '%chữ đã bỏ dấu%'`; chữ dưới 2 ký tự không tìm. Quét bảng, chấp nhận ở quy mô này |
| T3 | Lọc theo tính chất | Đi từ chỉ mục phân loại của `tab_product`; mỗi điều kiện một `EXISTS` trên chỉ mục tính chất |
| T4 | Thẻ sản phẩm của một mã (truy vấn nóng nhất) | **Số truy vấn cố định**, không tăng theo số dòng định mức: mã → các bản mặc định (chọn theo mục 6.6) → dòng kèm mã thành phần → hồ sơ pháp lý của tên kèm phạm vi → giấy tờ của các hồ sơ đó |
| T5 | Bung định mức nhiều tầng | Mã Python, mỗi tầng một truy vấn `IN` (mục 6.7) |
| T5b | Kiểm vòng lặp | **Duyệt từng tầng bằng Python (P4, duoc-CR-814)**, mỗi tầng một truy vấn `IN` theo mã qua mọi bản chưa hết hiệu lực, cả chiều xuống lẫn chiều lên, đọc khóa (`FOR SHARE`), trần 10 tầng cho cả chuỗi đi qua mã đang lưu. Không dùng `WITH RECURSIVE ... UNION`: bản đó quét cả dữ liệu (đo 13,9 giây ở một báo cáo khác) |
| T6 | Tra ngược vật tư dùng ở đâu | `tab_bom_line` theo `component_id`, nối `tab_bom` đang hiệu lực |
| T7 | Giấy tờ sắp hết hạn và các mã bị ảnh hưởng | `tab_legal_document` theo khoảng `valid_to`, nối hồ sơ pháp lý, nối mã theo `legal_name_id`, lọc theo phạm vi của hồ sơ |

### 10.4 Luật viết truy vấn

1. Danh sách **phân trang và xếp tại máy chủ**, luôn có khóa phụ `id`; ô trống xuống cuối (dùng `core/sort_order.py`). Hàm xếp
   chung sinh biểu thức nên MySQL **có sắp xếp ngoài**; chấp nhận, đo bằng thời gian.
2. Danh sách không `SELECT *`; phần chi tiết nạp khi mở mã.
3. Không truy vấn lặp theo dòng: gom id của một trang rồi lấy phần phụ bằng một truy vấn `IN`.
4. Lọc theo tính chất dùng `EXISTS`. Ngoại lệ: **xếp** theo một tính chất kiểu số thì nối một lần với bảng giá trị.
5. Xuất tệp đọc theo lô 1.000 dòng theo khóa chính.
6. Nghiệm thu đo **thời gian** trên dữ liệu đã nạp đủ; `EXPLAIN` chỉ để chẩn đoán khi vượt ngưỡng.

## 11. Ảnh hưởng tới phần đang chạy

### 11.1 Thu mua: đường ghi và đường đọc bảng sản phẩm

**Tám đường đang ghi `tab_product`** (luật đồng bộ ở mục 4.1 phải đúng với cả tám):

| # | Đường ghi | Chỗ trong mã |
|---|---|---|
| 1 | Sửa trên màn (PATCH) | `product/service.py`, `product/schema.py` |
| 2 | Nhập CSV của màn sản phẩm | `product/controller.py` |
| 3 | Nhập Excel danh mục | `import_tool/catalog_import.py` |
| 4 | Tự tạo mã tối thiểu khi nhập đơn | `import_tool/po_import.py` |
| 5 | Seed dữ liệu mẫu | `seed.py` |
| 6 đến 8 | Script nạp sản phẩm, lịch sử mua, lịch sử khảo sát | `backend/scripts/` |

Nhập lại CSV: tệp xuất không có cột trạng thái, nên đường nhập **không được đụng `is_active` của mã đã có** khi tệp không có
cột đó (sửa nhỏ ở đường CSV; hiện nó đặt lại thành đang dùng). Còn một script sinh SQL thô sửa `invoice_name`: sau khi chạy
phải chạy script dựng lại `search_text`.

**Đường đọc.** Thêm khoảng 11.800 mã hàng sẽ làm đầy màn Thu mua nếu không lọc. Lọc đặt **ở từng điểm dưới đây**, cấm đặt ở
tầng truy vấn chung. Tham số mở: `item_role__in` (bộ lọc toán tử sẵn có).

| Nhóm | Đường | Xử lý |
|---|---|---|
| **Lọc mặc định** chỉ loại mã 0, 1, 2 | Danh sách và xuất CSV của sản phẩm (mọi ô chọn mã của hai giao diện gọi đường danh sách này) | Lọc khi không truyền `item_role__in` |
| | Công cụ AI tìm mã, lập nháp, tra thị trường (hai công cụ sau chỉ nhận khi tìm ra đúng một mã, mà tên mã hàng trùng phần lớn tên nhãn) | Lọc |
| | Số đếm và biểu đồ trang chủ | Lọc |
| | Xuất Excel chung của danh mục sản phẩm | Lọc |
| **Không được lọc** (tra đúng mã, tự điền, chống trùng) | Lấy một mã theo id; nhập CSV, Excel, nhập đơn, nhập khảo sát (nạp sẵn mọi mã để chống trùng); tự điền và kiểm mã khi lưu dòng yêu cầu mua hàng, đơn mua hàng; lịch sử mua; báo cáo dòng; kiểm danh mục của bảng giá; các hàm của Giá nguyên vật liệu; phạm vi tệp đính kèm | Giữ nguyên |
| **Truyền tham số để thấy mọi loại** | Màn Sản phẩm của Sản xuất (khi làm phần màn hình); ô chọn mã của Kho (mọi mã có quản tồn); ô tham chiếu của Hồ sơ | Truyền tham số (mục 15) |

Hợp đồng dữ liệu trả về chỉ **thêm trường**. Thu mua muốn lập yêu cầu mua cho mã loại 4, 5 (mua thành phẩm, phí gia công): đường
lưu vẫn nhận mọi mã; nút *tìm cả mã hàng* ở ô chọn làm khi Thu mua cần (mục 15).

### 11.2 Định mức bao bì của Giá nguyên vật liệu

`tab_packaging_bom`, `tab_packaging_bom_part` đang được cụm Giá nguyên vật liệu dùng thật. Chủ dự án xác nhận 10/12: dữ liệu
trong hai bảng này chưa chính thống, phải nhập chuẩn lại; **bảng định mức chung làm mới hoàn toàn**, sau đó sửa Giá nguyên vật
liệu sang đọc bảng chung.

**Cụm đó đang chạm hai bảng cũ ở đâu** (soát mã nguồn 10/12):

| Loại | Chỗ |
|---|---|
| Đọc để tính (sáu hàm) | `load_bom_rows`, `usage_by_code`, `component_codes_query` (`bom_parts_service.py`); `build_bom_pairs`, `count_bom_products` (`history_product_pairs.py`); đường `fg-options` của `history_controller.py` (ô chọn sản phẩm, tự truy vấn) |
| Nơi gọi sáu hàm | Tác động giá, tổng hợp theo sản phẩm, bảng giá, giá gần nhất, lịch sử theo sản phẩm, công cụ trợ lý |
| Màn định mức cũ | Danh sách, chi tiết, lọc, xếp qua bộ CRUD chung (`bom_controller.py`) |
| Ghi (ba đường) | Màn nhập, nhập Excel, xóa theo lô nhập |
| Cách tính đang giả định | Mỗi mã hàng một định mức; **mỗi vai một mã**; mỗi vai dùng 1 đơn vị; nhãn dán thùng và thùng chia cho quy cách thùng. Giao diện, tệp Excel, khóa xếp và lọc đều theo *mỗi vai một phần tử* |

**Hướng xử lý: không chép dữ liệu, chuyển ở sáu hàm đọc sau một công tắc.**

| Bước | Việc | Ai |
|---|---|---|
| 1 | Nhập định mức chuẩn vào bảng chung | Phòng Sản xuất, script nạp |
| 2 | Giá nguyên vật liệu chạy nguyên trên bảng cũ; bảng cũ vẫn được sửa như thường. Không thêm tính năng mới cho màn định mức cũ | Người giữ cụm |
| 3 | Viết bản thứ hai của **sáu hàm đọc**, lấy từ bảng chung; chọn nguồn bằng một công tắc cấu hình (mặc định bảng cũ). Viết bộ dựng dữ liệu bài kiểm cho bảng chung (bộ hiện có dựng bảng cũ ở khoảng 30 tệp bài kiểm) | Người giữ cụm, cùng người làm định mức |
| 4 | Bật công tắc trên dev, so từng màn; mã lệch xem ở báo cáo B14. Lệch giải thích hết thì bật trên prod | Người giữ cụm, chủ dự án duyệt |
| 5 | Khóa màn định mức cũ và nhập Excel cũ (chỉ xem); chạy ổn một kỳ thì bỏ hai bảng cũ, ba đường ghi và công tắc | Người giữ cụm |

**Quy tắc đọc từ bảng chung ở bước 3:**

| Việc | Quy tắc |
|---|---|
| Chọn bản | Hàm ở mục 6.6 với nơi làm *dùng chung*, mục đích nội bộ. Mã chỉ có bản mặc định theo nơi làm cụ thể: lấy bản có `version_no` nhỏ nhất trong các bản mặc định, và B14 liệt kê mã đó |
| Vai có **nhiều dòng** | Giai đoạn chuyển giữ hợp đồng *mỗi vai một phần tử*: lấy dòng có `line_no` nhỏ nhất, gắn cảnh báo *vai có nhiều dòng*, B14 liệt kê. Đổi hợp đồng sang nhiều dòng mỗi vai (màn, Excel, xếp, lọc) là việc riêng của người giữ cụm, làm sau |
| Vai ngoài năm vai bao bì | Chỉ đọc vai 1 đến 5 |
| Dòng do khách hoặc nơi gia công lo | Không tính chi phí (bên mình không mua); B14 liệt kê vì bảng cũ tính mọi dòng |
| Hao hụt, lượng | Không nhân hao hụt. Lượng khác 1 thì nhân lượng (bảng cũ luôn là 1) |
| Thiếu giá | Như cũ: thiếu giá bao bì chứa thì chi phí rỗng |
| Tên sản phẩm, tên pháp lý | `tab_product.name`; tên của `legal_name_id`, không có thì cột chữ `legal_name` |
| Khớp mã hàng giữa hai bảng | Dùng đúng hàm chuẩn hóa mã của đường nhập Excel cũ (không phân biệt hoa thường, bỏ số 0 đầu) |
| Đếm số sản phẩm dùng một vật tư | Chỉ trong bản đã chọn và vai 1 đến 5, để không đếm trùng theo số bản |

**Điều kiện bật công tắc trên prod:** mọi mã hàng đang có định mức ở bảng cũ đều có bản hiệu lực ở bảng chung, hoặc được phòng
xác nhận không còn dùng; bài kiểm của cụm xanh ở cả hai vị trí công tắc.

Từ bước 1 tới bước 4 có **hai nguồn song song**, mỗi bên một nhóm người sửa; khoảng này cần ngắn.

**Hai quyết định của P8 (duoc-CR-825, 15/12/2026), ghi để người giữ cụm soát:**

- **Đường đọc chung KHÔNG ghi dấu xem công thức Giá NVL.** Cụm Giá nguyên vật liệu đọc bảng chung chỉ lấy vai 1 đến 5 (mã thành phần, lượng,
  đơn vị), không đọc dòng khác, bản nháp, nơi làm hay hao hụt, nên không đi qua hành động *xem công thức* và không sinh dòng `formula_view`
  ở nhật ký hay phiên ở `tab_formula_view_session`. **Anh Được đã xác nhận Q6 ngày 15/12/2026** (chính sách của chủ dự án: người chỉ có khóa Giá NVL, không
  có `bom.read`, được thấy mã thành phần vai 1 đến 5); chưa duyệt thì không bật công tắc.
- **Vai có hai dòng, dòng đầu do khách lo: coi là bên khác lo (cảnh báo 8).** Mỗi vai chỉ đọc dòng đầu (Q13); nếu dòng đầu do khách hoặc
  nơi gia công lo thì cả vai coi là bên khác lo dù dòng sau do mình lo: cộng 0 vào chi phí, kèm cảnh báo 8 (vai nhiều dòng) và 9 (do bên
  khác lo). Độ phủ (`uncovered`) so theo cặp (mã hàng hóa, mã thành phần) và cũng bỏ các dòng do bên khác lo, nên cặp cũ chỉ khớp dòng
  đó vẫn tính là chưa phủ.

### 11.3 Đơn vị

- Phần lớn mã đang trống đơn vị, và đơn vị nối bằng tên. Thứ tự: dọn trùng tên → unique tên → gán nhóm và hệ số → script đề
  xuất đơn vị tồn theo phân loại → Thu mua và Thiết kế soát → điền `stock_unit_id`.
- Trước khi xong, luật đơn vị ở dòng định mức chỉ cảnh báo.
- **Sáu cột** mới trỏ `tab_unit` phải đăng ký vào bộ chặn xóa đơn vị: `tab_product.stock_unit_id`, `tab_bom.base_unit_id`,
  `tab_bom_line.unit_id`, `tab_attribute.unit_id`, `tab_attribute_value.value_unit_id`,
  `tab_product_supplier_code.supplier_unit_id`.

### 11.4 Tệp đính kèm

Chính sách tệp của hệ thống theo **loại đối tượng**, không theo loại chứng từ. Vì vậy khai **ba loại đối tượng mới**, giữ
nguyên loại `product` cho ảnh:

| Loại đối tượng | Cha | Nhận | Trần | Riêng tư |
|---|---|---|---|---|
| `product` (đã có) | Mã | Ảnh | 5 MB | Không |
| `product_artwork` (mới) | Mã | Tệp tài liệu và ảnh | 50 MB | Không |
| `product_certificate` (mới) | Mã | Tệp tài liệu và ảnh | 50 MB | Không |
| `legal_document` (mới) | Một giấy tờ (`tab_legal_document.id`) | Tệp tài liệu và ảnh | 50 MB | Có |

Phải khai ở sổ loại tệp, ở hàm tìm bản ghi cha của phạm vi tệp, và ở danh sách đối tượng riêng tư. Ảnh đại diện ở danh sách
vẫn lấy mọi liên kết loại `product` như hiện nay (không lọc theo loại chứng từ, không phải điền lùi ảnh cũ).

### 11.5 Xóa mã, xóa danh mục, quyền giá nguyên liệu, nhà cung cấp

- **Năm đường xóa sản phẩm**: nút xóa, xóa nhiều, dòng *xóa* trong CSV, dòng *xóa* trong Excel danh mục, hoàn tác lô nhập.
  Đường Excel hiện xóa thẳng không qua bộ đếm tham chiếu: sửa cho cả năm cùng đi qua bộ đếm; thêm các bảng mới vào bộ đếm.
- Bộ chặn xóa của **bốn bảng cha khác** thêm chỗ trỏ mới: đơn vị (sáu cột ở mục 11.3), phân loại (`item_group_id`,
  `tab_item_group_attribute`), nhà cung cấp (định mức, cặp mã, giấy tờ, bên và phạm vi của hồ sơ pháp lý), công ty (định mức thuế, hồ sơ pháp lý), thương
  hiệu và mã (phạm vi của hồ sơ pháp lý).
- Bộ CRUD chung hiện để lỗi khóa ngoài thành lỗi 500 khi xóa: bọc lại thành câu báo *đang được dùng*.
- Quyền xem giá nguyên liệu giữ cách nhận diện bằng chữ `NL`; mã nguyên liệu nạp với phân loại `NL` và `item_role = 2`.
- **Nhà máy riêng** (`is_internal`): chỉ các ô chọn nhà cung cấp của **giao diện mới** ở đơn mua hàng và công nợ truyền tham
  số để ẩn; đường danh sách nhà cung cấp không lọc mặc định (giao diện cũ đã đóng băng và dùng chung đường đó).

### 11.6 Phần Kho bám vào những gì của phần Sản phẩm

Để phần Kho làm **song song** với phần Sản phẩm, hai bên chỉ cần thống nhất các điểm bám dưới đây. Kho **không thêm cột** vào
bảng sản phẩm (tồn chỉ nằm ở sổ kho) và **không đọc thẳng** bảng định mức.

| Phần Kho cần | Lấy ở | Có từ phần |
|---|---|---|
| Mã và id của mã | `tab_product.id`, `code` (khóa ngoài theo id, chép thêm mã) | Đã có |
| Đơn vị tồn; nhóm, hệ số, làm tròn số nguyên | `tab_product.stock_unit_id` → `tab_unit` (`category`, `factor_to_base`, `must_be_whole`) | P1 |
| Có quản tồn, theo lô, hạn dùng mặc định | `is_stock_item`, `track_lot`, `shelf_life_days` | P1 |
| Loại mã để lọc ô chọn | `item_role` | P1 |
| Thương hiệu **sở hữu tồn** (một chiều của sổ kho, khác thương hiệu ghi trên mã) | `tab_product_brand.id` | P1 |
| Nơi gia công là một nơi giữ hàng | `tab_supplier.id` có cờ `is_processor`, `is_internal` | P1 |
| Tình trạng hàng: thường, lỗi, thu hồi, chờ kiểm | Bộ mã `StockCondition` (khai đủ bốn số) | P1 (khai bộ mã) |
| Lượng vật tư phải xuất cho một lượng thành phẩm | Hàm bung lượng (mục 6.7): vào là bản định mức và lượng, ra là danh sách mã, lượng, đơn vị, bên lo, **kèm số tầng và mã cha của từng dòng**. Kho chỉ giữ và xuất **tầng trực tiếp**; nguyên liệu của ruột tiêu hao khi phối ruột | P4 (xong, duoc-CR-814): `app.modules.bom.explode.explode_bom(db, bom_id, qty, levels=1, order_brand_id=None)`. Kho chỉ gọi hàm |
| Đổi mã bên nơi gia công sang mã mình khi nạp tệp tồn | Hàm `resolve_supplier_item` (mục 4.7), trả kèm hệ số quy đổi và đơn vị bên họ | P5 (xong, duoc-CR-815): `app.modules.product_supplier_code.resolve.resolve_supplier_items(db, supplier_id, [(mã bên họ, tình trạng), ...])` (một truy vấn) và vỏ `resolve_supplier_item(db, supplier_id, mã, tình trạng=1)`. Kho chỉ gọi hàm; chép `conversion_factor` và mã của mình sang dòng của Kho. Lưu ý: cặp đã duyệt của mã hay nhà cung cấp đã ngưng vẫn được trả khớp; Kho tự báo qua `product_biz_status` (hàm không trả cờ nhà cung cấp ngưng vì Kho tự truyền `supplier_id`) |
| Hao hụt cho phép khi dòng định mức để trống | Không cộng vào lượng gửi (vòng 2 câu 8.3): hàm bung lượng coi ô trống là 0, và **không** tra bảng chính sách hao hụt nữa. Bảng chính sách của phần Kho chỉ là ngưỡng để so khi quyết toán và đối chiếu với nơi gia công | Phần đối chiếu của Kho (để sau) |

Hệ quả: **chỉ P1 chặn Kho**. P1 là một migration thêm cột cho ba bảng đang có, một bảng thương hiệu và các bộ mã; xong P1 thì
Kho tạo được bảng của mình với khóa ngoài thật. P2 (tính chất), P3 (pháp lý), P6 (quyền, nhật ký) không liên quan tới Kho. P4 và
P5 chỉ cần khi Kho làm phiếu xuất theo định mức và nạp tệp tồn của nơi gia công; lúc đó Kho gọi hai hàm, nên hai bên chỉ cần giữ
nguyên **đầu vào và đầu ra** của hai hàm như đã ghi.

## 12. Khác với thiết kế cũ

Ba tài liệu trước của phân hệ Mặt hàng:
[01](../../mat-hang/tai-lieu-ky-thuat/01-thuoc-tinh-theo-phan-loai.md) (02/11),
[02](../../mat-hang/tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) (05/12),
[03](../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) (07/12).

**Giữ đúng theo bản cũ:** số của `UnitCategory`, `AttributeDataType`, bộ loại đối tượng của tính chất; cờ `must_be_whole`; khóa
duy nhất của giá trị tính chất; đơn vị bên nhà cung cấp trỏ bảng đơn vị; phân loại theo id; người nhập tự chọn đơn vị.

**Thay đổi, có quyết định mới:**

| # | Thiết kế cũ | Bản này | Quyết định |
|---|---|---|---|
| 1 | Dung tích luôn là khoảng | Dung tích là **một số**; khoảng là nhãn người dùng tự tạo | Chủ dự án, 10/12 |
| 2 | Bộ thuộc tính theo phân loại, mẫu nhiều tầng, bộ riêng của từng sản phẩm | Một bảng nhỏ *phân loại có sẵn ô nào* | Chủ dự án, 09 và 10/12 |
| 3 | Thương hiệu, khách hàng là thuộc tính kiểu liên kết tới `tab_brand` | Thương hiệu là **cột**, trỏ bảng thương hiệu riêng; khách hàng không nằm trên mã | Chủ dự án, 10/12 |
| 4 | Quy đổi theo mã ở `tab_product_unit`; thùng là một dòng hệ số | Quy cách thùng, quy cách hộp là cột của **định mức** | Chủ dự án, 10/12 |
| 5 | Biến thể: cột loại, mã cha, khóa biến thể | Chưa thêm cột nào; để sau | Chủ dự án, 09/12 |
| 6 | Nhóm thuộc tính, phạm vi dùng, cờ *lọc được*, bảng nhật ký giá trị thuộc tính | Chưa làm; nhật ký dùng bộ theo dõi thay đổi chung | Chủ dự án, 09/12 |
| 7 | Nối bằng chuỗi `product_code`, không khóa ngoài vào `tab_product` | Bảng mới nối bằng id có khóa ngoài; bảy bảng chứng từ cũ không đổi | Chủ dự án, 09 và 10/12 |
| 8 | Ai sửa được mã thì sửa được thuộc tính | Thêm lựa chọn: ai sửa được mã. Quản lý từ điển tính chất: quyền duyệt | Bản này đề xuất, chờ duyệt |

Khi làm xong, câu *không có khóa ngoài nào trỏ vào `tab_product`* trong `CLAUDE.md` và trong tài liệu mô hình dữ liệu sản phẩm
phải sửa lại.

## 13. Ánh xạ từ sheet và cách nạp

Bảng từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu; kiểm kê sheet của tệp *Quản lý nhãn mác* ở
[tài liệu nghiên cứu 21](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md). Số dòng theo bản chép 08/12/2026.

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | 11.242 | `tab_product`, **tách theo tiền tố mã**: 5.550 mã `HH` là thành phẩm; còn lại (`NHG`, `NDT`, `NTN`, `NHD`, `ND`, `NHP`, `HOP`) là nhãn, nhãn dán thùng, hộp, vào loại mã vật tư bao bì. Kèm tính chất dòng sản phẩm và dòng ruột của mã hàng | Cột *Mã HH* |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư) | Mã VTBB |
| Quản lý nhãn mác › DM CHAI · DM THÙNG · DM TÚINHÃN | 575 · 337 · 5.594 | Tính chất của chai, nắp, thùng, nhãn | Mã VTBB |
| Quản lý nhãn mác › Bang chi tiet dinh muc (sheet mà tệp điều phối đang kéo về; phòng chọn nguồn khác thì đổi tham số, vòng 2 câu 4.5) | 4.546 | `tab_bom`, `tab_bom_line`. Cột Q đến Y là mã chai, nắp, nhãn, hộp, nhãn dán thùng, thùng, ba vật tư khác; cột H đến P là tên tương ứng; cột F quy cách thùng; cột Z nhà máy đóng hàng | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 dùng thật | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | 366 dòng, 262 tên | `tab_legal_name` (262), `tab_legal_record` (366, mỗi dòng sheet một hồ sơ), các bên, giấy tờ, phạm vi nơi gia công | Tên pháp lý + dấu vết dòng nguồn |
| Dữ liệu đầu vào sản xuất › khai báo mã NL, BTP; đồng bộ mã với nơi gia công | chưa đọc | `tab_product`, `tab_product_supplier_code` | Mã |
| Sổ xuất nhập tồn NL, BTP › BDM BTP | chưa nạp | Định mức của bán thành phẩm | Mã BTP |

Hai dòng cuối nạp khi làm kho nguyên liệu.

**Điều đã biết về dữ liệu thật, phải xử lý khi nạp:**

| Dữ liệu | Thực tế | Xử lý |
|---|---|---|
| Sheet pháp lý: tên lặp nhiều dòng | 54 tên lặp 2 đến 6 dòng; 36 tên mỗi dòng một bên nhận thuê khác nhau, 15 tên các dòng cùng bên nhận | Mỗi dòng một hồ sơ, không gộp, không cần hỏi. Ô bên nhận ghi nhiều tên thì tách thành nhiều dòng bên |
| Sheet pháp lý: mã hàng thuộc dòng nào | Sheet danh sách mã hàng không có cột nào ghi bên nhận thuê tên | Không gán. Hồ sơ nạp vào chưa có phạm vi nên áp cho mọi mã của tên đó (mục 6.8) |
| Tên đăng ký trên sheet mã hàng | Chỉ 5.739 trên 11.242 mã khớp được tên với sheet pháp lý | Mã không khớp để trống tên pháp lý, đưa vào báo cáo lệch; không chặn nạp |
| Sheet pháp lý: loại sản phẩm | 5 giá trị: thuốc BVTV, phân bón, chế phẩm, chế phẩm sinh học, chế phẩm diệt côn trùng | Ánh xạ thẳng vào `LegalCategory` 1 đến 5 |
| Sheet pháp lý: hình thức sở hữu | 9 giá trị thô, 2 trong đó là ghi chú tự do | Bảng ánh xạ trong script; chữ tự do vào `note`, cột để 0 |
| Sheet pháp lý: ô ngày | Nhiều ô là dấu *x* hoặc chữ, không phải ngày | Tạo giấy không có ngày, chữ gốc vào `note`, đếm vào báo cáo lệch |
| Sheet pháp lý: chứng nhận và công bố hợp quy | Chỉ có ngày đánh giá, ngày công bố, không có ngày hết | Vào `issued_date`; không xét hạn (mục 6.8) |
| Sheet pháp lý: hợp đồng nội bộ, hợp đồng với nơi gia công, thương hiệu dùng tên | Các cột đó **không có dữ liệu** | Không nạp; loại giấy 6, 7 chờ nhập tay |
| DM CHAI: dung tích | 261 ô là số kèm đơn vị, 5 ô là khoảng, 20 ô chữ, 289 trống | Số vào *dung tích*; khoảng và chữ vào báo cáo để Thiết kế soát |
| DM CHAI: cổ chai | Chỉ 82 trên 575 ô có giá trị | Luật ghép cổ chai với nắp sẽ ít dữ liệu lúc đầu |
| DM TÚINHÃN: cột *Thể tích / trọng lượng* | Một cột lẫn ml và g | Tách theo đơn vị vào hai tính chất *dung tích*, *trọng lượng* |
| DM THÙNG | Có hai cột kích thước | Cột *Kích thước thùng* vào dài, rộng, cao; cột còn lại không nạp, đưa vào báo cáo để Thiết kế soát |
| Phân loại vật tư | Rải nhiều nhóm nhỏ; tên trong tệp nhập và tên trong danh mục lệch hoa thường | Khớp bằng tên đã chuẩn hóa |
| Tên nơi gia công | Sheet pháp lý ghi **tên đầy đủ**; sheet định mức, danh sách tổng và DM NSX ghi **tên viết tắt** | Cần bảng ánh xạ tên đầy đủ sang tên viết tắt (mục 15.2); không khớp thì không tạo dòng phạm vi và đếm vào báo cáo lệch |
| Sheet định mức: ô mã vật tư | 2.355 ô có tên vật tư nhưng ô mã báo lỗi tra cứu hoặc trống; 132 mã không có ở danh mục | Vẫn tạo dòng, không có mã, giữ chữ ở mô tả; bản định mức hiện ở báo cáo B09 |
| Sheet định mức: mã hàng thiếu bao bì chứa | 405 bản không có dòng chai, can, xô, túi | Nạp như trên sheet; hiện ở báo cáo B16 |
| Đơn vị tính của mã hàng | Có *Túi/Gói* (1.215 mã), *Lon*, *Bao* ngoài bảng đơn vị ban đầu | Đã thêm vào mục 4.2 |
| Mã trên danh sách tổng | 34 mã lặp; 51 dòng mã sai khuôn (kèm chữ ghi chú) | Lấy dòng đầu; dòng sai khuôn bỏ qua và đếm |

**Cách nạp** (script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số):

1. **Thứ tự:** đơn vị → thương hiệu → danh sách tính chất và bộ ô theo phân loại → nơi gia công → tên pháp lý và hồ sơ pháp
   lý → mã → định mức → giá trị tính chất → mã theo nhà cung cấp.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. **Mã đã có trên ERP: chỉ điền ô đang trống**, ô đã có giá trị giữ nguyên. Muốn ghi đè thì chạy với cờ nêu rõ tên cột. Nhờ
   vậy ô người dùng sửa tay không bị đè, và chạy lần hai trên cùng tệp không đổi gì.
4. **Định mức:** khóa khớp là *mã hàng + nơi làm + mục đích*. Chưa có bản nào thì tạo bản nháp. Đã có bản nháp do script tạo
   thì cập nhật. Đã có bản hiệu lực mà nguồn khác đi thì tạo **bản thay ở trạng thái nháp**, không sửa bản hiệu lực. Nạp tạo
   một dòng lô nhập để tra và để xóa cả lô khi còn nháp.
5. **Dòng ruột** của mã hàng sinh từ danh sách tổng: lượng theo quy cách sản phẩm, mô tả theo cột nguyên liệu; chưa có mã.
6. **Thương hiệu:** ánh xạ giá trị trên sheet về mã thương hiệu bằng bảng do Kinh doanh xác nhận; tên khách **không** nạp
   thành thương hiệu.
7. **Tính chất từ tên vật tư:** ưu tiên cột có sẵn; giá trị không chắc không ghi, đưa vào báo cáo.
8. **Báo cáo lệch** xuất ra tệp ngoài repo, tám loại: mã ở định mức không có ở danh mục; tên pháp lý không khớp; nơi gia công
   viết tắt không có; hai sheet ghi khác nhau về cùng một mã; chai và nắp lệch cổ; tính chất tách không chắc; mã thiếu đơn vị;
   ô ngày không phải ngày.
9. Tên mã gia công cho khách chứa tên khách: nạp như trên sheet, không đưa vào tài liệu và dữ liệu mẫu.
10. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 14. Để sau

Bật các phần dưới **không phải đổi cột đã có**; có phần thêm cột hoặc bảng mới.

| Phần để sau | Khi nào cần | Cách bật |
|---|---|---|
| Hàm lượng theo dòng của định mức ruột | Khi làm công thức phối | Bảng phụ một dòng cho mỗi dòng định mức |
| Duyệt định mức (người duyệt, ngày duyệt, lý do đổi) | Khi phòng duyệt trên ERP | Thêm cột vào `tab_bom`; trạng thái *chờ duyệt* đã có số |
| Dữ liệu định mức thuế | Khi làm sổ thuế | Nạp dòng `purpose = 2` |
| Chính sách hao hụt theo nơi gia công, thương hiệu, nhóm vật tư | Khi quyết toán vật tư, đối chiếu với nơi gia công (không dùng để tính lượng gửi: vòng 2 câu 8.3) | Bảng chính sách, là ngưỡng so sánh; `loss_pct` trống là không cộng hao hụt |
| Luồng hóa đơn theo dòng của phiếu định mức | Phần Pháp lý, tiền (hỏi phòng trước) | Cột trên dòng hoặc bảng theo cặp mã và nơi làm |
| Quy tắc sinh mã theo tiền tố, mã gốc của mã hậu tố | Khi cho khai mã mới trên ERP | Bảng quy tắc; thêm cột mã gốc |
| Duyệt nhãn theo từng nơi gia công | Khi làm quy trình nhãn | Bảng riêng |
| Phụ gia che tên thật | Trước khi nạp công thức | Cột tên thật có quyền riêng |
| Một mã nhiều thương hiệu | Khi có mã dùng chung có chọn lọc | Bảng liên kết mã với thương hiệu |
| Quy đổi nhiều đơn vị theo mã, mã vạch | Khi làm kho nguyên liệu | Bảng quy đổi theo mã như thiết kế 03 |
| Biến thể; kiểu khoảng, chọn nhiều, liên kết, ngày; gộp tính chất trùng | Khi bán hàng | Các số của bộ mã đã giữ chỗ |
| Giá trị hợp đồng `parts` nhiều dòng mỗi vai ở Giá nguyên vật liệu | Sau khi chuyển nguồn | Việc của người giữ cụm |
| Mã thuế khác nhau theo từng công ty | Khi làm sổ thuế | Bảng mã theo công ty |

## 15. Điều đã tự quyết và dữ liệu cần cung cấp

Theo nguyên tắc 10 (ít phải hỏi nhất), các điểm trước đây ghi *chờ chốt* nay được **tự quyết theo hướng linh động nhất**. Chủ dự
án đổi được bất kỳ điểm nào; cột cuối ghi đổi thì phải sửa gì, và **không điểm nào đổi mà phải sửa cấu trúc bảng**.

### 15.1 Điểm đã tự quyết

| # | Điểm | Quyết | Nếu đổi thì sửa |
|---|---|---|---|
| 1 | Mã *tạm ngưng* | Thu mua vẫn chọn và mua được; chỉ là cảnh báo ở Sản xuất | Một điều kiện ở chỗ kiểm mã khi lưu dòng yêu cầu mua hàng |
| 2 | Ô chọn mã | Thu mua: mặc định loại mã 0, 1, 2. Kho: mọi mã có quản tồn. Hồ sơ: mọi loại như hiện nay. Nút *tìm cả mã hàng* cho Thu mua: làm khi cần | Tham số ở từng ô chọn |
| 3 | Ai quản lý từ điển tính chất, duyệt cặp mã nhà cung cấp | Quyền duyệt của sản phẩm (`product.approve`) | Đổi khóa quyền ở hai đường API |
| 4 | Phân loại *NL NK*, *NL Icare* | Gắn loại mã nguyên liệu; quyền xem giá nguyên liệu **giữ nguyên hành vi hiện nay** (chỉ chữ `NL`) | Việc riêng của cụm Giá nguyên vật liệu |
| 5 | Túi của hàng dạng gói | Nạp theo phân loại của mã vật tư: phân loại túi vào vai bao bì chứa. Vai là dữ liệu trên dòng, người dùng sửa được | Không phải sửa mã; sửa dữ liệu |
| 6 | Định mức bao bì và định mức thành phẩm: hai phiếu hay một | **Lưu một bản gộp**; phiếu in tách được theo nhóm vai (phiếu vật tư bao bì, phiếu thành phẩm). Câu hỏi vòng 2 số 4.6 chỉ còn quyết mẫu in | Mẫu in |
| 7 | Nguồn định mức bao bì để nạp | Nạp **bản nháp** từ sheet mà tệp điều phối đang lấy (*Bang chi tiet dinh muc*). Phòng soát rồi mới chuyển hiệu lực; phòng chọn nguồn khác thì nạp lại vào nháp (vòng 2 câu 4.5) | Tham số tệp nguồn của script |
| 8 | Hình thức cung ứng theo tên hay theo mã | Ghi trên **hồ sơ pháp lý**. Mã nào khác đi thì lập hồ sơ riêng có phạm vi là mã đó | Dữ liệu |
| 9 | Tên pháp lý lặp nhiều dòng; mã thuộc dòng nào | Mỗi dòng một pháp lý kèm một hồ sơ, trùng tên thì khác mã (duoc-CR-919); mã của tên đó gắn đủ các pháp lý; hồ sơ chưa khai phạm vi thì áp cho mọi mã đang gắn | Dữ liệu (thêm dòng phạm vi) |
| 10 | Mã có nhiều pháp lý | Lấy pháp lý có giấy tờ **tốt nhất** | Một dòng trong hàm kiểm pháp lý |
| 11 | Chứng nhận, công bố hợp quy không có ngày hết | Coi là còn hạn; có ngày hết thì xét như giấy khác | Một dòng trong hàm kiểm pháp lý |
| 12 | Danh sách nơi được phép và cặp mã nhà cung cấp ai xem được | Cặp mã: người có quyền định mức hoặc quyền nhà cung cấp. **Nơi được phép: `bom.read` hoặc `legal_name.read`** (sửa ở duoc-CR-816, xem điểm 34); không mở cho mọi tài khoản | Khóa quyền ở hai đường API và ở thẻ |
| 13 | Ngưỡng *sắp hết hạn* | 180 ngày, để ở cấu hình | Cấu hình |
| 14 | *Thông báo tiếp nhận hợp quy* có tính vào hạn không | **Có** (chủ dự án chốt 10/12/2026); hiện rõ giấy nào hết hạn | Một dòng trong hàm kiểm pháp lý |
| 15 | Đơn vị *Túi/Gói* trên sheet | Gộp về đơn vị *Túi*; thêm riêng *Gói*, *Lon*, *Bao* | Dữ liệu danh mục đơn vị |
| 16 | Mã nhãn trên sheet danh sách tổng chưa ghi đơn vị | Lấy *Cái* | Dữ liệu |
| 17 | Khóa quyền pháp lý (duoc-CR-812, P3) | Khóa `legal_name` riêng, PUBLIC ở phạm vi dòng (giấu bằng quyền), nằm trong `_SYS_ENTITIES`; chỉ `admin` có sẵn, người phòng Pháp lý do người quản trị tick tay tới khi P6 làm vai trò mẫu | Gác bằng `product`: mọi tài khoản có `product.read` sẽ xem được hồ sơ và bản quét giấy |
| 18 | Chữ tên pháp lý trên mã khi mã đã gắn tên (P3) | Id thắng: sửa chữ qua đường cũ, CSV, Excel thì chữ tự chép lại theo danh mục (không báo lỗi; Excel ghi một dòng cảnh báo); id về trống thì GIỮ chữ cũ (khác đơn vị, phân loại) | Một nhánh ở `product/legal_name_sync.py` |
| 19 | Gắn tên pháp lý cho mã (P3) | Đường riêng `PUT /api/products/legal-name` gác `legal_name.write`, tối đa 500 mã, gắn **thêm**; kèm `remove: true` thì bỏ đúng pháp lý đó, `legal_name_id` trống thì bỏ hết (duoc-CR-919); xem ở `GET /api/products/{id}/legal-names`; PATCH sản phẩm không nhận `legal_name_id` | Thêm trường vào `ProductUpdate` |
| 20 | Ngưỡng *sắp hết hạn* và hàm kiểm (P3) | Ngưỡng là tham số `warn_days` của hàm; đọc ô cấu hình `legal_expiry_warn_days` MỘT lần ở nơi gọi, kẹp 1 đến 3650; hàm kiểm một truy vấn cho mọi mã, `best` chỉ xét hồ sơ có giấy; chỉ xét hồ sơ và giấy đang dùng, tình trạng kinh doanh của hồ sơ và `is_active` của tên không ảnh hưởng | Một điều kiện trong `legal_check.py` |
| 21 | Danh sách giấy sắp hết hạn T7 (P3) | Mặc định chỉ hồ sơ *đang kinh doanh* (bỏ lọc được); số mã bị ảnh hưởng không tính mã còn một hồ sơ khác còn hạn; năm truy vấn cố định | Tham số `only_in_business` |
| 22 | Khóa quyền định mức (duoc-CR-814, P4) | Khóa `bom` làm ở P4 chứ không đợi P6 (cùng lý do khóa `legal_name`): PUBLIC ở phạm vi dòng, nằm trong `_SYS_ENTITIES`, chỉ `admin` có sẵn; `read` xem, bung, thẻ có dòng; `create` lập bản và bản thay; `write` sửa nháp; `delete` xóa nháp; `approve` lên hiệu lực, đặt mặc định, hết hiệu lực. F1, F2 phần `bom` xong ở P4 | Gác bằng `product`: công thức lộ cho mọi tài khoản |
| 23 | Trạng thái *chờ duyệt* (P4) | Chưa có đường chuyển (lên hiệu lực đi thẳng từ nháp bằng `bom.approve`); mọi luật vẫn hiểu số 2 như chưa hết hiệu lực | Thêm hai đường `submit`, `return` |
| 24 | Kiểm vòng lặp (P4) | Duyệt từng tầng bằng Python hai chiều (xem T5b ở mục 10.3), trần 10 tầng tính cho cả chuỗi qua mã đang lưu. Luật 7 *kiểm khi đổi ghim*: không gọi riêng, vì cạnh của đồ thị theo mã và ghim không đổi cạnh; đổi ghim nằm trong lưu dòng nên kiểm vẫn chạy | Viết lại bằng CTE đệ quy |
| 25 | Chọn bản khi chưa biết nơi làm (P4) | Hai chế độ: `exact` (đúng nơi làm, rồi dùng chung) và `card` (một bản mặc định thì lấy, nhiều thì trả danh sách theo số bản để P8 lấy bản đầu) | Một nhánh ở `pick.py` |
| 26 | Bung lượng (P4) | Hai truy vấn mỗi tầng (không phải một); cộng theo (bản cha, mã, bên lo) chứ không chỉ (mã, bên lo) để Kho có mã cha của từng dòng; làm tròn nửa lên, nhân trước chia sau trong ngữ cảnh 60 chữ số; ba trần (tràn 10^15, 5.000 dòng đầu ra, 2.000 bản một tầng) trả 400; thêm trường `effective_supplied_by`, `child_bom_id`, `is_stock_item`; đổi đơn vị giữa thể tích và khối lượng cả hai chiều | Hằng ở `explode.py`, `quantity_math.py` |
| 27 | Hết hiệu lực và nhật ký (P4) | Cho hết hiệu lực bắt buộc ghi chú (chép vào đầu `note`); nhật ký thay đổi che cột công thức của `tab_bom_line` (giữ `line_no`, `line_role`, `supplied_by`...), nhật ký yêu cầu che khóa `lines`; hai hành động `bom_change`, `bom_status` ghi SAU commit | Bỏ che: công thức đọc được qua nhật ký tới khi P6 che lúc đọc. **Đã đảo ở duoc-CR-816 (điểm 35): che lúc đọc thay cho che lúc ghi** |
| 28 | Cặp mã nhà cung cấp (P5, duoc-CR-815): quyền | **Không thêm khóa quyền**. Đọc gác một trong hai `bom.read`, `supplier.read` (phạm vi theo khóa người đó giữ); thêm, sửa, xóa, đặt mặc định, ngưng, mở lại gác `product.write`; duyệt gác `product.approve`. Hệ quả đã nhận: `supplier.read` nằm trong `_CATALOG_READ` nên mọi Trưởng phòng, Quản lý công ty cũng đọc được mọi cặp | Khóa mới `product_supplier_code` như khóa `bom` (khai mười chỗ, bài đếm 97 thành 98), đổi gác ở hai controller |
| 29 | Cặp mã (P5): chỗ để mã, luật 22, chỉ mục | Module riêng `product_supplier_code/` (không đặt trong `product/`); luật 22 do hai cột sinh và hai khóa duy nhất chặn; chỉ mục `(product_id, supplier_id)` thay bằng khóa duy nhất mặc định; bảng ghim collation `utf8mb4_unicode_ci`; không chép `product_code` lên bảng (không bảng cũ nào nối vào bảng này bằng chuỗi mã) | Dời vào `product/`; bỏ hai cột sinh thì chỉ service kiểm |
| 30 | Cặp mã (P5): vòng đời và mặc định | Thêm = chờ duyệt; duyệt `product.approve`; ngưng (từ 1 hoặc 2) chỉ cần `product.write`; mở lại về chờ duyệt; xóa được ở mọi trạng thái; `product_id`, `supplier_id`, `stock_condition` không sửa sau khi thêm; ngưng hay xóa dòng mặc định thì cặp kế tiếp nhận cờ; ghi chú ngưng tối đa 200, ghép xong quá 500 là 400 | Chặn xóa cặp đã duyệt; cho sửa bộ |
| 31 | Cặp mã (P5): hàm đổi mã | Tình trạng 4 (chờ kiểm) tra như 1; 2, 3 tra đúng, không lùi về 1; `ambiguous` khi các cặp đã duyệt khớp trỏ từ hai mã khác nhau; mã bên họ rỗng không bao giờ dùng để đổi ngược | Lùi về 1 khi 2, 3 không có cặp riêng |
| 32 | Cặp mã (P5): chặn xóa và đổi đơn vị | Xóa mã (năm đường), nhà cung cấp (năm đường, gồm dòng *xóa* của Excel danh mục Nhà cung cấp, trước đó xóa thẳng không qua bộ đếm), đơn vị bên họ bị chặn khi có cặp (dòng *xóa* của Excel danh mục Đơn vị tính cũng đi qua sổ chặn xóa, câu báo nói rõ ở đâu); đổi đơn vị tồn của mã còn cặp chưa ngưng bị chặn (trống sang có luôn được) | Không chặn đổi đơn vị tồn mà đưa cặp về chờ duyệt |
| 33 | Cặp mã (P5): hệ số | Không gửi hệ số thì tự tính `hệ số đơn vị bên họ / hệ số đơn vị tồn` (6 số lẻ, nửa lên) khi cùng nhóm vật lý; gửi khác số tính thì lưu và cảnh báo `factor_differs_from_units`; mã trống đơn vị tồn lưu được kèm cảnh báo `product_no_stock_unit` | Chặn thay vì cảnh báo |
| 34 | Nơi được phép ai xem (duoc-CR-816, P6) | Ma trận B12, ô chọn nơi gia công, thẻ sản phẩm: **`bom.read` hoặc `legal_name.read`** (theo B03, B12 tệp 02); sửa điểm 12 và tệp 02 mục 6 điểm 5 | Thêm `supplier.read`: một cặp trong `require_any` ở hai đường và ở thẻ |
| 35 | Che giá trị công thức trong nhật ký (P6) | **Che lúc đọc theo `bom.read` của người xem**, bỏ che lúc ghi của P4 (đúng chữ thiết kế mục 9). Hệ quả đã nhận (chủ dự án chấp nhận): giá trị công thức nằm **lâu dài trong `tab_change_log` (16 tháng)** và trong **gói lưu trữ tháng** (chỉ quản trị tải được); bản nháp bị xóa còn giá trị ở `snapshot_json` (chỉ quản trị đọc). Dòng ghi từ P4 tới P6 không lưu giá trị (`mask_reason = not_stored`), không điền lùi. Lùi: chạy `che_lai_nhat_ky_dinh_muc.py --from <ngày> --apply` rồi revert | Giữ che lúc ghi: bỏ bảng `READ_GATED_COLUMNS` |
| 36 | Năm bảng pháp lý, cặp mã, `legal_change` (P6) | Năm bảng pháp lý **giữ che lúc ghi** của P3; dòng thay đổi và câu hành động của cặp mã gác `bom.read` hoặc `supplier.read`; câu `legal_change` (có số giấy) gác `legal_name.read`, kể cả người có `audit.read` mà thiếu `change_log.read`; ô tìm của `/api/audit-logs` không khớp câu bị che | Dời năm bảng sang chính sách che lúc đọc |
| 37 | Đường lịch sử theo bản ghi (P6, lõi B15) | `GET /api/product-history` cho mã, bản định mức, tên pháp lý; dòng con **quy về đúng cha** (một lượt gọi chạm nhiều mã không lẫn), trần 2.000 dòng thay đổi mỗi trang kèm `truncated`, lọc `views`, số truy vấn cố định. Đo MySQL: dưới 10 ms mỗi trang 50 trên 200.000 dòng thay đổi, `EXPLAIN` dùng chỉ mục `entity_id` nên **không cần thêm chỉ mục** | Thêm chỉ mục `(entity, entity_id, id)` nếu bảng phình gấp nhiều lần |
| 38 | *Xem công thức* (P6) | Điểm này thay chữ *không chống lặp* của mục 9: chống lặp 10 phút theo (người, bản); sáu đường đọc ghi, bảy đường ghi và hàm nội bộ không ghi; tối đa 100 bản mỗi lượt. Kho, giá vốn gọi hàm đọc định mức từ ngoài `modules/bom` phải gọi `log_formula_views` (bài canh bắt) | Ghi cả đường ghi: thêm bảy lời gọi |
| 39 | In, xuất (P6) | In và xuất một bản cần `bom.read` **và** `bom.print` / `bom.export`; xuất danh sách tên pháp lý `legal_name.export` (tối đa 5.000 dòng); đều ghi `tab_export_log` (in ghi dòng hành động `print`). Khóa đã chốt cho P9: xuất B05 `bom.export`, xuất B13 một trong `bom.export`, `supplier.export` | Gác một khóa |
| 40 | Tách `legal_status` (P6) | Đổi **giá trị** `legal_status` cần `legal_name.write`; đổi `biz_status` / `design_status` cần `product.write`; gửi lại nguyên giá trị không đòi quyền (màn gửi cả ba trường không bị 403 oan) | Kiểm theo trường gửi lên |
| 41 | Vai trò mẫu `mfg_*` (P6) | Bốn vai, chưa gán ai; vai và quyền cùng một giao dịch trong seed; không sửa `seed_prod.py`, không cần `SEED_FORCE_SYNC` (bật thì dòng quyền đã gỡ hẳn khỏi vai `mfg_*` bị chèn lại). Trước khi gộp vào `main`: đọc `prod_snap` xem đã có vai mã `mfg_*` chưa | Thêm, bớt vai: một khối ở `seed.py` |
| 42 | Nợ ngoài phạm vi P6: kênh truy vấn quản trị của bot | Kênh SELECT của bot đọc được mọi bảng, nên đọc được cả `tab_change_log` (nay chứa giá trị công thức, điểm 35) và `snapshot_json` của bản nháp đã xóa. **Không đổi ở P6** (có từ trước, thuộc việc riêng của kênh bot); ghi thành nợ để không bị coi là đã đóng ở F3 | Chặn bảng `tab_change_log` ở kênh bot |
| 43 | Phiên xem công thức (duoc-CR-818) | Bảng `tab_formula_view_session`: `user_id`, `bom_id`, `view_audit_id` (dòng `formula_view` gánh phiên, chống lặp 10 phút), `login_session_id` (nối tới thiết bị, IP ở `tab_login_session`), `started_at`, `last_beat_at`, `ended_at` (đồng hồ cơ sở dữ liệu), `active_ms`, `visible_ms`, `beat_count`, `end_reason` (bộ mã `formula_view_end_reason`: 0 đang mở, 1 người xem đóng, 2 hết nhịp, 3 chạm trần). **Không khóa ngoài**: `bom_id` để phiên sống sau khi bản nháp bị xóa cứng; `view_audit_id` vì `tab_audit_log` phân vùng `RANGE(YEAR(created_at))` với khóa chính `(id, created_at)`, MySQL không cho khóa ngoài trỏ vào bảng phân vùng (dòng nhật ký bị dọn thì cột treo, vô hại vì lịch sử chỉ tra `IN (id của trang)`). Năm chỉ mục: `ix_fvs_bom_started`, `ix_fvs_user_started` (luật *trừ lướt* của phiên rỗng), `ix_fvs_view_audit`, `ix_fvs_open_beat`, `ix_fvs_started`. Cố ý KHÔNG thêm cột vào `tab_audit_log` (nhật ký chỉ thêm, mà phiên được cập nhật mỗi 30 giây). Giữ 500 ngày (lâu hơn hạn 16 tháng của nhật ký), xóa hẳn, không gói R2; việc đêm 04:25. Số đo là cận trên do trình duyệt khai, không phải bằng chứng | Bỏ bảng: `alembic downgrade` (mất số đo, không mất dữ liệu nghiệp vụ) |

### 15.2 Dữ liệu cần người cung cấp

Không điểm nào chặn việc tạo bảng. Thiếu thì hệ thống để trống, mã hiện ở báo cáo B16 (dữ liệu chưa sạch).

| # | Dữ liệu | Ai | Thiếu thì |
|---|---|---|---|
| 1 | Bảng ánh xạ giá trị thương hiệu trên sheet về mã thương hiệu | Kinh doanh | Mã để trống thương hiệu (dùng chung) |
| 2 | Bảng ánh xạ phân loại sang loại mã | Thu mua | Loại mã để 0 (chưa phân loại), Thu mua vẫn thấy mã |
| 3 | Danh sách tính chất có sẵn, bộ ô của từng phân loại, lựa chọn ban đầu | Thiết kế, Điều phối VTBB | Khởi đầu bằng bộ trong tệp dữ liệu mẫu; người dùng tự thêm |
| 4 | Soát đơn vị tồn cho các mã đang trống; dọn đơn vị trùng tên | Thu mua, Thiết kế | Luật đơn vị chỉ cảnh báo |
| 5 | Bảng ánh xạ tên đầy đủ của nơi gia công (sheet pháp lý) sang tên viết tắt (DM NSX) và sang nhà cung cấp trong danh mục | Điều phối, Pháp lý | Hồ sơ pháp lý không có dòng phạm vi nơi gia công, tức không giới hạn nơi làm |

### 15.3 Cần chủ dự án quyết

| # | Việc |
|---|---|
| 1 | Đã cho dựng cơ sở dữ liệu cho backend ngày 10/12/2026, sửa dần khi làm. Còn lại: giao người làm từng phần (bảng phân công ở README) |
| 2 | Thời điểm và người làm việc chuyển Giá nguyên vật liệu sang đọc định mức chung (mục 11.2), cùng người giữ cụm đó |

## 16. Kết quả rà độc lập và cách xử lý

Ngày 10/12/2026 ba agent rà bản 0.8, mỗi agent một cụm, chỉ đọc, đối chiếu mã nguồn và tiêu đề cột của tệp thật. Kết quả: 11
điểm chặn, 29 điểm nên sửa. Bảng dưới ghi điểm chặn; các điểm nên sửa đã đưa thẳng vào mục tương ứng.

| Cụm | Điểm chặn | Xử lý ở |
|---|---|---|
| Mã | Đồng bộ `is_active` với `biz_status` chỉ viết một chiều, trong khi có tám đường ghi; luật ghi chú làm hỏng màn cũ | 4.1 (bảng hai chiều, cài ở tầng ORM), luật 2 và 4, mục 11.1 |
| Mã | Cột chữ và cột id chưa nói bên nào là gốc; độ dài cột chữ nhỏ hơn tên danh mục | 4.1 (id thắng, lan tên, nới cột) |
| Mã | Điền lùi theo tên chưa làm được: tên đơn vị không duy nhất, phân loại rải nhiều nhóm, chưa có bảng ánh xạ loại mã | 4.1, 4.2, mục 15 |
| Mã | Lọc mã hàng khỏi Thu mua chưa nói đặt ở đâu; thiếu đường đọc | 11.1 (ba nhóm đường đọc) |
| Mã | Chỉ mục toàn văn mất từ hay tìm; bài kiểm không chạy được | 10.1 (bỏ, dùng `LIKE`) |
| Định mức | Phiên bản không có dòng dõi | 4.4 (`replaces_bom_id`, vòng đời), 6.5 |
| Định mức | Bản mặc định không duy nhất theo mã nên bung nhiều tầng chưa xác định | 6.6 (một hàm chọn bản) |
| Định mức | Giá nguyên vật liệu không chỉ đọc qua năm hàm; hợp đồng mỗi vai một phần tử | 11.2 (sáu hàm, bảng quy tắc đọc) |
| Pháp lý | Hạt dữ liệu của sheet là từng dòng, không phải tên | 4.8 (hồ sơ pháp lý, quan hệ nhiều với nhiều, bản 0.10) |
| Pháp lý | Luật tính tình trạng hạn chưa đủ để viết một hàm | 6.8, hai bộ mã mới |
| Tệp đính kèm | Chính sách tệp theo loại đối tượng, không theo loại chứng từ | 11.4 (ba loại đối tượng mới) |

**Đã chạy thử ngày 10/12/2026** trên MySQL 8.4 (container tạm, đã xóa) và SQLite 3.45, 3.46 (bản trong ảnh của bộ kiểm):

| Điểm thử | MySQL 8.4 | SQLite |
|---|---|---|
| Ba cột sinh kiểu ảo của `tab_bom` cùng khóa duy nhất bốn cột; khóa ngoài chặn xóa trên các cột gốc | Tạo được | Tạo được |
| Bản mặc định thứ hai trùng bộ (nơi làm trống) | Bị từ chối | Bị từ chối |
| Bản mặc định cho nơi làm khác; bản thuế có công ty; hai bản hiệu lực không mặc định; bản nháp mang cờ mặc định | Được | Được |
| Bản thay thứ hai cho cùng một bản (`replaces_bom_id`) | Bị từ chối | Bị từ chối |
| Lên hiệu lực đúng thứ tự (bản cũ bỏ cờ trước, bản mới nhận cờ sau) trong một giao dịch | Được | Chưa thử |
| Lên hiệu lực sai thứ tự | Bị từ chối | Chưa thử |
| Ràng buộc mỗi dòng phạm vi của hồ sơ pháp lý trỏ đúng một đối tượng (`CHECK`); xóa hồ sơ thì dòng phạm vi đi theo | Đúng | Chưa thử |
| Tìm `LIKE` trên `search_text` của 40.000 mã | Dưới 40 ms | Không áp dụng |

Vì vậy ràng buộc *mỗi dòng phạm vi đúng một đối tượng* được cài bằng `CHECK` ở cơ sở dữ liệu, không chỉ ở service.

**Chạy thử với dữ liệu thật ngày 10/12/2026.** Dựng đủ 16 bảng trên một database riêng (`sp_thu`) của MySQL 8.0 local, bảng sản
phẩm, đơn vị, nhà cung cấp chép từ dev local rồi thêm cột; nạp bản chép 08/12 của hai tệp thật. Bộ script ở
[du-lieu/chay-thu](du-lieu/chay-thu/) (lược đồ, nạp, truy xuất; bảng ánh xạ thật để ngoài repo).

| Việc | Kết quả |
|---|---|
| Dựng lược đồ | 16 bảng, mọi khóa ngoài, khóa duy nhất, cột sinh, `CHECK` tạo được, không sửa gì so với mục 4 |
| Nạp | 39 giây. 13.540 mã (6.803 có sẵn, 6.737 thêm từ sheet), 4.534 bản định mức, 24.615 dòng, 262 tên pháp lý, 366 hồ sơ, 878 bên, 995 giấy tờ, 293 dòng phạm vi nơi gia công, 13.027 giá trị tính chất. Không dòng nào vướng khóa duy nhất |
| Hàm chọn bản (mục 6.6) | 7 tình huống đạt, gồm đi theo chuỗi bản thay và cơ sở dữ liệu chặn bản mặc định thứ hai |
| Hàm bung lượng (mục 6.7) | 802 và 2.000 chai: cả 8 thành phần qua hai tầng khớp bảng ví dụ. Bung 300 bản thật: 2,2 ms mỗi bản |
| Hàm kiểm pháp lý (mục 6.8) | 11 tình huống đạt, gồm lấy hồ sơ tốt nhất, giới hạn theo thương hiệu, theo nơi làm |
| Báo cáo B01 đến B13, B16 và kiểm vòng lặp | Chạy được trên dữ liệu thật; câu chậm nhất 95 ms (tình trạng pháp lý tính trên cả bảng); thẻ sản phẩm 6 truy vấn, 6 ms; tìm `LIKE` 12 ms |

Số liệu thật đáng chú ý: 2.706 trên 5.492 thành phẩm khớp được tên pháp lý; theo luật *giấy xấu nhất* có 118 trên 366 hồ sơ hết
hạn và 519 thành phẩm hiện *hết hạn*; 1.847 bản định mức có dòng thiếu mã vật tư; 202 bản định mức làm ở nơi gia công không có
trong phạm vi hồ sơ pháp lý của tên đó (chỉ cảnh báo); 1.163 nhóm mã cùng ruột.

Giới hạn của lượt thử: các bảng ánh xạ (thương hiệu, tên nơi gia công, phân loại sang loại mã) là tự đoán; định mức nạp thẳng
trạng thái hiệu lực để thử truy xuất (nạp thật thì vào nháp); chưa thử B14 (bảng định mức bao bì cũ ở máy local không có dữ
liệu), B15 (nhật ký) và các luật kiểm khi ghi ở mục 8, vì ba phần đó cần mã ứng dụng.

**Còn chưa kiểm**, làm ở bước đầu của phần lập trình: `alembic --autogenerate` có im lặng với cột sinh không; nội dung sheet
đồng bộ mã với nơi gia công.

## 17. Cập nhật theo màn P9 (16/12/2026, duoc-CR-841)

Không đổi bảng hay cột. Ghi lại các quyết định đã chốt khi làm màn (duoc-CR-824 đến 840) để người đọc cơ sở dữ liệu không hiểu ngược:

| # | Quyết | Nguồn |
|---|---|---|
| 1 | **Quyền xem công thức là `bom.read`**; người chỉ có khóa Giá nguyên vật liệu không có `bom.read`, đọc vai 1 đến 5 qua đường đọc chung | Q6 (anh Được xác nhận 15/12/2026), duoc-CR-825 |
| 2 | **Đường đọc chung của Giá nguyên vật liệu không ghi dấu xem công thức**; mọi trang bày dòng định mức của phần Sản phẩm (trang bản, so hai bản, phiếu in) ghi dấu và đo thời lượng | CR-824, CR-825 |
| 3 | **Hai nhãn pháp lý khác nguồn, giữ cả hai**: *Tình trạng giấy tờ (máy tính)* (chín giá trị) và *Trạng thái pháp lý (người phụ trách đặt)* (cột `legal_status`); không nhãn nào thắng | duoc-CR-829 |
| 4 | `hh_code`, `hh_name` giữ nguyên, ô gõ tay (đề xuất ô chọn mã thành phẩm thật để sau, cần Thu mua chốt) | duoc-CR-832 |
| 5 | Trạng thái hoạt động của mã giữ **công tắc hai trạng thái** (Đang dùng, Ngừng / Ẩn) | CR-824 |
| 6 | Khóa lạc quan của dòng định mức theo **chữ ký dòng**, không thêm cột phiên bản; `PATCH` đầu phiếu không kiểm chữ ký | CR-824 quyết 17 |
| 7 | Nhãn ô nơi làm là **Làm tại**, giá trị không giao nơi gia công là **Làm trong nhà**; không đổi giá trị lưu | CR-824 đợt 2b |

Tiến độ báo cáo B01 đến B16: xem [mục 8 của tệp 02](02-bao-cao-va-bo-loc.md#8-tiến-độ-làm-màn-cập-nhật-16122026-duoc-cr-841).

