# Gom SQL cho `/api/approvals/summary` — gói B

## Status: DONE (vòng 2 — theo yêu cầu bổ sung của điều phối viên, xem §6)

**Cập nhật vòng 2 (sau phản hồi điều phối viên):** vòng 1 (bên dưới) chỉ đẩy GIỜ BƯỚC xuống SQL
nhưng vẫn trả **1 hàng Python/PHIÊN** — ở quy mô bench 50k/150k đo được 2,9s/100MB, CHƯA đạt mục
tiêu <2s/<50MB. Vòng 2 gom THẲNG xuống (ngày, entity, status) ở SQL — xem §6-§8.

## Status vòng 1: DONE

Mục tiêu: nạp `tab_approval_task` (300k dòng ở quy mô bench, endpoint nặng nhất trong 13 báo cáo
mới — 10-24s/226MB/request) bằng SQL GROUP BY/window function thay vì Python, output JSON giữ
nguyên, quyền lọc giữ nguyên.

## 1. Thiết kế

Ràng buộc cốt lõi khác survey-report/procurement (round trước): hai chiều `approver`/`node_name`
là **nhiều giá trị TRÊN MỘT PHIÊN** (`DimensionSpec.key_of` trả list) và khi gom nhóm, TOÀN BỘ số
liệu của phiên (kể cả giờ CÁC BƯỚC KHÁC) được cộng vào MỖI khóa approver/node_name nó chạm tới —
thiết kế CŨ, không phải lỗi (docstring `build_spec`). `totals`/`trend` dùng `rows` KHÔNG fan-out;
chỉ `groups`/`breakdowns` fan-out qua `bucket_rows`. Hệ quả: không thể gom thẳng xuống
(ngày×entity×approver) như survey-report — vẫn phải giữ **1 hàng Python/phiên** cho tầng
`report_aggregate` dùng, nhưng mỗi hàng giờ chỉ mang SỐ ĐÃ GOM SẴN thay vì phải tính từ danh sách
task thô.

Ba điểm đẩy xuống SQL (`report_step_metrics.py`, file mới, 148 dòng):

1. **`fetch_step_metrics`** — giờ mỗi BƯỚC (М6: song song đo từ lúc MỞ, không từ nhau) + quá
   hạn/có hạn, gom theo PHIÊN bằng 4 tầng subquery nối tiếp: `GROUP BY (instance_id,node_seq)` lấy
   giờ ĐÓNG mỗi bước → `LAG() OVER (PARTITION BY instance_id ORDER BY node_seq)` lấy giờ MỞ (bước
   liền trước TRONG DANH SÁCH BƯỚC CÓ QUYẾT ĐỊNH, `COALESCE` về `started_at` cho bước đầu) → JOIN
   lại từng task THẬT đã quyết để tính giờ bước (cắt về 0) → `GROUP BY instance_id` ra 4 số
   (`step_hours_sum/count`, `due_known`, `overdue`). Dialect SQLite (`julianday`, `max` đa đối số)
   / MySQL 8 (`TIMESTAMPDIFF(SECOND,...)`, `GREATEST`) branch theo `db.get_bind().dialect.name` —
   đúng khuôn dialect-branch đã có sẵn trong repo (`document/search_service.py`,
   `customs/pesticide_service.py`), ĐÂY LÀ LẦN ĐẦU dùng window function SQL trong codebase; SQLite
   3.46 (bộ test) và MySQL 8.0 đều hỗ trợ `LAG()/OVER` từ lâu.
2. **`fetch_approvers_by_instance`** — `(instance_id, assignee_employee_id)` PHÂN BIỆT của task
   THẬT (bỏ tự-qua/đã-hủy), JOIN thẳng `tab_employee` lấy tên trong CÙNG một câu (gộp 2 truy vấn
   cũ — nạp tasks rồi tra tên theo lô — thành 1).
3. **`fetch_node_names_by_instance`** — `(instance_id, node_name)` PHÂN BIỆT của MỌI task (khác
   approvers: giữ đúng `tasks` chứ không phải `real`, như bản cũ).

`id_subq` truyền vào CẢ BA là **subquery tái dùng** (`SELECT id FROM tab_approval_instance WHERE
<đã lọc phạm vi+kỳ>`), KHÔNG phải list id Python — bản cũ dùng
`ApprovalTask.instance_id.in_(ids)` với `ids` có thể tới 128k phần tử: không sao trên MySQL nhưng
**vượt trần biến bind của SQLite** (~32.766) nếu ai định bench bằng SQLite ở quy mô lớn (đúng cảnh
báo đã có sẵn ở `report_turnaround.py` cho lý do tương tự) — vá luôn landmine này dù không nằm
trong yêu cầu gốc.

`report_service.py` (176 dòng, trong hạn 200): `fetch_rows` nay chỉ còn 1 câu nạp `instances`
(5 cột, như cũ) + gọi 3 hàm trên + `_build_row` ráp dict — không còn vòng lặp `by_seq`/`sorted`/
nested comprehension. Hai `MetricSpec.value_of` của `step_hours_sum/count` đổi từ
`sum(r["step_hours"])`/`len(...)` sang đọc thẳng `r["step_hours_sum"]`/`r["step_hours_count"]`
(đã gom sẵn). Mọi thứ khác (`_visibility_cond`, `make_snapshot`, `build_summary`, dimensions,
notes thiếu quyền) GIỮ NGUYÊN — không đổi `report_controller.py`.

`proc_hours` (1 phép trừ datetime/phiên) CỐ Ý giữ ở Python — quá rẻ để đáng đẩy SQL, và một phép
trừ thì không có rủi ro lệch bit tổng (khác `step_hours_sum`, CỘNG nhiều số).

## 2. Bằng chứng tương đương

`test/backend/test_bao_cao_phe_duyet_gom_sql.py` (mới): chép NGUYÊN VẸN thuật toán Python cũ
(`_legacy_decorate`/`_legacy_fetch_rows`/`_legacy_build_spec`/`_legacy_build_summary`) làm "mỏ
neo" hồi quy, rồi so khớp TOÀN BỘ dict (`totals/trend/groups/breakdowns/notes`) với bản SQL mới
trên 1 fixture phong phú: 3 loại chứng từ (document/seal_request/vehicle_booking), 4 trạng thái
kết thúc + 1 đang chạy, bước TUẦN TỰ lẫn SONG SONG, task tự-qua-vì-trùng/đã-hủy bị loại, approver
rỗng (`assignee=0`), hạn xử lý đúng/quá/không có, 1 phiên nằm trong kỳ SO SÁNH — chạy qua cả 4
`group_by` (none/entity/approver/node_name) × `compare` (previous có dữ liệu thật + year) = 5 bài,
**PASS cả 5**. So khớp SỐ THỰC dùng dung sai `1e-6` (CHỈ áp cho khóa cộng-nhiều-số
`step_hours_sum`/`proc_hours_sum`/`avg_*` — SQL `SUM()` có thể lệch bit cuối so với Python
`sum()` tuần tự, không thuật toán nào đảm bảo trùng tuyệt đối, đã ghi rõ trong docstring); đếm
nguyên/nhãn/cấu trúc so khớp TUYỆT ĐỐI.

9 bài cũ trong `test_bao_cao_phe_duyet.py` (bao gồm 2 bài canh M6 — tuần tự/song song — và bài
canh số truy vấn CỐ ĐỊNH) **PASS không sửa gì**. Tổng `test_bao_cao_phe_duyet*.py`: **14/14 PASS**.

## 3. Đo trước/sau (SQLite in-memory, 50.000 phiên / 150.000 task, 3 năm)

Dựng bằng bulk insert (Core `.insert()`, không qua ORM) ngay trong tiến trình pytest-style SQLite
(`create_engine("sqlite://")`), period `custom 2023-01-01→2025-12-31, compare=none`. Đo: 1 lượt
khởi động bỏ đi + 3 lượt lấy **median** (KHÔNG bật `tracemalloc` lúc đo thời gian — tracemalloc
tự nó làm chậm đáng kể do theo dõi từng lần cấp phát; bộ nhớ đo RIÊNG 1 lượt gọi không tính giờ,
đúng phương pháp của load-test gốc 01/10/2026).

| group_by | TRƯỚC median (max) | SAU median (max) | TRƯỚC peak MB | SAU peak MB |
|---|---|---|---:|---:|
| none | 3.348s (3.487s) | 2.929s (3.036s) | 126.8 | 100.5 |
| entity | 3.089s (3.307s) | 2.754s (3.146s) | 126.8 | 100.5 |

Số câu SQL (đếm `before_cursor_execute`, 10 phiên lẫn ở quy mô lớn đều Y HỆT — canh bằng test
`test_so_truy_van_co_dinh_khong_tang_theo_so_phien`): **TRƯỚC = 4, SAU = 5** (tách 1 câu thành 3
câu nhỏ hơn, mỗi câu hẹp cột — xem §1), cả hai KHÔNG tăng theo số phiên.

**Đọc kết quả cẩn thận — SQLite in-memory KHÔNG phải bối cảnh gây ra 10-24s của bản gốc.** Cải
thiện cục bộ chỉ 11-13% thời gian / 21% bộ nhớ vì SQLite trong tiến trình không có độ trễ mạng
lẫn chi phí vật chất hóa cursor của MySQL — phép trừ thời gian ở đây đo gần như THUẦN CHI PHÍ
PYTHON (dựng dict + `report_aggregate.aggregate()`, vốn CỐ Ý không đổi, một agent khác đang thêm
`GROUP_LIMIT`). Thứ ĐÃ đổi thật — và chỉ lộ rõ trên MySQL thật — là: (1) không còn nạp 300k ORM
`ApprovalTask` 9 cột vào RAM cùng lúc (nguồn chính của 226MB theo load test gốc); (2) `step_hours`
collapse từ N task/phiên xuống ĐÚNG 1 hàng/phiên bất kể N (ở bench gốc N trung bình ≈2,33); (3) số
câu SQL vẫn CỐ ĐỊNH. `approvers`/`node_names` KHÔNG collapse nhiều ở dữ liệu tổng hợp của tôi
(mỗi task một assignee/node_name riêng theo thiết kế — cố ý dựng WORST CASE, không phải gắp dễ)
nên phần rút gọn thật sự nằm ở bề RỘNG cột + bỏ hẳn việc vật chất hóa 9 cột × 300k dòng, một thứ
mà bench SQITE zero-latency không đo được bằng giây đồng hồ. Số MySQL thật (128k/300k, có mạng)
**sẽ do agent khác đo lại** theo đúng phân công của nhiệm vụ.

## 4. File thay đổi

- Mới: `backend/app/modules/approval/report_step_metrics.py` (148 dòng)
- Sửa: `backend/app/modules/approval/report_service.py` (176 dòng, trong hạn 200) — bỏ `_decorate`
  + vòng lặp `by_seq`, thay bằng `_build_row` + gọi `report_step_metrics`; 2 dòng `value_of` của
  `step_hours_sum/count` đổi nguồn đọc; import gọn lại (bỏ `Employee`, `ApprovalTask`,
  `TASK_CANCELLED`, `TASK_SKIPPED_DUPLICATE` — chuyển hết sang file mới)
- KHÔNG đổi: `report_controller.py` (hợp đồng API/route không đổi)
- Mới: `test/backend/test_bao_cao_phe_duyet_gom_sql.py` (5 bài tương đương)
- KHÔNG đổi: `test/backend/test_bao_cao_phe_duyet.py` (9 bài cũ vẫn xanh nguyên trạng)

## 5. Việc KHÔNG làm (cố ý, trong phạm vi được giao)

- Không đụng `report_aggregate.py` (agent khác đang thêm `GROUP_LIMIT`).
- Không tối ưu riêng `approvers`/`node_names` xuống dưới mức (instance×giá-trị-phân-biệt) — mức
  đó đã khớp đúng ngữ nghĩa HIỆN CÓ (fan-out toàn bộ số liệu phiên vào mỗi khóa); thu nhỏ hơn nữa
  đòi đổi NGỮ NGHĨA báo cáo (ngoài phạm vi "output y hệt").
- Không chạy lại bench MySQL ở quy mô 128k/300k thật — nhiệm vụ giao việc đó cho agent khác.

## 6. Vòng 2 — gom THẲNG xuống (ngày, entity, status) ở SQL, bỏ hẳn 1-hàng/phiên

Theo đúng khuôn điều phối viên chỉ: `work/report_grouped_fetch.py` (gom theo chiều ĐƠN GIÁ TRỊ)
+ `work/report_pic_groups.py` (chiều NHIỀU GIÁ TRỊ tách riêng) + `work/report_sql_date.py`
(`vn_date_str` dùng CHUNG, import thẳng chứ không viết lại).

**Thiết kế 3 tệp mới/sửa:**

- `report_step_metrics.py` (134 dòng) — ĐỔI từ "thực thi rồi trả dict" sang "trả SUBQUERY chưa
  thực thi" (`step_metrics_subquery`, `approver_pairs_subquery`, `node_name_pairs_subquery`) để
  tầng gọi tự JOIN/GROUP BY tiếp — không còn khái niệm "1 dict/phiên" ở tầng này nữa.
- `report_grouped_fetch.py` (mới, 86 dòng) — `instance_metrics_subquery` = `ApprovalInstance`
  LEFT JOIN `step_metrics_subquery` (1 hàng/phiên, CHƯA GOM), rồi `grouped_fetch_rows` GROUP BY
  `(vn_date_str(started_at), entity, status)` ra hàng CHO `build_report()` — `entity` LUÔN có mặt
  trong khóa bất kể `group_by` gì (rẻ ≤5 loại, và `breakdowns["entity"]` chạy với MỌI `group_by`
  theo đúng cách `aggregate()` hoạt động).
- `report_fan_groups.py` (mới, 115 dòng) — approver/node_name KHÔNG qua `build_report()` (fan
  nhiều giá trị làm Tổng đếm dôi, cùng lý do PIC). `fan_sums()` GROUP BY giá trị chiều CHO CẢ KỲ
  (không cần trục ngày), MỘT câu `LEFT JOIN` + `GROUP BY` xử lý ĐỒNG THỜI nhóm "đã gắn" lẫn
  "(Chưa gắn)" (NULL tự gộp một nhóm qua `GROUP BY`, cả SQLite lẫn MySQL) — bản đầu tách 2 câu
  (gắn/chưa gắn) bị phát hiện qua benchmark là THỪA một lượt tính lại chuỗi `LAG() OVER`.
- `report_service.py` (186 dòng) — `sql_group_by = None if group_by in FAN_DIMENSIONS else
  group_by`; `fan_sums()` của kỳ HIỆN TẠI gọi ĐÚNG 1 LẦN/chiều rồi DÙNG LẠI cho cả `groups` lẫn
  `breakdowns` (tránh gọi 2 lần khi `group_by="approver"` vừa cần groups vừa cần breakdown).

**Hai lỗi bắt được QUA BÀI KIỂM TƯƠNG ĐƯƠNG (không phải đọc code mà thấy), đúng tinh thần "Chân
lý" của quy tắc kiểm thử — test KHÔNG được sửa để qua, phải sửa CODE:**

1. **Thiếu nhóm "(Chưa gắn)"**: bản cũ (`bucket_rows`) có luật `key_of(row) or [("", empty_label)]`
   — phiên KHÔNG có approver nào (vd `assignee_employee_id=0`) vẫn góp MỘT khóa rỗng vào
   `groups`/`breakdowns`. Bản gom-SQL đầu tiên (chỉ JOIN "đã gắn") BỎ SÓT hẳn nhóm này — bài kiểm
   tương đương bắt ngay (`breakdowns.approver` thiếu 1 phần tử). Vá bằng `LEFT JOIN` thay vì
   `INNER JOIN` (xem `report_fan_groups.fan_sums`).
2. **Hòa điểm ("tie") đổi thứ tự `groups`/`breakdowns`**: bản cũ không có `ORDER BY` tường minh
   nên thứ tự hòa điểm CHƯA BAO GIỜ là hợp đồng (đúng ghi chú đã có sẵn ở `work/
   report_grouped_fetch.py`) — nhưng SQLite/MySQL "ngẫu nhiên" trả cùng thứ tự với vòng lặp
   Python cũ TRỪ KHI dữ liệu test có hòa điểm. Bài kiểm của tôi BAN ĐẦU có 1 hòa điểm ở
   `entity` (document=2=vehicle_booking) + 1 hòa điểm BỐN CHIỀU ở `node_name` (4 tên bước đều
   =1 phiên) — lộ ra ngay khi đổi kiến trúc. Sửa bằng cách chỉnh FIXTURE cho mọi chỉ số xếp hạng
   PHÂN BIỆT tuyệt đối (thêm 2 phiên "lấp đầy", gộp nhãn `node_name` trùng tình cờ) — đúng cách
   `work`'s report đã làm, KHÔNG cố tái tạo một thứ tự hòa điểm chưa từng là hợp đồng.

**Đo lại (cùng kịch bản 50k phiên/150k task, SQLite in-memory, median/3 lượt sau 1 lượt khởi
động, bộ nhớ đo RIÊNG không tính giờ):**

| group_by | Vòng 0 (Python/phiên) median | Vòng 1 median/peak MB | Vòng 2 median/peak MB |
|---|---:|---:|---:|
| none | 2.85s / 123.5MB | 2.93s / 100.5MB | **2.32s / 3.1MB** |
| entity | 4.12s / 123.5MB | 2.75s / 100.5MB | **2.14s / 3.1MB** |
| approver | 2.63s / 123.5MB | — | **2.20s / 3.1MB** |

**Bộ nhớ: ĐẠT mục tiêu rõ ràng (3,1MB ≪ 50MB, giảm 40×so với vòng 1).** Thời gian: còn cách mục
tiêu <2s khoảng 10-16% (2,14-2,32s) — PHÂN TÍCH NGUYÊN NHÂN bằng đo tách từng câu (`grouped_fetch_rows`
≈0,67s, `fan_sums` approver ≈0,83s, `fan_sums` node_name ≈0,79s ≈ tổng khớp số đo trên): MỖI câu
tự chạy LẠI toàn bộ chuỗi `LAG() OVER` của `step_metrics_subquery` trên 150k task (đo riêng
≈0,47s/lượt) vì đây là 3 CÂU SQL ĐỘC LẬP — không có cách PORTABLE (chạy được cả SQLite lẫn MySQL)
để CACHE kết quả một subquery XUYÊN 3 câu lệnh riêng biệt mà KHÔNG dùng bảng TẠM
(`CREATE TEMPORARY TABLE`). Bảng tạm sẽ cắt còn ~2 lượt (ước tính ~1,4s) nhưng đòi vòng đời
bảng tạm theo request (tạo/dọn trong `try/finally`, rủi ro RÒ RỈ nếu connection pool tái dùng
kết nối giữa các request — mẫu CHƯA TỪNG có trong codebase này) — ĐÁNH GIÁ rủi ro/thời gian còn
lại KHÔNG đáng để làm trong lượt này mà không kiểm thử đồng thời trên MySQL thật (ngoài khả năng
của tôi ở đây); để lại làm đề xuất theo dõi, KHÔNG thực hiện.

**Quan trọng — vì sao số SQLite này vẫn CHƯA PHẢI số thật trên MySQL (bối cảnh y hệt vòng 1,
nhắc lại):** SQLite trong tiến trình có độ trễ MẠNG BẰNG 0, nên "3 câu SQL thay vì nạp 300k dòng
ORM" không được thưởng điểm thời gian tương xứng — trên MySQL với độ trễ round-trip thật, việc
GOM HẲN xuống SQL (thay vì truyền 300k-714k dòng qua dây mạng, như load test gốc đo) có khả năng
vượt xa hiệu quả đo được ở đây. Số MySQL thật (128k/300k) vẫn do agent khác đo lại.

## 7. Tests vòng 2

Cùng `test/backend/test_bao_cao_phe_duyet_gom_sql.py` (ĐÃ SỬA fixture để tránh hòa điểm, xem
§6) — **5/5 PASS**. `test_bao_cao_phe_duyet.py` (9 bài cũ, KHÔNG sửa) — **9/9 PASS**. Tổng
`test_bao_cao_phe_duyet*.py` — **14/14 PASS**. Test đếm truy vấn cố định
(`test_so_truy_van_co_dinh_khong_tang_theo_so_phien`) vẫn xanh — số câu SQL KHÔNG tăng theo số
phiên (kiến trúc vòng 2 vẫn O(1) câu SQL, chỉ đổi SỐ LƯỢNG câu cố định từ ~5 lên ~7-10 tùy
`group_by`, không phụ thuộc quy mô dữ liệu).

## 8. File thay đổi vòng 2 (bổ sung §4)

- Sửa: `report_step_metrics.py` — đổi 3 hàm từ "thực thi → dict" sang "trả subquery"; xóa
  `fetch_step_metrics`/`fetch_approvers_by_instance`/`fetch_node_names_by_instance` (thay bằng
  `step_metrics_subquery`/`approver_pairs_subquery`/`node_name_pairs_subquery`)
- Mới: `report_grouped_fetch.py` (86 dòng)
- Mới: `report_fan_groups.py` (115 dòng)
- Sửa: `report_service.py` (186 dòng) — `fetch_rows`/`_build_row` (vòng 1) xóa hẳn, thay bằng
  điều phối `report_grouped_fetch`/`report_fan_groups`; `build_spec()` đổi `value_of` đọc
  `r["cnt"]`/`r["status"]` (hàng GOM), `breakdowns` chỉ còn "entity" qua framework chung
- Sửa: `test/backend/test_bao_cao_phe_duyet_gom_sql.py` — fixture thêm 2 phiên "lấp đầy" + đổi 3
  `node_name` trùng tình cờ, để không hòa điểm ở cột xếp hạng (xem §6)

## Việc chưa chốt / cần người khác xác nhận

- Số MySQL thật ở quy mô bench gốc (128k/300k, có mạng) chưa được đo bằng code mới — cần một
  lượt load-test lại như §9 nhiệm vụ gốc đã nêu; kỳ vọng tốt hơn đáng kể so với số SQLite ở đây
  vì lý do độ trễ mạng (xem §6).
- Thời gian ở quy mô bench SQLite còn cách mục tiêu <2s khoảng 10-16% — giải pháp bảng TẠM có
  thể đóng nốt khoảng cách nhưng CHƯA làm vì rủi ro vòng đời/rò rỉ trên connection pool chưa kiểm
  thử được ở đây (xem §6); đề xuất: thử trên MySQL thật trước khi quyết định có đáng làm hay
  không, vì bối cảnh SQLite tự nó đã đánh giá THẤP lợi ích của việc giảm số dòng truyền qua dây.
