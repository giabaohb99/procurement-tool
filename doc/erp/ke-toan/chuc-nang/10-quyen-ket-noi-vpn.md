# QUYỀN KẾT NỐI VPN — TÀI LIỆU CHỨC NĂNG

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 10/12/2026 |
| Người phụ trách | Anh Được |
| Trạng thái | Nháp |
| CR liên quan | duoc-CR-805 (phân hệ VPN), duoc-CR-806 (giao diện điện thoại) |
| Giao diện | `frontend-v2/src/modules/accounting/` (đường `/accounting/*`) |
| Bài Help Center | thẻ **Hướng dẫn sử dụng Kế toán – Quyền kết nối VPN**, `backend/scripts/seed_help_ke_toan_vpn.py` (8 bài) |
| Cẩm nang trợ lý AI | skill `ke-toan-vpn`, `backend/app/modules/ai_skill/seed_handbook/85-ke-toan-vpn.md` |
| Hợp đồng kỹ thuật | [tai-lieu-ky-thuat/api.md](../tai-lieu-ky-thuat/api.md) |
| Nguồn | `backend/app/modules/vpn/`, `backend/app/modules/vpn_app/`, `backend/app/modules/setting/service.py` (nhóm `webvpn`) |

Tài liệu này đi song song với bài hướng dẫn sử dụng trên Trung tâm trợ giúp: mỗi mục dưới đây ứng với một bài.
**Nội dung ở đây và ở seed phải khớp nhau** (cả với cẩm nang trợ lý). Nhãn nút / tiêu đề lấy đúng chữ trên màn.
Danh sách chức năng có mã ở [01-yeu-cau-chuc-nang.md](01-yeu-cau-chuc-nang.md) (CN-KT-01..06).

## 1. Tổng quan và ai thấy gì

Bài HDSD: *Tổng quan phân hệ Kế toán và quyền kết nối VPN*.

Menu **Kế toán**: **Tổng quan** + nhóm **Phân quyền kết nối** (khai ở `config/vpn-sections.ts`).

| Màn | Đường | Khóa quyền gác (`read`) |
|---|---|---|
| Tổng quan | `/accounting` | một khóa `vpn_*` bất kỳ; mỗi khối theo khóa của nó |
| Quyền kết nối | `/accounting/vpn-access`, chi tiết `/accounting/vpn-access/:remoteUserId` | `vpn_access` |
| Máy chủ kế toán | `/accounting/vpn-servers`, chi tiết `/accounting/vpn-servers/:serverId` | `vpn_server` |
| Thiết bị | `/accounting/vpn-devices` | `vpn_device` |
| Phiên kết nối | `/accounting/vpn-sessions` | `vpn_session` |

| Khóa | Thao tác thêm |
|---|---|
| `vpn_access` | `write` gạt công tắc, cấp / thu hàng loạt · `create` Cấp tài khoản VPN · `approve` cấp ngoài phạm vi máy chủ |
| `vpn_server` | `create` Thêm máy chủ · `write` sửa thông tin, phạm vi, tên miền, Ngừng / Mở lại · `delete` Xóa |
| `vpn_device` | `write` Đổi tên · `delete` Xóa thiết bị |
| `vpn_session` | `write` Ngắt / Ngắt tất cả, Chặn / Bỏ chặn IP |

- Không vai trò chuẩn nào có sẵn các khóa `vpn_*` (`seed.py` loại khỏi Quản lý thu mua); quản trị gán tay.
- Phạm vi dữ liệu lọc theo nhân sự ERP ứng với người dùng webvpn (`scoping.py`). Người mọi quyền đọc `vpn_*` chỉ ở
  phạm vi `own` và không có `vpn_server.read` → Tổng quan chế độ `personal` (§2).
- **Bản gương webvpn:** webvpn là bên chính, xung đột webvpn thắng. Ô **Đồng bộ hai chiều với webvpn**
  (`sync_webvpn_two_way`, Quản trị ▸ Cấu hình hệ thống ▸ tab **Webvpn (VPN kế toán)**): bật thì thao tác ERP gửi lệnh
  sang webvpn; tắt (một chiều) thì mọi nút thao tác mờ kèm câu *Đang đồng bộ một chiều (webvpn → ERP)*
  (`useVpnActionGate`), API ghi trả 409 `vpn_one_way`.
- Điện thoại (< 768px, duoc-CR-806): các bảng đổi sang thẻ (`*-card.tsx`), ô lọc xếp lưới hai cột.

## 2. Nhân viên: cài app và xem kết nối của mình

Bài HDSD: *Nhân viên: cài ứng dụng VPN kế toán và xem kết nối của tôi*.

- Ứng dụng **Dego Ketoan** (Windows). Thẻ **Tải ứng dụng Dego Ketoan**, nút **Tải xuống cho Windows** (bản ô nhỏ ở
  Tổng quan quản trị: **Tải cho Windows**). Link = `webvpn_app_download_url`, trống thì `sync_webvpn_api_base` +
  `/app-install/download`; cả hai trống → câu *Chưa cấu hình link tải. Báo quản trị hệ thống để được gửi bộ cài.*
- Đăng nhập app bằng **mã NV hoặc email** (`vpn_app/guard.find_by_identifier`); mật khẩu ban đầu = mã NV, mail đặt
  mật khẩu gửi lúc cấp tài khoản; quên mật khẩu: OTP 6 số qua email, đặt lại xong đăng xuất mọi máy (api.md §8).
- **Tạm:** bước bấm trên app máy bàn (repo dego-ketoan) chưa đối chiếu ảnh màn; bài HDSD chỉ tả theo ý, không ghi
  nhãn nút của app. Có ảnh thì sửa bài và mục này.
- Tổng quan riêng (`vpn-personal-overview.tsx`): thẻ hồ sơ, **Máy chủ của tôi** (chỉ máy được phép, không có công tắc),
  **Hoạt động**, **Thiết bị**, **Địa chỉ IP**, thẻ tải app. Chưa khớp tài khoản webvpn → *Tài khoản của bạn chưa có
  quyền VPN kế toán.*

## 3. Cấp và thu quyền kết nối

Bài HDSD: *Cấp và thu quyền kết nối VPN cho nhân sự*.

- Ma trận: Mã NV · Họ tên · Công ty · Phòng ban · một cột công tắc mỗi máy chủ. Lọc: *Tìm kiếm theo mã NV, họ
  tên...*, **Tất cả Công ty**, **Tất cả Phòng ban**, **Tất cả Quyền VPN** (*Có quyền &lt;máy chủ&gt;*). Phân trang tại
  máy chủ (`GET /api/vpn/access/matrix`).
- Gạt công tắc → `PUT /api/vpn/access`, gửi ngay sang webvpn. Kết quả: *Đã bật / Đã tắt quyền … cho …*; *Đã lưu,
  chưa gửi được sang webvpn — hệ thống sẽ gửi lại* (chấm vàng *Chờ gửi sang webvpn*); *Webvpn từ chối: …* (chấm đỏ
  *Webvpn đã từ chối lần đổi gần nhất*).
- Ngoài phạm vi máy chủ (`out_of_scope_grant`): người có `vpn_access.approve` được hỏi hộp **Cấp quyền ngoài phạm vi**
  → **Vẫn cấp quyền** (gửi lại kèm `allow_out_of_scope`).
- Hàng loạt (`vpn-access-bulk-bar.tsx`, `PUT /api/vpn/access/bulk`): tick người (giữ qua trang) → thanh nổi *nhân sự
  đã chọn* · **Bỏ chọn** · ô **Máy chủ** (mặc định chọn hết) · **Thu quyền** / **Cấp quyền**. Trần 200 người, 500 ô.
  Câu báo đếm đã cấp / vốn đã có / ngoài phạm vi được sửa / webvpn từ chối / chưa gửi được, kể tên tối đa 3 ô lỗi.
- Thu quyền ngắt phiên đang mở tới máy đó.
- Chi tiết nhân sự: thẻ danh tính (Mã NV, Email, Công ty, Phòng ban; ô số Máy chủ có quyền / tổng, Thiết bị, IP), cột
  phải **Quyền truy cập máy chủ** · **Thiết bị đã đăng nhập** · **Địa chỉ IP**, bên trái **Hoạt động**. Nút **Về Quyền
  kết nối**.
- Điện thoại: thẻ mỗi người, hiện 4 máy chủ, còn lại **+N máy chủ khác** / **Thu gọn**; sang chi tiết bằng tên người.

## 4. Cấp tài khoản VPN

Bài HDSD: *Cấp tài khoản VPN cho nhân sự*.

- Nút **Cấp tài khoản VPN** (màn Quyền kết nối, `vpn_access.create`) → hộp chọn **Nhân sự** (từ
  `GET /api/vpn/accounts/candidates`, phạm vi xem nhân sự của người bấm) → **Cấp tài khoản** (`POST /api/vpn/accounts`,
  lệnh `user.create` sang webvpn).
- Webvpn tạo người dùng vai trò Nhân viên, tự cấp quyền máy chủ theo phạm vi công ty / phòng ban, gửi mail đặt mật khẩu
  (mật khẩu ban đầu = mã NV). Báo *Đã cấp tài khoản VPN cho …* + *Mail đặt mật khẩu đã gửi tới …*.
- Lý do chưa cấp được (`account_service.get_blocker`): *Đã có tài khoản VPN* · *Hồ sơ chưa có email* · *Công ty của
  nhân sự chưa có bên webvpn* · *Phòng ban của nhân sự chưa có bên webvpn*. Hộp ghi *Chưa cấp được: …*, nút mờ.

## 5. Quản lý máy chủ kế toán

Bài HDSD: *Quản lý máy chủ kế toán: thêm, sửa, phạm vi và tên miền*.

- Danh sách: **Tên máy chủ** · **Địa chỉ** · **Trạng thái** (*Đang dùng* / *Ngừng*) · **Thiết bị** (*Đã liên kết* /
  *Chưa gắn*) · **Phạm vi truy cập** · **Người có quyền**. Lọc tại trình duyệt: *Tìm tên, địa chỉ, tên miền…*, **Tất
  cả trạng thái**, **Tất cả thiết bị** (*Đã liên kết thiết bị* / *Chưa gắn thiết bị*), **Tất cả phạm vi**.
- **Thêm máy chủ** (hộp): Tên máy chủ, Địa chỉ (bắt buộc), Cổng (mặc định 1433, 1..65535), Mô tả (≤ 255), Công ty
  (≥ 1), Phòng ban (trống = cả công ty). Webvpn tạo nhóm / chính sách NetBird và tự cấp quyền cho người thuộc phạm vi.
- Trang chi tiết: thẻ danh tính (Tên miền chính, Địa chỉ, Thiết bị, Phạm vi truy cập; ô số Có quyền · Đang kết nối ·
  Tên miền); tab **Thông tin** (tab nằm trên URL `?tab=people` cho tab kia):
  - thẻ **Thông tin** sửa tại chỗ: Tên máy chủ, **Thiết bị** (chọn peer NetBird, tự điền **Địa chỉ (IP/hostname)**),
    **Cổng SQL**, **Ghi chú** (≤ 255); **Lưu thay đổi** / **Hoàn tác**; chỉ gửi trường đã đổi;
  - thẻ **Tên miền (mật danh)**: nhập nhãn (a-z 0-9 gạch ngang, ≤ 63, không nhập tên miền đầy đủ) → **Gán**;
    **Đặt hiển thị**; gỡ (thùng rác, hộp *Gỡ tên miền …?*). Nhãn *Hiển thị*, *Tự động*;
  - thẻ **Phạm vi truy cập**: tab **Công ty** / **Phòng ban**, mỗi tab **Lưu** riêng. Thêm phạm vi → webvpn tự cấp;
    gỡ công ty chỉ đổi phạm vi, quyền đã cấp vẫn còn. Trống cả hai = *Chưa phân loại*, cấp tay.
- Tab **Người có quyền (n)** (`vpn-server-people-tab.tsx`): lọc mã / tên, Công ty, Phòng ban, **Tất cả Phiên**
  (*Đang kết nối* / *Không kết nối*, chỉ khi có `vpn_session.read`); cột **Phiên** + nút **Ngắt**; cột **Quyền** công
  tắc; thanh hàng loạt chỉ **Thu quyền**.
- Menu ba chấm: **Ngừng** (thu mọi quyền, ngắt phiên), **Mở lại** (không tự cấp lại quyền), **Xóa** (webvpn dọn
  NetBird, quyền, phiên, tên miền; không hoàn tác).
- Cảnh báo **Mất thiết bị**: `netbird_peer_id` trỏ tới peer không còn trong danh sách thiết bị.

## 6. Thiết bị

Bài HDSD: *Quản lý thiết bị VPN: đổi tên và xóa thiết bị*.

- Cột: Tên · Loại (*Thiết bị* / *Máy chủ*) · Người dùng · IP · Trạng thái (*Online* / *Offline*) · OS · Version · Last
  seen. Lọc: *Tìm tên, tên máy, IP...*, **Loại máy**, **Trạng thái**, **Hệ điều hành**, **Phiên bản app**.
- Dữ liệu là ảnh chụp `tab_vpn_peer` (`GET /api/vpn/peers`), chụp lại mỗi lần nạp nếu gọi được webvpn và mỗi 5 phút.
  Webvpn tắt → dòng vàng *Không gọi được webvpn nên đang hiện bản chụp lúc …*, menu ba chấm khóa; chưa có bản chụp →
  *Không đọc được thiết bị từ webvpn và chưa có bản chụp nào…*.
- Phạm vi `own` → 403, màn ghi *Danh sách thiết bị dành cho người quản lý. Thiết bị của bạn xem ở trang Tổng quan.*
- Menu ba chấm: **Đổi tên** (hộp *Đổi tên thiết bị*, **Lưu**) · **Xóa thiết bị** (hộp *Xóa thiết bị khỏi NetBird?*;
  máy phải ghi danh lại).

## 7. Giám sát phiên, ngắt kết nối, chặn IP

Bài HDSD: *Giám sát phiên kết nối VPN, ngắt kết nối và chặn IP*.

- Dải số Tổng quan: **Máy chủ đang chạy**, **Nhân sự có quyền**, **Đang kết nối**, **Đăng nhập hôm nay**, **Thiết
  bị**, ô tải app. Tự làm mới 15 giây (`useVpnOverview`).
- Khối **Giám sát truy cập** (cần `vpn_session.read`): mỗi người online một dòng (Mã NV · Họ tên · Thiết bị · IP ·
  Máy chủ đang nối · Online), bấm mở dòng con từng máy chủ. Nút **Ngắt** (một phiên), **Ngắt tất cả**, **Chặn** (IP —
  chặn mọi người dùng từ IP đó), nhãn *Đã chặn*; đầu khối **IP bị chặn (n)** (hộp: Địa chỉ IP, Lý do, **Chặn IP**,
  **Bỏ chặn**) và **Làm mới**. Danh sách có trần; dư thì *và N người khác — xem ở Phiên kết nối*.
- **Hoạt động** (Tổng quan, 10 dòng / trang) = màn **Phiên kết nối** (50 dòng / trang), `GET /api/vpn/activity`. Lọc
  **Nhân sự**, **Máy chủ** (bỏ dòng app), **Từ ngày**, **Đến ngày**, **Xóa lọc**; khoảng ngược → *Từ ngày phải trước
  hoặc bằng Đến ngày.*
- Động từ dòng (`utils/vpn-activity.ts`): *Đang kết nối* (xanh) · *Đã ngắt kết nối* (xám, tự ngắt hoặc mất tín hiệu)
  · *Bị buộc ngắt* (đỏ, `KILLED`: bấm Ngắt hoặc mất quyền) · *Đăng nhập ứng dụng* · *Đăng xuất ứng dụng* · *Thoát ứng
  dụng* · *Đăng xuất do mất kết nối* (đỏ).
- App bị chặn IP nhận 403 `ip_blocked` *IP của bạn đã bị chặn*.

## 8. Lỗi thường gặp

Bài HDSD: *Lỗi thường gặp khi dùng quyền kết nối VPN* — bảng Hiện tượng · Nghĩa là · Làm gì.

| Hiện tượng | Nguồn |
|---|---|
| Nút mờ, *Đang đồng bộ một chiều (webvpn → ERP)* | `sync_webvpn_two_way` tắt; API 409 `vpn_one_way` |
| *Chưa gửi được sang webvpn, thử lại sau: …* | 502 `vpn_unavailable` (`admin_controller.py`) — lệnh chưa chạy |
| *Webvpn từ chối: …*, chấm đỏ | 422 `vpn_rejected` / `push.status = rejected` |
| Chấm vàng, *Đã lưu, chưa gửi được sang webvpn…* | `push.status = failed`, vòng định kỳ gửi lại |
| Bản chụp thiết bị, menu khóa | `GET /api/vpn/peers` trả `live = false` |
| **Mất thiết bị** | peer của máy chủ không còn trong NetBird |
| Mở lại máy chủ vẫn không vào | Ngừng đã thu quyền, Mở lại không cấp lại |
| *Không tìm thấy nhân sự này, hoặc người này nằm ngoài phạm vi bạn được xem.* | `get_scoped` 404 |
| *Tài khoản của bạn chưa có quyền VPN kế toán.* | `mode = personal`, `me = null` |
| *Chưa có nhân sự nào đồng bộ từ webvpn.* | bản gương rỗng, cầu dao `sync_webvpn_enabled` |
| *Chưa cấp được: …* | `account_service.get_blocker` |
| *IP của bạn đã bị chặn* (app) | `vpn_app/guard.ensure_ip_allowed` |

## 9. Phạm vi chưa làm / còn tạm

- Bước trên ứng dụng máy bàn Dego Ketoan: chờ ảnh màn thật để chốt nhãn nút (bài *Nhân viên…*, cẩm nang mục *Điều
  CẤM nói*).
- Trợ lý AI không có công cụ đọc / ghi dữ liệu VPN; cẩm nang chỉ dạy quy trình và chỉ đường tới màn.
