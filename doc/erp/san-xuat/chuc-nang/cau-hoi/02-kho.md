# CÂU HỎI PHẦN KHO

| | |
|---|---|
| Bản | 1.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận; gửi sau khi phần Sản phẩm có trả lời |
| CR liên quan | — |

**Bộ tài liệu và mục đích chung.** Tài liệu này thuộc bộ ba tài liệu team DX gửi phòng Sản xuất: kế hoạch gợi ý và cách làm việc
(nên đọc trước, vì ghi rõ mục đích và cách làm), câu hỏi phần Sản phẩm, câu hỏi phần Kho. Mục đích chung: team DX hiểu đúng cách
anh chị đang làm trước khi làm phần mềm, để phần mềm thay được sheet mà không làm đổi cách làm việc của anh chị ngoài ý muốn.

Sản phẩm và Kho là hai phần team DX đánh giá làm được đầu tiên và là nền cho các quy trình khác. Hai phần này có nhiều phòng ban
cùng tham gia; câu nào thuộc phòng khác, anh chị chỉ cần ghi tên phòng và người nên gặp, team DX sẽ hỏi trực tiếp.

**Mục đích của tài liệu này.** Team DX cần trả lời được một câu hỏi lớn: *phòng Sản xuất quản lý kho như thế nào?* Câu hỏi lớn chia thành bảy phần,
mỗi phần là một mục của tài liệu này:

1. Kho, tồn kho, giao dịch kho được **định nghĩa** ra sao.
2. Mỗi loại dữ liệu kho gồm những thông tin gì (**cấu trúc dữ liệu**).
3. Mỗi thông tin **đang ghi ở tệp, sheet nào**.
4. Có những **quy trình** nào liên quan.
5. Có những **báo cáo** nào liên quan.
6. **Giá trị** hàng tồn được xác định thế nào.
7. Những **nguyên tắc** phải tuân theo.

Hai mục cuối (8, 9) hỏi thêm về khó khăn hiện tại và việc chuẩn bị khi lên phần mềm.

Câu hỏi in đậm. Dưới mỗi câu, phần chữ nghiêng là cách team DX đang hiểu và nguồn. Trong 97 câu, team DX tự trả lời được
61 câu từ khảo sát tháng 10 và từ các biểu mẫu; còn 36 câu chưa rõ.

**Trả lời xong thì được gì.** Team DX gom câu trả lời thành bản mô tả kho và gửi lại để anh chị xác nhận. Bản đã xác nhận là căn
cứ để làm phần mềm phần Kho: phần mềm làm đúng theo những gì ghi trong đó; điều nào chưa xác nhận thì chưa làm.

**Cách trả lời.**

- Câu có *Team DX đang hiểu*: nhờ anh chị ghi đúng hay chưa đúng, và viết rõ thêm những chỗ team DX hiểu chưa đủ. Phần này team DX
  đọc từ biểu mẫu và khảo sát nên có thể thiếu hoặc khác với cách làm thật.
- Câu ghi *Chưa rõ*: nhờ anh chị viết câu trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi ở vòng sau.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm.

## Mục lục

1. [Định nghĩa](#1-định-nghĩa)
2. [Cấu trúc dữ liệu kho](#2-cấu-trúc-dữ-liệu-kho)
3. [Thông tin đang ghi ở đâu](#3-thông-tin-đang-ghi-ở-đâu)
4. [Quy trình liên quan](#4-quy-trình-liên-quan)
5. [Báo cáo liên quan](#5-báo-cáo-liên-quan)
6. [Giá trị hàng tồn](#6-giá-trị-hàng-tồn)
7. [Nguyên tắc](#7-nguyên-tắc)
8. [Khó khăn khi làm bằng sheet](#8-khó-khăn-khi-làm-bằng-sheet)
9. [Chuẩn bị khi lên phần mềm](#9-chuẩn-bị-khi-lên-phần-mềm)

## 1. Định nghĩa

- **1.1 Phòng Sản xuất đang theo dõi những loại kho nào?**
  > *Team DX đang hiểu: Bốn nhóm:*
  > - *Kho của DEGO tại Cần Thơ, chia theo loại hàng: nguyên liệu, bán thành phẩm, vật tư bao bì, thành phẩm, và một kho hàng
  >   lỗi.*
  > - *Kho thành phẩm Dr.Xanh: kho chung của các công ty nội bộ, chỉ chứa thành phẩm và hàng lỗi thu về.*
  > - *Kho tại từng nơi gia công: mỗi nơi một kho thường (`KHO NCC_` + tên) và một kho hàng lỗi (`KHO NCCXL_` + tên).*
  > - *Kho ảo dùng khi xử lý sự cố: Phát sinh, Tiêu hủy, Xuất chi phí.*
  >
  > *Nguồn: sheet DATA 1 của hai tệp xuất nhập tồn (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.2 DEGO có kho tổng không?**
  > *Chưa rõ. Team DX chưa thấy kho nào gọi là kho tổng trong danh mục; chỉ thấy kho Dr.Xanh là kho chung cho thành phẩm.*

  Anh chị trả lời: ………………………………

- **1.3 Thương hiệu trên sổ kho nghĩa là gì?**
  > *Team DX đang hiểu: Thương hiệu là chủ hàng nội bộ: IDA, ABA, DEGO, DR XANH, BAMBOO, N2SBIO, LAB, và giá trị Dùng chung cho
  > nguyên liệu chưa gắn cho thương hiệu nào. Cùng một mã ở cùng một kho có thể thuộc nhiều thương hiệu, mỗi thương hiệu một dòng
  > tồn. Thương hiệu không trùng với công ty xuất hóa đơn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › HƯỚNG DẪN, TỒN KHO (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.4 Có những loại tồn nào?**
  > *Team DX đang hiểu: Bốn loại:*
  > - *Tồn thực tế: nhập thực tế trừ xuất thực tế; là số dùng để đối chiếu với nơi gia công.*
  > - *Tồn tạm: hàng đã phát sinh nhưng chưa nhập hoặc xuất thật, vì chưa kiểm duyệt hoặc chưa chốt số cho đơn.*
  > - *Tồn lỗi: hàng nhập lỗi, hư hỏng trừ hàng đã xuất xử lý.*
  > - *Tồn có thể sản xuất: phần còn dùng được cho đơn mới sau khi trừ lượng đã giữ cho đơn chưa sản xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO, TỒN KHO MẪU 9.10 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.5 Tồn theo Sản xuất và tồn theo Kinh doanh khác nhau thế nào?**
  > *Team DX đang hiểu: Là hai sổ tồn bán thành phẩm cùng cấu trúc. Sổ Sản xuất trừ theo quy cách thực tế đóng; sổ Kinh doanh trừ
  > theo quy cách Kinh doanh nắm (ví dụ chai 450 ml đóng tối ưu 435 ml). Phần chênh là do đóng tối ưu thể tích, đang đưa vào chi
  > phí Kinh doanh.*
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
  >   phối bán thành phẩm; xuất bán; xuất khác.*
  >
  > *Nguồn: sheet DATA 1; tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX, XUẤT KHO VTBB NGOÀI SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.9 Thành phẩm có những loại giao dịch nào?**
  > *Team DX đang hiểu: Bảy loại: nhập thành phẩm, nhập mẫu, nhập dư, chuyển kho, trả hàng, xuất xử lý, nhập sau xử lý.*
  >
  > *Nguồn: sổ NHẬP-XUẤT TP của Điều phối thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.10 `KHO SX_VTBB` trong danh mục là kho gì?**
  > *Chưa rõ. Danh mục có tên kho này nhưng chưa có định nghĩa.*

  Anh chị trả lời: ………………………………

- **1.11 Agri Future và kho nhà cung cấp AGRIFUTURE có phải là một kho không?**
  > *Chưa rõ. Team DX thấy hai tên này dùng chung một mã kho.*

  Anh chị trả lời: ………………………………

## 2. Cấu trúc dữ liệu kho

- **2.1 Tồn kho đang được theo dõi theo những trường nào?**
  > *Team DX đang hiểu: Theo ba trường: kho + thương hiệu + mã hàng. Tên hàng và đơn vị tính chỉ để hiển thị, không dùng để khớp.
  > Nguyên liệu, bán thành phẩm theo dõi thêm theo lô: số lô, ngày sản xuất, hạn dùng, số CAS, kết quả Lab, trạng thái dùng được
  > hay không.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › HƯỚNG DẪN; tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.2 Danh mục kho ghi những thông tin gì?**
  > *Team DX đang hiểu: Tên kho viết tắt, mã kho (lấy từ Misa), thông tin người nhận, địa chỉ kho, định nghĩa.*
  >
  > *Nguồn: sheet DATA 1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.3 Một dòng nhập kho vật tư bao bì ghi những thông tin gì?**
  > *Team DX đang hiểu: Người ghi nhập: ngày nhập, phân loại nhập, kho, thương hiệu, mã vật tư, lượng nhập, mã đơn mua trên Misa,
  > ảnh phiếu nhập. Sổ tự tra từ kết quả mua của Thu mua: đơn vị nhận hóa đơn, số hóa đơn, tên trên hóa đơn, nhà cung cấp, giá đã
  > gồm VAT và vận chuyển.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB, DATA THU MUA TRẢ KQ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.4 Một dòng nhập kho nguyên liệu, bán thành phẩm ghi những thông tin gì?**
  > *Team DX đang hiểu: Số phiếu yêu cầu, ngày nhập, phân loại, kho, thương hiệu, mã, lượng, giá, thành tiền; số lô, ngày sản
  > xuất, hạn dùng, số CAS, kết quả Lab, hàm lượng thực tế; đơn vị nhận hóa đơn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.5 Một dòng xuất vật tư bao bì theo đơn ghi những thông tin gì?**
  > *Team DX đang hiểu: Phân loại, kho xuất, mã đơn (nơi gia công, thương hiệu, mã hàng, số lượng đặt tự hiện), mã định mức (tự
  > bung ra từng vật tư kèm định mức trên một thành phẩm), lượng đang xuất tạm, lượng xuất thực tế theo từng lần nơi gia công có
  > thành phẩm, cảnh báo xuất âm kho.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.6 Một dòng xuất bán thành phẩm theo đơn ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã kho xuất, mã đơn, quy cách thực tế, tỷ trọng, số lô; trạng thái duyệt (Đủ tồn, Chuyển kho, Mua, Tồn
  > NCC, Chờ phối BTP); lượng trừ thực tế và lượng xuất tạm, tính theo hai cách Sản xuất và Kinh doanh.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho theo ĐH thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.7 Một phiếu chuyển kho ghi những thông tin gì?**
  > *Team DX đang hiểu: Kho xuất, kho nhập, phân loại, từng dòng hàng với số lượng yêu cầu và số lượng thực xuất; ký Trưởng bộ
  > phận, người lập, Kế toán. Trên sổ là một dòng xuất chuyển kho và một dòng nhập chuyển kho, kèm tài xế, số xe.*
  >
  > *Nguồn: mẫu 6. Phiếu đề nghị chuyển trong hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.8 Sổ thành phẩm ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã đơn, kho xuất (nơi gia công), kho nhận, loại giao dịch, mã hàng, số thùng và số lẻ, mã lô, số hóa đơn,
  > ngày sản xuất, hạn dùng, kết quả Lab, biển số xe, tài xế.*
  >
  > *Nguồn: sổ NHẬP-XUẤT TP của Điều phối thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.9 Mức tồn tối thiểu và lượng đặt tối thiểu đang ghi theo gì?**
  > *Team DX đang hiểu: Vật tư bao bì ghi theo mã + kho: mức tồn tối thiểu, lượng đặt tối thiểu (lấy của nhà cung cấp có mức nhỏ
  > nhất), nhà cung cấp phụ trách, thương hiệu, số đang đặt chưa về. Sổ nguyên liệu – bán thành phẩm dùng ngưỡng chung cho mọi mã:
  > trên 500 là an toàn, 200 đến 500 là theo dõi, dưới 200 là cần nhập.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › THÔNG TIN; tệp BC VTBB › MIN MOQ; tệp XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.10 Chính sách kho của từng nơi gia công ghi những thông tin gì?**
  > *Team DX đang hiểu: Có tính phí lưu kho hay không, cách tính phí (theo pallet hoặc m² mỗi tháng, hoặc theo thùng mỗi ngày), số
  > ngày lưu kho miễn phí, tỷ lệ hao hụt cho phép, số ngày sản xuất.*
  >
  > *Nguồn: sheet DATA 1; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.11 Hàng lỗi để ở kho riêng hay vẫn trong kho cũ và đánh dấu là lỗi?**
  > *Team DX đang hiểu: Để ở kho hàng lỗi riêng của từng nơi gia công. Mỗi lần chuyển giữa kho thường và kho lỗi ghi một dòng ở sổ
  > chuyển hàng lỗi; xử lý xong thì về kho dùng được, hoặc ra Tiêu hủy / Xuất chi phí.*
  >
  > *Nguồn: sheet DATA 1; sổ sự cố › LỊCH SỬ TỪ SỰ CỐ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.12 Vật tư bao bì có cần theo dõi theo lô không?**
  > *Chưa rõ. Sổ vật tư bao bì chưa thấy cột lô.*

  Anh chị trả lời: ………………………………

- **2.13 Một đơn có thể nhận thành phẩm hơn 3 lần không?**
  > *Chưa rõ. Sổ đang có chỗ ghi tối đa 3 lần (ngày và số lượng mỗi lần).*

  Anh chị trả lời: ………………………………

- **2.14 Nhờ cho một dòng ví dụ của phiếu nhập và một dòng của phiếu xuất (số liệu giả cũng được).**
  > *Chưa rõ. Team DX chưa có dòng ví dụ nào được phép dùng.*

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
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.3 Kho thành phẩm do ai quản, ghi ở đâu?**
  > *Team DX đang hiểu: Kho Dr.Xanh nhận hàng, kiểm KCS và ghi vào sheet Kết quả KCS Kho Dr Xanh (ngày nhận, mã hàng, số yêu cầu
  > và số thực nhận, ngày sản xuất, số lô, hạn dùng, phụ kiện, ngoại dạng, số đạt và không đạt). Điều phối thành phẩm ghi sổ nhập
  > xuất thành phẩm.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.4 Có những mẫu phiếu in nào?**
  > *Team DX đang hiểu: Các mẫu team DX đã đọc: phiếu đề nghị mua hàng hóa dịch vụ, phiếu đề nghị xuất bán nội bộ, phiếu yêu cầu
  > xuất hóa đơn, phiếu đề nghị xuất, phiếu đề nghị nhập, phiếu đề nghị chuyển, phiếu đề nghị đưa vào chi phí, phiếu định mức vật
  > tư bao bì thành phẩm; thêm phiếu nhập kho thành phẩm và phiếu xuất kho bán hàng của Điều phối thành phẩm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › các sheet phiếu 1 đến 9 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.5 Khi số liệu lệch nhau, anh chị lấy sổ nào làm chuẩn: sổ Drive của phòng, Misa, hay biên bản của nơi gia công?**
  > *Chưa rõ. Team DX mới biết sổ Drive là sổ nội bộ, Misa có sổ nội bộ và sổ thuế, còn việc kiểm tồn dựa trên biên bản của nơi
  > gia công.*

  Anh chị trả lời: ………………………………

- **3.6 Team DX đã nhận hai tệp xuất nhập tồn đánh số 3. và 4. Có tệp 1. và 2. không?**
  > *Chưa rõ. Nếu có, nhờ anh chị gửi thêm biểu mẫu.*

  Anh chị trả lời: ………………………………

## 4. Quy trình liên quan

- **4.1 Có những quy trình kho nào?**
  > *Team DX đang hiểu: Mười quy trình: (1) nhập vật tư bao bì; (2) nhập nguyên liệu, bán thành phẩm; (3) phối bán thành phẩm; (4)
  > xuất vật tư bao bì theo đơn; (5) xuất bán thành phẩm theo đơn; (6) xuất ngoài sản xuất; (7) chuyển kho; (8) nhận thành phẩm;
  > (9) đối chiếu tồn với nơi gia công; (10) xử lý hàng lỗi, hao hụt.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB; hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.2 Nhập kho vật tư bao bì diễn ra thế nào?**
  > *Team DX đang hiểu: Thu mua mua hàng và báo ngày hàng về (trong ngày hoặc trước 1 ngày) → kho nơi gia công nhận, gửi chứng từ
  > có chữ ký hai bên và ảnh lô hàng → Điều phối VTBB ghi dòng nhập, nhập mã đơn mua trên Misa → sổ tự tra hóa đơn và giá từ kết
  > quả mua của Thu mua → đính ảnh phiếu nhập.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.3 Nhập kho nguyên liệu, bán thành phẩm diễn ra thế nào?**
  > *Team DX đang hiểu: Thu mua báo ngày hàng về → kho gửi chứng từ ký hai bên, ảnh lô hàng, nhãn, biên bản cân → lấy mẫu gửi Lab
  > → chưa có kết quả thì ghi nhập tạm; đạt thì chuyển nhập mua; không đạt thì chuyển nhập lỗi và mở sự cố hoặc đổi trả → ghi dòng
  > nhập theo lô. Đơn mua giao nhiều lần thì ghi tới 3 lần nhập.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP, 5.2 Điều phối ĐH NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.4 Phối bán thành phẩm diễn ra thế nào?**
  > *Team DX đang hiểu: Điều phối NL/BTP lập yêu cầu phối theo mã định mức (lượng nguyên liệu cần = định mức cho 1.000 × số lượng
  > cần phối / 1.000) → QLSX duyệt → xuất nguyên liệu đi phối, gắn mã lệnh phối → nơi gia công phối xong thì ghi lượng thực phối
  > và chênh lệch → trong sai số cho phép thì nhập kho bán thành phẩm; vượt thì báo QLSX → QLDL đối chiếu phí phối.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 4. DS PHỐI BTP, 4.1 LSX BTP (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.5 Xuất vật tư bao bì cho sản xuất diễn ra thế nào?**
  > *Team DX đang hiểu: Nhận đơn mới trên sổ điều phối → xác định định mức vật tư bao bì của mã hàng → nhập mã đơn và mã định mức,
  > sổ bung ra từng vật tư → tổng cần xuất = định mức × số lượng đặt nơi gia công → kiểm tồn: đủ thì báo Đủ VTBB; thiếu thì đề
  > xuất chuyển kho, xuất bán nội bộ hoặc mua → đơn được duyệt thì ghi xuất SX tạm → mỗi lần nơi gia công có thành phẩm thì chuyển
  > phần tương ứng sang xuất thực tế → đơn xong thì xuất hoàn thành.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX, BDM VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.6 Xuất bán thành phẩm cho sản xuất diễn ra thế nào?**
  > *Team DX đang hiểu: Nhập mã đơn, thông tin đơn tự hiện → quy đổi nhu cầu ruột: quy cách × số lượng gửi nơi gia công, đổi sang
  > kg hoặc lít, nhân tỷ trọng → chọn trạng thái duyệt (đủ tồn, chuyển kho, mua, tồn tại nơi gia công, chờ phối) → khi nơi gia
  > công có thành phẩm thì trừ thực tế theo số thành phẩm đã có, phần còn lại là xuất tạm → lập đề nghị xuất kho và lệnh sản xuất
  > gửi QLDL.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho theo ĐH thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.7 Xuất ngoài sản xuất gồm những trường hợp nào?**
  > *Team DX đang hiểu: Năm trường hợp: xuất mẫu thử, cho tặng, xuất khác; hao hụt; hư hỏng (tiếp tục dùng, hủy, hoặc tái chế với
  > bán thành phẩm); xuất chi phí theo yêu cầu bộ phận khác; xuất bán giữa các thương hiệu hoặc bán cho nơi gia công khi họ làm
  > lỗi, làm mất hàng. Điều phối lập phiếu, QLSX duyệt, Kinh doanh duyệt khi liên quan chi phí của thương hiệu.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB NGOÀI SX; tệp XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.8 Chuyển kho diễn ra thế nào?**
  > *Team DX đang hiểu: Kinh doanh chốt loại hàng, số lượng, kho và cách vận chuyển → báo nơi gia công trước 1 ngày, gửi đề nghị
  > xuất cho kho xuất và đề nghị nhập cho kho nhận → trong ngày nhận bản chụp phiếu có chữ ký hai bên → cập nhật số thực xuất,
  > thực nhận → gửi chứng từ cho Kế toán. Lý do chuyển: theo đơn hàng, nơi gia công yêu cầu rút vật tư, hoặc theo yêu cầu xử lý sự
  > cố.*
  >
  > *Nguồn: mẫu 6. Phiếu đề nghị chuyển; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.9 Bán giữa các thương hiệu (chỉ chuyển số liệu, hàng không di chuyển) diễn ra thế nào?**
  > *Team DX đang hiểu: Kinh doanh chốt số lượng chia lại → kiểm tồn trên Misa thuế và Misa nội bộ → lập chứng từ nội bộ (phiếu
  > xuất bán nội bộ) và chứng từ thuế (yêu cầu xuất hóa đơn).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB; mẫu 2. Phiếu đề nghị xuất bán nội bộ, 3. Phiếu yêu cầu xuất hóa đơn (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.10 Nhận thành phẩm diễn ra thế nào?**
  > *Team DX đang hiểu: Nơi gia công báo có hàng → Điều phối thành phẩm ghi ngày và số thành phẩm sẵn kho tại nơi gia công → lấy
  > mẫu gửi Lab, đạt thì lên danh sách nhận hàng cho tài xế → kho nhận và kiểm KCS → lập phiếu đề nghị nhập kho thành phẩm → xuất
  > bán cho công ty nội bộ. Đơn hoàn thành khi đủ ba điều kiện: nơi gia công đã xuất hóa đơn, hàng đã về kho Dr.Xanh, Lab test
  > đạt.*
  >
  > *Nguồn: khảo sát tháng 10; sổ NHẬP-XUẤT TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.11 Đối chiếu tồn với nơi gia công diễn ra thế nào?**
  > *Team DX đang hiểu: Dán số liệu nơi gia công gửi vào bảng (mã và tên theo cách gọi của họ, tự đổi sang mã DEGO) → so số giao
  > dịch và số tồn trên đúng kho đó → sổ tự kết luận Khớp / Lệch / Không tìm thấy, dung sai là tỷ lệ hao hụt cho phép của nơi đó →
  > so với lần gửi trước → lập biên bản giải trình chênh lệch và biên bản xác nhận tồn → QLSX duyệt và ký. Điều phối đối chiếu
  > phần mình, QLDL tổng hợp.*
  >
  > *Nguồn: các sheet DỮ LIỆU NCC, ĐỐI CHIẾU NCC, ĐỐI CHIẾU CÁC LẦN, LỊCH SỬ ĐỐI CHIẾU; Drive QLDL › 7. Đối chiếu tồn kho (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.12 Hao hụt được xử lý thế nào?**
  > *Team DX đang hiểu: Phát hiện khi đối chiếu định kỳ hoặc khi sản xuất → nơi gia công xác định nguyên nhân → so với tỷ lệ hao
  > hụt cho phép theo hợp đồng. Trong hạn mức: lập phiếu đề nghị đưa vào chi phí rồi ghi xuất hao hụt. Vượt hạn mức: nơi gia công
  > đền hàng hoặc đền tiền.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB NGOÀI SX, 7. Phiếu đề nghị đưa vào chi phí (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.13 Hàng lỗi, hư hỏng được xử lý thế nào?**
  > *Team DX đang hiểu: Nhận hình ảnh, số lô, khối lượng, biên bản → chuyển sang kho hàng lỗi → Lab giám định → chốt phương án:
  > tiếp tục dùng, xử lý lại, hủy (nơi gia công thuê đơn vị tiêu hủy, có biên bản), hoặc tái chế (chỉ bán thành phẩm, phải có xác
  > nhận của Pháp lý và Kế toán).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP, 9. QT QL VTBB; sổ sự cố (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.14 Lấy mẫu gửi Lab thì ghi kho thế nào?**
  > *Team DX đang hiểu: Bán thành phẩm công ty mang sang nơi gia công thì làm chuyển kho và xuất kiểm mẫu (tính chi phí). Hàng nơi
  > gia công cho thì ghi Drive và tự xuất. Hàng nơi gia công bán thì mua, nhập kho rồi xuất kiểm (tính chi phí). Số gửi nơi gia
  > công được cộng thêm phần mẫu (ví dụ đặt 200 thì gửi 202).*
  >
  > *Nguồn: khảo sát tháng 10; tệp XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho theo ĐH thành phẩm (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.15 Hàng về thiếu hoặc thừa so với đơn mua thì xử lý ra sao?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **4.16 Vật tư dư sau một đơn thì để lại nơi gia công cho đơn sau hay nhận về?**
  > *Chưa rõ. Team DX mới thấy phía thuế ghi: dư thì để đơn sau hoặc nơi gia công xuất trả; còn loại nhập đổ thu / dư sau sản xuất
  > có trong danh mục nhưng quy trình ghi là chưa xây dựng.*

  Anh chị trả lời: ………………………………

- **4.17 DEGO có cử người đếm tại kho nơi gia công không? Bao lâu một lần?**
  > *Chưa rõ. Biểu mẫu chưa có quy trình DEGO tự kiểm kê; việc kiểm tồn đang dựa trên biên bản của nơi gia công.*

  Anh chị trả lời: ………………………………

- **4.18 Nơi gia công không gửi báo cáo tồn thì anh chị làm thế nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 5. Báo cáo liên quan

Dưới đây là các báo cáo kho team DX thấy trong biểu mẫu, kèm cách team DX đang hiểu.

| # | Báo cáo | Nằm ở | Team DX hiểu nó dùng để |
|---|---|---|---|
| a | Tồn tức thời | *XUẤT NHẬP TỒN - VTBB* › *TỒN KHO* | Xem ngay tồn thực tế, tồn tạm, tồn lỗi theo kho + thương hiệu + mã |
| b | Tồn theo kỳ | *XUẤT NHẬP TỒN - VTBB* › *TỒN KHO THEO KỲ* | Chọn từ ngày đến ngày, xem từng giao dịch và tồn sau giao dịch, cảnh báo tồn âm |
| c | Xuất nhập tồn vật tư bao bì theo tháng, quý, khoảng tùy chọn | Tệp *BC VTBB* | Xem đầu kỳ, nhập, xuất, tồn cuối theo loại hàng, thương hiệu, kho |
| d | Bảng tổng quan và ô kiểm tra dữ liệu | Tệp *BC VTBB* | Xem nhanh giá trị tồn; các ô kiểm tra bằng 0 thì số liệu mới tin được |
| đ | Tồn kho Kinh doanh | *XUẤT NHẬP TỒN NL, BTP* › *9*, *9.1* | Kinh doanh xem tồn từng thương hiệu để quyết điều chuyển, mua dự trù |
| e | Báo cáo cho Kinh doanh | Tệp *BC VTBB* | Lịch sử sử dụng theo định mức, tỷ lệ hao hụt theo loại vật tư và theo nơi gia công, giá thấp nhất / cao nhất 5 lần mua |
| g | Tồn lâu, tuổi tồn, chi phí lưu kho ước tính | Tệp *BC VTBB* | Biết hàng nào nằm lâu và đang tốn bao nhiêu |
| h | Đề xuất đặt hàng theo mức tồn tối thiểu và lượng đặt tối thiểu | Tệp *BC VTBB* | Biết mã nào sắp thiếu, cần đặt thêm bao nhiêu |
| i | Báo cáo nguyên liệu, bán thành phẩm | *XUẤT NHẬP TỒN NL, BTP* › *Báo cáo*, *Chi tiết báo cáo*, *Báo cáo xử lý* | Tồn theo kỳ, lô sắp hết hạn, tồn vượt mức, thiếu hóa đơn, sổ theo dõi vấn đề |
| k | Đối chiếu tồn với nơi gia công | Hai tệp xuất nhập tồn › *ĐỐI CHIẾU NCC*, *LỊCH SỬ ĐỐI CHIẾU* | So số của DEGO với số nơi gia công báo, tìm chênh lệch |
| l | Biên bản xác nhận tồn kho cuối kỳ | Mẫu in | Hai bên ký xác nhận số tồn |

- **5.1 Cách hiểu ở bảng trên có đúng không? Dòng nào hiểu sai xin sửa giúp.**
  > *Team DX đang hiểu: Như mười một dòng của bảng; cột Nằm ở là nguồn.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.2 Còn báo cáo kho nào chưa có trong bảng?**
  > *Chưa rõ. Nhờ anh chị bổ sung.*

  Anh chị trả lời: ………………………………

- **5.3 Báo cáo nào anh chị dùng thường xuyên nhất?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.4 Báo cáo nào quan trọng nhất, thiếu là không làm việc được?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.5 Mỗi báo cáo quan trọng dùng để quyết định việc gì (đặt hàng, điều chuyển, đối chiếu công nợ)?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.6 Báo cáo nào phải gửi cho Kinh doanh, Kế toán hoặc Ban giám đốc? Gửi định kỳ thế nào?**
  > *Chưa rõ. Team DX mới biết bộ chứng từ kho gửi Kế toán trong ngày, và đối chiếu công nợ làm đầu tháng sau cho tháng trước.*

  Anh chị trả lời: ………………………………

- **5.7 Báo cáo nào đang phải làm tay và tốn nhiều thời gian?**
  > *Team DX đang hiểu: Báo cáo vật tư bao bì hằng tháng: chép sổ giao dịch sang tệp báo cáo, thêm mã mới vào danh mục, đổi ngày
  > báo cáo, xem các ô kiểm tra. Hướng dẫn ghi mất khoảng 2 phút mỗi tháng. Các báo cáo khác thì chưa rõ.*
  >
  > *Nguồn: tệp BC VTBB › hướng dẫn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.8 Báo cáo nguyên liệu, bán thành phẩm (dòng i) đã dùng thật chưa, hay còn đang xây?**
  > *Chưa rõ. Biểu mẫu mới có khung và tên chỉ tiêu, chưa có công thức.*

  Anh chị trả lời: ………………………………

- **5.9 Có báo cáo nào anh chị muốn có mà hiện chưa làm được?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 6. Giá trị hàng tồn

- **6.1 Giá nhập kho lấy từ đâu?**
  > *Team DX đang hiểu: Vật tư bao bì: sổ tự tra giá theo mã đơn mua trên Misa (khớp cùng lúc ngày nhận, mã vật tư, số lượng, mã
  > đơn), giá đã gồm VAT và vận chuyển. Nguyên liệu, bán thành phẩm: nhập giá trên từng dòng nhập, thành tiền = lượng × giá.*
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

- **6.3 Giá tồn tính riêng từng kho, từng thương hiệu, hay gộp chung?**
  > *Team DX đang hiểu: Tính riêng theo kho + thương hiệu + mã, giống cách theo dõi số lượng tồn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › Sổ tổng hợp tồn kho có giá (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.4 Giá nhập kho là giá trước hay sau VAT?**
  > *Chưa rõ. Vật tư bao bì ghi rõ đã gồm VAT và vận chuyển; nguyên liệu, bán thành phẩm thì chưa rõ.*

  Anh chị trả lời: ………………………………

- **6.5 Khi chuyển kho, giá trị của hàng chuyển đi tính theo giá nào?**
  > *Chưa rõ. Team DX mới thấy nhập và xuất chuyển kho không được tính vào giá trị nhập, xuất của kỳ.*

  Anh chị trả lời: ………………………………

- **6.6 Hàng cho tặng khi nhập kho ghi giá thế nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.7 Bán nội bộ giữa các thương hiệu thì giá do ai quyết?**
  > *Chưa rõ. Team DX mới biết Kinh doanh chốt số lượng chia lại.*

  Anh chị trả lời: ………………………………

- **6.8 Giá trị hàng lỗi, hao hụt được ghi nhận thế nào?**
  > *Team DX đang hiểu: Hao hụt trong hạn mức được đưa vào chi phí bằng phiếu đề nghị đưa vào chi phí (ghi khoản mục và công ty
  > chịu). Vượt hạn mức thì nơi gia công đền hàng hoặc đền tiền. Chi phí do bộ phận nào gây ra thì bộ phận đó ký chịu. Hàng hết
  > hạn, tồn lâu có ghi giảm giá trị không thì chưa rõ.*
  >
  > *Nguồn: mẫu 7. Phiếu đề nghị đưa vào chi phí (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.9 Phí lưu kho được tính và phân bổ thế nào?**
  > *Team DX đang hiểu: Tính theo chính sách của từng nơi gia công: theo pallet hoặc m² mỗi tháng, theo thùng mỗi ngày, có số ngày
  > miễn phí. QLDL đối chiếu cuối tháng theo biên bản tồn của nơi gia công, rồi phân bổ về thương hiệu. Báo cáo vật tư bao bì còn
  > có chi phí lưu kho ước tính bằng giá trị tồn × 1,5% mỗi tháng. Tiêu chí phân bổ về thương hiệu thì chưa rõ.*
  >
  > *Nguồn: sheet DATA 1; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

## 7. Nguyên tắc

- **7.1 Khi nào ghi nhập thực tế, khi nào ghi nhập tạm?**
  > *Team DX đang hiểu: Hàng mua về chỉ ghi nhập thực tế khi đã kiểm duyệt; chưa có kết quả thì ghi nhập tạm. Test ngoại dạng mất
  > 1 đến 2 ngày, test hàm lượng 14 ngày; mỗi lần lấy 2 đến 4 mẫu và lưu mẫu đối chiếu.*
  >
  > *Nguồn: sheet DATA 1; tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.2 Khi nào ghi xuất cho sản xuất?**
  > *Team DX đang hiểu: Xuất cho sản xuất được ghi khi nơi gia công có thành phẩm; trước đó lượng cần cho đơn nằm ở trạng thái
  > xuất SX tạm. Lượng xuất thực tế mỗi lần = định mức × số thành phẩm lần đó. Phiếu xuất phải lập trước hoặc cùng ngày lệnh sản
  > xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX (ghi chú đầu sheet) (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.3 Nếu số thành phẩm nhận về khác số nơi gia công báo thì vật tư trừ theo số nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **7.4 Tồn có thể sản xuất được tính thế nào?**
  > *Team DX đang hiểu: Ba cách ở ba nơi: tồn thực tế + tồn tạm (báo cáo vật tư bao bì; tồn tạm âm nghĩa là đã giữ cho đơn); tồn −
  > xuất tạm − đơn chờ xuất (mẫu tồn kho mới); đầu kỳ + nhập − xuất, tồn tạm để riêng (sổ tồn). Anh chị đang dùng cách nào?*
  >
  > *Nguồn: tệp BC VTBB; tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO, TỒN KHO MẪU 9.10 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.5 Khi xuất quá số tồn thì sổ xử lý thế nào? Lên phần mềm anh chị muốn chặn hẳn hay chỉ cảnh báo?**
  > *Team DX đang hiểu: Hiện sổ chỉ cảnh báo: tô đỏ và ghi Tồn âm, người dùng dò lại giao dịch cuối để sửa; không chặn. Mong muốn
  > khi lên phần mềm thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX, TỒN KHO THEO KỲ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.6 Ai lập, ai duyệt phiếu kho?**
  > *Team DX đang hiểu: Điều phối lập phiếu; QLSX duyệt; Kinh doanh duyệt thêm khi liên quan chi phí của thương hiệu. Phiếu phối
  > trộn và điều chuyển do Trưởng nhóm Điều phối duyệt, vắng thì Trưởng phòng. Có hạn mức giá trị cho từng cấp duyệt không thì
  > chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10; các mẫu phiếu trong hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.7 Chứng từ chuyển kho lập theo quy định nào?**
  > *Team DX đang hiểu: Cùng công ty: phiếu đề nghị chuyển kho nội bộ. Khác công ty: phía thuế lập yêu cầu xuất hóa đơn + xuất kho +
  > nhập kho; phía nội bộ lập phiếu xuất bán nội bộ + xuất + nhập. Trong ngày phải có bản chụp phiếu có chữ ký hai bên gửi Kế
  > toán.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.8 Tỷ lệ hao hụt cho phép lấy từ đâu?**
  > *Team DX đang hiểu: Đang thấy ghi ở nhiều nơi: theo từng nơi gia công (theo hợp đồng, có nơi ghi theo thực tế); theo loại vật
  > tư trong báo cáo (ví dụ thùng 2%, nhãn 3%, chai 1%, nắp 1%); và trong chính sách kho. Nơi nào là căn cứ để cấn trừ với nơi gia
  > công?*
  >
  > *Nguồn: sheet DATA 1; tệp BC VTBB › cấu hình; tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.9 Tỷ lệ hao hụt tính trên số lượng hay trên giá trị?**
  > *Team DX đang hiểu: Đang thấy hai cách: số lượng hao hụt chia số lượng nhập (sổ tồn vật tư bao bì), và giá trị hao hụt chia
  > giá trị xuất thực tế (báo cáo vật tư bao bì). Cách nào là chuẩn?*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.10 Đối chiếu tồn với nơi gia công bao lâu một lần?**
  > *Team DX đang hiểu: Hằng tháng hoặc theo đơn; cuối tháng có thể lưu lại sổ tồn để đối chiếu về sau. Dung sai khi so là tỷ lệ
  > hao hụt cho phép của nơi đó. Đối chiếu công nợ làm đầu tháng sau cho tháng trước.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › HƯỚNG DẪN (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.11 Mức tồn tối thiểu dùng thế nào? Ai đặt và ai được sửa?**
  > *Team DX đang hiểu: Tồn nhỏ hơn mức tối thiểu thì báo cần đặt; mỗi lần đặt không nhỏ hơn lượng đặt tối thiểu, số đề xuất đặt
  > được làm tròn lên theo lượng đặt tối thiểu. Ai đặt và ai được sửa các mức này thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › THÔNG TIN; tệp BC VTBB › MIN MOQ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.12 Ngày sản xuất và hạn dùng tính theo quy định nào?**
  > *Team DX đang hiểu: Hạn dùng thành phẩm = ngày sản xuất + 2 năm. Ngày sản xuất của bán thành phẩm lấy theo nơi gia công cung
  > cấp; nếu không có thì lấy theo ngày sản xuất của nguyên liệu. Ngày sản xuất trên bao bì nguyên liệu phải trước hoặc bằng ngày
  > nhận hóa đơn. Có ưu tiên xuất lô sắp hết hạn trước không, cảnh báo trước bao nhiêu ngày thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › QUY TẮC; sổ NHẬP-XUẤT TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.13 Thành phẩm nằm tại kho nơi gia công được tính là tồn của DEGO từ lúc nào?**
  > *Team DX đang hiểu: Từ lúc nơi gia công báo có hàng: Điều phối thành phẩm ghi ngày và số thành phẩm sẵn kho, và đây cũng là
  > mốc để trừ vật tư. Nhờ anh chị xác nhận.*
  >
  > *Nguồn: sổ NHẬP-XUẤT TP; tệp XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.14 Có khóa sổ kho theo tháng không? Ai được mở lại?**
  > *Chưa rõ. Biểu mẫu chỉ ghi cuối tháng có thể lưu lại tệp tồn kho để đối chiếu về sau.*

  Anh chị trả lời: ………………………………

- **7.15 Khi lên phần mềm, anh chị cần phần mềm giữ cả tồn nội bộ và tồn thuế, hay chỉ tồn nội bộ?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **7.16 Giữa sổ tồn theo Sản xuất và theo Kinh doanh, sổ nào là gốc để đối chiếu với nơi gia công?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 8. Khó khăn khi làm bằng sheet

- **8.1 Khi quản lý kho trên sheet, việc nào tốn thời gian nhất?**
  > *Team DX đang hiểu: Nhập tay lặp lại số liệu tồn kho, đơn hàng, giá, công nợ qua nhiều tệp, vì đầu ra của bộ phận này là đầu
  > vào của bộ phận khác.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.2 Số tồn trên sheet có hay lệch với thực tế không? Thường lệch vì đâu?**
  > *Team DX đang hiểu: Có. Hay lệch nhất giữa nơi gia công và Sản xuất, vì hai bên không dùng chung một bộ dữ liệu; và giữa Sản
  > xuất với Kế toán.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.3 Việc đối chiếu với nơi gia công gặp khó ở chỗ nào?**
  > *Team DX đang hiểu: Mỗi nơi gia công gửi báo cáo theo mẫu riêng và dùng mã riêng; bảng đồng bộ mã mới đủ cho một nơi. Mục lục
  > của sổ cũng ghi hai chỗ còn thiếu: chưa theo dõi được việc xử lý sau đối chiếu, chưa xác định phiếu in.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › mục lục, ĐỐI CHIẾU NCC (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.4 Có lần nào xuất quá số tồn hoặc thiếu vật tư mà phát hiện muộn không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.5 Sheet có hay bị chậm, lỗi công thức hoặc mất dữ liệu không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.6 Khi một người sửa số, người khác có biết ai sửa, sửa lúc nào không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.7 Nếu được đổi một điều trong cách làm hiện tại, anh chị muốn đổi điều gì trước?**
  > *Team DX đang hiểu: Đồng bộ dữ liệu giữa các bộ phận bằng phần mềm thay cho Drive.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.8 Anh chị đã có ý tưởng giải quyết nào chưa, kể cả ý chưa làm được?**
  > *Team DX đang hiểu: Hai ý đang làm: mẫu tồn kho mới gộp đối chiếu, cân đối hàng và hàng lỗi trên cùng một dòng mã + kho; và
  > tệp báo cáo vật tư bao bì tự tính. Ý tưởng khác thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › TỒN KHO MẪU 9.10; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.9 Điều gì ở cách làm bằng sheet anh chị muốn giữ lại khi lên phần mềm?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 9. Chuẩn bị khi lên phần mềm

- **9.1 Số dư đầu kỳ khi lên phần mềm nên lấy tại ngày nào, từ nguồn nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.2 Số dư đầu kỳ có kèm đơn giá không?**
  > *Chưa rõ. Team DX thấy sổ nguyên liệu – bán thành phẩm có cột đơn giá đầu kỳ; sổ vật tư bao bì thì chưa rõ.*

  Anh chị trả lời: ………………………………

- **9.3 Anh chị muốn tự nhập số dư, hay cấp tệp để team DX nạp?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.4 Nhờ gửi danh sách kho đang dùng thật (tên kho, ai giữ).**
  > *Chưa rõ. Team DX mới có danh mục kho trong sheet DATA 1 của biểu mẫu.*

  Anh chị trả lời: ………………………………

- **9.5 Nhờ gửi mẫu Biên bản xác nhận tồn kho cuối kỳ và Biên bản kiểm tra và giải trình chênh lệch (bản trống).**
  > *Chưa rõ. Team DX chưa có hai mẫu này.*

  Anh chị trả lời: ………………………………
