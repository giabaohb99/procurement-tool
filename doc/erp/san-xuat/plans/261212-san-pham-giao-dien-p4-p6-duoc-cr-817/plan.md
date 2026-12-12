# Giao diện sớm cho phần Sản phẩm P4 đến P6: định mức, cặp mã nhà cung cấp, lịch sử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp, chờ anh Được duyệt phạm vi và bản phác | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Trạng thái kế hoạch: **chưa làm** (nhánh `feature-product`; số CR đã giữ chỗ ở `change-log.md`, commit `d23143287`). Chặn bởi: lượt gộp
`origin/erp-v2` vào `feature-product` đang dở lúc viết (bốn tệp xung đột, có `shared/crud/types.ts`, `crud-detail-page.tsx`, `statuses.ts`), xem
[phase 01](phase-01-nen-chung.md) mục 1.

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
| Tab **Định mức** (gác `bom.read`): danh sách mọi bản của mã, chọn một bản xem đầu phiếu, dòng thành phần, cảnh báo | Biểu mẫu lập bản, sửa đầu phiếu, sửa dòng (B04 phần nhập), *Lập bản sửa*, xóa nháp |
| Nút **Lên hiệu lực**, **Đặt mặc định**, **Hết hiệu lực** (ghi chú bắt buộc) theo `bom.approve` | So hai phiên bản từng dòng (B08), danh sách định mức đủ bộ lọc (B05), tra ngược (B06) |
| **Bung lượng thử** một bản (một tầng hoặc mọi tầng) | Phiếu in B04 (`/print`) |
| **Xuất Excel** một bản (`bom.export`) | Thẻ sản phẩm `/card` trên trang chi tiết và trên dòng yêu cầu sản xuất (B03) |
| Tab **Mã nhà cung cấp** (gác `bom.read` hoặc `supplier.read`): xem, thêm, sửa, đặt mặc định, ngưng, mở lại, xóa, duyệt các cặp chọn | Màn tra ngược B13 đủ bộ lọc, xuất Excel B13 |
| Màn **Duyệt mã nhà cung cấp** (gác `product.approve`): cặp chờ duyệt mọi mã, chọn nhiều, duyệt | Ma trận nơi được phép B12, ô chọn nơi gia công |
| Tab **Lịch sử thay đổi** của mã (`object=product`) và khối lịch sử của bản trong tab Định mức (`object=bom`), hiện đúng ô bị che | Màn tổng B15; lịch sử tên pháp lý (chưa có màn pháp lý) |
| Bài HDSD ngắn cho ba tab và màn duyệt (chạy seed khi gộp `erp-v2`) | Bài HDSD đầy đủ khi P9 thay màn |

## 3. Chức năng và phase

| Phase | Nội dung | Ước lượng | Trạng thái |
|---|---|---|---|
| [01](phase-01-nen-chung.md) | Nền chung: kiểu, gọi API, hook, khóa truy vấn, hàm định dạng số, tách cấu hình tab | 0,5 ngày | Chưa làm |
| [02](phase-02-tab-dinh-muc.md) | Tab Định mức: danh sách bản, chi tiết, cảnh báo, ba nút vòng đời, bung lượng, xuất Excel | 2 ngày | Chưa làm |
| [03](phase-03-tab-ma-ncc-va-man-duyet.md) | Tab Mã nhà cung cấp và màn Duyệt mã nhà cung cấp | 2,5 ngày | Chưa làm |
| [04](phase-04-tab-lich-su.md) | Tab Lịch sử thay đổi, khối lịch sử của bản | 1 ngày | Chưa làm |
| [05](phase-05-kiem-thu.md) | Ma trận bài kiểm, ca bấm tay trên trình duyệt (chụp ảnh), HDSD | 1,5 ngày | Chưa làm |

Tổng khoảng **7,5 ngày** một người. Các phase làm **nối tiếp** (02, 03, 04 cùng sửa `config/product-detail-tabs.tsx`), không chia song song.

**Xong khi:** người có `bom.read` mở một mã có định mức thấy bản mặc định kèm dòng và cảnh báo, bấm được ba nút vòng đời khi có `bom.approve`, bung
được 1.000 đơn vị ra bảng vật tư; người có `supplier.read` thấy tab Mã nhà cung cấp, người có `product.write` thêm được cặp mới (về chờ duyệt), người có
`product.approve` duyệt được ở cả tab lẫn màn duyệt; người thiếu `bom.read` không thấy tab Định mức và thấy *Không đủ quyền xem* ở ô định mức trong
lịch sử; ba cổng (typecheck 0, lint 0 lỗi, vitest `src/modules/production` xanh) và đủ ca bấm tay ở [phase 05](phase-05-kiem-thu.md) có ảnh 1440 và 390.

## 4. Điều tự quyết

| # | Quyết | Lý do | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Tab Định mức **chỉ xem cộng ba nút vòng đời**, không có biểu mẫu sửa | Biểu mẫu B04 là phần lớn nhất (ô chọn thành phần theo `item_role__in`, `LinesTable` sửa được, luật đơn vị, khối lượng riêng, bốn bẫy biểu mẫu), riêng nó khoảng 3 ngày; dữ liệu thật đến từ script P7, không gõ tay | Thêm phase *Biểu mẫu bản nháp* dùng `LinesTable`, gọi `POST /api/boms`, `PATCH`, `PUT .../lines`, `POST .../revise`, `DELETE` |
| 2 | Mở tab là **tự tải chi tiết bản mặc định** (ghi *xem công thức*) | Người mở tab Định mức là để xem công thức; backend chống lặp 10 phút mỗi (người, bản); `staleTime` 5 phút, tắt `refetchOnWindowFocus` | Thêm nút *Xem công thức*: chi tiết chuyển thành tải khi bấm, sửa `product-bom-tab.tsx` và bài kiểm *mở tab không gọi chi tiết* |
| 3 | Bung lượng **làm ở đợt này**, gọi bằng `useMutation` khi bấm | Đây là cách duy nhất soát bằng mắt hàm bung lượng (Kho K2, P8 phụ thuộc) trước khi có dữ liệu thật; đường ghi *xem công thức* nên không gọi lúc mở | Bỏ `bom-explode-panel.tsx` và hook của nó, P9 làm lại trong B04 |
| 4 | Xuất Excel một bản làm, **in để P9** | Xuất chỉ là một nút `downloadFile`; in cần dựng trang in riêng ngoài khung | Thêm route trang in ở `app-router.tsx` gọi `/print` |
| 5 | **Không dùng** thẻ `/card` | Trang chi tiết đã có danh sách bản nên thẻ trùng phần định mức; phần pháp lý của thẻ chưa có màn để trỏ tới; thẻ phục vụ chính là dòng yêu cầu sản xuất (chưa có) | Thêm `product-card-summary.tsx` đặt đầu tab Định mức, gọi `GET /api/products/{id}/card` |
| 6 | Dòng định mức hiện bằng `DataTable` chỉ đọc (nạp đủ dòng, xếp ở trình duyệt), không dùng `LinesTable` | `LinesTable` dành cho bảng dòng chứng từ sửa được; bảng chỉ đọc dưới 200 dòng thì `DataTable` có sẵn `mobileCard` cho khổ 390 | P9 biểu mẫu sửa dùng `LinesTable`; bảng xem đổi sang `LinesTable` chế độ chỉ đọc nếu phòng cần ghim cột |
| 7 | Màn **Duyệt mã nhà cung cấp** làm ở đợt này, bản tối giản (chỉ cặp chờ duyệt, lọc nhà cung cấp, tìm) | Người duyệt không biết mã nào có cặp chờ duyệt thì nút duyệt trong tab vô dụng; P7 sẽ đổ hàng trăm cặp chờ duyệt (lý do đường duyệt nhận 500 id) | Bỏ trang, mục menu, `app-routes`; P9 gộp vào màn B13 lọc *Chờ duyệt* |
| 8 | Tab Lịch sử thay đổi **giữ nguyên** khối *Hoạt động* (`AuditTimeline`) ở tab Thông tin | Khối đó thuộc lớp dùng chung `shared/crud`, đang xung đột gộp; tab mới cho thấy ô đổi, giá trị cũ, mới mà khối cũ không có | P9 thêm cờ cấu hình ẩn khối *Hoạt động* cho Sản phẩm ở `shared/crud/types.ts` |
| 9 | Lịch sử mặc định `views=none` (ẩn lượt *xem công thức*), có công tắc hiện | Cùng mặc định với `/api/audit-logs` (`include_views`), tránh dòng thời gian ngập lượt xem | Đổi mặc định trong `use-product-history.ts` |
| 10 | Số lẻ dùng hàm riêng của phân hệ `formatDecimal(value, 6)`, không sửa `formatQuantity` dùng chung | `formatQuantity` cắt còn 3 số lẻ; `qty`, `conversion_factor` lưu 6 số lẻ, cắt là hiện sai công thức | Đưa hàm lên `shared/utils/format-money.ts` nếu phân hệ khác cần |
| 11 | Ô *Tình trạng hàng* của cặp mã lấy `STOCK_CONDITION` sinh tự động **lọc giá trị 1 đến 3** | Bộ mã có thêm 4 (*Chờ kiểm*, của Kho) mà cặp mã nhận 1 đến 3 (gửi 4 là 422) | Khi backend tách bộ mã riêng cho cặp mã thì đổi sang bộ đó, bỏ bộ lọc |
| 12 | Cấu hình tab tách ra `config/product-detail-tabs.tsx` | `product-crud.tsx` đã 236 dòng, thêm ba tab là vượt xa trần 200 | Gộp lại nếu ai phản đối tách |
| 13 | Gác tab Mã nhà cung cấp bằng `showWhen` (đến từ `erp-v2`) để biểu diễn *một trong hai* quyền | `permission` của duoc-CR-813 chỉ nhận một khóa | Nếu lượt gộp bỏ `showWhen`: mở rộng `permission` nhận mảng *một trong*, sửa `shared/crud/types.ts`, `crud-detail-page.tsx`, bài `crud-detail-tab-permission.test.tsx` |
| 14 | HDSD viết ở đợt này nhưng **chỉ chạy seed khi `feature-product` gộp `erp-v2`** | Nhánh chưa lên dev; bài trỏ màn chưa có trên dev thì người dùng đọc không thấy gì | Chạy seed ngay trên local để soát chữ, không chạy trên dev |

## 5. Câu chờ chốt (kèm mặc định nếu anh Được không trả lời)

1. Có cần bản phác HTML (`mockup-*.html`) theo luật cụm Sản xuất không? **Mặc định: không**; ba tab theo đúng khuôn tab có sẵn, dùng bản phác chữ ở
   phase 02 đến 04 và ảnh chụp sau phase 02 làm mốc duyệt.
2. Màn duyệt đặt ở menu *Sản xuất › Danh mục* tên *Duyệt mã nhà cung cấp*? **Mặc định: có**, mục menu gác `product.approve`.
3. Tab Mã nhà cung cấp hiện cho mọi người có `supplier.read` (Trưởng phòng, Quản lý công ty, Thu mua, Kho, đã nhận ở quyết 1 của P5)? **Mặc định: hiện**.
4. Mở tab Định mức là tự xem công thức bản mặc định (quyết 2)? **Mặc định: có**.

## 6. Khác với cách làm hiện tại

Không áp dụng: đợt này không thay sheet nào (sheet *Bang chi tiet dinh muc*, sheet đồng bộ mã với nơi gia công vẫn chạy song song tới P9).

## 7. Nợ sang P9

Biểu mẫu bản nháp và bản sửa (B04 phần nhập); B05 danh sách định mức kèm xuất; B06, B07, B08 so phiên bản; B12; B13 đủ bộ lọc kèm xuất; phiếu in B04;
thẻ B03 ở trang chi tiết và dòng yêu cầu sản xuất; màn tổng B15; ẩn khối *Hoạt động* trùng với tab Lịch sử; cột *có định mức* trên danh sách mã; HDSD đầy đủ.

## 8. Rủi ro chính

Chi tiết từng phase ở mục *Rủi ro* của phase đó. Cao nhất: lượt gộp đang dở làm `statuses.ts` (tệp sinh) có thể mất bộ mã `BOM_*`,
`SUPPLIER_CODE_STATUS` và `CrudTab` có thể mất `permission` hoặc `showWhen`; phase 01 bước 1 soát trước khi viết mã.
