# Sản phẩm của phân hệ Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.3 | 12/12/2026 | NSU209 (A1 Điều phối) | Hiệu lực (chủ dự án cho dựng cơ sở dữ liệu ngày 10/12/2026, sửa dần khi làm) | Cấp số CR khi bắt đầu làm |

Thư mục này gom **toàn bộ thiết kế phần Sản phẩm** mà phân hệ Sản xuất gia công cần: mã, định mức, tính chất, mã theo nhà cung
cấp, tên pháp lý. Chủ dự án chốt ngày 10/12/2026: thiết kế này đặt trong tài liệu Sản xuất; làm **xong cơ sở dữ liệu trước**,
màn hình viết sau; mỗi phần phải được **viết kỹ và có agent rà lại** trước khi lập trình, để không phải làm xong rồi sửa đi sửa
lại.

## Mục lục

| Tệp | Trả lời câu hỏi | Trạng thái |
|---|---|---|
| [01-co-so-du-lieu.md](01-co-so-du-lieu.md) | Gồm những bảng nào, từng cột, bộ mã, ba quy tắc tính dùng chung, luật ghi, quyền và nhật ký, truy vấn và chỉ mục, ảnh hưởng tới phần đang chạy, nạp từ sheet nào, kết quả rà độc lập | Bản 1.3 |
| [02-bao-cao-va-bo-loc.md](02-bao-cao-va-bo-loc.md) | 16 báo cáo và màn tra cứu: ai dùng, lọc theo gì, xếp theo gì, cột nào, đọc bảng nào, dùng chỉ mục nào | Bản 1.1 |
| [03-nghiem-thu-co-so-du-lieu.md](03-nghiem-thu-co-so-du-lieu.md) | Thế nào là xong: 96 dòng kiểm chia bảy nhóm, kèm mẫu biên bản; cũng là bảng kiểm của agent rà | Bản 1.0 |
| [du-lieu/mau-san-pham.json](du-lieu/mau-san-pham.json) | Dữ liệu mẫu theo đúng cấu trúc bảng, kèm số mong đợi của phép bung lượng | Theo bản 1.0 |
| [du-lieu/chay-thu/](du-lieu/chay-thu/) | Bộ script đã chạy thử với dữ liệu thật: lược đồ 16 bảng, nạp từ hai tệp Sheets, ba hàm tính và 14 báo cáo viết bằng SQL chạy được | Theo bản 1.1 |
| [luu-tru/](luu-tru/) | Bản màn hình và kịch bản dùng thử viết theo cấu trúc bản 0.4 | Hết hiệu lực |

## Mục đích

Dựng nền dữ liệu sản phẩm để phân hệ Sản xuất gia công dùng được và về sau nâng cấp không phải đổi lại:

1. Một mã, bất kể loại, có đủ thông tin của nó ở một chỗ: thương hiệu, tên pháp lý, hình ảnh, tính chất, mã bên nhà cung cấp.
2. Mã nào cũng có thể có **định mức**, xếp được nhiều tầng: thành phẩm cần ruột, ruột cần nguyên liệu.
3. Yêu cầu sản xuất chọn một mã là lấy được: tên pháp lý và tình trạng giấy tờ, quy cách thùng, các thành phần của định mức,
   nơi làm và các nơi được phép.
4. Phân hệ Thu mua và cụm Giá nguyên vật liệu đang chạy **không đổi hành vi**.

## Tóm tắt thiết kế

- **16 bảng**: 3 bảng đã có thêm cột (`tab_product`, `tab_unit`, `tab_supplier`) và 13 bảng mới chia năm cụm.
- **Mọi mã bình đẳng**: thành phẩm, bán thành phẩm, vật tư bao bì, nguyên liệu, phí dùng cùng bộ cột và cùng một bảng định mức.
- **Định mức làm mới hoàn toàn**: nhiều tầng, nhiều bản hiệu lực theo nơi làm, có dòng dõi phiên bản; quy cách thùng, quy cách
  hộp, tỷ trọng nằm trên định mức. Bảng định mức bao bì cũ của Giá nguyên vật liệu không bị đụng, không chép dữ liệu qua lại;
  sau này cụm đó chuyển sang đọc bảng mới ở sáu hàm đọc.
- **Ba quy tắc tính dùng chung**, mỗi quy tắc một hàm: chọn bản định mức, bung lượng, tình trạng hạn pháp lý.
- **Pháp lý nhiều với nhiều, chỉ cảnh báo**: mỗi pháp lý một hồ sơ, cùng tên nhiều bên thuê là nhiều pháp lý trùng tên; một mã gắn
  nhiều pháp lý (duoc-CR-919); hồ sơ có nhiều bên, nhiều giấy tờ, và áp cho nhiều thương hiệu, công ty, nơi gia công, mã. Thiếu thông tin thì bỏ
  qua. Giấy hết hạn **không chặn** lên đơn; có cờ *đang gia hạn*.
- **Ít phải hỏi nhất**: chỗ nào thực tế có thể là nhiều với nhiều thì thiết kế nhiều với nhiều ngay, không chờ phòng trả lời.
- **Thương hiệu là bảng riêng** có khóa ngoài; khách hàng không nằm trên mã.
- **Luật đồng bộ đặt ở tầng ORM**, vì bảng sản phẩm đang có tám đường ghi.
- **Không chỉ mục toàn văn**; dữ liệu nhỏ, chỉ mục theo đúng bộ lọc của 16 báo cáo.

## Cách làm: bốn cổng cho mỗi phần

Mỗi phần dưới đây đi đủ bốn cổng, không nhảy cổng:

| Cổng | Việc | Ai | Xong khi |
|---|---|---|---|
| 1. Viết kỹ | Cột, luật ghi, quy tắc tính, đường API, danh sách bài kiểm phải có (trong ba tệp 01, 02, 03) | Người viết thiết kế | Không còn chỗ *sẽ quyết sau* trong phần đó |
| 2. Agent rà độc lập | Một agent **khác**, không được đưa kết luận trước, đối chiếu thiết kế với mã nguồn đang chạy và tệp thật; trả danh sách điểm chặn | Agent rà | Mọi điểm chặn đã xử lý trong tài liệu |
| 3. Duyệt | Chủ dự án duyệt; xem lại các điểm đã tự quyết ở mục 15 của tệp 01 | Chủ dự án | Trạng thái tài liệu *Hiệu lực* |
| 4. Làm rồi rà lại | Lập trình theo kế hoạch; xong thì agent rà chấm theo các dòng của tệp 03 thuộc phần đó, trên mã thật | Người làm, agent rà | Mọi dòng nghiệm thu của phần đó đạt |

Lượt rà cổng 2 đầu tiên (10/12/2026) cho bản 0.8: 11 điểm chặn, 29 điểm nên sửa, đã xử lý thành bản 0.9 (mục 16 của tệp 01).
Bản 0.10 đổi tiếp cụm Pháp lý theo hướng chủ dự án chốt (nhiều với nhiều, chỉ cảnh báo). Lượt rà kế tiếp làm **theo từng
phần, ngay trước khi lập trình phần đó**, không rà lại cả bộ.

## Bàn giao cho người lập trình

Chủ dự án giao ngày 10/12/2026: **toàn bộ phần Sản phẩm (P1 đến P7) do lập trình viên giữ dải CR `duoc` làm**; phần Kho do A1
viết thiết kế song song. Phần Kho chỉ dựng được bảng thật sau khi P1 gộp, nên P1 làm trước tiên.

| Việc | Ở đâu |
|---|---|
| Đọc trước | Tệp 01 mục 1 (nguyên tắc), mục 4 (bảng), mục 6 (ba quy tắc tính), mục 8 (luật ghi), mục 11 (ảnh hưởng phần đang chạy), mục 15 (điều đã tự quyết) |
| Lược đồ đã chạy được | [01-schema.sql](du-lieu/chay-thu/01-schema.sql): đối chiếu khi viết model và migration; migration thật phải sinh bằng Alembic, không chạy tệp này lên dev |
| Ba hàm tính và SQL của 14 báo cáo | [03-truy-xuat.py](du-lieu/chay-thu/03-truy-xuat.py): bản tham chiếu, đã đạt 26 điểm kiểm; khi viết service thì chuyển các điểm kiểm đó thành bài kiểm |
| Cách nạp từ Sheets | [02-nap.py](du-lieu/chay-thu/02-nap.py): cột nào của sheet nào vào bảng nào, kèm báo cáo lệch; là bản nháp của script nạp P7 |
| Dựng lại database thử ở máy mình | Chạy `01-schema.sql` vào MySQL local (tạo database `sp_thu`, chép sáu bảng từ database dev local), rồi `02-nap.py <tệp nhãn mác> <tệp pháp lý> <tệp ánh xạ>`, rồi `03-truy-xuat.py`. Tệp Sheets và tệp ánh xạ thật nhận riêng, không nằm trong repo |
| Thứ tự làm | P1 trước tiên và gộp sớm, vì **chỉ P1 chặn phần Kho** (mục 11.6 của tệp 01). Sau đó P3, P4 rồi P2, P5, P6 |
| Điều dễ sai | Bảng sản phẩm có tám đường ghi nên luật đồng bộ đặt ở sự kiện `before_flush`; bộ kiểm chạy SQLite không bật khóa ngoài; không dùng `LATERAL`; migration điền lùi khớp tên bằng Python |

## Các phần và phân công

Thứ tự theo phụ thuộc: phần sau dùng bảng của phần trước. Cột *người làm* theo quyết định giao việc ngày 10/12/2026.

| # | Phần | Bảng | Phụ thuộc | Dòng nghiệm thu chính | Người làm | Agent rà | Cổng hiện tại |
|---|---|---|---|---|---|---|---|
| P0 | Chạy thử điều chưa kiểm được | (không) | | A6, A7, A10 | A1 | (không cần) | **Đã chạy thử 10/12**: cột sinh, khóa duy nhất, `CHECK`, tìm `LIKE` đều đạt trên MySQL 8.4 và SQLite; **đã nạp dữ liệu thật và chạy ba hàm tính, 14 báo cáo** trên database riêng (mục 16 của tệp 01). Còn lại: autogenerate, fixture bật khóa ngoài, làm cùng P1 |
| P1 | Mã, đơn vị, thương hiệu; đồng bộ ở tầng ORM; lọc loại mã ở các đường đọc của Thu mua | `tab_product`, `tab_unit`, `tab_product_brand`, cờ `tab_supplier` | P0 | A2, A11 đến A13, C1 đến C6, C20, E1 đến E4, E7, E8 | Lập trình viên dải CR `duoc` | Agent rà riêng | **Cổng 4 xong** (duoc-CR-809, gộp `erp-v2` 11/12/2026; kế hoạch và các lượt rà ở [`plans/261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809`](../plans/261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md)). Nợ: C1 phần định mức (P4), giá trị tính chất (P2); C5 hàm pháp lý (P3); E8 nhà cung cấp, công ty (P3 đến P5) |
| P2 | Tính chất | Bốn bảng tính chất | P1 | C17 đến C19, C26, D3 | Lập trình viên dải CR `duoc` | Agent rà riêng | **Cổng 4 xong trên nhánh `feature-product`** (duoc-CR-811, 11/12/2026; chưa gộp `erp-v2`; kế hoạch [`plans/261211-san-pham-p2-tinh-chat-duoc-cr-811`](../plans/261211-san-pham-p2-tinh-chat-duoc-cr-811/plan.md)) |
| P3 | Pháp lý | Năm bảng pháp lý, khóa ngoài `legal_name_id`, khóa quyền `legal_name`, ba loại đối tượng tệp (`legal_document`, `product_artwork`, `product_certificate`) | P1 | C5, C21, C25, D8, F11 (trọn); F1, F2 (phần `legal_name`); E8 (phần pháp lý) | Lập trình viên dải CR `duoc` | Agent rà riêng | **Cổng 4 xong trên nhánh `feature-product`** (duoc-CR-812, 11/12/2026; chưa gộp `erp-v2`; kế hoạch [`plans/261211-san-pham-p3-phap-ly-duoc-cr-812`](../plans/261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md); rà mã [báo cáo](../plans/261211-san-pham-p3-phap-ly-duoc-cr-812/reports/ra-ma-sau-lap-trinh.md): 0 Chặn, N1 đến N6 đã sửa) |
| P4 | Định mức: vòng đời bản, chọn bản, bung lượng, kiểm vòng lặp | `tab_bom`, `tab_bom_line` | P1, P3 | C7 đến C16, C23, C24, D4 đến D7 | Lập trình viên dải CR `duoc` | Agent rà riêng | Đã lập trình xong đợt A (bảng, bộ mã, luật ghi, vòng đời, chọn bản, bung lượng) và đợt B (khóa quyền `bom`, đường API, cảnh báo, thẻ sản phẩm, tra ngược, script kiểm MySQL) duoc-CR-814 (12/12/2026, nhánh `feature-product`, chưa commit), kế hoạch ở [`plans/261212-san-pham-p4-dinh-muc-duoc-cr-814`](../plans/261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md); chờ agent rà mã; làm luôn khóa quyền `bom` (F1, F2 phần `bom`) và phần *có định mức* của C1, E8 |
| P5 | Mã theo nhà cung cấp; hàm đổi mã cho Kho | `tab_product_supplier_code` | P1 (P4 cho `flush_or_conflict`, đọc khóa) | C22 (trọn); F4, C1, E8 (phần cặp mã) | Lập trình viên dải CR `duoc` | Agent rà riêng | Đã lập trình xong đợt A (bảng, hai cột sinh, bộ mã, luật ghi, duyệt, hàm đổi mã, chặn xóa) và đợt B (đường API, nhật ký, bài kiểm quyền, script MySQL kèm ca đồng thời qua `TestClient` và đối chứng) duoc-CR-815 (12/12/2026, nhánh `feature-product`, chưa commit), kế hoạch ở [`plans/261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815`](../plans/261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/plan.md); đã rà mã và sửa (N1, N2, G1, G2, G4); không thêm khóa quyền (đọc `bom.read` hoặc `supplier.read`, ghi `product.write`, duyệt `product.approve`); Kho gọi hàm `resolve_supplier_items`, không qua HTTP |
| P6 | Quyền, nhật ký | Vai trò mẫu, che trường nhật ký theo `bom.read` khi đọc, hành động *xem công thức*, nơi được phép, tách `legal_status` sang `legal_name.write` (khóa `legal_name` và ba loại đối tượng tệp đã chuyển sang P3; khóa `bom` chuyển sang P4, kế hoạch duoc-CR-814) | P2 đến P5 | F3 đến F10, F12 | Lập trình viên dải CR `duoc` | Agent rà riêng | Cổng 2: kế hoạch duoc-CR-816 viết 12/12/2026 ở [`plans/261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816`](../plans/261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/plan.md) (nhánh `feature-product`; bản 0.2 đã sửa theo rà cổng 2: 4 Chặn, 7 Nên sửa; chờ anh Được duyệt): bốn vai trò mẫu `mfg_*` qua seed (chỉ tạo khi thiếu, không gán ai, một giao dịch), che giá trị dòng định mức **lúc đọc** (bỏ che lúc ghi của P4, script che lại khi lùi), che câu nhật ký cặp mã và `legal_change`, đường lịch sử theo bản ghi (lõi B15, dòng con quy về cha), *xem công thức* ở sáu đường đọc (chống lặp 10 phút), in và xuất định mức, xuất tên pháp lý, nơi được phép gác `bom.read` hoặc `legal_name.read`, `legal_status` kiểm theo trường đổi; không khóa mới, không migration (trừ chỉ mục nếu đo thấy cần); khoảng 9,75 ngày. **Đã lập trình 12/12/2026 (chưa commit, nhánh `feature-product`; đã qua lượt rà mã, sửa N1 đến N5):** đủ các đường và bài kiểm trên; đo MySQL đường lịch sử dưới 10 ms mỗi trang 50 trên 200.000 dòng thay đổi nên không cần chỉ mục mới (không migration); trước khi gộp vào `main` đọc `prod_snap` xem đã có vai mã `mfg_*` chưa |
| P7 | Script nạp, chạy trên bản sao dev, báo cáo lệch | (dữ liệu) | P1 đến P5; phòng chốt nguồn định mức | B1 đến B14 | Lập trình viên dải CR `duoc`, phòng Sản xuất soát | Agent tài liệu và kiểm thử | Cổng 2: kế hoạch duoc-CR-822 viết 14/12/2026 ở [`plans/261214-san-pham-p7-script-nap-duoc-cr-822`](../plans/261214-san-pham-p7-script-nap-duoc-cr-822/plan.md) (nhánh `feature-product`, bản 0.2 đã sửa theo rà cổng 2: 5 Chặn, 11 Nên sửa; chờ anh Được duyệt). Ba đợt: **P7a** (mã, tính chất, pháp lý, làm ngay), **P7b** (định mức nháp, lên hiệu lực theo danh sách phòng ký; chặn ở câu nguồn định mức SX-1), **P7c** (cặp mã chờ duyệt; chờ tệp đồng bộ mã với nơi gia công). Script riêng, tái dùng bảng lô nhập, ghi qua service, giữ nhật ký từng đối tượng, chạy thử trên phiên chỉ đọc; khoảng 12 đến 14 ngày |
| P8 | Chuyển Giá nguyên vật liệu sang đọc định mức chung | Sáu hàm đọc, công tắc | P4, P7 | Mục 11.2 của tệp 01 | Người giữ cụm Giá nguyên vật liệu (anh Được, duoc-CR-784; phần quyền và nguyên liệu: người giữ dải `bao-CR`) | A1 | Cổng 1: kế hoạch duoc-CR-825 viết 15/12/2026 ở [`plans/261215-san-pham-p8-gia-nvl-duoc-cr-825`](../plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/plan.md) (nhánh `feature-product`, bản 0.2 đã sửa theo rà cổng 2: 4 Chặn, 13 Nên sửa; chờ 14 câu chốt với người giữ cụm, trong đó Q6 quyền đọc không cần `bom.read` là quyết định chính sách của chủ dự án). Không chép dữ liệu bảng cũ; công tắc `packaging_bom_source_shared` toàn cục mặc định tắt, chặn bật khi còn mã chưa phủ; hai truy vấn con chọn bản và chọn một dòng mỗi vai; script đối chiếu và so số từng sản phẩm. Làm ngay được với công tắc tắt (sáu hàm, truy vấn con, công cụ đối chiếu, bài tương đương); bật chờ P7b (SX-1) và người giữ cụm; khoảng 9 đến 10 ngày |
| P9 | Màn hình của phần Sản phẩm | (giao diện) | P1 đến P6 | Ca 06-P1, P2, D1 đến D13, L1 đến L10, R1 đến R8, B1 đến B6 của kế hoạch P9 | Agent giao diện v2 | Agent tài liệu và kiểm thử | Phần xem sớm đã làm ở duoc-CR-817 (tab Định mức, Mã nhà cung cấp, Lịch sử, màn duyệt). Cổng 1: kế hoạch các màn còn lại duoc-CR-824 viết 15/12/2026 ở [`plans/261215-san-pham-p9-man-hinh-duoc-cr-824`](../plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md) (bản 0.2 đã sửa theo rà cổng 2: 6 Chặn, 18 Nên sửa): đợt 1 chia 1a nền chung và backend nhỏ (BE-2 khóa lạc quan, BE-9, BE-10), 1b biểu mẫu định mức, 1c pháp lý; đợt 2 tra cứu, đợt 3 báo cáo và xuất; khoảng 27 ngày giao diện (đợt 1 khoảng 14) |

Mỗi phần khi lập trình có kế hoạch riêng trong thư mục `plans/` của phân hệ, một số CR riêng, và chỉ gộp khi các dòng nghiệm
thu của phần đó đạt.

## Phạm vi

| Làm ở phần này | Để sau (mục 14 của tệp 01) |
|---|---|
| Cột dùng chung trên mã: loại mã, thương hiệu, tên pháp lý, ba trạng thái, cờ quản tồn, theo lô, hạn dùng | Biến thể; một mã nhiều thương hiệu |
| Đơn vị có nhóm và hệ số quy đổi; đơn vị tồn của mã | Quy đổi nhiều đơn vị theo mã, mã vạch |
| Định mức chung: mọi mã, nhiều tầng, dòng dõi phiên bản, nơi làm, quy cách thùng và hộp, tỷ trọng, bên lo, hao hụt | Luồng duyệt định mức; dữ liệu định mức thuế; hàm lượng theo dòng; chính sách hao hụt |
| Tính chất của mã; bộ ô gán sẵn theo phân loại; người dùng tự thêm lựa chọn | Kiểu khoảng, chọn nhiều, liên kết, ngày; gộp tính chất trùng |
| Mã theo nhà cung cấp, nơi gia công; hàm đổi mã | Nạp tệp tồn kho của nơi gia công |
| Pháp lý: tên, hồ sơ, các bên, giấy tờ có hạn, phạm vi áp dụng; kiểm chỉ cảnh báo | Luồng hóa đơn theo mã và nơi làm; duyệt nhãn theo từng nơi; hợp đồng |
| Quyền, nhật ký xem và sửa; chỉ mục theo 16 báo cáo | Màn hình; vai trò mẫu của Sản xuất |
| Script nạp từ tệp *Quản lý nhãn mác* và *Pháp lý sản phẩm* | Nạp mã và định mức nguyên liệu, bán thành phẩm |

## Tài liệu liên quan

| Tài liệu | Dùng để |
|---|---|
| [Tài liệu chức năng Sản phẩm](../chuc-nang/11-san-pham.md) | Nguồn nghiệp vụ: 54 tính năng SX-SP |
| [Danh mục báo cáo trên Sheets](../chuc-nang/04-danh-muc-bao-cao.md) | Nguồn của tệp 02 |
| [Luồng thật của đơn](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md), mục 12 | Dòng yêu cầu sản xuất cần gì từ mã |
| [Sổ Quản lý nhãn mác](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md), [bản đồ sheet pháp lý](../nghien-cuu/ban-do-tep/33-phap-ly-san-pham-chung.md) | Cấu trúc tệp thật |
| [Mô hình dữ liệu sản phẩm](../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md) | Luật nền của bảng sản phẩm |
| Ba thiết kế cũ của Mặt hàng: [01](../../mat-hang/tai-lieu-ky-thuat/01-thuoc-tinh-theo-phan-loai.md), [02](../../mat-hang/tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md), [03](../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) | Nguồn của các phần *để sau*; chỗ khác nhau ghi ở mục 12 của tệp 01 |
| [Kế hoạch đợt 1 nền sản phẩm](../../mat-hang/plans/261207-dot-1-nen-san-pham/plan.md) | Biến thể, quy đổi nhiều đơn vị, ô chọn mã nhanh: giữ riêng, làm sau |
| `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` | Luật tài liệu và thiết kế của cụm Sản xuất |

## Lịch sử bản

| Bản | Ngày | Đổi gì |
|---|---|---|
| 0.1 đến 0.4 | 09/12/2026 | Kế hoạch ba phần kèm bản phác HTML; bản phác bị bỏ |
| 0.5 | 09/12/2026 | Làm cơ sở dữ liệu trước; mọi mã bình đẳng; định mức chung nhiều tầng |
| 0.6, 0.7 | 09/12/2026 | Cột thời gian; nối bằng id; quy cách đóng gói; quy đổi đơn vị trên bảng đơn vị |
| 0.8 | 10/12/2026 | Dời về thư mục này; thương hiệu bảng riêng; nhiều bản định mức hiệu lực; quyền và nhật ký; chỉ mục; thêm tệp báo cáo và tệp nghiệm thu |
| 0.9 | 10/12/2026 | Sửa theo lượt rà độc lập (11 điểm chặn): dòng dõi định mức và hàm chọn bản; công thức bung lượng; tầng đơn vị đứng tên của pháp lý và hàm tính hạn; đồng bộ ở tầng ORM cho tám đường ghi; bỏ chỉ mục toàn văn; đủ đường đọc, ghi, xóa của phần đang chạy; sáu hàm đọc của Giá nguyên vật liệu; ba loại đối tượng tệp; bốn cổng và bảng phân công |
| 0.10 | 10/12/2026 | Cụm Pháp lý thiết kế lại nhiều với nhiều (hồ sơ, các bên, phạm vi áp dụng), kiểm pháp lý chỉ cảnh báo không chặn, thêm cờ đang gia hạn; bỏ cột đơn vị đứng tên trên mã; hai câu hỏi Pháp lý không còn cần |
| 1.0 | 10/12/2026 | Bản trình duyệt: các điểm treo tự quyết theo nguyên tắc ít hỏi (mục 15 của tệp 01), chỉ còn dữ liệu cần cung cấp; kết quả chạy thử trên MySQL 8.4 và SQLite |
| 1.1 | 10/12/2026 | Chạy thử với dữ liệu thật (13.540 mã, 4.534 bản định mức, 366 hồ sơ pháp lý), 26 điểm kiểm đạt; sửa cách tách sheet danh sách tổng, nguồn định mức, thêm đơn vị, bảng ánh xạ tên nơi gia công, hai bẫy truy vấn pháp lý; thông báo tiếp nhận hợp quy có xét hạn; thêm mục phần Kho bám vào đâu và mục bàn giao; đưa bộ script chạy thử vào `du-lieu/chay-thu` |
| 1.2 | 10/12/2026 | Ba điểm phần Kho cần (không đổi bảng): hàm bung lượng trả kèm số tầng và mã cha; hàm đổi mã nhà cung cấp trả kèm hệ số và đơn vị bên họ; `StockCondition` thêm số 4 *chờ kiểm* |
