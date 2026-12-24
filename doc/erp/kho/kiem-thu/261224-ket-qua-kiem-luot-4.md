# Kết quả kiểm dev lượt 4 (24/12/2026)

Phiếu kiểm: [261224-phieu-kiem-luot-4.md](261224-phieu-kiem-luot-4.md) bản 0.4.
Bản dev: ERP 1ebc34bb1 (build 15:29), agent-hub 97cb483c6. Người kiểm: một agent kiểm thử, dùng trình duyệt trong ứng dụng, tài khoản NSU209.
T1 (câu lỗi cố định ở trang /assistant) do A1 tự kiểm: Đạt.

## 0. Sự cố trong lượt

Lúc 15:51, ở dòng N6, agent kiểm bấm nút **Duyệt** trên chi tiết PN00067 (`/inventory/docs/67`), tưởng nút đó mở hộp duyệt.
Nút không mở hộp nào mà gọi thẳng `POST /api/approvals/65917/approve` → 200. Kết quả: PN00067 (Nhập mua, Dego Cần Thơ, DEGO, ĐMH DEMO-DMH-NM03)
đã được duyệt chặng 1 bằng NSU209 và đang chờ chặng 2 (Trưởng bộ phận).

- **Nguyên nhân:** dòng N6 của phiếu kiểm viết *mở hộp duyệt*, trong khi người viết phiếu chưa đối chiếu màn thật. Lỗi ở phiếu kiểm.
- **Đã báo:** A1 ngay lúc phát hiện. **A1 quyết để nguyên**, không đưa về chặng 1: PN00067 là phiếu chạy thử của đơn thử
  DEMO-DMH-NM03 (lập 23/12 thay PN00065), không thuộc nhóm để dành cho demo. Duyệt chặng không đổi tồn. Không ai bấm gì thêm.
- **Lượt duyệt:** id 65917, 15:51, tài khoản NSU209.
- **Bài học:** phiếu kiểm không được bảo bấm một nút mà chưa biết chắc nút đó chỉ mở hộp. Đã thêm
  [luật chung cho mọi phiếu kiểm](00-luat-chung-phieu-kiem.md) với danh sách cấm bấm và cách viết dòng có nút ghi.

## 1. Bảng kết quả

| Dòng | Kết quả | Ghi chú / tái hiện | Chủ |
|---|---|---|---|
| K1a | Đạt | Hỏi công ty. Trả lời DEGO HOLDING thì ra thẻ ngay, không hỏi lại loại, không có câu *đã soạn xong*, thẻ ghi tên kho một lần | |
| K1b | Đạt | Làm ở bong bóng chat. Không hỏi công ty; thẻ có *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding).* Đã lập PX00079: DEGO, thương hiệu DEGO, không lô, số 1 | |
| R1 | Đạt | Đóng rồi mở lại bong bóng: thẻ chỉ còn *Đã lập phiếu kho PX00079 ở trạng thái Nháp, tồn chưa đổi* và nút *Mở phiếu*. Không có phiếu nháp thứ hai (trước R1 phiếu mới nhất là PN00075, sau R1 là PX00079). Phụ: mở cùng hội thoại ở /assistant thì không hiện thẻ, kể cả dòng kết quả *Đã lập* | Agent 2 (phụ) |
| B1 | **Không đạt** | Hỏi công ty trước; sau khi trả lời không hỏi lại loại, không emoji. Nhưng thẻ **không có câu** *mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03*: lô DEMO-AI03 bị bỏ lặng lẽ. Log agent-api không có dòng *draft_stock_doc từ chối*, nên nhiều khả năng model không gửi lô lên công cụ. Câu chat dùng *Em đã lập đề xuất* trước khi bấm | Agent 3 |
| B4 | Đạt | Nhận *Cần Thơ* là kho vật lý Dego Cần Thơ, không hỏi chọn giữa hai kho, không hỏi lại loại. Thẻ 200 Cái (2 Thùng × 100), thương hiệu DEGO, công ty tự lấy | |
| R2 | Đạt | Chuyển kho Kho Lab Dego → Dego Cần Thơ, HH00005 1 cái, seri DEMO-IT004. Đã lập PC00080. Thẻ hiện câu của máy chủ: *Chuyển giữa hai kho vật lý đi hai bước chưa ghi số seri: đã bỏ số seri của dòng 1*. Phụ: câu chat mở đầu *Tôi đã soạn xong đề xuất* | |
| C1 | Đạt phần R3, **kèm lỗi** | PN00081, bấm Kiểm tồn ra *giá bình quân hiện là 63.158 đ / Cái, sửa đơn giá nếu cần* (R3 đạt). Nhưng người dùng đã nói *phiếu nhập khác* mà Trợ lý vẫn hỏi lại loại nhập (L3-1 còn ở câu có ghi công ty sẵn) | Agent 3 |
| N6 | Đạt một phần | Hộp *Hủy lần nhận* (DEMO-DMH-NM03): nút X có nhãn ẩn *Đóng hộp*. Hộp *Bỏ qua phần chờ*: ĐMH này không có nút. Hộp duyệt phiếu kho: không có hộp, nút Duyệt duyệt thẳng (mục 0) | Agent 2 (xem mục 2) |
| N4 | Không kiểm được | Không có dữ liệu một seri đã ra ở hai mã | |
| T1b | Không kiểm được | Không gặp lỗi khi gửi câu ở bong bóng | |
| E1 | **Không đạt** | Không có 5xx ở `/api/assistant/chat`, không emoji, không câu *đã nhập / đã xuất* cho phiếu Nháp. Còn hai lỗi: (a) khoảng 15:41 một lần `POST /api/assistant/confirm-update` → `net::ERR_CONNECTION_CLOSED`; log ERP không có lượt gọi này (chỉ ba lượt 200 ứng với ba phiếu), nên kết nối đứt trước khi tới ERP (nginx / Cloudflare). Màn chỉ hiện *Network Error Hỏi lại Trợ lý để có đề xuất mới.* rồi để lại nút Bỏ qua, không tự thử lại. (b) Model vẫn nói *đã soạn xong / đã lập đề xuất* trước khi bấm (R2, B1) | Agent 3, A1 |
| D3, N1 | Hoãn | Chờ tài khoản thứ hai | |

## 2. Lỗi gửi chủ khu

| Mã | Lỗi | Chủ |
|---|---|---|
| L4-1 | B1: lô người dùng gõ bị bỏ lặng lẽ, thẻ không có câu báo mã không theo dõi lô (lượt 3 có câu này) | Agent 3 |
| L4-2 | Vẫn hỏi lại loại nhập khi người dùng nói *phiếu nhập khác* kèm công ty (C1) | Agent 3 |
| L4-3 | Model nói *đã soạn xong đề xuất* / *đã lập đề xuất* trước khi bấm (R2, B1). Lời model, chỉ giảm được | Agent 3 |
| L4-4 | Bấm Lập phiếu nháp gặp đứt kết nối: thẻ hiện *Network Error*, khuyên hỏi lại Trợ lý dù mã ký vẫn còn hiệu lực. Nên cho bấm lại ngay (thẻ đã dùng một lần nên bấm lại an toàn) | Agent 2 |
| L4-5 | Nút **Duyệt** trên chi tiết phiếu kho duyệt thẳng, không hộp xác nhận. Đây là quyết định cũ của chủ dự án (CN-KHO-24, duyệt một lần bấm): **không sửa**, chỉ ghi chú cho Agent 2 cân nhắc và ghi vào luật chung phiếu kiểm | Agent 2 (ghi chú) |
| L4-6 | /assistant không hiện thẻ (kể cả dòng kết quả *Đã lập*) khi mở lại hội thoại đã lập phiếu ở bong bóng | Agent 2 (phụ) |

## 3. Nguyên văn câu Trợ lý (cho bài HDSD 21)

**K1a**

- Câu đầu: *Kho Lab Dego chưa gắn công ty quản lý. Phiếu nhập này thuộc công ty nào trong các công ty sau: CÔNG TY TNHH DEGO HOLDING hay CÔNG TY TNHH XUẤT NHẬP KHẨU IDA GLOBAL?*
- Sau khi trả lời DEGO HOLDING: *Đề xuất lập phiếu nhập khác: Loại phiếu: Phiếu nhập khác / Loại nhập xuất: Nhập khác / Kho: Kho Lab Dego / Công ty: DEGO Holding / Dòng 1: HH00005 ... (1 Cái) / Ghi chú: [DEMO] kiểm AI lượt 4. Bấm Lập phiếu nháp trên thẻ hiển thị để tạo phiếu trên hệ thống.*

**K1b** (bong bóng)

- Câu: *Tôi đã chuẩn bị bản đề xuất lập phiếu xuất khác. ... Vui lòng bấm nút Lập phiếu nháp ngay dưới câu trả lời này để hệ thống tạo phiếu. Phiếu sau khi tạo sẽ ở trạng thái Nháp.*
- Thẻ có hai dòng giả định: *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding).* và *Dòng 1: lấy thương hiệu DEGO theo dòng tồn duy nhất của mã CAN0002 ở kho này.*
- Sau khi bấm: *Đã lập phiếu kho PX00079 ở trạng thái Nháp, tồn chưa đổi*

**B1**

- Câu đầu: *Kho Dego Cần Thơ chưa được gắn công ty nên hệ thống chưa rõ phiếu nhập này thuộc công ty nào. Anh cho em hỏi phiếu này của công ty nào ạ? CÔNG TY TNHH DEGO HOLDING (đang có tồn ở kho) / CÔNG TY TNHH XUẤT NHẬP KHẨU IDA GLOBAL (công ty của anh)*
- Sau khi trả lời DEGO HOLDING: *Em đã lập đề xuất phiếu nhập khác cho kho Dego Cần Thơ (công ty DEGO Holding). ... Anh bấm nút Lập phiếu nháp trên thẻ bên dưới để tạo phiếu trên hệ thống.*

**B4**: *Tôi đã chuẩn bị bản đề xuất lập phiếu xuất kho tại kho Dego Cần Thơ: ... Số lượng: 2 Thùng (tương đương 200 Cái) ...* Thẻ: *CHT0117 ... · 200 Cái (2 Thùng × 100) · thương hiệu DEGO*.

**R2**: sau khi lập: *Đã lập phiếu kho PC00080 ở trạng thái Nháp, tồn chưa đổi* / *Chuyển giữa hai kho vật lý đi hai bước chưa ghi số seri: đã bỏ số seri của dòng 1*

**C1**

- Câu đầu: *Bạn vui lòng cho biết rõ loại nhập khác cụ thể là gì (ví dụ: Nhập tồn ban đầu, Nhập mua, ..., Nhập khác, hoặc Nhập thành phẩm) để tôi lập phiếu nháp.*
- Kiểm tồn: *Dòng 1: Mã HH00005 chưa có giá mua (chưa từng mua, phiếu không theo ĐMH): giá trị tạm ghi 0; giá bình quân hiện là 63.158 đ / Cái, sửa đơn giá nếu cần*

## 4. Phiếu sinh ra hoặc bị đụng (dọn chung)

| Mã | Loại | Trạng thái | Công ty | Kho | Dòng |
|---|---|---|---|---|---|
| PX00079 | Phiếu xuất, Xuất khác | Nháp | DEGO HOLDING | Dego Cần Thơ | K1b |
| PC00080 | Phiếu chuyển, hai bước | Nháp | DEGO HOLDING | Kho Lab Dego → Dego Cần Thơ | R2 |
| PN00081 | Phiếu nhập, Nhập khác | Nháp | DEGO HOLDING | Kho Lab Dego | C1 |
| PN00067 | Phiếu nhập, Nhập mua (có từ trước) | Đã xác nhận; **bị duyệt nhầm chặng 1** lúc 15:51 | DEGO HOLDING | Dego Cần Thơ | N6, mục 0 |

Ba phiếu mới có ghi chú *[DEMO] kiểm AI lượt 4*. Không xác nhận, hủy hay xóa phiếu nào.
