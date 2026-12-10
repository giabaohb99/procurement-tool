# Sản phẩm của phân hệ Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.8 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt phần cơ sở dữ liệu | Cấp số CR khi bắt đầu làm |

Thư mục này gom **toàn bộ thiết kế phần Sản phẩm** mà phân hệ Sản xuất gia công cần: mã, định mức, tính chất, mã theo nhà cung
cấp, tên pháp lý. Chủ dự án chốt ngày 10/12/2026: thiết kế này đặt trong tài liệu Sản xuất; làm **xong cơ sở dữ liệu trước**,
màn hình viết sau.

## Mục lục

| Tệp | Trả lời câu hỏi | Trạng thái |
|---|---|---|
| [01-co-so-du-lieu.md](01-co-so-du-lieu.md) | Gồm những bảng nào, từng cột, bộ mã, luật ghi, quyền và nhật ký, **chiến lược truy vấn và chỉ mục**, ảnh hưởng tới phần đang chạy, khác gì thiết kế cũ, nạp từ sheet nào | Nháp bản 0.8, chờ duyệt |
| [02-bao-cao-va-bo-loc.md](02-bao-cao-va-bo-loc.md) | 16 báo cáo và màn tra cứu: ai dùng, lọc theo gì, xếp theo gì, cột nào, đọc bảng nào, dùng chỉ mục nào | Nháp bản 0.8, chờ duyệt |
| [03-nghiem-thu-co-so-du-lieu.md](03-nghiem-thu-co-so-du-lieu.md) | Thế nào là xong phần cơ sở dữ liệu: 83 dòng kiểm chia bảy nhóm, kèm mẫu biên bản | Nháp bản 0.8, chờ duyệt |
| [du-lieu/mau-san-pham.json](du-lieu/mau-san-pham.json) | Dữ liệu mẫu theo đúng cấu trúc bảng: mỗi khối một bảng, khóa trùng tên cột | Theo bản 0.8 |
| [luu-tru/](luu-tru/) | Bản màn hình và kịch bản dùng thử viết theo cấu trúc bản 0.4, đã hết hiệu lực | Hết hiệu lực |

## Mục đích

Dựng nền dữ liệu sản phẩm để phân hệ Sản xuất gia công dùng được và về sau nâng cấp không phải đổi lại:

1. Một mã, bất kể loại, có đủ thông tin của nó ở một chỗ: thương hiệu, tên pháp lý, hình ảnh, tính chất, mã bên nhà cung cấp.
2. Mã nào cũng có thể có **định mức** (làm ra nó cần những gì), xếp được nhiều tầng: thành phẩm cần ruột, ruột cần nguyên
   liệu.
3. Yêu cầu sản xuất chọn một mã là lấy được: tên pháp lý và tình trạng giấy tờ, quy cách thùng, các thành phần của định mức,
   nơi làm gợi ý và các nơi được phép.
4. Phân hệ Thu mua và cụm Giá nguyên vật liệu đang chạy **không đổi hành vi**.

## Tóm tắt thiết kế

- **15 bảng**: 3 bảng đã có thêm cột (`tab_product`, `tab_unit`, `tab_supplier`) và 12 bảng mới chia năm cụm: mã, định mức,
  tính chất, nhà cung cấp, pháp lý.
- **Mọi mã bình đẳng**: thành phẩm, bán thành phẩm, vật tư bao bì, nguyên liệu, phí dùng cùng bộ cột và cùng một bảng định mức.
- **Định mức chung nhiều tầng, nhiều bản hiệu lực**: quy cách thùng, tỷ trọng, nơi làm nằm trên định mức, không nằm trên mã.
- **Thương hiệu là bảng riêng** có khóa ngoài; mã không ghi thương hiệu là dùng chung. Khách hàng không nằm trên mã.
- **Bảng mới nối bằng id** có khóa ngoài thật; bảy bảng chứng từ cũ vẫn nối bằng chuỗi mã, không đổi.
- **Đơn vị và quy đổi** (cm và m, l và ml, kg và g) là dữ liệu trong bảng đơn vị.
- **Định mức bao bì đang chạy không bị đụng**: dữ liệu đó chưa chính thống, định mức chuẩn nhập mới vào bảng chung; không chép
  qua lại giữa hai nơi.

## Phạm vi

| Làm ở phần này | Để sau (cách bật ghi ở mục 14 của tệp 01) |
|---|---|
| Cột dùng chung trên mã: loại mã, thương hiệu, tên pháp lý, ba trạng thái, cờ quản tồn, theo lô, hạn dùng | Biến thể; một mã nhiều thương hiệu |
| Đơn vị có nhóm và hệ số quy đổi; đơn vị tồn của mã | Quy đổi nhiều đơn vị theo mã, mã vạch |
| Định mức chung: mọi mã, nhiều tầng, phiên bản, nơi làm, quy cách thùng, tỷ trọng, bên lo, hao hụt | Luồng duyệt định mức; dữ liệu định mức thuế; hàm lượng theo dòng |
| Tính chất của mã; bộ ô gán sẵn theo phân loại; người dùng tự tạo | Kiểu khoảng, chọn nhiều, liên kết, ngày |
| Mã theo nhà cung cấp, nơi gia công; cờ nơi gia công | Chính sách hao hụt theo nơi gia công |
| Pháp lý: tên pháp lý, giấy tờ có hạn, nơi được phép, thương hiệu được dùng | Luồng hóa đơn theo mã và nơi làm; duyệt nhãn theo từng nơi |
| Quyền, nhật ký xem và sửa; chỉ mục theo 16 báo cáo | Màn hình (viết sau khi cơ sở dữ liệu được duyệt) |
| Script nạp từ tệp *Quản lý nhãn mác* và *Pháp lý sản phẩm* | Nạp mã và định mức nguyên liệu, bán thành phẩm; chuyển Giá nguyên vật liệu sang bảng chung |

## Thứ tự làm

| Bước | Việc | Điều kiện bắt đầu |
|---|---|---|
| P1 | Chủ dự án duyệt ba tệp 01, 02, 03; các bên trả lời điều cần chốt ở mục 15 của tệp 01 | — |
| P2 | Lập kế hoạch làm (thư mục `plans/` của phân hệ), cấp số CR | P1 xong |
| P3 | Bảng, cột, bộ mã, migration; service ghi và bài kiểm luật ghi (nhóm A, C của tệp 03) | P2 xong |
| P4 | Quyền, nhật ký; lọc loại mã ở các đường đọc cũ của Thu mua (nhóm E, F) | P3 xong |
| P5 | Đường API đọc cho bảy truy vấn chính; đo `EXPLAIN` (nhóm D) | P3 xong |
| P6 | Script nạp, chạy trên bản sao dữ liệu dev, báo cáo lệch (nhóm B) | P3 xong; phòng chốt nguồn định mức |
| P7 | Nghiệm thu theo tệp 03, lập biên bản | P3 đến P6 xong |
| P8 | Viết phần màn hình trên cơ sở dữ liệu đã nghiệm thu | P1 xong; làm song song được từ P3 |

## Tài liệu liên quan

| Tài liệu | Dùng để |
|---|---|
| [Tài liệu chức năng Sản phẩm](../chuc-nang/11-san-pham.md) | Nguồn nghiệp vụ: 54 tính năng SX-SP |
| [Danh mục báo cáo trên Sheets](../chuc-nang/04-danh-muc-bao-cao.md) | Nguồn của tệp 02 |
| [Luồng thật của đơn](../chuc-nang/14-don-hang-gia-cong.md), mục 12 | Dòng yêu cầu sản xuất cần gì từ mã |
| [Mô hình dữ liệu sản phẩm](../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md) | Luật nền của bảng sản phẩm: mã không đổi, không bảng biến thể bên dưới, không cột giá |
| Ba thiết kế cũ của Mặt hàng: [01](../../mat-hang/tai-lieu-ky-thuat/01-thuoc-tinh-theo-phan-loai.md), [02](../../mat-hang/tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md), [03](../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) | Nguồn của các phần *để sau*; chỗ khác nhau ghi ở mục 12 của tệp 01 |
| [Kế hoạch đợt 1 nền sản phẩm](../../mat-hang/plans/261207-dot-1-nen-san-pham/plan.md) | Biến thể, quy đổi nhiều đơn vị, ô chọn mã nhanh: giữ riêng, làm sau |
| `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` | Luật tài liệu và thiết kế của cụm Sản xuất |

## Lịch sử bản

| Bản | Ngày | Đổi gì |
|---|---|---|
| 0.1 đến 0.4 | 09/12/2026 | Kế hoạch ba phần (dữ liệu, màn hình, kiểm thử) kèm bản phác HTML; bản phác bị bỏ |
| 0.5 | 09/12/2026 | Làm cơ sở dữ liệu trước; mọi mã bình đẳng; định mức chung nhiều tầng |
| 0.6, 0.7 | 09/12/2026 | Cột thời gian; nối bằng id; quy cách đóng gói; quy đổi đơn vị trên bảng đơn vị |
| 0.8 | 10/12/2026 | Dời về `doc/erp/san-xuat/san-pham/`; thương hiệu bảng riêng; nhiều bản định mức hiệu lực, tỷ trọng, quy cách thùng trên định mức; bộ ô theo phân loại; quyền và nhật ký; chỉ mục; thêm tệp báo cáo và tệp nghiệm thu |
