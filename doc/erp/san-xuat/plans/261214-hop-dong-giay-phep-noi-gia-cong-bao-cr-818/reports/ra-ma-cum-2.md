# Rà mã cụm 2 (màn hình): hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: commit `5eef28432` (cụm 2, màn hình) và phần giao diện của `aa6384f97` (`processing-contract-field.tsx`,
`contract-crud.tsx`), trên `erp-v2` đầu `102119b99`. Đối chiếu [plan.md](../plan.md) bản 0.6, [phase-02](../phase-02-man-hinh.md),
[báo cáo rà cụm 1](ra-ma-cum-1.md) và luật giao diện (D16, DataTable, xếp cột, gác quyền, chỉ cảnh báo, bộ mã sinh tự động, sáu nơi
khai màn). Số dòng dưới đây là của `102119b99`.

## 1. Kết luận

**TRẢ LẠI.** Hai lỗi chặn, cả hai sửa nhỏ (một dòng mã cộng một bài kiểm mỗi lỗi). Phần lớn màn làm đúng kế hoạch: bảng không cột
nút, bấm dòng mở chi tiết, nút gác đúng khóa máy chủ đòi, nút *Lưu* hợp đồng theo `can_edit`, tab *Giấy phép* ẩn đúng điều kiện,
màn hạn gộp bỏ giấy loại 7, cổng kiểm xanh.

## 2. Lỗi chặn

### C1. Bấm chuông hợp đồng gia công không mở được hợp đồng

- Chỗ: `frontend-v2/src/shared/notifications/notification-link.ts:22-33` (`PREFIX_MAP` không có `/contracts`), máy chủ ghi link
  `/contracts/{id}` ở `backend/app/modules/alert/controller.py:121`.
- Kịch bản (người phòng Sản xuất): chuông hiện *HĐ gia công sắp hết hạn: HD00041 · Nơi gia công A · còn 58 ngày*; bấm vào thì
  `toAppPath('/contracts/41')` trả `null`, `notification-bell.tsx:46-50` đóng hộp và đứng yên. Dòng chuông giấy phép thì đi được
  (`/suppliers/...` đã có trong bảng dịch).
- Vì sao chặn: phase-02 mục 5 (khung E, HGP-07) ghi *bấm dòng mở đúng hợp đồng / chi tiết giấy phép*; chuông là đường nhắc chính của
  mục đích 1 (*được nhắc trước 90 ngày*). Lỗ này có sẵn từ trước với chuông hợp đồng thường, nhưng CR này dựa vào nó và chưa ai dò ra
  vì `notification-link.test.ts` không có ca `/contracts`.
- Gợi ý: thêm `['/contracts', '/production/contracts']` vào `PREFIX_MAP`; thêm một ca vào `notification-link.test.ts`
  (`/contracts/41` ra `/production/contracts/41`). Giao diện cũ `thumua` không đổi vì vẫn đọc link gốc.

### C2. Ô *Đang gia hạn* hiện trên mọi hợp đồng có ngày hết hạn, kể cả hợp đồng thường; bật lên thì lưu ra lỗi 422

- Chỗ: `frontend-v2/src/modules/production/config/contract-crud.tsx:314-329` (`showWhen: (v) => Boolean(v.end_date)` cho
  `is_renewing`, và `renewal_note` chỉ thêm điều kiện `is_renewing`). Máy chủ chặn ở `contract/controller.py:96-97`
  (*Chỉ hợp đồng gia công mới đánh dấu đang gia hạn được*).
- Kịch bản (người Thu mua, đã thấy trên localhost:8083 ở hợp đồng HD00001, hợp đồng thường hết hạn 20/07/2026): biểu mẫu có thêm ô
  *Đang gia hạn* kèm dòng nhắc *Hợp đồng gia công đã quá hạn mà đang làm thủ tục gia hạn*. Bật ô rồi bấm *Lưu*: 422, các sửa khác
  trong lần đó cũng không lưu. Cùng lỗi ở biểu mẫu *Thêm hợp đồng* của Thu mua (không có `supplier_license.write`, máy chủ đặt cờ gia
  công `false`).
- Vì sao chặn: kế hoạch mục 5 *Xong khi* đòi Thu mua không đổi hành vi; Thu mua có 177 hợp đồng trên prod và đây là ô mới hiện trên
  phần lớn số đó mà dùng thì hỏng. Trái luật *không lộ cờ kỹ thuật, chữ dễ hiểu*: ô chỉ có nghĩa với hợp đồng gia công.
- Gợi ý: `showWhen: (v) => Boolean(v.end_date) && v.is_processing === true` cho `is_renewing` (ô `renewal_note` theo đó). Ca hợp đồng
  mới chưa chạm ô gia công (`null`) thì ẩn ô *Đang gia hạn*; muốn đánh dấu thì dùng nút riêng ở chi tiết sau khi lưu. Thêm bài kiểm:
  hợp đồng thường có ngày hết hạn không có ô *Đang gia hạn*.

## 3. Nên sửa

| # | Chỗ | Vấn đề | Gợi ý |
|---|---|---|---|
| N1 | `processor-documents-page.tsx:98` | Nhóm *Giấy pháp lý sản phẩm* gửi `within_days` chỉ khi người dùng chọn *Mốc nhắc*; để mặc định thì bảng chính theo 90 ngày (ô cấu hình gia công) còn nhóm pháp lý theo ngưỡng riêng của pháp lý (mặc định 180). Phase-02 mục 4 ghi *cùng mốc ngày* (N11) | Khi `within` trống thì gửi `data.warn_days` của bảng chính (chờ bảng chính về rồi mới gọi) |
| N2 | `processor-documents-page.tsx:63-70`, `:254` | Sáu ô lọc giữ trong `useState`; bấm một dòng rồi quay về (nút Lùi hoặc đóng khung giấy, `backTo` chỉ là `pathname`) là mất hết lọc, trang về 1. Người phòng Sản xuất xử lý lần lượt từng dòng *Đã hết hạn* sẽ phải bấm lọc lại mỗi lần | Giữ lọc và trang trên URL (`useUrlParamState` như khung CRUD), `backTo` dùng `pathname + search` |
| N3 | `contract-crud.tsx:34-40`, `utils/processor-documents.ts:180`, `utils/license-form.ts:4-5`, `utils/expiry-display.ts:22-28`, `:52` | Mã viết tay trùng bộ sinh tự động: số 7 (có `LEGAL_DOC_TYPE_CODE.PROCESSOR_CONTRACT`), số 9 và 1 (có `SUPPLIER_LICENSE_TYPE_CODE`), mã 1..5 và `=== 3` (có `LEGAL_EXPIRY_STATE_CODE`); nhãn *Còn hạn / Sắp hết hạn / Hết hạn* chép lại từ `CONTRACT_EXPIRY`. Trái luật *không viết tay danh sách trạng thái* | Dùng các hằng `*_CODE` của `@/shared/constants/statuses`; ô *Hạn* lấy ba nhãn từ `CONTRACT_EXPIRY`, chỉ thêm hai lựa chọn lọc riêng (*Đang gia hạn*, *Không có ngày hết hạn*) |
| N4 | `contract-crud.tsx:81` | Ô lọc nhanh *Công ty ký* gọi `/api/companies` không xét quyền; người phòng Sản xuất thiếu `company.read` thấy ô chỉ có *Tất cả công ty ký* (lọc không được, không biết vì sao). Màn hạn thì đã gác (`processor-documents-page.tsx:95`) | Cho `QuickFilter` một điều kiện quyền (hoặc `permission`), ẩn ô khi thiếu `company.read` |
| N5 | `supplier-contracts-table.tsx:169` | Đếm *Có N hợp đồng chưa đánh dấu* lọc `party_code` theo LIKE và không lọc `party_type`, còn đường *Đánh dấu cả N* (`contract_flag_service.py:89`) khớp đúng mã và chỉ bên ký là nhà cung cấp. Mã khác độ dài (NCC001 và NCC0011) hoặc hợp đồng khách hàng trùng mã thì số trên nút khác số đã đánh dấu | Gửi thêm `party_type: 'supplier'` và lọc đúng mã (`party_code__eq` nếu `FILTER_OPS` có, hoặc lọc lại `items` ở trình duyệt khi đếm) |
| N6 | `processor-documents-page.tsx:46-51`, `:233-236` | Người chỉ có `contract.read` (Thu mua) vẫn thấy các lựa chọn *Giấy phép: ...* ở ô *Loại*, chọn vào ra bảng trống; người thiếu `supplier.read` thấy ô *Nơi gia công* rỗng | Ẩn lựa chọn giấy phép khi thiếu `supplier_license.read` (máy chủ trả `sections` sẵn), ẩn ô *Nơi gia công* khi thiếu `supplier.read` |
| N7 | `processor-documents-page.tsx:247` | Bảng gộp tự thêm cột *ID*: hợp đồng số 5 và giấy phép số 5 cùng hiện *5*, người dùng không phân biệt được, cột vô nghĩa ở bảng gộp | `idColumn={false}` |
| N8 | Bài kiểm | Thiếu các ca phase-02 mục 9 đã hứa: dòng nhắc *Đánh dấu cả N* (`UnmarkedProcessingReminder`), ô *Nơi gia công* trên biểu mẫu nhà cung cấp gửi đúng trường, ô lọc mới của màn Hợp đồng và Nhà cung cấp gửi đúng tham số, mục menu *Hạn giấy tờ nơi gia công* hiện theo `supplier_license.read` hoặc `contract.read`. Máy chủ: chưa có ca `license_count` ở `GET /api/suppliers/{sid}` | Thêm vào `supplier-contracts-table.test.tsx`, bài cấu hình nhà cung cấp / hợp đồng, và một ca pytest |

## 4. Ghi nhận nhỏ

- G1. `supplier-licenses-tab.tsx:92`, `license-detail-sheet.tsx:79`: màu chữ cột *Còn lại* của giấy phép đặt cứng 90 ngày; đổi ô cấu
  hình `processor_expiry_warn_days` thì màu lệch nhãn *Tình trạng* (máy chủ tính theo cấu hình). Có thể bỏ `warnDays` và tô theo
  `expiry_state`.
- G2. `processor-documents-page.tsx:241-244`: chọn *Mốc nhắc 30 ngày* thì `warn_days` trả 30, mở lại ô thấy lựa chọn đầu ghi *theo
  cấu hình (30 ngày)* trong khi cấu hình là 90. Lưu riêng số ngày cấu hình từ lần nạp đầu, hoặc ghi *theo cấu hình* không kèm số.
- G3. `processor-documents-page.tsx:98`: nhóm pháp lý nạp tối đa 200 dòng, không phân trang, không báo khi bị cắt. Hiện dữ liệu ít nên
  chưa sao; khi P9 mở nhập giấy thì thêm phân trang.
- G4. Nhóm pháp lý không bấm dòng được, trái câu *bấm dòng mở hồ sơ pháp lý* của phase-02 mục 4. v2 chưa có màn chi tiết hồ sơ pháp
  lý nên chấp nhận được; ghi lại vào phase-02 là để P9.
- G5. Chữ ô lọc nhanh: *Tất cả gia công*, *Tất cả hạn* (do khung ghép *Tất cả* + nhãn ô). Đổi nhãn ô thành *Hợp đồng gia công* và
  *Tình trạng hạn* thì đọc tự nhiên hơn.
- G6. Bấm nút riêng ở chi tiết hợp đồng (vd *Đánh dấu hợp đồng gia công*) làm chi tiết nạp lại và biểu mẫu `reset`, các sửa chưa lưu
  trên biểu mẫu mất mà không hỏi. Chỉ đụng người vừa sửa hợp đồng mình lập vừa bấm nút; có thể tắt nút khi biểu mẫu đang `dirty`.
- G7. Hộp *Đánh dấu đang gia hạn* dùng chung cho hợp đồng mà câu mô tả viết *Giấy đã quá hạn...*; với hợp đồng nên là *Hợp đồng đã
  quá hạn...* (truyền câu vào hộp).

## 5. Điểm đạt

- D16: bảng giấy phép, bảng màn hạn, bảng tab Hợp đồng đều không có cột nút; bấm dòng mở chi tiết; sửa, gia hạn, ngưng, xóa nằm ở chân
  khung chi tiết giấy. Mọi bảng dùng `DataTable`.
- Xếp cột: cột mới *Còn lại* của màn Hợp đồng xếp tại máy chủ theo `end_date` (`sortKey`), khớp giá trị đang hiện; *Hiệu lực* xếp theo
  hạng nhãn gia công ở máy chủ (`sort_expressions.py`). Bảng màn hạn và tab giấy không bật xếp nên không có lỗi *bấm không ăn* hay xếp
  một trang ở trình duyệt.
- Gác quyền khớp máy chủ: ba nút hợp đồng và *Đánh dấu cả N* theo `supplier_license.write`; *Thêm giấy phép* theo `create`; *Sửa / Gia
  hạn / Ngưng dùng / Đánh dấu đang gia hạn* theo `write` và giấy đang dùng; *Xóa* theo `delete` và giấy lẻ; nút *Đánh dấu là nơi gia
  công* chỉ bật, chỉ hiện khi thiếu `supplier.write` (S7); nút *Lưu* hợp đồng theo `can_edit` (S10), có bài kiểm ở `crud-detail-page`.
- Chỉ cảnh báo, không chặn: dải tình trạng ở tab *Giấy phép* chỉ hiện câu từ hàm kiểm, không khóa nút nào.
- Ô *Hợp đồng gia công*: chưa chạm thì gửi `null`, chỉ đoán tích sẵn cho người có `supplier_license.write` (khớp N2 của cụm 1), khớp
  đúng mã, không ghi đè khi người dùng đã bỏ; bỏ cờ gia công thì gửi kèm `is_renewing: false` (G10).
- Màn mới khai đủ chỗ cần: `app-routes.ts`, `query-keys.ts`, mục menu và route ở `production/routes.tsx` (gác `entities`), tiền tố
  `/production` đã có trong `V2_PREFIXES`, `supplier_license` đã có ở `permission-types.ts` và nhóm *Nơi gia công* của
  `permission-groups.ts`; bài `test_dong_bo_giao_dien_v2.py` xanh.
- Không có ô số nào trong các hộp mới (chỉ ngày, chữ, ô tích) nên không cần `number-input.tsx`. Loại giấy lấy từ
  `SUPPLIER_LICENSE_TYPE` sinh tự động. Không emoji, không ký tự cấm.
- Hộp *Thêm giấy phép* lưu xong mở ngay khung chi tiết để đính tệp quét: đúng ba bước của luật thao tác.

## 6. Đóng vai người dùng

- **Người phòng Sản xuất** (Kho sản xuất cộng *Sản xuất — Sửa hợp đồng mình lập*, có `supplier_license.*`): Nhà cung cấp → *Đánh dấu là
  nơi gia công* (đầu trang chi tiết) → tab *Hợp đồng* hiện dòng nhắc *Đánh dấu cả N* → tab *Giấy phép* → *Thêm giấy phép* → khung chi
  tiết đính tệp. Mỗi việc ba bước trở xuống, không rối. Chỗ vướng: chuông hợp đồng bấm không đi (C1); xử lý danh sách ở màn hạn phải lọc
  lại sau mỗi lần mở một dòng (N2); ô *Công ty ký* rỗng nếu chưa được đọc danh mục công ty (N4).
- **Người Thu mua** (`contract.*`, không có `supplier_license`): màn Hợp đồng thêm ba ô lọc và cột *Còn lại*, dùng quen tay; menu có thêm
  *Hạn giấy tờ nơi gia công* (đúng kế hoạch, chỉ thấy phần hợp đồng). Chỗ vướng: ô *Đang gia hạn* trên hợp đồng thường lưu ra 422 (C2);
  ô *Loại* ở màn hạn có lựa chọn giấy phép luôn ra trống (N6).
- Trình duyệt: localhost:8083 chạy đúng `102119b99`, đã xem màn Hợp đồng (danh sách, lọc *Hết hạn*, chi tiết HD00001) và màn hạn (bốn ô
  số, sáu ô lọc, hai bảng). DB local chưa có dòng quyền `supplier_license` nào (seed chưa chạy lại sau migration `procgc818`) nên tài
  khoản quản trị chỉ xem được vai Thu mua; vai phòng Sản xuất rà bằng mã và bài kiểm. Không lưu, không đổi gì.

## 7. Kết quả cổng kiểm

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` (cả cây) | 0 lỗi |
| `npm run lint` (cả cây) | 0 lỗi, 30 cảnh báo (đều ngoài phần CR này); `eslint src/modules/production src/shared/crud` không cảnh báo |
| `vitest run src/modules/production src/shared/crud src/shared/notifications` | 25 tệp, 181 bài đạt |
| `pytest test_dong_bo_giao_dien_v2.py test_hop_dong_giay_phep_gia_cong_cr818.py` | 80 đạt |
| `ruff check app/modules/contract app/modules/supplier app/modules/processor_check` | 0 lỗi |
