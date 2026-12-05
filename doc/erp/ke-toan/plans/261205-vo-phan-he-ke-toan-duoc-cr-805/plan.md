# Phân hệ Kế toán: dời "Phân quyền kết nối" của dego-ketoan vào ERP

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Người phụ trách | Anh Được (agent lập) |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | đang làm (P1 xong 05/12/2026) |
| CR liên quan | duoc-CR-805-vo-phan-he-ke-toan |

## Bối cảnh

`dego-ketoan` (repo riêng `../dego-ketoan`) là hệ cấp quyền VPN NetBird cho nhân viên nối vào máy chủ kế toán:
máy chủ FastAPI (`apivpn.degoholding.vn`) + web quản trị (`webvpn.degoholding.vn`) + app máy bàn Go/Wails. Màn lõi là
**Phân quyền kết nối** (ma trận nhân viên x máy chủ). Hệ này tự giữ nhân sự / công ty / phòng ban / vai trò riêng, trùng
với ERP.

## Anh đã chốt (05/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Phân hệ **Kế toán** mới, tách riêng; phân hệ Tài chính giữ nguyên |
| Q2 | **Dùng lại nhân sự của ERP** (`tab_employee`, `tab_company`, `tab_department`, vai trò ERP); chỉ tạo mới vài bảng VPN |
| Q3 | **App máy bàn giữ nguyên, không đụng**: app vẫn gọi backend dego-ketoan như hiện nay |
| Q4 | Dựng trước trong ERP; **đồng bộ dữ liệu với dego-ketoan làm sau** (P5) |
| Q5 | Đợt đầu **chỉ làm vỏ phân hệ** (P1) |

## Các giai đoạn

| Phase | Nội dung | Trạng thái |
|---|---|---|
| [P1](phase-01-vo-phan-he-ke-toan.md) | Thẻ Kế toán + cụm menu Phân quyền kết nối + 4 khóa quyền, các màn để trống | **Xong** 05/12/2026 |
| [P2](phase-02-csdl-vpn.md) | 6 bảng VPN + bộ mã trạng thái + phạm vi dữ liệu | Chưa làm |
| [P3](phase-03-api-vpn.md) | API máy chủ, quyền kết nối, thiết bị, phiên; luật cấp quyền; thu hồi khi nghỉ việc | Chưa làm |
| [P4](phase-04-giao-dien-vpn.md) | Màn ma trận quyền, máy chủ, thiết bị, phiên, Tổng quan | Chưa làm |
| [P5](phase-05-dong-bo-dego-ketoan.md) | Đồng bộ hai chiều với dego-ketoan, nạp dữ liệu đầu | Chốt sau |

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

1. P5 đồng bộ chiều nào: ERP là nguồn của máy chủ + quyền (đẩy sang dego) hay ngược lại? Đề nghị: ERP là nguồn.
2. Ai làm NetBird (tạo nhóm / chính sách khi thêm máy chủ): ERP gọi thẳng, hay chỉ đẩy dữ liệu để dego-ketoan tự làm?
3. Có lúc nào app máy bàn chuyển sang gọi ERP và tắt backend dego-ketoan không, hay giữ hai hệ lâu dài?
4. IP bị chặn, nhãn peer, bản phát hành app: dời sang ERP hay để lại dego-ketoan?
