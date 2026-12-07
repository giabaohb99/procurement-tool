# BC ĐP THÀNH PHẨM

Nhóm: Bản cũ chưa có bản mới. Nguồn: `cu/FORM DRIVE PHÒNG SẢN XUẤT (MỚI)/BC ĐP THÀNH PHẨM.xlsx`. [Về cây danh mục](README.md)

## Mục lục

- [HƯỚNG DẪN](#f26-s0)
- [DASHBOARD](#f26-s1)
- [BÁO CÁO](#f26-s2)
- [ĐIỀU PHỐI](#f26-s3)
- [NHẬP-XUẤT TP](#f26-s4)
- [SỰ CỐ TP](#f26-s5)
- [DANH MỤC](#f26-s6)

<a id="f26-s0"></a>

## HƯỚNG DẪN

- **Dòng đầu sheet:** *HƯỚNG DẪN SỬ DỤNG — BÁO CÁO ĐIỀU PHỐI THÀNH PHẨM THEO THÁNG & TỔNG KẾT NĂM*
- **Quy mô:** 21 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [BC ĐP THÀNH PHẨM › NHẬP-XUẤT TP](#f26-s4) *(theo chữ chú trong sheet)* — Xoá các dòng VÍ DỤ, rồi dán dữ liệu thật vào ĐIỀU PHỐI (cột A→J từ dòng 5), NHẬP-XUẤT TP (từ dòng 5), SỰ CỐ TP (cột A→F từ dòng 5). Chỉ dán 
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

<a id="f26-s1"></a>

## DASHBOARD

- **Dòng đầu sheet:** *DASHBOARD TỔNG KẾT SẢN XUẤT & ĐẶT HÀNG NCC GC/TH*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 9.
- **Nhận dữ liệu từ:**
  - [BC ĐP THÀNH PHẨM › NHẬP-XUẤT TP](#f26-s4) *(theo chữ chú trong sheet)* — Nguồn: sheet ĐIỀU PHỐI, NHẬP-XUẤT TP, SỰ CỐ TP. Ô vàng nhập tay. Mọi bảng tự cập nhật.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Chỉ tiêu | nhập |  |  |
| B | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Q1 | tính | `=COUNTIFS(DP_Nam,CFG_Nam,DP_Thang,">="&1,DP_Thang,"<="&3)` (+7 mẫu khác) |  |
| C | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Q2 | tính | `=COUNTIFS(DP_Nam,CFG_Nam,DP_Thang,">="&4,DP_Thang,"<="&6)` (+7 mẫu khác) |  |
| D | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Q3 | tính | `=COUNTIFS(DP_Nam,CFG_Nam,DP_Thang,">="&7,DP_Thang,"<="&9)` (+7 mẫu khác) |  |
| E | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Q4 | tính | `=COUNTIFS(DP_Nam,CFG_Nam,DP_Thang,">="&10,DP_Thang,"<="&12)` (+7 mẫu khác) | 10, 12 |
| F | (không tên) | tính | `=COUNTIFS(DP_Nam,CFG_Nam,DP_Thang,">="&1,DP_Thang,"<="&12)` (+7 mẫu khác) | 12 |
| G | (không tên) | tính | `=COUNTIFS(DP_Nam,CFG_NamTruoc,DP_Thang,">="&1,DP_Thang,"<="&12)` (+7 mẫu khác) | 12 |
| H | KPI TỔNG KẾT NĂM — THEO QUÝ VÀ SO VỚI NĂM TRƯỚC > Chênh lệch | tính | `=IFERROR(F10-G10,"")` |  |

Ô tính phía trên bảng (tổng, tham số):

- `F9`: `="Cả năm "&CFG_Nam`
- `G9`: `="Cả năm "&CFG_NamTruoc`

<a id="f26-s2"></a>

## BÁO CÁO

- **Dòng đầu sheet:** *BÁO CÁO CHI TIẾT THEO THÁNG (T1 → T12) VÀ CẢ NĂM*
- **Quy mô:** 231 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC ĐP THÀNH PHẨM › DANH MỤC](#f26-s6) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC ĐP THÀNH PHẨM › NHẬP-XUẤT TP](#f26-s4) *(theo chữ chú trong sheet)* — 10. TỒN KHO THÀNH PHẨM CUỐI THÁNG (THÙNG) THEO KHO — tính từ sheet NHẬP-XUẤT TP
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. SỐ PO THEO NCC × THÁNG ĐẶT > NCC | tính | `='DANH MỤC'!A4&""` (+15 mẫu khác) |  |
| B | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,B$5))` (+35 mẫu khác) |  |
| C | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,C$5))` (+35 mẫu khác) |  |
| D | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,D$5))` (+35 mẫu khác) |  |
| E | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,E$5))` (+35 mẫu khác) |  |
| F | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,F$5))` (+35 mẫu khác) |  |
| G | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,G$5))` (+35 mẫu khác) |  |
| H | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,H$5))` (+35 mẫu khác) |  |
| I | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,I$5))` (+35 mẫu khác) |  |
| J | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,J$5))` (+35 mẫu khác) |  |
| K | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,K$5))` (+35 mẫu khác) |  |
| L | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,L$5))` (+35 mẫu khác) |  |
| M | (không tên) | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam,DP_Thang,M$5))` (+35 mẫu khác) |  |
| N | 1. SỐ PO THEO NCC × THÁNG ĐẶT > Cả năm | tính | `=IF($A6="","",COUNTIFS(DP_NCC,$A6,DP_Nam,CFG_Nam))` (+32 mẫu khác) | 12, 31 |
| O | (không tên) | tính | `=IF($A26="","",IFERROR(N26/N$42,""))` |  |
| R | Mục lục của báo cáo: > 1. SỐ PO THEO NCC × THÁNG ĐẶT | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Năm báo cáo: "&CFG_Nam&"  \|  Quy ước: PO, sản lượng, % gấp, % SX dư/thiếu tính theo THÁNG ĐẶT; số ngày lệch, % trễ tính theo THÁNG SX XONG."`

<a id="f26-s3"></a>

## ĐIỀU PHỐI

- **Dòng đầu sheet:** *ĐIỀU PHỐI — Dữ liệu đơn hàng NCC gia công (nhập / dán dữ liệu thật vào cột A→J, từ dòng 5)*
- **Quy mô:** 1003 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã PO | ghi là tính, chưa có công thức |  |  |
| B | NCC | nhập |  |  |
| C | BP / Thương hiệu | nhập |  |  |
| D | Ngày đặt | nhập |  |  |
| E | Ngày y/c sẵn kho NCC | nhập |  |  |
| F | Ngày NCC SX xong | nhập |  |  |
| G | SL đặt (thùng) | nhập |  |  |
| H | SL NCC thực SX (thùng) | nhập |  |  |
| I | Loại đơn (Thường/Gấp) | nhập |  |  |
| J | Nguyên nhân / ghi chú | nhập |  |  |
| K | Năm đặt | tính | `=IF(D5="","",YEAR(D5))` |  |
| L | Tháng đặt | tính | `=IF(D5="","",MONTH(D5))` |  |
| M | Năm SX xong | tính | `=IF(F5="","",YEAR(F5))` |  |
| N | Tháng SX xong | tính | `=IF(F5="","",MONTH(F5))` |  |
| O | Số ngày lệch (+trễ / −sớm) | tính | `=IF(OR(E5="",F5=""),"",F5-E5)` |  |
| P | Cờ trễ | tính | `=IF(O5="","",IF(O5>0,1,0))` |  |
| Q | Cờ gấp | tính | `=IF(A5="","",IF(I5="Gấp",1,0))` |  |
| R | Cảnh báo SX (Dư/Thiếu/Đủ) | tính | `=IF(OR(G5="",H5=""),"",IF(H5>G5*(1+CFG_DungSai),"Dư",IF(H5<G5*(1-CFG_DungSai),"Thiếu","Đủ")))` |  |
| S | Chưa hoàn thành | tính | `=IF(A5="","",IF(F5="",1,0))` |  |
| T | Kiểm tra dữ liệu | tính | `=IF(A5="","",IF(OR(B5="",C5="",D5=""),"Thiếu NCC/BP/ngày đặt","OK"))` |  |

<a id="f26-s4"></a>

## NHẬP-XUẤT TP

- **Dòng đầu sheet:** *NHẬP - XUẤT THÀNH PHẨM (mỗi dòng = 1 lần nhập hoặc xuất kho)*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [BC ĐP THÀNH PHẨM › HƯỚNG DẪN](#f26-s0) *(theo chữ chú trong sheet)* — Xoá các dòng VÍ DỤ, rồi dán dữ liệu thật vào ĐIỀU PHỐI (cột A→J từ dòng 5), NHẬP-XUẤT TP (từ dòng 5), SỰ CỐ TP (cột A→F từ dòng 5). Chỉ dán 
- **Cấp dữ liệu cho:**
  - [BC ĐP THÀNH PHẨM › DASHBOARD](#f26-s1) *(theo chữ chú trong sheet)* — Nguồn: sheet ĐIỀU PHỐI, NHẬP-XUẤT TP, SỰ CỐ TP. Ô vàng nhập tay. Mọi bảng tự cập nhật.
  - [BC ĐP THÀNH PHẨM › BÁO CÁO](#f26-s2) *(theo chữ chú trong sheet)* — 10. TỒN KHO THÀNH PHẨM CUỐI THÁNG (THÙNG) THEO KHO — tính từ sheet NHẬP-XUẤT TP
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày | nhập |  |  |
| B | Kho | nhập |  |  |
| C | Mã hàng | nhập |  |  |
| D | SL nhập (thùng) | nhập |  |  |
| E | SL xuất (thùng) | nhập |  |  |

<a id="f26-s5"></a>

## SỰ CỐ TP

- **Dòng đầu sheet:** *SỰ CỐ THÀNH PHẨM (mỗi dòng = 1 sự cố)*
- **Quy mô:** 1003 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã PO / Mã hàng | nhập |  |  |
| B | Kho | nhập |  |  |
| C | Ngày phát sinh | nhập |  |  |
| D | Ngày khắc phục | nhập |  |  |
| E | SL sự cố (thùng) | nhập |  |  |
| F | Mô tả sự cố / nguyên nhân | nhập |  |  |
| G | Năm | tính | `=IF(C5="","",YEAR(C5))` |  |
| H | Tháng | tính | `=IF(C5="","",MONTH(C5))` |  |
| I | Số ngày khắc phục | tính | `=IF(OR(C5="",D5=""),"",D5-C5)` |  |

<a id="f26-s6"></a>

## DANH MỤC

- **Dòng đầu sheet:** *DANH MỤC (nguồn cho dropdown và các dòng của báo cáo — sửa/thêm tên ở đây, báo cáo tự cập nhật)*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [BC ĐP THÀNH PHẨM › BÁO CÁO](#f26-s2) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | NCC | nhập |  |  |
| C | BP / Thương hiệu | nhập |  |  |
| E | Kho | nhập |  |  |
