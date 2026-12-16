# Phase 04 — Báo cáo Nhân sự / Nghỉ phép / Quỹ phép năm

## Trạng thái: DONE

Mục tiêu: 3 báo cáo kiểu Haravan (`/api/employees/summary`, `/api/leave-requests/summary`,
`/api/leave-balances/summary` + mỗi route `/export`) + 3 trang FE + 3 mục danh mục. Giữa chừng
coordinator bổ sung yêu cầu hiệu năng (SQL WHERE, số truy vấn cố định, test đếm truy vấn) —
đã làm lại backend theo yêu cầu đó trước khi hoàn tất.

## 1. File đã tạo/sửa

**Backend (tạo mới):**
- `backend/app/modules/employee/report_service.py` (129 dòng) — `build_summary`, `_build_spec`.
- `backend/app/modules/employee/report_headcount_events.py` (136 dòng, **ngoài danh sách gốc** —
  tách ra để giữ `report_service.py` dưới 200 dòng theo luật modularization; chứa sự kiện
  VÀO/NGHỈ + `headcount_as_of`/`missing_resign_count`, cả hai SQL `COUNT(*)`).
- `backend/app/modules/leave/report_service.py` (182 dòng).
- `backend/app/modules/leave/balance_report_service.py` (132 dòng).
- `test/backend/test_bao_cao_nhan_su.py` (138 dòng), `test/backend/test_bao_cao_nghi_phep.py`
  (165 dòng — gộp CẢ `leave_request` lẫn `leave_balance` vì chỉ được cấp 2 tệp test).

**Backend (sửa — ghi vào router rỗng P01, không đổi `main.py`):**
- `backend/app/modules/employee/report_controller.py`, `backend/app/modules/leave/report_controller.py`,
  `backend/app/modules/leave/balance_report_controller.py` — mỗi tệp 38 dòng, `/summary` + `/summary/export`.

**Frontend:**
- `frontend-v2/src/modules/report/config/report-catalog-hr.ts` — 3 mục, `group: 'Nhân sự'`.
- `frontend-v2/src/modules/report/pages/hr-headcount-report-page.tsx`,
  `leave-usage-report-page.tsx`, `leave-balance-report-page.tsx`.

## 2. Khóa quyền — hai `entity` KHÁC NHAU, cố ý

- Backend `require(...)`: `employee` / `leave_request` / `leave_balance` — đúng entity gốc của
  từng bảng, không lỏng hơn bảng nguồn (test `cap_quyen`/`apply_scope` canh).
- `ReportPageConfig.entity` (gác nút Xuất Excel, `pages/*.tsx`): `employee` / `leave_request` /
  `leave_balance` — khớp 1-1 với `require(...)` phía trên.
- `ReportCatalogEntry.entity` (`config/report-catalog-hr.ts`, gác mục menu + mini-KPI Tổng quan):
  `employee` / **`employee`** (không phải `leave_request`!) / `leave_balance`.
  ⚠️ Lý do: mục menu gốc tại `/hr/leave-requests` là **"Nghỉ phép"** (mục CHA gom 4 khóa qua
  `entities: [...]`, KHÔNG khai `entity` riêng — xem `modules/hr/routes.tsx:82-97`). Luật của
  `report-catalog.test.ts` ("permission key matches source menu item... falls back to module
  entity if that menu item has no entity") khớp mục CHA trước mục con "Đơn nghỉ phép" cùng path
  (do `Array.prototype.find` lấy phần tử ĐẦU trong mảng đã làm phẳng) → entity thật của đường
  dẫn đó rơi về khóa phân hệ Nhân sự (`hrModule.entity = 'employee'`). Test đã xác nhận bằng
  thực nghiệm (xem log run bên dưới) — không phải suy đoán. Hệ quả: người có `employee.read`
  nhưng KHÔNG có `leave_request.read` vẫn thấy mục menu "Nghỉ phép — Tình hình nghỉ" và mini-KPI
  ở Tổng quan — nhưng gọi API thật vẫn ăn 403 từ backend (không lộ số liệu), KPI tự hiện "—" khi
  lỗi (`report-overview-kpi-strip.tsx` đã có nhánh đó sẵn, không cần sửa). Đã ghi chú đầy đủ
  trong code. Đây là hạn chế CÓ SẴN của khuôn `report-catalog.test.ts`, không phải lỗi của phase
  này — nhưng nên biết khi review.

## 3. Hiệu năng (yêu cầu bổ sung giữa chừng)

Thiết kế lại cả 3 service theo mẫu `report_grouped_fetch.py`/`procurement_grouped_rows.py` (P03):

- **Mọi lọc nằm trong SQL WHERE**: `range_filter` trên `from_date`/`hire_date`/`resign_date`,
  `is_deleted`/`status != draft`, `apply_scope` — không lọc bằng Python sau khi nạp cả bảng.
- **`with_entities` tối thiểu** — không nạp đối tượng ORM đầy đủ (Employee ~40 cột, LeaveBalance
  11 cột + 4 `@property`). Quỹ phép năm: `granted`/`remaining` tính lại bằng công thức y hệt
  `LeaveBalance.total_days`/`remaining_days` (ghi rõ "đổi ở model nhớ sửa ở đây").
  `distinct_of` (Số đơn/Số người nghỉ, Nhân sự cấp bậc...) KHÔNG gom được qua SQL GROUP BY nên
  GIỮ hàng thô cho các chỉ số đó — đúng khuyến nghị "đừng làm phức tạp quá mức" ở quy mô một
  công ty (hàng trăm nhân sự/đơn, không phải hàng chục nghìn như khảo sát/ĐMH).
- **Tên công ty/phòng ban/nhân sự chỉ tra khi CHÍNH chiều đó được chọn `group_by`** — nhánh
  `group_by=none` (trang Tổng quan gọi song song ~10 báo cáo) bỏ qua các truy vấn đó. "Loại
  nghỉ" là breakdown (luôn tính) nên luôn tra, không tối ưu được thêm.
- **GOM GROUP BY ở SQL bị bỏ qua CÓ CHỦ Ý** (không làm như `report_grouped_fetch.py`): mỗi nhân
  sự sinh tối đa 2 "hàng" (vào+nghỉ), mỗi đơn nghỉ sinh 1 hàng request + N hàng dòng loại nghỉ —
  khối lượng hàng vốn bị chặn bởi ĐỊNH BIÊN công ty (20-100 người dùng), không phải điểm nghẽn
  như khảo sát/ĐMH (hàng nghìn-chục nghìn dòng) đã tối ưu ở P03. Ghi rõ trong docstring từng tệp.

**Số truy vấn SQL đo được** (test đếm bằng `event.listen(..., "before_cursor_execute", ...)`,
`group_by="department"` — nhánh tốn nhất vì có thêm tra tên phòng ban):

| Endpoint | Số truy vấn (cố định, 5 dòng = 50 dòng) |
|---|---|
| `GET /api/employees/summary` | **9** |
| `GET /api/leave-requests/summary` | **4** |
| `GET /api/leave-balances/summary` | **4** |

Ba test `TestSoTruyVanCoDinh*` chứng minh 5 dòng và 50 dòng ra ĐÚNG cùng số truy vấn (xem file
test). ⚠️ Bẫy đã vá trong lúc viết test: gọi `actor.profile()` BÊN TRONG closure đo thì lần đầu
(cache `_PERM_CACHE` nguội) tốn thêm vài truy vấn dựng hồ sơ quyền, lần hai (cache ấm) ít hơn —
đo ra "50 dòng ít truy vấn hơn 5 dòng", SAI do hiệu ứng cache chứ không phải do số dòng. Sửa
bằng cách lấy `prof` MỘT LẦN trước khi đếm, dùng lại cho cả hai lần gọi.

### Index đề xuất (CHƯA tạo migration — gom chung một đợt theo yêu cầu)

- `tab_employee`: `hire_date`, `resign_date`, `status`, `company_id`, `department_id` — hiện
  CHƯA có cột nào trong 5 cột này được đánh index; `/summary` lọc `hire_date`/`resign_date`
  theo khoảng + `apply_scope` lọc `company_id`/`department_id` ở MỌI endpoint Nhân sự, không
  riêng báo cáo.
- `tab_leave_request`: đã có `ix_leave_request_range`/`ix_leave_request_emp_date`/
  `ix_leave_request_status`; đề xuất thêm `company_id`, `department_id` (báo cáo + `apply_scope`
  đều lọc/gom theo hai cột này, hiện chưa có index).
- `tab_leave_balance`: đã có `uq_leave_balance_emp_year_type` (employee_id, year, leave_type_id)
  và `ix_leave_balance_emp_year` (employee_id, year) — báo cáo lọc THẲNG theo `year` (không có
  `employee_id` đứng trước), đề xuất thêm index đơn `year` hoặc `(year, company_id)`.

## 4. Test matrix — đối chiếu yêu cầu

| Ca | Kết quả |
|---|---|
| Quyền `employee` scope dept | ✅ `TestPhamViDuLieu` — chỉ đếm nhân sự cùng phòng |
| JSON không chứa `SENSITIVE_FIELDS`, không chiều tuổi | ✅ `TestKhongLoDuLieuNhayCam` — duyệt đệ quy mọi khóa |
| `leave_request` scope `own` HỢP người lập + người nghỉ, không nới "đang có việc duyệt" | ✅ `TestPhamViOwnHopLapVaNghi` |
| Đơn 2 loại (3+2 ngày) → nhóm A=3,B=2, Tổng ngày=5, Tổng đơn=1 | ✅ `TestDonNhieuLoaiNghi` |
| Nghỉ việc thiếu `resign_date` → không vào chỉ số, có trong `notes` | ✅ `TestNghiViecThieuNgay` |
| `/summary` vs `/{id}` — TestClient 200, không 422 | ✅ `TestThuTuRoute.test_testclient_goi_summary_tra_200` (+ 2 bài tĩnh kiểm thứ tự route cho leave-requests/leave-balances) |
| Số truy vấn cố định 5↔50 dòng | ✅ 3 bài `TestSoTruyVanCoDinh*` |

`docker compose exec -T api python -m pytest test/backend/test_bao_cao_nhan_su.py
test/backend/test_bao_cao_nghi_phep.py -q` → **12 passed**.

## 5. Metric keys — `overviewKpis` mỗi mục danh mục

- **Nhân sự — Biến động & cơ cấu** (`/api/employees/summary`): `overviewKpis: ['headcount_end',
  'turnover_rate']`. Toàn bộ metric keys: `new_hires, departures, headcount_start, headcount_end
  (snapshot), net_change (snapshot), turnover_rate (snapshot, %)`. Dimensions: `company,
  department, job_level, employment_type, gender, position, seniority`. Breakdown: `status`.
- **Nghỉ phép — Tình hình nghỉ** (`/api/leave-requests/summary`): `overviewKpis: ['days_pending']`.
  Metric keys: `requests, days_approved, days_pending, people_on_leave,
  requests_reject_return (helper), reject_return_rate (derived %),
  turnaround_hours_sum/turnaround_hours_count (helper), avg_turnaround_hours (derived, giờ)`.
  Dimensions: `leave_type, department, company, employee, status`. Breakdown: `leave_type, status`.
- **Quỹ phép năm** (`/api/leave-balances/summary`): `overviewKpis: ['remaining']`.
  Metric keys: `granted, used, pending, remaining, usage_rate (derived %)`.
  Dimensions: `leave_type, company, department, employee`. Breakdown: `leave_type`.

## 6. Giới hạn/quyết định kỹ thuật tự chọn (không có trong câu hỏi mở của plan)

1. **Trend của "Định biên cuối kỳ" KHÔNG vẽ theo mốc** — khung dùng chung
   (`report_aggregate.drop_snapshot`, luật M1) bỏ MỌI `snapshot=True` khỏi `trend`/`groups` một
   cách triệt để (không có cơ chế "snapshot theo mốc"). Biểu đồ xu hướng của báo cáo Nhân sự vẽ
   "Vào mới"/"Nghỉ việc" (cộng được); "Định biên cuối kỳ" chỉ ở thẻ KPI Tổng. Không sửa khung
   dùng chung cho việc này (rủi ro đụng 3 phase song song khác), đã ghi rõ trong `notes` trả về
   và trong docstring.
2. **Quỹ phép năm: KHÔNG thêm `periodMode: 'year'`** thu hẹp bộ chọn kỳ còn "Năm nay/Năm
   trước/Tùy chọn năm" như plan gợi ý — backend đã tự quy mọi preset về NĂM của `date_to` nên
   chọn preset nào (kể cả "Tháng này") vẫn ra đúng số liệu của năm chứa ngày đó; `trend: []` đã
   được `ReportTrendChart` xử lý graceful SẴN (hiện khối "chưa có phát sinh", không vỡ layout,
   xem `components/report-trend-chart.tsx:53`) — giải pháp backend-only như plan ưu tiên, không
   đụng tệp dùng chung. Đánh đổi: nhãn kỳ trên URL có thể đọc "Tháng 9/2026" trong khi số liệu là
   của CẢ NĂM 2026 — cosmetic, không sai số liệu.
3. **Tạo thêm `employee/report_headcount_events.py`** ngoài danh sách file gốc — bắt buộc vì
   `report_service.py` vượt 200 dòng sau khi thêm SQL hiệu năng; file mới cùng chủ sở hữu
   (phase 04, module `employee`), không đụng file của phase khác.
4. Seniority bucket tính theo **thâm niên HIỆN TẠI** (so với hôm nay), dùng chung cho cả sự kiện
   "vào" lẫn "nghỉ" của một nhân sự — một lựa chọn hợp lý khi dimension này áp cho cả hai loại sự
   kiện, không phải lỗi.

## 7. Cổng kiểm

- Backend: `pytest test/backend/test_bao_cao_nhan_su.py test/backend/test_bao_cao_nghi_phep.py` → **12 passed**.
- Frontend: `npm run typecheck` → 0 lỗi (cả cây). `npx eslint src/modules/report` → 0 lỗi.
  `npx vitest run src/modules/report` → **139 passed** (18 file, gồm `report-catalog.test.ts`).

**Status:** DONE
**Summary:** 3 báo cáo Haravan Nhân sự/Nghỉ phép/Quỹ phép năm xong cả backend (SQL WHERE +
with_entities + số truy vấn cố định 9/4/4) lẫn frontend (3 trang + danh mục), 12 test backend +
139 test frontend xanh, typecheck/lint sạch. Index đề xuất liệt kê ở mục 3, chưa tạo migration.
**Concerns:** (1) `ReportCatalogEntry.entity` của "Nghỉ phép" phải là `employee` chứ không phải
`leave_request` do cách khớp mục menu CHA của `report-catalog.test.ts` — xem mục 2, đã ghi chú
đầy đủ trong code, không phải lỗi nhưng đáng để ý khi review bảo mật UI. (2) Trend "Định biên
cuối kỳ" không vẽ được theo mốc — hạn chế của khung dùng chung, không sửa trong phase này.

## 8. Vòng review 01/10/2026 — sửa theo yêu cầu coordinator (chỉ backend + test của agent này)

Không đụng frontend (trang leave-balance + khung FE do nhánh khác sửa — coordinator đã tự đổi
`report-catalog-hr.ts`'s entity về `leave_request` và đổi nhãn `purchase-report`/FE title khác,
KHÔNG đổi lại).

### H1 — Lọc công ty (cả 3 endpoint)
`company_id` đọc bằng `report.procurement_summary_rows.valid_company_id` (giá trị rác → 422) ở cả
3 controller, truyền xuống `build_summary(..., company_id=...)`, lọc `.filter(Model.company_id ==
company_id)` SAU `apply_scope` (chỉ thu hẹp). Áp cho MỌI truy vấn kể cả snapshot
(`employees_as_of`/`scoped_employee_query` của Nhân sự). Test: `TestLocCongTy` ở cả 2 tệp (chọn
công ty A không thấy công ty B; `company_id` rác → 422, gọi qua controller thật).

### H2 — Năm so sánh Quỹ phép LUÔN = `date_to.year - 1`
Trước đây `fetch` dùng `d_to.year` trực tiếp — với `compare=previous` + preset không phải
`this_year`/`last_year` (vd `this_month`), `compare_to` của khung CHUNG chỉ lùi 1 THÁNG nên vẫn
cùng năm, kéo theo so sánh "năm nay" với chính "năm nay". Sửa: `fetch` so `d_to == period.date_to`
để chọn năm hiện tại hay ép cứng `date_to.year - 1`, bỏ qua giá trị thật của `compare_to`. Test:
`TestQuyPhepSoSanhNamCoDinh` — preset `this_month`/`compare=previous`, xác nhận
`period.compare_to.year == 2026` (lùi tháng, KHÔNG phải năm trước) nhưng số liệu trả về vẫn đúng
2025 cho `compare`.

### M3 — "Đang làm" = status ≠ resigned, kể cả thiếu `resign_date`
`_not_resigned_cond` (trước là `or_(status != resigned, resign_date IS NULL, resign_date > as_of)`
— nhánh `resign_date IS NULL` SAI, luôn đúng nên hồ sơ resigned thiếu ngày lọt vào "đang làm" vĩnh
viễn) sửa thành: resigned + thiếu `resign_date` → KHÔNG đang làm, ở MỌI mốc `as_of`. Note cập nhật
câu chữ. Test cập nhật: thêm khẳng định `headcount_end == 0` cho hồ sơ đó.

### Mục 4 (phát hiện mới) — "Xem theo" phải hiện ĐỊNH BIÊN theo nhóm, kể cả nhóm không sự kiện
Đây là thay đổi lớn nhất. Thêm `employee/report_headcount_groups.py` (74 dòng):
`merge_group_headcount` gom `employees_as_of(...)` (đã có, tái dùng) qua ĐÚNG `DimensionSpec.key_of`
của chiều đang `group_by`, ghép 4 khóa thời điểm vào nhóm sẵn có, THÊM nhóm có người nhưng không sự
kiện (`new_hires=0, departures=0`), rồi SẮP LẠI `data["groups"]` theo `headcount_end` (khác
`rank_by="new_hires"` mặc định của khung). `merge_status_breakdown` áp cùng ý tưởng cho breakdown
"Theo trạng thái" (Low #1 — định biên theo trạng thái thay vì đếm sự kiện). Cả hai hàm chỉ dùng dữ
liệu đã tính SẴN (`employees_as_of` gọi đúng 1 lần/mốc, dùng chung cho Tổng LẪN từng nhóm) — không
thêm truy vấn SQL nào. `report_service.py` refactor: 4 snapshot (`date_to`, `date_from-1`,
`compare_to`, `compare_from-1`) tính MỘT LẦN ở đầu `build_summary`, tái dùng cho `snap()` callback
của khung, `_fill_period_totals` (nay `apply_headcount` dùng chung với groups) VÀ group-merge — số
truy vấn CUỐI CÙNG giữ NGUYÊN 9 câu (không tăng) dù thêm nhiều tính năng. Test: `TestNhomCoCau` —
phòng ổn định (3 người, không sự kiện) vẫn hiện `headcount_end=3`, xếp TRƯỚC phòng có 1 người mới.

### Mục 5 (low) — thâm niên theo ngày đúng + breakdown loại nghỉ theo ngày
- `seniority_bucket` giờ nhận `as_of` tường minh thay vì luôn `date.today()`; `vn_today()` mới
  (giờ VN qua `VN_OFFSET`, khớp `report_period.parse_period`) thay `date.today()` (UTC container).
- Sự kiện NGHỈ tính thâm niên tại `resign_date` (lúc rời đi), KHÔNG phải "hôm nay" — người nghỉ 10
  năm trước không "tích thêm thâm niên" sau khi đã thôi việc. Test: `TestThamNienTinhTaiNgaySuKien`.
- Snapshot theo nhóm (`employees_as_of`) tính thâm niên tại NGÀY SNAPSHOT (`as_of`), không phải
  hôm nay — tự động đúng vì dùng chung `seniority_bucket(hire_date, as_of)`.
- Breakdown "Top loại nghỉ" (Nghỉ phép) đổi từ xếp theo `rank_by` mặc định của khung ("requests",
  chỉ đếm loại CHÍNH của đơn) sang xếp theo TỔNG NGÀY ĐÃ DUYỆT tính từ hàng `"line"` (`_rank_leave_
  type_by_days`, tách vào `report_service.py`) — loại chỉ bao giờ là loại PHỤ (không phải loại
  chính của đơn nào) trước đây luôn rơi xuống đáy bảng xếp hạng dù dùng rất nhiều ngày. Test:
  `TestBreakdownLoaiNghiXepTheoNgay` (loại C chỉ là dòng phụ, 12 ngày > loại A luôn là loại chính,
  3 ngày — C phải đứng trước A).
- Nhãn `avg_turnaround_hours`: "Thời gian duyệt TB (giờ)" → "Thời gian duyệt TB" (giá trị đã tự
  ghi đơn vị, ví dụ "0,4 giờ"/"2 ngày" — nhãn lặp đơn vị là dư).

### File thêm (modularization, giữ mọi tệp < 200 dòng)
- `backend/app/modules/employee/report_headcount_groups.py` (74 dòng, mới) — mục 4.
- `backend/app/modules/leave/report_rows.py` (88 dòng, mới) — tách `LeaveRow`/`fetch_rows` khỏi
  `report_service.py` (216 → 138 dòng sau tách) vì H1 + mục 5 đẩy tệp gốc vượt 200 dòng.

### Số truy vấn CỐ ĐỊNH sau toàn bộ thay đổi (đo lại, `group_by="department"`)

| Endpoint | Trước review | Sau review |
|---|---|---|
| `GET /api/employees/summary` | 9 | **9** (không đổi — nhờ tái dùng 4 snapshot cho cả Tổng lẫn nhóm) |
| `GET /api/leave-requests/summary` | 4 | **4** |
| `GET /api/leave-balances/summary` | 4 | **4** |

### Cổng kiểm
`docker compose exec -T api python -m pytest test/backend/test_bao_cao_nhan_su.py
test/backend/test_bao_cao_nghi_phep.py -q` → **22 passed** (10 + 12, tăng từ 12 do thêm test H1/
H2/M3/mục 4/mục 5). File nguồn mới/sửa đều < 200 dòng; 2 tệp test (215/265 dòng) vượt nhẹ — cùng
mức với tiền lệ sẵn có trong repo (`test_bao_cao_thu_mua_theo_ky.py` 472 dòng), không tách thêm vì
chỉ được cấp đúng 2 tên tệp test.

**Status:** DONE
**Summary:** Đã sửa đủ H1 (lọc công ty cả 3 endpoint, 422 khi rác)/H2 (năm so sánh Quỹ phép ép
cứng date_to.year-1)/M3 (resigned thiếu ngày không tính đang làm)/mục 4 (định biên theo NHÓM, kể
cả nhóm không sự kiện, xếp theo headcount_end)/mục 5 (thâm niên đúng ngày, breakdown loại nghỉ
theo ngày, nhãn gọn) + yêu cầu nhỏ đổi nhãn "Thời gian duyệt TB". 22/22 test xanh, số truy vấn
SQL giữ nguyên cố định (9/4/4), không đụng file frontend nào.
**Concerns:** Không có vướng mắc chặn. Hai tệp test hơi vượt 200 dòng do giới hạn tên tệp được cấp
— chấp nhận được theo tiền lệ repo.
