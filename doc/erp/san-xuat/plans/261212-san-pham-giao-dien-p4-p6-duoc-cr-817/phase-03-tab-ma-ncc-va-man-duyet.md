# Phase 03. Tab Mã nhà cung cấp và màn Duyệt mã nhà cung cấp

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 2,5 ngày (tab 1,5; màn duyệt 1). Cần [phase 01](phase-01-nen-chung.md). Căn cứ: việc để P9 ở
[phase 02 của P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/phase-02-man-hinh.md); mục *Cặp mã nhà cung cấp* của
[api.md](../../tai-lieu-ky-thuat/api.md); B13 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md).

## 1. Ai thấy gì

| Người xem | Tab Mã nhà cung cấp | Màn Duyệt mã nhà cung cấp |
|---|---|---|
| Thiếu cả `bom.read` lẫn `supplier.read` | Không có tab (`showWhen: (_, can) => can('bom','read') \|\| can('supplier','read')`) | Không có mục menu, gõ thẳng đường dẫn ra trang cấm |
| Có một trong hai | Xem bảng, mở chi tiết (cảnh báo) | Như trên nếu thiếu `product.approve` |
| Thêm `product.write` | Thêm, sửa, đặt mặc định, ngưng, mở lại, xóa | |
| Thêm `product.approve` | Cột tick ở dòng chờ duyệt, nút *Duyệt* | Có mục menu và màn |

Vì `supplier.read` nằm trong `_CATALOG_READ`, mọi Trưởng phòng, Quản lý công ty, Thu mua, Kho sẽ thấy tab này (hệ quả đã nhận ở quyết 1 của P5; câu
chờ chốt 3 ở plan.md). Ghi cần `product.write` (hôm nay Thu mua có), duyệt cần `product.approve` (Quản lý thu mua, `admin`).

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

Khổ 390: `mobileCard` mỗi cặp một thẻ (nhà cung cấp, mã bên họ, quy đổi, nhãn trạng thái, menu thao tác); nút *Thêm cặp mã* nằm trên bảng.

## 3. Hành vi của tab

1. Tải `GET /api/product-supplier-codes?product_id=<id>&page_size=200`. Một mã hiếm khi quá 200 cặp; quá thì hiện *(hiện 200 / N cặp đầu)*. Bảng nạp đủ
   nên xếp ở trình duyệt (luật 8 mục *Sắp xếp cột*). Rỗng: *Mã này chưa có cặp mã nhà cung cấp nào.*
2. Nhãn trạng thái, tình trạng hàng lấy `status_label`, `stock_condition_label` backend trả; màu theo mã so với `SUPPLIER_CODE_STATUS_CODE`.
3. Thao tác theo hàm thuần `getSupplierCodeActions(pair, can)` (`utils/supplier-code-actions.ts`):

   | Trạng thái | Sửa | Đặt mặc định | Ngưng | Mở lại | Duyệt | Xóa |
   |---|---|---|---|---|---|---|
   | Chờ duyệt | đủ trường | khi chưa mặc định | có | | `product.approve` | có |
   | Đã duyệt | đủ trường, đổi mã bên họ / đơn vị / hệ số thì hỏi lại *Cặp sẽ về Chờ duyệt, phải duyệt lại* | khi chưa mặc định | có | | | có |
   | Ngưng dùng | chỉ tên bên họ, ghi chú (ba ô then chốt hiện bằng `ReadOnlyValue`) | | | có | | có |

   Mọi mục trừ *Duyệt* cần `product.write`.
4. Hộp thêm / sửa (`product-supplier-code-form-dialog.tsx`, react-hook-form + zod):
   - Nhà cung cấp: `SearchSelect` nguồn danh sách nhà cung cấp đang dùng (có sẵn ở `api/supplier-api.ts`). Tình trạng hàng: `STOCK_CONDITION` lọc giá trị
     1 đến 3 (quyết 11), mặc định *Dùng được*. Ba ô này chỉ nhập lúc thêm; lúc sửa hiện `ReadOnlyValue` (muốn đổi thì xóa rồi thêm lại).
   - Mã bên họ, tên bên họ: `Input` có `maxLength` khớp schema (100, 255). Đơn vị bên họ: `SearchSelect` từ `/api/units` (giá trị là id).
   - Hệ số: `NumberInput` lớn hơn 0, tối đa 6 số lẻ, **để trống được lúc thêm** (backend tự tính khi cùng nhóm vật lý, còn lại 1). Dưới ô luôn có câu
     *1 <đơn vị bên họ> = <hệ số> <đơn vị tồn của mã>* (`factorSentence`) để người nhập không hiểu ngược chiều.
   - Ghi chú tối đa 500. Gửi PATCH chỉ các trường đã đổi; không đổi gì thì không gửi, báo *Không có gì thay đổi*.
   - Lưu xong: trả về có `warnings` (`factor_differs_from_units`, `product_no_stock_unit`, `product_stopped`, `supplier_inactive`) thì báo bằng toast
     cảnh báo, không chặn. 400 (trùng cặp, mã hay nhà cung cấp đã ngưng) hiện nguyên câu; 409 báo thử lại.
   - Bốn bẫy biểu mẫu: hộp không chia tab; Enter trong hộp chỉ lưu hộp (hộp là `<form>` riêng, nằm ngoài biểu mẫu Thông tin); mọi nút không phải
     *Lưu* khai `type="button"`; chặn bấm đúp bằng `useSingleFlight`.
5. Ngưng: `ReasonConfirmDialog` với `optional`, trần 200 ký tự; ghép vào đầu ghi chú quá 500 thì backend trả 400, hiện nguyên câu. Mở lại, đặt mặc định:
   hộp xác nhận ngắn. Xóa: `DeleteConfirmButton`.
6. Duyệt: cột tick chỉ ở dòng *Chờ duyệt*; nút *Duyệt N cặp đã chọn* gọi `POST /approve {ids}`. Cả lô hoặc không gì: 400 xung đột thì mở hộp liệt kê
   các dòng backend nêu (hình dạng thân lỗi chốt ở bước `curl` của phase 01), không bỏ tick để người dùng gỡ dòng sai rồi duyệt lại. Xong báo *Đã duyệt
   N cặp, bỏ qua M cặp đã duyệt sẵn*.

## 4. Màn Duyệt mã nhà cung cấp

- Đường `/production/supplier-codes/pending` (`appRoutes.production.supplierCodeApproval`); mục menu *Duyệt mã nhà cung cấp*, nhóm *Danh mục*,
  `entity: 'product'`, `action: 'approve'`. Mục menu là cái gác đường (gác điều hướng mặc định mở: thiếu mục menu là ai đăng nhập cũng vào).
- `DataTable` phân trang tại máy chủ, `status=1` cố định, lọc nhà cung cấp (`SearchSelect`), ô tìm `q` (mã hay tên của mình) và `supplier_item_code`;
  bộ lọc nằm trên đường dẫn; đổi bộ lọc kéo về trang 1 bằng `usePageResetOnFilterChange` theo giá trị tìm đã hoãn; xếp tại máy chủ theo khóa backend
  nhận (`supplier_code` mặc định, `supplier_item_code`, `product_code`, `updated_at`).
- Cột: nhà cung cấp, mã bên họ, tên bên họ, mã của mình (link sang `/production/products/<id>?tab=supplier-codes`), tên, quy đổi, tình trạng hàng, ngày
  sửa. Cột tick trên trang đang xem; nút *Duyệt N cặp đã chọn* (trần 500, trang tối đa 200 nên không chạm trần nhưng vẫn kiểm).
- Rỗng: không lọc là *Không có cặp mã nào chờ duyệt.*; có lọc là *Không có cặp chờ duyệt khớp bộ lọc.* kèm nút *Xóa lọc*.
- Khổ 390: `mobileCard`, ô tick trong thẻ.

## 5. Tệp

| Tệp (dưới `modules/production/` trừ khi ghi khác) | Việc | Cỡ ước |
|---|---|---|
| `components/product-supplier-code-tab.tsx` | Khung tab, bảng, nút thêm, duyệt chọn | 150 |
| `config/product-supplier-code-columns.tsx` | Hàm dựng cột dùng chung cho tab và màn duyệt (P9 dùng lại cho B13) | 130 |
| `components/product-supplier-code-form-dialog.tsx` | Hộp thêm / sửa | 190 |
| `components/product-supplier-code-row-actions.tsx` | Menu thao tác một dòng, hộp ngưng, xác nhận | 140 |
| `components/supplier-code-approve-conflict-dialog.tsx` | Hộp liệt kê dòng xung đột | 60 |
| `utils/supplier-code-actions.ts` | `getSupplierCodeActions(pair, can)` | 50 |
| `schemas/product-supplier-code-schema.ts` | zod của hộp (trần chuỗi, hệ số lớn hơn 0, 6 số lẻ) | 50 |
| `pages/supplier-code-approval-page.tsx` | Màn duyệt | 170 |
| `routes.tsx` | Mục menu và route màn duyệt | +12 |
| `shared/constants/app-routes.ts` | `supplierCodeApproval` | +1 |
| `config/product-detail-tabs.tsx` | Tab `supplier-codes` *Mã nhà cung cấp* | +10 |

Không thêm khóa quyền nên `permission-types.ts`, `permission-groups.ts` giữ nguyên; tiền tố `/production` đã có ở `notification-link.ts`.

## 6. Việc cần làm

- [ ] `utils/supplier-code-actions.ts`, `schemas/product-supplier-code-schema.ts` kèm bài kiểm
- [ ] Hàm dựng cột, tab, hộp thêm / sửa, menu thao tác
- [ ] Duyệt chọn trong tab, hộp xung đột
- [ ] Màn duyệt, mục menu, route; `routes.test.ts` thêm ca *thiếu `product.approve` không thấy mục*
- [ ] Bài kiểm ở [phase 05](phase-05-kiem-thu.md)

## 7. Xong khi

Ca M1 đến M12 ở [phase 05](phase-05-kiem-thu.md) đạt; ba cổng xanh; chạy thêm vitest `src/app/router src/shared/constants src/shared/notifications`
(có route mới).

## 8. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Người nhập hiểu ngược chiều hệ số | Cao × Cao (Kho đổi sai số lượng) | Câu *1 A = n B* luôn hiện dưới ô, bài kiểm `factorSentence` |
| Gửi tình trạng 4 (*Chờ kiểm*) | Trung bình × Thấp (422) | Lọc 1 đến 3, bài kiểm |
| Bảng duyệt hiện tick ở dòng không phải chờ duyệt | Thấp × Thấp | Hàm thuần; backend bỏ qua dòng đã duyệt, 400 dòng ngưng |
| Tab lộ cho nhiều người có `supplier.read` | Chắc chắn × Thấp | Đã nhận ở P5 (không tiền, không công thức); câu chờ chốt 3 |
| Thân lỗi 400 xung đột không có danh sách tách sẵn | Trung bình × Thấp | Hiện nguyên câu backend trong hộp |

## 9. Quay lui

Bỏ tab ở `product-detail-tabs.tsx`; bỏ mục menu và route ở `routes.tsx`, `app-routes.ts`. Không có dữ liệu nào chỉ màn này tạo ra mà đường API không tạo.
