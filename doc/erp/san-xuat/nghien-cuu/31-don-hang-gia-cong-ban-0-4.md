# 31 — ĐƠN HÀNG GIA CÔNG, BẢN 0.4 (LƯU ĐỂ TRA)

> **Bản lưu, không còn là tài liệu chức năng.** Đây là nguyên văn tài liệu 14 bản 0.4 (25/12/2026), viết theo cách cũ: một đơn một mã hàng, một chứng từ duy nhất.
> Từ 26/12/2026 theo hai chứng từ: [Yêu cầu sản xuất](../chuc-nang/21-yeu-cau-san-xuat.md) và [Đơn hàng sản xuất](../chuc-nang/14-don-hang-gia-cong.md).
> Giữ lại vì còn dùng để tra: cách làm hiện tại trên sheet (mục 5), 37 tính năng SX-DH (mục 6), câu hỏi gửi phòng (mục 10), đối chiếu tệp chạy thật (mục 12).

| | |
|---|---|
| Bản | 0.4 (cập nhật theo trả lời vòng 2) |
| Ngày | 25/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## Cập nhật theo trả lời vòng 2 (bản 0.4, 25/12/2026)

Phòng Sản xuất trả lời xong vòng 2 ngày 24/12/2026 ([nguyên văn](29-tra-loi-vong-2-2412.md), [đối chiếu với ERP](30-doi-chieu-tra-loi-vong-2-voi-erp.md)). Bảng này chỉ ghi các ý **không trái**
quyết định cũ; các ý trái quyết định cũ nằm ở mục *Chờ chủ dự án quyết* của bản đối chiếu, tài liệu này chưa đổi theo. Chỗ nào mục này nói
khác thân tài liệu thì **theo mục này**.

| Câu | Phần được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| 8.1, 8.2 | SX-DH-28 | Đơn hoàn thành thì dòng xuất vật tư chuyển từ *Xuất tạm* sang *Xuất sản xuất* (bỏ tên *Xuất hoàn thành*); đơn hủy thì *Hủy - không xuất* | Theo tệp 12 SX-KHO-17, SX-KHO-20 |
| 8.3, 8.4 | Lượng gửi và lượng trừ | Lượng gửi không cộng % hao hụt; tồn trừ theo từng lần thực nhận thành phẩm × định mức | Theo tệp 11 mục 4.9, tệp 12 SX-KHO-18 |

## Cập nhật theo bộ Chọn hướng và sheet quy trình sửa 18/12 (21/12/2026)

Phòng chọn làm từng chức năng con trên ERP; điều phối đơn hàng làm ngay sau kho vật tư bao bì. Một đơn qua **7 bộ phận duyệt** trước khi gửi nơi gia công; việc mất thời gian nhất là chờ phản hồi nơi gia công, Lab, Kinh doanh, nên màn đơn cần hiện ai đang giữ và đã chờ bao lâu. Mã đơn theo quy tắc ở sheet *2.1 QT KHAI BÁO MÃ YÊU CẦU ĐẶT HÀNG* (ví dụ ATP25112601). Khi bắt đầu dùng thì chuyển hết đơn đang làm dở. Chi tiết: [nghiên cứu 28](28-cap-nhat-quy-trinh-va-chon-huong-1812.md).

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.3, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-7.3 | Hoàn thành đơn | Đơn chỉ *hoàn thành* khi khớp ba số: **số sản xuất** (nơi gia công báo), **số hóa đơn**, **số thực nhận**; lệch thì ghi thiếu / lỗi, bên có lỗi chịu | Thêm ô số sản xuất và trạng thái ba số |
| SP-2.3 | Duyệt nhãn | Việc nơi gia công duyệt nhãn theo dõi **trên đơn**, không trên mã | Thêm trạng thái duyệt nhãn trên đơn |
| KH-1.2 | Trao đổi với nơi gia công | Nơi gia công không dùng phần mềm; cần **nạp tệp** của nơi gia công và **xuất tệp / phiếu gửi** nơi gia công | Thêm chức năng nạp, xuất tệp |
| KH-5.1 | Hợp đồng, giấy phép nơi gia công | Cảnh báo hợp đồng hết hạn **trước 3 tháng**, đếm ngược ngày; kiểm hồ sơ giấy phép trước khi gửi đơn (chỉ cảnh báo) | Lộ trình 26/11 bản 4 |

## 1. Phần này là gì

Tài liệu này mô tả phần **Đơn hàng gia công** của phân hệ Sản xuất gia công: đơn đặt thành phẩm (TP) mà DEGO gửi nhà cung cấp
gia công (NCC GC, gọi tắt *nơi gia công*). Đi từ lúc Kinh doanh lên đơn, Điều phối thành phẩm tiếp nhận, bảy bộ phận duyệt
(trong đó có duyệt đủ vật tư bao bì và nguyên liệu, bán thành phẩm), gửi đơn cho nơi gia công, lệnh sản xuất, theo dõi tiến độ,
nơi gia công báo có hàng theo từng lần, nhận hàng và mẫu Lab, tới khi đơn hoàn thành; cộng hai nhánh phụ là **hủy đơn** và
**đơn xử lý lại** khi có sự cố.

Đây là phần thứ 5 của [lộ trình](../plans/261126-lo-trinh-san-xuat-gia-cong/plan.md) (phase 5), làm sau Sản phẩm mở rộng (phase
3, định mức đầy đủ) và Kho cho sản xuất (phase 4, xuất theo đơn và giữ hàng). Lộ trình ghi điểm xong của phase: *một đơn đi trọn
từ lên đơn tới nhập kho thành phẩm, kho tự trừ theo định mức*.

Ranh giới với các phần đã viết:

- **Kho** ([`12-kho.md`](../chuc-nang/12-kho.md)) giữ phần ghi sổ: duyệt đủ vật tư (§3.4, §3.5, SX-KHO-14), xuất vật tư bao bì (VTBB) và bán
  thành phẩm (BTP) theo đơn và bảng định mức (BĐM) (SX-KHO-15, 16), giữ hàng, trừ thực tế theo lần, hoàn giữ khi hủy (SX-KHO-17,
  18, 20), nhận thành phẩm và kiểm hàng KCS (§3.8, SX-KHO-13). Tài liệu này **không viết lại** các mục đó, chỉ trỏ sang và nêu
  đơn hàng cấp gì cho Kho.
- **Sản phẩm** ([`11-san-pham.md`](../chuc-nang/11-san-pham.md)) cấp mã hàng, BĐM thành phẩm đúng phiên bản, hàm bung BĐM (SX-SP-42), quy
  tắc số lượng gửi nơi gia công (§4.9).
- **Giá** ([`13-gia-von.md`](../chuc-nang/13-gia-von.md)) cấp giá TP tạm, phiếu duyệt giá, mã số chính sách giá (SX-GV-24, 25); quy tắc duyệt
  giá đơn ở §4.5; chi phí hủy đơn và hàng xử lý lại ở §4.8.
- **Sự cố** ([`15-su-co.md`](../chuc-nang/15-su-co.md)) mở yêu cầu xử lý lại (SX-SC-18); đơn hàng nhận yêu cầu đó và chạy như một đơn.

Nguồn là quy trình số 4 *Quản lý đơn hàng sản xuất gia công* (phần A điều phối, phần B hủy đơn), tệp *Điều phối thành phẩm* (bản
nháp, các sheet ĐIỀU PHỐI, DUYỆT ĐƠN HÀNG, YÊU CẦU XỬ LÝ LẠI, GỬI ĐƠN NCC, NHẬP-XUẤT TP, họp07.10), tệp *3. Duyệt đơn hàng QLDL*,
tệp *5. Duyệt đơn hàng BTP và TP (GV)*, tệp *4. BĐM thành phẩm*, tệp *Báo cáo điều phối thành phẩm*, sổ *4. Xuất nhập tồn VTBB*
(ba sheet ĐIỀU PHỐI, XUẤT KHO VTBB SX, YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG) và sổ sự cố. Dữ liệu trong các tệp là **mô phỏng**; tài liệu
chỉ rút cấu trúc, công thức và quy định. Bản chép từng tệp ở [`ban-do-tep`](ban-do-tep/README.md).

Bản 0.2 thêm **mục 12**: đối chiếu với ba tệp **đang chạy thật** chép ngày 08/12/2026 (Điều phối thành phẩm, Yêu cầu đặt
hàng TP của thương hiệu, Quản lý nhãn mác). Chỗ nào mục 12 khác thân tài liệu thì **mục 12 đè lên thân**; thân sửa dần khi
làm từng tính năng. Điểm lớn nhất: đơn chỉ qua **bốn cổng** chứ không phải bảy khối, và chưa có chứng từ lệnh sản xuất riêng.

---

## 2. Mục đích và người dùng

### 2.1 Mục đích

1. Một đơn thành phẩm có **một bản ghi duy nhất** từ lúc Kinh doanh đặt tới lúc nhận đủ hàng, thay cho việc chép đơn qua bốn
   tệp (yêu cầu đặt hàng, điều phối, duyệt đơn QLDL, duyệt đơn giá vốn) bằng IMPORTRANGE.
2. Đơn chỉ được gửi nơi gia công khi **đủ bảy bộ phận duyệt**, và hệ thống nói rõ đơn đang kẹt ở bộ phận nào.
3. Kinh doanh biết **khi nào có hàng**, đơn trễ vì nội bộ hay vì nơi gia công.
4. Số thành phẩm nơi gia công làm ra theo từng lần đi thẳng sang Kho để **trừ vật tư theo định mức** (SX-KHO-18), không nhập lại
   tay.
5. Hủy đơn và đơn xử lý lại đi theo luồng có người duyệt, có ghi chi phí, không mất dấu.
6. Có số liệu cho báo cáo điều phối hằng ngày, hằng tháng và đánh giá nơi gia công.

### 2.2 Người dùng

| Vai trò | Viết tắt | Làm gì ở phần Đơn hàng |
|---|---|---|
| Kinh doanh (bộ phận đặt hàng) | KD | Lên đơn: mã hàng, số thùng, ngày cần hàng sẵn kho nơi gia công, nơi gia công mong muốn, yêu cầu khác; bổ sung khi thiếu; quyết định nhận hay không nhận hàng thiếu, dư; yêu cầu hủy. |
| Điều phối thành phẩm | ĐP TP | Tiếp nhận và kiểm đơn, trình bảy bộ phận, gửi đơn nơi gia công, theo dõi tiến độ, ghi có hàng theo lần, lập đề nghị nhập kho, danh sách nhận hàng, gửi mẫu Lab, chạy hủy đơn và đơn xử lý lại, báo cáo hằng ngày. |
| Điều phối NL / BTP | ĐP NL/BTP | Kiểm dòng công thức và BĐM BTP; duyệt đủ NL / BTP (nội bộ, thuế); chuyển kho hoặc mua khi thiếu. Phần ghi sổ ở tệp 12 §3.5. |
| Điều phối VTBB | ĐP VTBB | Mockup, BĐM VTBB và cấu thành; đề xuất đổi nơi gia công nếu tối ưu được giá; duyệt đủ VTBB. Phần ghi sổ ở tệp 12 §3.4. |
| Pháp lý | NSPL | Duyệt pháp lý của đơn: đơn vị trên nhãn, ngày sản xuất in trên bao bì, công ty cấu thành, công ty nhận hóa đơn, dòng hóa đơn, rủi ro phải chấp nhận. |
| Xử lý sự cố | XLSC | Gắn sự cố liên quan và số mẫu; mở yêu cầu xử lý lại; nhận hàng dư, hàng không đạt, đơn không hủy được. |
| Quản lý dữ liệu | QLDL | BĐM thành phẩm nội bộ và thuế, lệnh sản xuất; mã số chính sách giá; chọn *Hóa đơn lấy từ NCC*; nhận đề nghị nhập kho, lấy hóa đơn nơi gia công, chứng từ và đối chiếu công nợ. |
| Giá vốn | GV | Duyệt giá TP tạm và giá đơn (phiếu duyệt giá ba mức). Chi tiết ở tệp 13 §4.5, §5.2. |
| Quản lý sản xuất | QLSX | Duyệt cuối mỗi đơn; duyệt thông tin đặt hàng lần đầu với một nơi gia công; duyệt hủy đơn, xuất mẫu, đề nghị nhập kho. |
| Kho | Kho | Lịch giao nhận, tài xế, biển số; kiểm số thùng và ngoại dạng khi hàng về; KCS (tệp 12 §3.8). |
| R&D / Lab | Lab | Nhận mẫu, trả kết quả. |
| Nơi gia công | NCC GC | Nhận đơn, duyệt nhãn, xác nhận đủ nguyên vật liệu, báo ngày có hàng, báo có hàng (có nơi báo kèm số lượng, có nơi chỉ báo có hàng), xuất hóa đơn. |
| Phòng Tài chính kế toán | P TCKT | Nhận hóa đơn, đề nghị nhập kho, thanh toán. |

---

## 3. Khái niệm

### 3.1 Đơn đặt hàng thành phẩm

Một đơn là **một mã hàng hóa** (một thành phẩm) với một số lượng, đặt ở một nơi gia công. Sổ điều phối mỗi dòng một đơn; Kinh
doanh có nhu cầu nhiều mã thì lên nhiều đơn. Trường chính: mã đơn, ngày đơn, thương hiệu, mã hàng, tên hàng, tên pháp lý, ĐVT,
mã BĐM BTP Kinh doanh, quy cách thùng, số thùng, số chai / gói, ngày yêu cầu sẵn kho tại nơi gia công, nơi gia công đề xuất,
vật tư khác (ngoài chai, túi, nhãn, thùng, NDT), nguyên vật liệu khách mang qua, yêu cầu khác, đã dự trù nhãn, đã dự trù BTP,
giá bán thấp nhất theo chính sách bán hàng, mã khảo sát VTBB.

**Loại hàng** của đơn (sheet giá TP): hàng mới sản xuất, xử lý lại, và một giá trị thứ ba *Đổi trả* có trong công thức nhưng
không có trong tiêu đề cột. **Loại đơn** (báo cáo điều phối): *Thường* hoặc *Gấp*.

### 3.2 Đơn xử lý lại

Đơn sinh từ một **yêu cầu xử lý lại** của bộ phận Xử lý sự cố (hàng hết hạn, thay nhãn, xử lý lại BTP, thay VTBB). Đơn có hai
khối: *sản phẩm cần xử lý* (chạy từ đơn gốc: mã hàng, BĐM BTP, ngày đặt, ngày sản xuất trên nhãn, quy cách, số thùng) và *sản
phẩm sau xử lý* (mã hàng mới nếu đổi mã, BĐM BTP, số thùng yêu cầu xử lý, số thành phẩm dự kiến sau xử lý, ngày yêu cầu sẵn
kho, ngày sản xuất yêu cầu trên nhãn). Đơn xử lý lại cũng qua đủ bộ duyệt như đơn thường. Sổ ghi: *xem lại duyệt đơn hàng xử
lý lại của sự cố có giống đơn điều phối không, gộp được thì gộp*.

### 3.3 Các lớp số lượng của một đơn

| Lớp | Nghĩa | Công thức trên sổ điều phối |
|---|---|---|
| Số Kinh doanh đặt | Số chai / gói Kinh doanh cần | = số thùng × quy cách thùng |
| Số mẫu Lab | Mẫu thành phẩm gửi Lab, quy trình ghi **2 đơn vị tính nhỏ nhất mỗi đơn** | Cộng từ khối Sự cố của sheet duyệt đơn |
| Số gửi nơi gia công | Số nơi gia công phải làm | = mẫu + Kinh doanh đặt |
| Số nơi gia công thực sản xuất | Tổng các lần nơi gia công nhập kho tại chỗ | Cộng sổ nhập xuất thành phẩm theo mã đơn |
| Số nơi gia công đã xuất hóa đơn | Phần đã có hóa đơn | Cộng giao dịch *nhập kho NCC* và *nhập kho mẫu NCC* |
| Số đã nhận về | Phần đã chuyển về kho DEGO | Cộng giao dịch *chuyển kho* |
| Còn lại chưa sản xuất; đã có hóa đơn chưa nhận về | Hai số theo dõi | Hiệu của các lớp trên |

Quy tắc chung về số gửi nơi gia công (Kinh doanh đặt + khuyến mãi bằng hàng + mẫu Lab + dư phòng) đã viết ở tệp 11 §4.9; tài
liệu này dùng đúng công thức đó (mục 4.2).

### 3.4 Bảy bộ phận duyệt

> Tệp thật chỉ kiểm **bốn cổng** (VTBB, QLSX, Pháp lý, Giá vốn) và QLSX không duyệt cuối: xem mục 12.2.

Một đơn **đủ điều kiện nội bộ** (cột *ĐỦ ĐIỀU KIỆN NB (7 BP)*) khi bảy bộ phận đã duyệt. Mỗi bộ phận có một **khối** trên
sheet duyệt đơn: ngày duyệt, trạng thái duyệt và các trường riêng.

| Bộ phận | Trường riêng trong khối | Giá trị khi đạt (trên sổ) |
|---|---|---|
| Pháp lý | ngày sản xuất yêu cầu in trên bao bì, đơn vị sản xuất trên nhãn (một tệp ghi *đơn vị NCC bán hàng*), công ty cấu thành, công ty nhận hóa đơn từ nơi gia công, dòng hóa đơn, rủi ro phải chấp nhận, ghi chú | *Duyệt* |
| Sự cố | sự cố có liên quan, số lượng mẫu | không có trong công thức đủ điều kiện |
| ĐP NL/BTP | ngày đủ NL / BTP nội bộ và thuế, mã BĐM NL / BTP nội bộ và thuế, ngày sản xuất BTP, công thức, màu BTP, cấu thành | *Đủ tồn* (năm giá trị, tệp 12 §3.5) |
| ĐP VTBB | ngày đủ VTBB nội bộ và thuế, mã BĐM VTBB nội bộ và thuế, cấu thành | *Duyệt* |
| QLDL | mã số chính sách giá, *Hóa đơn lấy từ NCC* | *Duyệt* |
| Giá vốn | thông tin duyệt giá | *Đã xử lí giá* |
| QLSX | — | *Duyệt* |

Thứ tự bộ phận trên mục lục tệp điều phối (ĐP NL/BTP, ĐP VTBB, GV, Pháp lý, Sự cố, QLDL, QLSX), thứ tự bước trong quy trình số 4
(Pháp lý, XLSC, ĐP NL/BTP, ĐP VTBB, QLDL, Giá vốn, QLSX) và thứ tự khối cột trên sheet khác nhau; không bước nào ghi phải duyệt
tuần tự, trừ QLSX duyệt cuối.

### 3.5 Cấu thành

Mỗi phần vật tư của đơn ghi **ai cung ứng**: *Bên mình* (DEGO mang sang), *Khách hàng* (khách mang qua), *NCC* (nơi gia công tự
lo). Ghi hai bộ: **cấu thành nội bộ** (ba giá trị) và **cấu thành thuế** (bên mình / nơi gia công), cho cả NL / BTP và VTBB.
Cấu thành quyết định phần nào kho DEGO phải xuất (tệp 12 §3.4, §3.5) và phần nào đã nằm trong giá nơi gia công (tệp 13 §3.2).

### 3.6 Lệnh sản xuất thành phẩm

> Tệp thật chưa có chứng từ này; vai lệnh đang do tờ **Đơn đặt hàng sản xuất** gửi nơi gia công đảm nhận: xem mục 12.3.

Chứng từ QLDL lập từ BĐM thành phẩm khi đơn đủ điều kiện, trước khi gửi đơn nơi gia công. Mã theo quy tắc ngày 07/12:
`LSX_` + mã đơn đặt hàng + `_` + số thứ tự. Lệnh ghi BĐM đúng phiên bản (tệp 11 SX-SP-34), danh sách vật tư bung từ BĐM (SX-SP-42),
số VTBB và BTP xuất nội bộ, số hóa đơn. Phiếu xuất vật tư phải có ngày **trước hoặc cùng ngày** lệnh (tệp 11 §5, tệp 12 §3.4).

### 3.7 Lần có hàng

Mỗi lần nơi gia công báo đã làm xong một phần là **một lần có hàng**: ngày thành phẩm sẵn kho tại nơi gia công, số thành phẩm,
số mẫu. Đây là **mốc trừ thực tế** VTBB và BTP ở Kho (SX-KHO-18). Sổ hiện giới hạn 3 lần. Trên sổ nhập xuất thành phẩm, mỗi giao
dịch nhận diện bằng *Số phiếu*, kèm mã lô, số hóa đơn, ngày sản xuất; không có mã lần nhận riêng.

### 3.8 Hóa đơn lấy từ NCC

Ô QLDL chọn trên đơn, cho biết hóa đơn thành phẩm lấy từ nơi gia công theo cách nào (ba giá trị, tệp 13 §4.5). Ô này quyết định
phần nào nơi gia công tự lo đã nằm trong giá trọn gói và đi tiếp sang phần Công nợ.

### 3.9 Trạng thái điều phối của đơn

Sheet *họp07.10* của tệp điều phối (bản cũ) có bảng *Trạng thái điều phối của đơn hàng* gồm 19 giá trị; 7 giá trị đầu có ý
nghĩa ghi rõ, 12 giá trị sau chỉ có tên:

| Trạng thái | Ý nghĩa ghi trên sheet |
|---|---|
| Chưa gửi đơn | Đang kiểm duyệt, chưa đủ điều kiện gửi đơn nơi gia công |
| Chưa có lịch SX | Đã gửi đơn, chưa có ngày dự kiến có hàng |
| Đang SX | Đã có ngày dự kiến có hàng; hàng chưa sản xuất đủ cũng chọn trạng thái này |
| Đủ điều kiện nhận hàng | Toàn bộ hàng đã đủ điều kiện nhận hàng |
| Hoàn thành | Đã nhận toàn bộ hàng và kết thúc đơn |
| Hủy đơn | Hủy toàn bộ đơn |
| Tạm ngưng | — |
| Bỏ, Hàng sẵn kho, Bổ sung Pháp lý, Chờ phương án, Đang nhận hàng, Đã lấy hàng chờ kết quả test ngoại dạng, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ ký biên bản nhãn, Thành phẩm dở dang, Chờ lấy hóa đơn, Đủ điều kiện giao hàng | chưa có ý nghĩa |

Quy trình số 4 còn dùng thêm *Chưa lấy hóa đơn*, *Đã nhận hàng*, *TEST KHÔNG ĐẠT*, *Chờ thông tin từ KD*. Đề xuất gom lại ở mục
4.9.

---

## 4. Quy tắc

### 4.1 Mã chứng từ

Theo quy tắc phòng sửa ngày 07/12 ([`nghien-cuu/25`](25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.2):

| Loại | Quy tắc | Ví dụ trên tài liệu | Người khai |
|---|---|---|---|
| Đơn đặt hàng thành phẩm | viết tắt thương hiệu + `TP` + ddmmyy + số thứ tự trong ngày (2 số) | ATP25112601 | ĐP TP |
| Đơn xử lý lại | viết tắt thương hiệu + `YC` + ddmmyy + số thứ tự | AYC25112601 | XLSC |
| Lệnh sản xuất thành phẩm | `LSX_` + mã đơn + `_` + số thứ tự | LSX_TP200520602_01 | QLDL |

Ba chỗ còn lệch: tệp điều phối vẫn ghi *xem lại quy tắc đặt mã đơn đặt hàng, mã đơn xử lý lại*; ví dụ mã lệnh trên tài liệu
(`LSX_TP200520602_01`) không chứa viết tắt thương hiệu như mã đơn; sheet xử lý lại lấy *mã yêu cầu xử lý* từ sổ sự cố chứ không
sinh theo quy tắc `YC`. ERP **tự cấp số** theo quy tắc đã chốt, không cho gõ tay; đặt mã ngoài quy tắc thì phải QLSX duyệt (đúng
quy định hiện tại).

### 4.2 Số lượng

- Số gửi nơi gia công theo công thức một nguồn ở tệp 11 §4.9; mỗi số hạng (Kinh doanh đặt, khuyến mãi bằng hàng, mẫu Lab, dư
  phòng) là **một ô riêng** trên đơn. Mẫu Lab mặc định 2 đơn vị tính nhỏ nhất (quy trình số 4 bước 2.5, 3.1).
- ERP lưu số lượng theo **đơn vị nhỏ nhất (chai / gói)**, hiển thị thêm thùng + lẻ. Sổ điều phối tính tiến độ theo chai / gói,
  báo cáo điều phối lại tính theo thùng.
- Sửa ba lỗi của sổ khi đưa lên ERP:
  - *Số nơi gia công thực sản xuất* cộng mọi giao dịch khác *chuyển kho*, nên lẫn cả mẫu, hàng dư, hàng trả lại. ERP chỉ cộng các
    lần có hàng của đơn (mục 3.7), tách mẫu và dư thành cột riêng.
  - *Số còn lại chưa sản xuất* trên sổ = thực sản xuất − gửi nơi gia công, tức **ngược dấu** (số âm mới là còn thiếu). ERP tính
    còn lại = gửi nơi gia công − thực sản xuất, không âm.
  - Sheet xử lý lại cộng cứng **+2** vào số thành phẩm (số thùng × quy cách + 2); có lẽ là mẫu Lab. ERP dùng ô mẫu Lab riêng.
- Kết luận so với số gửi nơi gia công: nhỏ hơn là *chưa sản xuất hết*, bằng là *đủ*, lớn hơn là *vượt đơn* (sổ đang so đúng
  bằng nhau). Báo cáo điều phối dùng **dung sai** (tham số `CFG_DungSai`): ngoài dung sai mới là *Dư* hoặc *Thiếu*. ERP dùng một
  quy tắc có dung sai cho cả hai chỗ.

### 4.3 Điều kiện đủ duyệt

- Đơn đủ điều kiện khi **cả bảy** khối đạt. Công thức trên sổ chỉ kiểm sáu điều kiện (thiếu khối Sự cố), dùng lẫn ba chữ khác
  nhau cho *đạt* (*Duyệt*, *Đủ tồn*, *Đã xử lí giá*); ngày đủ điều kiện ở hai tệp lấy theo hai cách (nhập tay, tra theo mã đơn).
  ERP: mỗi khối có trạng thái chuẩn *Chờ duyệt* / *Đạt* / *Không đạt* (khối NL / BTP giữ thêm năm giá trị chi tiết của tệp 12
  §3.5), ngày đủ điều kiện = ngày khối cuối cùng đạt, hệ thống tự ghi.
- Một khối *Không đạt* thì đơn dừng ở *Chưa gửi đơn* và báo bộ phận đặt hàng kèm lý do; sửa xong thì chỉ khối đó duyệt lại.
- Đơn đã đạt mà sửa nội dung (mã hàng, số lượng, nơi gia công, ngày cần hàng) thì **các khối liên quan về Chờ duyệt**. Bảng
  khối nào phải duyệt lại theo trường nào là câu hỏi 6.
- Ngày đủ vật tư = ngày muộn nhất giữa ngày đủ NL / BTP và ngày đủ VTBB; thiếu một trong hai thì *Chưa đủ*. Trên sổ ô này trỏ cố
  định một dòng và trỏ nhầm cột mã BĐM; ERP tính theo từng đơn.
- Duyệt đủ vật tư của Kho (SX-KHO-14) là khối ĐP NL/BTP và ĐP VTBB; khối Giá vốn là SX-GV-24. Hai khối đó **ghi kết quả vào
  đơn**, không có màn duyệt riêng.

### 4.4 Điều kiện gửi đơn nơi gia công

- Gửi khi **QLSX đã duyệt** (quy trình số 4 bước 3.1).
- Có nơi gia công **bắt buộc đủ VTBB và NL** trước khi nhận đơn (quy trình ghi hai nơi). ERP để thành cờ trên hồ sơ nơi gia công
  (phần NCC GC); cờ bật thì chặn gửi khi kho chưa xuất đủ.
- **Lần đầu** đặt hàng với một nơi gia công thì QLSX duyệt thông tin đặt hàng trước khi gửi.
- BĐM thành phẩm nội bộ và thuế phải chốt **trước khi gửi đơn** (bước 2.6).
- Nơi gia công thực tế khác nơi gia công đề xuất thì sổ ghi *SAI NCC*; nơi gia công chỉ được nhận mã thuộc *nhóm sản phẩm được
  phép sản xuất* của nơi đó. ERP cảnh báo cả hai.
- Nội dung gửi: mã đơn, mã sản phẩm, tên pháp lý, công thức, màu BTP, ĐVT, quy cách thùng, số thùng, số thành phẩm **kể cả
  mẫu**, ngày yêu cầu sẵn kho, cấu thành nội bộ và thuế, mockup và đường dẫn vật tư (chai, nắp, nhãn / túi, NDT, thùng). Có nơi
  gia công nhận tệp PDF theo mẫu riêng, nơi khác nhận ảnh chụp.

### 4.5 Hạn và cảnh báo thời gian

| Mốc | Hạn | Nguồn |
|---|---|---|
| Nhận đơn → cập nhật tiến độ lần đầu | chậm nhất **3 ngày**, chậm thì nêu nguyên nhân và phương án | QT4 bước 1.0 |
| Ngày đơn → gửi đơn nơi gia công | quá 3 ngày: *LƯU Ý*; quá 5 ngày: *TRỄ ĐƠN* | công thức sheet ĐIỀU PHỐI |
| Gửi đơn → hỏi tiến độ nơi gia công | sau **2 ngày làm việc** | QT4 bước 3.2 |
| Báo cáo tiến độ hằng ngày | trước **16h30**: hàng sẵn kho, hàng chờ nhận hóa đơn, hàng đã có lịch sản xuất | QT4 bước 3.2 |
| Gửi mẫu → Lab trả kết quả | chậm nhất 2 ngày; test ngoại dạng 1–2 ngày, test hàm lượng 14 ngày | QT4 bước 6.0 |
| Số ngày sản xuất | ngày đơn → ngày yêu cầu sẵn kho nơi gia công | công thức sheet ĐIỀU PHỐI |
| Đơn ngoài dự trù | cộng 3 ngày cho bước duyệt giá | tệp 13 §4.5 |

Hai mốc 3 / 5 ngày đếm **ngày lịch**, mốc 2 ngày đếm **ngày làm việc**; tệp điều phối có lịch nghỉ lễ của từng nơi gia công và
bảng *số ngày sản xuất* theo nơi gia công và theo tổ hợp cấu thành để báo Kinh doanh. ERP dùng một lịch làm việc chung cộng lịch
nghỉ riêng từng nơi gia công.

**Phân loại trễ** (sổ VTBB, sheet ĐIỀU PHỐI): *Chưa gán NCC* (đơn còn *Chưa gửi đơn*), *Nội bộ (chưa đủ VTBB)*, *Nội bộ (chưa
đủ điều kiện)*, *NCC trễ hẹn* (ngày có hàng sau ngày hẹn), *Đúng/sớm hẹn*, *Chưa xác định*. Tệp 12 mục 7.13 đặt thực thể này dưới
SX-KHO-14; đề xuất phần Đơn hàng giữ (SX-DH-20) vì phân loại dùng cả trạng thái đơn, ngày gửi đơn và ngày có hàng.

### 4.6 Có hàng theo lần, thiếu và dư

- Mỗi lần có hàng ghi ngày, số thành phẩm, số mẫu; ERP **không giới hạn số lần** (sổ giới hạn 3).
- Lần có hàng sinh xuất thực tế VTBB và BTP ở Kho (SX-KHO-18) và giao dịch nhập thành phẩm tại kho nơi gia công (SX-KHO-13).
- Số **đúng yêu cầu**: trạng thái *Chưa lấy hóa đơn*, lập đề nghị nhập kho thành phẩm gửi QLDL.
- Số **khác yêu cầu**: ĐP TP xác nhận lại với Kinh doanh. Thiếu thì yêu cầu nơi gia công làm đủ **hoặc hủy phần còn lại** (mục
  4.7). Dư thì Kinh doanh nhận (*Nhập TP*) hoặc chuyển XLSC lập phương án; XLSC hướng dẫn QLDL lấy hóa đơn.
- Hàng về kho: Kho kiểm số thùng, ngoại dạng, ký phiếu đề nghị xuất kho của nơi gia công; ĐP TP chuyển *Đã nhận hàng* khi đủ số
  theo đơn. KCS chi tiết ở tệp 12 §3.8.
- Mẫu gửi Lab; *đạt* thì đơn sang hoàn thành, *không đạt* thì ghi *TEST KHÔNG ĐẠT* và mở sự cố.
- Hạn sử dụng thành phẩm trên sổ = ngày sản xuất + 2 năm (cứng). ERP lấy hạn theo mã hàng (phần Sản phẩm).

### 4.7 Hủy đơn

Quy trình số 4 phần B. ĐP TP tiếp nhận yêu cầu từ bộ phận đặt hàng, trình duyệt; **người duyệt là QLSX**.

| Trường hợp | Việc phải làm |
|---|---|
| Vật tư lỗi không dùng được, hoặc vấn đề pháp lý, không đủ điều kiện tiếp tục | Không hủy theo nhánh này; chuyển quy trình xử lý sự cố (tệp 15, phương án ở §4.4, SX-SC-12, 13) |
| Chưa gửi đơn nơi gia công | Báo nội bộ dừng; ĐP VTBB xử lý VTBB (ngưng mua, điều chuyển, hóa đơn, tồn), ĐP NL/BTP kiểm đã phối BTP chưa để dừng, ngưng mua, điều chuyển; kiểm hiện trạng BĐM và lệnh sản xuất; ghi chi phí cho bộ phận yêu cầu hủy; trình duyệt; sau duyệt chuyển trạng thái *Hủy đơn* |
| Đã gửi, nơi gia công chấp nhận hủy | Trình duyệt, báo nơi gia công dừng, rồi làm như dòng trên |
| Đã gửi, nơi gia công không chấp nhận | Trình duyệt, báo Kinh doanh; ghi số đã thực sản xuất; trạng thái *Chờ thông tin từ KD*. Kinh doanh nhận hàng thì đi tiếp từ bước nhập kho; không nhận thì chuyển sự cố |

Phía Kho: số giữ về 0, phần đã trừ thực tế không hoàn tự động, BTP đã phối dư ở lại tồn (SX-KHO-20); sổ xuất BTP ghi *đơn hàng
hủy đổi sang số lượng = 0*. Chi phí hủy đơn ghi cho bộ phận yêu cầu hủy (tệp 13 §4.8, SX-GV-36). ERP **không xóa** đơn hủy: giữ
đơn, ghi lý do, người duyệt, số đã làm, số vật tư đã dùng, chi phí.

**Hủy một phần** (thiếu hàng mà Kinh doanh không chờ) dùng cùng luồng duyệt, giảm số gửi nơi gia công về số đã làm, phần giữ
hàng còn lại hoàn về kho.

### 4.8 Đơn xử lý lại

- Sinh từ yêu cầu xử lý lại của XLSC (quy trình số 12 bước 4.1–4.3: hạn sử dụng, thay nhãn, xử lý lại BTP, VTBB). Mã yêu cầu lấy
  từ sổ sự cố.
- Khối *sản phẩm cần xử lý* tự lấy từ đơn gốc; khối *sản phẩm sau xử lý* do XLSC và ĐP TP ghi. Đổi mã thì mã sau xử lý là mã
  khác, cần BĐM riêng.
- Qua đủ bảy khối duyệt như đơn thường (sheet xử lý lại của tệp điều phối và tệp QLDL có đủ bảy khối; bản của tệp giá vốn chỉ
  dừng ở khối giá).
- Theo dõi: ngày dự kiến, ngày hoàn thành (*bao gồm full quy trình điều phối*), số hoàn thành, biến động kế hoạch, ngày nơi gia
  công có hàng, Lab, trạng thái. Sổ VTBB tính trạng thái *Chờ hàng về* / *Đang xử lý* / *Hoàn thành*, hạn *Đúng hạn* / *Trễ
  hạn* (đã xong) và *Trong hạn* / *Quá hạn* (chưa xong), và **tỷ lệ thu hồi** = số sử dụng được / (số sử dụng được + số tiêu hủy).
- Gộp: đơn xử lý lại giống đơn điều phối đang chạy (cùng mã, cùng nơi gia công) thì gộp được; phần thuộc sự cố chờ Sự cố chốt.
  ERP cho **gắn** đơn xử lý lại với đơn thường thay vì gộp số, để chi phí và kết quả sự cố không lẫn.
- Giá vốn hàng xử lý lại, đổi mã ở tệp 13 §4.8.

### 4.9 Trạng thái đơn trên ERP

19 giá trị trên sổ trộn ba thứ: bước của đơn, việc đang chờ, và kết cục. ERP tách:

| Trạng thái đơn (một giá trị) | Gom từ trạng thái trên sổ |
|---|---|
| Nháp | (Kinh doanh đang lên đơn) |
| Chờ duyệt | Chưa gửi đơn, Bổ sung Pháp lý, Kiểm tra nhãn, Chờ ký biên bản nhãn, Chờ nhập kho NL/BTP, Chờ phương án |
| Đã gửi nơi gia công | Chưa có lịch SX |
| Đang sản xuất | Đang SX, Thành phẩm dở dang |
| Đang nhận hàng | Hàng sẵn kho, Đủ điều kiện nhận hàng, Đủ điều kiện giao hàng, Chưa lấy hóa đơn, Chờ lấy hóa đơn, Đang nhận hàng, Đã lấy hàng chờ kết quả test ngoại dạng, Đã nhận hàng |
| Hoàn thành | Hoàn thành |
| Tạm ngưng | Tạm ngưng |
| Chờ quyết định | Chờ thông tin từ KD, TEST KHÔNG ĐẠT |
| Đã hủy | Hủy đơn, Bỏ |

Việc đang chờ (nhãn, hóa đơn, kết quả test, phương án) là **cờ** riêng hiện trên đơn, không phải trạng thái. Lưu trạng thái
bằng số nguyên nhỏ kèm bảng mã như luật chung của ERP. Bảng gom này là đề xuất, cần phòng xác nhận (câu hỏi 1).

### 4.10 Tạm ngưng

- Đơn tạm ngưng thì vật tư đang giữ cho đơn **gắn cờ** *đơn tạm ngưng*: vẫn giữ, không bị đơn khác lấy, nhưng báo cáo tồn tách
  riêng để thấy (điểm D-T8 ở [`nghien-cuu/26`](26-ra-soat-lai-gia-san-pham-kho-0712.md)). Tạm ngưng quá hạn bao
  lâu thì hoàn giữ: câu hỏi 9.
- Mã hàng đang tạm ngưng kinh doanh hoặc hết hạn pháp lý (tệp 11 §4.10) thì **chặn lên đơn mới** ngay ở bước Kinh doanh.

---

## 5. Quy trình hiện tại

Quy trình số 4 *Quản lý đơn hàng sản xuất gia công*, phạm vi *từ khi tiếp nhận đơn từ Kinh doanh tới khi có hàng tại nơi gia
công và đem về kho thành phẩm*. Hiện mọi bước chạy trên Google Sheets (tệp điều phối, tệp duyệt đơn QLDL, tệp duyệt đơn giá vốn,
BĐM thành phẩm, sổ VTBB, sổ NL / BTP) cộng hơn hai chục nhóm Zalo để báo, trình, gửi ảnh chứng từ.

### 5.1 Phần A — Điều phối đơn

| Bước | Việc | Thực hiện | Phối hợp | Kiểm tra / duyệt | Chứng từ, nơi ghi |
|---|---|---|---|---|---|
| 1.0 | Kinh doanh nhập đơn vào tệp *Yêu cầu đặt hàng TP*, báo nhóm dự trù; ĐP TP kiểm, xác nhận, yêu cầu bổ sung; chép đơn sang tệp điều phối (sheet tổng hợp, pháp lý, điều phối) | ĐP TP | KD | — | Hạn 3 ngày cập nhật tiến độ |
| 2.1 | Duyệt pháp lý | NSPL | XLSC, Pháp lý chung | — | theo quy trình pháp lý |
| 2.2 | Kiểm dòng công thức, BĐM BTP | ĐP NL/BTP | KD, nơi gia công | — | sản phẩm mới thì KD làm với QLSX |
| 2.3 | Mockup, BĐM VTBB, cấu thành; đề xuất đổi nơi gia công | ĐP VTBB | KD, nơi gia công | — | |
| 2.4 | Duyệt giá TP tạm | GV | ĐP NL/BTP, ĐP VTBB, QLDL | QLSX | khi có BĐM BTP, BĐM VTBB, phí nơi gia công |
| 2.5 | Kiểm tồn, chuyển kho, mua bổ sung | ĐP VTBB, ĐP NL/BTP | Thu mua | — | mẫu = 2 đơn vị nhỏ nhất |
| 2.6 | BĐM thành phẩm nội bộ và thuế | QLDL | — | QLSX | trước khi gửi đơn |
| 2.7 | Duyệt giá đơn: phiếu duyệt giá ba mức | GV | ĐP TP, QLDL | QLSX | QLDL giữ bản gốc phiếu; ghi *Đã duyệt giá* |
| 3.1 | Gửi đơn nơi gia công | ĐP TP | nơi gia công | QLSX | khi QLSX duyệt; nhóm *đặt hàng sản xuất* của từng nơi |
| 3.2 | Theo dõi tiến độ, báo cáo hằng ngày | ĐP TP | nơi gia công, KD, Kho | QLSX | sau 2 ngày làm việc; trước 16h30 |
| 4.1 | Nhận báo có hàng, đề nghị nhập kho, xử lý thiếu / dư | ĐP TP | nơi gia công, QLDL, KD, XLSC | QLSX | phiếu đề nghị nhập kho TP |
| 4.2 | Nhận hóa đơn nơi gia công | QLDL | P TCKT | — | |
| 5.0 | Lịch nhận hàng, danh sách nhận, kiểm khi hàng về | ĐP TP, Kho | nơi gia công, QLDL | — | ảnh phiếu lên nhóm chứng từ |
| 6.0 | Xuất mẫu, gửi Lab, nhận kết quả | ĐP TP, KD, Kho | nơi gia công | QLSX | đề nghị xuất mẫu; KD xuất trên Misa |
| 7.0 | Chứng từ cấu thành, đối chiếu, thanh toán | QLDL | P TCKT | QLSX | phần Công nợ |

### 5.2 Phần B — Hủy đơn

Bước 1.0 tiếp nhận và trình duyệt (chuyển sự cố khi vật tư lỗi, pháp lý); 2.0 xác định đơn đã gửi nơi gia công chưa; 2.1 chưa
gửi; 2.2 đã gửi (2.2.1 nơi gia công chấp nhận, 2.2.2 không chấp nhận); 3.0 thanh toán chi phí. Chi tiết ở mục 4.7.

### 5.3 Đơn xử lý lại

Sổ sự cố (*YÊU CẦU ĐP XỬ LÝ LẠI*: sự cố yêu cầu ĐP TP, ĐP TP trả kết quả cho sự cố) → ĐP TP lập đơn ở sheet xử lý lại của tệp
điều phối → bảy khối duyệt → gửi nơi gia công → có hàng → trả kết quả cho sổ sự cố (số sử dụng được, số tiêu hủy). Chi tiết ở
mục 4.8.

### 5.4 Chỗ đau của cách làm hiện tại

- Một đơn nằm ở **bốn tệp** nối bằng IMPORTRANGE; tên cột lệch nhau giữa các tệp (*đơn vị sản xuất trên nhãn* / *đơn vị NCC bán
  hàng*), số khối duyệt mỗi nơi một khác (5, 6, 7 khối), có cột trùng (*Ngày dự kiến NCC có hàng* hai cột, *NCC* hai cột).
- Công thức sai đang chạy: đủ điều kiện kiểm 6 thay vì 7 bộ phận, ngày đủ vật tư trỏ cố định một dòng, số mẫu cộng nhầm cột trạng
  thái, số còn lại ngược dấu, số thực sản xuất đếm thừa (mục 4.2, 4.3; điểm B-32, D-L14 ở
  [`nghien-cuu/26`](26-ra-soat-lai-gia-san-pham-kho-0712.md)).
- Mã trạng thái giao dịch nhập xuất thành phẩm **không thống nhất** giữa các sheet (số 5 lúc là *chuyển kho*, lúc là *trả hàng*).
- Trình duyệt, báo có hàng, gửi chứng từ đi qua Zalo nên không truy được ai duyệt lúc nào. Sheet *Nhật ký phê duyệt* mới thêm
  30/11 còn ghi *nếu không dùng, xóa sheet này*.
- Không có sheet hay cột nào cho **hủy đơn** ngoài trạng thái *Hủy đơn* và câu *đổi số lượng về 0*.

---

## 6. Danh sách tính năng

Cột *ERP đã có*: **Có** = dùng được ngay; **Một phần** = có nền nhưng thiếu trường hoặc thiếu luồng; **Chưa** = chưa có gì. ERP
hiện chưa có chứng từ đơn thành phẩm gia công; *Một phần* chủ yếu là khuôn có sẵn ở Thu mua (đơn mua hàng có lần giao, hủy có lý
do, luồng duyệt, nhật ký thao tác, thông báo).

### 6.1 Nhóm A — Lên đơn và tiếp nhận

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-01 | Đơn đặt hàng thành phẩm | Kinh doanh lên đơn: thương hiệu, mã hàng (tên, tên pháp lý, ĐVT, quy cách tự lấy), số thùng, ngày cần hàng sẵn kho nơi gia công, nơi gia công mong muốn, vật tư khác, vật tư khách mang qua, yêu cầu khác, giá bán thấp nhất, loại đơn *Thường* / *Gấp*, loại hàng. | Yêu cầu đặt hàng TP; ĐIỀU PHỐI (tệp điều phối) | **Một phần** — khuôn đơn mua hàng của Thu mua (đầu đơn, dòng, đính kèm); chưa có đơn thành phẩm. | Cao |
| SX-DH-02 | Mã đơn tự cấp | Mã đơn thành phẩm, mã đơn xử lý lại, mã lệnh sản xuất theo quy tắc ngày 07/12; số thứ tự trong ngày; không gõ tay (mục 4.1). | Khai báo mã yêu cầu đặt hàng | **Một phần** — ERP tự cấp mã cho chứng từ Thu mua theo mẫu khác. | Cao |
| SX-DH-03 | Tiếp nhận và kiểm đơn | ĐP TP xác nhận đã nhận, trả về Kinh doanh bổ sung kèm lý do; đồng hồ 3 ngày cập nhật tiến độ đầu tiên. | QT4 bước 1.0 | **Một phần** — nút trả về có lý do của YCMH, ĐMH. | Cao |
| SX-DH-04 | Số lượng gửi nơi gia công | Bốn ô: Kinh doanh đặt, khuyến mãi bằng hàng, mẫu Lab (mặc định 2), dư phòng; tổng = số gửi; hiển thị chai / gói và thùng + lẻ (mục 4.2, tệp 11 §4.9). | ĐIỀU PHỐI (AR–AT); GỬI ĐƠN NCC | **Chưa** | Cao |
| SX-DH-05 | Chặn mã không đủ điều kiện khi lên đơn | Mã chưa duyệt, nhãn chưa được nơi gia công duyệt, tổ hợp chưa khảo sát đạt, mã tạm ngưng hoặc hết hạn pháp lý: chặn hoặc cảnh báo ngay ở bước Kinh doanh (tệp 11 SX-SP-15, 16, 48; mục 4.10). | ĐIỀU PHỐI (*Trạng thái NCC duyệt nhãn*, *Khảo sát VTBB*) | **Chưa** | Cao |
| SX-DH-06 | Nơi gia công đề xuất và thực tế | Gợi ý nơi gia công theo mã; ghi nơi thực tế; cảnh báo *SAI NCC* và mã ngoài nhóm sản phẩm nơi đó được phép làm. | ĐIỀU PHỐI (AA, AB); Thông tin NCC | **Chưa** | Trung bình |
| SX-DH-07 | Ngày cam kết cho Kinh doanh | Số ngày sản xuất theo nơi gia công và tổ hợp cấu thành; lịch làm việc và lịch nghỉ lễ từng nơi; gợi ý ngày sẵn kho sớm nhất khi lên đơn. | Data số ngày cập nhật cho KD; Lịch nghỉ lễ NCC | **Chưa** | Trung bình |

### 6.2 Nhóm B — Duyệt bảy bộ phận

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-08 | Luồng duyệt bảy khối | Mỗi đơn bảy khối (Pháp lý, Sự cố, ĐP NL/BTP, ĐP VTBB, QLDL, Giá vốn, QLSX), mỗi khối trạng thái chuẩn, người, ngày; đủ bảy thì tự ghi ngày đủ điều kiện; một khối không đạt thì báo lý do; sửa đơn thì khối liên quan duyệt lại (mục 4.3). | DUYỆT ĐƠN HÀNG; Tổng duyệt đơn hàng | **Một phần** — luồng duyệt nhiều bước của YCMH, ĐMH; chưa có duyệt song song theo bộ phận. | Cao |
| SX-DH-09 | Khối Pháp lý | Ngày sản xuất in trên bao bì, đơn vị sản xuất trên nhãn, công ty cấu thành, công ty nhận hóa đơn từ nơi gia công, dòng hóa đơn, rủi ro phải chấp nhận. | DUYỆT ĐƠN HÀNG (AD–AL) | **Chưa** | Cao |
| SX-DH-10 | Khối Sự cố | Sự cố liên quan của mã hoặc nơi gia công, số mẫu; khối này đưa vào điều kiện đủ (sổ đang bỏ sót). | DUYỆT ĐƠN HÀNG (AN–AQ) | **Chưa** | Trung bình |
| SX-DH-11 | Khối duyệt đủ vật tư | Kết quả ĐP NL/BTP và ĐP VTBB ghi vào đơn: ngày đủ nội bộ, thuế; mã BĐM nội bộ, thuế; cấu thành; ngày đủ vật tư = ngày muộn nhất. Phần kiểm tồn và ghi sổ là SX-KHO-14. | DUYỆT ĐƠN HÀNG (AS–BT); sổ VTBB ĐIỀU PHỐI | **Chưa** | Cao |
| SX-DH-12 | Khối QLDL | BĐM thành phẩm nội bộ và thuế đã chốt, mã số chính sách giá, *Hóa đơn lấy từ NCC*. | DUYỆT ĐƠN HÀNG (BV–BZ) | **Chưa** | Cao |
| SX-DH-13 | Khối Giá vốn | Giá TP tạm và giá đơn đã duyệt ghi vào đơn; biên âm thì chặn và trả Kinh doanh. Tính năng giá là SX-GV-24, 25. | DUYỆT ĐƠN HÀNG (CB–CD); tệp duyệt đơn giá vốn | **Chưa** | Cao |
| SX-DH-14 | QLSX duyệt cuối | Duyệt sau sáu khối; duyệt thêm thông tin đặt hàng khi lần đầu đặt với một nơi gia công. | DUYỆT ĐƠN HÀNG (CF–CH); QT4 bước 3.1 | **Một phần** — nút duyệt cuối của chứng từ Thu mua. | Cao |
| SX-DH-15 | Nhật ký phê duyệt của đơn | Mỗi lần trình, duyệt, trả, hủy, chiết khấu, phạt gắn đơn: ngày, loại, nội dung, số tiền, người đề xuất, người duyệt, kết quả. Thay cho trình qua Zalo. | Nhật ký phê duyệt (tệp QLDL) | **Một phần** — nhật ký thao tác và lịch sử phê duyệt chung. | Trung bình |

### 6.3 Nhóm C — Gửi đơn, lệnh sản xuất, tiến độ

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-16 | Phiếu gửi đơn nơi gia công | Sinh từ đơn đã duyệt: mã, tên pháp lý, công thức, màu BTP, quy cách, số thùng, số kể cả mẫu, ngày sẵn kho, cấu thành, mockup và đường dẫn vật tư; in hoặc xuất PDF; chặn gửi khi chưa đủ điều kiện gửi (mục 4.4). | GỬI ĐƠN NCC | **Một phần** — in đơn mua hàng. | Cao |
| SX-DH-17 | Lệnh sản xuất thành phẩm | QLDL lập từ BĐM thành phẩm đúng phiên bản; bung vật tư (SX-SP-42); số VTBB, BTP xuất nội bộ; ràng buộc ngày phiếu xuất. | LSX TP; Tổng hợp LSX TP; Phiếu in LSX | **Chưa** | Cao |
| SX-DH-18 | Trạng thái đơn và cờ việc chờ | Chín trạng thái và các cờ việc chờ theo mục 4.9; chuyển trạng thái tự động theo sự kiện (gửi đơn, có ngày hẹn, có hàng, nhận đủ, Lab đạt). | họp07.10; ĐIỀU PHỐI (*Trạng thái đơn*) | **Chưa** | Cao |
| SX-DH-19 | Cảnh báo hạn | 3 ngày cập nhật đầu, *LƯU Ý* / *TRỄ ĐƠN* khi chưa gửi đơn sau 3 / 5 ngày, hỏi tiến độ sau 2 ngày làm việc, ngày hẹn có hàng đã qua; thông báo người phụ trách. | ĐIỀU PHỐI (AF, AG); QT4 | **Một phần** — chuông thông báo dùng chung. | Trung bình |
| SX-DH-20 | Phân loại trễ | Sáu nhóm theo mục 4.5: chưa gán nơi gia công, nội bộ thiếu VTBB, nội bộ chưa đủ điều kiện, nơi gia công trễ hẹn, đúng / sớm hẹn, chưa xác định; số ngày lệch. | sổ VTBB ĐIỀU PHỐI (DA, DB) | **Chưa** | Trung bình |
| SX-DH-21 | Ngày hẹn và biến động kế hoạch | Ngày nơi gia công xác nhận đủ nguyên vật liệu, ngày dự kiến có hàng (giữ lịch sử mỗi lần đổi), diễn giải biến động. | ĐIỀU PHỐI (AJ, AK, AO) | **Chưa** | Trung bình |
| SX-DH-22 | Báo cáo tiến độ hằng ngày | Danh sách tự sinh: hàng sẵn kho, hàng chờ nhận hóa đơn, hàng đã có lịch sản xuất, đơn trễ; gửi trước 16h30. | QT4 bước 3.2; mẫu báo cáo tiến độ | **Chưa** | Trung bình |

### 6.4 Nhóm D — Có hàng, nhận hàng, Lab

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-23 | Ghi có hàng theo lần | Mỗi lần: ngày sẵn kho tại nơi gia công, số thành phẩm, số mẫu, số dư; không giới hạn số lần; sinh xuất thực tế ở Kho (SX-KHO-18) và nhập thành phẩm tại kho nơi gia công (SX-KHO-13); kết luận chưa hết / đủ / vượt theo dung sai (mục 4.2, 4.6). | ĐIỀU PHỐI (AE, AU–AZ); NHẬP-XUẤT TP; XK SX VTBB | **Một phần** — lần giao của đơn mua hàng (nhận theo lần). | Cao |
| SX-DH-24 | Xử lý thiếu, dư | Số khác đơn: hỏi Kinh doanh; thiếu thì làm tiếp hoặc hủy phần còn (SX-DH-30); dư thì Kinh doanh nhận hoặc chuyển XLSC. | QT4 bước 4.1 | **Chưa** | Trung bình |
| SX-DH-25 | Đề nghị nhập kho thành phẩm và hóa đơn | Lập từ lần có hàng: số mới, số mẫu, cấu thành nội bộ và thuế; gửi QLDL; cờ *chưa lấy hóa đơn* đến khi QLDL ghi số hóa đơn. | P.NHẬP KHO TP; QT4 bước 4.1, 4.2 | **Chưa** | Cao |
| SX-DH-26 | Lịch nhận hàng và danh sách nhận | Danh sách hàng cần nhận theo nơi gia công, tài xế, biển số, giờ nhận; số thùng và lẻ; gửi Kho và nơi gia công; Kho ký nhận. KCS ở tệp 12 §3.8. | DS NHẬN HÀNG; BC GỬI KHO | **Chưa** | Trung bình |
| SX-DH-27 | Mẫu Lab của đơn | Đề nghị xuất mẫu (QLSX duyệt), ngày gửi, ngày Lab phản hồi, kết quả (ngoại dạng, màu, trọng lượng, thể tích, hàm lượng); hạn trả; không đạt thì mở sự cố. | ĐIỀU PHỐI (AL–AN); QT4 bước 6.0 | **Chưa** | Trung bình |
| SX-DH-28 | Hoàn thành đơn | Điều kiện: nhận đủ (hoặc đã hủy phần còn), Lab đạt, có hóa đơn; khóa sửa; dòng xuất vật tư ở Kho chuyển từ *Xuất tạm* sang *Xuất sản xuất*. | QT4 bước 6.0, 7.0 | **Một phần** — nút Hoàn thành của đơn mua hàng. | Cao |

### 6.5 Nhóm E — Hủy, xử lý lại, tạm ngưng

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-29 | Hủy đơn | Hai nhánh chưa gửi / đã gửi (nơi gia công chấp nhận / không), QLSX duyệt, tổng hợp hiện trạng VTBB, NL / BTP, BĐM, lệnh sản xuất; ghi chi phí cho bộ phận yêu cầu hủy; hoàn giữ hàng (SX-KHO-20); giữ đơn, không xóa (mục 4.7). | QT4 phần B; XK SX BTP (*đổi số lượng về 0*) | **Một phần** — hủy đơn mua hàng có lý do. | Cao |
| SX-DH-30 | Hủy một phần, giảm số lượng | Giảm số gửi nơi gia công về số đã làm; phần giữ còn lại hoàn về kho; cùng luồng duyệt. | QT4 bước 4.1 | **Chưa** | Trung bình |
| SX-DH-31 | Đơn xử lý lại | Từ yêu cầu của XLSC (tệp 15 SX-SC-18); hai khối cần xử lý / sau xử lý; đủ bảy khối duyệt; trạng thái, hạn, tỷ lệ thu hồi; gắn với đơn thường đang chạy; trả kết quả cho Sự cố (mục 4.8). | YÊU CẦU XỬ LÝ LẠI (tệp điều phối, QLDL, giá vốn, sổ VTBB, sổ sự cố) | **Chưa** | Trung bình — đi cùng phần Sự cố |
| SX-DH-32 | Tạm ngưng đơn | Tạm ngưng và tiếp tục có lý do, người duyệt; cờ vật tư gắn đơn tạm ngưng; hạn hoàn giữ (mục 4.10). | họp07.10 (*Tạm ngưng*) | **Một phần** — tạm ngưng dòng của đơn mua hàng. | Trung bình |
| SX-DH-33 | Theo dõi đơn lùi ngày sản xuất | Đơn đổi ngày sản xuất in trên nhãn so với ngày thật: lịch sử từng lần lùi, lý do, người duyệt, để bảo đảm pháp lý. | THEO DÕI ĐƠN HÀNG LÙI DATE (sổ sự cố, chưa có cột) | **Chưa** | Thấp — chờ phòng mô tả |

### 6.6 Nhóm F — Báo cáo

| Mã | Tính năng | Mô tả ngắn | Sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-DH-34 | Bảng theo dõi đơn | Mọi đơn chưa xong: các lớp số lượng (mục 3.3), khối đang chờ, trạng thái, phân loại trễ, ngày hẹn; lọc theo nơi gia công, thương hiệu, người phụ trách, tháng, quý; ô tổng theo bộ lọc. | ĐIỀU PHỐI; Tổng hợp đơn hàng | **Một phần** — màn tiến độ đơn mua hàng. | Cao |
| SX-DH-35 | Báo cáo điều phối tháng và năm | Số đơn theo nơi gia công × tháng đặt, sản lượng, % đơn gấp, % dư / thiếu theo dung sai (theo tháng đặt); số ngày lệch, % trễ (theo tháng làm xong); theo quý, so năm trước. | BC ĐP thành phẩm (DASHBOARD, BÁO CÁO) | **Chưa** | Trung bình |
| SX-DH-36 | Đơn chờ theo nơi gia công | Đơn còn chạy của một nơi gia công (không gồm ngày cam kết giao), cấp cho đánh giá định kỳ và đánh giá ngưng hợp tác nơi gia công. | Chi tiết đơn hàng theo từng NCC | **Chưa** | Thấp — đi cùng phần NCC GC |
| SX-DH-37 | Đơn của một mã và một thương hiệu | Lịch sử đơn theo mã hàng (cấp cho Sản phẩm: đơn đầu tiên phát sinh BĐM, kết quả Lab) và theo thương hiệu (cho Kinh doanh). | Tổng hợp đơn hàng (Tháng, Năm, Quý) | **Chưa** | Thấp |

Tổng cộng **37 tính năng**: 7 (A) + 8 (B) + 7 (C) + 6 (D) + 5 (E) + 4 (F). Theo mức ưu tiên: **19 Cao**, **15 Trung bình**, **3
Thấp**. ERP đã có: 0 có trọn, 13 có một phần, 24 chưa.

---

## 7. Chi tiết các tính năng chính

Quy ước như tệp 11: *Đầu vào* là thứ người dùng nhập hoặc hệ thống lấy từ chỗ khác; *Đầu ra* là thứ tính năng tạo ra.

**SX-DH-01 Đơn đặt hàng thành phẩm**
- Đầu vào: thương hiệu, mã hàng, số thùng (hoặc số chai / gói), ngày cần hàng sẵn kho nơi gia công, nơi gia công mong muốn, loại
  đơn, loại hàng, vật tư khác, vật tư khách mang qua, yêu cầu khác, giá bán thấp nhất theo chính sách bán hàng, mã khảo sát VTBB
  nếu có.
- Đầu ra: đơn ở *Nháp*; gửi thì sang *Chờ duyệt*, mở bảy khối.
- Quy tắc: tên hàng, tên pháp lý, ĐVT, quy cách thùng, mã BĐM BTP Kinh doanh tự lấy từ hồ sơ mã (không gõ lại); một đơn một mã.
  Kinh doanh chỉ thấy thương hiệu mình được giao.
- Liên kết: SX-DH-04, 05, 08; tệp 11 hồ sơ hàng hóa.

**SX-DH-04 Số lượng gửi nơi gia công**
- Đầu vào: số Kinh doanh đặt, khuyến mãi bằng hàng (theo hợp đồng nơi gia công), mẫu Lab, dư phòng.
- Đầu ra: số gửi nơi gia công (chai / gói), số thùng + lẻ; số vật tư cần theo BĐM (cấp cho Kho).
- Quy tắc: công thức tệp 11 §4.9; mẫu Lab mặc định 2 đơn vị nhỏ nhất; dư phòng cố định hay theo % chờ vòng 3. Sửa số sau khi đã
  duyệt thì khối ĐP NL/BTP, ĐP VTBB, Giá vốn duyệt lại.
- Bẫy trên sổ: sheet xử lý lại cộng cứng +2; ba sổ dùng bốn công thức khác nhau.
- Liên kết: SX-KHO-15, 16; SX-SP-42.

**SX-DH-08 Luồng duyệt bảy khối**
- Đầu vào: đơn ở *Chờ duyệt*; kết quả từng khối (SX-DH-09 đến 14).
- Đầu ra: trạng thái từng khối, ngày đủ điều kiện nội bộ, danh sách đơn chờ của từng bộ phận.
- Quy tắc: sáu khối đầu chạy song song; QLSX duyệt cuối khi sáu khối đạt. Khối không đạt thì đơn về Kinh doanh kèm lý do của
  khối đó. Sửa đơn đã duyệt thì các khối liên quan về *Chờ duyệt* (bảng ánh xạ trường → khối là câu hỏi 6). Mỗi chuyển trạng
  thái ghi nhật ký (SX-DH-15).
- Bẫy trên sổ: công thức đủ điều kiện kiểm 6 điều kiện (thiếu Sự cố) và dùng ba chữ khác nhau cho *đạt*.
- Liên kết: SX-KHO-14 (khối vật tư), SX-GV-24 (khối giá).

**SX-DH-11 Khối duyệt đủ vật tư**
- Đầu vào: đơn, BĐM thành phẩm, tồn kho (từ phần Kho).
- Đầu ra: trên đơn: ngày đủ NL / BTP và VTBB (nội bộ, thuế), mã BĐM, cấu thành, trạng thái khối; ngày đủ vật tư.
- Quy tắc: Kho quyết định đủ hay thiếu và giữ hàng (SX-KHO-14, 17); đơn chỉ nhận kết quả. Ngày đủ vật tư = ngày muộn nhất của hai
  phần; thiếu một phần thì *Chưa đủ*.
- Liên kết: tệp 12 §3.4, §3.5, SX-KHO-14, 17.

**SX-DH-17 Lệnh sản xuất thành phẩm**
- Đầu vào: đơn đủ điều kiện, BĐM thành phẩm nội bộ và thuế đúng phiên bản, số gửi nơi gia công.
- Đầu ra: lệnh mã `LSX_<mã đơn>_<số thứ tự>`; danh sách NL, BTP, VTBB, phí theo bên cung ứng (bung từ BĐM); số VTBB, BTP xuất
  nội bộ; liên kết phiếu xuất.
- Quy tắc: một đơn có thể nhiều lệnh (số thứ tự); lệnh giữ mã phiên bản BĐM, đổi BĐM sau đó không đổi lệnh cũ; phiếu xuất vật tư
  có ngày không sau ngày lệnh; ghi *mã đơn đầu tiên phát sinh BĐM* về hồ sơ BĐM.
- Bẫy trên sổ: phiếu in lệnh và phiếu xuất kho thành phẩm có cột *Số lượng* đang chứa công thức chuỗi ngày.
- Liên kết: SX-SP-34, 42; SX-KHO-15, 16.

**SX-DH-23 Ghi có hàng theo lần**
- Đầu vào: đơn đang sản xuất; mỗi lần: ngày sẵn kho tại nơi gia công, số thành phẩm, số mẫu, số dư, mã lô, ngày sản xuất; ảnh
  hoặc tin báo của nơi gia công.
- Đầu ra: dòng lần có hàng; xuất thực tế VTBB, BTP của lần đó (Kho); nhập thành phẩm tại kho nơi gia công; số đã làm, số còn lại;
  kết luận chưa hết / đủ / vượt.
- Quy tắc: số còn lại = số gửi − số đã làm (không âm); số đã làm chỉ cộng các lần có hàng, mẫu và dư cột riêng; không giới hạn số
  lần. Nơi gia công chỉ báo có hàng mà không kèm số thì ĐP TP nhập số khi có danh sách nhận.
- Bẫy trên sổ: số thực sản xuất đếm thừa; số còn lại ngược dấu; mã trạng thái giao dịch lệch giữa các sheet.
- Liên kết: SX-KHO-13, 18; SX-DH-24, 25.

**SX-DH-29 Hủy đơn**
- Đầu vào: yêu cầu hủy của bộ phận đặt hàng (lý do); hiện trạng đơn (đã gửi nơi gia công chưa, số đã làm); kết quả xử lý của ĐP
  VTBB, ĐP NL/BTP, QLDL; phản hồi của nơi gia công.
- Đầu ra: đơn *Đã hủy* hoặc *Chờ quyết định* (nơi gia công không chấp nhận); giữ hàng hoàn về; dòng chi phí hủy đơn cho bộ phận
  yêu cầu; nhật ký duyệt.
- Quy tắc: QLSX duyệt; vật tư lỗi hoặc vấn đề pháp lý thì chuyển sang Sự cố (tệp 15 SX-SC-13) thay vì hủy; đơn đã có lần có hàng thì chỉ hủy phần
  còn lại (SX-DH-30); không xóa đơn.
- Liên kết: SX-KHO-20; SX-GV-36; Sự cố.

**SX-DH-31 Đơn xử lý lại**
- Đầu vào: yêu cầu xử lý lại từ Sự cố (mã yêu cầu, đơn gốc, số cần xử lý, nơi gia công chỉ định); khối sau xử lý (mã sau xử lý,
  BĐM, số thùng, ngày sẵn kho, ngày sản xuất trên nhãn).
- Đầu ra: đơn loại *xử lý lại* có mã riêng; kết quả trả Sự cố: số sử dụng được, số tiêu hủy, tỷ lệ thu hồi, ngày hoàn thành.
- Quy tắc: đủ bảy khối duyệt; gắn (không gộp số) với đơn thường cùng mã, cùng nơi gia công đang chạy; trạng thái và hạn theo mục
  4.8.
- Liên kết: tệp 15 SX-SC-18 (yêu cầu xử lý lại, §4.6); SX-KHO-26 (kho lỗi, mã yêu cầu xử lý lại); SX-GV-36.

---

## 8. Dữ liệu chính

Tên bảng là **đề xuất** để dễ hình dung. Trạng thái dùng số nguyên nhỏ kèm bảng mã.

| Thực thể | Trường chính | Ghi chú |
|---|---|---|
| Đơn thành phẩm | mã đơn, loại đơn (thường / xử lý lại), loại hàng, ưu tiên (thường / gấp), ngày đơn, thương hiệu, bộ phận đặt, người đặt, mã hàng, phiên bản BĐM thành phẩm, quy cách thùng, số Kinh doanh đặt, khuyến mãi bằng hàng, mẫu Lab, dư phòng, số gửi nơi gia công, ngày cần hàng sẵn kho, nơi gia công đề xuất, nơi gia công thực tế, vật tư khác, vật tư khách mang qua, yêu cầu khác, giá bán thấp nhất, trạng thái, cờ việc chờ, ngày đủ điều kiện, ngày gửi đơn, ngày nơi gia công xác nhận đủ nguyên vật liệu, ngày dự kiến có hàng, người phụ trách ĐP TP | Một đơn một mã hàng |
| Khối duyệt của đơn | đơn, bộ phận (bảy giá trị), trạng thái, người duyệt, ngày duyệt, lý do, trường riêng của khối (dạng cột riêng cho từng khối hoặc bảng con) | Bảy dòng mỗi đơn |
| Kết quả pháp lý của đơn | đơn, ngày sản xuất in bao bì, đơn vị sản xuất trên nhãn, công ty cấu thành, công ty nhận hóa đơn, dòng hóa đơn, rủi ro chấp nhận | Thuộc khối Pháp lý |
| Kết quả vật tư của đơn | đơn, loại (NL / BTP, VTBB), ngày đủ nội bộ, ngày đủ thuế, mã BĐM nội bộ, mã BĐM thuế, cấu thành nội bộ, cấu thành thuế | Ghi từ SX-KHO-14 |
| Lệnh sản xuất | mã lệnh, đơn, BĐM thành phẩm (phiên bản), ngày lệnh, dòng bung (mã, bên cung ứng, số lượng), số hóa đơn | |
| Lần có hàng | đơn, số thứ tự lần, ngày sẵn kho tại nơi gia công, số thành phẩm, số mẫu, số dư, mã lô, ngày sản xuất, nguồn tin, người ghi | Sinh giao dịch Kho |
| Lịch sử ngày hẹn | đơn, ngày hẹn cũ, ngày hẹn mới, lý do, người ghi | Cho phân loại trễ và biến động kế hoạch |
| Mẫu Lab của đơn | đơn, lần có hàng, đề nghị xuất mẫu, ngày gửi, ngày phản hồi, kết quả từng chỉ tiêu, kết luận | |
| Yêu cầu hủy | đơn, bộ phận yêu cầu, lý do, nhánh (chưa gửi / đã gửi), phản hồi nơi gia công, số đã làm, hiện trạng vật tư, chi phí, người duyệt, kết quả | Hủy một phần dùng chung |
| Yêu cầu xử lý lại | mã yêu cầu (từ Sự cố), đơn gốc, mã cần xử lý, số cần xử lý, mã sau xử lý, số dự kiến sau xử lý, đơn xử lý lại sinh ra, số sử dụng được, số tiêu hủy | Dùng chung với phần Sự cố |
| Nhật ký phê duyệt đơn | đơn hoặc lệnh, loại, nội dung, số tiền, người đề xuất, người duyệt, kết quả, ngày | Một dòng mỗi lần, không sửa |
| Lịch làm việc nơi gia công | nơi gia công, giờ làm, thời gian báo trước khi nhận hàng, ngày nghỉ | Dùng chung với phần NCC GC |

**Đã có trên ERP, xem dùng lại:** khuôn đơn mua hàng (đầu đơn, dòng, lần giao, hủy có lý do, hoàn thành, mở lại, in), luồng duyệt
và lịch sử phê duyệt, nhật ký thao tác, thông báo chuông, phân quyền theo phạm vi phòng ban. Đơn thành phẩm là **chứng từ mới**,
không đặt vào bảng đơn mua hàng: hai thứ khác chủ thể (DEGO mua hàng / DEGO đặt gia công), khác luồng duyệt và khác chỗ ghi kho.

---

## 9. Liên kết với phần khác

| Phần | Đơn hàng cấp gì | Đơn hàng nhận gì |
|---|---|---|
| **Sản phẩm (SX-SP)** | Mã đơn đầu tiên phát sinh BĐM; yêu cầu lập BĐM khi có đơn mã mới; kết quả Lab của đơn | Hồ sơ hàng hóa, quy cách thùng, BĐM thành phẩm đúng phiên bản, dòng công thức gửi nơi gia công, cấu thành, hàm bung BĐM, trạng thái duyệt nhãn, cảnh báo mã chưa đủ điều kiện |
| **Kho (SX-KHO)** | Đơn (mã, nơi gia công, mã hàng, số Kinh doanh đặt, số gửi, ngày cần hàng), số thành phẩm từng lần có hàng, lệnh hủy, lệnh sản xuất | Kết quả duyệt đủ VTBB và NL / BTP, số vật tư đã dùng, phiếu xuất, tồn thành phẩm tại nơi gia công, kết quả KCS |
| **Giá (SX-GV)** | Đơn, số lượng, nơi gia công, lệnh sản xuất, *Hóa đơn lấy từ NCC*; yêu cầu hủy (để tính chi phí) | Giá TP tạm, phiếu duyệt giá, mã số chính sách giá, kết quả khối Giá vốn |
| **Sự cố (SX-SC, [`15`](../chuc-nang/15-su-co.md))** | Đơn gặp sự cố, mẫu Lab không đạt, hàng dư không nhận, đơn không hủy được; kết quả đơn xử lý lại | Yêu cầu xử lý lại, sự cố liên quan của mã, kết quả khối Sự cố |
| **NCC gia công (SX-NCC)** | Đơn chờ theo nơi gia công, số ngày lệch hẹn, tỷ lệ dư / thiếu | Nhóm sản phẩm được phép làm, cờ bắt buộc đủ vật tư, lịch làm việc, lịch nghỉ, hợp đồng, khuyến mãi bằng hàng |
| **Pháp lý (SX-PL)** | — | Đơn vị trên nhãn, công ty cấu thành, dòng hóa đơn, hạn pháp lý của mã |
| **Công nợ (SX-CN)** | Lần có hàng, số hóa đơn nơi gia công, *Hóa đơn lấy từ NCC*, chi phí hủy đơn | — |
| **Thu mua** | Nhu cầu mua NL / BTP / VTBB khi kho thiếu (qua ĐP VTBB, ĐP NL/BTP) | Ngày hàng về của đơn mua |
| **Kế toán (Misa)** | Đề nghị nhập kho thành phẩm, xuất mẫu | Xác nhận đã nhập |

---

## 10. Câu hỏi cần phòng Sản xuất chốt

Các câu dưới đây **chưa có** trong bộ câu hỏi vòng 2 và vòng 3 (đã đối chiếu `cau-hoi/04` và `cau-hoi/05`). Câu đã có thì chỉ
trỏ ở cuối mục. Nguồn của từng điểm ở mục 4 và phụ lục.

1. **Trạng thái đơn:** 19 trạng thái trên sheet họp07.10 có còn dùng hết không; 12 trạng thái chưa có ý nghĩa (Bỏ, Hàng sẵn kho,
   Chờ phương án, Thành phẩm dở dang...) nghĩa là gì; bảng gom chín trạng thái ở mục 4.9 có đúng không. Sheet này nằm ở bản cũ
   của tệp điều phối; bản mới có bảng trạng thái khác không.
2. **Bảy hay sáu bộ phận:** công thức đủ điều kiện bỏ qua khối Sự cố. Khối Sự cố có bắt buộc duyệt mọi đơn không, hay chỉ khi mã
   hoặc nơi gia công có sự cố liên quan.
3. **Duyệt tuần tự hay song song:** ba nơi ghi ba thứ tự bộ phận khác nhau. Có bộ phận nào phải chờ bộ phận khác không (ví dụ Giá
   vốn chờ BĐM của ĐP NL/BTP, ĐP VTBB), hay chỉ QLSX đi cuối.
4. **Khối không đạt:** khi một bộ phận không duyệt thì đơn về đâu, ai sửa, các khối đã duyệt có phải duyệt lại không.
5. **Mã đơn:** quy tắc `TP` + ngày + số thứ tự ngày 07/12 đã dùng chính thức chưa (tệp điều phối còn ghi *xem lại*); mã lệnh
   `LSX_TP...` có chứa viết tắt thương hiệu không; mã đơn xử lý lại sinh theo quy tắc `YC` hay lấy mã yêu cầu của sổ sự cố.
6. **Sửa đơn sau khi đã duyệt:** đổi số lượng, ngày cần hàng, nơi gia công, mã hàng thì những bộ phận nào phải duyệt lại.
7. **Số lần có hàng:** sổ giới hạn 3 lần; thực tế có đơn nào quá 3 lần không. Nơi gia công chỉ báo có hàng mà không kèm số thì
   ai đếm, đếm lúc nào.
8. **Dung sai thiếu / dư:** báo cáo điều phối dùng một tham số dung sai; con số đang dùng là bao nhiêu, có khác theo nơi gia công
   hay theo nhóm hàng không.
9. **Tạm ngưng đơn:** ai được tạm ngưng, vật tư đang giữ cho đơn tạm ngưng giữ bao lâu thì trả về kho (điểm D-T8).
10. **Duyệt hủy:** ngoài QLSX có cần bộ phận đặt hàng hoặc Giá vốn ký không; hủy sau khi nơi gia công đã làm một phần thì số đã
    làm xử lý thế nào (Kinh doanh buộc nhận, chuyển sự cố, hay bán lại).
11. **Đơn xử lý lại gộp với đơn thường:** *gộp được thì gộp* nghĩa là gộp số lượng vào một đơn hay chỉ gửi nơi gia công cùng lúc;
    chi phí xử lý lại và kết quả sự cố tách thế nào.
12. **Số +2 trên sheet xử lý lại** (số thùng × quy cách + 2) là mẫu Lab hay dư phòng.
13. **Đơn lùi ngày sản xuất:** sheet *Theo dõi đơn hàng lùi date* chưa có cột; trường hợp nào được lùi, ai duyệt, cần ghi gì.
14. **Hai lớp ngày:** *ngày yêu cầu sẵn kho nơi gia công* (Kinh doanh ghi), *ngày nơi gia công xác nhận đủ nguyên vật liệu*,
    *ngày dự kiến có hàng*: ngày nào dùng để tính đơn trễ khi báo Kinh doanh.
15. **Hạn 3 / 5 ngày gửi đơn** đếm ngày lịch hay ngày làm việc; tính từ ngày đơn hay từ ngày đủ điều kiện (điểm B-32).
16. **Mã trạng thái giao dịch nhập xuất thành phẩm** ở ba sheet đánh số khác nhau (*5* lúc là chuyển kho, lúc là trả hàng); bộ nào
    là chuẩn.
17. **Đơn vị theo dõi:** báo cáo điều phối tính theo thùng, sổ điều phối tính theo chai / gói; báo cáo chính thức dùng đơn vị nào.
18. **Loại hàng *Đổi trả*** có trong công thức giá nhưng không có trong danh sách loại hàng: đơn đổi trả là gì, có đi luồng đơn
    không.
19. **Bốn cổng gửi đơn** (mục 12.2): tệp đang chạy chỉ cần VTBB, QLSX, Pháp lý, Giá vốn. *Kiểm tồn NL/BTP*, *Trạng thái VTBB*
    có cần thành điều kiện chặn gửi đơn không; khối Sự cố và khối QLDL của quy trình số 4 còn dùng không.
20. **Lệnh sản xuất** (mục 12.3): bản lệnh cũ đã bỏ, bản trong tệp BĐM thành phẩm còn là khung. Hiện nay đơn gửi nơi gia công có
    lập lệnh sản xuất không; nếu không thì tờ *Đơn đặt hàng sản xuất* có cần số lệnh riêng không, hay dùng luôn mã đơn; mã
    `LSX_` theo quy tắc ngày 07/12 dùng cho chứng từ nào.
21. **Đơn đặt nhà máy DEGO** (Cần Thơ, Đồng Tháp; mục 12.7): có qua đủ bốn cổng và nhận tờ *Đơn đặt hàng sản xuất* như nơi gia
    công bên ngoài không.

Câu 19 đến 21 đã đưa vào vòng 3 ([`cau-hoi/05`](../chuc-nang/cau-hoi/05-cau-hoi-vong-3.md) câu 7.1 đến 7.4), cùng ba câu về dòng công thức
và bên cung ứng (câu 3.12 đến 3.14).

Câu đã có ở vòng 2, vòng 3, không hỏi lại: cách chọn BĐM thành phẩm khi có nhiều bản (vòng 2 câu 4.3), xuất vật tư theo đơn và
ba bộ trạng thái (vòng 2 câu 8.1 đến 8.5), chi phí đơn hủy giữa chừng (vòng 3 câu 1.11), giá vốn hàng xử lý lại (vòng 3 câu 1.12),
ba ô ký phiếu duyệt giá và giá tạm so giá duyệt (vòng 3 câu 2.1, 2.2), ô *Hóa đơn lấy từ NCC* (vòng 3 câu 2.5), đơn vị trên nhãn
theo mã hay theo đơn (vòng 3 câu 3.8), báo cáo đơn trễ do nội bộ hay nơi gia công (vòng 3 câu 5.2), thứ tự làm phần Đơn hàng
(tệp 03 câu 5.1).

## 11. Phase gợi ý

Phần Đơn hàng là **phase 5** của lộ trình, cần phase 3 (BĐM đủ, phiên bản) và phase 4 (xuất theo đơn, giữ hàng, trừ theo lần).
Kho chỉ tự trừ theo đơn khi tồn đầu kỳ đã khớp (lộ trình mục 2.2). Thứ tự trong phần:

| Bước | Tính năng | Lý do |
|---|---|---|
| 1 | SX-DH-01, 02, 03, 04, 05, 18 | Có đơn, mã, số lượng, trạng thái |
| 2 | SX-DH-08 đến 15 | Bảy khối duyệt; khối vật tư và khối giá nối SX-KHO-14, SX-GV-24 |
| 3 | SX-DH-16, 17, 19, 21 | Gửi đơn, lệnh sản xuất, hạn |
| 4 | SX-DH-23, 25, 28, 29, 34 | Có hàng theo lần (Kho tự trừ), nhập kho, hoàn thành, hủy, bảng theo dõi: đủ để *một đơn đi trọn* |
| 5 | SX-DH-20, 22, 24, 26, 27, 30, 32 | Phân loại trễ, báo cáo ngày, thiếu dư, nhận hàng, Lab, hủy một phần, tạm ngưng |
| sau | SX-DH-06, 07, 31, 33, 35, 36, 37 | SX-DH-31 đi cùng phần Sự cố; SX-DH-36 cùng phần NCC GC; báo cáo tháng năm khi có dữ liệu |

## 12. Đối chiếu với tệp đang chạy thật (chép ngày 08/12/2026)

Ba tệp Google Sheets **đang dùng thật**, khác bộ tệp mô phỏng ở mục 1: *SX - Điều phối thành phẩm* (45 sheet), *Yêu cầu đặt
hàng TP* của từng thương hiệu (IDA, ABA, Dr Xanh, KHNB cùng một khuôn) và *Quản lý nhãn mác IDA GROUP*. Tệp có dữ liệu thật
(khách hàng, giá bán) nên **không đưa vào repo**; mục này chỉ ghi cấu trúc, công thức và số đếm. Mục này **đè lên thân tài
liệu** ở những chỗ khác nhau.

### 12.1 Một đơn đi qua những sheet nào

| Bước | Tệp › sheet | Ai ghi | Ghi gì |
|---|---|---|---|
| Lên đơn | Yêu cầu đặt hàng TP › *PYC TP TỪ 18.08.25* | KD | Khoảng 12 ô: nơi gia công đề xuất, mã đơn, ngày, mã hàng, công thức, số TP gồm khuyến mãi, ngày cần sẵn kho, vật tư khác, NVL khách mang qua, khách hàng, giá bán, ngày dự kiến thu tiền và ra hết hàng. Phần còn lại kéo về bằng IMPORTRANGE |
| Gom đơn | Điều phối › *TỔNG PYC* | tự động | Gom đơn mọi thương hiệu; thêm dòng công thức gửi nơi gia công, ngày gửi đơn |
| Pháp lý | Điều phối › *PHÁP LÝ* | Pháp lý | Mỗi đơn một dòng: luồng hóa đơn, giấy đăng ký, hợp quy, cấu thành thuế của TP / NL / VTBB / gia công phối trộn / đóng gói, duyệt, lùi ngày, hạn giấy tờ, trạng thái duyệt VTBB và BTP |
| Điều phối | Điều phối › *ĐIỀU PHỐI* | ĐP TP và bốn cổng | Một dòng một đơn đang chạy, khoảng 124 cột có nội dung (trang tính mở tới 265 cột): kế hoạch sản xuất, lần có hàng, kế hoạch nhận hàng, bốn cổng duyệt, cấu thành, thông tin gửi nơi gia công, tồn BTP, tồn VTBB, mười cột cảnh báo |
| Gửi đơn | Điều phối › *GỬI ĐƠN NCC* (tiêu đề **ĐƠN ĐẶT HÀNG SẢN XUẤT**; có bản riêng cho một nơi gia công) | ĐP TP | Tờ gửi nơi gia công, công thức lấy từ ĐIỀU PHỐI (mục 12.3) |
| Nhận hàng | Điều phối › *DS NHẬN HÀNG* | ĐP TP | Danh sách theo chuyến xe (ngày, tài xế, biển số, tải trọng); mỗi dòng mã đơn, số thùng, số TP, mẫu |
| Báo cáo ngày | Điều phối › *BÁO CÁO KHO* | tự động | Tiến độ sản xuất hằng ngày: đơn, nơi gia công, ngày cần, trạng thái, hàng sẵn kho tại nơi gia công |
| Đóng đơn | Điều phối › *HOÀN THÀNH* | ĐP TP | Dòng đơn xong, hủy, tạm ngưng dời từ ĐIỀU PHỐI sang, cùng khuôn (có nội dung tới khoảng cột 238) |
| Trả về KD | Yêu cầu đặt hàng TP › khối *Báo cáo kế hoạch sản xuất*, *Báo cáo nhận hàng*, *Báo cáo sự cố* | tự động | KD xem trạng thái, lần có hàng, nhận hàng của đơn mình |

Mã hàng, pháp lý, quy cách và định mức VTBB (chai, nắp, nhãn / túi, NDT, hộp, thùng, VTBB khác 1–3, nhà máy đóng hàng) lấy từ
tệp *Quản lý nhãn mác* (sheet *DANH SÁCH TỔNG*, *Bang chi tiet dinh muc*), xem tệp 11.

Số đếm ngày chép: ĐIỀU PHỐI có 97 đơn đang chạy; HOÀN THÀNH khoảng 2.800 đơn (khoảng 2.360 *Hoàn thành*, 254 *Hủy đơn*, 64
*Tạm ngưng*). Tệp KD từ năm 2023: IDA khoảng 950 đơn, ABA khoảng 1.920, Dr Xanh 49, KHNB 24.

### 12.2 Bốn cổng, không phải bảy khối

Ô *Đủ điều kiện gửi đơn NCC* là công thức, đạt khi đủ bốn ô: **VTBB** *Duyệt*, **QLSX** *Duyệt*, **Pháp lý** *Duyệt*,
**Giá vốn** *Đã xử lí giá*. Mỗi cổng có ngày duyệt và ghi chú.

- *Kiểm tồn NL/BTP*, *Trạng thái VTBB*, *Lab kiểm mẫu* chỉ là cột thông tin, **không chặn** gửi đơn.
- Không có khối Sự cố, không có khối QLDL riêng.
- QLSX **không duyệt cuối**: ở đơn mẫu (mục 12.4) VTBB và QLSX duyệt cùng ngày, Pháp lý duyệt sau.
- 97 đơn đang chạy: 84 đủ điều kiện, 10 không đủ, 3 trống.

Ảnh hưởng: mục 3.4, 4.3 và SX-DH-08 đến 14 thiết kế lại thành **bốn cổng song song**; khối vật tư NL / BTP và khối Sự cố để
thành **cảnh báo** trên đơn cho tới khi phòng trả lời câu hỏi 19. Bảy khối ở thân lấy từ quy trình số 4 và tệp mô phỏng.

### 12.3 Lệnh sản xuất thành phẩm

Chưa có chứng từ lệnh sản xuất thành phẩm nào đang chạy:

- Tệp *2.1.2 SX - Lập lệnh sản xuất* (sheet *LSX NTV*, chỉ phục vụ một nơi gia công) đã ghi **Bỏ** ở mục lục *13. LINK DRIVE*
  của tệp quy trình, chuyển sang Drive ĐP NL/BTP. Lệnh ở đó là lệnh phối ruột (BTP).
- Sheet *LSX TP*, *Tổng hợp LSX TP*, *Phiếu in LSX* của tệp *4. BĐM thành phẩm* lấy số từ nhóm sheet 1.x đã bỏ, nên còn là khung.
- Không đơn thật nào mang mã `LSX_`. Cột *Lệnh* ở tệp KD ghi *Đủ / Không đủ điều kiện nhận hàng*, tức lệnh nhận hàng.

Vai lệnh sản xuất đang do **dòng ĐIỀU PHỐI qua đủ bốn cổng** cộng tờ **ĐƠN ĐẶT HÀNG SẢN XUẤT** gửi nơi gia công đảm nhận. Tờ
gồm: mã đơn, mã hàng, pháp lý, công thức, màu BTP, ĐVT, quy cách thùng, số thùng, số TP, ngày cần sẵn kho, số TP gồm mẫu, ghi
chú gửi nơi gia công (dòng công thức), yêu cầu xuất mẫu, cấu thành gửi nơi gia công và thuế, chai / nắp / nhãn / NDT / thùng cụ
thể, cấu thành nội bộ, đơn vị tiếp nhận hóa đơn. Ba mẫu phiếu *Phiếu duyệt đơn hàng sản xuất*, *Phiếu theo dõi yêu cầu thành
phẩm*, *Bảng định mức BTP, VTBB* (sheet BDM TP) có trong tệp nhưng gần như bỏ trống.

Đề xuất cho ERP: **lệnh sản xuất thành phẩm là bản in Đơn đặt hàng sản xuất**, sinh từ đơn đã qua bốn cổng, giữ phiên bản BĐM
lúc in; SX-DH-16 và SX-DH-17 gộp làm một. Mục 3.6, quy tắc `LSX_` ở mục 4.1 và SX-DH-17 giữ nguyên tới khi phòng trả lời câu
hỏi 20.

### 12.4 Đơn mẫu: ITP08102601

Đơn IDA, mã HH5036, 800 chai 1 L, 20 chai mỗi thùng, nơi gia công đề xuất và thực tế cùng một nơi.

| Ngày | Việc | Cột ghi |
|---|---|---|
| 08/10 | KD lên đơn, cần sẵn kho 19/10 (11 ngày sản xuất); công thức *chung ruột* với một mã khác | Tệp KD |
| 09/10 | VTBB duyệt, QLSX duyệt; Giá vốn ghi *giá không đổi so với giá cũ* | Bốn cổng |
| 10/10 | Pháp lý chưa duyệt nên chưa gửi được | *Diễn giải biến động kế hoạch sản xuất* |
| 13/10 | Gửi đơn: **802 = 800 + 2 chai mẫu**; cấu thành *thương hiệu lo chai, nhãn, thùng; nơi gia công lo ruột và phí đóng gói*; thuế *Thành phẩm*; thiếu chai, hẹn 15/10 | Gửi NCC, cấu thành |
| 17/10 | Chai về; nhãn và thùng còn tồn đủ, trạng thái *Đã CÓ đủ VTBB* | Tồn VTBB |
| 22/10 | Nơi gia công xác nhận đủ nguyên vật liệu | *Ngày NCC xác nhận đủ NVL* |
| 28/10 → 10/11 | Nơi gia công phối ruột, dời lịch đóng hàng hai lần | *Diễn giải biến động* |
| 10/11 | Lần 1: 402 chai; DEGO nhận 11/11 | *Ngày / Sl lần 1*, *Lịch sử nhận hàng* |
| 26/11 | Nơi gia công báo mất 19 thùng, được dùng thùng của nơi gia công thay | *Diễn giải biến động kế hoạch VTBB* |
| 05/12 | Lần 2: 281 chai; xe nhận 07/12 (14 thùng + 1 mẫu) | *Ngày / Sl lần 2*, DS NHẬN HÀNG |
| 08/12 | Đã có 683 / 802; đơn ghi *Tách đơn*, trạng thái *Đang nhận hàng* | |

Ba điểm rút ra cho ERP:

- Ô *Ngày sẵn kho NCC* ghi 25/11 trong khi lần 2 ghi 05/12; ô *số lượng chưa sản xuất* vẫn là 800. Các ô nhập tay không theo kịp
  lần có hàng, nên ERP **tự tính** từ các lần (SX-DH-23).
- Báo có hàng và nhận hàng là **hai bước, hai ngày** khác nhau.
- Đổi vật tư giữa chừng và mất vật tư tại nơi gia công đang ghi chữ tự do. ERP mở **sự cố** gắn đơn (tệp 15) và ghi đổi vật tư
  vào đơn.

### 12.5 Số lượng, cấu thành, lần có hàng

- **Số gửi nơi gia công** = số TP gồm khuyến mãi + mẫu (tờ gửi đơn: *SL TP (gồm mẫu)* = số TP + 1 hoặc 2 mẫu). DS NHẬN HÀNG
  cộng thêm **1 mẫu** mỗi dòng nhận (số thùng × quy cách + 1). Khớp tệp 11 §4.9; chưa thấy ô dư phòng trên tệp thật.
- **Cấu thành** ghi chữ tự do, mỗi dòng một bên theo mẫu *bên: thứ bên đó lo*, hai bộ: *nội bộ* (bảo mật, để tính giá vốn) và
  *gửi nơi gia công*, mỗi bộ kèm ô *Thuế* (ví dụ *Thành phẩm*, *Phí đóng gói*, *Hóa đơn BTP + phí đóng gói*, gộp hóa đơn chai,
  thùng vào hóa đơn thành phẩm của nơi gia công). Có cột *Điều chỉnh định mức cấu thành sau khi gửi duyệt*. ERP lưu cấu thành
  thành bảng (bên × hạng mục) và in ra chữ như hiện nay.
- **Lần có hàng**: sổ có ba cặp ngày và số. Trong khoảng 2.800 đơn đã đóng: 2.425 có lần 1, 201 có lần 2, **38 dùng hết lần
  3**. ERP không giới hạn số lần (mục 4.6).

### 12.6 Trạng thái và cảnh báo đang dùng

Trạng thái đơn trên ĐIỀU PHỐI và HOÀN THÀNH: *Chưa gửi đơn*, *Chưa có lịch SX*, **Đã có lịch SX** (thay *Đang SX* của bảng
cũ), *Thành phẩm dở dang*, *Hàng sẵn kho*, *Đủ điều kiện giao hàng*, *Đang nhận hàng*, *Đã lấy hàng, chờ kết quả test ngoại
dạng*, *Chờ lấy hóa đơn*, *Chờ phương án*, *Đã có phương án, chờ xử lý*, *Bổ sung Pháp lý*, *Tạm ngưng*, *Hủy đơn*, *Hoàn
thành*, cộng hai giá trị *Hàng lẻ thành phẩm tìm không được* (32 đơn) và *Chưa có lịch SX / Hàng xử lý*.

Bảng gom ở mục 4.9 vẫn dùng được, bổ sung: *Đã có lịch SX* vào **Đang sản xuất**; *Đã có phương án, chờ xử lý* và *Hàng lẻ
thành phẩm tìm không được* vào **Chờ quyết định**; *Chưa có lịch SX / Hàng xử lý* là *Đã gửi nơi gia công* kèm cờ đơn xử lý lại.

Trạng thái VTBB: *Đã CÓ đủ VTBB*, *CHƯA đủ VTBB*, *Chờ duyệt*, *Hàng xử lý*, cộng nhiều dòng chữ tự do (ví dụ đổi mã vật tư
giữa chừng).

Mười cột cảnh báo trên ĐIỀU PHỐI **mới chỉ có tiêu đề, chưa có công thức** (phòng định làm, chưa chạy); dùng làm danh sách
cho SX-DH-19: duyệt VTBB, duyệt Pháp lý, duyệt QLSX, xử lý giá vốn, gửi
đơn, lịch sản xuất, sắp đến ngày có hàng, đóng hàng trễ lịch KD, thời gian lấy hóa đơn kể từ ngày sẵn kho, sự cố.

### 12.7 Mã đơn và nơi gia công

- Mã đơn thật: viết tắt thương hiệu + `TP` + ddmmyy + 2 số (`ITP`, `ATP`, `XTP`, `DTP`); mã cũ có dấu chấm sau `TP`. Đơn xử lý
  lại nằm cùng bảng với mã `IYC`, `AYC`, `XYC`, `DYC`. Tiêu đề cột ở tệp KD ghi mmddyy nhưng dữ liệu là ddmmyy. ERP tự cấp mã
  không dấu chấm và đọc được mã cũ khi nạp.
- Nơi gia công gồm cả **nhà máy của DEGO**: trong số đơn đã đóng, Dego Cần Thơ khoảng 760 đơn, Dego Đồng Tháp khoảng 170; tệp
  KD có sheet riêng *ĐẶT HÀNG_NM DEGO*. Câu cũ *DEGO không tự sản xuất* ở README phân hệ và tệp 01, 11, 12, 13 đã sửa ngày
  09/12. Luồng của đơn đặt nhà máy DEGO: câu hỏi 21.
- Cột *NCC đề xuất* và *NCC sản xuất thực tế* lệch ở vài chục đơn (có dòng ghi hai nơi một ô); đúng cảnh báo *SAI NCC* ở
  mục 4.4.

## Phụ lục — Nguồn đã đọc

- Quy trình số 4 *Quản lý đơn hàng sản xuất gia công* (phần A điều phối, phần B hủy đơn, danh sách biểu mẫu):
  [`du-lieu/09-quy-trinh-ban-giao-sheets`](../du-lieu/09-quy-trinh-ban-giao-sheets/) tệp `05-qt04-ql-don-hang-sx-gc.txt`; quy
  trình số 11, 12 (xử lý sự cố trong và sau sản xuất) cùng thư mục.
- Tệp *Điều phối thành phẩm* (bản nháp): sheet ĐIỀU PHỐI, DUYỆT ĐƠN HÀNG, YÊU CẦU XỬ LÝ LẠI, GỬI ĐƠN NCC, NHẬP-XUẤT TP, BC TỒN
  KHO TẠI NCC GC, DS NHẬN HÀNG, BC GỬI KHO, P.NHẬP KHO TP, Thông tin NCC, Lịch nghỉ lễ NCC, Data số ngày cập nhật cho KD:
  [`ban-do-tep/27`](ban-do-tep/27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md). Bảng trạng thái sheet họp07.10 đọc
  thẳng từ tệp gốc bản cũ (bản đồ không chép giá trị ô).
- Tệp *3. Duyệt đơn hàng QLDL* (Tổng hợp đơn hàng, Tổng duyệt đơn hàng, Chi tiết đơn hàng theo từng NCC, Đơn hàng ĐP NLBTP, Đơn
  hàng sự cố, XỬ LÝ LẠI, Nhật ký phê duyệt): [`ban-do-tep/10`](ban-do-tep/10-3-duyet-don-hang-qldl.md).
- Tệp *5. Duyệt đơn hàng BTP và TP (GV)* (ĐIỀU PHỐI có công thức, DUYỆT ĐƠN HÀNG (ĐP TP), BDM TP, LSX TP, Chi tiết giá TP,
  YÊU CẦU XỬ LÝ LẠI): [`ban-do-tep/05`](ban-do-tep/05-5-duyet-don-hang-btp-va-tp-gv.md).
- Tệp *4. BĐM thành phẩm* (ĐIỀU PHỐI, BĐM VTBB, BDM TP, XK SX VTBB, XK SX BTP, LSX TP):
  [`ban-do-tep/11`](ban-do-tep/11-4-bdm-thanh-pham.md).
- Báo cáo điều phối thành phẩm (HƯỚNG DẪN, ĐIỀU PHỐI, DASHBOARD, BÁO CÁO):
  [`ban-do-tep/26`](ban-do-tep/26-bc-dp-thanh-pham.md).
- Sổ *4. Xuất nhập tồn VTBB* (ĐIỀU PHỐI, XUẤT KHO VTBB SX, YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG):
  [`ban-do-tep/23`](ban-do-tep/23-4-xuat-nhap-ton-vtbb.md).
- Sổ sự cố (YÊU CẦU ĐP XỬ LÝ LẠI, Chi tiết nhập xuất NCC GC, Theo dõi đơn hàng lùi date):
  [`ban-do-tep/22`](ban-do-tep/22-su-co-san-xuat.md).
- Checklist tài liệu điều phối sản xuất (mẫu phiếu kho theo lệnh sản xuất, mẫu phiếu định mức có hao hụt):
  [`ban-do-tep/18`](ban-do-tep/18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md).
- Quy tắc mã chứng từ ngày 07/12: [`nghien-cuu/25`](25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3.2.
- Điểm để ngỏ thuộc phần đơn hàng (D-T8, B-32, D-L14) và các điểm đã xử lý ở tệp 12, 13:
  [`nghien-cuu/26`](26-ra-soat-lai-gia-san-pham-kho-0712.md).
- Chỗ nối đã viết: tệp 12 §3.4, §3.5, §3.8, SX-KHO-13 đến 20; tệp 11 §4.9, SX-SP-34, 42; tệp 13 §4.5, §4.8, §5.2, SX-GV-24, 25, 36.
- Bản đồ từng sheet của các tệp thật: [`ban-do-tep/31`](ban-do-tep/31-sx-dieu-phoi-thanh-pham.md) đến 35; danh mục
  báo cáo: [`04-danh-muc-bao-cao.md`](../chuc-nang/04-danh-muc-bao-cao.md).
- Mục 12: bản chép ngày 08/12/2026 của ba tệp đang chạy thật (*SX - Điều phối thành phẩm*: ĐIỀU PHỐI, HOÀN THÀNH, TỔNG PYC,
  PHÁP LÝ, GỬI ĐƠN NCC, DS NHẬN HÀNG, BÁO CÁO KHO, PHIẾU DUYỆT GIÁ, PHIẾU QL ĐƠN HÀNG, BDM TP; *Yêu cầu đặt hàng TP* của
  IDA, ABA, Dr Xanh, KHNB; *Quản lý nhãn mác IDA GROUP*) và mục lục *13. LINK DRIVE* của tệp *Quy trình sản xuất 09.07.2026*.
  Tệp có dữ liệu thật nên không đưa vào repo.
