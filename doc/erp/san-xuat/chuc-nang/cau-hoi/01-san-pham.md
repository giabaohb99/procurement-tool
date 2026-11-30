# CÂU HỎI PHẦN SẢN PHẨM

| | |
|---|---|
| Bản | 0.6 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Mục đích: hiểu cách phòng Sản xuất đang quản lý sản phẩm để làm phần mềm cho đúng. **Không cần gửi số liệu thật**, chỉ cần mô tả
cách làm. Trả lời ngắn cũng được; câu nào chưa tiện trả lời có thể để trống, sẽ trao đổi ở vòng sau.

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

Team DX đang hiểu một mã hàng hóa (thành phẩm) được cấu thành như bảng dưới.

| # | Thành phần | Loại mã thấy trong biểu mẫu | Team DX đang hiểu |
|---|---|---|---|
| a | Bán thành phẩm (ruột) | `BTPR`, `BTPM`, `BTPNK` | Phần thuốc hoặc phân bên trong, phối từ nguyên liệu hoặc mua sẵn |
| b | Nguyên liệu | `NLT`, `NLNK`, `NA` | Đầu vào để phối bán thành phẩm |
| c | Vật tư bao bì | chai, nắp, nhãn / túi, thùng, nhãn dán thùng, hộp, vật tư khác | Phần bao gói của một thành phẩm |
| d | Phí gia công | `PPT`, `PĐG` | Phí phối trộn, phí sang chai đóng gói do nơi gia công thu |
| đ | Thông tin pháp lý | tên pháp lý, đăng ký | Điều kiện để được sản xuất và bán |
| e | Nơi gia công | nhà cung cấp gia công | Nơi phối và đóng gói |

- **1.1** Bảng trên đã đúng và đủ chưa? Một mã hàng hóa còn được cấu thành từ thành phần nào khác?
- **1.2** Mỗi thành phần trong bảng đang ghi ở tệp và sheet nào? (ghi thêm một cột vào bảng là được)
- **1.3** Các thành phần nối với mã hàng hóa bằng gì: qua bảng định mức, hay ghi thẳng trên dòng của mã hàng hóa?
- **1.4** Vật tư bao bì hiện chia thành mấy phân loại? Team DX đang thấy: chai, nắp, nhãn / túi, thùng, nhãn dán thùng, hộp, xô, can,
  lon, cốc đong, seal.
- **1.5** Mỗi phân loại vật tư bao bì đang ghi những cột thông tin gì?
- **1.6** Nhờ cho một dòng ví dụ của chai, một dòng của nhãn, một dòng của thùng (số liệu giả cũng được).
- **1.7** Nguyên liệu và bán thành phẩm hiện chia thành mấy phân loại?
- **1.8** Mỗi phân loại nguyên liệu, bán thành phẩm đang ghi những cột thông tin gì? Nhờ cho một dòng ví dụ.
- **1.9** Một dòng mã hàng hóa đang ghi những cột thông tin gì? Nhờ cho một dòng ví dụ.
- **1.10** Trong các thông tin trên, phần nào phòng Sản xuất tự nhập, phần nào lấy từ phòng khác (Thu mua, Pháp lý, Thiết kế, Kế
  toán, Lab)?
- **1.11** Phần nào thuộc diện bảo mật, không chia sẻ rộng?

## 2. Thông tin đang ghi ở đâu

Các tệp đã nhận là biểu mẫu, chưa có số liệu thật — như vậy là đủ. Các câu dưới đây chỉ để hiểu mỗi sheet dùng làm gì.

- **2.1** Tệp *DRIVE ĐẦU VÀO SX* dùng cho việc gì trong công việc hằng ngày?
- **2.2** Ai mở tệp này thường xuyên nhất?
- **2.3** Các sheet tên *Data ...* (thu mua, pháp lý, NLBTP, TP, VTBB, NCC GC, HH) là nơi nhập trực tiếp, hay lấy từ tệp khác về?
- **2.4** Nếu lấy từ tệp khác, mỗi loại do bộ phận nào giữ bản gốc? (chỉ cần tên bộ phận)
- **2.5** Sheet *Nháp chung* và *Admin* dùng làm gì?
- **2.6** Sheet *Data đồng bộ NCC GC* dùng vào lúc nào?
- **2.7** Định mức được quản ở tệp nào?
- **2.8** Khi cần tra đầy đủ về một sản phẩm, anh chị thường phải mở những tệp nào?
- **2.9** Trong các tệp đã gửi, sheet nào để nhập liệu, sheet nào để tra, sheet nào để in? (đánh dấu trên mục lục là được)

## 3. Giá và giá vốn của sản phẩm

Team DX đang hiểu giá vốn của một thành phẩm được tính theo định mức, gồm: bán thành phẩm (hoặc nguyên liệu) + vật tư bao bì + phí
phối trộn + phí sang chai đóng gói + phụ gia + chi phí khác.

- **3.1** Cách hiểu trên đã đúng chưa?
- **3.2** Còn khoản nào ảnh hưởng tới giá vốn chưa kể ở trên (vận chuyển, hao hụt, lưu kho, chiết khấu, phạt)?
- **3.3** Giá của từng khoản lấy từ đâu: giá nhập kho, giá nhà cung cấp báo, hay giá đã chốt?
- **3.4** Biểu mẫu có *giá vốn sản xuất* và *giá vốn kinh doanh*. Hai giá này khác nhau thế nào?
- **3.5** Có phân biệt giá dự kiến (lúc lập đơn) và giá thực tế (sau khi nhập kho) không?
- **3.6** Giá vốn tính trước hay sau VAT?
- **3.7** Giá vốn đã chốt có được điều chỉnh không?
- **3.8** Nếu được, thường điều chỉnh trong trường hợp nào (giá nguyên liệu đổi, đổi nơi gia công, phát sinh chi phí)?
- **3.9** Ai được điều chỉnh, ai duyệt?
- **3.10** Sau khi điều chỉnh, các đơn và hàng tồn đã có trước đó tính theo giá cũ hay giá mới?
- **3.11** Giá vốn có phụ thuộc vào kho không: cùng một mã nằm ở hai kho (hai nơi gia công) có giá khác nhau không?
- **3.12** Giá trị hàng tồn hiện tính theo giá nào: giá nhập từng lô, giá bình quân, hay giá vốn đã duyệt?
- **3.13** Có trường hợp giá trị hàng tồn bị ghi giảm không (hàng lỗi, hết hạn, tồn lâu)? Khi đó ghi nhận thế nào?
- **3.14** Các sheet giá và giá vốn do bộ phận nào giữ? Ai được xem?

## 4. Các bước khi có sản phẩm mới

- **4.1** Một sản phẩm mới thường bắt đầu từ đâu: Kinh doanh đề xuất, Lab, hay phòng Sản xuất?
- **4.2** Việc đầu tiên phòng Sản xuất làm khi nhận yêu cầu là gì?
- **4.3** Các mã mới được khai theo thứ tự nào (nguyên liệu, bán thành phẩm, vật tư bao bì, hàng hóa)?
- **4.4** Trước khi khai mã mới, anh chị kiểm tra trùng bằng cách nào?
- **4.5** Ai duyệt mã mới?
- **4.6** Ai tạo mã trên Misa, thường mất bao lâu?
- **4.7** Sau khi có mã, các bảng định mức được lập theo thứ tự nào?
- **4.8** Công thức mới và test mẫu diễn ra trước hay sau khi khai mã?
- **4.9** Bước nào trao đổi qua Zalo hoặc email, bước nào ghi trên sheet?
- **4.10** Khi sản phẩm đang bán đổi chai, đổi nhãn hoặc đổi nơi gia công, anh chị xử lý thế nào?
- **4.11** Từ lúc có yêu cầu đến lúc đủ mã và định mức để đặt gia công thường mất bao lâu?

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
- **5.2** Còn báo cáo hoặc bảng tra nào về sản phẩm chưa có trong bảng?
- **5.3** Báo cáo nào anh chị dùng thường xuyên nhất?
- **5.4** Báo cáo nào quan trọng nhất, thiếu là không làm việc được?
- **5.5** Mỗi báo cáo quan trọng dùng để quyết định việc gì (đặt hàng, duyệt định mức, báo giá, trả lời Kinh doanh)?
- **5.6** Báo cáo nào phải gửi cho phòng khác hoặc Ban giám đốc? Gửi định kỳ thế nào?
- **5.7** Báo cáo nào đang phải làm tay và tốn nhiều thời gian?
- **5.8** Có báo cáo nào anh chị muốn có mà hiện chưa làm được?

## 6. Khó khăn khi làm bằng sheet

- **6.1** Khi quản lý mã hàng và định mức trên sheet, việc nào tốn thời gian nhất?
- **6.2** Có hay gặp trường hợp cùng một thông tin nhưng hai tệp ghi khác nhau không? Thường là thông tin nào?
- **6.3** Có hay khai trùng mã, hoặc không tìm ra mã đã có không?
- **6.4** Khi một người sửa sheet, người khác có biết ai sửa, sửa lúc nào không?
- **6.5** Sheet có hay bị chậm, lỗi công thức hoặc mất dữ liệu không?
- **6.6** Việc cho ai xem, ai sửa trên sheet hiện có đủ dùng không?
- **6.7** Thông tin nào hay phải hỏi lại phòng khác vì trên sheet không có hoặc chưa tin được?
- **6.8** Người mới vào mất bao lâu để dùng được bộ sheet này?
- **6.9** Nếu được đổi một điều trong cách làm hiện tại, anh chị muốn đổi điều gì trước?
- **6.10** Anh chị đã có ý tưởng giải quyết nào chưa, kể cả ý chưa làm được?
- **6.11** Điều gì ở cách làm bằng sheet anh chị muốn giữ lại khi lên phần mềm?

## 7. Mã hàng và việc đổi bao bì

- **7.1** Hiện nay mã hàng được tạo trên Misa trước rồi mới đưa về sổ, đúng không?
- **7.2** Khi lên phần mềm, anh chị muốn tạo mã ở phần mềm rồi chuyển sang Misa, hay vẫn tạo ở Misa trước?
- **7.3** Khi đổi màu chai hoặc đổi thùng, thường khai mã hàng hóa mới hay giữ mã cũ?
- **7.4** Khi đổi nhà in nhãn thì sao?
- **7.5** Nhờ cho một hai ví dụ gần đây về việc đổi bao bì của sản phẩm đang bán.
- **7.6** Mã có đuôi như `HH0223.1` nghĩa là gì?

## 8. Định mức

- **8.1** Cùng một mã hàng hóa có khi nào làm ở hai nơi gia công không?
- **8.2** Nếu có, định mức ở hai nơi có khác nhau không?
- **8.3** Một thành phẩm có khi nào có hai định mức cùng dùng một lúc không? Trong trường hợp nào?
- **8.4** Khi sửa định mức, bản cũ được giữ lại hay ghi đè?
- **8.5** Định mức thuế khác định mức nội bộ ở điểm nào? (mô tả chung, không cần số liệu)
- **8.6** Định mức thuế do ai lập, vào lúc nào?
- **8.7** Hao hụt đang ghi ngay trên định mức hay tính riêng theo từng nơi gia công?
- **8.8** Định mức bán thành phẩm trên sổ ghi đủ mọi thành phần hay chỉ hoạt chất chính?
- **8.9** Phân bón và thuốc bảo vệ thực vật có dùng chung một mẫu định mức không?
- **8.10** Phòng Thu mua đã nhập định mức bao bì trên ERP. Phòng Sản xuất dùng chung bản đó được không, hay cần duyệt lại?

## 9. Mã của nhà cung cấp

- **9.1** Anh chị cần tra mã của nhà cung cấp vào lúc nào: nhận hàng, đối chiếu tồn, hay gửi đơn?
- **9.2** Nơi gia công nào dùng mã riêng của họ, nơi nào dùng luôn mã của DEGO?
- **9.3** Một mã của DEGO có khi nào ứng với hai mã của cùng một nhà cung cấp không?
- **9.4** Đơn vị tính của hai bên có khi nào khác nhau không (ví dụ cái và kg)?
- **9.5** Bảng đối chiếu mã này hiện do ai cập nhật, cập nhật khi nào?

## 10. Thông tin mô tả của từng loại hàng

- **10.1** Với chai, anh chị thường cần ghi những thông tin gì (dung tích, màu, chất liệu...)?
- **10.2** Với nắp, nhãn, thùng thì sao?
- **10.3** Với nguyên liệu và bán thành phẩm thì sao?
- **10.4** Thông tin nào đang chọn từ danh sách có sẵn, thông tin nào gõ tay?
- **10.5** Khi cần thêm một giá trị mới vào danh sách (ví dụ một màu mới), ai là người thêm?
- **10.6** Kích thước lọt lòng của thùng do ai cung cấp?

## 11. Ai được xem và sửa

- **11.1** Hiện ai được tạo và sửa mã hàng?
- **11.2** Ai được lập và sửa định mức? Ai duyệt?
- **11.3** Thông tin nào chỉ một số người được xem (công thức, lượng nguyên liệu, giá)?
- **11.4** Kinh doanh hiện được xem những gì về sản phẩm?
- **11.5** Thu mua và Kế toán cần xem những gì?
- **11.6** Các chữ ký trên phiếu định mức: khi lên phần mềm anh chị muốn duyệt trên phần mềm, hay vẫn in ra ký?
- **11.7** Nơi gia công đang nhận định mức bằng cách nào?

## 12. Quy tắc đặt mã

- **12.1** Quy tắc đặt mã bản 31/03/2026 có phải bản đang áp dụng không?
- **12.2** Mã định mức trên quy trình (`BDMBTP_`, `BDMVT_`, `BDMTP_`) và trên sổ (`VT_`, `BĐMTP_`) viết hơi khác nhau. Anh chị đang
  dùng cách nào?
- **12.3** Mã định mức bán thành phẩm hiện do người lập tự đặt. Nếu phần mềm tự sinh thì có tiện hơn không?
- **12.4** Nhóm mã BTPM có kế hoạch thay đổi trong năm 2027 không?
- **12.5** *Phí phạt*, *Chiết khấu*, *BTPNL* trong sổ khai báo có phải loại mã dùng thường xuyên không?

## 13. Cách tính

- **13.1** Nhờ giải thích cách tính giá bán thành phẩm ở sheet *3.1*.
- **13.2** Tỷ lệ chênh lệch khi test mẫu được tính so với số nào?
- **13.3** Chênh lệch bao nhiêu thì coi là đạt?
- **13.4** Thuốc dạng lỏng: định mức tính theo lít hay theo kg?
- **13.5** Tỷ trọng do ai cung cấp?
- **13.6** Định mức thành phẩm ghi lượng ruột theo số trên nhãn hay theo lượng đóng thực tế?

## 14. Khảo sát công nghệ cọc nhãn mẫu tặng

- **14.1** Khảo sát công nghệ: mỗi lần gửi bao nhiêu bộ mẫu, ai quyết định?
- **14.2** Kết quả khảo sát dùng được trong bao lâu?
- **14.3** Cọc nhãn đang áp dụng với những nhà cung cấp nào?
- **14.4** Tiền cọc tính theo từng mã nhãn hay theo hợp đồng?
- **14.5** Mẫu cho tặng nếu đạt và được dùng thật thì chuyển thành mã chính thức thế nào?

## 15. Chuẩn bị dữ liệu khi lên phần mềm

- **15.1** Khi lên phần mềm, dữ liệu thật anh chị muốn tự nhập, hay cấp tệp để team DX nạp?
- **15.2** Phần dữ liệu nào không được đưa ra ngoài phòng?
- **15.3** Nên bắt đầu với nhóm sản phẩm nào trước (một thương hiệu, một nơi gia công)?
- **15.4** Sheet *Bang chi tiet dinh muc* của sổ nhãn mác hiện còn cập nhật không?
- **15.5** Nhờ gửi mẫu in phiếu định mức đang dùng (bản trống).
