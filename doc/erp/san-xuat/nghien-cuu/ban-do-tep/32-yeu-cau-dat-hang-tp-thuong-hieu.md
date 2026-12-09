# YÊU CẦU ĐẶT HÀNG TP: IDA, ABA, Dr Xanh, KHNB (tệp thật 08/12)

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

Nhóm: Tệp đang chạy thật (nhận 08/12/2026). Nguồn: bốn tệp Google Sheets *IDA - YÊU CẦU ĐẶT HÀNG TP*, *ABA - YÊU CẦU ĐẶT
HÀNG TP*, *DR XANH - YÊU CẦU ĐẶT HÀNG TP*, *KHNB - YÊU CẦU ĐẶT HÀNG TP*, bản xuất .xlsx ngày 08/12/2026 (không nằm trong
repo). [Về cây danh mục](README.md)

## Bốn tệp này là gì

Mỗi thương hiệu một tệp. Kinh doanh gõ phiếu yêu cầu đặt thành phẩm (PYC TP) ở đây; tệp *SX - ĐIỀU PHỐI THÀNH PHẨM*
([31](31-sx-dieu-phoi-thanh-pham.md)) gom về sheet TỔNG PYC, rồi trả kết quả về các khối *BÁO CÁO KẾ HOẠCH SẢN XUẤT*,
*BÁO CÁO NHẬN HÀNG*, *BÁO CÁO SỰ CỐ* nằm cuối bảng PYC của từng tệp (kéo bằng IMPORTRANGE từ sheet tổng của Điều phối).

Trạng thái theo *13. LINK DRIVE* (tệp Quy trình sản xuất, xem [35](35-quy-trinh-san-xuat-muc-luc-drive-0812.md)):
IDA và ABA **Điều chỉnh** (bổ sung sheet trả kết quả cho Kinh doanh); Dr Xanh **Bỏ** (đang ngưng); KHNB **Bỏ** (chuyển cho
ABA tiếp quản). Tệp N2SBIO (Điều chỉnh) không có trong bộ nhận 08/12.

**Chọn bản để chép cấu trúc:** ABA có hai bản; bản có ngày 08/12 chỉ còn giá trị ở PYC TP và ĐẶT HÀNG_NM DEGO (0 ô công
thức), nên dùng bản không ngày (có công thức). Các sheet khác của hai bản giống nhau.

## Cách đọc

- Sheet có ở cả bốn tệp (hoặc ba tệp) chỉ chép một lần, theo bản **IDA**. Chỗ khác nhau ghi ở bảng so sánh dưới đây.
- Sheet chỉ có ở một tệp chép riêng, tên mục có tiền tố thương hiệu (*ABA ›*, *Dr Xanh ›*, *KHNB ›*).
- KHNB giữ riêng sheet PYC TP TỪ 18.08.25 vì khác nhiều (chỉ 20 cột công thức so với 41 ở IDA).
- Cách đọc bảng cột giống [31](31-sx-dieu-phoi-thanh-pham.md): **nhập** / **chọn** / **tính**, tên người, khách hàng đã che,
  mã tệp Google đổi thành tên tệp hoặc `<ID>`.

## So sánh bốn tệp

Số trong ngoặc: dòng có chữ, cột có tiêu đề. Dấu — là không có sheet đó.

| Sheet | IDA | ABA | Dr Xanh | KHNB |
|---|---|---|---|---|
| PYC TP TỪ 18.08.25 | 1.136 dòng, 65 cột | 2.215 dòng, 64 cột | 1.999 dòng, 64 cột | 1.137 dòng, 61 cột |
| ĐẶT HÀNG_NM DEGO | 1.136, 71 | 908, 70 | 1.999, 70 | — |
| SẢN PHẨM MỚI | 1.000, 34 | 1.000, 34 | 1.000, 34 | 1.000, 34 |
| BÁO CÁO KHO | 1.000, 19 | *BÁO CÁO KHO MỚI* 1.922, 19 | *BÁO CÁO SẴN KHO* 53, 19 | 1.000, 19 |
| Danh mục | 12, 4 | 12, 4 | 12, 4 | *DANH MỤC* 17, 6 |
| ĐƠN HÀNG TRƯỚC NGÀY 19.06.2024 | 1.001, 41 | 1.001, 41 | — | 1.000, 41 |
| Dự trù BTP (theo thương hiệu) | 962, 15 | 962, 15 | 962, 15 | — |
| Dòng công thức | *2. Dòng công thức* 999, 7 | *DÒNG CÔNG THỨC* 99, 7 | — | — |
| SP hết hạn hợp quy | 23, 10 | 27, 10 | — | — |
| TỒN KHO NLBTP | 72, 10 | 72, 8 | — | — |
| DR XANH | — | — | 37, 40 | 37, 41 (kéo từ tệp Dr Xanh) |
| Trang tính7 (kéo NHÃN MÁC) | — | 5.584, 24 | 5.584, 24 | — |

Sheet chỉ có ở một tệp:

- **IDA:** 1. IDA DỰ TRÙ, CTHUC NCC, Tổng hợp SP, NHÂN SỰ (trống), B.BOO-BAOCAO KHO và B.BOO-CHI TIET NX (thương hiệu
  BAMBOO đặt chung tệp IDA).
- **ABA:** ABA (bảng đơn cũ), ĐƠN HÀ LONG 19.6, ĐƠN HÀNG NAUY, BÁO CÁO KHO CŨ, Xem xét chuyển NCC, Trang tính10.
- **Dr Xanh:** quy trình, Sự cố, DM sản phẩm Dr.Xanh, Trang tính15.
- **KHNB:** sáu sheet đánh số 1 tới 6 (tồn BTP, MOQ BTP, chính sách khác của nơi gia công, PYC NL/BTP, tồn VTBB, PYC VTBB),
  ĐƠN HÀNG XỬ LÝ BP.SX, Từ 19.06.2024, N2, PHÁP LÝ và GỬI GIÁ CHO (một khách hàng), BẢNG KÊ NHẬN HÀNG.

Khác nhau ở sheet chung:

| Sheet | Khác nhau |
|---|---|
| PYC TP TỪ 18.08.25 | **Mã đơn:** IDA, ABA, KHNB ghi *ATP / ITP theo thương hiệu + mmddyy + stt*; Dr Xanh ghi *mã thương hiệu + TP + mmddyy + stt*. **ABA** có thêm *mã NL*, *Take note ĐH - Điều phối*, *Sẵn kho NCC*, *Lệnh*, *SL lần 2*; thiếu *Mã hàng / Công thức tạo danh mục*, *Đã dự trù BTP mã YC*. **Dr Xanh** có thêm *Đơn vị phân phối*; thiếu *NCC đề xuất*, *Số ngày sản xuất từ ngày lên đơn*. **KHNB** khối đầu ghi *ĐẶT HÀNG NHÀ MÁY* thay cho *KINH DOANH ĐẶT HÀNG*; thiếu *Tồn kho*, *Trạng thái VTBB*, *Ghi chú VTBB*; chỉ 20 cột công thức (IDA 41) |
| ĐẶT HÀNG_NM DEGO | Cùng khung PYC, thêm khối nhà máy. ABA thêm *Mã NL*, *Take note ĐH - Điều phối*; Dr Xanh thêm *Đơn vị phân phối*, thiếu *NCC đề xuất* |
| SẢN PHẨM MỚI | Chỉ khác tiền tố mã đề nghị: DMI (IDA), DMA (ABA), DMX (Dr Xanh), DMS (KHNB; ví dụ trong sheet lại ghi DMN) |
| BÁO CÁO KHO | Cùng 19 cột, cùng 15 cột công thức; khác tên sheet |
| Dự trù BTP | Giống nhau |
| ĐƠN HÀNG TRƯỚC NGÀY 19.06.2024 | Cùng 41 cột; số cột công thức 20 / 21 / 22 (có cột bị gõ đè) |
| TỒN KHO NLBTP | ABA thiếu *Lít/thùng*, *SL thùng* |

## Mục lục

| # | Sheet | Dòng có chữ | Cột có tiêu đề | Ô công thức | Vai trò |
|---|---|---|---|---|---|
| 1 | [IDA › PYC TP TỪ 18.08.25](#f32-s0) | 1.136 | 65 | 32.302 | Phiếu yêu cầu đặt thành phẩm từ 18/08/2025, kèm ba khối báo cáo trả về (chung bốn tệp) |
| 2 | [IDA › ĐẶT HÀNG_NM DEGO](#f32-s1) | 1.136 | 71 | 40.846 | Như PYC, cho đơn đặt nhà máy DEGO (không có ở KHNB) |
| 3 | [IDA › TỒN KHO NLBTP](#f32-s2) | 72 | 10 | 30 | Tồn NL/BTP của thương hiệu |
| 4 | [IDA › B.BOO-BAOCAO KHO](#f32-s3) | 52 | 9 | 351 | Báo cáo kho thương hiệu BAMBOO |
| 5 | [IDA › SẢN PHẨM MỚI](#f32-s4) | 1.000 | 34 | 3.987 | Phiếu đề nghị tạo mã sản phẩm mới (chung bốn tệp) |
| 6 | [IDA › BÁO CÁO KHO](#f32-s5) | 1.000 | 19 | 13.946 | Báo cáo kho theo đơn, lấy từ PYC (chung bốn tệp) |
| 7 | [IDA › CTHUC NCC](#f32-s6) | 335 | 10 | 2.632 | Công thức theo nơi gia công, kéo từ tệp Điều phối |
| 8 | [IDA › 1. IDA DỰ TRÙ](#f32-s7) | 1.008 | 45 | 18.885 | Dự trù đặt hàng của thương hiệu |
| 9 | [IDA › NHÂN SỰ](#f32-s8) | 2 | 0 | 0 | Hai ô, không có cột |
| 10 | [IDA › Dự trù BTP IDA](#f32-s9) | 962 | 15 | 963 | Dự trù BTP theo mã yêu cầu (chung ba tệp) |
| 11 | [IDA › ĐƠN HÀNG TRƯỚC NGÀY 19.06.2024](#f32-s10) | 1.001 | 41 | 19.733 | Đơn cũ trước 19/06/2024, lưu |
| 12 | [IDA › 2. Dòng công thức](#f32-s11) | 999 | 7 | 995 | Danh mục dòng công thức |
| 13 | [IDA › Tổng hợp SP](#f32-s12) | 497 | 5 | 0 | Danh sách sản phẩm (không công thức) |
| 14 | [IDA › SP hết hạn hợp quy](#f32-s13) | 23 | 10 | 48 | Sản phẩm hết hạn hợp quy |
| 15 | [IDA › Danh mục](#f32-s14) | 12 | 4 | 0 | Danh sách chọn |
| 16 | [IDA › B.BOO-CHI TIET NX](#f32-s15) | 79 | 14 | 412 | Chi tiết nhập xuất thương hiệu BAMBOO |
| 17 | [ABA › ĐƠN HÀ LONG 19.6](#f32-s16) | 221 | 31 | 170 | Đơn riêng một nơi gia công từ 19/6, lấy từ sheet ABA |
| 18 | [ABA › ĐƠN HÀNG NAUY](#f32-s17) | 32 | 43 | 213 | Đơn riêng một thị trường |
| 19 | [ABA › ABA](#f32-s18) | 2.251 | 49 | 46.931 | Bảng đơn cũ của thương hiệu |
| 20 | [ABA › BÁO CÁO KHO CŨ](#f32-s19) | 289 | 22 | 285 | Báo cáo kho cũ, kéo từ tệp khác |
| 21 | [ABA › Xem xét chuyển NCC](#f32-s20) | 166 | 20 | 570 | Sản phẩm cân nhắc chuyển nơi gia công, kèm vướng mắc của Kinh doanh |
| 22 | [ABA › Trang tính10](#f32-s21) | 13 | 5 | 0 | Danh sách nhỏ |
| 23 | [ABA › Trang tính7](#f32-s22) | 5.584 | 24 | 93.269 | Kéo NHÃN MÁC từ tệp khác |
| 24 | [Dr Xanh › DR XANH](#f32-s23) | 37 | 40 | 620 | Bảng đơn của thương hiệu |
| 25 | [Dr Xanh › Trang tính15](#f32-s24) | 6 | 0 | 0 | Ghi chú, không có cột |
| 26 | [Dr Xanh › quy trình](#f32-s25) | 23 | 7 | 0 | Các bước quy trình |
| 27 | [Dr Xanh › Sự cố](#f32-s26) | 6 | 46 | 0 | Khung phiếu sự cố |
| 28 | [Dr Xanh › DM sản phẩm Dr.Xanh](#f32-s27) | 6 | 5 | 0 | Danh mục sản phẩm ngắn |
| 29 | [KHNB › DANH MỤC](#f32-s28) | 17 | 6 | 0 | Danh sách chọn |
| 30 | [KHNB › 1. BC TỒN KHO BTP TỔNG HỢP](#f32-s29) | 291 | 22 | 5.036 | Kéo 8.Tồn kho tổng từ tệp 3. XNT NL, BTP |
| 31 | [KHNB › 2. MOQ BTP](#f32-s30) | 151 | 17 | 2.052 | Kéo 2.MOQ BTP từ tệp 3. XNT NL, BTP |
| 32 | [KHNB › 3. CHÍNH SÁCH KHÁC NCC GC](#f32-s31) | 16 | 11 | 128 | Kéo 2.1 chính sách khác của nơi gia công |
| 33 | [KHNB › 4. PYC NL, BTP](#f32-s32) | 103 | 27 | 100 | Phiếu yêu cầu NL, BTP |
| 34 | [KHNB › 5. BC TỒN KHO VTBB](#f32-s33) | 2.999 | 19 | 52.695 | Kéo TỒN KHO từ tệp 4. XNT VTBB |
| 35 | [KHNB › 6. PYC VTBB](#f32-s34) | 103 | 22 | 101 | Phiếu yêu cầu VTBB |
| 36 | [KHNB › ĐƠN HÀNG XỬ LÝ BP.SX](#f32-s35) | 999 | 41 | 18.101 | Đơn bộ phận Sản xuất xử lý, khung đơn cũ |
| 37 | [KHNB › PYC TP TỪ 18.08.25](#f32-s36) | 1.137 | 61 | 3.533 | PYC bản KHNB (khối đầu ghi ĐẶT HÀNG NHÀ MÁY, ít công thức) |
| 38 | [KHNB › Từ 19.06.2024](#f32-s37) | 983 | 43 | 17.493 | Đơn từ 19/06/2024 tới trước PYC mới |
| 39 | [KHNB › N2](#f32-s38) | 38 | 41 | 974 | Kéo bảng N2SBIO từ tệp khác |
| 40 | [KHNB › DR XANH](#f32-s39) | 37 | 41 | 883 | Kéo bảng DR XANH từ tệp Dr Xanh |
| 41 | [KHNB › PHÁP LÝ (một khách hàng)](#f32-s40) | 27 | 15 | 25 | Pháp lý sản phẩm cho một khách hàng |
| 42 | [KHNB › GỬI GIÁ CHO (một khách hàng)](#f32-s41) | 15 | 17 | 0 | Bảng gửi giá cho một khách hàng (không chép giá) |
| 43 | [KHNB › BẢNG KÊ NHẬN HÀNG](#f32-s42) | 49 | 13 | 98 | Bảng kê nhận hàng; DVKH và Điều phối cùng điền |

<a id="f32-s0"></a>

## IDA › PYC TP TỪ 18.08.25

- **Quy mô:** 1136 dòng có chữ, 65 cột có chữ (tới cột BQ); dòng tiêu đề cột: 3. Ô công thức: 32302. Vùng ô chọn: 3.
- **Loại cột:** 39 tính, 23 nhập, 3 chọn.
- **Khối cột:** A–AF *KINH DOANH ĐẶNG HÀNG*; AG–AJ ** Bắc buộc*; AK–BC *BÁO CÁO KẾ HOẠCH SẢN XUẤT*; BD–BK *BÁO CÁO NHẬN HÀNG*; BL–BQ *BÁO CÁO SỰ CỐ TẠM THỜI CHƯA SỬ DỤNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 42 cột, Nhập 7 cột, Bắc buộc (*)nhập 6 cột, Bắt buộc (*)nhập 3 cột, Bắc buộc 2 cột, Kd nhập 1 cột.
- **Lấy từ sheet khác trong tệp:** Dự trù BTP IDA.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C4="","",SUBTOTAL(3,$C$4:C4))` | 4 |
| B | NCC đề xuất Tạo danh mục | tính | `=AK4`; chọn trong danh sách nơi gia công (13 giá trị) |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Trạng thái kiểm duyệt nhãn | nhập |  |  |
| F | Thương hiệu | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$J:$J"` |  |
| G | Mã hàng Tạo danh mục | nhập |  |  |
| H | @ | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| I | Phân loại | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$F:$F"` |  |
| J | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| K | Công thức Tạo danh mục | chọn | chọn từ vùng `#REF!` |  |
| L | Màu btp (Dạng + màu) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$H:$H"` |  |
| M | ĐVT | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$o:$o"` |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | tính | `=P82/N82` |  |
| P | Sl thành phẩm (gồm khuyến mãi) | nhập | ô gõ phép tính số (không chép số) | 34 |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất từ ngày lên đơn hàng | tính | `=if($G82="","",Q82-D82)` | 1 |
| W | Xem lại > Tồn kho | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | chọn | chọn: Lựa chọn 1, Lựa chọn 2 |  |
| Y | Đã dự trù BTP MÃ YC | chọn | chọn: Lựa chọn 1, Lựa chọn 2 |  |
| Z | Tên khách hàng | nhập |  |  |
| AA | Giá bán khách hàng | nhập | ô gõ phép tính số (không chép số) | 36 |
| AB | Ngày dự kiến thu tiền | nhập |  |  |
| AC | Dự kiến ngày ra hết hàng | tính | `=if($G4="","","30 ngày")` |  |
| AD | SL tồn | nhập |  |  |
| AF | Quy cách sp | tính | `=IFERROR(INDEX(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| AG | Mã YC của KD | nhập |  |  |
| AH | Lượng btp sd/đơn | tính | `=iferror((VALUE(REGEXEXTRACT($AF4,"\d+")) * IF(REGEXMATCH($AF4,"kg\|L"` |  |
| AI | Còn tồn | tính | `=IFERROR(index(('Dự trù BTP IDA'!$D7:$D1136),MATCH($AG4,('Dự trù BTP IDA'!$B7:$B1136))),"")` | 1132 |
| AK | NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!y:y"` | 994 |
| AL | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$z:$Z"` | 994 |
| AM | Ngày NCC xác nhận đủ NVL | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AA:$AA"` | 994 |
| AN | Trạng thái VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CK:$CK"` | 993 |
| AO | Ghi chủ VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CL:$CL"` | 993 |
| AP | Diễn giải biến động kế hoạch sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AB:$AB"` | 1132 |
| AQ | Số lượng thành phẩm đủ nvl sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AD:$AD"` | 1132 |
| AR | Ngày dự kiến sẵn kho | tính | `=text(iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AE:$AE"` | 1132 |
| AS | (không tên) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AF:$AF"` | 994 |
| AT | Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Ag:$Ag"` | 994 |
| AU | Sl lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AH:$AH"` | 300 |
| AV | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AI:$AI"` | 86 |
| AW | Sl lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AJ:$AJ"` | 86 |
| AX | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AK:$AK"` | 86 |
| AY | Sl lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AL:$AL"` | 86 |
| AZ | Tổng sl sẵn kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AM:$AM"` | 86 |
| BA | Date | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AS:$AS"` | 86 |
| BB | Số lô | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AR:$AR"` | 86 |
| BD | Lab kiểm mẫu trước khi giao hàng | nhập |  |  |
| BE | Sl đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AU:$AU"` | 994 |
| BF | Kế hoạch số lượng nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Ao:$Ao"` | 994 |
| BG | Kế hoạch ngày nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AP:$AP"` | 994 |
| BH | Xe + tài xế nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AQ:$AQ"` | 994 |
| BI | Lịch sử nhận hàng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AV:$AV"` | 994 |
| BJ | Số phiếu xuất kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AT:$AT"` | 994 |
| BL | Ngày phát sinh sự cố | nhập |  |  |
| BM | Mã sự cố | nhập |  |  |
| BN | Mã xử lí | nhập |  |  |
| BO | Nguyên nhân | nhập |  |  |
| BP | Trạng thái xử lí | nhập |  |  |
| BQ | Số lượng xử lí | nhập |  |  |

<a id="f32-s1"></a>

## IDA › ĐẶT HÀNG_NM DEGO

- **Quy mô:** 1136 dòng có chữ, 71 cột có chữ (tới cột BW); dòng tiêu đề cột: 4. Ô công thức: 40846. Vùng ô chọn: 4.
- **Loại cột:** 45 tính, 23 nhập, 3 chọn.
- **Khối cột:** A–AJ *KINH DOANH ĐẶT HÀNG*; AK–BI *BÁO CÁO KẾ HOẠCH SẢN XUẤT*; BJ–BQ *BÁO CÁO NHẬN HÀNG*; BR–BW *BÁO CÁO SỰ CỐ TẠM THỜI CHƯA SỬ DỤNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 40 cột, (*)nhập 9 cột, Nhập 9 cột, Chọn 1 cột, Kd nhập 1 cột.
- **Lấy từ sheet khác trong tệp:** Dự trù BTP IDA.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, TỔNG, ĐIỀU PHỐI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C5="","",SUBTOTAL(3,$C$4:C5))` | 1 |
| B | NCC đề xuất Tạo danh mục | tính | `=AK5`; chọn trong danh sách nơi gia công (12 giá trị) |  |
| C | Mã đơn đặt hàng (po) | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Trạng thái kiểm duyệt nhãn | nhập |  |  |
| F | Thương hiệu | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$J:$J"` |  |
| G | Mã hàng Tạo danh mục | nhập |  |  |
| H | Tên hàng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| I | Phân loại | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$F:$F"` |  |
| J | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| K | Công thức Tạo danh mục | chọn | chọn từ vùng `#REF!` |  |
| L | Màu btp (Dạng + màu) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$H:$H"` |  |
| M | ĐVT | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$o:$o"` |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | tính | `=P83/N83` |  |
| P | Sl thành phẩm (gồm khuyến mãi) | nhập | ô gõ phép tính số (không chép số) | 24 |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | SL mẫu kinh doanh cần | nhập |  |  |
| S | Yêu cầu khác | nhập |  |  |
| T | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| U | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| V | Số ngày sản xuất từ ngày lên đơn hàng | tính | `=if($G83="","",Q83-D83)` | 1 |
| W | Tồn kho | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | chọn | chọn: Lựa chọn 1, Lựa chọn 2 |  |
| Y | Đã dự trù BTP MÃ YC | chọn | chọn: Lựa chọn 1, Lựa chọn 2 |  |
| Z | Tên khách hàng | nhập |  |  |
| AA | Giá bán khách hàng | nhập | ô gõ phép tính số (không chép số) | 34 |
| AB | Ngày dự kiến thu tiền | nhập |  |  |
| AC | Dự kiến ngày ra hết hàng | tính | `=if($G5="","","30 ngày")` |  |
| AD | SL tồn | nhập |  |  |
| AF | Quy cách sp | tính | `=IFERROR(INDEX(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| AG | Mã YC của KD | nhập |  |  |
| AH | Lượng btp sd/đơn | tính | `=iferror((VALUE(REGEXEXTRACT($AF5,"\d+")) * IF(REGEXMATCH($AF5,"kg\|L"` |  |
| AI | Còn tồn | tính | `=IFERROR(index(('Dự trù BTP IDA'!$D8:$D1137),MATCH($AG5,('Dự trù BTP IDA'!$B8:$B1137))),"")` | 1132 |
| AK | 2. THÔNG TIN TRẠNG THÁI ĐƠN HÀNG > Trạng thái đơn hàng | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$V:$V"` | 1130 |
| AL | 2. THÔNG TIN TRẠNG THÁI ĐƠN HÀNG > Ghi chú của điều phối | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","'ĐIỀU PHỐI'!W:W"` | 1132 |
| AM | 4. THÔNG TIN SẢN XUẤT > Ngày bắt đầu SX (Tính từ ngày đủ NL + VTBB) | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AI:$AI"` | 1132 |
| AN | 4. THÔNG TIN SẢN XUẤT > Ngày dự kiến sẵn kho | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AJ:$AJ"` | 1132 |
| AO | 4. THÔNG TIN SẢN XUẤT > Ngày thực tế hoàn thành | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AK:$AK"` | 1131 |
| AP | 4. THÔNG TIN SẢN XUẤT > Số lượng hoàn thành (Chai) | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AL:$AL"` | 1132 |
| AQ | 4. THÔNG TIN SẢN XUẤT > Số lượng chưa hoàn thành (Chai) | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AM:$AM"` | 1132 |
| AR | 4. THÔNG TIN SẢN XUẤT > Chi tiết hoàn thành | tính | `=IFERROR(INDEX(importrange("[tệp: <ID>]","'ĐIỀU PHỐI'!$AN:$AN"` | 1132 |
| AS | Ngày NCC xác nhận đủ NVL | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AA:$AA"` | 904 |
| AT | Diễn giải biến động kế hoạch sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AB:$AB"` | 904 |
| AU | Trạng thái VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CK:$CK"` | 903 |
| AV | Ghi chủ VTBB | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$CL:$CL"` | 904 |
| AW | Số lượng thành phẩm đủ nvl sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AD:$AD"` | 904 |
| AX | Sẵn kho NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AE:$AE"` | 903 |
| AY | Lệnh | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AF:$AF"` | 904 |
| AZ | Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Ag:$Ag"` | 904 |
| BA | Sl lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AH:$AH"` | 904 |
| BB | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AI:$AI"` | 904 |
| BC | Sl lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AJ:$AJ"` | 904 |
| BD | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AK:$AK"` | 904 |
| BE | Sl lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AL:$AL"` | 904 |
| BF | Tổng sl sẵn kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AM:$AM"` | 904 |
| BG | Date | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AS:$AS"` | 904 |
| BH | Số lô | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AR:$AR"` | 904 |
| BJ | Lab kiểm mẫu trước khi giao hàng | nhập |  |  |
| BK | Sl đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AU:$AU"` | 394 |
| BL | Kế hoạch số lượng nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$Ao:$Ao"` | 394 |
| BM | Kế hoạch ngày nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AP:$AP"` | 394 |
| BN | Xe + tài xế nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AQ:$AQ"` | 394 |
| BO | Lịch sử nhận hàng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AV:$AV"` | 394 |
| BP | Số phiếu xuất kho ncc | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG!$AT:$AT"` | 394 |
| BR | Ngày phát sinh sự cố | nhập |  |  |
| BS | Mã sự cố | nhập |  |  |
| BT | Mã xử lí | nhập |  |  |
| BU | Nguyên nhân | nhập |  |  |
| BV | Trạng thái xử lí | nhập |  |  |
| BW | Số lượng xử lí | nhập |  |  |

<a id="f32-s2"></a>

## IDA › TỒN KHO NLBTP

- **Quy mô:** 72 dòng có chữ, 10 cột có chữ (tới cột N); dòng tiêu đề cột: 3. Ô công thức: 30. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập, 1 tính.
- **Khối cột:** A–G *THÔNG TIN CHUNG*; H *ĐVT*; I *Tồn kho*; J *Tồn kho (Hàng Lỗi)*; K–N *Ghi chú*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > NCC | nhập |  |  |
| C | THÔNG TIN CHUNG > Thương hiệu | nhập |  |  |
| D | THÔNG TIN CHUNG > Mã NL/BTP | nhập |  |  |
| E | THÔNG TIN CHUNG > Tên pháp lý | nhập |  |  |
| F | THÔNG TIN CHUNG > Dòng V của KD | nhập |  |  |
| G | THÔNG TIN CHUNG > Màu | nhập |  |  |
| I | (không tên) | nhập | ô gõ phép tính số (không chép số) | 2 |
| L | Ghi chú > Lít/thùng | nhập | ô gõ phép tính số (không chép số) | 3 |
| M | Ghi chú > SL Thùng | tính | `=I5/L5` | 1 |

<a id="f32-s3"></a>

## IDA › B.BOO-BAOCAO KHO

- **Quy mô:** 52 dòng có chữ, 9 cột có chữ (tới cột J); dòng tiêu đề cột: 3. Ô công thức: 351. Vùng ô chọn: 0.
- **Loại cột:** 9 tính.
- **Sheet tự ghi cách nhập trên đầu cột:** Tự động 8 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** B.BOO-CHI TIET NX.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=SUBTOTAL(3,$B$7:B7)` |  |
| B | MÃ HÀNG | tính | `=UNIQUE(' B.BOO-CHI TIET NX'!C6:C952)` |  |
| C | TÊN SP | tính | `=iferror(index(' B.BOO-CHI TIET NX'!$D:$D,match(B7,' B.BOO-CHI TIET NX'!$C:$C,0)),"")` |  |
| D | TỒN NCC (thùng) | tính | `=SUBTOTAL(109,D7:D952)` | 47 |
| E | DR.XANH (thùng) / NHẬP | tính | `=SUBTOTAL(109,E7:E952)` | 47 |
| F | XUẤT | tính | `=SUBTOTAL(109,F7:F952)` | 47 |
| G | TỒN | tính | `=SUBTOTAL(109,G7:G952)` | 47 |
| H | TỔNG TỒN (thùng) | tính | `=if(D7+G7>0,D7+G7,"")` | 1 |
| I | (không tên) | tính | `=iferror(index(' B.BOO-CHI TIET NX'!$E:$E,match(B7,' B.BOO-CHI TIET NX'!$C:$C,0)),"")` |  |

Ô tính phía trên bảng:

- `H1`: `=TODAY()`

<a id="f32-s4"></a>

## IDA › SẢN PHẨM MỚI

- **Quy mô:** 1000 dòng có chữ, 34 cột có chữ (tới cột AH); dòng tiêu đề cột: 1. Ô công thức: 3987. Vùng ô chọn: 0.
- **Loại cột:** 29 nhập, 5 tính.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, MỚI.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Nhập ngày yêu cầu mẫu | nhập |  |  |
| B | "DMI"+DDMMY+STT Ví dụ: DMI25052501 | nhập |  |  |
| C | Nhập mã yêu cầu BTP tương ứng với mã yêu cầu | nhập |  |  |
| D | Nhập mã HH tương ứng với mã yêu cầu | nhập |  |  |
| E | Công thức | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| F | Công thức | tính | `=+IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` |  |
| G | Nhập đơn vị tính của mẫu | nhập |  |  |
| H | Nhập số lượng dự kiến bán mỗi tháng | nhập |  |  |
| I | Nhập số lượng mẫu đang bán ngoài thị trường mà kinh doanh có được | nhập |  |  |
| J | Chỉ cập nhật link, không chuyển sang dạng khối | nhập |  |  |
| K | Công thức | tính | `=QUERY(IMPORTRANGE("[tệp: <ID>]", "YC ĐƠN HÀNG MỚI!l:Ag"` |  |
| L | Công thức | nhập |  |  |
| M | Công thức | nhập |  |  |
| N | Công thức | nhập |  |  |
| O | Công thức | nhập |  |  |
| P | Công thức | nhập |  |  |
| Q | Công thức | nhập |  |  |
| R | Công thức | nhập |  |  |
| S | Công thức | nhập |  |  |
| T | Công thức | nhập |  |  |
| U | Công thức | nhập |  |  |
| V | Công thức | nhập |  |  |
| W | Công thức | nhập |  |  |
| X | Công thức | nhập |  |  |
| Y | Công thức | nhập |  |  |
| Z | Công thức | nhập |  |  |
| AA | Công thức | nhập |  |  |
| AB | Công thức | nhập |  |  |
| AC | Công thức | nhập |  |  |
| AD | Công thức | nhập |  |  |
| AE | Công thức | nhập |  |  |
| AF | Công thức | nhập |  |  |
| AG | Công thức | tính | `=IFERROR( INDEX( IMPORTRANGE("[tệp: <ID>]", "YC ĐƠN HÀNG MỚI!Ai:Ai"` | 996 |
| AH | Công thức | tính | `=IFERROR( INDEX( IMPORTRANGE("[tệp: <ID>]", "YC ĐƠN HÀNG MỚI!Al:Al"` | 996 |

<a id="f32-s5"></a>

## IDA › BÁO CÁO KHO

- **Quy mô:** 1000 dòng có chữ, 19 cột có chữ (tới cột S); dòng tiêu đề cột: 3. Ô công thức: 13946. Vùng ô chọn: 0.
- **Loại cột:** 15 tính, 4 nhập.
- **Lấy từ sheet khác trong tệp:** PYC TP TỪ 18.08.25.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(B5="","",SUBTOTAL(3,$B$5:B5))` |  |
| B | Mã đơn | tính | `=UNIQUE('PYC TP TỪ 18.08.25'!$C4:$C1505)` |  |
| C | Thương hiệu | tính | `=index('PYC TP TỪ 18.08.25'!F:J,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| D | Mã hàng | nhập |  |  |
| E | Tên sp | nhập |  |  |
| F | Phân loại | nhập |  |  |
| G | Tên pháp lý | nhập |  |  |
| H | BTP | tính | `=index('PYC TP TỪ 18.08.25'!L:L,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| I | Số lượng đơn đặt hàng / Thành phẩm | tính | `=index('PYC TP TỪ 18.08.25'!P:P,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| J | ĐVT | tính | `=index('PYC TP TỪ 18.08.25'!M:M,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| K | Thùng | tính | `=index('PYC TP TỪ 18.08.25'!O:O,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| L | NCC | tính | `=index('PYC TP TỪ 18.08.25'!$AK:$AK,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| M | Trạng thái đơn | tính | `=index('PYC TP TỪ 18.08.25'!AL:AL,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| N | Sẵn kho ncc / Ngày sẵn kho | tính | `=index('PYC TP TỪ 18.08.25'!AQ:AQ,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| O | ĐVT | tính | `=J5` |  |
| P | Thành phẩm | tính | `=index('PYC TP TỪ 18.08.25'!AY:AY,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |
| Q | Thùng | tính | `=P5/S5` |  |
| R | Thành phẩm / thùng | tính | `=P5/S5` |  |
| S | sl thành phẩm trong 1 thùng | tính | `=index('PYC TP TỪ 18.08.25'!N:N,match($B5,'PYC TP TỪ 18.08.25'!$C:$C,0))` |  |

Ô tính phía trên bảng:

- `E2`: `=TODAY()`

<a id="f32-s6"></a>

## IDA › CTHUC NCC

- **Quy mô:** 335 dòng có chữ, 10 cột có chữ (tới cột J); dòng tiêu đề cột: 2. Ô công thức: 2632. Vùng ô chọn: 0.
- **Loại cột:** 8 tính, 2 nhập.
- **Nguồn IMPORTRANGE:** SX - ĐIỀU PHỐI THÀNH PHẨM › CTHUC BASEL (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BASEL.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | 1. QUẢN LÝ CÔNG THỨC BASEL > STT | tính | `="COMPUTED_VALUE"` | 1 |
| B | 1. QUẢN LÝ CÔNG THỨC BASEL > Người phụ trách | tính | `="COMPUTED_VALUE"` |  |
| C | 1. QUẢN LÝ CÔNG THỨC BASEL > NHÀ CUNG CẤP | tính | `="COMPUTED_VALUE"` |  |
| D | 1. QUẢN LÝ CÔNG THỨC BASEL > MÃ HÀNG | tính | `="COMPUTED_VALUE"` |  |
| E | 1. QUẢN LÝ CÔNG THỨC BASEL > TÊN HÀNG | tính | `="COMPUTED_VALUE"` |  |
| F | 1. QUẢN LÝ CÔNG THỨC BASEL > TÊN PHÁP LÝ | tính | `="COMPUTED_VALUE"` |  |
| G | 1. QUẢN LÝ CÔNG THỨC BASEL > MÀU BTP | tính | `="COMPUTED_VALUE"` |  |
| H | 1. QUẢN LÝ CÔNG THỨC BASEL > PHÂN NHÓM CÙNG RUỘT | tính | `="COMPUTED_VALUE"` |  |
| I | 1. QUẢN LÝ CÔNG THỨC BASEL > CHECK | nhập |  |  |
| J | 1. QUẢN LÝ CÔNG THỨC BASEL > Ghi chú | nhập |  |  |

<a id="f32-s7"></a>

## IDA › 1. IDA DỰ TRÙ

- **Quy mô:** 1008 dòng có chữ, 45 cột có chữ (tới cột AZ); dòng tiêu đề cột: 4. Ô công thức: 18885. Vùng ô chọn: 0.
- **Loại cột:** 26 tính, 19 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 19 cột, Tự động 16 cột, Công thức 3 cột, Bắt buộc không được để trống 1 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=A7+1` | 3 |
| B | (không tên) | tính | `=AB7` |  |
| C | Mã đơn đặt hàng | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Thương hiệu yêu cầu | nhập |  |  |
| F | Mã Hàng | nhập |  |  |
| G | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 1 |
| H | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` | 2 |
| I | ĐVT | nhập |  |  |
| J | SL đặt (gồm khuyến mãi) | nhập | ô gõ phép tính số (không chép số) | 1 |
| K | Màu BTP ruột | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$h:$h"` |  |
| L | Dòng công thức | nhập |  |  |
| M | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| N | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| O | Lấy mẫu | nhập |  |  |
| P | Yêu cầu khác | nhập |  |  |
| Q | Số ngày SX | tính | `=if(M7="","x",M7-D7)` |  |
| R | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| S | Giá bán KH | nhập | ô gõ phép tính số (không chép số) | 9 |
| T | Dự kiến ngày thu tiền | nhập |  |  |
| U | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng): | nhập |  |  |
| V | Dự kiến ngày ra hết hàng | tính | `=if($F8="","","30 ngày")` |  |
| W | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| X | Ngày dự kiến ra hết tồn | nhập |  |  |
| Y | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| AA | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !w:w"` | 1001 |
| AB | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` | 1001 |
| AC | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:y"` | 1001 |
| AD | Diễn giải Nguyên nhân/ Lý do | tính | `="COMPUTED_VALUE"` |  |
| AE | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 1000 |
| AF | Sẵn kho NCC / Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:al"` | 1001 |
| AG | SL lần 1 | tính | `="COMPUTED_VALUE"` |  |
| AH | Ngày lần 2 | tính | `="COMPUTED_VALUE"` |  |
| AI | SL lần 2 | tính | `="COMPUTED_VALUE"` |  |
| AJ | Ngày lần 3 | tính | `="COMPUTED_VALUE"` |  |
| AK | SL lần 3 | tính | `="COMPUTED_VALUE"` |  |
| AL | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `="COMPUTED_VALUE"` |  |
| AM | Sẵn kho NCC (trừ đã nhận) | tính | `="COMPUTED_VALUE"` |  |
| AN | Đã nhận | tính | `="COMPUTED_VALUE"` |  |
| AO | Không xử lý/ hủy | tính | `="COMPUTED_VALUE"` |  |
| AP | Ngày thực nhận | tính | `="COMPUTED_VALUE"` |  |
| AQ | bg > Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 1001 |
| AR | bh > Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 1001 |
| AY | bh > Sang | nhập |  |  |
| AZ | (không tên) | tính | `=month(D7)` |  |

<a id="f32-s8"></a>

## IDA › NHÂN SỰ

- **Quy mô:** 2 dòng có chữ, 0 cột có chữ (tới cột A); dòng tiêu đề cột: không rõ. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** .

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|

<a id="f32-s9"></a>

## IDA › Dự trù BTP IDA

- **Quy mô:** 962 dòng có chữ, 15 cột có chữ (tới cột O); dòng tiêu đề cột: 3. Ô công thức: 963. Vùng ô chọn: 4.
- **Loại cột:** 6 nhập, 5 tính, 4 chọn.
- **Khối cột:** B ** Bắc buộc*; C *M+N+O*; D *Công thức*; E *PYC TP TỪ 18.08.25 Mã YC của KD*; F *G+H+I*; G–I ** Bắc buộc*; J *Cập nhật lý do thay đổi*; K *Ngày áp dụng CTSX đã duyệt*; L–O ** Bắc buộc*.
- **Lấy từ sheet khác trong tệp:** PYC TP TỪ 18.08.25.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(B4="","",SUBTOTAL(3,$B$4:B4))` |  |
| B | * Bắc buộc > Mã YC của KD | nhập |  |  |
| C | M+N+O > Công thức/ tên BTP | tính | `=M4&" "&N4&" - "&O4` |  |
| D | Còn tồn dự trù | tính | `=F4-E4` |  |
| E | PYC TP TỪ 18.08.25 Mã YC của KD > Tổng đơn | tính | `=SUMIF('PYC TP TỪ 18.08.25'!$AG4:$AG1141,"RT123",'PYC TP TỪ 18.08.25'!$AH4:AH1141)` |  |
| F | G+H+I > Tổng dự trù | tính | `=G4+H4+I4` |  |
| G | * Bắc buộc > Tháng 10 | nhập |  |  |
| H | * Bắc buộc > Tháng 11 | nhập |  |  |
| I | * Bắc buộc > Tháng 12 | nhập |  |  |
| J | Cập nhật lý do thay đổi > Ghi chú nguyên nhân thay đổi CTSX | nhập |  |  |
| K | Ngày áp dụng CTSX đã duyệt > Ngày áp dụng | nhập |  |  |
| L | * Bắc buộc > Phân lọai | chọn | chọn: Chế phẩm diệt côn trùng, Phân loại, Phân/ Thuốc, Thuốc trừ bệnh, Thuốc trừ bệnh, Thuốc trừ cỏ, Thuốc trừ ốc, Thuốc trừ sâu |  |
| M | * Bắc buộc > Tên Pháp lý | chọn | chọn trong danh sách nơi gia công (21 giá trị) |  |
| N | * Bắc buộc > Dòng V | chọn | chọn: Dòng V1, Dòng V2, Dòng V3, Dòng V4, Dòng V5, Dòng V6 |  |
| O | * Bắc buộc > Màu BTP | chọn | chọn: Màu đỏ, Màu cam, Màu xanh dương, Màu vàng trà, Chuẩn, Màu vàng, Màu trắng sữa, Màu hồng, Màu đỏ nhạt, Màu đỏ đậm, Màu tím nhạt, Màu tím đậm, Màu tím, Bột trắng ngà, Bột vàng nghệ, Dạng cốm màu trắng ngà, Dạng viên màu cam, Màu chưa xác định, Màu xanh, Màu nâu  ... |  |

<a id="f32-s10"></a>

## IDA › ĐƠN HÀNG TRƯỚC NGÀY 19.06.2024

- **Quy mô:** 1001 dòng có chữ, 41 cột có chữ (tới cột AQ); dòng tiêu đề cột: 4. Ô công thức: 19733. Vùng ô chọn: 0.
- **Loại cột:** 21 nhập, 20 tính.
- **Khối cột:** A–Y *PHIẾU YÊU CẦU ĐẶT HÀNG THÀNH PHẨM (KD điền)*; Z–AQ *THÔNG TIN CHUNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 20 cột, Tự động 18 cột, Công thức 3 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** DANH SÁCH TỔNG, PYC.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Thương hiệu yêu cầu | nhập |  |  |
| E | Mã Hàng | nhập |  |  |
| F | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$X:$X"` |  |
| G | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| H | ĐVT | nhập |  |  |
| I | SL đặt (gồm khuyến mãi) | nhập |  |  |
| J | Màu BTP ruột | nhập |  |  |
| K | Dòng công thức | nhập |  |  |
| L | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| M | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| N | Lấy mẫu | nhập |  |  |
| O | Yêu cầu khác | nhập |  |  |
| P | Số ngày SX | nhập |  |  |
| Q | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| R | Giá bán KH | nhập |  |  |
| S | Dự kiến ngày thu tiền | nhập |  |  |
| T | NVL khách mang qua | nhập |  |  |
| U | Dự kiến ngày ra hết hàng | nhập |  |  |
| V | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| W | Ngày dự kiến ra hết tồn | nhập |  |  |
| X | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| Z | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !v:v"` | 993 |
| AA | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` | 993 |
| AB | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 993 |
| AC | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 993 |
| AD | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 994 |
| AE | Sẵn kho NCC / Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 993 |
| AF | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 993 |
| AG | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 993 |
| AH | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 993 |
| AI | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 993 |
| AJ | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 993 |
| AK | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 993 |
| AL | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 993 |
| AM | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 993 |
| AN | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ak:ak"` | 993 |
| AO | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 993 |
| AP | Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 992 |
| AQ | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 992 |

<a id="f32-s11"></a>

## IDA › 2. Dòng công thức

- **Quy mô:** 999 dòng có chữ, 7 cột có chữ (tới cột G); dòng tiêu đề cột: 2. Ô công thức: 995. Vùng ô chọn: 0.
- **Loại cột:** 7 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > STT | nhập |  |  |
| B | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > TÊN PHÁP LÝ 1 | nhập |  |  |
| C | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > TÊN PHÁP LÝ 2 | nhập |  |  |
| D | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > CÔNG THỨC ÁP DỤNG CHO KD TƯƠNG ỨNG | nhập |  |  |
| E | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > Màu chuẩn | nhập |  |  |
| F | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > Màu thực tế | nhập |  |  |
| G | DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC > Phụ gia/ Pha thêm | nhập |  |  |

<a id="f32-s12"></a>

## IDA › Tổng hợp SP

- **Quy mô:** 497 dòng có chữ, 5 cột có chữ (tới cột E); dòng tiêu đề cột: 1. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 5 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã HH | nhập |  |  |
| C | TÊN SẢN PHẨM | nhập |  |  |
| D | SẢN PHẨM NỘI BỘ | nhập |  |  |
| E | TÊN PHÁP LÝ | nhập |  |  |

<a id="f32-s13"></a>

## IDA › SP hết hạn hợp quy

- **Quy mô:** 23 dòng có chữ, 10 cột có chữ (tới cột K); dòng tiêu đề cột: 3. Ô công thức: 48. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập, 1 tính.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| B | Tên pháp lý > HÓA ĐƠN ĐẦU VÀO | nhập |  |  |
| C | IDA > Quy cách | nhập |  |  |
| D | IDA > Dòng | nhập |  |  |
| E | IDA > lượng hàng cần bán (T) | nhập |  |  |
| F | IDA > Chai | nhập | ô gõ phép tính số (không chép số) | 4 |
| G | IDA > chai, gói/thùng | nhập | ô gõ phép tính số (không chép số) | 12 |
| H | IDA > Lít/kg | tính | `=G6*0.45` | 12 |
| I | IDA > Đã duyệt: điều phối ghi | nhập |  |  |
| J | IDA > Chưa duyệt; điều phối ghi | nhập |  |  |
| K | IDA > Lít/kg | nhập | ô gõ phép tính số (không chép số) | 6 |

<a id="f32-s14"></a>

## IDA › Danh mục

- **Quy mô:** 12 dòng có chữ, 4 cột có chữ (tới cột E); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 4 nhập.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.
- **Các danh sách:** Trạng thái đơn hàng; Định nghĩa; Phân loại.

<a id="f32-s15"></a>

## IDA › B.BOO-CHI TIET NX

- **Quy mô:** 79 dòng có chữ, 14 cột có chữ (tới cột N); dòng tiêu đề cột: 3. Ô công thức: 412. Vùng ô chọn: 0.
- **Loại cột:** 11 tính, 3 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Tự động 8 cột, Kd nhập 3 cột, Đp nhập 1 cột, Đp nhập note kho 1 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=SUBTOTAL(3,$C$6:C6)` |  |
| B | MÃ ĐƠN ĐẶT HÀNG | nhập |  |  |
| C | MÃ HÀNG | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !f:f"` | 20 |
| D | TÊN SP | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !G:G"` | 20 |
| E | TÊN PHÁP LÝ | tính | `=index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` | 8 |
| F | SL ĐẶT HÀNG (Thùng) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !J:J"` | 35 |
| G | TỒN KHO HÀNG LỖI (thùng) | nhập |  |  |
| H | TỒN NCC (thùng) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 33 |
| I | DR.XANH (thùng) / TỒN 1.1.25 | tính | `=SUBTOTAL(9,I6:I974)` |  |
| J | NHẬP | tính | `=SUBTOTAL(9,J6:J974)` | 74 |
| K | XUẤT | tính | `=SUBTOTAL(9,K6:K974)` |  |
| L | TỒN CUỐI | tính | `=IF(J21+K21> 0,J21-K21,"")` | 2 |
| M | NSX | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !BJ:BJ"` | 73 |
| N | GHI CHÚ (Ngày xuất, số lượng) | nhập |  |  |

<a id="f32-s16"></a>

## ABA › ĐƠN HÀ LONG 19.6

- **Quy mô:** 221 dòng có chữ, 31 cột có chữ (tới cột AU); dòng tiêu đề cột: 1. Ô công thức: 170. Vùng ô chọn: 0.
- **Loại cột:** 27 nhập, 4 tính.
- **Lấy từ sheet khác trong tệp:** ABA.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Mã đơn đặt hàng | nhập |  |  |
| D | Ngày yêu cầu | tính | `=index(ABA!AR:AR,match(C76,ABA!C:C,0))` |  |
| E | Thương hiệu yêu cầu | tính | `=index(ABA!AS:AS,match(C76,ABA!C:C,0))` |  |
| F | Mã Hàng | nhập |  |  |
| G | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| H | Tên pháp lý | tính | `=IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` |  |
| I | ĐVT | nhập |  |  |
| J | SL đặt (gồm khuyến mãi) | nhập |  |  |
| K | Màu BTP ruột | nhập |  |  |
| L | Dòng công thức | nhập |  |  |
| M | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| N | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| O | Lấy mẫu | nhập |  |  |
| P | Yêu cầu khác | nhập |  |  |
| Q | Số ngày SX | nhập |  |  |
| R | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| S | Giá bán KH | nhập |  |  |
| T | Dự kiến ngày thu tiền | nhập |  |  |
| U | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng) | nhập |  |  |
| V | Dự kiến ngày ra hết hàng | nhập |  |  |
| W | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| X | Ngày dự kiến ra hết tồn | nhập |  |  |
| Y | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| AA | Yêu cầu KD bổ sung | nhập |  |  |
| AB | NCC sản xuất | nhập |  |  |
| AC | Trạng thái đơn | nhập |  |  |
| AD | Ngày gửi đơn cho NCC | nhập |  |  |
| AE | Diễn giải Nguyên nhân/ Lý do | nhập |  |  |
| AF | Ngày đóng gói (dự kiến có hàng tại NCC) | nhập |  |  |
| AG | Sẵn kho NCC | nhập |  |  |

<a id="f32-s17"></a>

## ABA › ĐƠN HÀNG NAUY

- **Quy mô:** 32 dòng có chữ, 43 cột có chữ (tới cột AT); dòng tiêu đề cột: 4. Ô công thức: 213. Vùng ô chọn: 0.
- **Loại cột:** 22 nhập, 21 tính.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 21 cột, Tự động 17 cột, Công thức 2 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Mã đơn đặt hàng | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Thương hiệu yêu cầu | nhập |  |  |
| F | Mã Hàng | nhập |  |  |
| G | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| H | Tên pháp lý | tính | `=IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` |  |
| I | ĐVT | nhập |  |  |
| J | SL đặt (gồm khuyến mãi) | nhập |  |  |
| K | Màu BTP ruột | nhập |  |  |
| L | Dòng công thức | nhập |  |  |
| M | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| N | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| O | Lấy mẫu | nhập |  |  |
| P | Yêu cầu khác | nhập |  |  |
| Q | Số ngày SX | tính | `=if(M6="","x",M6-D6)` |  |
| R | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| S | Giá bán KH | nhập |  |  |
| T | Dự kiến ngày thu tiền | nhập |  |  |
| U | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng) | nhập |  |  |
| V | Dự kiến ngày ra hết hàng | nhập |  |  |
| W | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| X | Ngày dự kiến ra hết tồn | nhập |  |  |
| Y | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| AA | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !W:W"` | 22 |
| AB | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` | 7 |
| AC | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 7 |
| AD | Ngày gửi đơn cho NCC | nhập |  |  |
| AE | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 7 |
| AF | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 7 |
| AG | Sẵn kho NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 7 |
| AH | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 7 |
| AI | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 7 |
| AJ | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 7 |
| AK | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 7 |
| AL | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 7 |
| AM | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 7 |
| AN | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 7 |
| AO | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 7 |
| AP | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 7 |
| AQ | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !am:am"` | 7 |
| AR | Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 7 |
| AS | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 7 |

<a id="f32-s18"></a>

## ABA › ABA

- **Quy mô:** 2251 dòng có chữ, 49 cột có chữ (tới cột AX); dòng tiêu đề cột: 4. Ô công thức: 46931. Vùng ô chọn: 1.
- **Loại cột:** 25 tính, 24 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 21 cột, Tự động 17 cột, Công thức 2 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | (không tên) | tính | `=AB7` |  |
| C | Mã đơn đặt hàng | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Thương hiệu yêu cầu | nhập |  |  |
| F | Mã Hàng | nhập |  |  |
| G | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 2 |
| H | Tên pháp lý | tính | `=IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"`; chọn: PBVL AGAMA SUPPORT, PBVL QUANTITY NEW, PBVL RUN FAST | 1 |
| I | ĐVT | nhập |  |  |
| J | SL đặt (gồm khuyến mãi) | nhập | ô gõ phép tính số (không chép số) | 1 |
| K | Màu BTP ruột | nhập |  |  |
| L | Dòng công thức | nhập |  |  |
| M | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| N | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| O | Lấy mẫu | nhập |  |  |
| P | Yêu cầu khác | nhập |  |  |
| Q | Số ngày SX | tính | `=if(M8="","x",M8-D8)` |  |
| R | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| S | Giá bán KH | nhập | ô gõ phép tính số (không chép số) | 16 |
| T | Dự kiến ngày thu tiền | nhập |  |  |
| U | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng) | nhập |  |  |
| V | Dự kiến ngày ra hết hàng | nhập |  |  |
| W | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| X | Ngày dự kiến ra hết tồn | nhập |  |  |
| Y | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| Z | (không tên) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` |  |
| AA | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !W:W"` | 1645 |
| AB | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !$B:$B"` | 2240 |
| AC | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 2242 |
| AD | Ngày gửi đơn cho NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !AA:AA"` | 159 |
| AE | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 2242 |
| AF | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 2242 |
| AG | Sẵn kho NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 2242 |
| AH | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 2242 |
| AI | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 2242 |
| AJ | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 2242 |
| AK | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 2242 |
| AL | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 2242 |
| AM | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 2242 |
| AN | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 2242 |
| AO | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 2242 |
| AP | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 2242 |
| AQ | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !am:am"` | 2242 |
| AR | Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 2242 |
| AS | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 2242 |
| AT | KINH DOANH NOTE | nhập |  |  |
| AU | YC CHẬM NHẤT | tính | `=AT1762` |  |
| AV | PHẢN HỒI CỦA (người) | nhập |  |  |
| AW | TRẠNG THÁI DUYỆT NHÃN | nhập |  |  |

<a id="f32-s19"></a>

## ABA › BÁO CÁO KHO CŨ

- **Quy mô:** 289 dòng có chữ, 22 cột có chữ (tới cột V); dòng tiêu đề cột: 6. Ô công thức: 285. Vùng ô chọn: 0.
- **Loại cột:** 20 nhập, 2 tính.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** KHO.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | MÃ ĐƠN HÀNG | tính | `=FILTER(IMPORTRANGE("[tệp: <ID>]","BÁO CÁO KHO!A:U"` |  |
| B | STT | nhập |  |  |
| C | THƯƠNG HIỆU | nhập |  |  |
| D | MÃ HH | nhập |  |  |
| E | TÊN SẢN PHẨM | nhập |  |  |
| F | TÊN PHÁP LÝ | nhập |  |  |
| G | NGÀY LÊN ĐƠN | nhập |  |  |
| H | NGÀY YÊU CẦU VỀ HÀNG | nhập |  |  |
| I | TRẠNG THÁI ĐƠN HÀNG | nhập |  |  |
| J | LỊCH SỬ NHẬN HÀNG | nhập |  |  |
| K | Đơn vị tính | nhập |  |  |
| L | SL ĐẶT HÀNG | nhập |  |  |
| M | SL ĐÃ NHẬN VỀ KHO (đã có phiếu NK) | nhập |  |  |
| N | SL đang nhận về kho (chưa có phiếu NK) | nhập |  |  |
| O | ĐANG SẢN XUẤT | nhập |  |  |
| P | ĐANG CÒN TỒN Ở NCC (THÙNG) | nhập |  |  |
| Q | ĐANG CÒN TỒN Ở NCC (THÀNH PHẨM) | nhập |  |  |
| R | Ngày sẵn kho NCC | nhập |  |  |
| S | NCC | nhập |  |  |
| T | GHI CHÚ | nhập |  |  |
| U | CHI TIẾT VTBB | nhập |  |  |
| V | DIỄN GIẢI | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 282 |

Ô tính phía trên bảng:

- `E2`: `=TODAY()`

<a id="f32-s20"></a>

## ABA › Xem xét chuyển NCC

- **Quy mô:** 166 dòng có chữ, 20 cột có chữ (tới cột V); dòng tiêu đề cột: 2. Ô công thức: 570. Vùng ô chọn: 0.
- **Loại cột:** 14 nhập, 6 tính.
- **Khối cột:** A–O *THÔNG TIN CHUNG*; P–V *CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH*.
- **Lấy từ sheet khác trong tệp:** Trang tính7.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Mã HH | nhập |  |  |
| C | THÔNG TIN CHUNG > TÊN HÀNG | tính | `=IFERROR(INDEX('Trang tính7'!$X:$X,MATCH(B54,'Trang tính7'!$A:$A,0)),"")` |  |
| D | THÔNG TIN CHUNG > KHÁCH HÀNG/ THƯƠNG HIỆU | tính | `=IFERROR(INDEX('Trang tính7'!$C:$C,MATCH($B54,'Trang tính7'!$A:$A,0)),"")` |  |
| E | THÔNG TIN CHUNG > TÊN ĐĂNG KÝ | tính | `=IFERROR(INDEX('Trang tính7'!$G:$G,MATCH($B54,'Trang tính7'!$A:$A,0)),"")` |  |
| F | THÔNG TIN CHUNG > MÀU NGUYÊN LIỆU | tính | `=IFERROR(INDEX('Trang tính7'!$H:$H,MATCH($B54,'Trang tính7'!$A:$A,0)),"")` |  |
| G | THÔNG TIN CHUNG > TÊN NHÃN HIỆU (NB) | nhập |  |  |
| H | THÔNG TIN CHUNG > NCC | nhập |  |  |
| I | THÔNG TIN CHUNG > QUY CÁCH SẢN PHẨM | nhập |  |  |
| J | THÔNG TIN CHUNG > QUY CÁCH THÙNG | nhập |  |  |
| K | THÔNG TIN CHUNG > VTBB TỒN | nhập |  |  |
| L | (không tên) | tính | `=M54/K54` |  |
| M | (không tên) | tính | `=K5*L5` |  |
| P | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > VTBB | nhập |  |  |
| Q | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > PHÁP LÝ | nhập |  |  |
| R | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > CÔNG THỨC, TÍNH NĂNG | nhập |  |  |
| S | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > NGOẠI DẠNG | nhập |  |  |
| T | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > NGUYÊN LIỆU | nhập |  |  |
| U | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > SỐ LƯỢNG ĐẶT HÀNG | nhập |  |  |
| V | CÁC VẤN ĐỀ VƯỚNG MẮC CỦA KINH DOANH > KỊCH BẢN CHUYỂN | nhập |  |  |

<a id="f32-s21"></a>

## ABA › Trang tính10

- **Quy mô:** 13 dòng có chữ, 5 cột có chữ (tới cột F); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 5 nhập.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.

<a id="f32-s22"></a>

## ABA › Trang tính7

- **Quy mô:** 5584 dòng có chữ, 24 cột có chữ (tới cột X); dòng tiêu đề cột: không rõ. Ô công thức: 93269. Vùng ô chọn: 0.
- **Loại cột:** 24 tính.
- **Nguồn IMPORTRANGE:** `<ID>` › NHÃN MÁC (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** MÁC.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s23"></a>

## Dr Xanh › DR XANH

- **Quy mô:** 37 dòng có chữ, 40 cột có chữ (tới cột AP); dòng tiêu đề cột: 4. Ô công thức: 620. Vùng ô chọn: 0.
- **Loại cột:** 20 nhập, 20 tính.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 21 cột, Tự động 15 cột, Công thức 2 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Thương hiệu yêu cầu | nhập |  |  |
| E | Mã Hàng | nhập |  |  |
| F | Tên SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 1 |
| G | Tên pháp lý | tính | `=index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` |  |
| H | ĐVT | nhập |  |  |
| I | SL đặt (gồm khuyến mãi) | nhập |  |  |
| J | Màu BTP ruột | nhập |  |  |
| K | Dòng công thức | nhập |  |  |
| L | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| M | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| N | Lấy mẫu | nhập |  |  |
| O | Yêu cầu khác | nhập |  |  |
| P | Số ngày SX | tính | `=if(L7="","x",L7-C7)` |  |
| Q | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| R | Giá bán KH | nhập |  |  |
| S | Dự kiến ngày thu tiền | nhập |  |  |
| T | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng): | nhập |  |  |
| U | Dự kiến ngày ra hết hàng | nhập |  |  |
| V | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| W | Ngày dự kiến ra hết tồn | nhập |  |  |
| X | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| Z | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !W:W"` | 30 |
| AA | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 30 |
| AB | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 30 |
| AC | Vật tư bao bì | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 30 |
| AD | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 30 |
| AE | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 30 |
| AF | Sẵn kho NCC | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 30 |
| AG | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 30 |
| AH | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 30 |
| AI | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 30 |
| AJ | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 30 |
| AK | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 30 |
| AL | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 30 |
| AM | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 30 |
| AN | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 30 |
| AO | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ak:ak"` | 30 |
| AP | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 30 |

<a id="f32-s24"></a>

## Dr Xanh › Trang tính15

- **Quy mô:** 6 dòng có chữ, 0 cột có chữ (tới cột A); dòng tiêu đề cột: không rõ. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** .

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|

<a id="f32-s25"></a>

## Dr Xanh › quy trình

- **Quy mô:** 23 dòng có chữ, 7 cột có chữ (tới cột G); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 7 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Danh mục | nhập |  |  |
| C | Ns triển khai | nhập |  |  |
| D | Link kèm theo | nhập |  |  |
| E | Group zalo | nhập |  |  |
| F | Nhân sự phụ trách | nhập |  |  |
| G | Chi tiết | nhập |  |  |

<a id="f32-s26"></a>

## Dr Xanh › Sự cố

- **Quy mô:** 6 dòng có chữ, 46 cột có chữ (tới cột AX); dòng tiêu đề cột: 6. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 46 nhập.
- **Khối cột:** A *STT*; B *Trạng thái*; C *Mã đơn sự cố/ yêu cầu*; D *Ngày cập nhật thông tin*; E *BP/ Nơi yêu cầu (NCC, KD, kho, KH ...)*; F *Phân loại thương hiệu*; G *Nhà cung cấp TP*; H *Mã hàng*; I *Tên hàng*; J *Tên pháp lý*; K *QC thùng*; L–N *Số lượng cần xử lý*; O *Số lô*; P *Ngày sản xuất*; Q *Group tiếp nhận*; R *Phân loại lỗi (Cải tiến, thay đổi, lỗi)*; S *Chi tiết lỗi (xì chai, móp chai, vỡ thùng, lỗi đặc ruột ... )*; T–X *Thông tin từ khách hàng*; Y–AB *Tồn kho khác (nếu có thông tin)*; AC–AE *Đề xuất phương án xử lý từ kinh doanh/ khách hàng*; AF–AG *Thông tin cần người yêu cầu cung cấp thêm*; AH *Xác định sơ bộ nguyên nhân + phương án xử lý*; AI–AQ *XÁC ĐỊNH NHÓM CÔNG VIỆC CẦN XỬ LÝ (chi tiết trong cuộc họp)*; AR–AT *XÁC ĐỊNH LỖI / YÊU CẦU*; AU *Tiến độ thực hiện*; AV *Ghi chú khác TỪ ĐIỀU PHÔI & MƠ*; AW *KHO ĐANG CHỨA HÀNG*; AX *check TRÙNG DRIVE QUẢN LÝ SX*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 13 cột, Công thức 5 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| B | Trạng thái | nhập |  |  |
| C | Mã đơn sự cố | nhập |  |  |
| D | Ngày cập nhật thông tin | nhập |  |  |
| E | BP/ Nơi yêu cầu (NCC, KD, kho, KH ...) | nhập |  |  |
| F | Phân loại thương hiệu | nhập |  |  |
| G | Nhà cung cấp TP | nhập |  |  |
| H | Mã hàng | nhập |  |  |
| I | Tên hàng | nhập |  |  |
| J | Tên pháp lý | nhập |  |  |
| K | QC thùng | nhập |  |  |
| L | Số lượng thùng cần xử lý | nhập |  |  |
| M | Số lượng gói/chai/can cần xử lý | nhập |  |  |
| N | Số lượng thực tế trả (từ khách về kho) | nhập |  |  |
| O | Số lô | nhập |  |  |
| P | Ngày sản xuất | nhập |  |  |
| Q | GROUP NHẬN | nhập |  |  |
| R | Phân loại lỗi | nhập |  |  |
| S | Chi tiết lỗi | nhập |  |  |
| T | Tên khách | nhập |  |  |
| U | Số lượng đã bán theo từng số lô | nhập |  |  |
| V | Ngày giao khách | nhập |  |  |
| W | Số lượng tồn kho tại khách | nhập |  |  |
| X | Hóa đơn pháp lý | nhập |  |  |
| Y | Nhà máy | nhập |  |  |
| Z | Kho Dr. Xanh | nhập |  |  |
| AA | R&D | nhập |  |  |
| AB | Khác | nhập |  |  |
| AC | Số lượng mẫu KD/ KH đề xuất gửi về kiểm tra | nhập |  |  |
| AD | Đề xuất phương án chi tiết | nhập |  |  |
| AE | Thời gian dự kiến xử lý | nhập |  |  |
| AF | Thông tin cần người yêu cầu cung cấp thêm | nhập |  |  |
| AH | XĐ SƠ BỘ | nhập |  |  |
| AI | Pháp lý | nhập |  |  |
| AJ | VTBB | nhập |  |  |
| AK | NL | nhập |  |  |
| AL | GV | nhập |  |  |
| AM | ĐP | nhập |  |  |
| AN | Hóa đơn đầu vào/ đầu ra > Chi tiết đầu vào đầu ra của hóa đơn | nhập |  |  |
| AO | Số lượng đã đóng lùi date tránh đóng vượt lượng tồ > Số lượng đã đóng lùi date tránh đóng vượt lượng tồn | nhập |  |  |
| AP | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > Kiểm tra ngày đóng lùi date cũ tránh đóng hàng trồng date | nhập |  |  |
| AR | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > Nguyên nhân chính | nhập |  |  |
| AS | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > Phương án chốt với bộ phận yêu cầu | nhập |  |  |
| AT | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > Bộ phận/ đơn vị chịu trách nhiệm về chi phí phát sinh (nếu có) | nhập |  |  |
| AU | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > ĐP chốt phương án | nhập |  |  |
| AV | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > ghi chú khác | nhập |  |  |
| AW | Kiểm tra ngày đóng lùi date cũ tránh đóng hàng chồ > Hàng lưu kho | nhập |  |  |

<a id="f32-s27"></a>

## Dr Xanh › DM sản phẩm Dr.Xanh

- **Quy mô:** 6 dòng có chữ, 5 cột có chữ (tới cột E); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 5 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Mã Hàng | nhập |  |  |
| B | Tên SP | nhập |  |  |
| C | Tên pháp lý | nhập |  |  |
| D | Mã ruột | nhập |  |  |
| E | Màu ruột | nhập |  |  |

<a id="f32-s28"></a>

## KHNB › DANH MỤC

- **Quy mô:** 17 dòng có chữ, 6 cột có chữ (tới cột I); dòng tiêu đề cột: 4. Ô công thức: 0. Vùng ô chọn: 1.
- **Loại cột:** 5 nhập, 1 chọn.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.
- **Các danh sách:** STT; Chi tiết; Form; Tên sheet; Drive các thương hiệu.

<a id="f32-s29"></a>

## KHNB › 1. BC TỒN KHO BTP TỔNG HỢP

- **Quy mô:** 291 dòng có chữ, 22 cột có chữ (tới cột V); dòng tiêu đề cột: không rõ. Ô công thức: 5036. Vùng ô chọn: 0.
- **Loại cột:** 22 tính.
- **Nguồn IMPORTRANGE:** 3. XUẤT NHẬP TỒN NL, BTP › 8.Tồn kho Tổng (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Tổng.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s30"></a>

## KHNB › 2. MOQ BTP

- **Quy mô:** 151 dòng có chữ, 17 cột có chữ (tới cột Q); dòng tiêu đề cột: không rõ. Ô công thức: 2052. Vùng ô chọn: 0.
- **Loại cột:** 17 tính.
- **Nguồn IMPORTRANGE:** 3. XUẤT NHẬP TỒN NL, BTP › 2.MOQ BTP (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** BTP.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s31"></a>

## KHNB › 3. CHÍNH SÁCH KHÁC NCC GC

- **Quy mô:** 16 dòng có chữ, 11 cột có chữ (tới cột K); dòng tiêu đề cột: không rõ. Ô công thức: 128. Vùng ô chọn: 0.
- **Loại cột:** 11 tính.
- **Nguồn IMPORTRANGE:** 3. XUẤT NHẬP TỒN NL, BTP › 2.1 Các chính sách khác của NCC (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** NCC.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s32"></a>

## KHNB › 4. PYC NL, BTP

- **Quy mô:** 103 dòng có chữ, 27 cột có chữ (tới cột AC); dòng tiêu đề cột: 3. Ô công thức: 100. Vùng ô chọn: 2.
- **Loại cột:** 25 nhập, 2 chọn.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 12 cột, Kd nhập 10 cột, Click 2 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | Ngày dự trù | nhập |  |  |
| D | Thương hiệu | chọn | chọn: ABA, IDA, N2SBIO |  |
| E | Phân loại | chọn | chọn: Bán thành phẩm, Nguyên liệu, Thành phẩm |  |
| F | NCC nhập kho | nhập |  |  |
| G | Mã NL/BTP | nhập |  |  |
| H | Tên NL/BTP | nhập |  |  |
| I | Dòng V | nhập |  |  |
| J | Màu | nhập |  |  |
| K | DVT | nhập |  |  |
| L | Số lượng cần dự trù | nhập |  |  |
| M | Ngày cần báo giá (nếu có) | nhập |  |  |
| N | Ngày cần hàng | nhập |  |  |
| O | Nhiều tháng tách nhiều dòng > Tháng sử dụng | nhập |  |  |
| P | Các thông tin bắt buộc cần để lấy hoá đơn / QC thùng | nhập |  |  |
| Q | QC hộp | nhập |  |  |
| R | QC Chai/túi | nhập |  |  |
| S | Yêu cầu khác (nếu có) | nhập |  |  |
| U | KD DUYỆT (SX ghi nhận) / Ngày duyệt | nhập |  |  |
| V | SL mua | nhập |  |  |
| W | Giá | nhập |  |  |
| X | Ngày công nợ | nhập |  |  |
| Z | Thời gian dự kiến có hàng | nhập |  |  |
| AA | Hiện trạng tiến độ | nhập |  |  |
| AB | Chi tiết tiến độ | nhập |  |  |
| AC | Ngày thực tế giao | nhập |  |  |

<a id="f32-s33"></a>

## KHNB › 5. BC TỒN KHO VTBB

- **Quy mô:** 2999 dòng có chữ, 19 cột có chữ (tới cột S); dòng tiêu đề cột: không rõ. Ô công thức: 52695. Vùng ô chọn: 0.
- **Loại cột:** 19 tính.
- **Nguồn IMPORTRANGE:** 4. XUẤT NHẬP TỒN - VTBB › TỒN KHO (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** KHO.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s34"></a>

## KHNB › 6. PYC VTBB

- **Quy mô:** 103 dòng có chữ, 22 cột có chữ (tới cột X); dòng tiêu đề cột: 3. Ô công thức: 101. Vùng ô chọn: 1.
- **Loại cột:** 20 nhập, 1 chọn, 1 tính.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 9 cột, Kd nhập 8 cột, Click 1 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** PYC KD.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | Ngày dự trù | nhập |  |  |
| D | Thương hiệu | chọn | chọn: ABA, IDA, N2SBIO |  |
| E | Kho nhận | nhập |  |  |
| F | Mã VTBB | nhập |  |  |
| G | Tên VTBB | nhập |  |  |
| H | DVT | nhập |  |  |
| I | Số lượng cần dự trù | nhập |  |  |
| J | Ngày cần báo giá (nếu có) | nhập |  |  |
| K | Ngày cần hàng | nhập |  |  |
| L | Nhiều tháng tách nhiều dòng > Tháng sử dụng | nhập |  |  |
| M | Nhiều tháng tách nhiều dòng > Mục đích mua | nhập |  |  |
| N | Nhiều tháng tách nhiều dòng > Mã HH/Tên Pháp lý sử dụng | nhập |  |  |
| O | Yêu cầu khác (nếu có) | nhập |  |  |
| Q | KD DUYỆT (SX ghi nhận) / Ngày duyệt | tính | `=QUERY(IMPORTRANGE("[tệp: 4. XUẤT NHẬP TỒN - VTBB]", "'PYC KD'!q6:x"` |  |
| R | SL mua | nhập |  |  |
| S | Ngày công nợ | nhập |  |  |
| U | Thời gian dự kiến có hàng | nhập |  |  |
| V | Hiện trạng tiến độ | nhập |  |  |
| W | Chi tiết tiến độ | nhập |  |  |
| X | Ngày thực tế giao | nhập |  |  |

<a id="f32-s35"></a>

## KHNB › ĐƠN HÀNG XỬ LÝ BP.SX

- **Quy mô:** 999 dòng có chữ, 41 cột có chữ (tới cột AQ); dòng tiêu đề cột: 4. Ô công thức: 18101. Vùng ô chọn: 0.
- **Loại cột:** 23 tính, 18 nhập.
- **Khối cột:** A–Y *PHIẾU YÊU CẦU ĐẶT HÀNG THÀNH PHẨM (KD điền)*; Z–AQ *THÔNG TIN CHUNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 21 cột, Tự động 17 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, PYC.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Thương hiệu yêu cầu | nhập |  |  |
| E | Mã Hàng | nhập |  |  |
| F | Tên SP | tính | `=IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` | 1 |
| G | Tên pháp lý | tính | `=IFERROR(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!D:$D"` | 2 |
| H | ĐVT | nhập |  |  |
| I | SL đặt (gồm khuyến mãi) | nhập |  |  |
| J | Màu BTP ruột | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$h:$h"` |  |
| K | Dòng công thức | nhập |  |  |
| L | Yêu cầu / Ngày sẵn kho NCC | nhập |  |  |
| M | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| N | Lấy mẫu | nhập |  |  |
| O | Yêu cầu khác | nhập |  |  |
| P | Số ngày SX | tính | `=if(L9="","x",L9-C9)` |  |
| Q | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| R | Giá bán KH | nhập |  |  |
| S | Dự kiến ngày thu tiền | nhập |  |  |
| T | NVL khách mang qua | nhập |  |  |
| U | Dự kiến ngày ra hết hàng | tính | `=if($F10="","","30 ngày")` |  |
| V | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| W | Ngày dự kiến ra hết tồn | nhập |  |  |
| X | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| Z | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !W:W"` | 993 |
| AA | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` | 992 |
| AB | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 993 |
| AC | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 992 |
| AD | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 993 |
| AE | Sẵn kho NCC / Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 992 |
| AF | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 992 |
| AG | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 992 |
| AH | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 992 |
| AI | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 992 |
| AJ | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 992 |
| AK | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 992 |
| AL | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 992 |
| AM | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 992 |
| AN | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ak:ak"` | 992 |
| AO | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 993 |
| AP | Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 993 |
| AQ | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 993 |

Ô tính phía trên bảng:

- `AO1`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"`
- `AP1`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"`
- `AQ1`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"`
- `AO2`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"`
- `AP2`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"`
- `AQ2`: `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"`

<a id="f32-s36"></a>

## KHNB › PYC TP TỪ 18.08.25

- **Quy mô:** 1137 dòng có chữ, 61 cột có chữ (tới cột BO); dòng tiêu đề cột: 3. Ô công thức: 3533. Vùng ô chọn: 3.
- **Loại cột:** 38 nhập, 20 tính, 3 chọn.
- **Khối cột:** A–AF *ĐẶT HÀNG NHÀ MÁY*; AG–AJ ** Bắc buộc*; AK–BA *BÁO CÁO KẾ HOẠCH SẢN XUẤT*; BB–BI *BÁO CÁO NHẬN HÀNG*; BJ–BO *BÁO CÁO SỰ CỐ TẠM THỜI CHƯA SỬ DỤNG*.
- **Sheet tự ghi cách nhập trên đầu cột:** Công thức 42 cột, Bắc buộc (*)nhập 9 cột, Nhập 9 cột, Chọn 1 cột, Kd nhập 1 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG, Dự trù BTP KHNB, KHAI BÁO CÔNG THỨC BTP.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | tính | `=IF(C4="","",SUBTOTAL(3,$C$4:C4))` |  |
| B | NCC đề xuất Tạo danh mục | chọn | chọn trong danh sách nơi gia công (10 giá trị) |  |
| C | Mã đơn đặt hàng (po) (ATP/ ITP theo thương hiệu + mmddyy + stt) | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Trạng thái kiểm duyệt nhãn Kinh doanh theo dõi | chọn | chọn: Đã duyệt, Chờ duyệt, Hủy nhãn |  |
| F | Thương hiệu | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$J:$J"` |  |
| G | Mã hàng Tạo danh mục | nhập |  |  |
| H | Tên sp | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| I | Phân loại | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$F:$F"` |  |
| J | Tên pháp lý | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$G:$G"` |  |
| K | Công thức Tạo danh mục | chọn | chọn: Dòng V1, Dòng V2, Dòng V3, Dòng V4, Dòng V5, Dòng V6 |  |
| L | Màu btp (Dạng + màu) | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$H:$H"` |  |
| M | ĐVT | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$o:$o"` |  |
| N | Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| O | SLTP/Thùng | nhập |  |  |
| P | Sl thành phẩm (gồm khuyến mãi) | tính | `=O4*N4` |  |
| Q | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| R | Số ngày sản xuất | tính | `=if(Q4="","x",Q4-D4)` |  |
| S | SL mẫu kinh doanh cần | nhập |  |  |
| T | Yêu cầu khác | nhập |  |  |
| U | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| V | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| W | Đã dự trù Nhãn mã yc | nhập |  |  |
| X | Đã dự trù BTP MÃ YC | nhập |  |  |
| Y | Tên khách hàng | nhập |  |  |
| Z | Giá bán khách hàng | nhập |  |  |
| AA | Ngày dự kiến thu tiền | nhập |  |  |
| AB | Dự kiến ngày ra hết hàng | nhập |  |  |
| AC | SL tồn | nhập |  |  |
| AF | Quy cách sp | tính | `=IFERROR(INDEX(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| AG | Mã YC của KD | nhập |  |  |
| AH | Lượng btp sd/đơn | tính | `=iferror((VALUE(REGEXEXTRACT($AF4,"\d+")) * IF(REGEXMATCH($AF4,"kg\|L"` |  |
| AI | Còn tồn | tính | `=IFERROR(index(('KHAI BÁO CÔNG THỨC BTP'!$D26:$D1137),MATCH($AG26,('KHAI BÁO CÔNG THỨC BTP'!$B26:$B1137))),"")` | 1 |
| AK | Ncc sản xuất thực tế | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 21 |
| AL | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AM | Ngày đủ nvl (đã xác nhận với ncc) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AN | Diễn giải biến động kế hoạch sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AO | Số lượng thành phẩm đủ nvl sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AP | Ngày dự kiến sẵn kho | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AR | Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` |  |
| AS | Sl lần 1 | nhập |  |  |
| AT | Ngày lần 2 | nhập |  |  |
| AU | Sl lần 1 | nhập |  |  |
| AV | Ngày lần 3 | nhập |  |  |
| AW | Sl lần 3 | nhập |  |  |
| AX | Tổng sl sẵn kho ncc | nhập |  |  |
| AY | Date | nhập |  |  |
| AZ | Số lô | nhập |  |  |
| BB | Lab kiểm mẫu trước khi giao hàng | nhập |  |  |
| BC | Sl đã nhận | nhập |  |  |
| BD | Kế hoạch số lượng nhận | nhập |  |  |
| BE | Kế hoạch ngày nhận | nhập |  |  |
| BF | Xe + tài xế nhận | nhập |  |  |
| BG | Lịch sử nhận hàng | nhập |  |  |
| BH | Số phiếu xuất kho ncc | nhập |  |  |
| BJ | Ngày phát sinh sự cố | nhập |  |  |
| BK | Mã sự cố | nhập |  |  |
| BL | Mã xử lí | nhập |  |  |
| BM | Nguyên nhân | nhập |  |  |
| BN | Trạng thái xử lí | nhập |  |  |
| BO | Số lượng xử lí | nhập |  |  |

<a id="f32-s37"></a>

## KHNB › Từ 19.06.2024

- **Quy mô:** 983 dòng có chữ, 43 cột có chữ (tới cột AS); dòng tiêu đề cột: 4. Ô công thức: 17493. Vùng ô chọn: 1.
- **Loại cột:** 22 tính, 19 nhập, 2 chọn.
- **Khối cột:** G–AS *công thức*.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập 21 cột, Tự động 18 cột.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, MÁC.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | NCC | nhập |  |  |
| D | Ngày yêu cầu | nhập |  |  |
| E | Thương hiệu yêu cầu | nhập |  |  |
| F | Mã Hàng | nhập |  |  |
| G | Tên SP | tính | `=index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| H | Tên pháp lý | tính | `=index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$d:$d"` |  |
| I | ĐVT | chọn | chọn từ vùng `#REF!` |  |
| J | SL đặt (gồm khuyến mãi) | nhập | ô gõ phép tính số (không chép số) | 4 |
| K | Màu BTP ruột | chọn | chọn từ vùng `#REF!` |  |
| L | Dòng công thức | nhập |  |  |
| M | Yêu cầu | nhập |  |  |
| N | NCC thành phẩm đề xuất (nếu có) | nhập |  |  |
| O | Lấy mẫu | nhập |  |  |
| P | Yêu cầu khác | nhập |  |  |
| Q | Số ngày SX | tính | `=if(M17="","x",M17-D17)` | 2 |
| R | Thông tin khách hàng / Tên Khách hàng | nhập |  |  |
| S | Giá bán KH | nhập |  |  |
| T | Dự kiến ngày thu tiền | nhập |  |  |
| U | 1/ NVL khách mang qua 2/ VTBB phát sinh thêm ngoài (Can/chai/túi; Nhãn, Thùng): | nhập |  |  |
| V | Dự kiến ngày ra hết hàng | nhập |  |  |
| W | Tồn kho Dr.Xanh / SL tồn | nhập |  |  |
| X | Ngày dự kiến ra hết tồn | nhập |  |  |
| Y | Nội dung bổ sung theo yêu cầu của SX (nếu có) | nhập |  |  |
| AA | Yêu cầu KD bổ sung | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !W:W"` | 952 |
| AB | NCC sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !B:B"` | 973 |
| AC | Trạng thái đơn | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !x:x"` | 969 |
| AD | Diễn giải Nguyên nhân/ Lý do | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !y:y"` | 954 |
| AE | Ngày đóng gói (dự kiến có hàng tại NCC) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ao:ao"` | 965 |
| AF | Sẵn kho NCC / Ngày lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ab:ab"` | 958 |
| AG | SL lần 1 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ac:ac"` | 951 |
| AH | Ngày lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ad:ad"` | 951 |
| AI | SL lần 2 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ae:ae"` | 951 |
| AJ | Ngày lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !af:af"` | 951 |
| AK | SL lần 3 | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ag:ag"` | 951 |
| AL | CẬP NHẬT SỐ LƯỢNG / Chưa sản xuất | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ah:ah"` | 640 |
| AM | Sẵn kho NCC (trừ đã nhận) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !ai:ai"` | 951 |
| AN | Đã nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !aj:aj"` | 950 |
| AO | Không xử lý/ hủy | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 950 |
| AP | Ngày thực nhận | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !al:al"` | 952 |
| AQ | Vật tư bao bì / Hiện trạng | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bg:bg"` | 964 |
| AR | Ghi chú | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","TỔNG SHEET ĐP & HT !bh:bh"` | 964 |
| AS | (không tên) | tính | `=iferror(INDEX(IMPORTRANGE("[tệp: <ID>]","NHÃN MÁC!a:a"` |  |

<a id="f32-s38"></a>

## KHNB › N2

- **Quy mô:** 38 dòng có chữ, 41 cột có chữ (tới cột AP); dòng tiêu đề cột: không rõ. Ô công thức: 974. Vùng ô chọn: 0.
- **Loại cột:** 41 tính.
- **Nguồn IMPORTRANGE:** `<ID>` › N2SBIO (1 ô).
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** N2SBIO.
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s39"></a>

## KHNB › DR XANH

- **Quy mô:** 37 dòng có chữ, 41 cột có chữ (tới cột AP); dòng tiêu đề cột: không rõ. Ô công thức: 883. Vùng ô chọn: 0.
- **Loại cột:** 41 tính.
- **Nguồn IMPORTRANGE:** DR XANH - YÊU CẦU ĐẶT HÀNG TP › DR XANH  (1 ô).
- Cả sheet là kết quả một công thức kéo dữ liệu về (ô đầu sheet); tiêu đề cột theo tệp nguồn.

<a id="f32-s40"></a>

## KHNB › PHÁP LÝ (một khách hàng)

- **Quy mô:** 27 dòng có chữ, 15 cột có chữ (tới cột O); dòng tiêu đề cột: 2. Ô công thức: 25. Vùng ô chọn: 0.
- **Loại cột:** 15 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Hiện trạng | nhập |  |  |
| C | Mã hàng hóa | nhập |  |  |
| D | Tên theo đơn đặt hàng | nhập |  |  |
| E | PHÁP LÝ (khách hàng) > Tên pháp lý | nhập |  |  |
| F | PHÁP LÝ (khách hàng) > Hoạt chất theo giấy đăng ký | nhập |  |  |
| G | PHÁP LÝ (khách hàng) > Mã CODE | nhập |  |  |
| H | PHÁP LÝ (khách hàng) > Màu sản phẩm | nhập |  |  |
| I | PHÁP LÝ (khách hàng) > Ghi chú | nhập |  |  |
| J | PHÁP LÝ (khách hàng) > Giấy đăng ký bản Việt | nhập |  |  |
| K | PHÁP LÝ (khách hàng) > Thông báo tiếp nhận hợp quy bản việt | nhập |  |  |
| L | PHÁP LÝ (khách hàng) > Thông báo tiếp nhận hợp quy bản anh | nhập |  |  |
| M | PHÁP LÝ (khách hàng) > Công bố hộ quy tiếng Việt | nhập |  |  |
| N | PHÁP LÝ (khách hàng) > Công bố hộ quy tiếng Anh | nhập |  |  |
| O | PHÁP LÝ (khách hàng) > Link | nhập |  |  |

<a id="f32-s41"></a>

## KHNB › GỬI GIÁ CHO (một khách hàng)

- **Quy mô:** 15 dòng có chữ, 17 cột có chữ (tới cột Q); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 17 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | NGÀY BÁO GIÁ | nhập |  |  |
| B | SẢN PHẨM | nhập |  |  |
| C | Tên pháp lý | nhập |  |  |
| D | Hoạt chất theo tên pháp lý | nhập |  |  |
| E | ĐVT | nhập |  |  |
| F | QC 20 Lít | nhập |  |  |
| G | Số lượng đặt theo DVT | nhập |  |  |
| H | Số lượng thành phẩm đặt hàng | nhập |  |  |
| I | BTP/ Lít (kg) | nhập |  |  |
| J | BTP theo qui cách 20 Lít (25 kg) | nhập |  |  |
| K | Vật tư bao bì, phí gia công chiết rót, KCS, QA, QC, vận chuyển 20 Lit (25kg) | nhập |  |  |
| L | Đơn giá thành phẩm | nhập |  |  |
| M | Thành tiền | nhập |  |  |
| N | Giấy đăng kí | nhập |  |  |
| O | TBTNHQ tiếng Việt | nhập |  |  |
| P | TBTNHQ tiếng Anh | nhập |  |  |
| Q | Ghi chú | nhập |  |  |

<a id="f32-s42"></a>

## KHNB › BẢNG KÊ NHẬN HÀNG

- **Quy mô:** 49 dòng có chữ, 13 cột có chữ (tới cột M); dòng tiêu đề cột: 2. Ô công thức: 98. Vùng ô chọn: 0.
- **Loại cột:** 7 nhập, 6 tính.
- **Khối cột:** B–C *DVKH Điền*; D–E *Tự động*; F–H *DVKH Điền*; I–M *Điều phối Điền*.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** Bang chi tiet dinh muc, DANH SÁCH TỔNG.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | DVKH Điền > NCC | nhập |  |  |
| C | DVKH Điền > MÃ HH | nhập |  |  |
| D | TÊN SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'Bang chi tiet dinh muc'!$C:$C"` |  |
| E | MÀU NGUYÊN LIỆU | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!H:H"` |  |
| F | DVKH Điền > THÙNG/CAN | nhập |  |  |
| G | DVKH Điền > THỜI GIAN | nhập |  |  |
| H | DVKH Điền > THÔNG TIN NGƯỜI NHẬN | nhập |  |  |
| I | Điều phối Điền > THÔNG TIN NHẬN | nhập |  |  |
| J | Điều phối Điền > Quy cách SP | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$L:$L"` |  |
| K | Điều phối Điền > Quy cách thùng | tính | `=iferror(index(importrange("[tệp: QUẢN LÝ NHÃN MÁC IDA GROUP]","'DANH SÁCH TỔNG'!$M:$M"` |  |
| L | Điều phối Điền > Tổng số kg/thùng, lít/thùng | tính | `=concatenate(if(or(iserror(search("*ml*",J3))=false,iserror(search("*gr*",J3))=false),(REGEXEXTRACT(J3,"\d+")/1000)*K3,(REGEXEXTRACT(J3,"\d+"))*K3)," ",if(iserror(search("*l*",J3))=false,"lít","kg"))` |  |
| M | Điều phối Điền > Tổng số kg, lít | tính | `=F3*if(or(iserror(search("*ml*",J3))=false,iserror(search("*gr*",J3))=false),(REGEXEXTRACT(J3,"\d+")/1000)*K3,(REGEXEXTRACT(J3,"\d+"))*K3)` |  |
