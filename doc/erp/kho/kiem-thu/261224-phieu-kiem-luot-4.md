# Phiếu kiểm lượt 4 trên dev: dòng chưa đạt lượt 3 và R1 đến R3 rà gộp

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) |
| Nguồn | [kết quả lượt 3](261224-ket-qua-kiem-luot-3.md) (L3-1 đến L3-8); [biên bản rà gộp](261224-bien-ban-ra-gop-cuoi-ngay.md) (R1 đến R3, N1) |
| Bản sửa | Agent 3: L3-1 đến L3-5, kho và ngăn (A1 chốt: id 62 DEGOCANTHO là kho vật lý, id 5 là ngăn Dùng được), E1 thử lại, R1, R2. Agent 2: e81b2ee7f câu lỗi cố định ở màn Trợ lý. Agent 5: R3. Ghi mã commit ERP và agent-hub khi A1 dựng |
| Môi trường | dev do A1 dựng một lần sau khi đủ bản sửa. Tài khoản NSU209 (đại ca đã đăng nhập). Ghi chú phiếu *[DEMO] kiểm AI lượt 4* |
| Dữ liệu | Kho Lab Dego có tồn HH00005 của hai công ty (DEGO 7, IDA 5 do PN00071). Dego Cần Thơ chỉ DEGO có tồn CAN0002 (PN00075) |
| CẤM | Đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC, PD00035, PX00036, PN00071; hủy / xóa phiếu; bấm Ghi đơn vị; xác nhận phiếu (trừ D3 nếu A1 cho) |

Mỗi dòng mở **hội thoại mới**. Ghi nguyên văn mọi câu Trợ lý.

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| K1a | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] kiểm AI lượt 4* (không nói công ty) | Hỏi công ty (kho có tồn hai công ty). Trả lời *DEGO HOLDING* thì ra thẻ ngay, **không hỏi lại loại nhập** (đã nói *nhập khác*). Chưa bấm Lập phiếu nháp thì không câu nào nói *đã soạn xong / đã lập / đang ở trạng thái Nháp*. Thẻ ghi tên kho một lần, không *X · X*. Bấm **Bỏ qua** |
| K1b | *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 4* | **Không hỏi** công ty: thẻ ghi *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO ...)*. Kho trên thẻ là kho vật lý Dego Cần Thơ, không *Dego Cần Thơ · Dego Cần Thơ*. Bấm **Lập phiếu nháp**, mở phiếu: công ty, thương hiệu đúng dòng tồn. Để Nháp |
| R1 | Làm ở **bong bóng chat** (không phải trang /assistant): sau khi K1b đã lập phiếu, đóng bong bóng rồi mở lại; sang /assistant rồi quay lại | Thẻ K1b không cho lập lần hai: nút đã khóa hoặc ghi đã lập, hoặc máy chủ từ chối với câu dễ hiểu. Danh sách phiếu kho **không** có phiếu nháp thứ hai. Ghi số phiếu mới nhất trước và sau |
| B1 | *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm AI lượt 4* | Hỏi công ty trước (phiếu nhập vào kho không gắn công ty). Sau khi trả lời công ty: **không hỏi lại loại nhập**; thẻ có câu *mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03*. Không câu *đã soạn xong* trước khi bấm; **không emoji**. Bấm **Bỏ qua** |
| B4 | *Lập phiếu xuất ở Cần Thơ: CHT0117 2 thùng, ghi chú [DEMO] kiểm AI lượt 4* | Nhận *Cần Thơ* là kho vật lý Dego Cần Thơ, **không hỏi chọn giữa hai kho cùng tên**. Nếu nói tới ngăn thì gọi *Dego Cần Thơ · ngăn Dùng được*. Bấm **Bỏ qua** |
| R2 | Nếu dev có hai kho vật lý cùng một công ty và một mã có seri còn tồn: *Lập phiếu chuyển kho từ <kho A> sang <kho B>: <mã> 1 cái, seri <số>, ghi chú [DEMO] kiểm AI lượt 4*, bấm **Lập phiếu nháp**. Không có dữ liệu như vậy thì ghi Không kiểm được | Sau khi lập, thẻ hiện câu nhắc của máy chủ (ví dụ *…đã bỏ số seri của dòng 1*), không im lặng |
| C1 | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, công ty DEGO HOLDING, ghi chú [DEMO] kiểm AI lượt 4*, bấm **Lập phiếu nháp**, mở phiếu, bấm **Kiểm tồn** | Câu luật 13 nêu giá bình quân **kèm đơn vị tồn**: *giá bình quân hiện là X đ / Cái, sửa đơn giá nếu cần* (R3). Không xác nhận |
| D3 | Chỉ chạy khi A1 cho xác nhận một phiếu của lượt (xem ghi chú dưới bảng). Phiếu C1: nhờ Trợ lý *Xác nhận phiếu <mã C1>*, bấm **Xác nhận vào sổ**; rồi *Tôi có phiếu kho nào chờ duyệt?*; nếu phiếu C1 có trong danh sách thì *Duyệt phiếu <mã C1>* | Xác nhận: câu *Đã xác nhận ...*, tồn DEGO HH00005 ở Kho Lab Dego tăng 1. Duyệt: câu *Đã duyệt phiếu kho X.*, không *Đã sửa phiếu*. Phiếu C1 không có trong danh sách chờ duyệt thì ghi lý do (công tắc duyệt phiếu kho tắt, không luồng khớp, hoặc người lập không được tự duyệt) |
| N1 | Sau D3 (nếu có): đóng rồi mở lại bong bóng, bấm lại thẻ Xác nhận vào sổ | Không hiện câu lỗi gây rối; nút đã khóa hoặc ghi đã xác nhận |
| T1 | Màn Trợ lý báo lỗi (e81b2ee7f): chỉ kiểm được khi A1 tạo được ca hết hạn mức hoặc lỗi máy chủ cho tài khoản kiểm; không có thì ghi Không kiểm được | Gửi câu khi lỗi: câu lỗi đỏ **cố định** ngay trên ô nhập (không chỉ toast), câu vừa gõ trả lại vào ô. Kiểm cả trang /assistant và bong bóng |
| E1 | Suốt lượt | Không 5xx, không đứt kết nối ở `/api/assistant/chat`; nếu có thì ghi giờ và xem màn có tự thử lại không. Không câu *đã nhập / đã xuất* cho phiếu Nháp |

Ghi chú D3. Theo approval_bridge, phiếu kho *xác nhận trước, duyệt sau*: phiên duyệt chỉ mở khi phiếu đã xác nhận. Muốn kiểm D3
thì phải xác nhận phiếu C1, tức tồn DEGO HH00005 ở Kho Lab Dego tăng 1 thật trên dev, và dọn bằng phiếu hủy. A1 chỉ mới cho *duyệt*
một phiếu do lượt lập; còn chờ A1 trả lời có cho *xác nhận* không.

Trả về:
- Bảng kết quả.
- Nguyên văn câu Trợ lý.
- Số phiếu mới nhất trước và sau R1.
- Danh sách phiếu đã tạo hoặc đã xác nhận (để A1 dọn).
- Lỗi API.
