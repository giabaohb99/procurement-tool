# Phase 01. Nền chung

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 0,5 ngày. Phase sau đều dựa vào phase này.

## 1. Điều kiện bắt đầu (chặn)

Lúc viết kế hoạch, cây `feature-product` đang gộp dở `origin/erp-v2`, bốn tệp xung đột: `backend/app/core/file_registry.py`,
`frontend-v2/src/shared/constants/statuses.ts`, `frontend-v2/src/shared/crud/types.ts`, `frontend-v2/src/shared/crud/crud-detail-page.tsx`. Không gõ mã
khi lượt gộp chưa xong. Sau khi gộp xong, soát ba điểm:

1. `statuses.ts` là tệp sinh: chạy lại `backend/scripts/gen_status_ts.py` rồi kiểm còn đủ `BOM_STATUS`, `BOM_LINE_ROLE`, `BOM_QTY_BASIS`,
   `BOM_SUPPLIER`, `BOM_PURPOSE`, `SUPPLIER_CODE_STATUS`, `STOCK_CONDITION` cùng các khối `*_CODE`. Không sửa tay.
2. `CrudTab` còn `permission` (duoc-CR-813) và `showWhen(row, can)` (từ `erp-v2`). Tab Mã nhà cung cấp cần `showWhen` (quyết 13 ở plan.md).
3. `permission-types.ts` có `bom`; `bom`, `product.approve`, `supplier.read` khớp backend (`test/backend/test_dong_bo_giao_dien_v2.py`).

## 2. Tệp tạo mới (mọi tệp dưới `frontend-v2/src/modules/production/`)

| Tệp | Nội dung |
|---|---|
| `types/bom.ts` | `BomSummary` (dòng danh sách), `BomDetail` (thêm `lines`, `warnings`), `BomLine`, `BomWarning {code, message, line_no?}`, `BomExplodeResult {lines, warnings}`. Trường số (`qty`, `carton_qty`, `density`, `loss_pct`) khai `string \| number \| null` vì Decimal trả chuỗi |
| `types/product-supplier-code.ts` | `ProductSupplierCode`, `ProductSupplierCodeInput` (thêm), `ProductSupplierCodePatch` (sửa: chỉ năm trường được sửa), `SupplierCodeApproveResult` |
| `types/product-history.ts` | `ProductHistoryPage {items, next_before_id, truncated}`, `ProductHistoryEntry`, `ProductHistoryChange` (có `is_masked`, `mask_reason: 'no_permission' \| 'not_stored' \| null`) |
| `api/bom-api.ts` | `listBoms(params)`, `getBom(id)`, `activateBom`, `setDefaultBom`, `retireBom(id, note)`, `explodeBom(id, {qty, levels?})`, `exportBom(id, {levels, qty?})` (qua `downloadFile`) |
| `api/product-supplier-code-api.ts` | `listSupplierCodes(params)`, `createSupplierCode`, `updateSupplierCode`, `deleteSupplierCode`, `setDefaultSupplierCode`, `stopSupplierCode(id, note?)`, `reopenSupplierCode`, `approveSupplierCodes(ids)` |
| `api/product-history-api.ts` | `getProductHistory({object, id, before_id?, limit, views})` |
| `hooks/use-boms.ts` | `useProductBoms(productId)`, `useBom(bomId)` (`staleTime` 5 phút, `refetchOnWindowFocus: false`), `useBomLifecycle()` trả ba mutation; xong thì `invalidateQueries` khóa `production.boms` |
| `hooks/use-bom-explode.ts` | `useMutation` gọi `explodeBom` (không `useQuery`: đường có ghi nhật ký, bẫy *gọi API tốn lúc mở màn*) |
| `hooks/use-product-supplier-codes.ts` | `useProductSupplierCodes(params)` cùng bảy mutation; xong thì làm mới khóa `production.supplierCodes` (cả danh sách theo mã và màn duyệt) |
| `hooks/use-product-history.ts` | `useInfiniteQuery` theo `before_id`, khóa gồm `object`, `id`, `views` |
| `utils/decimal-format.ts` | `formatDecimal(value, maxFractionDigits = 6)`: rỗng, `null`, chuỗi không phải số trả `''`; giữ đủ số lẻ, bỏ số 0 đuôi; `factorSentence(theirUnit, factor, stockUnit)` trả *1 thùng = 24 chai* |

Mỗi tệp dưới 200 dòng; gọi API chỉ qua `apiGet / apiPost / apiPatch / apiPut / apiDelete` và `downloadFile` của `@/core/api`.

## 3. Tệp sửa

| Tệp | Sửa |
|---|---|
| `shared/constants/query-keys.ts` | Khối `production`: `boms(params)`, `bom(id)`, `supplierCodes(params)`, `allSupplierCodes`, `productHistory(object, id, views)` |
| `modules/production/config/product-crud.tsx` | Bỏ mảng `tabs`, nhập `PRODUCT_DETAIL_TABS` từ tệp mới |
| `modules/production/config/product-detail-tabs.tsx` (mới) | Hai tab có sẵn (*Lịch sử mua hàng*, *Tồn kho*) chép nguyên; phase 02 đến 04 thêm tab của mình |

## 4. Luồng dữ liệu

```
Trang chi tiết mã (CrudDetailPage, có product.id)
  └─ tab đang chọn mới mount (Radix hủy tab ẩn)
       └─ hook TanStack Query → api/*.ts → apiGet... → /api/... (phong bì đã bóc)
            └─ mutation xong → invalidateQueries(khóa production.*) → bảng tự tải lại
```

Quyền đọc ở giao diện chỉ để **ẩn tab, ẩn nút**; mọi chỗ che dữ liệu đã làm ở backend (luật *lược ở backend* của P6), giao diện không tự che thêm.

## 5. Việc cần làm

- [ ] Soát ba điểm ở mục 1 sau khi lượt gộp xong
- [ ] Tạo các tệp kiểu, api, hook, `decimal-format.ts` kèm `decimal-format.test.ts`
- [ ] Khai khóa truy vấn ở `query-keys.ts`
- [ ] Tách `product-detail-tabs.tsx`, `product-crud.tsx` chạy y như cũ
- [ ] Gọi thử từng đường bằng `curl` trên local để chốt hình dạng thật của `warnings` (có `line_no` hay không) và thân lỗi 400 của `/approve` (danh sách dòng xung đột nằm ở `error.details` hay trong câu)

## 6. Xong khi

Typecheck, lint 0 lỗi; `npx vitest run src/modules/production` xanh; trang chi tiết mã chạy y như trước (hai tab cũ còn, tab Tồn kho vẫn ẩn với người
thiếu `stock.read`).

## 7. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Lượt gộp làm mất bộ mã trong `statuses.ts` hoặc `permission` / `showWhen` của `CrudTab` | Trung bình × Cao | Mục 1; chạy lại `gen_status_ts.py`, chạy `crud-detail-tab-permission.test.tsx` |
| Kiểu viết theo `api.md` lệch thân trả thật | Trung bình × Thấp | Bước `curl` ở mục 5; trường chưa chắc khai tùy chọn |

## 8. Quay lui

Phase này chỉ thêm tệp và tách cấu hình; quay lui bằng cách trả `tabs` về `product-crud.tsx` và xóa tệp mới. Không đụng backend, không migration.
