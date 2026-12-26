# Yêu cầu và Đơn hàng sản xuất: thiết kế màn hình

| Bản | Ngày | Người viết | Trạng thái | Ghi chú |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | Agent 2 | Nháp cổng 1, chờ Agent 6 rà | Viết từ bản mẫu đã duyệt 25/12, plan 0.6, điều kiện xong, thiết kế dữ liệu 0.1 và mã frontend-v2 ở erp-v2 376d042b6 |
| 0.2 | 26/12/2026 | Agent 2 | Đã lập trình, nối máy chủ | Mục 12: những gì đã làm, chỗ khác bản 0.1 và chỗ cố ý khác bản mẫu 1.1 (A1 đã báo chủ dự án) |

Tài liệu này nói **màn hình dựng thế nào** trên frontend-v2: mỗi màn ở đường nào, dùng lại thành phần nào, chỗ nào phải làm mới, mỗi thẻ tải dữ liệu ra sao, khai ở đâu, kiểm bằng bài nào, và chia năm lát để lập trình. Chưa lập trình theo tài liệu này cho tới khi rà xong.

Căn cứ, theo thứ tự ưu tiên khi vênh nhau:

1. [Bản mẫu màn hình](ban-mau-man-hinh.html): hợp đồng màn hình, chủ dự án duyệt 25/12/2026.
2. [Plan](plan.md) mục 12 và mục 15.
3. [Điều kiện xong](dieu-kien-nghiem-thu.md) mục 4.1 (12 màn), 4.4 (hiệu năng), 4.5 (lọc), 4.7 (quyền).
4. [Thiết kế dữ liệu](thiet-ke-du-lieu.md) và hợp đồng API của Agent 5 (`hop-dong-api.md`, đang viết). Tên trường trong tài liệu này là tên tạm, gửi Agent 5 lúc 08:50 ngày 26/12; chỗ nào hợp đồng đặt khác thì theo hợp đồng.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Luật chung cho mọi màn](#2-luật-chung-cho-mọi-màn)
3. [Thư mục, đường dẫn và các nơi phải khai](#3-thư-mục-đường-dẫn-và-các-nơi-phải-khai)
4. [Thành phần dùng lại](#4-thành-phần-dùng-lại)
5. [Phần phải làm mới](#5-phần-phải-làm-mới)
6. [Cách tải dữ liệu từng thẻ](#6-cách-tải-dữ-liệu-từng-thẻ)
7. [Từng màn, M1 tới M12](#7-từng-màn-m1-tới-m12)
8. [Bước một dữ liệu giả, bước hai nối thật](#8-bước-một-dữ-liệu-giả-bước-hai-nối-thật)
9. [Năm lát lập trình](#9-năm-lát-lập-trình)
10. [Bài kiểm](#10-bài-kiểm)
11. [Chỗ cần A1 chốt](#11-chỗ-cần-a1-chốt)
12. [Bản 0.2: đã lập trình](#12-bản-02-đã-lập-trình)

---

## 1. Mục đích

Ba người dùng phải làm được việc của mình trên ERP mà không cần sheet:

- **Kinh doanh** lập yêu cầu, xem yêu cầu tới đâu (đã lên đơn bao nhiêu, nơi gia công đã làm bao nhiêu, đã nhận về bao nhiêu) mà không mở màn của phòng Sản xuất.
- **Chuyên viên Sản xuất** lên đơn từ dòng yêu cầu, gửi duyệt, ghi ngày mốc, ghi từng lần nhập kho ngay trong dòng đơn như gõ Excel.
- **Quản lý sản xuất và bảy bộ phận duyệt** thấy đơn đang chờ ai, ghi phần của mình cho từng sản phẩm rồi duyệt một lần.

Đo bằng mục 4.1 của điều kiện xong: mở bản mẫu và màn thật cạnh nhau, 12 màn không lệch, hoặc mỗi chỗ lệch có lý do A1 chấp nhận.

## 2. Luật chung cho mọi màn

Các điều chủ dự án đã chốt, không làm khác:

| Luật | Làm thế nào trên v2 |
|---|---|
| Theo đúng khung ERP v2, dùng thành phần sẵn có, không tự vẽ | Mọi bảng là `DataTable` hoặc `LinesTable`, mọi hộp là `Dialog`, mọi ô ngày dựng trên `Calendar` của bộ chung. Không dựng lại thẻ, nút, huy hiệu |
| Trang chi tiết là các thẻ xếp dọc như Đơn mua hàng, không có tab | Bọc trong `CardCollapseScope`, mỗi thẻ là `FormCard` hoặc `Card` kèm `CardCollapseToggle`, như `purchase-order-detail-page.tsx` |
| Thẻ mặc định mở hết, mỗi thẻ tải riêng, khung đang tải hiện tại chỗ | Mỗi thẻ một `useQuery` riêng. Thẻ chưa có dữ liệu thì hiện `Skeleton` trong thân thẻ, tiêu đề thẻ vẫn hiện. Không có màn chờ chặn cả trang, trừ gói chính (mục 6) |
| Cột *Hành động* của bảng dòng chỉ là nút cây viết, không chữ | Nút `variant="ghost" size="icon"`, icon `Pencil`, chữ chỉ nằm ở `aria-label` và chữ rê chuột |
| Popup dòng theo khuôn *Chi tiết & giao hàng* của Đơn mua hàng | Dựng theo `purchase-order-line-dialog.tsx`: đầu hộp ghi các số, phần trên là mọi ô của dòng, phần dưới là bảng nhiều lần |
| Bảng *Nhập kho nhiều lần* gõ thẳng vào ô như Excel, đang gõ không tạo phiếu, đóng popup có thay đổi thì hỏi một lần | Bảng sửa tại chỗ trên `LinesTable`, giữ nháp trong bộ nhớ của hộp; chỉ gọi máy chủ khi người dùng bấm *Xác nhận* trong hộp hỏi (mục 5.1, 5.3) |
| Thông tin bộ phận duyệt không nằm trong popup dòng | Mở từ ô bộ phận ở thẻ *Lịch sử phê duyệt* (M9) |
| Lọc trạng thái bằng ô chọn, không bày dãy thẻ | `SearchSelect` một giá trị, mỗi mục kèm số đếm |
| Đơn liên kết của yêu cầu là một thẻ riêng | Thẻ thứ ba của M2 |
| Tạo yêu cầu và tạo đơn là một trang, không phải hộp thoại | Trang riêng có đường `/new`, như *Tạo Yêu cầu mua hàng* |
| Màn Tiến độ sản xuất làm như Tiến độ đơn mua hàng | Dựng theo `purchase-progress-page.tsx` |

Luật thêm của Agent 2:

- **Danh sách không có cột Thao tác**: bấm dòng mở chi tiết (luật D16 của dự án).
- **Popup dòng phải đủ mọi ô** của dòng, dù bảng ngoài hiện ít cột.
- **Quyền thao tác do máy chủ tính.** Màn đọc khối `actions` của gói chính để ẩn hiện nút; ngoài ra chỉ dùng `can(entity, action)` để ẩn mục menu và nút *Thêm*. Màn không tự suy luật nghiệp vụ (ví dụ *đơn đủ duyệt mới mở ô Ngày gửi*) mà đọc cờ máy chủ trả.
- **Trạng thái đi bằng mã số** kèm nhãn từ máy chủ (`status`, `status_label`); màu huy hiệu do giao diện giữ trong một bảng ở `config/`, theo luật trạng thái SMALLINT của dự án.
- **Chữ trên màn** lấy đúng chữ của bản mẫu: tên thẻ, tên cột, tên nút, chữ gợi ý dưới bảng.
- Bấm đúp không gửi hai lần: chặn bằng `useRef` (bẫy của duoc-CR-317), không chỉ `disabled`.

## 3. Thư mục, đường dẫn và các nơi phải khai

### 3.1 Thư mục

Màn mới nằm ở thư mục riêng `frontend-v2/src/modules/production-order/` (cả hai chứng từ), không trộn vào `modules/production/`. Lý do:

- Phân hệ Sản xuất đang có người khác sửa (plan mục 16), nên tách thư mục để ít đụng nhau.
- Hai chứng từ dùng chung khối tiến độ, phiếu kho và trạng thái.

Bên trong:

```text
production-order/
  api/          production-request-api.ts, production-order-api.ts, production-receipt-api.ts, production-progress-api.ts
  hooks/        use-production-requests.ts, use-production-orders.ts, use-order-cards.ts, use-receipt-grid.ts
  types/        production-request.ts, production-order.ts, production-receipt.ts
  config/       order-status.ts (18 trạng thái: mã, màu), request-status.ts, receipt-kind.ts, progress-columns.ts
  components/   các thẻ, popup, lưới gõ (mục 5)
  pages/        mười màn ở mục 7
  utils/        receipt-diff.ts, carton-split.ts, shelf-life.ts, warning-label.ts
  fixtures/     dữ liệu giả theo hợp đồng (mục 8)
  nav.ts        mục menu và route, để phân hệ Sản xuất trải vào
```

### 3.2 Đường dẫn

| Màn | Đường dẫn | Khóa quyền đọc |
|---|---|---|
| M1 Danh sách yêu cầu | `/production/requests` | `production_request` |
| M3 Tạo yêu cầu | `/production/requests/new` | `production_request` (create) |
| M2 Chi tiết yêu cầu | `/production/requests/:id` | `production_request` |
| M3 Sửa yêu cầu | `/production/requests/:id/edit` | `production_request` (write) |
| M5 Danh sách đơn, thẻ Danh sách đơn | `/production/orders` | `production_order` |
| M5 thẻ Chờ lên đơn | `/production/orders?view=waiting` | `production_order` |
| M6 Tạo đơn | `/production/orders/new?lines=12,13` | `production_order` (create) |
| M7 Chi tiết đơn | `/production/orders/:id` | `production_order` |
| M10 Tiến độ sản xuất | `/production/progress` | `production_request` hoặc `production_order` |
| M11 Mẫu in nơi gia công (lát 2) | `/production/print-templates` | `production_order` (manage) |
| M11 Bản in danh sách hàng cần nhận | `/print/production/orders/:id/picking-list` | `production_order` |

Thẻ *Chờ lên đơn* đi bằng tham số `view` trên cùng đường, để nút *Lên đơn* ở đầu trang chuyển thẳng sang đó và nút quay lại của trình duyệt vẫn đúng.

Với M6, danh sách id dòng yêu cầu đã tick đi trên đường dẫn, để F5 không mất. Trang gọi đường điền sẵn của máy chủ theo các id này (người dùng có thể tick dòng ở nhiều trang).

### 3.3 Các nơi phải khai (theo skill `them-man-v2`)

| # | Tệp | Khai gì |
|---|---|---|
| 1 | `src/modules/production/routes.tsx` | Trải mục menu và route từ `production-order/nav.ts` vào `nav` và `routes` của phân hệ Sản xuất. Đây là **chỗ duy nhất** đụng tệp của phân hệ Sản xuất: hai dòng trải mảng. Thêm khóa mới vào mảng `entities` của mục Tổng quan. Báo người đang sửa phân hệ Sản xuất trước khi đẩy |
| 2 | `src/shared/constants/app-routes.ts` | Khối `production.requests…`, `production.orders…`, `production.progress`, `production.printTemplates`, `production.pickingListPrint` |
| 3 | `src/shared/constants/query-keys.ts` | Khối `productionRequest` và `productionOrder`, có khóa cho từng thẻ (mục 6.2) |
| 4 | `src/shared/notifications/notification-link.ts` | Không phải thêm: `/production` đã có trong `V2_PREFIXES`. Vẫn chạy bài `src/shared/notifications` |
| 5 | `src/core/authorization/permission-types.ts` | `production_request`, `production_order`, `production_order_price` (đơn giá gia công, công nợ), phải khớp `ENTITIES` backend do Agent 5 thêm |
| 6 | `src/modules/system/config/permission-groups.ts` | Nhóm mới *Đơn hàng sản xuất* gồm ba khóa trên |
| 7 | `src/modules/approval/helpers/entity-link.ts` | Tên loại (*Yêu cầu sản xuất*, *Đơn hàng sản xuất*) và đường mở chi tiết, để màn duyệt chung và chuông mở đúng chứng từ |
| 8 | `src/modules/approval/hooks/use-approvals.ts` | Khóa cần làm mới sau khi duyệt hai loại chứng từ, cùng chỗ với `seal_request` |
| 9 | `src/modules/approval/config/condition-fields.ts` | Chỉ khi luồng của hai loại có điều kiện; lát 1 để trống |

Menu trong nhóm mới *Đơn hàng*, đứng trên nhóm *Danh mục*:

| Mục | Gác bằng | Ghi chú |
|---|---|---|
| Yêu cầu sản xuất | `entity: 'production_request'` | |
| Đơn hàng sản xuất | `entity: 'production_order'` | Kinh doanh không có quyền này nên không thấy mục, đúng bản mẫu |
| Tiến độ sản xuất | `entities: ['production_request', 'production_order']` | |
| Mẫu in nơi gia công (nhóm *Thiết lập*, lát 2) | khóa và thao tác theo hợp đồng của Agent 5 (thiết kế mẫu in ghi *write*) | |

Trang con không lên menu (`/new`, `/:id`, `/:id/edit`) khai thêm mục `hidden: true` để giữ chốt quyền khi gõ thẳng đường dẫn. Mục *Yêu cầu sản xuất* đặt `end: true` cùng `matchPaths` để không sáng nhầm.

## 4. Thành phần dùng lại

| Nhu cầu trên bản mẫu | Thành phần có sẵn | Ghi chú |
|---|---|---|
| Đầu trang danh sách: dòng mô tả, không tiêu đề lớn, nút bên phải | `PageHeader` với `hideTitle`, `description`, `actions` | M1, M5, M10 |
| Bảng danh sách có phân trang, chọn cột, tải lại | `DataTable` cùng `DataTablePagination`, `column-visibility-menu` | Đọc `frontend-v2/docs/ui/table.md`. Ô gạch `—` phải trả `<span>—</span>` |
| Ô tìm, ô chọn lọc, nút lọc nhanh bật tắt | `SearchField`, `SearchSelect`, nút `variant="outline"` có `aria-pressed` như nút *Chưa có số hóa đơn* của Kho | Tham số lọc đặt trên đường dẫn bằng `useUrlParamState`, `useUrlRangeParam`, `useUrlSearchParam` |
| Khoảng ngày | `DateRangePicker` | M1, M5, M10 |
| Đầu trang chi tiết: nút quay lại, số chứng từ, huy hiệu, cụm nút | `DetailPageHeader` (`backTo`, `title`, `badges`, `actions`) | M2, M3, M6, M7 |
| Thẻ thu gọn được, nhớ trạng thái | `CardCollapseScope`, `WithCardCollapse`, `CardCollapseToggle`, `FormCard` | Phạm vi `production.request`, `production.order` |
| Ô khóa chỉ xem | `ReadOnlyValue` (`read-only-value.tsx`) | Ô xám của *Thông tin chung* và phần trên popup dòng |
| Ô số | `NumberInput` | Có ngăn nghìn kiểu Việt, không dùng `<input type="number">` |
| Ô chọn | `Select` (ít mục), `SearchSelect` (danh mục dài: mã hàng, nơi gia công) | |
| Ô ngày ở biểu mẫu thường | `DatePicker` | Trang tạo yêu cầu, ngày mốc ở thẻ Thông tin chung |
| Bảng dòng có chọn cột, ghim cột, *Bảng rút gọn*, *Vừa nội dung* | `LinesTable` | Ba nút ở đầu bảng dòng của bản mẫu chính là thanh công cụ của `LinesTable` |
| Huy hiệu trạng thái | `Badge` cùng `status-tone.ts` | Bảng màu 18 trạng thái ở `config/order-status.ts` |
| Hộp thoại, hộp hỏi lý do, hộp xác nhận | `Dialog`, `ReasonConfirmDialog`, `confirm()` của `confirm-dialog.tsx` | Trả lại, Hủy, Đóng đơn khi thiếu, Từ chối |
| Thẻ Lịch sử phê duyệt, phần dòng thời gian | `ApprovalTrailCard` (`modules/approval/components/approval-trail-card.tsx`) cùng `useApprovalTrail` | Lưới bảy bộ phận vẽ thêm phía trên (mục 5.5) |
| Thẻ Chứng từ & Tài liệu đính kèm | `DocumentAttachmentsCard` (`entity`, `entityId`, `canManage`) | Cần thêm danh mục loại tệp của Sản xuất (mục 11) |
| Thẻ Trao đổi | `DocumentComments` (`entity`, `entityId`) | |
| Thẻ Lịch sử thao tác | `AuditTimeline` (`entity`, `entityId`, `dense`) | |
| Thẻ Yêu cầu thanh toán | Khuôn `purchase-order-payment-requests-card.tsx` | Đọc theo đơn hàng sản xuất thay vì số ĐMH |
| Chặn rời trang khi còn thay đổi chưa lưu | `useUnsavedGuard` | M3, M6 |
| Tải tệp Excel | `downloadFile` của `@/core/api/download-file` | Mọi nút *Xuất Excel*, *Tải tệp Excel* của bản in |
| Thanh tiến độ nhỏ trong ô | `Progress` | Cột *Đã nhận về* của M1, M2, M7 |

## 5. Phần phải làm mới

### 5.1 Lưới *Nhập kho nhiều lần* (`receipt-grid.tsx`)

Đây là phần khó nhất của G5. Dựng trên `LinesTable`, mỗi ô là một ô nhập đúng kiểu.

| Cột | Kiểu ô | Ghi chú |
|---|---|---|
| Lần | chỉ xem | số thứ tự |
| Loại | ô chọn khi dòng mới, chỉ xem khi đã có phiếu | Nhập thành phẩm, Nhập mẫu, Nhập dư, Nhận về kho, Trả hàng |
| Ngày, Ngày sản xuất, Ngày hóa đơn, Ngày gửi mẫu Lab, Ngày Lab phản hồi | ô ngày gõ được (mục 5.2) | |
| Số phiếu | chỉ xem | dòng mới hiện *chưa có* |
| Kho xuất, Kho nhận | máy tính | theo loại, từ `warehouses` máy chủ trả khi mở popup |
| SL (chai, gói) | `NumberInput` | |
| SL (thùng) | máy tính | số lẻ chia quy cách, kèm phần lẻ, ví dụ *12 lẻ 4* |
| Hạn sử dụng | máy tính | ngày sản xuất cộng `shelf_life_months` |
| Mã lô, Số hóa đơn, Mã yêu cầu test Lab, Biển số, Tài xế, Ghi chú | ô chữ | |
| Kết quả Lab | ô chọn | (chưa có), Đạt, Không đạt |
| Phương án khi không đạt | ô chọn | Chưa có, Đã có phương án |
| Sổ kho | chỉ xem | Chưa tạo phiếu, Có sửa chờ cập nhật, Sẽ hủy phiếu, Đã vào sổ, Vào sổ lỗi (kèm lý do, nút *Làm lại*) |
| Thao tác | nút x | dòng mới thì xóa; dòng đã có phiếu thì đánh dấu hủy, bấm lại là *Bỏ hủy* |

Năm nút thêm dòng ở đầu bảng: *Nhập thành phẩm*, *Nhập mẫu*, *Nhập dư*, *Nhận về kho*, *Trả hàng*. Bấm thì thêm một dòng mới và đưa con trỏ vào ô số lượng của dòng đó.

Giá trị điền sẵn theo bản mẫu:

- Dòng nhập (thành phẩm, mẫu, dư): ngày và ngày sản xuất là hôm nay; mã lô gợi ý.
- Nhận về kho, Trả hàng: mã lô lấy theo dòng nhập gần nhất.
- Nhập mẫu: ngày gửi mẫu Lab là hôm nay.

Hàm thuần `utils/receipt-diff.ts` so nháp với dữ liệu gốc, đếm *mới*, *có sửa*, *bỏ*, *dòng trống sẽ bỏ qua*, cùng thay đổi số đặt và số mẫu Lab. Hộp hỏi dùng hàm này để hiện số đếm, rồi dựng thân lệnh lưu một lượt gửi máy chủ.

Phím: Tab và Shift+Tab đi qua các ô như Excel. Enter trong ô không gửi biểu mẫu (bẫy của duoc-CR-317), không có nút ẩn nào là `submit`.

Lưới rộng 23 cột: cuộn ngang trong khung bảng, ghim hai cột đầu (Lần, Loại) bằng cơ chế ghim của `LinesTable`.

### 5.2 Ô ngày gõ được (`date-cell-input.tsx`)

`DatePicker` của bộ chung là nút cộng lịch, **không gõ được**. Bản mẫu đòi người dùng gõ `dd/mm/yyyy` hoặc bấm lịch.

- Làm ô mới: một `Input` chữ cộng nút lịch, nút lịch mở `Popover` cùng `Calendar` của bộ chung.
- Gõ `5/1` hiểu là 05/01 năm nay; gõ sai thì viền đỏ và giữ chữ đã gõ, không xóa.
- Trả ra chuỗi `yyyy-mm-dd` như `DatePicker`.

Viết trong thư mục `production-order/components/` trước. Đề nghị A1: sau khi dùng ổn thì nâng thành tùy chọn của `DatePicker` (ví dụ `typeable`) và ghi vào `docs/ui/date.md` (mục 11).

### 5.3 Hộp hỏi khi đóng popup (`receipt-confirm-panel.tsx`)

Hiện **đè lên trong popup dòng**, như bản mẫu, không mở hộp thứ hai chồng lên, để Esc và bấm ra ngoài không đóng nhầm cả hai.

Nội dung:

- Tiêu đề: *Xác nhận tạo và cập nhật phiếu kho?*
- Dòng dẫn: *Bạn vừa ghi cho dòng n của ĐHSX-…:*
- Danh sách thay đổi:
  - *n lần nhập mới: máy tạo n phiếu kho*
  - *m lần nhập có sửa: máy cập nhật m phiếu kho*
  - *k lần nhập bị bỏ: máy hủy k phiếu kho*
  - *Số đặt: a thành b*
  - *Số mẫu Lab: a thành b*
  - Dòng đỏ: *x dòng mới chưa có số lượng sẽ bị bỏ qua*

Ba nút: *Nhập tiếp*, *Đóng, không lưu*, *Xác nhận*. Nút *Xác nhận* chỉ hiện khi có thay đổi thật.

Khi hiện hộp này: bấm nút *Lưu*, nút *Đóng*, nút x, phím Esc, hoặc bấm ra ngoài khi có thay đổi. Không có thay đổi thì đóng luôn.

### 5.4 Khung ghi của bộ phận (`dept-info-dialog.tsx`)

- Hộp rộng. Mỗi sản phẩm của đơn là một khối. Đầu khối ghi *Dòng n: mã, tên* và số đặt.
- Ô của khối dựng **theo định nghĩa ô máy chủ trả**: chữ, ngày, số, chọn, theo `tab_production_dept_field`. Không viết cứng 35 ô vào giao diện, để thêm bớt ô bằng cấu hình không phải sửa màn.
- Ô đầu khối là *Trạng thái của bộ phận cho dòng này*. Bộ Sự cố thêm ô *Số lượng mẫu*.
- Nút ở chân hộp:
  - Người của bộ phận, chưa duyệt: *Đóng*, *Lưu*.
  - Mở từ nút *Duyệt*: *Đóng*, *Lưu*, *Lưu và duyệt*, kèm ô *Ý kiến khi duyệt (không bắt buộc)*.
  - Đã duyệt hoặc người khác: chỉ xem, chỉ có *Đóng*.
- Chữ phụ ở đầu hộp nói rõ trạng thái phần ghi: *Chỉ bộ phận này sửa được*, *Đã duyệt nên khóa*, hoặc *Chỉ xem*.
- Máy chủ trả cảnh báo khi còn dòng chưa ở trạng thái đạt. Màn hiện cảnh báo trong hộp và hỏi một lần *Vẫn duyệt?*: nhắc, không chặn.

### 5.5 Lưới bảy bộ phận trong thẻ *Lịch sử phê duyệt* (`approval-branches-grid.tsx`)

Vẽ phía trên `ApprovalTrailCard`:

- Một dòng giải thích ngắn ở đầu lưới.
- Mỗi bộ phận một ô, gồm:
  - tên bộ phận;
  - huy hiệu trạng thái: Chưa tới lượt, Chờ duyệt, Đã duyệt, Trả lại, Từ chối;
  - ngày và người ký, hoặc chữ *Chặng 1* / *Chặng 2, cùng lúc*;
  - ý kiến, nếu có;
  - dòng chữ xanh *Ghi thông tin của bộ phận* (người của bộ phận, chưa duyệt) hoặc *Thông tin bộ phận đã ghi* (mọi người khác), mở M9;
  - ba nút *Duyệt*, *Trả lại*, *Từ chối*: chỉ ở ô của bộ phận người đang xem, khi đến lượt.

Đầu thẻ có huy hiệu *Chưa gửi duyệt*, *Đang duyệt n/7*, *Đủ duyệt 7/7*, *Bị trả lại* hoặc *Bị từ chối*. Chữ n/7 màn tự ghép từ `approval_done` và `approval_total`, đúng chốt của Agent 5 ngày 26/12.

Nút *Duyệt* mở M9 ở chế độ duyệt, không duyệt thẳng. *Trả lại* và *Từ chối* mở `ReasonConfirmDialog` bắt buộc lý do.

Lưới đọc dữ liệu nhánh từ đường duyệt dùng chung sau khi G1 thêm tên nhánh. Viết chung, không gắn chặt với Sản xuất, để chứng từ khác có nhiều nhánh dùng lại được.

### 5.6 Các mảnh nhỏ khác

| Mảnh | Việc |
|---|---|
| `order-status-badge.tsx` | Huy hiệu trạng thái đơn kèm chữ phụ: *nháp*, *đang duyệt 3/7*, *đủ duyệt*, *bị trả lại*. Thêm *· tay* ở danh sách, *· đặt tay* hoặc *· tự động* ở chi tiết. Dùng ở M2, M5, M7, M10 |
| `warning-badge.tsx` | *Lưu ý* màu vàng, *Trễ đơn* màu đỏ |
| `manual-status-notice.tsx` | Dải đầu thẻ Thông tin chung khi trạng thái đặt tay: người đặt, ngày, lý do, *Luật tự động lúc này cho ra: …*, nút chữ *Trả về tự động* |
| `produce-label.tsx` | *Chưa SX hết*, *SX đủ*, *SX vượt* |
| `lazy-card-body.tsx` | Thân thẻ dùng chung: đang tải thì `Skeleton` ba dòng như bản mẫu; lỗi thì `ErrorState` nhỏ có nút *Thử lại*; rỗng thì chữ rỗng riêng của từng thẻ |

## 6. Cách tải dữ liệu từng thẻ

### 6.1 Luật

- **Gói chính** của trang chi tiết gồm *Thông tin chung*, *Sản phẩm* và khối `actions`. Chỉ gói chính được giữ cả trang trong lúc chờ: đầu trang hiện khung đang tải, các thẻ khác vẫn hiện tiêu đề và khung đang tải của mình.
- Mỗi thẻ còn lại một `useQuery` riêng, chạy ngay khi trang mở. Thẻ nào về trước thì hiện trước. Thẻ đang gập thì không gọi, mở ra mới gọi; vì mặc định mở hết nên lần đầu mọi thẻ đều gọi.
- `staleTime` 30 giây cho mọi thẻ. Gập rồi mở lại không gọi lại, đúng luật *trang chi tiết không gọi lại API của thẻ đã có dữ liệu*.
- Không thẻ nào gọi API trong vòng lặp theo dòng. Popup dòng đơn gọi đúng một đường khi mở; popup dòng yêu cầu không gọi gì (dữ liệu có sẵn trong gói chính).

### 6.2 Khóa và việc làm mới sau mỗi thao tác

| Thao tác | Làm mới |
|---|---|
| Lưu popup dòng đơn | gói chính đơn, thẻ Nhập kho của đơn, thẻ Công nợ, thẻ Lịch sử thao tác; mọi khóa `productionRequest` (số tiến độ của yêu cầu đổi); danh sách đơn; Tiến độ sản xuất |
| Lưu hoặc duyệt ở khung bộ phận | thẻ Lịch sử phê duyệt, gói chính đơn (trạng thái có thể sang *Bổ sung Pháp lý*), Lịch sử thao tác |
| Gửi duyệt, trả lại, từ chối, duyệt | gói chính, thẻ Lịch sử phê duyệt, danh sách, khóa của màn duyệt chung |
| Ghi ngày mốc, đổi trạng thái, trả về tự động, đóng đơn, mở lại | gói chính đơn, Lịch sử thao tác, danh sách đơn, các khóa `productionRequest` |
| Tách đơn | gói chính hai đơn, danh sách đơn, thẻ đơn liên kết của các yêu cầu có dòng bị tách; xong thì chuyển sang đơn đích như bản mẫu |
| Lưu đơn mới | danh sách đơn, thẻ Chờ lên đơn, các yêu cầu có dòng vừa lên đơn |
| Gửi trao đổi, đính tệp | chỉ thẻ đó |

Khóa đặt trong `query-keys.ts` dạng `['productionOrder', 'detail', id]`, `['productionOrder', 'card', id, 'receipts']`, và tương tự cho bảy thẻ.

### 6.3 Kinh doanh xem yêu cầu

Thẻ *Đơn hàng sản xuất liên kết* và *Nhập kho* của M2 với Kinh doanh:

- Số đơn chỉ là chữ đậm, không phải liên kết. Dòng bấm không mở đơn.
- Có chữ ghi chú dưới bảng như bản mẫu, ví dụ *Kinh doanh thấy danh sách, không mở được phiếu kho.*
- Màn dựa vào cờ `can_open_order` máy chủ trả, không dựa vào tên vai.

## 7. Từng màn, M1 tới M12

Mỗi màn ghi theo năm thứ phải khớp ở mục 4.1 điều kiện xong: thứ tự thẻ, danh sách và thứ tự cột, tên nút và chỗ đặt nút, kiểu từng ô, hành vi khi bấm.

### M1. Danh sách Yêu cầu sản xuất (`production-request-list-page.tsx`)

- **Đầu trang:** không tiêu đề lớn. Dòng mô tả: *Yêu cầu sản xuất do Kinh doanh lập. Mở một yêu cầu để xem đã lên đơn nào, đơn tới đâu, hàng nhập kho bao nhiêu.* Bên phải: *Xuất Excel*, *Thêm* (chỉ khi `can('production_request','create')`).
- **Hàng lọc, đúng thứ tự:**
  1. ô tìm *Tìm số yêu cầu, mã hàng, công ty...*;
  2. nút *Đang vướng*;
  3. ô chọn *Tất cả trạng thái* (bảy mục, mỗi mục kèm số đếm);
  4. ô chọn *Tất cả công ty*;
  5. bên phải: nút tải lại, nút *Cột*.
  - Thương hiệu, người lập, khoảng ngày lập: điều kiện xong 4.5 đòi có, bản mẫu không bày. Đặt vào khung *Bộ lọc* nâng cao (`AdvancedFilterSection`) như Tiến độ đơn mua hàng (mục 11).
- **Cột:** chọn dòng, Số yêu cầu, Ngày lập, Công ty, Thương hiệu, Sản phẩm, Đã nhận về (phần trăm cùng thanh; chỉ khi đã duyệt), Trạng thái, Đang vướng, Người lập.
- **Bấm:** bấm dòng mở M2. Không có cột thao tác. Bảng rỗng hiện *Không có yêu cầu nào khớp.*
- **Sắp xếp:** số yêu cầu, ngày lập, trạng thái.

### M2. Chi tiết Yêu cầu (`production-request-detail-page.tsx`)

- **Đầu trang:** nút quay lại, số yêu cầu, huy hiệu trạng thái. Nút theo `actions`:
  - Kinh doanh: *Sửa*, *Gửi duyệt* (khi nháp hoặc bị trả lại); *Hủy* (khi chưa lên đơn, hỏi lý do).
  - Trưởng phòng: *Trả lại* (hỏi lý do), *Duyệt*.
  - Chuyên viên: *Lên đơn* (khi còn dòng chưa lên hết). Bấm thì sang M6 với các dòng còn chờ của yêu cầu này.
- **Bảy thẻ, đúng thứ tự:**

| # | Thẻ | Nguồn | Nội dung |
|---|---|---|---|
| 1 | Thông tin chung | gói chính | Ô khóa: Số yêu cầu, Ngày lập, Công ty, Thương hiệu, Người lập, Duyệt, Ghi chú (cả dòng). Khi bị trả lại hoặc đã hủy có dải *Lý do trả lại* / *Lý do hủy* |
| 2 | Sản phẩm yêu cầu và tiến độ | gói chính | Đầu bảng: *Danh sách sản phẩm (n dòng)* cùng thanh công cụ của `LinesTable`. Cột: No., Mã hàng, Tên sản phẩm (dòng phụ tên pháp lý), Phân loại, ĐVT, SL (thùng), SL (chai, gói), Ngày yêu cầu sẵn kho, NCC đề xuất, Đã lên đơn, NCC đã làm, Đã nhận về (số trên số cùng thanh), Thao tác (nút cây viết). Chữ dưới bảng giữ đúng bản mẫu. Bấm dòng hoặc nút cây viết mở M4 |
| 3 | Đơn hàng sản xuất liên kết | đường riêng | Đếm *n đơn* ở đầu thẻ. Cột: Đơn hàng sản xuất, Ngày đơn, Nơi gia công, Mã hàng, Trạng thái, Cảnh báo, Ngày gửi NCC, Dự kiến có hàng, SL đặt, NCC đã làm, Đã nhận về. Bấm dòng mở M7 (trừ Kinh doanh). Rỗng: *Chưa có đơn hàng sản xuất nào được lên từ yêu cầu này.* |
| 4 | Nhập kho | đường riêng | Đếm *n phiếu*. Cột: Ngày, Số phiếu, Loại, Mã hàng, Số lượng, Số lô, Kho, Đơn hàng. Không mở phiếu kho. Rỗng: *Chưa có lần nhập kho nào.* |
| 5 | Lịch sử phê duyệt | đường duyệt chung | `ApprovalTrailCard`, icon khiên |
| 6 | Trao đổi | đường chung | `DocumentComments entity="production_request"` |
| 7 | Lịch sử thao tác | đường chung | `AuditTimeline entity="production_request"` |

### M3. Trang tạo và sửa Yêu cầu (`production-request-form-page.tsx`)

- Là **một trang**, không phải hộp thoại, theo khuôn *Tạo Yêu cầu mua hàng*.
- **Đầu trang:** nút quay lại, tiêu đề *Tạo Yêu cầu sản xuất mới* hoặc *Sửa YCSX-…*. Nút ở đầu trang, đúng thứ tự: *Lưu*, *Gửi duyệt*, *Hủy*.
- **Thẻ 1, Thông tin chung:**
  - Ô khóa: Số yêu cầu (*— (phiếu nháp)* khi mới), Ngày lập, Người lập, Người duyệt (tên người sẽ duyệt, đọc từ đường xem trước người duyệt).
  - Ô nhập: Công ty và Thương hiệu (bắt buộc, `SearchSelect`), Ghi chú (`Textarea`).
- **Thẻ 2, Danh sách Sản phẩm Yêu cầu:** nút *Thêm SP* ở góc phải tiêu đề thẻ.
  - Cột: No., Mã hàng (bắt buộc, `SearchSelect` tìm theo mã và tên), Tên sản phẩm (khóa, dòng phụ tên pháp lý), Phân loại, ĐVT, SL (thùng) (bắt buộc, `NumberInput`), SL (chai, gói) (máy tính bằng số thùng nhân quy cách), Ngày yêu cầu sẵn kho (bắt buộc, ô ngày), NCC đề xuất (`SearchSelect`), Thao tác (nút cây viết mở popup dòng; nút x xóa dòng khi còn hơn một dòng).
  - Chữ dưới bảng giữ đúng bản mẫu.
- **Popup dòng ở chế độ sửa:**
  - Ô khóa lấy từ danh mục: mã, phân loại, tên, tên pháp lý, ĐVT, quy cách, số ngày sản xuất, hai số lượng, ngày, NCC đề xuất.
  - Ô sửa được: Loại yêu cầu (ô chữ tạm, theo chốt 22), Mã BDM BTP, Trạng thái NCC duyệt nhãn (chọn), Khảo sát VTBB (chọn), Đã dự trù nhãn, Đã dự trù BTP, Vật tư khác, NVL khách mang qua, Giá bán thấp nhất theo CSBH (chỉ ghi nhận, `NumberInput`), Yêu cầu khác.
  - Nút: *Đóng*, *Ghi vào dòng*. Chỉ sửa nháp trên trang, chưa gọi máy chủ.
- **Lưu:** một lần gửi cả đầu yêu cầu và mảng dòng. Lỗi theo từng dòng thì tô đỏ đúng ô và cuộn tới. *Gửi duyệt* lưu rồi gửi. *Hủy* về danh sách, hỏi khi có thay đổi (`useUnsavedGuard`).

### M4. Popup dòng yêu cầu (`request-line-dialog.tsx`)

- Ở M2 là **chỉ xem**, ở M3 là chế độ sửa như trên. Một thành phần, có cờ `editable`.
- Đầu hộp: *SL yêu cầu · Đã lên đơn · NCC đã làm · Đã nhận về · YCSX-…*.
- Đủ mọi ô của dòng, kể cả bốn số tiến độ *Đã lên đơn*, *NCC đã làm*, *Đã nhận về*, *Còn chờ lên đơn*.

### M5. Danh sách Đơn hàng sản xuất (`production-order-list-page.tsx`)

- **Đầu trang:** dòng mô tả *Đơn hàng sản xuất gửi nơi gia công. Trạng thái tự đổi theo ngày mốc và phiếu kho.* Bên phải: *Xuất Excel*; với người lập đơn thêm *Đơn không từ yêu cầu* và *Lên đơn*. *Lên đơn* chuyển sang thẻ Chờ lên đơn.
- **Hai thẻ:** *Danh sách đơn (n)* và *Chờ lên đơn (n)*. Dùng kiểu gạch chân `tab-underline.ts` như các màn danh sách có hai chế độ xem; đây không phải dãy thẻ trạng thái.
- **Thẻ Danh sách đơn:**
  - Lọc, đúng thứ tự: ô tìm *Tìm số đơn, mã hàng, nơi gia công...*; nút *Đang duyệt*; nút *Đặt tay*; ô chọn *Tất cả trạng thái* (18 mục kèm số đếm); *Tất cả nơi gia công*; *Tất cả cảnh báo*; nút tải lại, *Cột*.
  - Người phụ trách và khoảng ngày đơn đặt ở khung *Bộ lọc* nâng cao (mục 11).
  - Cột: chọn dòng, Số đơn, Ngày đơn, Nơi gia công, Sản phẩm, Trạng thái, Cảnh báo, Gửi NCC, Dự kiến có hàng, Đặt, Đã SX, Đã nhận, Người phụ trách.
  - Bấm dòng mở M7.
- **Thẻ Chờ lên đơn:**
  - Chữ dẫn bên trái: *Các dòng yêu cầu đã duyệt, còn số chưa lên đơn. Tick dòng rồi bấm Lên đơn; nhiều dòng cùng nơi gia công đi chung một đơn.*
  - Bên phải nút *Lên đơn (n dòng)*: tắt khi chưa tick; vai không lên đơn thì thay bằng chữ *Chỉ Chuyên viên Sản xuất lên đơn*.
  - Cột: ô tick, Yêu cầu (liên kết M2), Mã hàng, Tên hàng, Số yêu cầu, Đã lên đơn, Còn chờ (đậm), Ngày cần hàng, Nơi gia công mong muốn.
  - Lọc: công ty, nơi gia công mong muốn, mã hàng. Sắp theo ngày cần hàng.
  - Dòng đã tick giữ qua các trang, ghi trong trạng thái của trang.

### M6. Trang tạo Đơn hàng (`production-order-form-page.tsx`)

- **Đầu trang:** nút quay lại, *Tạo Đơn hàng sản xuất mới*, nút *Lưu*, *Hủy*.
- **Thẻ Thông tin chung:**
  - Mã đơn (*— (đơn nháp)*), Ngày đơn, Người phụ trách: ô khóa.
  - Nơi gia công: bắt buộc, `SearchSelect`, gợi ý *Cả đơn một nơi gia công thực tế.*, điền sẵn nơi mong muốn của dòng đầu.
  - Ghi chú.
- **Thẻ Sản phẩm:**
  - Cột: No., Từ yêu cầu (*không* khi đơn tự do), Mã hàng (chữ đậm khi từ yêu cầu; `SearchSelect` khi đơn tự do), Tên sản phẩm, ĐVT, NCC Kinh doanh đề xuất, Còn chờ lên đơn, SL đặt (bắt buộc), SL mẫu Lab, Thao tác (nút x bỏ dòng khi còn hơn một dòng).
  - Chữ dưới bảng: *Đặt ít hơn số còn chờ thì phần còn lại vẫn nằm ở thẻ Chờ lên đơn. Đặt nhiều hơn thì máy nhắc, không chặn.*
- **Lưu:** gửi một lần. Máy chủ trả cảnh báo vượt số thì hiện thông báo vàng. Xong chuyển sang M7 của đơn mới.
- Vào thẳng trang mà không có dòng nào và không phải đơn tự do: hiện câu hướng dẫn quay về thẻ Chờ lên đơn như bản mẫu.

### M7. Chi tiết Đơn hàng (`production-order-detail-page.tsx`)

**Đầu trang:** nút quay lại, số đơn, huy hiệu trạng thái, huy hiệu cảnh báo. Nút theo `actions`, đúng thứ tự bản mẫu:

1. *Gửi duyệt* hoặc *Gửi duyệt lại*.
2. *Tách đơn*: tắt kèm chữ rê chuột *Đơn đã gửi nơi gia công* hoặc *Đơn chỉ có một dòng*.
3. *In*.
4. *Đóng đơn*: khi đã có hàng nhận về, chưa đóng.
5. *Mở lại đơn*: Quản lý sản xuất, khi đã đóng.
6. Vạch ngăn, rồi *Đổi trạng thái*.

**Chín thẻ, đúng thứ tự, mặc định mở hết:**

| # | Thẻ | Nguồn | Nội dung |
|---|---|---|---|
| 1 | Thông tin chung | gói chính | Dải *đặt tay* hoặc *đóng khi nhận thiếu* nếu có. Ô theo bản mẫu: Mã đơn, Từ yêu cầu (liên kết), Nơi gia công, Người phụ trách, Ngày đơn, Ngày gửi đơn NCC, Ngày NCC xác nhận đủ NVL, Ngày dự kiến NCC có hàng, Trạng thái, Cảnh báo (kèm *gửi sau n ngày* hoặc *đã n ngày chưa gửi*), Số ngày gửi đơn hàng NCC, Kiểm tra NCC, Ngày nội bộ duyệt đủ điều kiện (7 bộ phận), Ngày đủ NVL (NL, VTBB) của NCC, Ngày NCC sản xuất (nhập kho ngày cuối), SL đã nhận hóa đơn chưa nhận về, Diễn giải biến động kế hoạch sản xuất (ô chữ), Ghi chú NCC (ô chữ), Ghi chú. Ba ô ngày mốc là ô ngày khi cờ cho sửa, ngược lại là ô khóa kèm gợi ý *Mở khi đơn đủ duyệt* hoặc *Ghi sau khi có ngày gửi đơn*. Ngày và ô chữ lưu ngay khi rời ô, không có nút Lưu chung |
| 2 | Sản phẩm | gói chính | Khi đủ duyệt có dải xanh *Đơn đã đủ duyệt, nội dung đã ký. Số đặt vẫn sửa được trong chi tiết dòng, không phải duyệt lại; máy ghi nhật ký.* Cột: #, Mã hàng, Tên hàng, Phân loại, ĐVT, SL đặt, Mẫu Lab, Gửi NCC, Đã SX, Có hóa đơn, Tiến độ nhận (số trên số cùng thanh), Còn lại chưa SX (kèm nhãn), Hành động (nút cây viết, rê chuột hiện *Chi tiết & nhập kho (n lần)*). **Không có cột Bảy bộ phận.** Bấm dòng hoặc nút mở M8 |
| 3 | Lịch sử phê duyệt | đường duyệt chung | Huy hiệu tình trạng duyệt ở tiêu đề, lưới bảy bộ phận (mục 5.5), phần *Hoạt động* của `ApprovalTrailCard` |
| 4 | Nhập kho | đường riêng | Đếm *n phiếu*. Nút *Danh sách nhận hàng* ở tiêu đề. Cột: Ngày, Số phiếu, Loại, Kho, Mã hàng, Số lượng, Số lô, Lab, Số hóa đơn. Dòng đã hủy gạch ngang. Chỉ để xem; bấm một dòng mở M8 của đúng dòng sản phẩm. Chữ dưới bảng giữ đúng bản mẫu |
| 5 | Vật tư đã xuất | đường riêng | Đếm *n dòng*. Nút *Lập phiếu yêu cầu xuất kho* (lát 2). Cột: Nhóm, Mã, Tên, Số lượng, Kho xuất, Số phiếu, gom theo ba nhóm |
| 6 | Công nợ nơi gia công | đường riêng, chỉ khi có quyền `production_order_price` | Tiêu đề ghi *Còn nợ x đ* hoặc *Chưa có*. Bốn ô số; dải giải thích; ô đơn giá gia công từng dòng (lưu khi rời ô); bảng *Khoản phải trả theo phiếu nhập* có dòng Tổng; bảng *Yêu cầu thanh toán (n phiếu)* cùng nút *Tạo yêu cầu thanh toán* |
| 7 | Chứng từ & Tài liệu đính kèm | đường chung | `DocumentAttachmentsCard`, nút *Upload chứng từ* và *Tải bộ hồ sơ (.zip)* |
| 8 | Trao đổi | đường chung | `DocumentComments entity="production_order"` |
| 9 | Lịch sử thao tác | đường chung | `AuditTimeline entity="production_order"` |

Người không có quyền đơn giá thì thẻ 6 không vẽ, thay vì vẽ thẻ rỗng (mục 11).

### M8. Popup dòng đơn (`order-line-dialog.tsx`)

- **Tiêu đề:** *Dòng n: tên sản phẩm*. Dòng phụ: *SL đặt · Đã SX · Đã nhận về · Còn lại chưa SX · ĐHSX-…*.
- **Phần trên, ô khóa:** Mã hàng, Phân loại, Tên hàng, Tên pháp lý, ĐVT, Quy cách thùng, SL thành phẩm (thùng), Từ yêu cầu, Ngày yêu cầu sẵn kho NCC, Yêu cầu khác, SL gửi NCC, SL NCC thực sản xuất, SL xuất HĐ NCC, SL đã nhận về, SL còn lại chưa sản xuất (kèm nhãn), SL đã nhận HĐ chưa nhận về.
- **Phần trên, ô nhập:**
  - SL đặt, khi `can_edit_qty`. Gợi ý: *Sửa được kể cả sau khi đã gửi nơi gia công, không phải duyệt lại; máy ghi nhật ký.*
  - SL mẫu Lab, khi `can_edit_sample`.
- **Phần dưới:** lưới *Nhập kho nhiều lần (n lần)* (mục 5.1), chữ giải thích dưới lưới đúng bản mẫu. Vai chỉ xem thì lưới là bảng chỉ đọc kèm câu *vai đang xem chỉ đọc*.
- **Chân hộp:** *Đóng*; thêm *Lưu* khi sửa được. Hai nút cùng đi qua hộp hỏi ở mục 5.3 khi có thay đổi.
- Không có nút xem phiếu. Không có thông tin bảy bộ phận.
- **Sau khi xác nhận:**
  - Gửi một lượt.
  - Báo *Đã lưu: tạo a phiếu kho, cập nhật b phiếu kho, hủy c phiếu kho.*, thêm *Trạng thái đơn: X.* khi trạng thái đổi.
  - Dòng nào *vào sổ lỗi* thì popup không đóng: lưới hiện cột Sổ kho đỏ kèm lý do và nút *Làm lại*.

### M9. Khung ghi của bộ phận

Xem mục 5.4. Mở từ dòng chữ xanh hoặc nút *Duyệt* ở thẻ Lịch sử phê duyệt. Mỗi lần mở gọi một đường đọc phần của bộ phận đó.

### M10. Tiến độ sản xuất (`production-progress-page.tsx`)

- Dựng theo `purchase-progress-page.tsx`: `PageHeader` có dòng mô tả *Theo dõi từng lần nhập kho của các dòng đơn hàng sản xuất.* và nút *Xuất Excel*.
- **Hàng lọc:** ô tìm *Tìm mã ĐHSX, YCSX, nơi gia công, mã/tên SP, số phiếu*; *Tất cả công ty*; *Tất cả nơi gia công*; *Tất cả tiến độ*; *Tất cả tình trạng nhận*; ô chọn *Theo ngày đơn* / *Theo ngày phiếu*; khoảng ngày; nút *Bộ lọc*; tải lại; *Cột*.
- **Bảng:** `DataTable` phẳng 27 cột theo đúng thứ tự bản mẫu (liệt kê ở `config/progress-columns.ts`).
  - Cột *Mã ĐHSX* ghim, đứng yên khi cuộn ngang.
  - Mọi cột bấm tiêu đề để sắp xếp ở máy chủ.
  - Trang 20 dòng, *Tổng n dòng*.
- Không ô số tổng, không biểu đồ.
- Kinh doanh thấy mã ĐHSX là chữ đậm, không liên kết.

### M11. Mẫu in theo nơi gia công, bản in đơn, bản in danh sách hàng cần nhận

Dựng tệp in là việc của Agent 3 (G6). Màn chỉ có ba phần:

- **Nút *In* trên M7:**
  - Mở hộp xem trước gồm tên mẫu đang dùng (*Mẫu đang dùng cho … Đổi ở màn Mẫu in nơi gia công.*), đầu đơn, bảng sản phẩm theo cột của mẫu, hai ô ký.
  - Hộp xem trước đọc một đường dữ liệu xem trước của G6 (tên mẫu, khóa đầu đơn, cột và dòng theo mẫu đang dùng). Mẫu riêng vẽ tự do thì hộp chỉ hiện bảng sản phẩm kèm câu *Bố cục thật theo tệp mẫu*.
  - Nút *Tải tệp Excel* gọi đường tải tệp của G6. Nút *In* in hộp xem trước. Nếu A1 chọn phương án A ở câu Q3 của thiết kế mẫu in, chân hộp có thêm nút *Tải bộ gửi nơi gia công*.
  - Cột bảng lấy theo plan mục 18.5.
- **Nút *Danh sách nhận hàng* ở thẻ Nhập kho:**
  - Mở trang in `/print/production/orders/:id/picking-list`, ngoài khung, theo khuôn các trang in sẵn có (`purchase-order-print-page.tsx`). Trang đọc dữ liệu dạng JSON của G6, không đọc tệp Excel.
  - Cột: STT, Mã HH, Tên sản phẩm, Tên pháp lý, ĐVT, Số lượng thùng, Số lượng lẻ chai gói, Tổng thành phẩm, Ngày sản xuất, Ghi chú.
- **Màn *Mẫu in nơi gia công* (lát 2):**
  - Bảng liệt kê mọi nơi gia công, kể cả nơi chưa có mẫu riêng. Cột: Nơi gia công, Mẫu đang dùng, Loại (*Mẫu riêng* / *Mặc định*), Số cột trong bảng sản phẩm, Trạng thái kiểm.
  - Bấm dòng mở hộp thoại như bản mẫu. Bản mẫu có ô tick 18 cột; thiết kế mẫu in của Agent 3 cho cột do khóa trong tệp quyết định, nên ô tick thành phần chỉ xem *Cột trong bảng sản phẩm*. Đây là chỗ khác bản mẫu, chờ A1 chấp nhận.
  - Hộp còn có: tải tệp mẫu lên, kết quả kiểm theo từng ô, bảng tra khóa thu gọn được, chọn đơn thật để xem trước. Nút: *Dùng mẫu mặc định*, *Kiểm lại*, *Xem trước*, *Bỏ qua*, *Ghi mẫu riêng* (tắt khi lần kiểm cuối còn lỗi).

### M12. Hộp thoại

| Hộp | Nội dung | Nút |
|---|---|---|
| Tách đơn | Dải giải thích đúng bản mẫu; bảng tick dòng: Mã hàng kèm tên, Số đặt, Từ yêu cầu; ô chọn *Chuyển sang*: *Đơn mới, cùng nơi gia công* hoặc đơn nháp cùng nơi | *Bỏ qua*, *Tách*. Báo ngay khi chưa tick dòng nào hoặc tick hết mọi dòng |
| Đổi trạng thái | Dải *Luật tự động lúc này cho ra: …*; ô chọn 18 trạng thái, *Hủy đơn* tắt kèm *(chỉ Quản lý sản xuất)* với người khác; ô *Lý do* bắt buộc | *Trả về tự động* (khi đang đặt tay), *Bỏ qua*, *Ghi* |
| Đóng đơn | Nhận đủ thì đóng luôn, có thông báo. Nhận thiếu thì hỏi *Đơn chưa nhận đủ số đặt. Lý do đóng đơn* | *Bỏ qua*, *Ghi* |
| Tạo yêu cầu thanh toán | Dải *Phải trả · Đã đề nghị · Còn chưa đề nghị*; ô *Số tiền* điền sẵn phần còn chưa đề nghị; ô *Nội dung* điền sẵn *Thanh toán gia công ĐHSX-…* | *Bỏ qua*, *Lập phiếu* (xem mục 11) |
| Trả lại, Từ chối (bộ phận), Trả lại, Hủy (yêu cầu) | `ReasonConfirmDialog` bắt buộc lý do | *Bỏ qua*, *Ghi* |

## 8. Bước một dữ liệu giả, bước hai nối thật

**Bước một**, ngay khi hợp đồng API của Agent 5 được rà đạt. Không chờ máy chủ.

1. Viết `types/` đúng từng trường của hợp đồng: trường trả về là bắt buộc; trường máy chủ có thể chưa trả ở bản cũ thì khai tùy chọn.
2. Viết `api/` đúng đường và tham số của hợp đồng, gọi qua `@/core/api`.
3. Viết `fixtures/`: dữ liệu giả **đúng hình dạng hợp đồng**, lấy từ dữ liệu của bản mẫu (đã ẩn danh: Công ty A, Nơi gia công 1, HH-A).
   - Đủ 18 trạng thái đơn và bảy trạng thái yêu cầu.
   - Một đơn đặt tay, một đơn bị trả lại, một đơn đang duyệt 3/7.
   - Một dòng có ba lần nhập, trong đó một lần vào sổ lỗi.
4. Bài kiểm của màn mock `@/core/api` (không mock axios), trả `fixtures/`.
5. Muốn xem màn trên máy mình khi máy chủ chưa có: một tầng giả trong `api/` chỉ bật khi `import.meta.env.DEV` **và** biến `VITE_PRODUCTION_ORDER_FAKE=1`. Bản dựng dev hoặc prod không bao giờ bật. Tầng này đọc `fixtures/`, giữ thay đổi trong bộ nhớ để thử luồng lưu.

**Bước hai**, theo từng lát, khi Agent 5 đẩy đường thật lên erp-v2:

1. Kéo erp-v2, soát tên trường bằng `git grep` trên mã máy chủ của origin, không chỉ đọc hợp đồng.
2. Gỡ nhánh giả của các đường đã có thật. Lát nào xong thì tầng giả của lát đó xóa hẳn, không để lại.
3. Chạy local với máy chủ thật trên DB local (không đụng DB dev, prod), đi từng màn của lát.
4. Báo A1 dựng dev khi trọn nghiệp vụ của lát.

## 9. Năm lát lập trình

Mỗi lát là một lượt commit và đẩy riêng, có bài kiểm riêng; A1 dựng dev khi trọn nghiệp vụ.

| Lát | Màn và phần | Cần trước | Xong khi |
|---|---|---|---|
| (a) Luồng duyệt nhiều nhánh | Màn thiết kế luồng (`approval-flow-designer-page.tsx`, `flow-settings-panel.tsx`): mỗi chặng thêm ô chọn *Chọn một nhánh theo điều kiện* / *Chạy mọi nhánh cùng lúc*, mặc định cách cũ. `ApprovalTrailCard` hiện tên nhánh cạnh người ký. Lưới bộ phận dùng chung (mục 5.5). Khai hai loại chứng từ ở `entity-link.ts`, `use-approvals.ts` | G1 của Agent 3 có hợp đồng | Bài kiểm cũ của `modules/approval` không sửa mà vẫn xanh; bài mới cho ô chọn cách chạy và tên nhánh. Màn duyệt phiếu kho, nghỉ phép, duyệt dấu, đặt xe nhìn y như trước |
| (b) Yêu cầu sản xuất | Khung thư mục, sáu nơi khai, M1, M2 (thẻ 1, 2, 5, 6, 7; thẻ 3 và 4 hiện rỗng đúng chữ của bản mẫu), M3, M4 | G2 | Kinh doanh lập, sửa, gửi duyệt; Trưởng phòng duyệt, trả lại; Kinh doanh hủy. Bài `routes.test.ts` cho từng vai |
| (c) Đơn hàng tới bước gửi nơi gia công | M5 hai thẻ, M6, M7 thẻ 1, 2, 3, 7, 8, 9 cùng đầu trang, M9, M12 (Tách đơn, Đổi trạng thái), nút *In* (tải tệp từ G6). Thẻ 3 của M2 nối thật | G3, lát (a) | Lên đơn từ hai dòng, gửi duyệt, Pháp lý rồi sáu bộ phận duyệt, tách một dòng, ghi ngày gửi và ngày dự kiến thấy trạng thái tự đổi, đổi tay rồi trả về tự động |
| (d) Nhập kho và tiến độ | M8 cùng lưới gõ và hộp hỏi, M7 thẻ 4, M2 thẻ 4 nối thật, M12 Đóng đơn, M10, bản in danh sách hàng cần nhận | G4 | Ghi hai lần nhập, sửa một, hủy một; số trên đơn và yêu cầu đổi đúng; Tiến độ sản xuất lọc, sắp, xuất Excel đúng tập dòng |
| (e) Lát 2 | M7 thẻ 5 Vật tư đã xuất, thẻ 6 Công nợ cùng hộp Tạo yêu cầu thanh toán, màn Mẫu in nơi gia công, tải bộ hồ sơ | Phần lát 2 của G3, G6 | Theo plan mục 8, 9, 10 |

Thẻ 5 và thẻ 6 của M7 thuộc lát 2. Trong lát (c) chúng hiện hay ẩn là câu hỏi ở mục 11.

## 10. Bài kiểm

Đặt cạnh tệp, chạy bằng vitest. Mỗi màn có bài *dựng được* và các thao tác chính. Mỗi lát chỉ chạy thư mục đã sửa, cộng thêm `src/app/router`, `src/shared/constants`, `src/shared/notifications` khi thêm màn mới.

| Tệp kiểm | Kiểm gì |
|---|---|
| `production-order/routes.test.ts` | Kinh doanh thấy *Yêu cầu sản xuất*, *Tiến độ sản xuất*, không thấy *Đơn hàng sản xuất*; chuyên viên thấy cả ba; người không có khóa nào không thấy nhóm *Đơn hàng*; gõ thẳng đường trang con bị chặn khi thiếu quyền |
| `utils/receipt-diff.test.ts` | Đếm mới, sửa, bỏ, dòng trống; đổi số đặt, số mẫu; sửa rồi sửa lại về giá trị cũ thì không tính là sửa; hủy rồi bỏ hủy |
| `utils/carton-split.test.ts`, `utils/shelf-life.test.ts` | Số thùng và phần lẻ (0, đúng một thùng, quy cách 1); hạn sử dụng qua cuối tháng, năm nhuận |
| `components/date-cell-input.test.tsx` | Gõ `5/1`, `05/01/2027`, `31/2` (sai), xóa trống; bấm lịch chọn ngày |
| `components/receipt-grid.test.tsx` | Năm nút thêm đúng loại và giá trị điền sẵn; Tab đi qua ô; Enter không gửi; vai chỉ xem không có ô nhập; dòng vào sổ lỗi có nút Làm lại |
| `components/order-line-dialog.test.tsx` | Mở popup gọi đúng một đường; đóng khi không đổi thì không hỏi; có đổi thì hiện hộp hỏi với đúng số đếm; *Nhập tiếp* giữ nháp; *Đóng, không lưu* bỏ nháp và không gọi máy chủ; *Xác nhận* gửi một lượt đúng thân lệnh; bấm đúp *Xác nhận* chỉ gửi một lần; Esc khi có thay đổi thì hỏi, không đóng |
| `components/dept-info-dialog.test.tsx` | Ô dựng theo định nghĩa máy chủ trả (chữ, ngày, số, chọn); đã duyệt thì khóa; Sự cố có ô số mẫu; *Lưu và duyệt* có cảnh báo thì hỏi lại, không chặn |
| `components/approval-branches-grid.test.tsx` | Bảy ô đúng nhãn; chỉ ô của bộ phận người xem có ba nút, và chỉ khi đến lượt; chữ n/7 ghép đúng |
| `pages/production-request-list-page.test.tsx` | Thứ tự ô lọc; ô chọn trạng thái có số đếm; lọc đi lên đường dẫn và gửi máy chủ; bấm dòng mở chi tiết; không có cột thao tác; nút *Thêm* chỉ khi có quyền tạo |
| `pages/production-request-detail-page.test.tsx` | Bảy thẻ đúng thứ tự; thẻ chưa có dữ liệu hiện khung đang tải còn thẻ khác đã hiện; Kinh doanh không có liên kết sang đơn; nút theo `actions` |
| `pages/production-request-form-page.test.tsx` | Là trang, có Lưu, Gửi duyệt, Hủy; Thêm SP, xóa dòng; số chai gói tự tính; lỗi theo dòng tô đúng ô; rời trang khi có thay đổi thì hỏi |
| `pages/production-order-list-page.test.tsx` | Hai thẻ có số đếm; ô chọn 18 trạng thái; nút Đang duyệt, Đặt tay; tick dòng chờ qua hai trang rồi Lên đơn mang đủ id |
| `pages/production-order-form-page.test.tsx` | Điền sẵn từ id trên đường dẫn; đơn tự do chọn được mã hàng; cảnh báo vượt số hiện mà vẫn lưu |
| `pages/production-order-detail-page.test.tsx` | Chín thẻ đúng thứ tự, mở hết; không có cột Bảy bộ phận; nút cây viết không chữ; ô Ngày gửi khóa khi cờ tắt; thẻ Công nợ không vẽ khi thiếu quyền đơn giá; *Tách đơn* tắt có lý do |
| `pages/production-progress-page.test.tsx` | 27 cột đúng thứ tự; cột Mã ĐHSX ghim; bấm tiêu đề gửi tham số sắp xếp; Xuất Excel gửi cùng bộ lọc |
| `components/split-order-dialog.test.tsx`, `status-change-dialog.test.tsx`, `close-order-dialog.test.tsx` | Nút và chữ như bản mẫu; Hủy đơn tắt với người không phải Quản lý; lý do bắt buộc |

Cổng kiểm mỗi lượt đẩy: typecheck 0 lỗi, lint 0 lỗi, vitest các thư mục ở trên xanh. Đối chiếu bản mẫu bằng trình duyệt local ở 1440 và màn hẹp, ghi bảng 12 màn cho mục 4.1.

## 11. Chỗ cần A1 chốt

Các điểm dưới đây là chỗ bản mẫu chưa nói rõ, hoặc màn thật phải khác bản mẫu một chút. Agent 2 ghi hướng nghiêng của mình; A1 chốt.

| # | Câu hỏi | Hướng nghiêng |
|---|---|---|
| 1 | Ô lọc thương hiệu, người lập, người phụ trách, khoảng ngày (điều kiện xong 4.5 đòi có) không bày trên bản mẫu | Đặt trong khung *Bộ lọc* nâng cao như Tiến độ đơn mua hàng, hàng lọc chính giữ đúng bản mẫu |
| 2 | Ô ngày gõ được là thành phần mới vì `DatePicker` không gõ được | Viết trong thư mục mới trước; dùng ổn thì nâng thành tùy chọn của `DatePicker` ở một lượt riêng, có bài kiểm cho các màn đang dùng |
| 3 | Cột chọn dòng ở M1, M5 có trên bản mẫu nhưng lát 1 chưa có thao tác hàng loạt nào | Giữ như bản mẫu, dùng để *Xuất Excel* các dòng đã chọn; chưa chọn dòng nào thì xuất theo bộ lọc |
| 4 | *Tạo yêu cầu thanh toán*: bản mẫu là hộp lập phiếu ngay; plan mục 10 nói mở phiếu của phần Tài chính điền sẵn | Mở trang tạo Yêu cầu thanh toán của Tài chính điền sẵn nơi gia công và đơn, để không có hai chỗ lập cùng một phiếu |
| 5 | Thẻ 5, thẻ 6 của M7 thuộc lát 2. Lúc lên dev các lát (c), (d) thì hiện hay ẩn | Ẩn tới lát (e), vì thẻ rỗng làm người dùng tưởng đã có chức năng. Bảng 12 màn ghi đây là chỗ khác có lý do |
| 6 | Loại tệp của Sản xuất (Đơn gửi nơi gia công, Hóa đơn, Biên bản giao nhận, Phiếu nhập kho, Mockup, Khác) | `DocumentAttachmentsCard` nhận danh mục loại theo `entity`; Agent 5 khai danh mục cho hai loại chứng từ mới |
| 7 | Đụng `modules/production/routes.tsx` (hai dòng trải mảng và mảng `entities` của Tổng quan) | Chấp nhận; báo người đang sửa phân hệ Sản xuất trước khi đẩy |
| 8 | Màn *Việc cần duyệt* và *Trạng thái và luật* của bản mẫu | Không làm màn riêng: việc cần duyệt nằm ở màn duyệt chung; bảng luật trạng thái ghi trong tài liệu chức năng của Agent 6 |

## 12. Bản 0.2: đã lập trình

Viết ngắn; chi tiết từng việc ở nhật ký commit của `frontend-v2/src/modules/production-order/`.

**Đã có trên erp-v2 (26/12/2026):** M5 (hai thẻ), M6, M7 (thẻ Thông tin chung, Sản phẩm, Lịch sử phê duyệt kèm lưới bảy bộ phận, Nhập kho, Công nợ nơi gia công, Tệp, Trao đổi, Lịch sử thao tác), M8 (nửa trên; bảng nhập kho của Agent 6), M9, M11 bản cơ bản (hộp xem trước In, trang in Danh sách hàng cần nhận), M12 (Tách đơn, Đổi trạng thái, Đóng, Mở lại). Màn Yêu cầu và Tiến độ do Agent 6 làm.

**Nguồn dữ liệu.** Công tắc từng khu ở `api/data-source.ts`. Đã nối máy chủ: `request`, `order`, `receipt`, `progress`, `approval`. Còn dữ liệu mẫu: `payable` (thẻ Công nợ, chờ máy chủ). Màn còn dữ liệu mẫu hiện dải nhắc `MockDataBanner`.

**Khác bản 0.1:**

- Mã chứng từ là tiền tố cộng id 5 chữ số (`YCSX00012`, `DHSX00031`); không làm phần chuyển đơn cũ từ sheet (plan điều 24 tạm gác).
- Không có màn duyệt chung; danh sách đơn có lọc nhanh *Chờ tôi duyệt*.
- Lưới bảy bộ phận đọc `stages[].branches[]` của luồng duyệt nhiều nhánh (G1); nút Duyệt mở khung bộ phận, còn ô trống thì hỏi trước (plan điều 40).
- Hộp lý do riêng `reason-dialog.tsx`: lý do trống báo tại ô, lỗi máy chủ ở ô lý do cũng hiện tại ô (plan điều 37).
- Hộp xóa ngày gửi có ba lựa chọn (plan điều 26); hai ngày sau ghi được trước ngày gửi, chỉ nhắc (plan điều 38).
- Thẻ Công nợ: đơn giá theo dòng, thuế suất theo nơi gia công chỉ xem (plan điều 49); nút Tạo yêu cầu thanh toán mở trang tạo của Tài chính với các khoản còn chưa đề nghị.

**Cố ý khác bản mẫu 1.1** (A1 đã báo chủ dự án, ghi ở `tien-do.md` mục 5):

1. Nút Xuất Excel ở thanh công cụ của bảng (khung ERP như Đơn mua hàng), giữ cột ô chọn để xuất các đơn đã chọn.
2. Danh sách đơn thêm *Chờ tôi duyệt* và *Lọc thêm* (người phụ trách, khoảng ngày); thẻ Chờ lên đơn thêm ô tìm, lọc, xem Đã bỏ, Bỏ phần còn lại và Hoàn lại (plan điều 19, 34).
3. Nút chính đặt cuối hàng nút (Hủy rồi Lưu; Gửi duyệt sau Đổi trạng thái).
4. Hộp Đổi trạng thái có nhãn hai nhóm; *Hoàn thành* không chọn tay.
5. Lưới bộ phận ghi *Xem thông tin bộ phận*.
6. Chưa làm: thẻ Vật tư đã xuất, nút Tải bộ hồ sơ (.zip), mẫu in riêng theo nơi gia công.
7. Các luật mới của plan mà bản mẫu chưa có: nhắc vàng không chặn, lỗi tại ô, hỏi trước khi duyệt.

