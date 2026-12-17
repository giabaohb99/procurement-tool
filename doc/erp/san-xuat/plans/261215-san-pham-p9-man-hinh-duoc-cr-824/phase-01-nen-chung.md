# Phase 01. Đợt 1a: nền chung, việc backend chặn, khung trang bản

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Xong** (đợt 1a, rà mã độc lập đã sửa; chờ ca nghiệm thu tay 06-P1, P2, T1, T2) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 2,5 ngày giao diện + 1,5 ngày backend. Làm trước mọi phase khác. Giao được cho **hai agent**: backend (mục 6) và giao diện
(mục 1 đến 5, 7); khung trang bản (mục 7) cần BE-10 chỉ để hiện tên, thiếu thì hiện id.

## 1. Trước khi gõ mã

1. `git fetch origin erp-v2 && git merge origin/erp-v2` vào `feature-product`; `statuses.ts` xung đột thì chạy lại `backend/scripts/gen_status_ts.py`.
2. Soát trường thật bằng `git grep` (luật bước 1 của skill `them-man-v2`): `serialize_bom_detail`, `serialize_name_detail`, `list_expiring`, `matrix_service`.
   Trường mới khai **tùy chọn** (`field?:`).
3. Đo nền: `npm run typecheck`, `npm run lint` cả cây, `npx vitest run src/modules/production src/shared/crud` xanh trước khi sửa.

## 2. Kiểu và gọi API

| Tệp | Thêm |
|---|---|
| `types/product.ts` | `item_role`, `item_role_label`, `legal_name_id`, `brand_id`, `stock_unit_id`, `legal_status`, `legal_status_label` (máy chủ đã trả, kiểu chưa khai) |
| `types/bom.ts` | Payload ghi đầu phiếu; `BomLinePayload` đúng **14 khóa** của `BomLineItem` (`id, line_no, line_role, component_id, component_text, component_bom_id, qty, qty_basis, unit_id, density, loss_pct, supplied_by, same_as_product_id, note`), số dạng chuỗi hoặc `null`; trường tùy chọn của BE-2, BE-10 (`updated_by_name?`, `lines_signature?`, `same_as_product_code?`, `component_bom_code?`); `BomWhereUsedItem`, `BomPrintSheet` |
| `api/bom-api.ts` | `createBom`, `updateBom`, `saveBomLines(id, items, expectedSignature?)`, `reviseBom` (qua `httpClient` để đọc `message` 201 / 200), `deleteBom`, `getBomPrint`, `listWhereUsed` |
| `types/legal.ts` (mới) | Tên, hồ sơ, bên, phạm vi, giấy (kèm `state`, `state_label`), payload ghi, `LegalCheckResult`, trường tên của BE-9 (tùy chọn) |
| `api/legal-api.ts` (mới) | 16 đường pháp lý của [api.md](../../tai-lieu-ky-thuat/api.md) và **hàm riêng** `listLegalDocumentsExpiring(params)` đủ tham số (`within_days`, `state[]`, `doc_type`, `only_in_business`, `page`, `size`). Không sửa `processor-api.ts` của anh Bảo (chấp nhận hai hàm gọi cùng đường; kiểu dòng dùng lại `LegalExpiringItem` bằng `import`) |
| `api/allowed-processor-api.ts` (mới) | `listAllowedProcessors`, `listProcessorOptions` |

## 3. Khóa truy vấn và đường dẫn

- `query-keys.ts` khối `production`: **dùng lại** `allBoms`, `boms(params)`, `bom(id)`; thêm dưới gốc `allBoms`: `bomWhereUsed(params)`
  (`['production','boms','where-used',…]`). Thêm gốc `allLegal` (`['production','legal']`) và dưới nó `legalNames(params)`, `legalName(id)`,
  `legalExpiring(params)`, `legalCheck(productId)`; `allowedProcessors(params)`, `processorOptions(q)`. Không thêm khóa trùng.
- `app-routes.ts` khối `production`: `boms`, `bomDetail(id)`, `bomCompare` (đường, tham số `a`, `b` ghép ở nơi dùng), `legalNames`, `legalNameDetail(id)`,
  `allowedProcessors`, `supplierCodes`, `printBom(id)`. **Không** đặt chuỗi truy vấn trong hằng (`?view=expiring` ghép ở nơi dùng).
- `routes.tsx`: mục *Tổng quan* thêm `bom`, `legal_name` vào `entities`; mục ẩn `path: appRoutes.production.boms`, `entity: 'bom'`, `hidden: true` (gác
  `/production/boms/:id` từ 1a; phase 04 đổi thành mục hiện). Bảng route ↔ mục ↔ quyền ở mục 8 của [plan.md](plan.md).

## 4. `fixedListParams` cho khung CRUD (B1)

```ts
/** Tham số luôn gửi kèm danh sách (duoc-CR-824). Chỉ dùng khóa TRẦN (không `__toán tử`): khóa toán tử bị nối OR khi bộ lọc nâng cao chọn *hoặc*. */
fixedListParams?: Record<string, string>
```

- `crud-list-page.tsx` dựng `params` (khoảng dòng 152): `{ page, page_size, ...config.fixedListParams, ...queryParams }`; lọc nhanh gộp sau (dòng 168 đến 173) nên
  cùng khóa thì **giá trị người dùng thay** giá trị cố định. Không gửi là hành vi cũ của hơn 20 danh mục; `params` chỉ dùng cho lượt gọi danh sách.
- `product-crud.tsx`: `fixedListParams: { item_role: ALL_ITEM_ROLES }` (`'0,1,2,3,4,5'`, hằng ở `utils/item-roles.ts`, ô chọn thành phần dùng chung). Khóa trần đi qua
  `apply_product_list_filters` (luôn AND, 422 nếu sai kiểu) và vẫn bỏ mặc định Thu mua.
- Bài kiểm `shared/crud/crud-list-fixed-params.test.tsx`: có khai thì tham số có trong lượt gọi; lọc nhanh cùng khóa thì giá trị người dùng thay; bỏ trống thì lượt gọi y như cũ.
  Bài ở `product-crud.test.ts`: tham số cố định là khóa trần (không chứa `__`). Ca tay 06-P2: bộ lọc nâng cao chọn *hoặc* + một điều kiện vẫn ra tập nhỏ hơn 13.435.

## 5. Danh sách mã, ô số dạng chuỗi

**Danh sách mã** (`config/product-crud.tsx`): lọc nhanh *Loại mã* khóa `item_role` từ `ITEM_ROLE` sinh tự động (chọn *Tất cả* là xóa tham số, rơi về giá trị cố
định); cột *Loại mã* (`item_role_label`, xếp theo `item_role`, máy chủ nhận); tiêu đề *Mã VTBB/NL*, *Tên VTBB/NL* đổi *Mã hàng*, *Tên hàng* (sửa chuỗi trong
`product-crud.test.ts` cùng commit); ô chữ *Tên pháp lý* `showWhen: (v) => !v.legal_name_id` kèm gợi ý *đổi ở tab Pháp lý*.

**Ô số dạng chuỗi (B2)** `components/decimal-text-input.tsx` + `utils/decimal-text.ts`:

| Hàm / ô | Hành vi |
|---|---|
| `normalizeDecimal(value: number \| string \| null, places)` | Số JSON hoặc chuỗi thành chuỗi chuẩn (dấu chấm, bỏ số 0 thừa, tối đa `places` số lẻ, không bao giờ dạng `1e-7`); `null` giữ `null`. Gọi **một lần** lúc khởi state từ máy chủ |
| `parseDecimalInput(text, places)` | Nhận `,` và `.`; trống trả `null`; `0` trả `'0'` (khác trống); quá số lẻ hoặc ký tự lạ trả lỗi hiện dưới ô |
| `DecimalTextInput` | `<Input inputMode="decimal">` giữ chuỗi gõ; `value: string \| null`, `onChange(string \| null)`; `maxDecimals` 6 (lượng), 4 (tỷ trọng, lượng gốc), 2 (hao hụt); Enter không làm gì; hiển thị dấu phẩy thập phân |
| `decimalEquals(a, b)` | So hai chuỗi chuẩn hóa (dùng để biết *có đổi*, không dùng cờ) |

Giới hạn ghi rõ: máy chủ gửi `Decimal` thành số JSON; giá trị trên 15 chữ số có nghĩa đã bị làm tròn ở đường đọc. Bài kiểm: `0.1`, `1.0`, `0.000001` chuẩn hóa ổn định;
`1e-07` với 6 số lẻ ra `'0'` kèm cảnh báo (không im lặng); trống là `null`; `0` là `'0'`; `1,5` là `'1.5'`.

## 6. Việc backend trong CR-824 (chỉ thêm, không đổi, không bỏ)

| # | Thay đổi | Tệp | Bài kiểm hợp đồng |
|---|---|---|---|
| BE-2 | (a) `bom_out` thêm `updated_by` (id) và `updated_by_name` (một truy vấn); `serialize_bom_detail` thêm `lines_signature` = 16 ký tự đầu SHA-256 của JSON chuẩn các dòng xếp theo `(line_no, id)`, mỗi dòng `[id, 13 giá trị của VALUE_FIELDS]`, số `Decimal` viết bằng `format(d.normalize(), 'f')`, trống là `null`. (b) `BomLinesSave` thêm `expected_signature: str \| None = None` (tối đa 64 ký tự). (c) `save_lines`: sau `lock_rows` (đã khóa), có `expected_signature` mà lệch chữ ký tính từ `existing` thì 409 *"Nháp này vừa được <tên người sửa cuối> sửa lúc <HH:MM dd/MM>, hãy mở lại bản mới rồi sửa tiếp"* (câu khác `BUSY_MESSAGE`); không gửi thì như cũ. (d) Có thay đổi thì đặt `bom.updated_at = func.now()` tường minh | `bom/serializer.py`, `bom/schema_line.py`, `bom/line_service.py`, docstring `bom/controller.py` | `test/backend/test_san_pham_p9_khoa_lac_quan_cr824.py`: chữ ký ổn định giữa hai lần đọc; đổi một dòng thì đổi chữ ký; gửi chữ ký cũ 409 kèm tên; không gửi chữ ký thì hành vi cũ; lượng `1` và `1.000000` cùng chữ ký; khóa cũ của chi tiết còn đủ và đúng kiểu |
| BE-9 | `scope_out` thêm `brand_name`, `company_name`, `supplier_name`, `product_code`, `product_name`; `party_out` thêm `company_name`, `supplier_name`; `document_out` thêm `supplier_name`. Bốn truy vấn gom theo id trong `serialize_name_detail` và `serialize_record_detail` (số truy vấn cố định, khuôn `serialize_lines` của bom); thiếu thì chuỗi rỗng | `legal_name/serializer.py` | `test/backend/test_san_pham_p9_ten_phap_ly_api_cr824.py`: đủ tên; số truy vấn không tăng theo số dòng; khóa cũ còn đủ; bài `test_san_pham_p3_khoa_hop_dong_expiring_cr819.py` vẫn xanh (đường `expiring` không đổi) |
| BE-10 | `line_out` thêm `same_as_product_code`, `same_as_product_name`, `component_bom_code` (hai truy vấn gom trong `serialize_lines`) | `bom/serializer.py` | Gộp vào bài BE-2: có tên khi có id, rỗng khi không; số truy vấn cố định |

Sau cả ba: chạy bài P4 hiện có (`test_san_pham_p4_*_cr814.py`), bài CR-816, CR-818 của định mức; ruff; dựng lại `api.md` bằng `dung_bang_api.py`, ghi thêm ở mục ghi tay
*chữ ký dòng* và câu 409 mới. Không migration, không route mới (bài đếm 15 đường P4 giữ).

## 7. Khung trang bản (chế độ xem)

- `pages/bom-detail-page.tsx` + route `/production/boms/:id` (mục ẩn mục 3): đầu trang (mã bản, bản số, trạng thái, *thay cho* link, *Sửa lần cuối: <người>, lúc*),
  thân dùng lại phần thân của `BomDetailPanel` (đầu phiếu, cảnh báo, dòng, bung lượng, lịch sử của bản). Gắn `useFormulaViewTiming(bom.id,
  hasFormulaLines(serverLines))` với **dòng của máy chủ**.
- Tab Định mức (CR-817): link *Mở trang bản* ở bảng bản.
- **Mốc duyệt (quyết 16):** dựng một bản thử 20 dòng trên local, chụp 1440 và 390 (giả lập thiết bị), gửi anh Được; chờ gật mới sang 1b.

## 8. Tệp

| Sửa | Tạo |
|---|---|
| `shared/crud/types.ts`, `shared/crud/crud-list-page.tsx`, `shared/constants/query-keys.ts`, `shared/constants/app-routes.ts`, `modules/production/types/product.ts`, `types/bom.ts`, `api/bom-api.ts`, `config/product-crud.tsx` (+ test), `components/bom-version-table.tsx`, `routes.tsx` (+ `routes.test.ts`); backend mục 6 | `types/legal.ts`, `api/legal-api.ts`, `api/allowed-processor-api.ts`, `utils/item-roles.ts`, `utils/decimal-text.ts` (+ test), `components/decimal-text-input.tsx` (+ test), `pages/bom-detail-page.tsx`, `shared/crud/crud-list-fixed-params.test.tsx`; hai tệp bài kiểm backend |

## 9. Việc làm

- [ ] Gộp `erp-v2`, đo nền
- [x] Backend BE-2, BE-9, BE-10 + bài kiểm hợp đồng + `api.md`
- [~] Kiểu bom, `saveLines`, đường `boms` đã làm (15/12); kiểu và API pháp lý, `allowed-processor-api`, khóa `allLegal`, `createBom`... để đợt dùng tới (1b, 1c)
- [ ] (gốc) Kiểu, API, khóa, đường dẫn, mục ẩn, *Tổng quan* thêm khóa
- [x] `fixedListParams` khóa trần + bài kiểm; danh sách mã đủ loại
- [x] `DecimalTextInput` + `decimal-text.ts` + bài kiểm
- [x] Khung trang bản chế độ xem; `routes.test.ts`: gõ thẳng `/production/boms/1` không có `bom.read` bị chặn
- [~] Ba cổng đã chạy (15/12); **mốc duyệt ảnh** chờ anh Được; ảnh ở `$CLAUDE_JOB_DIR/tmp/cr824-1a-*.png`
- [ ] (gốc) Ba cổng (thêm `src/app/router`, `src/shared/constants`, `src/shared/notifications` vì có route mới); **mốc duyệt ảnh**

## 10. Xong khi

Danh sách mã hiện 13.435 mã khi không lọc, lọc *Thành phẩm* ra 5.390, bộ lọc nâng cao *hoặc* không bung ra cả bảng; một thành phẩm mở được tab Định mức và trang bản;
bài hợp đồng BE-2, BE-9, BE-10 xanh; anh Được gật ảnh mốc duyệt.

## 11. Rủi ro

| Rủi ro | Giảm |
|---|---|
| Sửa `crud-list-page.tsx` dùng chung | Một phần tử trải; bài cũ `shared/crud` chạy hết |
| Chữ ký dòng tính lệch giữa hai lần đọc (thứ tự, số) | Xếp `(line_no, id)`, `Decimal.normalize`, bài *đọc hai lần cùng chữ ký* |
| Thêm trường làm chậm chi tiết bản | Thêm hai truy vấn gom cố định; đo lại bằng bài đếm truy vấn có sẵn của P4 |

## 11b. Quyết định nghiệp vụ ghi nhận (rà mã đợt 1a, N6)

Màn *Sản phẩm và Vật tư* hiện đủ sáu loại mã (kể cả thành phẩm, bán thành phẩm, phí dịch vụ) cho **mọi người có `product.read`**; dữ liệu công thức vẫn
gác bằng `bom.read`. Xuất Excel danh mục vẫn ghim loại 0, 1, 2 đến đợt 3 (BE-7). Chờ anh Được xác nhận câu này khi duyệt ảnh mốc.
Đợt 1b nhớ: nút *Lưu* dòng gọi `canSaveBomLines`, lưu qua `useSaveBomLines` (kèm chữ ký, ghi lại chi tiết sau lưu), lỗi 409 chữ ký đi qua `getStaleDraftMessage` + `askReopenAfterStaleDraft`.

## 12. Bảo mật

Không mở thêm dữ liệu: `updated_by_name` là người sửa (ai có `bom.read` đã thấy trong lịch sử); tên ở BE-9 nằm sau `legal_name.read`; chữ ký là băm, không lộ giá trị.
