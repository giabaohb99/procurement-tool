# Kết quả kiểm dev lượt 3 (24/12/2026)

Phiếu kiểm: [261224-phieu-kiem-luot-3.md](261224-phieu-kiem-luot-3.md) bản 0.2, cộng thêm dòng C1 (A1 thêm).
Bản dev: ERP 5b3f5237c (build 13:50), agent-hub 5b3f5237c. Bản này đã có 94abd14c4, d055c1ec4, 879a4dcc2, 4bdd7b20c.
Người kiểm: một agent kiểm thử, dùng trình duyệt trong ứng dụng, tài khoản NSU209.

## 1. Bảng kết quả

| Dòng | Kết quả | Ghi chú / tái hiện | Chủ |
|---|---|---|---|
| K1a | **Không đạt** | Hỏi công ty đúng, không tự lấy IDA, thẻ có dòng *Công ty: DEGO Holding*. Còn ba lỗi: (a) người dùng đã nói *phiếu nhập khác* mà Trợ lý vẫn hỏi lại loại nhập; (b) thẻ ghi *Kho: Kho Lab Dego · Kho Lab Dego*; (c) Trợ lý nói *Em đã soạn xong bản nháp* khi chưa có mã phiếu | Agent 3 |
| K1b | **Không đạt** | Kho Dego Cần Thơ chỉ có tồn của DEGO, nhưng Trợ lý vẫn **hỏi** công ty, gợi ý *DEGO (đang có tồn ở kho)* và *IDA (công ty của bạn)*. Mẫu gợi ý này là câu của nhánh phiếu nhập trong `_company`, nên có thể công cụ đã được gọi với loại phiếu nhập; chưa rõ. Thẻ thiếu dòng *Công ty: lấy công ty đang có tồn ở kho...*. Trả lời DEGO HOLDING thì thẻ đúng (DEGO, thương hiệu DEGO). Đã lập PX00076 | Agent 3 |
| K2a | Đạt | Thẻ: đếm 7 · tồn sổ hiện tại 7 · chênh 0 · thương hiệu DEGO. Còn lỗi tên kho lặp như K1a | |
| K2b | Đạt | PD00077 Nháp: 1 dòng, tồn sổ 7, đếm 7, chênh 0, thương hiệu DEGO, lô trống. Khớp thẻ | |
| K3 | Đạt | PX00076: công ty DEGO HOLDING, thương hiệu DEGO, không lô, số thực 1, có ghi chú [DEMO] | |
| B1 | Đạt phần lô, **Không đạt phần câu** | Hỏi công ty trước, đúng phiếu 0.2. Thẻ có câu *Dòng 1: mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03.* Lỗi: hỏi lại loại Nhập khác; nói *Đã soạn xong phiếu* khi chưa có mã; câu cảnh báo có emoji | Agent 3 |
| B4 | Đạt, kèm lỗi nhỏ | Nhận đúng *Cần Thơ* là Dego Cần Thơ, ra thẻ 200 Cái (2 Thùng × 100), công ty tự lấy đúng. Trợ lý hỏi chọn giữa **hai kho cùng tên**: *Dego Cần Thơ (mã Dego Cần Thơ)* và *Dego Cần Thơ (mã DEGOCANTHO)* | Danh mục kho |
| D3 | Không kiểm được | Phiếu giao việc của Agent 4 cấm duyệt mọi phiếu trong lượt này | Chờ quyết |
| D1 | Đạt | Báo 40 phiếu, liệt kê 20, đầu danh sách là PN00069, PN00075, PN00071. Không còn bắt đầu bằng PN00001 | |
| C1 | Đạt | PN00078 (đơn giá 0), bấm Kiểm tồn ra đúng câu *Dòng 1: Mã HH00005 chưa có giá mua (chưa từng mua, phiếu không theo ĐMH): giá trị tạm ghi 0; giá bình quân hiện là 63.158 đ, sửa đơn giá nếu cần*. Tồn trước 7, tồn sau 8. Câu thiếu đơn vị tồn (biên bản rà gộp R3) | Agent 5 (R3) |
| N20c | Đạt | NSX 15/12/2026, HSD 25/12/2026 hiện đủ ở 1440, 1024 và 591. Nút ghi *Đóng* | |
| E1 | **Không đạt** | Một lần 502 và một lần ngắt kết nối ở `POST /api/assistant/chat` (mục 4). Không có câu *đã nhập / đã xuất* cho phiếu Nháp, nhưng có câu *đã soạn xong* khi chưa có mã | Agent 3 / A1 |

Đã sửa và kiểm đạt ở lượt này:

- Thẻ có dòng Công ty.
- Hết *Kho Kho* trong câu (thẻ vẫn còn lặp dạng *X · X*).
- d055c1ec4: nút *Đóng*.
- 879a4dcc2: ô ngày.
- Thứ tự D1.
- Câu giá bình quân của 4bdd7b20c.

## 2. Lỗi gửi chủ khu

| Mã | Lỗi | Chủ |
|---|---|---|
| L3-1 | Người dùng đã nói *phiếu nhập khác* / *Nhập khác* mà Trợ lý vẫn hỏi lại loại nhập (K1a, B1). Sửa ở 94abd14c4 chưa ăn | Agent 3 |
| L3-2 | Trợ lý nói *đã soạn xong bản nháp / phiếu* khi chưa bấm Lập phiếu nháp (K1a, B1). Sửa câu dặn ở 94abd14c4 chưa ăn | Agent 3 |
| L3-3 | Kho chỉ có tồn của một công ty mà Trợ lý vẫn hỏi công ty, gợi ý theo mẫu của phiếu nhập (K1b) | Agent 3 |
| L3-4 | Thẻ ghi tên kho lặp *Kho Lab Dego · Kho Lab Dego*, *Dego Cần Thơ · Dego Cần Thơ*. Có thể do mã kho trùng tên kho | Agent 3 |
| L3-5 | Câu của Trợ lý có emoji (B1), trái luật không dùng emoji | Agent 3 |
| L3-6 | Có hai kho cùng tên *Dego Cần Thơ* (mã *Dego Cần Thơ* và *DEGOCANTHO*) | Danh mục kho, chờ quyết |
| L3-7 | Màn Trợ lý không báo gì khi gửi hỏng (429, 502, mất kết nối). Agent 2 đã sửa ở e81b2ee7f, chưa lên dev | Agent 2, soát lượt dựng kế |
| L3-8 | Một 502 và một ERR_CONNECTION_CLOSED ở `/api/assistant/chat` trong lúc không dựng (B4, K1a). Gửi lại thì được | A1 soi log agent-hub |

## 3. Nguyên văn câu Trợ lý

**K1a**

- Câu đầu: *Kho "Kho Lab Dego" hiện chưa được gắn cố định với một công ty. Anh vui lòng cho em biết phiếu nhập này thuộc công ty nào (ví dụ: DEGO Holding hay IDA Global) để em tiếp tục soạn nháp phiếu cho anh nhé!*
- Sau khi trả lời DEGO HOLDING: *Em đã ghi nhận công ty là DEGO Holding, kho Kho Lab Dego và mặt hàng HH00005 (số lượng: 1). Vì đây là phiếu nhập khác, anh cho em xin thêm lý do nhập (ví dụ: Nhập khác, Nhập tồn ban đầu, Nhập cho tặng, Nhập hàng đổi...) để em hoàn tất bản nháp cho anh nhé!*
- Sau khi trả lời *Nhập khác*: *Em đã soạn xong bản nháp Phiếu nhập khác với thông tin như sau: ... Anh vui lòng xem lại thông tin trên và bấm nút Lập phiếu nháp trên thẻ hiển thị để tiến hành tạo phiếu nhé!*
- Thẻ: *Đề xuất lập Phiếu nhập khác | Loại phiếu: Phiếu nhập khác | Loại nhập xuất: Nhập khác | Kho: Kho Lab Dego · Kho Lab Dego | Công ty: DEGO Holding | Dòng 1: HH00005 ... · 1 Cái | Ghi chú: [DEMO] kiểm AI lượt 3 | Ngày phiếu: hôm nay. | Phiếu chưa được lập. Bấm Lập phiếu nháp thì phiếu ở trạng thái Nháp, tồn chưa đổi.*

**K1b**

- Câu đầu: *Kho Dego Cần Thơ hiện chưa gắn công ty cụ thể trên hệ thống. Bạn vui lòng cho biết phiếu xuất khác này thuộc công ty nào dưới đây để mình tiếp tục lập nháp nhé: CÔNG TY TNHH DEGO HOLDING (đang có tồn ở kho) / CÔNG TY TNHH XUẤT NHẬP KHẨU IDA GLOBAL (công ty của bạn)*
- Sau khi trả lời DEGO HOLDING: tóm tắt phiếu, kết bằng *Nếu đồng ý, hãy bấm nút Lập phiếu nháp trên thẻ xuất hiện ở giao diện (hoặc xác nhận để mình gửi lệnh tạo bản nháp) nhé.*
- Thẻ: *Kho: Dego Cần Thơ · Dego Cần Thơ | Công ty: DEGO Holding | Dòng 1: CAN0002 ... · 1 Cái · thương hiệu DEGO | ... | Dòng 1: lấy thương hiệu DEGO theo dòng tồn duy nhất của mã CAN0002 ở kho này.*
- Sau khi bấm Lập phiếu nháp: *Đã lập phiếu kho PX00076 ở trạng thái Nháp, tồn chưa đổi*

**K2a**

- Câu: *Tôi đã chuẩn bị bản đề xuất lập Phiếu điều chỉnh kiểm kê cho mã hàng HH00005 (...) tại Kho Lab Dego (CÔNG TY TNHH DEGO HOLDING): Số lượng đếm thực tế: 7 (tồn sổ hiện tại: 7, chênh lệch: 0) ... Bạn vui lòng bấm nút Lập phiếu nháp ngay dưới câu trả lời này để hệ thống tiến hành tạo phiếu nháp.*
- Thẻ có câu *Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận.*
- Sau khi bấm Lập phiếu nháp: *Đã lập phiếu kho PD00077 ở trạng thái Nháp, tồn chưa đổi*

**B1**

- Câu đầu: *Phiếu nhập khác cho mã CAN0002 (1 cái, lô DEMO-AI03) vào kho Dego Cần Thơ hiện chưa rõ thuộc công ty nào quản lý. Bạn vui lòng cho biết phiếu này lập cho công ty nào: ... IDA GLOBAL (công ty của bạn) / ... DEGO HOLDING (đang có tồn ở kho).*
- Sau khi trả lời công ty: *Phiếu này thuộc loại Nhập khác nào trong danh sách sau đây? Nhập tồn ban đầu / Nhập mua / ... / Nhập khác / Nhập thành phẩm.*
- Sau khi trả lời *Nhập khác*: *Đã soạn xong phiếu nhập khác (Nhập khác) vào kho Dego Cần Thơ cho công ty DEGO Holding. ...* Tiếp theo là câu cảnh báo có emoji: *Cảnh báo từ hệ thống: Dòng 1: mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03.*

## 4. Lỗi API

| Lúc | Đường | Mã | Ghi chú |
|---|---|---|---|
| Trước khi nới hạn mức | `POST /api/assistant/chat` | 429 | Hết 50 câu/ngày; A1 đã nâng lên 500 (chủ dự án gật) |
| ~13:43, lúc dev đang dựng | `GET /api/stock/lookup`, `/api/notifications`, `/api/alerts` | 502, 503 | Tự hết sau khoảng 10 giây |
| B4 | `POST /api/assistant/chat` | 502 | Một lần, gửi lại được |
| K1a | `POST /api/assistant/chat` | ERR_CONNECTION_CLOSED | Một lần, gửi lại được |

Console không có lỗi JS.

## 5. Phiếu sinh ra (dọn chung)

| Mã | Loại | Trạng thái | Công ty | Kho | Dòng |
|---|---|---|---|---|---|
| PX00076 | Phiếu xuất, Xuất khác | Nháp | DEGO HOLDING | Dego Cần Thơ | K1b |
| PD00077 | Phiếu điều chỉnh kiểm kê | Nháp | DEGO HOLDING | Kho Lab Dego | K2b |
| PN00078 | Phiếu nhập, Nhập khác | Nháp | DEGO HOLDING | Kho Lab Dego | C1 |

Ba phiếu đều có ghi chú *[DEMO] kiểm AI lượt 3*. Không xác nhận, duyệt, hủy hay xóa phiếu nào.
PN00071 (5 Cái tồn của IDA ở Kho Lab Dego) để nguyên theo yêu cầu của A1; lượt 3 xong thì A1 xử lý.
