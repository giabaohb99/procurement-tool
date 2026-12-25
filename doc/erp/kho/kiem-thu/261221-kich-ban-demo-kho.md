# Kịch bản demo Kho cho người dùng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (Agent 4 viết và chạy thử, A1 giao) | Nháp, đã chạy thử trên deverp | bao-CR-810 |
| 0.2 | 21/12/2026 | NSU209 (Agent 4, A1 giao) | Thêm bước 3b *Nhận hàng nhiều lô*, chưa chạy thử | bao-CR-810 |
| 0.3 | 23/12/2026 | NSU209 (Agent 4, A1 giao) | Thêm bước 3c *Nhập theo quy cách*, 3d *Xuất theo lô*, 7b *Thành phẩm có seri*; mục 8 *Thứ tự bấm*; đã chạy thử các bước mới trên deverp | bao-CR-810 |
| 0.4 | 24/12/2026 | NSU209 (Agent 4, A1 giao) | Màn Kho › Số seri bỏ khỏi menu (chủ dự án chốt 24/12): bước 7b và mục 8 tra seri bằng ô tìm Tồn kho, xem khối *Số seri của mã này* và hộp lịch sử ở Chi tiết một mã; đã đi thử trên deverp với DEMO-IT004, DEMO-IT001 | bao-CR-810 |
| 0.5 | 25/12/2026 | NSU209 (Agent 6, A1 giao) | Thêm bước 12 *Mã chưa có đơn vị*, bước 13 *Trợ lý Kho*; dùng hai tài khoản demo Kho; chia bản đủ và bản gọn; bỏ các lời dặn cho lỗi đã sửa (mục 7.5). Bước 12, 13 và phần sửa **chưa chạy thử** | bao-CR-810 |
| 0.6 | 25/12/2026 | NSU209 (Agent 6, A1 giao) | Ghi tên ba tài khoản demo Kho và chia lại ai bấm bước nào theo đúng quyền: người xác nhận kiểm kê, hủy phiếu là **Quản lý kho**; xem giá chuyển từ bước 3c, 4 sang bước 10; bước 12 dùng mã DEMO-B5-01. **Chưa chạy thử** | bao-CR-810 |
| 0.7 | 25/12/2026 | NSU209 (Agent 6, A1 giao) | Đọc lại bằng mắt người xem: sửa lời ở bước 3c, 3d, 9, 10 cho khớp dữ liệu chạy thử còn trên dev và quyền của KHO_QL. **Chưa chạy thử** | bao-CR-810 |
| 0.8 | 25/12/2026 | NSU209 (Agent 6, A1 giao) | Ghi thẳng mã, số đặt theo dữ liệu A1 đọc trên dev: TM02 là nắp **NAP0029** và thùng **THI0002**, không phải hai mã thùng; tính lại số ở bước 2, 3, 3d, 5 đến 10. **Chưa chạy thử** | bao-CR-810 |
| 0.9 | 25/12/2026 | NSU209 (Agent 6, A1 báo) | Theo dev 03447b55f: ba tài khoản demo, công ty của hai kho, mã DEMO-B5-01 đã có; bước 12 nói rõ mã này **không có gợi ý**, người dẫn tự chọn **Cái**; bước 2 đổi chữ *Kết quả kiểm* thành *Kiểm lúc giao*. **Chưa chạy thử** | bao-CR-810 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Chuẩn bị](#2-chuẩn-bị)
3. [Câu chuyện](#3-câu-chuyện)
4. [Kịch bản từng bước](#4-kịch-bản-từng-bước)
5. [Câu hỏi cho người dùng tại buổi demo](#5-câu-hỏi-cho-người-dùng-tại-buổi-demo)
6. [Dữ liệu demo](#6-dữ-liệu-demo)
7. [Kết quả chạy thử](#7-kết-quả-chạy-thử)
8. [Thứ tự bấm trong buổi demo](#8-thứ-tự-bấm-trong-buổi-demo)

## 1. Mục đích

Buổi demo khoảng 45 phút (bản gọn) hoặc hơn một giờ (bản đủ) cho thủ kho, thu mua, kế toán xem phần Kho trên dev, theo **một câu chuyện liền mạch**: hàng từ đơn
mua về kho, chuyển kho, xuất cho sản xuất, kiểm kê, xem tồn, xem báo cáo, hủy một phiếu sai. Mục tiêu của buổi là người dùng
thấy chức năng và chốt chức năng trước, chưa cần dữ liệu thật (chủ dự án chốt 21/12: demo trước, dữ liệu sau).

Người dẫn demo đọc cột *Câu nói gợi ý* để giữ mạch chuyện; không cần đọc nguyên văn.

## 2. Chuẩn bị

| Việc | Ai | Ghi chú |
|---|---|---|
| Đăng nhập deverp bằng **KHO_TK**, đổi tài khoản bằng menu *Đổi tài khoản nhanh* theo bảng *Tài khoản* ngay dưới | Người dẫn | Phiếu điều chỉnh, phiếu xuất hủy và việc hủy phiếu phải do **người khác người lập** bấm (luật 21). Thử đổi đủ một vòng trước buổi demo. Ba tài khoản đã có trên dev (Điều phối báo 25/12) |
| Tải lại trang rồi đọc mã bản ở chân trang, so với mã Điều phối báo | Người dẫn | Trang mở sẵn từ hôm trước còn chạy bản cũ |
| Bề rộng màn chiếu 1440 trở lên | Người dẫn | Bảng rộng, ở 1024 người xem phải nhìn bảng cuộn ngang |
| Dùng ĐMH **DEMO-DMH-TM02** cho buổi demo (chưa nhận lần nào) | Người dẫn | DEMO-DMH-TM01 đã dùng để chạy thử. Bước 3b, 3d dùng **DEMO-DMH-NM01**; bước 3c dùng **DEMO-DMH-QC01**. Còn dư NM02 nếu cần làm lại. Đơn nào đã dùng để thử: mục 6 |
| Bước 3b gõ số lô **mới** (DEMO-L11, DEMO-L12), ngày sản xuất **trước** hạn dùng | Thủ kho | Gõ trùng lô đã có (vd DEMO-L01, DEMO-L02 của PN00039) mà khác ngày thì máy giữ ngày cũ, không báo. Biên bản `261221-ra-ma-lo-cum-a-b.md` mục 7, G1. Ô ngày có hộp chọn tháng và năm, không phải bấm từng tháng |
| Bước 7b dán dải seri **DEMO-IC001 đến DEMO-IC010** | Thủ kho Lab | Dải DEMO-IT001 đến DEMO-IT010 đã dùng để chạy thử |
| Đơn TM02, NM01: **chọn tay** Kho nhận *Dego Cần Thơ* | Thủ kho | Hai đơn này ghi *Kho nhà máy Dego Organic*. Từ 22/12 đây là một kho vật lý riêng trên dev (mã DEGOORGANIC) nên máy điền sẵn kho này; câu chuyện demo nhận về Dego Cần Thơ nên phải đổi tay ở lần nhận đầu (mục 7, N1); lần sau trong cùng đơn máy nhớ kho vừa chọn. Đơn mới QC00, QC01, NM03 đã trỏ Dego Cần Thơ, hộp tự điền đúng |

**Tài khoản**

| Tài khoản | Vai | Làm được | Không làm được | Dùng ở bước |
|---|---|---|---|---|
| **KHO_TK** | Thủ kho, được giao ba kho Dego Cần Thơ, Kho Lab Dego, Kho nhà máy Dego Organic | Nhận hàng theo ĐMH, lập và xác nhận phiếu, in phiếu, hỏi Trợ lý | Xem giá, hủy phiếu, xuất tệp | 1 đến 8, 11 (lập), 13 (soạn phiếu) |
| **KHO_QL** | Quản lý kho (vai Quản lý sản xuất) | Xác nhận phiếu điều chỉnh, kiểm kê; hủy phiếu người khác lập; xem giá, báo cáo; duyệt chặng 1 trên web và qua Trợ lý | | 8 (xác nhận), 9, 11 (hủy), 13 (hỏi) |
| **KHO_KT** | Kế toán kho | Xem giá, xem báo cáo, xuất tệp | Xác nhận phiếu, hủy phiếu | 10 |
| Tài khoản của người dẫn, có quyền **sửa Sản phẩm** | | Ghi đơn vị cho mã | | 12 |

Thứ tự đổi: KHO_TK (bước 1 đến 8) → KHO_QL (xác nhận ở 8, bước 9) → KHO_KT (10) → KHO_TK (lập ở 11) → KHO_QL (hủy ở 11, hỏi ở 13) → KHO_TK
(soạn phiếu ở 13). Bản đủ thêm bước 12 bằng tài khoản người dẫn, đặt **sau cùng** để đỡ một lần đổi. Mỗi lần đổi xong nhìn tên ở góc phải trên rồi mới bấm tiếp.

## 3. Câu chuyện

Công ty đặt nắp chai và thùng carton (ĐMH DEMO-DMH-TM02). Hàng về **Dego Cần Thơ**: nắp giao thiếu, thùng
có một phần bị móp, thủ kho để vào ngăn **Lỗi**. Cùng ngày một xe nắp khác về **hai lô** (ĐMH DEMO-DMH-NM01); chai đặt theo **Thùng**
được đếm theo thùng, mở ra thiếu vài chai (ĐMH DEMO-DMH-QC01). Nắp được **xuất cho sản xuất theo lô hạn gần trước**. Một phần nắp được **chuyển sang Kho Lab Dego** để đóng gói thử; dọc
đường mất 20 cái, 30 cái bị lỗi. Kho Lab **xuất nắp cho sản xuất** theo lệnh. Cuối ngày Kho Lab **kiểm kê**, thấy
thiếu 2 cái, quản lý kho xác nhận điều chỉnh. Thành phẩm ICARE làm xong được **nhập kho kèm số seri**, xuất 3 chai, tra lại một seri
xem nó đi đâu. Quản lý xem **tồn kho tổng**, **chi tiết một mã**, **báo cáo xuất nhập tồn**, xuất
Excel. Cuối cùng một phiếu xuất lập nhầm số được **hủy** và lập lại. Sau câu chuyện là hai
phần thêm: **điền đơn vị** cho mã còn thiếu, và **hỏi Trợ lý** thay cho tự tìm.

Vai: **Thu mua** (Ms Ngân hoặc Ms Mi), **Thủ kho Cần Thơ**, **Thủ kho Lab**, **Quản lý kho**, **Kế toán kho**. Một người dẫn có thể
đóng nhiều vai; đổi vai thì nói rõ *giờ em là thủ kho Lab*. Thu mua ở bước 1 và hai thủ kho đều bấm bằng KHO_TK.

**Số để đối chiếu, mã NAP0029** (nắp). Trước demo Dego Cần Thơ đã có 3.500 của lần chạy thử 23/12: lô DEMO-T22 2.500, không lô 1.000.

| Sau bước | Dego Cần Thơ, bản đủ | Dego Cần Thơ, bản gọn | Kho Lab, dùng được | Kho Lab, Lỗi |
|---|---:|---:|---:|---:|
| 2 nhận 4.000 | 7.500 | 7.500 | 0 | 0 |
| 3b nhận 11.500 sau khi sửa số | 19.000 | | 0 | 0 |
| 3d xuất 8.000 | 11.000 | | 0 | 0 |
| 5, 6 chuyển 1.000, hao hụt 20 | 10.000 | 6.500 | 950 | 30 |
| 7 xuất 300 | 10.000 | 6.500 | 650 | 30 |
| 8 kiểm kê thiếu 2 | 10.000 | 6.500 | 648 | 30 |

Tổng công ty ở bước 9: **10.678** (bản đủ) hoặc **7.178** (bản gọn). Điều phối đọc dev 25/12: trước demo mã này chỉ có 3.500 ở Dego Cần Thơ, không kho nào khác; từ giờ tới buổi demo không dùng mã này cho việc thử khác. Bước 11 lập rồi hủy nên không đổi số.

## 4. Kịch bản từng bước

Thời lượng ghi bên cạnh tên bước. Chọn một trong hai bản, chừa thêm 5 phút hỏi đáp:

| Bản | Bước | Cộng lại |
|---|---|---|
| **Đủ** | 1, 2, 3, 3b, 3c, 3d, 4, 5, 6, 7, 7b, 8, 9, 10, 11, 13, 12 | 62 phút |
| **Gọn** | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13 | 44 phút |

Bỏ thêm khi thiếu giờ: 12, rồi 7b, rồi 3c, rồi 3b cùng 3d (3d cần nắp nhận ở 3b). Các bước khác cần nhau theo đúng thứ tự.

### Bước 1. Thu mua: đơn mua đã duyệt chờ hàng về (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thu mua | Kho › Nhận hàng theo ĐMH | Gõ *DEMO* vào ô tìm | Danh sách ĐMH đã duyệt, cột Tiến độ nhận *Chờ nhận* | *Đơn mua duyệt xong là nằm ở đây cho kho nhận, không phải gửi giấy xuống kho.* |
| Thu mua | (cùng màn) | Mở ô lọc *Tiến độ nhận*, *Kho nhận* | Lọc theo kho, theo tiến độ | *Thủ kho chỉ thấy đơn về kho mình được giao.* |
| Thu mua | (cùng màn) | Bấm số **DEMO-DMH-TM02** | Màn nhận hàng: đầu đơn (nhà cung cấp, công ty, người phụ trách), mỗi mã một khối *Đặt / Đã nhận / Còn lại* | *Mỗi dòng hàng có số đặt, đã nhận, còn lại; nhận nhiều lần cũng được.* |

### Bước 2. Thủ kho Cần Thơ: nhận thiếu (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng DEMO-DMH-TM02 | Khối **NAP0029** (nắp, đặt 10.000 Cái), bấm **Ghi lần nhận** | Hộp *Ghi lần nhận*: Lần giao, Kho nhận, Tình trạng hàng, Vào ngăn, Số lượng (điền sẵn số còn lại), Ngày nhận, Kiểm lúc giao (dev 03447b55f còn ghi *Kết quả kiểm*, lượt dựng kế mới đổi chữ) | *Máy điền sẵn số còn lại; mình sửa thành số thực nhận.* |
| Thủ kho CT | Hộp Ghi lần nhận | Chọn Kho nhận **Dego Cần Thơ**; sửa Số lượng từ 10.000 thành **4.000**; bấm nút **Thiếu**; **Xác nhận** | Khối mã: *Đã nhận 4.000, Còn lại 6.000*; bảng lần giao có dòng *Ngoài kế hoạch*, cột *Đối chiếu: Sổ kho 4.000*, *Kiểm lúc giao: Thiếu* | *Nhận thiếu thì đơn vẫn mở phần còn lại; lần sau xe giao bù thì ghi tiếp.* |

### Bước 3. Thủ kho Cần Thơ: nhận có hàng lỗi vào ngăn Lỗi (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng DEMO-DMH-TM02 | Khối **THI0002** (thùng, đặt 2.000 Cái), **Ghi lần nhận**; Kho nhận **Dego Cần Thơ**; Tình trạng hàng **Lỗi**; Số lượng 200; nút **Lỗi**; Xác nhận | Ô *Vào ngăn* đổi thành nhãn đỏ **Lỗi**; thông báo *Đã ghi lần nhận, phiếu PN...* | *Hàng móp không trộn với hàng tốt: vào ngăn Lỗi của chính kho đó, vẫn tính vào tồn nhưng tách riêng.* |
| Thủ kho CT | (cùng khối) | **Ghi lần nhận** lần nữa; Tình trạng **Dùng được**; số còn lại **1.800**; nút **Đạt**; Xác nhận | Khối mã: *Đã nhận* bằng số đặt, *Còn lại 0*; hai dòng lần giao (Lỗi, Đạt) | *Một lần giao chia hai phần: phần tốt và phần lỗi.* |

### Bước 3b. Thủ kho Cần Thơ: một xe giao hai lô, sửa số một lô (4 phút)

Đơn **DEMO-DMH-NM01**, mã **NAP0029** (Nắp HD cổ 50 trắng, đặt 20.000 cái). Xe giao 12.000 cái: 7.000 lô DEMO-L11, 4.000 lô
DEMO-L12, 1.000 cái thùng mất nhãn không rõ lô.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng theo ĐMH | Gõ *NM01*, mở **DEMO-DMH-NM01**; khối **NAP0029**, bấm **Ghi lần nhận** | Hộp *Ghi lần nhận* như bước 2, thêm nút **Thêm lô** kèm chữ *Không bắt buộc* | *Hàng không cần theo lô thì bỏ qua nút này, hộp y như cũ.* |
| Thủ kho CT | Hộp Ghi lần nhận | Kho nhận **Dego Cần Thơ**; Số lượng **12.000**; bấm **Thêm lô** | Bảng lô hiện một dòng, ô Số lượng điền sẵn 12.000 | |
| Thủ kho CT | Bảng lô | Dòng 1: Số lô **DEMO-L11**, Ngày sản xuất **01/12/2026**, Hạn dùng **01/06/2027** (chọn tháng, năm ở đầu lịch), Số lượng **7.000**. Bấm **Thêm lô**; dòng 2: **DEMO-L12**, **10/12/2026**, **10/09/2027**, Số lượng **4.000** | Dòng 2 điền sẵn 5.000 (phần chưa gán), sửa thành 4.000; dưới bảng *Còn 1.000 Cái chưa gán lô; máy ghi phần này thành hàng không lô* | *Mỗi lô một dòng, có ngày sản xuất, hạn dùng. Phần không rõ lô máy vẫn nhận, ghi là không lô.* Mã có khai số ngày hạn dùng thì chọn ngày sản xuất là máy tự điền hạn dùng |
| Thủ kho CT | Hộp Ghi lần nhận | Nút **Đạt**; **Xác nhận** | Thông báo *Đã ghi lần nhận, phiếu PN...*; khối mã *Đã nhận 12.000, Còn lại 8.000*. Mở dòng lần giao: dưới số phiếu ghi *Lô DEMO-L11 · NSX 01/12/2026 · HSD 01/06/2027 7.000 Cái*, *Lô DEMO-L12 … 4.000*, *Không lô 1.000* | *Một xe là một lần nhận, một phiếu nhập; trong phiếu mỗi lô một dòng.* |
| Thủ kho CT | (cùng lần nhận) | Đếm lại thấy lô DEMO-L12 chỉ có 3.500: bấm **Sửa số nhận** | Hộp *Sửa số nhận PN...*: ba ô số, mỗi lô một ô (*Lô DEMO-L11 đang ghi 7.000*, *Lô DEMO-L12 đang ghi 4.000*, *Không lô đang ghi 1.000*) | *Lần nhận nhiều lô thì sửa đúng lô sai, lô khác để nguyên.* |
| Thủ kho CT | Hộp Sửa số nhận | Ô DEMO-L12 gõ **3.500**; Lý do *Đếm lại thiếu 500*; **Sửa số nhận** | Phiếu cũ hủy, phiếu nhập mới PN...; khối mã *Đã nhận 11.500, Còn lại 8.500*; lần nhận mới vẫn ghi đúng hai lô, DEMO-L12 3.500 | *Sửa số là máy hủy phiếu cũ, ghi phiếu mới, đơn mua tự cập nhật; lô vẫn giữ nguyên.* |
| Thủ kho CT | Bấm số phiếu PN mới | Màn chi tiết phiếu | Ba dòng NAP0029: DEMO-L11 7.000, DEMO-L12 3.500, không lô 1.000 | *Sau này xuất hàng, máy lấy lô hạn gần trước* (bước 3d). |

### Bước 3c. Thủ kho Cần Thơ: nhận chai theo thùng, mở ra thiếu (4 phút)

Đơn **DEMO-DMH-QC01** (Thành Phát, kho Dego Cần Thơ). Dòng **CPT0234** (Chai PET 500ml, tồn theo Cái) đặt **20 Thùng**; dòng
**CHT0117** (Chai HDPE 500ml) đặt **2.000 Cái**. Xe giao 10 thùng chai PET, mỗi thùng 200 chai, đếm ra thiếu 5 chai.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng theo ĐMH | Gõ *QC01*, mở **DEMO-DMH-QC01**; khối **CPT0234**, **Ghi lần nhận** | Hộp tự mở phần **Nhập theo quy cách**, ô *Đơn vị đóng gói* khóa **Thùng**; Kho nhận tự điền *Dego Cần Thơ* | *Đơn đặt theo thùng thì kho đếm theo thùng, máy tự đổi ra số chai để vào sổ.* |
| Thủ kho CT | Hộp Ghi lần nhận | Ô *Quy cách* máy điền sẵn **200** (nhớ từ lần chạy thử PN00063, cùng nhà cung cấp Thành Phát); trống hay số khác thì gõ **200**, chọn **Dùng 1 Thùng = 200 Cái**; *Số kiện hàng* **10** | *Số vào kho (Cái)* tự ra **2.000**; dòng dưới *Đơn đặt theo Thùng: đếm theo Thùng, đơn ghi đã nhận 10 Thùng* | *Lần trước nhà cung cấp này giao thùng 200 chai nên máy nhớ sẵn; mình đếm thùng, máy nhân ra.* |
| Thủ kho CT | (cùng hộp) | Sửa *Số vào kho* thành **1.995**; nút **Thiếu**; **Xác nhận** | Ngay khi sửa: câu màu cam *Thiếu 5 Cái so với 10 Thùng × 200 = 2.000*, nút **Tính lại**. Sau khi xác nhận: khối mã *Đã nhận 10, Còn lại 10* (Thùng); lần giao ghi *Kho thực nhập 1.995 Cái, thiếu 5* | *Đơn mua vẫn ghi đủ 10 thùng để đối chiếu nhà cung cấp; kho ghi đúng số chai đếm được. Chênh lệch máy tự ghi lại.* |
| Thủ kho CT | Bấm số phiếu PN vừa sinh | Màn chi tiết phiếu | Dòng CPT0234: *Số thực 1.995*, dưới là *Thiếu 5 Cái so với 10 Thùng × 200*; *Số thùng 10*, *Quy cách thùng 200*. Không có cột giá | *Thủ kho chỉ lo số lượng; giá để kế toán xem* (bước 10). Ghi lại số phiếu PN này |
| Thủ kho CT | Phiếu PN | **In phiếu** | Bản in *Phiếu đề nghị nhập kho*: SL thực nhập 1.995, cột Ghi chú *Thiếu 5 Cái so với 10 Thùng × 200* | *Giấy ký với nhà cung cấp có sẵn câu thiếu.* Chỉ xem, bấm **Đóng**, không cần in |
| Thủ kho CT | Nhận hàng DEMO-DMH-QC01 | Khối **CHT0117**, **Ghi lần nhận**; bấm **Nhập theo quy cách (Thùng, Hộp, Kiện...)** | Ô *Quy cách* điền sẵn số của lần nhận gần nhất của chính mã này (lần chạy thử PN00064 là **100**; đã chạy phiếu kiểm 1 thì có thể là số khác); mở danh sách có thêm quy cách các mã khác từng dùng, trong đó có **200** | *Mỗi mã, mỗi nhà cung cấp máy nhớ quy cách riêng.* |
| Thủ kho CT | Hộp Ghi lần nhận | Quy cách **100** (đang là số khác thì gõ 100, chọn *Dùng 1 Thùng = 100 Cái*); *Số kiện hàng* **10**; **Đạt**; **Xác nhận** | *Số vào kho* 1.000; khối mã *Đã nhận 1.000, Còn lại 1.000* (Cái) | *Đơn đặt theo cái vẫn đếm theo thùng được.* |

### Bước 3d. Thủ kho Cần Thơ: xuất nắp cho sản xuất theo lô (3 phút)

Sau bước 3b, Dego Cần Thơ có NAP0029 lô DEMO-L11 7.000 (hạn 01/06/2027), DEMO-L12 3.500 (hạn 10/09/2027), không lô 1.000.
Cùng mã này còn có 4.000 không lô nhận ở bước 2 và hàng của lần chạy thử 23/12: lô DEMO-T22 2.500 (cùng hạn 10/09/2027), không lô 1.000. Danh sách lô vì vậy có
thêm một dòng DEMO-T22, và *Không lô* ghi **6.000**. Người xem hỏi DEMO-T22 thì nói đó là hàng nhận từ đợt trước.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Phiếu kho | **Tạo phiếu › Phiếu xuất**; Loại **Xuất sản xuất theo đơn**; Công ty **DEGO HOLDING**; Kho **Dego Cần Thơ**; Chứng từ gốc **DEMO-LSX-01**; Ghi chú *[DEMO] ...* | *Lấy từ: Dùng được · Dego Cần Thơ*; ô *Chứng từ gốc* có dấu * | |
| Thủ kho CT | Dòng 1 | Mã **NAP0029**; bấm ô **Lô** | Danh sách lô xếp **hạn gần nhất trước**: *DEMO-L11 · 01/06/2027 (còn ... ngày) · Còn 7.000*, rồi DEMO-T22 và DEMO-L12 (cùng hạn), *Không lô* cuối; dòng chữ *Xếp như máy chọn: hạn dùng gần nhất trước* | *Máy đưa lô sắp hết hạn lên đầu để kho xuất trước, đỡ hàng quá hạn.* |
| Thủ kho CT | (cùng dòng) | Chọn **DEMO-L11**; *Số thực* **7.000**. **Thêm dòng**: NAP0029, lô **DEMO-L12**, *Số thực* **1.000** | Hai dòng, mỗi dòng một lô | *Một phiếu xuất lấy nhiều lô, mỗi lô một dòng.* |
| Thủ kho CT | Đầu phiếu | **Lưu và kiểm tồn**; **Xác nhận**; **Đồng ý xác nhận** | Hộp xác nhận ghi từng lô: *Lô DEMO-L11 · HSD 01/06/2027 · Tồn trước 7.000 · Tồn sau 0*, *Lô DEMO-L12 ... 3.500 → 2.500*; phiếu có số PX chính thức | *Sổ kho trừ đúng lô đã xuất; tra ngược được lô nào vào lệnh nào.* |

### Bước 4. Ghi sổ: phiếu nhập tự có (2 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Kho › Phiếu kho | Mở menu | Các phiếu nhập **PN...** mới nhất (bản gọn: ba phiếu), loại *Nhập mua*, kho *Dego Cần Thơ* hoặc *Dego Cần Thơ › Lỗi*, cột *Chứng từ gốc* là số ĐMH, *Đã xác nhận* | *Ghi lần nhận là kho đã vào sổ; không phải lập phiếu nhập lần nữa.* |
| Thủ kho CT | (cùng màn) | Bấm một phiếu PN | Màn chi tiết phiếu: dòng hàng, số lượng, kiểm duyệt *Đang ở chặng 1/2*; không có đơn giá | *Hàng đã vào sổ; phần duyệt chạy sau, không giữ hàng lại.* Ghi lại số phiếu để mở ở bước 10 |

### Bước 5. Thủ kho Cần Thơ: chuyển sang Kho Lab, bước gửi (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Phiếu kho | **Tạo phiếu › Phiếu chuyển** | Phiếu chuyển mới (nháp) | |
| Thủ kho CT | Phiếu chuyển mới | Loại nhập xuất **Chuyển kho**; Công ty **DEGO HOLDING**; Kho giao **Dego Cần Thơ**; Kho đến **Kho Lab Dego**; Ghi chú *[DEMO] ...* | Dưới Kho đến hiện câu *Đi hai bước: hàng sang Đang vận chuyển khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận* | *Hai kho khác địa điểm thì hàng đi qua Đang vận chuyển; chưa ai nhận thì chưa vào kho đích.* |
| Thủ kho CT | Phần Dòng hàng | Gõ **NAP0029**; **Số yêu cầu** và **Số thực** 1.000; để trống ô Lô | Lưu xong ô Lô tự ghi **DEMO-T22**; dưới bảng có câu *Máy lấy lô có hạn dùng gần nhất trước; bấm ô Lô để đổi.* | *Không chọn lô thì máy lấy lô có hạn gần nhất.* |
| Thủ kho CT | Đầu phiếu | **Lưu và kiểm tồn**, rồi **Xác nhận xuất** | Hộp *Xác nhận xuất khỏi Dego Cần Thơ*: Tồn trước, Tồn sau từng dòng, ô Thực xuất sửa được | *Trước khi xuất máy cho thấy tồn trước, tồn sau; thiếu tồn thì chặn ngay.* |
| Thủ kho CT | Hộp xác nhận | **Đồng ý xác nhận** | Nhãn *Đã xác nhận* + *Đang vận chuyển · 0 ngày*; nút **Nhận hàng** | |

### Bước 6. Thủ kho Lab: nhận hàng đi đường, có lỗi và hao hụt (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | Nút **Đang vận chuyển (n)** | Lọc ra các phiếu đang đi | *Thủ kho kho đến biết có hàng đang tới.* |
| Thủ kho Lab | Phiếu chuyển vừa gửi | **Nhận hàng** | Hộp *Nhận hàng tại Kho Lab Dego*: Đã gửi, Đã nhận, Còn phải nhận, ô **Nhận dùng được**, **Nhận lỗi**, cột **Còn thiếu**, nút **Vẫn còn đang đi** / **Hao hụt**; khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* | *Ô để trống, thủ kho đếm thật rồi gõ; không đếm thì bấm Đủ như phiếu.* |
| Thủ kho Lab | Hộp nhận hàng | Nhận dùng được 950, Nhận lỗi 30; Còn thiếu hiện 20; bấm **Hao hụt** | Khung tóm tắt ghi ba việc: phiếu nhận 950 vào Kho Lab Dego, phiếu nhận 30 vào ngăn Lỗi, phiếu xuất hao hụt 20 ở Đang vận chuyển | *Mất dọc đường thì ghi hao hụt; nếu xe sau chở tiếp thì chọn Vẫn còn đang đi.* |
| Thủ kho Lab | Hộp nhận hàng | **Xác nhận nhận hàng** | Thông báo *Đã nhận hàng: PC..., PC..., PX...*; phiếu gửi đổi nhãn **Đã nhận xong (hao hụt 20)** | |

### Bước 7. Thủ kho Lab: xuất cho sản xuất (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu xuất** | | |
| Thủ kho Lab | Phiếu xuất mới | Loại **Xuất sản xuất theo đơn**; Công ty; Kho **Kho Lab Dego**; **Chứng từ gốc** gõ số lệnh (vd *DEMO-LSX-02*); Mã đơn Kinh doanh; dòng **NAP0029**, Số yêu cầu = Số thực 300 | *Lấy từ: Dùng được · Kho Lab Dego* (loại nhập xuất quyết định lấy ngăn nào) | *Xuất cho sản xuất phải ghi số lệnh làm chứng từ gốc; thiếu là máy chặn.* |
| Thủ kho Lab | Đầu phiếu | **Lưu và kiểm tồn**, **Xác nhận**, **Đồng ý xác nhận** | Phiếu có số chính thức PX..., tồn Kho Lab giảm 300 | |

### Bước 7b. Thủ kho Lab: thành phẩm có số seri (4 phút)

Mã **HH00005** (ICARE Anti Coro nCoV Chanh Trà Xanh 500ml, tồn theo Cái). Sản xuất làm xong 10 chai, mỗi chai một số seri.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu nhập**; Loại **Nhập thành phẩm**; Công ty **DEGO HOLDING**; Kho **Kho Lab Dego**; Chứng từ gốc **DEMO-LSX-05**; Ghi chú *[DEMO] ...* | | |
| Thủ kho Lab | Dòng 1 | Mã **HH00005**; *Số thực* **10**; bấm **Seri** | Hộp *Số seri của HH00005*: ba cách *Dán danh sách*, *Quét mã vạch*, *Dải số*; *Không bắt buộc, không cần khớp số lượng* | *Có máy quét thì quét, có danh sách thì dán, số liền nhau thì gõ đầu cuối.* |
| Thủ kho Lab | Hộp seri | *Dải số* **DEMO-IC001** đến **DEMO-IC010**; **Sinh dải**; **Lưu seri** | *Đã có 10 seri*, liệt kê từ DEMO-IC001 đến DEMO-IC010; dòng phiếu ghi *10 seri* | |
| Thủ kho Lab | Đầu phiếu | **Lưu và kiểm tồn**; **Xác nhận**; **Đồng ý xác nhận** | Hộp xác nhận báo vàng *Mã HH00005 chưa có giá ... giá trị tạm ghi 0* (mã chưa từng mua); dòng *Không lô · 10 seri*, tồn Kho Lab +10 | *Thành phẩm chưa có giá vốn thì máy ghi tạm 0 và nói rõ.* |
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu xuất**; Loại **Xuất bán nội bộ**; Công ty; Kho **Kho Lab Dego**; **Công ty mua** chọn một công ty trong nhóm; Chứng từ gốc *DEMO-BNB-01* | Ô *Công ty mua* chỉ hiện với loại xuất bán nội bộ | Chọn Công ty mua để hộp lịch sử seri có cột *Đối tác* |
| Thủ kho Lab | Dòng 1 | Mã **HH00005**; bấm **Seri** | Phần **Chọn seri đang trong kho**: mỗi seri một ô chọn, kèm *Kho Lab Dego*. Có cả 7 seri DEMO-IT của lần chạy thử; gõ *DEMO-IC* vào ô *Gõ đầu số seri để tìm* để chỉ còn 10 seri vừa nhập | *Xuất thì chọn trong số seri đang có trong kho, không gõ lại.* |
| Thủ kho Lab | Hộp seri | Tích **DEMO-IC001, DEMO-IC002, DEMO-IC003**; **Lưu seri** | Dòng phiếu *3 seri*, *Số thực* **3** | *Số thực* tự điền 3 theo số seri đã chọn; đã gõ sẵn số khác thì máy giữ số đã gõ |
| Thủ kho Lab | Đầu phiếu | **Lưu và kiểm tồn**; **Xác nhận**; **Đồng ý xác nhận** | *Không lô · 3 seri*; tồn Kho Lab của DEGO giảm 3 (17 → 14 nếu còn 7 chai của lần chạy thử). Kho Lab có thể còn 5 chai của công ty IDA (PN00071): đứng dòng riêng, không cộng vào | |
| Thủ kho Lab | Kho › **Tồn kho** | Đặt con trỏ vào ô tìm (*Tìm mã, tên hàng, số seri...*), quét hoặc gõ **DEMO-IT004** | Máy mở luôn **Chi tiết một mã** HH00005, thương hiệu ICARE, đầu trang có ô *Seri DEMO-IT004*. Ô số *Có seri trong kho* ghi *x / tồn* và dòng nhỏ *N đã ra*; bảng *Số lượng ở …* cột **Có seri** ghi dải *DEMO-IT004 → DEMO-IT010* | *Quét tem trên chai là ra ngay mã hàng, đang nằm ở kho nào.* |
| Thủ kho Lab | Chi tiết một mã | Khối **Số seri của mã này**: DEMO-IT004 đứng đầu, có viền; bấm dòng đó | Hộp lịch sử: phiếu nhập PN00069 *Vào Kho Lab Dego*. Bảng **Phiếu kho của mã này** có cột **Số seri**; ô **Lọc theo số seri** đã điền sẵn, chỉ còn phiếu có seri đó | |
| Thủ kho Lab | Kho › **Tồn kho** | Bấm **Quay lại**, xóa ô tìm, quét **DEMO-IT001** (đã bán ở lần chạy thử) | Lại mở Chi tiết một mã; khối Số seri: DEMO-IT001 đứng đầu, *Đã ra khỏi kho*, *Lần đi gần nhất PX00070*. Bấm dòng: hộp lịch sử hai dòng, PX00070 *Từ Kho Lab Dego* và PN00069 *Vào Kho Lab Dego* | *Khách báo một chai lỗi: quét số seri là biết chai đó nhập ngày nào, xuất phiếu nào, cho ai.* Hỏi **Q12** |

### Bước 8. Thủ kho Lab và quản lý kho: kiểm kê cuối ngày (5 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu điều chỉnh**; loại **Điều chỉnh theo kiểm kê**; Công ty; Kho **Kho Lab Dego**; Ghi chú; **Lưu nháp** | Phiếu PD... nháp; khung đỏ nhắc *phải do người khác người lập xác nhận* | *Kiểm kê là một phiếu điều chỉnh có số đếm, không phải màn riêng.* |
| Thủ kho Lab | Phiếu PD... | **Lấy tồn sổ của kho** | Máy thêm mọi dòng tồn đang có hàng ở ngăn Dùng được của Kho Lab, cột **Tồn sổ**, ô **Số đếm** để trống (*Chưa đếm*) | *Danh sách đếm máy lập sẵn theo sổ.* |
| Thủ kho Lab | (cùng phiếu) | Bật **Ẩn tồn sổ** | Cột tồn sổ ẩn | *Người đếm không nhìn số sổ, đếm thật rồi gõ.* |
| Thủ kho Lab | (cùng phiếu) | Gõ số đếm từng dòng; dòng **NAP0029** (sổ 650) gõ **648**, dòng khác gõ bằng sổ; **Lưu nháp** | Cột **Số chênh** đỏ -2 | *Ô để trống là chưa đếm, máy không cho xác nhận.* Có khoảng 7 dòng phải gõ (6 dòng sẵn có, thêm nắp vừa chuyển sang); chép số sổ ra giấy trước khi ẩn. Kho Lab giờ có thêm HH00005 (bước 7b và lần chạy thử 23/12): gõ số đếm bằng số sổ cho dòng này. Lượt 0.3 chưa chạy lại bước 8 với mã có seri |
| Quản lý kho (đổi sang **KHO_QL**) | Phiếu PD... | **Xác nhận** | Tồn NAP0029 ở Kho Lab từ 650 còn 648 | *Người lập không tự xác nhận được điều chỉnh; phải người thứ hai.* |

### Bước 9. Quản lý kho: Kho tổng, Tồn kho, chi tiết mã (5 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Quản lý kho | Kho › Kho tổng | Xem năm ô số đầu màn | Số mã còn hàng, giá trị tồn, trong đó hàng lỗi, số phiếu đang vận chuyển | *Kho tổng là cộng mọi kho vật lý và hàng đang trên đường.* |
| Quản lý kho | (cùng màn) | Gõ **NAP0029** vào ô tìm; bấm mũi tên ở đầu dòng | Dòng con: *Dego Cần Thơ › Dùng được ...*, *Kho Lab Dego › Dùng được ... · Lỗi ...* | *Một dòng là một mã, mở ra thấy nằm ở kho nào, ngăn nào.* |
| Quản lý kho | (cùng màn) | Bấm mã | Màn chi tiết mã: tồn tổng, giá bình quân, giá trị, ĐMH đang về; biểu đồ **Hàng vào ra** theo tuần; bảng **Số lượng ở các kho**; **Tiền trong kỳ**; **Phiếu kho của mã này**. Bảng *Đơn mua hàng có mã này* **không hiện** với KHO_QL, vì cần thêm quyền xem đơn mua hàng và yêu cầu thanh toán | *Một mã đi đâu, từ phiếu nào, giá bao nhiêu: xem một chỗ.* |
| Quản lý kho | Kho › Tồn kho | Cách xem **Theo mã**, **Theo kho**, **Chỉ Lỗi** | Chỉ Lỗi: các dòng ở ngăn Lỗi của từng kho kèm lần nhập gần nhất | *Muốn xử lý hàng lỗi thì vào đây; có nút chọn để chuyển hủy.* Hỏi câu Q1 ở mục 5 |

### Bước 10. Kế toán: xem giá, báo cáo kho, xuất Excel (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Kế toán (đổi sang **KHO_KT**) | Kho › Phiếu kho | Mở phiếu PN đã ghi lại ở bước 4 (bản gọn) hoặc bước 3c (bản đủ) | Cùng phiếu thủ kho vừa xem, nay **có đơn giá**. Phiếu ở 3c: *Đơn giá 2.005,0125*, dưới là *lúc nhập 2.000* | *Kế toán thấy giá theo đơn mua để đối chiếu hóa đơn; thủ kho thì không.* Phiếu 3c: *tiền 10 thùng chia cho 1.995 chai thực nhận nên đơn giá một chai nhích lên*, hỏi **Q11** |
| Kế toán | Kho › Báo cáo kho | Mở màn | Trang tổng quan: bốn ô số (mã đang tồn, cần đặt thêm, lỗi và chờ hủy, phiếu 90 ngày), ba biểu đồ (tồn theo kho vật lý, nhập xuất 90 ngày, hàng lỗi và chờ hủy) | *Mở vào là thấy toàn cảnh; bấm từng khối để vào báo cáo chi tiết.* |
| Kế toán | (cùng màn) | Bấm **Mở báo cáo KB03**; chọn kỳ 01/12 đến hôm nay; ô lọc **Mã hàng** chọn **NAP0029** | Năm ô số (số mã, đầu kỳ, nhập, xuất, cuối kỳ), cột giá trị nhập xuất theo tuần; bảng mỗi dòng là một mã ở một kho, một ngăn: Đầu kỳ, Nhập mua, Nhập khác, Xuất cho sản xuất, Xuất khác, Trong đó hao hụt, Chuyển đến, Chuyển đi, Điều chỉnh, Cuối kỳ (số lượng và giá trị) | *Đầu kỳ, nhập, xuất, cuối kỳ theo từng mã, từng kho; chuyển kho tách riêng cột.* 20 cái hao hụt nằm ở dòng *Đang vận chuyển*, cột *Trong đó hao hụt*. Cột nhập, xuất gồm cả số của lần chạy thử 23/12; *Cuối kỳ* khớp bảng ở mục 3 |
| Kế toán | (cùng màn) | Ô chọn mẫu, chọn **KB16 Giá trị tồn theo kho** | Ô số Tổng sổ sách, Dùng được, Chờ kiểm, Lỗi, Chờ hủy; biểu đồ cột ngang từng kho vật lý chia màu theo ngăn; bảng từng kho | *Giá trị tồn mỗi kho, tách phần lỗi, phần chờ hủy.* |
| Kế toán | (cùng màn) | **Xuất Excel** | Tệp Excel có khối đầu tệp và dòng tổng (Agent 3 đã soát, biên bản *261221-soat-bao-cao-kho.md*) | *Báo cáo nào cũng xuất được Excel, đúng bộ lọc đang chọn.* Hỏi Q8 |

### Bước 11. Thủ kho lập nhầm, quản lý kho hủy (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab (đổi về **KHO_TK**) | Phiếu xuất vừa xác nhận ở bước 7 | **Sao chép** | Phiếu xuất nháp mới, đủ đầu phiếu và dòng | *Lập lại phiếu giống phiếu cũ chỉ một nút.* |
| Thủ kho Lab | Phiếu sao chép | Sửa số thành 30 (giả như gõ nhầm, đúng ra là 3); Chứng từ gốc *DEMO-LSX-03*; **Xác nhận**; trong hộp, ô **Thực xuất** ghi 30; **Đồng ý xác nhận** | Phiếu có số chính thức | |
| Thủ kho Lab | Phiếu vừa xác nhận | Chỉ vào dãy nút đầu phiếu | **Không có** nút *Hủy phiếu*: vai Thủ kho không được hủy | *Phiếu đã vào sổ thì người khác phải hủy, để không ai tự sửa sổ một mình.* |
| Quản lý kho (đổi sang **KHO_QL**) | Cùng phiếu | **Hủy phiếu**; gõ lý do *Gõ nhầm số*; xác nhận | Phiếu gốc nhãn *Đã hủy*; một phiếu hủy mới (số khác) ghi ngược; tồn trả lại như trước | *Phiếu đã xác nhận không xóa, chỉ hủy: máy lập phiếu ngược, giữ dấu vết.* Hỏi Q9 |

### Bước 12. Người có quyền sửa Sản phẩm: điền đơn vị cho mã còn thiếu (3 phút)

Vì sao có bước này: mã chưa có đơn vị thì Kho không nhận, không xuất được. Đây là việc người dùng phải làm trước ngày chạy thật, nên cho họ
thấy nó nhẹ tới đâu.

Ba tài khoản demo Kho chỉ **xem** được màn này, không có ô chọn và nút *Ghi đơn vị*, nên bước này dùng tài khoản của người dẫn. Chỉ ghi trên mã
**DEMO-B5-01** (Điều phối tạo sẵn: chữ đơn vị *Hũ 50g*, đơn vị tồn để trống). Ghi một lần là mã rời danh sách, nên lúc chạy thử **dừng trước nút Ghi**;
lỡ ghi rồi thì nhờ Điều phối để trống lại đơn vị tồn.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Người dẫn | Kho › Mã chưa có đơn vị | Đọc dòng đầu màn | *Còn ... mã chưa có đơn vị: ... có gợi ý một đơn vị, ... nhiều đơn vị, ... chưa mua lần nào* | *Máy đọc các lần đã mua rồi gợi ý sẵn; không phải tra từng mã.* |
| Người dẫn | (cùng màn) | Ô *Kiểu dòng* chọn **Nhiều đơn vị**; bấm một dòng | Hộp chi tiết: đơn vị gợi ý kèm số lần, bảng *Các lần mua gần nhất* (tài khoản người dẫn thiếu quyền xem đơn mua hàng thì chỉ có câu đếm số lần) | *Mã mua lúc theo Cái, lúc theo Bộ thì máy không đoán, để mình chọn.* Bấm **Đóng** |
| Người dẫn | (cùng màn) | Trả *Kiểu dòng* về **Tất cả**; ô tìm gõ **DEMO-B5-01** | Còn một dòng, ghi *Chữ đang ghi: Hũ 50g, chưa khớp danh mục* và *Chưa mua lần nào trên hệ thống*. Máy **không gợi ý**, ô *Đơn vị chọn* còn trống | *Mã vừa xem có lần mua nên máy gợi ý được. Mã này chưa mua lần nào, chữ cũ Hũ 50g cũng không khớp đơn vị nào, nên máy để trống cho mình chọn.* |
| Người dẫn | (cùng dòng) | Bấm ô **Chọn đơn vị**, tự chọn **Cái** (danh mục Đơn vị tính trên dev không có *Hũ*), dòng được tick; **Ghi đơn vị**; đọc hộp, chỉ có một mã DEMO-B5-01; **Ghi** | *Đã ghi 1 mã*; mã rời danh sách, số ở dòng đầu giảm 1 | *Ghi xong là Kho lập phiếu được cho mã này.* Mã đã có tồn thì không đổi đơn vị được nữa |
| Người dẫn | (cùng màn) | Chỉ vào **Xuất Excel**, **Nhập Excel** và **Chọn nhanh các mã một đơn vị**, không bấm | | *Nhiều mã thì xuất Excel ra điền rồi nhập lại; máy cho xem trước, chưa ghi ngay.* Hỏi **Q14** |

### Bước 13. Quản lý kho và thủ kho: hỏi Trợ lý thay cho tự tìm (5 phút)

Mở bong bóng trợ lý ở góc dưới bên phải, bấm trò chuyện mới. **Không tải lại trang giữa chừng**: hiện nay tải lại thì thẻ có nút bấm sẽ mất.

| Ai bấm | Màn | Gõ, bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Quản lý kho (đang ở **KHO_QL**) | Trợ lý | *seri DEMO-IT004 đang ở đâu?* | Mã ICARE Chanh Trà Xanh 500ml, Kho Lab Dego, phiếu nhập PN00069, có link mở trang mã | *Hỏi bằng lời, không cần biết màn nào.* |
| Quản lý kho | Trợ lý | *NAP0029 còn bao nhiêu, ở kho nào?* | Tồn từng kho, tách phần lỗi; khớp số vừa xem ở bước 9 | *Trợ lý đọc đúng số của sổ kho, không tự tính.* |
| Thủ kho Lab (đổi về **KHO_TK**) | Trợ lý, trò chuyện mới | *Lập phiếu xuất khác ở Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] tặng khách* | Thẻ *Đề xuất lập Phiếu xuất*: kho, công ty kèm nguồn, dòng hàng; ghi *Phiếu chưa được lập* | *Trợ lý chỉ soạn; chưa bấm nút thì chưa có gì xảy ra.* |
| Thủ kho Lab | Thẻ | **Lập phiếu nháp** | *Đã lập phiếu kho PX... ở trạng thái Nháp, tồn chưa đổi*, nút **Mở phiếu** | |
| Thủ kho Lab | Thẻ | **Mở phiếu** | Phiếu xuất Nháp đủ đầu phiếu và dòng hàng. **Dừng ở đây**, không xác nhận | *Từ đây làm như phiếu tự lập: xem lại, sửa, rồi mới xác nhận.* Hỏi **Q15** |

Hai kho đã gắn công ty thì Trợ lý tự lấy công ty quản kho, không hỏi. Trợ lý hỏi lại điều khác thì trả lời đúng điều được hỏi. Trợ lý báo lỗi hai lần liền thì bỏ bước
này, mở bài hướng dẫn *Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI* cho xem ảnh.

## 5. Câu hỏi cho người dùng tại buổi demo

| Số | Câu hỏi | Hỏi ở bước |
|---|---|---|
| Q1 | Màn **Kho tổng** và màn **Tồn kho** có năm ô số giống nhau, bộ lọc gần giống nhau. Có nên gom làm một màn không? Nếu gom thì mặc định mở cách xem nào? | 9 |
| Q2 | Khi nhận hàng có phần móp, anh chị muốn để vào **ngăn Lỗi của chính kho đó** (như demo) hay chuyển ngay về một kho lỗi chung? | 3 |
| Q3 | Nhận hàng theo ĐMH: ô *Kho nhận* nên **để trống bắt chọn** hay **điền sẵn kho của đơn**? Đơn ghi kho không còn dùng thì làm sao? | 2 |
| Q4 | Hàng mất dọc đường (hao hụt): ai được quyết *Hao hụt* thay vì *Vẫn còn đang đi*? Có cần người thứ hai duyệt không? | 6 |
| Q5 | Xuất cho sản xuất: chứng từ gốc anh chị hay ghi là gì (số lệnh sản xuất, số đơn hàng, số phiếu đề nghị)? Một phiếu xuất có thể cho nhiều lệnh không? | 7 |
| Q6 | Kiểm kê: đếm theo từng ngăn (Dùng được, Lỗi riêng) như demo, hay đếm cả kho một lần? Bao lâu kiểm một lần? Ai xác nhận? | 8 |
| Q7 | Kiểm kê có cần **đếm mù** (ẩn số sổ khi đếm) không, hay để người đếm thấy số sổ? | 8 |
| Q8 | Báo cáo nào anh chị cần xuất Excel hằng tháng? Tệp có cần đúng mẫu Misa không? | 10 |
| Q9 | Phiếu lập nhầm: anh chị muốn **hủy rồi lập lại** (như demo) hay muốn sửa thẳng phiếu đã xác nhận? Ai được hủy? | 11 |
| Q10 | Cột nào trên các bảng là thừa, cột nào còn thiếu? | Cuối buổi |
| Q11 | (Kế toán) Nhận 10 thùng × 200 nhưng đếm ra 1.995 chai: máy lấy **tiền 10 thùng chia cho 1.995 chai**, đơn giá một chai 2.005,0125 thay vì 2.000 như đơn mua. Anh chị muốn giữ cách này, hay giữ đơn giá 2.000 và ghi 5 chai thiếu thành khoản đòi nhà cung cấp? Phần lẻ đơn giá làm tròn mấy số? | 10 (bản đủ) |
| Q12 | Hàng nào cần ghi **số seri** (thành phẩm, máy móc, hàng bảo hành)? Seri có sẵn trên bao bì để quét, hay kho tự đánh số? Lúc xuất có bắt buộc chọn seri không? | 7b |
| Q13 | Mỗi thùng của cùng một mã có hay đổi số chai không (lúc 200, lúc 100)? Có cần màn khai sẵn quy cách cho từng mã không, hay để kho gõ lúc nhận như demo? | 3c |
| Q14 | Mã mua lúc theo Cái, lúc theo Bộ: ai là người chốt Kho đếm theo gì? Anh chị muốn điền trên màn hay điền bằng Excel? | 12 |
| Q15 | Việc nào anh chị muốn nhờ Trợ lý nhất: tra tồn, tra seri hay soạn phiếu? Ai được dùng Trợ lý để soạn phiếu? | 13 |

## 6. Dữ liệu demo

Mọi dữ liệu giả trên deverp ghi chú **[DEMO]** hoặc số bắt đầu bằng **DEMO**. Chạy thử 21/12/2026 (bản 0.1) và 23/12/2026 (bản
0.3), tài khoản NSU209. NAP0029 và CAN0029 được Điều phối gán đơn vị tồn *Cái* trên dev ngày 23/12 (trước đó trống).

**Để dành cho buổi demo, không đụng:** DEMO-DMH-TM02, DEMO-DMH-NM01, DEMO-DMH-QC01, dải seri DEMO-IC001 đến DEMO-IC010, số lô
DEMO-L11, DEMO-L12.

| Dữ liệu | Số | Dùng cho | Trạng thái sau chạy thử |
|---|---|---|---|
| ĐMH | DEMO-DMH-TM01 (SEVENCONTINENT, THC0004 5.000, THI0002 3.000) | Chạy thử bước 1 đến 3 | Đã nhận THC0004 4.000 (thiếu 1.000), THI0002 3.000 (200 lỗi) |
| ĐMH | DEMO-DMH-TM02 (NAP0029 10.000 Cái, THI0002 2.000 Cái) | **Buổi demo**, bước 1 đến 3 | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-NM01 (THÀNH PHÁT, NAP0029 20.000, CAN0029 800) | **Buổi demo**, bước 3b, 3d (NAP0029) | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-NM02 | Dự phòng | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-QC01 (id 2410, giống QC00) | **Buổi demo**, bước 3c | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-QC00 (id 2409, THÀNH PHÁT, kho Dego Cần Thơ; CPT0234 20 Thùng, CHT0117 2.000 Cái) | Chạy thử bước 3c (Điều phối chạy) | PN00063 (CPT0234 10 Thùng × 200, vào kho 1.995, thiếu 5), PN00064 (CHT0117 10 Thùng × 100 = 1.000). Còn 10 Thùng và 1.000 Cái để thử tiếp |
| ĐMH | DEMO-DMH-NM03 (id 2411, NAP0029 20.000 Cái, kho Dego Cần Thơ) | Chạy thử bước 3b, 3d | PN00065 (12.000, lô DEMO-T21 7.000, DEMO-T22 4.000, không lô 1.000) đã hủy khi sửa số, thay bằng PN00067 (DEMO-T22 3.500). Đã nhận 11.500, còn 8.500 |
| Phiếu xuất | PX00068 (NAP0029, Dego Cần Thơ, lô DEMO-T21 7.000 + DEMO-T22 1.000, chứng từ gốc DEMO-LSX-T03) | Chạy thử bước 3d | Đã xác nhận. NAP0029 ở Dego Cần Thơ còn DEMO-T22 2.500, không lô 1.000 |
| Phiếu nhập | PN00069 (HH00005 10 Cái, Kho Lab Dego, *Nhập thành phẩm*, seri DEMO-IT001 đến DEMO-IT010, chứng từ gốc DEMO-LSX-T05) | Chạy thử bước 7b | Đã xác nhận |
| Phiếu xuất | PX00070 (HH00005 3 Cái, Kho Lab Dego, *Xuất bán nội bộ*, seri DEMO-IT001 đến DEMO-IT003, chứng từ gốc DEMO-BNB-T01, không chọn Công ty mua) | Chạy thử bước 7b | Đã xác nhận. Kho Lab còn 7 chai HH00005 (DEMO-IT004 đến DEMO-IT010) |
| ĐMH | DEMO-QD-CAI (id 2407), DEMO-QD-BAO (id 2408) | Rà quy đổi đơn vị lượt 2, không thuộc kịch bản | Biên bản `plans/261223-quy-doi-don-vi-tinh/ra-dot-2.md`. Không dùng cho demo |
| Phiếu nhập | PN00039 (PO00850, NAP0070, lô DEMO-L01, DEMO-L02) | Chụp ảnh nhận nhiều lô, không thuộc kịch bản | Không dùng lại hai số lô này |
| Phiếu nhập | PN00027 (THC0004 4.000), PN00028 (THI0002 200 vào ngăn Lỗi), PN00029 (THI0002 2.800) | Bước 2 đến 4 | Đã xác nhận, Dego Cần Thơ |
| Phiếu chuyển | PC00030 (THC0004 1.000, Dego Cần Thơ sang Kho Lab Dego) | Bước 5 | Đã nhận đủ |
| Phiếu nhận | PC00031 (950 vào Kho Lab Dego), PC00032 (30 vào ngăn Lỗi), PX00033 (hao hụt 20) | Bước 6 | Đã xác nhận |
| Phiếu xuất | PX00034 (THC0004 300, Kho Lab Dego, chứng từ gốc DEMO-LSX-01) | Bước 7 | Đã xác nhận (sau khi dev lên bản sửa C1); Kho Lab còn 650 |
| Phiếu điều chỉnh | PD00035 (kiểm kê Kho Lab, THC0004 sổ 650, đếm 648, chênh -2) | Bước 8 | **Nháp**, chờ tài khoản thứ hai xác nhận |
| Phiếu xuất | PX00036 (sao chép PX00034, THC0004 30, chứng từ gốc DEMO-LSX-02, ghi chú *lập nhầm số để thử hủy*) | Bước 11 | **Đã xác nhận, chờ tài khoản thứ hai hủy**; Kho Lab còn 620 |

Tồn THC0004 sau chạy thử: Dego Cần Thơ 3.000; Kho Lab Dego 620 dùng được, 30 lỗi; kho tổng 3.650. Khi PD00035 được xác nhận
và PX00036 được hủy thì Kho Lab còn 648.

Lưu ý: PX00036 xác nhận sau lần lưu PD00035 nên mở PD00035 sẽ có cảnh báo *tồn sổ đã đổi*. Hủy PX00036 trước, rồi **Lưu nháp**
PD00035 một lần nữa để lấy lại tồn sổ (650) trước khi xác nhận.

## 7. Kết quả chạy thử

Chạy trên deverp ngày 21/12/2026, tài khoản NSU209. Bước 1 đến 9 ở bản máy chủ 9fbeec52c, bề rộng 1024 x 768; bước 7 (lần
hai), 10, 11 ở bản 90d6f3c92, bề rộng 1440 x 900.

Chưa chạy được bằng một tài khoản: **xác nhận PD00035** (bước 8) và **hủy PX00036** (bước 11), vì cả hai phải do người khác
người lập. Không dùng nút *Đổi tài khoản nhanh*. **Xuất Excel** (bước 10) chưa bấm trong lượt này để khỏi tải tệp; phần tệp
Excel đã soát ở biên bản báo cáo kho.

### 7.1. Chặn demo

| Số | Bước | Thấy gì | Xử lý |
|---|---|---|---|
| C1 | 7 | Phiếu xuất loại *Xuất sản xuất theo đơn* đã gõ ô Chứng từ gốc vẫn bị chặn *bắt buộc có chứng từ gốc*. Máy chủ đòi cả loại chứng từ, màn chỉ có ô chữ nên không bao giờ xác nhận được | **Đã sửa** (22328c2dc, luật 11 nhận chữ gõ). Dev 90d6f3c92 đã có, chạy lại PX00034 xác nhận được |
| C2 | 8, 11 | Xác nhận phiếu điều chỉnh và hủy phiếu phải là người khác người lập; nút Hủy phiếu **ẩn hẳn** với người lập, không có câu giải thích | Buổi demo đăng nhập sẵn hai tài khoản (mục 2). Câu giải thích: N18 |

### 7.2. Nên sửa

| Số | Bước | Thấy gì | Đề xuất | Khu |
|---|---|---|---|---|
| N1 | 2, 3 | ĐMH demo ghi kho nhận *Kho nhà máy Dego Organic* (không phải kho vật lý), ô *Kho nhận* tự chọn **ADU** (kho đầu danh sách). Người nhận không để ý là ghi nhầm kho | Không khớp kho của đơn thì để trống, bắt chọn | Nhận hàng (Agent 5) |
| N2 | 3 | Ghi lần nhận thứ hai của cùng một mã cũng không nhớ kho vừa chọn, lại về ADU | Lấy kho vật lý của lần nhận trước (lần trước vào ngăn Lỗi thì lấy kho cha) | Nhận hàng (Agent 5) |
| N3 | 2 | Ô *Vào ngăn* ghi **Kho Dego Cần Thơ** khi tình trạng Dùng được (tên ngăn trùng tên kho), nhưng ghi **Lỗi** khi tình trạng Lỗi. Người xem không biết ngăn Dùng được ở đâu | Ghi *Dùng được* | Danh mục kho (tên ngăn) |
| N4 | 3 | Dòng đã nhận đủ (3.000/3.000) vẫn mang nhãn *Đã đặt hàng*; lần nhận ngoài kế hoạch có *SL giao 0 Cái* | Nhãn *Đã nhận đủ*; ô SL giao để trống khi ngoài kế hoạch | Nhận hàng (Agent 5) |
| N5 | 7 | Ô Chứng từ gốc không có dấu * dù loại nhập xuất bắt buộc; hộp *Chưa xác nhận được phiếu* vẫn có nút *Đồng ý xác nhận* khi đang có lỗi chặn; ô *Khoản mục chi phí* hiện ở loại xuất sản xuất | Dấu * theo loại; ẩn nút khi có lỗi chặn; ẩn ô không dùng. **23/12 trên dev:** ô Chứng từ gốc đã có dấu * theo loại; hai phần sau chưa soát lại | Chi tiết phiếu (Agent 2) |
| N6 | 8 | Phiếu điều chỉnh ở bề rộng 1024: thanh nút đầu phiếu (In, Xóa, Sao chép, Lấy tồn sổ, Kiểm tồn, Lưu nháp, Xác nhận) tràn ngang, nút Xác nhận bị đẩy ra ngoài | Xuống dòng hoặc gom nút phụ vào menu *Thêm* | Chi tiết phiếu (Agent 2) |
| N7 | 8 | Phiếu kiểm kê có cột *Số yêu cầu* không dùng | Ẩn khi phiếu có dòng đếm | Chi tiết phiếu (Agent 2) |
| N8 | 5, 7 | Phiếu chuyển, phiếu xuất phải gõ cả *Số yêu cầu* và *Số thực* | Số thực lấy theo số yêu cầu khi còn trống. **23/12 trên dev:** ô Số yêu cầu ghi *Bằng số thực*, chỉ gõ Số thực là đủ | Chi tiết phiếu (Agent 2) |
| N9 | 6 | Phiếu gửi đã nhận xong nhưng có hao hụt 20 vẫn mang nhãn **Đã nhận đủ** | *Đã nhận xong (hao hụt 20)* | Chi tiết phiếu (Agent 2) |
| N10 | 7 | Dev khởi động lại, ô chọn mã hàng báo *Không tải được danh mục hàng*. Gõ lại đúng chữ cũ thì không gọi lại máy chủ; phải xóa bớt một ký tự | Gõ lại hoặc mở lại ô thì thử lại | Ô chọn mã dùng chung |
| N11 | 5 | Ô chọn kho ghi *tên cũ: CÔNG TY TNHH DEGO HOLDING* dưới *Dego Cần Thơ* | Bỏ dòng tên cũ khi tên cũ là tên công ty. **Đã sửa 21/12**: tên cũ là tên công ty không hiện, gõ vẫn tìm ra | Danh mục kho |
| N12 | 9 | Chi tiết mã THC0004, bảng *Đơn mua hàng có mã này*: DEMO-DMH-TM01 ghi Đơn giá **1**, Thành tiền **2.880**, trong khi phiếu nhập ghi đơn giá 18.828. Cột *Phiếu nhập kho* liệt kê cả PN00028, PN00029 của mã khác cùng đơn | Soát lại cách đọc giá dòng ĐMH; chỉ liệt kê phiếu nhập của mã này. **Đã sửa 21/12**: giá ngoại tệ quy ra đồng theo tỷ giá, chỉ phiếu có dòng của mã | Chi tiết mã |
| N13 | 9 | Kho tổng và Tồn kho trùng năm ô số và gần hết bộ lọc | Hỏi người dùng (Q1) | |
| N14 | 1 | Người phụ trách ghi *Nhân viên thu mua chung (CR-414)*: mã CR lọt ra giao diện | Bỏ phần trong ngoặc ở dữ liệu tên | Dữ liệu |
| N15 | 10 | KB03 lọc THC0004: Dego Cần Thơ *Chuyển đi 1.000*, Kho Lab *Chuyển đến 950* + ngăn Lỗi *30*; **20 thùng hao hụt không hiện ở đâu** (dòng Đang vận chuyển bị ẩn), cột *Trong đó hao hụt* bằng 0 ở mọi dòng. Kế toán sẽ hỏi 20 thùng đi đâu | Hiện hao hụt ở dòng kho gửi hoặc thêm một dòng *Đang vận chuyển* khi có hao hụt | Báo cáo (Agent 3) |
| N16 | 10 | Trang tổng quan Báo cáo kho ở bề rộng 1024: hai biểu đồ cột ngang (*Tồn theo kho vật lý*, *Hàng lỗi và chờ hủy*) chỉ còn tên kho, **không có cột nào** (khung biểu đồ 174 điểm ảnh, trục tên chiếm hết). Ở 1440 hiện đủ | Thu nhỏ trục tên hoặc xếp biểu đồ thành hàng dọc ở màn hẹp | Báo cáo (Agent 3) |
| N17 | 11 | Sao chép phiếu xuất 300 rồi sửa số thực thành 30, bấm Xác nhận: hộp xác nhận điền sẵn ô **Thực xuất 300** (số của phiếu cũ), báo đỏ *Không lớn hơn số trên phiếu (30)* | Ô Thực xuất lấy số thực của phiếu đang mở | Chi tiết phiếu (Agent 2) |
| N18 | 11 | Người lập không thấy nút Hủy phiếu, không biết vì sao | Hiện nút mờ kèm câu *Người lập không tự hủy được; nhờ người khác hủy*. **Đã sửa, thấy trên dev 23/12**: câu *Người lập không tự hủy phiếu này; nhờ người khác có quyền hủy* | Chi tiết phiếu (Agent 2) |
| N19 | 8 | Phiếu kiểm kê lưu xong, có phiếu khác làm đổi sổ: cột *Tồn sổ* vẫn ghi số cũ (950) và *Số chênh* -2 cho tới khi bấm Kiểm tồn mới thấy cảnh báo; nếu người thứ hai xác nhận luôn thì máy tính chênh theo sổ mới (+298) | Mở phiếu thì đọc lại tồn sổ, hoặc đưa cảnh báo lên đầu phiếu ngay khi mở. **Đã sửa 21/12** phần máy chủ: cảnh báo luật 31 lúc xác nhận nêu tồn sổ lúc lưu, tồn sổ nay, chênh sẽ ghi và chênh lúc lưu | Chi tiết phiếu (Agent 2) |

### 7.3. Chạy đúng, nên khoe

- Hộp *Nhận hàng đi đường*: khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* nói rõ từng phiếu sẽ sinh; nhận 950, lỗi 30, hao
  hụt 20 ra đúng PC00031, PC00032, PX00033.
- Kho tổng THC0004 = 3.980 = 3.000 (Cần Thơ) + 950 + 30 (Lab); hao hụt 20 đã trừ, 1.000 chuyển không đổi tổng.
- Chi tiết mã: sổ từng phiếu với *Tồn sau* và *Giá trị tồn sau* của Kho tổng, phần chuyển ghi *nội bộ*.
- Kiểm kê: *Lấy tồn sổ của kho* thêm đủ dòng, *Số chênh* tính ngay, ô trống là *Chưa đếm*. Có phiếu khác làm đổi sổ thì *Kiểm
  tồn* cảnh báo *tồn sổ đã đổi; lưu lại phiếu để lấy lại tồn sổ* (luật 5), lưu lại là đúng số.
- Hộp xác nhận phiếu xuất: *Tồn trước*, *Tồn sau* từng dòng trước khi vào sổ.

### 7.4. Chạy thử bản 0.3 (23/12/2026)

Chạy trên deverp bản máy chủ a969ca403 (2.35.0), bề rộng 1440 x 900, tài khoản NSU209. Chỉ dùng đơn thử QC00, NM03 và dải seri
DEMO-IT; không đụng TM02, NM01, QC01. Không dùng nút *Đổi tài khoản nhanh*.

**Không có lỗi chặn demo.**

| Bước | Kết quả |
|---|---|
| 3c | Điều phối chạy trên QC00, Agent 4 soát lại: PN00063 đúng như bảng bước 3c (*Thiếu 5 Cái so với 10 Thùng × 200*, Số thùng 10, Quy cách thùng 200, Đơn giá 2.005,0125 *lúc nhập 2.000*). Bản in PN00063 có câu thiếu ở cột Ghi chú. Mở lại hộp Ghi lần nhận dòng CPT0234 (không xác nhận): máy tự điền 10 Thùng, quy cách 1 Thùng = 200 Cái, Số vào kho 2.000 |
| 3b | NM03: PN00065 nhận 12.000, hai lô DEMO-T21, DEMO-T22, không lô 1.000; thẻ lần nhận ghi đủ NSX, HSD từng lô. Sửa số nhận DEMO-T22 còn 3.500: PN00065 hủy, PN00067 ghi lại đúng ba dòng, đơn *Đã nhận 11.500, Còn lại 8.500* |
| 3d | PX00068: ô Lô xếp DEMO-T21 (còn 160 ngày) trước DEMO-T22 (còn 261 ngày), *Không lô* cuối. Hộp xác nhận ghi tồn trước, tồn sau theo từng lô. Xác nhận được |
| 7b | PN00069 nhập 10 chai HH00005 kèm dải DEMO-IT001 đến DEMO-IT010 (*Sinh dải* ra đủ 10). PX00070 xuất 3 chai, hộp seri có phần *Chọn seri đang trong kho*. Màn Số seri tìm DEMO-IT003: *Đã ra khỏi kho*, lịch sử hai dòng PN00069, PX00070 |

Nên sửa thêm (không chặn demo):

| Số | Bước | Thấy gì | Đề xuất | Khu |
|---|---|---|---|---|
| N20 | 3b | Ô ngày (Ngày sản xuất, Hạn dùng) chỉ có nút lùi, tiến từng tháng; hạn dùng 2 năm phải bấm 24 lần, không gõ được ngày | Cho gõ ngày, hoặc bấm tiêu đề tháng để chọn năm | Ô ngày dùng chung |
| N21 | 3c | Lúc chạy thử, hộp Ghi lần nhận NM03 không có nút *Nhập theo quy cách* cho NAP0029. **Không lặp lại:** Điều phối kiểm lại ngày 23/12, `unit_plan` trả đơn vị tồn *Cái* và nút hiện đủ; có lẽ trang mở trước lúc gán đơn vị. Kho đọc đơn vị tồn từ cột chữ `unit` của sản phẩm (`resolve_stock_unit`), không đọc `stock_unit_id`; CAN0029 đã được điền thêm chữ *Cái* | Không cần sửa. Khi gán đơn vị tồn cho mã mới, điền cả cột chữ `unit` | Đã đóng |
| N22 | 3d | Hai dòng cùng mã trên một phiếu xuất: ô Lô dòng 2 vẫn ghi DEMO-T21 *Còn 7.000* dù dòng 1 đã lấy hết 7.000 | Trừ số các dòng trên cùng phiếu khi hiện *Còn* | Chi tiết phiếu (Agent 2) |
| N23 | 7b | Chọn 3 seri xong, ô *Số thực* vẫn trống, phải gõ 3 | Số thực trống thì điền bằng số seri đã chọn | Chi tiết phiếu (Agent 2) |
| N24 | 3c | Bản in phiếu nhập theo quy cách **đủ số** (PN00064, 10 Thùng × 100) không ghi số thùng và quy cách ở đâu; chỉ phiếu thiếu, thừa mới có câu ở cột Ghi chú | Ghi *10 Thùng × 100* ở cột Ghi chú cả khi đủ số | In phiếu (Agent 3) |
| N25 | 7b | Xuất bán nội bộ không chọn *Công ty mua* thì hộp lịch sử seri cột *Đối tác* trống | Nhắc chọn Công ty mua, hoặc để trống mà ghi *Nội bộ* | Chi tiết phiếu (Agent 2) |

Các điểm cũ thấy đã sửa khi chạy lượt này: N8 (Số yêu cầu ghi *Bằng số thực*), N18 (câu giải thích người lập không tự hủy), một
phần N5 (dấu * ở Chứng từ gốc). Điểm C2 (bước 8, 11 cần tài khoản thứ hai) vẫn như cũ: PD00035 và PX00036 chờ chủ dự án dùng tài
khoản thứ hai lúc demo.

### 7.5. Lỗi cũ đã sửa, tính tới 25/12/2026

Kịch bản 0.5 không còn dặn tránh các lỗi này. Bước nào còn gặp thì ghi lại, vì là lỗi quay lại.

| Lỗi | Tình trạng |
|---|---|
| N20 (ô ngày chọn được tháng, năm), N22 (*Còn* của lô trừ dòng cùng phiếu), N23 (Số thực tự điền theo seri), N24 (bản in ghi quy cách) | Đã sửa, **đã kiểm đạt trên dev** ([lượt 2](261224-ket-qua-kiem-luot-2.md)) |
| N18 (câu người lập không tự hủy) | Đã sửa, đã thấy trên dev 23/12 |
| N2 (nhớ kho vừa chọn), N5 (hộp bị chặn không còn nút *Đồng ý xác nhận*), N6, N7, N8, N9, N17 (chi tiết phiếu), N15 (hao hụt ở KB03), N16 (biểu đồ ở 1024) | Đã sửa trong mã; kiểm lại ở [bộ phiếu kiểm toàn phân hệ](261225-phieu-kiem-kho-00-tong.md) trước buổi demo |

Trước buổi demo phải đi thử bước 12 và 13 một lần, và thử đổi đủ một vòng ba tài khoản demo.

## 8. Thứ tự bấm trong buổi demo

In trang này, cầm theo. Chiếu ở 1440 trở lên. Bắt đầu bằng **KHO_TK**; chỗ đổi tài khoản in đậm ở đầu ô cuối. Bản gọn bỏ các dòng 3b, 3c, 3d,
7b, 12. Bản đủ làm 13 trước, 12 sau cùng.

| # | Bước | Đơn, phiếu dùng | Gõ, chọn |
|---|---|---|---|
| 1 | Thu mua xem đơn chờ | Kho › Nhận hàng theo ĐMH | Tìm *DEMO*, mở **DEMO-DMH-TM02** |
| 2 | Nhận thiếu | TM02, **NAP0029** (đặt 10.000) | Kho nhận **Dego Cần Thơ** (chọn tay); Số lượng **4.000**; **Thiếu**; Xác nhận |
| 3 | Nhận có lỗi | TM02, **THI0002** (đặt 2.000) | Lần 1: Kho **Dego Cần Thơ**, Tình trạng **Lỗi**, **200**, nút **Lỗi**. Lần 2: **Dùng được**, **1.800**, **Đạt** |
| 3b | Hai lô, sửa một lô | **DEMO-DMH-NM01**, NAP0029 | Kho **Dego Cần Thơ** (chọn tay); **12.000**; Thêm lô: **DEMO-L11** NSX 01/12/2026, HSD 01/06/2027, **7.000**; **DEMO-L12** NSX 10/12/2026, HSD 10/09/2027, **4.000**; Đạt. Sửa số nhận: DEMO-L12 **3.500**, lý do *Đếm lại thiếu 500* |
| 3c | Đếm theo thùng | **DEMO-DMH-QC01** | CPT0234: Quy cách **200** (*Dùng 1 Thùng = 200 Cái*), Số kiện **10**, sửa Số vào kho **1.995**, **Thiếu**. Mở phiếu PN, In phiếu (chỉ xem). CHT0117: Nhập theo quy cách, Quy cách **100**, Số kiện **10**, Đạt |
| 3d | Xuất nắp theo lô | Phiếu xuất mới, Dego Cần Thơ | *Xuất sản xuất theo đơn*; Chứng từ gốc **DEMO-LSX-01**; NAP0029 lô **DEMO-L11** **7.000**; dòng 2 NAP0029 lô **DEMO-L12** **1.000** |
| 4 | Phiếu nhập tự có | Kho › Phiếu kho | Mở một phiếu PN vừa sinh, ghi lại số để mở ở bước 10 |
| 5 | Chuyển kho, gửi | Phiếu chuyển mới | Dego Cần Thơ → **Kho Lab Dego**; **NAP0029** **1.000**, để trống Lô; Lưu và kiểm tồn; Xác nhận xuất |
| 6 | Nhận đi đường | Phiếu chuyển vừa gửi | Nhận dùng được **950**, Nhận lỗi **30**; **Hao hụt**; Xác nhận nhận hàng |
| 7 | Xuất sản xuất | Phiếu xuất mới, Kho Lab Dego | *Xuất sản xuất theo đơn*; Chứng từ gốc **DEMO-LSX-02**; NAP0029 **300** |
| 7b | Thành phẩm có seri | Phiếu nhập mới, Kho Lab Dego | *Nhập thành phẩm*; Chứng từ gốc **DEMO-LSX-05**; HH00005 **10**; Seri dải **DEMO-IC001** đến **DEMO-IC010**. Phiếu xuất *Xuất bán nội bộ*, chọn Công ty mua; HH00005 seri **IC001, IC002, IC003**, Số thực **3**. Kho › Tồn kho, quét **DEMO-IT004**, bấm dòng ở khối Số seri; Quay lại, xóa ô, quét **DEMO-IT001**, bấm dòng |
| 8 | Kiểm kê | Phiếu điều chỉnh mới, Kho Lab Dego | *Điều chỉnh theo kiểm kê*; Lấy tồn sổ; Ẩn tồn sổ; NAP0029 gõ **648** (sổ 650), dòng khác gõ bằng sổ; Lưu nháp. **Đổi KHO_QL**, bấm Xác nhận |
| 9 | Quản lý kho xem tồn | Kho tổng, Tồn kho | (KHO_QL) Tìm **NAP0029**, mở dòng, bấm mã; Tồn kho *Chỉ Lỗi* |
| 10 | Giá, báo cáo | Phiếu PN ở bước 4 (bản đủ: 3c); Kho › Báo cáo kho | **Đổi KHO_KT.** Mở phiếu PN xem đơn giá. KB03 kỳ 01/12 đến hôm nay, lọc **NAP0029**; KB16; Xuất Excel |
| 11 | Hủy phiếu nhầm | Phiếu xuất bước 7 | **Đổi KHO_TK.** Sao chép; Số thực **30**; Chứng từ gốc **DEMO-LSX-03**; Xác nhận. **Đổi KHO_QL**, bấm Hủy phiếu, lý do *Gõ nhầm số* |
| 12 | Điền đơn vị | Kho › Mã chưa có đơn vị | **Đổi tài khoản người dẫn.** Kiểu dòng **Nhiều đơn vị**, bấm một dòng, Đóng. Kiểu dòng Tất cả, tìm **DEMO-B5-01** (không có gợi ý), tự chọn **Cái**, Ghi đơn vị, Ghi |
| 13 | Trợ lý Kho | Bong bóng trợ lý, trò chuyện mới | (KHO_QL) *seri DEMO-IT004 đang ở đâu?*; *NAP0029 còn bao nhiêu, ở kho nào?*. **Đổi KHO_TK**, trò chuyện mới: *Lập phiếu xuất khác ở Kho Lab Dego: HH00005 1 cái, ghi chú [DEMO] tặng khách*, Lập phiếu nháp, Mở phiếu. Không tải lại trang, không xác nhận |

Câu hỏi hỏi người dùng theo bước: Q3 ở 2, Q2 ở 3, Q13 ở 3c, Q4 ở 6, Q5 ở 7, Q12 ở 7b, Q6 và Q7 ở 8, Q1 ở 9, Q8 ở 10 (bản đủ thêm Q11), Q9 ở
11, Q14 ở 12, Q15 ở 13, Q10 cuối buổi.
