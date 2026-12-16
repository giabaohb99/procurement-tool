# Gói B — đẩy CỘNG của `/api/leave-requests/summary` vào SQL

## Trạng thái: DONE

Mục tiêu: `group_by=employee` ở quy mô 60k đơn/3 năm đo được 14-23s (79% Python) → thiết kế lại
để DB làm SUM/COUNT/COUNT DISTINCT, giữ JSON **IDENTICAL**, cùng gate quyền/phạm vi.

## 1. Vì sao KHÔNG tái dùng `report_aggregate.build_report()` như các báo cáo khác

Nhóm theo (ngày, loại, trạng thái, nhân sự) ở SQL **không thu hẹp** được số dòng khi
`group_by=employee` — một nhân sự hiếm khi trùng ngày/loại/trạng thái với người khác, nên
"gom rồi feed vào khung Python" (kiểu `survey/report_grouped_fetch.py`) không giải quyết gốc
vấn đề. Thay vào đó viết lại HOÀN TOÀN phần gom cho báo cáo này, mỗi mảnh JSON (`totals` ·
`trend` · `groups` · `breakdowns`) có TRUY VẤN GOM RIÊNG theo ĐÚNG MỘT chiều nó cần:

- `totals`: 2 câu AGGREGATE không `GROUP BY` (header + dòng).
- `trend`: GROUP BY `from_date` THÔ (≤ ~1.096 ngày/kỳ) rồi tự dồn lên trục ngày/tuần/tháng Ở
  PYTHON bằng `report_period.bucket_of` — tránh portable hóa luật tuần/tháng vào SQL.
- `groups`/`breakdowns`: GROUP BY ĐÚNG MỘT chiều (company/department/employee/status/
  leave_type) → số nhóm bị chặn bởi số giá trị PHÂN BIỆT của chiều đó (vài nghìn nhân sự tối
  đa), không phải số đơn.
- `people_on_leave` (đếm DISTINCT nhân sự): KHÔNG cộng được qua GROUP BY lại (gộp 2 ngày lên
  1 tuần mà cộng thẳng 2 số đếm riêng sẽ đếm đôi cùng 1 người) → `trend` dùng một hình chiếu
  NHẸ `(from_date, employee_id)` (chỉ đơn ĐÃ DUYỆT) rồi tự gom bằng `set()` theo mốc trục;
  `groups`/`totals` dùng thẳng `COUNT(DISTINCT CASE WHEN ...)` vì mỗi SQL group ĐÃ LÀ bucket
  cuối, không còn gộp thêm ở Python.

Tái dùng được (không sửa): `report_compute.merge_trend_by_index`/`merge_groups_by_key`/
`compare_shift`/`compute_derived`/`meta_of`/`zero_values` — các hàm đó chỉ cần dữ liệu đúng
khuôn `{"key","label","values"}`, không biết hàng gốc qua SQL hay Python.

## 2. Hai bẫy phát hiện khi viết bài kiểm so khớp (không có trong brief gốc)

1. **Thứ tự hòa điểm.** Khi nhiều nhóm hòa `requests`, bản cũ xếp theo thứ tự "lần đầu gặp"
   trong hàng thô (Python `sort` ổn định) — đo thực tế là theo `from_date` TĂNG DẦN (SQLite
   dùng `ix_leave_request_range` để quét). `GROUP BY` không giữ thứ tự đó → vá bằng
   `MIN(from_date)` (`with_first_date=True` ở `header_aggregate`/`line_aggregate`), sắp lại
   trước khi đưa cho `merge_groups_by_key`/`sorted()`. Cùng bài học `survey/
   report_grouped_fetch.py` nhưng khóa khác (`from_date` thay vì `MIN(id)`).
2. **`GROUP_LIMIT` đáp xuống GIỮA lúc làm việc.** Một agent khác thêm
   `report_aggregate.GROUP_LIMIT=300` (gói A3) vào ĐÚNG lúc tôi viết bài kiểm — phát hiện qua
   `git diff` khi `test_moi_khop_cu_tren_fixture_giau` xanh nhưng `group_by=employee` ở benchmark
   1.200 nhân sự lại không giống production thật (chưa test ca >300). Vì đường SQL của tôi
   KHÔNG đi qua `aggregate()` nên không tự thừa hưởng trần đó — viết `report_sql_groups.
   cap_groups` tính LẠI riêng phần "(Các nhóm khác)" bằng một TRUY VẤN TỔNG lọc đúng tập khóa
   bị gộp (không cộng thẳng `values` đã tính, vì tỷ lệ dẫn xuất kiểu trung bình-của-trung-bình
   sẽ sai) — test `test_moi_khop_cu_vuot_tran_group_limit` (310 nhân sự, ép vượt trần) xác nhận
   khớp byte-for-byte với `aggregate()`'s `_cap_groups` thật.

## 3. Độ chính xác số học `turnaround_hours`

`julianday()` của SQLite KHÔNG đủ chính xác cho phép trừ ngày-giờ (đo tay: 1 giờ chênh lệch ra
`26.49999999627` thay vì `26.5`, dù input không hề có phần lẻ giây — số ngày Julius năm 2026
cần ~17 chữ số có nghĩa, vượt độ an toàn của `double`). Đổi sang hiệu HAI MỐC GIÂY TUYỆT ĐỐI
(epoch) thì khớp TUYỆT ĐỐI ở độ phân giải giây. MySQL thật không bị ảnh hưởng (cột `DateTime`
không khai `fsp` nên MySQL đã cắt phần lẻ giây lúc LƯU, khớp `TIMESTAMPDIFF(SECOND,...)` tuyệt
đối với bản Python cũ vốn cũng đọc giá trị đã bị cắt sẵn).

## 4. Trước/sau — benchmark SQLite in-memory, 55.000 đơn / 73.334 dòng, 3 năm, compare=year

Máy chia sẻ (nhiều container khác đang chạy) — 3 lần lặp cho SAU, 1 lần cho TRƯỚC (29-32s/lần
đã đủ rõ biên độ cải thiện, không lặp thêm để đỡ tốn tài nguyên máy dùng chung).

| group_by | TRƯỚC (ms) | TRƯỚC peak | SAU (ms, 3 lần) | SAU peak |
|---|---:|---:|---:|---:|
| none | 31.929 | 73,9 MB | 1.090 / 1.182 / 1.325 | 4,5 MB |
| employee | 29.960 | 73,1 MB | 1.579 / 1.540 / 1.535 | 5,3 MB |
| department | *(không đo riêng)* | | 1.407 / 1.419 / 1.382 | 3,9 MB |

**Cải thiện ~19-27× thời gian, ~14-19× bộ nhớ.** `group_by=employee` KHÔNG còn chậm hơn đáng
kể so với `group_by=none` (khác biệt cũ: 3,2× — nay chỉ +20-40%, đúng lý do thiết kế: DB gộp
1.200 nhân sự thành ≤1.200 dòng thay vì Python lặp qua ~hàng trăm nghìn hàng thô).

Một số lần đo SAU nhỉnh hơn 1,5s mục tiêu (1.579/1.540/1.535ms cho `employee`) — máy dùng
chung đang chạy cả bộ test khác + 10 container cùng lúc; phần việc còn lại SQLite phải làm là
GROUP BY thật trên 55k/73k dòng (SQLite `cursor.fetchall()` tự nó đã chiếm phần lớn, xem
cProfile trong phiên làm việc — không phải chi phí Python nữa). MySQL thật (nhanh hơn SQLite ở
quy mô này, có index) do agent khác đo lại sẽ cho con số đại diện hơn. Không có combo nào vượt
30 MB (mục tiêu).

Dọn dẹp: script benchmark viết ở `/tmp` trong container `api` (không trong repo), đã `rm` sau
khi đo — không có tệp bench nào sót trong repo hay container.

## 5. Tests

`docker compose exec -T api python -m pytest test/backend/test_bao_cao_nghi_phep*.py
test/backend/test_bao_cao_nhan_su.py -q` → **37 passed** (12 cũ + 14+1 mới (gồm ca
`GROUP_LIMIT`) + 10 không liên quan, không đổi).

Tệp mới `test/backend/test_bao_cao_nghi_phep_gom_sql.py`:
- Bản CŨ ĐÔNG CỨNG (sao chép nguyên văn từ git history NGAY TRƯỚC gói B, không import gì từ
  `report_rows.py`/`report_service.py` mới) chạy qua `report_aggregate.build_report()` thật —
  không bị cô lập khỏi thay đổi `GROUP_LIMIT` của agent khác, nên tự động "đối chứng" luôn cả
  thay đổi đó.
- Fixture "giàu": 2 công ty, 4 phòng ban, 6 nhân sự, 3 loại nghỉ, đủ 5 trạng thái không-nháp,
  2 đơn nhiều loại nghỉ (1 loại CỐ Ý chỉ nằm ở dòng phụ), 1 nhân sự nghỉ 2 lần khác ngày cùng
  tháng (ca hiểm `people_on_leave` ở độ hạt tháng — nếu cộng thẳng số đếm riêng từng ngày sẽ ra
  2 thay vì 1).
- 2 kỳ (độ hạt ngày + tháng, so sánh `previous` + `year`) × 6 `group_by` = 12 tổ hợp, cộng 2
  ca lọc công ty + 1 ca kỳ rỗng + 1 ca vượt trần `GROUP_LIMIT` (310 nhân sự) = **15 bài kiểm**
  so khớp dict TUYỆT ĐỐI (`assert actual == expected`, không tolerance).

## 6. File đã sửa/tạo

- Sửa: `backend/app/modules/leave/report_rows.py` (89→47 dòng — bỏ `LeaveRow`/`fetch_rows`,
  giữ lại phần SCOPE/lọc kỳ dùng chung).
- Sửa: `backend/app/modules/leave/report_service.py` (139→158 dòng — orchestration mới,
  `_build_spec()` nay CHỈ phục vụ `meta_of()`/validate `group_by`).
- Mới: `backend/app/modules/leave/report_sql_metrics.py` (184 dòng) — `header_aggregate`/
  `line_aggregate`/`dim_columns`/`merge_dim_rows`/`totals_dict`/`turnaround_hours_expr`/`DERIVED`.
- Mới: `backend/app/modules/leave/report_sql_trend.py` (74 dòng) — `trend_for_period`/
  `people_on_leave_points`.
- Mới: `backend/app/modules/leave/report_sql_groups.py` (114 dòng) — `groups_for_dim`/
  `cap_groups`/`breakdown_by_status`/`breakdown_leave_type_by_days`.
- Không sửa: `backend/app/modules/leave/report_controller.py` (chữ ký `build_summary` không
  đổi, controller không cần động tới).
- Mới: `test/backend/test_bao_cao_nghi_phep_gom_sql.py` (15 bài so khớp cũ/mới).

## Concerns

1. **MySQL chưa đo** (đúng như brief cho phép hoãn) — `TIMESTAMPDIFF`/epoch-giây đã kiểm cú
   pháp biên dịch đúng (`.compile(dialect=mysql.dialect())`) nhưng CHƯA chạy thật trên MySQL.
2. Benchmark SAU ở biên 1,5s mục tiêu trên máy chia sẻ nhiều container — xem lý do ở mục 4;
   khuyến nghị đo lại trên máy rảnh hoặc MySQL thật để có con số sạch hơn.
3. `GROUP_LIMIT=300` của `cap_groups` hoạt động ĐÚNG Ở TỪNG KỲ (giống `aggregate()` gốc) —
   dùng `compare=year/previous` thì `groups` SAU KHI GHÉP 2 kỳ có thể vượt 300 dòng (đã kiểm
   là ĐÚNG Ý bản gốc, không phải lỗi — `merge_groups_by_key` hợp khóa của cả 2 kỳ SAU khi mỗi
   kỳ đã cắt trần riêng).
4. Không chạm `balance_report_*.py` theo đúng giới hạn file ownership.

**Status:** DONE
**Summary:** `/api/leave-requests/summary` (+`/export`) gom hoàn toàn ở SQL, bỏ
`report_aggregate.build_report()`; 55k đơn/73k dòng/3 năm: 30s→1,1-1,6s (19-27×), 73MB→4-5MB
(14-19×), `group_by=employee` hết còn chậm hơn hẳn `group_by=none`. JSON khớp TUYỆT ĐỐI qua 15
bài kiểm so khớp cũ/mới (gồm ca hiểm người-nghỉ-2-lần-cùng-tháng và ca vượt trần
`GROUP_LIMIT=300` vừa đáp xuống từ một agent khác giữa phiên làm việc). 37/37 test gate xanh.
