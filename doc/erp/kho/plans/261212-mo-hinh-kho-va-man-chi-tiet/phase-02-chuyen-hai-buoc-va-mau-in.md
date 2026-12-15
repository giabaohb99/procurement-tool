# CHUYỂN HAI BƯỚC GIỮA HAI KHO VẬT LÝ, CHUYỂN HỦY NHANH, DUYỆT VÀ MẪU IN PHIẾU KHO

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 15/12/2026 | NSU209 (A1 Điều phối) | Nháp. Bản 0.4 thêm N-j và quyết G15 đến G20 theo lượt rà 3 (mục 19). Bản 0.2 sửa theo lượt rà 1 [reports/ra-soat-phase-02.md](reports/ra-soat-phase-02.md); bản 0.3 sửa theo lượt rà 2 [reports/ra-soat-phase-02-luot-2.md](reports/ra-soat-phase-02-luot-2.md), quyết định của A1 và của chủ dự án ngày 15/12 (bảng ở mục 19); chủ dự án đã chốt vai thủ kho (mục 7.3) và bỏ dòng *Đơn vị* (mục 13.4); chờ duyệt bản phác | bao-CR-810 |

Kế hoạch gốc: [plan.md](plan.md) (mục 2.2 hai kho hệ thống, 4.1, 4.2 luật chuyển hai bước, 4.6, 9, 11). Chia việc cũ:
[phase-01-chia-viec-va-api.md](phase-01-chia-viec-va-api.md). Tiến độ: [tien-do-va-tieu-chi-xong.md](tien-do-va-tieu-chi-xong.md) dòng 12c, 13.
Bản phác: [mockup-mau-in-phieu-kho.html](mockup-mau-in-phieu-kho.html) (bộ hai tờ, bản đi đường, bốn mẫu khác, ba chế độ in, hộp *Xác
nhận xuất* có cột *Thực xuất*, hộp *Nhận hàng*, chuyển hủy chọn nhiều, thẻ lịch sử duyệt và nút *Duyệt / Từ chối* trên màn phiếu; dữ liệu
giả).
Thiết kế nền: [01. Cơ sở dữ liệu sổ kho](../../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) mục 4.1 và luật 23,
[04. Giấy tờ in](../../tai-lieu-ky-thuat/04-giay-to-in.md), [05. Màn hình](../../tai-lieu-ky-thuat/05-man-hinh.md) màn 5, 6, 9 và mục 7.
Từ ngữ: [00. Giải thích từ ngữ](../../tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md). Lỗi gốc: L4 ở
[kiểm thử lần 2](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md) mục 4.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Làm và không làm](#2-làm-và-không-làm)
3. [Luồng theo góc người dùng](#3-luồng-theo-góc-người-dùng)
4. [Trạng thái của phiếu gửi](#4-trạng-thái-của-phiếu-gửi)
5. [Dữ liệu](#5-dữ-liệu)
6. [Đường API](#6-đường-api)
7. [Quyền và phạm vi](#7-quyền-và-phạm-vi)
8. [Nhận thiếu và nhận lỗi](#8-nhận-thiếu-và-nhận-lỗi)
9. [Hủy phiếu gửi, phiếu nhận, phiếu hao hụt](#9-hủy-phiếu-gửi-phiếu-nhận-phiếu-hao-hụt)
10. [Phiếu cũ và dữ liệu cũ](#10-phiếu-cũ-và-dữ-liệu-cũ)
11. [Chuyển hủy nhanh, kho Hủy, lối ra khỏi Lỗi](#11-chuyển-hủy-nhanh-kho-hủy-lối-ra-khỏi-lỗi)
12. [Duyệt sau khi xác nhận và thẻ lịch sử duyệt](#12-duyệt-sau-khi-xác-nhận-và-thẻ-lịch-sử-duyệt)
13. [Mẫu in](#13-mẫu-in)
14. [Chia việc và tiêu chí xong](#14-chia-việc-và-tiêu-chí-xong)
15. [Khác với cách làm hiện tại](#15-khác-với-cách-làm-hiện-tại)
16. [Điểm tự quyết](#16-điểm-tự-quyết)
17. [Câu cần chủ dự án quyết](#17-câu-cần-chủ-dự-án-quyết)
18. [Chỗ thiết kế lệch với mã đang chạy](#18-chỗ-thiết-kế-lệch-với-mã-đang-chạy)
19. [Đã sửa theo bản rà](#19-đã-sửa-theo-bản-rà)

## 1. Mục đích

1. **Hàng chưa tới thì chưa vào kho đến.** Thủ kho kho đi bấm *Xác nhận xuất* thì hàng rời kho đi và nằm ở kho hệ thống *Đang vận
   chuyển*; chỉ khi thủ kho kho đến đếm và bấm *Nhận hàng* thì hàng mới vào kho đến. Sửa lỗi L4 (hiện một lần bấm ở kho đi là hàng vào
   thẳng kho đến dù xe chưa chạy).
2. **Nhận thiếu, nhận lỗi có chỗ ghi.** Thủ kho gõ số nhận dùng được, số nhận lỗi; phần còn thiếu chọn *còn đang đi* hay *hao hụt*. Máy tự
   lập phiếu cho đúng, tiền đi theo đúng chuyến, kể cả khi hủy phiếu.
3. **Giấy tờ khớp với sổ.** Mỗi lần chuyển giữa hai kho vật lý in ra **bộ hai tờ**: *phiếu xuất kho* và *phiếu nhập kho*, mỗi tờ năm ô ký
   (người lập, thủ kho xuất, thủ kho nhập, kế toán, trưởng bộ phận). Trang in có ba chế độ như bản in YCMH: *Mẫu thường có chữ ký*, *Mẫu
   thường không chữ ký*, *Mẫu thuế*. Cùng lúc làm năm mẫu in đợt 1 của tệp 04 và mẫu phiếu chuyển dạng hủy, để phòng bỏ việc in phiếu từ
   Google Sheets.
4. **Kế toán, trưởng bộ phận duyệt trên máy, không chặn hàng đi.** Phiếu đã xác nhận vào luồng duyệt cấu hình được của hệ (phân hệ Duyệt);
   màn chi tiết phiếu có thẻ **lịch sử duyệt**; ô ký trên bản in lấy từ lịch sử đó.
5. **Hàng chờ hủy lập nhanh, không quay ngược.** Chọn nhiều dòng tồn của một kho con, bấm *Chuyển hủy* là có một phiếu chuyển dạng hủy nháp
   cho thủ kho xác nhận; hàng đã vào kho con Hủy chỉ còn ra bằng phiếu xuất hủy. Lỡ tay thì chỉ người có quyền riêng (quản lý kho) hủy được.

Thay sheet nào: *3.1 PHIẾU NXC* (tệp *SX - DIEU PHOI THANH PHAM*), *Phiếu chuyển kho* (tệp *5. Theo dõi mua NL_BTP_VTBB*), các sheet
*4.Phiếu đề nghị xuất*, *5. Phiếu đề nghị nhập*, *6. Phiếu đề nghị chuyển*, *7.Phiếu đề nghị đưa vào chi phí*, *2.Phiếu đề nghị xuất bán
nội bộ* (tệp *4. XUẤT NHẬP TỒN - VTBB*). Chỉ đọc bố cục và tiêu đề cột; không chép tên người, khách, giá thật.

## 2. Làm và không làm

| Làm trong đợt này | Không làm (để sau) |
|---|---|
| Phiếu gửi, phiếu nhận, phiếu hao hụt giữa hai kho vật lý thường (qua *Đang vận chuyển*) | **Tách phiếu chung** của cụm c (nhóm phiếu, hủy cả nhóm) |
| Hàng từ **Kho cảng** về kho vật lý: **một bước**, thủ kho kho đến xác nhận (như hôm nay) | ***Kiểm xong*** (nút vẫn tắt bằng cờ `STOCK_FEATURES.qcDone`) |
| Hộp *Nhận hàng*: ô *Nhận dùng được*, *Nhận lỗi*, phần còn thiếu chọn một trong hai cách | Trả hàng đang đi về lại kho đi khi đã nhận một phần (chỉ hủy được phiếu gửi chưa nhận lần nào) |
| Chặn phiếu chuyển một bước giữa hai kho vật lý thường (L4); chặn lập tay phiếu ra khỏi Đang vận chuyển | Màn riêng *Hàng đang vận chuyển* (vẫn dùng thẻ *Đang vận chuyển* của màn Phiếu kho) |
| Chuông báo thủ kho kho đến; chuông *chờ xác nhận* chỉ báo người xác nhận được | Màn *Phiếu chờ kế toán xem* có chọn nhiều và duyệt nhiều phiếu một lần (mục 12.4) |
| *Chuyển hủy* chọn nhiều dòng ở màn 2, màn 8; chặn mọi lối đưa hàng ra khỏi kho con Hủy; quyền riêng hủy phiếu chuyển hủy đã xác nhận | Danh sách *phiếu chưa có phiên duyệt* cho quản trị (đợt này chỉ có nút *Gửi kiểm duyệt lại* trên phiếu) |
| Lấy hàng ra khỏi kho con **Lỗi** trở lại là **ghi nhận nội bộ** (plan bản 0.5), có thêm ba điều giảm rủi ro (mục 11.6) | Biên bản tiêu hủy có mẫu in (chưa có mẫu của phòng) |
| Nối phiếu kho vào luồng duyệt dùng chung (`stock/approval_bridge.py`), thẻ lịch sử duyệt, nút *Gửi kiểm duyệt lại* | Mẫu đợt 2 trở đi của tệp 04 (thành phẩm, lệnh sản xuất, biên bản) |
| Trang in `/print/stock-doc/:id`: bộ hai tờ, năm mẫu đợt 1, mẫu chuyển dạng hủy, mẫu chung; ba chế độ in; công tắc *In giá* | Cặp phiếu bán nội bộ hai công ty (đợt L5): chuyển khác công ty chỉ cảnh báo |
| Đầu phiếu in **tên, địa chỉ, mã số thuế của công ty của phiếu** như bản in ĐMH; bỏ dòng *Đơn vị* (chủ dự án chốt 15/12, mục 13.4) | **Cấu hình bộ ô ký theo từng mẫu in** (số ô, tên ô) để phòng tự chỉnh. Ví dụ phiếu đề nghị xuất kho thực tế có khi chỉ hai người ký; đợt này giữ bộ ô như sheet (mục 13.7) |
| Hộp *Xác nhận xuất* có cột **Thực xuất** sửa được (mục 3.2) | Nối hai bảng công ty và thương hiệu (thực chất là một); đợt này đầu phiếu theo công ty |

**Chuyển giữa hai kho con cùng một kho vật lý:** *ghi nhận nội bộ* (một bước, không in) cho mọi cặp trừ ba ca: **vào** Lỗi, **vào** Hủy
là *phiếu chuyển dạng hủy* (một bước có xác nhận, có số, có lý do, in mẫu 7); **ra khỏi** Hủy không có lối nào (mục 11.4). **Ra khỏi** Lỗi
là ghi nhận nội bộ (mục 11.6).

## 3. Luồng theo góc người dùng

Ví dụ dùng suốt tệp (dữ liệu giả). Ba người:

- **Thủ kho A** giữ kho vật lý *DEGOCT* (Nhà máy Dego Cần Thơ).
- **Thủ kho B** giữ kho vật lý *AGRI* (Agrifuture).
- **Điều phối** lập phiếu, theo dõi chuyến.

Chuyến PC20140 ngày 15/12/2026: từ *DEGOCT › Bao bì* sang *AGRI*, đổi thương hiệu DEGO sang IDA (hàng chuẩn bị cho đơn IDA làm ở AGRI):

| Dòng | Mã | Số gửi | Giá bình quân lúc xuất | Giá trị |
|---|---|---|---|---|
| 1 | CHT0151 vỏ chai 500 ml | 1.000 cái | 2.000 đ | 2.000.000 đ |
| 2 | NAP0043 nắp 43 mm | 1.000 cái | 350 đ | 350.000 đ |
| 3 | NHN0210 nhãn chai | 1.050 cái | 120 đ | 126.000 đ |

Trước chuyến: Kho tổng có 11.550 vỏ chai CHT0151 (5.000 ở *DEGOCT › Bao bì*).

### 3.1. Điều phối lập phiếu (một lần, có thể do thủ kho A lập)

1. *Phiếu kho* › **+ Lập phiếu › Chuyển**. Ô *Kho đi*: *DEGOCT › Bao bì*. Ô **Kho đến**: chọn *AGRI* (kho vật lý) hoặc một kho con của
   AGRI. Ô Kho đến không liệt kê kho con Hủy, Giữ hộ, kho hệ thống. Thêm ba dòng, cột *Thương hiệu nhận* chọn IDA.
2. *Lưu*. Vì hai kho thuộc hai kho vật lý khác nhau, máy ghi dưới ô Kho đến một dòng xám: *Đi hai bước: hàng sang Đang vận chuyển khi xác
   nhận xuất, vào AGRI khi thủ kho AGRI nhận*. Người dùng không phải chọn kho *Đang vận chuyển*.
3. Muốn lấy chữ ký trước khi xe chạy: bấm **In phiếu**, ra bộ hai tờ có chữ *Nháp* (mục 13.6).

### 3.2. Thủ kho A: xuất hàng (ba bước)

1. Mở phiếu PC20140 (chuông *Phiếu chờ xác nhận*, chỉ thủ kho kho đi và người có phạm vi rộng nhận; hoặc màn Phiếu kho thẻ *Nháp*).
2. Bấm **Xác nhận xuất**. Hộp xem trước hiện từng dòng: *SL yêu cầu*, ô **Thực xuất** (điền sẵn bằng số trên phiếu, sửa được), tồn
   trước / sau của *DEGOCT › Bao bì* (vỏ chai 5.000 → 4.000).
3. Bốc hàng thiếu thì sửa ô *Thực xuất* (ví dụ nhãn chỉ có 1.000, không đủ 1.050), rồi bấm **Xác nhận** trong hộp.

Ô *Thực xuất* (bản rà lượt 2 N-h, A1 chốt): không lớn hơn số trên phiếu, không vượt tồn, lớn hơn 0 (bỏ hẳn một dòng thì người lập sửa
phiếu). Thủ kho kho đi sửa được **dù không phải người lập** và không cần quyền sửa phiếu: máy ghi số vào `qty` của dòng ngay trong giao
dịch xác nhận, giữ `qty_requested` là số đề nghị; không mở quyền sửa đầu phiếu hay dòng khác. Áp cho mọi phiếu do thủ kho kho đi xác nhận
(phiếu gửi, phiếu chuyển, phiếu xuất); hộp *Xác nhận* của phiếu nhập, phiếu điều chỉnh không có cột này. Số trên tờ in: *SL yêu cầu* là số
đề nghị, *SL thực xuất* là số thủ kho xác nhận.

Sổ kho: *DEGOCT › Bao bì* giảm 1.000 vỏ chai (2.000.000 đ); *Đang vận chuyển* tăng 1.000 vỏ chai thương hiệu IDA (2.000.000 đ). **Kho tổng
vẫn 11.550** (hàng đang đi vẫn là của mình). Phiếu chuyển sang trạng thái *Đang vận chuyển · 0 ngày*. Máy gửi chuông cho thủ kho AGRI:
*Có hàng đang tới AGRI: PC20140, 3 dòng, từ DEGOCT, xuất 15/12*. Thủ kho A in **bản đi đường** (bộ hai tờ, tờ nhập có cột nhận để trống,
chân tờ ghi *Bản đi đường*), ký ô *Thủ kho xuất*, giao tài xế.

### 3.3. Thủ kho B: nhận hàng (ba bước)

1. Bấm chuông (hoặc *Phiếu kho* › thẻ **Đang vận chuyển**, lọc *Kho đến: AGRI*) › mở PC20140.
2. Bấm **Nhận hàng**. Hộp *Nhận hàng tại AGRI* mở: ngày nhận hôm nay; kho con nhận *AGRI › Hàng DEGO* (máy chọn theo phân loại hàng);
   mỗi dòng hai ô **Nhận dùng được** và **Nhận lỗi**, để trống. Thủ kho bấm **Đủ như phiếu** (một chạm, điền *Nhận dùng được* bằng số còn
   phải nhận ở mọi dòng) rồi sửa dòng khác thực tế, hoặc gõ từng dòng. Ví dụ: vỏ chai dùng được **980**; nắp dùng được **990**, lỗi **10**
   (móp). Dòng vỏ chai hiện *Còn thiếu 20* và ô **Phần còn thiếu** (bắt buộc chọn).
3. Chọn *Vẫn còn đang đi* hoặc *Hao hụt* (mục 8) › **Xác nhận nhận hàng**.

| Cách chọn cho 20 vỏ chai còn thiếu | Máy lập | Đang vận chuyển còn | AGRI có (vỏ chai) | Kho tổng vỏ chai | Phiếu PC20140 |
|---|---|---|---|---|---|
| **Vẫn còn đang đi** (xe sau chở tiếp) | Phiếu nhận PC20151: 980 vỏ chai, 990 nắp, 1.050 nhãn vào *AGRI › Hàng DEGO*; phiếu nhận PC20152: 10 nắp vào *AGRI › Lỗi* (3.500 đ) | 20 vỏ chai (40.000 đ) | 980 | 11.550 | Vẫn *Đang vận chuyển*, ghi *đã nhận 1 lần, còn 20* |
| **Hao hụt** (mất, vỡ dọc đường) | PC20151, PC20152 như trên và phiếu xuất hao hụt PX20153: 20 vỏ chai ở *Đang vận chuyển* (40.000 đ) | 0 | 980 | **11.530** | *Đã nhận đủ* |

Thủ kho B in **bản lưu** (bộ hai tờ in sau khi nhận, có số thực nhận) ở chế độ *Mẫu thường có chữ ký*: ô *Thủ kho xuất* in sẵn tên và ảnh
chữ ký thủ kho A (người bấm *Xác nhận xuất*), ô *Thủ kho nhập* tên và ảnh của thủ kho B. Thủ kho A không phải có mặt ở AGRI. Bản đi đường
kẹp kèm bản lưu (mục 13.6).

**Tiền đi theo chuyến.** Giả sử *Đang vận chuyển* còn chuyến PC20135 gửi trước đó 500 vỏ chai cùng thương hiệu, giá 2.100 đ (1.050.000 đ).
Dòng tồn ở *Đang vận chuyển* lúc này là 1.500 cái, 3.050.000 đ, bình quân 2.033,33 đ. Phiếu nhận PC20151 lấy **980 × 2.000 = 1.960.000 đ
theo phiếu gửi PC20140**, không lấy 980 × 2.033,33 = 1.992.667 đ theo bình quân (nếu lấy bình quân, 32.667 đ của chuyến PC20135 bị kéo sang
AGRI). Lần nhận cuối của một dòng lấy **đúng phần giá trị còn lại** của dòng gửi, để không sót tiền lẻ (mục 5.5). Hủy phiếu cũng giữ đúng
tiền của chuyến (mục 9).

### 3.4. Điều phối theo dõi

*Phiếu kho* › thẻ **Đang vận chuyển (N)**: mọi phiếu gửi chưa nhận đủ, cột trạng thái ghi số ngày; quá 7 ngày thêm nhãn đỏ (*late_days* đã
có ở màn 3). Mở phiếu thấy dải bốn bước, các phiếu nhận, phiếu hao hụt đã lập và thẻ **lịch sử duyệt** (mục 12.5).

### 3.5. Ba ca đặc biệt

| Ca | Ai bấm | Ghi chú |
|---|---|---|
| **Hàng từ Kho cảng về kho vật lý** (hàng nhập khẩu) | Thủ kho **kho đến** bấm *Xác nhận* một lần, như hôm nay | Một bước: hàng ở cảng vốn là hàng đang về; không qua *Đang vận chuyển* (A1 chốt 15/12, bản rà C4). Luật xác nhận đang chạy đã giao phiếu đi ra từ kho hệ thống cho thủ kho kho nhận. Câu *chở về thì chuyển hai bước* ở plan mục 4.6 sửa theo |
| **Kho đến là nơi gia công**, không có tài khoản thủ kho | Quản lý kho (người có `stock_doc.approve` phạm vi công ty) bấm *Nhận hàng* thay, theo chứng từ nơi gia công gửi về; đính kèm ảnh biên bản giao nhận | Ô *Thủ kho nhập* in tên người bấm (quản lý). Điều phối không nhận thay được (không có `approve`) |
| **Kho đến được gán cho công ty khác** công ty của phiếu gửi (ví dụ AGRI gán thủ kho B cho công ty IDA, phiếu của công ty DEGO) | Quản lý kho của **công ty của phiếu** nhận | Lúc lưu, luật 34 cảnh báo thêm: *Thủ kho AGRI được gán cho công ty khác nên không thấy phiếu; quản lý kho công ty DEGO sẽ nhận*. Chuông *hàng đang tới* gửi người có `approve` phạm vi công ty của phiếu. Hàng vào AGRI vẫn đứng tên DEGO (dòng tồn theo công ty) |

## 4. Trạng thái của phiếu gửi

Không thêm mã trạng thái lưu (plan 4.2). Cột `status` giữ ba mã cũ (nháp, đã xác nhận, đã hủy); phần *đang vận chuyển* là **tính ra**.

**Phiếu gửi** = phiếu chuyển `transfer_kind` 3 **và `reverses_doc_id` trống**. **Phiếu nhận** = `transfer_kind` 4 và `reverses_doc_id` trống.
Phiếu hủy chép mã 3, 4 của phiếu gốc để in đúng mẫu, nhưng **không bao giờ** là phiếu gửi hay phiếu nhận: không hiện ở thẻ *Đang vận
chuyển*, không có nút *Nhận hàng*, không làm chứng từ gốc cho luật 23 (bản rà C2). Điều kiện này áp ở mọi chỗ: mục 4, `TransitState`, luật
23, lọc danh sách, `can_receive`, migration.

| Trạng thái hiện trên màn | Điều kiện | Lưu hay tính |
|---|---|---|
| Nháp | `status` = 1 | Lưu |
| **Đang vận chuyển · N ngày** | Phiếu gửi `status` = 2, còn ít nhất một dòng có *số còn phải nhận* lớn hơn 0 | Tính |
| Đã xác nhận, nhãn phụ **Đã nhận đủ** | Phiếu gửi `status` = 2, mọi dòng còn 0 | Tính |
| Đã hủy | `status` = 3 | Lưu |

**Số còn phải nhận của một dòng gửi** = số gửi − tổng số của các dòng phiếu nhận và dòng phiếu hao hụt **trỏ về dòng gửi đó**
(`ref_line_id`), chỉ tính phiếu đã xác nhận, chưa bị hủy, không phải phiếu hủy. Bộ mã tính ra `TransitState` (mục 5.2) để máy chủ trả số
kèm nhãn. Phiếu gửi cũ có phiếu nhận lập tay không trỏ dòng: chia phiếu nhận cũ cho các dòng gửi **cùng khóa** (mã, thương hiệu nhận, tình
trạng nhận, chủ hàng) theo thứ tự dòng gửi, dòng trước nhận đủ mới sang dòng sau; lần nhận mới có `ref_line_id` tính tiếp trên phần còn lại.

**Giá trị còn lại của một dòng gửi** = `amount` dòng gửi + tổng phần **vào tồn** của các phiếu điều chỉnh chỉ đổi giá trị trỏ về dòng đó
(`amount` của dòng điều chỉnh sau khi xác nhận, không phải tổng tiền điều chỉnh; bản rà lượt 2 N-b) − tổng giá trị đã chuyển ra (phiếu nhận,
phiếu hao hụt) của dòng đó (mục 5.5).

Dải bốn bước ở màn 6: *1. Nháp · <người> <giờ>* · *2. Đã xuất khỏi DEGOCT · <thủ kho A> <giờ>* · *3. Đang vận chuyển* · *4. AGRI đã nhận*
(trỏ các phiếu nhận; nhận nhiều lần ghi *đã nhận 2 lần, còn N*).

## 5. Dữ liệu

### 5.1. Bảng, cột

**Không thêm bảng, không thêm cột** (kể cả phần duyệt: phiên duyệt nằm ở bảng của phân hệ Duyệt, mục 12). Mọi thứ cần đã có trong
`tab_stock_doc` và `tab_stock_doc_line` (`ref_line_id` là khóa ngoài nên MySQL đã có chỉ mục để cộng theo dòng gửi):

| Phiếu | Cột | Giá trị |
|---|---|---|
| **Phiếu gửi** (`doc_type` 3) | `warehouse_id` | Kho con đi (*DEGOCT › Bao bì*) |
| | `to_warehouse_id` | Kho con của *Đang vận chuyển* (máy đặt lúc lưu, mục 5.4) |
| | `dest_warehouse_id` | **Kho đến** người lập chọn: kho vật lý (*AGRI*) hoặc kho con của nó (*AGRI › Hàng DEGO*) |
| | `transfer_kind` | **3** (*Gửi đi*), máy đặt |
| | dòng: `brand_id` / `to_brand_id`, `condition` / `to_condition`, `lot_id` / `to_lot_id`, `owner_type`, `owner_id` | Như phiếu chuyển thường; `to_condition` giữ tình trạng của dòng vì kho nhận là *Đang vận chuyển* (`apply_sub_conditions` đã làm) |
| **Phiếu nhận** (`doc_type` 3) | `warehouse_id` | Kho con của *Đang vận chuyển* (bằng `to_warehouse_id` của phiếu gửi) |
| | `to_warehouse_id` | Kho con nhận ở kho đến |
| | `dest_warehouse_id` | **Kho vật lý đến** của phiếu gửi (để thủ kho kho đến thấy phiếu qua `keeper_scope_cond`) |
| | `company_id` | **Công ty của phiếu gửi** (dòng tồn ở Đang vận chuyển khóa theo công ty) |
| | `reason_id` | Loại *Chuyển kho* (`CHUYEN_KHO`) |
| | `source_type`, `source_id`, `source_code` | 7 (*phiếu kho khác*), id phiếu gửi, số phiếu gửi |
| | `transfer_kind` | **4** (*Nhận chuyển tới*), máy đặt |
| | dòng: `ref_line_id` | **id dòng gửi** mà dòng này nhận |
| | dòng: `brand_id`, `condition`, `lot_id`, `owner_*` | Chép phía nhận của dòng gửi (`to_brand_id`, `to_condition`, `to_lot_id`) để trúng dòng tồn ở Đang vận chuyển; `to_*` theo kho con nhận (máy suy; phần *Nhận lỗi* có `to_condition` lỗi) |
| **Phiếu hao hụt** (`doc_type` 2) | `warehouse_id` | Kho con của *Đang vận chuyển* |
| | `dest_warehouse_id` | Kho vật lý đến của phiếu gửi (như phiếu nhận) |
| | `reason_id` | Loại *Xuất hao hụt, đổ bỏ* (`XUAT_HAO`, đã có, `is_loss`) |
| | `source_*`, dòng `ref_line_id` | Như phiếu nhận |

**Dấu *lập bằng nút Nhận hàng*** (không thêm cột, bản rà N4): `source_type` = 7 **và** kho đi là kho con của *Đang vận chuyển*. Dấu này dùng
để miễn luật *người hủy khác người lập* (mục 7), loại phiếu khỏi việc mở phiên duyệt riêng (mục 12.2) và để `copy_doc` từ chối sao chép.

### 5.2. Bộ mã (SMALLINT + IntEnum, khai ở `backend/app/core/stock_codes.py`, sinh bản TypeScript bằng `gen_status_ts.py`)

| Bộ mã | Mã thêm | Lưu ở đâu |
|---|---|---|
| `TransferKind` (đã có 0, 1, 2) | **3 `SEND`** *Gửi đi (hai bước)* · **4 `RECEIVE`** *Nhận chuyển tới* | `tab_stock_doc.transfer_kind`; máy đặt, người dùng không chọn |
| `TransitShortageAction` (mới) | 1 `IN_TRANSIT` *Vẫn còn đang đi* · 2 `LOSS` *Hao hụt* | Không lưu: tham số của đường *Nhận hàng* cho phần còn thiếu |
| `TransitState` (mới) | 1 `IN_TRANSIT` *Đang vận chuyển* · 2 `RECEIVED` *Đã nhận đủ* | Không lưu: máy tính, trả kèm phiếu gửi |
| `StockPrintTemplate` (mới) | 1 đến 8, bảng ở mục 13.2 | Không lưu: tham số `template` của trang in |

Ba chế độ in **không** có bộ mã số: trang in dùng đúng mã chuỗi của `PRINT_TEMPLATES` dùng chung (`normal-signed`, `normal-unsigned`,
`tax`, tham số URL `mau`) như YCMH, và máy chủ không nhận tham số chế độ vì luôn gửi đủ (bản rà lượt 2 G5).

### 5.3. Migration (`stock8xx_chuyen_hai_buoc`, chỉ số, không chữ tiếng Việt)

1. **Chỉ đổi cột nhãn `transfer_kind`, không đổi sổ** cho phiếu đã có, **trừ phiếu hủy** (`reverses_doc_id` khác trống thì bỏ qua) và trừ
   phiếu có kho đi là kho con của **Kho cảng**: phiếu chuyển có kho nhận là kho con của *Đang vận chuyển* và kho đi là kho con của một kho
   vật lý thường → 3; kho đi là kho con của *Đang vận chuyển* và kho nhận không phải → 4. Áp cho cả phiếu nháp và phiếu đã xác nhận (nhãn
   đúng thì thẻ *Đang vận chuyển* mới đếm đúng phiếu cũ).
2. **Phiếu nháp một bước giữa hai kho vật lý thường** (mục 10; kho đi không phải Kho cảng): `dest_warehouse_id` = `to_warehouse_id` cũ,
   `to_warehouse_id` = kho con đầu của *Đang vận chuyển*, `transfer_kind` = 3.
3. Phiếu **đã xác nhận**: sổ không đổi dòng nào (bước 1 chỉ đổi nhãn). Đường lùi: đặt lại `transfer_kind` = 0 cho mã 3, 4; phiếu nháp đã đổi
   trả lại kho nhận cũ từ `dest_warehouse_id`.
4. In **số phiếu theo từng nhóm** (nhãn gửi, nhãn nhận, nháp đổi sang gửi, **nháp đi ra khỏi Đang vận chuyển** (mục 10), phiếu hủy bỏ
   qua, phiếu Kho cảng bỏ qua) kèm số phiếu từng cái,
   để chủ dự án duyệt trước khi chạy trên dev / prod (plan mục 7.6). Chạy lại được, lần hai không đổi thêm.

### 5.4. Máy xếp phiếu lúc lưu (chạy ở máy chủ, cho mọi lối ghi)

Hàm mới `doc_service.route_via_transit(db, doc)` **chỉ đặt kho** (`to_warehouse_id`, `dest_warehouse_id`), gọi **trước**
`apply_transfer_kind` ở `create_doc`, `update_doc`. Mã kiểu phiếu chuyển do **một chỗ duy nhất** xếp: `expected_transfer_kind` trả 0, 1, 2,
3, 4 (kho nhận là kho con *Đang vận chuyển* và kho đi là kho con của kho vật lý thường thì 3; kho đi là kho con *Đang vận chuyển* thì 4;
còn lại như cũ), `apply_transfer_kind` ghi mã đó. Nhờ vậy câu thứ ba của luật 32 (*mã khác mã máy xếp là chặn*) giữ nguyên, không cần miễn
riêng (bản rà lượt 2 N-a). Biểu mẫu gửi lựa chọn ô **Kho đến** ở **`dest_warehouse_id`** (bản rà G2); máy chủ tự đặt `to_warehouse_id`.
Một đợt chuyển tiếp: phiếu gửi lên chỉ có `to_warehouse_id` (giao diện cũ) thì máy coi đó là Kho đến.

| Kho đi | Kho đến người dùng chọn | Máy ghi |
|---|---|---|
| Kho con của kho vật lý thường X | Kho vật lý Y hoặc kho con của Y, Y khác X, Y là kho vật lý thường | `dest_warehouse_id` = lựa chọn; `to_warehouse_id` = kho con đầu (theo thứ tự) đang dùng của *Đang vận chuyển*; `expected_transfer_kind` ra 3 |
| Kho con của X | Kho con của X | `to_warehouse_id` = lựa chọn, `dest_warehouse_id` trống; kiểu phiếu theo `expected_transfer_kind` (mục 11.6) |
| Kho con của **Kho cảng** | Kho vật lý Y hoặc kho con của Y | **Một bước**: `to_warehouse_id` = lựa chọn (là kho vật lý thì kho con theo phân loại hàng), `dest_warehouse_id` trống, `expected_transfer_kind` ra 0; thủ kho kho đến xác nhận |
| Kho con của X | Kho con của *Đang vận chuyển* (cách cũ, chọn tay) | Giữ; bắt buộc có `dest_warehouse_id` (luật 23) |
| Kho con của *Đang vận chuyển* | Bất kỳ | **Chặn** ở `create_doc` / `update_doc`: *Phiếu ra khỏi Đang vận chuyển chỉ lập bằng nút Nhận hàng*. Hàm của đường nhận gọi `doc_service` với cờ `from_receive=True` để qua (bản rà N3) |
| Kho cũ chưa xếp (cấp 2, không cha) | Bất kỳ | Như hiện nay (mục 10) |

Không nhận làm Kho đến (máy chủ chặn, giao diện không liệt kê): kho con **Hủy**, **Giữ hộ**, kho hệ thống và kho con của nó. `copy_doc`
không gọi máy xếp mà **từ chối** sao chép phiếu nhận (mã 4) và phiếu có dấu *lập bằng nút Nhận hàng*, như đang từ chối phiếu có
`po_sync_mode` 2, 3 (`doc_service.py:273-276`; đó là cột khác, không phải `transfer_kind`, bản rà lượt 2 G1).

Đọc phiếu gửi nháp, giao diện hiện ô *Kho đến* từ `dest_warehouse_id`; đổi ô đó rồi lưu thì máy xếp lại theo bảng trên.

### 5.5. Tiền của phiếu nhận, phiếu hao hụt và phiếu hủy của chúng

- Mỗi dòng nhận / hao hụt lấy giá trị **theo phần còn lại của dòng gửi**: `amount = làm tròn(giá trị còn lại × số nhận ÷ số còn phải
  nhận)`, *giá trị còn lại* như mục 4. Không có điều chỉnh thì bằng `amount dòng gửi × số nhận ÷ số gửi`. Dòng làm số còn phải nhận về 0
  lấy **hết phần giá trị còn lại** của dòng gửi, không nhân lại.
- **Dòng ra có số tiền cố định làm dòng tồn về 0** (bản rà lượt 2 C-a, A1 chốt): dòng ra lấy **hết giá trị đang có** của dòng tồn (cả tiền
  lẻ của chuyến khác đã đóng) và **bên nhận nhận đúng số cuối cùng đó**. Trong mã: phía giao của phiếu chuyển ghi `transfer_amount[line.id]`
  **sau** bước gom tiền lẻ (`posting_service.py:410-413`), không trước như hôm nay (`:355-357`). Ví dụ: lần nhận cuối 20 vỏ chai của
  PC20140, dòng gửi còn 40.000 đ, dòng tồn ở Đang vận chuyển còn 20 cái 40.003 đ (3 đ làm tròn của chuyến cũ): dòng ra 40.003 đ, AGRI nhận
  40.003 đ; tổng `amount` hai bên của phiếu bằng nhau, Kho tổng không mất đồng nào.
- **Phiếu điều chỉnh chỉ đổi giá trị trỏ dòng gửi** (bản rà lượt 2 N-b): phần **vào tồn** = tổng tiền × *số còn phải nhận của dòng gửi ÷
  số gửi* (lúc xác nhận phiếu điều chỉnh), phần còn lại (ứng với hàng đã nhận) vào chi phí. Không dùng tỷ lệ *tồn của dòng tồn ÷ số dòng
  gốc* của `posting_service.py:395-406`, vì dòng tồn ở Đang vận chuyển là chung của mọi chuyến cùng khóa. Ví dụ: PC20140 gửi 1.000 vỏ
  chai, đã nhận 980, còn 20; dòng tồn còn có PC20135 500 cái. Ghi 300.000 đ cước trỏ dòng gửi PC20140: vào tồn 300.000 × 20 ÷ 1.000 =
  **6.000 đ** (đi theo 20 cái của PC20140), vào chi phí 294.000 đ; không phải 156.000 đ theo tỷ lệ 520 ÷ 1.000. Dòng gửi chưa nhận lần nào
  thì toàn bộ vào tồn.
- **Phiếu hủy của phiếu gửi, phiếu nhận, phiếu hao hụt** (bản rà C1): dòng **ra** của phiếu hủy lấy đúng `amount` của dòng sổ gốc mà nó đảo
  (chặn trên bằng giá trị đang có của dòng tồn), bên nhận của phiếu hủy nhận đúng số đó. Ví dụ hủy PC20140 khi *Đang vận chuyển* còn chuyến
  PC20135: *DEGOCT › Bao bì* nhận lại **2.000.000 đ**, không phải 2.033.333 đ theo bình quân; PC20135 giữ nguyên 1.050.000 đ. Kho tổng không
  đổi.
- Cài bằng `fixed_amount` của `Leg`. Hiện cơ chế này chỉ dùng cho **dòng vào** của phiếu hủy (`posting_service.py:146, 367-372`); dùng cho
  **dòng ra** là mới, tiền lệ gần nhất là giá trả nhà cung cấp theo dòng nhập gốc (`:347-352`, có chặn trên) (bản rà G1). `_build_legs` đặt
  `fixed_amount` cho dòng ra khi **dữ liệu** cho thấy: dòng đi ra khỏi kho con *Đang vận chuyển* có `ref_line_id` trỏ dòng phiếu gửi; hoặc
  phiếu hủy mà phiếu gốc là phiếu gửi, phiếu nhận, phiếu hao hụt (không dựa riêng vào mã 4, bản rà N3). `_simulate` dùng số đó thay
  `_out_amount`. **Thứ tự xét** (bản rà lượt 2 G2): phiếu hủy của phiếu gửi cũng có dòng `ref_line_id` = dòng gửi và đi ra khỏi Đang vận
  chuyển nên trúng cả hai điều kiện; xét **phiếu hủy trước** (lấy số gốc), rồi mới tới công thức theo phần còn lại.
- Hủy phiếu gửi khi còn phiếu điều chỉnh giá trị trỏ dòng gửi: **chặn** (mục 9), nên phiếu hủy của phiếu gửi không phải gánh phần điều
  chỉnh.
- Hàng không phải của mình (giữ hộ) giá trị 0 như cũ.

### 5.6. Luật kiểm lúc xác nhận (`stock/rules.py`)

| Luật | Nội dung | Mức |
|---|---|---|
| **23** (cài mới, đã có trong 01 mục 7) | Phiếu đi **ra khỏi** kho con *Đang vận chuyển* (trừ phiếu hủy): là phiếu chuyển hoặc phiếu xuất phải có chứng từ gốc là một phiếu gửi (mã 3, `reverses_doc_id` trống) đã xác nhận, chưa hủy, cùng công ty; mỗi dòng có `ref_line_id` là dòng của phiếu gửi đó, cùng mã, thương hiệu, tình trạng, lô, chủ hàng phía nhận; tổng nhận và hao hụt của một dòng gửi (gồm phiếu đang xác nhận) **không vượt số gửi**. Phiếu nhận: kho con nhận thuộc kho vật lý đến. Phiếu xuất: loại hao hụt (`is_loss`). Ngày phiếu không sớm hơn ngày phiếu gửi. **Phiếu điều chỉnh số lượng** ở kho con Đang vận chuyển: chặn. **Phiếu điều chỉnh chỉ đổi giá trị**: được, nhưng mỗi dòng phải có `ref_line_id` trỏ dòng gửi còn hàng (thuế, cước nhập khẩu đi theo chuyến, plan 4.6). Phiếu gửi (mã 3) phải có `dest_warehouse_id`. Ở `/confirm` (`lock=True`) luật 23 **khóa đầu phiếu gửi** (`SELECT ... FOR UPDATE`) rồi mới đếm, cùng chỗ khóa với đường nhận (mục 6, bản rà C3, lượt 2 G4); sau N3 chỉ còn phiếu điều chỉnh giá trị đi lối này | Chặn |
| **33** (mới) | Phiếu chuyển giữa hai kho con thuộc **hai kho vật lý thường khác nhau** phải đi qua *Đang vận chuyển*. Không áp cho kho đi là kho con của Kho cảng (một bước). Câu báo: *Chuyển giữa hai kho vật lý đi hai bước; bấm Lưu để máy chuyển phiếu sang dạng gửi qua Đang vận chuyển*. **Phiếu hủy được miễn** (bản rà N1: phiếu một bước cũ vẫn hủy được) | Chặn |
| **34** (mới) | Phiếu gửi có kho đến thuộc **công ty khác** công ty của phiếu: *Đây là bán hàng nội bộ, cần hóa đơn* (plan 4.8); thủ kho kho đến được gán cho công ty khác: *Thủ kho <kho> không thấy phiếu; quản lý kho công ty <X> sẽ nhận* (mục 3.5). Hàng giữ hộ gửi tới kho vật lý chưa có kho con Giữ hộ: *Kho đến chưa có kho con Giữ hộ; thủ kho kho đến phải thêm trước khi nhận*. **Phiếu hủy được miễn** | Cảnh báo |
| **35** (mới, mục 11.4) | Kho đi là kho con **Hủy**: chỉ được phiếu xuất loại *Xuất hủy* hoặc phiếu điều chỉnh; mọi phiếu chuyển, ghi nhận nội bộ, phiếu xuất loại khác bị chặn. Phiếu hủy được miễn | Chặn |
| **36** (mới, mục 11.4) | Phiếu xuất hủy chưa có tệp đính kèm: *chưa đính kèm biên bản tiêu hủy* | Cảnh báo |
| 32 (sửa) | Câu *chỉ dùng giữa hai kho con của cùng một kho vật lý* chỉ áp cho mã 1, 2. Câu *mã khác mã máy xếp* giữ nguyên vì `expected_transfer_kind` đã trả 3, 4 (mục 5.4, bản rà lượt 2 N-a). Ghi nhận nội bộ chỉ cấm khi kho con **đến** là Lỗi / Hủy hoặc kho con **đi** là Hủy (mục 11.6) | Chặn |
| 21 (sửa) | Thêm **phiếu chuyển có kho nhận là kho con Hủy** vào nhóm phiếu theo ô cấu hình *người xác nhận khác người lập* (đang có cho phiếu điều chỉnh, xuất hủy), vì vào Hủy khó lùi (bản rà G15). Xét theo **kho nhận**, không theo mã loại, cùng điều kiện với cổng `stock_scrap` (mục 11.5), để phiếu lập tay vào Hủy với loại *Phát hiện lỗi* hay *Chuyển kho* không lọt (bản rà lượt 2 N-c, A1 chốt). `CHUYEN_HUY` vẫn là loại mặc định của đường `scrap-draft` | Theo cấu hình |
| 18 (sửa) | `ref_line_id` được trỏ dòng **phiếu gửi** (cho phiếu nhận, phiếu hao hụt, phiếu điều chỉnh giá trị ở Đang vận chuyển), không chỉ dòng phiếu nhập | Chặn |
| 37 (mới, mục 3.2) | Đường xác nhận nhận ô *Thực xuất*: số lớn hơn số trên phiếu, nhỏ hơn hoặc bằng 0, hoặc dòng không thuộc phiếu: chặn; vượt tồn chặn như luật 7 | Chặn |

**Nạp tồn ban đầu** (`opening_import.py`) vào kho con của kho hệ thống (Đang vận chuyển, Kho cảng) và kho con Hủy: chặn. Hàng đang đi lúc
chuyển đổi ghi ở kho đi rồi lập phiếu gửi (bản rà N2).

## 6. Đường API

Mọi đường thuộc nhóm `stock` trên `/api/docs`, có docstring tiếng Việt; cập nhật bảng mục 1 của
[api.md](../../tai-lieu-ky-thuat/api.md) bằng `dung_bang_api.py`.

| Phương thức, đường | Quyền | Ai bấm | Vào / ra chính | Lỗi riêng |
|---|---|---|---|---|
| `POST /api/stock/docs`, `PATCH /api/stock/docs/{id}` (đã có) | `stock_doc.create` / `write` | Điều phối, thủ kho A (hoặc thủ kho B lập phiếu *đề nghị chuyển về* kho mình) | Ô *Kho đến* ở `dest_warehouse_id`; bước *máy xếp phiếu* mục 5.4. Ra thêm `transit` (dưới) | 400 kho đi là Đang vận chuyển; Kho đến là Hủy, Giữ hộ, kho hệ thống |
| `POST /api/stock/docs/{id}/copy` (đã có) | `stock_doc.create` | | Từ chối phiếu nhận, phiếu có dấu *lập bằng nút Nhận hàng* | 400 |
| `POST /api/stock/docs/{id}/confirm` (đã có) | `stock_doc.approve` | Thủ kho A (kho đi); phiếu từ Kho cảng: thủ kho kho đến | Vào thêm `lines?[{line_id, qty}]` (ô *Thực xuất*, mục 3.2; chỉ phiếu do kho đi xác nhận; ghi vào `qty` trong cùng giao dịch, không cần `stock_doc.write`). Phiếu gửi: hàng sang Đang vận chuyển; chuông thủ kho kho đến. Sau khi commit: mở phiên duyệt cho phiếu một bước (mục 12.3) | 400 luật 23, 33, 37 |
| `GET /api/stock/docs/{id}` (đã có) | `stock_doc.read` | Mọi người thấy phiếu | Thêm khối **`transit`** cho phiếu gửi và phiếu nhận: `state` (`TransitState`), `days`, `dest_site_id` / `dest_site_name`, `send_doc_id` / `send_doc_no` (ở phiếu nhận), `lines[{line_id, sent_qty, received_qty, defect_qty, lost_qty, remaining_qty, default_sub_id}]`, `followups[{id, doc_no, doc_type, transfer_kind, to_warehouse_name, doc_date, posted_by_name, status}]`, **`can_receive`**. Thêm **`review`** `{instance_id, state, can_restart, my_task_id, changed_after_approval}` của **phiên mới nhất** (mục 12) | |
| **`POST /api/stock/docs/{id}/receive`** (mới) | `stock_doc.approve` + luật nhận ở mục 7 | Thủ kho B, quản lý kho | Vào `TransitReceiveIn {doc_date?, to_sub_id, note?, lines[{line_id, usable_qty, defect_qty, shortage_action?}]}`. `usable_qty` vào `to_sub_id` (dòng tình trạng lỗi, chờ kiểm, giữ hộ máy đưa vào kho con cùng loại); `defect_qty` vào kho con Lỗi của kho đến. `shortage_action` (`TransitShortageAction`) bắt buộc khi `usable_qty + defect_qty` nhỏ hơn số còn phải nhận. Ra: `{docs[{id, doc_no, doc_type, transfer_kind}], warnings, send: <phiếu gửi đã cập nhật>}` | 400: không phải phiếu gửi đã xác nhận còn hàng (kể cả phiếu hủy); vượt số còn lại (luật 23); kho con không thuộc kho đến hoặc là Hủy, Giữ hộ; kho đến thiếu kho con Lỗi / Chờ kiểm / Giữ hộ cần dùng; ngày trước ngày gửi; dòng thiếu mà chưa chọn cách. 403 không nhận được (mục 7). 409 hai người nhận cùng lúc |
| `POST /api/stock/docs/{id}/cancel` (đã có) | `stock_doc.cancel`; phiếu có kho nhận là kho con Hủy cần thêm `stock_scrap.cancel` | Người có quyền hủy; quản lý kho với phiếu chuyển hủy | Thêm chặn mục 9 và mục 11.5. Sau khi commit: **đóng phiên duyệt bằng hàm hệ thống** (mục 12.4), lỗi chỉ ghi log | 400 *Phiếu gửi đã có phiếu nhận ...*; 400 *Phiếu gửi đã có điều chỉnh giá trị PD...; hủy phiếu điều chỉnh trước*; 403 *Phiếu đã đưa hàng vào kho Hủy ...* |
| **`POST /api/stock/docs/scrap-draft`** (mới, mục 11.3) | `stock_doc.create` | Điều phối, QA, thủ kho | Một phiếu chuyển dạng hủy nháp từ các dòng tồn đã chọn | 400 mục 11.3 |
| `POST /api/stock/docs/internal-move` (đã có) | `stock_doc.create`; ra khỏi Lỗi thêm `stock_doc.approve` trong phạm vi kho đó | Thủ kho, người có phạm vi rộng | Ra khỏi Lỗi: máy gắn loại *Xử lý xong* (mục 11.6) | 403 *Chỉ thủ kho <kho> hoặc người có quyền xác nhận mới lấy hàng ra khỏi kho Lỗi* |
| **`POST /api/stock/docs/{id}/start-review`** (mới, mục 12.3) | `stock_doc.approve` | Thủ kho, quản lý kho (Điều phối không có `approve`: báo quản lý kho, bản rà lượt 2 G7) | Mở phiên duyệt cho phiếu đã xác nhận khi phiên mới nhất không còn chạy và chưa duyệt xong (chưa có, mở tự động lỗi, đã rút, đã đóng) | 400 phiếu chưa xác nhận, đã có phiên đang chạy hoặc đã duyệt, không luồng nào khớp, công tắc tắt |
| `GET /api/stock/docs` (đã có) | `stock_doc.read` | Màn 5 | Thêm lọc `transit_state`, `dest_site_id`; trả thêm `transit_state`, `transit_days` mỗi phiếu gửi và số đếm thẻ *Đang vận chuyển*. Thẻ *Đã xác nhận* không đếm lại phiếu đang vận chuyển. Ghi nhận nội bộ vẫn ẩn mặc định, **trừ** phiếu loại *Xử lý xong* (ra khỏi Lỗi, mục 11.6) | |
| **`GET /api/stock/docs/{id}/print`** (mới) | `stock_doc.print` | Mọi người in | Vào `template?` (`StockPrintTemplate`), `show_value?`. Ra dữ liệu in (mục 13.9) | 404 ngoài phạm vi |

**Đường *Nhận hàng* làm gì, theo thứ tự** (bản rà C3, N4):

1. Tra quyền, phạm vi, luật nhận `get_receive_error` **trên phiếu gửi** (không kiểm phạm vi từng phiếu con máy lập), rồi `db.commit()` như
   `confirm_stock_doc` đang làm, để giao dịch mới không mang ảnh đọc cũ.
2. Câu **đầu tiên** của giao dịch mới: `SELECT ... FOR UPDATE` **đầu phiếu gửi**; kiểm lại `status` = 2, `reverses_doc_id` trống, mã 3. Rồi
   tính số còn phải nhận từng dòng (đọc sau khóa nên thấy lần nhận người khác vừa commit).
3. Kiểm đầu vào (bảng lỗi trên). Gom dòng theo kho con đích: `usable_qty` vào `to_sub_id` (dòng tình trạng lỗi vào Lỗi, chờ kiểm vào Chờ
   kiểm, giữ hộ vào Giữ hộ); `defect_qty` vào Lỗi của kho đến.
4. Lập mỗi kho con đích **một phiếu nhận** (thường một, có phần lỗi thì hai); phần *Hao hụt* gom vào **một phiếu xuất hao hụt**. Mọi phiếu
   mang `dest_warehouse_id`, `source_*` như mục 5.1. Gọi `doc_service` với cờ `from_receive=True`.
5. Xác nhận từng phiếu bằng `post_stock_doc(..., acknowledged=True, enforce_maker_checker=False)` như đường *ghi nhận nội bộ*; một phiếu lỗi
   thì cuộn cả giao dịch, không phiếu nào vào sổ. Đụng khóa thì thử lại cả đường (vòng `RETRIES` như `internal_move`).
6. Ghi nhật ký (*Nhận hàng PC20140: phiếu nhận PC20151, PC20152, hao hụt PX20153, còn đang đi 0*). Có phần thiếu thì báo chuông người lập và
   người xác nhận phiếu gửi.
7. Sau khi commit: chuyến vừa **xong** (mọi dòng còn 0) thì mở phiên duyệt cho phiếu gửi (mục 12.3).

**Đường hủy** (bản rà C3): sau khi giành phiếu (câu `UPDATE` đầu phiếu đã khóa dòng đó) mới đếm phiếu nhận, phiếu hao hụt trỏ về phiếu gửi;
hủy phiếu nhận thì khóa đầu phiếu gửi của nó trước. Hai đường nhận và hủy xếp hàng trên cùng một dòng khóa. Luật 23 chạy ở `/confirm` cũng
khóa đầu phiếu gửi. Hủy phiếu gửi còn đếm **phiếu điều chỉnh giá trị** đã xác nhận, chưa hủy trỏ dòng gửi: còn thì chặn với câu nêu số
phiếu điều chỉnh phải hủy trước, giống cách hủy phiếu nhập khi đã có phiếu sau (L5) (bản rà lượt 2 C-a). Giao dịch hủy commit xong mới gọi
`stock/approval_bridge.close_review` (mục 12.4), bọc lỗi, không chặn việc hủy.

**Bài kiểm trên MySQL** (bản rà lượt 2 G14): tệp `test/backend/test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` theo khuôn
`test_cong_cu_san_pham_cr821_mysql.py`: chỉ chạy khi đặt biến `CR810_MYSQL=1` (mật khẩu root ở biến riêng, không in, không lưu), dựng DB tạm
`kho_cr810_<số>` trên MySQL local của dự án, tạo bảng bằng `Base.metadata`, hai phiên ở hai luồng, xong **xóa DB tạm**; mặc định bỏ qua. Ba
ca: nhận + nhận cùng phiếu gửi; nhận + hủy phiếu gửi; xác nhận phiếu điều chỉnh giá trị + nhận lần cuối. Mọi bài khác (tiền, luật, quyền,
in, duyệt) chỉ chạy SQLite. Không dùng DB chép từ dev cho bài tự động (người chạy thử tay trên DB chép thì theo
[kịch bản kiểm thử](../../kiem-thu/261215-chay-lai-nghiep-vu-kho.md)).

Đây **không** phải chức năng tách phiếu chung của cụm c: các phiếu lập ra là phiếu riêng, cùng trỏ phiếu gửi, hủy riêng từng phiếu.

## 7. Quyền và phạm vi

### 7.1. Ai làm gì

| Việc | Ai | Luật (thêm vào `stock/scope_guard.py`) |
|---|---|---|
| Lập, sửa phiếu gửi nháp | Người có `stock_doc.create` / `write` | Như cụm b: grant *của mình* thì kho đi hoặc kho đến phải thuộc kho mình. Thủ kho B lập được phiếu từ kho A về kho mình (một đề nghị), nhưng không xác nhận được |
| **Xác nhận xuất** | Thủ kho **kho đi**, hoặc grant rộng có `stock_doc.approve` | Đã có: `_get_approving_warehouse_id` trả kho đi (kho đi là kho con của kho vật lý thường). Sửa được ô *Thực xuất* trong hộp dù không phải người lập (`_check_own_rule` không đổi vì số đi theo đường `/confirm`, không qua `PATCH`; bản rà lượt 2 N-h) |
| Xác nhận phiếu từ **Kho cảng** | Thủ kho **kho đến**, hoặc grant rộng | Đã có: kho đi thuộc kho hệ thống thì trả kho nhận (`scope_guard.py:57-67`); vì phiếu Kho cảng giữ một bước nên kho nhận là kho đến thật (bản rà C4) |
| Chuông *chờ xác nhận* | Chỉ người **xác nhận được** phiếu | Lọc người nhận bằng chính luật xác nhận (`is_doc_in_scope(..., "approve")` từng người), không bằng `scope_condition` gộp cả `dest_warehouse_id` (bản rà N6) |
| **Thấy phiếu gửi, phiếu nhận, phiếu hao hụt** | Thủ kho kho đến | Đã có: `keeper_scope_cond` đọc cả `dest_warehouse_id`; phiếu nhận, phiếu hao hụt mang `dest_warehouse_id` (mục 5.1) |
| **Nhận hàng** | Thủ kho **kho đến**, hoặc grant rộng có `stock_doc.approve` thấy phiếu gửi | Mới `get_receive_error(db, send, user)`: grant rộng thấy phiếu gửi thì được; grant *của mình* thì kho vật lý của `dest_warehouse_id` phải thuộc `get_keeper_warehouse_ids(user, company của phiếu gửi)`. Phiếu gửi cũ không có kho đến: chỉ grant rộng nhận, hộp có thêm ô chọn kho đến. Kho đến là nơi gia công hoặc thủ kho được gán cho công ty khác: quản lý kho công ty của phiếu nhận (mục 3.5). Máy chủ trả `can_receive` |
| Hủy phiếu nhận, phiếu hao hụt | Người có `stock_doc.cancel` | Luật hủy chung; miễn câu *người hủy phải khác người lập* cho phiếu có dấu *lập bằng nút Nhận hàng* (mục 5.1) |
| Lập phiếu *Chuyển hủy* | Người có `stock_doc.create` | Như lập phiếu chuyển: grant *của mình* thì kho con đi phải thuộc kho mình |
| Xác nhận phiếu chuyển hủy | Thủ kho của kho vật lý đó, hoặc grant rộng có `stock_doc.approve` | Đã có; thêm luật 21 (người xác nhận khác người lập, theo cấu hình) |
| Hủy phiếu có kho nhận là kho con Hủy **đã xác nhận** | Người có **`stock_scrap.cancel`** (khóa mới) cùng `stock_doc.cancel` | Mục 11.5; không viết tên vai trò trong mã |
| Ghi nhận nội bộ **ra khỏi Lỗi** | Thủ kho của kho đó, hoặc grant rộng có `stock_doc.approve` | Đường `internal-move` kiểm **quyền `approve` trước** (thiếu thì 403 câu riêng), rồi mới `_ensure_in_scope(db, doc, user, "approve")` khi kho con đi là Lỗi (mục 11.6, bản rà lượt 2 G10) |
| Duyệt trên luồng (kế toán, trưởng bộ phận) | Người được luồng giao việc | Phân hệ Duyệt. Mở phiếu và bản in cần `stock_doc.read`, `stock_doc.print` phạm vi công ty: luật cấu hình khi khai người vào bước (mục 12.6) |
| In | Người có `stock_doc.print` thấy phiếu | `load_scoped_doc(..., "print")`; `print` không nằm trong nhóm hành động buộc kho, nên thủ kho in được phiếu mình thấy |

### 7.2. Che số với thủ kho

Giữ luật cụm b, D18: thủ kho không có `stock_value.read` thì mọi ô tiền trên màn, hộp nhận, hộp chuyển hủy và bản in để trống (máy chủ bỏ
ngay ở `serialize_doc` và đường in). Cột *Kho đi: trước / sau* ở màn 6 che với người không có `stock.read` ở kho đi
(`make_stock_visibility_check`): thủ kho B thấy số **của chuyến** (đã gửi, đã nhận, còn lại) nhưng không thấy tồn của kho A. Ô *Kho đến
hiện có* trong hộp nhận hiện tồn kho B (kho mình).

### 7.3. Vai thủ kho mẫu (chủ dự án **đã chốt** 15/12/2026)

Chủ dự án duyệt thêm vai thủ kho chính thức vào bộ vai trò mẫu. Trước đó chỉ có `warehouse_receiver` (mẫu máy lập trình, không có
`stock_doc`).

**Khóa vai:** `stock_keeper`, tên hiển thị *Kho sản xuất — Thủ kho*. Khai trong `STD_ROLES` của `backend/app/seed.py` cạnh
`stock_coordinator`, `stock_manager` (bốn vai Kho của bao-CR-810 thành năm), kèm một dòng mô tả ở `ROLE_DESCRIPTIONS` (bản rà lượt 2 G6):
*Thủ kho một hay vài kho được gán: lập, xác nhận xuất, nhận hàng, in phiếu ở kho mình; không xem tiền, không hủy phiếu*.

| Khóa (`entity`) | Hành động | Phạm vi | Dùng cho |
|---|---|---|---|
| `stock_doc` | `read`, `create`, `write`, `delete`, `approve`, `print` | `own` (*của mình*: kho được gán) | Xem, lập, sửa, xóa phiếu nháp; xác nhận xuất, xác nhận phiếu chuyển hủy, **nhận hàng** (đường nhận đòi `approve`); lập chuyển hủy nháp (`create`); in |
| `stock` | `read` | `own` | Xem tồn kho mình (màn 2, màn 8) |
| `goods_receipt` | `read`, `write` | `own` | Ghi lần nhận ĐMH (cụm b), như vai `warehouse_receiver` |
| `warehouse`, `product`, `unit`, `company`, `supplier` | `read` | `all` | Danh mục để chọn (bộ `_STOCK_CATALOG_READS` đang có) |
| **Không có** | `stock_value` (không xem tiền), `stock_scrap` (không hủy phiếu chuyển hủy đã xác nhận), `stock_doc.cancel` (**không tự hủy phiếu nhận**, chủ dự án chốt 15/12), `stock_doc.export`, `stock.write`, `stock.approve` (chốt sổ) | | |

- *Phạm vi của mình* với Kho là `own` (một trong `OWN_LIKE_SCOPES`): với `stock` và `stock_doc` (`KEEPER_SCOPED_ENTITIES` ở
  `core/scoping.py`) máy đọc **bảng gán thủ kho** (`tab_warehouse_keeper`, `keeper_scope_cond`); riêng `stock_doc` cộng thêm phiếu do chính
  người đó lập. Một dòng quyền chỉ mang một phạm vi cho mọi hành động của một khóa, nên
  `stock_doc` để chung `own`.
- Mã **không viết tên vai** ở đâu ngoài `seed.py`; mọi chỗ kiểm chỉ hỏi `entity.action`.
- **Seed local** (`seed.py`): tạo vai và quyền như bảng; tài khoản mẫu `warehouse_receiver` giữ nguyên.
- **Seed prod / dev** (`seed_prod.py`): đọc cùng `STD_ROLES`, **chỉ tạo vai nếu chưa có**, không ghi đè vai đã sửa trên màn (luật không ghi
  đè D-018). Vai được tạo nhưng **không tự gán cho ai**: quản trị gán tay cho từng người ở màn *Phân quyền tài khoản*. Muốn áp lại quyền
  chuẩn cho vai đã có thì đặt `SEED_FORCE_SYNC=true` một lần.

**Việc phải làm khi giao vai cho một người** (ghi vào bài HDSD phần Kho):

1. Màn *Phân quyền tài khoản*: gán vai *Kho sản xuất — Thủ kho* cho tài khoản, phạm vi *của mình* (đã khai sẵn trong vai).
2. Màn 2 *Chi tiết kho vật lý* (ví dụ *AGRI*) › phần **Thủ kho** › *Thêm thủ kho*: chọn tài khoản, chọn công ty (trống = nhận hàng của mọi
   công ty). Đường `POST /api/stock/sites/{site_id}/keepers`, quyền `role.write`. Gán ở kho vật lý là gồm mọi kho con.
3. Chưa gán kho thì người đó **không thấy phiếu nào** (phạm vi *của mình* rỗng): đây là lỗi hay gặp khi giao việc, bài HDSD ghi rõ.
4. Người vừa là thủ kho vừa cần xem tiền hoặc hủy phiếu: gán **thêm** vai khác (Kế toán kho, Quản lý sản xuất), không sửa vai thủ kho.
   **Hiện thủ kho và quản lý kho có thể là cùng một người**: gán cả hai vai *Kho sản xuất — Thủ kho* và *Kho sản xuất — Quản lý sản xuất*
   cho người đó. Thiết kế giữ **tách hai vai** để sau này tách hai vị trí mà không sửa mã (chủ dự án chốt 15/12).

Thủ kho nhận sai số (gõ 890 thay 980): báo quản lý kho hủy phiếu nhận, rồi bấm *Nhận hàng* lại. Thủ kho **không** tự hủy phiếu nhận (chủ
dự án chốt 15/12); miễn luật *người hủy khác người lập* ở mục 7.1 dùng khi quản lý kho vừa nhận thay vừa tự hủy.

## 8. Nhận thiếu và nhận lỗi

Hàng **lỗi** là hàng đã tới tay thủ kho, không phải phần thiếu (bản rà N7, A1 chốt 15/12). Mỗi dòng hai ô số, phần còn lại mới chọn cách:

| Ô / cách | Khi nào dùng | Máy lập | Tiền | Kho tổng | Chuyến |
|---|---|---|---|---|---|
| **Nhận dùng được** | Hàng tốt đã đếm | Phiếu nhận vào kho con nhận (`to_sub_id`) | Theo tỷ lệ dòng gửi | Không đổi | |
| **Nhận lỗi** | Tới nơi nhưng hỏng, móp | Phiếu nhận thứ hai vào **kho con Lỗi của kho đến** | Theo tỷ lệ, đi theo hàng vào Lỗi | Không đổi (Lỗi vẫn tính vào tổng) | |
| Phần còn thiếu: **Vẫn còn đang đi** | Xe sau chở tiếp, hàng còn ở chỗ khác | Không lập gì | Phần còn lại ở Đang vận chuyển | Không đổi | Còn mở; lần sau bấm *Nhận hàng* nhận tiếp |
| Phần còn thiếu: **Hao hụt** | Mất, vỡ, đổ dọc đường | Phiếu xuất loại *Xuất hao hụt, đổ bỏ* ở kho con Đang vận chuyển, trỏ phiếu gửi, `ref_line_id` = dòng gửi | Ra khỏi sổ (vào chi phí khi kế toán ghi) | Giảm | Đóng phần đó |

- Ví dụ dòng nắp: gửi 1.000, nhận dùng được 990, lỗi 10, còn thiếu 0 (không phải chọn cách). Dòng vỏ chai: dùng được 980, lỗi 0, còn thiếu 20
  chọn *Hao hụt*. Chia một dòng thành *5 lỗi, 15 mất*: gõ lỗi 5, phần còn thiếu 15 chọn *Hao hụt*, một lần nhận.
- Kho đến không có kho con Lỗi mà gõ *Nhận lỗi*: chặn, câu *AGRI chưa có kho con Lỗi; thêm ở màn Danh mục kho*. Dòng hàng tình trạng
  *Chờ kiểm* gửi giữa hai kho vật lý thường mà kho đến thiếu kho con Chờ kiểm: câu báo ghi cả *Chờ kiểm* (bản rà G6, lượt 2 G3; Kho cảng
  nay một bước, không qua hộp nhận).
- Ô số để trống lúc mở hộp; nút **Đủ như phiếu** một chạm điền *Nhận dùng được* bằng số còn phải nhận ở mọi dòng (bản rà G9; thủ kho phải
  bấm một lần, không vô tình xác nhận khi chưa đếm).
- Tổng hai ô lớn hơn số còn phải nhận: chặn (luật 23). Hàng **thừa** thật thường là kho đi xuất thiếu sổ: hướng dẫn kho đi lập phiếu điều
  chỉnh rồi gửi thêm, không lập phiếu nhập khác ở kho đến (phiếu nhập khác lấy giá mua gần nhất, không phải giá chuyến) (bản rà G12).
- Báo cáo, bảng kê cho kế toán lọc được hao hụt **vận chuyển** bằng điều kiện *kho đi là kho con Đang vận chuyển* (vẫn loại `XUAT_HAO`, bản
  rà G10).

## 9. Hủy phiếu gửi, phiếu nhận, phiếu hao hụt

| Hủy gì | Được khi | Máy làm | Ví dụ |
|---|---|---|---|
| Phiếu gửi | Chưa có phiếu nhận, phiếu hao hụt **và phiếu điều chỉnh giá trị** nào còn hiệu lực trỏ về nó (đếm sau khi giành khóa đầu phiếu, mục 6) | Phiếu hủy chuyển hàng từ Đang vận chuyển về kho đi; dòng ra lấy đúng `amount` dòng sổ gốc (mục 5.5) | Gửi nhầm kho: hủy PC20140, *DEGOCT › Bao bì* về lại 5.000 cái, 2.000.000 đ |
| Phiếu gửi đã nhận một phần | Không. Câu báo: *Phiếu gửi đã có phiếu nhận PC20151; hủy các phiếu nhận trước* (05 D14) | | |
| Phiếu gửi đã có điều chỉnh giá trị | Không. Câu báo: *Phiếu gửi đã có điều chỉnh giá trị PD20160; hủy phiếu điều chỉnh trước* (giống hủy phiếu nhập khi đã có phiếu sau, L5; bản rà lượt 2 C-a, A1 chốt) | | Kế toán ghi 300.000 đ cước trỏ PC20140 rồi phát hiện gửi nhầm: hủy PD20160 (300.000 đ về lại như cũ), rồi hủy PC20140 |
| Phiếu điều chỉnh giá trị trỏ dòng gửi | Chưa có phiếu nhận hay phiếu hao hụt nào của chuyến xác nhận **sau** phiếu điều chỉnh đó (đếm sau khi giành khóa đầu phiếu gửi, mục 6). Đã có thì chặn, câu: *Chuyến PC20140 đã nhận hàng sau điều chỉnh PD20160 (PC20151); hủy các phiếu nhận trước* (bản rà lượt 3 N-j) | Phiếu hủy lấy đúng phần vào tồn gốc ở Đang vận chuyển | Chưa nhận lần nào: hủy PD20160 được. Đã nhận nốt 20 vỏ chai sau PD20160: bị chặn, vì 6.000 đ cước đã sang AGRI; trừ ở Đang vận chuyển sẽ lấy nhầm tiền của chuyến PC20135 |
| Phiếu nhận | Hàng chưa bị lấy đi khỏi kho con nhận (không đủ tồn thì chặn như mọi phiếu) | Phiếu hủy trả hàng về Đang vận chuyển đúng số tiền đã chuyển; chuyến **mở lại**; phiên duyệt của chuyến (nếu có) được đóng bằng hàm hệ thống, hoặc giữ dấu vết nếu đã duyệt xong (mục 12.4) | Gõ nhầm 980 thành 890: hủy PC20151 rồi bấm *Nhận hàng* lại |
| Phiếu hao hụt | Luôn được (hàng trả về Đang vận chuyển) | Phiếu hủy, đúng số tiền; chuyến mở lại phần đó | Tìm thấy 20 vỏ chai trên xe: hủy PX20153, nhận tiếp 20 |

Ví dụ tiền khi hủy phiếu nhận (bản rà C1): *AGRI › Hàng DEGO* đã có 1.000 vỏ chai IDA giá 2.500 đ. Nhận PC20151 980 cái 1.960.000 đ. Hủy
PC20151: dòng ra lấy **1.960.000 đ** (không phải 2.207.475 đ theo bình quân); AGRI còn 1.000 cái 2.500.000 đ; dòng gửi còn phải nhận 980 cái
mang đúng 1.960.000 đ ở Đang vận chuyển.

Hai chặn hủy phiếu gửi (còn phiếu nhận / hao hụt, còn phiếu điều chỉnh giá trị) và chặn hủy phiếu điều chỉnh trỏ dòng gửi (N-j) làm ở
`posting_service._cancel_once` sau câu giành phiếu, cùng chỗ khóa đầu phiếu gửi, trước khi lập phiếu hủy.

## 10. Phiếu cũ và dữ liệu cũ

| Loại dữ liệu | Xử lý |
|---|---|
| Phiếu chuyển **đã xác nhận** một bước giữa hai kho vật lý (như phiếu thử ở lần kiểm thử) | **Giữ nguyên**, sổ không sửa dòng nào. In bằng mẫu 3. Hủy được (luật 33, 34 miễn phiếu hủy) |
| Phiếu chuyển **nháp** một bước giữa hai kho vật lý thường (ví dụ PC20134 ở kiểm thử lần 2) | Migration đổi sang phiếu gửi (mục 5.3 bước 2). Phiếu nào sót thì luật 33 chặn lúc xác nhận, người dùng bấm *Lưu* là máy xếp lại |
| Phiếu nháp từ Kho cảng | Giữ một bước, không đổi |
| Phiếu gửi cũ lập tay vào kho con Đang vận chuyển | Nhãn 3 nhờ migration; nhận được bằng nút *Nhận hàng*. Thiếu kho đến thì chỉ người có grant rộng nhận, chọn kho đến trong hộp |
| Phiếu nhận cũ lập tay ra khỏi Đang vận chuyển không có `ref_line_id` | Giữ; chia cho dòng gửi cùng khóa theo thứ tự dòng (mục 4) |
| Phiếu **nháp** cũ đi ra khỏi Đang vận chuyển (nhãn 4 sau migration, không `ref_line_id`) | Không sửa được (mục 5.4), không xác nhận được (luật 23): **chỉ xóa**, rồi nhận bằng nút *Nhận hàng*. Migration in số phiếu loại này (mục 5.3 bước 4; bản rà lượt 2 G9) |
| Phiếu hủy cũ | Không đổi nhãn (migration bỏ qua), không bao giờ là phiếu gửi |
| Phiếu chuyển dạng hủy **nháp** đi **ra khỏi Lỗi** đang có trên dev (mã 2) | Sau khi đổi mã, luật 32 chặn lúc xác nhận với câu *lưu lại phiếu để máy xếp lại*; người dùng bấm *Lưu*, phiếu thành phiếu chuyển thường có xác nhận. Lối chính về sau là ghi nhận nội bộ (mục 11.6) |
| Phiếu đã xác nhận trước khi bật luồng duyệt | Không có phiên, ô kế toán, trưởng bộ phận trống để ký tay; không chạy bù |
| Kho cũ chưa xếp (cấp 2, không có kho vật lý cha) | Không áp luật 33; script xếp kho chạy trước khi lên dev nên trên dev không còn |

## 11. Chuyển hủy nhanh, kho Hủy, lối ra khỏi Lỗi

Chủ dự án yêu cầu 15/12/2026. *Chuyển hủy* là đưa hàng chờ tiêu hủy vào **kho con Hủy của cùng kho vật lý** bằng **phiếu chuyển dạng
hủy** (`transfer_kind` 2), như plan mục 4.1 và 4.7. Phần này thêm cách lập nhanh nhiều dòng một lúc và khóa kho con Hủy lại: hàng đã vào
Hủy chỉ còn một lối ra là **phiếu xuất hủy** kèm biên bản.

### 11.1. Luồng theo góc người dùng

Ví dụ (dữ liệu giả): kho con *DEGOCT › Bao bì* có 4.000 vỏ chai CHT0151 (35 cái móp) và 120 nhãn NHN0210 (100 nhãn in lệch màu), phát hiện
lúc kiểm đầu ca.

| Ai | Bước | Thấy gì |
|---|---|---|
| Điều phối, QA hoặc thủ kho | 1. Màn 2 *Chi tiết kho vật lý DEGOCT* › chọn kho con *Bao bì* (hoặc màn 8 *Tồn kho*, cách xem *mỗi mã mỗi kho con*, lọc kho con *DEGOCT › Bao bì*). **Tick** dòng CHT0151 và NHN0210 | Thanh trên bảng hiện *Đã chọn 2 dòng* và nút **Chuyển hủy** |
| | 2. Bấm **Chuyển hủy** | Hộp *Lập phiếu chuyển hủy*: kho con đi *DEGOCT › Bao bì*, kho con đến *DEGOCT › Hủy* (máy chọn, chỉ đọc); bảng hai dòng, ô số lượng **điền sẵn bằng hết tồn** (4.000 và 120), sửa được, không lớn hơn tồn; dòng nào đang bằng hết tồn có nhãn vàng *Hủy hết tồn của dòng*; dưới bảng luôn hiện **Tổng: N cái, giá trị X đ** (giá trị chỉ hiện với người có `stock_value.read`), đổi số là tổng đổi theo; ô **Lý do** bắt buộc |
| | 3. Sửa số (vỏ chai còn 35, nhãn còn 100; tổng đổi từ *4.120 cái, 8.014.400 đ* thành *135 cái, 82.000 đ*), gõ lý do, bấm **Lập phiếu** | Phiếu chuyển dạng hủy **nháp** PC20170, hai dòng. Hàng **chưa** đổi chỗ. Chuông báo thủ kho DEGOCT *Phiếu kho PC20170 chờ xác nhận* |
| Thủ kho DEGOCT | 1. Bấm chuông, mở PC20170 | Biểu mẫu phiếu, dòng hàng có tồn trước / sau |
| | 2. Bấm **Xác nhận** | Hộp xem trước: *Bao bì* vỏ chai 4.000 → 3.965, *Hủy* 0 → 35 |
| | 3. Bấm **Xác nhận** trong hộp | Hàng vào *DEGOCT › Hủy*; in mẫu 7 (*Phiếu chuyển hàng chờ hủy*) để ký |

Số mặc định giữ **bằng hết tồn** vì chủ dự án muốn nhanh (A1 chốt 15/12, bản rà N8); chống nhầm bằng tổng số lượng, tổng giá trị luôn hiện,
nhãn *Hủy hết tồn* và bước xác nhận của thủ kho (người xác nhận khác người lập theo luật 21 nếu bật cấu hình). Ô cấu hình đó **bật sẵn**
(`rules.py:74-76`), nên thủ kho tự bấm *Chuyển hủy* thì không tự xác nhận được: người khác (quản lý kho) xác nhận; bài HDSD ghi rõ (bản rà
lượt 2 G11).

Kho tổng ở màn kho giảm 35 vỏ chai (Hủy không tính vào tổng), báo cáo kế toán vẫn tính giá trị tới khi xuất hủy (plan 3.3).

### 11.2. Luật chọn dòng

| Luật | Vì sao |
|---|---|
| Chỉ chọn dòng của **một kho con** và **một công ty** mỗi lần. Đã chọn một dòng thì ô chọn của dòng thuộc kho con khác, công ty khác mờ đi, rê chuột hiện *Chỉ chọn dòng của cùng một kho con và một công ty* | Phiếu kho có một kho đi ở đầu phiếu và một công ty (plan 4.3 C1); một lần chọn là đúng **một** phiếu, không cần tách phiếu |
| Không có ô chọn ở: dòng của kho con **Hủy**, kho con của *Đang vận chuyển* và *Kho cảng*, dòng **hàng không phải của mình** (giữ hộ), dòng tồn bằng 0 | Hủy đã là đích; hàng đang đi xử lý bằng *Nhận hàng*; hàng của khách không vào Hủy của mình (luật 31) |
| Kho vật lý chưa có kho con Hủy: nút **Chuyển hủy** mờ, rê chuột hiện *DEGOCT chưa có kho con Hủy; thêm ở màn Danh mục kho*. Nhiều kho con Hủy: lấy kho con Hủy đứng trước, ô kho con đến trong hộp cho đổi giữa các kho con Hủy | Không đoán |
| Nút hiện với người có `stock_doc.create` trong phạm vi (thủ kho chỉ ở kho mình, như cụm b) | |
| **Đổi trang, đổi bộ lọc, đổi kho con: bỏ hết ô đã chọn** (bảng phân trang ở máy chủ) (bản rà G8) | Không giữ dòng của trang khác mà người dùng không còn thấy |
| Số lượng mặc định bằng tồn **lúc mở hộp**; lúc lập phiếu máy kiểm lại, vượt tồn thì báo ngay tại dòng. Xác nhận phiếu vẫn kiểm tồn như mọi phiếu (luật 7) | Giữa lúc lập và lúc xác nhận có thể có phiếu khác |

### 11.3. Đường API

`POST /api/stock/docs/scrap-draft` (mới), quyền `stock_doc.create` trong phạm vi (cùng luật kho mình với `POST /docs`). Vào
`ScrapDraftIn {company_id, from_sub_id, to_sub_id?, doc_date?, note (bắt buộc, tối đa 500), lines[{product_id, brand_id, condition, lot_id,
owner_type, owner_id, qty}]}` (khóa dòng tồn như bảng tồn kho con trả; tối đa `MAX_DOC_LINES` dòng). Máy lập **một** phiếu chuyển **nháp**:
loại nhập xuất **Chuyển chờ hủy** (`CHUYEN_HUY`, thêm vào `reason_seed.py`, chỉ chèn thêm), kho nhận là kho con Hủy (hoặc `to_sub_id` nếu
là kho con Hủy cùng kho vật lý), `transfer_kind` 2 (máy xếp như cũ), ghi chú là lý do; báo chuông người xác nhận. Ra: phiếu vừa lập. Lỗi 400:
kho con đi là Hủy, Giữ hộ hoặc kho hệ thống; kho vật lý không có kho con Hủy; `to_sub_id` không phải kho con Hủy cùng kho vật lý; dòng hàng
không phải của mình; số lượng vượt tồn; thiếu lý do. Đường gần giống `POST /docs/internal-move` nhưng **không** tự xác nhận.

Xác nhận, xóa nháp, in dùng đường sẵn có (`/confirm`, `DELETE /docs/{id}`, `/print` mẫu 7). Người xác nhận theo luật đang chạy: phiếu chuyển
do thủ kho **kho đi** xác nhận (`_get_approving_warehouse_id`), hoặc grant rộng có `stock_doc.approve`.

### 11.4. Hàng đã vào Hủy không ra được (luật 35, chặn)

| Lối | Hiện mã đang chạy | Sau khi đổi |
|---|---|---|
| Ghi nhận nội bộ từ Hủy (`POST /docs/internal-move`) | Đã chặn bằng luật 32; ghi chú G5 của phase-01 (*chưa chặn*) đã cũ | Giữ chặn; câu báo riêng của luật 35 |
| Phiếu chuyển từ Hủy sang kho con khác cùng kho vật lý (dạng hủy) | **Được** (luật 32 bản rà vòng 4 N4-1 cho *lấy hàng sửa xong ra dùng*) | **Chặn** |
| Phiếu chuyển từ Hủy sang kho vật lý khác | Chưa chặn (L4) | **Chặn** (luật 33 và 35) |
| Phiếu xuất từ Hủy loại khác *Xuất hủy* | Được | **Chặn**: chỉ loại *Xuất hủy* (`XUAT_HUY`) |
| Phiếu xuất hủy chưa có tệp đính kèm (biên bản) | Không kiểm | **Cảnh báo** *Phiếu xuất hủy chưa đính kèm biên bản tiêu hủy*, vẫn cho xác nhận (luật *kiểm tuân thủ chỉ cảnh báo*) |
| Phiếu điều chỉnh ở kho con Hủy (kiểm kê đếm lệch) | Được | Giữ (không phải đưa hàng ra chỗ khác) |
| **Hủy** phiếu đã xác nhận có **kho nhận là kho con Hủy** (phiếu hủy tự lập ngược lại = đưa hàng về) | Ai có `stock_doc.cancel` cũng hủy được | Chỉ người có quyền riêng **`stock_scrap.cancel`** trong phạm vi công ty của phiếu (mục 11.5). Xét theo kho nhận, không theo mã 2, để phiếu cũ mã 0 vào Hủy cũng qua cổng (bản rà G14) |
| Xóa phiếu chuyển hủy còn **nháp** | Được (người lập) | Giữ: chưa đổi tồn nên xóa bình thường |
| Phiếu hủy (`reverses_doc_id`) | Miễn mọi luật | Giữ miễn; cổng nằm ở đường *Hủy phiếu* |

Luật 35 đặt ở `stock/rules.py` (hàm mới `_check_scrap_exit`), áp cho mọi phiếu trừ phiếu hủy: kho đi là kho con loại Hủy thì chỉ được phiếu
**xuất** loại `XUAT_HUY` hoặc phiếu **điều chỉnh**. Câu báo: *Hàng ở kho con Hủy chỉ ra bằng phiếu xuất hủy kèm biên bản; không chuyển
ngược lại được*. Nhờ nằm ở hàm kiểm chung nên chặn được mọi lối ghi đang có (biểu mẫu, ghi nhận nội bộ, đường nhận); hiện chưa có nhập Excel
phiếu kho hay công cụ AI nào lập phiếu kho.

### 11.5. Quyền riêng để hủy phiếu chuyển hủy đã xác nhận

Chủ dự án chốt 15/12/2026: thủ kho thường **không** hủy được phiếu chuyển hủy đã xác nhận; **quản lý kho** hủy được khi lỡ tay, phiếu hủy
tự lập ngược lại, bắt ghi lý do, ghi nhật ký.

- **Khóa quyền mới `stock_scrap`**, hành động `cancel` (*Kho sản xuất › Hủy phiếu chuyển hủy đã xác nhận*). Không có hành động khác. Mã chỉ
  hỏi quyền, **không viết tên vai trò** nào; vai trò nào được thì gán ở màn Phân quyền. Seed: thêm vào vai *Kho sản xuất — Quản lý sản xuất*
  (`stock_manager`), phạm vi công ty. Vai thủ kho (mục 7.3) **không** có khóa này. Prod: tick tay (seed prod không ghi đè vai đã có).
- Khai đủ bảy sổ theo skill *them-entity-moi*: `permissions.py` (`ENTITIES`, `ENTITY_LABELS`), `scoping.py`
  (`SCOPE_FIELDS["stock_scrap"] = {"company": "company_id"}`, lọc trên `tab_stock_doc`), `entity_models.py` (`StockDoc`), `seed.py`,
  `permission-types.ts` và `permission-groups.ts` (nhóm Kho), nhãn hành động nhật ký nếu thêm mã mới. Khóa chỉ có cột công ty nên chỉ dùng
  phạm vi **công ty / tất cả**; phạm vi *của mình* không có nghĩa (bản rà lượt 2 G12).
- **Thêm `stock_scrap` vào `_SYS_ENTITIES` của `seed.py`** kèm chú thích như các khóa nhạy cảm khác (bản rà lượt 2 N-d). Không thêm thì vai
  *Quản lý thu mua* (`pur_manager`, `_PUR_MANAGER_PERMS` = mọi khóa trừ `_SYS_ENTITIES`, phạm vi tất cả) tự có quyền hủy phiếu chuyển hủy
  toàn hệ ở seed local và khi chạy `SEED_FORCE_SYNC` trên prod, trái quyết định *chỉ quản lý kho hủy được*. Bài canh
  `test_pham_vi_khai_du_b07.py` đổi theo (khóa Kho cũ vẫn ngoài `_SYS_ENTITIES`, riêng `stock_scrap` ở trong).
- Đường `POST /api/stock/docs/{id}/cancel` giữ cổng `stock_doc.cancel`; phiếu gốc có **kho nhận là kho con Hủy** thì kiểm thêm
  `stock_scrap.cancel` trong phạm vi công ty của phiếu (`scope_condition(StockDoc, "stock_scrap", ...)`). Thiếu: 403 *Phiếu đã đưa hàng vào
  kho Hủy; chỉ người có quyền hủy phiếu chuyển hủy mới hủy được*. Lý do bắt buộc (đã có). Nhật ký ghi như mọi lần hủy, thêm câu *đưa hàng ra
  khỏi kho Hủy*.
- Luật *người hủy khác người lập* giữ như cũ. Miễn trừ thủ kho tự hủy phiếu nhận (mục 7) **không** áp cho phiếu chuyển hủy.
- Giao diện: nút *Hủy phiếu* trên phiếu đó chỉ hiện khi `can('stock_scrap', 'cancel')`; hộp hủy ghi thêm dòng đỏ *Hàng sẽ ra khỏi kho Hủy
  về lại <kho con đi>*.

### 11.6. Lấy hàng ra khỏi kho Lỗi: ghi nhận nội bộ

A1 chốt 15/12/2026 (theo plan bản 0.5 mục 4.1): lấy hàng ra khỏi kho con **Lỗi** về kho con khác cùng kho vật lý (Dùng được, Chờ kiểm) là
**ghi nhận nội bộ**, một bước, không in. Lỗi sang Hủy vẫn là chuyển hủy (đích là Hủy). Lỗi sang Chờ kiểm bằng ghi nhận nội bộ thì hàng mang
tình trạng *Chờ kiểm*, đúng ý *đưa đi kiểm lại*. Tiền không lệch: phiếu chuyển giữ nguyên giá trị, tình trạng đổi theo kho con.

Ba điều giảm rủi ro mà bản rà nêu (L1, L2), không đổi quyết định:

| Rủi ro | Cách giảm |
|---|---|
| Mất dấu vết | Kho con đi là Lỗi thì máy gắn loại **Xử lý xong** (`XU_LY_XONG`, đã có) thay *Chuyển kho*. Danh sách phiếu **không ẩn** các phiếu này (bộ lọc mặc định ẩn ghi nhận nội bộ trừ loại *Xử lý xong*), nên thẻ kho con Lỗi và màn Phiếu kho vẫn thấy *đã lấy ra* |
| Quyền yếu hơn hôm nay | Người làm phải là **thủ kho của kho đó** hoặc người có phạm vi rộng: đường `internal-move` kiểm **có quyền `stock_doc.approve` trước** (thiếu thì 403 *Chỉ thủ kho <kho> hoặc người có quyền xác nhận mới lấy hàng ra khỏi kho Lỗi*), rồi mới kiểm phạm vi kho đó (`_ensure_in_scope(db, doc, user, "approve")`); làm ngược thì `doc_scope_error` trả chuỗi rỗng và ra câu chung (bản rà lượt 2 G10) |
| Ghi chú | **Không bắt buộc** (A1 chốt); ô ghi chú vẫn có |

Mã phải sửa: `doc_service.touches_defect` / `expected_transfer_kind` (chỉ kho con **đến** là Lỗi / Hủy, hoặc kho con **đi** là Hủy, mới thành
mã 2); `rules._check_transfer_kind` (luật 32: ghi nhận nội bộ chỉ cấm khi kho con đến là Lỗi / Hủy hoặc kho con đi là Hủy);
`controller.internal_move` (gắn loại, kiểm quyền); bộ lọc mặc định ở `list_stock_docs`; giao diện `internal-move-dialog.tsx` (thôi rẽ sang
phiếu chuyển khi đầu đi là Lỗi), chú thích `site-stock-panel.tsx` (*Lập phiếu chuyển ra* ở Lỗi đổi thành *Lấy ra*, ở Hủy thành *Lập phiếu
xuất hủy*). Lối biểu mẫu (lập phiếu chuyển tay từ Lỗi) vẫn còn và thành phiếu chuyển thường có bước xác nhận; giao diện chọn sẵn loại *Xử lý
xong*.

## 12. Duyệt sau khi xác nhận và thẻ lịch sử duyệt

Chủ dự án chốt 15/12/2026: duyệt dùng **luồng duyệt cấu hình được** của hệ (`backend/app/modules/approval/`), **không chặn hàng đi**; màn chi
tiết phiếu có thẻ **lịch sử duyệt**; ô ký in lấy từ lịch sử đó. Không thêm bảng, migration, khóa quyền (cấu hình luồng đã gác bằng
`approval_flow`). Chi tiết đối chiếu mã ở bản rà mục 9.

### 12.1. Nguyên tắc

- Phiếu **xác nhận trước, duyệt sau**. Kết cục duyệt **không đổi** `status`, không đổi sổ (bản rà D4).
- **YCMH không chạy trên bộ máy duyệt dùng chung** (bản rà D1): YCMH có bước duyệt riêng, ô ký lấy từ cột của phiếu. Phần lấy từ YCMH chỉ là
  **cách dựng ô ở máy chủ và ba chế độ in ở giao diện**. Tiền lệ cầu nối là `leave/approval_bridge.py`, `seal_request/approval_bridge.py`,
  `meeting_room/approval_bridge.py`.
- **Bật / tắt theo loại phiếu** bằng điều kiện của luồng trên bối cảnh phiếu (`doc_type`, `transfer_kind`, mã loại nhập xuất, kho,
  `source_type`, tổng tiền). Không luồng nào khớp thì không mở phiên: phiếu vẫn bình thường, ô kế toán, trưởng bộ phận để ký tay. Thêm công
  tắc cả loại `stock_doc` ở `ApprovalSwitch` (đã có, **mặc định tắt**): cầu nối kiểm công tắc **trước** khi gọi `start`; tắt thì không mở
  phiên, không ghi lỗi (bản rà lượt 2 G6).

### 12.2. Phiên gắn vào phiếu nào (bản rà D3)

| Phiếu | Phiên | Mở khi |
|---|---|---|
| **Chuyến giữa hai kho vật lý** | **Một phiên, gắn vào phiếu gửi** | Chuyến **xong** (mọi dòng còn phải nhận bằng 0), để kế toán xem cả hao hụt, hàng lỗi |
| Phiếu nhận, phiếu hao hụt của chuyến (dấu *lập bằng nút Nhận hàng*) | Không có phiên riêng | |
| Phiếu nhập, xuất, điều chỉnh, chuyển thường, chuyển dạng hủy | Mỗi phiếu một phiên | Phiếu được xác nhận |
| Ghi nhận nội bộ (mã 1), phiếu hủy (`reverses_doc_id` khác trống) | Không | |
| Phiếu máy lập từ ĐMH | Theo điều kiện `source_type` của luồng (mặc định quản trị không khai luồng cho loại này) | |

Cả hai tờ của bộ in lấy ô kế toán, trưởng bộ phận từ phiên của phiếu gửi.

### 12.3. Mở phiên ở đâu (bản rà D2)

- `stock/approval_bridge.start_review(db, doc, user)` gọi **sau** khi giao dịch ghi sổ đã commit, **ngoài** vòng thử lại `ConcurrentWrite`,
  bọc `try/except`, lỗi chỉ ghi log (`instance_service.start` tự `db.commit()` và ném 400 khi luồng chưa có bước hoặc đã có phiên).
- Chỗ gọi: cuối đường `/confirm` (phiếu một bước); cuối đường `/receive` khi chuyến vừa xong (phiếu gửi).
- Mở hỏng: khối `review` của phiếu trả `can_restart` = đúng, màn phiếu hiện nút **Gửi kiểm duyệt lại** (`POST .../start-review`).
- Người nộp của phiên = người bấm xác nhận (phiếu một bước) hoặc người bấm nhận lần cuối (chuyến); đổi id người dùng sang id nhân sự khi bộ
  máy cần.

### 12.4. Kết cục và hủy phiếu (bản rà D4, D7)

| Việc | Máy làm |
|---|---|
| **Duyệt** | Ghi lịch sử; ô in tương ứng có tên (mục 13.5) |
| **Từ chối** | Không đổi phiếu; báo chuông người lập và người hủy được phiếu (người có `stock_doc.cancel` phạm vi phiếu); họ tự hủy phiếu hoặc lập phiếu điều chỉnh |
| **Trả lại** | Không có nghĩa với phiếu đã xác nhận (không có đường *gửi lại*). **Chặn ở máy chủ**: cầu nối khai `on_returned` ném `HookVeto` (*Phiếu kho không có bước trả lại; dùng Từ chối hoặc Ghi ý kiến*); `fire` cuộn giao dịch lại nên phiên vẫn chạy. Giao diện cũng không hiện nút (mục 12.5) (bản rà lượt 2 N-e, A1 chốt) |
| **Rút** (người nộp, khi chưa ai ký) | Cho như mọi chứng từ (`action_service.withdraw`); rút xong khối `review` trả `can_restart`, hiện nút *Gửi kiểm duyệt lại* (bản rà lượt 2 G13) |
| **Phiếu bị hủy**, hoặc phiếu nhận / phiếu hao hụt của chuyến bị hủy làm chuyến mở lại, khi phiên **đang chạy** | **Đóng bằng hàm hệ thống** (dưới), không dùng `withdraw` của người nộp |
| Như trên, khi phiên **đã duyệt xong** | Giữ nguyên phiên và dấu vết; khối `review` báo `changed_after_approval` (*Dữ liệu phiếu đã đổi sau khi duyệt*). Chuyến xong lần nữa thì mở **phiên mới**; bản in lấy phiên mới nhất, chưa duyệt xong thì ô kế toán, trưởng bộ phận trống |
| Phiên đã bị từ chối | Giữ nguyên phiên và dấu vết. Sau đó dữ liệu phiếu đổi (chuyến mở lại rồi xong lần nữa) thì mở **phiên mới** như ca đã duyệt xong (A1 chốt 15/12 khi lập trình) |

**Hàm đóng phiên của hệ thống** (bản rà lượt 2 C-b, A1 chốt). `action_service.withdraw` chỉ cho người trình và chỉ khi chưa ai duyệt
(`action_service.py:241-248`), trong khi người hủy phiếu kho là quản lý kho và kế toán có thể đã ký bước đầu; dùng nó thì việc hủy bị 403
hoặc phiên vẫn chạy trên phiếu đã hủy. Thêm ở phân hệ Duyệt:

- `approval/action_service.close_by_source(db, instance, reason, actor_user_id)`: chỉ chạy với phiên **đang chạy**; hủy các việc đang chờ
  (`_cancel_pending_tasks`), đặt trạng thái phiên **Đã rút** (mã 5 đang có, không thêm mã), ghi một dòng dấu vết hành động rút kèm câu
  *Phiếu kho đã hủy: PC20140, lý do ...* (hoặc *Chuyến mở lại do hủy phiếu nhận PC20151*); **không** đòi người trình, cho cả khi đã có người
  ký; không gọi `fire` (phiếu đã hủy rồi, không còn gì để hook làm). Bài kiểm riêng ở phân hệ Duyệt.
- `stock/approval_bridge.close_review(db, doc, reason, user)`: tìm phiên mới nhất của phiếu (với phiếu nhận, phiếu hao hụt: của phiếu gửi),
  gọi hàm trên. Chạy **sau khi** giao dịch hủy phiếu đã commit, bọc `try/except`, lỗi chỉ ghi log (như mở phiên ở 12.3); lỡ hỏng thì khối
  `review` vẫn chỉ ra phiên còn chạy trên phiếu đã hủy để quản trị rút tay.

**Lượng việc:** kho có hàng chục phiếu mỗi ngày. Đợt này: không khai thư (`register_task_mailer`) cho `stock_doc`; quản trị bật luồng thử ở
**một** nhóm phiếu trước (gợi ý: chuyến giữa hai kho và phiếu hao hụt, đưa vào chi phí). Màn *Phiếu chờ kế toán xem* chọn nhiều, duyệt nhiều
phiếu một lần để đợt sau; tới lúc đó ô kế toán trên đa số tờ in để ký tay.

### 12.5. Thẻ lịch sử duyệt trên màn chi tiết phiếu

Thẻ mới dưới phần dòng hàng của màn 6, gồm hai phần (bản phác, mục 8):

1. **Các bước kho** (đọc từ phiếu, không phải bước của luồng): *Lập phiếu* (người, giờ), *Xác nhận xuất* (`posted_by`, `posted_at` của phiếu
   gửi), *Nhận hàng* (người, giờ, số phiếu nhận từng lần). Phiếu một bước: *Lập phiếu*, *Xác nhận*.
2. **Các bước duyệt**: thẻ dùng chung `approval/components/approval-trail-card.tsx` (nhận `instanceId` của phiên mới nhất, đọc
   `GET /api/approvals/of/stock_doc/{id}` và `/{id}/trail`), gắn `hidePrint` vì phiếu kho có bản in riêng: tên bước, người duyệt,
   lúc nào, kết quả, ý kiến. Thẻ **không** có nút duyệt. Chưa có phiên hoặc phiên đã rút: dòng xám *Phiếu này chưa vào luồng duyệt* kèm nút
   *Gửi kiểm duyệt lại* khi `can_restart`. Phiên đã duyệt mà dữ liệu đổi: dòng vàng *Dữ liệu phiếu đã đổi sau khi duyệt*.

**Nút Duyệt / Từ chối nằm ngay trên màn phiếu** (bản rà lượt 2 N-e, A1 chốt): thanh nút đầu màn chi tiết phiếu (cạnh *In phiếu*) có
**Duyệt** và **Từ chối** khi người xem có việc đang chờ trong phiên mới nhất (`review.my_task_id`); bấm mở hộp duyệt chung
`approval/components/approval-action-dialog.tsx` như `document-approval-tab.tsx:318`. Hộp duyệt chung đổi để nhận **danh sách thẻ theo
entity**: với `stock_doc` chỉ *Duyệt*, *Từ chối*, *Ghi ý kiến* (không *Trả lại*), câu hậu quả của *Từ chối* là *Phiếu kho giữ nguyên; người
lập và quản lý kho được báo* (không phải *phải làm phiếu mới*). Hộp việc chờ duyệt dùng cùng hộp nên cũng đúng.

Màn 5 thêm cột **Kiểm duyệt** đọc `GET /api/approvals/steps?entity=stock_doc&ids=` (không thêm cột vào `tab_stock_doc`).

### 12.6. Người duyệt và quyền đọc (bản rà D5, D6)

- **Hàm đọc bắt buộc** (`register_reader`): dùng `scope_guard.load_scoped_doc(..., "read")`; người đang được giao việc trong phiên của phiếu
  cũng đọc được **thẻ lịch sử**. Thiếu hàm này thì `can_read` trả đúng cho mọi người và lộ dấu vết.
- **Người duyệt mở phiếu** (bản rà lượt 2 N-f, A1 cho tự quyết): chọn **luật cấu hình**, không nới đường API. Người được khai vào bước duyệt
  của luồng `stock_doc` phải có `stock_doc.read` và `stock_doc.print` phạm vi công ty (ví dụ gán vai *Kho sản xuất — Kế toán kho*, hoặc thêm
  hai quyền đó cho trưởng bộ phận). Lý do: `GET /docs/{id}`, `/print` và route giao diện của phân hệ Kho đều gác theo `stock_doc`; nới
  như nghỉ phép phải bỏ `require` khỏi route, tự kiểm bên trong và gác lại route giao diện, đụng ba chỗ đang chạy cho một ca cấu hình tránh
  được. Bài HDSD phần cấu hình luồng ghi rõ; màn cấu hình luồng không chặn. Tiền vẫn che theo `stock_value`.
- **Người duyệt đúng công ty:** dùng **luồng riêng từng pháp nhân** (`company_id` trên luồng) với người cụ thể cho bước kế toán. Không dùng
  cách *theo vai trò* (không lọc công ty) hay *người có quyền duyệt* (trả thủ kho, quản lý). Bước trưởng bộ phận cũng khai **người cụ
  thể**, không dùng *trưởng bộ phận người nộp*, *quản lý trực tiếp*, *lên N cấp* (người nộp là thủ kho nên ra người dễ thiếu quyền đọc
  phiếu; bản rà lượt 3 G18, bài HDSD [05-hdsd-vai-thu-kho.md](../../chuc-nang/05-hdsd-vai-thu-kho.md)). Một công ty duy nhất thì *theo vai
  trò* dùng được.
- Bước chỉ nhận thông báo (`NODE_CC`) không lên ô in.

### 12.7. Chỗ phải khai

| Chỗ | Thêm gì |
|---|---|
| `backend/app/modules/stock/approval_bridge.py` (mới) | `ENTITY = "stock_doc"`; `entity_context(doc)`; `start_review` (kiểm `ApprovalSwitch` trước); `close_review`; `register(...)`: ba kết cục không đổi phiếu, `on_returned` ném `HookVeto`; `register_subject`; `register_reader`; `register_task_notify_filter` nếu chỉ báo một người; nạp lúc khởi động như các cầu nối khác |
| `approval/action_service.py` | Hàm mới `close_by_source` (mục 12.4), bài kiểm riêng |
| `approval/task_notification.py` | `ENTITY_LINKS["stock_doc"] = "/inventory/docs/{id}"`; `ENTITY_LABELS["stock_doc"]` phía máy chủ (bài canh `test_nghi_phep_thong_bao_duyet.py`, bản rà lượt 2 G6) |
| `frontend-v2/src/modules/approval/components/approval-action-dialog.tsx` | Danh sách thẻ và câu hậu quả theo entity (mục 12.5) |
| `frontend-v2/src/modules/approval/helpers/entity-link.ts` | `ENTITY_LABELS.stock_doc`, `ENTITY_ROUTES.stock_doc` |
| `frontend-v2/src/modules/approval/hooks/use-approvals.ts` | Khóa truy vấn của kho để duyệt xong thì màn phiếu nạp lại |
| `frontend-v2/src/modules/approval/config/condition-fields.ts` | `CONDITION_FIELDS_BY_ENTITY.stock_doc` (loại phiếu, kiểu chuyển, loại nhập xuất, kho, nguồn, tổng tiền), khớp `entity_context` |
| `stock/print_signature_cells.py` (mới) | Dựng ô ký ở máy chủ (mục 13.5) |
| Màn chi tiết phiếu kho | Thẻ lịch sử duyệt, nút *Duyệt / Từ chối* trên thanh nút, nút *Gửi kiểm duyệt lại* |

## 13. Mẫu in

### 13.1. Cơ chế (dùng lại, không làm mới)

| Phần | Dùng lại gì |
|---|---|
| Trang in | Mẫu trang của `procurement/pages/purchase-request-print-page.tsx` (thanh chọn mẫu) và `purchase-order-print-page.tsx` (trang đứng ngoài `ModuleLayout`, thanh nút *In / Lưu PDF*, *Đóng*; `window.print()`; CSS khổ A4 dọc) |
| Ô chọn mẫu | Cách của YCMH: **một ô *Mẫu in*** chia nhóm (như nhóm *Phiếu chung* / *Tách theo NCC*, `encodePrintChoice`): mỗi nhóm là một mẫu phiếu được phép (mục 13.2), trong nhóm có ba chế độ (mục 13.3). Tham số URL `template` (số `StockPrintTemplate`) + `mau` (chuỗi chế độ như YCMH) |
| Ba chế độ | Chỉ dời **ba mẫu chung** của `PRINT_TEMPLATES` (`normal-signed`, `normal-unsigned`, `tax`) và hàm giải mã của chúng từ `procurement/utils/purchase-request-print-template.ts` sang `src/shared/print/`; hai mẫu riêng của thu mua và `resolvePrintTemplate` đọc `ALL_PRINT_TEMPLATES` **ở lại** `procurement/`, nhập ba mẫu chung từ `shared/print/` (bản rà lượt 2 G5). Áp chế độ lên ô ký bằng hàm nhỏ của kho `apply-stock-print-mode.ts` (cùng luật `blank = taxMode \|\| !showSignature` của `resolvePrintSignatureCells`) |
| Gác quyền trang | Đường **`/print/stock-doc/:id`**, đứng ngoài `ModuleLayout` như mọi trang in: khóa `appRoutes.inventory.stockDocPrint(id)` trả `/print/stock-doc/{id}` ở `shared/constants/app-routes.ts`, `guardedPrintLazy` ở `app/router/app-router.tsx`, dòng `PRINT_ROUTE_ACCESS` `{entity: 'stock_doc', action: 'print'}` ở `app/router/print-route-access.ts`. Bài canh `print-route-guard.test.tsx` (NF-20) gom đường `/print/` và đòi khớp hai chiều (bản rà G7, lượt 2 N-g) |
| Ô ký | Component `procurement/components/purchase-order-print-signature-box.tsx` (props `title, hint, dateLine, signature, name`, chiều cao `h-28`) dời sang `src/shared/print/print-signature-box.tsx`; hai chỗ đang dùng (`purchase-order-print-goods-form.tsx`, `purchase-order-print-order-form.tsx`) nhập lại. Kiểu dữ liệu ô của kho `StockPrintCell {key, role, name, signature, signed_at}` khai riêng ở kho (không dời kiểu `PrintSignatureCell` của YCMH) |
| Tiền bằng chữ | `shared/utils/number-to-vietnamese-words.ts` |
| Ảnh chữ ký | `core/audit.py` `resolve_signature` (theo id người dùng: người lập, người xác nhận, người nhận) và `resolve_signature_by_employee` (người duyệt theo id nhân sự) |
| Đầu trang | Khối đầu trang của bản in ĐMH (`purchase-order-print-order-form.tsx` dòng 31-33): tên công ty in đậm, *Địa chỉ*, *Mã số thuế* (mục 13.4) |
| Dữ liệu in | Một đường máy chủ riêng: máy chủ quyết bộ ô, tên, ảnh; giao diện chỉ áp chế độ và vẽ |

### 13.2. Danh sách mẫu và mẫu nào in từ phiếu nào

Mẫu mở sẵn theo loại phiếu, kiểu phiếu chuyển và loại nhập xuất; người in đổi được sang mẫu khác **trong cột Đổi được**. Bộ số này khác bộ
số của tệp 04 (04: số 6 là *Phiếu yêu cầu xuất hóa đơn*, số 9 là *3.1 PHIẾU NXC*); tệp 04 bản 0.2 ghi bảng đối chiếu hai bộ số (bản rà G3).

| Mã `StockPrintTemplate` | Mẫu | Theo sheet | Mở sẵn cho | Đổi được sang |
|---|---|---|---|---|
| 1 | Phiếu đề nghị xuất kho | VTBB › *4.Phiếu đề nghị xuất* | Phiếu xuất: cho tặng, mẫu thử, hủy, khác, xử lý hàng lỗi, trả nhà cung cấp, sản xuất theo đơn (tới khi có mẫu đợt 2) | 4, 5, 8 |
| 2 | Phiếu đề nghị nhập kho | VTBB › *5. Phiếu đề nghị nhập* | Mọi phiếu nhập | 8 |
| 3 | Phiếu đề nghị chuyển kho | VTBB › *6. Phiếu đề nghị chuyển*; QLDL › *Phiếu chuyển kho* | Phiếu chuyển thường (`transfer_kind` 0): đổi thương hiệu, đổi lô trong một kho, từ Kho cảng về; phiếu một bước cũ | 8 |
| 4 | Phiếu đề nghị đưa vào chi phí | VTBB › *7.Phiếu đề nghị đưa vào chi phí* | Phiếu xuất: đưa vào chi phí, hao hụt (gồm **phiếu hao hụt khi vận chuyển**) | 1, 8 |
| 5 | Phiếu đề nghị xuất bán hàng nội bộ | VTBB › *2.Phiếu đề nghị xuất bán nội bộ* | Phiếu xuất: bán nội bộ, bán cho nơi gia công | 1, 8 |
| **6** | **Bộ phiếu xuất kho và phiếu nhập kho** (chuyển giữa hai kho vật lý) | Điều phối thành phẩm › *3.1 PHIẾU NXC*; QLDL › *Phiếu chuyển kho* | Phiếu gửi (mã 3): **hai tờ**. Phiếu nhận (4): tờ phiếu nhập kho của chính phiếu nhận | 3 |
| 7 | Phiếu chuyển hàng chờ hủy / hàng lỗi | Không có sheet (mẫu mới, bố cục theo mẫu 3) | Phiếu chuyển dạng hủy (mã 2), kể cả phiếu lập bằng nút *Chuyển hủy* | 3 |
| 8 | Phiếu kho (mẫu chung) | Không có sheet | Phiếu điều chỉnh, phiếu hủy | (chỉ mẫu này) |

*Ghi nhận nội bộ* (mã 1, kể cả ra khỏi Lỗi) **không có nút in** (plan 4.1); gõ đường dẫn vẫn in được bằng mẫu 8.

### 13.3. Ba chế độ in

Như bản in YCMH (`PRINT_TEMPLATES`): ở YCMH, *Không chữ ký* xóa tên và ảnh ở mọi ô ký; *Mẫu thuế* xóa tên, ảnh **và** bốn dòng thông tin
người đề xuất (Người đề xuất, Chức vụ, Bộ phận, Trưởng phòng ban; `purchase-request-print-page.tsx` dòng 301-304). Phiếu kho có thêm vài thứ
nội bộ, nên Mẫu thuế của phiếu kho xóa thêm các thứ đó để **khác** Mẫu thường không chữ ký (bản rà D9):

| Phần trên tờ | Mẫu thường có chữ ký | Mẫu thường không chữ ký | Mẫu thuế |
|---|---|---|---|
| Ô ký: tên, ảnh chữ ký | In sẵn | Trống | Trống |
| Ô ký: giờ (*Xác nhận 15/12 08:40*); ô *Người lập* không in giờ (chủ dự án chốt 15/12) | In | Trống | Trống |
| Dòng thông tin người: Người lập, Bộ phận, Chức vụ (mẫu 6); Họ tên người đề nghị, Bộ phận, Chức vụ (mẫu 3); khối *Thông tin chung* (mẫu 4) | In | In | **Trống** (giữ nhãn) |
| Ghi chú dòng, ghi chú lúc nhận, dòng *Lý do* chi tiết của phiếu | In | In | **Bỏ ghi chú dòng và ghi chú lúc nhận**; *Lý do* chỉ còn tên loại nhập xuất |
| Số các phiếu con (*nhận: PC20151, PC20152, PX20153*), dòng phụ *chuyến PC20140*, cột *Xử lý phần thiếu*, cột *Kho con nhận* | In | In | **Bỏ** (chỉ còn số phiếu chính) |
| Dòng *Bản đi đường* / chữ *NHÁP* | In | In | In (phiếu nháp, bản đi đường vẫn phải nhận ra) |
| Đầu trang công ty (tên, địa chỉ, mã số thuế), kho xuất / nhập, người nhận / giao hàng (bên ngoài), tài xế, xe, số chứng từ gốc | In | In | In |
| Giá, thành tiền, bằng chữ | Theo công tắc *In giá* (mục 13.8), không gộp vào ba chế độ | | |

Mặc định: *Mẫu thường có chữ ký*. Máy chủ luôn gửi đủ tên, ảnh, giờ; giao diện xóa theo chế độ (như YCMH).

### 13.4. Ô chung của mọi mẫu

| Ô | Lấy từ |
|---|---|
| **Đầu trang: công ty** | **Công ty của phiếu** (`company_id`, công ty xuất ra; phiếu nhận lấy công ty của phiếu gửi, cũng là công ty của nó): tên in đậm, dòng *Địa chỉ*, dòng *Mã số thuế*, theo đúng khối đầu trang của bản in ĐMH (`purchase-order-print-order-form.tsx` dòng 31-33; `tax_code` trống thì bỏ dòng). Chủ dự án chốt 15/12: **bỏ dòng *Đơn vị*** (thương hiệu) trên mọi mẫu |
| Thương hiệu | Không in ở đầu phiếu. Phiếu có dòng đổi thương hiệu (phiếu chuyển, bộ hai tờ) thì bảng có thêm cột **Thương hiệu** ghi *DEGO → IDA* từng dòng; không dòng nào đổi thì không có cột. Ghi chú thiết kế: công ty và thương hiệu hiện là hai bảng (`tab_company`, bảng thương hiệu) nhưng thực chất là một, sau này sẽ nối; đợt này in theo công ty của phiếu |
| Tiêu đề | Theo mẫu (mục 13.6, 13.7) |
| Ngày | `doc_date`; phiếu nháp in ngày lập kèm chữ *(nháp)* |
| Số | `doc_no` (trống thì `code`), ví dụ `PC20140`; phiếu nháp in *PC20140 (nháp)* |
| Dòng hàng: STT, mã, tên, ĐVT | Dòng phiếu, danh mục sản phẩm, đơn vị tồn |
| Số lượng yêu cầu / thực | `qty_requested` (trống thì bằng `qty`) / `qty`. Phiếu nháp: cột *thực* để trống cho viết tay |
| Số thùng, số lô, ngày sản xuất | `pack_qty`; lô của dòng (`lot_no`, `mfg_date`) |
| Đơn giá, thành tiền, tổng, bằng chữ | `unit_cost`, `amount` của dòng; chỉ khi in có giá (mục 13.8) |
| Ghi chú dòng | `note` của dòng (Mẫu thuế bỏ) |
| Số chứng từ gốc kèm theo | `source_code`, kèm `invoice_no` nếu có; có ở chân **mọi** mẫu, kể cả bộ hai tờ |
| Chữ *NHÁP* | Phiếu `status` = 1: chữ to nghiêng mờ giữa trang và dòng *Phiếu chưa xác nhận, số lượng và giá là tạm tính* |

### 13.5. Ô ký lấy từ đâu (`stock/print_signature_cells.py`)

Máy chủ trả mỗi ô `{key, role, name, signature, signed_at}`. Chưa có người thì cả ba trống để ký tay. Không còn điều kiện *người xác nhận
phải là thủ kho được gán*: in **người bấm** (chủ dự án chốt 15/12; quản lý nhận thay thì ô *Thủ kho nhập* in tên quản lý, bản rà D10).

| Ô | Nguồn |
|---|---|
| Người lập | `created_by` của phiếu (phiếu gửi với bộ hai tờ); phiếu máy lập thì trống. **Không in giờ lập** (`signed_at` trống; chủ dự án chốt 15/12) |
| **Thủ kho xuất** | `posted_by`, `posted_at` của phiếu gửi (**người bấm Xác nhận xuất**) |
| **Thủ kho nhập** | `posted_by`, `posted_at` của các phiếu nhận (**người bấm Nhận hàng**); nhiều người thì nối dấu phẩy, ảnh của người nhận lần cuối |
| Thủ kho (mẫu một kho: 1, 2, 7) | `posted_by` của phiếu |
| Thủ kho xuất, Thủ kho nhập (mẫu 3, phiếu một bước) | Cả hai ô in cùng `posted_by` (một người bấm cho cả hai đầu) |
| **Kế toán**, *TP/BP liên quan* | Việc **đã duyệt** cuối cùng của bước có vai *Kiểm tra* (`ROLE_CHECK`) trong **phiên mới nhất** của phiếu (bộ hai tờ: của phiếu gửi; một phiếu có thể có nhiều phiên do mở lại chuyến hay *Gửi kiểm duyệt lại*, bản rà lượt 2 G8). Phiên mới nhất đã rút hoặc chưa tới bước đó: trống |
| **Trưởng bộ phận**, *TP/BP đề xuất* | Việc đã duyệt cuối cùng của bước **đầu tiên** có vai *Phê duyệt* (`ROLE_APPROVE`) |
| *Giám đốc* (mẫu 4) | Việc đã duyệt của bước *Phê duyệt* **cuối cùng** khi phiên có từ hai bước *Phê duyệt*; không có thì trống |
| *Người duyệt* (mẫu 5) | Bước *Phê duyệt* cuối cùng |
| Người nhận hàng, người giao hàng (mẫu 1, 2) | Chữ trên phiếu (`receiver_name`, `deliverer_name`), không ảnh |

Đọc theo **ảnh luồng lưu trong phiên** (`flow_snapshot`), nên sửa luồng sau không đổi tờ đã duyệt. Bước *Nhận bản sao* (`NODE_CC`) không lên ô.

### 13.6. Bộ hai tờ (mẫu 6) và luồng giấy

In từ phiếu gửi: **tờ 1 phiếu xuất kho** rồi **tờ 2 phiếu nhập kho**, mỗi tờ một trang A4 (ngắt trang giữa hai tờ). Bố cục đầu tờ theo
*3.1 PHIẾU NXC* (ô *Người lập, Bộ phận, Chức vụ*, *Phân loại*, *Kho xuất / Kho nhập*, *Tài xế / Xe nhận*, *Lý do*), bảng dòng theo cả hai sheet.

| Ô | Tờ 1 phiếu xuất kho | Tờ 2 phiếu nhập kho |
|---|---|---|
| Tiêu đề | PHIẾU XUẤT KHO | PHIẾU NHẬP KHO |
| Dòng phụ dưới tiêu đề | *Chuyển kho giữa hai kho vật lý, chuyến PC20140* | Như tờ 1 |
| Số | Số phiếu gửi | Số phiếu gửi kèm số các phiếu nhận, hao hụt (*PC20140 · nhận: PC20151, PC20152 · hao hụt: PX20153*) |
| Ngày | Ngày phiếu gửi (ngày xuất) | Ngày các phiếu nhận; chưa nhận: *Ngày nhận: ..../..../........* để viết tay |
| Người lập, bộ phận, chức vụ | Nhân sự yêu cầu (`requested_by`) hoặc người lập; bộ phận, chức vụ từ hồ sơ nhân sự | Như tờ 1 |
| Phân loại | Tên loại nhập xuất (*Chuyển kho*) | Như tờ 1 |
| Kho xuất / Kho nhập | *DEGOCT › Bao bì* / *AGRI* (hoặc *AGRI › Hàng DEGO* nếu người lập chọn kho con) | Kho xuất như tờ 1; kho nhập là các kho con nhận thật (*AGRI › Hàng DEGO; AGRI › Lỗi*) |
| Tài xế, xe | `driver_name`, `vehicle_no` | Như tờ 1 |
| Lý do | `note` của phiếu gửi | Như tờ 1, thêm ghi chú lúc nhận |
| Cột bảng | STT · Mã · Tên hàng · ĐVT · SL yêu cầu · **SL thực xuất** · SL thùng · NSX · Số lô · Đơn giá · Thành tiền · Ghi chú | STT · Mã · Tên hàng · ĐVT · **SL thực xuất** · **Nhận dùng được** · **Nhận lỗi** · **Chênh lệch** · **Xử lý phần thiếu** · SL thùng · Số lô · Đơn giá · Thành tiền (theo số nhận) · Ghi chú |
| Chưa nhận | | Cột *Nhận dùng được*, *Nhận lỗi*, *Chênh lệch*, *Xử lý* để trống viết tay |
| Chân tờ | Tổng cộng · bằng chữ · Số chứng từ gốc kèm theo · ngày | Như tờ 1 |
| Ô ký (5 ô, chủ dự án chốt 15/12) | Người lập · **Thủ kho xuất** · **Thủ kho nhập** · Kế toán · Trưởng bộ phận | Cùng năm ô, cùng thứ tự |

Cùng một người giữ cả hai kho thì **vẫn hai ô**, cùng một tên.

**Luồng giấy** (A1 chốt 15/12, bản rà N9):

| Bản | In lúc | Đánh dấu | Dùng làm gì |
|---|---|---|---|
| **Bản đi đường** | Phiếu gửi đã xác nhận, chuyến chưa nhận lần nào | Chân mỗi tờ một dòng in nghiêng: *Bản đi đường, in lúc xuất kho; bản lưu là bản in sau khi nhận hàng* | Theo xe; thủ kho A ký tay; thủ kho B ghi tay số nhận nếu cần, kẹp vào bản lưu |
| **Bản lưu** | Có ít nhất một phiếu nhận | Không dòng phụ; có số thực nhận | Kế toán lưu. Chế độ *có chữ ký*: ô thủ kho xuất, thủ kho nhập in sẵn tên và ảnh của người bấm, nên không cần thủ kho A có mặt ở kho đến |

Máy chủ tự chọn bản theo dữ liệu (chưa nhận thì bản đi đường). Phiếu nháp in chữ *NHÁP*, không phải bản đi đường.

In từ **phiếu nhận**: chỉ tờ 2, số liệu của riêng phiếu nhận đó (phiếu nhận vào Lỗi in tờ riêng, cột *Nhận lỗi* có số). Thanh nút có liên
kết *In cả bộ của chuyến* mở trang in phiếu gửi.

### 13.7. Các mẫu khác

| Mẫu | Đầu phiếu (theo sheet) | Cột bảng | Chân phiếu | Ô ký (trái sang phải) |
|---|---|---|---|---|
| 1 Đề nghị xuất kho | Công ty (tên, địa chỉ, mã số thuế) · PHIẾU ĐỀ NGHỊ XUẤT KHO · ngày · Số · Họ tên người nhận hàng (`receiver_name`) · Địa chỉ giao (`delivery_address`) · Lý do xuất kho (loại nhập xuất + `note`) · Xuất tại kho (*Kho › kho con*) | STT · Tên hàng · Mã số · ĐVT · SL yêu cầu · SL thực xuất · Đơn giá · Thành tiền · Ghi chú | Tổng cộng · bằng chữ · Số chứng từ gốc kèm theo · ngày | Người lập phiếu · Người nhận hàng · Thủ kho · Trưởng bộ phận (giữ như sheet; thực tế có khi chỉ hai người ký, cấu hình bộ ô theo mẫu để sau, mục 2) |
| 2 Đề nghị nhập kho | Như mẫu 1, đổi: PHIẾU ĐỀ NGHỊ NHẬP KHO · Họ tên người giao hàng (`deliverer_name`, trống thì `driver_name` kèm `vehicle_no`) · Lý do nhập kho · Nhập tại kho | Như mẫu 1, cột *SL thực nhập* | Như mẫu 1 | Người lập phiếu · **Người giao hàng** · Thủ kho · Trưởng bộ phận |
| 3 Đề nghị chuyển kho | Công ty (tên, địa chỉ, mã số thuế) · PHIẾU ĐỀ NGHỊ CHUYỂN KHO · ngày · Số · Họ tên người đề nghị, Bộ phận, Chức vụ · Phân loại · Kho xuất · Kho nhập | STT · Tên · Mã · ĐVT · SL yêu cầu · SL thực xuất · Đơn giá · Thành tiền · Ghi chú | Tổng cộng · Số chứng từ gốc kèm theo | Trưởng bộ phận · Người lập phiếu · Thủ kho xuất · Thủ kho nhập · Kế toán |
| 4 Đưa vào chi phí | Công ty (tên, địa chỉ, mã số thuế) · *Phiên bản, Ngày update* (chữ cố định) · PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ · Số · ngày · **Thông tin chung**: Người đề xuất, Chức vụ, Bộ phận, Trưởng phòng ban · **Mục đích và nội dung**: Nguyên nhân (`note`), Thời gian (`doc_date`), Nội dung (`cost_note`); phiếu hao hụt khi vận chuyển ghi thêm *Chuyến PC20140, từ DEGOCT tới AGRI* | STT · Tên hàng · Mã · ĐVT · Số lượng · Đơn giá · Thành tiền · Ghi chú | Tổng cộng · Số chứng từ gốc kèm theo | **Xét duyệt**: Giám đốc · TP/BP liên quan · TP/BP đề xuất · Người lập |
| 5 Xuất bán nội bộ | Công ty (tên, địa chỉ, mã số thuế) · PHIẾU ĐỀ NGHỊ XUẤT BÁN HÀNG NỘI BỘ · ngày · Xuất bán cho (`counter_company_id`) · Kho xuất · Kho nhận (kho của phiếu *nhập mua nội bộ* trỏ về; chưa có thì trống) | STT · Ngày yêu cầu · Mã · Tên · ĐVT · Số lượng · Đơn giá bán (`sale_price`) · Thành tiền bán (`sale_amount`) | Tổng cộng | Người duyệt · Người lập |
| 7 Chuyển hàng chờ hủy / hàng lỗi | Công ty (tên, địa chỉ, mã số thuế) · tiêu đề theo kho con đến: vào Hủy *PHIẾU CHUYỂN HÀNG CHỜ HỦY*; vào Lỗi *PHIẾU CHUYỂN HÀNG LỖI* (ra khỏi Lỗi là ghi nhận nội bộ, không in; ra khỏi Hủy không có) · ngày · Số · Kho vật lý · Từ kho con · Sang kho con · **Lý do** (`note`) | STT · Mã · Tên · ĐVT · Số lượng · Tình trạng trước → sau (*Dùng được → Lỗi*; không có tình trạng *Chờ hủy*, tên kho con *Hủy* đã ở đầu phiếu, bản rà G4) · Số lô · Đơn giá · Thành tiền · Ghi chú | Tổng cộng · bằng chữ · Số chứng từ gốc kèm theo | Người lập · Thủ kho · Người kiểm hàng (trống, ký tay) · Trưởng bộ phận |
| 8 Mẫu chung | Công ty (tên, địa chỉ, mã số thuế) · tên loại phiếu (*PHIẾU ĐIỀU CHỈNH KHO*, *PHIẾU HỦY*) · Số · ngày · Kho · Loại nhập xuất · Phiếu gốc (phiếu hủy) · Ghi chú | STT · Mã · Tên · ĐVT · Số lượng (có dấu) · Đơn giá · Thành tiền · Ghi chú | Tổng cộng | Người lập · Người xác nhận (`posted_by`) · Kế toán |

### 13.8. Che giá, công tắc *In giá*

- Người không có `stock_value.read` trong phạm vi công ty của phiếu (`_value_doc_ids` đã có): máy chủ **không gửi** giá, thành tiền, tổng
  tiền; trang in bỏ hẳn các cột đó, không có công tắc.
- Người có quyền: công tắc **In giá**. Mặc định **tắt** với mẫu 6 (tờ theo xe tới tay thủ kho kho đến, bản rà G5) và khi kho đi hoặc kho đến
  thuộc kho vật lý loại *Nơi gia công*; **bật** ở trường hợp khác. Tắt thì bỏ cột giá và dòng bằng chữ.
- Mẫu 5 (bán nội bộ) in **giá bán** (`sale_price`) theo cùng luật.

### 13.9. Trang in và đường dữ liệu

- Trang `/print/stock-doc/:id?template=<mã>&mau=<chế độ>` (`stock-doc-print-page.tsx` trong `modules/inventory/pages/`), mở ở tab mới
  từ nút **In phiếu** của màn chi tiết phiếu (hiện khi `can('stock_doc', 'print')`, không hiện với ghi nhận nội bộ).
- `GET /api/stock/docs/{id}/print?template=&show_value=` trả:
  `{template, templates[], company{name, address, tax_code}, doc{code, doc_no, is_draft, copy_kind, doc_date, doc_type, transfer_kind,
  reason_name, source_code, invoice_no, note, cost_note, driver_name, vehicle_no, receiver_name, deliverer_name, delivery_address,
  counter_company_name}, requester{name, department, position}, from_label, to_label, show_value, value_toggle{allowed, default_on},
  has_brand_change, sheets[{key, title, subtitle, number_line, date_line, to_label, footer_line, columns[], lines[...], total_qty, total_amount,
  signature_cells[{key, role, name, signature, signed_at}]}]}`. `copy_kind`: 1 bản lưu, 2 bản đi đường. `sheets` có hai phần tử với mẫu 6 in
  từ phiếu gửi, một phần tử với mẫu khác. Dòng: `no, product_code, product_name, unit_name, brand_label, qty_requested, qty, usable_qty, defect_qty,
  diff_qty, shortage_action_label, target_sub_name, pack_qty, lot_no, mfg_date, unit_cost, amount, note` (ô tiền là `null` khi không in giá).
  Máy chủ gửi đủ; chế độ in xóa phần nào là việc của giao diện (mục 13.3).
- Tiền bằng chữ tính ở giao diện bằng `numberToVietnameseWords(total_amount)`.

## 14. Chia việc và tiêu chí xong

Chia lại cho bốn người (A1 chốt 15/12 theo bản rà lượt 2 N-i): **máy chủ** một người, **giao diện phiếu** một người, **mẫu in** một người,
**vai thủ kho** một người. Mỗi người chỉ sửa đúng các tệp ghi dưới; tệp dùng chung có một chủ duy nhất, người khác cần đổi thì nhờ chủ tệp.

### 14.1. Thứ tự phụ thuộc

1. **Bước 0, hợp đồng dữ liệu** (Agent 2, làm trước, nửa ngày, đẩy riêng một commit trước mọi phần logic).
2. Song song sau bước 0: **Agent 2** phần A, A2 rồi phần duyệt; **Agent 3** giao diện phiếu dựng trên dữ liệu giả đúng kiểu của bước 0;
   **Agent 5** mẫu in dựng trên dữ liệu giả, đẩy sớm khóa route in để Agent 3 gắn nút *In phiếu*.
3. Agent 2 thứ tự trong phần mình: A, A2 trước; phần duyệt (cầu nối, đóng phiên, chặn *Trả lại*) sau, vì cần chỗ gọi trong `confirm`,
   `receive`, `cancel`; đường dữ liệu in làm sau cùng hoặc xen kẽ (chỉ đọc).
4. Agent 3 nối thật khi phần A và phần duyệt đã lên dev; Agent 5 nối thật khi đường dữ liệu in đã lên dev.
5. **Agent 4** làm vai `stock_keeper` khi xong việc giá kho đang làm và bước 0 đã gộp (cùng tệp `seed.py`).
6. A1 (phần E, tài liệu) chạy theo từng phần. Mỗi phần qua một lượt rà độc lập trước khi gộp (plan mục 12.2).

### 14.2. Bước 0: hợp đồng dữ liệu (Agent 2)

| Việc | Tệp |
|---|---|
| Bộ mã `TransferKind` 3, 4; `TransitShortageAction`, `TransitState`, `StockPrintTemplate` (mục 5.2); sinh bản TypeScript | `backend/app/core/stock_codes.py`, `status_catalog.py` / `code_sets.py` nếu cần, chạy `backend/scripts/gen_status_ts.py` (tệp sinh ở `frontend-v2`) |
| Schema Pydantic vào / ra: khối `transit`, `review`, `TransitReceiveIn`, `ConfirmLinesIn` (ô *Thực xuất*), `ScrapDraftIn`, dữ liệu in mục 13.9 | `backend/app/modules/stock/schema.py` |
| Đường API khai khung (trả 501 hoặc dữ liệu giả có đúng kiểu) để giao diện gọi thử | `backend/app/modules/stock/controller.py` |
| Khóa quyền `stock_scrap` đủ bảy sổ, `_SYS_ENTITIES`, gán `stock_manager` | `core/permissions.py`, `core/scoping.py`, `core/entity_models.py`, `seed.py` (chỉ hai chỗ này), `frontend-v2/.../permission-types.ts`, `permission-groups.ts` |
| `api.md` mục 6 | `doc/erp/kho/tai-lieu-ky-thuat/api.md` (`dung_bang_api.py`) |

Xong khi: `gen_status_ts.py` không lệch, `ruff` 0 lỗi, bài canh bảy sổ (`test_pham_vi_khai_du_b07.py` và bài khóa quyền của skill
*them-entity-moi*) xanh, `typecheck` frontend-v2 0 lỗi, `dung_bang_api.py --kiem` không lệch.

### 14.3. Ai sửa tệp nào

| Người | Phần | Được sửa (chủ duy nhất) |
|---|---|---|
| **Agent 2** | A: chuyển hai bước, hủy, khóa, Kho cảng, tiền (5.5), migration, chuông. A2: chuyển hủy, kho Hủy, ra khỏi Lỗi, luật 21, 32, 33, 35, 36, 37. Duyệt phía máy chủ: cầu nối, `start-review`, khối `review`, đóng phiên, chặn *Trả lại*. Đường dữ liệu in theo hợp đồng | `backend/app/modules/stock/` (**một mình** sửa `rules.py`, `controller.py`, `posting_service.py`; cùng `doc_service.py`, `transit_service.py`, `scope_guard.py`, `notify_service.py`, `opening_import.py`, `reason_seed.py`, tệp mới `transit_receive_service.py`, `approval_bridge.py`, `print_service.py`, `print_signature_cells.py`); migration `stock8xx_chuyen_hai_buoc`; `backend/app/modules/approval/action_service.py` (`close_by_source`), `task_notification.py`; bài kiểm backend của phần mình |
| **Agent 3** | C: màn chi tiết phiếu (ô *Kho đến*, *Xác nhận xuất* có cột *Thực xuất*, dải bốn bước, *Nhận hàng*, nút *Duyệt / Từ chối*, thẻ lịch sử duyệt, *Gửi kiểm duyệt lại*), màn 5 thẻ *Đang vận chuyển*, chọn nhiều và *Chuyển hủy* ở màn 2, màn 8, `internal-move-dialog.tsx` | `frontend-v2/src/modules/inventory/` **trừ** trang in và thư mục `components/print/`; `frontend-v2/src/modules/approval/` (`approval-action-dialog.tsx`, `helpers/entity-link.ts`, `hooks/use-approvals.ts`, `config/condition-fields.ts`) |
| **Agent 5** | Mẫu in (nửa in của B và D): dời ô ký và ba mẫu chung sang `shared/print`, trang `/print/stock-doc/:id`, tám mẫu, ba chế độ, công tắc *In giá* | `frontend-v2/src/shared/print/` (mới); `frontend-v2/src/modules/procurement/` **chỉ** các tệp in (`utils/purchase-request-print-template.ts`, `components/purchase-order-print-*.tsx`, `pages/purchase-request-print-page.tsx` phần nhập); `frontend-v2/src/modules/inventory/pages/stock-doc-print-page.tsx`, `inventory/components/print/`; `app/router/app-router.tsx` (dòng route in), `app/router/print-route-access.ts`, `shared/constants/app-routes.ts` (khóa `stockDocPrint`). Báo người đang sửa phân hệ Thu mua trước khi đẩy phần dời |
| **Agent 4** | Vai `stock_keeper` (mục 7.3), mô tả vai, bài kiểm quyền | `backend/app/seed.py` (sau bước 0), bài kiểm vai |
| **A1** | E: tài liệu | `doc/erp/kho/`, bài HDSD phần Kho, `kiem-thu/` |

### 14.4. Tiêu chí xong đo được

| Người | Bài kiểm phải xanh (tên tệp và ca) |
|---|---|
| **Agent 2**, phần A | `test/backend/test_chuyen_hai_buoc_cr810.py`: gửi rồi nhận đủ; dùng được + lỗi + hao hụt + còn đi đúng số và tiền, kể cả hai chuyến cùng dòng tồn khác giá; hủy phiếu gửi / phiếu nhận / phiếu hao hụt khi có chuyến khác cùng dòng tồn: mỗi chuyến giữ đúng tiền; **dòng tồn một chuyến có điều chỉnh giá trị, hủy phiếu gửi: bị chặn, hủy điều chỉnh rồi hủy được** (C-a); **lần nhận cuối khi dòng tồn có tiền lẻ: tổng `amount` hai bên của mỗi phiếu chuyển bằng nhau** (C-a); **điều chỉnh giá trị khi đã nhận một phần: phần vào tồn theo số còn phải nhận** (N-b); **hủy phiếu điều chỉnh trỏ dòng gửi sau khi chuyến đã nhận sau nó: bị chặn; chưa nhận: hủy được, tiền chuyến khác cùng dòng tồn không đổi** (N-j); **ô *Thực xuất* bấm lần hai sau cảnh báo vẫn giữ số đã sửa; dòng có đơn vị giao dịch sửa theo đơn vị đó** (G19, G20); phiếu hủy không hiện ở *Đang vận chuyển*, không nhận được; nhận vượt bị chặn; phiếu một bước giữa hai kho vật lý bị chặn, phiếu một bước cũ hủy được; **tạo rồi sửa nháp phiếu gửi giữ mã 3, xác nhận không bị luật 32 chặn** (N-a); Kho cảng một bước, thủ kho kho đến xác nhận được; lập tay, sao chép phiếu ra khỏi Đang vận chuyển bị chặn; điều chỉnh số lượng ở Đang vận chuyển bị chặn; hủy phiếu gửi đã nhận bị chặn; thủ kho kho đi không nhận được, thủ kho kho đến không xác nhận xuất được và không nhận chuông chờ xác nhận; thủ kho kho đến thấy phiếu nhận, phiếu hao hụt do quản lý nhận thay; thủ kho không thấy tiền; Kho tổng không đổi sau gửi, giảm đúng hao hụt; **ô *Thực xuất*: thủ kho kho đi không phải người lập sửa được, lớn hơn số phiếu hoặc vượt tồn bị chặn, `qty_requested` giữ nguyên** (N-h); migration chạy hai lần không đổi thêm, bỏ qua phiếu hủy và Kho cảng. `test/backend/test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` (mục 6, ba ca) xanh khi chạy với `CR810_MYSQL=1` trên MySQL local |
| **Agent 2**, phần A2 | `test_chuyen_huy_cr810.py`: chọn hai dòng ra một phiếu nháp đúng số, đúng kho con Hủy; vượt tồn, hàng giữ hộ, kho không có Hủy bị chặn; mọi lối ra khỏi Hủy bị chặn trừ xuất hủy và điều chỉnh; hủy phiếu vào Hủy đã xác nhận (mã 2 và mã 0 cũ): không có `stock_scrap.cancel` thì 403, có thì hàng về kho con đi; **phiếu chuyển lập tay vào Hủy với loại *Phát hiện lỗi*: người lập không tự xác nhận được khi bật luật 21** (N-c); **`pur_manager` không có `stock_scrap`** (N-d). `test_ra_khoi_kho_loi_cr810.py`: ghi nhận nội bộ ra khỏi Lỗi được với thủ kho kho đó, 403 câu riêng với người chỉ có `create` (G10); loại *Xử lý xong*; hiện trong danh sách mặc định; phiếu nháp mã 2 cũ bị chặn tới khi lưu lại |
| **Agent 2**, duyệt | `test_duyet_phieu_kho_cr810.py`: công tắc tắt hoặc không luồng khớp thì không mở phiên và phiếu vẫn xác nhận; mở phiên lỗi không làm hỏng xác nhận; chuyến chỉ một phiên, mở khi xong; phiếu hủy, ghi nhận nội bộ không mở phiên; kết cục không đổi `status`; **quản lý kho hủy phiếu có phiên đang chạy (kế toán đã ký bước 1): hủy được, phiên thành *Đã rút*, việc chờ bị hủy** (C-b); **phiên đã duyệt xong, hủy phiếu nhận: phiên giữ nguyên, `changed_after_approval`, chuyến xong lần nữa mở phiên mới** (C-b); **`POST .../return` với `stock_doc` trả lỗi, cả kiểu về người nộp và kiểu về một bước trước, phiên vẫn chạy** (N-e, G15); **phiên bị đóng do hủy phiếu nhận: *Gửi kiểm duyệt lại* bị chặn tới khi chuyến xong lần nữa** (G17); người ngoài phạm vi không đọc được `/of/stock_doc/{id}`. `test_dong_phien_he_thong_cr810.py` (phân hệ Duyệt): `close_by_source` không đòi người trình, chỉ đóng phiên đang chạy |
| **Agent 2**, dữ liệu in | `test_mau_in_phieu_kho_cr810.py`: mỗi loại phiếu ra đúng mẫu mở sẵn; thiếu `stock_value.read` không có trường tiền; **đầu trang có tên, địa chỉ, mã số thuế công ty của phiếu, không có trường thương hiệu ở đầu**; `has_brand_change` đúng; ô thủ kho in người bấm (cả quản lý nhận thay); cùng người hai kho vẫn hai ô; bản đi đường trước khi nhận, bản lưu sau khi nhận; ô kế toán / trưởng bộ phận lấy đúng bước theo vai của **phiên mới nhất**, đọc theo ảnh luồng |
| **Agent 3** | `typecheck`, `lint` 0 lỗi; `vitest src/modules/inventory` và `src/modules/approval` xanh, có bài: hộp nhận (thiếu bắt chọn cách, vượt số báo ngay tại dòng, *Đủ như phiếu*), hộp *Xác nhận xuất* (ô *Thực xuất* vượt số phiếu báo tại dòng), hộp chuyển hủy (tổng đổi theo số, đổi trang bỏ chọn), **hộp duyệt chung với `stock_doc` không có thẻ *Trả lại* và câu *Từ chối* đúng** (N-e), nút *Duyệt / Từ chối* chỉ hiện khi có `my_task_id`. Thử trên trình duyệt dev: mục 3, 3.5 với hai tài khoản thủ kho, mục 11.1, 11.6, duyệt một chuyến bằng **tài khoản người duyệt** (có `stock_doc.read`, mở được phiếu từ chuông, N-f) |
| **Agent 5** | Danh sách kiểm thay cho *khớp bản phác*: mỗi mẫu đủ ô theo 13.4 đến 13.7 (có bài vitest dựng từng mẫu từ dữ liệu giả); ba chế độ xóa đúng bảng 13.3 (bài vitest cho từng chế độ); bộ hai tờ có ngắt trang giữa hai tờ; **không còn dòng *Đơn vị*, đầu trang đúng khối ĐMH**; công tắc *In giá* mặc định đúng 13.8; bài canh NF-20 `app/router/print-route-guard.test.tsx` xanh; `vitest src/modules/procurement`, `src/shared/print`, `src/modules/inventory` (phần in) xanh sau khi dời; `typecheck`, `lint` 0 lỗi |
| **Agent 4** | `test_vai_thu_kho_cr810.py`: `stock_keeper` có đúng bảng mục 7.3, không có `stock_value`, `stock_scrap`, `stock_doc.cancel`, `export`, `stock.write`; seed chạy hai lần không đổi thêm; `seed_prod` tạo vai khi chưa có, không ghi đè vai đã sửa, không gán ai; thủ kho chưa gán kho không thấy phiếu, gán kho rồi xác nhận xuất (sửa *Thực xuất*) và nhận được ở kho mình; người có cả hai vai thủ kho và quản lý sản xuất hủy được phiếu nhận |
| **A1**, phần E | `api.md` (`dung_bang_api.py`); 01 (mã 3, 4, luật 21, 23, 33 đến 37, sửa 18, 32); 04 bản 0.2 (danh sách mẫu, bảng đối chiếu hai bộ số, bộ hai tờ, ba chế độ, đầu trang công ty); 05 (màn 2, 6, hộp nhận, hộp xác nhận xuất, thẻ lịch sử duyệt, mục 7); plan mục 4.6; 00 (*phiếu gửi*, *phiếu nhận*, *bộ hai tờ*, *bản đi đường*, *bản lưu*); ghi chú G5 của phase-01; bài HDSD phần Kho (giao vai thủ kho, người duyệt cần quyền đọc phiếu, luật 21 bật sẵn); kịch bản thử tay `kiem-thu/`. Xong khi `kiem_tai_lieu.py` 0 lỗi mới |

Xong chung theo năm điều của [tien-do-va-tieu-chi-xong.md](tien-do-va-tieu-chi-xong.md) mục 2; sau đó dòng 12c và 13 của tệp tiến độ đổi
trạng thái, lỗi L4 đóng.

## 15. Khác với cách làm hiện tại

| Hiện tại | Sau khi đổi | Cần ai xác nhận |
|---|---|---|
| ERP: chuyển giữa hai kho vật lý một bước, kho đến có hàng ngay khi kho đi bấm | Hai bước: xác nhận xuất, rồi kho đến bấm *Nhận hàng*. Hàng từ Kho cảng giữ một bước | Thủ kho, Điều phối |
| Sheet *3.1 PHIẾU NXC*: một tờ *Phiếu đề nghị nhập / xuất chuyển / chuyển kho*, ba ô ký (Kế toán, Trưởng bộ phận, Người đề nghị) | Bộ **hai tờ** phiếu xuất kho và phiếu nhập kho, năm ô ký (chủ dự án chốt 15/12) | Điều phối thành phẩm |
| Một tờ ký tay, đi theo xe | Bản đi đường theo xe; **bản lưu** in sau khi nhận, có tên và ảnh chữ ký của hai thủ kho | Điều phối, Kế toán |
| Kế toán, trưởng bộ phận ký tay trên giấy | Duyệt trên máy (luồng cấu hình được), tên in sẵn ở ô ký; chưa duyệt thì ký tay | Kế toán, Trưởng bộ phận |
| In một kiểu | Ba chế độ: có chữ ký, không chữ ký, mẫu thuế | Kế toán |
| Nhận thiếu ghi tay vào ghi chú | Gõ số dùng được, số lỗi; phần thiếu chọn còn đang đi hay hao hụt; máy lập phiếu | Điều phối, Kế toán |
| Hao hụt khi vận chuyển làm *phiếu đề nghị đưa vào chi phí* riêng | Máy lập phiếu xuất hao hụt; in bằng mẫu 4 từ chính phiếu đó | Kế toán |
| Sheet *5. Phiếu đề nghị nhập*: ô ký thứ hai là *Người nhận hàng* (chép từ mẫu xuất) | *Người giao hàng* | Điều phối nguyên liệu |
| Số chứng từ dạng *03NT-010125* | Số phiếu ERP (*PC20140*) | Đã chốt 11/12/2026 |
| Ô *Luồng hóa đơn*, *Xe nhận* lấy từ cột đã hỏng (`#REF!`) của sheet | *Luồng hóa đơn* chưa có (đợt 2, tệp 04 mục 4); xe lấy `vehicle_no` | Điều phối thành phẩm |
| Bản gửi nơi gia công có giá | Mặc định không in giá (công tắc), cả bộ hai tờ | Điều phối |
| ERP: hàng chờ hủy chuyển từng mã một; hàng ở kho con Hủy chuyển ra lại được | Chọn nhiều dòng một lần; hàng vào Hủy chỉ ra bằng phiếu xuất hủy; lỡ tay thì quản lý kho hủy phiếu | Thủ kho, Quản lý sản xuất |
| ERP (từ 14/12): lấy hàng ra khỏi Lỗi phải lập phiếu chuyển có xác nhận | Ghi nhận nội bộ một bước, chỉ thủ kho kho đó hoặc người có phạm vi rộng, máy gắn loại *Xử lý xong* | Thủ kho, QA |
| Ô *Đơn vị* trên *3.1 PHIẾU NXC* (thương hiệu, lấy từ cột *Thành Phẩm (Pháp lý Thuế)* gõ tay) | Bỏ dòng này. Đầu tờ in tên, địa chỉ, mã số thuế công ty của phiếu như bản in ĐMH; thương hiệu đổi thì ở cột từng dòng | Chủ dự án đã chốt 15/12 |
| Bốc thiếu thì gọi người lập sửa phiếu, hoặc ghi tay số thực xuất | Thủ kho kho đi sửa ô *Thực xuất* ngay trong hộp xác nhận | Thủ kho |

## 16. Điểm tự quyết

| # | Điểm | Đã chọn | Nếu đổi thì sửa gì |
|---|---|---|---|
| 1 | Nhận biết phiếu gửi, phiếu nhận | Hai mã `TransferKind` 3, 4 **và** `reverses_doc_id` trống | Bỏ hai mã: mọi chỗ lọc đọc cây kho của kho đi, kho nhận; xóa bước 1 migration |
| 2 | Kho đến | Biểu mẫu gửi ở `dest_warehouse_id`, máy đặt `to_warehouse_id` | Cho gửi ở `to_warehouse_id` như bản 0.1: bỏ đợt chuyển tiếp, giao diện đổi ô |
| 3 | Kho con nhận | Một ô cho hàng dùng được mỗi lần nhận; phần lỗi vào Lỗi; dòng lỗi, chờ kiểm, giữ hộ máy đưa vào kho con cùng loại | Thêm cột kho con từng dòng ở hộp nhận |
| 4 | Ô số khi nhận | Hai ô *Nhận dùng được*, *Nhận lỗi*; phần còn thiếu chọn một trong hai cách (A1 chốt theo bản rà N7) | Ba ô số (thêm *Hao hụt*): bỏ ô chọn cách |
| 5 | Số mặc định khi nhận | Để trống, nút *Đủ như phiếu* điền một chạm (bản rà G9) | Điền sẵn bằng số còn phải nhận: bỏ nút, đặt giá trị đầu ở hộp |
| 6 | Loại nhập xuất của hao hụt khi vận chuyển | `XUAT_HAO` đã có; báo cáo lọc theo kho đi là Đang vận chuyển | Thêm loại riêng vào `reason_seed.py`, đổi một hằng ở đường nhận |
| 7 | Hủy phiếu gửi đã nhận một phần | Chặn; hủy phiếu nhận trước | Cho hủy kèm các phiếu nhận trong cùng giao dịch |
| 8 | Người tự hủy phiếu nhận mình lập | Được nếu có `stock_doc.cancel` (miễn luật người hủy khác người lập, nhận ra bằng dấu ở mục 5.1) | Bỏ miễn ở `_cancel_once` |
| 9 | Tiền của phiếu hủy phiếu gửi / nhận / hao hụt | Đúng `amount` dòng sổ gốc (bản rà C1) | Giữ bình quân: bỏ nhánh `fixed_amount` cho dòng ra của phiếu hủy, sửa câu *đúng số tiền* ở mục 9 |
| 10 | Hàng từ Kho cảng | Một bước, thủ kho kho đến xác nhận (A1 chốt, bản rà C4) | Hai bước: bỏ ngoại lệ ở `route_via_transit` và luật 33, kho quyết quyền xác nhận xuất là kho đến |
| 11 | Phiếu nháp một bước cũ | Migration đổi sang phiếu gửi; phiếu đã xác nhận chỉ đổi nhãn | Không đổi nháp: luật 33 chặn, người dùng tự bấm Lưu |
| 12 | Kho cũ chưa xếp | Không áp luật 33 | Chặn luôn: luật 33 coi kho không cha là một kho vật lý riêng |
| 13 | Nhận khác công ty | Quản lý kho công ty của phiếu nhận; luật 34 cảnh báo lúc lưu | Cho thủ kho kho đến nhận ở mọi công ty: sửa `get_receive_error`, `keeper_scope_cond` |
| 14 | Nơi gia công không có thủ kho | Quản lý kho nhận thay | Cho Điều phối nhận ở kho vật lý loại *Nơi gia công* bằng khóa riêng: thêm entity, bảy sổ |
| 15 | Ô thủ kho trên bản in | In **người bấm** (chủ dự án chốt) | |
| 16 | Ảnh chữ ký | In ở chế độ *có chữ ký* (chủ dự án chốt) | |
| 17 | Ô kế toán / trưởng bộ phận | Theo vai bước (*Kiểm tra*, *Phê duyệt*) của ảnh luồng trong phiên | Thêm ô *mã ô in* trên bước của luồng: sửa phân hệ Duyệt |
| 18 | Phiên duyệt của một chuyến | Một phiên trên phiếu gửi, mở khi chuyến xong (bản rà D3) | Mỗi phiếu một phiên: bỏ ngoại lệ ở `start_review`, ô in của tờ nhập lấy phiên phiếu nhận |
| 19 | Từ chối duyệt | Chỉ báo, không đổi phiếu; *Trả lại* chặn ở máy chủ bằng `on_returned` ném `HookVeto`, hộp duyệt chung không hiện thẻ đó (A1 chốt) | Từ chối thì tự lập phiếu hủy: thêm hàm kết cục, cần quyền hủy. Chặn *Trả lại* bằng tập entity trong lõi Duyệt thay cho `HookVeto`: sửa `instance_controller.return_` |
| 20 | Duyệt nhiều phiếu một lần | Để đợt sau; bật luồng thử một nhóm phiếu | Làm màn *Phiếu chờ kế toán xem* (một đường mới gọi `action_service.approve` từng phiếu) |
| 21 | Mẫu thuế khác không chữ ký | Xóa thêm dòng thông tin người, ghi chú nội bộ, số phiếu con, cột xử lý (mục 13.3) | Chỉ giữ hai chế độ: bỏ một dòng ở danh sách |
| 22 | Ba chế độ dùng lại | Dời **ba mẫu chung** của `PRINT_TEMPLATES` và ô ký sang `shared/print/`; mẫu riêng thu mua ở lại | Nhập chéo từ `procurement/` (có tiền lệ) |
| 23 | Luồng giấy | Bản đi đường + bản lưu, máy tự chọn theo dữ liệu (A1 chốt) | Một bản: bỏ `copy_kind` |
| 24 | Đầu trang | **Bỏ dòng *Đơn vị***, in tên, địa chỉ, mã số thuế công ty của phiếu như bản in ĐMH (chủ dự án chốt 15/12); thương hiệu đổi thì có cột từng dòng | Khi nối công ty với thương hiệu: đầu trang lấy từ bảng đã nối, không đổi bố cục |
| 25 | Tờ nhập khi in từ phiếu gửi | Gộp mọi lần nhận của chuyến; phiếu nhận in riêng tờ của nó | Mỗi phiếu nhận một tờ riêng: `sheets` trả nhiều tờ nhập |
| 26 | Công tắc In giá | Mặc định tắt với mẫu 6 và nơi gia công (bản rà G5) | Bật mặc định: một điều kiện ở `print_service` |
| 27 | Mã chọn mẫu, chế độ | Mẫu: `StockPrintTemplate` (SMALLINT). Chế độ: chuỗi của `PRINT_TEMPLATES` dùng chung (`mau`), máy chủ không nhận tham số chế độ (bản rà lượt 2 G5) | Thêm bộ mã số cho chế độ: một bộ mã, một bảng đổi chuỗi sang số ở trang in |
| 28 | Ghi nhận nội bộ | Không có nút in | Thêm nút, dùng mẫu 3 |
| 29 | Nhãn chậm | `late_days` đang có (mặc định 7) | Ô cấu hình riêng |
| 30 | Ngày nhận | Mặc định hôm nay, sửa được; không sớm hơn ngày gửi; ghi lùi theo luật 19 | Bỏ ô ngày: luôn hôm nay |
| 31 | Chọn dòng để chuyển hủy | Một kho con, một công ty mỗi lần; đổi trang / lọc thì bỏ chọn | Nhiều nhóm: `scrap-draft` lập mỗi (kho con, công ty) một phiếu; giữ chọn qua trang thì hộp nạp lại tồn |
| 32 | Số mặc định khi chuyển hủy | Bằng hết tồn (chủ dự án muốn nhanh), luôn hiện tổng số lượng và tổng giá trị, nhãn *Hủy hết tồn* (A1 chốt theo bản rà N8) | Để trống, nút *Hết tồn* từng dòng |
| 33 | Người lập tự xác nhận phiếu chuyển hủy | Theo ô cấu hình *người xác nhận khác người lập* (thêm `CHUYEN_HUY` vào luật 21) | Bỏ `CHUYEN_HUY` khỏi luật 21 |
| 34 | Đường lập phiếu chuyển hủy | Đường riêng `scrap-draft` | Giao diện tự gọi `POST /docs` |
| 35 | Loại nhập xuất của phiếu chuyển hủy | Loại mới *Chuyển chờ hủy* (`CHUYEN_HUY`) | Dùng *Phát hiện lỗi* (`PHAT_HIEN_LOI`) |
| 36 | Quyền hủy phiếu vào Hủy đã xác nhận | Khóa mới `stock_scrap.cancel`, gán `stock_manager`; cổng theo kho nhận là Hủy | Dùng `stock.approve` có sẵn: bỏ khóa mới ở bảy sổ |
| 37 | Lối ra khỏi Hủy | Chỉ phiếu xuất *Xuất hủy* và phiếu điều chỉnh | Thêm loại: một tập mã ở `_check_scrap_exit` |
| 38 | Biên bản tiêu hủy | Chỉ cảnh báo khi thiếu đính kèm | Chặn: đổi luật 36 sang mức chặn |
| 39 | Lấy ra khỏi Lỗi | Ghi nhận nội bộ; máy gắn *Xử lý xong*, không ẩn, cần `approve` kho đó, ghi chú không bắt buộc (A1 chốt) | Bắt ghi chú: một điều kiện ở `internal_move` |
| 40 | Quyền của vai thủ kho | Chủ dự án chốt có vai và **không** `stock_doc.cancel`; A1 chọn phần còn lại mục 7.3: không `export`, không `stock.write`. Thủ kho kiêm quản lý: gán hai vai | Thêm hành động vào dòng `stock_keeper` ở `STD_ROLES`; prod phải đặt `SEED_FORCE_SYNC` hoặc tick tay |
| 41 | Dòng ra có số cố định làm dòng tồn về 0 | Lấy hết giá trị đang có, bên nhận nhận đúng số đó (`transfer_amount` ghi sau bước gom tiền lẻ) (A1 chốt, C-a) | Giữ số cố định, phần lẻ vào chi phí: một dòng chi phí ở `_simulate` |
| 42 | Hủy phiếu gửi đã có điều chỉnh giá trị | **Chặn**, câu nêu số phiếu điều chỉnh phải hủy trước (A1 chốt, C-a) | Cho phiếu hủy cộng cả phần điều chỉnh vào số cố định: bỏ chặn, đổi số cố định ở 5.5 |
| 43 | Đóng phiên khi hủy phiếu | Hàm hệ thống `close_by_source`, chạy sau commit, bọc lỗi (A1 chốt, C-b); trạng thái phiên dùng mã 5 *Đã rút* có sẵn kèm câu dấu vết | Thêm mã riêng *Đóng theo chứng từ*: một hằng, một nhãn ở `instance_model.py`, bộ lọc báo cáo duyệt |
| 44 | Phiên đã duyệt xong mà chuyến mở lại | Giữ phiên, báo *dữ liệu đã đổi sau khi duyệt*, chuyến xong lần nữa mở phiên mới; bản in lấy phiên mới nhất | Đóng luôn phiên đã duyệt: `close_by_source` nhận thêm phiên đã duyệt |
| 45 | Điều chỉnh giá trị trỏ dòng gửi đã nhận một phần | Phần vào tồn theo *số còn phải nhận ÷ số gửi*, phần còn lại vào chi phí (N-b) | Chặn điều chỉnh khi dòng gửi đã nhận một phần: thêm một câu ở luật 23 |
| 46 | Tiền mỗi lần nhận | *Giá trị còn lại × số nhận ÷ số còn phải nhận* (bằng công thức cũ khi không có điều chỉnh) | Theo *amount dòng gửi × số nhận ÷ số gửi*: lệch khi có điều chỉnh giữa hai lần nhận, lần nhận cuối gánh phần lệch |
| 47 | Người duyệt mở phiếu | **Luật cấu hình**: người khai vào bước có `stock_doc.read`, `print` phạm vi công ty; ghi HDSD (N-f, A1 cho tự quyết) | Nới như nghỉ phép: bỏ `require` khỏi `GET /docs/{id}`, `/print`, kiểm bên trong *có việc trong phiên*, gác lại route giao diện |
| 48 | Ô *Thực xuất* | Trong hộp *Xác nhận xuất*, ghi vào `qty` qua đường `/confirm`; áp cho phiếu gửi, chuyển, xuất; không cho 0 (A1 chốt, N-h) | Mở quyền sửa số dòng của phiếu nháp cho thủ kho kho đi: ngoại lệ hẹp trong `_check_own_rule` |
| 49 | Người nộp tự rút phiên | Cho khi chưa ai ký, rồi *Gửi kiểm duyệt lại* (G13) | Chặn rút với `stock_doc`: thêm vào chỗ chặn *Trả lại* |
| 50 | Luật 21 cho phiếu vào Hủy | Theo **kho nhận là kho con Hủy**, không theo mã loại (A1 chốt, N-c) | Theo mã loại `CHUYEN_HUY`: một điều kiện ở `rules.py` |
| 51 | Bộ ô ký mỗi mẫu | Cố định như sheet (ví dụ mẫu 1 bốn ô); cấu hình bộ ô theo mẫu để sau (chủ dự án 15/12) | Làm bảng cấu hình ô ký theo mẫu: một bảng, một màn quản trị, `print_signature_cells` đọc bảng |
| 52 | Chia việc | Bốn người, mỗi tệp một chủ, bước 0 hợp đồng trước (A1 chốt, N-i) | Gộp mẫu in vào người giao diện: Agent 3 nhận thêm phần của Agent 5 |

## 17. Câu cần chủ dự án quyết

**Đã chốt hết** (chủ dự án, 15/12/2026). Không còn câu chờ. Các điểm đã chốt: năm ô ký; ba chế độ in; duyệt bằng luồng dùng chung, thẻ lịch
sử duyệt; phiếu chuyển hủy đã xác nhận chỉ quản lý kho hủy được; có vai thủ kho chính thức (mục 7.3); **thủ kho không tự hủy phiếu nhận**
(vai `stock_keeper` không có `stock_doc.cancel`; thủ kho kiêm quản lý kho thì gán cả hai vai, thiết kế giữ tách hai vai); **bỏ dòng *Đơn
vị***, đầu phiếu in công ty của phiếu như bản in ĐMH (mục 13.4); bộ ô ký phiếu đề nghị xuất kho tạm giữ như sheet, cấu hình bộ ô để sau.

## 18. Chỗ thiết kế lệch với mã đang chạy

Đọc ngày 15/12/2026 trên nhánh `erp-v2` (commit `1b764f090`; bản rà lượt 1 đối chiếu ở `6ff3e19c8`, lượt 2 ở `e4e3eed4f`). Người lập trình
sửa các chỗ dưới; người rà dùng làm danh sách soát.

| # | Mã đang chạy | Thiết kế này |
|---|---|---|
| 1 | `stock/rules.py`: luật 23 chưa có; không có gì chặn chuyển một bước giữa hai kho vật lý (L4) | Cài luật 23, 33, 34 (mục 5.6) |
| 2 | `rules._check_transfer_kind` (luật 32): mọi mã khác 0 mà hai kho khác kho vật lý là chặn; ghi nhận nội bộ cấm cả ra khỏi Lỗi | Miễn mã 3, 4; ghi nhận nội bộ chỉ cấm vào Lỗi / Hủy và ra khỏi Hủy |
| 3 | `rules._check_ref_lines` (luật 18): `ref_line_id` chỉ trỏ dòng phiếu nhập | Nhận thêm dòng phiếu gửi |
| 4 | `posting_service._simulate`: dòng ra lấy bình quân; phiếu hủy chỉ đặt `fixed_amount` cho dòng vào (`:141-147`), nên **hủy phiếu chuyển không trả đúng tiền gốc** | `fixed_amount` cho dòng ra khỏi Đang vận chuyển và cho dòng ra của phiếu hủy phiếu gửi / nhận / hao hụt (mục 5.5) |
| 5 | `transit_service.open_transits`: gộp theo khóa, không lô; loại phiếu hủy bằng `reverses_doc_id IS NULL` | Theo `ref_line_id`; giữ điều kiện loại phiếu hủy ở mọi định nghĩa mới; chia phiếu nhận cũ theo thứ tự dòng |
| 6 | `posting_service._COPY_DOC_FIELDS` chép `transfer_kind`, các cột kho sang phiếu hủy | Giữ (để in), nhưng mọi chỗ nhận biết phiếu gửi / nhận thêm `reverses_doc_id` trống |
| 7 | `doc_service.expected_transfer_kind`, `touches_defect`: chỉ 0, 1, 2; kho con **đi** là Lỗi cũng thành mã 2 | Thêm `route_via_transit`; chỉ kho con đến Lỗi / Hủy hoặc kho con đi Hủy thành mã 2 |
| 8 | `doc_service.create_doc`, `update_doc`, `copy_doc` lưu `ref_line_id` người gửi lên, không chặn kho đi là Đang vận chuyển | Chặn trừ cờ `from_receive`; `copy_doc` từ chối phiếu nhận |
| 9 | Các đường ghi đọc thường trước khi khóa; luật đọc thường | Khóa đầu phiếu gửi là câu đầu của giao dịch nhận; đường hủy đếm sau khi giành khóa; luật 23 đọc có khóa (mục 6) |
| 10 | `scope_guard._get_approving_warehouse_id`: kho đi thuộc kho hệ thống thì trả kho nhận | Giữ; đúng với Kho cảng nhờ giữ một bước |
| 11 | `notify_service._covering_user_ids` (chuông chờ xác nhận) lọc bằng `scope_condition` gồm `dest_warehouse_id` | Lọc bằng luật xác nhận |
| 12 | `controller.py`: không có `receive`, `print`, `start-review`; `cancel_stock_doc` không xét phiếu nhận; `internal_move` gắn *Chuyển kho*, chỉ cần `create`; danh sách ẩn mọi ghi nhận nội bộ (`:180-181`) | Thêm ba đường; chặn mục 9; ra khỏi Lỗi gắn *Xử lý xong*, cần `approve`, không ẩn |
| 13 | `opening_import.py:223` nạp vào kho bất kỳ | Chặn kho con của kho hệ thống và kho con Hủy |
| 14 | `serialize_doc` chưa có `transit`, `can_receive`, `review` | Thêm |
| 15 | Phiếu kho chưa nối phân hệ Duyệt; `entity_hooks.can_read` trả đúng khi chưa khai hàm đọc | `stock/approval_bridge.py`, hàm đọc riêng (mục 12) |
| 16 | Giao diện `stock-doc-detail-page.tsx`: ô *Kho nhận* liệt kê mọi kho con; ô *Kho sẽ tới*; chú thích *Chưa làm: In, ..., Nhận hàng* | Một ô *Kho đến*; nút *Xác nhận xuất*, *Nhận hàng*, *In phiếu*; thẻ lịch sử duyệt |
| 17 | Chưa có trang in phiếu kho; ô ký và `PRINT_TEMPLATES` nằm ở `procurement/` | Trang in mới; dời sang `shared/print/` |
| 18 | `seed.py`: chỉ có `warehouse_receiver` (không có `stock_doc`); `STD_ROLES` không có vai thủ kho | Thêm `stock_keeper` vào `STD_ROLES` (mục 7.3, chủ dự án đã chốt); `seed_prod.py` tự tạo vai chưa có, không gán người |
| 19 | Tệp 05 mục 5.2: `shortage_action` là chuỗi `in_transit` / `loss` / `defect`; nút *Nhận hàng* ghi quyền `create` + `approve` | Mã SMALLINT hai giá trị và ô *Nhận lỗi*; quyền `approve` cộng luật nhận. Sửa tệp 05 trong cùng CR |
| 20 | Tệp 04 mục 2 mẫu 3: phiếu chuyển in *Phiếu đề nghị chuyển kho*; số mẫu khác bộ số `StockPrintTemplate` | Bộ hai tờ cho chuyển giữa hai kho vật lý; tệp 04 bản 0.2 có bảng đối chiếu |
| 21 | `mockup-chi-tiet-kho.html` hộp nhận: *Hao hụt khi vận chuyển (lập phiếu điều chỉnh)* | Phiếu **xuất** hao hụt; bản phác mới thay phần hộp nhận |
| 22 | Plan mục 4.6: *chở về thì chuyển hai bước* (Kho cảng) | Một bước; sửa câu plan ở phần E |
| 23 | Luật 32 cho phiếu chuyển dạng hủy đi **ra khỏi Hủy** | Chặn bằng luật 35 |
| 24 | Ghi chú G5 ở phase-01 (*máy chủ chưa chặn internal-move đi từ Lỗi / Hủy*) | Đã cũ; sau đợt này chỉ chặn ra khỏi Hủy |
| 25 | Đường hủy chỉ đòi `stock_doc.cancel`; chưa có khóa `stock_scrap` | Thêm khóa và cổng theo kho nhận Hủy |
| 26 | Bảng tồn kho con ở màn 2, màn 8 không có ô chọn; tệp 05 màn 2 ghi kho con Hủy có nút *Lập phiếu chuyển ra* | Ô chọn nhiều, nút *Chuyển hủy*; kho con Hủy chỉ có *Lập phiếu xuất hủy*. Sửa tệp 05 |
| 27 | `internal-move-dialog.tsx:40, 135-138` rẽ sang phiếu chuyển khi đầu đi là Lỗi | Thôi rẽ; ghi nhận nội bộ |
| 28 | `posting_service.py:355-357` ghi `transfer_amount` trước bước gom tiền lẻ `:410-413` | Ghi sau (mục 5.5, C-a) |
| 29 | `posting_service.py:395-406` chia điều chỉnh giá trị theo *tồn của dòng tồn ÷ số dòng gốc* | Điều chỉnh trỏ dòng gửi chia theo số còn phải nhận (mục 5.5, N-b) |
| 30 | `doc_service.expected_transfer_kind` (`:413-424`) trả 0 cho mọi cặp khác kho vật lý; `rules.py:499-501` chặn mã khác mã máy xếp | Trả 3, 4; `route_via_transit` chỉ đặt kho (mục 5.4, N-a) |
| 31 | `rules.py:433` luật 21 theo loại phiếu / mã loại `XUAT_HUY` | Thêm điều kiện kho nhận là kho con Hủy (N-c) |
| 32 | `seed.py:217, 298`: khóa Kho không nằm trong `_SYS_ENTITIES` nên `pur_manager` nhận đủ | `stock_scrap` vào `_SYS_ENTITIES` (N-d) |
| 33 | `approval/action_service.py:241-248` `withdraw` chỉ cho người trình, chỉ khi chưa ai duyệt | Thêm `close_by_source` (mục 12.4, C-b) |
| 34 | `approval/instance_controller.py:300` cho trả lại mọi loại chứng từ; `approval-action-dialog.tsx:64-90` bốn thẻ cố định, câu *phải làm phiếu mới* | `on_returned` ném `HookVeto` cho `stock_doc`; hộp nhận thẻ và câu theo entity (N-e) |
| 35 | `approval-trail-card.tsx` không có nút duyệt | Nút *Duyệt / Từ chối* trên màn phiếu (mục 12.5) |
| 36 | `controller.py:221-229` `GET /docs/{id}` gác `stock_doc.read` | Giữ; người duyệt được cấp quyền đọc bằng cấu hình (mục 12.6, N-f) |
| 37 | `app-routes.ts:76-127` mọi trang in ở `/print/...`; bài canh `print-route-guard.test.tsx:49-58` | Trang in phiếu kho ở `/print/stock-doc/:id` (N-g) |
| 38 | `scope_guard.py:29, 74-75`: grant *của mình* chỉ sửa phiếu mình lập | Không đổi; số thực xuất đi qua `/confirm` (N-h) |
| 39 | Bản in ĐMH (`purchase-order-print-order-form.tsx:31-33`) có khối công ty tên, địa chỉ, mã số thuế; bản phác 0.2 và mục 13.4 bản 0.2 in dòng *Đơn vị* | Đầu trang theo khối ĐMH, bỏ *Đơn vị* (chủ dự án 15/12) |

## 19. Đã sửa theo bản rà

Bản rà: [reports/ra-soat-phase-02.md](reports/ra-soat-phase-02.md) (kết luận *nhận kèm sửa*). Cột *Quyết định* ghi khi A1 hoặc chủ dự án
chọn khác gợi ý hoặc chốt thêm.

| Mã | Nội dung | Sửa ở | Quyết định |
|---|---|---|---|
| C1 | Phiếu hủy không trả đúng tiền | 5.5, 9, 14 phần A, 16 điểm 9, 18 dòng 4 | Theo gợi ý (A1) |
| C2 | Phiếu hủy bị coi là phiếu gửi | 4, 5.3, 5.6 luật 23, 6, 10, 18 dòng 5, 6 | Theo gợi ý (A1) |
| C3 | Khóa chưa đủ khi nhận, hủy đồng thời | 5.6 luật 23, 6 (thứ tự đường nhận, đường hủy), 14 phần A, 18 dòng 9 | Theo gợi ý (A1) |
| C4 | Kho cảng không ai xác nhận được | 2, 3.5, 5.3, 5.4, 5.6 luật 33, 7.1, 10, 16 điểm 10, 18 dòng 10, 22 | A1: Kho cảng **một bước**, thủ kho kho đến xác nhận |
| N1 | Luật 33, 34 chưa miễn phiếu hủy | 5.6, 10 | Theo gợi ý |
| N2 | Điều chỉnh, nạp tồn ở Đang vận chuyển | 4, 5.5, 5.6 | Theo gợi ý |
| N3 | Lập tay phiếu ra khỏi Đang vận chuyển | 5.4, 5.5, 6, 18 dòng 8 | Theo gợi ý |
| N4 | Phiếu hao hụt không có dấu | 5.1 (dấu, `dest_warehouse_id`), 6 bước 1, 7.1 | Theo gợi ý |
| N5 | Chuyển khác công ty | 3.5, 5.6 luật 34, 7.1, 16 điểm 13 | Quản lý kho công ty của phiếu nhận, cảnh báo lúc lưu |
| N6 | Chuông chờ xác nhận báo thừa | 3.2, 7.1, 14 phần A, 18 dòng 11 | Theo gợi ý |
| N7 | Hàng lỗi không phải phần thiếu | 3.3, 5.2, 6, 8, 13.6, 16 điểm 4, bản phác | A1: hai ô *Nhận dùng được*, *Nhận lỗi* |
| N8 | Điền sẵn hết tồn khi chuyển hủy | 11.1, 16 điểm 32, bản phác | A1: **giữ** điền sẵn, hiện tổng số lượng, tổng giá trị, nhãn *Hủy hết tồn* |
| N9 | Hai bản tờ nhập | 3.2, 3.3, 13.6, 16 điểm 23, bản phác | A1: bản lưu in sau khi nhận; bản in lúc xuất có dòng *Bản đi đường* |
| N10 | Nơi gia công không có thủ kho | 3.5, 7.1, 16 điểm 14 | Quản lý kho nhận thay |
| N11 | Migration nói ngược | 5.3 | Theo gợi ý |
| N12 | Chữ còn theo lối ra khỏi Lỗi cũ | 2, 11.4, 11.6, 13.7, 15, 18 | A1: ra khỏi Lỗi là ghi nhận nội bộ |
| L1, L2, L4 | Rủi ro ghi nhận nội bộ ra khỏi Lỗi | 11.6 | A1: gắn *Xử lý xong*, không ẩn, cần `approve` kho đó, ghi chú **không** bắt buộc |
| G1 | `fixed_amount` chỉ dùng cho dòng vào | 5.5 | Ghi đúng |
| G2 | Một cột hai nghĩa | 5.4, 6, 16 điểm 2 | Nhận `dest_warehouse_id` |
| G3 | Hai bộ số mẫu | 13.2, 14 phần E | Bảng đối chiếu ở tệp 04 |
| G4 | Không có tình trạng *Chờ hủy* | 13.7, bản phác | In *Dùng được → Lỗi* |
| G5 | Mẫu 6 mặc định in giá | 13.8, 16 điểm 26 | Tắt mặc định |
| G6 | Chặn kho đến không hợp lệ | 3.1, 5.4, 6, 8 | Theo gợi ý |
| G7 | Khóa route in | 13.1 | Theo gợi ý |
| G8 | Chọn nhiều qua trang | 11.2, 16 điểm 31 | Bỏ chọn khi đổi trang / lọc |
| G9 | Điền sẵn số nhận | 3.3, 8, 16 điểm 5 | Để trống, nút *Đủ như phiếu* |
| G10 | Tách hao hụt vận chuyển | 8, 16 điểm 6 | Lọc theo kho đi, giữ `XUAT_HAO` |
| G11 | Chốt sổ có Đang vận chuyển | 14 phần E (ghi vào 01 khi làm chốt sổ) | Ghi nhớ cho đợt chốt sổ: Đang vận chuyển nằm trong danh sách kho chốt, có báo cáo hàng đi đường cuối tháng theo chuyến |
| G12 | Hàng thừa | 8 | Hướng dẫn kho đi điều chỉnh rồi gửi thêm |
| G13 | Phiếu nhận cũ không trỏ dòng | 4, 10 | Chia theo thứ tự dòng |
| G14 | Cổng `stock_scrap` theo kho nhận | 6, 11.4, 11.5 | Theo gợi ý |
| G15 | Tự lập tự xác nhận chuyển hủy | 5.6 luật 21, 11.1, 16 điểm 33 | Thêm `CHUYEN_HUY` vào luật 21 |
| G16 | Bản phác hộp nhận | Bản phác | Sửa |
| D1 | YCMH không trên bộ máy duyệt chung | 12.1, 13.1 | Ghi rõ |
| D2 | Mở phiên ngoài giao dịch | 6, 12.3 | Theo gợi ý; thêm nút *Gửi kiểm duyệt lại* |
| D3 | Phiên gắn phiếu nào | 12.2, 16 điểm 18 | Một phiên trên phiếu gửi, mở khi chuyến xong |
| D4 | Kết cục không đổi phiếu, hủy rút phiên | 9, 12.4 | Theo gợi ý; *Trả lại* ẩn |
| D5 | Hàm đọc | 12.6 | Theo gợi ý |
| D6 | Người duyệt đúng công ty | 12.6 | Luồng riêng từng pháp nhân, người dự phòng |
| D7 | Lượng việc | 2, 12.4, 16 điểm 20 | Duyệt nhiều phiếu để đợt sau; bật thử một nhóm |
| D8 | Ô in lấy bước nào | 13.5 | Theo vai bước, đọc ảnh luồng |
| D9 | Mẫu thuế giống không chữ ký | 13.3, 16 điểm 21 | Mẫu thuế xóa thêm phần nội bộ (đọc bản in YCMH) |
| D10 | Người bấm không phải thủ kho | 3.5, 13.5 | In người bấm |
| Mục 8 bản rà | Câu hỏi 2 (năm hay ba ô) | 17 | Chủ dự án chốt năm ô; bỏ khỏi bảng câu hỏi |
| Mục 8 bản rà | Câu hỏi 1 (vai thủ kho) | 7.3, 14 phần A2, 17 | Chủ dự án chốt có vai; quyền hủy phiếu nhận chốt ở lượt 2 (không) |

### Lượt rà 2

Bản rà: [reports/ra-soat-phase-02-luot-2.md](reports/ra-soat-phase-02-luot-2.md) (kết luận *nhận kèm sửa*). Bổ sung của chủ dự án ngày 15/12
sau khi xem bản phác ghi ở hai dòng cuối.

| Mã | Nội dung | Sửa ở | Quyết định |
|---|---|---|---|
| C-a | Dòng ra có số cố định làm dòng tồn về 0; hủy phiếu gửi đã có điều chỉnh | 4, 5.5, 6 (đường hủy), 9, 14.4, 16 điểm 41, 42, 18 dòng 28 | A1: ghi `transfer_amount` sau bước gom tiền lẻ; **chặn** hủy phiếu gửi khi còn điều chỉnh giá trị, câu nêu số phiếu điều chỉnh |
| C-b | Rút phiên bằng `withdraw` chặn việc hủy | 6, 9, 12.4, 12.7, 13.5, 14.4, 16 điểm 43, 44, 18 dòng 33 | A1: hàm đóng phiên của hệ thống chạy sau commit, bọc lỗi; bản in lấy phiên mới nhất |
| N-a | `expected_transfer_kind` phải tự biết mã 3, 4 | 5.4, 5.6 luật 32, 14.4, 18 dòng 30 | Theo gợi ý |
| N-b | Tỷ lệ điều chỉnh giá trị trỏ dòng gửi | 4, 5.5, 14.4, 16 điểm 45, 46, 18 dòng 29 | Theo gợi ý (công thức theo số còn phải nhận) |
| N-c | Luật 21 theo mã loại thì phiếu vào Hủy lập tay lọt | 5.6 luật 21, 14.4, 16 điểm 50, 18 dòng 31 | A1: theo kho nhận là kho con Hủy |
| N-d | `stock_scrap` thiếu ở `_SYS_ENTITIES` | 11.5, 14.2, 14.4, 18 dòng 32 | Theo gợi ý |
| N-e | Thẻ không có nút duyệt; hộp chung có *Trả lại* | 12.4, 12.5, 12.7, 14.4, 16 điểm 19, 18 dòng 34, 35, bản phác màn 8 | A1: chặn *Trả lại* ở máy chủ; hộp duyệt nhận danh sách nút theo entity; nút *Duyệt / Từ chối* trên màn phiếu |
| N-f | Người duyệt không có `stock_doc.read` | 7.1, 12.6, 14.4, 16 điểm 47, 18 dòng 36 | A1 cho tự quyết: chọn luật cấu hình |
| N-g | Đường trang in lệch khuôn `/print/...` | 2, 6, 13.1, 13.9, 14.3, 18 dòng 37 | Theo gợi ý |
| N-h | Thủ kho kho đi không sửa được số thực xuất | 3.2, 5.6 luật 37, 6, 7.1, 14.4, 15, 16 điểm 48, 18 dòng 38, bản phác màn 9 | A1: cột *Thực xuất* trong hộp *Xác nhận xuất* |
| N-i | Chia việc chưa đủ cho ba người | 14 (viết lại), 16 điểm 52 | A1: bốn người, mỗi tệp một chủ, bước 0 hợp đồng, tiêu chí bằng bài kiểm có tên |
| G1 | *Mã 2, 3* của `copy_doc` là `po_sync_mode` | 5.4 | Ghi rõ |
| G2 | Thứ tự hai điều kiện `fixed_amount` | 5.5 | Phiếu hủy xét trước |
| G3 | Ví dụ Kho cảng ở mục 8 | 8 | Đổi sang dòng Chờ kiểm giữa hai kho vật lý thường |
| G4 | Luật 23 khóa đầu phiếu gửi | 5.6 luật 23, 6 | Theo gợi ý |
| G5 | Dời `PRINT_TEMPLATES`; mã chế độ | 5.2, 6, 13.1, 13.9, 16 điểm 22, 27 | Chỉ dời ba mẫu chung; chế độ dùng chuỗi, bỏ `StockPrintMode` và tham số `mode` |
| G6 | `ENTITY_LABELS` máy chủ, công tắc, mô tả vai | 7.3, 12.1, 12.7 | Theo gợi ý |
| G7 | Điều phối không bấm được *Gửi kiểm duyệt lại* | 6 | Sửa cột *Ai bấm* |
| G8 | Nhiều phiên trên một phiếu | 6 (khối `review`), 12.5, 13.5 | Phiên mới nhất |
| G9 | Phiếu nháp cũ ra khỏi Đang vận chuyển | 5.3, 10 | Chỉ xóa; migration in số |
| G10 | Thứ tự kiểm quyền ở `internal-move` | 7.1, 11.6 | Kiểm `approve` trước |
| G11 | Luật 21 bật sẵn | 11.1 | Ghi HDSD: người khác xác nhận |
| G12 | Phạm vi của `stock_scrap` | 11.5 | Chỉ công ty / tất cả |
| G13 | Người nộp tự rút | 12.4, 16 điểm 49 | Cho, rồi *Gửi kiểm duyệt lại* |
| G14 | Khuôn bài MySQL | 6, 14.4 | Bật bằng `CR810_MYSQL=1`, DB tạm, ba ca; còn lại SQLite |
| Chủ dự án 15/12 | Bỏ dòng *Đơn vị*, đầu phiếu theo công ty như bản in ĐMH | 2, 13.1, 13.3, 13.4, 13.7, 13.9, 15, 16 điểm 24, 18 dòng 39, bản phác | Chủ dự án chốt; ghi chú công ty và thương hiệu sẽ nối |
| Chủ dự án 15/12 | Phiếu đề nghị xuất kho có khi chỉ hai người ký | 2 (để sau), 13.7, 16 điểm 51 | Tạm giữ bộ ô như sheet; cấu hình bộ ô theo mẫu để sau |
| Chủ dự án 15/12 | Bỏ dòng giờ *Lập 15/12 07:55* ở ô *Người lập* trên bản in | 13.3, 13.5, bản phác | Chủ dự án chốt; các ô khác giữ giờ |
| Chủ dự án 15/12 | Thủ kho tự hủy phiếu nhận (câu 1 bản 0.2) | 7.3, 16 điểm 40, 17 | **Không**; thủ kho kiêm quản lý kho thì gán hai vai, thiết kế giữ tách vai |

### Lượt rà 3

Bản rà: mục 8 của [reports/ra-soat-phase-02-luot-2.md](reports/ra-soat-phase-02-luot-2.md) (kết luận *nhận kèm sửa nhỏ*, không cần lượt rà thứ tư).
C-a, C-b, N-a đến N-i giải quyết; bốn phần mới của 0.3 đúng.

| Mã | Nội dung | Sửa ở | Quyết định |
|---|---|---|---|
| N-j | Hủy phiếu điều chỉnh giá trị trỏ dòng gửi sau khi chuyến đã nhận làm tiền dời sang chuyến khác | 9, 14.4 | A1: **chặn** khi đã có phiếu nhận hoặc hao hụt xác nhận sau phiếu điều chỉnh; kiểm ở `_cancel_once` |
| G15 | *Trả về một bước trước* (`to_seq`) không gọi `fire` nên lọt chặn *Trả lại* | 14.4 | A1: chặn ở đầu `send_back` theo tập entity không có *Trả lại* (`stock_doc`), cho cả hai nhánh |
| G16 | Báo cáo Duyệt đếm mã 5 chung với người nộp tự rút | | A1: ghi một câu trong tài liệu báo cáo Duyệt; không đổi mã |
| G17 | `can_restart` mở được phiên trên chuyến chưa xong | 14.4 | A1: thêm điều kiện *chuyến đã xong* với phiếu gửi |
| G18 | Kiểu chọn người duyệt theo người nộp dễ thiếu quyền đọc phiếu | 14.4 (phần E, bài HDSD) | A1: bài HDSD nêu nên dùng *Người cụ thể*, *Theo vai trò*; nên tránh *Trưởng bộ phận người nộp*, *Quản lý trực tiếp*, *Lên N cấp*, *Người có quyền duyệt* |
| G19 | Chỗ ghi số *Thực xuất* | 14.4 | Theo gợi ý: ghi trong `_post_once` sau bước khóa dòng, truyền bằng tham số; hộp *Xác nhận xuất* gửi lại `lines` khi bấm lần hai có `acknowledged` |
| G20 | *Thực xuất* với dòng có đơn vị giao dịch, dòng chưa có `qty_requested` | 14.4 | A1: dòng có đơn vị giao dịch thì gõ theo đơn vị đó, máy tính lại `qty = entry_qty × entry_factor`; dòng chưa có `qty_requested` thì máy chép `qty` cũ vào trước khi ghi số mới |
