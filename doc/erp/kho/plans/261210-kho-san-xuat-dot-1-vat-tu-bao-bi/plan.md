# Kế hoạch phần Kho cho Sản xuất gia công, đợt 1: kho vật tư bao bì

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 11/12/2026 | NSU209 (A1 Điều phối) | Phạm vi đã chốt 11/12/2026; chờ bản phác màn hình | Cấp số CR khi bắt đầu lập trình |

Trạng thái kế hoạch: **chờ duyệt**.

Thiết kế bảng nằm ở [cơ sở dữ liệu sổ kho](../../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md); từ nào chưa rõ xem
[giải thích từ ngữ](../../tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md). Chủ dự án đã duyệt ngày 10/12/2026: **kho của Sản xuất dùng
bảng riêng**, sổ tồn kho của Thu mua để nguyên; và **Kho làm song song với phần Sản phẩm, không chờ**.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Cả phần Kho chia mấy đợt](#2-cả-phần-kho-chia-mấy-đợt)
3. [Đợt 1 thay sheet nào](#3-đợt-1-thay-sheet-nào)
4. [Đợt 1 làm gì và không làm gì](#4-đợt-1-làm-gì-và-không-làm-gì)
5. [Các bước của đợt 1](#5-các-bước-của-đợt-1)
6. [Xong khi nào](#6-xong-khi-nào)
7. [Khác với cách làm hiện tại](#7-khác-với-cách-làm-hiện-tại)
8. [Cần ai cung cấp gì](#8-cần-ai-cung-cấp-gì)
9. [Rủi ro](#9-rủi-ro)
10. [Cần chủ dự án quyết](#10-cần-chủ-dự-án-quyết)

## 1. Mục đích

Điều phối vật tư bao bì thôi gõ sổ nhập xuất trên Google Sheets: lập phiếu nhập, phiếu xuất, phiếu chuyển trên ERP, và xem được
ngay **tồn theo kho, thương hiệu, mã**, không còn tồn âm, không còn sửa lùi không dấu vết.

Làm theo từng đợt nhỏ; mỗi đợt thay được một nhóm sheet và có điều kiện *xong khi nào* rõ ràng.

## 2. Cả phần Kho chia mấy đợt

| Đợt | Tên | Thay sheet | Số chức năng | Bảng dựng thêm | Chờ gì |
|---|---|---|---|---|---|
| **1** | **Kho vật tư bao bì** | Nhập, xuất (không theo đơn), tồn, mức tối thiểu của sổ vật tư bao bì | 33 | 10 bảng | Không chờ ai |
| 2 | Nối kho với đơn sản xuất | Xuất kho theo đơn, cột xuất tạm | 6 | 1 bảng (giữ hàng) | Đợt 1; phần Sản phẩm xong P4; có yêu cầu sản xuất |
| 3 | Đối chiếu với nơi gia công, kiểm kê | Các sheet đối chiếu, biên bản xác nhận tồn | 8 | 3 bảng | Đợt 1; phần Sản phẩm xong P5 |
| 4 | Kho nguyên liệu và ruột theo lô, lệnh phối | Sổ xuất nhập tồn nguyên liệu, bán thành phẩm | Thiết kế khi tới | Bảng lệnh phối | Đợt 1, đợt 2 |

Kế hoạch này chỉ nói chi tiết **đợt 1**. Mỗi đợt sau có kế hoạch riêng khi tới lượt.

## 3. Đợt 1 thay sheet nào

Tệp *4. XUẤT NHẬP TỒN - VTBB* của Điều phối vật tư bao bì:

| Sheet | Thay bằng | Ghi chú |
|---|---|---|
| NHẬP KHO VTBB | Phiếu nhập | Lấy sẵn số lượng, giá từ đơn mua hàng trên ERP; người lập chọn thương hiệu |
| XUẤT KHO VTBB NGOÀI SX | Phiếu xuất, phiếu chuyển | Cho tặng, mẫu thử, hao hụt, hủy, chuyển kho, trả nhà cung cấp |
| TỒN KHO | Màn tồn kho | Theo kho, thương hiệu, mã; tách hàng dùng được, chờ kiểm, lỗi; có giá trị |
| TỒN KHO THEO KỲ | Màn sổ giao dịch và báo cáo xuất nhập tồn theo tháng | |
| THÔNG TIN (Min, MOQ) | Mức tồn tối thiểu, cảnh báo, đề xuất đặt hàng | |
| DATA MỚI (danh mục kho, loại nhập xuất) | Danh mục kho, danh mục loại nhập xuất | |
| Sheet 2, 4, 5, 6, 7 (phiếu in: bán nội bộ, xuất, nhập, chuyển, đưa vào chi phí) | Năm mẫu in, từng ô lấy từ đâu ghi ở [tệp giấy tờ in](../../tai-lieu-ky-thuat/04-giay-to-in.md) | |

**Chưa thay hẳn ở đợt 1:** XUẤT KHO VTBB SX: đợt 1 Điều phối **lập tay** phiếu loại *Xuất sản xuất theo đơn* (như đang gõ sheet) để tồn ở kho nơi gia công giảm đúng; đợt 2 hệ thống mới tự lập từ đơn. các sheet ĐỐI CHIẾU (đợt 3); LỊCH SỬ TỪ SỰ CỐ (phần Sự cố).

## 4. Đợt 1 làm gì và không làm gì

| Làm | Không làm (đợt sau) |
|---|---|
| Danh mục kho có loại kho, kho tổng và kho con, nơi gia công, công ty | Tự trừ kho khi nơi gia công giao thành phẩm |
| Danh mục loại nhập xuất nhập, xuất, chuyển, điều chỉnh | Giữ hàng cho đơn |
| Phiếu nhập, xuất, chuyển, điều chỉnh; nháp rồi xác nhận; hủy bằng phiếu ngược | Đối chiếu với nơi gia công, kiểm kê |
| Tồn theo kho, thương hiệu, mã, tình trạng hàng; chặn tồn âm | Lệnh phối ruột |
| Giá nhập và giá bình quân, giá trị tồn | Sổ thuế |
| Sổ giao dịch, xuất nhập tồn theo tháng, tuổi tồn | Duyệt nhiều cấp |
| Mức tồn tối thiểu, cảnh báo, đề xuất đặt | Phí lưu kho |
| Chốt sổ tháng theo từng kho | |
| Lô và hạn dùng (có sẵn, vật tư bao bì chưa dùng) | |
| Nhập số tồn ban đầu của từng kho | |
| So phiếu nhập với đơn mua hàng để thấy chỗ lệch | |

33 chức năng của đợt 1 liệt kê theo từng bảng ở mục 3.1 của tài liệu thiết kế.

## 5. Các bước của đợt 1

| Bước | Việc | Ai | Chờ gì | Kết quả |
|---|---|---|---|---|
| 1 | (Bỏ theo quyết định của chủ dự án ngày 11/12/2026: không chạy thử riêng, dựng thẳng trên database dev.) Thay bằng lượt **rà tổng thể** ba mặt đã làm 11/12 | A1 | Xong | Thiết kế bản 0.6 |
| 2 | **Tài liệu nghiệm thu** ([tệp 03](../../tai-lieu-ky-thuat/03-nghiem-thu.md)), **báo cáo** ([tệp 02](../../tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md)), **giấy tờ in** ([tệp 04](../../tai-lieu-ky-thuat/04-giay-to-in.md)) | A1 | Xong bản nháp | Chờ chủ dự án chốt 5 điểm ở mục 13.3 của thiết kế |
| 3 | **Màn hình**: chi tiết từng màn đã viết ở [tệp 05](../../tai-lieu-ky-thuat/05-man-hinh.md); còn **bản phác HTML** của ba màn chính (danh sách phiếu, phiếu kho, tồn kho) | A1 | Tệp 05 xong | Chủ dự án và Điều phối xem bản phác một lần |
| 4 | Xin dữ liệu thật theo ba mẫu tệp ở [tệp 07](../../tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md) mục 2 | Chủ dự án chuyển tới phòng | Làm song song | Danh mục kho, tồn ban đầu của một kho thử |
| 5 | **Lập trình phần máy chủ** theo mười một bước L1 đến L11 ở [tệp 06](../../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md) mục 6 | Người lập trình (chủ dự án giao) | Bước 2 | Mã trên nhánh dev |
| 6 | **Lập trình màn hình** | Người làm giao diện | Bước 3 được duyệt, bước 5 | Màn trên dev |
| 7 | Agent khác rà mã theo tài liệu nghiệm thu | Agent rà | Bước 5, 6 | Danh sách điểm chưa đạt, sửa tới khi đạt |
| 8 | **Chạy thử với một kho** (đề xuất kho tại một nơi gia công có ít mã): nhập số tồn ban đầu, Điều phối nhập song song trên ERP và trên sheet trong hai tuần | Điều phối, A1 hỗ trợ | Bước 4, 7 | Bảng so tồn hai bên mỗi tuần |
| 9 | Mở cho các kho còn lại; viết hướng dẫn sử dụng | A1, agent tài liệu | Bước 8 đạt | Phòng thôi gõ ba sheet nhập xuất |

**Không bước nào chờ phần Sản phẩm.** Kho chỉ cần `id` và mã của sản phẩm, đã có sẵn. Bảng thương hiệu và bộ mã tình trạng hàng
do Kho tạo trước; đơn vị tồn tạm đọc từ cột đơn vị đang có của mã (chi tiết ở mục 12 của tài liệu thiết kế). Chỉ đợt 2 (xuất
theo định mức) mới chờ phần Sản phẩm.

## 6. Xong khi nào

| # | Điều kiện |
|---|---|
| 1 | Mọi dòng của tài liệu nghiệm thu đợt 1 đạt trên dev |
| 2 | Hai tuần chạy song song ở kho thử: tồn trên ERP **khớp** tồn trên sheet TỒN KHO theo từng kho, thương hiệu, mã; chỗ lệch đều giải thích được |
| 3 | Điều phối lập được phiếu nhập từ đơn mua hàng trong không quá ba bước: mở đơn, bấm lập phiếu, xác nhận |
| 4 | Không lập được phiếu làm tồn âm; hủy một phiếu thì tồn về đúng số cũ |
| 5 | Phòng xác nhận thôi dùng ba sheet NHẬP KHO VTBB, XUẤT KHO VTBB NGOÀI SX, TỒN KHO cho kho đã chuyển |

## 7. Khác với cách làm hiện tại

Phòng cần xem và xác nhận trước khi lập trình:

| Trên sheet | Trên ERP |
|---|---|
| Sửa, xóa dòng bất kỳ lúc nào | Phiếu đã xác nhận không sửa được; muốn bỏ thì hủy, hệ thống tự lập phiếu ngược và giữ dấu vết |
| Sổ có lúc tồn âm | Không cho xuất quá số đang có |
| Giá trị tồn lấy trung bình cộng giá các lần nhập | Lấy bình quân có tính tới số lượng mỗi lần nhập |
| *Nhập tạm* rồi sửa phân loại thành *Nhập mua* | Nhập ở tình trạng *chờ kiểm*; kiểm xong lập phiếu chuyển sang *dùng được* |
| Hàng lỗi có kho riêng hoặc cột riêng | Hàng lỗi là một tình trạng của hàng trong cùng kho |
| Lượng nhập tự kéo từ sheet kết quả thu mua | Lấy từ đơn mua hàng trên ERP khi lập phiếu |
| Một sổ ghi chung nhiều công ty | Mỗi phiếu một công ty |
| Tồn của Thu mua và tồn của Điều phối nằm hai nơi, không ai so | Có báo cáo so phiếu nhập kho với đơn mua hàng |

## 8. Cần ai cung cấp gì

| # | Dữ liệu | Ai | Cần cho bước |
|---|---|---|---|
| 1 | Danh mục kho đang dùng thật: mã, tên, loại, thuộc nơi gia công nào, công ty nào | Điều phối | 8 |
| 2 | Số tồn tại một ngày chốt của kho thử: thương hiệu, mã, hàng dùng được hay lỗi, số lượng, đơn giá | Điều phối, Kế toán | 8 |
| 3 | Mức tồn tối thiểu và lượng đặt tối thiểu theo kho, mã | Điều phối vật tư bao bì | 8 |
| 4 | Xem và góp ý danh sách lý do nhập, xuất (mục 4.2 của thiết kế) và bảng ở mục 7 | Điều phối | 5 |
| 5 | Bản chép mới nhất của tệp *4. XUẤT NHẬP TỒN - VTBB* (bản đang có là bản sao cũ) | Chủ dự án | 1, 8 |

## 9. Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Kho và phần Sản phẩm cùng đụng bảng thương hiệu và bộ mã tình trạng hàng | Thống nhất trước: Kho tạo, phần Sản phẩm dùng lại. Báo người làm phần Sản phẩm trước khi Kho gộp mã |
| Số tồn ban đầu phòng đưa không khớp thực tế | Chỉ bắt đầu bằng một kho; hai tuần chạy song song trước khi mở rộng |
| Điều phối phải nhập hai nơi trong lúc chạy song song | Giới hạn hai tuần, một kho; phiếu nhập lấy sẵn từ đơn mua hàng để gõ ít hơn sheet |
| Đơn mua hàng bị sửa sau khi đã lập phiếu nhập kho | Báo cáo so lệch hằng ngày; phiếu điều chỉnh |
| Trong lúc này có hai nơi ghi tồn (sổ của Thu mua và sổ của Sản xuất) | Kho đã chuyển sang sổ mới thì màn tồn của Thu mua ghi rõ *xem ở kho sản xuất* |

## 10. Cần chủ dự án quyết

| # | Việc |
|---|---|
| 1 | Duyệt phạm vi đợt 1 (mục 3, 4) |
| 2 | Giao người lập trình bước 5, 6. Người đang làm phần Sản phẩm bận tới hết P7; đề xuất A1 cùng các agent lập trình làm đợt 1 của Kho |
| 3 | Chọn kho thử cho bước 8 |
