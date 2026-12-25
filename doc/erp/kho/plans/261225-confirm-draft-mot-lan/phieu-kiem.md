# Phiếu kiểm: mỗi bản nháp chỉ tạo một phiếu (cổng MCP)

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](../../kiem-thu/00-luat-chung-phieu-kiem.md). Riêng phiếu này:

- Trên web, Agent kiểm **chỉ đọc**. KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Xác nhận, Xác nhận vào sổ, Ghi lần nhận,
  Ghi, Lưu, Hủy phiếu, Hủy lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh, Gửi duyệt**.
- Cổng gọi phải là cổng của **dev**. Công cụ *DEGO ERP* gắn sẵn trong ứng dụng Claude có thể nối vào **prod**: không dùng cho phiếu này.
- Không ghi khóa MCP vào kết quả, vào tài liệu hay vào tin nhắn.
- Không đụng nhóm để dành demo: DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC, DEMO-SN, DEMO-IT, PD00035, PX00036,
  PN00067, PN00069.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.2, 25/12/2026, Agent 6 viết từ [plan.md](plan.md) bản 0.2, trước khi lập trình; sửa theo [biên bản rà](bien-ban-ra.md) |
| Ai làm | Phần A: **A1**, vì cần khóa MCP quyền ghi của dev. Phần B: Agent kiểm, chỉ đọc trên web |
| Ghi chú phiếu | *[DEMO] kiểm một lần lượt N* kèm mã dòng, ví dụ *[DEMO] kiểm một lần lượt 1 A1* |
| Chế độ chạy | A1 ghi `AGENT_MODE` của ERP và của dịch vụ AI trên dev. Dev chạy tách (`erp` và `service`) thì chế độ nhúng chỉ có bài kiểm tự động lo |

**Điều kiện trước khi chạy:** ERP và dịch vụ AI đã dựng cùng bản; migration ERP đã chạy; nhóm công cụ *Kho ghi* và *Công nợ và thanh toán*
đang bật ở màn cấu hình MCP của dev; mã CAN0002 còn tồn ở Dego Cần Thơ. Dòng A6 cần một khoản công nợ thử; không có thì bỏ qua và ghi lý do.
Dòng A5 gửi duyệt thật: A1 báo trước cho người duyệt YCBG trên dev, hoặc chọn tài khoản có người duyệt là tài khoản thử. Không báo được thì chạy
A5 với `submit=false` và ghi *chưa kiểm phần gửi duyệt*.

## A. Gọi cổng (A1 làm)

| # | Gọi gì | Phải thấy gì |
|---|---|---|
| A1 | `draft_stock_doc`: phiếu xuất khác, Dego Cần Thơ, CAN0002, 1 cái. Đọc `draft` | `draft` có trường `draft_id`. Chưa có phiếu nào |
| A2 | Chạy sau A1: `confirm_draft` kind `stock_doc` với đúng `draft` đó, rồi gọi **lại y nguyên** | Lần 1: `ok`, mã PX. Lần 2: `ok`, **cùng mã PX**, `already_done: true`, câu có *không lập thêm* |
| A3 | Gọi `draft_stock_doc` lần nữa, nội dung giống A1, rồi `confirm_draft` | Mã PX **khác** A2. Lập hai phiếu giống nhau thật vẫn được |
| A4 | Bản nháp mới, gửi hai lệnh `confirm_draft` **cùng lúc** | Đúng một mã phiếu. Lệnh kia trả `already_done` hoặc câu *đang được ghi*; gọi lại sau 30 giây thì trả đúng mã đó |
| A5 | `draft_survey_request` một dòng có đủ Mục đích khảo sát; `confirm_draft` với `submit=true`, rồi gọi **lại y nguyên** | Lần 1: một YCBG, `submitted: true`. Lần 2: cùng mã, `already_done: true`, `submitted: true`; phiếu chỉ có **một** lần gửi duyệt |
| A6 | `draft_payment_request` một khoản nợ thử, `confirm_draft` hai lần | Đúng một mã YCTT, trạng thái Nháp cả hai lần |
| A7 | Khóa MCP **chỉ đọc**, gọi `confirm_draft`. A1 đếm dòng `tab_assistant_once` trên DB ERP của dev trước và sau | Bị từ chối như trước; số dòng không đổi |
| A8 | `draft_work_task` một việc tên *[DEMO] kiểm một lần lượt N A8*, `confirm_draft` hai lần | Đúng một việc, lần hai `already_done: true` |
| A9 | Lấy lại `draft` của A2, đổi số lượng `1` thành chữ `"1"`, giữ nguyên `draft_id`, gọi `confirm_draft` | Vẫn **mã PX của A2**, `already_done: true`, có câu nội dung gửi lần này khác bản đã lập |

Không thử trên dev: lỗi xảy ra sau khi đã ghi dấu (gỡ dấu, ghi một phần, lỗi chưa rõ). Không dựng được ca này mà không làm hỏng dữ liệu
khác; bài kiểm tự động 6 và 7 của plan lo.

## B. Đọc trên web (Agent kiểm)

| # | Mở gì | Phải thấy gì |
|---|---|---|
| B1 | Màn Phiếu kho, tìm ghi chú *kiểm một lần lượt N*. CHỈ NHÌN | Số phiếu bằng số mã khác nhau A1 báo ở A2, A3, A4. Đếm được bao nhiêu ghi bấy nhiêu |
| B2 | Mở từng phiếu ở B1, CHỈ NHÌN | Đều Nháp, đúng kho, CAN0002 số lượng 1 |
| B3 | Màn Yêu cầu báo giá, tìm mục đích A1 đã gõ ở A5. CHỈ NHÌN | Đúng một phiếu, lịch sử duyệt có một lần gửi |
| B4 | Màn Đề nghị thanh toán, tìm mã ở A6. CHỈ NHÌN | Đúng một phiếu Nháp cho khoản nợ đó |
| B5 | Màn Công việc, tìm tên việc ở A8. CHỈ NHÌN | Đúng một việc |

## Trả về

- Bảng kết quả: Đạt / Không đạt / Không kiểm được kèm lý do.
- Nguyên văn `note` của lần gọi thứ hai ở A2, A4 và A9.
- Mọi mã phiếu đã lập để A1 dọn.
- Lỗi kèm giờ máy.
