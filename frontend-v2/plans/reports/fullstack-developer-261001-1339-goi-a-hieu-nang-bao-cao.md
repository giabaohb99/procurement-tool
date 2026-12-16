# Gói A — Fix hiệu năng chung cho 13 `/summary` báo cáo

Bối cảnh: load-test `fullstack-developer-261001-1103-load-test-8-bao-cao-moi.md` §4/§5/§8 —
Trang Tổng quan (13 `/summary` song song) vỡ ở 3 người dùng do pool kết nối DB mặc định quá nhỏ.

## A1 — Pool kết nối tường minh

`backend/app/core/database.py`: `pool_size=10, max_overflow=20, pool_timeout=30,
pool_recycle=1800` (giữ `pool_pre_ping=True`). Hai số đầu đọc từ settings mới
`DB_POOL_SIZE`/`DB_MAX_OVERFLOW` (`backend/app/core/config.py`), override được qua `.env`.
Ngân sách MySQL `max_connections=151` ghi thành comment đầy đủ trong `database.py`: 5 engine
sống song song (2 api `--workers 2` + 2 celery fork con `-c 2` + 1 beat) × 30 = 150, còn đúng 1
dưới trần — KHÔNG tăng thêm mà không nâng `max_connections` song song.

Guard `_is_sqlite` (check `settings.db_url.startswith("sqlite")`) bọc quanh hai kwargs
`pool_size`/`max_overflow` — phòng khi `db_url` đổi dạng; thực tế `Settings.db_url` LUÔN là MySQL
(hard-code `mysql+pymysql://...`) và `test/backend/conftest.py` tự dựng engine SQLite RIÊNG
(`create_engine("sqlite://", poolclass=StaticPool)`), không đụng biến `engine` của
`database.py` — đã verify bằng `import app.main` (side-effect import `database.py`) chạy sạch.

## A2 — Cache ngắn hạn Redis cho `/summary`

File mới `backend/app/core/report_cache.py` (194 dòng) — middleware ASGI thuần (không
`BaseHTTPMiddleware`), đăng ký ở `main.py` TRƯỚC `RequestContextMiddleware`/CORS (thêm-sau-thành-
ngoài, cùng luật ghi sẵn trong `main.py`) nên một HIT vẫn chạy qua `RequestContextMiddleware`
(ghi `tab_request_log` bình thường) và CORS vẫn bọc đúng.

- Allowlist đúng 13 path, verify từng cái qua `grep APIRouter(prefix` + đọc từng controller
  (gồm `/api/reports/pr-lines/summary`, `/api/survey-report/summary` — dễ nhầm vì khác tên
  module `survey`/`report`).
- Chỉ cache GET + path trong allowlist + có query `preset` — `purchase_progress`/
  `survey_progress` dùng CHUNG path cho cả hợp đồng CŨ (`year`) lẫn MỚI (`preset`), verify bằng
  đọc code hai controller đó.
- Khóa = `sha256(path + query đã sort + sha256(token))` — per-session, test `query order` và
  `token khác nhau` riêng.
- Fail-open qua ngoại lệ nội bộ `_RedisDown`: Redis lỗi ở bước GET/lock → tính trực tiếp ngay,
  KHÔNG lặp lại timeout 0.2s nhiều lần cho cùng một request (gộp còn 1 lần chờ, không 3 lần).
- Single-flight: `SET NX PX` làm khóa (3s), waiter poll 100ms tối đa 1.5s rồi tự tính nếu
  không đợi được — test riêng bằng `asyncio.gather` + app giả có `delay`, chạy ổn định 5/5 lần.
- Không cache status != 200.
- `X-Report-Cache: hit|miss` — KHÔNG gắn header khi path/query không khớp allowlist (bypass hẳn).

Test: `test/backend/test_bao_cao_cache_tong_quan.py` (9 ca) — chạy middleware trực tiếp qua ASGI
(`scope/receive/send` tay, không TestClient — môi trường không có pytest-asyncio/anyio-plugin
nên mỗi test tự `asyncio.run`), Redis giả viết tay (không thêm `fakeredis` — không có sẵn trong
image, và task cho phép "fake tay" khi gói đó chưa có).

**Xác nhận chạy thật** (local API `admin/admin`, `/api/vehicle-bookings/summary?preset=
this_year&compare=previous`): lượt 1 144ms `x-report-cache: miss`, lượt 2 16ms `hit`, body giống
hệt byte-for-byte. `/export` và path không có `preset` không gắn header (bypass đúng). Query đảo
thứ tự (`preset=x&group_by=y` vs `group_by=y&preset=x`) vẫn ra `hit`.

## A3 — Trần `GROUP_LIMIT` cho `groups`

`backend/app/core/report_aggregate.py`: `GROUP_LIMIT = 300`, `OTHER_GROUP_KEY = "__other__"`,
hàm `_cap_groups()` gọi ngay sau bước sort theo rank. Giữ top 299, gộp phần dư thành 1 hàng tính
LẠI từ rows gốc (`compute_metrics`+`compute_derived`+`drop_snapshot`, không cộng `values` đã
tính — tránh sai kiểu "trung bình của trung bình"). `merge_groups_by_key` ghép khóa này xuyên kỳ
tự nhiên vì cả hai kỳ dùng chung chuỗi khóa cố định. `totals` không đổi (vẫn cộng trực tiếp từ
rows, không qua `groups`).

FE: `build-report-table-rows.ts` ghim hàng `__other__` ở CUỐI bảng bất kể sắp theo cột nào (hàng
gộp có thể mang giá trị RẤT LỚN, sắp theo giá trị sẽ đẩy nó lên đầu, đọc nhầm thành một nhóm
thật). Thêm `REPORT_OTHER_GROUP_KEY` export + 2 test case trong
`build-report-table-rows.test.ts`.

Test backend: `test/backend/test_bao_cao_khung_tran_nhom.py` (6 ca — dưới trần/đúng trần/vượt
trần, tính lại đúng từ rows chứ không cộng values, totals không đổi, merge xuyên kỳ).

## A4 — `turnaround_hours` nhận subquery

`backend/app/modules/approval/report_turnaround.py`: thêm nhánh `isinstance(x, ClauseElement)`
— `Select`/`Subquery`/`ScalarSelect` (verify cả ba đều là `ClauseElement`, list/set thì không)
chạy ĐÚNG 1 câu `entity_id.in_(select)`, không chia lô. Giữ nguyên hành vi chunk-900 cho iterable
cũ (backward-compat 100%, callers chưa đổi không hỏng).

Áp dụng: CHỈ `document/report_service.py` — `fetch_rows()` tự xây `q` (query đã lọc kỳ+quyền+
công ty) rồi mới `.with_entities().all()`, nên đổi 1 dòng thành
`q.with_entities(Document.id).scalar_subquery()` là đủ, không đụng `report_controller.py`.

**`seal_request/report_service.py` CỐ Ý giữ nguyên list cũ** — `q` (query đã lọc) sống trong
`seal_request/report_controller.py::fetch()` (file bị cấm sửa, 4 agent khác đang làm report
service song song), `decorate()` chỉ nhận `rows` đã materialize + `group_by`. Không thể tạo
subquery mà không sửa controller → đúng kịch bản "không dễ" task đã lường trước, giữ nguyên theo
chỉ dẫn.

Test: `test/backend/test_bo_may_phe_duyet_tinh_gio_duyet.py` (11 ca) — hành vi list cũ (giữ
nguyên, kể cả biên chunk ép `_CHUNK=2`), nhánh subquery mới (`select()`/`.scalar_subquery()`/
`.subquery()`), đếm đúng 1 câu SQL cho subquery dù `entity_id.in_` liệt kê nhiều id, list và
subquery cho CÙNG kết quả trên cùng dữ liệu.

## Verification

```
docker compose exec -T api python -m pytest test/backend/test_bao_cao_khung_gom_nhom_va_xuat.py \
  test/backend/test_bao_cao_khung_ky_so_sanh.py test/backend/test_bao_cao_hanh_chinh.py \
  test/backend/test_bao_cao_van_ban.py test/backend/test_bao_cao_khung_tran_nhom.py \
  test/backend/test_bo_may_phe_duyet_tinh_gio_duyet.py test/backend/test_bao_cao_cache_tong_quan.py -q
# 92 passed

docker compose exec -T api python -c "import app.main"   # IMPORT_OK

docker compose exec -T erp npm run typecheck   # 0 lỗi
docker compose exec -T erp npx vitest run src/modules/report   # 19 file, 159 bài, xanh
```

## Files Modified

- `backend/app/core/database.py` — A1 (pool tường minh)
- `backend/app/core/config.py` — A1 (`DB_POOL_SIZE`/`DB_MAX_OVERFLOW`) + A2 (`REPORT_CACHE_TTL`)
- `backend/app/core/report_cache.py` — MỚI, A2 (194 dòng)
- `backend/app/main.py` — đăng ký `ReportSummaryCacheMiddleware`
- `backend/app/core/report_aggregate.py` — A3 (`GROUP_LIMIT`, `_cap_groups`)
- `backend/app/modules/approval/report_turnaround.py` — A4 (nhánh selectable)
- `backend/app/modules/document/report_service.py` — A4 (1 dòng, dùng subquery)
- `frontend-v2/src/modules/report/utils/build-report-table-rows.ts` — A3 (ghim `__other__` cuối)
- `frontend-v2/src/modules/report/utils/build-report-table-rows.test.ts` — 2 test case mới
- `test/backend/test_bao_cao_cache_tong_quan.py` — MỚI (9 ca)
- `test/backend/test_bao_cao_khung_tran_nhom.py` — MỚI (6 ca)
- `test/backend/test_bo_may_phe_duyet_tinh_gio_duyet.py` — MỚI (11 ca)

KHÔNG đụng bất kỳ `modules/*/report_service.py`/`report_rows.py`/`report_controller.py` nào khác
ngoài `document/report_service.py` (đã khai rõ trong task) và không sửa
`seal_request/report_controller.py`/`vehicle_booking/*` theo đúng ranh giới file ownership.

## Concerns

- `seal_request/report_service.py` chưa dùng được subquery A4 — cần agent đang làm
  `seal_request/report_controller.py` tự đổi `fetch()` để truyền `q.with_entities(SealRequest.id)
  .scalar_subquery()` vào `decorate()` thay vì `ids` list, nếu muốn hưởng lợi ích tương tự
  `document`. Không urgent (seal-requests không nằm trong nhóm RISK/>900 id phổ biến như
  vehicle-bookings, nhưng custom_3y vẫn ra ~87k dòng nên vẫn đáng làm khi rảnh).
- Cache per-session bỏ qua `require()`/`apply_scope` trên HIT (đã ghi rõ trong docstring/comment
  `report_cache.py`) — đổi quyền/đăng xuất giữa chừng thì cache cũ (cùng token) vẫn phục vụ tối
  đa `REPORT_CACHE_TTL` (60s). Đánh đổi đã biết của mọi cache ngắn hạn, chấp nhận được ở quy mô
  20-100 user.
- Gọi `preset` KHÔNG tường minh (vd chỉ truyền `date_from`/`date_to` không kèm `preset=`) sẽ
  KHÔNG được cache dù về bản chất vẫn là hợp đồng mới (`parse_period` tự mặc định `preset=
  this_month` khi thiếu) — theo đúng chữ của task ("carry a `preset` query param"), FE Tổng quan
  luôn gửi `preset` tường minh nên không ảnh hưởng thực tế.
- Chưa benchmark lại với bench DB như load-test gốc (ngoài phạm vi gói A — số liệu xác nhận bằng
  curl thật trên local API, chênh lệch 144ms→16ms, ~9x, khớp kỳ vọng nhưng không phải tải trọng
  production-scale).

**Status:** DONE
**Summary:** A1-A4 triển khai đủ, 92 test backend mới + cũ xanh, FE 159 test xanh + typecheck 0
lỗi, xác nhận cache hoạt động thật trên API local (miss→hit, 9x nhanh hơn, body giống hệt).
