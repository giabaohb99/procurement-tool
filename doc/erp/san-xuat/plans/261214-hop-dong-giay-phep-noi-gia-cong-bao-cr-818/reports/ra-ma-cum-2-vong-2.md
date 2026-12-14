# Rà mã cụm 2 vòng 2 (màn hình) và mục M1–M4 cụm 1: hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập vòng 2 | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: commit `bab7632f4`, phần cụm 2 (màn hình) và M1–M4 của [báo cáo rà cụm 1 vòng 2](ra-ma-cum-1-vong-2.md). Phần cụm 3
(nhập Excel: `import_tool/*`, `processor_check/import_service.py`, `processor-import-button.*`, `import-meta.ts`) có người rà khác, bỏ
qua. Cây chung ở `778664861` (đã gồm `bab7632f4`); số dòng dưới đây là của bản đó. Chỉ đọc: không sửa mã, không ghi DB, không lưu gì
trên trình duyệt.

## 1. Kết luận

**ĐƯỢC NHẬN.** Hai lỗi chặn C1, C2 của vòng 1 đã bịt đúng kịch bản và có bài kiểm. N1 đến N8, G1, G2, G5, G6, G7 đều đã làm; G3, G4 ghi
vào phase-02 mục 4 là để P9 (chấp nhận được, đúng gợi ý vòng 1). M1 đến M4 của cụm 1 đã làm, có bài kiểm. Các điểm soi kỹ (chuông hợp
đồng thường của Thu mua, lớp dùng chung `shared/crud`, chữ ký `renderDetailActions`, lọc *Hết hạn* trên `thumua`) không làm hành vi xấu
đi. Không có lỗi chặn mới; còn ba điểm nhỏ ở mục 5.

## 2. Từng mục vòng trước

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 chuông `/contracts` | **Đạt** | `notification-link.ts:36` thêm `['/contracts', '/production/contracts']`; ca `toAppPath('/contracts/41')` ở `notification-link.test.ts:32`. Xét riêng người Thu mua (xem mục 3.1): mở được, không trang trắng, không 403 |
| C2 ô *Đang gia hạn* | **Đạt** | `contract-crud.tsx:332` `showWhen: Boolean(v.end_date) && v.is_processing === true`; `renewal_note` thêm cùng điều kiện (`:340`). Bài `processor-config.test.ts` thử bốn ca (`false`, `null`, thiếu ngày, gia công). Trình duyệt: chi tiết HD00001 (hợp đồng thường, hết hạn 20/07/2026) không còn ô *Đang gia hạn* |
| N1 nhóm pháp lý cùng mốc | **Đạt** | `processor-documents-page.tsx:89` `legalWithin = within ? Number(within) : data?.warn_days`; `useLegalExpiring` chỉ bật khi đã có mốc (`:103`) |
| N2 lọc và trang trên URL | **Đạt** | Sáu ô lọc, trang, cỡ trang đọc từ `useSearchParams`; ghi bằng `useSetUrlParams` một lượt (đổi lọc xóa `page` cùng lượt); ô tìm dùng `useUrlSearchParam('q')`; `backTo` thành `pathname + search` (`:264`). Trình duyệt: mở `?state=expired&kind=contract&within=30` thì ba ô hiện đúng *Đã hết hạn*, *Hợp đồng gia công*, *Mốc nhắc: 30 ngày*, ô số *Đã hết hạn* sáng |
| N3 mã viết tay | **Đạt** | `EXPIRY_FILTER_OPTIONS` trải `CONTRACT_EXPIRY`; `PROCESSOR_STATE_TONE`, `contractExpiryBadge`, `stateDaysClass` dùng `LEGAL_EXPIRY_STATE_CODE`; `license-form.ts` dùng `SUPPLIER_LICENSE_TYPE_CODE`; `processor-documents.ts` dùng `LEGAL_DOC_TYPE_CODE.PROCESSOR_CONTRACT`. Grep không còn số 7/9/1/`=== 3` viết tay ở các tệp đó |
| N4 ô *Công ty ký* theo quyền | **Đạt** | `QuickFilterConfig.permission` (`types.ts:169`); `crud-list-page.tsx:164-167` lọc một lần rồi dùng cho cả hàng ô, số đếm huy hiệu và tham số gửi máy chủ. Bài `crud-list-quick-filter-permission.test.tsx`: thiếu `company.read` thì không dựng ô, không gọi `/api/companies`, bỏ `company_id` khỏi tham số dù URL có |
| N5 đếm khớp đường đánh dấu | **Đạt** | `supplier-contracts-table.tsx:171-176` gửi `party_type: 'supplier'`, `party_code__eq`. Máy chủ: `party_code` nằm trong `FILTER_OPS` (`contract/controller.py:35`), toán tử `eq` có ở `filter_operators.py:110`; điều kiện trùng `mark_supplier_contracts` (`contract_flag_service.py:89`) |
| N6 ô *Loại*, ô *Nơi gia công* | **Đạt** | `kindOptions(canContract, canLicense)` (`processor-documents.ts:375`); ô *Nơi gia công* chỉ dựng khi `supplier.read`, ô *Công ty ký* khi `company.read` và `contract.read` |
| N7 bỏ cột ID | **Đạt** | `idColumn={false}` ở cả hai bảng màn hạn (`:260`, `:291`) |
| N8 bài kiểm | **Đạt** | `supplier-contracts-table.test.tsx` (dòng nhắc *Đánh dấu cả N*, tham số đếm), `processor-config.test.ts` (ô lọc màn Hợp đồng và Nhà cung cấp, ô *Nơi gia công*), `routes-processor-documents.test.ts` (mục menu theo `supplier_license.read` hoặc `contract.read`), pytest `test_n8_supplier_detail_license_count_counts_all_licenses` |
| G1 màu *Còn lại* | **Đạt** | `DaysLeftCell` nhận `state`, tô theo mã máy chủ (`stateDaysClass`); giấy phép, màn hạn, nhóm pháp lý (cùng bộ `LegalExpiryState`, đã đối chiếu `legal_name/expiry_service.py:102`) và dòng gia công ở màn Hợp đồng dùng mã; hợp đồng thường vẫn ngưỡng 30 cũ |
| G2 nhãn mốc nhắc | **Đạt** | Đã chọn mốc thì lựa chọn đầu ghi *theo cấu hình* không kèm số |
| G3, G4 nhóm pháp lý | **Để P9, chấp nhận** | Ghi ở phase-02 mục 4, kèm lý do |
| G5 nhãn ô lọc | **Đạt** | *Tình trạng hạn*, *Hợp đồng gia công*; trình duyệt hiện *Tất cả tình trạng hạn* |
| G6 nút tắt khi biểu mẫu đang sửa | **Đạt** | `crud-detail-page.tsx:230` truyền `{ formDirty: isDirty }`; ba nút ở `contract-processing-actions.tsx` tắt kèm lời nhắc; bài `contract-processing-actions.test.tsx` |
| G7 câu hộp hợp đồng | **Đạt** | `MarkRenewingDialog` nhận `description`, hợp đồng truyền câu *Hợp đồng đã quá hạn...*, giấy phép giữ câu mặc định |
| M1 đổi `company_id` hỏi phạm vi lập | **Đạt** | `contract/controller.py:274` thêm `create` khi `company_id` đổi. Bài `test_m1_custom_read_all_role_cannot_move_contract_to_other_company` dựng đúng kịch bản P1 (hai vai seed cộng vai đọc `all`): 403, công ty giữ nguyên, sửa ô khác vẫn 200. Thu mua seed: `_CONTRACT_CRUD` có `create` cùng phạm vi `company` với `write`, `pur_manager` đủ quyền `all`, nên không đổi hành vi |
| M2 `expiry=expired` gồm dòng đang gia hạn | **Đạt** | `sort_expressions.py:59` `expired: [EXPIRED, RENEWING]` chỉ trong nhánh `is_processing IS TRUE`; nhánh thường (`and_(is_processing IS FALSE, old)`) không đổi. Bài mới lặp ba mã: mỗi mã lọc ra đúng các dòng mang nhãn đó |
| M3 K21 dò `/repo` | **Đạt** | `Path("/repo") / rel` thêm vào danh sách dò; trong container `api` tệp `/repo/doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json` có thật (`/app/doc` rỗng), nên bước so bản chép giờ chạy |
| M4 vitest `buildPayload` | **Đạt** | `processor-config.test.ts` ca *buildPayload*: `false` xóa `is_renewing`, `renewal_note`; `true` và `null` giữ nguyên |

## 3. Các điểm soi kỹ

### 3.1. C1 với người Thu mua

- Đích `/production/contracts/41` nằm trong phân hệ Sản xuất. Cổng phân hệ là `canOpenModule` (`module-visibility.ts:118`): mở khi còn ít
  nhất một mục menu hiện. Mục *Hợp đồng* khai `entity: 'contract'` (`production/routes.tsx:69-74`), nên ai có `contract.read` (mọi vai Thu
  mua seed có hợp đồng: `_CONTRACT_READ`, `_CONTRACT_CRUD`, `pur_manager`) đều mở được phân hệ.
- Cổng màn là `canAccessRoute` (`module-visibility.ts:219`): khớp mục dài nhất là *Hợp đồng* (`/production/contracts`), hỏi `contract.read`.
  Đạt, không ra trang 403.
- Chuông hợp đồng chỉ đẩy cho người `see_contract` và lấy qua `scoped(..., "contract")` (`alert/controller.py:116-118`), nên hợp đồng trong
  chuông luôn nằm trong phạm vi đọc của người đó; chi tiết không ra 404.
- Trước bản vá link trả `null` (bấm đứng yên); nay mở đúng chi tiết. Hành vi Thu mua tốt lên, không xấu đi. `thumua` (v1) vẫn đọc link gốc.
- Trình duyệt (tài khoản quản trị): `/production/contracts/1` mở chi tiết HD00001 bình thường.

### 3.2. N4 đụng `shared/crud`

- `permission` là trường tùy chọn; ô không khai thì `visibleQuickFilters` giữ nguyên như cũ. Chỉ `contract-crud.tsx` khai trường này.
- `CrudListContent` nay gọi `usePermission()`: các bài kiểm của màn khác mock `usePermission` mà thiếu `can` sẽ vỡ. Đã chạy 27 tệp bài kiểm
  màn danh sách ngoài `production` và `shared/crud` (Thu mua, Tài chính, Nhân sự, Kho, Hệ thống, Hỗ trợ...): 260 bài đạt.
- Nơi khác đọc `config.quickFilters` trực tiếp: `customs-config-tab.tsx:84` (không dùng `permission`, không ảnh hưởng) và nút *Xóa lọc*
  (`crud-list-page.tsx:372`, xóa cả ô ẩn, vô hại).

### 3.3. G6 đổi chữ ký `renderDetailActions`

- Kiểu mới `(row, ctx: { formDirty }) => ReactNode`. Chỗ gọi duy nhất `crud-detail-page.tsx:230` truyền đủ hai đối số. Ba nơi khai:
  `contract-crud.tsx` (dùng `ctx`), `supplier-crud.tsx:87` và `crud-detail-page.test.tsx:298` (một tham số, vẫn hợp kiểu TypeScript).
  `typecheck` sạch.

### 3.4. M2 trên `thumua`

- `frontend/` không bị commit chạm. Với hợp đồng thường điều kiện lọc giữ nguyên luật mốc 30. Chỉ dòng gia công đang gia hạn (nhãn cũ
  *Hết hạn*) nay ra ở lọc *Hết hạn*, khớp nhãn đang hiện. Chưa có dòng gia công trên prod.

### 3.5. Luật giao diện

- D16: không bảng nào thêm cột nút; bấm dòng mở chi tiết như vòng 1. Mọi bảng vẫn `DataTable`.
- Ô trống cuối và cột xếp: không đổi so với vòng 1 (màn hạn và tab giấy không bật xếp; cột *Còn lại* màn Hợp đồng xếp tại máy chủ).
- Cột che theo quyền: không thêm cột che mới. Ô lọc che theo quyền đã bỏ cả tham số (N4).
- Không viết tay danh sách trạng thái: xem N3.

## 4. Lỗi chặn mới

Không có.

## 5. Lỗi nhỏ

| # | Chỗ | Vấn đề | Gợi ý |
|---|---|---|---|
| V1 | `processor-documents-page.tsx:75-84` | Ô che theo quyền (*Nơi gia công*, *Công ty ký*, lựa chọn giấy phép của ô *Loại*) vẫn lấy giá trị từ URL gửi máy chủ. Nay lọc đã nằm trên URL nên gửi link được: người thiếu `company.read` mở link có `?company=7` thì bảng bị thu hẹp mà không có ô nào để thấy hay bỏ lọc (đúng lỗi mà N4 đã chặn ở khung CRUD). Không lộ dữ liệu, chỉ khó hiểu | Bỏ `supplier_id` / `company_id` khỏi `params` khi ô bị che; `kind` không có trong `kindOptions` thì coi như `all` |
| V2 | `processor-documents-page.tsx:89`, `:103` | Nhóm pháp lý chờ `data.warn_days` của bảng chính. Bảng chính lỗi (500, mạng) thì nhóm pháp lý không bao giờ gọi, hiện *Không có giấy pháp lý...* như thể không có giấy nào sắp hết hạn | Khi bảng chính `isError` thì để nhóm pháp lý gọi không kèm `within_days` (ngưỡng riêng), hoặc hiện cùng trạng thái lỗi |
| V3 | Màn Hợp đồng v2, ô *Tình trạng hạn* | Do M2, lựa chọn *Hết hạn* nay ra cả dòng gia công *Hết hạn, đang gia hạn* (nhãn vàng), trong khi ô có lựa chọn riêng *Đang gia hạn*. Đúng chủ ý (khớp nhãn cũ ở `thumua`) nhưng người dùng v2 có thể bất ngờ | Ghi một câu vào HDSD màn Hợp đồng; không cần sửa mã |

## 6. Kết quả cổng kiểm

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` | 0 lỗi |
| `npm run lint` | 0 lỗi, 30 cảnh báo (ngoài phần CR này, như vòng 1) |
| `vitest run src/shared/crud src/modules/production src/shared/notifications` | 55 tệp, 410 bài đạt |
| `vitest run` 27 tệp bài kiểm màn danh sách các phân hệ khác (soi N4) | 27 tệp, 260 bài đạt |
| `pytest test_hop_dong_giay_phep_gia_cong_cr818.py test_cot_model_khop_migration_gia_cong_cr818.py test_dong_bo_giao_dien_v2.py` | 83 đạt (tệp trong container trùng mã băm với cây chung) |
| Trình duyệt localhost:8083 (quản trị) | Màn hạn giữ lọc từ URL; chi tiết HD00001 không có ô *Đang gia hạn*. Không lưu, không đổi gì |
