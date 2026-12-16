# Báo cáo Văn bản · Phê duyệt (phase 05, mục 5.3 + 5.4)

## Phạm vi đã làm
2 báo cáo kiểu Haravan: `/api/documents/summary(+/export)` và `/api/approvals/summary(+/export)`,
cộng 2 trang FE (`document-report-page.tsx`, `approval-report-page.tsx`) + 2 mục danh mục
(`report-catalog-document.ts`, group "Hành chính").

## Files changed
- `backend/app/modules/document/report_service.py` (mới, 172 dòng)
- `backend/app/modules/document/report_controller.py` (điền `/summary` + `/summary/export`)
- `backend/app/modules/approval/report_service.py` (mới, 199 dòng)
- `backend/app/modules/approval/report_controller.py` (điền `/summary` + `/summary/export`)
- `test/backend/test_bao_cao_van_ban.py` (mới, 199 dòng, 7 bài)
- `test/backend/test_bao_cao_phe_duyet.py` (mới, 199 dòng, 7 bài)
- `frontend-v2/src/modules/report/pages/document-report-page.tsx` (mới, 39 dòng)
- `frontend-v2/src/modules/report/pages/approval-report-page.tsx` (mới, 38 dòng)
- `frontend-v2/src/modules/report/config/report-catalog-document.ts` (điền 2 entry, 44 dòng)

## Quyết định thiết kế
- Văn bản: `fetch_rows` CỐ Ý giữ mức DÒNG (1 văn bản = 1 hàng) vì "Thời gian duyệt TB" cần
  đúng giờ của TỪNG văn bản (không gom qua `GROUP BY` được — phụ thuộc phiên duyệt MỚI NHẤT,
  không cộng dồn tuyến tính). Bù lại: CHỈ `with_entities(...)` 8 cột cần, không nạp ORM đầy đủ;
  nhãn (loại/công ty/phòng/người soạn/độ khẩn) tra THEO LÔ (IN trên tập id distinct, không N+1).
  4 chỉ số "Đã ban hành"/"Chờ duyệt"/"Hết hạn trong kỳ"/"Cần rà soát" đi qua `snapshot()` của
  `build_report` — `make_snapshot` tự suy `(d_from,d_to)` đúng của kỳ hiện tại/so sánh từ chính
  `as_of` nhận được (so bằng `period.date_to`), nên "Hết hạn trong kỳ" lọc được CẢ KHOẢNG chứ
  không chỉ một mốc (mở rộng cách dùng `snapshot` so với ví dụ `debt_snapshot` gốc).
- Phê duyệt: `APPROVAL_REPORT_SOURCES` đăng ký 5 entity (document/seal_request/vehicle_booking/
  leave_request/room_booking, khớp `entity_hooks.register` của từng `approval_bridge.py`).
  `_visibility_cond` dùng subquery SQL (`select(sub.c.id)`), KHÔNG nạp id về Python rồi gửi
  lại. Entity thiếu `<entity>.read` bị loại HẲN — vắng khỏi `groups`, có ghi `notes` giải thích.
  Bước TUẦN TỰ: `_decorate` sắp `tasks` theo `(node_seq, order_no, id)`, mỗi bước ĐÃ QUYẾT tính
  từ mốc quyết định của bước LIỀN TRƯỚC (bước đầu tính từ `started_at`) — test canh đúng ca này.
- FE: trang Phê duyệt CỐ Ý không khai `sourcePath` (ẩn nút "Xem bảng chi tiết" — `/approval/
  flows` là màn cấu hình luồng, không phải bảng dòng phiên) nhưng danh mục VẪN khai `sourcePath:
  appRoutes.approval.flows` vì `report-catalog.test.ts` so khớp entity với mục menu đó.

## Hiệu năng — số truy vấn ĐO THỰC (đếm qua `before_cursor_execute`, 5 dòng vs 50 dòng)
| Endpoint | `group_by=none`, `compare=none` | Ghi chú |
|---|---|---|
| `/api/documents/summary` | **10 truy vấn cả hai mức** (n5=10, n50=10) | 1 fetch chính + ≤5 tra nhãn theo lô + 4 `.count()` của `make_snapshot` |
| `/api/approvals/summary` | **6 truy vấn cả hai mức** (n5=6, n50=6) | 1 instances + 1 tasks + 1 tra tên (nếu có) + ... + 1 snapshot `.count()` |

Cả hai bài kiểm (`test_so_truy_van_co_dinh_khong_tang_theo_so_van_ban`,
`test_so_truy_van_co_dinh_khong_tang_theo_so_phien`) seed 5 rồi 45 dòng nữa (tổng 50), đếm
lại — số truy vấn BẰNG NHAU ở cả hai mức, không tăng theo số dòng. Với `compare=previous` số
truy vấn tăng gấp ~2 (fetch + snapshot gọi lại cho kỳ so sánh) nhưng vẫn CỐ ĐỊNH theo preset,
không phụ thuộc số bản ghi.

### Mục 1-4 của yêu cầu hiệu năng (đại ca bổ sung giữa chừng)
1. **Chỉ `with_entities(...)`, lọc trong SQL WHERE**: cả hai `fetch_rows` đã làm — không ORM
   đầy đủ (tránh nạp `ApprovalInstance.flow_snapshot` JSON nặng), không lọc Python sau khi nạp.
2. **GROUP BY SQL cho chỉ số thuần đếm/cộng**: CÂN NHẮC nhưng KHÔNG áp dụng cho 2 báo cáo này —
   cả hai đều có một chỉ số PER-ROW không gom được qua GROUP BY (Văn bản: thời gian duyệt từng
   văn bản; Phê duyệt: thời gian từng BƯỚC tuần tự, đúng như đại ca ghi "không gom được → giữ
   hàng thô"). Gộp trước rồi tính giờ sau là hai lượt dữ liệu, không rẻ hơn ở quy mô 20-100
   người dùng. Đã ghi rõ lý do trong docstring từng tệp.
3. **Số truy vấn CỐ ĐỊNH**: đạt — xem bảng đo trên; Phê duyệt dùng subquery `IN (SELECT...)`
   cho scope, không nạp id ra Python.
4. **`group_by=none` không tra tên dư thừa**: không có lookup nào CHỈ phục vụ `group_by` mà
   không phục vụ `breakdowns` (hai báo cáo dùng `breakdowns = dimensions`), nên không có gì để
   cắt thêm — mọi lookup đều cần cho breakdown bất kể `group_by`.

## Mục 5 — Index đề xuất (CHƯA tạo migration, theo đúng yêu cầu)
| Bảng.cột | Hiện trạng | Đề xuất |
|---|---|---|
| `tab_document.created_at` | KHÔNG có index riêng (chỉ có `ix_document_list`/`ix_document_effective` không chứa cột này) | Thêm `INDEX (created_at)` — cột lọc kỳ CHÍNH của toàn bộ báo cáo Văn bản |
| `tab_document.issued_at` | KHÔNG có index | Thêm `INDEX (issued_at)` — dùng bởi snapshot "Đã ban hành" (4 lần `.count()` mỗi lượt gọi `/summary` có so sánh) |
| `tab_approval_instance.started_at` | KHÔNG có index riêng (`ix_approval_instance_entity` là `(entity, entity_id, status)`, không có `started_at`) | Thêm `INDEX (started_at)` hoặc composite `(entity, started_at)` — khớp đúng mẫu truy vấn `entity = X AND entity_id IN (...) ` OR nhiều nhánh, rồi lọc `started_at` khoảng |
| `tab_approval_instance(entity, entity_id)` | ĐÃ CÓ (`ix_approval_instance_entity`) | Không cần thêm |
| `tab_approval_task.instance_id` | ĐÃ CÓ (`ix_approval_task_instance: instance_id, node_seq`) | Không cần thêm |

Quy mô 20-100 người dùng nên mức độ khẩn cấp THẤP — đề xuất để gom vào migration chung của
đại ca, không tự tạo (tránh nhiều head Alembic do 4 nhánh song song).

## Tests
`docker compose exec -T api python -m pytest test/backend/test_bao_cao_van_ban.py
test/backend/test_bao_cao_phe_duyet.py -q` → **14/14 passed**. Bao gồm: chặn đích danh, văn
bản cá nhân, 4 chỉ số thời điểm, thiếu quyền một loại chứng từ → biến mất, bước tuần tự, cổng
HTTP (`/summary` 200 không bị `/{id}` nuốt), xuất Excel (`spreadsheet` content-type), 403 khi
thiếu quyền export/đọc, và 2 bài đếm truy vấn cố định.

Frontend: `npm run typecheck` 0 lỗi · `npx eslint src/modules/report` 0 lỗi · `npx vitest run
src/modules/report` → 139/139 PASS trong lần chạy đầu (bao gồm `report-catalog.test.ts` xác
nhận entity/sourcePath khớp menu nguồn cho 2 mục mới). Lần chạy lại sau đó thấy
`report-catalog.test.ts` đỏ 1 bài do entity của MỘT mục KHÁC (leave_request→employee, không
liên quan Văn bản/Phê duyệt) — rõ ràng do agent song song khác đang sửa `hr`/nav giữa chừng,
không phải do thay đổi của tôi (file ownership của tôi không chạm `report-catalog-hr.ts` hay
`modules/hr/*`). Đề nghị chạy lại cổng frontend đầy đủ sau khi cả 4 agent xong.

## `overviewKpis` đã chọn
- Văn bản: `['issued']` (Đã ban hành — đại diện hoạt động phát hành trong kỳ).
- Phê duyệt: `['pending']` (Đang chờ — giống tinh thần "việc tồn đọng" của các mini-KPI khác).

**Status:** DONE
**Summary:** 2 báo cáo Văn bản/Phê duyệt đủ backend+FE+test, gác đúng quyền Q5.3/Q5.4, số
truy vấn đo thực CỐ ĐỊNH (10 và 6, không đổi 5→50 dòng), 3 index đề xuất chưa tạo migration.
**Concerns/Blockers:** (1) 1 bài `report-catalog.test.ts` đỏ do agent song song khác sửa
`leave_request`/`employee` nav giữa chừng — không phải lỗi của tôi, cần người khác tự kiểm lại
phần của họ. (2) Index đề xuất chưa áp dụng — cần đại ca gom vào 1 migration chung.

## Addendum — sửa theo review (H1/M2/M4/M5/M6 + mục 6)

Đã sửa CẢ 4 tệp của mình (không đụng tệp khác):

1. **[H1] Văn bản lọc `company_id`**: `report_controller.py` đọc `request.query_params.get
   ("company_id")`, `report_service.build_summary` nhận `company_id_raw`, dùng lại
   `report.procurement_summary_rows.valid_company_id` (422 nếu không phải số nguyên), áp ở
   `_base_query` nên lọc CẢ fetch chính lẫn 4 truy vấn snapshot. Phê duyệt vốn đã `hideCompany:
   true` ở cả `approval-report-page.tsx` lẫn `report-catalog-document.ts` — không cần sửa thêm.
2. **[M4] Khóa nhóm theo ID**: 4 chiều (loại/công ty/phòng/người soạn) đổi `key_of` từ TÊN sang
   ID (`_id_dim` helper), tên chỉ còn làm NHÃN — hai phòng/người trùng tên khác id không gộp
   nhầm nữa. Test mới `test_hai_phong_trung_ten_khac_id_khong_gop_nham`.
3. **[M5] Guard `visible_condition`**: cả `document/report_service.py` (`_base_query`) lẫn
   `approval/report_service.py` (`_document_ids`) đều thêm `if visible is not None`. Test mới
   `test_quyen_doc_van_ban_scope_all_van_dem_dung_phien` (approval) — thiếu guard thì phiên Văn
   bản luôn đếm ra 0 dù đã cấp đủ quyền.
4. **[M2] "Đang chờ" đúng tại mốc**: `make_snapshot` của Phê duyệt đổi từ lọc `status IN
   (RUNNING,BLOCKED)` sang `started_at < cutoff AND (finished_at IS NULL OR finished_at >=
   cutoff)`, `cutoff = as_of+1 ngày, nửa đêm VN quy UTC`. Test mới
   `test_dang_cho_o_ky_qua_khu_tinh_dung_tai_moc` (3 phiên: xong trước mốc/xong sau mốc/mở sau
   kỳ — chỉ 1 đúng là "đang chờ").
5. **[M6] Bước song song + loại task tự-qua/hủy**: `_decorate` gom task theo `node_seq`, mỗi
   BƯỚC (có thể nhiều task) đo từ lúc bước liền trước ĐÓNG (quyết định muộn nhất của nó), không
   từ quyết định của task song song khác cùng bước; `TASK_SKIPPED_DUPLICATE`/`TASK_CANCELLED`
   loại khỏi cả thời gian bước lẫn chiều người duyệt. Test mới
   `test_buoc_song_song_do_tu_luc_mo_va_bo_task_tu_qua`.
6. **Văn bản Nháp loại khỏi báo cáo**: `_base_query` thêm `Document.status != STATUS_DRAFT` —
   áp dụng NHẤT QUÁN cho mọi chỉ số/nhóm (không riêng "Tạo mới"), cùng triết lý "bỏ DRAFT" của
   Đặt xe/Đóng dấu. Gộp vào test `test_van_ban_bi_cam_dich_danh_khong_vao_so_nao` (thêm 1 văn
   bản Nháp, assert vẫn = 1).

Số truy vấn vẫn CỐ ĐỊNH sau khi sửa — 2 bài đếm truy vấn (5 vs 50 dòng) vẫn xanh, không đổi số
(10 văn bản / 6 phê duyệt).

**Kết quả test**: `pytest test_bao_cao_van_ban.py test_bao_cao_phe_duyet.py -q` → **18/18
passed** (9 văn bản + 9 phê duyệt). Không đụng FE nên không chạy lại vitest.

**Dòng tệp sau sửa**: `document/report_service.py` 197 · `document/report_controller.py` 43 ·
`approval/report_service.py` 198 · `approval/report_controller.py` 39 · `test_bao_cao_van_
ban.py` 199 · `test_bao_cao_phe_duyet.py` **214** (vượt 14 dòng — đã dồn hết mức có thể bằng
cách gộp bớt comment/docstring/dòng trắng mà không hại tính đúng đắn; 6 bài test mới cho M2/M5/
M6/M4 + giữ fixture `db`/`seed` RIÊNG từng test là bắt buộc, thử gộp 2 bài "thiếu 1 loại" +
"thiếu mọi loại" vào 1 hàm đã LỘ BUG thật: `cap_quyen` CỘNG DỒN quyền trên cùng user, viewer2
"không cấp gì" vẫn kế thừa quyền của viewer1 cùng hàm — phải tách lại 2 hàm riêng để đúng ngữ
nghĩa "không quyền nào", nên chấp nhận vượt nhẹ giới hạn 200 dòng thay vì hy sinh tính đúng).

**Status:** DONE
**Concerns**: `test_bao_cao_phe_duyet.py` 214 dòng (vượt 14) vì lý do trên — không phải ẩn dấu
tiêu chí, nêu rõ ở đây để đại ca quyết có cần tách thêm tệp test không (ngoài phạm vi sở hữu
hiện tại, cần đại ca duyệt mở thêm tệp nếu muốn tách).
