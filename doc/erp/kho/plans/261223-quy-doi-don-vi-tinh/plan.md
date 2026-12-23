# KHO: QUY ĐỔI ĐƠN VỊ TÍNH GIỮA ĐƠN MUA, NHẬN HÀNG VÀ TỒN KHO

| | |
|---|---|
| Bản | 0.1 (thiết kế thử, chờ chủ dự án duyệt; chưa có người rà độc lập) |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | chờ duyệt |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án nêu 23/12/2026: đặt theo cái mà nhập theo thùng, cần quy đổi như ERPNext, xem lại phần quy đổi đã có trên Sản phẩm |
| Đi cùng | [Thiết kế đơn vị tính và hệ số quy đổi](../../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) (07/12), [nhận hàng theo ĐMH](../../chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md) mục 8.5 |

## 1. Mục đích

- Đặt mua theo đơn vị này, nhận theo đơn vị khác, tồn kho luôn ra đúng một đơn vị.
- Khai hệ số **một lần** cho mỗi mã, lần sau máy tự điền, người nhập sửa được.
- Số *ĐMH đang về* và *Cần đặt thêm* tính theo đơn vị tồn, không cộng thùng với cái.
- Thiếu hệ số thì không chặn đặt mua, chỉ nói rõ là chưa quy đổi.

## 2. Hiện đang có gì

| Chỗ | Có gì | Kho, đơn mua có dùng không |
|---|---|---|
| Danh mục Đơn vị | Hệ số chung của đơn vị đo lường: 1 Kg = 1.000 Gram, Tấn; Lít, ML; m, cm, mm | **Không**. Chỉ tính chất sản phẩm và định mức dùng |
| Sản phẩm, thẻ Mã nhà cung cấp | Đơn vị bên họ và hệ số ra đơn vị tồn, theo từng nhà cung cấp | **Không** |
| Định mức | Quy cách thùng, quy cách hộp của thành phẩm | Không, và không cần: đó là số để sản xuất |
| Hộp Ghi lần nhận | Thủ kho gõ hệ số khi hai đơn vị khác nhau, máy nhớ lần trước | Có, nhưng Kg và Gram cũng bắt gõ tay |
| Dòng phiếu kho, *Nhập theo đơn vị khác* | Chọn đơn vị, gõ số và hệ số | Có, hệ số gõ tay |
| **Sản phẩm: mã này 1 thùng bằng bao nhiêu cái** | **Chưa có** | |

Bảng quy đổi theo mã đã vẽ ngày 07/12 (`tab_product_unit`), ngày 10/12 bỏ vì quy cách thùng của thành phẩm chuyển sang định
mức. Vật tư, nguyên liệu mua về không có định mức nên vẫn thiếu chỗ khai. Bản này đưa bảng đó trở lại, dùng cho mua và kho.

Số liệu đọc trên prod ngày 23/12/2026:

| Việc | Số |
|---|---|
| Dòng ĐMH | 1.118 |
| Dòng có đơn vị khác đơn vị của mã | 188, trong đó 174 là Kg và Gram |
| Trong số đó còn phải nhận | 28, trong đó 25 là Kg và Gram |
| Lần giao có đơn vị vận chuyển khác đơn vị của dòng | **681 trên 960** (Chuyến 383, Kiện 282, tấn 15, m2 1) |
| Mã đã có ĐMH mà chưa khai đơn vị | 203 trên 635 |

Nghĩa là: chỉ cần dùng hệ số chung có sẵn là hết khoảng chín phần mười ca lệch của dòng đơn; phần đóng gói (Thùng, Cuộn, Hộp) ít
mã hơn, khai dần được.

## 3. Lỗi tìm thấy khi kiểm: Kho hiểu nhầm đơn vị vận chuyển

Mỗi lần giao trên đơn mua có hai số **khác đơn vị nhau**:

- *SL gửi* và *đơn vị vận chuyển*: 12 Kiện, 1 Chuyến. Dùng để tính cước xe.
- *SL nhận*: 2.160, theo đơn vị của **dòng đơn** (Cái). Thu mua luôn cộng số này vào *Đã nhận* của dòng.

Kho lại lấy đơn vị vận chuyển làm đơn vị của số nhận. Ví dụ thật trên dev, PO00346 đặt 300 Cái, lần giao ghi 3 Kiện: hộp Ghi lần
nhận hỏi *Số lượng (Kiện)*, điền sẵn 3, ghi *còn thiếu 3 Kiện*. Xác nhận thành công thì đơn thành đã nhận 3 trên 300.

| Chỗ sai | Hậu quả |
|---|---|
| `po_unit_of` (`stock/po_receipt_sync.py`), `_delivery` (`goods_receipt/receiving_serializer.py`), luật 12 (`stock/rules.py`) | Hỏi sai đơn vị, bắt nhập hệ số Kiện hoặc Chuyến; số nhận ghi về đơn bị lẫn kiện với cái |
| `split_remaining` (`stock/incoming_split.py`) | So 12 kiện với 2.160 cái nên chia nhầm phần còn về giữa các kho |
| *Còn thiếu*, *Hẹn giao gần nhất*, lọc trễ hẹn (`_next_promise`, `_open_delivery_where`) | 3 kiện nhận được 5 cái đã coi là đủ |

Phải sửa trước khi mở Kho trên prod, vì bảy trên mười lần giao rơi vào ca này. Bốn đơn DEMO không có lần giao ghi sẵn nên không
dính; khi demo **không dùng đơn thật có lần giao ghi Kiện hoặc Chuyến**.

## 4. ERPNext làm thế nào, mình lấy gì

| ERPNext | Bản này |
|---|---|
| Mỗi mặt hàng có bảng đơn vị kèm hệ số ra đơn vị tồn | Lấy: bảng quy đổi trên Sản phẩm |
| Bảng hệ số chung cho đơn vị đo lường | Đã có ở Danh mục Đơn vị, chỉ cần dùng |
| Dòng chứng từ giữ số, hệ số, số theo đơn vị tồn; đổi hệ số trên mặt hàng không đổi chứng từ cũ | Lấy: dòng ĐMH giữ thêm hệ số; dòng phiếu kho đã giữ đủ |
| Sổ kho và số đang đặt đều theo đơn vị tồn | Lấy |
| Đơn vị mặc định khi mua, khi bán | Để sau |
| Nhận hàng chọn đơn vị khác đơn vị trên đơn | Lấy |

## 5. Thiết kế

### 5.1. Mỗi con số có đúng một đơn vị

| Số | Đơn vị |
|---|---|
| SL đặt, đã nhận, còn lại của dòng ĐMH; SL nhận của lần giao | Đơn vị của dòng ĐMH |
| SL gửi của lần giao | Đơn vị vận chuyển, chỉ để tính cước và để xem |
| Tồn, sổ kho, ĐMH đang về, Cần đặt thêm, mức tối thiểu | Đơn vị tồn của mã |

### 5.2. Bảng quy đổi theo mã: `tab_product_unit`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| product_id | BIGINT, khóa ngoài `tab_product` | |
| unit_id | BIGINT, khóa ngoài `tab_unit` | Khác đơn vị tồn của mã |
| factor | DECIMAL(18,6) | 1 đơn vị này bằng bao nhiêu đơn vị tồn, lớn hơn 0 |
| cột người tạo, người sửa | | Như mọi bảng |

Khóa duy nhất `(product_id, unit_id)`. Đơn vị cùng nhóm đo lường với đơn vị tồn (Kg và Gram) không cho khai ở đây vì đã có hệ số
chung. Mã chưa có tồn mà đổi đơn vị tồn thì máy báo và xóa các dòng quy đổi cũ, vì hệ số cũ không còn nghĩa; mã đã có tồn thì vẫn
bị chặn đổi như hiện nay.

### 5.3. Một hàm tìm hệ số, mọi nơi gọi chung

`find_factor(mã, đơn vị, nhà cung cấp)`, dừng ở dòng đầu tiên có:

| Thứ tự | Nguồn | Ví dụ |
|---|---|---|
| 1 | Trùng đơn vị tồn | Cái, hệ số 1 |
| 2 | Cặp mã nhà cung cấp **đã duyệt**, cùng đơn vị, ưu tiên dòng mặc định | Nhà cung cấp B: 1 Thùng = 30 Cái |
| 3 | Bảng quy đổi của mã | 1 Thùng = 24 Cái |
| 4 | Hệ số chung của đơn vị đo lường | 1 Kg = 1.000 Gram |
| 5 | Hệ số lần nhận trước | Chỉ gợi ý, người nhận xem lại |
| | Không có | Trả *chưa quy đổi*, không tự coi là 1 |

### 5.4. Dòng ĐMH thêm một cột `stock_factor`

DECIMAL(18,6), trống được, chỉ thêm cột nên không đụng dữ liệu cũ.

- Chọn mã và đơn vị thì máy điền theo 5.3. Dưới ô số lượng hiện *= 240 Cái*.
- Không tìm ra thì hiện ô *1 Thùng = ? Cái*, **không bắt buộc**.
- Người mua sửa được hệ số của riêng đơn đó. Sửa bảng của mã về sau không đổi đơn cũ.
- Đơn cũ để trống: lúc đọc thì tìm theo 5.3.
- Đơn giá, thành tiền, công nợ giữ nguyên theo đơn vị đặt.

### 5.5. Nhận hàng: chọn được đơn vị

Ô *Số lượng* có thêm ô chọn đơn vị. Mặc định là đơn vị của dòng ĐMH; chọn được đơn vị tồn, đơn vị đã khai cho mã, hoặc đơn vị khác.

Ví dụ đặt 480 Cái, xe chở tới 10 thùng, mỗi thùng 24 cái:

| Ô | Giá trị |
|---|---|
| Số lượng | 10, chọn Thùng |
| Hệ số (máy điền, sửa được) | 1 Thùng = 24 Cái |
| Dòng chữ dưới ô | Vào kho 240 Cái. Đơn còn 240 Cái |

Lần đầu mã chưa có hệ số thì người nhận gõ một lần, máy **lưu luôn vào bảng quy đổi của mã** và ghi nhật ký. Mã đã có hệ số mà lần
này gõ khác (thùng này 20 cái) thì chỉ áp cho lần nhận này, không sửa bảng của mã. Lô và seri chia theo đơn vị đang chọn như hiện nay.

Lần giao ghi *3 Kiện* thì chỉ hiện để đối chiếu với xe, không điền sẵn vào ô số lượng. Ô số lượng điền sẵn phần còn lại của dòng.

### 5.6. Ghi số nhận về đơn

Số nhận đổi về đơn vị của dòng: `số theo đơn vị tồn ÷ hệ số của dòng ĐMH`, ba số lẻ. Đặt 20 Thùng (24 cái) mà nhận 100 Cái thì
đơn ghi 4,167 Thùng. Phần còn lại không quá 0,001 thì coi là nhận đủ, tránh treo đơn vì số lẻ. Sổ kho luôn ghi đúng 100 Cái.
Chưa có hệ số của dòng thì dùng 5.3; vẫn không có thì hộp nhận hàng hỏi.

### 5.7. ĐMH đang về và Cần đặt thêm

- Mỗi dòng nhân hệ số rồi mới cộng: còn 10 Thùng thành 240 Cái.
- Dòng chưa có hệ số thì **không cộng, không trừ vào Cần đặt thêm**, ghi riêng bên dưới: *và 10 Thùng chưa quy đổi*. Bấm vào mở đơn
  để điền hệ số.
- Bảng *Đơn mua hàng có mã này* hiện cả hai: *10 Thùng (240 Cái)*.
- Chia phần còn về theo kho: SL gửi chỉ dùng khi đơn vị vận chuyển trùng đơn vị dòng. Khác đơn vị thì lần giao đó nhận hết phần còn
  lại sau khi trừ các lần giao tính được; nhiều lần giao như vậy thì thuộc kho của lần giao đầu tiên chưa nhận gì.

### 5.8. Ngoài phạm vi

Đơn vị mặc định khi mua, khi bán; mã vạch theo thùng; so giá mua giữa các đơn vị; tự chép quy cách thùng từ định mức; xem tồn cùng lúc
hai đơn vị.

## 6. Ví dụ để nghiệm thu

| # | Ca | Phải ra |
|---|---|---|
| 1 | Đặt 5 Kg, mã tồn theo Gram, chưa khai gì | Đang về 5.000 Gram; nhận 5 Kg vào kho 5.000 Gram, không hỏi hệ số |
| 2 | Đặt 480 Cái, nhận 10 Thùng, mã khai 1 Thùng = 24 | Kho cộng 240 Cái, đơn còn 240 Cái |
| 3 | Đặt 10 Thùng, mã tồn theo Cái, chưa khai | Đang về ghi *và 10 Thùng chưa quy đổi*; Cần đặt thêm không trừ |
| 4 | Ca 3, thủ kho nhận 4 Thùng và gõ 24 | Kho cộng 96 Cái; mã có dòng 1 Thùng = 24; đang về thành 144 Cái |
| 5 | Đặt 300 Cái, lần giao ghi 3 Kiện | Hộp hỏi theo Cái, điền sẵn 300; nhận 300 thì đơn đủ |
| 6 | Đặt 20 Thùng (24), nhận 100 Cái rồi 380 Cái | Đơn ghi 4,167 rồi đủ 20 Thùng; kho 480 Cái |
| 7 | Bảng của mã sửa từ 24 thành 20 | Đơn và phiếu cũ giữ 24, đơn mới lấy 20 |
| 8 | Hủy phiếu nhận của ca 2 | Kho trừ 240 Cái, đơn trở lại còn 480 Cái |
| 9 | Dòng 2.000 Cái kho A, lần giao 12 Kiện về kho B, chưa nhận | Còn về 2.000 Cái ở kho B, 0 ở kho A |

## 7. Chia đợt

| Đợt | Làm gì | Đụng dữ liệu | Khu |
|---|---|---|---|
| 1 | Sửa mục 3; hàm 5.3 với nguồn 1, 2, 4, 5; mục 5.6, 5.7 | Không thêm bảng, cột | Kho, nhận hàng |
| 2 | Bảng `tab_product_unit`, khối *Đơn vị quy đổi* trên màn Sản phẩm; cột `stock_factor` và chữ *= 240 Cái* trên dòng ĐMH; ô chọn đơn vị ở hộp nhận hàng; dòng phiếu kho tự điền hệ số | Một bảng, một cột (chỉ thêm) | Sản phẩm, đơn mua, Kho |

Đợt 1 hết lỗi Kiện, Chuyến và ca Kg, Gram. Đợt 2 cho ca Thùng, Cuộn, Hộp. Trước khi lập trình mỗi đợt: một người khác rà bản này so
với mã nguồn. Đợt 1 phải tìm các lần nhận trên dev đã ghi theo đơn vị vận chuyển để sửa dữ liệu thử.

## 8. Cần chủ dự án chốt

| # | Câu hỏi | Đề nghị |
|---|---|---|
| 1 | Đưa lại bảng quy đổi theo mã trên Sản phẩm (ngày 10/12 đã bỏ), dùng cho mua và kho; quy cách thùng của thành phẩm vẫn ở định mức | Đồng ý |
| 2 | Thủ kho gõ hệ số lần đầu thì máy lưu luôn cho mã; sửa số đã khai thì phải có quyền sửa sản phẩm | Đồng ý |
| 3 | Dòng đơn mua thiếu hệ số vẫn đặt được, chỉ hiện *chưa quy đổi* | Đồng ý |
