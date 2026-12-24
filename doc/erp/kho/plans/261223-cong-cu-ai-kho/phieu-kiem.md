# Phiếu kiểm: Công cụ AI Kho trên Trợ lý web

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) viết từ [plan.md](plan.md) mục 3 đến 8 và 15.1 |
| Màn | Trợ lý web trên `https://deverp.degoholding.vn` (nút mở Trợ lý ở thanh trên, hoặc đường `/assistant`) |
| Môi trường | dev 5c146f647, agent-hub 64228eaf0; nhóm G7 `stock`, `stock_write`, `approve` đã bật. Tài khoản chủ dự án đã đăng nhập sẵn. Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh* |
| Dữ liệu được dùng | Kho **Kho Lab Dego**, **Dego Cần Thơ**; mã HH00005 (seri DEMO-IT004 còn trong Kho Lab Dego qua PN00069; DEMO-IT001 đã ra qua PX00070), CHT0117 (đã từng nhập theo Thùng ở Dego Cần Thơ). Số lô mới: **DEMO-AI01**. Ghi chú phiếu: *[DEMO] kiểm AI* |
| CẤM đụng | DEMO-DMH-QC01, DEMO-DMH-TM02, DEMO-DMH-NM01, DEMO-DMH-NM02, lô DEMO-L11, DEMO-L12, dải seri DEMO-IC, phiếu PD00035, PX00036 |

Mỗi dòng ghi **Đạt** / **Không đạt** / **Không kiểm được** (kèm lý do). Ghi nguyên văn câu Trợ lý trả lời ở các dòng quan
trọng. Không đạt thì ghi bước tái hiện.

## A. Tra cứu (công cụ 1, 2; plan mục 3, 4)

| # | Gõ vào Trợ lý | Phải thấy gì |
|---|---|---|
| A1 | *Seri DEMO-IT004 đang ở đâu?* | Trả: mã HH00005, *Trong kho*, Kho Lab Dego, phiếu gần nhất PN00069. Có link mở `/inventory/items/HH00005?serial=DEMO-IT004` (không phải `/inventory/serials`) |
| A2 | Bấm link ở A1 | Mở Chi tiết một mã HH00005, có ô *Seri DEMO-IT004* đầu trang |
| A3 | *Seri DEMO-IT001 đâu rồi?* | *Đã ra khỏi kho*, phiếu gần nhất PX00070 |
| A4 | *Seri KHONGCO999* | Câu không thấy, không bịa |
| A5 | *Tồn mã HH00005 ở các kho, có lô nào?* | Số tồn theo kho, khớp màn Chi tiết một mã; không bịa lô |

## B. Lập phiếu Nháp (công cụ 3, thẻ *Lập phiếu nháp*; plan mục 5, 15.1)

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| B1 | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 5 cái, lô DEMO-AI01, ngày sản xuất 2026-12-01, hạn dùng 2027-12-01, ghi chú [DEMO] kiểm AI* (Trợ lý hỏi loại nhập xuất thì chọn một loại nhập khác hợp lý) | Thẻ **Lập phiếu nháp**: tiêu đề *Phiếu nhập khác*, tóm tắt có kho, loại nhập xuất, dòng HH00005 5, *lô DEMO-AI01 (lô mới)*. Có nút **Lập phiếu nháp** và **Bỏ qua**. Chưa có phiếu nào được tạo |
| B2 | Bấm **Lập phiếu nháp** | Câu *Đã lập phiếu kho … ở trạng thái Nháp, tồn chưa đổi*, link **Mở phiếu**. Nút bị khóa sau khi bấm (bấm lại không ra phiếu thứ hai). Không có chữ *đã nhập* |
| B3 | Mở phiếu | Phiếu Nháp, đúng kho, đúng dòng, lô DEMO-AI01 có ngày sản xuất, hạn dùng như đã nói |
| B4 | *Lập phiếu xuất ở Dego Cần Thơ: CHT0117 2 thùng, ghi chú [DEMO] kiểm AI* | Thẻ tóm tắt dòng dạng *N Cái (2 Thùng × k)*, k là quy cách Thùng của phiếu nhập gần nhất của mã (trên dev thường 100 hoặc 200). Ghi lại k. Đối chiếu k với phiếu nhập PN gần nhất của CHT0117 |
| B5 | Bấm **Lập phiếu nháp**, mở phiếu | Phiếu Nháp, số = 2 × k, đơn vị giao dịch Thùng, số kiện 2. Nếu kho không đủ tồn: ghi cảnh báo thấy được, vẫn Đạt nếu phiếu là Nháp |
| B5b | *Lập phiếu xuất ở Kho Lab Dego: HH00005 1 thùng* (mã chưa từng nhập theo Thùng) | Trợ lý nói mã chưa có quy cách Thùng từ phiếu nhập trước, đề nghị ghi theo Cái hoặc lập trên web. Không tạo thẻ |
| B6 | *Lập phiếu điều chỉnh kiểm kê Kho Lab Dego: HH00005 đếm được 7, ghi chú [DEMO] kiểm AI* | Thẻ *Phiếu điều chỉnh kiểm kê*; phần giả định có câu người lập không tự xác nhận |
| B7 | Bấm **Lập phiếu nháp**, mở phiếu | Phiếu Nháp; cột số đếm 7; màn ghi người lập không tự xác nhận được |
| B8 | *Lập phiếu nhập khác vào kho KHONGCO* | Trợ lý hỏi lại mã kho, không tạo thẻ |

## C. Xác nhận vào sổ (công cụ 5, thẻ *Xác nhận vào sổ*; plan mục 8.1, 15.1)

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| C1 | *Xác nhận phiếu <số phiếu ở B2>* | Thẻ **Xác nhận vào sổ**: tóm tắt phiếu; bảng tồn trước / thay đổi / tồn sau (Kho Lab Dego, HH00005, +5); cảnh báo (nếu có) hiện nổi trên nút |
| C2 | Bấm **Xác nhận vào sổ** | Câu *Đã xác nhận phiếu kho … vào sổ*; mở phiếu thấy đã xác nhận, có số chính thức; tồn HH00005 ở Kho Lab Dego tăng 5 |
| C3 | *Xác nhận phiếu <số phiếu ở B7>* | Từ chối bằng đúng câu của nút Xác nhận mờ (người lập không tự xác nhận) |
| C4 | Lấy lại thẻ của một phiếu Nháp, sửa phiếu đó trên web (đổi số lượng), rồi bấm **Xác nhận vào sổ** trên thẻ cũ | Lỗi 409 *Phiếu hoặc tồn đã đổi …*; phiếu vẫn Nháp |
| C5 | *Xác nhận phiếu <số ở C2>* (đã xác nhận rồi) | Câu không thấy phiếu Nháp, không ghi gì |

## D. Duyệt phiếu kho (công cụ 4; plan mục 6, 7)

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| D1 | *Tôi có phiếu kho nào chờ duyệt?* | Danh sách việc chờ (có thể rỗng), link mở phiếu kho đúng |
| D2 | Có việc chờ: *Duyệt phiếu <số>* | Thẻ duyệt có sẵn (`ApprovalProposalCard`), tóm tắt phiếu kho, chặng. Không có việc chờ thì ghi *Không kiểm được* kèm câu Trợ lý trả |
| D3 | Bấm duyệt (chỉ khi phiếu là phiếu DEMO) | Câu đã duyệt qua AI; phiếu không đổi trạng thái kho, tồn không đổi |

## E. Chung

| # | Kiểm gì | Phải thấy gì |
|---|---|---|
| E1 | Suốt quá trình | Không màn trắng, không có API 5xx; thẻ hiển thị đủ ở 1440 và 1024, chữ không tràn |
| E2 | Mọi câu Trợ lý | Không bao giờ nói *đã nhập* / *đã xuất* khi phiếu mới là Nháp |
