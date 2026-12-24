# Phase 06: Việc chờ chốt (B, F) và phần nghiệp vụ (J)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp, chưa được làm mã | — |

**Chặn bởi:** câu 3 và 4 ở [plan.md](plan.md).

## B. Xuất dữ liệu ra Drive cá nhân

**Rủi ro:** giá mua, nhà cung cấp, công nợ, thông tin nhân sự ra khỏi quyền ERP; người nghỉ việc vẫn giữ; chia sẻ lại không kiểm soát; ERP không thu hồi được tệp. Khả năng cao, ảnh hưởng cao.

**Đề nghị, theo thứ tự:**

1. Giữ xuất và tải về hiện có, có quyền `export`, phạm vi và nhật ký. Không thêm mã.
2. Nếu thật sự cần Drive: **Drive dùng chung của công ty**, tài khoản kết nối riêng, danh sách bảng và thư mục được phép, tắt chia sẻ ra ngoài. Chỉ người được giao chạy.
3. Không làm nút đẩy sang Drive cá nhân, không dùng lại kết nối Google cá nhân của bot cho việc này.

Nếu chọn hướng 2, thiết kế phải có: tệp dựng lại từ API có quyền và phạm vi; ẩn cột nhạy cảm; xem trước nơi nhận; nhật ký người, bộ lọc, số dòng, id tệp; gửi lại không tạo trùng; hết hạn và thu hồi. Dự kiến đụng `export_log/`, màn Xuất dữ liệu v2 và một bộ nối Drive riêng; công sức vừa đến lớn. Bài kiểm chính: thiếu quyền, ngoài phạm vi, nơi nhận ngoài công ty, Google lỗi giữa chừng. Lùi: tắt bộ nối, thu hồi khóa; tệp đã đưa lên xử lý theo sổ.

**Cần biết:** ai dùng, bảng nào, bao lâu một lần, để làm gì, giữ bao lâu.

## F. Quan sát hệ thống VPS

**Đã có trong mã:** nhật ký hệ thống, nghiệp vụ, đồng bộ, việc chạy ngầm trên v2; bot đo CPU, RAM, đĩa, container và kiểm sức khỏe. Chưa xác nhận bot đang bật cho máy nào.

**Đề nghị:** quản trị dùng các màn này và báo cáo bot. Màn nằm trong ERP không báo được khi chính ERP chết, nên cảnh báo phải chạy từ ngoài.

Nếu vẫn cần màn ERP, bản nhỏ nhất là một trang chỉ đọc, chỉ quản trị: CPU, RAM, đĩa, thời điểm đo, tình trạng API, DB, Redis, việc nền của dev và prod. Lấy **số đo gần nhất** do bot ghi, không cho web chạy lệnh SSH, không gắn socket Docker vào `api`. Có trạng thái *số đo đã cũ*. Công sức vừa. Trước khi làm phải kiểm nơi bot lưu số đo: dev có thể dùng DB `agent_hub` riêng.

Bài kiểm: người thường nhận 403; mất nguồn đo hiện số cũ có cảnh báo; không trả địa chỉ, khóa, biến môi trường. Lùi: gỡ trang và đường đọc, việc đo của bot không bị ảnh hưởng.

## J. Nghiệp vụ từ thu mua đến sản xuất

Phần tìm hiểu đã có, đề nghị đóng và dẫn ba tài liệu ở [phase-00](phase-00-bang-chung-doi-chieu.md). Cả ba chưa phải bản nghiệp vụ được duyệt. Phần tiếp theo là buổi hỏi Kế toán và Thu mua, tối thiểu:

1. Sổ kho chính thức ở ERP hay MISA?
2. Công nợ ghi lúc nhận hàng hay lúc có hóa đơn?
3. Ai xác nhận nhận hàng khi hàng đi thẳng nơi gia công?

Không mở việc mã từ mục J: kế hoạch 30/11 ghi rõ chưa sửa Thu mua cho hướng Kho.
