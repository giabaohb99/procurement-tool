# Rà độc lập kế hoạch duoc-CR-817 (cổng 2)

Phạm vi: plan.md + phase 01..05, đối chiếu mã thật `backend/app/modules/{bom,product_supplier_code,product_history}`, `core/change_log_read_policy.py`, `frontend-v2/src/{shared/crud,shared/data-table,core/api,app/router}`. Chưa có mã nên không chạy bài kiểm.

## A. Chặn (sửa kế hoạch trước khi viết mã)

Không có lỗi chặn kiểu thiết kế sai. Hai chỗ dưới đây nếu giữ nguyên thì mã viết ra sẽ sai ngay, xếp "nên sửa trước khi mở phase" (B1, B2).

## B. Nên sửa (có vị trí, cách sửa)

**B1. Bảng thao tác vòng đời thiếu ca Chờ duyệt.** phase-02 mục 3.5: "Chờ duyệt, Hết hiệu lực: không nút". Thật: `lifecycle_service.activate_bom` nhận **Nháp HOẶC Chờ duyệt** (`status in (DRAFT, PENDING)`). Sửa: `getBomActions` trả *Lên hiệu lực* cho cả trạng thái 1 và 2; bài kiểm `bom-actions.test.ts` đổi ca "chờ duyệt = không nút" thành "có Lên hiệu lực". Thêm vào hộp xác nhận: bản có `replaces_bom_id` thì nói rõ "bản cũ sẽ hết hiệu lực và nhận cờ mặc định" (backend làm vậy ở activate).

**B2. Kiểu và bảng kết quả bung lượng lệch API thật** (phase-01 mục 2 `BomExplodeResult`, phase-02 mục 3.6).
- `result.warnings[]` là `{code, message, product_code}` (không có `line_no`); mỗi **dòng** bung có `warnings: string[]` là mã trần, không có câu. Plan khai chung `BomWarning {code,message,line_no?}` cho cả hai: sai. Sửa: kiểu riêng `BomExplodeWarning`; bảng mã→câu tiếng Việt cho cảnh báo mức dòng, hoặc chỉ hiện số cảnh báo trên dòng và liệt kê câu ở khối `warnings` chung.
- Dòng bung **không có tên thành phần**, chỉ `component_code`, `component_text`, `parent_product_code`, `line_roles: number[]`, `supplied_by`, `effective_supplied_by`, `unit_name`, `child_bom_id`, `is_stock_item`, `level`. Cột "Tên" ở bản phác (phase-02 mục 2 và 3.6) không có nguồn. Sửa: bỏ cột Tên (hiện mã, dòng không mã hiện `component_text` nghiêng), cột Vai dùng `BOM_LINE_ROLE` (nhiều vai thì nối), cột Bên lo dùng `BOM_SUPPLIER` (không có `*_label` trong đường này, khác chi tiết bản). Dòng bung không có `id`: khai `getRowId` tổng hợp và `idColumn={false}` (bẫy cột ID tự thêm).

**B3. `formatDecimal` dùng `Number` sẽ mất độ chính xác.** phase-01 mục 2 + ca kiểm `999999999999.999999` ở phase-05: 18 chữ số có nghĩa vượt double, ca đó sẽ đỏ hoặc (tệ hơn) bị sửa bài cho xanh. Sửa: cắt số 0 đuôi và nhóm hàng nghìn bằng xử lý chuỗi (hoặc `Intl.NumberFormat.format(string)` nếu chạy được trên Node/jsdom của dự án, kiểm trước), không qua `Number`. Cũng ghi rõ: `formatDecimal` **chỉ** gọi cho ô biết là số.

**B4. `describeHistoryChange` làm trống ô chữ.** phase-04 mục 3: "Số hiện bằng `formatDecimal`", mà phase-01 nói chuỗi không phải số trả `''`. `before_value/after_value` là chuỗi thô của mọi cột (mã `NH-001`, tên): áp bừa thì ô chữ thành trống, chính lỗi "ô che hiện trống" mà phase 04 muốn tránh. Sửa: bảng `history-field-labels.ts` khai thêm kiểu ô (số/chữ/ngày/tham chiếu), chỉ ô khai số mới `formatDecimal`; còn lại hiện nguyên.

**B5. Bản chụp bị che nằm TRONG `snapshot_json`, plan chưa xử lý.** `change_log_read_policy.mask_change_row`: dòng thêm/xóa (op 1, 3) thiếu quyền thì các khóa gác trong `snapshot_json` đổi thành chuỗi `"***"` (kèm `is_masked`, `mask_reason=no_permission`); người có quyền mà dòng cũ ghi lúc còn che thì `mask_reason=not_stored` cũng với `"***"` rải trong snapshot. Phase 04 mục 3 chỉ nói "vài cặp ô: giá trị đầu của bản chụp" → sẽ hiện nguyên `***`. Sửa: khi dựng chữ từ snapshot, giá trị `=== '***'` thay bằng câu theo `mask_reason` (cùng bảng ba câu); thêm ca kiểm `snapshot có ***`. Cũng xử lý `before_value/after_value` là `null` do che ở op 2 (đã có).

**B6. Hộp lỗi xung đột khi duyệt: lỗi 400 chỉ là MỘT chuỗi, không có `details`.** `approve_service._fail`: `HTTPException(400, "; ".join(errors[:20]) [+ " (và N lỗi nữa)"])`, mỗi câu dạng `Cặp id 7 đã ngưng dùng, ...`, `Không có cặp mã id N`, `CLASH...`. Plan phase-03 mục 3.6 + phase-01 mục 5 đang để ngỏ ("chốt bằng curl"): đã chốt rồi, không cần `curl`. Sửa: tách chuỗi theo `; `, bắt `id (\d+)` để ánh xạ lại hàng đã tick (hiện mã bên họ + nhà cung cấp thay vì id trần); phần không bắt được thì hiện nguyên câu. Tối đa 20 dòng, dòng cuối "và N lỗi nữa" phải hiện. Ca kiểm: chuỗi không có id, chuỗi có "(và 3 lỗi nữa)".

**B7. Màn Duyệt: cổng nav và cổng API lệch nhau.** phase-03 mục 4: mục menu `entity:'product', action:'approve'` (đúng cơ chế `canAccessRoute`, longest-prefix, không fail-open). Nhưng đường danh sách gác `bom.read` HOẶC `supplier.read` (`require_any`), phạm vi theo `pick_read_entity`; còn `/approve` tính phạm vi theo `product.approve`. Hai hệ quả: (a) người có `product.approve` mà thiếu cả hai khóa đọc vào được trang rồi ăn 403 danh sách; (b) nếu phạm vi `approve` hẹp hơn phạm vi đọc, một lô tick trên trang sẽ ăn `Không có cặp mã id N` và hỏng CẢ LÔ. Sửa: trang tự kiểm `can('bom','read')||can('supplier','read')` rồi hiện câu "Không đủ quyền xem" thay vì lỗi trần; ghi một dòng rủi ro (b) và ca kiểm "400 ngoài phạm vi giữ tick, không báo như lỗi hệ thống". Seed hiện cấp `supplier.read` cho nhóm quản lý nên (a) hiếm, nhưng là cấu hình ai cũng chỉnh được ở màn Phân quyền.

**B8. Khóa truy vấn: bẫy tiền tố.** phase-01 mục 3: `boms(params)`, `bom(id)`, `supplierCodes(params)`, `allSupplierCodes`; hook "invalidate khóa `production.boms`". Nếu `bom(id)` là `['production','bom',id]` còn danh sách là `['production','boms',…]` thì làm mới `boms` không chạm chi tiết (tiền tố khác chuỗi, và `{}` không khớp khóa con kiểu chuỗi). Sửa: mọi khóa dưới một gốc chung `['production','boms', 'list'|'detail', …]` kèm `allBoms = ['production','boms']`; sau mọi mutation vòng đời và duyệt cặp, `invalidate` thêm khóa `productHistory` của đúng mã/bản (tab Lịch sử đang cache sẽ lỗi thời). Màn Duyệt và tab dùng chung `allSupplierCodes`: đã đúng ý, ghi rõ trong bài kiểm.

**B9. `downloadFile` sai chữ ký.** phase-02 mục 3.7 và phase-01 mục 2: thật là `downloadFile(url, filename, params?)`, tên 2 bắt buộc; nên truyền `params: {levels, qty}` thay vì ghép query vào url. Tên tệp thật do backend đặt (`dinh-muc-<mã bản>`, header thắng tên dự phòng); ca D8 mong `dinh-muc-<mã>-<ngày>.xlsx` là suy đoán: sửa ca thành "tên bắt đầu `dinh-muc-<mã bản>`, đuôi .xlsx". Nút Xuất gác `bom.export` VÀ `bom.read` (backend đòi cả hai): có `getBomActions`/điều kiện hiển thị cho đúng cả hai.

**B10. Điểm chặn "lượt gộp đang dở" đã hết hạn.** plan.md đầu + phase-01 mục 1 viết như gộp còn dở. Hiện HEAD `6e6a165f9` đã gộp xong: không còn `MERGE_HEAD`, không dấu `<<<<<<<` ở `statuses.ts`, `crud/types.ts`, `crud-detail-page.tsx`; `statuses.ts` đã đủ `BOM_STATUS/LINE_ROLE/QTY_BASIS/SUPPLIER/PURPOSE`, `SUPPLIER_CODE_STATUS`, `STOCK_CONDITION`; `CrudTab` có cả `permission` và `showWhen(row, can)`; `permission-types.ts` có `bom`. Sửa chữ: đổi mục 1 thành "đã soát ngày …, đạt", giữ lại đúng ba bước kiểm lại nếu còn merge tiếp từ `erp-v2`. Quyết 13 (mở rộng `permission` thành mảng) khỏi cần.

**B11. Rủi ro đụng code người khác (product-crud, Kho).** Phase 01 mục 3 chuyển nguyên mảng `tabs` ra tệp mới và chép hai tab cũ. `product-crud.tsx` bị sửa bởi cả hai bên (duoc-CR-813 và bao-CR-810 của Kho, trên `erp-v2`); `feature-product` lại chưa lên `erp-v2` và sẽ gộp sau: xóa cả mảng ở đây là cách dễ xung đột nhất và dễ nhân đôi/mất tab khi Kho thêm tab. Sửa nhỏ nhất: **giữ hai tab cũ nguyên chỗ**, chỉ đổi `tabs: [A, B]` thành `tabs: [A, B, ...PRODUCT_P4_P6_TABS]` (nhập từ `config/product-detail-tabs.tsx` chỉ chứa ba-bốn tab mới). Diff còn 2 dòng, vẫn dưới trần 200 cho tệp mới, và ghi việc gộp xung đột vào mục rủi ro phase 01.

## C. Gợi ý

- **C1. Quyết 2 (tự tải chi tiết bản mặc định):** chấp nhận được, nhưng mỗi lần mở tab/chọn bản là một GET có ghi nhật ký `formula_view` (chống lặp 10 phút/(người, bản)); sau mỗi mutation `invalidate` còn kéo lại. Đúng ý "chỉ ghi khi người dùng chủ động" cho **bung lượng** (mutation, đã đúng). Với chi tiết, ca kiểm nên khẳng định: mở tab gọi đúng 1 lần `GET /api/boms/{id}`, `refetchOnWindowFocus:false`, không gọi `explode`/`export`/`print`. Danh sách bản (`GET /api/boms`) không ghi nhật ký (đã xác nhận trong mã) nên có thể hiện danh sách trước, chi tiết chỉ tải khi người dùng nhấn chọn nếu anh Được muốn triệt để (câu chờ chốt 4).
- **C2. Ngưng dùng / sửa cặp:** backend khi đổi `supplier_unit_id` mà không gửi `conversion_factor` sẽ TỰ TÍNH LẠI hệ số (`update_pair`). Câu "1 A = n B" dưới ô phải cập nhật theo kết quả trả về, và hộp sửa nên báo "hệ số sẽ tự tính lại" khi đổi đơn vị mà không đụng ô hệ số. Gửi PATCH chỉ trường đổi: đúng; tuyệt đối không gửi `product_id/supplier_id/stock_condition` (schema `extra=forbid` + `EDIT_FIELDS` trả 400). Hệ số trống lúc thêm: **bỏ khóa khỏi thân**, không gửi `null`.
- **C3. `ReasonConfirmDialog` ngưng:** phase-03 mục 3.5 đúng (tối đa 200). Với *Hết hiệu lực*: backend ghép `"Hết hiệu lực: <lý do>. <ghi chú cũ>"` rồi cắt 500, tức ghi chú cũ có thể bị cắt mất âm thầm; đặt `maxLength` lý do thấp hơn 500 (vd 200) và nói trong hộp.
- **C4. Bảng:** `DataTable` mặc định thêm cột ID (CR-578) và phân trang; bảng dòng định mức nạp đủ nên khai `idColumn={false}`, bật phân trang lớn hoặc tắt, và `storageKey` đã có. Khổ 390 `mobileCard` đã có trong plan: thêm vào ca D9/M12 kiểm bằng giả lập thiết bị (đã ghi), không kéo cửa sổ.
- **C5. Tham số `?bom=`:** `useUrlParamState('bom')` giữ lại khi người dùng đổi sang tab khác (chỉ `tab` đổi). Cuộn lại tab Định mức sẽ nhảy về bản cũ: chấp nhận được, nhưng ca `?bom=` trỏ bản không thuộc mã (đã có) nên kiểm cả khi `bom` đúng id nhưng thuộc mã khác (API trả bản không thuộc `product_id` đang xem).
- **C6. `routes.test.ts` của `production` chưa tồn tại** (không có tệp), phase-03 mục 6 viết "thêm ca" — phải tạo mới theo khuôn `modules/inventory/routes.test.ts`; tính vào ước lượng.
- **C7. Chuỗi `'—'`** trong ô trống đúng luật bảng; thêm vào danh sách bẫy bài kiểm `describeHistoryChange` (trống không phải ô che).
- **C8. Gác theo quyền ở hook:** truyền `enabled: can(...)` vào hook như `ProductStockTab`, không chỉ dựa vào tab ẩn (component tái dùng ở P9 sẽ gọi API mà ăn 403).

## D. Đối chiếu API thật (đã xác nhận)

| Điểm | Kết quả |
|---|---|
| `GET /api/boms` | `{total, items}`, `page_size` ≤ 5000 (200 ổn), khóa xếp `version_no` có; mục có `status_label`, `purpose_label`, `line_count`, `unnamed_line_count`, `processor_name`, `base_unit_name`. Gác `bom.read` |
| `GET /api/boms/{id}` | kèm `lines[]` (có `*_label`, `component_name`, `unit_name`) và `warnings[{code,message,line_no?}]` — `line_no` **có** (tùy chọn). Ghi `formula_view` |
| lên/mặc định/hết hiệu lực | gác `bom.approve`; trả chi tiết bản; `default_lost` nằm ở `data.warnings` của chính phản hồi retire (mất khi refetch: phải báo ngay bằng toast, plan đã đúng); lỗi 400/404/409 qua phong bì `message` |
| `/explode` | gác `bom.read`; body `{qty (>0, ≤1e9, 6 lẻ), levels? 1..10, order_brand_id?}`; kiểu trả xem B2; 400 khi tràn/quá 5000 dòng/quá 10 tầng |
| `/export` | `bom.export` + `bom.read`; `levels` là `"1"`/`"all"` (không phải số), `qty` chỉ dùng khi `all`; ghi `tab_export_log` |
| cặp mã | đọc: `bom.read` hoặc `supplier.read`; ghi/ngưng/mở lại/mặc định/xóa: `product.write`; duyệt: `product.approve`. `status` và `stock_condition` là `list[int]` lặp khóa (httpClient đã `indexes:null`). Trả `status_label`, `stock_condition_label`, `approved_by_name`, `supplier_unit_name`, `stock_unit_name`; chi tiết có `warnings` |
| `/approve` | thân `{ids:1..500}`; trả `{approved[], skipped[], approved_count, skipped_count}`; lỗi một chuỗi (xem B6) |
| `/api/product-history` | `{items, next_before_id, truncated}`; `views` mặc định backend là `all` (plan gửi `none` rõ ràng: đúng); `mask_reason ∈ {no_permission, not_stored, null}`; dòng bảng cặp mã **bị bỏ hẳn** (không phải che) nếu thiếu `bom.read`/`supplier.read`: ca L2 không được mong thấy dòng cặp mã |
| Che | `is_masked` luôn có `mask_reason` (nên nhánh "lạ/rỗng" là lưới an toàn thôi), nhưng xem B5 cho snapshot |

## E. Quy ước UI v2: đạt / cần bổ sung

- Đạt: nhãn trạng thái lấy `status_label` + so mã với `*_CODE` sinh tự động (không viết tay); `useSingleFlight` (có ở `shared/hooks`); `ReasonConfirmDialog`/`DeleteConfirmButton`/`TimelineItem`/`ReadOnlyValue`/`usePageResetOnFilterChange` đều có thật; tệp kebab-case, mỗi tệp một export chính, đều <200 dòng theo ước; route + mục menu gác `product.approve`, không fail-open (xác nhận `canAccessRoute` longest-prefix, mục mới tự có cổng riêng); bài kiểm cạnh tệp, tên `it` tiếng Anh, mock ở `@/core/api`; không thêm khóa quyền; tab nằm ngoài `<form>` của tab Thông tin (xác nhận trong `crud-detail-page.tsx`: tab khác render ngoài `infoPanel`).
- Bổ sung: B8 (khóa truy vấn), B2 (`getRowId`/`idColumn`), C4, C8. Nút *Lưu* ở header trang chi tiết chỉ sống ở tab Thông tin (bẫy đã biết), nên ghi trong HDSD: mọi nút của ba tab tự lưu ngay, không dùng nút Lưu header.
- Số liệu: dùng `formatDecimal` riêng của phân hệ là đúng hướng (`formatQuantity` cắt còn 3 lẻ); sửa B3.

## F. Phạm vi, phase, ước lượng

- Phạm vi nhỏ nhất: hợp lý (chỉ xem + 3 nút vòng đời + bung + xuất, cặp mã CRUD + duyệt, lịch sử). Hai món có thể cắt nếu cần gọn: *Xuất Excel* và *khối lịch sử của bản trong tab Định mức* (cùng hiển thị trong tab Lịch sử riêng); không cắt bung lượng vì lý do soát Kho K2 đã nêu.
- Thiếu ca/mục: (1) ca kiểm snapshot `***` và ô chữ không bị `formatDecimal` làm trống (B4, B5); (2) ca `/approve` 400 không có id; (3) ca người có `product.approve` thiếu quyền đọc (B7); (4) ca mất `default_lost` sau refetch; (5) khẳng định mở tab chỉ 1 GET chi tiết, 0 explode (C1); (6) `routes.test.ts` cho production phải tạo mới (C6); (7) ca khổ 390 cho hộp thêm/sửa (hộp, không phải bảng).
- Ước lượng 7,5 ngày hơi lạc quan: phase 03 (form dialog ~190 dòng, hộp xung đột, màn duyệt, hai bộ bài) và phase 05 (hơn 40 ca bấm tay, ảnh hai khổ, dựng dữ liệu bằng API, HDSD) đều chật. Đề xuất ghi 9 đến 10 ngày, hoặc cắt ảnh 390 xuống ca đại diện (D9, M12, L7) và để các ca còn lại chỉ 1440.
- Phase 02 và 04 phụ thuộc chiều: khối lịch sử của bản (phase 02) cần component của phase 04: plan đã ghi, nhưng bảng "Phase" nên đảo thứ tự làm thành 01, 04 (component timeline), 02, 03, hoặc để khối đó cuối phase 02.

## Câu hỏi còn mở

1. Anh Được muốn tab Định mức tự tải chi tiết (kèm ghi nhật ký xem công thức) hay chỉ tải khi chọn bản? (plan mặc định tự tải)
2. Có cho Quản lý thu mua duyệt cặp ở phạm vi hẹp hơn phạm vi đọc không (rủi ro B7b)? Nếu có, backend nên trả lỗi từng id thay vì "Không có cặp mã id N" chung.
