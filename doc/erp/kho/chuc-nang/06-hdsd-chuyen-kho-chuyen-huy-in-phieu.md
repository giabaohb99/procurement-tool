# HƯỚNG DẪN SỬ DỤNG: CHUYỂN HÀNG GIỮA HAI KHO, CHUYỂN HỦY, IN PHIẾU KHO (BẢN NHÁP)

| | |
|---|---|
| Bản | 0.4 (thêm ô ký Bộ phận liên quan, Người nhận hàng theo câu trả lời vòng 2 phòng Sản xuất ý C4; bản 0.3 soát mục 1.2, 1.3, 3 theo mã; bản 0.2 sửa theo ô chọn kho vật lý, plan 261219) |
| Ngày | 21/12/2026 |
| Người viết | Agent 4 (A1 Điều phối giao) |
| Trạng thái | Nháp, **chưa đưa lên Trung tâm trợ giúp**. Viết theo màn đang chạy ở local ngày 15/12; đã đối chiếu trên màn thật phần lập phiếu gửi, xác nhận xuất, hộp hủy, trang in (nháp, bản đi đường). Bản 0.2 sửa mục 1.1, 2 và câu hay hỏi theo mã đang chạy trên dev (`c65473e1a`, 19/12/2026); bản 0.3 đối chiếu mục 1.2, 1.3, 3 với mã (chưa bấm lại trên màn) |
| Căn cứ | [phase-02 mục 3 đến 13](../plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md); màn `stock-doc-detail-page`, hộp *Nhận hàng*, hộp *Lập phiếu chuyển hủy*, trang in; luật 32, 33, 35, 36, 40 ở `stock/rules.py`; [plan 261219 ô chọn kho](../plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md) |

Bài dành cho **người lập phiếu kho**, **thủ kho** và **quản lý kho**. Bài về giao việc thủ kho nằm ở
[05-hdsd-vai-thu-kho.md](05-hdsd-vai-thu-kho.md).

Ví dụ trong bài dùng hai kho vật lý: **AGRI** (nhà máy, thủ kho chị Lan) và **BS** (kho thương mại, thủ kho anh Minh).

## 1. Chuyển hàng giữa hai kho vật lý: bốn bước

Hàng đi từ AGRI sang BS mất thời gian trên đường, nên máy chia làm hai lần bấm: kho đi bấm **xuất**, kho đến bấm **nhận**. Ở giữa,
hàng nằm ở kho **Đang vận chuyển**, không thuộc kho nào trong hai kho.

Trên phiếu có dải bốn bước cho biết chuyến đang ở đâu:

| Bước | Nghĩa | Ví dụ |
|---|---|---|
| 1. Nháp | Phiếu mới lập, tồn chưa đổi | Chị Lan lập phiếu chuyển 100 thùng |
| 2. Đã xuất khỏi AGRI | Thủ kho kho đi đã xác nhận, hàng rời kho | AGRI còn bớt 100 thùng |
| 3. Đang vận chuyển | Hàng trên đường, ghi số ngày đã đi | *2 ngày* |
| 4. BS đã nhận | Kho đến đã nhận hết số còn phải nhận | Nhận dần thì ghi *đã nhận 1 lần, còn 20* |

Dưới dải bước là dòng **Phiếu của chuyến**: các phiếu nhận, phiếu hao hụt máy đã lập. Bấm số phiếu để mở; phiếu đã hủy bị gạch ngang.

### 1.1. Lập phiếu chuyển (người lập)

Từ 19/12 phiếu kho chỉ chọn **kho vật lý**; **loại nhập xuất** quyết định lấy hàng ở ngăn nào (Dùng được, Chờ kiểm, Lỗi, Chờ hủy) và
đưa vào ngăn nào. Một phiếu chỉ lấy từ **một ngăn**.

1. Màn *Kho › Phiếu kho*, bấm **Tạo phiếu** › **Phiếu chuyển**.
2. Ô **Loại nhập xuất**: chọn **Chuyển kho**.
3. Ô **Kho giao**: chọn kho vật lý *AGRI*. Ô chỉ liệt kê kho vật lý, chia nhóm có màu theo loại kho (*Nhà máy*, *Nơi gia công*,
   *Thương mại*, *Kho cảng*, *Chưa phân loại*); gõ tên cũ của kho vẫn tìm ra. Thủ kho chỉ thấy kho mình trong ô này.
4. Ô **Lấy từ**: loại *Chuyển kho* không gắn sẵn ngăn nên chọn ngăn hàng đang nằm, ví dụ **Dùng được**. Muốn chuyển cả hàng tốt
   lẫn hàng lỗi sang BS thì lập **hai phiếu**: phiếu 1 Lấy từ *Dùng được* (100 thùng), phiếu 2 Lấy từ *Lỗi* (8 thùng).
5. Ô **Kho đến**: chọn kho vật lý *BS*. Ô chỉ có kho vật lý khác, không có ngăn: lúc nhận, anh Minh mới chọn hàng vào ngăn nào.
6. Thêm dòng hàng, bấm **Lưu nháp**. Cột **Tình trạng hàng** ở dòng chỉ xem, dòng mới ghi *Theo ô Lấy từ*; lưu xong máy ghi tình trạng hàng
   theo ngăn đã lấy.

Phiếu đã lưu có nhãn **Gửi đi (hai bước)** cạnh số phiếu, và dưới ô Kho đến có dòng nhắc *Đi hai bước: hàng sang Đang vận chuyển
khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận.*

**Chuyển trong cùng một kho vật lý** (ví dụ hàng dùng được của AGRI phát hiện lỗi) không chọn Kho đến nữa: chọn loại nhập xuất
đúng việc, ô Kho đến ẩn, ô **Đưa vào** chỉ xem ngăn đích. Không qua Đang vận chuyển, một lần xác nhận là xong.

| Việc | Loại nhập xuất | Lấy từ | Đưa vào |
|---|---|---|---|
| Hàng tốt phát hiện lỗi | Phát hiện lỗi | Dùng được (chỉ xem) | Lỗi |
| Hàng lỗi đã xử lý xong | Xử lý xong | Lỗi (chỉ xem) | Dùng được |
| Hàng chờ kiểm đã kiểm đạt | Kiểm đạt | Chờ kiểm (chỉ xem) | Dùng được |
| Đưa hàng đi chờ tiêu hủy | Chuyển chờ hủy | chọn: Dùng được, Lỗi hoặc Chờ kiểm | Chờ hủy |

Kho chưa có ngăn cần dùng thì dưới ô Lấy từ báo ngay, ví dụ *Kho AGRI chưa có ngăn Lỗi; thêm ở Danh mục kho.* Bảng ngăn của từng
loại xem ở màn **Loại nhập xuất** (nhóm Thiết lập).

### 1.2. Xác nhận xuất (thủ kho kho đi)

1. Mở phiếu, bấm **Xác nhận xuất**.
2. Hộp *Xác nhận xuất khỏi AGRI* hiện bảng *Mã · Tên · Số thực trên phiếu · Thực xuất · Tồn trước · Tồn sau*. Hàng lấy từ ngăn
   Dùng được thì hộp chỉ ghi tên kho vật lý; ngăn khác ghi kèm, ví dụ *AGRI › Lỗi*.
3. Bốc được ít hơn số trên phiếu thì sửa ở cột **Thực xuất**. Ví dụ phiếu ghi 100, kho chỉ bốc được 96: gõ 96. Số phải lớn hơn
   0 (bỏ hẳn dòng thì người lập sửa phiếu), không lớn hơn số trên phiếu, không vượt tồn kho đi.
4. Bấm **Đồng ý xác nhận**. Phiếu có số chính thức, nhãn đổi thành **Đang vận chuyển · 0 ngày**; anh Minh (thủ kho BS) được **báo
   chuông** *Có hàng đang tới BS: PC...*.

Chuông chỉ tới người đã được gán thủ kho của kho đến (bài 05 mục 2) và có quyền nhận hàng. Kho đến chưa gán thủ kho thì không ai
nhận chuông; quản lý kho tự theo dõi ở danh sách phiếu kho, lọc *Kho đến*.

Phiếu xuất thường và phiếu chuyển trong một kho vật lý cũng có cột Thực xuất ở hộp xác nhận. Không có cột này: hàng đi từ Kho
cảng hoặc Đang vận chuyển, phiếu nhận, phiếu ghi nhận nội bộ, phiếu hủy, phiếu máy tự lập.

### 1.3. Nhận hàng (thủ kho kho đến)

Người bấm được: thủ kho của kho đến và quản lý kho. Thủ kho kho khác không thấy nút.

1. Mở phiếu gửi (từ chuông, hoặc danh sách phiếu kho lọc *Kho đến*), bấm **Nhận hàng**.
2. Hộp *Nhận hàng tại BS*:
   - **Ngày nhận**: mặc định hôm nay. Chọn sớm hơn ngày phiếu gửi thì máy chặn: *Ngày phiếu không được sớm hơn ngày phiếu gửi*.
   - **Ngăn nhận hàng dùng được**: máy điền sẵn (ngăn người lập đã chọn, hoặc ngăn lần nhận trước của chuyến, hoặc ngăn
     Dùng được). Kho đến chỉ có một ngăn Dùng được thì ô ghi tên kho, ví dụ *BS*; kho cũ còn nhiều ngăn dùng được thì ghi
     *BS › tên ngăn*. Ô này không có ngăn Lỗi.
   - **Ghi chú lúc nhận**: ví dụ *Xe 65C-123.45, 2 thùng móp*.
3. Mỗi dòng có các cột *Đã gửi · Đã nhận · Còn phải nhận*. Gõ:
   - **Nhận dùng được**: hàng tốt vào ngăn vừa chọn.
   - **Nhận lỗi**: hàng hỏng, máy tự đưa vào ngăn *Lỗi* của BS. BS chưa có ngăn Lỗi thì dòng báo đỏ *BS chưa có ngăn Lỗi;
     thêm ở màn Danh mục kho*.
   - Ô số để trống lúc mở hộp. Nhận đủ hết thì bấm **Đủ như phiếu**: máy điền *Nhận dùng được* bằng số còn phải nhận ở mọi dòng.
4. Còn thiếu (còn phải nhận lớn hơn dùng được cộng lỗi) thì phải chọn ở cột **Phần còn thiếu**:
   - **Vẫn còn đang đi**: hàng đến sau, phiếu gửi giữ trạng thái Đang vận chuyển, lần sau bấm Nhận hàng tiếp.
   - **Hao hụt**: hàng mất trên đường, máy lập phiếu xuất hao hụt ở Đang vận chuyển.
5. Khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* đọc lại trước khi bấm. Ví dụ gửi 96, nhận 90 tốt, 4 lỗi, 2 hao hụt:
   - Phiếu nhận 90 vào *BS*, giá theo phiếu gửi.
   - Phiếu nhận 4 vào ngăn Lỗi của BS.
   - Phiếu xuất hao hụt 2 ở Đang vận chuyển.
6. Bấm **Xác nhận nhận hàng**. Chưa chắc thì bấm **Để sau**, chưa có gì được ghi.

Một dòng không gõ gì thì lần này coi như chưa nhận dòng đó, không bắt chọn cách xử lý.

### 1.4. Hủy trong một chuyến

Bấm **Hủy phiếu** mở hộp: ghi **Lý do hủy**, chọn **Ngày của phiếu hủy** (*Hôm nay*, hoặc *Ngày phiếu gốc* nếu tháng đó còn mở).
Máy lập một phiếu hủy ngược lại và xác nhận ngay. **Người hủy phải khác người lập phiếu**: chị Lan lập phiếu gửi thì quản lý kho hủy,
không phải chị Lan.

| Muốn hủy | Làm thế nào |
|---|---|
| Phiếu gửi chưa ai nhận | Mở phiếu gửi, **Hủy phiếu**. Hàng về lại kho đi |
| Phiếu gửi đã có phiếu nhận | Không hủy được ngay: máy báo *Phiếu gửi đã có phiếu nhận ...; hủy các phiếu nhận trước*. Hủy từng phiếu nhận (mở từ dòng *Phiếu của chuyến*) rồi mới hủy phiếu gửi |
| Một lần nhận ghi sai số | Hủy phiếu nhận đó. Chuyến mở lại, hàng về Đang vận chuyển, bấm **Nhận hàng** ghi lại |

Thủ kho không có quyền hủy phiếu đã xác nhận; việc hủy do quản lý kho làm.

## 2. Chuyển hàng sang kho Hủy (chờ tiêu hủy)

Hàng hỏng không dùng được nữa thì đưa vào ngăn **Chờ hủy** của chính kho vật lý đó, chờ lập biên bản tiêu hủy. Giá trị hàng trong
ngăn Chờ hủy không tính vào giá trị tồn (thẻ *Giá trị chờ tiêu hủy (không tính)* ở màn Tồn kho).

### 2.1. Lập phiếu chuyển hủy từ màn Tồn kho

1. Màn *Kho › Tồn kho*, chọn cách xem **Theo kho** (mỗi mã, mỗi kho một dòng).
2. Bấm **Chọn để chuyển hủy**. Mỗi dòng giờ là một dòng tồn riêng (công ty, lô, tình trạng hàng), có ô tick ở cột *Chọn*.
3. Tick các dòng của **cùng một ngăn và cùng một công ty**. Dải vàng phía trên ghi *Đã chọn 3 dòng · AGRI › Lỗi · Dego Organic*.
   Không tick được: hàng giữ hộ, hàng ở kho hệ thống, hàng đã ở kho Hủy, dòng tồn 0.
4. Bấm **Chuyển hủy**. Kho vật lý chưa có ngăn Hủy thì nút mờ, rê chuột vào để xem lý do.
5. Hộp *Lập phiếu chuyển hủy*:
   - **Ngăn đi** điền sẵn; **Ngăn đến** là ngăn Hủy (có hai kho Hủy thì chọn một).
   - Cột **Số chuyển hủy** mặc định bằng hết tồn của dòng; sửa nếu chỉ hủy một phần. Tổng số lượng và giá trị hiện dưới bảng để
     soát lại.
   - Ô **Lý do** bắt buộc, ví dụ *Chai móp khi bốc xếp, phát hiện lúc kiểm đầu ca*.
6. Bấm **Lập phiếu**. Máy lập **phiếu nháp** và mở luôn phiếu đó. Hàng chưa đổi chỗ.
7. Thủ kho mở phiếu, bấm **Lưu và xác nhận** (một lần bấm thay cho Lưu nháp rồi Xác nhận). Có cảnh báo thì máy vẫn mở hộp xác
   nhận như thường.

Lập tay cũng được: **Tạo phiếu** › **Phiếu chuyển**, Loại nhập xuất **Chuyển chờ hủy** (hoặc **Phát hiện lỗi** để đưa vào ngăn
Lỗi), chọn **Kho** là kho vật lý, chọn ngăn ở ô **Lấy từ**, ghi lý do ở ô **Ghi chú**. Ô Kho đến ẩn, ô **Đưa vào** ghi *Chờ hủy*.
Phiếu chuyển có một đầu là ngăn Lỗi hay ngăn Chờ hủy mà để trống Ghi chú thì không xác nhận được. Hàng chỉ vào ngăn Chờ hủy bằng
loại *Chuyển chờ hủy*: loại khác máy báo *Hàng vào kho Chờ hủy phải đi bằng phiếu hủy (Chuyển chờ hủy)*.

### 2.2. Hàng đã vào kho Hủy

- **Không chuyển ngược ra được.** Mọi phiếu chuyển, phiếu xuất thường đi từ ngăn Chờ hủy đều bị chặn: *Hàng ở ngăn Chờ hủy chỉ
  ra bằng phiếu xuất hủy kèm biên bản; không chuyển ngược lại được*.
- Tiêu hủy xong thì lập **Phiếu xuất**, loại **Xuất hủy**, ô **Kho** chọn kho vật lý; ô **Lấy từ** tự là *Chờ hủy* (chỉ xem). Đính
  kèm biên bản tiêu hủy. Quên đính kèm thì máy
  cảnh báo *Phiếu xuất hủy chưa đính kèm biên bản tiêu hủy* (vẫn cho xác nhận).
- Đưa nhầm vào ngăn Chờ hủy: **hủy phiếu chuyển hủy** đó. Việc này cần quyền riêng *hủy phiếu đưa vào kho Hủy*; vai thủ kho không có
  nên không thấy nút. Khi hủy, máy báo *Hàng sẽ ra khỏi kho Hủy về lại AGRI › Lỗi* rồi mới làm.

## 3. In phiếu kho

Mở phiếu, bấm **In phiếu**: trang in mở ở tab mới, có nút **In / Lưu PDF** và **Đóng**. Phiếu *ghi nhận nội bộ* không có nút in.

### 3.1. Mẫu in

Máy tự mở mẫu hợp với loại phiếu. Ô **Mẫu in** ở đầu trang cho đổi sang mẫu khác của cùng phiếu, và chọn một trong ba cách in.

| Phiếu | Mẫu mở sẵn | Đổi được sang |
|---|---|---|
| Phiếu nhập | Phiếu đề nghị nhập kho | Phiếu kho (mẫu chung) |
| Phiếu xuất các loại khác (xuất sản xuất, cho tặng, mẫu thử, hủy, trả nhà cung cấp...) | Phiếu đề nghị xuất kho | Đưa vào chi phí, Xuất bán hàng nội bộ, Mẫu chung |
| Xuất đưa vào chi phí, xuất hao hụt | Phiếu đề nghị đưa vào chi phí | Đề nghị xuất kho, Mẫu chung |
| Xuất bán nội bộ, xuất bán cho nơi gia công | Phiếu đề nghị xuất bán hàng nội bộ | Đề nghị xuất kho, Mẫu chung |
| Chuyển trong một kho vật lý (Xử lý xong, Kiểm đạt...) | Phiếu đề nghị chuyển kho | Mẫu chung |
| Chuyển vào ngăn Lỗi / Chờ hủy cùng kho (Phát hiện lỗi, Chuyển chờ hủy) | Phiếu chuyển hàng chờ hủy / hàng lỗi | Đề nghị chuyển kho |
| Chuyển giữa hai kho vật lý (phiếu gửi, phiếu nhận) | Bộ phiếu xuất kho và phiếu nhập kho | Đề nghị chuyển kho |
| Phiếu điều chỉnh, phiếu hủy, ghi nhận nội bộ | Phiếu kho (mẫu chung) | (không đổi) |

Ba cách in:

- **Mẫu thường – có chữ ký**: in tên, ảnh chữ ký, giờ của người đã bấm hoặc đã duyệt.
- **Mẫu thường – không chữ ký**: giữ ô ký trống để ký tay.
- **Mẫu thuế**: như không chữ ký, bỏ thêm các dòng nội bộ (ghi chú dòng, dòng phụ *chuyến PC...* dưới tiêu đề, cột nội bộ của
  chuyến, ghi chú lúc nhận).

### 3.2. Ai ký ô nào

- Ô **Thủ kho**, **Thủ kho xuất**, **Thủ kho nhập**: người **đã bấm** xác nhận hoặc nhận hàng. Quản lý kho nhận thay thì in tên quản
  lý. Một người giữ cả hai kho vẫn ký hai ô.
- Ô **Kế toán**, **Trưởng bộ phận**, **Giám đốc**: người đã duyệt trong **lần gửi duyệt gần nhất** của phiếu. Lần đó đã rút lại thì
  ô để trống.
- Ô **Người lập**: tên người lập, không ghi giờ.
- Ô **Người kiểm hàng** (phiếu chuyển lỗi / hủy): luôn trống để ký tay.
- Ô **Bộ phận liên quan** (đề nghị xuất kho, xuất bán hàng nội bộ), ô **Người nhận hàng** (đề nghị chuyển kho, bộ hai tờ, xuất bán hàng nội bộ) và ô **Thủ kho** của mẫu xuất bán hàng nội bộ luôn để trống để ký tay.

### 3.3. Bộ hai tờ của chuyến giữa hai kho

In từ phiếu gửi ra hai tờ: **Phiếu xuất kho** và **Phiếu nhập kho**, cùng sáu ô ký theo cùng thứ tự.

- **Chưa nhận lần nào**: chân trang ghi *Bản đi đường, in lúc xuất kho; bản lưu là bản in sau khi nhận hàng*. Tờ nhập để trống cột
  nhận để ghi tay khi hàng tới. Bản này đi theo xe.
- **Đã nhận** (hoặc cả chuyến đã ghi hao hụt): là **bản lưu**. Tờ nhập có số dùng được, số lỗi, chênh lệch, cách xử lý phần thiếu,
  ngăn nhận, ghi chú lúc nhận.
- In từ **một phiếu nhận** chỉ ra tờ nhập của riêng lần nhận đó; nút **In cả bộ của chuyến** mở lại bộ hai tờ.

### 3.4. Giá trên bản in

- Người không có quyền xem giá: bản in không có cột đơn giá, thành tiền; không có ô *In giá*.
- Người có quyền: ô **In giá** bật sẵn, trừ **bộ hai tờ** và phiếu dính **nơi gia công** (bật sẵn thì giá lộ ra giấy đi theo xe
  hoặc giấy gửi nhà gia công). Muốn in giá thì tick ô này.

### 3.5. Phiếu nháp, phiếu đã hủy, phiếu kho mẫu chung

- **Phiếu nháp**: in được, có chữ *NHÁP*, số phiếu và ngày kèm *(nháp)*, dòng *Phiếu chưa xác nhận, số lượng và giá là tạm tính*;
  cột số thực để trống (cả hai tờ của bộ phiếu chuyển) để thủ kho ghi tay khi bốc hàng.
- **Phiếu đã hủy**: in có dòng **ĐÃ HỦY** đầu tờ; phiếu gửi đã hủy không in *Bản đi đường*.
- **Mẫu chung** ghi số lượng và thành tiền **có dấu**: hàng vào dương, hàng ra âm. Ví dụ phiếu kiểm kê tăng 2, giảm 3 (giá 10.000)
  in *+20.000* và *-30.000*, tổng *-10.000*. Phiếu hủy của một phiếu nhập 5 thùng in *-5*.

## 4. Câu hay hỏi

| Hỏi | Đáp |
|---|---|
| Thủ kho kho đến không nhận được chuông | Kiểm thủ kho đã được gán ở kho vật lý đến (bài 05 mục 2) và vai có quyền nhận hàng |
| Hủy phiếu bị báo *Người hủy phiếu phải khác người lập phiếu* | Nhờ người khác có quyền hủy (quản lý kho) bấm |
| Không thấy nút **Nhận hàng** | Chỉ thủ kho của **kho đến** và quản lý kho thấy; phiếu phải đã xác nhận xuất và còn hàng chưa nhận |
| Lưu phiếu chuyển giữa hai kho bị báo *đi hai bước* | Phiếu cũ lưu trước 19/12 còn kho đến là ngăn của kho vật lý khác. Bấm **Lưu** để máy đổi phiếu sang dạng gửi qua Đang vận chuyển |
| Ô Kho không còn *AGRI › Lỗi* để chọn | Từ 19/12 ô Kho chỉ có kho vật lý. Chọn *AGRI*, rồi chọn *Lỗi* ở ô **Lấy từ**; loại đã gắn ngăn thì ô Lấy từ chỉ xem |
| Dưới ô Lấy từ báo *Kho X chưa có ngăn ...* | Kho vật lý đó chưa có ngăn loại này. Nhờ quản trị thêm ở Danh mục kho, hoặc chọn kho khác |
| Xác nhận bị cảnh báo *Loại ... lấy hàng ở ngăn ..., phiếu đang lấy ở ngăn ...* (luật 40) | Phiếu nháp lập trước 19/12. Chọn lại Kho hoặc Loại nhập xuất rồi lưu để máy đặt đúng ngăn; cảnh báo không chặn xác nhận |
| Đã nhận nhầm ngăn | Hủy phiếu nhận đó (quản lý kho), rồi bấm Nhận hàng lại |
| Bản in không có giá dù đã tick | Người in không có quyền xem giá ở công ty của phiếu |
| Phiếu bán nội bộ in ô *Kho nhận* trống | Ô này lấy kho của phiếu *Nhập mua nội bộ* bên mua có chứng từ gốc là phiếu xuất này; bên mua chưa lập hoặc chưa xác nhận thì để trống |
