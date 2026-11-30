# CÂU HỎI PHẦN SẢN PHẨM

| | |
|---|---|
| Bản | 0.9 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

**Mục đích.** Team DX cần trả lời được một câu hỏi lớn: *phòng Sản xuất định nghĩa và quản lý sản phẩm như thế nào?* Cụ thể:

1. Sản phẩm, hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu được định nghĩa ra sao.
2. Mỗi loại gồm những thông tin gì.
3. Mỗi thông tin đang ghi ở tệp, sheet nào.
4. Có những quy trình nào liên quan.
5. Có những báo cáo nào liên quan.
6. Giá trị của sản phẩm (giá, giá vốn) được xác định thế nào.
7. Những nguyên tắc phải tuân theo.

Dưới mỗi câu hỏi team DX đã ghi sẵn cách mình đang hiểu. Trong 115 câu, team DX tự trả lời được 64 câu từ khảo sát tháng 10 và
từ các biểu mẫu; còn 51 câu chưa rõ.

**Cách trả lời.**

- Câu có *Team DX đang hiểu*: đúng thì không cần ghi gì; sai hoặc thiếu thì sửa ngay bên dưới.
- Câu ghi *Chưa rõ*: nhờ anh chị trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi ở vòng sau.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm.

Sau mỗi vòng, team DX gom lại thành [bản mô tả sản phẩm](00-ban-mo-ta-san-pham.md) để anh chị đọc và xác nhận lần cuối.

## Mục lục

**Vòng 1 — Hiểu cách làm hiện tại (gửi trước)**

1. [Một mã hàng hóa được cấu thành từ gì](#1-một-mã-hàng-hóa-được-cấu-thành-từ-gì)
2. [Thông tin đang ghi ở đâu](#2-thông-tin-đang-ghi-ở-đâu)
3. [Giá và giá vốn của sản phẩm](#3-giá-và-giá-vốn-của-sản-phẩm)
4. [Các bước khi có sản phẩm mới](#4-các-bước-khi-có-sản-phẩm-mới)
5. [Báo cáo và bảng tra đang dùng](#5-báo-cáo-và-bảng-tra-đang-dùng)
6. [Khó khăn khi làm bằng sheet](#6-khó-khăn-khi-làm-bằng-sheet)

**Vòng 2 — Làm rõ từng phần (gửi sau khi có trả lời vòng 1)**

7. [Mã hàng và việc đổi bao bì](#7-mã-hàng-và-việc-đổi-bao-bì)
8. [Định mức](#8-định-mức)
9. [Mã của nhà cung cấp](#9-mã-của-nhà-cung-cấp)
10. [Thông tin mô tả của từng loại hàng](#10-thông-tin-mô-tả-của-từng-loại-hàng)
11. [Ai được xem và sửa](#11-ai-được-xem-và-sửa)

**Vòng 3 — Chi tiết (gửi khi bắt đầu làm)**

12. [Quy tắc đặt mã](#12-quy-tắc-đặt-mã)
13. [Cách tính](#13-cách-tính)
14. [Khảo sát công nghệ cọc nhãn mẫu tặng](#14-khảo-sát-công-nghệ-cọc-nhãn-mẫu-tặng)
15. [Chuẩn bị dữ liệu khi lên phần mềm](#15-chuẩn-bị-dữ-liệu-khi-lên-phần-mềm)

## 1. Một mã hàng hóa được cấu thành từ gì

- **1.1** Phòng Sản xuất định nghĩa sản phẩm, bán thành phẩm, nguyên liệu, vật tư bao bì, định mức như thế nào?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu):
  > - **Sản phẩm** là một mã hàng hóa (`HH`): một mã là một sản phẩm bán được, xác định bởi thương hiệu + khách hàng + tên nhãn
  >   hiệu + tên pháp lý + quy cách + quy cách thùng.
  > - **Tên pháp lý** là tên trên giấy đăng ký lưu hành. Một tên pháp lý có nhiều tên nhãn hiệu; mỗi tên nhãn hiệu + quy cách là
  >   một mã hàng hóa.
  > - **Bán thành phẩm** (ruột) là phần thuốc hoặc phân đã phối xong, sẵn sàng sang chai. Một tên pháp lý có nhiều mã bán thành
  >   phẩm, khác nhau ở dòng V, màu, dạng.
  > - **Nguyên liệu** là đầu vào để phối bán thành phẩm, có hàm lượng hoạt chất.
  > - **Vật tư bao bì** là phần bao gói: chai, nắp, nhãn, túi, thùng, hộp...
  > - **Định mức** là lượng cần dùng cho một sản phẩm. Lệnh sản xuất = định mức nhân số lượng đặt.
  > - **Nhà cung cấp** chỉ bán nguyên liệu, bán thành phẩm, bao bì; **nơi gia công** là nhà máy phối và đóng gói.
- **1.2** Một mã hàng hóa được cấu thành từ những thành phần nào?
  > **Team DX đang hiểu** (từ biểu mẫu): một mã hàng hóa = một bán thành phẩm (ruột) + một bộ vật tư bao bì (chai, nắp, nhãn,
  > thùng...) + phí gia công (phí phối trộn, phí sang chai đóng gói). Một bán thành phẩm lại phối từ nhiều nguyên liệu. Đi kèm
  > là tên pháp lý và nơi gia công.
- **1.3** Các thành phần nối với mã hàng hóa bằng gì: qua bảng định mức, hay ghi thẳng trên dòng của mã hàng hóa?
  > **Team DX đang hiểu** (từ biểu mẫu): nối qua định mức thành phẩm (mã hàng hóa → định mức vật tư bao bì + mã ruột + định mức
  > bán thành phẩm). Riêng sổ *Quản lý nhãn mác* ghi thẳng các mã bao bì trên dòng của mã hàng hóa.
- **1.4** Một mã hàng hóa đang ghi những thông tin gì?
  > **Team DX đang hiểu** (từ biểu mẫu):
  > - mã hàng hóa, tên hàng hóa;
  > - thương hiệu, khách hàng;
  > - tên pháp lý, tên nhãn hiệu, mô tả ruột (màu, dạng);
  > - quy cách sản phẩm (số + đơn vị g / ml), đơn vị tính (chai, gói, xô, can);
  > - quy cách thùng, quy cách hộp, quy cách bao;
  > - nơi gia công mặc định;
  > - công ty phân phối, công ty xuất hóa đơn, công ty nhận hóa đơn;
  > - tình trạng in nhãn, trạng thái duyệt nhãn;
  > - tình trạng sản phẩm (đang bán, tạm ngưng, ngưng).
- **1.5** Vật tư bao bì hiện chia thành mấy phân loại?
  > **Team DX đang hiểu** (từ biểu mẫu): 11 phân loại theo tiền tố mã: chai, nắp, nhãn / túi, thùng, nhãn dán thùng, hộp, xô, can,
  > lon, cốc đong, seal.
- **1.6** Mỗi phân loại vật tư bao bì đang ghi những thông tin gì?
  > **Team DX đang hiểu** (từ biểu mẫu):
  > - Mọi vật tư: mã, tên, tên trên hóa đơn, phân loại, đơn vị tính.
  > - Chai, nắp, xô, can, cốc đong: chất liệu, hình dạng, kích thước (cao x đường kính), trọng lượng, cổ chai, màu, nhận diện
  >   riêng (logo, garanti), kích thước nhãn phù hợp, nhà cung cấp tham khảo.
  > - Nhãn, túi, bao, nhãn dán thùng: chất liệu, thương hiệu / khách hàng, kích thước nhãn gồm mép dán, mã hàng hóa dùng nhãn
  >   này, tên pháp lý, thể tích / trọng lượng, nơi gia công nhận vật tư.
  > - Thùng, hộp: quy cách sản phẩm, thương hiệu, kích thước phủ bì, kích thước lọt lòng, trọng lượng, số lớp, cán màng, màu.
- **1.7** Bán thành phẩm và nguyên liệu đang ghi những thông tin gì?
  > **Team DX đang hiểu** (từ biểu mẫu):
  > - Bán thành phẩm: mã, tên, loại mã (`BTPR`, `BTPM`, `BTPNK`), đơn vị tính; nhóm (thuốc bảo vệ thực vật / phân bón); tên pháp
  >   lý, thành phần đăng ký; dòng V, màu, dạng ruột, dạng theo quy định (EC, SC, WP...), độ trong; tỷ trọng sau phối; mã công
  >   thức Lab.
  > - Nguyên liệu: mã, tên, loại mã (`NLT`, `NLNK`, `NA`), đơn vị tính; hoạt chất, số CAS; hàm lượng trên nhãn (số + đơn vị %,
  >   g/l, g/kg); dạng, màu, xuất xứ. Hàm lượng thực tế ghi theo từng lô nhập, không ghi ở danh mục.
- **1.8** Mỗi loại thông tin trên đang ghi ở tệp và sheet nào?
  > **Team DX đang hiểu** (từ biểu mẫu):
  > - Mã hàng hóa: sổ *Quản lý nhãn mác* › *DANH SÁCH TỔNG*; tệp *DRIVE ĐẦU VÀO SX* › *Data HH*.
  > - Vật tư bao bì: tệp *XUẤT NHẬP TỒN - VTBB* › *KHAI BÁO VTBB*, *DATA 2*; tệp *DRIVE ĐẦU VÀO SX* › *Data VTBB*.
  > - Bán thành phẩm: tệp *XUẤT NHẬP TỒN NL, BTP* › *1.1 DS và dòng công thức BTP*; tệp *DRIVE ĐẦU VÀO SX* › *Data NLBTP*.
  > - Nguyên liệu: tệp *DRIVE ĐẦU VÀO SX* › *Data NLBTP*.
  > - Định mức: *3. BDM BTP*, *BDM VTBB*, *BDM TP*; sổ *Quản lý nhãn mác* › *Bang chi tiet dinh muc*.
- **1.9** Nhờ cho một dòng ví dụ của mỗi loại: một mã hàng hóa, một chai, một nhãn, một thùng, một bán thành phẩm, một nguyên liệu
  (số liệu giả cũng được).
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: team DX chưa có dòng ví dụ nào được phép dùng.
- **1.10** Trong các thông tin trên, phần nào phòng Sản xuất tự nhập, phần nào lấy từ phòng khác (Thu mua, Pháp lý, Thiết kế, Kế
  toán, Lab)?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): mã hàng hóa do Thiết kế; nguyên liệu, `BTPR`, `BTPNK` do Thu mua; `BTPM` do
  > Điều phối NL/BTP; vật tư bao bì do Điều phối VTBB (mockup do Thiết kế); `BTPCT`, phí phối, phí đóng gói do QLDL; tên pháp lý
  > do Pháp lý; Kế toán tạo mã trên Misa.
- **1.11** Phần nào thuộc diện bảo mật, không chia sẻ rộng?
  > **Team DX đang hiểu** (từ biểu mẫu): bảng quy đổi dòng công thức Kinh doanh – nơi gia công, và tên thật của phụ gia mã `NA`.
  > Giá có bảo mật không thì chưa rõ.

## 2. Thông tin đang ghi ở đâu

Các tệp đã nhận là biểu mẫu, chưa có số liệu thật — như vậy là đủ. Các câu dưới đây chỉ để hiểu mỗi sheet dùng làm gì.

- **2.1** Tệp *DRIVE ĐẦU VÀO SX* dùng cho việc gì trong công việc hằng ngày?
  > **Team DX đang hiểu** (từ khảo sát): là nơi nhập mã mới sau khi đã khai báo, và là danh mục chung để các sổ khác lấy về, dùng
  > khi kiểm trùng.
- **2.2** Ai mở tệp này thường xuyên nhất?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **2.3** Các sheet tên *Data ...* (thu mua, pháp lý, NLBTP, TP, VTBB, NCC GC, HH) là nơi nhập trực tiếp, hay lấy từ tệp khác về?
  > **Team DX đang hiểu** (từ biểu mẫu): vừa nhập vừa lấy về: dòng đầu mỗi sheet ghi nguồn từng cột (*Lấy từ Misa*, *Lấy từ thu
  > mua*, *Nhập tay*, *Click chọn*, *Công thức*).
- **2.4** Nếu lấy từ tệp khác, mỗi loại do bộ phận nào giữ bản gốc? (chỉ cần tên bộ phận)
  > **Team DX đang hiểu** (từ biểu mẫu): mã hàng hóa — Thiết kế (sổ nhãn mác); vật tư bao bì — Điều phối VTBB; nguyên liệu, bán
  > thành phẩm — Thu mua và Điều phối NL/BTP; pháp lý — Pháp lý; nơi gia công — QLDL.
- **2.5** Sheet *Data đồng bộ NCC GC* dùng vào lúc nào?
  > **Team DX đang hiểu** (từ biểu mẫu): dùng khi đối chiếu tồn kho và công nợ với nơi gia công (số họ gửi mang mã của họ). QLDL
  > giữ, hiện mới có một nơi gia công.
- **2.6** Định mức được quản ở tệp nào?
  > **Team DX đang hiểu** (từ khảo sát): định mức bán thành phẩm ở sổ của Điều phối NL/BTP; định mức vật tư bao bì ở sổ của Điều
  > phối VTBB; định mức thành phẩm ở Drive công việc của QLDL.
- **2.7** Khi cần tra đầy đủ về một sản phẩm, anh chị thường phải mở những tệp nào?
  > **Team DX đang hiểu** (từ biểu mẫu): ít nhất năm tệp: sổ nhãn mác, xuất nhập tồn VTBB, xuất nhập tồn NL BTP, Drive QLDL, Drive
  > giá vốn.
- **2.8** Trong các tệp đã gửi, sheet nào để nhập liệu, sheet nào để tra, sheet nào để in? (đánh dấu trên mục lục là được)
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: team DX mới phân loại được một phần.

## 3. Giá và giá vốn của sản phẩm

Team DX đang hiểu giá vốn của một thành phẩm được tính theo định mức, gồm: bán thành phẩm (hoặc nguyên liệu) + vật tư bao bì + phí
phối trộn + phí sang chai đóng gói + phụ gia + chi phí khác.

- **3.1** Cách hiểu trên đã đúng chưa?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): theo *Mẫu duyệt giá TP*; khảo sát cũng ghi Giá vốn nhận giá bán thành phẩm, giá
  > vật tư bao bì, định mức thành phẩm, phí gia công và chi phí phát sinh từ QLDL để tính.
- **3.2** Còn khoản nào ảnh hưởng tới giá vốn chưa kể ở trên (vận chuyển, hao hụt, lưu kho, chiết khấu, phạt)?
  > **Team DX đang hiểu** (từ biểu mẫu): vận chuyển đã nằm trong giá nhập vật tư bao bì và giá vốn bán thành phẩm; chiết khấu / phạt
  > từ nơi gia công tính theo lệnh sản xuất. Hao hụt và phí lưu kho có cộng vào giá vốn không thì chưa rõ.
- **3.3** Giá của từng khoản lấy từ đâu: giá nhập kho, giá nhà cung cấp báo, hay giá đã chốt?
  > **Team DX đang hiểu** (từ biểu mẫu): nguyên liệu, bán thành phẩm: giá nhập kho theo từng lô. Vật tư bao bì: giá nhập kho đã gồm
  > VAT và vận chuyển, lấy theo mã đơn mua trên Misa. Phí gia công: bảng giá nơi gia công theo hợp đồng, phí phối, phí đóng gói.
- **3.4** Biểu mẫu có *giá vốn sản xuất* và *giá vốn kinh doanh*. Hai giá này khác nhau thế nào?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: biểu mẫu có hai cột giá cho từng thành phần và tính biên Kinh doanh − Sản xuất, nhưng
  > chưa ghi vì sao hai giá khác nhau.
- **3.5** Có phân biệt giá dự kiến (lúc lập đơn) và giá thực tế (sau khi nhập kho) không?
  > **Team DX đang hiểu** (từ khảo sát): có. Giá vốn tính ở ba lúc: khi khảo sát hoặc giá thay đổi (gửi Kinh doanh); khi có đơn; khi
  > hàng về kho (giá thực tế, gửi Kế toán).
- **3.6** Giá vốn tính trước hay sau VAT?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: giá nhập vật tư bao bì ghi đã gồm VAT, còn mẫu duyệt giá thành phẩm cộng VAT ở cuối.
- **3.7** Giá vốn đã chốt có được điều chỉnh không?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): có. Có giá mới thì không xóa dòng cũ: ghi ngày kết thúc và chuyển *Ngưng áp
  > dụng - có giá mới*. Đang có đơn mà giá đổi thì báo lại Kinh doanh.
- **3.8** Nếu được, thường điều chỉnh trong trường hợp nào (giá nguyên liệu đổi, đổi nơi gia công, phát sinh chi phí)?
  > **Team DX đang hiểu** (từ biểu mẫu): nơi gia công báo giá mới; giá nhập nguyên liệu, vật tư bao bì đổi; phát sinh chi phí từ nơi
  > gia công (phải có biên bản hoặc thỏa thuận trước).
- **3.9** Ai được điều chỉnh, ai duyệt?
  > **Team DX đang hiểu** (từ khảo sát): chuyên viên Giá vốn tính và chịu trách nhiệm; QLSX duyệt.
- **3.10** Sau khi điều chỉnh, các đơn và hàng tồn đã có trước đó tính theo giá cũ hay giá mới?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **3.11** Giá vốn có phụ thuộc vào kho không: cùng một mã nằm ở hai kho (hai nơi gia công) có giá khác nhau không?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: phí gia công khác nhau theo nơi gia công nên giá vốn cùng một mã có thể khác; còn giá
  > vật tư có tính riêng theo kho không thì chưa rõ.
- **3.12** Giá trị hàng tồn hiện tính theo giá nào: giá nhập từng lô, giá bình quân, hay giá vốn đã duyệt?
  > **Team DX đang hiểu** (từ biểu mẫu): đang thấy ba cách: sổ nguyên liệu – bán thành phẩm tính bình quân gia quyền; sổ vật tư bao
  > bì ghi trung bình cộng giá các lần nhập; báo cáo vật tư bao bì dùng giá thấp nhất / cao nhất. Cách nào là chuẩn?
- **3.13** Có trường hợp giá trị hàng tồn bị ghi giảm không (hàng lỗi, hết hạn, tồn lâu)? Khi đó ghi nhận thế nào?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: biểu mẫu có kho hàng lỗi riêng tại mỗi nơi gia công, chưa thấy cách ghi giảm giá trị.
- **3.14** Các sheet giá và giá vốn do bộ phận nào giữ? Ai được xem?
  > **Team DX đang hiểu** (từ khảo sát): chuyên viên Giá vốn giữ sổ tính giá vốn (lưu giá của mọi nơi gia công). Kinh doanh xem kết
  > quả trên Drive dự trù; Kế toán nhận giá thực tế. Ai khác được xem thì chưa rõ.

## 4. Các bước khi có sản phẩm mới

- **4.1** Một sản phẩm mới thường bắt đầu từ đâu: Kinh doanh đề xuất, Lab, hay phòng Sản xuất?
  > **Team DX đang hiểu** (từ biểu mẫu): từ yêu cầu của Kinh doanh hoặc QLSX.
- **4.2** Việc đầu tiên phòng Sản xuất làm khi nhận yêu cầu là gì?
  > **Team DX đang hiểu** (từ biểu mẫu): xác định cần khai mã mới nào, rồi kiểm trùng với danh mục.
- **4.3** Các mã mới được khai theo thứ tự nào (nguyên liệu, bán thành phẩm, vật tư bao bì, hàng hóa)?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: biểu mẫu chỉ ghi mỗi loại mã do một bộ phận khai, chưa ghi thứ tự.
- **4.4** Trước khi khai mã mới, anh chị kiểm tra trùng bằng cách nào?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): tra trên sổ dữ liệu đầu vào sản xuất; người khai báo tự chịu trách nhiệm cuối
  > về trùng mã và sai quy tắc.
- **4.5** Ai duyệt mã mới?
  > **Team DX đang hiểu** (từ khảo sát): QLSX duyệt mã do các nhóm của phòng Sản xuất khai; quản lý Thu mua duyệt mã do Thu mua
  > khai.
- **4.6** Ai tạo mã trên Misa, thường mất bao lâu?
  > **Team DX đang hiểu** (từ khảo sát): Kế toán tạo, sau khi nhận file đã duyệt qua nhóm Zalo Sản xuất – Kế toán. Mất bao lâu thì
  > chưa rõ.
- **4.7** Sau khi có mã, các bảng định mức được lập theo thứ tự nào?
  > **Team DX đang hiểu** (từ khảo sát): bán thành phẩm (Điều phối NL/BTP lập, QLSX ký) và vật tư bao bì (Điều phối VTBB) trước; rồi
  > QLDL lập định mức thành phẩm trên cơ sở hai bảng đó.
- **4.8** Công thức mới và test mẫu diễn ra trước hay sau khi khai mã?
  > **Team DX đang hiểu** (từ biểu mẫu): trước. Công thức chốt với nơi gia công xong mới khai mã bán thành phẩm và lập định mức.
- **4.9** Bước nào trao đổi qua Zalo hoặc email, bước nào ghi trên sheet?
  > **Team DX đang hiểu** (từ khảo sát): gửi khai báo, duyệt và báo kết quả qua nhóm Zalo; theo dõi và lưu trên Drive.
- **4.10** Khi sản phẩm đang bán đổi chai, đổi nhãn hoặc đổi nơi gia công, anh chị xử lý thế nào?
  > **Team DX đang hiểu** (từ biểu mẫu): đổi chất liệu, kích thước, màu, hình dạng thì khai mã vật tư mới và lên phiên bản định mức
  > vật tư bao bì, có ghi lý do. Khi nào phải khai mã hàng hóa mới thì chưa rõ.
- **4.11** Từ lúc có yêu cầu đến lúc đủ mã và định mức để đặt gia công thường mất bao lâu?
  > **Chưa rõ**, nhờ anh chị trả lời.

## 5. Báo cáo và bảng tra đang dùng

Dưới đây là các báo cáo, bảng tra liên quan tới sản phẩm team DX thấy trong biểu mẫu, kèm cách team DX đang hiểu.

| # | Báo cáo / bảng tra | Nằm ở | Team DX hiểu nó dùng để |
|---|---|---|---|
| a | Danh sách mã hàng hóa | Sổ *Quản lý nhãn mác* › *DANH SÁCH TỔNG* | Tra một mã thuộc thương hiệu nào, làm ở đâu, còn bán hay đã ngưng |
| b | Bảng chi tiết định mức | Sổ *Quản lý nhãn mác* › *Bang chi tiet dinh muc* | Xem một thành phẩm dùng chai, nắp, nhãn, thùng nào |
| c | Tình trạng nhãn | Sổ *Quản lý nhãn mác* | Thiết kế và Kinh doanh biết nhãn nào đã in, chưa in, tạm ngưng, độc quyền |
| d | Phiếu định mức in ký | *XUẤT NHẬP TỒN - VTBB* › *9. Phiếu BDM VTBB TP* | Bản in có chữ ký để lưu và gửi nơi gia công |
| đ | Tính lượng nguyên liệu và giá bán thành phẩm | *XUẤT NHẬP TỒN NL, BTP* › *3.1* | Tính cần bao nhiêu nguyên liệu cho một mẻ và giá thành bán thành phẩm |
| e | Theo dõi công thức mới, test mẫu | *XUẤT NHẬP TỒN NL, BTP* › *2*, *2.1* | Biết công thức nào đang thử, mẫu đạt hay chưa |
| g | Dữ liệu vật tư bao bì cho Kinh doanh | Quy trình 9, mục H | Kinh doanh tra bao bì, kích thước nhãn, giá thấp nhất / cao nhất 5 lần mua gần nhất |
| h | Sổ khảo sát công nghệ, cọc nhãn, mẫu cho tặng | *XUẤT NHẬP TỒN - VTBB* | Theo dõi vật tư nào chạy được ở nơi gia công nào, tiền cọc nhãn, mẫu tặng |

- **5.1** Cách hiểu ở bảng trên có đúng không? Dòng nào hiểu sai xin sửa giúp.
  > **Team DX đang hiểu** (từ biểu mẫu): bảng tám dòng ở trên là cách hiểu của team DX.
- **5.2** Còn báo cáo hoặc bảng tra nào về sản phẩm chưa có trong bảng?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **5.3** Báo cáo nào anh chị dùng thường xuyên nhất?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **5.4** Báo cáo nào quan trọng nhất, thiếu là không làm việc được?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **5.5** Mỗi báo cáo quan trọng dùng để quyết định việc gì (đặt hàng, duyệt định mức, báo giá, trả lời Kinh doanh)?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **5.6** Báo cáo nào phải gửi cho phòng khác hoặc Ban giám đốc? Gửi định kỳ thế nào?
  > **Team DX đang hiểu** (từ khảo sát): mới biết hai luồng: kết quả khảo sát giá gửi Kinh doanh qua Drive dự trù; giá vốn thực tế
  > gửi Kế toán khi hàng về kho.
- **5.7** Báo cáo nào đang phải làm tay và tốn nhiều thời gian?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **5.8** Có báo cáo nào anh chị muốn có mà hiện chưa làm được?
  > **Chưa rõ**, nhờ anh chị trả lời.

## 6. Khó khăn khi làm bằng sheet

- **6.1** Khi quản lý mã hàng và định mức trên sheet, việc nào tốn thời gian nhất?
  > **Team DX đang hiểu** (từ khảo sát): nhập tay lặp lại số liệu đơn hàng, tồn kho, giá, công nợ qua nhiều tệp.
- **6.2** Có hay gặp trường hợp cùng một thông tin nhưng hai tệp ghi khác nhau không? Thường là thông tin nào?
  > **Team DX đang hiểu** (từ khảo sát): có. Hay lệch nhất giữa nơi gia công và Sản xuất, giữa Sản xuất và Kế toán. Mã bao bì của
  > công ty và của nơi gia công chưa đồng bộ nên dễ lấy nhầm bao bì khi đóng hàng.
- **6.3** Có hay khai trùng mã, hoặc không tìm ra mã đã có không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **6.4** Khi một người sửa sheet, người khác có biết ai sửa, sửa lúc nào không?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): quy định mỗi bộ phận tự ghi lịch sử sửa đổi vào sheet mình quản. Vì bên này sửa
  > có thể làm hỏng dữ liệu bên kia mà họ không biết nên mới phải nhập tay lại ở từng tệp.
- **6.5** Sheet có hay bị chậm, lỗi công thức hoặc mất dữ liệu không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **6.6** Việc cho ai xem, ai sửa trên sheet hiện có đủ dùng không?
  > **Team DX đang hiểu** (từ khảo sát): Trưởng phòng là chủ mọi Drive và cấp quyền cho từng người. Như vậy đã đủ dùng chưa thì chưa
  > rõ.
- **6.7** Thông tin nào hay phải hỏi lại phòng khác vì trên sheet không có hoặc chưa tin được?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **6.8** Người mới vào mất bao lâu để dùng được bộ sheet này?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: khảo sát có ghi vướng mắc lớn nhất là thiếu người làm thay.
- **6.9** Nếu được đổi một điều trong cách làm hiện tại, anh chị muốn đổi điều gì trước?
  > **Team DX đang hiểu** (từ khảo sát): đồng bộ dữ liệu giữa các bộ phận bằng phần mềm thay cho Drive.
- **6.10** Anh chị đã có ý tưởng giải quyết nào chưa, kể cả ý chưa làm được?
  > **Team DX đang hiểu** (từ khảo sát): đang đồng bộ mã với nơi gia công, gắn hình ảnh, video, thông số kỹ thuật cho từng bao bì.
- **6.11** Điều gì ở cách làm bằng sheet anh chị muốn giữ lại khi lên phần mềm?
  > **Chưa rõ**, nhờ anh chị trả lời.

## 7. Mã hàng và việc đổi bao bì

- **7.1** Hiện nay mã hàng được tạo trên Misa trước rồi mới đưa về sổ, đúng không?
  > **Team DX đang hiểu** (từ khảo sát): đúng: duyệt → Kế toán tạo trên Misa → lấy mã, tên, đơn vị tính về danh mục rồi bổ sung
  > thông tin chi tiết.
- **7.2** Khi lên phần mềm, anh chị muốn tạo mã ở phần mềm rồi chuyển sang Misa, hay vẫn tạo ở Misa trước?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **7.3** Khi đổi màu chai hoặc đổi thùng, thường khai mã hàng hóa mới hay giữ mã cũ?
  > **Team DX đang hiểu** (từ biểu mẫu): khai mã vật tư mới và lên phiên bản định mức vật tư bao bì. Mã hàng hóa có đổi không thì
  > chưa rõ.
- **7.4** Khi đổi nhà in nhãn thì sao?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **7.5** Nhờ cho một hai ví dụ gần đây về việc đổi bao bì của sản phẩm đang bán.
  > **Chưa rõ**, nhờ anh chị trả lời.
- **7.6** Mã có đuôi như `HH0223.1` nghĩa là gì?
  > **Team DX đang hiểu** (từ biểu mẫu): với nhãn, đuôi `.1`, `.2` dùng khi một mã hàng hóa có nhiều nhãn. Với mã hàng hóa thì chưa
  > rõ.

## 8. Định mức

- **8.1** Cùng một mã hàng hóa có khi nào làm ở hai nơi gia công không?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: định mức thành phẩm có ghi bên nào chuẩn bị từng dòng theo nơi gia công, nên có thể
  > có.
- **8.2** Nếu có, định mức ở hai nơi có khác nhau không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **8.3** Một thành phẩm có khi nào có hai định mức cùng dùng một lúc không? Trong trường hợp nào?
  > **Team DX đang hiểu** (từ biểu mẫu): có với bán thành phẩm: lô nguyên liệu có hàm lượng thực tế khác nhau thì mỗi lô một phiên
  > bản định mức.
- **8.4** Khi sửa định mức, bản cũ được giữ lại hay ghi đè?
  > **Team DX đang hiểu** (từ biểu mẫu): giữ lại, không xóa, không sửa đè; đơn cũ vẫn theo phiên bản lúc sản xuất.
- **8.5** Định mức thuế khác định mức nội bộ ở điểm nào? (mô tả chung, không cần số liệu)
  > **Team DX đang hiểu** (từ biểu mẫu): bộ thuế lập theo mã và tên trên hóa đơn của công ty đứng ra cấu thành; mỗi công ty nội bộ
  > một bộ.
- **8.6** Định mức thuế do ai lập, vào lúc nào?
  > **Team DX đang hiểu** (từ biểu mẫu): Điều phối NL/BTP, Điều phối VTBB và QLDL lập; QLSX và kế toán trưởng ký; làm trước khi đưa
  > vào sản xuất. Nơi gia công tự cấu thành thì DEGO không làm.
- **8.7** Hao hụt đang ghi ngay trên định mức hay tính riêng theo từng nơi gia công?
  > **Team DX đang hiểu** (từ biểu mẫu): tính riêng theo từng nơi gia công (tỷ lệ theo loại hàng), không ghi trên dòng định mức.
- **8.8** Định mức bán thành phẩm trên sổ ghi đủ mọi thành phần hay chỉ hoạt chất chính?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: sổ đang thấy chỉ có hoạt chất chính.
- **8.9** Phân bón và thuốc bảo vệ thực vật có dùng chung một mẫu định mức không?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: mới biết thuốc tính theo hàm lượng, phân bón tính theo tỷ trọng.
- **8.10** Phòng Thu mua đã nhập định mức bao bì trên ERP. Phòng Sản xuất dùng chung bản đó được không, hay cần duyệt lại?
  > **Chưa rõ**, nhờ anh chị trả lời.

## 9. Mã của nhà cung cấp

- **9.1** Anh chị cần tra mã của nhà cung cấp vào lúc nào: nhận hàng, đối chiếu tồn, hay gửi đơn?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): khi đối chiếu tồn kho và công nợ, và khi đóng hàng tại nơi gia công để khỏi lấy
  > nhầm bao bì.
- **9.2** Nơi gia công nào dùng mã riêng của họ, nơi nào dùng luôn mã của DEGO?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: mới biết mỗi nơi gia công đặt mã và tên riêng.
- **9.3** Một mã của DEGO có khi nào ứng với hai mã của cùng một nhà cung cấp không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **9.4** Đơn vị tính của hai bên có khi nào khác nhau không (ví dụ cái và kg)?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **9.5** Bảng đối chiếu mã này hiện do ai cập nhật, cập nhật khi nào?
  > **Team DX đang hiểu** (từ biểu mẫu): QLDL nhập và giữ; với nơi gia công mới phải thống nhất trước đơn đầu tiên.

## 10. Thông tin mô tả của từng loại hàng

Danh sách thông tin của từng loại hàng đã nêu ở câu 1.4, 1.6, 1.7.

- **10.1** Thông tin nào đang chọn từ danh sách có sẵn, thông tin nào gõ tay?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: dòng đầu mỗi sheet có ghi cột nào *Click chọn*, cột nào *Nhập tay*, team DX chưa tổng
  > hợp hết.
- **10.2** Khi cần thêm một giá trị mới vào danh sách (ví dụ một màu mới), ai là người thêm?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **10.3** Kích thước lọt lòng của thùng do ai cung cấp?
  > **Team DX đang hiểu** (từ biểu mẫu): sổ ghi cần làm lại với Thiết kế để lấy số này.

## 11. Ai được xem và sửa

- **11.1** Hiện ai được tạo và sửa mã hàng?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): tạo theo loại mã như câu 1.10. Ai được sửa sau khi đã có mã thì chưa rõ.
- **11.2** Ai được lập và sửa định mức? Ai duyệt?
  > **Team DX đang hiểu** (từ khảo sát): bán thành phẩm: Điều phối NL/BTP lập, QLSX ký. Vật tư bao bì: Điều phối VTBB. Thành phẩm:
  > QLDL.
- **11.3** Thông tin nào chỉ một số người được xem (công thức, lượng nguyên liệu, giá)?
  > **Team DX đang hiểu** (từ biểu mẫu): bảng quy đổi dòng công thức và tên thật phụ gia mã `NA`. Lượng nguyên liệu và giá thì chưa
  > rõ.
- **11.4** Kinh doanh hiện được xem những gì về sản phẩm?
  > **Team DX đang hiểu** (từ khảo sát và biểu mẫu): kết quả khảo sát giá, dòng công thức phía Kinh doanh, dữ liệu vật tư bao bì cho
  > Kinh doanh.
- **11.5** Thu mua và Kế toán cần xem những gì?
  > **Team DX đang hiểu** (từ khảo sát): Kế toán nhận mã mới đã duyệt, giá vốn thực tế, bộ định mức thuế. Thu mua thì chưa rõ.
- **11.6** Các chữ ký trên phiếu định mức: khi lên phần mềm anh chị muốn duyệt trên phần mềm, hay vẫn in ra ký?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: hiện phiếu có các ô ký: kế toán trưởng, duyệt bao bì, duyệt pháp lý, duyệt giá.
- **11.7** Nơi gia công đang nhận định mức bằng cách nào?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: mới biết đơn đặt hàng và mockup gửi nơi gia công qua Zalo.

## 12. Quy tắc đặt mã

- **12.1** Quy tắc đặt mã bản 31/03/2026 có phải bản đang áp dụng không?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: team DX thấy bản này trong sổ nhãn mác.
- **12.2** Mã định mức trên quy trình (`BDMBTP_`, `BDMVT_`, `BDMTP_`) và trên sổ (`VT_`, `BĐMTP_`) viết hơi khác nhau. Anh chị đang
  dùng cách nào?
  > **Team DX đang hiểu** (từ biểu mẫu): trên sổ đang dùng `VT_HH4995_01`, `BĐMTP_HH3309_01`; định mức bán thành phẩm không có tiền
  > tố (ví dụ `ABB_TI_V1_01`).
- **12.3** Mã định mức bán thành phẩm hiện do người lập tự đặt. Nếu phần mềm tự sinh thì có tiện hơn không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **12.4** Nhóm mã BTPM có kế hoạch thay đổi trong năm 2027 không?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: sổ có ghi dự kiến bỏ năm 2027.
- **12.5** *Phí phạt*, *Chiết khấu*, *BTPNL* trong sổ khai báo có phải loại mã dùng thường xuyên không?
  > **Chưa rõ**, nhờ anh chị trả lời.

## 13. Cách tính

- **13.1** Nhờ giải thích cách tính giá bán thành phẩm ở sheet *3.1*.
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: team DX hiểu giá bán thành phẩm = nguyên liệu cấu thành + phí phối + phụ gia + vận
  > chuyển + chi phí khác, nhưng chưa hiểu hết cách chia ở sheet *3.1*.
- **13.2** Tỷ lệ chênh lệch khi test mẫu được tính so với số nào?
  > **Team DX đang hiểu** (từ biểu mẫu): so với hàm lượng trên giấy đăng ký.
- **13.3** Chênh lệch bao nhiêu thì coi là đạt?
  > **Team DX đang hiểu** (từ biểu mẫu): theo khung sai số của Nhà nước (từ ±15% với hàm lượng thấp đến ±2,5% với hàm lượng trên
  > 50%); nội bộ chỉ cho lệch tối đa 50% của ngưỡng đó.
- **13.4** Thuốc dạng lỏng: định mức tính theo lít hay theo kg?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: định mức ghi cho 1.000 kg hoặc 1.000 lít, có dùng tỷ trọng sau phối để đổi.
- **13.5** Tỷ trọng do ai cung cấp?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **13.6** Định mức thành phẩm ghi lượng ruột theo số trên nhãn hay theo lượng đóng thực tế?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: sổ có bảng thể tích chốt đóng (ví dụ nhãn 450 ml thì chốt đóng 440 ml).

## 14. Khảo sát công nghệ cọc nhãn mẫu tặng

- **14.1** Khảo sát công nghệ: mỗi lần gửi bao nhiêu bộ mẫu, ai quyết định?
  > **Team DX đang hiểu** (từ biểu mẫu): 11 bộ với một nơi gia công, 4–5 bộ với các nơi khác; Điều phối VTBB gửi, nơi gia công trả
  > kết quả trong 10–14 ngày. Ai quyết số bộ thì chưa rõ.
- **14.2** Kết quả khảo sát dùng được trong bao lâu?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **14.3** Cọc nhãn đang áp dụng với những nhà cung cấp nào?
  > **Team DX đang hiểu** (từ biểu mẫu): sổ ghi ba nơi, quy trình ghi thêm một nơi nữa. Nhờ anh chị cho danh sách đang áp dụng.
- **14.4** Tiền cọc tính theo từng mã nhãn hay theo hợp đồng?
  > **Team DX đang hiểu** (từ biểu mẫu): sổ cọc theo dõi theo mã hàng hóa + mã nhãn; QLDL làm hợp đồng hoặc phụ lục cọc.
- **14.5** Mẫu cho tặng nếu đạt và được dùng thật thì chuyển thành mã chính thức thế nào?
  > **Chưa rõ**, nhờ anh chị trả lời. Ghi chú: mới biết mẫu cho tặng không dùng cho sản xuất và không quản tồn.

## 15. Chuẩn bị dữ liệu khi lên phần mềm

- **15.1** Khi lên phần mềm, dữ liệu thật anh chị muốn tự nhập, hay cấp tệp để team DX nạp?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **15.2** Phần dữ liệu nào không được đưa ra ngoài phòng?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **15.3** Nên bắt đầu với nhóm sản phẩm nào trước (một thương hiệu, một nơi gia công)?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **15.4** Sheet *Bang chi tiet dinh muc* của sổ nhãn mác hiện còn cập nhật không?
  > **Chưa rõ**, nhờ anh chị trả lời.
- **15.5** Nhờ gửi mẫu in phiếu định mức đang dùng (bản trống).
  > **Chưa rõ**, nhờ anh chị trả lời.
