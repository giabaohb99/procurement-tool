# `/api/work/summary` — đẩy CỘNG vào SQL GROUP BY ("gói B")

## Trạng thái: DONE

Mục tiêu: `/api/work/summary` (+ `/export`) nhận hàng ĐÃ GOM SẴN từ SQL thay vì nạp
mỗi task khớp kỳ thành một dict Python, output JSON y hệt, cùng gate quyền/phạm vi.
Bench gốc đo 100k task/100k PIC/kỳ 3 năm: 5-8s, 120-131MB Python
(`frontend-v2/plans/reports/fullstack-developer-261001-1103-load-test-8-bao-cao-moi.md`
§2 `/api/work/summary`). Target < 1.5s / < 40MB ở quy mô tương đương.

## 1. Thiết kế

Cùng ý tưởng cốt lõi với `survey/report_grouped_fetch.py`: `report_aggregate.aggregate()`
chỉ CỘNG `MetricSpec.value_of(r)` qua mọi "hàng" — GROUP BY ở SQL theo (ngày hiệu lực
giờ VN, chiều "Xem theo" hiện tại), trả `COUNT(*)`/`SUM(...)` làm "cnt"/"on_time_cnt"/...,
`value_of` đổi từ hằng `1` sang đọc thẳng các cột đã gộp.

**PIC là ngoại lệ bắt buộc tách riêng**: một task N PIC thì Tổng không được đếm N lần
(luật "totals cộng trực tiếp, không cộng lại từ groups" của `report_aggregate`), nhưng
`groups` theo PIC PHẢI fan N lần. Không gộp sẵn ở SQL theo (ngày, PIC) được vì sẽ làm
Tổng đếm dôi nếu dùng chung một bộ hàng cho cả hai nhu cầu. Giải pháp: khi
`group_by="pic"`, Tổng/Xu hướng tính từ `grouped_fetch_rows(..., group_by=None)` (đúng
số việc, không PIC) như MỌI `group_by` khác; `groups` tính RIÊNG ở `report_pic_groups.py`
— `GROUP BY employee_id` cho CẢ KỲ một lượt (không cần trục ngày, `groups` vốn không có
xu hướng theo thời gian), rồi ghép kỳ so sánh bằng `report_compute.merge_groups_by_key`
(tái dùng đúng hàm `build_report()` dùng nội bộ, không chép lại luật hòa điểm/mẫu số 0).

5 chiều còn lại (list/group/company/status/priority) chỉ MỘT giá trị/task nên gộp
thẳng ở SQL không rủi ro đếm dôi — cột GROUP BY chỉ thêm khi ĐANG active đúng chiều đó
(giữ nguyên nguyên tắc cũ "chỉ tra khi group_by đúng chiều"), "priority" cần LEFT JOIN
qua subquery `field_id IN (SELECT id FROM tab_work_label_field WHERE system_key='priority')`
(không cố định 1 field_id vì MỖI LIST có field priority riêng, nhiều id khác nhau).

**Portability UTC→VN**: không có biểu thức SQL chung cho SQLite/MySQL để cộng giờ vào
timestamp rồi lấy hiệu hai ngày — nhánh theo `db.bind.dialect.name` (cùng khuôn đã có
sẵn ở `core/utils.py`/`approval/flow_sync_service.py`), gói trong `report_sql_date.py`:
`vn_date_str` (MySQL: `DATE_FORMAT(DATE_ADD(col,INTERVAL 7 HOUR),'%Y-%m-%d')`; SQLite:
`date(col,'+7 hours')`, cả hai ép `type_=String()` tránh driver MySQL trả `datetime.date`
còn SQLite trả `str`) và `date_diff_days` (MySQL `DATEDIFF`; SQLite `julianday` trừ).
Đã kiểm trực tiếp qua kết nối MySQL thật (đọc, không ghi bảng nào) — khớp Python
`to_local_date`+VN_OFFSET tuyệt đối ở đúng biên 23:30 UTC nêu trong đề bài (§2 dưới).

`groups` hòa điểm: KHÔNG cố tái tạo đúng thứ tự của bản cũ — bản cũ cũng không có
`ORDER BY` tường minh (thứ tự phụ thuộc kế hoạch quét DB, chưa từng là hợp đồng). Mỗi
hàm GOM thêm `ORDER BY` theo khóa chiều tăng dần cho ổn định/tái lập; bài kiểm so khớp
sắp `groups` theo `key` ở CẢ HAI phía trước khi so bằng tuyệt đối.

## 2. Chứng minh tương đương

`report_rows.fetch_rows` (bản cũ) **chưa từng được commit vào git** (toàn bộ cụm
`work/report_*.py` đứng `??` trong `git status` trước khi tôi chạm vào — khác
`survey/report_grouped_fetch.py` còn giữ "đường cũ" sống song song cho tham số `q`).
Vì vậy không dùng được kỹ thuật "gọi cả 2 hàm, so `aggregate()`" như survey. Thay vào
đó: `test_bao_cao_cong_viec_gom_sql.py` tự dựng lại một ORACLE (tái hiện NGUYÊN VĂN
luật `fetch_rows`/`_priority_by_task`/`_pics_by_task` đã xóa — tôi có đủ nội dung gốc
từ lúc đọc tệp trước khi sửa) nạp mỗi task thành 1 dict (`cnt=1`), chạy qua CÙNG
`report_service._build_spec()`/`build_report` mà đường SQL dùng, rồi so khớp TOÀN BỘ
dict trả về với `compute_work_summary` thật — qua 3 bài kiểm × 7 `group_by`
(none/list/group/company/status/priority/pic) × 2 kiểu so sánh (previous/year) = 21 tổ
hợp, phủ: 2 PIC/task, 0 PIC/task, 4 độ ưu tiên, 3 trạng thái (OPEN/DONE/CANCELLED),
biên đúng-hạn 23:30 UTC, dữ liệu rơi vào cả kỳ hiện tại lẫn hai kỳ so sánh. Cả 21 tổ
hợp **IDENTICAL**. Thêm 1 bài kiểm số liệu tay (created/completed/on_time_rate/pic
breakdown) đọc được bằng mắt, không chỉ dựa vào so khớp hai bên.

Riêng dialect MySQL: kiểm trực tiếp `report_sql_date.vn_date_str`/`date_diff_days`
qua kết nối MySQL thật (biểu thức literal, không đụng bảng nào) → `'2026-05-10'`/`9`,
khớp Python. Chạy thêm `compute_work_summary` thật với MySQL thật (nhân sự có thật,
7 `group_by`, kỳ 3 năm, `compare=year`) — không lỗi SQL, `created`/`completed` ổn định
(18/12) bất kể `group_by`.

## 3. Benchmark TRƯỚC/SAU (50k task, SQLite in-memory, kỳ 2023-10-01→2026-09-30, `compare=year`)

Script throwaway (không commit) dựng lại `fetch_rows` cũ y hệt bên cạnh code mới, đo
`time.perf_counter`/`tracemalloc` trong cùng tiến trình:

| Kịch bản | TRƯỚC (từng task) | SAU (gom SQL) | Cải thiện |
|---|---:|---:|---:|
| `group_by=none` | 9,034 ms / 58.3 MB | **339.6 ms / 1.60 MB** | **26.6×** / **36.4×** |
| `group_by=pic` | 13,100 ms / 67.3 MB | **468.2 ms / 1.29 MB** | **28.0×** / **52.2×** |

Vượt xa mục tiêu (<1.5s/<40MB) ở cả hai kịch bản nặng nhất. MySQL rerun ở quy mô bench
đầy đủ (100k/100k, container riêng) để agent khác thực hiện theo phân công.

## 4. Files

- Mới: `backend/app/modules/work/report_sql_date.py` (30 dòng) — 2 hàm dialect-branch dùng chung.
- Mới: `backend/app/modules/work/report_grouped_fetch.py` (145 dòng) — GOM SQL cho 5 chiều
  không-PIC + totals/trend chung.
- Mới: `backend/app/modules/work/report_pic_groups.py` (95 dòng) — `groups` riêng cho PIC.
- Sửa: `backend/app/modules/work/report_service.py` (186 dòng) — `_build_spec()` đổi `value_of`
  sang đọc `cnt`/`*_cnt`/`*_sum`; `compute_work_summary` gọi `grouped_fetch_rows` +
  rẽ nhánh PIC.
- Sửa: `backend/app/modules/work/report_rows.py` (109 dòng, từ 195) — xóa `fetch_rows`/
  `_priority_by_task`/`_pics_by_task`/`_TASK_COLS` (chết sau khi gộp), giữ nền scope +
  tra tên dùng chung.
- Không sửa: `backend/app/modules/work/report_controller.py` — hợp đồng `compute_work_summary`
  không đổi.
- Mới: `test/backend/test_bao_cao_cong_viec_gom_sql.py` (302 dòng) — equivalence 21 tổ hợp
  + 1 bài số liệu tay.

## 5. Tests

`docker compose exec -T api python -m pytest test/backend/test_bao_cao_cong_viec*.py -q`
→ **14 passed** (10 cũ không đổi gì + 4 mới), 0 fail. `pyflakes` sạch trên mọi tệp sửa/mới.
Không chạy full `test/backend` (shared laptop, chỉ phần vừa sửa theo luật CLAUDE.md).

## Concerns

1. Không còn "đường cũ" sống song song trong mã nguồn để so trực tiếp qua git diff (file
   chưa từng commit) — equivalence dựa vào oracle tôi tự viết lại từ trí nhớ đọc tệp gốc,
   không phải một `git show` khách quan. Đã bù bằng: oracle viết tỉ mỉ theo đúng từng dòng
   tôi đã Read trước khi xóa, cộng bài kiểm "số liệu tay" độc lập không phụ thuộc oracle.
2. MySQL benchmark ở quy mô bench đầy đủ (100k/100k, container riêng `mysql:8.0`) chưa
   chạy trong phiên này — theo phân công của task, để agent khác thực hiện. Đã bù bằng
   kiểm trực tiếp dialect branch + smoke test `compute_work_summary` qua MySQL thật (dữ
   liệu nhỏ, không benchmark khối lượng lớn).
3. `groups` khi hòa điểm (nhiều nhóm cùng giá trị chỉ số xếp hạng) không giữ đúng thứ tự
   của bản cũ — vì bản cũ CHƯA BAO GIỜ cam kết thứ tự đó (không `ORDER BY` tường minh).
   Bài kiểm equivalence chủ động sắp `groups` theo `key` trước khi so, để không đỏ vì một
   quy ước chưa từng tồn tại; FE hiển thị `groups` không phụ thuộc thứ tự hòa điểm (sort
   theo giá trị số, không theo id).
