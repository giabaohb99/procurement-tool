# Phase 03. Kiểm thử: SQLite, MySQL, kẻ phá, giờ giả

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-818-san-pham-thoi-luong-xem-cong-thuc |

Ưu tiên P2 · chưa làm · ước 2 ngày · trước: phase 01, 02 · sau: agent rà mã. Phase này **chỉ sở hữu tệp bài kiểm và script kiểm**; thấy lỗi thì
báo lại phase sở hữu tệp mã, không tự sửa mã.

Ký hiệu: (S) SQLite trong bộ nhớ qua `test/backend/conftest.py`; (M) MySQL, database tạm `sp_818_*` dựng bằng `alembic upgrade head`, xóa sau khi
chạy; (V) vitest + jsdom, giờ giả **`vi.useFakeTimers({ toFake: ['setTimeout', 'setInterval', 'clearTimeout', 'clearInterval', 'Date',
'performance'] })`** (mặc định vitest không giả `performance.now()`, bộ đo sẽ chạy giờ thật). Dữ liệu giả số 9 (mã `HH9036`, bản có dòng `NLT9001`
vai 9), cấm dữ liệu thật. Trong (S), mốc giờ dựng bằng cách đặt lùi `started_at`, `last_beat_at` trực tiếp trong bài.

## 1. Backend (S): `test/backend/test_thoi_luong_xem_cong_thuc_cr818.py`

| # | Ca | Mong đợi |
|---|---|---|
| S1 | Mở phiên với `bom.read`, bản có dòng vai 9 | 200, `session_id` số, `beat_seconds = 30`, `idle_seconds = 120`; một dòng phiên `end_reason = 0`; `view_audit_id` trỏ đúng dòng `formula_view` |
| S2 | Mở hai lần trong 10 phút | Hai phiên, **cùng** `view_audit_id`; chỉ một dòng `formula_view` |
| S3 | Bản chỉ có bao bì | `session_id = null`, không dòng phiên, không dòng `formula_view` |
| S4 | Công tắc tắt trước khi mở | Mở trả `null` |
| S5 | Thiếu `bom.read`; bản không có | 403; 404 |
| S6 | Nhịp `seq = 1`, `active_ms = 20000`, `visible_ms = 25000`, phiên mở 30 giây trước | Cộng đúng 20000, 25000; `beat_count = 1`, `accepted = true` |
| S7 | Kẹp tổng dồn: phiên mở 5 giây trước, khai `visible_ms = 120000` | Cộng `<= 7000`; nhịp kế (sau 5 giây nữa) khai 120000: tổng `<= 12000` |
| S8 | `active_ms > visible_ms` | `active` bị kẹp bằng `visible` |
| S9 | Gửi lại `seq` đã nhận | 200 `accepted = false`, không cộng |
| S10 | Nhảy `seq` (`beat_count + 2`) | 409 `seq_gap` kèm `beat_count` |
| S11 | Nhịp sau khi im 11 phút | 409 `closed`, phiên `TIMEOUT`, `ended_at = last_beat_at` |
| S12 | Phiên quá 4 giờ | Nhịp cộng rồi `closed = true`, `CAP` |
| S13 | Đóng; đóng lần hai; đóng 1 giây sau nhịp cuối | 200, `CLIENT`, phần dư được cộng (đóng không chịu luật 5 giây); lần hai không đổi gì |
| S14 | Số liệu theo bản: ba người, năm phiên, một phiên `TIMEOUT` 0 nhịp, một dòng `formula_view` không phiên | Đúng `sessions`, `span_seconds`, tổng, phiên dài nhất, `silent_sessions = 1`, `unmeasured_views = 1`; xếp theo `span_seconds` giảm |
| S15 | Số liệu: chỉ `bom.read`; `read` + `approve`; admin | 403; 200; 200 |
| S16 | Lịch sử `object=bom`, `views=all`: người duyệt / người chỉ đọc | Dòng `formula_view` có / **không có** ba khóa `view_*` |
| S17 | Số câu SQL của số liệu và của lịch sử | Cố định, bằng nhau giữa 3 và 50 người (lịch sử: bài đếm của P6 vẫn đạt) |
| S18 | Việc đêm `dry_run` rồi thật | Đóng phiên treo; xóa phiên quá 500 ngày; không đụng phiên mới |
| S19 | `/api/formula-view-sessions/*` không sinh dòng `tab_request_log`; `/api/formula-view-stats` có | Như mô tả |
| S20 | `/api/auth/me` | Có `formula_view_timing` theo công tắc |
| S21 | `days = 451` | 422 |
| S22 | Lướt: phiên A đóng `CLIENT` với `visible_ms = 800`, phiên B (bản khác) mở 2 giây sau | A **không** tính `silent_sessions` |
| S23 | Phiên mồ côi: mở, `end` 0/0 ngay, phiên khác mở trong 10 giây | Không tính `silent_sessions` |

## 2. Kẻ phá và ca thiếu của rà cổng 2 (S): `test/backend/test_thoi_luong_xem_ke_pha_cr818.py`

| # | Ca | Mong đợi |
|---|---|---|
| K1 | Nhịp lên phiên của người khác; `sid` không có; `sid` âm, chữ | 404 hai ca đầu (không lộ phiên có tồn tại); 422 ca cuối |
| K2 | Thân có trường giờ (`started_at`, `now`), trường lạ, `user_id` | 422 (`extra="forbid"`) |
| K3 | `active_ms` âm, quá 120000, số thực, chuỗi | 422 |
| K4 | 1000 nhịp liền cùng phiên, `seq` tăng dần, mỗi nhịp khai 120000 ms; rồi 20 nhịp, mỗi nhịp sau 3 giây giả | Bất biến: `visible_ms <= (last_beat_at - started_at) + 2 giây` và `active_ms <= visible_ms` sau mọi nhịp; nhịp cách dưới 5 giây trả `accepted = false`, không cộng |
| K5 | Đường mở thuộc nhóm nặng | `classify_heavy_group("POST", "/api/formula-view-sessions")` ra nhóm mới; nhịp, đóng ra `None`; ca 429 theo khuôn bài trần Redis của bao-CR-729 (Redis giả) |
| K6 | Mở phiên cho bản ngoài phạm vi; bản không có quyền đọc | 404 / 403; không dòng phiên |
| K7 | Đã đóng mà gửi nhịp | 409 `closed`, không cộng |
| K8 | Thân rất lớn (1 MB) | 413 hoặc 422, không làm treo |
| K9 | **Phiên rỗng** (rà C2): mở, `end {seq: 1, 0, 0}`, không mở phiên nào sau đó | `silent_sessions = 1`; `unmeasured_views = 0` (dòng xem có phiên) nhưng cột *không đo được* của người đó = 1 |
| K10 | **Phạm vi duyệt** (rà C3) | Hôm nay `bom` là `PUBLIC` trong `SCOPE_FIELDS` nên phạm vi `read` và `approve` trùng nhau, không dựng được ca *`approve` hẹp, `read` rộng* bằng dữ liệu. Bài bọc `get_scoped` bằng `monkeypatch` và khẳng định đường số liệu và nhánh `view_*` của lịch sử gọi với hành động `"approve"`; `get_scoped` trả `None` thì số liệu 404, lịch sử không có ba khóa. Ngày `bom` có cột phạm vi thì thêm ca dữ liệu thật |
| K11 | Bị thu `bom.read` giữa phiên (xóa cache quyền) | Nhịp vẫn được nhận (chốt hành vi: phiên đã mở, dữ liệu đã ở trình duyệt; đo tiếp là đúng mục đích); mở phiên mới thì 403 |
| K12 | Hai tab cùng bản, cùng lúc, mỗi tab khai đủ | Hai phiên; số liệu `visible_seconds` có thể lớn hơn `span_seconds` cộng hai phiên chồng nhau; `sessions = 2` |
| K13 | Tắt công tắc giữa phiên | Nhịp trả `accepted = false, closed = true`, không cộng; bật lại thì mở phiên mới được |
| K14 | Bài canh: `/api/formula-view-sessions` có trong `SKIP_PATH_PREFIXES` | Gỡ khỏi danh sách thì bài đỏ (để thân nhịp không bị lưu vào `tab_request_log`) |
| K15 | Số liệu không lộ thông tin thừa | Mỗi dòng chỉ có các khóa ở phase-01 mục 4; không `email`, `ip`, `login_session_id` |

## 3. MySQL (M): `backend/scripts/kiem_thoi_luong_xem_cr818_mysql.py`

Từ chối mọi database không có tiền tố `sp_818_`; dọn trong `finally`; công thức dựng database tạm ghi đầu tệp (`alembic upgrade head`; nếu chép
`create_all` thì `alembic stamp` đúng đầu rồi mới `upgrade`, bẫy đã gặp ở P5, P6). In số đếm, không in tên người.

| # | Ca | Mong đợi |
|---|---|---|
| M-W | Migration lên, lùi, lên; chạy hai lần liền; dừng sau bước 1 rồi chạy lại; `--autogenerate` sau khi lên không sinh dòng nào chạm bảng mới; `down_revision` khớp `alembic heads` | Không lỗi; `SHOW INDEX` khớp phase 01 mục 2 |
| M-C | Hai luồng gửi cùng `seq` cùng lúc (`threading`, hai kết nối thật, `REPEATABLE READ` mặc định, mỗi nhịp một giao dịch mới) | Đúng một luồng `rowcount = 1`, luồng kia 409 `conflict`; tổng không cộng đôi |
| M-T | Mốc giờ theo `NOW()` của MySQL; múi giờ phiên kết nối khác UTC; `DATETIME` làm tròn giây | Bất biến K4 giữ trong cận 2 giây |
| M-P | Tìm `formula_view` vừa ghi bằng câu có `created_at >= now - 10 phút`; `EXPLAIN` | Dùng chỉ mục, tỉa phân vùng |
| M-L | 200 phiên giả, 20 nghìn nhịp | Số liệu theo bản dưới 50 ms; `EXPLAIN` dùng `ix_fvs_bom_started` và `ix_fvs_user_started` (luật trừ lướt) |

## 4. Giao diện (V)

| Tệp | Ca |
|---|---|
| `utils/formula-view-meter.test.ts` | Hiện + tiêu điểm + thao tác: cộng đúng; im 120 giây thì dừng ở đúng `lần thao tác cuối + 120 giây`; mất tiêu điểm: chỉ `visible` tăng; ẩn: cả hai dừng; `takeDelta` đặt về 0, kẹp 120000 mỗi lần, phần dư giữ lại; `restore` cộng lại |
| `hooks/use-formula-view-timing.test.tsx` | Gắn thì mở phiên; mỗi 30 giây giả một nhịp với `seq` tăng; `visibilityState = 'hidden'` thì gửi ngay một nhịp keepalive rồi không nhịp nữa; hiện lại thì gửi một nhịp thường rồi chạy tiếp; mất tiêu điểm thì `active_ms` 0, `visible_ms` có; lỗi mạng giữ phần đo và giữ `seq`; `accepted = false` thì `restore`; 409 `closed` thì mở phiên mới; 409 `seq_gap` thì bắt lại `seq`; `pagehide` và gỡ gửi `end` bằng `fetch` có `keepalive: true` và `Authorization`; **gỡ trước khi mở xong thì gửi `end` ngay khi mở về**; **tải lại `bom` (đối tượng mới, cùng id) không mở phiên thứ hai**; `pageshow` có `persisted` thì mở phiên mới; cờ tắt hoặc bản không công thức thì không gọi gì; `session_id = null` thì không nhịp |
| `components/bom-view-stats-panel.test.tsx` | Chỉ hiện với `bom.approve`; thu gọn mặc định không gọi API; cột *khoảng phiên* có và là cột xếp mặc định; nhãn *trình duyệt khai*; chú thích *không đo được*; dòng *số tham khảo, không phải bằng chứng*; 404 hiện câu không có quyền |
| `components/bom-detail-panel.test.tsx` (tạo mới, chưa có) | Dòng thông báo hiện khi cờ bật và bản có công thức; ẩn khi tắt |
| `components/product-history-timeline.test.tsx` (thêm ca) | Dòng xem có `view_sessions` hiện *trình duyệt khai: ...*; không có thì như cũ |

## 5. Lệnh

```bash
docker compose exec -T api python -m pytest test/backend/test_thoi_luong_xem_cong_thuc_cr818.py test/backend/test_thoi_luong_xem_ke_pha_cr818.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_pham_vi_luat_bat_bien.py test/backend/test_pham_vi_khai_du_b07.py test/backend/test_bo_ma_hanh_dong_cr358.py test/backend/test_san_pham_p5_quyen_api_cr815.py test/backend/test_san_pham_p4_quyen_va_canh_cr814.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend -q --timeout=120 -k "cr816"
docker compose exec -T api python -m pytest test/backend/test_tran_tan_suat_cr729.py -q --timeout=120
docker compose exec -T api sh -c "pip install -q ruff && python -m ruff check app"
docker compose exec -T erp npm run typecheck && docker compose exec -T erp npm run lint
docker compose exec -T erp npx vitest run src/modules/production
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
```

Không chạy cả `test/backend` hay cả vitest (luật 7 của luật chung).

## 6. Kiểm tay trên dev

Hai tài khoản: một vai `mfg_bom_viewer`, một vai `mfg_manager`. Người xem mở bản, để yên 3 phút, thao tác 2 phút, chuyển sang cửa sổ khác 2 phút
(bản vẫn hiện), thu nhỏ trình duyệt 2 phút, đóng tab. Người duyệt mở khối *Ai đã xem bản này*: chủ động khoảng 4 phút (2 phút đầu tính từ lúc mở
bản, 1 phút im không tính, 2 phút thao tác; lúc ở cửa sổ khác không có tiêu điểm nên không tính), hiện trên màn khoảng 7 phút (lúc thu nhỏ không
tính), khoảng phiên khoảng 9 phút, một phiên; dòng *Xem công thức* trên lịch sử có thời lượng. Lặp lại: (a) tiện ích chặn yêu cầu tới
`/api/formula-view-sessions`: *không đo được* 1; (b) lướt nhanh qua năm bản: không có phiên rỗng nào bị đếm.

## 7. Xong khi

Mọi ca ở mục 1 đến 4 đạt; bài canh mục 5 xanh; kiểm tay mục 6 đúng; báo cáo rà mã 0 Chặn.
