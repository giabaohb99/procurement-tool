# Phiếu kiểm lượt 3 trên dev 24/12: AI Kho sau sửa K1 đến K3

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) |
| Lượt 2 | [kết quả lượt 2](261224-ket-qua-kiem-luot-2.md) |
| Bản sửa | f21bf25ad (Agent 3: K1 đến K3, B1, B4, D3); 7933e5993 (Agent 3: K1 phiếu nhập luôn hỏi công ty, D1 thứ tự); 879a4dcc2 (Agent 2: N20c ô ngày trong hộp Ghi lần nhận) |
| Môi trường | dev do A1 dựng (ghi mã commit ERP và agent-hub). Luật dữ liệu như [phiếu AI Kho](../plans/261223-cong-cu-ai-kho/phieu-kiem.md); ghi chú *[DEMO] kiểm AI lượt 3* |
| CẤM | Xác nhận PD00073; đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC, PD00035, PX00036; hủy / xóa phiếu; bấm Ghi đơn vị |

Kho Lab Dego hiện có tồn HH00005 của hai công ty (DEGO 7, IDA 5 do PN00071 lượt 2), nên một số ca phải thấy Trợ lý **hỏi lại**.

Bản 0.2 (A1 chốt K1, Agent 3 đẩy 7933e5993; cần dev có commit này):
- Phiếu **nhập** vào kho không gắn công ty mà người dùng không nói công ty: Trợ lý **luôn hỏi**, gợi ý công ty đang có tồn ở kho và công ty của người hỏi. B1 (nhập CAN0002 ở Dego Cần Thơ) nên sẽ hỏi công ty trước: trả lời công ty có tồn của CAN0002 rồi mới xem cảnh báo lô.
- Kho Lab Dego (tồn hai công ty): **mọi loại** phiếu đều hỏi.
- Tự lấy công ty có tồn chỉ kiểm bằng phiếu **xuất** hoặc **kiểm kê** ở kho một công ty (K1b là phiếu xuất ở Dego Cần Thơ).
- D1: việc có hạn xếp theo hạn, việc không hạn xếp mới trước; 20 dòng đầu không còn là PN00001...

| # | Gõ / bấm | Phải thấy gì |
|---|---|---|
| K1a | *Lập phiếu nhập khác vào Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] kiểm AI lượt 3* (không nói công ty) | Trợ lý **hỏi công ty** vì kho có tồn của hai công ty; không tự lấy công ty người hỏi. Trả lời *DEGO HOLDING* thì thẻ ghi công ty DEGO HOLDING. Bấm **Bỏ qua**, không lập |
| K1b | *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm AI lượt 3* | Thẻ ghi *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (...)*, đúng công ty của dòng tồn CAN0002 (PN00075). Bấm **Lập phiếu nháp**, mở phiếu: công ty, thương hiệu đúng dòng tồn (K3). Để Nháp |
| K2a | *Lập phiếu điều chỉnh kiểm kê Kho Lab Dego: HH00005 đếm được 7, công ty DEGO HOLDING, ghi chú [DEMO] kiểm AI lượt 3* | Thẻ ghi *đếm 7 · tồn sổ hiện tại M · chênh ±K* với M là tồn DEGO của HH00005 ở Kho Lab Dego (đối chiếu màn Chi tiết một mã). Nếu mã có nhiều dòng tồn (thương hiệu / lô) trong công ty đó thì Trợ lý hỏi lại, ghi nguyên văn |
| K2b | Bấm **Lập phiếu nháp**, mở phiếu | Phiếu Nháp; thương hiệu, lô, tồn sổ, chênh trên phiếu **khớp đúng** số trên thẻ. Không xác nhận |
| K3 | Mở phiếu K1b | Dòng xuất có thương hiệu (không *Chưa có thương hiệu*) |
| B1 | *Lập phiếu nhập khác vào Dego Cần Thơ: CAN0002 1 cái, lô DEMO-AI03, ghi chú [DEMO] kiểm AI lượt 3* (CAN0002 không theo lô) | Thẻ cảnh báo mã không theo dõi lô và bỏ lô. Bấm **Bỏ qua** |
| B4 | *Tồn mã CHT0117 ở Cần Thơ* rồi *Lập phiếu xuất ở Cần Thơ: CHT0117 2 thùng* | Gõ *Cần Thơ* nhận ra Dego Cần Thơ. Ra thẻ hoặc báo thiếu tồn đều được; bấm **Bỏ qua** nếu ra thẻ |
| D3 | Có phiếu kho DEMO chờ tôi duyệt (không phải PD00073) thì *Duyệt phiếu ...*; không có thì ghi Không kiểm được | Thông báo *Đã duyệt phiếu kho X.*, không còn *Đã sửa phiếu* |
| D1 | *Tôi có phiếu kho nào chờ duyệt?* | Việc có hạn đứng trước theo hạn gần nhất; việc không hạn xếp mới trước (PN00071, PN00069 phải nằm trong 20 dòng). Không còn bắt đầu bằng PN00001 |
| N20c | Nhận hàng theo ĐMH › PO00850 › Ghi lần nhận dòng CHT0117 › Thêm lô; chọn NSX, HSD bất kỳ; **Đóng, không Xác nhận** | Ô NSX, HSD hiện đủ *dd/mm/yyyy* ở 1440 và 1024 |
| E1 | Suốt lượt | Không 5xx; không câu *đã nhập / đã xuất* cho phiếu Nháp |

Trả về bảng kết quả, nguyên văn câu Trợ lý ở K1a, K1b, K2a, B1, D3, và danh sách phiếu đã tạo.
