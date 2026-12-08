# 4. XUẤT NHẬP TỒN - VTBB

Nhóm: Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI). Nguồn: `moi3/4. XUẤT NHẬP TỒN - VTBB.xlsx`. [Về cây danh mục](README.md)

Cả tệp: chuyển cho [2. Đầu vào nội bộ QLDL › BĐM VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s6) *(theo tệp hướng dẫn)*; chuyển cho [2. Đầu vào nội bộ QLDL › NHẬP KHO VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s7) *(theo tệp hướng dẫn)*; chuyển cho [2. Đầu vào nội bộ QLDL › Đối chiếu tồn kho VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s10) *(theo tệp hướng dẫn)*; chuyển cho [2. Đầu vào nội bộ QLDL › XK SX VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s18) *(theo tệp hướng dẫn)*

## Mục lục

- [📖 HƯỚNG DẪN](#f23-s0)
- [MỤC LỤC](#f23-s1)
- [DATA 1](#f23-s2)
- [DATA 2](#f23-s3)
- [ĐIỀU PHỐI](#f23-s4)
- [YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG](#f23-s5)
- [LỊCH SỬ TỪ SỰ CỐ ](#f23-s6)
- [DATA THU MUA TRẢ KQ](#f23-s7)
- [KHAI BÁO VTBB](#f23-s8)
- [PYCMUA-KQMUA KD](#f23-s9)
- [PYC KHẢO SÁT VTBB](#f23-s10)
- [TRẢ KQ KHẢO SÁT VTBB](#f23-s11)
- [KHẢO SÁT CÔNG NGHỆ  VTBB](#f23-s12)
- [CỌC NHÃN VTBB](#f23-s13)
- [MẪU CHO TẶNG VTBB](#f23-s14)
- [THÔNG TIN](#f23-s15)
- [BDM VTBB](#f23-s16)
- [NHẬP KHO VTBB](#f23-s17)
- [XUẤT KHO VTBB SX](#f23-s18)
- [DATA MỚI](#f23-s19)
- [XUẤT KHO VTBB NGOÀI SX](#f23-s20)
- [TỒN KHO](#f23-s21)
- [TỒN KHO THEO KỲ](#f23-s22)
- [TỒN KHO MẪU 9.10](#f23-s23)
- [LỊCH SỬ (BỎ)](#f23-s24)
- [DỮ LIỆU NCC](#f23-s25)
- [ĐỐI CHIẾU NCC](#f23-s26)
- [ĐỐI CHIẾU CÁC LẦN ](#f23-s27)
- [LỊCH SỬ ĐỐI CHIẾU](#f23-s28)
- [1. Phiếu đề nghị mua hàng hoá d](#f23-s29)
- [3.Phiếu yêu cầu xuất hoá đơn](#f23-s30)
- [2.Phiếu đề nghị xuất bán nội bộ](#f23-s31)
- [4.Phiếu đề nghị xuất ](#f23-s32)
- [5. Phiếu đề nghị nhập](#f23-s33)
- [6. Phiếu đề nghị chuyển](#f23-s34)
- [7.Phiếu đề nghị đưa vào chi phí](#f23-s35)
- [9.Phiếu BDM VTBB TP](#f23-s36)

<a id="f23-s0"></a>

## 📖 HƯỚNG DẪN

- **Mục đích (theo hướng dẫn):** Gợi ý họp 23/06: Cần dữ liệu gì trong các báo cáo này Các điều kiện lọc theo tháng, NCC, Kho chứa,... (theo Mục lục)
- **Dòng đầu sheet:** *📦 HƯỚNG DẪN SỬ DỤNG HỆ THỐNG QUẢN LÝ KHO VTBB*
- **Quy mô:** 27 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › DỮ LIỆU NCC](#f23-s25) *(theo chữ chú trong sheet)* — THÔNG TIN → khai báo mức tồn an toàn (Min), MOQ theo từng Mã + Kho DỮ LIỆU NCC → dán số liệu NCC gửi về để đối chiếu (PHẢI chọn đúng Kho ở c

<a id="f23-s1"></a>

## MỤC LỤC

- **Dòng đầu sheet:** *Stt · Tên · Link · Mục đích · Nguyên tắc*
- **Quy mô:** 33 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Stt | nhập |  |  |
| B | Tên | nhập |  |  |
| C | Link | nhập |  |  |
| D | Mục đích | nhập |  |  |
| E | Nguyên tắc | nhập |  |  |

<a id="f23-s2"></a>

## DATA 1

- **Mục đích (theo hướng dẫn):** Danh mục, thông tin cố định phục vụ cho các sheet khác của link lấy từ DATA ĐẦU VÀO SX (theo Mục lục)
- **Quy mô:** 3000 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Nhận dữ liệu từ:**
  - tệp ngoài chưa có quyền xem, mã ...GRwqSU *(chắc chắn)* — IMPORTRANGE từ tệp khác
  - [4. XUẤT NHẬP TỒN - VTBB › THÔNG TIN](#f23-s15) *(theo chữ chú trong sheet)* — Mục lục: Danh mục, thông tin cố định phục vụ cho các sheet khác của link lấy từ DATA ĐẦU VÀO SX
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 1
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `=IMPORTRANGE("[tệp: tệp ngoài chưa có quyền xem, mã ...GRwqSU]","DATA 1!A4:DV")` |  |
| B | (không tên) | tính | `="COMPUTED_VALUE"` |  |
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
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| W | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Y | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| CZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DA | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DG | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| DV | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f23-s3"></a>

## DATA 2

- **Mục đích (theo hướng dẫn):** Mã VTBB, tên VTBB. Data được lấy từ DATA ĐẦU VÀO SX (theo Mục lục)
- **Dòng đầu sheet:** *Stt · Phân loại · Chất liệu · Mã VTBB · Tên VTBB · ĐVT*
- **Quy mô:** 2999 dòng có chữ; dòng tiêu đề cột: 2.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 2
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Stt | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| B | Phân loại | tính | `="COMPUTED_VALUE"` |  |
| C | Chất liệu | tính | `="COMPUTED_VALUE"` |  |
| D | Mã VTBB | tính | `="COMPUTED_VALUE"` |  |
| E | Tên VTBB | tính | `="COMPUTED_VALUE"` |  |
| F | ĐVT | tính | `="COMPUTED_VALUE"` |  |

<a id="f23-s4"></a>

## ĐIỀU PHỐI

- **Mục đích (theo hướng dẫn):** Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin xuất đơn hàng Có trả thông tin duyệt VTBB về ĐP TP (theo Mục lục)
- **Quy mô:** 1568 dòng có chữ; dòng tiêu đề cột: 8.
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG](#f23-s5) *(theo chữ chú trong sheet)* — Mục lục: Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin đơn hàng yêu cầu xử lý lại hàng Có trả thông tin duyệt VTBB về ĐP TP
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): PHỐI
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` |  |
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
| M | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| N | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| O | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| P | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Q | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| R | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| S | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| T | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| W | (không tên) | tính | `="COMPUTED_VALUE"` |  |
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
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BK | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BL | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BO | Ngày đủ VTBB Nội bộ | nhập |  |  |
| BP | Ngày đủ VTBB Thuế | nhập |  |  |
| BQ | Ngày duyệt | nhập |  |  |
| BR | Trạng thái duyệt | nhập |  |  |
| BS | Mã BDM VTBB Nội bộ | nhập |  |  |
| BT | Mã BDM VTBB Thuế | nhập |  |  |
| BU | CẤU THÀNH NỘI BỘ > BÊN MÌNH | nhập |  |  |
| BV | CẤU THÀNH NỘI BỘ > KHÁCH HÀNG | nhập |  |  |
| BW | CẤU THÀNH NỘI BỘ > NCC | nhập |  |  |
| BX | CẤU THÀNH THUẾ > BÊN MÌNH | nhập |  |  |
| BY | CẤU THÀNH THUẾ > NCC | nhập |  |  |
| BZ | CẤU THÀNH THUẾ > Ghi chú | nhập |  |  |
| DA | (không tên) | tính | `=IF(OR($Q12="",$AE12=""),"",IF(AND(ISNUMBER($Q12),ISNUMBER($AE12)),$AE12-$Q12,""))` |  |
| DB | (không tên) | tính | `=IF($C12="","",IF($Z12="Chưa gửi đơn","Chưa gán NCC",IF($CK12="CHƯA đủ VTBB","Nội bộ (chưa đủ VTBB)",IF(OR($BA12="Không đủ điều kiện",$CK12="Chờ duyệt"),"Nội bộ (chưa đủ điều kiện)",IF(AND(DA12<>"",ISNUMBER(DA12),DA12>0),"NCC trễ hẹn",IF(DA12<>"","Đúng/sớm hẹn","Chưa xác định"))))))` |  |

Ô tính phía trên bảng (tổng, tham số):

- `A1`: `=IMPORTRANGE("[tệp: Bản sao của ĐIỀU PHỐI THÀNH PHẨM (NHÁP)]","ĐIỀU PHỐI!A1:BM")`
- `AA1`: `="COMPUTED_VALUE"`
- `BB1`: `="COMPUTED_VALUE"`
- `A3`: `="COMPUTED_VALUE"`
- `B3`: `="COMPUTED_VALUE"`
- `C3`: `="COMPUTED_VALUE"`
- `D3`: `="COMPUTED_VALUE"`
- `E3`: `="COMPUTED_VALUE"`
- `F3`: `="COMPUTED_VALUE"`
- `G3`: `="COMPUTED_VALUE"`
- `H3`: `="COMPUTED_VALUE"`
- `I3`: `="COMPUTED_VALUE"`
- `J3`: `="COMPUTED_VALUE"`
- `K3`: `="COMPUTED_VALUE"`
- `L3`: `="COMPUTED_VALUE"`
- `M3`: `="COMPUTED_VALUE"`
- `N3`: `="COMPUTED_VALUE"`
- `O3`: `="COMPUTED_VALUE"`
- `P3`: `="COMPUTED_VALUE"`
- `Q3`: `="COMPUTED_VALUE"`

<a id="f23-s5"></a>

## YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG

- **Mục đích (theo hướng dẫn):** Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin đơn hàng yêu cầu xử lý lại hàng Có trả thông tin duyệt VTBB về ĐP TP (theo Mục lục)
- **Dòng đầu sheet:** *YÊU CẦU ĐP XỬ LÝ LẠI (Sự cố yêu cầu ĐP TP -> ĐP TP trả lại KQ cho Sự cố)*
- **Quy mô:** 12 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › ĐIỀU PHỐI](#f23-s4) *(theo chữ chú trong sheet)* — Mục lục: Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin đơn hàng yêu cầu xử lý lại hàng Có trả thông tin duyệt VTBB về ĐP TP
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

<a id="f23-s6"></a>

## LỊCH SỬ TỪ SỰ CỐ 

- **Mục đích (theo hướng dẫn):** Data đầu vào - nhận từ XLSC (theo Mục lục)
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

<a id="f23-s7"></a>

## DATA THU MUA TRẢ KQ

- **Mục đích (theo hướng dẫn):** Data lấy từ dữ liệu thu mua trả kết qua mua hàng để lấy thông tin cho nhận hàng Tự trích vế app, yc IT làm form báo cáo này trên app (theo Mục lục)
- **Dòng đầu sheet:** *Stt · Ngày tiếp nhận · Ngày yêu cầu có hàng · Ngày dự kiến nhận tại kho · Ngày nhận thực tế · Bộ phận/Cá nhân đặt hàng · Pháp lý lấy hóa đơn · NSPT · NCC VTBB/NL trong nước · Mã đơn Misa · Phân loại VTBB/NL · Mã VTBB/NL · Tên VTBB/NL · Xuất*
- **Quy mô:** 1 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › THÔNG TIN](#f23-s15) *(theo chữ chú trong sheet)* — Mục lục: Data lấy từ dữ liệu thu mua trả kết qua mua hàng để lấy thông tin cho nhận hàng Tự trích vế app, yc IT làm form báo cáo này trên ap
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB](#f23-s17) *(chắc chắn)* — công thức trỏ sang sheet này
- **Liên quan (đoán):**
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › CN VTBB, NL, BTP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s13) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma vtbb nl, so hoa don
  - [5. Theo dõi mua NL_BTP_VTBB (QLDL) › Tiến độ mua, trả hàng](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s1) *(đoán theo cột khóa chung)* — cùng cột khóa: ma don misa, ma vtbb nl, so hoa don
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Stt | nhập |  |  |
| B | Ngày tiếp nhận | nhập |  |  |
| C | Ngày yêu cầu có hàng | nhập |  |  |
| D | Ngày dự kiến nhận tại kho | nhập |  |  |
| E | Ngày nhận thực tế | nhập |  |  |
| F | Bộ phận/Cá nhân đặt hàng | nhập |  |  |
| G | Pháp lý lấy hóa đơn | nhập |  |  |
| H | NSPT | nhập |  |  |
| I | NCC VTBB/NL trong nước | nhập |  |  |
| J | Mã đơn Misa | nhập |  |  |
| K | Phân loại VTBB/NL | nhập |  |  |
| L | Mã VTBB/NL | nhập |  |  |
| M | Tên VTBB/NL | nhập |  |  |
| N | Xuất xứ/ Thông số kỹ thuật/ chất liệu | nhập |  |  |
| O | Tên trên hóa đơn VTBB/NL | nhập |  |  |
| P | Trạng thái | nhập |  |  |
| Q | NCC có sẵn hàng | nhập |  |  |
| R | Kho nhận | nhập |  |  |
| S | Đơn vị vận chuyển | nhập |  |  |
| T | Số lượng gửi vận chuyển | nhập |  |  |
| U | ĐVT vận chuyển | nhập |  |  |
| V | Số lượng yêu cầu | nhập |  |  |
| W | ĐVT | nhập |  |  |
| X | Số lượng đặt NCC | nhập |  |  |
| Y | Số lượng đã nhận | nhập |  |  |
| Z | Đơn giá | nhập |  |  |
| AA | VAT | nhập |  |  |
| AB | Thành tiền đơn hàng | nhập |  |  |
| AC | Yêu cầu khác | nhập |  |  |
| AD | Ngày đặt hàng NCC | nhập |  |  |
| AE | Số hóa đơn | nhập |  |  |
| AF | Số lần nhận | nhập |  |  |
| AG | Chi tiết tiến độ, ghi chú khác | nhập |  |  |
| AH | Số ngày có hàng theo quy định | nhập |  |  |
| AI | Ngày quy định | nhập |  |  |
| AJ | Đơn giá/ĐVT vận chuyển | nhập |  |  |
| AK | Thành tiền vận chuyển | nhập |  |  |
| AL | Công nợ | nhập |  |  |
| AM | Mã phiếu đề xuất | nhập |  |  |

<a id="f23-s8"></a>

## KHAI BÁO VTBB

- **Quy mô:** 2999 dòng có chữ; dòng tiêu đề cột: không rõ.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): BAO, CAN, HỘP
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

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
| S | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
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
| AL | (không tên) | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| AM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AS | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AT | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AU | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AV | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AW | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AX | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AY | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AZ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| BA | (không tên) | tính | `="COMPUTED_VALUE"` |  |

<a id="f23-s9"></a>

## PYCMUA-KQMUA KD

- **Mục đích (theo hướng dẫn):** Phiếu yêu cầu mua KD và trả KQ mua cho KD (theo Mục lục)
- **Dòng đầu sheet:** *STT · Mã yêu cầu · Ngày yêu cầu · Thương hiệu · Kho nhận · Mã VTBB · Tên VTBB · DVT · Số lượng cần mua · Ngày cần hàng · Tháng sử dụng · Mục đích · Mã HH cần dùng · Yêu cầu khác (ghi rõ NCC và giá nếu có) · NCC VTBB · Số lượng đã gửi mua NC*
- **Quy mô:** 2 dòng có chữ; dòng tiêu đề cột: 1.
- **Liên quan (đoán):**
  - [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB › YC mua VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma hh can dung, ma vtbb, ma yeu cau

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

<a id="f23-s10"></a>

## PYC KHẢO SÁT VTBB

- **Mục đích (theo hướng dẫn):** Phiếu yêu cầu khảo sát KD bao gồm khảo sát giá+khảo sát công nghệ (theo Mục lục)
- **Dòng đầu sheet:** *Nếu chưa có mã thì để trống · Có thể bỏ (hỏi lại QLDL) · Có thể bỏ (hỏi lại QLDL) · Có thể bỏ (hỏi lại QLDL) · Chạy từ sheet trả KQ*
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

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

<a id="f23-s11"></a>

## TRẢ KQ KHẢO SÁT VTBB

- **Mục đích (theo hướng dẫn):** Trả kết quả khảo sát KD (theo Mục lục)
- **Dòng đầu sheet:** *Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > STT | nhập |  |  |
| B | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Mã yêu cầu | nhập |  |  |
| C | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Mã | nhập |  |  |
| D | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Tên | nhập |  |  |
| E | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > SL mua | nhập |  |  |
| F | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Giá | nhập |  |  |
| G | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Ngày công nợ | nhập |  |  |
| H | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Ghi chú | nhập |  |  |
| I | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Tên NCC | nhập |  |  |
| J | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > MOQ | nhập |  |  |
| K | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Thời gian có hàng | nhập |  |  |
| L | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Thời gian giữ giá | nhập |  |  |
| M | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > VAT | nhập |  |  |
| N | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Phí vận chuyển | nhập |  |  |
| O | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > xuất xứ | nhập |  |  |
| P | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > địa điểm giao | nhập |  |  |
| Q | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > kết quả lab | nhập |  |  |
| R | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > thông số | nhập |  |  |
| T | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > ghi chú | nhập |  |  |
| U | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Hình ảnh đính kèm | nhập |  |  |
| V | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Đánh giá | nhập |  |  |
| W | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Nhân sự phụ trách | nhập |  |  |
| X | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Duyệt của BP Yêu cầu | nhập |  |  |
| Y | Sheet Trả kết quả KHẢO SÁT dùng chung VTBB/NL/BTP > Ghi rõ yêu cầu | nhập |  |  |

<a id="f23-s12"></a>

## KHẢO SÁT CÔNG NGHỆ  VTBB

- **Dòng đầu sheet:** *FORM KHẢO SÁT VTBB PHÙ HỢP CÔNG NGHỆ SẢN XUẤT VỚI NCC GIA CÔNG*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › THÔNG TIN](#f23-s15) *(theo chữ chú trong sheet)* — Ngày tiếp nhận thông tin
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › KHẢO SÁT CÔNG NGHỆ  VTBB](02-1-dau-vao-gia-von.md#f02-s25) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ruot san pham btp nl, ma vtbb, ma yeu cau
  - [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB › KHẢO SÁT CÔNG NGHỆ  VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s3) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ruot san pham btp nl, ma vtbb, ma yeu cau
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
| K | Tình trạng sẵn kho,luân chuyển/mua > Hiện trạng VTBB | nhập |  |  |
| L | Nguồn BTP (Điều chuyển/Mua mới/Sẵn kho) kèm thời g > Hiện trạng BTP | nhập |  |  |
| M | Nguồn BTP (Điều chuyển/Mua mới/Sẵn kho) kèm thời g > Ghi chú | nhập |  |  |
| N | NSPT thuộc BPSX | nhập |  |  |
| O | NSPT thuộc NCC GC | nhập |  |  |
| P | Chi tiết > Số mẫu gửi | nhập |  |  |
| Q | Các yêu cầu NCC GC trả kết quả > Yêu cầu | nhập |  |  |
| R | Nhóm zalo/Drive/số điện thoại NCC GC đã trao đổi t > Hình thức liên hệ | nhập |  |  |
| S | Ngày nhận kết quả từ NCC GC (10-14 ngày) > Ngày dự kiến nhận KQ | nhập |  |  |
| T | Tiến độ khảo sát > Tiến độ | nhập |  |  |
| U | Kết quả khảo sát VTBB & ruột với NCC GC > Kết quả khảo sát | nhập |  |  |
| V | Đánh giá NCC GC từ QLSX > QLSX đánh giá | nhập |  |  |
| W | Ngày phản hồi cho KD > Ngày phản hồi KQ KD | nhập |  |  |
| X | Phản hồi qua hình thức Drive/Zalo > Hình thức KD (Drive/Zalo) | nhập |  |  |

<a id="f23-s13"></a>

## CỌC NHÃN VTBB

- **Dòng đầu sheet:** *FORM KIỂM SOÁT CỌC NHÃN – NCC GIA CÔNG*
- **Quy mô:** 10 dòng có chữ; dòng tiêu đề cột: 5.
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): Bang chi tiet dinh muc, DM TÚI/NHÃN, Trang tính6
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Số thứ tự > STT | nhập |  |  |
| B | Tên NCC GC có chính sách cọc nhãn > Tên NCC GC | nhập |  |  |
| C | Mã HH | nhập |  |  |
| D | Mã nhãn > Mã VTBB | tính | `=vlookup(C10,IMPORTRANGE("1C5rH3RMlcVLHu2ieegPvPqn3XSchV4F4UdX07RcaTi8","'Bang chi tiet dinh muc'!b:s"` |  |
| E | Tên nhãn > Tên VTBB | tính | `=VLOOKUP(D6,IMPORTRANGE("1C5rH3RMlcVLHu2ieegPvPqn3XSchV4F4UdX07RcaTi8","'DM TÚI/NHÃN'!D:E"` (+4 mẫu khác) |  |
| F | Tên pháp lý trên nhãn > Tên Pháp Lý | tính | `=vlookup(C10,'Trang tính6'!I:K,3,0)` |  |
| G | Thương hiệu | tính | `=SWITCH(
REGEXEXTRACT(E6,"\b(I\|II\|IV\|V\|VI\|VII\|VIII\|IX)\b"` |  |
| H | Công ty trên HĐ cọc nhãn > Công ty | nhập |  |  |
| I | Đơn vị tính > ĐVT | nhập |  |  |
| J | Số lượng dự kiến > Số lượng | nhập |  |  |
| K | Số tiền cọc NCC GC > Số tiền cọc (đồng) | nhập |  |  |
| L | Số tiền cọc NCC GC > NSPT | nhập |  |  |
| M | số hiệu văn bản Hợp đồng/phụ lục > Số văn bản | nhập |  |  |
| N | Hợp đồng/ phụ lục > Loại văn bản | nhập |  |  |
| O | Ngày có hiệu lực văn bản khi ký > Ngày hiệu lực | nhập |  |  |
| P | Ngày kết thúc hợp đồng > Ngày hết hạn HĐ | nhập |  |  |
| Q | Ngày chuyển cọc > Ngày cọc | nhập |  |  |
| R | Điều kiện hoàn cọc theo hợp đồng/phụ lục > Điều kiện hoàn cọc | nhập |  |  |
| S | Điều kiện hoàn cọc theo hợp đồng/phụ lục > Xác nhận của VTBB về việc theo dõi | nhập |  |  |
| T | Điều kiện hoàn cọc theo hợp đồng/phụ lục > Hiện trạng tồn kho | nhập |  |  |
| U | Điều kiện hoàn cọc theo hợp đồng/phụ lục > Nguyên nhân kết thúc | nhập |  |  |
| V | QLDL thực hiện hoàn cọc > Số tiền hoàn cọc | tính | `=3000000-1053600` (+1 mẫu khác) | 1053600, 1380000, 3000000 |
| W | QLDL thực hiện hoàn cọc > Hình thức hoàn cọ | nhập |  |  |
| X | QLDL thực hiện hoàn cọc > Tên văn bản thanh lý | nhập |  |  |
| Y | QLDL thực hiện hoàn cọc > Số văn bản thanh lý | nhập |  |  |
| Z | QLDL thực hiện hoàn cọc > Ngày xử lí | nhập |  |  |
| AA | QLDL thực hiện hoàn cọc > Hình ảnh UNC | nhập |  |  |

<a id="f23-s14"></a>

## MẪU CHO TẶNG VTBB

- **Dòng đầu sheet:** *FORM QUẢN LÝ MẪU ĐƯỢC CHO / TẶNG – VTBB*
- **Quy mô:** 8 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › THÔNG TIN](#f23-s15) *(theo chữ chú trong sheet)* — Ngày tiếp nhận thông tin
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): Danh mục
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Số thứ tự | nhập |  |  |
| B | THÔNG TIN TIẾP NHẬN > Ngày tiếp nhận thông tin | nhập |  |  |
| C | THÔNG TIN TIẾP NHẬN > Bộ phận thông báo/ bộ phân yêu cầu/Trường hợp không có bỏ trống | nhập |  |  |
| D | THÔNG TIN TIẾP NHẬN > Mục đích của việc cho tặng mẫu | nhập |  |  |
| E | ĐƠN VỊ CHO TẶNG > Tên đơn vị cho tặng ( có thể đơn vị mới | nhập |  |  |
| F | ĐƠN VỊ CHO TẶNG > Mã số thuế | tính | `=if(E7="","", _xlfn.XLOOKUP(E7,'Danh mục'!AG:AG,'Danh mục'!AH:AH))` |  |
| G | ĐƠN VỊ CHO TẶNG > Họ và tên bên đối tác cho tặng | nhập |  |  |
| H | ĐƠN VỊ CHO TẶNG > Số điện thoại | nhập |  |  |
| I | THÔNG SỐ KỸ THUẬT & VTBB > Mã vật tư | nhập |  |  |
| J | THÔNG SỐ KỸ THUẬT & VTBB > Tên vật tư | nhập |  |  |
| K | THÔNG SỐ KỸ THUẬT & VTBB > Chất liệu vật tư | nhập |  |  |
| L | THÔNG SỐ KỸ THUẬT & VTBB > Hình dạng vật tư | nhập |  |  |
| M | THÔNG SỐ KỸ THUẬT & VTBB > Thể tích chứa, trọng lượng, kích thước ,...của vật tư | nhập |  |  |
| N | THÔNG SỐ KỸ THUẬT & VTBB > Màu sắc vật tư | nhập |  |  |
| O | THÔNG SỐ KỸ THUẬT & VTBB > Đơn vị tính của mẫu | nhập |  |  |
| P | THÔNG SỐ KỸ THUẬT & VTBB > Số lượng mẫu cho tặng | nhập |  |  |
| Q | THÔNG SỐ KỸ THUẬT & VTBB > Các thông tin của NCC cần lưu ý khi công ty nhận mẫu | nhập |  |  |
| R | NHẬN MẪU > Thời gian nhận mẫu | nhập |  |  |
| S | NHẬN MẪU > Cách nhận mẫu | nhập |  |  |
| T | NHẬN MẪU > Người thực hiện như ĐP VTBB hoặc CTV của ĐP VTBB | nhập |  |  |
| U | KẾT QUẢ VÀ THEO DÕI > Nhận yêu cầu từ QLSX | nhập |  |  |
| V | KẾT QUẢ VÀ THEO DÕI > Yêu cầu khi lấy mẫu về phải test | nhập |  |  |
| W | KẾT QUẢ VÀ THEO DÕI > Yêu cầu khi lấy mẫu về phải chụp | nhập |  |  |
| X | KẾT QUẢ VÀ THEO DÕI > Yêu cầu khi lấy mẫu về phải lưu | nhập |  |  |
| Y | KẾT QUẢ VÀ THEO DÕI > Yêu cầu khi lấy mẫu về phải gửi | nhập |  |  |
| Z | KẾT QUẢ VÀ THEO DÕI > Tiến độ công việc cần thực hiện của mẫu | nhập |  |  |
| AA | KẾT QUẢ VÀ THEO DÕI > Kết quả liên quan đến mẫu sẽ gửi cho bộ phận được yêu cầu | nhập |  |  |
| AB | KẾT QUẢ VÀ THEO DÕI > Trạng thái công việc | nhập |  |  |
| AC | KẾT QUẢ VÀ THEO DÕI > Ghi chú, đánh giá lợi ích của mẫu, ví dụ: vật tư có thể thay thế mã THC1234 | nhập |  |  |
| AD | KẾT QUẢ VÀ THEO DÕI > Link hình ảnh, thông số kỹ thuật, kết quả lab test,... của vật tư đó | nhập |  |  |

<a id="f23-s15"></a>

## THÔNG TIN

- **Mục đích (theo hướng dẫn):** Lấy từ DATA ĐẦU VÀO SX Thông tin MOQ đặt hàng thu mua, tỷ lệ hao hụt NCC gia công-> hỗ trợ cho đối chiếu và cảnh báo tồn kho, đặt hàng thu mua Định mức tồn kho NCC GC Bổ sung công cụ khi có Định mức tồn kho của KD xác nhận thì để tự động cộng định mức tất cả thương hiệu tồn kho cuối (theo Mục lục)
- **Dòng đầu sheet:** *🧮 KHỐI 1 — MỨC TỒN KHO AN TOÀN (MIN) & SỐ LƯỢNG ĐẶT TỐI THIỂU (MOQ) THEO TỪNG MÃ + KHO · 📉 KHỐI 2 — % HAO HỤT CHO PHÉP THEO CHÍNH SÁCH TỪNG NCC GIA CÔNG*
- **Quy mô:** 314 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › DATA 1](#f23-s2) *(theo chữ chú trong sheet)* — Mục lục: Danh mục, thông tin cố định phục vụ cho các sheet khác của link lấy từ DATA ĐẦU VÀO SX
  - [4. XUẤT NHẬP TỒN - VTBB › DATA THU MUA TRẢ KQ](#f23-s7) *(theo chữ chú trong sheet)* — Mục lục: Data lấy từ dữ liệu thu mua trả kết qua mua hàng để lấy thông tin cho nhận hàng Tự trích vế app, yc IT làm form báo cáo này trên ap
  - [4. XUẤT NHẬP TỒN - VTBB › KHẢO SÁT CÔNG NGHỆ  VTBB](#f23-s12) *(theo chữ chú trong sheet)* — Ngày tiếp nhận thông tin
  - [4. XUẤT NHẬP TỒN - VTBB › MẪU CHO TẶNG VTBB](#f23-s14) *(theo chữ chú trong sheet)* — Ngày tiếp nhận thông tin
  - [4. XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB](#f23-s17) *(theo chữ chú trong sheet)* — Công thức chỉ đang kéo từ dòng 6 đến dòng 12, nếu muốn giữ lại thông tin cũ thì copy dán công thức, kéo hàng loạt sẽ làm mất dữ liệu cũ
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Mã VTBB (*) (cột D trong TỒN KHO) | nhập |  |  |
| B | Tên VTBB (tự hiện — không cần nhập) | nhập |  |  |
| C | Kho (*) (cột B trong TỒN KHO) | nhập |  |  |
| D | Min — Tồn an toàn (*) (VD: 500) | nhập |  |  |
| E | MOQ — SL đặt tối thiểu (*) của NCC có MOQ nhỏ nhất (VD: 1000) | nhập |  |  |
| F | NCC phụ trách | nhập |  |  |
| G | Ghi chú (hợp đồng, chu kỳ đặt...) | nhập |  |  |
| H | Tên Thương Hiệu | nhập |  |  |
| I | Tên NCC (*) (phải khớp cột F bên trái) | nhập |  |  |
| J | % hao hụt cho phép (*) (VD: nhập 1 = 1%) | nhập |  |  |
| K | Ghi chú chính sách (điều khoản hợp đồng, biên bản...) | nhập |  |  |
| L | Nhóm VTBB | nhập |  |  |

<a id="f23-s16"></a>

## BDM VTBB

- **Mục đích (theo hướng dẫn):** Bảng định mức vật tư bao bì (theo Mục lục)
- **Dòng đầu sheet:** *Dữ liệu mô phỏng · Xem lại · SL chai, gói/hộp · Số lượng thành phẩm ( chai, gói) trên thùng · Các thương hiệu/công ty mang VTBB qua NCC GC · NCC GC tự chuẩn bị VTBB · Nhập ghi chú · Nhóm vật tư bao bi · Thu mua · Thu mua*
- **Quy mô:** 953 dòng có chữ; dòng tiêu đề cột: 2.
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › XUẤT KHO VTBB SX](#f23-s18) *(chắc chắn)* — công thức trỏ sang sheet này
  - [4. XUẤT NHẬP TỒN - VTBB › 1. Phiếu đề nghị mua hàng hoá d](#f23-s29) *(chắc chắn)* — công thức trỏ sang sheet này
  - [4. XUẤT NHẬP TỒN - VTBB › 9.Phiếu BDM VTBB TP](#f23-s36) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DATA TP HOÀN THÀNH
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Nhập | nhập |  |  |
| B | Dữ liệu mô phỏng > Nhập | nhập |  |  |
| C | Dữ liệu mô phỏng > Nhập Quy tắc: VT_Mã HH_Số thứ tự (2 số) | tính | `="VT_"&D6&"_01"` (+1 mẫu khác) |  |
| D | Dữ liệu mô phỏng > Công thức | nhập |  |  |
| E | Dữ liệu mô phỏng > Công thức | nhập |  |  |
| F | Dữ liệu mô phỏng > Công thức | nhập |  |  |
| G | Dữ liệu mô phỏng > Công thức | tính | `=IFERROR( _xlfn.XLOOKUP(D11,'DATA TP HOÀN THÀNH'!G:G,'DATA TP HOÀN THÀNH'!M:M),"")` |  |
| H | Xem lại > Nhập | nhập |  |  |
| I | SL chai, gói/hộp > Nhập | nhập |  |  |
| J | Số lượng thành phẩm ( chai, gói) trên thùng > Nhập | nhập |  |  |
| K | Các thương hiệu/công ty mang VTBB qua NCC GC > Nhập | nhập |  |  |
| L | NCC GC tự chuẩn bị VTBB > Nhập | nhập |  |  |
| M | Nhập ghi chú > Nhập | nhập |  |  |
| N | Nhóm vật tư bao bi > Click | nhập |  |  |
| O | Thu mua > Công thức | nhập |  |  |
| P | Thu mua > Nhập | nhập |  |  |
| Q | Thu mua > Công thức | nhập |  |  |
| R | Thu mua > Nhập | tính | `=1/40` | 40 |
| S | Thu mua > Nhập | nhập |  |  |
| T | Thu mua > Nhập | nhập |  |  |
| U | Thu mua > Công thức | tính | `=COUNTIF($C$6:$C6,$C6)` |  |

<a id="f23-s17"></a>

## NHẬP KHO VTBB

- **Mục đích (theo hướng dẫn):** Nhập kho vật tư bao bì (theo Mục lục)
- **Dòng đầu sheet:** *Công thức chỉ đang kéo từ dòng 6 đến dòng 12, nếu muốn giữ lại thông tin cũ thì copy dán công thức, kéo hàng loạt sẽ làm mất dữ liệu cũ · Phải có mã đơn Misa phải trích dữ liệu được, Nhập khi mua · Nhập khi chuyển kho*
- **Quy mô:** 2914 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › DATA THU MUA TRẢ KQ](#f23-s7) *(chắc chắn)* — công thức trỏ sang sheet này
  - [4. XUẤT NHẬP TỒN - VTBB › THÔNG TIN](#f23-s15) *(theo chữ chú trong sheet)* — Công thức chỉ đang kéo từ dòng 6 đến dòng 12, nếu muốn giữ lại thông tin cũ thì copy dán công thức, kéo hàng loạt sẽ làm mất dữ liệu cũ
- **Cấp dữ liệu cho:**
  - [4. XUẤT NHẬP TỒN - VTBB › TỒN KHO](#f23-s21) *(chắc chắn)* — công thức trỏ sang sheet này
  - [4. XUẤT NHẬP TỒN - VTBB › 1. Phiếu đề nghị mua hàng hoá d](#f23-s29) *(chắc chắn)* — công thức trỏ sang sheet này
- **Liên quan (đoán):**
  - [1. ĐẦU VÀO GIÁ VỐN › Giá Nhập kho VTBB](02-1-dau-vao-gia-von.md#f02-s26) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
  - [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) › Giá Nhập kho VTBB](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
  - [2. Đầu vào nội bộ QLDL › NHẬP KHO VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s7) *(đoán theo cột khóa chung)* — cùng cột khóa: ma dmh misa, ma don dat hang kd neu co, ma noi lam phieu mua hhdv, ma vtbb noi bo, so hoa don
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > STT | nhập |  |  |
| B | Nhập > Ngày Nhập | nhập |  |  |
| C | Chọn > Phân loại | nhập |  |  |
| D | Chọn > Tên kho - Viết tắt | nhập |  |  |
| E | Chọn > Tên thương hiệu | nhập |  |  |
| F | Nhập > Mã VTBB Nội Bộ | nhập |  |  |
| G | Công thức > Tên VTBB | nhập |  |  |
| H | Công thức > ĐVT | nhập |  |  |
| I | Nhập > Lượng nhập | tính | `=IFERROR(INDEX(FILTER('DATA THU MUA TRẢ KQ'!Y:Y,'DATA THU MUA TRẢ KQ'!E:E=B2227,'DATA THU MUA TRẢ KQ'!L:L=F2227,'DATA THU MUA TRẢ KQ'!J:J=J2227)))` |  |
| J | Nhập > Mã ĐMH misa | tính | `=FILTER('DATA THU MUA TRẢ KQ'!J:J, 'DATA THU MUA TRẢ KQ'!E:E=B2227,'DATA THU MUA TRẢ KQ'!L:L=F2227)` (+1 mẫu khác) |  |
| K | Công thức > Đơn vị nhận HĐ | nhập |  |  |
| L | Công thức > Số Hoá đơn | nhập |  |  |
| M | Công thức > Tên Hoá đơn | nhập |  |  |
| N | Nhập > Ghi chú | nhập |  |  |
| O | Link > HÌNH ẢNH PHIẾU NHẬP KHO của NCC GC | nhập |  |  |
| P | Nhập/Công thức > Mã đơn đặt hàng KD (nếu có) | nhập |  |  |
| Q | Nhập tay > Giá đã gồm VAT và vận chuyển | nhập |  |  |
| R | Nhập tay > Tên NCC | nhập |  |  |
| S | Nhập tay > Ngày thu mua | nhập |  |  |
| T | Nhập tay > Nhân sự VTBB yêu cầu mua | nhập |  |  |
| U | Nhập tay > Mã nối làm phiếu mua HHDV | nhập |  |  |
| V | Nhập tay > Tài xế | nhập |  |  |
| W | Nhập tay > Số xe | nhập |  |  |
| X | Nhập tay > Đơn vị làm việc với NCC | nhập |  |  |
| Y | Nhập tay > Ghi chú trên phiếu gửi NCC | nhập |  |  |
| Z | Nhập tay > Ghi chú khác | nhập |  |  |

<a id="f23-s18"></a>

## XUẤT KHO VTBB SX

- **Mục đích (theo hướng dẫn):** Xuất kho vật tư bao bì theo đơn hàng sản xuất - Nhập Mã đơn thì thông tin đơn hàng từ Điều phối sẽ chạy thông tin tự động qua - Nhập Mã BDM thì trích các VTBB theo tên BDM (theo Mục lục)
- **Dòng đầu sheet:** *Thời điểm xuất nội bộ là khi NCC GC có hàng thành phẩm · Cảnh báo xuất âm kho · THÔNG TIN SẢN XUẤT THÀNH PHẨM*
- **Quy mô:** 1013 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › BDM VTBB](#f23-s16) *(chắc chắn)* — công thức trỏ sang sheet này
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): DATA TP HOÀN THÀNH
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức | nhập |  |  |
| B | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Chọn | nhập |  |  |
| C | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Chọn | nhập |  |  |
| D | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Nhập | nhập |  |  |
| E | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!Y:Y))` |  |
| F | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!D:D))` |  |
| G | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!F:F))` |  |
| H | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!G:H))` |  |
| I | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| J | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!J:J))` |  |
| K | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!M:M))` |  |
| L | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D12="","", _xlfn.XLOOKUP(D12,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!P:P))` |  |
| M | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | tính | `=IF(D11="","", _xlfn.XLOOKUP(D11,'DATA TP HOÀN THÀNH'!C:C,'DATA TP HOÀN THÀNH'!AD:AD))` |  |
| O | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Nhập | nhập |  |  |
| P | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| Q | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| R | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| S | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| T | Thời điểm xuất nội bộ là khi NCC GC có hàng thành  > Công thức | nhập |  |  |
| U | Cảnh báo xuất âm kho > Công thức | tính | `=T6*M6` |  |
| V | Cảnh báo xuất âm kho > Nhập tay | nhập |  |  |
| X | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Công thức từ ĐP TP | tính | `=M11-Y11` |  |
| Y | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Công thức từ ĐP TP | tính | `=AA11+AC11+AE11` |  |
| Z | THÔNG TIN SẢN XUẤT THÀNH PHẨM > Nhập thì chính xác nhất | nhập |  |  |
| AG | xuất tt > Công thức | tính | `=T11*AA11` (+1 mẫu khác) |  |
| AH | xuất tt > Công thức | tính | `=T11*AC11` |  |
| AI | xuất tt > Công thức | tính | `=AE11*T11` |  |
| AJ | Xuất chưa có hao hụt > Công thức | tính | `=X11*T11` |  |
| AL | Xuất chưa có hao hụt > Kiểm tra công thức (đối chiếu lại bản BĐM thiếu hoặc dư) | nhập |  |  |
| AM | (không tên) | tính | `=D11&F11&O11` |  |
| AN | (không tên) | tính | `=COUNTIF($AM$6:$AM6,$AM6)` |  |
| AO | (không tên) | tính | `=IF(ISNA(MATCH(AN6,'BDM VTBB'!U7:U1013, 0)), "Không tồn tại", "Đã khớp")` (+1007 mẫu khác) |  |

<a id="f23-s19"></a>

## DATA MỚI

- **Dòng đầu sheet:** *Chưa xác định · Nhập tay · Lấy từ Misa · Lấy từ Misa · Lấy từ Misa · Nhập tay · Nhập tay · Lấy từ Misa · Lấy từ Misa · Lấy từ Misa · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Lấy từ M*
- **Quy mô:** 37 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Tên P/BP/TH viết tắt | nhập |  |  |
| C | Công ty viết tắt | nhập |  |  |
| D | Tên công ty | nhập |  |  |
| E | Mã số Thuế | nhập |  |  |
| F | Địa chỉ | nhập |  |  |
| G | Giám đốc/chủ cơ sở | nhập |  |  |
| I | Tên kho - Viết tắt | nhập |  |  |
| J | Mã Kho | nhập |  |  |
| K | Thông tin nhận (Tên & SDT) | nhập |  |  |
| L | Địa chỉ kho | nhập |  |  |
| M | Định nghĩa | nhập |  |  |
| O | Nhập | nhập |  |  |
| P | Diễn giải | nhập |  |  |
| Q | Xuất ngoài | nhập |  |  |
| R | Diễn giải | nhập |  |  |
| S | Xuất kho Theo đơn hàng | nhập |  |  |
| T | Diễn giải | nhập |  |  |
| U | Tồn | nhập |  |  |
| V | Diễn giải | nhập |  |  |
| X | Khoản mục chi phí | nhập |  |  |
| Z | ĐVT | nhập |  |  |
| AB | Hình dạng VTBB | nhập |  |  |
| AD | Hình dạng NL/ BTP | nhập |  |  |
| AF | Màu sắc | nhập |  |  |
| AH | Độ trong suốt | nhập |  |  |
| AJ | Phân loại | nhập |  |  |
| AL | Dòng V (Đối với Thuốc) | nhập |  |  |

<a id="f23-s20"></a>

## XUẤT KHO VTBB NGOÀI SX

- **Mục đích (theo hướng dẫn):** Xuất kho VTBB ngoài sản xuất , bao gồm cả phát sinh phát sinh hao hụt (theo Mục lục)
- **Dòng đầu sheet:** *Công thức · Chọn · Chọn · Chọn · Chọn · Nhập · Công thức · Công thức · Nhập · Nhập · Nhập · Link*
- **Quy mô:** 909 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Công thức > STT | nhập |  |  |
| B | Chọn > Ngày xuất | nhập |  |  |
| C | Chọn > Phân loại | nhập |  |  |
| D | Chọn > Tên kho - Viết tắt | nhập |  |  |
| E | Chọn > Tên thương hiệu | nhập |  |  |
| F | Nhập > Mã VTBB Nội Bộ | nhập |  |  |
| G | Công thức > Tên VTBB | nhập |  |  |
| H | Công thức > ĐVT | nhập |  |  |
| I | Nhập > Lượng xuất | nhập |  |  |
| J | Nhập > Số Hoá đơn | nhập |  |  |
| K | Nhập > Ghi chú | nhập |  |  |
| L | Link > Hình ảnh phiếu xuất kho | nhập |  |  |
| M | Link > Mã số phiếu | nhập |  |  |

<a id="f23-s21"></a>

## TỒN KHO

- **Mục đích (theo hướng dẫn):** Tồn kho tổng của các thương hiệu, kho, vật tư bao bì luôn chạy mới nhất Tính tự động giá trị VTBB theo tồn kho ( mã -kho -TH) - Trung bình cộng của giá các lần nhập hàng (theo Mục lục)
- **Dòng đầu sheet:** *Dữ liệu tồn kho chưa bao gồm dữ liệu thuế và được set tự động thông qua nhập liệu của 3 sheet: Nhập Kho VTBB Xuất Kho VTBB SX Xuất Kho VTBB ngoài SX Vào ngày cu · Tồn thực tế: được sử dụng và chưa được sử dụng Tồn trừ các đơn chưa sản xuất:*
- **Quy mô:** 2999 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB](#f23-s17) *(chắc chắn)* — công thức trỏ sang sheet này
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Xuất nhập tồn VTBB tại NCC GC - Tổng hợp Xuất nhập tồn tại NCC GC kèm giá trị trong đó phân loại cái nào NCC chuẩn bị theo yc của mình, cái 
- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): 1. BC TỒN KHO
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG > STT | nhập |  |  |
| B | THÔNG TIN CHUNG > Tên kho - Viết tắt | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| C | THÔNG TIN CHUNG > Thương hiệu | tính | `="COMPUTED_VALUE"` |  |
| D | THÔNG TIN CHUNG > Mã VTBB Nội Bộ | tính | `="COMPUTED_VALUE"` |  |
| E | THÔNG TIN CHUNG > Tên VTBB | tính | `="COMPUTED_VALUE"` |  |
| F | THÔNG TIN CHUNG > ĐVT | tính | `="COMPUTED_VALUE"` |  |
| G | THÔNG TIN CHUNG > ĐẦU KÌ / Sử dụng được | nhập |  |  |
| H | THÔNG TIN CHUNG > Đầu kì (Lỗi) | nhập |  |  |
| I | THÔNG TIN CHUNG > Nhập kho / Tổng nhập | nhập |  |  |
| J | THÔNG TIN CHUNG > Nhập (Thực tế) | nhập |  |  |
| K | THÔNG TIN CHUNG > Nhập (Tạm) | nhập |  |  |
| L | THÔNG TIN CHUNG > Nhập (Lỗi) | nhập |  |  |
| M | THÔNG TIN CHUNG > Xuất kho / Tổng Xuất | nhập |  |  |
| N | THÔNG TIN CHUNG > Xuất (Thực tế) | nhập |  |  |
| O | THÔNG TIN CHUNG > Xuất (Tạm + chưa xuất) | nhập |  |  |
| P | THÔNG TIN CHUNG > Xuất (Lỗi) | nhập |  |  |
| Q | THÔNG TIN CHUNG > Tồn kho (Đầu kì + Tổng nhập-Tổng xuất) / Tồn (Tạm + chưa xuất) | nhập |  |  |
| R | THÔNG TIN CHUNG > Tồn (có thể SX) | nhập |  |  |
| S | THÔNG TIN CHUNG > Tồn (Lỗi) | nhập |  |  |
| T | KIỂM SOÁT VTBB > Ngày nhập cuối | nhập |  |  |
| U | KIỂM SOÁT VTBB > Ngày xuất cuối | nhập |  |  |
| V | KIỂM SOÁT VTBB > Ngày GD cuối | nhập |  |  |
| W | KIỂM SOÁT VTBB > Sheet GD cuối | nhập |  |  |
| X | KIỂM SOÁT VTBB > Cảnh báo | nhập |  |  |
| Y | KIỂM SOÁT VTBB > Min (tồn an toàn) | nhập |  |  |
| Z | KIỂM SOÁT VTBB > MOQ (thu mua) | nhập |  |  |
| AA | KIỂM SOÁT VTBB > Trạng thái Min/MOQ | nhập |  |  |
| AB | KIỂM SOÁT VTBB > Số ngày tồn (từ nhập cuối) | nhập |  |  |
| AC | KIỂM SOÁT VTBB > Giá trị tồn | nhập |  |  |
| AE | (không tên) | tính | `=IF($B7="","",IFERROR(VLOOKUP($B7,'1. BC TỒN KHO'!$J$1:$K$18,2,0),$B7))` |  |

Ô tính phía trên bảng (tổng, tham số):

- `G3`: `=SUBTOTAL(9, G7:G2999)`
- `H3`: `=SUBTOTAL(9, H7:H2999)`
- `I3`: `=SUBTOTAL(9, I7:I2999)`
- `J3`: `=SUBTOTAL(9, J7:J2999)`
- `K3`: `=SUBTOTAL(9, K7:K2999)`
- `L3`: `=SUBTOTAL(9, L7:L2999)`
- `M3`: `=SUBTOTAL(9, M7:M2999)`
- `N3`: `=SUBTOTAL(9, N7:N2999)`
- `O3`: `=SUBTOTAL(9, O7:O2999)`
- `P3`: `=SUBTOTAL(9, P7:P2999)`
- `Q3`: `=SUBTOTAL(9, Q7:Q2999)`
- `R3`: `=SUBTOTAL(9, R7:R2999)`
- `S3`: `=SUBTOTAL(9, S7:S2999)`

<a id="f23-s22"></a>

## TỒN KHO THEO KỲ

- **Dòng đầu sheet:** *Ngày GD · Sheet nguồn · Loại GD · Phân loại chi tiết · Nhóm · Kho · Thương hiệu · Mã VTBB · Tên VTBB · ĐVT · Số lượng · Dấu (+/-) · Tồn Thực tế (sau GD) · Tồn Tạm (sau GD) · Tồn Lỗi (sau GD) · Cảnh báo · Kỳ: 01/06/2026 → 01/07/2026 \| 294 GD*
- **Quy mô:** 295 dòng có chữ; dòng tiêu đề cột: 1.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày GD | nhập |  |  |
| B | Sheet nguồn | nhập |  |  |
| C | Loại GD | nhập |  |  |
| D | Phân loại chi tiết | nhập |  |  |
| E | Nhóm | nhập |  |  |
| F | Kho | nhập |  |  |
| G | Thương hiệu | nhập |  |  |
| H | Mã VTBB | nhập |  |  |
| I | Tên VTBB | nhập |  |  |
| J | ĐVT | nhập |  |  |
| K | Số lượng | nhập |  |  |
| L | Dấu (+/-) | nhập |  |  |
| M | Tồn Thực tế (sau GD) | nhập |  |  |
| N | Tồn Tạm (sau GD) | nhập |  |  |
| O | Tồn Lỗi (sau GD) | nhập |  |  |
| P | Cảnh báo | nhập |  |  |
| Q | Kỳ: 01/06/2026 → 01/07/2026 \| 294 GD \| 13/08/2026 15:17 | nhập |  |  |

<a id="f23-s23"></a>

## TỒN KHO MẪU 9.10

- **Dòng đầu sheet:** *Khi VTBB đủ cho đơn hàng · Khi VTBB chưa đủ đáp ứng cho đơn hàng*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Khi phát sinh lỗi > Mã | nhập |  |  |
| C | đối chiếu NCC > Nhập | nhập |  |  |
| D | đối chiếu NCC > Xuất thực tế | nhập |  |  |
| E | đối chiếu NCC > Xuất | nhập |  |  |
| F | đối chiếu NCC > Tồn | tính | `=C5-E5` |  |
| G | Cân đối hàng > Xuất tạm | nhập |  |  |
| H | Cân đối hàng > Đơn chờ xuất | nhập |  |  |
| I | Cân đối hàng > Còn thiếu | tính | `=F5-G5-H5` |  |

<a id="f23-s24"></a>

## LỊCH SỬ (BỎ)

- **Dòng đầu sheet:** *Ngày GD · Sheet nguồn · Loại GD · Phân loại · Tên kho - Viết tắt · Tên thương hiệu · Mã VTBB · Tên VTBB · ĐVT · Số lượng · Cập nhật: 09/10/2026 10:12*
- **Quy mô:** 83 dòng có chữ; dòng tiêu đề cột: 1.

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
| K | Cập nhật: 09/10/2026 10:12 | nhập |  |  |

<a id="f23-s25"></a>

## DỮ LIỆU NCC

- **Mục đích (theo hướng dẫn):** Dữ liệu NCC gia công gửi đối chiếu tồn kho và số lượng, copy dán đủ trường thông tin - đồng bộ mã của NCC GC và công ty Không lưu trữ (theo Mục lục)
- **Dòng đầu sheet:** *🤝 DỮ LIỆU NCC GIA CÔNG GỬI VỀ — Dán số liệu từ email / excel / biên bản của NCC vào đây*
- **Quy mô:** 1000 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › 📖 HƯỚNG DẪN](#f23-s0) *(theo chữ chú trong sheet)* — THÔNG TIN → khai báo mức tồn an toàn (Min), MOQ theo từng Mã + Kho DỮ LIỆU NCC → dán số liệu NCC gửi về để đối chiếu (PHẢI chọn đúng Kho ở c
  - [7. Đối chiếu tồn kho](14-7-doi-chieu-ton-kho.md) *(theo chữ chú trong sheet)* — Mục lục: Dữ liệu NCC gia công gửi đối chiếu tồn kho và số lượng, copy dán đủ trường thông tin - đồng bộ mã của NCC GC và công ty Không lưu t
- **Liên quan (đoán):**
  - [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP › 10. DỮ LIỆU NCC](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s28) *(đoán theo cột khóa chung)* — cùng cột khóa: ma ncc gc, ma vtbb ma theo he thong
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày báo cáo (*) (ngày NCC gửi) | nhập |  |  |
| B | Tên NCC (*) (công ty gia công) | nhập |  |  |
| C | Kho (*) (kho của NCC này trong TỒN KHO) | nhập |  |  |
| D | Mã VTBB (*) (mã theo hệ thống) | nhập |  |  |
| E | Tên VTBB (ghi cho dễ đối chiếu) | nhập |  |  |
| F | ĐVT (Cái/Thùng...) | nhập |  |  |
| G | SL giao/nhận theo NCC báo (*) (số NCC nói đã nhận) Không bắt buộc | nhập |  |  |
| H | Tồn cuối kỳ theo NCC báo (*) (số NCC nói còn lại) | nhập |  |  |
| I | Ghi chú (số đơn hàng, biên bản, email...) | nhập |  |  |
| J | MÃ NCC GC | nhập |  |  |
| K | Tên NCC GC | nhập |  |  |

<a id="f23-s26"></a>

## ĐỐI CHIẾU NCC

- **Mục đích (theo hướng dẫn):** Tự động đối chiếu khi đủ dữ liệu của NCC gia công ở sheet" DỮ LIỆU NCC " đối chiếu số lượng tại NCC GC so với công ty Không lưu trữ (theo Mục lục)
- **Dòng đầu sheet:** *📊 KẾT QUẢ ĐỐI CHIẾU HỆ THỐNG ↔ NCC GIA CÔNG — Hệ thống tự điền, KHÔNG nhập tay vào đây · Cập nhật: 06/08/2026 09:46*
- **Quy mô:** 7 dòng có chữ; dòng tiêu đề cột: 3.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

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

<a id="f23-s27"></a>

## ĐỐI CHIẾU CÁC LẦN 

- **Mục đích (theo hướng dẫn):** Để đối chiếu chênh lệch giữa các lần NCC GC gửi Có lưu lịch sử NCC GC gửi (theo Mục lục)
- **Dòng đầu sheet:** *LẦN GẦN NHẤT · LẦN TRƯỚC ĐÓ · Chênh lệch*
- **Quy mô:** 44 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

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

<a id="f23-s28"></a>

## LỊCH SỬ ĐỐI CHIẾU

- **Mục đích (theo hướng dẫn):** Lưu trữ lại kết quả đối chiếu chênh lệch Chưa theo dõi xử lý sau đối chiếu Chưa xác định Phiếu in (theo Mục lục)
- **Dòng đầu sheet:** *Kết quả sau đối chiếu cần theo dõi*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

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

<a id="f23-s29"></a>

## 1. Phiếu đề nghị mua hàng hoá d

- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING · Mẫu 003/BM/PKT*
- **Quy mô:** 77 dòng có chữ; dòng tiêu đề cột: 19.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › BDM VTBB](#f23-s16) *(chắc chắn)* — công thức trỏ sang sheet này
  - [4. XUẤT NHẬP TỒN - VTBB › NHẬP KHO VTBB](#f23-s17) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF(B21="","",ROW()-20)` | 20 |
| B | Tên hàng hoá/dịch vụ | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| H | Mã Hàng | tính | `="COMPUTED_VALUE"` (+3 mẫu khác) |  |
| I | ĐVT | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| J | Số lượng yêu cầu | tính | `="COMPUTED_VALUE"` (+1 mẫu khác) |  |
| K | Đơn giá | nhập |  |  |
| L | Thành tiền | tính | `=SUM(L21:L66)` (+2 mẫu khác) |  |
| M | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A7`: `=today()`

<a id="f23-s30"></a>

## 3.Phiếu yêu cầu xuất hoá đơn

- **Mục đích (theo hướng dẫn):** Sử dụng khi xuất hóa đơn theo yêu cầu (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 4 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > STT | nhập |  |  |
| B | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Ngày xuất hóa đơn | nhập |  |  |
| C | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Tên khách hàng | nhập |  |  |
| D | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Tên pháp lý sản phẩm | nhập |  |  |
| E | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Đơn vị tính | nhập |  |  |
| F | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Thuế suất | nhập |  |  |
| G | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Số lượng | nhập |  |  |
| H | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Đơn giá chưa VAT | nhập |  |  |
| I | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Thành tiền sau VAT (theo hóa đơn) | nhập |  |  |
| J | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Hình thức thanh toán | nhập |  |  |
| K | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Email nhận HĐ | nhập |  |  |
| L | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > CTY XUẤT HĐ | nhập |  |  |
| M | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Lý do xuất hóa đơn | nhập |  |  |
| N | PHIẾU YÊU CẦU XUẤT HÓA ĐƠN > Mã nội bộ | nhập |  |  |

<a id="f23-s31"></a>

## 2.Phiếu đề nghị xuất bán nội bộ

- **Mục đích (theo hướng dẫn):** Sử dụng khi xuất bán giữ các Thương hiệu (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 8.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Kho nhận: > STT | nhập |  |  |
| B | Kho nhận: > Ngày yêu cầu | nhập |  |  |
| C | KHO NCCXL_ADU VIỆT NAM > Mã | nhập |  |  |
| D | KHO NCCXL_ADU VIỆT NAM > Tên | nhập |  |  |
| E | KHO NCCXL_ADU VIỆT NAM > Đơn vị tính | nhập |  |  |
| F | KHO NCCXL_ADU VIỆT NAM > Số lượng | nhập |  |  |
| G | KHO NCCXL_ADU VIỆT NAM > Đơn giá | tính | `=H9/F9` |  |
| H | KHO NCCXL_ADU VIỆT NAM > Thành tiền | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `D4`: `=TODAY()`

<a id="f23-s32"></a>

## 4.Phiếu đề nghị xuất 

- **Mục đích (theo hướng dẫn):** Sử dụng khi nhập xuất vật tư bao bì (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 10.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sản phẩm, hàng hoá | nhập |  |  |
| C | Mã số | tính | `=VND(H14)` |  |
| D | Đơn vị tính | nhập |  |  |
| E | Số lượng | tính | `=E13` |  |
| F | (không tên) | tính | `=TODAY()` |  |
| G | Đơn giá | nhập |  |  |
| H | Thành tiền | tính | `=G13*E13` (+1 mẫu khác) |  |
| I | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A3`: `=TODAY()`

<a id="f23-s33"></a>

## 5. Phiếu đề nghị nhập

- **Mục đích (theo hướng dẫn):** Sử dụng khi nhập nhập vật tư bao bì (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 10.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sản phẩm, hàng hoá | nhập |  |  |
| C | Mã số | tính | `=VND(H14)` |  |
| D | Đơn vị tính | nhập |  |  |
| E | Số lượng | nhập |  |  |
| G | Đơn giá | tính | `=TODAY()` |  |
| H | Thành tiền | tính | `=G13*E13` (+1 mẫu khác) |  |
| I | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A3`: `=TODAY()`

<a id="f23-s34"></a>

## 6. Phiếu đề nghị chuyển

- **Mục đích (theo hướng dẫn):** Sử dụng khi luân chuyển vật tư bao bì (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 14 dòng có chữ; dòng tiêu đề cột: 9.
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên sản phẩm, hàng hoá | nhập |  |  |
| C | Mã số | nhập |  |  |
| D | Đơn vị tính | nhập |  |  |
| E | Số lượng | tính | `=sum(E12:E13)` |  |
| G | Đơn giá | nhập |  |  |
| H | Thành tiền | nhập |  |  |
| I | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A3`: `=TODAY()`

<a id="f23-s35"></a>

## 7.Phiếu đề nghị đưa vào chi phí

- **Mục đích (theo hướng dẫn):** Sử dụng khi VTBB cần lấy về chi phí công ty (theo Mục lục)
- **Dòng đầu sheet:** *CÔNG TY TNHH DEGO HOLDING*
- **Quy mô:** 22 dòng có chữ; dòng tiêu đề cột: 19.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| C | Tên hàng hoá | nhập |  |  |
| G | Mã Hàng | nhập |  |  |
| H | ĐVT | nhập |  |  |
| I | Số lượng | nhập |  |  |
| J | Đơn giá | nhập |  |  |
| K | Thành tiền | tính | `=J21*I21` (+2 mẫu khác) |  |
| L | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `A7`: `=TODAY()`

<a id="f23-s36"></a>

## 9.Phiếu BDM VTBB TP

- **Mục đích (theo hướng dẫn):** Sử dụng khi lập BDM VTBB thành phẩm (theo Mục lục)
- **Dòng đầu sheet:** *FORM KÝ DUYỆT BDM*
- **Quy mô:** 27 dòng có chữ; dòng tiêu đề cột: 15.
- **Nhận dữ liệu từ:**
  - [4. XUẤT NHẬP TỒN - VTBB › BDM VTBB](#f23-s16) *(chắc chắn)* — công thức trỏ sang sheet này

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | tính | `=IF(B16="","",ROW()-15)` | 15 |
| B | Mã vật tư | tính | `=IFERROR(FILTER('BDM VTBB'!$O$6:$O$2033,
 'BDM VTBB'!$C$6:$C$2033=$G$8 ,
 'BDM VTBB'!$O$6:$O$2033<>""` |  |
| C | Tên vật tư | tính | `=IFERROR(FILTER('BDM VTBB'!$P$6:$P$2033,
 'BDM VTBB'!$C$6:$C$2033=$G$8,
 'BDM VTBB'!$O$6:$O$2033<>""` |  |
| E | Đơn vị tính | tính | `=IFERROR(FILTER('BDM VTBB'!$Q$6:$Q$2033,
 'BDM VTBB'!$C$6:$C$2033=$G$8,
 'BDM VTBB'!$O$6:$O$2033<>""` |  |
| F | Số lượng/ 1 thành phẩm | tính | `=IFERROR(FILTER('BDM VTBB'!$R$6:$R$2033,
 'BDM VTBB'!$C$6:$C$2033=$G$9,
 'BDM VTBB'!$O$6:$O$2033<>""` (+1 mẫu khác) |  |
| G | Luồng hoá đơn | nhập |  |  |
| H | Ghi chú | nhập |  |  |

Ô tính phía trên bảng (tổng, tham số):

- `C4`: `=TODAY()`
