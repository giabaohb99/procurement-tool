# 3. Duyệt đơn hàng QLDL

Nhóm: Drive QLDL (mới). Nguồn: `moi2/Drive QLDL (mới)/3. Duyệt đơn hàng QLDL.xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) *(theo tệp hướng dẫn)*; chuyển cho [4. BDM thành phẩm](11-4-bdm-thanh-pham.md) *(theo tệp hướng dẫn)*

## Mục lục

- [Mục Lục](#f10-s0)
- [Tổng hợp đơn hàng](#f10-s1)
- [Tổng duyệt đơn hàng](#f10-s2)
- [Chi tiết đơn hàng theo từng NCC](#f10-s3)
- [Đơn hàng ĐP NLBTP](#f10-s4)
- [Đơn hàng sự cố](#f10-s5)
- [XỬ LÝ LẠI ](#f10-s6)
- [Nhật ký phê duyệt](#f10-s7)

<a id="f10-s0"></a>

## Mục Lục

- **Mục đích (theo hướng dẫn):** Danh sách sheet, bấm để mở
- **Bước · loại nghiệp vụ:** Tra cứu
- **Dòng đầu sheet:** *STT · Tên sheet · Link · Loại nghiệp vụ · Chức năng · Ghi chú*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sheet | nhập |  |  |
| C | Link | nhập |  |  |
| D | Loại nghiệp vụ | nhập |  |  |
| E | Chức năng | nhập |  |  |
| F | Ghi chú | nhập |  |  |

<a id="f10-s1"></a>

## Tổng hợp đơn hàng

- **Mục đích (theo hướng dẫn):** Tổng hợp toàn bộ đơn hàng gia công từ các NCC GC từ drive ĐPTP
- **Bước · loại nghiệp vụ:** B3 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Công thức · Nhập (*) · Nhập (*) · Nhập (*) · Công thức (*) · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức ·*
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 6.
- **Nhận dữ liệu từ:**
  - [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) › DUYỆT ĐƠN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s10) *(theo chữ chú trong sheet)* — Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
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
| T | Mới/xử lý > Số ngày sản xuất | nhập |  |  |
| U | Mới/xử lý > Đã dự trù Nhãn mã yc | nhập |  |  |
| V | Mới/xử lý > Đã dự trù BTP MÃ YC | nhập |  |  |
| W | Mới/xử lý > Trạng thái NCC duyệt nhãn | nhập |  |  |
| X | Mới/xử lý > Giá bán chai/gói (giá thấp nhất CSBH) | nhập |  |  |
| Y | Mới/xử lý > Khảo sát VTBB | nhập |  |  |
| AA | Mới/xử lý > NCC sản xuất thực tế | nhập |  |  |
| AB | Mới/xử lý > Kiểm tra NCC | nhập |  |  |
| AC | Mới/xử lý > Ngày NB duyệt đủ điều kiện (7 BP) | nhập |  |  |
| AD | Mới/xử lý > Ngày đủ NVL (NL, VTBB) của NCC | nhập |  |  |
| AE | Mới/xử lý > Ngày NCC sản xuất (Nhập kho ngày cuối) | nhập |  |  |
| AF | Mới/xử lý > Số ngày gửi đơn hàng NCC (KD lên đơn) | nhập |  |  |
| AG | Mới/xử lý > CẢNH BÁO | nhập |  |  |
| AH | Mới/xử lý > Trạng thái đơn | nhập |  |  |
| AI | Mới/xử lý > Ngày gửi đơn NCC | nhập |  |  |
| AJ | Mới/xử lý > Ngày NCC xác nhận đủ NVL (NL/BTP, VTBB) | nhập |  |  |
| AK | Mới/xử lý > Ngày dự kiến NCC có hàng | nhập |  |  |
| AL | Mới/xử lý > Ngày gửi mẫu Lab | nhập |  |  |
| AM | Mới/xử lý > Ngày Lab phản hồi mẫu | nhập |  |  |
| AN | Mới/xử lý > Kết quả Lab | nhập |  |  |
| AO | Mới/xử lý > Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| AP | Mới/xử lý > Ghi chú NCC | nhập |  |  |
| AR | Mới/xử lý > SL mẫu Lab (chai/gói) | nhập |  |  |
| AS | Mới/xử lý > SL KD đặt hàng (chai/gói) | nhập |  |  |
| AT | Mới/xử lý > TC SL Gửi NCC (chai/gói) | nhập |  |  |
| AU | Mới/xử lý > TC SL NCC thực sản xuất (chai/gói) | nhập |  |  |
| AV | Mới/xử lý > TC SL xuất HĐ NCC (chai/gói) | nhập |  |  |
| AW | Mới/xử lý > TC SL đã nhận về (chai/gói) | nhập |  |  |
| AX | Mới/xử lý > SL còn lại chưa sản xuất (chai/gói) | nhập |  |  |
| AY | Mới/xử lý > SL đã NHẬN HĐ chưa nhận về (chai/gói) | nhập |  |  |
| AZ | Mới/xử lý > Cảnh báo | nhập |  |  |
| BB | Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG > BÊN MÌNH | lấy từ nơi khác |  |  |
| BC | Chạy từ cột AN AM AX AY - SHEET DUYỆT ĐƠN HÀNG > KHÁCH HÀNG | lấy từ nơi khác |  |  |
| BD | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > NCC | lấy từ nơi khác |  |  |
| BF | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > NCC | lấy từ nơi khác |  |  |
| BH | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > CẤU THÀNH NỘI BỘ | lấy từ nơi khác |  |  |
| BI | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > CẤU THÀNH THUẾ | lấy từ nơi khác |  |  |
| BJ | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Tháng | lấy từ nơi khác |  |  |
| BK | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Năm | lấy từ nơi khác |  |  |
| BL | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Quí | lấy từ nơi khác |  |  |
| BM | Chạy từ cột AN AO AZ BA - SHEET DUYỆT ĐƠN HÀNG > Năm.Tháng | lấy từ nơi khác |  |  |

<a id="f10-s2"></a>

## Tổng duyệt đơn hàng

- **Mục đích (theo hướng dẫn):** Tổng hợp và theo dõi tình trạng duyệt đơn hàng theo các điều kiện sản xuất từ drive ĐPTP
- **Bước · loại nghiệp vụ:** B3 · Nhận thông tin 100%
- **Bước làm việc:** B3 Duyệt đơn hàng
- **Dòng đầu sheet:** *Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · *
- **Quy mô:** 9 dòng có chữ; dòng tiêu đề cột: 5.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › DUYỆT ĐƠN HÀNG (ĐP TP)](02-1-dau-vao-gia-von.md#f02-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › DUYỆT ĐƠN HÀNG (ĐP TP)](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s3) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [3. Duyệt đơn hàng QLDL › Chi tiết đơn hàng theo từng NCC](#f10-s3) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | ĐỦ ĐIỀU KIỆN NB (7 BP) | nhập |  |  |
| B | Ngày NB duyệt đủ điều kiện | nhập |  |  |
| C | STT | nhập |  |  |
| D | Mã đơn đặt hàng (PO) | nhập |  |  |
| E | Trạng thái | nhập |  |  |
| F | NCC đề xuất/mong muốn | nhập |  |  |
| G | Ngày đơn hàng | nhập |  |  |
| H | Thương hiệu | nhập |  |  |
| I | Mã hàng | nhập |  |  |
| J | Tên hàng | nhập |  |  |
| K | Phân loại | nhập |  |  |
| L | Tên pháp lý | nhập |  |  |
| M | Đơn vị sản xuất trên nhãn | nhập |  |  |
| N | ĐVT | nhập |  |  |
| O | Mã BDM BTP | nhập |  |  |
| P | Quy cách thùng | nhập |  |  |
| Q | SL thành phẩm (thùng) | nhập |  |  |
| R | Sl thành phẩm (chai/gói) | nhập |  |  |
| S | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| T | Yêu cầu khác | nhập |  |  |
| U | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| V | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| W | Số ngày sản xuất | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | nhập |  |  |
| Y | Đã dự trù BTP MÃ YC | nhập |  |  |
| Z | Trạng thái NCC duyệt nhãn | nhập |  |  |
| AA | Giá bán chai/gói (giá thấp nhất CSBH) | nhập |  |  |
| AB | Khảo sát VTBB | nhập |  |  |
| AD | Ngày duyệt | nhập |  |  |
| AE | Trạng thái duyệt | nhập |  |  |
| AF | NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AG | Đơn vị sản xuất trên nhãn | nhập |  |  |
| AH | Công ty cấu thành | nhập |  |  |
| AI | Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AJ | Ghi chú | nhập |  |  |
| AL | Ngày duyệt | nhập |  |  |
| AM | Trạng thái duyệt | nhập |  |  |
| AN | Sự cố có liên quan | nhập |  |  |
| AO | Số lượng mẫu (chai/gói) | nhập |  |  |
| AQ | Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AR | Ngày đủ NL/BTP Thuế | nhập |  |  |
| AS | Ngày duyệt | nhập |  |  |
| AT | Trạng thái duyệt | nhập |  |  |
| AU | Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AV | Mã BDM NL/BTP THUẾ | nhập |  |  |
| AW | Ngày sản xuất BTP | nhập |  |  |
| AX | CÔNG THỨC | nhập |  |  |
| AY | MÀU BTP | nhập |  |  |
| AZ | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BA | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BB | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BC | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BD | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BE | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BG | CẤU THÀNH THUẾ > Ngày đủ VTBB Nội bộ | nhập |  |  |
| BH | CẤU THÀNH THUẾ > Ngày đủ VTBB Thuế | nhập |  |  |
| BI | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BJ | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BK | CẤU THÀNH THUẾ > Mã BDM VTBB Nội bộ | nhập |  |  |
| BL | CẤU THÀNH THUẾ > Mã BDM VTBB Thuế | nhập |  |  |
| BM | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BN | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BO | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BP | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BQ | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BR | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BT | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BU | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BV | CẤU THÀNH THUẾ > Hóa đơn lấy từ NCC | lấy từ nơi khác |  |  |
| BW | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |

<a id="f10-s3"></a>

## Chi tiết đơn hàng theo từng NCC

- **Mục đích (theo hướng dẫn):** Theo dõi chi tiết đơn hàng, số lượng và thông tin sản xuất theo từng NCC GC.
- **Bước · loại nghiệp vụ:** B3 · Xử lý
- **Dòng đầu sheet:** *Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · Công thức · *
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Đơn hàng khách đang chờ thuộc NCC này - Đơn hàng khách đang chờ đang thuộc NCC này, không bao gồm ngày cam kết giao (điều phối thành phẩm cậ
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 2 KINH DOANH](29-danh-gia-ngung-hop-tac-ncc.md#f29-s9) *(theo chữ chú trong sheet)* — Nguồn: 3. Duyệt đơn hàng QLDL › Chi tiết đơn hàng theo từng NCC GC
- **Liên quan (đoán):**
  - [3. Duyệt đơn hàng QLDL › Tổng duyệt đơn hàng](#f10-s2) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | ĐỦ ĐIỀU KIỆN NB (7 BP) | nhập |  |  |
| B | Ngày NB duyệt đủ điều kiện | nhập |  |  |
| C | STT | nhập |  |  |
| D | Mã đơn đặt hàng (PO) | nhập |  |  |
| E | Trạng thái | nhập |  |  |
| F | NCC đề xuất/mong muốn | nhập |  |  |
| G | Ngày đơn hàng | nhập |  |  |
| H | Thương hiệu | nhập |  |  |
| I | Mã hàng | nhập |  |  |
| J | Tên hàng | nhập |  |  |
| K | Phân loại | nhập |  |  |
| L | Tên pháp lý | nhập |  |  |
| M | Đơn vị sản xuất trên nhãn | nhập |  |  |
| N | ĐVT | nhập |  |  |
| O | Mã BDM BTP | nhập |  |  |
| P | Quy cách thùng | nhập |  |  |
| Q | SL thành phẩm (thùng) | nhập |  |  |
| R | Sl thành phẩm (chai/gói) | nhập |  |  |
| S | Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| T | Yêu cầu khác | nhập |  |  |
| U | Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | nhập |  |  |
| V | NVL khách mang qua (ghi rõ chi tiết) | nhập |  |  |
| W | Số ngày sản xuất | nhập |  |  |
| X | Đã dự trù Nhãn mã yc | nhập |  |  |
| Y | Đã dự trù BTP MÃ YC | nhập |  |  |
| Z | Trạng thái NCC duyệt nhãn | nhập |  |  |
| AA | Giá bán chai/gói (giá thấp nhất CSBH) | nhập |  |  |
| AB | Khảo sát VTBB | nhập |  |  |
| AD | Ngày duyệt | nhập |  |  |
| AE | Trạng thái duyệt | nhập |  |  |
| AF | NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AG | Đơn vị sản xuất trên nhãn | nhập |  |  |
| AH | Công ty cấu thành | nhập |  |  |
| AI | Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AJ | Ghi chú | nhập |  |  |
| AL | Ngày duyệt | nhập |  |  |
| AM | Trạng thái duyệt | nhập |  |  |
| AN | Sự cố có liên quan | nhập |  |  |
| AO | Số lượng mẫu (chai/gói) | nhập |  |  |
| AQ | Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AR | Ngày đủ NL/BTP Thuế | nhập |  |  |
| AS | Ngày duyệt | nhập |  |  |
| AT | Trạng thái duyệt | nhập |  |  |
| AU | Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AV | Mã BDM NL/BTP THUẾ | nhập |  |  |
| AW | Ngày sản xuất BTP | nhập |  |  |
| AX | CÔNG THỨC | nhập |  |  |
| AY | MÀU BTP | nhập |  |  |
| AZ | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BA | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BB | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BC | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BD | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BE | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BG | CẤU THÀNH THUẾ > Ngày đủ VTBB Nội bộ | nhập |  |  |
| BH | CẤU THÀNH THUẾ > Ngày đủ VTBB Thuế | nhập |  |  |
| BI | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BJ | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BK | CẤU THÀNH THUẾ > Mã BDM VTBB Nội bộ | nhập |  |  |
| BL | CẤU THÀNH THUẾ > Mã BDM VTBB Thuế | nhập |  |  |
| BM | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BN | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BO | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BP | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BQ | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BR | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BT | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BU | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BV | CẤU THÀNH THUẾ > Hóa đơn lấy từ NCC | lấy từ nơi khác |  |  |
| BW | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |

<a id="f10-s4"></a>

## Đơn hàng ĐP NLBTP

- **Bước làm việc:** B3 Duyệt đơn hàng
- **Dòng đầu sheet:** *1. YÊU CẦU MUA NL, BTP · Thời gian: - cung cấp cho KD thời gian quy định có hàng. + Phối BTP + Mua NL/BTP · 2. ĐP NL/BTP TRẢ THÔNG TIN LẠI CHO KD*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 3.
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Điều phối ĐH NLBTP](02-1-dau-vao-gia-von.md#f02-s18) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Điều phối ĐH NLBTP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s14) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat
  - [2. Đầu vào nội bộ QLDL › Đơn hàng ĐP NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm nl btp noi bo, ma bdm nl btp thue, ma don dat hang po, ma nl btp, ma yeu cau khao sat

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
| O | YC KD > Số lượng cần mua | nhập |  |  |
| P | YC KD > Ngày yêu cầu sẵn kho | nhập |  |  |
| Q | YC KD > Yêu cầu khác | nhập |  |  |
| R | YC KD > Mã yêu cầu khảo sát | nhập |  |  |
| S | YC KD > Giá yêu cầu (theo ĐVT) | nhập |  |  |
| T | YC KD > Ngày dự kiến bán hết NL/BTP | nhập |  |  |
| AA | ĐP NL/BTP > NCC NL/BTP | nhập |  |  |
| AB | ĐP NL/BTP > Số lượng đã gửi mua NCC | nhập |  |  |
| AC | ĐP NL/BTP > Ngày dự kiến NCC có hàng | nhập |  |  |
| AD | ĐP NL/BTP > Kho nhập | nhập |  |  |
| AE | ĐP NL/BTP > Số lần nhập kho tại NCC GC | nhập |  |  |
| AK | ĐP NL/BTP > Tổng số lượng nhập kho | nhập |  |  |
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
| AZ | ĐP NL/BTP > HSD còn lại (ngày) | nhập |  |  |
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

<a id="f10-s5"></a>

## Đơn hàng sự cố

- **Mục đích (theo hướng dẫn):** Tổng hợp các đơn hàng phát sinh sự cố cần xử lý.
- **Bước · loại nghiệp vụ:** B3 · Xử lý
- **Dòng đầu sheet:** *Các yêu cầu bộ phận thực hiện hỗ trợ sự cố · Giai đoạn 1 · Giai đoạn 2 · Bộ phận trả kết quả*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 2.
- **Liên quan (đoán):**
  - [2. Đầu vào nội bộ QLDL › Đơn hàng sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s5) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dat hang gap su co neu co, ma hang, ma su co
  - [2. Đầu vào nội bộ QLDL › TIẾN ĐỘ XLY CÁC BP](09-2-dau-vao-noi-bo-qldl.md#f09-s14) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dat hang gap su co neu co, ma hang, ma su co
  - [Sự cố sản xuất › TIẾN ĐỘ XLY CÁC BP](22-su-co-san-xuat.md#f22-s4) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don dat hang gap su co neu co, ma hang, ma su co

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > STT | nhập |  |  |
| B | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Mã sự cố | nhập |  |  |
| C | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > NCC GC | nhập |  |  |
| D | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Thương hiệu | nhập |  |  |
| E | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Công ty nhận hoá đơn | nhập |  |  |
| F | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Tên pháp lý | nhập |  |  |
| H | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Phân nhóm lỗi tạm | nhập |  |  |
| I | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Mã đơn đặt hàng gặp sự cố (nếu có) | nhập |  |  |
| J | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Mã hàng | nhập |  |  |
| K | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Tên hàng | nhập |  |  |
| L | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > DVT | nhập |  |  |
| M | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Tổng số lượng cần xử lý | nhập |  |  |
| N | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Ngày yêu cầu bộ phận | nhập |  |  |
| O | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > BP phụ trách | nhập |  |  |
| P | Các yêu cầu bộ phận thực hiện hỗ trợ sự cố > Yêu cầu từ XLSC | nhập |  |  |
| Q | Giai đoạn 1 > Ngày yêu cầu trả kết quả | nhập |  |  |
| S | Giai đoạn 2 > Ngày dự kiến trả KQ | nhập |  |  |
| T | Giai đoạn 2 > Ngày hoàn thành | nhập |  |  |
| U | Bộ phận trả kết quả > File/Thông tin | nhập |  |  |
| V | Bộ phận trả kết quả > Mức độ ảnh hưởng sản xuất | nhập |  |  |
| W | Bộ phận trả kết quả > Kết quả | nhập |  |  |
| X | Bộ phận trả kết quả > Ghi chú | nhập |  |  |

<a id="f10-s6"></a>

## XỬ LÝ LẠI 

- **Bước · loại nghiệp vụ:** B3 · Xử lý
- **Bước làm việc:** B3 Duyệt đơn hàng
- **Dòng đầu sheet:** *Nhà cung cấp chỉ định xử lý lại sự cố · Mã được lấy từ cột AO - sheet tổng hợp sự cố · Nhận sự điều phối thành phẩm phụ trách · Ngày yêu cầu xử lý lại · Dựa vào các thông tin sự số tra cưu và truy vấn đến mã đơn đặt hàng · Thương hiệu công *
- **Quy mô:** 4 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [2. Đầu vào nội bộ QLDL › Tổng hợp sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s12) *(theo chữ chú trong sheet)* — Mã được lấy từ cột AO - sheet tổng hợp sự cố
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › YÊU CẦU XỬ LÝ LẠI ](02-1-dau-vao-gia-von.md#f02-s8) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › YÊU CẦU XỬ LÝ LẠI ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s17) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
  - [Sự cố sản xuất › YÊU CẦU ĐP XLY LẠI](22-su-co-san-xuat.md#f22-s5) *(đoán theo cột khóa chung)* — cùng cột khóa: ma bdm btp kd, ma bdm nl btp noi bo, ma bdm nl btp thue, ma bdm vtbb noi bo, ma bdm vtbb thue
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Nhà cung cấp chỉ định xử lý lại sự cố > NCC chỉ định | nhập |  |  |
| C | Mã được lấy từ cột AO - sheet tổng hợp sự cố > Mã yêu cầu xử lý | lấy từ nơi khác |  |  |
| D | Nhận sự điều phối thành phẩm phụ trách > Nhân sự yêu cầu | nhập |  |  |
| E | Ngày yêu cầu xử lý lại > Ngày yêu cầu | nhập |  |  |
| F | Dựa vào các thông tin sự số tra cưu và truy vấn đế > Mã đơn đặt hàng truy vấn được | nhập |  |  |
| G | Thương hiệu công ty nội bộ > Thương hiệu | nhập |  |  |
| H | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Mã hàng | lấy từ nơi khác |  |  |
| I | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Tên hàng | lấy từ nơi khác |  |  |
| J | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Tên pháp lý | lấy từ nơi khác |  |  |
| K | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Mã BDM BTP KD | lấy từ nơi khác |  |  |
| L | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Ngày đặt hàng | lấy từ nơi khác |  |  |
| M | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Ngày sản xuất trên nhãn | lấy từ nơi khác |  |  |
| N | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Quy cách thùng | lấy từ nơi khác |  |  |
| O | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > SL Thùng | lấy từ nơi khác |  |  |
| P | SẢN PHẨM CẦN XỬ LÝ (chạy từ đơn đặt hàng) > Sl thành phẩm | tính | `=O4*N4+2` |  |
| Q | SẢN PHẨM SAU XỬ LÝ > Thương hiệu | ghi là tính, chưa có công thức |  |  |
| R | SẢN PHẨM SAU XỬ LÝ > Mã hàng | nhập |  |  |
| S | SẢN PHẨM SAU XỬ LÝ > Tên hàng | ghi là tính, chưa có công thức |  |  |
| T | SẢN PHẨM SAU XỬ LÝ > Tên pháp lý | ghi là tính, chưa có công thức |  |  |
| U | SẢN PHẨM SAU XỬ LÝ > ĐVT | ghi là tính, chưa có công thức |  |  |
| V | SẢN PHẨM SAU XỬ LÝ > Mã BDM BTP KD | nhập |  |  |
| W | SẢN PHẨM SAU XỬ LÝ > Quy cách thùng | nhập |  |  |
| X | SẢN PHẨM SAU XỬ LÝ > SL thùng yêu cầu xử lý | nhập |  |  |
| Y | SẢN PHẨM SAU XỬ LÝ > Số lượng thành phẩm sau xử ly (dự kiến) | nhập |  |  |
| Z | SẢN PHẨM SAU XỬ LÝ > Ngày yêu cầu sẵn kho NCC | nhập |  |  |
| AA | SẢN PHẨM SAU XỬ LÝ > Ghi chú (Ngày SX (yêu cầu trên nhãn)) | nhập |  |  |
| AC | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AD | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AE | SẢN PHẨM SAU XỬ LÝ > NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AF | SẢN PHẨM SAU XỬ LÝ > Đơn vị sản xuất trên nhãn | nhập |  |  |
| AG | SẢN PHẨM SAU XỬ LÝ > Công ty cấu thành | nhập |  |  |
| AH | SẢN PHẨM SAU XỬ LÝ > Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AI | SẢN PHẨM SAU XỬ LÝ > Ghi chú | nhập |  |  |
| AK | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AL | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AM | SẢN PHẨM SAU XỬ LÝ > Sự cố có liên quan | nhập |  |  |
| AN | SẢN PHẨM SAU XỬ LÝ > Số lượng mẫu (chai/gói) | nhập |  |  |
| AP | SẢN PHẨM SAU XỬ LÝ > Ngày đủ NL/BTP Nội bộ | nhập |  |  |
| AQ | SẢN PHẨM SAU XỬ LÝ > Ngày đủ NL/BTP Thuế | nhập |  |  |
| AR | SẢN PHẨM SAU XỬ LÝ > Ngày duyệt | nhập |  |  |
| AS | SẢN PHẨM SAU XỬ LÝ > Trạng thái duyệt | nhập |  |  |
| AT | SẢN PHẨM SAU XỬ LÝ > Mã BDM NL/BTP Nội bộ | nhập |  |  |
| AU | SẢN PHẨM SAU XỬ LÝ > Mã BDM NL/BTP THUẾ | nhập |  |  |
| AV | SẢN PHẨM SAU XỬ LÝ > Ngày sản xuất BTP | nhập |  |  |
| AW | SẢN PHẨM SAU XỬ LÝ > CÔNG THỨC | nhập |  |  |
| AX | SẢN PHẨM SAU XỬ LÝ > MÀU BTP | nhập |  |  |
| AY | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| AZ | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BA | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BB | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BC | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BD | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BF | CẤU THÀNH THUẾ > Ngày đủ VTBB Nội bộ | nhập |  |  |
| BG | CẤU THÀNH THUẾ > Ngày đủ VTBB Thuế | nhập |  |  |
| BH | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BI | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BJ | CẤU THÀNH THUẾ > Mã BDM VTBB Nội bộ | nhập |  |  |
| BK | CẤU THÀNH THUẾ > Mã BDM VTBB Thuế | nhập |  |  |
| BL | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BM | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BN | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BO | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BP | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BQ | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BS | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BT | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BU | CẤU THÀNH THUẾ > Hóa đơn lấy từ NCC | lấy từ nơi khác |  |  |
| BV | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| BX | CẤU THÀNH THUẾ > Ngày duyệt | nhập |  |  |
| BY | CẤU THÀNH THUẾ > Trạng thái duyệt | nhập |  |  |
| BZ | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| CB | CẤU THÀNH THUẾ > Ngày duyệt QLSX | nhập |  |  |
| CC | CẤU THÀNH THUẾ > QLSX duyệt | nhập |  |  |
| CD | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| CF | CẤU THÀNH THUẾ > Ngày dự kiến | nhập |  |  |
| CG | CẤU THÀNH THUẾ > Ngày hoàn thành (bao gồm full quy trình điều phối) | nhập |  |  |
| CH | CẤU THÀNH THUẾ > Số lượng hoàn thành | nhập |  |  |
| CI | CẤU THÀNH THUẾ > Diễn giải biến động kế hoạch sản xuất | nhập |  |  |
| CJ | CẤU THÀNH THUẾ > Ngày dự kiến NCC có hàng | nhập |  |  |
| CK | CẤU THÀNH THUẾ > Ngày dự kiến NCC có hàng | nhập |  |  |
| CL | CẤU THÀNH THUẾ > Ngày gửi mẫu Lab | nhập |  |  |
| CM | CẤU THÀNH THUẾ > Ngày Lab phản hồi mẫu | nhập |  |  |
| CN | CẤU THÀNH THUẾ > Kết quả Lab | nhập |  |  |
| CO | CẤU THÀNH THUẾ > Trạng thái đơn hàng | nhập |  |  |
| CP | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |

<a id="f10-s7"></a>

## Nhật ký phê duyệt

- **Mục đích (theo hướng dẫn):** ★ MỚI – Ghi mỗi lần trình duyệt chiết khấu, phí phạt, xử lý sự cố, đơn hàng: người đề xuất, người duyệt, kết quả
- **Bước · loại nghiệp vụ:** B3 · Xử lý
- **Bước làm việc:** B3 Duyệt đơn hàng
- **Dòng đầu sheet:** *★ SHEET MỚI BỔ SUNG (30/11/2026) – nếu không dùng, xóa sheet này*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày | nhập |  |  |
| B | Loại | nhập |  |  |
| C | Mã đơn / LSX | nhập |  |  |
| D | NCC | nhập |  |  |
| E | Nội dung | nhập |  |  |
| F | Số tiền | nhập |  |  |
| G | Người đề xuất | nhập |  |  |
| H | Người duyệt | nhập |  |  |
| I | Kết quả | nhập |  |  |
| J | Ngày duyệt | nhập |  |  |
| K | Sheet liên quan | nhập |  |  |
| L | Ghi chú | nhập |  |  |
