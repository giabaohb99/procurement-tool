# Phase 01. Backend: bảng phiên xem, ba đường ghi, số liệu theo bản

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-818-san-pham-thoi-luong-xem-cong-thuc |

Ưu tiên P2 · **backend xong 14/12/2026, chưa commit** (thêm `access.py`, `clock.py`, `beat_service.py` ngoài danh sách tệp; `ruff check app` còn 2 lỗi cũ ở `modules/stock/`, không thuộc CR này) · ước 3,25 ngày · trước: không (P6 đã có `formula_view`) · sau: phase 03. Quyết định đánh số theo [plan.md](plan.md) mục 4.

## 1. Mã đã soát (14/12/2026)

| Chỗ | Điều thấy | Hệ quả cho phase này |
|---|---|---|
| `bom/formula_view_log.py` | `log_formula_views(db, user_id, ids, via)`: chống lặp 10 phút theo `func.now()` của cơ sở dữ liệu, một câu chèn qua `record_many`, tự `commit`, nuốt lỗi; `FORMULA_ROLES = {9, 10}` | Gọi lại nguyên hàm khi mở phiên (quyết 5); dùng `FORMULA_ROLES` (quyết 12); không thêm hàm ghi nhật ký nên `test_bo_ma_hanh_dong_cr358` không đổi; bài P6 so chuỗi `Xem công thức (mở chi tiết)` không bị ảnh hưởng |
| `core/limiter.py` | slowapi, bộ nhớ trong tiến trình, khóa theo IP; prod `--workers 2` | **Không** dùng `@limiter.limit` (quyết 14) |
| `core/rate_limit.py` | Middleware trần theo tài khoản ở Redis (mọi worker đếm chung, Redis hỏng thì cho qua), bảng `HEAVY_RULES` theo `PathRule`, mức `RATE_LIMIT_HEAVY_PER_MINUTE = 20` | Thêm một dòng cho đường mở; nhịp, đóng chỉ chịu trần chung 300 mỗi phút |
| `usage_profile/tasks_cleanup.py` | `purge_in_batches(db, model, condition, id_col)` theo lô 2.000, trần 500 lô | Dùng lại cho việc dọn 500 ngày |
| `audit/tasks.py` `ARCHIVE_TABLES` | Bốn bảng nhật ký gói lên R2, loại khỏi sao lưu đêm (QĐ-C) | Bảng phiên **không** thêm vào (quyết 13): nằm trong sao lưu đêm, xóa là mất hẳn |
| `core/logging_policy.py` | `SKIP_PATH_PREFIXES` khớp theo tiền tố, áp mọi phương thức | Thêm `/api/formula-view-sessions`; đường đọc đặt ở tiền tố khác (`/api/formula-view-stats`) để vẫn được ghi |
| `core/app_settings.py`, `setting/service.py`, `core/config.py` | Công tắc `usage_tracking_enabled` khai ba chỗ, mặc định ở `config.py` | Khóa mới khai đủ ba chỗ |
| `auth/controller.py` `me` | Trả `usage_tracking` | Thêm `formula_view_timing` |
| `product_history/service.py` `build_history` | Một trang dòng hành động, số câu cố định, dòng `formula_view` không có thời lượng | Thêm một câu gom theo `view_audit_id`, chỉ cho `object=bom` và người qua cổng `approve` có phạm vi (mục 5) |
| `core/scoping.py`, `core/auth.py` | `bom` là `PUBLIC`; `apply_scope` lấy HỢP các grant **theo hành động** | Đường số liệu và ba khóa `view_*` dùng `get_scoped(..., "approve")`, không `"read"` (rà C3) |
| `tab_audit_log` | Phân vùng `RANGE(YEAR(created_at))`, khóa chính `(id, created_at)`, có chỉ mục `entity_id`; dọn 16 tháng làm tròn đầu tháng, chỉ sau khi đã gói R2 | MySQL cấm khóa ngoài trỏ vào bảng phân vùng nên `view_audit_id` không khóa ngoài; câu tìm dòng vừa ghi kèm `created_at >= now - 10 phút` để tỉa phân vùng |
| `test_pham_vi_luat_bat_bien.py` BB-4 | Miễn trừ theo TỆP controller không gọi `apply_scope` / `get_scoped` | Giữ bốn đường trong một `controller.py` (có `get_scoped`); nếu tách nhịp / đóng sang tệp riêng thì thêm dòng miễn trừ có lý do theo mẫu `usage_profile/telemetry_controller.py` |
| `migrations/versions/` | Đầu duy nhất hiện tại `stock818` | `down_revision = "stock818"`; **chạy `alembic heads` ngay trước khi viết** migration, đầu đổi thì trỏ theo đầu mới |

## 2. Bảng `tab_formula_view_session`

Bảng máy ghi (không `AuditMixin`, như `tab_ui_event`). Model ở `app/modules/formula_view_session/model.py`, khai trong `core/all_models.py`.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BIGINT tự tăng | Khóa chính |
| `user_id` | BIGINT NOT NULL | Lấy từ token, không bao giờ từ thân |
| `bom_id` | BIGINT NOT NULL | Không khóa ngoài (bản nháp xóa cứng thì phiên vẫn giữ làm dấu vết, cùng nếp nhật ký) |
| `view_audit_id` | BIGINT NULL | Dòng `formula_view` gánh phiên này (quyết 5). Không khóa ngoài vì `tab_audit_log` phân vùng; dòng nhật ký bị dọn thì cột treo, vô hại (lịch sử chỉ tra `IN (id của trang)`) |
| `login_session_id` | BIGINT NULL | `get_context().session_id`; nối được tới thiết bị, trình duyệt, IP ở `tab_login_session` (lời thông báo phải nói, phase-02 mục 6) |
| `started_at` | DATETIME NOT NULL | Đồng hồ cơ sở dữ liệu lúc mở (MySQL làm tròn giây; `CLOCK_SLACK_MS` bù) |
| `last_beat_at` | DATETIME NOT NULL | Đồng hồ cơ sở dữ liệu ở nhịp nhận gần nhất (lúc mở bằng `started_at`) |
| `ended_at` | DATETIME NULL | |
| `active_ms` | INT NOT NULL default 0 | Tổng đã kẹp |
| `visible_ms` | INT NOT NULL default 0 | Tổng đã kẹp, luôn `>= active_ms` và `<= (last_beat_at - started_at) + CLOCK_SLACK_MS` |
| `beat_count` | INT NOT NULL default 0 | Số nhịp đã nhận, cũng là số phiên bản cho `UPDATE` có điều kiện |
| `end_reason` | SMALLINT NOT NULL default 0 | `FormulaViewEndReason` |

Chỉ mục: `ix_fvs_bom_started (bom_id, started_at)` cho số liệu theo bản; `ix_fvs_user_started (user_id, started_at)` cho luật *trừ lướt* (quyết 15);
`ix_fvs_view_audit (view_audit_id)` cho lịch sử; `ix_fvs_open_beat (end_reason, last_beat_at)` cho việc đóng phiên treo; `ix_fvs_started
(started_at)` cho dọn quá hạn (bỏ được nếu `EXPLAIN` của câu dọn đã dùng chỉ mục khác).

Bộ mã `FormulaViewEndReason` khai ở `core/bom_codes.py`, đăng ký `register(CodeSet("formula_view_end_reason", ...))`, chạy `scripts/gen_status_ts.py`:
`0 OPEN` *Đang mở*, `1 CLIENT` *Người xem đóng*, `2 TIMEOUT` *Hết nhịp*, `3 CAP` *Chạm trần phiên*. Số đã cấp không đổi.

Hằng ở `formula_view_session/rules.py`: `BEAT_SECONDS = 30`, `IDLE_SECONDS = 120`, `STALE_SECONDS = 600`, `MAX_SESSION_SECONDS = 4 * 3600`,
`CLOCK_SLACK_MS = 2000`, `MIN_BEAT_GAP_SECONDS = 5`, `MAX_DELTA_MS = 120_000`, `EMPTY_SESSION_MS = 3000`, `MOVE_ON_SECONDS = 10`,
`RETENTION_DAYS = 500`, `MAX_STATS_DAYS = 450`.

## 3. Migration `fvsess818_thoi_luong_xem_cong_thuc.py`

`down_revision = "stock818"` (kiểm lại bằng `alembic heads` ngay trước khi viết). Viết tay, gọt về đúng bảng mới, không `import app`. **Chạy lại
được**: kiểm bảng có chưa (có rồi thì chỉ bù chỉ mục thiếu); `create_table` là một câu nên không để bảng dở; log `fvsess818 buoc N xong` sau mỗi
bước; biến `FVSESS818_DUNG_SAU_BUOC=N` chỉ dùng khi kiểm; **không `raise` sau câu DDL** (MySQL tự commit DDL, `start.prod.sh` có `set -e`). Đầu
`upgrade` trên MySQL đặt `lock_wait_timeout = 60`. `downgrade`: bỏ bảng nếu có. Không chạm `tab_audit_log`, không dữ liệu ban đầu.

## 4. Hợp đồng API

Module `app/modules/formula_view_session/` (`model.py`, `schema.py`, `rules.py`, `service.py`, `stats_service.py`, `controller.py`, `tasks.py`).
Một `controller.py` chứa bốn đường (BB-4). Mỗi đường có docstring tiếng Việt (dòng đầu tóm tắt, dòng sau nêu quyền), `tags=["formula-view-session"]`.

| Đường | Quyền, phạm vi | Vào | Ra | Lỗi riêng |
|---|---|---|---|---|
| `POST /api/formula-view-sessions` | `bom.read`; `get_scoped(Bom, "bom", id, "read")` | `{bom_id}` | `{session_id, beat_seconds, idle_seconds}`; `session_id = null` khi tắt đo hoặc bản không có công thức | 404 bản; 429 trần `HEAVY_RULES` 20 mỗi phút (Redis) |
| `POST /api/formula-view-sessions/{sid}/beat` | đăng nhập; chỉ chủ phiên | `{seq, active_ms, visible_ms}` | `{accepted, beat_count, closed}` | 404 phiên không có / của người khác; 409 với `error.details.code` `closed` (kèm `end_reason`), `seq_gap` (kèm `beat_count`), `conflict` |
| `POST /api/formula-view-sessions/{sid}/end` | như trên | như nhịp | `{beat_count}` | 404; phiên đã đóng: 200 không đổi gì |
| `GET /api/formula-view-stats?bom_id=&days=90` | `bom.read` **và** `bom.approve`; `get_scoped(Bom, "bom", id, "approve")` | `days` 1 đến 450 | `{items, period_days}` | 403 thiếu khóa; 404 bản ngoài phạm vi duyệt |

Schema (`extra="forbid"`): `bom_id` `ge=1`; `seq` `ge=1, le=100_000`; `active_ms`, `visible_ms` `ge=0, le=MAX_DELTA_MS` (120 giây). Không có trường giờ.

Mỗi dòng `items` (chỉ `user_id`, `user_name`; không email, không IP): `sessions`, `span_seconds` (tổng `last_beat_at - started_at`, máy chủ tự thấy),
`visible_seconds`, `active_seconds`, `longest_active_seconds`, `last_viewed_at`, `silent_sessions`, `unmeasured_views`. Xếp theo `span_seconds` giảm,
khóa phụ `user_id`.

- `silent_sessions` (*phiên rỗng*): phiên đã đóng (`CLIENT`, `TIMEOUT`, `CAP`) hoặc đang mở mà im quá `STALE_SECONDS`, có `visible_ms <
  EMPTY_SESSION_MS`, **trừ** khi cùng người có phiên khác `started_at` trong khoảng `[started_at của phiên này, COALESCE(ended_at, last_beat_at) +
  MOVE_ON_SECONDS]` (lướt sang bản khác, hoặc phiên mồ côi đã được hook đóng ngay, phase-02 mục 3). Bắt được: mở rồi `end` 0/0 rồi đọc tiếp;
  mở rồi không gửi gì.
- `unmeasured_views`: dòng `formula_view` của người đó với bản này trong kỳ mà không có phiên nào trỏ tới. Kỳ tối đa 450 ngày nhỏ hơn hạn giữ phiên
  (500) và hạn giữ nhật ký (16 tháng) nên ở mép hạn không có dòng nào mất phiên trước dòng xem (rà N4).

## 5. Luật xử lý

**Mở.** (1) `require("bom","read")`, `get_scoped(..., "read")`; (2) công tắc tắt: `session_id = null`; (3) `EXISTS` dòng `tab_bom_line` của bản có
`line_role IN FORMULA_ROLES`, không có thì `null`; (4) `log_formula_views(db, uid, [bom_id], "phiên xem")`; (5) `view_audit_id` = `MAX(id)` của
`tab_audit_log` với `entity='bom', entity_id=bom_id, action='formula_view', created_by=uid, created_at >= now - 10 phút`; (6) `now =
db.scalar(select(func.now()))`, chèn dòng `started_at = last_beat_at = now`, `commit`. Lỗi ở (4), (5) không chặn mở (cột để `NULL`).

**Nhịp** (mỗi nhịp là một giao dịch mới, không tin giá trị đọc trong giao dịch dài):
1. Đọc phiên theo `id` **và** `user_id` (không khớp: 404, không lộ phiên có tồn tại). Công tắc tắt: `{accepted: false, closed: true}`, không ghi.
2. `end_reason != 0`: 409 `closed`. `now - last_beat_at > STALE_SECONDS`: đóng `TIMEOUT` (`ended_at = last_beat_at`), 409 `closed`.
3. `seq <= beat_count`: 200 `{accepted: false}` (gửi lại, không cộng). `seq > beat_count + 1`: 409 `seq_gap` kèm `beat_count`.
4. `now - last_beat_at < MIN_BEAT_GAP_SECONDS`: 200 `{accepted: false}` (dồn nhịp; giao diện trả phần đo về bộ đo, gửi ở nhịp sau).
5. Kẹp theo **tổng dồn**: `allowed = (now - started_at) * 1000 + CLOCK_SLACK_MS - visible_ms`; `v = min(visible_ms_gửi, max(0, allowed))`;
   `a = min(active_ms_gửi, v)`. Không cộng `+2 giây` theo từng nhịp (bản 0.1 cho lãi 1,67 lần, rà C1).
6. Một câu: `UPDATE ... SET active_ms = active_ms + :a, visible_ms = visible_ms + :v, beat_count = :seq, last_beat_at = :now WHERE id = :id AND
   user_id = :u AND end_reason = 0 AND beat_count = :seq - 1 AND last_beat_at <= :now - INTERVAL 5 SECOND` (mốc tính sẵn ở Python từ `now` của
   cơ sở dữ liệu để chạy được cả SQLite). `rowcount = 0`: 409 `conflict` kèm `beat_count` đọc lại.
7. `now - started_at > MAX_SESSION_SECONDS`: đóng `CAP` sau khi cộng, trả `closed = true`.

**Đóng.** Như nhịp bước 1 đến 3 và 5, **bỏ** bước 4 (đóng thường đến sát nhịp cuối; tổng dồn đã kẹp nên không lãi), rồi `ended_at = now`,
`end_reason = CLIENT` trong cùng câu `UPDATE`. Phiên đã đóng: 200, không đổi.

**Số liệu theo bản** (`stats_service.py`, số câu cố định): câu 1 gom phiên theo `user_id` trong kỳ (kèm `silent_sessions` bằng `NOT EXISTS` trên
`ix_fvs_user_started`); câu 2 đếm `formula_view` của bản trong kỳ theo `created_by` với `NOT EXISTS` phiên trỏ tới; câu 3 `resolve_user_names`.

**Lịch sử.** `build_history` với `spec` là `bom`: nếu `user_has_permission(bom, approve)` **và** `get_scoped(Bom, "bom", id, "approve")` khác
`None` thì thêm một câu gom `SUM(active_ms), SUM(visible_ms), COUNT(*)` theo `view_audit_id IN (id các dòng formula_view của trang)` và gắn
`view_active_seconds`, `view_visible_seconds`, `view_sessions`. Không qua cổng: không có ba khóa. Bài đếm truy vấn lịch sử (3 và 50 dòng bằng nhau) vẫn đạt.

**Việc đêm** `formula_view.close_and_purge` (`tasks.py`, khai `include` và `beat_schedule` của `core/celery_app.py`, 04:25 giờ VN, không trùng
04:20, 04:30, 04:45): đóng mọi phiên `end_reason = 0 AND last_beat_at < now - STALE_SECONDS` thành `TIMEOUT`; rồi `purge_in_batches` phiên
`started_at < now - RETENTION_DAYS`. Có `dry_run`.

**Giới hạn tần suất**: thêm `(GROUP_FORMULA_VIEW_OPEN, PathRule("/api/formula-view-sessions", method="POST"))` vào `HEAVY_RULES` của
`core/rate_limit.py` (khớp đúng đường mở, không tiền tố). Không `@limiter.limit` nào.

**Không ghi `tab_request_log`**: thêm `/api/formula-view-sessions` vào `SKIP_PATH_PREFIXES` kèm chú thích. `/api/formula-view-stats` vẫn ghi.

**Công tắc**: `formula_view_timing_enabled` (`bool`, env `FORMULA_VIEW_TIMING_ENABLED`, mặc định `True` ở `config.py`); mục ở `setting/service.py`
nhóm `system`, nhãn *Ghi thời gian xem công thức định mức*, gợi ý: *BẬT: khi người dùng mở công thức của một bản định mức, hệ thống ghi bản nào,
lúc nào, thời gian hiện trên màn và thời gian thao tác, kèm phiên đăng nhập; không ghi xem dòng nào. Người có quyền duyệt định mức xem được, dùng
làm số tham khảo. Người xem thấy dòng thông báo. TẮT: không đo, không hiện thông báo; dấu Xem công thức của P6 vẫn ghi.* `/api/auth/me` thêm
`formula_view_timing`.

## 6. Tệp

| Làm | Tệp |
|---|---|
| Tạo | `backend/app/modules/formula_view_session/{__init__,model,schema,rules,service,stats_service,controller,tasks}.py`; `backend/migrations/versions/fvsess818_thoi_luong_xem_cong_thuc.py` |
| Sửa | `backend/app/core/all_models.py`, `backend/app/main.py`, `backend/app/core/bom_codes.py`, `backend/app/core/logging_policy.py`, `backend/app/core/rate_limit.py`, `backend/app/core/app_settings.py`, `backend/app/core/config.py`, `backend/app/modules/setting/service.py`, `backend/app/modules/auth/controller.py`, `backend/app/core/celery_app.py`, `backend/app/modules/product_history/service.py`; tệp sinh `frontend-v2/src/shared/constants/statuses.ts` (chỉ qua `gen_status_ts.py`) |
| Tài liệu | `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (bốn đường, `formula_view` thêm đường thứ bảy *phiên xem*, dòng `Mã backend:` thêm `formula_view_session`, chạy `dung_bang_api.py`); `doc/erp/san-xuat/san-pham/01-co-so-du-lieu.md` (bảng mới, mục 15.1 thêm điểm, để dòng A1 của tệp 03 không lệch); `doc/erp/san-xuat/chuc-nang/02-yeu-cau-phi-chuc-nang.md` (một dòng PCN: đo thời lượng, ai xem, giữ 500 ngày, số tham khảo không phải bằng chứng, giới hạn) |

Mỗi tệp dưới 200 dòng; `service.py` tách luật nhịp khỏi luật mở nếu vượt (vẫn để mọi route ở một controller).

## 7. Việc cần làm

- [x] `alembic heads` (đang `stock819`), viết migration `fvsess818`; lên, lùi, lên chạy ở database tạm `sp_cr818_*` bằng `scripts/kiem_cr818_mysql.py` (không đụng `procurement`)
- [x] Model, bộ mã, `gen_status_ts.py`, `all_models.py`
- [x] Công tắc ba chỗ, cờ `/api/auth/me`, `SKIP_PATH_PREFIXES`, dòng `HEAVY_RULES`
- [x] Mở, nhịp, đóng theo mục 5 (kẹp tổng dồn, khoảng cách 5 giây, mã 409)
- [x] Số liệu theo bản (phiên rỗng, trừ lướt, phạm vi `approve`); ba khóa trên dòng lịch sử
- [x] Việc đêm, đăng ký Celery
- [x] `ruff check app` 0 lỗi; `api.md`, tệp 01, tệp 02

## 8. Xong khi

Bốn đường chạy đúng hợp đồng mục 4; mọi ca backend của [phase 03](phase-03-kiem-thu.md) xanh trên SQLite và ca (M) đạt trên MySQL; bài canh BB-4,
B07, `test_bo_ma_hanh_dong_cr358`, bài docstring route, bài đếm 15 đường `/api/boms*`, bài đếm truy vấn lịch sử, bộ P6 vẫn xanh; ruff 0 lỗi;
`kiem_tai_lieu.py` không lỗi mới.

## 9. Rủi ro riêng phase

| Rủi ro | Giảm thiểu |
|---|---|
| `func.now()` trên SQLite trả chuỗi, trừ ngày giờ lệch kiểu | Chuyển về `datetime` một chỗ trong `service.py` (cùng cách `formula_view_log`); ca (M) đo trên MySQL |
| `UPDATE` có điều kiện xanh trên SQLite vì không có chen nhau thật | Ca (M-C) hai kết nối thật, cùng `seq` |
| `DATETIME` MySQL làm tròn giây làm `allowed` lệch tới 1 giây | `CLOCK_SLACK_MS = 2000`; ca (M-T) kiểm cận 2 giây |
| Trần Redis cho đường mở làm đỏ bài chạy nhiều lần | Bài tắt `RATE_LIMIT_ENABLED` trong ca không kiểm trần (theo nếp bài bao-CR-729) |
| Mở phiên ghi thêm dòng `formula_view` (lần mở từ bộ đệm) | Ghi ở `api.md` của `formula_view`; bài P6 không gọi đường mới |

## 10. Sửa theo rà mã ([ra-ma-sau-lap-trinh.md](reports/ra-ma-sau-lap-trinh.md), 14/12/2026)

| Mục | Sửa | Bài kiểm |
|---|---|---|
| N-1 | *Đi tiếp* không còn là *có phiên nào khác bắt đầu khi nó còn sống*: chỉ tính phiên **kế tiếp** của cùng người (id lớn hơn) bắt đầu trong `[kết thúc - 2 giây, kết thúc + 10 giây]` (`MOVE_ON_SLACK_SECONDS`, `MOVE_ON_SECONDS` ở `rules.py`). Dựng một phiên dài rồi mở / đóng nhiều phiên rỗng không còn che được cột *không đo được* | `test_n1_*` (4 ca: phiên dài + 5 rỗng, hai phiên cùng giây, phiên mở trong lúc còn sống, ranh giới 9 và 11 giây); đổi cận dưới về `S.started_at` thì `test_n1_next_session_started_while_...` đỏ |
| N-2 | Đo trên MySQL: truy vấn con tương quan, dù so cột với biểu thức tính trước (`date_add`), vẫn `ref` trên `user_id` rồi lọc (MySQL không tìm theo khoảng khi cận là biểu thức của dòng ngoài): 1,57 triệu dòng InnoDB, 260 ms cho một người 5.000 phiên. Viết lại bằng **một lượt quét cửa sổ `LEAD(started_at) OVER (PARTITION BY user_id ORDER BY id)`** theo những người có phiên ở bản này: 5.626 dòng, 10 đến 12 ms. Hệ quả nhỏ: chỉ xét phiên kế tiếp theo id, chặt hơn định nghĩa cũ ở chỗ phiên kế tiếp bắt đầu trong lúc phiên rỗng còn sống thì không đi tiếp, dù một phiên xa hơn bắt đầu trong khoảng | `scripts/kiem_cr818_mysql_ca.py` ca `M-N2` (5.000 phiên một người: số dòng đọc dưới 40 nghìn, dưới 150 ms, EXPLAIN không còn `DEPENDENT SUBQUERY`); `test_n2_*` (SQLite: một lượt cửa sổ, không `EXISTS`) |
| N-5 | `_close_timeout` thêm `beat_count` đã đọc vào `WHERE`; thua cuộc thì 409 `conflict` kèm `beat_count` đọc lại (không đóng nhầm phiên đang sống, cũng không báo `closed` sai). Dùng ở cả `record_beat` và `end_session` | `test_n5_close_timeout_loses_to_a_beat_that_just_landed` |
| G-4 | Mở bị 429: không có phiên, lượt xem ở `formula_view` hiện ở `unmeasured_views`; ghi ở `api.md` | `test_g4_a_rate_limited_open_leaves_the_view_as_unmeasured` (qua middleware thật, Redis giả) |
| G-1, G-5 | Ghi vào `api.md` mục *Giới hạn đã biết* (token hết hạn lúc rời trang; thời lượng chỉ ở lịch sử `object=bom`) | |
| Nợ | Lời thông báo hứa *liên hệ Nhân sự xem số liệu về mình*: chưa có đường API cho người thường; ghi nợ ở `api.md` và [plan.md](plan.md) mục 9 | |

N-3, N-4 (giao diện) do agent giao diện sửa, không thuộc phase này. G-2, G-3 (giao diện) không làm ở đây.
