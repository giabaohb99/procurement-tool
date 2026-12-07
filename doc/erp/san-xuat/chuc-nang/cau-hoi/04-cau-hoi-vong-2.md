# CÂU HỎI VÒNG 2: DỮ LIỆU SẢN PHẨM VÀ TỒN KHO

| | |
|---|---|
| Bản | 2.0 |
| Ngày | 07/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp, chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cảm ơn anh chị đã trả lời 200/201 câu ở vòng 1 (bản tổng hợp:
[`../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](../../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md)).

Vòng 1 phần lớn là câu xác nhận *đúng / chưa đúng*. Vòng này team DX cần hiểu **dữ liệu của một sản phẩm thật sự nằm ở đâu và
gồm những gì**, để dựng lại trên phần mềm cho đúng cách anh chị đang làm. Vì vậy cả 27 câu đều là **câu mở**.

**Cách trả lời**

- Không trả lời *đúng*, *sai*, *có*, *không*. Viết lại cách anh chị **đang làm thật**, ngắn gọn, gạch đầu dòng là đủ.
- Câu hỏi về tệp: ghi **tên tệp và tên sheet (tab)** đúng như trên Drive, kèm đường dẫn nếu tiện.
- Cần ví dụ thì dùng **dòng giả** (mã giả, số giả). Không cần gửi số liệu thật.
- Câu nào không thuộc phần mình phụ trách thì ghi tên người trả lời thay.

---

## Phần A. Dữ liệu của một sản phẩm

### A1. Các tệp đang dùng

**A1.1 Liệt kê tất cả tệp, sheet đang chứa thông tin về mã hàng (hàng hóa, vật tư bao bì, nguyên liệu, bán thành phẩm).**
Team DX đang biết: Data HH, Data VTBB, Data NLBTP (Drive Đầu vào SX); 18. TT SP (tệp Quy trình Sản xuất); BDM BTP, BDM VTBB,
BDM TP; Sổ quản lý nhãn mác. Anh chị bổ sung tệp còn thiếu và gạch tệp đã bỏ.
Với mỗi tệp ghi: tên tệp, tên sheet, tệp đó dùng để làm gì.
*Ví dụ cách trả lời: Data VTBB, sheet DM CHAI: danh sách mã chai, nắp và đặc điểm từng mã.*

Trả lời: ………………………………

**A1.2 Mỗi tệp ở câu A1.1: ai tạo dòng mới, ai được sửa, sửa vào lúc nào?**
*Ví dụ: Data HH: QLDL thêm dòng khi có mã mới được duyệt; Pháp lý sửa cột tên pháp lý khi có công bố mới.*

Trả lời: ………………………………

**A1.3 Cùng một thông tin (tên, quy cách, thương hiệu...) mà hai tệp ghi khác nhau thì anh chị tin tệp nào? Vì sao?**

Trả lời: ………………………………

### A2. Một mã gồm những thông tin gì

**A2.1 Khai một mã hàng hóa (HH) mới: anh chị điền những cột nào? Chia hai nhóm: bắt buộc điền ngay, và điền dần về sau.**
Ghi tên cột đúng như trong tệp.

Trả lời: ………………………………

**A2.2 Như câu A2.1 cho mã vật tư bao bì (chai, nắp, nhãn, thùng, túi).** Loại nào có cột riêng thì ghi riêng loại đó.

Trả lời: ………………………………

**A2.3 Như câu A2.1 cho mã nguyên liệu và mã bán thành phẩm.**

Trả lời: ………………………………

**A2.4 Hai mã vật tư bao bì cùng loại (ví dụ hai mã chai) khác nhau ở những điểm nào thì anh chị coi là hai mã khác nhau?**
*Ví dụ: chai khác nhau khi khác dung tích, cổ chai, màu, chất liệu, hình dạng.*

Trả lời: ………………………………

**A2.5 Thông tin nào là chung cho cả một dòng sản phẩm (dùng cho mọi dung tích, mọi mùi), không riêng từng mã HH?**
*Ví dụ: thương hiệu, công dụng, tên pháp lý chung, hình ảnh chung.*

Trả lời: ………………………………

### A3. Liên kết giữa các mã

**A3.1 Một mã HH nối với mã bán thành phẩm (ruột), mã vật tư bao bì, mã nguyên liệu bằng cách nào: ghi ở tệp nào, cột nào?**
*Ví dụ: BDM TP, mỗi dòng có cột Mã HH, Mã BTP, các cột Mã chai, Mã nắp, Mã nhãn.*

Trả lời: ………………………………

**A3.2 Mỗi nơi gia công gọi mã của mình bằng mã gì? Bảng đối chiếu mã DEGO với mã nơi gia công đang để ở tệp nào, gồm những
cột gì, ai giữ?**
Nếu một mã của mình ứng với nhiều mã bên họ (hoặc ngược lại), cho một ví dụ bằng mã giả.

Trả lời: ………………………………

**A3.3 Một mã có những đơn vị tính nào (khi mua, khi lưu kho, khi gửi nơi gia công, khi bán)? Đổi qua lại thế nào, ghi hệ số
ở đâu, ai ghi?**
*Ví dụ: nguyên liệu mua theo can 20 lít, tồn theo kg, 1 can = 22 kg, Điều phối NL ghi ở cột Quy đổi của Data NLBTP.*

Trả lời: ………………………………

### A4. Tạo mã và đổi mã

**A4.1 Kể lại từng bước một lần tạo mã HH mới, từ lúc có ý tưởng tới lúc mã dùng được trên đơn: ai làm, làm trên tệp nào,
ai duyệt, và mã được tạo trên Misa ở bước nào.**

Trả lời: ………………………………

**A4.2 Những thay đổi nào bắt buộc tạo mã mới? Những thay đổi nào giữ mã cũ và chỉ sửa thông tin?**
Mỗi trường hợp cho một ví dụ.

Trả lời: ………………………………

**A4.3 Mã có hậu tố (ví dụ HH0223.1) khác mã gốc HH0223 ở điểm nào? Hai mã đó tồn kho riêng hay chung? Khách hàng có thấy
khác không?**

Trả lời: ………………………………

**A4.4 Có loại mã nào chỉ dùng trong Sản xuất, không tạo trên Misa? Kể tên loại mã và lý do.**

Trả lời: ………………………………

---

## Phần B. Tồn kho

### B1. Tồn kho đang ghi ở đâu

**B1.1 Liệt kê các tệp, sheet đang theo dõi nhập, xuất, tồn (vật tư bao bì, nguyên liệu, bán thành phẩm, thành phẩm). Mỗi tệp
ghi: theo dõi loại hàng nào, kho nào, ai cập nhật, cập nhật lúc nào.**

Trả lời: ………………………………

**B1.2 Một dòng tồn trong tệp gồm những cột nào? Chép lại tiêu đề các cột và điền một dòng giả làm ví dụ.**

Trả lời: ………………………………

**B1.3 Liệt kê các kho đang có (kho của mình, kho tại từng nơi gia công, kho lỗi...). Mỗi kho ghi: ai giữ số, hàng thuộc công ty
nào, thương hiệu nào.**

Trả lời: ………………………………

### B2. Nhập và xuất

**B2.1 Hàng nhập kho có những trường hợp nào? Mỗi trường hợp cần giấy tờ gì, ai ghi vào tệp, ai duyệt?**
Riêng trường hợp hàng mua về chưa có hóa đơn: anh chị ghi thế nào cho tới khi có hóa đơn?

Trả lời: ………………………………

**B2.2 Hàng xuất kho có những trường hợp nào? Với xuất theo đơn thành phẩm: một dòng xuất đi qua những trạng thái nào, ai đổi
trạng thái, khi nào?**

Trả lời: ………………………………

**B2.3 Hàng lỗi, hư hỏng được ghi thế nào: chuyển sang kho khác, đổi tình trạng trong cùng kho, hay cách khác? Hàng lỗi sau đó
được xử lý ra sao?**

Trả lời: ………………………………

### B3. Lô và hạn dùng

**B3.1 Những loại hàng nào anh chị đang ghi số lô, hạn dùng? Số lô lấy từ đâu (nhà cung cấp in sẵn, nơi gia công đặt, mình tự
đặt) và ghi ở tệp nào, cột nào?**

Trả lời: ………………………………

**B3.2 Khi cần tìm một lô thành phẩm làm từ lô nguyên liệu nào (hoặc ngược lại), hiện anh chị tìm bằng cách nào?**

Trả lời: ………………………………

### B4. Đối chiếu, chốt số, bắt đầu dùng phần mềm

**B4.1 Kể lại các bước đối chiếu tồn với nơi gia công mỗi kỳ: dùng tệp nào, so những cột nào, lệch thì xử lý thế nào, xong
thì chốt số ra sao.**

Trả lời: ………………………………

**B4.2 Tồn có thể sản xuất hiện anh chị tính thế nào? Ghi cách tính bằng lời.**
*Ví dụ: tồn thực tế trừ phần đã giữ cho đơn dự trù và đơn đang sản xuất.*

Trả lời: ………………………………

**B4.3 Khi bắt đầu dùng phần mềm, số tồn đầu kỳ nên lấy ở mốc nào, từ tệp nào? Vì sao chọn mốc đó?**

Trả lời: ………………………………

**B4.4 Ba báo cáo tồn kho, sản phẩm anh chị cần nhất là gì? Mỗi báo cáo ghi: ai xem, xem lúc nào, để quyết định việc gì.**

Trả lời: ………………………………
