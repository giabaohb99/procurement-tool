# 13 — GIÁ: GIÁ VỐN, BẢNG GIÁ NƠI GIA CÔNG, DUYỆT GIÁ, GIÁ TÍNH THUẾ

| | |
|---|---|
| Bản | 0.4 (cập nhật theo trả lời vòng 2) |
| Ngày | 25/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## Cập nhật theo trả lời vòng 2 (bản 0.4, 25/12/2026)

Phòng Sản xuất trả lời xong vòng 2 ngày 24/12/2026 ([nguyên văn](../nghien-cuu/29-tra-loi-vong-2-2412.md), [đối chiếu với ERP](../nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md)). Bảng này chỉ ghi các ý **không trái**
quyết định cũ; các ý trái quyết định cũ nằm ở mục *Chờ chủ dự án quyết* của bản đối chiếu, tài liệu này chưa đổi theo. Chỗ nào mục này nói
khác thân tài liệu thì **theo mục này**.

| Câu | Phần được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| 5.4 | Mục 3 (cấu trúc giá BTP), mục 4.4 | Hao hụt khi phối **không** cộng vào giá bán thành phẩm; tính vào chi phí của thương hiệu | Bỏ dòng hao hụt phối bật tắt được; chuyển sang lớp C |
| 5.6 | Mục 4.4, câu hỏi 3 | Phí chở nguyên liệu, BTP từ nơi gia công này sang nơi gia công khác: chi phí của thương hiệu, không cộng trực tiếp vào giá BTP | Câu trả lời chưa nói chặng từ kho công ty tới nơi gia công |
| 8.3 | Mục 4.2 | Lượng gửi không cộng hao hụt; hao hụt tính riêng vào chi phí | Công thức mục 4.2 đang nhân % hao hụt vào lượng để tính giá: **chưa đổi**, vì câu 8.3 hỏi về lượng gửi, không hỏi về giá thành phẩm. Phải chốt với phòng trước khi lập trình phần Giá |

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.3, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| SP-6.5 | Giá vốn sản xuất và kinh doanh | Hiện có hai giá; sắp tới **một giá vốn chung**; khoản Kinh doanh cộng thêm tách thành **giá tham chiếu bán**; số cũ giữ hai cột để tra | Khớp hướng M3 |
| SP-6.7 | Giá vốn gắn với gì | Gắn **từng đơn**: mã + nơi gia công + phiên bản định mức + thời điểm; hiện giá thực tế gần nhất; **cảnh báo khi giá mới lệch nhiều** | Thêm ngưỡng lệch (chờ phòng cho số) |
| KHO-6.7 | Giá nhập | Giá tạm khi chưa có hóa đơn; giá về muộn tính lại các phiếu đã xuất của kỳ chưa khóa, nên giá vốn đơn trong kỳ có thể đổi | Giá vốn đơn hiện cờ *có giá tạm* |
| KH-5.1 | Thứ tự làm | Giá vốn làm **sau Kho**, chờ Kế toán chốt cách tính | Lộ trình 26/11 bản 4 |

## 1. Phần này là gì

Tài liệu này mô tả phần **Giá** của phân hệ Sản xuất gia công: giá nhà cung cấp gia công (NCC GC) báo và giá theo hợp đồng,
biểu phí phối trộn và phí sang chai đóng gói, nguồn giá đầu vào (giá nhập kho nguyên liệu, bán thành phẩm, vật tư bao bì),
cách tính giá bán thành phẩm (BTP) và giá thành phẩm (TP), khảo sát và duyệt giá, bảng giá vốn gửi Kinh doanh, duyệt giá đơn
hàng, giá vốn hàng nhập khẩu (chi phí nhập khẩu dự kiến và thực tế theo từng lần nhận), giá trị tồn vật tư bao bì và phí lưu
kho, chi phí sự cố và hàng xử lý lại, phần giá tính thuế (phiếu duyệt giá, định mức thuế, dòng hóa đơn) và báo cáo giá vốn gửi
Kế toán.

Bản 0.2 (07/12/2026) sửa theo đợt rà soát lại giá, sản phẩm, kho: thêm mục 4.6 đến 4.9, sửa mục 3.6 theo mẫu duyệt giá thật,
gỡ mâu thuẫn ở mục 4.4, thêm SX-GV-35 đến SX-GV-38. Bảng điểm rà soát và nơi sửa ở
[`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md).

Nguồn là bộ *Drive QL Giá vốn* (sáu tệp, bản 07/12/2026), quy trình số 3 *Khảo sát và tính giá vốn* trong tệp *QUY TRÌNH SẢN
XUẤT*, phần giá của quy trình điều phối thành phẩm và quy trình quản lý dữ liệu, cùng câu trả lời vòng 1 của phòng. Dữ liệu
trong các tệp phần lớn là **mẫu và ví dụ**; tài liệu chỉ rút cấu trúc, công thức và quy định. Phần công nợ, đối chiếu công nợ,
thanh toán, dự chi nằm ở phần Công nợ (SX-CN, chưa viết); ở đây chỉ nêu chỗ giá nối sang.

Bối cảnh: phần lớn hàng gia công bên ngoài; nhà máy riêng của DEGO (Cần Thơ, Đồng Tháp) nhận đơn như một nơi gia công. Giá một thành phẩm ghép từ ruột (BTP), bao bì (VTBB), phí gia công của nơi gia công và chi
phí khác; **phần nào nơi gia công tự lo thì đã nằm trong giá nơi gia công báo**, phần nào DEGO mang sang thì DEGO tự tính. Vì
vậy giá vốn đi liền với định mức và cấu thành (xem [`11-san-pham.md`](11-san-pham.md) mục 3.5). Không có giá vốn chuẩn cố
định cho mã hàng hóa: giá lên xuống liên tục nên được tính lại ở ba lúc (khảo sát, có đơn, hàng về).

---

## 2. Mục đích và người dùng

### 2.1 Mục đích

1. Kinh doanh có **bảng giá vốn đã duyệt**, cập nhật liên tục, để báo giá khách và lên đơn.
2. Mỗi đơn thành phẩm được **duyệt giá trước khi sản xuất**: biên âm hoặc thấp hơn yêu cầu thì Kinh doanh xem lại giá bán.
3. Giá nơi gia công tính tiền **khớp giá đã duyệt**; lệch thì có nguyên nhân và người chốt.
4. Kế toán nhận **hồ sơ giá vốn** đúng hạn và biết khi nào giá đổi.
5. Giữ **lịch sử giá** (không ghi đè) làm căn cứ cho lần khảo sát sau.
6. Giữ **bảo mật giá vốn** giữa các bộ phận.

### 2.2 Người dùng

| Vai trò | Viết tắt | Làm gì ở phần Giá |
|---|---|---|
| Bộ phận Giá vốn | GV | Nhận yêu cầu khảo sát, tính giá BTP và TP, trình duyệt, trả kết quả cho Kinh doanh, giữ bảng giá nơi gia công và biểu phí, cập nhật bảng giá vốn Kinh doanh, duyệt giá đơn hàng, báo Kế toán. |
| Cấp duyệt giá | — | Duyệt giá GV đề xuất (sheet ghi *sếp*; quy trình ghi QLSX ở bước duyệt giá đơn; Kinh doanh hoặc Giám đốc ở bước trả kết quả khảo sát). |
| Kinh doanh | KD | Gửi yêu cầu khảo sát giá, tự tính giá thành phẩm tham khảo trên bảng giá vốn, chọn quy cách và số thùng, báo giá khách; kết thúc hoặc yêu cầu khảo sát thêm. |
| Quản lý dữ liệu | QLDL | Chuẩn hóa mã, tên, số lượng trong yêu cầu khảo sát; lấy giá nơi gia công; kiểm giá nơi gia công tính tiền so với giá đã duyệt; giữ mã số chính sách giá. |
| Điều phối NL / BTP | ĐP NL/BTP | Tính lượng nguyên liệu và giá BTP theo định mức BTP, gửi GV. |
| Điều phối VTBB, Thu mua | ĐP VTBB, TM | Cấp giá vật tư bao bì và nguyên liệu (giá nhập kho, báo giá nhà cung cấp). Thu mua khai mã chi phí nhập khẩu (CPNK) và các khoản chi phí của từng đơn nhập khẩu theo từng lần nhận (mục 4.6). |
| Pháp lý | PL | Cấp phí thuê tên, phí lưu hành, hợp quy; xác định công ty cấu thành và dòng hóa đơn cho phần giá tính thuế. |
| Quản lý sản xuất | QLSX | Duyệt giá đơn hàng; duyệt khi nhận hàng thực tế làm đổi định mức hoặc giá. Ô ký trên phiếu duyệt giá TP xem mục 3.6. |
| Phòng Tài chính kế toán | P TCKT | Nhận hồ sơ giá vốn và sổ thay đổi giá, xác nhận đã nhận; dùng *tổng giá thành phẩm Kinh doanh* để ghi báo cáo kinh doanh. |

---

## 3. Khái niệm

### 3.1 Ba lúc tính giá

| Lúc | Gọi là | Dùng để |
|---|---|---|
| Chưa có đơn, Kinh doanh hỏi giá | Giá khảo sát | Báo giá khách, đưa vào bảng giá vốn Kinh doanh |
| Có đơn, lúc gửi đơn cho nơi gia công | Giá tạm gửi đơn | Có ngay khi đủ định mức BTP, VTBB và phí nơi gia công; GV duyệt **giá TP tạm** để đơn đi tiếp |
| Có đơn, lúc duyệt đơn | Giá duyệt theo đơn (giá dự kiến) | Quyết định có đi đơn không (biên đủ chưa); ghi trên phiếu duyệt giá TP |
| Hàng về, nơi gia công tính tiền | Giá thực tế | Hồ sơ giá vốn gửi Kế toán, đối chiếu công nợ, làm căn cứ khảo sát sau |

Bản 0.1 gộp giá tạm với giá dự kiến. Tài liệu phòng tách **ba trạng thái giá của một đơn** (tạm gửi đơn, duyệt theo đơn, thực
tế); mỗi đơn giữ cả ba và hai cột chênh lệch (duyệt − tạm, thực tế − duyệt). Lệch giữa giá tạm và giá duyệt là câu hỏi vòng 3.

### 3.2 Cấu trúc giá


```
Giá BTP (ruột, theo lít / kg)
  = nguyên liệu cấu thành + phí phối + phụ gia + chi phí khác
  nguyên liệu cấu thành trên 1 lít BTP = lượng NL trên 1.000 lít (từ định mức BTP) × giá NL / 1.000
  BTP nhập khẩu thành phẩm ruột (BTPR) = giá BTPNK + phần chi phí nhập khẩu (CPNK) phân bổ về lít / kg (mục 4.6)

Giá TP (theo đơn vị thành phẩm: chai, gói)
  = giá BTP × dung tích + Σ (giá vật tư × định mức trên 1 TP) + phí sang chai đóng gói + chi phí phụ gia
    + phí phụ kiện theo thùng (màng co, tấm lót thùng) + chi phí khác
  chỉ cộng phần DEGO cấp; phần nơi gia công lo đã nằm trong giá nơi gia công
  giá TP cuối cùng = tổng trên + VAT
```

- **Hao hụt NL khi phối, phí chở giữa các nơi gia công**: **không vào giá BTP** (vòng 2 câu 5.4, 5.6), ghi vào chi phí của thương hiệu.
  Quy trình số 8 mục J.2 ghi khác (có cộng hao hụt khi phối) thì theo câu trả lời vòng 2.
- **Phụ gia ở tầng TP**: mẫu duyệt giá TP có dòng *Chi phí phụ gia* riêng, tức phụ gia có thể thêm khi đóng gói chứ không chỉ
  khi phối BTP. ERP cho phụ gia nằm ở cả hai tầng, mỗi dòng ghi tầng.
- **Phí phụ kiện**: màng co, tấm lót thùng tính theo thùng rồi chia về chai (định mức 1 / quy cách thùng).

Ví dụ trên sheet (số mẫu): định mức 30 kg nguyên liệu cho 1.000 lít, giá nguyên liệu 1.640.000 đ/kg, ra 49.200 đ nguyên liệu
trên 1 lít; cộng phí phối 50.000 đ/lít, giá BTP 99.200 đ/lít.

### 3.3 Giá vốn sản xuất (GVSX), giá vốn kinh doanh (GVKD), giá khách hàng

- **Giá TP SX**: giá vốn theo cách Sản xuất tính (quy cách thực đóng, giá thực tế).
- **Giá TP KD**: giá vốn đưa cho Kinh doanh; báo cáo gửi Kế toán dùng cột này. Vòng 1 trả lời GVKD là giá vốn cộng các khoản
  Kinh doanh tự chọn qua một biểu mẫu.
- **Giá khách hàng**: giá Kinh doanh bán.
- **Biên KD - SX** = giá TP KD − giá TP SX; **biên KH - KD** = giá khách hàng − giá TP KD; mỗi biên có tỷ lệ và thành tiền
  (biên × số lượng).

### 3.4 Bốn mức giá thành phẩm trên bảng giá Kinh doanh

Mức 1 (tiền mặt), mức 1.1 (công nợ), mức 2, mức 3. Ý nghĩa mức 2 và 3 chưa có trong tài liệu (câu hỏi mục 10).

### 3.5 Bảng giá nơi gia công và biểu phí

- **Bảng giá NCC GC**: giá thành phẩm hoặc BTP nơi gia công bán theo hợp đồng; mỗi lần báo giá một dòng, có ngày bắt đầu, ngày
  kết thúc, số lần thay đổi giá, trạng thái (*Đang áp dụng*, *Ngưng áp dụng - có giá mới*), dạng báo giá (theo đơn, kiểm giá,
  tham khảo), cấu thành giá (giá gồm những gì: BTP, phí đóng gói, thùng...), lượng tối thiểu mỗi năm, MOQ, phí phạt, chiết khấu
  hai chiều, số ngày công nợ.
- **Phí phối trộn**: theo nơi gia công + tên pháp lý + dòng V + màu; đơn vị ml, kg hoặc lít; có quy đổi ra giá trên 1 lít / kg.
- **Phí sang chai đóng gói**: theo nơi gia công + loại bao bì (chai tròn, túi chạy màng...) + khoảng dung tích (5 đến 15 ml,
  16 đến 25 ml...); có giá chưa VAT, VAT (8 % trên mẫu), giá đã VAT. Mỗi dòng là một mã PĐG.
- **Mã số chính sách giá**: mã của bộ giá đã đàm phán với nơi gia công; đơn hàng ghi mã này để biết áp giá nào.
- **Dạng báo giá** theo chú giải của bảng giá NCC GC: (1) *GC*: chỉ phí gia công (phí phối, phí sang chai gia công); (2) *Ruột*:
  giá BTP; (3) *BTPCT, TP*: giá trọn gói BTP cấu thành hoặc thành phẩm. Bảng có hai dòng giữ chỗ *Công nợ không xác định* và
  *Thành phẩm không xác định* cho khoản chưa gắn được mã; ERP thay bằng cảnh báo *chưa gắn mã* thay vì mã giả.
- **Căn cứ giá**: mỗi dòng giá ghi số hợp đồng hoặc văn bản (kể cả tin nhắn chốt giá); không có căn cứ thì không duyệt.
- **Lỗi trên bảng giá hiện tại**: đơn giá = đơn giá hợp đồng × 1,05 gõ cứng (câu hỏi 1); ô ngày kết thúc dùng ngày hôm nay nên
  giá cũ luôn *hết hạn hôm nay*. ERP lấy ngày kết thúc = ngày áp dụng của giá mới.
- **Chiết khấu và phạt theo lệnh sản xuất**: % chiết khấu, % phạt tra theo tên pháp lý (chữ hoa) + thể tích + kỳ tháng; vài
  sản phẩm tính theo **số tiền trên một đơn vị** thay vì %; tổng = phạt + chiết khấu. Hiện mới áp một nơi gia công, đếm bằng chai
  (cấn trừ, mới, chiết khấu, mẫu). ERP giữ cả hai kiểu (% hoặc tiền / đơn vị) trên cùng một dòng chính sách.
- **Giá theo ngưỡng sản lượng và theo cách trả**: giá chính sách có thể đổi theo ngưỡng (ví dụ đủ một số thùng); giá tiền mặt
  và giá công nợ là hai giá khác nhau của cùng một mã.
- **Điều khoản hợp đồng làm đổi giá** (ví dụ trên mẫu hợp đồng gia công): truy thu chênh giá khung nếu không đạt sản lượng 12
  tháng; khuyến mãi bằng hàng (ví dụ 10 %); đổi giá khi giá nguyên liệu, bao bì biến động quá một ngưỡng (ví dụ ±5 %); phạt
  theo % giá trị hợp đồng mỗi năm; cọc khuôn in túi; phí tái chế hàng hết hạn; hao hụt nguyên liệu tối đa (ví dụ 0,3 %); bên
  nào trả bốc xếp, vận chuyển, dỡ hàng. ERP ghi các điều khoản này thành trường có cấu trúc trên hợp đồng và cảnh báo khi sắp
  chạm (SX-GV-38).

### 3.6 Phần giá tính thuế

- **Cấu thành nội bộ và cấu thành thuế**: cùng một thành phẩm có hai bộ định mức (xem tệp 11 mục 3.5); giá cũng có hai lớp.
- **Phiếu duyệt giá thành phẩm** (theo *Mẫu duyệt giá TP* thật, thay cho cách gọi *phiếu duyệt giá ba mức* ở bản 0.1):
  - Hai cột giá: **GVSX** và **GVKD**.
  - Các dòng: giá BTP, giá VTBB, phí gia công / đóng gói, chi phí phụ gia, chi phí khác, tổng, thuế VAT, giá TP cuối cùng.
  - **Ba chữ ký**: người lập, người duyệt giá TP, người duyệt đơn hàng. Ai giữ mỗi ô ký chưa rõ (vòng 3).
  - QLDL giữ bản gốc để đối chiếu công nợ.
  - Quy trình số 5 ghi *ba mức* (giá vốn nội bộ, giá vốn tính thuế, giá Kinh doanh bán) do QLSX ký; mẫu thật không có cột giá
    tính thuế. Giá vốn tính thuế đã hỏi ở vòng 2 (câu 5.2); ERP dựng phiếu theo mẫu thật, thêm cột thuế khi có câu trả lời.
- **Phiếu duyệt giá NL / BTP** (mẫu riêng, SX-GV-35):
  - Dòng: nguyên liệu, phí phối, phụ gia, vận chuyển, chi phí khác, tổng, VAT, giá sau VAT (mẫu đánh số nhảy, thiếu dòng 4).
  - Bốn cột so sánh: giá nơi cung cấp báo, GVSX, giá Kinh doanh, giá chốt.
  - Điều kiện: hiệu lực giá, thanh toán, MOQ, thời gian cung ứng, giao hàng, xuất hóa đơn.
  - Định danh: mã BTP nội bộ và mã BTP thuế, công ty cấu thành, công ty nhận hóa đơn, loại *Mua BTP* hay *Phối BTP*.
  - Có vai trò *người kiểm tra giá vốn*; trạng thái *Chờ duyệt*, *Đã duyệt*, *Không duyệt*.
- **Dòng hóa đơn**: chuỗi pháp nhân hóa đơn đi qua (nơi gia công, công ty trung gian, DEGO, thương hiệu). Bán giữa các công ty
  nội bộ có phiếu đề nghị xuất bán và phụ lục bán hàng.
- **Phí thuê tên, phí lưu hành, hợp quy, kiểm nghiệm**: theo tên pháp lý và công ty thuê; **không cộng vào giá vốn**, ghi chi
  phí. Sheet phí thuê tên có cột phân bổ theo công ty nội bộ, thương hiệu (đang để trống), số năm sở hữu, hệ số 1,05 gõ cứng và
  chia đều cho một số cố định; tổng chưa gồm *chi khác* và *còn phải chi*. Cách phân bổ chưa chốt (vòng 3).

---

## 4. Quy tắc

### 4.1 Quy tắc nguồn giá

| Thành phần | Nguồn giá | Ghi chú |
|---|---|---|
| Nguyên liệu, BTP | Giá nhập kho **theo lô** | Có kết quả Lab theo lô. Khi khảo sát, Thu mua cấp giá NL theo báo giá; khi duyệt đơn và tính thực tế, dùng giá lô xuất phối. Hai giá này lệch nhau thì ghi chênh |
| Vật tư bao bì (giá vốn trên sổ) | Giá nhập kho theo **mã đơn mua Misa** | Không có mã đơn Misa thì không tra được giá. Sổ nhập VTBB ghi giá **đã gồm VAT và vận chuyển** (nhập tay) |
| Vật tư bao bì (bảng giá Kinh doanh) | **Giá cao nhất của 3 lần mua gần nhất**, cộng VAT, cộng 2 % hao hụt | Theo tệp *4. Bảng giá vốn kinh doanh* bản 07/12 |
| Vật tư bao bì (các nơi khác) | Sổ tồn VTBB: trung bình cộng giá các lần nhập (mục 4.7); báo cáo VTBB: giá cao nhất; dự trù sự cố: giá × 1,08 × 1,2 | **Bốn cách lấy giá VTBB** đang song song; ERP giữ một quy tắc mặc định và ghi tên quy tắc trên mỗi con số (câu hỏi 6) |
| Phí phối, phí đóng gói | Biểu phí đang áp dụng của nơi gia công | Phí phối tính theo thể tích hoặc khối lượng ruột thực pha; phí theo ml thì × 1.000 ra lít |
| Hàng nhập khẩu | Giá ngoại tệ × tỷ giá + chi phí nhập khẩu; có bản dự kiến và bản thực tế theo từng lần nhận | Khối *Tổng giá vốn* ở tệp 1, gắn mã đơn mua (ĐMH). Quy tắc đủ ở **mục 4.6** |
| Tham số chung | Tỷ giá, cước vận chuyển theo kg, hao hụt theo dạng BTP | Bảng tham số có *từ ngày*, *đến ngày*. Tỷ giá trên sheet là **giá bán ra của ngân hàng**; tỷ giá hải quan và tỷ giá thanh toán là hai số khác (mục 4.6) |

### 4.2 Quy tắc tính lượng cho đơn (bảng giá Kinh doanh)

| Đại lượng | Công thức |
|---|---|
| Số thành phẩm | Số thùng × số chai một thùng |
| Lượng BTP (lít, kg) | Số thành phẩm × dung tích × (1 + % hao hụt BTP); ô trống là 0 % |
| Chai, nhãn, nhãn dán thùng | Số thành phẩm × định mức × (1 + % hao hụt VTBB) |
| Thùng | Số thành phẩm × định mức × (1 + % hao hụt VTBB), làm tròn lên số nguyên |
| Nguyên liệu cần mua cho BTP | Hàm lượng sản phẩm × lượng phối / hàm lượng kỹ thuật của NL; đổi lít sang kg bằng tỷ trọng; NL ngoại tệ nhân tỷ giá; làm tròn lên theo bao, phuy |

% hao hụt mặc định trên sheet: BTP 0 %, VTBB 2 % (thùng cũng cộng 2 %). Con số đúng lấy theo **nơi gia công × thương hiệu ×
nhóm VTBB** ở khối 2 sheet *THÔNG TIN* của sổ VTBB và Data NCC GC; 2 % chỉ là mặc định khi chưa khai. Tính lượng NL hiện thiếu
tỷ trọng, tỷ giá NL ngoại, làm tròn bao / phuy và chưa phân biệt giá công nợ 45 ngày với giá tiền mặt; ERP thêm đủ bốn ô này.

Ví dụ trên sheet: 10 thùng, 240 ml, 40 chai một thùng ra 400 chai, 96 lít BTP, 408 nhãn, 11 thùng.

### 4.3 Quy tắc ghi giá và đổi giá

1. **Không xóa dòng giá cũ, không ghi đè.** Có giá mới thì thêm dòng, dòng cũ ghi ngày kết thúc và trạng thái *Ngưng áp dụng -
   có giá mới*.
2. Giá mới của nơi gia công: GV so giá mới với giá cũ (chênh tiền, chênh %), đề xuất; cấp duyệt chọn **giữ giá cũ**, **áp giá
   mới** hoặc **đàm phán lại**. Chỉ giá đã duyệt mới lên bảng giá Kinh doanh, kèm ngày áp dụng.
3. Mỗi lần duyệt giá ghi một dòng nhật ký (loại, mã, nơi cung cấp, giá cũ, giá đề xuất, giá duyệt, chênh lệch, người duyệt).
4. Mỗi lần giá TP Kinh doanh đổi ghi một dòng sổ thay đổi (giá cũ, giá mới, giá SX mới, lý do, người duyệt) và đánh dấu đã báo
   Kế toán.
5. Điều chỉnh giá đã chốt (vòng 1): nơi gia công báo giá mới khi đơn chưa đóng thì được sửa, ghi lý do; đơn đã đóng thì tìm
   nguyên nhân, nơi gia công xác nhận thì quản lý duyệt giá; tính sai định mức thì tính lại, chờ QLSX duyệt.

### 4.4 Quy tắc khoản cộng và không cộng

Bản 0.1 ghi chung *hao hụt, phí lưu kho, phí phạt không cộng* và *mọi đơn giá đã gồm VAT*; các tài liệu phòng mâu thuẫn với câu
đó ở bốn chỗ (hàng nhập khẩu, phí lưu kho trong giá báo Kinh doanh, phí phạt gửi GV để tính giá, hao hụt khi phối). Bản 0.2 tách
ba lớp để mỗi khoản chỉ nằm một chỗ:

| Lớp | Khoản | Ghi chú |
|---|---|---|
| **A. Giá vốn của đơn** (giá TP SX, giá trị nhập kho thành phẩm) | nguyên liệu, phụ gia, phí phối, VTBB phần DEGO cấp, phí sang chai đóng gói, phí phụ kiện theo thùng, chi phí khác theo đơn (vận chuyển, kiểm nghiệm theo đơn); hao hụt **trong định mức** qua lượng (mục 4.2, còn phải chốt lại) | Không gồm hao hụt khi phối và phí chở giữa các nơi gia công (lớp C) |
| **A1. Ngoại lệ hàng nhập khẩu** | VAT nhập khẩu, cước hãng tàu, hải quan, đường bộ, test chất lượng nhập khẩu, dịch vụ hồ sơ, lưu kho ở cảng, chi tiền hư container, phí khác, lãi trả chậm | Khối *Tổng giá vốn* cộng mọi dòng **kể cả VAT** vào giá / kg của lô nhập; xem mục 4.6. Có vào giá trị tồn hay chỉ vào giá báo Kinh doanh là câu vòng 3 |
| **B. Giá báo Kinh doanh, không vào giá trị tồn** | phí lưu kho tại nơi gia công (tính hằng tháng, Mục lục tệp 2 ghi *tính vào chi phí khi báo giá*); phí phạt dự trù (quy trình số 6 gửi phí phạt cho GV *để tính giá*) | Hai khoản này **không** làm đổi giá trị tồn hay giá nhập kho (tệp 12 mục 2.3), nhưng có thể cộng vào giá vốn Kinh doanh khi báo giá. Cần phòng xác nhận (vòng 3) |
| **C. Không vào giá, đi công nợ hoặc chi phí** | hao hụt **vượt mức** (trừ công nợ nơi gia công); chiết khấu; phí phạt thực tế theo lệnh sản xuất; phí thuê tên, đăng ký danh mục, hợp quy, kiểm nghiệm định kỳ; hoa hồng; lãi quá hạn ngoài hàng nhập khẩu; chi phí sự cố, hủy đơn (mục 4.8); **hao hụt nguyên liệu khi phối**; **phí chở nguyên liệu, BTP từ nơi gia công này sang nơi gia công khác** (vòng 2 câu 5.4, 5.6) | Đi phần Công nợ (SX-CN) hoặc khoản mục chi phí; hai khoản cuối ghi cho **thương hiệu** |

**VAT**: vòng 1 trả lời mọi đơn giá đã gồm VAT, nhưng mẫu duyệt giá cộng VAT ở cuối, biểu phí đóng gói tách VAT, và BTPNK ghi
giá chưa gồm VAT. Quy ước ERP: **mỗi dòng giá lưu giá chưa VAT và % VAT riêng**; giá đã gồm VAT là số tính ra. Giá vốn so sánh
và giá trên phiếu duyệt hiện cả hai. Riêng hàng nhập khẩu, VAT nhập khẩu là một dòng chi phí (lớp A1).

### 4.5 Quy tắc duyệt giá đơn hàng

1. Giá vốn là một trong 7 bộ phận phải duyệt trước khi đơn thành phẩm được lập lệnh sản xuất (5 bộ phận với đơn mua, phối
   NL / BTP).
2. Biên âm hoặc thấp hơn mức yêu cầu thì gửi Kinh doanh xem lại giá bán; Kinh doanh đồng ý thì đi đơn, không thì ngưng hoặc
   hủy.
3. Đơn ngoài dự trù phải cộng thêm 3 ngày để khảo sát giá.
4. Đơn ghi mã số chính sách giá của nơi gia công.
5. Hồ sơ giá vốn gửi Kế toán **trong ngày nhận lệnh sản xuất**; nhận hàng thực tế làm đổi định mức thì tính lại, trình QLSX.
6. Khối *GIÁ VỐN* trên sheet duyệt đơn hiện chỉ có ngày, trạng thái, ghi chú, **không có ô giá số**. ERP lưu giá tạm, giá duyệt
   và biên trên chính dòng duyệt để tra lại được.
7. Khối QLDL trên sheet duyệt đơn ghi *Hóa đơn lấy từ NCC* với ba giá trị: *Thành phẩm*; *Phí sang chai đóng gói*; *Phí sang
   chai đóng gói, thùng*. Giá trị này quyết định dòng nào tính theo giá nơi gia công, dòng nào DEGO tự cộng.
8. Giá khách hàng lấy từ **giá bán thấp nhất** trong chính sách bán hàng của Kinh doanh; Kinh doanh có thể ghi **giá đề xuất**
   trên đơn, GV ghi **giá chốt** trên đơn, QLDL ghi **phí phối đã chốt với nơi gia công**.
9. Dung sai sản xuất dư hoặc thiếu (ví dụ ±5 %): phần thành phẩm dư nhập kho theo giá thực tế của đơn; thiếu thì giá tính trên
   số thực nhận.
10. Giá dự trù tháng lấy vào ngày 15; nơi cung cấp báo giá trong 5 ngày (VTBB 4 ngày) kèm thời hạn áp dụng giá.

### 4.6 Giá vốn hàng nhập khẩu

Nguồn: khối *Tổng giá vốn* ở tệp *1. Đầu vào giá vốn*, quy trình số 8 (mã CPNK, BTPR). Bản 0.1 chỉ có một dòng ở mục 4.1.

**Đơn vị tính**: một **mã đơn mua (ĐMH) nhập khẩu × một lần nhận × một loại chi phí** (*Dự kiến* hoặc *Thực tế*). Phần đầu ghi
mã ĐMH, lần nhận, loại chi phí, ngày gửi, trạng thái (*Hoàn thành* khi đủ mọi dòng chi phí, còn lại *Chưa hoàn thành*), ghi chú,
số lượng, giá ngoại tệ, tỷ giá (mẫu: tỷ giá dự kiến và tỷ giá thực tế là hai số khác nhau).

**Mười hai dòng chi phí** (đúng thứ tự trên mẫu):

| Số | Dòng | Dự kiến trên mẫu | Thực tế |
|---|---|---|---|
| 1 | Công nợ nhà cung cấp | số lượng × giá ngoại tệ × tỷ giá | theo tỷ giá thanh toán thật |
| 2 | Chi phí (chung) | nhập tay | nhập tay; nội dung chưa rõ (vòng 3) |
| 3 | VAT nhập khẩu | mẫu ngầm tính 5 % công nợ | theo tờ khai; mẫu cho thấy tỷ giá tính thuế khác tỷ giá thanh toán |
| 4 | Hãng tàu (cước biển) | mẫu ngầm tính 2 % công nợ | theo hóa đơn hãng tàu |
| 5 | Hải quan | nhập tay | theo chứng từ |
| 6 | Đường bộ (cảng về kho) | nhập tay | theo chứng từ |
| 7 | Test chất lượng nhập khẩu | nhập tay | theo chứng từ |
| 8 | Dịch vụ hồ sơ nhập khẩu, vận chuyển | nhập tay | theo chứng từ |
| 9 | Lưu kho ở cảng | nhập tay | theo chứng từ |
| 10 | Chi tiền hư container | nhập tay | theo chứng từ |
| 11 | Phí khác | nhập tay | theo chứng từ |
| 12 | Lãi trả chậm | nhập tay | theo số ngày trả chậm thật |

**Quy tắc**

1. Tổng giá vốn lô nhập = cộng 12 dòng, **gồm cả VAT nhập khẩu** (ngoại lệ của mục 4.4, lớp A1). Giá / lít hoặc kg = tổng /
   số lượng của lần nhận.
2. Mỗi lần nhận có **hai bộ** (dự kiến, thực tế). Bộ dự kiến lập khi đặt hàng để duyệt giá; bộ thực tế ghi khi đủ chứng từ.
   Chênh tổng và chênh giá / kg hiện ở ô *Đánh giá, nguyên nhân vượt giá vốn dự kiến*; vượt một ngưỡng thì bắt buộc ghi nguyên
   nhân.
3. Trên mẫu, dòng thực tế ghi *lấy từ cột R* nhưng không có công thức: đang gõ tay. ERP lấy dòng thực tế từ **chứng từ thật**
   (hóa đơn dịch vụ, tờ khai, phiếu chi) đã ghi ở chi phí thu mua, không gõ lại.
4. Tỷ lệ 5 % VAT và 2 % hãng tàu trên mẫu là **gợi ý cho bộ dự kiến**, không phải luật; ERP để tham số theo nhóm hàng, sửa được.
5. **Phân bổ về mã**: một lần nhận nhiều mã thì chi phí chung (dòng 2, 4 đến 12) chia theo giá trị công nợ của từng mã (mặc
   định) hoặc theo khối lượng; VAT và công nợ đi thẳng theo mã. Kết quả là giá / kg của **lô nhập**, dùng làm giá nhập kho theo
   lô (SX-GV-07) và giá NL / BTP khi tính giá BTP.
6. **CPNK và BTPR**: quy trình số 8 gọi CPNK là mã hàng phi kho bằng tổng chi phí một đơn nhập khẩu, do Thu mua khai; giá BTPR =
   BTPNK + CPNK; giá BTPNK **chưa gồm** VAT, phí dịch vụ, thuế khác. **Chống cộng hai lần**: chi phí theo lần nhận ở trên là
   nguồn duy nhất; dòng CPNK trong định mức BTPR lấy đúng phần đã phân bổ, không nhập giá riêng. Tệp 11 mục 3.1 đã sửa diễn giải
   CPNK theo quy tắc này.
7. Hàng đang đi đường và hàng nằm ở kho cảng theo dõi ở tệp 12 (SX-KHO-51); giá trị của chúng là bộ dự kiến cho tới khi có bộ
   thực tế.
8. ERP đã có **chi phí thu mua giá ba giai đoạn** (phân bổ chi phí về hàng vào giá). SX-GV-10 mở rộng phần đó: thêm loại chi phí
   nhập khẩu, lần nhận, cặp dự kiến / thực tế, trạng thái đủ chi phí.

### 4.7 Giá trị tồn VTBB và phí lưu kho

Nguồn: sổ *4. Xuất nhập tồn VTBB* (sheet *TỒN KHO*, *NHẬP KHO VTBB*, *THÔNG TIN*), Mục lục tệp 2 giá vốn.

1. **Cách sổ đang tính**: giá trị tồn VTBB = **trung bình cộng giá các lần nhập** theo mã + kho + thương hiệu, không theo số
   lượng mỗi lần. Giá nhập gõ tay, đã gồm VAT và vận chuyển. Sổ NL / BTP thì cộng dồn nhiều đơn giá đầu kỳ và không tính đầu kỳ
   vào bình quân (tệp 12 SX-KHO-33).
2. **Quy tắc ERP**: bình quân gia quyền liên hoàn = (giá trị đầu kỳ + giá trị nhập) / (số lượng đầu kỳ + số lượng nhập), theo
   mã + kho + thương hiệu; đơn giá chưa VAT là gốc, VAT giữ riêng (mục 4.4). Trung bình cộng chỉ dùng để đối chiếu khi chuyển dữ
   liệu.
3. Số tồn VTBB trên sổ **chưa gồm số thuế**; giá trị tồn thuế tính riêng theo định mức thuế (tệp 12 SX-KHO-35).
4. **Phí lưu kho**: sổ VTBB ghi *tồn thực tế và tồn lỗi đều tính phí lưu kho*; nơi gia công tính theo pallet / tháng hoặc theo
   thùng / ngày, chia bốn nhóm phí. Phí lưu kho thuộc lớp B của mục 4.4: **không** vào giá trị tồn, đi công nợ nơi gia công hằng
   tháng, có thể cộng vào giá báo Kinh doanh. Tồn tạm có tính phí hay không chưa rõ (vòng 3).
5. Mượn hoặc chia hàng giữa thương hiệu: đơn giá là đơn giá bình quân của kho thương hiệu chuyển đi tại ngày chuyển (tệp 12
   SX-KHO-22); hai đơn giá khác nhau cho cùng một mã giữa hai thương hiệu là bình thường.
6. Khi **ngưng hợp tác** một nơi gia công: tồn tại nơi đó định giá theo giá bình quân; chi phí ngưng (chuyển hàng, hủy) phân bổ
   theo thương hiệu; chênh giá với nơi thay thế ghi ở báo cáo. Cách phân bổ chưa chốt (vòng 3).

### 4.8 Chi phí sự cố, hủy đơn, hàng xử lý lại

Nguồn: quy trình số 11 sự cố, sổ báo cáo sự cố, quy trình điều phối thành phẩm.

1. **Chi phí sự cố** chia theo **đối tượng chịu**: nơi gia công chịu (cấn trừ công nợ), thu tiền (khách, bên vận chuyển), hoặc
   DEGO hạch toán chi phí theo khoản mục. **Không** cộng vào giá vốn của đơn gốc. Thiệt hại = số lượng tiêu hủy × giá vốn đơn vị.
   Sổ sự cố hiện dùng **giá vốn cố định cho mỗi mã** (sheet *Mã hàng*); ERP lấy giá bình quân tại ngày sự cố.
2. **Hủy đơn**: chi phí đã phát sinh (vật tư đã in, phí đã trả) ghi cho **bộ phận yêu cầu hủy**.
3. **Hàng xử lý lại, đổi mã**: hàng sau xử lý mang mã HH mới và định mức mới; giá vốn mới = giá vốn phần dùng lại + chi phí xử
   lý (phí nơi gia công, vật tư mới) chia cho số **sử dụng được**; phần tiêu hủy là thiệt hại. Số lượng xử lý lại trên sổ đang cộng
   thêm 2 gõ cứng. BTP đổ thu nhập lại kho theo giá bình quân của BTP gốc.
4. **Xuất bán NL, VTBB cho nơi gia công** (do sự cố hoặc nơi gia công mua lại vật tư dư): giá bán chưa có quy tắc (vòng 3).
5. **Khách cấp nguyên liệu hoặc vật tư**: phần khách cấp không có giá vốn; giá TP chỉ gồm phần DEGO cấp và phí gia công.
6. **Mẫu test**: số lượng nơi gia công xuất hóa đơn có gồm mẫu; chi phí mẫu đi ba hướng (vào đơn, vào chi phí Lab, nơi gia công
   chịu). Phí gửi mẫu bằng xe công nghệ chia theo thương hiệu.
7. Khoản mục chi phí dùng danh mục ở sheet *DATA MỚI* (chi phí sản xuất - kinh doanh theo từng công ty nội bộ, chi phí sản xuất
   phát sinh khác).

### 4.9 Trả kết quả khảo sát cho Kinh doanh

Nguồn: sheet *Thông tin trả kết quả*, *Tổng hợp trả KQ* (tệp 3).

| Đại lượng | Công thức |
|---|---|
| Giá so sánh | giá chưa VAT / ĐVT × (1 + % VAT) + phí vận chuyển / ĐVT. Ví dụ số giả: 520 × 1,08 + 10 = 571,6 |
| Xếp hạng | thứ hạng của giá so sánh trong cùng một dòng yêu cầu, rẻ nhất hạng 1 |
| Tình trạng giữ giá | *Hết hiệu lực* khi ngày giữ giá đã qua |
| Chênh lệch | giá so sánh − giá Kinh doanh đề xuất |
| Biên | (giá KD − giá SX) / giá KD và (giá KH − giá KD) / giá KH |

1. GV ghi **giá chốt báo Kinh doanh** cho dòng được chọn; dòng không chọn ghi *Tham khảo - không chọn*.
2. Cấp duyệt chọn một trong hai: **(1) duyệt giá GV chốt** hoặc **(2) giá cấp duyệt đưa**; kết quả là **giá trả Kinh doanh sau
   duyệt**, chỉ số này lên bảng giá Kinh doanh.
3. Chống trùng: một nơi cung cấp + một ngày báo + một mã chỉ một dòng.
4. Khi có hai phương án (mua BTP hoặc TP từ nơi gia công, hay DEGO tự cấp NL và VTBB) thì bảng so sánh hiện cả hai trên cùng
   đơn vị.

---

## 5. Quy trình hiện tại

Luồng tổng (tệp *0. Hướng dẫn* của Drive giá vốn): dữ liệu gốc, Kinh doanh gửi yêu cầu, GV xử lý và trình duyệt, bảng giá cho
Kinh doanh, Kinh doanh lên đơn và duyệt đơn, báo Kế toán. Mười bốn bước B1 đến B14.

| Bước | Việc | Tệp | Kết quả |
|---|---|---|---|
| B1 | Cập nhật dữ liệu gốc: thành phẩm, nơi gia công, bảng giá nơi gia công, định mức TP, phí phối và phí đóng gói, giá nhập kho, tồn kho, danh mục mã chuẩn, tỷ giá và cước vận chuyển | 1. Đầu vào giá vốn | Nguồn cho các tệp sau |
| B2 | Nhận yêu cầu khảo sát của Kinh doanh | 2. KD chính sách → 3. Khảo sát GV | Danh sách việc |
| B3 | Cập nhật chính sách nơi gia công, xử lý yêu cầu mua của Kinh doanh | 2 | Kinh doanh tra cứu |
| B4 | Tách yêu cầu thành hai bảng: NL / BTP và VTBB | 3 | Chuyển sang tính giá |
| B5 | Nhận giá BTP do ĐP NL/BTP tính (giá NL, hàm lượng, lượng cần phối, phí phối) | 3 | Giá BTP phía điều phối |
| B6 | GV tự tính giá BTP (NL tech, hàm lượng, nơi mua NL, giá NL, số lượng mua, phí phối) | 3 | Giá BTP phía GV |
| B7 | So sánh hai cách, đề xuất, cấp duyệt duyệt; ghi ngày nơi cung cấp giữ giá; ghi nhật ký duyệt giá | 3 | Giá chốt; đánh dấu đã báo Kinh doanh |
| B8 | Trả kết quả khảo sát (gộp NL / BTP và VTBB) | 3 → 2 | Kinh doanh kết thúc hoặc yêu cầu khảo sát thêm |
| B9 | Xử lý giá phí phối và phí đóng gói mới: so mới cũ, chọn giữ giá cũ hoặc giá mới | 3 → 4 | Biểu phí đã duyệt |
| B10 | Ghi bảng giá nơi gia công: mỗi lần báo giá một dòng | 3 → 4 | Danh sách giá cập nhật liên tục |
| B11 | Theo dõi số lượng đơn theo hợp đồng: số đã lên, số còn lại, % thực hiện | 3 → 4 | Biết khi nào hết giá chính sách |
| B12 | Cập nhật bảng giá cho Kinh doanh, **chỉ giá đã duyệt**, ghi ngày áp dụng | 4 | Kinh doanh báo giá khách |
| B13 | Duyệt đơn và giá TP theo đơn (dự kiến và thực tế), lập mẫu trình duyệt | 5. Duyệt đơn hàng | Đơn được duyệt |
| B14 | Báo Kế toán: báo cáo giá vốn KD, sổ thay đổi giá; Kế toán xác nhận | 6. Báo cáo giá vốn | Kế toán ghi nhận |

Nhịp làm việc: **hằng ngày** xem yêu cầu mới, tách, tính, so sánh, trình, trả Kinh doanh, đối chiếu giá TP dự kiến và thực tế;
**khi nơi gia công báo giá** thêm dòng, trình duyệt, cập nhật bảng giá, ghi sổ thay đổi; **hằng tuần** rà dòng chờ duyệt, hợp
đồng sắp hết số lượng hoặc hết hạn, giá sắp hết hạn giữ giá; **hằng tháng** phí lưu kho.

### 5.1 Khảo sát giá

| Bước | Ai | Việc |
|---|---|---|
| 1 | Kinh doanh | Lập phiếu yêu cầu khảo sát (mã dạng *YCKS*), một phiếu dùng chung cho NL, BTP, VTBB; chưa có mã thì để trống |
| 2 | QLDL | Chuẩn hóa mã, tên, dòng V, dạng, màu, đơn vị, số lượng; ghi *Đã chốt thông tin* hoặc *Chờ kiểm tra*. Bảng tách ưu tiên giá trị QLDL đã chuẩn hóa, trống thì lấy của Kinh doanh |
| 3 | GV | Kiểm cấu thành để biết ai cung cấp phần nào: nơi đã từng làm thì dựa lịch sử; nơi chưa làm sản phẩm này thì lấy giá gia công trọn gói hoặc giá khi DEGO tự cấp NL và VTBB; nơi mới thì theo quy trình nơi gia công mới |
| 4 | QLDL, ĐP VTBB, ĐP NL/BTP, Thu mua | Lấy giá nơi gia công, giá VTBB, giá BTP (giá NL + phí phối), giá BTP mua sẵn |
| 5 | GV | Ghi kết quả: giá, số ngày công nợ, nơi cung cấp, MOQ, thời gian có hàng, **thời gian giữ giá**, VAT, phí vận chuyển, xuất xứ, nơi giao, kết quả Lab, thông số, hình ảnh, đánh giá; khối bổ sung: **giá chốt báo Kinh doanh** |
| 6 | Cấp duyệt | Duyệt giá chốt: chọn giá GV chốt hoặc đưa giá khác (công thức và cách chọn ở mục 4.9) |
| 7 | Kinh doanh | *Kết thúc khảo sát* hoặc *Yêu cầu khảo sát thêm* |

Quy mô: 30 đến 41 yêu cầu khảo sát mỗi tháng (vòng 1). Pháp lý của tên sản phẩm được kiểm trước khi khảo sát; mã BTP Kinh doanh
gọi được đổi sang mã BTP Sản xuất ở bước 2.

### 5.2 Duyệt giá đơn hàng

| Bước | Ai | Việc |
|---|---|---|
| 1 | Kinh doanh, ĐP TP | Lên đơn; ĐP TP ghi đơn vào sổ điều phối |
| 2 | ĐP NL/BTP, ĐP VTBB, QLDL | Có định mức BTP, định mức VTBB, phí nơi gia công thì GV duyệt **giá TP tạm** |
| 3 | GV | Nhập mã đơn vào định mức TP; tính giá TP SX, giá TP KD, biên KD - SX và KH - KD theo đơn |
| 4 | GV, cấp duyệt | Lập **phiếu duyệt giá TP** (hai cột GVSX / GVKD, ba chữ ký: người lập, người duyệt giá TP, người duyệt đơn hàng; mục 3.6); ghi *Đã duyệt giá* trên sổ điều phối |
| 5 | QLDL | Giữ bản gốc phiếu để đối chiếu công nợ |

### 5.3 Kiểm giá sau sản xuất

| Bước | Ai | Việc |
|---|---|---|
| 1 | QLDL | Nơi gia công báo tính tiền: so với giá ban đầu (*Công nợ TP đóng gói*: đơn giá ruột nơi gia công gửi + đơn giá đóng gói + phí khác + làm tròn, cột *Khớp*) |
| 2 | QLDL, GV | Lệch thì yêu cầu nơi gia công sửa; không sửa thì GV làm việc với Kinh doanh chốt giá rồi QLDL lấy hóa đơn |
| 3 | GV | Phần DEGO mang sang mà đổi định mức hoặc giá thì tính lại kèm nguyên nhân, trình QLSX rồi Kinh doanh |
| 4 | GV | Nhận lệnh sản xuất từ QLDL, tính giá vốn, gửi Kế toán **trong ngày** |
| 5 | GV | Lưu GVSX, GVKD đã duyệt và giá thực tế làm căn cứ khảo sát sau |

### 5.4 Báo Kế toán

- Sheet *Báo cáo giá vốn KD*: mỗi đơn một dòng (nơi gia công, ngày hạch toán, mã hàng, tên pháp lý, số lượng, quy cách thùng,
  mã sản phẩm gốc, cấu thành nội bộ, tổng giá TP KD, tổng giá TP SX, giá khách hàng, hai biên và thành tiền, ghi chú duyệt,
  thương hiệu); cột kiểm trùng (số lần lặp lớn hơn 1 tô đỏ); trạng thái gửi Kế toán, ngày gửi; Kế toán ghi *Đã nhận* hoặc
  *Cần bổ sung*.
- Sheet *Thay đổi giá*: mỗi lần giá TP Kinh doanh đổi một dòng.

---

## 6. Danh sách tính năng

Cột *ERP đã có*: **Có** = dùng được ngay; **Một phần** = có nền nhưng thiếu trường hoặc thiếu luồng; **Chưa** = chưa có gì.

### 6.1 Nhóm A — Bảng giá và tham số

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-01 | Bảng giá nơi gia công theo hợp đồng | Mỗi lần báo giá một dòng: hiệu lực, số lần đổi giá, trạng thái, dạng báo giá, cấu thành giá, MOQ, lượng tối thiểu năm, phạt, chiết khấu hai chiều, ngày công nợ. | Bảng giá NCC GC (tệp 1, 3) | **Một phần** — hợp đồng nhà cung cấp `tab_contract`; báo giá theo mã `tab_product_price_quote`. Thiếu cấu thành giá, trạng thái hiệu lực, chiết khấu / phạt. | Cao |
| SX-GV-02 | Biểu phí phối trộn | Theo nơi gia công + tên pháp lý + dòng V + màu; đơn vị; quy đổi ra giá trên 1 lít / kg; hiệu lực. | Phí phối NCC GC | **Chưa** | Cao — cần cho giá BTP |
| SX-GV-03 | Biểu phí sang chai đóng gói | Theo nơi gia công + loại bao bì + khoảng dung tích; giá chưa VAT, VAT, đã VAT; mã PĐG; hiệu lực. Tự chọn đúng dòng theo dung tích của thành phẩm. | Phí đóng gói NCC GC | **Chưa** | Cao |
| SX-GV-04 | Tham số giá có hiệu lực | Tỷ giá, cước vận chuyển theo kg, hao hụt theo dạng BTP; mỗi lần đổi thêm dòng có từ ngày, đến ngày. | Tỷ giá & cước vận chuyển | **Chưa** | Trung bình |
| SX-GV-05 | Điều kiện thương mại theo nơi gia công | Số ngày công nợ, tiền mặt hay công nợ, lãi trả chậm, phí lưu kho, MOQ thành phẩm; dùng khi ra giá mức tiền mặt / công nợ. | Tệp 4 sheet 1; Data NCC GC | **Một phần** — nhà cung cấp có điều khoản thanh toán; thiếu các trường gia công. Chủ yếu thuộc phần NCC GC. | Trung bình |
| SX-GV-06 | Phí thuê tên, lưu hành, hợp quy | Theo tên pháp lý + công ty thuê: phí thuê tên, phí lưu hành, hợp quy, chi khác, tổng chi phí trong thời gian sở hữu, phân bổ theo công ty nội bộ và thương hiệu; ghi chi phí, không vào giá vốn. | Phí thuê tên và phí danh mục; Tổng pháp lý | **Chưa** | Thấp — thuộc Pháp lý, ở đây chỉ để biết không cộng vào giá |
| SX-GV-38 | Điều khoản hợp đồng làm đổi giá | Ghi có cấu trúc: sản lượng cam kết 12 tháng và truy thu giá khung, khuyến mãi bằng hàng, ngưỡng biến động để đổi giá, % phạt năm, cọc khuôn in, phí tái chế hàng hết hạn, hao hụt NL tối đa, bên chịu bốc xếp và vận chuyển; cảnh báo khi sắp chạm. | Hợp đồng gia công (mẫu); Bảng giá NCC GC | **Một phần** — hợp đồng nhà cung cấp `tab_contract` giữ tệp và hiệu lực, chưa có trường điều khoản. | Trung bình |

### 6.2 Nhóm B — Nguồn giá đầu vào

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-07 | Giá nhập kho NL / BTP theo lô | Giá mỗi lô nhập, kèm kết quả Lab; là giá dùng tính giá BTP. | Giá Nhập kho NL/BTP | **Một phần** — sổ giá `tab_product_price_ledger` và giá bình quân tồn theo mã; chưa có giá theo lô. | Cao |
| SX-GV-08 | Giá nhập VTBB theo đơn mua | Tra giá theo mã đơn mua, ngày nhận, mã, số lượng nhận. | Giá Nhập kho VTBB | **Có** phần lõi — lịch sử mua hàng ghi từ lúc nhận hàng; sổ giá; giá mua gần nhất. | Trung bình |
| SX-GV-09 | Giá VTBB dùng cho bảng giá | Quy tắc chọn giá: cao nhất 3 lần mua gần nhất + VAT + 2 %; cho phép đổi quy tắc (gần nhất, bình quân). | Tệp 4 sheet 3 | **Một phần** — màn *Giá mua gần nhất*, *Lịch sử giá* có số liệu; chưa có quy tắc chọn. | Trung bình |
| SX-GV-10 | Giá vốn hàng nhập khẩu dự kiến và thực tế | Theo mã đơn mua × lần nhận × loại (dự kiến / thực tế): số lượng, giá ngoại tệ, tỷ giá, 12 dòng chi phí (công nợ, VAT nhập khẩu, hãng tàu, hải quan, đường bộ, test, dịch vụ hồ sơ, lưu kho cảng, hư container, phí khác, lãi trả chậm); tổng, giá / kg, chênh và nguyên nhân; phân bổ về mã và lô; trạng thái đủ chi phí (mục 4.6). | Khối *Tổng giá vốn* tệp 1; quy trình số 8 (CPNK, BTPR) | **Một phần** — chi phí thu mua giá ba giai đoạn phân bổ chi phí về hàng vào giá; thiếu loại chi phí nhập khẩu, lần nhận, cặp dự kiến / thực tế. | **Cao** — thiếu thì giá BTP nhập khẩu và giá lô sai |
| SX-GV-37 | Giá trị tồn VTBB và phí lưu kho | Giá trị tồn theo bình quân gia quyền liên hoàn (thay trung bình cộng của sổ), theo mã + kho + thương hiệu; phí lưu kho tính trên tồn thực tế và tồn lỗi, đi công nợ, không vào giá trị tồn (mục 4.7). | Sổ VTBB (TỒN KHO, NHẬP KHO); Mục lục tệp 2 | **Một phần** — ERP có giá bình quân tồn theo mã; chưa theo thương hiệu, chưa có phí lưu kho. | Trung bình — đi cùng tệp 12 SX-KHO-33, SX-KHO-43 |

### 6.3 Nhóm C — Khảo sát và duyệt giá

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-11 | Yêu cầu khảo sát giá của Kinh doanh | Một phiếu dùng chung NL, BTP, VTBB; mã YCKS; ngày cần báo giá, ngày cần hàng, thời gian dự kiến dùng. | Khảo sát NL/BTP/VTBB KD | **Một phần** — yêu cầu khảo sát giá `survey_request` của Thu mua. | Cao |
| SX-GV-12 | Chuẩn hóa yêu cầu trước khi hỏi giá | QLDL sửa mã, tên, đơn vị, số lượng; trạng thái kiểm tra; tách NL / BTP và VTBB. | Khảo sát (Tách từ KD) | **Chưa** | Trung bình |
| SX-GV-13 | Trả kết quả khảo sát | Giá, công nợ, MOQ, thời gian có hàng, **thời gian giữ giá**, VAT, vận chuyển, xuất xứ, nơi giao, Lab, thông số, ảnh; **giá chốt báo Kinh doanh** tách khỏi giá nơi cung cấp; Kinh doanh kết thúc hoặc khảo sát thêm. | Thông tin trả kết quả; Tổng hợp trả KQ | **Một phần** — khảo sát có phương án, MOQ; thiếu thời gian giữ giá, giá chốt báo Kinh doanh, kết quả Lab. | Cao |
| SX-GV-14 | Tính giá BTP hai cách và so sánh | Cách điều phối (theo định mức BTP, hàm lượng thực tế NL) và cách GV tự tính (NL tech, hàm lượng, nơi mua NL); bảng so sánh, chênh lệch. | Tính giá NL/BTP (hai sheet); So sánh giá NL/BTP | **Chưa** | Cao |
| SX-GV-15 | Duyệt giá và nhật ký duyệt giá | Đề xuất của GV, quyết định *giữ giá cũ / áp giá mới / đàm phán lại*, người duyệt, ngày; mỗi lần duyệt một dòng nhật ký. | So sánh giá; Nhật ký duyệt giá | **Một phần** — ERP có luồng duyệt chung `approval` cho chứng từ khác. | Cao |
| SX-GV-16 | Xử lý giá phí phối và phí đóng gói mới | Tự lấy giá cũ đang dùng, tính chênh tiền và %, trình duyệt, đẩy kết quả sang bảng giá Kinh doanh. | Xử lý giá phí phối; Xử lý giá phí đóng gói | **Chưa** | Trung bình |
| SX-GV-17 | Nhắc việc giá | Tự quét: dòng chờ duyệt; giá sắp hết hạn giữ giá (7 ngày); hợp đồng còn 20 % số lượng hoặc sắp hết hạn (15 ngày). | Nhắc việc | **Chưa** — ERP có chuông thông báo dùng chung. | Thấp |

### 6.4 Nhóm D — Giá thành phẩm

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-18 | Tính lượng cần cho đơn | Số thùng → số thành phẩm → lượng BTP (× (1 + % hao hụt)), vật tư (+ 2 %), thùng làm tròn lên. | Tệp 4 sheet 6; Phân tích TP (tệp 2) | **Chưa** | Cao |
| SX-GV-19 | Cấu trúc giá TP theo định mức | Σ giá × định mức của các dòng DEGO cấp + giá BTP × dung tích + phí sang chai + chi phí khác + VAT; tách phần nơi gia công lo. | Chi tiết giá TP SX-KD; Cấu trúc giá TP chuẩn | **Một phần** — tính chi phí bao bì trên chai và trên thùng (màn *Tác động giá*, *Giá theo sản phẩm*). Thiếu BTP, phí gia công, chi phí khác. | Cao |
| SX-GV-20 | Bảng giá vốn cho Kinh doanh | Chỉ giá đã duyệt; theo tên pháp lý, dòng, dạng, quy cách, nơi gia công; bốn mức giá; ngày áp dụng, hết hạn; Kinh doanh chọn quy cách, số thùng để ra giá. | Tệp 4 (sheet 4, 6, 6.1) | **Chưa** | Cao |
| SX-GV-21 | Giá TP SX, giá TP KD, giá khách hàng và biên | Hai cột giá vốn, giá bán, biên KD - SX, biên KH - KD, thành tiền. | Tổng hợp giá TP SX-KD | **Chưa** | Cao |
| SX-GV-22 | Giá dự kiến và giá thực tế theo đơn | Giá lúc duyệt đơn và giá khi hàng về; cột chênh lệch. | Tổng hợp giá TP SX-KD (dự kiến, thực tế) | **Chưa** | Trung bình |
| SX-GV-23 | Theo dõi số lượng theo hợp đồng | Số lượng theo hợp đồng, giá chính sách, số Kinh doanh đã lên, còn lại, % thực hiện; đơn lên có đúng giá hợp đồng không. | Theo dõi SL đơn hàng theo HĐ | **Chưa** | Trung bình |

### 6.5 Nhóm E — Duyệt giá đơn hàng và phần thuế

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-24 | Duyệt giá đơn hàng | Một ô trong 7 bộ phận duyệt đơn; giá TP tạm; mã số chính sách giá; biên âm thì chặn và gửi Kinh doanh. | DUYỆT ĐƠN HÀNG; QT3 mục 2 | **Chưa** — chưa có chứng từ đơn thành phẩm gia công. | Cao — thuộc phần Đơn hàng, giá cấp số liệu |
| SX-GV-25 | Phiếu duyệt giá thành phẩm | Theo mẫu thật: hai cột GVSX / GVKD; dòng giá BTP, VTBB, phí gia công / đóng gói, phụ gia, chi phí khác, tổng, VAT, giá TP cuối; ba chữ ký (người lập, người duyệt giá TP, người duyệt đơn hàng); in ký; lưu bản gốc. Cột giá tính thuế thêm khi có câu trả lời. | Mẫu duyệt giá TP; QT5 bước 2.7 | **Chưa** | Cao |
| SX-GV-26 | Giá vốn tính thuế | Tính theo định mức thuế và công ty cấu thành; mỗi công ty nội bộ một bộ. | BĐM thuế; phiếu duyệt giá | **Chưa** | Trung bình — chờ định nghĩa định mức thuế |
| SX-GV-27 | Dòng hóa đơn và giá bán nội bộ | Chuỗi pháp nhân hóa đơn của đơn; giá trên phiếu xuất bán nội bộ giữa thương hiệu, công ty. | DUYỆT ĐƠN HÀNG (pháp lý); QT6 bước A5 | **Chưa** | Trung bình |
| SX-GV-28 | Kiểm giá nơi gia công tính tiền | So đơn giá nơi gia công gửi với giá đã duyệt; *Khớp* / lệch; ghi người chốt khi lệch. | Công nợ TP đóng gói (QLDL) | **Chưa** | Cao — chặn trả tiền sai |
| SX-GV-29 | Chiết khấu và phí phạt theo lệnh sản xuất | Thành tiền = số lượng × đơn giá công nợ × % chiết khấu hoặc % phạt, hoặc số lượng × số tiền trên một đơn vị; tra theo tên pháp lý + dung tích + kỳ; tổng = phạt + chiết khấu; không vào giá vốn của đơn (phí phạt dự trù có thể vào giá báo Kinh doanh, mục 4.4 lớp B). | CP khác từ NCC GC | **Chưa** | Thấp — đi vào công nợ |
| SX-GV-35 | Phiếu duyệt giá NL / BTP | Mẫu riêng cho NL, BTP: dòng NL, phí phối, phụ gia, vận chuyển, khác, tổng, VAT, sau VAT; bốn cột so sánh (nơi cung cấp báo, GVSX, giá KD, giá chốt); điều kiện thương mại; mã BTP nội bộ / thuế, công ty cấu thành, công ty nhận hóa đơn, *Mua BTP* / *Phối BTP*; người kiểm tra giá vốn; *Chờ duyệt* / *Đã duyệt* / *Không duyệt*. | Mẫu duyệt giá NL/BTP | **Chưa** | Trung bình |
| SX-GV-36 | Chi phí sự cố, hủy đơn, hàng xử lý lại | Chi phí theo đối tượng chịu (cấn trừ nơi gia công, thu tiền, hạch toán); thiệt hại = số tiêu hủy × giá vốn đơn vị; chi phí hủy đơn cho bộ phận yêu cầu hủy; giá vốn hàng xử lý lại, đổi mã; giá bán NL, VTBB cho nơi gia công (mục 4.8). | Sổ báo cáo sự cố; quy trình số 11 | **Chưa** | Trung bình — đi cùng phần Sự cố (SX-SC) |

### 6.6 Nhóm F — Báo cáo và kế toán

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-30 | Hồ sơ giá vốn gửi Kế toán | Danh sách đơn kèm giá TP KD, SX, biên; trạng thái gửi, Kế toán xác nhận; kiểm trùng. | Tệp 6 sheet 1 | **Chưa** | Cao |
| SX-GV-31 | Sổ thay đổi giá | Mỗi lần giá TP Kinh doanh đổi: cũ, mới, giá SX mới, lý do, người duyệt, đã báo Kế toán. | Tệp 6 sheet 2 | **Một phần** — nhật ký thao tác chung; sổ giá có lịch sử. | Trung bình |
| SX-GV-32 | Tra cứu lịch sử giá | Giá đã duyệt và giá thực tế theo mã, tên pháp lý, nơi gia công; so với giá đã mua và giá thị trường. | Drive giá vốn (lưu trữ) | **Một phần** — lịch sử mua hàng, giá mua gần nhất, tra cứu thị trường hải quan. | Trung bình |
| SX-GV-33 | Báo cáo biên lợi nhuận | Biên theo đơn, thương hiệu, nơi gia công, kỳ; đơn biên âm. | Tổng hợp giá TP SX-KD | **Chưa** | Trung bình |
| SX-GV-34 | Bảo mật giá vốn | Ai xem giá vốn, giá SX, giá KD; nhóm giá vốn là cấp bảo mật 2; Kinh doanh chỉ xem thương hiệu được chỉ định. | QT3 (lưu ý bảo mật); sheet nhóm Zalo | **Một phần** — phân quyền theo chức năng (vd `packaging_cost.read`), chưa có quyền theo cột giá. | Cao — trước khi nạp giá thật |

Tổng cộng **38 tính năng**: 7 (A) + 5 (B) + 7 (C) + 6 (D) + 8 (E) + 5 (F). Bốn mã thêm ở bản 0.2 (SX-GV-35 đến 38) đặt vào
nhóm gần nghĩa nhất nên không theo thứ tự số.

---

## 7. Chi tiết các tính năng chính

Quy ước như tệp 11: *Đầu vào* là thứ người dùng nhập hoặc hệ thống lấy từ chỗ khác; *Đầu ra* là thứ tính năng tạo ra.

**SX-GV-02 Biểu phí phối trộn**
- Đầu vào: nơi gia công, tên pháp lý, dòng V, màu, đơn vị (ml, kg, lít), phí, ngày áp dụng, ngày hết hạn, số ngày công nợ.
- Đầu ra: phí phối trên 1 lít / kg cho giá BTP.
- Quy tắc: đổi giá thêm dòng; chỉ dòng đã duyệt mới dùng tính giá; tra theo bộ khóa (nơi gia công, tên pháp lý, dòng V, màu)
  tại ngày tính giá.
- Liên kết: SX-GV-14, định mức BTP (tệp 11 SX-SP-25), mã PPT (tệp 11 SX-SP-07).

**SX-GV-03 Biểu phí sang chai đóng gói**
- Đầu vào: nơi gia công, mã PĐG, loại bao bì, khoảng dung tích (từ, đến, đơn vị), giá chưa VAT, VAT, ngày áp dụng.
- Đầu ra: phí đóng gói của một thành phẩm, chọn theo dung tích trên nhãn.
- Quy tắc: các khoảng dung tích của cùng nơi gia công và loại bao bì không chồng nhau; chọn đúng VAT 8 % hay 10 %.
- Liên kết: SX-GV-19, dòng phí trong định mức TP (tệp 11 SX-SP-33).

**SX-GV-14 Tính giá BTP hai cách và so sánh**
- Đầu vào: mã định mức BTP (dòng nguyên liệu, lượng trên 1.000), hàm lượng thực tế NL, giá NL theo từng nơi bán, phí phối,
  lượng BTP cần phối.
- Đầu ra: giá BTP trên 1 lít / kg theo từng nơi bán NL; trạng thái *Giá tham khảo* hoặc *Duyệt mua*; chênh lệch giữa hai cách.
- Quy tắc: giá NL trên 1 lít BTP = lượng NL trên 1.000 × giá NL / 1.000; giá BTP = phần NL + phí phối (+ phụ gia, hao hụt khi
  phối, vận chuyển, chi phí khác khi chốt). Lượng NL cần mua theo mục 4.2 (hàm lượng, tỷ trọng, tỷ giá, làm tròn bao / phuy).
  Ghi ngày nơi bán giữ giá. NL nhập khẩu lấy giá / kg của lô nhập (mục 4.6).
- Bẫy trên sheet: có dòng tính **gấp đôi** giá BTP của một nơi gia công (lỗi công thức); ERP có bài kiểm so giá BTP với tổng
  thành phần.
- Liên kết: SX-GV-07, SX-GV-02, SX-GV-15; tệp 11 SX-SP-27.

**SX-GV-19 Cấu trúc giá TP theo định mức**
- Đầu vào: định mức TP đúng phiên bản (dòng BTP, dòng vật tư, dòng phí, bên cung ứng từng dòng), giá từng dòng tại ngày tính.
- Đầu ra: giá TP trên 1 đơn vị, chia theo thành phần; cảnh báo thiếu giá.
- Quy tắc: chỉ cộng dòng DEGO cấp; dòng nơi gia công lo lấy từ bảng giá nơi gia công (giá trọn gói đã gồm phần đó, xác định
  bằng ô *Hóa đơn lấy từ NCC*); phụ gia tầng TP và phí phụ kiện theo thùng là dòng riêng; VAT tính từ giá chưa VAT và % VAT
  của từng dòng (mục 4.4).
- Bẫy trên sheet: ô *Đơn giá KD* cộng ngày hạch toán với 15 khi gặp dòng mã mới, và một ô trỏ nhầm sang quy cách thùng. ERP
  không chép công thức sheet, tính lại từ định mức.
- Liên kết: tệp 11 SX-SP-32, SX-SP-40 (mở rộng từ cách tính chi phí bao bì đang có).

**SX-GV-20 Bảng giá vốn cho Kinh doanh**
- Đầu vào: giá đã duyệt (BTP, VTBB, phí, giá nơi gia công trọn gói), điều kiện thương mại theo nơi gia công.
- Đầu ra: bảng tra theo tên pháp lý, dòng, dạng, quy cách, nơi gia công với bốn mức giá; Kinh doanh nhập số thùng thì ra lượng
  và tổng tiền (SX-GV-18).
- Quy tắc: không hiện giá chưa duyệt; mỗi giá có ngày áp dụng; giá cũ chuyển *Ngưng áp dụng - có giá mới*.
- Ràng buộc: chỉ người được giao thương hiệu xem (SX-GV-34).

**SX-GV-25 Phiếu duyệt giá thành phẩm**
- Đầu vào: đơn thành phẩm, định mức TP đúng phiên bản, giá từng dòng tại ngày duyệt, giá khách hàng.
- Đầu ra: phiếu in theo mẫu thật, hai cột GVSX và GVKD, dòng giá BTP, giá VTBB, phí gia công / đóng gói, chi phí phụ gia, chi phí
  khác, tổng, VAT, giá TP cuối cùng; ba ô ký: người lập, người duyệt giá TP, người duyệt đơn hàng; trạng thái *Đã duyệt giá* trên
  đơn; giá duyệt lưu trên đơn (mục 3.1).
- Quy tắc: biên âm hoặc dưới mức yêu cầu thì không cho duyệt, chuyển Kinh doanh xem lại. Bản 0.1 gọi là *phiếu duyệt giá ba
  mức* theo quy trình số 5; cột giá tính thuế chỉ thêm khi phòng trả lời câu vòng 2 số 5.2.
- Liên kết: phần Đơn hàng (SX-DH), phần Công nợ (bản gốc để đối chiếu), SX-GV-35 (phiếu NL / BTP).

**SX-GV-10 Giá vốn hàng nhập khẩu dự kiến và thực tế**
- Đầu vào: mã ĐMH nhập khẩu, lần nhận, số lượng, giá ngoại tệ, tỷ giá; 12 dòng chi phí (mục 4.6) lấy từ chứng từ chi phí thu mua.
- Đầu ra: tổng giá vốn lô nhập (gồm VAT nhập khẩu), giá / kg; chênh dự kiến - thực tế kèm nguyên nhân; giá lô cho SX-GV-07; giá
  CPNK phân bổ cho dòng CPNK trong định mức BTPR.
- Quy tắc: trạng thái *Hoàn thành* khi đủ mọi dòng chi phí bắt buộc; chi phí chung chia theo giá trị (mặc định) hoặc khối lượng;
  không cộng CPNK hai lần.
- Liên kết: Thu mua (chi phí thu mua, ĐMH), tệp 12 (hàng đi đường, kho cảng), tệp 11 (mã CPNK, BTPR).

**SX-GV-35 Phiếu duyệt giá NL / BTP**
- Đầu vào: kết quả tính giá BTP (SX-GV-14) hoặc giá mua BTP sẵn; điều kiện thương mại của nơi cung cấp.
- Đầu ra: phiếu so sánh bốn cột, quyết định duyệt, giá chốt; dòng nhật ký duyệt giá (SX-GV-15).
- Quy tắc: thiếu mã BTP thuế hoặc công ty nhận hóa đơn thì không trình được khi đơn có cấu thành thuế.

**SX-GV-36 Chi phí sự cố, hủy đơn, hàng xử lý lại**
- Đầu vào: phiếu sự cố hoặc yêu cầu xử lý lại (số tiêu hủy, số sử dụng được, chi phí xử lý), đối tượng chịu, khoản mục chi phí.
- Đầu ra: chi phí theo đối tượng chịu; giá vốn mới của hàng sau xử lý; dòng cấn trừ chuyển phần Công nợ.
- Quy tắc: không đổi giá vốn đơn gốc; tỷ lệ thu hồi = sử dụng được / (sử dụng được + tiêu hủy).

**SX-GV-28 Kiểm giá nơi gia công tính tiền**
- Đầu vào: chuỗi tính tiền nơi gia công gửi (mã, số lượng, đơn giá, thành tiền), giá đã duyệt của đơn.
- Đầu ra: *Khớp* hoặc lệch theo từng dòng; khi lệch ghi nguyên nhân, người chốt, giá chốt.
- Liên kết: phần Công nợ; SX-GV-22 (giá thực tế).

---

## 8. Dữ liệu chính

Tên bảng là **đề xuất** để dễ hình dung. Luật chung: không đặt cột giá lên bảng sản phẩm `tab_product` (D-025); giá là bảng
riêng có hiệu lực theo ngày.

| Thực thể | Trường chính | Ghi chú |
|---|---|---|
| Bảng giá nơi gia công | nơi gia công, công ty ký, số hợp đồng, mã số chính sách giá, tên pháp lý, mã hàng hoặc mã ruột, loại bao bì, quy cách, đơn vị, đơn giá hợp đồng, cấu thành giá (danh sách thành phần có hay không, giá), MOQ, lượng tối thiểu năm, % phạt, % chiết khấu hai chiều, số ngày công nợ, dạng báo giá, ngày bắt đầu, ngày kết thúc, trạng thái, số lần đổi giá | Trạng thái dùng số nguyên nhỏ kèm bảng mã |
| Biểu phí phối trộn | nơi gia công, tên pháp lý, dòng V, màu, đơn vị, phí, quy đổi trên lít / kg, hiệu lực, trạng thái duyệt | |
| Biểu phí đóng gói | nơi gia công, mã PĐG, loại bao bì, dung tích từ, đến, đơn vị, giá chưa VAT, % VAT, hiệu lực, trạng thái duyệt | |
| Tham số giá | loại (tỷ giá, cước, hao hụt), áp dụng cho, giá trị, đơn vị, từ ngày, đến ngày, nguồn | |
| Yêu cầu khảo sát giá và kết quả | dùng lại `survey_request` của Thu mua nếu được; thêm: trạng thái chuẩn hóa, thời gian giữ giá, giá chốt báo Kinh doanh, kết quả Lab, quyết định của Kinh doanh | Cần soát mức dùng lại |
| Phiếu tính giá BTP | ngày, mã định mức BTP, mã BTP, cách tính (điều phối / GV tự tính), dòng nguyên liệu (mã, hàm lượng thực tế, lượng trên 1.000, nơi bán, giá), phí phối, giá BTP, trạng thái | |
| Quyết định giá (nhật ký duyệt) | loại đối tượng, mã, nơi cung cấp, giá cũ, giá đề xuất, giá duyệt, kết quả (giữ cũ / áp mới / đàm phán), người duyệt, ngày, chứng từ nguồn | Một dòng mỗi lần duyệt, không sửa |
| Giá TP theo đơn | đơn, mã HH, định mức TP, giá TP SX, giá TP KD, giá khách hàng, hai biên, loại giá (tạm gửi đơn / duyệt theo đơn / thực tế), giá tính thuế, trạng thái duyệt | Ba loại giá cùng một đơn, có cột chênh |
| Lô nhập khẩu và chi phí | mã ĐMH, lần nhận, loại (dự kiến / thực tế), ngày gửi, số lượng, giá ngoại tệ, tỷ giá, trạng thái đủ chi phí, nguyên nhân chênh; dòng chi phí (loại trong 12 loại, số tiền, chứng từ nguồn) | Mở rộng chi phí thu mua giá ba giai đoạn |
| Phiếu duyệt giá NL / BTP | mã BTP nội bộ, mã BTP thuế, công ty cấu thành, công ty nhận hóa đơn, loại (mua / phối), dòng giá, bốn cột so sánh, điều kiện thương mại, người kiểm tra, người duyệt, trạng thái | |
| Chi phí sự cố | phiếu sự cố hoặc đơn, mã, số tiêu hủy, số sử dụng được, giá vốn đơn vị, thiệt hại, đối tượng chịu, khoản mục, trạng thái cấn trừ | Dùng chung với phần Sự cố |
| Điều khoản hợp đồng | hợp đồng, loại điều khoản, ngưỡng, giá trị, kỳ, trạng thái cảnh báo | Gắn hợp đồng nhà cung cấp |
| Bảng giá Kinh doanh | khóa (tên pháp lý, dòng, dạng, quy cách, nơi gia công), bốn mức giá, ngày áp dụng, hết hạn, trạng thái | Sinh từ giá đã duyệt |
| Theo dõi hợp đồng | mã hợp đồng, nơi gia công, tên pháp lý, quy cách, số lượng hợp đồng, giá chính sách, hiệu lực, số đã lên, còn lại | Dùng chung với phần NCC GC |
| Sổ thay đổi giá và báo Kế toán | mã hàng, giá cũ, giá mới, giá SX mới, lý do, người duyệt, ngày áp dụng, trạng thái gửi Kế toán, ngày gửi, Kế toán xác nhận | |

**Đã có trên ERP, mở rộng thay vì làm mới:** sổ giá theo mã và nhà cung cấp `tab_product_price_ledger`, báo giá
`tab_product_price_quote`, định mức bao bì `tab_packaging_bom` và cách tính chi phí bao bì, lịch sử mua hàng, chi phí thu mua
giá ba giai đoạn, giá bình quân tồn kho, hợp đồng nhà cung cấp, yêu cầu khảo sát giá.

---

## 9. Liên kết với phần khác

| Phần | Giá cấp gì | Giá nhận gì |
|---|---|---|
| **Sản phẩm (SX-SP)** | Trạng thái giá BTP; ô *Duyệt giá* trên phiếu định mức | Định mức BTP, VTBB, TP đúng phiên bản và bên cung ứng; mã PPT, PĐG; dung tích, quy cách thùng; thể tích chốt đóng |
| **Kho (SX-KHO)** | Giá / kg lô nhập khẩu; quy tắc giá trị tồn VTBB (mục 4.7) | Giá nhập theo lô, giá nhập theo đơn mua, giá bình quân tồn, tồn thực tế và tồn lỗi để tính phí lưu kho, hàng đi đường |
| **Thu mua** | Giá chốt báo Kinh doanh; nhu cầu mua từ khảo sát | Báo giá nhà cung cấp, sổ giá, lịch sử mua, chi phí thu mua, chi phí nhập khẩu theo lần nhận, mã CPNK |
| **Đơn hàng gia công (SX-DH)** | Giá TP tạm, phiếu duyệt giá TP, mã số chính sách giá | Đơn, số lượng, nơi gia công, lệnh sản xuất, *Hóa đơn lấy từ NCC* |
| **Sự cố (SX-SC)** | Giá vốn đơn vị để tính thiệt hại; giá vốn hàng xử lý lại | Số tiêu hủy, số sử dụng được, đối tượng chịu |
| **NCC gia công (SX-NCC)** | Kết quả so sánh giá giữa các nơi | Hợp đồng, bảng giá, biểu phí, điều kiện thương mại |
| **Công nợ (SX-CN)** | Giá đã duyệt để kiểm tiền nơi gia công tính | Giá thực tế nơi gia công tính; chiết khấu, phạt, hao hụt, lưu kho (không vào giá vốn) |
| **Pháp lý (SX-PL)** | — | Công ty cấu thành, dòng hóa đơn, phí thuê tên |
| **Kế toán (Misa)** | Hồ sơ giá vốn, sổ thay đổi giá | Xác nhận đã nhận |

---

## 10. Câu hỏi cần phòng Sản xuất chốt

Các điểm tài liệu và câu trả lời vòng 1 còn lệch nhau (nguồn ở phụ lục):

1. **Hệ số 1,05** trên bảng giá nơi gia công (đơn giá = đơn giá hợp đồng × 1,05) là VAT 5 %, phụ phí hay chiết khấu? Phí đóng
   gói nhân 1,08 trong khi ô VAT để trống.
2. **Trước hay sau VAT**: vòng 1 trả lời mọi đơn giá đã gồm VAT; mẫu duyệt giá TP lại cộng VAT ở cuối; giá bình quân tồn kho
   trên ERP tính theo giá đơn mua. Cần một quy ước.
3. **Vận chuyển**: sổ nhập VTBB ghi giá đã gồm VAT và vận chuyển; vòng 1 trả lời giá nhập chưa gồm vận chuyển; vận chuyển trong
   giá BTP chưa chốt. *Vòng 2 (câu 5.6): phí chở giữa hai nơi gia công là chi phí của thương hiệu. Còn lại: chặng từ kho công ty tới nơi gia
   công, và phí vận chuyển có nằm trong giá nhập kho không ([đối chiếu](../nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md) mục Chờ chủ dự án quyết).*
4. **Một giá vốn hay hai**: vòng 1 chốt một giá vốn chung, GVKD chỉ là cách xem của Kinh doanh; báo cáo gửi Kế toán lại có cả
   giá TP KD và giá TP SX cùng biên KD - SX; quy trình số 3 ghi giữ bảo mật GVSX và GVKD giữa bộ phận. Giá TP KD khác giá TP
   SX ở những khoản nào?
5. **Hao hụt có vào giá không**: vòng 1 trả lời không; nhưng công thức bảng giá nhân lượng BTP với (1 + % hao hụt) và cộng 2 %
   vật tư, nên hao hụt đang vào giá qua lượng. Chốt cách hiểu. *Vòng 2: hao hụt khi phối không vào giá BTP (câu 5.4), lượng gửi không cộng
   hao hụt (câu 8.3). Còn phải chốt: công thức giá thành phẩm có thôi cộng 2 % vật tư không.*
6. **Giá VTBB dùng giá nào**: cao nhất 3 lần mua gần nhất (bảng giá Kinh doanh), giá nhập theo đơn mua (vòng 1), hay
   trung bình hoặc giá cao nhất trong báo cáo VTBB.
7. **Bốn mức giá** 1, 1.1, 2, 3: mức 2 và 3 nghĩa là gì, ai được dùng mức nào.
8. **Dòng công thức trên bảng giá** ghi *Thường* / *Cải tiến*, danh mục ghi V1 / V2: có phải một.
9. **Cấp duyệt giá**: sheet ghi *sếp*; quy trình ghi QLSX, Kinh doanh hoặc Giám đốc tùy bước. Ai duyệt bước nào, có ngưỡng
   tiền không.
10. **Giá trên phiếu xuất bán nội bộ** giữa thương hiệu, công ty ghi giá nào (vòng 1 chưa trả lời riêng).
11. **Mẫu duyệt giá NL / BTP đánh số nhảy 3 → 5**: khoản mục 4 đã bỏ là gì.
12. **Chiết khấu, phạt theo lệnh sản xuất** mới áp cho một nơi gia công: các nơi khác xử lý thế nào.
13. Các sheet ghi *nếu không dùng, xóa sheet này* (nhật ký duyệt giá, nhắc việc, tỷ giá và cước vận chuyển): đang dùng thật
    hay chỉ đề xuất.
14. Tệp *4. Bảng giá vốn kinh doanh* đang chia sẻ cho **bất kỳ ai có đường liên kết**: cần thu hẹp ngay (tài liệu 25 mục 6, L8).

Câu thêm sau đợt rà soát 07/12 (gửi ở [`cau-hoi/05-cau-hoi-vong-3.md`](cau-hoi/05-cau-hoi-vong-3.md) mục 1 và 2; câu 2, 3, 4, 5
ở trên đã nằm trong vòng 2):

15. VAT nhập khẩu, lưu kho cảng, lãi trả chậm, hư container có vào giá trị lô nhập không, hay chỉ vào giá báo Kinh doanh.
16. Tỷ giá nào cho bộ dự kiến và bộ thực tế; tỷ lệ 5 % VAT, 2 % hãng tàu trên mẫu có phải luật.
17. Phí lưu kho, phí phạt dự trù có cộng vào giá báo Kinh doanh không.
18. Ba ô ký trên mẫu duyệt giá TP do ai giữ.
19. Giá tạm gửi đơn và giá duyệt theo đơn lệch nhau thì lấy giá nào.
20. Phí thuê tên phân bổ cho công ty nội bộ, thương hiệu theo cách nào.
21. Giá bán NL, VTBB cho nơi gia công; định giá tồn khi ngưng hợp tác.

## 11. Phase gợi ý

Phần Giá làm **sau** Sản phẩm (định mức) và Kho (giá nhập), vì giá TP tính ra từ hai phần đó. Thứ tự trong phần Giá:

| Bước | Tính năng | Lý do |
|---|---|---|
| 1 | SX-GV-01, 02, 03, 04, 34 | Nền: bảng giá, biểu phí, tham số, quyền xem giá |
| 2 | SX-GV-07, 08, 09, 10, 14, 37 | Nguồn giá, giá lô nhập khẩu, giá trị tồn VTBB, giá BTP |
| 3 | SX-GV-18, 19, 20, 21 | Giá TP từ định mức, bảng giá Kinh doanh (thay tệp 4) |
| 4 | SX-GV-11, 12, 13, 15, 16 | Khảo sát và duyệt giá (thay tệp 3, dùng lại khảo sát của Thu mua) |
| 5 | SX-GV-24, 25, 35, 28, 22 | Duyệt giá đơn, phiếu duyệt giá, kiểm giá sau sản xuất (đi cùng phần Đơn hàng) |
| 6 | SX-GV-26, 27, 30, 31, 33 | Giá tính thuế, báo Kế toán, báo cáo biên |
| sau | SX-GV-05, 06, 17, 23, 29, 32, 36, 38 | Bổ trợ; SX-GV-36 đi cùng phần Sự cố |

## Phụ lục — Nguồn đã đọc

- Drive QL Giá vốn bản 07/12/2026: *0. Hướng dẫn* (luồng 6 bước, B1 đến B14, nhịp làm việc), *1. Đầu vào giá vốn*, *2. KD
  chính sách NCC GC*, *3. Khảo sát GV*, *4. Bảng giá vốn kinh doanh* (đọc trực tiếp trên Google Sheets), *5. Duyệt đơn hàng BTP
  và TP*, *6. Báo cáo giá vốn gửi Kế toán*. Tổng hợp thay đổi ở
  [`nghien-cuu/25`](../nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.4, 3.5, 4.2.
- Kiểm kê và công thức bản 26/11: tài liệu nghiên cứu số 18 (giá vốn, mua hàng, công nợ, tồn kho) mục 2 (a) đến (d), (f),
  mục 3, mục 5.
- Quy trình số 3, bước duyệt giá của quy trình điều phối thành phẩm, quy trình quản lý dữ liệu: tài liệu nghiên cứu số 16
  (khung quy trình và pháp lý sản xuất).
- Bản chép từng tệp nguồn (Drive giá vốn, Drive QLDL, sổ VTBB, sổ sự cố):
  [`nghien-cuu/ban-do-tep`](../nghien-cuu/ban-do-tep/README.md).
- Đợt rà soát lại giá 07/12/2026 (bốn báo cáo và sổ VTBB, bảng điểm và nơi sửa):
  [`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md).
- Câu trả lời vòng 1 phần giá và các chỗ lệch M3, M7, M9, M12:
  [`nghien-cuu/22`](../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md) mục 3.4, 4.4, 5.
