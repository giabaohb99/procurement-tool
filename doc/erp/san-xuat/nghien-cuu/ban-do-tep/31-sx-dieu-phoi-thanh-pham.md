# SX - ĐIỀU PHỐI THÀNH PHẨM (tệp thật 08/12)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 09/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## Mục đích

- Màn hình ERP phải bám đúng các sheet báo cáo mà phòng Sản xuất đang dùng. Hiện chưa có chỗ nào thống kê đủ các báo cáo đó.
- Các tệp đang chạy thật nhận ngày 08/12 chưa được ghi vào bản đồ tệp.
- Vì vậy cần một danh mục, để khi thiết kế màn không sót báo cáo nào, và để nếu tệp gốc bị mất thì cấu trúc vẫn còn trong
  tài liệu. Trang này là một phần của bản đồ đó; danh mục báo cáo ở
  [`chuc-nang/04-danh-muc-bao-cao.md`](../../chuc-nang/04-danh-muc-bao-cao.md).

Nhóm: Tệp đang chạy thật (nhận 08/12/2026). Nguồn: tệp Google Sheets *SX - ĐIỀU PHỐI THÀNH PHẨM*, bản xuất .xlsx ngày 08/12/2026 (không nằm trong repo). [Về cây danh mục](README.md)

## Tệp này là gì

Tệp trung tâm của Điều phối thành phẩm: gom phiếu yêu cầu đặt thành phẩm từ bốn tệp thương hiệu (sheet **TỔNG PYC**), kiểm
pháp lý từng đơn (**PHÁP LÝ**), theo dõi đơn đang chạy (**ĐIỀU PHỐI**, 703 dòng) và đơn đã xong (**HOÀN THÀNH**, 2.814 dòng),
in phiếu gửi nơi gia công, phiếu duyệt giá, danh sách nhận hàng, và giữ một sổ nhập xuất thành phẩm nhỏ (sheet 2, 3, 3.1, 4).
Trong *13. LINK DRIVE* của tệp Quy trình sản xuất, tệp này ở trạng thái **Điều chỉnh** (bổ sung cột ngày có hàng cho Điều
phối VTBB và Điều phối NL/BTP, cột gắn link mockup).

So với bản đồ cũ: [26 BC ĐP THÀNH PHẨM](26-bc-dp-thanh-pham.md) và [27 Bản sao của ĐIỀU PHỐI THÀNH PHẨM NHẬP](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md)
là bản mẫu và bản nháp; tệp này là bản đang dùng.

## Cách đọc

- Mỗi sheet có: quy mô (số dòng có chữ, số cột có tiêu đề, cột cuối có dữ liệu, dòng tiêu đề, số ô công thức, số vùng ô chọn),
  khối cột (dòng nhãn phía trên dòng tiêu đề), nguồn IMPORTRANGE, sheet khác được tham chiếu, rồi bảng cột.
- **Loại** cột: **nhập** là người gõ; **chọn** là ô có danh sách chọn (ghi nguồn danh sách); **tính** là công thức (ghi công
  thức ô đầu; *Số mẫu công thức khác* là số kiểu công thức khác nhau trong cùng cột, lớn hơn 0 là cột bị gõ đè hoặc sửa tay
  từng đoạn). Cột vừa có công thức vừa có ô chọn thì ghi cả hai.
- Tên cột dạng *Khối > Tên* là tên ở dòng tiêu đề, kèm nhãn khối ở dòng trên.
- Mã tệp Google trong IMPORTRANGE đã đổi thành tên tệp (đối chiếu qua *13. LINK DRIVE*); mã không đối chiếu được ghi `<ID>`.
  Tên người đổi thành *(người)*, tên khách hàng thành *(khách hàng)*, địa chỉ, biển số xe, số gõ tay trong công thức đều bỏ.
- Công thức dài hơn 220 ký tự bị cắt, có dấu *...*.

## Điểm cần biết

- **ĐIỀU PHỐI có 112 cột có tiêu đề, dữ liệu tới cột DT (124).** Tài liệu [đơn hàng gia công bản 0.4](../31-don-hang-gia-cong-ban-0-4.md) §12
  ghi *265 cột* cho cả ĐIỀU PHỐI và HOÀN THÀNH; bản 08/12 có dữ liệu tới DT (124) ở ĐIỀU PHỐI và tới ID (238) ở HOÀN
  THÀNH. Có thể 265 là bề rộng lưới sheet, gồm cả cột trống.
- **Các khối của ĐIỀU PHỐI:** thông tin đơn (lấy từ drive quản lý sản xuất cũ), kế hoạch sản xuất, lịch nơi gia công, kế
  hoạch nhận hàng, kiểm duyệt, cấu thành bảo mật, thông tin gửi nơi gia công, BTP tồn kho, VTBB tồn kho, ghi chú, mã vật tư.
  Mười cột cảnh báo DF tới DO (duyệt VTBB, pháp lý, QLSX, giá vốn, gửi đơn, lịch sản xuất, sắp tới ngày có hàng, đóng hàng
  trễ, lấy hóa đơn, sự cố) **mới có tiêu đề, chưa có công thức và chưa có dữ liệu**: đây là phần phòng đang muốn mà chưa làm
  được trên Sheets.
- **Ô chọn ở BB, BH, BI, BJ của ĐIỀU PHỐI** dùng cùng danh sách *BTP Dego / BTP NCC / Chưa có thông tin* dù tiêu đề cột khác
  nhau (VTBB, ghi chú BTP, pháp lý, lùi date): có vẻ vùng ô chọn bị lệch khi chèn cột.
- **Nguồn IMPORTRANGE ở trạng thái Bỏ vẫn đang được gọi:** *VTBB - THEO DÕI VẬT TƯ 2025* (sheet Xuất hàng TP, lấy mã thùng ở
  DS NHẬN HÀNG), *DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI* (sheet DS GĐNK), *2.1.2 SX - LẬP LỆNH SẢN XUẤT*.
- **Mã tệp chưa đối chiếu được:** tệp có sheet *TỔNG* (nhiều cột, có thể là sheet tổng của Điều phối), tệp có sheet *LƯỢNG
  XUẤT ĐP T4/25*, *HOÀN THÀNH 2024 - 2025*, *HL 2 MÃ BBXN*, *12. DM CHỌN*, *DATA KIỂM SOÁT CHẤT LƯỢNG TP* (Lab), *LỊCH LÀM VIỆC DEGO*.
- Sheet **DEGO ORGANIC** có dòng chú *CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP*: phòng đã định gom lịch nhà máy riêng vào sổ
  nhập xuất tồn thành phẩm.

## Mục lục

| # | Sheet | Dòng có chữ | Cột có tiêu đề | Ô công thức | Vai trò |
|---|---|---|---|---|---|
| 1 | [DANH MỤC](#f31-s0) | 38 | 26 | 4 | Danh sách chọn cho cả tệp (quy cách, trạng thái, nơi gia công, thương hiệu, ĐVT) |
| 2 | [PHIẾU DUYỆT GIÁ (MỚI)](#f31-s1) | 48 | 4 | 32 | Phiếu in duyệt giá một đơn, bản mới |
| 3 | [KẾ HOẠCH DỰ TRÙ](#f31-s2) | 6 | 30 | 1 | Khung kế hoạch dự trù, gần như trống |
| 4 | [Bản sao của GỬI ĐƠN NCC](#f31-s3) | 26 | 28 | 199 | Bản sao phiếu đơn đặt hàng sản xuất gửi nơi gia công |
| 5 | [PHIẾU DUYỆT GIÁ](#f31-s4) | 45 | 4 | 31 | Phiếu in duyệt giá một đơn, bản cũ |
| 6 | [GỬI ĐƠN NCC](#f31-s5) | 26 | 27 | 199 | Phiếu in đơn đặt hàng sản xuất gửi nơi gia công |
| 7 | [TỔNG PYC](#f31-s6) | 3.137 | 46 | 21.229 | Gom phiếu yêu cầu đặt thành phẩm của các thương hiệu |
| 8 | [PHÁP LÝ](#f31-s7) | 6.372 | 57 | 44.491 | Duyệt pháp lý và lùi date từng đơn |
| 9 | [ĐIỀU PHỐI](#f31-s8) | 703 | 112 | 2.477 | Bảng điều phối đơn đang chạy: kế hoạch, nhận hàng, duyệt, BTP, VTBB |
| 10 | [Các đơn vướn tại HL 04.12.26](#f31-s9) | 5 | 25 | 0 | Đơn vướng sự cố tại một nơi gia công (ngày 04/12) |
| 11 | [PHÁP LÝ SẢN PHẨM](#f31-s10) | 421 | 55 | 9.305 | Kéo sổ pháp lý sản phẩm từ tệp Pháp lý sản phẩm (chung) |
| 12 | [HOÀN THÀNH](#f31-s11) | 2.814 | 100 | 15.740 | Đơn đã xong, chuyển từ ĐIỀU PHỐI |
| 13 | [DS NHẬN HÀNG](#f31-s12) | 188 | 22 | 1.484 | Danh sách nhận hàng theo chuyến xe (phiếu in) |
| 14 | [BÁO CÁO KHO](#f31-s13) | 508 | 21 | 8.020 | Báo cáo trạng thái và sẵn kho từng đơn, lấy từ ĐIỀU PHỐI |
| 15 | [Trang tính211](#f31-s14) | 0 | 0 | 0 | Trống |
| 16 | [Trang tính208](#f31-s15) | 0 | 0 | 0 | Trống |
| 17 | [GỬI ĐƠN NCC - YAMATO](#f31-s16) | 21 | 15 | 76 | Phiếu đơn đặt hàng riêng cho một nơi gia công |
| 18 | [6.1 CẤU THÀNH THUẾ TỪNG NCC](#f31-s17) | 4 | 6 | 0 | Ghi chú cấu thành thuế theo nơi gia công |
| 19 | [Trang tính204](#f31-s18) | 1 | 1 | 1 | Một công thức kéo sheet 6.1 Xuất kho theo đơn hàng ĐP từ tệp 3. XNT NL, BTP |
| 20 | [BDM TP](#f31-s19) | 27 | 7 | 59 | Phiếu in bảng định mức thành phẩm của một đơn |
| 21 | [Bản sao của DS NHẬN HÀNG](#f31-s20) | 19 | 18 | 216 | Bản sao danh sách nhận hàng |
| 22 | [DS GĐNK](#f31-s21) | 3 | 25 | 1 | Kéo phiếu đề nghị nhập kho từ tệp cập nhật giá vốn (tệp đã Bỏ) |
| 23 | [ngưng đơn](#f31-s22) | 15 | 96 | 195 | Đơn tạm ngưng, cùng khung ĐIỀU PHỐI |
| 24 | [Trang tính197](#f31-s23) | 31 | 22 | 0 | Nháp |
| 25 | [CTHUC BASEL](#f31-s24) | 334 | 10 | 283 | Công thức theo một nơi gia công |
| 26 | [Trang tính196](#f31-s25) | 11 | 9 | 0 | Nháp |
| 27 | [DEGO ORGANIC](#f31-s26) | 926 | 23 | 13.556 | Lịch nhận đơn của nhà máy riêng; ghi chú cần gom vào sổ XNT thành phẩm |
| 28 | [Dữ liệu đơn hàng chưa sẵn kho v](#f31-s27) | 506 | 40 | 1.546 | Đơn chưa sẵn kho, chưa lấy hóa đơn; lấy từ TỔNG PYC |
| 29 | [Sự cố phát sinh](#f31-s28) | 1 | 0 | 0 | Một ô, chưa dùng |
| 30 | [CTHUC AN NÔNG](#f31-s29) | 3 | 10 | 1 | Công thức theo một nơi gia công, gần trống |
| 31 | [Bản sao của ĐIỀU PHỐI](#f31-s30) | 1.001 | 124 | 2.289 | Bản sao cũ của ĐIỀU PHỐI |
| 32 | [DATA LAB KIỂM TP](#f31-s31) | 754 | 22 | 7.242 | Kéo dữ liệu kiểm chất lượng thành phẩm của Lab |
| 33 | [3. NXC THỰC TẾ](#f31-s32) | 998 | 20 | 1.116 | Sổ nhập, xuất, chuyển thành phẩm thực tế |
| 34 | [3.1 PHIẾU NXC](#f31-s33) | 24 | 9 | 18 | Phiếu in nhập, xuất, chuyển thành phẩm |
| 35 | [2. ĐẦU KỲ](#f31-s34) | 3 | 13 | 0 | Tồn đầu kỳ thành phẩm |
| 36 | [4. TỒN KHO THỰC TẾ](#f31-s35) | 21 | 12 | 169 | Báo cáo tồn thành phẩm theo ngày, chọn kho |
| 37 | [PHIẾU QL ĐƠN HÀNG](#f31-s36) | 25 | 4 | 0 | Mẫu phiếu quản lý một đơn (yêu cầu, trạng thái, điều chỉnh) |
| 38 | [LỊCH LÀM VIỆC DEGO](#f31-s37) | 3 | 11 | 2 | Kéo lịch làm việc từ tệp khác |
| 39 | [1.2 LỊCH PHỐI BTP NMNB](#f31-s38) | 1 | 1 | 1 | Một công thức kéo lịch phối BTP của nhà máy nội bộ |
| 40 | [ĐỊNH MỨC VTBB](#f31-s39) | 3.729 | 27 | 6.881 | Định mức vật tư bao bì theo mã thành phẩm |
| 41 | [NHÃN MÁC](#f31-s40) | 8.031 | 3 | 8.089 | Kéo DANH SÁCH TỔNG từ tệp Quản lý nhãn mác |
| 42 | [ĐỊNH MỨC VTBB 2](#f31-s41) | 3 | 11 | 1 | Khung định mức thứ hai, gần trống |
| 43 | [DANH MỤC BTP RUỘT](#f31-s42) | 2.109 | 18 | 0 | Danh mục BTP ruột (không công thức) |
| 44 | [5. LỊCH NGHỈ NCC](#f31-s43) | 63 | 8 | 0 | Lịch nghỉ lễ, Tết của từng nơi gia công |
| 45 | [Lưu Ý Pháp Lý](#f31-s44) | 0 | 0 | 0 | Trống |

<a id="f31-s0"></a>

## DANH MỤC

- **Quy mô:** 38 dòng có chữ, 26 cột có chữ (tới cột CA); dòng tiêu đề cột: 3. Ô công thức: 4. Vùng ô chọn: 0.
- **Loại cột:** 25 nhập, 1 ghi là tính, chưa có công thức.
- **Nguồn IMPORTRANGE:** `<ID>` › 12. DM CHỌN (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** CHỌN.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.
- **Các danh sách:** Quy cách thành phẩm; Trạng thái đơn hàng; Định nghĩa; Drive; Nội dung; Trạng thái VTBB; Giải Thích từ ngữ; NCC; Trạng thái duyệt; Thương hiệu; Trạng thái; MÁY ĐÓNG GÓI DẠNG LỎNG MỚI MUA CÓ THỂ ĐÓNG KÍCH THƯỚC NÀY; BTP; TRẠNG THÁI NVL; CÁCH CẬP NHẬT ĐƠN ĐẶT HÀNG KINH DOANH.

<a id="f31-s1"></a>

## PHIẾU DUYỆT GIÁ (MỚI)

- **Quy mô:** 48 dòng có chữ, 4 cột có chữ (tới cột F); dòng tiêu đề cột: 10. Ô công thức: 32. Vùng ô chọn: 1.
- **Loại cột:** 2 nhập, 1 chọn, 1 tính.
- **Khối cột:** A–D *Ngày yêu cầu:*; E–F *Đơn đặt hàng:*.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ SẢN PHẨM, ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Đầu mục kiểm duyệt | chọn | chọn trong danh sách pháp nhân (6 giá trị) |  |
| D | Nhân sự phụ trách | nhập |  |  |
| E | Thông tin | tính | `=index('ĐIỀU PHỐI'!$K:$K,match($F5,'ĐIỀU PHỐI'!$C:$C,0))` | 24 |

Ô tính phía trên bảng:

- `B5`: `=index('ĐIỀU PHỐI'!$D:$D,match($F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `B6`: `=index('ĐIỀU PHỐI'!$G:$G,match(F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `F6`: `=index('ĐIỀU PHỐI'!$F:$F,match($F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `B7`: `=index('ĐIỀU PHỐI'!$H:$H,match($F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `F7`: `=index('ĐIỀU PHỐI'!$I:$I,match($F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `B8`: `=index('ĐIỀU PHỐI'!$J:$J,match($F5,'ĐIỀU PHỐI'!$C:$C,0))`
- `F8`: `=_xlfn.XLOOKUP(B8, 'PHÁP LÝ SẢN PHẨM'!C:C, 'PHÁP LÝ SẢN PHẨM'!D:D, "Không tìm thấy", 0)`

<a id="f31-s2"></a>

## KẾ HOẠCH DỰ TRÙ

- **Quy mô:** 6 dòng có chữ, 30 cột có chữ (tới cột AE); dòng tiêu đề cột: 2. Ô công thức: 1. Vùng ô chọn: 2.
- **Loại cột:** 28 nhập, 2 chọn.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Ngày dự trù | nhập |  |  |
| C | Mã dự trù | nhập |  |  |
| D | Thương hiệu | nhập |  |  |
| E | Mã hàng | nhập |  |  |
| F | Tên hàng | nhập |  |  |
| G | Mã ruột/ thông tin ruột | nhập |  |  |
| H | Nhóm cần dự trù | chọn | chọn từ vùng `'DANH MỤC'!$AV$3:$AV$12` |  |
| I | Hình ảnh NVL (nếu chưa khai báo mã hàng thành phẩm) | nhập |  |  |
| J | Chi tiết, thông số, màu sắc, thông tin khác | nhập |  |  |
| K | DVT | chọn | chọn từ vùng `'DANH MỤC'!$AR$3:$AR$18` |  |
| L | Số lượng | nhập | ô gõ phép tính số (không chép số) |  |
| M | Ngày cần | nhập |  |  |
| N | Ngày dự kiến ra hết dự trù | nhập |  |  |
| O | Kho nhận (nếu có) | nhập |  |  |
| P | Giá đề xuất (nếu có) | nhập |  |  |
| Q | Thông tin khác | nhập |  |  |
| S | Mã NVL, VTBB dự trù | nhập |  |  |
| T | Tên NVL, VTBB dự trù | nhập |  |  |
| U | Nhân sự phụ trách | nhập |  |  |
| V | Tiến độ | nhập |  |  |
| W | Chi tiết tiến độ | nhập |  |  |
| X | Ngày dự về kho | nhập |  |  |
| Y | Số lượng thực mua | nhập |  |  |
| Z | Số lượng đã nhận | nhập |  |  |
| AA | Số lượng còn lại | nhập |  |  |
| AB | Giá | nhập |  |  |
| AC | Chính sách khác | nhập |  |  |
| AD | SL thực đã sản xuất | nhập |  |  |
| AE | SL còn phải sản xuất theo kế hoạch | nhập |  |  |

<a id="f31-s3"></a>

## Bản sao của GỬI ĐƠN NCC

- **Quy mô:** 26 dòng có chữ, 28 cột có chữ (tới cột AC); dòng tiêu đề cột: 3. Ô công thức: 199. Vùng ô chọn: 0.
- **Loại cột:** 19 nhập, 9 tính.
- **Lấy từ sheet khác trong tệp:** ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Đơn đặt hàng | nhập |  |  |
| B | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > STT | tính | `=IF(C4="","",SUBTOTAL(3,$C$4:C4))` |  |
| C | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Mã | tính | `=index('ĐIỀU PHỐI'!$G:$H,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| D | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Tên sản phẩm | nhập |  |  |
| E | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Pháp lý | tính | `=index('ĐIỀU PHỐI'!$J:$Q,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` | 1 |
| F | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > CÔNG THỨC | nhập |  |  |
| G | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > MÀU BTP | nhập |  |  |
| H | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > ĐVT | nhập |  |  |
| I | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Quy cách / thùng | nhập |  |  |
| J | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > SL thùng | nhập |  |  |
| K | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > SL TP | nhập |  |  |
| L | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| M | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > SL TP (gồm mẫu) | tính | `=K4+AB4` |  |
| N | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Ghi chú gửi ncc | tính | `=index('ĐIỀU PHỐI'!$BP:$BP,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| O | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > YC xuất mẫu | nhập |  |  |
| P | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > YC xuất mẫu | tính | `=index('ĐIỀU PHỐI'!$BQ:$BX,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| Q | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Cấu thành gửi NCC | nhập |  |  |
| R | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Thuế | nhập |  |  |
| S | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Chai/Xô/Can | nhập |  |  |
| T | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Nắp | nhập |  |  |
| U | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Nhãn/Túi | nhập |  |  |
| V | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > NDT | nhập |  |  |
| W | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Thùng | nhập |  |  |
| X | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | tính | `=index('ĐIỀU PHỐI'!$BM:$BN,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| Y | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Thuế | nhập |  |  |
| Z | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > ĐƠN VỊ TIẾP NHẬN HÓA ĐƠN | tính | `=index('ĐIỀU PHỐI'!$F:$F,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| AA | (không tên) | tính | `=B4&") "&A4&"-"&C4` |  |
| AC | ĐƠN ĐẶT HÀNG SẢN XUẤT ĐÃ GỬI AN NÔNG > Ghi chú VTBB | nhập |  |  |

<a id="f31-s4"></a>

## PHIẾU DUYỆT GIÁ

- **Quy mô:** 45 dòng có chữ, 4 cột có chữ (tới cột F); dòng tiêu đề cột: 9. Ô công thức: 31. Vùng ô chọn: 1.
- **Loại cột:** 2 nhập, 1 chọn, 1 tính.
- **Khối cột:** A–D *Ngày YC:*; E–F *Đơn đặt hàng:*.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ SẢN PHẨM, ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Đầu mục kiểm duyệt | chọn | chọn trong danh sách pháp nhân (6 giá trị) |  |
| D | Nhân sự phụ trách | nhập |  |  |
| E | Thông tin | tính | `=index('ĐIỀU PHỐI'!$K:$K,match($F4,'ĐIỀU PHỐI'!$C:$C,0))` | 23 |

Ô tính phía trên bảng:

- `B4`: `=index('ĐIỀU PHỐI'!$D:$D,match($F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `B5`: `=index('ĐIỀU PHỐI'!$G:$G,match(F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `F5`: `=index('ĐIỀU PHỐI'!$F:$F,match($F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `B6`: `=index('ĐIỀU PHỐI'!$H:$H,match($F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `F6`: `=index('ĐIỀU PHỐI'!$I:$I,match($F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `B7`: `=index('ĐIỀU PHỐI'!$J:$J,match($F4,'ĐIỀU PHỐI'!$C:$C,0))`
- `F7`: `=_xlfn.XLOOKUP(B7, 'PHÁP LÝ SẢN PHẨM'!C:C, 'PHÁP LÝ SẢN PHẨM'!D:D, "Không tìm thấy", 0)`

<a id="f31-s5"></a>

## GỬI ĐƠN NCC

- **Quy mô:** 26 dòng có chữ, 27 cột có chữ (tới cột AB); dòng tiêu đề cột: 3. Ô công thức: 199. Vùng ô chọn: 0.
- **Loại cột:** 18 nhập, 9 tính.
- **Lấy từ sheet khác trong tệp:** ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Đơn đặt hàng | nhập |  |  |
| B | ĐƠN ĐẶT HÀNG SẢN XUẤT > STT | tính | `=IF(C4="","",SUBTOTAL(3,$C$4:C4))` |  |
| C | ĐƠN ĐẶT HÀNG SẢN XUẤT > Mã | tính | `=index('ĐIỀU PHỐI'!$G:$H,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| D | ĐƠN ĐẶT HÀNG SẢN XUẤT > Tên sản phẩm | nhập |  |  |
| E | ĐƠN ĐẶT HÀNG SẢN XUẤT > Pháp lý | tính | `=index('ĐIỀU PHỐI'!$J:$Q,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` | 1 |
| F | ĐƠN ĐẶT HÀNG SẢN XUẤT > CÔNG THỨC | nhập |  |  |
| G | ĐƠN ĐẶT HÀNG SẢN XUẤT > MÀU BTP | nhập |  |  |
| H | ĐƠN ĐẶT HÀNG SẢN XUẤT > ĐVT | nhập |  |  |
| I | ĐƠN ĐẶT HÀNG SẢN XUẤT > Quy cách / thùng | nhập |  |  |
| J | ĐƠN ĐẶT HÀNG SẢN XUẤT > SL thùng | nhập |  |  |
| K | ĐƠN ĐẶT HÀNG SẢN XUẤT > SL TP | nhập |  |  |
| L | ĐƠN ĐẶT HÀNG SẢN XUẤT > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| M | ĐƠN ĐẶT HÀNG SẢN XUẤT > SL TP (gồm mẫu) | tính | `=K4+AB4` |  |
| N | ĐƠN ĐẶT HÀNG SẢN XUẤT > Ghi chú gửi ncc | tính | `=index('ĐIỀU PHỐI'!$BP:$BP,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| O | ĐƠN ĐẶT HÀNG SẢN XUẤT > YC xuất mẫu | nhập |  |  |
| P | ĐƠN ĐẶT HÀNG SẢN XUẤT > YC xuất mẫu | tính | `=index('ĐIỀU PHỐI'!$BQ:$BX,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| Q | ĐƠN ĐẶT HÀNG SẢN XUẤT > Cấu thành gửi NCC | nhập |  |  |
| R | ĐƠN ĐẶT HÀNG SẢN XUẤT > Thuế | nhập |  |  |
| S | ĐƠN ĐẶT HÀNG SẢN XUẤT > Chai/Xô/Can | nhập |  |  |
| T | ĐƠN ĐẶT HÀNG SẢN XUẤT > Nắp | nhập |  |  |
| U | ĐƠN ĐẶT HÀNG SẢN XUẤT > Nhãn/Túi | nhập |  |  |
| V | ĐƠN ĐẶT HÀNG SẢN XUẤT > NDT | nhập |  |  |
| W | ĐƠN ĐẶT HÀNG SẢN XUẤT > Thùng | nhập |  |  |
| X | ĐƠN ĐẶT HÀNG SẢN XUẤT > Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | tính | `=index('ĐIỀU PHỐI'!$BM:$BN,match($A4,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| Y | ĐƠN ĐẶT HÀNG SẢN XUẤT > Thuế | nhập |  |  |
| Z | ĐƠN ĐẶT HÀNG SẢN XUẤT > ĐƠN VỊ TIẾP NHẬN HÓA ĐƠN | tính | `=index('ĐIỀU PHỐI'!$F:$F,match($A7,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| AA | (không tên) | tính | `=B4&") "&A4&"-"&C4` |  |

Ô tính phía trên bảng:

- `E2`: `=IFERROR(INDEX('ĐIỀU PHỐI'!$B:$B,MATCH(A4,'ĐIỀU PHỐI'!$C:$C,0)),"")`
- `H2`: `=TODAY()`

<a id="f31-s6"></a>

## TỔNG PYC

- **Quy mô:** 3137 dòng có chữ, 46 cột có chữ (tới cột BB); dòng tiêu đề cột: 3. Ô công thức: 21229. Vùng ô chọn: 6.
- **Loại cột:** 31 tính, 14 nhập, 1 chọn.
- **Khối cột:** A *STT*; B *Thương hiệu*; C *Mã đơn đặt hàng (po) (ATP/ ITP/XTP theo thương hiệu + mmddyy + stt)*; D *Ngày yêu cầu*; E *Trạng thái kiểm duyệt nhãn Kinh doanh theo dõi*; F *Đơn vị phân phối*; G *Mã hàng Tạo danh mục*; H *Tên sp*; I *Phân loại*; J *Tên pháp lý*; K *Công thức Tạo danh mục*; L *Màu btp (Dạng + màu)*; M *ĐVT*; N *Quy cách thùng*; O *SLTP/Thùng*; P *Sl thành phẩm (gồm khuyến mãi)*; Q *Ngày yêu cầu sẵn kho NCC*; R *Số ngày sản xuất*; S *SL mẫu kinh doanh cần*; T *Yêu cầu khác*; U *Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT)*; V *NVL khách mang qua (ghi rõ chi tiết)*; W *Tồn kho*; X *Đã dự trù Nhãn mã yc*; Y *Đã dự trù BTP MÃ YC*; Z *Tên khách hàng*; AA *Giá bán khách hàng*; AB *Ngày dự kiến thu tiền*; AC *Dự kiến ngày ra hết hàng*; AD–AG *SL tồn*; AH–AV *BÁO CÁO THÀNH PHẨM*; AW–BB *THÔNG TIN KHÁCH HÀNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 17 cột, Nhập 5 cột, Bắc buộc (*)nhập 2 cột, Chọn 1 cột.
- **Lấy từ sheet khác trong tệp:** HOÀN THÀNH, ĐIỀU PHỐI.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, REF, TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C4="","",SUBTOTAL(3,$C$4:C4))` | 2 |
| B | DÁN TESX YC bắc bộc (*) > NCC đề xuất | tính | `=AF53`; chọn trong danh sách nơi gia công (11 giá trị) |  |
| C | DÁN TESX YC bắc bộc (*) > Mã đơn đặt hàng | nhập |  |  |
| D | DÁN TESX YC bắc bộc (*) > Ngày yêu cầu | nhập |  |  |
| E | DÁN TESX YC bắc bộc (*) > Trạng thái kiểm duyệt nhãn | nhập |  |  |
| F | DÁN TESX YC bắc bộc (*) > Thương hiệu | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$J:$J"` |  |
| G | DÁN TESX YC bắc bộc (*) > Mã hàng | nhập |  |  |
| H | DÁN TESX YC bắc bộc (*) > Tên hàng hoá | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 1 |
| I | DÁN TESX YC bắc bộc (*) > Phân loại | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$F:$F"` |  |
| J | DÁN TESX YC bắc bộc (*) > Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| K | DÁN TESX YC bắc bộc (*) > Công thức | chọn | chọn: Dòng V1, Dòng V2, Dòng V3, Dòng V4, Dòng V5, Dòng V6 |  |
| L | (không tên) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$H:$H"` |  |
| M | DÁN TESX YC bắc bộc (*) > ĐVT | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$o:$o"` |  |
| N | DÁN TESX YC bắc bộc (*) > Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | DÁN TESX YC bắc bộc (*) > SLTP/Thùng | tính | `=P4/N4` | 4 |
| P | DÁN TESX YC bắc bộc (*) > Sl thành phẩm (gồm khuyến mãi) | tính | `=O223*N223` | 12 |
| Q | DÁN TESX YC bắc bộc (*) > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | DÁN TESX YC bắc bộc (*) > SL mẫu kinh doanh cần | tính | `=if(Q4="","x",Q4-D4)` |  |
| S | DÁN TESX YC bắc bộc (*) > Yêu cầu khác | nhập |  |  |
| T | DÁN TESX YC bắc bộc (*) > Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất từ ngày lên đơn hàng | tính | `=if($G50="","",Q50-D50)` | 1 |
| W | Tồn kho | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | nhập |  |  |
| Y | Đã dự trù BTP MÃ YC | nhập |  |  |
| Z | Tên khách hàng | nhập |  |  |
| AA | Giá bán khách hàng | nhập | ô gõ phép tính số (không chép số) | 8 |
| AB | Ngày dự kiến thu tiền | tính | `=if($G4="","","30 ngày")` |  |
| AC | Dự kiến ngày ra hết hàng | tính | `=if($G15="","","30 ngày")` |  |
| AD | SL tồn | nhập |  |  |
| AF | NCC sản xuất thực tế | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!y:y"` | 2130 |
| AG | (không tên) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!Z:Z"` | 2112 |
| AH | Lệnh sx | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AF:$AF"` | 553 |
| AI | Tên btp (tên pháp lý + dòng + màu) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$BQ:$BQ"` | 553 |
| AJ | (không tên) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","LƯỢNG XUẤT ĐP T4/25!$B:$B"` | 553 |
| AK | Date | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$As:$As"` | 387 |
| AL | Số lô | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AR:$AR"` | 387 |
| AM | Phiếu xuất kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AT:$AT"` | 387 |
| AN | Sl đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AU:$AU"` | 387 |
| AO | Lịch sử nhận hàng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AV:$AV"` | 387 |
| AP | Tồn kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AM:$AM"` | 387 |
| AW | Thông tin khách hàng | tính | `=if(C4="","",CONCATENATE(Z4," - Giá bán ",AA4," - Ngày dự kiến thu tiền: ",AB4," - Dự kiến ngày ra hết hàng: ",AC4))` | 3 |
| AX | Thông tin tồn kho Dr.xanh | tính | `=if(AA4=0,"",CONCATENATE(AA4," - ngày ra hết tồn: ",text(AB4,"dd/mm/yy")))` | 1 |
| AY | Tháng/Năm | tính | `=MONTH(D:D)&"/"&year(D4)` | 2 |
| BA | Dòng công thức ĐP gửi NCC | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BP:BP,MATCH(C1051,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BP:BP,MATCH(C1051,'HOÀN THÀNH'!C:C,0)))` |  |
| BB | Ngày gửi đơn ncc | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!CT:CT,MATCH(C1051,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!CT:CT,MATCH(C1051,'HOÀN THÀNH'!C:C,0)))` |  |

Ô tính phía trên bảng:

- `AJ3`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","LƯỢNG XUẤT ĐP T4/25!$B:$B"`

<a id="f31-s7"></a>

## PHÁP LÝ

- **Quy mô:** 6372 dòng có chữ, 57 cột có chữ (tới cột BG); dòng tiêu đề cột: 3. Ô công thức: 44491. Vùng ô chọn: 9.
- **Loại cột:** 29 nhập, 25 tính, 3 chọn.
- **Sheet tự ghi cách nhập trên đầu cột:** Đp 42 cột.
- **Lấy từ sheet khác trong tệp:** HOÀN THÀNH, NHÃN MÁC, TỔNG PYC, ĐIỀU PHỐI, ĐỊNH MỨC VTBB.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** 4.DS NHẬN HÀNG - ĐIỀU PHỐI, BBXN, Bang chi tiet dinh muc, BĐM, DANH SÁCH TỔNG, HL 2 MÃ BBXN, REF.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | NCC sản xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Trạng thái kiểm duyệt nhãn | nhập |  |  |
| F | Thương hiệu | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$J:$J"` |  |
| G | Mã hàng Tạo danh mục | tính | `=IFNA(IF(A5="","",FILTER('4.DS NHẬN HÀNG - ĐIỀU PHỐI'!B:D,'4.DS NHẬN HÀNG - ĐIỀU PHỐI'!A:A=A5)))` |  |
| H | Tên sp | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 2 |
| I | Phân loại | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$F:$F"`; chọn từ vùng `'DANH MỤC'!$B$3:$B$48` |  |
| J | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| K | Công thức Tạo danh mục | nhập | ô gõ phép tính số (không chép số); chọn: Dòng V1, Dòng V2, Dòng V3, Dòng V4, Dòng V5, Dòng V6 |  |
| L | Màu btp (Dạng + màu) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$h:$h"`; chọn từ vùng `'DANH MỤC'!$B$3:$B$48` | 1 |
| M | ĐVT | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$o:$o"`; chọn từ vùng `'DANH MỤC'!$B$3:$B$48` |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | tính | `=P3743/N3743` | 6 |
| P | Sl thành phẩm (gồm khuyến mãi) | tính | `=O3985*N3985` | 2 |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | tính | `=if(Q3708="","x",Q3708-D3708)` |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất từ ngày lên đơn hàng | tính | `=if(R290="","x",R290-I290)` | 2 |
| W | Tồn kho | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | nhập |  |  |
| Y | Đã dự trù BTP MÃ YC | nhập |  |  |
| Z | Tên khách hàng | tính | `=index('TỔNG PYC'!AZ:AZ,match($C2940,'TỔNG PYC'!$C:$C,0))` |  |
| AA | Giá bán khách hàng | tính | `=index('TỔNG PYC'!AC:AC,match($C2940,'TỔNG PYC'!$C:$C,0))` | 7 |
| AB | Ngày dự kiến thu tiền | tính | `=if($G3951="","","30 ngày")` |  |
| AC | Dự kiến ngày ra hết hàng | tính | `=if($F1293="","","30 ngày")` | 2 |
| AD | SL tồn | nhập |  |  |
| AF | KHAI BÁO ĐƠN VỊ NHẬN HÓA ĐƠN ĐẦU VÀO | tính | `=IFERROR(INDEX(#REF!,MATCH(A340,#REF!,0)),"")` | 1 |
| AG | Dữ liệu cấu thành (Nội bộ bảo mật) / Nội Bộ | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BM:BM,MATCH(C6,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BM:BM,MATCH(C6,'HOÀN THÀNH'!C:C,0)))` | 2 |
| AH | Thuế | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BN:BN,MATCH(C3326,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BN:BN,MATCH(C3326,'HOÀN THÀNH'!C:C,0)))` | 4 |
| AI | Chi tiết / Luồng hóa đơn chung của sản phẩm | nhập |  |  |
| AJ | Giấy đăng ký | nhập |  |  |
| AK | Hợp chuẩn/ Hợp quy | nhập |  |  |
| AL | Hàng XLy lại/ lùi | nhập |  |  |
| AM | Cấu thành thành phẩm (thuế) | nhập |  |  |
| AN | Nguyên liệu (thuế) | nhập |  |  |
| AO | VTBB (thuế) | tính | `=vlookup(AH2505,'BĐM'!AH:AJ,3,0)` |  |
| AP | GC - đóng gói và phối trộn (Thực tế) | nhập |  |  |
| AQ | Gia công - phối trộn (Pháp lý thuế ) | nhập |  |  |
| AR | Gia công - đóng gói (pháp lý thuế) | nhập |  |  |
| AS | Thành Phẩm (Pháp lý Thuế) | nhập |  |  |
| AT | Duyệt / Trạng thái | chọn | chọn: Chờ duyệt, Chưa đủ TT duyệt, Cũ, không duyệt, Duyệt, Hàng xử lý, Không lùi, Tạm ngưng, Chuyển NCC, Hủy đơn, (người) duyệt, Đang kiểm tra, Lùi date, Chuyển NMNB |  |
| AU | Ghi chú | nhập |  |  |
| AV | Ghi chú hóa đơn | nhập |  |  |
| AW | Pháp lý (lùi date) / Hiện trạng | chọn | chọn: Chờ duyệt, Chưa đủ TT duyệt, Cũ, không duyệt, Duyệt, Hàng xử lý, Không lùi, Tạm ngưng, Chuyển NCC, Hủy đơn, (người) duyệt, Đang kiểm tra, Lùi date, Chuyển NMNB |  |
| AX | Ghi chú | nhập |  |  |
| AY | Ghi chú (Thời hạn) 1. PHÁP LÝ SẢN PHẨM | nhập |  |  |
| AZ | Trạng thái DUYỆT VTBB | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BB:BB,MATCH(C7,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BB:BB,MATCH(C7,'HOÀN THÀNH'!C:C,0)))`; chọn: Chờ duyệt, Duyệt, Chưa đủ TT duyệt, Hàng xử lý, Hàng xử ly lại, Hủy, Tạm ngưng |  |
| BA | ĐÃ KÝ BBXNN QUẢN LÝ BBXN BAO BÌ | tính | `=IFERROR(INDEX('HL 2 MÃ BBXN'!E:E,match(F6,'HL 2 MÃ BBXN'!F:F,0)),"")` | 3 |
| BB | THÔNG BÁO > BTP | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BH:BH,MATCH(C3850,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BH:BH,MATCH(C3850,'HOÀN THÀNH'!C:C,0)))`; chọn: BTP, BTP Dego, BTP NCC, BTP NCC (đã thanh toán trước) |  |
| BC | THÔNG BÁO > TRẠNG THÁI BTP | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!BK:BK,MATCH(C7,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!BK:BK,MATCH(C7,'HOÀN THÀNH'!C:C,0)))`; chọn: BTP, BTP Dego, BTP NCC, BTP NCC (đã thanh toán trước) |  |
| BD | (không tên) | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!Z:Z,MATCH(C7,'ĐIỀU PHỐI'!C:C,0)),index('HOÀN THÀNH'!Z:Z,MATCH(C7,'HOÀN THÀNH'!C:C,0)))`; chọn: Bổ sung Pháp lý, Chờ lấy hoá đơn, Chờ phương án, Chưa có lịch SX, Chưa có lịch SX/ Hàng xử lý, Chưa gửi đơn, Đã có lịch SX, Đã có P/A, chờ xử lý, Đang nhận hàng, ĐỦ ĐIỀU KIỆN GIAO HÀNG, Hàng lẻ thành phẩm tìm không được, Hàng sẵn kho, Hoàn thành, Hủy đơn, Khôn ... |  |
| BE | THÔNG BÁO > Mã BDM BTP thuế | nhập |  |  |
| BF | THÔNG BÁO > Mã BDM TP thuế | nhập |  |  |

<a id="f31-s8"></a>

## ĐIỀU PHỐI

- **Quy mô:** 703 dòng có chữ, 112 cột có chữ (tới cột DT); dòng tiêu đề cột: 4. Ô công thức: 2477. Vùng ô chọn: 8.
- **Loại cột:** 81 nhập, 23 tính, 8 chọn.
- **Khối cột:** D–I *Drive quản lý điều phối thành phẩm cũ: 1. QUẢN LÝ SẢN XUẤT*; J–X *ĐƠN HÀNG GENOL- BC PEST*; Y–AD *KẾ HOẠCH SẢN XUẤT ĐIỀU PHỐI NHẬP*; AE–AF *Hà Long Lịch theo quy trình 7-10 ngày Cột này Báo cáo kho + 1 ngày the*; AG–AN *Hà Long Lịch đóng hàng NCC có thể thay đổi ngày dự kiến sẵn kho không*; AO–AY *KẾ HOẠCH NHẬN HÀNG ĐIỀU PHỐI NHẬP*; AZ–BF *KIỂM DUYỆT*; BG–BJ *Chưa có công thức lab cập nhật 7-8/10/2025 Lab cập nhật công thức 9/10*; BK–BL *(người)*; BM–BO *CẤU THÀNH BẢO MẬT ĐIỀU PHỐI NHẬP*; BP–BZ *THÔNG TIN GỬI NCC ĐIỀU PHỐI NHẬP*; CA–CI *THÔNG TIN BTP TỒN KHO ĐIỀU PHỐI NHẬP*; CJ–CQ *THÔNG TIN VTBB TỒN KHO VTBB NHẬP*; CR–CZ *(người) NOTE*; DA–DT *MÃ VẬT TƯ*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập (*) 25 cột, Công thức 17 cột, Tự động 17 cột, Nhập 16 cột, Công thức (*) 12 cột, Chọn (*) 2 cột.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ, Trang tính204, TỔNG PYC, ĐỊNH MỨC VTBB.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BBXN, DANH SÁCH TỔNG, DEGO ORGANIC, HL 2 MÃ BBXN, KHO, XUẤT HÀNG TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C5="","",SUBTOTAL(3,$C$5:C5))` |  |
| B | NCC đề xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | tính | `=index('TỔNG PYC'!$D:$V,match($C7,'TỔNG PYC'!$C:$C,0))` |  |
| E | Trạng thái duyệt nhãn | nhập |  |  |
| F | Thương hiệu | nhập |  |  |
| G | Mã hàng | nhập |  |  |
| H | Tên hàng | nhập |  |  |
| I | Phân loại | nhập |  |  |
| J | Tên pháp lý | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Màu btp | nhập |  |  |
| M | ĐVT | nhập |  |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | nhập |  |  |
| P | Sl thành phẩm (gồm khuyến mãi) | tính | `=O5*N5` |  |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất | nhập |  |  |
| W | Thông tin khách hàng | tính | `=index('TỔNG PYC'!AW:AW,match($C7,'TỔNG PYC'!$C:$C,0))` |  |
| Y | NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| Z | Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã lấy hàng, chờ kq test ngoạ ... |  |
| AA | Ngày NCC xác nhận đủ NVL | nhập |  |  |
| AB | Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AC | số lượng chưa sx đơn vị chai/gói/can | tính | `=P7` |  |
| AD | Số lượng thành phẩm đủ nvl sản xuất | tính | `=AE7-D7` | 1 |
| AE | Ngày sẵn kho NCC | nhập |  |  |
| AF | TRẠNG THÁI HOÁ ĐƠN NHẬN HÀNG | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","PHIẾU ĐỀ NGHỊ NHẬP KHO!$M:$M"` | 153 |
| AG | Ngày lần 1 | nhập |  |  |
| AH | Sl lần 1 | nhập | ô gõ phép tính số (không chép số) |  |
| AI | Ngày lần 2 | nhập |  |  |
| AJ | Sl lần 2 | nhập |  |  |
| AK | Ngày lần 3 | nhập |  |  |
| AL | Sl lần 3 | nhập |  |  |
| AM | Thành phẩm sẵn kho NCC chưa nhận | nhập |  |  |
| AO | SL gửi đơn đặt hàng NCC | nhập | ô gõ phép tính số (không chép số) |  |
| AP | Kế hoạch ngày nhận | nhập |  |  |
| AQ | Xe + tài xế nhận | nhập |  |  |
| AR | Số lô NCC khác: nhập Dego: công thức | nhập |  |  |
| AS | Date | nhập |  |  |
| AT | Phiếu xuất kho | nhập |  |  |
| AU | Sl đã nhận | nhập |  |  |
| AV | Lịch sử nhận hàng | nhập |  |  |
| AW | SL còn lại sẵn kho ncc/ thùng = Tổng sl đã SX của NM - SL đã nhận | nhập |  |  |
| AX | Ghi chú\ của điều phối | nhập |  |  |
| AZ | Lab kiểm mẫu trước khi giao hàng | nhập |  |  |
| BA | Đủ điều kiện gửi đơn NCC | tính | `=if(and(BB5="duyệt",BD5="duyệt",BI5="duyệt",BF5="Đã xử lí giá"),"Đủ điều kiện","Không đủ điều kiện")` |  |
| BB | VTBB (người) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BC | Ngày duyệt | nhập |  |  |
| BD | QLSX (người) | chọn | chọn từ vùng `'DANH MỤC'!$M:$M` |  |
| BE | Ngày duyệt | nhập |  |  |
| BF | Xử lí giá vốn (người) | chọn | chọn: Chưa xử lí giá, Đã xử lí giá, Chưa có giá vốn, Chưa có giá bán, Hàng xử lý lại, Chưa đủ BTP, Chưa có công thức lab, Đã có giá, chờ BTP, KD huỷ đơn, Chưa có thông tin công thức đơn hàng từ KD, NCC báo hết BTP |  |
| BG | Ghi chú | nhập |  |  |
| BH | Ghi chú (người) (BTP) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BI | Pháp lý (người) | tính | `=iferror(index('PHÁP LÝ'!$AT:$AT,match(C5,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BJ | Yêu cầu lùi date (người) | tính | `=iferror(index('PHÁP LÝ'!$AW:$AW,match($C5,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BK | Kiểm tồn NL/BTP | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: <ID>]","HL 2 MÃ BBXN!$C:$C"` | 1 |
| BM | Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | nhập |  |  |
| BN | Thuế | nhập |  |  |
| BO | Điều chỉnh định mức cấu thành sau khi gửi duyệt | nhập |  |  |
| BP | Ghi chú gửi ncc | nhập |  |  |
| BQ | Yc ncc xuất mẫu | nhập |  |  |
| BR | Cấu thành gửi NCC | nhập |  |  |
| BS | Thuế | nhập |  |  |
| BT | Chai/Xô/Can | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$H:$H,match($G5,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` |  |
| BU | Nắp | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$I:$I,match($G5,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BV | Nhãn/Túi | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$J:$J,match(G5,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BW | NDT | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$K:$K,match(G5,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BX | Thùng | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$M:$M,match(G5,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BY | VTBB khác | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$N:$N,match($G5,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` |  |
| CA | Trạng thái BTP | nhập |  |  |
| CB | Ghi chú BTP | nhập |  |  |
| CC | Mã btp ncc | nhập |  |  |
| CD | Tồn trước | nhập |  |  |
| CE | Xuất | nhập |  |  |
| CF | Tồn sau | nhập |  |  |
| CG | Lượng tối thiếu | nhập |  |  |
| CJ | Trạng thái VTBB | chọn | chọn: Chờ duyệt, CHƯA đủ VTBB, Đã bàn giao, Đã CÓ đủ VTBB, Đã xuất phiếu, Hàng xử lý |  |
| CK | Diễn giải biến động kế hoạch VTBB | nhập |  |  |
| CL | Chai/Xô/Can | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AR:$AR"` | 1 |
| CM | Nắp | nhập |  |  |
| CN | Nhãn/Túi | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AQ:$AQ"` | 1 |
| CO | NDT | nhập |  |  |
| CP | Thùng | nhập |  |  |
| CR | Đã nhập vào LỊCH CỦA (người)" | tính | `=IF(OR($Y5="Agama",$Y5="Niềm Tin Việt",$Y5="Dego Đồng Tháp"), IFERROR(INDEX(' DEGO ORGANIC'!$D:$D,MATCH($C5,' DEGO ORGANIC'!$E:$E,0)),"Chưa nhập vào lịch của (người)"),"Không phải NCC cần xem")` |  |
| CT | Ghi chú ngày gửi đơn NCC | nhập |  |  |
| CU | GHI CHÚ BẢO MẬT CỦA ĐIỀU PHỐI | nhập |  |  |
| CW | Chuyển đơn qua QPDL | nhập |  |  |
| CX | Số ngày trễ đơn | tính | `=today()-Q5` |  |
| DA | Chai/Xô/Can | nhập |  |  |
| DB | Nắp | nhập |  |  |
| DC | Nhãn/Túi | nhập |  |  |
| DD | NDT | nhập |  |  |
| DE | Thùng | nhập |  |  |
| DF | Cảnh báo duyệt VTBB | nhập |  |  |
| DG | Cảnh báo duyệt Pháp lý | nhập |  |  |
| DH | Cảnh báo duyệt QLSX | nhập |  |  |
| DI | Cảnh báo xử lý giá vốn | nhập |  |  |
| DJ | Cảnh báo gửi đơn | nhập |  |  |
| DK | Cảnh báo lịch sản xuất | nhập |  |  |
| DL | Cảnh báo sắp đến ngày có hàng | nhập |  |  |
| DM | Cảnh báo thời gian đóng hàng trễ lịch KD | nhập |  |  |
| DN | Cảnh báo thời gian lấy hóa đơn kể từ ngày sẵn kho | nhập |  |  |
| DO | Cảnh báo sự cố (nếu có) | nhập |  |  |
| DP | Mã BTP | tính | `=INDEX('Trang tính204'!$Q$5:$Q705, MATCH(C8, 'Trang tính204'!$D$5:$D705, 0))` |  |
| DQ | Mã VTBB | nhập |  |  |
| DR | Ghi chú | nhập |  |  |
| DS | Hiện trạng BDM ( Ngày hoàn thành) | nhập |  |  |
| DT | Cần (người) xử lý | nhập |  |  |

<a id="f31-s9"></a>

## Các đơn vướn tại HL 04.12.26

- **Quy mô:** 5 dòng có chữ, 25 cột có chữ (tới cột Y); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 2.
- **Loại cột:** 23 nhập, 2 chọn.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > STT | nhập |  |  |
| B | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > NCC đề xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Mã đơn đặt hàng (po) | nhập |  |  |
| D | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Ngày yêu cầu | nhập |  |  |
| E | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Thương hiệu | nhập |  |  |
| F | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Mã hàng | nhập |  |  |
| G | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Tên hàng | nhập |  |  |
| H | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Tên pháp lý | nhập |  |  |
| I | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Công thức | nhập |  |  |
| J | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Màu btp | nhập |  |  |
| K | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > ĐVT | nhập |  |  |
| L | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Quy cách thùng | nhập |  |  |
| M | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > SLTP/ Thùng | nhập |  |  |
| N | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Sl thành phẩm (gồm khuyến mãi) | nhập |  |  |
| O | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| P | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Ghi chú ngày gửi đơn NCC | nhập |  |  |
| Q | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Đơn vị sở hữu | chọn | chọn: Dego, Hà Long |  |
| R | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Thành phần hoạt chất | nhập |  |  |
| S | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Hiện trạng hỏi mua BTP | nhập |  |  |
| T | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Thông tin pháp lý của NCC khác | nhập |  |  |
| U | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Thông tin VTBB tại NCC khác | nhập |  |  |
| V | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Chốt phương án | nhập |  |  |
| W | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > NS phụ trách | nhập |  |  |
| X | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Deadline | nhập |  |  |
| Y | CÁC ĐƠN HÀNG ĐANG VƯỚNG SỰ CỐ HÀ LONG KHÔNG CÓ NGU > Công việc cần điều phối xử lý | nhập |  |  |

<a id="f31-s10"></a>

## PHÁP LÝ SẢN PHẨM

- **Quy mô:** 421 dòng có chữ, 55 cột có chữ (tới cột BI); dòng tiêu đề cột: 2. Ô công thức: 9305. Vùng ô chọn: 3.
- **Loại cột:** 42 tính, 13 nhập.
- **Nguồn IMPORTRANGE:** tệp theo đường dẫn ghi ở một ô khác › ? (1 ô).

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `="COMPUTED_VALUE"` | 1 |
| B | Phân loại | tính | `="COMPUTED_VALUE"` |  |
| C | Tên pháp lý | tính | `="COMPUTED_VALUE"` |  |
| D | Công thức pháp lý | tính | `="COMPUTED_VALUE"` |  |
| E | Hiện Trạng KD | tính | `="COMPUTED_VALUE"` |  |
| F | Số | tính | `="COMPUTED_VALUE"` |  |
| G | ỦY QUYỀN / Ngày hiệu lực | tính | `="COMPUTED_VALUE"` |  |
| H | Ngày hết hạn ủy quyền | tính | `="COMPUTED_VALUE"` |  |
| I | Bên cho thuê ủy quyền | tính | `="COMPUTED_VALUE"` |  |
| J | Bên nhận thuê tên | tính | `="COMPUTED_VALUE"` |  |
| K | Ghi chú | tính | `="COMPUTED_VALUE"` |  |
| L | CẢNH BÁO PHÁP LÝ | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | Số | tính | `="COMPUTED_VALUE"` |  |
| O | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH / Ngày hiệu lực | tính | `="COMPUTED_VALUE"` |  |
| P | Ngày hết hạn | tính | `="COMPUTED_VALUE"` |  |
| Q | Đơn vị | tính | `="COMPUTED_VALUE"` |  |
| R | CẢNH BÁO PHÁP LÝ | tính | `="COMPUTED_VALUE"` |  |
| T | Số | tính | `="COMPUTED_VALUE"` |  |
| U | Ngày đánh giá | tính | `="COMPUTED_VALUE"` |  |
| V | Đơn vị | tính | `="COMPUTED_VALUE"` |  |
| X | CÔNG BỐ HỢP QUY / Số | tính | `="COMPUTED_VALUE"` |  |
| Y | Ngày công bố | tính | `="COMPUTED_VALUE"` |  |
| Z | Đơn vị công bố | tính | `="COMPUTED_VALUE"` |  |
| AB | Số | tính | `="COMPUTED_VALUE"` |  |
| AC | THÔNG BÁO TIẾP NHẬN HỢP QUY / Ngày hiệu lực | tính | `="COMPUTED_VALUE"` |  |
| AD | Ngày hết hạn TBTNHSHQ | tính | `="COMPUTED_VALUE"` |  |
| AE | Đơn vị | tính | `="COMPUTED_VALUE"` |  |
| AF | CẢNH BÁO PHÁP LÝ | tính | `="COMPUTED_VALUE"` |  |
| AH | LINK PHÁP LÝ | tính | `="COMPUTED_VALUE"` |  |
| AI | Đơn vị liên hệ thuê | tính | `="COMPUTED_VALUE"` |  |
| AJ | Lý do thuê | tính | `="COMPUTED_VALUE"` |  |
| AK | Thông tin của (người) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AM | NCC1 | tính | `="COMPUTED_VALUE"` |  |
| AN | Phân loại sở hữu của bên mình khi hợp tác với NCC 1 | tính | `="COMPUTED_VALUE"`; chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AO | NCC2 | tính | `="COMPUTED_VALUE"` |  |
| AP | Phân loại sở hữu của bên mình khi hợp tác với NCC 2 | tính | `="COMPUTED_VALUE"`; chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AQ | NCC3 | tính | `="COMPUTED_VALUE"` |  |
| AR | Phân loại sở hữu của bên mình khi hợp tác với NCC 3 | tính | `="COMPUTED_VALUE"` |  |
| AS | TÌNH TRẶNG HỢP ĐỒNG | nhập |  |  |
| AU | HÌNH THỨC | tính | `="COMPUTED_VALUE"`; chọn: Tự cấu thành, Mua thành phẩm |  |
| AV | Đơn vị nhận hóa đơn đầu vào | tính | `="COMPUTED_VALUE"`; chọn: DEGO, ABA, IDA, AGRICARE |  |
| AW | Số hợp đồng | nhập |  |  |
| AX | Ngày hiệu lực | nhập |  |  |
| AY | Ngày hết hạn hợp đồng | nhập |  |  |
| AZ | Bên bán | nhập |  |  |
| BA | Bên mua | nhập |  |  |
| BB | CẢNH BÁO PHÁP LÝ | nhập |  |  |
| BD | Các thương hiệu đang sử dụng tên pháp lý / IDA | nhập |  |  |
| BE | ABA | nhập |  |  |
| BF | N2SBIO | nhập |  |  |
| BG | DR.XANH | nhập |  |  |
| BH | BAMBOO | nhập |  |  |
| BI | LOTUS | nhập |  |  |

<a id="f31-s11"></a>

## HOÀN THÀNH

- **Quy mô:** 2814 dòng có chữ, 100 cột có chữ (tới cột ID); dòng tiêu đề cột: 2. Ô công thức: 15740. Vùng ô chọn: 30.
- **Loại cột:** 55 nhập, 37 tính, 8 chọn.
- **Sheet tự ghi cách nhập trên đầu cột:** X 3 cột.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ, Trang tính204, TỔNG PYC, ĐIỀU PHỐI, ĐỊNH MỨC VTBB.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BBXN, DANH SÁCH TỔNG, DEGO ORGANIC, HL 2 MÃ BBXN, KHO, REF, TP, TỔNG, XUẤT HÀNG TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C2526="","",SUBTOTAL(3,$C$5:C2526))` | 106 |
| B | NCC đề xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | tính | `=index('TỔNG PYC'!$D:$V,match($C30,'TỔNG PYC'!$C:$C,0))` |  |
| E | Trạng thái kiểm duyệt nhãn | nhập |  |  |
| F | Thương hiệu | nhập |  |  |
| G | Mã Hàng | nhập |  |  |
| H | Tên hàng | nhập |  |  |
| I | Phân loại | nhập |  |  |
| J | Tên pháp lý | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Màu btp | nhập |  |  |
| M | ĐVT | nhập |  |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | tính | `=P629/N629` |  |
| P | Sl thành phẩm (gồm khuyến mãi) | tính | `=O34*N34` |  |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất | nhập |  |  |
| W | Thông tin khách hàng | tính | `=index('TỔNG PYC'!AW:AW,match($C30,'TỔNG PYC'!$C:$C,0))` |  |
| Y | NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K:$K` |  |
| Z | Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã có hàng, chờ kq test ngoại ... |  |
| AA | Ngày NCC xác nhận đủ NVL | nhập |  |  |
| AB | Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AC | số lượng chưa sx đơn vị chai/gói/can | tính | `=P30` | 10 |
| AD | Số lượng thành phẩm đủ nvl sản xuất | nhập | ô gõ phép tính số (không chép số) | 297 |
| AE | Ngày sẵn kho NCC | nhập |  |  |
| AF | Lệnh sx | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","PHIẾU ĐỀ NGHỊ NHẬP KHO!$N:$N"` | 323 |
| AG | Ngày lần 1 | nhập |  |  |
| AH | Sl lần 1 | nhập | ô gõ phép tính số (không chép số) | 48 |
| AI | Ngày lần 2 | nhập |  |  |
| AJ | Sl lần 2 | nhập | ô gõ phép tính số (không chép số) | 86 |
| AK | Ngày lần 3 | nhập |  |  |
| AL | Sl lần 3 | nhập | ô gõ phép tính số (không chép số) | 19 |
| AM | Thành phẩm sẵn kho NCC chưa nhận | tính | `=AH629` | 48 |
| AO | SL gửi đơn đặt hàng NCC | nhập | ô gõ phép tính số (không chép số) | 2 |
| AP | Kế hoạch ngày nhận | nhập |  |  |
| AQ | Xe + tài xế nhận | nhập |  |  |
| AR | Số lô | nhập |  |  |
| AS | Date | nhập |  |  |
| AT | Phiếu xuất kho | nhập | ô gõ phép tính số (không chép số) |  |
| AU | Sl đã nhận | nhập | ô gõ phép tính số (không chép số) | 146 |
| AV | Lịch sử nhận hàng | nhập |  |  |
| AW | SL còn lại sẵn kho ncc/ thùng = Tổng sl đã SX của NM - SL đã nhận | nhập |  |  |
| AX | Ghi chú nhận hàng của điều phối | nhập |  |  |
| AZ | Lab kiểm mẫu trước khi giao hàng | tính | `=INDEX(IMPORTRANGE("[tệp: <ID>]","DATA KIỂM SOÁT CHẤT LƯỢNG TP!Ai:Ai"` | 3 |
| BA | Đủ điều kiện gửi đơn NCC | tính | `=if(and(BB128="duyệt",BD128="duyệt",BI128="duyệt",BF128="Đã xử lí giá"),"Đủ điều kiện","Không đủ điều kiện")` | 2 |
| BB | VTBB (người) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BC | Ngày duyệt | nhập |  |  |
| BD | QLSX (người) | chọn | chọn từ vùng `'DANH MỤC'!$M:$M` |  |
| BE | Ngày duyệt | nhập |  |  |
| BF | Xử lí giá vốn (người) | chọn | chọn: Chưa xử lí giá, Đã xử lí giá, Chưa có giá vốn, Chưa có giá bán, Hàng xử lý lại |  |
| BG | Ghi chú | tính | `=K1644&" "&L1644&" "&"26/01/2026"& " "&"KD cập nhật giá bán sau"` | 25 |
| BI | Pháp lý (người) | tính | `=iferror(index('PHÁP LÝ'!$AT:$AT,match(C30,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BJ | Yêu cầu lùi date (người) | tính | `=iferror(index('PHÁP LÝ'!$AW:$AW,match($C30,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) | 1 |
| BK | Ngày duyệt | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: <ID>]","HL 2 MÃ BBXN!$C:$C"` | 2 |
| BM | Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | nhập |  |  |
| BN | Thuế | nhập |  |  |
| BP | Ghi chú gửi ncc | tính | `=O766&"- "&N766` |  |
| BQ | Yc ncc xuất mẫu | nhập |  |  |
| BR | Cấu thành gửi NCC | nhập |  |  |
| BS | Thuế | nhập |  |  |
| BT | Chai/Xô/Can | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$H:$H,match($G30,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` | 2 |
| BU | Nắp | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$I:$I,match($G30,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` | 3 |
| BV | Nhãn/Túi | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$J:$J,match(G30,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` | 3 |
| BW | NDT | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$K:$K,match(G30,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` | 3 |
| BX | Thùng | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$M:$M,match(G1154,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` | 4 |
| BY | VTBB khác | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$N:$N,match($G1849,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` | 4 |
| CA | Trạng thái BTP | chọn | chọn: Chờ phối, Thiếu, Có, Đang Kiểm Tra, Lỗi gia công |  |
| CB | Ghi chú BTP | nhập |  |  |
| CC | Mã btp ncc | nhập |  |  |
| CD | Mã btp nội bộ | nhập |  |  |
| CE | TÊN BTP (tên pháp lý + dòng + màu) | nhập | ô gõ phép tính số (không chép số) |  |
| CF | Sl btp tồn trước sx | tính | `=CD530-CE530` |  |
| CG | Định mức btp (sl btp sử dụng cho đơn hàng) | nhập |  |  |
| CH | Trạng thái btp - Thiếu = chưa mua - Đang phối = sx đã lệp phiếu YC phối - Đủ | chọn | chọn: Chờ duyệt, CHƯA đủ VTBB, Đã bàn giao, Đã CÓ đủ VTBB, Đã xuất phiếu, Hàng xử lý |  |
| CJ | Trạng thái VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CK:$CK"`; chọn: Chờ duyệt, CHƯA đủ VTBB, Đã bàn giao, Đã CÓ đủ VTBB, Đã xuất phiếu, Hàng xử lý |  |
| CK | Ghi chú VTBB | nhập |  |  |
| CL | Chai/Xô/Can | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AR:$AR"` | 130 |
| CM | Nắp | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AR:$AR"` | 6 |
| CN | Nhãn/Túi | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AQ:$AQ"` | 80 |
| CO | NDT | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AQ:$AQ"` |  |
| CP | Thùng | nhập |  |  |
| CR | Đã nhập vào LỊCH CỦA (người)" | tính | `=IF(OR($Y251="Agama",$Y251="Niềm Tin Việt",$Y251="Dego Đồng Tháp"), IFERROR(INDEX(' DEGO ORGANIC'!$D:$D,MATCH($C251,' DEGO ORGANIC'!$E:$E,0)),"Chưa nhập vào lịch của (người)"),"Không phải NCC cần xem")` |  |
| CX | (không tên) | tính | `=today()-Q2198` |  |
| DA | Chai/Xô/Can | nhập |  |  |
| DB | Nắp | nhập |  |  |
| DC | Nhãn/Túi | nhập |  |  |
| DD | NDT | nhập |  |  |
| DE | Thùng | nhập |  |  |
| DF | (không tên) | tính | `=IF(AND(or(BB2353="Chờ duyệt",BB2353="Chờ thông tin"),(TODAY()-D2353)>1),"Cần duyệt","")` |  |
| DG | (không tên) | tính | `=IF(AND(or(BI2353="Chờ duyệt",BI2353="Chưa đủ TT duyệt"),(TODAY()-D2353)>1),"Cần duyệt","")` |  |
| DH | (không tên) | tính | `=IF(AND(or(BD2353="Chờ duyệt",BD2353="Chưa đủ TT duyệt"),(TODAY()-D2353)>1),"Cần duyệt","")` |  |
| DI | (không tên) | tính | `=IF(AND(or(BF2353="Chưa xử lí giá",BF2353="Chưa có giá vốn"),(TODAY()-D2353)>1),"Cần duyệt","")` |  |
| DJ | (không tên) | tính | `=IF(AND(Z2353="Chưa gửi đơn",(TODAY()-D2353)>1),"Cần gửi đơn","")` |  |
| DK | (không tên) | tính | `=IF(AND(Z2353="Chưa có lịch SX",(TODAY()-D2353)>2),"Cần chốt lịch","")` |  |
| DP | (không tên) | tính | `=INDEX('Trang tính204'!$Q$5:$Q2986, MATCH(C2466, 'Trang tính204'!$D$5:$D2986, 0))` | 12 |

Ô tính phía trên bảng:

- `P1`: `=P111*20`

<a id="f31-s12"></a>

## DS NHẬN HÀNG

- **Quy mô:** 188 dòng có chữ, 22 cột có chữ (tới cột V); dòng tiêu đề cột: 3. Ô công thức: 1484. Vùng ô chọn: 0.
- **Loại cột:** 20 tính, 2 nhập.
- **Khối cột:** A *Tài xế:*; B–C *(người)*; D–F *Số xe:*; G–V *Tải trọng:*.
- **Lấy từ sheet khác trong tệp:** ĐIỀU PHỐI.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, REF, TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Tài xế: > STT | tính | `=A55+1` | 1 |
| B | MÃ HH | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!G:G,match($I43,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| C | TÊN SP | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!H:H,match($I4,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| D | Số xe: > PHÁP LÝ | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!J:J,match($I4,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| E | SL thùng | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!O:O,match($I48,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 9 |
| F | SL thành phẩm | tính | `=E4*O4` | 12 |
| G | Tải trọng: > Ghi chú | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!L:L,match($I78,'ĐIỀU PHỐI'!$C:$C,0)),"")` |  |
| H | Tải trọng: > THÔNG TIN NHẬN | tính | `=Q42` | 3 |
| I | Tải trọng: > GÁN MÃ ĐƠN | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` | 1 |
| J | Tải trọng: > MÃ HH | tính | `=B4` | 2 |
| K | Tải trọng: > TRẠNG THÁI ĐƠN | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!Z:Z,match($I4,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 3 |
| L | Tải trọng: > SL ĐƠN HÀNG | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!O:O,match($I4,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 5 |
| M | Tải trọng: > Đơn vị thể tích | tính | `=IF(RIGHT(TRIM(N4),2)="kg", "gr", IF(RIGHT(TRIM(N4),2)="gr", "gr", IF(RIGHT(TRIM(N4),1)="L", "ml", IF(RIGHT(TRIM(N4),2)="ml", "ml", ""))))` | 3 |
| N | Tải trọng: > Quy cách SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| O | Tải trọng: > Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| P | Tải trọng: > TỔNG BTP ĐƠN | tính | `=concatenate(if(or(iserror(search("*ml*",N4))=false,iserror(search("*gr*",N4))=false),(REGEXEXTRACT(N4,"\d+")/1000)*O4,(REGEXEXTRACT(N4,"\d+"))*O4)," ",if(iserror(search("*l*",N4))=false,"lít","kg"))` |  |
| Q | (không tên) | tính | `=E4*if(or(iserror(search("*ml*",N4))=false,iserror(search("*gr*",N4))=false),(REGEXEXTRACT(N4,"\d+")/1000)*O4,(REGEXEXTRACT(N4,"\d+"))*O4)` | 6 |
| R | Tải trọng: > Mã HH | tính | `=J4` |  |
| S | Tải trọng: > Mã Thùng | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","Xuất hàng TP!S:S"` | 10 |
| T | Tải trọng: > Sl mẫu | nhập |  |  |
| U | Tải trọng: > Dung tích | nhập |  |  |
| V | Tải trọng: > Tải trọng (mẫu) | tính | `=T4*U4` |  |

Ô tính phía trên bảng:

- `H2`: `=Q3`
- `V2`: `=SUBTOTAL(9,V4:V18)`
- `Q3`: `=subtotal(109,Q4:Q18)`

<a id="f31-s13"></a>

## BÁO CÁO KHO

- **Quy mô:** 508 dòng có chữ, 21 cột có chữ (tới cột U); dòng tiêu đề cột: 3. Ô công thức: 8020. Vùng ô chọn: 0.
- **Loại cột:** 17 tính, 4 nhập.
- **Lấy từ sheet khác trong tệp:** ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(B6="","",SUBTOTAL(3,$B$6:B6))` |  |
| B | Mã đơn | tính | `=UNIQUE('ĐIỀU PHỐI'!$C5:$C509)` |  |
| C | Thương hiệu | tính | `=index('ĐIỀU PHỐI'!F:I,match($B6,'ĐIỀU PHỐI'!C:C,0))` |  |
| D | Mã hàng | nhập |  |  |
| E | Tên sp | nhập |  |  |
| F | Phân loại | nhập |  |  |
| G | BTP | tính | `=T6&"/ "&U6` |  |
| H | Số lượng đơn đặt hàng / ĐVT | tính | `=index('ĐIỀU PHỐI'!M:M,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| I | Số lượng | tính | `=index('ĐIỀU PHỐI'!P:P,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| J | Thành phẩm / Thùng | tính | `=index('ĐIỀU PHỐI'!N:N,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| K | KD đặt/ Thùng | tính | `=index('ĐIỀU PHỐI'!O:O,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| L | NCC | tính | `=index('ĐIỀU PHỐI'!Y:Y,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| M | Ngày yêu cầu sẵn kho NCC | tính | `=index('ĐIỀU PHỐI'!Q:Q,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| N | Trạng thái đơn | tính | `=index('ĐIỀU PHỐI'!Z:Z,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| O | SẴN KHO NCC / Ngày sẵn kho | tính | `=index('ĐIỀU PHỐI'!AE:AE,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| P | ĐVT | tính | `=index('ĐIỀU PHỐI'!M:M,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| Q | Thành phẩm | tính | `=index('ĐIỀU PHỐI'!AM:AM,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| R | Sẵn kho NCC | tính | `=Q6/J6` |  |
| S | Dr. Xanh YC Xuất nhận | nhập |  |  |
| T | Pháp lý | tính | `=index('ĐIỀU PHỐI'!J:J,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |
| U | BTP | tính | `=index('ĐIỀU PHỐI'!L:L,match($B6,'ĐIỀU PHỐI'!$C:$C,0))` |  |

Ô tính phía trên bảng:

- `A2`: `=TODAY()`

<a id="f31-s14"></a>

## Trang tính211

- Sheet trống.

<a id="f31-s15"></a>

## Trang tính208

- Sheet trống.

<a id="f31-s16"></a>

## GỬI ĐƠN NCC - YAMATO

- **Quy mô:** 21 dòng có chữ, 15 cột có chữ (tới cột W); dòng tiêu đề cột: 9. Ô công thức: 76. Vùng ô chọn: 0.
- **Loại cột:** 10 tính, 5 nhập.
- **Khối cột:** C–F *Căn cứ vào nhu cầu hàng hóa, nguyên liệu, chúng tôi gửi Đơn đặt hàng c*; G–J *Mua Nguyên liệu BTP:*; K–L *Gia công phối trộn BTP:*; M–W *Sang chai đóng gói:*.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 9 cột, Nhập 2 cột.
- **Lấy từ sheet khác trong tệp:** NHÃN MÁC, ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Mã đơn đặt hàng | nhập |  |  |
| C | STT | nhập |  |  |
| D | Mã hàng | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$G:$G,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` |  |
| E | Nhãn/ túi sản phẩm | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$H:$H,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` |  |
| F | Quy cách thùng | tính | `=IFERROR(INDEX('NHÃN MÁC'!$M:$M,MATCH(D12,'NHÃN MÁC'!$A:$A,0)),"") & " Túi/thùng"` | 1 |
| G | Hình ảnh chai/hộp | nhập |  |  |
| K | SL đặt hàng (Thùng) | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$O:$O,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| M | Hình ảnh thùng | nhập |  |  |
| P | (không tên) | tính | `=TODAY()` |  |
| Q | Ghi chú | nhập |  |  |
| S | CHAI/TÚI/XÔ/CAN | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$BT:$BT,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| T | NẮP | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$BU:$BU,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| U | NHÃN | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$BV:$BV,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| V | NDT | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$BW:$BW,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |
| W | THÙNG | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$BX:$BX,MATCH(A10,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 1 |

Ô tính phía trên bảng:

- `G5`: `=A14&A15&A13&A12&A10`
- `M5`: `=today()`

<a id="f31-s17"></a>

## 6.1 CẤU THÀNH THUẾ TỪNG NCC

- **Quy mô:** 4 dòng có chữ, 6 cột có chữ (tới cột F); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 6 nhập.
- **Khối cột:** B–C *tạo ds all các ncc*; D–F *cấu thành thuế của từng ncc*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | tạo ds all các ncc > Tên NCC | nhập |  |  |
| C | tạo ds all các ncc > Nguyên tắc hợp tác | nhập |  |  |
| D | cấu thành thuế của từng ncc > Nd HĐ thể hiện | nhập |  |  |
| E | cấu thành thuế của từng ncc > Cách cấu thành thuế | nhập |  |  |
| F | cấu thành thuế của từng ncc > Ghi chú | nhập |  |  |

<a id="f31-s18"></a>

## Trang tính204

- **Quy mô:** 1 dòng có chữ, 1 cột có chữ (tới cột A); dòng tiêu đề cột: không rõ. Ô công thức: 1. Vùng ô chọn: 0.
- **Loại cột:** 1 tính.
- **Nguồn IMPORTRANGE:** 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo đơn hàng ĐP (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** ĐP.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.
- `A1`: `=IMPORTRANGE("[tệp: 3. XUẤT NHẬP TỒN NL, BTP]","6.1 Xuất kho Theo đơn hàng ĐP!A3:Q")`

<a id="f31-s19"></a>

## BDM TP

- **Quy mô:** 27 dòng có chữ, 7 cột có chữ (tới cột K); dòng tiêu đề cột: 14. Ô công thức: 59. Vùng ô chọn: 0.
- **Loại cột:** 6 tính, 1 nhập.
- **Khối cột:** A *Người lập:*; B *(người)*; C *Bộ phận:*; D *Phòng sản xuất*; E–F *Chức vụ:*; G–K *Trợ lý sản xuất*.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** 12.1 BĐM, 12.2 LSX TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF($B16=""," ",SUBTOTAL(3,$B$15:$B16))` | 1 |
| B | Mã vật tư | tính | `=IFERROR(INDEX('12.1 BĐM'!Y:Y,MATCH($G$7,'12.1 BĐM'!$B:$B,0)),"")` | 3 |
| C | Tên vật tư | tính | `=IFERROR(index('12.1 BĐM'!AV:AV,MATCH($G$7,'12.1 BĐM'!$B:$B,0)),"")` | 9 |
| E | Đơn vị tính | tính | `=if(B16="","","Cái")` |  |
| F | Số lượng/ 1 thành phẩm | tính | `=index('12.1 BĐM'!AK:AK,MATCH($G$7&B16,'12.1 BĐM'!B:B&'12.1 BĐM'!Q:Q,0))` | 8 |
| G | Luồng hoá đơn | tính | `=IFERROR(index('12.1 BĐM'!AW:AW,MATCH($G$7,'12.1 BĐM'!$B:$B,0)),"")` |  |
| H | Ghi chú | nhập |  |  |

Ô tính phía trên bảng:

- `B1`: `=IFERROR(INDEX('12.1 BĐM'!AU:AU,MATCH($G$7,'12.1 BĐM'!$B:$B,0),""),"")`
- `B6`: `=IFERROR(INDEX('12.2 LSX TP'!I:I,MATCH(G7,'12.2 LSX TP'!C:C,0),""),"")`
- `G6`: `=IFERROR(INDEX('12.2 LSX TP'!T:T,MATCH(G7,'12.2 LSX TP'!C:C,0),""),"")`
- `B7`: `=IFERROR(INDEX('12.1 BĐM'!D:D,MATCH($G$7,'12.1 BĐM'!$B:$B,0),""),"")`
- `B8`: `=IFERROR(INDEX('12.1 BĐM'!E:E,MATCH($G$7,'12.1 BĐM'!$B:$B,0),""),"")`
- `G8`: `=index('12.1 BĐM'!I:I,MATCH($G$7,'12.1 BĐM'!B:B,0))`
- `B9`: `=IFERROR(INDEX('12.1 BĐM'!F:F,MATCH($G$7,'12.1 BĐM'!$B:$B,0),""),"")`
- `G9`: `=index('12.1 BĐM'!N:N,MATCH($G$7,'12.1 BĐM'!B:B,0))`

<a id="f31-s20"></a>

## Bản sao của DS NHẬN HÀNG

- **Quy mô:** 19 dòng có chữ, 18 cột có chữ (tới cột U); dòng tiêu đề cột: 3. Ô công thức: 216. Vùng ô chọn: 2.
- **Loại cột:** 15 tính, 3 nhập.
- **Khối cột:** A *Tài xế:*; B–C *(người)*; D–F *Số xe:*; G–S *Tải trọng:*; T *Yamato*; U *(tên công ty) , (địa chỉ)*.
- **Lấy từ sheet khác trong tệp:** DS GĐNK, TỔNG PYC, ĐIỀU PHỐI.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** DANH SÁCH TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Tài xế: > STT | nhập |  |  |
| B | MÃ HH | tính | `=IF(I4="","",INDEX('TỔNG PYC'!G:G,match(I4,'TỔNG PYC'!C:C,0)))` |  |
| C | TÊN SP | tính | `=IF(I4="","",INDEX('TỔNG PYC'!H:H,match(I4,'TỔNG PYC'!C:C,0)))` |  |
| D | Số xe: > PHÁP LÝ | tính | `=IF(I4="","",INDEX('TỔNG PYC'!J:J,match(I4,'TỔNG PYC'!C:C,0)))` |  |
| E | SL thùng | tính | `=IF(I4="","",L4/O4)` | 2 |
| F | SL thành phẩm | tính | `=L4` | 1 |
| G | Tải trọng: > Ghi chú | tính | `=IF(I4="","",INDEX('DS GĐNK'!Z:Z,MATCH(I4&$M$1,'DS GĐNK'!E:E&'DS GĐNK'!X:X,0)))` |  |
| H | Tải trọng: > THÔNG TIN NHẬN | tính | `=INDEX(U:U,MATCH($K$1,T:T,0))` |  |
| I | Tải trọng: > GÁN MÃ ĐƠN | nhập |  |  |
| J | Tải trọng: > MÃ HH | tính | `=B4` |  |
| K | Tải trọng: > TRẠNG THÁI ĐƠN | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!Z:Z,match($I4,'ĐIỀU PHỐI'!$C:$C,0)),"")`; chọn từ vùng `'DS GĐNK'!$C$3:$C856` | 1 |
| L | Tải trọng: > SL ĐƠN HÀNG | tính | `=IF(I4="","",INDEX('DS GĐNK'!Y:Y,MATCH(I4&$M$1,'DS GĐNK'!E:E&'DS GĐNK'!X:X,0)))` | 1 |
| M | Tải trọng: > Đơn vị thể tích | tính | `=IF(RIGHT(TRIM(N4),2)="kg", "gr", IF(RIGHT(TRIM(N4),2)="gr", "gr", IF(RIGHT(TRIM(N4),1)="L", "ml", IF(RIGHT(TRIM(N4),2)="ml", "ml", ""))))`; chọn từ vùng `'DS GĐNK'!$X$3:$X856` |  |
| N | Tải trọng: > Quy cách SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| O | Tải trọng: > Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| P | Tải trọng: > TỔNG BTP ĐƠN | tính | `=IFNA(concatenate(if(or(iserror(search("*ml*",N4))=false,iserror(search("*gr*",N4))=false),(REGEXEXTRACT(N4,"\d+")/1000)*O4,(REGEXEXTRACT(N4,"\d+"))*O4)," ",if(iserror(search("*l*",N4))=false,"lít","kg")))` |  |
| Q | (không tên) | tính | `=IFNA(E4*if(or(iserror(search("*ml*",N4))=false,iserror(search("*gr*",N4))=false),(REGEXEXTRACT(N4,"\d+")/1000)*O4,(REGEXEXTRACT(N4,"\d+"))*O4))` | 1 |
| T | Yamato > ADU | nhập |  |  |

Ô tính phía trên bảng:

- `E1`: `=TODAY()+1`
- `H2`: `=Q3`
- `Q3`: `=subtotal(109,Q4:Q18)`

<a id="f31-s21"></a>

## DS GĐNK

- **Quy mô:** 3 dòng có chữ, 25 cột có chữ (tới cột Z); dòng tiêu đề cột: 1. Ô công thức: 1. Vùng ô chọn: 0.
- **Loại cột:** 24 nhập, 1 tính.
- **Nguồn IMPORTRANGE:** DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI › PHIẾU ĐỀ NGHỊ NHẬP KHO (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** KHO.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","PHIẾU ĐỀ NGHỊ NHẬP KHO!A3:z")` |  |
| B | KHO NHẬP | nhập |  |  |
| C | NCC | nhập |  |  |
| D | NGÀY NHẬP KHO | nhập |  |  |
| E | MÃ ĐƠN ĐẶT HÀNG | nhập |  |  |
| F | Mã Hàng | nhập |  |  |
| G | TÊN HÀNG | nhập |  |  |
| H | TÊN PHÁP LÝ | nhập |  |  |
| I | ĐVT | nhập |  |  |
| J | SL NHẬN | nhập |  |  |
| K | ĐƠN GIÁ | nhập |  |  |
| L | Ghi chú | nhập |  |  |
| M | ĐỦ DK NHẬN HÀNG | nhập |  |  |
| N | Cấu thành thành phẩm (thuế) | nhập |  |  |
| O | Thành Phẩm (Pháp lý Thuế) | nhập |  |  |
| P | Trạng thái | nhập |  |  |
| Q | công thức | nhập |  |  |
| R | công thức | nhập |  |  |
| T | (người) NOTE | nhập |  |  |
| U | QUY CÁCH SẢN PHẨM | nhập |  |  |
| V | QUY CÁCH THÙNG | nhập |  |  |
| W | Màu BTP | nhập |  |  |
| X | Ngày thực nhận (HL xuất kho) | nhập |  |  |
| Y | SL nhận | nhập |  |  |
| Z | Ghi chú | nhập |  |  |

<a id="f31-s22"></a>

## ngưng đơn

- **Quy mô:** 15 dòng có chữ, 96 cột có chữ (tới cột DE); dòng tiêu đề cột: 1. Ô công thức: 195. Vùng ô chọn: 7.
- **Loại cột:** 73 nhập, 15 tính, 8 chọn.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ, TỔNG PYC, ĐỊNH MỨC VTBB.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BBXN, TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C2="","",SUBTOTAL(3,$C2:C$5))` |  |
| B | Nhà Máy | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | tính | `=index('TỔNG PYC'!$D:$V,match($C2,'TỔNG PYC'!$C:$C,0))` |  |
| E | Trạng thái duyệt nhãn | nhập |  |  |
| F | Mã hàng | nhập |  |  |
| G | Mã Hàng | nhập |  |  |
| H | Tên hàng | nhập |  |  |
| I | Phân loại | nhập |  |  |
| J | Tên pháp lý | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Màu btp | nhập |  |  |
| M | ĐVT | nhập |  |  |
| N | Quy cách thùng | nhập |  |  |
| O | SLTP/Thùng | nhập |  |  |
| P | Sl thành phẩm (gồm khuyến mãi) | nhập |  |  |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất | nhập |  |  |
| W | Thông tin khách hàng | tính | `=index('TỔNG PYC'!AW:AW,match($C2,'TỔNG PYC'!$C:$C,0))` |  |
| Y | NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K:$K` |  |
| Z | Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã có hàng, chờ kq test ngoại ... |  |
| AA | Ngày NCC xác nhận đủ NVL | nhập |  |  |
| AB | Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AC | số lượng chưa sx đơn vị chai/gói/can | tính | `=P2` |  |
| AD | Số lượng thành phẩm đủ nvl sản xuất | nhập |  |  |
| AE | Ngày sẵn kho NCC | nhập |  |  |
| AF | Lệnh sx | nhập |  |  |
| AG | Ngày lần 1 | nhập |  |  |
| AH | Sl lần 1 | nhập |  |  |
| AI | Ngày lần 2 | nhập |  |  |
| AJ | Sl lần 2 | nhập |  |  |
| AK | Ngày lần 3 | nhập |  |  |
| AL | Sl lần 3 | nhập |  |  |
| AM | Thành phẩm sẵn kho NCC chưa nhận | nhập |  |  |
| AO | Kế hoạch số lượng nhận | nhập |  |  |
| AP | Kế hoạch ngày nhận | nhập |  |  |
| AQ | Xe + tài xế nhận | nhập |  |  |
| AR | Số lô NCC khác: nhập Dego: công thức | nhập |  |  |
| AS | Date | nhập |  |  |
| AT | Phiếu xuất kho | nhập |  |  |
| AU | Sl đã nhận | nhập |  |  |
| AV | Lịch sử nhận hàng | nhập |  |  |
| AW | SL còn lại sẵn kho ncc/ thùng = Tổng sl đã SX của NM - SL đã nhận | nhập |  |  |
| AX | Ghi chú\ của điều phối | nhập |  |  |
| AZ | Lab kiểm mẫu trước khi giao hàng | tính | `=INDEX(IMPORTRANGE("[tệp: <ID>]","DATA KIỂM SOÁT CHẤT LƯỢNG TP!Ai:Ai"` |  |
| BA | Đủ điều kiện gửi đơn NCC | tính | `=if(and(BB2="duyệt",BD2="duyệt",BI2="duyệt",BF2="Đã xử lí giá"),"Đủ điều kiện","Không đủ điều kiện")` |  |
| BB | VTBB (người) | chọn | chọn: Chờ duyệt, Duyệt, Hủy, Chưa đủ TT duyệt, Hàng xử ly lại |  |
| BC | Ngày duyệt | nhập |  |  |
| BD | QLSX (người) | chọn | chọn: Chờ duyệt, Duyệt, Hủy, Chưa đủ TT duyệt, Hàng xử ly lại |  |
| BE | Ngày duyệt | nhập |  |  |
| BF | Xử lí giá vốn (người) | chọn | chọn: Chưa xử lí giá, Đã xử lí giá, Chưa có giá vốn, Chưa có giá bán, Hàng xử lý lại, Chưa đủ BTP, Chưa có công thức lab, Đã có giá, chờ Lab phản hồi, KD huỷ đơn, Chưa có thông tin công thức đơn hàng từ KD, NCC báo hết BTP |  |
| BG | Ghi chú | tính | `=K8&" "&L8&" "&"26/01/2026"& " "&"KD cập nhật giá bán sau"` | 7 |
| BH | Ghi chú (người) (BTP) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin |  |
| BI | Pháp lý (người) | tính | `=iferror(index('PHÁP LÝ'!$AT:$AT,match(C2,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin |  |
| BJ | Yêu cầu lùi date (người) | tính | `=iferror(index('PHÁP LÝ'!$AW:$AW,match($C2,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin |  |
| BK | Ngày duyệt nhãn | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: <ID>]","HL 2 MÃ BBXN!$C:$C"` |  |
| BM | Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | nhập |  |  |
| BN | Thuế | nhập |  |  |
| BO | Điều chỉnh định mức cấu thành sau khi gửi duyệt | nhập |  |  |
| BP | Ghi chú gửi ncc | nhập |  |  |
| BQ | Yc ncc xuất mẫu | nhập |  |  |
| BR | Cấu thành gửi NCC | nhập |  |  |
| BS | Thuế | nhập |  |  |
| BT | Chai/Xô/Can | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$H:$H,match($G2,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` |  |
| BU | Nắp | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$I:$I,match($G2,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BV | Nhãn/Túi | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$J:$J,match(G2,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BW | NDT | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$K:$K,match(G2,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BX | Thùng | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$M:$M,match(G2,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| BY | VTBB khác | nhập |  |  |
| CA | Trạng thái BTP | nhập |  |  |
| CB | Ghi chú BTP | nhập |  |  |
| CC | Mã btp ncc | nhập |  |  |
| CD | Tồn trước | nhập |  |  |
| CE | Xuất | nhập |  |  |
| CF | Tồn sau | nhập |  |  |
| CG | Lượng tối thiếu | nhập |  |  |
| CJ | Trạng thái VTBB | chọn | chọn: Chờ duyệt, CHƯA đủ VTBB, Đã bàn giao, Đã CÓ đủ VTBB, Đã xuất phiếu, Hàng xử lý |  |
| CK | Ghi chú VTBB | nhập |  |  |
| CL | Chai/Xô/Can | nhập |  |  |
| CM | Nắp | nhập |  |  |
| CN | Nhãn/Túi | nhập |  |  |
| CO | NDT | nhập |  |  |
| CP | Thùng | nhập |  |  |
| CR | Đã nhập vào LỊCH CỦA (người)" | nhập |  |  |
| CT | Ghi chú ngày gửi đơn NCC | nhập |  |  |
| CU | GHI CHÚ BẢO MẬT CỦA ĐIỀU PHỐI | nhập |  |  |
| CW | Gửi phiếu dn tp | nhập |  |  |
| DA | Chai/Xô/Can | nhập |  |  |
| DB | Nắp | nhập |  |  |
| DC | Nhãn/Túi | nhập |  |  |
| DD | NDT | nhập |  |  |
| DE | Thùng | nhập |  |  |

<a id="f31-s23"></a>

## Trang tính197

- **Quy mô:** 31 dòng có chữ, 22 cột có chữ (tới cột V); dòng tiêu đề cột: 1. Ô công thức: 0. Vùng ô chọn: 2.
- **Loại cột:** 20 nhập, 2 chọn.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| B | Mã đơn đặt hàng (po) | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Mã hàng | nhập |  |  |
| E | Tên hàng | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | Quy cách thùng | nhập |  |  |
| H | SLTP/Thùng | nhập |  |  |
| I | Sl thành phẩm (gồm khuyến mãi) | nhập |  |  |
| J | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| K | Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã có hàng, chờ kq test ngoại ... |  |
| L | Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| M | số lượng chưa sx đơn vị chai/gói/can | nhập |  |  |
| N | Ngày sẵn kho NCC | nhập |  |  |
| O | TRẠNG THÁI HOÁ ĐƠN NHẬN HÀNG | nhập |  |  |
| P | Ngày lần 1 | nhập |  |  |
| Q | Sl lần 1 | nhập |  |  |
| R | Ngày lần 2 | nhập |  |  |
| S | Sl lần 2 | nhập |  |  |
| T | Ngày lần 3 | nhập |  |  |
| U | Sl lần 3 | nhập |  |  |
| V | Thành phẩm sẵn kho NCC chưa nhận | nhập |  |  |

<a id="f31-s24"></a>

## CTHUC BASEL

- **Quy mô:** 334 dòng có chữ, 10 cột có chữ (tới cột N); dòng tiêu đề cột: 2. Ô công thức: 283. Vùng ô chọn: 0.
- **Loại cột:** 7 nhập, 3 tính.
- **Lấy từ sheet khác trong tệp:** TỔNG PYC.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** ĐP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | 1. QUẢN LÝ CÔNG THỨC BASEL > STT | nhập |  |  |
| B | 1. QUẢN LÝ CÔNG THỨC BASEL > Người phụ trách | nhập |  |  |
| C | 1. QUẢN LÝ CÔNG THỨC BASEL > NHÀ CUNG CẤP | nhập |  |  |
| D | 1. QUẢN LÝ CÔNG THỨC BASEL > MÃ HÀNG | nhập |  |  |
| E | 1. QUẢN LÝ CÔNG THỨC BASEL > TÊN HÀNG | tính | `=INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","THÔNG TIN ĐP!G:G"` | 95 |
| F | 1. QUẢN LÝ CÔNG THỨC BASEL > TÊN PHÁP LÝ | tính | `=INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","THÔNG TIN ĐP!I:I"` | 99 |
| G | 1. QUẢN LÝ CÔNG THỨC BASEL > MÀU BTP | tính | `=IFERROR(index('TỔNG PYC'!L:L,MATCH(D232,'TỔNG PYC'!G:G,0)),"")` |  |
| H | 1. QUẢN LÝ CÔNG THỨC BASEL > PHÂN NHÓM CÙNG RUỘT | nhập |  |  |
| I | 1. QUẢN LÝ CÔNG THỨC BASEL > CHECK | nhập |  |  |
| J | 1. QUẢN LÝ CÔNG THỨC BASEL > Ghi chú | nhập |  |  |

<a id="f31-s25"></a>

## Trang tính196

- **Quy mô:** 11 dòng có chữ, 9 cột có chữ (tới cột J); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.

<a id="f31-s26"></a>

## DEGO ORGANIC

- **Quy mô:** 926 dòng có chữ, 23 cột có chữ (tới cột W); dòng tiêu đề cột: 2. Ô công thức: 13556. Vùng ô chọn: 2.
- **Loại cột:** 19 tính, 2 chọn, 2 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 13 cột, Nhập 2 cột.
- **Lấy từ sheet khác trong tệp:** HOÀN THÀNH, ĐIỀU PHỐI.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Nơi SX | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$B:$B"` | 567 |
| B | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > Trạng thái của Điều phối | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Z:$Z"` | 917 |
| C | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > Trạng thái NM | chọn | chọn: Chưa đóng, Đã đóng, Hoàn thành |  |
| D | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > Cập nhật cho nhà máy | chọn | chọn: Chưa, Rồi, Huỷ |  |
| E | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > MÃ | nhập |  |  |
| F | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > Ngày KD đặt hàng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!d:d"` | 887 |
| G | CHỈNH SHEET NÀY GOM VÀO THEO DÕI XNT TP > Thương hiệu | tính | `=IFERROR(INDEX('ĐIỀU PHỐI'!$F:$F,MATCH(E3,'ĐIỀU PHỐI'!$C:$C,0)),"")` | 2 |
| H | Ngày YC sẵn kho | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Q:$Q"` | 908 |
| I | X | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!G:G"` | 907 |
| J | Tên hàng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!H:H"` | 908 |
| K | Tên pháp lý | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!J:J"` | 908 |
| L | Dòng công thức | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!K:K"` | 908 |
| M | ĐVT | nhập |  |  |
| N | Quy cách | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!N:N"` | 444 |
| O | SL ĐẶT (Ko sử dụng cột này) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!O:O"` | 917 |
| P | SL thùng CÒN LẠI CÀN NM SX | tính | `=O221` | 34 |
| Q | Tiến độ ĐP cập nhật cho KD | tính | `=iferror(index('ĐIỀU PHỐI'!AE:AE,match($E3,'ĐIỀU PHỐI'!$C:$C,0)),index('HOÀN THÀNH'!AE:AE,match($E3,'HOÀN THÀNH'!$C:$C,0)))` |  |
| R | Ghi chú của KD | tính | `=F160-H160` | 3 |
| S | Điều kiện duyệt đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$BA:$BA"` | 799 |
| T | Lấy chẵn hoặc tròn thùng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$S:$S"` | 912 |
| U | Trạng thái VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CK:$CK"` | 852 |
| V | Trạng thái BTP | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CL:$CL"` | 852 |
| W | Diễn giải biến động kế hoạch sản xuất | tính | `=index('ĐIỀU PHỐI'!$AB:$AB,match($E3,'ĐIỀU PHỐI'!$C:$C,0))` |  |

<a id="f31-s27"></a>

## Dữ liệu đơn hàng chưa sẵn kho v

- **Quy mô:** 506 dòng có chữ, 40 cột có chữ (tới cột AO); dòng tiêu đề cột: 2. Ô công thức: 1546. Vùng ô chọn: 3.
- **Loại cột:** 32 nhập, 5 tính, 3 chọn.
- **Lấy từ sheet khác trong tệp:** TỔNG PYC.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** KHO.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > STT | tính | `=IF(C6="","",SUBTOTAL(3,$C$6:C6))` | 1 |
| B | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > NCC đề xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Mã đơn đặt hàng (po) | nhập |  |  |
| D | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày yêu cầu | tính | `=index('TỔNG PYC'!$D:$V,match($C3,'TỔNG PYC'!$C:$C,0))` |  |
| E | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Trạng thái duyệt nhãn | nhập |  |  |
| F | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Thương hiệu | nhập |  |  |
| G | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Mã hàng | nhập |  |  |
| H | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Tên hàng | nhập |  |  |
| I | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Phân loại | nhập |  |  |
| J | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Tên pháp lý | nhập |  |  |
| K | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Công thức | nhập |  |  |
| L | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Màu btp | nhập |  |  |
| M | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > ĐVT | nhập |  |  |
| N | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Quy cách thùng | nhập |  |  |
| O | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > SLTP/Thùng | nhập |  |  |
| P | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Sl thành phẩm (gồm khuyến mãi) | nhập |  |  |
| Q | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > SL mẫu kinh doanh cần | nhập |  |  |
| S | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Yêu cầu khác | nhập |  |  |
| T | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Số ngày sản xuất | nhập |  |  |
| W | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Thông tin khách hàng | tính | `=index('TỔNG PYC'!AW:AW,match($C3,'TỔNG PYC'!$C:$C,0))` |  |
| Y | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| Z | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã có hàng, chờ kq test ngoại ... |  |
| AA | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày NCC xác nhận đủ NVL | nhập |  |  |
| AB | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AC | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > số lượng chưa sx đơn vị chai/gói/can | tính | `=P3` | 4 |
| AD | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Số lượng thành phẩm đủ nvl sản xuất | nhập | ô gõ phép tính số (không chép số) | 4 |
| AE | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày sẵn kho NCC | nhập |  |  |
| AF | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > TRẠNG THÁI HOÁ ĐƠN NHẬN HÀNG | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","PHIẾU ĐỀ NGHỊ NHẬP KHO!$N:$N"` | 112 |
| AG | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày lần 1 | nhập |  |  |
| AH | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Sl lần 1 | nhập | ô gõ phép tính số (không chép số) | 1 |
| AI | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày lần 2 | nhập |  |  |
| AJ | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Sl lần 2 | nhập | ô gõ phép tính số (không chép số) | 2 |
| AK | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Ngày lần 3 | nhập |  |  |
| AL | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Sl lần 3 | nhập | ô gõ phép tính số (không chép số) | 1 |
| AM | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > Thành phẩm sẵn kho NCC chưa nhận | nhập |  |  |
| AN | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > (người) kiểm tồn kho hoá đơn | nhập |  |  |
| AO | Xem cột AC: TẤT CẢ ĐƠN HÀNG CHƯA LẤY HOÁ ĐƠN CẦN T > (người) kiểm tồn kho hoá đơn | nhập |  |  |

<a id="f31-s28"></a>

## Sự cố phát sinh

- **Quy mô:** 1 dòng có chữ, 0 cột có chữ (tới cột A); dòng tiêu đề cột: không rõ. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** .

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|

<a id="f31-s29"></a>

## CTHUC AN NÔNG

- **Quy mô:** 3 dòng có chữ, 10 cột có chữ (tới cột J); dòng tiêu đề cột: 2. Ô công thức: 1. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập, 1 tính.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > STT | nhập |  |  |
| B | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > Người phụ trách | nhập |  |  |
| C | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > NHÀ CUNG CẤP | nhập |  |  |
| D | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > MÃ HÀNG | nhập |  |  |
| E | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > TÊN HÀNG | tính | `=IFERROR(INDEX('TỔNG'!F:F,match($AC3,'TỔNG'!$B:$B,0)),"")` |  |
| F | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > TÊN PHÁP LÝ | nhập |  |  |
| G | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > MÀU BTP | nhập |  |  |
| H | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > PHÂN NHÓM CÙNG RUỘT | nhập |  |  |
| I | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > CHECK | nhập |  |  |
| J | 2. QUẢN LÝ CÔNG THỨC AN NÔNG > Ghi chú | nhập |  |  |

<a id="f31-s30"></a>

## Bản sao của ĐIỀU PHỐI

- **Quy mô:** 1001 dòng có chữ, 124 cột có chữ (tới cột EI); dòng tiêu đề cột: 6. Ô công thức: 2289. Vùng ô chọn: 9.
- **Loại cột:** 82 nhập, 33 tính, 9 chọn.
- **Khối cột:** D–I *Drive quản lý điều phối thành phẩm cũ: 1. QUẢN LÝ SẢN XUẤT*; J–X *ĐƠN HÀNG GENOL- BC PEST*; Y–BD *ĐIỀU PHỐI THÀNH PHẢM*; BE–BO *KẾ HOẠCH NHẬN HÀNG ĐIỀU PHỐI NHẬP*; BP–BV *KIỂM DUYỆT*; BW–BZ *Chưa có công thức lab cập nhật 7-8/10/2025 Lab cập nhật công thức 9/10*; CA–CB *(người)*; CC–CE *CẤU THÀNH BẢO MẬT ĐIỀU PHỐI NHẬP*; CF–CP *THÔNG TIN GỬI NCC ĐIỀU PHỐI NHẬP*; CQ–CY *THÔNG TIN BTP TỒN KHO ĐIỀU PHỐI NHẬP*; CZ–DG *THÔNG TIN VTBB TỒN KHO VTBB NHẬP*; DH–DP *(người) NOTE*; DQ–EI *MÃ VẬT TƯ*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập (*) 25 cột, Nhập 25 cột, Công thức 17 cột, Tự động 17 cột, Công thức (*) 16 cột, Chọn (*) 2 cột.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ, Trang tính204, TỔNG PYC, ĐỊNH MỨC VTBB.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BBXN, DANH SÁCH TỔNG, DEGO ORGANIC, HL 2 MÃ BBXN, KHO, XUẤT HÀNG TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C7="","",SUBTOTAL(3,$C$7:C7))` |  |
| B | NCC đề xuất | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | tính | `=index('TỔNG PYC'!$D:$V,match($C7,'TỔNG PYC'!$C:$C,0))` |  |
| E | Trạng thái duyệt nhãn | nhập |  |  |
| F | Thương hiệu | nhập |  |  |
| G | Mã hàng | nhập |  |  |
| H | Tên hàng | nhập |  |  |
| I | Phân loại | nhập |  |  |
| J | Tên pháp lý | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Màu btp | nhập |  |  |
| M | ĐVT | nhập |  |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | nhập |  |  |
| P | Sl thành phẩm (gồm khuyến mãi) | tính | `=O9*N9` |  |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất | nhập |  |  |
| W | Thông tin khách hàng | tính | `=index('TỔNG PYC'!AW:AW,match($C7,'TỔNG PYC'!$C:$C,0))` |  |
| Y | NCC sản xuất thực tế | chọn | chọn từ vùng `'DANH MỤC'!$K$3:$K$43` |  |
| Z | Trạng thái đơn | chọn | chọn: Bổ sung Pháp lý, Chờ phương án, Chưa có lịch SX, Chưa gửi đơn, Đã có lịch SX, Đang nhận hàng, Hàng sẵn kho, Hoàn thành, Hủy đơn, Tạm ngưng, TP lẽ tồn kho NCC, Chờ nhập kho NL/BTP, Kiểm tra nhãn, Chờ Ký BB nhãn, Thành phẩm dỡ dang, Đã lấy hàng, chờ kq test ngoạ ... |  |
| AA | Ngày NCC xác nhận đủ NVL | nhập |  |  |
| AB | Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AD | SL Lấy mẫu (chai/gói) | nhập |  |  |
| AE | SL KD đặt hàng (chai/gói) | tính | `=P7` |  |
| AF | TC SL Gửi NCC (chai/gói) | tính | `=AE7+AD7` |  |
| AG | TC SL NCC thực sản xuất (chai/gói) | tính | `=AV7+AY7+BB7` |  |
| AH | SL Còn lại NCC chưa SX (chai/gói) | tính | `=AF7-AG7` |  |
| AI | Cảnh báo | tính | `=IF(AH7>0,"CHƯA NHẬN HẾT",IF(AH7=0,"NHẬN ĐỦ ĐH","NHẬN VƯỢT ĐH"))` |  |
| AJ | Ngày sẵn kho NCC | tính | `=IF(AI7>0,"Chưa nhận hết",IF(AI7=0,"NHẬN ĐỦ ĐH","Nhận vượt ĐH"))` |  |
| AK | TRẠNG THÁI HOÁ ĐƠN NHẬN HÀNG | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: DRIVE CẬP NHẬT THÔNG TIN GIÁ VỐN TỪ ĐIỀU PHỐI]","PHIẾU ĐỀ NGHỊ NHẬP KHO!$N:$N"` | 58 |
| AM | Ngày lần 1 | nhập |  |  |
| AN | SL lần 1 (chai/gói) | nhập | ô gõ phép tính số (không chép số) |  |
| AO | Ngày lần 2 | nhập |  |  |
| AP | SL lần 2 (chai/gói) | nhập |  |  |
| AQ | Ngày lần 3 | nhập |  |  |
| AR | Sl lần 3 (chai/gói) | nhập |  |  |
| AS | Thành phẩm sẵn kho NCC chưa nhận | nhập |  |  |
| AU | NGÀY LẦN 1 | nhập |  |  |
| AV | SL LẦN 1 (chai/gói) | nhập |  |  |
| AW | MÃ LÔ | nhập |  |  |
| AX | NGÀY LẦN 2 | nhập |  |  |
| AY | SL LẦN 2 (chai/gói) | nhập |  |  |
| AZ | MÃ LÔ | nhập |  |  |
| BA | NGÀY LẦN 3 | nhập |  |  |
| BB | SL LẦN 1 (chai/gói) | nhập |  |  |
| BC | MÃ LÔ | nhập |  |  |
| BE | SL gửi đơn đặt hàng NCC | nhập | ô gõ phép tính số (không chép số) |  |
| BF | Kế hoạch ngày nhận | nhập |  |  |
| BG | Xe + tài xế nhận | nhập |  |  |
| BH | Số lô NCC khác: nhập Dego: công thức | nhập |  |  |
| BI | Date | nhập |  |  |
| BJ | Phiếu xuất kho | nhập |  |  |
| BK | Sl đã nhận | nhập | ô gõ phép tính số (không chép số) |  |
| BL | Lịch sử nhận hàng | nhập |  |  |
| BM | SL còn lại sẵn kho ncc/ thùng = Tổng sl đã SX của NM - SL đã nhận | nhập |  |  |
| BN | Ghi chú\ của điều phối | nhập |  |  |
| BP | Lab kiểm mẫu trước khi giao hàng | nhập |  |  |
| BQ | Đủ điều kiện gửi đơn NCC | tính | `=if(and(BR7="duyệt",BT7="duyệt",BY7="duyệt",BV7="Đã xử lí giá"),"Đủ điều kiện","Không đủ điều kiện")` |  |
| BR | VTBB (người) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BS | Ngày duyệt | nhập |  |  |
| BT | QLSX (người) | chọn | chọn từ vùng `'DANH MỤC'!$M:$M` |  |
| BU | Ngày duyệt | nhập |  |  |
| BV | Xử lí giá vốn (người) | chọn | chọn: Chưa xử lí giá, Đã xử lí giá, Chưa có giá vốn, Chưa có giá bán, Hàng xử lý lại, Chưa đủ BTP, Chưa có công thức lab, Đã có giá, chờ Lab phản hồi, KD huỷ đơn, Chưa có thông tin công thức đơn hàng từ KD, NCC báo hết BTP |  |
| BW | Ghi chú | nhập |  |  |
| BX | Ghi chú (người) (BTP) | chọn | chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BY | Pháp lý (người) | tính | `=iferror(index('PHÁP LÝ'!$AT:$AT,match(C7,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| BZ | Yêu cầu lùi date (người) | tính | `=iferror(index('PHÁP LÝ'!$AW:$AW,match($C7,'PHÁP LÝ'!$C:$C,0)),"")`; chọn: BTP Dego, BTP NCC, Chưa có thông tin, BTP NCC (đã thanh toán trước) |  |
| CA | Kiểm tồn NL/BTP | tính | `=IFERROR(INDEX(IMPORTRANGE("[tệp: <ID>]","HL 2 MÃ BBXN!$C:$C"` | 1 |
| CC | Nội Bộ (ghi chi tiết để xác định giá vốn sản phẩm) | nhập |  |  |
| CD | Thuế | nhập |  |  |
| CE | Điều chỉnh định mức cấu thành sau khi gửi duyệt | nhập |  |  |
| CF | Ghi chú gửi ncc | nhập |  |  |
| CG | Yc ncc xuất mẫu | nhập |  |  |
| CH | Cấu thành gửi NCC | nhập |  |  |
| CI | Thuế | nhập |  |  |
| CJ | Chai/Xô/Can | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$H:$H,match($G7,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` |  |
| CK | Nắp | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$I:$I,match($G7,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| CL | Nhãn/Túi | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$J:$J,match(G7,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| CM | NDT | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$K:$K,match(G7,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| CN | Thùng | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$M:$M,match(G7,'ĐỊNH MỨC VTBB'!$B:$B,)),"")` |  |
| CO | VTBB khác | tính | `=IFERROR(index('ĐỊNH MỨC VTBB'!$N:$N,match($G11,'ĐỊNH MỨC VTBB'!$B:$B,0)),"")` |  |
| CQ | Trạng thái BTP | chọn | chọn: Chờ phối, Thiếu, Có, Đang Kiểm Tra, Lỗi gia công |  |
| CR | Ghi chú BTP | nhập |  |  |
| CS | Mã btp ncc | nhập |  |  |
| CT | Tồn trước | nhập |  |  |
| CU | Xuất | nhập |  |  |
| CV | Tồn sau | nhập |  |  |
| CW | Lượng tối thiếu | nhập |  |  |
| CZ | Trạng thái VTBB | chọn | chọn: Chờ duyệt, CHƯA đủ VTBB, Đã bàn giao, Đã CÓ đủ VTBB, Đã xuất phiếu, Hàng xử lý |  |
| DA | Ghi chú VTBB | nhập |  |  |
| DB | Chai/Xô/Can | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AR:$AR"` | 3 |
| DC | Nắp | nhập |  |  |
| DD | Nhãn/Túi | tính | `=iferror(index(importrange("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","'XUẤT HÀNG TP'!$AQ:$AQ"` | 1 |
| DE | NDT | nhập |  |  |
| DF | Thùng | nhập |  |  |
| DH | Đã nhập vào LỊCH CỦA (người)" | tính | `=IF(OR($Y9="Agama",$Y9="Niềm Tin Việt",$Y9="Dego Đồng Tháp"), IFERROR(INDEX(' DEGO ORGANIC'!$D:$D,MATCH($C9,' DEGO ORGANIC'!$E:$E,0)),"Chưa nhập vào lịch của (người)"),"Không phải NCC cần xem")` |  |
| DJ | Ghi chú ngày gửi đơn NCC | nhập |  |  |
| DK | GHI CHÚ BẢO MẬT CỦA ĐIỀU PHỐI | nhập |  |  |
| DM | Chuyển đơn qua QPDL | nhập |  |  |
| DN | Số ngày trễ đơn | tính | `=today()-Q7` |  |
| DQ | Chai/Xô/Can | nhập |  |  |
| DR | Nắp | nhập |  |  |
| DS | Nhãn/Túi | nhập |  |  |
| DT | NDT | nhập |  |  |
| DU | Thùng | nhập |  |  |
| DV | Cảnh báo duyệt VTBB | tính | `=IF(AND(or(BR17="Chờ duyệt",BR17="Chờ thông tin"),(TODAY()-D17)>1),"Cần duyệt","")` |  |
| DW | Cảnh báo duyệt Pháp lý | tính | `=IF(AND(or(BY17="Chờ duyệt",BY17="Chưa đủ TT duyệt"),(TODAY()-D17)>1),"Cần duyệt","")` |  |
| DX | Cảnh báo duyệt QLSX | tính | `=IF(AND(or(BT17="Chờ duyệt",BT17="Chưa đủ TT duyệt"),(TODAY()-D17)>1),"Cần duyệt","")` |  |
| DY | Cảnh báo xử lý giá vốn | tính | `=IF(AND(or(BV17="Chưa xử lí giá",BV17="Chưa có giá vốn"),(TODAY()-D17)>1),"Cần duyệt","")` |  |
| DZ | Cảnh báo gửi đơn | tính | `=IF(AND(Z17="Chưa gửi đơn",(TODAY()-D17)>1),"Cần gửi đơn","")` |  |
| EA | Cảnh báo lịch sản xuất | tính | `=IF(AND(Z17="Chưa có lịch SX",(TODAY()-D17)>2),"Cần chốt lịch","")` |  |
| EB | Cảnh báo sắp đến ngày có hàng | nhập |  |  |
| EC | Cảnh báo thời gian đóng hàng trễ lịch KD | nhập |  |  |
| ED | Cảnh báo thời gian lấy hóa đơn kể từ ngày sẵn kho | nhập |  |  |
| EE | Cảnh báo sự cố (nếu có) | nhập |  |  |
| EF | Mã BTP | tính | `=INDEX('Trang tính204'!$Q$5:$Q1001, MATCH(C7, 'Trang tính204'!$D$5:$D1001, 0))` | 5 |
| EG | Mã VTBB | nhập |  |  |
| EH | Ghi chú | nhập |  |  |
| EI | Hiện trạng BDM ( Ngày hoàn thành) | nhập |  |  |

Ô tính phía trên bảng:

- `AD5`: `=SUBTOTAL(9,AD7:AD1001)`
- `AE5`: `=SUBTOTAL(9,AE7:AE1001)`
- `AF5`: `=SUBTOTAL(9,AF7:AF1001)`
- `AG5`: `=SUBTOTAL(9,AG7:AG1001)`
- `AH5`: `=SUBTOTAL(9,AH7:AH1001)`
- `AM5`: `=SUBTOTAL(9,AM7:AM1001)`
- `AN5`: `=SUBTOTAL(9,AN7:AN1001)`
- `AO5`: `=SUBTOTAL(9,AO7:AO1001)`

<a id="f31-s31"></a>

## DATA LAB KIỂM TP

- **Quy mô:** 754 dòng có chữ, 22 cột có chữ (tới cột V); dòng tiêu đề cột: không rõ. Ô công thức: 7242. Vùng ô chọn: 0.
- **Loại cột:** 22 tính.
- **Nguồn IMPORTRANGE:** `<ID>` › DATA KIỂM SOÁT CHẤT LƯỢNG TP (2 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** TP.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f31-s32"></a>

## 3. NXC THỰC TẾ

- **Quy mô:** 998 dòng có chữ, 20 cột có chữ (tới cột T); dòng tiêu đề cột: 3. Ô công thức: 1116. Vùng ô chọn: 2.
- **Loại cột:** 12 nhập, 5 tính, 3 chọn.
- **Khối cột:** A–H *CHI TIẾT NHẬP XUẤT TP*; I–S *TỔNG CỘNG*; T *Nếu 2 công ty phải tách chứng từ ra*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 9 cột, Chọn 3 cột, Công thức 2 cột, Ct 1 cột, Tự động 1 cột.
- **Lấy từ sheet khác trong tệp:** PHÁP LÝ.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** 6. PHÁP LÝ, 9. VTBB.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | DD/MM/YY | nhập |  |  |
| C | Số chứng từ (01NT-100825) | nhập |  |  |
| D | Phân loại xuất nhập chuyển | chọn | chọn từ vùng `'DANH MỤC'!$AL:$AL` |  |
| E | Chi tiết lí do xuất nhập | nhập |  |  |
| F | Kho xuất | chọn | chọn từ vùng `'DANH MỤC'!$AI:$AI` |  |
| G | Kho nhập | chọn | chọn từ vùng `'DANH MỤC'!$AI:$AI` |  |
| H | Mã TP | tính | `=IFERROR(INDEX('6. PHÁP LÝ'!$G:$G,MATCH($R8,'6. PHÁP LÝ'!$C:$C,0),""),"")` |  |
| I | Tên thành phẩm | tính | `=IFERROR(INDEX('6. PHÁP LÝ'!$H:$H,MATCH($R8,'6. PHÁP LÝ'!$C:$C,0),""),"")` |  |
| J | ĐVT | nhập |  |  |
| K | QC thùng | tính | `=iferror(index('9. VTBB'!G:G,match(H8,'9. VTBB'!C:C,0)),"")` |  |
| L | Số lượng theo ĐVT | nhập |  |  |
| M | SL thùng | nhập |  |  |
| N | Ghi chú nếu lẻ thùng (đựng hàng lẻ bằng vật tư gì) | nhập |  |  |
| O | NSX | nhập |  |  |
| P | Số lô | nhập |  |  |
| Q | Ghi chú | nhập |  |  |
| R | Mã đơn đặt hàng | nhập |  |  |
| S | CT > MÃ GỘP | tính | `=H4&P4` |  |
| T | Thành Phẩm (Pháp lý Thuế) | tính | `=IFERROR(INDEX('PHÁP LÝ'!$AS:$AS,MATCH($R4,'PHÁP LÝ'!$C:$C,0),""),"")` |  |

<a id="f31-s33"></a>

## 3.1 PHIẾU NXC

- **Quy mô:** 24 dòng có chữ, 9 cột có chữ (tới cột I); dòng tiêu đề cột: 11. Ô công thức: 18. Vùng ô chọn: 0.
- **Loại cột:** 8 tính, 1 nhập.
- **Khối cột:** A–C *Người lập:*; D–E *Bộ phận:*; F–I *Chức vụ:*.
- **Lấy từ sheet khác trong tệp:** 3. NXC THỰC TẾ.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** REF.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Lý do: > STT | nhập |  |  |
| B | Lý do: > Mã | tính | `={QUERY('3. NXC THỰC TẾ'!$A4:$X1000,"select H,I,J,L,M,O,P,S where C="""&$H$7&"""")}` |  |
| C | Lý do: > Tên hàng | tính | `="COMPUTED_VALUE"` |  |
| D | Lý do: > DVT | tính | `="COMPUTED_VALUE"` |  |
| E | Lý do: > SL theo DVT | tính | `="COMPUTED_VALUE"` |  |
| F | Luồng hóa đơn: > SL thùng | tính | `="COMPUTED_VALUE"` |  |
| G | Luồng hóa đơn: > NSX | tính | `="COMPUTED_VALUE"` |  |
| H | Luồng hóa đơn: > Số lô | tính | `="COMPUTED_VALUE"` |  |
| I | Luồng hóa đơn: > Ghi chú | tính | `="COMPUTED_VALUE"` |  |

Ô tính phía trên bảng:

- `B1`: `=index('3. NXC THỰC TẾ'!$T:$T,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `A3`: `="PHIẾU ĐỀ NGHỊ "&if(mid(H7,3,1)="N","NHẬP KHO",if(mid(H7,3,1)="X","XUẤT CHUYỂN KHO",if(mid(H7,3,1)="C","CHUYỂN KHO","")))`
- `A4`: `=index('3. NXC THỰC TẾ'!$B:$B,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `C7`: `=index('3. NXC THỰC TẾ'!$D:$D,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `C8`: `=index('3. NXC THỰC TẾ'!$F:$F,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `H8`: `=index('3. NXC THỰC TẾ'!$G:$G,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `C9`: `=index(#REF!,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`
- `H9`: `=index(#REF!,match($H$7,'3. NXC THỰC TẾ'!$C:$C,0))`

<a id="f31-s34"></a>

## 2. ĐẦU KỲ

- **Quy mô:** 3 dòng có chữ, 13 cột có chữ (tới cột M); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 1.
- **Loại cột:** 10 nhập, 3 ghi là tính, chưa có công thức.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 7 cột, Ct 3 cột, Chọn 1 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập | chọn từ vùng `AND(ISNUMBER(A4),(NOT(OR(NOT(ISERROR(DATEVALUE(A4))), AND(ISNUMBER(A4), LEFT(CELL("format", A4))="D")))))` |  |
| B | Ngày đầu kỳ | nhập |  |  |
| C | Kho chứa | nhập |  |  |
| D | Mã đơn hàng | nhập |  |  |
| E | Mã HH | nhập |  |  |
| F | CT > Tên HH | ghi là tính, chưa có công thức |  |  |
| G | CT > Tên pháp lý | ghi là tính, chưa có công thức |  |  |
| H | Đơn vị tính | nhập |  |  |
| I | Số lượng | nhập |  |  |
| J | Ghi chú | nhập |  |  |
| K | NSX | nhập |  |  |
| L | Số lô | nhập |  |  |
| M | CT > MÃ GỘP | ghi là tính, chưa có công thức |  |  |

<a id="f31-s35"></a>

## 4. TỒN KHO THỰC TẾ

- **Quy mô:** 21 dòng có chữ, 12 cột có chữ (tới cột L); dòng tiêu đề cột: 4. Ô công thức: 169. Vùng ô chọn: 1.
- **Loại cột:** 11 tính, 1 chọn.
- **Khối cột:** A–C *KHO CẦN CHỌN XEM:*; D–L *Kho Dr.Xanh*.
- **Lấy từ sheet khác trong tệp:** 2. ĐẦU KỲ, 3. NXC THỰC TẾ.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | KHO CẦN CHỌN XEM: > STT | tính | `=if(C5="","",row()-4)` |  |
| B | KHO CẦN CHỌN XEM: > MÃ GỘP | tính | `="COMPUTED_VALUE"` | 1 |
| C | KHO CẦN CHỌN XEM: > Mã TP | tính | `=if($B5="","",iferror(index('2. ĐẦU KỲ'!$C:$D,match($B5,'2. ĐẦU KỲ'!$J:$J,0)),index('3. NXC THỰC TẾ'!$H:$I, match($B5,'3. NXC THỰC TẾ'!$S:$S,0))))` |  |
| D | Kho Dr.Xanh > Tên TP | chọn | chọn từ vùng `'DANH MỤC'!$AI$3:$AI$44` |  |
| E | Kho Dr.Xanh > Số lô | tính | `=if($B5="","",iferror(index('2. ĐẦU KỲ'!$H:$H,match($B5,'2. ĐẦU KỲ'!$J:$J,0)),index('3. NXC THỰC TẾ'!$O:$O, match($B5,'3. NXC THỰC TẾ'!$S:$S,0))))` |  |
| F | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&F$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| G | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&G$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| H | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&H$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| I | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&I$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| J | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&J$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| K | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&K$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |
| L | (không tên) | tính | `=if($B5="","",sumifs('2. ĐẦU KỲ'!$F:$F,'2. ĐẦU KỲ'!$M:$M,$B5,'2. ĐẦU KỲ'!$C:$C,$D$3,'2. ĐẦU KỲ'!$B:$B,"<="&L$4)+sumifs('3. NXC THỰC TẾ'!$L:$L,'3. NXC THỰC TẾ'!$S:$S,$B5,'3. NXC THỰC TẾ'!$G:$G,$D$3,'3. NXC THỰC TẾ'!$B:$B, ...` |  |

Ô tính phía trên bảng:

- `G4`: `=F4+1`
- `H4`: `=G4+1`
- `I4`: `=H4+1`
- `J4`: `=I4+1`
- `K4`: `=J4+1`
- `L4`: `=K4+1`

<a id="f31-s36"></a>

## PHIẾU QL ĐƠN HÀNG

- **Quy mô:** 25 dòng có chữ, 4 cột có chữ (tới cột F); dòng tiêu đề cột: 24. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 4 nhập.
- **Khối cột:** A–B *1. YÊU CẦU CỦA KINH DOANH*; C–F *Mã yêu cầu:*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | 3. THÔNG TIN ĐIỀU CHỈNH > STT | nhập |  |  |
| B | 3. THÔNG TIN ĐIỀU CHỈNH > Nội dung điều chỉnh | nhập |  |  |
| C | 3. THÔNG TIN ĐIỀU CHỈNH > Ngày điều chỉnh | nhập |  |  |
| D | 3. THÔNG TIN ĐIỀU CHỈNH > Duyệt/ Ghi chú | nhập |  |  |

<a id="f31-s37"></a>

## LỊCH LÀM VIỆC DEGO

- **Quy mô:** 3 dòng có chữ, 11 cột có chữ (tới cột L); dòng tiêu đề cột: 3. Ô công thức: 2. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập, 2 tính.
- **Nguồn IMPORTRANGE:** `<ID>` › LỊCH LÀM VIỆC DEGO (2 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** DEGO.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | NGÀY YC | tính | `=IMPORTRANGE("[tệp: <ID>]","LỊCH LÀM VIỆC DEGO!A4:B")` |  |
| B | NGÀY CÓ TP TẠI NHÀ MÁY | nhập |  |  |
| D | CHIẾT DEGO > MÃ ĐH | tính | `=IMPORTRANGE("[tệp: <ID>]","LỊCH LÀM VIỆC DEGO!R4:z")` |  |
| E | CHIẾT DEGO > MÃ HH | nhập |  |  |
| F | CHIẾT DEGO > TÊN HH | nhập |  |  |
| G | CHIẾT DEGO > SL THÙNG | nhập |  |  |
| H | CHIẾT DEGO > VTBB | nhập |  |  |
| I | CHIẾT DEGO > BTP | nhập |  |  |
| J | CHIẾT DEGO > TIẾN ĐỘ | nhập |  |  |
| K | CHIẾT DEGO > TRẠNG THÁI CỦA ĐIỀU PHỐI | nhập |  |  |
| L | CHIẾT DEGO > TRẠNG THÁI DUYỆT ĐƠN | nhập |  |  |

<a id="f31-s38"></a>

## 1.2 LỊCH PHỐI BTP NMNB

- **Quy mô:** 1 dòng có chữ, 1 cột có chữ (tới cột A); dòng tiêu đề cột: không rõ. Ô công thức: 1. Vùng ô chọn: 0.
- **Loại cột:** 1 tính.
- **Nguồn IMPORTRANGE:** 2.1.2. SX - LẬP LỆNH SẢN XUẤT › 7. ĐỀ NGHỊ PHỐI (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** PHỐI.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.
- `A1`: `=IMPORTRANGE("[tệp: 2.1.2. SX - LẬP LỆNH SẢN XUẤT]","7. ĐỀ NGHỊ PHỐI!a:ar")`

<a id="f31-s39"></a>

## ĐỊNH MỨC VTBB

- **Quy mô:** 3729 dòng có chữ, 27 cột có chữ (tới cột AA); dòng tiêu đề cột: 5. Ô công thức: 6881. Vùng ô chọn: 0.
- **Loại cột:** 24 nhập, 3 tính.
- **Nguồn IMPORTRANGE:** QUẢN LÝ NHÃN MÁC IDA GROUP › Bang chi tiet dinh muc (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** DANH SÁCH TỔNG, muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IMPORTRANGE("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","Bang chi tiet dinh muc!A6:W")` |  |
| B | Mã HH | nhập |  |  |
| C | SẢN PHẨM NỘI BỘ | nhập |  |  |
| D | TÊN PHÁP LÝ | nhập |  |  |
| E | QC CHAI GÓI | nhập |  |  |
| F | QC THÙNG | nhập |  |  |
| G | MÔ TẢ | nhập |  |  |
| H | CHAI/TÚI/XÔ | nhập |  |  |
| I | NẮP | nhập |  |  |
| J | NHÃN CHAI/ TÚI/XÔ | nhập |  |  |
| K | NDT | nhập |  |  |
| L | THÙNG | nhập |  |  |
| M | Ghi chú | nhập |  |  |
| N | MÃ VẬT TƯ BAO BÌ > Chai | nhập |  |  |
| O | MÃ VẬT TƯ BAO BÌ > Nắp | nhập |  |  |
| P | MÃ VẬT TƯ BAO BÌ > Nhãn chai/ Túi | nhập |  |  |
| Q | MÃ VẬT TƯ BAO BÌ > Hộp | nhập |  |  |
| R | MÃ VẬT TƯ BAO BÌ > NDT | nhập |  |  |
| S | MÃ VẬT TƯ BAO BÌ > Thùng | nhập |  |  |
| T | MÃ VẬT TƯ BAO BÌ > VTBB Khác | nhập |  |  |
| U | MÃ VẬT TƯ BAO BÌ > Nhà máy đóng hàng | nhập |  |  |
| V | MÃ VẬT TƯ BAO BÌ > Ngày cập nhật | nhập |  |  |
| W | MÃ VẬT TƯ BAO BÌ > Quy cách thùng | nhập |  |  |
| X | MÃ VẬT TƯ BAO BÌ > ĐVT | nhập |  |  |
| Y | MÃ VẬT TƯ BAO BÌ > Quy cách SP | tính | `=IF(RIGHT(TRIM(I4),2)="kg", "gr", IF(RIGHT(TRIM(I4),2)="gr", "gr", IF(RIGHT(TRIM(I4),1)="L", "ml", IF(RIGHT(TRIM(I4),2)="ml", "ml", ""))))` |  |
| Z | MÃ VẬT TƯ BAO BÌ > Đơn vị thể tích (gr/ml) | nhập |  |  |
| AA | (không tên) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |

<a id="f31-s40"></a>

## NHÃN MÁC

- **Quy mô:** 8031 dòng có chữ, 3 cột có chữ (tới cột AA); dòng tiêu đề cột: không rõ. Ô công thức: 8089. Vùng ô chọn: 0.
- **Loại cột:** 3 tính.
- **Nguồn IMPORTRANGE:** QUẢN LÝ NHÃN MÁC IDA GROUP › DANH SÁCH TỔNG (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** TỔNG.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.
- `A1`: `=IMPORTRANGE("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","DANH SÁCH TỔNG!A2:Y")`

<a id="f31-s41"></a>

## ĐỊNH MỨC VTBB 2

- **Quy mô:** 3 dòng có chữ, 11 cột có chữ (tới cột AC); dòng tiêu đề cột: 2. Ô công thức: 1. Vùng ô chọn: 0.
- **Loại cột:** 10 nhập, 1 tính.
- **Nguồn IMPORTRANGE:** VTBB - THEO DÕI VẬT TƯ 2025 › XUẤT HÀNG TP (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** TP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Chạy sheet này nhằm mục đích gì ???? > XUẤT | tính | `=IMPORTRANGE("[tệp: VTBB - THEO DÕI VẬT TƯ 2025]","XUẤT HÀNG TP!B3:AO")` |  |
| K | Chạy sheet này nhằm mục đích gì ???? > Chai/ Xô/ Can/ Bao | nhập |  |  |
| M | Chạy sheet này nhằm mục đích gì ???? > NẮP | nhập |  |  |
| O | Chạy sheet này nhằm mục đích gì ???? > Nhãn/Túi | nhập |  |  |
| Q | Chạy sheet này nhằm mục đích gì ???? > Hộp | nhập |  |  |
| S | Chạy sheet này nhằm mục đích gì ???? > Thùng | nhập |  |  |
| U | Chạy sheet này nhằm mục đích gì ???? > NDT | nhập |  |  |
| W | Chạy sheet này nhằm mục đích gì ???? > VTBB Khác 1 | nhập |  |  |
| Y | Chạy sheet này nhằm mục đích gì ???? > VTBB Khác 2 | nhập |  |  |
| AA | Chạy sheet này nhằm mục đích gì ???? > VTBB Khác 3 | nhập |  |  |
| AC | Chạy sheet này nhằm mục đích gì ???? > SỐ LƯỢNG CẦN SỬ DỤNG CHO SẢN XUẤT THEO ĐƠN HÀNG GỬI NCC | nhập |  |  |

<a id="f31-s42"></a>

## DANH MỤC BTP RUỘT

- **Quy mô:** 2109 dòng có chữ, 18 cột có chữ (tới cột S); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 18 nhập.
- **Khối cột:** A–K *DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM*; L–S *BTPH+mã hàng theo mã hàng hóa*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > STT | nhập |  |  |
| B | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > NCC | nhập |  |  |
| C | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Kho nhập | nhập |  |  |
| D | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Ngày hạch toán | nhập |  |  |
| E | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Mã hàng | nhập |  |  |
| F | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Tên hàng | nhập |  |  |
| G | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Phân/ Thuốc | nhập |  |  |
| H | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Tên Pháp Lý | nhập |  |  |
| I | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > ĐVT | nhập |  |  |
| J | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Số Lượng Nhập theo ĐVT | nhập |  |  |
| K | DRIVE NÀY XEM CHUYỂN QUA DANH MỤC BDM > Quy cách thùng | nhập |  |  |
| L | BTPH+mã hàng theo mã hàng hóa > BTP Ruột | nhập |  |  |
| M | BTPH+mã hàng theo mã hàng hóa > BTP Ruột | nhập |  |  |
| O | BTPH+mã hàng theo mã hàng hóa > Tên Pháp Lý | nhập |  |  |
| P | BTPH+mã hàng theo mã hàng hóa > Công thức KD | nhập |  |  |
| Q | BTPH+mã hàng theo mã hàng hóa > Màu chuẩn KD | nhập |  |  |
| R | BTPH+mã hàng theo mã hàng hóa > Pha màu KD | nhập |  |  |
| S | BTPH+mã hàng theo mã hàng hóa > Pha thêm màu | nhập |  |  |

<a id="f31-s43"></a>

## 5. LỊCH NGHỈ NCC

- **Quy mô:** 63 dòng có chữ, 8 cột có chữ (tới cột L); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 3.
- **Loại cột:** 7 nhập, 1 chọn.
- **Khối cột:** A–B *STT*; C *NCC*; D–E *LỊCH NGHỈ TẾT TÂY*; F *THỜI GIAN NGƯNG NHẬN ĐƠN*; G–J *LỊCH NGHỈ TẾT NGUYÊN ĐÁN*; K–L *LỊCH NGHỈ LỄ 30/04 - 01/05*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| D | LỊCH NGHỈ TẾT TÂY > THỜI GIAN NGHỈ | nhập |  |  |
| E | LỊCH NGHỈ TẾT TÂY > THỜI GIAN ĐI LÀM LẠI | nhập |  |  |
| G | LỊCH NGHỈ TẾT NGUYÊN ĐÁN > THỜI GIAN NGHỈ | nhập |  |  |
| H | LỊCH NGHỈ TẾT NGUYÊN ĐÁN > THỜI GIAN ĐI LÀM LẠI | chọn | chọn trong danh sách người (7 giá trị) |  |
| I | LỊCH NGHỈ TẾT NGUYÊN ĐÁN > Ghi chú | nhập |  |  |
| J | LỊCH NGHỈ TẾT NGUYÊN ĐÁN > Quà | nhập |  |  |
| K | LỊCH NGHỈ LỄ 30/04 - 01/05 > THỜI GIAN NGHỈ | nhập |  |  |
| L | LỊCH NGHỈ LỄ 30/04 - 01/05 > THỜI GIAN LÀM LẠI | nhập |  |  |

<a id="f31-s44"></a>

## Lưu Ý Pháp Lý

- Sheet trống.
