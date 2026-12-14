---
title: "Đo thời lượng xem công thức định mức"
description: "Ghi người nào xem công thức của bản định mức nào trong bao lâu (thời gian chủ động), hiện cho người duyệt định mức"
status: pending
priority: P2
effort: 8.5d
branch: feature-product
tags: [san-xuat, dinh-muc, bao-mat, nhat-ky]
created: 2026-12-14
---

# Đo thời lượng xem công thức định mức

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) C1 đến C3, N1 đến N7 | duoc-CR-818-san-pham-thoi-luong-xem-cong-thuc |

Trạng thái kế hoạch: **chưa làm, chờ duyệt** (nhánh `feature-product`; số CR đã giữ chỗ ở `change-log.md`, commit `8b6632806`). Chi tiết:
[backend](phase-01-backend.md), [giao diện](phase-02-giao-dien.md), [kiểm thử](phase-03-kiem-thu.md). Nền: [P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/plan.md)
quyết 6 (`formula_view`), [giao diện P4 đến P6](../261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md) (tab Định mức),
[hồ sơ cách làm việc](../../../../tai-lieu-ky-thuat/tracking-nguoi-dung-ho-so-ca-nhan.md) (hạ tầng đo giao diện có sẵn).

## 1. Mục đích

Anh Được (14/12/2026): *thêm cho anh cái đó nữa là okee á, xem bao lâu để đánh giá họ có ý đồ gì ko á*. Hôm nay P6 chỉ ghi **ai, lúc nào, bản
nào** (`formula_view`, chống lặp 10 phút mỗi người mỗi bản, ở sáu đường đọc); không biết **xem bao lâu**. Công thức là bí mật kinh doanh; người
duyệt định mức cần thấy ai để bản mở lâu bất thường, ai mở mà hệ thống không đo được, **để hỏi lại**. Số liệu là **số tham khảo, không phải bằng
chứng**: không dùng một mình làm căn cứ xử lý ai (mục 6).

## 2. Phạm vi

| Làm | Không làm |
|---|---|
| Bảng mới `tab_formula_view_session`, migration chạy lại được | Cột thêm vào `tab_audit_log` (quyết 4) |
| Ba đường ghi phiên (mở, nhịp, đóng) và một đường đọc số liệu theo bản | Báo cáo theo người xuyên mọi bản ở phân hệ Báo cáo (câu chờ chốt 5) |
| Gắn thời lượng vào dòng `formula_view` ở lịch sử của bản (chỉ người duyệt, đúng phạm vi duyệt) | Tự cảnh báo khi vượt ngưỡng (câu chờ chốt 8) |
| Hook đo ở khối chi tiết bản (tab Định mức), dòng thông báo cho người xem, khối *Ai đã xem bản này* | Đo ở màn khác: bung tra ngược, thẻ, in, xuất, màn P9 (câu chờ chốt 9) |
| Công tắc `formula_view_timing_enabled`, cờ ở `/api/auth/me`, việc đêm đóng phiên treo và dọn quá hạn | Ghi nội dung đã xem (dòng nào, cuộn tới đâu); chặn nạp dòng công thức khi chưa có phiên (câu chờ chốt 11) |

## 3. Luồng dữ liệu

```
Mở bản (GET /api/boms/{id}, ghi formula_view như P6)
  -> có dòng vai 9, 10 và cờ formula_view_timing -> POST /api/formula-view-sessions {bom_id}
       máy chủ: bom.read + get_scoped, kiểm có công thức, gọi log_formula_views (chống lặp), tạo phiên, gắn view_audit_id
  -> mỗi 30 giây khi tab hiện: POST /{sid}/beat {seq, active_ms, visible_ms}
       máy chủ: đúng chủ, phiên còn mở, seq = beat_count + 1, cách nhịp trước >= 5 giây,
                tổng dồn không vượt (giờ máy chủ - lúc mở) + 2 giây
  -> tab ẩn: nhịp keepalive · đổi bản / rời tab / pagehide: POST /{sid}/end (fetch keepalive kèm Bearer)
  -> im quá 10 phút: máy chủ coi là đóng (409 ở nhịp sau, việc đêm đóng hẳn)
Người duyệt: GET /api/formula-view-stats?bom_id= (bảng tổng hợp) · GET /api/product-history?object=bom (thời lượng trên dòng xem)
```

## 4. Điều tự quyết

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | **Ba con số**, không một: *chủ động* (tab hiện, cửa sổ có tiêu điểm, có thao tác chuột, phím, cuộn, chạm trong 120 giây gần nhất), *hiện trên màn* (tab hiện, kể cả cửa sổ không có tiêu điểm), *khoảng phiên* `span_seconds` (máy chủ tự thấy, từ lúc mở tới nhịp cuối). Số thứ hai bắt ca mở công thức ở màn phụ rồi gõ sang Excel ở màn chính; số thứ ba là số duy nhất không do trình duyệt khai, **luôn hiện** ở giao diện | Chỉ một số: bỏ `visible_ms` ở schema, bảng, khối giao diện. Đổi 120 giây: hằng `IDLE_SECONDS` ở máy chủ (trả về lúc mở phiên) |
| 2 | Giao thức **mở, nhịp 30 giây, đóng**; đóng bằng `fetch(..., {keepalive: true})` kèm `Authorization: Bearer`, **không** `sendBeacon` (không mang được header). Nhịp chỉ chạy khi tab hiện; chuyển sang ẩn thì gửi ngay một nhịp keepalive; hiện lại thì nhịp thường đi qua `apiPost` (làm mới token) | Dùng `sendBeacon`: phải có đường nhận token trong thân; nhịp 60 giây: hằng `BEAT_SECONDS` |
| 3 | **Chống gian**: trình duyệt không gửi mốc giờ, chỉ gửi khoảng ms đo bằng `performance.now()`; mốc lấy **đồng hồ cơ sở dữ liệu**. Kẹp theo **tổng dồn từ lúc mở**: `cho_phép = (now - started_at) + 2 giây - visible_ms đã có`, cộng `min(gửi, max(0, cho_phép))`; `active <= visible` mỗi nhịp. Nhịp ghi bằng **một** câu `UPDATE ... WHERE beat_count = :seq - 1 AND last_beat_at <= :now - 5 giây` (chống gửi lại, chống chen nhau, chống dồn nhịp; không cần giới hạn tần suất để giữ đúng số). Chỉ chủ phiên gửi được (404 nếu không). Phiên quá 4 giờ thì đóng `CAP` | Kẹp theo từng nhịp (bản 0.1): sai, lãi tới 1,67 lần (rà cổng 2 C1). Bỏ `seq`: phải khóa dòng và chịu cộng đôi |
| 4 | **Bảng mới** `tab_formula_view_session` (bảng máy ghi), **không** thêm cột vào `tab_audit_log`: nhật ký chỉ thêm, phân vùng `RANGE(YEAR(created_at))` khóa chính `(id, created_at)`, hàng triệu dòng; sửa dòng nhật ký mỗi 30 giây phá nguyên tắc nhật ký không sửa; dòng `formula_view` bị chống lặp 10 phút nên một dòng có thể gánh nhiều phiên | Dồn vào nhật ký: `ALTER` bảng phân vùng, mất chống lặp hoặc mất tổng |
| 5 | **Gắn với `formula_view`**: mở phiên gọi lại `log_formula_views(..., "phiên xem")` (chống lặp sẵn), rồi lấy id dòng `formula_view` mới nhất của (người, bản) trong 10 phút ghi vào `view_audit_id` (không khóa ngoài: MySQL cấm khóa ngoài trỏ vào bảng phân vùng; dòng nhật ký bị dọn thì cột treo, vô hại vì lịch sử chỉ tra `IN (id của trang)`). Tổng của một dòng xem = tổng các phiên trỏ tới nó. Lợi phụ: lần mở lại từ bộ đệm TanStack (không gọi GET) nay cũng để dấu | Không gắn: lịch sử chỉ có bảng tổng hợp |
| 6 | **Ai xem số liệu**: `bom.read` **và** `bom.approve`, phạm vi theo **hành động `approve`** (`get_scoped(..., "approve")`) ở cả đường số liệu lẫn ba khóa `view_*` trên lịch sử: người `approve` hẹp, `read` rộng không xem được số của bản ngoài phạm vi duyệt. Không thêm khóa quyền, không `ReportKey`. Người thiếu: đường số liệu 403 / 404, dòng lịch sử **không có** ba khóa. Người duyệt cũng bị đo như mọi người và thấy cả số của mình | Mở cho mọi `bom.read`: bỏ kiểm `approve` hai chỗ; gán riêng từng người: `ReportKey` + `require_report` + mục catalog (luật duoc-CR-562) |
| 7 | **Hiện ở hai chỗ**: (a) dòng *Xem công thức* trong lịch sử thêm *trình duyệt khai: hiện 12 phút, chủ động 8 phút, 2 phiên*; (b) khối *Ai đã xem bản này*: người, số phiên, khoảng phiên (máy chủ thấy), hiện trên màn, chủ động, phiên dài nhất, lần cuối, không đo được; mặc định 90 ngày, tối đa 450 | Thêm cột, đổi kỳ: `formula_view_session/stats_service.py` |
| 8 | **Minh bạch**: dòng chữ nhỏ ở khối chi tiết bản *Hệ thống ghi lại bạn mở bản này lúc nào và trong bao lâu.*, chỉ hiện khi công tắc bật; mặc định **bật** (câu chờ chốt 2) | Tắt dòng: một điều kiện ở `bom-detail-panel.tsx` |
| 9 | **Công tắc riêng** `formula_view_timing_enabled` (mặc định BẬT), **không** dùng chung `usage_tracking_enabled`: mục đích khác (bảo vệ bí mật công thức, không phải đánh giá cách làm việc hay năng suất), người xem khác. Tắt: mở trả `session_id = null`, nhịp, đóng nhận rồi bỏ; giao diện không đo, không hiện thông báo | Dùng chung: bỏ khóa mới, đọc `usage_tracking_enabled` |
| 10 | **Không tái dùng `tab_ui_event`** (cố ý không chứa id thật, giữ 90 ngày, mục đích khác). **Tái dùng** cách làm: keepalive kèm Bearer, cờ ở `/api/auth/me`, `purge_in_batches`, bộ đếm tần suất Redis theo tài khoản `core/rate_limit.py` | Gộp: thêm cột `bom_id` vào `tab_ui_event`, đổi hạn giữ, đổi người xem |
| 11 | **Đường riêng** `/api/formula-view-sessions` (mở, nhịp, đóng) và `/api/formula-view-stats` (đọc), module mới `formula_view_session/`, không nằm dưới `/api/boms` (bài đếm 15 đường P4 giữ nguyên, tránh bẫy `/{id}`). Ba đường ghi vào `SKIP_PATH_PREFIXES`; đường đọc số liệu **vẫn ghi** `tab_request_log` (dấu vết ai xem số liệu) | Nằm dưới `/api/boms`: sửa bài đếm P4, khai trước `/{bom_id}` |
| 12 | Chỉ đo khi bản có dòng vai 9, 10 (`FORMULA_ROLES` của `formula_view_log`) | Đo mọi bản: bỏ một truy vấn kiểm |
| 13 | **Giữ 500 ngày** (lâu hơn hạn 16 tháng của `tab_audit_log` để phiên không mất trước dòng xem nó trỏ tới); kỳ số liệu tối đa **450 ngày** nên mép hạn không làm *không đo được* sai. Bảng phiên **không** gói lên R2 như bốn bảng nhật ký; nằm trong sao lưu đêm; xóa sau 500 ngày là mất hẳn. Việc đêm `formula_view.close_and_purge` 04:25 | Gói R2: thêm vào `ARCHIVE_TABLES` của `audit/tasks.py`, loại khỏi sao lưu đêm theo QĐ-C, dọn theo gói |
| 14 | **Giới hạn tần suất**: **không** dùng `@limiter.limit` của slowapi (bộ nhớ trong tiến trình, prod chạy `--workers 2` nên mỗi worker đếm riêng). Dùng trần chung theo tài khoản ở Redis của `core/rate_limit.py` (300 lượt mỗi phút, mọi worker đếm chung, Redis hỏng thì cho qua) và thêm **một** dòng `HEAVY_RULES` cho đường **mở** (`POST /api/formula-view-sessions` khớp đúng, 20 lần mỗi phút). Nhịp và đóng **không** có trần riêng: đúng số đã do điều kiện `UPDATE` giữ; 429 ở `end` là mất số đo | Trần riêng cho nhịp: thêm nhóm ở `HEAVY_RULES` |
| 15 | **Phiên rỗng** (đóng với `visible_ms` dưới 3 giây, gồm mở rồi `end` 0/0, hết nhịp mà 0 nhịp) đếm vào *không đo được*, **trừ** khi cùng người mở phiên khác trong 10 giây sau khi phiên đó kết thúc (lướt qua bản, hoặc phiên mồ côi do gỡ giữa chừng đã được hook đóng ngay) | Không trừ lướt: người hay lướt bị đếm oan. Đổi 3 giây: hằng `EMPTY_SESSION_MS` |
| 16 | Không đếm vào hồ sơ cách làm việc (dòng `formula_view` đã bị loại ở `daily_sources.py`, P6 quyết 14) | |

## 5. Câu chờ chốt (mặc định áp dụng nếu anh Được không đổi)

Danh sách cuối cùng ở mục 10 (cuối tệp).

## 6. Giới hạn và cách đọc số

**Số đo là cận trên của thời gian hoạt động mà máy chủ chấp nhận, không phải cận dưới của thời gian đọc thật.** Máy chủ chỉ chặn để số khai không
vượt thời gian phiên còn sống; nó không chứng minh được người đó đã đọc ít nhất chừng ấy, và *0 phút* không có nghĩa là không đọc: dữ liệu công thức
đã nằm trong trình duyệt sau một lần mở bản. Vì vậy số liệu là **số tham khảo, không phải bằng chứng**, chỉ để người duyệt hỏi lại.

Không đo được: nhìn qua vai, chụp màn hình hay chụp bằng điện thoại, chép tay, phần mềm giả thao tác (*chủ động* bị thổi lên), trình duyệt hay tiện
ích chặn yêu cầu, tự gửi `end` 0 rồi đọc tiếp (hiện thành *không đo được*, phiên rỗng), hai cửa sổ cùng hiện (*hiện trên màn* có thể cộng trùng; so
với *khoảng phiên* để thấy chạy song song), đóng tab đột ngột, mất mạng quá 10 phút, token hết hạn lúc rời trang (đo **thiếu**, không bao giờ thừa;
mất tối đa khoảng 30 giây cuối). Xuất Excel, in đã có `tab_export_log` và dòng `print`; bung, tra ngược, thẻ chỉ có dòng `formula_view`.

## 7. Rủi ro

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Người dùng chặn đo hoặc tự gửi số 0 | Trung bình x Trung bình | Dòng `formula_view` vẫn ghi ở GET; phiên rỗng và dòng xem không phiên hiện ở *không đo được*; *khoảng phiên* do máy chủ thấy |
| Tự thổi số (dồn nhịp, gửi số lớn) | Thấp x Trung bình | Kẹp theo tổng dồn, khoảng cách 5 giây trong `UPDATE`; còn lại là giả chuột (mục 6) |
| Trình duyệt hãm hẹn giờ ở tab nền, xóa tab nền, bfcache | Cao x Thấp | Nhịp chỉ khi tab hiện; gửi ngay khi ẩn; `pageshow` có `persisted` thì coi như gắn lại |
| Phiên mồ côi khi lướt nhanh nhiều bản | Cao x Thấp | Hook đóng phiên ngay khi mở xong mà đã gỡ; quyết 15 không đếm lướt |
| Tải ghi: nhịp 30 giây x N người | Thấp x Thấp | 20 người cùng xem = 0,7 lượt mỗi giây, ba câu nhỏ; không ghi `tab_request_log` |
| Bảng phình | Thấp x Thấp | Khoảng 150 đến 220 nghìn dòng mỗi năm; dọn 500 ngày theo lô |
| SQLite xanh giả (`func.now()`, `UPDATE` chen nhau, `DATETIME` làm tròn giây) | Trung bình x Cao | Ca MySQL bắt buộc ở phase-03 (M) |
| Đỏ bài canh: BB-4, `test_bo_ma_hanh_dong_cr358`, docstring route P5, tệp 03 dòng A1, bộ mã | Trung bình x Thấp | Controller gọi `get_scoped`; tách tệp thì thêm miễn trừ có lý do; không thêm hàm ghi nhật ký; khai bảng vào tệp 01; đăng ký bộ mã |
| Lộ thời lượng ngoài phạm vi duyệt | Thấp x Trung bình | Quyết 6 (`approve` kèm phạm vi); ca C3 ở phase-03 |
| Hiểu số liệu như bằng chứng | Trung bình x Cao | Mục 6 hiện dưới khối số liệu; nhãn *trình duyệt khai*; tài liệu chức năng |

Lùi: tắt công tắc (dừng ngay, không deploy); hoặc revert commit + `alembic downgrade` (bỏ bảng; mất số đo, không mất dữ liệu nghiệp vụ; dòng
`formula_view` giữ nguyên).

## 8. Các bước và ước lượng

| # | Việc | Phase | Ước lượng |
|---|---|---|---|
| 1 | Anh Được duyệt kế hoạch, chốt câu chờ chốt | | 0,25 ngày |
| 2 | Bảng, migration (`alembic heads` ngay trước khi viết; hiện là `stock818`), bộ mã, công tắc, cờ `/api/auth/me`, bỏ ghi `tab_request_log`, dòng `HEAVY_RULES` | 01 | 1 ngày |
| 3 | Mở, nhịp, đóng (kẹp tổng dồn, `seq`, khoảng cách 5 giây, mã 409 riêng) | 01 | 1 ngày |
| 4 | Số liệu theo bản (phiên rỗng, trừ lướt, phạm vi `approve`), thời lượng trên lịch sử, việc đêm; `api.md`, tệp 01, tệp 02 | 01 | 1,25 ngày |
| 5 | Bộ đo thuần, hook (vòng đời bất đồng bộ, bfcache), API, dòng thông báo, khối số liệu, dòng lịch sử | 02 | 2,5 ngày |
| 6 | Bài kiểm backend (SQLite), kẻ phá, script MySQL hai luồng, vitest giờ giả | 03 | 2 ngày |
| 7 | Agent rà mã, sửa | | 0,5 ngày |

Tổng **8,5 ngày** lập trình, cộng **0,5 ngày** pháp chế và Nhân sự chốt lời văn thông báo (ngoài tay lập trình, chặn việc lên prod, không chặn
lập trình). Phase 02 làm song song phase 01 theo hợp đồng ở phase-01 mục 4; phase 03 sau cả hai. Không phase nào sửa trùng tệp.

## 9. Nợ

HDSD tab Định mức và nạp lại RAG (gộp với P9); báo cáo theo người (câu 5); đo ở màn P9; phương án triệt để chặn nạp dòng công thức khi chưa có
phiên (câu 11, đổi hợp đồng P4/P6); chủ thể dữ liệu tự xem số của mình (câu 3): **lời thông báo hứa *liên hệ Nhân sự xem số liệu về mình* mà chưa có đường API cho người thường**, Nhân sự cần quy trình xuất thật trước khi lên prod (rà mã 14/12/2026); mở bị 429 hiện ở *không đo được* (đã ghi ở `api.md`).

## 10. Câu chờ chốt cuối cùng

| # | Câu | Mặc định |
|---|---|---|
| 1 | Không thao tác bao lâu thì ngừng tính *chủ động* | 120 giây |
| 2 | Có báo cho người xem biết đang đo không | **Có**, dòng ở quyết 8 và văn bản Nhân sự gửi (phase-02 mục 6). Lý do: quy định bảo vệ dữ liệu cá nhân yêu cầu báo cho người bị xử lý dữ liệu; bí mật kinh doanh chỉ được bảo hộ khi chủ sở hữu có biện pháp bảo mật, và báo trước là một phần của biện pháp đó; báo trước còn răn đe. Pháp chế xác nhận căn cứ |
| 3 | Chính người bị đo có xem được số của mình không | **Không** trên màn; Nhân sự xuất theo yêu cầu (pháp chế xác nhận có đủ cho quyền của chủ thể dữ liệu không) |
| 4 | Giữ bao lâu | 500 ngày (khoảng 16 tháng rưỡi); thông báo ghi đúng con số này |
| 5 | Báo cáo theo người xuyên mọi bản | **Không** ở CR này; CR sau, `ReportKey` mới, ước 1,5 ngày |
| 6 | Công tắc mặc định | BẬT |
| 7 | Văn bản thông báo cho phòng Sản xuất, Lab, Giá vốn | Có, Nhân sự gửi trước khi lên prod |
| 8 | Tự cảnh báo khi vượt ngưỡng | **Không**; đo một tháng rồi mới đặt ngưỡng |
| 9 | Đo thêm ở màn nào | Chỉ khối chi tiết bản ở tab Định mức; màn P9 gắn cùng hook khi làm |
| 10 | Ghi *số đo là cận trên, không phải bằng chứng* trong thông báo cho người duyệt | **Có** (dòng dưới khối số liệu và tài liệu chức năng) |
| 11 | Chặn nạp dòng công thức khi chưa có phiên (phương án triệt để của C2) | **Không**, để không làm hỏng việc dùng thật (mất mạng, Redis hỏng, cờ tắt) |
| 12 | Ngưỡng phiên rỗng | 3 giây |
| 13 | Người duyệt có bị đo và thấy số của chính mình | **Có** bị đo; thấy số của mọi người trong phạm vi duyệt, kể cả mình |
