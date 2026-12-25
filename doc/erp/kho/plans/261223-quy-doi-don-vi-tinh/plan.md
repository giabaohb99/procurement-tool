# KHO: QUY ĐỔI ĐƠN VỊ TÍNH GIỮA ĐƠN MUA, NHẬN HÀNG VÀ TỒN KHO

| | |
|---|---|
| Bản | 0.6 (25/12: nút *Chọn quy cách* trên dòng chờ thiếu quy cách, mục 5.6; 0.5 25/12: máy nhớ quy cách riêng theo từng nhà cung cấp, mục 5.3 và 5.6; 0.4 23/12: chủ dự án duyệt bản mẫu và cách ghi đơn; 0.3: sửa theo [bản rà độc lập](ra-doc-lap.md); 0.2: thủ kho chọn quy cách lúc nhận hàng, bỏ bảng quy đổi theo mã) |
| Ngày | 25/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Đã chốt |
| Trạng thái kế hoạch | đang làm |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án nêu 23/12/2026: đặt theo cái mà nhập theo thùng, cần quy đổi như ERPNext, xem lại phần quy đổi đã có trên Sản phẩm |
| Đi cùng | [Thiết kế đơn vị tính và hệ số quy đổi](../../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) (07/12), [nhận hàng theo ĐMH](../../chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md) mục 8.5; [hợp đồng API đợt 2](hop-dong-api.md) |

## 1. Mục đích

- Đặt mua theo đơn vị này, nhận theo đơn vị khác, tồn kho luôn ra đúng một đơn vị.
- **Không phải nhập liệu trước** cho từng mã: thủ kho chọn quy cách lúc nhận hàng, máy tự nhân, số ra sửa được.
- Số *ĐMH đang về* và *Cần đặt thêm* tính theo đơn vị tồn, không cộng thùng với cái.
- Thiếu hệ số thì không chặn đặt mua, chỉ nói rõ là chưa quy đổi.

## 2. Hiện đang có gì

| Chỗ | Có gì | Kho, đơn mua có dùng không |
|---|---|---|
| Danh mục Đơn vị | Hệ số chung của đơn vị đo lường: 1 Kg = 1.000 Gram, Tấn; Lít, ML; m, cm, mm | **Không**. Chỉ tính chất sản phẩm và định mức dùng |
| Sản phẩm, thẻ Mã nhà cung cấp | Đơn vị bên họ và hệ số ra đơn vị tồn, theo từng nhà cung cấp | **Không** |
| **Thu mua, Giá nguyên liệu, Định mức bao bì** | Quy cách thùng (chai / thùng) của 999 thành phẩm: 40 (850 mã), 20 (106), 30 (30), 50 (7), 100 (6) | Không |
| Sản xuất, Định mức | Quy cách thùng, quy cách hộp của thành phẩm; chưa có bản nào trên dev và prod | Không |
| Hộp Ghi lần nhận | Thủ kho gõ hệ số khi hai đơn vị khác nhau, máy nhớ lần trước | Có, nhưng Kg và Gram cũng bắt gõ tay |
| Dòng phiếu kho, *Nhập theo đơn vị khác* | Chọn đơn vị, gõ số và hệ số | Có, hệ số gõ tay |
| **Sản phẩm: mã này 1 thùng bằng bao nhiêu cái** | **Chưa có** | |

Quy cách ở *Định mức bao bì* chưa dùng thẳng để nhận hàng mua được, vì hai lý do:

- Nó khai cho **thành phẩm** (HH0418, HH0419...). 1.000 mã đó chưa có mã nào nằm trong danh mục Sản phẩm (đọc dev và prod 23/12/2026).
- Thứ Thu mua đặt về là chai, nắp, nhãn, thùng rỗng, nguyên liệu; các mã này chưa khai quy cách ở đâu cả.

Vì vậy lấy các con số quy cách đó làm **danh sách gợi ý**, không khai theo từng mã.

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
| Mỗi mặt hàng có bảng đơn vị kèm hệ số ra đơn vị tồn | Không lấy: phải nhập liệu cho hàng nghìn mã. Thay bằng chọn quy cách lúc nhận |
| Bảng hệ số chung cho đơn vị đo lường | Đã có ở Danh mục Đơn vị, chỉ cần dùng |
| Dòng chứng từ giữ số, hệ số, số theo đơn vị tồn; đổi hệ số trên mặt hàng không đổi chứng từ cũ | Lấy: dòng phiếu kho đã giữ đủ, không cần thêm cột |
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

### 5.2. Ô chọn quy cách ở hộp Ghi lần nhận

Ví dụ đặt 480 Chai, xe chở tới 10 thùng, mỗi thùng 24 chai:

| Bước | Thủ kho làm | Màn hình |
|---|---|---|
| 1 | Gõ 10, chọn đơn vị **Thùng** | Ô *Quy cách* hiện ra, chỉ còn các quy cách của Thùng |
| 2 | Chọn **1 Thùng = 24 Chai** | Ô *Số vào kho* tự điền 240 Chai |
| 3 | Thùng cuối thiếu 2 chai: sửa 240 thành 238 | Ghi rõ *lệch 2 so với 10 × 24* |
| 4 | Xác nhận | Kho cộng 238 Chai, đơn còn 242 Chai |

- Mở hộp ra là **nhập thẳng**. Nút *Nhập theo quy cách* mở ba ô số kiện hàng, đơn vị đóng gói, quy cách; nút *Nhập thẳng số chai* (theo tên đơn vị
  của mã) quay lại, giữ số vừa tính. Đơn đặt theo Thùng thì mở sẵn phần quy cách.
- Đơn vị mặc định là đơn vị của dòng ĐMH. Nhận đúng đơn vị đó và trùng đơn vị tồn thì ô *Quy cách* không hiện, làm như cũ.
- Ô *Quy cách* gõ tìm được. Chưa có quy cách cần dùng thì gõ số, ví dụ 36, chọn *Dùng 1 Thùng = 36 Chai*. Lần sau số này tự có trong
  danh sách, không cần quyền sửa sản phẩm.
- **Quy cách không bắt buộc.** Vật tư bao bì không có quy cách thì giữ đơn vị của đơn (Cái) và gõ thẳng tổng, không thấy ô *Quy cách*.
  Hàng tới theo kiện, mỗi kiện một số khác nhau: gõ 3, chọn Kiện, để trống *Quy cách*, gõ tổng 2.150 vào *Số vào kho*. Phiếu ghi
  *3 Kiện, không quy cách*; máy không tự chia ra hệ số và không đưa vào danh sách gợi ý.
- Đổi số thùng hay quy cách sau khi đã sửa tay thì máy tính lại số vào kho; số sửa tay không giữ lại.
- Kg với Gram, Lít với ML: máy tự đổi theo hệ số chung, không hỏi quy cách.
- Lần giao ghi *3 Kiện* chỉ hiện để đối chiếu với xe, không điền vào ô số lượng. Ô số lượng điền sẵn phần còn lại của dòng.
- Lô và seri chia theo **số vào kho** (đơn vị tồn) khi có chọn quy cách, vì số này sửa tay được.

Phiếu kho lập tay, mục *Nhập theo đơn vị khác*, dùng cùng ô *Quy cách* này thay cho ô hệ số gõ tay.

### 5.3. Danh sách quy cách lấy từ đâu

Không có bảng riêng. Lọc theo đơn vị vừa chọn. Từ bản 0.5, hộp Ghi lần nhận nhớ quy cách **theo từng nhà cung cấp**, vì cùng một mã mà mỗi nhà
đóng thùng một kiểu. Ví dụ nhà A giao thùng 24, nhà B giao thùng 20: nhận 10 thùng của nhà B mà máy lấy 24 của nhà A thì kho cộng 240 Chai, trong khi
hàng thật chỉ có 200.

Hộp Ghi lần nhận xếp theo thứ tự:

| Thứ tự | Nguồn | Ghi chú |
|---|---|---|
| 1 | Quy cách đã dùng cho **chính mã này với nhà cung cấp trên đơn**, lần gần nhất trước | Chọn sẵn quy cách lần trước |
| 2 | Quy cách của chính mã này với **nhà cung cấp khác** | Chỉ gợi ý, ghi rõ của nhà nào, **không chọn sẵn**. Người không có quyền xem nhà cung cấp thì không thấy tên |
| 3 | Quy cách đã dùng cho mã khác có cùng đơn vị tồn, dùng nhiều trước | Chỉ tính phiếu đã xác nhận, để số gõ nhầm rồi bỏ không vào danh sách |
| 4 | Với đơn vị Thùng: các số đang có ở *Định mức bao bì* (40, 20, 30, 50, 100) | Để ngày đầu danh sách không trống |

- Lần đầu nhận hàng của một nhà cung cấp thì không có số nào chọn sẵn, thủ kho gõ hoặc chọn. Từ lần sau máy nhớ riêng cho nhà đó.
- Chỉ tính **phiếu nhập mua**. Phiếu nhập khác của cùng nhà (hàng trả về, nhập trả) có gõ sai quy cách cũng không tự áp vào lần nhận sau, chỉ nằm trong
  danh sách gợi ý.
- Đơn không ghi nhà cung cấp thì không chọn sẵn.
- Phiếu kho lập tay và Trợ lý không đi từ đơn mua nên giữ luật cũ: chọn sẵn quy cách gần nhất của mã, không phân biệt nhà cung cấp.

### 5.4. Lưu gì

Dòng phiếu kho đã đủ cột: đơn vị giao dịch (Thùng), số theo đơn vị giao dịch (10), hệ số (24), số theo đơn vị tồn (238). Hiện máy chủ
luôn tính lại số tồn bằng 10 × 24, nên phải sửa để **giữ số thủ kho đã chỉnh**. Giao diện đang chạy luôn gửi kèm một số tồn cũ, nên không
được lấy số đó làm số sửa tay: phải có cờ riêng *đã sửa tay* trong yêu cầu gửi lên. Không có cờ thì tự nhân; riêng dòng đã lưu mà đơn vị, số
thùng, hệ số không đổi thì giữ nguyên số đang lưu.
Mọi chỗ đang ngầm coi hai số luôn khớp phải rà lại (lưu nháp, *Thực xuất*, hủy phiếu, tách và gộp lô, sửa số nhận, sửa giá).

### 5.5. Ghi số nhận về đơn

| Dòng ĐMH tính theo | Đơn ghi đã nhận |
|---|---|
| Đơn vị tồn (đặt 480 Chai) | Số vào kho: 238 Chai |
| Đúng đơn vị vừa nhận (đặt 20 Thùng, nhận 10 Thùng) | Số vừa đếm: 10 Thùng, kho vẫn 238 Chai |
| Đơn vị đo lường khác (đặt 5 Kg, tồn Gram) | Đổi theo hệ số chung |
| Đặt 20 Thùng mà muốn đếm theo Chai | Không cho: đếm theo Thùng, số vào kho sửa được. Chia lẻ 80 Chai thành 3,333 Thùng sẽ cộng dồn sai, đơn kẹt không đủ |

Tiền và công nợ tính theo số nhận trên đơn như đang làm, không đổi.

### 5.6. ĐMH đang về và Cần đặt thêm

- Dòng đặt theo đơn vị tồn: cộng thẳng (892 trên 1.118 dòng trên prod đặt theo Cái).
- Đặt theo Kg, Gram: nhân hệ số chung.
- Đặt theo Thùng, Cuộn, Hộp: nhân quy cách lần nhận trước của **chính mã đó, cùng nhà cung cấp trên đơn**. Chưa từng nhận của nhà đó thì không cộng, không trừ vào *Cần đặt
  thêm*, ghi riêng *và 10 Thùng chưa quy đổi*. Vẫn đặt hàng được bình thường.
- Thu mua ghi số nhận thẳng trên đơn thì máy tự lập phiếu nhập, cũng chỉ dùng quy cách của chính nhà cung cấp đó. Chưa có thì không tự áp số của
  nhà khác, phần đó nằm chờ và báo *... chưa biết 1 Thùng bằng bao nhiêu Chai của mã ... với nhà cung cấp này, nên chưa sang sổ kho*. Cách
  chính: bấm *Chọn quy cách* trên dòng chờ ở màn Nhận hàng của đơn, chọn 1 Thùng = 24 Chai rồi bấm *Ghi vào sổ kho*; gợi ý của chính nhà cung cấp lên trước,
  của nhà khác chỉ để tham khảo, kèm tên. Hàng vào sổ đúng một lần, số đã nhận trên đơn giữ nguyên, hệ số thành quy cách của nhà cung cấp đó
  (máy chủ 9961460a3; giao diện a5c43552b). Dự phòng: Thu mua đưa số nhận về như cũ, rồi thủ kho ghi lần nhận kèm quy cách.
- Chia phần còn về theo kho: SL gửi chỉ dùng khi đơn vị vận chuyển trùng đơn vị dòng. Khác đơn vị thì lần giao đó nhận hết phần còn
  lại sau khi trừ các lần giao tính được; nhiều lần giao như vậy thì thuộc kho của lần giao đầu tiên chưa nhận gì.

### 5.8. Ngoài phạm vi

Bảng quy đổi khai trước theo mã; cột hệ số trên dòng ĐMH; đơn vị mặc định khi mua, khi bán; mã vạch theo thùng; so giá mua giữa các đơn vị; xem tồn cùng lúc
hai đơn vị.

## 6. Ví dụ để nghiệm thu

| # | Ca | Phải ra |
|---|---|---|
| 1 | Đặt 5 Kg, mã tồn theo Gram | Đang về 5.000 Gram; nhận 5 Kg vào kho 5.000 Gram, không hỏi quy cách |
| 2 | Đặt 480 Chai, nhận 10 Thùng, chọn 24 | Kho cộng 240 Chai, đơn còn 240 Chai |
| 3 | Ca 2 nhưng sửa 240 thành 238 | Kho cộng 238, đơn còn 242; mở lại phiếu vẫn thấy 10 Thùng, quy cách 24, số 238 |
| 4 | Nhận lần hai cùng mã, **cùng nhà cung cấp**, chọn Thùng | Quy cách 24 chọn sẵn |
| 5 | Chọn Thùng, gõ quy cách mới 36 | Dùng được ngay; xác nhận xong, mã khác chọn Thùng cũng thấy 36 |
| 6 | Chọn Cuộn | Không thấy quy cách của Thùng |
| 7 | Đặt 300 Cái, lần giao ghi 3 Kiện | Hộp hỏi theo Cái, điền sẵn 300; nhận 300 thì đơn đủ |
| 8 | Đặt 20 Thùng, nhận 10 Thùng quy cách 24, sửa còn 238 Chai | Đơn đã nhận 10 Thùng, kho cộng 238 Chai |
| 9 | Đặt 10 Thùng, mã chưa từng nhận | Đang về ghi *và 10 Thùng chưa quy đổi*; đặt hàng không bị chặn |
| 10 | Hủy phiếu nhận của ca 3 | Kho trừ đúng 238, đơn trở lại còn 480 Chai |
| 11 | Vật tư không quy cách, đặt 2.000 Cái, nhận 3 Kiện, để trống quy cách, gõ 2.150 | Kho cộng 2.150 Cái, đơn nhận dư 150 (cảnh báo như hiện nay); danh sách quy cách của Kiện không có thêm số nào |
| 12 | Dòng 2.000 Cái kho A, lần giao 12 Kiện về kho B, chưa nhận | Còn về 2.000 Cái ở kho B, 0 ở kho A |
| 13 | Nhà A đã giao thùng 24. Lần đầu nhận 10 Thùng của nhà B | Không số nào chọn sẵn; 24 có trong danh sách, ghi của nhà A. Gõ 20: kho cộng 200 Chai |
| 14 | Sau ca 13, nhận tiếp của nhà B rồi của nhà A | Đơn nhà B chọn sẵn 20, đơn nhà A chọn sẵn 24 |
| 15 | Nhà A và nhà B **đều** đã giao thùng 24, nhận tiếp của nhà B | Quy cách 24 chọn sẵn, tính là của nhà B |
| 16 | Nhà A đã giao thùng 24, nhà B chưa giao lần nào; đơn nhà B đặt 10 Thùng | Đang về ghi *và 10 Thùng chưa quy đổi*, không tính thành 240 Chai |

## 7. Chia đợt

| Đợt | Làm gì | Đụng dữ liệu |
|---|---|---|
| 1 | Sửa lỗi mục 3; tự đổi Kg và Gram; mục 5.6 | Không |
| 2 | Ô *Quy cách* và số vào kho sửa được, ở hộp Ghi lần nhận và phiếu kho lập tay (mục 5.2 đến 5.5) | Không thêm bảng, cột |

Đợt 1 phải tìm các lần nhận trên dev đã ghi theo đơn vị vận chuyển
để sửa dữ liệu thử.

## 8. Đã chốt

| Ngày | Điều chốt | Nguồn |
|---|---|---|
| 25/12/2026 | Quy cách lần trước nhớ theo từng nhà cung cấp; của nhà khác chỉ gợi ý, không tự áp. Không đổi điều chốt 23/12: vẫn không khai hệ số trước, vẫn chọn lúc nhận | Điều phối (cách làm); Agent 5 lập trình máy chủ c473d1f53, sửa theo rà b3a10ab1c; Agent 2 hộp Ghi lần nhận c2adaa069 |
| 23/12/2026 | Mặc định nhập thẳng theo Chai, Cái; có nút để nhập theo quy cách. Bản mẫu được duyệt | Chủ dự án |
| 23/12/2026 | Đơn đặt 20 Thùng, nhận 10 Thùng thiếu 2 chai: đơn và phiếu nhập ghi đủ 10 Thùng, kho cộng 238 Chai, phiếu ghi rõ thiếu 2 | Chủ dự án |
| 23/12/2026 | Không khai hệ số trước cho từng mã. Thủ kho gõ số thùng, chọn quy cách trong danh sách lọc theo đơn vị, máy tự nhân; số ra sửa được | Chủ dự án |

Bản 0.1 đề nghị bảng quy đổi theo mã (`tab_product_unit`) và cột hệ số trên dòng ĐMH: **bỏ**. Khi nào thành phẩm vào danh mục Sản phẩm
thì xét nối quy cách của *Định mức bao bì* theo đúng mã.

## 9. Xử lý bản rà độc lập

| Phát hiện | Xử lý | Đợt |
|---|---|---|
| N1 Thu mua gõ đã nhận 300 trên lần giao ghi Kiện thì kho cộng 300 × hệ số Kiện | Đơn vị của số nhận luôn là đơn vị dòng đơn | 1 |
| N4 Thu mua giảm số nhận thì máy trừ theo hệ số gần nhất của mã | Dùng tỷ lệ thật của chính lần giao đó; về 0 thì trừ hết đúng số đã vào | 1 |
| N7 Kg với Gram | Tự điền hệ số chung, giữ thành tiền | 1 |
| N8 Máy điền Kiện làm đơn vị tồn của mã | Hết theo N1; dò và sửa dữ liệu dev | 1 |
| N9 Báo cáo so phiếu nhập với đơn mua so hai đơn vị khác nhau | Đổi về cùng đơn vị rồi mới so | 1 |
| N10 Hộp bản cũ gửi hệ số thừa | Báo tải lại trang, không im lặng bỏ | 1 |
| N11, N12, N13 Đang về, hẹn giao, số điền sẵn | Theo đề nghị của bản rà; lần giao cùng đơn vị vẫn điền số của lần giao như cũ | 1 |
| N2, N5, N6, N15, N16 Giữ số sửa tay khi lưu lại, sửa số nhận, thực xuất, chia lô, sao chép | Theo đề nghị của bản rà | 2 |
| N3 Đặt Thùng đếm Chai | Bỏ, xem 5.5 | |
| N7 Đơn giá khi sửa tay | Đơn giá = thành tiền chia số vào kho | 2 |
| N14 Kho chưa bật sổ kho | Ẩn ô *Quy cách* | 2 |
| Hai ô *Số thùng*, *Quy cách thùng* có sẵn trên phiếu | Máy tự điền từ số vừa chọn, ẩn khỏi biểu mẫu | 2 |
| Số gợi ý ngày đầu | Để cố định 20, 30, 40, 50, 100 cho Thùng của mã tồn theo Chai, Cái; không phụ thuộc *Định mức bao bì* | 2 |

## 10. Phiếu nhập phải cho thấy phần thiếu

Nhận 10 Thùng, 1 Thùng = 24 Chai, đếm được 238. Chỗ lưu đã có đủ, phần hiện và phần in chưa có:

| Nơi | Phải ghi |
|---|---|
| Dòng phiếu nhập, hộp chi tiết dòng | 10 Thùng × 24 = 240 Chai, thực nhập 238 Chai, **thiếu 2** |
| Bản in phiếu nhập | Cột số thùng 10; số lượng 238; ghi chú dòng *Thiếu 2 Chai so với 10 Thùng × 24* |
| Lần giao trên đơn mua | Đã nhận 10 Thùng; kèm dòng nhỏ *kho thực nhập 238 Chai, thiếu 2* để Thu mua thấy |

Nhập nhiều hơn quy cách thì cùng cách, chữ *thừa*. Câu thiếu, thừa do máy tính từ số đang lưu, không lưu riêng và không ghi đè ghi chú của thủ kho.
Đơn đặt theo Chai thì đơn đã nhận 238 như bình thường.
