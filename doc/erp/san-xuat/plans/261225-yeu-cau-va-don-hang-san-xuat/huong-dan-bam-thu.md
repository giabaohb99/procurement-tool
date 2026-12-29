# Hướng dẫn bấm thử trên dev: Yêu cầu và Đơn hàng sản xuất

Viết cho chủ dự án tự bấm. Số ở cột *Phải thấy* lấy từ dữ liệu thật trên dev ngày 26/12/2026 (bản dev de5cccdc6). Tra mọi ca khác ở [bang-tra-du-lieu-thu-dev.md](bang-tra-du-lieu-thu-dev.md).

## Mục lục

1. [Trước khi bấm](#1-trước-khi-bấm)
2. [Phần A: chỉ xem](#2-phần-a-chỉ-xem)
3. [Phần B: đi trọn một luồng](#3-phần-b-đi-trọn-một-luồng)
4. [Phần C: thử quyền](#4-phần-c-thử-quyền)
5. [Phần D: thanh toán cho nơi gia công](#5-phần-d-thanh-toán-cho-nơi-gia-công)
6. [Chưa thử được, đừng tính là lỗi](#6-chưa-thử-được-đừng-tính-là-lỗi)
7. [Báo lỗi thế nào](#7-báo-lỗi-thế-nào)

## 1. Trước khi bấm

- Đổi tài khoản bằng menu đổi tài khoản nhanh, nhóm Sản xuất. Mật khẩu bằng chính mã.
- Ba màn nằm trong phân hệ Sản xuất, nhóm Đơn hàng: *Yêu cầu sản xuất*, *Đơn hàng sản xuất*, *Tiến độ sản xuất*.
- Làm Phần A trước Phần B. Bấm duyệt, sửa, đóng một chứng từ mẫu thì ca đó đổi trạng thái, và nạp lại dữ liệu thử **không** đưa nó về như cũ.
- Cảnh báo trễ tính theo ngày thật: từ 28/12, đơn DHSX00012 tự chuyển từ *Lưu ý* sang *Trễ đơn*.

## 2. Phần A: chỉ xem

| Bài | Tài khoản | Mở | Phải thấy | Đạt |
|---|---|---|---|---|
| A1 | SX_KD | YCSX00008 | *Bị trả lại*, có lý do trả lại | |
| A2 | SX_KD | YCSX00015 | Dòng SXDEMO01 cần 6.000, đã lên đơn 5.000 ở hai đơn: DHSX00004 (3.000) và DHSX00010 (2.000) | |
| A3 | SX_KD | YCSX00018 | *Hoàn thành*; cần 240, đã nhận 240 | |
| A4 | SX_CV | YCSX00011 | Cột *Đã lên đơn* của dòng SXDEMO04 có chữ phụ *đã bỏ 384*; lý do bỏ xem ở thẻ *Lịch sử thao tác*. Bấm cây viết dòng SXDEMO03: ô *Còn chờ lên đơn* là 500 | |
| A5 | SX_CV | DHSX00003 | Lưới bảy bộ phận: *Đang duyệt 4/7*; còn chờ Sự cố, QLDL, Quản lý sản xuất | |
| A6 | SX_CV | DHSX00004 | *Đủ duyệt 7/7*. Bấm *In*: xem trước hai dòng, cột *Số lượng thành phẩm, kể cả mẫu* ghi SXDEMO01 **3.020** (đặt 3.000 cộng mẫu 20) và SXDEMO02 960; tải được tệp Excel | |
| A7 | SX_CV | DHSX00007 | Ô Pháp lý, *Nguyên liệu và bán thành phẩm*, Vật tư bao bì ghi *Giữ kết quả* | |
| A8 | SX_CV | DHSX00012, DHSX00013 | Ô *Cảnh báo*: đơn đầu *Lưu ý*, đơn sau *Trễ đơn*, bên dưới có số ngày chưa gửi | |
| A9 | SX_CV | DHSX00014 | Bảng *Sản phẩm*: *SL đặt* 6.000. Bấm link YCSX00017 ở ô *Từ yêu cầu*: dòng SXDEMO01 của yêu cầu cần 5.000. Ô *Kiểm tra NCC* ghi *Sai NCC* | |
| A10 | SX_CV | DHSX00028, bấm cây viết ở dòng 1 | Sáu lần nhập. Đặt 5.000, mẫu 20, đã sản xuất 4.574, có hóa đơn 3.000, đã nhận về 1.900 (nhận 2.000, trả lại 100). Lần 1 Lab đạt, lần 4 Lab không đạt. Ba số đã sản xuất, có hóa đơn, đã nhận về xem ở dải tổng dưới bảng *Nhập kho nhiều lần (6 lần)* (ô phía trên popup có tên khác: *SL NCC thực sản xuất*, *SL xuất HĐ NCC*, *SL đã nhận về*) | |
| A11 | SX_CV | DHSX00028, thẻ Nhập kho, nút *Danh sách nhận hàng* | Mở ra tab mới *Danh sách hàng hóa cần nhận*; cột *Tổng thành phẩm*: dòng 1 **2.654** (nhập thành phẩm 3.000 + 1.500, nhập dư 54, trừ nhận về 2.000, cộng trả hàng 100; không tính 20 gói mẫu); dòng 2 là 450 | |
| A12 | SX_QL | DHSX00027 | *Tạm ngưng*, dải ghi ai đặt tay và lý do, có nút *Trả về tự động* | |
| A13 | SX_CV2 | DHSX00033, thẻ *Công nợ nơi gia công* | Bảng *Khoản phải trả theo phiếu nhập* có ba khoản, trước thuế 600.000 / 10.000 / 30.000 đ, thuế 48.000 / 800 / 2.400 đ; ô *Thuế suất của nơi gia công* 8%; ô *Phải trả nơi gia công* **691.200 đ** (thuế suất lấy theo hồ sơ nơi gia công trên dev; nếu nơi đó ghi thuế 0 thì ra 640.000 đ) | |
| A14 | SX_CV2 | DHSX00034, thẻ *Công nợ nơi gia công* | 500 gói nhân 2.500 đ, cộng thuế 8%, phải trả **1.350.000 đ**; có yêu cầu thanh toán YCTT00199 còn nháp | |
| A15 | SX_CV | Màn Tiến độ sản xuất, gõ DHSX00028 vào ô tìm *Tìm mã ĐHSX, YCSX...* | Mỗi lần nhập một dòng; số khớp bài A10; xuất được Excel | |
| A16 | SX_KD | Danh sách Yêu cầu sản xuất, dòng YCSX00025, rồi mở ra | Cột *Đã nhận về* ở danh sách ghi **63%** (màn chi tiết chỉ ghi số từng dòng: 6.000/5.000 và 1.000/4.000). Cách tính: dòng một cần 5.000 nhận 6.000 tính 100%, dòng hai cần 4.000 nhận 1.000 là 25%, trung bình 62,5 | |
| A17 | SX_CV | DHSX00048 | *Đang duyệt 6/7*, chỉ còn Quản lý sản xuất | |
| A18 | SX_CV | DHSX00050, DHSX00051 | Bấm ngày 26/12: đơn đầu (đã 3 ngày) không báo, đơn sau (đã 5 ngày) *Lưu ý*. Bấm ngày 27/12: đơn đầu (đã 4 ngày) *Lưu ý*, đơn sau (đã 6 ngày) *Trễ đơn* | |
| A19 | SX_KD | YCSX00031 | Đơn 5.000 bị hủy khi đã nhận về 3.000: yêu cầu vẫn ghi nhận 3.000, bấm cây viết của dòng, ô *Còn chờ lên đơn* là **2.000** | |
| A20 | SX_KD | YCSX00032 | Đơn 1.000 đóng khi mới nhận 800: bấm cây viết của dòng, ô *Còn chờ lên đơn* là **200** | |
| A21 | SX_CV | DHSX00062, nút *Danh sách nhận hàng* | Chỉ có dòng SXDEMO03, cần nhận **300**; dòng SXDEMO01 đã nhận hết nên không in | |
| A22 | SX_CV2 | DHSX00058, thẻ *Công nợ nơi gia công* | Nơi gia công thuế 0% (ô thuế suất ghi *Không tính thuế*): ba khoản 3.000.000, 20.000, 60.000 đ, phải trả **3.080.000 đ**; nhận về và trả hàng không sinh khoản | |
| A23 | SX_CV2 | DHSX00081, thẻ *Công nợ nơi gia công* | Hai lần nhập chung số hóa đơn, đã đề nghị thanh toán. Lần nhập 1.000 đã bỏ nhưng khoản **1.080.000 đ** vẫn giữ (nền vàng, *giữ số*), đầu thẻ có câu nhắc | |

## 3. Phần B: đi trọn một luồng

Tạo chứng từ mới, không đụng dữ liệu mẫu. Công ty chọn DEGO Holding.

| Bước | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| B1 | SX_KD | Tạo yêu cầu: mã SXDEMO01, 10 thùng, chọn *Ngày yêu cầu sẵn kho*; bấm nút cây viết của dòng để ghi *Quy cách thùng* 100; để trống thương hiệu rồi *Gửi duyệt* | Ô *Thương hiệu* báo đỏ *Chọn thương hiệu*, chưa gửi (quên ngày thì ô ngày cũng báo đỏ) | |
| B2 | SX_KD | Điền đủ, *Gửi duyệt* | Chờ duyệt; số cần là 1.000 | |
| B3 | SX_TPKD | Trang cá nhân, *Việc cần làm*, mở yêu cầu, duyệt | Link mở đúng yêu cầu; duyệt xong thành *Đã duyệt, chờ lên đơn* | |
| B4 | SX_CV | Đơn hàng sản xuất, thẻ *Chờ lên đơn*, gõ số yêu cầu vừa tạo vào ô tìm (dòng mới có thể nằm ở trang 2), tick dòng đó, *Lên đơn (1 dòng)*, chọn nơi gia công, lưu | Số đặt điền sẵn 1.000; yêu cầu chuyển *Đang thực hiện* | |
| B5 | SX_CV | *Gửi duyệt* | Chỉ Pháp lý có việc | |
| B6 | SX_PL | Thẻ Lịch sử phê duyệt, ô Pháp lý, *Duyệt*: mở hộp thông tin Pháp lý, bấm *Lưu và duyệt*; còn ô trống thì bấm *Vẫn duyệt* | *Đang duyệt 1/7*; sáu bộ phận có việc cùng lúc | |
| B7 | SX_NL, SX_VT, SX_GV, SX_SC, SX_DL, SX_QL | Ghi vài ô rồi *Lưu và duyệt* | Còn ô trống thì hỏi *Vẫn duyệt?*. Không chọn ô *Trạng thái của bộ phận* thì máy nhắc *Còn dòng chưa ở trạng thái đạt của khối*, vẫn duyệt được; người cuối duyệt xong thành *Đủ duyệt 7/7* | |
| B8 | SX_CV | Ghi *Ngày gửi đơn NCC*, rồi *Ngày dự kiến NCC có hàng* | Trạng thái tự chuyển *Chưa có lịch SX*, rồi *Đã có lịch SX* | |
| B9 | SX_CV | Popup dòng: thêm *Nhập thành phẩm* 600, đóng popup, xác nhận | Hỏi một lần trước khi tạo phiếu kho; đã sản xuất 600; trạng thái đơn **vẫn** *Đã có lịch SX* (chỉ khi có hàng nhận về mới sang *Đang nhận hàng*, xem B10) | |
| B10 | SX_CV | Thêm *Nhận về kho* 400 | Đã nhận về 400; đơn sang *Đang nhận hàng*. Tồn kho công ty tăng 400 ngay: SX_CV không xem được tồn kho nên đổi sang KHO_QL, vào Kho, *Tồn kho*, gõ SXDEMO01, chọn *Theo kho*, xem dòng kho của công ty trước và sau khi bấm bước này | |
| B11 | SX_CV | Sửa lần nhập 600 thành 700 | Đã sản xuất 700; vẫn chỉ một lần nhập thành phẩm | |
| B12 | SX_CV | *Đóng đơn*, ghi lý do nhận thiếu | Hộp *Đóng đơn ... khi nhận thiếu*, ghi ô *Lý do đóng đơn*. Đơn *Hoàn thành*; **600** (1.000 trừ 400 đã nhận) quay lại *Chờ lên đơn*. Máy có thể báo thêm *Số đã sản xuất, có hóa đơn, đã nhận về chưa khớp nhau ở: SXDEMO01*: đó là nhắc bình thường vì ba số lệch nhau, không phải lỗi | |
| B13 | SX_CV | Thẻ *Chờ lên đơn*, *Bỏ phần còn lại*, ghi lý do | Yêu cầu thành *Hoàn thành* | |
| B14 | SX_CV | Bài này dùng đơn mẫu: mở DHSX00011, bấm cây viết ở dòng 1, thêm *Nhập thành phẩm* 5 lần, mỗi lần 10, rồi *Lưu*, *Xác nhận* | Từ 4 lần trở lên máy ghi sổ lần lượt: hộp hiện *Đang ghi sổ 1/5* chạy tới 5/5 rồi tự đóng, khoảng vài giây; đã sản xuất tăng 50. Đóng hộp giữa chừng thì không mất gì: mở lại dòng thấy *Còn ... lần nhập chờ ghi sổ*, bấm *Ghi sổ tiếp* | |

## 4. Phần C: thử quyền

| Bài | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| C1 | SX_KD2 (phòng B) | Mở danh sách yêu cầu | Không có yêu cầu nào của phòng A, ví dụ YCSX00008 | |
| C2 | SX_KD | Nhìn menu Sản xuất | Không có mục *Đơn hàng sản xuất* | |
| C3 | SX_NONE | Màn chọn phân hệ | Ô *Sản xuất* mờ, không vào được nên không có ba màn này | |
| C4 | SX_CV | Mở DHSX00033 | Không thấy ô và cột đơn giá; thẻ *Lịch sử thao tác* chỉ ghi *Sửa đơn giá gia công (không đủ quyền xem số tiền)*. Mở bằng SX_CV2 thì thấy đủ | |
| C5 | SX_CV | Mở *Đổi trạng thái* của một đơn | Không chọn được *Hủy đơn*; SX_QL thì chọn được | |
| C6 | SX_TPKD, rồi SX_TPKD2 | Trang cá nhân, *Việc cần làm* | YCSX00024 của phòng B chỉ hiện ở SX_TPKD2, không hiện ở SX_TPKD | |
| C7 | SX_KD2, rồi SX_TPKD2 | SX_KD2 mở YCSX00014 (đang ghi *Chưa có người duyệt*), bấm *Rút lại*, ghi lý do, rồi *Gửi duyệt* lại | Rút xong về nháp; gửi lại thì SX_TPKD2 có việc chờ duyệt | |
| C8 | SX_KD3 (cùng phòng với SX_KD) | Mở YCSX00047 | Thấy yêu cầu nháp của SX_KD nhưng không có nút *Sửa* | |
| C9 | SX_CV, rồi SX_CVC (công ty 2) | Tìm DHSX00082 | SX_CV không thấy; SX_CVC thấy | |

### Nhân bản (thêm ngày 28/12)

| Bài | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| N1 | SX_KD | Mở một yêu cầu bất kỳ, *Nhân bản*, đồng ý | Mở yêu cầu nháp mới, đủ dòng hàng và số lượng; ngày yêu cầu sẵn kho để trống, ghi *Chưa nhập*; các số đã lên đơn, đã nhận về là 0 | |
| N2 | SX_CV | Mở một đơn bất kỳ, *Nhân bản* | Mở đơn nháp mới, giữ nơi gia công, số đặt, số mẫu; ghi *Không từ yêu cầu*; không có kết quả duyệt, ngày gửi, lần nhập, công nợ; ô đơn giá trống (SX_CV2 thì chép đơn giá) | |
| N3 | SX_CV | Sửa đơn nháp vừa tạo, *Nhân bản dòng* | Dòng mới nằm ngay dưới, có nhắc *Số đặt chép từ dòng trên, kiểm lại*; đổi mã, sửa số, Lưu | |
| N4 | SX_KD | Danh sách yêu cầu, bật *Nhân bản* ở đầu trang | Mỗi dòng hiện nút, bấm thì hỏi *Nhân bản yêu cầu* | |

## 5. Phần D: thanh toán cho nơi gia công

Làm sau Phần A, vì các bước này đổi số ở thẻ Công nợ của DHSX00033. Trước khi làm: đăng xuất rồi đăng nhập lại SX_CV và SX_QL, trình duyệt còn nhớ quyền cũ.

| Bước | Tài khoản | Làm | Phải thấy | Đạt |
|---|---|---|---|---|
| D1 | SX_CV | Phân hệ *Tài chính*, *Công nợ phải trả* | Chỉ có khoản loại *Gia công*, không có công nợ mua hàng, ô tổng cũng không gồm nợ mua hàng | |
| D2 | SX_CV | Tìm DHSX00033, tick khoản có số hóa đơn HD-DEMO-30, bấm *Tạo đề nghị thanh toán* | Phiếu điền sẵn nơi gia công, loại Gia công, số tiền **648.000 đ**. Hai khoản hàng mẫu và hàng dư chưa có số hóa đơn nên không tick được | |
| D3 | SX_CV | *Tạo phiếu*, rồi *Gửi duyệt* | Phiếu *Chờ duyệt* | |
| D4 | SX_QL | Mở phiếu, *Duyệt* | *Đã duyệt* | |
| D5 | SX_QL | Mở DHSX00033, thẻ *Công nợ nơi gia công* | *Đã đề nghị thanh toán* **648.000 đ**; phiếu nằm trong bảng yêu cầu thanh toán; khoản đó không mời lập lần hai | |

Số hóa đơn phải ghi ở lần nhập của đơn. Gõ số hóa đơn trong phiếu thanh toán thì không chép ngược về đơn.

## 6. Chưa thử được, đừng tính là lỗi

- **SX_CV không thấy thẻ Công nợ có số tiền trên đơn**, chỉ có câu chỉ sang phân hệ Tài chính: chủ dự án chốt ngày 28/12 là chưa cần.
- **Ô *Tổng nợ NCC*** ở màn Công nợ phải trả của SX_CV gộp nợ gia công của mọi công ty. Không gồm nợ mua hàng.
- **DHSX00059** là bản hỏng cũ, bỏ qua; ca giữ số xem bài A23.
- **DHSX00030** (đóng đơn nhận thiếu) không thấy phần thiếu quay lại, vì dòng yêu cầu bị đơn mẫu khác đặt chồng. Xem bài A20 thay cho ca này.
- **Lần nhập ghi sổ lỗi:** dev chưa có ca này.

## 7. Báo lỗi thế nào

Gửi A1 ba thứ: mã bài (ví dụ A10), số chứng từ, và màn đang ra gì. Kèm ảnh chụp thì càng nhanh.
