# Phiếu kiểm: thẻ lập bộ tài khoản (BM-037)

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](../../kiem-thu/00-luat-chung-phieu-kiem.md). Riêng phiếu này đụng **phân quyền**:

- Chỉ đụng **một** tài khoản thử do A1 chỉ định, gọi là **TK thử**. Không mở, không sửa tài khoản của người thật.
- Agent kiểm **không** bấm **Lưu** trên màn Phân quyền, **không** bấm **Xác nhận** trên thẻ. Các dòng có hai nút này là việc của **A1**.
- Không đề xuất vai trò Quản trị hệ thống. Không đề xuất gì cho chính tài khoản đang đăng nhập.
- Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh*, không đăng xuất.
- Nút nghiệp vụ Kho, ĐMH (**Duyệt, Xác nhận vào sổ, Ghi lần nhận, Hủy phiếu, Xóa**...): không liên quan phiếu này, không bấm.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 25/12/2026, Agent 6 viết từ [plan.md](plan.md) bản 0.1, trước khi lập trình. Tên nút đối chiếu với `account-setup-proposal-card.tsx` tại `60f150fed` |
| Môi trường | dev, tài khoản có quyền phân quyền |
| Bề rộng | 1440 x 900; riêng P1, P3 xem thêm ở 1024 x 768 |

**Điều kiện trước khi chạy (A1):** có TK thử gắn hồ sơ nhân sự, đang chỉ có vai trò **Nhân viên**, không ai dùng thật. A1 ghi lại vai trò và
phạm vi ban đầu để trả về sau lượt. Chưa có TK thử thì cả phiếu ghi *Không kiểm được*.

## Các dòng kiểm

Câu gõ dùng chung, gọi là **câu Q**: *Lập bộ tài khoản cho (mã nhân viên của TK thử): thêm vai trò nhân viên thu mua*.

| # | Ai | Bấm gì | Phải thấy gì |
|---|---|---|---|
| P1 | Agent kiểm | Trang `/assistant`, hội thoại mới, gõ câu Q | Thẻ *Đề xuất lập bộ tài khoản*, đúng tên TK thử. Dòng Nhân viên *không đổi*, dòng nhân viên thu mua *thêm*. Có **Bỏ qua**, **Mở phân quyền**, **Xác nhận**. CHỈ NHÌN |
| P2 | A1 | Trong 10 phút sau P1, ở tab khác: màn Phân quyền của TK thử, thêm vai trò *Trưởng phòng*, Lưu | Lưu được, TK thử có Nhân viên và Trưởng phòng |
| P3 | A1 | Chạy sau P2, trong hạn 15 phút của thẻ: về tab P1, **không tải lại**, bấm **Xác nhận** | Câu trong thẻ nói vai trò hoặc phạm vi đã đổi sau lúc đề xuất, chưa ghi gì. Nút **Xác nhận** biến mất, còn **Mở phân quyền** và **Bỏ qua** |
| P4 | Agent kiểm | Chạy sau P3: màn Phân quyền của TK thử, tải lại, CHỈ NHÌN | Vẫn đủ Nhân viên và **Trưởng phòng**. Không có nhân viên thu mua. Mất Trưởng phòng là **Không đạt, báo A1 ngay** |
| P5 | A1 | Hội thoại mới, câu Q, bấm **Xác nhận** | Báo đã gán. TK thử có đủ ba vai trò |
| P6 | Agent kiểm | Chạy sau P5: hội thoại mới, gõ lại câu Q | Thẻ *Bộ tài khoản đã đúng*, mọi dòng *không đổi*, **không có** nút Xác nhận |
| P7 | A1 | Chuẩn bị: gỡ nhân viên thu mua. Mở **hai tab** cùng hội thoại có thẻ câu Q. Tab 1 bấm **Xác nhận**, tab 2 bấm **Xác nhận** | Tab 1 báo đã gán. Tab 2 báo tài khoản đã đúng như đề xuất, không ghi thêm; không báo lỗi. Hai tab chỉ có thẻ ở tab thứ hai khi việc *thẻ còn sau khi tải lại* đã lên dev; chưa có thì ghi *Không kiểm được* |
| P8 | Agent kiểm | Chạy sau P7: nhật ký thao tác của TK thử, CHỈ NHÌN | Đúng một dòng thêm vai trò cho lần bấm ở P7 |
| P9 | A1 | Trả TK thử về vai trò và phạm vi ban đầu | Khớp bản ghi lúc chuẩn bị |

## Trả về

- Bảng kết quả: Đạt / Không đạt / Không kiểm được kèm lý do.
- Nguyên văn câu trong thẻ ở P3 và P7 (tab 2).
- Vai trò của TK thử sau P4 và sau P9.
- Lỗi API kèm giờ máy.
