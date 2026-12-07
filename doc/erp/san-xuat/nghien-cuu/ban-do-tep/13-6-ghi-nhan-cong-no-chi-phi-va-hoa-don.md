# 6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn

Nhóm: Drive QLDL (mới). Nguồn: `moi2/Drive QLDL (mới)/6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn.xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) *(theo tệp hướng dẫn)*; nhận từ [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)*; nhận từ [4. BDM thành phẩm](11-4-bdm-thanh-pham.md) *(theo tệp hướng dẫn)*; nhận từ [5. Theo dõi mua NL_BTP_VTBB (QLDL)](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md) *(theo tệp hướng dẫn)*; nhận từ [7. Đối chiếu tồn kho](14-7-doi-chieu-ton-kho.md) *(theo tệp hướng dẫn)*; chuyển cho [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL)](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md) *(theo tệp hướng dẫn)*; chuyển cho [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)*

## Mục lục

- [Mục Lục](#f13-s0)
- [NHẬP-XUẤT TP](#f13-s1)
- [ Công nợ TP đóng gói](#f13-s2)
- [CN (Thành phẩm - Phí đóng gói)](#f13-s3)
- [CN Phí phối](#f13-s4)
- [Theo dõi hiện trạng hoá đơn](#f13-s5)
- [TỔNG HỢP CÔNG NỢ NCC](#f13-s6)
- [CN XLSC](#f13-s7)
- [Chi Phí hao hụt- lưu kho-CP khá](#f13-s8)
- [Chi phí hao hụt](#f13-s9)
- [Biên bản hao hụt](#f13-s10)
- [Phiếu in xuất bán TP](#f13-s11)
- [CN chiết khấu và phí phạt NCC](#f13-s12)
- [CN VTBB, NL, BTP](#f13-s13)
- [Form in YC xuất HĐ NCC](#f13-s14)

<a id="f13-s0"></a>

## Mục Lục

- **Mục đích (theo hướng dẫn):** Danh sách sheet, bấm để mở
- **Bước · loại nghiệp vụ:** Tra cứu
- **Dòng đầu sheet:** *STT · TÊN QUY TRÌNH · GẮN LINK · Loại Nghiệp vụ · NỘI DUNG THỰC HIỆN · Ghi Chú · Nguồn lấy thông tin*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN QUY TRÌNH | nhập |  |  |
| C | GẮN LINK | nhập |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | NỘI DUNG THỰC HIỆN | nhập |  |  |
| F | Ghi Chú | nhập |  |  |
| G | Nguồn lấy thông tin | nhập |  |  |

<a id="f13-s1"></a>

## NHẬP-XUẤT TP

- **Mục đích (theo hướng dẫn):** Chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B6 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"*
- **Quy mô:** 17 dòng có chữ; dòng tiêu đề cột: 6.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo chữ chú trong sheet)* — Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"
- **Cấp dữ liệu cho:**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › CN XLSC](#f13-s7) *(theo chữ chú trong sheet)* — Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"
- **Liên quan (đoán):**
  - [2. Đầu vào nội bộ QLDL › XUẤT NHẬP TP](09-2-dau-vao-noi-bo-qldl.md#f09-s16) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
  - [4. BDM thành phẩm › XUẤT NHẬP TP](11-4-bdm-thanh-pham.md#f11-s3) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › NHẬP-XUẤT TP](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > STT | nhập |  |  |
| B | Nhập > Ngày | nhập |  |  |
| C | Nhập > Số phiếu | nhập |  |  |
| D | Nhập > Mã đơn hàng (PO) | nhập |  |  |
| E | Nhập > Trạng thái đơn hàng | nhập |  |  |
| F | Nhập > THƯƠNG HIỆU | nhập |  |  |
| G | Nhập > Kho xuất | nhập |  |  |
| H | Nhập > Kho nhận | nhập |  |  |
| I | Nhập > Trạng thái | nhập |  |  |
| J | Nhập > Ghi chú | nhập |  |  |
| K | Công thức > Mã HH | nhập |  |  |
| L | Công thức > Tên | nhập |  |  |
| M | Công thức > Pháp lý | nhập |  |  |
| N | Công thức > ĐVT | nhập |  |  |
| O | Công thức > SL SP/thùng | nhập |  |  |
| P | Công thức > SL thành phẩm (thùng) | nhập |  |  |
| Q | Nhập > Sl thành phẩm (chai/gói) | nhập |  |  |
| R | Nhập > Mã lô | nhập |  |  |
| S | Nhập > Số hoá đơn | nhập |  |  |
| T | Nhập > Ngày sản xuất (NSX) | nhập |  |  |
| U | Công thức > Hạn sử dụng | nhập |  |  |
| V | Công thức > HSD còn lại (ngày) | nhập |  |  |
| W | Nhập > Ngày gửi mẫu Lab | nhập |  |  |
| X | Nhập > Ngày Lab phản hồi mẫu | nhập |  |  |
| Y | Nhập > Kết quả Lab (Ngoại dạng , màu sắc, trọng lượng, thể tích) | nhập |  |  |
| Z | Nhập > Biển số | nhập |  |  |
| AA | Nhập > Tài xế | nhập |  |  |

<a id="f13-s2"></a>

##  Công nợ TP đóng gói

- **Mục đích (theo hướng dẫn):** Giá NCC GC gửi theo từng đơn hàng xác nhận lại sau khi nhận đơn · Nguồn: 4. BDM thành phẩm
- **Bước · loại nghiệp vụ:** B6 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Từ cột A -> Y chạy từ drive 4. BDM thành phẩm sheet " Công nợ TP đóng gói"*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [4. BDM thành phẩm](11-4-bdm-thanh-pham.md) *(theo tệp hướng dẫn)* — Giá NCC GC gửi theo từng đơn hàng xác nhận lại sau khi nhận đơn · Nguồn: 4. BDM thành phẩm
  - [4. BDM thành phẩm](11-4-bdm-thanh-pham.md) *(theo chữ chú trong sheet)* — Từ cột A -> Y chạy từ drive 4. BDM thành phẩm sheet " Công nợ TP đóng gói"
  - [4. BDM thành phẩm ›  Công nợ TP đóng gói](11-4-bdm-thanh-pham.md#f11-s7) *(theo chữ chú trong sheet)* — Từ cột A -> Y chạy từ drive 4. BDM thành phẩm sheet " Công nợ TP đóng gói"
- **Liên quan (đoán):**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › CN XLSC](#f13-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma chung tu misa, ma hang, so hoa don
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Drive 4. > STT | nhập |  |  |
| B | Drive 4. > A - Chuỗi gốc | nhập |  |  |
| C | Drive 4. > Mã SP | nhập |  |  |
| D | Drive 4. > Tên SP | nhập |  |  |
| E | Drive 4. > Quy cách | nhập |  |  |
| F | Drive 4. > Đơn vị | nhập |  |  |
| G | Drive 4. > Mã Hàng | nhập |  |  |
| H | Drive 4. > Mã HH | nhập |  |  |
| I | Drive 4. > Số lượng | nhập |  |  |
| J | Drive 4. > Đơn giá | nhập |  |  |
| K | Drive 4. > Thành tiền | nhập |  |  |
| L | Drive 4. > Ngày nhận đơn NCC | nhập |  |  |
| M | Drive 4. > Mã đơn đơn hàng (PO) | nhập |  |  |
| N | Drive 4. > Mã số chính sách giá | nhập |  |  |
| O | Drive 4. > Ngày gửi đơn NCC | nhập |  |  |
| P | Drive 4. > Loại chai/túi | nhập |  |  |
| Q | Drive 4. > Đơn giá Ruột NCC gửi | nhập |  |  |
| R | Drive 4. > Đơn giá đóng gói | nhập |  |  |
| S | Drive 4. > Phí khác 1 | nhập |  |  |
| T | Drive 4. > Phí khác 2 | nhập |  |  |
| U | Drive 4. > Phí khác 3 | nhập |  |  |
| V | Drive 4. > Làm tròn | nhập |  |  |
| W | Drive 4. > Tổng giá bên mình tính | nhập |  |  |
| X | Drive 4. > Check đơn giá + mã HH | nhập |  |  |
| Y | Drive 4. > Ghi chú | nhập |  |  |
| AA | Drive 4. > LOẠI CÔNG NỢ | nhập |  |  |
| AB | Nhập tay > Mã chứng từ Misa | nhập |  |  |
| AC | Nhập tay > SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| AD | Nhập tay > HÌNH THỨC TT | nhập |  |  |
| AE | Nhập tay > SỐ HOÁ ĐƠN | nhập |  |  |
| AF | Nhập tay > CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s3"></a>

## CN (Thành phẩm - Phí đóng gói)

- **Mục đích (theo hướng dẫn):** Theo dõi công nợ thành phẩm và phí đóng gói với NCC
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *Ngày sẵn kho NCC · LOẠI CÔNG NỢ · Số phiếu · Tên nhà cung cấp · Mã (HH) · Tên sản phẩm (HH) · Cấu thành nội bộ · Cấu thành thuế · Loại hoá đơn cần lấy · Mã Đơn hàng KD · Công ty xuất hoá đơn · Công ty nhận hoá đơn · Số hoá đơn · Tên trên ho*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày sẵn kho NCC | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | Số phiếu | nhập |  |  |
| D | Tên nhà cung cấp | nhập |  |  |
| E | Mã (HH) | nhập |  |  |
| F | Tên sản phẩm (HH) | nhập |  |  |
| G | Cấu thành nội bộ | nhập |  |  |
| H | Cấu thành thuế | nhập |  |  |
| I | Loại hoá đơn cần lấy | nhập |  |  |
| J | Mã Đơn hàng KD | nhập |  |  |
| K | Công ty xuất hoá đơn | nhập |  |  |
| L | Công ty nhận hoá đơn | nhập |  |  |
| M | Số hoá đơn | nhập |  |  |
| N | Tên trên hoá đơn | nhập |  |  |
| O | DVT | nhập |  |  |
| P | Số lượng | nhập |  |  |
| Q | Đơn giá | nhập |  |  |
| R | Thành tiền | nhập |  |  |
| S | VAT | nhập |  |  |
| T | Thành tiền gồm VAT | nhập |  |  |
| U | Ngày nhận hoá đơn | nhập |  |  |
| V | Trạng thái lấy hoá đơn | nhập |  |  |
| W | Công ty cấu thành | nhập |  |  |
| X | Công ty nhận hoá đơn từ NCC | nhập |  |  |
| Y | Dòng hoá đơn | nhập |  |  |
| Z | XÁC NHẬN TRƯỞNG BP | nhập |  |  |
| AA | TRẠNG THÁI | nhập |  |  |
| AB | Ngày ký HĐ | nhập |  |  |
| AC | GHI CHÚ | nhập |  |  |

<a id="f13-s4"></a>

## CN Phí phối

- **Mục đích (theo hướng dẫn):** Theo dõi và đối chiếu công nợ phí phối trộn với NCC lấy từ Đơn hàng TP+Đơn hàng phối NL/BTP
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Bước làm việc:** B6 Ghi nhận công nợ, chi phí, hóa đơn
- **Dòng đầu sheet:** *STT · LOẠI CÔNG NỢ · Số chứng từ Misa · Mã NCC · Tên NCC · Ngày ghi nhận · Mã sản phẩm · Tên sản phẩm · Màu · Dòng công thức · Số lô · Đơn vị tính · Số lượng · Đơn giá chưa VAT · VAT (%) · Đơn giá có VAT · Tổng thành tiền · Số ngày công nợ *
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | Số chứng từ Misa | nhập |  |  |
| D | Mã NCC | nhập |  |  |
| E | Tên NCC | nhập |  |  |
| F | Ngày ghi nhận | nhập |  |  |
| G | Mã sản phẩm | nhập |  |  |
| H | Tên sản phẩm | nhập |  |  |
| I | Màu | nhập |  |  |
| J | Dòng công thức | nhập |  |  |
| K | Số lô | nhập |  |  |
| L | Đơn vị tính | nhập |  |  |
| M | Số lượng | nhập |  |  |
| N | Đơn giá chưa VAT | nhập |  |  |
| O | VAT (%) | nhập |  |  |
| P | Đơn giá có VAT | nhập |  |  |
| Q | Tổng thành tiền | nhập |  |  |
| R | Số ngày công nợ (tính từ ngày ghi nhận) | nhập |  |  |
| S | Hình thức thanh toán | nhập |  |  |
| T | Số hoá đơn | nhập |  |  |
| U | Tên trên hoá đơn | nhập |  |  |
| V | Chính sách thanh toán | nhập |  |  |
| W | Ghi chú | nhập |  |  |

<a id="f13-s5"></a>

## Theo dõi hiện trạng hoá đơn

- **Mục đích (theo hướng dẫn):** Xử lý và theo dõi số lượng hóa đơn cần lấy, đã lấy và còn thiếu theo từng đơn hàng
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Bước làm việc:** B6 Ghi nhận công nợ, chi phí, hóa đơn
- **Dòng đầu sheet:** *THEO DÕI SỐ LƯỢNG ĐÃ LẤY HÓA ĐƠN*
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.2 ĐP VTBB](29-danh-gia-ngung-hop-tac-ncc.md#f29-s3) *(theo chữ chú trong sheet)* — Nguồn: 5. Theo dõi mua NL/BTP/VTBB; 6. Ghi nhận Công nợ › Theo dõi hiện trạng hoá đơn
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.3 ĐP NL-BTP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s4) *(theo chữ chú trong sheet)* — Nguồn: 5. Theo dõi mua NL/BTP/VTBB; 6. Ghi nhận Công nợ › Theo dõi hiện trạng hoá đơn

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | Mã đơn, mã yc phối, mã sự cố | nhập |  |  |
| D | NCC | nhập |  |  |
| E | Mã | nhập |  |  |
| F | Tên | nhập |  |  |
| G | Đơn vị tính | nhập |  |  |
| H | SL mua/ phát sinh | nhập |  |  |
| I | SL đã lấy hóa đơn | nhập |  |  |
| J | SL còn lại chưa lấy hóa đơn | nhập |  |  |
| K | Ghi chú | nhập |  |  |
| L | Số hóa đơn | nhập |  |  |
| N | Deadline | nhập |  |  |

<a id="f13-s6"></a>

## TỔNG HỢP CÔNG NỢ NCC

- **Mục đích (theo hướng dẫn):** Tổng hợp các loại công nợ từ các sheet: CN Phí phối CN (Thành phẩm - Phí đóng gói) CN phí lưu kho, hao hụt, khác Chi Phí Xử Lý THỰC TẾ CN XLSC CN mua NL, BTP, VTBB CN chiết khấu và phí phạt NCC
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *Dương: trả NCC Âm: thu NCC*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 2.
- **Cấp dữ liệu cho:**
  - [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) › TỔNG HỢP CÔNG NỢ NCC (NỘI BỘ)](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s4) *(theo chữ chú trong sheet)* — chạy từ 6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn sheet " TỔNG HỢP CÔNG NỢ NCC"

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | SỐ CHỨNG TỪ MISA | nhập |  |  |
| D | MÃ NCC | nhập |  |  |
| E | TÊN NCC | nhập |  |  |
| F | NGÀY GHI NHẬN | nhập |  |  |
| G | Dương: trả NCC Âm: thu NCC > SỐ TIỀN | nhập |  |  |
| H | Dương: trả NCC Âm: thu NCC > SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| I | Dương: trả NCC Âm: thu NCC > HÌNH THỨC TT | nhập |  |  |
| J | Dương: trả NCC Âm: thu NCC > SỐ HOÁ ĐƠN (nếu có) | nhập |  |  |
| K | Dương: trả NCC Âm: thu NCC > CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s7"></a>

## CN XLSC

- **Mục đích (theo hướng dẫn):** Theo dõi công nợ và giá trị hàng hóa trả lại NCC. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Bước làm việc:** B6 Ghi nhận công nợ, chi phí, hóa đơn
- **Dòng đầu sheet:** *Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Theo dõi công nợ và giá trị hàng hóa trả lại NCC. · Nguồn: 2. Đầu vào nội bộ QLDL
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo chữ chú trong sheet)* — Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › NHẬP-XUẤT TP](#f13-s1) *(theo chữ chú trong sheet)* — Chạy từ drive 2. Đầu vào nội bộ QLDL sheet " NHẬP-XUẤT TP"
- **Liên quan (đoán):**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn ›  Công nợ TP đóng gói](#f13-s2) *(đoán theo cột khóa chung)* — cùng cột khóa: ma chung tu misa, ma hang, so hoa don

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Ngày cập nhật | nhập |  |  |
| C | Mã sự cố | nhập |  |  |
| D | Mã hàng | nhập |  |  |
| E | Tên hàng | nhập |  |  |
| F | Phương án kết luận | nhập |  |  |
| H | Tổng số tiền phát sinh | nhập |  |  |
| I | BP chịu chi phí | nhập |  |  |
| J | Phân bổ số tiền theo BP chịu chi phí | nhập |  |  |
| K | Loại chi phí | nhập |  |  |
| L | Hình thức thu chi phí | nhập |  |  |
| M | Trạng thái | nhập |  |  |
| N | Link xác nhận | nhập |  |  |
| P | Nhập tay > LOẠI CÔNG NỢ | nhập |  |  |
| Q | Nhập tay > Mã chứng từ Misa | nhập |  |  |
| R | Nhập tay > SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| S | Nhập tay > HÌNH THỨC TT | nhập |  |  |
| T | Nhập tay > SỐ HOÁ ĐƠN | nhập |  |  |
| U | Nhập tay > CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s8"></a>

## Chi Phí hao hụt- lưu kho-CP khá

- **Mục đích (theo hướng dẫn):** Theo dõi và đối chiếu chi phí lưu kho, hao hụt nguyên liệu, BTP tại NCC. Theo dõi các khoản chi phí phát sinh không có hóa đơn từ NCC. · Nguồn: 7. Đối chiếu tồn kho, công nợ
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *STT · LOẠI CÔNG NỢ · SỐ CHỨNG TỪ MISA · MÃ NCC · TÊN NCC · NGÀY GHI NHẬN · Diễn giải chi phí · SỐ TIỀN · SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) · HÌNH THỨC TT · SỐ HOÁ ĐƠN · CHÍNH SÁCH THANH TOÁN*
- **Quy mô:** 22 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [7. Đối chiếu tồn kho](14-7-doi-chieu-ton-kho.md) *(theo tệp hướng dẫn)* — Theo dõi và đối chiếu chi phí lưu kho, hao hụt nguyên liệu, BTP tại NCC. Theo dõi các khoản chi phí phát sinh không có hóa đơn từ NCC. · Ngu

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | SỐ CHỨNG TỪ MISA | nhập |  |  |
| D | MÃ NCC | nhập |  |  |
| E | TÊN NCC | nhập |  |  |
| F | NGÀY GHI NHẬN | nhập |  |  |
| G | Diễn giải chi phí | nhập |  |  |
| H | SỐ TIỀN | nhập |  |  |
| I | SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| J | HÌNH THỨC TT | nhập |  |  |
| K | SỐ HOÁ ĐƠN | nhập |  |  |
| L | CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s9"></a>

## Chi phí hao hụt

- **Mục đích (theo hướng dẫn):** Theo dõi và đối chiếu chi phí lưu kho, hao hụt nguyên liệu, BTP tại NCC. Theo dõi các khoản chi phí phát sinh không có hóa đơn từ NCC. (theo Mục lục)
- **Dòng đầu sheet:** *PHIẾU XÁC ĐỊNH CHI PHÍ HAO HỤT*
- **Quy mô:** 35 dòng có chữ; dòng tiêu đề cột: 11.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > STT | nhập |  |  |
| B | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > Mã hàng / Nội dung | nhập |  |  |
| C | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > ĐVT | nhập |  |  |
| D | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > SL hao hụt | nhập |  |  |
| E | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > Đơn giá | nhập |  |  |
| F | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > Thành tiền | nhập |  |  |
| G | 2. BẢNG TÍNH CHI PHÍ HAO HỤT > Căn cứ đơn giá | nhập |  |  |

<a id="f13-s10"></a>

## Biên bản hao hụt

- **Dòng đầu sheet:** *BIÊN BẢN XÁC NHẬN HAO HỤT*
- **Quy mô:** 29 dòng có chữ; dòng tiêu đề cột: 15.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 2. CHI TIẾT HÀNG HÓA HAO HỤT > STT | nhập |  |  |
| B | 2. CHI TIẾT HÀNG HÓA HAO HỤT > Mã hàng | nhập |  |  |
| C | 2. CHI TIẾT HÀNG HÓA HAO HỤT > Tên hàng / Quy cách | nhập |  |  |
| D | 2. CHI TIẾT HÀNG HÓA HAO HỤT > ĐVT | nhập |  |  |
| E | 2. CHI TIẾT HÀNG HÓA HAO HỤT > SL theo chứng từ | nhập |  |  |
| F | 2. CHI TIẾT HÀNG HÓA HAO HỤT > SL thực tế | nhập |  |  |
| G | 2. CHI TIẾT HÀNG HÓA HAO HỤT > SL hao hụt | nhập |  |  |
| H | 2. CHI TIẾT HÀNG HÓA HAO HỤT > Tỷ lệ hao hụt | nhập |  |  |

<a id="f13-s11"></a>

## Phiếu in xuất bán TP

- **Dòng đầu sheet:** *Đơn vị:*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 9.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Khoản mục chi phí: > STT | nhập |  |  |
| B | Khoản mục chi phí: > Mã | nhập |  |  |
| C | Khoản mục chi phí: > Tên hàng | nhập |  |  |
| D | Khoản mục chi phí: > ĐVT | nhập |  |  |
| E | Khoản mục chi phí: > Số lượng | tính | `=sum(E10)` |  |
| F | Khoản mục chi phí: > Ghi chú | nhập |  |  |

<a id="f13-s12"></a>

## CN chiết khấu và phí phạt NCC

- **Mục đích (theo hướng dẫn):** Theo dõi, đối chiếu các khoản chiết khấu và phí phạt với NCC. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *- Áp dụng cho NCC An Nông (chỉ lấy dữ liệu hàng tính công nợ - hàng mới/mẫu) - Lấy từ sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động, thống kê trên từng đơ*
- **Quy mô:** 17 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Theo dõi, đối chiếu các khoản chiết khấu và phí phạt với NCC. · Nguồn: 2. Đầu vào nội bộ QLDL
  - chưa rõ: sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động *(theo chữ chú trong sheet)* — - Áp dụng cho NCC An Nông (chỉ lấy dữ liệu hàng tính công nợ - hàng mới/mẫu) - Lấy từ sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động, t
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 6. Ghi nhận Công nợ › CN chiết khấu và phí phạt NCC; 4. BDM thành phẩm › Phiếu in chiết khấu, Phiếu in phí phạt
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 6. Chính sách NCC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT LSX | ghi là tính, chưa có công thức |  |  |
| B | Mã NCC | nhập |  |  |
| C | Tên NCC | nhập |  |  |
| D | Ngày hạch toán | nhập |  |  |
| E | Mã hàng | nhập |  |  |
| F | Tên hàng | nhập |  |  |
| G | P/T | nhập |  |  |
| H | Tên Pháp Lý | nhập |  |  |
| I | Thương hiệu | nhập |  |  |
| J | ĐVT | nhập |  |  |
| K | Thể tích quy đổi (g/ml) | nhập |  |  |
| L | Thể tích trên nhãn | nhập |  |  |
| M | Số Lượng Nhập theo ĐVT | nhập |  |  |
| N | Mã đơn đặt hàng | nhập |  |  |
| O | Mã BTP | nhập |  |  |
| P | Ngày gửi đơn | nhập |  |  |
| Q | Ngày tiếp nhận đơn NCC | nhập |  |  |
| R | Ghi chú | nhập |  |  |
| S | Ngày sản xuất | nhập |  |  |
| T | Thành phẩm/ Cấu thành (Nội Bộ) | nhập |  |  |
| U | Thành phẩm/ Cấu thành (Thuế) | nhập |  |  |
| V | SL TP | tính | `=M6` |  |
| W | Đơn giá CÔNG NỢ NCC | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!R:R,
      ('6. Chính sách NCC'!J:J=UPPER(H6))*
      ('6. Chính sách NCC'!P:P=L6)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
          VALUE(LEFT('6. Chính sách NCC'!B"&":B,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
              VALUE(LEFT('6. Chính sách NCC'!B:B,2)),
              1
            ),
            ('6. Chín` |  |
| X | CHIẾT KHẤU / Chính sách chiết khấu | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!Y:Y,
      ('6. Chính sách NCC'!J:J=UPPER(H6))*
      ('6. Chính sách NCC'!P:P=L6)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
          VALUE(LEFT('6. Chính sách NCC'!B"&":B,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
              VALUE(LEFT('6. Chính sách NCC'!B:B,2)),
              1
            ),
            ('6. Chín` |  |
| Y | Thành tiền chiết khấu | tính | `=if(OR(H6="COCHAY 200SL",H6="USASTANO 500WP"),X6*V6,V6*W6*X6)` |  |
| Z | PHÍ PHẠT / Phí phạt dự trù | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!W:W,
      ('6. Chính sách NCC'!J:J=UPPER(H6))*
      ('6. Chính sách NCC'!P:P=L6)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
          VALUE(LEFT('6. Chính sách NCC'!B"&":B,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!B:B,4)),
              VALUE(LEFT('6. Chính sách NCC'!B:B,2)),
              1
            ),
            ('6. Chín` |  |
| AA | Thành tiền phí phạt | tính | `=if(OR(H6="COCHAY 200SL",H6="USASTANO 500WP"),V6*Z6,V6*W6*Z6)` |  |
| AB | Tổng chi phí | tính | `=AA6+Y6` |  |
| AC | Ghi chú | nhập |  |  |
| AE | Nhập tay > LOẠI CÔNG NỢ | nhập |  |  |
| AF | Nhập tay > SỐ CHỨNG TỪ MISA | nhập |  |  |
| AG | Nhập tay > SỐ TIỀN | nhập |  |  |
| AH | Nhập tay > SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| AI | Nhập tay > HÌNH THỨC TT | nhập |  |  |
| AJ | Nhập tay > SỐ HOÁ ĐƠN | nhập |  |  |
| AK | Nhập tay > CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s13"></a>

## CN VTBB, NL, BTP

- **Mục đích (theo hướng dẫn):** Dữ liệu QLDL trực tiếp mua và theo dõi xử lý · Nguồn: 5. Theo dõi mua NL/BTP/VTBB (QLDL)
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *STT · Ngày tiếp nhận · Ngày yêu cầu có hàng · Ngày dự kiến nhận tại kho · Ngày nhận thực tế · Bộ phận/Cá nhân đặt hàng · Pháp lý lấy hóa đơn · NSPT · NCC VTBB/NL · Mã đơn Misa · Phân loại VTBB/NL · Mã VTBB/NL · Tên · Xuất xứ/ Thông số kỹ th*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [5. Theo dõi mua NL_BTP_VTBB (QLDL)](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md) *(theo tệp hướng dẫn)* — Dữ liệu QLDL trực tiếp mua và theo dõi xử lý · Nguồn: 5. Theo dõi mua NL/BTP/VTBB (QLDL)
- **Liên quan (đoán):**
  - [5. Theo dõi mua NL_BTP_VTBB (QLDL) › Tiến độ mua, trả hàng](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s1) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma hh, ma vtbb nl, so hoa don
  - [4. XUẤT NHẬP TỒN - VTBB › DATA THU MUA TRẢ KQ](23-4-xuat-nhap-ton-vtbb.md#f23-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma vtbb nl, so hoa don
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 1. DATA CHUNG, 2. DATA NL, VTBB, REF

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Ngày tiếp nhận | nhập |  |  |
| C | Ngày yêu cầu có hàng | tính | `=B5+18` (+1 mẫu khác) | 15, 18 |
| D | Ngày dự kiến nhận tại kho | tính | `=B5+20` | 20 |
| E | Ngày nhận thực tế | nhập |  |  |
| F | Bộ phận/Cá nhân đặt hàng | nhập |  |  |
| G | Pháp lý lấy hóa đơn | nhập |  |  |
| H | NSPT | nhập |  |  |
| I | NCC VTBB/NL | nhập |  |  |
| J | Mã đơn Misa | nhập |  |  |
| K | Phân loại VTBB/NL | nhập |  |  |
| L | Mã VTBB/NL | nhập |  |  |
| M | Tên | tính | `=IFERROR(_xlfn.XLOOKUP(L5,'2. DATA NL, VTBB'!C:C,'2. DATA NL, VTBB'!D:D),"")` |  |
| N | Xuất xứ/ Thông số kỹ thuật/ chất liệu | nhập |  |  |
| O | Tên trên hóa đơn VTBB/NL | tính | `=IFERROR( _xlfn.XLOOKUP(L5,'2. DATA NL, VTBB'!C:C,'2. DATA NL, VTBB'!E:E),"")` |  |
| P | Trạng thái | nhập |  |  |
| Q | NCC có sẵn hàng | nhập |  |  |
| R | Kho nhận | nhập |  |  |
| S | Số lượng đặt NCC | nhập |  |  |
| T | Số lượng đã nhận | nhập |  |  |
| U | Đơn giá | nhập |  |  |
| V | VAT | nhập |  |  |
| W | Thành tiền đơn hàng | tính | `=(U5*S5)+V5*(U5*S5)` |  |
| X | Yêu cầu khác | nhập |  |  |
| Y | Ngày đặt hàng NCC | nhập |  |  |
| Z | Số hóa đơn | nhập |  |  |
| AA | Số lần nhận | nhập |  |  |
| AB | Chi tiết tiến độ, ghi chú khác | nhập |  |  |
| AC | Số ngày có hàng theo quy định | tính | `=IFERROR(INDEX( SORT(FILTER(
        {'1. DATA CHUNG'!$J$4:$J$105 , '1. DATA CHUNG'!$L$4:$L$105}, (TRIM('1. DATA CHUNG'!$I$4:$I$105)=TRIM(K5)) * IF(COUNTIFS('1. DATA CHUNG'!$I$4:$I$105,K5,'1. DATA CHUNG'!$M$4:$M$105,Q5), '1. DATA CHUNG'!$M$4:$M$105=Q5, 1) "&"* ('1. DATA CHUNG'!$L$4:$L$105<=TODAY()) ),   2, 0),  1, 1), 
  IFERROR( INDEX(FILTER('1. DATA CHUNG'!$J$4:$J$105, (TRIM('1. DATA CHUNG'!$I$4:$I$105)=TRIM(K5)) * IF(COUNTIFS('1. DATA CHUNG'!$I$4:$I$105,K5,'1. DATA CHUNG'!$M$4:$M$105,Q5), '1.` |  |
| AD | Ngày quy định | tính | `=IFERROR( IF(OR(B5="", AC5="0"), "",B5+AC5),"")` |  |
| AE | Đơn giá/ĐVT vận chuyển | nhập |  |  |
| AF | Thành tiền vận chuyển | tính | `=AO5*AE5` |  |
| AG | CL NGÀY NCC DỰ KIẾN - NGÀY NHẬN HÀNG | tính | `=IFERROR( IF(OR(D5="", E5=""), "", D5-E5),"")` |  |
| AH | CL NGÀY QUY ĐỊNH - NGÀY NHẬN HÀNG | tính | `=IFERROR( IF(OR(AD5="", E5=""), "", AD5-E5),"")` |  |
| AI | CL NGÀY QUY ĐỊNH - NGÀY KD YÊU CẦU | tính | `=IF(OR(AD5="", C5=""), "",AD5-C5)` |  |
| AJ | Tháng | tính | `=IF(B5="", "", TEXT(B5, "mm/yyyy"))` |  |
| AK | Mã HH | tính | `=IFERROR(_xlfn.XLOOKUP(L5,#REF!,'2. DATA NL, VTBB'!A:A),"")` |  |
| AL | Tên VTBB/NL/BTP trên hóa đơn | tính | `=if(left(L5,2)="NH","Nhãn "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,6,0)&" "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,7,0)&" "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,12,0),IF(left(L5,2)="NT","Túi "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,6,0)&" "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,7,0)&" "&VLOOKUP(AK5,'2. DATA NL, VTBB'!$K:$X,12,0),if(LEFT(L5,2)="ND"," Nhãn dán thùng 20x8cm ",if(LEFT(L5,2)="TH","Thùng carton 5 lớp"," "))))` | 12 |
| AM | Công nợ sản phẩm | nhập |  |  |
| AN | Thông tin đơn vị vận chuyển / Đơn vị vận chuyển | nhập |  |  |
| AO | Số lượng gửi vận chuyển | tính | `=S5/100` | 100 |
| AP | ĐVT vận chuyển | nhập |  |  |
| AQ | Số lượng yêu cầu | nhập |  |  |
| AR | ĐVT | nhập |  |  |
| AS | Chi phí vận chuyển | nhập |  |  |
| AT | Công nợ vận chuyển | nhập |  |  |
| AU | Thông tin và kết quả từ Lab / Ngày gửi mẫu Lab | nhập |  |  |
| AV | Ngày Lab phản hồi mẫu | nhập |  |  |
| AW | Kết quả Lab | nhập |  |  |
| AX | Theo dõi quá trình đổi trả / Ngày tiếp nhận | nhập |  |  |
| AY | Ngày dự kiến trả | nhập |  |  |
| AZ | Phương án | nhập |  |  |
| BA | Lý do đổi trả | nhập |  |  |
| BB | Phương án chi tiết (hàng hoá, hoá đơn, công nợ, hồ sơ,...) | nhập |  |  |
| BC | Tiến độ xử lý | nhập |  |  |
| BD | Ngày thực trả hàng | nhập |  |  |
| BF | LOẠI CÔNG NỢ | nhập |  |  |
| BG | SỐ CHỨNG TỪ MISA | nhập |  |  |
| BH | NGÀY GHI NHẬN | nhập |  |  |
| BI | SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| BJ | HÌNH THỨC TT | nhập |  |  |
| BK | CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f13-s14"></a>

## Form in YC xuất HĐ NCC

- **Mục đích (theo hướng dẫn):** Tổng hợp thông tin đơn hàng, số lượng và giá trị thành phẩm để lập thông tin in hóa đơn.
- **Bước · loại nghiệp vụ:** B6 · Xử lý
- **Dòng đầu sheet:** *DANH SÁCH NHẬN HOÁ ĐƠN · Ngày lấy hóa đơn · Loại · Thành phẩm · Thương hiệu · DEGO*
- **Quy mô:** 23 dòng có chữ; dòng tiêu đề cột: 1.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 2. DS HOÁ ĐƠN ĐG, TP

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | DANH SÁCH NHẬN HOÁ ĐƠN | tính | `="Hà Long -----> "&M1` (+1 mẫu khác) |  |
| B | (không tên) | tính | `=IF(C4="","",$I$1)` (+1 mẫu khác) |  |
| C | (không tên) | tính | `=IF($K$1="Thành phẩm",
   FILTER(
      {'2. DS HOÁ ĐƠN ĐG, TP'!AU:AU,'2. DS HOÁ ĐƠN ĐG, TP'!N:N,'2. DS HOÁ ĐƠN ĐG, TP'!AE:AE,'2. DS HOÁ ĐƠN ĐG, TP'!AH:AH},'2. DS HOÁ ĐƠN ĐG, TP'!B:B=$I$1,'2. DS HOÁ ĐƠN ĐG, TP'!AU:AU<>"",'2. DS HOÁ ĐƠN ĐG, TP'!AL:AL=$M"&"$1,'2. DS HOÁ ĐƠN ĐG, TP'!AJ:AJ="OK"` |  |
| G | (không tên) | tính | `=IF(C4="","",F4*E4)` (+3 mẫu khác) |  |
| H | Ngày lấy hóa đơn | nhập |  |  |
| J | Loại | nhập |  |  |
| K | Thành phẩm | nhập |  |  |
| L | Thương hiệu | nhập |  |  |
| M | DEGO | nhập |  |  |
