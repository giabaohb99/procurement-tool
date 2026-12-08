# 4. BDM thành phẩm

Nhóm: Drive QLDL (mới). Nguồn: `moi2/Drive QLDL (mới)/4. BDM thành phẩm.xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) *(theo tệp hướng dẫn)*; nhận từ [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)*; nhận từ [3. Duyệt đơn hàng QLDL](10-3-duyet-don-hang-qldl.md) *(theo tệp hướng dẫn)*; chuyển cho [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md) *(theo tệp hướng dẫn)*; chuyển cho [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn ›  Công nợ TP đóng gói](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s2) *(theo tệp hướng dẫn)*; chuyển cho [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn ›  Công nợ TP đóng gói](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s2) *(theo chữ chú trong sheet)*

## Mục lục

- [Mục Lục](#f11-s0)
- [Bảng giá NCC GC](#f11-s1)
- [ĐIỀU PHỐI](#f11-s2)
- [XUẤT NHẬP TP](#f11-s3)
- [BĐM VTBB](#f11-s4)
- [XK SX BTP](#f11-s5)
- [XK SX VTBB](#f11-s6)
- [ Công nợ TP đóng gói](#f11-s7)
- [BDM TP](#f11-s8)
- [CP khác từ NCC GC](#f11-s9)
- [Phiếu in Chiết khấu](#f11-s10)
- [Phiếu in phí phạt](#f11-s11)
- [Tổng hợp LSX TP](#f11-s12)
- [Phiếu in LSX](#f11-s13)
- [LSX TP](#f11-s14)
- [Phiếu xuất kho SX TP](#f11-s15)
- [Tổng hợp xuất bán TP](#f11-s16)
- [Phiếu in xuất bán TP](#f11-s17)

<a id="f11-s0"></a>

## Mục Lục

- **Mục đích (theo hướng dẫn):** Danh sách sheet, bấm để mở
- **Bước · loại nghiệp vụ:** Tra cứu
- **Dòng đầu sheet:** *STT · Tên · Link · Loại Nghiệp vụ · Chức năng · Nguồn lấy thông tin*
- **Quy mô:** 19 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên | nhập |  |  |
| C | Link | nhập |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | Chức năng | nhập |  |  |
| F | Nguồn lấy thông tin | nhập |  |  |

<a id="f11-s1"></a>

## Bảng giá NCC GC

- **Mục đích (theo hướng dẫn):** Theo dõi bảng giá gia công "1. ĐẦU VÀO NCC GC" · Nguồn: 1. ĐẦU VÀO NCC GC
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *1. GC: phí phối trộn, SCGC 2. Ruột = BTP 3. BTPCT, TP · 1. Phí phạt 2. CK cho NCC 3. NCC CK cho mình · 4. Ngày công nợ*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) *(theo tệp hướng dẫn)* — Theo dõi bảng giá gia công "1. ĐẦU VÀO NCC GC" · Nguồn: 1. ĐẦU VÀO NCC GC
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

<a id="f11-s2"></a>

## ĐIỀU PHỐI

- **Mục đích (theo hướng dẫn):** Theo dõi thông tin đơn hàng điều phối thành phẩm. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *ĐIỀU PHỐI THÀNH PHẢM*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 8.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Theo dõi thông tin đơn hàng điều phối thành phẩm. · Nguồn: 2. Đầu vào nội bộ QLDL
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › DUYỆT ĐƠN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s10) *(theo chữ chú trong sheet)* — Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DUYỆT ĐƠN HÀNG, Danh mục TP + NCC GC (chờ data 1 chỉnh lại form BỎ, NHẬP-XUẤT TP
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
| AA | Mới/xử lý > NCC sản xuất thực tế | tính | `=INDEX('Danh mục TP + NCC GC (chờ data 1 chỉnh lại form BỎ'!S:S,MATCH(G9,'Danh mục TP + NCC GC (chờ data 1 chỉnh lại form BỎ'!A:A,0))` |  |
| AB | Mới/xử lý > Kiểm tra NCC | tính | `=IF(AA9=D9,"ĐÚNG NCC","SAI NCC")` |  |
| AC | Mới/xử lý > Ngày NB duyệt đủ điều kiện (7 BP) | tính | `=INDEX('DUYỆT ĐƠN HÀNG'!B:B,MATCH(B9,'DUYỆT ĐƠN HÀNG'!D:D,0))` |  |
| AD | Mới/xử lý > Ngày đủ NVL (NL, VTBB) của NCC | tính | `=if(OR('DUYỆT ĐƠN HÀNG'!AU17="",'DUYỆT ĐƠN HÀNG'!BG17=""),"Chưa đủ",MAX('DUYỆT ĐƠN HÀNG'!AU17,'DUYỆT ĐƠN HÀNG'!BG17))` |  |
| AE | Mới/xử lý > Ngày NCC sản xuất (Nhập kho ngày cuối) | tính | `=MAXifs('NHẬP-XUẤT TP'!T:T,'NHẬP-XUẤT TP'!D:D,B10,'NHẬP-XUẤT TP'!I:I,"1.NHẬP KHO NCC")` (+1 mẫu khác) |  |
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
| AR | Mới/xử lý > SL mẫu Lab (chai/gói) | tính | `=SUMIFS('DUYỆT ĐƠN HÀNG'!AO:AO,'DUYỆT ĐƠN HÀNG'!D:D,B9)` |  |
| AS | Mới/xử lý > SL KD đặt hàng (chai/gói) | tính | `=O9` |  |
| AT | Mới/xử lý > TC SL Gửi NCC (chai/gói) | tính | `=AR9+AS9` |  |
| AU | Mới/xử lý > TC SL NCC thực sản xuất (chai/gói) | tính | `=SUMIFS('NHẬP-XUẤT TP'!Q:Q,'NHẬP-XUẤT TP'!D:D,B9,'NHẬP-XUẤT TP'!I:I,"<>5.CHUYỂN KHO")` |  |
| AV | Mới/xử lý > TC SL xuất HĐ NCC (chai/gói) | tính | `=SUM(SUMIFS('NHẬP-XUẤT TP'!Q:Q,'NHẬP-XUẤT TP'!D:D,B9,'NHẬP-XUẤT TP'!I:I,"1.NHẬP KHO NCC"),SUMIFS('NHẬP-XUẤT TP'!Q:Q,'NHẬP-XUẤT TP'!D:D,B9,'NHẬP-XUẤT TP'!I:I,"2.NHẬP KHO MẪU NCC"))` |  |
| AW | Mới/xử lý > TC SL đã nhận về (chai/gói) | tính | `=SUMIFS('NHẬP-XUẤT TP'!Q:Q,'NHẬP-XUẤT TP'!D:D,B9,'NHẬP-XUẤT TP'!I:I,"5.CHUYỂN KHO")` |  |
| AX | Mới/xử lý > SL còn lại chưa sản xuất (chai/gói) | tính | `=AU9-AT9` |  |
| AY | Mới/xử lý > SL đã NHẬN HĐ chưa nhận về (chai/gói) | tính | `=AV9-AW9` |  |
| AZ | Mới/xử lý > Cảnh báo | tính | `=IF(AX9<0,"CHƯA SX HẾT",IF(AX9=0,"SX ĐỦ ĐH","SX VƯỢT ĐH"))` |  |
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

<a id="f11-s3"></a>

## XUẤT NHẬP TP

- **Mục đích (theo hướng dẫn):** Theo dõi chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *NHẬP - XUẤT - CHUYỂN - TRẢ THÀNH PHẨM*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Theo dõi chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Liên quan (đoán):**
  - [2. Đầu vào nội bộ QLDL › XUẤT NHẬP TP](09-2-dau-vao-noi-bo-qldl.md#f09-s16) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › NHẬP-XUẤT TP](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › NHẬP-XUẤT TP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s1) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don hang po, ma hh, ma lo, so hoa don, so phieu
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

<a id="f11-s4"></a>

## BĐM VTBB

- **Mục đích (theo hướng dẫn):** Theo dõi BĐM VTBB · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *THÔNG TIN THÀNH PHẨM · Cấu thành VTBB · BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Theo dõi BĐM VTBB · Nguồn: 2. Đầu vào nội bộ QLDL
- **Liên quan (đoán):**
  - [2. Đầu vào nội bộ QLDL › BĐM VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s6) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm, ma don dat hang dai dien, ma hh, ma vtbb
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DATA 2, DATA TP HOÀN THÀNH
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày cập nhập | nhập |  |  |
| B | Mã đơn đặt hàng đại diện | nhập |  |  |
| C | THÔNG TIN THÀNH PHẨM > Mã BDM | tính | `="VT_"&D6&"_01"` |  |
| D | THÔNG TIN THÀNH PHẨM > Mã HH | nhập |  |  |
| E | THÔNG TIN THÀNH PHẨM > Tên HH | nhập |  |  |
| F | THÔNG TIN THÀNH PHẨM > TÊN PHÁP LÝ | nhập |  |  |
| G | THÔNG TIN THÀNH PHẨM > ĐVT thành phẩm | tính | `=IFERROR( _xlfn.XLOOKUP(D11,'DATA TP HOÀN THÀNH'!G:G,'DATA TP HOÀN THÀNH'!M:M),"")` |  |
| H | THÔNG TIN THÀNH PHẨM > Trọng lượng thành phẩm | nhập |  |  |
| I | THÔNG TIN THÀNH PHẨM > SL thành phẩm/ hộp | nhập |  |  |
| J | THÔNG TIN THÀNH PHẨM > SL thành phẩm/ thùng | nhập |  |  |
| K | Cấu thành VTBB > DEGO | nhập |  |  |
| L | Cấu thành VTBB > NCC | nhập |  |  |
| M | Cấu thành VTBB > GHI CHÚ KHÁC (lí do thay đổi, khác....) | nhập |  |  |
| N | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Nhóm | nhập |  |  |
| O | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Mã VTBB | nhập |  |  |
| P | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Tên VTBB | tính | `=IFERROR(INDEX('DATA 2'!E:E,MATCH(O6,'DATA 2'!D:D,0)),"")` |  |
| Q | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > ĐVT VTBB | tính | `=IF(P6="","", _xlfn.XLOOKUP(P6,'DATA 2'!E:E,'DATA 2'!F:F))` |  |
| R | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Định mức/ thành phẩm | tính | `=1/40` | 40 |
| S | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Người duyệt | nhập |  |  |
| T | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Ngày duyệt | nhập |  |  |
| U | BẢNG ĐỊNH MỨC VTBB/ DVT THÀNH PHẨM > Chạy công thức tô màu | tính | `=COUNTIF($C$6:$C6,$C6)` |  |

<a id="f11-s5"></a>

## XK SX BTP

- **Mục đích (theo hướng dẫn):** Tiếp nhận dữ liệu xuất kho phục vụ sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Huỷ Xuất Chưa đủ BTP để xuất kho · Chạy từ ĐP BTP · Các sp tô màu chú ý có đóng tối ưu thể tích · Đơn hàng HỦY đổi sang số lượng = 0 · Bỏ*
- **Quy mô:** 15 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Tiếp nhận dữ liệu xuất kho phục vụ sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): QUẢN LÝ NHÃN MÁC, TP HOÀN THÀNH, Điều Phối (mới)
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| C | Huỷ Xuất Chưa đủ BTP để xuất kho > Nhập tay | nhập |  |  |
| D | Huỷ Xuất Chưa đủ BTP để xuất kho > Nhập tay | nhập |  |  |
| E | Chạy từ ĐP BTP > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$B$7:$B15, MATCH($D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| F | Chạy từ ĐP BTP > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$D$7:$D15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| G | Chạy từ ĐP BTP > Điều phối | tính | `=IFERROR(SWITCH(INDEX('Điều Phối (mới)'!$F$7:$F15,MATCH(D8,'Điều Phối (mới)'!$C$7:$C15,0)),"DEGO AGROCHEM","IDA","DEGO","IDA","BAMBOO","IDA",INDEX('Điều Phối (mới)'!$F$7:$F15,MATCH(D8,'Điều Phối (mới)'!$C$7:$C15,0))),"")` |  |
| H | Chạy từ ĐP BTP > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$G$7:$G15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| I | Chạy từ ĐP BTP > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$H$7:$H15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| J | Các sp tô màu chú ý có đóng tối ưu thể tích > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$J$7:$J15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| K | Các sp tô màu chú ý có đóng tối ưu thể tích > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$K$7:$K15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| L | Các sp tô màu chú ý có đóng tối ưu thể tích > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$L$7:$L15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| M | Các sp tô màu chú ý có đóng tối ưu thể tích > Điều phối | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$M$7:$M15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| N | Đơn hàng HỦY đổi sang số lượng = 0 > Điều phối Cột O ĐP mới | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$P$7:$P15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| O | Đơn hàng HỦY đổi sang số lượng = 0 > Điều phối Cột AR ĐP mới | nhập |  |  |
| P | Đơn hàng HỦY đổi sang số lượng = 0 > Điều phối Cột AT ĐP mới | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$AO$7:$AO15, MATCH(D8, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` (+1 mẫu khác) |  |
| R | Đơn hàng HỦY đổi sang số lượng = 0 > Công thức | tính | `=IFERROR(VLOOKUP(H6,'QUẢN LÝ NHÃN MÁC'!$A$3:$S15,12,0),"")` | 12 |
| S | Đơn hàng HỦY đổi sang số lượng = 0 > Công thức | tính | `=IFERROR(TRIM(REGEXREPLACE(R6, "[0-9]", "")))` |  |
| T | Đơn hàng HỦY đổi sang số lượng = 0 > Công thức | tính | `=IFERROR(VALUE(REGEXREPLACE(R6, "[^0-9]", "")))` |  |
| U | Đơn hàng HỦY đổi sang số lượng = 0 > Công thức | tính | `=IFERROR(INDEX('Điều Phối (mới)'!$N$7:$N15, MATCH(D6, 'Điều Phối (mới)'!$C$7:$C15, 0)), "")` |  |
| V | Đơn hàng HỦY đổi sang số lượng = 0 > Công thức | tính | `=T8*if(P8="",N8,P8)` (+1 mẫu khác) |  |
| W | Bỏ > Nhập | nhập |  |  |
| X | Bỏ > Công thức | tính | `=IF(S6="L",V6,IF(S6="Kg",V6,V6/1000))*W6` | 1000 |
| Y | Bỏ > Nhập | nhập |  |  |
| AA | Bỏ > Nhập tay | nhập |  |  |
| AB | Bỏ > Nhập tay | nhập |  |  |
| AC | Bỏ > Nhập tay | nhập |  |  |
| AD | Bỏ > Nhập tay | nhập |  |  |
| AE | Bỏ > Nhập tay | nhập |  |  |
| AF | Bỏ > Nhập tay | nhập |  |  |
| AG | Bỏ > Nhập tay | nhập |  |  |
| AH | Bỏ > Nhập tay | nhập |  |  |
| AI | Bỏ > Nhập tay | nhập |  |  |
| AJ | Bỏ > Nhập tay | nhập |  |  |
| AK | Bỏ > Nhập tay | nhập |  |  |
| AL | Bỏ > Nhập tay | nhập |  |  |
| AM | Bỏ > Nhập tay | nhập |  |  |
| AN | Bỏ > Nhập tay | nhập |  |  |
| AO | Bỏ > Nhập tay | nhập |  |  |
| AQ | Bỏ > "Điều phối Cột AT ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AG:AG,MATCH(D8,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AR | Bỏ > "Điều phối Cột AU ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AH:AH,MATCH(D6,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AS | Bỏ > "Điều phối Cột AV ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AI:AI,MATCH(D6,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AT | Bỏ > "Điều phối Cột AW ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AJ:AJ,MATCH(D6,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AU | Bỏ > "Điều phối Cột AX ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AK:AK,MATCH(D6,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AV | Bỏ > "Điều phối Cột AY ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!AL:AL,MATCH(D6,'Điều Phối (mới)'!C:C,0)),"")` |  |
| AX | Nhập tay > SỐ LƯỢNG THỰC TẾ TRỪ ĐƠN THEO SẢN XUẤT | nhập |  |  |
| AY | (không tên) | tính | `=AR6+AT6+AV6` |  |
| AZ | (không tên) | tính | `=IF(S6="L",AY6,IF(S6="Kg",AY6,AY6/1000))*IF(AX6="",T6,AX6)` | 1000 |
| BA | (không tên) | tính | `=P6-AY6` |  |
| BB | (không tên) | tính | `=IF(S6="L",BA6,IF(S6="Kg",BA6,BA6/1000))*IF(AX6="",T6,AX6)` | 1000 |
| BD | Nhập tay > SỐ LƯỢNG THỰC TẾ TRỪ ĐƠN THEO KINH DOANH | nhập |  |  |
| BE | (không tên) | tính | `=AR6+AT6+AV6` |  |
| BF | (không tên) | tính | `=IF(S6="L",BE6,IF(S6="Kg",BE6,BE6/1000))*IF(BD6="",T6,BD6)` | 1000 |
| BG | (không tên) | tính | `=P6-BE6` |  |
| BH | (không tên) | tính | `=IF(S6="L",BG6,IF(S6="Kg",BG6,BG6/1000))*IF(BD6="",T6,BD6)` | 1000 |
| BJ | Công thức | tính | `=IFERROR(INDEX('TP HOÀN THÀNH'!$AE$4:$AE15, MATCH(J6, 'TP HOÀN THÀNH'!$C$4:$C15, 0)),"")` |  |
| BK | Công thức > "Điều phối Cột AH ĐP mới | tính | `=IFERROR(index('Điều Phối (mới)'!Y:Y,match(D6,'Điều Phối (mới)'!B:B,0)),"")` |  |

<a id="f11-s6"></a>

## XK SX VTBB

- **Mục đích (theo hướng dẫn):** Tiếp nhận dữ liệu xuất kho sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Bước · loại nghiệp vụ:** B4 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Thời điểm xuất nội bộ là khi NCC GC có hàng thành phẩm · Chạy từ ĐP VTBB · Cảnh báo xuất âm kho · THÔNG TIN SẢN XUẤT THÀNH PHẨM*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)* — Tiếp nhận dữ liệu xuất kho sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DATA TP HOÀN THÀNH
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | nhập |  |  |
| B | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Chọn | nhập |  |  |
| C | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Chọn | nhập |  |  |
| D | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Nhập | nhập |  |  |
| E | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| F | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| G | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| H | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| I | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| J | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| K | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| L | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| M | Chạy từ ĐP VTBB > Công thức | tính | `=IF(D11="","", _xlfn.XLOOKUP(D11,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!AD:AD))` |  |
| O | Chạy từ ĐP VTBB > Nhập | lấy từ nơi khác |  |  |
| P | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| Q | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| R | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| S | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| T | Chạy từ ĐP VTBB > Công thức | lấy từ nơi khác |  |  |
| U | Cảnh báo xuất âm kho > Công thức | tính | `=T6*M6` |  |
| V | Cảnh báo xuất âm kho > Nhập tay | nhập |  |  |
| X | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Công thức từ ĐP TP | tính | `=M11-Y11` |  |
| Y | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Công thức từ ĐP TP | tính | `=AA11+AC11+AE11` |  |
| Z | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Nhập thì chính xác nhất | nhập |  |  |
| AG | xuất tt > Công thức | tính | `=AA6` (+1 mẫu khác) |  |
| AH | xuất tt > Công thức | tính | `=T11*AC11` |  |
| AI | xuất tt > Công thức | tính | `=AE11*T11` |  |
| AJ | Xuất chưa có hao hụt > Công thức | tính | `=X11*T11` |  |

<a id="f11-s7"></a>

##  Công nợ TP đóng gói

- **Bước · loại nghiệp vụ:** B4 · Thực hiện
- **Dòng đầu sheet:** *check TBTNĐH_TTĐH*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - chưa rõ: sheet 1.1 *(theo chữ chú trong sheet)* — Chạy từ cột E - sheet 1.1
  - chưa rõ: sheet 1.3 *(theo chữ chú trong sheet)* — Chạy từ sheet 1.3
  - chưa rõ: sheet 6. *(theo chữ chú trong sheet)* — Chạy từ sheet 6.
- **Cấp dữ liệu cho:**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn ›  Công nợ TP đóng gói](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s2) *(theo chữ chú trong sheet)* — Từ cột A -> Y chạy từ drive 4. BDM thành phẩm sheet " Công nợ TP đóng gói"
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Copy dán từ zalo > A - Chuỗi gốc | nhập |  |  |
| C | ct từ cột B > Mã SP | nhập |  |  |
| D | ct từ cột B > Tên SP | nhập |  |  |
| E | ct từ cột B > Quy cách | nhập |  |  |
| F | ct từ cột B > Đơn vị | nhập |  |  |
| G | ct từ cột B > Mã Hàng | nhập |  |  |
| H | ct từ cột B > Mã HH | nhập |  |  |
| I | ct từ cột B > Số lượng | nhập |  |  |
| J | ct từ cột B > Đơn giá | nhập |  |  |
| K | ct từ cột B > Thành tiền | nhập |  |  |
| L | Nhập tay > Ngày nhận đơn NCC | nhập |  |  |
| M | Nhập tay > Mã đơn đơn hàng (PO) | nhập |  |  |
| N | Chạy từ mã đơn > Mã số chính sách giá | lấy từ nơi khác |  |  |
| O | Chạy từ cột E - sheet 1.1 > Ngày gửi đơn NCC | lấy từ nơi khác |  |  |
| P | Chạy từ sheet 1.3 > Loại chai/túi | lấy từ nơi khác |  |  |
| Q | Chạy từ sheet 6. > Đơn giá Ruột NCC gửi | lấy từ nơi khác |  |  |
| R | Chạy từ 9. qua dựa vào loại cột M và quy cách cột  > Đơn giá đóng gói | lấy từ nơi khác |  |  |
| S | Nhập tay > Phí khác 1 | nhập |  |  |
| T | Nhập tay > Phí khác 2 | nhập |  |  |
| U | Nhập tay > Phí khác 3 | nhập |  |  |
| V | Công thức > Làm tròn | nhập |  |  |
| W | Công thức > Tổng giá bên mình tính | nhập |  |  |
| X | So J và S > Check đơn giá + mã HH | nhập |  |  |
| Y | So J và S > Ghi chú | nhập |  |  |

<a id="f11-s8"></a>

## BDM TP

- **Mục đích (theo hướng dẫn):** Tổng hợp và xử lý định mức thành phẩm. - BĐM BTP - BĐM VTBB - Phí đóng gói
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Bước làm việc:** B4 BDM TP, LSX, phiếu
- **Dòng đầu sheet:** *Công thức · Nhập · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet 1.1 · Lấy từ sheet*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - chưa rõ: sheet 1.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.1
  - chưa rõ: sheet 1.3 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3
  - chưa rõ: sheet 1.3 và sheet 1.4 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3 và sheet 1.4
  - chưa rõ: sheet 1.4 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4
  - chưa rõ: sheet 1.3.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3.1
  - chưa rõ: sheet 1.4.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4.1
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 3 R&D](29-danh-gia-ngung-hop-tac-ncc.md#f29-s10) *(theo chữ chú trong sheet)* — Nguồn: 2. Đầu vào nội bộ QLDL › BĐM BTP; 4. BDM thành phẩm › BDM TP
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › BDM TP](02-1-dau-vao-gia-von.md#f02-s13) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm tp, ma btp ruot, ma don dau tien phat sinh bdm, ma hang, ma sp goc
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › BDM TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm tp, ma btp ruot, ma don dau tien phat sinh bdm, ma hang, ma sp goc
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
FILTER($D$7:$D13&W$7:W13,$D$7:$D13=D7)
),
0
),
"00")` (+6 mẫu khác) |  |
| Z | Lấy từ sheet 1.3.1 > BĐM VTBB | lấy từ nơi khác |  |  |
| AA | Lấy từ sheet 1.4.1 > Mã BTP Ruột | lấy từ nơi khác |  |  |
| AB | Công thức > Mã BĐM TP | nhập |  |  |
| AC | Công thức > Duyệt BĐM | nhập |  |  |
| AD | Công thức > Ngày duyệt | nhập |  |  |

<a id="f11-s9"></a>

## CP khác từ NCC GC

- **Mục đích (theo hướng dẫn):** Tổng hợp và theo dõi các chi phí phát sinh từ NCC GC.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Bước làm việc:** B4 BDM TP, LSX, phiếu
- **Dòng đầu sheet:** *- Áp dụng cho NCC An Nông (chỉ lấy dữ liệu hàng tính công nợ - hàng mới/mẫu) - Lấy từ sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động, thống kê trên từng đơ*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - chưa rõ: sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động *(theo chữ chú trong sheet)* — - Áp dụng cho NCC An Nông (chỉ lấy dữ liệu hàng tính công nợ - hàng mới/mẫu) - Lấy từ sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động, t
  - chưa rõ: sheet 1.2.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.2.1
  - chưa rõ: sheet 6. Chính sách NCC *(theo chữ chú trong sheet)* — Lấy từ sheet 6. Chính sách NCC
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 1. ĐẦU VÀO NCC GC › Chi phí hao hụt – lưu kho – CP khác NCC; 4. BDM thành phẩm › CP khác từ NCC GC; 7. Đối chiếu tồn kho › Phí lưu kh
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 6. Chính sách NCC
- **Tài liệu chức năng có nhắc:** [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| B | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| C | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| D | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| E | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| F | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| G | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| H | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| I | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| J | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| K | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| L | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| M | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| N | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| O | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| P | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| Q | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| R | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| S | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| T | Lấy từ sheet 1.2.1 | lấy từ nơi khác |  |  |
| U | Lấy từ sheet 1.2.1 | tính | `=L8` |  |
| V | Lấy từ sheet 6. Chính sách NCC | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!Q:Q,
      ('6. Chính sách NCC'!I:I=UPPER(G8))*
      ('6. Chính sách NCC'!O:O=K8)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
          VALUE(LEFT('6. Chính sách NCC'!A"&":A,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
              VALUE(LEFT('6. Chính sách NCC'!A:A,2)),
              1
            ),
            ('6. Chín` (+1 mẫu khác) |  |
| W | Lấy từ sheet 6. Chính sách NCC | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!X:X,
      ('6. Chính sách NCC'!I:I=UPPER(G8))*
      ('6. Chính sách NCC'!O:O=K8)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
          VALUE(LEFT('6. Chính sách NCC'!A"&":A,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
              VALUE(LEFT('6. Chính sách NCC'!A:A,2)),
              1
            ),
            ('6. Chín` (+1 mẫu khác) |  |
| X | Công thức | tính | `=if(OR(G8="COCHAY 200SL",G8="USASTANO 500WP"),W8*U8,U8*V8*W8)` |  |
| Y | Lấy từ sheet 6. Chính sách NCC | tính | `=IFERROR(
  INDEX(
    FILTER(
      '6. Chính sách NCC'!V:V,
      ('6. Chính sách NCC'!I:I=UPPER(G8))*
      ('6. Chính sách NCC'!O:O=K8)*
      (
        DATE(
          VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
          VALUE(LEFT('6. Chính sách NCC'!A"&":A,2)),
          1
        )=
        MAX(
          FILTER(
            DATE(
              VALUE(RIGHT('6. Chính sách NCC'!A:A,4)),
              VALUE(LEFT('6. Chính sách NCC'!A:A,2)),
              1
            ),
            ('6. Chín` (+1 mẫu khác) |  |
| Z | Công thức | tính | `=if(OR(G8="COCHAY 200SL",G8="USASTANO 500WP"),U8*Y8,U8*V8*Y8)` |  |
| AA | Công thức | tính | `=Z8+X8` |  |

<a id="f11-s10"></a>

## Phiếu in Chiết khấu

- **Mục đích (theo hướng dẫn):** Lập phiếu chiết khấu theo thông tin được duyệt.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Dòng đầu sheet:** *Mã đơn vị: Công ty TNHH Sản Xuất Hóa Chất ABA*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 7.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 6. Ghi nhận Công nợ › CN chiết khấu và phí phạt NCC; 4. BDM thành phẩm › Phiếu in chiết khấu, Phiếu in phí phạt

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã | nhập |  |  |
| C | Mã hàng | nhập |  |  |
| D | Tên hàng | nhập |  |  |
| E | Tên sản phẩm | nhập |  |  |
| F | ĐVT | nhập |  |  |
| I | Số lượng | nhập |  |  |
| J | Đơn giá | nhập |  |  |
| K | Chiết khấu | nhập |  |  |
| L | Thành tiền chiết khấu | nhập |  |  |
| M | Ghi chú | nhập |  |  |

<a id="f11-s11"></a>

## Phiếu in phí phạt

- **Mục đích (theo hướng dẫn):** Lập phiếu phí phạt theo các khoản phát sinh.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Dòng đầu sheet:** *Mã đơn vị: · Công ty TNHH Sản Xuất Hóa Chất ABA*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 8.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã | nhập |  |  |
| C | Mã hàng | nhập |  |  |
| D | Tên hàng | nhập |  |  |
| E | Tên sản phẩm | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | Quy cách | nhập |  |  |
| I | Số lượng | nhập |  |  |
| J | Đơn giá | nhập |  |  |
| K | Phí phạt dự trù | nhập |  |  |
| L | Thành tiền phí phạt dự trù | nhập |  |  |
| M | Ghi chú | nhập |  |  |

<a id="f11-s12"></a>

## Tổng hợp LSX TP

- **Mục đích (theo hướng dẫn):** Theo dõi và xử lý chi tiết lệnh sản xuất thành phẩm. · Nguồn: chi tiết LSX bao gồm toàn bộ cấu thành
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Bước làm việc:** B4 BDM TP, LSX, phiếu
- **Dòng đầu sheet:** *Công thức · Nhập · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet 1.2 · Lấy từ sheet*
- **Quy mô:** 4 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - ngoài: mã đơn hàng/LSX *(theo tệp hướng dẫn)* — Tổng hợp danh sách và thông tin lệnh sản xuất thành phẩm. · Nguồn: mã đơn hàng/LSX
  - ngoài: chi tiết LSX bao gồm toàn bộ cấu thành *(theo tệp hướng dẫn)* — Theo dõi và xử lý chi tiết lệnh sản xuất thành phẩm. · Nguồn: chi tiết LSX bao gồm toàn bộ cấu thành
  - chưa rõ: sheet 1.2 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.2
  - chưa rõ: sheet 1.4 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4
  - chưa rõ: sheet 1.4.1 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.4.1
  - chưa rõ: sheet 1.3 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.3
  - chưa rõ: sheet 1.5 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.5
  - chưa rõ: sheet 1.6 *(theo chữ chú trong sheet)* — Lấy từ sheet 1.6
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Lệnh sản xuất (LSX) thành phẩm đang mở - LSX đã phát hành chưa hoàn thành (mã hàng, tên hàng hoá, tên pháp lý, thương hiệu, công ty tồn hoá 
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 4. BDM thành phẩm › Tổng hợp LSX TP, LSX TP
- **Liên quan (đoán):**
  - [4. BDM thành phẩm › LSX TP](#f11-s14) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, so hoa don
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > Ngày in | nhập |  |  |
| B | Nhập > STT | nhập |  |  |
| C | Lấy từ sheet 1.2 > Mã đơn đầu tiên phát sinh BDM | lấy từ nơi khác |  |  |
| D | Lấy từ sheet 1.2 > Ngày lên đơn | lấy từ nơi khác |  |  |
| E | Lấy từ sheet 1.2 > Mã hàng | lấy từ nơi khác |  |  |
| F | Lấy từ sheet 1.2 > Tên hàng | lấy từ nơi khác |  |  |
| G | Lấy từ sheet 1.2 > P/T | lấy từ nơi khác |  |  |
| H | Lấy từ sheet 1.2 > Tên Pháp Lý | lấy từ nơi khác |  |  |
| I | Lấy từ sheet 1.2 > Thương hiệu | lấy từ nơi khác |  |  |
| J | Lấy từ sheet 1.2 > ĐVT | lấy từ nơi khác |  |  |
| K | Lấy từ sheet 1.2 > Thể tích quy đổi (g/ml) | lấy từ nơi khác |  |  |
| L | Lấy từ sheet 1.2 > Thể tích trên nhãn | lấy từ nơi khác |  |  |
| M | Lấy từ sheet 1.2 > Quy cách thùng | lấy từ nơi khác |  |  |
| N | Lấy từ sheet 1.2 > Quy cách hộp | lấy từ nơi khác |  |  |
| O | Lấy từ sheet 1.2 > Mã SP gốc | lấy từ nơi khác |  |  |
| P | Lấy từ sheet 1.2 > Màu sản phẩm | lấy từ nơi khác |  |  |
| Q | Lấy từ sheet 1.2 > Thành phẩm/ Cấu thành (Nội Bộ) | lấy từ nơi khác |  |  |
| R | Lấy từ sheet 1.4 > Mã ruột NB | lấy từ nơi khác |  |  |
| S | Lấy từ sheet 1.4.1 > Mã ruột Thuế | lấy từ nơi khác |  |  |
| T | Lấy từ sheet 1.4.1 > Giá ruột NCC/CTY | lấy từ nơi khác |  |  |
| U | Lấy từ sheet 1.3 > VTBB | lấy từ nơi khác |  |  |
| V | Lấy từ sheet 1.3 > Mã phí GC | lấy từ nơi khác |  |  |
| W | Lấy từ sheet 1.3 > phí GC | lấy từ nơi khác |  |  |
| X | Lấy từ sheet 1.3 > PHÁP LÝ | lấy từ nơi khác |  |  |
| Y | Lấy từ sheet 1.5 > SL XK VTBB (Nội bộ) | lấy từ nơi khác |  |  |
| Z | Lấy từ sheet 1.6 > SL XL BTPR (Nội bộ) | lấy từ nơi khác |  |  |
| AA | Lấy từ sheet 1.6 > Số hoá đơn | lấy từ nơi khác |  |  |

<a id="f11-s13"></a>

## Phiếu in LSX

- **Mục đích (theo hướng dẫn):** Xuất/in phiếu lệnh sản xuất thành phẩm.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 26 dòng có chữ; dòng tiêu đề cột: 17.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > STT | nhập |  |  |
| B | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > Mã NVL | nhập |  |  |
| C | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > Tên NVL | nhập |  |  |
| D | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > ĐVT | nhập |  |  |
| E | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > Số lượng NVL/ 1 đơn vị SP | nhập |  |  |
| F | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > Số lượng NVL | tính | `="Ngày "&day(F6)&" tháng "&month(F6)&" năm "&YEAR(F6)` |  |
| G | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > Đơn vị cung ứng (CTY/NCC) | nhập |  |  |
| J | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > NHÀ PHÂN PHỐI DR XANH | nhập |  |  |
| K | I. NGUYÊN VẬT LIỆU VÀ VẬT TƯ BAO BÌ > DR XANH | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `B13`: `="Sản xuất "&F8`

<a id="f11-s14"></a>

## LSX TP

- **Mục đích (theo hướng dẫn):** Theo dõi và xử lý chi tiết lệnh sản xuất thành phẩm. (theo Mục lục)
- **Dòng đầu sheet:** *STT · Mã đơn đầu tiên phát sinh BDM · Ngày lên đơn · Mã hàng · Tên hàng · P/T · Tên Pháp Lý · Thương hiệu · ĐVT · Thể tích quy đổi (g/ml) · Thể tích trên nhãn · Quy cách thùng · Quy cách hộp · Mã SP gốc · Màu sản phẩm · Thành phẩm/ Cấu thàn*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 2.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › LSX TP](02-1-dau-vao-gia-von.md#f02-s15) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, ma vat tu, so hoa don
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › LSX TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s5) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, ma vat tu, so hoa don
  - [4. BDM thành phẩm › Tổng hợp LSX TP](#f11-s12) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dau tien phat sinh bdm, ma hang, ma sp goc, so hoa don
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

<a id="f11-s15"></a>

## Phiếu xuất kho SX TP

- **Mục đích (theo hướng dẫn):** Lập phiếu xuất kho nguyên liệu phục vụ sản xuất thành phẩm.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Bước làm việc:** B4 BDM TP, LSX, phiếu
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 22 dòng có chữ; dòng tiêu đề cột: 15.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 5.2 IN LSX

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã NVL | nhập |  |  |
| C | Tên NVL | nhập |  |  |
| E | ĐVT | nhập |  |  |
| F | Số lượng | tính | `="Ngày "&day(F7)&" tháng "&month(F7)&" năm "&YEAR(F7)` |  |
| G | Ghi chú | nhập |  |  |
| K | NHÀ PHÂN PHỐI DR XANH | nhập |  |  |
| L | DR XANH | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `I1`: `='5.2 IN LSX'!I1`

<a id="f11-s16"></a>

## Tổng hợp xuất bán TP

- **Mục đích (theo hướng dẫn):** Tổng hợp dữ liệu xuất bán thành phẩm.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
- **Bước làm việc:** B4 BDM TP, LSX, phiếu
- **Dòng đầu sheet:** *- Thống kê DS xuất bán NB dựa theo PHÁP LÝ*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | DANH SÁCH XUẤT BÁN > STT | nhập |  |  |
| B | DANH SÁCH XUẤT BÁN > NGÀY GỬI | nhập |  |  |
| C | DANH SÁCH XUẤT BÁN > MÃ HÀNG | nhập |  |  |
| D | DANH SÁCH XUẤT BÁN > TÊN HÀNG | nhập |  |  |
| E | DANH SÁCH XUẤT BÁN > TÊN PHÁP LÝ | nhập |  |  |
| F | DANH SÁCH XUẤT BÁN > SỐ LƯỢNG | nhập |  |  |
| G | DANH SÁCH XUẤT BÁN > ĐƠN GIÁ | nhập |  |  |
| H | DANH SÁCH XUẤT BÁN > THÀNH TIỀN | nhập |  |  |
| I | DANH SÁCH XUẤT BÁN > NGÀY YÊU CẦU XUẤT HÓA ĐƠN BÁN | nhập |  |  |

<a id="f11-s17"></a>

## Phiếu in xuất bán TP

- **Mục đích (theo hướng dẫn):** Lập/in phiếu xuất bán thành phẩm.
- **Bước · loại nghiệp vụ:** B4 · Xử lý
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
