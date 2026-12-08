# Thực tế ngành: mã vật tư bao bì, mã thành phẩm, và khi nào mới có biến thể

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp, tài liệu nghiên cứu | D-025 |

Trả lời câu hỏi của chủ dự án: các hệ cung ứng lớn quy định vật tư bao bì (VTBB) và mã hàng hóa thế nào, biến thể xuất
hiện khi nào, có đúng là VTBB không có biến thể không. Tổng hợp từ cách làm phổ biến của SAP, ERPNext, Odoo và chuẩn GS1;
dùng cùng [02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md](../tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md).

## 1. Kết luận

- **Đúng: VTBB không có biến thể.** Ở mọi hệ lớn, mỗi quy cách vật tư là **một mã vật tư riêng** (chai PET 500 ml cổ 28 trắng
  là một mã, chai cùng loại màu nâu là mã khác). Vật tư được **mô tả** bằng thuộc tính (phân loại đặc tính) để tìm, lọc,
  ghép, chứ không gom thành cha con.
- **Thành phẩm cũng là một mã một quy cách** ở phía sản xuất: mỗi mã có định mức riêng, tồn riêng, mã vạch riêng.
- **Biến thể là chuyện của phía BÁN**: gom các quy cách cùng một sản phẩm lên một trang cho khách chọn (dung tích, mùi,
  màu, size), báo cáo theo dòng sản phẩm, dùng chung nội dung giới thiệu. Gom hay không, mỗi biến thể vẫn là một mã có
  định mức và tồn riêng.

## 2. Loại vật tư trong các hệ lớn

SAP chia mã theo **loại vật tư**, mỗi loại quyết định mã đó được mua, được sản xuất, được bán hay không:

| Loại SAP | Nghĩa | Ở DEGO |
|---|---|---|
| ROH | Nguyên liệu, mua về để sản xuất | NL (NLT, NLNK, NA) |
| HALB | Bán thành phẩm, sản xuất ra rồi dùng tiếp | BTP (ruột: BTPR, BTPM, BTPNK, BTPCT) |
| VERP | Vật tư bao bì | VTBB (chai, nắp, nhãn, thùng, túi...) |
| FERT | Thành phẩm, sản xuất ra để bán | HH thành phẩm |
| HAWA | Hàng thương mại, mua về bán lại không qua sản xuất | Hàng mua bán thẳng (nếu có) |

ERPNext và Odoo không có loại cứng, dùng **nhóm hàng / danh mục** cộng các cờ *mua được, bán được, giữ tồn, theo lô*. Bên
mình: phân loại (`tab_item_group`) cộng tiền tố mã đã đóng vai trò loại vật tư; nên thêm các cờ đó ở mức phân loại.

## 3. VTBB được quản thế nào

| Việc | Cách làm phổ biến | Tương ứng thiết kế bên mình |
|---|---|---|
| Định danh | Một quy cách một mã; mã không mang ý nghĩa, cấp theo số chạy | `product_code` theo luật đặt mã, sản phẩm đơn (loại 1) |
| Mô tả quy cách | Phân loại đặc tính (SAP *classification*: lớp vật tư + đặc tính như dung tích, cổ, màu, chất liệu) và bản vẽ kỹ thuật | Thuộc tính theo mẫu `VTBB_CHAI`, `VTBB_THUNG` |
| Đổi quy cách | Luật **form, fit, function**: còn lắp được, dùng thay được cho nhau thì giữ mã, nâng *phiên bản* bản vẽ; không thay được thì cấp mã mới | Đúng luật đã chốt ở mục 4a tài liệu 01 (giữ mã + ghi lịch sử, hoặc mã mới) |
| Nhãn, hộp in | Mỗi bản in (artwork) gắn mã riêng hoặc phiên bản riêng, vì chữ in mang nội dung pháp lý; đổi chữ là không dùng thay bản cũ được | Đổi nội dung nhãn thì mã mới; mockup gắn mã ở khối nhãn mác |
| Mã bên nhà cung cấp | Bản ghi thông tin mua theo cặp vật tư + nhà cung cấp (SAP *purchasing info record*, ERPNext *Item Supplier*): mã, tên, đơn vị bên họ, giá | `tab_product_supplier_code` |
| Nhà cung cấp được duyệt | Danh sách nhà sản xuất / nhà cung cấp được phép cho từng vật tư | Có thể làm bằng cờ duyệt trên `tab_product_supplier_code` |
| Lô | Bao bì thường không theo lô (trừ bao bì tiếp xúc trực tiếp sản phẩm khi luật đòi) | Đúng câu Q-L2 nghiên cứu lô: bao bì không theo lô |

## 4. Thành phẩm và mã vạch

Theo chuẩn quản lý mã GTIN của GS1, **mỗi quy cách bán ra một mã GTIN riêng**; phải cấp GTIN mới khi đổi các thứ khách
nhận ra: dung tích hoặc khối lượng công bố, thương hiệu, tên sản phẩm, số đơn vị trong gói, công dụng. Thùng chứa 24 chai
mang mã vạch riêng của tầng thùng.

Hệ quả cho thiết kế:

- Một mã HH thành phẩm = một GTIN = một dòng `tab_product` (loại 1 hoặc 3).
- Mã vạch tầng thùng nằm ở `tab_product_unit.barcode` (tài liệu 03), không phải một mã sản phẩm khác.
- Đổi công thức hoặc nhà gia công mà khách không thấy khác (cùng tên, cùng dung tích) thì ngành thường **giữ mã bán**, chỉ
  đổi **phiên bản định mức**. Mã hậu tố `HH0223.1` của DEGO có thể đang làm việc của *phiên bản* này; câu 1.4 vòng 2 sẽ làm
  rõ. Nếu đúng vậy thì phiên bản nên nằm ở bảng định mức, không cần tách mã.

## 5. Khi nào biến thể xuất hiện

| Tình huống | Có biến thể không | Vì sao |
|---|---|---|
| Mua VTBB, NL | Không | Mỗi quy cách một mã; người mua chọn đúng mã, không cần trang chung |
| Sản xuất, định mức, tồn kho | Không cần | Định mức và tồn luôn theo từng mã |
| Bán lẻ, sàn thương mại điện tử, website | **Có** | Một trang *Dầu gội bưởi* cho khách chọn 300 ml hay 500 ml; sàn (Shopee, Lazada, TikTok Shop) cũng tổ chức sản phẩm cha + phân loại hàng |
| Báo cáo kinh doanh theo dòng sản phẩm | Có ích | Gom doanh số, tồn các quy cách của cùng một sản phẩm |
| Hàng thời trang, giày (size × màu) | Có, nhiều | Ma trận trục lớn; không phải ngành DEGO |
| Sản phẩm cấu hình theo đơn (máy móc) | Có, kiểu khác (bộ cấu hình) | Không áp cho DEGO |

## 6. Áp cho DEGO

| Nhóm mã | Loại trong thiết kế | Thuộc tính | Lô | Biến thể |
|---|---|---|---|---|
| VTBB | 1 sản phẩm đơn | Có, theo mẫu từng phân loại | Không | Không |
| NL | 1 | Có (hàm lượng, dạng, quy cách bao) | Có | Không |
| BTP | 1 | Có (dòng V, màu, tỷ trọng) | Có | Không |
| HH thành phẩm | 1 bây giờ; gom thành 2 và 3 khi mở kênh bán cần trang chung | Có | Chờ chốt (truy xuôi tới khách) | Khi bán hàng |

Nghĩa là đợt đầu **chưa cần dùng tới biến thể**: mọi mã là sản phẩm đơn có thuộc tính. Cột `product_kind` và `parent_id` vẫn
thêm sẵn (rẻ, không ai đọc thì không ảnh hưởng), dùng khi mở bán hàng, và nút *Tách thành sản phẩm có biến thể* giữ được mã,
tồn, lịch sử.

## 7. Nguồn

- SAP S/4HANA: tài liệu *Material Types* (ROH, HALB, FERT, VERP, HAWA), *Classification System*, *Purchasing Info Record*
  tại help.sap.com.
- GS1: *GTIN Management Standard* tại gs1.org (luật khi nào cấp GTIN mới).
- ERPNext: *Item*, *Item Variants*, *Item Supplier* tại docs.erpnext.com; [nghiên cứu mặt hàng](00-nghien-cuu-mat-hang-erpnext.md).
- Odoo: *Product variants*, *Units of measure* tại odoo.com/documentation.
- Luật form, fit, function trong quản lý thay đổi kỹ thuật (đổi mã khi không còn dùng thay được cho nhau).
