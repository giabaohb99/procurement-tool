# Bản sao của 3. XUẤT NHẬP TỒN NL, BTP

Nhóm: Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI). Nguồn: `moi/Bản sao của 3. XUẤT NHẬP TỒN NL, BTP.xlsx`. [Về cây danh mục](README.md)

Cả tệp: chuyển cho [2. Đầu vào nội bộ QLDL › BĐM BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s8) *(theo tệp hướng dẫn)*; chuyển cho [2. Đầu vào nội bộ QLDL › XK SX BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s17) *(theo tệp hướng dẫn)*; chuyển cho [2. Đầu vào nội bộ QLDL › Đối chiếu tồn kho BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s11) *(theo tệp hướng dẫn)*

## Mục lục

- [QUY TẮC](#f17-s0)
- [QUẢN LÝ NHÃN MÁC](#f17-s1)
- [0. Mục lục](#f17-s2)
- [Điều Phối (mới)](#f17-s3)
- [1.Data 1 (CŨ)](#f17-s4)
- [Data 1 (mới)](#f17-s5)
- [1.1 DS Và Dòng công thức BTP](#f17-s6)
- [2. Theo dõi công thức mới](#f17-s7)
- [2.1 Theo dõi test mẫu](#f17-s8)
- [3.BDM BTP](#f17-s9)
- [3.1 Tính lượng NL & giá BTP (Tạ](#f17-s10)
- [3.2 Kháo sát Giá NLBTP (mới)](#f17-s11)
- [4. DS PHỐI BTP](#f17-s12)
- [4.1 LSX BTP](#f17-s13)
- [Nháp (cá nhân)](#f17-s14)
- [5. Khảo sát NLBTP KD](#f17-s15)
- [5.1 Thông tin trả kết quả NLBTP](#f17-s16)
- [5.2 Điều phối ĐH NLBTP](#f17-s17)
- [6. Xuất kho ngoài sản xuất](#f17-s18)
- [6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19)
- [Nhập kho NLBTP](#f17-s20)
- [8. Tồn kho chi tiết SX](#f17-s21)
- [TỒN KHO MẪU 9.10](#f17-s22)
- [8.1 Tồn kho Tổng SX](#f17-s23)
- [LỊCH SỬ TỪ SỰ CỐ ](#f17-s24)
- [YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG](#f17-s25)
- [9. Tồn kho chi tiết Kinh Doanh](#f17-s26)
- [9.1 Tồn kho Tổng Kinh Doanh](#f17-s27)
- [10. DỮ LIỆU NCC](#f17-s28)
- [10.1 ĐỐI CHIẾU NCC](#f17-s29)
- [10.2 ĐỐI CHIẾU CÁC LẦN ](#f17-s30)
- [10.3 LỊCH SỬ ĐỐI CHIẾU](#f17-s31)
- [10.Sổ tổng hợp tồn kho - có giá](#f17-s32)
- [Báo cáo](#f17-s33)
- [Chi tiết báo cáo](#f17-s34)
- [Báo cáo xử lý](#f17-s35)

<a id="f17-s0"></a>

## QUY TẮC

- **Dòng đầu sheet:** *ĐỎ · ĐO*
- **Quy mô:** 53 dòng có chữ; dòng tiêu đề cột: 19.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| C | (không tên) | tính | `=9/220` (+1 mẫu khác) | 15, 220, 900 |
| E | (không tên) | tính | `=1-D110/VALUE(REGEXREPLACE(B110, "[^0-9]", ""))` (+1 mẫu khác) | 1000 |
| I | so sánh bảng 3.BĐM | nhập |  |  |
| J | 3.BDM BTP | nhập |  |  |
| K | Hàm lượng hoạt chất đăng ký > % khối lượng | nhập |  |  |
| L | Hàm lượng hoạt chất đăng ký > g/kg hoặc g/l ở (20 ± 2)°C | nhập |  |  |
| O | Mức sai lệch cho phép > % khối lượng | nhập |  |  |
| P | Mức sai lệch cho phép > Dạng | nhập |  |  |
| Q | Mức sai lệch cho phép > Sai số | nhập |  |  |

<a id="f17-s1"></a>

## QUẢN LÝ NHÃN MÁC

- **Quy mô:** 3000 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): TỔNG
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| B | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| F | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| G | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| H | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| J | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| K | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| L | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| W | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| X | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Y | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Z | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f17-s2"></a>

## 0. Mục lục

- **Dòng đầu sheet:** *0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP*
- **Quy mô:** 36 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Data 1 (mới)](#f17-s5) *(theo chữ chú trong sheet)* — Đã có "Data 1 (mới)". Kiểm tra không còn công thức lấy dữ liệu từ sheet này rồi mới ẩn/xoá.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > STT | nhập |  |  |
| B | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > TÊN QUY TRÌNH | nhập |  |  |
| C | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > GẮN LINK | nhập |  |  |
| D | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > Loại Nghiệp vụ | nhập |  |  |
| E | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > NỘI DUNG THỰC HIỆN | nhập |  |  |
| F | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > Nguồn lấy thông tin | nhập |  |  |
| G | 0. MỤC LỤC – XUẤT NHẬP TỒN NL, BTP > Note việc | nhập |  |  |

<a id="f17-s3"></a>

## Điều Phối (mới)

- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): PHỐI

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| B | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| F | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| G | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| H | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| J | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| K | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| L | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| W | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| X | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Y | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BF | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f17-s4"></a>

## 1.Data 1 (CŨ)

- **Quy mô:** 2998 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](#f17-s20) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho chi tiết SX](#f17-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8.1 Tồn kho Tổng SX](#f17-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9. Tồn kho chi tiết Kinh Doanh](#f17-s26) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9.1 Tồn kho Tổng Kinh Doanh](#f17-s27) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 1

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| B | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| G | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| H | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| J | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| K | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| L | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| W | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Y | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Z | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CT | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f17-s5"></a>

## Data 1 (mới)

- **Quy mô:** 37 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 0. Mục lục](#f17-s2) *(theo chữ chú trong sheet)* — Đã có "Data 1 (mới)". Kiểm tra không còn công thức lấy dữ liệu từ sheet này rồi mới ẩn/xoá.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): Admin
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| F | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| G | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| J | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| K | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| L | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| X | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Z | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f17-s6"></a>

## 1.1 DS Và Dòng công thức BTP

- **Dòng đầu sheet:** *DANH MỤC SẢN PHẨM VÀ DÒNG CÔNG THỨC CỦA KD VÀ NCC (BẢO MẬT)*
- **Quy mô:** 134 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | KD ĐANG ĐƯỢC HIỂU > STT | nhập |  |  |
| B | KD ĐANG ĐƯỢC HIỂU > TÊN PHÁP LÝ 1 | nhập |  |  |
| C | KD ĐANG ĐƯỢC HIỂU > TÊN PHÁP LÝ 2 | nhập |  |  |
| D | KD ĐANG ĐƯỢC HIỂU > CÔNG THỨC ÁP DỤNG KD | nhập |  |  |
| E | KD ĐANG ĐƯỢC HIỂU > Màu gốc của công thức nguyên bản | nhập |  |  |
| F | KD ĐANG ĐƯỢC HIỂU > Màu thực tế (theo dòng V của SP) | tính | `=E5` |  |
| G | KD ĐANG ĐƯỢC HIỂU > PG | nhập |  |  |
| H | KD ĐANG ĐƯỢC HIỂU > MÀU | nhập |  |  |
| I | KD ĐANG ĐƯỢC HIỂU > Phụ gia/ Pha thêm | nhập |  |  |
| J | KD ĐANG ĐƯỢC HIỂU > Mã LAB | nhập |  |  |
| K | KD ĐANG ĐƯỢC HIỂU > CÔNG THỨC ÁP DỤNG vs NCC (BẢO MẬT) | nhập |  |  |
| L | KD ĐANG ĐƯỢC HIỂU > Ghi chú | nhập |  |  |
| M | KD ĐANG ĐƯỢC HIỂU > Ngày cập nhật | nhập |  |  |

<a id="f17-s7"></a>

## 2. Theo dõi công thức mới

- **Dòng đầu sheet:** *STT · Ngày cập nhật · NCC · Tên pháp lý · Thành phần · Tiến độ xử lý · Kết quả · Công thức chốt với NCC*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Ngày cập nhật | nhập |  |  |
| C | NCC | nhập |  |  |
| D | Tên pháp lý | nhập |  |  |
| E | Thành phần | nhập |  |  |
| F | Tiến độ xử lý | nhập |  |  |
| G | Kết quả | nhập |  |  |
| H | Công thức chốt với NCC / Ngày | nhập |  |  |
| I | Mã công thức | nhập |  |  |
| J | BĐM | nhập |  |  |

<a id="f17-s8"></a>

## 2.1 Theo dõi test mẫu

- **Dòng đầu sheet:** *STT · Ngày yêu cầu · Tên mẫu · Phiếu yêu cầu (nhập/ xuất) · Thông tin mẫu · Thành phần · ĐVT · Giấy đăng ký · Kết quả test hàm lượng · Kết quả test ngoại dạng · Ghi chú*
- **Quy mô:** 52 dòng có chữ; dòng tiêu đề cột: 1.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF(B4="", "",(ROW(B4)-3))` |  |
| B | Ngày yêu cầu | nhập |  |  |
| C | Tên mẫu | nhập |  |  |
| D | Phiếu yêu cầu (nhập/ xuất) | nhập |  |  |
| E | Thông tin mẫu | nhập |  |  |
| F | Thành phần | nhập |  |  |
| G | ĐVT | nhập |  |  |
| H | Giấy đăng ký | tính | `=50` | 50 |
| I | Kết quả test hàm lượng / Ngày | nhập |  |  |
| J | Hàm lượng test | tính | `=52.1` (+1 mẫu khác) | 49.5, 52.1 |
| K | Chênh lệch (phiếu test - giấy đăng ký) | tính | `=IFERROR(J4-H4,"")` |  |
| L | Tỷ lệ chênh lệch | tính | `=IFERROR(K4/H4, "")` (+2 mẫu khác) | 100, 1000 |
| M | Sai số cho phép | nhập |  |  |
| N | Kết quả | nhập |  |  |
| O | Kết quả test ngoại dạng / Ngày | nhập |  |  |
| P | Kết quả | nhập |  |  |
| Q | Ghi chú | nhập |  |  |

<a id="f17-s9"></a>

## 3.BDM BTP

- **Dòng đầu sheet:** *pháp lý (người) · pháp lý (người) · bỏ · Chỉ được tối đa 50% của ngưỡng sai số cho phép Chi tiết trong sheet 0.QUY TRÌNH · Thu mua · Thu mua · Thu mua · Chưa có ĐVT tính BTP*
- **Quy mô:** 977 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 3.1 Tính lượng NL & giá BTP (Tạ](#f17-s10) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 4. DS PHỐI BTP](#f17-s12) *(chắc chắn)* — công thức trỏ sang sheet này
- **Liên quan (đoán):**
  - [2. Đầu vào nội bộ QLDL › BĐM BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s8) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm, ma btp, ma cong thuc lab, ma nl noi bo

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày cập nhập | nhập |  |  |
| B | TÊN BTP > Mã BDM | nhập |  |  |
| C | TÊN BTP > Mã Công thức Lab | nhập |  |  |
| D | TÊN BTP > Mã BTP | nhập |  |  |
| E | TÊN BTP > TÊN PHÁP LÝ | nhập |  |  |
| F | TÊN BTP > Dòng V | nhập |  |  |
| G | TÊN BTP > Màu | nhập |  |  |
| H | TÊN BTP > THÀNH PHẦN | nhập |  |  |
| I | TÊN BTP > Tỷ trọng của BTP sau phối | nhập |  |  |
| J | TÊN BTP > Đơn vị chuẩn bị Nguyên liệu | nhập |  |  |
| K | TÊN BTP > Ghi chú về cách tính BDM | nhập |  |  |
| L | TÊN BTP > GHI CHÚ ms (người) | nhập |  |  |
| M | CHI TIẾT BDM / 1000KG > Chi tiết thành phần (nếu nhiều thành phần thì nhiều dòng) | tính | `=IFERROR(TOCOL(SPLIT(H6, ";")))` |  |
| N | CHI TIẾT BDM / 1000KG > Tên hoạt chất | tính | `=IFERROR(LEFT(M6, FIND(" ", M6) - 1),"")` |  |
| O | CHI TIẾT BDM / 1000KG > Hàm lượng sản phẩm (%) | tính | `=12/1000` (+5 mẫu khác) | 12, 33, 50, 150, 333, 1000 |
| P | CHI TIẾT BDM / 1000KG > Hàm lượng yc sx (%) | tính | `=O20*95%` (+3 mẫu khác) | 7.5, 33, 95, 100, 150, 1000 |
| Q | CHI TIẾT BDM / 1000KG > % HL YCSX/ HL SP | tính | `=P6/O6` |  |
| R | CHI TIẾT BDM / 1000KG > Sai số phối chế cho phép | nhập |  |  |
| S | CHI TIẾT BDM / 1000KG > So sách với khung sai số hàm lượng cho phép của nhà nước | tính | `=(IF((Q6-(100%-R6))>0,"Trong khung cho phép","Sai số vượt quy định"))` | 100 |
| T | CHI TIẾT BDM / 1000KG > Mã NL Nội bộ | nhập |  |  |
| U | CHI TIẾT BDM / 1000KG > Tên NL | nhập |  |  |
| V | CHI TIẾT BDM / 1000KG > Hàm lượng trên nhãn NL | nhập |  |  |
| W | CHI TIẾT BDM / 1000KG > Hàm lượng thực tế NL | tính | `=IFERROR(VALUE(REGEXEXTRACT(U24, "\d+"))/100)` | 100 |
| X | CHI TIẾT BDM / 1000KG > Lượng NL(kg) / 1.000 kg | tính | `=if(I6="",P6*1000/W6,I6*P6*1000/W6)` (+1 mẫu khác) | 1000 |
| Y | CHI TIẾT BDM / 1000KG > Người duyệt | nhập |  |  |
| Z | CHI TIẾT BDM / 1000KG > Ngày duyệt | nhập |  |  |
| AA | CHI TIẾT BDM / 1000KG > Chạy công thức tô màu | tính | `=COUNTIF($B$6:$B6,$B6)` |  |

Ô tính phía trên bảng (tổng, tham số):

- `O1`: `=3.6%/(3000/3048)`
- `V1`: `=0.072*15%`

<a id="f17-s10"></a>

## 3.1 Tính lượng NL & giá BTP (Tạ

- **Dòng đầu sheet:** *Nhập · Tự động · Nhập · Nhập · Nhập · Nhập · Tự động · Nhập · Tự động · Nhập · Tự động*
- **Quy mô:** 818 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 3.BDM BTP](#f17-s9) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập | nhập |  |  |
| C | Sheet: 3.BDM BTP + Danh mục BTP NCC | nhập |  |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` (+48 mẫu khác) |  |
| E | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Chạy auto | tính | `="COMPUTED_VALUE"` (+48 mẫu khác) |  |
| F | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Chạy auto | tính | `="COMPUTED_VALUE"` (+48 mẫu khác) |  |
| G | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Chạy auto | tính | `="COMPUTED_VALUE"` (+48 mẫu khác) |  |
| H | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Chạy auto | tính | `="COMPUTED_VALUE"` (+48 mẫu khác) |  |
| I | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập tay | nhập |  |  |
| J | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập tay | tính | `="COMPUTED_VALUE"` (+24 mẫu khác) |  |
| K | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | tính | `="COMPUTED_VALUE"` (+27 mẫu khác) |  |
| L | Nhập bảnh định mức đến đâu, kéo công thức đến đó > GIÁ BTP NL=HL sp*HL Tech/Giá NL | tính | `="COMPUTED_VALUE"` (+30 mẫu khác) |  |
| M | (không tên) | tính | `=(H68*I68)/L68` (+55 mẫu khác) | 1000 |
| N | (không tên) | tính | `=M7*I7/1000` | 1000 |
| O | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| P | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| Q | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| R | (không tên) | tính | `=H43*O43/L43` (+2 mẫu khác) |  |
| S | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| T | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Kiểm tra kĩ lại | tính | `=R7+S7` (+2 mẫu khác) |  |
| U | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| V | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| W | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |
| X | Nhập bảnh định mức đến đâu, kéo công thức đến đó > Nhập | nhập |  |  |

<a id="f17-s11"></a>

## 3.2 Kháo sát Giá NLBTP (mới)

- **Quy mô:** 84 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): tính1

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| B | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| F | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| G | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| H | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| J | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| K | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| L | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f17-s12"></a>

## 4. DS PHỐI BTP

- **Dòng đầu sheet:** *DANH SÁCH YÊU CẦU PHỐI BTP · BĐM đến đâu kéo công thức đến đó*
- **Quy mô:** 130 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 3.BDM BTP](#f17-s9) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 4.1 LSX BTP](#f17-s13) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Thông tin chung > STT | tính | `=IF(B6="", "",(ROW(B6)-3))` |  |
| B | Thông tin chung > Mã lệnh phối NCC GC | nhập |  |  |
| C | Thông tin chung > Mã lệnh phối (nội bộ) | nhập |  |  |
| D | Thông tin chung > Ngày yêu cầu | nhập |  |  |
| E | Thông tin chung > Người yêu cầu | nhập |  |  |
| F | Thông tin chung > NCC | nhập |  |  |
| G | Thông tin chung > Mã BĐM | nhập |  |  |
| H | Thông tin chung > BTP cần phối | nhập |  |  |
| I | Thông tin chung > Dòng V sản xuất | nhập |  |  |
| J | Thông tin chung > Dòng V kinh doanh | nhập |  |  |
| K | Thông tin chung > Màu | nhập |  |  |
| L | Thông tin chung > Mã nguyên liệu | tính | `="COMPUTED_VALUE"` (+2 mẫu khác) |  |
| M | Thông tin chung > Tên nguyên liệu | tính | `="COMPUTED_VALUE"` (+8 mẫu khác) |  |
| N | Thông tin chung > Lượng NL/BTP cần phối 1000L BTP (Lít/Kg) | tính | `="COMPUTED_VALUE"` (+5 mẫu khác) |  |
| O | Lượng NL/BTP sử dụng > Lượng NL/BTP cần | tính | `=N6*R6/1000` | 1000 |
| P | Lượng NL/BTP sử dụng > Lượng NL/BTP thực xuất | tính | `=O7` |  |
| Q | Lượng NL/BTP sử dụng > Chênh lệch NL/BTP | tính | `=O6-P6` |  |
| R | Lượng phối BTP > Số lượng BTP Cần phối | nhập |  |  |
| S | Lượng phối BTP > Lượng BTP thực phối được | nhập |  |  |
| T | Lượng phối BTP > Chênh lệch | tính | `=R6-S6` |  |
| U | Lượng phối BTP > Tiến độ | nhập |  |  |
| V | Lượng phối BTP > Ghi chú | nhập |  |  |
| W | Lượng phối BTP > Đơn vị nhận hóa đơn phối trộn | nhập |  |  |

<a id="f17-s13"></a>

## 4.1 LSX BTP

- **Dòng đầu sheet:** *Đơn vị: · CÔNG TY TNHH SẢN XUẤT VÀ XUẤT NHẬP KHẨU HÓA CHẤT NÔNG NGHIỆP DEGO*
- **Quy mô:** 25 dòng có chữ; dòng tiêu đề cột: 11.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 4. DS PHỐI BTP](#f17-s12) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Lý do xuất: > STT | nhập |  |  |
| B | Sản xuất > Mã NL/BTP | tính | `=IFERROR(FILTER('4. DS PHỐI BTP'!$H$8:$H999, '4. DS PHỐI BTP'!$A$8:$A999 = D3))` |  |
| C | Sản xuất > Tên NL/BTP | tính | `=IFERROR(FILTER('4. DS PHỐI BTP'!$G$8:$G999, '4. DS PHỐI BTP'!$A$8:$A999 = D3))` |  |
| E | Sản xuất > Đơn vị tính | tính | `=if(B19="","","Cái")` |  |
| F | Sản xuất > Số lượng theo định mức | tính | `=IFERROR(FILTER('4. DS PHỐI BTP'!$O$8:$O999, '4. DS PHỐI BTP'!$A$8:$A999 = D3))` (+1 mẫu khác) |  |
| G | Sản xuất > Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `B6`: `=VLOOKUP(D3, '4. DS PHỐI BTP'!A8:AC25, 24, 0)`
- `B7`: `=VLOOKUP(D3, '4. DS PHỐI BTP'!A8:AC25, 4, 0)`
- `B8`: `=VLOOKUP(D3, '4. DS PHỐI BTP'!A7:AC25, 5, 0)`
- `G8`: `=VLOOKUP(D2, '4. DS PHỐI BTP'!A7:AC25, 8, 0)`
- `G9`: `=VLOOKUP(D3, '4. DS PHỐI BTP'!A8:AC25, 8, 0)`

<a id="f17-s14"></a>

## Nháp (cá nhân)

- **Dòng đầu sheet:** *Nếu có dự trù hàng TP --> SX phân tách theo BĐM trả KQ ---> KD đề nghị mua*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 11.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| C | Yêu cầu mua > NL BTP | nhập |  |  |
| D | Trường hợp > Yêu cầu mua NL - có thể phối được nhiều tên pháp lý khác nhau | nhập |  |  |
| E | Trường hợp > Tên pháp lý bên mình | nhập |  |  |
| F | KD phải cung cấp > Tên pháp lý x sản lượng BTP | nhập |  |  |
| G | Pháp lý duyệt > Chưa rõ | nhập |  |  |

<a id="f17-s15"></a>

## 5. Khảo sát NLBTP KD

- **Dòng đầu sheet:** *Sheet Phiếu yeu cầu KHẢO SÁT dùng chung VTBB/NL/BTP*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Thương hiệu | nhập |  |  |
| E | Phân loại | nhập |  |  |
| F | NCC nhập kho | nhập |  |  |
| G | Nếu chưa có mã thì để trống > Mã | nhập |  |  |
| H | Nếu chưa có mã thì để trống > Tên | nhập |  |  |
| I | Nếu chưa có mã thì để trống > Dòng V/ Thông số kỹ thuật | nhập |  |  |
| J | Nếu chưa có mã thì để trống > Dạng, màu | nhập |  |  |
| K | Nếu chưa có mã thì để trống > DVT | nhập |  |  |
| L | Nếu chưa có mã thì để trống > Số lượng cần khảo sát | nhập |  |  |
| M | Nếu chưa có mã thì để trống > Giá đề xuất (vnd) / DVT | nhập |  |  |
| N | Nếu chưa có mã thì để trống > Ngày cần báo giá (nếu có) | nhập |  |  |
| O | Nếu chưa có mã thì để trống > Thông tin cần để trao đổi với NCC / Ngày cần hàng | nhập |  |  |
| P | Nếu chưa có mã thì để trống > Thời gian dự kiến sử dụng (tháng) | nhập |  |  |
| Q | Có thể bỏ (hỏi lại QLDL) > QC thùng | nhập |  |  |
| R | Có thể bỏ (hỏi lại QLDL) > QC hộp | nhập |  |  |
| T | Có thể bỏ (hỏi lại QLDL) > QC Chai/túi | nhập |  |  |
| U | Có thể bỏ (hỏi lại QLDL) > Yêu cầu khác (nếu có) | nhập |  |  |
| V | Có thể bỏ (hỏi lại QLDL) > Hình ảnh (đối với VTBB) | nhập |  |  |
| W | Chạy từ sheet trả KQ > Tiến độ chung | lấy từ nơi khác |  |  |

<a id="f17-s16"></a>

## 5.1 Thông tin trả kết quả NLBTP

- **Dòng đầu sheet:** *Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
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

<a id="f17-s17"></a>

## 5.2 Điều phối ĐH NLBTP

- **Dòng đầu sheet:** *1. YÊU CẦU MUA NL, BTP · Thời gian: - cung cấp cho KD thời gian quy định có hàng. + Phối BTP + Mua NL/BTP · 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD*
- **Quy mô:** 13 dòng có chữ; dòng tiêu đề cột: 3.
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

<a id="f17-s18"></a>

## 6. Xuất kho ngoài sản xuất

- **Dòng đầu sheet:** *BTPM: NCC BTPR: Dego · Chỉ chạy khi là mã BTP*
- **Quy mô:** 999 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 4. DS PHỐI BTP](#f17-s12) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho chi tiết SX](#f17-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8.1 Tồn kho Tổng SX](#f17-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9. Tồn kho chi tiết Kinh Doanh](#f17-s26) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9.1 Tồn kho Tổng Kinh Doanh](#f17-s27) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Số phiếu yêu cầu | nhập |  |  |
| C | Nhập > Ngày xuất | nhập |  |  |
| D | Click > Phân loại | nhập |  |  |
| E | Click > Tên kho - Viết tắt | nhập |  |  |
| F | Công thức > Mã Kho xuất | tính | `=IFERROR(VLOOKUP($E6,'1.Data 1 (CŨ)'!$A$4:$C$50,2,0),"")` (+1 mẫu khác) |  |
| G | Nhập > Tên thương hiệu | nhập |  |  |
| H | Nhập > Mã lệnh phối | nhập |  |  |
| I | Nhập > Mã NL/BTP Nội Bộ | tính | `="COMPUTED_VALUE"` (+5 mẫu khác) |  |
| J | Công thức > Tên NL/BTP đã chuyển đổi | nhập |  |  |
| K | Công thức > Dòng V sản xuất | nhập |  |  |
| L | Công thức > Dòng V kinh doanh | nhập |  |  |
| M | Công thức > Màu | nhập |  |  |
| N | Nhập > KQ test lab (Nếu có) | nhập |  |  |
| O | Nhập > ĐVT | nhập |  |  |
| P | Nhập > Lượng xuất (Kg/Lit) | tính | `="COMPUTED_VALUE"` (+5 mẫu khác) |  |
| Q | Nhập > Lượng xuất gram/ml | tính | `=P5*1000` | 1000 |
| R | Nhập > Giá NL/BTP | nhập |  |  |
| S | Nhập > Thành tiền | tính | `=P5*R5` |  |
| T | Nhập > Mã yêu cầu dự trù KD | nhập |  |  |
| U | Nhập > Số lô NL/BTP | nhập |  |  |
| V | Nhập > Ngày sản xuất | nhập |  |  |
| W | Nhập > Hạn sử dụng | nhập |  |  |
| X | Nhập > Số CAS NL/BTP | nhập |  |  |
| Y | Nhập > Trạng Thái chứng từ | nhập |  |  |
| Z | (bỏ) > Trạng thái | nhập |  |  |
| AA | (bỏ) > Ghi chú | nhập |  |  |
| AB | (bỏ) > Nhân sự Yêu cầu | nhập |  |  |
| AC | Làm phiếu gửi NCC > Nhân sự làm việc với NCC | nhập |  |  |
| AD | Làm phiếu gửi NCC > Lý do xuất/ nhập (Gửi NCC) | nhập |  |  |
| AE | Làm phiếu gửi NCC > Tài xế | nhập |  |  |
| AF | Làm phiếu gửi NCC > Số xe | nhập |  |  |
| AG | Làm phiếu gửi NCC > Đơn vị làm việc với NCC | nhập |  |  |
| AH | Làm phiếu gửi NCC > Ghi chú trên phiếu gửi NCC | nhập |  |  |
| AI | Làm phiếu gửi NCC > Hình ảnh chứng từ | nhập |  |  |

<a id="f17-s19"></a>

## 6.1 Xuất kho Theo ĐH Thành Phẩm

- **Dòng đầu sheet:** *Huỷ Xuất Chưa đủ BTP để xuất kho · Các sp tô màu chú ý có đóng tối ưu thể tích · Đơn hàng HỦY đổi sang số lượng = 0 · Bỏ*
- **Quy mô:** 836 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › QUẢN LÝ NHÃN MÁC](#f17-s1) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho chi tiết SX](#f17-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8.1 Tồn kho Tổng SX](#f17-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9. Tồn kho chi tiết Kinh Doanh](#f17-s26) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9.1 Tồn kho Tổng Kinh Doanh](#f17-s27) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): REF, TP HOÀN THÀNH
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| P | (không tên) | tính | `=N6+1` |  |
| R | TC SL Gửi NCC (chai/gói) > Quy cách (chai/túi) | tính | `=IFERROR(VLOOKUP(H6,'QUẢN LÝ NHÃN MÁC'!$A$3:$S836,12,0),"")` (+3 mẫu khác) | 12 |
| S | TC SL Gửi NCC (chai/gói) > DVT BTP | tính | `=IFERROR(TRIM(REGEXREPLACE(R6, "[0-9]", "")))` |  |
| T | TC SL Gửi NCC (chai/gói) > Quy cách quy đổi | tính | `=IFERROR(VALUE(REGEXREPLACE(R6, "[^0-9]", "")))` |  |
| U | TC SL Gửi NCC (chai/gói) > QUY CÁCH THÙNG | nhập |  |  |
| V | TC SL Gửi NCC (chai/gói) > Tổng số lượng BTP theo DVT | tính | `=T8*if(P8="",N8,P8)` (+1 mẫu khác) |  |
| W | TC SL Gửi NCC (chai/gói) > Tỷ trọng | nhập |  |  |
| X | TC SL Gửi NCC (chai/gói) > Tổng số lượng Dựa trên đơn hàng KG/LIT | tính | `=IF(S6="L",V6,IF(S6="Kg",V6,V6/1000))*W6` | 1000 |
| AA | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AB | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Ngày đủ NL/BTP Thuế | nhập |  |  |
| AC | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Ngày duyệt | nhập |  |  |
| AD | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Trạng thái duyệt | nhập |  |  |
| AE | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AF | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Mã BDM NL/BTP THUẾ | nhập |  |  |
| AG | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > Ngày sản xuất BTP | nhập |  |  |
| AH | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > CÔNG THỨC | nhập |  |  |
| AI | DUYỆT ĐƠN HÀNG ĐIỀU PHỐI > MÀU BTP | nhập |  |  |
| AJ | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| AK | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| AL | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| AM | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| AN | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| AO | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| AQ | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > TC SL Gửi NCC (chai/gói) | nhập |  |  |
| AR | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > TC SL NCC thực sản xuất (chai/gói) | nhập |  |  |
| AS | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > TC SL xuất HĐ NCC (chai/gói) | nhập |  |  |
| AT | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > TC SL đã nhận về (chai/gói) | nhập |  |  |
| AU | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > SL còn lại chưa sản xuất (chai/gói) | nhập |  |  |
| AV | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > SL đã NHẬN HĐ chưa nhận về (chai/gói) | nhập |  |  |
| AW | THÔNG TIN SỐ LƯỢNG (Theo drive Điều phối) > Cảnh báo | tính | `=IF(AU6<0,"CHƯA SX HẾT",IF(AU6=0,"SX ĐỦ ĐH","SX VƯỢT ĐH"))` |  |
| AY | Số lượng thực tế trừ hoàn thành > Quy cách thực tế (ml/gram) | nhập |  |  |
| AZ | Số lượng thực tế trừ hoàn thành > Tổng SL TP sẵn kho tại NCC (26+28+30) | tính | `=AR6+AT6+AV6` |  |
| BA | Số lượng thực tế trừ hoàn thành > Tổng số lượng thực tế KG/LIT (32,37,18) | tính | `=IF(S6="L",AZ6,IF(S6="Kg",AZ6,AZ6/1000))*IF(AY6="",T6,AY6)` | 1000 |
| BB | Tổng lượng xuất tạm > Tổng lượng TP chưa được SX | tính | `=P6-AZ6` |  |
| BC | Tổng lượng xuất tạm > Tổng số lượng thực tế KG/LIT (32,37,18) | tính | `=IF(S6="L",BB6,IF(S6="Kg",BB6,BB6/1000))*IF(AY6="",T6,AY6)` | 1000 |
| BE | Số lượng thực tế trừ hoàn thành > Quy cách thực tế (ml/gram) | nhập |  |  |
| BF | Số lượng thực tế trừ hoàn thành > Tổng SL TP sẵn kho tại NCC (26+28+30) | tính | `=AR6+AT6+AV6` |  |
| BG | Số lượng thực tế trừ hoàn thành > Tổng số lượng thực tế KG/LIT (32,37,18) | tính | `=IF(S6="L",BF6,IF(S6="Kg",BF6,BF6/1000))*IF(BE6="",T6,BE6)` | 1000 |
| BH | Tổng lượng xuất tạm > Tổng lượng TP chưa được SX | tính | `=P6-BF6` |  |
| BI | Tổng lượng xuất tạm > Tổng số lượng thực tế KG/LIT (32,37,18) | tính | `=IF(S6="L",BH6,IF(S6="Kg",BH6,BH6/1000))*IF(BE6="",T6,BE6)` | 1000 |
| BK | Tổng lượng xuất tạm > Ngày sẵn kho NCC | tính | `=IFERROR(INDEX('TP HOÀN THÀNH'!$AE$4:$AE836, MATCH(J6, 'TP HOÀN THÀNH'!$C$4:$C836, 0)),"")` |  |
| BL | Tổng lượng xuất tạm > Trạng thái đơn | nhập |  |  |
| BN | Tổng lượng xuất tạm > GHI CHÚ | nhập |  |  |
| BO | Tổng lượng xuất tạm > Ghi chú 2 | nhập |  |  |
| BP | Tổng lượng xuất tạm > Ngày xuất NL/BTP | nhập |  |  |
| BQ | Tổng lượng xuất tạm > Phân loại | tính | `=B6` |  |
| BR | Tổng lượng xuất tạm > Giá NL/BTP | nhập |  |  |
| BS | Tổng lượng xuất tạm > Thành tiền | nhập |  |  |
| BT | Tổng lượng xuất tạm > Tên kho - Viết tắt | tính | `=C6` |  |
| BU | Tổng lượng xuất tạm > Mã Kho nhập | tính | `=IFERROR(VLOOKUP(BT6,'1.Data 1 (CŨ)'!$A$4:$C$50,2,0),"")` |  |
| BV | Tổng lượng xuất tạm > Thương hiệu | tính | `=G6` |  |
| BW | Tổng lượng xuất tạm > Mã NL/BTP Nội Bộ | tính | `=#REF!` |  |
| BX | Tổng lượng xuất tạm > Mã đơn đặt hàng | tính | `=D6` |  |
| BZ | Tổng lượng xuất tạm > Quy cách nội bộ (ml/gram) | nhập |  |  |

<a id="f17-s20"></a>

## Nhập kho NLBTP

- **Dòng đầu sheet:** *Thay đổi qua danh mục · Mã lấy QLDL · Mới*
- **Quy mô:** 989 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8. Tồn kho chi tiết SX](#f17-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 8.1 Tồn kho Tổng SX](#f17-s23) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9. Tồn kho chi tiết Kinh Doanh](#f17-s26) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 9.1 Tồn kho Tổng Kinh Doanh](#f17-s27) *(chắc chắn)* — công thức trỏ sang sheet này
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho NLBTP](02-1-dau-vao-gia-von.md#f02-s20) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Giá Nhập kho NLBTP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s8) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
  - [2. Đầu vào nội bộ QLDL › Nhập kho NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s9) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kho nhap, ma nl btp noi bo, ma so yeu cau, so lo nl btp, so phieu yeu cau
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập > STT | nhập |  |  |
| B | Nhập > Số phiếu yêu cầu | nhập |  |  |
| C | Nhập > Ngày Nhâp | nhập |  |  |
| D | Click > Phân loại | nhập |  |  |
| E | Click > Tên kho - Viết tắt | nhập |  |  |
| F | Công thức > Mã Kho nhập | tính | `=IFERROR(VLOOKUP($E6,'1.Data 1 (CŨ)'!$A$4:$C$50,2,0),"")` |  |
| G | Click > Tên thương hiệu | nhập |  |  |
| H | Nhập > Mã NL/BTP Nội Bộ | nhập |  |  |
| I | Công thức > Tên NL/BTP đã chuyển đổi Tên pháp lý | tính | `=IFERROR(VLOOKUP(H173,'1.Data 1 (CŨ)'!$AA$4:$AG$500,3,0),"")` |  |
| J | Công thức > Dòng V sản xuất | tính | `=IFERROR(VLOOKUP(H293,'1.Data 1 (CŨ)'!$AA$4:$AG$500,5,0),"")` |  |
| K | Công thức > Dòng V kinh doanh | nhập |  |  |
| L | Công thức > Màu | tính | `=IFERROR(VLOOKUP(H293,'1.Data 1 (CŨ)'!$AA$4:$AG$500,6,0),"")` |  |
| M | Click > LAB TEST | nhập |  |  |
| O | Click > Hàm lượng thực tế | nhập |  |  |
| P | Click > ĐVT | nhập |  |  |
| Q | Click > Lượng nhập | tính | `=30+400*0.05` (+9 mẫu khác) | 0.05, 0.24, 0.48, 0.975, 7.4, 18, 30, 39 |
| R | Giá vốn sản xuất > Giá NL/BTP | nhập |  |  |
| S | Giá vốn sản xuất > Thành tiền | tính | `=Q6*R6` |  |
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

Ô tính phía trên bảng (tổng, tham số):

- `X1`: `=1121-180`

<a id="f17-s21"></a>

## 8. Tồn kho chi tiết SX

- **Dòng đầu sheet:** *Dữ liệu tồn kho là dữ liệu nội bộ · Tồn thực tế: được sử dụng và chưa được sử dụng Tồn trừ các đơn chưa sản xuất: được sử dụng và chưa được sử dụng · kiểm tra lại thông tin lượng tối thiểu cần thông báo cho KD · 🟢 > 500: An toàn. 🟡 200–500:*
- **Quy mô:** 127 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](#f17-s20) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Mã Kho nhập | tính | `=VLOOKUP(C7, '1.Data 1 (CŨ)'!$A$4:$B$40, 2, FALSE)` |  |
| C | THÔNG TIN CHUNG > Tên kho - Viết tắt | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) | 6.1, 15 |
| D | THÔNG TIN CHUNG > Thương hiệu | tính | `="COMPUTED_VALUE"` |  |
| E | THÔNG TIN CHUNG > Mã NL/BTP Nội Bộ | tính | `="COMPUTED_VALUE"` |  |
| F | THÔNG TIN CHUNG > Tên NL/BTP đã chuyển đổi | nhập |  |  |
| G | THÔNG TIN CHUNG > Dòng V sản xuất | nhập |  |  |
| H | THÔNG TIN CHUNG > Màu | nhập |  |  |
| I | THÔNG TIN CHUNG > ĐVT | tính | `=VLOOKUP(E108,'Nhập kho NLBTP'!H101:P128,8,0)` (+20 mẫu khác) |  |
| J | THÔNG TIN CHI TIẾT NL/BTP > Ngày Nhập | nhập |  |  |
| K | THÔNG TIN CHI TIẾT NL/BTP > Phân loại nhập kho | nhập |  |  |
| L | THÔNG TIN CHI TIẾT NL/BTP > Số lô NL/BTP | nhập |  |  |
| M | THÔNG TIN CHI TIẾT NL/BTP > Ngày sản xuất | nhập |  |  |
| N | THÔNG TIN CHI TIẾT NL/BTP > Hạn sử dụng | nhập |  |  |
| P | THÔNG TIN XUẤT NHẬP TỒN > Nhập Kho | nhập |  |  |
| Q | THÔNG TIN XUẤT NHẬP TỒN > Xuất Kho | nhập |  |  |
| R | THÔNG TIN XUẤT NHẬP TỒN > Tồn Kho | nhập |  |  |
| S | THÔNG TIN XUẤT NHẬP TỒN > Đơn giá | nhập |  |  |
| T | THÔNG TIN XUẤT NHẬP TỒN > Giá Trị Tồn | nhập |  |  |
| V | THÔNG TIN KHÁC > Trạng thái | nhập |  |  |
| W | THÔNG TIN KHÁC > đơn hàng đang treo đơn | nhập |  |  |
| X | THÔNG TIN KHÁC > Tổng số lượng đang treo (Kg/lit) | nhập |  |  |
| Y | THÔNG TIN KHÁC > Ngày xuất cuối | nhập |  |  |
| Z | THÔNG TIN KHÁC > Mã đơn hàng đóng gần nhất | nhập |  |  |
| AA | THÔNG TIN KHÁC > Tên hàng | nhập |  |  |
| AB | THÔNG TIN KHÁC > Cảnh báo tồn kho (ngày) | nhập |  |  |
| AC | THÔNG TIN KHÁC > Min (tồn an toàn) | nhập |  |  |

<a id="f17-s22"></a>

## TỒN KHO MẪU 9.10

- **Dòng đầu sheet:** *Khi VTBB đủ cho đơn hàng · Khi VTBB chưa đủ đáp ứng cho đơn hàng*
- **Quy mô:** 60 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | Khi phát sinh lỗi > Mã NL/BTP | nhập |  |  |
| C | Khi phát sinh lỗi > Kho | nhập |  |  |
| D | Đối chiếu NCC > Nhập | nhập |  |  |
| E | Đối chiếu NCC > Xuất thực tế | nhập |  |  |
| F | Đối chiếu NCC > Xuất | nhập |  |  |
| G | Đối chiếu NCC > Tồn | tính | `=D4-F4` |  |
| H | Cân đối hàng > Xuất tạm | nhập |  |  |
| I | Cân đối hàng > Đơn chờ xuất | nhập |  |  |
| J | Cân đối hàng > Còn thiếu | tính | `=G4-H4-I4` |  |

<a id="f17-s23"></a>

## 8.1 Tồn kho Tổng SX

- **Dòng đầu sheet:** *` · Dữ liệu tồn kho là dữ liệu nội bộ · Tồn thực tế: được sử dụng và chưa được sử dụng Tồn trừ các đơn chưa sản xuất: được sử dụng và chưa được sử dụng · Nhập thực tế + nhập tạm + Nhập lỗi · Nhập mua, Nhập sau phối, Nhập chuyển kho, Nhập ch*
- **Quy mô:** 127 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](#f17-s20) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): REF

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | (không tên) | tính | `=VLOOKUP(C7, '1.Data 1 (CŨ)'!$A$4:$B$40, 2, FALSE)` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) | 6.1, 15 |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `=VLOOKUP(E108,'Nhập kho NLBTP'!H98:P128,8,0)` (+20 mẫu khác) |  |
| J | Đầu kì > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| K | Đầu kì > Đơn giá (đầu kì) | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!R:R,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| L | Đầu kì (Lỗi) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ Lỗi",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| M | Đầu kì (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!R:R,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ Lỗi",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| N | Tổng nhập > Số lượng | tính | `=IFERROR((P7+R7+T7),"")` |  |
| O | Tổng nhập > Đơn giá (BQGQ) | tính | `=IFERROR( SUM( SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập ` |  |
| P | Nhập (Thực tế) > Số lượng | tính | `=IFERROR(SUM(SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập kh` |  |
| Q | Nhập (Thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUM(
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập ` |  |
| R | Nhập (Tạm) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập tạm",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| S | Nhập (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('Nhập kho NLBTP'!S:S,
'Nhập kho NLBTP'!D:D,"Nhập tạm",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
/
SUMIFS('Nhập kho NLBTP'!Q:Q,
'Nhập kho NLBTP'!D:D,"Nhập tạm",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
,0)` |  |
| T | Nhập (Lỗi) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| U | Nhập (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('Nhập kho NLBTP'!S:S,
'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
/
SUMIFS('Nhập kho NLBTP'!Q:Q,
'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
,0)` |  |
| V | Tổng Xuất > Số lượng | tính | `=IFERROR(X7+Z7+AB7,"")` |  |
| W | Tổng Xuất > Đơn giá (BQGQ) | tính | `=IFERROR((X7*Y7+Z7*AA7+AB7*AC7)/V7,0)` |  |
| X | Xuất (Thực tế) > Số lượng | tính | `=IFERROR(SUM(
SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất chuyển kho",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7,'6. Xuất kho ngoài sản xuất'!C:C,"<>BTP NCC - không tồn kho"),
SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất NL phối BTP",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7,'6. Xuất kho ngoài` | 6.1 |
| Y | Xuất (Thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(Q7,"")` |  |
| Z | Xuất (Tạm) > Số lượng | tính | `=IFERROR(SUM(SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất tạm",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7),SUMIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!BI:BI,'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,C7,'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,D7,'6.1 Xuất kho Theo ĐH Thành Phẩm'!B:B,"Xuất SX tạm",#REF!,E7)),"")` | 6.1 |
| AA | Xuất (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(Q7,"")` |  |
| AB | Xuất (Lỗi) > Số lượng | tính | `=IFERROR(SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất xử lý hàng lỗi/hư hỏng",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7),"")` |  |
| AC | Xuất (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('6. Xuất kho ngoài sản xuất'!S:S,
'6. Xuất kho ngoài sản xuất'!D:D,"Xuất xử lý hàng lỗi/hư hỏng",
'6. Xuất kho ngoài sản xuất'!E:E,$C7,
'6. Xuất kho ngoài sản xuất'!G:G,$D7,
'6. Xuất kho ngoài sản xuất'!I:I,$E7)
/AB7,0)` |  |
| AD | Tồn (Tạm) > Số lượng | tính | `=IFERROR(J7+N7-V7,"")` |  |
| AE | Tồn (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(O7,"")` |  |
| AF | Tồn (thực tế) > Số lượng | tính | `=IFERROR(J7+P7-X7,"")` |  |
| AG | Tồn (thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(O7,"")` |  |
| AH | Tồn (Lỗi) > Số lượng | tính | `=IFERROR(L7+T7-AB7,"")` |  |
| AI | Tồn (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(U7,"")` |  |
| AK | (không tên) | tính | `=IF(
MAXIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!F:F,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,$C7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,$D7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!AE:AE,$E7)=0,
"Chưa xuất kho",
MAXIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!F:F,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,$C7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,$D7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!AE:AE,$E7)
)` | 6.1 |
| AL | (không tên) | tính | `=IF(
MAXIFS('Nhập kho NLBTP'!$C:$C,
'Nhập kho NLBTP'!$E:$E,$C7,
'Nhập kho NLBTP'!$G:$G,$D7,
'Nhập kho NLBTP'!$H:$H,$E7)=0,
"Chưa nhập kho",
MAXIFS('Nhập kho NLBTP'!$C:$C,
'Nhập kho NLBTP'!$E:$E,$C7,
'Nhập kho NLBTP'!$G:$G,$D7,
'Nhập kho NLBTP'!$H:$H,$E7)
)` |  |
| AM | (không tên) | tính | `=IF(
AL7="",
"",
IF(
NOT(ISNUMBER(AK7)),
"⏰ Không GD "&DATEDIF(AL7,TODAY(),"D")&" ngày",
"✅ GD lần cuối "&DATEDIF(AK7,TODAY(),"D")&" ngày"
))` |  |
| AN | (không tên) | tính | `=IF(J7+N7-V7>500,"🟢 An toàn",
IF(J7+N7-V7>=200,"🟡 Theo dõi",
"🔴 Cần nhập hàng"))` | 200, 500 |

Ô tính phía trên bảng (tổng, tham số):

- `J3`: `=SUBTOTAL(9, J7:J128)`
- `K3`: `=IFERROR(SUMPRODUCT(J7:J128*K7:K128)/SUM(J7:J128),0)`
- `L3`: `=SUBTOTAL(9, L7:L128)`
- `M3`: `=SUBTOTAL(9, M7:M128)`
- `N3`: `=SUBTOTAL(9, N7:N128)`
- `O3`: `=SUBTOTAL(9, O7:O128)`
- `P3`: `=SUBTOTAL(9, P7:P128)`
- `Q3`: `=SUBTOTAL(9, Q7:Q128)`
- `R3`: `=SUBTOTAL(9, R7:R128)`
- `S3`: `=SUBTOTAL(9, S7:S128)`
- `T3`: `=SUBTOTAL(9, T7:T128)`
- `U3`: `=SUBTOTAL(9, U7:U128)`
- `V3`: `=SUBTOTAL(9, V7:V128)`
- `W3`: `=SUBTOTAL(9, W7:W128)`
- `X3`: `=SUBTOTAL(9, X7:X128)`
- `Y3`: `=SUBTOTAL(9, Y7:Y128)`
- `Z3`: `=SUBTOTAL(9, Z7:Z128)`
- `AA3`: `=SUBTOTAL(9, AA7:AA128)`
- `AB3`: `=SUBTOTAL(9, AB7:AB128)`
- `AC3`: `=SUBTOTAL(9, AC7:AC128)`

<a id="f17-s24"></a>

## LỊCH SỬ TỪ SỰ CỐ 

- **Dòng đầu sheet:** *CHI TIẾT NHẬP XUẤT HÀNG LỖI (NCC GC) - sổ gốc theo kho và trạng thái*
- **Quy mô:** 30 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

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
| P | Công thức | nhập |  |  |

<a id="f17-s25"></a>

## YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG

- **Dòng đầu sheet:** *YÊU CẦU ĐP XỬ LÝ LẠI (Sự cố yêu cầu ĐP TP -> ĐP TP trả lại KQ cho Sự cố)*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Nhận kết quả tiến độ yêu cầu xử lý lại, đơn hàng lùi ngày giao từ ĐP TP - Nhận kết quả tiến độ Yêu cầu xử lý lại, đơn hàng lùi ngày giao từ 
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): Mã hàng, Nhập xuất (NCC GC), Tổng hợp sự cố

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | tính | `=IF($C5="","",ROW()-4)` |  |
| B | Click chọn | nhập |  |  |
| C | Nhập tay | nhập |  |  |
| D | Nhập tay | nhập |  |  |
| E | Click chọn | nhập |  |  |
| F | Nhập tay | nhập |  |  |
| G | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$L$5:$L$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| H | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$F$5:$F$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| I | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$E$5:$E$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| J | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$G$5:$G$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| K | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$H$5:$H$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| L | Công thức | tính | `=IF($C5="","",IFERROR(INDEX('Tổng hợp sự cố'!$I$5:$I$104,MATCH($F5,'Tổng hợp sự cố'!$B$5:$B$104,0)),""))` |  |
| M | Nhập tay | nhập |  |  |
| N | Công thức | tính | `=IF($C5="","",IFERROR($M5*$L5,0))` |  |
| O | Click chọn | nhập |  |  |
| P | Nhập tay | nhập |  |  |
| Q | Công thức | tính | `=IF($P5="","",IFERROR(INDEX('Mã hàng'!$B$5:$B$104,MATCH($P5,'Mã hàng'!$A$5:$A$104,0)),""))` |  |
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

<a id="f17-s26"></a>

## 9. Tồn kho chi tiết Kinh Doanh

- **Dòng đầu sheet:** *Dữ liệu tồn kho là dữ liệu nội bộ · Tồn thực tế: được sử dụng và chưa được sử dụng Tồn trừ các đơn chưa sản xuất: được sử dụng và chưa được sử dụng · kiểm tra lại thông tin lượng tối thiểu cần thông báo cho KD · 🟢 > 500: An toàn. 🟡 200–500:*
- **Quy mô:** 126 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](#f17-s20) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Mã Kho nhập | tính | `=VLOOKUP(C7, '1.Data 1 (CŨ)'!$A$4:$B$40, 2, FALSE)` |  |
| C | THÔNG TIN CHUNG > Tên kho - Viết tắt | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) | 6.1, 15 |
| D | THÔNG TIN CHUNG > Thương hiệu | tính | `="COMPUTED_VALUE"` |  |
| E | THÔNG TIN CHUNG > Mã NL/BTP Nội Bộ | tính | `="COMPUTED_VALUE"` |  |
| F | THÔNG TIN CHUNG > Tên NL/BTP đã chuyển đổi | nhập |  |  |
| G | THÔNG TIN CHUNG > Dòng V sản xuất | nhập |  |  |
| H | THÔNG TIN CHUNG > Màu | nhập |  |  |
| I | THÔNG TIN CHUNG > ĐVT | tính | `=VLOOKUP(E108,'Nhập kho NLBTP'!H101:P128,8,0)` (+20 mẫu khác) |  |
| J | THÔNG TIN CHI TIẾT NL/BTP > Ngày Nhập | nhập |  |  |
| K | THÔNG TIN CHI TIẾT NL/BTP > Phân loại nhập kho | nhập |  |  |
| L | THÔNG TIN CHI TIẾT NL/BTP > Số lô NL/BTP | nhập |  |  |
| M | THÔNG TIN CHI TIẾT NL/BTP > Ngày sản xuất | nhập |  |  |
| N | THÔNG TIN CHI TIẾT NL/BTP > Hạn sử dụng | nhập |  |  |
| P | THÔNG TIN XUẤT NHẬP TỒN > Nhập Kho | nhập |  |  |
| Q | THÔNG TIN XUẤT NHẬP TỒN > Xuất Kho | nhập |  |  |
| R | THÔNG TIN XUẤT NHẬP TỒN > Tồn Kho | nhập |  |  |
| S | THÔNG TIN XUẤT NHẬP TỒN > Đơn giá | nhập |  |  |
| T | THÔNG TIN XUẤT NHẬP TỒN > Giá Trị Tồn | nhập |  |  |
| V | THÔNG TIN KHÁC > Trạng thái | nhập |  |  |
| W | THÔNG TIN KHÁC > Ngày xuất cuối | nhập |  |  |
| X | THÔNG TIN KHÁC > Mã đơn hàng đóng gần nhất | nhập |  |  |
| Y | THÔNG TIN KHÁC > Tên hàng | nhập |  |  |
| Z | THÔNG TIN KHÁC > Cảnh báo (ngày) | nhập |  |  |
| AA | THÔNG TIN KHÁC > Min (tồn an toàn) | nhập |  |  |

<a id="f17-s27"></a>

## 9.1 Tồn kho Tổng Kinh Doanh

- **Dòng đầu sheet:** *Dữ liệu tồn kho là dữ liệu nội bộ · Tồn thực tế: được sử dụng và chưa được sử dụng Tồn trừ các đơn chưa sản xuất: được sử dụng và chưa được sử dụng · Nhập thực tế + nhập tạm + Nhập lỗi · Nhập mua, Nhập sau phối, Nhập chuyển kho, Nhập cho/tặ*
- **Quy mô:** 127 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 1.Data 1 (CŨ)](#f17-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6. Xuất kho ngoài sản xuất](#f17-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 6.1 Xuất kho Theo ĐH Thành Phẩm](#f17-s19) *(chắc chắn)* — công thức trỏ sang sheet này
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › Nhập kho NLBTP](#f17-s20) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): REF

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | (không tên) | tính | `=VLOOKUP(C7, '1.Data 1 (CŨ)'!$A$4:$B$40, 2, FALSE)` |  |
| C | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) | 6.1, 15 |
| D | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| E | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| I | (không tên) | tính | `=VLOOKUP(E108,'Nhập kho NLBTP'!H98:P128,8,0)` (+20 mẫu khác) |  |
| J | Đầu kì > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| K | Đầu kì > Đơn giá (đầu kì) | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!R:R,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| L | Đầu kì (Lỗi) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ Lỗi",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| M | Đầu kì (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!R:R,'Nhập kho NLBTP'!D:D,"Nhập đầu kỳ Lỗi",'Nhập kho NLBTP'!F:F,B7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| N | Tổng nhập > Số lượng | tính | `=IFERROR((P7+R7+T7),"")` |  |
| O | Tổng nhập > Đơn giá (BQGQ) | tính | `=IFERROR( SUM( SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7), SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập ` |  |
| P | Nhập (Thực tế) > Số lượng | tính | `=IFERROR(SUM(SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập kh` |  |
| Q | Nhập (Thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUM(
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập mua",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập sau phối",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập chuyển kho",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),
SUMIFS('Nhập kho NLBTP'!S:S,'Nhập kho NLBTP'!D:D,"Nhập cho/tặng",'Nhập ` |  |
| R | Nhập (Tạm) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập tạm",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| S | Nhập (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('Nhập kho NLBTP'!S:S,
'Nhập kho NLBTP'!D:D,"Nhập tạm",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
/
SUMIFS('Nhập kho NLBTP'!Q:Q,
'Nhập kho NLBTP'!D:D,"Nhập tạm",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
,0)` |  |
| T | Nhập (Lỗi) > Số lượng | tính | `=IFERROR(Sumifs('Nhập kho NLBTP'!Q:Q,'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",'Nhập kho NLBTP'!E:E,C7,'Nhập kho NLBTP'!G:G,D7,'Nhập kho NLBTP'!H:H,E7),"")` |  |
| U | Nhập (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('Nhập kho NLBTP'!S:S,
'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
/
SUMIFS('Nhập kho NLBTP'!Q:Q,
'Nhập kho NLBTP'!D:D,"Nhập lỗi/hư hỏng",
'Nhập kho NLBTP'!E:E,C7,
'Nhập kho NLBTP'!G:G,D7,
'Nhập kho NLBTP'!H:H,E7)
,0)` |  |
| V | Tổng Xuất > Số lượng | tính | `=IFERROR(X7+Z7+AB7,"")` |  |
| W | Tổng Xuất > Đơn giá (BQGQ) | tính | `=IFERROR((X7*Y7+Z7*AA7+AB7*AC7)/V7,0)` |  |
| X | Xuất (Thực tế) > Số lượng | tính | `=IFERROR(SUM(
SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất chuyển kho",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7,'6. Xuất kho ngoài sản xuất'!C:C,"<>BTP NCC - không tồn kho"),
SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất NL phối BTP",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7,'6. Xuất kho ngoài` | 6.1 |
| Y | Xuất (Thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(Q7,"")` |  |
| Z | Xuất (Tạm) > Số lượng | tính | `=IFERROR(SUM(SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất tạm",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7),SUMIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!BI:BI,'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,C7,'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,D7,'6.1 Xuất kho Theo ĐH Thành Phẩm'!B:B,"Xuất SX tạm",#REF!,E7)),"")` | 6.1 |
| AA | Xuất (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(Q7,"")` |  |
| AB | Xuất (Lỗi) > Số lượng | tính | `=IFERROR(SUMIFS('6. Xuất kho ngoài sản xuất'!P:P,'6. Xuất kho ngoài sản xuất'!D:D,"Xuất xử lý hàng lỗi/hư hỏng",'6. Xuất kho ngoài sản xuất'!E:E,$C7,'6. Xuất kho ngoài sản xuất'!G:G,$D7,'6. Xuất kho ngoài sản xuất'!I:I,$E7),"")` |  |
| AC | Xuất (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(
SUMIFS('6. Xuất kho ngoài sản xuất'!S:S,
'6. Xuất kho ngoài sản xuất'!D:D,"Xuất xử lý hàng lỗi/hư hỏng",
'6. Xuất kho ngoài sản xuất'!E:E,$C7,
'6. Xuất kho ngoài sản xuất'!G:G,$D7,
'6. Xuất kho ngoài sản xuất'!I:I,$E7)
/AB7,0)` |  |
| AD | Tồn (Tạm) > Số lượng | tính | `=IFERROR(J7+N7-V7,"")` |  |
| AE | Tồn (Tạm) > Đơn giá (BQGQ) | tính | `=IFERROR(O7,"")` |  |
| AF | Tồn (thực tế) > Số lượng | tính | `=IFERROR(J7+P7-X7,"")` |  |
| AG | Tồn (thực tế) > Đơn giá (BQGQ) | tính | `=IFERROR(O7,"")` |  |
| AH | Tồn (Lỗi) > Số lượng | tính | `=IFERROR(L7+T7-AB7,"")` |  |
| AI | Tồn (Lỗi) > Đơn giá (BQGQ) | tính | `=IFERROR(U7,"")` |  |
| AK | (không tên) | tính | `=IF(
MAXIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!F:F,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,$C7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,$D7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!AE:AE,$E7)=0,
"Chưa xuất kho",
MAXIFS('6.1 Xuất kho Theo ĐH Thành Phẩm'!F:F,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!C:C,$C7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!G:G,$D7,
'6.1 Xuất kho Theo ĐH Thành Phẩm'!AE:AE,$E7)
)` | 6.1 |
| AL | (không tên) | tính | `=IF(
MAXIFS('Nhập kho NLBTP'!$C:$C,
'Nhập kho NLBTP'!$E:$E,$C7,
'Nhập kho NLBTP'!$G:$G,$D7,
'Nhập kho NLBTP'!$H:$H,$E7)=0,
"Chưa nhập kho",
MAXIFS('Nhập kho NLBTP'!$C:$C,
'Nhập kho NLBTP'!$E:$E,$C7,
'Nhập kho NLBTP'!$G:$G,$D7,
'Nhập kho NLBTP'!$H:$H,$E7)
)` |  |
| AM | (không tên) | tính | `=IF(
AL7="",
"",
IF(
NOT(ISNUMBER(AK7)),
"⏰ Không GD "&DATEDIF(AL7,TODAY(),"D")&" ngày",
"✅ GD lần cuối "&DATEDIF(AK7,TODAY(),"D")&" ngày"
))` |  |
| AN | (không tên) | tính | `=IF(J7+N7-V7>500,"🟢 An toàn",
IF(J7+N7-V7>=200,"🟡 Theo dõi",
"🔴 Cần nhập hàng"))` | 200, 500 |

Ô tính phía trên bảng (tổng, tham số):

- `J3`: `=SUBTOTAL(9, J7:J128)`
- `K3`: `=IFERROR(SUMPRODUCT(J7:J128*K7:K128)/SUM(J7:J128),0)`
- `L3`: `=SUBTOTAL(9, L7:L128)`
- `M3`: `=SUBTOTAL(9, M7:M128)`
- `N3`: `=SUBTOTAL(9, N7:N128)`
- `O3`: `=SUBTOTAL(9, O7:O128)`
- `P3`: `=SUBTOTAL(9, P7:P128)`
- `Q3`: `=SUBTOTAL(9, Q7:Q128)`
- `R3`: `=SUBTOTAL(9, R7:R128)`
- `S3`: `=SUBTOTAL(9, S7:S128)`
- `T3`: `=SUBTOTAL(9, T7:T128)`
- `U3`: `=SUBTOTAL(9, U7:U128)`
- `V3`: `=SUBTOTAL(9, V7:V128)`
- `W3`: `=SUBTOTAL(9, W7:W128)`
- `X3`: `=SUBTOTAL(9, X7:X128)`
- `Y3`: `=SUBTOTAL(9, Y7:Y128)`
- `Z3`: `=SUBTOTAL(9, Z7:Z128)`
- `AA3`: `=SUBTOTAL(9, AA7:AA128)`
- `AB3`: `=SUBTOTAL(9, AB7:AB128)`
- `AC3`: `=SUBTOTAL(9, AC7:AC128)`

<a id="f17-s28"></a>

## 10. DỮ LIỆU NCC

- **Dòng đầu sheet:** *🤝 DỮ LIỆU NCC GIA CÔNG GỬI VỀ — Dán số liệu từ email / excel / biên bản của NCC vào đây*
- **Quy mô:** 1000 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [4. XUẤT NHẬP TỒN - VTBB › DỮ LIỆU NCC](23-4-xuat-nhap-ton-vtbb.md#f23-s25) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ncc gc, ma vtbb ma theo he thong
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DATA 1

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày báo cáo (*) (ngày NCC gửi) | nhập |  |  |
| B | Tên NCC (*) (công ty gia công) | nhập |  |  |
| C | Kho (*) (kho của NCC này trong TỒN KHO) | nhập |  |  |
| D | Mã VTBB (*) (mã theo hệ thống) | tính | `=IFERROR( _xlfn.XLOOKUP(J5,'DATA 1'!CS:CS,'DATA 1'!CT:CT),"")` |  |
| E | Tên VTBB (ghi cho dễ đối chiếu) | tính | `=IFERROR( _xlfn.XLOOKUP(K5,'DATA 1'!CV:CV,'DATA 1'!CU:CU),"")` |  |
| F | ĐVT (Cái/Thùng...) | nhập |  |  |
| G | SL giao/nhận theo NCC báo (*) (số NCC nói đã nhận) Không bắt buộc | nhập |  |  |
| H | Tồn cuối kỳ theo NCC báo (*) (số NCC nói còn lại) | nhập |  |  |
| I | Ghi chú (số đơn hàng, biên bản, email...) | nhập |  |  |
| J | MÃ NCC GC | nhập |  |  |
| K | Tên NCC GC | nhập |  |  |

<a id="f17-s29"></a>

## 10.1 ĐỐI CHIẾU NCC

- **Dòng đầu sheet:** *📊 KẾT QUẢ ĐỐI CHIẾU HỆ THỐNG ↔ NCC GIA CÔNG — Hệ thống tự điền, KHÔNG nhập tay vào đây · Cập nhật: 06/08/2026 09:46*
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày giao dịch | nhập |  |  |
| B | Tên NCC GC | nhập |  |  |
| C | Kho | nhập |  |  |
| D | Mã VTBB | nhập |  |  |
| E | Tên VTBB | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | Giao dịch trong kỳ NCC GC (G) | nhập |  |  |
| H | Giao dịch trong kỳ theo hệ thống (H) | nhập |  |  |
| I | Lệch SL (H-G) | nhập |  |  |
| J | Tồn theo NCC báo (J) | nhập |  |  |
| K | Tồn theo hệ thống (K) | nhập |  |  |
| L | Lệch Tồn (K-J) | nhập |  |  |
| M | Kết luận | nhập |  |  |

<a id="f17-s30"></a>

## 10.2 ĐỐI CHIẾU CÁC LẦN 

- **Dòng đầu sheet:** *LẦN GẦN NHẤT · LẦN TRƯỚC ĐÓ · Chênh lệch*
- **Quy mô:** 44 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | ghi là tính, chưa có công thức |  |  |
| B | Tên NCC | nhập |  |  |
| C | Mã vật tư | nhập |  |  |
| D | Tên vật tư | nhập |  |  |
| E | Đvt | nhập |  |  |
| F | LẦN GẦN NHẤT > Tồn cuối | nhập |  |  |
| G | LẦN GẦN NHẤT > Dư cuối | nhập |  |  |
| H | LẦN GẦN NHẤT > Ngày kiểm tồn tại NCC | nhập |  |  |
| I | LẦN GẦN NHẤT > Số lần gửi | nhập |  |  |
| J | LẦN GẦN NHẤT > Tháng/ năm | nhập |  |  |
| K | LẦN TRƯỚC ĐÓ > Tồn cuối | nhập |  |  |
| L | LẦN TRƯỚC ĐÓ > Dư cuối | nhập |  |  |
| M | LẦN TRƯỚC ĐÓ > Ngày kiểm tồn tại NCC | nhập |  |  |
| N | LẦN TRƯỚC ĐÓ > Số lần gửi | nhập |  |  |
| O | Chênh lệch > Tồn cuối | tính | `=F4-K4` |  |
| P | Chênh lệch > Dư cuối | tính | `=G4-L4` |  |

<a id="f17-s31"></a>

## 10.3 LỊCH SỬ ĐỐI CHIẾU

- **Dòng đầu sheet:** *Kết quả sau đối chiếu cần theo dõi*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày giao dịch | nhập |  |  |
| B | Tên NCC GC | nhập |  |  |
| C | Kho | nhập |  |  |
| D | Mã VTBB | nhập |  |  |
| E | Tên VTBB | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | Giao dịch trong kỳ NCC GC (G) | nhập |  |  |
| H | Giao dịch trong kỳ theo hệ thống (H) | nhập |  |  |
| I | Lệch SL (H-G) | nhập |  |  |
| J | Tồn theo NCC báo (J) | nhập |  |  |
| K | Tồn theo hệ thống (K) | nhập |  |  |
| L | Lệch Tồn (K-J) | nhập |  |  |
| M | Kết luận | nhập |  |  |
| N | Kết quả sau đối chiếu cần theo dõi > Hướng điều chỉnh NCC GC | nhập |  |  |
| O | Kết quả sau đối chiếu cần theo dõi > Nguyên nhân, ghi chú | nhập |  |  |
| P | Kết quả sau đối chiếu cần theo dõi > Trạng thái xử lý chênh lệnh | nhập |  |  |

<a id="f17-s32"></a>

## 10.Sổ tổng hợp tồn kho - có giá

- **Dòng đầu sheet:** *Báo cáo NL/BTP*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: không rõ.

<a id="f17-s33"></a>

## Báo cáo

- **Dòng đầu sheet:** *BÁO CÁO TỔNG HỢP NL/BTP*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 6.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | CHỈ TIÊU | nhập |  |  |
| B | KẾT QUẢ | nhập |  |  |
| C | ĐƠN VỊ | nhập |  |  |
| D | MỤC TIÊU/QUY ĐỊNH | nhập |  |  |
| E | TRẠNG THÁI | nhập |  |  |
| F | GHI CHÚ | nhập |  |  |

<a id="f17-s34"></a>

## Chi tiết báo cáo

- **Dòng đầu sheet:** *DỮ LIỆU CHI TIẾT NL/BTP*
- **Quy mô:** 3 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Kỳ báo cáo | nhập |  |  |
| B | Loại dữ liệu | nhập |  |  |
| C | Mã NL/BTP/SP | nhập |  |  |
| D | Tên NL/BTP/SP | nhập |  |  |
| E | Số lô | nhập |  |  |
| F | Mã CAS | nhập |  |  |
| G | NCC/NCC gia công | nhập |  |  |
| H | Ngày sản xuất | nhập |  |  |
| I | Hạn sử dụng | nhập |  |  |
| J | Ngày yêu cầu KD | nhập |  |  |
| K | Ngày hoàn thành quy định | nhập |  |  |
| L | Ngày hoàn thành thực tế | nhập |  |  |
| M | Lượng đầu vào (kg/L) | nhập |  |  |
| N | Lượng đầu ra (kg/L) | nhập |  |  |
| O | Tồn kho (kg/L) | nhập |  |  |
| P | Tồn tối đa (kg/L) | nhập |  |  |
| Q | Số ngày tồn | nhập |  |  |
| R | Phí lưu kho (VNĐ) | nhập |  |  |
| S | Lượng QC kiểm tra | nhập |  |  |
| T | Lượng QC đạt | nhập |  |  |
| U | Tình trạng hóa đơn | nhập |  |  |
| V | Lượng KD dự trù | nhập |  |  |
| W | Lượng đáp ứng | nhập |  |  |
| X | Đơn hàng gấp? | nhập |  |  |
| Y | Công suất NCC/kỳ | nhập |  |  |
| Z | Ghi chú | nhập |  |  |

<a id="f17-s35"></a>

## Báo cáo xử lý

- **Dòng đầu sheet:** *THEO DÕI VẤN ĐỀ VÀ HÀNH ĐỘNG*
- **Quy mô:** 3 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã vấn đề | nhập |  |  |
| B | Ngày phát hiện | nhập |  |  |
| C | Nhóm vấn đề | nhập |  |  |
| D | Mã NL/BTP/SP | nhập |  |  |
| E | Tên NL/BTP/SP | nhập |  |  |
| F | Số lô/Đơn hàng | nhập |  |  |
| G | Mô tả vấn đề | nhập |  |  |
| H | Nguyên nhân | nhập |  |  |
| I | Mức độ ưu tiên | nhập |  |  |
| J | Phương án xử lý | nhập |  |  |
| K | Người phụ trách | nhập |  |  |
| L | Hạn hoàn thành | nhập |  |  |
| M | Trạng thái | nhập |  |  |
| N | Ngày hoàn thành | nhập |  |  |
| O | Kết quả/Ghi chú | nhập |  |  |
