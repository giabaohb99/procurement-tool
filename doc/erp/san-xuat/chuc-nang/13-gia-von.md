# 13 — GIÁ: GIÁ VỐN, BẢNG GIÁ NƠI GIA CÔNG, DUYỆT GIÁ, GIÁ TÍNH THUẾ

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 07/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## 1. Phần này là gì

Tài liệu này mô tả phần **Giá** của phân hệ Sản xuất gia công: giá nhà cung cấp gia công (NCC GC) báo và giá theo hợp đồng,
biểu phí phối trộn và phí sang chai đóng gói, nguồn giá đầu vào (giá nhập kho nguyên liệu, bán thành phẩm, vật tư bao bì),
cách tính giá bán thành phẩm (BTP) và giá thành phẩm (TP), khảo sát và duyệt giá, bảng giá vốn gửi Kinh doanh, duyệt giá đơn
hàng, phần giá tính thuế (phiếu duyệt giá ba mức, định mức thuế, dòng hóa đơn) và báo cáo giá vốn gửi Kế toán.

Nguồn là bộ *Drive QL Giá vốn* (sáu tệp, bản 07/12/2026), quy trình số 3 *Khảo sát và tính giá vốn* trong tệp *QUY TRÌNH SẢN
XUẤT*, phần giá của quy trình điều phối thành phẩm và quy trình quản lý dữ liệu, cùng câu trả lời vòng 1 của phòng. Dữ liệu
trong các tệp phần lớn là **mẫu và ví dụ**; tài liệu chỉ rút cấu trúc, công thức và quy định. Phần công nợ, đối chiếu công nợ,
thanh toán, dự chi nằm ở phần Công nợ (SX-CN, chưa viết); ở đây chỉ nêu chỗ giá nối sang.

Bối cảnh: DEGO không tự sản xuất. Giá một thành phẩm ghép từ ruột (BTP), bao bì (VTBB), phí gia công của nơi gia công và chi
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
| Điều phối VTBB, Thu mua | ĐP VTBB, TM | Cấp giá vật tư bao bì và nguyên liệu (giá nhập kho, báo giá nhà cung cấp). |
| Pháp lý | PL | Cấp phí thuê tên, phí lưu hành, hợp quy; xác định công ty cấu thành và dòng hóa đơn cho phần giá tính thuế. |
| Quản lý sản xuất | QLSX | Duyệt giá đơn hàng, ký phiếu duyệt giá ba mức; duyệt khi nhận hàng thực tế làm đổi định mức hoặc giá. |
| Phòng Tài chính kế toán | P TCKT | Nhận hồ sơ giá vốn và sổ thay đổi giá, xác nhận đã nhận; dùng *tổng giá thành phẩm Kinh doanh* để ghi báo cáo kinh doanh. |

---

## 3. Khái niệm

### 3.1 Ba lúc tính giá

| Lúc | Gọi là | Dùng để |
|---|---|---|
| Chưa có đơn, Kinh doanh hỏi giá | Giá khảo sát | Báo giá khách, đưa vào bảng giá vốn Kinh doanh |
| Có đơn, trước khi gửi nơi gia công | Giá duyệt đơn (giá tạm, giá dự kiến) | Quyết định có đi đơn không (biên đủ chưa) |
| Hàng về, nơi gia công tính tiền | Giá thực tế | Hồ sơ giá vốn gửi Kế toán, đối chiếu công nợ, làm căn cứ khảo sát sau |

### 3.2 Cấu trúc giá

```
Giá BTP (ruột, theo lít / kg)
  = nguyên liệu cấu thành + phí phối + phụ gia + vận chuyển (chưa chốt) + chi phí khác
  nguyên liệu cấu thành trên 1 lít BTP = lượng NL trên 1.000 lít (từ định mức BTP) × giá NL / 1.000

Giá TP (theo đơn vị thành phẩm: chai, gói)
  = giá BTP × dung tích + Σ (giá vật tư × định mức trên 1 TP) + phí sang chai đóng gói + chi phí khác
  chỉ cộng phần DEGO cấp; phần nơi gia công lo đã nằm trong giá nơi gia công
  giá TP cuối cùng = tổng trên + VAT
```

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

### 3.6 Phần giá tính thuế

- **Cấu thành nội bộ và cấu thành thuế**: cùng một thành phẩm có hai bộ định mức (xem tệp 11 mục 3.5); giá cũng có hai lớp.
- **Phiếu duyệt giá ba mức**: giá vốn nội bộ, giá vốn tính thuế, giá Kinh doanh bán; QLSX ký; QLDL giữ bản gốc để đối chiếu
  công nợ.
- **Dòng hóa đơn**: chuỗi pháp nhân hóa đơn đi qua (nơi gia công, công ty trung gian, DEGO, thương hiệu). Bán giữa các công ty
  nội bộ có phiếu đề nghị xuất bán và phụ lục bán hàng.
- **Phí thuê tên, phí lưu hành, hợp quy, kiểm nghiệm**: theo tên pháp lý và công ty thuê; **không cộng vào giá vốn**, ghi chi
  phí.

---

## 4. Quy tắc

### 4.1 Quy tắc nguồn giá

| Thành phần | Nguồn giá | Ghi chú |
|---|---|---|
| Nguyên liệu, BTP | Giá nhập kho **theo lô** | Có kết quả Lab theo lô |
| Vật tư bao bì (giá vốn trên sổ) | Giá nhập kho theo **mã đơn mua Misa** | Không có mã đơn Misa thì không tra được giá |
| Vật tư bao bì (bảng giá Kinh doanh) | **Giá cao nhất của 3 lần mua gần nhất**, cộng VAT, cộng 2 % hao hụt | Theo tệp *4. Bảng giá vốn kinh doanh* bản 07/12 |
| Phí phối, phí đóng gói | Biểu phí đang áp dụng của nơi gia công | Phí phối tính theo thể tích hoặc khối lượng ruột thực pha |
| Hàng nhập khẩu | Giá ngoại tệ × tỷ giá + chi phí nhập khẩu; có bản dự kiến và bản thực tế theo từng lần nhận | Khối *Tổng giá vốn* ở tệp 1, gắn mã đơn mua (ĐMH) |
| Tham số chung | Tỷ giá, cước vận chuyển theo kg, hao hụt theo dạng BTP | Bảng tham số có *từ ngày*, *đến ngày* |

### 4.2 Quy tắc tính lượng cho đơn (bảng giá Kinh doanh)

| Đại lượng | Công thức |
|---|---|
| Số thành phẩm | Số thùng × số chai một thùng |
| Lượng BTP (lít, kg) | Số thành phẩm × dung tích × (1 + % hao hụt BTP); ô trống là 0 % |
| Chai, nhãn, nhãn dán thùng | Số thành phẩm × định mức × (1 + 2 %) |
| Thùng | Làm tròn lên số nguyên |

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

- **Cộng vào giá vốn**: nguyên liệu, phụ gia, phí phối, vật tư bao bì phần DEGO cấp, phí sang chai đóng gói, chi phí khác theo
  đơn (vận chuyển, kiểm nghiệm theo đơn).
- **Không cộng vào giá vốn** (vòng 1 và tệp 4): hao hụt, phí lưu kho, chiết khấu, phí phạt, phí thuê tên, đăng ký danh mục,
  hợp quy, kiểm nghiệm định kỳ. Các khoản này đi vào công nợ hoặc chi phí.
- **Mọi đơn giá đã gồm VAT** (vòng 1). Riêng vận chuyển trong giá BTP chưa chốt.

### 4.5 Quy tắc duyệt giá đơn hàng

1. Giá vốn là một trong 7 bộ phận phải duyệt trước khi đơn thành phẩm được lập lệnh sản xuất (5 bộ phận với đơn mua, phối
   NL / BTP).
2. Biên âm hoặc thấp hơn mức yêu cầu thì gửi Kinh doanh xem lại giá bán; Kinh doanh đồng ý thì đi đơn, không thì ngưng hoặc
   hủy.
3. Đơn ngoài dự trù phải cộng thêm 3 ngày để khảo sát giá.
4. Đơn ghi mã số chính sách giá của nơi gia công.
5. Hồ sơ giá vốn gửi Kế toán **trong ngày nhận lệnh sản xuất**; nhận hàng thực tế làm đổi định mức thì tính lại, trình QLSX.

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
| 6 | Cấp duyệt | Duyệt giá chốt |
| 7 | Kinh doanh | *Kết thúc khảo sát* hoặc *Yêu cầu khảo sát thêm* |

Quy mô: 30 đến 41 yêu cầu khảo sát mỗi tháng (vòng 1).

### 5.2 Duyệt giá đơn hàng

| Bước | Ai | Việc |
|---|---|---|
| 1 | Kinh doanh, ĐP TP | Lên đơn; ĐP TP ghi đơn vào sổ điều phối |
| 2 | ĐP NL/BTP, ĐP VTBB, QLDL | Có định mức BTP, định mức VTBB, phí nơi gia công thì GV duyệt **giá TP tạm** |
| 3 | GV | Nhập mã đơn vào định mức TP; tính giá TP SX, giá TP KD, biên KD - SX và KH - KD theo đơn |
| 4 | GV, QLSX | Lập **phiếu duyệt giá ba mức** (giá vốn nội bộ, giá vốn tính thuế, giá Kinh doanh bán), QLSX ký; ghi *Đã duyệt giá* trên sổ điều phối |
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
| SX-GV-06 | Phí thuê tên, lưu hành, hợp quy | Theo tên pháp lý + công ty thuê: phí thuê tên, phí lưu hành, hợp quy, chi khác, tổng chi phí trong thời gian sở hữu; ghi chi phí, không vào giá vốn. | Phí thuê tên và phí danh mục; Tổng pháp lý | **Chưa** | Thấp — thuộc Pháp lý, ở đây chỉ để biết không cộng vào giá |

### 6.2 Nhóm B — Nguồn giá đầu vào

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-07 | Giá nhập kho NL / BTP theo lô | Giá mỗi lô nhập, kèm kết quả Lab; là giá dùng tính giá BTP. | Giá Nhập kho NL/BTP | **Một phần** — sổ giá `tab_product_price_ledger` và giá bình quân tồn theo mã; chưa có giá theo lô. | Cao |
| SX-GV-08 | Giá nhập VTBB theo đơn mua | Tra giá theo mã đơn mua, ngày nhận, mã, số lượng nhận. | Giá Nhập kho VTBB | **Có** phần lõi — lịch sử mua hàng ghi từ lúc nhận hàng; sổ giá; giá mua gần nhất. | Trung bình |
| SX-GV-09 | Giá VTBB dùng cho bảng giá | Quy tắc chọn giá: cao nhất 3 lần mua gần nhất + VAT + 2 %; cho phép đổi quy tắc (gần nhất, bình quân). | Tệp 4 sheet 3 | **Một phần** — màn *Giá mua gần nhất*, *Lịch sử giá* có số liệu; chưa có quy tắc chọn. | Trung bình |
| SX-GV-10 | Giá vốn hàng nhập khẩu dự kiến và thực tế | Theo mã đơn mua và lần nhận: số lượng, giá ngoại tệ, tỷ giá, các khoản chi phí; trạng thái đã đủ chi phí hay chưa. | Khối *Tổng giá vốn* tệp 1 | **Một phần** — chi phí thu mua giá ba giai đoạn phân bổ chi phí về hàng vào giá. | Trung bình |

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
| SX-GV-25 | Phiếu duyệt giá ba mức | Giá vốn nội bộ, giá vốn tính thuế, giá Kinh doanh bán; in ký; lưu bản gốc. | Mẫu duyệt giá TP, NL/BTP; QT5 bước 2.7 | **Chưa** | Cao |
| SX-GV-26 | Giá vốn tính thuế | Tính theo định mức thuế và công ty cấu thành; mỗi công ty nội bộ một bộ. | BĐM thuế; phiếu duyệt giá | **Chưa** | Trung bình — chờ định nghĩa định mức thuế |
| SX-GV-27 | Dòng hóa đơn và giá bán nội bộ | Chuỗi pháp nhân hóa đơn của đơn; giá trên phiếu xuất bán nội bộ giữa thương hiệu, công ty. | DUYỆT ĐƠN HÀNG (pháp lý); QT6 bước A5 | **Chưa** | Trung bình |
| SX-GV-28 | Kiểm giá nơi gia công tính tiền | So đơn giá nơi gia công gửi với giá đã duyệt; *Khớp* / lệch; ghi người chốt khi lệch. | Công nợ TP đóng gói (QLDL) | **Chưa** | Cao — chặn trả tiền sai |
| SX-GV-29 | Chiết khấu và phí phạt theo lệnh sản xuất | Thành tiền = số lượng × đơn giá công nợ × % chiết khấu hoặc % phạt; tra theo tên pháp lý + dung tích + kỳ; không vào giá vốn. | CP khác từ NCC GC | **Chưa** | Thấp — đi vào công nợ |

### 6.6 Nhóm F — Báo cáo và kế toán

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-GV-30 | Hồ sơ giá vốn gửi Kế toán | Danh sách đơn kèm giá TP KD, SX, biên; trạng thái gửi, Kế toán xác nhận; kiểm trùng. | Tệp 6 sheet 1 | **Chưa** | Cao |
| SX-GV-31 | Sổ thay đổi giá | Mỗi lần giá TP Kinh doanh đổi: cũ, mới, giá SX mới, lý do, người duyệt, đã báo Kế toán. | Tệp 6 sheet 2 | **Một phần** — nhật ký thao tác chung; sổ giá có lịch sử. | Trung bình |
| SX-GV-32 | Tra cứu lịch sử giá | Giá đã duyệt và giá thực tế theo mã, tên pháp lý, nơi gia công; so với giá đã mua và giá thị trường. | Drive giá vốn (lưu trữ) | **Một phần** — lịch sử mua hàng, giá mua gần nhất, tra cứu thị trường hải quan. | Trung bình |
| SX-GV-33 | Báo cáo biên lợi nhuận | Biên theo đơn, thương hiệu, nơi gia công, kỳ; đơn biên âm. | Tổng hợp giá TP SX-KD | **Chưa** | Trung bình |
| SX-GV-34 | Bảo mật giá vốn | Ai xem giá vốn, giá SX, giá KD; nhóm giá vốn là cấp bảo mật 2; Kinh doanh chỉ xem thương hiệu được chỉ định. | QT3 (lưu ý bảo mật); sheet nhóm Zalo | **Một phần** — phân quyền theo chức năng (vd `packaging_cost.read`), chưa có quyền theo cột giá. | Cao — trước khi nạp giá thật |

Tổng cộng **34 tính năng**: 6 (A) + 4 (B) + 7 (C) + 6 (D) + 6 (E) + 5 (F).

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
- Quy tắc: giá NL trên 1 lít BTP = lượng NL trên 1.000 × giá NL / 1.000; giá BTP = phần NL + phí phối (+ phụ gia, vận chuyển,
  chi phí khác khi chốt). Ghi ngày nơi bán giữ giá.
- Liên kết: SX-GV-07, SX-GV-02, SX-GV-15; tệp 11 SX-SP-27.

**SX-GV-19 Cấu trúc giá TP theo định mức**
- Đầu vào: định mức TP đúng phiên bản (dòng BTP, dòng vật tư, dòng phí, bên cung ứng từng dòng), giá từng dòng tại ngày tính.
- Đầu ra: giá TP trên 1 đơn vị, chia theo thành phần; cảnh báo thiếu giá.
- Quy tắc: chỉ cộng dòng DEGO cấp; dòng nơi gia công lo lấy từ bảng giá nơi gia công (giá trọn gói đã gồm phần đó); cộng VAT
  một lần ở cuối nếu các đơn giá thành phần chưa gồm VAT (chờ câu hỏi 2).
- Liên kết: tệp 11 SX-SP-32, SX-SP-40 (mở rộng từ cách tính chi phí bao bì đang có).

**SX-GV-20 Bảng giá vốn cho Kinh doanh**
- Đầu vào: giá đã duyệt (BTP, VTBB, phí, giá nơi gia công trọn gói), điều kiện thương mại theo nơi gia công.
- Đầu ra: bảng tra theo tên pháp lý, dòng, dạng, quy cách, nơi gia công với bốn mức giá; Kinh doanh nhập số thùng thì ra lượng
  và tổng tiền (SX-GV-18).
- Quy tắc: không hiện giá chưa duyệt; mỗi giá có ngày áp dụng; giá cũ chuyển *Ngưng áp dụng - có giá mới*.
- Ràng buộc: chỉ người được giao thương hiệu xem (SX-GV-34).

**SX-GV-25 Phiếu duyệt giá ba mức**
- Đầu vào: đơn thành phẩm, định mức nội bộ và định mức thuế, giá TP nội bộ, giá TP tính thuế, giá Kinh doanh bán.
- Đầu ra: phiếu in có ô ký (người lập, người duyệt giá, QLSX); trạng thái *Đã duyệt giá* trên đơn.
- Quy tắc: biên âm hoặc dưới mức yêu cầu thì không cho duyệt, chuyển Kinh doanh xem lại.
- Liên kết: phần Đơn hàng (SX-DH), phần Công nợ (bản gốc để đối chiếu).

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
| Giá TP theo đơn | đơn, mã HH, định mức TP, giá TP SX, giá TP KD, giá khách hàng, hai biên, loại (dự kiến / thực tế), giá tính thuế, trạng thái duyệt | |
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
| **Kho (SX-KHO)** | — | Giá nhập theo lô, giá nhập theo đơn mua, giá bình quân tồn |
| **Thu mua** | Giá chốt báo Kinh doanh; nhu cầu mua từ khảo sát | Báo giá nhà cung cấp, sổ giá, lịch sử mua, chi phí thu mua |
| **Đơn hàng gia công (SX-DH)** | Giá TP tạm, phiếu duyệt giá ba mức, mã số chính sách giá | Đơn, số lượng, nơi gia công, lệnh sản xuất |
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
   giá BTP chưa chốt.
4. **Một giá vốn hay hai**: vòng 1 chốt một giá vốn chung, GVKD chỉ là cách xem của Kinh doanh; báo cáo gửi Kế toán lại có cả
   giá TP KD và giá TP SX cùng biên KD - SX; quy trình số 3 ghi giữ bảo mật GVSX và GVKD giữa bộ phận. Giá TP KD khác giá TP
   SX ở những khoản nào?
5. **Hao hụt có vào giá không**: vòng 1 trả lời không; nhưng công thức bảng giá nhân lượng BTP với (1 + % hao hụt) và cộng 2 %
   vật tư, nên hao hụt đang vào giá qua lượng. Chốt cách hiểu.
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

## 11. Phase gợi ý

Phần Giá làm **sau** Sản phẩm (định mức) và Kho (giá nhập), vì giá TP tính ra từ hai phần đó. Thứ tự trong phần Giá:

| Bước | Tính năng | Lý do |
|---|---|---|
| 1 | SX-GV-01, 02, 03, 04, 34 | Nền: bảng giá, biểu phí, tham số, quyền xem giá |
| 2 | SX-GV-07, 08, 09, 14 | Nguồn giá và giá BTP |
| 3 | SX-GV-18, 19, 20, 21 | Giá TP từ định mức, bảng giá Kinh doanh (thay tệp 4) |
| 4 | SX-GV-11, 12, 13, 15, 16 | Khảo sát và duyệt giá (thay tệp 3, dùng lại khảo sát của Thu mua) |
| 5 | SX-GV-24, 25, 28, 22 | Duyệt giá đơn, kiểm giá sau sản xuất (đi cùng phần Đơn hàng) |
| 6 | SX-GV-26, 27, 30, 31, 33 | Giá tính thuế, báo Kế toán, báo cáo biên |
| sau | SX-GV-05, 06, 10, 17, 23, 29, 32 | Bổ trợ |

## Phụ lục — Nguồn đã đọc

- Drive QL Giá vốn bản 07/12/2026: *0. Hướng dẫn* (luồng 6 bước, B1 đến B14, nhịp làm việc), *1. Đầu vào giá vốn*, *2. KD
  chính sách NCC GC*, *3. Khảo sát GV*, *4. Bảng giá vốn kinh doanh* (đọc trực tiếp trên Google Sheets), *5. Duyệt đơn hàng BTP
  và TP*, *6. Báo cáo giá vốn gửi Kế toán*. Tổng hợp thay đổi ở
  [`nghien-cuu/25`](../nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.4, 3.5, 4.2.
- Kiểm kê và công thức bản 26/11: [`nghien-cuu/18`](../nghien-cuu/18-gia-von-mua-hang-cong-no-ton-kho.md) mục 2 (a) đến (d),
  (f), mục 3, mục 5.
- Quy trình số 3, bước duyệt giá của quy trình điều phối thành phẩm, quy trình quản lý dữ liệu:
  [`nghien-cuu/16`](../nghien-cuu/16-khung-quy-trinh-va-phap-ly-san-xuat.md).
- Câu trả lời vòng 1 phần giá và các chỗ lệch M3, M7, M9, M12:
  [`nghien-cuu/22`](../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md) mục 3.4, 4.4, 5.
