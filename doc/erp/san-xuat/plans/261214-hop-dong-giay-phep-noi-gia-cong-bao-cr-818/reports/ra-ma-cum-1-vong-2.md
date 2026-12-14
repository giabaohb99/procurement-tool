# Rà mã cụm 1 vòng 2: hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập vòng 2 | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: commit sửa `aa6384f97` (theo [báo cáo vòng 1](ra-ma-cum-1.md)), đầu `erp-v2` là merge `102119b99`. Số dòng dưới đây là
của `102119b99`.

## 1. Kết luận

**ĐƯỢC NHẬN.** Lỗi chặn C1 của vòng 1 đã bịt đúng kịch bản (hai vai trò seed), có bài kiểm đỏ khi gỡ bản vá. Các điểm N1 đến N7, G4,
G10 đều đã làm. Không có lỗi chặn mới. Còn một đường vòng hẹp cùng họ C1 (mục 4, M1) chỉ mở khi quản trị cấp thêm một vai trò
**không có trong seed** (đọc hợp đồng toàn bộ); nên sửa trước đợt prod, không chặn nhận cụm 1.

## 2. Cách rà

- Đọc `git show aa6384f97` (13 tệp) và mã quanh chỗ sửa ở `102119b99`: `contract/controller.py`, `contract/sort_expressions.py`,
  `core/scoping.py` (cách hợp grant, `_own_companies`), `seed.py` (vai trò có `contract`), `processor_check/*`, `alert/controller.py`,
  `frontend-v2/.../processing-contract-field.tsx`, `contract-crud.tsx`.
- Cây git chung đang ở `79be594d8` (chưa có bản vá), nên chạy kiểm trên bản sao `git archive 102119b99` ở thư mục tạm, container riêng
  dựng từ ảnh `procurement-tool-api` / `procurement-tool-erp` (SQLite của bộ kiểm, không chạm DB thật, không đọc `.env`).
- Kiểm bài kiểm có thật sự kiểm luật: dựng bản *gỡ vá* (bốn tệp máy chủ `alert/controller.py`, `contract/controller.py`,
  `check_service.py`, `due_service.py` trả về bản trước `aa6384f97`, phần còn lại giữ `102119b99`) rồi chạy bài kiểm mới trên đó.
- Viết 8 bài thăm dò riêng (P1 đến P8, không đưa vào repo). Xong đã xóa container, thư mục tạm.

## 3. Từng mục vòng 1

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 đổi `company_id` hợp đồng mình lập | **Đạt** | `contract/controller.py:268-275` hỏi phạm vi `write` rồi `read` trên giá trị mới, lọt thì rollback, 403. Bài `test_c1_seed_roles_cannot_move_own_contract_to_other_company` dựng bằng `STD_ROLES` thật: đỏ trên bản gỡ vá, xanh trên bản vá. Thăm dò thêm: đổi sang `company_id = 0` là 403 (P2); gửi `created_by`, `id`, `is_deleted` trong thân PATCH bị bỏ qua, chủ hợp đồng không đổi (P3, `ContractUpdate` không khai các trường đó). `SCOPE_FIELDS["contract"]` chỉ có `company` và `owner` (không `supplier_id`, không phòng ban), nên không còn trường nào khác đổi được phạm vi. Ba đường riêng của phòng (`processing-flags`, `mark`, `processor-flag`) không đổi ở commit này, vẫn cấm `company_id`. Còn đường vòng hẹp M1 (mục 4) |
| N1 nhãn `expiry` dòng gia công | **Đạt** (còn lệch nhỏ M2) | `_PROCESSOR_TO_EXPIRY` (`controller.py:109`) suy `expiry` từ tình trạng gia công; dòng thường vẫn `expiry_state` (mốc 30) nên `thumua` không đổi với hợp đồng thường. Bài `test_n1_...` đỏ trên bản gỡ vá |
| N2 tự đặt cờ chỉ khi có `supplier_license.write` | **Đạt** | Máy chủ `controller.py:216-219`; giao diện `processing-contract-field.tsx` không tra cứu, không đoán khi thiếu quyền, câu gợi ý đổi theo. Bài `test_create_sets_...` (Thu mua `a2` tạo với nơi gia công: `false`; gửi rõ `true`: `true`) đỏ trên bản gỡ vá; vitest *without supplier_license.write it never guesses* xanh. Thăm dò P5: vai `_CONTRACT_CRUD` của Thu mua tạo hợp đồng với nơi gia công nhận `is_processing = false` |
| N3 xếp giảm ô trống cuối, khóa phụ `id` | **Đạt** | `due_service.sort_rows` xếp tăng đủ khóa rồi xếp ổn định theo cột chính, dồn ô trống xuống cuối. K17 đỏ trên bản gỡ vá (`[None, None, 10, 10, -10]`). Thăm dò P7: hai giấy cùng ngày, xếp giảm vẫn `id` tăng; bốn cột xếp, hai chiều đều 200 |
| N4 `renewal_note: null` | **Đạt** | `controller.py:255-256` đổi thành chuỗi rỗng. Bài `test_n4_...` trên bản gỡ vá ra `IntegrityError NOT NULL`, bản vá xanh. Cột `note: null` vẫn 500 như vòng 1 đã ghi (lỗi có sẵn, ngoài CR) |
| N5 không lộ ghi chú gia hạn | **Đạt** | `check_service.py:164` chỉ nối khi `c.id in visible`. Bài c06/c07 thêm ca người không đọc hợp đồng: đỏ trên bản gỡ vá |
| N6 bài kiểm thiếu | **Đạt** | K04, K09 (6 giá trị), K15, K16, K17, C14 có mặt và xanh. K21 dùng bản chép `test/backend/data/...json`, không còn bỏ qua (77 đạt, 0 bỏ qua); bản chép trùng khớp bản gốc ở `doc/` (đã so). K15, K16, C14, K04, K09 canh hành vi có sẵn nên xanh cả trên bản gỡ vá, đúng bản chất |
| N6 bài canh model khớp migration | **Đạt** | `test_cot_model_khop_migration_gia_cong_cr818.py` chạy `upgrade()` thật trên SQLite (hai lần) và so tập cột hai bảng; thêm cột ở model mà quên migration thì đỏ |
| N7 `can_edit` bằng vai seed | **Đạt** | `_grant_seed_role` đọc `STD_ROLES`; K33 (mình lập sửa được, người khác lập thì không) và ca *chỉ vai Kho thì không sửa được kể cả hợp đồng mình lập* |
| G4 chuông bỏ hợp đồng gia công đã hủy | **Đạt** | `alert/controller.py:124-126`; bài `test_k_alerts_...` có ca hủy gia công (không báo) và hủy thường (vẫn báo như cũ), đỏ trên bản gỡ vá |
| G10 bỏ tích gửi `is_renewing: false` | **Đạt** (thiếu bài kiểm, M4) | `contract-crud.tsx:113-114` `buildPayload`. Thăm dò P8: thân `{is_processing:false, is_renewing:false, renewal_note:""}` vào hợp đồng gia công đang gia hạn: 200 |
| Thu mua prod (`frontend/` v1) | **Không đổi với hợp đồng thường** | Commit không chạm `frontend/`. Dòng thường: `expiry` theo mốc 30 như cũ; tạo hợp đồng không tự gắn cờ (giống trước CR-818); PATCH hỏi thêm phạm vi đọc nhưng mọi vai Thu mua seed (`_CONTRACT_CRUD`, `_CONTRACT_READ`, `pur_manager`) có đọc và ghi cùng một dòng quyền nên không đổi (P5: sửa trong A 200, đổi sang B 403 như cr819). Chỉ dòng gia công đổi nhãn theo ngưỡng 90 (có chủ ý, N1) |

Kiểm *gỡ vá thì đỏ*: trên bản gỡ vá, đúng 7 bài đỏ (`create_sets_processing`, `c1`, `n1`, `n4`, `c06_c07`, `k_alerts`, `k17`), 14 bài
canh hành vi có sẵn vẫn xanh. Mỗi mục sửa có ít nhất một bài bắt được.

## 4. Lỗi chặn mới

Không có.

## 5. Lỗi nhỏ và nên sửa

### M1. Đường vòng hẹp cùng họ C1: đọc rộng hơn lập thì vẫn dời được hợp đồng sang công ty khác (nên sửa trước prod)

- Chỗ: `backend/app/modules/contract/controller.py:268-275`.
- Kịch bản (P1): người có hai vai seed `stock_coordinator` + `processing_contract_owner`, thêm một vai tự dựng chỉ `contract` read phạm vi
  `all` (vd vai xem báo cáo). `POST` công ty B: 403 (đúng). `POST` công ty A rồi `PATCH {"company_id": B}`: **200**, hợp đồng thành của B.
  Lần này người đó còn thấy hợp đồng (không mất dấu), nhưng vẫn là lập hợp đồng đứng tên B ngoài phạm vi `create`, trái phase-01 mục 7
  *tạo hợp đồng trong công ty mình*.
- Vì sao không chặn: seed không có vai nào đọc hợp đồng rộng hơn công ty ngoài `pur_manager` (mà vai này có sẵn ghi `all`, dời được là
  đúng quyền). Chỉ mở khi quản trị tự cấp thêm vai đọc rộng.
- Gợi ý: khi `"company_id" in sent` và giá trị khác cũ, hỏi thêm `apply_scope(..., "create")` trên giá trị mới (vòng 1 đã nêu phương án
  này). Thu mua seed có `create` cùng dòng với `write` nên không đổi hành vi. Thêm một ca vào bài C1 cấp thêm vai đọc `all`.

### M2. Nhãn cũ *Hết hạn* của dòng gia công đang gia hạn không ra ở lọc `expiry=expired`

- Chỗ: `controller.py:109` ánh `RENEWING` thành `expired`; `sort_expressions.py:45-57` lọc `expired` chỉ lấy `EXPIRED` cho dòng gia công.
- Kịch bản (P6): hợp đồng gia công quá hạn 5 ngày, đang gia hạn. Danh sách trả `expiry = "expired"`, nhãn *Hết hạn*; `GET
  /api/contracts?expiry=expired` trả rỗng. Trên `thumua` (chỉ có ba lựa chọn lọc) dòng hiện *Hết hạn* nhưng lọc *Hết hạn* không ra.
- Gợi ý: hoặc ghi rõ vào plan mục 4 là chấp nhận (dòng này chỉ tìm được bằng lọc `renewing` của v2), hoặc cho `expired` của dòng gia công
  gồm cả `RENEWING` khi gọi từ giao diện cũ. Chưa có dòng gia công trên prod nên chưa ai gặp.

### M3. Bài K21 không canh bản chép khi chạy trong container `api`

- Chỗ: `test_hop_dong_giay_phep_gia_cong_cr818.py:713` dò `parents[2]/doc/...` và `/app/doc/...`; trong container cả hai là `/app/doc`
  (không gắn). Container có gắn `/repo` (chỉ đọc) nhưng bài không dò. Kết quả: chạy theo nếp chung thì bước *bản chép phải trùng bản gốc*
  không bao giờ chạy; chỉ chạy khi gọi pytest trên máy thật.
- Gợi ý: thêm `Path("/repo") / rel` vào danh sách dò.

### M4. G10 chưa có bài kiểm

- `buildPayload` của `CONTRACT_CRUD_CONFIG` (`contract-crud.tsx:113`) không có bài vitest. Gợi ý một bài ba dòng: `is_processing: false`
  thì thân có `is_renewing: false`, `renewal_note: ''`; `true` hoặc `null` thì giữ nguyên.

### M5. Ghi nhận, không cần sửa

- Người **chỉ** có vai `processing_contract_owner` (không kèm vai Kho) nay không sửa được kể cả hợp đồng mình lập (P4: 403, trước bản vá là
  200) vì thiếu `contract.read`. Đúng mô tả vai *gán kèm vai trò Kho sản xuất*; nên ghi một câu vào HDSD phân quyền.
- Tài khoản quản trị có mọi khóa (kể cả `supplier_license.write`) nên tạo hợp đồng trên `thumua` với nơi gia công vẫn được tự gắn cờ.
  Chấp nhận được.
- Chưa có bài đếm số truy vấn màn hạn (G9 vòng 1), không đổi so với vòng 1.

## 6. Kết quả chạy kiểm

| Cổng | Kết quả |
|---|---|
| `test_hop_dong_giay_phep_gia_cong_cr818.py` + `test_cot_model_khop_migration_gia_cong_cr818.py` (bản `102119b99`) | **77 đạt**, 0 bỏ qua, 0 đỏ |
| cr819, b02, cr117, cr118, sắp xếp hợp đồng cr744, b07, đồng bộ giao diện v2 | **84 đạt** |
| Bài kiểm mới trên bản gỡ vá | 7 đỏ đúng mục sửa, 14 xanh (bài canh hành vi có sẵn) |
| 8 bài thăm dò P1 đến P8 | Chạy xong; P1 ra M1, P6 ra M2, còn lại khớp mong đợi |
| vitest `src/modules/production` (11 tệp) | **65 đạt** |
| `tsc --noEmit` frontend-v2 | Hai lỗi `cmdk` không tìm thấy (thiếu gói trong ảnh dựng sẵn, ngoài CR); không lỗi nào ở `production/` |
| ruff các tệp máy chủ và bài kiểm đã sửa | 0 lỗi |
