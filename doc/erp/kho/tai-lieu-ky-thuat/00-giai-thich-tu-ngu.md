# 00. Giải thích từ ngữ của phần Kho và phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.5 | 11/12/2026 | NSU209 (A1 Điều phối) | Nháp | Không |

Tệp này để **đọc trước** tệp [01. Cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md) và
[thiết kế Sản phẩm](../../san-xuat/san-pham/01-co-so-du-lieu.md). Mỗi từ được giải thích bằng lời thường, kèm một ví dụ. Chỗ nào
là điều **suy ra từ tài liệu của phòng, chưa được phòng xác nhận**, tệp này ghi rõ.

## Mục lục

1. [Kho làm việc thế nào, kể bằng một ví dụ](#1-kho-làm-việc-thế-nào-kể-bằng-một-ví-dụ)
2. [Từ về hàng hóa và định mức](#2-từ-về-hàng-hóa-và-định-mức)
3. [Từ về phiếu và sổ](#3-từ-về-phiếu-và-sổ)
4. [Từ về tồn kho](#4-từ-về-tồn-kho)
5. [Từ về tiền](#5-từ-về-tiền)
6. [Từ về đối chiếu và chốt sổ](#6-từ-về-đối-chiếu-và-chốt-sổ)
7. [Chữ viết tắt](#7-chữ-viết-tắt)
8. [Thu hồi ruột từ hàng lỗi (phòng gọi là đổ thu)](#8-thu-hồi-ruột-từ-hàng-lỗi-phòng-gọi-là-đổ-thu)

## 1. Kho làm việc thế nào, kể bằng một ví dụ

Công ty đặt một nơi gia công (ví dụ Hà Long) làm 2.000 chai thuốc của thương hiệu IDA. Mỗi chai cần 1 vỏ chai, 1 nắp, 1 nhãn,
1 lít thuốc; cứ 20 chai đóng 1 thùng. Chữ **in đậm** là từ được giải thích ở các mục dưới.

| Bước | Việc ngoài đời | Hệ thống ghi gì |
|---|---|---|
| 1 | Thu mua mua 3.000 vỏ chai, nhà cung cấp chở thẳng tới kho của Hà Long | Điều phối lập một **phiếu nhập** 3.000 vỏ chai vào **kho tại nơi gia công** Hà Long, ghi là hàng của **thương hiệu** IDA. Hàng chưa ai kiểm nên để **tình trạng** *chờ kiểm* |
| 2 | Hà Long kiểm: 2.990 đạt, 10 cái móp | Hai **phiếu chuyển** trong cùng kho: 2.990 cái từ *chờ kiểm* sang *thường*; 10 cái từ *chờ kiểm* sang *lỗi* |
| 3 | Đơn 2.000 chai được duyệt | Hệ thống **tính vật tư theo định mức**: cần 2.000 vỏ chai, 2.000 nắp, 2.100 nhãn, 100 thùng, 2.000 lít thuốc. Nó **giữ hàng** các số đó cho đơn. Tồn chưa đổi, nhưng 2.000 vỏ chai đã có chủ: **tồn có thể sản xuất** còn 990 |
| 4 | Hà Long làm xong 802 chai đợt đầu, giao về | Hệ thống tạo sẵn một **phiếu xuất** 802 vỏ chai (và nắp, nhãn, thùng, thuốc) và một phiếu nhập 802 chai thành phẩm. Điều phối xem rồi bấm **xác nhận**. Tồn vỏ chai còn 2.188; phần giữ cho đơn còn 1.198 |
| 5 | Phát hiện phiếu ở bước 4 gõ nhầm | Không sửa được phiếu đã xác nhận. Bấm hủy: hệ thống lập **phiếu hủy** trả lại đúng số đã trừ, rồi lập phiếu mới cho đúng |
| 6 | Cuối tháng Hà Long gửi bảng tồn của họ | Lập một **đối chiếu**: so số họ báo với số trên sổ. Lệch trong mức **hao hụt** cho phép thì ghi nhận; lệch nhiều thì tìm nguyên nhân, lập **phiếu điều chỉnh** |
| 7 | Hai bên ký biên bản | **Chốt sổ tháng** đó của kho Hà Long: từ giờ không ai ghi thêm phiếu có ngày trong tháng đó |

## 2. Từ về hàng hóa và định mức

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Mã | Một dòng trong danh mục sản phẩm: một thứ hàng cụ thể mà kho đếm được | `CHT0151` là một loại vỏ chai; `HH5036` là một chai thuốc thành phẩm |
| Thành phẩm | Hàng bán được, đã đóng chai, dán nhãn, đóng thùng | Chai thuốc 1 lít của IDA |
| Bán thành phẩm, **ruột** | Phần thuốc hoặc phân bón đã phối xong, **chưa** đóng chai. Phòng gọi là ruột | 2.000 lít thuốc trong bồn, chờ chiết vào chai |
| Nguyên liệu | Thứ đem phối để ra ruột | Hoạt chất, dung môi |
| Vật tư bao bì | Thứ dùng để đóng gói: vỏ chai, nắp, nhãn, thùng, hộp, túi | |
| Định mức | Bảng ghi làm ra **một** đơn vị hàng thì cần những gì, mỗi thứ bao nhiêu | 1 chai cần 1 vỏ chai, 1 nắp, 1 nhãn, 1 lít ruột; 1 thùng cần 1 vỏ thùng và 1 nhãn dán thùng |
| Tính vật tư theo định mức (bên kỹ thuật gọi là *bung định mức*, *bung lượng*) | Nhân định mức với số lượng cần làm để ra tổng vật tư | Làm 2.000 chai: 2.000 vỏ chai, 2.100 nhãn (2.000 nhãn chai + 100 nhãn thùng), 100 thùng |
| Tầng của định mức | Định mức xếp chồng: chai cần ruột, ruột lại cần nguyên liệu. Chai → ruột là **tầng trực tiếp**; ruột → nguyên liệu là tầng dưới | Kho xuất cho đơn chai thì chỉ trừ ruột và bao bì; nguyên liệu đã bị trừ từ lúc phối ruột |
| Quy cách thùng | Một thùng đựng bao nhiêu chai | 20 chai một thùng |
| Tỷ trọng | 1 lít ruột nặng bao nhiêu kg, để đổi lít sang kg | Tỷ trọng 1,05: 1.000 lít nặng 1.050 kg |
| Đơn vị tồn | Đơn vị mà kho dùng để đếm mã đó | Vỏ chai đếm theo *cái*; ruột đếm theo *kg* |
| Bên lo | Thứ vật tư đó do ai cấp: công ty mình, khách, hay nơi gia công tự lo | Nắp do nơi gia công lo thì kho mình không xuất nắp |
| Nơi gia công | Nhà máy bên ngoài (hoặc nhà máy của DEGO) nhận làm hàng cho mình | Hà Long, Basel |
| Tên pháp lý | Tên sản phẩm đã đăng ký với cơ quan nhà nước, có giấy tờ và hạn | |
| Mã bên nhà cung cấp | Cùng một thứ hàng nhưng nơi gia công gọi bằng mã riêng của họ | Mình gọi `NTN3458`, họ gọi `TUIDA00159` |

## 3. Từ về phiếu và sổ

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Phiếu kho | Tờ giấy ghi một lần hàng vào hoặc ra. Có phần đầu (ngày, kho, loại nhập xuất) và các dòng (mã, số lượng) | Phiếu nhập 3.000 vỏ chai ngày 05/12 |
| Phiếu nhập | Hàng **vào** kho | Mua về, làm xong nhập về |
| Phiếu xuất | Hàng **ra khỏi** sổ của mình | Xuất cho sản xuất, xuất hủy, xuất trả |
| Phiếu chuyển | Hàng **vẫn là của mình**, chỉ đổi chỗ hoặc đổi nhãn: đổi kho, đổi thương hiệu, đổi tình trạng, đổi lô | Chuyển 500 chai từ kho Hà Long về kho Cần Thơ; chuyển 10 cái từ *thường* sang *lỗi* |
| Phiếu điều chỉnh | Sửa số trên sổ cho khớp thực tế sau khi đếm hoặc đối chiếu | Đếm thiếu 5 cái: điều chỉnh giảm 5 |
| Loại nhập xuất | Vì sao có phiếu này. Là cột *Phân loại* trên sheet | *Nhập mua*, *Xuất sản xuất theo đơn*, *Xuất hao hụt* |
| Phiếu nháp | Phiếu đang soạn, **chưa** làm đổi tồn, còn sửa và xóa được | |
| Xác nhận phiếu (kế toán gọi là *ghi sổ*) | Bấm nút xác nhận trên phiếu. Từ lúc này tồn mới đổi, và phiếu **không sửa được nữa** | |
| Sổ kho | Cuốn sổ ghi **mọi lần** tồn thay đổi, mỗi lần một dòng, chỉ ghi thêm, không tẩy xóa | Giống sổ phụ ngân hàng |
| Phiếu hủy | Cách hủy một phiếu đã xác nhận: lập một phiếu ngược lại để trả về như cũ, thay vì xóa | Phiếu xuất 802 bị hủy: phiếu hủy cộng lại 802 |
| Số phiếu | Phiếu vừa tạo đã có số: chữ đầu theo loại phiếu (PN nhập, PX xuất, PC chuyển, PD điều chỉnh) cộng mã số của phiếu trên hệ thống, năm chữ số. Số giữ nguyên tới lúc xác nhận và mãi về sau. Chốt 11/12/2026 cho gọn, thay cho khuôn cũ số tạm cộng số chính thức liên tục theo công ty | PN00031, PX00032; phiếu nháp bị xóa thì số đó bỏ trống |
| Số yêu cầu, số thực | Trên một dòng phiếu: số định nhập hoặc xuất, và số thật sự đã nhập, xuất. Tồn đổi theo số thực | Đề nghị nhập 1.000, đếm thực tế 990 |
| Đơn vị giao dịch | Đơn vị ghi trên chứng từ, khác đơn vị kho dùng để đếm. Người lập gõ theo đơn vị chứng từ kèm hệ số, hệ thống đổi | Mua 20 cuộn nhãn, mỗi cuộn 5.000 cái: kho ghi 100.000 cái |
| Cặp phiếu bán nội bộ | Hàng đi giữa hai công ty trong tập đoàn: công ty bán lập phiếu xuất bán, công ty mua lập phiếu nhập trỏ về phiếu đó; số lượng và giá hai bên tự khớp | Công ty A bán 2.000 cái giá 2.200; công ty B nhập 2.000 cái giá 2.200 |
| Chuyến hàng | Một lần gửi hàng đi đường: phiếu gửi ghi kho sẽ tới, phiếu nhận trỏ về phiếu gửi, nên biết chuyến nào còn thiếu | Gửi 500, nhận 495: chuyến đó còn 5 chưa tới |
| Chứng từ gốc | Thứ sinh ra phiếu này, để lần ngược lại được | Phiếu nhập trỏ về đơn mua hàng; phiếu xuất trỏ về đơn sản xuất |
| Lần giao | Một lần nhà cung cấp giao hàng của **một dòng** trong đơn mua hàng | Đơn mua 3.000 vỏ chai giao hai lần 2.000 và 1.000: hai lần giao |
| Đợt giao thành phẩm | Một lần nơi gia công làm xong và giao một phần thành phẩm của đơn | Đơn 2.000 chai giao trước 802 chai |
| Sổ cũ của Thu mua | Bảng tồn kho đang chạy trên ERP, tự tăng khi nhận hàng của đơn mua hàng. Chỉ có nhập, không có thương hiệu | |
| Sổ riêng, sổ mới | Các bảng mới của phần Kho cho Sản xuất, đặt cạnh sổ cũ, không dùng chung | |

## 4. Từ về tồn kho

**Ba từ dễ lẫn, màn hình và bài hướng dẫn dùng đúng một cách gọi (chốt 21/12/2026, U5):** *Ngăn* là chỗ để hàng trong một kho vật lý (Dùng được, Lỗi, Chờ hủy, Giữ hộ; ví dụ 10 chai móp nằm ở ngăn Lỗi của kho Cần Thơ). *Tình trạng hàng* là hàng đang ở dạng nào (thường, chờ kiểm, lỗi, thu hồi), luôn viết đủ ba chữ, không viết tắt *Tình trạng*. *Đủ / thiếu* là cột so tồn với mức tối thiểu (*Thiếu 200*, *Đủ*, *Chưa đặt mức*). Chữ *kho con* chỉ còn trong tài liệu kỹ thuật và mã nguồn; trên màn đã đổi hết thành *ngăn*.

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Tồn | Số hàng đang có trên sổ | |
| Thương hiệu sở hữu tồn | Hàng trong kho là **của thương hiệu nào**. Cùng một loại vỏ chai, phần của IDA và phần của ABA đếm riêng | 2.000 vỏ chai của IDA, 500 của ABA |
| Dùng chung | Tên cũ của *Chưa có thương hiệu*: hàng chưa gán cho thương hiệu nào. Từ 14/12/2026 màn ghi *Chưa có thương hiệu*; dòng nhận hàng của mã chưa có thương hiệu ghi *Chưa có thương hiệu (nhập kho là DEGO)* vì nhập kho lấy DEGO | |
| Tình trạng hàng | Hàng đang ở dạng nào: **thường** (dùng được), **chờ kiểm** (mới về, chưa kiểm), **lỗi**, **thu hồi** (ruột lấy lại từ hàng lỗi, mục 8) | 2.990 cái thường, 10 cái lỗi |
| Lô | Một mẻ hàng làm cùng lúc, có số lô, ngày sản xuất, hạn dùng | Ruột lô `L2612-01`, hạn 12/2028 |
| Chủ hàng | Hàng nằm trong kho nhưng **của ai**: của mình, của khách gửi, hay của nơi gia công | Vỏ chai khách tự cấp cho đơn của họ |
| Dòng tồn | Một dòng trên bảng tồn kho: một kho + một thương hiệu + một mã (kèm công ty, tình trạng, lô, chủ hàng). Hàng giống nhau ở **mọi** thông tin này thì cộng chung vào một dòng | Vỏ chai `CHT0151` + kho Hà Long + IDA + thường + không lô là một ô; cùng thứ đó nhưng *lỗi* là ô khác |
| Giữ hàng (trên sheet: *xuất tạm*) | Đánh dấu hàng đã dành cho một đơn. Hàng vẫn nằm trong kho, tồn chưa giảm, nhưng đơn khác không lấy được | Giữ 2.000 vỏ chai cho đơn 2.000 chai |
| Tồn có thể sản xuất | Tồn dùng được **trừ** phần đã giữ cho các đơn | Tồn 2.990, đã giữ 2.000: còn 990 |
| Còn thiếu | Đơn cần nhiều hơn số đang có | Cần 2.000, có 1.500: thiếu 500 |
| Nhập tạm (từ trên sheet) | Hàng về rồi nhưng chưa kiểm. Hệ thống ghi là nhập với tình trạng *chờ kiểm* | |
| Tồn âm | Sổ ghi xuất nhiều hơn số đang có. Hệ thống không cho | |
| Kho tại nơi gia công | Hàng **của mình** đang gửi ở nhà máy gia công. Hệ thống coi là một kho | Kho Hà Long |
| Kho trung chuyển | Kho không có thật, dùng để ghi hàng đang ở giữa đường | Hàng đang trên xe, hàng ở cảng |
| Kho tổng, ngăn (tài liệu kỹ thuật: kho con) | Kho tổng không chứa hàng trực tiếp; nó là một cái tên gom nhiều kho để xem số cộng lại. Trong mỗi kho vật lý, hàng nằm ở các **ngăn**; phiếu ghi hàng vào ngăn | Kho Dego Cần Thơ có ngăn Dùng được, ngăn Lỗi, ngăn Chờ hủy; Kho tổng cộng số của mọi kho |
| Kho công ty | Kho của chính công ty, có người của mình giữ | Kho vật tư bao bì ở Cần Thơ |
| Kho thương mại | Kho thành phẩm để bán | Kho chính Dr.Xanh |
| Mức tối thiểu (Min) | Tồn xuống dưới số này thì phải đặt thêm | Vỏ chai: 5.000 cái |
| Đủ / thiếu | Cột so tồn với mức tối thiểu: thiếu = mức trừ (dùng được + đang tới) | Mức 1.000, có 700, đang tới 100: ghi *Thiếu 200* |
| Lượng đặt tối thiểu (MOQ) | Mỗi lần đặt nhà cung cấp phải đặt ít nhất bao nhiêu | Nhà in chỉ nhận từ 10.000 nhãn |
| Tồn ban đầu | Số tồn tại ngày bắt đầu dùng hệ thống, nhập vào một lần | |

## 5. Từ về tiền

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Đơn giá vốn | Mình bỏ ra bao nhiêu tiền cho một đơn vị hàng, chưa tính VAT | Vỏ chai 2.000 đồng một cái |
| Chi phí kèm lần nhập | Tiền phải trả thêm để hàng về tới kho: vận chuyển, bốc xếp. Ghi trên phiếu nhập; chọn cộng vào giá vốn thì hệ thống chia vào từng dòng hàng | Mua 1.000 vỏ chai giá 2.000, vận chuyển 100.000: giá vốn thành 2.100 một cái |
| Chi phí lưu kho ước tính | Con số ước lượng tiền bị chôn theo hàng nằm kho lâu: giá trị tồn × một tỷ lệ phần trăm mỗi tháng. Chỉ để xem, **không** trừ vào giá trị tồn | Lô nhãn 10 triệu nằm 6 tháng, tỷ lệ 1 % một tháng: ước 600.000 |
| Khấu hao | Trừ dần giá trị của **máy móc, tài sản** theo thời gian. **Không áp dụng cho hàng tồn kho** | |
| Giá trị tồn | Tổng tiền của số hàng đang tồn | 1.500 cái trị giá 3.150.000 đồng |
| Giá bình quân | Giá trị tồn chia cho số lượng tồn. Mua nhiều lần với giá khác nhau thì lấy giá này làm giá khi xuất | Mua 1.000 cái giá 2.000 và 500 cái giá 2.300: bình quân 2.100 |
| Bình quân gia quyền | Tính bình quân **có tính tới số lượng** mỗi lần mua (lần mua nhiều nặng ký hơn). Khác *trung bình cộng* là chỉ cộng hai giá chia đôi | Ví dụ trên: trung bình cộng là 2.150, bình quân gia quyền là 2.100 |
| Tính lại sau mỗi lần nhập (sách kế toán gọi là *liên hoàn*) | Giá bình quân được tính lại ngay sau **mỗi** lần nhập, không chờ cuối tháng | |
| Dòng nhập, dòng xuất | Mỗi dòng sổ hoặc làm một dòng tồn tăng, hoặc làm nó giảm. Phiếu nhập chỉ tăng, phiếu xuất chỉ giảm, phiếu chuyển giảm ở bên giao và tăng ở bên nhận | Chuyển 10 cái sang lỗi: ô *thường* giảm 10, ô *lỗi* tăng 10 |
| Ghi lùi ngày | Hôm nay mới nhập phiếu nhưng ghi ngày của tuần trước | |
| Xuất bán nội bộ | Một công ty hoặc thương hiệu trong tập đoàn bán hàng cho công ty, thương hiệu khác | |
| Đưa vào chi phí | Hàng hỏng, hao hụt được ghi thành chi phí thay vì còn nằm trong tồn | |
| Chiết khấu bằng hàng | Nơi gia công giảm giá bằng cách giao thêm hàng không tính tiền. Số hàng đó nhập kho với giá 0 | |
| Cấn trừ | Trừ khoản bên kia phải đền vào tiền mình còn nợ họ | Nơi gia công làm mất 100 nhãn: trừ vào công nợ |

## 6. Từ về đối chiếu và chốt sổ

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Đối chiếu | So tồn trên sổ mình với tồn nơi gia công báo, từng mã | Sổ mình 2.188 vỏ chai, họ báo 2.180 |
| Chênh lệch | Phần hai bên không khớp | Lệch 8 cái |
| Hao hụt | Hàng mất đi trong lúc sản xuất: vỡ, rơi vãi, in hỏng | Dán 2.000 nhãn thì hỏng 20 cái |
| Hao hụt cho phép, mức lệch cho phép | Mức mất mát được chấp nhận, tính theo phần trăm. Trong mức thì mình chịu; vượt thì nơi gia công đền | Nhãn cho phép 3 % |
| Kiểm kê | Đếm thực tế trong kho rồi so với sổ | Thường làm cuối năm |
| Biên bản xác nhận tồn | Tờ hai bên ký sau khi đối chiếu, xác nhận số tồn | |
| Chốt sổ tháng, chốt kỳ | Đóng sổ một tháng của một kho: sau đó không ghi thêm phiếu có ngày trong tháng đó | Khóa tháng 11 của kho Hà Long |
| Kỳ | Một tháng | Kỳ `202612` là tháng 12 năm 2026 |

## 7. Chữ viết tắt

| Viết tắt | Đầy đủ |
|---|---|
| VTBB | Vật tư bao bì |
| NL | Nguyên liệu |
| BTP | Bán thành phẩm (ruột) |
| TP | Thành phẩm |
| NCC | Nhà cung cấp |
| NCC GC | Nhà cung cấp gia công, tức nơi gia công |
| ĐMH | Đơn mua hàng (của Thu mua) |
| BĐM | Bảng định mức |
| LSX | Lệnh sản xuất |
| XNT | Xuất nhập tồn |
| ĐP | Điều phối (người điều phối vật tư, thành phẩm) |
| QLSX | Quản lý sản xuất |
| QLDL | Quản lý dữ liệu |
| KCS | Kiểm tra chất lượng sản phẩm |
| Min, MOQ | Mức tồn tối thiểu; lượng đặt tối thiểu |
| HSD, NSX | Hạn sử dụng; ngày sản xuất |
| Misa | Phần mềm kế toán công ty đang dùng |
| K0 đến K5, P0 đến P9 | Số thứ tự các phần việc của Kho và của Sản phẩm |

## 8. Thu hồi ruột từ hàng lỗi (phòng gọi là đổ thu)

Trong hệ thống việc này gọi là **thu hồi**; *đổ thu* là chữ của phòng, giữ lại để đối chiếu với sổ đang dùng.

**Điều tài liệu của phòng ghi rõ:**

- Đổ thu là một trong bốn cách xử lý **hàng lỗi**: xử lý lại, chuyển thành hàng khác, tiêu hủy, **đổ thu bán thành phẩm**.
- Việc đổ thu làm **tại nơi gia công**.
- Bán thành phẩm thu được **nhập lại kho**, giá tính theo giá bình quân của bán thành phẩm gốc.
- Sổ kho của phòng có sẵn phân loại *Nhập đổ thu / dư sau sản xuất*. Trên hệ thống là loại *Nhập ruột thu hồi từ hàng lỗi*.
- Nơi gia công dùng **mã riêng** cho hàng đổ thu.
- Phòng **chưa viết quy trình** và chưa có bộ hồ sơ cho việc này.

**Điều suy ra, chưa được phòng xác nhận:** *đổ thu* là mở chai, gói thành phẩm bị lỗi ra, **đổ** phần thuốc bên trong ra để **thu**
lại, bỏ phần bao bì. Thường dùng khi lỗi nằm ở bao bì (nhãn sai, chai móp, nắp hở) còn thuốc bên trong vẫn tốt.

**Ví dụ:** 100 chai 1 lít bị dán nhầm nhãn, thuốc bên trong vẫn đạt.

| Bước | Việc ngoài đời | Hệ thống ghi |
|---|---|---|
| 1 | Phát hiện 100 chai lỗi | Phiếu chuyển: 100 chai thành phẩm từ *thường* sang *lỗi*, trỏ về mã sự cố |
| 2 | Chốt cách xử lý là đổ thu | Ghi ở hồ sơ sự cố (phần Sự cố, làm sau) |
| 3 | Nơi gia công mở 100 chai, đổ lại được 97 lít thuốc; 3 lít dính chai, rơi vãi | Phiếu xuất 100 chai thành phẩm tình trạng *lỗi*, loại *Xuất xử lý hàng lỗi* |
| 4 | 97 lít thuốc đưa lại vào bồn hoặc can | Phiếu nhập 97 lít ruột, loại *Nhập ruột thu hồi từ hàng lỗi*, tình trạng *thu hồi*, giá theo bình quân của ruột gốc |
| 5 | 100 vỏ chai, nắp, nhãn bỏ đi | Là thiệt hại của sự cố; không nhập lại |
| 6 | Kiểm lại 97 lít, đạt thì dùng cho đơn sau | Phiếu chuyển: 97 lít từ *thu hồi* sang *thường* |

**Vì sao tách tình trạng *thu hồi* riêng:** ruột thu lại chưa chắc dùng lẫn được với ruột mới (cần kiểm lại), và khi đối chiếu
với nơi gia công, số họ báo cho mã đổ thu phải so với đúng phần này. Nếu phòng không cần tách, tình trạng này bỏ được mà không
đổi bảng nào: ruột thu hồi sẽ ghi là hàng *lỗi* cho tới khi kiểm đạt.

**Cần phòng trả lời:** bước 3 đến 6 có đúng với cách làm thật không; ruột thu hồi có phải kiểm lại không; phần hao (3 lít ở ví
dụ) ai chịu.
