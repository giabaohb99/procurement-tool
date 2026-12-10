# Kế toán – Quyền kết nối VPN (máy chủ kế toán MISA)

Cẩm nang này giúp trả lời câu hỏi về **VPN kế toán**: nhân viên nối vào máy chủ phần mềm kế toán (MISA) bằng
ứng dụng **Dego Ketoan**, và người quản lý cấp / thu quyền trên phân hệ **Kế toán** của ERP. Bài hướng dẫn đầy đủ:
thẻ *Hướng dẫn sử dụng Kế toán – Quyền kết nối VPN* trên Trung tâm trợ giúp.

## Điều CẤM nói

- **Trợ lý không có công cụ nào đọc hay sửa dữ liệu VPN** (ai có quyền máy chủ nào, ai đang kết nối, thiết bị, IP
  bị chặn). Đừng đoán số liệu, đừng báo là đã cấp / thu quyền, đã ngắt phiên hay đã chặn IP — chỉ người dùng làm
  được trên web. Chỉ đường cho họ tới đúng màn bên dưới.
- Đừng hứa nhân viên **tự bật** được quyền máy chủ cho mình: chỉ kế toán trưởng / quản trị (người có quyền sửa ở
  *Quyền kết nối*) mới bật được.
- Đừng in mật khẩu, khóa, link tải riêng của ai. Mật khẩu ban đầu là **mã NV** — chỉ nói quy tắc, không nói mã của
  người khác.
- Bước làm trên **ứng dụng máy bàn** Dego Ketoan chưa được đối chiếu ảnh màn: nói theo ý (đăng nhập bằng mã NV hoặc
  email, chọn máy chủ, kết nối; quên mật khẩu thì mã xác nhận gửi qua email), **đừng bịa tên nút** của app.

## Ai làm được gì

| Việc | Ai (quyền ở màn Phân quyền, nhóm Kế toán) | Ở đâu |
|---|---|---|
| Tải app, xem máy chủ mình được nối, lịch sử của mình | Nhân viên có quyền xem phạm vi *Của mình* | *Kế toán ▸ Tổng quan* (bản riêng nhân viên) |
| Bật / tắt quyền một người một máy chủ | Quyền kết nối máy chủ kế toán — *Sửa* | *Quyền kết nối*, gạt công tắc |
| Cấp / thu quyền hàng loạt (tối đa 200 người, 500 ô một lượt) | Quyền kết nối — *Sửa* | *Quyền kết nối*, tick người rồi thanh nổi *Cấp quyền* / *Thu quyền* |
| Cấp quyền cho người **ngoài phạm vi** công ty / phòng ban của máy chủ | Quyền kết nối — *Duyệt* | Hộp *Cấp quyền ngoài phạm vi* → *Vẫn cấp quyền* |
| Cấp tài khoản app VPN cho nhân sự | Quyền kết nối — *Tạo* | Nút *Cấp tài khoản VPN* ở màn Quyền kết nối |
| Thêm / sửa / ngừng / mở lại / xóa máy chủ, phạm vi, tên miền | Máy chủ kế toán — *Tạo* / *Sửa* / *Xóa* | *Máy chủ kế toán*, trang chi tiết |
| Đổi tên / xóa thiết bị | Thiết bị VPN — *Sửa* / *Xóa* | *Thiết bị*, menu ba chấm |
| Ngắt phiên, chặn / bỏ chặn IP | Phiên kết nối VPN — *Sửa* | Khối *Giám sát truy cập* ở Tổng quan; tab *Người có quyền* của máy chủ |

Không vai trò chuẩn nào có sẵn các quyền này — quản trị gán tay. Không thấy menu Kế toán = chưa được gán quyền.

## Quy trình thường gặp

1. **Nhân sự mới cần VPN**: kế toán trưởng bấm *Cấp tài khoản VPN*, chọn nhân sự → nhân sự nhận mail đặt mật khẩu
   (mật khẩu ban đầu = mã NV). Quyền máy chủ cấp **tự động** theo phạm vi công ty / phòng ban của từng máy; cần thêm
   máy nào thì gạt ở ma trận. Chưa cấp được khi: *Đã có tài khoản VPN*, *Hồ sơ chưa có email*, *Công ty / Phòng ban
   của nhân sự chưa có bên webvpn*.
2. **Nhân viên dùng**: tải app ở thẻ *Tải ứng dụng Dego Ketoan* (nút *Tải xuống cho Windows*) trên Tổng quan Kế
   toán, cài, đăng nhập, chọn máy chủ được phép, kết nối rồi mở MISA.
3. **Nghỉ việc / đổi việc**: thu quyền ở ma trận (hàng loạt được), xóa thiết bị ở màn Thiết bị nếu cần.
4. **Máy chủ MISA cài lại**: trang chi tiết máy chủ báo *Mất thiết bị* → chọn lại ô *Thiết bị* ở thẻ Thông tin,
   bấm *Lưu thay đổi*.

## ERP và webvpn

Hệ gốc là **webvpn**; ERP giữ **bản gương**, webvpn đổi gì thì ERP đổi theo sau vài giây, xung đột thì webvpn thắng.

- **Hai chiều**: thao tác trên ERP gửi ngay sang webvpn; webvpn có thể từ chối (câu *Webvpn từ chối: …*).
- **Một chiều**: mọi công tắc / nút mờ, rê chuột thấy *Đang đồng bộ một chiều (webvpn → ERP)* → sửa ở webvpn hoặc
  nhờ quản trị bật *Đồng bộ hai chiều với webvpn* (Quản trị ▸ Cấu hình hệ thống ▸ tab *Webvpn (VPN kế toán)*).
- Chấm **vàng** cạnh công tắc = đã lưu ERP, chờ gửi (hệ thống tự gửi lại). Chấm **đỏ** = webvpn từ chối lần đổi gần
  nhất.
- Màn Thiết bị khi webvpn tắt: hiện **bản chụp** gần nhất kèm dòng vàng, *Đổi tên* / *Xóa thiết bị* khóa.

## Trả lời nhanh

| Người dùng hỏi | Trả lời |
|---|---|
| "Sao tôi không kết nối được máy chủ MISA?" | Xem *Máy chủ của tôi* ở Tổng quan Kế toán: máy đó không có trong danh sách thì chưa được cấp — báo kế toán trưởng. Có mà vẫn không vào: báo quản trị kiểm máy chủ (có thể *Mất thiết bị* hoặc máy *Ngừng*). |
| "Tổng quan ghi *Tài khoản của bạn chưa có quyền VPN kế toán*" | ERP chưa thấy tài khoản VPN ứng với hồ sơ nhân sự của họ — báo kế toán trưởng / quản trị cấp tài khoản. |
| "App báo IP bị chặn" | IP mạng đang dùng nằm trong danh sách chặn; đổi mạng hoặc nhờ người quản lý *Bỏ chặn* ở hộp *IP bị chặn* (Tổng quan Kế toán). |
| "Quên mật khẩu app VPN" | Dùng chức năng quên mật khẩu trên app; mã xác nhận 6 số gửi qua email trong hồ sơ. |
| "Ai đang kết nối máy chủ X?" | Trợ lý không xem được; mở khối *Giám sát truy cập* ở Tổng quan, hoặc tab *Người có quyền* của máy chủ X, lọc *Đang kết nối*. |
| "Ngắt tất cả có chặn được người đó không?" | Không. Ngắt chỉ đóng phiên đang mở; người đó còn quyền thì nối lại được. Muốn chặn hẳn: thu quyền hoặc *Chặn* IP. |
| "Mở lại máy chủ rồi mà nhân viên vẫn không vào" | *Mở lại* không trả quyền đã thu lúc *Ngừng* — cấp lại ở Quyền kết nối. |
| "Gỡ công ty khỏi phạm vi máy chủ thì sao?" | Chỉ đổi phạm vi; quyền đã cấp vẫn còn, muốn thu thì thu ở Quyền kết nối. Thêm công ty / phòng ban thì người mới thuộc phạm vi được cấp tự động. |
| "Bị buộc ngắt nghĩa là gì?" | Phiên bị ngắt từ phía hệ thống: người quản lý bấm Ngắt, hoặc người đó vừa mất quyền. *Đăng xuất do mất kết nối* = app mất liên lạc. |

## Màn trên web

| Màn | Đường dẫn |
|---|---|
| Tổng quan (Giám sát truy cập, Hoạt động, tải app) | `/accounting` |
| Quyền kết nối (ma trận người × máy chủ) | `/accounting/vpn-access` |
| Chi tiết một nhân sự | `/accounting/vpn-access/<id>` |
| Máy chủ kế toán | `/accounting/vpn-servers` |
| Chi tiết máy chủ (tab Thông tin, Người có quyền) | `/accounting/vpn-servers/<id>` |
| Thiết bị | `/accounting/vpn-devices` |
| Phiên kết nối (dòng thời gian) | `/accounting/vpn-sessions` |

Trên điện thoại các bảng hiện dạng thẻ, thao tác nằm trong thẻ.
