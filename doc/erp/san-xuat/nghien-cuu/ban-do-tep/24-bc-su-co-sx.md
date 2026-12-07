# BC SỰ CỐ SX

Nhóm: Bản cũ chưa có bản mới. Nguồn: `cu/FORM DRIVE PHÒNG SẢN XUẤT (MỚI)/BC SỰ CỐ SX.xlsx`. [Về cây danh mục](README.md)

## Mục lục

- [Trang tính1](#f24-s0)
- [Mục lục](#f24-s1)
- [Danh mục](#f24-s2)
- [Mã hàng](#f24-s3)
- [Sản lượng GC](#f24-s4)
- [Tổng hợp sự cố](#f24-s5)
- [Tiến độ XLY các BP](#f24-s6)
- [Yêu cầu ĐP XLY lại](#f24-s7)
- [BC Chi tiết SC](#f24-s8)
- [Chi Phí Xử Lý](#f24-s9)
- [Nhập xuất (NCC GC)](#f24-s10)
- [BC Tổng quan](#f24-s11)
- [Tổng XNT (NCC GC)](#f24-s12)
- [BC NCC GC](#f24-s13)
- [BC Nhóm lỗi](#f24-s14)
- [BC Bộ phận](#f24-s15)
- [BC Tồn kho lỗi](#f24-s16)
- [Kiểm tra dữ liệu](#f24-s17)
- [BC SC x Bộ phận](#f24-s18)
- [BC Năm NCC](#f24-s19)
- [BC Chi phí - Trách nhiệm](#f24-s20)
- [BC Tồn kho chi tiết](#f24-s21)
- [BC Tần suất lỗi](#f24-s22)
- [BC Theo tuần](#f24-s23)
- [Đối chiếu yêu cầu](#f24-s24)

<a id="f24-s0"></a>

## Trang tính1

- **Dòng đầu sheet:** *STT · Năm/ tháng/ tuần/ ngày · Số liệu cần thống kê · Mục tiêu · Ghi chú*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Năm/ tháng/ tuần/ ngày | nhập |  |  |
| C | Số liệu cần thống kê | nhập |  |  |
| D | Mục tiêu | nhập |  |  |
| E | Ghi chú | nhập |  |  |

<a id="f24-s1"></a>

## Mục lục

- **Dòng đầu sheet:** *HỆ THỐNG THEO DÕI & BÁO CÁO SỰ CỐ SẢN XUẤT (TRONG VÀ SAU SẢN XUẤT)*
- **Quy mô:** 53 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Bộ phận](#f24-s15) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi phí - Trách nhiệm](#f24-s20) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Nhóm lỗi](#f24-s14) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Năm NCC](#f24-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC SC x Bộ phận](#f24-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Theo tuần](#f24-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tần suất lỗi](#f24-s22) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tổng quan](#f24-s11) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Chi Phí Xử Lý](#f24-s9) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. DANH SÁCH SHEET > STT | nhập |  |  |
| B | 1. DANH SÁCH SHEET > Tên sheet | tính | `=HYPERLINK("#'Danh mục'!A1","Danh mục")` (+22 mẫu khác) |  |
| C | 1. DANH SÁCH SHEET > Nhóm | nhập |  |  |
| D | 1. DANH SÁCH SHEET > Nội dung | ghi là tính, chưa có công thức |  |  |
| E | 1. DANH SÁCH SHEET > Nhập / nguồn | nhập |  |  |

<a id="f24-s2"></a>

## Danh mục

- **Mục đích (theo hướng dẫn):** Danh mục mã hàng: NCC GC, thương hiệu, QC thùng, giá vốn (theo Mục lục)
- **Dòng đầu sheet:** *DANH MỤC & THAM SỐ BÁO CÁO*
- **Quy mô:** 28 dòng có chữ; dòng tiêu đề cột: 12.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Mã hàng](#f24-s3) *(theo chữ chú trong sheet)* — - Một mã sự cố = một mã hàng + một lô/đơn hàng; dùng chung làm khoá liên kết giữa các sheet
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Nhóm lỗi](#f24-s14) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Bộ phận](#f24-s15) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC SC x Bộ phận](#f24-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Năm NCC](#f24-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi phí - Trách nhiệm](#f24-s20) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tần suất lỗi](#f24-s22) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| B | Loại lỗi chi tiết | nhập |  |  |
| C | Nhóm lỗi | nhập |  |  |
| D | TT công đoạn | nhập |  |  |
| E | Giai đoạn phát sinh | nhập |  |  |
| F | BP chịu mặc định | nhập |  |  |
| H | TT | nhập |  |  |
| I | Nhóm lỗi (theo trình tự sản xuất) | nhập |  |  |
| J | Hướng cải tiến gợi ý | nhập |  |  |
| L | BP chịu trách nhiệm | nhập |  |  |
| M | Nhóm đối tượng | nhập |  |  |
| O | NCC GC | nhập |  |  |
| Q | Thương hiệu | nhập |  |  |
| S | Trạng thái hàng lỗi | nhập |  |  |
| T | Loại trạng thái | nhập |  |  |
| V | Kho | nhập |  |  |
| W | Loại kho | nhập |  |  |
| Y | Phương án xử lý | nhập |  |  |
| AA | Loại chi phí | nhập |  |  |
| AC | Đối tượng chịu chi phí | nhập |  |  |
| AE | Hình thức thu chi phí | nhập |  |  |
| AG | Trạng thái chi phí | nhập |  |  |
| AI | BP hỗ trợ (phản hồi) | nhập |  |  |
| AK | Mức độ ảnh hưởng SX | nhập |  |  |
| AM | BP / Nơi yêu cầu | nhập |  |  |
| AO | Nơi phát sinh sự cố | nhập |  |  |
| AQ | Group tiếp nhận | nhập |  |  |
| AS | Mức ưu tiên | nhập |  |  |
| AU | Giai đoạn xử lý | nhập |  |  |
| AW | Giai đoạn phát sinh | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `C7`: `=IF(C5="Tháng",C6,IF(C5="Quý",(C6-1)*3+1,1))`
- `C8`: `=IF(C5="Tháng",C6,IF(C5="Quý",C6*3,12))`
- `C9`: `=IF(C5="Tháng","Tháng "&C6&"/"&C3,IF(C5="Quý","Quý "&C6&"/"&C3,"Năm "&C3))`

<a id="f24-s3"></a>

## Mã hàng

- **Dòng đầu sheet:** *DANH MỤC MÃ HÀNG (mã hàng - NCC GC - thương hiệu - QC thùng - giá vốn)*
- **Quy mô:** 23 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tần suất lỗi](#f24-s22) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(theo chữ chú trong sheet)* — - Một mã sự cố = một mã hàng + một lô/đơn hàng; dùng chung làm khoá liên kết giữa các sheet
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã hàng | nhập |  |  |
| B | Tên hàng | nhập |  |  |
| C | Tên pháp lý | nhập |  |  |
| D | Thương hiệu | nhập |  |  |
| E | NCC GC | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | QC thùng | nhập |  |  |
| H | Giá vốn / ĐVT (đ) | nhập |  |  |

<a id="f24-s4"></a>

## Sản lượng GC

- **Mục đích (theo hướng dẫn):** Sản lượng GC theo tháng và NCC - mẫu số tính tỷ lệ lỗi (theo Mục lục)
- **Dòng đầu sheet:** *SẢN LƯỢNG GIA CÔNG THEO THÁNG / NCC GC (mẫu số để tính tỷ lệ lỗi)*
- **Quy mô:** 53 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tổng quan](#f24-s11) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Năm NCC](#f24-s19) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Năm | nhập |  |  |
| B | Tháng | nhập |  |  |
| C | NCC GC | nhập |  |  |
| D | Số đơn hàng GC | nhập |  |  |
| E | Sản lượng thành phẩm (ĐVT) | nhập |  |  |
| F | Ghi chú | nhập |  |  |

<a id="f24-s5"></a>

## Tổng hợp sự cố

- **Mục đích (theo hướng dẫn):** Tổng hợp sự cố: nhập mã hàng, SL, loại lỗi, nơi phát sinh. Hệ thống tự tra NCC GC, thương hiệu, nhóm lỗi, giai đoạn (Trong SX / Sau SX). (theo Mục lục)
- **Dòng đầu sheet:** *TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc - mỗi dòng = 1 mã sự cố)*
- **Quy mô:** 104 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Chi Phí Xử Lý](#f24-s9) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Yêu cầu ĐP XLY lại](#f24-s7) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tổng quan](#f24-s11) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng XNT (NCC GC)](#f24-s12) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Nhóm lỗi](#f24-s14) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Bộ phận](#f24-s15) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi phí - Trách nhiệm](#f24-s20) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tần suất lỗi](#f24-s22) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Theo tuần](#f24-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(theo chữ chú trong sheet)* — Mỗi dòng = 1 mã sự cố (tự lấy từ sheet Tổng hợp sự cố). Gồm: chênh lệch số lượng, số lần/ngày phản hồi của bộ phận, thời gian xử lý tại NCC 
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(theo chữ chú trong sheet)* — Ngày sản xuất lấy từ Tổng hợp sự cố (cột M). Nếu cần Date = hạn sử dụng, bổ sung cột HSD trong Tổng hợp sự cố rồi trỏ vào cột P.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",ROW()-4)` |  |
| B | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| C | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| D | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| E | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| F | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| G | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| H | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| I | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| J | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| K | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| L | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| M | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| N | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| O | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| P | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| Q | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| R | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| S | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| T | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| U | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| V | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| W | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| X | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Click chọn | nhập |  |  |
| Y | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Sử dụng được"))` |  |
| Z | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Tiêu huỷ")+SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Xuất chi phí"))` |  |
| AA | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Phát sinh")-$Y5-$Z5)` |  |
| AB | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ phương án")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ phương án")+SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Nghi ngờ lỗi")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$` |  |
| AC | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IF(SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Phát sinh")=0,"Chưa ghi nhận kho",IF($AA5=0,"Hoàn thành",IF($AB5>0,"Chưa có phương án","Đang xử lý"))))` |  |
| AD | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IF($AC5="Hoàn thành",MAXIFS('Nhập xuất (NCC GC)'!$A$5:$A$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5),""))` |  |
| AE | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IF($AC5="Hoàn thành",$AD5-$C5,NgayBC-$C5))` |  |
| AF | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IF($AA5>0,NgayBC-$C5,""))` |  |
| AG | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",COUNTIFS('Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5))` |  |
| AH | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",COUNTIFS('Tổng hợp sự cố'!$E$5:$E$104,$E5,'Tổng hợp sự cố'!$O$5:$O$104,$O5,'Tổng hợp sự cố'!$C$5:$C$104,"<="&$C5))` |  |
| AI | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IF($AH5>1,"Lặp lại","Lần đầu"))` |  |
| AJ | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | nhập |  |  |
| AK | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IFERROR($N5*$AJ5,0))` |  |
| AL | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IFERROR($Z5*$AJ5,0))` |  |
| AM | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",IFERROR($AA5*$AJ5,0))` |  |
| AN | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$B5))` |  |
| AO | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($B5="","",$AL5+$AN5)` |  |
| AP | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($C5="","",YEAR($C5))` |  |
| AQ | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($C5="","","Q"&ROUNDUP(MONTH($C5)/3,0))` |  |
| AR | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Công thức | tính | `=IF($C5="","",MONTH($C5))` |  |
| AS | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |
| AT | TỔNG HỢP SỰ CỐ TRONG VÀ SAU SẢN XUẤT (sheet gốc -  > Nhập tay | nhập |  |  |

<a id="f24-s6"></a>

## Tiến độ XLY các BP

- **Mục đích (theo hướng dẫn):** Tiến độ XLY các BP: gửi yêu cầu Lab/Kế toán/Pháp lý/Kho... kèm hạn trả. Có đủ kết quả -> chốt BP chịu trách nhiệm (NCC GC / nội bộ SX / BP hỗ trợ). (theo Mục lục)
- **Dòng đầu sheet:** *TIẾN ĐỘ XỬ LÝ CÁC BỘ PHẬN - các yêu cầu hỗ trợ sự cố (GĐ1 xác định hiện trạng, GĐ2 xử lý)*
- **Quy mô:** 204 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Bộ phận](#f24-s15) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC SC x Bộ phận](#f24-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Theo tuần](#f24-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC SC x Bộ phận](#f24-s18) *(theo chữ chú trong sheet)* — Số lần phải gửi yêu cầu cho từng bộ phận trên 1 đơn sự cố và số ngày bộ phận trả kết quả (trung bình). Nguồn: sheet Tiến độ XLY các BP. Hiển

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | tính | `=IF($B5="","",ROW()-4)` |  |
| B | Nhập tay | nhập |  |  |
| C | Công thức | nhập |  |  |
| D | Công thức | nhập |  |  |
| E | Công thức | nhập |  |  |
| F | Công thức | nhập |  |  |
| G | Công thức | nhập |  |  |
| H | Công thức | nhập |  |  |
| I | Công thức | nhập |  |  |
| J | Công thức | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Click chọn | nhập |  |  |
| M | Nhập tay | nhập |  |  |
| N | Click chọn | nhập |  |  |
| O | Nhập tay | nhập |  |  |
| P | Nhập tay | nhập |  |  |
| Q | Nhập tay | nhập |  |  |
| R | Công thức | tính | `=IF(OR($B5="",$Q5=""),"",$Q5-$M5)` |  |
| S | Công thức | tính | `=IF($B5="","",IF($Q5<>"",MAX(0,$Q5-$P5),MAX(0,NgayBC-$P5)))` |  |
| T | Công thức | tính | `=IF($B5="","",IF($Q5<>"",IF($Q5<=$P5,"Đúng hạn","Trễ hạn"),IF(NgayBC>$P5,"Quá hạn chưa trả","Chưa đến hạn")))` |  |
| U | Click chọn | nhập |  |  |
| V | Nhập tay | nhập |  |  |
| W | Nhập tay | nhập |  |  |
| X | Nhập tay | nhập |  |  |
| Y | Công thức | tính | `=IF($M5="","",YEAR($M5))` |  |
| Z | Công thức | tính | `=IF($M5="","",MONTH($M5))` |  |

<a id="f24-s7"></a>

## Yêu cầu ĐP XLY lại

- **Dòng đầu sheet:** *YÊU CẦU ĐP XỬ LÝ LẠI (Sự cố yêu cầu ĐP TP -> ĐP TP trả lại KQ cho Sự cố)*
- **Quy mô:** 104 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | tính | `=IF($C5="","",ROW()-4)` |  |
| B | Click chọn | nhập |  |  |
| C | Nhập tay | nhập |  |  |
| D | Nhập tay | nhập |  |  |
| E | Click chọn | nhập |  |  |
| F | Nhập tay | nhập |  |  |
| G | Công thức | nhập |  |  |
| H | Công thức | nhập |  |  |
| I | Công thức | nhập |  |  |
| J | Công thức | nhập |  |  |
| K | Công thức | nhập |  |  |
| L | Công thức | nhập |  |  |
| M | Nhập tay | nhập |  |  |
| N | Công thức | tính | `=IF($C5="","",IFERROR($M5*$L5,0))` |  |
| O | Click chọn | nhập |  |  |
| P | Nhập tay | nhập |  |  |
| Q | Công thức | nhập |  |  |
| R | Nhập tay | nhập |  |  |
| S | Nhập tay | nhập |  |  |
| T | Nhập tay | nhập |  |  |
| U | Công thức | tính | `=IF($C5="","",IF($T5<>"","Hoàn thành",IF($R5="","Chờ hàng về","Đang xử lý")))` |  |
| V | Công thức | tính | `=IF($C5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$L$5:$L$604,$C5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Sử dụng được"))` |  |
| W | Công thức | tính | `=IF($C5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$L$5:$L$604,$C5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Tiêu huỷ"))` |  |
| X | Công thức | tính | `=IF($C5="","",IF($V5+$W5=0,"",$V5/($V5+$W5)))` |  |
| Y | Công thức | tính | `=IF($C5="","",IF($T5<>"",$T5-$D5,NgayBC-$D5))` |  |
| Z | Công thức | tính | `=IF($C5="","",IF($T5<>"",IF($T5<=$S5,"Đúng hạn","Trễ hạn"),IF(NgayBC>$S5,"Quá hạn","Trong hạn")))` |  |
| AA | Công thức | tính | `=IF($D5="","",YEAR($D5))` |  |
| AB | Công thức | tính | `=IF($D5="","",MONTH($D5))` |  |
| AC | Nhập tay | nhập |  |  |
| AD | Công thức | tính | `=IF($C5="","",IF($AC5="","Chưa nhập",$N5-$AC5))` |  |

<a id="f24-s8"></a>

## BC Chi tiết SC

- **Dòng đầu sheet:** *BÁO CÁO CHI TIẾT THEO TỪNG MÃ SỰ CỐ (yêu cầu 4, 5, 6)*
- **Quy mô:** 105 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tiến độ XLY các BP](#f24-s6) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Yêu cầu ĐP XLY lại](#f24-s7) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(theo chữ chú trong sheet)* — Mỗi dòng = 1 mã sự cố (tự lấy từ sheet Tổng hợp sự cố). Gồm: chênh lệch số lượng, số lần/ngày phản hồi của bộ phận, thời gian xử lý tại NCC 
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Nhóm lỗi](#f24-s14) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC SC x Bộ phận](#f24-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Năm NCC](#f24-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi phí - Trách nhiệm](#f24-s20) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tần suất lỗi](#f24-s22) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN SỰ CỐ > STT | tính | `=IF($B5="","",ROW()-4)` |  |
| B | THÔNG TIN SỰ CỐ > Mã sự cố | tính | `=IF('Tổng hợp sự cố'!$B5="","",'Tổng hợp sự cố'!$B5)` (+1 mẫu khác) |  |
| C | THÔNG TIN SỰ CỐ > Ngày ghi nhận sự cố | tính | `=IF($B5="","",'Tổng hợp sự cố'!$C5)` |  |
| D | THÔNG TIN SỰ CỐ > Tuần | tính | `=IF($B5="","",WEEKNUM($C5,2))` |  |
| E | THÔNG TIN SỰ CỐ > Tên pháp lý | tính | `=IF($B5="","",'Tổng hợp sự cố'!$H5)` |  |
| F | THÔNG TIN SỰ CỐ > Mã hàng | tính | `=IF($B5="","",'Tổng hợp sự cố'!$E5)` |  |
| G | THÔNG TIN SỰ CỐ > NCC GC | tính | `=IF($B5="","",'Tổng hợp sự cố'!$K5)` |  |
| H | THÔNG TIN SỰ CỐ > Loại lỗi chi tiết | tính | `=IF($B5="","",'Tổng hợp sự cố'!$O5)` |  |
| I | THÔNG TIN SỰ CỐ > Nhóm lỗi | tính | `=IF($B5="","",'Tổng hợp sự cố'!$Q5)` |  |
| J | THÔNG TIN SỰ CỐ > Tiến độ chung | tính | `=IF($B5="","",'Tổng hợp sự cố'!$AC5)` |  |
| K | SỐ LƯỢNG & CHÊNH LỆCH > SL báo sự cố (ĐVT) | tính | `=IF($B5="","",'Tổng hợp sự cố'!$N5)` (+1 mẫu khác) |  |
| L | SỐ LƯỢNG & CHÊNH LỆCH > SL kho nhận (ĐVT) | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Phát sinh"))` (+1 mẫu khác) |  |
| M | SỐ LƯỢNG & CHÊNH LỆCH > Chênh lệch (báo - kho nhận) | tính | `=IF($B5="","",$K5-$L5)` (+1 mẫu khác) |  |
| N | SỐ LƯỢNG & CHÊNH LỆCH > QC thùng | tính | `=IF($B5="","",'Tổng hợp sự cố'!$I5)` |  |
| O | SỐ LƯỢNG & CHÊNH LỆCH > SL thùng sự cố | tính | `=IF($B5="","",IFERROR($K5/$N5,0))` (+1 mẫu khác) |  |
| P | BỘ PHẬN HỖ TRỢ > Số lần YC gửi BP hỗ trợ | tính | `=IF($B5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$B5))` (+1 mẫu khác) |  |
| Q | BỘ PHẬN HỖ TRỢ > Số ngày trả KQ TB của BP | tính | `=IF($B5="","",IF($P5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$B5),"")))` |  |
| R | BỘ PHẬN HỖ TRỢ > Số ngày trễ lớn nhất của BP | tính | `=IF($B5="","",IF($P5=0,"",MAXIFS('Tiến độ XLY các BP'!$S$5:$S$204,'Tiến độ XLY các BP'!$B$5:$B$204,$B5)))` |  |
| S | XỬ LÝ TẠI NCC GC > Số lần YC xử lý lại tại NCC | tính | `=IF($B5="","",COUNTIFS('Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5))` (+1 mẫu khác) |  |
| T | XỬ LÝ TẠI NCC GC > SL yêu cầu NCC xử lý | tính | `=IF($B5="","",SUMIFS('Yêu cầu ĐP XLY lại'!$N$5:$N$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5))` (+1 mẫu khác) |  |
| U | XỬ LÝ TẠI NCC GC > SL Dr Xanh giao NCC | tính | `=IF($B5="","",IF(AND($AG5="NCC GC",$AE5=NamBC,$AF5>=TuThang,$AF5<=DenThang),MAX($AL$4:$AL4)+1,""))` (+1 mẫu khác) |  |
| V | XỬ LÝ TẠI NCC GC > Chênh lệch (yêu cầu - giao) | tính | `=IF($B5="","",IF($U5="","",$T5-$U5))` |  |
| W | XỬ LÝ TẠI NCC GC > SL NCC trả lại (đạt + hao hụt) | tính | `=IF($B5="","",SUMIFS('Yêu cầu ĐP XLY lại'!$V$5:$V$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5)+SUMIFS('Yêu cầu ĐP XLY lại'!$W$5:$W$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5))` (+1 mẫu khác) |  |
| X | XỬ LÝ TẠI NCC GC > Chênh lệch (yêu cầu - trả lại, YC đã xong) | tính | `=IF($B5="","",IF(OR($S5=0,COUNTIFS('Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5,'Yêu cầu ĐP XLY lại'!$U$5:$U$104,"<>Hoàn thành")>0),"",$T5-$W5))` |  |
| Y | XỬ LÝ TẠI NCC GC > Ngày YC / thông báo NCC xử lý | tính | `=IF($B5="","",IF($S5=0,"",MINIFS('Yêu cầu ĐP XLY lại'!$D$5:$D$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5)))` |  |
| Z | XỬ LÝ TẠI NCC GC > Hạn cam kết của NCC | tính | `=IF($B5="","",IF($S5=0,"",MAXIFS('Yêu cầu ĐP XLY lại'!$S$5:$S$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5)))` |  |
| AA | XỬ LÝ TẠI NCC GC > Ngày hoàn thành tại NCC | tính | `=IF($B5="","",IF($S5=0,"",IF(COUNTIFS('Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5,'Yêu cầu ĐP XLY lại'!$U$5:$U$104,"<>Hoàn thành")>0,"",MAXIFS('Yêu cầu ĐP XLY lại'!$T$5:$T$104,'Yêu cầu ĐP XLY lại'!$F$5:$F$104,$B5))))` |  |
| AB | XỬ LÝ TẠI NCC GC > Số ngày NCC xử lý (từ ngày YC) | tính | `=IF($B5="","",IF($Y5="","",IF($AA5="",NgayBC,$AA5)-$Y5))` |  |
| AC | XỬ LÝ TẠI NCC GC > Số ngày trễ hạn cam kết | tính | `=IF($B5="","",IF(N($Z5)=0,0,MAX(0,IF($AA5="",NgayBC,$AA5)-$Z5)))` |  |
| AD | XỬ LÝ TẠI NCC GC > Trạng thái xử lý | tính | `=IF($B5="","",IF($J5="Hoàn thành",IF($AC5>0,"Đã xử lý (trễ)","Đã xử lý"),IF($AC5>0,"Còn lại - TRỄ HẠN","Còn lại")))` |  |
| AE | CỘT PHỤ (tự động - không sửa) > Năm | tính | `=IF($B5="","",'Tổng hợp sự cố'!$AP5)` |  |
| AF | CỘT PHỤ (tự động - không sửa) > Tháng | tính | `=IF($B5="","",'Tổng hợp sự cố'!$AR5)` |  |
| AG | CỘT PHỤ (tự động - không sửa) > BP chịu trách nhiệm | tính | `=IF($B5="","",IF('Tổng hợp sự cố'!$T5="","Chưa xác định",'Tổng hợp sự cố'!$T5))` |  |
| AH | CỘT PHỤ (tự động - không sửa) > Đối tượng BC | tính | `=IF($B5="","",IF('Tổng hợp sự cố'!$T5="","Chưa xác định",IF('Tổng hợp sự cố'!$T5="Kinh doanh","KD "&'Tổng hợp sự cố'!$F5,IF('Tổng hợp sự cố'!$T5="NCC GC",'Tổng hợp sự cố'!$K5,'Tổng hợp sự cố'!$T5))))` |  |
| AI | CỘT PHỤ (tự động - không sửa) > Lần xuất hiện (mã hàng + loại lỗi) | tính | `=IF($B5="","",'Tổng hợp sự cố'!$AH5)` |  |
| AJ | CỘT PHỤ (tự động - không sửa) > Lần xuất hiện (tên pháp lý + loại lỗi) | tính | `=IF($B5="","",COUNTIFS($E$5:$E$104,$E5,$H$5:$H$104,$H5,$C$5:$C$104,"<="&$C5))` |  |
| AK | CỘT PHỤ (tự động - không sửa) > Khóa xếp hạng tồn lỗi | tính | `=IF($B5="","",IF('Tổng hợp sự cố'!$AA5>0,'Tổng hợp sự cố'!$AF5+ROW()/100000,""))` | 100000 |
| AL | CỘT PHỤ (tự động - không sửa) > TT sự cố do NCC (trong kỳ) | tính | `=IF($B5="","",IF(AND($AG5="NCC GC",$AE5=NamBC,$AF5>=TuThang,$AF5<=DenThang),MAX($AL$4:$AL4)+1,""))` |  |

<a id="f24-s9"></a>

## Chi Phí Xử Lý

- **Mục đích (theo hướng dẫn):** Chi phí xử lý, đối tượng chịu, hình thức thu và trạng thái chứng từ (theo Mục lục)
- **Dòng đầu sheet:** *CHI PHÍ XỬ LÝ SỰ CỐ*
- **Quy mô:** 204 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC NCC GC](#f24-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi phí - Trách nhiệm](#f24-s20) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | tính | `=IF($C5="","",ROW()-4)` |  |
| B | Nhập tay | nhập |  |  |
| C | Nhập tay | nhập |  |  |
| D | Công thức | nhập |  |  |
| E | Công thức | nhập |  |  |
| F | Công thức | nhập |  |  |
| G | Công thức | nhập |  |  |
| H | Click chọn | nhập |  |  |
| I | Nhập tay | nhập |  |  |
| J | Nhập tay | nhập |  |  |
| K | Click chọn | nhập |  |  |
| L | Click chọn | nhập |  |  |
| M | Nhập tay | nhập |  |  |
| N | Click chọn | nhập |  |  |
| O | Click chọn | nhập |  |  |
| P | Nhập tay | nhập |  |  |
| Q | Công thức | tính | `=IF($C5="","",IFERROR(YEAR($G5),""))` |  |
| R | Công thức | tính | `=IF($C5="","",IFERROR(MONTH($G5),""))` |  |

<a id="f24-s10"></a>

## Nhập xuất (NCC GC)

- **Mục đích (theo hướng dẫn):** Nhập xuất (NCC GC): mọi di chuyển kho/trạng thái ghi 1 dòng. Tổng XNT và Tồn kho lỗi tự tính - tồn lỗi = nhập - hoàn thành. (theo Mục lục)
- **Dòng đầu sheet:** *CHI TIẾT NHẬP XUẤT HÀNG LỖI (NCC GC) - sổ gốc theo kho và trạng thái*
- **Quy mô:** 604 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Yêu cầu ĐP XLY lại](#f24-s7) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng XNT (NCC GC)](#f24-s12) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Năm NCC](#f24-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập tay | nhập |  |  |
| B | Nhập tay | nhập |  |  |
| C | Công thức | nhập |  |  |
| D | Công thức | nhập |  |  |
| E | Công thức | nhập |  |  |
| F | Click chọn | nhập |  |  |
| G | Click chọn | nhập |  |  |
| H | Công thức | nhập |  |  |
| I | Nhập tay | nhập |  |  |
| J | Click chọn | nhập |  |  |
| K | Click chọn | nhập |  |  |
| L | Nhập tay | nhập |  |  |
| M | Nhập tay | nhập |  |  |
| N | Công thức | nhập |  |  |
| O | Công thức | nhập |  |  |
| P | Công thức | tính | `=IF($B5="","",IFERROR($I5*$O5,0))` |  |

<a id="f24-s11"></a>

## BC Tổng quan

- **Mục đích (theo hướng dẫn):** BC Tổng quan (bức tranh chung) -> BC NCC GC (ai gây ra) -> BC Nhóm lỗi (lỗi ở công đoạn nào) -> BC Bộ phận (nội bộ làm gì) -> BC Tồn kho lỗi (còn treo bao nhiêu). (theo Mục lục)
- **Dòng đầu sheet:** *BÁO CÁO TỔNG QUAN SỰ CỐ SẢN XUẤT - THÁNG / QUÝ / NĂM*
- **Quy mô:** 46 dòng có chữ; dòng tiêu đề cột: 9.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Sản lượng GC](#f24-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Kỳ | nhập |  |  |
| B | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Từ T | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang,'Tổng hợp sự cố'!$U$5:$U$104,$A49)` (+1 mẫu khác) |  |
| C | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Đến T | tính | `=IFERROR(B49/B$54,0)` (+1 mẫu khác) |  |
| D | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Số sự cố | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10)` (+2 mẫu khác) |  |
| E | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Trong sản xuất | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10,'Tổng hợp sự cố'!$R$5:$R$104,"Trong sản xuất")` (+2 mẫu khác) |  |
| F | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Sau sản xuất | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10,'Tổng hợp sự cố'!$R$5:$R$104,"Sau sản xuất")` (+12 mẫu khác) |  |
| G | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > SL sp sự cố | tính | `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10)` (+2 mẫu khác) |  |
| H | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Sản lượng GC | tính | `=SUMIFS('Sản lượng GC'!$E$5:$E$204,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&$B10,'Sản lượng GC'!$B$5:$B$204,"<="&$C10)` (+2 mẫu khác) |  |
| I | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Tỷ lệ lỗi | tính | `=IFERROR(G10/H10,0)` |  |
| J | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Δ tỷ lệ lỗi so kỳ trước | tính | `=IF(OR(H11=0,H10=0),0,I11-I10)` |  |
| K | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Sự cố hoàn thành | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành")` |  |
| L | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Còn mở | tính | `=D10-K10` |  |
| M | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > % hoàn thành | tính | `=IFERROR(K10/D10,0)` |  |
| N | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Ngày xử lý TB | tính | `=IFERROR(AVERAGEIFS('Tổng hợp sự cố'!$AE$5:$AE$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành"),0)` |  |
| O | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Sự cố lặp lại | tính | `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10,'Tổng hợp sự cố'!$AI$5:$AI$104,"Lặp lại")` |  |
| P | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Tổn thất hàng (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$AL$5:$AL$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10)` |  |
| Q | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Chi phí xử lý (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$AN$5:$AN$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10)` |  |
| R | B. XU HƯỚNG THEO THÁNG - QUÝ - NĂM (cùng một công  > Tổng thiệt hại (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&$B10,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&$C10)` |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Ngày báo cáo: "&TEXT(NgayBC,"dd/mm/yyyy")&"   \|   Đổi kỳ tại sheet Danh mục (C5:C6). Số liệu giả định."`
- `A6`: `=KyBC`
- `B6`: `=COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)`
- `C6`: `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)`
- `D6`: `=SUMIFS('Sản lượng GC'!$E$5:$E$204,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&TuThang,'Sản lượng GC'!$B$5:$B$204,"<="&DenThang)`
- `E6`: `=IFERROR(C6/D6,0)`
- `F6`: `=IFERROR(COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành")/COUNTIFS('Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$`
- `G6`: `=SUMIFS('Tổng hợp sự cố'!$AA$5:$AA$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)`
- `H6`: `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)`
- `I6`: `=IFERROR(AVERAGEIFS('Tổng hợp sự cố'!$AE$5:$AE$104,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành"),0)`

<a id="f24-s12"></a>

## Tổng XNT (NCC GC)

- **Dòng đầu sheet:** *TỔNG NHẬP XUẤT TỒN HÀNG LỖI THEO MÃ SỰ CỐ (NCC GC + kho Dr Xanh)*
- **Quy mô:** 104 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Kiểm tra dữ liệu](#f24-s17) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF($B5="","",ROW()-4)` |  |
| B | Mã sự cố | tính | `=IF('Tổng hợp sự cố'!$B5="","",'Tổng hợp sự cố'!$B5)` |  |
| C | Mã hàng | tính | `=IF($B5="","",'Tổng hợp sự cố'!$E5)` |  |
| D | Tên hàng | tính | `=IF($B5="","",'Tổng hợp sự cố'!$G5)` |  |
| E | NCC GC | tính | `=IF($B5="","",'Tổng hợp sự cố'!$K5)` |  |
| F | Thương hiệu | tính | `=IF($B5="","",'Tổng hợp sự cố'!$F5)` |  |
| G | TỔNG > Nhóm lỗi | tính | `=IF($B5="","",'Tổng hợp sự cố'!$Q5)` |  |
| H | TỔNG > Nhập (phát sinh) | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Phát sinh"))` |  |
| I | TỔNG > Hoàn thành / Sử dụng được | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Sử dụng được"))` |  |
| J | TỔNG > Hoàn thành / Tiêu huỷ | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Tiêu huỷ"))` |  |
| K | TỔNG > Hoàn thành / Xuất chi phí | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Hoàn thành/ Xuất chi phí"))` |  |
| L | TỔNG > Tồn lỗi | tính | `=IF($B5="","",H5-I5-J5-K5)` |  |
| M | TỔNG > Nghi ngờ lỗi | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Nghi ngờ lỗi")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Nghi ngờ lỗi"))` |  |
| N | TỔNG > Chờ phương án | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ phương án")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ phương án"))` |  |
| O | TỔNG > Chờ chuyển thành hàng khác | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ chuyển thành hàng khác")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ chuyển thành hàng khác"))` |  |
| P | TỔNG > Chờ xử lý lại chính nó | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ xử lý lại chính nó")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ xử lý lại chính nó"))` |  |
| Q | TỔNG > Chờ tiêu huỷ | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ tiêu huỷ")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ tiêu huỷ"))` |  |
| R | TỔNG > Chờ đổ thu BTP | tính | `=IF($B5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,"Chờ đổ thu BTP")-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Chờ đổ thu BTP"))` |  |
| S | TỔNG > Kiểm tra: tồn - Σ trạng thái | tính | `=IF($B5="","",L5-SUM(M5:R5))` |  |
| T | TỔNG > Kiểm tra: nhập - SL sự cố | tính | `=IF($B5="","",H5-'Tổng hợp sự cố'!$N5)` |  |

Ô tính phía trên bảng (tổng, tham số):

- `H3`: `=SUM(H5:H104)`
- `I3`: `=SUM(I5:I104)`
- `J3`: `=SUM(J5:J104)`
- `K3`: `=SUM(K5:K104)`
- `L3`: `=SUM(L5:L104)`
- `M3`: `=SUM(M5:M104)`
- `N3`: `=SUM(N5:N104)`
- `O3`: `=SUM(O5:O104)`
- `P3`: `=SUM(P5:P104)`
- `Q3`: `=SUM(Q5:Q104)`
- `R3`: `=SUM(R5:R104)`
- `S3`: `=SUM(S5:S104)`
- `T3`: `=SUM(T5:T104)`

<a id="f24-s13"></a>

## BC NCC GC

- **Dòng đầu sheet:** *BÁO CÁO ĐÁNH GIÁ NCC GC*
- **Quy mô:** 40 dòng có chữ; dòng tiêu đề cột: 10.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Chi Phí Xử Lý](#f24-s9) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Sản lượng GC](#f24-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Yêu cầu ĐP XLY lại](#f24-s7) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | NCC GC | nhập |  |  |
| B | Số đơn hàng GC | tính | `=SUMIFS('Sản lượng GC'!$D$5:$D$204,'Sản lượng GC'!$C$5:$C$204,$A11,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&TuThang,'Sản lượng GC'!$B$5:$B$204,"<="&DenThang)` (+7 mẫu khác) |  |
| C | Sản lượng GC | tính | `=SUMIFS('Sản lượng GC'!$E$5:$E$204,'Sản lượng GC'!$C$5:$C$204,$A11,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&TuThang,'Sản lượng GC'!$B$5:$B$204,"<="&DenThang)` (+7 mẫu khác) |  |
| D | Số sự cố liên quan NCC | tính | `=COUNTIFS('Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+7 mẫu khác) |  |
| E | Trong đó: lỗi do NCC | tính | `=COUNTIFS('Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$T$5:$T$104,"NCC GC",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+7 mẫu khác) |  |
| F | SL sp lỗi do NCC | tính | `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$T$5:$T$104,"NCC GC",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+7 mẫu khác) |  |
| G | Tỷ lệ lỗi do NCC | tính | `=IFERROR(F11/C11,0)` (+6 mẫu khác) |  |
| H | Sự cố do NCC / 100 đơn | tính | `=IFERROR(E11/B11*100,0)` (+5 mẫu khác) | 100 |
| I | % sự cố lặp lại | tính | `=IFERROR(COUNTIFS('Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$T$5:$T$104,"NCC GC",'Tổng hợp sự cố'!$AI$5:$AI$104,"Lặp lại",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)/E11,0)` (+5 mẫu khác) |  |
| J | Ngày xử lý TB (lỗi NCC đã xong) | tính | `=IFERROR(AVERAGEIFS('Tổng hợp sự cố'!$AE$5:$AE$104,'Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$T$5:$T$104,"NCC GC",'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang),0)` (+4 mẫu khác) |  |
| K | Thiệt hại do NCC (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$K$5:$K$104,$A11,'Tổng hợp sự cố'!$T$5:$T$104,"NCC GC",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| L | Chi phí NCC chịu (đ) | tính | `=SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$F$5:$F$204,$A11,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$Q$5:$Q$204,NamBC,'Chi Phí Xử Lý'!$R$5:$R$204,">="&TuThang,'Chi Phí Xử Lý'!$R$5:$R$204,"<="&DenThang)` (+5 mẫu khác) |  |
| M | Đã thu hồi (đ) | tính | `=SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$F$5:$F$204,$A11,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$O$5:$O$204,"Hoàn thành",'Chi Phí Xử Lý'!$Q$5:$Q$204,NamBC,'Chi Phí Xử Lý'!$R$5:$R$204,">="&TuThang,'Chi Phí Xử Lý'!$R$5:$R$204,"<="&DenThang)` (+5 mẫu khác) |  |
| N | Còn phải thu (đ) | tính | `=L11-M11` (+5 mẫu khác) |  |
| O | Điểm: tỷ lệ lỗi | tính | `=MAX(0,100*(1-G11/$B$5))` (+4 mẫu khác) | 100 |
| P | Điểm: lặp lại | tính | `=100*(1-I11)` (+4 mẫu khác) | 100 |
| Q | Điểm: tốc độ XL | tính | `=MAX(0,MIN(100,100*(2-J11/$B$6)))` (+4 mẫu khác) | 100 |
| R | Điểm: thu hồi CP | tính | `=IF(L11=0,100,100*M11/L11)` (+4 mẫu khác) | 100 |
| S | TỔNG ĐIỂM | tính | `=SUMPRODUCT($B$7:$E$7,O11:R11)` |  |
| T | Xếp hạng | tính | `=RANK(S11,$S$11:$S$15)` |  |
| U | Xếp loại | tính | `=IF(S11>=85,"A",IF(S11>=70,"B",IF(S11>=55,"C","D")))` | 55, 70, 85 |
| V | Tỷ lệ thu hồi sau XL lại | tính | `=IFERROR(SUMIFS('Yêu cầu ĐP XLY lại'!$V$5:$V$104,'Yêu cầu ĐP XLY lại'!$B$5:$B$104,$A11,'Yêu cầu ĐP XLY lại'!$AA$5:$AA$104,NamBC,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,">="&TuThang,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,"<="&DenThang)/(SUMIFS('Yêu cầu ĐP XLY lại'!$V$5:$V$104,'Yêu cầu ĐP XLY lại'!$B$5:$B$104,$A11,'Yêu cầu ĐP XLY lại'!$AA$5:$AA$104,NamBC,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,">="&TuThang,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,"<="&DenThang)+SUMIFS('Yêu cầu ĐP XLY lại'!$W$5:$W$104,'Yêu cầu ĐP XLY ` |  |
| W | % XL lại đúng hạn | tính | `=IFERROR(1-(COUNTIFS('Yêu cầu ĐP XLY lại'!$B$5:$B$104,$A11,'Yêu cầu ĐP XLY lại'!$Z$5:$Z$104,"Trễ hạn",'Yêu cầu ĐP XLY lại'!$AA$5:$AA$104,NamBC,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,">="&TuThang,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,"<="&DenThang)+COUNTIFS('Yêu cầu ĐP XLY lại'!$B$5:$B$104,$A11,'Yêu cầu ĐP XLY lại'!$Z$5:$Z$104,"Quá hạn",'Yêu cầu ĐP XLY lại'!$AA$5:$AA$104,NamBC,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,">="&TuThang,'Yêu cầu ĐP XLY lại'!$AB$5:$AB$104,"<="&DenThang))/COUNTIFS('Yêu cầu ĐP XLY lại'` |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Ngày báo cáo: "&TEXT(NgayBC,"dd/mm/yyyy")&"   \|   Đổi kỳ tại sheet Danh mục (C5:C6). Số liệu giả định."`
- `F7`: `=IF(ROUND(SUM(B7:E7),4)=1,"OK = 100%","Tổng trọng số phải = 100%")`

<a id="f24-s14"></a>

## BC Nhóm lỗi

- **Dòng đầu sheet:** *BÁO CÁO NHÓM LỖI THEO TRÌNH TỰ SẢN XUẤT & PARETO*
- **Quy mô:** 56 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | TT | nhập |  |  |
| B | Nhóm lỗi | tính | `='Danh mục'!$I$13` (+5 mẫu khác) |  |
| C | Số sự cố | tính | `=COUNTIFS('Tổng hợp sự cố'!$Q$5:$Q$104,$B6,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+2 mẫu khác) |  |
| D | % sự cố | tính | `=IFERROR(C6/C$12,0)` (+2 mẫu khác) |  |
| E | SL sp sự cố | tính | `=COUNTIFS('Tổng hợp sự cố'!$O$5:$O$104,$B23,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| F | Tổng thiệt hại (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$O$5:$O$104,$B23,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| G | % thiệt hại | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$O$5:$O$104,$B23,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) | 0.8, 0.95 |
| H | Do NCC GC | tính | `=IFERROR(G23/G$41,0)` (+3 mẫu khác) |  |
| I | Do nội bộ SX | tính | `=COUNTIFS('Tổng hợp sự cố'!$O$5:$O$104,$B23,'Tổng hợp sự cố'!$AI$5:$AI$104,"Lặp lại",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+3 mẫu khác) |  |
| J | Do BP hỗ trợ | tính | `=G23+ROW()/1000000` (+2 mẫu khác) | 1000000 |
| K | Do KH / chưa XĐ | tính | `=IFERROR(MAXIFS('BC Chi tiết SC'!$AI$5:$AI$104,'BC Chi tiết SC'!$H$5:$H$104,$B23,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang),0)` (+2 mẫu khác) |  |
| L | Hướng cải tiến gợi ý | tính | `=IFERROR(MAXIFS('BC Chi tiết SC'!$AJ$5:$AJ$104,'BC Chi tiết SC'!$H$5:$H$104,$B23,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang),0)` |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Ngày báo cáo: "&TEXT(NgayBC,"dd/mm/yyyy")&"   \|   Đổi kỳ tại sheet Danh mục (C5:C6). Số liệu giả định."`

<a id="f24-s15"></a>

## BC Bộ phận

- **Dòng đầu sheet:** *BÁO CÁO BỘ PHẬN & NỘI BỘ SẢN XUẤT*
- **Quy mô:** 42 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tiến độ XLY các BP](#f24-s6) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | BP hỗ trợ | nhập |  |  |
| B | Số YC nhận | tính | `=COUNTIFS('Tổng hợp sự cố'!$T$5:$T$104,$A36,'Tổng hợp sự cố'!$Q$5:$Q$104,B$35,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+3 mẫu khác) |  |
| C | Trả đúng hạn | tính | `=COUNTIFS('Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| D | Trả trễ hạn | tính | `=IFERROR(C20/C$31,0)` (+5 mẫu khác) |  |
| E | Quá hạn chưa trả | tính | `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| F | Chưa đến hạn | tính | `=SUMIFS('Tổng hợp sự cố'!$AL$5:$AL$104,'Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+5 mẫu khác) |  |
| G | Tỷ lệ đúng hạn | tính | `=SUMIFS('Tổng hợp sự cố'!$AN$5:$AN$104,'Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+4 mẫu khác) |  |
| H | Ngày trả KQ TB | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+3 mẫu khác) |  |
| I | Ngày trễ TB (YC trễ) | tính | `=COUNTIFS('Tổng hợp sự cố'!$T$5:$T$104,$A20,'Tổng hợp sự cố'!$AI$5:$AI$104,"Lặp lại",'Tổng hợp sự cố'!$AP$5:$AP$104,NamBC,'Tổng hợp sự cố'!$AR$5:$AR$104,">="&TuThang,'Tổng hợp sự cố'!$AR$5:$AR$104,"<="&DenThang)` (+2 mẫu khác) |  |
| J | Đánh giá | tính | `=IF(C20=0,"-",INDEX($B$35:$G$35,MATCH(MAX(B36:G36),B36:G36,0)))` (+1 mẫu khác) | 0.7, 0.85 |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Ngày báo cáo: "&TEXT(NgayBC,"dd/mm/yyyy")&"   \|   Đổi kỳ tại sheet Danh mục (C5:C6). Số liệu giả định."`

<a id="f24-s16"></a>

## BC Tồn kho lỗi

- **Dòng đầu sheet:** *BÁO CÁO TỒN KHO HÀNG LỖI (tại ngày báo cáo, lũy kế tất cả sự cố chưa hoàn thành)*
- **Quy mô:** 37 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng XNT (NCC GC)](#f24-s12) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho chi tiết](#f24-s21) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Kho lỗi | nhập |  |  |
| B | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Loại kho | tính | `=SUMIFS('Tổng hợp sự cố'!$AA$5:$AA$104,'Tổng hợp sự cố'!$K$5:$K$104,$A19,'Tổng hợp sự cố'!$AF$5:$AF$104,">=0",'Tổng hợp sự cố'!$AF$5:$AF$104,"<=30")` (+10 mẫu khác) |  |
| C | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Nghi ngờ lỗi | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,C$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,C$5)` (+11 mẫu khác) |  |
| D | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chờ phương án | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,D$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,D$5)` (+12 mẫu khác) |  |
| E | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chờ chuyển thành hàng khác | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,E$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,E$5)` (+12 mẫu khác) |  |
| F | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chờ xử lý lại chính nó | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,F$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,F$5)` (+11 mẫu khác) |  |
| G | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chờ tiêu huỷ | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,G$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,G$5)` (+11 mẫu khác) |  |
| H | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chờ đổ thu BTP | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6,'Nhập xuất (NCC GC)'!$K$5:$K$604,H$5)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6,'Nhập xuất (NCC GC)'!$J$5:$J$604,H$5)` (+5 mẫu khác) |  |
| I | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Tổng tồn (SL) | tính | `=SUM(C6:H6)` (+5 mẫu khác) |  |
| J | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Giá trị tồn (đ) | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$P$5:$P$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6)-SUMIFS('Nhập xuất (NCC GC)'!$P$5:$P$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6)` (+3 mẫu khác) |  |
| K | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Tồn theo sổ kho (SL) | tính | `=SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$G$5:$G$604,$A6)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$F$5:$F$604,$A6)` (+3 mẫu khác) |  |
| L | 1. TỒN LỖI THEO KHO x TRẠNG THÁI (SL) > Chênh lệch | tính | `=K6-I6` (+2 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Ngày báo cáo: "&TEXT(NgayBC,"dd/mm/yyyy")&"   \|   Tồn kho là số lũy kế đến ngày báo cáo (không phụ thuộc kỳ chọn). Số liệu giả định."`

<a id="f24-s17"></a>

## Kiểm tra dữ liệu

- **Dòng đầu sheet:** *KIỂM TRA TÍNH TOÀN VẸN DỮ LIỆU*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Chi Phí Xử Lý](#f24-s9) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Sản lượng GC](#f24-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng XNT (NCC GC)](#f24-s12) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [QUY TRÌNH SẢN XUẤT 09.07.2026 › 9. QT QL VTBB](21-quy-trinh-san-xuat-09-07-2026.md#f21-s14) *(theo chữ chú trong sheet)* — - Đồng bộ mã công ty và mã NCC GC, thống nhất mẫu và thời hạn đối chiếu. - Nhận thông tin đối chiếu của NCC GC từ QLDL - Kiểm tra dữ liệu (D
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Nội dung kiểm tra | nhập |  |  |
| C | Số dòng lỗi | tính | `=COUNTIF('Tổng hợp sự cố'!$AC$5:$AC$104,"Chưa ghi nhận kho")` (+9 mẫu khác) |  |
| D | Kết quả | tính | `=IF(C5=0,"OK","CHECK")` |  |

<a id="f24-s18"></a>

## BC SC x Bộ phận

- **Dòng đầu sheet:** *BÁO CÁO TƯƠNG TÁC VỚI BỘ PHẬN THEO TỪNG MÃ SỰ CỐ (yêu cầu 5)*
- **Quy mô:** 105 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tiến độ XLY các BP](#f24-s6) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tiến độ XLY các BP](#f24-s6) *(theo chữ chú trong sheet)* — Số lần phải gửi yêu cầu cho từng bộ phận trên 1 đơn sự cố và số ngày bộ phận trả kết quả (trung bình). Nguồn: sheet Tiến độ XLY các BP. Hiển
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã sự cố | tính | `='BC Chi tiết SC'!$B5` |  |
| B | NCC GC | tính | `='BC Chi tiết SC'!$G5` |  |
| C | Tên pháp lý | tính | `='BC Chi tiết SC'!$E5` |  |
| D | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,D$4))` (+1 mẫu khác) |  |
| E | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,E$4))` (+1 mẫu khác) |  |
| F | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,F$4))` (+1 mẫu khác) |  |
| G | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,G$4))` (+1 mẫu khác) |  |
| H | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,H$4))` (+1 mẫu khác) |  |
| I | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,I$4))` (+1 mẫu khác) |  |
| J | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,J$4))` (+1 mẫu khác) |  |
| K | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,K$4))` (+1 mẫu khác) |  |
| L | (không tên) | tính | `=IF($A5="","",COUNTIFS('Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,L$4))` (+1 mẫu khác) |  |
| M | SỐ LẦN YÊU CẦU TỪNG BỘ PHẬN > Tổng số lần | tính | `=IF($A5="","",SUM(D5:L5))` (+1 mẫu khác) |  |
| N | (không tên) | tính | `=IF($A5="","",IF(D5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,N$4),"")))` (+1 mẫu khác) |  |
| O | (không tên) | tính | `=IF($A5="","",IF(E5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,O$4),"")))` (+1 mẫu khác) |  |
| P | (không tên) | tính | `=IF($A5="","",IF(F5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,P$4),"")))` (+1 mẫu khác) |  |
| Q | (không tên) | tính | `=IF($A5="","",IF(G5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,Q$4),"")))` (+1 mẫu khác) |  |
| R | (không tên) | tính | `=IF($A5="","",IF(H5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,R$4),"")))` (+1 mẫu khác) |  |
| S | (không tên) | tính | `=IF($A5="","",IF(I5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,S$4),"")))` (+1 mẫu khác) |  |
| T | (không tên) | tính | `=IF($A5="","",IF(J5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,T$4),"")))` (+1 mẫu khác) |  |
| U | (không tên) | tính | `=IF($A5="","",IF(K5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,U$4),"")))` (+1 mẫu khác) |  |
| V | (không tên) | tính | `=IF($A5="","",IF(L5=0,"",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5,'Tiến độ XLY các BP'!$N$5:$N$204,V$4),"")))` (+1 mẫu khác) |  |
| W | SỐ NGÀY TRẢ KẾT QUẢ TRUNG BÌNH TỪNG BỘ PHẬN > Số ngày TB (tất cả BP) | tính | `=IF($A5="","",IFERROR(AVERAGEIFS('Tiến độ XLY các BP'!$R$5:$R$204,'Tiến độ XLY các BP'!$B$5:$B$204,$A5),""))` (+1 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `D4`: `='Danh mục'!$AI$13`
- `E4`: `='Danh mục'!$AI$14`
- `F4`: `='Danh mục'!$AI$15`
- `G4`: `='Danh mục'!$AI$16`
- `H4`: `='Danh mục'!$AI$17`
- `I4`: `='Danh mục'!$AI$18`
- `J4`: `='Danh mục'!$AI$19`
- `K4`: `='Danh mục'!$AI$20`
- `L4`: `='Danh mục'!$AI$21`
- `N4`: `='Danh mục'!$AI$13`
- `O4`: `='Danh mục'!$AI$14`
- `P4`: `='Danh mục'!$AI$15`
- `Q4`: `='Danh mục'!$AI$16`
- `R4`: `='Danh mục'!$AI$17`
- `S4`: `='Danh mục'!$AI$18`
- `T4`: `='Danh mục'!$AI$19`
- `U4`: `='Danh mục'!$AI$20`
- `V4`: `='Danh mục'!$AI$21`

<a id="f24-s19"></a>

## BC Năm NCC

- **Dòng đầu sheet:** *BÁO CÁO NĂM THEO NCC GC: TỶ LỆ LỖI (THÙNG), CHỜ PHƯƠNG ÁN, TÌNH TRẠNG XỬ LÝ (yêu cầu 1, 2, 4, 6)*
- **Quy mô:** 38 dòng có chữ; dòng tiêu đề cột: 6.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Sản lượng GC](#f24-s4) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > NCC GC | tính | `='Danh mục'!$O$13` (+4 mẫu khác) |  |
| B | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > Tổng SL mua (ĐVT) | tính | `=SUMIFS('Sản lượng GC'!$E$5:$E$204,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&TuThang,'Sản lượng GC'!$B$5:$B$204,"<="&DenThang,'Sản lượng GC'!$C$5:$C$204,$A7)` (+4 mẫu khác) |  |
| C | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > Tổng SL mua (thùng) - nhập ở Sản lượng GC cột G | tính | `=SUMIFS('Sản lượng GC'!$G$5:$G$204,'Sản lượng GC'!$A$5:$A$204,NamBC,'Sản lượng GC'!$B$5:$B$204,">="&TuThang,'Sản lượng GC'!$B$5:$B$204,"<="&DenThang,'Sản lượng GC'!$C$5:$C$204,$A7)` (+5 mẫu khác) |  |
| D | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > SL thùng lỗi - tất cả sự cố liên quan | tính | `=SUMIFS('BC Chi tiết SC'!$O$5:$O$104,'BC Chi tiết SC'!$G$5:$G$104,$A7,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+5 mẫu khác) |  |
| E | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > SL thùng lỗi do NCC (BP chịu = NCC GC) | tính | `=IFERROR(D17/C17,0)` (+5 mẫu khác) |  |
| F | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > % lỗi do NCC (thùng) | tính | `=IF(C7=0,"Chưa nhập",E7/C7)` (+7 mẫu khác) |  |
| G | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > % lỗi do NCC (ĐVT) | tính | `=IFERROR(F17/B17,0)` (+7 mẫu khác) |  |
| H | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > Số sự cố liên quan NCC | tính | `=COUNTIFS('BC Chi tiết SC'!$G$5:$G$104,$A7,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+5 mẫu khác) |  |
| I | 1. TỶ LỆ % LỖI DO NCC TRONG KỲ / NCC (theo số lượn > Số sự cố do NCC | tính | `=COUNTIFS('BC Chi tiết SC'!$G$5:$G$104,$A7,'BC Chi tiết SC'!$AG$5:$AG$104,"NCC GC",'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+5 mẫu khác) |  |
| J | (không tên) | tính | `=B27-SUM(C27:I27)` (+2 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Từ "&TEXT($B$3,"dd/mm/yyyy")&" đến "&TEXT($D$3,"dd/mm/yyyy")&"   \|   Chọn Loại kỳ = Năm ở sheet Danh mục (C5) để ra báo cáo cả năm"`
- `B3`: `=DATE(NamBC,TuThang,1)`
- `D3`: `=EOMONTH(DATE(NamBC,DenThang,1),0)`

<a id="f24-s20"></a>

## BC Chi phí - Trách nhiệm

- **Dòng đầu sheet:** *BÁO CÁO ĐỐI TƯỢNG CHỊU TRÁCH NHIỆM, CHI PHÍ VÀ LOẠI LỖI (yêu cầu 3)*
- **Quy mô:** 110 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Chi Phí Xử Lý](#f24-s9) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Đối tượng chịu trách nhiệm | tính | `='Danh mục'!$AC$13` (+27 mẫu khác) | 25 |
| B | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Số đơn sự cố | tính | `=COUNTIFS('BC Chi tiết SC'!$AH$5:$AH$104,$A6,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+28 mẫu khác) |  |
| C | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > % sự cố | tính | `=IFERROR(B6/B$25,0)` (+12 mẫu khác) |  |
| D | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > SL sp sự cố (ĐVT) | tính | `=SUMIFS('BC Chi tiết SC'!$K$5:$K$104,'BC Chi tiết SC'!$AH$5:$AH$104,$A6,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+12 mẫu khác) |  |
| E | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > SL thùng sự cố | tính | `=IF($A96="","",SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$A96,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC"))` (+12 mẫu khác) |  |
| F | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Tổn thất hàng (đ) | tính | `=IF($A96="","",SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$A96,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$N$5:$N$204,'Danh mục'!$AE$13))` (+13 mẫu khác) |  |
| G | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Chi phí xử lý (đ) | tính | `=IF($A96="","",SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$A96,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$N$5:$N$204,'Danh mục'!$AE$14))` (+13 mẫu khác) |  |
| H | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Tổng thiệt hại (đ) | tính | `=IF($A96="","",SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$A96,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$N$5:$N$204,'Danh mục'!$AE$15))` (+13 mẫu khác) |  |
| I | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > % thiệt hại | tính | `=IF($A96="","",E96-SUMIFS('Chi Phí Xử Lý'!$J$5:$J$204,'Chi Phí Xử Lý'!$C$5:$C$204,$A96,'Chi Phí Xử Lý'!$L$5:$L$204,"NCC GC",'Chi Phí Xử Lý'!$O$5:$O$204,'Danh mục'!$AG$13))` (+8 mẫu khác) |  |
| J | 1. SỐ ĐƠN SỰ CỐ, SỐ LƯỢNG VÀ CHI PHÍ THEO ĐỐI TƯỢN > Số ngày xử lý TB (đã xong) | tính | `=IFERROR(AVERAGEIFS('Tổng hợp sự cố'!$AE$5:$AE$104,'BC Chi tiết SC'!$AH$5:$AH$104,$A6,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành"),0)` (+7 mẫu khác) |  |
| K | (không tên) | tính | `=COUNTIFS('BC Chi tiết SC'!$H$5:$H$104,$A72,'BC Chi tiết SC'!$AH$5:$AH$104,K$71,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+1 mẫu khác) |  |
| L | (không tên) | tính | `=COUNTIFS('BC Chi tiết SC'!$H$5:$H$104,$A72,'BC Chi tiết SC'!$AH$5:$AH$104,L$71,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+1 mẫu khác) |  |
| M | (không tên) | tính | `=COUNTIFS('BC Chi tiết SC'!$H$5:$H$104,$A72,'BC Chi tiết SC'!$AH$5:$AH$104,M$71,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+1 mẫu khác) |  |
| N | (không tên) | tính | `=O72-SUM(C72:M72)` (+1 mẫu khác) |  |
| O | (không tên) | tính | `=COUNTIFS('BC Chi tiết SC'!$H$5:$H$104,$A72,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+1 mẫu khác) |  |
| P | (không tên) | tính | `=IFERROR(AVERAGEIFS('Tổng hợp sự cố'!$AE$5:$AE$104,'BC Chi tiết SC'!$H$5:$H$104,$A72,'Tổng hợp sự cố'!$AC$5:$AC$104,"Hoàn thành",'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang),0)` (+1 mẫu khác) |  |
| Q | (không tên) | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'BC Chi tiết SC'!$H$5:$H$104,$A72,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang)` (+1 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Chi phí lấy theo năm/tháng của sự cố   \|   Chọn Loại kỳ = Năm ở sheet Danh mục (C5) để ra báo cáo cả năm"`

<a id="f24-s21"></a>

## BC Tồn kho chi tiết

- **Dòng đầu sheet:** *BÁO CÁO TỒN KHO HÀNG LỖI CHI TIẾT: HÀNG, NHÓM LỖI, SỐ LƯỢNG, NGÀY TỒN, KHO, GIÁ VỐN (yêu cầu 6)*
- **Quy mô:** 57 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › BC Tồn kho lỗi](#f24-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Nhập xuất (NCC GC)](#f24-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(theo chữ chú trong sheet)* — Ngày sản xuất lấy từ Tổng hợp sự cố (cột M). Nếu cần Date = hạn sử dụng, bổ sung cột HSD trong Tổng hợp sự cố rồi trỏ vào cột P.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | TT | tính | `=IF($U5="","",1)` (+50 mẫu khác) | 0.5, 10, 11, 12, 13, 14, 15, 16 |
| B | Mã sự cố | nhập |  |  |
| C | Mã hàng | nhập |  |  |
| D | Tên hàng | nhập |  |  |
| E | Tên pháp lý | nhập |  |  |
| F | NCC GC | nhập |  |  |
| G | Nhóm lỗi | nhập |  |  |
| H | Loại lỗi chi tiết | nhập |  |  |
| I | Kho đang giữ | tính | `=IF($U5="","",IF(SUM(V5:AB5)<=0,"",INDEX($V$4:$AB$4,MATCH(MAX(V5:AB5),V5:AB5,0))))` |  |
| J | Trạng thái chờ | tính | `=IF($U5="","",IF(SUM(AC5:AH5)<=0,"",INDEX($AC$4:$AH$4,MATCH(MAX(AC5:AH5),AC5:AH5,0))))` |  |
| K | SL tồn (ĐVT) | tính | `=SUM(K5:K54)` |  |
| L | ĐVT | nhập |  |  |
| M | SL tồn (thùng) | tính | `=SUM(M5:M54)` |  |
| N | Giá vốn / ĐVT (đ) | nhập |  |  |
| O | Giá trị tồn (đ) | tính | `=SUM(O5:O54)` |  |
| P | Ngày sản xuất | nhập |  |  |
| Q | Ngày nhập kho lỗi | tính | `=IF($U5="","",MINIFS('Nhập xuất (NCC GC)'!$A$5:$A$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,"Phát sinh"))` |  |
| R | Ngày giao dịch gần nhất | tính | `=IF($U5="","",MAXIFS('Nhập xuất (NCC GC)'!$A$5:$A$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5))` |  |
| S | Tuổi tồn (ngày) | nhập |  |  |
| T | Nhóm tuổi tồn | tính | `=IF($U5="","",IF(S5<=30,"0-30 ngày",IF(S5<=60,"31-60 ngày",IF(S5<=90,"61-90 ngày","> 90 ngày"))))` | 30, 60, 90 |
| U | Cột phụ (tự động): SL tồn theo từng kho và từng tr > Dòng (phụ) | tính | `=IFERROR(MATCH(LARGE('BC Chi tiết SC'!$AK$5:$AK$104,1),'BC Chi tiết SC'!$AK$5:$AK$104,0),"")` (+49 mẫu khác) | 10, 11, 12, 13, 14, 15, 16, 17 |
| V | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,V$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,V$4))` |  |
| W | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,W$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,W$4))` |  |
| X | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,X$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,X$4))` |  |
| Y | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,Y$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,Y$4))` |  |
| Z | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,Z$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,Z$4))` |  |
| AA | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,AA$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,AA$4))` |  |
| AB | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$G$5:$G$604,AB$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$F$5:$F$604,AB$4))` |  |
| AC | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AC$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AC$4))` |  |
| AD | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AD$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AD$4))` |  |
| AE | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AE$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AE$4))` |  |
| AF | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AF$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AF$4))` |  |
| AG | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AG$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AG$4))` |  |
| AH | (không tên) | tính | `=IF($U5="","",SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$K$5:$K$604,AH$4)-SUMIFS('Nhập xuất (NCC GC)'!$I$5:$I$604,'Nhập xuất (NCC GC)'!$B$5:$B$604,$B5,'Nhập xuất (NCC GC)'!$J$5:$J$604,AH$4))` |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Tại ngày báo cáo: "&TEXT(KyBC,"dd/mm/yyyy")&"   \|   Sắp xếp theo tuổi tồn giảm dần   \|   Chỉ gồm sự cố còn tồn lỗi > 0"`
- `V4`: `='Danh mục'!$V$13`
- `W4`: `='Danh mục'!$V$14`
- `X4`: `='Danh mục'!$V$15`
- `Y4`: `='Danh mục'!$V$16`
- `Z4`: `='Danh mục'!$V$17`
- `AA4`: `='Danh mục'!$V$18`
- `AB4`: `='Danh mục'!$V$19`
- `AC4`: `='Danh mục'!$S$14`
- `AD4`: `='Danh mục'!$S$15`
- `AE4`: `='Danh mục'!$S$16`
- `AF4`: `='Danh mục'!$S$17`
- `AG4`: `='Danh mục'!$S$18`
- `AH4`: `='Danh mục'!$S$19`

<a id="f24-s22"></a>

## BC Tần suất lỗi

- **Dòng đầu sheet:** *BÁO CÁO TẦN SUẤT LỖI THEO TÊN PHÁP LÝ, MÃ HÀNG VÀ NHÓM LỖI (yêu cầu 6)*
- **Quy mô:** 104 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › BC Chi tiết SC](#f24-s8) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Danh mục](#f24-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Mã hàng](#f24-s3) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Hạng | tính | `=IF($D26="","",1)` (+14 mẫu khác) | 10, 11, 12, 13, 14, 15 |
| B | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Tên pháp lý | nhập |  |  |
| C | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Số mã hàng liên quan | nhập |  |  |
| D | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Số sự cố | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+1 mẫu khác) |  |
| E | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > SL sp sự cố (ĐVT) | tính | `=IF($B26="","",SUMIFS('BC Chi tiết SC'!$K$5:$K$104,'BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+1 mẫu khác) |  |
| F | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Số lần lặp lại | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$AI$5:$AI$104,">1",'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+1 mẫu khác) |  |
| G | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Pháp lý | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,G$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| H | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > NL/BTP | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,H$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| I | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > VTBB | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,I$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| J | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Thành phẩm | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,J$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| K | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Vận hành ngoài SX | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,K$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| L | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Lỗi khác | tính | `=IF($B26="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$I$5:$I$104,L$25,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+2 mẫu khác) |  |
| M | 1. TẦN SUẤT LỖI THEO TÊN PHÁP LÝ (và tần suất từng > Tổng thiệt hại (đ) | tính | `=IF($B26="","",SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'BC Chi tiết SC'!$F$5:$F$104,$B26,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` (+1 mẫu khác) |  |
| O | (không tên) | tính | `=IF('Mã hàng'!$A6="","",'Mã hàng'!$A6)` |  |
| P | (không tên) | tính | `=IF(O6="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,O6,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` |  |
| Q | (không tên) | tính | `=IF(O6="","",P6+(1000-ROW())/100000)` | 1000, 100000 |
| S | (không tên) | tính | `=IF(R6="","",COUNTIFS('BC Chi tiết SC'!$E$5:$E$104,R6,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))` |  |
| T | (không tên) | tính | `=IF(R6="","",S6+(1000-ROW())/100000)` | 1000, 100000 |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Kỳ đang chọn: "&KyBC&"   \|   Top 15 theo số sự cố giảm dần   \|   Cột nhóm lỗi = số lần nhóm lỗi đó xảy ra trên tên pháp lý / mã hàng"`
- `O5`: `=IF('Mã hàng'!$A5="","",'Mã hàng'!$A5)`
- `P5`: `=IF(O5="","",COUNTIFS('BC Chi tiết SC'!$F$5:$F$104,O5,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))`
- `Q5`: `=IF(O5="","",P5+(1000-ROW())/100000)`
- `S5`: `=IF(R5="","",COUNTIFS('BC Chi tiết SC'!$E$5:$E$104,R5,'BC Chi tiết SC'!$AE$5:$AE$104,NamBC,'BC Chi tiết SC'!$AF$5:$AF$104,">="&TuThang,'BC Chi tiết SC'!$AF$5:$AF$104,"<="&DenThang))`
- `T5`: `=IF(R5="","",S5+(1000-ROW())/100000)`

<a id="f24-s23"></a>

## BC Theo tuần

- **Dòng đầu sheet:** *BÁO CÁO SỰ CỐ THEO TUẦN (năm báo cáo)*
- **Quy mô:** 57 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC SỰ CỐ SX › Tiến độ XLY các BP](#f24-s6) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC SỰ CỐ SX › Tổng hợp sự cố](#f24-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Tuần | nhập |  |  |
| B | Từ ngày | tính | `=DATE(NamBC,1,1)-WEEKDAY(DATE(NamBC,1,1),2)+1+(A5-1)*7` |  |
| C | Đến ngày | tính | `=B5+6` |  |
| D | Số sự cố | tính | `=COUNTIFS('Tổng hợp sự cố'!$C$5:$C$104,">="&B5,'Tổng hợp sự cố'!$C$5:$C$104,"<="&C5)` (+1 mẫu khác) |  |
| E | SL sp sự cố (ĐVT) | tính | `=SUMIFS('Tổng hợp sự cố'!$N$5:$N$104,'Tổng hợp sự cố'!$C$5:$C$104,">="&B5,'Tổng hợp sự cố'!$C$5:$C$104,"<="&C5)` (+1 mẫu khác) |  |
| F | Tổng thiệt hại (đ) | tính | `=SUMIFS('Tổng hợp sự cố'!$AO$5:$AO$104,'Tổng hợp sự cố'!$C$5:$C$104,">="&B5,'Tổng hợp sự cố'!$C$5:$C$104,"<="&C5)` (+1 mẫu khác) |  |
| G | Số YC gửi BP hỗ trợ | tính | `=COUNTIFS('Tiến độ XLY các BP'!$M$5:$M$204,">="&B5,'Tiến độ XLY các BP'!$M$5:$M$204,"<="&C5)` (+1 mẫu khác) |  |
| H | Trong đó trả trễ / quá hạn | tính | `=COUNTIFS('Tiến độ XLY các BP'!$M$5:$M$204,">="&B5,'Tiến độ XLY các BP'!$M$5:$M$204,"<="&C5,'Tiến độ XLY các BP'!$T$5:$T$204,"Trễ hạn")+COUNTIFS('Tiến độ XLY các BP'!$M$5:$M$204,">="&B5,'Tiến độ XLY các BP'!$M$5:$M$204,"<="&C5,'Tiến độ XLY các BP'!$T$5:$T$204,"Quá hạn chưa trả")` (+1 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Năm "&NamBC&"   \|   Tuần bắt đầu từ thứ Hai, tuần 1 là tuần chứa ngày 01/01   \|   Theo ngày: xem cột Ngày ghi nhận ở sheet BC Chi tiết SC"`

<a id="f24-s24"></a>

## Đối chiếu yêu cầu

- **Dòng đầu sheet:** *ĐỐI CHIẾU YÊU CẦU BÁO CÁO (Trang tính1) VỚI CÁC SHEET BC*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [BC SỰ CỐ SX › Mục lục](#f24-s1) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Số liệu cần thống kê (yêu cầu) | nhập |  |  |
| C | Mục tiêu | nhập |  |  |
| D | Sheet báo cáo | nhập |  |  |
| E | Vị trí | nhập |  |  |
| F | Mức đáp ứng | nhập |  |  |
| G | Ghi chú / cách đọc | ghi là tính, chưa có công thức |  |  |
