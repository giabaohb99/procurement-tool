# Thiết kế: Mẫu in đơn hàng, Danh sách hàng cần nhận, xuất bộ hồ sơ

| Bản | Ngày | Người viết | Người rà | Trạng thái |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | Agent 3 | Agent 2 | Bản phác cổng 1 (gói G6), chưa lập trình. Viết sau khi đọc `app/core/export_xlsx.py`, `app/modules/attachment/controller.py` (chuỗi chứng từ, tệp nén), `app/core/document_types.py`, `app/modules/labor_contract/docx_engine.py` tại commit 247f1ccff |
| 0.2 | 26/12/2026 | Agent 3 | Agent 2 | Sửa theo 10 điểm rà của Agent 2 (so với bản mẫu và `thiet-ke-man-hinh.md` mục M11): tên và chỗ đặt nút theo bản mẫu, hộp xem trước trước khi in, hai đường dữ liệu JSON cho xem trước và trang in, màn cấu hình liệt kê mọi nơi gia công và mở hộp thoại, tệp vật tư bao bì đính ở thẻ Chứng từ có ô chọn dòng, bảng quyền theo thao tác; thêm ba câu hỏi Q5 tới Q7 về chỗ khác bản mẫu |
| 0.3 | 26/12/2026 | Agent 3 | Không thêm vòng rà (A1) | A1 chốt Q1 tới Q4 theo ý chủ dự án: **chỉ làm bản cơ bản**. Giai đoạn này chỉ có mẫu mặc định 18 cột và bản in Danh sách hàng cần nhận; mẫu riêng, tải lên, xem trước mẫu, tệp nén cả bộ, nút tải bộ gửi nơi gia công để lát 2 |
| 0.5 | 26/12/2026 | Agent 3 | Agent 4 | Sửa theo rà của Agent 4: số cần nhận không tính nhập mẫu; nhãn, cột STT, đầu tờ, ô ký theo bản mẫu; ô số bỏ dấu chấm thừa; gộp truy vấn (in đơn 4 câu, danh sách nhận 3 câu) |
| 0.4 | 26/12/2026 | Agent 3 | Agent 4 (kiểm) | Đã lập trình bản cơ bản. A1 chốt Q5 **B**, Q6 **A** (hộp cấu hình là việc lát 2), Q7 **A**; toàn bộ phần in thuộc Agent 3. Năm cột vật tư bao bì đổi theo plan điều 25: lấy từ ô bộ phận Vật tư bao bì ghi khi duyệt (mục 5, thay cho cách ghi tên tệp). Danh sách hàng cần nhận mỗi dòng đơn một dòng, 10 cột (mục 7) |

Tài liệu cha: [plan.md](plan.md) mục 9, 12 (màn 7, 9), 18.5, 18.6. Dữ liệu: [thiet-ke-du-lieu.md](thiet-ke-du-lieu.md). Duyệt: [thiet-ke-luong-phe-duyet-nhieu-nhanh.md](thiet-ke-luong-phe-duyet-nhieu-nhanh.md).

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Nền dùng lại](#2-nền-dùng-lại)
3. [Bộ khóa dữ liệu dùng chung](#3-bộ-khóa-dữ-liệu-dùng-chung)
4. [Mẫu in mặc định (lát 1)](#4-mẫu-in-mặc-định-lát-1)
5. [Năm cột vật tư bao bì](#5-năm-cột-vật-tư-bao-bì)
6. [Mẫu riêng theo nơi gia công (lát 2)](#6-mẫu-riêng-theo-nơi-gia-công-lát-2)
7. [Bản in Danh sách hàng hóa cần nhận](#7-bản-in-danh-sách-hàng-hóa-cần-nhận)
8. [Xuất cả bộ hồ sơ của đơn (lát 2)](#8-xuất-cả-bộ-hồ-sơ-của-đơn-lát-2)
9. [API](#9-api)
10. [Bài kiểm](#10-bài-kiểm)
11. [Câu hỏi cho A1](#11-câu-hỏi-cho-a1)

---

## 1. Mục đích

**Phạm vi đã chốt (A1, 26/12/2026):** chỉ làm **bản cơ bản**: mục 3, 4, 5 (chỉ ghi tên tệp), 7. Mục 6 (mẫu riêng) và mục 8 (tệp nén cả bộ) giữ lại làm thiết kế cho lát 2, chưa lập trình. Câu Q1 tới Q4 đã chốt ở mục 11; Q5 tới Q7 chưa chốt, làm theo phương án A cho tới khi A1 nói khác.

Phòng Sản xuất hôm nay chép tay các dòng đơn sang sheet *GỬI ĐƠN NCC* rồi gửi nơi gia công, và lập *DS NHẬN HÀNG* khi cho xe đi lấy hàng. Trên ERP, hai tờ đó phải ra **từ chính dữ liệu của đơn** bằng một nút, không gõ lại.

Ví dụ: đơn DHSX-0001 gửi nơi gia công X, hai dòng: mã A 50 thùng, mã B 30 thùng, mỗi thùng 100 gói, mã A có 20 gói mẫu Lab. Bấm *In*, xem trước, rồi *Tải tệp Excel* ra tệp `DHSX-0001-don-gui-ncc.xlsx`: đầu đơn, bảng hai dòng 18 cột, ô *số lượng thành phẩm kể cả mẫu* của mã A là 5.020, của mã B là 3.000.

Ba việc, ba mức:

| Việc | Lát | Kết quả |
|---|---|---|
| In đơn theo mẫu mặc định | 1 | Tệp Excel 18 cột của sheet *GỬI ĐƠN NCC* |
| Bản in *Danh sách hàng hóa cần nhận* | 1 (plan mục 12 màn 9) | Tệp Excel theo mục 18.6 |
| Mẫu riêng từng nơi gia công | 2 | Người dùng tải lên mẫu Excel, máy điền |
| Xuất cả bộ hồ sơ | 2 | Tệp nén chia thư mục theo nguồn |

## 2. Nền dùng lại

| Có sẵn | Ở đâu | Dùng cho |
|---|---|---|
| Ghi Excel bằng `openpyxl` (3.1.5, có `defusedxml` chặn XML độc) | `app/core/export_xlsx.py` (`write_xlsx`, `xlsx_response`, `Col`) | Mẫu mặc định, Danh sách hàng cần nhận. `xlsx_response` đã lo tên tệp có dấu và ngày xuất |
| Đọc mẫu Excel tải lên | `openpyxl.load_workbook` như `app/core/report_export.py` | Mẫu riêng |
| Kiểm mẫu trước khi lưu, có dữ liệu thử | `labor_contract/docx_engine.inspect_template` (mẫu Word hợp đồng) | Khuôn cho bước kiểm mẫu Excel: liệt kê khóa lạ, khóa thiếu, xem trước |
| Tệp nén chứng từ một đơn | `attachment/controller.chain_zip`: thư mục theo nguồn và loại, tên mục làm sạch bằng `zip_entry_name` (chặn zip-slip), chống trùng tên, tệp lỗi bỏ qua | Xuất cả bộ |
| Loại tệp đính kèm | `app/core/document_types.DOCUMENT_TYPES` | Thêm loại cho tệp của Sản xuất |
| Tệp riêng tư | `file_registry.PRIVATE_ENTITIES` | Tệp của Sản xuất không thuộc nhóm riêng tư (không có dữ liệu sức khỏe, hồ sơ nhân sự) |

Không thêm thư viện mới.

## 3. Bộ khóa dữ liệu dùng chung

Mọi bản in đọc dữ liệu qua **một** bộ khóa khai trong mã (`production_order/print_fields.py`), mỗi khóa có nhãn tiếng Việt và hàm lấy giá trị. Mẫu mặc định cũng chỉ là một mẫu dựng sẵn dùng đúng bộ khóa này; mẫu riêng của nơi gia công dùng tên khóa để chỉ chỗ điền. Thêm một khóa là thêm một dòng, mọi mẫu dùng được ngay.

Khóa đầu đơn (điền một lần):

| Khóa | Nhãn | Ví dụ |
|---|---|---|
| `so_don` | Số đơn | DHSX-0001 |
| `ngay_don` | Ngày đơn | 26/12/2026 |
| `ngay_gui` | Ngày gửi đơn NCC | 27/12/2026 |
| `noi_gia_cong` | Nơi gia công | Nơi gia công X |
| `cong_ty` | Công ty đặt | |
| `thuong_hieu` | Thương hiệu | |
| `nguoi_phu_trach` | Người phụ trách | |
| `ghi_chu_ncc` | Ghi chú NCC | |
| `tong_thung`, `tong_thanh_pham` | Tổng thùng, tổng thành phẩm kể cả mẫu | 80; 8.020 |

Khóa dòng (lặp mỗi dòng đơn), đúng 18 cột của plan mục 18.5. **Bản 0.5 (Agent 4 rà 26/12):** thêm cột *STT* đầu bảng; nhãn cột in theo bản mẫu đã duyệt (`PCOLS`): *Màu BTP*, *Số lượng (thùng)*, *Số lượng thành phẩm, kể cả mẫu*, năm cột *VTBB: Chai/Xô/Can*, *VTBB: Nắp*, *VTBB: Nhãn/Túi*, *VTBB: NDT*, *VTBB: Thùng*; hai cột cấu thành ghi kiểu *Bên mình: a, b; Khách hàng: c; NCC: d* (mỗi bên ghép giá trị khối Nguyên liệu rồi Vật tư bao bì). Đầu tờ: *ĐƠN ĐẶT HÀNG GIA CÔNG*, *Số · Ngày* (ngày gửi, chưa gửi thì ngày in), *Kính gửi: nơi gia công*; hai ô ký *Bên đặt hàng*, *Nơi gia công xác nhận*; hàng tổng ghi số thùng chẵn và tổng thành phẩm:

| # | Khóa | Nhãn | Lấy từ |
|---|---|---|---|
| 1 | `ma_san_pham` | Mã sản phẩm | Danh mục Sản phẩm |
| 2 | `ten_san_pham` | Tên sản phẩm | Danh mục |
| 3 | `ten_phap_ly` | Tên pháp lý | Danh mục |
| 4 | `cong_thuc` | Công thức | Khối Nguyên liệu của dòng |
| 5 | `mau_btp` | Màu bán thành phẩm | Khối Nguyên liệu |
| 6 | `dvt` | ĐVT | Đơn vị tồn của mã |
| 7 | `quy_cach_thung` | Quy cách thùng | Số đơn vị một thùng |
| 8 | `so_thung` | Số lượng thùng | Số thùng chẵn và số lẻ: `divmod(số gửi, quy cách)`, in dạng *50 thùng 20 gói* (Q1 chốt B). Hai khóa phụ `so_thung_chan`, `so_le` cho ô số |
| 9 | `so_thanh_pham` | Số lượng thành phẩm kể cả mẫu | Số đặt cộng số mẫu Lab (plan mục 7.1 *Số gửi nơi gia công*) |
| 10 | `ngay_san_kho` | Ngày yêu cầu sẵn kho | Dòng yêu cầu |
| 11 | `ghi_chu` | Ghi chú | Dòng đơn |
| 12 | `cau_thanh_noi_bo` | Cấu thành nội bộ | Khối Nguyên liệu và Vật tư bao bì, ghép thành một chuỗi |
| 13 | `cau_thanh_thue` | Cấu thành thuế | Như trên |
| 14 tới 18 | `vtbb_chai`, `vtbb_nap`, `vtbb_nhan`, `vtbb_ndt`, `vtbb_thung` | Chai hoặc xô hoặc can; Nắp; Nhãn hoặc túi; NDT; Thùng | Mục 5 |

Ví dụ ô 8 và 9 của mã A: số đặt 5.000, mẫu 20, số gửi 5.020, quy cách 100, ô 8 ghi *50 thùng 20 gói*, ô 9 ghi 5.020.

**Không có khóa nào về giá.** Đơn giá gia công, giá vốn, giá bán thấp nhất không đi vào bản in gửi nơi gia công. Bài kiểm khẳng định danh sách khóa không chứa chữ *gia*, *gia_von*, *don_gia* (mục 10, P3).

Bối cảnh lấy dữ liệu: **một** hàm `build_print_context(db, order_id)` đọc đơn, dòng, danh mục sản phẩm, khối bộ phận bằng một số truy vấn cố định (không truy vấn trong vòng lặp dòng), trả dict đã định dạng (ngày `dd/mm/yyyy`, số có dấu chấm nghìn để in, số nguyên để ô số).

## 4. Mẫu in mặc định (lát 1)

Dựng bằng mã, không lưu tệp mẫu. Bố cục một sheet tên *Đơn gửi NCC*:

1. Dòng 1 tới 6: khối đầu đơn, nhãn cột trái, giá trị cột phải (các khóa đầu đơn ở mục 3).
2. Dòng 8: hàng tiêu đề 18 cột, chữ đậm, nền nhạt, cố định khi cuộn (`freeze_panes`), bật lọc.
3. Từ dòng 9: mỗi dòng đơn một hàng; cột số là ô số thật (định dạng `#,##0`), cột ngày là ô ngày.
4. Hàng tổng: tổng số thùng, tổng thành phẩm.
5. Hai ô ký cuối: *Người lập*, *Xác nhận của nơi gia công*.

Chiều rộng cột, xuống dòng trong ô dùng như `export_xlsx`. Khổ giấy ngang A4, lặp hàng tiêu đề khi in (`print_title_rows`).

### 4.1 Nút *In* và hộp xem trước (theo bản mẫu)

Nút tên *In*, ở đầu trang chi tiết đơn, cạnh *Tách đơn*. Bấm *In* **không** tải tệp ngay mà mở hộp xem trước:

- Dòng đầu: *Mẫu đang dùng cho {nơi gia công}: {tên mẫu}* (mẫu mặc định thì ghi *Mẫu mặc định*).
- Đầu đơn, bảng sản phẩm theo cột của mẫu đang dùng, hai ô ký.
- Mẫu riêng có bố cục tự do: hộp chỉ hiện bảng sản phẩm theo khóa dòng của mẫu, kèm câu *Bố cục thật theo tệp mẫu*.
- Chân hộp: *Tải tệp Excel*, *Tải bộ gửi nơi gia công* (nếu Q3 chọn A, mục 5), *In* (in hộp xem trước bằng trình duyệt).

Hộp đọc đường JSON `GET /api/production-orders/{id}/print-preview` (mục 9), dựng từ **cùng** `build_print_context` và bộ khóa như tệp Excel, để hộp và tệp không lệch nhau.

Nút *In* có ở mọi trạng thái của đơn. Đơn chưa đủ duyệt vẫn in được nhưng ô trên cùng ghi *BẢN NHÁP - chưa đủ duyệt* để không gửi nhầm (câu Q2); hộp xem trước hiện cùng dải chữ đó.

Hiệu năng: đơn 50 dòng ra tệp dưới 1 giây, không quá 6 truy vấn.

## 5. Năm cột vật tư bao bì

**Bản 0.4 (đã lập trình, plan điều 25):** năm cột lấy từ năm ô chữ của bộ phận Vật tư bao bì ghi trên dòng đơn khi duyệt: `pkg_bottle` (Chai, xô, can), `pkg_cap` (Nắp), `pkg_label` (Nhãn, túi), `pkg_ndt` (NDT), `pkg_carton` (Thùng); chưa ghi thì để trống. Năm ô do Agent 5 thêm vào `dept_seed.py` (khối VTBB). Phần dưới đây (tệp thiết kế đính theo dòng, nút tải bộ) giữ làm thiết kế cho lát 2.

Trên sheet, năm cột này là link Drive tới tệp thiết kế. Nơi gia công không có tài khoản ERP, nên link tới ERP vô dụng với họ.

Đã chốt Q3 chọn **B**: giai đoạn này chỉ ghi tên tệp; nút tải bộ gửi nơi gia công (phương án A dưới đây) để lát 2.

- Tệp thiết kế đính vào **dòng đơn** (entity `production_order_line`) với năm loại tệp mới thêm vào `DOCUMENT_TYPES`. Mã chỉ dùng bên trong; ô chọn loại hiện nhãn đọc được:

| Mã | Nhãn trên màn |
|---|---|
| `vtbb_chai` | Thiết kế chai, xô, can |
| `vtbb_nap` | Thiết kế nắp |
| `vtbb_nhan` | Thiết kế nhãn, túi |
| `vtbb_ndt` | Thiết kế NDT |
| `vtbb_thung` | Thiết kế thùng |

- **Chỗ đính tệp:** không thêm khu đính tệp vào popup dòng (popup dòng là hợp đồng màn hình đã duyệt). Ở thẻ *Chứng từ & Tài liệu đính kèm* của đơn, khi người dùng chọn một trong năm loại trên, hộp tải lên hiện thêm ô bắt buộc *Dòng sản phẩm*; máy chủ lưu tệp với entity `production_order_line` và id dòng. Bảng tệp của thẻ thêm cột *Dòng* (mã hàng).
- Đường đọc tệp của đơn trả **gộp** tệp của đơn và tệp của mọi dòng thuộc đơn, mỗi tệp kèm `order_line_id` và `product_code` (rỗng với tệp của đơn). Một truy vấn cho các dòng, không truy vấn theo từng dòng.
- Ô trên bản in ghi **tên tệp** (nhiều tệp cách nhau dấu chấm phẩy); chưa có tệp thì ghi *Chưa có*. Đơn có tệp loại Mockup ở mức đơn mà dòng không có tệp riêng thì ô ghi *Theo tệp đính kèm*, như bản mẫu.
- **A.** Thêm nút *Tải bộ gửi nơi gia công* ở **chân hộp xem trước *In*** (cạnh *Tải tệp Excel*, không thêm vào cụm nút đầu trang): một tệp nén gồm bản in Excel và các tệp thiết kế của các dòng, thư mục theo mã sản phẩm. Người dùng gửi một tệp duy nhất cho nơi gia công, tên tệp trên bản in khớp tên trong tệp nén. Bản mẫu không có nút này, nên chọn A là chấp nhận một chỗ khác bản mẫu.
- **B.** Chỉ ghi tên tệp, người dùng tự gửi kèm.

Ví dụ mã A có nhãn `A-nhan-v3.pdf` và thùng `A-thung.pdf`: ô *Nhãn hoặc túi* ghi `A-nhan-v3.pdf`, ô *Thùng* ghi `A-thung.pdf`; tệp nén có `DHSX-0001-don-gui-ncc.xlsx` và thư mục `A/` chứa hai tệp đó.

## 6. Mẫu riêng theo nơi gia công (lát 2)

### 6.1 Dữ liệu

Bảng mới `tab_production_print_template`:

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `supplier_id` | id nơi gia công | Mẫu của nơi nào. Một nơi nhiều nhất một mẫu đang dùng |
| `kind` | số nhỏ | 1 đơn gửi nơi gia công, 2 danh sách hàng cần nhận |
| `name` | chữ 200 | Tên mẫu |
| `file_id` | id tệp | Tệp `.xlsx` gốc trong sổ tệp chung |
| `format` | chữ 10 | `xlsx` (để dành `docx`) |
| `is_active` | đúng sai | Đang dùng |
| `checked_at`, `check_report` | ngày giờ, JSON | Kết quả kiểm mẫu lần cuối (mục 6.3) |
| cột kiểm toán chung | | `created_by`, `updated_by`, thời điểm |

Duy nhất theo (`supplier_id`, `kind`) trên các mẫu đang dùng. Chọn mẫu lúc in: mẫu đang dùng của nơi gia công của đơn, không có thì mẫu mặc định (mục 4).

### 6.2 Cách người dùng làm mẫu

Mẫu là tệp Excel bình thường, người dùng tự vẽ bố cục, logo, khung ký. Máy chỉ cần hai thứ:

1. **Ô điền một lần:** gõ trong ô `{{so_don}}`, `{{noi_gia_cong}}`... Ô có thể chứa chữ khác, ví dụ `Số: {{so_don}} ngày {{ngay_don}}`.
2. **Dòng lặp:** một hàng chứa các khóa dòng, ví dụ `{{#ma_san_pham}}`, `{{#so_thung}}` (dấu `#` nghĩa là khóa dòng). Máy chép hàng đó cho đủ số dòng đơn, giữ định dạng, rồi điền.

Chọn kiểu gõ khóa trong ô thay cho *tên ô* (defined name) của Excel: nhân viên văn phòng gõ được ngay, nhìn thấy trên mẫu, không phải mở trình quản lý tên. Khác với câu chữ của plan mục 9 (*đặt tên ô*), nên ghi ở câu Q4.

Luật dòng lặp: mỗi sheet nhiều nhất một hàng lặp; các hàng dưới hàng lặp (tổng, khung ký) bị đẩy xuống. Hàng lặp có ô gộp thì ô gộp được chép theo. Công thức ở hàng dưới (ví dụ `=SUM(H9:H9)`) được nới vùng cho đủ số dòng; công thức khác giữ nguyên, máy không tính.

### 6.3 Kiểm mẫu khi tải lên

Như `inspect_template` của hợp đồng lao động, chạy ngay khi tải lên và mỗi lần bấm *Kiểm lại*:

| Kiểm | Kết quả khi sai |
|---|---|
| Đuôi `.xlsx`, mở được, không quá 5 MB | Từ chối. `.xlsm`, `.xls` từ chối vì có macro hoặc định dạng cũ |
| Khóa không có trong bộ khóa | Liệt kê từng ô và khóa lạ, ví dụ *Ô D12: {{don_gia}} không có*. Không cho bật mẫu |
| Hơn một hàng lặp trong một sheet | Từ chối, chỉ ra hai hàng |
| Khóa dòng nằm ngoài hàng lặp | Báo ô đó |
| Liên kết ngoài (external link), dữ liệu kết nối | Gỡ khi lưu bản chạy, báo người dùng |
| Xem trước | Điền một đơn thử hai dòng (dữ liệu giả có sẵn trong mã), trả tệp để người dùng mở xem |

Mẫu chỉ bật được khi lần kiểm cuối không có lỗi.

### 6.4 Cách máy điền

`render(order_id, template) -> (bytes, tên tệp, media_type)`. Chỗ gọi (nút *In*, nút *Tải tệp Excel*) không biết là mẫu mặc định hay mẫu riêng, không biết định dạng: định dạng nào có bộ dựng riêng đăng ký theo `format` (`xlsx` bây giờ; `docx` sau này dùng lại máy Word của hợp đồng lao động). Đây là ý *thêm định dạng khác mà không đổi chỗ gọi* của plan mục 9.

Rủi ro đã biết: `openpyxl.insert_rows` không tự dời ô gộp, định dạng có điều kiện, vùng in. Bộ dựng tự dời ba thứ đó và có bài kiểm với một mẫu có đủ ba (mục 10, P8).

### 6.5 Màn cấu hình (plan mục 12 màn 7, bản mẫu, `thiet-ke-man-hinh.md` mục M11)

**Danh sách** theo khung v2 (tiêu đề trang có dòng mô tả, bảng dữ liệu, bấm dòng mở chi tiết, không cột thao tác). Liệt kê **mọi nơi gia công**, kể cả nơi chưa có mẫu riêng:

| Cột | Giá trị |
|---|---|
| Nơi gia công | Tên |
| Mẫu đang dùng | Tên mẫu riêng, hoặc *Mẫu mặc định* |
| Loại | *Mẫu riêng* / *Mặc định* |
| Số cột trong bảng sản phẩm | Số khóa dòng của mẫu (mặc định là 18) |
| Trạng thái kiểm | *Đạt*, *Có lỗi*, trống với mẫu mặc định |

Đầu danh sách có ô tìm và ô lọc *Loại mẫu* (mặc định *Đơn gửi nơi gia công*; chọn *Danh sách hàng cần nhận* để xem mẫu loại 2), để mỗi nơi gia công vẫn một dòng. Người sửa cuối để ở chi tiết. Máy chủ nối trái từ danh sách nơi gia công sang `tab_production_print_template` theo loại đang lọc, phân trang ở máy chủ.

**Chi tiết** là **hộp thoại** như bản mẫu, không mở trang:

- Ô tệp mẫu (tải tệp gốc, tải lên bản mới).
- Phần chỉ xem *Cột trong bảng sản phẩm*: đọc từ kết quả kiểm (các khóa `{{#...}}` tìm thấy trong tệp). Thay cho ô tick 18 cột của bản mẫu, vì cột của mẫu riêng do tệp quyết định (câu Q6).
- Kết quả kiểm hiện thành danh sách lỗi theo ô (*Ô D12: {{don_gia}} không có*).
- Bảng tra khóa (mục 3) trong phần thu gọn được, mỗi khóa có nút chép.
- *Xem trước với một đơn thật*: ô chọn có tìm, chỉ liệt kê đơn của nơi gia công đó.
- Chân hộp: *Dùng mẫu mặc định*, *Kiểm lại*, *Xem trước*, *Bỏ qua*, *Ghi mẫu riêng*. *Ghi mẫu riêng* tắt khi lần kiểm cuối còn lỗi.

**Quyền.** Một khóa quyền duy nhất do Agent 5 chốt trong hợp đồng API (đề xuất `production_order`). Thao tác cần:

| Việc | Thao tác |
|---|---|
| Thấy menu *Mẫu in nơi gia công*, xem danh sách, xem trước, tải tệp gốc | `read` |
| Tải lên mẫu, kiểm lại, ghi mẫu riêng, dùng mẫu mặc định, bật tắt | `manage` nếu hợp đồng API có thao tác này cho khóa đó, không thì `write` |
| *In*, *Danh sách nhận hàng*, *Tải bộ hồ sơ (.zip)* | `read` trên đơn, trong phạm vi |

## 7. Bản in Danh sách hàng hóa cần nhận

Plan mục 12 màn 9 và 18.6. Lập từ một đơn: hàng **còn ở kho nơi gia công**, chưa nhận về.

**Chỗ đặt (theo bản mẫu):** nút *Danh sách nhận hàng* ở góc phải tiêu đề thẻ *Nhập kho* của trang chi tiết đơn. Bấm mở một trang in ngoài khung (`/print/production/orders/:id/picking-list`, như các trang in đang có) có nút *In*. Trang đọc `GET /api/production-orders/{id}/receiving-list?format=json`; tệp Excel (cùng đường, không có `format`) là nút phụ trên trang in.

| Cột | Cách tính |
|---|---|
| STT | Thứ tự |
| Mã hàng, tên sản phẩm, tên pháp lý, ĐVT | Danh mục |
| Số lô | Lô đã nhập tại kho nơi gia công (cột thêm so với bản mẫu, câu Q5) |
| Ngày sản xuất | Của từng lô đã nhập tại kho nơi gia công |
| Số lượng thùng, số lượng lẻ | `divmod(số còn, quy cách thùng)` |
| Tổng thành phẩm | Số còn |
| Ghi chú | Ô trống để thủ kho ghi tay khi nhận |

*Số còn* của một lô = số đã nhập vào kho nơi gia công cho dòng đơn đó trừ số đã chuyển về kho công ty và số đã trả, theo lô. Nguồn số là phiếu kho của đơn (plan mục 7.2); con số lấy từ hàm tiến độ dòng của Agent 5, bản in **không tự cộng lại** để không lệch số trên đơn. Chỉ in lô có số còn lớn hơn 0.

Ví dụ: mã A nhập tại nơi gia công 3.000 gói lô L1 ngày 02/01 và 2.020 gói lô L2 ngày 05/01, đã nhận về 3.000 gói lô L1. Bản in có một dòng: mã A, lô L2, ngày sản xuất 05/01/2027, 20 thùng 20 gói, tổng 2.020.

**Bản 0.5 (đã lập trình, A1 chốt Q5 B; Agent 4 rà theo phiếu T33 và hàm `oPick` của bản mẫu):** mỗi dòng đơn một dòng, 10 cột: STT, *Mã HH*, tên sản phẩm, tên pháp lý, ĐVT, số lượng thùng, *Số lượng lẻ chai, gói*, tổng thành phẩm, ngày sản xuất, ghi chú. Số cần nhận = nhập thành phẩm + nhập dư − nhận về + trả hàng, theo số đã vào sổ của lần nhập chưa bỏ; **không tính nhập mẫu** (mẫu đi Lab, không về kho công ty). Chỉ in dòng còn lớn hơn 0; ngày sản xuất là ngày mới nhất của lần nhập thành phẩm hoặc nhập dư. Bảng tách theo lô ở trên để sau.

**Khác bản mẫu (phương án A, không làm):** bản mẫu in mỗi dòng đơn một dòng, ngày sản xuất là ngày mới nhất, 10 cột. Tách theo lô thêm cột *Số lô* và có thể nhiều dòng hơn, nhưng thủ kho đối chiếu được từng lô khi nhận và ngày sản xuất không bị gộp sai khi một dòng có hai lô khác ngày (ví dụ trên, nếu chưa nhận lô L1 thì bản mẫu chỉ ghi ngày 05/01 cho cả 5.020 gói). Cần A1 chấp nhận (câu Q5).

Đầu tờ: số đơn, nơi gia công, ngày in, biển số xe và tài xế để trống. Dựng bằng cùng bộ dựng và bộ khóa (thêm khóa `so_lo`, `ngay_san_xuat`, `so_le`), nên lát 2 cũng có mẫu riêng được (loại 2).

## 8. Xuất cả bộ hồ sơ của đơn (lát 2)

Nút *Tải bộ hồ sơ (.zip)* ở góc phải tiêu đề thẻ *Chứng từ & Tài liệu đính kèm*, cạnh *Upload chứng từ* (theo bản mẫu). Bản mẫu hiện nút ngay; lát 1 chưa có đường máy chủ thì giao diện ẩn nút. Lúc chờ, giao diện hiện *Đang chuẩn bị bộ hồ sơ...* và báo đúng câu lỗi 413 của máy chủ. Theo plan mục 9: tệp của đơn, của các yêu cầu liên quan, của các phiếu kho gắn với đơn, chia thư mục theo nguồn.

Thư mục trong tệp nén (ví dụ DHSX-0001):

```
DHSX-0001/
  DON/hoa-don/...
  DON/don-gui-ncc/...
  DON/dong-A/vtbb-nhan/A-nhan-v3.pdf
  YEU-CAU-YCSX-0007/khac/...
  PHIEU-KHO-NK-0102/phieu-nhap-kho/...
  _DANH-SACH.txt
```

Luật:

- Gom theo cùng cách `_resolve_chain` của đơn mua: danh sách nhóm (entity, các id, nguồn, mã). Viết hàm gom riêng cho đơn hàng sản xuất, dùng chung phần ghi tệp nén (tách `chain_zip` thành hàm nhận danh sách nhóm). Không sửa hành vi của chuỗi đơn mua.
- Chỉ gom nhóm người tải **đọc được**: đơn (quyền đơn hàng sản xuất), yêu cầu (quyền yêu cầu sản xuất trong phạm vi), phiếu kho (quyền phiếu kho trong phạm vi). Nhóm bị bỏ vì thiếu quyền ghi vào `_DANH-SACH.txt`.
- Tên mục làm sạch bằng `zip_entry_name`, chống trùng tên như hiện nay.
- Tệp đọc lỗi: **không** bỏ qua im lặng như `chain_zip`; ghi tên tệp và lý do vào `_DANH-SACH.txt`, để người tải biết bộ hồ sơ thiếu gì.
- `_DANH-SACH.txt` liệt kê mọi tệp có trong gói (thư mục, tên, cỡ), tệp lỗi, nhóm bị bỏ.
- Trần dung lượng: tổng quá 300 MB thì trả 413 với câu *Bộ hồ sơ quá lớn (… MB), tải theo từng nhóm ở thẻ Chứng từ*. Ghi tệp nén vào `SpooledTemporaryFile` thay vì `BytesIO` để không giữ cả gói trong bộ nhớ.
- Có ghi nhật ký thao tác *Tải bộ hồ sơ*.

## 9. API

**Bản 0.4, đã có ở máy chủ** (tệp `production/print_service.py`, `production/print_controller.py`; quyền `production_order.print`; phạm vi đọc như trang chi tiết đơn, kể cả người đang được giao duyệt):

| Đường | Trả |
|---|---|
| `GET /api/production-orders/{id}/print-preview` | `template_name` (*Mẫu mặc định*), `is_custom` (false), `draft`, `banner` (*BẢN NHÁP - chưa đủ duyệt* hoặc rỗng), `header[] {key, label, value}`, `columns[] {key, label}` 18 cột, `rows[]` (chuỗi đã định dạng để hiện), `totals {so_thung, so_thanh_pham}` |
| `GET /api/production-orders/{id}/print?format=xlsx` | Tệp Excel `DHSX…-don-gui-ncc`: dải bản nháp (nếu chưa đủ duyệt), đầu đơn, bảng 18 cột (ô số, ô ngày thật), hàng tổng, hai ô ký, khổ ngang, lặp hàng tiêu đề khi in |
| `GET /api/production-orders/{id}/receiving-list?format=json` | `header {so_don, noi_gia_cong, ngay_in, bien_so, tai_xe}`, `columns[]` 10 cột, `items[] {stt, product_code, product_name, legal_name, unit_name, cartons, loose, total, latest_mfg_date, note}` |
| `GET /api/production-orders/{id}/receiving-list` | Tệp Excel cùng nội dung, hai ô ký Người giao, Người nhận |

Bảng dưới là thiết kế ban đầu (gồm phần lát 2).

| Phương thức, đường | Lát | Trả |
|---|---|---|
| `GET /api/production-orders/{id}/print-preview` | 1 | JSON cho hộp xem trước *In*: `template_name`, `is_custom`, `draft` (chưa đủ duyệt), `header` (khóa đầu đơn đã định dạng), `columns` `[{key, label}]` theo mẫu đang dùng, `rows` |
| `GET /api/production-orders/{id}/print` | 1 | Tệp Excel đơn gửi nơi gia công (mẫu riêng nếu có, không thì mặc định). Tham số `template=default` để ép mẫu mặc định |
| `GET /api/production-orders/{id}/receiving-list?format=json` | 1 | JSON cho trang in *Danh sách nhận hàng*: đầu tờ và các dòng theo mục 7 |
| `GET /api/production-orders/{id}/receiving-list` | 1 | Tệp Excel cùng nội dung (nút phụ) |
| `GET /api/production-orders/{id}/files` | 1 | Tệp của đơn gộp tệp của các dòng, mỗi tệp kèm `order_line_id`, `product_code` (mục 5). Đường cụ thể theo hợp đồng API của Agent 5 |
| `GET /api/production-orders/{id}/supplier-pack` | 2 | Tệp nén bản in và tệp thiết kế vật tư bao bì |
| `GET /api/production-orders/{id}/bundle` | 2 | Tệp nén cả bộ hồ sơ |
| `GET /api/production-print-templates` | 2 | Mỗi nơi gia công một dòng (nối trái từ danh sách nơi gia công), lọc theo loại mẫu, ô tìm, phân trang |
| `POST /api/production-print-templates` | 2 | Tải lên mẫu mới, trả kết quả kiểm |
| `GET /api/production-print-templates/{id}` | 2 | Chi tiết mẫu và kết quả kiểm |
| `POST /api/production-print-templates/{id}/check` | 2 | Kiểm lại |
| `GET /api/production-print-templates/{id}/preview?order_id=` | 2 | Tệp điền thử |
| `PATCH /api/production-print-templates/{id}` | 2 | Đổi tên, bật tắt |
| `GET /api/production-print-fields` | 2 | Bộ khóa (mục 3) cho màn cấu hình |

Mọi đường tải đều kiểm phạm vi đọc của đơn như trang chi tiết (đơn ngoài phạm vi trả 404, cùng câu với đơn không tồn tại).

## 10. Bài kiểm

| Mã | Ca | Kỳ vọng |
|---|---|---|
| P1 | In đơn hai dòng theo mẫu mặc định | 18 cột đúng thứ tự và nhãn; số thùng, số thành phẩm đúng ví dụ mục 3; ô số là số thật |
| P2 | Đơn 50 dòng | Không quá 6 truy vấn, dưới 1 giây |
| P3 | Bộ khóa | Không có khóa nào về giá; bản in không chứa đơn giá gia công dù dòng có đơn giá |
| P4 | Đơn chưa đủ duyệt | Có chữ *BẢN NHÁP* (nếu Q2 chọn A) |
| P5 | Đơn ngoài phạm vi | 404 như đơn không tồn tại |
| P6 | Danh sách hàng cần nhận theo ví dụ mục 7 | Một dòng lô L2, 20 thùng 20 gói |
| P7 | Mẫu riêng có khóa lạ, hai hàng lặp, đuôi `.xlsm` | Từ chối đúng câu, không bật được |
| P8 | Mẫu riêng có ô gộp, định dạng có điều kiện, công thức tổng dưới hàng lặp, 30 dòng đơn | Ô gộp và định dạng dời đúng, vùng công thức nới đủ 30 dòng |
| P9 | Nơi gia công không có mẫu riêng | Ra mẫu mặc định |
| P10 | Tệp nén: tên tệp `../../x.pdf`, hai tệp trùng tên, một tệp đọc lỗi | Tên làm sạch, tệp thứ hai có hậu tố, tệp lỗi ghi trong `_DANH-SACH.txt` |
| P11 | Người không có quyền phiếu kho tải cả bộ | Không có thư mục phiếu kho; `_DANH-SACH.txt` ghi nhóm bị bỏ |
| P13 | `print-preview` và tệp Excel của cùng đơn | Cùng cột, cùng giá trị từng ô |
| P14 | Tải tệp loại *Thiết kế nhãn, túi* không chọn dòng / chọn dòng của đơn khác | 400 / 404 |
| P15 | Đường tệp của đơn có 50 dòng, mỗi dòng 2 tệp | Gộp đủ, mỗi tệp có `product_code`; số truy vấn không tăng theo số dòng |
| P16 | Danh sách mẫu khi 200 nơi gia công, 3 có mẫu riêng | Trang 1 đủ 20 dòng, 3 dòng *Mẫu riêng*, còn lại *Mặc định* |
| P12 | Chuỗi chứng từ đơn mua sau khi tách hàm ghi tệp nén | Bài kiểm cũ xanh không sửa: `test_bao_mat_tai_tep.py`, `test_pham_vi_dinh_kem_b08.py`, `test_nhat_ky_lop_may_cr312.py` |

## 11. Câu hỏi cho A1

Q1 tới Q4 A1 đã chốt ngày 26/12/2026: Q1 **B**, Q2 **A**, Q3 **B**, Q4 **A**. Q5 tới Q7 chưa chốt, làm theo A.

- **Q1.** Số thùng khi số gửi không chia hết quy cách: A làm tròn lên (5.020 gói, 100 gói một thùng ra 51 thùng) / B ghi thùng và lẻ (50 thùng 20 gói).
- **Q2.** Đơn chưa đủ duyệt: A in được nhưng có chữ *BẢN NHÁP* / B khóa nút *In*.
- **Q3.** Năm cột vật tư bao bì: A ghi tên tệp và có nút *Tải bộ gửi nơi gia công* (tệp nén) ở chân hộp xem trước *In* ngay lát 1, là một chỗ khác bản mẫu / B chỉ ghi tên tệp, không thêm nút.
- **Q4.** Mẫu riêng chỉ chỗ điền bằng: A khóa gõ trong ô `{{so_don}}` (dễ cho nhân viên văn phòng) / B tên ô của Excel như câu chữ plan mục 9.
- **Q5.** Danh sách nhận hàng: A tách theo lô, thêm cột *Số lô* (khác bản mẫu, mục 7) / B mỗi dòng đơn một dòng, ngày sản xuất mới nhất, đúng 10 cột của bản mẫu.
- **Q6.** Hộp cấu hình mẫu: A bỏ ô tick 18 cột của bản mẫu, thay bằng phần chỉ xem *Cột trong bảng sản phẩm* đọc từ tệp mẫu (mục 6.5) / B giữ ô tick, máy chỉ điền cột được tick (mẫu riêng phải có đủ khóa của mọi cột tick).
- **Q7.** Loại tệp *Mockup* ở mức đơn: A giữ cho tệp chung không theo dòng, bản in ghi *Theo tệp đính kèm* khi dòng không có tệp riêng / B bỏ, mọi thiết kế đính theo dòng.
