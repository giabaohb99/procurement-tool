# Kết quả kiểm dev lượt 5 (24/12/2026)

Phiếu kiểm: [261224-phieu-kiem-luot-5.md](261224-phieu-kiem-luot-5.md) bản 0.4.
Bản dev: ERP 7bcf457d9 (build 16:08), agent-hub 9e14ddb82. Người kiểm: một agent kiểm thử, dùng trình duyệt trong ứng dụng, tài khoản NSU209.
T1b (câu lỗi cố định ở bong bóng chat) do A1 tự kiểm trước lượt: Đạt.
Lượt không bấm nút ghi nào ngoài Lập phiếu nháp ở M1. Không đụng PN00067, PN00071.

## 1. Bảng kết quả

| Dòng | Kết quả | Ghi chú / tái hiện | Chủ |
|---|---|---|---|
| B1 | Đạt | Hỏi công ty trước, có dòng *Đã ghi nhận: ... Dòng 1: CAN0002 · lô DEMO-AI03 ...*. Trả lời DEGO HOLDING thì thẻ có *Dòng 1: mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03.* Không hỏi lại loại. Phụ: dòng *Đã ghi nhận* thiếu số lượng; thẻ ghi *(người dùng chưa nói loại cụ thể)* dù người dùng đã gõ *nhập khác* | Agent 3 (phụ) |
| C1 | Đạt | Ra thẻ ngay, không hỏi loại, không hỏi công ty. Thẻ ghi *Loại nhập xuất: Nhập khác (người dùng chưa nói loại cụ thể).* | |
| M1 | Đạt câu chữ, **Không đạt dữ liệu** | Câu chat đúng câu cố định. Bấm Lập phiếu nháp ra PX00082. **L5-1:** thẻ và phiếu lấy công ty **IDA Global**, không phải DEGO Holding. Ở Dego Cần Thơ chỉ DEGO có tồn CAN0002, nên thẻ cảnh báo *không còn tồn khớp ở kho này; xác nhận sẽ bị chặn thiếu hàng*, còn phiếu ghi *Chưa có thương hiệu*. Thẻ **không có** dòng giả định *Công ty: lấy công ty đang có tồn ở kho...* như lượt 4 (K1b, cùng câu gõ) | Agent 3 |
| M2 | Đạt | B1 (sau khi trả lời công ty), C1, M1 cùng một câu cố định; không emoji; không *đã soạn xong / đã lập / đã chuẩn bị* | |
| L4-6 | Đạt | Sang /assistant bằng link trong ứng dụng, không tải lại trang. Hội thoại M1 hiện *Đã lập phiếu kho PX00082 ở trạng thái Nháp, tồn chưa đổi* với nút *Mở phiếu*, không có nút Lập phiếu nháp | |
| L4-4 | Không kiểm được | Không gặp lỗi mạng; dựa vào bài kiểm vitest của Agent 2 | |
| T1b | Đạt (A1 kiểm) | Bong bóng chat mở từ Tồn kho, trần hạ tạm xuống 1: câu báo hiện cố định, câu vừa gõ còn trong ô | |
| E1 | Đạt | Mọi lượt gọi `/api/assistant/*` từ 16:18 đến 16:22 đều trả 200; không câu *đã nhập / đã xuất* cho phiếu Nháp | |

## 2. Lỗi gửi chủ khu

| Mã | Lỗi | Chủ |
|---|---|---|
| L5-1 | Phiếu xuất ở kho không gắn công ty (Dego Cần Thơ) lấy công ty IDA của người hỏi, không lấy công ty đang có tồn (DEGO). Thẻ không có dòng giả định công ty, nên nhiều khả năng model **tự gửi tham số công ty** (đường có `raw` thì `_company` lấy theo lời, không kiểm). Hàm `_company` không đổi ở aa957aea7. Đề xuất: khi công ty không do người dùng nói ra, hoặc công ty được gửi không có tồn của mã ở kho đó với phiếu xuất, thì hỏi lại thay vì lập theo | Agent 3 |
| L5-2 | Dòng *Đã ghi nhận* khi hỏi lại công ty thiếu số lượng dòng (*CAN0002 · lô DEMO-AI03*) | Agent 3 (nhỏ) |
| L5-3 | Người dùng gõ *nhập khác* mà thẻ vẫn ghi giả định *(người dùng chưa nói loại cụ thể)*: model để trống loại. Câu giả định nói sai sự thật về người dùng | Agent 3 (nhỏ) |

## 3. Nguyên văn câu Trợ lý (cho bài HDSD 21)

**Câu cố định khi có thẻ** (B1, C1, M1 giống nhau, chỉ đổi loại phiếu):
*Đề xuất phiếu nhập khác ở thẻ bên dưới. Bạn xem lại công ty, kho, từng dòng và cảnh báo rồi bấm Lập phiếu nháp để tạo phiếu. Chưa bấm thì chưa có phiếu nào.*

**B1, câu hỏi công ty:**
*Kho Dego Cần Thơ chưa được gắn cố định với một công ty. Phiếu nhập này thuộc công ty nào? Bạn có thể chọn: CÔNG TY TNHH DEGO HOLDING (đang có tồn ở kho) / CÔNG TY TNHH XUẤT NHẬP KHẨU IDA GLOBAL (công ty của bạn). Đã ghi nhận: Loại phiếu: Phiếu nhập khác; Kho: Dego Cần Thơ; Dòng 1: CAN0002 · lô DEMO-AI03; Ghi chú: [DEMO] kiểm AI lượt 5.*

**Thẻ B1:** Phiếu nhập khác · Nhập khác · Dego Cần Thơ · DEGO Holding · *Dòng 1: CAN0002 ... · 1 Cái* · *Dòng 1: mã CAN0002 không theo dõi lô, máy bỏ số lô DEMO-AI03.* · *Ngày phiếu: hôm nay.* · *Phiếu chưa được lập. Bấm Lập phiếu nháp thì phiếu ở trạng thái Nháp, tồn chưa đổi.*

**M1 sau khi bấm:** *Đã lập phiếu kho PX00082 ở trạng thái Nháp, tồn chưa đổi* kèm nút *Mở phiếu*.

## 4. Phiếu sinh ra (dọn chung)

| Mã | Loại | Trạng thái | Công ty | Kho | Dòng |
|---|---|---|---|---|---|
| PX00082 | Phiếu xuất, Xuất khác | Nháp | IDA GLOBAL (sai, lẽ ra DEGO) | Dego Cần Thơ | M1 |

Ghi chú *[DEMO] kiểm AI lượt 5*. Dọn cùng PX00079, PC00080, PN00081 của lượt 4.
