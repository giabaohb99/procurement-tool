# Phase 05 — v1, Excel, Trợ lý và MCP

Ưu tiên P2 · chờ · khoảng 10 phút agent · Phụ thuộc: phase 02 · Song song với 03, 04 · [Tổng quan](plan.md)

## v1 thấy gì nếu không sửa

| Chỗ | Hiện ra | Đánh giá |
|---|---|---|
| Danh sách, tổng YCTT | Số công ty còn phải chi | Đúng |
| Chi tiết | *Số đề nghị* nhỏ hơn *Tổng nợ − Đã trả*, không nói vì sao | Dễ hiểu nhầm là thiếu tiền |
| Lưu phiếu nháp | Gửi dòng thiếu `advances`; máy chủ giữ nguyên phần trừ | Đúng, nhờ luật `null` |
| Sửa số tiền tăng lên | Máy chủ chặn lúc gửi duyệt vì vượt nợ | Đúng |
| Tạo YCTT mới | Không có khối tạm ứng; gửi duyệt bị chặn nếu còn tạm ứng khớp, câu lỗi hướng sang ERP mới | Đúng |
| Bản in | Bảng tạm ứng trống, *Còn lại* là số chi thêm | Số đúng, thiếu căn cứ |

v1 không có màn PĐNTU. Đính kèm và chuông của PĐNTU trỏ sang v2.

## Việc làm

1. v1, coi là vá an toàn, chỉ hiển thị khi `advance_total > 0`: chi tiết thêm dòng *Đã trừ tạm ứng … — sửa ở ERP mới*; bản in điền bảng tạm ứng từ dữ liệu máy chủ đã tính sẵn. Không thêm ô nhập.
2. Excel YCTT: thêm cột *Trừ tạm ứng* sau *Cấn trừ tiền treo*.
3. MCP và Trợ lý lập nháp YCTT: không tự trừ; phản hồi nêu tạm ứng chưa dùng và liên kết phiếu. Tra công nợ không đổi. Chưa làm công cụ tạo PĐNTU.
4. Nhập Misa tạo YCTT rồi ghi đã chi, bỏ qua bước gửi duyệt: nếu đơn còn tạm ứng khớp thì báo lỗi dòng đó, không ghi chi.

## Tệp

`frontend/src/pages/PaymentRequestDetail.tsx`, `frontend/src/pages/PrintPaymentRequest.tsx`, `payment_request/export.py`, `agent_hub/draft_create.py`, `assistant/tools/payable_tool.py`, `import_tool/po_import.py`; bài kiểm tương ứng.

## Bài kiểm

`test_payment_request_export_cr525.py` cập nhật thứ tự cột; nháp MCP có cảnh báo; nhập Misa không trả hai lần. v1: typecheck không tăng quá 4 lỗi nền; xem tay chi tiết và bản in.

## Xong khi

Cùng một YCTT mở ở v1 và v2 cho cùng số còn chi và cùng bảng tạm ứng trên bản in.

## Rủi ro và quay lui

v1 lên chậm hơn API: không sao, trường mới là tùy chọn. Quay lui bằng cách gỡ riêng từng tệp.
