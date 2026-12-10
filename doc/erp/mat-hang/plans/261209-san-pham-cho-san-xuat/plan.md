# Kế hoạch: phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.7 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt phần cơ sở dữ liệu**.

Bản 0.5: chủ dự án chốt **làm xong cơ sở dữ liệu trước**, màn hình viết sau. Bản phác HTML đã bỏ. Thiết kế dữ liệu viết lại
theo nguyên tắc *mọi mã bình đẳng*: thành phẩm, bán thành phẩm, vật tư, nguyên liệu dùng cùng một bộ cột và cùng một bảng định
mức.

| Tệp | Nội dung | Trạng thái |
|---|---|---|
| `plan.md` (tệp này) | Mục đích, phạm vi, thứ tự làm | Nháp |
| [`phase-01-du-lieu.md`](phase-01-du-lieu.md) | **Cơ sở dữ liệu**: bảy nguyên tắc, 14 bảng, sơ đồ, từng cột, bộ mã, bốn trường hợp mẫu, luật kiểm, cách chuyển định mức bao bì đang chạy, cách nạp | Nháp, đang chốt |
| [`../../du-lieu/mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json) | Dữ liệu mẫu đã ánh xạ theo đúng cấu trúc bảng | Theo bản 0.7 |
| [`phase-02-man-hinh.md`](phase-02-man-hinh.md) | Màn hình | **Tạm gác**, viết lại sau khi chốt cơ sở dữ liệu |
| [`phase-03-kiem-thu.md`](phase-03-kiem-thu.md) | Kịch bản dùng thử | **Tạm gác**, viết lại cùng màn hình |

## 1. Mục đích

Dựng nền dữ liệu sản phẩm để phân hệ Sản xuất gia công dùng được và về sau nâng cấp không phải đổi lại:

1. Một mã, bất kể loại, có đủ thông tin của nó ở một chỗ: thương hiệu, tên pháp lý, hình ảnh, tính chất, mã bên nhà cung cấp.
2. Mã nào cũng có thể có **định mức** (làm ra nó cần những gì), và định mức xếp được nhiều tầng: thành phẩm cần ruột, ruột
   cần nguyên liệu.
3. Yêu cầu sản xuất chọn một mã là lấy được: tên pháp lý và tình trạng giấy tờ, quy cách thùng mặc định, các thành phần của
   định mức, nơi làm gợi ý và các nơi được phép.
4. Phân hệ Thu mua và cụm Giá nguyên vật liệu đang chạy **không đổi hành vi**.

## 2. Phạm vi của phần cơ sở dữ liệu

| Làm | Để sau (đã ghi cách bật ở phase-01 mục 11) |
|---|---|
| Tám cột dùng chung trên `tab_product`: loại mã, thương hiệu, tên pháp lý, ba trạng thái, ghi chú, lúc đổi trạng thái | Biến thể; cờ mua được, bán được |
| **Quy cách đóng gói** `tab_product_pack`: một mã nhiều quy cách, một dòng mặc định | Quy đổi nhiều đơn vị khi mua, khi bán |
| **Định mức chung** `tab_bom`, `tab_bom_line`: mọi mã, nhiều tầng, nối bằng id, có phiên bản, nơi làm, bên lo, hao hụt | Luồng duyệt định mức; định mức sổ thuế; nhiều bản hiệu lực theo nơi làm |
| **Đơn vị và quy đổi vật lý** trên `tab_unit` (cm và m, l và ml, kg và g); đơn vị tồn của mã | |
| Tính chất của mã: ba bảng | Bộ tính chất bắt buộc theo phân loại; chọn đơn vị trên ô số |
| Mã theo nhà cung cấp, nơi gia công; cờ nơi gia công trên nhà cung cấp | |
| Pháp lý: tên pháp lý, giấy tờ có hạn, nơi được phép, thương hiệu được dùng | Hợp đồng thuê tên, chi phí thuê tên |
| Hình ảnh, tệp: dùng bảng tệp đính kèm sẵn có | |
| Chuyển định mức bao bì đang chạy sang định mức chung, giữ bảng cũ làm bản chép để đọc | Chuyển truy vấn của Giá nguyên vật liệu, bỏ bảng cũ |
| Script nạp từ tệp Quản lý nhãn mác và Pháp lý sản phẩm | Nạp mã và định mức nguyên liệu, bán thành phẩm |

[Kế hoạch đợt 1 nền sản phẩm](../261207-dot-1-nen-san-pham/plan.md) (biến thể, quy đổi nhiều đơn vị, ô chọn mã nhanh) giữ
riêng, làm sau; kế hoạch này chỉ lấy của nó phần *mã theo nhà cung cấp*.

## 3. Thứ tự làm

| Bước | Việc | Điều kiện bắt đầu |
|---|---|---|
| P1 | Chốt cơ sở dữ liệu: duyệt phase-01, trả lời bảy điều cần chốt ở mục 12 của tệp đó | — |
| P2 | Bảng, cột, bộ mã, migration; bài kiểm luật ghi (không vòng lặp, một bản hiệu lực, không đổi mã) | P1 xong |
| P3 | Chuyển định mức bao bì đang có sang bảng chung; service ghi chung chép về bảng cũ | P2 xong |
| P4 | Script nạp, chạy trên bản sao dữ liệu, báo cáo lệch | P2 xong |
| P5 | Đường API đọc, ghi và đường tra cứu thẻ sản phẩm | P2 xong |
| P6 | Viết lại màn hình (phase-02) trên cơ sở dữ liệu đã chốt, rồi lập trình màn | P1 xong, chủ dự án duyệt màn |

## 4. Xong phần cơ sở dữ liệu khi

1. Chủ dự án duyệt phase-01.
2. Migration chạy được trên bản sao dữ liệu dev; bài kiểm cũ của Thu mua và Giá nguyên vật liệu xanh.
3. Nạp thử: mã hàng bất kỳ đang có đơn tra ra đủ tên pháp lý, quy cách thùng, ruột, chai, nắp, nhãn, thùng, nơi làm, khớp
   dòng tương ứng trên sheet điều phối.
4. Dựng thử được một định mức hai tầng (mã hàng → ruột → nguyên liệu) và hệ thống chặn được vòng lặp.
