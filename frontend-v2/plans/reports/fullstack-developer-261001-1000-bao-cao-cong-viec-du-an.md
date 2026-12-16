# Phase 06 — Báo cáo Công việc / Dự án

## Executed Phase
- Phase: phase-06-work-reports.md
- Plan: `plans/260928-0841-bao-cao-kieu-haravan-da-phan-he/`
- Status: completed

## Files Modified

Tạo:
- `backend/app/modules/work/report_rows.py` (168 dòng) — **NGOÀI danh sách sở hữu ban đầu**, xem mục Issues.
- `test/backend/test_bao_cao_cong_viec.py` (281 dòng)
- `frontend-v2/src/modules/report/pages/work-report-page.tsx` (40 dòng)
- `frontend-v2/src/modules/report/components/work-report-project-filter.tsx` (54 dòng)

Sửa:
- `backend/app/modules/work/report_service.py` (161 dòng) — điền đủ, tách bớt sang `report_rows.py`
- `backend/app/modules/work/report_controller.py` (48 dòng) — điền 2 route
- `frontend-v2/src/modules/report/config/report-catalog-work.ts` (30 dòng) — điền 1 mục

## Tasks Completed
- [x] `GET /api/work/summary` + `/summary/export` — gác `require('work_task','read'|'export')` + `require_employee` (400 nếu chưa gắn nhân sự)
- [x] Chốt THẬT `list_id IN visible_list_ids` — không đi qua `apply_scope`
- [x] Q6.1: KHÔNG đếm việc con (`parent_id` khác null) / cột mốc (`kind==MILESTONE`) / xóa mềm
- [x] Hai luồng sự kiện tạo mới/hoàn thành gộp 1 danh sách hàng, mỗi hàng 1 sự kiện
- [x] 5 chỉ số: Việc tạo mới, Việc hoàn thành, Đang mở (snapshot), Quá hạn (snapshot, good=down), Tỷ lệ đúng hạn %, Ngày hoàn thành TB
- [x] 6 chiều "Xem theo": dự án, nhóm dự án, PIC (nhiều giá trị), công ty, trạng thái, độ ưu tiên
- [x] 2 breakdown tính tay: Top dự án theo quá hạn, Top PIC theo việc mở
- [x] FE: trang cấu hình, mục danh mục (group "Dự án" theo đúng yêu cầu), bộ lọc riêng "Dự án" tự tắt khi thiếu `work_task.read`
- [x] Bổ sung hiệu năng (yêu cầu giữa chừng): `with_entities` cột tối thiểu, tra PIC/ưu tiên/nhóm/công ty CHỈ khi `group_by` đúng chiều đó, số truy vấn CỐ ĐỊNH có bài kiểm đếm

## Tests Status
- Backend: `docker compose exec -T api python -m pytest test/backend/test_bao_cao_cong_viec.py -q` → **9 passed**
- Regression work module: `test_cong_viec_nghiep_vu.py` + `test_cong_viec_phan_quyen.py` + `test_work_list_config_edit.py` → 54 passed (không đổi)
- Frontend: `npm run typecheck` → 0 lỗi; `npx eslint src/modules/report` → 0 lỗi/cảnh báo; `npx vitest run src/modules/report` → 139 passed (gồm `report-catalog.test.ts` khớp entity `work_task` với mục `/project/lists`); `npx vitest run src/modules/work` → 438 passed (không đổi)

## Số truy vấn của `/api/work/summary` (đo bằng `event.listen before_cursor_execute`, SQLite test)

| `group_by` | Số truy vấn | Cố định 5 vs 50 việc? |
|---|---|---|
| `none` (Tổng quan gọi) | **8** | Có (test `test_so_truy_van_co_dinh_khong_tang_theo_so_viec`) |
| `pic` | **11** (+1 JOIN `tab_work_task_assignee` theo lô, +1 tra tên theo lô, +1 tra tên PIC riêng của breakdown "Top PIC") | Có (test `test_group_by_pic_van_co_dinh_giua_5_va_50_viec`) |
| `priority` (ước tính, cùng cơ chế) | ~9 (+1 JOIN `tab_work_label_*` theo lô) | Có (cùng cơ chế `group_by == "priority"` mới tra) |
| `group` (ước tính) | ~9 (+1 `tab_work_group`) | Có |
| `company` (ước tính) | ~9 (+1 `tab_company`) | Có |

8 truy vấn nền (`group_by=none`): 2 cho `visible_list_ids` (thành viên list trực tiếp + nhóm — dừng sớm khi không thuộc nhóm nào), 1 tên dự án (`list_meta`, luôn cần cho breakdown "Top dự án"), 1 nạp hàng sự kiện (`fetch_rows`, chỉ 7 cột `with_entities`), 2 `COUNT(*)` snapshot (đang mở/quá hạn, chỉ chọn `id`), 2 `GROUP BY` cho hai breakdown. Đã đổi `base_query` mặc định chỉ chọn `WorkTask.id` (trước đó `.count()` bọc cả 20 cột ORM trong subquery) — giảm cả kích thước câu SQL lẫn dữ liệu MySQL phải đọc cho hai `COUNT(*)` snapshot.

Đã thêm tối ưu "điểm 4" (chủ dự án yêu cầu): `_priority_by_task`/`_pics_by_task` (JOIN + tra tên) và tên nhóm dự án/tên công ty CHỈ truy vấn khi `group_by` đúng là chiều đó — nhánh `group_by=none` của Tổng quan bỏ hẳn 3-4 truy vấn không cần.

## Index đề xuất (KHÔNG tự tạo migration — liệt kê để gom chung)
1. `tab_work_task(list_id, parent_id, deleted_at, created_at)` — tăng tốc nhánh "tạo trong kỳ" của `fetch_rows` (hiện có `ix_work_task_list_parent(list_id, parent_id, deleted_at)` nhưng thiếu cột ngày đuôi).
2. `tab_work_task(list_id, parent_id, deleted_at, completed_at)` — tăng tốc nhánh "hoàn thành trong kỳ" cùng truy vấn.
3. `tab_work_task(list_id, status, due_date)` — tăng tốc snapshot "Đang mở/Quá hạn" + breakdown "Top dự án theo quá hạn" (lọc `list_id IN (...) AND status=? AND due_date<?`, GROUP BY `list_id`).
4. `tab_work_task_assignee.task_id` và `tab_work_task_label.task_id`: **ĐÃ có sẵn** (FK `index=True` + tiền tố của `uq_work_task_assignee`/`ix_work_task_label_task_field`) — không cần thêm.

Điểm 1 của yêu cầu ("`visible_list_ids` trả Python set lớn thì cân nhắc subquery"): **chưa đổi** — `membership_service.visible_list_ids` nằm ngoài phạm vi sở hữu phase này (dùng chung bởi mọi controller công việc, sửa ảnh hưởng toàn phân hệ), và kết quả của nó bị chặn bởi SỐ DỰ ÁN một người tham gia (thực tế vài–vài chục), không phải số việc — rủi ro thấp hơn nhiều so với hai điểm 1-3 ở trên. Đề xuất: chỉ cân nhắc lại nếu một người tham gia hàng nghìn dự án (chưa có ca thật).

## Issues Encountered
1. **Tạo thêm `backend/app/modules/work/report_rows.py` — NGOÀI danh sách "File ownership" ban đầu.** Lý do: gộp hết vào `report_service.py` thành 282 dòng, vi phạm luật <200 dòng/tệp. Tách theo ĐÚNG khuôn đã có sẵn trong repo (`app/modules/report/procurement_summary_rows.py` + `procurement_summary_service.py`) — file hoàn toàn nằm trong `work/`, không phân hệ song song nào (hr/admin/document/leave/approval/seal_request/vehicle_booking) đụng tới, nên không có rủi ro xung đột file ownership thực tế. Xin xác nhận nếu cần tách khác.
2. **Hai breakdown dùng HAI chỉ số snapshot khác nhau ("quá hạn" vs "việc mở") không đi qua được `ReportSpec.breakdowns`/`rank_by` chung** (khung chỉ hỗ trợ MỘT `rank_by` cho mọi breakdown, và `drop_snapshot` gạt snapshot khỏi `groups`/`breakdowns`). Giải pháp: tính TAY 2 khối này bằng SQL riêng rồi ghi đè `data["breakdowns"]` sau `build_report()` — không đụng framework. Hệ quả nhỏ: `meta.rank_by` mặc định trỏ về chỉ số đầu ("Việc tạo mới"), nên dòng phụ đề tự động "Theo X" dưới hai biểu đồ "Top" có thể không khớp hoàn toàn ý nghĩa thật (tiêu đề từng thẻ vẫn đúng, chỉ phụ đề là chung). Không sửa được trong phạm vi sở hữu (phụ đề do component dùng chung `report-breakdown-charts.tsx` dựng).
3. **`hideCompany: true`** cho báo cáo này (khác phần lớn báo cáo khác) — vì `visible_list_ids` CỐ Ý không lọc theo pháp nhân (đã ghi rõ trong `membership_service.py`: 237/253 nhân sự `company_id=0`, `tab_company` có 2 dòng trùng tên, DEGO là holding nên dự án xuyên pháp nhân là bình thường). Bật ô lọc Công ty chung sẽ ẩn nhầm việc thật. "Công ty" vẫn còn là một chiều "Xem theo" hợp lệ (không phải ranh giới bảo mật, chỉ là thông tin hiển thị).
4. Yêu cầu hiệu năng của chủ dự án đến GIỮA chừng khi code đã viết xong lần đầu — đã làm lại `base_query`/`fetch_rows`/`list_meta`/`company_names` để `with_entities` tối thiểu + tra theo lô có điều kiện, đo lại bằng `event.listen`, xanh lại toàn bộ 9 test + 2 test đếm truy vấn mới.
5. Test file 281 dòng (>200) — bài kiểm nghiệp vụ (5 ca chốt) + 2 bài đếm truy vấn mới thêm giữa chừng theo yêu cầu hiệu năng. Theo đúng tiền lệ repo (test file khác trong `test/backend/` cũng thường vượt 200-300 dòng, vd `test_tu_sua_lien_he_ca_nhan.py` 347 dòng) nên giữ nguyên một tệp, không tách.

## Overview KPIs
`overviewKpis: ['overdue_tasks']` — "Quá hạn" là con số "cần hành động" nhất, khớp cách các báo cáo khác chọn 1 chỉ số cảnh báo cho dải KPI Tổng quan (`late`, `late_deliveries`, `idle_lines`).

## Next Steps
- Phase 07 (kiểm thử chéo/tài liệu/nhật ký) phụ thuộc 04/05/06 — báo cáo này đã xong, sẵn sàng.
- Đề xuất gom 3 index ở trên vào MỘT migration chung (cùng 3 phase song song khác, tránh nhiều alembic head).
- Unresolved: có cần `rank_by`/breakdown hỗ trợ NHIỀU chỉ số khác nhau trong `report_aggregate.py` không (ảnh hưởng tới phụ đề "Theo X" của 2 biểu đồ Top)? Hiện để nguyên, không chặn chức năng.

**Status:** DONE
**Summary:** `/api/work/summary` (+export) xong đủ 6 chỉ số/6 chiều/2 breakdown theo đúng Q6.1 (bỏ việc con+mốc), chốt bằng `visible_list_ids`; tối ưu hiệu năng giữa chừng (with_entities tối thiểu, tra theo lô có điều kiện) đưa `group_by=none` về 8 truy vấn CỐ ĐỊNH (có test đếm), `group_by=pic` 11 truy vấn CỐ ĐỊNH. FE: trang + danh mục (group "Dự án") + bộ lọc dự án tự tắt theo quyền. 9/9 test pass, typecheck/lint/vitest phân hệ report + work đều xanh, không đổi tệp framework dùng chung.
**Concerns:** Đã tạo 1 tệp mới ngoài danh sách sở hữu gốc (`report_rows.py`, lý do bắt buộc giữ <200 dòng, không phân hệ khác đụng tới) — mong lead xác nhận là chấp nhận được.

---

## Addendum (01/10/2026) — 5 điểm review bổ sung

Được giao quyền DUY NHẤT sửa khung FE lượt này. Đã làm:

1. **[H3] Phụ đề breakdown sai chỉ số.** Thêm `ReportBreakdownConfig.rankMetric?: string`
   (`types/report-analytics.ts`); `describeBreakdownRank(meta, rankMetric)` ưu tiên
   `rankMetric ?? meta.rank_by` (`utils/breakdown-rank-metric.ts` + 3 test mới);
   `report-breakdown-charts.tsx` gọi hàm này THEO TỪNG THẺ (trước đó gọi 1 lần dùng chung
   cho mọi thẻ). `work-report-page.tsx` khai `rankMetric: 'overdue_tasks'` / `'open_tasks'`
   đúng khóa thật — phụ đề + định dạng số (kind=int) nay đúng cho cả hai thẻ Top.
2. **[H2-FE] `defaultPreset?: string`** thêm vào `ReportPageConfig`; `useReportFilters`
   nhận `defaultPreset`, tính `fallbackPreset` (khóa lạ lùi về `this_month`, không ném lỗi)
   và dùng nó thay `DEFAULT_REPORT_PRESET` ở mọi chỗ quyết định "giữ URL sạch" (đọc mặc
   định / `setPreset` / `applyPeriod`); `resetFilters` tự động về ĐÚNG preset này (không
   cần sửa thêm vì nó chỉ xóa param, đọc lại rơi về `fallbackPreset`). `report-analytics-page.tsx`
   truyền `config.defaultPreset` xuống hook. `leave-balance-report-page.tsx`: thêm
   `defaultPreset: 'this_year'`; KHÔNG cần thêm cơ chế `defaultCompare` — preset lịch
   `this_year` + `compare=previous` (mặc định sẵn) đã tự lùi ĐÚNG 12 tháng
   (`report_period._CALENDAR_UNIT_MONTHS`), tức "cùng kỳ năm trước", không đụng backend
   leave. Đã kiểm `this_year` có trong `report_period.PRESET_KEYS`. +5 test mới trong
   `use-report-filters.test.tsx`.
3. **[H1]** Thêm `hideCompany: true` vào `report-catalog-work.ts` (trang biểu đồ đã có,
   danh mục thiếu — Tổng quan từng vẫn gửi `company_id` cho báo cáo này).
4. **[M1] Snapshot sai mốc — ĐÃ SỬA đúng theo đề bài:** `report_rows.cutoff_utc(as_of)`
   (= hết ngày `as_of` giờ VN, quy UTC) + `report_rows.open_at_query(...)` dùng CHUNG cho
   cả `_snapshot_fn` (Tổng) LẪN `_breakdowns` (hai khối Top — trước đó hai nơi lệch luật
   nhau, nay khớp): `created_at < cutoff AND (status=OPEN OR (status=DONE AND
   completed_at >= cutoff))`; "Quá hạn" thêm `due_date < as_of`. Việc HỦY bị loại khỏi cả
   hai chỉ số (không có mốc "lúc hủy") — ghi rõ trong `NOTES`. Thêm 1 test
   `test_dang_mo_qua_han_tai_moc_qua_khu` dựng 4 việc (đang mở, xong TRƯỚC mốc, xong SAU
   mốc, đã hủy) — xanh, đúng 2/2 việc được tính. Số truy vấn GIỮ NGUYÊN cố định (vẫn 8/11,
   kiểm lại bằng 2 test đếm truy vấn cũ — vẫn xanh).
5. **[Low]** `report_rows.employee_names` bỏ tiền tố "mã — ", chỉ còn họ tên (dự phòng mã
   khi chưa nhập tên).

### Tests / cổng kiểm (lần cuối)
- `pytest test/backend/test_bao_cao_cong_viec.py -q` → **10 passed** (thêm 1 ca M1)
- `npm run typecheck` → 0 lỗi
- `npx eslint src/modules/report` → 0 lỗi
- `npx vitest run src/modules/report` → **19 file / 156 bài pass** (thêm test rankMetric + defaultPreset)
- Hồi quy: `npx vitest run src/modules/hr` → 46 file / 566 bài pass (không đổi — các trang HR dùng chung `useReportFilters`/`ReportAnalyticsPage` không vỡ)

### Ghi chú kích thước tệp khung dùng chung đã sửa
Sửa tối thiểu (4-22 dòng mỗi tệp), không tách lại các tệp này trong đợt này:
`hooks/use-report-filters.ts` (221 dòng), `pages/report-analytics-page.tsx` (208 dòng) —
cả hai đã ở ngưỡng/trên 200 dòng TRƯỚC khi tôi chạm vào (hạ tầng dùng chung của mọi trang
báo cáo), tách lại là việc lớn hơn nhiều so với phạm vi "2 tùy chọn nhỏ" được giao — đề
xuất làm riêng nếu cần, không phải bây giờ.

**Status:** DONE
