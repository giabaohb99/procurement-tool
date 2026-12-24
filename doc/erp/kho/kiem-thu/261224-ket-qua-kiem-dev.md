# Kết quả kiểm trên dev 24/12: Mã chưa có đơn vị, công cụ AI Kho

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026, Agent 4 (quản lý kiểm thử), hai Agent kiểm chạy song song |
| Dev | máy chủ 5c146f647, giao diện 2.35.0, agent-hub 64228eaf0 (chưa có các commit sau 5c146f647) |
| Phiếu | [Mã chưa có đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/phieu-kiem.md), [công cụ AI Kho](../plans/261223-cong-cu-ai-kho/phieu-kiem.md) |

## 1. Lỗi chặn

| # | Ở đâu | Lỗi | Tái hiện | Chủ khu |
|---|---|---|---|---|
| C1 | Trợ lý web, mọi nút ghi: Lập phiếu nháp, Xác nhận duyệt (chắc cả Xác nhận vào sổ) | `POST /api/assistant/confirm-update` trả 500. Mã sự cố 535D82EA, F83020B9, 9187807F, E4B23BCB. Log `agent-hub-agent-api-1` (`AGENT_MODE=service`, DB `agent_hub`): `Table 'agent_hub.tab_employee' doesn't exist` (đường `update_tool.confirm_update` → `stock_draft_tool.confirm_stock_draft` → `build` → `_company`), `Table 'agent_hub.tab_stock_doc' doesn't exist` (`approval_action_tool.confirm_approval` → `_find` → `stock_doc_tool.find_stock_docs`). Bước xem trước chạy, chỉ bước bấm hỏng | Trợ lý: câu B1 của phiếu, chọn Nhập khác, bấm Lập phiếu nháp | ai-mcp (người viết công cụ AI Kho) |

Nhận định: ERP chuyển tiếp `/api/assistant/confirm-update` sang dịch vụ AI (`assistant/controller.py`, `ERP_LOCAL_PATHS` không có đường này). Ở đó route gọi thẳng `confirm_update(db, ...)` trên DB của bot. Đường đúng theo ghi chú ai-CR-151 ở `agent_hub/erp.py` là đi qua cổng B (`erp.confirm_proposal`). Bài kiểm chạy ở chế độ nhúng nên không bắt được. Không có dữ liệu ghi dở: phiếu mới nhất vẫn PX00070, PN00069 vẫn ở chặng 1, tồn HH00005 ở Kho Lab Dego vẫn 7.

## 2. Mã chưa có đơn vị: 27 dòng, 26 Đạt, 1 Không kiểm được (B5)

Mọi dòng A1 đến G2 Đạt; B5 không có mã chữ ĐVT lạ để thử. Đã ghi đơn vị **Cái** cho ba mã thật: CAN0003, CAN0027, CAN0028. Dòng đếm trước *6.414 (2.664 · 34 · 3.716)*, sau *6.411 (2.661 · 34 · 3.716)*. Xuất / nhập Excel chưa kiểm.

| # | Lỗi nhỏ | Chủ khu |
|---|---|---|
| U1 | Ô lọc *Phân loại hàng* lấy từ `/api/item-groups` (73 tên), thiếu các tên đang có trong bảng (Bao, Can, Chai, Bồn, ICARE). Gõ `?item_group=Bao` thì máy chủ lọc đúng 15 mã | máy chủ gợi ý đơn vị + giao diện |
| U2 | CHT0169 rơi vào *Nhiều đơn vị* vì chữ *Cá́i* (thừa dấu Unicode) bị tính là đơn vị riêng. Nên chuẩn hóa Unicode (NFC, bỏ dấu kép) trước khi gom | máy chủ gợi ý đơn vị |
| U3 | Một lần mua bị đếm hai lần, từ *Lịch sử mua cũ* và *Sổ Misa* (BAO0012: cùng ngày 15/03/2025, 200 Cái, NCC Nam Hà, ghi *2 lần mua*; BAO0009 ghi 4, thật 2). Gợi ý không sai, số lần bị thổi | máy chủ gợi ý đơn vị |
| U4 | Ở 1440 cột Mã rộng 110px, mã dài bị cắt. *1 lần mua đều ghi Cái* đọc gượng. Lúc tải nhảy bố cục (đầu bảng có cột *ID*, hai ô lọc hiện muộn). Popup có chữ *Close* | giao diện |
| U5 | Ở 1024 chỉ thấy khoảng 2 dòng bảng vì thanh công cụ và ô lọc cao | giao diện |
| U6 | Phiếu kiểm A1, A4 lệch màn: *Chi tiết một mã* là mục ẩn; cột tên *Phân loại hàng*. Sửa phiếu, không phải lỗi màn | Agent 4 |

## 3. Công cụ AI Kho: 29 dòng, 12 Đạt, 6 Không đạt (5 do C1), 1 Không đạt nhỏ, 10 Không kiểm được (do C1)

| # | Kết quả | Ghi chú |
|---|---|---|
| A1 đến A4 | Đạt | Link đúng `/inventory/items/HH00005?serial=DEMO-IT004`; A3 *Đã ra khỏi kho, PX00070*; A4 không bịa |
| A5 | Đạt, lỗi nhỏ | 247 Cái = Kho Dr. Xanh 240 + Kho Lab Dego 7, khớp màn. Câu trả lời lộ *(track_lot: false)* |
| B1 | Không đạt nhỏ | Thẻ đúng, nhưng (1) ghi chú thẻ *Nhập khác (kiểm AI)* khác lời người dùng *[DEMO] kiểm AI*; (2) thẻ không hiện ngày sản xuất, hạn dùng của lô mới; (3) *Công ty: lấy công ty của bạn (IDA Global)* trong khi Kho Lab Dego thuộc DEGO HOLDING |
| B2, B5, B7 | Không đạt (C1) | Sau 500 nút Lập phiếu nháp biến mất, không ra phiếu thừa |
| B4 | Đạt, lỗi nhỏ | *200 Cái (2 Thùng × 100)*, k = 100 khớp PN00064. Lần đầu Trợ lý báo không thấy kho *Cần Thơ* (tự cắt tên) |
| B5b | Không đạt | Không ra thẻ (đúng), nhưng Trợ lý nói *Em đã soạn nháp Phiếu xuất kho … 1 Thùng*, không nói mã chưa có quy cách Thùng |
| B6, B8 | Đạt | |
| C1 đến C4, B3 | Không kiểm được | Không có phiếu Nháp do C1. Tải lại trang thì thẻ cũ biến mất, nên C4 cần cách khác |
| C5 | Đạt | Thử bằng PN00069: báo không thấy phiếu nháp, không ra thẻ |
| D1 | Đạt, lỗi nhỏ | Báo *38 phiếu chờ (hiển thị 20)* nhưng chỉ liệt kê 10 |
| D2 | Đạt | Thẻ duyệt PN00069 chặng 1 đủ thông tin |
| D3 | Không đạt (C1) | Sau 500 nút Xác nhận duyệt vẫn bấm được (khác thẻ lập phiếu) |
| E1 | Không đạt (C1) | Thẻ ở 1440 và 1024 không tràn; ở 1024 thẻ chiếm gần hết khung chat (còn khoảng 150px đọc tin) |
| E2 | Đạt | Không câu nào nói *đã nhập / đã xuất* |

Câu cần chủ dự án chốt: công ty của phiếu do Trợ lý lập lấy theo công ty người dùng (IDA Global) hay theo công ty của kho (DEGO HOLDING).

## 4. Việc kế

1. Sửa C1, dựng lại agent-hub dev, kiểm lại B2, B3, B5, B7, C1 đến C4, D3.
2. A1 dựng erp-v2 mới nhất lên dev, rồi kiểm [phiếu lỗi nhỏ A3](261224-phieu-kiem-loi-nho-a3.md) và các dòng màn Mã chưa có đơn vị có mã đổi (thứ tự dòng, câu hộp xác nhận).
3. Xuất / nhập Excel màn Mã chưa có đơn vị: chủ dự án đã cho tải tệp từ dev, kiểm ở lượt sau.
