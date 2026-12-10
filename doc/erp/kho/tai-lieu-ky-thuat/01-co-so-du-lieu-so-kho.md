# 01. Cơ sở dữ liệu sổ kho và phiếu kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ agent rà và chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Thiết kế bảng cho **phần Kho dùng cho Sản xuất gia công**: danh mục kho, phiếu nhập / xuất / điều chuyển / điều chỉnh, sổ kho,
tồn, lô, giữ hàng cho đơn, khóa kỳ, đối chiếu với nơi gia công. Viết theo
[luật tài liệu và thiết kế của cụm Sản xuất](../../../../.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md) mục 6 và 7, và bám vào
phần Sản phẩm ở các điểm ghi tại [mục 11.6 của thiết kế Sản phẩm](../../san-xuat/san-pham/01-co-so-du-lieu.md).

Căn cứ của bản này: mã nguồn kho đang chạy của Thu mua (đối chiếu ngày 10/12/2026); 55 tính năng SX-KHO ở
[tài liệu chức năng Kho](../../san-xuat/chuc-nang/12-kho.md); cấu trúc các sổ kho phòng đang dùng (bản đồ tệp
[23](../../san-xuat/nghien-cuu/ban-do-tep/23-4-xuat-nhap-ton-vtbb.md),
[17](../../san-xuat/nghien-cuu/ban-do-tep/17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md),
[31](../../san-xuat/nghien-cuu/ban-do-tep/31-sx-dieu-phoi-thanh-pham.md),
[25](../../san-xuat/nghien-cuu/ban-do-tep/25-bc-vtbb.md)). Chưa có mã nào; chưa chạy thử.

## Mục lục

1. [Tám nguyên tắc](#1-tám-nguyên-tắc)
2. [Hiện trạng và cách sống cạnh sổ cũ](#2-hiện-trạng-và-cách-sống-cạnh-sổ-cũ)
3. [Danh sách bảng](#3-danh-sách-bảng)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Quy tắc ghi sổ (một hàm, mọi nơi cùng gọi)](#6-quy-tắc-ghi-sổ-một-hàm-mọi-nơi-cùng-gọi)
7. [Luật kiểm khi ghi](#7-luật-kiểm-khi-ghi)
8. [Báo cáo, truy vấn và chỉ mục](#8-báo-cáo-truy-vấn-và-chỉ-mục)
9. [Quyền, nhật ký, nhiều công ty](#9-quyền-nhật-ký-nhiều-công-ty)
10. [Ảnh hưởng tới phần đang chạy](#10-ảnh-hưởng-tới-phần-đang-chạy)
11. [Ánh xạ từ sheet và số dư đầu kỳ](#11-ánh-xạ-từ-sheet-và-số-dư-đầu-kỳ)
12. [Các phần và thứ tự làm](#12-các-phần-và-thứ-tự-làm)
13. [Điều đã tự quyết và dữ liệu cần cung cấp](#13-điều-đã-tự-quyết-và-dữ-liệu-cần-cung-cấp)
14. [Để sau](#14-để-sau)

## 1. Tám nguyên tắc

| # | Nguyên tắc | Hệ quả trong thiết kế |
|---|---|---|
| 1 | **Một sổ kho, chỉ ghi thêm.** Tồn không sửa tay; tồn chỉ đổi khi một phiếu được ghi sổ | Bảng sổ kho không có sửa, không có xóa. Hủy một phiếu là lập **phiếu đảo** |
| 2 | **Một loại phiếu chung** cho nhập, xuất, điều chuyển, điều chỉnh | Một bảng đầu phiếu, một bảng dòng; phân biệt bằng loại phiếu và lý do |
| 3 | **Tồn tính theo đúng khóa phòng đang dùng**: kho + thương hiệu + mã, thêm công ty, tình trạng hàng, lô, chủ hàng | Bảy chiều nằm sẵn trong khóa tồn từ đầu; chiều nào chưa dùng thì để giá trị mặc định, không phải đổi khóa về sau |
| 4 | **Cấm tồn âm** trên đúng khóa đó | Cơ sở dữ liệu tự chặn bằng ràng buộc trên bảng tồn; service kiểm thêm tồn tại ngày của phiếu |
| 5 | **Mỗi phiếu trỏ về chứng từ gốc** | Từ số tồn lần ra dòng sổ, từ dòng sổ ra phiếu, từ phiếu ra đơn, lần nhận hàng, lệnh phối, sự cố |
| 6 | **Giá đi theo phiếu** | Phiếu nhập mang giá; phiếu xuất lấy giá bình quân lúc ghi sổ; ERP không tự ghi sổ kế toán |
| 7 | **Ít phải hỏi nhất** | Chỗ phòng chưa trả lời (khóa kỳ theo từng kho hay cả tháng, hàng lỗi là kho riêng hay tình trạng, ai sở hữu hàng) được thiết kế để **cả hai cách đều ghi được**; điểm tự quyết gom ở mục 13 |
| 8 | **Kho không đụng bảng của phần khác** | Không thêm cột vào bảng sản phẩm; không đọc thẳng bảng định mức (gọi hàm bung lượng); sổ kho cũ của Thu mua giữ nguyên |

## 2. Hiện trạng và cách sống cạnh sổ cũ

Kho đang chạy là của Thu mua, gồm bốn bảng:

| Bảng | Đang làm gì | Điểm không hợp với sổ mới |
|---|---|---|
| `tab_warehouse` | Danh mục kho: mã, tên, địa chỉ | Không có loại kho, công ty, nơi gia công; kho thật lẫn với tên nhà cung cấp |
| `tab_inventory` | Tồn theo *công ty + kho + mã*, có giá bình quân | Không có thương hiệu, lô, tình trạng. Mỗi lần đổi là **tính lại cả sổ** của khóa đó |
| `tab_inventory_move` | Phát sinh, chỉ hai loại: nhận hàng của đơn mua hàng và điều chỉnh tay | **Bị ghi đè và xóa cứng** mỗi lần lưu đơn mua hàng, sửa giá sau duyệt, hoàn tác lần nhập. Không chặn tồn âm. Nối bằng chuỗi mã |
| `tab_goods_receipt` | Phiếu nhận hàng ngầm, mỗi lần giao một phiếu | Cũng ghi đè và xóa cứng theo đơn mua hàng |

Hai sổ khác nhau ở tận gốc: sổ cũ **viết lại quá khứ được**, sổ mới **chỉ ghi thêm**. Vì vậy:

| Quyết định | Nội dung |
|---|---|
| Sổ mới là **bảng riêng** | Không thêm thương hiệu vào khóa của `tab_inventory`; không cho hàm tính lại của sổ cũ đụng bảng mới |
| Ba bảng cũ **giữ nguyên** | Thu mua, trang chủ, báo cáo thu mua, trợ lý AI tiếp tục đọc sổ cũ như hiện nay |
| Danh mục kho **dùng chung** | `tab_warehouse` thêm cột; kho nào đi theo sổ mới thì bật cờ `uses_stock_ledger` |
| Nối hai bên bằng **phiếu nhập có chứng từ gốc là lần nhận hàng** | Hàng mua về kho sản xuất: Điều phối lập phiếu *nhập mua* lấy sẵn số lượng, giá từ lần nhận hàng của đơn mua hàng và **chọn thương hiệu** (đơn mua hàng không có thương hiệu). Không tự sinh ngầm, vì sổ cũ còn sửa lùi được |
| Lệch giữa hai bên là **báo cáo**, không tự sửa | Đơn mua hàng sửa số lượng hay giá sau khi phiếu nhập đã ghi sổ: báo cáo KB12 liệt kê, người phụ trách lập phiếu điều chỉnh |
| Không cộng hai sổ | Số tồn của sổ cũ và sổ mới không hiện chung một cột. Kho đã bật cờ thì màn tồn của Thu mua ghi rõ *xem ở sổ kho sản xuất* |

Bản [thiết kế lại danh mục kho v0.1](tdd-redesign-kho.md) (07/2026) đề xuất thêm công ty và loại cho kho; phần đó được gộp vào mục
4.1 của tài liệu này, đổi cột chữ mã nhà cung cấp thành khóa ngoài theo id.

## 3. Danh sách bảng

13 bảng: 1 bảng đã có thêm cột, 12 bảng mới.

| # | Bảng | Vai trò | Phần |
|---|---|---|---|
| 1 | `tab_warehouse` (đã có, thêm 6 cột) | Danh mục kho: kho công ty, kho tại nơi gia công, kho thương mại, kho ảo | K1 |
| 2 | `tab_stock_reason` | Danh mục **lý do** nhập, xuất, chuyển, điều chỉnh (cột *Phân loại* trên sheet) kèm các cờ báo cáo | K1 |
| 3 | `tab_stock_lot` | Lô: số lô, ngày sản xuất, hạn dùng | K1 |
| 4 | `tab_stock_doc` | Đầu phiếu kho | K1 |
| 5 | `tab_stock_doc_line` | Dòng phiếu kho | K1 |
| 6 | `tab_stock_ledger` | **Sổ kho**: mỗi lần tồn đổi một dòng, chỉ ghi thêm | K1 |
| 7 | `tab_stock_balance` | **Tồn hiện tại** theo khóa bảy chiều, kèm giá trị và giá bình quân | K1 |
| 8 | `tab_stock_period` | Khóa kỳ theo kho và tháng | K1 |
| 9 | `tab_stock_level` | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã | K1 |
| 10 | `tab_stock_reservation` | Giữ hàng cho đơn | K2 |
| 11 | `tab_stock_loss_policy` | Hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | K3 |
| 12 | `tab_stock_recon` | Đầu phiếu đối chiếu với nơi gia công hoặc kiểm kê | K3 |
| 13 | `tab_stock_recon_line` | Dòng đối chiếu: số bên kia báo, số theo sổ, chênh lệch, cách xử lý | K3 |

Quan hệ chính:

```
tab_warehouse ──< tab_stock_doc >── tab_stock_reason
                      │  └── reverses_doc_id (phiếu đảo)
                      └──< tab_stock_doc_line >── tab_product, tab_product_brand, tab_stock_lot
                                  │
                                  └──< tab_stock_ledger  (một dòng phiếu sinh 1 dòng sổ; dòng điều chuyển sinh 2)
                                              │ cộng dồn theo khóa
                                              ▼
                                     tab_stock_balance  (CHECK qty >= 0)

tab_stock_reservation  ── giữ cho dòng đơn; không làm đổi tồn
tab_stock_recon ──< tab_stock_recon_line ── xử lý chênh lệch bằng một tab_stock_doc loại điều chỉnh
```

## 4. Chi tiết từng bảng

Quy ước như phần Sản phẩm: bảng mới có năm cột chuẩn (`id`, `created_at`, `created_by`, `updated_at`, `updated_by`); cột đuôi
`_id` là khóa ngoài thật, `ON DELETE RESTRICT`; số lượng `DECIMAL(18,3)` theo **đơn vị tồn của mã**; đơn giá `DECIMAL(18,4)`;
tiền `DECIMAL(18,2)`; trạng thái, loại là `SMALLINT` + `IntEnum`; bảng mới chép thêm `product_code` để đọc.

### 4.1 `tab_warehouse` (đã có, thêm 6 cột)

Cột đang có: `code` (25, unique), `name` (255), `address`, `is_active`. Mã kho cũ **giữ nguyên**, không đổi.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_type | SMALLINT, mặc định 0 | `WarehouseType`: kho công ty, kho tại nơi gia công, kho thương mại, kho ảo |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân quản kho. Để trống với kho của nơi gia công |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công (hoặc nhà cung cấp) đang giữ kho này. Một nơi gia công có nhiều kho được |
| uses_stock_ledger | BOOL, mặc định không | Kho đi theo **sổ mới**. Chỉ kho bật cờ mới chọn được trên phiếu kho |
| misa_code | VARCHAR(50) | Mã kho bên phần mềm kế toán, để đối chiếu |
| note | VARCHAR(500) | |

- **Hàng lỗi không cần kho riêng**: lỗi là *tình trạng hàng* trong cùng kho (mục 4.5). Kho lỗi đang có trong danh mục của phòng
  vẫn khai được như một kho thường nếu phòng muốn tách chỗ để; hai cách cùng chạy.
- Hàng đi đường, hàng ở cảng: khai hai kho loại *kho ảo* khi cần (SX-KHO-51), không phải thêm bảng.

### 4.2 `tab_stock_reason` (mới): lý do nhập, xuất, chuyển, điều chỉnh

Là cột *Phân loại* trên các sheet nhập, xuất. Phòng tự thêm lý do được. **Lý do không quyết định tồn tăng hay giảm**; chiều
tăng giảm do loại phiếu quyết định (mục 6). Lý do chỉ mang nhãn và các cờ cho báo cáo, nên thêm hay sửa lý do không làm sai sổ.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(25), unique | `NHAP_MUA`, `XUAT_SX`, `CHUYEN_KHO` |
| name | VARCHAR(100), unique | Tên hiện trên màn và trên phiếu in |
| doc_type | SMALLINT | Lý do này dùng cho loại phiếu nào (`StockDocType`) |
| report_group | SMALLINT | `StockReportGroup`: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh. Cột của báo cáo xuất nhập tồn |
| is_loss | BOOL | Tính vào **hao hụt** (đổ bỏ, hao hụt, xuất hủy) |
| is_zero_cost | BOOL | Phiếu nhập theo lý do này mang **giá 0** (chiết khấu bằng hàng, hàng mẫu, cho tặng) |
| needs_source | BOOL | Bắt buộc có chứng từ gốc mới ghi sổ được |
| is_system | BOOL | Lý do hệ thống dùng (không cho ngưng, không cho đổi loại phiếu) |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |

Bộ lý do ban đầu (nạp sẵn, lấy từ danh mục loại giao dịch của các sổ đang dùng):

| Loại phiếu | Lý do |
|---|---|
| Nhập | Nhập đầu kỳ · Nhập mua · Nhập sau phối · Nhập thành phẩm · Nhập thành phẩm chiết khấu bằng hàng (giá 0) · Nhập mẫu (giá 0) · Nhập đổ thu, dư sau sản xuất · Nhập cho tặng (giá 0) · Nhập hàng đổi · Nhập khác |
| Xuất | Xuất sản xuất theo đơn · Xuất nguyên liệu đi phối · Xuất bán nội bộ · Xuất bán cho nơi gia công · Xuất cho tặng · Xuất mẫu thử · Xuất đưa vào chi phí · Xuất hao hụt, đổ bỏ (hao hụt) · Xuất hủy (hao hụt) · Xuất trả nhà cung cấp · Xuất khác |
| Điều chuyển | Chuyển kho · Chuyển thương hiệu · Kiểm đạt (chờ kiểm sang thường) · Phát hiện lỗi (sang lỗi) · Xử lý xong (lỗi về thường) · Chuyển sang đổ thu |
| Điều chỉnh | Điều chỉnh theo kiểm kê · Điều chỉnh theo đối chiếu · Điều chỉnh giá trị · Điều chỉnh khác |

### 4.3 `tab_stock_lot` (mới): lô

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| lot_no | VARCHAR(50) | Số lô như ghi trên chứng từ |
| mfg_date | DATE NULL | Ngày sản xuất |
| exp_date | DATE NULL | Hạn dùng. Để trống mà mã có `shelf_life_days` thì hệ thống điền *ngày sản xuất + số ngày* |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi làm ra lô |
| cas_no | VARCHAR(50) | Số CAS của nguyên liệu |
| lab_note | VARCHAR(255) | Kết quả kiểm, hàm lượng thực tế (chữ) |
| is_usable | BOOL, mặc định có | Lô không đạt thì tắt; chỉ là cờ để lọc, **tình trạng hàng** mới quyết định dùng được hay không |
| note | VARCHAR(255) | |

Unique `(product_id, lot_no)`. Vật tư bao bì không theo lô: dòng phiếu để trống lô. Mã bật `track_lot` thì dòng phiếu **bắt buộc**
có lô mới ghi sổ được. Giá tồn của mã theo lô tự tách theo từng lô, vì lô nằm trong khóa tồn.

### 4.4 `tab_stock_doc` (mới): đầu phiếu kho

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(30), unique | Số phiếu, tự sinh: `PN`, `PX`, `PC`, `PD` + năm tháng + số chạy (`PN2612-00031`) |
| doc_type | SMALLINT | `StockDocType`: 1 nhập · 2 xuất · 3 điều chuyển · 4 điều chỉnh |
| reason_id | BIGINT, khóa ngoài | Lý do; phải cùng `doc_type` |
| status | SMALLINT, mặc định 1 | `StockDocStatus`: 1 nháp · 2 đã ghi sổ · 3 đã hủy |
| doc_date | DATE | **Ngày của phiếu**: ngày hàng thật sự vào, ra. Tồn theo ngày và khóa kỳ tính theo cột này |
| posted_at, posted_by | DATETIME NULL, BIGINT NULL | Lúc ghi sổ và người ghi sổ |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân đứng tên chứng từ. **Bắt buộc khi ghi sổ.** Hai công ty thì tách hai phiếu |
| warehouse_id | BIGINT, khóa ngoài | Kho nhập (phiếu nhập), kho xuất (phiếu xuất, điều chuyển), kho điều chỉnh |
| to_warehouse_id | BIGINT NULL, khóa ngoài | Kho nhận của phiếu điều chuyển. Để trống là **cùng kho** (chỉ đổi thương hiệu, tình trạng, lô) |
| partner_id | BIGINT NULL, khóa ngoài | Nhà cung cấp giao hàng, hoặc nơi gia công liên quan |
| source_type | SMALLINT, mặc định 0 | Chứng từ gốc là gì (`StockSourceType`) |
| source_id | BIGINT, mặc định 0 | id của chứng từ gốc. Khóa đa hình, không có khóa ngoài |
| source_code | VARCHAR(50) | Số của chứng từ gốc, chép để đọc |
| reverses_doc_id | BIGINT NULL, khóa ngoài, unique | **Phiếu này đảo phiếu nào.** Unique: một phiếu chỉ bị đảo một lần |
| invoice_no | VARCHAR(50) | Số hóa đơn |
| ext_order_code | VARCHAR(50) | Mã đơn bên phần mềm kế toán |
| driver_name, vehicle_no | VARCHAR(100), VARCHAR(30) | Tài xế, số xe (in trên phiếu) |
| requested_by | BIGINT NULL | Nhân sự yêu cầu (id nhân sự) |
| note | VARCHAR(500) | |
| print_note | VARCHAR(500) | Ghi chú in trên phiếu gửi nơi gia công |

- Phiếu nhập không có `to_warehouse_id`. Chuyển **giữa hai công ty** không phải điều chuyển: là một phiếu *xuất bán nội bộ* ở
  công ty giao và một phiếu *nhập mua* ở công ty nhận.
- Ảnh phiếu có chữ ký, ảnh chứng từ của nơi gia công: lưu ở bảng tệp đính kèm chung, loại đối tượng `stock_doc`.
- **Vòng đời:** nháp sửa và xóa được; đã ghi sổ thì khóa mọi cột trừ `note`, `print_note`, `invoice_no`, `ext_order_code`,
  `driver_name`, `vehicle_no`; hủy phiếu đã ghi sổ là lập phiếu đảo (mục 6.4), phiếu gốc chuyển *đã hủy*.

### 4.5 `tab_stock_doc_line` (mới): dòng phiếu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng |
| product_id | BIGINT, khóa ngoài | Mã phải có quản tồn (`is_stock_item`) |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | **Thương hiệu sở hữu tồn.** `NULL` là dùng chung. Khác thương hiệu ghi trên mã |
| condition | SMALLINT, mặc định 1 | Tình trạng hàng (`StockCondition`): 1 thường · 2 lỗi · 3 đổ thu · 4 chờ kiểm |
| lot_id | BIGINT NULL, khóa ngoài | Lô |
| owner_type | SMALLINT, mặc định 1 | Chủ hàng (`StockOwner`): 1 của mình · 2 của khách · 3 của nơi gia công |
| to_brand_id | BIGINT NULL, khóa ngoài | Chỉ phiếu điều chuyển: thương hiệu bên nhận. `NULL` là giữ nguyên |
| to_condition | SMALLINT NULL | Chỉ phiếu điều chuyển: tình trạng bên nhận. `NULL` là giữ nguyên |
| to_lot_id | BIGINT NULL, khóa ngoài | Chỉ phiếu điều chuyển: lô bên nhận (gộp lô, đổi lô). `NULL` là giữ nguyên |
| qty | DECIMAL(18,3) | Số lượng theo đơn vị tồn. Luôn dương, **trừ phiếu điều chỉnh**: dương là tăng, âm là giảm, 0 là chỉ đổi giá trị |
| unit_id | BIGINT, khóa ngoài | Đơn vị tồn của mã lúc lập phiếu (chép để phiếu cũ không đổi khi mã đổi đơn vị) |
| pack_qty, pack_size | DECIMAL(18,3) NULL, INT NULL | Số thùng và quy cách thùng ghi trên phiếu. **Chỉ để in**, không tham gia tính tồn |
| unit_cost | DECIMAL(18,4) NULL | Đơn giá **chưa VAT**. Phiếu nhập: người lập nhập (hoặc lấy từ lần nhận hàng). Phiếu xuất, điều chuyển: hệ thống điền giá bình quân lúc ghi sổ |
| amount | DECIMAL(18,2) NULL | Thành tiền. Hệ thống tính lúc ghi sổ; riêng dòng *điều chỉnh giá trị* thì người lập nhập |
| source_line_id | BIGINT, mặc định 0 | id dòng của chứng từ gốc (dòng đơn, lần giao). Khóa đa hình |
| reservation_id | BIGINT NULL, khóa ngoài | Dòng xuất này trừ vào phần giữ nào (phần K2) |
| note | VARCHAR(255) | |

- Một dòng phiếu **điều chuyển** phải đổi ít nhất một trong bốn thứ: kho, thương hiệu, tình trạng, lô.
- *Nhập tạm chờ kiểm* là dòng nhập có tình trạng **chờ kiểm**; kiểm xong lập phiếu điều chuyển lý do *Kiểm đạt* (sang thường)
  hoặc *Phát hiện lỗi* (sang lỗi). Dòng cũ không bị sửa.
- Mượn hàng giữa hai thương hiệu là phiếu điều chuyển lý do *Chuyển thương hiệu*; trả lại là một phiếu ngược chiều.

### 4.6 `tab_stock_ledger` (mới): sổ kho

Mỗi lần tồn của một khóa đổi là **một dòng**, không bao giờ sửa, không bao giờ xóa (ở tầng ứng dụng không có đường API sửa, xóa).

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài | Phiếu sinh ra dòng này |
| doc_line_id | BIGINT, khóa ngoài | Dòng phiếu sinh ra dòng này |
| doc_type, reason_id | SMALLINT, BIGINT | Chép từ phiếu, để báo cáo không phải nối |
| doc_date | DATE | Chép từ phiếu |
| posted_at | DATETIME | Lúc ghi sổ. **Thứ tự tính giá bình quân theo cột này và `id`** |
| company_id | BIGINT, khóa ngoài | |
| warehouse_id | BIGINT, khóa ngoài | |
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | |
| condition | SMALLINT | |
| lot_id | BIGINT NULL, khóa ngoài | |
| owner_type | SMALLINT | |
| qty | DECIMAL(18,3) | **Có dấu**: dương là vào, âm là ra |
| unit_cost | DECIMAL(18,4) | Giá của dòng này |
| amount | DECIMAL(18,2) | **Có dấu**, cùng dấu với `qty` |
| is_transfer_leg | BOOL | Dòng là một nửa của phiếu điều chuyển (báo cáo xuất nhập tồn không tính chuyển kho vào nhập, xuất thật) |

Một dòng phiếu nhập, xuất, điều chỉnh sinh **một** dòng sổ. Một dòng phiếu điều chuyển sinh **hai** dòng sổ: một dòng ra ở khóa
nguồn, một dòng vào ở khóa đích, cùng số lượng, cùng giá.

### 4.7 `tab_stock_balance` (mới): tồn hiện tại

Mỗi khóa bảy chiều một dòng. Dòng được tạo lần đầu khi khóa có phát sinh và **giữ lại** cả khi tồn về 0.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| company_id | BIGINT, khóa ngoài | |
| warehouse_id | BIGINT, khóa ngoài | |
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | |
| condition | SMALLINT | |
| lot_id | BIGINT NULL, khóa ngoài | |
| owner_type | SMALLINT | |
| qty | DECIMAL(18,3) | Tồn hiện tại. **`CHECK (qty >= 0)`** |
| value | DECIMAL(18,2) | Giá trị tồn. `CHECK (value >= 0)` |
| avg_cost | DECIMAL(18,4) | `value ÷ qty`; khi `qty = 0` giữ giá của lần cuối |
| last_in_date, last_out_date | DATE NULL | Ngày nhập cuối, ngày xuất cuối (cho tuổi tồn và cảnh báo) |
| brand_key | BIGINT, cột sinh | `COALESCE(brand_id, 0)` |
| lot_key | BIGINT, cột sinh | `COALESCE(lot_id, 0)` |

Unique `(company_id, warehouse_id, product_id, brand_key, condition, lot_key, owner_type)`. Hai cột sinh có mặt vì MySQL không
chặn trùng khi khóa có `NULL` (cùng cách với bảng định mức của phần Sản phẩm, đã chạy thử trên MySQL 8 và SQLite).

Bảng này **dựng lại được từ sổ kho** bất kỳ lúc nào (cộng dồn theo khóa, theo thứ tự ghi sổ). Có một script kiểm định kỳ so
bảng tồn với tổng của sổ; lệch là lỗi phần mềm.

Hàng của khách và của nơi gia công (`owner_type` 2, 3): theo dõi **số lượng**, giá và giá trị luôn bằng 0, không vào giá trị tồn
và không tính vào *tồn có thể sản xuất* của đơn không phải của chủ hàng đó.

### 4.8 `tab_stock_period` (mới): khóa kỳ

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| period | CHAR(6) | Kỳ, dạng năm tháng `202612` |
| status | SMALLINT | `StockPeriodStatus`: 1 mở · 2 đã khóa |
| closed_at, closed_by | DATETIME NULL, BIGINT NULL | |
| reopened_at, reopened_by | DATETIME NULL, BIGINT NULL | |
| note | VARCHAR(255) | Lý do mở lại |

Unique `(warehouse_id, period)`. **Chưa có dòng là kỳ đang mở.** Khóa theo từng kho; muốn khóa cả tháng thì khóa mọi kho trong
một lần bấm. Phiếu có `doc_date` rơi vào kỳ đã khóa của kho đó (kho xuất hoặc kho nhận) thì không ghi sổ được; điều chỉnh cho
kỳ đã khóa ghi vào kỳ đang mở. Mỗi lần khóa, mở lại đều ghi nhật ký.

### 4.9 `tab_stock_level` (mới): mức tối thiểu và lượng đặt tối thiểu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| product_id | BIGINT, khóa ngoài | |
| min_qty | DECIMAL(18,3) | Mức tồn tối thiểu |
| moq | DECIMAL(18,3) | Lượng đặt tối thiểu mỗi lần |
| supplier_id | BIGINT NULL, khóa ngoài | Nhà cung cấp phụ trách |
| note | VARCHAR(255) | |

Unique `(warehouse_id, product_id)`, đúng khóa *mã + kho* của sheet THÔNG TIN.

### 4.10 `tab_stock_reservation` (mới, phần K2): giữ hàng cho đơn

Giữ hàng **không làm đổi tồn**; nó chỉ làm giảm *tồn có thể sản xuất*. Là cột *xuất tạm*, *đơn chờ xuất* trên các sổ đang dùng.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type, source_id, source_line_id | SMALLINT, BIGINT, BIGINT | Giữ cho dòng nào của đơn nào |
| source_code | VARCHAR(50) | Số đơn, chép để đọc |
| company_id, warehouse_id, product_id, brand_id | khóa ngoài | Giữ ở khóa tồn nào (tình trạng luôn là *thường*, chủ hàng theo đơn) |
| product_code | VARCHAR(50) | |
| owner_type | SMALLINT, mặc định 1 | |
| qty_reserved | DECIMAL(18,3) | Lượng cần giữ = lượng cần của đơn tính bằng hàm bung lượng |
| qty_issued | DECIMAL(18,3), mặc định 0 | Lượng đã xuất thật (cộng dồn từ các dòng phiếu xuất trỏ về đây) |
| status | SMALLINT | `ReservationStatus`: 1 đang giữ · 2 đã xuất đủ · 3 đã hủy |
| is_paused | BOOL | Đơn tạm ngưng: vẫn giữ hàng, báo cáo đánh dấu riêng |
| note | VARCHAR(255) | |

- `Còn giữ = qty_reserved − qty_issued` của các dòng đang giữ.
- **Tồn có thể sản xuất** của một khóa = tồn *thường* − tổng *còn giữ* của khóa đó. Hàng *chờ kiểm*, *lỗi*, *đổ thu* không tính.
- Giữ nhiều hơn tồn **được phép** (đơn duyệt trước khi hàng về): phần vượt hiện là *còn thiếu*. Chỉ phiếu xuất mới bị chặn
  bởi tồn.
- Đơn hủy: dòng giữ chuyển *đã hủy*, phần đã xuất không hoàn.

### 4.11 `tab_stock_loss_policy` (mới, phần K3): hao hụt cho phép

| Cột | Kiểu | Nghĩa |
|---|---|---|
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công. `NULL` là mọi nơi |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu. `NULL` là mọi thương hiệu |
| item_group_id | BIGINT NULL, khóa ngoài | Phân loại vật tư. `NULL` là mọi phân loại |
| loss_pct | DECIMAL(5,2) NULL | % hao hụt cho phép |
| by_actual | BOOL | Tính theo thực tế, không có con số cố định |
| valid_from | DATE NULL | Áp dụng từ ngày |
| note | VARCHAR(255) | |

Chọn dòng **khớp nhiều chiều nhất**; không dòng nào khớp thì hao hụt cho phép là 0. Đây là *chính sách chung* mà cột `loss_pct`
của dòng định mức trỏ tới khi để trống (mục 6.7 của thiết kế Sản phẩm). Con số này cũng là **dung sai** khi đối chiếu.

### 4.12 `tab_stock_recon` và `tab_stock_recon_line` (mới, phần K3): đối chiếu và kiểm kê

Một khuôn cho hai việc: đối chiếu tồn hằng tháng với nơi gia công, và kiểm kê.

`tab_stock_recon`: `code` VARCHAR(30) unique · `recon_type` SMALLINT (`StockReconType`: 1 đối chiếu với nơi gia công · 2 kiểm
kê) · `status` SMALLINT (`StockReconStatus`: 1 nháp · 2 đã chốt) · `as_of_date` DATE (tồn tại ngày nào) · `warehouse_id` ·
`company_id` NULL · `partner_id` NULL (nơi gia công) · `adjust_doc_id` BIGINT NULL khóa ngoài (phiếu điều chỉnh sinh ra khi
chốt) · `note` VARCHAR(500).

`tab_stock_recon_line`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| recon_id | BIGINT, khóa ngoài, xóa theo đầu | |
| product_id | BIGINT NULL, khóa ngoài | Mã của mình. `NULL` khi mã bên kia gửi chưa đổi được |
| partner_item_code, partner_item_name | VARCHAR(100), VARCHAR(255) | Mã và tên bên nơi gia công gửi (đổi sang mã mình bằng hàm `resolve_supplier_item`) |
| brand_id, lot_id | BIGINT NULL, khóa ngoài | Có thì đối chiếu tới thương hiệu, lô; trống thì **gộp** mọi thương hiệu, mọi lô của mã |
| condition | SMALLINT, mặc định 1 | |
| system_qty | DECIMAL(18,3) | Tồn theo sổ tại `as_of_date`, **chụp lúc lập** |
| partner_qty | DECIMAL(18,3) NULL | Tồn bên kia báo, hoặc số đếm được |
| diff_qty | DECIMAL(18,3), cột sinh | `partner_qty − system_qty` |
| allowed_qty | DECIMAL(18,3) NULL | Dung sai theo chính sách hao hụt, chụp lúc lập |
| result | SMALLINT | `StockReconResult`: 0 chưa xét · 1 khớp · 2 lệch trong dung sai · 3 lệch phải xử lý · 4 đã xử lý |
| cause, resolution | VARCHAR(255) | Nguyên nhân, hướng xử lý |
| adjust_qty | DECIMAL(18,3) NULL | Số sẽ điều chỉnh vào sổ khi chốt (mặc định bằng chênh lệch; người chốt sửa được) |

Chốt đối chiếu sinh **một phiếu điều chỉnh** gồm các dòng có `adjust_qty` khác 0; không dòng nào thì không sinh phiếu. Đối chiếu
đã chốt là căn cứ để khóa kỳ của kho đó.

## 5. Bộ mã

| Bộ mã | Giá trị |
|---|---|
| `WarehouseType` | 0 chưa phân loại · 1 kho công ty · 2 kho tại nơi gia công · 3 kho thương mại · 4 kho ảo (hàng đi đường, ở cảng) |
| `StockDocType` | 1 nhập · 2 xuất · 3 điều chuyển · 4 điều chỉnh |
| `StockDocStatus` | 1 nháp · 2 đã ghi sổ · 3 đã hủy |
| `StockCondition` (khai ở phần Sản phẩm, thêm số 4) | 1 thường · 2 lỗi · 3 đổ thu · 4 chờ kiểm |
| `StockOwner` | 1 của mình · 2 của khách · 3 của nơi gia công |
| `StockSourceType` | 0 không có · 1 lần nhận hàng của đơn mua hàng · 2 yêu cầu sản xuất · 3 lần có hàng của đơn · 4 lệnh phối · 5 sự cố · 6 đối chiếu, kiểm kê · 7 phiếu kho khác |
| `StockReportGroup` | 1 đầu kỳ · 2 nhập · 3 xuất · 4 chuyển kho · 5 điều chỉnh |
| `StockPeriodStatus` | 1 mở · 2 đã khóa |
| `ReservationStatus` | 1 đang giữ · 2 đã xuất đủ · 3 đã hủy |
| `StockReconType` | 1 đối chiếu với nơi gia công · 2 kiểm kê |
| `StockReconStatus` | 1 nháp · 2 đã chốt |
| `StockReconResult` | 0 chưa xét · 1 khớp · 2 lệch trong dung sai · 3 lệch phải xử lý · 4 đã xử lý |

Ba nhóm tồn trên các sổ đang dùng ứng với: *thực tế* = tình trạng thường; *lỗi* = tình trạng lỗi và đổ thu; *tạm* tách làm hai
thứ khác nhau: **nhập tạm** = tình trạng chờ kiểm, **xuất tạm** = bảng giữ hàng.

## 6. Quy tắc ghi sổ (một hàm, mọi nơi cùng gọi)

Mọi đường làm tồn đổi (bấm *Ghi sổ* trên màn, phiếu tự sinh từ đơn, chốt đối chiếu, phiếu đảo, script nạp đầu kỳ) đều gọi **một
hàm** `post_stock_doc`. Không nơi nào khác được ghi vào sổ kho và bảng tồn.

### 6.1 Các bước, trong một giao dịch

| Bước | Việc |
|---|---|
| 1 | Kiểm phiếu theo mục 7. Sai thì dừng, không ghi gì |
| 2 | Liệt kê mọi khóa tồn mà phiếu đụng tới (dòng điều chuyển có hai khóa). **Xếp theo một thứ tự cố định** rồi khóa các dòng `tab_stock_balance` tương ứng (`SELECT ... FOR UPDATE`); khóa nào chưa có dòng thì tạo dòng tồn 0 trước. Xếp thứ tự để hai phiếu ghi cùng lúc không khóa chéo nhau |
| 3 | Với từng dòng phiếu theo `line_no`: tính giá (mục 6.2), thêm dòng sổ, cập nhật dòng tồn (số lượng, giá trị, giá bình quân, ngày nhập, xuất cuối) |
| 4 | Cơ sở dữ liệu từ chối nếu tồn của khóa nào xuống dưới 0 (`CHECK`); hàm bắt lỗi đó và trả câu báo nêu rõ mã, kho, thương hiệu, tồn hiện có, lượng cần |
| 5 | Kiểm **tồn tại ngày của phiếu**: với mỗi khóa bị giảm, tổng sổ tới hết `doc_date` (kể cả dòng vừa thêm) không được âm. Chặn trường hợp ghi lùi ngày một phiếu xuất về trước lúc hàng nhập |
| 6 | Dòng xuất có `reservation_id`: cộng `qty_issued` của dòng giữ; đủ thì chuyển *đã xuất đủ* |
| 7 | Phiếu sang *đã ghi sổ*, ghi `posted_at`, `posted_by`; ghi nhật ký |

### 6.2 Giá và số lượng theo từng loại phiếu

| Loại phiếu | Số lượng vào sổ | Giá của dòng sổ | Tác động lên giá trị tồn |
|---|---|---|---|
| Nhập | `+qty` | `unit_cost` người lập nhập; lý do có cờ giá 0 thì 0; hàng không phải của mình thì 0 | `value += qty × unit_cost` |
| Xuất | `−qty` | Giá bình quân của khóa **ngay lúc ghi sổ** | `value −= qty × giá bình quân`. Xuất hết tồn thì trừ hết phần giá trị còn lại, để không sót số lẻ |
| Điều chuyển | `−qty` ở khóa nguồn, `+qty` ở khóa đích | Cả hai dòng lấy giá bình quân của **khóa nguồn** | Nguồn giảm, đích tăng đúng một số tiền. Hàng chuyển đi **giữ nguyên giá** |
| Điều chỉnh, `qty > 0` | `+qty` | `unit_cost` nếu có; trống thì giá bình quân hiện tại của khóa | Tăng |
| Điều chỉnh, `qty < 0` | `−|qty|` | Giá bình quân hiện tại | Giảm |
| Điều chỉnh, `qty = 0` | 0 | (không dùng) | `value += amount` (dương hoặc âm); dùng khi giá nhập bị sửa sau khi đã ghi sổ |

- Giá bình quân tính **liên hoàn theo thứ tự ghi sổ**, không theo ngày của phiếu. Ghi lùi ngày một phiếu **không** tính lại giá
  của các phiếu đã ghi sau nó.
- Tiền làm tròn 2 số lẻ, giá 4 số lẻ, số lượng 3 số lẻ. Đơn vị có `must_be_whole` thì số lượng trên dòng phải là số nguyên.

### 6.3 Ví dụ kiểm (dùng làm số mong đợi của bài kiểm)

Kho tại nơi gia công Hà Long, thương hiệu IDA, mã `CHT9001` (giả), tình trạng thường, không lô.

| # | Phiếu | Số lượng | Giá | Tồn sau | Giá trị sau | Bình quân sau |
|---|---|---|---|---|---|---|
| 1 | Nhập mua | +1.000 | 2.000 | 1.000 | 2.000.000 | 2.000 |
| 2 | Nhập mua | +500 | 2.300 | 1.500 | 3.150.000 | 2.100 |
| 3 | Xuất sản xuất theo đơn | −802 | 2.100 | 698 | 1.465.800 | 2.100 |
| 4 | Điều chuyển *Phát hiện lỗi* 10 cái | −10 (thường) | 2.100 | 688 | 1.444.800 | 2.100 |
| | | +10 (lỗi) | 2.100 | lỗi: 10 | lỗi: 21.000 | 2.100 |
| 5 | Phiếu đảo của phiếu 3 | +802 | 2.100 | 1.490 | 3.129.000 | 2.100 |
| 6 | Xuất 2.000 | | | **bị chặn**: tồn 1.490, cần 2.000 | | |

Giữ hàng: đơn 2.000 chai cần 2.000 `CHT9001`. Tồn thường 1.500, giữ 2.000 thì *có thể sản xuất* là −500, hiện **còn thiếu 500**
(không chặn). Nhận 802 thành phẩm: phiếu xuất 802 trừ tồn còn 698, phần giữ còn 1.198.

### 6.4 Phiếu đảo

| Điểm | Luật |
|---|---|
| Cách lập | Từ một phiếu đã ghi sổ bấm *Hủy phiếu*: hệ thống tạo phiếu mới cùng loại, `reverses_doc_id` trỏ phiếu gốc, **ghi sổ ngay** |
| Dòng sổ của phiếu đảo | Ngược dấu từng dòng sổ của phiếu gốc, **giữ đúng giá của dòng gốc** (không lấy giá bình quân hiện tại) |
| Ngày | Ngày của phiếu đảo là ngày hủy; nếu kỳ của phiếu gốc còn mở thì người hủy được chọn lấy ngày của phiếu gốc |
| Chặn | Đảo một phiếu nhập mà hàng đã xuất đi thì tồn sẽ âm: bị chặn như mọi phiếu khác. Phải xử lý phần đã xuất trước |
| Phiếu đảo có đảo được không | Không. Muốn làm lại thì lập phiếu mới |
| Phiếu đã có phiếu khác bám vào | Phiếu điều chỉnh sinh từ đối chiếu chỉ đảo được khi đối chiếu đó mở lại |

### 6.5 Phiếu sinh từ đơn (phần K2)

| Sự kiện ở đơn | Kho làm |
|---|---|
| Yêu cầu sản xuất được duyệt | Gọi hàm bung lượng của phần Sản phẩm cho từng dòng đơn; với mỗi thành phần do **bên mình lo**, có mã và có quản tồn: tạo dòng giữ hàng ở kho của nơi làm, thương hiệu của đơn |
| Một lần có hàng (nhận N thành phẩm) | Bung lượng cho N; tạo **một phiếu xuất nháp** lý do *Xuất sản xuất theo đơn*, điền sẵn dòng, trỏ về lần có hàng và về dòng giữ; người phụ trách xem tồn trước, tồn sau rồi bấm ghi sổ. Cùng lúc tạo phiếu **nhập thành phẩm** nháp |
| Đơn hủy | Các dòng giữ chuyển *đã hủy*; phiếu đã ghi sổ không đụng |
| Thành phần do khách hoặc nơi gia công lo | Không giữ, không xuất từ tồn của mình |

Lượng xuất của mỗi lần = kết quả hàm bung lượng cho **số thành phẩm thực nhận** của lần đó (đã gồm hao hụt ghi trên định mức).

## 7. Luật kiểm khi ghi

Luật toàn vẹn thì **chặn**; luật nghiệp vụ còn hỏi thì **cảnh báo**.

| # | Luật | Chặn hay cảnh báo |
|---|---|---|
| 1 | Phiếu nháp lưu được khi thiếu thông tin; **ghi sổ** mới kiểm đủ | |
| 2 | Ghi sổ: có công ty, kho, lý do cùng loại phiếu, ít nhất một dòng | Chặn |
| 3 | Kho phải bật `uses_stock_ledger` và đang dùng | Chặn |
| 4 | Mã phải có quản tồn và có đơn vị tồn | Chặn |
| 5 | Số lượng dương (trừ phiếu điều chỉnh); đơn vị số nguyên thì không có số lẻ | Chặn |
| 6 | Mã bật theo lô thì dòng phải có lô; lô phải thuộc đúng mã | Chặn |
| 7 | Tồn không âm trên đúng khóa, cả hiện tại lẫn tại ngày của phiếu | Chặn |
| 8 | Ngày của phiếu không rơi vào kỳ đã khóa của kho xuất, kho nhận | Chặn |
| 9 | Ngày của phiếu không ở tương lai | Chặn |
| 10 | Dòng điều chuyển đổi ít nhất một trong kho, thương hiệu, tình trạng, lô; không chuyển sang chính khóa cũ | Chặn |
| 11 | Lý do có cờ cần chứng từ gốc thì phiếu phải có chứng từ gốc | Chặn |
| 12 | Một lần nhận hàng của đơn mua hàng chỉ làm chứng từ gốc cho các phiếu nhập có **tổng số lượng không vượt** số đã nhận | Chặn |
| 13 | Phiếu nhập mua không có giá, hoặc giá 0 mà lý do không phải loại giá 0 | Cảnh báo |
| 14 | Hàng đã quá hạn dùng, hoặc lô đã tắt cờ dùng được, mà vẫn xuất cho sản xuất | Cảnh báo |
| 15 | Xuất cho đơn nhiều hơn phần đang giữ của đơn đó | Cảnh báo |
| 16 | Xuất hàng thường làm *tồn có thể sản xuất* âm (ăn vào phần đang giữ cho đơn khác) | Cảnh báo |
| 17 | Nơi nhận của phiếu xuất sản xuất không nằm trong phạm vi hồ sơ pháp lý của mã thành phẩm | Cảnh báo (theo hàm kiểm pháp lý của phần Sản phẩm) |
| 18 | Xóa: chỉ xóa được phiếu nháp. Kho, mã, lô, lý do đã có dòng sổ thì không xóa được, chỉ ngưng dùng | Chặn |

## 8. Báo cáo, truy vấn và chỉ mục

| Mã | Báo cáo | Thay sheet | Đọc bảng | Phần |
|---|---|---|---|---|
| KB01 | Tồn hiện tại theo kho, thương hiệu, mã; cột thường, chờ kiểm, lỗi, đổ thu, đang giữ, có thể sản xuất, giá trị | TỒN KHO; 8.1 / 9.1 Tồn kho tổng | `tab_stock_balance`, `tab_stock_reservation` | K1 (cột giữ: K2) |
| KB02 | Sổ giao dịch: từng dòng sổ, tồn sau mỗi giao dịch | TỒN KHO THEO KỲ; GIAO DỊCH VTBB | `tab_stock_ledger` (tồn sau giao dịch tính bằng hàm cửa sổ theo khóa) | K1 |
| KB03 | Xuất nhập tồn theo kỳ: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh, cuối kỳ; số lượng và giá trị | XNT VTBB; báo cáo tháng, quý | `tab_stock_ledger` gom theo `doc_date` và nhóm báo cáo của lý do | K1 |
| KB04 | Danh sách phiếu kho; lọc loại, lý do, trạng thái, kho, nơi gia công, ngày, chứng từ gốc | NHẬP KHO, XUẤT KHO, 3. NXC THỰC TẾ | `tab_stock_doc` | K1 |
| KB05 | Tồn theo lô và hạn dùng; lô sắp hết hạn | 8 / 9 Tồn kho chi tiết; 4. TỒN KHO THỰC TẾ | `tab_stock_balance`, `tab_stock_lot` | K1 |
| KB06 | Cảnh báo tồn dưới mức tối thiểu và đề xuất đặt: `làm tròn lên((mức tối thiểu − tồn − đang đặt) ÷ lượng đặt tối thiểu) × lượng đặt tối thiểu` | MIN MOQ; THÔNG TIN | `tab_stock_level`, `tab_stock_balance` | K1 |
| KB07 | Tuổi tồn và hàng chậm luân chuyển (số ngày từ lần nhập cuối, lần xuất cuối) | Cột số ngày tồn | `tab_stock_balance` | K1 |
| KB08 | Tồn tại nơi gia công theo thương hiệu | BC tồn kho tại NCC GC | `tab_stock_balance` nối `tab_warehouse` | K1 |
| KB09 | Đang giữ và còn thiếu theo đơn | Xuất tạm; đơn đang treo | `tab_stock_reservation`, `tab_stock_balance` | K2 |
| KB10 | Hao hụt: lượng và giá trị theo lý do có cờ hao hụt, so với mức cho phép | Tỷ lệ hao hụt | `tab_stock_ledger`, `tab_stock_loss_policy` | K3 |
| KB11 | Đối chiếu tồn với nơi gia công và lịch sử xử lý chênh lệch | ĐỐI CHIẾU NCC; LỊCH SỬ ĐỐI CHIẾU; biên bản xác nhận tồn | `tab_stock_recon`, `tab_stock_recon_line` | K3 |
| KB12 | Lệch giữa phiếu nhập mua và lần nhận hàng của đơn mua hàng (số lượng, giá, lần nhận chưa có phiếu nhập) | Không có | `tab_stock_doc`, `tab_stock_doc_line`, bảng lần giao của đơn mua hàng | K1 |

Chỉ mục:

| Bảng | Chỉ mục | Phục vụ |
|---|---|---|
| `tab_stock_doc` | unique `(code)`, unique `(reverses_doc_id)`, `(warehouse_id, doc_date)`, `(status, doc_date)`, `(source_type, source_id)`, `(partner_id, doc_date)` | KB04; tìm phiếu của một chứng từ gốc |
| `tab_stock_doc_line` | `(doc_id, line_no)`, `(product_id)`, `(reservation_id)` | Đọc dòng của phiếu; phiếu của một mã |
| `tab_stock_ledger` | `(warehouse_id, product_id, doc_date, id)`, `(product_id, doc_date)`, `(doc_id)`, `(doc_date, warehouse_id)`, `(lot_id)` | KB02, KB03; tồn tại một ngày; dòng sổ của một phiếu |
| `tab_stock_balance` | unique bảy chiều (mục 4.7), `(product_id)`, `(warehouse_id, qty)` | KB01, KB05, KB08; tồn của một mã ở mọi kho |
| `tab_stock_lot` | unique `(product_id, lot_no)`, `(exp_date)` | Lô sắp hết hạn |
| `tab_stock_reservation` | `(source_type, source_id)`, `(warehouse_id, product_id, status)` | KB09; tính tồn có thể sản xuất |
| `tab_stock_period` | unique `(warehouse_id, period)` | |
| `tab_stock_level` | unique `(warehouse_id, product_id)` | KB06 |
| `tab_stock_recon_line` | `(recon_id)`, `(product_id)` | KB11 |

Quy mô ước: vài chục kho; vật tư bao bì khoảng 4.000 dòng nhập xuất một năm, cộng nguyên liệu, bán thành phẩm và thành phẩm
ước dưới 30.000 dòng sổ một năm; bảng tồn dưới 20.000 dòng. Dữ liệu nhỏ: không phân vùng, không bảng tổng hợp theo kỳ; đầu kỳ
của báo cáo tính thẳng từ sổ. Mọi danh sách phân trang và xếp tại máy chủ theo luật chung.

## 9. Quyền, nhật ký, nhiều công ty

| Điểm | Thiết kế |
|---|---|
| Khóa quyền mới | `stock_doc` (phiếu kho: xem, tạo, sửa nháp, xóa nháp, **ghi sổ và hủy** = hành động duyệt, in, xuất) · `stock` (tồn, sổ kho, báo cáo: xem, xuất) · `stock_recon` (đối chiếu, kiểm kê, khóa kỳ) |
| Phạm vi dữ liệu | Theo công ty (`company_id`) và người lập (`created_by`), khai trong bảng phạm vi như mọi khóa quyền khác. Phân theo từng kho cho thủ kho: để sau |
| Danh mục | Kho giữ khóa `warehouse` đang có. Lý do, mức tối thiểu, chính sách hao hụt: người có quyền duyệt của `stock_doc` |
| Giá | Cột đơn giá, thành tiền, giá trị tồn chỉ hiện với người có quyền xem giá (theo khóa quyền giá nguyên vật liệu đang có); người khác thấy số lượng |
| Nhật ký | Ghi sổ, hủy, khóa và mở kỳ, chốt đối chiếu đều ghi nhật ký hành động. Sổ kho tự nó đã là lịch sử, không ghi nhật ký thay đổi từng dòng |
| Nhiều công ty | Công ty nằm trong khóa tồn. Một kho vật lý giữ hàng của nhiều công ty được; mỗi phiếu một công ty |

## 10. Ảnh hưởng tới phần đang chạy

| Chỗ | Việc phải làm |
|---|---|
| Sổ cũ của Thu mua (`tab_inventory`, `tab_inventory_move`, `tab_goods_receipt`) | **Không đổi.** Các đường ghi qua đơn mua hàng giữ nguyên |
| `tab_warehouse` | Thêm 6 cột có mặc định; màn danh mục kho thêm ô. Đường tạo, sửa kho hiện có không hỏng |
| Bảng phạm vi dữ liệu | Khai ba khóa quyền mới, nếu không bài kiểm canh khai đủ phạm vi sẽ đỏ |
| Kiểm tham chiếu trước khi xóa kho, sản phẩm, công ty, nhà cung cấp, thương hiệu | Khai thêm các bảng mới vào ba chỗ đếm tham chiếu, để không xóa được thứ đang có dòng sổ |
| Gộp công ty trùng | Khai các bảng mới có `company_id` vào danh sách bảng đặc biệt; bảng tồn phải cộng dồn hai dòng trùng khóa sau khi gộp |
| Báo cáo thu mua và trang chủ đang cộng giá trị tồn của sổ cũ | Giữ nguyên, **không** cộng giá trị sổ mới vào |
| Trợ lý AI đọc tồn | Giữ công cụ cũ cho sổ cũ; công cụ đọc sổ mới thêm sau, khi phần K1 chạy |
| Phần Sản phẩm | Kho chỉ dùng các điểm bám ở mục 11.6 của thiết kế Sản phẩm; bộ mã `StockCondition` thêm số 4 *chờ kiểm* |

## 11. Ánh xạ từ sheet và số dư đầu kỳ

| Cột trên sheet | Vào |
|---|---|
| Ngày nhập, ngày xuất | `tab_stock_doc.doc_date` |
| Số phiếu yêu cầu, số chứng từ | `tab_stock_doc.code` (số cũ ghi vào `note` khi nạp) |
| Phân loại | `reason_id` |
| Tên kho viết tắt, mã kho | `warehouse_id` |
| Kho xuất, kho nhập (sổ thành phẩm) | `warehouse_id`, `to_warehouse_id` |
| Tên thương hiệu | dòng: `brand_id` |
| Mã nội bộ | dòng: `product_id` |
| Lượng nhập, lượng xuất | dòng: `qty` |
| SL thùng, quy cách thùng | dòng: `pack_qty`, `pack_size` |
| Giá, thành tiền | dòng: `unit_cost`, `amount` |
| Số lô, ngày sản xuất, hạn sử dụng, số CAS, kết quả Lab | `tab_stock_lot` |
| Mã ĐMH, mã đơn đặt hàng, mã lệnh phối, mã sự cố | `source_type`, `source_id`, `source_code` |
| Đơn vị nhận hóa đơn | `company_id` |
| Số hóa đơn | `invoice_no` |
| Tên nhà cung cấp | `partner_id` |
| Tài xế, số xe, ghi chú trên phiếu gửi nhà cung cấp | `driver_name`, `vehicle_no`, `print_note` |
| Hình ảnh phiếu | Tệp đính kèm của phiếu |
| Min, MOQ | `tab_stock_level` |
| % hao hụt theo nơi gia công | `tab_stock_loss_policy` |
| Tồn theo nơi gia công báo, lệch, kết luận | `tab_stock_recon_line` |

**Số dư đầu kỳ.** Không nạp lại lịch sử nhập xuất cũ. Mỗi kho chọn một **ngày chốt**; lập phiếu nhập lý do *Nhập đầu kỳ* cho
từng kho với số lượng, tình trạng (dùng được, lỗi), lô và đơn giá tại ngày đó. Phiếu đầu kỳ đi qua đúng hàm ghi sổ. Điều kiện
để bật tự sinh phiếu xuất theo đơn cho một kho: số dư đầu kỳ của kho đó đã được phòng xác nhận khớp.

## 12. Các phần và thứ tự làm

Mỗi phần đi đủ bốn cổng như phần Sản phẩm: viết kỹ, agent rà độc lập, chủ dự án duyệt, làm rồi rà theo nghiệm thu.

| # | Phần | Bảng | Cần trước | Thay được gì |
|---|---|---|---|---|
| K0 | Chạy thử thiết kế trên database thử: lược đồ, hàm ghi sổ, ví dụ ở mục 6.3, chặn tồn âm bằng `CHECK`, hai phiếu ghi cùng lúc | (không) | Database thử của phần Sản phẩm | |
| K1 | Kho lõi: danh mục kho, lý do, lô, phiếu, sổ, tồn, khóa kỳ, mức tối thiểu, số dư đầu kỳ; báo cáo KB01 đến KB08, KB12 | Bảng 1 đến 9 | **P1 của phần Sản phẩm** | Sổ xuất nhập tồn vật tư bao bì (trừ xuất theo đơn) |
| K2 | Nối kho với đơn: giữ hàng, phiếu xuất và phiếu nhập thành phẩm sinh từ đơn; KB09 | Bảng 10 | K1; P4 của phần Sản phẩm (hàm bung lượng); yêu cầu sản xuất | Sheet xuất kho theo đơn, cột xuất tạm |
| K3 | Đối chiếu với nơi gia công, kiểm kê, hao hụt; KB10, KB11 | Bảng 11 đến 13 | K1; P5 của phần Sản phẩm (hàm đổi mã) | Các sheet đối chiếu, biên bản xác nhận tồn |
| K4 | Nguyên liệu, bán thành phẩm theo lô; lệnh phối | Dùng bảng K1 | K1, K2 | Sổ xuất nhập tồn nguyên liệu, bán thành phẩm |
| K5 | Màn hình | (giao diện) | K1 | Viết riêng |

## 13. Điều đã tự quyết và dữ liệu cần cung cấp

### 13.1 Điểm đã tự quyết

Không điểm nào đổi mà phải sửa khóa tồn.

| # | Điểm | Quyết | Nếu đổi thì sửa |
|---|---|---|---|
| 1 | Thương hiệu thêm vào sổ cũ hay làm sổ riêng | **Sổ riêng**; sổ cũ của Thu mua giữ nguyên | Không đổi được rẻ; đây là quyết định nền |
| 2 | Hàng lỗi là kho riêng hay tình trạng | **Tình trạng** trong cùng kho; vẫn khai được kho lỗi như kho thường nếu phòng muốn | Dữ liệu danh mục kho |
| 3 | Nhập tạm chờ kiểm | Là tình trạng *chờ kiểm*; kiểm xong lập phiếu chuyển, không sửa dòng cũ | Dữ liệu (bỏ dùng tình trạng này) |
| 4 | Xuất tạm, giữ hàng cho đơn | Bảng giữ hàng riêng, không làm đổi tồn; giữ vượt tồn được phép | Một điều kiện trong hàm giữ hàng |
| 5 | Tồn có thể sản xuất | Tồn thường trừ phần đang giữ; hàng chờ kiểm **không** tính | Một dòng trong truy vấn |
| 6 | Giá nhập | **Chưa VAT**, theo thiết kế giá vốn. Phí vận chuyển không cộng vào giá | Cách nhập giá trên phiếu |
| 7 | Cách tính giá xuất | Bình quân liên hoàn theo khóa tồn (nên mã theo lô có giá theo từng lô), theo thứ tự ghi sổ | Hàm ghi sổ |
| 8 | Tồn âm | Chặn hẳn, cả hiện tại lẫn tại ngày của phiếu | Bỏ bước 5 của mục 6.1 nếu chỉ muốn chặn hiện tại |
| 9 | Khóa kỳ theo từng nơi hay cả tháng | Theo từng kho; khóa cả tháng là khóa mọi kho | Không phải sửa |
| 10 | Chuyển hàng giữa hai công ty | Xuất bán nội bộ và nhập mua, hai phiếu; không phải điều chuyển | Thêm lý do |
| 11 | Mượn hàng giữa hai thương hiệu | Phiếu điều chuyển *Chuyển thương hiệu*, giữ nguyên giá; trả là phiếu ngược chiều | Thêm lý do |
| 12 | Thành phẩm chiết khấu bằng hàng, hàng mẫu, cho tặng | Nhập giá 0 theo cờ của lý do | Cờ trên lý do |
| 13 | Hàng của khách, của nơi gia công | Có chiều *chủ hàng* trong khóa tồn; chỉ theo dõi số lượng, không có giá trị. Chưa ghi là của khách nào | Thêm cột khách khi có danh mục khách hàng |
| 14 | Lượng xuất cho mỗi lần có hàng | Theo **số thành phẩm thực nhận** nhân định mức, gồm hao hụt ghi trên định mức | Tham số của bước sinh phiếu |
| 15 | Ai duyệt phiếu | Chưa có bước duyệt riêng: người có quyền *ghi sổ* là người chịu trách nhiệm. Bước duyệt nhiều cấp làm bằng bảng cấu hình ở phần màn hình | Thêm bước, không đổi bảng |
| 16 | Xuất xử lý hàng lỗi trừ tồn nào | Trừ đúng tình trạng ghi trên dòng (lỗi); không tự trừ tồn thường | Không phải sửa |
| 17 | Hàng mua về kho sản xuất | Điều phối lập phiếu nhập từ lần nhận hàng, chọn thương hiệu; không tự sinh ngầm | Bật tự sinh khi đơn mua hàng có thương hiệu |

### 13.2 Dữ liệu cần người cung cấp

| # | Dữ liệu | Ai | Thiếu thì |
|---|---|---|---|
| 1 | Danh mục kho đang dùng thật: mã, loại, thuộc nơi gia công nào, công ty nào | Điều phối, Kho | Không lập được phiếu cho kho đó |
| 2 | Số dư đầu kỳ từng kho tại ngày chốt: thương hiệu, mã, tình trạng, số lượng, lô, đơn giá | Điều phối, Kế toán | Kho đó chưa chạy được; không bật tự sinh phiếu xuất |
| 3 | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã | Điều phối VTBB | Không có cảnh báo và đề xuất đặt |
| 4 | % hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | QLSX | Hao hụt cho phép tính là 0 |
| 5 | Soát bộ lý do ở mục 4.2 | Điều phối | Dùng bộ ban đầu; phòng tự thêm sau |

### 13.3 Cần chủ dự án quyết

| # | Việc |
|---|---|
| 1 | Duyệt hướng **sổ riêng, không đụng sổ cũ của Thu mua** (điểm 1 ở mục 13.1) |
| 2 | Duyệt bản này để chạy thử (K0) rồi giao lập trình K1 sau khi phần Sản phẩm xong P1 |

## 14. Để sau

| Việc | Vì sao chưa |
|---|---|
| Sổ thuế song song với sổ nội bộ | Quyết định lớn, lộ trình đã xếp sau. Khóa tồn không cản: thêm một sổ thứ hai cùng cấu trúc |
| Tồn lỗi theo từng bước xử lý (nghi ngờ, chờ phương án, chờ xử lý lại, chờ tiêu hủy...) | Là dữ liệu của hồ sơ sự cố; sổ kho chỉ biết thường, lỗi, đổ thu, chờ kiểm. Phiếu kho đã trỏ được về mã sự cố |
| Khách hàng cụ thể của hàng khách gửi | Chưa có danh mục khách hàng |
| Phí lưu kho nơi gia công tính | Thuộc phần tiền |
| Phân quyền theo từng kho cho thủ kho | Chưa có vai trò thủ kho thật |
| Nhập số lượng theo đơn vị khác đơn vị tồn (thùng, tấn) rồi tự quy đổi | Trước mắt nhập theo đơn vị tồn; số thùng chỉ để in |
| Chuyển sổ cũ của Thu mua sang sổ mới | Chỉ làm khi đơn mua hàng có thương hiệu và đường ghi của đơn mua hàng thôi viết lại quá khứ |
| Bước duyệt nhiều cấp, hạn mức duyệt | Làm bằng bảng cấu hình ở phần màn hình |
| Mã vạch, vị trí kệ trong kho | Chưa có nhu cầu |
