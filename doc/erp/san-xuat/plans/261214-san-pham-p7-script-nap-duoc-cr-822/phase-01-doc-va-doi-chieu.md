# Phase 01. Đọc nguồn và đối chiếu với thiết kế

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) B1, B7, C2 | duoc-CR-822-san-pham-p7-script-nap-du-lieu |

Thuộc [kế hoạch P7](plan.md). Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) mục 7, 13, 15.2, 16. Số đếm dưới đây đọc ngày 14/12/2026
từ bản chép 08/12 trong gói bàn giao ngoài repo (`goi-san-pham-cho-duoc/du-lieu-that/`), **chỉ số đếm, tên cột, kiểu dữ liệu**; không
chép giá trị ô nào. Mục 1 đến 4 thuộc P7a, trừ chỗ ghi P7b.

## 1. Kiểm kê nguồn

Tệp *Quản lý nhãn mác* có 23 sheet, tệp *Pháp lý sản phẩm* có 10 sheet. Ở chế độ `read_only` của openpyxl **`max_row`, `max_column`
trả rỗng ở mọi sheet**: bộ đọc chỉ dùng `iter_rows`, không dựa chiều của sheet.

| Vai nguồn (khóa trong từ điển) | Sheet hiện nay | Dòng tiêu đề | Dòng dữ liệu | Ghi chú cấu trúc |
|---|---|---|---|---|
| `master_list` | DANH SÁCH TỔNG | 1 đến 2 | 11.242 có mã (11.208 khác nhau, 51 sai khuôn) | 44 cột; tiền tố `HH` 5.550 (sẽ là loại 4), còn lại nhãn, hộp, rải 10 tiền tố khác |
| `bottle_catalog` | DM CHAI | 1 đến 2 | 574 có mã (573 khác nhau) | 51 mã cũng nằm ở danh sách tổng |
| `carton_catalog` | DM THÙNG | 1 đến 3 | 329 | Hai cột kích thước; một cột tiêu đề trống, một cột tiêu đề lỗi tham chiếu |
| `label_catalog` | DM TÚINHÃN | 1 đến 3 | 5.988 dòng có chữ, **5.586 có mã** (5.567 khác nhau) | 402 dòng không mã -> L19; 4.704 mã cũng nằm ở danh sách tổng |
| `processor_list` | DM NSX | 1 | 33 | Tên đầy đủ, tên viết tắt, địa chỉ |
| `bom_source` (ứng viên A, P7b) | Bang chi tiet dinh muc | 3 đến 5 | 4.547 mã hàng, không lặp | Tên vật tư H đến P, mã vật tư Q đến Y, nhà máy Z; 13 mã hàng không có ở danh sách tổng |
| `bom_source` (ứng viên B, P7b) | Bang chi tiet dinh muc 2023 | 3 đến 5 | 2.654 dòng có chữ, 1.800 ô mã, **1.796 mã khác nhau, cả 1.796 đều có ở ứng viên A** | Bố cục khác A (mã vật tư N đến S, nhà máy T); nhiều ô lỗi công thức |
| `legal_records` | PHÁP LÝ SẢN PHẨM (TỪ 30.10.25) | 1 đến 3 | 366 (262 tên) | 62 cột, 83 tiêu đề có chữ; năm khối giấy cùng dùng tiêu đề con *Số*, *Ngày hiệu lực*, *Ngày hết hạn*, *Đơn vị*; khối hợp đồng nội bộ và thương hiệu trống |
| `supplier_code_sync` (P7c) | (tệp *Dữ liệu đầu vào sản xuất*) | | | **Không có trong gói** |

**Không nạp** (ghi để người đọc không hỏi): DM VTBB (11 mã ở cột đầu; các cột còn lại 76, 117, 37, 51 giá trị **không có giá trị nào có
khuôn mã**, là mô tả hoặc danh sách tra), DM VTBB PB (453 dòng, công thức tham chiếu hỏng), DM KHÁCH HÀNG (trống), QC, DATA, QUY TẮC
ĐẶT MÃ, nhập / xuất / tồn nhãn mác, ĐỊNH MỨC TỒN, các *Trang tính*. Tệp pháp lý: bốn sheet có tiêu đề **trùng một phần** với sheet chính
(*(ngưng)* 48 tiêu đề trùng, *rev 28.4* 21, *PTrinh* 34, *THUÊ TÊN* 18, trên 83 của sheet chính), *CHI PHÍ*, *NHÁP*, luồng hợp đồng.

Hệ quả cho cách đọc: hai ứng viên định mức lệch vị trí cột; sheet pháp lý lặp tên cột con ở năm khối; nhiều sheet gần trùng chữ ký.
Bộ đọc nhận sheet theo **gợi ý tên + chữ ký**, nhận cột theo **tên** và theo **neo**, không theo chữ cái cột.

## 2. Ánh xạ nguồn sang bảng

Cột ghi theo *nghĩa* (tên trường chuẩn trong từ điển). Bảng đích và cột đích lấy đúng tệp 01 mục 4.

### 2.1 Mã (`tab_product`)

| Trường chuẩn | Nguồn (tiêu đề hiện nay, tóm tắt) | Cột đích | Ghi chú |
|---|---|---|---|
| `code` | Mã HH / Mã VTBB | `code` | So bằng `product_supplier_code/normalize.normalize_item_code` (khớp collation `utf8mb4_unicode_ci`, đã đo ở P5); không viết hàm chuẩn hóa mới |
| `name` | danh sách tổng: *Tên Sản Phẩm*, trống thì *Tên nhãn hiệu*; danh mục: *Tên vật tư* / *Tên thùng* / *Tên* | `name` | Tên chứa tên khách nạp như sheet (mục 13 điểm 9) |
| `trade_name` | Tên nhãn hiệu | `trade_name` | 4 ô kiểu ngày -> L13 |
| `item_role` | tiền tố + phân loại | `item_role` | `HH` -> 4; nhãn, chai, thùng -> 1 theo `role_by_prefix`; không khớp -> 0 + L05 |
| `item_group_id` | Phân loại (danh mục) | `item_group_id` | Khớp tên đã chuẩn hóa; không khớp -> trống + L06 |
| `stock_unit_id` | *ĐVT chính* / *Đơn vị tính* | `stock_unit_id` | Qua `unit_alias`; nhãn không ghi đơn vị -> *Cái* (15.1 điểm 16); lạ -> trống + L07 |
| `brand_id` | cột đại diện thương hiệu, hóa đơn | `brand_id` | Qua `brand`; cột *Khách hàng / Thương hiệu* **không** dùng (B13) |
| `legal_name_id` | Tên đăng ký | qua `link_products` | Không khớp -> trống + L02 |
| `biz_status`, `design_status` | Tình trạng SP (643 ô có chữ) | qua `apply_status_change` | Bảng `status_text`; đổi sang trạng thái xấu hơn truyền ghi chú *Nạp từ nguồn, lô <id>* |

Ưu tiên khi hai sheet ghi khác nhau về một mã: mã `HH` lấy danh sách tổng; mã vật tư lấy sheet danh mục của nó, danh sách tổng chỉ điền
ô còn trống. Mỗi ô khác nhau vào L04.

### 2.2 Tính chất, theo bộ có sẵn của P2

| Tính chất (mã của P2) | Nguồn | Cách tách |
|---|---|---|
| `dung_tich`, `trong_luong` | DM CHAI *Dung tích*; DM TÚINHÃN *Thể tích / trọng lượng* | Số + đơn vị, đổi về đơn vị gốc bằng `unit_conversion` (rà P2 G7); khoảng hoặc chữ -> L08 |
| `dai`, `rong`, `cao` | DM THÙNG *Kích thước thùng* | Khuôn `a x b x c` cm sang mm; cột kích thước thứ hai không nạp -> L08 |
| `co_chai` | DM CHAI *Cổ chai* | Số nguyên thành nhãn lựa chọn |
| `mau_sac` | DM CHAI, DM THÙNG *Màu sắc* | Lựa chọn (bản nháp dùng `mau`, sai) |
| `chat_lieu` | ba danh mục *Chất liệu* | Lựa chọn; dài hơn 40 ký tự coi là ghi chú -> L08 |
| `dong_san_pham` | danh sách tổng *Dòng sản phẩm* | Lựa chọn |

Nhãn lựa chọn chưa có: thêm qua `option_service.add_option` khi nhãn sạch; đếm riêng để Thiết kế soát.

### 2.3 Pháp lý (năm bảng)

| Khối nguồn | Bảng | Ghi chú |
|---|---|---|
| Phân loại, Tên pháp lý, Công thức pháp lý | `tab_legal_name` | Khóa so bằng **`catalog/name_key.normalize_name_key`** (cùng hàm `name_service` dùng: gộp `đ`, bỏ dấu); tạo mới truyền `code = LN-<băm tên nguồn>` để lượt sau vẫn tìm ra khi người đổi tên trên màn. Công thức là trường **không in giá trị** trong báo cáo |
| Hiện trạng KD, Hình thức sở hữu, Hình thức, Đơn vị nhận hóa đơn đầu vào, Link pháp lý | `tab_legal_record` | Chữ tự do -> `note` + L12; link không qua kiểm URL -> `note` + L12 |
| Bên cho thuê, Bên nhận thuê tên, Đơn vị (khối giấy đăng ký) | `tab_legal_record_party` | Tách theo xuống dòng, chấm phẩy |
| Năm khối giấy | `tab_legal_document` | Neo theo khối (mục 3.2); ô ngày là chữ, ô ngày lỗi (số ngoài giới hạn, openpyxl cảnh báo) -> giấy không ngày + chữ gốc vào `note` + L09 |
| NCC1 đến NCC3 + phân loại sở hữu khi hợp tác | `tab_legal_record_scope` | Tên đầy đủ -> `processor_alias` -> nhà cung cấp đã bật cờ; không khớp -> L03 |
| Khối hợp đồng nội bộ, thương hiệu dùng tên | (không nạp) | Có chữ thì L14 |

### 2.4 Định mức (P7b)

| Trường | Nguồn | Đích |
|---|---|---|
| Mã hàng | cột mã hàng | `product_id` |
| Nhà máy đóng hàng | cột nhà máy | `processor_id` qua `processor_alias`; trống -> dùng chung (SX-3); không khớp -> dùng chung + L03 |
| Quy cách thùng | cột QC thùng | `carton_qty`; không phải số -> 0 + L10; khác danh sách tổng -> L04 |
| Mục đích, công ty | (không có trên sheet) | `purpose = 1` nội bộ, `company_id` trống (ghi rõ trong câu SX-5 để phòng thấy) |
| Đơn vị của định mức | đơn vị tồn của mã | mã chưa có đơn vị -> không lập bản + L07 |
| Chai, nắp, nhãn, hộp, nhãn dán thùng, thùng, ba vật tư khác | cặp cột mã + tên | một dòng mỗi cặp có chữ; vai, lượng theo `bom_roles` (SX-5) |
| Dòng ruột | danh sách tổng: quy cách sản phẩm, nguyên liệu | vai 8, `component_text`, lượng từ quy cách; `same_as_product_id` theo nhóm cùng ruột, gốc là **mã nhỏ nhất** của nhóm. Cả hai cột là trường **không in giá trị** |

### 2.5 Nơi gia công, thương hiệu, cặp mã

- DM NSX -> `tab_supplier`: chỉ bật `is_processor` cho nhà cung cấp **đã có**, qua `processor_alias`; `is_internal` theo
  `internal_processors`. 6 trên 33 tên viết tắt ở sheet định mức không có trong DM NSX.
- Thương hiệu: chỉ tạo dòng có trong bảng `brand` của tệp ánh xạ.
- Cặp mã (P7c): khóa *mã, nhà cung cấp, tình trạng, mã bên họ*; từ điển viết khi thấy tệp.

## 3. Từ điển tiêu đề

### 3.1 Dò sheet và dòng tiêu đề

1. Mỗi vai nguồn khai **gợi ý tên sheet** (chuỗi đã chuẩn hóa mà tên sheet phải chứa, ví dụ mốc ngày của sheet pháp lý chính) và **chữ ký**
   (tập trường bắt buộc). Có gợi ý thì sheet khớp gợi ý và đủ chữ ký được chọn; không có sheet nào khớp gợi ý mà nhiều sheet đủ chữ ký
   thì dừng, đòi `--sheet <vai>=<tên>`. Tệp ánh xạ ghi đè được gợi ý (khối `sheet_hints`).
2. Dò 12 dòng đầu. Tiêu đề nhiều tầng: tầng trên **điền sang phải** tới ô có chữ kế tiếp; khóa cột là chuỗi các tầng đã chuẩn hóa.
   Dòng dữ liệu bắt đầu ngay sau dòng tiêu đề cuối. Ô tiêu đề có công thức lỗi coi như trống.

### 3.2 Hai cách nhận cột

| Cách | Dùng khi | Luật |
|---|---|---|
| Theo tên | Tiêu đề không lặp trong sheet | Trường khai danh sách tên gọi; khớp đúng một cột. Khớp hai cột là *cột mơ hồ*, dừng |
| Theo neo | Tiêu đề con lặp (năm khối giấy) | Trường khai *neo* (tiêu đề duy nhất của khối), *độ lệch*, *tên mong đợi* của ô tiêu đề con. Không khớp là *khối đổi bố cục*, dừng |

Khối `headers` của tệp ánh xạ thêm tên gọi. Cột có chữ không trường nào nhận: L15, không dừng. Trường bắt buộc thiếu: dừng ở chạy thử.

### 3.3 Tệp ánh xạ giá trị (ngoài repo, JSON)

Khối: `sheet_hints`, `headers`, `brand`, `processor_alias`, `internal_processors`, `role_by_group`, `role_by_prefix`, `unit_alias`,
`status_text`, `legal_category`, `ownership`, `relation`, `biz_text`, `bom_roles`. Thiếu khối thì dùng mặc định trong mã (không chữ thật)
và ghi L16. Mẫu khuôn: [anh-xa-mau.json](../../san-pham/du-lieu/chay-thu/anh-xa-mau.json) (sẽ thêm khối mới, giá trị giả).

**Tệp ánh xạ thật hiện có 3 khối** (`brand`, `processor_alias` 10 mục so với 33 nơi gia công, `role_by_group`), đều tự đoán. Chạy thật
sẽ ra nhiều L03, L16 và **không có nhà máy riêng** (B7 không đạt) tới khi bổ sung:

| Khối còn thiếu hoặc chưa xác nhận | Ai điền (tệp 01 mục 15.2) |
|---|---|
| `brand` | Kinh doanh |
| `role_by_group`, `role_by_prefix`, `unit_alias` | Thu mua |
| `processor_alias` (đủ 33), `internal_processors` | Điều phối, Pháp lý |
| `status_text`, `legal_category`, `ownership`, `relation`, `biz_text` | Pháp lý (mặc định trong mã lấy từ bản nháp) |
| `bom_roles` | Phòng Sản xuất (SX-5) |

## 4. Chỗ thiết kế lệch với dữ liệu thật (sửa tài liệu khi lập trình, cùng commit mã)

| # | Tài liệu ghi | Thực tế 14/12 | Sửa |
|---|---|---|---|
| D1 | Tệp 01 mục 13 và B3: *DM VTBB khoảng 1.000 dòng* | DM VTBB 11 mã; vật tư thật ở ba sheet danh mục, 6.477 mã khác nhau | B3 thành *vật tư từ ba sheet danh mục, khoảng 6.480 mã* |
| D2 | Mục 13: nguồn định mức đổi bằng tham số | Ứng viên B khác bố cục, là tập con (1.796 mã) của A | Từ điển theo tên; SX-1 |
| D3 | Mục 16: 132 mã vật tư không có ở danh mục | 125 khi đếm cả bốn sheet | Lấy số từ chạy thử |
| D4 | P1 phase 02: *khoảng 11.800 mã hàng loại 4* | 11.242 là số dòng nguồn tổng; loại 4 chỉ khoảng 5.550 | Sửa câu ở P1 phase 02 và B2 |
| D5 | Bản nháp: tiền tố viết cứng, mã tính chất `mau`, tạo danh mục thử, `source_ref` theo số dòng, gốc cùng ruột theo thứ tự gặp | | Quyết 6, 7, 9; mục 2 |
| D6 | Mục 13 điểm 1: tính chất sau định mức | Luật 17 cần giá trị trước | Quyết 11 |

## 5. Câu hỏi cho phòng Sản xuất (P7b)

Gửi qua trang hỏi đáp vòng 2. Chia hai nhóm để phòng đỡ phải trả lời từng câu.

**Nhóm 1: phải trả lời** (SX-1 chặn P7b; SX-3, SX-5 đổi nghĩa dữ liệu).

| # | Câu | Mặc định trong script |
|---|---|---|
| SX-1 | Nạp định mức bao bì từ sheet nào: *Bang chi tiet dinh muc* (4.547 mã, tệp điều phối đang kéo), bản *2023* (1.796 mã, tập con của bản trên, bố cục khác), hay tệp khác? | **Không nạp định mức**; bước 9 có yêu cầu mà thiếu nguồn thì thoát mã khác 0 |
| SX-3 | Cột *Nhà máy đóng hàng* là nơi làm của bản định mức? Ô trống là dùng chung mọi nơi? | Có; trống là dùng chung |
| SX-5 | Lượng mỗi cột: chai, nắp, nhãn, hộp, vật tư khác mỗi cái một chai; nhãn dán thùng, thùng mỗi cái một thùng? Mọi bản là định mức **nội bộ** (không phải định mức thuế), không gắn công ty? | Như câu hỏi |

**Nhóm 2: mặc định, phòng chỉ nêu ngoại lệ.**

| # | Câu | Mặc định |
|---|---|---|
| SX-2 | Mã có ở cả hai sheet mà khác nhau | Chỉ nạp sheet được chọn |
| SX-4 | Một mã đóng ở hai nhà máy, hai quy cách thùng | Một bản theo sheet; thêm bản là việc tay |
| SX-6 | Dòng ruột (chưa có mã nguyên liệu) | Nạp chữ và lượng theo quy cách; hao hụt trống |
| SX-7 | Ô mã vật tư lỗi tra cứu mà ô tên có chữ (khoảng 2.300 ô) | Dòng không mã giữ chữ, L01 |
| SX-8 | 125 mã vật tư không có ở danh mục nào | Dòng chữ, L01; không tạo mã |
| SX-9 | Ai ký danh sách lên hiệu lực | Không lên bản nào khi chưa có danh sách; người chạy phải có `bom.approve` |
| SX-10 | Quy cách thùng hai sheet khác nhau | Theo sheet định mức, L04 |
| SX-11 | 13 mã hàng có định mức mà không có ở danh sách tổng | Bỏ, L01 |
| SX-12 | Tệp *đồng bộ mã với nơi gia công*, ai duyệt cặp | P7c chờ tệp |
| SX-13 | Mã *tạm ngưng*, *ngưng* | Tạm ngưng: nạp; ngưng: service chặn, L18 |

**Ngoài phòng Sản xuất:** Pháp lý: sheet *(ngưng)* có nạp không (mã ngừng vẫn cần hồ sơ?) (mặc định **không**, chỉ sheet chính); các
khối ánh xạ ở mục 3.3.

## 6. Câu chờ chốt của P7 (kèm mặc định)

| # | Câu | Ai | Mặc định |
|---|---|---|---|
| 1 | Định mức nháp hay hiệu lực | Chủ dự án | Nháp |
| 2 | Cặp mã chờ duyệt hay đã duyệt | Chủ dự án | Chờ duyệt |
| 3 | Giữ nhật ký thao tác từng đối tượng | Chủ dự án | Giữ, thêm dòng tổng hợp |
| 4 | Tài khoản nạp liệu riêng đứng tên `created_by` | Chủ dự án | Tạo tài khoản riêng |
| 5 | Tên database thật của dev | Người vận hành | Chưa trả lời thì không có đường ghi dev |
| 6 | Thêm `defusedxml` | Chủ dự án | Thêm |
| 7 | Mã mới có trạng thái *Chờ duyệt* (SP-2.3) | Chủ dự án | Không |
| 8 | Nạp sheet pháp lý *(ngưng)* | Pháp lý | Không |
| 9 | SX-1, SX-3, SX-5 | Phòng Sản xuất | Như mục 5 |
| 10 | Điền đủ các khối ánh xạ còn thiếu | Kinh doanh, Thu mua, Điều phối, Pháp lý | Mặc định trong mã + L16 |

## 7. Việc của phase này (P7a)

- [ ] Từ điển tiêu đề cho bảy vai nguồn (gợi ý tên, chữ ký, tên gọi, neo năm khối) và mặc định ánh xạ không chữ thật
- [ ] Bộ đọc chỉ dùng `iter_rows`; dò sheet theo gợi ý + chữ ký; tiêu đề nhiều tầng; nhận theo tên và neo; ô lỗi không ném
- [ ] Bộ đọc tệp mẫu `.json` ra cùng dòng trung gian (B12)
- [ ] Chạy bộ đọc trên bản chép 08/12 (ngoài repo): số mỗi vai khớp mục 1, ghi vào biên bản
- [ ] Gửi câu nhóm 1, nhóm 2 cho phòng Sản xuất; câu sheet *(ngưng)* cho Pháp lý; câu 5 cho người vận hành
- [ ] Sửa D1, D4 ở tệp 01, tệp 03, P1 phase 02 (cùng commit mã)

## 8. Xong khi

Bộ đọc trả đủ các vai trên tệp thật với số khớp mục 1; tệp thật có năm sheet pháp lý gần trùng chữ ký vẫn chọn đúng sheet chính không
cần tham số; đổi tên, chèn cột, dời khối trên tệp giả cho kết quả đúng hoặc dừng có câu báo rõ (bài ở phase 03); câu hỏi đã gửi.
