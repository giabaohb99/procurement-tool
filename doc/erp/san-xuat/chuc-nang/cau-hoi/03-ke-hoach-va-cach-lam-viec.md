# KẾ HOẠCH GỢI Ý VÀ CÁCH LÀM VIỆC

| | |
|---|---|
| Bản | 1.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

**Bộ tài liệu và mục đích chung.** Tài liệu này thuộc bộ ba tài liệu team DX gửi phòng Sản xuất: câu hỏi phần Sản phẩm, câu hỏi phần
Kho, kế hoạch gợi ý và cách làm việc. Mục đích chung: team DX hiểu đúng cách anh chị đang làm trước khi làm phần mềm, để phần mềm
thay được sheet mà không làm đổi cách làm việc của anh chị ngoài ý muốn.

**Mục đích của tài liệu này.** Team DX gợi ý một hướng làm phần mềm cho phòng Sản xuất và cần anh chị cho biết hướng đó có ổn không, để ước lượng
khối lượng công việc và lập kế hoạch. Tài liệu có sáu mục:

1. **Các phần sẽ làm và thứ tự**: đi theo hướng này có ổn không.
2. **Xong một phần thì thay sheet nào**: bỏ hẳn sheet được không, hay phải chạy song song.
3. **Cách làm việc cho mỗi phần**: hỏi đáp, xác nhận, làm phần mềm, dùng thử, gỡ chỗ vướng, chốt.
4. **Hiện trạng quy trình**: từng quy trình đã cải thiện và cập nhật tới đâu; quy trình đã chốt thì chạy chi tiết ra sao.
5. **Khối lượng** công việc hằng tháng.
6. **Đầu mối** của từng phần, người thay khi vắng hoặc nghỉ việc, và **cách xác nhận**.

**Trả lời xong thì được gì.** Team DX lập kế hoạch chính thức và gửi lại để Trưởng phòng xác nhận trước khi bắt đầu: làm phần nào
trước, mỗi phần thay sheet nào, chạy song song bao lâu, ai là đầu mối, ai dùng thử, xác nhận bằng cách nào, kèm ước lượng khối
lượng công việc.

**Cách trả lời.**

- Câu hỏi in đậm. Phần chữ nghiêng là gợi ý của team DX: nhờ anh chị ghi đồng ý hay muốn đổi, và viết rõ lý do.
- Câu không có gợi ý: nhờ anh chị viết câu trả lời. Chưa tiện trả lời thì để trống, sẽ trao đổi sau.
- Các bảng có cột trống: nhờ anh chị điền thẳng vào bảng.
- **Không cần gửi số liệu thật**, chỉ cần mô tả cách làm và con số ước chừng.

## Mục lục

1. [Các phần sẽ làm và thứ tự](#1-các-phần-sẽ-làm-và-thứ-tự)
2. [Xong một phần thì thay sheet nào](#2-xong-một-phần-thì-thay-sheet-nào)
3. [Cách làm việc cho mỗi phần](#3-cách-làm-việc-cho-mỗi-phần)
4. [Hiện trạng quy trình](#4-hiện-trạng-quy-trình)
5. [Khối lượng công việc](#5-khối-lượng-công-việc)
6. [Đầu mối và cách xác nhận](#6-đầu-mối-và-cách-xác-nhận)

## 1. Các phần sẽ làm và thứ tự

Team DX gợi ý chia thành tám phần, làm lần lượt. Mỗi phần làm xong là dùng được ngay và thay được một nhóm sheet, không chờ làm
hết mới dùng. Lý do xếp thứ tự: các phần sau đều cần mã hàng và định mức; kho cần có sản phẩm; đơn hàng cần có kho.

| Phần | Làm gì | Xong thì thay các sheet | Coi là xong khi |
|---|---|---|---|
| 1. Sản phẩm | Danh mục mã hàng theo loại, quy tắc đặt mã, bảng đối chiếu mã với nơi gia công, định mức vật tư bao bì | Sổ *Quản lý nhãn mác* (*DANH SÁCH TỔNG*, *QUY TẮC ĐẶT MÃ*, *Bang chi tiet dinh muc*); tệp *DRIVE ĐẦU VÀO SX* (*Data HH*, *Data NLBTP*, *Data VTBB*, *Data đồng bộ NCC GC*); tệp *XUẤT NHẬP TỒN - VTBB* (*KHAI BÁO VTBB*, *BDM VTBB*, *9. Phiếu BDM VTBB TP*); các bản chép danh mục ở tệp khác | Thiết kế và Điều phối VTBB khai mã, khai định mức trên phần mềm thay cho sổ |
| 2. Kho vật tư bao bì | Danh mục kho, nhập, xuất ngoài sản xuất, chuyển kho, tồn, mức tồn tối thiểu, giá trị tồn | Tệp *XUẤT NHẬP TỒN - VTBB* (*NHẬP KHO VTBB*, *XUẤT KHO VTBB NGOÀI SX*, *TỒN KHO*, *THÔNG TIN*, các phiếu đề nghị); tệp *BC VTBB* (phần tồn và mức tồn tối thiểu) | Tồn vật tư bao bì trên phần mềm khớp sheet *TỒN KHO* |
| 3. Sản phẩm mở rộng | Công thức, test mẫu, định mức bán thành phẩm, định mức thành phẩm, phiên bản và duyệt định mức | Tệp *XUẤT NHẬP TỒN NL, BTP* (*1.1 DS và dòng công thức BTP*, *2*, *2.1*, *3. BDM BTP*, *3.1*); sheet *BDM TP* ở Drive QLDL và Drive giá vốn | Lượng nguyên liệu phần mềm tính ra khớp sheet *3. BDM BTP* |
| 4. Kho cho sản xuất | Nguyên liệu, bán thành phẩm theo lô; phối bán thành phẩm; xuất theo đơn và định mức; hàng lỗi, hao hụt; đối chiếu tồn với nơi gia công; thành phẩm | Tệp *XUẤT NHẬP TỒN - VTBB* (*XUẤT KHO VTBB SX*, *TỒN KHO THEO KỲ*, các sheet đối chiếu); tệp *XUẤT NHẬP TỒN NL, BTP* (các sheet nhập, xuất, phối, tồn, đối chiếu); Drive QLDL *7. Đối chiếu tồn kho*; sổ *NHẬP-XUẤT TP* | Tồn nguyên liệu, bán thành phẩm khớp sheet tồn; chạy được một kỳ đối chiếu với một nơi gia công |
| 5. Đơn hàng gia công | Kinh doanh lên đơn, duyệt bảy nhóm, gửi nơi gia công, theo dõi tiến độ, lệnh sản xuất, nhận thành phẩm | Sổ Điều phối thành phẩm, sheet *Duyệt đơn hàng*, lệnh sản xuất | Một đơn đi trọn từ lúc lên đơn tới lúc nhập kho thành phẩm, kho tự trừ theo định mức |
| 6. Sự cố | Ghi nhận, phân loại, yêu cầu xử lý lại, chi phí, trách nhiệm | Drive sự cố | Sự cố gắn được với đơn hàng và kho hàng lỗi, ra được báo cáo sự cố |
| 7. Giá vốn và công nợ | Giá vốn thành phẩm từ định mức, giá mua, phí gia công; công nợ với nơi gia công | Bộ Drive QL Giá vốn; sổ công nợ của QLDL | Giá vốn một thành phẩm khớp phiếu duyệt giá của phòng |
| 8. Nơi gia công và báo cáo tổng | Đưa nơi gia công vào hợp tác, đánh giá định kỳ, ngưng hợp tác, định mức thuế, vận chuyển, báo cáo điều hành | Drive QLDL (thông tin và đánh giá nơi gia công) | Chưa xác định |
| Làm xen: Pháp lý sản phẩm | Hồ sơ đăng ký, hợp quy, cảnh báo sắp hết hạn | Drive pháp lý | Có danh sách hồ sơ sắp hết hạn |

- **1.1 Đi theo hướng chia tám phần như bảng trên có ổn với anh chị không?**

  Anh chị trả lời: ………………………………

- **1.2 Thứ tự các phần có cần đổi không? Anh chị muốn phần nào làm trước tiên, vì sao?**

  Anh chị trả lời: ………………………………

- **1.3 Có phần nào anh chị cần mà chưa có trong bảng?**

  Anh chị trả lời: ………………………………

- **1.4 Phần nào chưa nên làm vì quy trình của phần đó còn đang thay đổi?**

  Anh chị trả lời: ………………………………

- **1.5 Cột Coi là xong khi của từng phần có hợp lý không?**

  Anh chị trả lời: ………………………………

- **1.6 Có mốc thời gian nào bắt buộc không (mùa vụ, kiểm toán, thay nhân sự)?**

  Anh chị trả lời: ………………………………

## 2. Xong một phần thì thay sheet nào

- **2.1 Các sheet ghi ở cột Xong thì thay các sheet (bảng mục 1) có đúng là những sheet anh chị đang dùng cho việc đó không? Thiếu
  hoặc thừa sheet nào?**

  Anh chị trả lời: ………………………………

- **2.2 Khi một phần làm xong, anh chị bỏ hẳn các sheet đó được không, hay phải chạy song song phần mềm và sheet?**

  Anh chị trả lời: ………………………………

- **2.3 Nếu chạy song song thì trong bao lâu, và đến khi nào thì bỏ sheet?**
  > *Team DX gợi ý: Chạy song song một thời gian ngắn. Khi số liệu trên phần mềm và trên sheet khớp nhau ổn định trong một kỳ (ví
  > dụ một tháng) thì bỏ sheet và chỉ dùng phần mềm.*

  Anh chị đồng ý hay muốn đổi, nhờ viết rõ: ………………………………

- **2.4 Trong lúc chạy song song, ai sẽ nhập ở cả hai nơi? Khối lượng đó có chấp nhận được không?**

  Anh chị trả lời: ………………………………

- **2.5 Có sheet nào không bỏ được, vì phòng khác, Kế toán hoặc nơi gia công vẫn cần dùng?**

  Anh chị trả lời: ………………………………

- **2.6 Các sheet chưa tới lượt chuyển vẫn cần số liệu từ phần đã chuyển (ví dụ sổ giá vốn cần định mức). Lúc đó lấy số liệu thế
  nào?**
  > *Team DX gợi ý: Phần mềm cho xuất ra Excel đúng dạng bảng anh chị đang dùng, để dán vào các sheet chưa chuyển.*

  Anh chị đồng ý hay muốn đổi, nhờ viết rõ: ………………………………

- **2.7 Số liệu cũ trên sheet có cần đưa vào phần mềm không, lấy từ thời điểm nào?**

  Anh chị trả lời: ………………………………

## 3. Cách làm việc cho mỗi phần

Team DX gợi ý mỗi phần đi qua bảy bước:

| Bước | Việc | Ai làm | Kết quả |
|---|---|---|---|
| 1. Hỏi đáp | Team DX gửi tài liệu câu hỏi của phần đó (như hai tệp Sản phẩm và Kho), gặp trực tiếp nếu cần | Team DX hỏi, phòng Sản xuất trả lời | Câu trả lời ghi trên tài liệu |
| 2. Viết lại và xác nhận | Team DX viết bản mô tả phần đó theo cách đã hiểu; anh chị đọc, sửa; lặp lại cho tới khi mọi dòng đều được xác nhận | Team DX viết, đầu mối của phần xác nhận | Bản mô tả đã xác nhận |
| 3. Chốt phạm vi | Chốt phần mềm của phần đó làm gì, chưa làm gì, thay sheet nào | Đầu mối và Trưởng phòng xác nhận bằng văn bản | Phạm vi đã chốt |
| 4. Làm phần mềm | Team DX làm; lấy công thức và dòng ví dụ trong sheet để đối chiếu, cùng số liệu đầu vào thì phần mềm phải ra đúng con số của sheet | Team DX | Phần mềm chạy được trên bản thử |
| 5. Dùng thử | Người của phòng dùng phần mềm cho công việc thật, theo đúng quy trình hiện tại; ghi lại mọi chỗ vướng | Người dùng thử của phòng | Danh sách chỗ vướng |
| 6. Gỡ chỗ vướng | Hai bên bàn cách giải quyết từng chỗ vướng: sửa phần mềm, hoặc điều chỉnh cách làm; team DX sửa; dùng thử lại | Team DX và người dùng thử | Không còn chỗ vướng chặn công việc |
| 7. Chốt | Phòng xác nhận đạt; dùng chính thức; bỏ sheet theo thỏa thuận ở mục 2 | Đầu mối và Trưởng phòng | Phần đó hoàn thành |

- **3.1 Cách làm bảy bước như trên có ổn không? Bước nào cần đổi hoặc thêm?**

  Anh chị trả lời: ………………………………

- **3.2 Ở bước hỏi đáp, anh chị muốn trao đổi trực tiếp hay trả lời bằng văn bản? Mỗi vòng cần khoảng bao lâu?**

  Anh chị trả lời: ………………………………

- **3.3 Ở bước dùng thử, ai sẽ dùng thử cho từng phần? (ghi tên vào bảng ở mục 6)**

  Anh chị trả lời: ………………………………

- **3.4 Dùng thử trong bao lâu thì đủ để anh chị yên tâm?**

  Anh chị trả lời: ………………………………

- **3.5 Chỗ vướng khi dùng thử nên ghi ở đâu, báo cho ai?**
  > *Team DX gợi ý: Dùng một sổ ghi chung cho cả hai bên. Mỗi dòng ghi: ngày, người ghi, đang làm bước nào của quy trình, vướng
  > chỗ nào, cách giải quyết anh chị nghĩ tới (nếu có), trả lời của team DX, đã xong hay chưa.*

  Anh chị đồng ý hay muốn đổi, nhờ viết rõ: ………………………………

- **3.6 Thế nào thì coi là một phần đã đạt?**
  > *Team DX gợi ý: Đủ ba điều: cùng số liệu đầu vào thì phần mềm ra đúng con số của sheet; người dùng thử làm trọn một lượt công
  > việc thật mà không phải quay về sheet; không còn chỗ vướng nào chặn công việc.*

  Anh chị đồng ý hay muốn đổi, nhờ viết rõ: ………………………………

- **3.7 Ai là người xác nhận một phần đã đạt?**

  Anh chị trả lời: ………………………………

- **3.8 Nếu trong lúc team DX đang làm mà anh chị đổi quy trình của phần đó thì báo cho team DX thế nào?**

  Anh chị trả lời: ………………………………

## 4. Hiện trạng quy trình

Bảng dưới là 13 quy trình trong tệp *QUY TRÌNH SẢN XUẤT* (bản team DX đang giữ ghi ngày 09/07/2026). Nhờ anh chị điền hai cột
giữa. Cột đánh giá ghi bằng chữ, ví dụ: *đã chốt và đang chạy ổn*, *đang chạy nhưng còn sửa*, *mới có khung, chưa chạy thật*,
*chưa làm*.

| # | Quy trình | Anh chị đánh giá hiện nay | Bản mới nhất ngày | Thuộc phần nào ở mục 1 |
|---|---|---|---|---|
| 1 | Làm việc với nơi gia công mới | | | 8 |
| 2 | Khai báo dữ liệu sản xuất (mã hàng, nơi gia công, quy tắc mã) | | | 1 |
| 3 | Khảo sát và tính giá vốn | | | 7 |
| 4 | Quản lý đơn hàng sản xuất gia công | | | 5 |
| 5 | Pháp lý sản xuất, duyệt pháp lý đơn | | | Pháp lý sản phẩm |
| 6 | Quản lý nơi gia công, đánh giá định kỳ | | | 8 |
| 7 | Bảng định mức thuế | | | 8 |
| 8 | Quản lý nguyên liệu, bán thành phẩm | | | 3 và 4 |
| 9 | Quản lý vật tư bao bì | | | 1 và 2 |
| 10 | Đặt dịch vụ vận chuyển | | | 8 |
| 11 | Xử lý sự cố trong sản xuất | | | 6 |
| 12 | Xử lý sự cố sau sản xuất | | | 6 |
| 13 | Dừng làm việc với nơi gia công | | | 8 |

- **4.1 Nhờ anh chị điền hai cột giữa của bảng trên. Cột cuối team DX xếp có đúng không?**

  Anh chị trả lời: ………………………………

- **4.2 Bản quy trình ngày 09/07/2026 có phải bản mới nhất không? Từ đó tới nay đã sửa những gì?**

  Anh chị trả lời: ………………………………

- **4.3 Ngoài 13 quy trình trên còn quy trình nào đang làm mà chưa có trong tệp?**

  Anh chị trả lời: ………………………………

- **4.4 Quy trình nào đang sửa hoặc sắp thay đổi lớn trong 3 đến 6 tháng tới?**

  Anh chị trả lời: ………………………………

- **4.5 Có quy trình nào trên giấy viết một kiểu nhưng thực tế đang làm kiểu khác không?**

  Anh chị trả lời: ………………………………

- **4.6 Với mỗi quy trình đã chốt hoặc đang chạy, nhờ anh chị mô tả chi tiết theo mẫu dưới đây, mỗi quy trình một bản, càng chi
  tiết càng tốt.**

  Anh chị trả lời: ………………………………

**Mẫu mô tả một quy trình**

| Mục | Nội dung cần ghi |
|---|---|
| Tên quy trình | |
| Làm để được gì | |
| Bắt đầu khi | sự kiện nào làm quy trình bắt đầu |
| Kết thúc khi | kết quả cuối cùng là gì, giao cho ai |
| Chứng từ in hoặc ký | phiếu nào, ai ký |
| Trường hợp ngoại lệ | khi nào làm khác các bước thường |
| Chỗ hay sai hoặc hay chậm | |

| Bước | Ai làm | Làm gì | Mở tệp / sheet nào | Nhập hoặc sửa cột nào | Kết quả của bước | Gửi cho ai, qua kênh nào | Mất bao lâu |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |

**Ví dụ cách điền** (hai bước, số liệu giả, chỉ để anh chị thấy mức chi tiết cần có):

| Bước | Ai làm | Làm gì | Mở tệp / sheet nào | Nhập hoặc sửa cột nào | Kết quả của bước | Gửi cho ai, qua kênh nào | Mất bao lâu |
|---|---|---|---|---|---|---|---|
| 1 | Người khai báo | Kiểm xem mã đã có chưa | Tệp *DRIVE ĐẦU VÀO SX*, sheet *Data VTBB* | Không sửa, chỉ tra theo tên và kích thước | Biết đã có mã hay chưa | Không gửi | 5 phút |
| 2 | Người khai báo | Lập mã và tên theo quy tắc | Tệp *XUẤT NHẬP TỒN - VTBB*, sheet *KHAI BÁO VTBB* | Mã, tên, đơn vị tính, chất liệu, kích thước, màu | Một dòng khai báo chờ duyệt | Trình Quản lý sản xuất qua nhóm Zalo | 10 phút |

## 5. Khối lượng công việc

Con số ước chừng là đủ.

- **5.1 Mỗi tháng có khoảng bao nhiêu đơn thành phẩm?**

  Anh chị trả lời: ………………………………

- **5.2 Có khoảng bao nhiêu mã đang dùng thật (hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu)?**

  Anh chị trả lời: ………………………………

- **5.3 Đang làm việc với bao nhiêu nơi gia công, bao nhiêu kho?**

  Anh chị trả lời: ………………………………

- **5.4 Mỗi tháng có khoảng bao nhiêu phiếu kho (nhập, xuất, chuyển)?**

  Anh chị trả lời: ………………………………

- **5.5 Mỗi tháng có khoảng bao nhiêu mã mới, bao nhiêu định mức mới hoặc đổi phiên bản?**

  Anh chị trả lời: ………………………………

- **5.6 Mỗi tháng có khoảng bao nhiêu lần đối chiếu tồn với nơi gia công, bao nhiêu sự cố?**

  Anh chị trả lời: ………………………………

- **5.7 Mỗi tháng có khoảng bao nhiêu yêu cầu khảo sát giá vốn?**

  Anh chị trả lời: ………………………………

- **5.8 Có bao nhiêu người sẽ dùng phần mềm: trong phòng Sản xuất, và ở các phòng khác (Kinh doanh, Kế toán, Thu mua, Thiết kế,
  Lab, Kho)?**

  Anh chị trả lời: ………………………………

## 6. Đầu mối và cách xác nhận

Nhờ anh chị điền bảng.

| Phần | Đầu mối | Người thay khi vắng hoặc nghỉ việc | Người dùng thử | Kênh liên lạc |
|---|---|---|---|---|
| Quyết định chung của phòng | | | | |
| 1 và 3. Sản phẩm (mã hàng, công thức, định mức) | | | | |
| 2. Kho vật tư bao bì | | | | |
| 4. Kho nguyên liệu, bán thành phẩm, thành phẩm | | | | |
| 5. Đơn hàng gia công | | | | |
| 6. Sự cố | | | | |
| 7. Giá vốn và công nợ | | | | |
| 8. Nơi gia công và báo cáo tổng | | | | |
| Pháp lý sản phẩm | | | | |

- **6.1 Khi các đầu mối trả lời khác nhau, ai quyết định cuối cùng?**

  Anh chị trả lời: ………………………………

- **6.2 Khi một đầu mối nghỉ việc, phần đang trao đổi dở với team DX được bàn giao thế nào?**

  Anh chị trả lời: ………………………………

- **6.3 Câu trả lời và các điều đã chốt được xác nhận bằng hình thức nào?**
  > *Team DX gợi ý: Anh chị ghi câu trả lời thẳng vào tài liệu câu hỏi; sau mỗi vòng team DX gom lại thành bản mô tả; đầu mối của
  > phần và Trưởng phòng xác nhận bản mô tả bằng email hoặc tin nhắn ghi rõ đồng ý. Team DX chỉ làm theo nội dung đã được xác nhận
  > bằng văn bản như vậy.*

  Anh chị đồng ý hay muốn đổi, nhờ viết rõ: ………………………………

- **6.4 Sau khi đã xác nhận mà cần đổi yêu cầu thì báo thế nào, ai duyệt thay đổi?**

  Anh chị trả lời: ………………………………

- **6.5 Anh chị muốn họp định kỳ với team DX theo nhịp nào (mỗi tuần, hai tuần một lần, hay khi cần)?**

  Anh chị trả lời: ………………………………
