# Rà mã cụm 3 vòng 2 (nhập Excel) và V1, V2 của cụm 2: hợp đồng và giấy phép nơi gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | Agent rà mã độc lập vòng 2 | Hiệu lực | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Đối tượng rà: commit `459aef670` (sửa cụm 3 theo [ra-ma-cum-3.md](ra-ma-cum-3.md) mục 2, 3) và `13fb08a7b` (V1, V2 của
[ra-ma-cum-2-vong-2.md](ra-ma-cum-2-vong-2.md) mục 5), trên `erp-v2` đầu `bcd0379cb`. Trong lúc rà cây chung lên `45c3bc688` (chỉ thêm
bao-CR-810 Kho); `git diff bcd0379cb 45c3bc688` không đụng `processor_check`, `import_tool`, `contract`, `frontend-v2/src/modules/production`,
`frontend/` hay hai tệp bài kiểm CR-818. Chỉ đọc: không sửa mã, không ghi DB thật. Mã tệp trong container `api` và `erp` trùng mã băm với cây chung
(`import_service.py`, `contract_flag_service.py`, `import_tool/controller.py`, hai tệp bài kiểm, `processor-documents-page.tsx`,
`processor-import-button.tsx`).

## 1. Kết luận

**ĐƯỢC NHẬN.** C1, C2 đã bịt bằng một hàm luật chung `contract_flag_service.apply_new_end_date` mà cả hai lối ghi bốn cột cùng gọi; bài kiểm
mới đỏ khi gỡ vá (đã thử thật, mục 5). N2, N3, N4, N5, N7, N8, N9 đều làm và có bài kiểm; N1 ghi ở phase-01 mục 9.1 và plan mục 10.4; N6, N10 để
lại có lý do. V1, V2 đạt. Hoàn tác lô sau khi bộ nhập bỏ cờ trả đúng cờ và ghi chú cũ. Thu mua không đổi hành vi. Không có lỗi chặn mới; còn
hai điểm nhỏ quanh *đổi nhỏ ở đường riêng* và câu lỗi N3 (mục 4).

## 2. Từng mục vòng 1

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 gia hạn bằng Excel không bỏ cờ | **Đạt** | `_mark_existing_contract` gọi `apply_new_end_date(c, end_day.isoformat(), renewing is not None)`; ngày đổi mà ô trống thì `is_renewing = False`, `renewal_note = ""`. Bài `test_c1_new_end_date_clears_renewing_when_cell_blank` thử ba ca: ngày mới ô trống (bỏ cờ, xóa ghi chú), ngày không đổi (giữ), ngày mới kèm 1 (giữ, ghi chú mới). Gỡ vá (đặt `renewing_sent = True`, hoặc trả nhánh về ghi thẳng `c.end_date`): bài đỏ |
| C2 ngày hết hạn trước ngày bắt đầu | **Đạt** | Hàm chung so `end_day < start_day` (ngày, không còn so chuỗi), trả câu nêu ngày bắt đầu `dd/mm/yyyy`. Nhập Excel: lỗi dòng, `db.expire(c)` (chưa có gì bị đổi), hợp đồng giữ nguyên; đường riêng: 422. Bài `test_c2_existing_code_end_date_before_start_is_row_error`, `test_shared_end_date_rule_on_flags_route`, `test_k32_end_date_rules` (d). Gỡ dòng so ngày: cả ba đỏ |
| Câu hướng dẫn mẫu | **Đạt** | `TEMPLATE_NOTES` cột *Đang gia hạn*: cần ngày hết hạn; ngày mới thì bỏ đang gia hạn, không thì giữ. Bài HDSD thêm hai dòng bảng cùng luật |
| N1 | **Đạt** | phase-01 mục 9.1 và plan mục 10.4 ghi *cố ý khác đường riêng* (quyết 16, K23 b) |
| N2 nhật ký theo hợp đồng | **Đạt** | `run` sau `_persist`: hai lời `record_many` (`create`, `update`), câu *Nhập Excel lô #N: ...*, rồi `commit`; chạy thử không ghi. Bài `test_n2_audit_log_per_contract_names_batch`; gỡ khối ghi: đỏ. Thử thêm: hai dòng cùng mã trong một lô chỉ ra một dòng nhật ký. Mã hành động là hằng ở lời gọi, bài canh `test_bo_ma_hanh_dong_cr358` xanh |
| N3 *Đang gia hạn* = 1 thiếu ngày | **Đạt** | Dòng mới: lỗi dòng trước khi tạo; mã đã có: lỗi dòng sau khi tính cờ, `db.expire(c)` bỏ phần đã gán. Bài `test_n3_renewing_without_end_date_is_row_error`; gỡ riêng từng nhánh: đỏ. Xem lỗi nhỏ R2 |
| N4 câu tự mâu thuẫn | **Đạt** | Tách thành *Hợp đồng X không phải hợp đồng với nhà cung cấp, không đánh dấu gia công được*. Bài `test_n4_non_supplier_contract_message`; gộp lại: đỏ |
| N5 nút xét quyền xem | **Đạt** | `processor-import-button.tsx`: hợp đồng cần `contract.read` và (`contract.create` hoặc `supplier_license.write`); giấy cần `supplier_license.read` và `.create`. Vitest thêm hai ca thiếu quyền xem (khi không có vá thì hai ca này ra *hiện*, nên đỏ) |
| N6 | **Để lại, chấp nhận** | Lỗ có sẵn của trang lô, chờ Đ-13c; ghi ở plan 10.4 |
| N7 Ghi thật gác bước xem | **Đạt** | `commit_import` thêm `_guard_module(..., "view")`. Bài `test_n7_commit_needs_view_step` (403, *cần quyền xem hợp đồng*); gỡ dòng gác: đỏ |
| N8 tệp định dạng tới dòng cuối | **Đạt** | `_rows` dừng sau `BLANK_RUN_STOP = 500` dòng trống liền; `precheck` cùng hàm nên yêu cầu tải lên cũng dừng sớm. Bài `test_n8_rows_stop_after_long_blank_run` (biên 3 và 2 dòng trống); gỡ lệnh dừng: đỏ. Dữ liệu thật cách nhau hơn 500 dòng trống sẽ bị bỏ qua lặng lẽ: chấp nhận được với tệp mẫu một bảng |
| N9 câu trùng | **Đạt** | `_Ctx.first_seen` lưu số dòng gặp đầu; câu *Mã hợp đồng X trùng dòng 5 trong tệp*, *Giấy số Y trùng dòng 3 trong tệp*; hai bài cũ sửa khẳng định theo câu mới |
| N10 | **Để lại, chấp nhận** | Lỗ có sẵn ở `create_`; bài HDSD thêm câu nhắc không đặt mã dạng `HD` + 5 số |
| V1 ô ẩn theo quyền không lấy giá trị URL | **Đạt** | `processor-documents-page.tsx`: `supplier_id` bỏ khi thiếu `supplier.read`, `company_id` bỏ khi thiếu `company.read`, `kind` bỏ khi không có trong `kindOptions`. Vitest *hidden filters do not send* và *visible filters still send*. Ghi nhận: ô *Công ty ký* chỉ dựng khi có cả `company.read` và `contract.read`, còn tham số chỉ xét `company.read`; người có `company.read` mà thiếu `contract.read` vẫn gửi `company_id` từ URL, nhưng máy chủ chỉ áp lọc này cho dòng hợp đồng (`due_service.py:56`), người đó không có dòng hợp đồng, nên không thu hẹp gì. Không phải lỗi |
| V2 bảng chính lỗi | **Đạt** | `legalWithin = within ? Number(within) : (data?.warn_days ?? (isError ? 90 : undefined))`; mốc 90 trùng `DEFAULT_WARN_DAYS` của máy chủ (`expiry.py:15`). Vitest *main table failed -> legal group still loads*; không có vá thì `enabled` là `false`, bài đỏ |

## 3. Các điểm soi kỹ

### 3.1. Đổi nhỏ ở đường riêng: gửi lại đúng ngày cũ thì giữ cờ

- Trước: `processing-flags` gửi `end_date` (kể cả trùng ngày cũ) mà không gửi `is_renewing` thì luôn đặt `is_renewing = False`. Nay chỉ khi ngày đổi.
- Luật HGP-03 và K32 (e) nói *ký lại xong ghi ngày hết hạn mới, tự bỏ đang gia hạn*: ca đổi ngày vẫn bỏ cờ (K32 a, e xanh; bài mới khẳng định
  cả ghi chú bị xóa). Ca trùng ngày không nằm trong K32. Không bài kiểm cũ nào khẳng định hành vi trùng ngày.
- Màn v2 lưu biểu mẫu hợp đồng đi `PATCH /api/contracts/{cid}` (`contract-crud.tsx:62`, đường `update_`), không đi `processing-flags`; `update_` chưa
  bao giờ có luật *đổi ngày thì bỏ cờ*. Nên trước đây cờ **không** bị bỏ mỗi lần lưu biểu mẫu, và nay cũng không đổi. Lời gọi duy nhất gửi
  `end_date` tới đường riêng là hộp *Gia hạn hợp đồng* (`contract-processing-actions.tsx`), gửi `{ end_date, renewal_note }`.
- Đánh giá: đổi này cần cho nhập Excel (xuất ra rồi nhập lại cùng ngày không được làm mất cờ, đúng câu *không thì giữ như cũ*), và để một hàm
  chung phục vụ cả hai lối thì hợp lý. Chỉ một ca biên ở hộp *Gia hạn hợp đồng* lệch câu trên màn, ghi ở R1.

### 3.2. Hoàn tác sau khi bộ nhập bỏ cờ

- Ảnh chụp `before` lấy trên bốn cột `_CONTRACT_IMPORT_COLS` (`is_processing`, `is_renewing`, `renewal_note`, `end_date`) TRƯỚC khi gọi
  `apply_new_end_date`; `_contract_revert` gán lại đủ bốn cột.
- Thử thật (bài nháp P1): hợp đồng `2026-11-01`, đang gia hạn, ghi chú *dang ky lai*; nhập ngày `01/01/2029` ô trống: thành `2029-01-01`,
  `False`, rỗng; hoàn tác: về `2026-11-01`, `True`, *dang ky lai*. Bộ chặn *đã sửa sau lô* so ảnh chụp sau ghi, `record_many` không đổi hợp đồng
  nên không chặn nhầm.

### 3.3. Lô nhiều dòng có dòng lỗi giữa chừng

- Bài nháp P3 (ghi thật): dòng 1 ngày trước ngày bắt đầu (lỗi), dòng 2 mã đã có đổi ngày (ghi), dòng 3 mới có cờ 1 mà thiếu ngày (lỗi), dòng 4 mới
  (tạo). Kết quả 1 cập nhật, 1 tạo, 2 lỗi; dòng lỗi không để lại thay đổi, dòng sau không bị `db.expire` của dòng trước làm mất.

### 3.4. Thu mua

- Hai commit không đụng `frontend/` (v1), `contract/controller.py` (`create_`, `update_`, `ensure_renewing_rule`). `frontend/src` không gọi
  `processing-flags`. Đường `PATCH /api/contracts/{cid}` giữ y cũ.
- Bài kiểm hợp đồng của Thu mua và CR liền kề xanh: `test_hop_dong_doi_cong_ty_cr819.py`, `test_san_pham_p3_khoa_hop_dong_expiring_cr819.py`,
  `test_thu_mua_xoa_mem_cr176.py`, `test_import_documents.py`, `test_import_catalog.py`.

## 4. Lỗi chặn mới

Không có.

## 5. Lỗi nhỏ

| # | Chỗ | Vấn đề | Gợi ý |
|---|---|---|---|
| R1 | `contract-processing-actions.tsx` (hộp *Gia hạn hợp đồng*) với `contract_flag_service.py:49-53` | Do đổi nhỏ ở 3.1: hợp đồng đang gia hạn, người dùng chọn đúng ngày hết hạn cũ, để trống ghi chú, bấm Lưu. Đã chạy (bài nháp P2): `is_renewing` vẫn `True`, `renewal_note` thành rỗng (hộp luôn gửi `renewal_note`). Nhãn vàng còn nguyên nhưng mất ghi chú, trong khi câu trong hộp hứa *Lưu xong nhãn đang gia hạn tự bỏ*. Ca biên (chọn lại đúng ngày cũ), không sai dữ liệu hạn | Một trong hai: hộp báo lỗi khi ngày mới trùng ngày cũ (*Ngày mới trùng ngày hết hạn hiện tại*); hoặc hộp gửi kèm `is_renewing: false` để giữ đúng lời hứa |
| R2 | `import_service.py:312-314` | Hợp đồng gia công đang có cờ đang gia hạn mà `end_date` trống (máy chủ không cấm trạng thái này: `ensure_renewing_rule` không xét ngày, đường sửa thường xóa được ngày hết hạn), nhập lại dòng để trống cả *Ngày hết hạn* lẫn *Đang gia hạn*: lỗi dòng *điền Ngày hết hạn hoặc để trống ô Đang gia hạn*, trong khi ô đã trống (bài nháp P4). Không hỏng dữ liệu, chỉ câu khó làm theo | Khi `renewing is None` thì dùng câu riêng: *Hợp đồng X đang đánh dấu đang gia hạn mà chưa có ngày hết hạn; điền Ngày hết hạn hoặc ghi 0 ở ô Đang gia hạn* |

## 6. Kết quả chạy kiểm

| Lệnh | Kết quả |
|---|---|
| `pytest test_nhap_excel_gia_cong_cr818.py test_hop_dong_giay_phep_gia_cong_cr818.py` (SQLite, container `api`) | 107 đạt |
| `pytest -n 3` nhập cũ và hợp đồng: `test_nhap_bao_gia_va_so_misa_cr784.py`, ba tệp `test_nhap_excel_nhan_su*_cr628.py`, `test_hop_dong_doi_cong_ty_cr819.py`, `test_san_pham_p3_khoa_hop_dong_expiring_cr819.py`, `test_thu_mua_xoa_mem_cr176.py`, `test_import_documents.py`, `test_import_catalog.py`, `test_bo_ma_hanh_dong_cr358.py`, `test_cot_model_khop_migration_gia_cong_cr818.py`, `test_dong_bo_giao_dien_v2.py`, `test_status_catalog_b01.py` | 196 đạt, 1 bỏ qua |
| `test_tach_quyen_gia_nvl_cr792.py`, `test_xoa_theo_lo_nhap_cr784.py` | Chạy theo đường `/app/test` thì lỗi thu thập `StopIteration` (bài dò `parents[2]/backend/migrations`, ở `/app` không có; lỗi môi trường, không do commit); chạy theo đường `/repo/test`: 59 đạt |
| Thử gỡ vá thật (bản chép `app` trong `/tmp` của container, không phải repo), 9 phép gỡ | Mỗi phép làm đỏ đúng bài của nó: C1 (`renewing_sent = True`) đỏ `test_c1`; bỏ so ngày bắt đầu đỏ `test_c2`, `test_k32`, `test_shared`; luôn coi ngày đổi đỏ `test_c1`, `test_shared`; gỡ hai nhánh N3 mỗi nhánh đỏ `test_n3`; gỡ gác N7 đỏ `test_n7`; gỡ nhật ký đỏ `test_n2`; gỡ dừng N8 đỏ `test_n8`; gộp câu N4 đỏ `test_n4`; trả nhánh mã đã có về mã trước vá đỏ `test_c1`, `test_c2` |
| 5 bài nháp của người rà (P1 đến P5, ngoài repo) | P1 hoàn tác trả cờ, ghi chú; P3 lô lẫn dòng lỗi đúng; P5 một dòng nhật ký: đạt. P2, P4 ra R1, R2 |
| `vitest run src/modules/production src/modules/system` | 78 tệp, 661 đạt, 1 lỗi mong đợi |
| `npm run typecheck` (`frontend-v2`) | 0 lỗi; không sinh tệp rác |
| MySQL tạm | Không dựng: hai commit không thêm câu SQL riêng của hệ (chỉ gán thuộc tính ORM, `db.expire`, `record_many` đã chạy trên MySQL từ duoc-CR-816); vòng 1 đã chạy toàn bộ khuôn trên MySQL 8.4 |

Dọn dẹp: thư mục nháp `/tmp/mut818` trong container `api` và `D:\tmp\probe818` (hai tệp bài nháp) chưa xóa được vì lệnh xóa bị từ chối quyền; cả hai
nằm ngoài repo, `git status` sạch (chỉ có `backend/CLAUDE.md` chưa theo dõi từ trước).

## 7. Việc cho bên làm

1. Không có việc chặn. Có thể gộp.
2. Tùy chủ dự án: R1 (một dòng ở hộp *Gia hạn hợp đồng*), R2 (một câu lỗi).
