# CÂU HỎI PHẦN KHO

| | |
|---|---|
| Bản | 0.6 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận; gửi sau khi phần Sản phẩm có trả lời |
| CR liên quan | — |

Mục đích: hiểu cách phòng Sản xuất đang quản lý kho để làm phần mềm cho đúng. **Không cần gửi số liệu thật**, chỉ cần mô tả cách
làm. Trả lời ngắn cũng được; câu nào chưa tiện trả lời có thể để trống, sẽ trao đổi ở vòng sau.

## Mục lục

**Vòng 1 — Hiểu cách làm hiện tại (gửi trước)**

1. [Ai quản kho và kho nằm ở đâu](#1-ai-quản-kho-và-kho-nằm-ở-đâu)
2. [Nhập kho](#2-nhập-kho)
3. [Xuất kho](#3-xuất-kho)
4. [Chuyển kho](#4-chuyển-kho)
5. [Báo cáo kho đang dùng](#5-báo-cáo-kho-đang-dùng)
6. [Khó khăn khi làm bằng sheet](#6-khó-khăn-khi-làm-bằng-sheet)

**Vòng 2 — Làm rõ cách tính tồn (gửi sau khi có trả lời vòng 1)**

7. [Tồn kho theo dõi theo gì](#7-tồn-kho-theo-dõi-theo-gì)
8. [Sổ nội bộ và sổ thuế](#8-sổ-nội-bộ-và-sổ-thuế)
9. [Tồn có thể sản xuất và xuất âm](#9-tồn-có-thể-sản-xuất-và-xuất-âm)
10. [Giá tồn](#10-giá-tồn)

**Vòng 3 — Chi tiết (gửi khi bắt đầu làm)**

11. [Hao hụt và đối chiếu với nơi gia công](#11-hao-hụt-và-đối-chiếu-với-nơi-gia-công)
12. [Duyệt phiếu chốt kỳ mức tồn](#12-duyệt-phiếu-chốt-kỳ-mức-tồn)
13. [Chuẩn bị dữ liệu khi lên phần mềm](#13-chuẩn-bị-dữ-liệu-khi-lên-phần-mềm)

## 1. Ai quản kho và kho nằm ở đâu

- **1.1** Ai là người quản tồn kho chính của phòng Sản xuất?
- **1.2** DEGO có kho tổng không?
- **1.3** Hàng của DEGO hiện nằm ở những nơi nào (kho DEGO, kho tại nơi gia công, kho thành phẩm của thương hiệu)?
- **1.4** Kho nào do người của DEGO giữ, kho nào do nơi gia công giữ?
- **1.5** Kho thành phẩm do phòng Sản xuất hay bộ phận khác quản?
- **1.6** Khi số liệu lệch, anh chị lấy sổ nào làm chuẩn: sổ của phòng Sản xuất, Misa, hay biên bản của nơi gia công?
- **1.7** `KHO SX_VTBB` trong biểu mẫu là kho gì?

## 2. Nhập kho

- **2.1** Khi hàng về, ai là người nhận?
- **2.2** Căn cứ vào chứng từ nào để ghi nhập?
- **2.3** Ghi vào sổ nào, ghi ngay hay cuối ngày?
- **2.4** Hàng nhà cung cấp giao thẳng tới nơi gia công (không qua kho DEGO) được ghi thế nào?
- **2.5** Hàng về thiếu, thừa hoặc lỗi thì xử lý ra sao?
- **2.6** Thành phẩm nằm tại kho nơi gia công được tính là tồn của DEGO từ lúc nào?
- **2.7** Hàng cho tặng khi nhập kho ghi giá thế nào?
- **2.8** Một phiếu nhập kho hiện ghi những thông tin gì về hàng (mã, số lượng, lô) và về giá (đơn giá, thành tiền)?

## 3. Xuất kho

- **3.1** Xuất vật tư cho sản xuất dựa trên đơn hàng hay dựa trên định mức?
- **3.2** Ai lập phiếu xuất, ai duyệt?
- **3.3** Số lượng xuất được ghi vào lúc nào: khi giao vật tư, hay khi nơi gia công báo có thành phẩm?
- **3.4** Nếu số thành phẩm nhận về khác số nơi gia công báo, vật tư trừ theo số nào?
- **3.5** Vật tư dư sau một đơn thì để lại nơi gia công hay nhận về?
- **3.6** Một đơn thường giao thành phẩm mấy lần?
- **3.7** Mẫu gửi Lab được cộng thêm khi xuất theo cách nào?

## 4. Chuyển kho

- **4.1** Hàng có hay được chuyển giữa kho DEGO và kho nơi gia công không?
- **4.2** Có chuyển giữa các nơi gia công với nhau không?
- **4.3** Có chuyển giữa các thương hiệu không? Khi đó ai quyết định?
- **4.4** Có trường hợp chuyển chỉ trên số liệu (hàng không di chuyển) không? Khi đó có cần phiếu in không?
- **4.5** Xuất bán nội bộ giữa các thương hiệu thì giá do ai quyết?
- **4.6** Khi chuyển kho, giá trị của hàng chuyển đi được tính theo giá nào?

## 5. Báo cáo kho đang dùng

Dưới đây là các báo cáo kho team DX thấy trong biểu mẫu, kèm cách team DX đang hiểu.

| # | Báo cáo | Nằm ở | Team DX hiểu nó dùng để |
|---|---|---|---|
| a | Xuất nhập tồn vật tư bao bì theo tháng, quý, khoảng tùy chọn | Tệp *BC VTBB* | Xem đầu kỳ, nhập, xuất, tồn cuối theo loại hàng, thương hiệu, kho |
| b | Bảng tổng quan (dashboard) và ô kiểm tra dữ liệu | Tệp *BC VTBB* | Xem nhanh giá trị tồn; các ô kiểm tra bằng 0 thì số liệu mới tin được |
| c | Tồn kho Kinh doanh | *XUẤT NHẬP TỒN NL, BTP* › *9*, *9.1* | Kinh doanh xem tồn từng thương hiệu để quyết điều chuyển, mua dự trù |
| d | Báo cáo cho Kinh doanh | Tệp *BC VTBB* | Lịch sử sử dụng theo định mức, tỷ lệ hao hụt theo loại vật tư và theo nơi gia công, giá thấp nhất / cao nhất 5 lần mua |
| đ | Tồn lâu, tuổi tồn, chi phí lưu kho ước tính | Tệp *BC VTBB* | Biết hàng nào nằm lâu và đang tốn bao nhiêu |
| e | Đề xuất đặt hàng theo mức tồn tối thiểu và lượng mua tối thiểu | Tệp *BC VTBB* | Biết mã nào sắp thiếu, cần đặt thêm |
| g | Báo cáo nguyên liệu, bán thành phẩm | *XUẤT NHẬP TỒN NL, BTP* › *Báo cáo*, *Chi tiết báo cáo*, *Báo cáo xử lý* | Tồn theo kỳ, lô sắp hết hạn, tồn vượt mức, thiếu hóa đơn, sổ theo dõi vấn đề |
| h | Đối chiếu tồn với nơi gia công | Hai tệp xuất nhập tồn › *ĐỐI CHIẾU NCC*, *LỊCH SỬ ĐỐI CHIẾU* | So số của DEGO với số nơi gia công báo, tìm chênh lệch |
| i | Biên bản xác nhận tồn kho cuối kỳ | Mẫu in | Hai bên ký xác nhận số tồn |

- **5.1** Cách hiểu ở bảng trên có đúng không? Dòng nào hiểu sai xin sửa giúp.
- **5.2** Còn báo cáo kho nào chưa có trong bảng?
- **5.3** Báo cáo nào anh chị dùng thường xuyên nhất?
- **5.4** Báo cáo nào quan trọng nhất, thiếu là không làm việc được?
- **5.5** Mỗi báo cáo quan trọng dùng để quyết định việc gì (đặt hàng, điều chuyển, đối chiếu công nợ)?
- **5.6** Báo cáo nào phải gửi cho Kinh doanh, Kế toán hoặc Ban giám đốc? Gửi định kỳ thế nào?
- **5.7** Báo cáo nào đang phải làm tay và tốn nhiều thời gian?
- **5.8** Báo cáo nguyên liệu, bán thành phẩm (dòng g) hiện đã dùng thật chưa, hay còn đang xây?
- **5.9** Có báo cáo nào anh chị muốn có mà hiện chưa làm được?

## 6. Khó khăn khi làm bằng sheet

- **6.1** Khi quản lý kho trên sheet, việc nào tốn thời gian nhất?
- **6.2** Số tồn trên sheet có hay lệch với thực tế không? Thường lệch vì đâu?
- **6.3** Có hay phải nhập cùng một số liệu vào nhiều tệp không?
- **6.4** Việc đối chiếu với nơi gia công gặp khó ở chỗ nào?
- **6.5** Sheet có hay bị chậm, lỗi công thức hoặc mất dữ liệu không?
- **6.6** Khi một người sửa số, người khác có biết ai sửa, sửa lúc nào không?
- **6.7** Có lần nào xuất quá số tồn hoặc thiếu vật tư mà phát hiện muộn không?
- **6.8** Nếu được đổi một điều trong cách làm hiện tại, anh chị muốn đổi điều gì trước?
- **6.9** Anh chị đã có ý tưởng giải quyết nào chưa, kể cả ý chưa làm được?
- **6.10** Điều gì ở cách làm bằng sheet anh chị muốn giữ lại khi lên phần mềm?

## 7. Tồn kho theo dõi theo gì

- **7.1** Tồn đang theo dõi theo kho và mã hàng, hay có thêm thương hiệu?
- **7.2** Một thương hiệu trên sổ kho có ứng với một công ty không?
- **7.3** Nguyên liệu, bán thành phẩm, thành phẩm có theo dõi số lô, ngày sản xuất, hạn dùng không?
- **7.4** Vật tư bao bì có cần theo lô không?
- **7.5** Khi xuất, có ưu tiên lô sắp hết hạn trước không?
- **7.6** Cần cảnh báo trước hạn dùng bao nhiêu ngày?
- **7.7** Hàng lỗi để ở kho riêng, hay vẫn trong kho cũ nhưng đánh dấu là lỗi?

## 8. Sổ nội bộ và sổ thuế

- **8.1** Phòng Sản xuất có theo dõi cả tồn nội bộ và tồn thuế không?
- **8.2** Nếu có, hai số này khác nhau vì đâu?
- **8.3** Khi lên phần mềm, anh chị cần phần mềm giữ cả hai, hay chỉ tồn nội bộ?
- **8.4** Tồn bán thành phẩm theo Sản xuất và theo Kinh doanh có khác nhau không? Vì sao?

## 9. Tồn có thể sản xuất và xuất âm

- **9.1** *Tồn có thể sản xuất* anh chị đang tính thế nào?
- **9.2** *Tồn tạm* dùng trong trường hợp nào?
- **9.3** Khi xuất quá số tồn, anh chị muốn phần mềm chặn hẳn hay chỉ cảnh báo?
- **9.4** Có trường hợp nào cần cho xuất vượt tồn khi có người duyệt không?

## 10. Giá tồn

- **10.1** Giá tồn kho hiện tính theo cách nào?
- **10.2** Tính riêng từng kho, từng thương hiệu, hay gộp chung?
- **10.3** Giá nhập kho là giá trước hay sau VAT?
- **10.4** Phí vận chuyển có cộng vào giá nhập không?

## 11. Hao hụt và đối chiếu với nơi gia công

- **11.1** Tỷ lệ hao hụt cho phép đang lấy từ đâu: theo nơi gia công, theo loại vật tư, hay theo hợp đồng?
- **11.2** Hao hụt tính trên số lượng hay trên giá trị?
- **11.3** Vật tư dùng vượt định mức được ghi nhận theo từng đơn hay cuối tháng?
- **11.4** Đối chiếu tồn với nơi gia công theo tuần, theo tháng hay theo đơn?
- **11.5** Nơi gia công không gửi báo cáo thì anh chị làm thế nào?
- **11.6** DEGO có cử người đếm tại kho nơi gia công không? Bao lâu một lần?
- **11.7** Ai duyệt khi có chênh lệch?
- **11.8** Nơi gia công nào tính phí lưu kho? Tính theo cách nào?

## 12. Duyệt phiếu chốt kỳ mức tồn

- **12.1** Loại phiếu kho nào chỉ cần quản lý sản xuất duyệt?
- **12.2** Loại nào cần thêm Kinh doanh hoặc Kế toán duyệt?
- **12.3** Có khóa sổ kho theo tháng không? Ai được mở lại?
- **12.4** Mức tồn tối thiểu và lượng mua tối thiểu đặt theo mã và kho, hay có thêm thương hiệu?
- **12.5** Ai đặt và ai được sửa các mức này?

## 13. Chuẩn bị dữ liệu khi lên phần mềm

- **13.1** Số dư đầu kỳ khi lên phần mềm nên lấy tại ngày nào?
- **13.2** Số dư đó lấy từ nguồn nào là chuẩn?
- **13.3** Anh chị muốn tự nhập số dư, hay cấp tệp để team DX nạp?
- **13.4** Nhờ gửi danh sách kho đang dùng (tên kho, ai giữ).
- **13.5** Nhờ gửi mẫu *Biên bản xác nhận tồn kho cuối kỳ* và *Biên bản kiểm tra và giải trình chênh lệch* (bản trống).
- **13.6** Team DX đã nhận hai tệp xuất nhập tồn đánh số 3. và 4.; nếu có tệp 1. và 2. nhờ gửi thêm biểu mẫu.
