# Phase 03. Tab Mã nhà cung cấp và màn Duyệt mã nhà cung cấp

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026; sửa theo rà cổng 2 (B6, B7, B8, C2, C6, C8) | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 3 ngày (tab 1,5; màn duyệt 1; `routes.test.ts` mới và bài kiểm 0,5). Làm sau [phase 02](phase-02-tab-dinh-muc.md).
Căn cứ: việc để P9 ở [phase 02 của P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/phase-02-man-hinh.md); mục *Cặp mã nhà cung cấp* của
[api.md](../../tai-lieu-ky-thuat/api.md); B13 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md).

## 1. Ai thấy gì

| Người xem | Tab Mã nhà cung cấp | Màn Duyệt mã nhà cung cấp |
|---|---|---|
| Thiếu cả `bom.read` lẫn `supplier.read` | Không có tab (`showWhen: (_, can) => can('bom','read') \|\| can('supplier','read')`) | Có `product.approve` thì vào được (mục menu gác `product.approve`) nhưng trang tự kiểm và hiện *Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp.*, không gọi API |
| Có một trong hai | Xem bảng, mở chi tiết (cảnh báo) | Thiếu `product.approve`: không có mục menu, gõ thẳng đường dẫn ra trang cấm |
| Thêm `product.write` | Thêm, sửa, đặt mặc định, ngưng, mở lại, xóa | |
| Thêm `product.approve` | Cột tick ở dòng chờ duyệt, nút *Duyệt* | Đủ màn |

Màn duyệt chạy được khi có **`product.approve` VÀ một trong `bom.read`, `supplier.read`** (đường danh sách gác hai khóa đọc, đường duyệt gác
`product.approve`). Seed hiện cấp `supplier.read` cho nhóm quản lý nên ca thiếu khóa đọc hiếm, nhưng ai cũng chỉnh được ở màn Phân quyền.

Vì `supplier.read` nằm trong `_CATALOG_READ`, mọi Trưởng phòng, Quản lý công ty, Thu mua, Kho thấy tab này (đã nhận ở quyết 1 của P5, câu chờ chốt 3 đã
chốt *hiện*). Ghi cần `product.write` (hôm nay Thu mua có), duyệt cần `product.approve` (Quản lý thu mua, `admin`).

## 2. Bản phác tab

```
┌ Mã nhà cung cấp của mã SP001 ─────────── [Duyệt 2 cặp đã chọn] [Tải lại] [Cột] [+ Thêm cặp mã] ┐
│ □ │ Nhà cung cấp     │ Mã bên họ │ Tên bên họ │ Quy đổi              │ Tình trạng │ Trạng thái │ Mặc định │ Người duyệt │ … │
│ □ │ NCC01 Cty A      │ A-778     │ Chai 500   │ 1 thùng = 24 chai    │ Dùng được  │ Chờ duyệt  │ có       │             │ … │
│   │ NCC02 Cty B      │ B-12      │            │ 1 chai = 1 chai      │ Lỗi        │ Đã duyệt   │ có       │ Nguyễn …    │ … │
│   │ NCC02 Cty B      │ B-12X     │            │ 1 chai = 1 chai      │ Dùng được  │ Ngưng dùng │          │ Nguyễn …    │ … │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
 menu …: Sửa · Đặt mặc định · Ngưng · Mở lại · Duyệt · Xóa (chỉ hiện mục được phép)
```

Khổ 390: `mobileCard` mỗi cặp một thẻ (nhà cung cấp, mã bên họ, quy đổi, nhãn trạng thái, menu thao tác); nút *Thêm cặp mã* nằm trên bảng; hộp thêm /
sửa một cột.

## 3. Hành vi của tab

1. Tải `GET /api/product-supplier-codes?product_id=<id>&page_size=200` với `enabled: can('bom','read') || can('supplier','read')`. Một mã hiếm khi quá
   200 cặp; quá thì hiện *(hiện 200 / N cặp đầu)*. Bảng nạp đủ nên xếp ở trình duyệt. Rỗng: *Mã này chưa có cặp mã nhà cung cấp nào.*
2. Nhãn trạng thái, tình trạng hàng lấy `status_label`, `stock_condition_label`; màu so mã với `SUPPLIER_CODE_STATUS_CODE`. Quy đổi hiện
   `factorSentence(supplier_unit_name, conversion_factor, stock_unit_name)`, hệ số qua `formatDecimal`.
3. Thao tác theo hàm thuần `getSupplierCodeActions(pair, can)` (`utils/supplier-code-actions.ts`):

   | Trạng thái | Sửa | Đặt mặc định | Ngưng | Mở lại | Duyệt | Xóa |
   |---|---|---|---|---|---|---|
   | Chờ duyệt | đủ trường | khi chưa mặc định | có | | `product.approve` | có |
   | Đã duyệt | đủ trường, đổi mã bên họ / đơn vị / hệ số thì hỏi lại *Cặp sẽ về Chờ duyệt, phải duyệt lại* | khi chưa mặc định | có | | | có |
   | Ngưng dùng | chỉ tên bên họ, ghi chú (ba ô then chốt hiện bằng `ReadOnlyValue`) | | | có | | có |

   Mọi mục trừ *Duyệt* cần `product.write`.
4. Hộp thêm / sửa (`product-supplier-code-form-dialog.tsx`, react-hook-form + zod):
   - Nhà cung cấp: `SearchSelect` nguồn danh sách nhà cung cấp đang dùng (có sẵn ở `api/supplier-api.ts`). Tình trạng hàng: `STOCK_CONDITION` lọc giá trị
     1 đến 3 (quyết 11), mặc định *Dùng được*. Ba ô này chỉ nhập lúc thêm; lúc sửa hiện `ReadOnlyValue` (muốn đổi thì xóa rồi thêm lại) và **không bao
     giờ gửi** trong PATCH (schema cấm trường lạ, trả 400 / 422).
   - Mã bên họ, tên bên họ: `Input` có `maxLength` khớp schema (100, 255). Đơn vị bên họ: `SearchSelect` từ `/api/units` (giá trị là id).
   - Hệ số: `NumberInput` lớn hơn 0, tối đa 6 số lẻ. **Để trống lúc thêm thì bỏ khóa khỏi thân** (không gửi `null`, `null` là 422): backend tự tính khi
     cùng nhóm vật lý, còn lại 1. Lúc sửa: đổi đơn vị mà không đụng ô hệ số thì hộp báo *Hệ số sẽ được tính lại theo đơn vị mới* (backend tự tính lại).
     Dưới ô luôn có câu *1 <đơn vị bên họ> = <hệ số> <đơn vị tồn của mã>*; lưu xong cập nhật câu theo hệ số **backend trả về**, không theo số đã gõ.
   - Ghi chú tối đa 500. PATCH chỉ gửi trường đã đổi; không đổi gì thì không gửi, báo *Không có gì thay đổi*.
   - Lưu xong: trả về có `warnings` (`factor_differs_from_units`, `product_no_stock_unit`, `product_stopped`, `supplier_inactive`) thì toast cảnh báo,
     không chặn. 400 (trùng cặp, mã hay nhà cung cấp đã ngưng) hiện nguyên câu; 409 báo thử lại.
   - Bốn bẫy biểu mẫu: hộp không chia tab; Enter trong hộp chỉ lưu hộp (hộp là `<form>` riêng, ngoài biểu mẫu Thông tin); mọi nút không phải *Lưu* khai
     `type="button"`; chặn bấm đúp bằng `useSingleFlight`.
5. Ngưng: `ReasonConfirmDialog` với `optional`, trần 200 ký tự; ghép vào đầu ghi chú quá 500 thì backend trả 400, hiện nguyên câu. Mở lại, đặt mặc định:
   hộp xác nhận ngắn. Xóa: `DeleteConfirmButton`.
6. Duyệt: cột tick chỉ ở dòng *Chờ duyệt*; nút *Duyệt N cặp đã chọn* gọi `POST /approve {ids}`. Cả lô hoặc không gì. Lỗi 400 là **một chuỗi** backend
   nối các câu bằng `; ` (tối đa 20 câu, có thể kèm *(và N lỗi nữa)*), không có `details`: hộp `supplier-code-approve-error-dialog.tsx` **hiện nguyên
   chuỗi đó** (giữ xuống dòng sau mỗi `; ` cho dễ đọc là việc trình bày, không tách ý, không bắt id), giữ nguyên tick để người dùng tự gỡ dòng sai rồi
   duyệt lại. Câu *Không có cặp mã id N* (cặp không có hoặc ngoài phạm vi duyệt) hiện như mọi câu khác, không báo như lỗi hệ thống (quyết 16). Xong báo
   *Đã duyệt N cặp, bỏ qua M cặp đã duyệt sẵn*.

## 4. Màn Duyệt mã nhà cung cấp

- Đường `/production/supplier-codes/pending` (`appRoutes.production.supplierCodeApproval`); mục menu *Duyệt mã nhà cung cấp*, nhóm *Danh mục*,
  `entity: 'product'`, `action: 'approve'`. Mục menu là cái gác đường (gác điều hướng mặc định mở: thiếu mục menu là ai đăng nhập cũng vào). Trang tự kiểm
  thêm `can('bom','read') || can('supplier','read')`: thiếu thì hiện câu thiếu quyền ở mục 1, hook tắt (`enabled: false`).
- `DataTable` phân trang tại máy chủ, `status=1` cố định, lọc nhà cung cấp (`SearchSelect`), ô tìm `q` (mã hay tên của mình) và `supplier_item_code`;
  bộ lọc nằm trên đường dẫn; đổi bộ lọc kéo về trang 1 bằng `usePageResetOnFilterChange` theo giá trị tìm đã hoãn; xếp tại máy chủ theo khóa backend
  nhận (`supplier_code` mặc định, `supplier_item_code`, `product_code`, `updated_at`); dùng chung hàm dựng cột với tab.
- Cột: nhà cung cấp, mã bên họ, tên bên họ, mã của mình (link sang `/production/products/<id>?tab=supplier-codes`), tên, quy đổi, tình trạng hàng, ngày
  sửa. Cột tick trên trang đang xem; nút *Duyệt N cặp đã chọn* (trần 500, trang tối đa 200 nên không chạm trần nhưng vẫn kiểm); lỗi theo mục 3.6.
- Rỗng: không lọc là *Không có cặp mã nào chờ duyệt.*; có lọc là *Không có cặp chờ duyệt khớp bộ lọc.* kèm nút *Xóa lọc*.
- Khổ 390: `mobileCard`, ô tick trong thẻ.
- Duyệt ở đây làm mới gốc `allSupplierCodes` và `allProductHistory` (phase 01 mục 3), nên tab của mã đang mở ở tab trình duyệt khác cũng tải lại.

## 5. Tệp

| Tệp (dưới `modules/production/` trừ khi ghi khác) | Việc | Cỡ ước |
|---|---|---|
| `components/product-supplier-code-tab.tsx` | Khung tab, bảng, nút thêm, duyệt chọn | 150 |
| `config/product-supplier-code-columns.tsx` | Hàm dựng cột dùng chung cho tab và màn duyệt (P9 dùng lại cho B13) | 130 |
| `components/product-supplier-code-form-dialog.tsx` | Hộp thêm / sửa | 190 |
| `components/product-supplier-code-row-actions.tsx` | Menu thao tác một dòng, hộp ngưng, xác nhận | 140 |
| `components/supplier-code-approve-error-dialog.tsx` | Hộp hiện nguyên chuỗi lỗi duyệt lô | 50 |
| `utils/supplier-code-actions.ts` | `getSupplierCodeActions(pair, can)` | 50 |
| `utils/supplier-code-patch.ts` | `buildSupplierCodePatch(before, values)`: chỉ trường đổi, bỏ hệ số trống, không bao giờ có ba trường cấm | 50 |
| `schemas/product-supplier-code-schema.ts` | zod của hộp (trần chuỗi, hệ số lớn hơn 0, 6 số lẻ) | 50 |
| `pages/supplier-code-approval-page.tsx` | Màn duyệt | 170 |
| `routes.tsx` | Mục menu và route màn duyệt | +12 |
| `routes.test.ts` (**tạo mới**, phân hệ chưa có; theo khuôn `modules/inventory/routes.test.ts`) | Ai thấy mục nào | 80 |
| `shared/constants/app-routes.ts` | `supplierCodeApproval` | +1 |
| `config/product-detail-tabs.tsx` | Tab `supplier-codes` *Mã nhà cung cấp* | +10 |

Không thêm khóa quyền nên `permission-types.ts`, `permission-groups.ts` giữ nguyên; tiền tố `/production` đã có ở `notification-link.ts`.

## 6. Việc cần làm

- [ ] `utils/supplier-code-actions.ts`, `utils/supplier-code-patch.ts`, `schemas/product-supplier-code-schema.ts` kèm bài kiểm
- [ ] Hàm dựng cột, tab, hộp thêm / sửa, menu thao tác
- [ ] Duyệt chọn trong tab, hộp lỗi hiện nguyên chuỗi
- [ ] Màn duyệt (kể cả nhánh thiếu khóa đọc), mục menu, route
- [ ] `routes.test.ts` mới: thiếu `product.approve` không thấy mục *Duyệt mã nhà cung cấp*; có thì thấy
- [ ] Bài kiểm ở [phase 05](phase-05-kiem-thu.md)

## 7. Xong khi

Ca M1 đến M14 ở [phase 05](phase-05-kiem-thu.md) đạt; ba cổng xanh; chạy thêm vitest `src/app/router src/shared/constants src/shared/notifications`
(có route mới).

## 8. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Người nhập hiểu ngược chiều hệ số | Cao × Cao (Kho đổi sai số lượng) | Câu *1 A = n B* luôn hiện, cập nhật theo số backend trả; bài kiểm `factorSentence` |
| Gửi tình trạng 4 (*Chờ kiểm*), gửi `null` hệ số, gửi trường cấm khi sửa | Trung bình × Thấp (422 / 400) | Lọc 1 đến 3; `buildSupplierCodePatch` có bài kiểm |
| Phạm vi duyệt hẹp hơn phạm vi đọc: một lô trên màn duyệt hỏng cả lô | Thấp × Trung bình | Chấp nhận (quyết 16); hiện đúng câu backend, giữ tick; ca M11 |
| Người có `product.approve` thiếu khóa đọc mở màn duyệt | Thấp × Thấp | Trang tự kiểm, câu thiếu quyền, không gọi API |
| Tab lộ cho nhiều người có `supplier.read` | Chắc chắn × Thấp | Đã nhận ở P5 (không tiền, không công thức) |

## 9. Quay lui

Bỏ tab ở `product-detail-tabs.tsx`; bỏ mục menu và route ở `routes.tsx`, `app-routes.ts`. Không có dữ liệu nào chỉ màn này tạo ra mà đường API không tạo.
