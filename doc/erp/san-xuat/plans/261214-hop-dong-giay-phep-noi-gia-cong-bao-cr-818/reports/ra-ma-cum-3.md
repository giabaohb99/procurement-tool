# Rà mã cụm 3 (nhập Excel): hợp đồng gia công và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập (giao qua A1 Điều phối) | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: phần cụm 3 trong commit `bab7632f4` (`backend/app/modules/processor_check/import_service.py`, sửa khung
`import_tool/controller.py`, `service.py`, `tasks.py`, `model.py`, nút `processor-import-button.tsx` ở màn Hợp đồng và màn hạn,
`import-meta.ts`, `test/backend/test_nhap_excel_gia_cong_cr818.py` 21 bài), trên `erp-v2` đầu `778664861`. Đối chiếu
[plan.md](../plan.md) (quyết 14, 15, 16), [phase-01](../phase-01-du-lieu.md) mục 9.1, [phase-02](../phase-02-man-hinh.md) mục 7,
[phase-03](../phase-03-kiem-thu.md) K21 đến K27, K36, và đường riêng `PATCH /api/contracts/{cid}/processing-flags`
(`processor_check/contract_flag_service.py`) là lối ghi cùng bốn cột. Số dòng dưới đây là của `778664861`.

## 1. Kết luận

**TRẢ LẠI.** Hai lỗi chặn, cùng một gốc và cùng một chỗ sửa nhỏ: nhánh *mã đã có* của bộ nhập (`_mark_existing_contract`) ghi
`end_date` mà không giữ hai luật mà đường riêng của phòng đang giữ cho cùng bốn cột. Phần phạm vi dữ liệu (họ lỗi bao-CR-819 / C1 / M1)
làm đúng: dòng mới kiểm phạm vi lập trên giá trị mới sau `flush`, dòng trùng mã kiểm `supplier_license.write` cộng phạm vi đọc,
không đổi công ty; ghi thật từ bản chạy thử chạy theo quyền NGƯỜI GHI; hoàn tác kiểm phạm vi người bấm. Hoàn tác khôi phục đúng, hai
lô chồng nhau xử lý đúng. Cổng kiểm xanh.

## 2. Lỗi chặn

### C1. Gia hạn bằng Excel không bỏ cờ *đang gia hạn*: lần hết hạn sau bị che thành vàng

- Chỗ: `backend/app/modules/processor_check/import_service.py:287-295`. Đường riêng làm khác ở
  `processor_check/contract_flag_service.py:45-57` (ghi ngày hết hạn mới thì `is_renewing = False` trừ khi thân gửi rõ).
- Kịch bản (đã chạy, SQLite và MySQL): hợp đồng gia công `end_date = 2026-11-01`, `is_renewing = 1`, ghi chú *đang ký lại*. Phòng
  ký lại xong, nhập Excel dòng cùng mã, *Ngày hết hạn* `01/01/2029`, để trống *Đang gia hạn* (mẫu hướng dẫn ghi *bỏ trống thì giữ như
  cũ*). Kết quả: `end_date = 2029-01-01`, `is_renewing` vẫn `1`, ghi chú vẫn *dang ky lai*. Tới 2029 hợp đồng hết hạn thật,
  `compute_contract_expiry_state` trả `RENEWING` (nhãn vàng *Hết hạn, đang gia hạn*), lọc `expiry=renewing` ra dòng này, trong khi
  đúng phải là *Hết hạn* đỏ. Màn chi tiết vẫn hiện ô *Đang gia hạn* bật với ghi chú cũ.
- Vì sao chặn: mục đích 1 và HGP-03 (*ký lại xong thì ghi ngày hết hạn mới, tự bỏ đang gia hạn*). Nhập Excel là lối gia hạn hàng
  loạt mà plan mục 7 chỉ cho phòng; để lệch luật với nút *Gia hạn hợp đồng* là đúng loại lỗi *một lối ghi khác không giữ cùng luật*.
  Hậu quả là che đúng thứ CR này sinh ra để báo (hợp đồng hết hạn mà không biết).
- Gợi ý: trong `_mark_existing_contract`, khi `end_day` có và khác `c.end_date` mà ô *Đang gia hạn* trống (`renewing is None`) thì
  đặt `c.is_renewing = False` (dòng 293-294 tự xóa ghi chú). Sửa câu ở `TEMPLATE_NOTES` mục *Đang gia hạn (1/0)*: *bỏ trống: tạo mới
  là 0; hợp đồng đã có mà ghi ngày hết hạn mới thì bỏ đang gia hạn, không thì giữ như cũ*. Thêm một bài kiểm (ca trên) vào
  `test_nhap_excel_gia_cong_cr818.py`.

### C2. Nhánh *mã đã có* ghi được ngày hết hạn sớm hơn ngày bắt đầu

- Chỗ: `import_service.py:287` (`new_end` không so với `c.start_date`). Nhánh tạo mới có so (dòng 329-330); đường riêng có so
  (`contract_flag_service.py:51-52`, câu *Ngày hết hạn phải sau ngày bắt đầu hợp đồng*).
- Kịch bản (đã chạy): hợp đồng gia công `start_date = 2027-06-01`, `end_date = 2028-01-01`; nhập dòng cùng mã *Ngày hết hạn*
  `01/01/2027`. Kết quả: `updated = 1`, `error = 0`, không cảnh báo; hợp đồng thành bắt đầu 01/06/2027, hết hạn 01/01/2027, màn hạn
  và hàm kiểm báo *Hết hạn* cho hợp đồng chưa tới ngày bắt đầu.
- Vì sao chặn: cùng gốc với C1 (bốn cột, hai lối ghi, hai bộ luật); dữ liệu sai này không có cách nào phát hiện trên màn trừ khi mở
  từng hợp đồng. Lỗi gõ nhầm năm trong tệp nhiều dòng là ca dễ gặp nhất của nhập Excel.
- Gợi ý: sau dòng 287, nếu `end_day` có và `expiry.parse_contract_date(c.start_date)` có và `end_day.isoformat() < c.start_date` thì
  `raise RowError("Ngày hết hạn phải sau ngày bắt đầu hợp đồng (...)")`. Thêm ca vào bài kiểm. Gọn nhất là tách một hàm luật dùng
  chung cho `contract_flag_service.update_processing_flags` và bộ nhập, để C1 và C2 không lệch lại lần sau.

## 3. Lỗi nhỏ (không chặn)

| # | Chỗ | Việc | Gợi ý |
|---|---|---|---|
| N1 | `import_service.py:288` | Nhánh mã đã có bật cờ gia công VÀ đổi `end_date` trong cùng một dòng, kể cả hợp đồng Thu mua chưa đánh dấu; đường riêng chỉ cho đổi `end_date` khi hợp đồng ĐÃ có cờ trước lời gọi (C7). Plan quyết 16 và K23 (b) cho phép có chủ ý, nên không chặn | Ghi một câu ở plan mục 10 hoặc phase-01 mục 9.1 rằng bộ nhập cố ý khác đường riêng ở điểm này, để lượt rà sau không bắt lại |
| N2 | `import_service.py:296-311`, `:342-346` | Bộ nhập không ghi nhật ký `record(...)` cho từng hợp đồng (đường riêng và `create_` có ghi). Lịch sử hợp đồng không thấy *đổi ngày hết hạn do nhập Excel lô #N* | Tùy chủ dự án; nếu cần thì ghi sau `_persist` một dòng mỗi hợp đồng, nêu số lô |
| N3 | `import_service.py:333-335` | Dòng tạo mới có *Đang gia hạn* = 1 mà không có ngày hết hạn vẫn lưu `is_renewing = 1` (đã chạy: `end_date` rỗng, cờ bật). Biểu mẫu chỉ hiện ô này khi có ngày hết hạn, nên người dùng không thấy để tắt | Bỏ cờ (kèm cảnh báo dòng) khi `end_day` rỗng |
| N4 | `import_service.py:284-285` | Hợp đồng đã có mà `party_type` khác `supplier` báo *Mã nơi gia công DEMOGCA khác bên ký của hợp đồng (DEMOGCA)*, câu tự mâu thuẫn | Tách câu: *hợp đồng X không phải hợp đồng với nhà cung cấp* |
| N5 | `processor-import-button.tsx:35-38` | Nút hiện khi có `import.create`, `import.read` và quyền tạo, không xét quyền bước `view` (`contract.read` / `supplier_license.read`). Người có `contract.create` mà thiếu `contract.read` (vai tự dựng) tải được tệp rồi trang lô trả 403 | Thêm `can('contract','read')` / `can('supplier_license','read')` vào điều kiện |
| N6 | `frontend-v2/src/modules/system/pages/import-detail-page.tsx:123-147` | Nút *Hoàn tác*, *Ghi thật* ở trang lô chỉ xét `import.*`, không xét bước `revert` / `create` của đối tượng; người thiếu quyền đối tượng thấy nút rồi nhận 403. Cùng khuôn có sẵn với lô Nhân sự, không mới ở CR này | Để chung khi làm Đ-13c (quyền nhập theo đối tượng); ghi nợ |
| N7 | `import_tool/controller.py:254-262` | `commit` (Ghi thật) không gác bước `view`: người có quyền tạo mà không xem được lô vẫn ghi thật bản chạy thử của người khác theo số lô. Dòng vẫn gác theo quyền người ghi nên không lộ, không lọt phạm vi | Thêm `_guard_module(db, user, b.module, "view")` cho đủ bộ |
| N8 | `import_service.py:533-545` | `precheck` chạy đồng bộ trong yêu cầu tải lên và duyệt tới `ws.max_row`; tệp có định dạng tới dòng 1 048 576 sẽ làm yêu cầu tải lên chậm (không lỗi). Trần 2 000 chỉ đếm dòng có dữ liệu | Dừng vòng khi gặp một khúc dài dòng trống, hoặc chỉ kiểm tiêu đề ở `precheck` và đếm trần trong `run` |
| N9 | `import_service.py:259-261` | Mã được thêm vào tập *đã gặp* trước khi kiểm các ô khác: dòng 2 lỗi ngày thì dòng 4 cùng mã vẫn báo *trùng một dòng phía trên*. Đúng là trùng trong tệp, chỉ hơi khó hiểu | Không bắt buộc |
| N10 | `import_service.py:331` | Mã nhập tay kiểu `HD00002` có thể trùng mã tự sinh `HD{id:05d}` của hợp đồng lập sau trên màn (đã chạy: hợp đồng id 1 mang mã `HD00002`). Lỗ có sẵn ở `create_` (cũng nhận mã tay), không mới | Ghi ở bài HDSD: không đặt mã dạng `HD` + 5 số |

## 4. Điểm đạt

- Phạm vi dữ liệu (họ bao-CR-819 / C1 / M1):
  - Dòng mới: cần `contract.create`, kiểm `apply_scope(..., "create")` trên hợp đồng vừa `flush` (đúng giá trị công ty mới), ngoài
    phạm vi thì gỡ dòng và báo lỗi dòng. Ca công ty B của người công ty A: lỗi dòng, bảng không có dòng nào.
  - Dòng trùng mã: cần `supplier_license.write` và hợp đồng trong phạm vi ĐỌC, không bao giờ đổi `company_id`, nên không có đường
    *đặt hợp đồng sang pháp nhân khác* như M1. Hợp đồng công ty B với người đọc theo công ty A: lỗi dòng.
  - Ghi thật từ bản chạy thử: lô APPLY mới mang `created_by` là người bấm, bộ đọc lấy quyền người đó. Đã chạy: bản chạy thử của người
    công ty A, người công ty B ghi thật thì dòng công ty A bị chặn *ngoài phạm vi*.
  - Hoàn tác kiểm phạm vi NGƯỜI BẤM từng dòng (dòng tạo: `write`; dòng cập nhật: `read` + `supplier_license.write`), từ chối cả lượt.
- *Chỉ đổi bốn ô*: đã chạy với hợp đồng `status = liquidated`, `contract_type = economic`, `start_date`, `signed`, `party_name` tay,
  `created_by = 777`, tệp ghi khác hết các ô đó. Sau nhập: `code, title, party_type, party_code, party_name, company_id, contract_type,
  start_date, signed, status, note, created_by, is_deleted` y nguyên; chỉ bốn cột và `updated_by` đổi. Không gọi `_fill_party`.
- Hoàn tác:
  - Dòng cập nhật trả đúng bốn cột về ảnh chụp trước; dòng tạo mới xóa mềm, kể cả đã ký sẵn lúc nhập.
  - Hợp đồng đã có trước lô không bao giờ bị xóa (chỉ dòng `was_new = 1` do chính lô tạo mới bị xóa mềm).
  - Hai lô chồng nhau (đã chạy cả hai ca): lô A đổi ngày, lô B đổi tiếp; hoàn tác A trước bị chặn *đã sửa sau lô*; hoàn tác B rồi A
    thì về đúng giá trị gốc (`2027-01-31`, cờ gia công tắt). Lô A tạo, lô B đánh dấu: hoàn tác A trước bị chặn; B rồi A thì hợp đồng
    xóa mềm. Giấy phép cùng khuôn, ngày trả đúng kiểu `date`.
  - Chặn đủ lý do: sửa sau lô (so ảnh chụp sau ghi, không so `updated_at`, tránh lệch múi giờ), đổi trạng thái ký, gắn tệp, giấy đã
    được gia hạn, ngoài phạm vi người bấm.
- Đầu vào: trần độ dài khớp cột bảng (mã 50, tên 255, mã nơi gia công 50, ghi chú gia hạn 255, ghi chú 5 000; số giấy 100, nơi cấp
  255, tên giấy 255, ghi chú giấy 500), đã chạy từng ô vượt trần một ký tự: lỗi dòng đúng câu. Ngày sai (`2027-02-30`, `2027-13-40`,
  số sê-ri 46000, năm 1800) ra lỗi dòng; nhận `dd/mm/yyyy`, `yyyy-mm-dd`, `dd.mm.yyyy`, ô ngày Excel. Cờ `1.000` báo *chỉ nhận 1 hoặc
  0*. Khoảng trắng đầu cuối mã bị cắt. Dòng trùng trong tệp (cả khác hoa thường) báo lỗi dòng. Tệp chỉ có tiêu đề: lô xong, 0 dòng.
  Tệp thiếu cột bắt buộc, hơn 2 000 dòng: 400 lúc tải lên. Mọi lỗi theo dòng, không 500. Bộ mẫu không có cột số tiền nên ca *1.000*
  chỉ áp vào ô cờ.
- Giấy phép: khóa (nơi, loại, số) so không dấu, không hoa thường; trùng thì cập nhật, không thì thêm kèm cảnh báo *nên dùng Gia hạn*;
  loại *Khác* bắt buộc tên; đăng ký doanh nghiệp mặc định không thời hạn.
- Khung: bước `view` chung, đối tượng không khai thì y cũ; danh sách lô lọc `module NOT IN (...)` trong SQL trước `count()` nên tổng
  đúng; ô lọc người tạo lọc cùng tập; `get` lô và nhật ký gác `view`; tải tệp gốc gác `file`; tải mẫu đối tượng 7, 8 gác `view`.
  Mô-đun 7, 8 vào phân hệ Sản xuất, có nhãn ở `tasks._MODULE_LABEL` và `import-meta.ts`.
- Bộ mã: `ImportModule` không thuộc `status_catalog` / `code_sets` ở mọi đối tượng cũ (nhãn viết tay ở `import-meta.ts`), cụm này theo
  đúng khuôn đó; loại hợp đồng và loại giấy dùng bộ mã có sẵn (`CONTRACT_TYPE_SET`, `SupplierLicenseType` đã khai ở cụm 1). Bài canh
  bộ mã xanh.
- Giao diện: nút ẩn đúng khi thiếu `import.create`, `import.read` hoặc quyền tạo của đối tượng (vitest 7 ca), khóa đúng đối tượng 7 / 8.
- Thu mua: không đụng `frontend/` (v1); đường hợp đồng cũ (`create_`, `update_`) không đổi trong phần cụm 3; bài kiểm nhập Nhân sự,
  báo giá / sổ Misa, tách quyền Giá NVL, xóa theo lô xanh nguyên (K27).

## 5. Kết quả chạy kiểm

| Lệnh | Kết quả |
|---|---|
| `pytest test_nhap_excel_gia_cong_cr818.py` (SQLite) | 21 đạt |
| `pytest` nhập cũ + CR-818: `test_nhap_bao_gia_va_so_misa_cr784.py`, `test_nhap_excel_nhan_su_quyen_cr628.py`, `test_tach_quyen_gia_nvl_cr792.py`, `test_xoa_theo_lo_nhap_cr784.py`, `test_hop_dong_giay_phep_gia_cong_cr818.py` | 163 đạt |
| `pytest test_status_catalog_b01.py test_dong_bo_giao_dien_v2.py` | 14 đạt, 1 bỏ qua |
| 15 bài thử thêm của người rà (ngoài repo, trong container): C1, C2, bốn ô, hai lô chồng, trần độ dài, giá trị lạ, tệp rỗng, ghi thật của người khác, giấy phép | Chạy hết; ra đúng hai lỗi chặn và N3, N4, N9, N10 ở trên |
| Cùng 15 bài + 21 bài của repo trên MySQL 8.4 tạm (container riêng, đã dọn) | 36 đạt; số in ra trùng khớp bản SQLite (C1, C2 tái hiện y hệt; hai lô chồng, ảnh chụp kiểu bool và ngày, lọc `NOT IN` đúng) |
| `ruff check` các tệp cụm 3 | 0 lỗi |
| `npm run typecheck` (`frontend-v2`) | 0 lỗi |
| `vitest run src/modules/production src/modules/system src/shared/crud` | 90 tệp, 754 đạt, 1 lỗi mong đợi |

Mã tệp trong container khớp mã trên đĩa (so `md5sum` `import_service.py`, `import_tool/controller.py`).

## 6. Việc cho bên làm

1. Sửa C1, C2 ở `_mark_existing_contract` (nên tách hàm luật dùng chung với đường riêng), thêm hai bài kiểm.
2. Tùy chọn trong cùng lượt: N3, N4, N5, N7.
3. Gửi lại rà vòng 2 chỉ phần nhánh *mã đã có*.

## 7. Phản hồi bên làm (Agent 5, 14/12/2026)

| Điểm | Đã làm |
|---|---|
| C1, C2 | Tách `contract_flag_service.apply_new_end_date(c, new_end, renewing_sent)`, đường `processing-flags` và `_mark_existing_contract` cùng gọi. Ngày trước ngày bắt đầu là lỗi (đường riêng 422, nhập Excel lỗi dòng, hợp đồng giữ nguyên); ngày đổi mà không gửi cờ thì bỏ cờ đang gia hạn và ghi chú. Đổi nhỏ ở đường riêng: gửi lại đúng ngày cũ nay giữ cờ (trước bỏ cờ mỗi khi gửi `end_date`). Câu hướng dẫn cột *Đang gia hạn* trong mẫu sửa theo luật này |
| N1 | Ghi ở phase-01 mục 9.1 và plan mục 10.4: cố ý khác đường riêng |
| N2 | Sau khi ghi thật, `record_many` một dòng mỗi hợp đồng (`create` / `update`), lời *Nhập Excel lô #N: ...*; chạy thử không ghi |
| N3 | *Đang gia hạn* = 1 mà không có ngày hết hạn là lỗi dòng, cả dòng mới lẫn mã đã có |
| N4 | Tách câu: *Hợp đồng X không phải hợp đồng với nhà cung cấp, không đánh dấu gia công được* |
| N5 | Nút Nhập Excel xét thêm `contract.read` / `supplier_license.read` |
| N7 | `commit` gác thêm bước `view` |
| N8 | `_rows` dừng sau 500 dòng trống liền nhau (`BLANK_RUN_STOP`) |
| N9 | Câu trùng nêu dòng gặp trước: *Mã hợp đồng X trùng dòng 5 trong tệp*, *Giấy số Y trùng dòng 3 trong tệp* |
| N6, N10 | Để lại, lỗ có sẵn không do CR này (N6 chờ Đ-13c; N10 thêm câu nhắc ở bài HDSD nhập Excel: không đặt mã dạng `HD` + 5 số) |

Bài kiểm thêm: `test_nhap_excel_gia_cong_cr818.py` (C1, C2, N2, N3, N4, N7, N8, N9) và
`test_hop_dong_giay_phep_gia_cong_cr818.py::test_shared_end_date_rule_on_flags_route` (lối ghi thứ hai).
