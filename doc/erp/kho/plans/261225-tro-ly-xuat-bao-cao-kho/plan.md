# Trợ lý xuất Excel báo cáo Kho (`export_stock_report`)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | Agent 3 (A1 duyệt đề xuất 25/12) | Đã lập trình cùng lúc với plan (việc cỡ vừa), chờ Agent 4 rà | bao-CR-810 |

## 1. Mục đích

Người dùng gõ *Xuất Excel tồn kho Dego Cần Thơ* thì Trợ lý phải đưa được tệp, đúng số liệu người đó được xem. Không phải trả lời
rỗng, cũng không phải bảo người dùng tự vào màn.

Gốc rễ lượt kiểm 8 L8-3 (đọc DB `agent_hub` trên dev, chỉ đọc):
- Tin 400 và 402 do `gemini-3.5-flash-lite` trả, đầu ra 1.578 và 1.577 token, nội dung rỗng.
- Lượt rơi vào nhóm `general`, trần đầu ra 1.536 token.
- `export_excel_file` bắt model chép từng dòng số liệu vào tham số. Tồn cả một kho thì dài, lời gọi bị cắt giữa chừng, công cụ không
  chạy được, câu trả lời rỗng. Ca giống duoc-CR-904 (`draft_product_batch`).

Câu dự phòng ở 5cf344496 chỉ che triệu chứng. Plan này sửa gốc.

## 2. Đã có, dùng lại

| Thứ | Ở đâu | Dùng thế nào |
|---|---|---|
| Đường xuất Excel mọi mẫu KB | `GET /api/stock/reports/{code}/export` (`stock/report_controller.py`) | Công cụ gọi CHÍNH hàm route trong tiến trình (`route_call`), không viết lại quyền `stock.export`, phạm vi pháp nhân, che cột tiền theo `stock_value.read`, khối chữ đầu tệp, dòng Tổng, nhật ký |
| Số dòng, kiểm ô lọc | `GET /api/stock/reports/{code}` | Gọi với `page_size=1` để lấy `total`; ô bắt buộc trống, ngày sai trả 400 của route |
| Bộ lọc ghi bằng tên | `_export_header` | Lấy dòng Kỳ và Bộ lọc của khối chữ đầu tệp làm câu trả lời |
| Tìm kho theo tên | `stock_draft_tool._find_warehouse` | Thêm tham số `allow` để xét phạm vi XEM thay cho phạm vi lập phiếu |
| Tệp của người hỏi | `export_tool._store_report_file`, `GET /api/assistant/files/{id}/download` | StoredFile `created_by` = người hỏi, khóa trong `assistant-report/`; người khác mở link ra 404 |
| Nút Tải báo cáo | `frontend-v2/.../reply-offers.ts` `EXPORT_TOOLS` | Thêm tên công cụ mới (Agent 2) |

## 3. Hợp đồng công cụ

Tên `export_stock_report`, chạy phía ERP (không nằm trong `erp.LOCAL_TOOL_MODULES`).

| Tham số | Áp cho | Ghi chú |
|---|---|---|
| `report` (bắt buộc) | | `KB03`, `KB05`, `KB06`, `KB08`, `KB16` (A1 chốt đợt 1). Mẫu khác trả lỗi kèm đường màn |
| `warehouse` | KB03, KB05, KB06, KB16 | Mã hoặc tên. Tên trùng nhiều kho thì hỏi lại. Kho ngoài phạm vi xem trả CÙNG câu với kho không có |
| `company` | KB03, KB05, KB08, KB16 | Mã, tên ngắn hoặc tên |
| `product_code` | KB03, KB05, KB06, KB08 | Mã đúng, hoặc một phần tên; nhiều mã khớp thì hỏi lại |
| `brand` | KB03, KB05, KB06, KB08 | Mã hoặc tên; `none` là hàng chưa có thương hiệu |
| `supplier` | KB06, KB08 | Mã hoặc tên. Người không có `supplier.read` chỉ thấy mã trong câu hỏi lại |
| `item_group` | KB03, KB05, KB06, KB16 | Phân loại hàng; máy đổi chữ gõ ra đúng một giá trị đang có, trùng nhiều thì hỏi lại (rà R2) |
| `lot_no` | KB05 | Số lô (rà R2) |
| `date_from`, `date_to` | KB03 (KB16 chỉ `date_to`) | KB03 không nêu kỳ: từ đầu tháng tới hôm nay; chỉ nêu `date_to` thì từ đầu tháng tới ngày đó (rà R4). Kèm câu giả định |
| `expiring_days`, `expired`, `include_no_lot` | KB05 | |
| `only_need` | KB06 | |
| `group_by` | KB03, KB08 | Giá trị lạ thì hỏi lại, liệt kê lựa chọn |

Tham số không áp cho báo cáo đã chọn thì bỏ qua và ghi vào `note` để Trợ lý nói ra.

Kết quả thành công: khối `file` như `export_excel_file`, kèm `report`, `title`, `rows` (số dòng), `filters` (kỳ, bộ lọc ghi bằng
tên), `assumptions`, `screen` (đường màn báo cáo với cùng bộ lọc), `note` dặn Trợ lý nêu báo cáo, bộ lọc, số dòng. `rows` đọc từ vùng
lọc tự động của tệp route vừa dựng, nên chỉ dựng báo cáo một lần (rà R3); không đọc được mới gọi route xem để lấy tổng.

Trần dòng: route không cắt tệp mà từ chối 400 khi vượt trần. Công cụ trả lại đúng câu đó (*lọc hẹp lại*), không có tệp cắt dở.

Thiếu quyền:
- Không có `stock.export`: `denied`, kèm đường màn.
- KB16 mà không có `stock_value.read`: `denied`.
- Không có `stock_value.read` ở mẫu khác: tệp không có cột tiền (do route), `note` nói rõ.

## 4. Khai báo theo skill `them-cong-cu-mcp`

- Sổ Trợ lý: `_active_specs` (116 công cụ).
- Cổng MCP: không vào `READ_TOOLS` (sinh tệp nên tính là ghi, khóa chỉ đọc không thấy), như hai công cụ xuất tệp hiện có.
- Nhóm G7 `export` (mặc định tắt), cùng `export_report_file` và `export_excel_file` (A1 chốt).
- `tool_router` nhóm `export`, `intent_ledger.TOOL_SUB` = `EXPORT_FILE`.
- Mô tả `export_excel_file` thêm câu: báo cáo Kho dùng `export_stock_report`.
- Bảng canh cửa: `TOOL_DANH_MUC` (test_assistant_pham_vi_doc), `E2_CUA_GAC_CUA_TUNG_TOOL`.

## 5. Nâng trần chữ khi có `export_excel_file`

`assistant/service.py` `WIDE_CALL_TOOLS` = `draft_product_batch` và `export_excel_file`. Lượt có một trong hai công cụ này thì trần
đầu ra nâng lên mức `document` (8.192 token).

Lý do: cả hai bắt model viết cả bảng vào lời gọi. Đo dev 25/12: 1.578 token đầu ra là bị cắt ở trần 1.536.

Trần chỉ là mức tối đa, lượt ngắn không tốn thêm.

## 6. Bài kiểm (`test/backend/test_tro_ly_xuat_bao_cao_kho_cr810.py`)

1. Tệp khớp tệp của đường web với cùng bộ lọc (bắt buộc): KB03 lọc kho, và KB03 không lọc kho. So mọi ô, bỏ dòng *Giờ xuất*.
2. Thiếu `stock.export` thì `denied`. KB16 mà không có quyền giá trị thì `denied`. Không có quyền giá trị: tệp vẫn khớp web, không có
   cột tiền.
3. Kho ngoài phạm vi (người chỉ xem công ty A hỏi kho chỉ có hàng công ty B) trả cùng câu với kho không có, theo mã và theo tên.
4. Tên mã trùng thì hỏi lại; KB03 không nêu kỳ có câu giả định; tham số không áp được nêu trong `note`; `group_by` lạ thì hỏi lại;
   mẫu ngoài danh sách bị từ chối.
5. Tệp chỉ người hỏi tải được: chủ tải 200, người khác 404.
6. Khai báo: tính là công cụ ghi ở MCP, đúng một nhóm G7 `export`, có `TOOL_SUB`, câu thật lọt nhóm `export` của bộ lọc công cụ.

## 7. Việc để sau

- Mẫu khác (KB02, KB07, KB12–KB15): thêm mã vào `REPORTS` và một dòng bài kiểm.
- Bot Telegram đang gác: chưa gửi tệp này vào chat bot (bot chỉ gửi tệp của `export_report_file`).
- Tiến độ đơn hàng, giá vốn (ý F4 tài liệu 30): ngoài Kho.
- Bài HDSD Trợ lý Kho: Agent 6 thêm một mục ngắn.
