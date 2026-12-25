# 05. Màn hình của phần Kho theo mô hình kho ba cấp

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.7 | 14/12/2026 | NSU209 (A1 Điều phối); Agent 2 viết bản 0.3 | Hiệu lực để lập trình. Bản 0.7 thêm D17 (phiếu kho bỏ ô chi phí kèm lần nhập) , D18 (thủ kho không thấy, không nhập tiền) và D19 (giá theo ĐMH, sửa giá ĐMH tự cập nhật phiếu kho và tồn). Bản 0.4 thêm D15 (ghi nhận nội bộ giữa kho con; chỉ vào Lỗi, Hủy mới cần phiếu chuyển dạng hủy). Viết lại theo bản phác 9 mà chủ dự án đã duyệt ngày 12/12/2026 (màu sắc, bố cục, cách bày theo bản phác) và các quyết định sau lượt rà | bao-CR-810 |

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.5, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../../san-xuat/nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-2.3 | Mục 6 (biểu mẫu phiếu), màn 9 | Phiếu nhập mua có ô **mã đơn mua Misa** và **ảnh phiếu nhập** bắt buộc; thương hiệu bắt buộc (không tự đưa về DEGO khi bỏ trống) | Thêm hai ô, đổi luật ô thương hiệu |
| KHO-7.2 | Mục 8 (câu báo) | Câu báo vượt tồn ghi số thiếu và vài giao dịch gần nhất, có liên kết mở sổ của mã | Sửa câu báo |
| KHO-6.7 | Màn 7, màn 9 | Dòng nhập giá tạm có nhãn *giá tạm*; nhắc quá hạn chưa có hóa đơn | Theo việc giá tạm ở tệp 01 |

Thay cho bản 0.2 (11/12/2026). Bản 0.2 viết theo mô hình kho cũ (kho tổng chỉ là tên gom, bốn ô cờ trên danh mục kho, công tắc dùng
sổ kho, không vẽ bản phác). Phần còn đúng của bản 0.2 được giữ ở mục 6 (biểu mẫu phiếu), mục 7 (giấy tờ in), mục 8 (câu báo), mục 9
(thao tác hằng ngày, đã viết lại theo kho con) và mục 12 (điểm tự quyết của các màn đang chạy).

Tệp này trả lời: phần Kho có **những màn nào**, mỗi màn mở từ đâu, có ô số gì và tính ra sao, lọc gì, cột nào lấy từ trường API nào,
nút nào hiện khi nào và ai được bấm. Dùng cho hai việc: ba agent lập trình làm theo, và đối chiếu màn ERP thật với bản phác.

Nguồn: bản phác [mockup-chi-tiet-kho.html](../plans/261212-mo-hinh-kho-va-man-chi-tiet/mockup-chi-tiet-kho.html) (bản phác 9, 11 màn, dữ liệu
giả); [plan.md](../plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md) bản 0.4 (mô hình mục 2, luật số mục 3, luồng hàng mục 4); hợp đồng API ở
[phase-01 mục 3](../plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-01-chia-viec-va-api.md) và [api.md mục 2](api.md); các báo cáo rà ở
[reports/](../plans/261212-mo-hinh-kho-va-man-chi-tiet/reports/ra-ma-phan-c.md). Từ ngữ theo [00](00-giai-thich-tu-ngu.md). Mã báo cáo KB01..KB14
theo [02](02-bao-cao-va-bo-loc.md); mẫu in theo [04](04-giay-to-in.md).

## Mục lục

1. [Quy ước chung](#1-quy-ước-chung)
2. [Sơ đồ menu bốn nhóm](#2-sơ-đồ-menu-bốn-nhóm)
3. [Danh sách 11 màn](#3-danh-sách-11-màn)
4. [Đợt 1: màn danh mục và màn tồn (màn 1, 2, 3, 4, 7, 8)](#4-đợt-1-màn-danh-mục-và-màn-tồn)
5. [Đợt 2: màn phiếu, nhật ký, báo cáo (màn 5, 6, 9, 10, 11)](#5-đợt-2-màn-phiếu-nhật-ký-báo-cáo)
6. [Biểu mẫu lập và sửa phiếu nháp](#6-biểu-mẫu-lập-và-sửa-phiếu-nháp)
7. [Giấy tờ in bấm ở đâu](#7-giấy-tờ-in-bấm-ở-đâu)
8. [Các câu báo trên màn](#8-các-câu-báo-trên-màn)
9. [Thao tác theo từng việc hằng ngày](#9-thao-tác-theo-từng-việc-hằng-ngày)
10. [Khác với cách làm hiện tại](#10-khác-với-cách-làm-hiện-tại)
11. [Điểm còn chờ](#11-điểm-còn-chờ)
12. [Điểm tự quyết khi lập trình](#12-điểm-tự-quyết-khi-lập-trình)

## 1. Quy ước chung

### 1.1. Ba cấp kho nói bằng lời thường

| Cấp | Người dùng hiểu là | Ví dụ |
|---|---|---|
| **Kho tổng** | Một dòng duy nhất cho cả hệ thống, cộng mọi kho lại để xem. Không lập phiếu vào Kho tổng | KHOTONG |
| **Kho vật lý** | Một địa điểm thật: nhà máy, nơi gia công, kho thương mại. Không chứa hàng trực tiếp, chỉ cộng các kho con | DEGOCT Nhà máy Dego Cần Thơ |
| **Kho con** | Một ngăn trong kho vật lý, mỗi kho con là **một cột** trong bảng tồn của kho đó. Chỉ kho con có tồn và nhận phiếu | Nguyên liệu, Bao bì, Chờ kiểm, Lỗi, Hủy của DEGOCT |
| Hai kho hệ thống | Máy tạo, không sửa, không xóa: **Đang vận chuyển** (hàng đã gửi đi, chưa nhận ở kho đến) và **Kho cảng** (hàng nhập khẩu đã nhận ở cảng, chưa chở về) | VANCHUYEN, KHOCANG |

Ví dụ: chai CHA0012 có 8.400 ở Bao bì, 150 ở Lỗi, 30 ở Hủy của DEGOCT; 2.000 ở AGRI; 1.000 đang chở từ DEGOCT sang AGRI. Tồn tại DEGOCT là
8.400 + 150 = 8.550 (Hủy không tính); Kho tổng là 8.550 + 2.000 + 1.000 = 11.550.

### 1.2. Quy ước bày

| Điểm | Quy ước |
|---|---|
| Nằm ở đâu | Phân hệ **Kho** của giao diện v2, thư mục `frontend-v2/src/modules/inventory/` |
| Căn cứ bố cục | Màu sắc, bố cục, chữ trên màn theo bản phác 9. Chỗ bản phác và quyết định sau lượt rà khác nhau thì **theo quyết định sau rà**; mỗi chỗ ghi ở mục của màn với nhãn *Khác bản phác* |
| Màu loại kho con | Dùng được xanh lá · Chờ kiểm vàng · Lỗi đỏ · Giữ hộ xanh dương nhạt · Hủy xám (cột kẻ sọc, chữ *không tính*) · kho hệ thống tím · Kho tổng chàm. Cột cộng (*Tồn tại kho*, *Kho tổng*, *Số lượng*) nền xanh nhạt, chữ đậm. Màu đặt **một chỗ**: `config/sub-warehouse-kind-style.ts`, không rải ở từng màn |
| Nhãn loại | Nhãn ngắn ở bảng (*Dùng được*, *Chờ kiểm*, *Lỗi*, *Giữ hộ*, *Hủy*); nhãn dài ở dải đầu kho con và bảng nhỏ (*Hủy, không tính*, *Giữ hộ, không tính*, *Kho hệ thống, có tính*, *Kho tổng (chỉ xem)*). Kho con cũ chưa xếp loại: nhãn *Chưa xếp loại* |
| Bảng danh sách | Dùng `DataTable`; bảng phân trang ở máy chủ thì lọc, xếp ở máy chủ (`sort_by`, `sort_dir`), ô trống xuống cuối, có khóa phụ; bảng nạp đủ dòng (cây kho, bảng nhỏ) thì lọc, xếp ở trình duyệt. Bộ lọc nằm trên đường dẫn; đổi lọc thì về trang 1; có nút *Xóa lọc* và dòng đếm *Hiện x / y* |
| Bảng rộng | Nút *Phóng to* (bảng phủ cả màn) và *Thu nhỏ*; cột đầu ghim; nút *Ẩn / hiện cột* ở bảng tồn của màn 2 |
| Số | Dấu chấm phần nghìn, dấu phẩy phần lẻ (350,5). Ô số bằng 0 **để trống**; ô không áp dụng ghi *-* (ví dụ mức chưa đặt). Ô số lớn ở thẻ số đầu màn viết gọn: *1,86 tỷ* |
| Không tự tính lại | Giao diện **chỉ bày số máy chủ trả** (`on_hand_qty`, `short_qty`...), không cộng trừ. Câu chú thích giải thích công thức phải khớp plan mục 3.1 |
| Tiền | Cột tiền, ô số tiền, khối tiền **chỉ hiện với người có `stock_value.read`**: máy chủ trả `null` cho mọi trường tiền khi thiếu quyền, giao diện bỏ hẳn cột và **không cho xếp** theo cột đó (khóa tiền trên đường dẫn bị bỏ). Dòng gộp nhiều công ty (màn 3, 7, 8) chỉ có tiền khi người xem được xem tiền **mọi** công ty trong dòng; không thì ô để trống và chú thích dưới bảng ghi *Ô giá trị để trống: dòng gộp nhiều công ty mà bạn chỉ được xem tiền một phần* (plan 3.2). Giữ hộ không mang giá |
| Bấm để lần ngược | Bấm **mã** mở màn 7 (đúng kho của màn đang xem); bấm **số** mở sổ giao dịch KB02 lọc sẵn đúng kho, kho con, mã, thương hiệu; bấm **số phiếu** mở phiếu; bấm **chứng từ gốc** mở ĐMH, yêu cầu sản xuất... |
| Từ ngữ cố định | *Đang vận chuyển* (không viết *đang đi*), *Đang tới*, *Thiếu so với mức*, *ĐMH đang về* (chưa tính vào tồn), *Cần đặt thêm* (chỉ ở báo cáo đề xuất đặt), *Tồn tại kho*, *Kho tổng* |
| Cờ kỹ thuật không lên màn | Không có ô nào cho `is_group`, `is_defect`, `uses_stock_ledger`, `counted`, `is_system`, tình trạng hàng chọn tay. Máy suy ra và hiện bằng chữ xám hoặc nhãn (*tính vào kho tổng: Có*, *Chưa bật sổ*) |
| Ba bước | Việc hằng ngày không quá ba bước: mở, bấm, xác nhận |
| Hộp thoại | Xác nhận, hủy, cảnh báo dùng hộp thoại chung của hệ thống; không dùng hộp hỏi của trình duyệt |
| Điện thoại | Bảng tồn và danh sách phiếu xem được dạng thẻ (mỗi dòng một thẻ *nhãn: giá trị*, bỏ ô trống); lập phiếu, sửa kho làm trên máy tính |

### 1.3. Khóa quyền dùng trong phần Kho

| Khóa | Mở được gì |
|---|---|
| `warehouse.read` · `create` · `write` · `delete` | Danh mục kho (màn 1), xem thông tin kho (màn 2 phần thẻ); thêm kho, kho con; sửa; xóa kho con chưa có phiếu |
| `stock.read` | Số tồn ở màn 1 (cột số mã), màn 2 (bảng tồn), 3, 7, 8; báo cáo kho |
| `stock_value.read` | Mọi cột, ô số, khối tiền |
| `stock.export` | Nút *Xuất Excel* của màn tồn và báo cáo |
| `stock_doc.read` · `create` · `write` · `approve` · `cancel` · `delete` · `print` | Danh sách phiếu, chi tiết phiếu, lập, sửa nháp, xác nhận, hủy, xóa nháp, in |
| `stock.approve` | Ghi lùi quá số ngày cấu hình (mặc định 7 ngày) |
| `goods_receipt.read` / `write` | Màn *Nhận hàng theo ĐMH* (thủ kho) |
| `role.read` / `role.write` | Xem, gán, gỡ thủ kho của kho vật lý (màn 4) |
| `purchase_order.read` + `payment_request.read` + `stock_value.read` | Khối *Đơn mua hàng có mã này* ở màn 7 |

Phạm vi dữ liệu: tồn và phiếu lọc theo **công ty của dòng tồn / phiếu** (phạm vi `stock`, `stock_doc`). Thủ kho được gán theo **kho vật
lý** và thấy mọi kho con của kho đó; thủ kho kho đến được nhận phiếu gửi có kho đích là kho mình (plan mục 6, N11).

## 2. Sơ đồ menu bốn nhóm

Theo bản phác 9 và plan mục 5. Cột *Trên ERP* đối chiếu `frontend-v2/src/modules/inventory/routes.tsx` trên `origin/erp-v2` ngày 14/12/2026.

```
Kho
├── Việc hằng ngày
│   ├── Nhận hàng theo ĐMH        (số đơn chờ nhận)
│   ├── Phiếu kho                 (số phiếu nháp)           màn 5 → màn 6, 9
│   └── Hàng đang vận chuyển      (số phiếu, nền đỏ)        màn 5 lọc sẵn thẻ Đang vận chuyển
├── Tồn kho
│   ├── Kho tổng                                            màn 3
│   └── Tồn kho                                             màn 8 → màn 7 (mục ẩn, sáng mục Tồn kho)
├── Kiểm soát
│   ├── Kiểm kê                   (chữ xám: chưa phác)
│   ├── Chốt sổ tháng             (chữ xám: chưa phác)
│   ├── Báo cáo kho                                         màn 11
│   └── Nhật ký kho                                         màn 10
└── Thiết lập
    └── Danh mục kho                                        màn 1 → màn 2, hộp màn 4
```

| Mục menu | Nhóm | Khóa | Trên ERP ngày 14/12 | Việc phải làm |
|---|---|---|---|---|
| Nhận hàng theo ĐMH | Việc hằng ngày | `goods_receipt` | **Có** (`/inventory/receiving`), đang ở nhóm *Kho sản xuất* | Dời nhóm; sửa ô kho nhận theo kho con mặc định (cụm b) |
| Phiếu kho | Việc hằng ngày | `stock_doc` | **Có bản cũ** (`/inventory/docs`, danh sách M1 của bản 0.2) | Dời nhóm; làm lại theo màn 5 ở đợt 2 |
| Hàng đang vận chuyển | Việc hằng ngày | `stock_doc` | **Chưa** | Mục mới mở màn 5 với thẻ *Đang vận chuyển*; cần chuyển hai bước (cụm c) |
| Kho tổng | Tồn kho | `stock` | **Có** (`/inventory/total`) | Dời nhóm |
| Tồn kho | Tồn kho | `stock` | **Có** (`/inventory/lookup`; đường cũ `/inventory/production-stock` chuyển hướng về đây, giữ `q`) | Dời nhóm |
| Kiểm kê | Kiểm soát | `stock_doc` | **Chưa**, chưa phác (plan mục 10) | Hiện chữ xám, không bấm được, ghi chú *Chưa có* |
| Chốt sổ tháng | Kiểm soát | `stock.approve` | **Chưa**, chưa phác | Như trên. Chốt theo công ty (plan mục 6) |
| Báo cáo kho | Kiểm soát | `stock` | **Có bản cũ** (`/inventory/reports`, trang thẻ) | Làm lại theo màn 11 ở đợt 2 |
| Nhật ký kho | Kiểm soát | chờ chốt (mục 11, D13) | **Chưa** | Màn 10, đợt 2 |
| Danh mục kho | Thiết lập | `warehouse` | **Có**: `/inventory/warehouses` và `/:id` đã nối màn 1, 2 mới (`pages/warehouse-site-*.tsx`), hộp màn 4; màn cũ đã gỡ | Phần gán thủ kho của màn 4 chờ cụm (b) |
| Sổ giao dịch | (đang ở nhóm *Kho sản xuất*) | `stock` | **Có** (`/inventory/ledger` = báo cáo KB02) | Bản phác không có mục này: xem mục 11, D1 |
| Tổng quan, Tồn kho (nhóm *Tồn theo Thu mua*) | | `inventory` | **Có** | **Bỏ khỏi menu** (plan mục 6); giữ đường để link cũ không chết, tới khi làm thiết kế 04 |

Số đếm trên ba mục *Việc hằng ngày* là đợt 2 và cần đường đếm riêng (chưa có trong hợp đồng). Chưa có đường thì không hiện số, không
hiện số 0.

## 3. Danh sách 11 màn

Số màn theo bản phác 9 và plan mục 5. *Đợt* theo phase-01 mục 1: đợt 1 là phần B (màn 1, 2, 4) và phần C (màn 3, 7, 8); đợt 2 là
phần D (màn 5, 6, 9, 10, 11). *Trạng thái* tính tới `origin/erp-v2` ngày 14/12/2026.

| # | Màn | Đường dẫn | Ai dùng | Khóa quyền mở | Đợt | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | Danh mục kho | `/inventory/warehouses` | Quản trị kho, điều phối, thủ kho | `warehouse.read` (cột số mã cần thêm `stock.read`) | 1 | **Có**: đã nối đường, màn cũ đã gỡ (phần B) |
| 2 | Chi tiết kho vật lý | `/inventory/warehouses/:id` | Thủ kho, điều phối, kế toán | `warehouse.read`; bảng tồn cần `stock.read` | 1 | **Có**: đã nối đường; nút *Kiểm xong* ẩn tới khi máy chủ có đường `qc-done` (cụm c) |
| 3 | Kho tổng | `/inventory/total` | Quản lý sản xuất, kế hoạch, kế toán | `stock.read` | 1 | **Có**: giao diện nối API thật, qua rà vòng 2 phần C; chờ soát trên trình duyệt với dữ liệu thật |
| 4 | Thêm / sửa kho và kho con | Hộp thoại, mở từ màn 1 (*+ Thêm kho*, *Sửa*) và màn 2 (*Sửa kho*, *Sửa kho con*) | Quản trị kho | `warehouse.create` / `warehouse.write`; phần thủ kho `role.read` / `role.write` | 1 | **Có** (`site-form-dialog.tsx`, `sub-warehouse-editor.tsx`); phần gán thủ kho chưa có (cụm b) |
| 5 | Danh sách phiếu kho | `/inventory/docs` | Điều phối, thủ kho, kế toán | `stock_doc.read` | 2 | **Có bản cũ** (M1 bản 0.2); bố cục bản phác **chưa** |
| 6 | Chi tiết phiếu chuyển | `/inventory/docs/:id` (phiếu chuyển) | Thủ kho kho đi, thủ kho kho đến | `stock_doc.read`; nhận hàng cần `stock_doc.create` + `approve` | 2 | **Chưa** (đang dùng chung biểu mẫu M2 cũ; đường *Nhận hàng* chưa có) |
| 7 | Chi tiết một mã | `/inventory/items/:code` (`?site_id=` là kho vật lý, bỏ trống là Kho tổng) | Mọi người có quyền xem tồn | `stock.read`; khối ĐMH cần thêm quyền ở mục 1.3 | 1 | **Có**: còn hai điểm chờ máy chủ (thứ tự sổ, mục 4.5) |
| 8 | Tồn kho | `/inventory/lookup` | Mọi bộ phận được cấp | `stock.read` | 1 | **Có** |
| 9 | Chi tiết phiếu nhập | `/inventory/docs/:id` (phiếu nhập) | Thủ kho, thu mua, kế toán | `stock_doc.read` | 2 | **Chưa** (đang dùng chung biểu mẫu M2 cũ) |
| 10 | Nhật ký kho | `/inventory/log` (đề xuất) | Quản lý kho; thủ kho xem kho mình | chờ chốt (D13) | 2 | **Chưa** |
| 11 | Báo cáo kho | `/inventory/reports`, `/inventory/reports/:mã` | Quản lý sản xuất, kế toán, kinh doanh | `stock.read`; xuất `stock.export` | 2 | **Có bản cũ** (trang thẻ, báo cáo KB01..KB16); bố cục bản phác **chưa** |

Ngoài 11 màn: *Nhận hàng theo ĐMH* (màn thủ kho, [chuc-nang/03](../chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md), đã có), biểu mẫu lập và sửa
phiếu nháp (mục 6, đã có), trang in phiếu `/inventory/docs/:id/print` (mục 7).

## 4. Đợt 1: màn danh mục và màn tồn

### 4.1. Màn 1. Danh mục kho

**Mục đích.** Nhìn một bảng là biết có những kho nào, kho ở đâu, chia những ngăn nào, bao nhiêu mã còn hàng, bao nhiêu mã thiếu. Thay
màn danh mục kho cũ (danh sách phẳng có bốn ô cờ). **Mở từ:** menu *Thiết lập › Danh mục kho*; đường mảnh *Danh mục kho* ở màn 2, 3, 7.

**Đầu màn.** Tiêu đề *Danh mục kho*. Nút *Xuất Excel* (chờ đường xuất, D2; chưa có thì ẩn) và nút chính **+ Thêm kho** (`warehouse.create`,
mở màn 4 trống).

**Bộ lọc** (lọc ở trình duyệt vì cây nạp đủ một lần):

| Ô | Giá trị | Mặc định |
|---|---|---|
| Tìm | Mã, tên, mã liên kết, địa chỉ (chữ gợi ý *Tìm mã, tên, mã liên kết, địa chỉ...*); tìm cả mã, tên kho con | trống |
| Loại địa điểm | Tất cả · Nhà máy · Nơi gia công · Thương mại · Kho hệ thống | Tất cả |
| Công ty | Tất cả · từng công ty | Tất cả |
| Tỉnh / thành | Tất cả · các tỉnh có trong dữ liệu | Tất cả |
| Trạng thái | Đang dùng · Ngừng dùng · Mọi trạng thái | **Đang dùng** |
| Ô tích | *Chỉ kho có mã thiếu* | tắt |

Dòng Kho tổng **ghim đầu**, hai kho hệ thống **ghim cuối**; bộ lọc không ẩn ba dòng này.

**Cột** (nguồn `GET /api/stock/warehouse-tree`: `total`, `sites[]`, `system_sites[]`, mỗi dòng là `SiteOut`):

| Cột | Nguồn | Cách bày |
|---|---|---|
| Kho | `code`, `name` | Mã in đậm rồi tên. Kho tổng nền chàm nhạt |
| Loại địa điểm | `warehouse_type_label`; `kind` | Kho tổng: nhãn chàm *Kho tổng (chỉ xem)*. Kho hệ thống: nhãn tím *Hệ thống* |
| Công ty | `company_name` | Kho tổng, kho hệ thống: *Tất cả* |
| Kho con (cột tồn) | `subs[]` theo `sort_order`: `name`, `sub_kind`, `is_active`, `uses_stock_ledger` | Một nhãn màu mỗi kho con, đúng thứ tự cột ở màn 2. Kho con ngừng dùng nhãn xám; kho ngừng dùng thêm nhãn *Ngừng dùng*; kho con chưa chuyển dữ liệu nhãn *Chưa bật sổ*. Kho tổng, kho hệ thống: một câu xám giải thích (chép lời bản phác) |
| Mã còn hàng | `item_count` | Số |
| Mã thiếu | `short_count` | Đỏ khi lớn hơn 0; kho hệ thống ghi *-* |
| (không có cột thao tác, D16) | | Bấm dòng: kho vật lý mở màn 2; Kho tổng mở màn 3; kho hệ thống mở màn 2 chỉ xem (D3). *Sửa kho* (`warehouse.write`) nằm ở màn 2 |

Không có cột tiền trên bản phác; trường `value` của `SiteOut` chưa dùng ở màn này.

Chú thích dưới bảng: *Mỗi kho vật lý tự đặt các kho con của mình; mỗi kho con là một cột trong bảng tồn của kho đó. Loại của kho con quyết
định có tính vào kho tổng hay không. Hai kho hệ thống Kho cảng và Đang vận chuyển do máy tạo, đều tính vào kho tổng.*

**Trống và lỗi.** Chưa có kho: *Chưa có kho nào.* Lọc không ra: *Không có kho nào khớp bộ lọc.* Lỗi tải: *Không tải được danh mục kho.* kèm
nút *Thử lại*. Người có `warehouse.read` mà không có `stock.read`: hai cột số mã **để trống** (máy chủ phải trả `null`, rà cụm a G3; chờ
máy chủ).

**Đường API.** `GET /api/stock/warehouse-tree`.

**Quyết định sau rà.** Đường cũ `POST /api/warehouses` **không tạo kho mới nữa**: tạo kho chỉ qua màn 4 (`POST /api/stock/sites`), để mọi kho
mới đúng ba cấp và có kho con theo mẫu (rà cụm a C5, N-d). Kho cũ chưa xếp vào kho vật lý nào (cấp 2 không cha) hiện ở đâu: D4.

### 4.2. Màn 2. Chi tiết kho vật lý

**Mục đích.** Thủ kho mở kho của mình, thấy ngay mỗi mã có bao nhiêu ở từng ngăn, bao nhiêu dùng được, thiếu so với mức bao nhiêu, đáng bao
nhiêu tiền; chọn một kho con để làm việc với riêng kho con đó. **Mở từ:** nút *Xem* ở màn 1; liên kết tên kho ở màn 7, 9.

**Đầu màn.** Đường mảnh *Danh mục kho / DEGOCT*. Tiêu đề là tên kho, kèm nhãn loại địa điểm và nhãn *Đang dùng* / *Ngừng dùng*. Nút:

| Nút | Hiện khi | Quyền | Làm gì |
|---|---|---|---|
| Sửa kho | Kho vật lý thường | `warehouse.write` | Mở màn 4 |
| **Lập phiếu ▾** (nút chính) | Kho đang dùng, không phải kho hệ thống | `stock_doc.create` | Thả xuống *Nhập · Xuất · Chuyển · Điều chỉnh*; mở biểu mẫu phiếu (mục 6) với kho đi là **kho con Dùng được đầu tiên** của kho này, đổi được (rà vai thủ kho G8). Đang chọn một kho con thì điền kho con đó |

**Ba thẻ** (nguồn `SiteOut` trong `GET /api/stock/sites/{id}/matrix` → `site`):

| Thẻ | Ô |
|---|---|
| Thông tin chung | Mã kho · Tên kho · Loại địa điểm · Công ty · Nhà cung cấp gia công (chỉ Nơi gia công) · Mã kho kế toán · Mã liên kết |
| Địa chỉ và liên hệ | Địa chỉ · Phường / xã · Tỉnh / thành · Người nhận hàng · Điện thoại · Email · Giờ nhận hàng · Ghi chú giao hàng (`note`). Ô trống ghi *-* |
| Kho con của kho này | Bảng nhỏ: Kho con (tên là liên kết, bấm thì chọn kho con đó ở bảng dưới) · Loại (nhãn) · Số mã (`item_count`). Nút *Sửa kho con* (`warehouse.write`) mở màn 4 cuộn tới phần kho con. Chú thích: *Bấm tên kho con để xem riêng tồn của kho con đó. Mỗi kho con cũng là một cột ở bảng tồn bên dưới, đúng thứ tự này.* |

*Khác bản phác:* bản phác ghi mã liên kết *NL_DEGO, VTBB_DEGO* ở kho vật lý. Sau rà (N12, plan 2.1) mã liên kết và mã kho kế toán của từng
ngăn đặt ở **kho con** (trống thì lấy của kho vật lý). Thẻ *Thông tin chung* chỉ hiện mã của chính kho vật lý.

**Sáu ô số** (nguồn `kpi` kiểu `SiteKpi`; cách tính plan mục 3.1, cột *Kho vật lý*):

| Ô | Trường | Màu | Ví dụ |
|---|---|---|---|
| Mã còn hàng tại kho | `items_in_stock` | thường | 212 |
| Mã dưới mức tối thiểu của kho này (so với mức đặt cho kho này) | `short_items` | đỏ | 7 |
| Mã có hàng lỗi / đang chờ kiểm | `defect_items` / `pending_qc_items` | cam | 3 / 1 |
| Phiếu chuyển đang tới kho này | `arriving_docs` | thường | 2 |
| Lần giao ĐMH đang về | chưa có trường (D5) | thường | 3 |
| Giá trị tồn tại kho (không gồm Hủy) | `value`; chỉ có `stock_value.read` | thường | 1,86 tỷ |

**Khối *Tồn tại kho này*.** Hàng nút chọn: *Tất cả kho con* (mặc định) rồi mỗi kho con một nút theo `sort_order`. Bộ lọc dưới hàng nút:

| Ô | Tham số | Mặc định |
|---|---|---|
| Tìm mã, tên hàng | `q` | trống |
| Loại mã | `item_role` (số `ItemRole`: 0 Chưa phân loại, 1 Vật tư bao bì, 2 Nguyên liệu, 3 Bán thành phẩm, 4 Thành phẩm, 5 Phí, dịch vụ; gửi được cả 0) | Tất cả |
| Phân loại hàng | `item_group` (chữ, lấy từ danh mục Phân loại hàng; so không phân biệt hoa thường; ô ẩn khi danh mục rỗng hoặc thiếu quyền `item_group.read`) | Tất cả |
| Thương hiệu | `brand_id`; mục *Dùng chung* gửi `0` | Tất cả |
| *Chỉ mã thiếu* · *Chỉ mã có lỗi* · *Chỉ mã chờ kiểm* · *Chỉ mã đang có hàng về* | `short`, `defect`, `pending_qc`, `incoming` | tắt |

Bên phải: *Xóa lọc*, *Ẩn / hiện cột*, *Xuất Excel* (`stock.export`, chờ đường xuất, D2), *Phóng to*.

**Bảng khi chọn *Tất cả kho con*** (dòng `SiteMatrixRow`, mỗi mã + thương hiệu một dòng; cột kho con lấy từ `subs[]`):

| Cột | Nguồn | Ghi chú |
|---|---|---|
| Mã | `product_code` | Liên kết màn 7 với `site_id` là kho này |
| Tên hàng · Thương hiệu · ĐVT | `product_name`, `brand_name` (trống ghi *Chưa có thương hiệu*, máy chủ trả sẵn chữ này từ 14/12), `unit_name` | |
| Mỗi kho con một cột (trừ Hủy, Giữ hộ) | `by_sub["<sub_id>"]` | Tiêu đề là tên kho con gạch chân, dòng nhỏ là mã kho con; bấm tiêu đề thì chọn kho con đó. Cột Lỗi chữ đỏ |
| **Tồn tại kho** (dòng nhỏ *không gồm Hủy*) | `on_hand_qty` | Nền xanh nhạt, đậm. = Dùng được + Chờ kiểm + Lỗi |
| Giá bình quân | `avg_cost` | Cần `stock_value.read` |
| Giá trị tồn | `value` | Cần `stock_value.read` |
| Hủy (dòng nhỏ *không tính*) | `scrap_qty` | Cột kẻ sọc xám; bấm tiêu đề chọn kho con Hủy |
| Giữ hộ (dòng nhỏ *không tính*) | `held_qty` | Chỉ hiện khi kho có kho con Giữ hộ; kẻ sọc như Hủy |
| Đang tới | `arriving_qty` | *Khác bản phác:* bản phác ghi *Đang chuyển tới* và đặt 1.000 của CHA0012 ở cột này dù phiếu đi **ra** khỏi DEGOCT. Theo plan 3.1: chỉ hàng thường của phiếu gửi **tới** kho này chưa nhận + Kho cảng › Hàng về cảng có kho đích là kho này. CHA0012 ở DEGOCT: 0 |
| ĐMH đang về | `incoming_qty` | Chỉ để xem, không cộng |
| Mức tối thiểu | `min_qty` | `null` ghi *-* |
| Tình trạng | `short_qty`, `min_qty`, số Chờ kiểm | Nhãn đỏ *Thiếu 1.600* khi `short_qty` > 0; nhãn xanh *Đủ* khi bằng 0 (kể cả mức đặt bằng 0); chữ xám *Chưa đặt mức* khi `min_qty` là `null`; nhãn vàng *Chờ kiểm, chưa dùng được* khi mã chỉ có hàng ở Chờ kiểm |

Ví dụ: CHA0012 có Bao bì 8.400, Lỗi 150, Hủy 30; Tồn tại kho 8.550; giá bình quân 2.950; giá trị 25.222.500; mức 10.000; thiếu so với mức
10.000 − (8.400 + 0) = 1.600.

Chú thích dưới bảng (sửa lời bản phác theo plan 3.1): *Mỗi cột giữa là một kho con của kho này. Cột Tồn tại kho cộng mọi kho con trừ Hủy và
Giữ hộ. Hàng Chờ kiểm và Lỗi có tính vào tồn nhưng không dùng được, không bù cho thiếu. Thiếu so với mức = mức tối thiểu − (dùng được + đang
tới). Đang tới và ĐMH đang về chỉ để xem, chưa nằm trong kho. Bấm số để mở sổ giao dịch của ô đó.*

**Khi chọn một kho con** (`sub_id=`; dòng `SubStockRow`). Dải đầu nền xanh nhạt: tên kho con, *Mã kho con <mã>*, nhãn loại dài, *N mã đang có
hàng*, nút *Mở sổ giao dịch của kho con* (KB02 lọc kho con). Thêm nút theo loại:

| Loại kho con | Nút | Quyền | Làm gì |
|---|---|---|---|
| Chờ kiểm | **Kiểm xong: chuyển sang kho dùng được hoặc Lỗi** | `stock_doc.create` + `stock_doc.approve` | Mở hộp *Kiểm xong* (mục 9, việc 4): mỗi dòng ô *đạt* (mặc định bằng hết) và ô *không đạt*; gọi `POST /api/stock/subs/{id}/qc-done` (cụm c, chưa có đường) |
| Lỗi, Hủy | *Lập phiếu chuyển ra* | `stock_doc.create` | Lỗi: ra kho con khác cùng kho vật lý là **ghi nhận nội bộ** (D15), sang Hủy là phiếu chuyển dạng hủy, sang kho vật lý khác là chuyển hai bước. Hủy chỉ xuất hủy tại chỗ (plan 2.2) |

Bảng kho con:

| Cột | Nguồn | Ghi chú |
|---|---|---|
| Mã · Tên hàng · Thương hiệu · ĐVT | như trên | |
| Lô | `lot_code` | Hiện khi có ít nhất một dòng có lô |
| Chủ hàng | `owner_type` | Chỉ ở kho con Giữ hộ |
| **Số lượng** | `qty` | Nền xanh nhạt |
| Giá bình quân · Giá trị | `avg_cost`, `value` | Cần `stock_value.read`; kho con Hủy cột giá trị kẻ sọc; Giữ hộ ghi *-* |
| Lần nhập gần nhất | `last_in_date` | Ở Chờ kiểm, Lỗi, Hủy đổi tiêu đề thành *Vào kho con này lúc · phiếu · lý do*; máy chủ hiện chỉ trả ngày (D6) |
| Lần xuất gần nhất | `last_out_date` | |
| Mức tối thiểu · Tình trạng | theo dòng mã | Ở Lỗi, Hủy: *Chờ xử lý* / *Chờ tiêu hủy* |
| (thao tác) | | Nút *Sổ giao dịch* mở KB02 lọc kho con và mã |

Ô lọc ở cách xem kho con: `short=1` giữ mã thiếu so với mức của kho vật lý, `defect=1` giữ dòng lỗi, `pending_qc=1` giữ dòng chờ kiểm
(api.md mục 2).

**Trống và lỗi.** Kho chưa có tồn: *Kho này chưa có tồn nào.* Kho con trống: *Kho con này chưa có hàng.* Lọc không ra: *Không có mã nào khớp bộ
lọc.* Người thiếu `stock.read`: ba thẻ vẫn hiện, khối tồn thay bằng câu *Bạn chưa được xem tồn kho.*

**Đường API.** `GET /api/stock/sites/{id}/matrix` (thêm `sub_id`, `page`, `page_size`, `sort_by`, `sort_dir` và các ô lọc); *Kiểm xong*
`POST /api/stock/subs/{id}/qc-done` (cụm c).

### 4.3. Màn 3. Kho tổng

**Mục đích.** Người lập kế hoạch và kế toán xem mỗi mã đang nằm ở kho nào, cả hệ thống có bao nhiêu, thiếu so với mức bao nhiêu, hàng nào
đang trên đường. **Mở từ:** menu *Tồn kho › Kho tổng*; nút *Xem* của dòng Kho tổng ở màn 1; đường mảnh ở màn 7.

**Đầu màn.** Đường mảnh *Danh mục kho / KHOTONG*. Tiêu đề *Kho tổng* kèm nhãn chàm *Kho tổng (chỉ xem)* (*khác bản phác*: bản phác ghi *Kho
định danh, chỉ xem*, đổi theo rà phần C gợi ý 4). Nút *Xuất Excel* (chờ đường xuất, D2), *Phóng to*. Câu dưới tiêu đề: *Kho tổng = mọi kho vật
lý + Kho cảng + hàng đang vận chuyển. Hàng lỗi và hàng chờ kiểm vẫn tính. Kho con Hủy và Giữ hộ không tính. Không lập phiếu vào kho tổng.*

**Năm ô số** (`kpi` kiểu `TotalKpi`; plan 3.1 cột *Kho tổng*):

| Ô | Trường | Màu |
|---|---|---|
| Mã còn hàng trong kho tổng | `items_in_stock` | thường |
| Giá trị tồn (không gồm Hủy) | `total_value` ($) | thường |
| Trong đó hàng lỗi (N mã) | `defect_value` ($), `defect_items` | cam |
| Mã dưới mức tối thiểu của kho tổng (so với mức đặt cho Kho tổng, không phải mức của từng kho) | `short_items` | đỏ |
| Phiếu đang vận chuyển, N phiếu quá 7 ngày | `transit_docs`, `transit_late_docs` | thường |

**Bộ lọc** (bảng *Tồn theo kho*):

| Ô | Tham số | Mặc định |
|---|---|---|
| Tìm mã, tên hàng | `q` | trống |
| Loại mã · Phân loại hàng · Thương hiệu | `item_role`, `item_group`, `brand_id` (*Dùng chung* = `0`); hai ô đầu như màn 2 | Tất cả |
| Có hàng ở kho | `site_id` (danh sách từ `sites[]`, gồm Kho cảng, Đang vận chuyển) | Tất cả |
| Công ty | `company_id` (`0` hợp lệ) | Tất cả. *Khác bản phác*: bản phác không có ô này; thêm theo plan 3.2 (N8) |
| *Chỉ mã thiếu* · *Chỉ mã có lỗi* | `short`, `defect` | tắt |

Ô *Loại kho con* (`sub_kind`) cũ đã bỏ (rút gọn kho con, bản phác 16/12 khung 2): Kho tổng không lọc theo ngăn; đường dẫn cũ còn `sub_kind` thì màn bỏ tham số đó. Tham số `product_group` cũ máy chủ không nhận nữa.

**Cột** (`GET /api/stock/total-matrix`, dòng `TotalMatrixRow`; cột kho lấy từ `sites[]`):

| Cột | Nguồn | Ghi chú |
|---|---|---|
| Mã | `product_code` | Mũi tên ▸ mở dòng; bấm mã mở màn 7 phạm vi Kho tổng |
| Tên hàng · Thương hiệu · ĐVT | | |
| Mỗi kho vật lý một cột | `by_site["<id>"]` | Tồn tại kho của kho đó (không gồm Hủy, Giữ hộ) |
| Đang vận chuyển | `transit_qty` | |
| Kho cảng | `port_qty` | |
| **Kho tổng** | `total_qty` | Nền xanh nhạt, đậm |
| Giá trị | `total_value` | `stock_value.read`; dòng gộp nhiều công ty theo luật mục 1.2 |
| Lỗi (số lượng) | `defect_qty` | Chữ đỏ. Đặt tên *(số lượng)* để khỏi đọc nhầm thành tiền (G1) |
| Hủy (*không tính*) | `scrap_qty` | Kẻ sọc |
| ĐMH đang về (*chưa tính*) | `incoming_qty` | |
| Mức tối thiểu · Tình trạng | `min_qty`, `short_qty` | Như màn 2 |

**Mở một dòng** (`GET /api/stock/total-matrix/expand?product_code=&brand_id=&company_id=`; luôn gửi `brand_id`, dòng dùng chung gửi `0`, gửi
`company_id` của bộ lọc). Dưới dòng hiện các dòng nhỏ nền xám:

- mỗi kho con có hàng một dòng **mang số**: *Dego CT › Bao bì 8.400 · Lỗi 150 · (Hủy 30)*;
- dòng kho con *Đang vận chuyển › Hàng đang đi đường* **mang số** đang vận chuyển;
- dưới dòng đó, mỗi phiếu tạo nên số ấy là một **dòng chi tiết** thụt vào, chữ xám, **không cộng thêm**: *PCK00041 Dego CT → Agri, xuất 10/12*.

*Khác bản phác:* bản phác ghi phiếu như một dòng số (*Vận chuyển › PCK00041...*). Theo rà phần C (vòng 2, M1) và api.md: dòng kho con mang số,
phiếu chỉ là chi tiết, để người đọc cộng cột không ra hai lần.

Chú thích dưới bảng (lời bản phác, thêm một câu): *... ĐMH đang về chỉ ghi lại để theo dõi, chưa cộng vào kho tổng; hàng vào tới kho nào mới
tính cho kho đó. Thiếu so với mức = mức − (dùng được + đang tới); hàng lỗi đang đi và hàng chờ thông quan không bù.* Kèm ghi chú tiền dòng gộp.

**Bảng *Đang vận chuyển*** (`GET /api/stock/transit-docs?late_days=7&only_late=&company_id=`): Phiếu chuyển (`code`, liên kết màn 6) · Từ kho
(`from_name`) · Đến kho (`to_name`) · Ngày xuất (`shipped_at`) · Số mã (`item_count`) · Số ngày (`days`; `is_late` thì nhãn đỏ *10 ngày*) · nút
*Mở phiếu*. Ô tích *Chỉ quá 7 ngày* (`only_late=1`). Lọc công ty theo bộ lọc trên.

**Trống và lỗi.** *Không có mã nào khớp bộ lọc.* / *Chưa có tồn nào.* Bảng phiếu trống: *Không có phiếu nào đang vận chuyển.*

### 4.4. Màn 4. Thêm / sửa kho và kho con

**Mục đích.** Tạo một kho vật lý mới thì máy tạo sẵn kho con theo mẫu; sửa thông tin, địa chỉ; thêm, đổi tên, đổi thứ tự, ngừng dùng kho con;
khai kho con nhận phân loại hàng nào; gán thủ kho. **Mở từ:** *+ Thêm kho*, *Sửa* ở màn 1; *Sửa kho*, *Sửa kho con* ở màn 2. Hộp thoại rộng
(bản phác 820 điểm ảnh), cuộn trong hộp.

**Đầu hộp.** Tiêu đề *Thêm kho* hoặc *Sửa kho: <tên>*. Không có nút *Xóa kho* (D7): kho vật lý chỉ ngừng dùng, bằng công tắc *Đang dùng*
ở cuối hộp *Sửa kho*.

**Phần *Thông tin kho*** (vào `SiteCreate` / `SiteUpdate`):

| Ô | Trường | Luật |
|---|---|---|
| Mã kho | `code` | Bắt buộc khi tạo; chữ không dấu và số viết liền; **khóa sau khi tạo** (ghi xám *khóa sau khi tạo*) |
| Tên kho | `name` | Bắt buộc |
| Loại địa điểm | `warehouse_type` 1..3 | Nhà máy · Nơi gia công · Thương mại. Chọn khi tạo; khóa khi sửa (`SiteUpdate` không có trường này) |
| Công ty | `company_id` | Kho con chép công ty của kho vật lý. Khóa khi kho con đã có phiếu (máy chủ trả 400) |
| Mã kho kế toán | `misa_code` | |
| Mã liên kết | `alias` | Mã cũ, tên gọi khác, cách nhau dấu phẩy |
| Nhà cung cấp gia công | `supplier_id` | Chỉ hiện và bắt buộc khi loại là Nơi gia công |
| Mẫu kho con | | Chữ xám *Theo loại địa điểm (chỉ dùng lúc tạo kho)*; khi tạo, đổi loại địa điểm thì bảng kho con bên dưới điền lại theo mẫu |

**Phần *Địa chỉ và liên hệ*:** Địa chỉ (cả dòng) · Phường / xã · Tỉnh / thành · Người nhận hàng · Điện thoại · Email (sai dạng: *Email chưa đúng
dạng, ví dụ kho@dego.vn.*) · Giờ nhận hàng · Ghi chú giao hàng (`note`, cả dòng; chữ xám *Hiện cho nhà cung cấp và tài xế khi giao tới kho
này.*).

**Phần *Kho con (mỗi kho con là một cột tồn của kho này)*:**

| Cột | Trường | Luật |
|---|---|---|
| Thứ tự | `sort_order` | Kéo thả (dấu ↕) |
| Tên cột | `name` | Bắt buộc |
| Mã kho con | `code` | Trống thì máy gợi ý: mã kho + `Q` chờ kiểm, `L` lỗi, `H` hủy, `G` giữ hộ; **khóa khi kho con đã có phiếu** (`has_docs`) |
| Loại | `sub_kind` 1..5 | Ô chọn; **khóa khi đã có phiếu** (*khác bản phác*: bản phác cho chọn ▾ ở mọi dòng; sau rà N4 thì khóa) |
| Nhận phân loại hàng | `item_group_ids` | Chọn nhiều (ví dụ Bao bì nhận Chai, Nắp, Nhãn, Thùng). Cột thêm theo plan 2.3 (M1), bản phác chưa vẽ. Một phân loại khai ở hai kho con thì máy lấy kho con đứng trước |
| Tính vào kho tổng | `counted` | Chữ xám *Có* / *Không*, máy suy từ loại, không sửa được (G2) |
| Đang có tồn | `item_count` | *64 mã* |
| (thao tác) | `is_active` | *Ngừng dùng* / *Dùng lại*; *Xóa* chỉ khi chưa có phiếu (`has_docs` sai) |

Mã kho kế toán (`misa_code`) và mã liên kết (`alias`) **của kho con**: mở bằng nút mở rộng trên dòng (D8); trống thì lấy của kho vật lý.
Cuối bảng: nút *+ Thêm kho con*, chữ xám *Kho con chưa có phiếu thì có nút Xóa.* Dưới bảng: câu giải thích năm loại kho con (lời bản phác) và
bảng nhỏ *Mẫu kho con khi tạo kho mới* (plan 2.4):

| Loại địa điểm | Kho con máy tạo sẵn |
|---|---|
| Nhà máy | Nguyên liệu, Bao bì, Bán thành phẩm, Thành phẩm, Chờ kiểm, Lỗi, Hủy |
| Nơi gia công | Hàng DEGO, Lỗi, Hủy, Giữ hộ |
| Thương mại | Thành phẩm, Hàng khách trả lỗi, Hủy |

Câu xám: *Tạo xong người dùng đổi tên, thêm, bớt tùy ý. Kho cảng và Đang vận chuyển là kho hệ thống, không tạo bằng hộp này.*

**Phần *Thủ kho*** (cụm b; bản phác chưa vẽ, chỗ đặt chờ A1 chốt, D9). Danh sách người được gán làm thủ kho **của kho vật lý này** (gồm mọi kho
con): tên tài khoản, công ty (trống là mọi công ty), ghi chú, nút *Gỡ*; nút *+ Gán thủ kho* (chọn tài khoản theo tên). Chỉ người có
`role.read` thấy phần này, `role.write` mới gán, gỡ. Thay tab *Thủ kho* của màn cũ.

**Cuối hộp.** Ô tích *Đang dùng* (`is_active`), nút *Hủy* và nút chính **Lưu**.

**Lưu.** Tạo: `POST /api/stock/sites` gửi cả `subs` (bảng kho con đã sửa). Sửa: `PATCH /api/stock/sites/{id}` cho phần thông tin, rồi từng thay
đổi kho con bằng `POST /api/stock/sites/{id}/subs`, `PATCH /api/stock/subs/{id}`, `DELETE /api/stock/subs/{id}`. Một lệnh lỗi thì dừng, giữ hộp,
nêu câu máy chủ trả (mục 8.2) ở đúng dòng. Lưu xong nạp lại cây kho (màn 1) và ô chọn kho của các màn khác. Thủ kho:
`GET` / `POST /api/stock/sites/{id}/keepers`, `DELETE /api/stock/sites/{id}/keepers/{keeper_id}` (chưa có đường, cụm b).

### 4.5. Màn 7. Chi tiết một mã

**Mục đích.** Từ một con số, biết mã đó nằm ở ngăn nào, tiền trong kỳ ra sao, phiếu nào làm nên số đó, ĐMH nào đang về và đã trả tiền chưa.
Thay màn *Thẻ kho*. **Mở từ:** bấm mã ở màn 2, 3, 8, 9, 11. Không có mục menu riêng (chủ dự án bỏ *Tra cứu mã hàng* ngày 12/12/2026): muốn xem
một mã thì tìm ở Tồn kho rồi bấm mã.

**Đầu màn.** Đường mảnh cùng nguồn với mục menu đang sáng (*Tồn kho*, A1 chốt sau lần soát 14/12/2026): *Tồn kho / CHA0012* hoặc *Tồn
kho / Dego Cần Thơ / CHA0012* (tên kho mở màn 2). Tiêu đề *CHA0012 · Chai PET 500ml trong*
kèm nhãn thương hiệu, loại mã, phân loại hàng, ĐVT. Ô **Đang xem tại** (`sites[]`: *Kho tổng (mọi kho)* và từng kho vật lý; đổi ô thì đổi `site_id` trên
đường dẫn). Nút *Xuất Excel* (D2). Nút *Lập phiếu ▾* (`stock_doc.create`) chỉ khi đang xem tại một kho vật lý.

**Năm ô số** (`kpi` kiểu `ItemKpi`):

| Ô (xem tại kho vật lý) | Ô (xem tại Kho tổng) | Trường |
|---|---|---|
| Tồn tại kho (dùng được 8.400, lỗi 150) | Kho tổng (dùng được 10.400, lỗi 150, đang vận chuyển 1.000) | `qty`, `usable_qty`, `defect_qty`, `transit_qty` |
| Giá bình quân | Giá bình quân | `avg_cost` ($) |
| Giá trị tồn tại kho | Giá trị tồn kho tổng | `value` ($) |
| Thiếu so với mức tối thiểu 10.000 (đỏ) | Thiếu so với mức tối thiểu 12.000 | `short_qty`, `min_qty`; mức 0 ghi *Đủ*; chưa đặt mức ghi *Chưa đặt mức tối thiểu* |
| ĐMH đang về kho này | ĐMH đang về | `incoming_qty` |

*Khác bản phác:* bản phác ghi *đang đi 1.000*; dùng *đang vận chuyển* theo quy ước từ ngữ.

**Thẻ *Số lượng ở các kho con*** (`subs[]` kiểu `SubQty`):

- Xem tại kho vật lý: Kho con · Loại · Số lượng · Giá trị ($) · Vào gần nhất (`last_in_date` · `last_in_doc_code`, liên kết phiếu). Hủy kẻ sọc.
  Dòng cuối *Tồn tại kho (không gồm Hủy)*. Máy chủ chỉ trả kho con có tồn. Dưới thẻ: *Đang chuyển đi: 1.000 (PCK00041 sang Agrifuture)* hoặc
  *Đang chuyển tới: ...* theo `transit[].direction` (`out` / `in`); *ĐMH đang về kho này: 10.000 (DMH00530)*.
- Xem tại Kho tổng: Kho (liên kết đổi *Đang xem tại* sang kho đó) · Kho con · Loại · Số lượng · Giá trị. Dòng *Đang vận chuyển › Hàng đang đi
  đường* **mang số**; các phiếu (`transit[]`) là dòng chi tiết dưới nó, không cộng (như màn 3). Dòng cuối *Kho tổng (không gồm Hủy)*.

**Thẻ *Tiền trong kỳ <từ> - <đến>*** (`period`, chỉ khi có `stock_value.read`; `null` thì ẩn thẻ): Giá trị đầu kỳ (`opening_value`) · Nhập vào
(`in_value`) · Xuất ra (`out_value`) · Điều chỉnh giá trị (`adjust_value`) · Giá trị cuối kỳ (`closing_value`, đậm) · Hàng Hủy (`scrap_value`, xám, *không tính vào giá
trị*). Câu xám: tại kho vật lý *Xuất ra gồm xuất cho sản xuất, chuyển đi kho khác và đưa sang Hủy.*; tại Kho tổng *Chuyển giữa các kho và sang
Đang vận chuyển không làm đổi giá trị kho tổng; chỉ mua vào, xuất ra và đưa sang Hủy mới làm đổi.* Ba dòng nhập, xuất, điều chỉnh ghi dấu theo số thật: làm tăng tồn thì xanh có +, làm giảm thì đỏ
có -. Phiếu hủy trừ vào dòng của phiếu gốc, nên hủy phiếu nhập của kỳ trước thì *Nhập vào* ghi số âm.

**Bảng *Phiếu kho của mã này tại <kho>*** (`moves[]` kiểu `ItemMove`, `moves_total`). Ô lọc: Từ ngày · Đến ngày (`date_from`, `date_to`; mặc
định đầu tháng tới hôm nay). Cột: Ngày · Số phiếu (liên kết) · Lý do (`reason`) · Kho con (`sub_label`, ví dụ *Bao bì → Lỗi*) · Nhập (`in_qty`,
xanh, có dấu +) · Xuất (`out_qty`, đỏ, dấu −) · **Tồn sau** (`balance_qty`) · Đơn giá · Tiền nhập · Tiền xuất · Giá trị tồn sau (bốn cột tiền
cần `stock_value.read`) · Chứng từ gốc (`source_label`, liên kết `source_url`). Dòng `internal` ghi chữ xám *nội bộ* ở hai cột tiền:
phiếu chuyển mà mọi dòng người xem thấy cộng lại bằng 0. Người chỉ thấy một đầu thì phiếu là nhập hoặc xuất, kể cả khi không chọn kho.

**Thứ tự và phân trang của sổ (quyết định sau rà, A1 chốt 14/12/2026):** trang 1 là **50 dòng mới nhất**; trong một trang các dòng **xếp ngày
tăng dần** (cũ ở trên, mới ở dưới) để cột *Tồn sau* đọc từ trên xuống cộng trừ ra được; dòng đầu bảng là số dư ngay trước dòng cũ nhất của
trang (khi trang đã chạm đầu kỳ thì dòng này là *Tồn đầu kỳ*, `period.opening_qty`); dưới bảng có nút **Xem cũ hơn** mở 50 dòng trước đó.
Máy chủ trả `moves_opening_qty` / `moves_opening_value` (số dư trước dòng đầu trang, phần A `1d4128d1c`); trang chưa chạm đầu kỳ thì dòng đầu
ghi *Tồn trước các dòng này*. Từ trang 2 có thêm nút *Xem mới hơn*. Chú thích dưới bảng (lời bản phác): *Mỗi dòng là một phiếu đã xác nhận có mã này. Cột Tồn sau và Giá trị tồn sau là của cả kho, không
gồm kho con Hủy; chuyển giữa hai kho con không làm đổi tồn của kho.*

*Khác bản phác:* bản phác có thêm hai ô lọc *Kho con* và *Lý do*; hợp đồng chưa nhận hai tham số này (D11). Chưa có thì không hiện.

**Khối *Đơn mua hàng có mã này*** (`purchase_orders`; chỉ hiện khi người xem có `purchase_order.read` **và** `payment_request.read` **và**
`stock_value.read`; máy chủ trả `null` thì ẩn). Tiêu đề *... giao về <kho>* hoặc *... ở mọi kho*. Cột: ĐMH (liên kết) · Nhà cung cấp · Ngày đặt ·
Đặt · Đã nhận · Còn về · Đơn giá · Thành tiền · Phiếu nhập kho (liên kết; chưa có thì ghi *chưa nhận*, hoặc *đã nhận, chưa có phiếu kho*
khi ĐMH đã có số nhận từ trước lúc kho dùng sổ kho) · Đề nghị thanh toán (liên kết YCTT) ·
Thanh toán (nhãn *Chưa đến hạn* / *Đã trả 50%* / *Đã trả đủ*). Danh sách ĐMH phải đi qua phạm vi của ĐMH và YCTT (rà cụm a C4). Câu *giá bình
quân dự kiến khi nhận đủ* của bản phác chưa có trường (D12): chưa có thì bỏ câu đó, giữ câu *Phiếu xuất luôn lấy giá bình quân lúc xuất.*
Bảng có 20 dòng gần nhất và mọi dòng còn về. Đơn đã đóng ghi nhãn dưới mã đơn (*Hoàn thành*, *Tạm ngưng*, *Hủy đơn*) và *Còn về* là 0, nên cộng cột
*Còn về* ra đúng ô *ĐMH đang về*. Xem tại một kho thì chỉ đơn có phần giao về kho đó (kho của lần giao, trống thì kho của dòng);
*Còn về* là phần của kho đó, phần còn lại ghi nhỏ bên dưới, ví dụ *40 về kho khác*.

**Trống và lỗi.** Mã không có (404): câu máy chủ *Không thấy mã hàng*; đang xem tại một kho thì thêm nút *Xem mã này tại Kho tổng*. Lỗi khác
(ví dụ 400 *Đến ngày phải sau từ ngày*): hiện câu máy chủ, **giữ ô chọn kỳ**, có nút *Bỏ chọn kỳ*. Kỳ không có phiếu: *Không có phiếu nào trong
kỳ này.*

**Đường API.** `GET /api/stock/items/{product_code}?site_id=&date_from=&date_to=&company_id=&page=`.

### 4.6. Màn 8. Tồn kho

**Mục đích.** Màn tra cứu: tìm nhanh tồn và giá trị theo mã, theo kho, theo kho con. **Mở từ:** menu *Tồn kho › Tồn kho*.

**Đầu màn.** Tiêu đề *Tồn kho*; *Xuất Excel* (D2); *Phóng to*. Câu xám: *Tra cứu tồn và giá trị theo mã, theo kho, theo kho con.*

**Năm ô số** (`kpi` kiểu `LookupKpi`): Mã đang có hàng (`items_in_stock`) · Giá trị tồn (không gồm Hủy) (`total_value`, $) · Giá trị hàng lỗi
(`defect_value`, $, cam) · Giá trị chờ tiêu hủy (không tính) (`scrap_value`, $) · Mã dưới mức tối thiểu của kho tổng (`short_items`, đỏ; ở cách xem kho con
máy chủ đếm theo từng cặp kho vật lý và mã, nhãn ghi *Mã dưới mức tối thiểu (đếm theo từng kho)*).

**Cách xem** (năm nút chọn, ghi `mode` và `sub_kind` trên đường dẫn): *Theo mã* (`item`, mặc định; mỗi mã một dòng, gộp theo Kho tổng, không
tính Giữ hộ) · *Theo kho* (`sub`; mỗi mã mỗi kho một dòng) · ba cách xem riêng một ngăn *Lỗi*, *Chờ hủy*, *Giữ hộ* (`mode=sub` kèm `sub_kind`
3, 5, 4). Các cách xem dùng chung bộ lọc. Ô lọc *Loại kho con* cũ đã bỏ, không còn lựa chọn Chờ kiểm.

**Bộ lọc** (thanh lọc chung với màn 3): Tìm mã, tên hàng (`q`) · Loại mã (`item_role`) · Phân loại hàng (`item_group`) · Thương hiệu · Kho (`site_id`, danh sách từ `sites[]`) · Công ty
(`company_id`; *khác bản phác*, thêm theo N8) · *Chỉ mã thiếu* · *Chỉ mã có lỗi* (mọi cách xem; máy chủ áp ở cách xem kho con từ
`1d4128d1c`, trước đó hai ô bị ẩn theo rà phần C N5).

**Cột, cách xem mỗi mã** (`LookupItemRow`): Mã (liên kết màn 7 Kho tổng) · Tên hàng · Loại mã (`item_role`) · Phân loại hàng (`group_name`) · Thương hiệu · ĐVT · Dùng được (`usable_qty`)
· Lỗi (`defect_qty`, đỏ) · Chờ kiểm (`pending_qc_qty`) · Đang vận chuyển (`transit_qty`) · Kho cảng (`port_qty`) · **Kho tổng** (`total_qty`) · Hủy
*không tính* (`scrap_qty`) · ĐMH đang về *chưa tính* (`incoming_qty`) · Giá bình quân (`avg_cost`, $) · Giá trị (`value`, $) · Mức tối thiểu ·
Tình trạng.

**Cột, cách xem kho con** (`LookupSubRow`): Mã (liên kết màn 7 đúng kho của dòng) · Tên hàng · Kho (`site_name`) · Kho con (`sub_name`) · Loại
(nhãn; dòng Đang vận chuyển nhãn tím *Đang vận chuyển*, dòng Kho cảng nhãn *Kho cảng, có tính*, Giữ hộ *Giữ hộ, không tính*) · ĐVT · **Số lượng**
(`qty`) · Giá bình quân · Giá trị ($; Giữ hộ ghi *-*, Hủy kẻ sọc) · Lần nhập gần nhất (`last_in_date` · `last_in_doc_code`). Hàng giữ hộ xem ở
cách này.

Chú thích dưới bảng (*khác bản phác*: bản phác ghi *Thiếu = mức trừ (dùng được + đang vận chuyển + Kho cảng)*; sửa theo plan 3.1): *Thiếu so với
mức = mức tối thiểu − (dùng được + đang tới). Đang tới chỉ gồm hàng dùng được đang vận chuyển và hàng ở Kho cảng › Hàng về cảng. Ví dụ: mức
12.000, dùng được 10.400, đang tới 1.000: còn thiếu 600. Hàng lỗi và hàng chờ thông quan không bù.*

**Trống và lỗi.** *Không có mã nào khớp bộ lọc.* (có lọc) / *Chưa có tồn nào.* (không lọc).

**Đường API.** `GET /api/stock/lookup?mode=item|sub` kèm lọc, `page`, `page_size`, `sort_by` (`product_code`, `total_qty`, `value` ở `item`;
`product_code`, `qty`, `value` ở `sub`).

## 5. Đợt 2: màn phiếu, nhật ký, báo cáo

Năm màn dưới làm khi phần A xong chuyển hai bước và tách phiếu (cụm c). Tới lúc đó danh sách phiếu M1, biểu mẫu phiếu M2 và báo cáo M6 của
bản 0.2 vẫn chạy (mục 6, 12). Đường API riêng của đợt 2 (đếm theo thẻ, trạng thái tính ra, kho con trên danh sách, nhật ký) **chưa có
trong hợp đồng**: phần A ghi vào phase-01 mục 3 và api.md trước khi làm màn.

### 5.1. Màn 5. Danh sách phiếu kho

**Mục đích.** Một chỗ xem mọi phiếu kho, nhận ra ngay phiếu nào đang nháp, phiếu nào đang trên đường. Thay M1 của bản 0.2. **Mở từ:** menu
*Phiếu kho*; menu *Hàng đang vận chuyển* (mở sẵn thẻ *Đang vận chuyển*); liên kết *Phiếu kho* ở đường mảnh màn 6, 9.

**Đầu màn.** Tiêu đề *Phiếu kho*; *Xuất Excel* (`stock.export`); nút chính **+ Lập phiếu ▾** (`stock_doc.create`): *Nhập · Xuất · Chuyển ·
Điều chỉnh · Lập phiếu nhập từ ĐMH* (mục 6.3).

**Thẻ trạng thái có đếm:** Tất cả (11) · Nháp (2) · **Đang vận chuyển** (2) · Đã xác nhận (6) · Đã hủy (1). *Đang vận chuyển* là trạng thái
**tính ra**: phiếu gửi đã xác nhận, kho đến chưa nhận đủ; không có mã trạng thái lưu (plan 4.2). Phiếu đang vận chuyển chỉ đếm ở thẻ đó, không
đếm lại ở *Đã xác nhận*.

**Bộ lọc:** Tìm số phiếu, chứng từ gốc, người lập · Loại phiếu (Nhập, Xuất, Chuyển, Điều chỉnh) · Kho (kho vật lý; ra phiếu có kho đi **hoặc**
kho đến thuộc kho đó) · Chứng từ gốc (Đơn mua hàng, Yêu cầu sản xuất, Đợt giao thành phẩm, Sự cố, Kiểm kê, Không có) · Ngày (khoảng ngày) ·
*Xóa lọc* · *Phóng to*. Mặc định: thẻ *Tất cả*, không lọc ngày.

**Cột:**

| Cột | Ghi chú |
|---|---|
| Số phiếu | Liên kết: phiếu chuyển mở màn 6, phiếu nhập mở màn 9, loại khác mở biểu mẫu phiếu (mục 6) |
| Ngày · Loại phiếu | *Ghi nhận nội bộ* khi hai kho con cùng kho vật lý (ẩn mặc định, D15); *Chuyển lỗi / hủy* khi vào kho con Lỗi hoặc Hủy; *Chuyển* khi hai kho vật lý (hai bước) |
| Lý do nhập xuất | Tên loại nhập xuất |
| Từ kho › kho con · Đến kho › kho con | Dạng *DEGOCT › Bao bì*; không có ghi *-* xám |
| Chứng từ gốc | *ĐMH DMH00530*, *YCSX0041*, *Sự cố SC0012*... liên kết |
| Số dòng · Giá trị | Giá trị cần `stock_value.read`; phiếu điều chỉnh có thể âm; phiếu xuất hủy **có giá trị** |
| Trạng thái | Nhãn *Nháp* / *Đã xác nhận* (xanh) / *Đang vận chuyển* (tím) kèm số ngày, quá 7 ngày thêm nhãn đỏ *quá 10 ngày* / *Đã hủy* (xám) kèm *bởi <số phiếu hủy>* |
| Người lập | |

Chú thích dưới bảng (sửa theo D15): *Ghi nhận nội bộ (giữa hai kho con của cùng một kho) lưu là xong, không cần giấy tờ; chỉ hàng vào Lỗi hoặc Hủy mới có phiếu chuyển dạng hủy. Chuyển giữa hai kho vật lý đi hai
bước: xác nhận xuất thì hàng sang Đang vận chuyển, kho đến bấm Nhận hàng thì hàng mới vào kho đến. Phiếu đã xác nhận không sửa, không xóa;
muốn bỏ thì bấm Hủy, máy tự lập phiếu hủy ngược lại.* Nhóm phiếu do máy tách (Kiểm xong, nhận có phần lỗi) hiện liền nhau, chung chứng từ gốc
(plan 4.3).

**Đường API.** `GET /api/stock/docs` mở rộng (thẻ, đếm, kho con, trạng thái tính ra): chờ hợp đồng đợt 2.

### 5.2. Màn 6. Chi tiết phiếu chuyển

**Mục đích.** Theo dõi một chuyến hàng giữa hai kho vật lý từ lúc lập tới lúc kho đến nhận; kho đến ghi số thực nhận và xử lý phần thiếu. Chuyển
nội bộ (một bước) dùng cùng màn, không có bước 3, 4 và hộp nhận. **Mở từ:** màn 5, bảng *Đang vận chuyển* ở màn 3, sổ màn 7, nhật ký màn 10.

**Đầu màn.** Đường mảnh *Phiếu kho / PCK00041*. Tiêu đề *PCK00041 · Phiếu chuyển*, nhãn trạng thái, số ngày. Nút:

| Nút | Hiện khi | Quyền | Làm gì |
|---|---|---|---|
| In phiếu | Mọi trạng thái | `stock_doc.print` | Trang in, mẫu *Phiếu đề nghị chuyển kho* |
| Hủy phiếu | Đã xác nhận, chưa có phiếu nhận nào | `stock_doc.cancel` | Hộp gõ lý do; máy lập phiếu hủy. Đã nhận một phần thì không hủy được ở đây (D14) |
| **Nhận hàng** | Phiếu gửi đã xác nhận, chưa nhận đủ | Thủ kho của kho đến (gán theo kho vật lý), hoặc người có `stock_doc.create` + `approve` trong phạm vi | Mở hộp *Nhận hàng* bên dưới |
| Xác nhận, Sửa, Xóa | Phiếu nháp | như biểu mẫu mục 6 | Phiếu nháp mở bằng biểu mẫu |

**Các bước** (dải bốn ô): *1. Nháp · <ngày giờ>* · *2. Đã xuất khỏi <kho đi> · <ngày giờ>* · *3. Đang vận chuyển* · *4. <kho đến> đã nhận*. Ô xong
nền xanh, ô đang ở nền xanh dương đậm chữ. Bước 4 trỏ tới (các) phiếu nhận; nhận nhiều lần thì ghi *đã nhận 2 lần, còn N*.

*Khác bản phác:* bản phác vẽ **một** phiếu đi qua bốn bước. Theo plan 4.2 đây là **hai phiếu**: phiếu gửi (kho con đi → Đang vận chuyển, ghi kho
đích) và phiếu nhận do máy lập trỏ về phiếu gửi (Đang vận chuyển → kho con đến). Màn 6 bày cả chuyến trên phiếu gửi; mở phiếu nhận thì chuyển về
phiếu gửi.

**Ba thẻ:** *Đi từ* (Kho › kho con · Người xuất · Ngày xuất) · *Đến* (Kho › kho con · Người nhận · Dự kiến tới) · *Chứng từ* (Lý do · Chứng từ gốc ·
Xe / người giao · Ghi chú).

**Dòng hàng:** Mã · Tên hàng · ĐVT · Số lượng chuyển · Kho đi: trước · Kho đi: sau · Kho đến: hiện có · **Số lượng nhận** (chưa nhận: chữ xám
*chưa nhận*) · Chênh lệch · Giá trị ($). *Kho đi: trước / sau* là số **lúc xác nhận xuất** lưu trên dòng, không phải số hôm nay (rà vai thủ kho mục
2: bản phác ghi số hôm nay).

**Hộp *Nhận hàng tại <kho đến>*** (viền xanh, hiện dưới dòng hàng khi bấm *Nhận hàng*):

| Cột | Luật |
|---|---|
| Mã · Đã chuyển | Chỉ đọc; nhận lần sau thì *Đã chuyển* là phần còn lại |
| Thực nhận | Ô gõ, mặc định bằng phần còn lại. Không được lớn hơn số đã gửi (luật 23) |
| Kho con nhận | Mặc định theo tình trạng của dòng: hàng thường → kho con nhận phân loại hàng đó; lỗi → Lỗi; chờ kiểm → Chờ kiểm; của khách → Giữ hộ (kho đến không có Giữ hộ thì báo, bắt thêm kho con). Đổi được trong kho đến |
| Phần thiếu xử lý thế nào | Bắt buộc khi thực nhận nhỏ hơn phần còn lại: **Vẫn còn đang đi** (để lại ở Đang vận chuyển, nhận tiếp lần sau) · **Hao hụt** (máy lập phiếu xuất loại hao hụt ở Đang vận chuyển) · **Hàng lỗi** (nhận vào kho con Lỗi của kho đến) |

Câu xám (*khác bản phác*: bản phác ghi *Hao hụt khi vận chuyển (lập phiếu điều chỉnh)*; plan 4.2 chốt **phiếu xuất loại hao hụt**): *Chọn Vẫn còn
đang đi hoặc Hàng lỗi thì kho tổng không đổi; chọn Hao hụt thì kho tổng giảm đúng phần hao hụt.* Nút *Để sau* và nút chính **Xác nhận nhận
hàng**. Phiếu nhận mang **công ty của phiếu gửi**; giá trị phiếu nhận và phiếu hao hụt lấy theo tỷ lệ của phiếu gửi, không lấy giá bình quân
của dòng ở Đang vận chuyển (plan 4.2).

**Lịch sử phiếu** (dòng thời gian): ai lập, ai xác nhận xuất và số đổi ở hai kho, ai nhận, cách xử lý phần thiếu; dòng cuối chữ xám *Chờ
<kho đến> nhận hàng* khi chưa nhận đủ.

**Đường API.** `GET /api/stock/docs/{id}`; `POST /api/stock/docs/{id}/receive` (vào `ReceiveIn {lines[{line_id, received_qty, to_sub_id,
shortage_action}], note}`, `shortage_action` = `in_transit` / `loss` / `defect`); `POST /api/stock/docs/{id}/cancel`.

### 5.3. Màn 9. Chi tiết phiếu nhập

**Mục đích.** Xem một lần nhập: theo ĐMH bao nhiêu, thực nhận bao nhiêu, chênh bao nhiêu, tiền bao nhiêu, ai làm gì. **Mở từ:** màn 5; sổ màn 7;
khối ĐMH màn 7; màn *Nhận hàng theo ĐMH*.

**Đầu màn.** Đường mảnh *Phiếu kho / PNK00220*. Tiêu đề *PNK00220 · Phiếu nhập*, nhãn trạng thái, giờ xác nhận. Nút: *In phiếu*
(`stock_doc.print`) · *Sao chép* (`stock_doc.create`) · *Hủy phiếu* (`stock_doc.cancel`, phiếu đã xác nhận chưa bị hủy) · **Kiểm xong** khi phiếu
nhập vào kho con Chờ kiểm và kho con đó còn hàng của phiếu (rà vai thủ kho G4; cùng hộp màn 2).

**Các bước:** *1. Nháp · <người> lập <giờ> từ ĐMH* · *2. Đã xác nhận · <người> <giờ>* · ô xám *Hủy (nếu cần): máy tự lập phiếu hủy ngược lại*.

**Ba thẻ:**

| Thẻ | Ô |
|---|---|
| Nhập vào | Kho (liên kết màn 2) · Kho con · Ngày nhập · Lý do · Công ty |
| Chứng từ gốc | Đơn mua hàng (liên kết) · lần giao *1/1* · Nhà cung cấp · Số hóa đơn · ngày · Xe giao · Đề nghị thanh toán (liên kết) |
| Tiền (chữ xám *chỉ người có quyền xem tiền*) | Tiền hàng chưa VAT (đậm) · **VAT theo thuế suất dòng** (chữ xám *không vào giá vốn*) · Tổng theo hóa đơn · Khớp với ĐMH (nhãn *Khớp* / *Lệch*). Cả thẻ cần `stock_value.read` |

*Khác bản phác:* (1) bản phác ghi *Thuế GTGT trên hóa đơn*; đổi thành *VAT theo thuế suất dòng* vì máy tính từ thuế suất dòng, có thể lệch hóa đơn
thật vài đồng (G6). (2) Bản phác ghi *Kho con: Bao bì (theo từng dòng)* và có cột *Kho con* trên dòng. Phiếu kho chỉ có **một kho con ở đầu
phiếu** (plan 4.3, C1): thẻ *Nhập vào* ghi một kho con, bỏ cột *Kho con* trên dòng. Nhận có phần lỗi thì phiếu nhập vào kho con mặc định rồi máy
lập phiếu chuyển nội bộ phần lỗi sang Lỗi; màn 9 hiện liên kết tới phiếu chuyển đó.

**Dòng hàng** (chữ xám bên phải *Tồn trước / sau là của kho con nhận hàng*): Mã (liên kết màn 7 tại kho này) · Tên hàng · ĐVT · Theo ĐMH · **Thực
nhận** · Tồn trước · Tồn sau · Kiểm hàng (nhãn *Đạt* / *Thiếu 550* / *Chờ kiểm*) · Đơn giá ($) · Thành tiền ($) · Lô / hạn dùng. Dòng *Cộng*.
Chú thích dưới bảng giải thích phần thiếu (ví dụ *Thiếu 550 tem: thu mua đã ghi vào ĐMH là NCC giao bù lần sau*) và câu *Phiếu đã xác nhận không
sửa được; sai thì bấm Hủy phiếu rồi Sao chép để lập lại.*

**Hai thẻ cuối:** *Đính kèm (N)* (tên tệp, nút *+ Thêm tệp*) và *Bình luận* (gõ @ để gọi người) ở thẻ trái; *Lịch sử phiếu* (dòng thời gian, ghi
cả sửa số trước → sau) ở thẻ phải, cuối thẻ liên kết *Nhật ký kho*.

**Đường API.** `GET /api/stock/docs/{id}`; `POST .../cancel`, `.../copy`; *Kiểm xong* như màn 2; đính kèm, bình luận dùng đường chung của
hệ thống (chờ hợp đồng đợt 2).

### 5.4. Màn 10. Nhật ký kho

**Mục đích.** Ai làm gì, lúc nào, từ đâu, với phiếu, kho, kho con, mức tối thiểu; cả việc máy tự làm. Không ai xóa được. **Mở từ:** menu *Nhật ký
kho*; liên kết cuối thẻ lịch sử ở màn 9.

**Đầu màn.** Tiêu đề *Nhật ký kho*; *Xuất Excel*. Câu xám (lời bản phác): *Mọi thao tác trong phân hệ Kho: lập, sửa, xác nhận, hủy phiếu; thêm,
sửa kho và kho con; đổi mức tối thiểu; việc máy tự làm. Không ai xóa được nhật ký.*

**Bộ lọc:** Tìm số phiếu, mã hàng, nội dung · Hành động (Lập phiếu, Sửa phiếu nháp, Xác nhận, Hủy phiếu, Thêm sửa kho, Đổi mức tối thiểu, Máy tự
làm) · Người (có mục *Hệ thống*) · Kho · khoảng ngày (mặc định đầu tháng tới hôm nay).

**Cột:** Thời gian · Người · Hành động (nhãn: *Xác nhận phiếu* xanh, *Hủy phiếu* đỏ, *Đổi mức tối thiểu* tím, *Thêm kho con* / *Sửa kho* chàm, *Tự
cập nhật* xám) · Đối tượng (liên kết phiếu, kho) · Nội dung (trước → sau, ví dụ *8.000 → 10.000*) · Từ đâu (*Máy tính* / *Điện thoại* / *Tự động*).

Chú thích: *Người có quyền quản lý kho xem được cả nhật ký; thủ kho chỉ thấy nhật ký của kho mình được giao. Lịch sử riêng của từng phiếu vẫn hiện
ngay trên phiếu.* Lọc theo kho được giao **chưa có** trong phạm vi hiện nay (phạm vi `stock` chỉ theo công ty; rà vai N11, rà cụm a G5): D13.

**Đường API.** Chưa có (đợt 2).

### 5.5. Màn 11. Báo cáo kho

**Mục đích.** Một chỗ cho mọi báo cáo kho, chia bốn nhóm. Thay trang thẻ M6 của bản 0.2. **Mở từ:** menu *Báo cáo kho*.

**Bố cục.** Cột trái (230 điểm ảnh) là danh sách báo cáo theo nhóm, báo cáo đang mở tô xanh; bên phải là báo cáo. *Khác bản 0.2:* bản 0.2 tự
quyết bỏ cột trái để bảng được trọn bề ngang; bản phác 9 có cột trái và đã được duyệt, nên **theo bản phác**; bảng rộng dùng *Phóng to*.

| Nhóm | Báo cáo trên bản phác | Mã ở tệp 02 | Trên ERP |
|---|---|---|---|
| Tồn kho | Xuất nhập tồn theo kỳ | KB03 | Có |
| | Tồn theo kho con | KB01 | Có (cùng nguồn màn 8 cách xem kho con) |
| | Hàng dưới mức tối thiểu | KB06 *Cần đặt thêm* (viết lại 16/12/2026 trên bảng tồn của màn 2, màn 3) | Có |
| | Hàng lỗi và chờ tiêu hủy | KB15 | Có (16/12/2026) |
| | Hàng tồn lâu không xuất | KB07 | Có |
| Luân chuyển | Hàng đang vận chuyển quá hạn | KB13 (phần hàng đi đường) | Có một phần |
| | Nhận hàng lệch so với ĐMH | KB12 | Có |
| | Xuất cho sản xuất theo yêu cầu | chưa có mã (đợt 2 Sản xuất) | Chưa |
| Tiền (cần quyền xem tiền) | Giá trị tồn theo kho | KB16 | Có (16/12/2026) |
| | Bảng kê chứng từ cho kế toán | KB14 | Có (16/12/2026 thêm mã kho Misa, bỏ chuyển cùng mã Misa) |
| Kiểm kê | Chênh lệch kiểm kê | chưa có mã (KB11 đợt 3) | Chưa |

Luật số của KB03, KB06, KB14, KB15, KB16 (16/12/2026): [plan 261216](../plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md) mục 3 và
mục 7 điểm 11 đến 14; đường API ở [api.md](api.md) mục 5.

Báo cáo đang có mà bản phác chưa xếp nhóm: KB02 Sổ giao dịch, KB04 Danh sách phiếu kho, KB05 Tồn theo lô và hạn dùng, KB08 Tồn tại nơi gia công:
xếp vào nhóm nào chờ A1 (D1).

**Một báo cáo, ví dụ *Xuất nhập tồn theo kỳ*.** Dòng đầu: tên báo cáo; bên phải ô tích **Hiện tiền** (chỉ hiện với `stock_value.read`; bỏ tích
thì chỉ còn cột số lượng), *In*, *Xuất Excel* (`stock.export`), *Phóng to*. Dòng lọc: Kỳ (mặc định tháng này, từ đầu tháng tới hôm nay) · Kho ·
Kho con · Loại mã · Phân loại hàng · Thương hiệu · Gộp theo (Mã hàng, ...). Ô lọc dựng theo `filters` máy chủ trả, cột theo `columns` (như M6 bản 0.2). Bảng
tiêu đề hai tầng: Mã · Tên hàng · ĐVT · *Đầu kỳ* (Số lượng, Giá trị) · *Nhập* · *Xuất* · *Cuối kỳ*; dòng *Cộng N mã* chỉ cộng cột tiền (số lượng
khác đơn vị không cộng). Bấm số mở danh sách phiếu làm nên số đó.

*Khác bản phác (quan trọng cho kế toán):* bản phác lọc *Kho con: Tất cả trừ Hủy* và chú thích *đưa sang kho con Hủy tính là xuất*. Theo plan 3.3
(rà vai N7, rà bản 0.3 M4): báo cáo cho kế toán **mặc định lấy mọi tình trạng, giá trị sổ sách gồm Hủy** (khớp Misa); chuyển sang kho con Hủy
**không phải xuất**, chỉ phiếu xuất hủy kèm biên bản mới là xuất; gộp theo kho vật lý hoặc mã Misa thì phiếu chuyển trong cùng kho vật lý triệt
tiêu. Ví dụ DEGOCT tháng 12: giá trị màn kho 25.222.500, giá trị sổ sách 25.311.000 (thêm 88.500 hàng chờ hủy). Chú thích dưới bảng viết lại
theo luật này.

**Đường API.** `GET /api/stock/reports`, `GET /api/stock/reports/{code}`, `GET /api/stock/reports/{code}/export`.

## 6. Biểu mẫu lập và sửa phiếu nháp

Biểu mẫu chung cho bốn loại phiếu (M2 của bản 0.2, đang chạy ở `/inventory/docs/new?type=` và `/inventory/docs/:id`). Màn 6 và 9 là màn **xem**
phiếu; phiếu nháp và lập mới vẫn dùng biểu mẫu này. Đổi theo mô hình ba cấp:

### 6.1. Phần đầu phiếu

| Ô | Phiếu nhập | Phiếu xuất | Phiếu chuyển | Phiếu điều chỉnh |
|---|---|---|---|---|
| Loại nhập xuất, ngày, công ty | Có | Có | Có | Có |
| Kho (dạng *Kho › kho con*; chỉ kho con đang dùng; không chọn Kho tổng, kho vật lý) | Kho con nhận | Kho con xuất | Kho con đi | Kho con |
| Kho đến | | | Chuyển nội bộ: kho con cùng kho vật lý. Chuyển đi xa: chọn **kho vật lý** đích; kho con đến chọn lúc nhận (màn 6) | |
| Chủ hàng (khách hoặc nơi gia công) | Bắt buộc khi kho con là Giữ hộ | Bắt buộc khi kho con là Giữ hộ | Theo dòng | |
| Nhà cung cấp, nơi gia công | Có | Có | | |
| Chứng từ gốc | Có | Có | Có | Có (kiểm kê) |
| Công ty mua | | Chỉ loại bán nội bộ | | |
| Số hóa đơn, mã đơn kế toán, mã đơn Kinh doanh | Có | Có | | |
| Chi phí kèm lần nhập, có cộng vào giá vốn | **Bỏ theo D17**, làm ở chứng từ phân bổ chi phí mua | | | |
| Khoản mục chi phí | | Loại hao hụt, đưa vào chi phí | | |
| Người giao, người nhận, địa chỉ giao, tài xế, số xe | Có | Có | Có | |
| Nhân sự yêu cầu, ghi chú, ghi chú in trên phiếu, tệp đính kèm | Có | Có | Có | Có |

Chọn kho con có công ty thì điền sẵn công ty khi ô công ty còn trống. Kho đi và kho đến khác công ty: cảnh báo vàng *Hai kho khác công ty: đây là
bán hàng nội bộ, cần hóa đơn.* vẫn cho lưu (plan 4.8). Kho đi là kho con Hủy mà kho đến thuộc kho vật lý khác: chặn (plan 2.2).

### 6.2. Bảng dòng hàng

Như bản 0.2: mã, tên, đơn vị (chỉ chọn mã có đơn vị); thương hiệu (*Dùng chung* được); lô; số yêu cầu, **số thực**; đơn vị giao dịch, hệ số;
số thùng, quy cách thùng; đơn giá, thành tiền (phiếu nhập gõ; phiếu xuất, chuyển máy điền, *tạm tính* khi còn nháp); giá bán (bán nội bộ);
**tồn trước, tồn sau** (vượt tồn thì đỏ, ghi thiếu bao nhiêu); dòng đếm của phiếu điều chỉnh (tồn sổ, số đếm, công tắc *Ẩn tồn sổ*); ghi chú.

**Đổi so với bản 0.2:** bỏ ô **tình trạng hàng** chọn tay và ô *tình trạng nhận* của phiếu chuyển: máy ghi theo loại kho con (Chờ kiểm → chờ
kiểm, Lỗi và Hủy → lỗi, còn lại → thường), hiện chữ xám trên dòng. Riêng dòng đi qua Đang vận chuyển giữ tình trạng của hàng gửi đi (plan 2.3).

### 6.3. Nút và hộp thoại

Giữ như bản 0.2: *Lưu nháp* · **Xác nhận** (xem trước tồn trước, tồn sau, cảnh báo; có lỗi chặn thì không có nút đồng ý) · *Lấy tồn sổ của kho*
(phiếu điều chỉnh đã lưu) · *Hủy phiếu* · *Xóa* (nháp) · *In* · *Sao chép* · *Lập phiếu nhập bên mua* (bán nội bộ) · sửa ghi chú, người giao
nhận, số hóa đơn sau xác nhận. **Bỏ** nút *Nhận hàng* của bản 0.2 (phiếu chuyển vào kho trung chuyển): thay bằng hộp *Nhận hàng* ở màn 6.

**Lập phiếu nhập từ ĐMH** (M3 bản 0.2, hộp thoại `po-line-picker-dialog`): chọn ĐMH, tích các lần giao đã nhận mà chưa nhập kho đủ, chọn thương
hiệu, *Tạo phiếu*. Kho con nhận điền sẵn là **kho con nhận mặc định** lưu trên ĐMH (plan 4.4); việc hằng ngày của thủ kho làm ở màn *Nhận
hàng theo ĐMH*, hộp này dành cho điều phối lập bù.

## 7. Giấy tờ in bấm ở đâu

| Giấy tờ | Bấm ở đâu | Mẫu tự chọn theo |
|---|---|---|
| Phiếu đề nghị nhập kho | *In phiếu* ở màn 9; *In* ở biểu mẫu phiếu | Phiếu nhập |
| Phiếu đề nghị xuất kho | *In* ở biểu mẫu phiếu; dòng màn 5 | Phiếu xuất loại cho tặng, mẫu thử, hủy, khác |
| Phiếu đề nghị đưa vào chi phí | Như trên | Phiếu xuất loại hao hụt, đưa vào chi phí |
| Phiếu đề nghị xuất bán hàng nội bộ | Như trên | Phiếu xuất loại bán nội bộ, bán cho nơi gia công |
| Phiếu đề nghị chuyển kho | *In phiếu* ở màn 6 | Phiếu chuyển (cả chuyển nội bộ) |
| Phiếu điều chỉnh, phiếu hủy | *In* ở biểu mẫu phiếu | Mẫu chung của phiếu kho |
| Biên bản tiêu hủy | Đính kèm ở phiếu xuất hủy (chưa có mẫu in) | |
| Bảng kê gửi kế toán | *Xuất Excel* ở báo cáo *Bảng kê chứng từ cho kế toán* (màn 11) | Xuất mã kho Misa của kho con, bỏ phiếu chuyển giữa hai kho con cùng mã Misa (plan mục 8) |
| Báo cáo | *In* và *Xuất Excel* ở màn 11 | |
| Tồn kho, Kho tổng, Chi tiết mã, Danh mục kho | *Xuất Excel* trên từng màn (chờ đường xuất, D2) | |
| Biên bản xác nhận tồn kho (đợt 3) | Màn Đối chiếu, nút In | |

Bấm *In* mở trang in `/inventory/docs/:id/print` ở tab mới: ô chọn mẫu (chọn sẵn, đổi được), công tắc **In giá** (chỉ hiện với người có
`stock_value.read`; mặc định tắt khi kho là kho tại nơi gia công), nút in của trình duyệt. Phiếu nháp in ra có chữ *Nháp*. Quyền `stock_doc.print`.

## 8. Các câu báo trên màn

Câu báo do máy chủ trả, màn hiện **nguyên văn**, ở đúng chỗ (dòng phiếu, ô biểu mẫu, hộp xác nhận), không chỉ nổi một dòng ở góc màn.

### 8.1. Phiếu kho (giữ từ bản 0.2)

| Tình huống | Câu báo |
|---|---|
| Xuất quá số đang có | *Không đủ hàng: mã <mã> ở kho <kho>, thương hiệu <thương hiệu>, tình trạng <tình trạng> đang có <tồn>, cần <số>.* |
| Tồn âm ở ngày cũ | *Ghi phiếu này vào ngày <ngày> sẽ làm tồn của mã <mã> âm <số> từ ngày <ngày> đến ngày <ngày>.* |
| Tháng đã chốt | *Kho <kho> đã chốt sổ tháng <tháng>. Lập phiếu vào tháng đang mở, hoặc nhờ người có quyền mở lại tháng.* (đổi chữ *kho* thành *công ty* khi chốt sổ chuyển sang theo công ty, plan mục 6) |
| Thiếu ô khi xác nhận | *Chưa xác nhận được: thiếu <tên ô>.* |
| Nhập mua vượt số đã nhận | *Lần giao này đã nhận <số>, đã nhập kho <số>. Chỉ còn nhập được <số>.* |
| Người lập tự xác nhận | *Phiếu <loại> phải do người khác xác nhận.* |
| Hai người cùng xác nhận | *Phiếu này vừa được <người> xác nhận.* |
| Cảnh báo ghi lùi | *Phiếu có ngày trước các phiếu đã ghi của mã này; giá trị trên báo cáo theo tháng có thể lệch.* |
| Cảnh báo không có giá | *Dòng <mã> chưa có giá. Hàng sẽ nhập với giá 0; khi có hóa đơn hãy lập phiếu điều chỉnh giá trị.* |
| Cảnh báo lô hết hạn | *Lô <lô> đã hết hạn dùng ngày <ngày>.* |

Câu mới của đợt 2, phần A viết ở máy chủ (đề xuất lời, chốt khi làm cụm c): nhận vượt số đã gửi (luật 23) *Phiếu gửi <số> còn <số> chưa nhận; chỉ
nhận được tối đa <số>.*; kho đến không có Giữ hộ *Kho <kho> chưa có kho con Giữ hộ để nhận hàng của khách; thêm kho con rồi nhận.*; Hủy sang kho
khác *Hàng ở kho con Hủy chỉ chuyển trong cùng kho hoặc xuất hủy.*

### 8.2. Danh mục kho (máy chủ đang trả, `stock/warehouse_admin.py`, `catalog/warehouse_rules.py`)

| Tình huống | Câu báo |
|---|---|
| Trùng mã kho, mã kho con | *Mã kho <mã> đã có* · *Mã kho con <mã> bị trùng trong danh sách* |
| Không gợi ý được mã kho con | *Không gợi ý được mã kho con cho <mã kho>; nhập mã* |
| Nơi gia công thiếu nhà cung cấp | *Kho tại nơi gia công phải chọn nơi gia công* |
| Sửa, xóa kho hệ thống | *Kho hệ thống do máy tạo: không sửa, không xóa* |
| Đổi sang công ty khác, hoặc bỏ về trống, khi kho con đã có phiếu (kho đang trống công ty thì gắn lần đầu được) | *Ngăn đã có phiếu nên không đổi hay bỏ công ty của kho vật lý được* |
| Đổi mã, đổi loại, xóa kho con đã có phiếu | *Kho con đã có phiếu nên không đổi mã được* · *Kho con đã có phiếu nên không đổi loại được; tạo kho con mới rồi chuyển hàng bằng phiếu* · *Kho con đã có phiếu nên không xóa được; chỉ ngừng dùng* |
| Ngừng dùng khi còn hàng, còn nháp | *Kho con còn hàng nên chưa ngưng dùng được* · *Kho con còn phiếu kho nháp; xác nhận hoặc xóa phiếu nháp trước khi ngưng dùng* · *Kho con <mã> còn hàng nên chưa ngưng dùng kho vật lý được* |
| Kho cũ chưa xếp | *Kho con này chưa xếp vào kho vật lý nào (kho cũ chờ chuyển dữ liệu)* |
| Chọn loại kho hệ thống ở đường cũ | *Loại Đang vận chuyển, Kho cảng là kho hệ thống do máy tạo: không chọn được* |

## 9. Thao tác theo từng việc hằng ngày

Mỗi việc ghi đúng các bước người dùng bấm. Ví dụ số theo dữ liệu giả của bản phác.

| # | Việc | Ai | Các bước | Kết quả thấy ngay |
|---|---|---|---|---|
| 1 | Hàng mua về, nhận theo ĐMH | Thủ kho | *Nhận hàng theo ĐMH* › mở đơn DMH00512 › ghi lần nhận: gõ số thực nhận; ô kho con đã điền **kho con nhận mặc định** theo phân loại hàng (chai về *Bao bì*), đổi được sang Chờ kiểm, Lỗi cùng kho vật lý › *Lưu* | Phiếu nhập tự sinh và xác nhận; Bao bì của DEGOCT tăng 5.000; ĐMH ghi đã nhận. Màn 2 cột Bao bì tăng ngay |
| 2 | Nhận theo ĐMH có phần lỗi | Thủ kho | Như việc 1, gõ thêm số lỗi (ví dụ 50 trên 5.000) › *Lưu* | Máy nhập cả 5.000 vào Bao bì rồi tự lập phiếu chuyển dạng hủy 50 sang Lỗi (một lần bấm, hai phiếu chung chứng từ gốc, D15). Lần giao ĐMH chỉ có một kho |
| 3 | Hàng về chưa có kết quả kiểm | Thủ kho | Như việc 1, chọn kho con *Chờ kiểm* | NL0052 200 kg nằm ở Chờ kiểm: tính vào tồn tại kho, **không** dùng được, không bù thiếu; cột Tình trạng nhãn vàng |
| 4 | Kiểm xong | Thủ kho (QA báo kết quả) | *Danh mục kho* › DEGOCT › chọn kho con *Chờ kiểm* › **Kiểm xong** (hoặc nút ở phiếu nhập, màn 9) › ô *đạt* mặc định 200, gõ đạt 180, không đạt 20 › *Xác nhận* | Trong một giao dịch: máy ghi nhận nội bộ 180 sang Nguyên liệu, lập phiếu chuyển dạng hủy 20 sang Lỗi (D15). Tồn tại kho vẫn 200; dùng được tăng 180 |
| 5 | Phát hiện hàng lỗi trong kho | Thủ kho | Màn 2 › *Lập phiếu ▾* › *Chuyển lỗi / hủy* › kho đi *DEGOCT › Bao bì*, kho đến *DEGOCT › Lỗi*, mã, số, lý do › *Xác nhận* | Phiếu chuyển dạng hủy (D15), một bước: Bao bì giảm 180, Lỗi tăng 180; tồn tại kho không đổi |
| 6 | Chuyển hàng sang kho vật lý khác | Thủ kho kho đi | *Lập phiếu ▾* › *Chuyển* › kho đi *DEGOCT › Bao bì*, kho đến **AGRI** (kho vật lý) › mã CHA0012, 1.000 › *Lưu nháp* › *In phiếu* đề nghị chuyển kho › *Xác nhận* | DEGOCT Bao bì giảm 1.000; Đang vận chuyển tăng 1.000; Kho tổng vẫn 11.550. Phiếu hiện ở thẻ *Đang vận chuyển* (màn 5), bảng *Đang vận chuyển* (màn 3), cột *Đang tới* của AGRI |
| 7 | Nhận hàng chuyển tới | Thủ kho kho đến | Menu *Hàng đang vận chuyển* › mở PCK00041 › **Nhận hàng** › gõ thực nhận 980; kho con nhận *Hàng DEGO* đã điền sẵn; phần thiếu 20 chọn một trong ba › **Xác nhận nhận hàng** | *Vẫn còn đang đi*: 20 nằm lại ở Đang vận chuyển, nhận tiếp lần sau. *Hao hụt*: máy lập phiếu xuất hao hụt 20, Kho tổng còn 11.530. *Hàng lỗi*: 20 vào Lỗi của AGRI, Kho tổng vẫn 11.550 |
| 8 | Đưa hàng vào chờ hủy, rồi tiêu hủy | Thủ kho, kế toán | (a) Chọn kho con *Lỗi* ở màn 2 › *Lập phiếu chuyển ra* › kho đến *DEGOCT › Hủy*, 30, lý do › xác nhận (phiếu chuyển dạng hủy, D15). (b) Khi có biên bản: chọn kho con *Hủy* › *Lập phiếu ▾ › Xuất* loại *Tiêu hủy* › đính biên bản › xác nhận | (a) Màn kho: tồn tại kho giảm 30, cột Hủy tăng 30, giá trị màn kho giảm 88.500; báo cáo kế toán **chưa** coi là xuất. (b) Lúc này mới là xuất, cả trên báo cáo kế toán. Hàng ở Hủy không chuyển sang kho vật lý khác |
| 9 | Xem một mã | Ai có quyền xem tồn | *Tồn kho* › gõ CHA0012 › bấm mã › màn 7 xem tại Kho tổng › đổi *Đang xem tại* sang Dego Cần Thơ › bấm số phiếu ở sổ › bấm chứng từ gốc | Lần ngược từ con số tới phiếu, tới ĐMH và đề nghị thanh toán |
| 10 | Xuất cho tặng, mẫu thử, hao hụt | Điều phối | Màn 2 › *Lập phiếu ▾* › *Xuất* › chọn loại nhập xuất, kho con, thương hiệu, mã, số, người nhận › *Lưu nháp* › **In** phiếu đề nghị để lấy chữ ký › *Xác nhận* | Dòng hiện tồn trước, tồn sau; vượt tồn thì ô tồn sau đỏ |
| 11 | Phiếu đã xác nhận bị sai | Quản lý sản xuất | Mở phiếu › **Hủy phiếu** › gõ lý do › đồng ý › **Sao chép** phiếu cũ, sửa, lưu, xác nhận | Phiếu cũ *Đã hủy* kèm phiếu hủy; tồn về như trước. Nhóm phiếu do máy tách thì hủy cả nhóm |
| 12 | Hóa đơn về, giá khác giá đã nhập | Điều phối, kế toán | *Lập phiếu ▾* › *Điều chỉnh* › loại *Điều chỉnh giá trị* › chọn dòng nhập gốc › gõ tổng chênh lệch | Phần còn tồn vào giá trị tồn, phần đã xuất vào chi phí |
| 13 | Đếm kho thấy lệch | Thủ kho | Chọn kho con ở màn 2 › *Lập phiếu ▾* › *Điều chỉnh* loại *Điều chỉnh theo kiểm kê* › *Lấy tồn sổ của kho* › gõ số đếm | Người xác nhận phải là người khác. Kiểm cả kho vật lý một lượt là màn Kiểm kê (chưa phác) |
| 14 | Hàng nhập khẩu | Điều phối kho | Phiếu nhập vào *Kho cảng › Chờ thông quan*, kho đích DEGOCT › thông quan: chuyển nội bộ sang *Hàng về cảng* › chở về: chuyển hai bước như việc 6, 7. Thuế, phí về sau: phiếu điều chỉnh giá trị trỏ phiếu nhập gốc | Chờ thông quan tính vào Kho tổng, không bù thiếu; Hàng về cảng là *Đang tới* của DEGOCT |
| 15 | Thêm kho mới | Quản trị kho | *Danh mục kho* › **+ Thêm kho** › gõ mã, tên, chọn loại địa điểm, công ty › bảng kho con tự điền theo mẫu › sửa tên, khai *nhận phân loại hàng* cho kho con Dùng được › **Lưu** | Kho mới hiện ở màn 1 với đủ nhãn kho con; ô chọn kho của YCMH, ĐMH thấy kho vật lý này |
| 16 | Giao thủ kho cho một kho | Quản trị phân quyền | Màn 4 của kho › phần *Thủ kho* › *+ Gán thủ kho* › chọn tài khoản › *Lưu* | Người đó thấy kho vật lý và mọi kho con; nhận được phiếu gửi tới kho đó |
| 17 | Hàng sắp thiếu | Điều phối, thu mua | *Báo cáo kho* › *Hàng dưới mức tối thiểu* | Danh sách mã và số *Cần đặt thêm* (đã trừ ĐMH đang về) |
| 18 | Cuối tháng | Kế toán, quản lý sản xuất | *Báo cáo kho* › *Nhận hàng lệch so với ĐMH*, xử lý chỗ lệch › *Bảng kê chứng từ cho kế toán* › *Xuất Excel*. Chốt sổ theo công ty ở màn *Chốt sổ tháng* (chưa phác) | Tháng đã chốt không nhận thêm phiếu |
| 19 | Khi có đơn gia công (đợt 2) | Điều phối | Làm trên màn đơn gia công: nhập đợt giao thành phẩm › lưu | Phiếu xuất vật tư và phiếu nhập thành phẩm sinh ngầm; không phải vào màn kho |

## 10. Khác với cách làm hiện tại

Phần màn hình. Phần mô hình và tiền ở [plan mục 8](../plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md).

| Hiện tại (sheet hoặc màn ERP bản 0.2) | Sau khi đổi | Cần ai xác nhận |
|---|---|---|
| Danh mục kho là danh sách phẳng, bốn ô *Loại kho*, *Là kho tổng*, *Là kho lỗi*, *Thuộc kho tổng* và công tắc *Dùng sổ kho* | Cây ba cấp; kho vật lý có kho con, loại kho con quyết định mọi thứ; không còn ô cờ | Thủ kho, điều phối |
| Sheet tách kho hàng lỗi riêng `XL_*` | Lỗi là một cột trong bảng tồn của cùng kho vật lý | Phòng Sản xuất |
| Màn Tồn kho sản xuất: mỗi dòng tồn một dòng (kho, thương hiệu, mã, tình trạng) | Màn 2: mỗi mã một dòng, mỗi kho con một cột; màn 8: hai cách xem | Thủ kho |
| Màn Thẻ kho | Màn 7 Chi tiết một mã: số theo kho con, tiền trong kỳ, sổ, ĐMH | Kế toán |
| Tab *Thủ kho* gán theo từng kho | Gán theo kho vật lý, gồm mọi kho con | Quản trị phân quyền |
| Chuyển đi xa: phiếu vào kho *Hàng đi đường*, nút *Nhận hàng* điền sẵn | Kho hệ thống *Đang vận chuyển*; phiếu gửi, phiếu nhận; ba cách xử lý phần thiếu; thẻ *Đang vận chuyển*, menu *Hàng đang vận chuyển* | Thủ kho |
| Kiểm xong: hai phiếu tay (*Kiểm đạt*, *Phát hiện lỗi*) | Một nút *Kiểm xong*, máy tách phiếu | Thủ kho, QA |
| Tình trạng hàng chọn tay trên dòng phiếu | Máy ghi theo loại kho con | Thủ kho |
| Ô chọn kho của YCMH, ĐMH thấy mọi kho | Chỉ thấy kho vật lý; máy lưu kho con nhận mặc định | Thu mua |
| Menu *Tồn theo Thu mua* | Bỏ khỏi menu; dùng màn 8 | Thu mua |
| Báo cáo kho dạng trang thẻ | Danh sách bên trái, bốn nhóm | Quản lý sản xuất, kế toán |
| Giá trị tồn một con số | Màn kho không gồm Hủy (cột Hủy riêng); báo cáo kế toán gồm Hủy, khớp Misa | Kế toán |
| Chốt sổ theo từng kho | Chốt theo công ty | Kế toán |

## 11. Điểm còn chờ

### 11.1. Chờ kế toán xác nhận (không chặn lập trình)

Các dòng *Kế toán* ở plan mục 8: hàng chờ hủy tính ở báo cáo kế toán, chốt sổ theo công ty, giá xuất bình quân theo kho con, mã Misa đặt ở kho
con, bảng kê bỏ phiếu chuyển giữa hai kho con cùng mã Misa, giá trị không gồm VAT.

### 11.2. Chờ đợt 2 và chưa phác

- Màn 5, 6, 9, 10, 11 theo bản phác; hợp đồng API của đợt 2 (mục 5).
- Màn Kiểm kê (một lượt theo kho vật lý, máy tách phiếu theo kho con), màn Chốt sổ tháng (theo công ty), màn *Hàng đang vận chuyển* riêng
  (plan mục 10).
- Cặp phiếu bán nội bộ giữa hai công ty (đợt L5).
- Bài HDSD trên Trung tâm trợ giúp cho màn 1, 2, 3, 4, 7, 8: viết khi màn chạy trên dev với dữ liệu thật.

### 11.3. Bản phác và quyết định sau rà còn mâu thuẫn, A1 chốt

| Mã | Màn | Điểm | Đề xuất |
|---|---|---|---|
| D1 | Menu, 11 | Bản phác không có mục *Sổ giao dịch* (mã đang có ở menu); KB02, KB04, KB05, KB08 chưa có nhóm ở màn 11 | Bỏ mục menu *Sổ giao dịch*, đưa KB02 vào nhóm *Luân chuyển* của màn 11 (vẫn mở từ nút *Sổ giao dịch* ở màn 2); KB04 bỏ (thay bằng màn 5); KB05, KB08 vào nhóm *Tồn kho* |
| D2 | 1, 2, 3, 7, 8 | Bản phác có *Xuất Excel*, hợp đồng chưa có đường xuất | Phần A thêm `.../export` cho năm đường, quyền `stock.export`; chưa có thì ẩn nút |
| D3 | 1, 2 | Nút *Xem* ở dòng kho hệ thống: màn 2 có mở được cho Đang vận chuyển, Kho cảng không | Mở màn 2 chỉ xem (cột là kho con hệ thống), không *Sửa kho*, không *Lập phiếu* |
| D4 | 1 | Kho cũ chưa xếp vào kho vật lý (cấp 2 không cha) không có trong cây (rà cụm a N-d) | Nhóm cuối *Kho chưa xếp* chữ xám tới khi chạy script chuyển dữ liệu |
| D5 | 2 | Ô số *Lần giao ĐMH đang về* chưa có trường trong `SiteKpi` | Phần A thêm `incoming_deliveries`; chưa có thì ẩn ô |
| D6 | 2 | Cột *Vào kho con này lúc · phiếu · lý do* của Chờ kiểm, Lỗi, Hủy: `SubStockRow` chỉ có ngày | Phần A thêm số phiếu và lý do của lần vào gần nhất |
| D7 | 4 | Nút *Xóa kho* có trên bản phác, hợp đồng chưa có đường xóa kho vật lý | Thêm `DELETE /api/stock/sites/{id}` (chỉ khi mọi kho con chưa có phiếu) hoặc bỏ nút |
| D8 | 4 | Mã kho kế toán, mã liên kết của kho con (N12) chưa có chỗ trên bản phác | Dòng mở rộng của bảng kho con |
| D9 | 4 | Chỗ gán thủ kho theo kho vật lý chưa có trên bản phác (phase-01 chỗ dừng phần B) | Phần cuối hộp màn 4, chỉ hiện khi có `role.read` |
| D10 | 7 | Đã chốt: trang 1 là 50 dòng mới nhất, trong trang xếp tăng dần, nút *Xem cũ hơn*. Máy chủ còn trả 50 dòng **cũ nhất** và không trả số dư đầu trang | Phần A đổi `item_detail.py`: trả trang theo mốc (dòng mới nhất trước khi cắt), kèm số dư ngay trước dòng đầu trang |
| D11 | 7 | Ô lọc *Kho con*, *Lý do* của sổ trên bản phác chưa có tham số | Thêm `sub_id`, `reason_id` hoặc bỏ hai ô |
| D12 | 7 | Câu *giá bình quân dự kiến khi nhận đủ ĐMH* chưa có trường | Bỏ câu ở đợt 1 |
| D13 | 10, phạm vi | Thủ kho chỉ thấy nhật ký và tồn của kho được giao: phạm vi hiện chỉ theo công ty (rà vai N11, rà cụm a G5); màn 10 chưa có khóa quyền | Chốt có lọc theo kho được giao không; khóa đề xuất `stock.read` cho nhật ký phần kho |
| D14 | 6 | Hủy phiếu gửi đã nhận một phần | Không cho hủy phiếu gửi khi đã có phiếu nhận; muốn sửa thì hủy phiếu nhận trước |

**Đã chốt (A1 Điều phối, 14/12/2026).** Chỗ khác đề xuất ghi in đậm.

| Mã | Chốt | Ai làm |
|---|---|---|
| D1 | Theo đề xuất, bám bản phác: bỏ mục menu *Sổ giao dịch* (giữ đường dẫn); KB02 vào nhóm *Luân chuyển* của màn 11 và mở từ nút *Sổ giao dịch* ở màn 2 | Phần B (menu) |
| D2 | **Đợt 1 ẩn nút Xuất Excel**; đường `.../export` làm sau khi năm màn ổn định | Phần B, C ẩn nút |
| D3 | Theo đề xuất | Phần B |
| D4 | **Không làm nhóm *Kho chưa xếp***: kho cũ được xếp bằng script chuyển dữ liệu trước khi dùng màn mới; đường cũ không tạo kho mới nữa (N-d cách A) | Phần A (script) |
| D5 | **Đợt 1 ẩn ô** *Lần giao ĐMH đang về* | Phần B |
| D6 | Theo đề xuất, làm sau các lỗi chặn của cụm (a) | Phần A, rồi B |
| D7 | **Bỏ nút Xóa kho**; kho vật lý chỉ *Ngừng dùng* | Phần B |
| D8 | Theo đề xuất | Phần B |
| D9 | **Thẻ *Thông tin chung* của màn 2 hiện danh sách thủ kho (chỉ đọc); người có `role.write` có nút *Gán thủ kho* mở hộp thoại, gán theo kho vật lý** | Phần B; đường `sites/{id}/keepers` ở phần A cụm (b) |
| D10 | Theo đề xuất (đã giao) | Phần A, rồi C |
| D11 | **Đợt 1 bỏ hai ô** *Kho con*, *Lý do* | Phần C |
| D12 | Theo đề xuất | Phần C |
| D13 | **Có lọc**: thủ kho chỉ thấy kho vật lý được giao (plan dòng 209), làm ở cụm (b); màn 10 dùng `stock.read` | Phần A cụm (b) |
| D14 | Theo đề xuất | Phần A cụm (c) |
| D15 | **Chủ dự án chốt 14/12/2026.** Chuyển giữa hai kho con cùng kho vật lý là **ghi nhận nội bộ**: một bước, máy xác nhận ngay, không nháp, không duyệt, không in, không bắt lý do; danh sách Phiếu kho ẩn mặc định, sổ vẫn hiện. Chỉ đưa hàng **vào Lỗi hoặc Hủy** mới cần **phiếu chuyển dạng hủy** (có số, bắt lý do, in được). Plan bản 0.5 mục 4.1 | Phần A cụm (c), rồi C |
| D16 | **Chủ dự án chốt 14/12/2026.** Màn **danh sách** của Kho **không có cột Thao tác** (bỏ các nút *Xem*, *Sửa*, *Mở phiếu* trên dòng). Bấm vào dòng (cả dòng, con trỏ hình bàn tay) là mở màn chi tiết; mọi việc *Sửa*, *Ngừng dùng*, *Gán thủ kho*, thêm kho con làm **trong màn chi tiết**. Áp cho: màn 1 (dòng kho vật lý mở màn 2, dòng Kho tổng mở màn 3, kho hệ thống mở màn 2 chỉ xem), màn 3 bảng *Đang vận chuyển* (dòng mở phiếu), màn 5 Phiếu kho, các bảng danh sách khác của Kho. Không áp cho bảng dòng **trong biểu mẫu** (nút xóa dòng của phiếu) và bảng con trong màn chi tiết (danh sách thủ kho) | Phần B (màn 1, 2), phần C (màn 3, 5) |
| D17 | **Chủ dự án chốt 14/12/2026.** Phiếu kho **không có ô chi phí kèm lần nhập** (bỏ ô *Chi phí kèm lần nhập (chưa VAT)* và công tắc *Cộng vào giá vốn* trên màn và bản in). Thủ kho chỉ nhập số lượng; đơn giá lấy từ đơn mua hàng. Chi phí mua (vận chuyển, bốc xếp, thuế nhập khẩu) làm thành **chứng từ phân bổ chi phí mua** riêng trong phần tiền, do kế toán hoặc thu mua lập sau khi có hóa đơn, một hóa đơn chia được cho nhiều phiếu nhập, ghi vào sổ bằng dòng chỉ giá trị (giống *Landed Cost Voucher* của ERPNext). Theo chuẩn mực kế toán số 02 đoạn 06, chi phí vận chuyển, bốc xếp khi mua thuộc giá gốc hàng tồn; giá vốn quản trị dùng để định giá bán để ở bảng riêng (màn Giá NVL), không đổi sổ kho. Cột `extra_cost`, `extra_cost_in_stock`, `extra_cost_note` giữ trong cơ sở dữ liệu, mặc định 0 | Phần C (màn phiếu); chứng từ phân bổ: phần tiền |
| D18 | **Chủ dự án chốt 14/12/2026.** **Thủ kho không thấy và không nhập tiền** trên mọi loại phiếu; chỉ người có `stock_value.read` mới thấy giá, thành tiền, giá trị. Giá do máy điền: phiếu nhập theo ĐMH lấy giá dòng ĐMH (đã có); phiếu nhập không theo ĐMH lấy **giá mua gần nhất** của mã, không có thì 0; người có `stock_value.read` vẫn sửa được giá trên phiếu nháp. Máy chủ bỏ qua `unit_cost` gửi từ người thiếu quyền và trả `null` cho họ ở **cả phiếu nhập thường** (hiện đang trả giá người lập gõ). **Không** có nhãn *chờ kế toán điền giá*. Nhận hàng ghi trên ĐMH vẫn tự sinh phiếu nhập (đồng bộ hai chiều, `po_receipt_sync.py`). **Giá ĐMH đổi sau khi đã nhận** thì tác động lên giá vốn bằng **một chức năng riêng, làm sau** (gộp phần *giá tạm* của plan 0.6 mục 4.9: nhãn giá tạm, nhắc sau N ngày, nút cập nhật giá chính thức đều dời sang chức năng đó) | Phần A cụm (e) thu gọn: điền giá tự động + che giá; màn phiếu: phần C |
| D19 | **Chủ dự án chốt 14/12/2026, thay một phần D18.** Giai đoạn đầu **chưa đưa kế toán vào luồng kho**. **Giá trị hàng dựa vào ĐMH**; trên phiếu kho **không ai sửa giá** (bỏ câu *người có `stock_value.read` vẫn sửa được giá trên phiếu nháp* của D18). Khi giá dòng ĐMH đổi (nút **Sửa giá** của ĐMH, `purchase_order/reprice_service.py`, hoặc Lưu thường đổi giá dòng đã nhận), máy **tự cập nhật phiếu kho và tồn kho** theo giá mới: sổ chỉ ghi thêm nên máy lập ngầm một phiếu điều chỉnh giá trị (`is_auto`, `qty = 0`, trỏ từng dòng nhập gốc) và xác nhận ngay; phần chênh ứng với hàng còn tồn cộng vào giá trị tồn, phần ứng với hàng đã xuất đưa vào chi phí theo luật đã có của điều chỉnh giá trị (tệp 01). **Chủ dự án chốt 15/12/2026 (hướng B):** *hàng còn tồn* chỉ là hàng còn lại của **chính lần nhập** (dòng tồn cùng kho, thương hiệu, tình trạng, lô với dòng nhập); hàng cùng mã ngoài ĐMH ở kho khác **không đổi giá trị**; hàng đã chuyển sang kho khác tính như đã đi, phần của nó vào chi phí (lần theo phiếu chuyển để sau). Giao nhiều lần, hoặc nhiều ĐMH khác nhau, cùng vào một dòng tồn thì các lần chia nhau hàng còn lại theo số nhập (phiếu nhập giá tay không tính). *Giới hạn đã biết* (bản rà vòng 9 GH1 đến GH6, đều hiếm; ví dụ dùng giá 1 vì hộp *Sửa giá* không nhận giá 0, hàng tặng đi bằng loại nhập giá 0 riêng; để làm cùng hướng C lần theo từng phiếu; mọi ca vẫn giữ tổng vào tồn + vào chi phí đúng, không dòng âm, sổ khớp). GH1, hàng đi rồi về không về đúng giá ĐMH: hủy phiếu xuất lập trước lần sửa giá, ví dụ ĐMH 100 cái giá 1.000, xuất 50, sửa 1.200 (HL 50 cái = 60.000, 10.000 vào chi phí), hủy phiếu xuất thì HL 100 cái = 110.000 (đúng ra 120.000), sửa về 1.000 thì HL 90.000, chi phí còn +10.000; hàng chuyển đi rồi chuyển về, ví dụ 60 cái giá 1.000 ở HL chuyển hết sang BS, sửa giá 1.200 (12.000 vào chi phí vì hàng đã đi), chuyển 60 cái về HL (60.000), sửa về 1.000 thì HL còn 48.000 và chi phí +12.000. Ca xấu nhất: lúc hàng ở BS sửa 2.000, chuyển về, sửa 1 rồi về 1.000 thì HL 60 cái còn 0 đồng. Các ca dưới dùng bộ dựng chung: ĐMH A 60 + ĐMH B 40 cùng HL, tặng 200 giá 0, xuất 150 (HL 150 cái = 50.000). GH2: một ĐMH từng giảm giá vượt giá trị dòng tồn (phần vượt vào chi phí), sau đó dòng tồn có hàng mới vào, rồi chính ĐMH đó sửa giá lên rồi xuống thì dòng tồn không về như cũ; ví dụ ĐMH A 60 + ĐMH B 40 cùng HL, tặng 200 giá 0, xuất 150 (HL 50.000), A sửa 1, nhập tay 50 cái giá 1.000 (HL 50.000), A sửa 500 rồi về 1 thì HL còn 40.060 (đúng ra 50.000). GH3: hai ĐMH cùng bị kẹp rồi một ĐMH tăng lại thì số giữa chừng phụ thuộc đường đi: A sửa 1, B sửa 1, A về 1.000 thì HL 50.000 trong lúc B vẫn giá 1 (chỉ B sửa 1 thì HL 10.040); B về 1.000 thì HL về đúng 50.000. GH4: hủy phiếu nhập đã kẹp mà phần kẹp đã được phiếu nhập khác cùng ĐMH hoàn: một ĐMH hai phiếu 60 + 40, tặng 200, xuất 150, sửa 1, sửa 500, hủy phiếu 2, sửa 1.000 thì HL 110 cái = 30.000, chi phí của ĐMH còn +20.000 dù giá đã về 1.000 (hủy phiếu 2 ngay ở giá 1.000 thì 36.666,67). GH5: hủy phiếu nhập rút hàng theo giá bình quân nên mang theo một phần tiền sửa giá của ĐMH khác cùng dòng tồn: A sửa 1, B sửa 1.100, hủy phiếu nhập A thì HL 90 cái = 32.400. GH6 (đã đóng 15/12): hai người sửa giá cùng một ĐMH, hoặc phiếu nhập cùng dòng tồn xác nhận đúng lúc máy tính lại giá; máy khóa dòng tồn trước khi đọc số nên đọc được số sau lần ghi kia. Màn phiếu nhập hiện giá mới kèm dòng *giá đã cập nhật theo ĐMH ngày ...*. Phiếu nhập không theo ĐMH vẫn lấy giá mua gần nhất, không có thì 0. Thay cho *chức năng riêng làm sau* của D18 | Phần A cụm (e) |

## 12. Điểm tự quyết khi lập trình

Người lập trình ghi vào đây mỗi điểm về màn mà tài liệu chưa nói và mình đã tự chọn, mỗi điểm một dòng.

Các dòng của bản 0.2 về menu cũ, M4 Tồn kho sản xuất và M7 Danh mục kho cũ **bỏ**, vì các màn đó đã thay bằng màn 1, 2, 4, 8 (xem lịch sử git của
tệp nếu cần). Các dòng còn giữ dưới đây nói về màn đang chạy tới đợt 2: danh sách phiếu M1, biểu mẫu phiếu M2, sổ giao dịch và báo cáo M5, M6.

| Ngày | Màn | Điểm | Đã chọn |
|---|---|---|---|
| 11/12/2026 | M1 | Ô trạng thái | Ba lựa chọn ngoài từng trạng thái: *Nháp và đã xác nhận* (mặc định, gửi `status__in=1,2`), *Mọi trạng thái*. Thay bằng thẻ trạng thái của màn 5 ở đợt 2 |
| 11/12/2026 | M1 | Lọc kho | Chỉ liệt kê kho bật sổ kho sản xuất, không gồm kho tổng; chọn kho thì ra cả phiếu có kho đó là kho nhận |
| 11/12/2026 | M1 | Lọc người lập | Ô chọn luôn có *Phiếu tôi lập*; ai có quyền xem tài khoản thì tìm thêm tài khoản khác theo tên (`created_by` là id tài khoản) |
| 11/12/2026 | M1 | Cột *Tổng tiền* | Hiện khi máy chủ trả số, trống khi máy chủ trả rỗng; giao diện không tự che |
| 11/12/2026 | M1 | Phiếu gốc và phiếu hủy | Nhãn *Phiếu hủy của ...* dưới số phiếu là liên kết sang phiếu gốc; phiếu gốc đã hủy có liên kết *Phiếu hủy ...* dưới trạng thái |
| 11/12/2026 | M2 | Nút *Kiểm tồn* | Phiếu nháp có nút *Kiểm tồn*: đang sửa dở thì lưu trước rồi gọi xem trước. Lưu nháp xong cũng tự kiểm tồn. Sửa phiếu sau lần kiểm thì cột tồn trước / tồn sau để trống tới lần kiểm kế |
| 11/12/2026 | M2 | Xác nhận khi đang sửa dở | Lưu trước rồi mới xem trước và mở hộp xác nhận |
| 11/12/2026 | M2 | Tồn trước / tồn sau của phiếu chuyển | Hiện theo kho giao (chỗ có thể thiếu); hộp xác nhận hiện cả hai kho |
| 11/12/2026 | M2 | Lỗi không phải lỗi chặn | Nêu nguyên văn trong hộp thoại xác nhận / hủy |
| 11/12/2026 | M2 | Tình trạng hàng trên dòng | **Hết hiệu lực** từ bản 0.3: máy ghi theo loại kho con (mục 6.2) |
| 11/12/2026 | M2 | Thương hiệu nhận để trống | Coi là bằng bên giao, gửi đúng giá trị đó lên máy chủ; ô khác bên giao tô vàng |
| 11/12/2026 | M2 | Ô *Công ty mua*, cột giá bán | Nhận ra loại bán theo MÃ loại nhập xuất: *Công ty mua* khi `XUAT_BAN_NB`; giá bán khi `XUAT_BAN_NB` hoặc `XUAT_BAN_GC` (hoặc dòng đã có giá bán) |
| 11/12/2026 | M2 | Tiền trên phiếu | Không tự che theo quyền: phiếu nhập luôn có cột giá; loại khác có cột thành tiền khi máy chủ trả số |
| 11/12/2026 | M2 | Cột Lô | Ô chỉ hiện lô đang có trên dòng và giữ nguyên khi lưu. Chọn lô, tạo lô nhanh làm cùng màn Lô |
| 11/12/2026 | M2 | Nhập theo đơn vị khác | Nút trên dòng mở bốn ô: đơn vị giao dịch, số theo đơn vị đó, hệ số, giá một đơn vị giao dịch (chỉ phiếu nhập); ô số thực chỉ hiện số quy đổi (máy chủ tính) |
| 11/12/2026 | M2 | Giá gồm VAT | Phiếu nhập có cột VAT % (ẩn ở bảng rút gọn); có VAT thì dưới ô đơn giá hiện dòng nhỏ *giá gồm VAT* |
| 11/12/2026 | M2 | Ô dòng màn không sửa | Ngày hàng về của tồn ban đầu, lô nhận, dòng gốc, dòng đơn mua: gửi lại đúng giá trị đang có khi lưu |
| 11/12/2026 | M2 | Nhân sự yêu cầu | Ô chọn nhân sự tìm theo mã, tên (id NHÂN SỰ); cần quyền xem nhân sự |
| 11/12/2026 | M2 | Thiếu quyền | Thiếu quyền xem danh mục kho thì báo ở đầu phiếu; mở `/inventory/docs/new` mà không có quyền tạo phiếu thì báo không có quyền. Mã chưa có đơn vị hiện mờ |
| 11/12/2026 | M2 | Chọn kho | Bản 0.3: chỉ kho con đang dùng, dạng *Kho › kho con* (mục 6.1). Chọn kho có gắn công ty thì điền sẵn công ty khi ô còn trống |
| 12/12/2026 | M2 | Kiểm kê bản nhẹ | Nút *Lấy tồn sổ của kho* chỉ khi phiếu điều chỉnh đã lưu. Cột *Tồn sổ*, *Số đếm* chỉ khi phiếu có dòng đếm; ô số đếm trống ghi *Chưa đếm*, khác số 0. Công tắc *Ẩn tồn sổ* không lưu |
| 11/12/2026 | M5, M6 | Một màn chung cho mọi báo cáo | Ô lọc dựng theo `filters`, cột theo `columns` máy chủ trả; tên tham số trên đường dẫn trùng `key` của ô. Cột đầu ghim, 50 dòng một trang; điện thoại mỗi dòng một thẻ |
| 11/12/2026 | M5, M6 | Ô có mặc định để trống | Về lại mặc định; ô chọn có mặc định hoặc bắt buộc không có mục *tất cả*; ô bắt buộc còn trống ghi *(bắt buộc)* |
| 11/12/2026 | M5, M6 | Ô Kho | Bản 0.3: liệt kê Kho tổng, kho vật lý, kho con (dạng *Kho › kho con*); ô thương hiệu có *Dùng chung*; ô danh mục người xem thiếu quyền đọc thì ẩn |
| 11/12/2026 | M5, M6 | Xuất Excel | Nút trên đầu trang, chỉ hiện khi có `stock.export`; gửi đúng bộ lọc và thứ tự đang xem, không gửi trang |
| 11/12/2026 | M6 | Bỏ danh sách bên trái | **Hết hiệu lực** từ bản 0.3: màn 11 theo bản phác có danh sách bên trái (mục 5.5) |
| 14/12/2026 | 3, 7 | Hàng đang vận chuyển khi mở dòng | Dòng kho con *Hàng đang đi đường* mang số, phiếu là dòng chi tiết không cộng (rà phần C vòng 2, M1) |
| 14/12/2026 | 3 | Bảng nhiều cột kho (20 kho vật lý phải cuộn ngang) | A1 chốt sau lần soát: ghim *Mã*, *Tên hàng* bên trái; ghim *Kho tổng* bên phải, luôn đứng cuối bảng (sau *Tình trạng*), có viền trái. Chưa làm hàng tiêu đề nhóm Nhà máy / Gia công / Thương mại, chờ chủ dự án xem màn thật. Ghim phải do màn quy định nên áp cho mọi người; ghim *Tên hàng* với người đã lưu bố cục cột cũ thì cần bấm *Khôi phục mặc định* ở menu *Cột* |
| 14/12/2026 | 3, 7 | Số của dòng chi tiết phiếu đang chuyển | Vẫn ghi số của phiếu nhưng để trong ngoặc, chữ xám (cùng cách ghi số *không tính* như *(Hủy 30)*), để biết mỗi phiếu chở bao nhiêu |
| 14/12/2026 | 3 | Bảng *Đang vận chuyển* khi lọc một kho | Gửi `site_id` của ô *Có hàng ở kho*; máy chủ chỉ trả phiếu đi / đến kho đó, bảng thêm cột *Hướng* (*Chuyển đi* / *Chuyển tới*) |
| 14/12/2026 | 7 | Hướng phiếu khi máy chủ không trả `direction` | Ghi *Đang vận chuyển* kèm cả hai đầu *từ → tới*, không đoán hướng theo tên kho |
| 14/12/2026 | 7 | Kỳ không có phiếu | Bảng sổ luôn có dòng số dư nên không bao giờ rỗng: thêm câu *Không có phiếu nào trong kỳ này.* dưới bảng |
| 14/12/2026 | 7 | Cột *Tồn sau* khi số dư bằng 0 | Ghi *0* (tồn đầu kỳ 0, xuất hết); các cột số lượng khác vẫn để trống khi 0 |
| 14/12/2026 | 7 | Dòng số dư khi thiếu quyền tiền | Vẫn hiện (số lượng từ `moves_opening_qty`), ô tiền trống |
| 14/12/2026 | 3, 7, 8 | Mức chung, thiếu quyền ĐMH (A1 báo trước, tên trường tạm `level_common`, `can_see_incoming`) | Mức ghi kèm *(mức chung)*; thiếu quyền ĐMH thì ô *ĐMH đang về* ghi *—*, tiêu đề cột ghi *cần quyền xem ĐMH* thay *chưa tính*, ô số màn 7 ghi *ĐMH đang về (cần quyền xem ĐMH)* |
| 14/12/2026 | 8 | Đổi cách xem | Xóa khỏi đường dẫn các ô lọc cách xem mới không dùng (rà phần C vòng 2, gợi ý 1) |
| 14/12/2026 | 1 | Mã liên kết và thứ tự dòng (A1 chốt sau lần soát) | Mã liên kết (`alias`) hiện thành dòng phụ chữ xám nhỏ dưới tên ở cột *Kho*, cắt một dòng khi dài (tên pháp lý), rê chuột xem đủ; trống thì không có dòng phụ. Kho vật lý giữ đúng thứ tự máy chủ trả (`sort_order` rồi mã, như cột kho của màn 3), giao diện không xếp lại theo mã; chỉ kho ngừng dùng xuống sau. Kho tổng vẫn đầu, hai kho hệ thống vẫn cuối |
| 14/12/2026 | 1 | Mở dòng bằng bàn phím (D16) | Bảng dùng chung có tùy chọn `rowKeyboardOpen` (mặc định tắt): hàng nhận Tab, Enter mở hàng; Enter trong ô nhập nằm trong hàng không mở. Màn 1 bật |
| 14/12/2026 | 2 | Kiểm xong | Nút ở từng dòng hàng của kho con Chờ kiểm (A1 chốt theo dòng), dải đầu kho con chỉ ghi cách làm; cần cả `stock_doc.create` và `stock_doc.approve`. Đường `qc-done` chưa có (cụm c) nên nút và câu hướng dẫn **ẩn** bằng công tắc `qcDone` ở `config/stock-features.ts`; cụm (c) lên thì bật. Hai ô số đạt / không đạt là ô số chung (dấu chấm ngăn nghìn, dấu phẩy thập phân) |
| 14/12/2026 | 2 | Bảng kho con: Mức tối thiểu, Tình trạng | Bảng kho con không có cột Mức tối thiểu (A1 chốt: mức đặt ở kho vật lý); cột Tình trạng chỉ có ở Lỗi (*Chờ xử lý*) và Hủy (*Chờ tiêu hủy*) |
| 14/12/2026 | 2 | Kho hệ thống chỉ xem (D3) | Không *Sửa kho*, *Sửa kho con*, *Lập phiếu*, *Kiểm xong*, *Lập phiếu chuyển ra*; không có dòng Thủ kho (kho hệ thống không giao thủ kho). Kho vật lý ngừng dùng cũng không có *Lập phiếu* |
| 14/12/2026 | 2 | Ô số lỗi / chờ kiểm | Một ô *Mã có hàng lỗi / đang chờ kiểm* ghi *x / y* màu cam như bảng sáu ô; ô *Lần giao ĐMH đang về* ẩn (D5) nên còn năm ô |
| 14/12/2026 | 2 | Giữ hộ ở bảng kho con | Cột Giá bình quân, Giá trị vẫn có (người có quyền tiền) nhưng ô ghi *-*, không xếp được |
| 14/12/2026 | 2 | Chuyển giữa kho con (D15) | Nút *Chuyển giữa kho con* ở đầu khối tồn mở hộp: kho con đi, kho con đến (cùng kho vật lý, đang dùng, đã bật sổ), mã (dòng tồn còn hàng của kho con đi, đọc từ `GET /api/stock/balances` vì bảng kho con chưa có lô, chủ hàng), số lượng, ghi chú; *Ghi nhận* gọi `internal-move`, sổ ghi ngay, CHỈ khi cả hai đầu là kho con thường (N4-1). Kho con đi HOẶC kho con đến là Lỗi / Hủy (ví dụ hàng lỗi sửa xong đưa về Dùng được) thì không gọi đường đó: nút đổi thành *Mở phiếu chuyển lỗi / hủy*, mở phiếu chuyển điền sẵn (ghi lý do, qua bước xác nhận). *Lập phiếu chuyển ra* ở Lỗi / Hủy mở thẳng phiếu chuyển, không qua hộp; chuyển sang kho vật lý khác đi bằng liên kết cuối hộp. Kho hệ thống, kho ngừng dùng, người thiếu `stock_doc.create` không có nút. Ô số lượng là ô số chung: dấu chấm ngăn nghìn, dấu phẩy thập phân (gõ *1.000* là một nghìn), dưới ô ghi *Sẽ chuyển 1.000 Cái*. Ô không điền sẵn số tồn (bấm vào gõ tiếp từng thành *1001.000*); nút *Chuyển hết N* điền số tồn, bấm vào ô là bôi đen hết nên gõ là thay số cũ. Phiếu chuyển lỗi / hủy mở ra đã có Loại nhập xuất qua tham số `reason_code`: vào Lỗi / Hủy là *Phát hiện lỗi*, ra khỏi Lỗi / Hủy là *Xử lý xong* (L6 của lượt chạy thử 14/12). Ô chọn kho con, câu báo, thông báo ghi kho con kèm kho vật lý, *Dego Cần Thơ › Lỗi* (L7, cùng dạng máy chủ và phần C). Hộp mở với kho con đang chọn; chưa chọn thì kho con Dùng được đầu tiên đang có hàng. Đổi kho con đi thì ô mã bỏ ngay dòng của kho con cũ, không chờ tải xong |
| 14/12/2026 | 4 | Hộp Thêm / sửa kho | Không có nút *Xóa kho* (D7), kho vật lý chỉ ngừng dùng. Hộp *Thêm kho* có bảng kho con điền sẵn theo mẫu của loại địa điểm, đổi loại thì điền lại; sửa tên, mã (trống thì máy gợi ý), loại, phân loại hàng nhận, thêm, xóa, đổi thứ tự rồi gửi cùng `POST /api/stock/sites` (`subs`); xóa hết dòng thì chặn (máy chủ nhận bảng rỗng sẽ tạo theo mẫu). Mã kho kế toán, mã liên kết của kho con nằm ở dòng mở rộng (D8), dòng nào đã có hai mã đó thì mở sẵn; hộp *Thêm kho* không có dòng mở rộng vì `SiteSubIn` không nhận hai mã đó. Cột *Đang có hàng* ghi *N mã* theo `item_count`. Kho đã có: nút *Thêm kho con* cần `warehouse.create`, nút xóa kho con đã lưu cần `warehouse.delete` (dòng mới chưa lưu luôn bỏ được); bảng *Mẫu kho con* chỉ ở hộp *Thêm kho*. Lưu dừng giữa chừng (một việc kho con bị máy chủ từ chối): việc đã xong ghi ngay vào bảng trong hộp (dòng mới nhận mã thật, dòng đã xóa rời bảng), bấm *Lưu* lần nữa chỉ gửi phần còn lại; câu lỗi nêu tên kho con hỏng ngay trong hộp |
