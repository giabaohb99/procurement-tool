# Phase 01. Nền chung

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026; sửa theo rà cổng 2 (B2, B3, B8, B9, B10, B11, C8) | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 1 ngày. Phase sau đều dựa vào phase này.

## 1. Điểm soát sau lượt gộp `erp-v2` (đã đạt 14/12/2026)

Lượt gộp `origin/erp-v2` vào `feature-product` xong ở commit `6e6a165f9`: không còn tệp xung đột, không dấu `<<<<<<<`. Đã soát:

1. `statuses.ts` (tệp sinh) có đủ `BOM_STATUS`, `BOM_LINE_ROLE`, `BOM_QTY_BASIS`, `BOM_SUPPLIER`, `BOM_PURPOSE`, `SUPPLIER_CODE_STATUS`,
   `STOCK_CONDITION` cùng các khối `*_CODE`.
2. `CrudTab` có cả `permission` (duoc-CR-813) lẫn `showWhen(row, can)` (từ `erp-v2`).
3. `permission-types.ts` có `bom`.

Còn gộp tiếp từ `erp-v2` trước khi bắt đầu thì chạy lại đúng ba bước này (với `statuses.ts`: chạy `backend/scripts/gen_status_ts.py`, không sửa tay).

## 2. Tệp tạo mới (mọi tệp dưới `frontend-v2/src/modules/production/`)

| Tệp | Nội dung |
|---|---|
| `types/bom.ts` | `BomSummary` (dòng danh sách), `BomDetail` (thêm `lines`, `warnings: BomWarning[]`), `BomLine`, `BomWarning {code, message, line_no?}` (cảnh báo của chi tiết bản). Kết quả bung khai **riêng**: `BomExplodeResult {lines: BomExplodeLine[], warnings: BomExplodeWarning[]}`, `BomExplodeWarning {code, message, product_code}`, `BomExplodeLine {level, parent_product_code, component_code, component_text, line_roles: number[], qty, unit_name, supplied_by, effective_supplied_by, child_bom_id, is_stock_item, warnings: string[]}`: dòng bung **không có `id`, không có tên thành phần, không có `*_label`**, `warnings` của dòng là mã trần. Trường số khai `string \| number \| null` |
| `types/product-supplier-code.ts` | `ProductSupplierCode`, `ProductSupplierCodeInput` (thêm), `ProductSupplierCodePatch` (sửa: chỉ `supplier_item_code`, `supplier_item_name`, `supplier_unit_id`, `conversion_factor`, `note`), `SupplierCodeApproveResult {approved, skipped, approved_count, skipped_count}` |
| `types/product-history.ts` | `ProductHistoryPage {items, next_before_id, truncated}`, `ProductHistoryEntry`, `ProductHistoryChange` (có `snapshot_json`, `is_masked`, `mask_reason: 'no_permission' \| 'not_stored' \| null`) |
| `api/bom-api.ts` | `listBoms(params)`, `getBom(id)`, `activateBom`, `setDefaultBom`, `retireBom(id, note)`, `explodeBom(id, {qty, levels?})`, `exportBom(bom, {levels: '1' \| 'all', qty?})` gọi `downloadFile('/api/boms/{id}/export', 'dinh-muc-<mã bản>.xlsx', params)` (tên thứ hai chỉ là tên dự phòng, tên thật do backend đặt; `qty` chỉ gửi khi `levels = 'all'`) |
| `api/product-supplier-code-api.ts` | `listSupplierCodes(params)`, `createSupplierCode` (hệ số trống thì **bỏ khóa khỏi thân**, không gửi `null`), `updateSupplierCode` (chỉ trường đổi; không bao giờ gửi `product_id`, `supplier_id`, `stock_condition`: schema cấm trường lạ), `deleteSupplierCode`, `setDefaultSupplierCode`, `stopSupplierCode(id, note?)`, `reopenSupplierCode`, `approveSupplierCodes(ids)` |
| `api/product-history-api.ts` | `getProductHistory({object, id, before_id?, limit, views})` |
| `hooks/use-boms.ts` | `useProductBoms(productId, {enabled})`, `useBom(bomId, {enabled})` (`staleTime` 5 phút, `refetchOnWindowFocus: false`), `useBomLifecycle(productId)` trả ba mutation |
| `hooks/use-bom-explode.ts` | `useMutation` gọi `explodeBom` (không `useQuery`: đường có ghi nhật ký, bẫy *gọi API tốn lúc mở màn*) |
| `hooks/use-product-supplier-codes.ts` | `useProductSupplierCodes(params, {enabled})` cùng bảy mutation |
| `hooks/use-product-history.ts` | `useInfiniteQuery` theo `before_id` |
| `utils/decimal-format.ts` | `formatDecimal(value)`: xem mục 4. `factorSentence(theirUnit, factor, stockUnit)` trả *1 thùng = 24 chai* (thiếu đơn vị thì thay bằng *đơn vị bên họ* / *đơn vị tồn*, không bỏ trống) |

Mỗi tệp dưới 200 dòng; gọi API chỉ qua `apiGet / apiPost / apiPatch / apiPut / apiDelete` và `downloadFile(url, filename, params?)` của `@/core/api`.
Mọi hook đọc nhận `enabled` và component truyền `enabled: can(...)` như `ProductStockTab`, không chỉ trông vào tab bị ẩn (P9 dùng lại component ở chỗ
khác sẽ không gọi API để ăn 403).

## 3. Tệp sửa

| Tệp | Sửa |
|---|---|
| `shared/constants/query-keys.ts` | Khối `production`, mỗi nhóm **một gốc chung** để làm mới theo tiền tố trúng cả danh sách lẫn chi tiết: `allBoms = ['production','boms']`, `boms(params) = [...allBoms,'list',params]`, `bom(id) = [...allBoms,'detail',id]`; `allSupplierCodes = ['production','supplier-codes']`, `supplierCodes(params) = [...allSupplierCodes,'list',params]`; `allProductHistory = ['production','product-history']`, `productHistory(object,id,views) = [...allProductHistory,object,id,views]` |
| `modules/production/config/product-crud.tsx` | **Giữ hai tab cũ nguyên chỗ**; chỉ đổi `tabs: [A, B]` thành `tabs: [A, B, ...PRODUCT_P4_P6_TABS]` và thêm một dòng nhập (diff hai dòng) |
| `modules/production/config/product-detail-tabs.tsx` (mới) | `PRODUCT_P4_P6_TABS`, rỗng ở phase này; phase 04, 02, 03 thêm tab của mình |

Luật làm mới sau ghi (khai trong hook, có bài kiểm): mọi mutation vòng đời định mức làm mới `allBoms` **và** `allProductHistory`; mọi mutation cặp mã
(kể cả duyệt ở màn duyệt) làm mới `allSupplierCodes` **và** `allProductHistory`. Tab và màn duyệt dùng chung gốc `allSupplierCodes` nên duyệt ở bên nào
bên kia cũng tải lại.

## 4. `formatDecimal`: luật

- Nhận `string | number | null | undefined`. `null`, `undefined`, chuỗi rỗng trả `null`; ô gọi hàm tự hiện `<span>—</span>` (bảng nuốt chuỗi trần
  `'—'`, xem `docs/ui/table.md`).
- Chuỗi số (dạng Decimal backend trả, ví dụ `"999999999999.999999"`, `"1.500000"`, `"-0.5"`): **xử lý bằng chuỗi**, không qua `Number`: bỏ số 0 đuôi
  phần lẻ, nhóm hàng nghìn bằng dấu chấm, dấu phẩy thập phân theo `vi-VN`. Không làm tròn, không cắt số lẻ.
- Số (`number`): đổi bằng `String(value)` rồi đi cùng đường chuỗi.
- Chuỗi không phải số: **trả nguyên chuỗi** (không bao giờ làm ô thành trống). Hàm chỉ được gọi cho ô biết chắc là số.
- Bước `curl` ở mục 6 kiểm Decimal về giao diện là chuỗi hay số thực; nếu backend trả số thực thì độ chính xác đã mất từ máy chủ, ghi rủi ro, không sửa
  backend trong đợt này.

## 5. Luồng dữ liệu

```
Trang chi tiết mã (CrudDetailPage, có product.id)
  └─ tab đang chọn mới mount (Radix hủy tab ẩn)
       └─ hook TanStack Query (enabled: can(...)) → api/*.ts → apiGet... → /api/... (phong bì đã bóc)
            └─ mutation xong → invalidateQueries(gốc production.* + allProductHistory) → bảng, lịch sử tự tải lại
```

Quyền ở giao diện chỉ để **ẩn tab, ẩn nút, tắt truy vấn**; mọi chỗ che dữ liệu đã làm ở backend (luật *lược ở backend* của P6), giao diện không tự che thêm.

## 6. Việc cần làm

- [ ] Nếu có lượt gộp mới từ `erp-v2`: chạy lại ba bước ở mục 1
- [ ] Tạo các tệp kiểu, api, hook, `decimal-format.ts` kèm `decimal-format.test.ts`
- [ ] Khai khóa truy vấn theo gốc chung; bài kiểm *làm mới gốc trúng cả danh sách và chi tiết*
- [ ] `product-detail-tabs.tsx` rỗng, `product-crud.tsx` thêm `...PRODUCT_P4_P6_TABS`; trang chạy y như cũ
- [ ] Gọi thử bằng `curl` trên local để biết Decimal về dạng chuỗi hay số (mục 4). Hình dạng `warnings`, kết quả bung, lỗi 400 của `/approve` đã chốt
  qua lượt rà (mục D của báo cáo rà), không cần dò lại

## 7. Xong khi

Typecheck, lint 0 lỗi; `npx vitest run src/modules/production` xanh; trang chi tiết mã chạy y như trước (hai tab cũ còn đúng chỗ, tab Tồn kho vẫn ẩn
với người thiếu `stock.read`).

## 8. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Xung đột ở `product-crud.tsx` khi `feature-product` gộp `erp-v2` (Kho cũng thêm tab) | Trung bình × Trung bình | Diff hai dòng (quyết 12); lúc gộp soát đủ tab của cả hai bên, không nhân đôi |
| Khóa truy vấn khác gốc làm mới hụt chi tiết hay lịch sử | Trung bình × Trung bình | Một gốc cho mỗi nhóm, bài kiểm làm mới |
| Decimal về dạng số thực, mất độ chính xác trước khi tới giao diện | Thấp × Trung bình | Bước `curl` mục 6; ghi vào rủi ro của P9 nếu gặp |

## 9. Quay lui

Bỏ `...PRODUCT_P4_P6_TABS` và dòng nhập ở `product-crud.tsx`, xóa tệp mới. Không đụng backend, không migration.
