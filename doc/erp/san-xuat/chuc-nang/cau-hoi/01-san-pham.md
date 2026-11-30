# CÂU HỎI PHẦN SẢN PHẨM

| | |
|---|---|
| Bản | 1.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

**Bộ tài liệu và mục đích chung.** Tài liệu này thuộc bộ ba tài liệu team DX gửi phòng Sản xuất: kế hoạch gợi ý và cách làm việc
(nên đọc trước, vì ghi rõ mục đích và cách làm), câu hỏi phần Sản phẩm, câu hỏi phần Kho. Mục đích chung: team DX hiểu đúng cách
anh chị đang làm trước khi làm phần mềm, để phần mềm thay được sheet mà không làm đổi cách làm việc của anh chị ngoài ý muốn.

Sản phẩm và Kho là hai phần team DX đánh giá làm được đầu tiên và là nền cho các quy trình khác. Hai phần này có nhiều phòng ban
cùng tham gia; câu nào thuộc phòng khác, anh chị chỉ cần ghi tên phòng và người nên gặp, team DX sẽ hỏi trực tiếp.

**Mục đích của tài liệu này.** Team DX cần trả lời được một câu hỏi lớn: *phòng Sản xuất định nghĩa và quản lý sản phẩm như thế nào?* Câu hỏi lớn
chia thành bảy phần, mỗi phần là một mục của tài liệu này:

1. Sản phẩm, hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu được **định nghĩa** ra sao.
2. Mỗi loại gồm những thông tin gì (**cấu trúc dữ liệu**).
3. Mỗi thông tin **đang ghi ở tệp, sheet nào**.
4. Có những **quy trình** nào liên quan.
5. Có những **báo cáo** nào liên quan.
6. **Giá trị** của sản phẩm (giá, giá vốn) được xác định thế nào.
7. Những **nguyên tắc** phải tuân theo.

Hai mục cuối (8, 9) hỏi thêm về khó khăn hiện tại và việc chuẩn bị khi lên phần mềm.

Câu hỏi in đậm. Dưới mỗi câu, phần chữ nghiêng là cách team DX đang hiểu và nguồn. Trong 119 câu, team DX tự trả lời được
72 câu từ khảo sát tháng 10 và từ các biểu mẫu; còn 47 câu chưa rõ.

**Trả lời xong thì được gì.** Team DX gom câu trả lời thành bản mô tả sản phẩm và gửi lại để anh chị xác nhận. Bản đã xác nhận
là căn cứ để làm phần mềm phần Sản phẩm: phần mềm làm đúng theo những gì ghi trong đó; điều nào chưa xác nhận thì chưa làm.

**Cách trả lời.**

- Câu có *Team DX đang hiểu*: nhờ anh chị ghi đúng hay chưa đúng, và viết rõ thêm những chỗ team DX hiểu chưa đủ. Phần này team DX
  đọc từ biểu mẫu và khảo sát nên có thể thiếu hoặc khác với cách làm thật.
- Câu ghi *Chưa rõ*: nhờ anh chị viết câu trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi ở vòng sau.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm.

## Mục lục

1. [Định nghĩa](#1-định-nghĩa)
2. [Cấu trúc dữ liệu của từng loại](#2-cấu-trúc-dữ-liệu-của-từng-loại)
3. [Thông tin đang ghi ở đâu](#3-thông-tin-đang-ghi-ở-đâu)
4. [Quy trình liên quan](#4-quy-trình-liên-quan)
5. [Báo cáo liên quan](#5-báo-cáo-liên-quan)
6. [Giá trị và giá](#6-giá-trị-và-giá)
7. [Nguyên tắc](#7-nguyên-tắc)
8. [Khó khăn khi làm bằng sheet](#8-khó-khăn-khi-làm-bằng-sheet)
9. [Chuẩn bị khi lên phần mềm](#9-chuẩn-bị-khi-lên-phần-mềm)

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

- **1.3 Bán thành phẩm là gì, có mấy loại?**
  > *Team DX đang hiểu: Bán thành phẩm (ruột) là phần thuốc hoặc phân đã phối xong, sẵn sàng sang chai. Có bốn loại mã: `BTPR`
  > ruột tự phối hoặc nhập về; `BTPM` ruột mua thẳng từ nơi gia công; `BTPNK` bán thành phẩm nhập khẩu; `BTPCT` mã ghi công nợ khi
  > nơi gia công bán gộp ruột với phần họ không tách được (thùng, chai, phí đóng gói).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX; sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.4 Nguyên liệu là gì, có mấy loại?**
  > *Team DX đang hiểu: Nguyên liệu là đầu vào để phối bán thành phẩm, có hàm lượng hoạt chất. Có ba loại mã: `NLT` nguyên liệu kỹ
  > thuật; `NLNK` nguyên liệu nhập khẩu; `NA` phụ gia được che tên thật (chỉ hiện Phụ gia NA0001).*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX; tệp DRIVE ĐẦU VÀO SX › Data NL/BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.5 Vật tư bao bì gồm những phân loại nào?**
  > *Team DX đang hiểu: 11 phân loại, nhận ra bằng tiền tố mã: chai (`C..`), nắp (`NAP`), nhãn / túi (`N..`), thùng (`TH.`), nhãn
  > dán thùng (`NDT`), hộp (`HOP`), xô (`XO`), can (`CAN`), lon (`LON`), cốc đong (`COC`), seal (`SEAL`).*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › KHAI BÁO VTBB, DATA 2; sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.6 Dòng V và màu của ruột nghĩa là gì?**
  > *Team DX đang hiểu: Dòng V (V1 đến V6) là các biến thể của cùng một tên pháp lý, khác nhau ở phụ gia và định vị. Màu gồm màu
  > gốc của công thức và màu thực tế sau khi pha theo yêu cầu khách; có màu độc quyền theo khách hàng. Cùng một ruột, Kinh doanh
  > và nơi gia công có thể gọi bằng dòng V khác nhau, nên có bảng quy đổi.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.7 Định mức là gì, có mấy loại?**
  > *Team DX đang hiểu: Định mức là lượng cần dùng cho một sản phẩm; lệnh sản xuất = định mức nhân số lượng đặt. Có ba loại: định
  > mức bán thành phẩm (nguyên liệu cho 1.000 kg hoặc 1.000 lít ruột), định mức vật tư bao bì (bao bì cho 1 thành phẩm), định mức
  > thành phẩm (gộp ruột + bao bì + phí gia công cho 1 thành phẩm).*
  >
  > *Nguồn: khảo sát tháng 10; các sheet 3. BDM BTP, BDM VTBB, BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.8 Cấu thành nội bộ và cấu thành thuế là gì?**
  > *Team DX đang hiểu: Cấu thành ghi bên nào chuẩn bị gì cho một thành phẩm. Bộ nội bộ phản ánh thực tế vận hành (ai mang gì sang
  > nơi gia công). Bộ thuế phản ánh hồ sơ kế toán của từng công ty nội bộ (công ty nào đứng ra cấu thành, hóa đơn đi thế nào). Một
  > thành phẩm có thể có cả hai bộ định mức.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế; sheet BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.9 Nhà cung cấp và nơi gia công khác nhau thế nào?**
  > *Team DX đang hiểu: Nhà cung cấp chỉ bán nguyên liệu, bán thành phẩm, bao bì. Nơi gia công (NCC GC) là nhà máy phối và đóng
  > gói phân bón, thuốc bảo vệ thực vật.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **1.10 Còn khái niệm nào anh chị hay dùng khi nói về sản phẩm mà team DX chưa kể ở trên?**
  > *Chưa rõ. Nhờ anh chị bổ sung.*

  Anh chị trả lời: ………………………………

## 2. Cấu trúc dữ liệu của từng loại

- **2.1 Một mã hàng hóa được cấu thành từ những thành phần nào?**
  > *Team DX đang hiểu: Một mã hàng hóa = một ruột (bán thành phẩm) + một bộ vật tư bao bì (chai, nắp, nhãn, thùng...) + phí gia
  > công (phí phối trộn `PPT`, phí sang chai đóng gói `PĐG`). Ruột lại phối từ nhiều nguyên liệu. Đi kèm là tên pháp lý và nơi gia
  > công.*
  >
  > *Nguồn: tệp 4. BDM thành phẩm › BDM TP; tệp 1. ĐẦU VÀO GIÁ VỐN › BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.2 Các thành phần nối với mã hàng hóa bằng gì?**
  > *Team DX đang hiểu: Nối qua định mức thành phẩm: mã hàng hóa → mã định mức vật tư bao bì + mã ruột + mã định mức bán thành
  > phẩm. Riêng sổ Quản lý nhãn mác ghi thẳng các mã bao bì (chai, nhãn, túi, thùng, nhãn dán thùng, nắp, hộp) trên dòng của mã
  > hàng hóa.*
  >
  > *Nguồn: sheet BDM TP; sổ Quản lý nhãn mác › Bang chi tiet dinh muc (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.3 Một mã hàng hóa đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Gồm sáu nhóm:*
  > - *mã, tên hàng hóa; thương hiệu, khách hàng;*
  > - *tên pháp lý, tên nhãn hiệu, dòng sản phẩm (phân bón, thuốc trừ sâu...), mô tả ruột (màu, dạng);*
  > - *quy cách sản phẩm (số + đơn vị g / ml), đơn vị tính (chai, gói, xô, can), quy cách thùng, hộp, bao;*
  > - *nơi gia công mặc định;*
  > - *công ty phân phối, công ty xuất hóa đơn đầu ra, công ty nhận hóa đơn đầu vào;*
  > - *tình trạng sản phẩm (đã in, chưa in, tạm ngưng, bỏ nhãn, mua thành phẩm), trạng thái nơi gia công duyệt nhãn, lưu ý độc
  >   quyền.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › DANH SÁCH TỔNG; tệp XUẤT NHẬP TỒN NL, BTP › QUẢN LÝ NHÃN MÁC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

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

- **2.5 Một mã bán thành phẩm đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã, tên, loại mã, đơn vị tính; nhóm (thuốc bảo vệ thực vật / phân bón); tên pháp lý và thành phần đăng ký;
  > dòng V, màu, dạng ruột, dạng theo quy định (EC, SC, WP...), độ trong; tỷ trọng sau phối; mã công thức Lab.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP; tệp DRIVE ĐẦU VÀO SX › Data NL/BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.6 Một mã nguyên liệu đang ghi những thông tin gì?**
  > *Team DX đang hiểu: Mã, tên, loại mã, đơn vị tính; hoạt chất và số CAS; hàm lượng trên nhãn (số + đơn vị %, g/l, g/kg); dạng,
  > màu, xuất xứ. Hàm lượng thực tế không ghi ở danh mục mà ghi theo từng lô nhập, sau khi test.*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX › Data NL/BTP; tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.7 Một bảng định mức bán thành phẩm gồm những gì?**
  > *Team DX đang hiểu: Đầu phiếu có mã định mức, phiên bản, ngày cập nhật, mã công thức Lab, mã bán thành phẩm, tên pháp lý, dòng
  > V, màu, tỷ trọng, đơn vị chuẩn bị nguyên liệu, người duyệt, ngày duyệt. Mỗi hoạt chất một dòng: hàm lượng sản phẩm, hàm lượng
  > yêu cầu sản xuất, sai số phối chế, mã nguyên liệu, hàm lượng trên nhãn và hàm lượng thực tế của nguyên liệu, lượng cần trên
  > 1.000 (tự tính).*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.8 Một bảng định mức vật tư bao bì gồm những gì?**
  > *Team DX đang hiểu: Đầu phiếu có mã định mức, phiên bản, ngày cập nhật, mã đơn đại diện, mã hàng hóa, đơn vị tính thành phẩm,
  > trọng lượng / thể tích, số trên hộp, số trên thùng, bên chuẩn bị (công ty / nơi gia công), lý do thay đổi, người duyệt. Mỗi
  > vật tư một dòng: nhóm, mã, đơn vị tính, định mức trên 1 thành phẩm. Sổ nhãn mác ghi theo 9 ô: chai, nắp, nhãn / túi, hộp, nhãn
  > dán thùng, thùng, vật tư khác 1–3.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB, 9. Phiếu BDM VTBB TP; sổ Quản lý nhãn mác › Bang chi tiet dinh muc (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.9 Một bảng định mức thành phẩm gồm những gì?**
  > *Team DX đang hiểu: Đầu phiếu có mã định mức, phiên bản, mã đơn đầu tiên dùng định mức này, mã hàng hóa, thương hiệu, thể tích
  > trên nhãn, quy cách thùng, dòng V + màu của ruột, mã định mức vật tư bao bì, mã ruột, mã định mức bán thành phẩm; thêm một bộ
  > mã riêng cho thuế. Dòng chi tiết: loại thành phần, bên cung ứng (công ty hay nơi gia công), mã vật tư, đơn vị tính, số lượng
  > trên 1 thành phẩm.*
  >
  > *Nguồn: tệp 4. BDM thành phẩm › BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.10 Bảng đồng bộ mã DEGO – mã nơi gia công gồm những gì?**
  > *Team DX đang hiểu: Mỗi dòng là một cặp: mã và tên của DEGO (lấy từ Misa), mã và tên phía nơi gia công (họ cung cấp), tên nơi
  > gia công, phân loại (vật tư bao bì hay nguyên liệu / bán thành phẩm).*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX › Data đồng bộ NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **2.11 Một mã của DEGO có khi nào ứng với hai mã của cùng một nơi gia công không, và ngược lại?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **2.12 Đơn vị tính của DEGO và của nơi gia công có khi nào khác nhau không (ví dụ cái và kg)?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **2.13 Cùng một mã hàng hóa có khi nào làm ở hai nơi gia công không? Khi đó định mức có khác nhau không?**
  > *Chưa rõ. Team DX mới thấy định mức thành phẩm có ghi bên chuẩn bị từng dòng theo nơi gia công, nên có thể có.*

  Anh chị trả lời: ………………………………

- **2.14 Định mức bán thành phẩm ghi đủ mọi thành phần (dung môi, phụ gia, chất mang) hay chỉ hoạt chất chính?**
  > *Chưa rõ. Biểu mẫu 3. BDM BTP chỉ thấy mỗi hoạt chất một dòng.*

  Anh chị trả lời: ………………………………

- **2.15 Thông tin nào đang chọn từ danh sách có sẵn, thông tin nào gõ tay? Khi cần thêm giá trị mới vào danh sách thì ai thêm?**
  > *Chưa rõ. Team DX mới thấy dòng đầu mỗi sheet ghi cột nào Click chọn, cột nào Nhập tay, và danh sách chọn nằm ở sheet Admin
  > của tệp DRIVE ĐẦU VÀO SX.*

  Anh chị trả lời: ………………………………

- **2.16 Nhờ cho một dòng ví dụ của mỗi loại: một mã hàng hóa, một chai, một nhãn, một thùng, một bán thành phẩm, một nguyên liệu
  (số liệu giả cũng được).**
  > *Chưa rõ. Team DX chưa có dòng ví dụ nào được phép dùng.*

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

- **3.2 Tệp DRIVE ĐẦU VÀO SX dùng cho việc gì trong công việc hằng ngày?**
  > *Team DX đang hiểu: Là nơi nhập mã mới sau khi đã khai báo xong, và là danh mục chung để các sổ khác lấy về; cũng là nơi tra
  > để kiểm trùng trước khi khai mã mới.*
  >
  > *Nguồn: khảo sát tháng 10; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.3 Các sheet tên Data ... trong tệp đó là nơi nhập trực tiếp, hay lấy từ tệp khác về?**
  > *Team DX đang hiểu: Cả hai. Dòng đầu mỗi sheet ghi nguồn của từng cột: Lấy từ Misa, Lấy từ thu mua, Nhập tay, Click chọn, Công
  > thức.*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.4 Mỗi loại dữ liệu do bộ phận nào giữ bản gốc?**
  > *Team DX đang hiểu: Mã hàng hóa — Thiết kế (sổ nhãn mác, các sổ khác chỉ lấy về để tra); vật tư bao bì — Điều phối VTBB;
  > nguyên liệu, bán thành phẩm — Thu mua và Điều phối NL/BTP; tên pháp lý — Pháp lý; nơi gia công và bảng đồng bộ mã — QLDL.*
  >
  > *Nguồn: sổ Quản lý nhãn mác; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.5 Các bảng định mức đang được quản ở đâu, do ai?**
  > *Team DX đang hiểu: Định mức bán thành phẩm ở sổ của Điều phối NL/BTP; định mức vật tư bao bì ở sổ của Điều phối VTBB; định
  > mức thành phẩm ở Drive công việc của QLDL, lập trên cơ sở hai bảng kia.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.6 Giá và giá vốn đang được quản ở tệp nào?**
  > *Team DX đang hiểu: Ở bộ Drive QL Giá vốn: tệp 1. ĐẦU VÀO GIÁ VỐN (giá nhập kho, bảng giá nơi gia công, phí phối, phí đóng
  > gói, định mức thành phẩm) và tệp 2. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) (mẫu duyệt giá). Khảo sát ghi chuyên viên Giá vốn dùng sổ
  > Quản lý giá vốn 2026 để tính giá vốn thành phẩm và lưu giá của mọi nơi gia công.*
  >
  > *Nguồn: khảo sát tháng 10; bộ Drive QL Giá vốn (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.7 Sheet Data đồng bộ NCC GC dùng vào lúc nào?**
  > *Team DX đang hiểu: Dùng khi đối chiếu tồn kho và công nợ với nơi gia công, vì số liệu họ gửi mang mã của họ, phải đổi sang mã
  > DEGO mới so được. QLDL nhập và giữ; hiện mới có một nơi gia công.*
  >
  > *Nguồn: tệp DRIVE ĐẦU VÀO SX › Data đồng bộ NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.8 Khi cần tra đầy đủ về một sản phẩm, anh chị phải mở những tệp nào?**
  > *Team DX đang hiểu: Ít nhất năm tệp: sổ Quản lý nhãn mác, XUẤT NHẬP TỒN - VTBB, XUẤT NHẬP TỒN NL, BTP, Drive của QLDL, Drive
  > giá vốn.*
  >
  > *Nguồn: team DX suy ra từ các biểu mẫu, chưa ai xác nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **3.9 Danh mục mã được chép ở nhiều tệp (các sheet DATA 1, Data 1 (mới), DATA MỚI, Quản lý nhãn mác trong tệp của Pháp lý, Điều
  phối, Giá vốn, hai tệp xuất nhập tồn). Các bản chép này tự cập nhật theo bản gốc hay phải chép tay?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **3.10 Trong các tệp đã gửi, sheet nào để nhập liệu, sheet nào để tra, sheet nào để in?**
  > *Chưa rõ. Team DX mới phân loại được một phần; nhờ anh chị đánh dấu trên mục lục của từng tệp.*

  Anh chị trả lời: ………………………………

## 4. Quy trình liên quan

- **4.1 Có những quy trình nào liên quan tới sản phẩm?**
  > *Team DX đang hiểu: Chín quy trình: (1) khai báo mã mới; (2) đưa công thức mới và test mẫu; (3) lập định mức bán thành phẩm;
  > (4) lập định mức vật tư bao bì; (5) lập định mức thành phẩm; (6) lập định mức thuế; (7) khảo sát công nghệ; (8) cọc nhãn; (9)
  > mẫu cho tặng.*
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

- **4.3 Đưa công thức mới và test mẫu diễn ra thế nào?**
  > *Team DX đang hiểu: Điều phối NL/BTP ghi yêu cầu công thức mới → Lab phối mẫu → QLSX duyệt công thức → gửi mẫu hoặc nguyên
  > liệu cho nơi gia công phối thử → Lab test ngoại dạng (1–2 ngày) và hàm lượng (đến 14 ngày) → mẫu đạt thì chốt công thức với
  > nơi gia công → cập nhật danh sách dòng công thức, khai mã bán thành phẩm, lập định mức.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 2. Theo dõi công thức mới, 2.1 Theo dõi test mẫu (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.4 Lập định mức bán thành phẩm diễn ra thế nào?**
  > *Team DX đang hiểu: Điều phối NL/BTP lấy công thức kỹ thuật từ Drive của Lab → tra định mức cũ theo tên pháp lý + dòng V +
  > màu, có rồi thì dùng lại → lập định mức, mỗi hoạt chất một dòng → sheet tự kiểm sai số trong khung cho phép → QLSX ký duyệt →
  > gửi QLDL để lập định mức thành phẩm. Mua thành phẩm trọn gói thì bỏ qua bước này.*
  >
  > *Nguồn: khảo sát tháng 10; tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.5 Lập định mức vật tư bao bì diễn ra thế nào?**
  > *Team DX đang hiểu: Thiết kế gắn mã bao bì vào mockup khi khai mã hàng hóa → Điều phối VTBB khai mã vật tư mới nếu chưa có →
  > xác định bên chuẩn bị từng vật tư (công ty mang sang hay nơi gia công tự lo) → tra định mức cũ, khác quy cách hoặc đổi chất
  > liệu thì lập mới → QLSX duyệt, in phiếu trình ký → gửi mã định mức cho QLDL.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB, 9. Phiếu BDM VTBB TP; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.6 Lập định mức thành phẩm diễn ra thế nào?**
  > *Team DX đang hiểu: QLDL nhận yêu cầu khi có đơn mới → nhận mã định mức bán thành phẩm và mã định mức vật tư bao bì → tra định
  > mức thành phẩm cũ theo tên pháp lý + quy cách → chưa có thì lập: thêm dòng ruột và dòng phí gia công, mỗi dòng ghi bên cung
  > ứng → lập cả bộ nội bộ và bộ thuế → QLSX duyệt → gửi bản gốc cho Kế toán.*
  >
  > *Nguồn: khảo sát tháng 10; tệp 4. BDM thành phẩm › BDM TP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.7 Lập định mức thuế diễn ra thế nào?**
  > *Team DX đang hiểu: Đối chiếu tên pháp lý + công ty cấu thành với danh sách định mức thuế đã có → Pháp lý xác nhận đơn vị cấu
  > thành và công ty nhận hóa đơn → lập định mức theo mã và tên trên hóa đơn của công ty đó → QLSX và kế toán trưởng ký → QLDL gửi
  > bản gốc cho Kế toán của đúng công ty. Làm trước khi đưa vào sản xuất. Nếu nơi gia công tự cấu thành thì DEGO không làm.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.8 Khảo sát công nghệ diễn ra thế nào?**
  > *Team DX đang hiểu: Kinh doanh gửi yêu cầu khảo sát (vật tư nào, ruột nào, nơi gia công nào) → Điều phối VTBB kiểm hiện trạng
  > vật tư và ruột → gửi mẫu cho nơi gia công (11 bộ với một nơi, 4–5 bộ với các nơi khác) → họ chạy thử, trả kết quả trong 10–14
  > ngày → QLSX đánh giá, duyệt → phản hồi Kinh doanh. Bắt buộc với chai, nhãn, túi, thùng, nhãn dán thùng, can, xô.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › KHẢO SÁT CÔNG NGHỆ VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.9 Cọc nhãn diễn ra thế nào?**
  > *Team DX đang hiểu: Nơi gia công duyệt nhãn và báo số tiền cọc → Kinh doanh chốt sản phẩm, sản lượng dự kiến → QLDL làm hợp
  > đồng hoặc phụ lục cọc và chuyển cọc → Điều phối VTBB theo dõi sản lượng, điều kiện hoàn cọc và tồn nhãn → đủ điều kiện thì
  > QLDL thanh lý, hoàn cọc. Sổ theo dõi theo mã hàng hóa + mã nhãn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › CỌC NHÃN VTBB (biểu mẫu); khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.10 Mẫu cho tặng được xử lý thế nào?**
  > *Team DX đang hiểu: Điều phối VTBB tiếp nhận, ghi thông số (mã và tên phía nhà cung cấp đặt, chất liệu, hình dạng, màu, số
  > lượng) → QLSX giao việc cần làm với mẫu (test, chụp, lưu, gửi) → ghi kết quả và đánh giá lợi ích. Mẫu không dùng cho sản xuất,
  > không tính chi phí, không quản tồn.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › MẪU CHO TẶNG VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.11 Một sản phẩm mới thường bắt đầu từ đâu?**
  > *Team DX đang hiểu: Từ yêu cầu của Kinh doanh hoặc của QLSX.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 2. Theo dõi công thức mới (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.12 Khi có sản phẩm mới, các mã được khai theo thứ tự nào (nguyên liệu, bán thành phẩm, vật tư bao bì, hàng hóa)?**
  > *Chưa rõ. Biểu mẫu chỉ ghi mỗi loại mã do một bộ phận khai, chưa ghi thứ tự.*

  Anh chị trả lời: ………………………………

- **4.13 Khi sản phẩm đang bán đổi chai, đổi nhãn hoặc đổi nơi gia công, anh chị xử lý thế nào?**
  > *Team DX đang hiểu: Vật tư đổi chất liệu, kích thước, màu, hình dạng thì khai mã vật tư mới; định mức vật tư bao bì lên phiên
  > bản mới, có ghi lý do thay đổi. Đổi nơi gia công thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **4.14 Kế toán tạo mã trên Misa thường mất bao lâu?**
  > *Chưa rõ. Khảo sát ghi chưa có quy định về thời gian.*

  Anh chị trả lời: ………………………………

- **4.15 Từ lúc có yêu cầu đến lúc đủ mã và định mức để đặt gia công thường mất bao lâu?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **4.16 Số bộ mẫu gửi khảo sát công nghệ do ai quyết định? Kết quả khảo sát dùng được trong bao lâu?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **4.17 Mẫu cho tặng nếu đạt và được dùng thật thì chuyển thành mã chính thức thế nào?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 5. Báo cáo liên quan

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

- **5.1 Cách hiểu ở bảng trên có đúng không? Dòng nào hiểu sai xin sửa giúp.**
  > *Team DX đang hiểu: Như tám dòng của bảng; cột Nằm ở là nguồn.*
  >
  > *Nguồn: các biểu mẫu đã nhận.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.2 Còn báo cáo hoặc bảng tra nào về sản phẩm chưa có trong bảng?**
  > *Chưa rõ. Nhờ anh chị bổ sung.*

  Anh chị trả lời: ………………………………

- **5.3 Báo cáo nào anh chị dùng thường xuyên nhất?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.4 Báo cáo nào quan trọng nhất, thiếu là không làm việc được?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.5 Mỗi báo cáo quan trọng dùng để quyết định việc gì (đặt hàng, duyệt định mức, báo giá, trả lời Kinh doanh)?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.6 Báo cáo nào phải gửi cho phòng khác hoặc Ban giám đốc? Gửi định kỳ thế nào?**
  > *Team DX đang hiểu: Mới biết hai luồng: kết quả khảo sát giá gửi Kinh doanh qua Drive Dự trù kinh doanh; giá vốn thực tế gửi
  > Kế toán khi hàng về kho. Các báo cáo khác thì chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **5.7 Báo cáo nào đang phải làm tay và tốn nhiều thời gian?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **5.8 Có báo cáo nào anh chị muốn có mà hiện chưa làm được?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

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
  > *Team DX đang hiểu: Nguyên liệu, bán thành phẩm lấy giá nhập kho theo từng lô. Vật tư bao bì lấy giá nhập kho, đã gồm VAT và
  > vận chuyển, trích theo mã đơn mua trên Misa. Phí gia công lấy từ bảng giá nơi gia công theo hợp đồng; phí phối theo tên pháp
  > lý + dòng V + màu; phí đóng gói theo khoảng thể tích.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho NLBTP, Giá Nhập kho VTBB, Bảng giá NCC GC, Phí phối, Phí đóng gói (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.4 Còn khoản nào khác ảnh hưởng tới giá vốn (chiết khấu, phạt, hao hụt, lưu kho)?**
  > *Team DX đang hiểu: Chiết khấu và phạt từ nơi gia công tính theo lệnh sản xuất (số lượng × đơn giá công nợ × tỷ lệ). Phí lưu
  > kho và tỷ lệ hao hụt ghi theo từng nơi gia công. Hao hụt và phí lưu kho có cộng vào giá vốn không thì chưa rõ.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › sheet chi phí khác từ nơi gia công, Data NCC GC, chính sách nơi gia công (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.5 Giá vốn sản xuất và giá vốn kinh doanh khác nhau thế nào?**
  > *Chưa rõ. Biểu mẫu có hai cột giá cho từng thành phần và tính biên Kinh doanh − Sản xuất, nhưng chưa ghi vì sao hai giá khác
  > nhau.*

  Anh chị trả lời: ………………………………

- **6.6 Có phân biệt giá dự kiến và giá thực tế không?**
  > *Team DX đang hiểu: Có. Giá vốn tính ở ba lúc: khi khảo sát hoặc khi giá thay đổi (gửi Kinh doanh); khi có đơn (giá đổi thì
  > báo lại Kinh doanh); khi hàng sản xuất xong về kho (giá thực tế, gửi Kế toán trong ngày).*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.7 Giá vốn tính trước hay sau VAT?**
  > *Chưa rõ. Giá nhập vật tư bao bì ghi đã gồm VAT, còn mẫu duyệt giá thành phẩm cộng VAT ở cuối.*

  Anh chị trả lời: ………………………………

- **6.8 Giá đã chốt có được điều chỉnh không? Điều chỉnh thế nào?**
  > *Team DX đang hiểu: Có. Khi có giá mới thì không xóa dòng cũ: ghi ngày kết thúc cho dòng cũ, chuyển sang Ngưng áp dụng - có
  > giá mới, rồi thêm dòng giá mới.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › hướng dẫn sử dụng (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.9 Thường điều chỉnh trong trường hợp nào?**
  > *Team DX đang hiểu: Nơi gia công báo giá mới; giá nhập nguyên liệu, vật tư bao bì thay đổi; phát sinh chi phí từ nơi gia công
  > (phải có biên bản hoặc thỏa thuận trước).*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › hướng dẫn sử dụng (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.10 Ai tính giá vốn, ai duyệt?**
  > *Team DX đang hiểu: Chuyên viên Giá vốn tính và chịu trách nhiệm về kết quả; QLDL cung cấp số liệu (giá ruột, giá vật tư bao
  > bì, định mức thành phẩm, phí gia công, chi phí phát sinh); QLSX duyệt.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.11 Sau khi điều chỉnh giá, các đơn và hàng tồn đã có trước đó tính theo giá cũ hay giá mới?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **6.12 Giá có phụ thuộc vào kho không: cùng một mã nằm ở hai kho (hai nơi gia công) có giá khác nhau không?**
  > *Chưa rõ. Team DX mới biết phí gia công khác nhau theo nơi gia công; giá vật tư có tính riêng theo kho không thì chưa rõ.*

  Anh chị trả lời: ………………………………

- **6.13 Giá trị hàng tồn hiện tính theo giá nào?**
  > *Team DX đang hiểu: Đang thấy ba cách ở ba nơi: sổ nguyên liệu – bán thành phẩm tính bình quân gia quyền (tổng thành tiền chia
  > tổng số lượng); sổ vật tư bao bì ghi trung bình cộng giá các lần nhập; báo cáo vật tư bao bì dùng giá thấp nhất / cao nhất.
  > Cách nào là chuẩn?*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP; tệp XUẤT NHẬP TỒN - VTBB › mục lục; tệp BC VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.14 Có trường hợp giá trị hàng tồn bị ghi giảm không (hàng lỗi, hết hạn, tồn lâu)? Khi đó ghi nhận thế nào?**
  > *Chưa rõ. Biểu mẫu có kho hàng lỗi riêng tại mỗi nơi gia công, chưa thấy cách ghi giảm giá trị.*

  Anh chị trả lời: ………………………………

- **6.15 Các sheet giá và giá vốn do ai giữ? Ai được xem?**
  > *Team DX đang hiểu: Chuyên viên Giá vốn giữ. Kinh doanh xem kết quả khảo sát trên Drive Dự trù kinh doanh; Kế toán nhận giá
  > vốn thực tế. Ai khác được xem thì chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **6.16 Định mức thành phẩm ghi lượng ruột theo số trên nhãn hay theo lượng đóng thực tế?**
  > *Chưa rõ. Biểu mẫu có bảng thể tích chốt đóng (ví dụ nhãn 450 ml thì chốt đóng 440 ml) nhưng chưa ghi định mức lấy số nào.*

  Anh chị trả lời: ………………………………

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

- **7.4 Ai duyệt mã mới? Ai chịu trách nhiệm khi trùng mã hoặc sai quy tắc?**
  > *Team DX đang hiểu: QLSX duyệt mã do các nhóm của phòng Sản xuất khai; quản lý Thu mua duyệt mã do Thu mua khai. Người khai
  > báo tự chịu trách nhiệm cuối về trùng mã và sai quy tắc. Mã phải có trên Misa rồi mới dùng trên đơn, phiếu kho, định mức.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.5 Khi lên phần mềm, anh chị muốn tạo mã ở phần mềm rồi chuyển sang Misa, hay vẫn tạo ở Misa trước?**
  > *Chưa rõ. Hiện nay Kế toán tạo mã trên Misa trước, rồi phòng Sản xuất lấy về danh mục.*

  Anh chị trả lời: ………………………………

- **7.6 Mã của các bảng định mức đặt thế nào?**
  > *Team DX đang hiểu: Hai số cuối là số phiên bản. Trên sổ đang dùng: định mức vật tư bao bì `VT_` + mã hàng hóa + số (ví dụ
  > `VT_HH4995_01`); định mức thành phẩm `BĐMTP_` + mã hàng hóa + số; định mức bán thành phẩm ghép viết tắt tên pháp lý + mã màu +
  > dòng V + số (ví dụ `ABB_TI_V1_01`). Quy trình thì ghi tiền tố `BDMBTP_`, `BDMVT_`, `BDMTP_`. Anh chị đang dùng cách nào?*
  >
  > *Nguồn: các sheet 3. BDM BTP, BDM VTBB, BDM TP; tệp QUY TRÌNH SẢN XUẤT › 2.1 (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.7 Khi nào một bảng định mức phải lên phiên bản mới? Bản cũ xử lý thế nào?**
  > *Team DX đang hiểu: Định mức bán thành phẩm lên phiên bản khi đổi dạng, đổi hàm lượng nguyên liệu, đổi tỷ trọng, hoặc dùng lô
  > nguyên liệu có hàm lượng thực tế khác. Định mức vật tư bao bì lên phiên bản khi khác quy cách hoặc đổi vật tư, có ghi lý do.
  > Trước khi lập mới phải tra bản cũ, có rồi thì dùng lại. Bản cũ không xóa, không sửa đè; đơn cũ vẫn theo phiên bản lúc sản
  > xuất.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP; tệp XUẤT NHẬP TỒN - VTBB › BDM VTBB; quy trình (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.8 Một thành phẩm có khi nào có hai định mức cùng dùng một lúc không?**
  > *Team DX đang hiểu: Có với bán thành phẩm: hai lô nguyên liệu có hàm lượng thực tế khác nhau (ví dụ 95% và 97,8%) thì mỗi lô
  > một phiên bản định mức, lượng nguyên liệu cần dùng khác nhau.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 3. BDM BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.9 Khi đổi bao bì của sản phẩm đang bán, lúc nào khai mã hàng hóa mới, lúc nào chỉ lên phiên bản định mức?**
  > *Chưa rõ. Biểu mẫu ghi cả hai cách (khai mã hàng hóa mới hoặc lập định mức vật tư bao bì phiên bản mới) nhưng chưa ghi ranh
  > giới. Nhờ anh chị cho một hai ví dụ gần đây.*

  Anh chị trả lời: ………………………………

- **7.10 Mã có đuôi như `HH0223.1` nghĩa là gì?**
  > *Team DX đang hiểu: Với nhãn, đuôi `.1`, `.2` dùng khi một mã hàng hóa có nhiều nhãn (ví dụ `NHD0013.1`). Với mã hàng hóa thì
  > chưa rõ.*
  >
  > *Nguồn: sổ Quản lý nhãn mác › QUY TẮC ĐẶT MÃ (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.11 Ai lập, ai duyệt từng loại định mức?**
  > *Team DX đang hiểu: Định mức bán thành phẩm: Điều phối NL/BTP lập và chịu trách nhiệm, QLSX ký duyệt. Định mức vật tư bao bì:
  > Điều phối VTBB lập. Định mức thành phẩm: QLDL lập. QLSX duyệt cả ba.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.12 Định mức thuế: ai lập, lập khi nào, sản phẩm nào cũng có không?**
  > *Team DX đang hiểu: Điều phối NL/BTP, Điều phối VTBB và QLDL lập; QLSX và kế toán trưởng ký; làm trước khi đưa vào sản xuất;
  > mỗi công ty nội bộ một bộ. Chỉ làm khi công ty nội bộ đứng ra cấu thành hoặc chuẩn bị một phần; nơi gia công tự cấu thành thì
  > không làm.*
  >
  > *Nguồn: tệp QUY TRÌNH SẢN XUẤT › 7. QT BĐM thuế (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.13 Hao hụt ghi trên định mức hay tính riêng?**
  > *Team DX đang hiểu: Tính riêng theo từng nơi gia công, tỷ lệ theo loại hàng (ruột, chai / túi / can, nhãn, thùng), không ghi
  > trên dòng định mức. Đa số đang ghi theo thực tế.*
  >
  > *Nguồn: tệp 1. ĐẦU VÀO GIÁ VỐN › Data NCC GC (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.14 Sai số hàm lượng khi test mẫu tính thế nào, bao nhiêu thì đạt?**
  > *Team DX đang hiểu: So hàm lượng test với hàm lượng trên giấy đăng ký. Khung cho phép theo quy định Nhà nước, từ ±15% với hàm
  > lượng thấp (đến 2,5%) đến ±2,5% với hàm lượng trên 50%. Nội bộ chặt hơn: hàm lượng yêu cầu sản xuất chỉ được lệch tối đa 50%
  > của ngưỡng đó.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › QUY TẮC, 2.1 Theo dõi test mẫu (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.15 Thuốc dạng lỏng thì định mức tính theo lít hay theo kg? Tỷ trọng do ai cung cấp?**
  > *Chưa rõ. Team DX mới biết định mức ghi cho 1.000 kg hoặc 1.000 lít, có dùng tỷ trọng sau phối để đổi; thuốc bảo vệ thực vật
  > tính theo hàm lượng, phân bón tính theo tỷ trọng.*

  Anh chị trả lời: ………………………………

- **7.16 Phân bón và thuốc bảo vệ thực vật có dùng chung một mẫu định mức bán thành phẩm không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **7.17 Thông tin nào về sản phẩm thuộc diện bảo mật?**
  > *Team DX đang hiểu: Bảng quy đổi dòng công thức giữa Kinh doanh và nơi gia công (sheet có ghi rõ là bảo mật), và tên thật của
  > phụ gia mã `NA`. Lượng nguyên liệu trong định mức và giá có bảo mật không thì chưa rõ.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN NL, BTP › 1.1 DS và dòng công thức BTP (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.18 Kinh doanh, Kế toán, Thu mua được xem những gì về sản phẩm?**
  > *Team DX đang hiểu: Kinh doanh xem kết quả khảo sát giá, dòng công thức phía Kinh doanh, dữ liệu vật tư bao bì. Kế toán nhận
  > mã mới đã duyệt, giá vốn thực tế, bộ định mức thuế. Thu mua thì chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10; tệp QUY TRÌNH SẢN XUẤT › 9. QT QL VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.19 Ai được sửa thông tin của một mã sau khi mã đã được tạo?**
  > *Chưa rõ. Team DX mới biết Trưởng phòng là chủ mọi Drive và cấp quyền cho từng người.*

  Anh chị trả lời: ………………………………

- **7.20 Các chữ ký trên phiếu định mức: khi lên phần mềm anh chị muốn duyệt trên phần mềm, hay vẫn in ra ký?**
  > *Chưa rõ. Hiện phiếu có các ô ký: kế toán trưởng, duyệt bao bì, duyệt pháp lý, duyệt giá.*

  Anh chị trả lời: ………………………………

- **7.21 Nơi gia công đang nhận định mức bằng cách nào?**
  > *Chưa rõ. Team DX mới biết đơn đặt hàng và mockup gửi nơi gia công qua Zalo.*

  Anh chị trả lời: ………………………………

- **7.22 Bảng đồng bộ mã với nơi gia công do ai cập nhật, cập nhật khi nào?**
  > *Team DX đang hiểu: QLDL nhập và giữ. Với nơi gia công mới, phải thống nhất cách đồng bộ mã trước đơn hàng đầu tiên. Khảo sát
  > ghi mã bao bì hai bên chưa đồng bộ nên đang làm tiếp việc này, kèm hình ảnh, video, thông số cho từng bao bì.*
  >
  > *Nguồn: khảo sát tháng 10; tệp CHECKLIST NCC GC MỚI (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.23 Cọc nhãn đang áp dụng với những nơi gia công nào? Tiền cọc tính theo từng mã nhãn hay theo hợp đồng?**
  > *Team DX đang hiểu: Sổ ghi ba nơi gia công có chính sách cọc nhãn, quy trình ghi thêm một nơi nữa; nhờ anh chị cho danh sách
  > đang áp dụng. Sổ cọc theo dõi theo mã hàng hóa + mã nhãn; hợp đồng hoặc phụ lục cọc do QLDL làm.*
  >
  > *Nguồn: tệp XUẤT NHẬP TỒN - VTBB › CỌC NHÃN VTBB (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **7.24 Nhóm mã `BTPM` có kế hoạch thay đổi trong năm 2027 không?**
  > *Chưa rõ. Sổ có ghi dự kiến bỏ năm 2027.*

  Anh chị trả lời: ………………………………

- **7.25 Phí phạt, Chiết khấu, BTPNL trong sổ khai báo có phải loại mã dùng thường xuyên không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **7.26 Phòng Thu mua đã nhập định mức bao bì trên ERP. Phòng Sản xuất dùng chung bản đó được không, hay cần duyệt lại?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 8. Khó khăn khi làm bằng sheet

- **8.1 Khi quản lý mã hàng và định mức trên sheet, việc nào tốn thời gian nhất?**
  > *Team DX đang hiểu: Nhập tay lặp lại số liệu đơn hàng, tồn kho, giá, công nợ qua nhiều tệp, vì đầu ra của bộ phận này là đầu
  > vào của bộ phận khác.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.2 Có hay gặp trường hợp cùng một thông tin nhưng hai nơi ghi khác nhau không?**
  > *Team DX đang hiểu: Có. Hay lệch nhất giữa nơi gia công và Sản xuất (không dùng chung một bộ dữ liệu), và giữa Sản xuất với Kế
  > toán. Mã bao bì của công ty và của nơi gia công chưa đồng bộ nên dễ lấy nhầm bao bì khi đóng hàng.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.3 Có hay khai trùng mã, hoặc không tìm ra mã đã có không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.4 Khi một người sửa sheet, người khác có biết ai sửa, sửa lúc nào không?**
  > *Team DX đang hiểu: Quy định là mỗi bộ phận tự ghi lịch sử sửa đổi vào sheet mình quản. Vì bên này sửa có thể làm hỏng dữ liệu
  > bên kia mà họ không biết, nên mỗi bộ phận phải nhập tay lại ở tệp của mình.*
  >
  > *Nguồn: khảo sát tháng 10; tệp QUY TRÌNH SẢN XUẤT › 2. QT khai báo SX (biểu mẫu).*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.5 Sheet có hay bị chậm, lỗi công thức hoặc mất dữ liệu không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.6 Việc cho ai xem, ai sửa trên sheet hiện có đủ dùng không?**
  > *Chưa rõ. Team DX mới biết Trưởng phòng là chủ mọi Drive và cấp quyền cho từng người.*

  Anh chị trả lời: ………………………………

- **8.7 Thông tin nào hay phải hỏi lại phòng khác vì trên sheet không có hoặc chưa tin được?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **8.8 Người mới vào mất bao lâu để dùng được bộ sheet này?**
  > *Chưa rõ. Khảo sát có ghi vướng mắc lớn nhất của phòng là thiếu người làm thay.*

  Anh chị trả lời: ………………………………

- **8.9 Nếu được đổi một điều trong cách làm hiện tại, anh chị muốn đổi điều gì trước?**
  > *Team DX đang hiểu: Đồng bộ dữ liệu giữa các bộ phận bằng phần mềm thay cho Drive.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.10 Anh chị đã có ý tưởng giải quyết nào chưa, kể cả ý chưa làm được?**
  > *Team DX đang hiểu: Đang đồng bộ mã với nơi gia công, gắn hình ảnh, video, thông số kỹ thuật cho từng bao bì để khỏi lấy nhầm.
  > Ý tưởng khác thì chưa rõ.*
  >
  > *Nguồn: khảo sát tháng 10.*

  Anh chị xác nhận (đúng / chưa đúng) và viết rõ thêm: ………………………………

- **8.11 Điều gì ở cách làm bằng sheet anh chị muốn giữ lại khi lên phần mềm?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

## 9. Chuẩn bị khi lên phần mềm

- **9.1 Khi lên phần mềm, dữ liệu thật anh chị muốn tự nhập, hay cấp tệp để team DX nạp?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.2 Phần dữ liệu nào không được đưa ra ngoài phòng?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.3 Nên bắt đầu với nhóm sản phẩm nào trước (một thương hiệu, một nơi gia công)?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.4 Sheet Bang chi tiet dinh muc của sổ nhãn mác hiện còn được cập nhật không?**
  > *Chưa rõ. Nhờ anh chị trả lời.*

  Anh chị trả lời: ………………………………

- **9.5 Nhờ gửi mẫu in phiếu định mức đang dùng (bản trống).**
  > *Chưa rõ. Team DX mới có mẫu 9. Phiếu BDM VTBB TP; nhờ gửi thêm mẫu phiếu định mức bán thành phẩm và thành phẩm nếu có.*

  Anh chị trả lời: ………………………………
