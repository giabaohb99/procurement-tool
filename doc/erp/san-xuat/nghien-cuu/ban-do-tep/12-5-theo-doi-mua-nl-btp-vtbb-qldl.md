# 5. Theo dõi mua NL_BTP_VTBB (QLDL)

Nhóm: Drive QLDL (mới). Nguồn: `moi2/Drive QLDL (mới)/5. Theo dõi mua NL_BTP_VTBB (QLDL).xlsx`. [Về cây danh mục](README.md)

Cả tệp: chuyển cho [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md) *(theo tệp hướng dẫn)*; chuyển cho [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › CN VTBB, NL, BTP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s13) *(theo tệp hướng dẫn)*

## Mục lục

- [Mục lục](#f12-s0)
- [Tiến độ mua, trả hàng](#f12-s1)
- [Phiếu chuyển kho](#f12-s2)
- [PO ](#f12-s3)

<a id="f12-s0"></a>

## Mục lục

- **Mục đích (theo hướng dẫn):** Danh sách sheet, bấm để mở
- **Bước · loại nghiệp vụ:** Tra cứu
- **Dòng đầu sheet:** *STT · Tên sheet · Link sheet · Loại nghiệp vụ · Nội dung · Ghi chú*
- **Quy mô:** 4 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sheet | nhập |  |  |
| C | Link sheet | nhập |  |  |
| D | Loại nghiệp vụ | nhập |  |  |
| E | Nội dung | nhập |  |  |
| F | Ghi chú | nhập |  |  |

<a id="f12-s1"></a>

## Tiến độ mua, trả hàng

- **Mục đích (theo hướng dẫn):** Theo dõi mua hàng + test lab +kq test lab + vận chuyển
- **Bước · loại nghiệp vụ:** B5 · Thực hiện
- **Bước làm việc:** B5 Theo dõi mua NL / BTP / VTBB
- **Dòng đầu sheet:** *STT · Ngày tiếp nhận · Ngày yêu cầu có hàng · Ngày dự kiến nhận tại kho · Ngày nhận thực tế · Bộ phận/Cá nhân đặt hàng · Pháp lý lấy hóa đơn · NSPT · NCC VTBB/NL · Mã đơn Misa · Phân loại VTBB/NL · Mã VTBB/NL · Tên · Xuất xứ/ Thông số kỹ th*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.
- **Liên quan (đoán):**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › CN VTBB, NL, BTP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s13) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma hh, ma vtbb nl, so hoa don
  - [4. XUẤT NHẬP TỒN - VTBB › DATA THU MUA TRẢ KQ](23-4-xuat-nhap-ton-vtbb.md#f23-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma vtbb nl, so hoa don
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 1. DATA CHUNG, 2. DATA NL, VTBB, REF

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Ngày tiếp nhận | nhập |  |  |
| C | Ngày yêu cầu có hàng | tính | `=B4+18` (+1 mẫu khác) | 15, 18 |
| D | Ngày dự kiến nhận tại kho | tính | `=B4+20` | 20 |
| E | Ngày nhận thực tế | nhập |  |  |
| F | Bộ phận/Cá nhân đặt hàng | nhập |  |  |
| G | Pháp lý lấy hóa đơn | nhập |  |  |
| H | NSPT | nhập |  |  |
| I | NCC VTBB/NL | nhập |  |  |
| J | Mã đơn Misa | nhập |  |  |
| K | Phân loại VTBB/NL | nhập |  |  |
| L | Mã VTBB/NL | nhập |  |  |
| M | Tên | tính | `=IFERROR(_xlfn.XLOOKUP(L4,'2. DATA NL, VTBB'!C:C,'2. DATA NL, VTBB'!D:D),"")` |  |
| N | Xuất xứ/ Thông số kỹ thuật/ chất liệu | nhập |  |  |
| O | Tên trên hóa đơn VTBB/NL | tính | `=IFERROR( _xlfn.XLOOKUP(L4,'2. DATA NL, VTBB'!C:C,'2. DATA NL, VTBB'!E:E),"")` |  |
| P | Trạng thái | nhập |  |  |
| Q | NCC có sẵn hàng | nhập |  |  |
| R | Kho nhận | nhập |  |  |
| S | Số lượng đặt NCC | nhập |  |  |
| T | Số lượng đã nhận | nhập |  |  |
| U | Đơn giá | nhập |  |  |
| V | VAT | nhập |  |  |
| W | Thành tiền đơn hàng | tính | `=(U4*S4)+V4*(U4*S4)` |  |
| X | Yêu cầu khác | nhập |  |  |
| Y | Ngày đặt hàng NCC | nhập |  |  |
| Z | Số hóa đơn | nhập |  |  |
| AA | Số lần nhận | nhập |  |  |
| AB | Chi tiết tiến độ, ghi chú khác | nhập |  |  |
| AC | Số ngày có hàng theo quy định | tính | `=IFERROR(INDEX( SORT(FILTER(
        {'1. DATA CHUNG'!$J$4:$J$105 , '1. DATA CHUNG'!$L$4:$L$105}, (TRIM('1. DATA CHUNG'!$I$4:$I$105)=TRIM(K4)) * IF(COUNTIFS('1. DATA CHUNG'!$I$4:$I$105,K4,'1. DATA CHUNG'!$M$4:$M$105,Q4), '1. DATA CHUNG'!$M$4:$M$105=Q4, 1) "&"* ('1. DATA CHUNG'!$L$4:$L$105<=TODAY()) ),   2, 0),  1, 1), 
  IFERROR( INDEX(FILTER('1. DATA CHUNG'!$J$4:$J$105, (TRIM('1. DATA CHUNG'!$I$4:$I$105)=TRIM(K4)) * IF(COUNTIFS('1. DATA CHUNG'!$I$4:$I$105,K4,'1. DATA CHUNG'!$M$4:$M$105,Q4), '1.` |  |
| AD | Ngày quy định | tính | `=IFERROR( IF(OR(B4="", AC4="0"), "",B4+AC4),"")` |  |
| AE | Đơn giá/ĐVT vận chuyển | nhập |  |  |
| AF | Thành tiền vận chuyển | tính | `=AO4*AE4` |  |
| AG | CL NGÀY NCC DỰ KIẾN - NGÀY NHẬN HÀNG | tính | `=IFERROR( IF(OR(D4="", E4=""), "", D4-E4),"")` |  |
| AH | CL NGÀY QUY ĐỊNH - NGÀY NHẬN HÀNG | tính | `=IFERROR( IF(OR(AD4="", E4=""), "", AD4-E4),"")` |  |
| AI | CL NGÀY QUY ĐỊNH - NGÀY KD YÊU CẦU | tính | `=IF(OR(AD4="", C4=""), "",AD4-C4)` |  |
| AJ | Tháng | tính | `=IF(B4="", "", TEXT(B4, "mm/yyyy"))` |  |
| AK | Mã HH | tính | `=IFERROR(_xlfn.XLOOKUP(L4,#REF!,'2. DATA NL, VTBB'!A:A),"")` |  |
| AL | Tên VTBB/NL/BTP trên hóa đơn | tính | `=if(left(L4,2)="NH","Nhãn "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,6,0)&" "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,7,0)&" "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,12,0),IF(left(L4,2)="NT","Túi "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,6,0)&" "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,7,0)&" "&VLOOKUP(AK4,'2. DATA NL, VTBB'!$K:$X,12,0),if(LEFT(L4,2)="ND"," Nhãn dán thùng 20x8cm ",if(LEFT(L4,2)="TH","Thùng carton 5 lớp"," "))))` | 12 |
| AM | Công nợ sản phẩm | nhập |  |  |
| AN | Thông tin đơn vị vận chuyển > Đơn vị vận chuyển | nhập |  |  |
| AO | Thông tin đơn vị vận chuyển > Số lượng gửi vận chuyển | tính | `=S4/100` | 100 |
| AP | Thông tin đơn vị vận chuyển > ĐVT vận chuyển | nhập |  |  |
| AQ | Thông tin đơn vị vận chuyển > Số lượng yêu cầu | nhập |  |  |
| AR | Thông tin đơn vị vận chuyển > ĐVT | nhập |  |  |
| AS | Thông tin đơn vị vận chuyển > Chi phí vận chuyển | nhập |  |  |
| AT | Thông tin đơn vị vận chuyển > Công nợ vận chuyển | nhập |  |  |
| AU | Thông tin và kết quả từ Lab > Ngày gửi mẫu Lab | nhập |  |  |
| AV | Thông tin và kết quả từ Lab > Ngày Lab phản hồi mẫu | nhập |  |  |
| AW | Thông tin và kết quả từ Lab > Kết quả Lab | nhập |  |  |
| AX | Theo dõi quá trình đổi trả > Ngày tiếp nhận | nhập |  |  |
| AY | Theo dõi quá trình đổi trả > Ngày dự kiến trả | nhập |  |  |
| AZ | Theo dõi quá trình đổi trả > Phương án | nhập |  |  |
| BA | Theo dõi quá trình đổi trả > Lý do đổi trả | nhập |  |  |
| BB | Theo dõi quá trình đổi trả > Phương án chi tiết (hàng hoá, hoá đơn, công nợ, hồ sơ,...) | nhập |  |  |
| BC | Theo dõi quá trình đổi trả > Tiến độ xử lý | nhập |  |  |
| BD | Theo dõi quá trình đổi trả > Ngày thực trả hàng | nhập |  |  |

<a id="f12-s2"></a>

## Phiếu chuyển kho

- **Mục đích (theo hướng dẫn):** Phiếu chuyển kho
- **Bước · loại nghiệp vụ:** B5 · Thực hiện
- **Bước làm việc:** B5 Theo dõi mua NL / BTP / VTBB
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 14 dòng có chữ; dòng tiêu đề cột: 9.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): LỊCH SỬ (BỎ)
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sản phẩm, hàng hoá | nhập |  |  |
| C | Mã hàng | tính | `=IF($B12="","",IFERROR(_xlfn.XLOOKUP($B12 ,'LỊCH SỬ (BỎ)'!H:H,'LỊCH SỬ (BỎ)'!G:G),"Không tìm thấy mã"))` |  |
| D | Đơn vị tính | tính | `=IF($B12="","",IFERROR(_xlfn.XLOOKUP($B12 ,'LỊCH SỬ (BỎ)'!H:H,'LỊCH SỬ (BỎ)'!I:I),"Không tìm thấy mã"))` |  |
| E | Số lượng | tính | `=sum(E12:E13)` |  |
| G | Đơn giá | nhập |  |  |
| H | Thành tiền | nhập |  |  |
| I | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A3`: `=TODAY()`

<a id="f12-s3"></a>

## PO 

- **Mục đích (theo hướng dẫn):** PO gửi NCC GC trong trường hợp mua từ NCC GC
- **Bước · loại nghiệp vụ:** B5 · Thực hiện
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING · Mỗi 1 đơn mua hàng: 1 cty nhận hoá đơn*
- **Quy mô:** 34 dòng có chữ; dòng tiêu đề cột: 11.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã VTBB/NL | nhập |  |  |
| C | Tên hàng hóa | nhập |  |  |
| D | Xuất xứ/ Thông số kỹ thuật/ chất liệu | nhập |  |  |
| E | ĐVT | nhập |  |  |
| F | Số lượng | nhập |  |  |
| G | Đơn giá VNĐ (Chưa VAT) | nhập |  |  |
| H | VAT | nhập |  |  |
| I | Đơn giá VNĐ (Đã VAT) | nhập |  |  |
| J | Thành tiền | nhập |  |  |
| K | Kho nhận | nhập |  |  |
| L | Tên trên hoá đơn | nhập |  |  |
| M | Ghi chú | nhập |  |  |
