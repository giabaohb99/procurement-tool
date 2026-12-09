# Phase 01: dữ liệu của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Dữ liệu mẫu: [`mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json).
Sau khi làm xong, phần bảng và luật còn giá trị được rút về `doc/erp/mat-hang/tai-lieu-ky-thuat/`.

## Mục lục

1. [Bảng sửa](#1-bảng-sửa)
2. [Bảng mới](#2-bảng-mới)
3. [Bộ mã](#3-bộ-mã)
4. [Ánh xạ từ sheet](#4-ánh-xạ-từ-sheet)
5. [Cách nạp](#5-cách-nạp)
6. [Đường API](#6-đường-api)
7. [Luật kiểm khi ghi](#7-luật-kiểm-khi-ghi)

## 1. Bảng sửa

Quy ước theo luật repo: khóa chính `id` BIGINT, loại và trạng thái là `SMALLINT` + `IntEnum`, nối bằng `product_code`, đổi
bảng bằng migration. Không bỏ cột nào đang có.

### 1.1 `tab_product`: thêm một cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| item_role | SMALLINT, mặc định 0, chỉ mục cùng `is_active` | `ItemRole`. Migration điền sẵn theo phân loại (`item_group`): Chai, Nắp, Nhãn, Thùng... là vật tư bao bì; mã chưa đoán được giữ 0 |

Mã thành phẩm (mã HH) trở thành **dòng thật** của `tab_product` với `item_role = 4`. Hiện mã HH mới chỉ là chuỗi ở cột
`hh_code` và ở `tab_packaging_bom.fg_code`; hai chỗ đó giữ nguyên và từ nay trỏ được tới một dòng sản phẩm.

Không đặt cột thương hiệu, pháp lý, ruột lên `tab_product`: bảng này dùng chung với Thu mua và sẽ lên cỡ trăm nghìn dòng,
phần riêng của thành phẩm để ở bảng 2.1.

### 1.2 `tab_packaging_bom`: thêm một cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| packing_processor_id | BIGINT, mặc định 0 | Nhà máy đóng hàng, trỏ `tab_supplier` có `is_processor` |

`carton_qty` (quy cách thùng) đã có, tiếp tục là **nguồn duy nhất** của quy cách thùng cho tới khi có quy đổi đơn vị.

### 1.3 `tab_packaging_bom_part`: thêm hai cột, nới một ràng buộc

| Cột | Kiểu | Ghi chú |
|---|---|---|
| qty_per_fg | DECIMAL(18,6), mặc định 1 | Số lượng trên một thành phẩm. Thùng và nhãn dán thùng mặc định bằng 1 chia `carton_qty` |
| line_no | SMALLINT, mặc định 1 | Thứ tự dòng trong cùng một loại |

- `PackagingRole` thêm `BOX = 6` (hộp) và `OTHER = 7` (vật tư khác).
- Ràng buộc duy nhất đổi từ `(bom_id, part_type)` thành `(bom_id, part_type, line_no)`, vì *vật tư khác* có tới ba dòng.
  Mã nguồn đã ghi sẵn hướng nới này; các truy vấn đếm theo `bom_id` không vỡ. Giá nguyên vật liệu đang chạy đọc bảng này,
  nên phải chạy lại bài kiểm của cụm đó.

### 1.4 `tab_supplier`: thêm hai cột

| Cột | Kiểu | Ghi chú |
|---|---|---|
| is_processor | BOOL, mặc định sai | Là nơi gia công |
| is_internal | BOOL, mặc định sai | Nhà máy riêng của DEGO |

`code` của nhà cung cấp vốn là tên viết tắt, khớp cột *TÊN VIẾT TẮT* của sheet DM NSX.

## 2. Bảng mới

### 2.1 `tab_product_fg`: hồ sơ thành phẩm

Một dòng cho mỗi mã có `item_role = 4`. Có AuditMixin.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT, unique | Trỏ `tab_product` |
| product_code | VARCHAR(50), unique | Chép sẵn để nối nhanh |
| brand_id | BIGINT, chỉ mục | Trỏ `tab_brand` |
| legal_name_id | BIGINT, chỉ mục, mặc định 0 | Trỏ `tab_legal_name`; 0 là chưa gắn |
| legal_name_text | VARCHAR(255) | Tên gõ trên sheet, giữ để đối chiếu khi chưa gắn được |
| net_qty | DECIMAL(18,4) | Lượng ruột trong một đơn vị (1, 500, 80) |
| net_unit | VARCHAR(10) | L, ml, kg, g |
| fill_color | VARCHAR(100) | Dạng và màu ruột (*Nước vàng*) |
| fill_formula_note | VARCHAR(255) | Dòng công thức gửi nơi gia công (*Dòng V1 - Nước vàng*) |
| fill_ref_code | VARCHAR(50), chỉ mục | Mã hàng dùng chung ruột; rỗng nếu là mã gốc |
| default_processor_id | BIGINT | Nơi gia công mặc định |
| input_invoice_company_id | BIGINT | Công ty nhận hóa đơn đầu vào, trỏ `tab_company` |
| biz_status | SMALLINT | `FgBizStatus` |
| label_status | SMALLINT | `FgLabelStatus` |
| legal_status | SMALLINT | `FgLegalStatus`; tự tính khi đã gắn tên pháp lý có giấy tờ, còn lại người phụ trách tự chuyển |
| status_note | VARCHAR(500) | Ghi chú của lần đổi trạng thái gần nhất |
| container_material, label_material, carton_type | VARCHAR(255) | Mô tả bao bì để đọc; sau này chuyển thành thuộc tính |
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

## 4. Ánh xạ từ sheet

Bảng đầy đủ từng cột nằm trong khối `column_mapping` của tệp dữ liệu mẫu. Tóm tắt:

| Sheet nguồn | Số dòng | Vào bảng | Khóa nối |
|---|---|---|---|
| Quản lý nhãn mác › DANH SÁCH TỔNG | khoảng 11.800 | `tab_product` (thành phẩm), `tab_product_fg` | Mã HH |
| Quản lý nhãn mác › DM VTBB | khoảng 1.000 | `tab_product` (vật tư bao bì), đối chiếu với mã đã có | Mã VTBB |
| Quản lý nhãn mác › Bang chi tiet dinh muc | khoảng 4.600 | `tab_packaging_bom`, `tab_packaging_bom_part` | Mã HH, mã VTBB |
| Quản lý nhãn mác › DM NSX | khoảng 15 | `tab_supplier` (bật cờ) | Tên viết tắt |
| Pháp lý sản phẩm › PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | khoảng 370 | `tab_legal_name` và ba bảng con | Tên pháp lý |

Cột **bỏ** và lý do: cột tồn đầu kỳ, phát sinh, tồn cuối của DANH SÁCH TỔNG (số cũ, tồn thuộc phần Kho); bảy cột vật tư
cuối sheet đó (trùng sheet định mức); các cột tên vật tư ở sheet định mức (đã có mã). Cột **chưa ánh xạ**: *Đại diện pháp
lý / hóa đơn*, chờ phần Pháp lý.

## 5. Cách nạp

Script `backend/scripts/import_production_products.py`, tệp nguồn truyền qua tham số, chạy được nhiều lần.

1. **Thứ tự:** nơi gia công → vật tư bao bì → tên pháp lý → thành phẩm và hồ sơ → định mức.
2. **Chạy thử trước** (`--dry-run`): in số dòng sẽ thêm, sửa, bỏ; không ghi.
3. **Mã đã có thì cập nhật, chưa có thì tạo.** Không đổi, không tái dùng `product_code`.
4. **Không đè dữ liệu người dùng đã sửa trên ERP:** cột có nhật ký sửa tay sau lần nạp trước thì giữ, ghi vào báo cáo.
5. **Báo cáo lệch** xuất ra tệp ngoài repo, gồm:
   - mã HH ở sheet định mức không có ở danh sách tổng và ngược lại;
   - mã vật tư ở định mức không có trong danh mục vật tư (ô báo `#N/A` trên sheet);
   - tên pháp lý ở danh sách tổng không khớp tên nào ở sheet pháp lý (so sau khi bỏ dấu, chữ hoa, khoảng trắng);
   - nơi gia công viết tắt không có trong danh mục;
   - hai sheet ghi khác nhau về cùng một mã (quy cách thùng, loại thùng).
6. **Tên mã gia công cho khách** chứa tên khách: nạp vào dữ liệu thật như trên sheet, nhưng không đưa vào tài liệu, bản phác,
   dữ liệu mẫu.
7. Nạp trên bản sao dữ liệu dev trước; nạp prod cần chủ dự án duyệt.

## 6. Đường API

Thêm vào nhóm `product` và nhóm mới `legal-name`; mô tả tiếng Việt ở docstring, bảng `api.md` dựng lại bằng máy.

| Phương thức, đường | Mục đích | Quyền |
|---|---|---|
| `GET /api/products?item_role=` | Danh sách mã lọc theo loại mã | `product.read` |
| `GET /api/products/{code}/production-card` | Thẻ sản phẩm cho yêu cầu sản xuất: hồ sơ, pháp lý, định mức, nơi gia công, bốn kết quả kiểm | `product.read` |
| `GET, PATCH /api/products/{id}/fg` | Đọc, sửa hồ sơ thành phẩm | `product.read`, `product.write` |
| `POST /api/products/{id}/fg/status` | Đổi một trong ba nhãn trạng thái kèm ghi chú | `product.write` |
| `GET /api/products/{code}/fill-group` | Các mã hàng chung ruột | `product.read` |
| `GET, POST, PATCH /api/legal-names` | Danh sách, tạo, sửa tên pháp lý kèm giấy tờ, nơi gia công, thương hiệu | `legal_name.read`, `legal_name.write` |
| `GET /api/legal-names/expiring?days=180` | Giấy tờ sắp hết hạn | `legal_name.read` |

`legal_name` là entity quyền mới: khai đủ các sổ đăng ký theo skill *them-entity-moi*. Định mức bao bì dùng tiếp các đường
sẵn có của cụm Giá nguyên vật liệu, chỉ thêm trường mới vào dữ liệu trả về.

## 7. Luật kiểm khi ghi

1. Chỉ mã `item_role = 4` mới có hồ sơ thành phẩm; chỉ mã `item_role = 1` mới đứng ở dòng định mức.
2. `fill_ref_code` phải là mã thành phẩm khác chính nó và không tạo vòng.
3. `default_processor_id` và `packing_processor_id` phải là nhà cung cấp có `is_processor`.
4. Đã gắn tên pháp lý thì nơi gia công mặc định nên thuộc danh sách được phép của tên đó; lệch thì **cảnh báo**, không chặn.
5. `qty_per_fg` lớn hơn 0; dòng thùng và nhãn dán thùng tự đề xuất 1 chia `carton_qty`.
6. Đổi trạng thái bắt buộc có ghi chú khi chuyển sang giá trị xấu hơn (ngưng kinh doanh, cần in lại, thiếu giấy tờ).
7. Cột `String(n)` nhận từ người dùng có `max_length` ở schema (luật giới hạn đầu vào).
