# 15 — SỰ CỐ SẢN XUẤT: TIẾP NHẬN, PHÂN NHÓM LỖI, PHƯƠNG ÁN, HÀNG LỖI, CHI PHÍ VÀ BÊN CHỊU, CHỈ SỐ NƠI GIA CÔNG

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 08/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## 1. Phần này là gì

Tài liệu này mô tả phần **Sự cố sản xuất** của phân hệ Sản xuất gia công: mọi việc từ lúc có người báo hàng lỗi hoặc đơn gặp
vướng, tới lúc hàng lỗi được xử lý xong, chi phí đã ghi đúng bên chịu và bài học được lưu cho đơn sau. Gồm hai loại theo hai quy
trình của phòng Sản xuất:

- **Sự cố trong sản xuất** (quy trình số 11): phát sinh **trước khi có thành phẩm hoàn thiện nhập kho**, ở giai đoạn chuẩn bị
  nguyên liệu (NL), bán thành phẩm (BTP), vật tư bao bì (VTBB), giai đoạn phối chế, gia công tại nơi gia công, và điều kiện pháp
  lý, điều kiện vận hành của nơi gia công khi đang làm đơn. Điều phối thành phẩm (ĐP TP) xử lý.
- **Sự cố sau sản xuất** (quy trình số 12): thành phẩm tại nơi gia công, tại kho Dr.Xanh, hàng đã bán tại khách, hàng đang vận
  chuyển. Nhân viên xử lý sự cố (XLSC) xử lý.

Đây là phần thứ 6 của [lộ trình](../plans/261126-lo-trinh-san-xuat-gia-cong/plan.md) (phase 6), làm sau Kho cho sản xuất (phase
4) và Đơn hàng gia công (phase 5). Lộ trình ghi điểm xong: *sự cố gắn được với đơn và kho lỗi, ra báo cáo theo khung BC SỰ CỐ SX*.

Ranh giới với các phần đã viết:

- **Kho** ([`12-kho.md`](12-kho.md)) giữ phần ghi sổ hàng lỗi: danh mục kho lỗi (`KHO NCCXL_<tên nơi gia công>`, kho lỗi DEGO,
  kho Dr.Xanh thu hàng lỗi về, §2.1), loại giao dịch nhập lỗi, xuất xử lý hàng lỗi, xuất hao hụt / đổ bỏ (§2.4), tồn lỗi (§2.3),
  sổ chuyển hàng lỗi và trạng thái (§3.10, SX-KHO-26), hư hỏng và xuất hủy (SX-KHO-25), KCS khi nhận thành phẩm (§3.8). Tài liệu
  này **không viết lại** các mục đó; sự cố cấp mã sự cố, phương án và mã yêu cầu xử lý lại để Kho ghi.
- **Đơn hàng** ([`14-don-hang-gia-cong.md`](14-don-hang-gia-cong.md); mọi chỗ ghi *tệp 14 mục*, *câu*, *SX-DH* trong tài liệu này là theo
  [bản lưu 0.4](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md)) nhận yêu cầu xử lý lại và chạy thành **đơn xử lý lại**
  (SX-DH-31, §4.8); đơn bị vướng vật tư lỗi hoặc pháp lý thì chuyển sang sự cố thay vì hủy (§4.7); khối *Sự cố* trong bảy khối
  duyệt đơn (SX-DH-10).
- **Giá** ([`13-gia-von.md`](13-gia-von.md)) giữ cách tính chi phí sự cố, thiệt hại, giá vốn hàng xử lý lại, giá bán vật tư cho
  nơi gia công (§4.8, SX-GV-36).
- **NCC gia công** (SX-NCC, chưa viết) nhận chỉ số sự cố để đánh giá định kỳ và đánh giá ngưng hợp tác.

Nguồn là quy trình số 11 và số 12, sổ *Sự cố sản xuất* (bản mới), sổ *BC SỰ CỐ SX* (chỉ có trong bộ tệp cũ), sổ *4. Xuất nhập
tồn VTBB* (sheet LỊCH SỬ TỪ SỰ CỐ, YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG), các sheet xử lý lại của tệp điều phối thành phẩm, tệp *1. Đầu vào
giá vốn*, tệp *3. Duyệt đơn hàng QLDL*, sheet *3. SỰ CỐ* của sổ pháp lý. Dữ liệu trong các tệp là **mô phỏng**; tài liệu chỉ rút
cấu trúc, danh mục, công thức và quy định. Bản chép từng tệp ở [`ban-do-tep`](../nghien-cuu/ban-do-tep/README.md).

---

## 2. Mục đích và người dùng

### 2.1 Mục đích

1. Mỗi sự cố có **một mã, một hồ sơ** từ lúc tiếp nhận tới lúc đóng, thay cho việc báo qua nhóm Zalo rồi chép tay vào sổ.
2. Phân nhóm lỗi theo **một bộ danh mục** để biết lỗi thường nằm ở công đoạn nào, do ai, lặp lại ở mã nào.
3. Hàng lỗi có **số lượng và trạng thái rõ** ở từng kho (nghi ngờ, chờ phương án, chờ xử lý, đã xong), không treo mãi.
4. Chi phí xử lý và thiệt hại ghi đúng **bên chịu**, đi tiếp sang cấn trừ công nợ nơi gia công, thu tiền hoặc hạch toán.
5. Nơi gia công được **chấm điểm** bằng số liệu sự cố thật, cấp cho đánh giá định kỳ.
6. Bài học của sự cố quay lại **chặn đơn sau** (khối Sự cố khi duyệt đơn, cảnh báo khi lên đơn mã từng lỗi).

### 2.2 Người dùng

| Vai trò | Viết tắt | Làm gì ở phần Sự cố |
|---|---|---|
| Xử lý sự cố | XLSC | Tiếp nhận và chủ trì sự cố sau sản xuất: phân loại, gửi yêu cầu bộ phận, lập phương án, thu hồi hàng, gửi yêu cầu xử lý lại cho ĐP TP, thống kê chi phí, lập chứng từ, đóng sự cố. |
| Điều phối thành phẩm | ĐP TP | Chủ trì sự cố trong sản xuất; nhận yêu cầu xử lý lại và chạy đơn xử lý lại; trả kết quả cho sự cố. |
| Điều phối NL / BTP, Điều phối VTBB | ĐP NL/BTP, ĐP VTBB | Kiểm tồn, khả năng luân chuyển vật tư sang đơn khác, mua thay thế, lập phiếu đề nghị xuất, chuyển, nhập, hủy, BĐM điều chỉnh. |
| Quản lý dữ liệu | QLDL | BĐM mới khi đổi vật tư, xử lý dòng pháp lý và hóa đơn đầu vào, đầu ra cùng Kế toán, đối chiếu công nợ nơi gia công. |
| Giá vốn | GV | Giá vốn đơn vị để tính thiệt hại; giá vốn hàng sau xử lý. |
| Pháp lý sản xuất, Pháp lý chung | Pháp lý | Bổ sung giấy tờ, sửa nhãn sai, ghi sự cố pháp lý vào sổ pháp lý. |
| Lab | Lab | Lấy mẫu, giám định, xác định lỗi từ nguyên liệu, kỹ thuật phối hay bảo quản. |
| Kho (DEGO, Dr.Xanh) | Kho | Báo lỗi khi KCS, đếm và nhận hàng thu hồi, ghi hàng lỗi vào kho lỗi. |
| Kinh doanh | KD | Báo sự cố từ khách, chọn yêu cầu (đổi hàng mới trước, xử lý lại trả khách, lưu kho), xác nhận chi phí phần thương hiệu chịu. |
| Quản lý sản xuất | QLSX | Thống nhất phương án; duyệt chi phí và chứng từ thanh toán. |
| Nơi gia công | NCC GC | Báo sự cố tại xưởng, xử lý lại, tiêu hủy, đổ thu theo phương án; ký biên bản cấn trừ công nợ. |
| Phòng Tài chính kế toán | P TCKT | Hủy, điều chỉnh, xuất bổ sung hóa đơn; nhận bản gốc chứng từ; hạch toán, cấn trừ, thu tiền. |

---

## 3. Khái niệm

### 3.1 Sự cố, sự cố mẹ và sự cố con

Một **sự cố** là một việc lỗi cần xử lý, gắn một mã hàng (hoặc một mã NL, VTBB), một số lượng, một nơi phát sinh. Sổ ghi *trong
sự cố mẹ có sự cố con*: khi đang xử lý lại mà phát sinh lỗi mới thì mở **sự cố con** dưới sự cố cũ, có mã riêng. Báo cáo gồm hai
lớp: báo cáo sự cố mẹ và báo cáo sự cố con.

### 3.2 Giai đoạn, nơi phát sinh, nơi yêu cầu

| Thuộc tính | Giá trị trên sổ |
|---|---|
| Giai đoạn phát sinh | Trong sản xuất · Sau sản xuất |
| Nơi phát sinh | Tại nơi gia công · Kho Dr.Xanh · Tại khách hàng |
| Bộ phận / nơi yêu cầu | NCC GC, Kinh doanh, Kho, Khách hàng, Lab, ĐP TP, Pháp lý, QLDL, Kế toán (sổ sự cố bản mới chỉ có Kho, Nhà máy, Khách hàng, LAB, Kinh doanh, Sản xuất) |
| Mức ưu tiên | Gấp · Thường |
| Mức độ ảnh hưởng sản xuất | Cao — ngưng đơn hàng · Trung bình — duyệt tạm đơn · Thấp — không ảnh hưởng |

Sự cố tại khách có thêm khối thông tin khách: tên khách, số đã bán theo từng số lô, ngày giao, tồn thực tế tại khách, số đã xuất
hóa đơn, số có thể thu hồi hóa đơn. Sự cố tại kho Dr.Xanh có thêm tổng tồn tại kho.

### 3.3 Nhóm lỗi và loại lỗi

Ba nơi phân nhóm khác nhau:

| Nơi | Các nhóm |
|---|---|
| Quy trình số 11 (trong sản xuất) | Điều kiện pháp lý · NL / BTP · VTBB · Công thức phối chế · Điều kiện vận hành của nơi gia công |
| Quy trình số 12 (sau sản xuất) | Pháp lý · Hàm lượng, chất lượng · VTBB · Vận hành |
| Sổ báo cáo sự cố (danh mục) | Pháp lý · NL/BTP · VTBB · Thành phẩm · Vận hành ngoài SX · Lỗi khác |

Sổ báo cáo có thêm bảng **loại lỗi chi tiết**, mỗi loại thuộc một nhóm, một giai đoạn và có **bộ phận chịu mặc định**:

| Nhóm | Loại lỗi chi tiết | Giai đoạn | Bộ phận chịu mặc định |
|---|---|---|---|
| Pháp lý | Giấy tờ pháp lý hết hạn / thiếu; nội dung giấy tờ sai; nội dung trên nhãn sai | Trong sản xuất | Pháp lý |
| NL/BTP | BTP rớt hàm lượng; BTP lắng cặn, tách lớp | Trong sản xuất | NCC GC |
| NL/BTP | NL/BTP không đủ tồn; NL/BTP cận hoặc hết hạn | Trong sản xuất | ĐP NL-BTP |
| NL/BTP | Sử dụng sai NL/BTP | Trong sản xuất | NCC GC |
| VTBB | Sử dụng sai VTBB (sai thùng, sai nhãn); VTBB không đạt (xì chai, móp chai, vỡ thùng) | Trong sản xuất | NCC GC |
| VTBB | VTBB không đủ tồn | Trong sản xuất | ĐP VTBB |
| Thành phẩm | Đóng thiếu / dư; mờ date, sai vị trí date, sai date | Trong sản xuất | NCC GC |
| Thành phẩm | Thành phẩm cận / hết hạn | Sau sản xuất | ĐP thành phẩm |
| Vận hành ngoài SX | KCS tại kho (phát hiện muộn); giao hàng sai / thiếu / hư hỏng | Sau sản xuất | Kho |
| Lỗi khác | Không thống nhất chính sách, quy trình, chứng từ | Sau sản xuất | QLDL |
| Lỗi khác | Không có hóa đơn | Sau sản xuất | Kế toán |

Mỗi nhóm có một **hướng cải tiến gợi ý** (ví dụ nhóm Pháp lý: rà hạn giấy tờ và checklist nhãn trước khi lên đơn gia công). Lúc
tiếp nhận chỉ ghi **nhóm lỗi tạm**; sau khi các bộ phận trả kết quả mới chốt loại lỗi và nguyên nhân.

### 3.4 Bộ phận chịu trách nhiệm và đối tượng chịu chi phí

- **Bộ phận chịu trách nhiệm** (danh mục 11 giá trị): NCC GC, ĐP thành phẩm, ĐP VTBB, ĐP NL-BTP, QLDL, Pháp lý, Lab, Kinh doanh,
  Kho, Kế toán, Khách hàng. Mỗi giá trị thuộc một **nhóm đối tượng**: *NCC GC*, *Nội bộ sản xuất* (ba điều phối), *Bộ phận hỗ trợ*
  (QLDL, Pháp lý, Lab, Kinh doanh, Kho, Kế toán), *Khách hàng*. Chưa chốt thì ghi *Chưa xác định*.
- **Đối tượng chịu chi phí**: NCC GC · Nội bộ sản xuất · Bộ phận hỗ trợ · Khách hàng. Sổ sự cố bản mới dùng danh sách khác: ABA,
  IDA, Kho, Lab, NCC, SX (theo thương hiệu và bộ phận).
- **Hình thức thu chi phí**: Cấn trừ công nợ · Thu tiền · Hạch toán chi phí.

### 3.5 Hàng lỗi và trạng thái hàng lỗi

Hàng lỗi đi qua các trạng thái, mỗi lần đổi trạng thái hoặc đổi kho là một dòng ở sổ chuyển hàng lỗi (tệp 12 SX-KHO-26):

| Trạng thái | Loại | Định nghĩa trên sổ |
|---|---|---|
| Phát sinh | Khởi tạo | Dòng ghi nhận sự cố, kho xuất là kho ảo *(Phát sinh)* |
| Nghi ngờ lỗi | Đang tồn | Rà soát thấy nhóm sản phẩm đang bị nghi ngờ lỗi |
| Chờ phương án | Đang tồn | Đã xác định chính xác số lượng, lỗi; chờ phương án |
| Chờ chuyển thành hàng khác | Đang tồn | Đã có phương án đóng lại thành hàng khác mã |
| Chờ xử lý lại chính nó | Đang tồn | Đã có phương án xử lý lại mà không đổi mã, không đổi tên pháp lý |
| Chờ tiêu hủy | Đang tồn | Đã có phương án, chờ đủ thủ tục tiêu hủy |
| Chờ đổ thu BTP | Đang tồn | Đã có phương án, chờ đổ thu |
| Hoàn thành / Sử dụng được | Hoàn thành | Đưa vào sử dụng |
| Hoàn thành / Tiêu hủy | Hoàn thành | Đã tiêu hủy |
| Hoàn thành / Xuất chi phí | Hoàn thành | Đã đưa vào chi phí có chứng từ |
| Hoàn thành / Đã đổ thu BTP | Hoàn thành | Đã đổ thu tại nơi gia công (chỉ có ở sổ sự cố bản mới) |
| Hoàn thành / Khách hàng tự xử lý | Hoàn thành | Khách vẫn tự bán dù đã được báo (chỉ có ở sổ sự cố bản mới) |
| Hoàn thành / Trả trừ công nợ | Hoàn thành | Xong thủ tục cấn trừ công nợ (chỉ có ở sổ sự cố bản mới) |

Kho ảo dùng khi xử lý sự cố: *(Phát sinh)*, *(Tiêu hủy)*, *(Xuất chi phí)* (nhóm *Ngoài hệ thống*). Kho thật gồm kho lỗi Dr.Xanh,
kho lỗi tại từng nơi gia công, kho lỗi của khách, và kho sử dụng tương ứng.

### 3.6 Phương án xử lý

Danh mục: **Xử lý lại chính nó** (thay nhãn, đổi thùng, không đổi mã) · **Chuyển thành hàng khác** (đổi mã, BĐM mới) · **Đổ thu
BTP** · **Tiêu hủy** · **Xuất chi phí** · **Sử dụng được** (Lab kết luận đạt) · *Chưa có phương án*. Thêm hai cách kết thúc chỉ có
ở sổ bản mới: **khách tự xử lý**, **trả trừ công nợ**. Cột *Kết quả sự cố* của sổ bản mới lại chỉ có ba giá trị: *Xử lý lại*,
*Trừ công nợ*, *Đưa vào chi phí*.

Phương án *xử lý lại* và *chuyển thành hàng khác* sinh **yêu cầu xử lý lại** gửi ĐP TP, chạy thành đơn xử lý lại (tệp 14 SX-DH-31).

### 3.7 Yêu cầu bộ phận hỗ trợ

Trong lúc tìm nguyên nhân và phương án, người chủ trì gửi **yêu cầu** cho từng bộ phận (Kế toán, Lab, nơi gia công, Pháp lý...):
nội dung yêu cầu, ngày yêu cầu, hạn trả kết quả (giai đoạn 1), ngày dự kiến và ngày hoàn thành (giai đoạn 2), tệp / thông tin trả
về, mức độ ảnh hưởng sản xuất, kết quả. Một sự cố có nhiều yêu cầu.

### 3.8 Chi phí, tổn thất, thiệt hại

| Đại lượng | Cách tính trên sổ báo cáo |
|---|---|
| Giá trị hàng sự cố | số lượng báo × giá vốn đơn vị |
| Tổn thất hàng | (số tiêu hủy + số xuất chi phí) × giá vốn đơn vị |
| Giá trị tồn lỗi | tồn lỗi × giá vốn đơn vị (chưa tính vào thiệt hại) |
| Chi phí xử lý | tổng các khoản chi phí ghi cho sự cố |
| Tổng thiệt hại | tổn thất hàng + chi phí xử lý |

**Loại chi phí** (danh mục): vận chuyển từ khách về kho · vận chuyển kho — nơi gia công · kiểm mẫu, test Lab · nhân công xử lý
lại · VTBB, bao bì thay thế · phí tiêu hủy · phí lưu kho. Sổ sự cố bản mới dùng danh mục **khoản mục chi phí** lấy từ Misa (chi
phí sản xuất phát sinh khác, chi phí sản xuất theo từng công ty nội bộ...). Giá vốn đơn vị trên sổ là **một số cố định mỗi mã**;
tệp 13 §4.8 đề xuất lấy giá bình quân tại ngày sự cố.

Chi phí đi hai bước: **chi phí dự kiến** gửi Kinh doanh (sheet chi phí xử lý gửi KD, có phiếu in; đơn giá vật tư trên phiếu nhân
1,08 rồi nhân 1,2) và **chi phí thực tế** khi xong, có chứng từ và xác nhận của bên chịu. Sổ có ghi việc cần *báo cáo so sánh chi
phí thực tế với chi phí dự kiến*.

### 3.9 Tiến độ chung của sự cố

Sổ báo cáo tính từ sổ chuyển hàng lỗi:

| Tiến độ | Điều kiện |
|---|---|
| Chưa ghi nhận kho | chưa có dòng *Phát sinh* |
| Hoàn thành | tồn lỗi = 0 |
| Chưa có phương án | còn số ở *Nghi ngờ lỗi* hoặc *Chờ phương án* |
| Đang xử lý | còn lại |

Sổ sự cố bản mới có danh sách chọn tay khác: *Chưa có phương án*, *Đã có phương án*, *Hoàn thành*.

---

## 4. Quy tắc

### 4.1 Mã sự cố

Đang có bốn kiểu (điểm D-L1 ở [`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md)):

| Nơi | Kiểu mã | Ví dụ trên tài liệu |
|---|---|---|
| Quy tắc chứng từ ngày 07/12 ([`nghien-cuu/25`](../nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.2) | `SC.` + ddmmyy + số thứ tự, người khai XLSC | SC.25112605 |
| Sổ chuyển hàng lỗi của Kho (tệp 12 §2.5) | `ISC.` + ngày + số; yêu cầu xử lý lại `IYC.` + ngày + số | ISC.0201261, IYC.0801261 |
| Ghi chú trên sheet tổng hợp sự cố | mã sự cố + số đơn trong ngày + ngày tháng (cho mã yêu cầu xử lý lại) | — |
| Sự cố con | *đặt mã thể hiện* thuộc sự cố mẹ, chưa có quy tắc | — |

Mã đơn xử lý lại theo quy tắc ngày 07/12 là viết tắt thương hiệu + `YC` + ddmmyy + số thứ tự (tệp 14 §4.1). ERP **tự cấp mã** theo
một quy tắc đã chốt (câu hỏi 1); sự cố con mang mã sự cố mẹ cộng hậu tố số thứ tự (đề xuất).

### 4.2 Tiếp nhận

- Thông tin bắt buộc khi mở (cả hai quy trình bước 1.0): hình ảnh và video, mã hàng, số lượng, ngày sản xuất; chi tiết tình
  trạng (ghi cụ thể, không ghi chung chung *lỗi NL*), nơi phát hiện; số đã bán, thời gian giao, tồn tại khách, tồn tại các kho
  khác; yêu cầu khác (hàng xử lý lại trả khách, giao hàng mới trước xử lý sau, hàng xử lý lại lưu kho hoặc bán lẻ).
- Số lượng phải là **số lỗi thật theo đơn vị nhỏ nhất** (sổ ghi *nhập đúng số lượng lỗi*).
- Hàng mất ngày sản xuất hoặc trôi date thì ô ngày sản xuất ghi *không có*, nhưng vẫn phải tra được **mã đơn đặt hàng** từ mã
  hàng, số lô, ngày giao (sổ ghi *phải có nguồn để truy vấn, không có mã đơn thì theo dữ liệu thực tế*).
- Khi mở sự cố, hệ thống **hiện lịch sử lỗi** của cùng mã hàng (và cùng nơi gia công) để người tiếp nhận thấy ngay lỗi lặp.
- Lỗi phát hiện khi KCS nhận thành phẩm (tệp 12 §3.8) và hàng nhập lỗi ở kho tự **mở nháp sự cố**, người chủ trì xác nhận.

### 4.3 Ai chủ trì

Sự cố trong sản xuất do **ĐP TP** chủ trì; sự cố sau sản xuất do **XLSC** chủ trì. Quy trình số 12 ghi ở dòng đầu *đang gộp quy
trình xử lý sự cố*; bước 4.2, 4.3, 4.4 của quy trình số 11 có người phối hợp và người kiểm tra là ĐP TP, nhưng không có ô **người
duyệt phương án**. ERP: người chủ trì do giai đoạn quyết, đổi được tay; người duyệt phương án và chi phí là câu hỏi 2.

### 4.4 Phương án theo nhóm lỗi

| Nhóm | Trong sản xuất (QT11 bước 4) | Sau sản xuất (QT12 bước 4) |
|---|---|---|
| Pháp lý | Ngưng sản xuất liên quan; kiểm vật tư đã chuẩn bị có luân chuyển sang đơn khác được không; đủ giấy tờ thì chạy tiếp | Yêu cầu bổ sung giấy tờ, cảnh báo các bộ phận tạm ngưng sản xuất, mua bán; hết hạn dùng: thu hồi, thay nhãn, xử lý lại BTP qua đơn xử lý lại; nhãn sai: sửa thông tin, thu hồi, dán nhãn mới |
| NL / BTP, hàm lượng | Chậm, thiếu, lỗi: đơn chờ, đẩy nhanh thay thế đúng loại; dùng nhầm hoặc cần thay thế: hỏi Lab, nơi gia công, Pháp lý, chốt với KD, **điều chỉnh BĐM**, quản lý tồn | Lấy mẫu gửi Lab; đạt thì hướng dẫn lại khách cách dùng; không đạt thì kiểm đếm, thu hồi, xác định lỗi từ nguyên liệu, kỹ thuật phối hay bảo quản, lập đơn xử lý lại BTP |
| VTBB | Như NL / BTP, không cần Lab | Xác định ai cung ứng VTBB (nơi gia công hay DEGO), thống nhất xử lý lại hoặc thay mới, thu hồi, lập đơn xử lý lại |
| Công thức phối chế | Ngưng đến khi mẫu đạt, **hoặc hủy đơn** nếu không đạt sau số lần phối lại theo quy định; lưu nguyên nhân, lô liên quan | — |
| Vận hành nơi gia công | Máy móc, công suất: theo dõi, đôn đốc; không thống nhất giá, hóa đơn, giao hàng: ngưng đơn, kiểm tồn, lưu đánh giá nơi gia công; **chuyển nơi gia công khác**: kiểm pháp lý, năng lực, nhãn hiệu, giá trước | Giao thiếu, hỏng do vận chuyển: lập biên bản sự việc, điều phối bổ sung hàng nếu giao khách, nơi gia công xử lý lại hàng hỏng |

Sự cố trong sản xuất **tác động lên đơn đang chạy**: ngưng thì đơn sang *Tạm ngưng* (tệp 14 SX-DH-32), hủy thì đi luồng hủy (SX-DH-29),
chuyển nơi gia công thì đổi nơi gia công thực tế trên đơn và các khối duyệt liên quan duyệt lại (tệp 14 §4.3). Mức độ ảnh hưởng
*Cao — ngưng đơn hàng* và *Trung bình — duyệt tạm đơn* ghi vào khối Sự cố của đơn (SX-DH-10).

### 4.5 Hàng lỗi

- Hàng lỗi **không tính vào tồn có thể sản xuất**; về lại kho sử dụng phải có duyệt (tệp 12 SX-KHO-26).
- Tồn lỗi của một sự cố = số phát sinh − số đã hoàn thành (sử dụng được, tiêu hủy, xuất chi phí và ba cách kết thúc thêm). Tổng
  các trạng thái *chờ* phải bằng tồn lỗi; sổ báo cáo có cột kiểm bằng 0.
- Số kho thực nhận về khác số báo khi tiếp nhận thì hiện chênh lệch, người chủ trì ghi lý do.
- Mỗi phương án sinh đúng chứng từ kho (QT11, QT12 bước 5): đề nghị xuất kho sản xuất (xuất NL, BTP, VTBB để xử lý lại hoặc xuất
  thành phẩm lỗi đi xử lý), đề nghị nhập / chuyển kho (thành phẩm lỗi về kho lỗi), chuyển kho cùng thương hiệu, xuất bán nội bộ
  (khác thương hiệu), đề nghị xuất hóa đơn (khác công ty nội bộ), đề nghị hủy, BĐM điều chỉnh. ERP sinh nháp chứng từ từ phương
  án, Kho ghi theo luồng của tệp 12.
- Tiêu hủy bắt buộc có biên bản tiêu hủy (tệp 12 SX-KHO-25). Đổ thu BTP nhập lại kho theo giá bình quân của BTP gốc (tệp 13 §4.8);
  hồ sơ thủ tục đổ thu chưa có (sheet trao đổi chỉ có đề mục).
- Khi đã KCS đạt ở kho Dr.Xanh thì lỗi bảo quản về sau do kho chịu (tệp điều phối, sheet kết quả KCS).

### 4.6 Yêu cầu xử lý lại

- Sinh từ phương án *xử lý lại chính nó* hoặc *chuyển thành hàng khác*: nơi gia công chỉ định, mã yêu cầu, ngày yêu cầu, mã đơn
  gốc truy được, số thùng và số thành phẩm cần xử lý, hạn cam kết.
- ĐP TP chạy thành đơn xử lý lại (tệp 14 SX-DH-31, §4.8). Kết quả trả về sự cố: ngày hàng về, ngày xong, **số đạt** (sang
  *Hoàn thành / Sử dụng được*), **số tiêu hủy**.
- **Tỷ lệ thu hồi** = số đạt / (số đạt + số tiêu hủy); không tính phần xuất chi phí. Hạn: *Đúng hạn* / *Trễ hạn* khi đã xong,
  *Trong hạn* / *Quá hạn* khi chưa xong. Trạng thái yêu cầu: *Chờ hàng về* / *Đang xử lý* / *Hoàn thành*.
- Số thành phẩm cần xử lý: sổ báo cáo tính số thùng × quy cách; các sheet xử lý lại của tệp điều phối cộng thêm 2 (tệp 14 câu 12).
  ERP dùng số thùng × quy cách, mẫu Lab là ô riêng.
- Khóa nối: sổ báo cáo nối yêu cầu với sự cố bằng **mã sự cố**; tệp điều phối nối bằng **mã đơn đặt hàng**, mã sự cố chỉ ở cột
  *sự cố có liên quan*. ERP giữ cả hai khóa trên yêu cầu.

### 4.7 Chi phí và bên chịu

- Quy tắc chung đã viết ở tệp 13 §4.8: chi phí sự cố **không cộng vào giá vốn của đơn gốc**; chia theo đối tượng chịu; thiệt hại
  = số tiêu hủy × giá vốn đơn vị.
- Mỗi khoản chi phí: loại chi phí, số lượng, ĐVT, đơn giá, thành tiền, ghi chú. Tổng chi phí sự cố **phân bổ** cho một hoặc nhiều
  bên chịu (số tiền theo từng bên); mỗi phần có hình thức thu, chứng từ cần làm, hình thức xác nhận với bên chịu, tiến độ xác
  nhận, nguyên nhân không chấp nhận, phương án khi không chấp nhận, đường dẫn chứng từ gốc, ngày xác nhận, trạng thái (*Chờ thực
  hiện chứng từ* / *Đang thực hiện* / *Hoàn thành*).
- Chứng từ theo hình thức (QT11, QT12 bước 7): **giấy đề nghị thanh toán** (DEGO chi), **biên bản cấn trừ công nợ** (nơi gia công
  chịu), **biên bản thu hồi khoản tiền phát sinh** (thu từ bên khác); trình duyệt, gửi bản gốc P TCKT.
- Phần nơi gia công chịu đi sang **công nợ nơi gia công** như một khoản giảm trừ; *còn phải thu* = phần nơi gia công chịu − phần
  đã thu xong.
- Bên chịu là Kinh doanh thì báo cáo quy về **Kinh doanh theo thương hiệu**; bên chịu là nơi gia công thì quy về **tên nơi gia
  công**.

### 4.8 Hạn và theo dõi

- Yêu cầu bộ phận: số ngày trả = ngày trả − ngày gửi; số ngày trễ = max(0, ngày trả − hạn), chưa trả thì tính tới hôm nay. Kết
  luận *Đúng hạn* / *Trễ hạn* / *Quá hạn chưa trả* / *Chưa đến hạn*.
- Sự cố: số ngày xử lý = ngày giao dịch kho cuối − ngày ghi nhận (đã xong) hoặc hôm nay − ngày ghi nhận (chưa xong); tuổi tồn lỗi
  khi tồn lỗi > 0, chia nhóm 0–30, 31–60, 61–90, trên 90 ngày.
- **Lặp lại**: lần thứ hai trở đi của cùng **mã hàng + loại lỗi** (sổ báo cáo có chỗ dùng tên pháp lý + loại lỗi; câu hỏi 11).
- Không có hạn chuẩn cho từng bước trong hai quy trình; tệp kế hoạch ghi vướng mắc *chưa có hạn xử lý*. Ô hạn để người chủ trì
  nhập, ERP cảnh báo theo ô đó (câu hỏi 12).

### 4.9 Đóng sự cố

Đóng khi: tồn lỗi = 0, mọi yêu cầu bộ phận đã trả, mọi yêu cầu xử lý lại đã xong, mọi phần chi phí ở trạng thái *Hoàn thành*. Khi
đóng phải ghi **nguyên nhân**, **loại lỗi chốt**, **bộ phận chịu trách nhiệm** và **lưu ý cho đơn sau** (QT11, QT12 bước 8: lưu ý
các hạng mục NL, BTP, VTBB, pháp lý cho các bộ phận). Lưu ý này hiện ở khối Sự cố khi duyệt đơn mới cùng mã hoặc cùng nơi gia công
(tệp 14 SX-DH-10).

---

## 5. Quy trình hiện tại

Cả hai quy trình chạy trên sổ *Sự cố sản xuất* (Drive *Theo dõi sự cố*) cộng hai nhóm Zalo (nhóm xử lý sự cố hằng ngày theo từng
thương hiệu và nhóm *SX - xử lý sự cố, hàng lỗi, pháp lý*). Hai quy trình giống nhau ở khung tám bước, khác ở phạm vi và người chủ
trì.

### 5.1 Các bước

| Bước | Việc | Trong sản xuất (QT11) | Sau sản xuất (QT12) |
|---|---|---|---|
| 1.0 | Tiếp nhận qua nhóm Zalo, ghi vào Drive, kiểm lịch sử hàng lỗi liên quan | ĐP TP | XLSC |
| 2.0 | Phân loại tạm theo nhóm lỗi | 5 nhóm | 4 nhóm |
| 3.0 | Kiểm tra | Tồn NL/BTP/VTBB và khả năng luân chuyển; tiến độ đơn đang chờ, hạn cam kết với KD; hợp đồng với nơi gia công (ĐP NL/BTP, ĐP VTBB, QLDL) | Dòng pháp lý, hóa đơn đầu vào, đầu ra liên quan (Pháp lý cùng P TCKT) |
| 4.0 | Lập phương án: tính cấp thiết, mức ảnh hưởng, điều kiện (pháp lý, tồn, chi phí, thời gian); thống nhất với KD, QLSX, Lab, nơi gia công, Pháp lý | ĐP TP | XLSC; thêm kiểm tra lại, thu hồi, trả hàng |
| 5.1 | Thủ tục thuế: dòng pháp lý và hóa đơn; đề nghị xuất kho sản xuất, xuất hóa đơn, nhập / chuyển kho, hủy; BĐM điều chỉnh | QLDL, ĐP NL/BTP, ĐP VTBB, ĐP TP | Pháp lý, ĐP NL/BTP, ĐP VTBB, XLSC |
| 5.2 | Thủ tục nội bộ: đề nghị xuất kho sản xuất, chuyển kho (cùng thương hiệu), nhập kho, xuất bán nội bộ (khác thương hiệu), hủy; BĐM | như trên | như trên |
| 6.0 | Theo dõi tiến độ, báo các bộ phận | ĐP TP | XLSC |
| 7.0 | Thống kê chi phí, xác định bộ phận chịu, lập chứng từ thanh toán (đề nghị thanh toán; biên bản cấn trừ công nợ), trình duyệt, gửi bản gốc P TCKT | ĐP TP | XLSC |
| 8.0 | Cập nhật Drive, lưu ý cho đơn sau | ĐP TP | XLSC |

Biểu mẫu QT11: phiếu đề nghị mua bổ sung / mua khẩn cấp, đề nghị chuyển kho, đề nghị hủy, BĐM điều chỉnh, biên bản làm việc /
đánh giá nơi gia công, đề nghị thanh toán, biên bản cấn trừ công nợ. QT12 thêm biên bản thu hồi khoản tiền phát sinh.

### 5.2 Sổ đang dùng

- **Sổ Sự cố sản xuất (bản mới)**: tổng hợp sự cố (một dòng một sự cố, khối khách hàng, khối xử lý), tiến độ xử lý các bộ phận,
  yêu cầu ĐP xử lý lại, chi phí xử lý gửi KD và báo cáo, phiếu in, chi phí thực tế và báo cáo, chi tiết nhập xuất hàng lỗi, tổng
  nhập xuất tồn hàng lỗi theo mã sự cố, báo cáo sự cố (chỉ có đề mục), số ngày lưu kho lỗi (chỉ có danh sách việc cần thống kê),
  theo dõi đơn lùi date (trống).
- **Sổ BC SỰ CỐ SX** (chỉ có trong bộ tệp cũ): danh mục đủ (loại lỗi, bộ phận, trạng thái, kho, phương án, loại chi phí...), kỳ
  báo cáo tháng / quý / năm, sản lượng gia công theo nơi gia công và tháng, hơn 15 sheet báo cáo (tổng quan, nhóm lỗi, bộ phận,
  tồn kho lỗi, chi phí và trách nhiệm, bảng điểm nơi gia công, tần suất, theo tuần, kiểm tra dữ liệu).
- Bản sao một phần ở sổ QLDL (*Tổng hợp sự cố*, *Chi phí xử lý thực tế*, *Tiến độ xử lý các BP*, *Đơn hàng sự cố*), sổ VTBB
  (*Lịch sử từ sự cố* nhận từ XLSC, *Yêu cầu xử lý lại đơn hàng*), sổ pháp lý (*3. Sự cố*), tệp đánh giá ngưng hợp tác nơi gia
  công (*1.7 XLSC* lấy sự cố chưa xong và chi phí chưa thu).

### 5.3 Chỗ đau của cách làm hiện tại

- Báo qua Zalo, chép tay vào Drive; mỗi sổ một bộ danh mục (nhóm lỗi 4, 5, 6 nhóm; bộ phận chịu 6 hoặc 11 giá trị; trạng thái 10
  hoặc 12), cột *nhóm lỗi* của sổ bản mới chưa có danh sách chọn (ghi *BPSC thống kê lại các nhóm lỗi*).
- Hai sổ cùng tên sheet nhưng khóa khác nhau (mã sự cố / mã đơn), cột *mã yêu cầu xử lý lại* ở sổ này lại là *tổng thiệt hại* ở
  sổ kia; chữ *Tiêu huỷ* và *Tiêu hủy* viết hai kiểu làm phép cộng theo chữ lệch.
- Công thức báo cáo có lỗi: cột *số Dr.Xanh giao nơi gia công* chép nhầm công thức đếm thứ tự; báo cáo tồn lỗi ghi *lũy kế đến
  ngày báo cáo* nhưng không lọc ngày; báo cáo năm theo nơi gia công trỏ cột không tồn tại; nơi gia công không có dữ liệu ngày xử lý
  được điểm tốc độ tối đa; bảng xếp hạng nơi gia công cố định 5 dòng.
- Nhiều cột ghi *công thức* nhưng chưa có công thức (tên hàng, nơi gia công, nguyên nhân chạy từ tổng hợp sự cố).
- Không có chỗ ghi **người duyệt** phương án và chi phí; đền bù hoặc phạt nơi gia công vì sự cố không có cột riêng (chỉ ghi số
  tiền ở nhật ký phê duyệt của QLDL).

---

## 6. Danh sách tính năng

Cột *ERP đã có*: **Có** = dùng được ngay; **Một phần** = có nền nhưng thiếu trường hoặc thiếu luồng; **Chưa** = chưa có gì. ERP
chưa có chứng từ sự cố sản xuất. Phần *Một phần* là khuôn dùng lại được: phiếu hỗ trợ (mã, mức ưu tiên, người xử lý, luồng trao
đổi), giao việc của phân hệ Công việc, đính kèm tệp, luồng duyệt và lịch sử phê duyệt, chuông thông báo, đổi trả ở đơn mua hàng.

### 6.1 Nhóm A — Tiếp nhận và phân loại

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-01 | Phiếu sự cố | Mở sự cố: nơi yêu cầu, nơi phát sinh, giai đoạn, thương hiệu, mã hàng (tên, tên pháp lý, quy cách tự lấy), số lượng lỗi, NSX, số lô, HSD, chi tiết lỗi, ảnh / video, yêu cầu xử lý, mức ưu tiên, nhóm tiếp nhận; người chủ trì theo giai đoạn (mục 4.2, 4.3). | Tổng hợp sự cố | **Một phần** — khuôn phiếu hỗ trợ và đính kèm tệp. | Cao |
| SX-SC-02 | Mã sự cố tự cấp, sự cố mẹ / con | Một quy tắc mã; sự cố con mở dưới sự cố mẹ, báo cáo hai lớp (mục 3.1, 4.1). | Tổng hợp sự cố (mã đơn sự cố, mã sự cố con) | **Chưa** | Cao |
| SX-SC-03 | Khối khách hàng và kho Dr.Xanh | Sự cố tại khách: tên khách, số đã bán theo lô, ngày giao, tồn tại khách, số đã xuất hóa đơn, số có thể thu hồi hóa đơn; tại Dr.Xanh: tổng tồn. | Tổng hợp sự cố (V–AC) | **Chưa** | Trung bình |
| SX-SC-04 | Truy đơn gốc và lô | Từ mã hàng, số lô, NSX, ngày giao tìm đơn đặt hàng, lần có hàng, nơi gia công thực tế; trôi date thì ghi *không có* và chọn tay. | YÊU CẦU ĐP XLY LẠI (*mã đơn truy vấn được*) | **Chưa** | Cao |
| SX-SC-05 | Phân loại nhóm lỗi, loại lỗi | Một danh mục: nhóm, loại lỗi chi tiết, giai đoạn, bộ phận chịu mặc định, hướng cải tiến; nhóm tạm lúc mở, loại lỗi chốt lúc đóng (mục 3.3). | Danh mục (BC SỰ CỐ SX); QT11, QT12 bước 2 | **Chưa** | Cao |
| SX-SC-06 | Lịch sử lỗi và cảnh báo lặp lại | Khi mở hiện sự cố cũ cùng mã, cùng nơi gia công; đánh dấu *lặp lại* theo mã hàng + loại lỗi. | Tổng hợp sự cố (lần xuất hiện); QT bước 1.0 | **Chưa** | Trung bình |
| SX-SC-07 | Mức ảnh hưởng và gắn đơn đang chạy | Ba mức ảnh hưởng; gắn đơn đang chạy; *Cao* đưa đơn sang tạm ngưng (SX-DH-32), ghi vào khối Sự cố của đơn (SX-DH-10) (mục 4.4). | Danh mục (mức độ ảnh hưởng); Đơn hàng sự cố (tệp QLDL) | **Chưa** | Cao |
| SX-SC-08 | Mở nháp sự cố từ Kho và KCS | Hàng nhập lỗi, KCS không đạt, chênh lệch nhận thành phẩm tự sinh nháp sự cố cho người chủ trì xác nhận. | Kết quả KCS kho Dr.Xanh; tệp 12 §3.8 | **Chưa** | Trung bình |

### 6.2 Nhóm B — Kiểm tra và phương án

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-09 | Yêu cầu bộ phận hỗ trợ | Gửi yêu cầu cho từng bộ phận: nội dung, hạn trả (giai đoạn 1), ngày dự kiến, ngày xong (giai đoạn 2), tệp trả về, kết quả; đúng / trễ hạn (mục 3.7, 4.8). | TIẾN ĐỘ XLY CÁC BP | **Một phần** — giao việc có hạn của phân hệ Công việc. | Cao |
| SX-SC-10 | Giám định Lab | Lấy mẫu, gửi Lab, kết quả đạt / không đạt, xác định lỗi từ nguyên liệu, kỹ thuật phối hay bảo quản; đạt thì phương án *sử dụng được*. | QT12 bước 4.2 | **Chưa** | Trung bình |
| SX-SC-11 | Kiểm hóa đơn và dòng pháp lý | Ghi hóa đơn đầu vào, đầu ra dính sự cố và việc cần làm (hủy, điều chỉnh, xuất bổ sung) cùng P TCKT. | QT11 bước 5.1.1; QT12 bước 3.0 | **Chưa** | Trung bình |
| SX-SC-12 | Phương án xử lý và duyệt | Chọn phương án theo danh mục (mục 3.6) cho từng phần số lượng; ghi điều kiện, người thống nhất; trình duyệt (câu hỏi 2). | Tổng hợp sự cố (quá trình xử lý, kết quả); QT bước 4.0 | **Một phần** — luồng duyệt dùng chung. | Cao |
| SX-SC-13 | Tác động lên đơn đang chạy | Từ phương án: tạm ngưng đơn, hủy đơn, đổi nơi gia công, đổi vật tư và yêu cầu BĐM điều chỉnh; mở đúng luồng ở phần Đơn hàng và Sản phẩm (mục 4.4). | QT11 bước 4.1–4.5 | **Chưa** | Cao |
| SX-SC-14 | Thu hồi hàng và biên bản sự việc | Kiểm đếm, thu hồi từ khách hoặc kho; biên bản sự việc khi giao thiếu, hỏng; ghi yêu cầu giao bù hàng cho khách trước (đi Kinh doanh, Kho). | QT12 bước 4.2, 4.4 | **Chưa** | Trung bình |
| SX-SC-15 | Nguyên nhân và bộ phận chịu trách nhiệm | Chốt nguyên nhân, loại lỗi, bộ phận chịu (11 giá trị, bốn nhóm đối tượng), kèm căn cứ (mục 3.4). | Tổng hợp sự cố (nguyên nhân, BP chịu trách nhiệm) | **Chưa** | Cao |

### 6.3 Nhóm C — Hàng lỗi và xử lý lại

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-16 | Ghi hàng lỗi theo sự cố | Mỗi lần chuyển kho hoặc đổi trạng thái hàng lỗi mang mã sự cố, mã yêu cầu xử lý lại; phần ghi sổ là SX-KHO-26 (mục 3.5, 4.5). | Chi tiết nhập xuất (NCC GC); LỊCH SỬ TỪ SỰ CỐ | **Chưa** | Cao |
| SX-SC-17 | Tồn hàng lỗi theo sự cố | Theo mã sự cố: phát sinh, từng loại hoàn thành, từng trạng thái chờ, tồn lỗi; kiểm tổng chờ = tồn lỗi; chênh số kho nhận với số báo. | Tổng XNT (NCC GC) | **Chưa** | Cao |
| SX-SC-18 | Yêu cầu xử lý lại | Sinh từ phương án; gửi ĐP TP thành đơn xử lý lại (SX-DH-31); nhận về số đạt, số tiêu hủy, ngày xong; tỷ lệ thu hồi, đúng / trễ hạn (mục 4.6). | YÊU CẦU ĐP XLY LẠI; Yêu cầu ĐP XLY lại (BC SỰ CỐ SX) | **Chưa** | Cao |
| SX-SC-19 | Chứng từ kho sinh từ phương án | Nháp đề nghị xuất kho sản xuất, nhập / chuyển kho, xuất bán nội bộ, đề nghị xuất hóa đơn, đề nghị hủy; Kho duyệt và ghi theo tệp 12 (mục 4.5). | QT11, QT12 bước 5.1, 5.2 | **Chưa** | Trung bình |
| SX-SC-20 | Tiêu hủy và đổ thu BTP | Thủ tục tiêu hủy (biên bản, đơn vị tiêu hủy) và đổ thu BTP gắn sự cố; ghi sổ ở SX-KHO-25 và nhập đổ thu (mục 4.5). | Tổng hợp sự cố; sheet trao đổi hồ sơ đổ thu | **Chưa** | Trung bình |
| SX-SC-21 | Kết thúc đặc biệt | *Khách hàng tự xử lý* (khách vẫn bán dù đã được báo) và *trả trừ công nợ*: ghi căn cứ, đưa tồn lỗi về 0. | DATA (trạng thái sự cố) | **Chưa** | Thấp |

### 6.4 Nhóm D — Chi phí và trách nhiệm

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-22 | Chi phí dự kiến gửi Kinh doanh | Các khoản dự kiến (loại, số lượng, đơn giá, thành tiền), bên chịu dự kiến; phiếu in gửi KD; KD xác nhận (câu hỏi 6). | Chi phí xử lý gửi KD; phiếu in | **Chưa** | Trung bình |
| SX-SC-23 | Chi phí thực tế và phân bổ bên chịu | Các khoản thực tế; tổng; phân bổ cho một hoặc nhiều bên chịu theo số tiền; hình thức thu; chứng từ cần làm; xác nhận của bên chịu, nguyên nhân không chấp nhận; trạng thái (mục 4.7). | Chi phí xử lý thực tế; BC chi phí xử lý thực tế; Chi phí xử lý (BC SỰ CỐ SX) | **Chưa** | Cao |
| SX-SC-24 | Tổn thất và thiệt hại | Giá trị hàng sự cố, tổn thất hàng, giá trị tồn lỗi, tổng thiệt hại theo mục 3.8; giá vốn đơn vị lấy từ phần Giá (SX-GV-36). | Tổng hợp sự cố (BC SỰ CỐ SX); Mã hàng | **Chưa** | Cao |
| SX-SC-25 | Chứng từ thanh toán và cấn trừ | Đề nghị thanh toán, biên bản cấn trừ công nợ nơi gia công, biên bản thu hồi khoản tiền phát sinh; trình duyệt; phần nơi gia công chịu sang công nợ; còn phải thu. | QT11, QT12 bước 7; BC NCC GC (đã thu hồi, còn phải thu) | **Một phần** — đề nghị thanh toán và công nợ nhà cung cấp của Thu mua. | Cao |
| SX-SC-26 | So sánh chi phí dự kiến và thực tế | Theo sự cố và theo kỳ; chênh lệch, lý do. | Nháp (báo cáo so sánh) | **Chưa** | Thấp |

### 6.5 Nhóm E — Theo dõi và đóng

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-27 | Tiến độ chung và bảng theo dõi | Tiến độ tự tính (mục 3.9), số ngày xử lý, tuổi tồn lỗi, việc đang chờ ai; lọc theo nơi gia công, thương hiệu, nhóm lỗi, người chủ trì, giai đoạn. | Tổng hợp sự cố (tiến độ chung); BC Chi tiết SC | **Một phần** — danh sách phiếu hỗ trợ có lọc trạng thái. | Cao |
| SX-SC-28 | Cảnh báo hạn | Yêu cầu bộ phận quá hạn, yêu cầu xử lý lại quá hạn, tồn lỗi lâu theo nhóm tuổi, chi phí chưa xác nhận; báo người phụ trách. | Tiến độ XLY các BP; BC Tồn kho chi tiết | **Một phần** — chuông thông báo dùng chung. | Trung bình |
| SX-SC-29 | Đóng sự cố và bài học | Kiểm điều kiện đóng (mục 4.9); bắt ghi nguyên nhân, loại lỗi chốt, bộ phận chịu, lưu ý cho đơn sau; lưu ý hiện ở khối Sự cố khi duyệt đơn mới. | QT11, QT12 bước 8 | **Chưa** | Cao |
| SX-SC-30 | Sự cố pháp lý sang sổ pháp lý | Sự cố nhóm Pháp lý hiện ở danh sách việc của Pháp lý: chi tiết, hiện trạng, mức ảnh hưởng, phương án, ngày kết thúc. | 3. SỰ CỐ (sổ pháp lý) | **Chưa** | Thấp — đi cùng phần Pháp lý |

### 6.6 Nhóm F — Báo cáo và chỉ số

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-SC-31 | Báo cáo tổng quan theo kỳ | Kỳ tháng / quý / năm; số sự cố, số lượng lỗi, sản lượng gia công, tỷ lệ lỗi, % hoàn thành, tồn lỗi, thiệt hại, ngày xử lý trung bình; xu hướng các kỳ; theo tuần. | BC Tổng quan; BC Theo tuần; Danh mục (kỳ) | **Chưa** | Trung bình |
| SX-SC-32 | Báo cáo nhóm lỗi, loại lỗi, tần suất | Theo nhóm và loại: số sự cố, số lượng, thiệt hại, tỷ trọng, số lặp lại; Pareto (ngưỡng 80 % và 95 %); top mã lỗi nhiều nhất. | BC Nhóm lỗi; BC Tần suất lỗi | **Chưa** | Trung bình |
| SX-SC-33 | Bảng điểm nơi gia công | Theo kỳ: số đơn, sản lượng, sự cố do nơi gia công, tỷ lệ lỗi, sự cố / 100 đơn, % lặp lại, ngày xử lý trung bình, thiệt hại, chi phí chịu, đã thu hồi, còn phải thu; điểm bốn tiêu chí có tham số và trọng số; xếp hạng, xếp loại A / B / C / D; tỷ lệ thu hồi sau xử lý lại; % xử lý lại đúng hạn. | BC NCC GC; BC Năm NCC | **Chưa** | Trung bình — cấp cho phần NCC GC |
| SX-SC-34 | Báo cáo bộ phận và trách nhiệm chi phí | Sự cố, thiệt hại, chi phí theo bộ phận chịu và nhóm đối tượng; ma trận bộ phận × nhóm lỗi; bộ phận hỗ trợ đúng / trễ hạn trả kết quả. | BC Bộ phận; BC Chi phí - Trách nhiệm; BC SC x Bộ phận | **Chưa** | Trung bình |
| SX-SC-35 | Báo cáo tồn kho lỗi | Tồn lỗi theo kho × trạng thái, giá trị; tuổi tồn theo nơi gia công; top tồn lâu; phí lưu kho hàng lỗi tại nơi gia công. | BC Tồn kho lỗi; BC Tồn kho chi tiết; Số ngày lưu kho lỗi NCC GC | **Chưa** | Trung bình |
| SX-SC-36 | Sản lượng gia công làm mẫu số | Sản lượng thành phẩm và số đơn theo nơi gia công × tháng lấy từ phần Đơn hàng (lần có hàng), không nhập tay. | Sản lượng GC | **Chưa** | Trung bình |

Tổng cộng **36 tính năng**: 8 (A) + 7 (B) + 6 (C) + 5 (D) + 4 (E) + 6 (F). Theo mức ưu tiên: **17 Cao**, **16 Trung bình**, **3
Thấp**. ERP đã có: 0 có trọn, 6 có một phần, 30 chưa.

---

## 7. Chi tiết các tính năng chính

Quy ước như tệp 11: *Đầu vào* là thứ người dùng nhập hoặc hệ thống lấy từ chỗ khác; *Đầu ra* là thứ tính năng tạo ra.

**SX-SC-01 Phiếu sự cố**
- Đầu vào: nơi yêu cầu, nơi phát sinh, giai đoạn, thương hiệu, mã hàng hoặc mã vật tư, số lượng lỗi theo đơn vị nhỏ nhất, NSX,
  số lô, HSD, chi tiết lỗi, ảnh, video, yêu cầu xử lý, mức ưu tiên; khối khách hàng hoặc Dr.Xanh nếu có (SX-SC-03).
- Đầu ra: sự cố mã mới, tiến độ *Chưa ghi nhận kho*; người chủ trì theo giai đoạn; thông báo người chủ trì và nhóm tiếp nhận.
- Quy tắc: ảnh hoặc video bắt buộc; chi tiết lỗi không được để chữ chung chung; hiện lịch sử lỗi cùng mã (SX-SC-06).
- Liên kết: SX-SC-02, 04, 05, 07; tệp 11 hồ sơ hàng hóa.

**SX-SC-05 Phân loại nhóm lỗi, loại lỗi**
- Đầu vào: nhóm lỗi tạm lúc mở; loại lỗi chốt sau khi có kết quả bộ phận.
- Đầu ra: nhóm, loại, giai đoạn, bộ phận chịu mặc định (gợi ý cho SX-SC-15), hướng cải tiến.
- Quy tắc: một danh mục duy nhất, quản trị sửa được; đổi danh mục không làm đổi sự cố cũ.
- Bẫy trên sổ: ba bộ nhóm lỗi khác nhau; sổ bản mới chưa có danh sách chọn cho cột nhóm lỗi.
- Liên kết: SX-SC-32, 33.

**SX-SC-09 Yêu cầu bộ phận hỗ trợ**
- Đầu vào: sự cố, bộ phận, nội dung yêu cầu, ngày yêu cầu, hạn trả.
- Đầu ra: việc giao cho bộ phận, kết quả và tệp trả về, mức ảnh hưởng sản xuất, số ngày trả, số ngày trễ, kết luận hạn.
- Quy tắc: một sự cố nhiều yêu cầu; sự cố không đóng khi còn yêu cầu chưa trả; dùng khuôn giao việc sẵn có nếu được.
- Liên kết: SX-SC-28, 34.

**SX-SC-12 Phương án xử lý và duyệt**
- Đầu vào: kết quả bộ phận, Lab; số lượng cần xử lý; phương án cho từng phần (ví dụ 90 chai xử lý lại, 10 chai tiêu hủy); điều
  kiện (pháp lý, tồn, chi phí, thời gian); chi phí dự kiến (SX-SC-22).
- Đầu ra: phương án đã duyệt; trạng thái hàng lỗi chuyển từ *Chờ phương án* sang trạng thái chờ tương ứng; yêu cầu xử lý lại
  (SX-SC-18), nháp chứng từ kho (SX-SC-19), tác động lên đơn (SX-SC-13).
- Quy tắc: tổng số các phần phương án = tồn lỗi đang chờ phương án; đổi phương án sau khi duyệt phải duyệt lại.
- Liên kết: SX-KHO-26; SX-DH-29, 31, 32.

**SX-SC-18 Yêu cầu xử lý lại**
- Đầu vào: phương án xử lý lại hoặc chuyển thành hàng khác; nơi gia công chỉ định; số thùng, số thành phẩm; hạn cam kết; mã sau
  xử lý nếu đổi mã.
- Đầu ra: yêu cầu mang mã riêng gửi ĐP TP; đơn xử lý lại (SX-DH-31); khi xong: số đạt, số tiêu hủy, tỷ lệ thu hồi, kết luận hạn;
  hàng lỗi chuyển *Hoàn thành / Sử dụng được* hoặc *Hoàn thành / Tiêu hủy* ở Kho.
- Quy tắc: theo mục 4.6; không cộng hằng số vào số thành phẩm.
- Bẫy trên sổ: hai sổ nối bằng hai khóa khác nhau; cột mã yêu cầu ở sổ này là cột thiệt hại ở sổ kia.
- Liên kết: SX-DH-31; SX-KHO-26; SX-GV-36 (giá vốn hàng sau xử lý).

**SX-SC-23 Chi phí thực tế và phân bổ bên chịu**
- Đầu vào: các khoản chi phí (loại, số lượng, ĐVT, đơn giá, thành tiền, ghi chú); bên chịu và số tiền từng bên; hình thức thu;
  chứng từ; xác nhận của bên chịu.
- Đầu ra: tổng chi phí xử lý; phần của từng bên; trạng thái từng phần; dòng giảm trừ công nợ nơi gia công khi cấn trừ.
- Quy tắc: tổng phân bổ = tổng chi phí; bên chịu không chấp nhận thì ghi nguyên nhân và phương án, phần đó chưa *Hoàn thành*; không
  cộng vào giá vốn đơn gốc (tệp 13 §4.8).
- Bẫy trên sổ: ba sheet chi phí lặp cột, nhiều cột *chạy tự động* chưa có công thức; danh sách bên chịu hai bộ.
- Liên kết: SX-SC-24, 25; Công nợ (SX-CN).

**SX-SC-33 Bảng điểm nơi gia công**
- Đầu vào: sự cố có bộ phận chịu là nơi gia công trong kỳ; sản lượng gia công (SX-SC-36); chi phí nơi gia công chịu và đã thu;
  yêu cầu xử lý lại.
- Đầu ra: bảng điểm và xếp loại từng nơi gia công.
- Quy tắc (theo sổ, cần phòng xác nhận, câu hỏi 9): điểm tỷ lệ lỗi = 100 × (1 − tỷ lệ lỗi / ngưỡng), ngưỡng 2 %; điểm lặp lại = 100
  × (1 − % lặp lại); điểm tốc độ = 100 × (2 − ngày xử lý trung bình / mục tiêu), mục tiêu 30 ngày, kẹp trong 0–100; điểm thu hồi chi
  phí = 100 × đã thu / phải thu (không có khoản phải thu thì 100); tổng = 40 % + 20 % + 20 % + 20 %; xếp loại A từ 85, B từ 70, C
  từ 55, còn lại D. ERP: nơi gia công **không có sự cố đã xong** thì điểm tốc độ để trống chứ không cho 100.
- Liên kết: phần NCC gia công (đánh giá định kỳ, đánh giá ngưng hợp tác).

---

## 8. Dữ liệu chính

Tên bảng là **đề xuất** để dễ hình dung. Trạng thái dùng số nguyên nhỏ kèm bảng mã.

| Thực thể | Trường chính | Ghi chú |
|---|---|---|
| Sự cố | mã, sự cố mẹ, ngày ghi nhận, giai đoạn, nơi phát sinh, nơi yêu cầu, mức ưu tiên, nhóm tiếp nhận, người chủ trì, thương hiệu, mã hàng hoặc mã vật tư, số lượng lỗi, NSX, số lô, HSD, chi tiết lỗi, yêu cầu xử lý, nhóm lỗi tạm, loại lỗi chốt, nguyên nhân, bộ phận chịu trách nhiệm, mức ảnh hưởng, đơn đặt hàng gốc, nơi gia công, tiến độ, ngày đóng, lưu ý cho đơn sau | Một dòng một sự cố |
| Thông tin khách của sự cố | sự cố, khách, số đã bán theo lô, ngày giao, tồn tại khách, số đã xuất hóa đơn, số có thể thu hồi hóa đơn | Chỉ khi nơi phát sinh là khách |
| Danh mục loại lỗi | nhóm, loại, thứ tự công đoạn, giai đoạn, bộ phận chịu mặc định, hướng cải tiến | Quản trị sửa |
| Danh mục bộ phận chịu | tên, nhóm đối tượng | Dùng chung cho trách nhiệm và chi phí |
| Yêu cầu bộ phận | sự cố, bộ phận, nội dung, ngày yêu cầu, hạn, ngày dự kiến, ngày trả, tệp, kết quả, mức ảnh hưởng | |
| Phương án | sự cố, loại phương án, số lượng, điều kiện, người thống nhất, người duyệt, ngày duyệt, trạng thái | Nhiều dòng mỗi sự cố |
| Yêu cầu xử lý lại | mã, sự cố, đơn gốc, nơi gia công chỉ định, mã cần xử lý, mã sau xử lý, số thùng, số thành phẩm, ngày yêu cầu, hạn cam kết, đơn xử lý lại, ngày hàng về, ngày xong, số đạt, số tiêu hủy | Dùng chung với tệp 14 |
| Khoản chi phí | sự cố, giai đoạn (dự kiến / thực tế), loại chi phí, số lượng, ĐVT, đơn giá, thành tiền, ghi chú | |
| Phần chi phí theo bên chịu | sự cố, bên chịu, đơn vị chịu cụ thể (nơi gia công, thương hiệu), số tiền, hình thức thu, chứng từ, xác nhận, nguyên nhân không chấp nhận, đường dẫn chứng từ, ngày xác nhận, trạng thái | Sinh dòng công nợ khi cấn trừ |
| Sản lượng gia công theo kỳ | nơi gia công, năm, tháng, số đơn, sản lượng thành phẩm | Tính từ phần Đơn hàng |
| Tham số chấm điểm | ngưỡng tỷ lệ lỗi, mục tiêu ngày xử lý, bốn trọng số, ngưỡng xếp loại, hiệu lực từ ngày | Quản trị sửa |

Sổ chuyển hàng lỗi và tồn lỗi thuộc phần Kho (tệp 12 SX-KHO-26), có thêm trường mã sự cố và mã yêu cầu xử lý lại.

**Đã có trên ERP, xem dùng lại:** phiếu hỗ trợ (mã, mức ưu tiên, người xử lý, luồng trao đổi, đóng phiếu), giao việc có hạn của
phân hệ Công việc, đính kèm tệp, luồng duyệt, lịch sử phê duyệt, nhật ký thao tác, chuông thông báo, đề nghị thanh toán và công nợ
nhà cung cấp. Sự cố là **chứng từ mới** của phân hệ Sản xuất, không đặt vào bảng phiếu hỗ trợ: khác chủ thể, có số lượng hàng,
kho, chi phí, bên chịu.

---

## 9. Liên kết với phần khác

| Phần | Sự cố cấp gì | Sự cố nhận gì |
|---|---|---|
| **Sản phẩm (SX-SP)** | Yêu cầu BĐM điều chỉnh khi đổi vật tư; lịch sử lỗi theo mã; mã sau xử lý khi chuyển thành hàng khác | Hồ sơ hàng hóa, quy cách, BĐM, tên pháp lý |
| **Kho (SX-KHO)** | Mã sự cố, phương án, mã yêu cầu xử lý lại, nháp chứng từ kho | Hàng nhập lỗi, KCS không đạt, sổ chuyển hàng lỗi, tồn lỗi theo kho và trạng thái |
| **Đơn hàng (SX-DH)** | Yêu cầu xử lý lại, lệnh tạm ngưng / hủy / đổi nơi gia công, sự cố liên quan và lưu ý cho khối Sự cố | Đơn gốc, lần có hàng (truy lô), đơn xử lý lại và kết quả, mẫu Lab không đạt, hàng dư không nhận, đơn không hủy được, sản lượng gia công |
| **Giá (SX-GV)** | Số tiêu hủy, số xuất chi phí, số sau xử lý, chi phí xử lý | Giá vốn đơn vị tại ngày sự cố, giá vốn hàng sau xử lý, giá bán vật tư cho nơi gia công |
| **NCC gia công (SX-NCC)** | Bảng điểm, sự cố chưa xong, chi phí chưa thu (cho đánh giá ngưng hợp tác) | Hợp đồng, điều khoản phạt và hao hụt, lịch làm việc |
| **Pháp lý (SX-PL)** | Sự cố nhóm Pháp lý | Hạn giấy tờ, kết quả bổ sung |
| **Công nợ (SX-CN)** | Phần nơi gia công chịu (cấn trừ), khoản thu từ bên khác | Trạng thái cấn trừ, đã thu |
| **Kinh doanh** | Chi phí dự kiến cần xác nhận, phần thương hiệu chịu, yêu cầu giao bù cho khách | Sự cố từ khách, lựa chọn của khách |
| **Kế toán (Misa)** | Chứng từ gốc, việc hủy / điều chỉnh / xuất bổ sung hóa đơn | Khoản mục chi phí, xác nhận đã hạch toán |

---

## 10. Câu hỏi cần phòng Sản xuất chốt

Các câu dưới đây **chưa có** trong bộ câu hỏi vòng 2, vòng 3 và mục câu hỏi của tệp 14 (đã đối chiếu `cau-hoi/02`, `cau-hoi/04`,
`cau-hoi/05`, tệp 14 mục 10). Câu đã có thì chỉ trỏ ở cuối mục.

1. **Mã sự cố:** chọn một trong bốn kiểu ở mục 4.1 (`SC.` + ngày theo quy tắc 07/12, `ISC.` trên sổ kho, kiểu ghép trên sheet tổng
   hợp, mã sự cố con). Sự cố con đặt mã thế nào; mã yêu cầu xử lý lại theo `IYC.` hay theo mã đơn xử lý lại `YC`.
2. **Người duyệt:** ai duyệt phương án xử lý, ai duyệt chi phí và chứng từ thanh toán, có mức tiền nào phải trình cấp cao hơn
   không. (Vòng 2 câu 3.7 chỉ hỏi ai quyết ngưng hay chạy tiếp đơn.)
3. **Một bộ nhóm lỗi:** quy trình số 11 có 5 nhóm, số 12 có 4 nhóm, sổ báo cáo có 6 nhóm và 18 loại lỗi chi tiết. Dùng bộ của sổ
   báo cáo được không; *Công thức phối chế* và *Hàm lượng, chất lượng* xếp vào nhóm nào.
4. **Trạng thái hàng lỗi:** sổ báo cáo có 10 trạng thái, sổ sự cố bản mới có thêm *Đã đổ thu BTP*, *Khách hàng tự xử lý*, *Trả trừ
   công nợ*. Ba trạng thái thêm có còn dùng không.
5. **Kết quả sự cố và phương án:** cột *kết quả sự cố* có ba giá trị (*Xử lý lại*, *Trừ công nợ*, *Đưa vào chi phí*), danh mục
   phương án có bảy giá trị. Hai cột khác nhau thế nào, có cần giữ cả hai không.
6. **Chi phí dự kiến gửi Kinh doanh:** dùng để làm gì, Kinh doanh có phải đồng ý trước khi xử lý không, nếu Kinh doanh không đồng
   ý thì làm gì. (Hệ số 1,08 và 1,2 đã hỏi ở vòng 3 câu 2.8.)
7. **Danh sách bên chịu chi phí:** sổ báo cáo dùng bốn nhóm (nơi gia công, nội bộ sản xuất, bộ phận hỗ trợ, khách hàng), sổ bản mới
   dùng sáu giá trị (ABA, IDA, Kho, Lab, NCC, SX). Một sự cố chia cho nhiều bên thì chia theo số tiền hay theo tỷ lệ.
8. **Bên chịu không chấp nhận:** sổ có cột *nguyên nhân không chấp nhận* và *phương án xử lý*. Khi nơi gia công hoặc Kinh doanh
   không nhận chi phí thì ai quyết, có hạn không.
9. **Bảng điểm nơi gia công:** ngưỡng tỷ lệ lỗi 2 %, mục tiêu 30 ngày, trọng số 40 / 20 / 20 / 20, ngưỡng xếp loại 85 / 70 / 55 đã
   dùng thật chưa, ai chốt; bảng điểm này có thay phần sự cố trong đánh giá định kỳ nơi gia công không.
10. **Sản lượng gia công làm mẫu số tỷ lệ lỗi:** tính theo chai / gói hay theo thùng; lấy số Kinh doanh đặt, số nơi gia công làm ra
    hay số đã nhận về.
11. **Lỗi lặp lại:** tính theo mã hàng + loại lỗi hay theo tên pháp lý + loại lỗi (sổ dùng cả hai); có tính theo nơi gia công không.
12. **Hạn xử lý:** có hạn chuẩn cho bộ phận trả kết quả, cho cả sự cố, cho xử lý lại không (theo nhóm lỗi hoặc mức ưu tiên); hay mỗi
    lần người chủ trì tự đặt.
13. **Mức ảnh hưởng *Trung bình — duyệt tạm đơn*:** đơn được đi tiếp với điều kiện gì, ai duyệt tạm.
14. **Sự cố tại khách:** ai quyết giao hàng mới trước, xử lý sau; thu hồi hóa đơn từ khách do ai làm; hàng giao bù lấy từ đơn nào.
15. **Đổ thu BTP:** hồ sơ thủ tục gồm gì, ai làm, nơi gia công có thu phí không.
16. **Người chủ trì:** sự cố trong sản xuất do ĐP TP, sau sản xuất do XLSC. Quy trình số 12 ghi *đang gộp quy trình*: sau khi gộp
    có còn chia hai người không.
17. **Phí lưu kho hàng lỗi tại nơi gia công:** sheet *số ngày lưu kho lỗi* chỉ có danh sách việc cần thống kê. Phí tính từ ngày
    nào, đơn giá nào, ai chịu.
18. **Hai sổ sự cố:** sổ *BC SỰ CỐ SX* chỉ có trong bộ tệp cũ, sổ *Sự cố sản xuất* bản mới chưa có phần báo cáo. Sổ báo cáo còn dùng
    không; phần mềm làm theo khung báo cáo của sổ nào.
19. **Đền bù, phạt nơi gia công vì sự cố:** có khoản phạt ngoài chi phí xử lý không (hợp đồng có ghi % phạt năm cho cam kết sản
    lượng, không ghi cho sự cố).
20. **Ba nghĩa của *thu hồi*:** thu hồi hàng sau xử lý lại (tỷ lệ số đạt), thu hồi chi phí từ nơi gia công, thu hồi hàng từ khách
    về kho. Báo cáo cần cả ba không, gọi tên thế nào cho khỏi lẫn.

Câu đã có, không hỏi lại: hàng lỗi là kho riêng hay tình trạng trong kho (tệp 02 câu 1.4, vòng 2 câu 9.1), cách xử lý hàng lỗi hư
hỏng (tệp 02 câu 4.8), ai quyết ngưng hay chạy tiếp đơn gặp sự cố (vòng 2 câu 3.7), chi phí sự cố ghi cho ai (vòng 3 câu 1.10), chi
phí đơn hủy giữa chừng (vòng 3 câu 1.11), giá vốn hàng xử lý lại (vòng 3 câu 1.12), hệ số 1,08 và 1,2 (vòng 3 câu 2.8), *xuất xử lý
hàng lỗi* trừ tồn nào (vòng 3 câu 4.7), kho trên sổ sự cố chưa có trong danh mục (vòng 3 câu 4.10), mã riêng của nơi gia công cho
hàng lỗi (vòng 3 câu 4.11), báo cáo chi phí sự cố theo bên chịu (vòng 3 câu 5.4), số +2 trên sheet xử lý lại, đơn xử lý lại gộp với
đơn thường, duyệt hủy, đơn lùi ngày sản xuất (tệp 14 câu 10 đến 13).

## 11. Phase gợi ý

Phần Sự cố là **phase 6** của lộ trình, cần phase 4 (kho lỗi, sổ chuyển hàng lỗi) và phase 5 (đơn gốc, đơn xử lý lại). Thứ tự
trong phần:

| Bước | Tính năng | Lý do |
|---|---|---|
| 1 | SX-SC-01, 02, 04, 05, 07, 15 | Có phiếu, mã, phân loại, gắn đơn và nơi gia công |
| 2 | SX-SC-09, 12, 13, 16, 17, 18 | Yêu cầu bộ phận, phương án, hàng lỗi theo sự cố, xử lý lại: đủ để *sự cố gắn được với đơn và kho lỗi* |
| 3 | SX-SC-23, 24, 25, 27, 29 | Chi phí, thiệt hại, cấn trừ, theo dõi, đóng sự cố |
| 4 | SX-SC-03, 06, 08, 10, 11, 14, 19, 20, 22, 28 | Khách hàng, lặp lại, mở từ Kho, Lab, hóa đơn, thu hồi, chứng từ, tiêu hủy và đổ thu, chi phí dự kiến, cảnh báo |
| 5 | SX-SC-31, 32, 33, 34, 35, 36 | Báo cáo theo khung BC SỰ CỐ SX, bảng điểm nơi gia công |
| sau | SX-SC-21, 26, 30 | Kết thúc đặc biệt, so sánh chi phí, sự cố pháp lý đi cùng phần Pháp lý |

## Phụ lục — Nguồn đã đọc

- Quy trình số 11 *Xử lý sự cố trong sản xuất* và số 12 *Xử lý sự cố sau sản xuất* (mục tiêu, phạm vi, tám bước, biểu mẫu):
  [`du-lieu/09-quy-trinh-ban-giao-sheets`](../du-lieu/09-quy-trinh-ban-giao-sheets/) tệp `12-qt11-xl-su-co-trong-sx.txt`,
  `13-qt12-xl-su-co-sau-sx.txt`.
- Sổ *Sự cố sản xuất* bản mới (Mục lục, DATA, Tổng hợp sự cố, Tiến độ xử lý các BP, Yêu cầu ĐP xử lý lại, Chi phí xử lý gửi KD và
  báo cáo, phiếu in, Chi phí xử lý thực tế và báo cáo, Chi tiết nhập xuất (NCC GC), Tổng XNT (NCC GC), BC sự cố, Số ngày lưu kho lỗi
  NCC GC, Theo dõi đơn hàng lùi date): [`ban-do-tep/22`](../nghien-cuu/ban-do-tep/22-su-co-san-xuat.md). Tiêu đề cột của sheet tổng
  hợp, danh sách trạng thái sự cố và các danh sách chọn đọc thẳng từ tệp gốc (bản đồ không chép giá trị ô và danh sách chọn).
- Sổ *BC SỰ CỐ SX* bộ tệp cũ (Danh mục, Mã hàng, Sản lượng GC, Tổng hợp sự cố, Tiến độ, Yêu cầu xử lý lại, Chi phí xử lý, Nhập xuất,
  hơn 15 sheet báo cáo, Kiểm tra dữ liệu, Đối chiếu yêu cầu): [`ban-do-tep/24`](../nghien-cuu/ban-do-tep/24-bc-su-co-sx.md). Danh mục
  và tham số chấm điểm đọc thẳng từ tệp gốc.
- Sổ *4. Xuất nhập tồn VTBB* (LỊCH SỬ TỪ SỰ CỐ, YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG, phiếu đưa vào chi phí):
  [`ban-do-tep/23`](../nghien-cuu/ban-do-tep/23-4-xuat-nhap-ton-vtbb.md).
- Sheet xử lý lại của tệp điều phối thành phẩm, tệp *1. Đầu vào giá vốn*, tệp *3. Duyệt đơn hàng QLDL* (cùng bố cục; *Đơn hàng sự
  cố*, *Nhật ký phê duyệt*): [`ban-do-tep/27`](../nghien-cuu/ban-do-tep/27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md),
  [`ban-do-tep/02`](../nghien-cuu/ban-do-tep/02-1-dau-vao-gia-von.md), [`ban-do-tep/10`](../nghien-cuu/ban-do-tep/10-3-duyet-don-hang-qldl.md).
- Sổ QLDL bản sao sự cố: [`ban-do-tep/09`](../nghien-cuu/ban-do-tep/09-2-dau-vao-noi-bo-qldl.md); sổ pháp lý sheet *3. Sự cố*:
  [`ban-do-tep/20`](../nghien-cuu/ban-do-tep/20-phap-ly-san-xuat.md); đánh giá ngưng hợp tác nơi gia công sheet *1.7 XLSC*:
  [`ban-do-tep/29`](../nghien-cuu/ban-do-tep/29-danh-gia-ngung-hop-tac-ncc.md); báo cáo VTBB (giá trị nhập lỗi):
  [`ban-do-tep/25`](../nghien-cuu/ban-do-tep/25-bc-vtbb.md).
- Quy tắc mã chứng từ ngày 07/12: [`nghien-cuu/25`](../nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.2. Điểm để
  ngỏ D-L1 và các điểm sự cố đã xử lý ở tệp 12, 13: [`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md).
- Chỗ nối đã viết: tệp 12 §2.1, §2.3, §2.4, §3.8, §3.10, SX-KHO-25, 26; tệp 13 §4.8, SX-GV-36; tệp 14 §4.7, §4.8, SX-DH-10, 29, 31, 32.
