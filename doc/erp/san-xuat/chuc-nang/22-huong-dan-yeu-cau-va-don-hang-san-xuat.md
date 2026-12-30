# 22 — HƯỚNG DẪN SỬ DỤNG: YÊU CẦU SẢN XUẤT VÀ ĐƠN HÀNG SẢN XUẤT

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | NSU209 | Phần lời, viết theo việc người dùng làm. Chưa có ảnh, chưa đưa lên Trung tâm trợ giúp: chờ bố cục màn hình chốt | bao-CR-810 |

Mỗi bài dưới đây sẽ thành một bài trên Trung tâm trợ giúp. Chỗ cần ảnh ghi *Ảnh: ...*. Lời không tả vị trí nút hay màu, để đổi bố cục thì không phải viết lại. Cách tính và luật đầy đủ ở [tài liệu 21](21-yeu-cau-san-xuat.md) và [tài liệu 14](14-don-hang-gia-cong.md). Mã hàng, số phiếu, đơn giá trong ví dụ đều là số minh họa.

## Mục lục

1. [Hai phiếu khác nhau chỗ nào](#1-hai-phiếu-khác-nhau-chỗ-nào)
2. [Kinh doanh: tạo yêu cầu sản xuất](#2-kinh-doanh-tạo-yêu-cầu-sản-xuất)
3. [Kinh doanh: xem hàng tới đâu](#3-kinh-doanh-xem-hàng-tới-đâu)
4. [Trưởng phòng Kinh doanh: duyệt yêu cầu](#4-trưởng-phòng-kinh-doanh-duyệt-yêu-cầu)
5. [Chuyên viên Sản xuất: lên đơn](#5-chuyên-viên-sản-xuất-lên-đơn)
6. [Bảy bộ phận: duyệt đơn](#6-bảy-bộ-phận-duyệt-đơn)
7. [Một mã bị vướng: tách đơn](#7-một-mã-bị-vướng-tách-đơn)
8. [Gửi nơi gia công và ghi ngày](#8-gửi-nơi-gia-công-và-ghi-ngày)
9. [Nhập kho nhiều lần](#9-nhập-kho-nhiều-lần)
10. [Trạng thái của đơn](#10-trạng-thái-của-đơn)
11. [Đóng đơn, hủy đơn](#11-đóng-đơn-hủy-đơn)
12. [Đơn giá và công nợ nơi gia công](#12-đơn-giá-và-công-nợ-nơi-gia-công)
13. [Hỏi nhanh khi gặp vướng](#13-hỏi-nhanh-khi-gặp-vướng)

---

## 1. Hai phiếu khác nhau chỗ nào

| | Yêu cầu sản xuất | Đơn hàng sản xuất |
|---|---|---|
| Ai lập | Kinh doanh | Chuyên viên Sản xuất |
| Nói điều gì | Cần mã gì, bao nhiêu, ngày nào phải có | Giao cho nơi gia công nào làm |
| Ai duyệt | Trưởng phòng Kinh doanh | Bảy bộ phận |
| Gửi ra ngoài không | Không | Có, gửi nơi gia công |

Một yêu cầu chia được ra nhiều đơn; một đơn gom được nhiều yêu cầu nếu cùng một nơi gia công. Ví dụ cần 5.000 gói, đặt nơi thứ nhất 3.000, nơi thứ hai 2.000 là hai đơn.

Trên màn hình, **NCC** là nơi gia công, **NVL** là nguyên vật liệu, **VTBB** là vật tư bao bì, **BTP** là bán thành phẩm.

**Ô nào gõ được?** Ô có khung là gõ được. Chữ thường là số máy tính hoặc ô đang khóa. Ô có chữ *Tự lưu* thì rời ô là lưu; ô không có chữ đó thì phải bấm **Lưu**.

## 2. Kinh doanh: tạo yêu cầu sản xuất

*Ảnh: trang tạo yêu cầu có hai dòng sản phẩm.*

1. Vào **Sản xuất**, chọn **Yêu cầu sản xuất**, bấm **Thêm**.
2. Chọn **Công ty**, **Thương hiệu**.
3. Mỗi mã hàng một dòng: chọn mã, ghi số lượng, ghi **Ngày yêu cầu sẵn kho**. Đây là ngày hàng làm xong ở **kho nơi gia công**, chưa phải ngày hàng về công ty.
4. Muốn đề nghị nơi làm thì chọn **NCC đề xuất**. Sản xuất có thể đặt nơi khác.
5. Bấm **Lưu** để giữ nháp, hoặc **Gửi duyệt** để gửi luôn.

**Ghi số lượng:** gõ thùng hoặc gõ chai, máy tính ô còn lại theo quy cách. Ví dụ quy cách 20 chai một thùng:

| Gõ | Máy điền |
|---|---|
| 12 thùng | 240 chai |
| 250 chai | 12,5 thùng, ghi thêm *12 thùng lẻ 10* |

**Còn gì muốn dặn thêm** thì mở chi tiết của dòng: loại yêu cầu (*Mới*, hoặc *Xử lý* là làm lại hàng sự cố), mã định mức bán thành phẩm, vật tư khác, nguyên vật liệu khách mang qua, yêu cầu khác. Bấm **Ghi vào dòng**, rồi vẫn phải bấm **Lưu**.

**Muốn sửa lại:**

| Yêu cầu đang | Làm gì |
|---|---|
| Nháp, Bị trả lại | Mở ra sửa thẳng, bấm **Lưu** |
| Chờ duyệt | Người gửi bấm **Rút lại để sửa**, khi chưa ai duyệt |
| Đã duyệt, chưa lên đơn | Nhờ Trưởng phòng bấm **Trả lại để sửa** |
| Đã lên đơn | Không sửa được. Ghi ở phần **Trao đổi** để Sản xuất sửa trên đơn |

Lần sau đặt giống lần trước thì mở yêu cầu cũ, bấm **Nhân bản**: máy tạo một bản nháp mới để sửa.

## 3. Kinh doanh: xem hàng tới đâu

*Ảnh: yêu cầu đang thực hiện, bảng sản phẩm có ba cột số.*

Mở lại yêu cầu là thấy, không phải hỏi ai.

| Muốn biết | Nhìn ở |
|---|---|
| Đã đặt nơi gia công chưa | *Đã lên đơn* |
| Nơi gia công làm được bao nhiêu | *NCC đã làm* |
| Về kho công ty bao nhiêu | *Đã nhận về* |
| Bao giờ có hàng | *Dự kiến có hàng*, kèm chữ sớm hay muộn mấy ngày so với ngày mình cần |
| Đang làm ở đâu, trạng thái gì | Phần *Đơn hàng sản xuất liên kết* |
| Từng lần hàng vào kho | Phần *Nhập kho* |

Mở chi tiết một dòng thì thấy dòng thời gian: ngày gửi, ngày nơi gia công đủ nguyên vật liệu, ngày dự kiến có hàng, ngày nhận gần nhất.

**Đơn nào đang bị chậm?** Ở danh sách, bật lọc **Đang vướng**: chỉ còn các yêu cầu có đơn đang tạm ngưng, chờ bổ sung pháp lý hoặc chờ phương án.

**Đã chuyển kho mà số chưa đổi?** Số lấy từ phiếu kho đã vào sổ. Sản xuất ghi lần nhập xong thì số ở đây đổi theo ngay.

## 4. Trưởng phòng Kinh doanh: duyệt yêu cầu

*Ảnh: yêu cầu đang chờ duyệt.*

1. Mở từ thông báo, hoặc *Trang cá nhân*, tab *Việc cần làm*.
2. Xem mã hàng, số lượng, ngày cần.
3. Bấm **Duyệt**, hoặc **Trả lại** kèm lý do.

Duyệt xong, các dòng hiện ngay ở phần *Chờ lên đơn* của Sản xuất. Phát hiện sai sau khi đã duyệt mà **chưa có đơn nào** thì vẫn **Trả lại để sửa** được; sửa xong phải gửi duyệt lại.

## 5. Chuyên viên Sản xuất: lên đơn

*Ảnh: thẻ Chờ lên đơn đang tick hai dòng. Ảnh: đơn nháp.*

**Từ yêu cầu**

1. Vào **Sản xuất**, chọn **Đơn hàng sản xuất**, mở phần **Chờ lên đơn**.
2. Tick các dòng giao cùng một nơi, bấm **Lên đơn**.
3. Chọn **Nơi gia công**. Cả đơn chỉ một nơi.
4. Xem lại số lượng từng dòng, ghi **Mẫu Lab** nếu cần làm thêm gói mẫu.
5. Bấm **Lưu** hoặc **Gửi duyệt**.

Dưới mỗi dòng có phần nhắc Kinh doanh cần gì và còn chờ bao nhiêu. Đặt ít hơn số còn chờ thì phần còn lại vẫn nằm ở *Chờ lên đơn*. Ví dụ còn chờ 5.000, đặt 3.000 thì 2.000 vẫn chờ. Đặt nhiều hơn, hoặc chọn nơi khác nơi Kinh doanh đề xuất, máy chỉ nhắc.

**Không từ yêu cầu**, ví dụ đơn bù hàng hỏng: bấm **Đơn không từ yêu cầu**, tự chọn mã hàng. Nên ghi lý do vào *Ghi chú đơn*.

**Thêm dòng vào đơn nháp:** **Thêm từ yêu cầu đang chờ**, hoặc **Thêm sản phẩm ngoài yêu cầu**.

**Ghi thêm cho từng dòng** (mở chi tiết dòng): nơi gia công đã duyệt nhãn chưa, đã khảo sát vật tư bao bì chưa, số phiếu đã dự trù nhãn và bán thành phẩm, ghi chú riêng. Chưa có thì để sau, ghi được tới khi đơn đóng. Các ô này không chặn việc gì, và Kinh doanh tự thấy trên yêu cầu.

**Sửa sau khi đã gửi duyệt:** số đặt và mẫu Lab vẫn sửa được trong chi tiết dòng, không phải duyệt lại. Muốn đổi nơi gia công thì phải **Rút lại** (chưa ai duyệt) hoặc chờ bộ phận *Trả lại*; đổi nơi thì cả bảy bộ phận duyệt lại từ đầu.

## 6. Bảy bộ phận: duyệt đơn

*Ảnh: khung duyệt của Nguyên liệu. Ảnh: khung duyệt của Vật tư bao bì.*

**Pháp lý** duyệt trước. Pháp lý xong thì sáu bộ phận còn lại nhận việc cùng lúc, ai xong trước duyệt trước: Nguyên liệu và bán thành phẩm, Vật tư bao bì, Giá vốn, Sự cố, QLDL, Quản lý sản xuất.

1. Mở đơn từ thông báo, *Việc cần làm*, hoặc bật lọc **Chờ tôi duyệt** ở danh sách đơn.
2. Ở *Lịch sử phê duyệt*, bấm vào bộ phận của mình.
3. Với **từng sản phẩm**: chọn kết quả, ghi các ô của bộ phận. Nhiều sản phẩm giống nhau thì ghi dòng đầu rồi bấm **Chép sang các dòng còn lại**.
4. Bấm **Lưu và duyệt**. Bấm một lần là ký cho cả đơn.

| Bộ phận | Ghi gì |
|---|---|
| Pháp lý | Kết quả; ngày sản xuất in trên bao bì, đơn vị trên nhãn, các công ty liên quan hóa đơn, rủi ro phải chấp nhận |
| Nguyên liệu, BTP | Tình trạng tồn (*Đủ tồn*, *Chuyển kho*, *Mua*, *Tồn NCC*, *Chờ phối BTP*); ngày đủ; mã định mức; bán thành phẩm; ai lo phần nào |
| Vật tư bao bì | Kết quả; ngày đủ; mã định mức; chai, nắp, nhãn, NDT, thùng; ai lo phần nào |
| Giá vốn | Kết quả, ghi chú |
| Sự cố | Kết quả; số mẫu Lab; sự cố có liên quan |
| QLDL | Kết quả; mã chính sách giá; hóa đơn lấy từ nơi gia công |
| Quản lý sản xuất | Kết quả, ghi chú |

**Chưa tới lượt** vẫn ghi trước được, bấm **Lưu**. Tới lượt thì chỉ còn việc duyệt.

**Duyệt xong thì phần của mình khóa.** Riêng Nguyên liệu và Vật tư bao bì vẫn sửa được **ngày đủ**, ví dụ nguyên liệu về trễ hai ngày, và các ô nhãn, dự trù của mình.

**Không duyệt được thì chọn cách nào?**

| | Trả lại | Từ chối |
|---|---|---|
| Khi | Cần sửa hoặc bổ sung | Đơn sai từ gốc |
| Gửi lại thì | Chỉ bộ phận chưa duyệt duyệt tiếp | Cả bảy bộ phận duyệt lại |

Cả hai đều phải ghi lý do.

## 7. Một mã bị vướng: tách đơn

*Ảnh: hộp Tách đơn.*

Ví dụ đơn có mã A và B, mã B thiếu hồ sơ pháp lý. Tách B ra để A đi tiếp.

1. Bấm **Tách đơn**, tick mã B.
2. Chọn đưa sang đơn mới, hoặc một đơn nháp có sẵn cùng nơi gia công.
3. Bấm **Tách**.

Đơn gốc giữ các lượt đã duyệt. Đơn nhận mã B duyệt lại từ đầu, nhưng thông tin các bộ phận đã ghi cho mã B vẫn còn. Chỉ tách được khi đơn có từ hai dòng và chưa gửi nơi gia công.

## 8. Gửi nơi gia công và ghi ngày

*Ảnh: ba ô ngày của đơn.*

Đơn đủ duyệt thì bấm **In**: tải tệp Excel gửi đi, hoặc in ra giấy. Sau đó ghi ngày.

| Ngày | Ghi khi | Ghi được lúc nào |
|---|---|---|
| **Ngày gửi NCC** | Đã gửi đơn cho nơi gia công | Khi đơn đủ duyệt |
| **Ngày NCC đủ NVL** | Nơi gia công báo đã đủ nguyên liệu, bao bì | Bất cứ lúc nào, đơn chưa đóng |
| **Ngày dự kiến có hàng** | Nơi gia công hẹn ngày xong | Bất cứ lúc nào, đơn chưa đóng |

Bấm vào ô để chọn trên lịch, hoặc gõ, ví dụ *20/01/2027*. Rời ô là máy lưu. Kinh doanh thấy ngày mới ngay trên yêu cầu.

Nơi gia công đổi hẹn thì sửa *Ngày dự kiến có hàng* và ghi lý do vào **Biến động kế hoạch**.

**Gửi trễ thì máy nhắc:** quá 3 ngày từ lúc lập đơn là *Lưu ý*, quá 5 ngày là *Trễ đơn*. Ví dụ lập ngày 04/01, tới 08/01 chưa gửi thì *Lưu ý*, tới 10/01 thì *Trễ đơn*.

## 9. Nhập kho nhiều lần

*Ảnh: bảng nhập kho nhiều lần có ba lần nhập.*

Hàng làm xong và hàng về công ty là **hai việc khác nhau**, ghi hai lần:

| Chuyện xảy ra | Ghi | Số nào tăng |
|---|---|---|
| Nơi gia công làm xong 3.000 gói | **Nhập thành phẩm** 3.000 | Đã sản xuất |
| Có 2 gói mẫu gửi Lab | **Nhập mẫu** 2 | Đã sản xuất |
| Làm dư 60 gói | **Nhập dư** 60 | Đã sản xuất |
| Xe chở 3.000 gói về công ty | **Nhận về kho** 3.000 | Đã nhận về |
| Trả lại 100 gói rách | **Trả hàng** 100 | Đã nhận về giảm 100 |

1. Mở chi tiết của dòng sản phẩm trên đơn.
2. Bấm đúng loại ở trên, máy thêm một dòng.
3. Gõ ngày, số lượng, mã lô, ngày sản xuất, số hóa đơn. Hạn sử dụng máy tự tính.
4. Bấm **Lưu**, rồi **Xác nhận**. Lúc này phiếu kho mới được tạo.

- **Hóa đơn, kết quả Lab về sau** thì mở lại đúng lần nhập đó điền thêm.
- **Ghi sai** thì sửa thẳng vào dòng, hoặc bỏ dòng; máy tự sửa phiếu kho theo.
- **Ghi nhiều lần một lượt** thì máy vào sổ lần lượt. Lỡ đóng giữa chừng, mở lại bấm **Ghi sổ tiếp**.
- **Dòng báo lỗi ở cột Sổ kho**, ví dụ kỳ kho đã chốt: xử lý xong nguyên nhân thì bấm **Làm lại**, không phải gõ lại.

**Đi lấy hàng:** ở phần *Nhập kho* của đơn, bấm **Danh sách nhận hàng** để in danh sách hàng còn ở nơi gia công cho tài xế.

## 10. Trạng thái của đơn

*Ảnh: hộp Đổi trạng thái.*

Bình thường không phải làm gì, máy tự đổi:

| Vừa làm | Đơn sang |
|---|---|
| Ghi ngày gửi | Chưa có lịch SX |
| Ghi ngày dự kiến có hàng (đã có ngày gửi) | Đã có lịch SX |
| Ghi lần nhận về đầu tiên | Đang nhận hàng |
| Đóng đơn | Hoàn thành |

**Đơn đang vướng** thì tự đặt: bấm vào nhãn trạng thái cạnh số đơn, chọn, ví dụ *Tạm ngưng*, ghi lý do, bấm **Lưu**. Từ lúc đó máy **không tự đổi nữa**. Hết vướng nhớ bấm **Để máy tự đặt lại**; tiến độ đã sang bước khác thì máy có nhắc.

## 11. Đóng đơn, hủy đơn

*Ảnh: hộp Đóng đơn khi nhận thiếu.*

- **Nhận đủ:** bấm **Đóng đơn**, đơn thành *Hoàn thành*. Đủ là so với số đặt, không tính mẫu Lab.
- **Nhận thiếu mà dừng:** bấm **Đóng đơn**, ghi lý do. Phần thiếu quay lại *Chờ lên đơn*. Ví dụ đặt 2.100, nhận 500, đóng đơn thì 1.600 chờ lên đơn lại. Không cần nữa thì Quản lý sản xuất bấm **Bỏ phần còn lại**.
- **Chưa nhận gói nào mà bỏ đơn:** Quản lý sản xuất bấm nhãn trạng thái, chọn **Hủy đơn**, ghi lý do. Số hàng quay lại *Chờ lên đơn*.
- **Đóng nhầm:** Quản lý sản xuất bấm **Mở lại đơn**.

## 12. Đơn giá và công nợ nơi gia công

*Ảnh: phần Công nợ nơi gia công.*

Chỉ người có quyền đơn giá của công ty đó mới thấy phần này.

1. Ghi **Đơn giá gia công** (trước thuế) ở bảng sản phẩm của đơn.
2. Mỗi lần nhập thành phẩm, mẫu, dư, máy tính ra một khoản phải trả. Ví dụ đơn giá 1.000 đ, nhập 3.000 gói, thuế 8% thì phải trả 3.240.000 đ.
3. Tới lúc trả tiền, bấm **Tạo yêu cầu thanh toán**: máy điền sẵn các khoản chưa đề nghị. Duyệt và chi làm ở Tài chính.

Số *Còn nợ* chia ba phần: *Đã trả*, *Đang đề nghị*, *Chưa đề nghị*.

- **Đã nhập hàng mà quên đơn giá:** máy nhắc mã nào thiếu; ghi đơn giá vào là khoản nợ tự hiện.
- **Dòng ghi *giữ số*:** khoản đã có đề nghị hoặc đã trả nên máy không tự đổi số khi đơn giá hay số nhập thay đổi về sau.

## 13. Hỏi nhanh khi gặp vướng

| Gặp | Vì sao | Làm gì |
|---|---|---|
| Ô không gõ được | Phiếu đang khóa, hoặc ô không thuộc phần của mình | Đọc câu ở đầu trang; cần sửa thì rút lại hoặc nhờ trả lại |
| Nút *Lưu* mờ | Chưa đổi gì | Không phải làm gì |
| Báo *phiếu vừa có người khác sửa* | Người khác lưu trước mình | Chép lại chỗ cần giữ, bấm **Tải lại**, ghi lại phần của mình |
| *Ngày gửi NCC* chưa mở | Đơn chưa đủ bảy bộ phận duyệt | Xem *Lịch sử phê duyệt* đang chờ ai |
| Báo *Chưa có người duyệt* | Phòng chưa có trưởng phòng, hoặc bộ phận chưa khai người duyệt | Báo quản trị khai người duyệt; người gửi rút lại rồi gửi lại |
| Không thấy nút *Hủy đơn* | Chỉ Quản lý sản xuất hủy được | Nhờ Quản lý sản xuất |
| Không thấy đơn giá | Không có quyền ở công ty của đơn đó | Hỏi quản trị nếu cần cho việc của mình |
| Đơn không tự đổi trạng thái | Có người đặt tay | Bấm **Để máy tự đặt lại** |
| Đã nhận hàng mà *Đã sản xuất* vẫn 0 | Mới ghi *Nhận về kho*, chưa ghi *Nhập thành phẩm* | Thêm lần *Nhập thành phẩm* |
| Mất dòng ở *Chờ lên đơn* | Dòng đã lên đủ số, hoặc phần còn lại đã bị bỏ | Mở yêu cầu xem *Đã lên đơn*, *Đã bỏ, không lên đơn* |

**Chưa có, đừng tìm:** bảng *Vật tư đã xuất* trên đơn (để đợt sau); ERP chưa tự gửi đơn cho nơi gia công, vẫn tải tệp rồi gửi như cũ.
