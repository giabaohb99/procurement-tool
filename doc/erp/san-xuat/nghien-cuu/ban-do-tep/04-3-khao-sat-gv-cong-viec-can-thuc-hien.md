# 3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN

Nhóm: Drive QL Giá vốn. Nguồn: `moi2/Drive QL Giá vốn/3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN.xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo tệp hướng dẫn)*; nhận từ [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV)](05-5-duyet-don-hang-btp-va-tp-gv.md) *(theo tệp hướng dẫn)*; chuyển cho [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md) *(theo tệp hướng dẫn)*

## Mục lục

- [Mục Lục](#f04-s0)
- [Khảo sát NL-BTP-VTBB KD](#f04-s1)
- [Khảo sát NL-BTP (Tách từ KD)](#f04-s2)
- [Khảo sát VTBB (Tách từ KD)](#f04-s3)
- [Thông tin trả kết quả NL-BTP KD](#f04-s4)
- [Thông tin trả kết quả VTBB KD](#f04-s5)
- [Tổng hợp trả KQ NL-BTP-VTBB KD](#f04-s6)
- [Phí phối và Phí đóng gói NCC GC](#f04-s7)
- [Xử lý giá phí phối](#f04-s8)
- [Xử lý giá phí đóng gói](#f04-s9)
- [Phí phối và phí đóng gói (Trả K](#f04-s10)
- [Tính giá NLBTP (nhận tử ĐP BTP)](#f04-s11)
- [Tính giá NLBTP (tự tính)](#f04-s12)
- [So sánh giá NLBTP (Duyệt & Báo ](#f04-s13)
- [Bảng giá NCC GC](#f04-s14)
- [Cập nhật bảng giá KD](#f04-s15)
- [Tổng hợp giá TP SX-KD (dự kiến ](#f04-s16)
- [Theo dõi SL đơn hàng theo HĐ](#f04-s17)
- [Nhật ký duyệt giá](#f04-s18)
- [Nhắc việc](#f04-s19)

<a id="f04-s0"></a>

## Mục Lục

- **Dòng đầu sheet:** *MỤC LỤC – 3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN*
- **Quy mô:** 21 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN QUY TRÌNH | ghi là tính, chưa có công thức |  |  |
| C | GẮN LINK | ghi là tính, chưa có công thức |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | NỘI DUNG THỰC HIỆN | ghi là tính, chưa có công thức |  |  |
| F | Ghi chú | nhập |  |  |
| G | Nguồn lấy thông tin / Nơi nhận | nhập |  |  |

<a id="f04-s1"></a>

## Khảo sát NL-BTP-VTBB KD

- **Mục đích (theo hướng dẫn):** Nhận toàn bộ yêu cầu khảo sát của KD và phần kiểm tra lại của QLDL; tự tính Tiến độ chung (cột V) (theo Mục lục)
- **Bước làm việc:** B8 Trả kết quả khảo sát
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 3. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG — sheet: Khảo sát NL/BTP/VTBB KD*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả NL-BTP KD](#f04-s4) *(chắc chắn)* — công thức trỏ sang sheet này
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả VTBB KD](#f04-s5) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát NL-BTP (Tách từ KD)](#f04-s2) *(theo chữ chú trong sheet)* — Trích xuất tự động từ sheet 'Khảo sát NL/BTP/VTBB KD' (phân loại Nguyên liệu + BTP). Toàn bộ là công thức – không nhập tay.
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát VTBB (Tách từ KD)](#f04-s3) *(theo chữ chú trong sheet)* — Trích xuất tự động từ sheet 'Khảo sát NL/BTP/VTBB KD' (phân loại VTBB). Toàn bộ là công thức – không nhập tay.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. THÔNG TIN KD YÊU CẦU > STT | nhập |  |  |
| B | 1. THÔNG TIN KD YÊU CẦU > Mã yêu cầu | nhập |  |  |
| C | 1. THÔNG TIN KD YÊU CẦU > Ngày yêu cầu | nhập |  |  |
| D | 1. THÔNG TIN KD YÊU CẦU > Thương hiệu | nhập |  |  |
| E | 1. THÔNG TIN KD YÊU CẦU > Phân loại | nhập |  |  |
| F | 1. THÔNG TIN KD YÊU CẦU > NCC nhập kho | nhập |  |  |
| G | 1. THÔNG TIN KD YÊU CẦU > Mã | nhập |  |  |
| H | 1. THÔNG TIN KD YÊU CẦU > Tên | nhập |  |  |
| I | 1. THÔNG TIN KD YÊU CẦU > Dòng V/ Thông số kỹ thuật | nhập |  |  |
| J | 1. THÔNG TIN KD YÊU CẦU > Dạng, màu | nhập |  |  |
| K | 1. THÔNG TIN KD YÊU CẦU > DVT | nhập |  |  |
| L | 1. THÔNG TIN KD YÊU CẦU > Số lượng cần khảo sát | nhập |  |  |
| M | 1. THÔNG TIN KD YÊU CẦU > Giá đề xuất (vnđ) / DVT | nhập |  |  |
| N | 1. THÔNG TIN KD YÊU CẦU > Ngày cần báo giá (nếu có) | nhập |  |  |
| O | 1. THÔNG TIN KD YÊU CẦU > Ngày cần hàng | nhập |  |  |
| P | 1. THÔNG TIN KD YÊU CẦU > Thời gian dự kiến sử dụng (tháng) | nhập |  |  |
| Q | 1. THÔNG TIN KD YÊU CẦU > QC thùng | nhập |  |  |
| R | 1. THÔNG TIN KD YÊU CẦU > QC hộp | nhập |  |  |
| S | 1. THÔNG TIN KD YÊU CẦU > QC Chai/túi | nhập |  |  |
| T | 1. THÔNG TIN KD YÊU CẦU > Yêu cầu khác (nếu có) | nhập |  |  |
| U | 1. THÔNG TIN KD YÊU CẦU > Hình ảnh (đối với VTBB) | nhập |  |  |
| V | TIẾN ĐỘ > Tiến độ chung (trả về File 3 – cột V) | tính | `=IF(A20="","",IF(COUNTIFS('Thông tin trả kết quả NL-BTP KD'!$A$6:$A$20,A20,'Thông tin trả kết quả NL-BTP KD'!$W$6:$W$20,"Kết thúc khảo sát")+COUNTIFS('Thông tin trả kết quả VTBB KD'!$A$6:$A$20,A20,'Thông tin trả kết quả VTBB KD'!$W$6:$W$20,"Kết thúc khảo sát")>0,"Kết thúc khảo sát",IF(COUNTIFS('Thông tin trả kết quả NL-BTP KD'!$A$6:$A$20,A20,'Thông tin trả kết quả NL-BTP KD'!$W$6:$W$20,"Yêu cầu khảo sát thêm")+COUNTIFS('Thông tin trả kết quả VTBB KD'!$A$6:$A$20,A20,'Thông tin trả kết quả VTBB KD` |  |
| X | 2. PHẦN KIỂM TRA LẠI > Mã nội bộ / MISA | nhập |  |  |
| Y | 2. PHẦN KIỂM TRA LẠI > Tên hàng | nhập |  |  |
| Z | 2. PHẦN KIỂM TRA LẠI > Dòng V/ Thông số kỹ thuật | nhập |  |  |
| AA | 2. PHẦN KIỂM TRA LẠI > Dạng, màu | nhập |  |  |
| AB | 2. PHẦN KIỂM TRA LẠI > ĐVT | nhập |  |  |
| AC | 2. PHẦN KIỂM TRA LẠI > SL khảo sát chốt lại | nhập |  |  |
| AD | 2. PHẦN KIỂM TRA LẠI > Trạng thái | nhập |  |  |
| AE | 2. PHẦN KIỂM TRA LẠI > Ghi chú | nhập |  |  |

<a id="f04-s2"></a>

## Khảo sát NL-BTP (Tách từ KD)

- **Mục đích (theo hướng dẫn):** Tách dòng Nguyên liệu + BTP; thông tin chuẩn hóa ưu tiên QLDL; theo dõi hạn báo giá (theo Mục lục)
- **Bước làm việc:** B4 Tách yêu cầu
- **Dòng đầu sheet:** *BẢNG TỔNG HỢP KHẢO SÁT NL/BTP (PHÂN TÁCH TỪ KD)*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát NL-BTP-VTBB KD](#f04-s1) *(theo chữ chú trong sheet)* — Trích xuất tự động từ sheet 'Khảo sát NL/BTP/VTBB KD' (phân loại Nguyên liệu + BTP). Toàn bộ là công thức – không nhập tay.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. THÔNG TIN YÊU CẦU > STT | nhập |  |  |
| B | 1. THÔNG TIN YÊU CẦU > Mã yêu cầu | nhập |  |  |
| C | 1. THÔNG TIN YÊU CẦU > Ngày yêu cầu | nhập |  |  |
| D | 1. THÔNG TIN YÊU CẦU > Thương hiệu | nhập |  |  |
| E | 1. THÔNG TIN YÊU CẦU > Phân loại | nhập |  |  |
| F | 1. THÔNG TIN YÊU CẦU > NCC nhập kho | nhập |  |  |
| G | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > Mã nội bộ / MISA | nhập |  |  |
| H | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > Tên hàng chuẩn | nhập |  |  |
| I | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > Dòng V / Thông số kỹ thuật | nhập |  |  |
| J | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > Dạng, màu | nhập |  |  |
| K | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > ĐVT | nhập |  |  |
| L | 2. THÔNG TIN CHUẨN HÓA (ưu tiên QLDL) > SL khảo sát chốt lại | nhập |  |  |
| M | 3. TIẾN ĐỘ & BÁO GIÁ > Giá đề xuất (VNĐ) / ĐVT | nhập |  |  |
| N | 3. TIẾN ĐỘ & BÁO GIÁ > Ngày cần báo giá | nhập |  |  |
| O | 3. TIẾN ĐỘ & BÁO GIÁ > Ngày cần hàng | nhập |  |  |
| P | 3. TIẾN ĐỘ & BÁO GIÁ > Thời gian dự kiến sử dụng (tháng) | nhập |  |  |
| Q | 4. QUY CÁCH ĐÓNG GÓI > QC thùng | nhập |  |  |
| R | 4. QUY CÁCH ĐÓNG GÓI > QC hộp | nhập |  |  |
| S | 4. QUY CÁCH ĐÓNG GÓI > QC Chai/túi | nhập |  |  |
| T | 5. YÊU CẦU & TIẾN ĐỘ > Yêu cầu khác | nhập |  |  |
| U | 5. YÊU CẦU & TIẾN ĐỘ > Tiến độ chung | nhập |  |  |
| V | 6. KIỂM TRA LẠI > Trạng thái kiểm tra | nhập |  |  |
| W | 6. KIỂM TRA LẠI > Ghi chú | nhập |  |  |

<a id="f04-s3"></a>

## Khảo sát VTBB (Tách từ KD)

- **Mục đích (theo hướng dẫn):** Tách dòng VTBB; thông tin chuẩn hóa ưu tiên QLDL; theo dõi hạn báo giá (theo Mục lục)
- **Bước làm việc:** B4 Tách yêu cầu
- **Dòng đầu sheet:** *BẢNG TỔNG HỢP KHẢO SÁT VTBB (PHÂN TÁCH TỪ KD)*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát NL-BTP-VTBB KD](#f04-s1) *(theo chữ chú trong sheet)* — Trích xuất tự động từ sheet 'Khảo sát NL/BTP/VTBB KD' (phân loại VTBB). Toàn bộ là công thức – không nhập tay.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. THÔNG TIN YÊU CẦU > STT | nhập |  |  |
| B | 1. THÔNG TIN YÊU CẦU > Mã yêu cầu | nhập |  |  |
| C | 1. THÔNG TIN YÊU CẦU > Ngày yêu cầu | nhập |  |  |
| D | 1. THÔNG TIN YÊU CẦU > Thương hiệu | nhập |  |  |
| E | 1. THÔNG TIN YÊU CẦU > Phân loại | nhập |  |  |
| F | 1. THÔNG TIN YÊU CẦU > NCC nhập kho | nhập |  |  |
| G | 2. THÔNG TIN CHUẨN HÓA > Mã nội bộ / MISA | nhập |  |  |
| H | 2. THÔNG TIN CHUẨN HÓA > Tên hàng chuẩn | nhập |  |  |
| I | 2. THÔNG TIN CHUẨN HÓA > Dòng V / Thông số kỹ thuật | nhập |  |  |
| J | 2. THÔNG TIN CHUẨN HÓA > Dạng, màu | nhập |  |  |
| K | 2. THÔNG TIN CHUẨN HÓA > ĐVT | nhập |  |  |
| L | 2. THÔNG TIN CHUẨN HÓA > SL khảo sát chốt lại | nhập |  |  |
| M | 3. TIẾN ĐỘ VÀ BÁO GIÁ > Giá đề xuất (VNĐ) / ĐVT | nhập |  |  |
| N | 3. TIẾN ĐỘ VÀ BÁO GIÁ > Ngày cần báo giá | nhập |  |  |
| O | 3. TIẾN ĐỘ VÀ BÁO GIÁ > Ngày cần hàng | nhập |  |  |
| P | 3. TIẾN ĐỘ VÀ BÁO GIÁ > Thời gian dự kiến sử dụng (tháng) | nhập |  |  |
| Q | 4. QUY CÁCH ĐÓNG GÓI > QC thùng | nhập |  |  |
| R | 4. QUY CÁCH ĐÓNG GÓI > QC hộp | nhập |  |  |
| S | 4. QUY CÁCH ĐÓNG GÓI > QC Chai/túi | nhập |  |  |
| T | 5. YÊU CẦU, HÌNH ẢNH & TIẾN ĐỘ > Yêu cầu khác | nhập |  |  |
| U | 5. YÊU CẦU, HÌNH ẢNH & TIẾN ĐỘ > Hình ảnh (đối với VTBB) | nhập |  |  |
| V | 5. YÊU CẦU, HÌNH ẢNH & TIẾN ĐỘ > Tiến độ chung | nhập |  |  |
| W | 6. KIỂM TRA LẠI > Trạng thái kiểm tra | nhập |  |  |
| X | 6. KIỂM TRA LẠI > Ghi chú | nhập |  |  |

<a id="f04-s4"></a>

## Thông tin trả kết quả NL-BTP KD

- **Mục đích (theo hướng dẫn):** GV nhập kết quả khảo sát NL/BTP – mỗi NCC 1 dòng; phần 2 kiểm tra lại & bổ sung; tự so sánh giá (theo Mục lục)
- **Bước làm việc:** B8 Trả kết quả khảo sát
- **Dòng đầu sheet:** *Sheet Trả kết quả KHẢO SÁT NL/BTP – chuyển sang sheet Tổng hợp để trả KD (File 3)*
- **Quy mô:** 15 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát NL-BTP-VTBB KD](#f04-s1) *(chắc chắn)* — công thức trỏ sang sheet này
  - [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB › Thông tin trả kết quả NLBTPVTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s5) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: 4. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN— sheet: Thông tin trả kết quả NL/BTP KD
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Tổng hợp trả KQ NL-BTP-VTBB KD](#f04-s6) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 4. KHẢO SÁT GV — sheet: Thông tin trả kết quả NL/BTP KD + Thông tin trả kết quả VTBB KD
- **Liên quan (đoán):**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả VTBB KD](#f04-s5) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kd, ma yeu cau

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Mã | nhập |  |  |
| D | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Tên | nhập |  |  |
| E | 1. PHẦN TRẢ KQ CỦA GV CHO KD > SL mua | nhập |  |  |
| F | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Giá | nhập |  |  |
| G | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ngày công nợ | nhập |  |  |
| H | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ghi chú | nhập |  |  |
| I | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Tên NCC | nhập |  |  |
| J | 1. PHẦN TRẢ KQ CỦA GV CHO KD > MOQ | nhập |  |  |
| K | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian có hàng | nhập |  |  |
| L | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian giữ giá | nhập |  |  |
| M | 1. PHẦN TRẢ KQ CỦA GV CHO KD > VAT | nhập |  |  |
| N | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Phí vận chuyển | nhập |  |  |
| O | 1. PHẦN TRẢ KQ CỦA GV CHO KD > xuất xứ | nhập |  |  |
| P | 1. PHẦN TRẢ KQ CỦA GV CHO KD > địa điểm giao | nhập |  |  |
| Q | 1. PHẦN TRẢ KQ CỦA GV CHO KD > kết quả lab | nhập |  |  |
| R | 1. PHẦN TRẢ KQ CỦA GV CHO KD > thông số | nhập |  |  |
| S | 1. PHẦN TRẢ KQ CỦA GV CHO KD > ghi chú | nhập |  |  |
| T | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Hình ảnh đính kèm | nhập |  |  |
| U | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Đánh giá | nhập |  |  |
| V | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Nhân sự phụ trách | nhập |  |  |
| W | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Duyệt của BP Yêu cầu | nhập |  |  |
| X | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ghi rõ yêu cầu | nhập |  |  |
| Z | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Mã KD | lấy từ nơi khác |  |  |
| AA | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Tên hàng | lấy từ nơi khác |  |  |
| AB | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Dòng V/ Thông số kỹ thuật | lấy từ nơi khác |  |  |
| AC | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Dạng, màu | lấy từ nơi khác |  |  |
| AD | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > ĐVT | lấy từ nơi khác |  |  |
| AE | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > SL khảo sát | lấy từ nơi khác |  |  |
| AF | 3. HỖ TRỢ SO SÁNH (tự động) > Giá so sánh (có VAT + VC) | tính | `=IF(F14="","",F14*(1+N(M14))+N(N14))` |  |
| AG | 3. HỖ TRỢ SO SÁNH (tự động) > Xếp hạng giá trong cùng STT | tính | `=IF(AF14="","",COUNTIFS($A$6:$A$20,A14,$AF$6:$AF$20,"<"&AF14)+1)` |  |
| AH | 3. HỖ TRỢ SO SÁNH (tự động) > Chênh lệch so với giá đề xuất KD | nhập |  |  |
| AI | 3. HỖ TRỢ SO SÁNH (tự động) > Tình trạng giữ giá | tính | `=IF(L14="","",IF(L14<TODAY(),"Hết hiệu lực","Còn hiệu lực"))` |  |
| AJ | 4. GV CHỐT GIÁ (GV nhập / chọn) > Giá chốt báo KD | nhập |  |  |
| AK | 4. GV CHỐT GIÁ (GV nhập / chọn) > Trạng thái | nhập |  |  |
| AL | 4. GV CHỐT GIÁ (GV nhập / chọn) > Ghi chú | nhập |  |  |
| AN | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Sếp duyệt | nhập |  |  |
| AO | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Giá sếp đưa | nhập |  |  |
| AP | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Giá trả KD (sau duyệt) | nhập |  |  |
| AQ | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Ngày duyệt | nhập |  |  |
| AR | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Ghi chú sếp | nhập |  |  |

<a id="f04-s5"></a>

## Thông tin trả kết quả VTBB KD

- **Mục đích (theo hướng dẫn):** GV nhập kết quả khảo sát VTBB – mỗi NCC 1 dòng; phần 2 kiểm tra lại & bổ sung; tự so sánh giá (theo Mục lục)
- **Dòng đầu sheet:** *Sheet Trả kết quả KHẢO SÁT VTBB – chuyển sang sheet Tổng hợp để trả KD (File 3)*
- **Quy mô:** 13 dòng có chữ; dòng tiêu đề cột: 4.
- **Cấp dữ liệu cho:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Khảo sát NL-BTP-VTBB KD](#f04-s1) *(chắc chắn)* — công thức trỏ sang sheet này
- **Liên quan (đoán):**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả NL-BTP KD](#f04-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma kd, ma yeu cau

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Mã | nhập |  |  |
| D | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Tên | nhập |  |  |
| E | 1. PHẦN TRẢ KQ CỦA GV CHO KD > SL mua | nhập |  |  |
| F | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Giá | nhập |  |  |
| G | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ngày công nợ | nhập |  |  |
| H | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ghi chú | nhập |  |  |
| I | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Tên NCC | nhập |  |  |
| J | 1. PHẦN TRẢ KQ CỦA GV CHO KD > MOQ | nhập |  |  |
| K | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian có hàng | nhập |  |  |
| L | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Thời gian giữ giá | nhập |  |  |
| M | 1. PHẦN TRẢ KQ CỦA GV CHO KD > VAT | nhập |  |  |
| N | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Phí vận chuyển | nhập |  |  |
| O | 1. PHẦN TRẢ KQ CỦA GV CHO KD > xuất xứ | nhập |  |  |
| P | 1. PHẦN TRẢ KQ CỦA GV CHO KD > địa điểm giao | nhập |  |  |
| Q | 1. PHẦN TRẢ KQ CỦA GV CHO KD > kết quả lab | nhập |  |  |
| R | 1. PHẦN TRẢ KQ CỦA GV CHO KD > thông số | nhập |  |  |
| S | 1. PHẦN TRẢ KQ CỦA GV CHO KD > ghi chú | nhập |  |  |
| T | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Hình ảnh đính kèm | nhập |  |  |
| U | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Đánh giá | nhập |  |  |
| V | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Nhân sự phụ trách | nhập |  |  |
| W | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Duyệt của BP Yêu cầu | nhập |  |  |
| X | 1. PHẦN TRẢ KQ CỦA GV CHO KD > Ghi rõ yêu cầu | nhập |  |  |
| Z | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Mã KD | lấy từ nơi khác |  |  |
| AA | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Tên hàng | lấy từ nơi khác |  |  |
| AB | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Dòng V/ Thông số kỹ thuật | lấy từ nơi khác |  |  |
| AC | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > Dạng, màu | lấy từ nơi khác |  |  |
| AD | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > ĐVT | lấy từ nơi khác |  |  |
| AE | 2. THÔNG TIN NL / BTP / VTBB (tự động – lấy từ she > SL khảo sát | lấy từ nơi khác |  |  |
| AF | 3. HỖ TRỢ SO SÁNH (tự động) > Giá so sánh (có VAT + VC) | tính | `=IF(F15="","",F15*(1+N(M15))+N(N15))` |  |
| AG | 3. HỖ TRỢ SO SÁNH (tự động) > Xếp hạng giá trong cùng STT | tính | `=IF(AF15="","",COUNTIFS($A$6:$A$20,A15,$AF$6:$AF$20,"<"&AF15)+1)` |  |
| AH | 3. HỖ TRỢ SO SÁNH (tự động) > Chênh lệch so với giá đề xuất KD | nhập |  |  |
| AI | 3. HỖ TRỢ SO SÁNH (tự động) > Tình trạng giữ giá | tính | `=IF(L15="","",IF(L15<TODAY(),"Hết hiệu lực","Còn hiệu lực"))` |  |
| AJ | 4. GV CHỐT GIÁ (GV nhập / chọn) > Giá chốt báo KD | nhập |  |  |
| AK | 4. GV CHỐT GIÁ (GV nhập / chọn) > Trạng thái | nhập |  |  |
| AL | 4. GV CHỐT GIÁ (GV nhập / chọn) > Ghi chú | nhập |  |  |
| AN | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Sếp duyệt | nhập |  |  |
| AO | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Giá sếp đưa | nhập |  |  |
| AP | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Giá trả KD (sau duyệt) | nhập |  |  |
| AQ | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Ngày duyệt | nhập |  |  |
| AR | 5. SẾP DUYỆT (sếp chọn – trả KD theo giá đã duyệt) > Ghi chú sếp | nhập |  |  |

<a id="f04-s6"></a>

## Tổng hợp trả KQ NL-BTP-VTBB KD

- **Mục đích (theo hướng dẫn):** Tự gộp 2 sheet Thông tin trả kết quả (NL/BTP trước, VTBB sau) – giữ nguyên form A–X (theo Mục lục)
- **Bước làm việc:** B8 Trả kết quả khảo sát
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 4. KHẢO SÁT GV — sheet: Thông tin trả kết quả NL/BTP KD + Thông tin trả kết quả VTBB KD*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả NL-BTP KD](#f04-s4) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 4. KHẢO SÁT GV — sheet: Thông tin trả kết quả NL/BTP KD + Thông tin trả kết quả VTBB KD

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

<a id="f04-s7"></a>

## Phí phối và Phí đóng gói NCC GC

- **Mục đích (theo hướng dẫn):** Nhận thông tin đơn giá phối trộn, đóng gói, sang chai, màng co,.. của từng NCC gia công (theo tên pháp lý, dòng SP, quy cách, VAT, công nợ...) (theo Mục lục)
- **Bước làm việc:** B9 Phí phối & phí đóng gói
- **Dòng đầu sheet:** *Phí phối tất cả các NCC GC*
- **Quy mô:** 19 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Đề xuất tách drive riêng > STT | nhập |  |  |
| B | Đề xuất tách drive riêng > NCC | nhập |  |  |
| C | Mẫu tham khảo > Tên pháp lý | nhập |  |  |
| D | Mẫu tham khảo > Dòng | nhập |  |  |
| E | BDM BTP HÀ LONG > Màu | nhập |  |  |
| F | BDM BTP HÀ LONG > Đơn vị tính | nhập |  |  |
| G | BDM BTP HÀ LONG > Phí phối trộn | nhập |  |  |
| H | BDM BTP HÀ LONG > Ngày áp dụng | nhập |  |  |
| I | BDM BTP HÀ LONG > Ngày hết hạn | nhập |  |  |
| J | BDM BTP HÀ LONG > Trạng thái | nhập |  |  |
| K | BDM BTP HÀ LONG > Số ngày công nợ | nhập |  |  |
| N | BDM BTP HÀ LONG > STT | nhập |  |  |
| O | BDM BTP HÀ LONG > NCC | nhập |  |  |
| P | BDM BTP HÀ LONG > Mã | nhập |  |  |
| Q | Liệt kê thêm > Tên | nhập |  |  |
| R | Liệt kê thêm > Giá chưa VAT | nhập |  |  |
| S | Liệt kê thêm > VAT | nhập |  |  |
| T | Liệt kê thêm > Giá đã VAT | nhập |  |  |
| U | Liệt kê thêm > Ngày áp dụng | nhập |  |  |
| V | Liệt kê thêm > Ngày hết hạn | nhập |  |  |
| W | Liệt kê thêm > Trạng thái | nhập |  |  |
| X | Liệt kê thêm > Số ngày công nợ | nhập |  |  |

<a id="f04-s8"></a>

## Xử lý giá phí phối

- **Mục đích (theo hướng dẫn):** So sánh phí phối NCC báo mới với giá đang áp dụng; GV đề xuất, sếp chọn 1. Giữ giá cũ / 2. Giá mới (nhập giá sếp cho) → chuyển sang Trả KQ KD (theo Mục lục)
- **Bước làm việc:** B9 Phí phối & phí đóng gói
- **Dòng đầu sheet:** *XỬ LÝ & DUYỆT GIÁ PHÍ PHỐI TRỘN NCC GC*
- **Quy mô:** 23 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > STT | nhập |  |  |
| B | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > NCC | nhập |  |  |
| C | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Tên pháp lý | nhập |  |  |
| D | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Dòng | nhập |  |  |
| E | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Màu | nhập |  |  |
| F | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Đơn vị tính | nhập |  |  |
| G | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Phí phối trộn (NCC báo) | nhập |  |  |
| H | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Ngày áp dụng (NCC) | nhập |  |  |
| I | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Ngày hết hạn | nhập |  |  |
| J | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Trạng thái (NCC) | nhập |  |  |
| K | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Số ngày công nợ | nhập |  |  |
| L | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > GIÁ NCC BÁO (đã VAT) dùng so sánh | nhập |  |  |
| N | GV XỬ LÝ & TRÌNH DUYỆT > Giá cũ KD đang dùng (tự động) | nhập |  |  |
| O | GV XỬ LÝ & TRÌNH DUYỆT > Giá cũ nhập tay (khi chưa có lịch sử) | nhập |  |  |
| P | GV XỬ LÝ & TRÌNH DUYỆT > GIÁ CŨ dùng so sánh | nhập |  |  |
| Q | GV XỬ LÝ & TRÌNH DUYỆT > Chênh lệch NCC – giá cũ | nhập |  |  |
| R | GV XỬ LÝ & TRÌNH DUYỆT > % thay đổi | nhập |  |  |
| S | GV XỬ LÝ & TRÌNH DUYỆT > GV đề xuất | nhập |  |  |
| T | GV XỬ LÝ & TRÌNH DUYỆT > Ghi chú GV / lý do | nhập |  |  |
| U | GV XỬ LÝ & TRÌNH DUYỆT > Ngày trình sếp | nhập |  |  |
| W | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Trạng thái | nhập |  |  |
| X | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Giá mới | nhập |  |  |
| Y | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Ngày duyệt | nhập |  |  |
| Z | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Người duyệt | nhập |  |  |
| AA | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Ghi chú của sếp | nhập |  |  |
| AB | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Trạng thái xử lý | nhập |  |  |
| AD | KẾT QUẢ → TRẢ KD > GIÁ ÁP DỤNG CHO KD | nhập |  |  |
| AE | KẾT QUẢ → TRẢ KD > Ngày áp dụng cho KD | nhập |  |  |

<a id="f04-s9"></a>

## Xử lý giá phí đóng gói

- **Mục đích (theo hướng dẫn):** So sánh phí đóng gói / sang chai NCC báo mới với giá đang áp dụng; sếp chọn 1. Giữ giá cũ / 2. Giá mới → chuyển sang Trả KQ KD (theo Mục lục)
- **Dòng đầu sheet:** *XỬ LÝ & DUYỆT GIÁ PHÍ ĐÓNG GÓI NCC GC*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > STT | nhập |  |  |
| B | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > NCC | nhập |  |  |
| C | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Mã | nhập |  |  |
| D | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Tên | nhập |  |  |
| E | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Giá chưa VAT (NCC báo) | nhập |  |  |
| F | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > VAT | nhập |  |  |
| G | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Giá đã VAT (NCC báo) | nhập |  |  |
| H | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Ngày áp dụng (NCC) | nhập |  |  |
| I | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Ngày hết hạn | nhập |  |  |
| J | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Trạng thái (NCC) | nhập |  |  |
| K | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > Số ngày công nợ | nhập |  |  |
| L | THÔNG TIN NCC BÁO GIÁ (tự động từ đầu vào) > GIÁ NCC BÁO (đã VAT) dùng so sánh | nhập |  |  |
| N | GV XỬ LÝ & TRÌNH DUYỆT > Giá cũ KD đang dùng (tự động) | nhập |  |  |
| O | GV XỬ LÝ & TRÌNH DUYỆT > Giá cũ nhập tay (khi chưa có lịch sử) | nhập |  |  |
| P | GV XỬ LÝ & TRÌNH DUYỆT > GIÁ CŨ dùng so sánh | nhập |  |  |
| Q | GV XỬ LÝ & TRÌNH DUYỆT > Chênh lệch NCC – giá cũ | nhập |  |  |
| R | GV XỬ LÝ & TRÌNH DUYỆT > % thay đổi | nhập |  |  |
| S | GV XỬ LÝ & TRÌNH DUYỆT > GV đề xuất | nhập |  |  |
| T | GV XỬ LÝ & TRÌNH DUYỆT > Ghi chú GV / lý do | nhập |  |  |
| U | GV XỬ LÝ & TRÌNH DUYỆT > Ngày trình sếp | nhập |  |  |
| W | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Trạng thái | nhập |  |  |
| X | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Giá mới | nhập |  |  |
| Y | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Ngày duyệt | nhập |  |  |
| Z | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Người duyệt | nhập |  |  |
| AA | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Ghi chú của sếp | nhập |  |  |
| AB | SẾP DUYỆT: 1 = giữ giá cũ · 2 = giá mới > Trạng thái xử lý | nhập |  |  |
| AD | KẾT QUẢ → TRẢ KD > GIÁ ÁP DỤNG CHO KD | nhập |  |  |
| AE | KẾT QUẢ → TRẢ KD > Ngày áp dụng cho KD | nhập |  |  |

<a id="f04-s10"></a>

## Phí phối và phí đóng gói (Trả K

- **Dòng đầu sheet:** *PHÍ PHỐI TRỘN & PHÍ ĐÓNG GÓI NCC GC – GIÁ ĐÃ DUYỆT TRẢ KẾT QUẢ CHO KINH DOANH*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | BẢNG 1 – PHÍ PHỐI TRỘN > STT | nhập |  |  |
| B | BẢNG 1 – PHÍ PHỐI TRỘN > NCC | nhập |  |  |
| C | BẢNG 1 – PHÍ PHỐI TRỘN > Tên pháp lý | nhập |  |  |
| D | BẢNG 1 – PHÍ PHỐI TRỘN > Dòng | nhập |  |  |
| E | BẢNG 1 – PHÍ PHỐI TRỘN > Màu | nhập |  |  |
| F | BẢNG 1 – PHÍ PHỐI TRỘN > Đơn vị tính | nhập |  |  |
| G | BẢNG 1 – PHÍ PHỐI TRỘN > GIÁ ÁP DỤNG (phí phối trộn) | nhập |  |  |
| H | BẢNG 1 – PHÍ PHỐI TRỘN > Giá cũ | nhập |  |  |
| I | BẢNG 1 – PHÍ PHỐI TRỘN > Thay đổi | nhập |  |  |
| J | BẢNG 1 – PHÍ PHỐI TRỘN > Ngày áp dụng | nhập |  |  |
| K | BẢNG 1 – PHÍ PHỐI TRỘN > Ngày hết hạn | nhập |  |  |
| L | BẢNG 1 – PHÍ PHỐI TRỘN > Số ngày công nợ | nhập |  |  |
| M | BẢNG 1 – PHÍ PHỐI TRỘN > Quy đổi / Lít (Kg) | nhập |  |  |
| N | BẢNG 1 – PHÍ PHỐI TRỘN > Trạng thái | nhập |  |  |
| Q | BẢNG 2 – PHÍ ĐÓNG GÓI > STT | nhập |  |  |
| R | BẢNG 2 – PHÍ ĐÓNG GÓI > NCC | nhập |  |  |
| S | BẢNG 2 – PHÍ ĐÓNG GÓI > Mã | nhập |  |  |
| T | BẢNG 2 – PHÍ ĐÓNG GÓI > Tên | nhập |  |  |
| U | BẢNG 2 – PHÍ ĐÓNG GÓI > Giá chưa VAT (NCC) | nhập |  |  |
| V | BẢNG 2 – PHÍ ĐÓNG GÓI > VAT | nhập |  |  |
| W | BẢNG 2 – PHÍ ĐÓNG GÓI > GIÁ ÁP DỤNG (đã VAT) | nhập |  |  |
| X | BẢNG 2 – PHÍ ĐÓNG GÓI > Giá cũ | nhập |  |  |
| Y | BẢNG 2 – PHÍ ĐÓNG GÓI > Thay đổi | nhập |  |  |
| Z | BẢNG 2 – PHÍ ĐÓNG GÓI > Ngày áp dụng | nhập |  |  |
| AA | BẢNG 2 – PHÍ ĐÓNG GÓI > Ngày hết hạn | nhập |  |  |
| AB | BẢNG 2 – PHÍ ĐÓNG GÓI > Số ngày công nợ | nhập |  |  |
| AC | BẢNG 2 – PHÍ ĐÓNG GÓI > Trạng thái | nhập |  |  |

<a id="f04-s11"></a>

## Tính giá NLBTP (nhận tử ĐP BTP)

- **Bước làm việc:** B5 Nhận giá BTP từ Điều phối; B6 GV tự tính giá BTP
- **Dòng đầu sheet:** *Nhập · Sheet: 3.BDM BTP + Danh mục BTP NCC · Chạy auto · Chạy auto · Chạy auto · Chạy auto · Nhập tay · Nhập tay · Nhập · GIÁ BTP NL=HL sp*HL Tech/Giá NL · Nhập · Nhập · Nhập · Nhập · Kiểm tra kĩ lại · Nhập · Nhập · Nhập · Nhập · Nháp · Nhá*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập | nhập |  |  |
| C | Sheet: 3.BDM BTP + Danh mục BTP NCC | nhập |  |  |
| E | Chạy auto | ghi là tính, chưa có công thức |  |  |
| F | Chạy auto | ghi là tính, chưa có công thức |  |  |
| G | Chạy auto | ghi là tính, chưa có công thức |  |  |
| H | Chạy auto | ghi là tính, chưa có công thức |  |  |
| I | Nhập tay | nhập |  |  |
| J | Nhập tay | nhập |  |  |
| K | Nhập | nhập |  |  |
| L | GIÁ BTP NL=HL sp*HL Tech/Giá NL | nhập |  |  |
| O | Nhập | nhập |  |  |
| P | Nhập | nhập |  |  |
| Q | Nhập | nhập |  |  |
| S | Nhập | nhập |  |  |
| T | Kiểm tra kĩ lại | nhập |  |  |
| U | Nhập | nhập |  |  |
| V | Nhập | nhập |  |  |
| W | Nhập | nhập |  |  |
| X | Nhập | nhập |  |  |
| Y | Nháp | nhập |  |  |
| Z | Nháp | nhập |  |  |

<a id="f04-s12"></a>

## Tính giá NLBTP (tự tính)

- **Bước làm việc:** B6 GV tự tính giá BTP
- **Dòng đầu sheet:** *THÔNG TIN SẢN PHẨM · NGUYÊN LIỆU (NL TECH) · SỐ LƯỢNG CẦN MUA · GIÁ BTP · NGUỒN & GHI CHÚ*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN SẢN PHẨM > Ngày cập nhập | nhập |  |  |
| B | THÔNG TIN SẢN PHẨM > Tên pháp lý | nhập |  |  |
| C | THÔNG TIN SẢN PHẨM > Thành phần trên nhãn | nhập |  |  |
| D | THÔNG TIN SẢN PHẨM > Hàm lượng sản phẩm (%) | nhập |  |  |
| E | NGUYÊN LIỆU (NL TECH) > NL tech | nhập |  |  |
| F | NGUYÊN LIỆU (NL TECH) > Hàm lượng tech (%) | nhập |  |  |
| G | NGUYÊN LIỆU (NL TECH) > NCC mua NL | nhập |  |  |
| H | NGUYÊN LIỆU (NL TECH) > GIÁ NLT USA (Kg/Lít) | nhập |  |  |
| I | NGUYÊN LIỆU (NL TECH) > GIÁ VNĐ (Kg/Lít) | nhập |  |  |
| J | SỐ LƯỢNG CẦN MUA > Lượng cần phối (lít/Kg) | nhập |  |  |
| K | SỐ LƯỢNG CẦN MUA > SỐ LƯỢNG MUA (KG/LÍT) | tính | `=(D5*J5)/F5` |  |
| L | SỐ LƯỢNG CẦN MUA > Lượng cần mua (chẵn bao/phuy) | nhập |  |  |
| M | SỐ LƯỢNG CẦN MUA > NCC (Lượng mua tối thiểu) | nhập |  |  |
| N | SỐ LƯỢNG CẦN MUA > Lượng tồn | nhập |  |  |
| O | GIÁ BTP > Giá NL /kg, lit | tính | `=D5*I5/F5` |  |
| P | GIÁ BTP > TÊN NCC Phí phối | nhập |  |  |
| Q | GIÁ BTP > Phí phối/ kg, lit (Tham khảo) | nhập |  |  |
| R | GIÁ BTP > Giá BTP đã gồm phí phối / kg, lit | tính | `=O5+Q5` |  |
| S | NGUỒN & GHI CHÚ > Nguồn | nhập |  |  |
| T | NGUỒN & GHI CHÚ > Ghi chú | nhập |  |  |

<a id="f04-s13"></a>

## So sánh giá NLBTP (Duyệt & Báo 

- **Bước làm việc:** B7 So sánh & sếp duyệt giá NL/BTP
- **Dòng đầu sheet:** *SO SÁNH GIÁ NL/BTP – BÁO SẾP DUYỆT – BÁO KINH DOANH*
- **Quy mô:** 22 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > STT | nhập |  |  |
| B | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Tên pháp lý | nhập |  |  |
| C | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Mã BTP | nhập |  |  |
| D | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Tên NL / hoạt chất | nhập |  |  |
| E | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > NCC NL | nhập |  |  |
| F | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Giá NL (VNĐ/kg, lít) | nhập |  |  |
| G | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Ngày báo giá NL | nhập |  |  |
| H | THÔNG TIN CHUNG (sản phẩm – NL – NCC) > Ngày NCC giữ giá đến | nhập |  |  |
| I | NHẬN TỪ ĐP BTP > Phí phối / kg, lít | lấy từ nơi khác |  |  |
| J | NHẬN TỪ ĐP BTP > Giá BTP gồm phí phối | lấy từ nơi khác |  |  |
| K | NHẬN TỪ ĐP BTP > Ngày | lấy từ nơi khác |  |  |
| L | NHẬN TỪ ĐP BTP > Ghi chú | lấy từ nơi khác |  |  |
| M | TỰ TÍNH > Phí phối / kg, lít | ghi là tính, chưa có công thức |  |  |
| N | TỰ TÍNH > Giá BTP gồm phí phối | nhập |  |  |
| O | TỰ TÍNH > Ngày | nhập |  |  |
| P | TỰ TÍNH > Ghi chú | nhập |  |  |
| Q | SO SÁNH > Chênh lệch (Tự tính − ĐP) | ghi là tính, chưa có công thức |  |  |
| R | SO SÁNH > % | nhập |  |  |
| S | SO SÁNH > Kết quả | nhập |  |  |
| T | BÁO SẾP DUYỆT > Giá đang áp dụng | nhập |  |  |
| U | BÁO SẾP DUYỆT > GV đề xuất | nhập |  |  |
| V | BÁO SẾP DUYỆT > Giá GV đề xuất | nhập |  |  |
| W | BÁO SẾP DUYỆT > Sếp duyệt | nhập |  |  |
| X | BÁO SẾP DUYỆT > Giá sếp đưa | nhập |  |  |
| Y | BÁO SẾP DUYỆT > Ngày duyệt | nhập |  |  |
| Z | BÁO SẾP DUYỆT > Ghi chú sếp | nhập |  |  |
| AA | BÁO KINH DOANH > Giá chốt báo KD | nhập |  |  |
| AB | BÁO KINH DOANH > Đã báo KD | nhập |  |  |
| AC | BÁO KINH DOANH > Ngày báo KD | nhập |  |  |
| AD | BÁO KINH DOANH > Ghi chú KD | nhập |  |  |
| AE | BÁO KINH DOANH > Cảnh báo | nhập |  |  |
| AF | BÁO KINH DOANH > Mã dòng | nhập |  |  |

<a id="f04-s14"></a>

## Bảng giá NCC GC

- **Mục đích (theo hướng dẫn):** Bảng giá theo hợp đồng / báo giá NCC GC: thời gian HĐ, trạng thái, MOQ, chiết khấu, phí phạt, công nợ, cấu thành giá (thùng, chai, nhãn, NL, phí phối, BTP…) (theo Mục lục)
- **Bước làm việc:** B10 Bảng giá NCC GC
- **Dòng đầu sheet:** *1. GC: phí phối trộn, SCGC 2. Ruột = BTP 3. BTPCT, TP · 1. Phí phạt 2. CK cho NCC 3. NCC CK cho mình · 4. Ngày công nợ*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Cập nhật bảng giá KD](#f04-s15) *(theo chữ chú trong sheet)* — Đơn giá báo: 85.176 · Nguồn: Bảng giá NCC GC
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Bảng giá NCC GC](02-1-dau-vao-gia-von.md#f02-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hang, ma ruot, so hop dong van ban
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Bảng giá NCC GC](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s9) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hang, ma ruot, so hop dong van ban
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
| H | Click chọn > Trạng thái | nhập |  |  |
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
| V | Lượng tối thiểu/ năm > Đơn giá | tính | `=R5*1.05` | 1.05 |
| W | Lượng tối thiểu/ năm > Phí phạt(%) | nhập |  |  |
| X | Lượng tối thiểu/ năm > Điều kiện phạt | nhập |  |  |
| Y | Lượng tối thiểu/ năm > NCC chiết khấu (%) | nhập |  |  |
| Z | Nhập tay > Hình thức NCC chiết khấu | nhập |  |  |
| AA | Nhập tay > Chiết khấu cho NCC | nhập |  |  |
| AB | Nhập tay > Hình thức CK cho NCC | nhập |  |  |
| AC | Nhập tay > Số ngày công nợ | nhập |  |  |
| AD | Nhập tay > Năm | tính | `=YEAR(A5)` |  |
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

<a id="f04-s15"></a>

## Cập nhật bảng giá KD

- **Mục đích (theo hướng dẫn):** Bảng giá NCC gọn để cập nhật cho KD: mỗi lần báo giá 1 dòng; đổi giá thêm dòng mới, dòng cũ chuyển "Ngưng áp dụng"; ghi giá tiền mặt / công nợ, hạn giá (theo Mục lục)
- **Bước làm việc:** B10 Bảng giá NCC GC
- **Dòng đầu sheet:** *SẢN PHẨM · NCC & HIỆU LỰC GIÁ · GIÁ (VNĐ) · ĐIỀU KIỆN THƯƠNG MẠI · THEO DÕI*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Bảng giá NCC GC](#f04-s14) *(theo chữ chú trong sheet)* — Đơn giá báo: 85.176 · Nguồn: Bảng giá NCC GC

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

<a id="f04-s16"></a>

## Tổng hợp giá TP SX-KD (dự kiến 

- **Mục đích (theo hướng dẫn):** Đối chiếu giá TP sản xuất và kinh doanh theo từng đơn hàng (dự kiến và thực tế) để kiểm tra biên giá (theo Mục lục)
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

<a id="f04-s17"></a>

## Theo dõi SL đơn hàng theo HĐ

- **Mục đích (theo hướng dẫn):** Bên trái nhập hợp đồng (Mã HĐ, SL, giá chính sách, thời hạn); bên phải nhập từng đơn KD lên → tự tính SL đã lên, SL còn lại, % thực hiện, trạng thái (theo Mục lục)
- **Bước làm việc:** B11 Theo dõi SL theo hợp đồng
- **Dòng đầu sheet:** *THEO DÕI SỐ LƯỢNG ĐƠN HÀNG KD LÊN SO VỚI HỢP ĐỒNG / CHÍNH SÁCH NCC*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > STT | nhập |  |  |
| B | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Mã HĐ | nhập |  |  |
| C | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > NCC | nhập |  |  |
| D | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Tên pháp lý | nhập |  |  |
| E | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Quy cách | nhập |  |  |
| F | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > ĐVT | nhập |  |  |
| G | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > SL theo HĐ | nhập |  |  |
| H | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Giá chính sách | nhập |  |  |
| I | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Ngày bắt đầu | nhập |  |  |
| J | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Ngày kết thúc | nhập |  |  |
| K | HỢP ĐỒNG / CHÍNH SÁCH NCC (GV nhập) > Chính sách / điều kiện | nhập |  |  |
| L | THỰC HIỆN HỢP ĐỒNG (tự tính) > SL KD đã lên | ghi là tính, chưa có công thức |  |  |
| M | THỰC HIỆN HỢP ĐỒNG (tự tính) > SL còn lại | nhập |  |  |
| N | THỰC HIỆN HỢP ĐỒNG (tự tính) > % thực hiện | nhập |  |  |
| O | THỰC HIỆN HỢP ĐỒNG (tự tính) > Số lần lên đơn | nhập |  |  |
| P | THỰC HIỆN HỢP ĐỒNG (tự tính) > Lần lên đơn gần nhất | nhập |  |  |
| Q | THỰC HIỆN HỢP ĐỒNG (tự tính) > Còn (ngày) đến hết HĐ | nhập |  |  |
| R | THỰC HIỆN HỢP ĐỒNG (tự tính) > Trạng thái | nhập |  |  |
| S | THỰC HIỆN HỢP ĐỒNG (tự tính) > Ghi chú | nhập |  |  |
| U | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > STT | nhập |  |  |
| V | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Ngày lên đơn | nhập |  |  |
| W | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Mã HĐ | nhập |  |  |
| X | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Mã đơn / PO | nhập |  |  |
| Y | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Mã HH | nhập |  |  |
| Z | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Tên pháp lý – NCC (tự) | nhập |  |  |
| AA | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > SL lên | nhập |  |  |
| AB | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Giá áp dụng | nhập |  |  |
| AC | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Thành tiền (tự) | nhập |  |  |
| AD | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > So với giá HĐ (tự) | nhập |  |  |
| AE | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > SL HĐ còn sau đơn (tự) | nhập |  |  |
| AF | ĐƠN HÀNG KD LÊN (mỗi đơn 1 dòng) > Ghi chú | nhập |  |  |

<a id="f04-s18"></a>

## Nhật ký duyệt giá

- **Mục đích (theo hướng dẫn):** Mỗi lần sếp duyệt giá ghi 1 dòng: ngày, loại, mặt hàng, NCC, giá cũ → giá duyệt, kết quả, người duyệt – để truy vết (theo Mục lục)
- **Bước làm việc:** B7 So sánh & sếp duyệt giá NL/BTP
- **Dòng đầu sheet:** *★ SHEET MỚI BỔ SUNG (29/11/2026) – nếu không dùng, xóa sheet này*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày duyệt | nhập |  |  |
| B | Loại | nhập |  |  |
| C | Mã / Tên hàng | nhập |  |  |
| D | NCC | nhập |  |  |
| E | Giá cũ | nhập |  |  |
| F | Giá GV đề xuất | nhập |  |  |
| G | Giá duyệt | nhập |  |  |
| H | Chênh lệch so giá cũ | nhập |  |  |
| I | Kết quả | nhập |  |  |
| J | Người duyệt | nhập |  |  |
| K | Sheet nguồn | nhập |  |  |
| L | Ghi chú | nhập |  |  |

<a id="f04-s19"></a>

## Nhắc việc

- **Mục đích (theo hướng dẫn):** Gõ NHAC VIEC vào 1 ô trống → tự liệt kê: dòng chờ sếp duyệt, giá NCC sắp hết hạn giữ giá, HĐ sắp hết SL / hết hạn (theo Mục lục)
- **Dòng đầu sheet:** *★ SHEET MỚI BỔ SUNG (29/11/2026) – nếu không dùng, xóa sheet này*
- **Quy mô:** 13 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Loại việc | nhập |  |  |
| C | Sheet | nhập |  |  |
| D | Dòng | nhập |  |  |
| E | Nội dung | nhập |  |  |
| F | Hạn / Ngày | nhập |  |  |
| G | Mức độ | nhập |  |  |
