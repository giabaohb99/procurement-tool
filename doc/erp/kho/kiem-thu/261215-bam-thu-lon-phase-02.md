# Bấm thử lớn phase-02: chuyển hai bước, chuyển hủy, in, duyệt phiếu kho (bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 15/12/2026 | agent điều phối (A1) | Hiệu lực: chạy đủ 11/11 mục, 11 đạt; 10 lỗi tìm được đã sửa và soát lại (mục 3); còn dọn dữ liệu thử (mục 4) | bao-CR-810 |

Chạy sau khi phần duyệt vá xong lượt rà ([ra-ma-duyet-phieu-kho.md](../plans/261212-mo-hinh-kho-va-man-chi-tiet/reports/ra-ma-duyet-phieu-kho.md)).
Thước đo: [phase-02](../plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md) mục 6, 8, 11, 12, 13 và
hướng dẫn [06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md](../chuc-nang/06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md). Chỉ thao tác trên
giao diện `http://localhost:8083`, cơ sở dữ liệu local. Không đụng dev, prod; không sửa mã; không xóa dữ liệu.

Câu hỏi cần trả lời: ba người thật sự khác nhau (người lập, thủ kho kho đến, người duyệt) làm trọn một vòng chuyển, hủy, in, duyệt
trên màn có ra đúng tồn, đúng chuông, đúng bản in, đúng phiên duyệt không; những chỗ các lượt trước chỉ kiểm được bằng bài kiểm (cần
tài khoản thứ hai) có đúng trên màn không.

## Mục lục

1. [Dữ liệu dựng](#1-dữ-liệu-dựng)
2. [Kịch bản](#2-kịch-bản)
3. [Kết quả](#3-kết-quả)
4. [Dữ liệu thử cần dọn](#4-dữ-liệu-thử-cần-dọn)

## 1. Dữ liệu dựng

- **Tài khoản:** quản trị local (người lập); `TEST_THUKHO_1512` (thủ kho, mật khẩu ở tệp ngoài repo); `DEMO_MANAGER` (tài khoản
  demo, người duyệt bước *TT1512D Ke toan kho*).
- **Gán thêm trên màn (ghi lại để dọn):** gán `TEST_THUKHO_1512` làm thủ kho *Kho Lab Dego*; vai thử của tài khoản này bật
  `stock_doc.approve` (nhận hàng) và `stock_doc.cancel` (hủy phiếu người khác lập).
- **Có sẵn từ lượt trước:** công tắc duyệt *Phiếu kho* bật; luồng 7 *TT1512D thu duyet phieu kho* (kho đi Kho Lab Dego, Dego Cần
  Thơ); phiên 20972 (chuyến PC20173) và 20973 (PC20176) chờ *Trưởng bộ phận (Demo)*; PN20175 nhập khác đã xác nhận.

## 2. Kịch bản

| Mã | Ai | Làm gì | Mong đợi |
|---|---|---|---|
| L1 | Người lập | Lập phiếu gửi nhỏ Dego Cần Thơ › Bao bì sang Kho Lab Dego, xác nhận xuất (Thực xuất nhỏ hơn số trên phiếu) | Tồn kho đi giảm đúng Thực xuất; hàng vào Đang vận chuyển; bản in hai tờ có *Bản đi đường* |
| L2 | Thủ kho | Mở chuông | Có chuông *Có hàng đang đến* cho phiếu L1; bấm mở thẳng phiếu |
| L3 | Thủ kho | Nhận một phần (một ít vào Lỗi), để sau phần còn lại; rồi nhận nốt, một ít ghi hao hụt | Tồn Lab đúng từng kho con; Đang vận chuyển về 0; phiên duyệt mở trên phiếu gửi khi chuyến xong |
| L4 | DEMO_MANAGER | Duyệt phiên 20972 (chuyến PC20173) | Thẻ lịch sử ghi đã duyệt; bản in mẫu 6 / 3 có tên ở ô duyệt |
| L5 | DEMO_MANAGER | Từ chối phiên 20973 (PC20176) | Phiếu không đổi; chuông tới người lập và người hủy được phiếu, KHÔNG tới thủ kho không hủy được |
| L6 | DEMO_MANAGER | Bấm *Trả lại* (nếu thấy nút) | Không có nút; gọi thẳng thì máy chủ chặn |
| L7 | Thủ kho | Hủy phiếu nhận PC20177 (chuyến PC20173 mở lại) | Phiên đã duyệt giữ nguyên, khối review báo dữ liệu đổi sau khi duyệt; tồn trả về Đang vận chuyển |
| L8 | Quản lý kho | Hủy phiếu nhập do thủ kho lập (sửa sau lượt 1: thủ kho không hủy được phiếu tay, xem kết quả) | Phiếu hủy lập được; in mẫu 8 phiếu hủy số mang dấu âm; in phiếu gốc có khung *ĐÃ HỦY* |
| L9 | Người lập | Lập phiếu nhập mua ở màn Nhận hàng (ĐMH có sẵn, số nhỏ), rồi hủy lần nhận ở màn Nhận hàng | Phiếu kho tự sinh mở phiên (luồng khớp); hủy lần nhận thì phiên đóng, kế toán hết việc chờ (lỗi C1 của lượt rà) |
| L10 | Người lập | Chuyển hủy nhanh ở màn Tồn kho từ Lab › Lỗi (số nhỏ) rồi xác nhận | Hàng vào kho con Hủy; không chuyển ra được (luật 35) |
| L11 | Thủ kho | Mở phiếu gửi của chuyến người khác, kho mình không liên quan | Không thấy nút Nhận hàng (403 nếu gọi thẳng) |

## 3. Kết quả

Lượt 1 chạy tối 15/12/2026 (17:30 đến 18:00), trước khi phần sửa duyệt của lượt rà được đẩy. Lượt 2 (18:00 đến 18:15) chạy L4, L5,
L6, L7, L9 sau khi bản sửa duyệt 318c8bb72 được người rà độc lập nhận.

| Mã | Kết quả | Ghi chú |
|---|---|---|
| L1 | Đạt | PC20178: 10 cái BAO0014, Thực xuất 8; tồn Dego Cần Thơ › Bao bì 820 thành 812; bản in hai tờ có dòng *Bản đi đường* |
| L2 | Đạt | Thủ kho có chuông *Có hàng đang tới Kho Lab Dego: PC20178*; bấm mở thẳng phiếu |
| L3 | Đạt | Lần 1: PC20179 (5 vào Bao bì), PC20180 (1 vào Lỗi), còn 2 đang đi. Lần 2: PC20181 (1 vào Bao bì), PX20182 (hao hụt 1). Chuyến đủ, phiên duyệt tự mở trên PC20178 |
| L4 | Đạt, sửa dữ liệu dựng | Lần đầu DEMO_MANAGER mở phiếu bị 403 vì chưa có `stock_doc.read`. Đúng thiết kế phase-02 mục 12.6: người khai vào bước duyệt phải đọc được phiếu. Gán thêm vai *Kho sản xuất — Kế toán kho* (vai 107), đăng nhập lại (quyền ở trình duyệt chỉ nạp lúc đăng nhập). Hộp duyệt có ba lựa chọn: Duyệt, Từ chối, Ghi ý kiến. Duyệt PC20173: thẻ ghi *Đã duyệt hết các bước*; bản in có tên *Trưởng bộ phận (Demo)* kèm giờ ở ô *Trưởng bộ phận* |
| L5 | Đạt | Từ chối PC20176 kèm lý do: thẻ ghi *Từ chối*, phiếu giữ nguyên *Đã xác nhận*. Chỉ một chuông *Phiếu kho PC20176 bị từ chối duyệt*, tới người lập; thủ kho Lab không nhận chuông |
| L6 | Đạt | Hộp duyệt không có lựa chọn *Trả lại* |
| L7 | Đạt, đổi người hủy | Quản trị hủy PC20177 (lý do như L8: thủ kho không hủy phiếu người khác lập), sinh PC20188. Chuyến PC20173 về *Đang vận chuyển*, có lại nút *Nhận hàng*; khối duyệt ghi *Dữ liệu phiếu đã đổi sau khi duyệt*, phiên vẫn *Đã duyệt* |
| L8 | Đạt, đổi người hủy | Kịch bản ghi sai: vai *của mình* chỉ hủy được phiếu mình lập, mà công tắc 4 mắt lại bắt người hủy khác người lập, nên thủ kho không hủy được phiếu tay nào (đúng HDSD: nhờ quản lý kho). Thử lại: thủ kho lập và xác nhận PN20186, quản trị hủy, sinh PN20187. Bản in PN20187 (mẫu 8) số lượng -2; bản in PN20186 có khung *ĐÃ HỦY* |
| L9 | Đạt | PO00041, nhận vào Dego Cần Thơ › Bao bì: sinh PN20189, phiên duyệt tự mở. Hủy PN20189 (sinh PN20190): phiên thành *Đã rút* kèm lý do; ĐMH về *Đã nhận 0*. Số nhận gõ nhầm 20.003 (ô có sẵn 2.000, gõ nối thêm) chỉ bị cảnh báo vượt số đặt, đúng luật cảnh báo không chặn |
| L10 | Đạt | Thủ kho chọn dòng Lab › Lỗi ở màn Tồn kho, lập PC20183 (1 cái sang Hủy); tự xác nhận bị chặn đúng luật 4 mắt, quản trị xác nhận được, phiên duyệt mở. PC20184 (Hủy sang Lỗi) bị chặn đúng câu *Hàng ở kho con Hủy chỉ ra bằng phiếu xuất hủy* |
| L11 | Đạt | Thủ kho Lab mở PC20185 (chuyến Dego Cần Thơ sang Kho B18): *Không tìm thấy phiếu kho*. Ô chọn kho của thủ kho chỉ có bảy kho con của Kho Lab Dego |

Lỗi tìm được (đã giao):

| Mã | Mức | Lỗi | Giao |
|---|---|---|---|
| B1 | Vừa | Nút *Hủy phiếu* hiện cho chính người lập dù máy chủ sẽ chặn vì luật 4 mắt (`can_cancel` chưa xét luật đó) | Agent 2 |
| B2 | Vừa | Hộp xác nhận ghi *Không có quyền xem tồn kho này* mỗi khi lần xác nhận bị trả 400, kể cả với quản trị | Agent 3 |
| B3 | Vừa | Phiếu mới bấm *Lưu và xác nhận*: xác nhận bị trả 400 nhưng không hiện lỗi nào | Agent 3 |
| B4 | Nhẹ | Sau xác nhận, ô *Kho đến* chỉ hiện tên kho con, mất tên kho cha | Agent 3 |
| B5 | Nhẹ | Hộp xác nhận cột *SL yêu cầu* lấy số của ô *Số thực*, khác cột *Số yêu cầu* trên bảng dòng | Agent 3 |
| B6 | Nhẹ | Hai công ty cùng tên *CÔNG TY TNHH DEGO HOLDING*; chọn nhầm là báo tồn 0 | Agent 3 |
| B7 | Nhẹ | Bản in phiếu hủy in Thành tiền *-0* khi đơn giá 0 | Agent 5 |
| B8 | Nhẹ | Sau *Hủy phiếu*, thẻ *Lịch sử phê duyệt* vẫn hiện *Đang chạy* tới khi tải lại trang (máy chủ đã rút phiên) | Agent 3 |
| B9 | Vừa | Hộp *Ghi lần nhận* ở màn Nhận hàng theo ĐMH cho chọn kho *Đang vận chuyển › Hàng đang đi đường*; danh sách kho chưa xếp | Agent 2 (máy chủ), Agent 3 (ô chọn) |
| B10 | Nhẹ | Bản sửa F5: hai công ty trùng cả tên ngắn (*DEGO Holding*) nên nhãn vẫn giống nhau; phải dùng mã công ty | Agent 3 |

Tình trạng sửa lúc 19:00, mọi lỗi đã đóng:

| Mã | Commit | Soát lại |
|---|---|---|
| B1 | e3e4030c6 | Trên màn: phiếu tay do chính mình lập không còn nút *Hủy phiếu* |
| B2, B3, B5 | 97e0a5af6 | Bài kiểm của Agent 3 (chưa bấm lại trên màn) |
| B4 | 97e0a5af6 | Trên màn: *Kho đến* ghi *Kho Lab Dego › Bao bì* |
| B6, B10 | 97e0a5af6, d5f19e0cc | Trên màn: hai lựa chọn kèm mã *(DEGO)* và *(DEGO HOLDING)* |
| B7 | bbf2e2c37 | Trên màn: bản in PN20187 in 0, không còn -0 |
| B8 | ab1aedac6 | Bài kiểm của Agent 3 |
| B9 | a6813a6c7, 72111c539, eb244b17e, a44d13717 (máy chủ); 523114ac4, 712feba4c (ô chọn) | Trên màn: ô *Kho nhận* có Kho cảng, không có Đang vận chuyển, Hủy, Kho tổng. Máy chủ chặn Kho tổng, Đang vận chuyển, kho con Giữ hộ, Hủy, kể cả lối đồng bộ ĐMH sang kho; dòng phần còn lại (giảm số nhận) vẫn trừ ra được. Rà độc lập nhận eb244b17e, 41/41 bài kiểm |

Kho cảng nhận được hàng theo ĐMH (hàng nhập khẩu nhận ở cảng, tệp 01 dòng 238); A1 quyết theo thiết kế, sửa lại bản đầu của B9.

Lượt rà độc lập phần duyệt: nhận 318c8bb72; nhận năm commit vá sau đó (a6813a6c7, 4e870c566 *start-review* gác bằng quyền đọc,
b49f5c85c người nhận chuyến gửi lại được, fcce055fb Web Push chỉ đẩy khi giao dịch gốc commit, 72111c539), 39/39 bài kiểm đạt. Giới hạn
đã biết: tin Web Push hẹn bên trong một SAVEPOINT mà SAVEPOINT đó cuộn thì vẫn được đẩy; hiện không nơi nào hẹn tin như vậy.

## 4. Dữ liệu thử cần dọn

Đã có từ các lượt trước: PC20171, PC20172 (nháp), PC20173, PC20176, PC20177, PX20174, PN20175; luồng duyệt 7; công tắc duyệt *Phiếu
kho* đang bật; phiên 20971, 20972, 20973.

Lượt này thêm: PC20178 (chuyến) và PC20179, PC20180, PC20181, PX20182; PC20183 (vào Hủy); PC20184 (nháp, bị chặn); PC20185 (chuyến
sang Kho B18, còn đang đi 1 cái); PN20186 và phiếu hủy PN20187; phiên duyệt của PC20178, PC20183; thủ kho gán số 7 (TEST_THUKHO_1512
ở Kho Lab Dego); vai 115 thêm `stock_doc.approve`, `stock_doc.cancel`.

Lượt 2 thêm: phiên của PC20173 đã duyệt, chuyến PC20173 mở lại (còn 90 cái đang đi đường, cần nhận nốt hoặc hủy); PC20188 (phiếu
hủy của PC20177); PN20189 và phiếu hủy PN20190, phiên của PN20189 đã rút; lần giao *Ngoài kế hoạch* rỗng ở PO00041; DEMO_MANAGER
được gán thêm vai 107 *Kho sản xuất — Kế toán kho*.
