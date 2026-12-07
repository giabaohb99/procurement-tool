# CÂU HỎI VÒNG 2: SẢN PHẨM, GIÁ, KHO VÀ CÁC QUY TRÌNH

| | |
|---|---|
| Bản | 3.3 |
| Ngày | 07/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp, chủ dự án gửi cấp trên duyệt trước, sau đó mới gửi các bộ phận |
| CR liên quan | — |

Cảm ơn anh chị đã trả lời 200/201 câu ở vòng 1 (bản tổng hợp:
[`../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md)).

Phần mềm là công cụ để anh chị làm việc hằng ngày. Để làm đúng và **hướng dẫn được cách dùng**, team DX cần hiểu ba điều: dữ liệu
gồm những gì, mỗi việc bắt đầu từ đâu và trước khi nhập anh chị phải làm gì, nhập xong thì ai dùng tiếp. Câu vòng 1 đã trả lời rõ
thì không hỏi lại; câu nào hỏi tiếp một ý của vòng 1 thì có ghi số câu để đối chiếu.

**Cách trả lời**

- Không trả lời *đúng*, *sai*, *có*, *không*. Viết lại cách anh chị **đang làm thật**, gạch đầu dòng ngắn là đủ.
- Nhắc tới tệp thì ghi **tên tệp và tên sheet** đúng như trên Drive.
- Phần nào đã ghi trong tệp **QUY TRÌNH SẢN XUẤT** thì chỉ cần ghi tên sheet, không phải viết lại.
- Cần ví dụ thì dùng **mã giả, số giả**. Không cần gửi số liệu thật.
- Câu nào không thuộc phần mình phụ trách thì ghi tên người trả lời thay.

## Mục lục

| Mục | Nội dung | Số câu |
|---|---|---|
| [1](#1-cấu-trúc-sản-phẩm) | Cấu trúc sản phẩm: thông tin của một mã nằm ở đâu, gồm những gì | 6 |
| [2](#2-đơn-vị-tính-và-quy-đổi) | Đơn vị tính và quy đổi: đơn vị đếm tồn, số lẻ, hệ số đổi, đổi khi nhập kho, tính ruột từ thành phẩm | 16 |
| [3](#3-trạng-thái-của-mã) | Trạng thái của mã: từ lúc khai tới lúc ngưng, mã có vấn đề khi đang sản xuất | 4 |
| [4](#4-cấu-trúc-giá) | Cấu trúc giá: phần vòng 1 còn thiếu | 4 |
| [5](#5-kho) | Kho: tạo kho mới, chuyển kho, kiểm kê, người duyệt phiếu | 4 |
| [6](#6-tồn-kho) | Tồn kho: nhập tạm, hàng lỗi, lô, tồn tạm, tồn đầu kỳ | 6 |
| [7](#7-các-quy-trình-có-dùng-dữ-liệu-sản-phẩm) | Các quy trình: phần trước và sau khi nhập dữ liệu | 7 |
| [8](#8-báo-cáo) | Báo cáo cần nhất | 1 |
| [9](#9-hướng-dẫn-người-mới) | Hướng dẫn người mới | 2 |
| | **Tổng** | **50** |

---

## 1. Cấu trúc sản phẩm

**1.1 Thông tin của một mã hàng hóa đang nằm ở những sheet nào? Mỗi sheet giữ phần thông tin nào của mã đó?**
Ví dụ để hiểu câu hỏi: tên của mã ghi ở một sheet, định mức của mã ghi ở sheet khác; anh chị liệt kê hết các sheet có thông tin
của mã.

Trả lời: ………………………………

**1.2 Thông tin của một mã vật tư bao bì đang nằm ở những sheet nào? Mỗi sheet giữ phần thông tin nào của mã đó?**
Ví dụ để hiểu câu hỏi: lấy một mã chai, xem đặc điểm của chai ghi ở đâu, chai dùng cho mã hàng hóa nào ghi ở đâu, tồn của chai
ghi ở đâu.

Trả lời: ………………………………

**1.3 Cùng một thông tin về mã mà hai sheet ghi khác nhau thì anh chị tin sheet nào? Vì sao?**
Vòng 1 câu KHO-3.4 đã chốt số tồn lệch thì Misa là gốc. Câu này hỏi thông tin của mã, không hỏi số tồn.
Ví dụ để hiểu câu hỏi: tên của một mã ở Data HH khác tên ở sổ quản lý nhãn mác.

Trả lời: ………………………………

**1.4 Khi khai một mã mới, ô thông tin nào phải điền ngay, ô nào điền dần về sau? Ghi riêng cho ba nhóm: mã hàng hóa; mã vật tư bao
bì; mã nguyên liệu và bán thành phẩm.**
Vòng 1 câu SP-2.2, SP-2.4, SP-2.6, SP-2.7 anh chị trả lời *xem Drive*; team DX sẽ tự đọc các cột trên Drive. Câu này chỉ hỏi ô
nào bắt buộc lúc khai.
Ví dụ để hiểu câu hỏi: có ô phải có ngay thì mới tạo được mã, có ô chờ bộ phận khác xong việc rồi mới điền.

Trả lời: ………………………………

**1.5 Hai mã vật tư cùng loại khác nhau ở những đặc điểm nào thì anh chị coi là hai mã khác nhau? Ghi cho từng loại: chai, nắp,
nhãn, thùng, túi.**
Ví dụ để hiểu câu hỏi: hai chai giống hệt nhau, chỉ khác màu, thì là một mã hay hai mã?

Trả lời: ………………………………

**1.6 Một sản phẩm có nhiều quy cách thì thông tin nào dùng chung cho mọi quy cách, thông tin nào riêng từng mã hàng hóa?**
Ví dụ để hiểu câu hỏi: cùng một dầu gội có chai 300 ml và chai 500 ml là hai mã hàng hóa; có những thông tin giống nhau ở cả hai
mã.

Trả lời: ………………………………

---

## 2. Đơn vị tính và quy đổi

Phần mềm sẽ lưu tồn của mỗi mã theo **một đơn vị chính**, các đơn vị khác (mua, gửi gia công, bán) đổi về đơn vị chính bằng hệ
số. Mục này để biết anh chị đang dùng những đơn vị nào và đang đổi bằng cách nào. Vòng 1 câu SP-4.2 cho biết đơn vị tính của mã
được lấy về từ Misa sau khi Kế toán tạo mã; câu SP-2.14 cho biết đơn vị của mình và của nơi gia công có lúc khác nhau.

### Đơn vị tính

**2.1 Danh sách đơn vị tính anh chị đang dùng nằm ở đâu? Ai được thêm đơn vị mới? Có quy định cách viết tên đơn vị không?**
Ví dụ để hiểu câu hỏi: cùng một đơn vị có chỗ ghi *Cái*, chỗ ghi *cái*, chỗ ghi *c*.

Trả lời: ………………………………

**2.2 Với từng nhóm mã (nguyên liệu, bán thành phẩm, vật tư bao bì, thành phẩm), anh chị đếm tồn theo đơn vị nào? Có mã nào
cùng nhóm mà đếm theo đơn vị khác không?**
Ví dụ để hiểu câu hỏi: nguyên liệu lỏng có mã đếm theo kg, có mã đếm theo lít.

Trả lời: ………………………………

**2.3 Đơn vị nào được ghi số lẻ, đơn vị nào chỉ được ghi số nguyên? Khi phải làm tròn thì làm tròn thế nào, ai quyết định?**
Ví dụ để hiểu câu hỏi: ghi 12,5 kg được, còn 12,5 cái thì không.

Trả lời: ………………………………

**2.4 Các thông số đo của mã (dung tích, khối lượng tịnh, kích thước chai, kích thước thùng) đang ghi theo đơn vị nào? Cùng một
thông số có lúc ghi đơn vị này, lúc ghi đơn vị khác không?**
Ví dụ để hiểu câu hỏi: dung tích có mã ghi ml, có mã ghi lít; chiều cao chai có chỗ ghi cm, có chỗ ghi mm.

Trả lời: ………………………………

**2.5 Trên phần mềm thu mua hiện có nhiều mã chưa ghi đơn vị tính. Khi bổ sung, nhóm mã nào thì ai là người xác nhận đơn vị
đúng?**
Ví dụ để hiểu câu hỏi: vật tư bao bì do một người xác nhận, nguyên liệu do người khác xác nhận.

Trả lời: ………………………………

### Quy đổi

**2.6 Một mã đang dùng những đơn vị nào khi mua, khi lưu kho, khi gửi nơi gia công, khi bán? Hệ số đổi giữa các đơn vị đang ghi
ở đâu, ai ghi?**
Ví dụ để hiểu câu hỏi: một mã mua theo cuộn nhưng lưu kho theo cái, thì số cái trong một cuộn đang ghi ở đâu?

Trả lời: ………………………………

**2.7 Số lượng trong một đơn vị đóng gói (thùng, cuộn, bao, can) có cố định theo mã không, hay thay đổi theo nhà cung cấp, theo
từng lần mua?**
Ví dụ để hiểu câu hỏi: cùng một mã chai, nhà cung cấp A đóng 24 chai một thùng, nhà cung cấp B đóng 20 chai một thùng.

Trả lời: ………………………………

**2.8 Trên Misa, một mã có khai nhiều đơn vị kèm hệ số đổi không, hay chỉ một đơn vị? Khi hóa đơn ghi đơn vị khác đơn vị trên
Misa thì Kế toán nhập thế nào?**
Ví dụ để hiểu câu hỏi: mã trên Misa là cái, hóa đơn của nhà cung cấp ghi kg.

Trả lời: ………………………………

**2.9 Khi nhập kho mà hóa đơn hoặc phiếu giao ghi theo đơn vị của nhà cung cấp, ai đổi sang đơn vị của mình, đổi lúc nào? Đơn
giá đổi theo thế nào và làm tròn đơn giá ra sao?**
Ví dụ để hiểu câu hỏi: hóa đơn ghi 20 kg nhãn, giá theo kg; sổ kho ghi theo cái nên cần cả số cái lẫn giá một cái.

Trả lời: ………………………………

**2.10 Khi số đếm thực tế lệch với số tính theo hệ số thì anh chị xử lý chênh lệch thế nào? Ghi theo số nào?**
Ví dụ để hiểu câu hỏi: hệ số ghi 1 kg nhãn bằng 250 cái, đếm thực tế được 245 cái.

Trả lời: ………………………………

**2.11 Nguyên liệu mua theo thể tích mà dùng theo khối lượng (hoặc ngược lại) thì anh chị đổi bằng số nào? Số đó lấy từ đâu, ai
cung cấp?**
Ví dụ để hiểu câu hỏi: mua theo lít, định mức lại ghi theo gam.

Trả lời: ………………………………

**2.12 Từ số thành phẩm cần làm, anh chị tính ra lượng ruột và lượng vật tư cần gửi đi như thế nào? Có cộng phần hao hụt vào
lúc tính không?**
Vòng 1 câu KHO-4.10 ghi có bước quy đổi nhu cầu ruột từ quy cách và số lượng; câu này hỏi cách tính.
Ví dụ để hiểu câu hỏi: đơn 1.000 chai 500 ml thì cần bao nhiêu kg ruột, bao nhiêu nắp, bao nhiêu nhãn.

Trả lời: ………………………………

**2.13 Trong định mức, mỗi loại vật tư ghi theo đơn vị nào? Khi đơn vị trong định mức khác đơn vị đếm tồn thì ai đổi, đổi lúc
nào?**
Ví dụ để hiểu câu hỏi: định mức ghi số gam cho một chai, kho lại đếm tồn theo kg.

Trả lời: ………………………………

**2.14 Khi đối chiếu tồn hoặc giao nhận với nơi gia công mà hai bên dùng đơn vị khác nhau, ai đổi số, đổi theo hệ số nào, hệ số
đó ghi ở đâu?**

Trả lời: ………………………………

**2.15 Khi hệ số đổi của một mã thay đổi thì số đang tồn, đơn đang chạy và số liệu các tháng trước được xử lý thế nào?**
Ví dụ để hiểu câu hỏi: nhà cung cấp đổi từ 24 chai một thùng sang 20 chai một thùng, trong kho vẫn còn thùng loại cũ.

Trả lời: ………………………………

**2.16 Khi xem tồn kho hoặc báo cáo, anh chị muốn thấy số theo đơn vị nào? Có cần thấy cùng lúc hai đơn vị không?**
Ví dụ để hiểu câu hỏi: xem tồn chai theo thùng và chai lẻ, như 10 thùng 5 chai.

Trả lời: ………………………………

---

## 3. Trạng thái của mã

Vòng 1 câu SP-2.3 anh chị trả lời không cần quan tâm cột tình trạng trong sổ quản lý nhãn mác. Mục này không hỏi cột đó, mà hỏi
**tình trạng thật** của một mã trong công việc, vì phần mềm cần biết mã nào được lên đơn, mã nào phải chặn.

**3.1 Một mã hàng hóa hoặc vật tư bao bì, từ lúc khai tới lúc không dùng nữa, đi qua những tình trạng nào? Ai đổi tình trạng,
đổi khi nào?**
Ví dụ để hiểu câu hỏi: mã vừa khai chưa duyệt, mã đang dùng, mã tạm dừng chờ xử lý, mã không dùng nữa.

Trả lời: ………………………………

**3.2 Một mã đang có đơn gia công chạy mà phát hiện vấn đề thì xử lý thế nào? Ai quyết định dừng hay chạy tiếp? Trong lúc chờ,
mã đó có được lên đơn mới không?**
Ví dụ để hiểu câu hỏi: công bố của sản phẩm hết hạn, nhãn in sai thông tin pháp lý, nguyên liệu không đạt kiểm nghiệm.

Trả lời: ………………………………

**3.3 Một mã vật tư bao bì không dùng nữa mà vẫn còn tồn thì xử lý số tồn đó thế nào? Ai quyết định?**
Ví dụ để hiểu câu hỏi: nhãn đổi mẫu mới, kho còn nhiều nhãn mẫu cũ.

Trả lời: ………………………………

**3.4 Có khi nào xóa hẳn một mã không? Nếu có, trong trường hợp nào và ai được xóa?**
Ví dụ để hiểu câu hỏi: mã khai nhầm, mã khai trùng với mã đã có.

Trả lời: ………………………………

---

## 4. Cấu trúc giá

Vòng 1 (SP-6.1 đến SP-6.8) anh chị đã trả lời công thức giá vốn, nguồn lấy giá từng khoản, giá sau VAT, ba lúc tính giá. Mục này
chỉ hỏi những chỗ còn thiếu.

**4.1 Giá vốn sản xuất và giá vốn kinh doanh đã thống nhất thành một chưa? Nếu chưa, hai giá khác nhau ở những khoản nào?**
Vòng 1 câu SP-6.5 ghi *sắp tới sẽ được thống nhất*.

Trả lời: ………………………………

**4.2 Khi giá một nguyên liệu hoặc vật tư bao bì thay đổi, những mã hàng hóa nào phải tính lại giá vốn? Ai tính lại, trong bao
lâu, báo cho ai?**
Ví dụ để hiểu câu hỏi: giá một mã chai tăng, chai đó đang dùng cho nhiều mã hàng hóa.

Trả lời: ………………………………

**4.3 Giá vốn của một mã sau mỗi lần tính được lưu ở đâu? Có giữ lại các lần tính trước để so sánh không?**

Trả lời: ………………………………

**4.4 Phí vận chuyển được tính vào đâu: vào giá vốn, vào giá bán, hay ghi thành khoản riêng? Ai chốt?**
Vòng 1 câu KHO-6.1 ghi giá nhập kho chưa gồm phí vận chuyển.

Trả lời: ………………………………

---

## 5. Kho

Vòng 1 anh chị đã trả lời các loại kho (KHO-1.1), thông tin của một kho (KHO-2.2), chính sách kho nơi gia công (KHO-2.8), khóa
sổ (KHO-7.6), và gửi danh sách kho ngày 04/12. Mục này hỏi những việc chưa có.

**5.1 Khi bắt đầu làm với một nơi gia công mới, kho của họ được tạo thế nào? Ai tạo, cần thông tin gì, ai duyệt?**
Ví dụ để hiểu câu hỏi: kho thường và kho hàng lỗi của nơi gia công mới.

Trả lời: ………………………………

**5.2 Chuyển kho giữa hai công ty nội bộ khác nhau cần làm thêm những gì so với chuyển kho trong cùng một công ty?**
Vòng 1 câu KHO-4.4 đã chốt chuyển thương hiệu hoặc công ty phải có phiếu chuyển có duyệt; còn thiếu chứng từ đi kèm.
Ví dụ để hiểu câu hỏi: hóa đơn, phiếu xuất trên Misa, biên bản giao nhận.

Trả lời: ………………………………

**5.3 Anh chị có kiểm kê kho không? Nếu có: kho nào, bao lâu một lần, ai đếm, đếm xong lệch số thì xử lý thế nào?**
Ví dụ để hiểu câu hỏi: kiểm kê khác đối chiếu với nơi gia công; kiểm kê là đếm hàng thật trên kệ.

Trả lời: ………………………………

**5.4 Ngoài QLSX, còn ai duyệt phiếu kho? Phiếu nào cần thêm người duyệt, và khi QLSX vắng thì ai duyệt thay?**
Vòng 1 câu KHO-7.4 ghi Điều phối lập phiếu, QLSX duyệt.
Ví dụ để hiểu câu hỏi: phiếu có giá trị lớn, phiếu chuyển sang công ty khác.

Trả lời: ………………………………

---

## 6. Tồn kho

**6.1 Hàng mua về mà chưa có hóa đơn thì anh chị ghi gì, ghi ở đâu? Khi có hóa đơn thì làm tiếp những gì?**
Vòng 1 câu KHO-6.2 ghi phải có hóa đơn mới nhập kho, còn câu KHO-1.7 có loại *nhập tạm (mua về chưa kiểm duyệt)*.

Trả lời: ………………………………

**6.2 Hàng lỗi, hư hỏng thực tế anh chị ghi thế nào trong sổ kho?**
Vòng 1 câu KHO-1.4 ghi hàng lỗi là một loại tồn trong cùng kho, nhưng chính sách kho của nơi gia công có mã kho thường và mã kho
lỗi riêng.

Trả lời: ………………………………

**6.3 Nguyên liệu, bán thành phẩm, thành phẩm: số lô lấy từ đâu, ghi ở tệp nào, cột nào? Hạn dùng ghi thế nào?**
Vòng 1 câu KHO-2.9 đã chốt vật tư bao bì không cần số lô, nên câu này không hỏi vật tư bao bì.

Trả lời: ………………………………

**6.4 Khi cần biết một lô thành phẩm làm từ lô nguyên liệu nào (hoặc ngược lại), hiện anh chị tìm bằng cách nào? Mất khoảng bao
lâu?**
Ví dụ để hiểu câu hỏi: khách báo một lô thành phẩm có vấn đề, cần biết lô đó dùng nguyên liệu của lần nhập nào.

Trả lời: ………………………………

**6.5 Khi tính tồn có thể sản xuất, trường hợp nào được tính cả phần tồn tạm? Ai quyết định?**
Vòng 1 câu KHO-7.1 ghi tồn có thể sản xuất là tồn thực tế trừ đơn dự trù, đơn đang sản xuất, tùy trường hợp tính cả tồn tạm.

Trả lời: ………………………………

**6.6 Khi bắt đầu dùng phần mềm, số tồn đầu kỳ nên lấy ở mốc ngày nào, từ tệp nào? Vì sao chọn mốc đó?**
Vòng 1 câu KH-6.4 anh chị đã chốt tồn kho phải đưa vào phần mềm; còn thiếu mốc lấy số.

Trả lời: ………………………………

---

## 7. Các quy trình có dùng dữ liệu sản phẩm

Vòng 1 câu KH-2.4 anh chị cho biết các quy trình đang chạy đúng như bản đã ban hành. Mục này không hỏi lại các bước trong quy
trình, mà hỏi **phần trước và sau** khi nhập dữ liệu, là phần team DX cần để làm màn hình và viết hướng dẫn sử dụng.

Mỗi quy trình dưới đây trả lời năm ý:
- **a)** Việc gì xảy ra thì bắt đầu? Ai gửi yêu cầu, gửi qua đâu?
- **b)** Trước khi nhập vào sheet, anh chị phải chuẩn bị, kiểm tra gì, cần giấy tờ gì?
- **c)** Nhập xong thì ai dùng kết quả tiếp theo? Báo cho họ bằng cách nào?
- **d)** Bước nào hay sai hoặc hay phải làm lại?
- **e)** Khi làm trên phần mềm, ai sẽ là người nhập chính, ai duyệt?

**7.1 Khai mã mới.**
Vòng 1 anh chị đã trả lời: các bước theo sheet *2. QT KHAI BÁO SX* (SP-4.2); thứ tự khai nguyên liệu, rồi bán thành phẩm, rồi
thành phẩm (SP-4.3); QLSX duyệt (SP-8-3); có loại mã chỉ dùng trong Sản xuất, bỏ bước tạo trên Misa (SP-4.2). Câu này chỉ hỏi
năm ý a đến e; mỗi loại mã làm khác nhau thì ghi riêng, và ghi thêm đó là những loại mã nào không cần tạo trên Misa.

Trả lời: ………………………………

**7.2 Sửa thông tin mã, tạo mã có hậu tố.**
Vòng 1 anh chị đã trả lời: chỉ QLSX được sửa, người khai gửi yêu cầu, chỉ sửa khi có sai sót; có thay đổi thì khai mã mới hoặc
định mức mới (SP-7.8, SP-4.6); mã hậu tố là một mã riêng có ghi mã gốc. Câu này hỏi năm ý a đến e, và thêm: mã có hậu tố (ví
dụ HH0223.1) khác mã gốc ở điểm nào, hai mã tồn kho riêng hay chung.

Trả lời: ………………………………

**7.3 Lập định mức (vật tư bao bì, bán thành phẩm, thành phẩm, thuế).** Định mức nào làm khác nhau thì ghi riêng.

Trả lời: ………………………………

**7.4 Khảo sát và duyệt giá vốn.**

Trả lời: ………………………………

**7.5 Nhập kho.** Nhập mua, nhập sau phối, nhập tạm làm khác nhau thì ghi riêng.

Trả lời: ………………………………

**7.6 Xuất vật tư theo đơn thành phẩm.** Ghi thêm: một dòng xuất đi qua những trạng thái nào, ai đổi trạng thái, đổi khi nào. Vòng 1
câu KHO-1.8 và sheet Admin ghi danh sách trạng thái khác nhau.

Trả lời: ………………………………

**7.7 Đối chiếu tồn với nơi gia công và chốt số cuối tháng.**

Trả lời: ………………………………

---

## 8. Báo cáo

**8.1 Ba báo cáo về sản phẩm hoặc tồn kho anh chị cần nhất là báo cáo nào? Mỗi báo cáo ghi: ai xem, xem lúc nào, xem để quyết định
việc gì.**
Vòng 1 anh chị đánh dấu cả 11 báo cáo kho và 7 báo cáo sản phẩm là dùng thường xuyên; câu này để xếp thứ tự làm.

Trả lời: ………………………………

---

## 9. Hướng dẫn người mới

**9.1 Người mới vào phòng được hướng dẫn làm các việc ở mục 7 bằng cách nào? Ai hướng dẫn? Có tài liệu hướng dẫn nào đang dùng
không?**
Team DX muốn dùng lại tài liệu sẵn có khi viết hướng dẫn cho phần mềm.

Trả lời: ………………………………

**9.2 Người mới thường mất bao lâu để tự làm được? Việc nào người mới hay làm sai nhất?**

Trả lời: ………………………………
