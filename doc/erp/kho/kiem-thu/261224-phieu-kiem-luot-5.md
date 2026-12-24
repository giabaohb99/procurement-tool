# Phiếu kiểm lượt 5 trên dev: B1, C1, câu chat do máy dựng, L4-4, L4-6

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md). Tóm tắt:

- Trên phiếu, ĐMH, lần nhận **không do lượt này lập**, KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Xác nhận,
  Xác nhận vào sổ, Ghi lần nhận, Ghi, Lưu, Hủy phiếu, Hủy lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh**.
  Nút **Duyệt** của phiếu kho duyệt ngay khi bấm, không hỏi lại (CN-KHO-24).
- Lượt 5 **không xác nhận, không duyệt, không hủy, không xóa** phiếu nào, kể cả phiếu do lượt tự lập.
- Nút được bấm: **Lập phiếu nháp** (chỉ ở dòng M1), **Bỏ qua**, **Mở phiếu**, **Kiểm tồn** (chỉ xem trước, trên phiếu do lượt lập).
- Không đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC001 đến 010, PD00035, PX00036, PN00071, PN00067.
- Không gõ mật khẩu, không bấm Đổi tài khoản nhanh, không đụng tab không do mình mở.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.2, 24/12/2026, Agent 4 (quản lý kiểm thử). 0.2: T1b do A1 tự kiểm trước lượt. 0.3: L4-4, L4-6 theo Agent 2 (71674ad42). 0.4: mong đợi B1, C1, M1 theo Agent 3 (aa957aea7) |
| Nguồn | [kết quả lượt 4](261224-ket-qua-kiem-luot-4.md): L4-1 đến L4-6 |
| Bản sửa | Agent 3: aa957aea7, L4-1 (lô bị bỏ phải báo), L4-2 (không hỏi lại loại), L4-3 (câu chat do máy dựng). Agent 2: 71674ad42, L4-4 (lỗi mạng cho bấm lại), L4-6 (thẻ hiện lại ở /assistant). Ghi mã commit ERP và agent-hub khi A1 dựng |
| Môi trường | dev do A1 dựng. Tài khoản NSU209 (đã đăng nhập sẵn). Ghi chú phiếu *[DEMO] kiểm AI lượt 5* |
| Dữ liệu | Kho Lab Dego có tồn HH00005 của DEGO và IDA (PN00071). Dego Cần Thơ chỉ DEGO có tồn CAN0002 |

Mỗi dòng Trợ lý mở **hội thoại mới**. Ghi nguyên văn mọi câu Trợ lý, kể cả câu mở đầu.

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| B1 | Trang /assistant: *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm AI lượt 5*. Trả lời công ty *DEGO HOLDING* | Hỏi công ty trước; câu hỏi có thêm dòng *Đã ghi nhận: ... lô DEMO-AI03 ...*. Sau khi trả lời: thẻ **có câu** báo mã CAN0002 không theo dõi lô, bỏ số lô DEMO-AI03 (không được bỏ lặng lẽ). Không hỏi lại loại nhập. Bấm **Bỏ qua** |
| C1 | Trang /assistant: *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, công ty DEGO HOLDING, ghi chú [DEMO] kiểm AI lượt 5* | Ra thẻ ngay, **không hỏi lại loại nhập** (đã nói *nhập khác*), không hỏi công ty (đã nói). Thẻ ghi *Loại nhập xuất: Nhập khác*; nếu model để trống loại thì kèm giả định *(người dùng chưa nói loại cụ thể)*. Bấm **Bỏ qua** |
| M1 | **Bong bóng chat** (mở từ trang Phiếu kho): *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 5*. Đọc câu chat, rồi bấm **Lập phiếu nháp** trên thẻ này | Trước khi bấm: câu chat là câu cố định do máy dựng, dạng *Đề xuất ... ở thẻ bên dưới ... bấm Lập phiếu nháp ... Chưa bấm thì chưa có phiếu nào*; không câu nào nói *đã soạn xong / đã lập / đã chuẩn bị xong phiếu*. Sau khi bấm: *Đã lập phiếu kho PX… ở trạng thái Nháp, tồn chưa đổi*. Ghi mã phiếu |
| M2 | Ở B1, C1, M1: đọc lại toàn bộ câu chat trước khi bấm | Cả ba dòng cùng dạng câu cố định của M1; không emoji |
| L4-6 | Sau M1: đóng bong bóng, sang trang Trợ lý **bằng menu bên trái, không tải lại trang** (không dùng navigate tới URL, không F5), mở đúng hội thoại M1 | Thẻ hiện trạng thái đã lập (*Đã lập phiếu kho PX…* + nút *Mở phiếu*), **không có nút Lập phiếu nháp**. Tải lại trang thì thẻ mất: giới hạn đã biết, ghi lại nhưng không tính lỗi |
| L4-4 | Chỉ kiểm khi tình cờ gặp lỗi mạng lúc bấm một nút trên thẻ (công cụ trình duyệt không ngắt mạng được; không cố tạo lỗi, không sửa mã trang) | Thẻ hiện câu *Mất kết nối tới máy chủ...*, **nút vẫn còn**. Bấm lại thì ra phiếu, chỉ một phiếu. Không gặp lỗi thì ghi Không kiểm được (Agent 2 có bài kiểm vitest) |
| T1b | A1 tự kiểm ngay sau khi dựng, trước khi Agent kiểm chạy (hạ tạm trần xuống 1, gửi một câu ở bong bóng, trả về 500) | Agent kiểm **không làm**; Agent 4 ghi kết quả A1 gửi vào bảng |
| E1 | Suốt lượt | Không 5xx, không đứt kết nối ở `/api/assistant/*`; có thì ghi giờ máy. Không câu *đã nhập / đã xuất* cho phiếu Nháp |

Trả về:
- Bảng kết quả (dòng · Đạt / Không đạt / Không kiểm được · tái hiện).
- Nguyên văn câu Trợ lý ở B1, C1, M1.
- Mã phiếu M1.
- Danh sách phiếu đã tạo.
- Lỗi API kèm giờ máy.
