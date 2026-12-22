# Kịch bản demo Kho cho người dùng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (Agent 4 viết và chạy thử, A1 giao) | Nháp, đã chạy thử trên deverp | bao-CR-810 |
| 0.2 | 21/12/2026 | NSU209 (Agent 4, A1 giao) | Thêm bước 3b *Nhận hàng nhiều lô*, chưa chạy thử | bao-CR-810 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Chuẩn bị](#2-chuẩn-bị)
3. [Câu chuyện](#3-câu-chuyện)
4. [Kịch bản từng bước](#4-kịch-bản-từng-bước)
5. [Câu hỏi cho người dùng tại buổi demo](#5-câu-hỏi-cho-người-dùng-tại-buổi-demo)
6. [Dữ liệu demo](#6-dữ-liệu-demo)
7. [Kết quả chạy thử](#7-kết-quả-chạy-thử)

## 1. Mục đích

Buổi demo 30 đến 40 phút cho thủ kho, thu mua, kế toán xem phần Kho trên dev, theo **một câu chuyện liền mạch**: hàng từ đơn
mua về kho, chuyển kho, xuất cho sản xuất, kiểm kê, xem tồn, xem báo cáo, hủy một phiếu sai. Mục tiêu của buổi là người dùng
thấy chức năng và chốt chức năng trước, chưa cần dữ liệu thật (chủ dự án chốt 21/12: demo trước, dữ liệu sau).

Người dẫn demo đọc cột *Câu nói gợi ý* để giữ mạch chuyện; không cần đọc nguyên văn.

## 2. Chuẩn bị

| Việc | Ai | Ghi chú |
|---|---|---|
| Mở deverp, đăng nhập sẵn **hai tài khoản** ở hai cửa sổ: một tài khoản thủ kho (lập phiếu), một tài khoản kế toán hoặc quản lý kho (xác nhận phiếu điều chỉnh) | Người dẫn | Phiếu điều chỉnh, phiếu xuất hủy phải do **người khác người lập** xác nhận (luật 21). Một tài khoản thì bước 8 dừng ở nháp |
| Bề rộng màn chiếu 1440 trở lên | Người dẫn | Ở 1024, thanh nút đầu phiếu điều chỉnh tràn, nút *Xác nhận* bị đẩy ra ngoài (xem mục 7, N6) |
| Dùng ĐMH **DEMO-DMH-TM02** cho buổi demo (chưa nhận lần nào) | Người dẫn | DEMO-DMH-TM01 đã dùng để chạy thử. Bước 3b dùng **DEMO-DMH-NM01**. Còn dư NM02 nếu cần làm lại |
| Bước 3b gõ số lô **mới** (DEMO-L11, DEMO-L12), ngày sản xuất **trước** hạn dùng | Thủ kho | Gõ trùng lô đã có (vd DEMO-L01, DEMO-L02 của PN00039) mà khác ngày thì máy giữ ngày cũ, không báo. Biên bản `261221-ra-ma-lo-cum-a-b.md` mục 7, G1 |
| Khi ghi lần nhận, **chọn tay** Kho nhận *Dego Cần Thơ* | Thủ kho | ĐMH demo ghi *Kho nhà máy Dego Organic*. Từ 22/12 đây là một kho vật lý riêng trên dev (mã DEGOORGANIC) nên máy điền sẵn kho này; câu chuyện demo nhận về Dego Cần Thơ nên phải đổi tay. Trước đó chưa có kho này, xem mục 7, N1 |

## 3. Câu chuyện

Công ty đặt thùng carton của nhà cung cấp (ĐMH DEMO-DMH-TM02, hai mã thùng). Hàng về **Dego Cần Thơ**: một mã giao thiếu, một
mã có một phần bị móp, thủ kho để vào ngăn **Lỗi**. Một phần thùng được **chuyển sang Kho Lab Dego** để đóng gói thử; xe đi
đường bị mất vài thùng, vài thùng móp. Kho Lab **xuất thùng cho sản xuất** theo lệnh. Cuối ngày Kho Lab **kiểm kê**, thấy
thiếu 2 thùng, kế toán xác nhận điều chỉnh. Quản lý xem **tồn kho tổng**, **chi tiết một mã**, **báo cáo xuất nhập tồn**, xuất
Excel. Cuối cùng một phiếu xuất lập nhầm số được **hủy** và lập lại.

Vai: **Thu mua** (Ms Ngân hoặc Ms Mi), **Thủ kho Cần Thơ**, **Thủ kho Lab**, **Kế toán kho**, **Quản lý**. Một người dẫn có thể
đóng nhiều vai; đổi vai thì nói rõ *giờ em là thủ kho Lab*.

## 4. Kịch bản từng bước

Thời lượng ghi bên cạnh tên bước; cộng lại khoảng 39 phút, chừa 5 phút hỏi đáp giữa chừng.

### Bước 1. Thu mua: đơn mua đã duyệt chờ hàng về (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thu mua | Kho › Nhận hàng theo ĐMH | Gõ *DEMO* vào ô tìm | Danh sách ĐMH đã duyệt, cột Tiến độ nhận *Chờ nhận* | *Đơn mua duyệt xong là nằm ở đây cho kho nhận, không phải gửi giấy xuống kho.* |
| Thu mua | (cùng màn) | Mở ô lọc *Tiến độ nhận*, *Kho nhận* | Lọc theo kho, theo tiến độ | *Thủ kho chỉ thấy đơn về kho mình được giao.* |
| Thu mua | (cùng màn) | Bấm số **DEMO-DMH-TM02** | Màn nhận hàng: đầu đơn (nhà cung cấp, công ty, người phụ trách), mỗi mã một khối *Đặt / Đã nhận / Còn lại* | *Mỗi dòng hàng có số đặt, đã nhận, còn lại; nhận nhiều lần cũng được.* |

### Bước 2. Thủ kho Cần Thơ: nhận thiếu (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng DEMO-DMH-TM02 | Khối mã thứ nhất, bấm **Ghi lần nhận** | Hộp *Ghi lần nhận*: Lần giao, Kho nhận, Tình trạng hàng, Vào ngăn, Số lượng (điền sẵn số còn lại), Ngày nhận, Kết quả kiểm | *Máy điền sẵn số còn lại; mình sửa thành số thực nhận.* |
| Thủ kho CT | Hộp Ghi lần nhận | Chọn Kho nhận **Dego Cần Thơ**; sửa Số lượng thấp hơn số đặt (vd đặt 5.000 nhận 4.000); bấm nút **Thiếu**; **Xác nhận** | Khối mã: *Đã nhận 4.000, Còn lại 1.000*; bảng lần giao có dòng *Ngoài kế hoạch*, cột *Đối chiếu: Sổ kho 4.000*, *Kết quả kiểm: Thiếu* | *Nhận thiếu thì đơn vẫn mở phần còn lại; lần sau xe giao bù thì ghi tiếp.* |

### Bước 3. Thủ kho Cần Thơ: nhận có hàng lỗi vào ngăn Lỗi (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng DEMO-DMH-TM02 | Khối mã thứ hai, **Ghi lần nhận**; Kho nhận **Dego Cần Thơ**; Tình trạng hàng **Lỗi**; Số lượng 200; nút **Lỗi**; Xác nhận | Ô *Vào ngăn* đổi thành nhãn đỏ **Lỗi**; thông báo *Đã ghi lần nhận, phiếu PN...* | *Hàng móp không trộn với hàng tốt: vào ngăn Lỗi của chính kho đó, vẫn tính vào tồn nhưng tách riêng.* |
| Thủ kho CT | (cùng khối) | **Ghi lần nhận** lần nữa; Tình trạng **Dùng được**; số còn lại; nút **Đạt**; Xác nhận | Khối mã: *Đã nhận* bằng số đặt, *Còn lại 0*; hai dòng lần giao (Lỗi, Đạt) | *Một lần giao chia hai phần: phần tốt và phần lỗi.* |

### Bước 3b. Thủ kho Cần Thơ: một xe giao hai lô, sửa số một lô (4 phút)

Đơn **DEMO-DMH-NM01**, mã **NAP0029** (Nắp HD cổ 50 trắng, đặt 20.000 cái). Xe giao 12.000 cái: 7.000 lô DEMO-L11, 4.000 lô
DEMO-L12, 1.000 cái thùng mất nhãn không rõ lô.

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Nhận hàng theo ĐMH | Gõ *NM01*, mở **DEMO-DMH-NM01**; khối **NAP0029**, bấm **Ghi lần nhận** | Hộp *Ghi lần nhận* như bước 2, thêm nút **Thêm lô** kèm chữ *Không bắt buộc* | *Hàng không cần theo lô thì bỏ qua nút này, hộp y như cũ.* |
| Thủ kho CT | Hộp Ghi lần nhận | Kho nhận **Dego Cần Thơ**; Số lượng **12.000**; bấm **Thêm lô** | Bảng lô hiện một dòng, ô Số lượng điền sẵn 12.000 | |
| Thủ kho CT | Bảng lô | Dòng 1: Số lô **DEMO-L11**, Ngày sản xuất **01/12/2026**, Hạn dùng **01/12/2028**, Số lượng **7.000**. Bấm **Thêm lô**; dòng 2: **DEMO-L12**, **10/12/2026**, **10/12/2028**, Số lượng **4.000** | Dòng 2 điền sẵn 5.000 (phần chưa gán), sửa thành 4.000; dưới bảng *Còn 1.000 Cái chưa gán lô; máy ghi phần này thành hàng không lô* | *Mỗi lô một dòng, có ngày sản xuất, hạn dùng. Phần không rõ lô máy vẫn nhận, ghi là không lô.* Mã có khai số ngày hạn dùng thì chọn ngày sản xuất là máy tự điền hạn dùng |
| Thủ kho CT | Hộp Ghi lần nhận | Nút **Đạt**; **Xác nhận** | Thông báo *Đã ghi lần nhận, phiếu PN...*; khối mã *Đã nhận 12.000, Còn lại 8.000*. Mở dòng lần giao: dưới số phiếu ghi *Lô DEMO-L11 · NSX 01/12/2026 · HSD 01/12/2028 7.000*, *Lô DEMO-L12 … 4.000*, *Không lô 1.000* | *Một xe là một lần nhận, một phiếu nhập; trong phiếu mỗi lô một dòng.* |
| Thủ kho CT | (cùng lần nhận) | Đếm lại thấy lô DEMO-L12 chỉ có 3.500: bấm **Sửa số nhận** | Hộp *Sửa số nhận PN...*: ba ô số, mỗi lô một ô (*Lô DEMO-L11 đang ghi 7.000*, *Lô DEMO-L12 đang ghi 4.000*, *Không lô đang ghi 1.000*) | *Lần nhận nhiều lô thì sửa đúng lô sai, lô khác để nguyên.* |
| Thủ kho CT | Hộp Sửa số nhận | Ô DEMO-L12 gõ **3.500**; Lý do *Đếm lại thiếu 500*; **Sửa số nhận** | Phiếu cũ hủy, phiếu nhập mới PN...; khối mã *Đã nhận 11.500, Còn lại 8.500*; lần nhận mới vẫn ghi đúng hai lô, DEMO-L12 3.500 | *Sửa số là máy hủy phiếu cũ, ghi phiếu mới, đơn mua tự cập nhật; lô vẫn giữ nguyên.* |
| Thủ kho CT | Bấm số phiếu PN mới | Màn chi tiết phiếu | Ba dòng NAP0029: DEMO-L11 7.000, DEMO-L12 3.500, không lô 1.000 | *Sau này xuất hàng, máy lấy lô hạn gần trước.* |

### Bước 4. Ghi sổ: phiếu nhập tự có (2 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Kho › Phiếu kho | Mở menu | Ba phiếu nhập **PN...** mới nhất, loại *Nhập mua*, kho *Dego Cần Thơ* hoặc *Dego Cần Thơ › Lỗi*, cột *Chứng từ gốc* là số ĐMH, *Đã xác nhận* | *Ghi lần nhận là kho đã vào sổ; không phải lập phiếu nhập lần nữa.* |
| Kế toán | (cùng màn) | Bấm một phiếu PN | Màn chi tiết phiếu: dòng hàng, đơn giá theo ĐMH, kiểm duyệt *Đang ở chặng 1/2* | *Kế toán thấy giá theo đơn mua, đối chiếu được với hóa đơn.* |

### Bước 5. Thủ kho Cần Thơ: chuyển sang Kho Lab, bước gửi (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho CT | Phiếu kho | **Tạo phiếu › Phiếu chuyển** | Phiếu chuyển mới (nháp) | |
| Thủ kho CT | Phiếu chuyển mới | Loại nhập xuất **Chuyển kho**; Công ty **DEGO HOLDING**; Kho giao **Dego Cần Thơ**; Kho đến **Kho Lab Dego**; Ghi chú *[DEMO] ...* | Dưới Kho đến hiện câu *Đi hai bước: hàng sang Đang vận chuyển khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận* | *Hai kho khác địa điểm thì hàng đi qua Đang vận chuyển; chưa ai nhận thì chưa vào kho đích.* |
| Thủ kho CT | Phần Dòng hàng | Gõ mã thứ nhất; **Số yêu cầu** và **Số thực** 1.000 | | |
| Thủ kho CT | Đầu phiếu | **Lưu và kiểm tồn**, rồi **Xác nhận xuất** | Hộp *Xác nhận xuất khỏi Dego Cần Thơ*: Tồn trước, Tồn sau từng dòng, ô Thực xuất sửa được | *Trước khi xuất máy cho thấy tồn trước, tồn sau; thiếu tồn thì chặn ngay.* |
| Thủ kho CT | Hộp xác nhận | **Đồng ý xác nhận** | Nhãn *Đã xác nhận* + *Đang vận chuyển · 0 ngày*; nút **Nhận hàng** | |

### Bước 6. Thủ kho Lab: nhận hàng đi đường, có lỗi và hao hụt (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | Nút **Đang vận chuyển (n)** | Lọc ra các phiếu đang đi | *Thủ kho kho đến biết có hàng đang tới.* |
| Thủ kho Lab | Phiếu chuyển vừa gửi | **Nhận hàng** | Hộp *Nhận hàng tại Kho Lab Dego*: Đã gửi, Đã nhận, Còn phải nhận, ô **Nhận dùng được**, **Nhận lỗi**, cột **Còn thiếu**, nút **Vẫn còn đang đi** / **Hao hụt**; khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* | *Ô để trống, thủ kho đếm thật rồi gõ; không đếm thì bấm Đủ như phiếu.* |
| Thủ kho Lab | Hộp nhận hàng | Nhận dùng được 950, Nhận lỗi 30; Còn thiếu hiện 20; bấm **Hao hụt** | Khung tóm tắt ghi ba việc: phiếu nhận 950 vào Kho Lab Dego, phiếu nhận 30 vào ngăn Lỗi, phiếu xuất hao hụt 20 ở Đang vận chuyển | *Mất dọc đường thì ghi hao hụt; nếu xe sau chở tiếp thì chọn Vẫn còn đang đi.* |
| Thủ kho Lab | Hộp nhận hàng | **Xác nhận nhận hàng** | Thông báo *Đã nhận hàng: PC..., PC..., PX...*; phiếu gửi đổi nhãn **Đã nhận đủ** | |

### Bước 7. Thủ kho Lab: xuất cho sản xuất (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu xuất** | | |
| Thủ kho Lab | Phiếu xuất mới | Loại **Xuất sản xuất theo đơn**; Công ty; Kho **Kho Lab Dego**; **Chứng từ gốc** gõ số lệnh (vd *DEMO-LSX-02*); Mã đơn Kinh doanh; dòng mã thứ nhất, Số yêu cầu = Số thực 300 | *Lấy từ: Dùng được · Kho Lab Dego* (loại nhập xuất quyết định lấy ngăn nào) | *Xuất cho sản xuất phải ghi số lệnh làm chứng từ gốc; thiếu là máy chặn.* |
| Thủ kho Lab | Đầu phiếu | **Lưu và kiểm tồn**, **Xác nhận**, **Đồng ý xác nhận** | Phiếu có số chính thức PX..., tồn Kho Lab giảm 300 | |

### Bước 8. Thủ kho Lab và kế toán: kiểm kê cuối ngày (5 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu kho | **Tạo phiếu › Phiếu điều chỉnh**; loại **Điều chỉnh theo kiểm kê**; Công ty; Kho **Kho Lab Dego**; Ghi chú; **Lưu nháp** | Phiếu PD... nháp; khung đỏ nhắc *phải do người khác người lập xác nhận* | *Kiểm kê là một phiếu điều chỉnh có số đếm, không phải màn riêng.* |
| Thủ kho Lab | Phiếu PD... | **Lấy tồn sổ của kho** | Máy thêm mọi dòng tồn đang có hàng ở ngăn Dùng được của Kho Lab, cột **Tồn sổ**, ô **Số đếm** để trống (*Chưa đếm*) | *Danh sách đếm máy lập sẵn theo sổ.* |
| Thủ kho Lab | (cùng phiếu) | Bật **Ẩn tồn sổ** | Cột tồn sổ ẩn | *Người đếm không nhìn số sổ, đếm thật rồi gõ.* |
| Thủ kho Lab | (cùng phiếu) | Gõ số đếm từng dòng; mã thứ nhất gõ ít hơn sổ 2; **Lưu nháp** | Cột **Số chênh** đỏ -2 | *Ô để trống là chưa đếm, máy không cho xác nhận.* |
| Kế toán (tài khoản thứ hai) | Phiếu PD... | **Xác nhận** | Tồn mã thứ nhất ở Kho Lab giảm 2 | *Người lập không tự xác nhận được điều chỉnh; phải người thứ hai.* |

### Bước 9. Quản lý: Kho tổng, Tồn kho, chi tiết mã (5 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Quản lý | Kho › Kho tổng | Xem năm ô số đầu màn | Số mã còn hàng, giá trị tồn, trong đó hàng lỗi, số phiếu đang vận chuyển | *Kho tổng là cộng mọi kho vật lý và hàng đang trên đường.* |
| Quản lý | (cùng màn) | Gõ mã thứ nhất vào ô tìm; bấm mũi tên ở đầu dòng | Dòng con: *Dego Cần Thơ › Dùng được ...*, *Kho Lab Dego › Dùng được ... · Lỗi ...* | *Một dòng là một mã, mở ra thấy nằm ở kho nào, ngăn nào.* |
| Quản lý | (cùng màn) | Bấm mã | Màn chi tiết mã: tồn tổng, giá bình quân, giá trị, ĐMH đang về; biểu đồ **Hàng vào ra** theo tuần; bảng **Số lượng ở các kho**; **Tiền trong kỳ**; **Phiếu kho của mã này**; **Đơn mua hàng có mã này** | *Một mã đi đâu, từ phiếu nào, giá bao nhiêu, đơn mua nào còn về: xem một chỗ.* |
| Quản lý | Kho › Tồn kho | Cách xem **Theo mã**, **Theo kho**, **Chỉ Lỗi** | Chỉ Lỗi: các dòng ở ngăn Lỗi của từng kho kèm lần nhập gần nhất | *Muốn xử lý hàng lỗi thì vào đây; có nút chọn để chuyển hủy.* Hỏi câu Q1 ở mục 5 |

### Bước 10. Kế toán: Báo cáo kho, xuất Excel (4 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Kế toán | Kho › Báo cáo kho | Mở màn | Trang tổng quan: bốn ô số (mã đang tồn, cần đặt thêm, lỗi và chờ hủy, phiếu 90 ngày), ba biểu đồ (tồn theo kho vật lý, nhập xuất 90 ngày, hàng lỗi và chờ hủy) | *Mở vào là thấy toàn cảnh; bấm từng khối để vào báo cáo chi tiết.* |
| Kế toán | (cùng màn) | Bấm **Mở báo cáo KB03**; chọn kỳ 01/12 đến hôm nay; ô lọc **Mã hàng** chọn mã thứ nhất | Năm ô số (số mã, đầu kỳ, nhập, xuất, cuối kỳ), cột giá trị nhập xuất theo tuần; bảng mỗi dòng là một mã ở một kho, một ngăn: Đầu kỳ, Nhập mua, Nhập khác, Xuất cho sản xuất, Xuất khác, Trong đó hao hụt, Chuyển đến, Chuyển đi, Điều chỉnh, Cuối kỳ (số lượng và giá trị) | *Đầu kỳ, nhập, xuất, cuối kỳ theo từng mã, từng kho; chuyển kho tách riêng cột.* Lưu ý N15 trước khi nói về hao hụt |
| Kế toán | (cùng màn) | Ô chọn mẫu, chọn **KB16 Giá trị tồn theo kho** | Ô số Tổng sổ sách, Dùng được, Chờ kiểm, Lỗi, Chờ hủy; biểu đồ cột ngang từng kho vật lý chia màu theo ngăn; bảng từng kho | *Giá trị tồn mỗi kho, tách phần lỗi, phần chờ hủy.* |
| Kế toán | (cùng màn) | **Xuất Excel** | Tệp Excel có khối đầu tệp và dòng tổng (Agent 3 đã soát, biên bản *261221-soat-bao-cao-kho.md*) | *Báo cáo nào cũng xuất được Excel, đúng bộ lọc đang chọn.* Hỏi Q8 |

### Bước 11. Kế toán: hủy một phiếu lập nhầm (3 phút)

| Ai bấm | Màn | Bấm gì | Người xem thấy gì | Câu nói gợi ý |
|---|---|---|---|---|
| Thủ kho Lab | Phiếu xuất vừa xác nhận ở bước 7 | **Sao chép** | Phiếu xuất nháp mới, đủ đầu phiếu và dòng | *Lập lại phiếu giống phiếu cũ chỉ một nút.* |
| Thủ kho Lab | Phiếu sao chép | Sửa số thành 30 (giả như gõ nhầm, đúng ra là 3); Chứng từ gốc *DEMO-LSX-03*; **Xác nhận**; trong hộp, ô **Thực xuất** phải là 30 (xem N17); **Đồng ý xác nhận** | Phiếu có số chính thức | |
| Thủ kho Lab | Phiếu vừa xác nhận | Tìm nút Hủy phiếu | **Không có nút**: người lập không tự hủy phiếu mình lập (luật 4 mắt), trừ phiếu do nhận hàng sinh ra | *Phiếu đã vào sổ thì người khác phải hủy, để không ai tự sửa sổ một mình.* |
| Kế toán (tài khoản thứ hai) | Cùng phiếu | **Hủy phiếu**; gõ lý do *Gõ nhầm số*; xác nhận | Phiếu gốc nhãn *Đã hủy*; một phiếu hủy mới (số khác) ghi ngược; tồn trả lại như trước | *Phiếu đã xác nhận không xóa, chỉ hủy: máy lập phiếu ngược, giữ dấu vết.* Hỏi Q9 |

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

## 6. Dữ liệu demo

Mọi dữ liệu giả trên deverp ghi chú **[DEMO]** hoặc số bắt đầu bằng **DEMO**. Ngày chạy thử 21/12/2026, tài khoản NSU209.

| Dữ liệu | Số | Dùng cho | Trạng thái sau chạy thử |
|---|---|---|---|
| ĐMH | DEMO-DMH-TM01 (SEVENCONTINENT, THC0004 5.000, THI0002 3.000) | Chạy thử bước 1 đến 3 | Đã nhận THC0004 4.000 (thiếu 1.000), THI0002 3.000 (200 lỗi) |
| ĐMH | DEMO-DMH-TM02 | **Buổi demo**, bước 1 đến 3 | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-NM01 (THÀNH PHÁT, NAP0029 20.000, CAN0029 800) | **Buổi demo**, bước 3b (NAP0029) | Chờ nhận, chưa đụng |
| ĐMH | DEMO-DMH-NM02 | Dự phòng | Chờ nhận, chưa đụng |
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
| N5 | 7 | Ô Chứng từ gốc không có dấu * dù loại nhập xuất bắt buộc; hộp *Chưa xác nhận được phiếu* vẫn có nút *Đồng ý xác nhận* khi đang có lỗi chặn; ô *Khoản mục chi phí* hiện ở loại xuất sản xuất | Dấu * theo loại; ẩn nút khi có lỗi chặn; ẩn ô không dùng | Chi tiết phiếu (Agent 2) |
| N6 | 8 | Phiếu điều chỉnh ở bề rộng 1024: thanh nút đầu phiếu (In, Xóa, Sao chép, Lấy tồn sổ, Kiểm tồn, Lưu nháp, Xác nhận) tràn ngang, nút Xác nhận bị đẩy ra ngoài | Xuống dòng hoặc gom nút phụ vào menu *Thêm* | Chi tiết phiếu (Agent 2) |
| N7 | 8 | Phiếu kiểm kê có cột *Số yêu cầu* không dùng | Ẩn khi phiếu có dòng đếm | Chi tiết phiếu (Agent 2) |
| N8 | 5, 7 | Phiếu chuyển, phiếu xuất phải gõ cả *Số yêu cầu* và *Số thực* | Số thực lấy theo số yêu cầu khi còn trống | Chi tiết phiếu (Agent 2) |
| N9 | 6 | Phiếu gửi đã nhận xong nhưng có hao hụt 20 vẫn mang nhãn **Đã nhận đủ** | *Đã nhận xong (hao hụt 20)* | Chi tiết phiếu (Agent 2) |
| N10 | 7 | Dev khởi động lại, ô chọn mã hàng báo *Không tải được danh mục hàng*. Gõ lại đúng chữ cũ thì không gọi lại máy chủ; phải xóa bớt một ký tự | Gõ lại hoặc mở lại ô thì thử lại | Ô chọn mã dùng chung |
| N11 | 5 | Ô chọn kho ghi *tên cũ: CÔNG TY TNHH DEGO HOLDING* dưới *Dego Cần Thơ* | Bỏ dòng tên cũ khi tên cũ là tên công ty. **Đã sửa 21/12**: tên cũ là tên công ty không hiện, gõ vẫn tìm ra | Danh mục kho |
| N12 | 9 | Chi tiết mã THC0004, bảng *Đơn mua hàng có mã này*: DEMO-DMH-TM01 ghi Đơn giá **1**, Thành tiền **2.880**, trong khi phiếu nhập ghi đơn giá 18.828. Cột *Phiếu nhập kho* liệt kê cả PN00028, PN00029 của mã khác cùng đơn | Soát lại cách đọc giá dòng ĐMH; chỉ liệt kê phiếu nhập của mã này. **Đã sửa 21/12**: giá ngoại tệ quy ra đồng theo tỷ giá, chỉ phiếu có dòng của mã | Chi tiết mã |
| N13 | 9 | Kho tổng và Tồn kho trùng năm ô số và gần hết bộ lọc | Hỏi người dùng (Q1) | |
| N14 | 1 | Người phụ trách ghi *Nhân viên thu mua chung (CR-414)*: mã CR lọt ra giao diện | Bỏ phần trong ngoặc ở dữ liệu tên | Dữ liệu |
| N15 | 10 | KB03 lọc THC0004: Dego Cần Thơ *Chuyển đi 1.000*, Kho Lab *Chuyển đến 950* + ngăn Lỗi *30*; **20 thùng hao hụt không hiện ở đâu** (dòng Đang vận chuyển bị ẩn), cột *Trong đó hao hụt* bằng 0 ở mọi dòng. Kế toán sẽ hỏi 20 thùng đi đâu | Hiện hao hụt ở dòng kho gửi hoặc thêm một dòng *Đang vận chuyển* khi có hao hụt | Báo cáo (Agent 3) |
| N16 | 10 | Trang tổng quan Báo cáo kho ở bề rộng 1024: hai biểu đồ cột ngang (*Tồn theo kho vật lý*, *Hàng lỗi và chờ hủy*) chỉ còn tên kho, **không có cột nào** (khung biểu đồ 174 điểm ảnh, trục tên chiếm hết). Ở 1440 hiện đủ | Thu nhỏ trục tên hoặc xếp biểu đồ thành hàng dọc ở màn hẹp | Báo cáo (Agent 3) |
| N17 | 11 | Sao chép phiếu xuất 300 rồi sửa số thực thành 30, bấm Xác nhận: hộp xác nhận điền sẵn ô **Thực xuất 300** (số của phiếu cũ), báo đỏ *Không lớn hơn số trên phiếu (30)* | Ô Thực xuất lấy số thực của phiếu đang mở | Chi tiết phiếu (Agent 2) |
| N18 | 11 | Người lập không thấy nút Hủy phiếu, không biết vì sao | Hiện nút mờ kèm câu *Người lập không tự hủy được; nhờ người khác hủy* | Chi tiết phiếu (Agent 2) |
| N19 | 8 | Phiếu kiểm kê lưu xong, có phiếu khác làm đổi sổ: cột *Tồn sổ* vẫn ghi số cũ (950) và *Số chênh* -2 cho tới khi bấm Kiểm tồn mới thấy cảnh báo; nếu người thứ hai xác nhận luôn thì máy tính chênh theo sổ mới (+298) | Mở phiếu thì đọc lại tồn sổ, hoặc đưa cảnh báo lên đầu phiếu ngay khi mở. **Đã sửa 21/12** phần máy chủ: cảnh báo luật 31 lúc xác nhận nêu tồn sổ lúc lưu, tồn sổ nay, chênh sẽ ghi và chênh lúc lưu | Chi tiết phiếu (Agent 2) |

### 7.3. Chạy đúng, nên khoe

- Hộp *Nhận hàng đi đường*: khung *Máy sẽ lập khi bấm Xác nhận nhận hàng* nói rõ từng phiếu sẽ sinh; nhận 950, lỗi 30, hao
  hụt 20 ra đúng PC00031, PC00032, PX00033.
- Kho tổng THC0004 = 3.980 = 3.000 (Cần Thơ) + 950 + 30 (Lab); hao hụt 20 đã trừ, 1.000 chuyển không đổi tổng.
- Chi tiết mã: sổ từng phiếu với *Tồn sau* và *Giá trị tồn sau* của Kho tổng, phần chuyển ghi *nội bộ*.
- Kiểm kê: *Lấy tồn sổ của kho* thêm đủ dòng, *Số chênh* tính ngay, ô trống là *Chưa đếm*. Có phiếu khác làm đổi sổ thì *Kiểm
  tồn* cảnh báo *tồn sổ đã đổi; lưu lại phiếu để lấy lại tồn sổ* (luật 5), lưu lại là đúng số.
- Hộp xác nhận phiếu xuất: *Tồn trước*, *Tồn sau* từng dòng trước khi vào sổ.
