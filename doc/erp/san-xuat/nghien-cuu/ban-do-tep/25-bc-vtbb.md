# BC VTBB

Nhóm: Bản cũ chưa có bản mới. Nguồn: `cu/FORM DRIVE PHÒNG SẢN XUẤT (MỚI)/BC VTBB.xlsx`. [Về cây danh mục](README.md)

## Mục lục

- [HƯỚNG DẪN](#f25-s0)
- [DASHBOARD](#f25-s1)
- [BÁO CÁO THÁNG](#f25-s2)
- [BÁO CÁO QUÝ](#f25-s3)
- [TỔNG HỢP TÙY CHỌN](#f25-s4)
- [XNT VTBB](#f25-s5)
- [GIAO DỊCH VTBB](#f25-s6)
- [DANH MỤC VTBB](#f25-s7)
- [MIN MOQ](#f25-s8)
- [CẤU HÌNH](#f25-s9)

<a id="f25-s0"></a>

## HƯỚNG DẪN

- **Dòng đầu sheet:** *HƯỚNG DẪN SỬ DỤNG — BÁO CÁO TỰ ĐỘNG VTBB (THÁNG / QUÝ / NĂM / THEO YÊU CẦU)*
- **Quy mô:** 25 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Nhận dữ liệu từ:**
  - [BC VTBB › DANH MỤC VTBB](#f25-s7) *(theo chữ chú trong sheet)* — Nếu có mã VTBB mới: dán thêm vào cuối DANH MỤC VTBB (cột A:E, lấy từ DATA 1: Mã, Tên, ĐVT, Giá Min, Giá Max). Điền NCC VTBB (cột H) nếu muốn
- **Cấp dữ liệu cho:**
  - [BC VTBB › GIAO DỊCH VTBB](#f25-s6) *(theo chữ chú trong sheet)* — Sang GIAO DỊCH VTBB → chọn ô A2 → Dán chỉ giá trị (Paste Special → Values). Dán đè toàn bộ để lấy dữ liệu mới nhất; xoá thừa các dòng cũ nếu
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

<a id="f25-s1"></a>

## DASHBOARD

- **Dòng đầu sheet:** *DASHBOARD ĐIỀU PHỐI VẬT TƯ BAO BÌ (VTBB) — TỒN KHO, TỒN LÂU, CHI PHÍ LƯU KHO, HAO HỤT*
- **Quy mô:** 115 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC VTBB › BÁO CÁO THÁNG](#f25-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC VTBB › CẤU HÌNH](#f25-s9) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC VTBB › GIAO DỊCH VTBB](#f25-s6) *(theo chữ chú trong sheet)* — Nguồn: GIAO DỊCH VTBB (mọi nhập/xuất) + DANH MỤC VTBB + XNT VTBB. Ô vàng = ô cấu hình nhập tay. Bảng XNT và các bảng dưới đây tính theo kỳ T
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | CẤU HÌNH > Năm báo cáo (BÁO CÁO THÁNG / QUÝ) | tính | `=IF('CẤU HÌNH'!P5="","",'CẤU HÌNH'!P5)` (+3 mẫu khác) |  |
| B | (không tên) | tính | `=IF($A75="","",COUNTIFS(x_Kho,$A75))` (+28 mẫu khác) | 90, 365 |
| C | CẤU HÌNH > Đổi năm để xem báo cáo tháng/quý của năm khác | tính | `=IF($A75="","",COUNTIFS(x_Kho,$A75,x_TonTT,">0"))` (+7 mẫu khác) |  |
| D | (không tên) | tính | `=IF($A75="","",SUMIFS(x_TonTT,x_Kho,$A75))` (+8 mẫu khác) |  |
| E | (không tên) | tính | `=IF($A75="","",SUMIFS(x_GTTon,x_Kho,$A75))` (+8 mẫu khác) |  |
| F | (không tên) | tính | `=IF($A75="","",IFERROR(ROUND(AVERAGEIFS(x_SoNgay,x_Kho,$A75),0),""))` (+7 mẫu khác) |  |
| G | (không tên) | tính | `=IF($A75="","",SUMIFS(x_TonLau,x_Kho,$A75))` (+7 mẫu khác) |  |
| H | KIỂM TRA DỮ LIỆU > Số dòng giao dịch đang có | tính | `=IF($A75="","",SUMIFS(x_GTTonLau,x_Kho,$A75))` (+7 mẫu khác) |  |
| I | (không tên) | tính | `=IF($A75="","",SUMIFS(x_CPThang,x_Kho,$A75))` (+4 mẫu khác) |  |
| J | (không tên) | tính | `=IF($A43="","",IFERROR(SUMIFS(gd_GTNhapLoi,gd_Loai,$A43,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay)/SUMIFS(gd_GTNhap,gd_Loai,$A43,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay),""))` (+11 mẫu khác) | 10 |
| K | (không tên) | tính | `=IF($A43="","",IFERROR(SUMIFS(gd_GTHaoHut,gd_Loai,$A43,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay)/SUMIFS(gd_GTXuatTT,gd_Loai,$A43,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay),""))` (+1 mẫu khác) |  |
| L | (không tên) | tính | `=COUNTIF(gd_Nhom,"Chưa phân loại")` (+5 mẫu khác) |  |
| M | (không tên) | tính | `=IF($A43="","",IF(OR(K43="",L43=""),"",IF(K43>L43,"Vượt định mức","Trong định mức")))` |  |
| N | (không tên) | tính | `=IF($A43="","",IFERROR(ROUND(D43/(SUMIFS(x_GTXuat90,x_Loai,$A43)/90),0),""))` (+1 mẫu khác) | 90 |

Ô tính phía trên bảng (tổng, tham số):

- `L5`: `=COUNT(gd_Ngay)`

<a id="f25-s2"></a>

## BÁO CÁO THÁNG

- **Dòng đầu sheet:** *BÁO CÁO VTBB THEO THÁNG (T1 → T12) VÀ CẢ NĂM — THEO LOẠI VTBB, THƯƠNG HIỆU, KHO, NCC*
- **Quy mô:** 280 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC VTBB › CẤU HÌNH](#f25-s9) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [BC VTBB › DASHBOARD](#f25-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC VTBB › BÁO CÁO QUÝ](#f25-s3) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > Loại VTBB | tính | `=IF('CẤU HÌNH'!R5="","",'CẤU HÌNH'!R5)` (+16 mẫu khác) |  |
| B | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T1 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+1))` (+38 mẫu khác) | 100 |
| C | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T2 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+2))` (+38 mẫu khác) | 100 |
| D | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T3 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+3))` (+38 mẫu khác) | 100 |
| E | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T4 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+4))` (+38 mẫu khác) | 100 |
| F | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T5 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+5))` (+38 mẫu khác) | 100 |
| G | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T6 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+6))` (+38 mẫu khác) | 100 |
| H | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T7 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+7))` (+38 mẫu khác) | 100 |
| I | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T8 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+8))` (+38 mẫu khác) | 100 |
| J | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T9 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+9))` (+38 mẫu khác) | 100 |
| K | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T10 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+10))` (+38 mẫu khác) | 10, 100 |
| L | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T11 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+11))` (+38 mẫu khác) | 11, 100 |
| M | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > T12 | tính | `=IF($A232="","",SUMIFS(gd_GTNhap,gd_NCC,$A232,gd_Ky,Nam_BC*100+12))` (+38 mẫu khác) | 12, 100 |
| N | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) > Cả năm | tính | `=IF($A6="","",SUM(B6:M6))` (+22 mẫu khác) | 12, 31, 100 |
| P | Mục lục báo cáo tháng > A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × THÁNG (VNĐ) | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Năm báo cáo: "&Nam_BC&"  \|  Giá trị = SL × đơn giá trong DANH MỤC VTBB (VNĐ). Tồn cuối tháng tính đến hết ngày cuối tháng (không vượt quá Đến ngày "&TEXT(Den_Ngay,"dd/mm/yyyy")&"). Chi phí lưu kho ước tính = giá trị tồn cuối tháng × "&TEXT(Pct_LuuKho,"0.0%")&". Nhập/Xuất không gồm nhập đầu kỳ & ch`

<a id="f25-s3"></a>

## BÁO CÁO QUÝ

- **Dòng đầu sheet:** *BÁO CÁO VTBB THEO QUÝ (Q1 → Q4) VÀ CẢ NĂM — TỰ TỔNG HỢP TỪ BÁO CÁO THÁNG*
- **Quy mô:** 280 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [BC VTBB › BÁO CÁO THÁNG](#f25-s2) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Loại VTBB | tính | `=IF('BÁO CÁO THÁNG'!A6="","",'BÁO CÁO THÁNG'!A6)` (+3 mẫu khác) |  |
| B | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Q1 | tính | `=IF($A6="","",SUM('BÁO CÁO THÁNG'!B6:D6))` (+17 mẫu khác) | 100 |
| C | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Q2 | tính | `=IF($A6="","",SUM('BÁO CÁO THÁNG'!E6:G6))` (+17 mẫu khác) | 100 |
| D | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Q3 | tính | `=IF($A6="","",SUM('BÁO CÁO THÁNG'!H6:J6))` (+17 mẫu khác) | 100 |
| E | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Q4 | tính | `=IF($A6="","",SUM('BÁO CÁO THÁNG'!K6:M6))` (+17 mẫu khác) | 10, 12, 100 |
| F | A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) > Cả năm | tính | `=IF($A6="","",SUM(B6:E6))` (+17 mẫu khác) | 12, 100 |
| J | Mục lục báo cáo Quý > A1. GIÁ TRỊ NHẬP THEO LOẠI VTBB × QUÝ (VNĐ) | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A2`: `="Năm báo cáo: "&Nam_BC&" (đổi ở DASHBOARD). Nhập/xuất/chi phí = Σ các tháng trong quý; tồn = tồn cuối tháng cuối cùng có dữ liệu của quý; tỷ lệ tính lại trên tổng cả quý."`

<a id="f25-s4"></a>

## TỔNG HỢP TÙY CHỌN

- **Dòng đầu sheet:** *TỔNG HỢP THEO YÊU CẦU — CHỌN KHOẢNG NGÀY VÀ BỘ LỌC, BẢNG TỰ TÍNH*
- **Quy mô:** 59 dòng có chữ; dòng tiêu đề cột: 12.
- **Nhận dữ liệu từ:**
  - [BC VTBB › CẤU HÌNH](#f25-s9) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Loại VTBB | tính | `=IF('CẤU HÌNH'!P5="","",'CẤU HÌNH'!P5)` (+2 mẫu khác) |  |
| B | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Tồn đầu kỳ (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_dGT_TT,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,"<"&$B$4))` (+7 mẫu khác) |  |
| C | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Giá trị nhập (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_GTNhap,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,">="&$B$4,gd_Ngay,"<="&$B$5))` (+7 mẫu khác) |  |
| D | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Giá trị xuất thực tế (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_GTXuatTT,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,">="&$B$4,gd_Ngay,"<="&$B$5))` (+7 mẫu khác) |  |
| E | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Giá trị hao hụt (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_GTHaoHut,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,">="&$B$4,gd_Ngay,"<="&$B$5))` (+7 mẫu khác) |  |
| F | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Giá trị nhập lỗi (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_GTNhapLoi,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,">="&$B$4,gd_Ngay,"<="&$B$5))` (+7 mẫu khác) |  |
| G | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Tồn cuối kỳ (VNĐ) | tính | `=IF($A45="","",SUMIFS(gd_dGT_TT,gd_KhoStd,$A45,gd_Loai,$D$8,gd_THStd,$D$7,gd_Ngay,"<="&$B$5))` (+7 mẫu khác) |  |
| H | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Tỷ lệ hao hụt (%) | tính | `=IF(D13="","",IF(D13=0,"",E13/D13))` (+1 mẫu khác) |  |
| I | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > Tỷ lệ lỗi nhập (%) | tính | `=IF(C13="","",IF(C13=0,"",F13/C13))` (+1 mẫu khác) |  |
| J | I. THEO LOẠI VTBB (áp dụng lọc Kho + Thương hiệu) > CP lưu kho / tháng tại ngày chốt (VNĐ) | tính | `=IF($A13="","",G13*Pct_LuuKho)` (+3 mẫu khác) |  |

Ô tính phía trên bảng (tổng, tham số):

- `D6`: `=IF(B6="Tất cả","*",B6)`
- `D7`: `=IF(B7="Tất cả","*",B7)`
- `D8`: `=IF(B8="Tất cả","*",B8)`

<a id="f25-s5"></a>

## XNT VTBB

- **Dòng đầu sheet:** *XNT VTBB — XUẤT NHẬP TỒN THEO KHO × THƯƠNG HIỆU × MÃ (tự sinh từ GIAO DỊCH VTBB, tính theo kỳ Từ ngày → Đến ngày ở DASHBOARD)*
- **Quy mô:** 2999 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF($B5="","",ROW()-4)` |  |
| B | Dòng GD | tính | `=IFERROR(MATCH(ROW()-4,gd_Seq,0),"")` |  |
| C | Khóa | tính | `=IF($B5="","",$D5&"::"&$E5&"::"&$F5)` |  |
| D | Kho | nhập |  |  |
| E | Thương hiệu | nhập |  |  |
| F | Mã VTBB | nhập |  |  |
| G | Tên VTBB | nhập |  |  |
| H | ĐVT | nhập |  |  |
| I | Loại VTBB | nhập |  |  |
| J | Đơn giá (VNĐ) | nhập |  |  |
| K | Đầu kỳ (TT) | tính | `=IF($B5="","",SUMIFS(gd_dSL_TT,gd_Khoa,$C5,gd_Ngay,"<"&Tu_Ngay))` |  |
| L | Nhập TT trong kỳ | tính | `=IF($B5="","",SUMIFS(gd_SL,gd_Khoa,$C5,gd_NhomTon,"Thực tế",gd_Chieu,1,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay))` |  |
| M | Xuất TT trong kỳ | tính | `=IF($B5="","",SUMIFS(gd_SL,gd_Khoa,$C5,gd_NhomTon,"Thực tế",gd_Chieu,-1,gd_Ngay,">="&Tu_Ngay,gd_Ngay,"<="&Den_Ngay))` |  |
| N | Tồn TT cuối kỳ | tính | `=IF($B5="","",$K5+$L5-$M5)` |  |
| O | Tồn Tạm | tính | `=IF($B5="","",SUMIFS(gd_dSL_Tam,gd_Khoa,$C5,gd_Ngay,"<="&Den_Ngay))` |  |
| P | Tồn Lỗi | tính | `=IF($B5="","",SUMIFS(gd_dSL_Loi,gd_Khoa,$C5,gd_Ngay,"<="&Den_Ngay))` |  |
| Q | Tồn có thể SX | tính | `=IF($B5="","",$N5+$O5)` |  |
| R | Giá trị tồn (VNĐ) | tính | `=IF($B5="","",$N5*$J5)` |  |
| S | Giá trị hàng lỗi (VNĐ) | tính | `=IF($B5="","",$P5*$J5)` |  |
| T | Ngày nhập cuối | tính | `=IF($B5="","",IFERROR(ROUND(1/(1/MAXIFS(gd_Ngay,gd_Khoa,$C5,gd_Chieu,1,gd_NhomTon,"<>Lỗi",gd_Ngay,"<="&Den_Ngay)),0),""))` |  |
| U | Ngày xuất cuối | tính | `=IF($B5="","",IFERROR(ROUND(1/(1/MAXIFS(gd_Ngay,gd_Khoa,$C5,gd_Nhom,"Xuất",gd_NhomTon,"<>Lỗi",gd_Ngay,"<="&Den_Ngay)),0),""))` |  |
| V | Số ngày tồn | tính | `=IF($B5="","",IF(AND($N5>0,$T5<>""),Den_Ngay-$T5,""))` |  |
| W | Ngưỡng tồn lâu | nhập |  |  |
| X | Tồn lâu (1/0) | tính | `=IF($B5="","",IF($V5="",0,IF($V5>$W5,1,0)))` |  |
| Y | Giá trị tồn lâu (VNĐ) | tính | `=IF($B5="","",$X5*$R5)` |  |
| Z | Số ngày từ xuất cuối | tính | `=IF($B5="","",IF($U5="","",Den_Ngay-$U5))` |  |
| AA | Nhóm luân chuyển | tính | `=IF($B5="","",IF($N5<=0,"",IF($U5="","Tồn chết (chưa từng xuất)",IF($Z5<=Nhanh_Ngay,"Nhanh",IF($Z5<=Cham_Ngay,"Chậm","Tồn chết (quá hạn không xuất)")))))` |  |
| AB | Xuất TT 90 ngày (SL) | tính | `=IF($B5="","",SUMIFS(gd_SL,gd_Khoa,$C5,gd_Nhom,"Xuất",gd_NhomTon,"Thực tế",gd_Ngay,">"&(Den_Ngay-90),gd_Ngay,"<="&Den_Ngay))` | 90 |
| AC | Xuất TB/ngày | tính | `=IF($B5="","",$AB5/90)` | 90 |
| AD | Ngày đủ dùng | tính | `=IF($B5="","",IF(AND($Q5>0,$AC5>0),$Q5/$AC5,""))` |  |
| AE | Vượt nhu cầu (1/0) | tính | `=IF($B5="","",IF($AD5="",0,IF($AD5>Vuot_NC_Ngay,1,0)))` |  |
| AF | Min | tính | `=IF($B5="","",MAXIFS(mm_Min,mm_Ma,$F5,mm_Kho,$D5))` |  |
| AG | MOQ | tính | `=IF($B5="","",MAXIFS(mm_MOQ,mm_Ma,$F5,mm_Kho,$D5))` |  |
| AH | SL đang đặt | tính | `=IF($B5="","",SUMIFS(mm_DangDat,mm_Ma,$F5,mm_Kho,$D5))` |  |
| AI | Dưới Min (1/0) | tính | `=IF($B5="","",IF(AND($AF5>0,$Q5<$AF5),1,0))` |  |
| AJ | SL đề xuất đặt | tính | `=IF($B5="","",IF($AI5=1,IF($AG5>0,ROUNDUP(MAX($AF5-$Q5-$AH5,0)/$AG5,0)*$AG5,MAX($AF5-$Q5-$AH5,0)),0))` |  |
| AK | Tồn âm (1/0) | tính | `=IF($B5="","",IF($N5<0,1,0))` |  |
| AL | CP lưu kho / tháng | tính | `=IF($B5="","",MAX($R5,0)*Pct_LuuKho)` |  |
| AM | CP lưu kho lũy kế | tính | `=IF($B5="","",IF($V5="",0,MAX($R5,0)*Pct_LuuKho*$V5/30))` | 30 |
| AN | CP lũy kế – tồn lâu | tính | `=IF($B5="","",$X5*$AM5)` |  |
| AO | GT xuất TT 90 ngày | tính | `=IF($B5="","",$AB5*$J5)` |  |
| AP | Thiếu đơn giá (1/0) | tính | `=IF($B5="","",IF(AND($N5>0,$J5=0),1,0))` |  |
| AQ | Điểm xếp hạng (ẩn) | tính | `=IF($B5="","",IF($Y5>0,$Y5+ROW()/1000000,0))` | 1000000 |

<a id="f25-s6"></a>

## GIAO DỊCH VTBB

- **Dòng đầu sheet:** *Ngày GD · Sheet nguồn · Loại GD · Phân loại · Tên kho - Viết tắt · Tên thương hiệu · Mã VTBB · Tên VTBB · ĐVT · Số lượng · Kho chuẩn · Thương hiệu chuẩn · Mã chuẩn · Dòng cấu hình PL · Nhóm BC · Nhóm tồn · Chiều · Hao hụt · Dòng DM · Loại V*
- **Quy mô:** 3000 dòng có chữ; dòng tiêu đề cột: 1.
- **Nhận dữ liệu từ:**
  - [BC VTBB › HƯỚNG DẪN](#f25-s0) *(theo chữ chú trong sheet)* — Sang GIAO DỊCH VTBB → chọn ô A2 → Dán chỉ giá trị (Paste Special → Values). Dán đè toàn bộ để lấy dữ liệu mới nhất; xoá thừa các dòng cũ nếu
  - [BC VTBB › DASHBOARD](#f25-s1) *(theo chữ chú trong sheet)* — Nguồn: GIAO DỊCH VTBB (mọi nhập/xuất) + DANH MỤC VTBB + XNT VTBB. Ô vàng = ô cấu hình nhập tay. Bảng XNT và các bảng dưới đây tính theo kỳ T
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày GD | nhập |  |  |
| B | Sheet nguồn | nhập |  |  |
| C | Loại GD | nhập |  |  |
| D | Phân loại | nhập |  |  |
| E | Tên kho - Viết tắt | nhập |  |  |
| F | Tên thương hiệu | nhập |  |  |
| G | Mã VTBB | nhập |  |  |
| H | Tên VTBB | nhập |  |  |
| I | ĐVT | nhập |  |  |
| J | Số lượng | nhập |  |  |
| L | Kho chuẩn | tính | `=IF($A2="","",IF(TRIM($E2)="","(trống)",TRIM($E2)))` |  |
| M | Thương hiệu chuẩn | tính | `=IF($A2="","",IF(TRIM($F2)="","(trống)",TRIM($F2)))` |  |
| N | Mã chuẩn | tính | `=IF($A2="","",UPPER(TRIM($G2)))` |  |
| O | Dòng cấu hình PL | tính | `=IF($A2="","",IFERROR(MATCH(TRIM($D2),cfg_PL,0),0))` |  |
| P | Nhóm BC | nhập |  |  |
| Q | Nhóm tồn | nhập |  |  |
| R | Chiều | nhập |  |  |
| S | Hao hụt | nhập |  |  |
| T | Dòng DM | tính | `=IF($A2="","",IFERROR(MATCH($N2,dm_Ma,0),0))` |  |
| U | Loại VTBB | nhập |  |  |
| V | NCC VTBB | nhập |  |  |
| W | Đơn giá | nhập |  |  |
| X | SL tồn TT | tính | `=IF($A2="","",IF($Q2="Thực tế",$R2*$J2,0))` |  |
| Y | SL tồn Tạm | tính | `=IF($A2="","",IF($Q2="Tạm",$R2*$J2,0))` |  |
| Z | SL tồn Lỗi | tính | `=IF($A2="","",IF($Q2="Lỗi",$R2*$J2,0))` |  |
| AA | GT tồn TT | tính | `=IF($A2="","",$X2*$W2)` |  |
| AB | GT tồn Lỗi | tính | `=IF($A2="","",$Z2*$W2)` |  |
| AC | GT nhập | tính | `=IF($A2="","",IF($P2="Nhập",$J2*$W2,0))` |  |
| AD | GT nhập lỗi | tính | `=IF($A2="","",IF(AND($P2="Nhập",$Q2="Lỗi"),$J2*$W2,0))` |  |
| AE | GT xuất TT | tính | `=IF($A2="","",IF(AND($P2="Xuất",$Q2="Thực tế"),$J2*$W2,0))` |  |
| AF | GT hao hụt | tính | `=IF($A2="","",IF(AND($S2=1,$P2="Xuất",$Q2="Thực tế"),$J2*$W2,0))` |  |
| AG | Kỳ (yyyymm) | tính | `=IF($A2="","",YEAR($A2)*100+MONTH($A2))` | 100 |
| AH | Khóa Kho::TH::Mã | tính | `=IF($A2="","",$L2&"::"&$M2&"::"&$N2)` |  |
| AI | Số TT khóa mới | tính | `=IF($A2="","",IF(COUNTIF($AH$2:$AH2,$AH2)=1,MAX($AI$1:$AI1)+1,""))` |  |

<a id="f25-s7"></a>

## DANH MỤC VTBB

- **Dòng đầu sheet:** *Mã VTBB · Tên VTBB · ĐVT · Giá Min (VNĐ) · Giá Max (VNĐ) · Đơn giá nhập tay (ưu tiên nếu >0) · Loại VTBB (ghi đè, để trống = tự suy từ tiền tố) · NCC VTBB (nhập tay) · Loại VTBB (dùng) · Đơn giá dùng (VNĐ)*
- **Quy mô:** 3000 dòng có chữ; dòng tiêu đề cột: 1.
- **Cấp dữ liệu cho:**
  - [BC VTBB › HƯỚNG DẪN](#f25-s0) *(theo chữ chú trong sheet)* — Nếu có mã VTBB mới: dán thêm vào cuối DANH MỤC VTBB (cột A:E, lấy từ DATA 1: Mã, Tên, ĐVT, Giá Min, Giá Max). Điền NCC VTBB (cột H) nếu muốn
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã VTBB | nhập |  |  |
| B | Tên VTBB | nhập |  |  |
| C | ĐVT | nhập |  |  |
| D | Giá Min (VNĐ) | nhập |  |  |
| E | Giá Max (VNĐ) | nhập |  |  |
| F | Đơn giá nhập tay (ưu tiên nếu >0) | nhập |  |  |
| G | Loại VTBB (ghi đè, để trống = tự suy từ tiền tố) | nhập |  |  |
| H | NCC VTBB (nhập tay) | nhập |  |  |
| I | Loại VTBB (dùng) | nhập |  |  |
| J | Đơn giá dùng (VNĐ) | tính | `=IF($A2="","",IF($F2>0,$F2,IF(Gia_Mode="Giá Min",IF($D2>0,$D2,$E2),IF(Gia_Mode="Giá Max",IF($E2>0,$E2,$D2),IF(AND($D2>0,$E2>0),($D2+$E2)/2,MAX($D2,$E2))))))` |  |

<a id="f25-s8"></a>

## MIN MOQ

- **Dòng đầu sheet:** *MIN – MOQ – SL ĐANG ĐẶT THEO MÃ + KHO (nguồn: sheet THÔNG TIN khối 1; ô vàng = nhập tay)*
- **Quy mô:** 2003 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã VTBB | nhập |  |  |
| B | Tên VTBB (tự hiện) | nhập |  |  |
| C | Kho | nhập |  |  |
| D | Min (tồn an toàn) | nhập |  |  |
| E | MOQ (đặt tối thiểu) | nhập |  |  |
| F | NCC phụ trách | nhập |  |  |
| G | SL đang đặt chưa về | nhập |  |  |
| H | Ghi chú | nhập |  |  |

<a id="f25-s9"></a>

## CẤU HÌNH

- **Dòng đầu sheet:** *CẤU HÌNH DANH MỤC & QUY TẮC PHÂN LOẠI (ô vàng = nhập tay; báo cáo tự đọc từ đây)*
- **Quy mô:** 45 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [BC VTBB › DASHBOARD](#f25-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC VTBB › BÁO CÁO THÁNG](#f25-s2) *(chắc chắn)* — công thức trỏ sang sheet này
  - [BC VTBB › TỔNG HỢP TÙY CHỌN](#f25-s4) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Loại VTBB | nhập |  |  |
| B | Định mức hao hụt (%) | nhập |  |  |
| C | Ngưỡng tồn lâu riêng (ngày) | nhập |  |  |
| E | Tiền tố mã (3 ký tự đầu) | nhập |  |  |
| F | Loại VTBB | nhập |  |  |
| H | Phân loại giao dịch (gõ đúng) | nhập |  |  |
| I | Chiều (+1 nhập / −1 xuất) | nhập |  |  |
| J | Nhóm tồn (Thực tế/Tạm/Lỗi) | nhập |  |  |
| K | Nhóm báo cáo (Nhập/Xuất/Đầu kỳ/Chuyển kho) | nhập |  |  |
| L | Là hao hụt/hủy (1/0) | nhập |  |  |
| N | Thương hiệu | nhập |  |  |
| P | Kho (20 kho đầu hiển thị ở báo cáo) | nhập |  |  |
| R | NCC VTBB (24 NCC đầu hiển thị) | nhập |  |  |
| T | DS lọc: Loại | tính | `=IF(A5="","",A5)` |  |
| U | DS lọc: Thương hiệu | tính | `=IF(N5="","",N5)` |  |
| V | DS lọc: Kho | tính | `=IF(P5="","",P5)` |  |
