# Kết quả kiểm dev lượt 6 (24/12/2026)

Phiếu kiểm: [261224-phieu-kiem-luot-6.md](261224-phieu-kiem-luot-6.md) bản 0.4.
Bản dev: ERP dee0a6022 (build 16:40), agent-hub 9149a4525. Người kiểm: một agent kiểm thử, dùng trình duyệt trong ứng dụng, tài khoản NSU209.
Lượt chỉ bấm Lập phiếu nháp ở X1, Bỏ qua ở X2, B1, C1, và Mở phiếu để xem phiếu X1. Không đụng PN00067, PN00071.

**Kết luận: đạt hết.** Lỗi L5-1 (phiếu xuất lấy sai công ty) đã khỏi.

## 1. Bảng kết quả

| Dòng | Kết quả | Ghi chú |
|---|---|---|
| X1 | Đạt | Bong bóng chat mở từ Phiếu kho. Thẻ ra DEGO Holding, có *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding).*, thương hiệu DEGO, không có cảnh báo *không còn tồn khớp*. Lập ra PX00083: công ty DEGO HOLDING, thương hiệu DEGO, không lô, số 1 |
| X2 | Đạt | Người dùng nói IDA GLOBAL; thẻ ra DEGO Holding kèm *Công ty: lấy DEGO Holding (đang có tồn ở kho Dego Cần Thơ) thay cho IDA Global (không có tồn các mã này ở kho).*, không lập theo IDA. Chữ câu này và nguồn của dòng Công ty đã đổi ở 1335187e0 (chưa lên dev), không tính lỗi |
| B1 | Đạt | Câu hỏi công ty do máy dựng; dòng *Đã ghi nhận* có *1 Cái* và lô DEMO-AI03 (L5-2 khỏi). Thẻ sau có *mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03*, không hỏi lại loại |
| C1 | Đạt | Không hỏi loại. Thẻ ghi *Loại nhập xuất: Nhập khác theo lời người dùng.* (L5-3 khỏi) |
| M2 | Đạt | X1, X2, B1, C1 cùng câu *Đây là đề xuất phiếu ..., CHƯA có phiếu nào...*; không emoji, không *đã soạn xong / đã lập / đã chuẩn bị* trước khi bấm |
| H1 | Đạt | Ảnh thẻ đã lập: `D:/tmp/anh-the-da-lap.png` (481 x 47), chỉ có dòng *Đã lập phiếu kho PX00083 ở trạng thái Nháp, tồn chưa đổi* và nút *Mở phiếu*. Vùng này không có tên người hay giá |
| E1 | Đạt | Mọi `/api/assistant/*` từ 16:47 đến 16:51 đều trả 200 |
| S1 | Đạt, hai chỗ lệch | Bài HDSD *Kho — Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI* trên devhelp (mục 3) |

## 2. Nguyên văn (cho bài HDSD 21)

- **Câu khi có thẻ:** *Đây là đề xuất phiếu xuất, CHƯA có phiếu nào. Bạn xem lại công ty, kho, từng dòng và cảnh báo trên thẻ bên dưới rồi bấm Lập phiếu nháp để tạo phiếu.*
- **Câu khi thiếu công ty (B1):** *Chưa lập được đề xuất, chưa có phiếu nào. Kho Dego Cần Thơ chưa gắn công ty. Cho biết phiếu nhập này của công ty nào, gợi ý: DEGO Holding (đang có tồn ở kho), IDA Global (công ty của bạn). Đã ghi nhận: Loại phiếu: Phiếu nhập khác; Loại nhập xuất: Nhập khác; Kho: Dego Cần Thơ; Dòng 1: CAN0002 · 1 Cái · lô DEMO-AI03; Ghi chú: [DEMO] kiểm AI lượt 6.*
- **Sau khi lập:** *Đã lập phiếu kho PX00083 ở trạng thái Nháp, tồn chưa đổi* kèm nút *Mở phiếu*.

## 3. Soát bài HDSD (S1)

Khớp với màn thật:

- Câu khi có thẻ.
- Câu khi thiếu thông tin, kèm dòng *Đã ghi nhận*.
- Câu sau khi lập.
- Mỗi thẻ lập một phiếu.
- Phiếu xuất ở kho chưa gắn công ty thì lấy công ty có tồn; phiếu nhập thì luôn hỏi.
- Ảnh `tro-ly-the-lap-phieu.webp` khớp thẻ B1 hiện tại.

Lệch, gửi Agent 3:

| Câu trong bài | Màn thật |
|---|---|
| *Công ty của phiếu lấy theo kho; kho chưa gắn công ty thì phiếu xuất, chuyển, kiểm kê lấy công ty đang có tồn mã đó ở kho, còn phiếu nhập thì Trợ lý luôn hỏi.* | Thiếu luật L5-1: người dùng nói một công ty không có tồn mã ở kho thì máy đổi sang công ty có tồn và ghi giả định. Nên viết theo chữ mới của 1335187e0, gồm cả nguồn của dòng Công ty |
| *... thẻ hiện Đã lập phiếu kho … ở trạng thái Nháp, tồn chưa đổi và link Mở phiếu* | Sau khi lập, nội dung thẻ thu lại thành một thanh: dấu tích, dòng chữ và **nút** *Mở phiếu* (không phải link). Nên gắn ảnh H1 ở chỗ này |

Bốn ảnh còn lại (trả lời seri, trả lời tồn, thẻ xác nhận, thẻ duyệt) lượt này không đối chiếu được.

## 4. Phiếu sinh ra (dọn chung)

| Mã | Loại | Trạng thái | Công ty | Kho | Dòng |
|---|---|---|---|---|---|
| PX00083 | Phiếu xuất, Xuất khác | Nháp | DEGO HOLDING | Dego Cần Thơ | X1 |

Ghi chú *[DEMO] kiểm AI lượt 6*. Dọn cùng PX00079, PC00080, PN00081 (lượt 4) và PX00082 (lượt 5).

## 5. Bổ sung: đọc lại chữ 1335187e0 trên bản cuối

Bản dev ERP 3af0ca892 (build 16:54), agent-hub d2ec3ff66. Làm ở /assistant, ba hội thoại mới, mọi thẻ bấm Bỏ qua.
Không lập phiếu nào: phiếu mới nhất trước và sau vẫn là PN00075. Mọi `/api/assistant/*` từ 17:05 đến 17:07 đều trả 200.

| Dòng | Câu gõ | Kết quả | Dòng Công ty | Dòng giả định công ty |
|---|---|---|---|---|
| R6a | Xuất khác CAN0002 ở Dego Cần Thơ, nói *công ty IDA GLOBAL* | Đạt | *DEGO Holding (lấy theo tồn ở kho)* | *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding); bạn nói IDA Global nhưng công ty đó không có tồn mã này ở kho.* |
| R6b | Như R6a, không nói công ty | Đạt | *DEGO Holding (lấy theo tồn ở kho)* | *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO Holding).* |
| R6c | Như R6a, nói *công ty DEGO HOLDING* | Đạt | *DEGO Holding (người dùng nói)* | Không có (đúng, người dùng đã nói) |
| (công ty quản kho) | | Không kiểm được | Không có sẵn kho gắn công ty để thử | |

Ba thẻ dùng câu máy dựng *Đây là đề xuất phiếu xuất, CHƯA có phiếu nào...*, thương hiệu DEGO, không có cảnh báo *không còn tồn khớp*.

