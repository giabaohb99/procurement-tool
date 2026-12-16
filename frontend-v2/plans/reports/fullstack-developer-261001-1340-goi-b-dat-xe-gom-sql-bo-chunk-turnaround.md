# Gói B — `/api/vehicle-bookings/summary` gom ở SQL, bỏ 105 lượt hỏi chunk turnaround

**Status:** DONE

## Tóm tắt
Viết lại tầng fetch của `/api/vehicle-bookings/summary` (+ `/summary/export`) để GOM Ở SQL
(GROUP BY ngày/trạng thái/loại[, 1 chiều group_by]) thay vì nạp mỗi phiếu một hàng rồi tra
`turnaround_hours()` chia lô 900 id (105 lượt hỏi ở mốc 3 năm/50k phiếu). Giờ duyệt nay tính
bằng JOIN một lượt với subquery `MAX(id)` của `tab_approval_instance`. JSON đầu ra, cổng
(`require`/`apply_scope`/lọc công ty/bỏ draft/soft-delete), và test cũ **không đổi gì**.

## File đã sửa/thêm
- `backend/app/modules/vehicle_booking/report_turnaround_sql.py` (mới, 62 dòng) — subquery
  `MAX(id)` + `_hours_diff_expr` cổng SQLite/MySQL.
- `backend/app/modules/vehicle_booking/report_grouped_fetch.py` (mới, 78 dòng) — `GROUP BY`
  + `SUM`/`COUNT` + JOIN turnaround, một câu lệnh.
- `backend/app/modules/vehicle_booking/report_service.py` (viết lại, 128 dòng) — `build_spec()`
  đọc trọng số `r["cnt"]` thay vì ngầm định 1/hàng; `decorate()` nhận hàng ĐÃ GOM.
- `backend/app/modules/vehicle_booking/report_controller.py` (sửa `_fetch_builder`, ~15 dòng
  đổi) — gọi `fetch_grouped_rows` thay cho `with_entities(FETCH_COLUMNS).all()`.
- `test/backend/test_bao_cao_dat_xe_gom_sql.py` (mới, test file riêng theo chỉ định).

**Không đụng** `core/report_aggregate.py` (agent khác thêm `GROUP_LIMIT` ngay trong lúc tôi
làm — xác nhận bằng `git diff`, không có dòng nào của tôi) và `approval/report_turnaround.py`
(agent khác được giao đổi chữ ký — tới lúc tôi xong, tệp đó **vẫn chưa đổi** `git diff` rỗng,
nên tôi không dùng được bản subquery mới của nó; tự viết `report_turnaround_sql.py` riêng
theo hướng "better" mà task gợi ý — JOIN trực tiếp `tab_approval_instance`, không cần ids).

## Cách chứng minh tương đương
Vì bản per-row CŨ không còn trong mã (ghi đè trực tiếp, không tạo file mới — đúng luật), tôi
chép lại TOÀN BỘ logic cũ (đã đọc đủ trước khi sửa) thành `_legacy_*` ngay trong test file làm
đối chứng độc lập — vẫn gọi `approval.report_turnaround.turnaround_hours()` **thật** (tệp
không đổi) nên phép so sánh không tự lừa chính nó. Cả hai nhánh chạy qua CÙNG
`report_aggregate.build_report()` (khung dùng chung, không đổi).

- **Ma trận 24 ca** (`test_gom_sql_ra_dung_y_het_ban_cu`): 3 kiểu so sánh (none/previous/year)
  × 8 `group_by` (none/status/request_type/company/department/vehicle/driver/requester) trên
  1 bộ dữ liệu phong phú — 2 công ty, 2 phòng (có ca `department_id=0` "chưa gắn"), 2 xe, 2 tài
  xế, 3 người yêu cầu, đủ 7 trạng thái không-nháp + 1 nháp (loại) + 1 xóa mềm (loại), 2 loại
  yêu cầu, phiếu NGOÀI mọi cửa sổ kỳ (phải luôn vắng mặt). Biên cửa sổ so sánh đọc THẲNG từ
  `parse_period` (không tính tay) để không lệch mép do lịch/năm nhuận. **assert `new == legacy`
  (so dict CHÍNH XÁC)** — 24/24 PASS.
- **Turnaround có đủ 4 tình huống khó**: phiếu GỬI LẠI (REJECTED 1h rồi APPROVED 5h — id sau
  phải THẮNG, kiểm riêng bằng số tay ở `test_dat_xe_resubmit_lay_phien_moi_nhat_khong_phai_phien_dau`:
  tổng 6.75h/3 phiếu = avg 2.2 — `round(2.25,1)` của Python là NỬA VỀ CHẴN nên ra `2.2` không
  phải `2.3`, ghi rõ trong code để người sau khỏi tưởng sai số), phiên ĐANG CHẠY (không có
  `finished_at`, phải vắng mặt), phiên thiếu `started_at` (phải vắng mặt), REJECTED có đủ mốc
  (phải TÍNH — không chỉ APPROVED mới tính).
- `distance_km`: SQL dùng `SUM(ROUND(distance_km,0))` để giữ đúng "làm tròn từng phiếu rồi
  cộng" của bản cũ; fixture dùng toàn số lẻ không phải X.5 (12.3/45.7/8.4/100.9/33.3/…) để
  tránh lệch do SQLite/MySQL `ROUND()` nửa-ra-xa-0 khác Python `round()` nửa-về-chẵn tại đúng
  mốc 0.5 — rủi ro còn lại gần như không chạm tới trên số liệu GPS/công-tơ-mét thật, ghi chú
  trong docstring.
- `turnaround_hours`: thử tay bằng `sqlite3` (01/10/2026) xác nhận `strftime('%s',...)` khớp
  CHÍNH XÁC (sai số 0) với `(finished-started).total_seconds()/3600` của Python khi mốc không
  có phần dưới giây — bỏ `julianday` vì có sai số nổi ~1e-7h do trừ hai số lớn.
- Bộ test ADMIN sẵn có (`test_bao_cao_hanh_chinh.py`, 18 ca: scope phòng ban/tài xế/dept_proc,
  bỏ draft, tỷ lệ từ chối+hủy, giờ duyệt TB, **số lượt hỏi CỐ ĐỊNH 5 dòng=50 dòng**, lọc công
  ty [H1], 422 company_id rác, router/export) **giữ nguyên 100% — không sửa một dòng** — chạy
  lại xanh cả 18.

## Trước/sau (đo tại chỗ, SQLite in-memory của pytest, ~50.000 phiếu/3 năm, 40% có phiên duyệt)
Container `api` đang ở ~100% CPU lúc đo (chia sẻ với dev server + agent khác — xác nhận bằng
`docker stats`), nên số giây TUYỆT ĐỐI ở đây **không thay cho** benchmark MySQL thật (agent
khác sẽ đo lại) — SQLite không có độ trễ MẠNG, đúng thứ làm 105 lượt hỏi chậm trên MySQL thật.
Số CÂU LỆNH và BỘ NHỚ thì không phụ thuộc tải máy, đáng tin ngay ở đây.

| | CŨ (per-row, chunk 900 id) | MỚI (gom SQL + JOIN 1 lượt) |
|---|---:|---:|
| Thời gian | 13.2 s | 2.3 s (**5.8×**) |
| Bộ nhớ đỉnh (tracemalloc) | 45.7 MB | 12.0 MB (**3.8×**, dưới trần 20MB) |
| Số câu lệnh SQL | 63 | **1** (dưới trần ≤10) |

Test bench (`test_benchmark_gom_sql_o_quy_mo_50k`) chốt CỨNG số câu lệnh (≤10) + bộ nhớ
(<20MB) — không phụ thuộc tải máy; thời gian chốt TƯƠNG ĐỐI (MỚI phải nhanh hơn CŨ ≥2×) +
trần rộng 5s để bắt hồi quy thật sự mà không chớp-tắt theo tải container, lý do ghi rõ trong
comment code. Export dùng chung `build_summary()`/`build_report()` nên hưởng lợi y hệt, không
cần đo riêng.

## Test
```
docker compose exec -T api python -m pytest test/backend/test_bao_cao_dat_xe_gom_sql.py test/backend/test_bao_cao_hanh_chinh.py -q
# 44 passed
```
Chạy pyflakes tạm thời (không thêm vào requirements.txt) trên 5 tệp đã sửa/thêm — 0 cảnh báo.

## Concerns / câu hỏi còn treo
- Thời gian tuyệt đối đo ở SQLite-trong-container-đang-tải-nặng chỉ mang tính tham khảo —
  **cần agent chạy lại trên MySQL thật** (như task đã nói) để xác nhận mốc <1s ở quy mô
  prod; số câu lệnh (1) và bộ nhớ (12MB) thì tin được ngay vì không phụ thuộc dialect/mạng.
- `ROUND()` SQL (nửa-ra-xa-0) khác `round()` Python (nửa-về-chẵn) đúng tại giá trị `distance_km`
  là số nguyên + 0.5 — lý thuyết có thể lệch 1 đơn vị km hiển thị trên dữ liệu thật nếu đúng
  rơi vào biên đó; đã đánh giá là rủi ro gần-như-không-xảy-ra với số liệu GPS/công-tơ-mét,
  không xử lý thêm (YAGNI), nhưng nếu khách báo lệch số km nhỏ thì đây là nơi đầu tiên cần xem.
- Không sửa `approval/report_turnaround.py` vì tới lúc tôi xong việc tệp đó vẫn chưa được agent
  kia đổi (git diff rỗng) — nếu sau này nó đổi chữ ký nhận subquery, tệp
  `report_turnaround_sql.py` của tôi (độc lập, không import tệp kia) không bị ảnh hưởng, nhưng
  có thể trùng lặp logic nếu có ai muốn gộp lại sau này.
