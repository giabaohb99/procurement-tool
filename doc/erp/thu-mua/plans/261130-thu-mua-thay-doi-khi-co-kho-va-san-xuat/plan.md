---
title: "Thu mua thay đổi gì khi có Kho và Sản xuất gia công"
description: "Hướng tách nhận hàng về thủ kho và đối chiếu ba bên; thay đổi có thể có ở từng quy trình Thu mua, thứ tự chuyển an toàn, câu phải hỏi trước khi làm"
status: draft
priority: P1
branch: erp-v2
tags: [thu-mua, kho, nhan-hang, doi-chieu-ba-ben, cong-no, san-xuat]
created: 2026-11-30
---

# Thu mua thay đổi gì khi có Kho và Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 30/11/2026 | NSU209 (A1 Điều phối) | Nháp — hướng do chủ dự án nêu 30/11/2026, chưa chốt; chờ Thu mua, Kế toán, Sản xuất xác nhận | — |

## 1. Mục đích

Biết trước **từng quy trình của Thu mua sẽ đổi gì** khi phân hệ Kho và Sản xuất gia công đi vào dùng, để ước lượng khối
lượng, xếp thứ tự và không làm hỏng việc hằng ngày của phòng Thu mua.

Hướng chủ dự án nêu ngày 30/11/2026:

1. **Nhận hàng thuộc về thủ kho**, không phải người thu mua.
2. **Thu mua không nhập tồn kho.**
3. **Tiền chỉ đi sau khi đối chiếu ba bên**: đơn mua hàng, phiếu nhập kho, hóa đơn của nhà cung cấp.

Ba ý này trùng với luồng chuẩn đã nghiên cứu ngày 23/10/2026 ở
[`doc/plans/01`](../../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md): *mỗi việc một chứng từ, mỗi chứng từ một người
chịu trách nhiệm*, chia ba nấc (nấc 1 vá nhanh, nấc 2 kho đúng chuẩn, nấc 3 công nợ theo hóa đơn và đối chiếu ba chiều).
Tệp đó nói *chuẩn là gì và ERP đang lệch ở đâu*; tệp này nói tiếp **từng quy trình của Thu mua sẽ đổi ra sao**, chuyển theo
thứ tự nào, khớp với phase nào của Sản xuất.

**Chủ dự án chốt 30/11/2026: chưa vá, chưa sửa gì ở Thu mua; tệp này chỉ để ghi lại.** Kể cả bước 0 (vá nhanh) ở mục 5
cũng chưa làm cho tới khi có lệnh.

Tệp này chưa phải thiết kế kỹ thuật. Nó liệt kê thay đổi *có thể có* theo từng quy trình, mức ảnh hưởng, thứ tự chuyển và
những câu phải hỏi trước khi làm. Đi cùng [lộ trình Sản xuất gia công](../../../san-xuat/plans/261126-lo-trinh-san-xuat-gia-cong/plan.md)
(mục 6).

## 2. Hôm nay đang chạy thế nào

Kiểm trên mã nhánh `erp-v2` ngày 30/11/2026.

- **Người thu mua tự ghi nhận hàng.** Số nhận, ngày nhận, kho, kết quả kiểm, số và ngày hóa đơn là các ô trên từng lần giao
  của đơn mua hàng (`tab_po_delivery`), sửa bằng quyền `purchase_order.write`.
- **Một lần lưu sinh mọi thứ.** Hàm `recompute_effects` chạy sau mỗi lần sửa đơn và ghi cùng lúc: phiếu nhập kho ngầm
  (`tab_goods_receipt`), tồn kho (`tab_inventory_move` loại `gr`), công nợ hàng (*số nhận × đơn giá đơn mua hàng*), công
  nợ vận chuyển, tiến độ dòng, trạng thái yêu cầu mua hàng, lịch sử mua.
- **Phiếu nhập kho chưa phải chứng từ.** Không có số phiếu riêng, không có người nhận, không có trạng thái; nó chỉ là cái
  bóng của lần giao.
- **Hóa đơn chỉ là hai ô chữ.** Không có chứng từ hóa đơn (dòng hàng, số lượng, đơn giá, thuế), nên không so được hóa đơn
  với đơn và với số thực nhận. Trợ lý AI đã có công cụ đối chiếu hóa đơn với đơn mua hàng, nhưng chỉ để tra, không ghi.
- **Quyền kho** (`inventory`) hiện chỉ có đọc với hầu hết vai trò; chưa có vai trò thủ kho.
- **Số nhận được đọc ở rất nhiều nơi**: tiến độ mua hàng, báo cáo, cảnh báo, bảng điều khiển, lịch sử mua, trạng thái yêu
  cầu mua hàng, công cụ của trợ lý AI (hơn 30 tệp mã).

Hệ quả: một người vừa đặt hàng, vừa xác nhận đã nhận, vừa làm phát sinh công nợ. Chạy được khi Thu mua tự quản hàng, nhưng
không còn đúng khi hàng nằm ở kho có người giữ và có giá trị tồn phải đối chiếu.

## 3. Hướng đích: ba chứng từ, ba người

| Chứng từ | Ai lập | Trả lời câu gì |
|---|---|---|
| Đơn mua hàng | Thu mua | Đặt gì, bao nhiêu, giá nào, hẹn ngày nào |
| Phiếu nhập kho | Thủ kho (người giữ kho hoặc người được giao nhận tại kho đó) | Thực nhận gì, bao nhiêu, vào kho nào, lô nào, đạt hay lỗi |
| Hóa đơn nhà cung cấp | Kế toán hoặc Thu mua nhập theo hóa đơn nhận được | Nhà cung cấp đòi bao nhiêu, cho hàng nào |

**Đối chiếu ba bên** so từng dòng hàng: số lượng đặt, số lượng thực nhận, số lượng trên hóa đơn; đơn giá trên đơn và đơn
giá trên hóa đơn. Khớp trong dung sai thì khoản đó được thanh toán; lệch thì treo lại kèm lý do và người xử lý.

Hai trường hợp phải thiết kế riêng, vì không có thủ kho theo nghĩa thông thường:

- **Kho đặt tại nơi gia công.** Người giữ kho là người của nơi gia công, không có tài khoản trên phần mềm. Hôm nay Điều
  phối của phòng Sản xuất ghi sổ theo chứng từ hai bên ký. Người bấm nhận trên phần mềm có thể vẫn là Điều phối, kèm ảnh
  chứng từ ký.
- **Hàng không vào kho** (dịch vụ, hàng dùng ngay, hàng của phòng tự mua). Không có phiếu nhập kho; người yêu cầu xác nhận
  đã nhận đủ, và xác nhận đó đóng vai chứng từ thứ hai.

## 4. Thay đổi theo từng quy trình của Thu mua

Mức: **Thấp** = chỉ thêm, người dùng không đổi thao tác; **Vừa** = đổi nguồn số liệu hoặc thêm bước nhỏ; **Cao** = đổi
người làm, đổi màn, hoặc đổi cách ra tiền.

| # | Quy trình | Hôm nay | Sau khi đổi | Mức |
|---|---|---|---|---|
| 1 | Khảo sát giá, yêu cầu báo giá | Chọn mã hàng, hỏi giá, so báo giá | Như cũ. Thêm: tiêu chuẩn nguyên liệu lấy từ hồ sơ Sản phẩm để hỏi hàng; số đặt tối thiểu theo mã | Thấp |
| 2 | Yêu cầu mua hàng | Phòng lập tay; lên *Đã mua hàng* khi đủ mã Misa và nhận đủ hàng | Thêm hai nguồn sinh phiếu nháp: đề xuất đặt khi tồn dưới mức tối thiểu, và nhu cầu bung từ định mức của đơn gia công. Hàng có quản tồn thì bắt buộc chọn kho nhận; hiện số đang tồn và số đang đặt chưa về. *Nhận đủ hàng* đọc từ phiếu nhập kho | Vừa |
| 3 | Đơn mua hàng | Thu mua sửa được mọi ô của lần giao, kể cả số nhận | Các ô số nhận, ngày nhận, kết quả kiểm thành **chỉ đọc**, lấy từ phiếu nhập kho. Thu mua giữ: ngày nhà cung cấp hẹn, đơn vị vận chuyển, báo trước hàng về cho thủ kho. Tiến độ dòng và hoàn thành đơn tự lên theo phiếu nhập kho | Cao |
| 4 | Nhận hàng | Nằm trong đơn mua hàng, do Thu mua ghi | **Chuyển sang thủ kho.** Màn *Hàng chờ nhận* theo kho; phiếu nhập kho thành chứng từ thật có số phiếu, người nhận, ảnh chứng từ, trạng thái; nhận thiếu, thừa, lỗi; với nguyên liệu và bán thành phẩm thêm số lô, hạn dùng, kết quả Lab. Hàng không vào kho thì người yêu cầu xác nhận đã nhận | Cao |
| 5 | Hóa đơn và đối chiếu ba bên | Hai ô chữ số và ngày hóa đơn | **Mới.** Chứng từ hóa đơn có dòng hàng, số lượng, đơn giá, thuế; màn đối chiếu ba bên, dung sai, trạng thái khớp, lý do lệch | Cao |
| 6 | Công nợ phải trả | Sinh ngay khi ghi số nhận, theo đơn giá của đơn mua hàng | Lúc nhập kho ghi **tạm tính** (hàng về chưa có hóa đơn); chốt theo hóa đơn khi đối chiếu khớp; chênh lệch giá ghi riêng. Thêm khoản không qua đơn mua hàng (phí lưu kho, phí phối, phạt, bồi thường) | Cao |
| 7 | Yêu cầu thanh toán | Lập từ khoản công nợ hoặc lập thẳng | Chỉ lập cho phần đã khớp ba bên. Trả trước, đặt cọc vẫn lập được trước khi có hàng, sau đó cấn trừ khi đối chiếu | Vừa |
| 8 | Sửa giá sau khi đã nhận hàng | Hai cách sửa đang chạy song song; sửa xong tính lại tồn và công nợ | Giá lệch xử lý ở bước đối chiếu hóa đơn. Sửa giá ngược khi kho đã xuất hàng hoặc đã chốt kỳ phải có luật: chặn theo kỳ, hoặc ghi dòng chênh lệch | Cao |
| 9 | Hàng lỗi, đổi trả | Thu mua ghi kết quả kiểm trên lần giao | Thủ kho ghi hàng lỗi lúc nhập; phần mềm sinh việc đổi trả cho Thu mua làm với nhà cung cấp; hàng lỗi nằm ở kho lỗi cho tới khi xử lý xong | Vừa |
| 10 | Lịch sử mua, giá nguyên vật liệu | Lịch sử ghi từ lúc nhận hàng | Nguồn *lúc nhận hàng* đổi sang phiếu nhập kho; cách tính giá không đổi. Định mức có phiên bản thì cụm giá đọc bản hiện hành | Vừa |
| 11 | Tiến độ mua hàng, báo cáo, cảnh báo | Đọc số nhận trên lần giao | Giữ nguyên các cột trên lần giao làm **số tổng hợp do phiếu nhập kho cập nhật**, nên báo cáo không phải viết lại. Thêm cảnh báo *hàng về chưa nhập kho* và *nhập kho chưa có hóa đơn* | Thấp |
| 12 | Phòng tự mua | Phòng tự lập đơn và tự ghi nhận hàng | Người nhận là người của chính phòng đó; hàng không vào kho thì theo cách người yêu cầu xác nhận | Vừa |
| 13 | Trợ lý AI | Có công cụ lập nháp ghi nhận hàng cho đơn mua hàng và công cụ đối chiếu hóa đơn | Công cụ ghi nhận hàng chuyển sang lập nháp phiếu nhập kho theo quyền thủ kho; công cụ đối chiếu hóa đơn dùng lại làm nền cho đối chiếu ba bên | Vừa |
| 14 | Nhập đơn mua hàng cũ từ Excel | Nhập xong sinh luôn nhập kho, tồn, công nợ | Giữ cho dữ liệu lịch sử; đơn nhập kiểu này đánh dấu là đã đối chiếu sẵn | Thấp |
| 15 | Quyền và vai trò | Nhận hàng nằm trong quyền sửa đơn mua hàng | Tách khóa quyền nhận hàng; thêm vai trò thủ kho theo từng kho; Thu mua chỉ còn quyền xem phiếu nhập kho | Vừa |
| 16 | Hướng dẫn sử dụng, cẩm nang trợ lý | Viết theo cách Thu mua ghi nhận hàng | Viết lại các bài nhận hàng, công nợ, thanh toán; thêm bài cho thủ kho | Vừa |

**Phần không đổi:** khảo sát và chọn nhà cung cấp, luồng duyệt yêu cầu mua hàng và đơn mua hàng, phòng xử lý, hợp đồng, mẫu
in, tra cứu thị trường.

## 5. Thứ tự chuyển an toàn

Không đổi một lần. Mỗi bước dùng được ngay và lùi lại được; bật theo **từng kho** để chạy song song cách cũ và cách mới.

| Bước | Làm gì | Thu mua thấy gì | Nấc ở `doc/plans/01` | Gắn với phase Sản xuất |
|---|---|---|---|---|
| 0 | Vá nhanh trong cách làm cũ: chặn ghi số nhận khi đơn chưa duyệt, số lượng chấp nhận sau kiểm, nhật ký sửa số nhận, báo cáo hàng về chưa có hóa đơn | Gần như không đổi | Nấc 1 (kiểm lại việc nào đã làm; cột số lượng chấp nhận hiện chưa có trong mã) | Không phụ thuộc phase nào; chưa làm, chờ lệnh |
| A | Tách khóa quyền nhận hàng khỏi quyền sửa đơn mua hàng; tạo vai trò thủ kho | Chưa đổi gì, Thu mua vẫn giữ quyền nhận hàng | Nấc 2.1 | Phase 2 |
| B | Phiếu nhập kho thành chứng từ thật; màn *Hàng chờ nhận* cho thủ kho. Kho nào bật thì ở đơn mua hàng các ô nhận hàng của kho đó thành chỉ đọc | Với kho đã bật: thôi ghi số nhận, chỉ theo dõi | Nấc 2.1, 2.2, 2.3 | Phase 2 (vật tư bao bì); phase 4 thêm lô, hạn dùng, Lab |
| C | Chứng từ hóa đơn và màn đối chiếu ba bên, **chỉ cảnh báo, chưa chặn** | Thấy dòng nào lệch; việc thanh toán vẫn như cũ | Nấc 3.1, 3.3 | Sau bước B, độc lập với phase Sản xuất |
| D | Công nợ tạm tính lúc nhập kho, chốt theo hóa đơn; yêu cầu thanh toán chặn khi chưa khớp (có công tắc) | Chưa khớp thì chưa lập được yêu cầu thanh toán, trừ trả trước | Nấc 3.2, 3.4, 3.5 | Trước phase 7 |
| E | Gỡ quyền nhận hàng khỏi Thu mua ở các kho đã chạy ổn | Hết ô nhận hàng trên đơn | Hoàn tất nấc 2.1 | Khi mọi kho đã bật |

**Việc phải có trước bước B:** kiểm kê thực tế để chốt số dư đầu kỳ của kho được bật. Sổ kho hiện tại chỉ có nhập, không
dùng làm số dư được.

Điều kiện đi tiếp sau mỗi bước: bài kiểm của Thu mua (đơn mua hàng, nhận hàng, công nợ, giá nguyên vật liệu) xanh; số tồn
và số công nợ trước và sau khi chuyển khớp nhau trên cùng dữ liệu.

## 6. Câu phải hỏi trước khi làm

Cột *Mã cũ* là mã câu hỏi đã có ở mục 9 của [`doc/plans/01`](../../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md)
(cần kiểm lại câu nào đã có trả lời); dòng để trống là câu mới phát sinh từ hướng 30/11.

| # | Câu hỏi | Hỏi ai | Mã cũ |
|---|---|---|---|
| 1 | Sổ kho chính thức nằm ở phần mềm hay ở Misa? Nếu ở Misa thì phần mềm được lệch bao nhiêu? | Kế toán | K1 |
| 2 | Công nợ ghi nhận lúc nào: lúc hàng về hay lúc có hóa đơn? Hàng về chưa có hóa đơn thì ghi ra sao? | Kế toán | K2, K4 |
| 3 | Dung sai đối chiếu: lệch số lượng, lệch giá bao nhiêu thì vẫn coi là khớp? Ai được duyệt khoản lệch? | Kế toán, chủ dự án | K5 |
| 4 | Thủ kho của từng kho là ai? Có dùng máy tính hay điện thoại tại kho không? Có hàng nào giao thẳng, không qua kho? | Sản xuất, chủ dự án | Đ3 |
| 5 | Kho đặt tại nơi gia công: ai bấm nhận trên phần mềm, dựa vào chứng từ nào? | Sản xuất | |
| 6 | Hàng không vào kho: người yêu cầu xác nhận đã nhận có đủ làm căn cứ thanh toán không? | Kế toán, Thu mua | |
| 7 | Ai nhập hóa đơn vào phần mềm: Kế toán hay Thu mua? Có lấy từ hóa đơn điện tử không? | Kế toán | |
| 8 | Trả trước, đặt cọc đang làm thế nào và cấn trừ ra sao? | Thu mua, Kế toán | |
| 9 | Công nợ vận chuyển đối chiếu với chứng từ nào? | Thu mua | |
| 10 | Phòng tự mua có giữ cách tự nhận hàng không? | Chủ dự án | |
| 11 | Giá nhập kho lấy giá nào: đơn giá chưa thuế, hay giá đã gồm thuế và vận chuyển như sheet của Sản xuất? Chi phí thu mua vào giá kho ở giai đoạn nào? | Sản xuất, Kế toán | K6 |
| 12 | Kiểm hàng đầu vào do ai làm, ở chặng nào? Hàng lỗi thường xử lý thế nào? | Sản xuất | S4, S5 |

Câu 5 và câu 11 đã có một phần trong bộ câu hỏi Kho gửi phòng Sản xuất (câu 7.4 *ai lập, ai duyệt phiếu kho* và câu 6.1
*giá nhập kho lấy từ đâu*). Câu 4 chưa có, nên thêm vào vòng hỏi sau của phần Kho. Các câu của Kế toán và Thu mua cần một
buổi riêng; câu 1 và câu 2 là hai câu quyết định làm bước C, D tới đâu.

## 7. Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Hàng về mà thủ kho chưa nhập, đơn mua hàng đứng yên, Thu mua không biết hàng tới đâu | Cảnh báo *hàng về chưa nhập kho* theo ngày hẹn; Thu mua báo trước hàng về để thủ kho có việc chờ |
| Số nhận được đọc ở hơn 30 tệp, đổi nguồn dễ lệch số | Giữ cột số nhận trên lần giao làm số tổng hợp; phiếu nhập kho ghi qua cùng lớp tính lại đang có |
| Thanh toán chậm vì chờ đối chiếu | Bước C chỉ cảnh báo; chỉ chặn ở bước D khi tỷ lệ khớp đã ổn; trả trước đi đường riêng |
| Kho tại nơi gia công không có người dùng phần mềm | Điều phối nhập thay kèm ảnh chứng từ ký; đối chiếu tồn định kỳ với nơi gia công bù lại |
| Hai cách chạy song song lâu, người dùng lẫn | Bật theo từng kho, có ngày bật rõ; trên đơn hiện rõ kho nào thủ kho nhận |

## 8. Liên kết

- Luồng chuẩn mua hàng, kho, sản xuất và ba nấc (nghiên cứu 23/10/2026): [`doc/plans/01`](../../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md)
- Lộ trình Sản xuất gia công, mục 6 (11 điểm nối với Thu mua): [`san-xuat/plans/261126`](../../../san-xuat/plans/261126-lo-trinh-san-xuat-gia-cong/plan.md)
- Chức năng Kho của Sản xuất: [`san-xuat/chuc-nang/12-kho.md`](../../../san-xuat/chuc-nang/12-kho.md)
- Tồn kho và công nợ hiện tại: [`chuc-nang/15-ton-kho-cong-no.md`](../../chuc-nang/15-ton-kho-cong-no.md)
- Đơn mua hàng: [`chuc-nang/13-don-mua-hang.md`](../../chuc-nang/13-don-mua-hang.md) · Yêu cầu thanh toán: [`chuc-nang/14-yeu-cau-thanh-toan.md`](../../chuc-nang/14-yeu-cau-thanh-toan.md)
