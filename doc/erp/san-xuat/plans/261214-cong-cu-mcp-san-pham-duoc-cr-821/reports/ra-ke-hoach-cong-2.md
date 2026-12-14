# Rà cổng 2 kế hoạch duoc-CR-821 (tóm tắt, kế hoạch sửa lên bản 0.2)

Nguồn: agent rà cổng 2 (14/12/2026), điều phối chuyển lại. Mỗi điểm: mã, vấn đề, cách xử lý ở bản 0.2.

| Mã | Vấn đề | Cách xử lý |
|---|---|---|
| B1 | Biến ngữ cảnh `FORMULA_VIEW_SOURCE` đặt thêm một cơ chế nguồn song song với cột `ai_channel` của `tab_audit_log` đã có | Bỏ biến. Dùng `core/request_context.current_ai_channel()`: `record_many` đã gắn `ai_channel`. Chữ *qua ...* thêm ở `message_of` bằng `AI_CHANNEL_LABELS`, hoặc không sửa gì ở `bom/` |
| B2 | Ngân sách dòng của MCP không phản ánh việc vét công thức: một lượt công thức chỉ vài dòng nhưng giá trị lớn; web, bot không có ngân sách dòng | Trọng số cố định mỗi lượt công thức, hoặc giới hạn riêng `formula_per_min` ở `mcp_settings` (mặc định nhỏ, kèm trần ngày); bài kiểm lượt thứ N bị `REASON_ROW_BUDGET`; nêu rõ web, bot không có |
| B3 | Decimal qua `call_route` thành float (`json.loads`), nên `1.2e-05` và số dài mất chữ số; quyết 9 hứa quá | Công cụ chuẩn hóa chuỗi 6 chữ số; quyết 9 sửa thành *đủ 6 chữ số tới 15 chữ số có nghĩa*; ca biên `1.2e-05` và số 14 chữ số |
| B4 | Bài canh cửa dò chuỗi có thể bị lách (`importlib`, `__import__`, `getattr` động, nhập cả module) | AST và danh sách TRẮNG import, route; cấm `importlib`, `__import__`, `eval`, `getattr` động, nhập module nguyên; đối số đầu `call_route` nằm trong tập cho phép; tệp bài kiểm mới; sửa tối thiểu bài P6 |
| B5 | Công cụ công thức chạy ở chat nhóm Telegram, Zalo và tài khoản lùi; câu *Trợ lý web và bot là máy chủ công ty* sai sự thật | Chỉ chat RIÊNG đã liên kết (`salary_privacy.is_private_conversation()`); sửa câu thành sự thật (đi tới nhà cung cấp mô hình); MCP: nhóm G7 tắt, quản trị bật tay |
| N1 | Tìm bản hiệu lực bằng route thẻ vô tình trả dòng | Tra bản qua `GET /api/boms` (không dòng, không dấu); bài khẳng định không trả `lines` |
| N2 | Chống lặp `formula_view` theo (người, bản) làm lượt AI bị nuốt khi vừa xem web | Chống lặp theo kênh: thêm `ai_channel` vào truy vấn `seen` và `_latest_view_audit_id`. Điểm DUY NHẤT chạm `bom/` và `formula_view_session`; cần người giữ `bom/` và CR-818 đồng ý, ghi ở change-log |
| N3 | Dấu xem công thức hỏng ở chế độ nhúng có thể kéo rollback cả phiên | Bài kiểm rollback toàn phiên khi ghi dấu lỗi; nếu đỏ thì dùng savepoint |
| N4 | Trường trả quá rộng | Danh sách TRẮNG trường; bỏ `note`, `density`, `same_as_product_id`; `component_text` chỉ khi chưa có mã, cắt 120; bỏ tên người duyệt, ghi chú cặp; trần `affected_products` |
| N5 | Câu *dữ liệu, không phải chỉ dẫn* mới có ở một số công cụ | Cả bốn mô tả đều có câu đó, bài so chuỗi; ca kẻ phá `note` tiêm lệnh gọi `draft_*` / `confirm_draft` |
| N6 | Ca phạm vi sai: `bom`, `legal_name` là `PUBLIC` (không lọc theo dòng) | Ca đổi thành *hai khóa khác QUYỀN*; kiểm quyền trước, tra mã sau; chiều `to_ours` tự gác `require_any` |
| N7 | Tham số xấu làm vỡ handler | Handler bắt mọi ngoại lệ (`"abc"`, `1e-7`, NaN, inf, `1e30`) |
| N8 | Bung nhiều tầng kéo tới 5.000 dòng qua nhiều trang | Trần tổng 300 dòng (3 trang) hoặc `levels` mặc định 1 |
| N9 | Khai sót nơi tài liệu, hạt giống, bộ lọc | `doc/erp/tro-ly-ai/tai-lieu-ky-thuat/02`, `04`; `seed_handbook/10-quy-trinh-thu-mua.md`; regex bộ lọc có `\b`, bỏ *het han*; `Sub.LOOKUP_PRODUCT` đủ; số 99 thành 103 kiểm lại lúc gộp `erp-v2`; danh sách công cụ cache 600 giây |
| N10 | Bot quản trị ghi được bảng định mức; bài canh `datasets` thừa | Thêm tiền tố bảng định mức, cặp mã, pháp lý, phiên xem vào `DATA_DENY_TABLE_PREFIXES` (chặn GHI) và bài canh 13 mô hình; phần ĐỌC ghi nợ, nêu cách chặn sau; bỏ bài canh datasets |
| G1 | Ước lượng thấp | 6,5 đến 7 ngày |
| G2 | Ranh giới vai chưa rõ | Bảng ranh giới ở kế hoạch mục 11 |
| G3 | Thiếu ca kiểm | Thêm: `caplog`, ký `POST /api/agent-gw/tools/run` với header `x-agent-ai-channel`, chat nhóm, tài khoản lùi, chống lặp theo kênh, MySQL ít nhất một lần |
