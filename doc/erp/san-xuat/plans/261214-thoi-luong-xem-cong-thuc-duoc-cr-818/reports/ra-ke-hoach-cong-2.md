# Rà độc lập kế hoạch duoc-CR-818 (cổng 2)

| Bản | Ngày | Người rà | Trạng thái | CR |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | agent rà độc lập | Nháp | duoc-CR-818 |

Đã đối chiếu mã: `formula_view_log.py`, `logging_policy.py`, `celery_app.py`, `limiter.py`, `telemetry_controller.py`, `tasks_cleanup.py`,
`usage_profile/daily_sources.py`, `system_log/retention.py`, `core/audit.py`, `test_pham_vi_luat_bat_bien.py`; `alembic heads` = một đầu duy nhất `stock818`
(migration mới phải `down_revision = "stock818"`). Chưa chạy gì trên MySQL.

## CHẶN (sửa kế hoạch trước khi lập trình)

**C1. Kẹp thời gian cộng dồn được "lãi" tới ~1,67 lần (phase-01 mục 5 Nhịp bước 6; quyết 3; ca K4).**
`elapsed_ms = (now - last_beat_at) + 2000` tính MỖI nhịp, mà giới hạn là 20 nhịp mỗi phút. Kẻ gửi nhịp mỗi 3 giây được cộng 3 + 2 = 5 giây
cho mỗi 3 giây thật, tức 100 giây mỗi phút thật. Ca K4 còn viết sẵn bất biến sai (*tổng ≤ thời gian máy chủ thấy + 2 giây × số nhịp*), nên bài kiểm
sẽ khóa lỗi này lại. Hậu quả: có thể tạo "bằng chứng giả" một người ngồi xem lâu (hoặc ngược lại đổ thời gian cho người khác không được, nhưng tự thổi số của mình thì được).
Sửa: kẹp theo **tổng dồn từ lúc mở**: `allowed = (now - started_at)*1000 + CLOCK_SLACK_MS - visible_ms_hiện_tại`, `v = min(visible_gửi, max(0, allowed))`.
Cách này cũng vá lệch do độ trễ mạng (hai nhịp đến sát nhau sau một nhịp đến trễ không còn bị cắt oan, vì phép trừ tự bù). Thêm điều kiện
`last_beat_at <= now - 5 giây` vào `WHERE` của `UPDATE` (nhịp dồn quá nhanh bị bỏ, không cộng) thay cho việc dựa vào giới hạn tần suất. Sửa bất biến K4:
`visible_ms <= (now - started_at) + 2 giây`.

**C2. Kẽ hở "mở rồi đóng ngay với 0" làm thời lượng thật không bao giờ hiện, và `silent_sessions` không bắt (phase-01 mục 4 `silent_sessions`; phase-02 mục 10).**
Dữ liệu công thức đã nằm trong trình duyệt sau MỘT lần `GET /api/boms/{id}`; đọc xong không cần gọi thêm gì. Kẻ muốn giấu: mở phiên, gửi
`end {seq:1, 0, 0}` (đóng `CLIENT`, `beat_count = 1`), rồi đọc tùy ý. Quy tắc hiện tại: phiên người xem tự đóng với 0 nhịp là "lượt xem ngắn, không đếm", và
`unmeasured_views` = 0 vì dòng `formula_view` có phiên trỏ tới. Kết quả: hiện "xem 0 phút" như người vô tội. Dòng `formula_view` còn chống lặp 10 phút nên chặn
cả đường GET lẻ trong cửa sổ đó. Chỉ bắt được khi người này tải lại bản ngoài 10 phút.
Sửa (rẻ): (a) phiên đóng `CLIENT` mà `visible_ms` dưới ngưỡng (đề xuất 3 giây) và `span_seconds` dưới ngưỡng thì tính vào cột *không đo được / phiên rỗng*,
không bỏ qua; phiên dev StrictMode vẫn lọt nhưng đó là dev; (b) **thêm cột `span_seconds` vào bảng giao diện** (phase-02 mục 5 hiện KHÔNG có cột này, dù API trả; nó là số
duy nhất do máy chủ tự thấy); (c) ghi thẳng vào plan.md mục 6: *số đo là cận trên khai bởi trình duyệt, không phải cận dưới; "0 phút" không có nghĩa là không đọc*. Và đổi
nhãn thời lượng trên dòng lịch sử cho khỏi hiểu là sự thật (vd *trình duyệt khai xem 12 phút*). Phương án triệt để (ghi trong "nợ", không làm ở CR này): lô dòng vai 9, 10 chỉ
trả khi đã có phiên mở (đổi hợp đồng P4/P6, ngoài phạm vi).

**C3. Phạm vi của số liệu xem dùng sai hành động (phase-01 mục 4, dòng `GET /api/formula-view-stats`).**
Plan dùng `get_scoped(Bom, "bom", id, "read")` rồi chỉ kiểm thêm "có `bom.approve`". `apply_scope` lấy HỢP các grant theo từng hành động; một người có `approve` hẹp
(một công ty) và `read` rộng sẽ xem được số liệu của bản ngoài phạm vi `approve`. Sửa: `get_scoped(..., "approve")` cho đường stats, và cùng phép kiểm cho ba khóa `view_*`
ở `build_history` (cổng `viewer_gates`/kiểm quyền phải dùng đúng hành động `approve` kèm phạm vi bản, không chỉ cờ có `approve`). Thêm ca kiểm: người
`read` công ty A + `approve` công ty B gọi stats bản A → 404/403.

## NÊN SỬA

**N1. Vòng đời hook: mở phiên chưa về mà đã gỡ (phase-02 mục 3).** `Body key={data.id}`; người dùng bấm lướt qua nhiều bản: `POST` mở còn đang bay thì cleanup chạy, `session_id`
về sau không còn ai đóng. Phiên mồ côi bị việc đêm đóng `TIMEOUT` 0 nhịp và hiện thành *không đo được* oan, lại đúng với người hay lướt. Cần cờ `cancelled` trong effect: khi
`open` resolve mà đã gỡ thì gửi `end` ngay. Thêm ca vitest "gỡ trước khi mở xong". Phụ thuộc effect chỉ là `[bom.id, hasFormula, enabled]`, không phải đối tượng `bom`
(`useBom` refetch sau khi sửa dòng đổi tham chiếu, sinh phiên mới liên tục); ca: refetch không mở phiên thứ hai. Lưu ý `hasFormula` đổi khi người soạn thêm dòng vai 9 vào bản nháp.

**N2. Token hết hạn lúc rời trang (phase-02 mục 3, dòng 401).** `fetch keepalive` dùng token đang lưu, không làm mới được. Người để tab mở lâu rồi đóng thì nhịp ẩn / `end`
rớt 401, mất tới 30 giây cuối. Chấp nhận được nhưng phải ghi vào mục 6 (đo thiếu, không bao giờ thừa), và hook nên làm mới token bằng một nhịp thường khi tab hiện lại trước khi
tin vào `keepalive`. `pageshow` với `event.persisted` (bfcache) phải đặt lại trạng thái: hiện kế hoạch không nói, phiên cũ có thể đã đóng ở máy chủ.

**N3. Giới hạn tần suất không đủ và không khả thi y như viết (quyết 3; phase-01 mục 4).** `core/limiter.py` là slowapi **in-memory, theo IP**; `start.prod.sh` chạy
`--workers 2` nên "20 nhịp/phút" thực ra là 40 và đếm riêng từng tiến trình; muốn theo người phải chép `_rate_key` (private ở telemetry, plan đã ghi nợ DRY). Vì C1 đã dùng ràng buộc
trong DB (khoảng cách tối thiểu giữa hai nhịp), nên đổi giới hạn thành chỉ để bảo vệ tải: giữ 30 mở / phút, nhưng **không 429 ở `end`** (mất `end` = mất số đo). Hook
hiện trên 429 thì `restore` và giữ `seq`, ổn.

**N4. Mốc `days` ngang `RETENTION_DAYS` làm `unmeasured_views` nhảy sai ở mép (quyết 13; phase-01 mục 4).** Phiên bị xóa theo 480 ngày, còn dòng `formula_view` giữ theo
mốc 16 tháng làm tròn về đầu tháng (`system_log/retention.py`), có đã lưu R2 mới xóa; kỳ gần 480 ngày sẽ báo "không có phiên" oan cho dòng đã mất phiên. Sửa: `days` tối đa 450,
hoặc `unmeasured_views` chỉ đếm dòng `formula_view` sau `now - RETENTION_DAYS + 7`. Ghi rõ: bảng phiên **không** được gói lên R2 như bốn bảng nhật ký; xóa là mất hẳn.

**N5. Lời văn thông báo chưa đúng sự thật và chưa chạm quyền của chủ dữ liệu (phase-02 mục 6; plan quyết 8, câu 2, 3).**
- Câu *"không ghi gì ngoài thời gian"* sai: bảng còn `login_session_id` nối tới thiết bị và IP ở `tab_login_session`, và dòng `formula_view`. Đổi thành liệt kê đủ.
- Plan.md câu 2 viết *"thành chứng cứ dùng được trong xử lý nội bộ"*; mâu thuẫn với dòng *"số liệu tham khảo, không phải bằng chứng"* ở mục 7. Bỏ ý chứng cứ; ghi
  *không dùng một mình làm căn cứ xử lý, chỉ để người duyệt hỏi lại*. Mục tiêu bài này là "đánh giá ý đồ" (lời anh Được), nên mục đích nêu cho nhân viên phải khớp (bảo vệ bí mật công thức) và
  không dùng sai mục đích (đánh giá năng suất) vì công tắc đã tách riêng khỏi hồ sơ cách làm việc.
- Câu 3 *"người xem không thấy số của mình"*: quy định bảo vệ dữ liệu cá nhân cho chủ thể quyền yêu cầu xem dữ liệu của mình. Hỏi pháp chế; phương án nhẹ là nhân sự xuất số liệu theo yêu cầu.
- Thời hạn ghi trong thông báo (16 tháng) khác mã (480 ngày): thống nhất con số.

**N6. Migration và bài canh (phase-01 mục 3, 6).**
- `view_audit_id` không khóa ngoài là đúng: `tab_audit_log` phân vùng `RANGE(YEAR(created_at))` với khóa chính phức hợp `(id, created_at)`, MySQL không cho khóa ngoài trỏ vào bảng
  phân vùng. Ghi lý do này (hiện chỉ ghi "bảng phân vùng"), kèm hệ quả: dòng `formula_view` bị dọn thì `view_audit_id` treo, lịch sử chỉ truy theo `IN (id trang)` nên vô hại.
- Bài canh `test_pham_vi_luat_bat_bien.py` có bảng miễn trừ theo tệp; plan nói không cần miễn trừ vì cùng tệp có `get_scoped`. Đúng với `controller.py` nhưng phải kiểm lại khi
  tách tệp theo luật 200 dòng. Nếu tách đường beat/end (chỉ `get_current_user`) sang tệp riêng thì phải thêm dòng miễn trừ có lý do, theo mẫu `usage_profile/telemetry_controller.py`.
- `down_revision` phải là `stock818` (kiểm `alembic heads` ngay trước khi viết). Bốn chỉ mục: `ix_fvs_open_beat (end_reason, last_beat_at)` ổn cho việc đêm; `ix_fvs_started`
  trùng tiền tố với `ix_fvs_bom_started`? Không trùng (cột khác), nhưng có thể gộp `started_at` thành chỉ mục duy nhất cho dọn và bỏ nếu dọn dùng `id`; để tùy.
- Việc đêm 04:25: lịch hiện có 04:20, 04:30, 04:45; đặt 04:25 không trùng, nhưng dọn bằng `purge_in_batches` trần 500 lô × 2000 = 1 triệu dòng, thừa cho 220 nghìn/năm.

**N7. Bộ ca kiểm thiếu (phase-03).**
Thiếu: (1) vệ sinh C1 (nhịp dồn nhanh không vượt cận trên tổng); (2) `end` đầu tiên 0/0 (C2); (3) quyền `approve` hẹp, `read` rộng (C3); (4) mở bản bị khóa quyền giữa chừng
(nhịp vẫn chạy được sau khi bị thu `bom.read`; chấp nhận nhưng chốt bằng ca); (5) hai tab cùng bản: tổng `visible_seconds` ở bảng gộp; (6) công tắc tắt giữa phiên;
(7) `/api/formula-view-stats` ghi `tab_request_log` còn `formula-view-sessions` thì không, đã có (S19), nhưng thêm ca bảo đảm **thân nhịp không bị lưu** nếu về sau gỡ khỏi
`SKIP_PATH_PREFIXES`; (8) đường đọc stats không chứa email/IP (`user_name` thôi). (9) vitest: `vi.useFakeTimers({toFake: [..., "performance"]})` chứ mặc định không giả `performance.now()`
nên các ca bộ đo sẽ chạy giờ thật; ghi vào phase-03 mục 4.
SQLite xanh giả: đã nêu (M-C, M-T); thêm: kiểu `DATETIME` làm tròn giây ở MySQL nên `elapsed` lệch ±1 giây, ca (S) không thấy, ca (M) phải kiểm cận 2 giây; và `UPDATE ... WHERE beat_count = :seq-1`
trên SQLite tuần tự, không chứng minh gì (đã ghi M-C là đúng; nhớ dùng hai kết nối thật, `REPEATABLE READ` mặc định: `UPDATE` đọc hiện hành nên điều kiện đúng; **không** dùng
`SELECT` rồi tin giá trị `beat_count` ở Python để tính `elapsed` trong cùng giao dịch dài, mỗi nhịp là một giao dịch mới).

## GỢI Ý

- Mã 409 đang gánh ba nghĩa (đã đóng, lệch `seq`, thua cuộc chen nhau). Trả `detail.code` riêng (`closed`/`seq_gap`/`conflict`) để hook không đoán; hook hiện trông vào
  `end_reason`/`beat_count` có hay không trong phần thân.
- Cột *Hiện trên màn* cộng nhiều tab trùng giờ; hiển thị kèm `span_seconds` để người duyệt thấy `visible > span` = chạy song song.
- `MAX_DELTA_MS = 600_000` cho phép một nhịp đơn lẻ khai 10 phút; với C1 sửa xong thì thừa; hạ về 120_000.
- `log_formula_views(..., "phiên xem")` sẽ ghi `formula_view` kèm chữ *(phiên xem)* cho lần mở từ bộ đệm; đã có ở plan. Cập nhật bài P6 cho chuỗi này nếu có so khớp (grep `Xem công thức (`).
- Ghi vào `api.md` của `formula_view` (đường thứ bảy) như plan đã định.
- Số sau cùng "~220 nghìn dòng mỗi năm": 30 người × 20 phiên × 365 = 219 nghìn; đúng nếu mỗi ngày làm việc ~ 250 thì ~150 nghìn; không đáng lo.

## Điều đã đúng (giữ nguyên)

Đồng hồ chỉ ở máy chủ, không nhận mốc giờ từ trình duyệt; `extra="forbid"`; `UPDATE` có điều kiện `beat_count`; phiên người khác trả 404; công tắc riêng (không dùng chung
`usage_tracking_enabled`); không thêm entity hay khóa quyền (B07 và bài đếm không đổi); đường `/api/formula-view-*` tách khỏi `/api/boms*` (bài đếm 15 đường không động);
không thêm hàm ghi nhật ký mới nên `test_bo_ma_hanh_dong_cr358` không đổi; `daily_sources.py` đã loại `formula_view` nên hồ sơ cách làm việc không đếm; migration viết tay, chạy lại được,
không `raise` sau DDL; ghi mục 6 thẳng thắn về chỗ không đo được (chặn beacon, chụp màn hình, giả chuột) và cột *không đo được* cho trường hợp chặn đường phiên.

## Về ước lượng 6,75 ngày

Hơi lạc quan. Việc ẩn: bộ đo + hook có vòng đời bất đồng bộ và bộ ca giờ giả (N1, N2, N7) cỡ 2,5 ngày thay vì 2; script MySQL hai luồng + dựng database tạm + migration lên/lùi 0,75
ngày thay vì phần trong 1,5; ba tài liệu (`api.md` dựng bằng máy, tệp 01 mục 15.1, tệp 02) và sửa bài canh 0,5; mỗi lần ra bản mới còn nhật ký task và sổ change-log. Đề xuất **8 đến 8,5 ngày**
cộng 0,5 ngày pháp chế/Nhân sự chốt lời văn (ngoài tay lập trình).

## Câu chưa chốt

1. Có chấp nhận ghi rõ "số đo chỉ là cận trên" trong thông báo cho người duyệt không (C2), hay muốn làm phương án chặn nạp dòng công thức khi chưa có phiên (đổi hợp đồng P4/P6)?
2. Ngưỡng "phiên rỗng": 3 giây có hợp lý với thao tác đổi bản thật của phòng Sản xuất?
3. Người duyệt có xem được số liệu của chính mình không (người có `bom.approve` cũng bị đo như mọi người)?

**Status:** DONE_WITH_CONCERNS
**Summary:** Trả lại sửa kế hoạch rồi mới đi tiếp; ba điểm chặn đều sửa trên giấy, rẻ.
**Concerns/Blockers:** C1 (kẹp thời gian từng nhịp cho lãi 1,67 lần, ca K4 khóa nhầm bất biến), C2 (mở rồi đóng 0 không bị bắt, số đo chưa nói rõ chỉ là cận trên), C3 (phạm vi stats dùng `read` thay vì `approve`).
