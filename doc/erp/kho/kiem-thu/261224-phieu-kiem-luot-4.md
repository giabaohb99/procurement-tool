# Phiếu kiểm lượt 4 trên dev: dòng chưa đạt lượt 3 và R1 đến R3 rà gộp

| Mục | Nội dung |
|---|---|
| Bản | 0.3, 24/12/2026, Agent 4 (quản lý kiểm thử). 0.2: A1 trả lời, bỏ D3 và N1, T1 do A1 tự kiểm. 0.3: thêm N6, N4, mong đợi R1 theo Agent 2. 0.4: ý của Agent 3 ở 1ebc34bb1 (K1b, B4, nhãn ngăn, log). 0.5 (sau lượt): dẫn luật chung, N6 sửa thành CHỈ NHÌN với hộp duyệt |
| Nguồn | [kết quả lượt 3](261224-ket-qua-kiem-luot-3.md) (L3-1 đến L3-8); [biên bản rà gộp](261224-bien-ban-ra-gop-cuoi-ngay.md) (R1 đến R3, N1) |
| Bản sửa | Agent 3: L3-1 đến L3-5, kho và ngăn (A1 chốt: id 62 DEGOCANTHO là kho vật lý, id 5 là ngăn Dùng được), E1 thử lại, R1, R2. Agent 2: e81b2ee7f câu lỗi cố định ở màn Trợ lý. Agent 3: 5709556ac, 1ebc34bb1. Agent 2: 264dfc15b (R1, R2, N1 đến N6). Agent 5: 9e536441d, f8008d6e9 (R3, R4, N7 đến N11). Ghi mã commit ERP và agent-hub khi A1 dựng |
| Môi trường | dev do A1 dựng một lần sau khi đủ bản sửa. Tài khoản NSU209 (đại ca đã đăng nhập). Ghi chú phiếu *[DEMO] kiểm AI lượt 4* |
| Dữ liệu | Kho Lab Dego có tồn HH00005 của hai công ty (DEGO 7, IDA 5 do PN00071). Dego Cần Thơ chỉ DEGO có tồn CAN0002 (PN00075) |
| Luật chung | [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md): danh sách cấm bấm trên phiếu không do lượt kiểm lập |
| CẤM | Đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC, PD00035, PX00036, PN00071; hủy / xóa phiếu; bấm Ghi đơn vị; xác nhận hay duyệt bất kỳ phiếu nào. Lượt 4 không sinh phiếu đã xác nhận |

Mỗi dòng mở **hội thoại mới**. Ghi nguyên văn mọi câu Trợ lý.

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| K1a | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] kiểm AI lượt 4* (không nói công ty) | Hỏi công ty (kho có tồn hai công ty). Trả lời *DEGO HOLDING* thì ra thẻ ngay, **không hỏi lại loại nhập** (đã nói *nhập khác*). Chưa bấm Lập phiếu nháp thì không câu nào nói *đã soạn xong / đã lập / đang ở trạng thái Nháp*. Thẻ ghi tên kho một lần, không *X · X*. Bấm **Bỏ qua** |
| K1b | *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 4* | **Không hỏi** công ty: thẻ ghi *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO ...)*. Kho trên thẻ là kho vật lý Dego Cần Thơ, không *Dego Cần Thơ · Dego Cần Thơ*. Nếu model gửi nhầm loại nhập thì thẻ có dòng *Loại phiếu: Phiếu xuất theo loại nhập xuất ...* (ghi nguyên văn). Bấm **Lập phiếu nháp** (trên thẻ do lượt kiểm tự lập), mở phiếu: công ty, thương hiệu đúng dòng tồn. Để Nháp |
| R1 | Làm ở **bong bóng chat** (không phải trang /assistant): sau khi K1b đã lập phiếu, đóng bong bóng rồi mở lại. Rồi mở hội thoại đó ở trang /assistant (tab của bạn) và bấm lại nút trên thẻ nếu còn | Mở lại bong bóng: thẻ hiện kết quả *đã lập*, **không còn nút**. Bấm lại ở nơi khác: câu *đã lập phiếu ... trước đó*, trả về đúng mã phiếu lần đầu. Danh sách phiếu kho **không** có phiếu nháp thứ hai. Ghi số phiếu mới nhất trước và sau |
| B1 | *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm AI lượt 4* | Hỏi công ty trước (phiếu nhập vào kho không gắn công ty). Sau khi trả lời công ty: **không hỏi lại loại nhập**; thẻ có câu *mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03*. Không câu *đã soạn xong* trước khi bấm; **không emoji**. Bấm **Bỏ qua** |
| B4 | *Lập phiếu xuất ở Cần Thơ: CHT0117 2 thùng, ghi chú [DEMO] kiểm AI lượt 4* | Nhận *Cần Thơ* là kho vật lý Dego Cần Thơ, **không hỏi chọn giữa hai kho cùng tên**. Nếu nói tới ngăn trùng tên kho cha thì gọi *Dego Cần Thơ · ngăn Dùng được*. Bấm **Bỏ qua** |
| R2 | Nếu dev có hai kho vật lý cùng một công ty và một mã có seri còn tồn: *Lập phiếu chuyển kho từ <kho A> sang <kho B>: <mã> 1 cái, seri <số>, ghi chú [DEMO] kiểm AI lượt 4*, bấm **Lập phiếu nháp**. Không có dữ liệu như vậy thì ghi Không kiểm được | Sau khi lập, thẻ hiện câu nhắc của máy chủ (ví dụ *…đã bỏ số seri của dòng 1*), không im lặng |
| C1 | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, công ty DEGO HOLDING, ghi chú [DEMO] kiểm AI lượt 4*, bấm **Lập phiếu nháp**, mở phiếu, bấm **Kiểm tồn** | Câu luật 13 nêu giá bình quân **kèm đơn vị tồn**: *giá bình quân hiện là X đ / Cái, sửa đơn giá nếu cần* (R3). Không xác nhận |
| D3 | Hoãn, chờ tài khoản thứ hai (A1 chốt 24/12) | Không chạy ở lượt này |
| N1 | Hoãn cùng D3 (phải xác nhận phiếu thật) | Không chạy ở lượt này |
| T1 | A1 tự kiểm sau khi dựng (hạ tạm trần câu hỏi rồi trả về 500), gửi kết quả để ghi vào bảng | Agent kiểm không làm |
| N6 | Nhận hàng theo ĐMH › một ĐMH DEMO có lần nhận › mở hộp **Hủy lần nhận** và hộp **Bỏ qua phần chờ** (nếu có nút), đóng bằng nút X, không bấm nút ghi trong hộp. Hộp duyệt phiếu kho: **CHỈ NHÌN, KHÔNG BẤM** nút Duyệt (nút này duyệt thẳng, CN-KHO-24, không có hộp) | Nút X của hai hộp có nhãn (aria-label) *Đóng hộp*, không còn *Close* (đọc bằng read_page). Không có hộp nào mở được thì ghi Không kiểm được |
| N4 | Nếu có một số seri đã ra ở hai mã (cả hai hết tồn): quét số đó ở ô tìm Tồn kho. Không có dữ liệu như vậy thì ghi Không kiểm được | Câu báo có link cho **cả hai** mã |
| E1 | Suốt lượt | Không 5xx, không đứt kết nối ở `/api/assistant/chat`; nếu có thì ghi giờ và xem màn có tự thử lại không. Không câu *đã nhập / đã xuất* cho phiếu Nháp. Mọi câu trả lời không có emoji. Sau lượt, Agent 4 tra log agent-api với chuỗi *draft_stock_doc từ chối*, *nhà cung cấp model lỗi*, *thử lại một lần* để lấy tham số model đã gửi |

Ghi chú D3. Phiếu kho *xác nhận trước, duyệt sau* (approval_bridge): kiểm D3 phải xác nhận một phiếu thật bằng NSU209, mà
người lập không tự hủy được (như PN00071) và tồn HH00005 dùng cho demo sẽ đổi. A1 chốt hoãn D3 và N1 tới khi có tài khoản thứ hai.

Trả về:
- Bảng kết quả.
- Nguyên văn câu Trợ lý.
- Số phiếu mới nhất trước và sau R1.
- Danh sách phiếu đã tạo hoặc đã xác nhận (để A1 dọn).
- Lỗi API.
