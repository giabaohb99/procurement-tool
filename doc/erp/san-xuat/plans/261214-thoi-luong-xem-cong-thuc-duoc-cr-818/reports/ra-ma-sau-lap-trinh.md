| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 14/12/2026 | rà mã độc lập (code-reviewer) | Hiệu lực | duoc-CR-818 |

# Rà mã sau lập trình: đo thời lượng xem công thức định mức (duoc-CR-818)

Phạm vi: toàn bộ mã CHƯA commit trên nhánh `feature-product` (backend `formula_view_session/*`, migration `fvsess818`, sáu tệp `core/`, `auth/controller.py`, `product_history/service.py`, `setting/service.py`, hai script MySQL, bài kiểm; giao diện `modules/production/*`, `auth-types.ts`, `query-keys.ts`). Không sửa mã, không commit.

## 0. Kết luận

**Không có điểm chặn.** C1, C2, C3, N1 đến N7 của `ra-ke-hoach-cong-2.md` đều đã nằm thật trong mã (mục 3). Có **3 điểm nên sửa** trước khi lên prod (N-1 đến N-3, hai điểm làm số bị che hoặc sai, một điểm là hiệu năng) và một số gợi ý.

## 1. Kết quả chạy thử

| Việc | Kết quả |
|---|---|
| pytest `*cr818*` + b07, cr358, cr538, bất biến phạm vi, P4 đến P6, usage_profile, hồ sơ làm việc (60+ tệp, 713 bài) | 713 xanh, 1 đỏ: `test_san_pham_p6_canh_cr816::test_only_whitelisted_files_touch_change_log_values` do `modules/stock/item_detail.py` (CR-810, 819), KHÔNG phải CR-818 |
| 122 tệp bài canh có nhắc `rate_limit / logging_policy / app_settings / SCOPE_FIELDS / code_sets / usage_profile` | Đỏ toàn bộ nằm ngoài CR-818: `agent_hub` (4), `gui_lai_email_cr727`, `stress_gui_thu`, `nghi_nhieu_khoang_ngay_cr683`, `canh_do_dai_o_chu_cr538` (hai bài, báo `stock.*`, `purchase_order.DeliveryBase`, `goods_receipt`, không có `formula_view_session`); 3 tệp `cr784/cr800` lỗi thu thập `StopIteration`. Cần người giữ phần kho, thu mua nhìn, nhưng nên xác nhận chúng đỏ cả trên `HEAD` sạch trước khi gộp |
| ruff `app scripts/kiem_cr818_mysql*` | 2 lỗi F401, cả hai ở `stock/` (`stock_matrix.py`, `warehouse_schema.py`), không phải CR-818 |
| `npx tsc --noEmit` | chỉ lỗi cũ `packaging-bom-import-button.tsx(43)` |
| eslint `production core/auth shared/constants` | 0 lỗi |
| vitest `production`, `core/auth` | 34 tệp, 251 xanh, 1 expected fail |
| `alembic heads` | một đầu `fvsess818` |
| MySQL thật (`kiem_cr818_mysql`, DB tạm `rv_cr818_rv`, đã xóa, đã soát `show databases like 'rv_%'` = 0) | Đạt: migration lên / lùi / lên lại / chạy lại / dừng giữa chừng / bù chỉ mục / không trôi dạt / một đầu; hai luồng cùng `seq` đúng một thắng; bất biến cận 2 giây theo giờ MySQL; EXPLAIN dùng `ix_fvs_bom_started`, `ix_fvs_user_started`; 200 phiên 1,4 ms |

## 2. Nên sửa

**N-1 (số bị che): cờ "phiên rỗng" bị tắt bởi bất kỳ phiên nào bắt đầu TRONG vòng đời của nó.**
`stats_service.py:31-32`: `other.started_at >= S.started_at` rồi `tail → other.started_at <= 10 giây`. Vế sau chỉ chặn trên về khoảng chênh, nên phiên khác bắt đầu **trong lúc** phiên rỗng còn sống (tab khác, bản khác) cũng được tính "đã đi tiếp". Người cố ý dựng một phiên dài (tab A có nhịp thật) rồi mở/đóng thật nhiều phiên rỗng trong lúc đó thì mọi phiên rỗng trừ cái cuối được coi là lướt. Chỉ ảnh hưởng cột `silent_sessions` (tín hiệu phụ, `sessions`/`span` vẫn đúng) nên xếp "nên sửa", không chặn.
Sửa: đòi phiên kia bắt đầu **sau khi phiên này kết thúc**: `other.started_at >= tail - 2 giây` (cùng `other.started_at <= tail + 10 giây`, viết theo cột, không bọc hàm).

**N-2 (hiệu năng, cùng chỗ): EXISTS không có cận trên sargable.**
Cùng dòng: điều kiện `TIMESTAMPDIFF(...) <= 10` bọc cột nên chỉ mục `ix_fvs_user_started` chỉ dùng được cận dưới `started_at >= S.started_at`: mỗi phiên rỗng quét mọi phiên **về sau** của cùng người (mọi bản). EXPLAIN trong script chỉ chạy 200 phiên nên không thấy. Người duyệt xem một bản có người từng có hàng nghìn phiên thì cỡ n² ở một lượt `/summary`. Sửa chung với N-1: viết `other.started_at BETWEEN tail - 2s AND tail + 10s` bằng `tail + timedelta` phía SQL (cột trần hai đầu), rồi thêm một ca MySQL 5 nghìn phiên của một người.

**N-3 (số bị che nhẹ): giao diện bỏ đo vĩnh viễn sau khi chạm trần 4 giờ.**
`formula-view-timer.ts:120-123`: `out.closed` đặt `sessionId = null` rồi thôi, không mở lại. `closed=true` đến từ hai nguồn (chạm trần `CAP` ở `beat_service.py:103`, và công tắc tắt `beat_service.py:80`) nên giao diện không phân biệt được. Người mở một bản quá 4 giờ thì phần sau không có số đo và cũng không hiện ở "không đo được" (vì phiên có đủ nhịp). Sửa: khi `out.closed && out.accepted` (tức là CAP, công tắc tắt trả `accepted=false`) thì gọi `openSession()`; hoặc ghi rõ ở `api.md` và lời văn rằng một lần mở chỉ đo 4 giờ.

**N-4 (số bị thiếu): phiên mồ côi lấy mất phần đo của phiên đang sống.**
`formula-view-timer.ts:75`: `api.end(res.session_id, { seq: 1, ...meter.takeDelta() })`. Khi kết quả mở về trễ (StrictMode ở dev, đổi bản nhanh), `meter` lúc đó là bộ đo của phiên MỚI, nên `takeDelta()` rút phần đo đang tích của phiên mới nhét vào phiên cũ. Phiên mới bị hụt, phiên cũ nhận dư (vẫn bị kẹp nên không thổi lên). Sửa: `{ seq: 1, active_ms: 0, visible_ms: 0 }`.

**N-5 (race hẹp, `beat_service.py:58-61`):** `_close_timeout` thiếu điều kiện `beat_count == s.beat_count`. Hai tab/lần gửi lại cùng lúc: một nhịp vừa cập nhật `last_beat_at`, nhịp kia đọc ảnh chụp cũ thấy "quá 600 giây" rồi đóng nhầm phiên đang sống bằng `TIMEOUT`. Cần phiên im đúng quanh mốc 600 giây nên hiếm. Sửa: thêm `S.beat_count == s.beat_count` vào `WHERE` (như `end_session`).

## 3. C1, C2, C3, N1 đến N7 đã vào mã thật chưa

| Mục | Có trong mã | Chỗ |
|---|---|---|
| C1 kẹp theo tổng dồn từ lúc mở | Có | `beat_service.clamp_delta` (`elapsed + 2000 - visible_ms`); bài `test_k4_*` (1000 nhịp, nhịp 5 giây, người gửi nhanh) xanh; MySQL M-T xanh |
| C1 khoảng cách 5 giây trong điều kiện `UPDATE` | Có | `beat_service.py:98-99` (`last_beat_at <= now - 5s`) cùng `beat_count == seq - 1`; `end` miễn luật 5 giây có chủ ý |
| C1 `active <= visible` | Có | `min(active_ms, v)` mỗi nhịp, nên tổng cộng cũng đúng |
| C2 đồng hồ chỉ ở cơ sở dữ liệu | Có | `clock.db_now` dùng ở mọi nơi (mở, nhịp, thống kê, việc đêm); không có `datetime.now/utcnow` trong module; nhật ký `created_at` cũng `server_default now()` nên khớp mốc chống lặp 10 phút |
| C3 cổng `approve` | Có | `access.can_view_stats` (`bom.read` + `bom.approve` + `get_scoped(..., "approve")`) dùng chung cho `/stats` và ba khóa lịch sử; bài `k10`, `s16` |
| N: phiên của người khác 404 | Có | `_load` lọc `user_id`; `k1` |
| N: thân yêu cầu | Có | `extra=forbid`, `StrictInt`, `ge/le`, trần 2 KB đọc theo luồng trước khi parse (chunked cũng bị 413) |
| N: rate limit chỉ ở đường MỞ | Có | `HEAVY_RULES` khớp đúng POST gốc; mức là `RATE_LIMIT_HEAVY_PER_MINUTE = 20` (đề bài nói 30, mã và docstring đều ghi 20, nhất quán) |
| N: không ghi thân yêu cầu | Có | `/api/formula-view-sessions` ở `SKIP_PATH_PREFIXES`; `/api/formula-view-stats` không nằm trong, vẫn ghi dấu vết; `k14`, `s19` |
| N: công tắc | Có | `formula_view_timing_enabled` ở `REGISTRY`, `setting/service.FIELDS`, `/api/auth/me`; tắt thì mở trả `session_id=null`, nhịp trả `accepted=false, closed=true`; `s4`, `k13` |

## 4. Soi theo từng trọng tâm

1. **Chống gian.** Không tìm ra đường thổi số: tổng `visible_ms <= (last_beat_at - started_at) + 2 giây` sau mọi nhịp dù dồn hay chen; `seq` giả bị `seq_gap` / replay `accepted=false`; phiên người khác 404; gửi lại không cộng đôi (nhưng xem G-3). Hướng ngược (số bị **che**) là thứ trình duyệt luôn làm được vì nó khai số: chặn mạng, không gửi nhịp. Mã đã đối phó đúng: `unmeasured_views` (dòng `formula_view` không phiên nào trỏ tới) và `silent_sessions`; điểm yếu của hai tín hiệu này là N-1 và dedupe 10 phút của nhật ký (một phiên rỗng mở trong 10 phút sau một lượt xem GET che luôn lượt đó khỏi `unmeasured_views`). Lời văn "cận trên" nói thật; `span_seconds` là số duy nhất máy chủ tự thấy. Phiên rỗng (`k9`), `span` đều đúng nghĩa.
2. **Quyền và riêng tư.** `/stats` 403 thiếu `approve`, 404 ngoài phạm vi `approve`; ba khóa `view_*` chỉ có khi `can_view_stats` (kiểm bằng `s16`); `/api/auth/me` chỉ mang một cờ bool; không có đường audit-logs / export nào đọc `tab_formula_view_session`; `login_session_id` không bao giờ ra API (`k15`). Thông báo (`formula-view-notice.tsx`) nói thật: phiên đăng nhập kéo theo thiết bị / IP, 500 ngày, mục đích, cận trên, không ghi dòng nào. Một lưu ý nhỏ về lời văn: "Muốn xem số liệu về mình, liên hệ phòng Nhân sự" cần Nhân sự thật sự có đường làm việc đó (không có API nào cho phép người thường xem số của mình).
3. **Migration.** Chạy lại được (bảng đã có chỉ bù chỉ mục), một câu `create_table` nên không để bảng dở, `lock_wait_timeout = 60`, `downgrade` an toàn, một đầu, không trôi dạt so với mô hình (đã kiểm trên MySQL). Tác vụ đêm 04:25: `_close_stale` theo lô id, `purge_in_batches` theo lô, idempotent (`s18`), không giữ khóa lâu. Điểm nhỏ: không khóa ngoài là có chủ ý và ghi lý do đúng.
4. **Giao diện.** Không rò timer / listener (`detach` đối xứng, `clearInterval` ở `stopTimer`), StrictMode cho phiên mồ côi (nhưng xem N-4), `pagehide` + `pageshow` persisted đúng, thiếu `bom.read` hay cờ tắt thì không gọi API, lỗi im lặng, thử lại seq lệch **một lần** và không có vòng vô hạn (`seq_gap` ở nhịp thì chờ nhịp sau 30 giây, ở `end` thì một lần). Xem N-3 và G-1, G-2.
5. **Tương thích.** Các bài đếm đường, cr358, BB-4, B07, `usage_profile` không đếm đường mới: xanh. Router đăng ký đúng chỗ trong `main.py`, không đè `/api/boms*`.
6. **Quy ước.** Tên kebab-case / snake_case đúng; tệp backend đều dưới 140 dòng, `formula-view-timer.ts` 194 dòng (sát trần 200, đừng thêm nữa); chuỗi tiếng Việt, không emoji, không ngoặc kép góc; `max_length` không cần vì không có cột `String`. Mô tả đường API bằng docstring tiếng Việt có đủ.
7. **Bài kiểm xanh giả?** Bài chính chạy SQLite với `julianday` và `monkeypatch(db_now)`, nên không tự chứng minh được điều gì về giờ MySQL; phần đó được `kiem_cr818_mysql*.py` gánh và đã đạt khi tôi chạy lại. Ca kẻ phá (`k1` đến `k15`) đủ: replay, nhịp dồn, nhịp 5 giây, thân to, phiên người khác, trường lạ. Thiếu: ca N-1 (phiên rỗng bị che bởi phiên khác chạy cùng lúc) và ca tải N-2.
8. **Dữ liệu thật rò repo.** Không thấy tên người, email, mật khẩu, địa chỉ prod trong bài kiểm, script, tài liệu CR-818. Script MySQL chỉ in số đếm và từ chối `procurement`, `sp_thu`, `prod_snap`.

## 5. Gợi ý (không bắt buộc)

- **G-1:** `end` bằng `keepalive` lấy `access_token` hiện có, không làm mới (`formula-view-session-api.ts:56`). Token hết hạn lúc rời trang: `end` trả 401 → phiên nằm `OPEN` tới việc đêm, phần đo cuối mất (≤ 30 giây + phần dư). Chấp nhận được; nên ghi vào `api.md`.
- **G-2:** `closeSession` gửi `seq + 1` khi có nhịp đang bay (`timer.ts:93`). Nếu `end` tới máy chủ trước nhịp thì `seq_gap` rồi thử lại một lần theo `beat_count + 1`; thử lần hai có thể đụng `conflict` và bỏ cuộc, phần dư mất. Hẹp, có thể bỏ qua.
- **G-3:** nhịp có phản hồi bị mất (mạng) thì giao diện `restore(delta)` rồi gửi lại cùng `seq` kèm phần đo gộp; máy chủ đã nhận lần đầu nên trả `accepted=false` và giao diện lại `restore`, nên phần đo đã tính lần một bị gửi lại ở nhịp sau: tính đôi một đoạn. Bị kẹp tổng dồn nên không thổi lên quá cận, hợp với lời "cận trên".
- **G-4:** 20 lượt mở/phút/tài khoản bị 429 thì giao diện im lặng và lượt đó hiện ở "không đo được". Người duyệt lướt nhanh qua nhiều bản sẽ tự tạo tín hiệu giả; cân nhắc ghi vào `api.md` hoặc tăng riêng cho nhóm này.
- **G-5:** `product_history._view_durations` chỉ gắn thời lượng khi `spec.name == "bom"`; nếu các dòng `formula_view` cũng hiện ở lịch sử đối tượng khác (Sản phẩm) thì ở đó không có số và không ghi *không đo được*. Xác nhận đây là chủ ý.
- **G-6:** các lỗi đỏ ngoài CR-818 (mục 1) cần người giữ phần liên quan; trước khi gộp, chạy lại trên `HEAD` sạch để chắc không do CR-818 đẩy.

## 6. Câu hỏi còn mở

- Bài `test_san_pham_p6_canh_cr816` đỏ vì `stock/item_detail.py`: của CR-810/819 hay do tệp chưa khai ở danh sách trắng?
- Lời "liên hệ phòng Nhân sự để xem số liệu về mình": có quy trình thật chưa?
