# Phân hệ Kế toán: dời "Phân quyền kết nối" của dego-ketoan vào ERP

| | |
|---|---|
| Bản | 1.1 |
| Ngày | 07/12/2026 |
| Người phụ trách | Anh Được (agent lập) |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | đang làm (P1 xong 05/12, P2 + cửa nhận webhook + nạp dữ liệu + gửi lệnh hai chiều của P5 xong 07/12/2026) |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

## Bối cảnh

`dego-ketoan` (repo riêng `../dego-ketoan`) là hệ cấp quyền VPN NetBird cho nhân viên nối vào máy chủ kế toán:
máy chủ FastAPI (`apivpn.degoholding.vn`) + web quản trị (`webvpn.degoholding.vn`) + app máy bàn Go/Wails. Màn lõi là
**Phân quyền kết nối** (ma trận nhân viên x máy chủ). Hệ này tự giữ nhân sự / công ty / phòng ban / vai trò riêng, trùng
với ERP.

## Anh đã chốt (05/12 và 07/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Phân hệ **Kế toán** mới, tách riêng; phân hệ Tài chính giữ nguyên |
| Q2 | **Dùng lại nhân sự của ERP** (`tab_employee`, `tab_company`, `tab_department`, vai trò ERP); chỉ tạo mới vài bảng VPN |
| Q3 | **App máy bàn giữ nguyên, không đụng**: app vẫn gọi backend dego-ketoan như hiện nay |
| Q4 | Dựng trước trong ERP; **đồng bộ dữ liệu với dego-ketoan làm sau** (P5) |
| Q5 | Đợt đầu **chỉ làm vỏ phân hệ** (P1) |
| Q6 | 07/12: **đồng bộ HAI CHIỀU, webvpn là CHÍNH, ERP là PHỤ** (*"tạm coi bên erp là phụ webvpn là chính"*). Hai bên cùng sửa thì giữ bản webvpn. Bảng ERP là **bản gương** kèm dấu vết đồng bộ; luật cấp quyền và lời gọi NetBird ở lại webvpn. Q2 vì thế hiểu là: nhân sự ERP là đích **ánh xạ** của người dùng webvpn, không thay thế bảng người dùng bên đó |
| Q7 | 07/12: **ERP nhận đồng bộ bằng webhook** — webvpn có thay đổi thì bắn sang, ERP không đi hỏi định kỳ (đối chiếu trọn chỉ là lưới an toàn) |
| Q8 | 07/12: **chỉ đồng bộ phần quản lý máy chủ, KHÔNG đồng bộ người dùng** (*"ko động bộ user tại user bên erp có rồi"*). Bảng gương người dùng / tổ chức webvpn chỉ còn vai trò ánh xạ id; thành viên tổ chức của người dùng bị bỏ qua |
| Q9 | 07/12: **webvpn sẽ dùng chung mã nhân viên và email với ERP** (*"sau này bên web vpn sẽ có 1 data chung về mã nhân viên cũng như gmail"*). Hiện mã hai bên khác hệ (webvpn `NV0xx`, ERP `NSUxxx`) nên 35/46 người khớp nhờ email, 11 người chưa khớp; KHÔNG thêm khớp theo họ tên hay nút gán tay — khi webvpn đổi sang mã chung thì bộ khớp sẵn có (mã trước, email sau) tự khớp đủ |

## Các giai đoạn

| Phase | Nội dung | Trạng thái |
|---|---|---|
| [P1](phase-01-vo-phan-he-ke-toan.md) | Thẻ Kế toán + cụm menu Phân quyền kết nối + 4 khóa quyền, các màn để trống | **Xong** 05/12/2026 |
| [P2](phase-02-csdl-vpn.md) | 11 bảng gương VPN có dấu vết đồng bộ + 9 bộ mã + phạm vi dữ liệu | **Xong** 07/12/2026 |
| [P3](phase-03-api-vpn.md) | API đọc bản gương + ghi ý muốn sửa (đánh dấu chờ đẩy); khớp nhân sự ERP | Chưa làm |
| [P4](phase-04-giao-dien-vpn.md) | Màn ma trận quyền, máy chủ, thiết bị, phiên, Tổng quan | Bản chỉ xem xong 07/12 (bố cục như webvpn); công tắc bật / tắt chờ chiều gửi sang |
| [P5](phase-05-dong-bo-dego-ketoan.md) | Đồng bộ hai chiều: **cửa nhận webhook**, **nạp dữ liệu đầu**, **gửi lệnh quyền sang webvpn** + chế độ một chiều / hai chiều (xong 07/12, đã thử hai chiều trên local); còn đối chiếu trọn định kỳ | Đang làm |

Thứ tự bắt buộc: P1 → P2 → P3 → P4 → P5. Không có phase nào chạy song song (cùng đụng các sổ đăng ký quyền).

## Những gì KHÔNG dời

| Bên dego-ketoan | Ở ERP dùng |
|---|---|
| `users`, `companies`, `departments`, `company_departments`, `user_companies`, `user_departments` | Nhân sự ERP (`tab_employee`, `tab_company`, `tab_department`, kiêm nhiệm) |
| `roles`, `permissions`, `role_permissions`, `user_permissions`, rank vai trò | Ma trận vai trò + phạm vi của ERP (màn Phân quyền tài khoản ở Quản trị) |
| Đăng nhập, quên mật khẩu, token mời đặt mật khẩu | `/api/auth` của ERP |
| `audit_logs`, `import_batches` | `core/audit.py`, `import_tool` |
| Màn Nhân sự / Phòng ban / Công ty / Vai trò | Phân hệ Nhân sự và Quản trị sẵn có |
| App máy bàn, kênh phát hành bản cập nhật | Giữ ở dego-ketoan (Q3) |

## Rủi ro chính

- Trong lúc chưa có P5, **hai nơi cùng giữ quyền kết nối**. Màn ERP chỉ là bản dựng sẵn; sự thật vẫn ở dego-ketoan. P4 phải
  ghi rõ trên màn để không ai cấp quyền ở ERP rồi tưởng đã có hiệu lực.
- Vai trò Quản lý thu mua tự nhận MỌI khóa không nằm trong `_SYS_ENTITIES` → 4 khóa VPN phải vào đó ngay ở P1.

## Câu hỏi còn treo

1. ~~P5 đồng bộ chiều nào~~ — đã chốt Q6: hai chiều, webvpn chính.
2. ~~Ai làm NetBird~~ — theo Q6: webvpn làm, ERP chỉ đẩy dữ liệu sang.
3. ~~Có lúc nào tắt backend dego-ketoan không~~ — 08/12/2026 anh Được chốt: **CÓ**. Đồng bộ hai chiều là bước đệm; sẽ có
   ngày ngắt hẳn webvpn (cả CSDL lẫn máy chủ API), dùng thẳng ERP. Việc của đợt đó (chưa lập kế hoạch): ERP trả lời đúng
   các đường API mà app đang gọi (đăng nhập, làm mới phiên, quên mật khẩu, máy của tôi, nối / ngắt, nhịp sống, bản cập
   nhật) và trỏ `apivpn.degoholding.vn` về ERP để **app không phải đổi**; chuyển mã NetBird (nhóm, chính sách, DNS, gỡ
   máy) + dọn phiên chết + chặn IP sang ERP; bảng `tab_vpn_*` thôi là bản gương; mật khẩu: **ĐÃ đồng bộ** mã băm argon2 về ERP
   từ 08/12/2026 (cột `password_hash_enc`, mã hóa Fernet) — đợt ngắt chỉ cần ERP kiểm argon2 trên cột đó. Trước đó giữ luật: mọi tính năng mới
   làm trên ERP phải gọi qua lệnh sang webvpn, đừng ghi thẳng bản gương.
4. ~~IP bị chặn, nhãn peer~~ — P2 làm bảng gương cho cả hai. Bản phát hành app vẫn để lại webvpn.
5. Webvpn phải thêm đường API cho ERP kéo / đẩy (repo dego-ketoan). Ai làm phía đó, và có sửa luôn ba lỗi luật cấp quyền đã thấy (phase 05) không?
