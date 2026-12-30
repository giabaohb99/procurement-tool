# 14 — ĐƠN HÀNG SẢN XUẤT: LÊN ĐƠN, DUYỆT, GỬI NƠI GIA CÔNG, NHẬN HÀNG

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.3 | 29/12/2026 | NSU209 | Theo màn đã làm và plan điều 59 tới 73: sửa thẳng trên trang đơn, ba ô số lượng, bốn ô nhãn, ngày của nơi gia công ghi được từ lúc nháp, hộp Đổi trạng thái, thẻ Công nợ, đủ trường ở Thông tin chung. Lời hướng dẫn cho người dùng ở [tài liệu 22](22-huong-dan-yeu-cau-va-don-hang-san-xuat.md) | bao-CR-810 |
| 1.2 | 26/12/2026 | NSU209 | Nháp, đã sửa theo rà của Agent 4 và bản mẫu 1.1: đổi nơi gia công thì duyệt lại, *Thêm SP* cho đơn không từ yêu cầu, *Chờ tôi duyệt*, ô lọc, nút làm lại khi vào sổ lỗi | Cấp số khi bắt đầu lập trình |
| 1.1 | 26/12/2026 | NSU209 | Sửa theo plan 0.7 và bản mẫu 1.0: ô *Công ty*, nút *Sửa*, *Đóng đơn* bỏ đặt tay, đơn đã hủy chỉ Quản lý sản xuất đổi, nhắc ba số, cột *HSD còn lại* | |
| 1.0 | 26/12/2026 | NSU209 | Viết lại từ đầu theo hai chứng từ. Màn hình chưa lập trình | |
| 0.4 | 25/12/2026 | chưa giao | Hết dùng: một đơn một mã hàng, một chứng từ. [Bản lưu để tra](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md) | |

Tài liệu đi cặp với [`21` Yêu cầu sản xuất](21-yeu-cau-san-xuat.md). Tên nút, tên ô, tên thẻ lấy đúng theo [bản mẫu màn hình](../plans/261225-yeu-cau-va-don-hang-san-xuat/ban-mau-man-hinh.html) bản 2.7; danh sách trường đầy đủ kèm ai được sửa ở [danh sách trường](../plans/261225-yeu-cau-va-don-hang-san-xuat/danh-sach-truong.md). Lý do và các điều đã chốt nằm ở [plan](../plans/261225-yeu-cau-va-don-hang-san-xuat/plan.md).

## Mục lục

1. [Phần này để làm gì](#1-phần-này-để-làm-gì)
2. [Từ dùng trong tài liệu](#2-từ-dùng-trong-tài-liệu)
3. [Ai làm gì](#3-ai-làm-gì)
4. [Ví dụ đi trọn một đơn](#4-ví-dụ-đi-trọn-một-đơn)
5. [Chuyên viên Sản xuất: lên đơn](#5-chuyên-viên-sản-xuất-lên-đơn)
6. [Tách đơn](#6-tách-đơn)
7. [Các bộ phận duyệt đơn](#7-các-bộ-phận-duyệt-đơn)
8. [Gửi nơi gia công và các ngày mốc](#8-gửi-nơi-gia-công-và-các-ngày-mốc)
9. [Nhập kho nhiều lần](#9-nhập-kho-nhiều-lần)
10. [Trạng thái của đơn](#10-trạng-thái-của-đơn)
11. [Đóng đơn, hủy đơn, mở lại](#11-đóng-đơn-hủy-đơn-mở-lại)
12. [Quản lý sản xuất: theo dõi](#12-quản-lý-sản-xuất-theo-dõi)
13. [Trang chi tiết đơn có gì](#13-trang-chi-tiết-đơn-có-gì)
14. [Phần làm ở lát 2](#14-phần-làm-ở-lát-2)
15. [Cách tính các con số](#15-cách-tính-các-con-số)
16. [Ai thấy gì](#16-ai-thấy-gì)
17. [Danh sách tính năng](#17-danh-sách-tính-năng)
18. [37 tính năng cũ nay ở đâu](#18-37-tính-năng-cũ-nay-ở-đâu)
19. [Điểm còn chờ chốt](#19-điểm-còn-chờ-chốt)

---

## 1. Phần này để làm gì

Đơn hàng sản xuất là đơn phòng Sản xuất gửi cho **một nơi gia công**. Nó thay sheet điều phối đang dùng:

- Một chỗ theo dõi đơn từ lúc lập tới lúc nhận đủ hàng.
- Bảy bộ phận duyệt ngay trên đơn, không điền chung một sheet.
- Số hàng trên đơn lấy từ phiếu kho, nên số trên đơn và số trong kho là **một**.
- Kinh doanh tự xem tiến độ ở [Yêu cầu sản xuất](21-yeu-cau-san-xuat.md), không phải hỏi.

Cách dùng giống Đơn mua hàng: có danh sách, có trạng thái, có duyệt, nhận hàng nhiều lần, có hồ sơ.

**Hai chứng từ nối với nhau thế nào**

- Nối ở từng **dòng**: mỗi dòng của đơn lấy từ một dòng của yêu cầu.
- Một yêu cầu ra được nhiều đơn. Ví dụ mã A làm ở nơi này, mã B làm ở nơi khác.
- Một đơn gom được dòng của nhiều yêu cầu, miễn là cùng nơi gia công.
- Một dòng yêu cầu chia được cho nhiều đơn. Ví dụ cần 5.000 gói, đặt trước 3.000, đợt sau 2.000.
- Lập được đơn **không** từ yêu cầu nào, ví dụ đơn bù.

## 2. Từ dùng trong tài liệu

| Từ | Nghĩa |
|---|---|
| Nơi gia công, NCC | Nhà cung cấp nhận làm hàng. Trên màn hình viết tắt là *NCC* |
| SL đặt | Số hàng cần làm, tính theo gói hoặc chai |
| Mẫu Lab | Số gói làm thêm để gửi kiểm nghiệm |
| Đã SX | Số nơi gia công đã làm xong, còn nằm ở kho của họ hoặc đã chở về |
| Đã nhận về | Số đã chuyển về kho công ty |
| BTP, NL, VTBB | Bán thành phẩm, nguyên liệu, vật tư bao bì |
| NVL | Nguyên vật liệu nói chung, gồm cả nguyên liệu và bao bì |
| BDM | Bảng định mức: làm một gói hàng cần những gì, bao nhiêu |
| QLDL | Bộ phận Quản lý dữ liệu |
| Cấu thành | Mỗi phần nguyên liệu, bao bì do ai lo: bên mình, khách hàng hay nơi gia công |

## 3. Ai làm gì

| Vai | Việc trên Đơn hàng sản xuất |
|---|---|
| **Chuyên viên Sản xuất** | Lên đơn, sửa đơn, tách đơn, gửi duyệt, in, ghi ngày mốc, ghi nhập kho, đính chứng từ, đóng đơn. Giai đoạn này kiêm luôn việc kho của đơn |
| **Quản lý sản xuất** | Là một trong bảy bộ phận duyệt; theo dõi mọi đơn; làm được mọi việc của Chuyên viên trên đơn; **chỉ vai này** đổi người phụ trách, hủy đơn và mở lại đơn đã đóng |
| **Sáu bộ phận duyệt khác**: Pháp lý; Nguyên liệu, BTP; Vật tư bao bì; Giá vốn; Sự cố; QLDL | Ghi thông tin của mình cho từng sản phẩm rồi duyệt |
| **Kinh doanh, Trưởng phòng Kinh doanh** | Không mở màn này. Xem tiến độ trên Yêu cầu sản xuất |

## 4. Ví dụ đi trọn một đơn

Tiếp ví dụ ở tài liệu 21: *YCSX00101* cần 5.000 gói mã A và 3.000 gói mã B, đều 100 gói một thùng.

| Ngày | Ai | Việc | Trạng thái đơn sau đó |
|---|---|---|---|
| 04/01 | Chuyên viên | Lên đơn *DHSX00201*: A 5.000 và 2 mẫu Lab, B 3.000 và 2 mẫu Lab. Bấm *Gửi duyệt* | *Chưa gửi đơn*, đang duyệt 0/7 |
| 05/01 | Pháp lý | Thấy mã B thiếu hồ sơ, để dòng B là *Chưa đủ TT duyệt* | *Bổ sung Pháp lý* |
| 05/01 | Chuyên viên | *Tách đơn*: đưa dòng B sang đơn mới *DHSX00202* | DHSX00201 về *Chưa gửi đơn*; DHSX00202 là *Bổ sung Pháp lý* |
| 05/01 | Pháp lý | Duyệt DHSX00201 | *Chưa gửi đơn*, đang duyệt 1/7. Sáu bộ phận còn lại nhận việc cùng lúc |
| 07/01 | Sáu bộ phận | Duyệt xong, ai trước cũng được | *Chưa gửi đơn*, đủ duyệt |
| 08/01 | Chuyên viên | *In* đơn, gửi nơi gia công, ghi *Ngày gửi NCC* 08/01 | *Chưa có lịch SX*. Cảnh báo *Lưu ý* vì gửi sau 4 ngày |
| 10/01 | Chuyên viên | Ghi *Ngày dự kiến có hàng* 18/01 | *Đã có lịch SX* |
| 18/01 | Chuyên viên | Nơi gia công làm xong 3.000 gói và 2 mẫu. Ghi hai lần: *Nhập thành phẩm* 3.000, *Nhập mẫu* 2 | Vẫn *Đã có lịch SX* |
| 20/01 | Chuyên viên | Xe chở 3.000 gói về. Ghi *Nhận về kho* 3.000 | *Đang nhận hàng* |
| 26/01 | Chuyên viên | Làm nốt 2.000 gói, dư 60. Ghi *Nhập thành phẩm* 2.000, *Nhập dư* 60 | *Đang nhận hàng* |
| 27/01 | Chuyên viên | Ghi *Nhận về kho* 2.000, bấm *Đóng đơn* | *Hoàn thành* |

Các con số của dòng mã A tại từng mốc:

| Mốc | SL đặt | Mẫu Lab | Gửi NCC | Đã SX | Đã nhận về | Còn lại chưa SX |
|---|---|---|---|---|---|---|
| Lúc gửi đơn | 5.000 | 2 | 5.002 | 0 | 0 | 5.002 |
| Sau 18/01 | 5.000 | 2 | 5.002 | 3.002 | 0 | 2.000, *Chưa SX hết* |
| Sau 20/01 | 5.000 | 2 | 5.002 | 3.002 | 3.000 | 2.000, *Chưa SX hết* |
| Sau 27/01 | 5.000 | 2 | 5.002 | 5.062 | 5.000 | 0, *SX vượt* |

Cột cuối thấp nhất là 0. Nhãn *SX vượt* nghĩa là làm **dư**: ở đây 5.062 trừ 5.002, dư 60 gói, vẫn nằm ở kho nơi gia công.

## 5. Chuyên viên Sản xuất: lên đơn

### 5.1 Từ yêu cầu

1. Vào **Sản xuất**, chọn **Đơn hàng sản xuất**, bấm nút **Lên đơn** hoặc thẻ **Chờ lên đơn**. Thẻ này liệt kê mọi dòng yêu cầu đã duyệt còn số chưa lên đơn: Yêu cầu, Mã hàng, Tên hàng, Số yêu cầu, Đã lên đơn, Còn chờ, Ngày cần hàng, Nơi gia công mong muốn. Lọc được theo công ty, nơi gia công mong muốn, mã hàng.
2. **Tick** các dòng đi chung một nơi gia công, bấm **Lên đơn (2 dòng)**.
3. Máy mở trang *Tạo Đơn hàng sản xuất mới*, điền sẵn các dòng và **Công ty** theo yêu cầu. Xem lại công ty, chọn **Nơi gia công**; cả đơn chỉ có một nơi.
4. Chỉnh số lượng từng dòng (mục 5.4), bỏ dòng không cần. Còn thiếu dòng thì bấm **Thêm từ yêu cầu đang chờ** hoặc **Thêm sản phẩm ngoài yêu cầu**; một đơn có cả hai loại dòng được.
5. Bấm **Lưu** để giữ nháp, hoặc **Gửi duyệt** để lưu rồi gửi luôn.

Dưới mỗi dòng lấy từ yêu cầu có một dải chữ nhắc Kinh doanh cần gì: số yêu cầu, còn chờ lên đơn bao nhiêu, nơi gia công đề xuất, loại yêu cầu và những ô Kinh doanh đã ghi.

| Tình huống | Máy làm gì |
|---|---|
| Đặt **ít hơn** số còn chờ, ví dụ còn chờ 5.000 đặt 3.000 | 2.000 còn lại vẫn nằm ở thẻ *Chờ lên đơn* |
| Đặt **nhiều hơn**, ví dụ đặt 5.500 | Vẫn lưu, chỉ nhắc *có dòng đặt vượt số còn chờ của yêu cầu* |
| Chọn nơi khác nơi Kinh doanh đề xuất | Vẫn lưu. Nơi đề xuất dưới dòng thành chữ đỏ; ô *Kiểm tra NCC* ghi *Khác nơi đề xuất* kèm mã hàng. Chọn trùng thì ghi *Đúng nơi đề xuất* |
| Đơn có dòng thuộc yêu cầu của **công ty khác** | Vẫn lưu, chỉ nhắc |

### 5.2 Đơn không từ yêu cầu

Bấm **Đơn không từ yêu cầu**, chọn công ty, nơi gia công, mã hàng, ghi số đặt. Có nhiều mã thì bấm **Thêm sản phẩm ngoài yêu cầu**. Nên ghi lý do vào *Ghi chú đơn*, ví dụ *đơn bù hàng hỏng*. Đơn này không tính vào tiến độ của yêu cầu nào.

### 5.3 Sửa đơn sau khi đã lập

Không có nút *Sửa*: mở đơn ra là sửa được ngay ở những ô đang mở. Ô nhập có khung; số máy tính và ô đang khóa là chữ thường.

| Đơn đang | Sửa được | Lưu thế nào |
|---|---|---|
| *Nháp*, *Bị trả lại*, *Bị từ chối* | Công ty, nơi gia công, ba ô ghi chú, thêm và bỏ dòng, số lượng, đơn giá, chi tiết dòng | Bấm **Lưu** một lần cho cả đơn. Bấm **Gửi duyệt** thì máy lưu trước rồi gửi. Rời trang khi chưa lưu thì máy hỏi |
| Đã gửi duyệt trở đi, chưa đóng | Ba ngày, ba ô ghi chú, số đặt, mẫu Lab, đơn giá, bốn ô nhãn và vật tư, ghi chú của dòng, lần nhập kho | Ô có chữ *Tự lưu* thì rời ô là lưu. Số đặt, mẫu Lab, lần nhập thì bấm **Lưu** trong chi tiết dòng |
| Đã đóng hoặc đã hủy | Ba ô ghi chú | Tự lưu |

Người phụ trách và hai ngày của nơi gia công luôn tự lưu, kể cả lúc đơn còn nháp.

**Đổi nơi gia công hoặc công ty** khi đơn đã có bộ phận duyệt thì **cả bảy bộ phận duyệt lại từ đầu**, vì họ đã duyệt cho một nơi khác. Máy báo ngay lúc chọn. *NCC duyệt nhãn* của các dòng cũng về *Chưa duyệt*. Sửa thứ khác thì giữ kết quả đã duyệt.

**Sửa số đặt** được cả sau khi đã gửi nơi gia công và **không** phải duyệt lại. Máy ghi vào *Lịch sử thao tác*: ai sửa, từ số nào sang số nào. Sửa lúc đơn đang duyệt thì máy báo cho những người đã duyệt.

**Hai người cùng sửa một đơn.** Người lưu sau không đè người lưu trước: máy báo phiếu vừa có người khác sửa, giữ nguyên chữ đang gõ và cho nút **Tải lại**.

### 5.4 Chi tiết một dòng

**Ba ô số lượng tính qua lại**, ví dụ quy cách 48: gõ 10 thùng ra 480 chai; gõ 500 chai ra 10 thùng lẻ 20. Số chai là số gốc máy lưu.

Mở chi tiết dòng để ghi thêm, làm được cả khi đơn chưa lưu. Lúc đó **Ghi vào dòng** chỉ sửa bản đang gõ, vẫn phải bấm **Lưu** của đơn.

| Ô | Ai ghi | Nghĩa |
|---|---|---|
| NCC duyệt nhãn: *Chưa duyệt*, *Đã duyệt* | Vật tư bao bì, Chuyên viên, Quản lý sản xuất | Nơi gia công đã đồng ý nhãn chưa |
| Khảo sát VTBB: *Chưa khảo sát*, *Đã khảo sát* | Như trên | Đã xem nơi gia công có đủ vật tư bao bì chưa |
| Đã dự trù nhãn (mã yêu cầu) | Như trên | Số phiếu đã dự trù nhãn |
| Đã dự trù BTP (mã yêu cầu) | Nguyên liệu, Chuyên viên, Quản lý sản xuất | Số phiếu đã dự trù bán thành phẩm |
| Đơn giá gia công | Người có quyền đơn giá của công ty đó | Trước thuế; dùng để tính công nợ |
| Ghi chú của Sản xuất | Chuyên viên, Quản lý sản xuất | Riêng cho sản phẩm này |

Bốn ô đầu ghi được tới khi đơn đóng hoặc hủy, chỉ để theo dõi, **không chặn** việc gì, và tự hiện sang yêu cầu của Kinh doanh. Bộ phận Vật tư bao bì, Nguyên liệu ghi ngay trong khung duyệt của mình.

### 5.5 Rút lại, nhân bản

- **Rút lại:** người gửi duyệt rút lại được khi **chưa ai duyệt**. Đơn về nháp để sửa rồi gửi lại.
- **Nhân bản:** ra một đơn nháp mới cùng công ty, nơi gia công, mã hàng và số lượng. Đơn mới **không** gắn với yêu cầu cũ, nên số đã lên đơn của yêu cầu không đổi. Người bấm là người phụ trách đơn mới.
- Nhân bản được từng dòng; dòng mới nằm ngay dưới dòng gốc và cũng không gắn yêu cầu.

## 6. Tách đơn

**Dùng khi** một mã bị vướng mà các mã khác đi tiếp được. Không tách thì cả đơn phải chờ.

Nút **Tách đơn** bấm được khi đơn **chưa có Ngày gửi NCC** và có từ **hai dòng**.

1. Bấm **Tách đơn**, tick các dòng cần đưa đi. Phải để lại ít nhất một dòng.
2. Ô **Chuyển sang**: chọn *Đơn mới* hoặc một đơn nháp có sẵn của cùng nơi gia công.
3. Bấm **Tách**. Máy mở đơn vừa nhận dòng.

| Sau khi tách | Đơn gốc | Đơn nhận dòng |
|---|---|---|
| Duyệt | Giữ nguyên các bộ phận đã duyệt | Duyệt lại từ đầu |
| Thông tin bộ phận đã ghi cho dòng | Đi theo dòng | Còn nguyên, không phải gõ lại |
| Yêu cầu gốc | Vẫn gắn | Vẫn gắn; Kinh doanh thấy cả hai đơn |

## 7. Các bộ phận duyệt đơn

### 7.1 Thứ tự

- **Chặng 1:** Pháp lý.
- **Chặng 2:** sáu bộ phận nhận việc **cùng lúc**: Nguyên liệu, BTP; Vật tư bao bì; Giá vốn; Sự cố; QLDL; Quản lý sản xuất. Ai xong trước duyệt trước, không chờ nhau.

Mỗi bộ phận khai là một người đích danh hoặc một nhóm. Khai theo nhóm thì **một người trong nhóm ký là xong**, đơn ghi đúng tên người ký.

### 7.2 Duyệt một đơn

1. Mở đơn bằng một trong ba đường: *Trang cá nhân*, tab *Việc cần làm*; thông báo; hoặc nút lọc **Chờ tôi duyệt** ở danh sách đơn.
2. Tới thẻ **Lịch sử phê duyệt**, bấm ô của bộ phận mình; ô tới lượt ghi *Cần bạn duyệt*.
3. Khung hiện ra liệt kê **từng sản phẩm** của đơn. Chọn kết quả cho từng sản phẩm, ghi các ô của bộ phận. Đơn nhiều sản phẩm thì ghi dòng đầu rồi bấm **Chép sang các dòng còn lại**.
4. Bấm **Lưu và duyệt**. Duyệt là ký một lần cho **cả đơn**.

Có hai việc khác nhau, đừng lẫn: *kết quả cho sản phẩm* là ghi cho từng mã; *duyệt đơn* là ký cho cả đơn. Chưa tới lượt vẫn ghi trước được, bấm **Lưu**; lúc đó kết quả hiện màu xám *Ghi trước: Duyệt*. Ký xong mới thành *Duyệt* màu xanh.

- Sản phẩm chưa chọn kết quả mà bấm *Lưu và duyệt* thì máy ghi *Duyệt*. Riêng Nguyên liệu phải tự chọn tình trạng tồn, thiếu thì máy nhắc.
- Còn ô trống thì máy hỏi trước khi duyệt, vì duyệt xong phần của bộ phận bị **khóa**.
- Sau khi khóa, Nguyên liệu và Vật tư bao bì **vẫn sửa được hai ngày đủ** và các ô nhãn, dự trù của mình; có ghi lịch sử.
- Duyệt mà còn sản phẩm chưa đạt thì máy **nhắc**, không chặn.

### 7.3 Mỗi bộ phận ghi gì cho từng sản phẩm

| Bộ phận | Kết quả cho sản phẩm | Các ô |
|---|---|---|
| **Pháp lý** | Duyệt, Chưa đủ TT duyệt, Hủy | Ngày sản xuất in trên bao bì; Đơn vị sản xuất trên nhãn; Đơn vị NCC bán hàng; Công ty nhận hóa đơn; Công ty cấu thành; Dòng hóa đơn; Rủi ro phải chấp nhận; Ghi chú |
| **Nguyên liệu, BTP** | *Tình trạng tồn*: Đủ tồn, Chuyển kho, Mua, Tồn NCC, Chờ phối BTP | Ngày đủ (nội bộ; thuế); Mã định mức (nội bộ; thuế); bán thành phẩm: ngày sản xuất, công thức, màu; năm ô cấu thành; Ghi chú |
| **Vật tư bao bì** | Như Pháp lý | Ngày đủ (nội bộ; thuế); Mã định mức (nội bộ; thuế); năm ô vật tư: Chai (xô, can), Nắp, Nhãn (túi), NDT, Thùng; năm ô cấu thành; Ghi chú |
| **Giá vốn** | Như Pháp lý | Ghi chú |
| **Sự cố** | Như Pháp lý | Mẫu Lab; Sự cố có liên quan; Ghi chú |
| **QLDL** | Như Pháp lý | Mã số chính sách giá; Hóa đơn lấy từ NCC; Ghi chú |
| **Quản lý sản xuất** | Như Pháp lý | Ghi chú |

- **Năm ô cấu thành:** nội bộ có ba (bên mình, khách hàng, NCC), thuế có hai (bên mình, NCC). Ví dụ nội bộ: bên mình ghi *Chai, nhãn, thùng*; thuế: bên mình ghi *Chai, nhãn*, NCC ghi *Thùng*.
- **Năm ô vật tư** của Vật tư bao bì đi vào năm cột cuối của bản in gửi nơi gia công.
- Ô công ty, đơn vị, mã định mức chọn từ danh mục có gõ tìm; tên chưa có trong danh mục vẫn gõ tay được.
- Với **Nguyên liệu, BTP**, sản phẩm được coi là đạt khi ở *Đủ tồn* hoặc *Tồn NCC*. Các bộ phận khác, đạt là *Duyệt*.
- *Mẫu Lab* của Sự cố chính là *Mẫu Lab* của dòng, sửa ở đâu cũng là một số.

### 7.4 Trả lại và Từ chối khác nhau ở đâu

| | **Trả lại** | **Từ chối** |
|---|---|---|
| Dùng khi | Đơn đúng hướng, cần sửa hoặc bổ sung | Đơn sai từ gốc |
| Lý do | Bắt buộc | Bắt buộc |
| Chuyên viên sửa nếu cần, rồi *Gửi duyệt lại* thì | Chỉ bộ phận **chưa duyệt** phải duyệt. Có đổi nơi gia công hoặc công ty thì cả bảy | **Cả bảy** bộ phận duyệt lại từ đầu |

**Ví dụ.** Pháp lý, Nguyên liệu đã duyệt, Giá vốn *trả lại*. Gửi lại thì còn năm bộ phận phải duyệt: Giá vốn và bốn bộ phận chưa kịp duyệt. Nếu Giá vốn *từ chối* thì gửi lại phải qua đủ bảy, bắt đầu từ Pháp lý.

### 7.5 Đang chờ ai

Thẻ *Lịch sử phê duyệt* có bảy ô, mỗi ô ghi một trong năm chữ: *Chưa tới lượt*, *Chờ duyệt*, *Đã duyệt*, *Trả lại*, *Từ chối*, kèm ngày và người ký. Dòng đầu thẻ ghi *Đã duyệt 2/7, đang chờ* kèm tên các bộ phận chưa duyệt. Bấm *Diễn biến duyệt* để xem từng lượt gửi, trả lại.

## 8. Gửi nơi gia công và các ngày mốc

1. Đơn đủ duyệt thì bấm **In**. Khung in ghi rõ mẫu đang dùng; bấm **Tải tệp Excel** để gửi, hoặc **In** ra giấy.
2. Ghi ba ngày ở thẻ *Thông tin chung*, hoặc ngay trên dòng thời gian trong chi tiết dòng. Bấm vào ô là ra lịch, hoặc gõ dd/mm/yyyy; ghi xong máy lưu ngay. Ba ngày dùng chung cho cả đơn và tự hiện sang yêu cầu của Kinh doanh. Gõ thiếu năm thì máy lấy năm gần hôm nay nhất, ví dụ ngày 28/12/2026 gõ 05/01 thì ra 05/01/2027.

| Ô ngày | Mở khi | Ghi xong đơn sang |
|---|---|---|
| Ngày gửi NCC | Đơn đủ duyệt | *Chưa có lịch SX* |
| Ngày NCC đủ NVL | Bất cứ lúc nào, đơn chưa đóng | Không đổi |
| Ngày dự kiến có hàng | Bất cứ lúc nào, đơn chưa đóng | *Đã có lịch SX*, khi đã có *Ngày gửi NCC* |

Ghi hai ngày sau khi chưa có *Ngày gửi NCC* thì máy nhắc, không chặn, và trạng thái **chưa đổi**. Ví dụ đơn nháp ghi dự kiến 20/01 vẫn là *Nháp*; đủ duyệt rồi ghi ngày gửi 05/01 thì máy sang thẳng *Đã có lịch SX*. Dưới *Ngày dự kiến có hàng* có chữ *Sớm 5 ngày*, *Đúng hẹn* hoặc *Muộn 4 ngày* so với ngày Kinh doanh cần.

Nơi gia công đổi hẹn thì sửa lại ngày và ghi lý do vào ô **Biến động kế hoạch**. Xóa ngày thì trạng thái tự lùi lại. Xóa *Ngày gửi NCC* khi còn *Ngày dự kiến có hàng* thì máy hỏi: *Xóa cả hai*, *Chỉ xóa ngày gửi* hoặc *Thôi*.

**Cảnh báo gửi đơn trễ.** Đếm từ ngày lập đơn tới *Ngày gửi NCC*; chưa gửi thì đếm tới hôm nay, tính cả ngày nghỉ.

| Số ngày | Cảnh báo |
|---|---|
| Tới 3 ngày | Không |
| 4 hoặc 5 ngày | **Lưu ý** |
| Từ 6 ngày | **Trễ đơn** |

Hai ngưỡng 3 và 5 đặt ở cấu hình. Đơn *Hủy đơn* và *Hoàn thành* không cảnh báo nữa.

**Bản in đơn mặc định** có 18 cột theo sheet của phòng: Mã sản phẩm, Tên sản phẩm, Tên pháp lý, Công thức, Màu BTP, ĐVT, Quy cách thùng, Số lượng (thùng), Số lượng thành phẩm kể cả mẫu, Ngày yêu cầu sẵn kho, Ghi chú, Cấu thành nội bộ, Cấu thành thuế, và năm cột VTBB (Chai/Xô/Can, Nắp, Nhãn/Túi, NDT, Thùng).

## 9. Nhập kho nhiều lần

### 9.1 Ghi ở đâu

Mở chi tiết của dòng ở thẻ *Sản phẩm*. Trong đó có bảng **Nhập kho nhiều lần**, dưới các số và ngày của dòng.

Thẻ *Nhập kho* ngoài trang chỉ gom lại để **xem**; bấm một dòng ở đó cũng mở đúng khung này.

### 9.2 Năm loại

| Bấm nút | Khi nào | Hàng đi từ đâu tới đâu | Ảnh hưởng số |
|---|---|---|---|
| **Nhập thành phẩm** | Nơi gia công báo làm xong | Vào kho tại nơi gia công | Tăng *Đã SX* |
| **Nhập mẫu** | Có gói mẫu để gửi Lab | Vào kho tại nơi gia công | Tăng *Đã SX* |
| **Nhập dư** | Làm nhiều hơn số đặt | Vào kho tại nơi gia công | Tăng *Đã SX* |
| **Nhận về kho** | Xe chở hàng về | Từ kho nơi gia công về kho công ty | Tăng *Đã nhận về* |
| **Trả hàng** | Trả lại nơi gia công | Từ kho công ty về kho nơi gia công | Giảm *Đã nhận về* |

Hàng về tới công ty thì phải ghi **hai** lần khác nhau: *Nhập thành phẩm* lúc làm xong, *Nhận về kho* lúc xe chở về. Chỉ ghi lần sau thì *Đã SX* không tăng.

### 9.3 Gõ như Excel

1. Bấm một trong năm nút, máy thêm một dòng mới ở bảng.
2. Gõ thẳng vào ô, qua ô khác không phải bấm gì.
3. Sửa lần đã ghi thì gõ đè. Bỏ một lần thì bấm nút dấu nhân cuối dòng. Dòng mới gõ thì mất hẳn; dòng đã có phiếu thì gạch đi, đổi ý bấm **Bỏ hủy**.

| Kiểu ô | Cột |
|---|---|
| Ô ngày | Ngày, Ngày sản xuất, Ngày hóa đơn, Ngày gửi mẫu Lab, Ngày Lab phản hồi |
| Ô số | SL (chai, gói) |
| Ô chữ | Mã lô, Số hóa đơn, Mã yêu cầu test Lab, Biển số, Tài xế, Ghi chú |
| Ô chọn | Loại (chỉ chọn được ở dòng mới); Kết quả Lab: Đạt, Không đạt; Phương án khi không đạt: Chưa có, Đã có phương án |
| Máy tính, không gõ | Số phiếu, Kho xuất, Kho nhận, SL (thùng), Hạn sử dụng, HSD còn lại (ngày), Sổ kho |

*Hạn sử dụng* bằng ngày sản xuất cộng hạn dùng của mã. Ví dụ sản xuất 17/01/2027, hạn dùng 24 tháng thì hết hạn 17/01/2029. *HSD còn lại (ngày)* đếm từ hôm nay tới ngày đó. *SL (thùng)* của 3.060 gói ghi *30 lẻ 60*.

### 9.4 Lúc nào phiếu kho mới được tạo

**Đang gõ thì chưa có phiếu kho nào.** Khi bấm **Lưu**, **Đóng** hoặc bấm ra ngoài mà có thay đổi, máy hỏi một lần:

> Xác nhận tạo và cập nhật phiếu kho?
> 2 lần nhập mới: máy tạo 2 phiếu kho. 1 lần nhập có sửa: máy cập nhật 1 phiếu kho.

| Chọn | Kết quả |
|---|---|
| **Xác nhận** | Máy lập phiếu kho, cộng số lên đơn và lên yêu cầu |
| **Nhập tiếp** | Quay lại bảng, chưa lưu gì |
| **Đóng, không lưu** | Bỏ hết những gì vừa gõ |

Dòng mới chưa có số lượng thì bị bỏ qua, máy báo trước. Chỉ đổi *SL đặt* hoặc *SL mẫu Lab*, không đụng lần nhập nào, thì máy hỏi *Lưu thay đổi của dòng?* và không nhắc tới phiếu kho.

Cột **Sổ kho** cho biết từng lần đang ở đâu: *Chưa tạo phiếu*, *Có sửa, chờ cập nhật*, *Sẽ hủy phiếu*, *Đã vào sổ*. Phiếu không vào sổ được, ví dụ kỳ kho đã khóa, thì lần đó báo lỗi kèm lý do ngay tại cột này và **chưa** được cộng vào số của đơn. Xử lý xong nguyên nhân thì bấm nút làm lại ở dòng đó, không phải gõ lại.

*Cập nhật* phiếu là cách nói cho dễ hiểu. Phiếu đã vào sổ không sửa đè được, nên trong kho có thể thấy phiếu cũ bị hủy và một phiếu mới thay vào.

**Lưu nhiều lần nhập một lượt.** Từ bốn lần trở lên thì máy lưu hết trước rồi vào sổ lần lượt, hiện *Đang ghi sổ 5/20*. Đóng giữa chừng không mất gì: mở lại bấm **Ghi sổ tiếp**. Số trên đơn chỉ tính lần đã vào sổ.

**Máy chỉ nhắc, không chặn:** ghi lần nhập khi đơn chưa đủ duyệt hoặc chưa có ngày gửi; nhận về nhiều hơn số đã sản xuất; ngày sản xuất, ngày hóa đơn sau hôm nay; Lab phản hồi trước ngày gửi mẫu.

### 9.5 Hóa đơn và Lab

- **Số hóa đơn** ghi ngay trên lần nhập có hóa đơn. Hóa đơn về sau thì mở lại lần nhập và điền thêm. Dòng đơn cho biết *SL xuất HĐ NCC* và *SL đã nhận HĐ, chưa nhận về*.
- **Lab:** ghi ngày gửi mẫu; có kết quả thì ghi ngày phản hồi và *Đạt* hoặc *Không đạt*. Không đạt thì chuyển trạng thái đơn sang *Chờ phương án* bằng tay; xử lý xong chọn *Đã có phương án*.

## 10. Trạng thái của đơn

Có 18 trạng thái, giữ đúng chữ trên sheet *ĐIỀU PHỐI*.

### 10.1 Sáu trạng thái máy tự đặt

Máy xét từ trên xuống, đúng dòng nào trước thì lấy dòng đó.

| # | Trạng thái | Khi |
|---|---|---|
| 1 | **Hoàn thành** | Đã bấm *Đóng đơn* |
| 2 | **Đang nhận hàng** | Đã có hàng nhận về, chưa đóng đơn |
| 3 | **Đã có lịch SX** | Có cả *Ngày gửi NCC* và *Ngày dự kiến có hàng* |
| 4 | **Chưa có lịch SX** | Có *Ngày gửi NCC* |
| 5 | **Bổ sung Pháp lý** | Chưa gửi đơn, Pháp lý để một dòng ở *Chưa đủ TT duyệt* |
| 6 | **Chưa gửi đơn** | Các trường hợp còn lại. Kèm chữ nhỏ: *nháp*, *đang duyệt 3/7*, *đủ duyệt*, *bị trả lại*, *bị từ chối* |

### 10.2 Mười hai trạng thái đổi tay

| Trạng thái | Chọn khi |
|---|---|
| Hủy đơn | Bỏ hẳn đơn. **Chỉ Quản lý sản xuất** chọn được |
| Tạm ngưng | Dừng một thời gian |
| Kiểm tra nhãn | Đang soát lại nội dung nhãn |
| Chờ Ký BB nhãn | Chờ hai bên ký biên bản nhãn |
| TP lẻ tồn kho NCC | Còn hàng lẻ ở kho nơi gia công |
| Chờ nhập kho NL/BTP | Nguyên liệu hoặc bán thành phẩm chưa tới nơi gia công |
| Thành phẩm dở dang | Nơi gia công mới làm được một phần |
| Hàng sẵn kho | Làm đủ, chờ xe |
| Đã lấy hàng, chờ kq test ngoại dạng | Hàng đã về, Lab chưa trả kết quả |
| Chờ phương án | Lab báo không đạt, chưa biết xử lý sao |
| Chờ lấy hoá đơn | Nhận đủ hàng, chưa có hóa đơn |
| Đủ điều kiện giao hàng | Nhận đủ, Lab đạt |

Khi phòng có đủ thông tin để viết luật thì từng trạng thái sẽ được chuyển sang máy tự đặt.

### 10.3 Đổi tay thế nào

Bấm vào **nhãn trạng thái** cạnh số đơn, chọn trạng thái, bấm **Lưu**.

- Lựa chọn đầu là **Để máy tự đặt**, ghi rõ máy đang tính ra trạng thái nào.
- Trạng thái chọn tay chia ba nhóm: *Đang vướng*, *Đang làm ở nơi gia công*, *Hàng đã về*. Lúc đầu chỉ hiện trạng thái hợp với đơn; bấm *Xem thêm* thì hiện hết và vẫn chọn được.
- **Lý do** bắt buộc với *Tạm ngưng*, *Chờ phương án* và khi hủy đơn; còn lại không bắt buộc.
- **Hủy đơn** là nút riêng, chỉ Quản lý sản xuất thấy.

Từ lúc đặt tay máy **không tự đổi nữa**, kể cả khi có thêm phiếu kho. Đầu trang ghi ai đặt, ngày nào, lý do gì. Tiến độ sang bước khác thì máy nhắc *Đơn đã sang bước ...*. Hết lý do thì bấm **Để máy tự đặt lại**.

**Ví dụ.** Đơn đang *Đã có lịch SX*, nơi gia công bảo trì máy nên đổi tay sang *Tạm ngưng*. Tuần sau hàng về 3.000 gói, đơn vẫn ghi *Tạm ngưng* kèm câu nhắc đơn đã sang bước *Đang nhận hàng*. Bấm *Để máy tự đặt lại* thì đơn sang *Đang nhận hàng*.

Đơn đã *Hủy đơn* thì chỉ Quản lý sản xuất đổi được trạng thái. Muốn kết thúc đơn thì dùng nút **Đóng đơn**; *Hoàn thành* không chọn tay được.

## 11. Đóng đơn, hủy đơn, mở lại

| Việc | Ai | Khi nào | Kết quả |
|---|---|---|---|
| **Đóng đơn**, nhận đủ | Chuyên viên, Quản lý sản xuất | Mọi dòng đã nhận về bằng hoặc hơn SL đặt | Đóng ngay, đơn *Hoàn thành* |
| **Đóng đơn**, nhận thiếu | Chuyên viên, Quản lý sản xuất | Đã nhận về một phần | Phải ghi lý do; lý do hiện ở đầu đơn |
| **Mở lại đơn** | Quản lý sản xuất | Đơn đã đóng | Đơn chạy tiếp, trạng thái máy tự tính lại |
| **Hủy đơn** | Quản lý sản xuất | Bất cứ lúc nào. Đã có lần nhập vào sổ thì máy cảnh báo, không chặn | Bấm nhãn trạng thái, chọn *Hủy đơn*, ghi lý do. Đơn vẫn còn để tra |

- Đơn đang đặt tay mà bấm *Đóng đơn* thì máy bỏ đặt tay, đơn thành *Hoàn thành*.
- Đóng khi nhận thiếu thì **phần thiếu quay lại *Chờ lên đơn***. Ví dụ đặt 2.100, nhận 500 rồi đóng: 1.600 chờ lên đơn lại. Không cần nữa thì Quản lý sản xuất bấm **Bỏ phần còn lại** ở thẻ *Chờ lên đơn*, ghi lý do; đổi ý thì **Hoàn lại**.
- Nút *Đóng đơn* chưa hiện khi chưa nhận về gói nào. Đơn dừng lúc chưa có hàng thì là **hủy**.
- Đủ hay thiếu xét theo **SL đặt**, không tính mẫu Lab. Ví dụ đặt 5.000 và 2 mẫu, nhận về 5.000 là đủ.
- Lúc đóng, máy so ba số: đã sản xuất, có hóa đơn, đã nhận về. Chưa khớp thì máy **nhắc** kèm ba số, vẫn cho đóng. Ví dụ ở mục 4: đã sản xuất 5.062, đã nhận về 5.000 thì bị nhắc, vì 2 gói mẫu và 60 gói dư chưa về.
- Đơn bị hủy thì phần **chưa nhận** quay lại thẻ *Chờ lên đơn* để đặt lại; số đã nhận về vẫn tính cho yêu cầu. Phiếu kho đã ghi thì vẫn còn. Đơn đã nhận về một phần thì nên **đóng** kèm lý do thay vì hủy.

## 12. Quản lý sản xuất: theo dõi

**Màn Đơn hàng sản xuất, thẻ Danh sách đơn**

| Ô lọc | Trả lời câu hỏi |
|---|---|
| *Tìm số đơn, mã hàng, nơi gia công...* | Đơn nào làm mã này |
| **Đang duyệt** | Đơn nào đang kẹt ở duyệt |
| **Chờ tôi duyệt** | Đơn nào đang chờ chính người đang xem |
| **Đặt tay** | Đơn nào máy đang không tự đổi trạng thái |
| *Tất cả trạng thái* | Ô chọn, mỗi trạng thái kèm số đơn |
| *Tất cả nơi gia công* | Nơi này đang giữ những đơn nào |
| *Tất cả cảnh báo* | Đơn nào *Lưu ý*, *Trễ đơn* |
| Người phụ trách, Khoảng ngày đơn | Chuyên viên nào đang giữ đơn nào, trong tháng nào |

Các ô lọc dùng chung được với nhau. Bấm tên cột *Số đơn*, *Ngày đơn*, *Gửi NCC* hoặc *Dự kiến có hàng* để sắp xếp. *Chờ tôi duyệt* và hai ô ở dòng cuối bảng chưa vẽ trên bản mẫu.

Cột: Số đơn, Ngày đơn, Nơi gia công, Sản phẩm, Trạng thái, Cảnh báo, Gửi NCC, Dự kiến có hàng, Đặt, Đã SX, Đã nhận, Người phụ trách. Bấm dòng để mở đơn; **Xuất Excel** tải đúng các dòng đang lọc.

Muốn xem từng lần nhập kho thì dùng màn *Tiến độ sản xuất* ở mục 14.6.

## 13. Trang chi tiết đơn có gì

Chín thẻ xếp dọc, mở sẵn hết, mỗi thẻ tải riêng.

| Thẻ | Nội dung | Lát |
|---|---|---|
| 1. **Thông tin chung** | Ô nhập: Công ty, Nơi gia công, Người phụ trách, ba ngày, ba ghi chú. Chỉ xem: nguồn của đơn và phần theo dõi. Đủ trường ở mọi trạng thái, trống thì ghi rõ chưa có gì | 1 |
| 2. **Sản phẩm** | Đơn nháp: ô gõ thẳng thùng, quy cách, chai, mẫu Lab, đơn giá. Đã gửi: Số đặt, Yêu cầu sẵn kho, Đơn giá gia công, Tạm tính, Đã SX, Có hóa đơn, Đã nhận về, Còn lại chưa SX. Hai cột tiền chỉ người có quyền đơn giá thấy | 1 |
| 3. **Lịch sử phê duyệt** | Bảy ô bộ phận, bấm để mở khung, và *Diễn biến duyệt* | 1 |
| 4. **Nhập kho** | Mọi lần nhập của mọi dòng, chỉ xem. Nút *Danh sách nhận hàng* thuộc lát 2 | 1 |
| 5. **Vật tư đã xuất** | Xem mục 14.4 | 2 |
| 6. **Công nợ nơi gia công** | Xem mục 14.5 | 2 |
| 7. **Chứng từ & Tài liệu đính kèm** | Tệp theo mục: Đơn gửi nơi gia công, Hóa đơn, Biên bản giao nhận, Phiếu nhập kho, Mockup, Khác. Bấm *Upload chứng từ* hoặc kéo thả | 1 |
| 8. **Trao đổi** | Hỏi đáp về đơn | 1 |
| 9. **Lịch sử thao tác** | Ai làm gì, lúc nào | 1 |

Mã đơn và trạng thái chỉ nằm ở đầu trang. Ngay dưới là các câu **cần chú ý**, chỉ hiện khi có việc: gửi trễ, khác nơi đề xuất, có hóa đơn mà hàng chưa về, trạng thái đặt tay đã cũ.

Các ô máy tự tính ở *Thông tin chung*:

| Ô | Lấy từ |
|---|---|
| Thương hiệu, Người lập yêu cầu, Yêu cầu sẵn kho | Các yêu cầu của đơn. *Yêu cầu sẵn kho* lấy ngày sớm nhất trong các dòng |
| Ngày đủ duyệt 7 bộ phận | Ngày bộ phận cuối cùng duyệt |
| Ngày đủ NVL theo bộ phận | Ngày muộn nhất trong các *Ngày đủ, nội bộ* mà Nguyên liệu và Vật tư bao bì ghi. Còn thiếu một ngày thì ghi *Bộ phận chưa ghi đủ* |
| Số ngày gửi đơn NCC | Từ ngày lập đơn tới ngày gửi, kèm nhãn *Lưu ý*, *Trễ đơn* |
| NCC nhập kho gần nhất | Ngày của lần nhập thành phẩm, mẫu hoặc dư gần nhất |
| Nhận hàng về gần nhất | Ngày nhận về kho công ty gần nhất, kèm số đã nhận trên số đặt |
| Kiểm tra NCC | *Đúng nơi đề xuất*, *Khác nơi đề xuất* kèm mã hàng, hoặc *Không có nơi đề xuất* |
| Có hóa đơn chưa nhận về | Số có hóa đơn trừ số đã nhận về, thấp nhất là 0 |
| Thuế suất nơi gia công | Hồ sơ nơi gia công; chỉ người xem được đơn giá thấy |

## 14. Phần làm ở lát 2

### 14.1 Mẫu in riêng từng nơi gia công

Màn **Mẫu in nơi gia công**: bấm một nơi, tải tệp Excel riêng và chọn cột hiện ra. Nơi nào chưa có mẫu riêng thì dùng mẫu mặc định 18 cột. Bấm *Dùng mẫu mặc định* để bỏ mẫu riêng.

### 14.2 Danh sách hàng hóa cần nhận

Nút **Danh sách nhận hàng** ở thẻ *Nhập kho*. Liệt kê hàng còn ở kho nơi gia công để đưa tài xế: STT, Mã HH, Tên sản phẩm, Tên pháp lý, ĐVT, Số lượng thùng, Số lượng lẻ, Tổng thành phẩm, Ngày sản xuất, Ghi chú.

Số cần nhận bằng nhập thành phẩm cộng nhập dư, trừ đã nhận về. Hàng mẫu không tính. Ví dụ ngày 26/01: 5.000 + 60 - 3.000 = 2.060 gói, tức 20 thùng và 60 gói lẻ.

### 14.3 Tải bộ hồ sơ

Nút **Tải bộ hồ sơ (.zip)** ở thẻ chứng từ: một tệp nén gồm tệp của đơn, của yêu cầu và của phiếu kho, chia thư mục theo nguồn.

### 14.4 Vật tư đã xuất (chưa làm, để đợt sau)

Nút **Lập phiếu yêu cầu xuất kho**: mã có định mức thì máy điền sẵn vật tư, chưa có thì tự thêm dòng. Thẻ gom theo ba nhóm: Vật tư bao bì, Nguyên liệu, Bán thành phẩm. Không bắt buộc ghi.

### 14.5 Công nợ nơi gia công

Mức cơ bản: dòng nào có **Đơn giá gia công** thì mỗi lần *Nhập thành phẩm*, *Nhập mẫu*, *Nhập dư* sinh một khoản phải trả bằng số nhập nhân đơn giá. Hàng mẫu và hàng dư **có tính tiền**: đơn giá minh họa 1.000 đ, nhập 3.000 gói thành phẩm, 2 gói mẫu, 60 gói dư thì phải trả 3.062.000 đ. Không ghi đơn giá thì không sinh gì.

Đơn giá ghi ở bảng *Sản phẩm*. Nơi gia công có thuế suất thì khoản phải trả cộng thêm thuế.

Thẻ hiện số **Còn nợ** trên tổng phải trả, chia ba phần không chồng nhau: **Đã trả**, **Đang đề nghị** (có yêu cầu thanh toán, chưa chi), **Chưa đề nghị**. Ví dụ đơn giá minh họa 1.000 đ, không thuế, đã nhập 3.000 gói, đã chi 2.000.000 đ, đang đề nghị 600.000 đ: tổng phải trả 3.000.000 đ, đã trả 2.000.000 đ, đang đề nghị 600.000 đ, chưa đề nghị 400.000 đ, còn nợ 1.000.000 đ.

Bên dưới, mỗi lần nhập là một khoản: ngày nhập, số hóa đơn, sản phẩm, số nhập nhân đơn giá, trước thuế, thuế, thành tiền, tình trạng thanh toán. Chưa có khoản nào thì không có thẻ; đã nhập hàng mà chưa có đơn giá thì thẻ nhắc.

Khoản đã có đề nghị hoặc đã trả thì **giữ nguyên số** khi đơn giá hay số nhập đổi về sau, và ghi *giữ số*.

Nút **Tạo yêu cầu thanh toán** mở phiếu của phần Tài chính, điền sẵn nơi gia công và đơn. Duyệt và chi vẫn làm ở Tài chính.

### 14.6 Màn Tiến độ sản xuất

Dựng như màn *Tiến độ đơn mua hàng*: mỗi dòng là **một lần nhập kho**; dòng đơn chưa nhập lần nào vẫn có một dòng. Cột mã đơn đứng yên khi kéo ngang.

Lọc theo công ty, nơi gia công, tiến độ, tình trạng nhận (*Chưa nhận*, *Nhận một phần*, *Nhận đủ*), khoảng ngày theo ngày đơn hoặc ngày phiếu. Bấm tên cột để sắp xếp. **Xuất Excel** tải đúng các dòng đang lọc.

Một đơn nhập ba lần chiếm ba dòng, nên **không cộng dồn** cột *SL đặt* trên tệp Excel.

## 15. Cách tính các con số

Mọi số dưới đây tính cho một dòng đơn, đơn vị gói hoặc chai. Người dùng chỉ gõ số đặt và mẫu Lab; còn lại máy cộng từ phiếu kho đã vào sổ. Hủy phiếu thì số tự lùi.

| Số trên màn hình | Cách tính |
|---|---|
| SL gửi NCC | SL đặt + mẫu Lab |
| SL NCC thực sản xuất (Đã SX) | Nhập thành phẩm + nhập mẫu + nhập dư |
| SL xuất HĐ NCC | Như trên, chỉ lấy lần nhập có số hóa đơn |
| SL đã nhận về | Nhận về kho - trả hàng |
| SL còn lại chưa sản xuất | SL gửi - đã sản xuất, thấp nhất là 0. Còn: *Chưa SX hết*. Vừa hết: *SX đủ*. Làm quá: *SX vượt* |
| SL đã nhận HĐ, chưa nhận về | SL có hóa đơn - đã nhận về, thấp nhất là 0 |

**Ví dụ trả hàng.** Đã nhận về 5.000, trả lại 100 gói rách: đã nhận về còn 4.900. Đã sản xuất giữ nguyên.

## 16. Ai thấy gì

| Phần | Chuyên viên Sản xuất | Quản lý sản xuất | Bộ phận duyệt | Kinh doanh |
|---|---|---|---|---|
| Danh sách và chi tiết đơn | Lập, sửa, tách, in, ghi ngày, đổi trạng thái | Như Chuyên viên, thêm đổi người phụ trách | Xem | Không mở |
| Số đặt, nhập kho trong chi tiết dòng | Ghi | Ghi | Xem; Sự cố sửa mẫu Lab lúc đang duyệt; Vật tư bao bì, Nguyên liệu ghi ô nhãn, dự trù của mình | Xem số trên yêu cầu |
| Thông tin bảy bộ phận | Xem | Xem; ghi phần của mình | Ghi phần của mình, xem phần khác | Không thấy |
| Đóng đơn | Có | Có | Không | Không |
| Hủy đơn, mở lại đơn | Không | Có | Không | Không |
| Đơn giá gia công, công nợ | Theo quyền riêng | Theo quyền riêng | Theo quyền riêng | Không thấy |

Quyền đơn giá xét theo **công ty của đơn**: có quyền ở công ty này không có nghĩa là thấy giá đơn của công ty khác.

## 17. Danh sách tính năng

Mã *T* là mã trong [điều kiện nghiệm thu](../plans/261225-yeu-cau-va-don-hang-san-xuat/dieu-kien-nghiem-thu.md#4-điều-kiện-xong). T01 tới T07 ở [tài liệu 21](21-yeu-cau-san-xuat.md#12-danh-sách-tính-năng).

| Mã | Tính năng | Lát | Mục |
|---|---|---|---|
| T08, T09, T10 | Thẻ Chờ lên đơn; lên đơn từ nhiều dòng; đặt vượt thì nhắc | 1 | 5.1 |
| T11 | Đơn không từ yêu cầu | 1 | 5.2 |
| T12, T15 | Pháp lý trước, sáu bộ phận cùng lúc; duyệt theo nhóm | 1 | 7.1 |
| T13 | Ghi thông tin từng sản phẩm rồi Lưu và duyệt; duyệt xong thì khóa | 1 | 7.2, 7.3 |
| T14 | Trả lại, Từ chối | 1 | 7.4 |
| T16 | Tách đơn | 1 | 6 |
| T17, T21 | Ngày gửi mở khi đủ duyệt; cảnh báo trễ | 1 | 8 |
| T18, T19, T20 | Sáu trạng thái tự đặt; đổi tay; hủy đơn chỉ Quản lý sản xuất | 1 | 10, 11 |
| T22 | Sửa số đặt sau khi đã gửi | 1 | 5.3 |
| Chưa có mã | Sửa thẳng khi đơn nháp, bị trả lại, bị từ chối; đổi nơi gia công thì duyệt lại; bốn ô nhãn, dự trù; hai người cùng sửa | 1 | 5.3, 5.4 |
| T23, T24, T25, T26 | Nhập kho nhiều lần, hỏi xác nhận, số tự cộng, Lab và hóa đơn | 1 | 9, 15 |
| T27 | Đóng đơn, mở lại | 1 | 11 |
| T28, T29, T31 | Đính tệp, trao đổi, lịch sử; lọc và xuất Excel; mỗi thẻ tải riêng | 1 | 12, 13 |
| T30 | In đơn theo mẫu mặc định | 1 | 8 |
| T32 tới T37 | Mẫu in riêng, danh sách cần nhận, bộ hồ sơ, vật tư, công nợ, tiến độ | 2 | 14 |

## 18. 37 tính năng cũ nay ở đâu

Bản 0.4 liệt kê 37 tính năng SX-DH rút từ sheet của phòng. Bảng này để không bỏ sót; mô tả đầy đủ từng mã ở [bản lưu, mục 6](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md#6-danh-sách-tính-năng).

| Tính năng cũ | Nay |
|---|---|
| SX-DH-01 đơn đặt hàng, 03 tiếp nhận | Tách thành Yêu cầu sản xuất (Kinh doanh) và Đơn hàng sản xuất (phòng Sản xuất) |
| SX-DH-02 mã đơn | Máy cấp *YCSX*, *DHSX* kèm năm chữ số; không theo quy tắc mã ngày 07/12 |
| SX-DH-04 số lượng gửi | Số đặt cộng mẫu Lab. Khuyến mãi bằng hàng, dư phòng chưa có ô riêng |
| SX-DH-05 chặn mã không đủ điều kiện | Chỉ ghi nhận trạng thái duyệt nhãn, khảo sát; không chặn |
| SX-DH-06 nơi gia công đề xuất và thực tế | Có ô *Kiểm tra NCC*. Chưa cảnh báo mã ngoài nhóm được phép làm |
| SX-DH-08 tới 14 bảy khối duyệt | Mục 7. Quản lý sản xuất duyệt cùng lúc với năm bộ phận khác, không còn duyệt cuối |
| SX-DH-15 nhật ký phê duyệt | Thẻ *Lịch sử phê duyệt* và *Lịch sử thao tác* |
| SX-DH-16 phiếu gửi đơn | Mục 8, mục 14.1 |
| SX-DH-18 trạng thái | Giữ 18 trạng thái của sheet, bỏ đề xuất gom chín |
| SX-DH-19 cảnh báo, 21 ngày hẹn | Mục 8. Chưa có nhắc hỏi tiến độ sau 2 ngày làm việc |
| SX-DH-23 có hàng theo lần, 24 thiếu dư, 27 mẫu Lab | Mục 9, mục 11 |
| SX-DH-25 đề nghị nhập kho và hóa đơn | Số hóa đơn trên từng lần nhập, tệp ở thẻ chứng từ |
| SX-DH-26 danh sách nhận hàng | Mục 14.2 |
| SX-DH-28 hoàn thành, 29 hủy, 30 giảm số lượng, 32 tạm ngưng | Mục 5.3, 10, 11 |
| SX-DH-34 bảng theo dõi | Mục 12, mục 14.6 |
| SX-DH-07 ngày cam kết, 17 lệnh sản xuất, 20 phân loại trễ, 22 báo cáo hằng ngày, 31 đơn xử lý lại, 33 đơn lùi ngày, 35, 36, 37 báo cáo | **Để sau**, chưa nằm trong plan này |

**Phần nối với Kho để sau.** Giữ hàng cho đơn và tự trừ vật tư theo định mức chưa làm. Khi làm thì theo trả lời vòng 2 ngày 24/12: đơn hoàn thành thì dòng xuất vật tư chuyển từ *Xuất tạm* sang *Xuất sản xuất*; đơn hủy thì là *Hủy - không xuất*; vật tư trừ theo từng lần thực nhận thành phẩm ([đối chiếu](../nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md)).

## 19. Điểm còn chờ chốt

Tìm ra khi đi từng màn trên bản mẫu. Tài liệu đang viết theo cột giữa; chốt khác thì sửa đúng mục ghi ở cột cuối.

| # | Điểm | Đang viết theo | Mục |
|---|---|---|---|
| 1 | Hủy đơn đã có hàng nhận về: số đã nhận còn tính cho yêu cầu không | Đã làm: vẫn tính số đã nhận, chỉ trả phần chưa nhận | 11 |
| 2 | Đơn **đang duyệt** mà sửa số đặt, ví dụ Pháp lý đã duyệt 5.000 rồi sửa thành 50.000: có phải duyệt lại không | Đã làm: không duyệt lại, ghi lịch sử và báo cho người đã duyệt | 5.3 |
| 3 | Hàng mẫu và hàng dư có tính tiền gia công không | Đã chốt 26/12/2026: có tính | 14.5 |
| 4 | Đơn đang làm dở trên sheet có chuyển hết sang ERP không, và mã cũ ghi vào đâu | Chưa có ô mã cũ | 18 |
| 5 | Ai thuộc bộ phận nào trong bảy bộ phận | Khai lúc cấu hình *Luồng phê duyệt* | 7.1 |

**Đã chốt để sau:** thời gian đơn chờ ở từng bộ phận. Lát 1 chỉ ghi đang chờ ai.
