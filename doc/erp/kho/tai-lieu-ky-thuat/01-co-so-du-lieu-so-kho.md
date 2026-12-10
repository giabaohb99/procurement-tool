# 01. Cơ sở dữ liệu sổ kho và phiếu kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.5 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, đã qua một lượt rà độc lập, chờ chạy thử và chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

**Đọc trước:** [00. Giải thích từ ngữ](00-giai-thich-tu-ngu.md), có một ví dụ kể kho làm việc thế nào và nghĩa của các từ dùng
trong tệp này (xác nhận, phiếu hủy, giữ hàng, tình trạng hàng, thu hồi, chốt sổ tháng...).

Thiết kế bảng cho **phần Kho dùng cho Sản xuất gia công**: danh mục kho, phiếu nhập / xuất / chuyển / điều chỉnh, sổ kho,
tồn, lô, giữ hàng cho đơn, chốt sổ tháng, đối chiếu với nơi gia công. Viết theo
[luật tài liệu và thiết kế của cụm Sản xuất](../../../../.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md) mục 6 và 7, và bám vào
phần Sản phẩm ở các điểm ghi tại [mục 11.6 của thiết kế Sản phẩm](../../san-xuat/san-pham/01-co-so-du-lieu.md).

Căn cứ: mã nguồn kho đang chạy của Thu mua (đối chiếu ngày 10/12/2026); 55 tính năng SX-KHO ở
[tài liệu chức năng Kho](../../san-xuat/chuc-nang/12-kho.md); cấu trúc các sổ kho phòng đang dùng (bản đồ tệp
[23](../../san-xuat/nghien-cuu/ban-do-tep/23-4-xuat-nhap-ton-vtbb.md),
[17](../../san-xuat/nghien-cuu/ban-do-tep/17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md),
[31](../../san-xuat/nghien-cuu/ban-do-tep/31-sx-dieu-phoi-thanh-pham.md),
[25](../../san-xuat/nghien-cuu/ban-do-tep/25-bc-vtbb.md)). Chưa có mã nào; chưa chạy thử.

Bản 0.2 sửa theo **lượt rà độc lập ngày 10/12** (hai agent: một agent thử bẻ gãy sổ và tiền bằng kịch bản số, một agent đối
chiếu với mã nguồn đang chạy và 55 tính năng): 15 điểm chặn, 22 điểm nên sửa, xử lý từng điểm ở mục 15.

Bản 0.5 (cùng ngày): ghi rõ **mục đích của kho tổng** (chuyển hàng giữa các kho con không làm đổi số tổng); thêm **chi phí kèm lần
nhập** (vận chuyển, bốc xếp) trên phiếu nhập, chọn cộng vào giá vốn hay không; báo cáo tuổi tồn thêm **chi phí lưu kho ước tính**.

Bản 0.4 (cùng ngày), theo quyết định của chủ dự án: đổi tiếp từ ngữ (*dòng tồn*, *xác nhận phiếu*, *phiếu hủy*, *dòng nhập / dòng
xuất*, *phiếu chuyển*, *chốt sổ tháng*, *tồn ban đầu*, *loại nhập xuất*, *đợt giao thành phẩm*; giữ *phiếu điều chỉnh* và *chứng từ
gốc*); thêm **kho tổng** và bảng định nghĩa các loại kho (mục 4.1); **Kho làm song song với phần Sản phẩm, không chờ P1** (mục 12).

Bản 0.3 (cùng ngày) **đổi các từ khó hiểu sang từ thường** theo góp ý của chủ dự án (*thu hồi* thay cho *thu hồi*, *dòng tồn* thay cho
*dòng tồn*, *dòng nhập / dòng xuất*, *kho trung chuyển*, *tính vật tư theo định mức*, *mức lệch cho phép*), thêm mục 3.1
*bảng nào phục vụ chức năng nào*, và nói rõ thương hiệu của hàng lấy từ đâu. Không đổi bảng, không đổi luật.

## Mục lục

1. [Tám nguyên tắc](#1-tám-nguyên-tắc)
2. [Hiện trạng và cách sống cạnh sổ cũ](#2-hiện-trạng-và-cách-sống-cạnh-sổ-cũ)
3. [Danh sách bảng](#3-danh-sách-bảng)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Quy tắc xác nhận phiếu (một hàm, mọi nơi cùng gọi)](#6-quy-tắc-xác-nhận-phiếu-một-hàm-mọi-nơi-cùng-gọi)
7. [Luật kiểm khi ghi](#7-luật-kiểm-khi-ghi)
8. [Báo cáo, truy vấn và chỉ mục](#8-báo-cáo-truy-vấn-và-chỉ-mục)
9. [Quyền, nhật ký, nhiều công ty](#9-quyền-nhật-ký-nhiều-công-ty)
10. [Ảnh hưởng tới phần đang chạy](#10-ảnh-hưởng-tới-phần-đang-chạy)
11. [Ánh xạ từ sheet, khác với cách làm hiện tại, tồn ban đầu](#11-ánh-xạ-từ-sheet-khác-với-cách-làm-hiện-tại-tồn-ban-đầu)
12. [Các phần và thứ tự làm](#12-các-phần-và-thứ-tự-làm)
13. [Điều đã tự quyết và dữ liệu cần cung cấp](#13-điều-đã-tự-quyết-và-dữ-liệu-cần-cung-cấp)
14. [Để sau](#14-để-sau)
15. [Kết quả rà độc lập và cách xử lý](#15-kết-quả-rà-độc-lập-và-cách-xử-lý)

## 1. Tám nguyên tắc

| # | Nguyên tắc | Hệ quả trong thiết kế |
|---|---|---|
| 1 | **Một sổ kho của Sản xuất, chỉ ghi thêm.** Tồn không sửa tay; tồn chỉ đổi khi một phiếu được xác nhận | Bảng sổ kho không có sửa, không có xóa. Hủy một phiếu là lập **phiếu hủy** |
| 2 | **Một loại phiếu chung** cho nhập, xuất, chuyển, điều chỉnh | Một bảng đầu phiếu, một bảng dòng; phân biệt bằng loại phiếu và loại nhập xuất |
| 3 | **Tồn tách theo đúng cách phòng đang tách**: kho + thương hiệu + mã, thêm công ty, tình trạng hàng, lô, chủ hàng. Mỗi bộ thông tin đó là một **dòng tồn**, giống một dòng trên sheet TỒN KHO | Tám thông tin có sẵn từ đầu; thông tin nào chưa dùng thì để giá trị mặc định, không phải đổi cách tách về sau |
| 4 | **Cấm tồn âm** trên từng dòng tồn, ở mọi ngày | Service kiểm trước; cơ sở dữ liệu có ràng buộc trên bảng tồn làm lưới cuối |
| 5 | **Mỗi phiếu trỏ về chứng từ gốc** | Từ số tồn lần ra dòng sổ, từ dòng sổ ra phiếu, từ phiếu ra đơn, lần giao hàng, lệnh phối, sự cố |
| 6 | **Giá đi theo phiếu** | Phiếu nhập mang giá; phiếu xuất lấy giá bình quân lúc xác nhận; ERP không tự ghi sổ kế toán |
| 7 | **Ít phải hỏi nhất** | Chỗ phòng chưa trả lời (chốt sổ tháng theo từng kho hay cả tháng, hàng lỗi là kho riêng hay tình trạng, ai sở hữu hàng) được thiết kế để **cả hai cách đều ghi được**; điểm tự quyết gom ở mục 13 |
| 8 | **Kho không đụng bảng của phần khác** | Không thêm cột vào bảng sản phẩm; không đọc thẳng bảng định mức (gọi hàm tính vật tư theo định mức của phần Sản phẩm, bên đó gọi là *tính vật tư theo định mức*); sổ kho cũ của Thu mua giữ nguyên |

## 2. Hiện trạng và cách sống cạnh sổ cũ

Kho đang chạy là của Thu mua, gồm bốn bảng:

| Bảng | Đang làm gì | Điểm không hợp với sổ mới |
|---|---|---|
| `tab_warehouse` | Danh mục kho: mã, tên, địa chỉ | Không có loại kho, công ty, nơi gia công; kho thật lẫn với tên nhà cung cấp |
| `tab_inventory` | Tồn theo *công ty + kho + mã*, có giá bình quân | Không có thương hiệu, lô, tình trạng. Mỗi lần đổi là **tính lại cả sổ** của bộ *công ty + kho + mã* đó |
| `tab_inventory_move` | Phát sinh, chỉ hai loại: nhận hàng của đơn mua hàng và điều chỉnh tay | **Bị ghi đè và xóa cứng** mỗi lần lưu đơn mua hàng, sửa giá sau duyệt, hoàn tác lần nhập. Không chặn tồn âm. Nối bằng chuỗi mã |
| `tab_goods_receipt` | Phiếu nhận hàng ngầm, mỗi lần giao của **một dòng hàng** một phiếu | Sửa số nhận về 0 là xóa, nhận lại là sinh id mới |

Hai sổ khác nhau ở tận gốc: sổ cũ **viết lại quá khứ được**, sổ mới **chỉ ghi thêm**. Vì vậy:

| Quyết định | Nội dung |
|---|---|
| Sổ mới là **bảng riêng** | Sổ mới **có thương hiệu trên từng dòng** nên biết hàng của thương hiệu nào (mục 4.5). Sổ **cũ** của Thu mua không có thương hiệu và được để nguyên như vậy: không thêm cột thương hiệu vào `tab_inventory`, không cho hàm tính lại của sổ cũ đụng bảng mới |
| Ba bảng cũ **giữ nguyên** | Thu mua, trang chủ, báo cáo thu mua, trợ lý AI tiếp tục đọc sổ cũ như hiện nay. Đơn mua hàng nhận hàng vào một kho đã bật cờ sổ mới **vẫn xác nhận cũ** như cũ |
| Danh mục kho **dùng chung** | `tab_warehouse` thêm cột; kho nào đi theo sổ mới thì bật cờ `uses_stock_ledger` |
| Nối hai bên bằng **phiếu nhập trỏ về lần giao của đơn mua hàng** | Hàng mua về kho sản xuất: Điều phối lập phiếu *nhập mua* từ một đơn mua hàng; mỗi dòng phiếu trỏ một lần giao, lấy sẵn số lượng, giá và **chọn thương hiệu** (đơn mua hàng không có thương hiệu). Không tự sinh ngầm, vì sổ cũ còn sửa lùi được |
| Lệch giữa hai bên là **báo cáo**, không tự sửa | Đơn mua hàng sửa số lượng, giá, hoặc xóa lần giao sau khi phiếu nhập đã xác nhận: báo cáo KB12 liệt kê, người phụ trách lập phiếu điều chỉnh |
| Không cộng hai sổ | Số tồn của sổ cũ và sổ mới không hiện chung một cột. Kho đã bật cờ thì màn tồn của Thu mua ghi rõ *xem ở sổ kho sản xuất* |

**Điểm lệch so với luật *một sổ kho duy nhất*:** trong lúc hai sổ cùng tồn tại, sổ mới là sổ kho duy nhất **của Sản xuất**, còn sổ
cũ là bản ghi nhận hàng của Thu mua. Hợp nhất hai sổ là việc để sau (mục 14). Điểm này cần chủ dự án duyệt rõ (mục 13.3).

Bản [thiết kế lại danh mục kho v0.1](tdd-redesign-kho.md) (07/2026) đề xuất thêm công ty và loại cho kho; phần đó được gộp vào mục
4.1 của tài liệu này, đổi cột chữ mã nhà cung cấp thành khóa ngoài theo id.

## 3. Danh sách bảng

13 bảng: 1 bảng đã có thêm cột, 12 bảng mới.

| # | Bảng | Vai trò | Phần |
|---|---|---|---|
| 1 | `tab_warehouse` (đã có, thêm 8 cột) | Danh mục kho: kho công ty, kho tại nơi gia công, kho thương mại, kho trung chuyển | K1 |
| 2 | `tab_stock_reason` | Danh mục **loại nhập xuất** nhập, xuất, chuyển, điều chỉnh (cột *Phân loại* trên sheet) kèm các cờ báo cáo | K1 |
| 3 | `tab_stock_lot` | Lô: số lô, ngày sản xuất, hạn dùng | K1 |
| 4 | `tab_stock_doc` | Đầu phiếu kho | K1 |
| 5 | `tab_stock_doc_line` | Dòng phiếu kho | K1 |
| 6 | `tab_stock_ledger` | **Sổ kho**: mỗi lần tồn đổi một dòng, chỉ ghi thêm | K1 |
| 7 | `tab_stock_balance` | **Tồn hiện tại** của từng dòng tồn (tách theo tám thông tin), kèm giá trị và giá bình quân | K1 |
| 8 | `tab_stock_period` | Chốt sổ tháng theo kho và tháng | K1 |
| 9 | `tab_stock_level` | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã (+ thương hiệu) | K1 |
| 10 | `tab_stock_reservation` | Giữ hàng cho đơn | K2 |
| 11 | `tab_stock_loss_policy` | Hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | K3 |
| 12 | `tab_stock_recon` | Đầu phiếu đối chiếu với nơi gia công hoặc kiểm kê | K3 |
| 13 | `tab_stock_recon_line` | Dòng đối chiếu: số bên kia báo, số theo sổ, chênh lệch, cách xử lý | K3 |

### 3.1 Bảng nào phục vụ chức năng nào

Tài liệu chức năng Kho có 55 chức năng (mã SX-KHO-01 đến 55). 47 chức năng chạy trên 13 bảng này; 8 chức năng còn lại nằm ở chỗ
khác hoặc để sau.

| Bảng | Chức năng phục vụ (số là mã SX-KHO) | Số chức năng | Phần |
|---|---|---|---|
| Danh mục kho | 01 danh mục kho, kho tổng và kho con · 37 tồn thành phẩm tại nơi gia công · 51 hàng đang đi đường, ở cảng | 3 | K1 |
| Loại nhập xuất | 02 danh mục loại nhập, xuất | 1 | K1 |
| Phiếu và dòng phiếu | 07 tồn ban đầu · 08 nhập từ mua hàng · 10 nhập hàng chưa kiểm · 12 nhập ruột thu hồi, hàng dư sau sản xuất, hàng được tặng · 13 nhập, chuyển, trả thành phẩm · 21 xuất không theo đơn sản xuất · 22 chuyển kho · 23 xuất bán nội bộ · 24 đưa vào chi phí · 25 hao hụt, đổ bỏ, xuất hủy · 26 hàng lỗi và chuyển tình trạng hàng lỗi · 28 bộ phiếu in · 53 trả nhà cung cấp và nhận hàng đổi · 54 phiếu điều chỉnh | 14 | K1 |
| Sổ kho | 31 sổ giao dịch · 32 tồn theo kỳ · 45 báo cáo xuất nhập tồn theo kỳ | 3 | K1 |
| Tồn hiện tại | 03 tồn theo thương hiệu · 19 chặn xuất quá số đang có · 29 tồn tức thời (dùng được, chờ kiểm, lỗi) · 33 giá trị tồn và giá bình quân · 46 tuổi tồn · 52 hàng của khách và của nơi gia công | 6 | K1 |
| Lô | 09 nhập nguyên liệu, ruột theo lô và hạn dùng · 30 tồn theo lô | 2 | K1 |
| Chốt sổ tháng | 44 chốt sổ tháng | 1 | K1 |
| Mức tối thiểu | 05 mức tồn tối thiểu và lượng đặt tối thiểu · 36 cảnh báo tồn thấp · 47 đề xuất đặt hàng | 3 | K1 |
| Giữ hàng | 14 kiểm đủ vật tư cho đơn · 15 xuất vật tư bao bì theo định mức · 16 xuất ruột theo đơn · 17 giữ hàng cho đơn · 18 trừ tồn theo từng đợt giao thành phẩm · 20 hủy đơn thì thôi giữ | 6 | K2 |
| Hao hụt cho phép | 06 mức hao hụt theo nơi gia công · 48 báo cáo hao hụt | 2 | K3 |
| Đối chiếu (2 bảng) | 38 nạp bảng tồn nơi gia công gửi · 39 đối chiếu · 40 lịch sử và xử lý chênh lệch · 41 so các lần gửi · 42 biên bản xác nhận tồn · 55 kiểm kê cuối năm | 6 | K3 |

Chín bảng của phần K1 gánh 33 chức năng, đủ thay sổ xuất nhập tồn vật tư bao bì. Bốn bảng còn lại chỉ dựng khi làm K2, K3.

| Chức năng không nằm ở 13 bảng này | Nằm ở đâu |
|---|---|
| 04 bảng nối mã của nơi gia công với mã mình | Phần Sản phẩm (bảng mã theo nhà cung cấp) |
| 11 lệnh phối ruột | Phần K4, cần bảng riêng |
| 27 hàng mẫu cho tặng không quản tồn | Không vào sổ kho |
| 34 hai cách xem tồn của Sản xuất và Kinh doanh | Là bộ lọc của báo cáo, không cần bảng |
| 35 sổ thuế song song | Để sau (mục 14) |
| 43 phí lưu kho nơi gia công tính | Phần tiền |
| 49 trang tổng quan | Phần màn hình |
| 50 báo cáo nguyên liệu, ruột | Phần K4 |

### 3.2 Quan hệ giữa các bảng


```
tab_warehouse ──< tab_stock_doc >── tab_stock_reason
                      │  └── reverses_doc_id (phiếu hủy)
                      └──< tab_stock_doc_line >── tab_product, tab_product_brand, tab_stock_lot
                                  │
                                  └──< tab_stock_ledger  (một dòng phiếu sinh 1 dòng sổ; dòng của phiếu chuyển sinh 2)
                                              │ cộng dồn theo dòng tồn
                                              ▼
                                     tab_stock_balance  (CHECK qty >= 0)

tab_stock_reservation  ── giữ cho dòng đơn; không làm đổi tồn
tab_stock_recon ──< tab_stock_recon_line ── phiếu điều chỉnh trỏ ngược về đối chiếu (chứng từ gốc)
```

## 4. Chi tiết từng bảng

Quy ước như phần Sản phẩm: bảng mới có năm cột chuẩn (`id`, `created_at`, `created_by`, `updated_at`, `updated_by`); cột đuôi
`_id` là khóa ngoài thật, `ON DELETE RESTRICT`, trừ vài cột trỏ được tới nhiều loại bảng (ghi rõ ở từng cột); số lượng `DECIMAL(18,3)` theo **đơn vị tồn của mã**;
đơn giá `DECIMAL(18,4)`; tiền `DECIMAL(18,2)`; trạng thái, loại là `SMALLINT` + `IntEnum`; bảng mới chép thêm `product_code`.
Bài kiểm chạy SQLite không bật khóa ngoài, nên mọi luật *không xóa được thứ đang dùng* do service kiểm.

### 4.1 `tab_warehouse` (đã có, thêm 8 cột)

Cột đang có: `code` (25, unique), `name` (255), `address`, `is_active`. Mã kho cũ **giữ nguyên**, không đổi.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_type | SMALLINT, mặc định 0 | `WarehouseType`: kho công ty, kho tại nơi gia công, kho thương mại, kho trung chuyển |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân quản kho. Để trống với kho của nơi gia công |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công (hoặc nhà cung cấp) đang giữ kho này. Một nơi gia công có nhiều kho được |
| parent_id | BIGINT NULL, khóa ngoài tới chính bảng này | **Kho tổng** chứa kho này. `NULL` là không thuộc kho tổng nào |
| is_group | BOOL, mặc định không | Đây là **kho tổng**: chỉ để gom các kho con và xem số gộp, **không lập phiếu thẳng vào** |
| uses_stock_ledger | BOOL, mặc định không | Kho đi theo **sổ mới**. Chỉ kho bật cờ mới chọn được trên phiếu kho |
| misa_code | VARCHAR(50) | Mã kho bên phần mềm kế toán, để đối chiếu |
| note | VARCHAR(500) | |

**Các loại kho và việc của từng loại:**

| Loại kho | Là gì | Hàng vào bằng cách nào | Hàng ra bằng cách nào | Ai theo dõi | Ví dụ trong danh mục của phòng |
|---|---|---|---|---|---|
| Kho công ty | Kho của chính công ty, có người của mình giữ. Phòng đang chia theo loại hàng | Mua về; chuyển từ kho khác về; nhập thành phẩm | Chuyển sang nơi gia công; xuất bán; xuất hủy | Thủ kho, Điều phối | Bốn kho của nhà máy DEGO Cần Thơ: vật tư bao bì, nguyên liệu, bán thành phẩm, thành phẩm |
| Kho tại nơi gia công | Hàng **của mình** đang gửi ở nhà máy gia công. Mỗi nơi gia công một kho | Nhà cung cấp giao thẳng tới; chuyển từ kho công ty sang; thành phẩm làm xong chưa lấy về | Xuất cho sản xuất theo đơn; chuyển về kho mình; hao hụt | Điều phối; cuối tháng đối chiếu với số nơi gia công báo | Kho Hà Long, kho Basel, kho An Nông |
| Kho thương mại | Kho thành phẩm để bán | Thành phẩm chuyển từ nơi gia công về | Xuất bán; chuyển trả về để xử lý | Kho của bên bán hàng | Kho chính Dr.Xanh |
| Kho trung chuyển | Không có thật. Ghi hàng đã là của mình nhưng chưa tới nơi | Phiếu chuyển từ kho giao | Phiếu chuyển tới kho nhận | Điều phối | Hàng đi đường, hàng ở cảng |
| **Kho tổng** | Không chứa hàng trực tiếp. Là một cái tên để **gom nhiều kho con** và xem số cộng lại | Không lập phiếu vào kho tổng | Không lập phiếu ra | Người xem báo cáo | *Nhà máy DEGO Cần Thơ* gom bốn kho con; *Tất cả kho tại nơi gia công* gom các kho gia công |

- **Kho tổng dùng để xem sổ tổng** (chủ dự án chốt 10/12/2026): hàng chuyển qua lại giữa các kho con thì **số tổng không được
  đổi**. Một phiếu chuyển luôn ghi hai dòng sổ bằng nhau, một ra một vào, nên tổng của kho tổng tự giữ nguyên. Hàng đã gửi mà bên
  kia chưa nhận nằm ở kho trung chuyển; kho trung chuyển cũng đặt dưới kho tổng, nên hàng đang đi đường vẫn nằm trong số tổng
  và hiện thành một dòng riêng để biết còn bao nhiêu chưa tới nơi. Số tổng mà đổi sau một phiếu chuyển là lỗi phần mềm; có bài
  kiểm canh việc này.
- **Kho tổng** là kho bật cờ `is_group`; kho con trỏ về nó bằng `parent_id`. Xếp được nhiều tầng (kho tổng trong kho tổng).
  Phiếu chỉ lập ở kho con. Mọi báo cáo tồn chọn một kho tổng thì cộng tồn của các kho con bên dưới. Phòng trả lời ở vòng phỏng
  vấn 1 là hiện **không có một kho tổng vật lý**; vì vậy kho tổng ở đây là cách gom để xem, không phải một nơi chứa hàng. Nếu
  sau này có kho tổng thật (hàng về một nơi rồi mới chia đi) thì khai nó là một *kho công ty* bình thường.
- **Hàng lỗi không cần kho riêng**: lỗi là *tình trạng hàng* trong cùng kho (mục 4.5). Kho lỗi đang có trong danh mục của phòng
  vẫn khai được như một kho thường nếu phòng muốn tách chỗ để; hai cách cùng chạy.
- **Hàng đang trên đường, hàng ở cảng**: khai kho loại *kho trung chuyển*. Chuyển kho cần theo dõi *đã gửi, chưa nhận* thì lập hai phiếu
  chuyển: kho giao sang kho *hàng đi đường*, rồi kho *hàng đi đường* sang kho nhận. Số gửi và số nhận lệch nhau thì phần
  lệch nằm lại ở kho đi đường cho tới khi xử lý. Không cần cột trạng thái vận chuyển.
- Phạm vi dữ liệu của kho **giữ là mở cho mọi người** như hiện nay: kho của nơi gia công không có công ty nên không lọc theo
  công ty được.

### 4.2 `tab_stock_reason` (mới): loại nhập xuất

Là cột *Phân loại* trên các sheet nhập, xuất. Phòng tự thêm loại nhập xuất được. **Loại nhập xuất không quyết định tồn tăng hay giảm**; chiều
tăng giảm do loại phiếu quyết định (mục 6). Loại nhập xuất chỉ mang nhãn và các cờ cho báo cáo, nên thêm hay sửa loại nhập xuất không làm sai sổ.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(25), unique | `NHAP_MUA`, `XUAT_SX`, `CHUYEN_KHO` |
| name | VARCHAR(100), unique | Tên hiện trên màn và trên phiếu in |
| doc_type | SMALLINT | Loại này dùng cho loại phiếu nào (`StockDocType`) |
| report_group | SMALLINT | `StockReportGroup`: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh. Cột của báo cáo xuất nhập tồn |
| is_loss | BOOL | Tính vào **hao hụt** (đổ bỏ, hao hụt, xuất hủy, thiếu hụt khi đối chiếu) |
| is_zero_cost | BOOL | Phiếu nhập theo loại nhập xuất này mang **giá 0** (chiết khấu bằng hàng, hàng mẫu, cho tặng) |
| needs_source | BOOL | Bắt buộc có chứng từ gốc mới xác nhận được |
| is_system | BOOL | Loại hệ thống dùng (không cho ngưng, không cho đổi loại phiếu) |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |

Bộ loại nhập xuất ban đầu (nạp sẵn, lấy từ danh mục loại giao dịch của các sổ đang dùng):

| Loại phiếu | Loại nhập xuất |
|---|---|
| Nhập | Nhập tồn ban đầu · Nhập mua · Nhập sau phối · Nhập thành phẩm · Nhập thành phẩm cấn trừ · Nhập thành phẩm chiết khấu bằng hàng (giá 0) · Nhập mẫu (giá 0) · Nhập ruột thu hồi từ hàng lỗi (phòng gọi là *đổ thu*) · Nhập dư sau sản xuất · Nhập cho tặng (giá 0) · Nhập hàng đổi · Nhập khác |
| Xuất | Xuất sản xuất theo đơn · Xuất nguyên liệu đi phối · Xuất bán nội bộ · Xuất bán cho nơi gia công · Xuất cho tặng · Xuất mẫu thử · Xuất đưa vào chi phí · Xuất hao hụt, đổ bỏ (hao hụt) · Xuất hủy (hao hụt) · Xuất xử lý hàng lỗi (đem đi xử lý lại, hoặc mở ra thu hồi ruột) · Xuất trả nhà cung cấp · Xuất khác |
| Chuyển | Chuyển kho · Chuyển thương hiệu · Kiểm đạt (chờ kiểm sang thường) · Phát hiện lỗi (sang lỗi) · Xử lý xong (lỗi về thường) · Chuyển sang thu hồi · Đổi lô, gộp lô |
| Điều chỉnh | Điều chỉnh theo kiểm kê · Điều chỉnh theo đối chiếu · Thiếu hụt khi đối chiếu (hao hụt) · Điều chỉnh giá trị · Điều chỉnh khác |

### 4.3 `tab_stock_lot` (mới): lô

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| lot_no | VARCHAR(50) | Số lô như ghi trên chứng từ |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi làm ra lô |
| mfg_date | DATE NULL | Ngày sản xuất |
| exp_date | DATE NULL | Hạn dùng. Để trống mà mã có `shelf_life_days` thì hệ thống điền *ngày sản xuất + số ngày* |
| cas_no | VARCHAR(50) | Số CAS của nguyên liệu |
| lab_note | VARCHAR(255) | Kết quả kiểm, hàm lượng thực tế (chữ) |
| is_usable | BOOL, mặc định có | Lô không đạt thì tắt; chỉ là cờ để lọc, **tình trạng hàng** mới quyết định dùng được hay không |
| note | VARCHAR(255) | |
| supplier_key | BIGINT, cột sinh | `COALESCE(supplier_id, 0)` |

Unique `(product_id, lot_no, supplier_key)`: hai nơi gia công trùng số lô cho cùng một mã vẫn là hai lô.

| Luật | Nội dung |
|---|---|
| Mã bật `track_lot` | Dòng **làm tăng tồn** (nhập, bên nhận của phiếu chuyển, điều chỉnh tăng) phải có lô. Dòng làm giảm tồn không bắt buộc, để phần tồn không lô có từ trước khi bật cờ vẫn xuất, chuyển được |
| Vật tư bao bì | Không theo lô: dòng phiếu để trống lô |
| Giá theo lô | Lô nằm trong dòng tồn nên giá bình quân tự tách theo từng lô |
| Phiếu xuất sinh từ đơn | Hệ thống **không tự chọn lô**; người phụ trách chọn, màn gợi ý lô hết hạn trước |

### 4.4 `tab_stock_doc` (mới): đầu phiếu kho

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(30), unique | Số phiếu, sinh **lúc tạo**: `PN`, `PX`, `PC`, `PD` + năm tháng của ngày tạo + năm chữ số chạy (`PN2612-00031`). Dùng bộ sinh số riêng (hàm sinh mã chung chỉ có ba chữ số); trùng thì thử lại |
| doc_type | SMALLINT | `StockDocType`: 1 nhập · 2 xuất · 3 chuyển · 4 điều chỉnh |
| reason_id | BIGINT NULL, khóa ngoài | Loại nhập xuất; phải cùng `doc_type`. Nháp để trống được, xác nhận thì bắt buộc |
| status | SMALLINT, mặc định 1 | `StockDocStatus`: 1 nháp · 2 đã xác nhận · 3 đã hủy |
| doc_date | DATE | **Ngày của phiếu**: ngày hàng thật sự vào, ra. Tồn theo ngày và chốt sổ tháng tính theo cột này |
| posted_at, posted_by | DATETIME NULL, BIGINT NULL | Lúc xác nhận và người xác nhận |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân đứng tên chứng từ. **Bắt buộc khi xác nhận.** Hai công ty thì tách hai phiếu |
| warehouse_id | BIGINT, khóa ngoài | Kho nhập (phiếu nhập), kho xuất (phiếu xuất, chuyển), kho điều chỉnh |
| to_warehouse_id | BIGINT NULL, khóa ngoài | Kho nhận của phiếu chuyển. Bắt buộc với phiếu chuyển; **bằng `warehouse_id`** khi chỉ đổi thương hiệu, tình trạng, lô trong cùng kho |
| partner_id | BIGINT NULL, khóa ngoài | Nhà cung cấp giao hàng, hoặc nơi gia công liên quan |
| source_type | SMALLINT, mặc định 0 | Chứng từ gốc là gì (`StockSourceType`) |
| source_id | BIGINT, mặc định 0 | id của chứng từ gốc (id đơn mua hàng, id yêu cầu sản xuất, id đối chiếu...). Trỏ được tới nhiều loại chứng từ nên không đặt khóa ngoài |
| source_code | VARCHAR(50) | Số của chứng từ gốc, chép để đọc. **Vẫn đọc được khi chứng từ gốc bị xóa** |
| reverses_doc_id | BIGINT NULL, khóa ngoài, unique | **Phiếu này hủy phiếu nào.** Unique: một phiếu chỉ bị hủy một lần |
| invoice_no | VARCHAR(255) | Số hóa đơn; nhiều số thì cách nhau dấu phẩy |
| ext_order_code | VARCHAR(50) | Mã đơn bên phần mềm kế toán |
| sales_order_code | VARCHAR(50) | Mã đơn đặt hàng của Kinh doanh (khi có) |
| cost_note | VARCHAR(255) | Khoản mục chi phí và bên chịu, dùng cho phiếu *xuất đưa vào chi phí* |
| extra_cost | DECIMAL(18,2), mặc định 0 | **Chi phí kèm lần nhập**, chưa VAT: vận chuyển, bốc xếp, phí khác của cả phiếu nhập |
| extra_cost_in_stock | BOOL, mặc định có | Có **cộng chi phí đó vào giá vốn** của hàng nhập hay không |
| extra_cost_note | VARCHAR(255) | Chi phí gì, trả cho ai |
| driver_name, vehicle_no | VARCHAR(100), VARCHAR(30) | Tài xế, số xe (in trên phiếu) |
| requested_by | BIGINT NULL | Nhân sự yêu cầu (id nhân sự) |
| note | VARCHAR(500) | |
| print_note | VARCHAR(500) | Ghi chú in trên phiếu gửi nơi gia công |

- Hàng đi **giữa hai công ty** không dùng phiếu chuyển: là một phiếu *xuất bán nội bộ* ở công ty giao và một phiếu *nhập mua* ở
  công ty nhận.
- Ảnh phiếu có chữ ký, ảnh chứng từ của nơi gia công: lưu ở bảng tệp đính kèm chung, loại đối tượng `stock_doc` (mục 10).
- **Vòng đời:** nháp sửa và xóa được; đã xác nhận thì khóa mọi cột trừ `note`, `print_note`, `invoice_no`, `ext_order_code`,
  `sales_order_code`, `cost_note`, `driver_name`, `vehicle_no`; hủy phiếu đã xác nhận là lập phiếu hủy (mục 6.4), phiếu gốc
  chuyển *đã hủy*.

### 4.5 `tab_stock_doc_line` (mới): dòng phiếu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng |
| product_id | BIGINT, khóa ngoài | Mã phải có quản tồn (`is_stock_item`) |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | **Thương hiệu sở hữu tồn.** `NULL` là dùng chung. Khác thương hiệu ghi trên mã |
| condition | SMALLINT, mặc định 1 | Tình trạng hàng (`StockCondition`): 1 thường · 2 lỗi · 3 thu hồi · 4 chờ kiểm |
| lot_id | BIGINT NULL, khóa ngoài | Lô. `NULL` là không lô |
| owner_type | SMALLINT, mặc định 1 | Chủ hàng (`StockOwner`): 1 của mình · 2 của khách · 3 của nơi gia công |
| owner_id | BIGINT, mặc định 0 | Chủ hàng cụ thể: id nơi gia công khi `owner_type = 3`; id khách khi có danh mục khách hàng; 0 khi là của mình hoặc chưa ghi. Không đặt khóa ngoài (trỏ được tới nhiều loại bảng) |
| to_brand_id | BIGINT NULL, khóa ngoài | Chỉ phiếu chuyển: thương hiệu **bên nhận** |
| to_condition | SMALLINT NULL | Chỉ phiếu chuyển: tình trạng bên nhận |
| to_lot_id | BIGINT NULL, khóa ngoài | Chỉ phiếu chuyển: lô bên nhận |
| qty | DECIMAL(18,3) | Số lượng theo đơn vị tồn. Luôn dương, **trừ phiếu điều chỉnh**: dương là tăng, âm là giảm, 0 là chỉ đổi giá trị |
| unit_id | BIGINT, khóa ngoài | Đơn vị tồn của mã lúc lập phiếu |
| pack_qty, pack_size | DECIMAL(18,3) NULL, INT NULL | Số thùng và quy cách thùng ghi trên phiếu. **Chỉ để in**, không tham gia tính tồn |
| unit_cost | DECIMAL(18,4) NULL | Đơn giá vốn **chưa VAT**. Phiếu nhập: người lập nhập (hoặc lấy từ đơn mua hàng). Phiếu xuất, chuyển: hệ thống điền lúc xác nhận |
| amount | DECIMAL(18,2) NULL | Thành tiền theo giá vốn. Hệ thống tính lúc xác nhận; riêng dòng *điều chỉnh giá trị* thì người lập nhập |
| sale_price | DECIMAL(18,4) NULL | Đơn giá **bán** ghi trên phiếu xuất bán nội bộ, xuất bán cho nơi gia công. Chỉ để in và đối chiếu, không vào giá vốn |
| source_line_id | BIGINT, mặc định 0 | id dòng của chứng từ gốc: **id lần giao** của đơn mua hàng, id dòng đơn, id đợt giao thành phẩm. Không đặt khóa ngoài (trỏ được tới nhiều loại bảng) |
| reservation_id | BIGINT NULL, khóa ngoài | Dòng xuất này trừ vào phần giữ nào (phần K2) |
| note | VARCHAR(255) | |

- **Thương hiệu của hàng lấy từ đâu:** người lập phiếu nhập chọn trên từng dòng, đúng như cột *Tên thương hiệu* phòng đang gõ
  trên sheet nhập kho. Mã có thương hiệu riêng (nhãn, hộp in theo thương hiệu) thì hệ thống điền sẵn thương hiệu của mã. Vật tư
  dùng chung (vỏ chai, nắp) thì chọn thương hiệu được mua cho, hoặc để *dùng chung*. Các phiếu sau (xuất, chuyển) lấy hàng của
  thương hiệu nào thì trừ đúng dòng tồn của thương hiệu đó.
- Ba cột `to_*` của phiếu chuyển **luôn ghi giá trị đích thật**, kể cả khi bằng bên nguồn (màn điền sẵn bằng bên nguồn).
  `to_brand_id` trống nghĩa là chuyển **về dùng chung**; `to_lot_id` trống nghĩa là **về không lô**. Phiếu loại khác không dùng
  ba cột này.
- Một dòng của phiếu chuyển phải đổi ít nhất một trong bốn thứ: kho, thương hiệu, tình trạng, lô. Chủ hàng không đổi qua chuyển:
  hàng của khách thành của mình là xuất ở chủ cũ rồi nhập có giá ở chủ mới.
- *Nhập tạm chờ kiểm* là dòng nhập có tình trạng **chờ kiểm**; kiểm xong lập phiếu chuyển loại *Kiểm đạt* (sang thường)
  hoặc *Phát hiện lỗi* (sang lỗi). Dòng cũ không bị sửa.
- Mượn hàng giữa hai thương hiệu là phiếu chuyển loại *Chuyển thương hiệu*; trả lại là một phiếu ngược chiều.
- Dòng V, màu của bán thành phẩm là **tính chất của mã** (phần Sản phẩm), không ghi trên dòng phiếu.

### 4.6 `tab_stock_ledger` (mới): sổ kho

Mỗi lần tồn của một dòng tồn đổi là **một dòng**, không bao giờ sửa, không bao giờ xóa (không có đường API sửa, xóa).

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài | Phiếu sinh ra dòng này |
| doc_line_id | BIGINT, khóa ngoài | Dòng phiếu sinh ra dòng này |
| doc_type, reason_id | SMALLINT, BIGINT | Chép từ phiếu, để báo cáo không phải nối |
| doc_date | DATE | Chép từ phiếu |
| posted_at | DATETIME | Lúc xác nhận. **Thứ tự tính giá bình quân theo cột này và `id`** |
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id, lot_id | BIGINT NULL, khóa ngoài | |
| condition, owner_type | SMALLINT | |
| owner_id | BIGINT | |
| qty | DECIMAL(18,3) | **Có dấu**: dương là vào, âm là ra, 0 với dòng chỉ đổi giá trị |
| unit_cost | DECIMAL(18,4) | Giá của dòng này (để hiện; số đúng là `amount`) |
| amount | DECIMAL(18,2) | **Có dấu.** Là **số tiền thật** đã cộng vào hay trừ khỏi giá trị tồn, không phải `qty × unit_cost` tính lại. Cùng dấu với `qty`, trừ dòng chỉ đổi giá trị |
| is_transfer_leg | BOOL | Dòng là một nửa của phiếu chuyển |
| is_reversal | BOOL | Dòng thuộc phiếu hủy |

Một dòng phiếu nhập, xuất, điều chỉnh sinh **một** dòng sổ. Một dòng phiếu chuyển sinh **hai** dòng sổ: một dòng ra ở dòng tồn nguồn, một dòng vào ở dòng tồn đích, cùng số lượng, cùng số tiền.

### 4.7 `tab_stock_balance` (mới): tồn hiện tại

Mỗi dòng của bảng này là một **dòng tồn**. Dòng được tạo lần đầu khi có phát sinh và **giữ lại** cả khi tồn về 0.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id, lot_id | BIGINT NULL, khóa ngoài | |
| condition, owner_type | SMALLINT | |
| owner_id | BIGINT, mặc định 0 | |
| qty | DECIMAL(18,3) | Tồn hiện tại. **`CHECK (qty >= 0)`** |
| value | DECIMAL(18,2) | Giá trị tồn. `CHECK (value >= 0)` |
| avg_cost | DECIMAL(18,4) | `value ÷ qty` làm tròn, **chỉ để hiện**; phép tính dùng `value ÷ qty` chưa làm tròn. Khi `qty = 0` giữ giá của lần cuối |
| last_in_date, last_out_date | DATE NULL | Ngày lớn nhất của phiếu **nhập** và phiếu **xuất** đã ghi (không tính chuyển cùng kho, điều chỉnh, phiếu hủy) |
| brand_key | BIGINT, cột sinh | `COALESCE(brand_id, 0)` |
| lot_key | BIGINT, cột sinh | `COALESCE(lot_id, 0)` |

Unique `(company_id, warehouse_id, product_id, brand_key, condition, lot_key, owner_type, owner_id)`. Hai cột sinh có mặt vì
MySQL không chặn trùng khi khóa có `NULL` (cùng cách với bảng định mức của phần Sản phẩm, đã chạy thử trên MySQL 8 và SQLite).

Bảng này **dựng lại được từ sổ kho** bất kỳ lúc nào: cộng `qty` và `amount` theo dòng tồn. Có một script kiểm định kỳ so bảng tồn
với tổng của sổ; lệch là lỗi phần mềm.

Hàng của khách và của nơi gia công (`owner_type` 2, 3): theo dõi **số lượng**, giá và giá trị luôn bằng 0, không vào giá trị tồn
và không tính vào *tồn có thể sản xuất* của đơn không phải của chủ hàng đó.

### 4.8 `tab_stock_period` (mới): chốt sổ tháng

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| period | CHAR(6) | Tháng, dạng năm tháng `202612` |
| status | SMALLINT | `StockPeriodStatus`: 1 đang mở · 2 đã chốt |
| closed_at, closed_by | DATETIME NULL, BIGINT NULL | |
| reopened_at, reopened_by | DATETIME NULL, BIGINT NULL | |
| note | VARCHAR(255) | Vì sao mở lại |

Unique `(warehouse_id, period)`. **Chưa có dòng là tháng đang mở.**

| Luật | Nội dung |
|---|---|
| Theo từng kho | Muốn chốt cả tháng cho mọi kho thì chốt mọi kho trong một lần bấm |
| **Lần lượt** | Chốt tháng T của một kho chỉ được khi tháng T−1 của kho đó đã chốt (hoặc kho chưa có dòng sổ nào trước tháng T). Mở lại tháng T chỉ được khi tháng T+1 đang mở |
| Tác dụng | Phiếu có ngày rơi vào tháng đã chốt của kho xuất hoặc kho nhận thì không xác nhận được; phiếu điều chỉnh cho tháng đã chốt ghi vào tháng đang mở |
| Nhật ký | Mỗi lần chốt, mở lại đều ghi nhật ký hành động |

### 4.9 `tab_stock_level` (mới): mức tối thiểu và lượng đặt tối thiểu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu. `NULL` là mức chung cho mọi thương hiệu của mã ở kho đó |
| min_qty | DECIMAL(18,3) | Mức tồn tối thiểu |
| moq | DECIMAL(18,3) | Lượng đặt tối thiểu mỗi lần |
| supplier_id | BIGINT NULL, khóa ngoài | Nhà cung cấp phụ trách |
| note | VARCHAR(255) | |
| brand_key | BIGINT, cột sinh | `COALESCE(brand_id, 0)` |

Unique `(warehouse_id, product_id, brand_key)`. Sheet THÔNG TIN đang khai theo *mã + kho* kèm tên thương hiệu; cả hai cách khai
đều ghi được. Có dòng theo thương hiệu thì dùng dòng đó, không có thì dùng dòng chung.

### 4.10 `tab_stock_reservation` (mới, phần K2): giữ hàng cho đơn

Giữ hàng **không làm đổi tồn**; nó chỉ làm giảm *tồn có thể sản xuất*. Là cột *xuất tạm*, *đơn chờ xuất* trên các sổ đang dùng.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type, source_id, source_line_id | SMALLINT, BIGINT, BIGINT | Giữ cho dòng nào của đơn nào |
| source_code | VARCHAR(50) | Số đơn, chép để đọc |
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu **sở hữu tồn** sẽ xuất, tức thương hiệu của đơn |
| owner_type, owner_id | SMALLINT, BIGINT | Mặc định của mình |
| qty_reserved | DECIMAL(18,3) | Lượng cần của cả dòng đơn |
| qty_issued | DECIMAL(18,3), mặc định 0 | Lượng đã xuất thật, cộng dồn từ các dòng phiếu xuất trỏ về đây |
| status | SMALLINT | `ReservationStatus`: 1 đang giữ · 2 đã đóng · 3 đã hủy |
| is_paused | BOOL | Đơn tạm ngưng: vẫn giữ hàng, báo cáo đánh dấu riêng |
| note | VARCHAR(255) | |

Unique `(source_type, source_id, source_line_id, product_id)`: duyệt lại một đơn không sinh dòng giữ thứ hai.

| Luật | Nội dung |
|---|---|
| Còn giữ | `lớn hơn(0, qty_reserved − qty_issued)` của các dòng *đang giữ*. Không bao giờ âm |
| **Tồn có thể sản xuất** của *công ty, kho, mã, thương hiệu* | Tổng tồn tình trạng *thường* của mọi lô, trừ tổng *còn giữ*. Hàng *chờ kiểm*, *lỗi*, *thu hồi* không tính. Lô đã hết hạn vẫn tính nhưng hiện cảnh báo riêng |
| Giữ đúng thương hiệu | Hàng ở thương hiệu khác hoặc ở *dùng chung* muốn dùng cho đơn thì chuyển thương hiệu trước (đúng việc mượn hàng) |
| Giữ vượt tồn | **Được phép** (đơn duyệt trước khi hàng về): phần vượt hiện là *còn thiếu*. Chỉ phiếu xuất mới bị chặn bởi tồn |
| Đơn đổi số lượng | Cập nhật `qty_reserved` theo lượng mới; không cho nhỏ hơn `qty_issued` |
| Đơn hoàn tất | Dòng giữ chuyển *đã đóng*, dù xuất chưa đủ; phần dư thôi bị giữ |
| Đơn hủy | Dòng giữ chuyển *đã hủy*; phần đã xuất không hoàn |
| Phiếu xuất bị hủy | Trừ lại `qty_issued`; dòng giữ đang *đã đóng* vì xuất đủ thì quay về *đang giữ* |

### 4.11 `tab_stock_loss_policy` (mới, phần K3): hao hụt cho phép

| Cột | Kiểu | Nghĩa |
|---|---|---|
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công. `NULL` là mọi nơi |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu. `NULL` là mọi thương hiệu |
| item_group_id | BIGINT NULL, khóa ngoài | Phân loại vật tư. `NULL` là mọi phân loại |
| loss_pct | DECIMAL(5,2) NULL | % hao hụt cho phép |
| by_actual | BOOL | Tính theo thực tế, không có con số cố định |
| valid_from | DATE NULL | Áp dụng từ ngày. `NULL` là từ đầu |
| note | VARCHAR(255) | |

| Luật | Nội dung |
|---|---|
| Chọn dòng | Trong các dòng có `valid_from` không sau ngày đang xét: lấy dòng **khớp nhiều chiều nhất**; bằng nhau thì ưu tiên theo thứ tự nơi gia công, thương hiệu, phân loại; vẫn bằng thì lấy `valid_from` mới nhất. Không dòng nào khớp: 0 |
| Dùng để | Làm **mức lệch cho phép** khi đối chiếu (mục 4.12) và làm mức so sánh của báo cáo hao hụt KB10 |
| Nối vào định mức | Dòng định mức để trống hao hụt hiện tính là 0. Tới phần K3, hàm tính vật tư theo định mức nhận thêm thương hiệu của đơn và tra bảng này theo nơi làm của bản định mức, thương hiệu, phân loại của thành phần |

### 4.12 `tab_stock_recon` và `tab_stock_recon_line` (mới, phần K3): đối chiếu và kiểm kê

Một khuôn cho hai việc: đối chiếu tồn hằng tháng với nơi gia công, và kiểm kê. So ở mức **kho + mã + tình trạng** (gộp mọi
thương hiệu, lô, công ty), vì số nơi gia công gửi không tách tới mức đó.

`tab_stock_recon`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(30), unique | Số đối chiếu |
| recon_type | SMALLINT | `StockReconType`: 1 đối chiếu với nơi gia công · 2 kiểm kê |
| status | SMALLINT | `StockReconStatus`: 1 nháp · 2 đã chốt |
| warehouse_id | BIGINT, khóa ngoài | |
| partner_id | BIGINT NULL, khóa ngoài | Nơi gia công |
| period_from, as_of_date | DATE NULL, DATE | So giao dịch từ ngày, và tồn tại ngày |
| round_no | SMALLINT, mặc định 1 | Lần gửi thứ mấy của bên kia cho cùng kỳ |
| signed_date | DATE NULL | Ngày hai bên ký biên bản xác nhận tồn |
| note | VARCHAR(500) | |

`tab_stock_recon_line`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| recon_id | BIGINT, khóa ngoài, xóa theo đầu | |
| product_id | BIGINT NULL, khóa ngoài | Mã của mình. `NULL` khi mã bên kia gửi chưa đổi được |
| product_code | VARCHAR(50) | Bản chép mã |
| partner_item_code, partner_item_name | VARCHAR(100), VARCHAR(255) | Mã và tên bên nơi gia công gửi |
| partner_unit, partner_raw_qty | VARCHAR(25), DECIMAL(18,3) NULL | Đơn vị và số tồn gốc bên kia ghi |
| conversion_factor | DECIMAL(18,6), mặc định 1 | Hệ số đổi sang đơn vị tồn của mình, lấy từ cặp mã nhà cung cấp |
| condition | SMALLINT, mặc định 1 | |
| partner_qty | DECIMAL(18,3) NULL | Tồn bên kia báo đã đổi về đơn vị của mình, hoặc số đếm được |
| system_qty | DECIMAL(18,3) | Tồn theo sổ tại `as_of_date`. Tính khi lập, **tính lại khi bấm làm mới và khi chốt** |
| diff_qty | DECIMAL(18,3), cột sinh | `partner_qty − system_qty` |
| partner_in_qty, partner_out_qty | DECIMAL(18,3) NULL | Nhập, xuất trong kỳ theo bên kia |
| system_in_qty, system_out_qty | DECIMAL(18,3) NULL | Nhập, xuất trong kỳ theo sổ |
| allowed_qty | DECIMAL(18,3) NULL | Mức lệch cho phép theo chính sách hao hụt, tính cùng lúc với `system_qty` |
| result | SMALLINT | `StockReconResult`: 0 chưa xét · 1 khớp · 2 lệch trong mức lệch cho phép · 3 lệch phải xử lý · 4 đã xử lý |
| cause, resolution | VARCHAR(255) | Nguyên nhân, hướng xử lý |

| Luật | Nội dung |
|---|---|
| Chốt | Tính lại `system_qty`; số đổi so với lúc lập thì báo để người chốt xem lại trước khi chốt. Chốt xong các dòng khóa |
| Điều chỉnh sổ | Chốt **không tự sinh phiếu**. Từ một dòng lệch bấm *Lập phiếu điều chỉnh*: hệ thống mở phiếu điều chỉnh **nháp**, chứng từ gốc là đối chiếu này, `doc_date` là `as_of_date`, có sẵn các dòng tồn của mã đó (từng công ty, thương hiệu, lô) kèm tồn hiện có để người lập **chia chênh lệch vào đúng dòng tồn**. Một đối chiếu có nhiều phiếu điều chỉnh được (mỗi công ty một phiếu) |
| Mở lại | Đối chiếu đã chốt mở lại được khi tháng đó của kho còn mở; phiếu điều chỉnh đã xác nhận không tự mất, muốn bỏ thì hủy |
| Chốt sổ tháng | Đối chiếu đã chốt là căn cứ để chốt sổ tháng của kho đó; hệ thống không tự khóa |

## 5. Bộ mã

| Bộ mã | Giá trị |
|---|---|
| `WarehouseType` | 0 chưa phân loại · 1 kho công ty · 2 kho tại nơi gia công · 3 kho thương mại · 4 kho trung chuyển (không có thật, dùng để ghi hàng đang đi đường, ở cảng). Kho tổng không phải một loại riêng: là cờ `is_group` |
| `StockDocType` | 1 nhập · 2 xuất · 3 chuyển · 4 điều chỉnh |
| `StockDocStatus` | 1 nháp · 2 đã xác nhận · 3 đã hủy |
| `StockCondition` (khai ở phần Sản phẩm, thêm số 4) | 1 thường (dùng được) · 2 lỗi · 3 thu hồi (ruột lấy lại từ hàng lỗi, chờ kiểm lại; phòng gọi là *đổ thu*) · 4 chờ kiểm (hàng mới về chưa kiểm). Cặp mã nhà cung cấp của phần Sản phẩm chỉ dùng 1, 2, 3 |
| `StockOwner` | 1 của mình · 2 của khách · 3 của nơi gia công |
| `StockSourceType` | 0 không có · 1 đơn mua hàng (dòng trỏ lần giao) · 2 yêu cầu sản xuất · 3 đợt giao thành phẩm của đơn · 4 lệnh phối · 5 sự cố · 6 đối chiếu, kiểm kê · 7 phiếu kho khác |
| `StockReportGroup` | 1 đầu kỳ · 2 nhập · 3 xuất · 4 chuyển kho · 5 điều chỉnh |
| `StockPeriodStatus` | 1 đang mở · 2 đã chốt |
| `ReservationStatus` | 1 đang giữ · 2 đã đóng · 3 đã hủy |
| `StockReconType` | 1 đối chiếu với nơi gia công · 2 kiểm kê |
| `StockReconStatus` | 1 nháp · 2 đã chốt |
| `StockReconResult` | 0 chưa xét · 1 khớp · 2 lệch trong mức lệch cho phép · 3 lệch phải xử lý · 4 đã xử lý |

Ba nhóm tồn trên các sổ đang dùng ứng với: *thực tế* = tình trạng thường; *lỗi* = tình trạng lỗi và thu hồi; *tạm* tách làm hai
thứ khác nhau: **nhập tạm** = tình trạng chờ kiểm, **xuất tạm** (đang giữ) = bảng giữ hàng.

## 6. Quy tắc xác nhận phiếu (một hàm, mọi nơi cùng gọi)

Mọi đường làm tồn đổi (bấm *Xác nhận* trên màn, phiếu sinh từ đơn, phiếu điều chỉnh từ đối chiếu, phiếu hủy, script nạp đầu kỳ)
đều gọi **một hàm** `post_stock_doc`. Không nơi nào khác được ghi vào sổ kho và bảng tồn.

### 6.1 Các bước, trong một giao dịch

Thứ tự dưới đây là bắt buộc: trên MySQL, lệnh đọc thường trong một giao dịch nhìn theo ảnh chụp lấy lúc **lệnh đọc thường đầu
tiên**; nếu đọc trước rồi mới khóa thì không thấy phiếu vừa ghi xong của người khác.

| Bước | Việc |
|---|---|
| 1 | **Giành phiếu**: `UPDATE tab_stock_doc SET status = 2 ... WHERE id = ? AND status = 1`, kiểm đúng một dòng đổi. Hai người bấm xác nhận cùng một phiếu thì người sau dừng ở đây |
| 2 | Liệt kê mọi dòng tồn mà phiếu đụng tới (dòng của phiếu chuyển đụng hai dòng tồn), **xếp theo một thứ tự cố định**. Dòng tồn nào chưa có thì chèn mới với số 0 trong một điểm lưu tạm; đụng khóa duy nhất thì bỏ qua (theo khuôn đang dùng ở sổ cũ). Rồi khóa các dòng tồn bằng lệnh đọc có khóa. Chưa có lệnh đọc thường nào trước bước này |
| 3 | Kiểm phiếu theo mục 7 (lúc này mới đọc). Sai thì hủy cả giao dịch |
| 4 | Với từng dòng phiếu theo `line_no`: tính số lượng và tiền theo mục 6.2 **bằng số thập phân trong mã Python** (không viết phép cộng trừ bằng SQL, vì SQLite của bộ kiểm lưu số thực), kiểm tồn không âm, thêm dòng sổ, gán số mới cho dòng tồn |
| 5 | Kiểm **tồn theo ngày**: với mỗi dòng tồn bị giảm, cộng dồn sổ theo ngày của phiếu từ `doc_date` tới ngày lớn nhất có dòng sổ; **số dư nhỏ nhất** trong khoảng đó không được âm. Chặn việc ghi lùi một phiếu xuất làm tồn âm ở các ngày giữa |
| 6 | Dòng xuất có `reservation_id`: cộng `qty_issued` của dòng giữ; đủ thì chuyển *đã đóng* |
| 7 | Ghi `posted_at`, `posted_by`; ghi nhật ký |

Ràng buộc `CHECK` trên bảng tồn là **lưới cuối**: service đã kiểm ở bước 4 và trả câu báo nêu rõ mã, kho, thương hiệu, tồn hiện
có, lượng cần. Nếu ràng buộc vẫn nổ thì bắt **cả hai loại lỗi** (MySQL và SQLite báo hai loại khác nhau) và trả cùng câu báo.

### 6.2 Số tiền của từng dòng sổ

Mỗi dòng sổ hoặc làm một dòng tồn **tăng** (gọi là *dòng nhập*), hoặc làm nó **giảm** (*dòng xuất*). Phiếu điều
chuyển có cả hai: giảm ở bên giao, tăng ở bên nhận.

| Trường hợp | Số tiền `amount` của dòng sổ |
|---|---|
| **Dòng nhập** của phiếu nhập | `qty × unit_cost` người lập nhập, **cộng phần chi phí kèm lần nhập được chia cho dòng đó** khi phiếu bật cộng vào giá vốn. Chia theo tỷ lệ giá trị của từng dòng; dòng cuối nhận phần lẻ do làm tròn. Loại nhập xuất có cờ giá 0 thì 0; hàng không phải của mình thì 0 |
| **Dòng xuất, mọi loại phiếu** (xuất, bên giao của phiếu chuyển, điều chỉnh giảm, phiếu hủy của một phiếu nhập) | `làm tròn(qty × giá trị hiện có ÷ tồn hiện có, 2)`, **không vượt giá trị hiện có**. Phần này **đưa tồn về 0** thì lấy **toàn bộ** giá trị hiện có, để không sót và không âm số lẻ |
| Bên nhận của phiếu chuyển | Đúng bằng số tiền của bên giao. Hàng chuyển đi **giữ nguyên giá trị** |
| Điều chỉnh tăng | `qty × unit_cost` nếu có nhập giá; trống thì theo giá bình quân hiện có của dòng tồn; dòng tồn chưa từng có hàng thì 0 kèm cảnh báo |
| Điều chỉnh chỉ đổi giá trị (`qty = 0`) | `amount` người lập nhập, dương hoặc âm. Chỉ được khi dòng tồn **đang có hàng**, là hàng của mình, và giá trị sau điều chỉnh không âm |
| **Dòng nhập của phiếu hủy** (hủy một phiếu xuất, hủy bên giao của phiếu chuyển) | Đúng số tiền của dòng sổ gốc |

- `unit_cost` của dòng sổ = `amount ÷ qty`, làm tròn 4 số lẻ, để hiện.
- Giá bình quân được **tính lại sau mỗi lần xác nhận, theo thứ tự xác nhận**, không theo ngày của phiếu. Ghi lùi ngày một phiếu **không** tính lại giá
  của các phiếu đã ghi sau nó. Hệ quả: giá trị tồn **hiện tại** luôn đúng; giá trị đầu kỳ, cuối kỳ của báo cáo theo ngày
  (KB03) có thể lệch khi một phiếu được ghi lùi vượt qua một lần nhập khác giá. Hạn chế bằng chốt sổ tháng hằng tháng và cảnh báo
  khi ghi lùi (luật 19).
- Giá nhập **thành phẩm** và **bán thành phẩm sau phối**: do phần giá vốn của đơn cấp khi phần đó có; trước đó người lập nhập
  tay, để trống thì nhập giá 0 kèm cảnh báo và bổ sung sau bằng phiếu *điều chỉnh giá trị*.
- Tiền làm tròn 2 số lẻ, số lượng 3 số lẻ. Đơn vị có `must_be_whole` thì số lượng trên dòng phải là số nguyên.

### 6.3 Ví dụ kiểm (dùng làm số mong đợi của bài kiểm)

Kho tại nơi gia công Hà Long, thương hiệu IDA, mã `CHT9001` (giả), tình trạng thường, không lô.

| # | Phiếu | Số lượng | Số tiền của dòng sổ | Tồn sau | Giá trị sau | Bình quân sau |
|---|---|---|---|---|---|---|
| 1 | Nhập mua, giá 2.000 | +1.000 | +2.000.000 | 1.000 | 2.000.000 | 2.000 |
| 2 | Nhập mua, giá 2.300 | +500 | +1.150.000 | 1.500 | 3.150.000 | 2.100 |
| 3 | Xuất sản xuất theo đơn | −802 | −1.684.200 | 698 | 1.465.800 | 2.100 |
| 4 | Chuyển *Phát hiện lỗi* 10 cái | −10 (thường) | −21.000 | 688 | 1.444.800 | 2.100 |
| | | +10 (lỗi) | +21.000 | lỗi: 10 | lỗi: 21.000 | 2.100 |
| 5 | Nhập mua, giá 2.500 | +312 | +780.000 | 1.000 | 2.224.800 | 2.224,8 |
| 6 | Phiếu hủy của phiếu 3 (dòng nhập, giữ số tiền gốc) | +802 | +1.684.200 | 1.802 | 3.909.000 | 2.169,2564 |
| 7 | Phiếu hủy của phiếu 2 (dòng xuất, theo bình quân hiện có) | −500 | −1.084.628,19 | 1.302 | 2.824.371,81 | 2.169,2564 |
| 8 | Xuất 2.000 | | | **bị chặn**: tồn 1.302, cần 2.000 | | |
| 9 | Xuất hết 1.302 (lần xuất đưa tồn về 0) | −1.302 | −2.824.371,81 | 0 | 0 | giữ 2.169,2564 |

Ca có chi phí kèm lần nhập: phiếu nhập 1.000 cái giá 2.000, chi phí vận chuyển 100.000, có cộng vào giá vốn. Dòng sổ ghi
+2.100.000; tồn 1.000 cái, giá trị 2.100.000, bình quân 2.100. Nếu không cộng: giá trị 2.000.000, 100.000 chỉ nằm trên phiếu để
báo cáo chi phí.

Kiểm thêm một ca làm tròn: tồn 30.000 cái, giá trị 2.000.000 (bình quân 66,6667). Chuyển *Kiểm đạt* cả 30.000: dòng xuất
lấy toàn bộ 2.000.000 (không phải 30.000 × 66,6667 = 2.000.001), dòng tồn nguồn còn 0 cái, giá trị 0.

Ca ghi lùi phải bị chặn: đã ghi ngày 1 nhập 100, ngày 5 xuất 100, ngày 10 nhập 100. Ghi lùi một phiếu xuất 100 ngày 3: tồn hiện
tại và tồn tới ngày 3 đều không âm, nhưng số dư ngày 5 đến ngày 9 là −100, nên bước 5 của mục 6.1 chặn.

Giữ hàng: đơn 2.000 chai cần 2.000 `CHT9001`. Sau phiếu 2 tồn thường 1.500, giữ 2.000 thì *có thể sản xuất* là −500, hiện **còn
thiếu 500** (không chặn). Phiếu 3 xuất 802: tồn 698, còn giữ 1.198. Phiếu 6 hủy phiếu 3: `qty_issued` về 0, còn giữ lại 2.000.

### 6.4 Phiếu hủy

| Điểm | Luật |
|---|---|
| Cách lập | Từ một phiếu đã xác nhận bấm *Hủy phiếu*: hệ thống tạo phiếu mới cùng loại, `reverses_doc_id` trỏ phiếu gốc, **chép nguyên các dòng** (số lượng vẫn dương), **xác nhận ngay**; phiếu gốc chuyển *đã hủy* |
| Dòng sổ của phiếu hủy | Ngược dấu số lượng từng dòng sổ của phiếu gốc. Số tiền theo mục 6.2: dòng nhập giữ số tiền gốc, dòng xuất theo giá trị hiện có |
| Ngày | Mặc định là ngày hủy. Kỳ của phiếu gốc còn mở thì người hủy được chọn lấy ngày của phiếu gốc; bước kiểm tồn theo ngày vẫn áp dụng |
| Chặn | Hủy một phiếu nhập mà hàng đã xuất đi thì tồn sẽ âm: bị chặn như mọi phiếu khác. Phải xử lý phần đã xuất trước |
| Miễn luật | Phiếu hủy không bị kiểm *kho đang dùng*, *mã theo lô phải có lô*, *tổng nhập theo lần giao* (luật 3, 6, 12 ở mục 7) |
| Phần giữ hàng | Hủy phiếu xuất có trừ phần giữ thì trả lại `qty_issued` (mục 4.10) |
| Phiếu hủy có hủy được không | Không. Muốn làm lại thì lập phiếu mới |

### 6.5 Phiếu sinh từ đơn (phần K2)

Kho chỉ lấy **tầng trực tiếp** của bản định mức thành phẩm: ruột bán thành phẩm (khi ruột có mã và quản tồn) và vật tư bao bì.
Nguyên liệu của ruột **không** giữ và không xuất ở đây; chúng tiêu hao khi phối ruột (phần K4). Vì vậy hàm tính vật tư theo định mức của phần
Sản phẩm phải trả kèm **số tầng và mã cha** của từng dòng (đã ghi vào mục 11.6 của thiết kế Sản phẩm).

| Sự kiện ở đơn | Kho làm |
|---|---|
| Yêu cầu sản xuất được duyệt | Tính vật tư theo định mức cho từng dòng đơn; với mỗi thành phần **tầng trực tiếp**, do **bên mình lo**, có mã và có quản tồn: tạo hoặc cập nhật dòng giữ ở kho của nơi làm, thương hiệu của đơn |
| Một đợt giao thành phẩm (nhận thêm thành phẩm) | Lượng xuất của lần này = *lượng vật tư tính cho **tổng** thành phẩm đã nhận tới lần này* trừ *lượng đã xuất*. Tính như vậy để phần làm tròn lên không cộng dồn qua các lần (802 chai cần 843 nhãn; nhận đủ 2.000 chai thì lần sau xuất 2.100 − 843 = 1.257, không phải 1.258). Tạo **một phiếu xuất nháp** loại *Xuất sản xuất theo đơn*, điền sẵn dòng, trỏ về đợt giao thành phẩm và dòng giữ; người phụ trách xem tồn trước, tồn sau, chọn lô nếu mã theo lô, rồi bấm xác nhận. Cùng lúc tạo phiếu **nhập thành phẩm** nháp |
| Đơn đổi số lượng, hoàn tất, hủy | Cập nhật, đóng, hủy dòng giữ theo mục 4.10; phiếu đã xác nhận không đụng |
| Thành phần do khách hoặc nơi gia công lo | Không giữ, không xuất từ tồn của mình |

## 7. Luật kiểm khi ghi

Luật toàn vẹn thì **chặn**; luật nghiệp vụ còn hỏi thì **cảnh báo**.

| # | Luật | Chặn hay cảnh báo |
|---|---|---|
| 1 | Phiếu nháp lưu được khi mới có kho và các dòng có mã; **xác nhận** mới kiểm đủ | |
| 2 | Xác nhận: có công ty, kho, loại nhập xuất cùng loại phiếu, ít nhất một dòng | Chặn |
| 3 | Kho phải bật `uses_stock_ledger`, đang dùng, và **không phải kho tổng** | Chặn |
| 4 | Mã phải có quản tồn và có đơn vị tồn; `unit_id` của dòng trùng đơn vị tồn hiện tại của mã | Chặn |
| 5 | Số lượng dương (trừ phiếu điều chỉnh); đơn vị số nguyên thì không có số lẻ | Chặn |
| 6 | Mã bật theo lô thì **dòng nhập** phải có lô; lô phải thuộc đúng mã | Chặn |
| 7 | Tồn không âm trên từng dòng tồn: hiện tại, và ở mọi ngày từ ngày của phiếu trở đi | Chặn |
| 8 | Ngày của phiếu không rơi vào tháng đã chốt sổ của kho xuất, kho nhận | Chặn |
| 9 | Ngày của phiếu không ở tương lai | Chặn |
| 10 | Dòng của phiếu chuyển đổi ít nhất một trong kho, thương hiệu, tình trạng, lô | Chặn |
| 11 | Loại nhập xuất có cờ cần chứng từ gốc thì phiếu phải có chứng từ gốc | Chặn |
| 12 | Với mỗi **lần giao** của đơn mua hàng: tổng số lượng các dòng phiếu loại *Nhập mua* đang hiệu lực (không tính phiếu đã hủy và phiếu hủy) trỏ về lần giao đó, trừ phần *Xuất trả nhà cung cấp* trỏ về nó, không vượt số đã nhận. Chỉ **chặn** khi đơn vị của dòng đơn mua hàng trùng đơn vị tồn; khác đơn vị thì cảnh báo. *Nhập hàng đổi* không tính vào tổng này | Chặn hoặc cảnh báo |
| 13 | Phiếu nhập không có giá, hoặc giá 0 mà loại nhập xuất không thuộc nhóm giá 0 | Cảnh báo |
| 14 | Hàng đã quá hạn dùng, hoặc lô đã tắt cờ dùng được, mà vẫn xuất cho sản xuất | Cảnh báo |
| 15 | Xuất cho đơn nhiều hơn phần đang giữ của đơn đó | Cảnh báo |
| 16 | Xuất hàng thường làm *tồn có thể sản xuất* âm (ăn vào phần đang giữ cho đơn khác) | Cảnh báo |
| 17 | Nơi nhận của phiếu xuất sản xuất không nằm trong phạm vi hồ sơ pháp lý của mã thành phẩm | Cảnh báo (theo hàm kiểm pháp lý của phần Sản phẩm) |
| 18 | Xóa: chỉ xóa được phiếu nháp. Kho, mã, lô, loại nhập xuất, thương hiệu, đơn vị đã có dòng sổ thì không xóa được, chỉ ngưng dùng. Service kiểm, không trông vào khóa ngoài | Chặn |
| 19 | Ngày của phiếu sớm hơn ngày của dòng sổ cuối cùng của cùng dòng tồn (ghi lùi) | Cảnh báo: giá trị theo kỳ có thể lệch |
| 20 | Mã **đã có dòng sổ** thì không đổi được đơn vị tồn, cờ quản tồn; cờ theo lô chỉ bật thêm, không tắt. Luật này do phần Kho cài ở sự kiện lưu của bảng sản phẩm, vì đường cũ của Thu mua cũng sửa được đơn vị | Chặn |

## 8. Báo cáo, truy vấn và chỉ mục

Bảng dưới là bản tóm tắt. Bộ lọc, cột, cách tính của từng báo cáo và bảng *bộ lọc nào dùng chỉ mục nào* nằm ở
[02. Báo cáo, bộ lọc và chỉ mục](02-bao-cao-va-bo-loc.md).

| Mã | Báo cáo | Thay sheet | Đọc bảng | Phần |
|---|---|---|---|---|
| KB01 | Tồn hiện tại theo kho, thương hiệu, mã; cột thường, chờ kiểm, lỗi, thu hồi, đang giữ, có thể sản xuất, giá trị | TỒN KHO; 8.1 / 9.1 Tồn kho tổng | `tab_stock_balance`, `tab_stock_reservation` | K1 (cột giữ: K2) |
| KB02 | Sổ giao dịch: từng dòng sổ, tồn sau mỗi giao dịch. Xếp theo ngày của phiếu, rồi lúc xác nhận, rồi `id` | TỒN KHO THEO KỲ; GIAO DỊCH VTBB | `tab_stock_ledger` (tồn sau giao dịch tính bằng hàm cửa sổ theo dòng tồn) | K1 |
| KB03 | Xuất nhập tồn theo kỳ: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh, cuối kỳ; số lượng và giá trị. Phiếu *Nhập tồn ban đầu* có ngày trong kỳ hiện ở cột **đầu kỳ** của kỳ đó | XNT VTBB; báo cáo tháng, quý | `tab_stock_ledger` gom theo `doc_date` và nhóm báo cáo của loại nhập xuất | K1 |
| KB04 | Danh sách phiếu kho; lọc loại, loại nhập xuất, trạng thái, kho, nơi gia công, ngày, chứng từ gốc | NHẬP KHO, XUẤT KHO, 3. NXC THỰC TẾ | `tab_stock_doc` | K1 |
| KB05 | Tồn theo lô và hạn dùng; lô sắp hết hạn | 8 / 9 Tồn kho chi tiết; 4. TỒN KHO THỰC TẾ | `tab_stock_balance`, `tab_stock_lot` | K1 |
| KB06 | Cảnh báo tồn dưới mức tối thiểu và đề xuất đặt, tính ở mức **kho + mã**: `làm tròn lên((mức tối thiểu − tồn − đang đặt) ÷ lượng đặt tối thiểu) × lượng đặt tối thiểu`. *Đang đặt* = số chưa nhận của các dòng đơn mua hàng còn hiệu lực theo mã và mã kho (đơn mua hàng không có thương hiệu) | MIN MOQ; THÔNG TIN | `tab_stock_level`, `tab_stock_balance`, dòng đơn mua hàng | K1 |
| KB07 | Tuổi tồn và hàng chậm luân chuyển (số ngày từ lần nhập cuối, lần xuất cuối). Kèm cột **chi phí lưu kho ước tính** = giá trị tồn × tỷ lệ phần trăm mỗi tháng × số tháng đã nằm kho; tỷ lệ để ở cấu hình. Đây là số để nhìn hàng nào đang chôn vốn, **không** làm giảm giá trị tồn | Cột số ngày tồn; cột chi phí lưu kho của BC VTBB | `tab_stock_balance` | K1 |
| KB08 | Tồn tại nơi gia công theo thương hiệu | BC tồn kho tại NCC GC | `tab_stock_balance` nối `tab_warehouse` | K1 |
| KB09 | Đang giữ và còn thiếu theo đơn; đủ vật tư cho đơn hay chưa | Xuất tạm; đơn đang treo; duyệt đủ vật tư | `tab_stock_reservation`, `tab_stock_balance` | K2 |
| KB10 | Hao hụt: lượng và giá trị các dòng sổ có loại nhập xuất mang cờ hao hụt, chia cho **lượng xuất sản xuất** của cùng kho, thương hiệu, phân loại trong kỳ; so với mức cho phép | Tỷ lệ hao hụt | `tab_stock_ledger`, `tab_stock_loss_policy` | K3 |
| KB11 | Đối chiếu tồn với nơi gia công, so các lần gửi, lịch sử xử lý chênh lệch | ĐỐI CHIẾU NCC; ĐỐI CHIẾU CÁC LẦN; LỊCH SỬ ĐỐI CHIẾU; biên bản xác nhận tồn | `tab_stock_recon`, `tab_stock_recon_line` | K3 |
| KB12 | Lệch giữa phiếu nhập mua và đơn mua hàng: lần giao chưa có phiếu nhập; số lượng, giá khác nhau; **lần giao đã bị xóa** mà phiếu nhập vẫn còn | Không có | `tab_stock_doc_line` (theo `source_line_id`), bảng lần giao và dòng của đơn mua hàng | K1 |
| KB13 | Sổ tổng theo kho tổng: tổng của các kho con, hàng đang đi đường (tồn ở kho trung chuyển), và dòng kiểm *mọi phiếu chuyển vào bằng ra* | Không có | `tab_stock_balance`, `tab_warehouse`, `tab_stock_ledger` | K1 |

Chỉ mục:

| Bảng | Chỉ mục | Phục vụ |
|---|---|---|
| `tab_stock_doc` | unique `(code)`, unique `(reverses_doc_id)`, `(warehouse_id, doc_date)`, `(status, doc_date)`, `(source_type, source_id)`, `(partner_id, doc_date)` | KB04; tìm phiếu của một chứng từ gốc |
| `tab_stock_doc_line` | `(doc_id, line_no)`, `(product_id)`, `(source_line_id)`, `(reservation_id)` | Đọc dòng của phiếu; luật 12 và KB12 |
| `tab_stock_ledger` | `(warehouse_id, product_id, doc_date, id)`, `(product_id, doc_date)`, `(doc_id)`, `(doc_date, warehouse_id)`, `(lot_id)` | KB02, KB03; tồn theo ngày; dòng sổ của một phiếu |
| `tab_stock_balance` | unique theo tám thông tin của dòng tồn (mục 4.7), `(product_id)`, `(warehouse_id, qty)` | KB01, KB05, KB08; tồn của một mã ở mọi kho |
| `tab_stock_lot` | unique `(product_id, lot_no, supplier_key)`, `(exp_date)` | Lô sắp hết hạn |
| `tab_stock_reservation` | unique `(source_type, source_id, source_line_id, product_id)`, `(warehouse_id, product_id, status)` | KB09; tính tồn có thể sản xuất |
| `tab_stock_period` | unique `(warehouse_id, period)` | |
| `tab_stock_level` | unique `(warehouse_id, product_id, brand_key)` | KB06 |
| `tab_stock_recon_line` | `(recon_id)`, `(product_id)` | KB11 |
| `tab_warehouse` | `(parent_id)` | Kho con của một kho tổng; KB13 |

Quy mô ước: vài chục kho; vật tư bao bì khoảng 4.000 dòng nhập xuất một năm, cộng nguyên liệu, bán thành phẩm và thành phẩm
ước dưới 30.000 dòng sổ một năm; bảng tồn dưới 20.000 dòng. Dữ liệu nhỏ: không phân vùng, không bảng tổng hợp theo kỳ; đầu kỳ
của báo cáo tính thẳng từ sổ. Mọi danh sách phân trang và xếp tại máy chủ theo luật chung.

## 9. Quyền, nhật ký, nhiều công ty

| Điểm | Thiết kế |
|---|---|
| Khóa quyền mới | `stock_doc` (phiếu kho: xem, tạo, sửa nháp, xóa nháp, **xác nhận và hủy** = hành động duyệt, in, xuất) · `stock` (tồn, sổ kho, báo cáo: xem, xuất) · `stock_recon` (đối chiếu, kiểm kê, chốt sổ tháng) · `stock_value` (chỉ có hành động xem: thấy đơn giá, thành tiền, giá trị tồn) |
| Phạm vi dữ liệu | `stock_doc`, `stock_recon`: theo công ty và người lập. `stock`, `stock_value`: theo công ty (như khóa quyền tồn kho đang có). Phân theo từng kho cho thủ kho: để sau |
| Nơi phải khai khi thêm khóa quyền | Bảy sổ theo quy trình thêm khóa quyền của repo: danh sách khóa và nhãn, bảng phạm vi, bảng nối khóa với model, vai trò mẫu trong seed (prod tick tay), hai tệp kiểu và nhóm quyền của giao diện v2, danh mục hành động (xác nhận, hủy, chốt sổ tháng, chốt đối chiếu), bài kiểm canh. Thêm: danh sách model cho migration, tệp bộ mã và lệnh sinh bản TypeScript |
| Danh mục | Kho giữ khóa `warehouse` đang có. Loại nhập xuất, mức tối thiểu, chính sách hao hụt: người có quyền duyệt của `stock_doc` |
| Giá | Người không có `stock_value` chỉ thấy số lượng; cột giá bị che thì không cho xếp theo cột đó |
| Bước duyệt | Chưa có bước duyệt riêng: người có quyền *xác nhận* chịu trách nhiệm. Cần duyệt nhiều cấp thì dùng **máy duyệt cấu hình sẵn có** của hệ thống, không viết cứng |
| Nhật ký | Xác nhận, hủy, khóa và mở kỳ, chốt và mở lại đối chiếu đều ghi nhật ký hành động. Sổ kho tự nó đã là lịch sử |
| Nhiều công ty | Công ty nằm trong dòng tồn. Một kho vật lý giữ hàng của nhiều công ty được; mỗi phiếu một công ty |

## 10. Ảnh hưởng tới phần đang chạy

| Chỗ | Việc phải làm |
|---|---|
| Sổ cũ của Thu mua (`tab_inventory`, `tab_inventory_move`, `tab_goods_receipt`) | **Không đổi.** Các đường ghi qua đơn mua hàng giữ nguyên, kể cả với kho đã bật cờ sổ mới |
| Danh mục kho: tám cột mới | Khai ở mọi chỗ đang liệt kê cứng cột của kho: ba schema và danh sách cột lọc, cột CSV của bộ CRUD kho; sổ đăng ký xuất tệp; đường nhập danh mục kho từ Excel; cấu hình màn và kiểu dữ liệu kho ở giao diện v2. Cột mới đều có mặc định nên đường tạo, sửa và seed hiện có không hỏng |
| Phạm vi dữ liệu của kho | **Giữ mở** như hiện nay (ghi chú trong mã đang nhắc đổi khi thêm công ty: không đổi, vì kho nơi gia công không có công ty) |
| Ô chọn kho của yêu cầu mua hàng, đơn mua hàng, công cụ trợ lý AI | Ẩn kho loại *kho trung chuyển*; kho tại nơi gia công vẫn hiện (hàng mua giao thẳng tới nơi gia công) |
| Màn tồn và điều chỉnh tay của sổ cũ | Kho đã bật cờ: màn tồn của Thu mua thêm dòng chú *xem ở sổ kho sản xuất*; đường điều chỉnh tay của sổ cũ vẫn chạy trên sổ cũ, không đụng sổ mới |
| Khóa quyền | Khai bốn khóa mới đủ các sổ ở mục 9, nếu không bài kiểm canh sẽ đỏ |
| Kiểm tham chiếu trước khi xóa | Thêm bảng mới vào các bộ đếm: danh mục chung (kho, **đơn vị**, **phân loại**), công ty, sản phẩm và nhà cung cấp (hai bộ này đang đếm theo chuỗi mã, bảng mới phải đếm theo id). Thương hiệu hàng hóa chưa có bộ đếm: phần Sản phẩm P1 lập, Kho khai thêm |
| Gộp công ty trùng | Khai các bảng mới có `company_id` vào danh sách bảng đặc biệt và danh sách cứng của hàm gộp; bảng tồn phải **cộng dồn** hai dòng trùng dòng tồn sau khi gộp |
| Tệp đính kèm loại `stock_doc` | Khai ở ba nơi: chính sách tệp theo loại đối tượng, hàm tìm bản ghi cha để xét quyền, danh sách loại riêng tư. Gắn ảnh sau khi phiếu đã xác nhận cần quyền sửa của `stock_doc` |
| Báo cáo thu mua và trang chủ đang cộng giá trị tồn của sổ cũ | Giữ nguyên, **không** cộng giá trị sổ mới vào |
| Trợ lý AI đọc tồn | Giữ công cụ cũ cho sổ cũ; công cụ đọc sổ mới thêm sau, khi phần K1 chạy |
| Phần Sản phẩm | Dùng các điểm bám ở mục 11.6 của thiết kế Sản phẩm. Ba thay đổi đã ghi sang đó: `StockCondition` thêm số 4; hàm tính vật tư theo định mức trả thêm số tầng và mã cha; hàm đổi mã nhà cung cấp trả thêm hệ số và đơn vị bên họ |

## 11. Ánh xạ từ sheet, khác với cách làm hiện tại, tồn ban đầu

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
| Mã ĐMH, mã lệnh phối, mã sự cố | `source_type`, `source_id`, `source_code`; lần giao của đơn mua hàng ở `source_line_id` của dòng |
| Mã đơn bên phần mềm kế toán | `ext_order_code` |
| Mã đơn đặt hàng của Kinh doanh | `sales_order_code` |
| Đơn vị nhận hóa đơn | `company_id` |
| Số hóa đơn | `invoice_no` |
| Tên nhà cung cấp | `partner_id` |
| Tài xế, số xe, ghi chú trên phiếu gửi nhà cung cấp | `driver_name`, `vehicle_no`, `print_note` |
| Mã nối làm phiếu mua, đơn vị làm việc với nhà cung cấp, ghi chú khác | `note` |
| Hình ảnh phiếu | Tệp đính kèm của phiếu |
| Min, MOQ | `tab_stock_level` |
| % hao hụt theo nơi gia công | `tab_stock_loss_policy` |
| Tồn theo nơi gia công báo, giao dịch trong kỳ, lệch, kết luận | `tab_stock_recon_line` |

**Khác với cách làm hiện tại** (phòng cần xác nhận):

| Trên sheet | Trên hệ thống |
|---|---|
| Giá trị tồn vật tư bao bì lấy **trung bình cộng** giá các lần nhập | **Bình quân có tính tới số lượng** mỗi lần nhập (bình quân gia quyền), tính lại sau mỗi lần nhập |
| Hàng lỗi có kho riêng hoặc cột riêng | Là tình trạng của hàng trong cùng kho |
| *Nhập tạm* rồi sửa phân loại thành *Nhập mua* | Nhập ở tình trạng chờ kiểm, kiểm xong lập phiếu chuyển; không sửa dòng cũ |
| *Xuất tạm* là một loại xuất | Là giữ hàng, không làm đổi tồn |
| Sửa, xóa dòng trên sheet bất kỳ lúc nào | Phiếu đã xác nhận không sửa; hủy bằng phiếu hủy |
| Sổ có dòng tồn âm | Bị chặn |
| Lượng nhập kéo từ sheet kết quả thu mua theo ngày, mã, mã đơn | Lấy từ lần giao của đơn mua hàng trên ERP |
| Một sổ ghi chung nhiều công ty | Mỗi phiếu một công ty |

**Tồn ban đầu.** Không nạp lại lịch sử nhập xuất cũ. Mỗi kho chọn một **ngày chốt**; lập phiếu nhập loại *Nhập tồn ban đầu* cho
từng kho với số lượng, tình trạng (dùng được, lỗi), lô và đơn giá tại ngày đó. Phiếu tồn ban đầu đi qua đúng hàm xác nhận phiếu. Điều kiện
để bật tự sinh phiếu xuất theo đơn cho một kho: tồn ban đầu của kho đó đã được phòng xác nhận khớp.

## 12. Các phần và thứ tự làm

Mỗi phần đi đủ bốn cổng như phần Sản phẩm: viết kỹ, agent rà độc lập, chủ dự án duyệt, làm rồi rà theo nghiệm thu.

| # | Phần | Bảng | Cần trước | Thay được gì |
|---|---|---|---|---|
| K0 | Chạy thử thiết kế trên database thử: lược đồ, hàm xác nhận phiếu, các ví dụ ở mục 6.3, lưới `CHECK`, hai phiếu ghi cùng lúc (ca này chỉ thử được trên MySQL, SQLite bỏ qua khóa dòng) | (không) | Database thử của phần Sản phẩm | |
| K1 | Kho lõi: danh mục kho, loại nhập xuất, lô, phiếu, sổ, tồn, chốt sổ tháng, mức tối thiểu, tồn ban đầu; báo cáo KB01 đến KB08, KB12, KB13 | Bảng 1 đến 9 | **Không chờ phần Sản phẩm** (xem dưới bảng) | Sổ xuất nhập tồn vật tư bao bì (trừ xuất theo đơn) |
| K2 | Nối kho với đơn: giữ hàng, phiếu xuất và phiếu nhập thành phẩm sinh từ đơn; KB09 | Bảng 10 | K1; P4 của phần Sản phẩm (hàm tính vật tư theo định mức); yêu cầu sản xuất | Sheet xuất kho theo đơn, cột xuất tạm |
| K3 | Đối chiếu với nơi gia công, kiểm kê, hao hụt; KB10, KB11 | Bảng 11 đến 13 | K1; P5 của phần Sản phẩm (hàm đổi mã) | Các sheet đối chiếu, biên bản xác nhận tồn |
| K4 | Nguyên liệu, bán thành phẩm theo lô; **lệnh phối** (cần bảng riêng cho đầu lệnh, thiết kế khi tới phần này) | Bảng K1 và bảng lệnh phối | K1, K2 | Sổ xuất nhập tồn nguyên liệu, bán thành phẩm |
| K5 | Màn hình | (giao diện) | K1 | Viết riêng |

**Kho làm song song với phần Sản phẩm** (chủ dự án chốt 10/12/2026). Kho chỉ cần `id` và mã của sản phẩm, đã có sẵn. Bốn thứ
nhỏ thuộc P1 của phần Sản phẩm được xử lý như sau để K1 không phải chờ:

| Thứ Kho cần | Khi P1 chưa gộp | Khi P1 đã gộp |
|---|---|---|
| Bảng thương hiệu hàng hóa `tab_product_brand` | **Migration của Kho tạo bảng này** (đúng cột như thiết kế Sản phẩm mục 4.3). Phần Sản phẩm không tạo lại, chỉ thêm cột thương hiệu trên mã | Dùng chung |
| Đơn vị tồn của mã | Tra danh mục đơn vị theo cột chữ `unit` đang có của mã. Mã chưa có đơn vị thì chưa lập phiếu được | Đổi sang đọc `stock_unit_id`; một hàm, một chỗ |
| Cờ quản tồn, cờ theo lô | Coi mọi mã đều quản tồn; lô **không bắt buộc** | Áp luật 4 và 6 của mục 7 đầy đủ |
| Bộ mã tình trạng hàng `StockCondition` | **Kho khai bộ mã này** (đủ bốn số) | Phần Sản phẩm dùng lại, không khai lại |

Hai việc phải báo cho người làm phần Sản phẩm: bảng thương hiệu và bộ mã tình trạng hàng do Kho tạo trước. Chỉ **K2** (xuất theo
định mức) và **K3** (đổi mã của nơi gia công) mới thật sự chờ phần Sản phẩm.

## 13. Điều đã tự quyết và dữ liệu cần cung cấp

### 13.1 Điểm đã tự quyết

Không điểm nào dưới đây đổi mà phải sửa dòng tồn.

| # | Điểm | Quyết | Nếu đổi thì sửa |
|---|---|---|---|
| 1 | Thương hiệu thêm vào sổ cũ hay làm sổ riêng | **Sổ riêng**; sổ cũ của Thu mua giữ nguyên | Không đổi được rẻ; đây là quyết định nền (mục 13.3) |
| 2 | Hàng lỗi là kho riêng hay tình trạng | **Tình trạng** trong cùng kho; vẫn khai được kho lỗi như kho thường nếu phòng muốn | Dữ liệu danh mục kho |
| 3 | Nhập tạm chờ kiểm | Là tình trạng *chờ kiểm*; kiểm xong lập phiếu chuyển, không sửa dòng cũ | Dữ liệu (bỏ dùng tình trạng này) |
| 4 | Xuất tạm, giữ hàng cho đơn | Bảng giữ hàng riêng, không làm đổi tồn; giữ vượt tồn được phép | Một điều kiện trong hàm giữ hàng |
| 5 | Tồn có thể sản xuất | Tồn thường trừ phần đang giữ, theo đúng thương hiệu; hàng chờ kiểm **không** tính | Một dòng trong truy vấn |
| 6 | Giá nhập và chi phí kèm theo | Đơn giá **chưa VAT**, lấy sẵn từ đơn giá của dòng đơn mua hàng nhân tỷ giá. Chi phí vận chuyển, bốc xếp ghi riêng ở ô *chi phí kèm lần nhập*, **mặc định cộng vào giá vốn** (sheet nhập kho đang ghi giá đã gồm vận chuyển; ở vòng phỏng vấn 1 phòng lại trả lời chưa gồm, nên để người lập chọn) | Đổi mặc định của một ô |
| 7 | Cách tính giá xuất | Bình quân có tính tới số lượng, tính lại sau mỗi lần nhập, theo dòng tồn (nên mã theo lô có giá theo từng lô), theo thứ tự xác nhận | Hàm xác nhận phiếu |
| 8 | Tồn âm | Chặn hẳn, ở hiện tại và ở mọi ngày từ ngày của phiếu | Bỏ bước 5 của mục 6.1 nếu chỉ muốn chặn hiện tại |
| 9 | Ghi lùi ngày và giá trị theo kỳ | Cho ghi lùi trong tháng còn mở; không tính lại giá các phiếu sau; chấp nhận giá trị theo kỳ lệch, có cảnh báo | Thêm bước tính lại giá, hoặc cấm ghi lùi vượt qua một lần nhập |
| 10 | Chốt sổ tháng theo từng nơi hay cả tháng | Theo từng kho, lần lượt từng tháng; chốt cả tháng là chốt mọi kho | Không phải sửa |
| 11 | Chuyển hàng giữa hai công ty | Xuất bán nội bộ và nhập mua, hai phiếu; không dùng phiếu chuyển | Thêm loại nhập xuất |
| 12 | Mượn hàng giữa hai thương hiệu | Phiếu chuyển *Chuyển thương hiệu*, giữ nguyên giá trị; trả là phiếu ngược chiều | Thêm loại nhập xuất |
| 13 | Thành phẩm chiết khấu bằng hàng, hàng mẫu, cho tặng | Nhập giá 0 theo cờ của loại nhập xuất | Cờ trên loại nhập xuất |
| 14 | Hàng của khách, của nơi gia công | Có hai chiều *loại chủ hàng* và *chủ hàng cụ thể* trong dòng tồn; chỉ theo dõi số lượng, không có giá trị | Không phải sửa cách tách tồn; có danh mục khách hàng thì ghi id khách vào |
| 15 | Lượng xuất cho mỗi đợt giao thành phẩm | Theo **tổng thành phẩm thực nhận** nhân định mức trừ phần đã xuất; chỉ tầng trực tiếp của định mức | Tham số của bước sinh phiếu |
| 16 | Ai duyệt phiếu | Người có quyền *xác nhận*. Duyệt nhiều cấp dùng máy duyệt cấu hình sẵn có | Thêm bước, không đổi bảng |
| 17 | Xuất xử lý hàng lỗi trừ tồn nào | Trừ đúng tình trạng ghi trên dòng (lỗi); không tự trừ tồn thường | Không phải sửa |
| 18 | Hàng mua về kho sản xuất | Điều phối lập phiếu nhập từ đơn mua hàng, chọn thương hiệu; không tự sinh ngầm | Bật tự sinh khi đơn mua hàng có thương hiệu |
| 19 | Đối chiếu so ở mức nào | Kho + mã + tình trạng; chênh lệch do người lập phiếu điều chỉnh chia vào thương hiệu, lô | Thêm cột thương hiệu, lô vào dòng đối chiếu khi nơi gia công gửi được số tách |
| 20 | Hao hụt tính trên mẫu số nào | Lượng hao hụt chia lượng xuất sản xuất cùng kỳ | Một dòng trong truy vấn KB10 |
| 21 | Chuyển kho có theo dõi hàng đang đi | Hai phiếu chuyển qua kho trung chuyển *hàng đi đường* | Không phải sửa bảng |

### 13.2 Dữ liệu cần người cung cấp

| # | Dữ liệu | Ai | Thiếu thì |
|---|---|---|---|
| 1 | Danh mục kho đang dùng thật: mã, loại, thuộc nơi gia công nào, công ty nào | Điều phối, Kho | Không lập được phiếu cho kho đó |
| 2 | Tồn ban đầu từng kho tại ngày chốt: thương hiệu, mã, tình trạng, số lượng, lô, đơn giá | Điều phối, Kế toán | Kho đó chưa chạy được; không bật tự sinh phiếu xuất |
| 3 | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã | Điều phối VTBB | Không có cảnh báo và đề xuất đặt |
| 4 | % hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | QLSX | Hao hụt cho phép tính là 0 |
| 5 | Soát bộ loại nhập xuất ở mục 4.2 và bảng *Khác với cách làm hiện tại* ở mục 11 | Điều phối | Dùng bộ ban đầu; phòng tự thêm sau |

### 13.3 Cần chủ dự án quyết

| # | Việc |
|---|---|
| 1 | **Đã duyệt ngày 10/12/2026:** hướng sổ riêng, không đụng sổ cũ của Thu mua. Hệ quả: trong lúc này có hai sổ; đơn mua hàng nhận hàng vào kho sản xuất vẫn xác nhận cũ, còn sổ mới chỉ nhận khi Điều phối lập phiếu nhập |
| 2 | Chủ dự án chốt 10/12/2026: Kho làm **song song** với phần Sản phẩm, không chờ. Còn lại: duyệt [kế hoạch đợt 1](../plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md): phạm vi, người lập trình, kho thử |

## 14. Để sau

| Việc | Vì sao chưa |
|---|---|
| Hợp nhất sổ cũ của Thu mua vào sổ mới | Chỉ làm được khi đơn mua hàng có thương hiệu và đường ghi của đơn mua hàng thôi viết lại quá khứ |
| Sổ thuế song song với sổ nội bộ | Quyết định lớn, lộ trình đã xếp sau. Dòng tồn không cản: thêm một sổ thứ hai cùng cấu trúc |
| Tồn lỗi theo từng bước xử lý (nghi ngờ, chờ phương án, chờ xử lý lại, chờ tiêu hủy...) | Là dữ liệu của hồ sơ sự cố; sổ kho chỉ biết thường, lỗi, thu hồi, chờ kiểm. Phiếu kho đã trỏ được về mã sự cố |
| Danh mục khách hàng cho hàng khách gửi | Chưa có; cột chủ hàng cụ thể đã có sẵn trong dòng tồn |
| Nối phiếu kho với hóa đơn theo quan hệ nhiều với nhiều | Thuộc phần tiền (ghi nhận công nợ, chi phí, hóa đơn); trước mắt ghi số hóa đơn dạng chữ |
| Lệnh phối bán thành phẩm | Phần K4, cần bảng đầu lệnh riêng |
| Phí lưu kho nơi gia công tính (tiền phải trả thật) | Thuộc phần tiền |
| Ghi giảm giá trị hàng tồn lâu, hàng lỗi | Tài liệu nghiệp vụ của phòng ghi không làm. Hàng tồn kho không tính khấu hao như máy móc; báo cáo chỉ hiện tuổi tồn và chi phí lưu kho ước tính |
| Chi phí kèm lần nhập chia theo nhiều khoản, mỗi khoản một nhà cung cấp dịch vụ | Trước mắt một ô tổng trên phiếu; hóa đơn và công nợ của bên vận chuyển thuộc phần tiền |
| Phân quyền theo từng kho cho thủ kho | Chưa có vai trò thủ kho thật |
| Nhập số lượng theo đơn vị khác đơn vị tồn (thùng, tấn) rồi tự quy đổi | Trước mắt nhập theo đơn vị tồn; số thùng chỉ để in |
| Tính lại giá các phiếu sau khi có phiếu ghi lùi ngày | Phức tạp; chốt sổ tháng hằng tháng đã giới hạn độ lệch |
| Mã vạch, vị trí kệ trong kho | Chưa có nhu cầu |

## 15. Kết quả rà độc lập và cách xử lý

Ngày 10/12/2026 hai agent rà bản 0.1, chỉ đọc. Một agent thử các kịch bản số trên sổ và giá; một agent đối chiếu với mã nguồn
đang chạy, 55 tính năng SX-KHO và thiết kế Sản phẩm. Kết quả: 15 điểm chặn (bốn điểm cả hai cùng nêu), 22 điểm nên sửa. Ví dụ ở
mục 6.3 của bản 0.1 tính lại đúng nhưng không bắt được lỗi vì mọi dòng cùng một giá.

| Điểm chặn | Xử lý ở |
|---|---|
| Phiếu hủy giữ giá gốc làm giá trị tồn âm khi giá bình quân đã đổi | 6.2 (dòng xuất luôn theo giá trị hiện có), 6.4; ví dụ 6.3 thêm lần nhập khác giá và hai phiếu hủy |
| Luật *xuất hết thì trừ hết giá trị* chỉ viết cho phiếu xuất; không rõ số tiền của dòng sổ | 6.2 (áp cho mọi dòng xuất; `amount` là số tiền thật), 4.6, ca 30.000 cái ở 6.3 |
| Kiểm tồn tại đúng ngày của phiếu không đủ: tồn âm ở các ngày giữa | 6.1 bước 5 (số dư nhỏ nhất từ ngày của phiếu trở đi), ca ghi lùi ở 6.3 |
| Giá theo thứ tự xác nhận nhưng báo cáo theo ngày: giá trị theo kỳ có thể âm | 6.2 (chấp nhận có điều kiện), luật 19, mục 13.1 điểm 9 |
| Hai người xác nhận cùng một phiếu; lệnh đọc theo ảnh chụp cũ; tạo dòng tồn đồng thời | 6.1 (giành phiếu trước, khóa trước khi đọc, chèn bỏ qua khi trùng) |
| Hủy phiếu xuất không hoàn phần giữ | 4.10, 6.4 |
| `NULL` ở cột đích của phiếu chuyển mang hai nghĩa | 4.5 (cột đích luôn ghi giá trị thật) |
| Dòng đối chiếu gộp không sinh được phiếu điều chỉnh | 4.12 (so ở mức mã; người lập chia chênh lệch vào dòng tồn), mục 13.1 điểm 19 |
| Tính vật tư nhiều tầng: giữ và xuất trùng cả ruột lẫn nguyên liệu của ruột | 6.5 (chỉ tầng trực tiếp); hàm tính vật tư theo định mức trả số tầng |
| Bật theo lô, đổi đơn vị tồn khi mã đã có sổ | 4.3 (chỉ dòng nhập bắt buộc lô), luật 20 |
| *Lần nhận hàng* đặt sai tầng: lần giao là của một dòng hàng, bị xóa cứng được, không mang giá, theo đơn vị của đơn | 2, 4.4, 4.5 (đầu phiếu trỏ đơn, dòng trỏ lần giao), luật 12, KB12 |
| Luật 12 chặn nhầm *nhập hàng đổi* | Luật 12 (chỉ tính *Nhập mua*, trừ *Xuất trả*) |
| Bắt lỗi `CHECK`: MySQL và SQLite báo hai loại lỗi khác nhau; SQLite lưu số thực | 6.1 (service kiểm trước, tính bằng số thập phân trong mã) |
| Hai sổ trái chữ của luật *một sổ kho duy nhất* | 2 (ghi rõ điểm lệch), 13.3 |
| Phần còn giữ có thể âm | 4.10 (không bao giờ âm) |

Các điểm nên sửa đã đưa thẳng vào mục tương ứng: chốt sổ tháng tuần tự (4.8); chủ hàng cụ thể nằm trong dòng tồn (4.5, 4.7); lô trùng số
ở hai nơi gia công (4.3); dòng giữ không sinh đôi, đơn đổi số lượng, hoàn tất (4.10); làm tròn không cộng dồn qua các lần có
hàng (6.5); giá nhập thành phẩm (6.2); mã đơn của Kinh doanh, khoản mục chi phí, đơn giá bán (4.4, 4.5); mức tối thiểu theo
thương hiệu (4.9); giao dịch trong kỳ, lần gửi, ngày ký biên bản của đối chiếu (4.12); các chỗ liệt kê cứng cột kho, bộ đếm
tham chiếu, bảy sổ khóa quyền, ba nơi khai tệp đính kèm (mục 9, 10); bản chép mã ở hai bảng còn thiếu; bộ sinh số phiếu riêng;
nguồn của cột *đang đặt*, mẫu số hao hụt, cách xếp sổ giao dịch (mục 8); bảng *Khác với cách làm hiện tại* (mục 11).

**Đã kiểm và đúng:** mô tả bốn bảng cũ và ba đường viết lại quá khứ; trang chủ, báo cáo, trợ lý AI chỉ đọc sổ cũ; thêm cột có
mặc định không làm hỏng đường tạo kho và seed; cột sinh kèm khóa duy nhất, ràng buộc `CHECK`, khóa dòng, hàm cửa sổ đều có tiền
lệ trong repo và chạy được trên SQLite của bộ kiểm; khóa duy nhất với cột sinh chặn được trùng khi có `NULL`; `reverses_doc_id`
duy nhất đủ chặn hủy hai lần.

**Còn chưa kiểm**, làm ở K0: chạy lược đồ và hàm xác nhận phiếu thật; hai phiếu ghi cùng lúc trên MySQL; thời gian của KB02, KB03 và
bước kiểm tồn theo ngày trên vài chục nghìn dòng sổ.
