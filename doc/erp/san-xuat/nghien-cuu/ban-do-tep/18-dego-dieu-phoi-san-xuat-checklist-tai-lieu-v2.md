# DEGO_Dieu_Phoi_San_Xuat_Checklist_Tai_Lieu_v2

Nhóm: Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI). Nguồn: `moi/DEGO_Dieu_Phoi_San_Xuat_Checklist_Tai_Lieu_v2.xlsx`. [Về cây danh mục](README.md)

## Mục lục

- [Checklist_Ho_So](#f18-s0)
- [1_Vi_Du_Ma_Loai](#f18-s1)
- [2_Vi_Du_Phieu_Kho](#f18-s2)
- [3_Mau_Phieu_Dinh_Muc](#f18-s3)
- [4_Bien_Ban_Ton_Kho](#f18-s4)
- [6_Danh_Sach_Kho](#f18-s5)

<a id="f18-s0"></a>

## Checklist_Ho_So

- **Dòng đầu sheet:** *DEGO • ĐIỀU PHỐI SẢN XUẤT (v2.0 · 30/11/2026) — DANH MỤC TÀI LIỆU BÀN GIAO*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | # | nhập |  |  |
| B | TÀI LIỆU | nhập |  |  |
| C | DÙNG ĐỂ | tính | `="Đã gửi: "&COUNTIF(E6:E20,"Đã gửi")&" / "&COUNTA(B6:B20)&" tài liệu"` |  |
| D | BỘ PHẬN PHỤ TRÁCH | nhập |  |  |
| E | TRẠNG THÁI | tính | `=IF(COUNTA(B6:B20)=0,0,COUNTIF(E6:E20,"Đã gửi")/COUNTA(B6:B20))` |  |
| F | ĐÃ GỬI (GHI NGÀY) | tính | `="Có ngày gửi: "&COUNT(F6:F20)` |  |
| G | TÊN FILE / LINK ĐÍNH KÈM | nhập |  |  |
| H | GHI CHÚ / VƯỚNG MẮC | nhập |  |  |

<a id="f18-s1"></a>

## 1_Vi_Du_Ma_Loai

- **Dòng đầu sheet:** *MỤC 1: VÍ DỤ MỖI LOẠI MÃ (HÀNG HÓA, CHAI, NHÃN, THÙNG, BÁN THÀNH PHẨM, NGUYÊN LIỆU)*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Nhóm phân loại | nhập |  |  |
| C | Mã vật tư / HH | nhập |  |  |
| D | Tên vật tư / Hàng hóa chuẩn | nhập |  |  |
| E | ĐVT | nhập |  |  |
| F | Quy cách / Thông số | nhập |  |  |
| G | Thương hiệu / Pháp lý | nhập |  |  |
| H | Ghi chú cách ghi thật | nhập |  |  |

<a id="f18-s2"></a>

## 2_Vi_Du_Phieu_Kho

- **Dòng đầu sheet:** *MỤC 2: VÍ DỤ DÒNG DỮ LIỆU PHIẾU NHẬP KHO & PHIẾU XUẤT KHO*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Loại phiếu | nhập |  |  |
| B | Số chứng từ | nhập |  |  |
| C | Ngày hạch toán | nhập |  |  |
| D | Kho nhập / xuất | nhập |  |  |
| E | Đối tượng / NCC / LSX | nhập |  |  |
| F | Mã hàng | nhập |  |  |
| G | Tên hàng | nhập |  |  |
| H | ĐVT | nhập |  |  |
| I | Số lượng | nhập |  |  |
| J | Đơn giá | nhập |  |  |
| K | Thành tiền | tính | `=I5*J5` |  |
| L | Ghi chú chứng từ | nhập |  |  |

<a id="f18-s3"></a>

## 3_Mau_Phieu_Dinh_Muc

- **Dòng đầu sheet:** *MỤC 3: MẪU IN PHIẾU ĐỊNH MỨC BÁN THÀNH PHẨM VÀ ĐỊNH MỨC THÀNH PHẨM*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Loại phiếu định mức | nhập |  |  |
| B | Mã công thức / SP | nhập |  |  |
| C | Tên BTP / Thành phẩm | nhập |  |  |
| D | Ngày áp dụng | nhập |  |  |
| E | STT cấu thành | nhập |  |  |
| F | Loại cấu thành | nhập |  |  |
| G | Mã vật tư / NL | nhập |  |  |
| H | Tên vật tư / NL cấu thành | nhập |  |  |
| I | ĐVT | nhập |  |  |
| J | Định mức chuẩn | nhập |  |  |
| K | % Hao hụt | nhập |  |  |
| L | Định mức gồm hao hụt | tính | `=J5*(1+K5)` |  |

<a id="f18-s4"></a>

## 4_Bien_Ban_Ton_Kho

- **Dòng đầu sheet:** *MỤC 4: MẪU BIÊN BẢN XÁC NHẬN TỒN KHO CUỐI KỲ & GIẢI TRÌNH CHÊNH LỆCH*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã vật tư / HH | nhập |  |  |
| C | Tên vật tư / Hàng hóa | nhập |  |  |
| D | ĐVT | nhập |  |  |
| E | Tồn sổ sách (MISA/Drive) | nhập |  |  |
| F | Tồn kiểm kê thực tế | nhập |  |  |
| G | Chênh lệch (Thực tế - Sổ) | tính | `=F5-E5` |  |
| H | Nguyên nhân chênh lệch / Giải trình | nhập |  |  |
| I | Phương án xử lý & Xác nhận | nhập |  |  |

<a id="f18-s5"></a>

## 6_Danh_Sach_Kho

- **Dòng đầu sheet:** *MỤC 6: DANH SÁCH KHO ĐANG DÙNG THẬT (TÊN KHO, AI GIỮ)*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã kho | nhập |  |  |
| C | Tên kho viết tắt | nhập |  |  |
| D | Tên kho đầy đủ đang dùng thật | nhập |  |  |
| E | Nhóm hàng lưu trữ | nhập |  |  |
| F | Người giữ kho / Phụ trách | nhập |  |  |
| G | Số điện thoại | nhập |  |  |
| H | Địa chỉ kho / Nhà máy | nhập |  |  |
