# Chạy bản mẫu Yêu cầu và Đơn hàng sản xuất trên máy lập trình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 31/12/2026 | A1 Điều phối | Hiệu lực | bao-CR-810 |

Mục đích: ai cũng mở được đúng bản mẫu đang bàn, sửa giao diện ngay trên đó rồi đẩy lên cho người khác thấy. Chạy tách hẳn stack
thường dùng, không đụng dữ liệu cũ trên máy.

## Chạy lần đầu

1. Lấy nhánh ra một thư mục riêng: `git fetch origin`, rồi `git worktree add ../ban-mau-sx san-xuat-giao-dien-moi`.
2. Chép tệp `ban-mau-san-xuat.sql.gz` (gửi riêng, không có trên git) vào `docker/ban-mau-san-xuat/du-lieu/`.
3. Trong thư mục `docker/ban-mau-san-xuat`, chạy `docker compose up -d --build`. Lần đầu khoảng bốn phút.
4. Mở http://localhost:8093, đăng nhập `SX_QL`, mật khẩu là chính mã. Đổi vai bằng menu *Đổi tài khoản nhanh*. Lần mở đầu mỗi màn
   chậm chừng mười lăm giây vì máy đang dịch mã.

Muốn về dữ liệu mẫu ban đầu: `docker compose down`, `docker volume rm ban-mau-sx_db_data`, rồi chạy lại bước 3.

## Sửa giao diện

- Mã nằm ở `frontend-v2/src/modules/production-order`. Lưu tệp là màn hình đổi ngay, không phải dựng lại.
- Khoảng cách, bo góc, icon theo `config/layout-style.ts`; dải nhắc dùng `components/notice.tsx`; bảng dùng `additions/grid-table.ts`.
- Phần mới chưa có chỗ lưu ở máy chủ thì giữ tạm trong trình duyệt qua `additions/store.ts`.

## Hai bên trao đổi

- Trước khi sửa: `git pull --no-rebase`. Sửa xong một ý: commit rồi `git push` lên đúng nhánh `san-xuat-giao-dien-moi`.
- Bên kia `git pull --no-rebase` là thấy. Gộp bằng merge, không rebase, không ép đẩy.
- Hai người đừng sửa cùng một màn trong cùng một buổi; nhắn nhau màn đang sửa.
- Không gộp nhánh này vào `erp-v2`: giao diện đang chạy trên dev là bản cũ.
