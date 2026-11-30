# CÂU HỎI PHẦN SẢN PHẨM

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

**Mục đích của tài liệu này.** Team DX cần trả lời được một câu hỏi lớn: *phòng Sản xuất định nghĩa và quản lý sản phẩm như thế
nào?* Câu hỏi lớn chia thành bảy nội dung, mỗi nội dung là một mục:

1. Sản phẩm, hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu được **định nghĩa** ra sao.
2. Mỗi loại gồm những thông tin gì (**cấu trúc dữ liệu**).
3. Mỗi thông tin **đang ghi ở tệp, sheet nào**.
4. Có những **quy trình** nào liên quan.
5. Có những **báo cáo** nào liên quan.
6. **Giá trị** của sản phẩm (giá, giá vốn) được xác định thế nào.
7. Những **nguyên tắc** phải tuân theo.

Sản phẩm là phần team DX đánh giá làm được đầu tiên và là nền cho kho, đơn hàng, giá vốn. Vòng này hỏi kỹ phần mã hàng, định mức
vật tư bao bì và giá; các việc làm sau (công thức, định mức bán thành phẩm, định mức thuế) chỉ hỏi ở mức khung, sẽ hỏi kỹ khi tới
lượt.

**Trả lời xong thì được gì.** Team DX gom câu trả lời thành bản mô tả sản phẩm và gửi lại để anh chị xác nhận. Bản đã xác nhận
là căn cứ để làm phần mềm phần Sản phẩm: phần mềm làm đúng theo những gì ghi trong đó; điều nào chưa xác nhận thì chưa làm.

**Cách trả lời.** Câu hỏi in đậm. Dưới mỗi câu, phần chữ nghiêng là cách team DX đang hiểu và nguồn. Trong 63 câu, team DX đã
ghi cách hiểu cho 42 câu; còn 21 câu chưa rõ.

- Câu có *Team DX đang hiểu*: nhờ anh chị ghi đúng hay chưa đúng, và viết rõ thêm những chỗ team DX hiểu chưa đủ. Phần này team DX
  đọc từ biểu mẫu và khảo sát nên có thể thiếu hoặc khác với cách làm thật.
- Câu ghi *Chưa rõ*: nhờ anh chị viết câu trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi ở vòng sau.
- Câu nào thuộc phòng ban khác, anh chị chỉ cần ghi tên phòng và người nên gặp; team DX sẽ hỏi trực tiếp.
- Mục 8 là những điều team DX đã ghi nhận từ khảo sát tháng 10; anh chị chỉ cần sửa dòng nào không còn đúng.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm.

## Mục lục

1. [Định nghĩa](#1-định-nghĩa)
2. [Cấu trúc dữ liệu của từng loại](#2-cấu-trúc-dữ-liệu-của-từng-loại)
3. [Thông tin đang ghi ở đâu](#3-thông-tin-đang-ghi-ở-đâu)
4. [Quy trình liên quan](#4-quy-trình-liên-quan)
5. [Báo cáo liên quan](#5-báo-cáo-liên-quan)
6. [Giá trị và giá](#6-giá-trị-và-giá)
7. [Nguyên tắc](#7-nguyên-tắc)
8. [Điều đã ghi nhận từ khảo sát tháng 10](#8-điều-đã-ghi-nhận-từ-khảo-sát-tháng-10)

## 1. Định nghĩa

- **1.1 Phòng Sản xuất gọi thế nào là một sản phẩm?**
  > *Team DX đang hiểu: Sản phẩm là một mã hàng hóa (`HH` + 4 số). Một mã là một sản phẩm bán được, xác định bởi thương hiệu +
  > khách hàng + tên nhãn hiệu + tên pháp lý + quy cách sản phẩm + quy cách thùng. Tên của mã ghép đúng theo thứ tự đó, ví dụ
  > `HH4995` … HAIHAMEC 3.6EC (Nước nâu đen) - 450ml - 40.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › DANH SÁCH TỔNG, QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.2 Tên pháp lý và tên nhãn hiệu khác nhau thế nào?**
  > *Team DX đang hiểu: Tên pháp lý là tên trên giấy đăng ký lưu hành, đi kèm thành phần đăng ký (hoạt chất + hàm lượng). Tên nhãn
  > hiệu là tên in trên nhãn cho từng khách hàng. Một tên pháp lý có nhiều tên nhãn hiệu; mỗi tên nhãn hiệu + quy cách là một mã
  > hàng hóa. Hai tên pháp lý có thể dùng chung một ruột.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › DANH SÁCH TỔNG; tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.3 Thương hiệu, khách hàng và công ty nội bộ quan hệ với nhau thế nào?**
  > *Team DX đang hiểu: Thương hiệu không trùng với công ty. Ví dụ một thương hiệu đặt hàng, nhưng hàng thuộc một công ty khác và
  > hóa đơn xuất cho công ty đó. Đơn của thương hiệu nào thì thương hiệu đó nắm và duyệt chi phí. Một thương hiệu thuộc một công
  > ty hay nhiều công ty, và khách hàng trong tên mã hàng hóa là ai, thì chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.4 Bán thành phẩm là gì, có mấy loại?**
  > *Team DX đang hiểu: Bán thành phẩm (ruột) là phần thuốc hoặc phân đã phối xong, sẵn sàng sang chai. Có bốn loại mã: `BTPR`
  > ruột tự phối hoặc nhập về; `BTPM` ruột mua thẳng từ nơi gia công (sổ có ghi dự kiến bỏ loại này năm 2027); `BTPNK` bán thành
  > phẩm nhập khẩu; `BTPCT` mã ghi công nợ khi nơi gia công bán gộp ruột với phần họ không tách được (thùng, chai, phí đóng gói).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX; sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.5 Nguyên liệu là gì, có mấy loại?**
  > *Team DX đang hiểu: Nguyên liệu là đầu vào để phối bán thành phẩm, có hàm lượng hoạt chất. Có ba loại mã: `NLT` nguyên liệu kỹ
  > thuật; `NLNK` nguyên liệu nhập khẩu; `NA` phụ gia được che tên thật (chỉ hiện Phụ gia NA0001).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX; tệp DRIVE ĐẦU VÀO SX › Data NL/BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.6 Vật tư bao bì gồm những phân loại nào?**
  > *Team DX đang hiểu: 11 phân loại, nhận ra bằng tiền tố mã: chai (`C..`), nắp (`NAP`), nhãn / túi (`N..`), thùng (`TH.`), nhãn
  > dán thùng (`NDT`), hộp (`HOP`), xô (`XO`), can (`CAN`), lon (`LON`), cốc đong (`COC`), seal (`SEAL`).*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › KHAI BÁO VTBB, DATA 2; sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.7 Dòng V và màu của ruột nghĩa là gì?**
  > *Team DX đang hiểu: Dòng V (V1 đến V6) là các biến thể của cùng một tên pháp lý, khác nhau ở phụ gia và định vị. Màu gồm màu
  > gốc của công thức và màu thực tế sau khi pha theo yêu cầu khách; có màu độc quyền theo khách hàng. Cùng một ruột, Kinh doanh
  > và nơi gia công có thể gọi bằng dòng V khác nhau, nên có bảng quy đổi.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.8 Định mức là gì, có mấy loại?**
  > *Team DX đang hiểu: Định mức là lượng cần dùng cho một sản phẩm; lệnh sản xuất = định mức nhân số lượng đặt. Có ba loại: định
  > mức bán thành phẩm (nguyên liệu cho 1.000 kg hoặc 1.000 lít ruột), định mức vật tư bao bì (bao bì cho 1 thành phẩm), định mức
  > thành phẩm (gộp ruột + bao bì + phí gia công cho 1 thành phẩm).*
  >
  > *Nguồn: khảo sát tháng 10; các sheet 3. BDM BTP, BDM VTBB, BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.9 Cấu thành nội bộ và cấu thành thuế là gì?**
  > *Team DX đang hiểu: Cấu thành ghi bên nào chuẩn bị gì cho một thành phẩm. Bộ nội bộ phản ánh thực tế vận hành (ai mang gì sang
  > nơi gia công). Bộ thuế phản ánh hồ sơ kế toán của từng công ty nội bộ (công ty nào đứng ra cấu thành, hóa đơn đi thế nào). Một
  > thành phẩm có thể có cả hai bộ định mức.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế; sheet BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.10 Hàng mua thành phẩm trọn gói có mã hàng hóa, định mức và giá vốn như hàng gia công không?**
  > *Team DX đang hiểu: Team DX mới biết một điều: mua thành phẩm trọn gói thì không lập định mức bán thành phẩm. Mã hàng hóa,
  > định mức vật tư bao bì và giá vốn của loại hàng này có khác hàng gia công không thì chưa rõ.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 8. QT QL NLBTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.11 Một đơn vị có khi nào vừa là nhà cung cấp vừa là nơi gia công không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **1.12 Phí phạt, Chiết khấu, BTPNL trong sổ khai báo là loại mã gì? Có quản như một mặt hàng không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **1.13 Còn khái niệm nào anh chị hay dùng khi nói về sản phẩm mà team DX chưa kể ở trên?**
  > *Chưa rõ. Nhờ anh chị bổ sung.*

  Anh chị trả lời: ………………………………

## 2. Cấu trúc dữ liệu của từng loại

- **2.1 Một mã hàng hóa được cấu thành từ những thành phần nào, và nối với nhau bằng gì?**
  > *Team DX đang hiểu: Một mã hàng hóa = một ruột (bán thành phẩm) + một bộ vật tư bao bì (chai, nắp, nhãn, thùng...) + phí gia
  > công (phí phối trộn `PPT`, phí sang chai đóng gói `PĐG`). Ruột lại phối từ nhiều nguyên liệu. Các thành phần nối với mã hàng
  > hóa qua định mức thành phẩm (mã hàng hóa → mã định mức vật tư bao bì + mã ruột + mã định mức bán thành phẩm). Riêng sổ Quản lý
  > nhãn mác ghi thẳng các mã bao bì trên dòng của mã hàng hóa.*
  >
  > *Nguồn: tệp 4. BDM thành phẩm › BDM TP; sổ Quản lý nhãn mác › Bang chi tiet dinh muc (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.2 Một mã hàng hóa đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Gồm sáu nhóm:*
  > - *mã, tên hàng hóa; thương hiệu, khách hàng;*
  > - *tên pháp lý, tên nhãn hiệu, dòng sản phẩm (phân bón, thuốc trừ sâu...), mô tả ruột (màu, dạng);*
  > - *quy cách sản phẩm (số + đơn vị g / ml), đơn vị tính (chai, gói, xô, can), quy cách thùng, hộp, bao;*
  > - *nơi gia công mặc định;*
  > - *công ty phân phối, công ty xuất hóa đơn đầu ra, công ty nhận hóa đơn đầu vào;*
  > - *tình trạng (đã in, chưa in, tạm ngưng, bỏ nhãn, mua thành phẩm), trạng thái nơi gia công duyệt nhãn, lưu ý độc quyền.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › DANH SÁCH TỔNG; tệp XUẤT NHẬP TỒN NL, BTP › QUẢN LÝ NHÃN MÁC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.3 Mỗi loại mã có những tình trạng nào? Mã ngưng dùng thì xử lý ra sao?**
  > *Chưa rõ. Team DX mới thấy cột tình trạng trên sổ nhãn mác (đã in, chưa in, tạm ngưng, bỏ nhãn, mua thành phẩm) nhưng chưa rõ
  > đó là tình trạng của nhãn hay của sản phẩm; vật tư bao bì, bán thành phẩm, nguyên liệu có tình trạng gì thì chưa thấy.*

  Anh chị trả lời: ………………………………

- **2.4 Mỗi phân loại vật tư bao bì đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Chia theo nhóm:*
  > - *Mọi vật tư: mã, tên, tên trên hóa đơn, phân loại, đơn vị tính.*
  > - *Chai, nắp, xô, can, cốc đong: chất liệu (PET, HDPE, PP...), hình dạng, kích thước cao x đường kính, trọng lượng, cổ chai,
  >   màu, nhận diện riêng (logo, garanti), kích thước nhãn phù hợp, nhà cung cấp tham khảo.*
  > - *Nhãn, túi, bao, nhãn dán thùng: chất liệu, thương hiệu / khách hàng, kích thước nhãn gồm mép dán, mã hàng hóa dùng nhãn
  >   này, tên pháp lý, thể tích / trọng lượng, nơi gia công nhận vật tư.*
  > - *Thùng, hộp: quy cách sản phẩm, thương hiệu, kích thước phủ bì, kích thước lọt lòng, trọng lượng, số lớp, cán màng, màu.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › KHAI BÁO VTBB, DATA 2; tệp DRIVE ĐẦU VÀO SX › Data VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.5 Vật tư bao bì nào dùng chung cho nhiều mã hàng hóa, vật tư nào riêng cho một mã?**
  > *Team DX đang hiểu: Nhãn, nhãn dán thùng và hộp riêng lấy 4 số cuối của mã hàng hóa, nên team DX hiểu là riêng cho từng mã
  > hàng hóa. Chai, nắp, thùng dùng chung cho nhiều mã. Một ruột dùng cho khoảng bao nhiêu mã hàng hóa thì chưa rõ.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.6 Một mã bán thành phẩm đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã, tên, loại mã, đơn vị tính; nhóm (thuốc bảo vệ thực vật / phân bón); tên pháp lý và thành phần đăng ký;
  > dòng V, màu, dạng ruột, dạng theo quy định (EC, SC, WP...), độ trong; tỷ trọng sau phối; mã công thức Lab.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP; tệp DRIVE ĐẦU VÀO SX › Data NL/BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.7 Một mã nguyên liệu đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã, tên, loại mã, đơn vị tính; hoạt chất và số CAS; hàm lượng trên nhãn (số + đơn vị %, g/l, g/kg); dạng,
  > màu, xuất xứ. Hàm lượng thực tế không ghi ở danh mục mà ghi theo từng lô nhập, sau khi test.*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX › Data NL/BTP; tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.8 Một bảng định mức vật tư bao bì gồm những gì?**
  > *Team DX đang hiểu: Đầu phiếu có mã định mức, phiên bản, ngày cập nhật, mã đơn đại diện, mã hàng hóa, đơn vị tính thành phẩm,
  > trọng lượng / thể tích, số trên hộp, số trên thùng, bên chuẩn bị (công ty / nơi gia công), lý do thay đổi, người duyệt. Mỗi
  > vật tư một dòng: nhóm, mã, đơn vị tính, định mức trên 1 thành phẩm. Sổ nhãn mác ghi theo 9 ô: chai, nắp, nhãn / túi, hộp, nhãn
  > dán thùng, thùng, vật tư khác 1–3.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB, 9. Phiếu BDM VTBB TP; sổ Quản lý nhãn mác › Bang chi tiet dinh muc (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.9 Bảng định mức bán thành phẩm và bảng định mức thành phẩm gồm những gì?**
  > *Team DX đang hiểu: Hai bảng:*
  > - *Định mức bán thành phẩm: đầu phiếu có mã định mức, phiên bản, mã công thức Lab, mã bán thành phẩm, tên pháp lý, dòng V,
  >   màu, tỷ trọng, người duyệt; mỗi hoạt chất một dòng gồm hàm lượng sản phẩm, hàm lượng yêu cầu sản xuất, mã nguyên liệu, hàm
  >   lượng của nguyên liệu, lượng cần trên 1.000.*
  > - *Định mức thành phẩm: đầu phiếu có mã định mức, phiên bản, mã hàng hóa, thể tích trên nhãn, quy cách thùng, mã định mức vật
  >   tư bao bì, mã ruột, mã định mức bán thành phẩm, thêm một bộ mã riêng cho thuế; mỗi dòng gồm loại thành phần, bên cung ứng
  >   (công ty hay nơi gia công), mã vật tư, số lượng trên 1 thành phẩm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP; tệp 4. BDM thành phẩm › BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.10 Định mức bán thành phẩm ghi đủ mọi thành phần (dung môi, phụ gia, chất mang) hay chỉ hoạt chất chính?**
  > *Chưa rõ. Biểu mẫu 3. BDM BTP chỉ thấy mỗi hoạt chất một dòng.*

  Anh chị trả lời: ………………………………

- **2.11 Định mức thành phẩm ghi lượng ruột theo số trên nhãn hay theo lượng đóng thực tế?**
  > *Chưa rõ. Biểu mẫu có bảng thể tích chốt đóng (ví dụ nhãn 450 ml thì chốt đóng 440 ml; có chỗ khác lại ghi 435 ml) nhưng chưa
  > ghi định mức lấy số nào.*

  Anh chị trả lời: ………………………………

- **2.12 Bảng đối chiếu mã DEGO với mã của nơi gia công gồm những gì, dùng khi nào, ai cập nhật?**
  > *Team DX đang hiểu: Mỗi dòng là một cặp: mã và tên của DEGO (lấy từ Misa), mã và tên phía nơi gia công (họ cung cấp), tên nơi
  > gia công, phân loại (vật tư bao bì hay nguyên liệu / bán thành phẩm). Dùng khi đối chiếu tồn kho và công nợ, vì số liệu họ gửi
  > mang mã của họ. QLDL nhập và giữ; hiện mới có một nơi gia công; với nơi gia công mới phải thống nhất trước đơn hàng đầu tiên.*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX › Data đồng bộ NCC GC; tệp CHECKLIST NCC GC MỚI (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.13 Một mã của DEGO có khi nào ứng với hai mã của cùng một nơi gia công không, và ngược lại?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **2.14 Đơn vị tính của DEGO và của nơi gia công có khi nào khác nhau không (ví dụ cái và kg)?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **2.15 Cùng một mã hàng hóa có khi nào làm ở hai nơi gia công không? Khi đó định mức có khác nhau không? Đổi nơi gia công thì xử
  lý thế nào?**
  > *Chưa rõ. Team DX mới thấy định mức thành phẩm có ghi bên chuẩn bị từng dòng theo nơi gia công, nên có thể có.*

  Anh chị trả lời: ………………………………

## 3. Thông tin đang ghi ở đâu

Các tệp đã nhận là biểu mẫu, chưa có số liệu thật — như vậy là đủ. Các câu dưới đây chỉ để hiểu mỗi tệp, mỗi sheet dùng làm gì.

- **3.1 Mỗi loại dữ liệu đang ghi ở tệp và sheet nào?**
  > *Team DX đang hiểu: Theo các biểu mẫu:*
  > - *Mã hàng hóa: sổ Quản lý nhãn mác › DANH SÁCH TỔNG; tệp DRIVE ĐẦU VÀO SX › Data HH.*
  > - *Vật tư bao bì: tệp XUẤT NHẬP TỒN - VTBB › KHAI BÁO VTBB, DATA 2; tệp DRIVE ĐẦU VÀO SX › Data VTBB.*
  > - *Bán thành phẩm, nguyên liệu: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP; tệp DRIVE ĐẦU VÀO SX › Data NL/BTP.*
  > - *Định mức bán thành phẩm: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP.*
  > - *Định mức vật tư bao bì: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB.*
  > - *Định mức thành phẩm: tệp 4. BDM thành phẩm › BDM TP.*
  > - *Mã phía nơi gia công: tệp DRIVE ĐẦU VÀO SX › Data đồng bộ NCC GC.*
  > - *Tên pháp lý: tệp DRIVE ĐẦU VÀO SX › Data pháp lý.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.2 Tệp DRIVE ĐẦU VÀO SX dùng cho việc gì? Các sheet Data ... trong đó là nơi nhập trực tiếp hay lấy từ tệp khác về?**
  > *Team DX đang hiểu: Là nơi nhập mã mới sau khi đã khai báo xong, là danh mục chung để các sổ khác lấy về, và là nơi tra để
  > kiểm trùng trước khi khai mã mới. Các sheet Data vừa nhập vừa lấy về: dòng đầu mỗi sheet ghi nguồn của từng cột (Lấy từ Misa,
  > Lấy từ thu mua, Nhập tay, Click chọn, Công thức).*
  >
  > *Nguồn: khảo sát tháng 10; tệp DRIVE ĐẦU VÀO SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.3 Mỗi loại dữ liệu do bộ phận nào giữ bản gốc?**
  > *Team DX đang hiểu: Mã hàng hóa — Thiết kế (sổ nhãn mác, các sổ khác chỉ lấy về để tra); vật tư bao bì — Điều phối VTBB;
  > nguyên liệu, bán thành phẩm — Thu mua và Điều phối NL/BTP; tên pháp lý — Pháp lý; nơi gia công và bảng đối chiếu mã — QLDL.*
  >
  > *Nguồn: sổ Quản lý nhãn mác; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.4 Giá và giá vốn đang được quản ở tệp nào?**
  > *Team DX đang hiểu: Ở bộ Drive QL Giá vốn: tệp 1. ĐẦU VÀO GIÁ VỐN (giá nhập kho, bảng giá nơi gia công, phí phối, phí đóng
  > gói, định mức thành phẩm) và tệp 2. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) (mẫu duyệt giá). Khảo sát ghi chuyên viên Giá vốn dùng sổ
  > Quản lý giá vốn 2026 để tính giá vốn thành phẩm và lưu giá của mọi nơi gia công.*
  >
  > *Nguồn: khảo sát tháng 10; bộ Drive QL Giá vốn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.5 Danh mục mã được chép ở nhiều tệp (các sheet DATA 1, Data 1 (mới), DATA MỚI, Quản lý nhãn mác trong tệp của Pháp lý, Điều
  phối, Giá vốn, hai tệp xuất nhập tồn). Các bản chép này tự cập nhật theo bản gốc hay phải chép tay?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **3.6 Sheet Bang chi tiet dinh muc của sổ nhãn mác hiện còn được cập nhật không? Nó và sheet BDM VTBB, bản nào là bản đang
  dùng?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **3.7 Trong các tệp đã gửi, sheet nào để nhập liệu, sheet nào để tra, sheet nào để in?**
  > *Chưa rõ. Team DX mới phân loại được một phần; nhờ anh chị đánh dấu trên mục lục của từng tệp.*

  Anh chị trả lời: ………………………………

## 4. Quy trình liên quan

- **4.1 Có những quy trình nào liên quan tới sản phẩm?**
  > *Team DX đang hiểu: Sáu quy trình chính: (1) khai báo mã mới; (2) đưa công thức mới và test mẫu; (3) lập định mức bán thành
  > phẩm; (4) lập định mức vật tư bao bì; (5) lập định mức thành phẩm; (6) lập định mức thuế. Ngoài ra có ba sổ theo dõi phụ: khảo
  > sát công nghệ, cọc nhãn, mẫu cho tặng (sẽ hỏi ở vòng sau). Trong tệp QUY TRÌNH SẢN XUẤT, các việc này nằm ở quy trình số 2, 7,
  > 8 và 9.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT (các sheet 2, 2.1, 7, 8, 9); hai tệp xuất nhập tồn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.2 Khai báo mã mới diễn ra thế nào?**
  > *Team DX đang hiểu: Bộ phận phát sinh xác định cần mã mới → người khai báo kiểm trùng với danh mục → lập mã và tên theo quy
  > tắc vào mẫu khai báo → QLSX duyệt (mã của Thu mua thì quản lý Thu mua duyệt) → gửi file đã duyệt lên nhóm Zalo Sản xuất – Kế
  > toán → Kế toán tạo mã trên Misa → người khai báo lấy mã, tên, đơn vị tính về danh mục và bổ sung thông tin chi tiết. Làm khi
  > phát sinh, không theo định kỳ.*
  >
  > *Nguồn: khảo sát tháng 10; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.3 Một sản phẩm mới bắt đầu từ đâu, và các mã được khai theo thứ tự nào?**
  > *Team DX đang hiểu: Bắt đầu từ yêu cầu của Kinh doanh hoặc của QLSX. Thứ tự khai các mã (nguyên liệu, bán thành phẩm, vật tư
  > bao bì, hàng hóa) thì chưa rõ; biểu mẫu chỉ ghi mỗi loại mã do một bộ phận khai.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 2. Theo dõi công thức mới (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.4 Lập định mức vật tư bao bì diễn ra thế nào?**
  > *Team DX đang hiểu: Thiết kế gắn mã bao bì vào mockup khi khai mã hàng hóa → Điều phối VTBB khai mã vật tư mới nếu chưa có →
  > xác định bên chuẩn bị từng vật tư (công ty mang sang hay nơi gia công tự lo) → tra định mức cũ, khác quy cách hoặc đổi chất
  > liệu thì lập mới → QLSX duyệt, in phiếu trình ký → gửi mã định mức cho QLDL.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB, 9. Phiếu BDM VTBB TP; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.5 Các quy trình còn lại diễn ra thế nào? (mức khung; team DX sẽ hỏi kỹ khi tới lượt làm)**
  > *Team DX đang hiểu: Team DX hiểu ngắn gọn:*
  > - *Công thức mới và test mẫu: Điều phối NL/BTP ghi yêu cầu → Lab phối mẫu → QLSX duyệt → nơi gia công phối thử → Lab test
  >   ngoại dạng và hàm lượng → đạt thì chốt công thức, khai mã bán thành phẩm.*
  > - *Định mức bán thành phẩm: Điều phối NL/BTP lấy công thức từ Lab, tra định mức cũ, lập mỗi hoạt chất một dòng, QLSX ký. Mua
  >   thành phẩm trọn gói thì bỏ qua.*
  > - *Định mức thành phẩm: QLDL ghép định mức bán thành phẩm với định mức vật tư bao bì, thêm phí gia công, ghi bên cung ứng từng
  >   dòng; lập cả bộ nội bộ và bộ thuế; QLSX duyệt.*
  > - *Định mức thuế: lập theo mã và tên trên hóa đơn của công ty đứng ra cấu thành; QLSX và kế toán trưởng ký; làm trước khi đưa
  >   vào sản xuất; nơi gia công tự cấu thành thì DEGO không làm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 2, 2.1, 3. BDM BTP; tệp 4. BDM thành phẩm; tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế (biểu
  > mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.6 Khi sản phẩm đang bán đổi chai, đổi nhãn hoặc đổi thùng, lúc nào khai mã hàng hóa mới, lúc nào chỉ lên phiên bản định
  mức?**
  > *Chưa rõ. Team DX mới biết vật tư đổi chất liệu, kích thước, màu, hình dạng thì khai mã vật tư mới và định mức vật tư bao bì
  > lên phiên bản mới. Còn khi nào phải khai mã hàng hóa mới thì biểu mẫu ghi cả hai cách mà chưa ghi ranh giới. Nhờ anh chị cho
  > một hai ví dụ gần đây.*

  Anh chị trả lời: ………………………………

- **4.7 Có hay khai trùng mã, hoặc không tìm ra mã đã có không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **4.8 Từ lúc có yêu cầu đến lúc đủ mã và định mức để đặt gia công thường mất bao lâu?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 5. Báo cáo liên quan

Dưới đây là các báo cáo, bảng tra liên quan tới sản phẩm team DX thấy trong biểu mẫu. Ba cột cuối nhờ anh chị đánh dấu.

| # | Báo cáo / bảng tra | Nằm ở | Team DX hiểu nó dùng để | Dùng thường xuyên | Thiếu là không làm việc được | Đang phải làm tay |
|---|---|---|---|---|---|---|
| a | Danh sách mã hàng hóa | Sổ *Quản lý nhãn mác* › *DANH SÁCH TỔNG* | Tra một mã thuộc thương hiệu nào, làm ở đâu, còn bán hay đã ngưng | | | |
| b | Bảng chi tiết định mức | Sổ *Quản lý nhãn mác* › *Bang chi tiet dinh muc* | Xem một thành phẩm dùng chai, nắp, nhãn, thùng nào | | | |
| c | Tình trạng nhãn | Sổ *Quản lý nhãn mác* | Thiết kế và Kinh doanh biết nhãn nào đã in, chưa in, tạm ngưng, độc quyền | | | |
| d | Phiếu định mức in ký | *XUẤT NHẬP TỒN - VTBB* › *9. Phiếu BDM VTBB TP* | Bản in có chữ ký để lưu và gửi nơi gia công | | | |
| đ | Tính lượng nguyên liệu và giá bán thành phẩm | *XUẤT NHẬP TỒN NL, BTP* › *3.1* | Tính cần bao nhiêu nguyên liệu cho một mẻ và giá thành bán thành phẩm | | | |
| e | Theo dõi công thức mới, test mẫu | *XUẤT NHẬP TỒN NL, BTP* › *2*, *2.1* | Biết công thức nào đang thử, mẫu đạt hay chưa | | | |
| g | Dữ liệu vật tư bao bì cho Kinh doanh | Quy trình 9, mục H | Kinh doanh tra bao bì, kích thước nhãn, giá thấp nhất / cao nhất 5 lần mua gần nhất | | | |
| h | Sổ khảo sát công nghệ, cọc nhãn, mẫu cho tặng | *XUẤT NHẬP TỒN - VTBB* | Theo dõi vật tư nào chạy được ở nơi gia công nào, tiền cọc nhãn, mẫu tặng | | | |

- **5.1 Cách hiểu ở bảng trên có đúng không? Nhờ anh chị sửa dòng hiểu sai và đánh dấu ba cột cuối.**
  > *Team DX đang hiểu: Như tám dòng của bảng; cột Nằm ở là nguồn.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.2 Còn báo cáo hoặc bảng tra nào về sản phẩm chưa có trong bảng?**
  > *Chưa rõ. Nhờ anh chị bổ sung.*

  Anh chị trả lời: ………………………………

- **5.3 Báo cáo nào phải gửi cho phòng khác hoặc Ban giám đốc? Gửi định kỳ thế nào?**
  > *Chưa rõ. Team DX mới biết hai luồng: kết quả khảo sát giá gửi Kinh doanh, và giá vốn thực tế gửi Kế toán khi hàng về kho.*

  Anh chị trả lời: ………………………………

## 6. Giá trị và giá

- **6.1 Giá vốn của một thành phẩm gồm những khoản nào?**
  > *Team DX đang hiểu: Giá vốn thành phẩm = giá ruột + giá vật tư bao bì + phí gia công / đóng gói + phụ gia + chi phí khác; cộng
  > VAT ở cuối. Tính theo định mức: mỗi thành phần lấy đơn giá nhân định mức trên 1 thành phẩm, chỉ cộng các thành phần do công ty
  > cung cấp (phần nơi gia công lo đã nằm trong giá của họ).*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN và 2. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › mẫu duyệt giá thành phẩm, chi tiết giá thành phẩm (biểu
  > mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.2 Giá vốn của một bán thành phẩm gồm những khoản nào?**
  > *Team DX đang hiểu: Giá vốn bán thành phẩm = nguyên liệu cấu thành + phí phối + phụ gia + vận chuyển + chi phí khác. Mẫu duyệt
  > so bốn giá: giá nơi gia công báo, giá vốn sản xuất, giá Kinh doanh, giá chốt. Team DX chưa hiểu hết cách chia ở sheet 3.1 Tính
  > lượng NL và giá BTP, nhờ anh chị giải thích thêm.*
  >
  > *Nguồn: tệp 2. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › mẫu duyệt giá NL/BTP; tệp XUẤT NHẬP TỒN NL, BTP › 3.1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.3 Giá của từng khoản lấy từ đâu?**
  > *Team DX đang hiểu: Nguyên liệu, bán thành phẩm lấy giá nhập kho theo từng lô. Vật tư bao bì lấy giá nhập kho, trích theo mã
  > đơn mua trên Misa. Phí gia công lấy từ bảng giá nơi gia công theo hợp đồng; phí phối theo tên pháp lý + dòng V + màu; phí đóng
  > gói theo khoảng thể tích.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho NLBTP, Giá Nhập kho VTBB, Bảng giá NCC GC, Phí phối, Phí đóng gói (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.4 Hao hụt, phí lưu kho, chiết khấu, tiền phạt có được cộng vào giá vốn không?**
  > *Team DX đang hiểu: Chiết khấu và phạt từ nơi gia công tính theo lệnh sản xuất (số lượng × đơn giá công nợ × tỷ lệ). Hao hụt
  > và phí lưu kho có cộng vào giá vốn không thì chưa rõ.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › sheet chi phí khác từ nơi gia công (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.5 Giá vốn sản xuất và giá vốn kinh doanh khác nhau thế nào?**
  > *Chưa rõ. Biểu mẫu có hai cột giá cho từng thành phần và tính biên Kinh doanh − Sản xuất, nhưng chưa ghi vì sao hai giá khác
  > nhau.*

  Anh chị trả lời: ………………………………

- **6.6 Giá vốn tính trước hay sau VAT?**
  > *Chưa rõ. Giá nhập vật tư bao bì ghi đã gồm VAT và vận chuyển, còn mẫu duyệt giá thành phẩm cộng VAT ở cuối.*

  Anh chị trả lời: ………………………………

- **6.7 Một con số giá vốn gắn với cái gì: mã hàng hóa, nơi gia công, phiên bản định mức, hay từng đơn?**
  > *Team DX đang hiểu: Khảo sát ghi giá vốn được tính ở ba lúc (khi khảo sát, khi có đơn, khi hàng về kho), nên team DX hiểu giá
  > vốn gắn với từng đơn; phí gia công thì theo từng nơi gia công. Có giữ một giá vốn chuẩn cho mỗi mã hàng hóa hay không thì chưa
  > rõ.*
  >
  > *Nguồn: khảo sát tháng 10; tệp 1. ĐẦU VÀO GIÁ VỐN › Bảng giá NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.8 Giá đã chốt có được điều chỉnh không? Điều chỉnh thế nào, trong trường hợp nào?**
  > *Team DX đang hiểu: Có. Khi có giá mới thì không xóa dòng cũ: ghi ngày kết thúc cho dòng cũ, chuyển sang Ngưng áp dụng - có
  > giá mới, rồi thêm dòng giá mới. Thường điều chỉnh khi nơi gia công báo giá mới, giá nhập nguyên liệu hoặc vật tư bao bì thay
  > đổi, hoặc phát sinh chi phí từ nơi gia công (phải có biên bản hoặc thỏa thuận trước).*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › hướng dẫn sử dụng (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

## 7. Nguyên tắc

- **7.1 Mã và tên của từng loại đặt theo quy tắc nào?**
  > *Team DX đang hiểu: Mỗi loại có tiền tố riêng + 4 số chạy (`NLT`, `BTPR`, `NAP`, `HH`...). Chai thêm chữ chất liệu và hình
  > dạng (`CPT` = chai PET tròn). Nhãn, nhãn dán thùng, hộp riêng, `BTPCT` lấy 4 số cuối của mã hàng hóa. Tên ghép từ các thông
  > tin của mã theo mẫu cố định. Bản quy tắc team DX có là bản ngày 31/03/2026; nhờ anh chị xác nhận đây là bản đang dùng.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.2 Khi nào phải khai mã mới?**
  > *Team DX đang hiểu: Vật tư bao bì đổi chất liệu, kích thước, màu, hình dạng; nguyên liệu đổi hàm lượng; bán thành phẩm đổi
  > dạng, dòng V, màu, hàm lượng. Mã đã cấp thì không đổi và không dùng lại. Thông tin trùng với mã cũ thì không khai, phản hồi
  > cho người yêu cầu.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.3 Ai khai loại mã nào?**
  > *Team DX đang hiểu: Mã hàng hóa do Thiết kế; chai, nắp, nhãn, hộp, thùng, nhãn dán thùng do Điều phối VTBB; nguyên liệu,
  > `BTPR`, `BTPNK` do Thu mua. Riêng `BTPM`, `BTPCT`, phí phối, phí đóng gói thì hai biểu mẫu ghi khác nhau: quy trình ghi `BTPM`
  > do Điều phối NL/BTP và ba loại còn lại do QLDL; bản quy tắc 31/03/2026 ghi `BTPM` do QLDL và ba loại còn lại do Điều phối. Nhờ
  > anh chị cho biết hiện đang làm theo cách nào.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX; sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.4 Mã của các bảng định mức đặt thế nào?**
  > *Team DX đang hiểu: Hai số cuối là số phiên bản. Trên sổ đang dùng: định mức vật tư bao bì `VT_` + mã hàng hóa + số (ví dụ
  > `VT_HH4995_01`); định mức thành phẩm `BĐMTP_` + mã hàng hóa + số; định mức bán thành phẩm ghép viết tắt tên pháp lý + mã màu +
  > dòng V + số (ví dụ `ABB_TI_V1_01`). Quy trình thì ghi tiền tố `BDMBTP_`, `BDMVT_`, `BDMTP_`. Anh chị đang dùng cách nào?*
  >
  > *Nguồn: các sheet 3. BDM BTP, BDM VTBB, BDM TP; tệp QUY TRÌNH SẢN XUẤT › 2.1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.5 Khi nào một bảng định mức phải lên phiên bản mới? Bản cũ xử lý thế nào? Có khi nào hai phiên bản cùng dùng một lúc
  không?**
  > *Team DX đang hiểu: Định mức vật tư bao bì lên phiên bản khi khác quy cách hoặc đổi vật tư, có ghi lý do. Định mức bán thành
  > phẩm lên phiên bản khi đổi dạng, đổi hàm lượng nguyên liệu, đổi tỷ trọng, hoặc dùng lô nguyên liệu có hàm lượng thực tế khác;
  > vì vậy hai lô nguyên liệu khác hàm lượng (ví dụ 95% và 97,8%) có hai phiên bản cùng dùng. Trước khi lập mới phải tra bản cũ,
  > có rồi thì dùng lại. Bản cũ không xóa, không sửa đè; đơn cũ vẫn theo phiên bản lúc sản xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP; tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB; quy trình (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.6 Định mức thuế: sản phẩm nào cũng phải có không?**
  > *Team DX đang hiểu: Chỉ làm khi công ty nội bộ đứng ra cấu thành hoặc chuẩn bị một phần; nơi gia công tự cấu thành thì không
  > làm. Mỗi công ty nội bộ một bộ.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.7 Thông tin nào về sản phẩm thuộc diện bảo mật? Kinh doanh, Kế toán, Thu mua được xem những gì?**
  > *Team DX đang hiểu: Bảo mật: bảng quy đổi dòng công thức giữa Kinh doanh và nơi gia công (sheet có ghi rõ là bảo mật), và tên
  > thật của phụ gia mã `NA`. Kinh doanh xem kết quả khảo sát giá, dòng công thức phía Kinh doanh, dữ liệu vật tư bao bì. Kế toán
  > nhận mã mới đã duyệt, giá vốn thực tế, bộ định mức thuế. Lượng nguyên liệu trong định mức và giá có bảo mật không, Thu mua
  > được xem gì, phần dữ liệu nào không được đưa ra ngoài phòng thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu); khảo sát
  > tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.8 Ai được sửa thông tin của một mã sau khi mã đã được tạo?**
  > *Chưa rõ. Team DX mới biết Trưởng phòng là chủ mọi Drive và cấp quyền cho từng người.*

  Anh chị trả lời: ………………………………

- **7.9 Nơi gia công đang nhận định mức bằng cách nào?**
  > *Chưa rõ. Team DX mới biết đơn đặt hàng và mockup gửi nơi gia công qua Zalo.*

  Anh chị trả lời: ………………………………

## 8. Điều đã ghi nhận từ khảo sát tháng 10

Các điều dưới đây phòng Sản xuất đã trả lời trong khảo sát tháng 10. Team DX ghi lại để anh chị kiểm một lần; dòng nào không còn
đúng thì sửa vào cột cuối, dòng đúng thì để trống.

| # | Điều đã ghi nhận | Nếu không còn đúng, nhờ sửa lại |
|---|---|---|
| 1 | Nhà cung cấp chỉ bán nguyên liệu, bán thành phẩm, bao bì. Nơi gia công là nhà máy phối và đóng gói. | |
| 2 | Định mức bán thành phẩm do Điều phối NL/BTP lập (lấy công thức từ Drive của Lab) và chịu trách nhiệm, QLSX ký duyệt. Định mức vật tư bao bì do Điều phối VTBB lập. Định mức thành phẩm do QLDL lập trên cơ sở hai bảng kia. | |
| 3 | Mã mới: QLSX duyệt mã do các nhóm của phòng khai; người khai báo tự chịu trách nhiệm cuối về trùng mã và sai quy tắc; mã phải có trên Misa rồi mới dùng. | |
| 4 | Giá vốn tính ở ba lúc: khi khảo sát hoặc khi giá thay đổi (gửi Kinh doanh); khi có đơn (giá đổi thì báo lại Kinh doanh); khi hàng sản xuất xong về kho (giá thực tế, gửi Kế toán trong ngày). | |
| 5 | Chuyên viên Giá vốn tính giá vốn và chịu trách nhiệm về kết quả; QLDL cung cấp số liệu; QLSX duyệt. | |
| 6 | Chuyên viên Giá vốn giữ sổ giá vốn. Kinh doanh xem kết quả khảo sát giá trên Drive Dự trù kinh doanh. | |
| 7 | Trưởng phòng là chủ mọi Drive làm việc và cấp quyền cho từng người. | |
