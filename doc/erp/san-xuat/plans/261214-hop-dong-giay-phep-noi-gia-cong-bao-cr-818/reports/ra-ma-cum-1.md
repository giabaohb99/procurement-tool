# Rà mã cụm 1 (máy chủ): hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: commit chính `b074a985a` và merge `905998258` trên `erp-v2`, đối chiếu [plan.md](../plan.md) bản 0.6,
[phase-01](../phase-01-du-lieu.md), [phase-03](../phase-03-kiem-thu.md), [báo cáo rà kế hoạch](ra-ke-hoach.md) và luật 6 đến 8 của
`.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md`. Số dòng dưới đây là của `905998258`.

## 1. Cách rà

- Đọc toàn bộ mã mới (`processor_check/`, `supplier_license_codes.py`, migration `procgc818`, script demo) và phần sửa ở `contract/`,
  `alert/`, `seed.py`, bảy sổ khóa quyền; so `_drop_processor_contract_docs` từng nhánh với `legal_name/legal_check._assemble`.
- Chạy bài kiểm trên bản sao `git archive 905998258` trong container riêng (SQLite, `--timeout=120`): tệp cr818, cr819, b02, cr117,
  cr744, cr118, erp_read cr211, sáu bài canh (b07, bất biến, đồng bộ v2, cr358, cr538, đường vòng), ba bài đếm ENTITIES.
- Migration trên MySQL 8.0 tạm (chép cấu trúc DB local bằng `mysqldump --no-data` cộng dữ liệu `tab_contract`, `tab_supplier`; DB local
  chỉ đọc): lùi, nâng, lùi, nâng; so model với cấu trúc thật bằng `alembic compare_metadata`; gia hạn đồng thời hai luồng (K12); khóa
  ngoài RESTRICT (K14).
- Viết 12 bài tái hiện riêng (không đưa vào repo). Xong đã xóa container, mạng, thư mục tạm.

## 2. Kết quả cổng kiểm

| Cổng | Kết quả |
|---|---|
| Tệp `test_hop_dong_giay_phep_gia_cong_cr818.py` | 60 đạt, 1 bỏ qua (K21, xem N6) |
| cr819, b02, cr117, cr744, cr118, cr211, b07, bất biến, đồng bộ v2, cr358, p5, p6 | Xanh |
| cr538 (2 bài), đường vòng a1 | Đỏ **có sẵn, không do CR này**: thiếu khai `stock.*`, `purchase_order.DeliveryBase`, `goods_receipt`, `db.get` ở `stock/controller.py` (Kho) |
| p4 `test_action_matrix_is_per_verb` | Đỏ do môi trường: cần khóa tên MySQL `db` (định mức), container cô lập không có |
| ruff các tệp mới, `contract/`, `alert/` | 0 lỗi. `ruff check app` còn 2 lỗi ở `stock/` (không do CR này); `seed.py` nằm trong `extend-exclude` |
| Migration MySQL lùi, nâng, lùi, nâng | Đạt; 179 hợp đồng giữ `is_processing = 0` sau mỗi lần nâng (không tích sẵn); `alembic heads` một đầu `procgc818` |
| Model khớp migration | Không thiếu cột, không thiếu chỉ mục; chỉ lệch hình thức `server_default` (chuỗi rỗng, `now()`) như mọi bảng khác |
| K12 hai người gia hạn cùng lúc (MySQL) | Một 201, một 409; đúng một giấy thay |
| K14 khóa ngoài (MySQL) | `DELETE tab_supplier` còn giấy: lỗi 1451; `count_references` báo trước |

## 3. Lỗi chặn

### C1. Người có hai vai Sản xuất dời được hợp đồng mình lập sang công ty khác

- Chỗ: `backend/app/modules/contract/controller.py:253-257` (kiểm lại sau khi sửa chỉ hỏi phạm vi `write`), kết hợp vai mới
  `processing_contract_owner` (`seed.py`, `contract` write phạm vi `own`).
- Tái hiện: người có vai `contract` read, create phạm vi công ty A và vai `contract` write phạm vi `own`. `POST /api/contracts` công ty B:
  403 (đúng). `POST` công ty A rồi `PATCH /api/contracts/{id}` thân `{"company_id": <B>}`: **200**; sau đó `GET` chính hợp đồng đó: 403.
- Vì sao chặn: lỗ đúng loại bao-CR-819 vừa bịt (G8 vòng 3) mở lại qua vai mới của CR này. Phòng Sản xuất công ty A thực chất tạo được
  hợp đồng đứng tên công ty B (vượt phạm vi `create`), rồi mất dấu luôn hợp đồng đó; Thu mua công ty B thấy hợp đồng lạ. Kế hoạch
  (phase-01 mục 7) ghi *tạo hợp đồng trong công ty mình; sửa chỉ hợp đồng mình lập*.
- Đề xuất sửa: trong `update_`, sau `db.flush()` hỏi thêm `apply_scope(..., "contract", user, profile, "read")` trên giá trị mới (hoặc
  `create` khi `company_id` đổi); lọt ra ngoài thì rollback, 403 *Ngoài phạm vi được phép sửa hợp đồng*. Thu mua phạm vi `all` hay
  `company` không đổi hành vi (đọc và ghi cùng phạm vi). Thêm một ca vào bài cr818 dựng đúng hai vai trò seed (xem N7).

## 4. Nên sửa

### N1. Danh sách hợp đồng: nhãn `expiry` cũ và lọc `expiry` lệch nhau ở dòng gia công

- Chỗ: `contract/controller.py:113` (`expiry` vẫn theo mốc 30), `:162` (lọc theo mốc 90 cho dòng gia công).
- Tái hiện: hợp đồng gia công còn 60 ngày; `GET /api/contracts?expiry=expiring_soon` trả dòng đó với `expiry = "valid"`,
  `expiry_label = "Còn hạn"`, `processor_expiry_label = "Sắp hết hạn"`.
- Ảnh hưởng: giao diện cũ `thumua` (prod, `frontend/src/config/cruds.tsx` cột *Hết hạn* đọc `r.expiry`) và v2 trước cụm 2 lọc *Sắp hết
  hạn* ra dòng mang nhãn *Còn hạn*; trái luật 8 (*xếp, lọc theo đúng giá trị đang hiện*) và trái N1 của kế hoạch. Chưa có dòng gia công
  trên prod nên chưa ai gặp; sẽ gặp ngay khi phòng đánh dấu.
- Đề xuất: cho `expiry` (và `expiry_label`) của dòng `is_processing` tính theo cùng nhánh 90 ngày (map `SOON` → `expiring_soon`,
  `EXPIRED`/`RENEWING` → `expired`, `NO_DATE` → `no_end`), dòng thường giữ nguyên; hoặc ghi rõ vào plan mục 4 là chấp nhận lệch ở `thumua`.

### N2. Tạo hợp đồng tự bật cờ gia công cả khi người tạo là Thu mua trên giao diện cũ

- Chỗ: `contract/controller.py:205-208`.
- Tái hiện: nhà cung cấp có `is_processor = 1`; Thu mua tạo hợp đồng mua nguyên liệu với chính nhà đó trên `thumua` (không gửi
  `is_processing`): hợp đồng thành gia công, chuông nhắc từ 90 ngày, lọc theo mốc 90, hàm kiểm coi đó là hợp đồng gia công.
- Ảnh hưởng: Thu mua không thấy và không bỏ được cờ trên giao diện cũ (đóng băng); nơi gia công cũng bán nguyên liệu thì hợp đồng mua bị
  tính nhầm. Plan chọn tự đặt, nhưng giả định giao diện có ô (chỉ có ở v2 cụm 2).
- Đề xuất: chỉ tự đặt khi người tạo có `supplier_license.write` (phòng Sản xuất), còn lại mặc định `false`; hoặc giữ và ghi vào bài HDSD
  Thu mua kèm cách bỏ cờ.

### N3. Màn hạn gộp xếp giảm dần đưa ô trống lên đầu

- Chỗ: `processor_check/due_service.py:151` (`reverse=(sort_dir == "desc")` đảo luôn khóa *ô trống cuối*).
- Tái hiện: ba giấy (không ngày, còn 10 ngày, quá 10 ngày); `GET /api/processor-documents/due?sort_dir=desc` trả `[None, ...]`.
- Đề xuất: tách khóa trống ra khỏi chiều xếp (xếp hai nhóm riêng, hoặc đảo dấu ngày thay vì `reverse`), khóa phụ `id` giữ cố định. Thêm
  K17 (đang thiếu, N6) để canh.

### N4. Gửi `renewal_note: null` ở `PATCH /api/contracts/{cid}` là 500

- Chỗ: `contract/controller.py:240-243` (vòng `setattr` chỉ bỏ `None` của hai cờ, không bỏ `renewal_note`).
- Tái hiện: hợp đồng gia công đang gia hạn; `PATCH` thân `{"renewal_note": null}` → `IntegrityError` NOT NULL (SQLite và MySQL).
- Đề xuất: thêm `renewal_note` vào bộ bỏ `None` (hoặc đổi `None` thành `""`). Cột cũ `note` cùng khuôn là lỗi có sẵn, ngoài CR.

### N5. Hàm kiểm lộ ghi chú gia hạn của hợp đồng ngoài phạm vi xem

- Chỗ: `processor_check/check_service.py:163` cộng `:171`.
- Tái hiện: người chỉ có `supplier.read`; hợp đồng công ty B đang gia hạn, ghi chú *Ghi chú nội bộ ABC*; `check_processor` trả câu
  *Hợp đồng gia công (ngoài phạm vi xem) đã hết hạn ngày ..., đang gia hạn (Ghi chú nội bộ ABC)*.
- Đề xuất: chỉ nối `renewal_note` khi `c.id in visible` (N6 của kế hoạch che mã hợp đồng; ghi chú tự do còn lộ nhiều hơn mã).

### N6. Bài kiểm thiếu so với phase-03, một bài luôn bỏ qua

- K21 (`test_hop_dong_giay_phep_gia_cong_cr818.py:546-557`) dò tệp JSON ở `/app/doc/...`; container `api` không gắn `doc/`
  (`docker-compose.yml`), nên bài **luôn** `skip` khi chạy theo nếp chung. Đề xuất: thêm ứng viên `/repo/doc/...` hoặc chép một bản JSON
  nhỏ vào `test/backend/`.
- Phase-03 ghi S mà chưa có bài: K04 (độ dài 256 ký tự), K09 (ô cấu hình trống, 0, `abc`, 5000), K15 (tải tệp giấy phép thiếu quyền; em
  thử tay: 403 đúng), K16 (màn hạn với người chỉ có `contract.read` công ty A), K17 (xếp ô trống cuối, phân trang không lặp; sẽ bắt
  được N3), C14 (`on_date` quá khứ).
- Ca M (K01, K11, K12, K14) không có tệp `_mysql`; em chạy tay trên MySQL tạm đều đạt (mục 2).
- Không có bài canh model khớp migration cho `tab_supplier_license` và ba cột `tab_contract` (khuôn
  `test_cot_model_khop_migration_kho_cr810.py`); em so tay đã khớp, nên thêm để chặn lỗi cùng loại vừa xảy ra ở Kho.

### N7. Bài `can_edit` không dựng bằng vai trò seed

- Chỗ: `test_hop_dong_giay_phep_gia_cong_cr818.py:121-138` tự `grant` hai dòng quyền; phase-03 K33 dặn *dựng bằng đúng hai vai trò seed
  `stock_coordinator` + `processing_contract_owner` (đọc từ `STD_ROLES`)*.
- Đề xuất: đọc `STD_ROLES` để cấp, thêm ca C1 (đổi `company_id`) và ca *chỉ có vai Kho thì không sửa được kể cả hợp đồng mình lập*.

## 5. Ghi nhận

| # | Chỗ | Nội dung | Đề xuất |
|---|---|---|---|
| G1 | `contract_flag_service.py:45-60` | Một lần gọi `processing-flags` gửi cả `end_date` và `is_processing: false` thì đổi ngày hết hạn rồi bỏ cờ luôn (thử: 200, hợp đồng thường mang ngày mới). Cùng chuỗi đi được bằng ba lần gọi (mark, ngày, bỏ cờ), nên đây là đánh đổi A1 đã chọn (V3.1), nhật ký có ghi | Cân nhắc từ chối `end_date` cùng `is_processing: false` trong một thân |
| G2 | `license_controller.py:107` | `mark` không có thân nên gửi thân lạ vẫn 200 (bỏ qua, không đọc). Không lỗ | Không cần sửa |
| G3 | `contract_flag_service.py:208-221` | `mark` chỉ ghi một dòng nhật ký ở nhà cung cấp, từng hợp đồng không có dòng *đánh dấu gia công* | Ghi thêm nhật ký từng hợp đồng nếu Thu mua cần lần vết |
| G4 | `alert/controller.py:123` | Chuông vẫn báo hợp đồng gia công đã hủy hoặc đánh dấu hết hiệu lực (khối cũ chỉ bỏ `liquidated`), trong khi màn hạn bỏ `liquidated`, `cancelled` | Nhánh gia công bỏ thêm `cancelled` cho khớp màn hạn |
| G5 | `check_service.py:137-142` | Chọn hợp đồng tốt nhất xếp *thiếu ngày* sau *sắp hết*: nơi có một hợp đồng không thời hạn và một hợp đồng sắp hết thì báo *sắp hết hạn* | Giữ (đúng thứ tự kế hoạch), ghi vào HDSD |
| G6 | `license_service.py:205` | Xóa giấy ghi nhật ký hành động `delete` trên entity `supplier`; lịch sử nhà cung cấp có thể đọc như *xóa nhà cung cấp* | Kiểm câu hiện ở màn lịch sử ở cụm 2 |
| G7 | `scripts/seed_demo_processor_docs.py:147-148` | `--remove` xóa cứng hợp đồng `DEMO` mà không dọn dây tệp đính kèm của hợp đồng | Dọn `FileLink` entity `contract` (chỉ dev) |
| G8 | `seed_demo_processor_docs.py:21` | Hằng `PROD_DB_NAME = "procurement"` chỉ là lớp phụ; lớp chính là danh sách trắng `APP_ENV`, đã kiểm: prod `APP_ENV=prod` và `DEV_MODE=false` nên bị chặn cho cả `--apply`, `--remove`, cả chạy thử. Chỉ lách được bằng cố ý đặt `-e APP_ENV=dev` trên máy prod | Không cần sửa |
| G9 | `due_service.py` | Số truy vấn cố định (hai quyền có bộ đệm, hợp đồng, giấy phép, tên nhà cung cấp, tên công ty), không bài đếm | Thêm bài đếm khi viết K16, K17 |
| G10 | Cụm 2 | Bỏ cờ gia công trên biểu mẫu v2 mà biểu mẫu vẫn gửi `is_renewing: true` đã nạp sẵn sẽ nhận 422 *Chỉ hợp đồng gia công mới đánh dấu đang gia hạn được* | Giao diện gửi `is_renewing: false` khi bỏ cờ |

## 6. Trả lời từng điểm được giao

1. **Quyền và phạm vi.** `supplier_license` khai đủ bảy sổ (ENTITIES và nhãn, `SCOPE_FIELDS` PUBLIC, không khai `entity_models` vì
   PUBLIC, `STD_ROLES`, `permission-types.ts` và `permission-groups.ts`, không mã hành động mới, cr538 thêm `processor_check`); gắn
   PUBLIC hợp lý vì giấy là hồ sơ nhà cung cấp (cũng PUBLIC), giấu bằng quyền, tệp quét riêng tư hai lớp (thử: thiếu quyền 403). Người
   có cả hai vai **không** sửa được hợp đồng người khác lập (403), nhưng dời được hợp đồng mình lập sang công ty khác (C1). `can_edit`
   cùng điều kiện với `_in_scope(..., "write")`. Ba đường riêng: schema `extra="forbid"`, gửi `name`/`title`, `company_id`, `signed`,
   `party_code` là 422, `end_date` khi chưa có cờ là 422; `mark` lọc phạm vi ngay trong câu UPDATE (đã in câu SQL: `company_id` nằm
   trong WHERE của UPDATE, không truy vấn con trên `tab_contract` nên MySQL chạy được); `processor-flag` chỉ bật (gửi `false` 422, gửi kèm
   `tax_code` 422).
2. **Thu mua prod.** Hợp đồng thường: lọc và xếp *Hiệu lực* giữ đúng luật 30 ngày, bài cr744, b02, cr117 xanh. `contract_list_by_expiry`
   dùng `_filter_expiry` riêng, CR không đụng nên không đổi. `erp_read` gọi `list_`: tham số cũ cho dòng thường không đổi, `company_id`
   không nằm trong bộ lọc của công cụ; dòng gia công đổi theo mốc 90 là có chủ ý (plan mục 4). PATCH cũ gộp với bao-CR-819: kiểm phạm vi
   sau khi sửa còn nguyên, cr819 xanh. Tự quyết 5 không làm hỏng luồng Thu mua (giao diện Thu mua không gửi `is_renewing`). Tự đặt cờ khi
   tạo: có thể làm Thu mua bất ngờ trên `thumua` (N2); nhãn và lọc lệch ở dòng gia công (N1).
3. **Migration.** Lùi, nâng, lùi, nâng trên MySQL đạt; không tích sẵn; model khớp migration (mục 2). Thiếu bài canh tự động (N6).
4. **Hàm kiểm.** `_drop_processor_contract_docs` khớp năm nhánh của `_assemble` (nhánh 1 bỏ điều kiện `name_id is None` là tương đương vì
   mã chưa gắn tên thì không có hồ sơ; khóa `min (state, record_no)`; câu giấy xấu nhất chép đúng khóa `max`, tiền tố *Giấy*, bốn mẫu câu).
   Người thiếu `legal_name.read` chỉ nhận nhãn, `ref` trống. Nơi được phép theo cổng `bom.read` hoặc `legal_name.read`. C24 gọi đúng hàm
   thật với `drop_types` rỗng, phủ nhãn 1, 4 đến 7 và năm nhánh. Còn lộ ghi chú gia hạn (N5).
5. **Giấy phép.** CRUD, gia hạn (`replaces_id`, khóa dòng, khóa duy nhất là lưới cuối, thử đồng thời đạt), ngưng, xóa (chặn giấy trong chuỗi
   gia hạn, dọn dây tệp), khóa ngoài RESTRICT và SET NULL đúng.
6. **Màn hạn và chuông.** Phạm vi hợp đồng qua `apply_scope`, giấy phép theo quyền; số truy vấn cố định. Lỗi xếp giảm (N3), chuông báo
   hợp đồng đã hủy (G4).
7. **Script demo.** Danh sách trắng, `--db` khớp, áp cho cả `--apply` và `--remove` và chạy thử; không lách được trừ khi cố ý đổi biến
   môi trường (G8). Bài K21 luôn bỏ qua (N6).
8. **Năm tự quyết của Agent 5.** `_SYS_ENTITIES`: **đúng** (cùng nếp `bom`, `legal_name`; Quản lý thu mua không tự nhận khóa của phòng
   Sản xuất). `contract_no_end` mức thông tin: **đúng** (hợp đồng thiếu ngày ở Thu mua thường là không thời hạn; ghi thứ tự chọn ở G5).
   `contract_company_unknown`: **đúng** (có sẵn trong quyết 9, N7). Màn hạn bỏ hợp đồng đã thanh lý, hủy: **đúng** (khớp quyết 10), nên
   kéo chuông theo (G4). Luật đang gia hạn ở PATCH cũ: **đúng**, không hỏng luồng Thu mua; sửa kèm N4 và lưu ý G10 cho cụm 2.
9. **Cổng kiểm.** 61 bài mới: 60 đạt, 1 luôn bỏ qua; bài canh xanh, các đỏ còn lại có sẵn ở Kho hoặc do môi trường; ruff tệp mới 0 lỗi.

Kết luận: **trả lại** (một lỗi chặn C1; sửa C1 kèm bài kiểm là nhận được, các điểm nên sửa làm trước khi lên prod).
