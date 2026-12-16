# Rà mã độc lập đợt 2b, 3a, 3b của P9 (duoc-CR-824)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 16/12/2026 | agent rà mã (không phải người viết) | Xong | duoc-CR-824-san-pham-p9-man-hinh |

Phạm vi: commit 28b04688c (2b), 1314c7545 (3a, backend), 47724c3db (3b, frontend). Không sửa mã.

## Kết luận

**Gộp được, chưa chặn.** Không có lỗi bảo mật, rò quyền hay hỏng dữ liệu. Có **3 điểm nên sửa trước khi đẩy lên erp-v2** (N1, N2, N3, đều nhỏ) và một số gợi ý. Nếu anh Được muốn đẩy ngay thì N1 (so hai bản không hiện ô Tỷ trọng đã đổi) là điểm duy nhất làm công cụ nói sai điều nó hứa; N2 và N3 có thể ghi nợ.

## Đã chạy

- Backend (container api, hẹp): `test_san_pham_p9_ra_ma_dot_3a`, `test_san_pham_p9_tra_cuu_dinh_muc`, `test_san_pham_p9_ten_phap_ly_api`, `test_dong_bo_giao_dien_v2`, `test_pham_vi_khai_du_b07`, `test_san_pham_p4_quyen_va_canh`, `test_san_pham_p5_quyen_api`, `test_san_pham_cr823_cache_danh_muc`, `test_export_xlsx_cr068`: 145 xanh, 1 bỏ qua (ca MySQL, cần mật khẩu root, tôi không chạy).
- ruff app: đúng 1 lỗi cũ F401 ở `stock/stock_matrix.py`.
- `tsc --noEmit`: đúng 1 lỗi, ở `packaging-bom-import-button.tsx` (tệp chưa theo dõi của người khác, không thuộc ba commit).
- vitest `src/modules/production src/app/router src/shared/crud src/modules/system/config`: 120 tệp, 983 bài xanh.

## Lỗi chặn

Không có.

## Nên sửa

**N1 (ĐÃ SỬA 16/12/2026). So hai bản: ô Tỷ trọng đổi thì không thấy chỗ đổi.** `utils/bom-diff.ts:73` đưa `density` vào `changedFields` và `CHANGED_FIELDS` (tóm tắt có "tỷ trọng (1)"), nhưng `components/bom-compare-table.tsx:51-60` (`FIELD_COLUMNS`) và `:77` (`CARD_FIELDS`) không có cột / ô Tỷ trọng. Tái hiện: hai bản chỉ khác tỷ trọng của một dòng (vd 1 và 1,2) mở `/production/boms/compare?a=..&b=..`: hàng tô vàng nhãn *Đổi*, mọi ô hiện giá trị giống nhau, trên điện thoại thẻ không có dòng nào liệt kê (`shown` rỗng). Người soát công thức trước khi duyệt không biết đổi ở đâu. Sửa: thêm `{ field: 'density', header: 'Tỷ trọng', ... }` vào `FIELD_COLUMNS` và `'density'` vào `CARD_FIELDS`; thêm một ca vào `bom-compare-page.test.tsx`.

**N2 (ĐÃ SỬA 16/12/2026). Phiếu in không đo thời lượng xem công thức, trái đặc tả.** `pages/bom-print-page.tsx` không gọi `useFormulaViewTiming`. Phase-04 mục 3.4 ("gắn đo thời lượng") và mục 10 ("Trang so, trang in bày công thức nên có đo thời lượng"), cùng ca 06-R8 ("trang in có một phiên") đòi có. Hiện chỉ có dấu *Xem công thức* + dòng *in* do `GET /boms/{id}/print` ghi; bảng *Ai đã xem bản này* (CR-818) không có phiên cho lượt in. Hệ quả: người có `bom.print` đọc công thức ở phiếu in mọi tầng mà không để lại thời lượng. Sửa: `useFormulaViewTiming(data ? bomId : 0, data ? data.lines.length > 0 && có vai 9 hoặc 10 : false)` (dữ liệu `/print` ở `mode='all'` có `line_roles`, chế độ một tầng có `line_role`; nếu khó dò thì dùng `hasFormulaLines` cho một tầng và `true` cho mọi tầng). Nếu chủ ý bỏ thì sửa phase-04 và R8.

**N3 (ĐÃ SỬA 16/12/2026). So hai bản: đầu phiếu "Ghi chú" hiện chữ thường và không thấy đổi hoa / thường.** `utils/bom-diff.ts:150` truyền `normalizeText(...)` (có `.toLowerCase()`) làm giá trị HIỂN THỊ của `Ghi chú` đầu phiếu, nên "Giao hàng GẤP" hiện "giao hàng gấp"; và đổi chỉ khác hoa / thường (cả ở ghi chú dòng, dòng 81) không được báo. Sửa: so bằng `trim` và gộp khoảng trắng nhưng KHÔNG hạ chữ ở ghi chú (giữ hạ chữ cho khóa ghép dòng).

## Gợi ý

- G1 (ĐÃ SỬA). **Đổi chiều tạo thêm phiên đo.** `Đổi chiều` đổi `a` và `b` trên URL, `useFormulaViewTiming(aId)` / `(bId)` đổi `bomId` nên đóng hai phiên và mở hai phiên mới (không có `GET` mới vì bộ nhớ đệm). Bảng *Ai đã xem* sẽ đếm thêm 2 phiên cho một lần xem. Sửa nhẹ: cố định hai phiên theo cặp id không thứ tự (sắp `min`, `max` trước khi truyền vào hook).
- G2. **`product_artwork` và `product_certificate` không riêng tư.** `core/file_registry.py:165` `PRIVATE_ENTITIES` không có hai khóa này, nên API trả `url` đọc thẳng kho; thẻ tệp ở tab mới (`product-files-tab.tsx`) mở thẳng `file.url` cho mọi người có `product.read`, không qua `/api/attachments/{id}/download`. Đây là thiết kế từ CR-812, không do ba commit này, nhưng tab mới làm hai loại tệp này hiện ra. Giấy chứng nhận / công bố / kiểm nghiệm cùng nhóm với giấy pháp lý; đề nghị anh Được chốt: giữ công khai hay thêm vào `PRIVATE_ENTITIES` (không đổi giao diện, thẻ đã hỗ trợ tệp không có `url`).
- G3. **B12 *Nơi được phép* mở cho người chỉ có `bom.read`**: máy chủ trả tên pháp lý, số hồ sơ, tình trạng hạn và ghi chú phạm vi (`allowed_processor/matrix_service.py:55-66`); giao diện chỉ giấu ô lọc và liên kết. Đúng với quyết 8 của CR-816 ("`bom.read` hoặc `legal_name.read`") và ca 06-R7 nên không phải lỗi; chỉ nhắc để anh Được xác nhận ghi chú phạm vi có thể cho phòng Sản xuất xem. Gõ tay `?legalName=` trên URL của người thiếu `legal_name.read` vẫn lọc được (máy chủ không chặn), hiệu ứng như chính màn.
- G4. **Ca MySQL.** `test_san_pham_p9_ra_ma_dot_3a_mysql_cr824.py` gán `li.user_has_permission = lambda ...` lên module và không khôi phục (dòng 87, 119): chạy cùng tiến trình với bài khác sẽ làm hỏng bài kiểm quyền pháp lý còn lại. Dùng `monkeypatch.setattr`. Ca chỉ phủ `GET /products` (`has_active_bom`, `include`); ba đường xuất (BOM, cặp mã, mã) chưa có ca MySQL; `has_active_bom` nhìn đúng với MySQL (`EXISTS` / `NOT EXISTS` trên `tab_bom(product_id, status)`) nhưng chưa có `EXPLAIN` xác nhận có dùng chỉ mục `(product_id, status)`. Tôi không có mật khẩu root nên không chạy lại.
- G5 (ĐÃ SỬA). `api.md` dòng `GET /api/boms/export` ghi quyền chỉ `bom.export`; mã đòi cả `bom.read` (docstring đã nói đúng). Thêm cho khớp.
- G6 (ĐÃ SỬA). `supplier-code-list-page.tsx:60`: `?status=abc` gõ tay thành `[NaN]` gửi lên, máy chủ 422 và màn báo lỗi chung. Chặn bằng cách coi giá trị không phải số là mặc định.
- G7. `config/product-crud.tsx` 309 dòng (trước 290), vượt 200 của luật chung; tệp đã vượt từ trước, đợt này thêm 20 dòng. Tách danh sách bộ lọc ra tệp riêng khi có dịp.
- G8. HDSD: còn câu trỏ tên cũ *Duyệt mã nhà cung cấp* ở `doc/erp/san-xuat/chuc-nang/17-...md` và hai kế hoạch CR-817 (báo cáo 3b đã ghi là việc còn lại). Trong mã không còn tham chiếu `supplier-code-approval-page` (đã `grep` tsx, ts).
- G9. Điện thoại không tick được hai bản để so (thẻ là một nút); lối vào còn `So với bản trước` ở trang bản. Đúng với quyết định đã ghi.

## Soi theo từng điểm được giao

### Backend 3a

1. **Quyền pháp lý.** `include=legal` chỉ tính khi `user_has_permission(legal_name, read)`; thiếu thì `legal_display` và `legal_display_label` là `null` (`product/list_include.py:62-70`). Danh sách mã không đi qua `catalog_read_cache` (xác nhận bằng `grep`: chỉ `crud.py`, `supplier`, `catalog`, `product_attribute`, `packaging_cost` dùng), nên không có đệm chung giữa hai người. Xuất Excel: cột *Pháp lý (tính từ giấy tờ)* chỉ có khi `legal_name.read` và `attach_includes` được gọi với `legal` đúng điều kiện đó (`export_service.py:33-37`); bài `test_product_export_legal_column_only_with_legal_name_read` phủ. Hai cột *Tên pháp lý* (`legal_name`, chữ tay của mã) và *Trạng thái pháp lý (nhãn tay)* có cho mọi người xuất, đúng với danh sách (`ProductOut` đã trả hai trường đó). Không có đường rò nào khác.
2. **`has_active_bom`** = có ít nhất một dòng `tab_bom` của mã với `status = ACTIVE (3)`, không phân loại nơi làm / mục đích / mặc định / công ty. Khớp giữa `include`, lọc và xuất (một hàm `_active_bom_exists` và một truy vấn `IN` theo lô). Không xét `valid_to` (không nơi nào trong repo xét; trạng thái là nguồn sự thật). Số truy vấn cố định (bài đếm xanh).
3. **Đường xuất.** `GET /products/export`: `require(product, export)` + `apply_scope(..., "export")`, khai trước `/{pid}`; trần 5.000 (`check_row_limit`, 400); `export_log` ghi bằng `finish_xlsx_export`. `GET /boms/export`: `require(bom, export)` + kiểm `bom.read` thủ công (403), `apply_scope(..., "export")`; chỉ đầu phiếu và số dòng, không có dòng công thức nên không ghi *Xem công thức* (đúng, `list_boms` chỉ đếm). `GET /product-supplier-codes/export`: `require_any(bom.export, supplier.export)` + `require_any` quyền đọc, phạm vi theo `pick_export_entity`. Khóa xếp lạ 422 trước khi đếm. **Chống chèn công thức:** `xlsx_response` ép `data_type = "s"` cho ô chuỗi mở đầu `= + - @ \t \r` (`export_xlsx.py:196-208`), phủ mọi cột chữ mới (mã, tên, ghi chú, tên nhà cung cấp); tên tệp là hằng ASCII + ngày nên không có ký tự lạ. Bài canh đếm đường API P4 15 thành 16, P5 9 thành 10 chỉ nới đúng chỗ thêm `/export` kèm kiểm khai trước `/{id}` (đã đọc diff), không nới luật.
4. **SQL MySQL.** `EXISTS` / `NOT EXISTS` tương quan, không dùng `IN` có `NULL`; khóa phụ `id` do `apply_sort_from_request` / `with_stable_tiebreak`. `LEGAL_CHUNK = 1000` chia lô cho `check_product_legal` (xuất 5.000 mã). Số liệu ca MySQL của tác giả (p95 8,9 / 37 / 97 ms) hợp lý; xem G4 về chỗ chưa phủ.

### Frontend 2b

- `bom-diff.ts`: khóa ghép (vai, id hoặc chữ chuẩn hóa), trùng khóa ghép theo thứ tự; số đi qua `decimalEquals` (chuỗi 6 số lẻ, không so float); hai bản giống hệt, 0 dòng, 100 dòng đều có bài. Sai: N1 (Tỷ trọng), N3 (hoa / thường). Khi một vai hai dòng cùng mã mà bản mới xóa dòng đầu, thuật toán ghép dòng thứ k với dòng thứ k nên báo *Đổi* + *Bỏ* thay vì *Bỏ* + *Giống* (đã ghi trong tiêu đề tệp, chấp nhận).
- Dấu *Xem công thức*: mỗi bản một `GET /boms/{id}` (chung khóa `bom(id)`, `staleTime` 5 phút nên mở lại không ghi trùng; lần xem lại trong 5 phút không ghi thêm, giống trang bản). Hai phiên đo riêng. Trang không có `bom.read` không gọi gì. Xem G1.
- Trang in `bom.print`: `print-route-access.ts` khai `bom.print`, `guardedPrintLazy` gác; máy chủ đòi thêm `bom.read` (403 thì ra *Không mở được bản in*). Phiếu không có cột giá, không in dòng công thức ngoài những gì `bom.read` được xem. Tiêu đề trên URL cắt 120 ký tự, in dạng chữ (React thoát ký tự). Thiếu đo thời lượng: N2.
- `allowed-processors`: xem G3. Nhãn *Làm tại* / *Làm trong nhà* thống nhất ở `BomPlaceSelect`, cột danh sách (`whereUsedPlace`), chip, đầu phiếu so; N2 đến N4 của rà 2a đã sửa đúng ý (ô tìm tại máy chủ, `G1` khoảng ngày kiểm trước).

### Frontend 3b

- Cột và lọc mã: `include: 'bom,legal'` đi qua `fixedListParams`; thiếu `legal_name.read` máy chủ trả `null` (không 403, không rỗng); hai cột không `sortable` (đúng, máy chủ không nhận khóa). Vitest `crud-list-fixed-params` phủ `listParams`.
- Tab tệp: `canManage = product.write`; máy chủ gác lại; xem G2 về `url`.
- Màn B13: mục menu `entities: ['bom','supplier']` + gác tiền tố; `/pending` là `Navigate` về `/production/supplier-codes?status=1` (giữ lọc *Chờ duyệt*, bằng mặc định nên không dư thừa); trang tự kiểm `canRead` và không gọi API khi thiếu; nút Duyệt chỉ khi `product.approve`, tick chỉ dòng chờ duyệt, `selectedIds` chỉ tính dòng đang hiện nên không duyệt cặp ngoài trang; trần 500 khớp backend. Đổi tên tệp: không còn tham chiếu trong mã.
- `hideActivity` chỉ `product-crud` bật; mặc định `false` nên các màn CRUD khác không đổi (bài `crud-detail-page` phủ cả hai bố cục).
- Nhãn nhật ký: tách `audit-log-entity-meta.ts`, thêm `bom`, `legal_name`, `legal_document`; chỉ `bom` và `legal_name` có nút mở (id của `legal_document` là id giấy). Không để lại lối tắt *Nhật ký Sản phẩm* chết (không có chuỗi hay đường nào nhắc).
- Nút Xuất Excel: `useSingleFlight` chặn bấm đúp, lỗi blob được bóc câu máy chủ (400 quá trần, 403 báo thiếu quyền), mảng `status` gửi dạng khóa lặp (`paramsSerializer.indexes = null`), tên tệp lấy từ `Content-Disposition`. Ba nơi ẩn nút theo quyền: sản phẩm `product.export`, định mức `bom.read` + `bom.export`, mã nhà cung cấp `bom.export` hoặc `supplier.export` + quyền đọc. Mobile: nút vuông 32px, không nút lồng nút. `renderToolbarExtra` đổi chữ ký sang `(ctx)` tương thích ngược (nơi gọi cũ không tham số vẫn biên dịch; `customs-config-tab` truyền `{ listParams: {} }`).

## Bài kiểm thiếu so với phase-06

- 06-R3 đến R8 và 06-B1 đến B6 là ca tay theo vai; chưa chạy (đã ghi trong hai báo cáo 2b, 3b). R8 hiện sẽ trượt phần *trang in có một phiên* (N2).
- Chưa có bài vitest cho `density` ở trang so (N1) và cho hoa / thường (N3).
- Ca MySQL cho ba đường xuất (G4).

## Vấn đề chưa giải quyết

- Anh Được chốt G2 (tệp thiết kế, chứng nhận có riêng tư không) và G3 (ghi chú phạm vi nơi được phép có cho `bom.read` xem không)?
- N2: in có cần phiên đo như đặc tả, hay bỏ cho phase-04 và R8 khớp mã?
- Mục menu *Nhật ký Sản phẩm* vẫn chờ backend nhận nhiều `entity` (đã ghi ở báo cáo 3b).

**Status:** DONE_WITH_CONCERNS
**Summary:** Ba commit gộp được, không có lỗi chặn; nên sửa N1 (Tỷ trọng không hiện ở trang so), N2 (phiếu in thiếu đo thời lượng), N3 (ghi chú đầu phiếu bị hạ chữ) trước khi đẩy lên erp-v2, còn lại là gợi ý.
**Concerns/Blockers:** G2 và G3 cần anh Được chốt; ca MySQL tôi không chạy (không có mật khẩu root).
