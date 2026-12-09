# PHÁP LÝ SẢN PHẨM (CHUNG) (tệp thật 08/12)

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

Nhóm: Tệp đang chạy thật (nhận 08/12/2026). Nguồn: tệp Google Sheets *PHÁP LÝ SẢN PHẨM (CHUNG)*, bản xuất .xlsx ngày
08/12/2026 (không nằm trong repo). [Về cây danh mục](README.md)

## Tệp này là gì

Sổ pháp lý sản phẩm của công ty: mỗi dòng là một tên pháp lý (tên đăng ký) với giấy ủy quyền, giấy đăng ký / giấy lưu
hành, thông báo tiếp nhận hợp quy hoặc giấy chứng nhận hợp quy, hợp đồng với nơi gia công, link hồ sơ và cột cảnh báo hạn.
Theo *13. LINK DRIVE*, tệp ở trạng thái **Sử dụng**, bộ phận Pháp lý quản lý. Tệp *SX - ĐIỀU PHỐI THÀNH PHẨM* kéo sheet này
về sheet PHÁP LÝ SẢN PHẨM ([31](31-sx-dieu-phoi-thanh-pham.md)).

**Bản dùng để chép cấu trúc:** có hai bản cùng tên; hai bản giống cấu trúc, chỉ khác số dòng (bản có ngày 08/12: 374 dòng ở
sheet đang dùng, bản không ngày: 422 dòng). Chép theo bản có ngày.

## Cách đọc

Giống [31](31-sx-dieu-phoi-thanh-pham.md). Sheet đang dùng là **PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)**; *rev 28.4* và *(ngưng)*
là bản cũ giữ lại; *PHÁP LÝ SẢN PHẨM - (người)* là bản làm việc riêng của một người.

## Điểm cần biết

- Mỗi nhóm giấy tờ (ủy quyền, giấy đăng ký, hợp quy, hợp đồng) có một cột **CẢNH BÁO PHÁP LÝ** cùng một quy tắc: ngày hết
  hạn ghi *Vô hạn* là CÒN HẠN; đã qua ngày là HẾT HẠN; còn từ 180 ngày trở xuống là SẮP HẾT HẠN; còn lại là CÒN HẠN. Đây là
  quy tắc cảnh báo hạn giấy tờ mà màn Pháp lý sản phẩm của ERP cần giữ.
- Sheet *1. PHÁP LÝ SẢN PHẨM* của một tệp khác (mã chưa đối chiếu được, ghi `<ID>`) được kéo về một số cột; có thể là tệp
  pháp lý cũ.
- *DỮ LIỆU LUỒNG HỢP ĐỒNG* (2.975 dòng) nối tên pháp lý, tên hàng hóa và luồng hóa đơn; có 2.974 ô công thức nhưng nằm ở cột
  không có tiêu đề nên bảng cột chỉ thấy ba cột nhập.

## Mục lục

| # | Sheet | Dòng có chữ | Cột có tiêu đề | Ô công thức | Vai trò |
|---|---|---|---|---|---|
| 1 | [PHÁP LÝ SẢN PHẨM- rev 28.4](#f33-s0) | 196 | 18 | 766 | Bản cũ (rev 28/4) |
| 2 | [PHÁP LÝ SẢN PHẨM (ngưng)](#f33-s1) | 238 | 51 | 921 | Bản đã ngưng |
| 3 | [PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)](#f33-s2) | 374 | 43 | 1.463 | Bản đang dùng: ủy quyền, giấy đăng ký, hợp quy, hợp đồng, cảnh báo hạn |
| 4 | [PHÁP LÝ CỦA KHÁCH - ABA NHẬN UQ](#f33-s3) | 10 | 10 | 0 | Pháp lý của khách mà ABA nhận ủy quyền |
| 5 | [CHI PHÍ](#f33-s4) | 1 | 0 | 0 | Một dòng, chưa dùng |
| 6 | [Trang tính7](#f33-s5) | 13 | 3 | 0 | Nháp nhỏ |
| 7 | [PHÁP LÝ THUÊ TÊN - CÓ NHẬP KHẨU](#f33-s6) | 33 | 17 | 113 | Pháp lý thuê tên, hàng nhập khẩu |
| 8 | [DỮ LIỆU LUỒNG HỢP ĐỒNG](#f33-s7) | 2.975 | 4 | 2.974 | Tên pháp lý, tên hàng, luồng hóa đơn |
| 9 | [PHÁP LÝ SẢN PHẨM - (người)](#f33-s8) | 202 | 40 | 1.366 | Bản làm việc riêng của một người |
| 10 | [NHÁP](#f33-s9) | 12 | 8 | 0 | Nháp |

<a id="f33-s0"></a>

## PHÁP LÝ SẢN PHẨM- rev 28.4

- **Quy mô:** 196 dòng có chữ, 18 cột có chữ (tới cột Z); dòng tiêu đề cột: 2. Ô công thức: 766. Vùng ô chọn: 1.
- **Loại cột:** 14 nhập, 4 tính.
- **Khối cột:** A *STT*; B *Phân loại*; C *Tên pháp lý*; D *Công thức pháp lý*; E *Hiện Trạng KD*; F–L *ỦY QUYỀN*; M–R *GIẤY ĐĂNG KÝ*; S–W *THÔNG BÁO TIẾP NHẬN HỢP QUY*; X *LINK PHÁP LÝ*; Y–Z *CẢNH BÁO PHÁP LÝ: - CÒN HẠN: là những hồ sơ pháp lý còn hạn trên 180 n*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | tính | `=if(C197="","",ROW()-5)` |  |
| F | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| G | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| H | ỦY QUYỀN > Bên cho thuê ủy quyền | nhập |  |  |
| I | ỦY QUYỀN > Bên nhận thuê tên | nhập |  |  |
| J | ỦY QUYỀN > Ghi chú | nhập |  |  |
| K | ỦY QUYỀN > Hiện trạng | nhập |  |  |
| L | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IF(G4="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(G4), G4<>"", G4-TODAY()<=180), "SẮP HẾT HẠN", IF(G4<>"", "CÒN HẠN", "")))` |  |
| M | GIẤY ĐĂNG KÝ > Ngày hiệu lực | nhập |  |  |
| N | GIẤY ĐĂNG KÝ > Ngày hết hạn GDK/LH | nhập |  |  |
| O | GIẤY ĐĂNG KÝ > Đơn vị | nhập |  |  |
| P | GIẤY ĐĂNG KÝ > Hiện trạng | nhập |  |  |
| Q | GIẤY ĐĂNG KÝ > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(N4="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(N4), N4-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(N4), N4-TODAY()<=180), "SẮP HẾT HẠN", IF(N4<>"", "CÒN HẠN", "")))),"")` |  |
| S | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hiệu lực | nhập |  |  |
| T | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| U | THÔNG BÁO TIẾP NHẬN HỢP QUY > Đơn vị | nhập |  |  |
| V | THÔNG BÁO TIẾP NHẬN HỢP QUY > Hiện trạng | nhập |  |  |
| W | THÔNG BÁO TIẾP NHẬN HỢP QUY > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(T4="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(T4), T4-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(T4), T4-TODAY()<=180), "SẮP HẾT HẠN", IF(T4<>"", "CÒN HẠN", "")))),"")` |  |

<a id="f33-s1"></a>

## PHÁP LÝ SẢN PHẨM (ngưng)

- **Quy mô:** 238 dòng có chữ, 51 cột có chữ (tới cột BN); dòng tiêu đề cột: 3. Ô công thức: 921. Vùng ô chọn: 4.
- **Loại cột:** 41 nhập, 6 chọn, 4 tính.
- **Khối cột:** A *STT*; B *Phân loại*; C *Tên pháp lý*; D *Công thức pháp lý*; E *Hiện Trạng KD*; F–M *ỦY QUYỀN*; N–S *GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH*; T–Y *THÔNG BÁO TIẾP NHẬN HỢP QUY*; Z–AE *HỢP ĐỒNG*; AF *LINK PHÁP LÝ*; AG *Đơn vị liên hệ thuê*; AH *Lý do thuê*; AI–AJ *Thông tin của (người)*; AK–AR *Đơn vị gia công sản xuất đang hợp tác Đơn vị gia công sản xuất đang hợ*; AS *HÌNH THỨC*; AT *Đơn vị nhận hóa đơn đầu vào*; AU–BA *HỢP ĐỒNG NỘI BỘ Hợp đồng mua bán giữa đơn vị nhận hóa đơn đầu vào với*; BB–BG *Các thương hiệu đang sử dụng tên pháp lý*; BH–BN *Đơn vị gia công sản xuất đang hợp tác Đơn vị gia công sản xuất đang hợ*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| F | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| G | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| H | ỦY QUYỀN > Bên cho thuê ủy quyền | nhập |  |  |
| I | ỦY QUYỀN > Bên nhận thuê tên | nhập |  |  |
| J | ỦY QUYỀN > Ghi chú | nhập |  |  |
| K | ỦY QUYỀN > Hiện trạng | nhập |  |  |
| L | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IF(G5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(G5), G5<>"", G5-TODAY()<=180), "SẮP HẾT HẠN", IF(G5<>"", "CÒN HẠN", "")))` | 1 |
| N | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hiệu lực | nhập |  |  |
| O | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hết hạn GDK/LH | nhập |  |  |
| P | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Đơn vị | nhập |  |  |
| Q | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Hiện trạng | nhập |  |  |
| R | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(O5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(O5), O5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(O5), O5-TODAY()<=180), "SẮP HẾT HẠN", IF(O5<>"", "CÒN HẠN", "")))),"")` |  |
| T | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hiệu lực | nhập |  |  |
| U | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| V | THÔNG BÁO TIẾP NHẬN HỢP QUY > Đơn vị | nhập |  |  |
| W | THÔNG BÁO TIẾP NHẬN HỢP QUY > Hiện trạng | nhập |  |  |
| X | THÔNG BÁO TIẾP NHẬN HỢP QUY > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(U5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(U5), U5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(U5), U5-TODAY()<=180), "SẮP HẾT HẠN", IF(U5<>"", "CÒN HẠN", "")))),"")` |  |
| Z | HỢP ĐỒNG > Số hợp đồng | nhập |  |  |
| AA | HỢP ĐỒNG > Ngày hiệu lực | nhập |  |  |
| AB | HỢP ĐỒNG > Ngày hết hạn hợp đồng | nhập |  |  |
| AC | HỢP ĐỒNG > Bên bán | nhập |  |  |
| AD | HỢP ĐỒNG > Bên mua | nhập |  |  |
| AE | HỢP ĐỒNG > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(AB31="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(AB31), AB31-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(AB31), AB31-TODAY()<=180), "SẮP HẾT HẠN", IF(AB31<>"", "CÒN HẠN", "")))),"")` |  |
| AK | Thông tin của (người) > NCC1 | nhập |  |  |
| AL | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 1 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AM | Thông tin của (người) > NCC2 | nhập |  |  |
| AN | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 2 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AO | Thông tin của (người) > NCC3 | nhập |  |  |
| AP | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 3 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AQ | Thông tin của (người) > TÌNH TRẶNG HỢP ĐỒNG | nhập |  |  |
| AU | Đơn vị nhận hóa đơn đầu vào > ABA | nhập |  |  |
| AV | Đơn vị nhận hóa đơn đầu vào > IDA | nhập |  |  |
| AW | Đơn vị nhận hóa đơn đầu vào > AGRICARE | nhập |  |  |
| AX | Đơn vị nhận hóa đơn đầu vào > BAMBOO | nhập |  |  |
| AY | Đơn vị nhận hóa đơn đầu vào > DR.XANH | nhập |  |  |
| AZ | Đơn vị nhận hóa đơn đầu vào > N2SBIO | nhập |  |  |
| BA | Đơn vị nhận hóa đơn đầu vào > N2AGRO | nhập |  |  |
| BB | Các thương hiệu đang sử dụng tên pháp lý > IDA | nhập |  |  |
| BC | Các thương hiệu đang sử dụng tên pháp lý > ABA | nhập |  |  |
| BD | Các thương hiệu đang sử dụng tên pháp lý > N2SBIO | nhập |  |  |
| BE | Các thương hiệu đang sử dụng tên pháp lý > DR.XANH | nhập |  |  |
| BF | Các thương hiệu đang sử dụng tên pháp lý > BAMBOO | nhập |  |  |
| BG | Các thương hiệu đang sử dụng tên pháp lý > LOTUS | nhập |  |  |
| BH | Các thương hiệu đang sử dụng tên pháp lý > NCC1 | nhập |  |  |
| BI | Các thương hiệu đang sử dụng tên pháp lý > Phân loại sở hữu của bên mình khi hợp tác với NCC 1 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| BJ | Các thương hiệu đang sử dụng tên pháp lý > NCC2 | nhập |  |  |
| BK | Các thương hiệu đang sử dụng tên pháp lý > Phân loại sở hữu của bên mình khi hợp tác với NCC 2 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| BL | Các thương hiệu đang sử dụng tên pháp lý > NCC3 | nhập |  |  |
| BM | Các thương hiệu đang sử dụng tên pháp lý > Phân loại sở hữu của bên mình khi hợp tác với NCC 3 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| BN | Các thương hiệu đang sử dụng tên pháp lý > TÌNH TRẶNG HỢP ĐỒNG | nhập |  |  |

<a id="f33-s2"></a>

## PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)

- **Quy mô:** 374 dòng có chữ, 43 cột có chữ (tới cột BI); dòng tiêu đề cột: 3. Ô công thức: 1463. Vùng ô chọn: 5.
- **Loại cột:** 36 nhập, 4 chọn, 3 tính.
- **Khối cột:** A *STT*; B *Phân loại*; C *Tên pháp lý*; D *Công thức pháp lý*; E–F *Hiện Trạng KD*; G–N *ỦY QUYỀN*; O–S *GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH*; T–W *GIẤY CHƯNG NHẬN PHÙ HỢP QUY CHUẨN KỸ THUẬT CỦA TỔ CHỨC CHỨNG NHẬN / KẾ*; X–AB *CÔNG BỐ HỢP QUY*; AC–AG *THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY*; AH *LINK PHÁP LÝ*; AI *Đơn vị liên hệ thuê*; AJ *Lý do thuê*; AK–AL *Thông tin của (người)*; AM–AT *Đơn vị gia công sản xuất đang hợp tác Đơn vị gia công sản xuất đang hợ*; AU *HÌNH THỨC*; AV *Đơn vị nhận hóa đơn đầu vào*; AW–BC *HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng)*; BD–BI *Các thương hiệu đang sử dụng tên pháp lý*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| F | Hiện Trạng KD > Số | nhập |  |  |
| G | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| H | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| I | ỦY QUYỀN > Bên cho thuê ủy quyền | nhập |  |  |
| J | ỦY QUYỀN > Bên nhận thuê tên | nhập |  |  |
| K | ỦY QUYỀN > Hình thức sở hữu | chọn | chọn: Sở hữu, Thuê tên độc quyền, Thuê đại trà, Độc quyền phân phối, Mua hàng thành phẩm, Nhận UQ từ khách, Nhận UQ từ khách, có gia hạn pháp lý |  |
| L | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(H5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(H5), H5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(H5), H5-TODAY()<=180), "SẮP HẾT HẠN", IF(H5<>"", "CÒN HẠN", "")))),"")` |  |
| N | ỦY QUYỀN > Số | nhập |  |  |
| O | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hiệu lực | nhập |  |  |
| P | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hết hạn | nhập |  |  |
| Q | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Đơn vị | nhập |  |  |
| R | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(P5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(P5), P5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(P5), P5-TODAY()<=180), "SẮP HẾT HẠN", IF(P5<>"", "CÒN HẠN", "")))),"")` |  |
| T | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Số | nhập |  |  |
| U | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày đánh giá | nhập |  |  |
| V | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Đơn vị | nhập |  |  |
| X | CÔNG BỐ HỢP QUY > Số | nhập |  |  |
| Y | CÔNG BỐ HỢP QUY > Ngày công bố | nhập |  |  |
| Z | CÔNG BỐ HỢP QUY > Đơn vị công bố | nhập |  |  |
| AB | CÔNG BỐ HỢP QUY > Số | nhập |  |  |
| AC | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Ngày hiệu lực | nhập |  |  |
| AD | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| AE | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Đơn vị | nhập |  |  |
| AF | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(AD5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(AD5), AD5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(AD5), AD5-TODAY()<=180), "SẮP HẾT HẠN", IF(AD5<>"", "CÒN HẠN", "")))),"")` |  |
| AM | Thông tin của (người) > NCC1 | nhập |  |  |
| AN | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 1 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AO | Thông tin của (người) > NCC2 | nhập |  |  |
| AP | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 2 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AQ | Thông tin của (người) > NCC3 | nhập |  |  |
| AR | Thông tin của (người) > Phân loại sở hữu của bên mình khi hợp tác với NCC 3 | chọn | chọn: Sở hữu, Phân phối, Thuê tên, Nhận UQ |  |
| AS | Thông tin của (người) > TÌNH TRẶNG HỢP ĐỒNG | nhập |  |  |
| AW | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > Số hợp đồng | nhập |  |  |
| AX | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > Ngày hiệu lực | nhập |  |  |
| AY | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > Ngày hết hạn hợp đồng | nhập |  |  |
| AZ | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > Bên bán | nhập |  |  |
| BA | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > Bên mua | nhập |  |  |
| BB | HỢP ĐỒNG NỘI BỘ (Tick (x) nếu có hợp đồng) > CẢNH BÁO PHÁP LÝ | nhập |  |  |
| BD | Các thương hiệu đang sử dụng tên pháp lý > IDA | nhập |  |  |
| BE | Các thương hiệu đang sử dụng tên pháp lý > ABA | nhập |  |  |
| BF | Các thương hiệu đang sử dụng tên pháp lý > N2SBIO | nhập |  |  |
| BG | Các thương hiệu đang sử dụng tên pháp lý > DR.XANH | nhập |  |  |
| BH | Các thương hiệu đang sử dụng tên pháp lý > BAMBOO | nhập |  |  |
| BI | Các thương hiệu đang sử dụng tên pháp lý > LOTUS | nhập |  |  |

<a id="f33-s3"></a>

## PHÁP LÝ CỦA KHÁCH - ABA NHẬN UQ

- **Quy mô:** 10 dòng có chữ, 10 cột có chữ (tới cột J); dòng tiêu đề cột: 1. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 10 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | PHÂN LOẠI | nhập |  |  |
| C | BÊN ỦY QUYỀN | nhập |  |  |
| D | BÊN NHẬN ỦY QUYỀN | nhập |  |  |
| E | TÊN PHÁP LÝ | nhập |  |  |
| F | CÔNG THỨC PHÁP LÝ | nhập |  |  |
| G | NỘI DUNG ỦY QUYỀN | nhập |  |  |
| H | CUNG ỨNG | nhập |  |  |
| I | THỜI GIAN ỦY QUYỀN | nhập |  |  |
| J | GHI CHÚ | nhập |  |  |

<a id="f33-s4"></a>

## CHI PHÍ

- **Quy mô:** 1 dòng có chữ, 0 cột có chữ (tới cột C); dòng tiêu đề cột: không rõ. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** .

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|

<a id="f33-s5"></a>

## Trang tính7

- **Quy mô:** 13 dòng có chữ, 3 cột có chữ (tới cột C); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 3 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | THÁI NÔNG | nhập |  |  |
| B | ACODYL 35WWP | nhập |  |  |
| C | Hợp đồng mua bán/phân phối | nhập |  |  |

<a id="f33-s6"></a>

## PHÁP LÝ THUÊ TÊN - CÓ NHẬP KHẨU

- **Quy mô:** 33 dòng có chữ, 17 cột có chữ (tới cột V); dòng tiêu đề cột: 2. Ô công thức: 113. Vùng ô chọn: 1.
- **Loại cột:** 14 nhập, 3 tính.
- **Khối cột:** A *STT*; B *Phân loại*; C *Tên pháp lý*; D *Công thức pháp lý*; E *Hiện Trạng KD*; F–L *ỦY QUYỀN*; M–Q *GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH*; R–V *THÔNG BÁO TIẾP NHẬN HỢP QUY*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| F | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| G | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| H | ỦY QUYỀN > Bên cho thuê ủy quyền | nhập |  |  |
| I | ỦY QUYỀN > Bên nhận thuê tên | nhập |  |  |
| J | ỦY QUYỀN > Ghi chú | nhập |  |  |
| K | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IF(G4="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(G4), G4<>"", G4-TODAY()<=180), "SẮP HẾT HẠN", IF(G4<>"", "CÒN HẠN", "")))` |  |
| M | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hiệu lực | nhập |  |  |
| N | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hết hạn GDK/LH | nhập |  |  |
| O | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Đơn vị | nhập |  |  |
| P | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Hiện trạng | nhập |  |  |
| Q | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(N4="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(N4), N4-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(N4), N4-TODAY()<=180), "SẮP HẾT HẠN", IF(N4<>"", "CÒN HẠN", "")))),"")` |  |
| R | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hiệu lực | nhập |  |  |
| S | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| T | THÔNG BÁO TIẾP NHẬN HỢP QUY > Đơn vị | nhập |  |  |
| U | THÔNG BÁO TIẾP NHẬN HỢP QUY > Hiện trạng | nhập |  |  |
| V | THÔNG BÁO TIẾP NHẬN HỢP QUY > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(S5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(S5), S5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(S5), S5-TODAY()<=180), "SẮP HẾT HẠN", IF(S5<>"", "CÒN HẠN", "")))),"")` |  |

<a id="f33-s7"></a>

## DỮ LIỆU LUỒNG HỢP ĐỒNG

- **Quy mô:** 2975 dòng có chữ, 4 cột có chữ (tới cột E); dòng tiêu đề cột: 1. Ô công thức: 2974. Vùng ô chọn: 0.
- **Loại cột:** 4 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN PHÁP LÝ | nhập |  |  |
| C | TÊN HÀNG HÓA | nhập |  |  |
| E | LUỒNG HÓA ĐƠN | nhập |  |  |

<a id="f33-s8"></a>

## PHÁP LÝ SẢN PHẨM - (người)

- **Quy mô:** 202 dòng có chữ, 40 cột có chữ (tới cột AY); dòng tiêu đề cột: 3. Ô công thức: 1366. Vùng ô chọn: 2.
- **Loại cột:** 29 nhập, 11 tính.
- **Khối cột:** A *STT*; B *Phân loại*; C *Tên pháp lý*; D *Công thức pháp lý*; E *Hiện Trạng KD*; F–K *Đơn vị gia công sản xuất đang hợp tác (Là đơn vị sẽ gia công, sản xuất*; L–O *NCC 1*; P–S *NCC 2*; T–W *NCC 3*; X *HÌNH THỨC*; Y *Đơn vị nhận hóa đơn đầu vào*; Z–AF *HỢP ĐỒNG NỘI BỘ*; AG–AL *ỦY QUYỀN*; AM–AQ *GIẤY ĐĂNG KÝ - Thuốc BVTV: Giấy chứng nhận đăng ký thuốc BVTV - Phân b*; AR–AU *THÔNG BÁO TIẾP NHẬN HỢP QUY*; AV *LINK PHÁP LÝ*; AW–AY **NOTE HỒ SƠ PHÁP LÝ*.
- **Tham chiếu sheet ở tệp khác hoặc vùng đặt tên:** PHẨM.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| F | Hiện Trạng KD > NCC1 | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!F6:F"` | 76 |
| G | Hiện Trạng KD > Phân loại sở hữu của bên mình khi hợp tác với NCC 1 | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!G6:G"` | 75 |
| H | Hiện Trạng KD > NCC2 | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!H6:H"` | 73 |
| I | Hiện Trạng KD > Phân loại sở hữu của bên mình khi hợp tác với NCC 2 | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!I6:I"` | 75 |
| J | Hiện Trạng KD > NCC3 | nhập |  |  |
| K | Hiện Trạng KD > Phân loại sở hữu của bên mình khi hợp tác với NCC 3 | nhập |  |  |
| L | NCC 1 > Ngày hiệu lực | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!AX6:AX"` | 75 |
| M | NCC 1 > Ngày hết hạn | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!AY6:AY"` | 75 |
| N | NCC 1 > Nội dung | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!AZ6:AZ"` | 75 |
| O | NCC 1 > Link | tính | `=IFERROR((INDEX(IMPORTRANGE("[tệp: <ID>]","1. PHÁP LÝ SẢN PHẨM!BA6:BA"` | 75 |
| P | NCC 2 > Ngày hiệu lực | nhập |  |  |
| Q | NCC 2 > Ngày hết hạn | nhập |  |  |
| R | NCC 2 > Nội dung | nhập |  |  |
| S | NCC 2 > Link | nhập |  |  |
| T | NCC 3 > Ngày hiệu lực | nhập |  |  |
| U | NCC 3 > Ngày hết hạn | nhập |  |  |
| V | NCC 3 > Nội dung | nhập |  |  |
| W | NCC 3 > Link | nhập |  |  |
| Z | HỢP ĐỒNG NỘI BỘ > ABA | nhập |  |  |
| AA | HỢP ĐỒNG NỘI BỘ > IDA | nhập |  |  |
| AB | HỢP ĐỒNG NỘI BỘ > AGRICARE | nhập |  |  |
| AC | HỢP ĐỒNG NỘI BỘ > BAMBOO | nhập |  |  |
| AD | HỢP ĐỒNG NỘI BỘ > DR.XANH | nhập |  |  |
| AE | HỢP ĐỒNG NỘI BỘ > N2SBIO | nhập |  |  |
| AF | HỢP ĐỒNG NỘI BỘ > N2AGRO | nhập |  |  |
| AG | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| AH | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| AI | ỦY QUYỀN > Bên cho thuê ủy quyền | nhập |  |  |
| AJ | ỦY QUYỀN > Bên nhận thuê tên | nhập |  |  |
| AK | ỦY QUYỀN > Ghi chú | nhập |  |  |
| AL | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IF(AH5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(AH5), AH5<>"", AH5-TODAY()<=180), "SẮP HẾT HẠN", IF(AH5<>"", "CÒN HẠN", "")))` |  |
| AM | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| AN | ỦY QUYỀN > Ngày hết hạn GDK/LH | nhập |  |  |
| AO | ỦY QUYỀN > Đơn vị | nhập |  |  |
| AP | ỦY QUYỀN > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(AN5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(AN5), AN5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(AN5), AN5-TODAY()<=180), "SẮP HẾT HẠN", IF(AN5<>"", "CÒN HẠN", "")))),"")` |  |
| AR | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hiệu lực | nhập |  |  |
| AS | THÔNG BÁO TIẾP NHẬN HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| AT | THÔNG BÁO TIẾP NHẬN HỢP QUY > Đơn vị | nhập |  |  |
| AU | THÔNG BÁO TIẾP NHẬN HỢP QUY > CẢNH BÁO PHÁP LÝ | tính | `=IFERROR(IF(AS5="Vô hạn", "CÒN HẠN", IF(AND(ISNUMBER(AS5), AS5-TODAY()<0), "HẾT HẠN", IF(AND(ISNUMBER(AS5), AS5-TODAY()<=180), "SẮP HẾT HẠN", IF(AS5<>"", "CÒN HẠN", "")))),"")` |  |

<a id="f33-s9"></a>

## NHÁP

- **Quy mô:** 12 dòng có chữ, 8 cột có chữ (tới cột H); dòng tiêu đề cột: 1. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 8 nhập.
- Sheet danh sách chọn: chỉ ghi khối, không chép giá trị.
