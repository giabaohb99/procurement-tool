# Phase 02. Giao diện: bộ đo, dòng thông báo, khối *Ai đã xem bản này*

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-818-san-pham-thoi-luong-xem-cong-thuc |

Ưu tiên P2 · chưa làm · ước 2,5 ngày · trước: hợp đồng API ở [phase 01](phase-01-backend.md) mục 4 (làm song song được, ghép thật sau khi phase 01
xong) · sau: phase 03. Chỉ `frontend-v2/`; `frontend/` đóng băng, không đo. Bài kiểm (`*.test.ts(x)`) thuộc phase 03.

## 1. Mã đã soát (14/12/2026)

| Chỗ | Điều thấy | Hệ quả |
|---|---|---|
| `components/bom-detail-panel.tsx` | `BomDetailPanel` gọi `useBom(bomId)`, `Body` có `key={data.id}` nên đổi bản là gỡ, gắn lại; trong `Body` có bảng dòng, khối bung, lịch sử của bản | Gắn hook đo ở `Body` |
| `hooks/use-boms.ts` | `staleTime` 5 phút; sau khi sửa dòng, `useBom` tải lại và đổi tham chiếu đối tượng `bom` | Phụ thuộc của effect chỉ là `[bom.id, hasFormula, enabled]`, không phải đối tượng `bom` (tải lại không mở phiên thứ hai) |
| `shared/crud/crud-detail-page.tsx` | `TabsContent` không `forceMount` | Chuyển sang tab khác là gỡ `Body`, phiên đóng |
| `core/telemetry/telemetry-queue.ts` | `fetch keepalive` kèm Bearer từ `tokenStorage`, nuốt lỗi, không toast | Nhịp lúc ẩn và đóng phiên dùng đúng cách này |
| `core/telemetry/dwell-timer.ts` | Cộng dồn khi một cờ bật, cắt lúc được gọi | **Không** dùng: *chủ động* cần cắt đúng ở `lần thao tác cuối + 120 giây`; viết bộ đo thuần riêng cùng kiểu đồng hồ truyền vào |
| `components/product-history-timeline.tsx` | Có công tắc *Hiện lượt xem công thức* (`views=all`) | Dòng xem hiện thêm thời lượng khi API trả ba khóa |
| `core/auth/auth-types.ts` | `usage_tracking?: boolean` | Thêm `formula_view_timing?: boolean` |

## 2. Bộ đo thuần `utils/formula-view-meter.ts`

Không React, không hẹn giờ, đồng hồ truyền vào (`now: () => number`; giao diện truyền `performance.now()` nên đổi giờ máy không ảnh hưởng).
Trạng thái: `visible`, `focused`, `lastInputAt`, `cursor`, `activeMs`, `visibleMs`. `advance(t)`: nếu `visible` thì `visibleMs += t - cursor`; nếu
`visible && focused` thì `activeMs += max(0, min(t, lastInputAt + idleMs) - cursor)`; rồi `cursor = t`. Mọi sự kiện gọi `advance(now())` **trước**
khi đổi trạng thái: `setVisible(b)`, `setFocused(b)`, `markInput()`. `takeDelta()` gọi `advance` rồi trả `{active_ms, visible_ms}` (làm tròn, kẹp
`<= 120000` mỗi lần gửi, phần dư giữ lại) và đặt về 0; `restore(delta)` cộng trả lại khi máy chủ không nhận. Lúc tạo: `lastInputAt = now`.

## 3. Hook `hooks/use-formula-view-timing.ts`

`useFormulaViewTiming(bomId, hasFormula)`; chạy khi `user.formula_view_timing !== false`, `can('bom','read')`, `hasFormula` (bản có dòng
`line_role` 9 hoặc 10; đổi khi người soạn thêm dòng vai 9 vào bản nháp thì mở phiên lúc đó).

| Lúc | Làm |
|---|---|
| Gắn | Tạo bộ đo (`visible = visibilityState === 'visible'`, `focused = document.hasFocus()`); cờ `cancelled = false`; gọi mở phiên |
| Mở xong mà **đã gỡ** (`cancelled`) | Gửi `end` ngay với phần đo đang có (phiên mồ côi không bị bỏ treo; máy chủ không đếm là phiên rỗng vì phiên kế mở trong 10 giây, plan quyết 15) |
| `session_id = null` | Dừng hẳn |
| Nghe | `visibilitychange`, `focus` / `blur` của `window`, `pointerdown`, `pointermove`, `keydown`, `wheel`, `touchstart`, `scroll` (ở `document`, `capture`, `passive`); chỉ gọi hàm bộ đo, không `setState` |
| Mỗi `beat_seconds` khi tab hiện | `takeDelta()`, gửi nhịp qua `apiPost` (làm mới token được) với `seq` kế; `accepted: true` thì `seq + 1`; `accepted: false` (gửi lại, dồn nhịp) thì `restore`, đặt `seq = beat_count + 1`; lỗi mạng, 5xx, 429 thì `restore`, giữ `seq` |
| Tab chuyển sang ẩn | Dừng hẹn giờ, gửi ngay một nhịp bằng `fetch keepalive` |
| Tab hiện lại | Gửi ngay một nhịp thường (làm mới token trước khi lần sau phải dựa vào keepalive), chạy lại hẹn giờ |
| 409 `closed` | Mở phiên mới, bỏ phần dư |
| 409 `seq_gap`, `conflict` | `seq = beat_count + 1`, `restore` |
| Gỡ (đổi bản, đổi tab, rời trang trong ứng dụng) | `cancelled = true`; có phiên thì `takeDelta()`, gửi `end` bằng `fetch keepalive` |
| `pagehide` | Như gỡ |
| `pageshow` có `persisted` (quay lại từ bfcache) | Coi như gắn lại: phiên cũ đã đóng lúc `pagehide` hoặc sẽ bị máy chủ đóng; mở phiên mới |
| 401 ở keepalive | Bỏ im lặng; đo thiếu tối đa khoảng 30 giây, không bao giờ thừa (plan mục 6) |

Không bao giờ hiện toast hay chặn người dùng khi đo hỏng. Không `sendBeacon` (plan quyết 2). StrictMode gắn, gỡ, gắn hai lần ở dev: phiên đầu
được đóng ngay, phiên sau mở trong 10 giây nên không bị đếm phiên rỗng.

## 4. API và khóa truy vấn

`api/formula-view-session-api.ts`: `open(bomId)`, `beat(sid, body)`, `beatKeepalive(sid, body)`, `endKeepalive(sid, body)` (dựng `fetch` như
`telemetry-queue.ts`, đường tuyệt đối theo `env.apiUrl`), `stats(bomId, days)`. `shared/constants/query-keys.ts` thêm
`production.formulaViewStats(bomId, days)`.

## 5. Màn

**Dòng thông báo** `components/formula-view-notice.tsx`: một dòng `text-xs text-muted-foreground` ngay trên bảng dòng của `Body`, kèm biểu tượng
đồng hồ (`lucide-react`): *Hệ thống ghi lại bạn mở bản này lúc nào và trong bao lâu.* Chỉ hiện khi cờ bật và bản có công thức.

**Khối *Ai đã xem bản này*** `components/bom-view-stats-panel.tsx`: chỉ hiện khi `can('bom','approve')`, giữa khối bung và lịch sử, thu gọn mặc
định (mở ra mới gọi API; 403 / 404 do ngoài phạm vi duyệt thì hiện *Bạn không có quyền xem số liệu của bản này*). Ô chọn kỳ 30 / 90 / 365 ngày
(mặc định 90). `DataTable`, xếp ở trình duyệt (nạp đủ):

| Cột | Giá trị |
|---|---|
| Người xem | `user_name` |
| Số phiên | `sessions` |
| Khoảng phiên (máy chủ thấy) | `span_seconds` dạng *1 giờ 05 phút*; mặc định xếp theo cột này |
| Hiện trên màn (trình duyệt khai) | `visible_seconds`; lớn hơn *khoảng phiên* nghĩa là nhiều tab cùng hiện |
| Chủ động (trình duyệt khai) | `active_seconds` |
| Phiên dài nhất | `longest_active_seconds` |
| Lần xem cuối | `last_viewed_at` |
| Không đo được | `silent_sessions + unmeasured_views`; rê chuột: *lượt mở bản không có số đo: phiên rỗng (đóng ngay hoặc không gửi số đo), hoặc mở qua in, xuất, bung, tra ngược, hoặc trình duyệt chặn đo. Là tín hiệu để hỏi lại, không phải kết luận* |

Dưới bảng một dòng nhỏ: *Số tham khảo, không phải bằng chứng. Số đo là cận trên của thời gian hoạt động máy chủ chấp nhận, không phải cận dưới
của thời gian đọc thật: 0 phút không có nghĩa là không đọc. Không đo được nhìn qua vai, chụp màn hình, chép tay.* Hàm định dạng thời lượng ở
`utils/format-view-duration.ts` (chưa có hàm chung giờ phút ở `shared/utils`; có thì dùng).

**Dòng lịch sử**: trong `product-history-timeline.tsx`, dòng `action === 'formula_view'` có `view_sessions` thì thêm sau nhãn: *trình duyệt khai:
hiện 12 phút, chủ động 8 phút, 2 phiên*; không có khóa thì như cũ. `types/product-history.ts` thêm ba khóa tùy chọn.

## 6. Mẫu câu thông báo cho nhân viên (Nhân sự, pháp chế rà trước khi gửi; câu chờ chốt 2, 3, 4, 7)

> Từ ngày …/…/…, khi bạn mở công thức của một bản định mức trên ERP, hệ thống ghi lại: **bản nào, lúc bạn mở, thời gian bản đó hiện trên màn hình
> và thời gian bạn đang thao tác**, kèm **phiên đăng nhập** của bạn (qua đó biết thiết bị, trình duyệt và địa chỉ IP đã ghi khi bạn đăng nhập).
> Hệ thống **không** ghi bạn xem dòng nào, không chụp màn hình, không ghi nội dung bạn gõ.
>
> **Mục đích:** bảo vệ bí mật công thức của công ty. Số liệu **không** dùng để đánh giá năng suất làm việc.
>
> **Ai xem được:** quản trị hệ thống và người có quyền duyệt định mức (người duyệt cũng được ghi như mọi người). Số liệu là **số tham khảo, không
> phải bằng chứng**, chỉ để người duyệt hỏi lại khi cần, không dùng một mình để kết luận hay xử lý ai.
>
> **Thời gian lưu:** 500 ngày, sau đó tự xóa.
>
> **Quyền của bạn:** muốn xem số liệu về mình, liên hệ phòng Nhân sự.

## 7. Tệp

| Làm | Tệp (dưới `frontend-v2/src/`) |
|---|---|
| Tạo | `modules/production/utils/formula-view-meter.ts`, `modules/production/utils/format-view-duration.ts`, `modules/production/hooks/use-formula-view-timing.ts`, `modules/production/api/formula-view-session-api.ts`, `modules/production/components/formula-view-notice.tsx`, `modules/production/components/bom-view-stats-panel.tsx`, `modules/production/types/formula-view-session.ts` |
| Sửa | `modules/production/components/bom-detail-panel.tsx`, `modules/production/components/product-history-timeline.tsx`, `modules/production/types/product-history.ts`, `core/auth/auth-types.ts`, `shared/constants/query-keys.ts` |
| Không sửa | `core/telemetry/*` (chỉ đọc làm khuôn), `product-bom-tab.tsx`, tệp `*-supplier-code-*` đang sửa dở trên cây |

## 8. Việc cần làm

- [ ] Bộ đo thuần, hàm định dạng thời lượng
- [ ] API, kiểu, khóa truy vấn, cờ `formula_view_timing`
- [ ] Hook (cờ `cancelled`, bfcache, mã 409, `accepted`), gắn vào `Body`
- [ ] Dòng thông báo, khối số liệu (có cột khoảng phiên), thời lượng trên dòng lịch sử
- [ ] `npm run typecheck`, `npm run lint` 0 lỗi; `npx vitest run src/modules/production`

## 9. Xong khi

Mở tab Định mức với bản có công thức: một phiên mở, nhịp mỗi 30 giây khi tab hiện, không nhịp khi tab ẩn, đóng khi đổi bản, đổi tab, đóng trình duyệt
(tab Network); lướt nhanh năm bản không để lại phiên mở treo; người có `bom.approve` đúng phạm vi thấy khối số liệu và thời lượng trên dòng xem;
người chỉ `bom.read` thấy dòng thông báo, không thấy khối và thời lượng; tắt công tắc thì không gọi đường phiên nào, không hiện thông báo; ba cổng kiểm xanh.

## 10. Rủi ro riêng phase

| Rủi ro | Giảm thiểu |
|---|---|
| `pointermove` dội nhiều | Trình nghe chỉ gán một số, không hẹn giờ, không `setState` |
| Tổng thân `fetch keepalive` vượt 64 KB khi cùng lúc với lô của hàng đợi hồ sơ cách làm việc | Thân đóng phiên vài chục byte; gửi trước hàng đợi |
| Vòng đời bất đồng bộ (mở chưa về đã gỡ, tải lại `bom`) | Cờ `cancelled`; phụ thuộc theo `bom.id`; ca vitest riêng ở phase 03 |
