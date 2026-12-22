# 04. Giấy tờ in của phần Kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 11/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Tệp này trả lời: phòng đang in **những giấy tờ kho nào** từ Google Sheets, mỗi mẫu có ô gì, ai ký, và hệ thống lấy từng ô **từ
cột nào**. Đi cùng [01. Cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md); từ ngữ ở [00](00-giai-thich-tu-ngu.md).

Nguồn: một agent kiểm kê ngày 11/12/2026 từ bản đồ tệp và từ tệp gốc (chỉ đọc). Bản tệp sổ vật tư bao bì đang có là **bản sao
cũ**; khi phòng đưa bản mới cần soát lại mục 3.

## Mục lục

1. [Cách in trên hệ thống](#1-cách-in-trên-hệ-thống)
2. [Danh sách 18 mẫu in](#2-danh-sách-18-mẫu-in)
3. [Năm mẫu của đợt 1: từng ô lấy từ đâu](#3-năm-mẫu-của-đợt-1-từng-ô-lấy-từ-đâu)
4. [Mẫu của các đợt sau: ô chắc chắn còn thiếu](#4-mẫu-của-các-đợt-sau-ô-chắc-chắn-còn-thiếu)
5. [Điều chưa rõ](#5-điều-chưa-rõ)

## 1. Cách in trên hệ thống

| Điểm | Quy ước |
|---|---|
| Cơ chế | Dùng lại cách in **đang chạy** của yêu cầu mua hàng và đơn mua hàng: một trang in riêng trên giao diện v2, bấm in của trình duyệt. Máy chủ có một đường lấy dữ liệu in, gác bằng quyền in của phiếu kho. Không làm cơ chế mới |
| Chọn mẫu | Một trang in phiếu kho; mẫu tự chọn theo **loại phiếu và loại nhập xuất** (bảng ở mục 2), người in đổi được |
| Ô ký | Dùng lại bộ ô ký sẵn có (Giám đốc, trưởng bộ phận, người lập). Tên người lập, người yêu cầu, trưởng bộ phận lấy từ hồ sơ nhân sự; ô nào không có dữ liệu thì để trống ký tay |
| Tiền bằng chữ | Dùng hàm đọc số thành chữ sẵn có |
| In khi còn nháp | **In được**, có chữ *Nháp*. Phiếu *đề nghị* được in trước khi hàng đi để lấy chữ ký; lúc đó giá của phiếu xuất, phiếu chuyển là **giá tạm tính** theo bình quân hiện có và ghi rõ như vậy |
| Che giá | Người không có quyền xem giá trị kho thì bản in không có cột giá và tiền. Bản gửi nơi gia công có công tắc **không in giá** (mặc định tắt giá) |
| Số trên phiếu | In số phiếu (`PN00031`); phiếu nháp in kèm chữ *Nháp* |
| Mẫu Word do người dùng tải lên | Không dùng cho phiếu kho: cơ chế đó không lặp được bảng dòng hàng |

## 2. Danh sách 18 mẫu in

| # | Mẫu | Sheet nguồn | Dùng khi | Ai ký | Đợt | In từ |
|---|---|---|---|---|---|---|
| 1 | Phiếu đề nghị xuất kho | Sổ vật tư bao bì › sheet 4 | Xuất mẫu thử, cho tặng, hủy, xuất khác | Người lập, người nhận hàng, thủ kho, trưởng bộ phận | 1 | Phiếu xuất: *Xuất cho tặng, Xuất mẫu thử, Xuất hủy, Xuất khác* |
| 2 | Phiếu đề nghị nhập kho | Sổ vật tư bao bì › sheet 5 | Nhập vật tư bao bì | Như mẫu 1 | 1 | Phiếu nhập: *Nhập mua, Nhập cho tặng, Nhập khác* |
| 3 | Phiếu đề nghị chuyển kho | Sổ vật tư bao bì › sheet 6; tệp theo dõi mua › Phiếu chuyển kho | Chuyển giữa các kho | Trưởng bộ phận, người lập, kế toán; kho hai đầu ký | 1 | Phiếu chuyển: *Chuyển kho, Chuyển thương hiệu* |
| 4 | Phiếu đề nghị đưa vào chi phí | Sổ vật tư bao bì › sheet 7 | Hao hụt trong mức cho phép | Giám đốc, trưởng bộ phận liên quan, trưởng bộ phận đề xuất, người lập | 1 | Phiếu xuất: *Xuất hao hụt, đổ bỏ; Xuất đưa vào chi phí* |
| 5 | Phiếu đề nghị xuất bán hàng nội bộ | Sổ vật tư bao bì › sheet 2 | Bán giữa hai công ty trong tập đoàn | Người duyệt, người lập | 1 | Phiếu xuất: *Xuất bán nội bộ, Xuất bán cho nơi gia công* |
| 6 | Phiếu yêu cầu xuất hóa đơn | Sổ vật tư bao bì › sheet 3 | Gửi kế toán xuất hóa đơn | | Phần tiền | |
| 7 | Phiếu đề xuất mua hàng | Sổ vật tư bao bì › sheet 1 | Mua hàng | | Không thuộc kho: ERP đã có bản in yêu cầu mua hàng | |
| 8 | Phiếu bảng định mức vật tư bao bì | Sổ vật tư bao bì › sheet 9 | Ký duyệt định mức | Kế toán trưởng, duyệt bao bì, duyệt pháp lý, duyệt giá | Phần Sản phẩm | |
| 9 | Phiếu nhập, xuất, chuyển thành phẩm (tiêu đề tự đổi theo loại) | Điều phối thành phẩm › 3.1 PHIẾU NXC | Nhập, xuất chuyển, chuyển kho thành phẩm | Kế toán, trưởng bộ phận, người đề nghị | 2 | Phiếu nhập, xuất, chuyển của kho thành phẩm |
| 10 | Danh sách hàng nhận theo chuyến xe | Điều phối thành phẩm › DS NHẬN HÀNG | Giao tài xế đi nhận hàng, gom nhiều đơn một xe | Người duyệt | 2 | Chưa có khái niệm chuyến xe |
| 11 | Giấy đề nghị nhập kho thành phẩm | Bản nháp điều phối › P.NHẬP KHO TP | Nhập thành phẩm | Trưởng phòng, kế toán, duyệt đủ vật tư, duyệt đủ nguyên liệu, người lập | 2 | Phiếu nhập thành phẩm |
| 12 | Phiếu đề nghị xuất kho sản xuất | Bảng định mức thành phẩm › Phiếu xuất kho SX TP | Xuất vật tư theo đơn | Người phê duyệt, người lập | 2 | Phiếu xuất: *Xuất sản xuất theo đơn* |
| 13 | Lệnh sản xuất thành phẩm | Bảng định mức thành phẩm › Phiếu in LSX | Gửi nơi gia công | Người phê duyệt, người lập | 2 (phần đơn) | |
| 14 | Phiếu đề nghị xuất kho bán hàng (thành phẩm) | Bảng định mức thành phẩm › Phiếu in xuất bán TP | Xuất bán thành phẩm | Trưởng bộ phận, người lập, kế toán | 2 | Phiếu xuất của kho thành phẩm |
| 15 | Bảng kê nhận hàng | Yêu cầu đặt hàng theo thương hiệu › BẢNG KÊ NHẬN HÀNG | Kinh doanh và Điều phối cùng điền | | 2 | |
| 16 | Biên bản xác nhận tồn kho | Tệp biên bản xác nhận tồn (mỗi nơi gia công một bản) | Kiểm kê cuối năm | Hai bên ký, đóng dấu | 3 | Trang in riêng từ đối chiếu |
| 17 | Biên bản xác nhận hao hụt | Ghi nhận công nợ, chi phí › Biên bản hao hụt | Hao hụt vượt mức | Nơi gia công, bộ phận ghi nhận, Quản lý sản xuất | 3 | |
| 18 | Lệnh sản xuất bán thành phẩm (lệnh phối) | Tài liệu chức năng có nhắc; sổ nguyên liệu không có sheet in | Phối ruột | | 4 | Phòng chưa có mẫu |

Phiếu điều chỉnh và phiếu hủy **chưa có mẫu in nào** trên sheet; hệ thống in bằng mẫu chung của phiếu kho.

## 3. Năm mẫu của đợt 1: từng ô lấy từ đâu

Ô chung của cả năm mẫu:

| Ô trên mẫu | Lấy từ |
|---|---|
| Tên công ty đầu phiếu | Công ty của phiếu |
| Ngày | Ngày của phiếu |
| Số | Số phiếu (`code`); phiếu nháp in kèm chữ *Nháp* |
| STT, mã, tên hàng, đơn vị | Dòng phiếu và danh mục sản phẩm |
| Số lượng yêu cầu, số lượng thực | `qty_requested`, `qty` của dòng |
| Đơn giá, thành tiền | `unit_cost`, `amount` của dòng (phiếu xuất, phiếu chuyển còn nháp thì là giá tạm tính) |
| Ghi chú dòng | Ghi chú của dòng |
| Tổng cộng, tiền bằng chữ | Tính lúc in |

Ô riêng từng mẫu:

| Mẫu | Ô trên mẫu | Lấy từ |
|---|---|---|
| Xuất kho | Họ tên người nhận hàng | `receiver_name` |
| Xuất kho, nhập kho | Địa chỉ giao | `delivery_address` |
| Xuất kho, nhập kho | Lý do | Tên loại nhập xuất và ghi chú của phiếu |
| Xuất kho, nhập kho | Xuất tại kho, nhập tại kho | Kho của phiếu |
| Nhập kho | Họ tên người giao hàng | `deliverer_name`; để trống thì lấy tài xế |
| Nhập kho | Biển số xe | `vehicle_no` |
| Xuất kho, nhập kho | Số chứng từ gốc kèm theo | Số của chứng từ gốc, số hóa đơn |
| Chuyển kho | Người đề nghị, bộ phận, chức vụ | Nhân sự yêu cầu → hồ sơ nhân sự |
| Chuyển kho | Phân loại, kho xuất, kho nhập | Loại nhập xuất, kho của phiếu, kho nhận |
| Đưa vào chi phí | Người đề xuất, chức vụ, bộ phận, trưởng phòng | Nhân sự yêu cầu → hồ sơ nhân sự |
| Đưa vào chi phí | Nguyên nhân đề nghị | Ghi chú của phiếu |
| Đưa vào chi phí | Nội dung, khoản mục chi phí | `cost_note` |
| Đưa vào chi phí | Thời gian | Ngày của phiếu |
| Đưa vào chi phí | Phiên bản mẫu, ngày cập nhật mẫu | Chữ cố định của mẫu in |
| Bán nội bộ | Xuất bán cho (công ty mua) | `counter_company_id` |
| Bán nội bộ | Kho xuất | Kho của phiếu |
| Bán nội bộ | Kho nhận | Kho của phiếu *nhập mua nội bộ* đã trỏ về phiếu này; chưa có thì để trống |
| Bán nội bộ | Đơn giá bán, thành tiền bán | `sale_price`, `sale_amount` của dòng |
| Mọi mẫu | Ô ký thủ kho, kế toán, trưởng bộ phận liên quan | Không có dữ liệu: để trống ký tay |
| Mọi mẫu | Ô ký Giám đốc | Người đại diện của công ty trên phiếu |

Sáu ô mà bản thiết kế trước lượt rà chưa có chỗ lấy, **đã thêm ở bản 0.6**: số lượng yêu cầu, người nhận hàng, người giao hàng,
địa chỉ giao, công ty mua, thành tiền bán.

Hai ô còn thiếu nhẹ, chấp nhận ở đợt 1: *ngăn lô* trong kho (chưa quản vị trí trong kho); *ngày yêu cầu theo từng dòng* của phiếu
bán nội bộ (dùng ngày của phiếu).

**Số lô, hạn dùng trên bản in** (22/12/2026, plan lô bước 11). Không in số seri.

| Mẫu | Cột *Số lô* | Hạn dùng |
|---|---|---|
| 6 Bộ hai tờ chuyển kho | Luôn có, trống thì để ghi tay | Dòng nhỏ *HSD ...* dưới số lô, vì A4 dọc không đủ chỗ cho một cột nữa |
| 7 Chuyển hàng chờ hủy / hàng lỗi | Luôn có, trống thì để ghi tay | Cột riêng, chỉ hiện khi có dòng có hạn dùng |
| Các mẫu còn lại | Chỉ hiện khi phiếu có dòng có lô, đứng trước các cột tiền | Cột riêng, chỉ hiện khi có dòng có hạn dùng |

Dòng không có lô thì để trống ô. Bảng từ 12 cột trở lên thì in chữ nhỏ hơn để vừa khổ A4 dọc. Dòng bảng và khối ô ký không bị cắt đôi khi sang trang.

## 4. Mẫu của các đợt sau: ô chắc chắn còn thiếu

| Mẫu | Thiếu gì | Làm ở |
|---|---|---|
| Phiếu nhập, xuất, chuyển thành phẩm | Ô *luồng hóa đơn*. Các ô khác đã đủ (tài xế, xe, hai kho, số thùng, ngày sản xuất, số lô) | Đợt 2 |
| Danh sách hàng nhận theo chuyến xe | Chưa có khái niệm **chuyến xe** gom nhiều đơn; thiếu mã đơn theo từng dòng, tải trọng, giờ làm việc của kho, điều phối phụ trách | Đợt 2 |
| Giấy đề nghị nhập kho thành phẩm | Kho nhập và mã đơn theo từng dòng; hai cột *số mới* và *số mẫu* trên một tờ (hệ thống tách thành hai loại nhập xuất); hai ô ký *duyệt đủ vật tư*, *duyệt đủ nguyên liệu* | Đợt 2 |
| Phiếu xuất kho sản xuất, lệnh sản xuất | Mã bản định mức đã dùng; thông tin thành phẩm của đơn; cột đơn vị cung ứng; chi phí gia công | Đợt 2, cùng phần đơn |
| Phiếu xuất kho bán hàng thành phẩm | Đơn vị mua, kho nhận, ba lần xuất bán và ngày nhận | Đợt 2 |
| Biên bản xác nhận tồn | Biên bản tách theo **công ty** (đối chiếu trong thiết kế đang gộp mọi công ty); số thông báo kiểm kê, căn cứ hợp đồng, ghi chú dòng, giá trị, người ký | Đợt 3 |
| Biên bản hao hụt | Số theo chứng từ và số thực tế, địa điểm, khoảng thời gian, khả năng thu hồi, ý kiến nơi gia công | Đợt 3 |

## 5. Điều chưa rõ

| # | Điểm | Cần ai trả lời |
|---|---|---|
| 1 | Kho nguyên liệu, bán thành phẩm in phiếu bằng mẫu nào (sổ đó không có sheet in; có thể dùng chung mẫu 1 đến 3) | Điều phối nguyên liệu |
| 2 | *Biên bản kiểm tra và giải trình chênh lệch*, *biên bản tiêu hủy*, *biên bản cân*: tài liệu nghiệp vụ có nhắc nhưng không có mẫu trong các tệp đã nhận | Phòng đưa mẫu |
| 3 | Ô *Số chứng từ gốc kèm theo* là số của chứng từ hay số tờ đính kèm | Điều phối |
| 4 | Ở kho tại nơi gia công, ai ký ô *Thủ kho* | Điều phối |
| 5 | Hàng gửi gia công đi đường có cần *phiếu xuất kho kiêm vận chuyển nội bộ* theo mẫu của cơ quan thuế không | Kế toán |
| 6 | Bản mới nhất của tệp sổ vật tư bao bì, để soát lại các ô ở mục 3 | Chủ dự án |
| 7 | Phiếu không có lô có cần chừa cột *Số lô* để ghi tay không. Hiện mẫu 6, 7 chừa sẵn, các mẫu khác thì không | Phòng, hỏi lúc demo |
