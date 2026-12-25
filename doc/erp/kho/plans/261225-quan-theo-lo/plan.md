# Quản theo lô: chờ kiểm, dùng được, lỗi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 25/12/2026 | NSU209 (A1 Điều phối giao, Agent 6 viết) | **Đợt 1 giao được** ([hợp đồng](hop-dong-dot-1.md)). Đợt 2, 3 là **nháp để sẵn**, chờ chủ dự án quyết mục 2.1 của [tài liệu 30](../../../san-xuat/nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md). Thêm Q1 đến Q3 của [biên bản rà](bien-ban-ra.md): đọc có khóa (6.2), luật 7 không trừ theo trạng thái lô (6.4), chặn gộp hai lô khác trạng thái (3.1) | bao-CR-810 |
| 0.2 | 25/12/2026 | Như trên | Sửa P1 đến P7, bcf3af51f. Agent 4 đọc lại: đạt, thêm ba điểm nhỏ | bao-CR-810 |
| 0.1 | 25/12/2026 | Như trên | Bản đầu, dfb04384d | bao-CR-810 |

Bản 0.2 đổi so với 0.1: ô chọn trạng thái nằm ở **từng dòng lô** và chỉ có hiệu lực khi phiếu được xác nhận (3.1, 6.2); tách tên hai ô *kiểm* đang trùng
chữ (3.1, 3.2); viết lại đường bấm *Không đạt* để bấm trùng không ra phiếu trùng (6.4); chỉ rõ quyền của Lab (7); gộp ngăn *Chờ kiểm* cũ trước (8); thêm chuông
(3.6); đợt 1 thôi đụng việc máy né lô nên làm được ngay (9). Phiếu kiểm tay ở [phieu-kiem.md](phieu-kiem.md).

Cỡ việc: **lớn** (thêm cột, thêm quyền, đổi cách tính số *Dùng được* ở mọi màn tồn). Mã đọc lại tại `5624aab09`.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Đang đổi gì so với quyết định cũ](#2-đang-đổi-gì-so-với-quyết-định-cũ)
3. [Người dùng làm gì](#3-người-dùng-làm-gì)
4. [Số tồn hiện ra sao](#4-số-tồn-hiện-ra-sao)
5. [Máy lấy lô khi xuất](#5-máy-lấy-lô-khi-xuất)
6. [Cách làm trong mã](#6-cách-làm-trong-mã)
7. [Quyền](#7-quyền)
8. [Dữ liệu đang có](#8-dữ-liệu-đang-có)
9. [Chia đợt](#9-chia-đợt)
10. [Bài kiểm viết trước](#10-bài-kiểm-viết-trước)
11. [Chủ dự án cần quyết](#11-chủ-dự-án-cần-quyết)
12. [Không làm đợt này](#12-không-làm-đợt-này)

## 1. Mục đích

Nguyên liệu, bán thành phẩm về kho thì **chưa có kết quả kiểm là chưa nên dùng**. Kiểm không đạt thì **cả lô** phải thành hàng lỗi, kèm kết quả kiểm làm
căn cứ. Phòng Sản xuất trả lời như vậy ở câu 7.4, 9.1, 9.2, 9.4 của [vòng 2](../../../san-xuat/nghien-cuu/29-tra-loi-vong-2-2412.md).

Hôm nay ERP chưa làm được. Ví dụ: ngày 05 nhận 500 Kg lô L-0512, ngày 08 Lab báo không đạt. Từ ngày 05 đến ngày 08 màn Tồn kho vẫn ghi 500 Kg đó là *Dùng
được*, và máy vẫn tự lấy lô đó khi có người lập phiếu xuất.

Làm xong việc này thì:

- thủ kho nhận hàng xong, hàng chưa kiểm nằm ở cột **Chờ kiểm**, không lẫn vào *Dùng được*;
- Quản lý sản xuất bấm một nút **Đạt** hoặc **Không đạt** cho cả lô, dù lô nằm ở mấy kho;
- máy không tự lấy lô chờ kiểm và lô lỗi;
- tra được một số lô đã vào, ra những phiếu nào.

## 2. Đang đổi gì so với quyết định cũ

Chủ dự án đọc bảng này trước: đồng ý với bản thiết kế nghĩa là đồng ý đổi các dòng ghi **Đổi**.

| Quyết định cũ | Bản này | |
|---|---|---|
| 16/12: bỏ ngăn *Chờ kiểm*, mỗi kho vật lý một ngăn *Dùng được* | Vẫn không có ngăn *Chờ kiểm*. Chờ kiểm là **trạng thái của lô**, hàng nằm yên một chỗ, không phải lập phiếu chuyển | Giữ |
| 16/12: lúc nhận chỉ chọn *Dùng được* hoặc *Lỗi* | Ô *Tình trạng* giữ hai lựa chọn đó. Mỗi **dòng lô** có thêm ô *Trạng thái lô*: *Chờ kiểm* hoặc *Dùng được* | **Đổi** |
| 16/12: màn kho vật lý bỏ cột *Chờ kiểm* | Cột hiện lại khi kho có lô chờ kiểm; không có thì vẫn ẩn | **Đổi** |
| 21/12 số 1: không có cờ theo mã; mã nào cũng ghi được lô | Mã nào cũng vẫn ghi được lô. Thêm ô **Theo dõi lô** ở trang mã, chỉ để biết mã nào cần nhắc và mặc định chờ kiểm | **Đổi** |
| 21/12 số 2: để trống thì để trống, không cảnh báo thiếu lô | Mã bật *Theo dõi lô* mà thiếu số lô, ngày sản xuất hay hạn dùng thì **nhắc, vẫn cho xác nhận**. Mã không bật thì im như cũ | **Đổi** |
| 21/12 số 2: máy không tự đặt số lô | Như cũ | Giữ |
| 21/12 số 8: máy lấy lô có hạn dùng gần nhất | Như cũ, nhưng bỏ qua lô chờ kiểm và lô lỗi | **Đổi** |
| 21/12 mục 11.1: phong tỏa lô xếp *để sau* | Làm ở đây, ở mức máy không tự lấy và có cảnh báo; chưa chặn hẳn | **Đổi** |
| Cảnh báo, không chặn | Như cũ, thêm **một** chỗ chặn: gộp hai lô khác trạng thái (3.1). Câu 9.2 phòng muốn **chặn** khi thiếu lô: để chủ dự án chọn ở mục 11 | Giữ, trừ gộp lô |

Khác với lời phòng ở một điểm: câu 7.4 muốn đổi trạng thái là xong, *không cần lập phiếu điều chuyển kho*. Ở đây người dùng đúng là không lập phiếu nào,
nhưng máy tự lập phiếu *Phát hiện lỗi* phía sau. Không có phiếu thì sổ kho và báo cáo Hàng lỗi, chờ hủy (KB15) không biết hàng đã thành lỗi từ ngày nào.

## 3. Người dùng làm gì

### 3.1. Thủ kho nhận hàng

Hộp *Ghi lần nhận* và phiếu nhập kho. Ví dụ nhận 500 Kg, mã đã bật *Theo dõi lô*:

1. Bấm *Thêm lô*, gõ số lô **L-0512**, ngày sản xuất, hạn dùng như hiện nay.
2. Dòng lô có thêm ô **Trạng thái lô**: *Chờ kiểm* (chọn sẵn vì mã bật *Theo dõi lô*) hoặc *Dùng được*. Mã không bật thì chọn sẵn *Dùng được*. Một lần nhận có
   hai lô thì mỗi lô chọn riêng.
3. Bấm ghi. Hàng vào đúng kho như cũ, chữ dưới dòng lô: *Chờ kiểm: chưa tính vào số dùng được.*

Số lô gõ vào **đã có từ lần nhận trước** thì ô *Trạng thái lô* chỉ hiện trạng thái đang có, không cho chọn: hàng nhận thêm theo trạng thái của lô.

| Trường hợp | Máy làm gì |
|---|---|
| Mã bật *Theo dõi lô*, còn phần chưa có số lô | Nhắc: *200 Kg chưa có số lô nên không giữ chờ kiểm được, sẽ tính là dùng được.* Vẫn cho ghi |
| Mã bật *Theo dõi lô*, thiếu ngày sản xuất hay hạn dùng | Nhắc rõ thiếu ô nào. Vẫn cho ghi, sửa sau ở KB05 |
| Nhận thêm vào lô **đang chờ kiểm** | *Lô này đang chờ kiểm, hàng nhận thêm cũng chờ kiểm.* |
| Nhận thêm vào lô **đã kiểm đạt** | *Lô này đã kiểm đạt, hàng nhận thêm tính là dùng được.* |
| Nhận thêm vào lô **đang Lỗi** | *Lô này đang Lỗi.* Máy chọn sẵn *Tình trạng* = Lỗi để hàng vào thẳng ngăn *Lỗi*. Lần nhận có cả lô khác thì nhắc tách lô này thành một lần nhận riêng |
| Vài kiện vỡ, đổ lúc giao | Như hiện nay: chọn *Tình trạng* = Lỗi, hàng vào ngăn *Lỗi*, không đổi trạng thái của lô |
| Gán số lô sau, bằng phiếu *Đổi lô, gộp lô* | Sang số lô **mới**: theo trạng thái của lô cũ; hàng trước đó chưa có lô thì chọn như lúc nhận |
| Gộp hai lô **khác trạng thái** | **Chặn:** *Lô L-0512 đang chờ kiểm, lô L-1101 dùng được; quyết xong lô L-0512 rồi mới gộp.* Một lô chỉ có một trạng thái. Cho gộp thì hoặc hàng chưa kiểm lọt vào lô dùng được, hoặc gộp 10 Kg làm cả lô 500 Kg đang dùng quay về chờ kiểm. Hàng không có lô thì gộp vào lô nào cũng được, theo trạng thái lô đó |
| Hủy lần nhận khi lô đã bị *Không đạt* | Máy chặn như cũ vì hàng đã sang ngăn *Lỗi*, câu báo kể số phiếu *Phát hiện lỗi*. Phải hủy phiếu đó trước, xem 3.3 |

Phân biệt hai chuyện hay lẫn: **vài kiện hỏng** thì lập phiếu *Phát hiện lỗi* cho đúng số đó, phần còn lại của lô vẫn dùng được. **Cả lô không đạt** thì dùng
nút *Không đạt* ở mục 3.3.

**Hai ô cùng chữ *kiểm*, phải tách tên.** Hộp nhận hàng đang có ô *Kết quả kiểm* (Đạt, Thiếu, Lỗi) nói về lúc giao: đếm đủ không, bao bì có rách không. Lab thì
kiểm chất lượng của lô. Để nguyên, thủ kho gõ *Đạt* trong khi lô vẫn chờ kiểm là chắc chắn lẫn. Đổi tên như sau:

| Ô | Tên mới | Ai ghi, nói gì | Cột đang có |
|---|---|---|---|
| Ở hộp nhận hàng | **Kiểm lúc giao** | Thủ kho: đủ số, bao bì. Gõ *Lỗi* thì lần giao của đơn mua thành Lỗi như cũ | `qc_result` của lần giao |
| Ở hộp *Chi tiết lô* | **Kết quả kiểm nghiệm** | Lab: đạt hay không đạt chỉ tiêu, tối đa 255 ký tự, chi tiết ở tệp đính kèm | `lab_note` của lô |

Hai ô không tự đổi nhau, và cả hai không tự đổi *Trạng thái lô*. Dưới ô *Kiểm lúc giao* có câu: *Chỉ nói số lượng và bao bì; lô dùng được chưa xem ở Trạng thái lô.*

### 3.2. Lab ghi kết quả

Nhận chuông *Lô L-0512 chờ kiểm*, bấm vào là mở hộp *Chi tiết lô* (hoặc vào KB05 *Tồn theo lô và hạn dùng*, lọc *Trạng thái lô* = **Chờ kiểm**, bấm dòng). Lab chỉ
sửa được hai chỗ: ô *Kết quả kiểm nghiệm* và tệp đính kèm; số lô, ngày, nơi làm ra chỉ để đọc. Lab **không** đổi được trạng thái: câu 9.4 ghi Quản lý sản xuất
là người quyết. Lưu xong thì Quản lý sản xuất nhận chuông.

### 3.3. Quản lý sản xuất quyết

Cùng hộp *Chi tiết lô*. Thay công tắc *Dùng được* hôm nay bằng trạng thái và nút theo tình huống:

| Lô đang là | Nút |
|---|---|
| Chờ kiểm | **Đạt** · **Không đạt** |
| Dùng được | **Chuyển lô sang Lỗi** · *Đưa về chờ kiểm* |
| Lỗi | *Kiểm lại đạt* · **Chuyển phần còn lại** (chỉ hiện khi còn hàng ngoài ngăn *Lỗi*) |

Mọi nút tác động lên **cả lô ở mọi kho**, dù đang mở từ dòng của một kho; hộp ghi rõ câu này và kể tên các kho.

- **Đạt:** lô thành *Dùng được* ngay. Không có phiếu nào, vì hàng không đi đâu.
- **Không đạt** và **Chuyển lô sang Lỗi** là một việc, khác tên cho dễ hiểu. Hộp hỏi lý do (bắt buộc), nhắc đính tệp nếu chưa có, và cho xem trước:

  > Lô L-0512 đã nhận 500 Kg.
  > Còn 420 Kg: Kho A 300, Kho B 120. Máy sẽ lập 2 phiếu chuyển sang ngăn Lỗi.
  > **Đã xuất 80 Kg: sản xuất 75 (PX00041), mẫu thử 5 (PX00039).** Máy không đụng phần này, cần báo xưởng.

  Bấm một lần là xong; thủ kho của từng kho nhận chuông.
- **Kiểm lại đạt:** lô thành *Dùng được*. Hàng đã nằm ở ngăn *Lỗi* thì **không tự quay về**, vì trong ngăn đó có thể có cả kiện vỡ thật. Hộp kể từng kho và hai cách
  đưa hàng về:

  | Cách | Ai làm được |
  |---|---|
  | Lập phiếu *Xử lý xong* cho đúng số còn tốt | Quản lý sản xuất, hoặc thủ kho của kho đó. Chính người vừa bấm nhầm cũng tự làm được |
  | Hủy phiếu *Phát hiện lỗi* máy đã lập | Người có quyền hủy phiếu và **khác** người đã bấm *Không đạt* (luật bốn mắt đang có) |

  Người bấm không có quyền ở kho nào thì dòng của kho đó không có nút, thay bằng câu *Nhờ thủ kho Kho B*.

Phần nào máy chưa chuyển được (kho không có ngăn *Lỗi* như kho nơi gia công, hàng đang trên đường, phiếu bị một luật khác chặn) thì lô **vẫn thành Lỗi**, hộp ghi *Còn
120 Kg ở Kho B chưa vào ngăn Lỗi: kho này chưa có ngăn Lỗi* và có nút **Chuyển phần còn lại**.

### 3.4. Người lập phiếu xuất

Không phải làm gì thêm: máy tự bỏ qua lô chờ kiểm và lô lỗi. Hộp chọn lô vẫn liệt kê chúng ở **cuối**, có nhãn *Chờ kiểm*, *Lỗi*. Chọn tay lô chờ kiểm thì được,
kèm cảnh báo lúc xác nhận. Lý do không chặn: lấy mẫu gửi Lab và trả nhà cung cấp đều phải xuất đúng lô đó. Lô lỗi thì hàng đã sang ngăn *Lỗi*, nên chọn nó mà
lấy từ ngăn *Dùng được* sẽ bị luật 7 chặn vì ở đó không còn hàng.

### 3.5. Tra một số lô

Thêm ô lọc **Số lô** ở KB02 *Sổ giao dịch* và KB05. Gõ *L-0512* ra mọi phiếu của lô: nhận 500, xuất 80, chuyển 420 từ ngăn *Dùng được* sang ngăn *Lỗi*; cuối cùng
*Dùng được* còn 0, *Lỗi* còn 420. KB02 bắt buộc *Từ ngày*, nên hộp *Chi tiết lô* có nút *Xem mọi phiếu của lô* mở KB02 với *Từ ngày* điền sẵn là ngày phiếu đầu
tiên. Đây chưa phải tra ngược từ thành phẩm về nguyên liệu; việc đó cần lệnh sản xuất.

### 3.6. Chuông

Thiếu chuông thì lô chờ kiểm nằm yên không ai biết, nhất là khi mã đang hiện thiếu hàng.

| Khi nào | Ai nhận |
|---|---|
| Phiếu nhập được xác nhận và có lô mới *Chờ kiểm* | Lab và Quản lý sản xuất. Một phiếu một chuông, kể các số lô |
| Lab lưu *Kết quả kiểm nghiệm* | Quản lý sản xuất |
| Bấm *Không đạt* hoặc *Chuyển lô sang Lỗi* | Thủ kho của từng kho đang giữ lô |
| Bấm *Đạt* hoặc *Kiểm lại đạt* | Thủ kho của từng kho đang giữ lô |

## 4. Số tồn hiện ra sao

Ví dụ một mã nguyên liệu ở Kho A: lô L-1101 còn 300 Kg đã kiểm đạt, lô L-0512 mới về 500 Kg chờ kiểm.

| Lúc | Dùng được | Chờ kiểm | Lỗi | Tổng |
|---|---:|---:|---:|---:|
| Hôm nay, chưa làm việc này | 800 | 0 | 0 | 800 |
| Sau khi làm, ngày 05 | 300 | 500 | 0 | 800 |
| Ngày 08 bấm *Đạt* | 800 | 0 | 0 | 800 |
| Hoặc ngày 08 bấm *Không đạt* | 300 | 0 | 500 | 800 |

- Tổng và giá trị tồn không đổi khi đổi trạng thái; chỉ cột thay đổi.
- Lô đã Lỗi mà còn phần chưa chuyển được sang ngăn *Lỗi* thì phần đó **vẫn tính ở cột Lỗi**, không quay lại *Dùng được*.
- Báo cáo tính đến một ngày cũ (KB16) dùng **trạng thái hôm nay** của lô. Ví dụ lô bị *Không đạt* ngày 08, xem KB16 đến ngày 06 thì 500 Kg nằm ở cột *Lỗi*, dù hôm đó
  còn chờ kiểm. Tổng tiền vẫn đúng. Báo cáo ghi một câu chú thích; giữ lại trạng thái từng ngày cũ thì phải thêm bảng, chưa đáng.
- Ô lọc *Tình trạng hàng* của KB02, KB03 vẫn theo tình trạng ghi trên sổ, nên hàng chờ kiểm theo lô nằm trong *Dùng được* ở hai báo cáo đó. Ghi một câu chú thích.
- *Cần đặt thêm* (KB06) và số mã thiếu tính theo *Dùng được*, nên lô chờ kiểm **làm mã hiện thiếu**. Đúng ý câu 9.4, nhưng người đặt hàng dễ đặt trùng. Vì
  vậy dòng thiếu có thêm chữ *đang chờ kiểm 500*.
- Hàng giữ hộ, hàng chờ hủy giữ cột như cũ, không xét trạng thái lô.
- Hàng đang vận chuyển vẫn hiện ở cột *Đang vận chuyển*. Nhưng phần thuộc lô chờ kiểm hay lô lỗi **không** được tính là *đang tới* để bù thiếu, vì tới nơi cũng chưa
  dùng được.

## 5. Máy lấy lô khi xuất

Vẫn kho ví dụ ở mục 4 (300 Kg dùng được, 500 Kg chờ kiểm):

| Phiếu xuất | Máy làm |
|---|---|
| 200 Kg | Lấy 200 của L-1101 |
| 350 Kg | Lấy 300 của L-1101, thiếu 50. Luật 7 (không cho tồn âm) chặn như cũ, thêm câu: *Còn 500 Kg ở lô L-0512 đang chờ kiểm.* |
| 350 Kg, người lập tự tách 50 Kg và chọn L-0512 | Cho xác nhận, có cảnh báo luật 14: *Lô L-0512 đang chờ kiểm* |
| Quét seri của một thùng thuộc L-0512 | Giữ đúng lô của seri, vì người ta đang cầm thùng đó; cảnh báo như trên |

Phiếu nháp lập hôm trước, máy đã chọn L-1101, hôm nay lô đó bị chuyển Lỗi: lúc xác nhận máy chọn lại lô khác. Lô do **người** chọn thì máy không đổi: lô chờ kiểm
thì cảnh báo; lô lỗi mà hàng đã sang ngăn *Lỗi* thì luật 7 chặn, câu báo ghi *Lô L-1101 đã chuyển sang ngăn Lỗi, chọn lô khác*.

Lô vừa quá hạn vừa chờ kiểm thì ra **hai** câu cảnh báo, không giấu câu nào.

**Chỉ né khi lấy hàng từ ngăn *Dùng được*.** Phiếu lấy từ ngăn *Lỗi* hay *Chờ hủy* (trả nhà cung cấp, xuất hủy) thì hàng ở đó vốn là lô lỗi; né nữa thì không
xuất được gì. Trả nhà cung cấp vẫn lấy đúng lô của dòng nhập gốc như hiện nay.

## 6. Cách làm trong mã

### 6.1. Dữ liệu

| Bảng | Cột mới | Dùng làm gì |
|---|---|---|
| `tab_stock_lot` | `qc_status` SMALLINT, không trống, `server_default` 1 | Trạng thái lô |
| `tab_stock_lot` | `qc_at`, `qc_by`, cho trống | Lần gần nhất có người **bấm nút** quyết, để hiện trên hộp và để biết lô đã có người quyết chưa (6.2) |
| `tab_stock_doc_line` | `lot_qc_status` SMALLINT, cho trống | Trạng thái người lập **muốn đặt** cho lô ở dòng này. Trống là theo mặc định của mã |

- Bộ mã riêng `LotQcStatus` ở `core/stock_codes.py`: **1** Dùng được, **2** Chờ kiểm, **3** Lỗi. Không dùng chung số với `StockCondition`, vì bộ đó có thêm số 3 *Thu hồi* và
  người đọc mã sẽ tưởng trạng thái lô với tình trạng hàng là một.
- `is_usable` bỏ hẳn khỏi bảng, không giữ hai nơi cùng nói một chuyện. API trả thêm `is_usable` tính từ `qc_status` cho tới khi giao diện thôi dùng.
- Migration lên: lô nào `is_usable` đang tắt thì thành **Chờ kiểm**, không thành Lỗi, vì chưa ai quyết là lỗi và chưa có phiếu. Migration lùi: Chờ kiểm và Lỗi cùng về
  `is_usable = 0`, **mất phân biệt hai loại**; trước khi lùi phải in danh sách lô Lỗi.
- Không đụng khóa dòng tồn, không ghi gì vào `tab_stock_balance`. Trạng thái nằm trên lô nên áp cho **mọi kho và mọi công ty** đang giữ lô đó.
- Không thêm bảng lịch sử kiểm: từng lần đổi và lý do đọc từ nhật ký (`record(..., "stock_lot", ...)` đã có).

### 6.2. Lô mới nhận trạng thái lúc nào

**Lúc phiếu được xác nhận, không phải lúc tạo lô.** `ensure_lots` tự commit ngay khi lưu nháp, bấm *Tạo lô*, và trước khi lần nhận được xác nhận. Đặt trạng thái ở đó thì nháp
bỏ dở hay phiếu bị chặn vẫn để lại trạng thái, dính vào lần nhận sau của cùng số lô. Nên `ensure_lots` **không đổi**, lô tạo ra luôn mang số 1 và chưa có ý nghĩa cho tới khi có hàng.

Hàm mới `lot_service.settle_new_lots(db, doc, lines)`, gọi trong `posting_service._post_once` sau khi khóa phiếu và dòng, **trước** khi khóa dòng tồn. Đường xem trước gọi cùng hàm
ở chế độ không ghi để cảnh báo khớp nhau. Với mỗi lô mà phiếu đưa hàng vào (nhập, điều chỉnh tăng, lô đến của *Đổi lô, gộp lô*):

1. Khóa dòng lô, theo thứ tự id.
2. Lô **đã có người bấm nút quyết** (`qc_at` có giá trị), hoặc **còn phiếu khác đang hiệu lực** từng đưa hàng vào: giữ nguyên trạng thái, bỏ qua lựa chọn trên dòng.
3. Không thì đặt theo thứ tự: lựa chọn trên dòng; trống thì theo lô đi của phiếu *Đổi lô, gộp lô*; trống nữa thì theo mã (bật *Theo dõi lô* là Chờ kiểm, không bật là Dùng được).
   Phiếu *Nhập tồn ban đầu* luôn là Dùng được. Một phiếu nhập có hai dòng cùng lô mà chọn khác nhau thì lấy Chờ kiểm.

Câu xét ở bước 2 phải là **đọc có khóa** (`with_for_update(read=True)`, như `posting_service.py:1074`). `_post_once` đã đọc nhiều lần trước đó, đọc thường thì MySQL trả ảnh chụp cũ: hai phiếu nhập cùng một
lô mới xác nhận gần nhau, phiếu sau không thấy phiếu trước và đặt lại trạng thái. Dòng lô cũng đọc lại sau khóa bằng `populate_existing`.

*Phiếu đang hiệu lực* là phiếu đã xác nhận, chưa hủy, không phải phiếu hủy. Xét vậy thay vì xét *lô đã có dòng sổ*, vì thủ kho chọn nhầm *Dùng được*, hủy lần nhận rồi nhận lại thì sổ vẫn
còn dòng cũ; xét theo dòng sổ là lô kẹt ở trạng thái chọn nhầm.

Nhờ luật đặt ở một chỗ, mọi lối tạo lô đi cùng một đường:

| Lối | Đổi gì |
|---|---|
| Hộp *Ghi lần nhận* | `ReceiptLotIn` thêm `qc_status`; `_lot_parts`, `_create_receipt_doc` chép vào `lot_qc_status` của dòng |
| *Sửa số nhận* (hủy phiếu cũ, ghi phiếu mới) | Chép `lot_qc_status` của dòng cũ, không thì lô đã chọn *Dùng được* quay về Chờ kiểm |
| Phiếu nhập kho, phiếu kiểm kê, *Đổi lô, gộp lô* | Ô *Trạng thái lô* ở dòng, hiện khi lô chưa có phiếu nào đang hiệu lực. `POST /lots` **không** nhận trạng thái |
| Trợ lý (`stock_draft_tool.py:891`) | Để trống, máy đặt theo mã; thẻ xem trước ghi *Lô mới, chờ kiểm* |
| Nạp tồn đầu (`opening_import.py:266`) | Không đổi gì, luôn Dùng được |

Ô *Tình trạng* của cả lần nhận (`ReceiptIn.condition`) giữ hai lựa chọn Dùng được, Lỗi. Nơi gọi cũ còn gửi `condition = 4` (Chờ kiểm) thì máy chủ đổi thành Dùng được cho ngăn và Chờ kiểm cho
mọi lô của lần nhận; không để số 4 xuống tới dòng phiếu, vì ở đó nó bị xếp thành *Dùng được* mà không ai biết.

### 6.3. Chỗ đụng

**Luật ngăn và các màn số tồn**

| Tệp | Việc |
|---|---|
| `stock/warehouse_tree.py`, `balance_bucket`, `condition_bucket` | Thêm tham số trạng thái lô. Chỉ khi kết quả là *Dùng được* thì: Chờ kiểm → cột *Chờ kiểm*, Lỗi → cột *Lỗi* |
| `stock/stock_matrix.py` (:436, :464, :704, :842, :1046), `report_controller.py:257` | Truyền trạng thái lô. Mỗi lần đọc nạp **một lần** danh sách lô khác *Dùng được* (ít dòng) rồi tra trong bộ nhớ, không nối bảng từng dòng |
| `stock_matrix.py:854-866` | Hàng đang vận chuyển, ở cảng: nhờ luật ngăn mới, phần chờ kiểm và lỗi tự rời `transit_usable`, `port_usable` nên không còn bù thiếu. Cần bài kiểm riêng |
| `stock_matrix.site_rows` | Ô số theo ngăn (`cells`) cộng theo id ngăn nên lô chờ kiểm vẫn lọt vào cột *Tồn*. Cột đó phải lấy `qty[USABLE]` |
| `stock_matrix.py:807-818`, `_sub_stock` | Ô lọc Lỗi, Chờ kiểm đang theo loại ngăn: đổi sang theo cột. `pending_qc_items` đang ghi cứng 0: tính thật |
| `stock_matrix.py:989-1004`, `build_lookup`; `stock-lookup-page.tsx:81-85` | *Chỉ Lỗi* và ô *Giá trị lỗi* đang theo `sub_kind`, sót lô lỗi chưa dời ngăn. Đổi sang theo `_defect` |
| `item_detail.py:30`, `_KPI_SUM` | Thêm số chờ kiểm, không thì Dùng được + Lỗi không bằng Tồn |
| `item_serials.py:59` | Không đổi: chỉ hỏi ngăn có được đếm vào tồn không, mà Chờ kiểm và Lỗi đều được đếm |

**Báo cáo**

| Tệp | Việc |
|---|---|
| `report_service.py:1179`, `_line_bucket` | Bản chép thứ hai của luật ngăn. Bỏ, gọi `balance_bucket` rồi đổi tên cột, để không còn hai bản phải sửa cùng lúc |
| `report_service.py:1307`, `_value_moves_after` (KB16 *Tính đến ngày*) | Đang gom theo kho, công ty, tình trạng, chủ hàng. Nối ngoài bảng lô và gom thêm theo **trạng thái lô**; không cần gom theo từng lô vì ngăn chỉ phụ thuộc trạng thái. Dòng sổ không lô ra trạng thái trống: coi là Dùng được. Thiếu bước này thì tồn hôm nay chia theo lô còn phần trừ ngược chia theo ngăn, cột của ngày cũ sai |
| `report_service.py:1191`, KB15 | Chọn dòng theo cột thay vì theo loại ngăn. Lô lỗi chưa dời ngăn: `kind_label` là *Lỗi* (đúng nhãn cũ, `report_overview.py:78-84` tra theo nhãn này, nhãn lạ là lỗi trang), cột *Ngăn* ghi tên ngăn thật, *Số ngày nằm* tính từ `qc_at` |
| `report_service.py:819`, KB08 nơi gia công | Đang chia theo `condition`, đổi sang luật ngăn chung |
| `report_service.py:580-622`, `:1365`, KB05 | Ô lọc *Chỉ lô không dùng được* thành *Trạng thái lô* ba lựa chọn; cột *Lô dùng được* thành *Trạng thái lô*. Thêm ô lọc *Số lô* |
| `report_service.py:736`, KB06; `site-stock.ts`, `stock-matrix.ts` | Thêm trường số đang chờ kiểm, hiện chữ nhỏ *đang chờ kiểm 500* dưới số thiếu |
| `report_service.py`, KB02 | Ô lọc *Số lô*, lọc trong `keys` để số đầu kỳ cũng lọc theo; lọc sau như ô *Số phiếu* thì đọc thừa cả sổ |

**Máy lấy lô và luật kiểm phiếu**

| Tệp | Việc |
|---|---|
| `lot_service.py`, `lot_pick_order` và `pick_order_sql` | Lô chờ kiểm, lô lỗi xếp cuối cùng, sau cả lô hết hạn. Đổi **cả hai hàm** |
| `lot_service.py`, `_LotStock.take` | Bỏ qua lô bị giữ khi ngăn đi là *Dùng được*. Lọc ở đây, **không** lọc ở `ordered`: hàm `free` của đường seri cần thấy đủ lô |
| `lot_service.py`, `fill_lots_by_expiry` nhánh thiếu hàng | **Bẫy:** khi không lấy được phần nào, nhánh này gán `ordered[0].lot_id`. Nếu ngăn chỉ còn lô bị giữ thì chính lô đó được gán, đủ số, và phiếu lọt qua. Phải để dòng không lô |
| `lot_service.py`, `fill_lots_by_serial` nhánh `ordered[0]` | Cùng bẫy: chỉ dùng lô theo seri, không rơi về lô bị giữ |
| `lot_service.py`, `refresh_auto_lots` | Hôm nay chỉ chia lại khi lô thiếu hàng; thêm điều kiện lô máy chọn vừa bị giữ |
| `posting_service.py:604` | Câu luật 7 kể thêm số đang ở lô chờ kiểm, lô lỗi |
| `rules.py:333-338`, luật 14 | Tách `elif` thành hai câu riêng (quá hạn, trạng thái). Áp thêm cho phiếu **chuyển kho** thường và phiếu **điều chỉnh giảm**. Miễn khi ngăn đi là *Lỗi*, *Chờ hủy*, và cho loại *Phát hiện lỗi*, *Chuyển chờ hủy* |
| `rules.py`, phiếu *Đổi lô, gộp lô* | Chặn khi lô đi và lô đến đã có hàng mà khác trạng thái, hoặc hai lô đi khác trạng thái cùng gộp vào một số lô mới. Xét sau khi khóa các lô |
| `rules.py`, luật mới 44 | Nhắc thiếu số lô, ngày sản xuất, hạn dùng: phiếu nhập, mã bật *Theo dõi lô*; miễn phiếu hủy và phiếu nhập tồn ban đầu. Khai vào `RULE_TITLES` và bảng luật ở tệp 01 mục 7 |

**Lô, Trợ lý, giao diện**

| Tệp | Việc |
|---|---|
| `lot_controller.py`, `GET /lots` | Trả `qc_status` và cờ *đã có phiếu hiệu lực*, để ô ở dòng lô biết hiện hay cho chọn |
| `lot_controller.py`, `GET /lots/{id}` | Hiện chỉ trả thông tin lô. Thêm: từng kho còn bao nhiêu, phần nào chưa vào ngăn *Lỗi* và vì sao, số đã xuất theo loại nhập xuất. Kho ngoài phạm vi người xem thì chỉ ghi *còn hàng ở kho khác*, không ghi tên, số |
| `lot_controller.py`, `PATCH /lots/{id}` | Thôi nhận `is_usable` và `lab_note`. Sửa hai bài kiểm cũ: `test_kho_lo_chon_theo_han_cr810.py:356`, `test_kho_lo_cum_c_cr810.py:105` |
| `report_controller.py:247-275`, `/balances` | Trả `lot_qc_status` để hộp chọn lô gắn nhãn |
| `assistant/tools/stock_draft_tool.py:508` | Đang **bỏ số lô** nếu mã không bật *Theo dõi lô*, trái quyết định 21/12 số 1. Luôn giữ số lô (Agent 3 đang làm riêng) |
| `stock_draft_tool.py:557`, `_pick_stock` | *Không còn tồn khớp* phải nói thêm *còn 500 Kg ở lô đang chờ kiểm* |
| `assistant/tools/stock_tool.py` | Trả trạng thái lô, để Trợ lý không nói lô chờ kiểm là dùng được |
| Hộp nhận hàng | `receipt-lots-editor.tsx` thêm ô *Trạng thái lô*. Đổi chữ *Kết quả kiểm* thành *Kiểm lúc giao* ở `receipt-record-dialog.tsx:539`, `delivery-qc-dialog.tsx`, `receiving-item-card.tsx:225`, `receipt-form.ts:342`, `CHANGE_LABELS` của `receiving_service.py:1221` và bài HDSD |
| Phiếu kho | `stock-doc-line-fields.tsx` thêm ô *Trạng thái lô* cạnh ô số lô. Ô *Tình trạng* (:478) và `utils/receipt-route.ts` giữ hai lựa chọn |
| Các màn khác | `stock-lot-dialog.tsx` (sửa ô theo từng quyền, mục 7), `stock-lot-picker.tsx`, `site-stock-panel.tsx` (:442 tiêu đề *gồm Lỗi* thành *gồm Chờ kiểm, Lỗi*). Hộp `qc-done-dialog.tsx` và công tắc `qcDone` viết cho ngăn *Chờ kiểm* cũ: gỡ |
| Trang mã | Cột `track_lot` đã có. Chỉ thêm ô ở form và cho mã mới thuộc ba loại ở mục 8 bật sẵn |

### 6.4. Đường đổi trạng thái

`POST /api/stock/lots/{id}/qc-status` nhận trạng thái mới, trạng thái đang thấy trên màn, và lý do.

**Bước 1, đổi trạng thái.** Đọc id người bấm, kiểm quyền và phạm vi, rồi **commit** để đóng ảnh đọc cũ. MySQL chạy REPEATABLE READ: không commit thì khóa xong vẫn đọc thấy số cũ (lỗi T1
ở [biên bản rà gộp](../../kiem-thu/261225-bien-ban-ra-gop.md)). Sau đó trong một giao dịch: khóa dòng lô, đọc lại trạng thái, ghi `qc_status`, `qc_at`, `qc_by` và nhật ký, commit.

- Trạng thái dưới khóa khác cái người bấm đang thấy, và cũng không phải cái họ muốn: 409 *Lô vừa được người khác đổi, xem lại*.
- Đã đúng là trạng thái muốn đặt: không ghi gì, đi tiếp bước 2. Nút *Chuyển phần còn lại* dùng chính đường này.

Từ lúc này máy hết tự lấy lô.

**Bước 2, chỉ khi là Lỗi: dời hàng.** Với mỗi cặp công ty và ngăn còn hàng của lô, **một giao dịch**:

1. Khóa dòng lô, là **câu đầu tiên** của giao dịch, không đọc gì trước đó; vậy thì số đọc ở bước sau mới là số mới nhất. Lô không còn là Lỗi (người khác vừa bấm *Kiểm lại đạt*) thì dừng.
2. Đọc số còn lại ở ngăn. Hết rồi thì bỏ qua, không lập phiếu.
3. `create_doc` phiếu *Phát hiện lỗi* kiểu `TO_DEFECT`, ghi chú là lý do, rồi `post_stock_doc(..., acknowledged=True, enforce_maker_checker=False, retry=False)` **trong cùng giao dịch**, theo mẫu
   `internal_move` (`controller.py:366`). Phiếu bị chặn thì lùi cả giao dịch: **không để lại nháp**, ghi lại lý do rồi làm cặp sau. Gặp kẹt khóa thì lùi trọn giao dịch rồi làm lại từ câu khóa lô, tối đa `posting_service.RETRIES` lần.
4. Commit, khóa lô nhả.
5. Sau commit gọi hàm chung `after_confirm`.

Hai người bấm cùng lúc: người sau chờ ở câu khóa lô; tới lượt thì số còn lại đã là 0 nên không lập phiếu nào. Vì khóa giữ từ lúc đọc số còn lại tới lúc phiếu vào sổ nên không có khe hở ở giữa.

- **Luật 7 vẫn so với số thật của lô ở ngăn, không trừ theo trạng thái lô.** Chỉ việc máy tự chọn lô (`_LotStock.take`) mới né. Trừ ở luật 7 thì chính phiếu dời hàng của lô đã Lỗi bị chặn vì không còn hàng.
- **Ngăn nào được quét:** ngăn *Dùng được* và cả ngăn *Chờ kiểm* cũ nếu kho còn. Chỉ hàng của công ty; hàng giữ hộ thì kể trong hộp, không dời.
- **`after_confirm`** tách từ `confirm_stock_doc` (`controller.py:597-616`): cập nhật đơn mua, mở phiên duyệt, ghi nhật ký, chuông. Đường xác nhận thường và đường này gọi chung một hàm, để phiếu lập
  ở đây cũng vào luồng duyệt như phiếu lập tay.
- **Thứ tự khóa** ở mọi đường: phiếu, lô, dòng tồn, seri, đơn mua. Phiếu xuất ghi dòng sổ có khóa ngoại trỏ về lô nên cũng chạm khóa dòng lô sau khi đã khóa dòng tồn; hiếm khi hai bên chờ nhau,
  khi đó MySQL hủy một bên và cả hai đường đều đã có vòng làm lại.
- Vì sao không gộp thành một giao dịch: một kho thiếu ngăn *Lỗi* mà hỏng cả lượt thì lô lỗi lại tiếp tục được xuất ở mọi kho khác.
- Phiếu ghi người bấm là người lập và **không** đánh dấu phiếu máy (`is_auto`), vì phiếu máy không hủy tay được, còn phiếu này phải hủy được khi bấm nhầm. Hệ quả: `four_eyes_cancel_error` không cho
  chính người bấm hủy, giữ nguyên, không miễn; họ còn đường *Xử lý xong* ở mục 3.3.

## 7. Quyền

Thêm khóa quyền `stock_lot`, tách khỏi `stock.write` (đang gồm sửa số lô, sửa ngày). Không dùng `stock.approve`: quyền đó đang mở việc ghi phiếu lùi ngày.

| Việc | Đường | Quyền |
|---|---|---|
| Xem KB05, mở *Chi tiết lô*, tải tệp của lô | `GET /reports/KB05`, `GET /lots/{id}` | `stock.read`, như hôm nay |
| Sửa số lô, ngày, nơi làm ra, số CAS, ghi chú | `PATCH /lots/{id}` | `stock.write`, như hôm nay |
| Ghi *Kết quả kiểm nghiệm* | `PATCH /lots/{id}/lab`, chỉ nhận ô `lab_note` | `stock_lot.write` |
| Đính, gỡ tệp của lô | Đường tệp chung | `stock_lot.write` |
| Đổi trạng thái | `POST /lots/{id}/qc-status` | `stock_lot.approve` |
| Xem lịch sử lô | Nhật ký chung | `stock_lot.read` |

Hộp *Chi tiết lô* mở từng ô theo đúng quyền ở bảng này. Hôm nay hộp chỉ hỏi một câu `stock.write` cho mọi ô (`stock-lot-dialog.tsx:102`).

| Vai | Khóa `stock_lot` | Ghi chú |
|---|---|---|
| Quản lý sản xuất (`stock_manager`, **vai đã có**) | read, write, approve | Đã có quyền xác nhận và hủy phiếu nên tự lập được *Xử lý xong* |
| Lab (vai mới) | read, write | Cần thêm `stock.read`, xem câu 4 mục 11. Không có quyền giá |
| Thủ kho, Điều phối kho, Kế toán kho | read | Thủ kho chọn trạng thái ban đầu của lô mới lúc nhận bằng quyền nhận hàng đang có |

**Phạm vi.** Lô không có công ty, nên không có cột nào để lọc theo dòng:

- `stock_lot` khai `PUBLIC` ở `SCOPE_FIELDS` và **không** khai ở `entity_models.py`. Trỏ khóa này vào bảng tồn như `stock` thì màn lịch sử sẽ tìm dòng tồn có id bằng id lô, ra sai dòng.
- Phạm vi thật luôn đo bằng `stock` trên các dòng tồn của lô, dùng lại `_check_lot_scope`. Ghi kết quả, đính tệp, đổi trạng thái: `stock.read` phải phủ **mọi** công ty đang giữ lô. Tải tệp: phủ **một** là đủ.
- Tệp của lô: `file_registry.py` khai `stock_lot` với `READ_PARENT` là `stock`; `attachment_scope.ensure_in_scope` rẽ nhánh riêng gọi `_check_lot_scope`, cùng khuôn nhánh công việc, đơn nghỉ phép.
- Lô nằm ở hai công ty mà người bấm chỉ có phạm vi một công ty thì bị từ chối như khi sửa lô hôm nay. Quản lý sản xuất và Lab nên được gán phạm vi mọi công ty.

Người đổi trạng thái không cần là thủ kho của kho đang giữ lô: quyết định thuộc về chất lượng, thủ kho nhận chuông để dời hàng thật. Đây là điểm **nới** so với phiếu *Phát hiện lỗi* lập tay.

Khóa mới phải khai đủ bảy sổ theo skill `them-entity-moi`. Seed không ghi đè vai đã sửa tay, nên trên dev và prod phải tick thêm cho vai Quản lý sản xuất.

## 8. Dữ liệu đang có

Đếm trên dev ngày 25/12/2026, chỉ đọc. Prod chưa có sổ kho mới.

| Mục | Số | Ý nghĩa |
|---|---:|---|
| Lô đã tạo | 12 | Phần lớn là dữ liệu demo; đổi cấu trúc lúc này rẻ |
| Lô đang tắt *Dùng được* | 0 | Chuyển cột không mất thông tin nào |
| Lô thiếu hạn dùng | 7 trên 12 | Để tự do thì hơn nửa số lô không có hạn dùng |
| Lô thiếu ngày sản xuất | 9 trên 12 | Như trên |
| Lô còn tồn | 8 | Mỗi lô chỉ ở một kho của một công ty |
| Dòng tồn còn hàng, có số lô | 8 trên 65 | 57 dòng còn lại không lô nên không giữ chờ kiểm được |
| Mã bật *Theo dõi lô* | 0 trên 6.815 | Phải bật theo loại mã, không bật tay từng mã |
| Mã có sẵn số ngày hạn dùng | 0 trên 6.815 | Máy chưa tự tính được hạn dùng từ ngày sản xuất; người nhận phải gõ |
| Kho vật lý còn ngăn *Chờ kiểm* | 1 trên 22 | Phải gộp trước đợt 2, xem dưới |

Mã theo loại mã: vật tư bao bì 6.419, nguyên liệu 382, chưa phân loại 14, **bán thành phẩm 0, thành phẩm 0**. Rút ra:

- Bật *Theo dõi lô* lúc này chỉ chạm **382 mã nguyên liệu**. Hàng ngày nhận chai, nhãn, thùng không ai bị nhắc gì thêm.
- Bán thành phẩm, thành phẩm có mã rồi mới bật; quy tắc *mã mới bật sẵn* lo phần đó.
- Muốn đỡ gõ hạn dùng thì phòng cho số ngày hạn dùng của 382 mã; ô này ở trang mã đã có, đang trống hết.
- Một lần bấm *Không đạt* hôm nay chỉ ra một phiếu. Vẫn giữ cách lập nhiều phiếu ở mục 6.3, vì lô chuyển kho một phần là nằm ở hai kho ngay.

Cách bật và dữ liệu cũ:

- **Gộp ngăn *Chờ kiểm* cũ trước đợt 2.** Để lại thì bấm *Đạt* xong hàng vẫn kẹt trong ngăn đó, vì *Đạt* không lập phiếu. Có sẵn script `kho_gop_ngan_dung_duoc.py --site <mã kho>`, chạy xem
  trước rồi mới ghi; ghi lên dev hay prod phải có chủ dự án đồng ý. Kho chưa gộp thì hộp *Đạt* nhắc: *Còn 40 Kg ở ngăn Chờ kiểm của Kho C, lập phiếu Kiểm đạt để đưa ra.*
- **Bật cờ:** một script bật theo loại mã Nguyên liệu, Bán thành phẩm, Thành phẩm, chạy thử in danh sách trước. Mã mới thuộc ba loại đó thì bật sẵn. Vật tư bao
  bì không bật (vòng 1 phòng ghi không theo lô).
- **Tồn đầu kỳ:** lô nạp từ tệp là *Dùng được*. Không bắt kiểm lại hàng đang dùng.
- **Hàng không có số lô:** không giữ chờ kiểm được, luôn tính theo ngăn như cũ. Đây là chỗ dễ lách nhất, xem câu 1 mục 11.

## 9. Chia đợt

| Đợt | Nội dung | Cần chủ dự án gật |
|---|---|---|
| 1 | Ô lọc *Số lô* ở KB02, KB05; Trợ lý thôi bỏ số lô; đổi chữ *Kết quả kiểm* thành *Kiểm lúc giao* | Không, làm được ngay. A1 đồng ý tách ra giao trước 25/12/2026, xem [hợp đồng đợt 1](hop-dong-dot-1.md) |
| 2 | Gộp ngăn cũ; cột trạng thái; máy né lô; *Đạt*, *Không đạt*, *Chuyển lô sang Lỗi*; cột *Chờ kiểm*; quyền, đính tệp, chuông | Có |
| 3 | Ô *Theo dõi lô*, bật theo loại mã, nhắc thiếu lô, chọn sẵn *Chờ kiểm* lúc nhận | Có, và chỉ bật khi đã biết số lô lấy từ đâu |

Máy né lô chuyển từ đợt 1 sang đợt 2: né mà màn chưa có cột *Chờ kiểm* thì phiếu xuất báo thiếu trong khi màn vẫn ghi đủ hàng.

Nếu chủ dự án chọn **phương án A** của tài liệu 30 (giữ như nay): làm đợt 1, máy né lô và riêng phần *Chuyển lô sang Lỗi* của đợt 2, bỏ phần còn lại.

## 10. Bài kiểm viết trước

- **Tồn:** bốn dòng của bảng mục 4 ở Kho tổng, màn kho vật lý, màn tra cứu, KB06, KB08, KB15, KB16 và tab Tồn kho của mã; các màn ra cùng một số. Lô lỗi còn phần chưa dời ngăn vẫn ở cột *Lỗi*.
- **KB16 tính đến ngày cũ:** nhận ngày 05, *Không đạt* ngày 08, xem đến ngày 06: tổng đúng, 500 ở cột *Lỗi*, không cột nào âm.
- **Máy lấy lô:** bốn dòng của bảng mục 5. Riêng ca **ngăn chỉ còn lô chờ kiểm** thì dòng không được gán lô đó.
- Hộp chọn lô (`order=expiry`) và máy cho cùng thứ tự, có đủ lô còn hạn, không hạn, hết hạn, chờ kiểm, lỗi.
- Trả nhà cung cấp từ ngăn *Lỗi*: máy vẫn lấy được lô lỗi.
- **Lô nhận trạng thái:** nháp chọn *Dùng được* rồi bỏ, nhận thật chọn *Chờ kiểm* thì ra Chờ kiểm; phiếu bị chặn không đổi trạng thái lô; hủy lần nhận rồi nhận lại thì theo lựa chọn mới; *Sửa số nhận* giữ
  lựa chọn cũ; nhận tiếp lô đã đạt không kéo lô về chờ kiểm; một lần nhận hai lô hai trạng thái; *Đổi lô* từ lô chờ kiểm sang số lô mới thì lô mới cũng chờ kiểm; gộp lô chờ kiểm vào lô dùng được bị chặn; tồn đầu kỳ luôn dùng được; gửi
  `condition = 4` ra Chờ kiểm.
- **Không đạt:** phiếu dời hàng vào sổ được khi lô đã là Lỗi; lô ở hai kho, một kho không có ngăn *Lỗi* thì một phiếu được lập, phần kia báo còn; phiếu bị chặn không để lại nháp; bấm lại không lập phiếu trùng; phiếu có phiên duyệt và nhật ký như
  phiếu lập tay; người khác hủy phiếu thì số quay về, người bấm tự hủy thì bị từ chối nhưng lập được *Xử lý xong*.
- **Hai người bấm *Không đạt* cùng lúc chỉ ra một bộ phiếu**, một người *Không đạt* trong khi người kia *Kiểm lại đạt*, và hai phiếu nhập cùng một lô mới xác nhận gần nhau (phiếu sau giữ trạng thái của phiếu trước): chạy trên **MySQL hai phiên** như bài của T1 (2a3c49551). SQLite không có khóa
  dòng nên bài ở đó đạt cũng không nói lên gì.
- Hủy lần nhận sau khi lô *Không đạt*: bị chặn, câu báo kể đúng số phiếu.
- **Quyền:** Lab ghi được kết quả, sửa hạn dùng bị 403, bấm *Đạt* bị 403; người chỉ có một công ty không đổi được lô nằm ở hai công ty; tệp của lô không tải được khi không có `stock.read` ở công ty nào giữ lô;
  màn lịch sử của lô ra đúng lô.
- KB02 lọc *Số lô*: đầu kỳ, từng dòng và *Tồn sau giao dịch* khớp phép cộng tay.
- Migration: lô `is_usable` tắt thành *Chờ kiểm*; chạy lùi được.

## 11. Chủ dự án cần quyết

| Số | Câu | Bản này đang viết theo | Lựa chọn khác |
|---|---|---|---|
| 1 | Mã bật *Theo dõi lô* mà thiếu số lô, ngày sản xuất, hạn dùng | **Nhắc**, vẫn cho xác nhận (phương án C). **Cái giá:** không có số lô thì hàng tính là dùng được ngay, tức là để trống ô lô là qua được khâu chờ kiểm. Trên dev 57 trong 65 dòng tồn đang không có lô | **Chặn** (phương án B, đúng lời phòng ở câu 9.2). Đổi luật 44 từ nhắc sang chặn, còn lại giữ nguyên |
| 2 | Người lập phiếu tự chọn lô *Chờ kiểm* để xuất cho sản xuất | **Cảnh báo**, vẫn cho | Chặn riêng loại xuất cho sản xuất; vẫn cho lấy mẫu và trả nhà cung cấp |
| 3 | Thủ kho đổi *Chờ kiểm* thành *Dùng được* ngay lúc nhận | **Cho**, có ghi nhật ký | Chỉ Quản lý sản xuất được chọn *Dùng được* cho mã theo dõi lô |
| 4 | Lab xem được những gì | **Mọi màn tồn kho, không thấy giá.** Dùng quyền xem tồn đang có, không phải làm màn riêng | Chỉ thấy danh sách lô chờ kiểm. Phải làm thêm một màn và một lối phân quyền riêng |

Tài liệu 30 nghiêng về phương án B, bản này viết theo C. Lý do: chặn hay nhắc chỉ khác một chỗ trong mã, còn câu *số lô lấy từ đâu* phòng chưa trả lời. Bắt đầu
bằng nhắc, xem tháng đầu thiếu bao nhiêu rồi mới bật chặn thì đỡ cảnh người nhận gõ đại một số lô cho qua.

Còn thiếu từ phòng, không cần chủ dự án quyết: số lô lấy ở đâu (nhãn nhà cung cấp hay kho tự đặt) và những ai dùng vai Lab, Quản lý sản xuất trên ERP.

## 12. Không làm đợt này

- Tra ngược lô thành phẩm về lô nguyên liệu: cần lệnh sản xuất.
- Phiếu kiểm nghiệm nhiều chỉ tiêu, hàm lượng, tỷ trọng theo lô: tạm dùng ô *Kết quả kiểm nghiệm* và tệp đính kèm.
- Tách một lô thành phần đạt và phần không đạt: dùng phiếu *Phát hiện lỗi* cho phần hỏng, hoặc *Đổi lô, gộp lô* để tách số lô.
- Chặn xuất hàng hết hạn: đã chốt chỉ cảnh báo.
- Màn riêng cho Lab: dùng KB05 lọc *Chờ kiểm*; đông việc rồi mới tính (trừ khi chủ dự án chọn khác ở câu 4 mục 11).
- Trạng thái lô của từng ngày trong quá khứ: báo cáo ngày cũ dùng trạng thái hôm nay.
