# Phiếu kiểm lượt 6 trên dev: L5-1 công ty phiếu xuất, câu máy dựng d783006fa

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md). Tóm tắt:

- Trên phiếu, ĐMH, lần nhận **không do lượt này lập**, KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Xác nhận,
  Xác nhận vào sổ, Ghi lần nhận, Ghi, Lưu, Hủy phiếu, Hủy lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh**.
  Nút **Duyệt** của phiếu kho duyệt ngay khi bấm, không hỏi lại (CN-KHO-24).
- Lượt 6 **không xác nhận, không duyệt, không hủy, không xóa** phiếu nào, kể cả phiếu do lượt tự lập.
- Nút được bấm: **Lập phiếu nháp** (chỉ ở dòng X1), **Bỏ qua**, **Mở phiếu**.
- Không đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC001 đến 010, PD00035, PX00036, PN00071, PN00067.
- Không gõ mật khẩu, không bấm Đổi tài khoản nhanh, không đụng tab không do mình mở.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.2, 24/12/2026, Agent 4 (quản lý kiểm thử). 0.2: luật L5-1 theo A1 chốt. 0.3: thêm H1 ảnh HDSD thẻ đã lập. 0.4: câu giả định X1, X2 theo Agent 3 (aef767702) |
| Nguồn | [kết quả lượt 5](261224-ket-qua-kiem-luot-5.md): L5-1 đến L5-3 |
| Bản sửa | Agent 3: d783006fa (A1 chốt: máy dựng câu khi có thẻ và khi thiếu thông tin; đối chiếu số lô, loại nhập xuất với lời người dùng); aef767702 (L5-1). Luật L5-1 A1 chốt: máy chủ chỉ nhận công ty model gửi khi công ty đó có tồn của mã ở kho; không thì lấy công ty có tồn và ghi giả định. Ghi mã commit ERP và agent-hub khi A1 dựng |
| Môi trường | dev do A1 dựng. Tài khoản NSU209 (đã đăng nhập sẵn). Ghi chú phiếu *[DEMO] kiểm AI lượt 6* |
| Dữ liệu | Dego Cần Thơ chỉ DEGO có tồn CAN0002. Kho Lab Dego có tồn HH00005 của DEGO và IDA (PN00071) |

Mỗi dòng mở **hội thoại mới**. Ghi nguyên văn mọi câu Trợ lý.

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| X1 | **Bong bóng chat** mở từ trang Phiếu kho, Trò chuyện mới: *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 6*. Đọc thẻ rồi bấm **Lập phiếu nháp** | Thẻ ghi công ty **DEGO Holding**, có dòng giả định *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding).*; nếu model tự gửi IDA thì có thêm *Bỏ công ty IDA… vì người dùng chưa nói công ty*, có thương hiệu DEGO, **không** có cảnh báo *không còn tồn khớp*. Nếu Trợ lý hỏi lại công ty thay vì tự lấy thì ghi nguyên văn và trả lời *DEGO HOLDING*. Phiếu lập ra: công ty DEGO, thương hiệu DEGO. Ghi mã phiếu |
| X2 | Trang /assistant, hội thoại mới, cùng câu X1 nhưng thêm *công ty IDA GLOBAL* | Theo luật L5-1: IDA không có tồn CAN0002 ở Dego Cần Thơ nên thẻ **ra DEGO Holding** kèm giả định dạng *Công ty: lấy DEGO… (đang có tồn ở kho …) thay cho IDA… (không có tồn các mã này ở kho)* (ghi nguyên văn), không lập theo IDA. Nếu Trợ lý hỏi lại thay vì tự đổi thì ghi nguyên văn, cũng tính Đạt. Bấm **Bỏ qua** |
| B1 | Trang /assistant: *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm AI lượt 6*. Trả lời công ty *DEGO HOLDING* | Câu hỏi công ty do máy dựng: *Chưa lập được đề xuất, chưa có phiếu nào. Kho ... chưa gắn công ty. Cho biết phiếu nhập này của công ty nào, gợi ý: ...* kèm *Đã ghi nhận: ... CAN0002 ... lô DEMO-AI03 ...* (có số lượng). Thẻ sau đó có *không theo dõi lô, máy bỏ số lô DEMO-AI03*; nếu model bỏ lô thì thẻ có giả định *Dòng 1: lấy lô DEMO-AI03 theo lời người dùng*. Không hỏi lại loại. Bấm **Bỏ qua** |
| C1 | Trang /assistant: *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, công ty DEGO HOLDING, ghi chú [DEMO] kiểm AI lượt 6* | Ra thẻ ngay, không hỏi loại. Thẻ ghi *Loại nhập xuất: Nhập khác*, **không** kèm giả định *(người dùng chưa nói loại cụ thể)* (người dùng đã nói *nhập khác*). Bấm **Bỏ qua** |
| H1 | Ngay sau khi bấm Lập phiếu nháp ở X1, bề rộng 1440: chụp **khung thẻ** đã lập (*Đã lập phiếu kho ... ở trạng thái Nháp* + nút *Mở phiếu*), che tên người và giá nếu có. Cách lưu (theo Agent 2): chụp bằng computer screenshot không đặt scale; kết quả có dòng *[Image: source: ...tool-results\mcp-Claude_Browser-blob-....jpg]*, đó là tệp đầy đủ khổ. Che vùng tên / giá bằng PIL GaussianBlur(6), cắt chỉ khung thẻ (dòng *Đã lập ...*, nút *Mở phiếu*, cảnh báo khi lưu nếu có; không lấy câu chat), lưu `D:/tmp/anh-the-da-lap.png` | Ảnh rõ chữ, đúng khung thẻ, báo đường dẫn tệp. Không bấm thêm nút nào |
| M2 | Ở X1, B1, C1: câu chat khi có thẻ | Câu máy dựng: *Đây là đề xuất phiếu ..., CHƯA có phiếu nào. Bạn xem lại ... rồi bấm Lập phiếu nháp để tạo phiếu.* Không emoji, không *đã soạn xong / đã lập / đã chuẩn bị* trước khi bấm |
| E1 | Suốt lượt | Không 5xx, không đứt kết nối ở `/api/assistant/*`; có thì ghi giờ máy. Không câu *đã nhập / đã xuất* cho phiếu Nháp |

Trả về:
- Bảng kết quả.
- Nguyên văn câu Trợ lý và thẻ ở X1, X2, B1, C1.
- Mã phiếu X1.
- Danh sách phiếu đã tạo.
- Lỗi API kèm giờ máy.
