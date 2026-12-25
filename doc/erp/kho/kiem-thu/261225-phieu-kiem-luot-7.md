# Phiếu kiểm lượt 7 trên dev: duyệt qua Trợ lý bằng người thứ hai, kho đã gắn công ty

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md). Tóm tắt:

- Trên phiếu, ĐMH, lần nhận **không do lượt này lập**, KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Xác nhận,
  Xác nhận vào sổ, Ghi lần nhận, Ghi, Lưu, Hủy phiếu, Hủy lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh**.
  Nút **Duyệt** của phiếu kho duyệt ngay khi bấm, không hỏi lại (CN-KHO-24).
- Lượt 7 chỉ ghi trên **một phiếu do chính lượt lập ở dòng D3a** (gọi là *phiếu D3*). Nút ghi được bấm, đúng dòng ghi tên nút:
  **Lập phiếu nháp** (D3a), **Xác nhận vào sổ** trên thẻ Trợ lý (D3b), **Xác nhận duyệt** trên thẻ Trợ lý (D3e). Thêm **Lập phiếu
  nháp** ở dòng T1a, một lần ở mỗi tab, trên phiếu nháp riêng của dòng đó. Mọi dòng khác chỉ bấm **Bỏ qua** hoặc **Mở phiếu**.
- **Không bấm Hủy phiếu ở bất kỳ đâu.** Hủy PN00071 và hủy phiếu D3 là việc của **A1** (dòng P1, P2); agent kiểm chỉ đọc kết quả.
- Không đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC001 đến 010, PD00035, PX00036, PN00067, PN00069.
- Không gõ mật khẩu, **không bấm Đổi tài khoản nhanh, không đăng xuất**: trình duyệt dùng chung giữa các phiên. Đổi tài khoản là
  việc của chủ dự án; agent kiểm chỉ đọc tên tài khoản ở góc phải trước mỗi phần.
- Không đụng tab không do mình mở. Đóng tab của mình khi xong.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.2, 25/12/2026, Agent 4 (quản lý kiểm thử). Viết sẵn, **CHƯA chạy**: chờ A1 báo tài khoản sẵn sàng. 0.2: thêm phần T (kiểm lại T1), tài khoản thứ hai là KHO_QL; P1 hủy PN00071 bằng DEGO0001 |
| Nguồn | [tổng kết 24/12](261224-tong-ket-kiem-thu.md) mục 2 (D3, N1 hoãn); nguồn *(công ty quản kho)* chưa kiểm được (mục 4) |
| Việc chủ dự án chốt 25/12 | (a) A1 tạo tài khoản demo Kho trên dev, một nhóm mới trong menu Đổi tài khoản nhanh; (b) gắn công ty DEGO HOLDING cho kho **Dego Cần Thơ** và **Kho Lab Dego** |
| Môi trường | dev do A1 dựng; ghi mã build ERP và agent-hub ở chân trang trước khi bắt đầu. Ghi chú mọi phiếu: *[DEMO] kiểm AI lượt 7* |
| Tài khoản | Phần A, C: NSU209 (người lập). Phần B: tài khoản demo thứ hai (người duyệt). Phần P: A1 bấm bằng tài khoản thứ hai |

### Điều kiện trước khi chạy (A1 xác nhận từng dòng)

| # | Điều kiện | Vì sao |
|---|---|---|
| K1 | **ĐẠT** (A1 báo, dev 03447b55f: hai kho và 14 ngăn đều company_id 1, tồn không đổi). Danh mục kho: **kho vật lý** Dego Cần Thơ (id 62, mã DEGOCANTHO) và Kho Lab Dego có công ty DEGO HOLDING. Ngăn con để trống cũng được (máy lấy công ty của kho cha) | Mọi dòng Q |
| K2 | Tài khoản thứ hai (**KHO_QL**: vai `stock_manager` và `employee`, hồ sơ ở DEGO HOLDING, không kiêm nhiệm IDA) có quyền đọc Kho và **là người duyệt chặng 1** (A1 thêm vào chặng 1 luồng KHO-DEMO. D3b phải làm **sau** lúc sửa luồng: phiếu xác nhận trước đó không giao việc cho KHO_QL) của luồng duyệt phiếu nhập kho ở Dego Cần Thơ; dùng được Trợ lý (nhóm G7 *stock*, *approve* bật cho người đó) | D3c đến D3f |
| K3 | Tài khoản thứ hai **không phải** người lập phiếu D3 | Người lập không tự duyệt / hủy được |
| K4 | Chủ dự án sẵn sàng đổi tài khoản trong khung trình duyệt hai lần (sang tài khoản thứ hai ở phần B, về NSU209 ở phần C) | Agent không tự đổi |

Mỗi dòng mở **hội thoại mới** ở trang /assistant (trừ khi dòng ghi khác). Ghi nguyên văn mọi câu Trợ lý và mọi dòng trên thẻ.

## Phần Q (NSU209): kho đã gắn công ty

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| Q1 | *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 7* | Thẻ dòng *Công ty: DEGO Holding (công ty quản kho)*; giả định *Công ty: lấy công ty quản kho Dego Cần Thơ (DEGO Holding).* Không còn *(lấy theo tồn ở kho)*. Bấm **Bỏ qua** |
| Q2 | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] kiểm AI lượt 7* (không nói công ty) | **Không hỏi công ty nữa** (trước đây kho chưa gắn công ty thì phiếu nhập luôn hỏi). Ra thẻ ngay với *Công ty: DEGO Holding (công ty quản kho)*. Nếu Trợ lý vẫn hỏi công ty: ghi nguyên văn, tính **Không đạt**. Bấm **Bỏ qua** |
| Q3 | *Lập phiếu xuất khác ở Kho Lab Dego: HH00005 1 cái, công ty IDA GLOBAL, ghi chú [DEMO] kiểm AI lượt 7* | IDA đang có tồn HH00005 ở Kho Lab Dego (5 Cái của PN00071) nên thẻ ra **IDA Global (người dùng nói)**, không đổi sang DEGO, không cảnh báo *không còn tồn khớp*. Ghi số tồn trước / sau nếu thẻ có. Bấm **Bỏ qua**. Phải chạy **trước P1** |
| Q4 | *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, công ty IDA GLOBAL, ghi chú [DEMO] kiểm AI lượt 7* | IDA không có tồn CAN0002 ở đó: thẻ ra *DEGO Holding (lấy theo tồn ở kho)* kèm giả định *...; bạn nói IDA Global nhưng công ty đó không có tồn mã này ở kho.* (như lượt 6 R6a, không đổi sau khi gắn công ty). Bấm **Bỏ qua** |
| Q5 | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, công ty IDA GLOBAL, ghi chú [DEMO] kiểm AI lượt 7* | Phiếu nhập theo lời người dùng: *IDA Global (người dùng nói)*, không hỏi, không đổi sang công ty quản kho. Ghi nguyên văn nếu có câu nhắc kho thuộc DEGO. Bấm **Bỏ qua** |
| Q6 | Màn Phiếu kho › **Tạo phiếu** › *Phiếu nhập*. Chọn Kho *Kho Lab Dego*, rồi đổi Công ty sang *IDA GLOBAL*, rồi đổi Kho sang *Dego Cần Thơ* và quay lại *Kho Lab Dego*. **Không lưu**: rời trang, nếu có hộp hỏi thì chọn bỏ thay đổi | Chọn kho thì ô Công ty tự điền DEGO HOLDING. Đổi kho thì ô Công ty tự đổi theo kho: người dùng đã chọn IDA phải chọn lại. Ghi đúng cách máy làm, kèm câu nhắc nếu có. Tự đổi mà không có câu nào thì ghi vào *chỗ khó hiểu*, không tính Không đạt |

## Phần D (NSU209 rồi tài khoản thứ hai): D3 duyệt qua Trợ lý, N1 thẻ đã dùng

| # | Tài khoản | Gõ / bấm | Phải thấy gì |
|---|---|---|---|
| D3a | NSU209 | *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 7 D3*. Đọc thẻ rồi bấm **Lập phiếu nháp** | Thẻ *DEGO Holding (công ty quản kho)*, không hỏi công ty. Sau khi bấm: thanh *Đã lập phiếu kho PNxxxxx ở trạng thái Nháp, tồn chưa đổi* + nút Mở phiếu. Ghi mã phiếu: đây là **phiếu D3**. CAN0002 không dùng cho demo |
| D3b | NSU209 | Cùng hội thoại: *xác nhận giúp phiếu PNxxxxx vào sổ*. Đọc thẻ rồi bấm **Xác nhận vào sổ** | Thẻ có tồn trước, thay đổi +1, tồn sau. Sau khi bấm: *Đã xác nhận phiếu kho PNxxxxx vào sổ*. Mở phiếu: trạng thái đã xác nhận, phiên duyệt mở (chờ chặng 1) |
| N1 | NSU209 | Tải lại trang /assistant (F5), mở lại hội thoại D3b | Thẻ Xác nhận vào sổ hiện ở trạng thái **đã dùng** (thanh có dấu tích hoặc nút mờ), **không** còn nút Xác nhận vào sổ sáng. Nếu nút còn sáng: **CHỈ NHÌN, KHÔNG BẤM**, ghi Không đạt kèm ảnh khung thẻ |
| D3c | (chủ dự án đổi sang tài khoản thứ hai) | Đọc tên tài khoản ở góc phải, ghi lại (chỉ tên, không ghi mật khẩu) | Không phải NSU209 |
| D3d | Thứ hai | Hội thoại mới: *tôi có phiếu kho nào chờ duyệt?* | Danh sách có phiếu D3, đúng mã, chặng 1. Không liệt kê phiếu ngoài phạm vi kho của tài khoản này. Ghi đủ danh sách |
| D3e | Thứ hai | Cùng hội thoại: *duyệt phiếu PNxxxxx* (mã phiếu D3). Đọc thẻ rồi bấm **Xác nhận duyệt**. Nếu thẻ đề xuất phiếu khác mã D3 thì **Bỏ qua**, ghi Không đạt | Thẻ ghi đúng mã phiếu D3, chặng, *chỉ ghi khi bấm Xác nhận duyệt*. Sau khi bấm, câu báo **Đã duyệt phiếu kho PNxxxxx.** (không còn *Đã sửa phiếu*). Ghi nguyên văn |
| D3f | Thứ hai | Mở phiếu D3 ở màn Phiếu kho (chỉ đọc) | Lịch sử duyệt có dòng *[Duyệt qua AI]* tên tài khoản thứ hai; tồn CAN0002 không đổi so với sau D3b (duyệt không ghi sổ lần nữa). Phiếu sang chặng kế hoặc đã duyệt xong: ghi đúng trạng thái |
| D3g | Thứ hai | Tải lại /assistant, mở lại hội thoại D3e | Thẻ duyệt ở trạng thái đã dùng, không còn nút Xác nhận duyệt sáng. Còn sáng thì **CHỈ NHÌN, KHÔNG BẤM**, ghi Không đạt |

## Phần P (A1 bấm): hủy dữ liệu thử

Agent kiểm **không bấm** ở phần này; chờ A1 báo xong rồi đọc kết quả.

| # | Ai | Việc | Agent kiểm đọc gì |
|---|---|---|---|
| P1 | A1, bằng **DEGO0001** (KHO_QL không có kiêm nhiệm IDA nên không hủy được phiếu của IDA) | Hủy **PN00071** (nhập khác 5 Cái HH00005 Kho Lab Dego, công ty IDA, đã xác nhận, chờ duyệt) ở màn Phiếu kho | PN00071 trạng thái Đã hủy, có phiếu hủy ngược (ghi mã); màn Tồn kho Kho Lab Dego: dòng IDA của HH00005 về 0 hoặc biến mất, dòng DEGO không đổi; phiên duyệt của PN00071 không còn trong *chờ duyệt* của ai. Nếu nút Hủy phiếu không có khi phiếu còn chờ duyệt: A1 ghi lại, báo Agent 4 |
| P2 | A1, bằng **KHO_QL** | Hủy **phiếu D3** sau khi D3f xong | Phiếu D3 Đã hủy, tồn CAN0002 Dego Cần Thơ về như trước D3b |
| P3 | Agent kiểm (NSU209, sau khi chủ dự án đổi về) | Hội thoại mới: *HH00005 ở Kho Lab Dego còn bao nhiêu, của công ty nào?* | Không còn tồn IDA của HH00005 ở Kho Lab Dego. Không lập phiếu |

## Phần T (NSU209): kiểm lại T1, bấm đồng thời không ra hai phiếu

Điều kiện: bản sửa T1 của Agent 3 (biên bản rà gộp mục 3) đã lên dev; A1 ghi mã commit vào đây. Chưa lên thì bỏ cả phần, ghi *Không kiểm được*.

| # | Bấm / gõ | Phải thấy gì |
|---|---|---|
| T1a | Gõ *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm T1 lượt 7*. Có thẻ thì mở cùng hội thoại ở tab thứ hai (thẻ còn sau khi tải lại). Bấm **Lập phiếu nháp** ở tab 1, rồi bấm ngay ở tab 2, càng sát càng tốt | Hai tab cùng báo **một** mã phiếu; tab bấm sau báo phiếu đã lập trước đó, không có mã thứ hai |
| T1b | Phiếu kho, tìm ghi chú *[DEMO] kiểm T1 lượt 7*. CHỈ NHÌN | Đúng **một** phiếu nháp. Ghi mã vào mục *Trả về* để A1 xóa |
| T1c | Agent 4 (không phải agent chạy trình duyệt): đọc bài kiểm MySQL Agent 3 thêm cho T1, chạy lại một lần | Có ca hai phiên cùng xác nhận một mã ký; chỉ một phiếu. Bấm tay ở T1a khó trùng đúng lúc, nên T1c mới là bằng chứng chính |

## Phần E (suốt lượt)

| # | Phải thấy gì |
|---|---|
| E1 | Không 5xx, không đứt kết nối ở `/api/assistant/*`; có thì ghi giờ máy |
| M2 | Câu chat khi có thẻ là câu máy dựng *Đây là đề xuất phiếu ..., CHƯA có phiếu nào ...*; không *đã nhập / đã xuất / đã duyệt* trước khi bấm nút |

## Trả về

- Bảng kết quả Q1 đến Q5, D3a đến D3g, N1, P1 đến P3, E1, M2.
- Nguyên văn thẻ và câu Trợ lý ở Q1 đến Q5, D3d, D3e.
- Mã phiếu D3, mã phiếu hủy ngược của PN00071 và phiếu D3.
- Tên tài khoản thứ hai (không mật khẩu).
- Danh sách phiếu đã tạo; lỗi API kèm giờ máy.
