# 03. Nghiệm thu phần Kho, đợt 1 (kho vật tư bao bì)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 11/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |
| 0.2 | 21/12/2026 | NSU209 (Agent 4) | Sửa 8 tình huống lệch thiết kế mới, xem mục 4 | bao-CR-810 |

Tệp này trả lời **thế nào là xong** đợt 1 của phần Kho. Mỗi dòng là một tình huống: làm gì, phải thấy kết quả gì. Người lập trình
viết bài kiểm tự động theo đúng các dòng này; agent rà chấm theo các dòng này trên mã thật; Điều phối thử tay các dòng đánh dấu
**(tay)**. Thiết kế ở [01. Cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md), báo cáo ở
[02](02-bao-cao-va-bo-loc.md), giấy tờ in ở [04](04-giay-to-in.md), từ ngữ ở [00](00-giai-thich-tu-ngu.md).

Danh sách do một agent rà độc lập soạn ngày 11/12/2026 sau khi đi từng quy trình của phòng (89 tình huống), cộng 23 tình huống cho
các phần bổ sung ở bản 0.6 của thiết kế. Các số ở nhóm G lấy đúng ví dụ mục 6.3 của tệp 01 (kho Hà Long, thương hiệu IDA, mã
`CHT9001` giả, hàng dùng được, không lô), chạy nối tiếp nhau.

## Mục lục

1. [Điều kiện xong của đợt 1](#1-điều-kiện-xong-của-đợt-1)
2. [Các tình huống](#2-các-tình-huống)
3. [Chưa nghiệm thu ở đợt 1](#3-chưa-nghiệm-thu-ở-đợt-1)
4. [Thay đổi](#4-thay-đổi)

## 1. Điều kiện xong của đợt 1

| # | Điều kiện |
|---|---|
| 1 | Mọi tình huống ở mục 2 đạt trên dev; nhóm P (nhiều người cùng lúc) đạt trên MySQL |
| 2 | Hai tuần chạy song song ở kho thử: tồn trên ERP khớp sheet TỒN KHO theo kho, thương hiệu, mã; chỗ lệch đều giải thích được |
| 3 | In được năm mẫu giấy tờ của đợt 1 đủ các ô như mẫu phòng đang dùng |
| 4 | Sổ kho cũ của Thu mua, màn tồn và đơn mua hàng chạy như trước (bài kiểm cũ của các phần đó vẫn xanh) |
| 5 | Phòng xác nhận thôi dùng ba sheet NHẬP KHO VTBB, XUẤT KHO VTBB NGOÀI SX, TỒN KHO cho kho đã chuyển |

## 2. Các tình huống

### A. Danh mục kho và kho tổng

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-01 | Tạo kho loại *kho tại nơi gia công*, gắn nơi gia công, để trống công ty, bật cờ sổ mới | Lưu được; kho hiện ở ô chọn kho của phiếu kho |
| NT-02 | Gắn kho chưa bật cờ sổ mới vào phiếu (gọi API thẳng) rồi xác nhận | Bị chặn |
| NT-03 | Tạo kho tổng gom bốn kho con, lập phiếu nhập thẳng vào kho tổng | Màn không cho chọn; xác nhận qua API bị chặn |
| NT-04 | Kho tổng hai tầng; xem tồn lọc theo kho tổng tầng trên | Số bằng tổng mọi kho con ở cả hai tầng, gồm kho trung chuyển |
| NT-05 | Ngưng dùng một kho còn hàng, hoặc còn phiếu nháp | Bị chặn |
| NT-06 | Mở ô chọn kho của yêu cầu mua hàng, đơn mua hàng | Không có kho trung chuyển, không có kho tổng; vẫn có kho tại nơi gia công |
| NT-90 | Sửa một kho vật lý hoặc kho con qua API, gửi kèm kho cha khác | Kho cha gửi lên bị bỏ qua, cây ba cấp giữ nguyên; màn không có ô chọn kho cha nên không tạo được vòng lặp |
| NT-91 | Bật cờ kho tổng cho một kho đã có phiếu | Bị chặn |

### B. Loại nhập xuất

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-07 | Xem danh mục sau khi chạy migration | Đủ các loại nạp sẵn ở mục 4.2 của tệp 01, chữ tiếng Việt đúng |
| NT-08 | Phiếu nhập gắn loại nhập xuất của phiếu xuất (API) | Xác nhận bị chặn |
| NT-09 | Loại có cờ cần chứng từ gốc, phiếu không có chứng từ gốc | Xác nhận bị chặn |

### C. Phiếu nhập

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-10 | Lưu nháp chỉ có công ty, kho và một dòng có mã | Lưu được; có số phiếu; tồn chưa đổi |
| NT-11 | Xác nhận phiếu chưa có loại nhập xuất | Bị chặn, câu báo nêu ô thiếu |
| NT-12 **(tay)** | Mở một đơn mua hàng, bấm lập phiếu, chọn thương hiệu, xác nhận | Không quá ba bước; số lượng, giá lấy sẵn; dòng trỏ đúng lần giao; tồn tăng đúng kho, thương hiệu |
| NT-13 | Lần giao đã nhận 1.000: hai phiếu nhập mua 600 và 400, rồi phiếu thứ ba 1 cái | Hai phiếu đầu được; phiếu thứ ba bị chặn |
| NT-14 | Nhập mua không gõ giá | Có cảnh báo, vẫn xác nhận được, tiền của dòng bằng 0 |
| NT-15 | Nhập loại *cho tặng* (cờ giá 0) có gõ giá 5.000 | Dòng sổ tiền 0 |
| NT-16 | Nhập 3.000 cái tình trạng chờ kiểm | Màn tồn: cột chờ kiểm 3.000, cột dùng được không đổi |
| NT-17 | Nhập hàng chủ hàng là khách, có gõ giá | Số lượng tăng, giá trị 0, không cộng vào giá trị tồn |
| NT-18 **(tay)** | Chạy script đọc tệp tồn ban đầu của kho thử | Ra phiếu nháp loại *Nhập tồn ban đầu* có dòng dùng được và dòng lỗi; xác nhận xong tồn đúng từng tình trạng |
| NT-92 | Xác nhận phiếu *Nhập tồn ban đầu* thứ hai cho cùng kho, cùng công ty | Bị chặn |
| NT-93 | Nhập 20 cuộn, hệ số 5.000 cái một cuộn, giá 1.500.000 một cuộn | Tồn tăng 100.000 cái; giá 300 một cái; giá trị 30.000.000; phiếu vẫn hiện 20 cuộn |
| NT-94 | Dòng nhập có số yêu cầu 1.000, số thực 990 | Tồn tăng 990; bản in hiện cả hai số |

### D. Phiếu xuất

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-19 | Xuất cho tặng 50 cái, không gõ giá | Tồn giảm 50; hệ thống điền giá theo bình quân lúc xác nhận |
| NT-20 | Xuất hao hụt, đổ bỏ 20 cái | Tồn giảm; cột *trong đó hao hụt* của báo cáo xuất nhập tồn tăng 20 |
| NT-21 | Xuất hủy 10 cái tình trạng lỗi | Trừ đúng dòng tồn lỗi; tồn dùng được không đổi |
| NT-22 | Xuất bán nội bộ có gõ đơn giá bán | Giá bán lưu để in; tiền của dòng sổ theo giá vốn bình quân |
| NT-23 | Xuất trả nhà cung cấp 100 trỏ lần giao đã nhập đủ, rồi nhập mua lại 100 trỏ cùng lần giao | Phiếu nhập sau được |
| NT-24 | Xuất hàng thương hiệu IDA khi IDA còn 0, ABA còn 500 | Bị chặn; không tự lấy của ABA |
| NT-95 | Xuất trả nhà cung cấp nhiều hơn tổng đã nhập của lần giao | Bị chặn |
| NT-96 | Xuất cho tặng không ghi người nhận | Có cảnh báo, vẫn xác nhận được |

### E. Phiếu chuyển

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-25 | Chuyển 200 cái từ kho Hà Long sang kho Basel (hai kho vật lý) | Đi hai bước: phiếu gửi −200 ở Hà Long, +200 ở Đang vận chuyển; phiếu nhận −200 ở Đang vận chuyển, +200 ở Basel; mỗi bước hai dòng sổ cùng số tiền. Phiếu chuyển một bước giữa hai kho vật lý thường bị chặn (luật 33) |
| NT-26 | Chuyển thương hiệu IDA sang ABA trong cùng kho | Dòng tồn IDA giảm, ABA tăng; tổng giá trị của kho không đổi |
| NT-27 | Có 3.000 chờ kiểm: phiếu *Kiểm đạt* 2.990 (Chờ kiểm sang Dùng được); sau đó phiếu *Phát hiện lỗi* 10 (Dùng được sang Lỗi) | Chờ kiểm 10, dùng được 2.980, lỗi 10; dòng nhập gốc không bị sửa. Loại *Phát hiện lỗi* lấy hàng ở ngăn Dùng được, không lấy ở Chờ kiểm |
| NT-28 | Dòng chuyển không đổi kho, thương hiệu, tình trạng, lô | Bị chặn |
| NT-29 | Chuyển 500 khi bên giao còn 300 | Bị chặn; bên nhận không tăng |
| NT-97 | Gửi 500 từ kho A vào kho hàng đi đường, ghi kho đích B; rồi nhận 495 ở kho B, trỏ phiếu gửi | Được; chuyến đó còn 5 chưa nhận |
| NT-98 | Nhận thêm 10 cho cùng chuyến (vượt số đã gửi); hoặc chuyển ra khỏi kho đi đường mà không trỏ phiếu gửi | Cả hai bị chặn |

### F. Phiếu điều chỉnh và phiếu hủy

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-30 | Điều chỉnh giảm 5 | Tồn giảm 5, tiền theo bình quân hiện có |
| NT-31 | Mua 1.000 giá 2.000, đã xuất 600; điều chỉnh giá trị trỏ dòng nhập gốc, chênh lệch +100.000 | 40.000 cộng vào giá trị tồn (bình quân thành 2.100); 60.000 ghi là chi phí, không vào sổ |
| NT-32 | Điều chỉnh giá trị âm lớn hơn giá trị đang có | Bị chặn |
| NT-99 | Như NT-31 nhưng hàng đã xuất hết | Cả 100.000 là chi phí; sổ kho không có dòng tiền nào |
| NT-33 | Hủy một phiếu xuất đã xác nhận | Có phiếu hủy trỏ phiếu gốc, đã xác nhận ngay, có số phiếu riêng; phiếu gốc thành *đã hủy*; tồn về số cũ |
| NT-34 | Hủy lần hai cùng một phiếu | Bị chặn |
| NT-35 | Hủy một phiếu hủy | Bị chặn |
| NT-36 | Hủy phiếu nhập mà hàng đã xuất đi | Bị chặn vì tồn sẽ âm |
| NT-37 | Hủy một phiếu chuyển | Hai dòng sổ ngược lại; hai bên về số cũ |
| NT-38 | Phiếu đã xác nhận: sửa số lượng (API); sửa ghi chú, số hóa đơn | Số lượng bị chặn; ghi chú, số hóa đơn sửa được |
| NT-39 | Hủy phiếu của tháng đã chốt | Phiếu hủy lấy ngày hủy thì được; chọn ngày của phiếu gốc thì bị chặn |
| NT-100 | Hủy phiếu không ghi lý do | Bị chặn |

### G. Chặn tồn âm, ngày lùi, giá và giá trị

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-45 | Nhập mua 1.000 cái giá 2.000 | Tồn 1.000; giá trị 2.000.000; bình quân 2.000 |
| NT-46 | Nhập mua tiếp 500 cái giá 2.300 | Tồn 1.500; giá trị 3.150.000; bình quân 2.100 |
| NT-47 | Xuất 802 | Dòng sổ −1.684.200; còn 698; giá trị 1.465.800; bình quân 2.100 |
| NT-48 | Chuyển *Phát hiện lỗi* 10 cái | Dùng được 688, giá trị 1.444.800; lỗi 10, giá trị 21.000 |
| NT-49 | Nhập mua 312 cái giá 2.500 | Dùng được 1.000; giá trị 2.224.800; bình quân 2.224,8 |
| NT-50 | Hủy phiếu xuất 802 | Dòng sổ +802, +1.684.200 (giữ số tiền gốc); tồn 1.802; giá trị 3.909.000; bình quân 2.169,2564 |
| NT-51 | Hủy phiếu nhập 500 | Dòng sổ −500, −1.084.628,19 (theo bình quân hiện có); tồn 1.302; giá trị 2.824.371,81 |
| NT-40 | Tồn 1.302, xuất 2.000 | Bị chặn; câu báo có mã, kho, thương hiệu, tồn 1.302, cần 2.000 |
| NT-52 | Xuất hết 1.302 | Dòng sổ −2.824.371,81; tồn 0, giá trị 0; bình quân giữ 2.169,2564 |
| NT-53 | Nhập 1.000 cái giá 2.000, chi phí kèm 100.000, có cộng vào giá vốn | Dòng sổ +2.100.000; bình quân 2.100 |
| NT-54 | Như NT-53 nhưng không cộng | Giá trị 2.000.000; 100.000 chỉ nằm trên phiếu |
| NT-55 | Tồn 30.000 cái giá trị 2.000.000; chuyển *Kiểm đạt* cả 30.000 | Dòng xuất lấy đủ 2.000.000; bên giao còn 0 cái, 0 đồng |
| NT-56 | Phiếu nhập hai dòng giá trị 1.000.000 và 2.000.000, chi phí kèm 100.000 | Chia 33.333,33 và 66.666,67; tổng tiền hai dòng sổ đúng 3.100.000 |
| NT-41 | Đã ghi ngày 1 nhập 100, ngày 5 xuất 100, ngày 10 nhập 100; ghi lùi phiếu xuất 100 ngày 3 | Bị chặn (ngày 5 đến ngày 9 âm 100) |
| NT-42 | Đã ghi ngày 1 nhập 100, ngày 5 xuất 50; ghi lùi phiếu xuất 50 ngày 3 | Được, kèm cảnh báo ghi lùi |
| NT-43 | Phiếu có ngày là ngày mai | Xác nhận bị chặn |
| NT-44 | Phiếu xuất hai dòng, một dòng đủ tồn, một dòng vượt | Cả phiếu không ghi; phiếu vẫn là nháp; không có dòng sổ nào |
| NT-57 | Sau cả chuỗi trên, chạy script so bảng tồn với tổng của sổ kho | Không lệch dòng tồn nào |

### H. Lô, chốt sổ tháng, mức tối thiểu

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-58 | Nhập vật tư bao bì, để trống lô | Được; dòng tồn không lô |
| NT-59 | Nhập có lô, chỉ gõ ngày sản xuất, mã có số ngày hạn dùng | Hạn dùng tự điền |
| NT-60 | Cùng mã nhập hai lô, giá 2.000 và 2.300 | Hai dòng tồn, bình quân riêng từng lô |
| NT-61 | Chốt tháng 11 của kho Hà Long; xác nhận phiếu ngày 28/11 ở Hà Long và ở Basel | Hà Long bị chặn; Basel được |
| NT-62 | Chốt tháng 12 khi tháng 11 chưa chốt | Bị chặn |
| NT-63 | Mở lại tháng 11 khi tháng 12 đã chốt; rồi khi tháng 12 đang mở | Lần đầu bị chặn; lần sau được, có nhật ký và lý do |
| NT-64 | Phiếu chuyển mà kho nhận đã chốt tháng đó | Bị chặn |
| NT-65 | Khai mức tối thiểu cho một kho + mã; khai lần hai cùng kho + mã | Lần đầu lưu; lần hai bị chặn trùng |
| NT-66 | Cùng kho + mã có dòng chung và dòng riêng cho IDA | Hàng IDA so với dòng riêng; thương hiệu khác so với dòng chung |

### I. Số phiếu, bán nội bộ, người xác nhận

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-101 | Tạo một phiếu nhập nháp rồi xác nhận | Có số `PN` + id năm chữ số ngay lúc tạo; xác nhận xong số không đổi |
| NT-102 | Công ty A và công ty B cùng xác nhận phiếu nhập | Số không trùng giữa hai công ty (số theo id của phiếu) |
| NT-103 | Công ty A xuất bán nội bộ 2.000 cái cho công ty B, giá bán 2.200; công ty B lập phiếu nhập mua nội bộ trỏ phiếu đó | Phiếu nhập tự có số lượng 2.000, giá 2.200; không gõ lại được; tồn của B tăng 2.000, giá trị 4.400.000 |
| NT-104 | Phiếu nhập mua nội bộ thứ hai trỏ cùng phiếu xuất; hoặc sửa số lượng khác phiếu xuất (API) | Cả hai bị chặn |
| NT-105 | Người lập tự xác nhận phiếu điều chỉnh do mình lập (luật 21 đang bật) | Bị chặn; người khác có quyền xác nhận thì được |
| NT-106 | Gọi đường *xem trước* cho một phiếu xuất quá phần đang có và một phiếu ghi lùi hợp lệ | Phiếu đầu trả lỗi chặn kèm tồn hiện có; phiếu sau trả tồn trước, tồn sau và cảnh báo ghi lùi |

### K. Báo cáo

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-67 | Màn tồn của một kho vật lý: mã có hàng ở các ngăn Dùng được, Chờ kiểm, Lỗi, Chờ hủy, Giữ hộ; bấm vào số Dùng được | Mỗi cột ngăn đúng số; mở sổ giao dịch đã lọc sẵn kho con và mã đó |
| NT-68 | Sổ giao dịch: một mã, một kho, tháng có năm phiếu, trong đó một phiếu ghi lùi | Xếp theo ngày phiếu, lúc xác nhận, thứ tự ghi; *tồn sau giao dịch* dòng cuối bằng tồn hiện tại |
| NT-69 | Xuất nhập tồn một tháng có nhập, xuất, chuyển, điều chỉnh | Đầu kỳ + nhập − xuất + chuyển đến − chuyển đi + điều chỉnh = cuối kỳ, cả số lượng và giá trị |
| NT-70 | Xuất nhập tồn tháng có phiếu *Nhập tồn ban đầu* | Số đó nằm ở cột đầu kỳ, không ở cột nhập |
| NT-107 | Xuất nhập tồn của mã có cả hàng dùng được, chờ kiểm, lỗi | Mặc định ra mọi tình trạng, mỗi tình trạng một dòng riêng; chọn *lỗi* thì chỉ ra số hàng lỗi; không cộng lẫn |
| NT-71 | Danh sách phiếu: lọc trạng thái *đã hủy*; tìm theo số hóa đơn | Ra đúng phiếu; có số dòng và tổng tiền |
| NT-72 | Tồn theo lô: lọc hết hạn trong 30 ngày tới | Chỉ ra lô có hạn trong khoảng; xếp hạn gần nhất trước |
| NT-73 | Đề xuất đặt: mức tối thiểu 500, tồn 120, đang đặt 0, lượng đặt tối thiểu 1.000 | Đề xuất đặt 1.000 |
| NT-74 | Đề xuất đặt: mức tối thiểu 5.000, tồn 1.200, đang đặt 1.000, lượng đặt tối thiểu 1.500 | Đề xuất đặt 3.000 |
| NT-108 | Đề xuất đặt: mức tối thiểu 500, tồn 120, lượng đặt tối thiểu 0 | Đề xuất đặt 380, không lỗi chia cho 0 |
| NT-75 | Tuổi tồn: dòng tồn giá trị 10 triệu, nhập cuối cách 6 tháng, tỷ lệ 1 % một tháng | Chi phí lưu kho ước tính 600.000; giá trị tồn vẫn 10 triệu |
| NT-76 | Tồn tại nơi gia công: lọc một nơi gia công | Chỉ ra kho loại *tại nơi gia công* của nơi đó, tách theo thương hiệu |
| NT-77 | So với đơn mua hàng: lần giao đã nhận, chưa lập phiếu nhập | Hiện ở loại lệch *chưa có phiếu nhập* |
| NT-78 | Sửa số nhận của một lần giao trên đơn mua hàng sau khi phiếu nhập đã xác nhận | Máy tự lập phiếu bù phần chênh (tăng: phiếu nhập máy sinh; giảm: hủy phiếu máy sinh mới nhất hoặc lập phiếu điều chỉnh giảm); *So với đơn mua hàng* không còn dòng lệch. Đồng bộ chưa chạy được thì dòng hiện ở loại lệch *Số lượng khác* tới khi chạy lại |
| NT-79 | Sổ tổng: chuyển 500 từ kho con A sang kho hàng đi đường, rồi 495 sang kho con B | Tổng của kho tổng không đổi; *đang đi đường* 5; dòng kiểm chuyển kho bằng 0 |
| NT-109 | Bảng kê gửi kế toán: lọc công ty A, tháng 12 | Chỉ phiếu của công ty A đã xác nhận hoặc đã bị hủy, kèm phiếu hủy mang số âm; bỏ phiếu chuyển trong cùng một kho vật lý; có số phiếu, số hóa đơn, giá trị, tài khoản gợi ý; xuất được Excel |

### L. Giấy tờ in

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-110 **(tay)** | In phiếu đề nghị nhập kho, xuất kho, chuyển kho, đưa vào chi phí, xuất bán nội bộ từ phiếu đã xác nhận | Đủ các ô như mẫu ở tệp 04: công ty, số, ngày, kho, người giao nhận, số yêu cầu và số thực, tổng cộng, tiền bằng chữ, các ô ký |
| NT-111 | In một phiếu xuất còn nháp | Có chữ *Nháp*; giá ghi là *tạm tính* |
| NT-112 | Người không có quyền xem giá in phiếu xuất; in bản gửi nơi gia công | Không có cột giá và tiền |

### M. Quyền và che giá

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-80 | Người không có quyền xác nhận bấm xác nhận, kể cả gọi API thẳng | Bị từ chối |
| NT-81 | Người không có quyền xem giá mở tồn kho, sổ giao dịch, xuất Excel | Không có đơn giá, thành tiền, giá trị; không xếp được theo cột giá |
| NT-82 | Người công ty A mở danh sách phiếu; gõ id phiếu của công ty B vào đường dẫn | Không thấy phiếu công ty B ở cả hai cách |
| NT-83 | Xác nhận, hủy, chốt sổ tháng, mở lại | Mỗi việc có một dòng nhật ký: ai, lúc nào |

### N. Sống cạnh sổ cũ của Thu mua

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-84 | Nhận hàng trên đơn mua hàng vào kho đã bật cờ sổ mới | Sổ cũ của Thu mua tăng như trước; máy tự lập và xác nhận phiếu nhập ở sổ kho mới đúng số vừa nhận |
| NT-85 | Mở màn tồn của Thu mua cho kho đã bật cờ; xem tổng giá trị tồn ở trang chủ | Có dòng chú *xem ở sổ kho sản xuất*; kho đó không còn tính vào tổng giá trị tồn của sổ cũ |

### P. Nhiều người thao tác cùng lúc (thử trên MySQL)

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-86 | Hai người bấm xác nhận cùng một phiếu | Một người thành công; sổ chỉ có một bộ dòng; sổ chỉ ghi một lần |
| NT-87 | Hai phiếu xuất khác nhau cùng một dòng tồn, tổng vượt tồn, xác nhận cùng lúc | Một phiếu được, một phiếu bị chặn; tồn không âm |
| NT-88 | Hai phiếu nhập đầu tiên của cùng một dòng tồn mới, xác nhận cùng lúc | Chỉ một dòng tồn; số lượng bằng tổng hai phiếu |
| NT-89 | Hai người xác nhận hai phiếu nhập của cùng công ty cùng lúc | Hai phiếu đều xác nhận được, số không trùng |

### Q. Kiểm kê bản nhẹ trên phiếu điều chỉnh (thêm 12/12/2026)

Thiết kế ở [06 mục 9](06-thiet-ke-phan-mem.md#9-kiểm-kê-bản-nhẹ-trên-phiếu-điều-chỉnh). Kho có chai IDA tồn 100, nhãn ABA tồn 50.

| Mã | Làm gì | Kết quả phải thấy |
|---|---|---|
| NT-113 | Phiếu điều chỉnh nháp, bấm *Lấy tồn sổ của kho* | Thêm đúng hai dòng đếm (chai 100, nhãn 50), số đếm trống; không lấy kho khác, công ty khác, dòng tồn đã về 0; tồn sổ là số cuối ngày của phiếu |
| NT-114 | Bấm *Lấy tồn sổ của kho* lần hai; phiếu đã có dòng gõ tay của chai | Không thêm dòng trùng dòng tồn nào |
| NT-115 | Đếm chai 95, nhãn 50, xác nhận | Chai giảm 5 theo bình quân (−10.000); nhãn không có dòng sổ; phiếu giữ tồn sổ 100, số đếm 95 |
| NT-116 | Đếm chai 110 | Chai tăng 10 theo bình quân hiện có (+20.000) |
| NT-117 | Lưu đếm chai 95 (chênh −5); người khác xuất 20 cùng ngày; xác nhận | Cảnh báo dòng 1, mã chai: tồn sổ đã đổi sau lần lưu, gợi ý lưu lại phiếu; chưa ghi gì. Bấm đã đọc: chênh tính lại dưới khóa là +15, tồn sau đúng 95. Phát sinh làm chênh về 0 thì không có dòng sổ nào. Lưu lại phiếu sau phát sinh thì hết cảnh báo; phát sinh sau ngày đếm không gây cảnh báo này |
| NT-118 | Dòng nhãn còn trống số đếm, xác nhận | Bị chặn, câu báo nêu dòng 2 và mã nhãn; tồn không đổi |
| NT-119 | Ghi lùi phiếu đếm về ngày trước một phiếu xuất, số đếm làm tồn các ngày sau âm; phiếu đếm ở tháng đã chốt sổ | Bị chặn (tồn không âm hoặc ghi lùi làm tồn âm; tháng đã chốt sổ); ghi lùi hợp lệ thì chênh theo sổ của ngày đó, kèm cảnh báo ghi lùi |
| NT-120 | Phiếu có cả dòng gõ chênh tay (nhãn −3) và dòng đếm (chai đếm 97) | Cả hai chạy: nhãn 47, chai 97. Dòng đếm trùng dòng tồn với một dòng khác thì bị chặn |
| NT-121 | Người không có quyền xem giá lấy tồn, đếm, người khác xác nhận qua đường API | Làm được hết; không thấy đơn giá, thành tiền ở bất kỳ bước nào. Số đếm âm bị từ chối; số đếm trên phiếu không phải điều chỉnh bị chặn |
| NT-122 | Người chỉ có quyền xem, người sửa được phiếu mà không có quyền xem tồn, người công ty khác bấm *Lấy tồn sổ của kho* | Bị từ chối (403, 403, 404); người không xem được tồn không thấy nút; phiếu không có dòng nào |

Tổng 122 tình huống.

## 3. Chưa nghiệm thu ở đợt 1

| Phần | Vì sao |
|---|---|
| Giữ hàng cho đơn, phiếu tự sinh từ đơn | Đợt 2. Ở đợt 1 Điều phối lập tay phiếu *Xuất sản xuất theo đơn* |
| Đối chiếu với nơi gia công, kiểm kê, hao hụt so với mức cho phép | Đợt 3 |
| Lệnh phối, kho nguyên liệu và ruột theo lô, phong tỏa lô, truy xuất lô | Đợt 4 |
| Chặn xuất lô hết hạn | Chủ dự án chốt 11/12/2026: chỉ cảnh báo. Các điểm khác ở mục 13.3 của tệp 01 đã chốt theo đề xuất, các tình huống giữ nguyên |

## 4. Thay đổi

| Bản | Ngày | Tình huống | Đổi gì, vì sao |
|---|---|---|---|
| 0.2 | 21/12/2026 | NT-78, NT-84, NT-90 | Viết lại theo hành vi hiện tại: sửa số nhận trên đơn mua hàng nay tự sinh phiếu bù (đồng bộ hai chiều ĐMH và sổ kho); nhận hàng vào kho bật sổ nay tự lập phiếu nhập; cây kho ba cấp cố định, API bỏ qua kho cha gửi lên |
| 0.2 | 21/12/2026 | NT-25, NT-27, NT-67, NT-107, NT-109 | Sửa phần lệch: chuyển giữa hai kho vật lý đi hai bước qua Đang vận chuyển; *Phát hiện lỗi* lấy từ ngăn Dùng được; màn tồn chia theo ngăn kho con; xuất nhập tồn mặc định ra mọi tình trạng tách dòng; bảng kê có cả phiếu đã hủy và phiếu hủy số âm |

Chấm theo bài kiểm tự động ở [biên bản 21/12/2026](../kiem-thu/261221-cham-122-tinh-huong-nghiem-thu.md).
