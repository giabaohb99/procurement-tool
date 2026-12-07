# P4: Giao diện cụm Phân quyền kết nối

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Trạng thái | Chưa làm |
| Phụ thuộc | P3 |
| Kế hoạch | [plan.md](plan.md) |

Thay 4 trang trống của P1 bằng màn thật. Giao diện bám web quản trị của dego-ketoan cho người dùng quen tay, nhưng dựng
bằng bộ phận dùng chung của v2 (`DataTable`, `PageHeader`, bộ lọc điều kiện).

## Các màn

| Màn | Đường | Nội dung |
|---|---|---|
| **Quyền kết nối** | `/accounting/vpn-access` | Ma trận: cột cố định Mã NV · Họ tên · Pháp nhân · Phòng ban, rồi mỗi máy chủ một cột công tắc. Lọc: tìm, pháp nhân, phòng ban, máy chủ. Bật ô ngoài phạm vi thì hộp hỏi lại (chỉ hiện nếu có `vpn_access.approve`). Phân trang tại máy chủ. Có tab phụ "Ngoài phạm vi" |
| **Máy chủ kế toán** | `/accounting/vpn-servers` (+ `/:id`) | Danh sách: tên, host, cổng, trạng thái, số người có quyền. Chi tiết: thông tin, phạm vi (pháp nhân / phòng ban), tên miền |
| **Thiết bị** | `/accounting/vpn-devices` | Nhân viên, tên máy, IP ảo, lần thấy cuối |
| **Phiên kết nối** | `/accounting/vpn-sessions` | Đang nối (tự làm mới 15 giây) + lịch sử; nút Ngắt phiên (`vpn_session.delete`) |
| **Tổng quan** | `/accounting` | Thẻ số: máy chủ đang chạy, người có quyền, phiên đang nối; danh sách phiên đang nối |

**Băng cảnh báo** trên mọi màn khi P5 chưa xong: "Quyền ở đây chưa đồng bộ sang app kết nối, cấp quyền thật vẫn làm ở
webvpn.degoholding.vn". P5 xong thì gỡ.

## Tệp

`frontend-v2/src/modules/accounting/`:
- `api/vpn-*-api.ts`
- `hooks/use-vpn-*.ts`, khai query key ở `shared/constants/query-keys.ts`
- `types/`, `config/` (cột, ô lọc)
- `components/`: ô công tắc ma trận, hộp ngoài phạm vi, thẻ phạm vi máy chủ
- `pages/`: 5 trang + trang chi tiết máy chủ. Xóa `vpn-placeholder-page.tsx`.

Nhãn trạng thái lấy từ `shared/constants/statuses.ts` (sinh tự động), không viết tay. Test đặt cạnh tệp.

## Luật cần soát (`.claude/rules/frontend-v2-ui-conventions.md`)

- Bảng có bộ lọc: soát bẫy bảng có bộ lọc.
- Sắp xếp cột: ô bày tên thì xếp theo tên; ô trống xuống cuối; cột máy chủ (công tắc) không cho xếp.
- Khổ điện thoại: ma trận nhiều cột → trên điện thoại đổi sang thẻ theo nhân viên. Kiểm bằng `emulate`, không resize.

## Xong khi

- [ ] typecheck + lint 0 lỗi, `vitest run src/modules/accounting` xanh.
- [ ] Soát tay trên dev: trưởng phòng chỉ thấy và bật được người phòng mình.
- [ ] Bài HDSD trên Trung tâm trợ giúp (`seed_help_*.py`) + nạp lại chỉ mục RAG.
