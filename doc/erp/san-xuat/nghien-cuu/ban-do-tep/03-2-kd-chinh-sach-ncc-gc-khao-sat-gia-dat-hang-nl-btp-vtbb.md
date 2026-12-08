# 2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB

Nhóm: Drive QL Giá vốn. Nguồn: `moi2/Drive QL Giá vốn/2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB.xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo tệp hướng dẫn)*; nhận từ [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) *(theo tệp hướng dẫn)*

## Mục lục

- [Mục Lục](#f03-s0)
- [Tổng Pháp Lý](#f03-s1)
- [Phân tích TP (Nhu cầu BTPVTBB)](#f03-s2)
- [KHẢO SÁT CÔNG NGHỆ  VTBB](#f03-s3)
- [Khảo sát NLBTPVTBB KD](#f03-s4)
- [Thông tin trả kết quả NLBTPVTBB](#f03-s5)
- [YC mua NLBTP](#f03-s6)
- [YC mua VTBB](#f03-s7)
- [Thông tin NCC GC](#f03-s8)
- [Chính sách BTP và TP NCC GC](#f03-s9)
- [Tồn kho chi tiết BTP SX](#f03-s10)
- [Tồn kho tổng BTP SX](#f03-s11)
- [Tồn kho chi tiết VTBB SX](#f03-s12)
- [Tồn kho tổng VTBB SX](#f03-s13)
- [Phí Lưu kho NCC GC (Hàng Tháng)](#f03-s14)

<a id="f03-s0"></a>

## Mục Lục

- **Dòng đầu sheet:** *STT · TÊN SHEET · GẮN LINK · Loại Nghiệp vụ · NỘI DUNG THỰC HIỆN · Ghi chú · Nguồn lấy thông tin*
- **Quy mô:** 15 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN SHEET | nhập |  |  |
| C | GẮN LINK | nhập |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | NỘI DUNG THỰC HIỆN | ghi là tính, chưa có công thức |  |  |
| F | Ghi chú | nhập |  |  |
| G | Nguồn lấy thông tin | nhập |  |  |

<a id="f03-s1"></a>

## Tổng Pháp Lý

- **Mục đích (theo hướng dẫn):** Tra cứu danh mục pháp lý sản phẩm (tên pháp lý, số công bố, thời hạn) – dùng khi KD phân tích TP và chọn sản phẩm (theo Mục lục)
- **Dòng đầu sheet:** *Chạy tổng từ 2.1 + 2.2 · Nếu nhiều đơn vị được nhận uỷ quyền thì thành nhiều dòng*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Phân loại | nhập |  |  |
| C | Tên pháp lý | nhập |  |  |
| D | Công thức pháp lý | nhập |  |  |
| E | ỦY QUYỀN > Số | nhập |  |  |
| F | ỦY QUYỀN > Ngày hiệu lực | nhập |  |  |
| G | ỦY QUYỀN > Ngày hết hạn ủy quyền | nhập |  |  |
| H | ỦY QUYỀN > Bên cho thuê (bên sở hữu) | nhập |  |  |
| I | ỦY QUYỀN > Bên nhận thuê | nhập |  |  |
| J | ỦY QUYỀN > Hình thức, phạm vi (độc quyền, từ tỉnh A đến tính B,...) | nhập |  |  |
| K | ỦY QUYỀN > Cảnh báo | nhập |  |  |
| L | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Số | nhập |  |  |
| M | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hiệu lực | nhập |  |  |
| N | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Ngày hết hạn | nhập |  |  |
| O | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > Đơn vị | nhập |  |  |
| P | GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH > CẢNH BÁO PHÁP LÝ | nhập |  |  |
| Q | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Số | nhập |  |  |
| R | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Ngày hiệu lực | nhập |  |  |
| S | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Ngày hết hạn TBTNHSHQ | nhập |  |  |
| T | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > Đơn vị | nhập |  |  |
| U | THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY > CẢNH BÁO PHÁP LÝ | nhập |  |  |

<a id="f03-s2"></a>

## Phân tích TP (Nhu cầu BTPVTBB)

- **Dòng đầu sheet:** *BẢNG PHÂN TÍCH NHU CẦU BTP & VTBB THEO THÀNH PHẨM (DÀNH CHO KINH DOANH)*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > STT | nhập |  |  |
| B | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > Ngày yêu cầu | nhập |  |  |
| C | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > NCC Gia công | nhập |  |  |
| D | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > Mã hàng | nhập |  |  |
| E | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > Tên hàng TP (Tên pháp lý) | nhập |  |  |
| F | 1. THÔNG TIN ĐẶT HÀNG (KD NHẬP) > Số lượng TP (Chai / Túi) | nhập |  |  |
| G | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Quy cách SP (g hoặc ml / SP) | nhập |  |  |
| H | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Quy cách đóng thùng (Chai,túi / Thùng) | nhập |  |  |
| I | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Chai / Túi | nhập |  |  |
| J | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Nhãn | nhập |  |  |
| K | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Nhãn dán thùng | nhập |  |  |
| L | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Thùng | nhập |  |  |
| M | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > VTBB Khác 1 | nhập |  |  |
| N | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > VTBB Khác 2 | nhập |  |  |
| O | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > VTBB Khác 3 | nhập |  |  |
| P | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > VTBB Khác 4 | nhập |  |  |
| Q | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Hao hụt BTP (%) | nhập |  |  |
| R | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > Hao hụt VTBB (%) | nhập |  |  |
| S | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > ĐM Nhãn / SP (Cái) | nhập |  |  |
| T | 2. THÔNG SỐ ĐỊNH MỨC & VẬT TƯ BAO BÌ (CHỌN / NHẬP  > ĐM Nhãn thùng (Cái / Thùng) | nhập |  |  |
| U | 3. PHÂN TÁCH NHU CẦU BTP & VTBB CẦN DÙNG (TỰ ĐỘNG  > SL BTP cần dùng (Kg / Lít) | nhập |  |  |
| V | 3. PHÂN TÁCH NHU CẦU BTP & VTBB CẦN DÙNG (TỰ ĐỘNG  > SL Chai / Túi (Cái) | nhập |  |  |
| W | 3. PHÂN TÁCH NHU CẦU BTP & VTBB CẦN DÙNG (TỰ ĐỘNG  > SL Nhãn (Cái) | nhập |  |  |
| X | 3. PHÂN TÁCH NHU CẦU BTP & VTBB CẦN DÙNG (TỰ ĐỘNG  > SL Nhãn dán thùng (Cái) | nhập |  |  |
| Y | 3. PHÂN TÁCH NHU CẦU BTP & VTBB CẦN DÙNG (TỰ ĐỘNG  > SL Thùng (Cái) | nhập |  |  |

<a id="f03-s3"></a>

## KHẢO SÁT CÔNG NGHỆ  VTBB

- **Dòng đầu sheet:** *FORM KHẢO SÁT VTBB PHÙ HỢP CÔNG NGHỆ SẢN XUẤT VỚI NCC GIA CÔNG*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 5.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › KHẢO SÁT CÔNG NGHỆ  VTBB](02-1-dau-vao-gia-von.md#f02-s25) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ruot san pham btp nl, ma vtbb, ma yeu cau
  - [4. XUẤT NHẬP TỒN - VTBB › KHẢO SÁT CÔNG NGHỆ  VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ruot san pham btp nl, ma vtbb, ma yeu cau
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): Danh mục
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Số thứ tự > STT | nhập |  |  |
| B | Ngày tiếp nhận thông tin > Ngày yêu cầu | nhập |  |  |
| C | Bộ phận yêu cầu | nhập |  |  |
| D | Mã yêu cầu | nhập |  |  |
| E | Mã VTBB cần khảo sát > Mã VTBB | nhập |  |  |
| F | Tên VTBB cần khảo sát > Tên VTBB | tính | `=if(E6="","", _xlfn.XLOOKUP(E6,'Danh mục'!CH:CH,'Danh mục'!CI:CI))` |  |
| G | mã Ruột sản phẩm (BTP/NL) > Mã Ruột sản phẩm (BTP/NL) | nhập |  |  |
| H | Tên Ruột sản phẩm | tính | `=if(G6="","", _xlfn.XLOOKUP(G6,'Danh mục'!AY:AY,'Danh mục'!AZ:AZ))` |  |
| I | Khảo sát NCC GC nào > NCC gia công | nhập |  |  |
| J | Yêu cầu khảo sát vấn đề gì và cần trả kết quả gì > Nội dung yêu cầu khảo sát | nhập |  |  |
| L | Tình trạng sẵn kho,luân chuyển/mua > Hiện trạng VTBB | nhập |  |  |
| M | Nguồn BTP (Điều chuyển/Mua mới/Sẵn kho) kèm thời g > Hiện trạng BTP | nhập |  |  |
| N | Nguồn BTP (Điều chuyển/Mua mới/Sẵn kho) kèm thời g > Ghi chú | nhập |  |  |
| O | NSPT thuộc BPSX | nhập |  |  |
| P | NSPT thuộc NCC GC | nhập |  |  |
| Q | Chi tiết > Số mẫu gửi | nhập |  |  |
| R | Các yêu cầu NCC GC trả kết quả > Yêu cầu | nhập |  |  |
| S | Nhóm zalo/Drive/số điện thoại NCC GC đã trao đổi t > Hình thức liên hệ | nhập |  |  |
| T | Ngày nhận kết quả từ NCC GC (10-14 ngày) > Ngày dự kiến nhận KQ | nhập |  |  |
| U | Tiến độ khảo sát > Tiến độ | nhập |  |  |
| V | Kết quả khảo sát VTBB & ruột với NCC GC > Kết quả khảo sát | nhập |  |  |
| W | Đánh giá NCC GC từ QLSX > QLSX đánh giá | nhập |  |  |
| X | Ngày phản hồi cho KD > Ngày phản hồi KQ KD | nhập |  |  |
| Y | Phản hồi qua hình thức Drive/Zalo > Hình thức KD (Drive/Zalo) | nhập |  |  |

<a id="f03-s4"></a>

## Khảo sát NLBTPVTBB KD

- **Bước làm việc:** B2 Nhận yêu cầu khảo sát của KD
- **Dòng đầu sheet:** *Nếu chưa có mã thì để trống · Có thể bỏ (hỏi lại QLDL) · Có thể bỏ (hỏi lại QLDL) · Có thể bỏ (hỏi lại QLDL) · Chạy từ sheet trả KQ*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 5.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| B | KD nhập mã yêu cầu khảo sát | nhập |  |  |
| C | KD nhập ngày yêu cầu | nhập |  |  |
| D | Click chọn / KD nhập thương hiệu | nhập |  |  |
| E | Click chọn phân loại (NL/BTP/VTBB) | nhập |  |  |
| F | Click chọn / KD nhập NCC nhập kho | nhập |  |  |
| G | KD nhập mã (nếu chưa có thì để trống) | nhập |  |  |
| H | KD nhập tên hàng khảo sát | nhập |  |  |
| I | KD nhập dòng V / thông số kỹ thuật | nhập |  |  |
| J | KD nhập dạng, màu sắc | nhập |  |  |
| K | KD nhập / chọn ĐVT | nhập |  |  |
| L | KD nhập số lượng cần khảo sát | nhập |  |  |
| M | KD nhập giá đề xuất (VNĐ/ĐVT) | nhập |  |  |
| N | KD nhập ngày cần báo giá (nếu có) | nhập |  |  |
| O | Ngày cần hàng > KD nhập ngày cần hàng | nhập |  |  |
| P | Thời gian dự kiến sử dụng (tháng) > KD nhập thời gian dự kiến sử dụng (tháng) | nhập |  |  |
| Q | QC thùng > KD nhập quy cách thùng (nếu có) | nhập |  |  |
| R | QC hộp > KD nhập quy cách hộp (nếu có) | nhập |  |  |
| S | QC Chai/túi > KD nhập quy cách chai/túi (nếu có) | nhập |  |  |
| T | QC Chai/túi > KD nhập yêu cầu khác (nếu có) | nhập |  |  |
| U | QC Chai/túi > Chèn link / hình ảnh mẫu VTBB (nếu có) | nhập |  |  |
| V | QC Chai/túi > Tự động cập nhật từ sheet Trả KQ khảo sát | nhập |  |  |

<a id="f03-s5"></a>

## Thông tin trả kết quả NLBTPVTBB

- **Dòng đầu sheet:** *Nguồn lấy thông tin: 4. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN— sheet: Thông tin trả kết quả NL/BTP KD*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN › Thông tin trả kết quả NL-BTP KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s4) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: 4. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN— sheet: Thông tin trả kết quả NL/BTP KD

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | PHẦN TRẢ KQ CỦA GV CHO KD > STT | nhập |  |  |
| B | PHẦN TRẢ KQ CỦA GV CHO KD > Mã yêu cầu | nhập |  |  |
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

<a id="f03-s6"></a>

## YC mua NLBTP

- **Bước làm việc:** B3 Chính sách NCC & yêu cầu mua
- **Dòng đầu sheet:** *Kinh doanh lên yêu cầu mua cập nhật đầy đủ thông tin · Phần ĐP NL/BTP trả kết quả (chạy kết quả qua)*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| B | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| C | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| E | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| F | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| G | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| H | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| I | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| J | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| K | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| L | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| M | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| N | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| O | 1. YÊU CẦU MUA NL, BTP > YC KD | tính | `=1000*1000` | 1000 |
| P | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| Q | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| R | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| S | 1. YÊU CẦU MUA NL, BTP > YC KD | tính | `= 110000/1000` | 1000, 110000 |
| T | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| U | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| V | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| W | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| X | 1. YÊU CẦU MUA NL, BTP > YC KD | nhập |  |  |
| Y | 1. YÊU CẦU MUA NL, BTP > YC KD | tính | `=20*1*50` | 20, 50 |
| AA | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AB | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AC | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AD | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AE | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AF | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AG | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AH | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AI | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AJ | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AK | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | tính | `=sum(AF7+AH7)` |  |
| AL | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AM | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AN | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AO | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AP | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |
| AQ | 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD > ĐP NL/BTP | nhập |  |  |

<a id="f03-s7"></a>

## YC mua VTBB

- **Mục đích (theo hướng dẫn):** KD lập yêu cầu mua VTBB (chai, nắp, nhãn, hộp, thùng…); theo dõi kế hoạch cấp hàng cho sản xuất (theo Mục lục)
- **Bước làm việc:** B3 Chính sách NCC & yêu cầu mua
- **Dòng đầu sheet:** *Kinh doanh lên yêu cầu mua cập nhật đầy đủ thông tin · Phần ĐP VTBB trả kết quả (chạy kết quả qua)*
- **Quy mô:** 4 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [4. XUẤT NHẬP TỒN - VTBB › PYCMUA-KQMUA KD](23-4-xuat-nhap-ton-vtbb.md#f23-s9) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hh can dung, ma vtbb, ma yeu cau

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã yêu cầu | nhập |  |  |
| C | Ngày yêu cầu | nhập |  |  |
| D | Thương hiệu | nhập |  |  |
| E | Kho nhận | nhập |  |  |
| F | Mã VTBB | nhập |  |  |
| G | Tên VTBB | nhập |  |  |
| H | DVT | nhập |  |  |
| I | Số lượng cần mua | nhập |  |  |
| J | Ngày cần hàng | nhập |  |  |
| K | Tháng sử dụng | nhập |  |  |
| L | Mục đích | nhập |  |  |
| M | Mã HH cần dùng | nhập |  |  |
| N | Yêu cầu khác (ghi rõ NCC và giá nếu có) | nhập |  |  |
| P | NCC VTBB | nhập |  |  |
| Q | Số lượng đã gửi mua NCC | nhập |  |  |
| R | Kho nhập | nhập |  |  |
| S | Ngày dự kiến NCC có hàng | nhập |  |  |
| T | Số lần nhập kho tại NCC GC / Ngày lần 1 | nhập |  |  |
| U | SL lần 1 | nhập |  |  |
| V | Ngày lần 2 | nhập |  |  |
| W | SL lần 2 | nhập |  |  |
| X | Ngày lần 3 | nhập |  |  |
| Y | SL lần 3 | nhập |  |  |
| Z | Tổng số lượng nhập kho | nhập |  |  |
| AA | Trạng thái đơn | nhập |  |  |
| AB | Ghi chú | nhập |  |  |

<a id="f03-s8"></a>

## Thông tin NCC GC

- **Mục đích (theo hướng dẫn):** Tra cứu NCC GC: pháp lý, địa chỉ nhà máy / kho, năng lực sản xuất, đầu mối liên hệ (theo Mục lục)
- **Bước làm việc:** B3 Chính sách NCC & yêu cầu mua
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data TP*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data TP
  - [1. ĐẦU VÀO GIÁ VỐN › Data TP](02-1-dau-vao-gia-von.md#f02-s10) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data TP
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.1 PHÁP LÝ SX](29-danh-gia-ngung-hop-tac-ncc.md#f29-s2) *(theo chữ chú trong sheet)* — Nguồn: DRIVE ĐẦU VÀO SX 11.09.2026 (chốt) › Data TP (thông tin NCC GC); Pháp Lý sản xuất › 2. SP

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN VIẾT TẮT NCC GC | nhập |  |  |
| C | TÊN NCC GC | nhập |  |  |
| D | NHÓM SP NCC ĐƯỢC PHÉP SẢN XUẤT | nhập |  |  |
| E | MÃ SỐ THUẾ | nhập |  |  |
| F | ĐỊA CHỈ TRỤ SỞ | nhập |  |  |
| G | ĐỊA CHỈ KHO | nhập |  |  |
| H | THỜI GIAN LÀM VIỆC | nhập |  |  |
| I | THỜI GIAN BÁO TRƯỚC KHI NHẬN HÀNG | nhập |  |  |
| J | Nhân sự điều phối TP đang phụ trách | nhập |  |  |

<a id="f03-s9"></a>

## Chính sách BTP và TP NCC GC

- **Mục đích (theo hướng dẫn):** Tra cứu chính sách NCC GC: MOQ, thời gian sản xuất, tỷ lệ hao hụt BTP / VTBB, thời hạn lưu kho, công nợ (theo Mục lục)
- **Bước làm việc:** B3 Chính sách NCC & yêu cầu mua
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data NCC GC*
- **Quy mô:** 19 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data NCC GC
  - [1. ĐẦU VÀO GIÁ VỐN › Data NCC GC](02-1-dau-vao-gia-von.md#f02-s11) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Data NCC GC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Tên viết tắt NCC | nhập |  |  |
| B | Tên NCC GC | nhập |  |  |
| C | MST | nhập |  |  |
| D | Địa chỉ | nhập |  |  |
| E | Số ngày được lưu kho > Thành phẩm (ngày) | nhập |  |  |
| F | Số ngày được lưu kho > VTBB, NL (ngày) | nhập |  |  |
| G | Số ngày được lưu kho > Phí lưu kho | nhập |  |  |
| H | Số ngày được lưu kho > Chi tiết phí lưu kho | nhập |  |  |
| I | Số ngày được lưu kho > ĐVT | nhập |  |  |
| J | Số ngày được lưu kho > Số ngày sản xuất TP | nhập |  |  |
| K | Số ngày được lưu kho > Tình trạng dự trù tại NCC GC | nhập |  |  |
| L | Số ngày được lưu kho > Chính sách tiếp nhận hàng tự mang đến NCC GC | nhập |  |  |
| M | Số ngày được lưu kho > % Hao hụt NCC BTP | nhập |  |  |
| N | Số ngày được lưu kho > % Hao hụt NCC VTBB (chai/túi/can) | nhập |  |  |
| O | Số ngày được lưu kho > % Hao hụt NCC VTBB (nhãn) | nhập |  |  |
| P | Số ngày được lưu kho > % Hao hụt NCC VTBB (Thùng) | nhập |  |  |
| Q | Số ngày được lưu kho > % Hao hụt NCC VTBB (Khác) | nhập |  |  |
| R | Thông tin lưu ý > MOQ TP | nhập |  |  |
| S | Thông tin lưu ý > THỜI GIAN XUẤT HÓA ĐƠN | nhập |  |  |
| T | Thông tin lưu ý > THỜI GIAN SẢN XUẤT KHI ĐỦ VTBB | nhập |  |  |
| U | Thông tin lưu ý > SỐ LƯỢNG PHỐI BTP TỐI THIỂU/ĐƠN HÀNG | nhập |  |  |
| V | Thông tin lưu ý > Cọc nhãn | nhập |  |  |
| W | Thông tin lưu ý > NCC cho dự trù VTBB | nhập |  |  |
| X | Thông tin lưu ý > HÌNH THỨC GIAO NHẬN HÀNG | nhập |  |  |
| Y | Thông tin lưu ý > THÔNG TIN NHÂN SỰ LIÊN HỆ | nhập |  |  |
| Z | Thông tin lưu ý > LƯU Ý KHI LÀM VIỆC | nhập |  |  |
| AA | Thông tin lưu ý > ĐÁNH GIÁ NCC GC | nhập |  |  |
| AK | NCC GC nhận dự trù BTP > Phân loại | nhập |  |  |
| AL | NCC GC nhận dự trù BTP > MOQ (theo DVT) | nhập |  |  |
| AM | NCC GC nhận dự trù BTP > Thời gian chuẩn bị (ngày) | nhập |  |  |
| AN | Mua NL mang qua > MOQ | nhập |  |  |
| AO | Mua NL mang qua > Thời gian phối của NCC GC | nhập |  |  |
| AP | Mua BTP mang qua > MOQ | nhập |  |  |
| AQ | Mua BTP mang qua > Thời gian chuẩn bị (ngày) | nhập |  |  |
| AR | Mua BTP mang qua > Ghi chú | nhập |  |  |

<a id="f03-s10"></a>

## Tồn kho chi tiết BTP SX

- **Mục đích (theo hướng dẫn):** Xem nhập – xuất – tồn BTP theo lô, hạn dùng và lượng đang treo tại NCC GC (theo Mục lục)
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết BTP SX*
- **Quy mô:** 14 dòng có chữ; dòng tiêu đề cột: 6.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết BTP SX
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho chi tiết BTP SX](02-1-dau-vao-gia-von.md#f02-s21) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết BTP SX
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho chi tiết VTBB SX](02-1-dau-vao-gia-von.md#f02-s27) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang dong gan nhat, ma kho nhap, ma nl btp noi bo, so lo nl btp
  - [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB › Tồn kho chi tiết VTBB SX](#f03-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang dong gan nhat, ma kho nhap, ma nl btp noi bo, so lo nl btp

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Mã Kho nhập | nhập |  |  |
| C | THÔNG TIN CHUNG > Tên kho - Viết tắt | nhập |  |  |
| D | THÔNG TIN CHUNG > Thương hiệu | nhập |  |  |
| E | THÔNG TIN CHUNG > Mã NL/BTP Nội Bộ | nhập |  |  |
| F | THÔNG TIN CHUNG > Tên NL/BTP đã chuyển đổi | nhập |  |  |
| G | THÔNG TIN CHUNG > Dòng V sản xuất | nhập |  |  |
| H | THÔNG TIN CHUNG > Màu | nhập |  |  |
| I | THÔNG TIN CHUNG > ĐVT | nhập |  |  |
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

<a id="f03-s11"></a>

## Tồn kho tổng BTP SX

- **Mục đích (theo hướng dẫn):** Xem tồn BTP tổng và lượng khả dụng để KD lên đơn (theo Mục lục)
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng BTP SX*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng BTP SX
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho tổng BTP SX](02-1-dau-vao-gia-von.md#f02-s22) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng BTP SX

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| B | Khi phát sinh lỗi > Mã | nhập |  |  |
| C | Khi phát sinh lỗi > Tên Kho | nhập |  |  |
| D | đối chiếu NCC > Nhập | nhập |  |  |
| E | đối chiếu NCC > Xuất thực tế | nhập |  |  |
| F | đối chiếu NCC > Xuất | nhập |  |  |
| G | đối chiếu NCC > Tồn | tính | `=D5-F5` |  |
| H | Cân đối hàng > Xuất tạm | nhập |  |  |
| I | Cân đối hàng > Đơn chờ xuất | nhập |  |  |
| J | Cân đối hàng > Còn thiếu | tính | `=G5-H5-I5` |  |

<a id="f03-s12"></a>

## Tồn kho chi tiết VTBB SX

- **Mục đích (theo hướng dẫn):** Xem nhập – xuất – tồn VTBB theo lô, giá trị và lượng đang treo tại NCC GC (theo Mục lục)
- **Dòng đầu sheet:** *Nguồn lấy thông tin:Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết VTBB SX*
- **Quy mô:** 14 dòng có chữ; dòng tiêu đề cột: 6.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin:Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết VTBB SX
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho chi tiết VTBB SX](02-1-dau-vao-gia-von.md#f02-s27) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin:Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho chi tiết VTBB SX
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho chi tiết BTP SX](02-1-dau-vao-gia-von.md#f02-s21) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang dong gan nhat, ma kho nhap, ma nl btp noi bo, so lo nl btp
  - [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB › Tồn kho chi tiết BTP SX](#f03-s10) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang dong gan nhat, ma kho nhap, ma nl btp noi bo, so lo nl btp

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Mã Kho nhập | nhập |  |  |
| C | THÔNG TIN CHUNG > Tên kho - Viết tắt | nhập |  |  |
| D | THÔNG TIN CHUNG > Thương hiệu | nhập |  |  |
| E | THÔNG TIN CHUNG > Mã NL/BTP Nội Bộ | nhập |  |  |
| F | THÔNG TIN CHUNG > Tên NL/BTP đã chuyển đổi | nhập |  |  |
| G | THÔNG TIN CHUNG > Dòng V sản xuất | nhập |  |  |
| H | THÔNG TIN CHUNG > Màu | nhập |  |  |
| I | THÔNG TIN CHUNG > ĐVT | nhập |  |  |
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

<a id="f03-s13"></a>

## Tồn kho tổng VTBB SX

- **Mục đích (theo hướng dẫn):** Xem tồn VTBB tổng, cảnh báo thiếu để KD đặt thêm kịp thời (theo Mục lục)
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng VTBB SX*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng VTBB SX
  - [1. ĐẦU VÀO GIÁ VỐN › Tồn kho tổng VTBB SX](02-1-dau-vao-gia-von.md#f02-s28) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Tồn kho tổng VTBB SX

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| B | Khi phát sinh lỗi > Mã | nhập |  |  |
| C | Khi phát sinh lỗi > Tên Kho | nhập |  |  |
| D | đối chiếu NCC > Nhập | nhập |  |  |
| E | đối chiếu NCC > Xuất thực tế | nhập |  |  |
| F | đối chiếu NCC > Xuất | nhập |  |  |
| G | đối chiếu NCC > Tồn | tính | `=D5-F5` |  |
| H | Cân đối hàng > Xuất tạm | nhập |  |  |
| I | Cân đối hàng > Đơn chờ xuất | nhập |  |  |
| J | Cân đối hàng > Còn thiếu | tính | `=G5-H5-I5` |  |

<a id="f03-s14"></a>

## Phí Lưu kho NCC GC (Hàng Tháng)

- **Mục đích (theo hướng dẫn):** Xem phí lưu kho phát sinh hàng tháng tại từng NCC GC và tình trạng thanh toán – tính vào chi phí khi báo giá (theo Mục lục)
- **Dòng đầu sheet:** *Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Phí Lưu kho NCC GC (Hàng Tháng)*
- **Quy mô:** 28 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Phí Lưu kho NCC GC (Hàng Tháng)
  - [1. ĐẦU VÀO GIÁ VỐN › Phí Lưu kho NCC GC (Hàng Tháng)](02-1-dau-vao-gia-von.md#f02-s4) *(theo chữ chú trong sheet)* — Nguồn lấy thông tin: Drive 1. ĐẦU VÀO GIÁ VỐN — sheet: Phí Lưu kho NCC GC (Hàng Tháng)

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
