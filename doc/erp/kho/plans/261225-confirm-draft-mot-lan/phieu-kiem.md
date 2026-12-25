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
| Bản | 0.1, 25/12/2026, Agent 6 viết từ [plan.md](plan.md) bản 0.1, trước khi lập trình |
| Ai làm | Phần A: **A1**, vì cần khóa MCP quyền ghi của dev. Phần B: Agent kiểm, chỉ đọc trên web |
| Ghi chú phiếu | *[DEMO] kiểm một lần* kèm mã dòng, ví dụ *[DEMO] kiểm một lần A1* |

**Điều kiện trước khi chạy:** ERP và dịch vụ AI đã dựng cùng bản; migration ERP đã chạy; nhóm công cụ *Kho ghi* và *Công nợ và thanh toán*
đang bật ở màn cấu hình MCP của dev; mã CAN0002 còn tồn ở Dego Cần Thơ. Dòng A6 cần một khoản công nợ thử; không có thì bỏ qua và ghi lý do.

## A. Gọi cổng (A1 làm)

| # | Gọi gì | Phải thấy gì |
|---|---|---|
| A1 | `draft_stock_doc`: phiếu xuất khác, Dego Cần Thơ, CAN0002, 1 cái. Đọc `draft` | `draft` có trường `draft_id`. Chưa có phiếu nào |
| A2 | Chạy sau A1: `confirm_draft` kind `stock_doc` với đúng `draft` đó, rồi gọi **lại y nguyên** | Lần 1: `ok`, mã PX. Lần 2: `ok`, **cùng mã PX**, `already_done: true`, câu có *không lập thêm* |
| A3 | Gọi `draft_stock_doc` lần nữa, nội dung giống A1, rồi `confirm_draft` | Mã PX **khác** A2. Lập hai phiếu giống nhau thật vẫn được |
| A4 | Bản nháp mới, gửi hai lệnh `confirm_draft` **cùng lúc** | Đúng một mã phiếu. Lệnh kia trả `already_done` hoặc câu *đang được ghi*; gọi lại sau 30 giây thì trả đúng mã đó |
| A5 | `draft_survey_request` một dòng, `confirm_draft` với `submit=true` khi **thiếu Mục đích khảo sát** | Lỗi *Chưa gửi duyệt được: Còn thiếu Mục đích khảo sát. Chưa tạo gì.* Không có phiếu. Bổ sung mục đích, gọi lại thì lập được |
| A6 | `draft_payment_request` một khoản nợ thử, `confirm_draft` hai lần | Đúng một mã YCTT, trạng thái Nháp cả hai lần |
| A7 | Khóa MCP **chỉ đọc**, gọi `confirm_draft` | Bị từ chối như trước, không có dấu nào được ghi |

## B. Đọc trên web (Agent kiểm)

| # | Mở gì | Phải thấy gì |
|---|---|---|
| B1 | Màn Phiếu kho, tìm ghi chú *kiểm một lần* | Số phiếu bằng số mã khác nhau A1 báo ở A2, A3, A4. Đếm được bao nhiêu ghi bấy nhiêu |
| B2 | Mở từng phiếu ở B1, CHỈ NHÌN | Đều Nháp, đúng kho, CAN0002 số lượng 1 |
| B3 | Màn Yêu cầu báo giá, tìm mục đích A1 đã gõ ở A5 | Đúng một phiếu |
| B4 | Màn Đề nghị thanh toán, tìm mã ở A6 | Đúng một phiếu Nháp cho khoản nợ đó |

## Trả về

- Bảng kết quả: Đạt / Không đạt / Không kiểm được kèm lý do.
- Nguyên văn `note` của lần gọi thứ hai ở A2 và A4.
- Mọi mã phiếu đã lập để A1 dọn.
- Lỗi kèm giờ máy.
