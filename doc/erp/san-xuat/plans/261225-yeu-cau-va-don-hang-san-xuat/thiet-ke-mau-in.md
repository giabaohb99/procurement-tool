# Thiết kế: Mẫu in đơn hàng, Danh sách hàng cần nhận, xuất bộ hồ sơ

| Bản | Ngày | Người viết | Người rà | Trạng thái |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | Agent 3 | Agent 2 | Bản phác cổng 1 (gói G6), chưa lập trình. Viết sau khi đọc `app/core/export_xlsx.py`, `app/modules/attachment/controller.py` (chuỗi chứng từ, tệp nén), `app/core/document_types.py`, `app/modules/labor_contract/docx_engine.py` tại commit 247f1ccff |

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

Phòng Sản xuất hôm nay chép tay các dòng đơn sang sheet *GỬI ĐƠN NCC* rồi gửi nơi gia công, và lập *DS NHẬN HÀNG* khi cho xe đi lấy hàng. Trên ERP, hai tờ đó phải ra **từ chính dữ liệu của đơn** bằng một nút, không gõ lại.

Ví dụ: đơn DHSX-0001 gửi nơi gia công X, hai dòng: mã A 50 thùng, mã B 30 thùng, mỗi thùng 100 gói, mã A có 20 gói mẫu Lab. Bấm *In đơn* ra tệp `DHSX-0001-don-gui-ncc.xlsx`: đầu đơn, bảng hai dòng 18 cột, ô *số lượng thành phẩm kể cả mẫu* của mã A là 5.020, của mã B là 3.000.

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

Khóa dòng (lặp mỗi dòng đơn), đúng 18 cột của plan mục 18.5:

| # | Khóa | Nhãn | Lấy từ |
|---|---|---|---|
| 1 | `ma_san_pham` | Mã sản phẩm | Danh mục Sản phẩm |
| 2 | `ten_san_pham` | Tên sản phẩm | Danh mục |
| 3 | `ten_phap_ly` | Tên pháp lý | Danh mục |
| 4 | `cong_thuc` | Công thức | Khối Nguyên liệu của dòng |
| 5 | `mau_btp` | Màu bán thành phẩm | Khối Nguyên liệu |
| 6 | `dvt` | ĐVT | Đơn vị tồn của mã |
| 7 | `quy_cach_thung` | Quy cách thùng | Số đơn vị một thùng |
| 8 | `so_thung` | Số lượng thùng | Số gửi chia quy cách, làm tròn lên |
| 9 | `so_thanh_pham` | Số lượng thành phẩm kể cả mẫu | Số đặt cộng số mẫu Lab (plan mục 7.1 *Số gửi nơi gia công*) |
| 10 | `ngay_san_kho` | Ngày yêu cầu sẵn kho | Dòng yêu cầu |
| 11 | `ghi_chu` | Ghi chú | Dòng đơn |
| 12 | `cau_thanh_noi_bo` | Cấu thành nội bộ | Khối Nguyên liệu và Vật tư bao bì, ghép thành một chuỗi |
| 13 | `cau_thanh_thue` | Cấu thành thuế | Như trên |
| 14 tới 18 | `vtbb_chai`, `vtbb_nap`, `vtbb_nhan`, `vtbb_ndt`, `vtbb_thung` | Chai hoặc xô hoặc can; Nắp; Nhãn hoặc túi; NDT; Thùng | Mục 5 |

Ví dụ ô 8 và 9 của mã A: số đặt 5.000, mẫu 20, số gửi 5.020, quy cách 100, số thùng 51 (50,2 làm tròn lên). Cách làm tròn chốt ở câu Q1.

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

Nút *In đơn* có ở mọi trạng thái của đơn. Đơn chưa đủ duyệt vẫn in được nhưng ô trên cùng ghi *BẢN NHÁP - chưa đủ duyệt* để không gửi nhầm (câu Q2).

Hiệu năng: đơn 50 dòng ra tệp dưới 1 giây, không quá 6 truy vấn.

## 5. Năm cột vật tư bao bì

Trên sheet, năm cột này là link Drive tới tệp thiết kế. Nơi gia công không có tài khoản ERP, nên link tới ERP vô dụng với họ.

Đề xuất (câu Q3, em nghiêng A):

- Tệp thiết kế đính vào **dòng đơn** (entity `production_order_line`) với năm loại tệp mới: `vtbb_chai`, `vtbb_nap`, `vtbb_nhan`, `vtbb_ndt`, `vtbb_thung`, thêm vào `DOCUMENT_TYPES`.
- Ô trên bản in ghi **tên tệp** (nhiều tệp cách nhau dấu chấm phẩy); chưa có tệp thì ghi *Chưa có*.
- **A.** Thêm nút *Tải bộ gửi nơi gia công*: một tệp nén gồm bản in Excel và các tệp thiết kế của các dòng, thư mục theo mã sản phẩm. Người dùng gửi một tệp duy nhất cho nơi gia công, tên tệp trên bản in khớp tên trong tệp nén.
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

`render(order_id, template) -> (bytes, tên tệp, media_type)`. Chỗ gọi (nút *In đơn*) không biết là mẫu mặc định hay mẫu riêng, không biết định dạng: định dạng nào có bộ dựng riêng đăng ký theo `format` (`xlsx` bây giờ; `docx` sau này dùng lại máy Word của hợp đồng lao động). Đây là ý *thêm định dạng khác mà không đổi chỗ gọi* của plan mục 9.

Rủi ro đã biết: `openpyxl.insert_rows` không tự dời ô gộp, định dạng có điều kiện, vùng in. Bộ dựng tự dời ba thứ đó và có bài kiểm với một mẫu có đủ ba (mục 10, P8).

### 6.5 Màn cấu hình (plan mục 12 màn 7)

Danh sách mẫu theo nơi gia công: nơi gia công, loại, tên mẫu, trạng thái kiểm, đang dùng, người sửa cuối. Bấm dòng mở chi tiết: tải tệp gốc, tải lên bản mới, *Kiểm lại*, *Xem trước với đơn thử*, *Xem trước với một đơn thật* (chọn đơn của nơi gia công đó), bật hoặc tắt. Bảng tra khóa (mục 3) hiện ngay trên màn để người làm mẫu chép. Quyền: khóa quyền đơn hàng sản xuất, thao tác *write*.

## 7. Bản in Danh sách hàng hóa cần nhận

Plan mục 12 màn 9 và 18.6. Lập từ một đơn: hàng **còn ở kho nơi gia công**, chưa nhận về.

| Cột | Cách tính |
|---|---|
| Mã hàng, tên sản phẩm, tên pháp lý, ĐVT | Danh mục |
| Ngày sản xuất | Của từng lô đã nhập tại kho nơi gia công |
| Số lượng thùng, số lượng lẻ | `divmod(số còn, quy cách thùng)` |
| Tổng thành phẩm | Số còn |
| Ghi chú | Ô trống để thủ kho ghi tay khi nhận |

*Số còn* của một lô = số đã nhập vào kho nơi gia công cho dòng đơn đó trừ số đã chuyển về kho công ty và số đã trả, theo lô. Nguồn số là phiếu kho của đơn (plan mục 7.2); con số lấy từ hàm tiến độ dòng của Agent 5, bản in **không tự cộng lại** để không lệch số trên đơn. Chỉ in lô có số còn lớn hơn 0.

Ví dụ: mã A nhập tại nơi gia công 3.000 gói lô L1 ngày 02/01 và 2.020 gói lô L2 ngày 05/01, đã nhận về 3.000 gói lô L1. Bản in có một dòng: mã A, lô L2, ngày sản xuất 05/01/2027, 20 thùng 20 gói, tổng 2.020.

Đầu tờ: số đơn, nơi gia công, ngày in, biển số xe và tài xế để trống. Dựng bằng cùng bộ dựng và bộ khóa (thêm khóa `so_lo`, `ngay_san_xuat`, `so_le`), nên lát 2 cũng có mẫu riêng được (loại 2).

## 8. Xuất cả bộ hồ sơ của đơn (lát 2)

Nút *Tải cả bộ hồ sơ (.zip)* trên trang chi tiết đơn. Theo plan mục 9: tệp của đơn, của các yêu cầu liên quan, của các phiếu kho gắn với đơn, chia thư mục theo nguồn.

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

Đường dẫn chốt theo hợp đồng API của Agent 5; tên dưới đây là đề xuất.

| Phương thức, đường | Lát | Trả |
|---|---|---|
| `GET /api/production-orders/{id}/print` | 1 | Tệp Excel đơn gửi nơi gia công (mẫu riêng nếu có, không thì mặc định). Tham số `template=default` để ép mẫu mặc định |
| `GET /api/production-orders/{id}/receiving-list` | 1 | Tệp Excel Danh sách hàng hóa cần nhận |
| `GET /api/production-orders/{id}/supplier-pack` | 1 hoặc 2 theo Q3 | Tệp nén bản in và tệp thiết kế vật tư bao bì |
| `GET /api/production-orders/{id}/bundle` | 2 | Tệp nén cả bộ hồ sơ |
| `GET /api/production-print-templates` | 2 | Danh sách mẫu, lọc theo nơi gia công, loại |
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
| P12 | Chuỗi chứng từ đơn mua sau khi tách hàm ghi tệp nén | Bài kiểm cũ xanh không sửa: `test_bao_mat_tai_tep.py`, `test_pham_vi_dinh_kem_b08.py`, `test_nhat_ky_lop_may_cr312.py` |

## 11. Câu hỏi cho A1

Em nghiêng phương án A ở mọi câu.

- **Q1.** Số thùng khi số gửi không chia hết quy cách: A làm tròn lên (5.020 gói, 100 gói một thùng ra 51 thùng) / B ghi thùng và lẻ (50 thùng 20 gói).
- **Q2.** Đơn chưa đủ duyệt: A in được nhưng có chữ *BẢN NHÁP* / B khóa nút *In đơn*.
- **Q3.** Năm cột vật tư bao bì: A ghi tên tệp và có nút tải bộ gửi nơi gia công (tệp nén) ngay lát 1 / B chỉ ghi tên tệp.
- **Q4.** Mẫu riêng chỉ chỗ điền bằng: A khóa gõ trong ô `{{so_don}}` (dễ cho nhân viên văn phòng) / B tên ô của Excel như câu chữ plan mục 9.
