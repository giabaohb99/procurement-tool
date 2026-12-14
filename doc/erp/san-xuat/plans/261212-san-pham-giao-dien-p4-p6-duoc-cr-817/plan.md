# Giao diện sớm cho phần Sản phẩm P4 đến P6: định mức, cặp mã nhà cung cấp, lịch sử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026 (chạy tiếp với mặc định của mọi câu chờ chốt); đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) B1 đến B11, C1 | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Trạng thái kế hoạch: **chưa làm, đủ điều kiện bắt đầu** (nhánh `feature-product`; số CR đã giữ chỗ ở `change-log.md`, commit `d23143287`). Lượt gộp
`origin/erp-v2` vào `feature-product` đã xong ở commit `6e6a165f9`; điểm soát sau gộp ở [phase 01](phase-01-nen-chung.md) mục 1 đã đạt.

Căn cứ: [api.md](../../tai-lieu-ky-thuat/api.md) mục *Định mức*, *Cặp mã nhà cung cấp*, *Lịch sử*; [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md)
B03, B04, B08, B13, B15; việc để P9 ở phase 02 của [P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/phase-02-man-hinh.md),
[P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/phase-02-man-hinh.md), [P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/phase-02-man-hinh.md).
Khuôn tab theo quyền: tab *Tồn kho* (duoc-CR-813, `modules/production/components/product-stock-tab.tsx`).

## 1. Mục đích

Backend P4, P5, P6 đã có đủ đường nhưng chưa có màn nào gọi; mọi kiểm tra bằng tay hiện phải dùng `curl`. Kế hoạch gốc dồn màn vào P9. Anh Được
muốn có giao diện sớm để **nhìn được dữ liệu và bấm thử vòng đời** trước khi P7 nạp dữ liệu thật. Đợt này làm **phạm vi nhỏ nhất dùng được** ngay
trên trang chi tiết sản phẩm có sẵn (`/production/products/:id`), cộng một màn duyệt cặp mã chờ duyệt. Không thay sheet nào trọn vẹn (thay sheet là
việc của P9 sau khi có dữ liệu P7).

## 2. Phạm vi

| Làm ở đợt này | Để P9 (lý do ở [mục 4](#4-điều-tự-quyết)) |
|---|---|
| Tab **Định mức** (gác `bom.read`): danh sách mọi bản của mã, tự tải chi tiết bản mặc định: đầu phiếu, dòng thành phần, cảnh báo | Biểu mẫu lập bản, sửa đầu phiếu, sửa dòng (B04 phần nhập), *Lập bản sửa*, xóa nháp |
| Nút **Lên hiệu lực** (bản Nháp hoặc Chờ duyệt), **Đặt mặc định**, **Hết hiệu lực** (ghi chú bắt buộc) theo `bom.approve` | So hai phiên bản từng dòng (B08), danh sách định mức đủ bộ lọc (B05), tra ngược (B06) |
| **Bung lượng thử** một bản (một tầng hoặc mọi tầng) | Phiếu in B04 (`/print`) |
| **Xuất Excel** một bản (`bom.read` và `bom.export`) | Thẻ sản phẩm `/card` trên trang chi tiết và trên dòng yêu cầu sản xuất (B03) |
| Tab **Mã nhà cung cấp** (gác `bom.read` hoặc `supplier.read`): xem, thêm, sửa, đặt mặc định, ngưng, mở lại, xóa, duyệt các cặp chọn | Màn tra ngược B13 đủ bộ lọc, xuất Excel B13 |
| Màn **Duyệt mã nhà cung cấp** (gác `product.approve` và một trong `bom.read`, `supplier.read`): cặp chờ duyệt mọi mã, chọn nhiều, duyệt | Ma trận nơi được phép B12, ô chọn nơi gia công |
| Tab **Lịch sử thay đổi** của mã (`object=product`) và khối lịch sử của bản trong tab Định mức (`object=bom`), hiện đúng ô bị che | Màn tổng B15; lịch sử tên pháp lý (chưa có màn pháp lý) |
| Bài HDSD ngắn cho ba tab và màn duyệt (chạy seed khi gộp `erp-v2`) | Bài HDSD đầy đủ khi P9 thay màn |

## 3. Chức năng và phase

Thứ tự làm: **01 → 04 → 02 → 03 → 05** (khối lịch sử của bản ở phase 02 dùng component của phase 04).

| Phase | Nội dung | Ước lượng | Trạng thái |
|---|---|---|---|
| [01](phase-01-nen-chung.md) | Nền chung: kiểu, gọi API, hook, khóa truy vấn, hàm định dạng số dạng chuỗi, chỗ gắn tab mới | 1 ngày | Chưa làm |
| [04](phase-04-tab-lich-su.md) | Tab Lịch sử thay đổi, component dòng thời gian dùng lại cho bản | 1,5 ngày | Chưa làm |
| [02](phase-02-tab-dinh-muc.md) | Tab Định mức: danh sách bản, chi tiết, cảnh báo, ba nút vòng đời, bung lượng, xuất Excel | 2,5 ngày | Chưa làm |
| [03](phase-03-tab-ma-ncc-va-man-duyet.md) | Tab Mã nhà cung cấp và màn Duyệt mã nhà cung cấp, `routes.test.ts` mới của phân hệ | 3 ngày | Chưa làm |
| [05](phase-05-kiem-thu.md) | Dựng dữ liệu bằng API, ca bấm tay (ảnh 1440 mọi ca, ảnh 390 chỉ ca đại diện), HDSD | 1,5 ngày | Chưa làm |

Tổng khoảng **9,5 ngày** một người (bản 0.1 ghi 7,5 ngày là lạc quan, xem mục F của lượt rà). Các phase làm **nối tiếp**, không chia song song (02, 03,
04 cùng sửa `config/product-detail-tabs.tsx`).

**Xong khi:** người có `bom.read` mở một mã có định mức thấy bản mặc định kèm dòng và cảnh báo (đúng một lượt gọi chi tiết, không gọi bung), bấm được
ba nút vòng đời khi có `bom.approve`, bung được 1.000 đơn vị ra bảng vật tư; người có `supplier.read` thấy tab Mã nhà cung cấp, người có `product.write`
thêm được cặp mới (về chờ duyệt), người có `product.approve` duyệt được ở cả tab lẫn màn duyệt; người thiếu `bom.read` không thấy tab Định mức và thấy
*Không đủ quyền xem* (hoặc *đã che* trong bản chụp) ở ô định mức trong lịch sử; ba cổng (typecheck 0, lint 0 lỗi, vitest `src/modules/production` xanh)
và đủ ca bấm tay ở [phase 05](phase-05-kiem-thu.md).

## 4. Điều tự quyết

| # | Quyết | Lý do | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Tab Định mức **chỉ xem cộng ba nút vòng đời**, không có biểu mẫu sửa | Biểu mẫu B04 là phần lớn nhất (ô chọn thành phần theo `item_role__in`, `LinesTable` sửa được, luật đơn vị, khối lượng riêng, bốn bẫy biểu mẫu), riêng nó khoảng 3 ngày; dữ liệu thật đến từ script P7, không gõ tay | Thêm phase *Biểu mẫu bản nháp* dùng `LinesTable`, gọi `POST /api/boms`, `PATCH`, `PUT .../lines`, `POST .../revise`, `DELETE` |
| 2 | Mở tab là **tự tải chi tiết bản mặc định** (ghi *xem công thức*), **đã chốt 14/12/2026** | Người mở tab Định mức là để xem công thức; backend chống lặp 10 phút mỗi (người, bản); `staleTime` 5 phút, tắt `refetchOnWindowFocus`; danh sách bản (`GET /api/boms`) không ghi nhật ký | Thêm nút *Xem công thức*: chi tiết chuyển thành tải khi bấm, sửa `product-bom-tab.tsx` và bài kiểm *mở tab gọi đúng 1 lượt chi tiết* |
| 3 | Bung lượng **làm ở đợt này**, gọi bằng `useMutation` khi bấm | Đây là cách duy nhất soát bằng mắt hàm bung lượng (Kho K2, P8 phụ thuộc) trước khi có dữ liệu thật; đường ghi *xem công thức* nên không gọi lúc mở | Bỏ `bom-explode-panel.tsx` và hook của nó, P9 làm lại trong B04 |
| 4 | Xuất Excel một bản làm, **in để P9** | Xuất chỉ là một nút `downloadFile`; in cần dựng trang in riêng ngoài khung | Thêm route trang in ở `app-router.tsx` gọi `/print` |
| 5 | **Không dùng** thẻ `/card` | Trang chi tiết đã có danh sách bản nên thẻ trùng phần định mức; phần pháp lý của thẻ chưa có màn để trỏ tới; thẻ phục vụ chính là dòng yêu cầu sản xuất (chưa có) | Thêm `product-card-summary.tsx` đặt đầu tab Định mức, gọi `GET /api/products/{id}/card` |
| 6 | Dòng định mức hiện bằng `DataTable` chỉ đọc (nạp đủ dòng, `idColumn={false}`, xếp ở trình duyệt), không dùng `LinesTable` | `LinesTable` dành cho bảng dòng chứng từ sửa được; bảng chỉ đọc dưới 200 dòng thì `DataTable` có sẵn `mobileCard` cho khổ 390 | P9 biểu mẫu sửa dùng `LinesTable`; bảng xem đổi sang `LinesTable` chế độ chỉ đọc nếu phòng cần ghim cột |
| 7 | Màn **Duyệt mã nhà cung cấp** làm ở đợt này, bản tối giản (chỉ cặp chờ duyệt, lọc nhà cung cấp, tìm) | Người duyệt không biết mã nào có cặp chờ duyệt thì nút duyệt trong tab vô dụng; P7 sẽ đổ hàng trăm cặp chờ duyệt (lý do đường duyệt nhận 500 id) | Bỏ trang, mục menu, `app-routes`; P9 gộp vào màn B13 lọc *Chờ duyệt* |
| 8 | Tab Lịch sử thay đổi **giữ nguyên** khối *Hoạt động* (`AuditTimeline`) ở tab Thông tin | Khối đó thuộc lớp dùng chung `shared/crud`; tab mới cho thấy ô đổi, giá trị cũ, mới mà khối cũ không có | P9 thêm cờ cấu hình ẩn khối *Hoạt động* cho Sản phẩm ở `shared/crud/types.ts` |
| 9 | Lịch sử mặc định `views=none` (ẩn lượt *xem công thức*), có công tắc hiện | Cùng mặc định với `/api/audit-logs` (`include_views`); backend mặc định `all` nên phải gửi rõ `none` | Đổi mặc định trong `use-product-history.ts` |
| 10 | Số lẻ dùng hàm riêng của phân hệ `formatDecimal`, **xử lý bằng chuỗi, không qua `Number`**; ô trống hiện `—` | `formatQuantity` cắt còn 3 số lẻ; `qty`, `conversion_factor` lưu 18 chữ số, 6 số lẻ, vượt độ chính xác của số thực | Đưa hàm lên `shared/utils/` nếu phân hệ khác cần |
| 11 | Ô *Tình trạng hàng* của cặp mã lấy `STOCK_CONDITION` sinh tự động **lọc giá trị 1 đến 3** | Bộ mã có thêm 4 (*Chờ kiểm*, của Kho) mà cặp mã nhận 1 đến 3 (gửi 4 là 422) | Khi backend tách bộ mã riêng cho cặp mã thì đổi sang bộ đó, bỏ bộ lọc |
| 12 | **Giữ hai tab cũ nguyên chỗ** trong `product-crud.tsx`, chỉ đổi thành `tabs: [<hai tab cũ>, ...PRODUCT_P4_P6_TABS]`; ba tab mới ở `config/product-detail-tabs.tsx` | `product-crud.tsx` bị cả duoc-CR-813 lẫn Kho (bao-CR-810) sửa trên `erp-v2`; `feature-product` còn gộp sau, chuyển cả mảng là dễ xung đột và dễ mất hay nhân đôi tab | Chuyển cả mảng ra tệp riêng khi không còn ai sửa song song |
| 13 | Tab Mã nhà cung cấp gác bằng `showWhen(row, can)` (có sẵn sau lượt gộp) để biểu diễn *một trong hai* quyền; tab Định mức dùng `permission` | `permission` chỉ nhận một khóa; `showWhen` nhận hàm `can` | Không cần sửa `shared/crud` |
| 14 | HDSD viết ở đợt này nhưng **chỉ chạy seed khi `feature-product` gộp `erp-v2`** | Nhánh chưa lên dev; bài trỏ màn chưa có trên dev thì người dùng đọc không thấy gì | Chạy seed ngay trên local để soát chữ, không chạy trên dev |
| 15 | Lỗi 400 của duyệt lô **hiện nguyên chuỗi** backend trả (các câu nối bằng `; `), không tách, không bắt id | Backend chỉ trả một chuỗi, không có `details`; phân tích chữ là trói giao diện vào câu chữ backend | Backend trả danh sách lỗi theo id thì hộp xung đột ánh xạ về dòng đã tick |
| 16 | Phạm vi duyệt (`product.approve`) hẹp hơn phạm vi đọc là **chấp nhận**: lô có cặp ngoài phạm vi thì cả lô hỏng, hiện đúng câu backend, giữ tick | Luật cả lô hoặc không gì của P5; câu chung *Không có cặp mã id N* cố ý không lộ id có thật hay không | Backend trả lỗi từng id thì giao diện gỡ tick dòng ngoài phạm vi |

## 5. Câu chờ chốt

Anh Được duyệt 14/12/2026: chạy tiếp với mặc định của cả bốn câu.

1. Bản phác HTML (`mockup-*.html`): **không**; dùng bản phác chữ ở phase 02 đến 04 và ảnh chụp sau phase 02 làm mốc duyệt.
2. Màn duyệt đặt ở menu *Sản xuất › Danh mục* tên *Duyệt mã nhà cung cấp*: **có**.
3. Tab Mã nhà cung cấp hiện cho mọi người có `supplier.read` (Trưởng phòng, Quản lý công ty, Thu mua, Kho, đã nhận ở quyết 1 của P5): **hiện**.
4. Mở tab Định mức là tự xem công thức bản mặc định (quyết 2): **có**.

## 6. Khác với cách làm hiện tại

Không áp dụng: đợt này không thay sheet nào (sheet *Bang chi tiet dinh muc*, sheet đồng bộ mã với nơi gia công vẫn chạy song song tới P9).

## 7. Nợ sang P9

Biểu mẫu bản nháp và bản sửa (B04 phần nhập); B05 danh sách định mức kèm xuất; B06, B07, B08 so phiên bản; B12; B13 đủ bộ lọc kèm xuất; phiếu in B04;
thẻ B03 ở trang chi tiết và dòng yêu cầu sản xuất; màn tổng B15; ẩn khối *Hoạt động* trùng với tab Lịch sử; cột *có định mức* trên danh sách mã; nhãn
ô lịch sử trả từ backend (`field_label`); lỗi duyệt lô theo từng id; HDSD đầy đủ.

## 8. Rủi ro chính

Chi tiết ở mục *Rủi ro* từng phase. Cao nhất: người nhập hiểu ngược chiều hệ số quy đổi (Kho đổi sai số lượng), giảm bằng câu *1 A = n B* luôn hiện
dưới ô; và xung đột khi gộp `feature-product` vào `erp-v2` ở `product-crud.tsx` (giảm bằng quyết 12).
