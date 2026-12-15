# Rà kế hoạch P9 phần Sản phẩm (duoc-CR-824), cổng 2

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | rà độc lập (agent) | Nháp | duoc-CR-824-san-pham-p9-man-hinh |

Phạm vi: `plan.md` + 6 phase, đối chiếu mã `feature-product` (bom/, legal_name/, allowed_processor/, product/, frontend-v2 production/, shared/crud,
data-table, app/router, seed vai mẫu). Không sửa kế hoạch, không commit. Mọi điểm dưới đây đã kiểm trên mã hoặc chạy thử (ghi rõ khi chạy).

Kết luận ngắn: hướng đúng, phát hiện lớn của kế hoạch **đúng** (loại 3: 1 mã, loại 4: 5.390 mã; mặc định 0, 1, 2 còn nguyên sau CR-823,
`item_role_filter.py` + `controller.py`; màn không gửi tham số loại mã). Nhưng có **bốn chỗ thiết kế sai hoặc thiếu dữ liệu từ API** và **hai chỗ
trái luật / trái dặn dò**: trả lại sửa rồi mới đi tiếp.

## 1. CHẶN (sửa kế hoạch trước khi gõ mã)

### B1. `fixedListParams` mang khóa `item_role__in` sẽ thành OR khi người dùng dùng bộ lọc nâng cao

- Phase 01 mục 5 đề xuất `fixedListParams: { item_role__in: '0,1,2,3,4,5' }`. `item_role__in` là **toán tử** của `filter_operators.py`;
  mọi điều kiện toán tử nối bằng AND **trừ khi** có `conjunction=or` (`_apply`, dòng 154-157). `product-crud.tsx` có `filterConfig` nên người dùng
  bật được `conjunction=or` (`shared/conditional-filter`, `CONJUNCTION_PARAM`). Khi đó điều kiện cố định `item_role IN (0..5)` (đúng với MỌI dòng) bị OR
  với điều kiện người dùng gõ: lọc `code chứa X` hay `legal_status = 2` trả **toàn bộ 13.435 mã**, không báo lỗi. Đây là loại lỗi im lặng, test cạnh tệp
  không bắt.
- Cách sửa (nhỏ hơn và đúng): dùng khóa **trần** `item_role: '0,1,2,3,4,5'`. Nó đi qua `apply_product_list_filters` (`list_filters.py`: nhận danh sách
  dấu phẩy, tối đa 50 giá trị, luôn AND, 422 nếu sai kiểu) và `has_item_role_param` vẫn thấy tham số nên bỏ mặc định Thu mua. Ô lọc nhanh *Loại mã* cũng
  ghi khóa `item_role`, được gộp **sau** (`crud-list-page.tsx` dòng 168-173) nên người dùng thắng: bỏ câu *giao của hai tập* ở phase 01 mục 5 (với khóa trần là
  *thay*, không *giao*). Dùng chung một hằng cho ô chọn thành phần của phase 02 (ở đó không có `conjunction` nên `item_role__in` không hỏng, nhưng một khuôn
  thì khỏi lệch).
- Thêm bài kiểm: lọc nâng cao `conjunction=or` + `fixedListParams` vẫn ra tập nhỏ hơn tập đầy đủ.
- Phần còn lại của thiết kế **đúng và tương thích ngược**: `params` chỉ dùng để gọi danh sách (không dùng cho xuất / xóa hàng loạt, đã soát
  `crud-list-page.tsx`); trải `undefined` là không đổi gì cho hơn 20 danh mục. Không có cách nhỏ hơn: ô lọc nhanh với lựa chọn *Tất cả* **xóa** tham số
  (`handleQuickFilterChange`) nên rơi về mặc định Thu mua; phải có tham số cố định ở khung. Giữ `fixedListParams`.
- Thiếu trong danh sách tệp phase 01: `types/product.ts` (kiểu `Product` hiện không có `item_role`, `item_role_label`, `legal_name_id`, `brand_id`,
  `stock_unit_id`; `showWhen: !v.legal_name_id` và cột *Loại mã* cần chúng).

### B2. Tiền đề của quyết 7 (số lượng *giữ dạng chuỗi từ máy chủ*) là sai

- Đã chạy trong container api: `jsonable_encoder` của FastAPI (cái `success()` dùng) đổi `Decimal('0.100000')` thành **số** `0.1`, `Decimal('1.000000')` thành `1.0`,
  `Decimal('0.0000001')` thành `1e-07`, `Decimal('999999999999.999999')` thành `1000000000000.0`. Máy chủ **không bao giờ gửi chuỗi** cho `qty`, `density`,
  `loss_pct`, `base_qty`. Chính `types/bom.ts` dòng 4 đã ghi *có thể về dạng số hay chuỗi*.
- Hệ quả: (a) ví dụ *chuỗi 18 chữ số không sửa giữ nguyên* không bao giờ xảy ra qua API thật, bài kiểm đó kiểm một thứ ảo; (b) với giá trị nghiệp vụ thật
  (tối đa 6 số lẻ, dưới 15 chữ số có nghĩa) `Number` đi vòng không đổi giá trị, nên rủi ro *đổi lượng không ai sửa* trong bảng rủi ro thấp hơn kế hoạch nghĩ nhưng
  cơ chế `uid` + cờ đã sửa là xây trên nền sai; (c) `NumberInput` (`shared/ui/number-input.tsx`) nhận `value: number`, **0 = ô trống**, mặc định 3 số lẻ, không có
  `null`: ô *Lượng trống hợp lệ* (dòng nơi gia công lo, không mã) không biểu diễn được, gõ `0` gửi `qty: 0` thì Pydantic 422 *phải lớn hơn 0*, không phải câu *Dòng N*.
- Cách sửa: làm **một ô nhập số dạng chuỗi** riêng của phân hệ (`<Input inputMode="decimal">`, giữ chuỗi gõ, chấp nhận `,` và `.`, kiểm số lẻ tối đa 6 /
  4 / 2 theo cột); trạng thái dòng giữ `qty` là chuỗi hoặc `null`; ô chưa chạm thì gửi lại đúng giá trị nhận được. Bỏ `toDecimalPayload`, bỏ cờ đã sửa.
  Bài kiểm đổi thành: số `0.1`, `1.0`, `0.000001` mở rồi lưu không đổi gì thì không gọi `PUT` và nếu gọi thì tải trùng; ô trống gửi `null`.
- Cũng nhớ: `base_qty` (4 số lẻ) và `density` ở **đầu phiếu** cùng vấn đề, kế hoạch chỉ nói dòng.

### B3. Màn tên pháp lý cần **tên** của thương hiệu, công ty, nơi gia công, mã mà API chỉ trả **id**

- `serializer.py` (legal_name): `scope_out` chỉ có `brand_id, company_id, supplier_id, product_id`; `party_out` có `company_id, supplier_id` + `party_name` (chữ
  tự do); `document_out` có `supplier_id`. Không có tên nào. Phase 03 mục 2 vẽ *Nơi gia công: <nơi> · Thương hiệu: <thương hiệu>*, bảng bên, giấy liên quan nơi
  gia công. Dựng bằng các đường sẵn có không ổn: `GET /api/processors/options` tìm theo **chữ**, tối đa 50, không tra theo id; mã (`product_id`) phải gọi
  từng `GET /api/products/{id}` (N+1, tới 200 dòng phạm vi).
- Kế hoạch ghi *không xin thêm* nhưng đây là thiếu thật. Thêm **BE-9** (0,5 ngày): `serialize_record_detail` gắn `brand_name, company_name, supplier_name,
  product_code, product_name` cho phạm vi, bên, giấy (bốn truy vấn gom, số truy vấn cố định, cùng khuôn `serialize_lines` của bom). Chặn phase 03.
- Cùng loại ở định mức (nhẹ hơn): `line_out` không trả mã / tên của `same_as_product_id` và mã bản của `component_bom_id`. Ô *Mã cùng ruột* và *Ghim bản*
  (phase 02 mục 4.5, 4.6) cần chúng để hiện giá trị đang có; kế hoạch chỉ lo trường hợp mã đã ngưng. Thêm tên vào `line_out` (BE-8 mở rộng) hoặc chấp nhận
  gọi `GET /api/products/{id}` một lượt cho các dòng có `same_as_product_id`. Ô ghim: **luôn đưa giá trị đang chọn vào danh sách lựa chọn** dù bản đó không còn
  hiệu lực (kế hoạch chỉ lấy `status=3`; ô Radix với giá trị ngoài danh sách hiện trống).

### B4. BE-2 (`expected_updated_at`) như viết **không hoạt động**, và cơ chế giảm rủi ro dựa vào dữ liệu không có

- `line_service.save_lines` chỉ gán `bom.updated_by = user_id`. SQLAlchemy chỉ phát `UPDATE` (nên `onupdate=func.now()` của `AuditMixin.updated_at`
  mới chạy) khi giá trị **đổi thật**. Người lập bản lưu dòng nhiều lần thì `updated_by` không đổi, `updated_at` không nhích; cột lại là DATETIME mức giây.
  So `updated_at` làm khóa lạc quan sẽ cho 409 sai hoặc bỏ lọt. BE-2 phải chạm `updated_at` tường minh (hoặc thêm cột phiên bản), cả `PATCH` lẫn `PUT lines`.
- *Sửa lần cuối: <người>* (phase 02 mục 2, 4.1, bảng rủi ro): `bom_out` có `updated_at` nhưng **không có `updated_by`** hay tên người. Cần thêm vào BE-2.
- Mức rủi ro bị đánh giá thấp: `PUT lines` là *cả bộ*, dòng vắng mặt bị **xóa** (`line_service._apply`, `kept`). Người B mở trang trước khi A thêm dòng, rồi
  lưu: dòng của A mất im lặng, không báo, kể cả khi A cùng đang sửa nháp *chờ duyệt*. Nháp công thức là thứ mất đắt nhất của cả phân hệ.
- Đề nghị: xếp BE-2 thành việc **chặn đợt 1** (0,5 ngày, đặc tả lại như trên). Nếu muốn không phụ thuộc backend: trước khi `PUT`, giao diện gọi lại `GET /api/boms/{id}`
  và so chữ ký dòng (danh sách `id` + giá trị) với bản gốc đã tải; lệch thì hộp *Bản đã bị người khác sửa* thay vì ghi đè. Cửa sổ chạy đua còn vài trăm ms,
  chấp nhận được. Cách nào cũng cần một ca nghiệm thu hai phiên (hiện thiếu, mục 5).

### B5. Câu chờ chốt 2 (không làm bản phác HTML) trái luật cụm Sản xuất, và cách mốc duyệt không đúng thứ tự

- `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` mục 3: mỗi giai đoạn có `mockup-<tên>.html`, *Lập trình chỉ bắt đầu khi `plan.md` và bản phác đã được chủ
  dự án duyệt*. Luật này **có đòi**. Tiền lệ CR-817 không phải miễn lệ chung: đó là chủ dự án duyệt riêng ngày 14/12 cho đúng CR đó (một đợt tab chỉ xem). P9 là đợt
  nặng nhất về giao diện (bảng 200 dòng sửa được, trang chi tiết pháp lý bốn bảng con).
- Quyết 16 đặt mốc duyệt là *ảnh chụp sau bước dựng khung* tức là **sau** khi đã gõ mã; câu 2 lại để *không trả lời thì chạy theo mặc định*. Một luật chốt với chủ
  dự án không thể bị mặc định của kế hoạch vượt.
- Sửa: đưa câu 2 thành câu **phải được trả lời**, nêu số luật; hoặc làm hai tệp phác tĩnh cho trang bản và trang tên pháp lý (kế hoạch tự ước 1 ngày) rồi
  mới vào phase 02, 03; hoặc ghi nguyên văn lời duyệt ngoại lệ của anh Được vào kế hoạch.

### B6. Câu chờ chốt 5 mặc định **có** sửa tệp của anh Bảo, trong khi anh chưa đồng ý

- Mặc định phải là **không chạm** cho tới khi anh Bảo đồng ý. Hiện phase 03 mục 3.11, bảng tệp (`pages/processor-documents-page.tsx` + test), quyết 12 và plan.md mục 9
  đều coi là sẽ sửa. `git log` cho thấy tệp do `giabaohb99` sửa tới 14/12 (3 commit bao-CR-818).
- Cách cho đợt 1 **không phụ thuộc**: bỏ mục 3.11 khỏi phase 03 và khỏi danh sách việc; B11 làm tab thứ hai trong màn Tên pháp lý (đã có). Để lại cho anh Bảo
  hai thứ: `appRoutes.production.legalNameDetail(id)` (đã khai ở phase 01) và hàm `useLegalExpiring` có sẵn. Khi anh đồng ý thì thêm một phase nhỏ riêng.
  Mức mất: hai dòng giấy trên màn của anh Bảo chưa bấm mở hồ sơ được. Đừng để `processor-api.ts` (kiểu tham số) cũng nằm trong tệp phase 01 nếu chưa hỏi: BE-4 chỉ
  *thêm* tham số nên không phá `legal-expiring` 18 khóa, nhưng đó cũng là tệp của anh Bảo.

## 2. NÊN SỬA (không chặn mở đợt, nhưng sẽ sinh lỗi thật nếu để nguyên)

1. **Đầu phiếu bản thay**: `header_service` cấm đổi nơi làm, mục đích, công ty của bản có `replaces_bom_id` (400). Phase 02 mục 3 cho sửa các ô này ở mọi nháp.
   Ô phải là `ReadOnlyValue` khi `replaces_bom_id != null`. Thêm vào bài `bom-detail-page.test.tsx`.
2. **Tải `PUT lines`**: `normalize_line` từ chối cột lạ (400 *cột không nhận*); dòng trả về có `component_code`, `*_label`, `bom_id`, `component_name`... Dựng tải bằng danh sách
   14 khóa cố định (kế hoạch nói *14 cột* nhưng không ghi việc cắt). Khóa vắng thì máy chủ lấy mặc định (không phải *giữ giá trị cũ*): gửi **đủ 14** cho mọi dòng, trống thì `null`.
3. **`PATCH` document pháp lý**: `update_document` dùng `exclude_unset`; bật *Vô hạn* mà không gửi `valid_to: null` thì hạn cũ còn nguyên. Hộp giấy tờ phải gửi tường minh
   `valid_to: null`, `valid_from: null` khi người dùng xóa ngày. Cũng là lý do nên có bài kiểm tải `PATCH`.
4. **Gia hạn hai bước**: bước 1 `POST ... replaces_id` đã commit và ngưng giấy cũ; bản quét làm ở bước 2. Người đóng hộp giữa chừng để giấy mới không bản quét, giấy cũ
   (đã ngưng) giữ bản quét. Cho nút *Mở lại để thêm bản quét* ở dòng giấy mới, hoặc ghi rõ ở hộp. Không phải lỗi dữ liệu nhưng dễ bị hiểu là mất bản quét.
5. **`useFormulaViewTiming(bom.id, hasFormulaLines(lines))`** (phase 02 mục 4.1): `lines` phải là dòng của **chi tiết lấy từ máy chủ**, không phải bản nháp đang gõ. Thêm / xóa dòng
   nguyên liệu lúc sửa sẽ bật / tắt đo và mở phiên thừa (hook phụ thuộc cờ `enabled`). Ghi rõ + bài kiểm.
6. **Đừng đặt lại bản nháp khi dữ liệu truy vấn đổi** (lỗi lặp của v2, xem bộ nhớ *Form reset on refetch*): phase 02 mục 4.9 `setQueryData(bom(id))` sau lượt `PATCH`
   sẽ đổi tham chiếu `data`; nếu state nháp khởi lại từ `data` thì dòng đang gõ biến mất ngay lúc lượt hai (`PUT`) chuẩn bị chạy. Khởi state chỉ khi đổi `bom.id` hoặc khi
   bật chế độ sửa; sau lưu chỉ nâng **mốc gốc** (hai mốc riêng: đầu phiếu, dòng). Thêm bài *lọc lại / làm mới truy vấn giữa lúc bẩn không xóa dòng*.
7. **Bảng 200 dòng, `memo` theo dòng** (mục 4.16): `LinesTable` tự lặp hàng và gọi `renderCell(key, row, index)`; không có thành phần dòng để `memo`. `memo` được ở **ô**
   (component ô nhận `value` + callback ổn định). `useCallback theo chỉ số` tạo 200 callback khác nhau mỗi lần vẽ nên hủy `memo`: dùng MỘT callback `onCellChange(uid, key, value)`.
   Ngưỡng 50 ms / phím (06-T6) chưa có căn cứ, đo ngay sau dựng khung của phase 02 chứ đừng để tới cuối.
8. **390px**: `LinesTable` **không có** chế độ thẻ (không prop `mobileCard`; phiếu kho tự rẽ nhánh `useIsMobile`). Quyết 2 phương án B *bỏ `mobileCard`* là câu sai tên; việc thật là tự dựng
   danh sách thẻ + hộp dòng cho khổ hẹp, tính vào 5 ngày.
9. **Lỗi 422**: lưu dòng cũng có thể trả 422 (Pydantic: `qty` ≤ 0, quá 200 dòng, `line_role` ngoài 1..13) với `message` đã dịch và `details[].loc = ['body','items',n,'qty']`. Kế hoạch (4.10)
   chỉ nói 400/409/403/404. Hiện nguyên câu và **tô được dòng** nhờ `loc` (khác 400 chỉ có chữ), quyết 6 nói *không có vị trí cấu trúc* là đúng cho 400, chưa đúng cho 422.
10. **Phân quyền ô chọn phụ**: hộp phạm vi / bên / đầu phiếu gọi `/api/product-brands` (gác `product.read`), `/api/companies` (`company.read`), `/api/units`,
    `/api/processors/options` (`bom.read` hoặc `legal_name.read`). Vai mẫu có `_CATALOG_READ` nên ổn, nhưng tài khoản tự gán vai khác sẽ ăn 403 nuốt (GET không toast, ô rỗng
    trơn). Gác từng danh mục như CR-817 lỗi #3 (bài rà đã nêu).
11. **Không có chỗ đổi `legal_status` của mã**: `POST /api/products/{id}/status` đổi `legal_status` cần `legal_name.write`; mô tả vai `mfg_legal` hứa *đổi trạng thái pháp lý của mã*.
    Tab Pháp lý (phase 03) chỉ hiện nhãn. Hộp *đổi ba trạng thái* bị đẩy sang *Ngoài P9*, nghĩa là sheet pháp lý tắt được mà người pháp lý không đổi được trạng thái. Hoặc đưa nút nhỏ
    *Đổi trạng thái pháp lý* vào tab Pháp lý (đường có sẵn), hoặc ghi rõ ở *Khác với cách làm hiện tại*.
12. **Ngưỡng nav gating** (luật *gác điều hướng mặc định MỞ*): kế hoạch nói phase 02 có *mục `hidden` gác `bom.read`* nhưng không nêu **đường** của mục đó. `canAccessRoute` khớp tiền tố
    đường dài nhất (`module-visibility.ts`), nên mục phải mang `path: appRoutes.production.boms` (`/production/boms`), không phải `.../:id`. Từ phase 02 đến 04 route `/production/boms/:id`,
    `/production/boms/compare` chỉ được gác nhờ mục này (phase 04 mới thêm danh sách `/production/boms`). Bảng ở `plan.md` cần liệt kê **mỗi route mới ↔ mục menu ↔ khóa quyền** và thêm
    `bom`, `legal_name` vào `entities` của mục *Tổng quan* (`routes.tsx` dòng 33-36: nếu không, người chỉ có `bom.read` / `legal_name.read` không thấy Tổng quan và có thể không mở nổi phân hệ). Ba tên tệp cần
    bài ở `routes.test.ts`: *gõ thẳng URL không quyền thì bị chặn* cho `boms/:id`, `boms/compare`, `legal-names/:id`, `allowed-processors`, `supplier-codes`.
13. **`legalExpiring` chứa `?view=expiring` trong `appRoutes`** (phase 01 mục 3): `module-registry.test` và khớp tiền tố coi mọi giá trị `appRoutes` là *đường*; để chuỗi truy vấn ở hằng đường dẫn thì dễ
    lọt vào một mục menu sau này. Khai hàm `legalExpiring()` trả `legalNames + '?view=expiring'` ở nơi dùng, hoặc chỉ khai `legalNames`.
14. **Khóa truy vấn**: phase 01 mục 3 thêm `bomList(params)` nhưng đã có `queryKeys.production.boms(params)` (`query-keys.ts` dòng 196) và gốc `allBoms`; `productBoms` không phải khóa mà là
    tham số của hook `use-boms.ts`. Dùng lại `boms`, đặt `where-used`, `compare` **dưới gốc `allBoms`** để vòng đời làm mới đủ; không thêm khóa trùng. Với `legal*`: một gốc `allLegal` như `allBoms`.
15. **Phiếu in**: kế hoạch chưa nói CSS in. Cần: `thead { display: table-header-group }` (lặp tiêu đề qua trang), `tr { break-inside: avoid }`, `@page A4 portrait` lề, bảng 9 cột trên A4 dọc
    sẽ chật khi `levels=all` có cột tầng + mã cha, nên cho cỡ chữ nhỏ hoặc đổi sang A4 ngang cho chế độ mọi tầng. Trang gọi `GET /api/products/{id}` (cần `product.read`) cho chữ tên pháp lý: người chỉ có
    `bom.print` + `bom.read` ăn 403 thì phải ẩn dòng đó chứ không làm hỏng phiếu. React StrictMode ở dev gọi hai lần: mỗi lần `print` ghi một dòng nhật ký; đặt `staleTime` lớn.
16. **Sắp xếp / lọc `item_role`**: đã kiểm, `apply_sort_from_request` nhận mọi cột thật nên cột *Loại mã* xếp được (đúng). `has_item_role_param` coi `item_role=` rỗng là không có: đảm bảo ô lọc nhanh
    *Tất cả* xóa tham số (đúng như `handleQuickFilterChange`).
17. **Ước lượng**: phase 03 (5,5 ngày) chứa 15 tệp, hai hộp sửa cả bộ (bên, phạm vi, mỗi dòng có bộ chọn bốn loại), hộp giấy bốn việc, ngăn bản quét, tab trên mã, danh sách + B11; cộng BE-9. Phase 02
    (5 ngày) gồm bảng sửa 14 cột, bộ chọn mã bất đồng bộ trong từng dòng, thẻ 390, bộ chặn rời trang, hai lượt lưu. Tôi ước 22 ngày giao diện nên là **26 đến 30** nếu giữ bản thử (đo 06-T6, ảnh 1440
    và 390 mỗi ca). Phase 06 chia ba lần ổn.
18. **Tệp quá 200 dòng**: `legal-document-form-dialog.tsx` làm bốn việc (thêm, sửa, gia hạn, bước bản quét), `bom-detail-page.tsx` cộng `useBlocker`, hai lượt lưu, lỗi: tách hook (`use-bom-save.ts`)
    và tách hộp gia hạn khỏi hộp giấy ngay từ đầu để khỏi vượt 200.

## 3. GỢI Ý

- **Dùng `legal_status_label`** (đã có trong `ProductOut`, ba giá trị lưu sẵn) làm cột *Pháp lý* tạm trên danh sách mã cho tới khi BE-1 xong: phase 05 vẫn có giá trị sớm, không phải bỏ cả cột.
- **BE-1 không chặn đợt 1** (đúng như kế hoạch): chỉ phase 05 cột D1. BE-5, BE-6, BE-7, BE-8 đều không chặn đợt 1, 2 (kiểm với API thật: `GET /api/boms` đúng bảy lọc và sáu khóa xếp như kế hoạch;
  `where-used` thiếu `processor_name`, `unit_name`; `/api/product-supplier-codes` chưa có `/export`; khối `product` của `export_log/registry.py` ghim `purchasing_item_role_condition`). **BE-3 đúng**: không có `GET /api/legal-records`.
  BE-4 đúng: `expiring` dùng tham số `size` (không phải `page_size`), `state` là chuỗi lặp, trả `state` là số. Việc chặn thực sự cho đợt 1 là **BE-2 (sửa lại) và BE-9 (mới)**.
- **B12** gần rỗng (5 dòng phạm vi) cho tới khi phase 03 có hộp *Sửa phạm vi*; xếp phase 04 **sau** phase 03 là đúng, đừng làm B12 trước.
- **B08 so hai bản**: đủ dữ liệu (chi tiết có `qty, qty_basis, unit_id, density, loss_pct, supplied_by, same_as_product_id, component_bom_id, note`); không lộ công thức mới (cùng `bom.read`, cùng dấu *xem công thức*).
  So lượng **bằng số** (sau chuẩn hóa 6 số lẻ), đừng so chuỗi, vì máy chủ gửi số (B2). Đổi mã thành phần là *Bỏ + Thêm*, hợp lý.
- **Hạ dần ca nghiệm thu** thiếu: (1) hai phiên cùng sửa một nháp (B4); (2) `conjunction=or` trên danh sách mã (B1); (3) bản thay không đổi được nơi làm; (4) lưu hai lượt, lượt hai lỗi, giữ dòng; (5) làm mới truy vấn khi bẩn (mục 2.6);
  (6) gõ thẳng URL các route mới không quyền (mục 2.12); (7) đo thời lượng ở trang so (hai phiên) và trang in; (8) chặn rời trang bằng nút Quay lại của trình duyệt; (9) gia hạn đóng giữa chừng.
- Mọi mục `T1..T6`, `D1..D9`, `L1..L8`, `R1..R7`, `B1..B6` đọc được và kiểm được; `06-D6` (*không sửa, bấm Lưu không gọi API*) sẽ đổi vì B2 (kiểm không gọi `PUT` khi mảng dòng bằng nhau theo giá trị, không theo cờ).

## 4. Đã kiểm và ĐÚNG (không cần sửa)

- Phát hiện mục 10 của `plan.md`: 1.206 / 6.455 / 383 / **1** / 5.390 mã theo loại (truy vấn chỉ đọc), tổng 13.435; `GET /api/products` không có `item_role` thì chỉ 0, 1, 2 (`controller.py`, `item_role_filter.py`);
  CR-823 mở bộ lọc, **không** đổi mặc định. Khối `product` của `export_log/registry.py` ghim 0, 1, 2 (đúng, BE-7).
- Quyền: `bom.create` lập / lập bản sửa, `bom.write` sửa đầu phiếu + dòng, `bom.delete` xóa nháp, `bom.approve` vòng đời (khớp `controller.py`, `lifecycle_controller.py`); ma trận vai mẫu ở `seed.py` khớp bảng phase 02 / 03.
  Bản hiệu lực chỉ sửa `note`, `valid_to`; hết hiệu lực chỉ `note` (`header_service`); `PUT lines` giới hạn 200 dòng và **không** bị cắt khi tải (chi tiết trả đủ dòng): không có nguy cơ mất dòng vì cắt danh sách.
- 400 / 409 từng đường: *Dòng N: ...*, vòng lặp + chuỗi 10 tầng, trùng mã bản, đang bị ghim khi xóa, `BUSY_MESSAGE` 409 (khóa tên toàn máy chủ, chờ tối đa vài giây); `revise` 201 / 200; bản `valid_to < valid_from` 400.
- `item_role__in` ở ô chọn thành phần chạy đúng (toán tử `in`, số) và bỏ mặc định Thu mua; dùng cùng hằng với B1.
- Bản quét: `legal_document`, `product_artwork`, `product_certificate` có trong `file_registry.py`, `legal_document` riêng tư (`PRIVATE_ENTITIES`), 50 MB; `DocumentAttachmentsCard` dùng được (đã dùng ở `license-detail-sheet.tsx`).
- `statuses.ts` đã sinh đủ `BOM_*`, `LEGAL_*`, `ITEM_ROLE`, `PRODUCT_LEGAL_DISPLAY`, `*_CODE`: không phải viết tay; tên tệp kebab-case; không có emoji / ngoặc kép góc trong tài liệu.
- Rủi ro gộp nhánh: `git diff HEAD...origin/erp-v2` **không** đụng `production/`, `shared/crud`, `shared/constants`, `bom/`, `legal_name/`, `product/` kể từ lần gộp `4c18ef454`. Rủi ro thấp hơn kế hoạch ghi; vẫn gộp `origin/erp-v2` trước mỗi phase như kế hoạch.

## 5. Sáu câu chờ chốt: mặc định có hợp lý không

| # | Mặc định của kế hoạch | Nhận xét |
|---|---|---|
| 1 | Đợt 1 làm cả định mức và pháp lý | Được. Nếu muốn giao sớm giá trị: tách 1a (định mức, bỏ sheet định mức) và 1b (pháp lý); hai phase đã độc lập. |
| 2 | Không làm bản phác HTML | **Không hợp lệ** (B5): luật cụm Sản xuất đòi; phải hỏi rõ, không chạy theo mặc định. |
| 3 | Phiếu in: vai, mã, tên, lượng, đơn vị, hao hụt, bên lo, ghi chú; không giá, không luồng hóa đơn | Hợp lý. `print_export_service` đã trả `role_label, qty, unit_name, supplied_by_label, loss_pct, note` đúng bộ này. |
| 4 | Menu *Định mức, Tên pháp lý, Nơi được phép*, đổi tên *Mã nhà cung cấp* | Hợp lý; bổ sung bảng route ↔ mục menu (2.12). Mục *Duyệt mã nhà cung cấp* hiện gác `product.approve`; mục mới gác `bom.read` hoặc `supplier.read`, nên người duyệt cần các khóa đó (đường danh sách cũng đã yêu cầu `require_any(bom.read, supplier.read)`, không mở thêm quyền). |
| 5 | Có sửa hai chỗ trên màn của anh Bảo | **Đảo lại: không** cho tới khi anh Bảo đồng ý (B6). |
| 6 | Tách *Ngoài P9* thành CR riêng | Hợp lý, trừ hộp đổi `legal_status` (2.11). |

## 6. Việc cần làm lại ở kế hoạch (tóm)

1. B1: đổi `fixedListParams` sang khóa trần `item_role`; thêm `types/product.ts`; thêm bài `conjunction=or`.
2. B2: bỏ tiền đề *chuỗi từ máy chủ*, thay bằng ô nhập chuỗi riêng; sửa bài kiểm và quyết 7; chú ý `null` và 0.
3. B3: thêm BE-9 (tên trong `serialize_record_detail`), xử lý `same_as_product_id`, ghim bản ngoài danh sách.
4. B4: viết lại BE-2 (chạm `updated_at` tường minh hoặc cột phiên bản + `updated_by_name`), hoặc kiểm chữ ký dòng phía giao diện; thêm ca hai phiên.
5. B5, B6: đổi hai câu chờ chốt; bỏ mục 3.11 khỏi phase 03 cho tới khi anh Bảo gật.
6. Mục 2: ghi các điểm 1 đến 18 vào phase tương ứng; thêm bảng route ↔ menu ↔ khóa quyền.

## Câu hỏi còn mở

- Có muốn BE-2 theo cột phiên bản (`row_version`) hay chạm `updated_at` (thay đổi nhỏ hơn nhưng độ phân giải giây)? Không tìm thấy khuôn có sẵn cho khóa lạc quan trong `core/`.
- Nhãn *Sửa lần cuối: <người>* cần tên người: dùng chung `updated_by` -> tên hay chỉ giờ? Kế hoạch chưa nói rõ.
- `legal_status` đổi bằng tay hay máy tính từ giấy tờ (hiện `POST /api/products/{id}/status` cho tay, `legal_check` tính nhãn chín giá trị): hai thứ cùng hiện trên tab Pháp lý; cần chốt hiển thị cái nào thắng khi lệch.
