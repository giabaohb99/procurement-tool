# 5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV)

Nhóm: Drive QL Giá vốn. Nguồn: `moi2/Drive QL Giá vốn/5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV).xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo tệp hướng dẫn)*; chuyển cho [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) *(theo tệp hướng dẫn)*

## Mục lục

- [Mục Lục](#f05-s0)
- [Quản lý nhãn mác](#f05-s1)
- [ĐIỀU PHỐI](#f05-s2)
- [DUYỆT ĐƠN HÀNG (ĐP TP)](#f05-s3)
- [BDM TP](#f05-s4)
- [LSX TP](#f05-s5)
- [Phí đóng gói NCC GC](#f05-s6)
- [Giá Nhập kho VTBB](#f05-s7)
- [Giá Nhập kho NLBTP](#f05-s8)
- [Bảng giá NCC GC](#f05-s9)
- [Cập nhật bảng giá KD](#f05-s10)
- [Chi tiết giá TP SX-KD (dự kiến ](#f05-s11)
- [Tổng hợp giá TP SX-KD (dự kiến ](#f05-s12)
- [Mẫu duyệt giá TP](#f05-s13)
- [Điều phối ĐH NLBTP](#f05-s14)
- [Mẫu duyệt giá NLBTP](#f05-s15)
- [Thông tin trả kết quả NLBTP KD](#f05-s16)
- [YÊU CẦU XỬ LÝ LẠI ](#f05-s17)

<a id="f05-s0"></a>

## Mục Lục

- **Dòng đầu sheet:** *STT · TÊN QUY TRÌNH · GẮN LINK · Loại Nghiệp vụ · NỘI DUNG THỰC HIỆN · Ghi chú · Nguồn lấy thông tin*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN QUY TRÌNH | nhập |  |  |
| C | GẮN LINK | nhập |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | NỘI DUNG THỰC HIỆN | nhập |  |  |
| F | Ghi chú | nhập |  |  |
| G | Nguồn lấy thông tin | nhập |  |  |

<a id="f05-s1"></a>

## Quản lý nhãn mác

- **Mục đích (theo hướng dẫn):** Tra cứu nhãn mác, mã nhãn của TP để tính đúng chi phí nhãn, bao bì khi duyệt đơn (theo Mục lục)
- **Dòng đầu sheet:** *Link: · QUẢN LÝ NHÃN MÁC IDA GROUP*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Link: > Mã HH | nhập |  |  |
| B | QUẢN LÝ NHÃN MÁC IDA GROUP > TÌNH TRẠNG SP | nhập |  |  |
| C | QUẢN LÝ NHÃN MÁC IDA GROUP > KHÁCH HÀNG/ THƯƠNG HIỆU | nhập |  |  |
| D | QUẢN LÝ NHÃN MÁC IDA GROUP > CTY PP | nhập |  |  |
| E | QUẢN LÝ NHÃN MÁC IDA GROUP > ĐẠI DIỆN PHÁP LÝ/ HÓA ĐƠN (Xuất hoá đơn đầu ra) | nhập |  |  |
| F | QUẢN LÝ NHÃN MÁC IDA GROUP > Dòng sản phẩm | nhập |  |  |
| G | QUẢN LÝ NHÃN MÁC IDA GROUP > Tên đăng ký | nhập |  |  |
| H | QUẢN LÝ NHÃN MÁC IDA GROUP > Nguyên liệu | nhập |  |  |
| I | QUẢN LÝ NHÃN MÁC IDA GROUP > TÊN NHÃN HIỆU (NB) | nhập |  |  |
| J | QUẢN LÝ NHÃN MÁC IDA GROUP > Cty nhận hóa đơn (Đầu vào) | nhập |  |  |
| K | QUẢN LÝ NHÃN MÁC IDA GROUP > NCC sản xuất | nhập |  |  |
| L | QUẢN LÝ NHÃN MÁC IDA GROUP > QUY CÁCH SẢN PHẨM | nhập |  |  |
| M | QUẢN LÝ NHÃN MÁC IDA GROUP > QUY CÁCH THÙNG | nhập |  |  |
| N | QUẢN LÝ NHÃN MÁC IDA GROUP > QC BAO | nhập |  |  |
| O | QUẢN LÝ NHÃN MÁC IDA GROUP > ĐVT chính | nhập |  |  |
| P | QUẢN LÝ NHÃN MÁC IDA GROUP > Chất liệu bao bì chứa | nhập |  |  |
| Q | QUẢN LÝ NHÃN MÁC IDA GROUP > Chất liệu nhãn | nhập |  |  |
| R | QUẢN LÝ NHÃN MÁC IDA GROUP > KT NHÃN | nhập |  |  |
| S | QUẢN LÝ NHÃN MÁC IDA GROUP > Loại thùng | nhập |  |  |
| T | QUẢN LÝ NHÃN MÁC IDA GROUP > KT THÙNG | nhập |  |  |
| U | QUẢN LÝ NHÃN MÁC IDA GROUP > Nhãn dán thùng | nhập |  |  |
| V | QUẢN LÝ NHÃN MÁC IDA GROUP > HỘP GIẤY | nhập |  |  |
| W | QUẢN LÝ NHÃN MÁC IDA GROUP > LƯU Ý SẢN PHẨM | nhập |  |  |
| X | QUẢN LÝ NHÃN MÁC IDA GROUP > Tên Sản Phẩm | nhập |  |  |
| Y | QUẢN LÝ NHÃN MÁC IDA GROUP > HÌNH ẢNH VTBB (chèn link drive) | nhập |  |  |
| Z | QUẢN LÝ NHÃN MÁC IDA GROUP > SP trong kho thực | nhập |  |  |
| AA | QUẢN LÝ NHÃN MÁC IDA GROUP > Ngày cập nhật tồn đầu kỳ | nhập |  |  |
| AB | QUẢN LÝ NHÃN MÁC IDA GROUP > Tồn đầu kỳ (chưa trừ hao hụt 5-10%) | nhập |  |  |
| AC | QUẢN LÝ NHÃN MÁC IDA GROUP > Phát sinh nhập | nhập |  |  |
| AD | QUẢN LÝ NHÃN MÁC IDA GROUP > Phát sinh xuất | nhập |  |  |
| AE | QUẢN LÝ NHÃN MÁC IDA GROUP > Tồn cuối kỳ (Theo đơn vị lẽ) | nhập |  |  |
| AF | QUẢN LÝ NHÃN MÁC IDA GROUP > Tồn cuối kỳ (Thùng) | nhập |  |  |
| AG | QUẢN LÝ NHÃN MÁC IDA GROUP > Tồn tối thiểu (Thùng) | nhập |  |  |
| AH | QUẢN LÝ NHÃN MÁC IDA GROUP > GHI CHÚ | nhập |  |  |
| AI | QUẢN LÝ NHÃN MÁC IDA GROUP > CHAI / XÔ / CAL / LON | nhập |  |  |
| AJ | QUẢN LÝ NHÃN MÁC IDA GROUP > NHÃN CHAI / TÚI | nhập |  |  |
| AK | QUẢN LÝ NHÃN MÁC IDA GROUP > TÚI | nhập |  |  |
| AL | QUẢN LÝ NHÃN MÁC IDA GROUP > THÙNG | nhập |  |  |
| AM | QUẢN LÝ NHÃN MÁC IDA GROUP > NDT | nhập |  |  |
| AN | QUẢN LÝ NHÃN MÁC IDA GROUP > NẮP | nhập |  |  |
| AO | QUẢN LÝ NHÃN MÁC IDA GROUP > HỘP | nhập |  |  |
| AP | QUẢN LÝ NHÃN MÁC IDA GROUP > HOẠT CHẤT | nhập |  |  |
| AQ | QUẢN LÝ NHÃN MÁC IDA GROUP > Trọng lượng | nhập |  |  |
| AR | QUẢN LÝ NHÃN MÁC IDA GROUP > DVT | nhập |  |  |

<a id="f05-s2"></a>

## ĐIỀU PHỐI

- **Mục đích (theo hướng dẫn):** Nhận đơn hàng TP từ Điều phối (mã TP, SL, NCC GC, ngày giao) làm căn cứ tính giá TP theo đơn (theo Mục lục)
- **Bước làm việc:** B13 Duyệt đơn hàng & giá TP
- **Dòng đầu sheet:** *ĐIỀU PHỐI THÀNH PHẢM*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 8.
- **Nhận dữ liệu từ:**
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › DUYỆT ĐƠN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s10) *(theo chữ chú trong sheet)* — Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF(D9="","",SUBTOTAL(3,$D$9:D9))` |  |
| B | Mã đơn đặt hàng (po) | nhập |  |  |
| C | Mới/xử lý > Trạng thái | nhập |  |  |
| D | Mới/xử lý > NCC đề xuất/mong muốn | nhập |  |  |
| E | Mới/xử lý > Ngày đơn hàng | nhập |  |  |
| F | Mới/xử lý > Thương hiệu | nhập |  |  |
| G | Mới/xử lý > Mã hàng | nhập |  |  |
| H | Mới/xử lý > Tên hàng | nhập |  |  |
| I | Mới/xử lý > Phân loại | nhập |  |  |
| J | Mới/xử lý > Tên pháp lý | nhập |  |  |
| K | Mới/xử lý > ĐVT | nhập |  |  |
| L | Mới/xử lý > Mã BDM BTP KD | nhập |  |  |
| M | Mới/xử lý > Quy cách thùng | nhập |  |  |
| N | Mới/xử lý > SL thành phẩm (thùng) | nhập |  |  |
| O | Mới/xử lý > Sl thành phẩm (chai/gói) | nhập |  |  |
| P | Mới/xử lý > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| Q | Mới/xử lý > Yêu cầu khác | nhập |  |  |
| R | Mới/xử lý > Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| S | Mới/xử lý > NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| T | Mới/xử lý > Số ngày sản xuất | tính | `=DATEDIF(E9,P9,"d")` |  |
| U | Mới/xử lý > Đã dự trù Nhãn mã yc | nhập |  |  |
| V | Mới/xử lý > Đã dự trù BTP MÃ YC | nhập |  |  |
| W | Mới/xử lý > Trạng thái NCC duyệt nhãn | nhập |  |  |
| X | Mới/xử lý > Giá bán chai/gói (giá thấp nhất CSBH) | nhập |  |  |
| Y | Mới/xử lý > Khảo sát VTBB | nhập |  |  |
| AA | Mới/xử lý > NCC sản xuất thực tế | nhập |  |  |
| AB | Mới/xử lý > Kiểm tra NCC | nhập |  |  |
| AC | Mới/xử lý > Ngày NB duyệt đủ điều kiện (7 BP) | nhập |  |  |
| AD | Mới/xử lý > Ngày đủ NVL (NL, VTBB) của NCC | nhập |  |  |
| AE | Mới/xử lý > Ngày NCC sản xuất (Nhập kho ngày cuối) | nhập |  |  |
| AF | Mới/xử lý > Số ngày gửi đơn hàng NCC (KD lên đơn) | tính | `=IFERROR(IF(AI9<>"", DATEDIF(E9,AI9,"d"), DATEDIF(E9,TODAY(),"d")), "")` |  |
| AG | Mới/xử lý > CẢNH BÁO | tính | `=IF(AF9>5,"TRỄ ĐƠN",IF(AF9>3,"LƯU Ý",""))` |  |
| AH | Mới/xử lý > Trạng thái đơn | nhập |  |  |
| AI | Mới/xử lý > Ngày gửi đơn NCC | nhập |  |  |
| AJ | Mới/xử lý > Ngày NCC xác nhận đủ NVL (NL/BTP, VTBB) | nhập |  |  |
| AK | Mới/xử lý > Ngày dự kiến NCC có hàng | nhập |  |  |
| AL | Mới/xử lý > Ngày gửi mẫu Lab | nhập |  |  |
| AM | Mới/xử lý > Ngày Lab phản hồi mẫu | nhập |  |  |
| AN | Mới/xử lý > Kết quả Lab | nhập |  |  |
| AO | Mới/xử lý > Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AP | Mới/xử lý > Ghi chú NCC | nhập |  |  |
| AR | Mới/xử lý > SL mẫu Lab (chai/gói) | nhập |  |  |
| AS | Mới/xử lý > SL KD đặt hàng (chai/gói) | tính | `=O9` |  |
| AT | Mới/xử lý > TC SL Gửi NCC (chai/gói) | nhập |  |  |
| AU | Mới/xử lý > TC SL NCC thực sản xuất (chai/gói) | nhập |  |  |
| AV | Mới/xử lý > TC SL xuất HĐ NCC (chai/gói) | nhập |  |  |
| AW | Mới/xử lý > TC SL đã nhận về (chai/gói) | nhập |  |  |
| AX | Mới/xử lý > SL còn lại chưa sản xuất (chai/gói) | nhập |  |  |
| AY | Mới/xử lý > SL đã NHẬN HĐ chưa nhận về (chai/gói) | nhập |  |  |
| AZ | Mới/xử lý > Cảnh báo | nhập |  |  |
| BB | Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG > BÊN MÌNH | lấy từ nơi khác |  |  |
| BC | Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG > KHÁCH HÀNG | lấy từ nơi khác |  |  |
| BD | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > NCC | lấy từ nơi khác |  |  |
| BF | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > NCC | lấy từ nơi khác |  |  |
| BH | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > CẤU THÀNH NỘI BỘ | lấy từ nơi khác |  |  |
| BI | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > CẤU THÀNH THUẾ | lấy từ nơi khác |  |  |
| BJ | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Tháng | tính | `=MONTH(E9)` |  |
| BK | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Năm | tính | `=YEAR(E9)` |  |
| BL | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Quí | tính | `=IF(BJ9>=10,"Quí 4",IF(BJ9>=7,"Quí 3",IF(BJ9>=4,"Quí 2","Quí 1")))` | 10 |
| BM | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Năm.Tháng | tính | `=BK9&"."&BJ9` |  |

Ô tính phía trên bảng (tổng, tham số):

- `AR7`: `=SUBTOTAL(9,AR9:AR11)`
- `AS7`: `=SUBTOTAL(9,AS9:AS11)`
- `AT7`: `=SUBTOTAL(9,AT9:AT11)`
- `AU7`: `=SUBTOTAL(9,AU9:AU11)`
- `AV7`: `=SUBTOTAL(9,AV9:AV11)`
- `AW7`: `=SUBTOTAL(9,AW9:AW11)`
- `AX7`: `=SUBTOTAL(9,AX9:AX11)`
- `AY7`: `=SUBTOTAL(9,AY9:AY11)`
- `AZ7`: `=SUBTOTAL(9,AZ9:AZ11)`

<a id="f05-s3"></a>

## DUYỆT ĐƠN HÀNG (ĐP TP)

- **Mục đích (theo hướng dẫn):** Nhận danh sách đơn Điều phối TP gửi duyệt; đối chiếu giá, SL trước khi GV / sếp duyệt (theo Mục lục)
- **Bước làm việc:** B13 Duyệt đơn hàng & giá TP
- **Dòng đầu sheet:** *Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · *
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 5.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › DUYỆT ĐƠN HÀNG (ĐP TP)](02-1-dau-vao-gia-von.md#f02-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › DUYỆT ĐƠN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s10) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [3. Duyệt đơn hàng QLDL › Tổng duyệt đơn hàng](10-3-duyet-don-hang-qldl.md#f10-s2) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | ĐỦ ĐIỀU KIỆN NB (7 BP) | nhập |  |  |
| B | Ngày NB duyệt đủ điều kiện | nhập |  |  |
| C | STT | nhập |  |  |
| D | Mã đơn đặt hàng (PO) | nhập |  |  |
| E | Trạng thái | nhập |  |  |
| F | NCC đề xuất/mong muốn | nhập |  |  |
| G | Ngày đơn hàng | nhập |  |  |
| H | Thương hiệu | nhập |  |  |
| I | Mã hàng | nhập |  |  |
| J | Tên hàng | nhập |  |  |
| K | Phân loại | nhập |  |  |
| L | Tên pháp lý | nhập |  |  |
| M | Đơn vị sản xuất trên nhãn | nhập |  |  |
| N | ĐVT | nhập |  |  |
| O | Mã BDM BTP | nhập |  |  |
| P | Quy cách thùng | nhập |  |  |
| Q | SL thành phẩm (thùng) | nhập |  |  |
| R | Sl thành phẩm (chai/gói) | nhập |  |  |
| S | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| T | Yêu cầu khác | nhập |  |  |
| U | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| V | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| W | Số ngày sản xuất | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | nhập |  |  |
| Y | Đã dự trù BTP MÃ YC | nhập |  |  |
| Z | Trạng thái NCC duyệt nhãn | nhập |  |  |
| AA | Giá bán chai/gói (giá thấp nhất CSBH) | nhập |  |  |
| AB | Khảo sát VTBB | nhập |  |  |
| AD | Ngày duyệt | nhập |  |  |
| AE | Trạng thái duyệt | nhập |  |  |
| AF | NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AG | Đơn vị NCC bán hàng | nhập |  |  |
| AH | Công ty cấu thành | nhập |  |  |
| AI | Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AJ | Dòng hoá đơn | nhập |  |  |
| AK | Rủi ro phải chấp nhận | nhập |  |  |
| AL | Ghi chú | nhập |  |  |
| AN | Ngày duyệt | nhập |  |  |
| AO | Trạng thái duyệt | nhập |  |  |
| AP | Sự cố có liên quan | nhập |  |  |
| AQ | Số lượng mẫu (chai/gói) | nhập |  |  |
| AS | Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AT | Ngày đủ NL/BTP Thuế | nhập |  |  |
| AU | Ngày duyệt | nhập |  |  |
| AV | Trạng thái duyệt | nhập |  |  |
| AW | Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AX | Mã BDM NL/BTP THUẾ | nhập |  |  |
| AY | Ngày sản xuất BTP | nhập |  |  |
| AZ | CÔNG THỨC | nhập |  |  |
| BA | MÀU BTP | nhập |  |  |
| BB | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BC | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BD | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BE | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BF | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BG | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BI | CẤU THÀNH THUẾ > Ngày đủ VTBB Nội bộ | nhập |  |  |
| BJ | CẤU THÀNH THUẾ > Ngày đủ VTBB Thuế | nhập |  |  |
| BK | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BL | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BM | CẤU THÀNH THUẾ > Mã BDM VTBB Nội bộ | nhập |  |  |
| BN | CẤU THÀNH THUẾ > Mã BDM VTBB Thuế | nhập |  |  |
| BO | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BP | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BQ | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BR | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BS | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BT | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BV | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BW | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BX | CẤU THÀNH THUẾ > Mã số chính sách giá | nhập |  |  |
| BY | CẤU THÀNH THUẾ > Hóa đơn lấy từ NCC | lấy từ nơi khác |  |  |
| BZ | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| CB | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| CC | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| CD | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| CF | CẤU THÀNH THUẾ > Ngày duyệt QLSX | nhập |  |  |
| CG | CẤU THÀNH THUẾ > QLSX duyệt | nhập |  |  |
| CH | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |

<a id="f05-s4"></a>

## BDM TP

- **Mục đích (theo hướng dẫn):** Bảng định mức NL / BTP / VTBB cho 1 đơn vị TP – dùng tính giá TP theo đơn (theo Mục lục)
- **Dòng đầu sheet:** *Công thức · Nhập · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - chưa rõ: sheet 1.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.1
  - chưa rõ: sheet 1.3 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3
  - chưa rõ: sheet 1.3 và sheet 1.4 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3 và sheet 1.4
  - chưa rõ: sheet 1.4 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4
  - chưa rõ: sheet 1.3.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3.1
  - chưa rõ: sheet 1.4.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4.1
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › BDM TP](02-1-dau-vao-gia-von.md#f02-s13) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm tp, ma btp ruot, ma don dau tien phat sinh bdm, ma hang, ma sp goc
  - [4. BDM thành phẩm › BDM TP](11-4-bdm-thanh-pham.md#f11-s8) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm tp, ma btp ruot, ma don dau tien phat sinh bdm, ma hang, ma sp goc
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > STT | nhập |  |  |
| B | Nhập > Mã đơn đầu tiên phát sinh BDM | nhập |  |  |
| C | Lấy từ sheet 1.1 > Ngày lên đơn | lấy từ nơi khác |  |  |
| D | Lấy từ sheet 1.1 > Mã hàng | lấy từ nơi khác |  |  |
| E | Lấy từ sheet 1.1 > Tên hàng | lấy từ nơi khác |  |  |
| F | Lấy từ sheet 1.1 > P/T | lấy từ nơi khác |  |  |
| G | Lấy từ sheet 1.1 > Tên Pháp Lý | lấy từ nơi khác |  |  |
| H | Lấy từ sheet 1.1 > Thương hiệu | lấy từ nơi khác |  |  |
| I | Lấy từ sheet 1.1 > ĐVT | lấy từ nơi khác |  |  |
| J | Lấy từ sheet 1.1 > Thể tích quy đổi (g/ml) | lấy từ nơi khác |  |  |
| K | Lấy từ sheet 1.1 > Thể tích trên nhãn | lấy từ nơi khác |  |  |
| L | Lấy từ sheet 1.1 > Quy cách thùng | lấy từ nơi khác |  |  |
| M | Lấy từ sheet 1.1 > Quy cách hộp | lấy từ nơi khác |  |  |
| N | Lấy từ sheet 1.1 > Mã SP gốc | lấy từ nơi khác |  |  |
| O | Lấy từ sheet 1.1 > Màu sản phẩm | lấy từ nơi khác |  |  |
| P | Lấy từ sheet 1.1 > Thành phẩm/ Cấu thành (Nội Bộ) | lấy từ nơi khác |  |  |
| Q | Lấy từ sheet 1.3 > CHI TIẾT ĐỊNH MỨC | lấy từ nơi khác |  |  |
| R | Lấy từ sheet 1.3 > Phân Loại | lấy từ nơi khác |  |  |
| S | Lấy từ sheet 1.3 > Mã vật tư | lấy từ nơi khác |  |  |
| T | Lấy từ sheet 1.3 và sheet 1.4 > TÊN VẬT TƯ | lấy từ nơi khác |  |  |
| U | Lấy từ sheet 1.3 > ĐVT | lấy từ nơi khác |  |  |
| V | Lấy từ sheet 1.3 > Chi tiết sử dụng/ 1 TP (Chai/ gói/ xô/ can) | tính | `=1/L10` (+1 mẫu khác) |  |
| W | Lấy từ sheet 1.3 > BĐM VTBB | lấy từ nơi khác |  |  |
| X | Lấy từ sheet 1.4 > Mã BTP Ruột | lấy từ nơi khác |  |  |
| Y | Công thức > Mã BĐM TP | tính | `="BĐMTP_"&D7&"_"&
TEXT(
MATCH(
D7&W7,
UNIQUE(
FILTER($D$7:$D1000&W$7:W1000,$D$7:$D1000=D7)
),
0
),
"00")` (+6 mẫu khác) |  |
| Z | Lấy từ sheet 1.3.1 > BĐM VTBB | lấy từ nơi khác |  |  |
| AA | Lấy từ sheet 1.4.1 > Mã BTP Ruột | lấy từ nơi khác |  |  |
| AB | Công thức > Mã BĐM TP | nhập |  |  |
| AC | Công thức > Duyệt BĐM | nhập |  |  |
| AD | Công thức > Ngày duyệt | nhập |  |  |

<a id="f05-s5"></a>

## LSX TP

- **Mục đích (theo hướng dẫn):** Lệnh sản xuất TP: SL sản xuất, NCC GC, ngày SX – để đối chiếu giá dự kiến và thực tế (theo Mục lục)
- **Dòng đầu sheet:** *STT · Mã đơn đầu tiên phát sinh BDM · Ngày lên đơn · Mã hàng · Tên hàng · P/T · Tên Pháp Lý · Thương hiệu · ĐVT · Thể tích quy đổi (g/ml) · Thể tích trên nhãn · Quy cách thùng · Quy cách hộp · Mã SP gốc · Màu sản phẩm · Thành phẩm/ Cấu thàn*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 2.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › LSX TP](02-1-dau-vao-gia-von.md#f02-s15) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, ma vat tu, so hoa don
  - [4. BDM thành phẩm › LSX TP](11-4-bdm-thanh-pham.md#f11-s14) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, ma vat tu, so hoa don
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã đơn đầu tiên phát sinh BDM | nhập |  |  |
| C | Ngày lên đơn | nhập |  |  |
| D | Mã hàng | nhập |  |  |
| E | Tên hàng | nhập |  |  |
| F | P/T | nhập |  |  |
| G | Tên Pháp Lý | nhập |  |  |
| H | Thương hiệu | nhập |  |  |
| I | ĐVT | nhập |  |  |
| J | Thể tích quy đổi (g/ml) | nhập |  |  |
| K | Thể tích trên nhãn | nhập |  |  |
| L | Quy cách thùng | nhập |  |  |
| M | Quy cách hộp | nhập |  |  |
| N | Mã SP gốc | nhập |  |  |
| O | Màu sản phẩm | nhập |  |  |
| P | Thành phẩm/ Cấu thành (Nội Bộ) | nhập |  |  |
| Q | CHI TIẾT ĐỊNH MỨC | nhập |  |  |
| R | Phân Loại | nhập |  |  |
| S | Mã vật tư | nhập |  |  |
| T | TÊN VẬT TƯ | nhập |  |  |
| U | ĐVT | nhập |  |  |
| V | Chi tiết sử dụng/ 1 TP (Chai/ gói/ xô/ can) | nhập |  |  |
| W | SL XK VTBB (Nội bộ) | nhập |  |  |
| X | SL XL BTPR (Nội bộ) | nhập |  |  |
| Y | Số hoá đơn | nhập |  |  |

<a id="f05-s6"></a>

## Phí đóng gói NCC GC

- **Mục đích (theo hướng dẫn):** Phí đóng gói / sang chai của NCC GC – áp vào giá TP (theo Mục lục)
- **Dòng đầu sheet:** *Liệt kê thêm*
- **Quy mô:** 39 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | NCC | nhập |  |  |
| C | Mã | nhập |  |  |
| D | Liệt kê thêm > Tên | nhập |  |  |
| E | Liệt kê thêm > Giá chưa VAT | nhập |  |  |
| F | Liệt kê thêm > VAT | nhập |  |  |
| G | Liệt kê thêm > Giá đã VAT | nhập |  |  |
| H | Liệt kê thêm > Ngày áp dụng | nhập |  |  |
| I | Liệt kê thêm > Ngày hết hạn | nhập |  |  |
| J | Liệt kê thêm > Trạng thái | nhập |  |  |
| K | Liệt kê thêm > Số ngày công nợ | nhập |  |  |

<a id="f05-s7"></a>

## Giá Nhập kho VTBB

- **Mục đích (theo hướng dẫn):** Giá nhập kho thực tế VTBB (chai, nắp, nhãn, thùng…) – áp vào giá TP (theo Mục lục)
- **Dòng đầu sheet:** *Công thức chỉ đang kéo từ dòng 6 đến dòng 12, nếu muốn giữ lại thông tin cũ thì copy dán công thức, kéo hàng loạt sẽ làm mất dữ liệu cũ · Phải có mã đơn Misa phải trích dữ liệu được, Nhập khi mua · Nhập khi chuyển kho*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho VTBB](02-1-dau-vao-gia-von.md#f02-s26) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
  - [2. Đầu vào nội bộ QLDL › NHẬP KHO VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
  - [4. XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s17) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > STT | nhập |  |  |
| B | Nhập > Ngày Nhập | nhập |  |  |
| C | Chọn > Phân loại | nhập |  |  |
| D | Chọn > Tên kho - Viết tắt | nhập |  |  |
| E | Chọn > Tên thương hiệu | nhập |  |  |
| F | Nhập > Mã VTBB Nội Bộ | nhập |  |  |
| G | Công thức > Tên VTBB | nhập |  |  |
| H | Công thức > ĐVT | nhập |  |  |
| I | Nhập > Lượng nhập | nhập |  |  |
| J | Nhập > Mã ĐMH misa | nhập |  |  |
| K | Công thức > Đơn vị nhận HĐ | nhập |  |  |
| L | Công thức > Số Hoá đơn | nhập |  |  |
| M | Công thức > Tên Hoá đơn | nhập |  |  |
| N | Nhập > Ghi chú | nhập |  |  |
| O | Link > HÌNH ẢNH PHIẾU NHẬP KHO của NCC GC | nhập |  |  |
| P | Nhập/Công thức > Mã đơn đặt hàng KD (nếu có) | nhập |  |  |
| Q | Nhập tay > Giá đã gồm VAT và vận chuyển | nhập |  |  |
| R | Nhập tay > Tên NCC | nhập |  |  |
| S | Nhập tay > Ngày thu mua | nhập |  |  |
| T | Nhập tay > Nhân sự VTBB yêu cầu mua | nhập |  |  |
| U | Nhập tay > Mã nối làm phiếu mua HHDV | nhập |  |  |
| V | Nhập tay > Tài xế | nhập |  |  |
| W | Nhập tay > Số xe | nhập |  |  |
| X | Nhập tay > Đơn vị làm việc với NCC | nhập |  |  |
| Y | Nhập tay > Ghi chú trên phiếu gửi NCC | nhập |  |  |
| Z | Nhập tay > Ghi chú khác | nhập |  |  |

<a id="f05-s8"></a>

## Giá Nhập kho NLBTP

- **Dòng đầu sheet:** *Mã lấy QLDL · Mới*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho NLBTP](02-1-dau-vao-gia-von.md#f02-s20) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
  - [2. Đầu vào nội bộ QLDL › Nhập kho NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s9) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s20) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập > STT | nhập |  |  |
| B | Nhập > Số phiếu yêu cầu | nhập |  |  |
| C | Nhập > Ngày Nhâp | nhập |  |  |
| D | Nhập > Phân loại | nhập |  |  |
| E | Click > Tên kho - Viết tắt | nhập |  |  |
| F | Công thức > Mã Kho nhập | nhập |  |  |
| G | Click > Tên thương hiệu | nhập |  |  |
| H | Nhập > Mã NL/BTP Nội Bộ | nhập |  |  |
| I | Công thức > Tên NL/BTP đã chuyển đổi Tên pháp lý | nhập |  |  |
| J | Công thức > Dòng V sản xuất | nhập |  |  |
| K | Công thức > Dòng V kinh doanh | nhập |  |  |
| L | Công thức > Màu | nhập |  |  |
| M | Click > LAB TEST | nhập |  |  |
| O | Click > Hàm lượng thực tế | nhập |  |  |
| P | Click > ĐVT | nhập |  |  |
| Q | Click > Lượng nhập | nhập |  |  |
| R | Giá vốn sản xuất > Giá NL/BTP | nhập |  |  |
| S | Giá vốn sản xuất > Thành tiền | nhập |  |  |
| T | Giá vốn sản xuất > Số lô NL/BTP | nhập |  |  |
| U | Giá vốn sản xuất > Ngày sản xuất | nhập |  |  |
| V | Giá vốn sản xuất > Hạn sử dụng | nhập |  |  |
| W | Giá vốn sản xuất > Số CAS NL/BTP | nhập |  |  |
| X | Giá vốn sản xuất > Đơn vị nhận HĐ | nhập |  |  |
| Y | Giá vốn sản xuất > Mã số yêu cầu | nhập |  |  |
| Z | Giá vốn sản xuất > Ghi chú | nhập |  |  |
| AA | Giá vốn sản xuất > Nhân sự Yêu cầu | nhập |  |  |
| AB | Giá vốn sản xuất > Nhân sự làm việc với NCC | nhập |  |  |
| AC | Giá vốn sản xuất > Lý do xuất/ nhập (Gửi NCC) | nhập |  |  |
| AD | Giá vốn sản xuất > Tài xế | nhập |  |  |
| AE | Giá vốn sản xuất > Số xe | nhập |  |  |
| AF | Giá vốn sản xuất > Đơn vị làm việc với NCC | nhập |  |  |
| AG | Giá vốn sản xuất > Ghi chú trên phiếu gửi NCC | nhập |  |  |

<a id="f05-s9"></a>

## Bảng giá NCC GC

- **Mục đích (theo hướng dẫn):** Bảng giá theo HĐ / báo giá NCC GC (phí gia công, MOQ, công nợ) – áp vào giá TP tính giá vốn sản xuất (theo Mục lục)
- **Dòng đầu sheet:** *1. GC: phí phối trộn, SCGC 2. Ruột = BTP 3. BTPCT, TP · 1. Phí phạt 2. CK cho NCC 3. NCC CK cho mình · 4. Ngày công nợ*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Cập nhật bảng giá KD](#f05-s10) *(theo chữ chú trong sheet)* — Đơn giá báo: 85.176 · Nguồn: Bảng giá NCC GC
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Bảng giá NCC GC](02-1-dau-vao-gia-von.md#f02-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hang, ma ruot, so hop dong van ban
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Bảng giá NCC GC](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s14) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hang, ma ruot, so hop dong van ban
  - [1. ĐẦU VÀO NCC GC › Bảng giá NCC GC](08-1-dau-vao-ncc-gc.md#f08-s2) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hang, ma ruot, so hop dong van ban
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Thời gian HĐ | nhập |  |  |
| B | Data NCC > NCC | nhập |  |  |
| C | Data NCC > CTy ký hợp đồng | nhập |  |  |
| D | Data NCC > Ngày bắt đầu | nhập |  |  |
| E | Data NCC > Ngày kết thúc | tính | `=TODAY()` |  |
| F | Data NCC > Số lần thay đổi giá | nhập |  |  |
| G | Data NCC > Số hợp đồng/ văn bản | nhập |  |  |
| H | Click chọn > Tình trạng | nhập |  |  |
| I | Click chọn > Dạng báo giá NCC | nhập |  |  |
| J | Data pháp lý > Tên pháp lý | nhập |  |  |
| K | Data > Mã hàng | nhập |  |  |
| L | Data > Mã ruột | nhập |  |  |
| M | Data > PHÂN LOẠI VTBB | nhập |  |  |
| N | Data DVT > ĐVT/ loại bao bì | nhập |  |  |
| O | Data DVT > Quy cách TP/ thùng | nhập |  |  |
| P | Data DVT > Thể tích | nhập |  |  |
| Q | Data DVT > ĐVT BTP | nhập |  |  |
| R | Data DVT > Đơn giá (Hợp đồng) | nhập |  |  |
| S | Lượng tối thiểu/ năm > SL thùng | nhập |  |  |
| T | Lượng tối thiểu/ năm > SL thành phẩm | nhập |  |  |
| U | Lượng tối thiểu/ năm > MOQ (Số lượng tối thiểu/ đơn hàng) | nhập |  |  |
| V | Lượng tối thiểu/ năm > Đơn giá | tính | `=R6*1.05` | 1.05 |
| W | Lượng tối thiểu/ năm > Phí phạt(%) | nhập |  |  |
| X | Lượng tối thiểu/ năm > Điều kiện phạt | nhập |  |  |
| Y | Lượng tối thiểu/ năm > NCC chiết khấu (%) | nhập |  |  |
| Z | Nhập tay > Hình thức NCC chiết khấu | nhập |  |  |
| AA | Nhập tay > Chiết khấu cho NCC | nhập |  |  |
| AB | Nhập tay > Hình thức CK cho NCC | nhập |  |  |
| AC | Nhập tay > Số ngày công nợ | nhập |  |  |
| AD | Nhập tay > Năm | tính | `=YEAR(A6)` |  |
| AE | Nhập tay > Nguyên tắc, thoả thuận khác về giá | nhập |  |  |
| AF | Nhập tay > Chi tiết cấu thành giá | nhập |  |  |
| AG | Nhập tay > Thùng / Có/ không | nhập |  |  |
| AH | Nhập tay > Giá | nhập |  |  |
| AI | Nhập tay > Chai/ túi / Có/ không | nhập |  |  |
| AJ | Nhập tay > Giá | nhập |  |  |
| AK | Nhập tay > Nhãn / Có/ không | nhập |  |  |
| AL | Nhập tay > Giá | nhập |  |  |
| AM | Nhập tay > NDT / Có/ không | nhập |  |  |
| AN | Nhập tay > Giá | nhập |  |  |
| AO | Nhập tay > NL / Có/ không | nhập |  |  |
| AP | Nhập tay > Giá | nhập |  |  |
| AQ | Nhập tay > Phí phối / Có/ không | nhập |  |  |
| AR | Nhập tay > Giá | nhập |  |  |
| AS | Nhập tay > BTP / Có/ không | nhập |  |  |
| AT | Nhập tay > Giá | nhập |  |  |
| AU | Nhập tay > Phí sang chai đóng gói / Có/ không | nhập |  |  |
| AV | Nhập tay > Giá | nhập |  |  |
| AW | Nhập tay > Thành phẩm không xác định / Có/ không | nhập |  |  |
| AX | Nhập tay > Giá | nhập |  |  |
| AY | Nhập tay > Thành phẩm / Có/ không | nhập |  |  |
| AZ | Nhập tay > Giá | nhập |  |  |

<a id="f05-s10"></a>

## Cập nhật bảng giá KD

- **Mục đích (theo hướng dẫn):** Bảng giá NCC đã duyệt đang áp dụng (từ Drive 3) – lấy giá hiện hành để tính giá TP tính giá vốn kinh doanh (theo Mục lục)
- **Dòng đầu sheet:** *SẢN PHẨM · NCC & HIỆU LỰC GIÁ · GIÁ (VNĐ) · ĐIỀU KIỆN THƯƠNG MẠI · THEO DÕI*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Bảng giá NCC GC](#f05-s9) *(theo chữ chú trong sheet)* — Đơn giá báo: 85.176 · Nguồn: Bảng giá NCC GC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên pháp lý | nhập |  |  |
| C | Thành phần | nhập |  |  |
| D | SẢN PHẨM > Dòng | nhập |  |  |
| E | SẢN PHẨM > Dạng | nhập |  |  |
| F | SẢN PHẨM > Mã hàng / Mã BTP | nhập |  |  |
| G | SẢN PHẨM > Phân loại | nhập |  |  |
| H | SẢN PHẨM > Quy cách · ĐVT | nhập |  |  |
| I | NCC & HIỆU LỰC GIÁ > NCC GC (đóng gói) | nhập |  |  |
| J | NCC & HIỆU LỰC GIÁ > NCC BTP | nhập |  |  |
| K | NCC & HIỆU LỰC GIÁ > Trạng thái giá | nhập |  |  |
| L | NCC & HIỆU LỰC GIÁ > Ngày áp dụng | nhập |  |  |
| M | NCC & HIỆU LỰC GIÁ > Ngày hết hạn | nhập |  |  |
| N | GIÁ (VNĐ) > Đơn giá HĐ | nhập |  |  |
| O | GIÁ (VNĐ) > Giá tiền mặt | nhập |  |  |
| P | GIÁ (VNĐ) > Giá công nợ | nhập |  |  |
| Q | GIÁ (VNĐ) > VAT | nhập |  |  |
| R | GIÁ (VNĐ) > Giá cũ | nhập |  |  |
| S | GIÁ (VNĐ) > Cấu thành giá | nhập |  |  |
| T | ĐIỀU KIỆN THƯƠNG MẠI > MOQ | nhập |  |  |
| U | ĐIỀU KIỆN THƯƠNG MẠI > Công nợ (ngày) | nhập |  |  |
| V | ĐIỀU KIỆN THƯƠNG MẠI > Chiết khấu / phạt | nhập |  |  |
| W | THEO DÕI > Người cập nhật | nhập |  |  |
| X | THEO DÕI > Người duyệt | nhập |  |  |
| Y | THEO DÕI > Ghi chú | nhập |  |  |

<a id="f05-s11"></a>

## Chi tiết giá TP SX-KD (dự kiến 

- **Mục đích (theo hướng dẫn):** Tính giá TP từng đơn: NL/BTP + VTBB + phí phối, đóng gói, gia công → giá dự kiến; cập nhật giá thực tế theo nhập kho / LSX (theo Mục lục)
- **Bước làm việc:** B13 Duyệt đơn hàng & giá TP
- **Dòng đầu sheet:** *Giá duyệt gửi đơn theo đơn hàng*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | NCC | nhập |  |  |
| C | Kho nhập | nhập |  |  |
| D | Loại Hàng Hoá (Hàng mới sản xuất/ xử lý lại) | nhập |  |  |
| E | Ngày KD lên đơn hàng | nhập |  |  |
| F | Ngày hạch toán | nhập |  |  |
| G | Mã hàng | nhập |  |  |
| H | Tên hàng | nhập |  |  |
| I | P/T | nhập |  |  |
| J | Tên Pháp Lý | nhập |  |  |
| K | Thương hiệu | nhập |  |  |
| L | ĐVT | nhập |  |  |
| M | Thể tích quy đổi (g/ml) | nhập |  |  |
| N | Thể tích trên nhãn | nhập |  |  |
| O | Thể tích thực đóng | nhập |  |  |
| P | Số Lượng Nhập theo ĐVT | nhập |  |  |
| Q | Quy cách thùng | nhập |  |  |
| R | Số Lượng Thùng | tính | `=P5/Q5` |  |
| S | Quy cách hộp | nhập |  |  |
| T | Số lượng hộp | nhập |  |  |
| U | Mã đơn đặt hàng | nhập |  |  |
| V | Mã SP gốc | nhập |  |  |
| W | Màu sản phẩm | nhập |  |  |
| X | Ghi chú | nhập |  |  |
| Y | Thành phẩm/ Cấu thành (Nội Bộ) | nhập |  |  |
| AA | Giá duyệt gửi đơn theo đơn hàng > Thông tin chung / Mã BĐM QLDL | nhập |  |  |
| AB | Giá duyệt gửi đơn theo đơn hàng > CHI TIẾT ĐỊNH MỨC | tính | `=IF(D7="ĐỔI TRẢ","BTPCT",
IF(AND(ISNUMBER(SEARCH("THÀNH PHẨM",UPPER(Y6))),AB5="NDT"),"THÀNH PHẨM",
IF(AB6="Chai/ Xô/ Can/ Bao","Nắp",
IF(AB6="Nắp","Nhãn/Túi",
IF(AB6="Nhãn/Túi","Hộp",
IF(AB6="Hộp","Thùng",
IF(AB6="Thùng","NDT",
IF(AB6="NDT","BTPCT",
IF(AB6="BTPCT","Chai/ Xô/ Can/ Bao","")))))))))` (+1 mẫu khác) |  |
| AC | Giá duyệt gửi đơn theo đơn hàng > Phân loại (NCC/Cty) | nhập |  |  |
| AD | Giá duyệt gửi đơn theo đơn hàng > Mã vật tư | nhập |  |  |
| AE | Giá duyệt gửi đơn theo đơn hàng > Định mức/ thành phẩm | nhập |  |  |
| AF | Giá duyệt gửi đơn theo đơn hàng > DÒNG V áp dụng cho KD | nhập |  |  |
| AG | Giá duyệt gửi đơn theo đơn hàng > LẦN CẬP NHẬT GIÁ | nhập |  |  |
| AH | Giá duyệt gửi đơn theo đơn hàng > GVSX / Đơn giá SX | nhập |  |  |
| AI | Giá duyệt gửi đơn theo đơn hàng > Giá SX theo 1 TP | nhập |  |  |
| AJ | Giá duyệt gửi đơn theo đơn hàng > Thành tiền GVSX | nhập |  |  |
| AK | Giá duyệt gửi đơn theo đơn hàng > GVKD / Đơn giá KD | tính | `=IF(A5<>A6,F5+15,"")` | 15 |
| AL | Giá duyệt gửi đơn theo đơn hàng > Giá KD theo 1 TP | nhập |  |  |
| AM | Giá duyệt gửi đơn theo đơn hàng > Thành tiền GVKD | nhập |  |  |
| AO | Giá duyệt theo đơn hàng > Thông tin chung / Mã BĐM QLDL | nhập |  |  |
| AP | Giá duyệt theo đơn hàng > CHI TIẾT ĐỊNH MỨC | tính | `=IF(R7="ĐỔI TRẢ","BTPCT",
IF(AND(ISNUMBER(SEARCH("THÀNH PHẨM",UPPER(AM6))),AP5="NDT"),"THÀNH PHẨM",
IF(AP6="Chai/ Xô/ Can/ Bao","Nắp",
IF(AP6="Nắp","Nhãn/Túi",
IF(AP6="Nhãn/Túi","Hộp",
IF(AP6="Hộp","Thùng",
IF(AP6="Thùng","NDT",
IF(AP6="NDT","BTPCT",
IF(AP6="BTPCT","Chai/ Xô/ Can/ Bao","")))))))))` (+1 mẫu khác) |  |
| AQ | Giá duyệt theo đơn hàng > Phân loại (NCC/Cty) | nhập |  |  |
| AR | Giá duyệt theo đơn hàng > Mã vật tư | nhập |  |  |
| AS | Giá duyệt theo đơn hàng > Định mức/ thành phẩm | nhập |  |  |
| AT | Giá duyệt theo đơn hàng > DÒNG V áp dụng cho KD | nhập |  |  |
| AU | Giá duyệt theo đơn hàng > LẦN CẬP NHẬT GIÁ | nhập |  |  |
| AV | Giá duyệt theo đơn hàng > GVSX / Đơn giá SX | nhập |  |  |
| AW | Giá duyệt theo đơn hàng > Giá SX theo 1 TP | nhập |  |  |
| AX | Giá duyệt theo đơn hàng > Thành tiền GVSX | nhập |  |  |
| AY | Giá duyệt theo đơn hàng > GVKD / Đơn giá KD | tính | `=IF(M5<>M6,Q5+15,"")` | 15 |
| AZ | Giá duyệt theo đơn hàng > Giá KD theo 1 TP | nhập |  |  |
| BA | Giá duyệt theo đơn hàng > Thành tiền GVKD | nhập |  |  |
| BC | Giá duyệt theo đơn hàng > Chênh lệch giá tạm và giá duyệt / Chênh lệch giá SX | nhập |  |  |
| BD | Giá duyệt theo đơn hàng > Chênh lệch giá KD | nhập |  |  |
| BE | Giá duyệt theo đơn hàng > Thông tin duyệt giá | nhập |  |  |
| BF | Giá duyệt theo đơn hàng > Ngày duyệt | nhập |  |  |
| BG | Giá duyệt theo đơn hàng > Người duyệt | nhập |  |  |
| BH | Giá duyệt theo đơn hàng > Ghi chú | nhập |  |  |
| BI | Giá duyệt theo đơn hàng > Ngày công nợ/Chính sách công nợ | nhập |  |  |
| BJ | Giá duyệt theo đơn hàng > Chính sách khuyến mãi | nhập |  |  |

<a id="f05-s12"></a>

## Tổng hợp giá TP SX-KD (dự kiến 

- **Mục đích (theo hướng dẫn):** Tổng hợp giá TP theo đơn / mã: dự kiến – thực tế – chênh lệch, giá KD bán, biên lợi nhuận (theo Mục lục)
- **Bước làm việc:** B13 Duyệt đơn hàng & giá TP
- **Dòng đầu sheet:** *CT · CT · CT · CT · CT · CT · CT · CT · CT · CT · CT · CT · Nhập tay · CT · CT · CT · CT · CT · CT · CT · CT · CT · CT · CT · Nhập tay chạy qua Duyệt đơn hàng điều phối từ cột CB - CD*
- **Quy mô:** 23 dòng có chữ; dòng tiêu đề cột: 1.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | CT | ghi là tính, chưa có công thức |  |  |
| C | CT | ghi là tính, chưa có công thức |  |  |
| D | CT | ghi là tính, chưa có công thức |  |  |
| E | CT | ghi là tính, chưa có công thức |  |  |
| F | CT | ghi là tính, chưa có công thức |  |  |
| G | CT | ghi là tính, chưa có công thức |  |  |
| H | CT | ghi là tính, chưa có công thức |  |  |
| I | CT | ghi là tính, chưa có công thức |  |  |
| J | CT | ghi là tính, chưa có công thức |  |  |
| K | CT | ghi là tính, chưa có công thức |  |  |
| L | CT | ghi là tính, chưa có công thức |  |  |
| M | CT | ghi là tính, chưa có công thức |  |  |
| N | Nhập tay | nhập |  |  |
| O | CT | ghi là tính, chưa có công thức |  |  |
| P | CT | ghi là tính, chưa có công thức |  |  |
| Q | CT | ghi là tính, chưa có công thức |  |  |
| R | CT | ghi là tính, chưa có công thức |  |  |
| S | CT | ghi là tính, chưa có công thức |  |  |
| T | CT | ghi là tính, chưa có công thức |  |  |
| U | CT | ghi là tính, chưa có công thức |  |  |
| V | CT | ghi là tính, chưa có công thức |  |  |
| W | CT | ghi là tính, chưa có công thức |  |  |
| X | CT | ghi là tính, chưa có công thức |  |  |
| Y | CT | ghi là tính, chưa có công thức |  |  |
| Z | Nhập tay chạy qua Duyệt đơn hàng điều phối từ cột CB - CD | nhập |  |  |
| AD | CT | ghi là tính, chưa có công thức |  |  |
| AE | CT | ghi là tính, chưa có công thức |  |  |
| AF | CT | ghi là tính, chưa có công thức |  |  |
| AG | CT | ghi là tính, chưa có công thức |  |  |
| AH | CT | ghi là tính, chưa có công thức |  |  |
| AI | CT | ghi là tính, chưa có công thức |  |  |
| AJ | CT | ghi là tính, chưa có công thức |  |  |
| AK | Nhập tay | nhập |  |  |
| AL | Nhập tay | nhập |  |  |
| AM | CT | ghi là tính, chưa có công thức |  |  |
| AN | CT | ghi là tính, chưa có công thức |  |  |

<a id="f05-s13"></a>

## Mẫu duyệt giá TP

- **Mục đích (theo hướng dẫn):** Lập mẫu trình sếp duyệt giá TP theo đơn (giá dự kiến, giá KD, biên); ghi kết quả duyệt (theo Mục lục)
- **Bước làm việc:** B13 Duyệt đơn hàng & giá TP
- **Dòng đầu sheet:** *PHIẾU DUYỆT ĐƠN HÀNG & GIÁ THÀNH PHẨM*
- **Quy mô:** 38 dòng có chữ; dòng tiêu đề cột: 24.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > STT | nhập |  |  |
| B | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > Nội dung | nhập |  |  |
| C | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > ĐVT | nhập |  |  |
| D | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > Giá vốn sản xuất | nhập |  |  |
| E | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > Giá vốn kinh doanh | nhập |  |  |
| F | 3. BẢNG TỔNG HỢP & DUYỆT GIÁ THÀNH PHẨM > Ghi chú | nhập |  |  |

<a id="f05-s14"></a>

## Điều phối ĐH NLBTP

- **Dòng đầu sheet:** *1. YÊU CẦU MUA NL, BTP · Thời gian: - cung cấp cho KD thời gian quy định có hàng. + Phối BTP + Mua NL/BTP · Mua NL Mua BTP Phối BTP · 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD*
- **Quy mô:** 13 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Điều phối ĐH NLBTP](02-1-dau-vao-gia-von.md#f02-s18) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat
  - [2. Đầu vào nội bộ QLDL › Đơn hàng ĐP NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat
  - [3. Duyệt đơn hàng QLDL › Đơn hàng ĐP NLBTP](10-3-duyet-don-hang-qldl.md#f10-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | YC KD > Mã đơn đặt hàng (po) | nhập |  |  |
| C | YC KD > Trạng thái | nhập |  |  |
| D | YC KD > Phân loại | nhập |  |  |
| E | YC KD > NCC NL/BTP | nhập |  |  |
| F | YC KD > Kho nhập | nhập |  |  |
| G | YC KD > Ngày đặt hàng | nhập |  |  |
| H | YC KD > Thương hiệu | nhập |  |  |
| I | YC KD > Mã NL/BTP | nhập |  |  |
| J | YC KD > Tên NL/BTP | nhập |  |  |
| K | YC KD > Tên pháp Lý | nhập |  |  |
| L | YC KD > Dòng V | nhập |  |  |
| M | YC KD > Màu | nhập |  |  |
| N | YC KD > ĐVT | nhập |  |  |
| O | YC KD > Số lượng cần mua | tính | `=1000*1000` | 1000 |
| P | YC KD > Ngày yêu cầu sẵn kho | nhập |  |  |
| Q | YC KD > Yêu cầu khác | nhập |  |  |
| R | YC KD > Mã yêu cầu khảo sát | nhập |  |  |
| S | YC KD > Giá yêu cầu (theo ĐVT) | tính | `= 110000/1000` | 1000, 110000 |
| T | YC KD > Ngày dự kiến bán hết NL/BTP | nhập |  |  |
| Y | (không tên) | tính | `=20*1*50` | 20, 50 |
| AA | ĐP NL/BTP > NCC NL/BTP | nhập |  |  |
| AB | ĐP NL/BTP > Số lượng đã gửi mua NCC | nhập |  |  |
| AC | ĐP NL/BTP > Ngày dự kiến NCC có hàng | nhập |  |  |
| AD | ĐP NL/BTP > Kho nhập | nhập |  |  |
| AE | ĐP NL/BTP > Số lần nhập kho tại NCC GC | nhập |  |  |
| AK | ĐP NL/BTP > Tổng số lượng nhập kho | tính | `=sum(AF6+AH6)` |  |
| AL | ĐP NL/BTP > Trạng thái đơn | nhập |  |  |
| AM | ĐP NL/BTP > Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AN | ĐP NL/BTP > Ghi chú NCC | nhập |  |  |
| AO | ĐP NL/BTP > Thông tin và kết quả từ Lab | nhập |  |  |
| AS | ĐP NL/BTP > Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AT | ĐP NL/BTP > Mã BDM NL/BTP THUẾ | nhập |  |  |
| AU | ĐP NL/BTP > Tên NL/BTP xuất hoá đơn | nhập |  |  |
| AV | ĐP NL/BTP > Số hoá đơn | nhập |  |  |
| AW | ĐP NL/BTP > Số lô NL/BTP | nhập |  |  |
| AX | ĐP NL/BTP > Ngày sản xuất | nhập |  |  |
| AY | ĐP NL/BTP > Hạn sử dụng | nhập |  |  |
| AZ | ĐP NL/BTP > HSD còn lại (ngày) | tính | `=IFERROR(DATEDIF(AX6,AY6,"D"),0)` |  |
| BA | ĐP NL/BTP > Công thức | nhập |  |  |
| BB | ĐP NL/BTP > Màu NL/BTP | nhập |  |  |
| BC | ĐP NL/BTP > CẤU THÀNH NỘI BỘ | nhập |  |  |
| BE | ĐP NL/BTP > CẤU THÀNH THUẾ | nhập |  |  |
| BG | ĐP NL/BTP > Ghi chú | nhập |  |  |
| BI | 1.PHÁP LÝ > link drive pháp lý sx | nhập |  |  |
| BJ | 1.PHÁP LÝ > link drive pháp lý sx | nhập |  |  |
| BK | 1.PHÁP LÝ > link drive pháp lý sx | nhập |  |  |
| BL | ĐKSX, ĐKKD, Hợp đồng, pháp lý SP > link drive pháp lý sx | nhập |  |  |
| BM | ĐKSX, ĐKKD, Hợp đồng, pháp lý SP > link drive pháp lý sx | nhập |  |  |
| BN | ĐKSX, ĐKKD, Hợp đồng, pháp lý SP > link drive pháp lý sx | nhập |  |  |
| BP | 2.Sự cố > link drvie sự cố | nhập |  |  |
| BQ | 2.Sự cố > link drvie sự cố | nhập |  |  |
| BR | 2.Sự cố > link drvie sự cố | nhập |  |  |
| BS | 2.Sự cố > link drvie sự cố | nhập |  |  |
| BU | 3.QLDL > link drvie QLDL | nhập |  |  |
| BV | 3.QLDL > link drvie QLDL | nhập |  |  |
| BW | 3.QLDL > link drvie QLDL | nhập |  |  |
| BX | 3.QLDL > link drvie QLDL | nhập |  |  |
| BY | 3.QLDL > link drvie QLDL | nhập |  |  |
| CA | 4.GIÁ VỐN > link drvie giá vốn | nhập |  |  |
| CB | 4.GIÁ VỐN > link drvie giá vốn | nhập |  |  |
| CC | 4.GIÁ VỐN > link drvie giá vốn | tính | `= 110000/1000` | 1000, 110000 |
| CD | 4.GIÁ VỐN > link drvie giá vốn | nhập |  |  |
| CF | 5.QUẢN LÝ SẢN XUẤT > Nhập | nhập |  |  |
| CG | 5.QUẢN LÝ SẢN XUẤT > Nhập | nhập |  |  |
| CH | 5.QUẢN LÝ SẢN XUẤT > Nhập | nhập |  |  |

<a id="f05-s15"></a>

## Mẫu duyệt giá NLBTP

- **Dòng đầu sheet:** *PHIẾU ĐỀ XUẤT VÀ DUYỆT GIÁ BTP*
- **Quy mô:** 53 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. THÔNG TIN CHUNG > Đầu mục | nhập |  |  |
| C | 1. THÔNG TIN CHUNG > Thông tin | nhập |  |  |
| D | 1. THÔNG TIN CHUNG > Đầu mục | nhập |  |  |
| F | 1. THÔNG TIN CHUNG > Thông tin | nhập |  |  |

<a id="f05-s16"></a>

## Thông tin trả kết quả NLBTP KD

- **Dòng đầu sheet:** *Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP*
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | PHẦN TRẢ KQ CỦA GV CHO KD > Mã | nhập |  |  |
| D | PHẦN TRẢ KQ CỦA GV CHO KD > Tên | nhập |  |  |
| E | PHẦN TRẢ KQ CỦA GV CHO KD > SL mua | nhập |  |  |
| F | PHẦN TRẢ KQ CỦA GV CHO KD > Giá | nhập |  |  |
| G | PHẦN TRẢ KQ CỦA GV CHO KD > Ngày công nợ | nhập |  |  |
| H | PHẦN TRẢ KQ CỦA GV CHO KD > Ghi chú | nhập |  |  |
| I | PHẦN TRẢ KQ CỦA GV CHO KD > Tên NCC | nhập |  |  |
| J | PHẦN TRẢ KQ CỦA GV CHO KD > MOQ | nhập |  |  |
| K | PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian có hàng | nhập |  |  |
| L | PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian giữ giá | nhập |  |  |
| M | PHẦN TRẢ KQ CỦA GV CHO KD > VAT | nhập |  |  |
| N | PHẦN TRẢ KQ CỦA GV CHO KD > Phí vận chuyển | nhập |  |  |
| O | PHẦN TRẢ KQ CỦA GV CHO KD > xuất xứ | nhập |  |  |
| P | PHẦN TRẢ KQ CỦA GV CHO KD > địa điểm giao | nhập |  |  |
| Q | PHẦN TRẢ KQ CỦA GV CHO KD > kết quả lab | nhập |  |  |
| R | PHẦN TRẢ KQ CỦA GV CHO KD > thông số | nhập |  |  |
| S | PHẦN TRẢ KQ CỦA GV CHO KD > ghi chú | nhập |  |  |
| T | PHẦN TRẢ KQ CỦA GV CHO KD > Hình ảnh đính kèm | nhập |  |  |
| U | PHẦN TRẢ KQ CỦA GV CHO KD > Đánh giá | nhập |  |  |
| V | PHẦN TRẢ KQ CỦA GV CHO KD > Nhân sự phụ trách | nhập |  |  |
| W | PHẦN TRẢ KQ CỦA GV CHO KD > Duyệt của BP Yêu cầu | nhập |  |  |
| X | PHẦN TRẢ KQ CỦA GV CHO KD > Ghi rõ yêu cầu | nhập |  |  |

<a id="f05-s17"></a>

## YÊU CẦU XỬ LÝ LẠI 

- **Mục đích (theo hướng dẫn):** Nhận thông tin từ cột A -> BW Thực hiện từ cột BX -> BZ (theo Mục lục)
- **Dòng đầu sheet:** *Nhà cung cấp chỉ định xử lý lại sự cố · Mã được lấy từ cột AO - sheet tổng hợp sự cố · Nhận sự điều phối thành phẩm phụ trách · Ngày yêu cầu xử lý lại · Dựa vào các thông tin sự số tra cưu và truy vấn đến mã đơn đặt hàng · Thương hiệu công *
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL › Tổng hợp sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s12) *(theo chữ chú trong sheet)* — Mã được lấy từ cột AO - sheet tổng hợp sự cố
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › YÊU CẦU XỬ LÝ LẠI ](02-1-dau-vao-gia-von.md#f02-s8) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [3. Duyệt đơn hàng QLDL › XỬ LÝ LẠI ](10-3-duyet-don-hang-qldl.md#f10-s6) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [Sự cố sản xuất › YÊU CẦU ĐP XLY LẠI](22-su-co-san-xuat.md#f22-s5) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Nhà cung cấp chỉ định xử lý lại sự cố > NCC chỉ định | nhập |  |  |
| C | Mã được lấy từ cột AO - sheet tổng hợp sự cố > Mã yêu cầu xử lý | lấy từ nơi khác |  |  |
| D | Nhận sự điều phối thành phẩm phụ trách > Nhân sự yêu cầu | nhập |  |  |
| E | Ngày yêu cầu xử lý lại > Ngày yêu cầu | nhập |  |  |
| F | Dựa vào các thông tin sự số tra cưu và truy vấn đế > Mã đơn đặt hàng truy vấn được | nhập |  |  |
| G | Thương hiệu công ty nội bộ > Thương hiệu | nhập |  |  |
| H | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Mã hàng | lấy từ nơi khác |  |  |
| I | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Tên hàng | lấy từ nơi khác |  |  |
| J | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Tên pháp lý | lấy từ nơi khác |  |  |
| K | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Mã BDM BTP KD | lấy từ nơi khác |  |  |
| L | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Ngày đặt hàng | lấy từ nơi khác |  |  |
| M | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Ngày sản xuất trên nhãn | lấy từ nơi khác |  |  |
| N | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Quy cách thùng | lấy từ nơi khác |  |  |
| O | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > SL Thùng | lấy từ nơi khác |  |  |
| P | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Sl thành phẩm | tính | `=O4*N4+2` |  |
| Q | SẢN PHẨM SAU XỬ LÝ > Thương hiệu | ghi là tính, chưa có công thức |  |  |
| R | SẢN PHẨM SAU XỬ LÝ > Mã hàng | nhập |  |  |
| S | SẢN PHẨM SAU XỬ LÝ > Tên hàng | ghi là tính, chưa có công thức |  |  |
| T | SẢN PHẨM SAU XỬ LÝ > Tên pháp lý | ghi là tính, chưa có công thức |  |  |
| U | SẢN PHẨM SAU XỬ LÝ > ĐVT | ghi là tính, chưa có công thức |  |  |
| V | SẢN PHẨM SAU XỬ LÝ > Mã BDM BTP KD | nhập |  |  |
| W | SẢN PHẨM SAU XỬ LÝ > Quy cách thùng | nhập |  |  |
| X | SẢN PHẨM SAU XỬ LÝ > SL thùng yêu cầu xử lý | nhập |  |  |
| Y | SẢN PHẨM SAU XỬ LÝ > Số lượng thành phẩm sau xử ly (dự kiến) | nhập |  |  |
| Z | SẢN PHẨM SAU XỬ LÝ > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| AA | SẢN PHẨM SAU XỬ LÝ > Ghi chú (Ngày SX (yêu cầu trên nhãn)) | nhập |  |  |
| AC | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AD | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AE | SẢN PHẨM SAU XỬ LÝ > NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AF | SẢN PHẨM SAU XỬ LÝ > Đơn vị sản xuất trên nhãn | nhập |  |  |
| AG | SẢN PHẨM SAU XỬ LÝ > Công ty cấu thành | nhập |  |  |
| AH | SẢN PHẨM SAU XỬ LÝ > Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AI | SẢN PHẨM SAU XỬ LÝ > Ghi chú | nhập |  |  |
| AK | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AL | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AM | SẢN PHẨM SAU XỬ LÝ > Sự cố có liên quan | nhập |  |  |
| AN | SẢN PHẨM SAU XỬ LÝ > Số lượng mẫu (chai/gói) | nhập |  |  |
| AP | SẢN PHẨM SAU XỬ LÝ > Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AQ | SẢN PHẨM SAU XỬ LÝ > Ngày đủ NL/BTP Thuế | nhập |  |  |
| AR | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AS | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AT | SẢN PHẨM SAU XỬ LÝ > Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AU | SẢN PHẨM SAU XỬ LÝ > Mã BDM NL/BTP THUẾ | nhập |  |  |
| AV | SẢN PHẨM SAU XỬ LÝ > Ngày sản xuất BTP | nhập |  |  |
| AW | SẢN PHẨM SAU XỬ LÝ > CÔNG THỨC | nhập |  |  |
| AX | SẢN PHẨM SAU XỬ LÝ > MÀU BTP | nhập |  |  |
| AY | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| AZ | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BA | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BB | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BC | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BD | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BF | CẤU THÀNH THUẾ > Ngày đủ VTBB Nội bộ | nhập |  |  |
| BG | CẤU THÀNH THUẾ > Ngày đủ VTBB Thuế | nhập |  |  |
| BH | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BI | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BJ | CẤU THÀNH THUẾ > Mã BDM VTBB Nội bộ | nhập |  |  |
| BK | CẤU THÀNH THUẾ > Mã BDM VTBB Thuế | nhập |  |  |
| BL | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BM | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BN | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BO | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BP | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BQ | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BS | QLDL > Ngày duyệt | nhập |  |  |
| BT | QLDL > Trạng thái duyệt | nhập |  |  |
| BU | QLDL > Hóa đơn lấy từ NCC | lấy từ nơi khác |  |  |
| BV | QLDL > Ghi chú | nhập |  |  |
| BX | Giá vốn > Ngày duyệt | nhập |  |  |
| BY | Giá vốn > Trạng thái duyệt | nhập |  |  |
| BZ | Giá vốn > Ghi chú | nhập |  |  |
