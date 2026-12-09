# Pháp Lý sản xuất (tệp thật 08/12)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 09/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

## Mục đích

- Màn hình ERP phải bám đúng các sheet báo cáo mà phòng Sản xuất đang dùng. Hiện chưa có chỗ nào thống kê đủ các báo cáo đó.
- Các tệp đang chạy thật nhận ngày 08/12 chưa được ghi vào bản đồ tệp.
- Vì vậy cần một danh mục, để khi thiết kế màn không sót báo cáo nào, và để nếu tệp gốc bị mất thì cấu trúc vẫn còn trong
  tài liệu. Trang này là một phần của bản đồ đó; danh mục báo cáo ở
  [`chuc-nang/04-danh-muc-bao-cao.md`](../../chuc-nang/04-danh-muc-bao-cao.md).

Nhóm: Tệp đang chạy thật (nhận 08/12/2026). Nguồn: tệp Google Sheets *Pháp Lý sản xuất*, bản xuất .xlsx ngày 08/12/2026
(không nằm trong repo). [Về cây danh mục](README.md)

## Tệp này là gì

Tệp pháp lý phía sản xuất: điều kiện đủ để sản xuất và biên bản (sheet 1), pháp lý theo sản phẩm và theo nơi gia công
(sheet 2, 2.1, 2.2), sự cố pháp lý (sheet 3), duyệt pháp lý đơn hàng chạy từ Điều phối thành phẩm (sheet 4), và bản chép
bảng hợp đồng từ Drive QLDL.

**Trùng với bản đồ cũ [20 Pháp Lý sản xuất](20-phap-ly-san-xuat.md):** cùng chín sheet, cùng tên. Bản này chép lại từ tệp
nhận 08/12 để có số dòng, ô chọn và nguồn IMPORTRANGE mới nhất; bản 20 giữ phần liên kết theo tệp hướng dẫn. Khi hai bản
khác nhau, tin bản này.

## Cách đọc

Giống [31](31-sx-dieu-phoi-thanh-pham.md).

## Điểm cần biết

- *4. DUYỆT ĐƠN HÀNG* có ba khối: cột chạy từ Điều phối thành phẩm (A tới AA), kết quả đã xử lý (AB tới AK), cột nhập tay
  dựa trên sheet 1, 2, 3 (AL tới AZ). Bản 08/12 chỉ có 8 dòng: chưa chạy thật, phần duyệt pháp lý đơn đang làm ở sheet PHÁP LÝ
  của tệp Điều phối.
- *2.1 (người) ABA* (424 dòng) là bản làm việc của một người, kéo dữ liệu bằng IMPORTRANGE theo đường dẫn ghi ở một ô khác.

## Mục lục

| # | Sheet | Dòng có chữ | Cột có tiêu đề | Ô công thức | Vai trò |
|---|---|---|---|---|---|
| 1 | [Mục Lục](#f34-s0) | 8 | 4 | 0 | Mục lục sheet |
| 2 | [DATA 1](#f34-s1) | 37 | 27 | 0 | Dữ liệu đầu vào |
| 3 | [1. ĐỦ ĐK SX, BB](#f34-s2) | 11 | 10 | 2 | Điều kiện đủ sản xuất và biên bản |
| 4 | [2. SP](#f34-s3) | 7 | 21 | 0 | Pháp lý theo sản phẩm (khung) |
| 5 | [2.1 (người) ABA](#f34-s4) | 424 | 42 | 9.212 | Bản làm việc pháp lý ABA của một người |
| 6 | [2.2 NCC GC SH](#f34-s5) | 4 | 21 | 0 | Pháp lý của nơi gia công sở hữu |
| 7 | [3. SỰ CỐ](#f34-s6) | 5 | 12 | 0 | Sự cố pháp lý |
| 8 | [4. DUYỆT ĐƠN HÀNG](#f34-s7) | 8 | 50 | 7 | Duyệt pháp lý đơn hàng, chạy từ Điều phối |
| 9 | [HỢP ĐỒNG (coppy QLDL)](#f34-s8) | 14 | 37 | 1 | Bản chép bảng hợp đồng từ Drive QLDL |

<a id="f34-s0"></a>

## Mục Lục

- **Quy mô:** 8 dòng có chữ, 4 cột có chữ (tới cột D); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 4 nhập.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | TT | nhập |  |  |
| B | Tên Sheet | nhập |  |  |
| C | THỐNG KÊ HỢP ĐỒNG NCC GC > Nội Dung | nhập |  |  |
| D | THỐNG KÊ HỢP ĐỒNG NCC GC > Gắn link | nhập |  |  |

<a id="f34-s1"></a>

## DATA 1

- **Quy mô:** 37 dòng có chữ, 27 cột có chữ (tới cột AL); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 27 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Nhập tay 16 cột, Lấy từ misa 7 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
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

<a id="f34-s2"></a>

## 1. ĐỦ ĐK SX, BB

- **Quy mô:** 11 dòng có chữ, 10 cột có chữ (tới cột J); dòng tiêu đề cột: 3. Ô công thức: 2. Vùng ô chọn: 0.
- **Loại cột:** 9 nhập, 1 tính.
- **Sheet tự ghi cách nhập trên đầu cột:** Click chọn 5 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tên NCC/Công ty | nhập |  |  |
| C | Loại đủ điều kiện | nhập |  |  |
| D | Nhóm sản phẩm | nhập |  |  |
| E | Dạng | nhập |  |  |
| F | Ngày hiệu lực | nhập |  |  |
| G | Ngày hết hạn | tính | `=F4+365` |  |
| H | Hiện trạng | nhập |  |  |
| I | Số ngày sắp hết hạn | nhập |  |  |
| J | Ghi Chú | nhập |  |  |

<a id="f34-s3"></a>

## 2. SP

- **Quy mô:** 7 dòng có chữ, 21 cột có chữ (tới cột U); dòng tiêu đề cột: 3. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 21 nhập.
- **Khối cột:** E–K *ỦY QUYỀN*; L–P *GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH*; Q–U *THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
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

<a id="f34-s4"></a>

## 2.1 (người) ABA

- **Quy mô:** 424 dòng có chữ, 42 cột có chữ (tới cột AU); dòng tiêu đề cột: 2. Ô công thức: 9212. Vùng ô chọn: 0.
- **Loại cột:** 42 tính.
- **Nguồn IMPORTRANGE:** tệp theo đường dẫn ghi ở một ô khác › ? (1 ô).

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | tính | `="COMPUTED_VALUE"` | 1 |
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
| T | Theo quy định từ 1/7/26 không cần sử dụng giấy này nữa | tính | `="COMPUTED_VALUE"` |  |
| U | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| V | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| X | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Y | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| Z | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AB | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AC | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AD | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AE | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AF | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AH | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AI | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AJ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AK | Không rõ | tính | `="COMPUTED_VALUE"` |  |
| AL | Không rõ | tính | `="COMPUTED_VALUE"` |  |
| AM | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AN | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AO | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AP | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AQ | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AR | (không tên) | tính | `="COMPUTED_VALUE"` |  |
| AS | K hiểu | tính | `="COMPUTED_VALUE"` |  |
| AU | Không sử dụng | tính | `="COMPUTED_VALUE"` |  |

<a id="f34-s5"></a>

## 2.2 NCC GC SH

- **Quy mô:** 4 dòng có chữ, 21 cột có chữ (tới cột U); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 0.
- **Loại cột:** 17 nhập, 4 lấy từ nơi khác.
- **Khối cột:** A–D *Chạy từ NCC GC*; E–K *ỦY QUYỀN*; L–P *GIẤY ĐĂNG KÝ/ GIẤY LƯU HÀNH*; Q–U *THÔNG BÁO TIẾP NHẬN HỢP QUY/ CÔNG BỐ HỢP QUY*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Chạy từ NCC GC > STT | lấy từ nơi khác |  |  |
| B | Chạy từ NCC GC > Phân loại | lấy từ nơi khác |  |  |
| C | Chạy từ NCC GC > Tên pháp lý | lấy từ nơi khác |  |  |
| D | Chạy từ NCC GC > Công thức pháp lý | lấy từ nơi khác |  |  |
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

<a id="f34-s6"></a>

## 3. SỰ CỐ

- **Quy mô:** 5 dòng có chữ, 12 cột có chữ (tới cột L); dòng tiêu đề cột: 2. Ô công thức: 0. Vùng ô chọn: 2.
- **Loại cột:** 8 lấy từ nơi khác, 4 nhập.
- **Sheet tự ghi cách nhập trên đầu cột:** Chạy từ sự cố 7 cột, Chạy qua sự cố 2 cột, Nhập tay / chạy từ sự cố 1 cột, Nhập tay (liên hệ ai, làm gì, kết quả cần là gì, ngày dự kiế 1 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Chạy từ sự cố > Ngày bắt dầu | lấy từ nơi khác |  |  |
| C | Chạy từ sự cố > Mã đơn hàng sự cố | lấy từ nơi khác |  |  |
| D | Chạy từ sự cố > NCC | lấy từ nơi khác | chọn trong danh sách nơi gia công (3 giá trị) |  |
| E | Chạy từ sự cố > Công ty | lấy từ nơi khác |  |  |
| F | Chạy từ sự cố > Tên pháp lý | lấy từ nơi khác | chọn trong danh sách nơi gia công (2 giá trị) |  |
| G | Chạy từ sự cố > Sự cố | lấy từ nơi khác |  |  |
| H | Chi tiết | lấy từ nơi khác |  |  |
| I | Chạy từ sự cố > Hiện trạng | lấy từ nơi khác |  |  |
| J | Chạy qua sự cố > Mức độ ảnh hưởng sản xuất | nhập |  |  |
| K | Phương án | nhập |  |  |
| L | Chạy qua sự cố > Ngày kết thúc | nhập |  |  |

<a id="f34-s7"></a>

## 4. DUYỆT ĐƠN HÀNG

- **Quy mô:** 8 dòng có chữ, 50 cột có chữ (tới cột AZ); dòng tiêu đề cột: 3. Ô công thức: 7. Vùng ô chọn: 5.
- **Loại cột:** 25 lấy từ nơi khác, 21 nhập, 3 tính, 1 chọn.
- **Khối cột:** A–AA *Chạy từ điều phối thành phẩm qua*; AB–AK *Kết quả đã xử lý từ cột AK-AW*; AL–AZ *Nhập tay dựa trên sheet 1 2 3*.
- **Sheet tự ghi cách nhập trên đầu cột:** Click chọn 9 cột, Chạy từ sheet 2.sp 5 cột, Nhập 3 cột, Chạy ct 3 cột, Mới 1 cột, Chạy công thức từ ax 1 cột.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | Chạy từ điều phối thành phẩm qua > STT | lấy từ nơi khác |  |  |
| B | Chạy từ điều phối thành phẩm qua > Mã đơn đặt hàng (po) | lấy từ nơi khác |  |  |
| C | Chạy từ điều phối thành phẩm qua > Trạng thái | lấy từ nơi khác | chọn: Mới, Xử lý |  |
| D | Chạy từ điều phối thành phẩm qua > NCC đề xuất/ mong muốn | lấy từ nơi khác | chọn từ vùng `'Danh mục TP + NCC GC (chờ data 1 chỉnh lại form BỎ'!$X$2:$X$24` |  |
| E | Chạy từ điều phối thành phẩm qua > Ngày đơn hàng | lấy từ nơi khác |  |  |
| F | Chạy từ điều phối thành phẩm qua > Thương hiệu | lấy từ nơi khác |  |  |
| G | Chạy từ điều phối thành phẩm qua > Mã hàng | lấy từ nơi khác |  |  |
| H | Chạy từ điều phối thành phẩm qua > Tên hàng | lấy từ nơi khác |  |  |
| I | Chạy từ điều phối thành phẩm qua > Phân loại | lấy từ nơi khác |  |  |
| J | Chạy từ điều phối thành phẩm qua > Tên pháp lý | lấy từ nơi khác |  |  |
| K | Chạy từ điều phối thành phẩm qua > Đơn vị sản xuất trên nhãn | lấy từ nơi khác |  |  |
| L | Chạy từ điều phối thành phẩm qua > ĐVT | lấy từ nơi khác |  |  |
| M | Chạy từ điều phối thành phẩm qua > Mã BDM BTP KD | lấy từ nơi khác |  |  |
| N | Chạy từ điều phối thành phẩm qua > Quy cách thùng | lấy từ nơi khác |  |  |
| O | Chạy từ điều phối thành phẩm qua > SL thành phẩm (thùng) | lấy từ nơi khác |  |  |
| P | Chạy từ điều phối thành phẩm qua > Sl thành phẩm (chai/gói) | lấy từ nơi khác |  |  |
| Q | Chạy từ điều phối thành phẩm qua > Ngày yêu cầu sẵn kho NCC | lấy từ nơi khác |  |  |
| R | Chạy từ điều phối thành phẩm qua > Yêu cầu khác | lấy từ nơi khác |  |  |
| S | Chạy từ điều phối thành phẩm qua > Vật tư khác (Ngoài chai, túi, nhãn, thùng, NDT) | lấy từ nơi khác |  |  |
| T | Chạy từ điều phối thành phẩm qua > NVL khách mang qua (ghi rõ chi tiết) | lấy từ nơi khác |  |  |
| U | Chạy từ điều phối thành phẩm qua > Số ngày sản xuất | tính | `=DATEDIF(E5,Q5,"d")` |  |
| V | Chạy từ điều phối thành phẩm qua > Đã dự trù Nhãn mã yc | lấy từ nơi khác |  |  |
| W | Chạy từ điều phối thành phẩm qua > Đã dự trù BTP MÃ YC | lấy từ nơi khác |  |  |
| X | Chạy từ điều phối thành phẩm qua > Trạng thái NCC duyệt nhãn | lấy từ nơi khác | chọn: Đã duyệt, Chưa duyệt |  |
| Y | Chạy từ điều phối thành phẩm qua > Giá bán chai/gói (giá thấp nhất CSBH) | lấy từ nơi khác |  |  |
| Z | Chạy từ điều phối thành phẩm qua > Khảo sát VTBB | lấy từ nơi khác | chọn: Đã khảo sát, Chưa khảo sát |  |
| AB | Kết quả đã xử lý từ cột AK-AW > Ngày duyệt | nhập |  |  |
| AC | Kết quả đã xử lý từ cột AK-AW > Trạng thái duyệt | chọn | chọn: Chờ duyệt, Duyệt, Hủy, Chưa đủ TT duyệt |  |
| AD | Kết quả đã xử lý từ cột AK-AW > NSX yêu cầu in trên bao bì (nếu có) | nhập |  |  |
| AE | Kết quả đã xử lý từ cột AK-AW > Ghi chú | nhập |  |  |
| AF | Kết quả đã xử lý từ cột AK-AW > Đơn vị NCC bán hàng | nhập |  |  |
| AG | Kết quả đã xử lý từ cột AK-AW > Công ty cấu thành | nhập |  |  |
| AH | Kết quả đã xử lý từ cột AK-AW > Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AI | Kết quả đã xử lý từ cột AK-AW > Dòng hoá đơn | tính | `=AY5` |  |
| AJ | Kết quả đã xử lý từ cột AK-AW > Rủi ro phải chấp nhận | tính | `=AZ5` |  |
| AL | Đơn vị sở hữu | nhập |  |  |
| AM | Đơn vị cấu thành | nhập |  |  |
| AN | Giấy đăng kí/lưu hành còn hạn | nhập |  |  |
| AO | Ngày hết hạn giáy ĐK/ lưu hành | nhập |  |  |
| AP | Thông báo hợp quy còn hạn | nhập |  |  |
| AQ | Ngày hết hạn hợp quy | nhập |  |  |
| AR | Hợp quy có thuộc Đơn vị sở hữu, đơn vị cấu thành hoặc đơn vị sản xuất/gia công | nhập |  |  |
| AS | Đơn vị sản xuất | nhập |  |  |
| AT | Đủ điều kiện sản xuất | nhập |  |  |
| AU | Công ty nhận hoá đơn từ NCC | nhập |  |  |
| AV | Đủ điều kiện mua/bán | nhập |  |  |
| AW | Đơn vị bán cho khách hàng | nhập |  |  |
| AX | Đủ điều kiện mua/bán | nhập |  |  |
| AY | Dòng hoá đơn | nhập |  |  |
| AZ | Rủi ro phải chấp nhận | nhập |  |  |

<a id="f34-s8"></a>

## HỢP ĐỒNG (coppy QLDL)

- **Quy mô:** 14 dòng có chữ, 37 cột có chữ (tới cột AK); dòng tiêu đề cột: 16. Ô công thức: 1. Vùng ô chọn: 1.
- **Loại cột:** 35 nhập, 2 chọn.
- **Khối cột:** A *Số và Ký hiệu*; B *Tên văn bản*; C *Ngày ký*; D *Tên Công ty Bên A*; E *Người ký - Chức vụ Bên A*; F *Tên Công ty Bên B*; G *Người ký - Chức vụ Bên B*; H *Nội dung chính/Sản phẩm giao dịch*; I *Điều kiện về giá và thay đổi giá*; J *Sản lượng*; K *Khuyến mãi, Chiết khấu*; L *Công nợ*; M *Hao hụt*; N *Lãi phạt*; O *Hóa đơn*; P *Thanh toán*; Q *Kho, bảo quản*; R *Số lượng tối thiểu sản xuất*; S *Thời gian tối thiểu sản xuất*; T *Nguyên tắc đóng date*; U *Đặt hàng*; V *Lưu mẫu*; W *Giao nhận*; X *Đối chiếu tồn kho*; Y *Điều kiện phân phối*; Z *Cam kết bảo mật*; AA *Xử lý hàng lỗi/Phạt vi phạm/Điều kiện đơn phương chấm dứt HĐ*; AB *Quyền hạn và trách nhiệm Bên A*; AC *Quyền hạn và trách nhiệm Bên B*; AD *Ngày hiệu lực*; AE *Ngày hết hạn*; AF *Trạng thái*; AG *Ghi chú trạng thái*; AH–AK *Link HĐ*.

| Cột | Tên | Loại | Công thức (ô đầu) hoặc ô chọn | Số mẫu công thức khác |
|---|---|---|---|---|
| A | (không tên) | nhập |  |  |
| B | Số và Ký hiệu | nhập |  |  |
| C | Tên văn bản | nhập |  |  |
| D | Ngày ký | nhập |  |  |
| E | Tên Công ty Bên A | nhập |  |  |
| F | Người ký - Chức vụ Bên A | nhập |  |  |
| G | Tên Công ty Bên B | nhập |  |  |
| H | Người ký - Chức vụ Bên B | nhập |  |  |
| I | Sản phảm chủ lực | nhập |  |  |
| J | Nội dung chính/Sản phẩm giao dịch | nhập |  |  |
| K | Điều kiện về giá và thay đổi giá | nhập |  |  |
| L | Sản lượng | nhập |  |  |
| M | Khuyến mãi, Chiết khấu | nhập |  |  |
| N | Công nợ | nhập |  |  |
| O | Hao hụt | nhập |  |  |
| P | Lãi phạt | nhập |  |  |
| Q | Hóa đơn | nhập |  |  |
| R | Thanh toán | nhập |  |  |
| S | Kho, bảo quản | nhập |  |  |
| T | Số lượng tối thiểu sản xuất | nhập |  |  |
| U | Thời gian tối thiểu sản xuất | nhập |  |  |
| V | Nguyên tắc đóng date | nhập |  |  |
| W | Đặt hàng | nhập |  |  |
| X | Lưu mẫu | nhập |  |  |
| Y | Giao nhận | nhập |  |  |
| Z | Đối chiếu tồn kho | nhập |  |  |
| AA | Điều kiện phân phối | nhập |  |  |
| AB | Cam kết bảo mật | nhập |  |  |
| AC | Xử lý hàng lỗi/Phạt vi phạm/Điều kiện đơn phương chấm dứt HĐ | nhập |  |  |
| AD | Quyền hạn và trách nhiệm Bên A | nhập |  |  |
| AE | Quyền hạn và trách nhiệm Bên B | nhập |  |  |
| AF | Ngày hiệu lực | chọn | chọn: Còn sử dụng, Ngưng sử dụng/Đổi hợp đồng |  |
| AG | Ngày hết hạn | nhập |  |  |
| AH | Ghi chú (người) | nhập |  |  |
| AI | Trạng thái | chọn | chọn: Còn sử dụng, Ngưng sử dụng/Đổi hợp đồng |  |
| AJ | Ghi chú trạng thái | nhập |  |  |
| AK | Link HĐ | nhập |  |  |
