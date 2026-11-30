# CÂU HỎI PHẦN KHO

| | |
|---|---|
| Bản | 2.0 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

**Bộ tài liệu.** Team DX là nhóm chuyển đổi số của công ty, phụ trách làm phần mềm quản lý nội bộ. Tài liệu này thuộc bộ ba tài
liệu team DX gửi phòng Sản xuất: kế hoạch gợi ý và cách làm việc (nên đọc trước, vì ghi rõ mục đích và cách làm), câu hỏi phần Sản
phẩm, câu hỏi phần Kho.

**Mục đích của tài liệu này.** Team DX cần trả lời được một câu hỏi lớn: *phòng Sản xuất quản lý kho như thế nào?* Câu hỏi lớn chia
thành bảy nội dung, mỗi nội dung là một mục:

1. Kho, tồn kho, giao dịch kho được **định nghĩa** ra sao.
2. Mỗi loại dữ liệu kho gồm những thông tin gì (**cấu trúc dữ liệu**).
3. Mỗi thông tin **đang ghi ở tệp, sheet nào**.
4. Có những **quy trình** nào liên quan.
5. Có những **báo cáo** nào liên quan.
6. **Giá trị** hàng tồn được xác định thế nào.
7. Những **nguyên tắc** phải tuân theo.

Team DX cần hiểu để mọi phiếu nhập, xuất, chuyển kho trên phần mềm đều mang đủ thông tin hàng và giá trị của hàng. Vòng này hỏi kỹ
kho vật tư bao bì và giá trị tồn; kho nguyên liệu, bán thành phẩm, thành phẩm chỉ hỏi ở mức khung, sẽ hỏi kỹ khi tới lượt.

**Trả lời xong thì được gì.** Team DX gom câu trả lời thành bản mô tả kho và gửi lại để anh chị xác nhận. Bản đã xác nhận là căn
cứ để làm phần mềm phần Kho: phần mềm làm đúng theo những gì ghi trong đó; điều nào chưa xác nhận thì chưa làm.

**Cách trả lời.** Câu hỏi in đậm. Dưới mỗi câu, phần chữ nghiêng là cách team DX đang hiểu và nguồn. Trong 55 câu, team DX đã
ghi cách hiểu cho 39 câu; còn 16 câu chưa rõ.

- Câu có *Team DX đang hiểu*: nhờ anh chị ghi đúng hay chưa đúng, và viết rõ thêm những chỗ team DX hiểu chưa đủ. Phần này team DX
  đọc từ biểu mẫu và khảo sát nên có thể thiếu hoặc khác với cách làm thật.
- Câu ghi *Chưa rõ*: nhờ anh chị viết câu trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi ở vòng sau.
- Câu nào thuộc phòng ban khác, anh chị chỉ cần ghi tên phòng và người nên gặp; team DX sẽ hỏi trực tiếp.
- Mục 8 là những điều team DX đã ghi nhận từ khảo sát tháng 10; anh chị chỉ cần sửa dòng nào không còn đúng.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm.

## Mục lục

1. [Định nghĩa](#1-định-nghĩa)
2. [Cấu trúc dữ liệu kho](#2-cấu-trúc-dữ-liệu-kho)
3. [Thông tin đang ghi ở đâu](#3-thông-tin-đang-ghi-ở-đâu)
4. [Quy trình liên quan](#4-quy-trình-liên-quan)
5. [Báo cáo liên quan](#5-báo-cáo-liên-quan)
6. [Giá trị hàng tồn](#6-giá-trị-hàng-tồn)
7. [Nguyên tắc](#7-nguyên-tắc)
8. [Điều đã ghi nhận từ khảo sát tháng 10](#8-điều-đã-ghi-nhận-từ-khảo-sát-tháng-10)

## 1. Định nghĩa

- **1.1 Phòng Sản xuất đang theo dõi những loại kho nào?**
  > *Team DX đang hiểu: Bốn nhóm:*
  > - *Kho của DEGO tại Cần Thơ, chia theo loại hàng: nguyên liệu, bán thành phẩm, vật tư bao bì, thành phẩm, và một kho hàng
  >   lỗi.*
  > - *Kho thành phẩm Dr.Xanh: kho chính và kho hàng lỗi thu về.*
  > - *Kho tại từng nơi gia công: mỗi nơi một kho thường (`KHO NCC_` + tên) và một kho hàng lỗi (`KHO NCCXL_` + tên).*
  > - *Kho ảo dùng khi xử lý sự cố: Phát sinh, Tiêu hủy, Xuất chi phí.*
  > - *Còn ba điều chưa rõ: có kho nào được coi là kho tổng không; `KHO SX_VTBB` là kho gì; Agri Future và kho nhà cung cấp
  >   AGRIFUTURE có phải một kho không (hai tên dùng chung một mã kho).*
  >
  > *Nguồn: sheet DATA 1 của hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.2 Thương hiệu trên sổ kho nghĩa là gì?**
  > *Team DX đang hiểu: Thương hiệu là chủ hàng nội bộ: IDA, ABA, DEGO, DR XANH, BAMBOO, N2SBIO, LAB, và giá trị Dùng chung cho
  > nguyên liệu chưa gắn cho thương hiệu nào. Cùng một mã ở cùng một kho có thể thuộc nhiều thương hiệu, mỗi thương hiệu một dòng
  > tồn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › HƯỚNG DẪN, TỒN KHO (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.3 Có những loại tồn nào?**
  > *Team DX đang hiểu: Bốn loại:*
  > - *Tồn thực tế: nhập thực tế trừ xuất thực tế; là số dùng để đối chiếu với nơi gia công.*
  > - *Tồn tạm: hàng đã phát sinh nhưng chưa nhập hoặc xuất thật, vì chưa kiểm duyệt hoặc chưa chốt số cho đơn.*
  > - *Tồn lỗi: hàng nhập lỗi, hư hỏng trừ hàng đã xuất xử lý.*
  > - *Tồn có thể sản xuất: phần còn dùng được cho đơn mới sau khi trừ lượng đã giữ cho đơn chưa sản xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO, TỒN KHO MẪU 9.10 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.4 Hàng lỗi được theo dõi ở kho riêng, hay là một loại tồn trong cùng kho?**
  > *Team DX đang hiểu: Team DX thấy cả hai cách trong biểu mẫu: danh mục có kho hàng lỗi riêng cho từng nơi gia công, nhưng sổ
  > tồn cũng có cột tồn lỗi và loại nhập lỗi ngay trong kho thường. Anh chị đang theo cách nào?*
  >
  > *Nguồn: sheet DATA 1; tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.5 Tồn theo Sản xuất và tồn theo Kinh doanh khác nhau thế nào? Sổ nào là gốc để đối chiếu với nơi gia công?**
  > *Team DX đang hiểu: Là hai sổ tồn bán thành phẩm cùng cấu trúc. Sổ Sản xuất trừ theo quy cách thực tế đóng; sổ Kinh doanh trừ
  > theo quy cách Kinh doanh nắm. Phần chênh là do đóng tối ưu thể tích, đang đưa vào chi phí Kinh doanh. Sổ nào là gốc để đối
  > chiếu thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 8 và 8.1 Tồn kho SX, 9 và 9.1 Tồn kho Kinh doanh (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.6 Tồn nội bộ và tồn thuế khác nhau thế nào?**
  > *Team DX đang hiểu: Sổ trên Drive là dữ liệu nội bộ, theo thương hiệu. Tồn thuế nằm ở Misa Thuế, theo từng công ty và chỉ thay
  > đổi khi có hóa đơn. Trước khi duyệt đơn, chuyển kho, xuất bán phải kiểm đủ cả hai phía (ngày đủ nội bộ, ngày đủ thuế).*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.7 Có những loại nhập kho nào?**
  > *Team DX đang hiểu: Mười loại: nhập mua (đã kiểm duyệt); nhập sau phối (bán thành phẩm có được sau khi phối); nhập chuyển kho;
  > nhập cho / tặng; nhập đổ thu / dư sau sản xuất; nhập khác; nhập tạm (mua về chưa kiểm duyệt); nhập lỗi / hư hỏng; nhập đầu kỳ;
  > nhập đầu kỳ lỗi.*
  >
  > *Nguồn: sheet DATA 1 của hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.8 Có những loại xuất kho nào?**
  > *Team DX đang hiểu: Hai nhóm:*
  > - *Xuất theo đơn thành phẩm, đi qua các trạng thái: xuất SX tạm (chưa chốt số) → xuất sản xuất → xuất hoàn thành; hoặc hủy
  >   đơn.*
  > - *Xuất ngoài sản xuất: chuyển kho; cho / tặng; mẫu thử; xuất tạm; xử lý hàng lỗi / hư hỏng; hao hụt / đổ bỏ; nguyên liệu đi
  >   phối bán thành phẩm; xuất bán (giữa các thương hiệu, hoặc cho nơi gia công khi họ làm lỗi, làm mất hàng); xuất khác.*
  >
  > *Nguồn: sheet DATA 1; tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX, XUẤT KHO VTBB NGOÀI SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.9 Thành phẩm có những loại giao dịch nào?**
  > *Team DX đang hiểu: Bảy loại: nhập thành phẩm, nhập mẫu, nhập dư, chuyển kho, trả hàng, xuất xử lý, nhập sau xử lý.*
  >
  > *Nguồn: sổ NHẬP-XUẤT TP của Điều phối thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

## 2. Cấu trúc dữ liệu kho

- **2.1 Tồn kho đang được theo dõi theo những thông tin nào?**
  > *Team DX đang hiểu: Theo ba thông tin: kho + thương hiệu + mã hàng. Tên hàng và đơn vị tính chỉ để hiển thị, không dùng để
  > khớp. Nguyên liệu, bán thành phẩm theo dõi thêm theo lô: số lô, ngày sản xuất, hạn dùng, số CAS, kết quả Lab, trạng thái dùng
  > được hay không.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › HƯỚNG DẪN; tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.2 Danh mục kho ghi những thông tin gì?**
  > *Team DX đang hiểu: Tên kho viết tắt, mã kho (lấy từ Misa), thông tin người nhận, địa chỉ kho, định nghĩa.*
  >
  > *Nguồn: sheet DATA 1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.3 Một dòng nhập kho vật tư bao bì ghi những thông tin gì? Cột nào bắt buộc, cột nào đã bỏ?**
  > *Team DX đang hiểu: Người ghi nhập: ngày nhập, phân loại nhập, kho, thương hiệu, mã vật tư, lượng nhập, mã đơn mua trên Misa,
  > ảnh phiếu nhập. Sổ tự tra từ kết quả mua của Thu mua: đơn vị nhận hóa đơn, số hóa đơn, tên trên hóa đơn, nhà cung cấp, giá.
  > Cột nào bắt buộc và cột nào đã bỏ thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB, DATA THU MUA TRẢ KQ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.4 Một dòng xuất vật tư bao bì theo đơn ghi những thông tin gì?**
  > *Team DX đang hiểu: Phân loại, kho xuất, mã đơn (nơi gia công, thương hiệu, mã hàng, số lượng đặt tự hiện), mã định mức (tự
  > bung ra từng vật tư kèm định mức trên một thành phẩm), lượng đang xuất tạm, lượng xuất thực tế theo từng lần nơi gia công có
  > thành phẩm (sổ có chỗ cho tối đa 3 lần), cảnh báo xuất âm kho.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.5 Một phiếu chuyển kho ghi những thông tin gì?**
  > *Team DX đang hiểu: Kho xuất, kho nhập, phân loại, từng dòng hàng với số lượng yêu cầu và số lượng thực xuất; ký Trưởng bộ
  > phận, người lập, Kế toán. Trên sổ là một dòng xuất chuyển kho và một dòng nhập chuyển kho, kèm tài xế, số xe.*
  >
  > *Nguồn: mẫu 6. Phiếu đề nghị chuyển trong hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.6 Sổ nguyên liệu – bán thành phẩm và sổ thành phẩm ghi thêm những gì so với sổ vật tư bao bì? (mức khung)**
  > *Team DX đang hiểu: Team DX hiểu ngắn gọn:*
  > - *Nhập nguyên liệu, bán thành phẩm: thêm giá và thành tiền trên từng dòng, số lô, ngày sản xuất, hạn dùng, số CAS, kết quả
  >   Lab, hàm lượng thực tế.*
  > - *Xuất bán thành phẩm theo đơn: thêm quy cách thực tế, tỷ trọng, số lô, trạng thái duyệt (đủ tồn, chuyển kho, mua, tồn tại
  >   nơi gia công, chờ phối); lượng trừ tính theo hai cách Sản xuất và Kinh doanh.*
  > - *Thành phẩm: mã đơn, kho xuất (nơi gia công), kho nhận, loại giao dịch, số thùng và số lẻ, mã lô, số hóa đơn, ngày sản xuất,
  >   hạn dùng, kết quả Lab, biển số xe.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP, 6.1 Xuất kho theo ĐH thành phẩm; sổ NHẬP-XUẤT TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.7 Mức tồn tối thiểu và lượng đặt tối thiểu ghi theo gì, dùng thế nào, ai đặt?**
  > *Team DX đang hiểu: Vật tư bao bì ghi theo mã + kho: mức tồn tối thiểu, lượng đặt tối thiểu (lấy của nhà cung cấp có mức nhỏ
  > nhất), nhà cung cấp phụ trách, thương hiệu, số đang đặt chưa về. Tồn nhỏ hơn mức tối thiểu thì báo cần đặt; số đề xuất đặt làm
  > tròn lên theo lượng đặt tối thiểu. Sổ nguyên liệu – bán thành phẩm dùng ngưỡng chung cho mọi mã (trên 500 an toàn, 200 đến 500
  > theo dõi, dưới 200 cần nhập). Ai đặt và ai được sửa các mức này thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › THÔNG TIN; tệp BC VTBB › MIN MOQ; tệp XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.8 Chính sách kho của từng nơi gia công ghi những thông tin gì?**
  > *Team DX đang hiểu: Có tính phí lưu kho hay không, cách tính phí (theo pallet hoặc m² mỗi tháng, hoặc theo thùng mỗi ngày), số
  > ngày lưu kho miễn phí, tỷ lệ hao hụt cho phép, số ngày sản xuất.*
  >
  > *Nguồn: sheet DATA 1; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.9 Vật tư bao bì có cần theo dõi theo lô không?**
  > *Chưa rõ. Sổ vật tư bao bì chưa thấy cột lô.*

  Anh chị trả lời: ………………………………

## 3. Thông tin đang ghi ở đâu

- **3.1 Mỗi loại dữ liệu kho đang ghi ở tệp và sheet nào?**
  > *Team DX đang hiểu: Theo các biểu mẫu:*
  > - *Danh mục kho, loại giao dịch: sheet DATA 1 của hai tệp xuất nhập tồn.*
  > - *Vật tư bao bì: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB, XUẤT KHO VTBB SX, XUẤT KHO VTBB NGOÀI SX, TỒN KHO, TỒN KHO THEO
  >   KỲ, THÔNG TIN.*
  > - *Nguyên liệu, bán thành phẩm: tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP, 6. Xuất kho ngoài sản xuất, 6.1 Xuất kho theo ĐH
  >   thành phẩm, 4. DS PHỐI BTP, 4.1 LSX BTP, 8 và 8.1 Tồn kho SX, 9 và 9.1 Tồn kho Kinh doanh.*
  > - *Thành phẩm: sổ NHẬP-XUẤT TP của Điều phối thành phẩm.*
  > - *Đối chiếu với nơi gia công: các sheet DỮ LIỆU NCC, ĐỐI CHIẾU NCC, ĐỐI CHIẾU CÁC LẦN, LỊCH SỬ ĐỐI CHIẾU của hai tệp xuất
  >   nhập tồn; Drive QLDL › 7. Đối chiếu tồn kho.*
  > - *Báo cáo: tệp BC VTBB.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.2 Ai là chủ của từng sổ kho?**
  > *Team DX đang hiểu: Điều phối VTBB giữ sổ vật tư bao bì; Điều phối NL/BTP giữ sổ nguyên liệu, bán thành phẩm; Điều phối thành
  > phẩm giữ sổ thành phẩm; QLDL tổng hợp đối chiếu bốn nhóm (vật tư bao bì, bán thành phẩm, thành phẩm, hàng lỗi) và ghi phí lưu
  > kho, hao hụt.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.3 Có những mẫu phiếu in nào?**
  > *Team DX đang hiểu: Các mẫu team DX đã đọc: phiếu đề nghị mua hàng hóa dịch vụ, phiếu đề nghị xuất bán nội bộ, phiếu yêu cầu
  > xuất hóa đơn, phiếu đề nghị xuất, phiếu đề nghị nhập, phiếu đề nghị chuyển, phiếu đề nghị đưa vào chi phí, phiếu định mức vật
  > tư bao bì thành phẩm; thêm phiếu nhập kho thành phẩm và phiếu xuất kho bán hàng của Điều phối thành phẩm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › các sheet phiếu 1 đến 9 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.4 Khi số liệu lệch nhau, anh chị lấy sổ nào làm chuẩn: sổ Drive của phòng, Misa, hay biên bản của nơi gia công?**
  > *Chưa rõ. Team DX mới biết sổ Drive là sổ nội bộ, Misa có sổ nội bộ và sổ thuế, còn việc kiểm tồn dựa trên biên bản của nơi
  > gia công.*

  Anh chị trả lời: ………………………………

- **3.5 Mẫu TỒN KHO MẪU 9.10 có phải là mẫu sẽ thay sổ TỒN KHO hiện tại không?**
  > *Chưa rõ. Team DX thấy mẫu này gộp đối chiếu, cân đối hàng và hàng lỗi trên cùng một dòng mã + kho, và có ở cả hai tệp xuất
  > nhập tồn.*

  Anh chị trả lời: ………………………………

## 4. Quy trình liên quan

- **4.1 Có những quy trình kho nào?**
  > *Team DX đang hiểu: Mười quy trình: (1) nhập vật tư bao bì; (2) xuất vật tư bao bì theo đơn; (3) xuất ngoài sản xuất; (4)
  > chuyển kho; (5) đối chiếu tồn với nơi gia công; (6) xử lý hàng lỗi, hao hụt; và bốn quy trình làm ở phần việc sau: (7) nhập
  > nguyên liệu, bán thành phẩm; (8) phối bán thành phẩm; (9) xuất bán thành phẩm theo đơn; (10) nhận thành phẩm. Trong tệp QUY
  > TRÌNH SẢN XUẤT, các việc này nằm ở quy trình số 8 và 9.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB; hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.2 Nhập kho vật tư bao bì diễn ra thế nào?**
  > *Team DX đang hiểu: Thu mua mua hàng và báo ngày hàng về (trong ngày hoặc trước 1 ngày) → kho nơi gia công nhận, gửi chứng từ
  > có chữ ký hai bên và ảnh lô hàng → Điều phối VTBB ghi dòng nhập, nhập mã đơn mua trên Misa → sổ tự tra hóa đơn và giá từ kết
  > quả mua của Thu mua → đính ảnh phiếu nhập. Hàng đã kiểm duyệt thì ghi nhập thực tế; chưa kiểm thì ghi nhập tạm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB; sheet DATA 1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.3 Xuất vật tư bao bì cho sản xuất diễn ra thế nào?**
  > *Team DX đang hiểu: Nhận đơn mới trên sổ điều phối → xác định định mức vật tư bao bì của mã hàng → nhập mã đơn và mã định mức,
  > sổ bung ra từng vật tư → tổng cần xuất = định mức × số lượng đặt nơi gia công → kiểm tồn: đủ thì báo Đủ VTBB; thiếu thì đề
  > xuất chuyển kho, xuất bán nội bộ hoặc mua → đơn được duyệt thì ghi xuất SX tạm → mỗi lần nơi gia công có thành phẩm thì chuyển
  > phần tương ứng sang xuất thực tế (= định mức × số thành phẩm lần đó) → đơn xong thì xuất hoàn thành. Phiếu xuất lập trước hoặc
  > cùng ngày lệnh sản xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX (kể cả ghi chú đầu sheet), BDM VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.4 Chuyển kho diễn ra thế nào, lập chứng từ gì?**
  > *Team DX đang hiểu: Kinh doanh chốt loại hàng, số lượng, kho và cách vận chuyển → báo nơi gia công trước 1 ngày, gửi đề nghị
  > xuất cho kho xuất và đề nghị nhập cho kho nhận → trong ngày nhận bản chụp phiếu có chữ ký hai bên → cập nhật số thực xuất,
  > thực nhận → gửi chứng từ cho Kế toán. Cùng công ty thì lập phiếu chuyển kho nội bộ; khác công ty thì phía thuế lập yêu cầu
  > xuất hóa đơn + xuất kho + nhập kho, phía nội bộ lập phiếu xuất bán nội bộ + xuất + nhập.*
  >
  > *Nguồn: mẫu 6. Phiếu đề nghị chuyển; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.5 Bán giữa các thương hiệu (chỉ chuyển số liệu, hàng không di chuyển) diễn ra thế nào?**
  > *Team DX đang hiểu: Kinh doanh chốt số lượng chia lại → kiểm tồn trên Misa thuế và Misa nội bộ → lập chứng từ nội bộ (phiếu
  > xuất bán nội bộ) và chứng từ thuế (yêu cầu xuất hóa đơn).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB; mẫu 2. Phiếu đề nghị xuất bán nội bộ, 3. Phiếu yêu cầu xuất hóa đơn (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.6 Đối chiếu tồn với nơi gia công diễn ra thế nào, bao lâu một lần?**
  > *Team DX đang hiểu: Hằng tháng hoặc theo đơn. Dán số liệu nơi gia công gửi vào bảng (mã và tên theo cách gọi của họ, tự đổi
  > sang mã DEGO) → so số giao dịch và số tồn trên đúng kho đó → sổ tự kết luận Khớp / Lệch / Không tìm thấy, dung sai là tỷ lệ
  > hao hụt cho phép của nơi đó → so với lần gửi trước → lập biên bản giải trình chênh lệch và biên bản xác nhận tồn → QLSX duyệt
  > và ký. Chỗ còn khó: mỗi nơi gia công gửi theo mẫu riêng và dùng mã riêng; chưa theo dõi được việc xử lý sau đối chiếu. DEGO có
  > tự cử người đếm tại kho nơi gia công không thì chưa rõ.*
  >
  > *Nguồn: các sheet DỮ LIỆU NCC, ĐỐI CHIẾU NCC, ĐỐI CHIẾU CÁC LẦN, LỊCH SỬ ĐỐI CHIẾU; mục lục tệp XUẤT NHẬP TỒN - VTBB; Drive
  > QLDL › 7. Đối chiếu tồn kho (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.7 Hao hụt được xử lý thế nào?**
  > *Team DX đang hiểu: Phát hiện khi đối chiếu định kỳ hoặc khi sản xuất → nơi gia công xác định nguyên nhân → so với tỷ lệ hao
  > hụt cho phép theo hợp đồng. Trong hạn mức: lập phiếu đề nghị đưa vào chi phí (ghi khoản mục và công ty chịu) rồi ghi xuất hao
  > hụt. Vượt hạn mức: nơi gia công đền hàng hoặc đền tiền.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB NGOÀI SX, 7. Phiếu đề nghị đưa vào chi phí (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.8 Hàng lỗi, hư hỏng được xử lý thế nào?**
  > *Team DX đang hiểu: Nhận hình ảnh, số lô, khối lượng, biên bản → chuyển sang kho hàng lỗi → Lab giám định → chốt phương án:
  > tiếp tục dùng, xử lý lại, hủy (nơi gia công thuê đơn vị tiêu hủy, có biên bản), hoặc tái chế (chỉ bán thành phẩm, phải có xác
  > nhận của Pháp lý và Kế toán).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB; sổ sự cố (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.9 Vật tư dư sau một đơn thì để lại nơi gia công cho đơn sau hay nhận về?**
  > *Chưa rõ. Team DX mới thấy phía thuế ghi: dư thì để đơn sau hoặc nơi gia công xuất trả; còn loại nhập đổ thu / dư sau sản xuất
  > có trong danh mục nhưng quy trình ghi là chưa xây dựng.*

  Anh chị trả lời: ………………………………

- **4.10 Bốn quy trình làm ở phần việc sau diễn ra thế nào? (mức khung; team DX sẽ hỏi kỹ khi tới lượt làm)**
  > *Team DX đang hiểu: Team DX hiểu ngắn gọn:*
  > - *Nhập nguyên liệu, bán thành phẩm: hàng về → lấy mẫu gửi Lab → chưa có kết quả thì nhập tạm; đạt thì nhập mua; không đạt thì
  >   nhập lỗi và mở sự cố hoặc đổi trả → ghi dòng nhập theo lô.*
  > - *Phối bán thành phẩm: lập yêu cầu phối theo định mức → QLSX duyệt → xuất nguyên liệu đi phối → nơi gia công phối xong thì
  >   ghi lượng thực phối và chênh lệch → trong sai số cho phép thì nhập kho bán thành phẩm.*
  > - *Xuất bán thành phẩm theo đơn: quy đổi nhu cầu ruột từ quy cách và số lượng → khi nơi gia công có thành phẩm thì trừ thực tế
  >   theo số đã có, phần còn lại là xuất tạm.*
  > - *Nhận thành phẩm: nơi gia công báo có hàng → Điều phối thành phẩm ghi ngày và số sẵn kho (đây cũng là mốc để trừ vật tư) →
  >   Lab đạt thì nhận hàng → kho kiểm → lập phiếu nhập kho thành phẩm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP, 4. DS PHỐI BTP, 6.1 Xuất kho theo ĐH thành phẩm; sổ NHẬP-XUẤT TP (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

## 5. Báo cáo liên quan

Dưới đây là các báo cáo kho team DX thấy trong biểu mẫu. Ba cột cuối nhờ anh chị đánh dấu.

| # | Báo cáo | Nằm ở | Team DX hiểu nó dùng để | Dùng thường xuyên | Thiếu là không làm việc được | Đang phải làm tay |
|---|---|---|---|---|---|---|
| a | Tồn tức thời | *XUẤT NHẬP TỒN - VTBB* › *TỒN KHO* | Xem ngay tồn thực tế, tồn tạm, tồn lỗi theo kho + thương hiệu + mã | | | |
| b | Tồn theo kỳ | *XUẤT NHẬP TỒN - VTBB* › *TỒN KHO THEO KỲ* | Chọn từ ngày đến ngày, xem từng giao dịch và tồn sau giao dịch, cảnh báo tồn âm | | | |
| c | Xuất nhập tồn vật tư bao bì theo tháng, quý, khoảng tùy chọn | Tệp *BC VTBB* | Xem đầu kỳ, nhập, xuất, tồn cuối theo loại hàng, thương hiệu, kho | | | |
| d | Bảng tổng quan và ô kiểm tra dữ liệu | Tệp *BC VTBB* | Xem nhanh giá trị tồn; các ô kiểm tra bằng 0 thì số liệu mới tin được | | | |
| đ | Tồn kho Kinh doanh | *XUẤT NHẬP TỒN NL, BTP* › *9*, *9.1* | Kinh doanh xem tồn từng thương hiệu để quyết điều chuyển, mua dự trù | | | |
| e | Báo cáo cho Kinh doanh | Tệp *BC VTBB* | Lịch sử sử dụng theo định mức, tỷ lệ hao hụt theo loại vật tư và theo nơi gia công, giá thấp nhất / cao nhất 5 lần mua | | | |
| g | Tồn lâu, tuổi tồn, chi phí lưu kho ước tính | Tệp *BC VTBB* | Biết hàng nào nằm lâu và đang tốn bao nhiêu | | | |
| h | Đề xuất đặt hàng theo mức tồn tối thiểu và lượng đặt tối thiểu | Tệp *BC VTBB* | Biết mã nào sắp thiếu, cần đặt thêm bao nhiêu | | | |
| i | Báo cáo nguyên liệu, bán thành phẩm | *XUẤT NHẬP TỒN NL, BTP* › *Báo cáo*, *Chi tiết báo cáo*, *Báo cáo xử lý* | Tồn theo kỳ, lô sắp hết hạn, tồn vượt mức, thiếu hóa đơn, sổ theo dõi vấn đề | | | |
| k | Đối chiếu tồn với nơi gia công | Hai tệp xuất nhập tồn › *ĐỐI CHIẾU NCC*, *LỊCH SỬ ĐỐI CHIẾU* | So số của DEGO với số nơi gia công báo, tìm chênh lệch | | | |
| l | Biên bản xác nhận tồn kho cuối kỳ | Mẫu in | Hai bên ký xác nhận số tồn | | | |

- **5.1 Cách hiểu ở bảng trên có đúng không? Nhờ anh chị sửa dòng hiểu sai và đánh dấu ba cột cuối.**
  > *Team DX đang hiểu: Như mười một dòng của bảng; cột Nằm ở là nguồn.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.2 Còn báo cáo kho nào chưa có trong bảng? Báo cáo nào phải gửi cho Kinh doanh, Kế toán hoặc Ban giám đốc?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.3 Báo cáo nguyên liệu, bán thành phẩm (dòng i) đã dùng thật chưa, hay còn đang xây?**
  > *Chưa rõ. Biểu mẫu mới có khung và tên chỉ tiêu, chưa có công thức.*

  Anh chị trả lời: ………………………………

## 6. Giá trị hàng tồn

- **6.1 Giá nhập kho lấy từ đâu? Là giá trước hay sau VAT?**
  > *Team DX đang hiểu: Vật tư bao bì: sổ tự tra giá theo mã đơn mua trên Misa (khớp cùng lúc ngày nhận, mã vật tư, số lượng, mã
  > đơn), giá đã gồm VAT và vận chuyển. Nguyên liệu, bán thành phẩm: nhập giá trên từng dòng nhập, thành tiền = lượng × giá; giá
  > này trước hay sau VAT thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB; tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.2 Giá trị hàng tồn hiện tính theo cách nào?**
  > *Team DX đang hiểu: Đang thấy ba cách ở ba nơi: sổ nguyên liệu – bán thành phẩm tính bình quân gia quyền (tổng thành tiền chia
  > tổng số lượng); sổ vật tư bao bì ghi trung bình cộng giá các lần nhập; báo cáo vật tư bao bì dùng giá thấp nhất / cao nhất.
  > Cách nào là chuẩn?*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP; tệp XUẤT NHẬP TỒN - VTBB › mục lục; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.3 Giá tồn tính riêng từng kho, từng thương hiệu, hay gộp chung? Cùng một mã nằm ở hai kho có giá khác nhau không?**
  > *Team DX đang hiểu: Team DX hiểu là tính riêng theo kho + thương hiệu + mã, giống cách theo dõi số lượng tồn; nhờ anh chị xác
  > nhận.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Sổ tổng hợp tồn kho có giá (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.4 Dòng xuất kho và dòng chuyển kho có ghi đơn giá, thành tiền không? Giá lúc xuất là giá nào?**
  > *Team DX đang hiểu: Sổ nguyên liệu – bán thành phẩm lấy đơn giá xuất bằng đơn giá nhập bình quân. Phiếu đề nghị xuất in ra có
  > cột đơn giá và thành tiền. Sổ xuất vật tư bao bì thì team DX chưa thấy cột giá. Nhập và xuất chuyển kho không được tính vào
  > giá trị nhập, xuất của kỳ; giá trị hàng chuyển đi tính theo giá nào thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất; mẫu 4. Phiếu đề nghị xuất; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.5 Bán thành phẩm nhập sau phối thì giá nhập tính thế nào? Phần chênh lệch khi phối tính vào đâu?**
  > *Chưa rõ. Team DX mới biết giá vốn bán thành phẩm gồm nguyên liệu cấu thành + phí phối + phụ gia + vận chuyển + chi phí khác.*

  Anh chị trả lời: ………………………………

- **6.6 Thành phẩm có được tính giá trị tồn trong sổ của phòng Sản xuất không, hay việc đó thuộc Kế toán?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.7 Giá bình quân tính ngay sau mỗi lần nhập hay tính theo tháng? Giá về muộn hoặc sửa sau thì giá tồn và các phiếu đã xuất có
  tính lại không? Hàng nhập tạm chưa có giá thì ghi thế nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.8 Giá trị tồn của phòng có phải khớp với Misa không? Ai chịu trách nhiệm con số chính thức? Tồn tạm và tồn lỗi có tính vào
  giá trị tồn không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.9 Hàng hết hạn, tồn lâu, hàng lỗi có bị ghi giảm giá trị không? Khi đó ghi nhận thế nào?**
  > *Chưa rõ. Team DX mới biết hao hụt trong hạn mức được đưa vào chi phí; còn việc ghi giảm giá trị hàng hết hạn, tồn lâu thì
  > chưa thấy trong biểu mẫu.*

  Anh chị trả lời: ………………………………

- **6.10 Phiếu xuất bán nội bộ giữa các thương hiệu ghi giá nào?**
  > *Chưa rõ. Team DX mới biết Kinh doanh chốt số lượng chia lại.*

  Anh chị trả lời: ………………………………

- **6.11 Hàng cho tặng khi nhập kho ghi giá thế nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.12 Phí lưu kho có được cộng vào giá trị hàng tồn không?**
  > *Team DX đang hiểu: Phí lưu kho tính theo chính sách của từng nơi gia công; QLDL đối chiếu cuối tháng theo biên bản tồn rồi
  > phân bổ về thương hiệu. Báo cáo vật tư bao bì còn có chi phí lưu kho ước tính bằng giá trị tồn × 1,5% mỗi tháng. Phí này có
  > cộng vào giá trị hàng tồn không thì chưa rõ.*
  >
  > *Nguồn: sheet DATA 1; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.13 Số dư đầu kỳ có kèm đơn giá không?**
  > *Chưa rõ. Team DX thấy sổ nguyên liệu – bán thành phẩm có cột đơn giá đầu kỳ; sổ vật tư bao bì thì chưa rõ.*

  Anh chị trả lời: ………………………………

## 7. Nguyên tắc

- **7.1 Tồn có thể sản xuất được tính thế nào?**
  > *Team DX đang hiểu: Ba cách ở ba nơi: tồn thực tế + tồn tạm (báo cáo vật tư bao bì; tồn tạm âm nghĩa là đã giữ cho đơn); tồn −
  > xuất tạm − đơn chờ xuất (mẫu tồn kho mới); đầu kỳ + nhập − xuất, tồn tạm để riêng (sổ tồn). Anh chị đang dùng cách nào?*
  >
  > *Nguồn: tệp BC VTBB; tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO, TỒN KHO MẪU 9.10 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.2 Khi xuất quá số tồn thì sổ xử lý thế nào? Có lần nào xuất quá tồn hoặc thiếu vật tư mà phát hiện muộn không?**
  > *Team DX đang hiểu: Hiện sổ chỉ cảnh báo: tô đỏ và ghi Tồn âm, người dùng dò lại giao dịch cuối để sửa; không chặn. Đã có lần
  > phát hiện muộn hay chưa thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX, TỒN KHO THEO KỲ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.3 Nếu số thành phẩm nhận về khác số nơi gia công báo thì vật tư trừ theo số nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **7.4 Ai lập, ai duyệt phiếu kho?**
  > *Team DX đang hiểu: Điều phối lập phiếu; QLSX duyệt; Kinh doanh duyệt thêm khi liên quan chi phí của thương hiệu. Có hạn mức
  > giá trị cho từng cấp duyệt không thì chưa rõ.*
  >
  > *Nguồn: các mẫu phiếu trong hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.5 Tỷ lệ hao hụt cho phép lấy từ đâu, và tính trên số lượng hay trên giá trị?**
  > *Team DX đang hiểu: Tỷ lệ cho phép đang ghi ở nhiều nơi: theo từng nơi gia công (theo hợp đồng, có nơi ghi theo thực tế); theo
  > loại vật tư trong báo cáo (ví dụ thùng 2%, nhãn 3%, chai 1%, nắp 1%); và trong chính sách kho. Cách tính cũng có hai kiểu: số
  > lượng hao hụt chia số lượng nhập (sổ tồn), và giá trị hao hụt chia giá trị xuất thực tế (báo cáo). Nơi nào và cách nào là căn
  > cứ để cấn trừ với nơi gia công?*
  >
  > *Nguồn: sheet DATA 1; tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO; tệp BC VTBB › cấu hình; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.6 Có khóa sổ kho theo tháng không? Ai được mở lại?**
  > *Chưa rõ. Biểu mẫu chỉ ghi cuối tháng có thể lưu lại tệp tồn kho để đối chiếu về sau.*

  Anh chị trả lời: ………………………………

## 8. Điều đã ghi nhận từ khảo sát tháng 10

Các điều dưới đây phòng Sản xuất đã trả lời trong khảo sát tháng 10. Team DX ghi lại để anh chị kiểm một lần; dòng nào không còn
đúng thì sửa vào cột cuối, dòng đúng thì để trống.

| # | Điều đã ghi nhận | Nếu không còn đúng, nhờ sửa lại |
|---|---|---|
| 1 | Kho Dr.Xanh là kho chung của các công ty nội bộ, chỉ chứa thành phẩm và hàng lỗi. | |
| 2 | Kho Dr.Xanh nhận hàng, kiểm KCS và ghi vào sheet Kết quả KCS Kho Dr Xanh: ngày nhận, mã hàng, số yêu cầu và số thực nhận, ngày sản xuất, số lô, hạn dùng, phụ kiện, ngoại dạng, số đạt và không đạt. | |
| 3 | Một đơn hoàn thành khi đủ ba điều kiện: nơi gia công đã xuất hóa đơn, hàng đã về kho Dr.Xanh, Lab test đạt. | |
| 4 | Lấy mẫu gửi Lab: bán thành phẩm công ty mang sang nơi gia công thì làm chuyển kho và xuất kiểm mẫu (tính chi phí); hàng nơi gia công cho thì ghi Drive và tự xuất; hàng nơi gia công bán thì mua, nhập kho rồi xuất kiểm (tính chi phí). | |
| 5 | Đối chiếu công nợ làm đầu tháng sau cho tháng trước; chuyên viên Hồ sơ lập, trình Trưởng nhóm Quản lý dữ liệu rồi Trưởng phòng. | |
| 6 | Phiếu phối trộn và phiếu điều chuyển do Trưởng nhóm Điều phối duyệt; vắng thì Trưởng phòng. | |
| 7 | Chi phí do bộ phận nào gây ra thì bộ phận đó ký chịu. | |
| 8 | Thương hiệu không trùng với công ty xuất hóa đơn. | |
