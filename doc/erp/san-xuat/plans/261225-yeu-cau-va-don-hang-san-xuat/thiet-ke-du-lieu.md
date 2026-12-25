# Yêu cầu và Đơn hàng sản xuất: thiết kế dữ liệu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (A1 Điều phối) | Nháp để chủ dự án xem; Agent 5 rà với mã rồi mới khóa | Cấp số khi bắt đầu lập trình |

Tài liệu này đi cùng [plan](plan.md), [bản mẫu màn hình](ban-mau-man-hinh.html) và [điều kiện xong](dieu-kien-nghiem-thu.md).

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Nguyên tắc](#2-nguyên-tắc)
3. [Toàn cảnh các bảng](#3-toàn-cảnh-các-bảng)
4. [Các bảng mới](#4-các-bảng-mới)
5. [Bảng có sẵn dùng lại](#5-bảng-có-sẵn-dùng-lại)
6. [Số cộng sẵn và cách giữ cho đúng](#6-số-cộng-sẵn-và-cách-giữ-cho-đúng)
7. [Từ lần nhập tới phiếu kho](#7-từ-lần-nhập-tới-phiếu-kho)
8. [Index đối chiếu với ô lọc](#8-index-đối-chiếu-với-ô-lọc)
9. [Vì sao mở rộng được](#9-vì-sao-mở-rộng-được)
10. [Khi dữ liệu lớn](#10-khi-dữ-liệu-lớn)
11. [Điểm phải rà với mã và câu còn mở](#11-điểm-phải-rà-với-mã-và-câu-còn-mở)

---

## 1. Mục đích

Chỉ ra dữ liệu của hai chứng từ mới nằm ở những bảng nào, cột nào, nối với nhau và với phần đang có (kho, duyệt, sản phẩm, công nợ) ra sao. Ba yêu cầu của chủ dự án: **tổng quát**, **sau này mở rộng được**, **dữ liệu lớn không sao**.

Bản này do A1 dựng sau khi đọc mã của Đơn mua hàng, phiếu kho, luồng duyệt và danh mục sản phẩm ngày 25/12/2026. Agent 5 rà lại từng cột với mã trước khi khóa.

## 2. Nguyên tắc

**Theo luật đang có của ERP** (đã ghi ở `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` và `chung-dat-ten-va-quy-uoc.md`), không tự đặt luật mới:

| Luật | Áp vào đây |
|---|---|
| Tên bảng có tiền tố `tab_`, số ít, chữ thường nối gạch dưới | Mọi bảng mới bắt đầu bằng `tab_production_` |
| Khóa chính là số nguyên lớn tự tăng; mọi bảng có ngày tạo, người tạo, ngày sửa, người sửa | Dùng khuôn chung `AuditMixin`; hai bảng chứng từ thêm khuôn xóa mềm |
| Trạng thái lưu bằng **số** kèm bảng mã, không lưu chữ | Mọi trạng thái, loại ở đây là số |
| Cột nối là id có khóa ngoài thật; chưa có thì để trống; chép thêm `product_code` | Mọi cột `_id` trỏ bảng khác đều có khóa ngoài |
| Quan hệ chưa chắc là một-nhiều thì làm bảng nối nhiều-nhiều ngay | Dòng đơn nối dòng yêu cầu qua một bảng nối |
| Số lượng `DECIMAL(18,3)`, đơn giá `DECIMAL(18,4)`, tiền `DECIMAL(18,2)`, ngày là kiểu ngày | Giữ nguyên |
| Kiểm pháp lý chỉ cảnh báo, không chặn | Không có ràng buộc dữ liệu nào chặn nghiệp vụ |
| Mỗi phiếu kho phải trỏ về chứng từ gốc | Phiếu kho của đơn trỏ về đơn và lần nhập |

**Ba điều làm thêm để đạt yêu cầu của chủ dự án:**

1. **Phần hay đổi thì để thành danh mục, không đóng cứng thành cột.** Bảy bộ phận duyệt và các ô từng bộ phận ghi là thứ dễ đổi nhất (sheet của phòng đã đổi nhiều lần). Nên bộ phận là một bảng danh mục, các ô của bộ phận là một bảng khai báo; thêm bộ phận hay thêm ô không phải sửa cấu trúc.
2. **Số hay xem thì cộng sẵn.** Danh sách chỉ đọc các cột đã cộng sẵn trên dòng và trên đầu chứng từ, không cộng lại từ bảng lần nhập mỗi lần mở.
3. **Mỗi ô lọc trên màn hình có một index tương ứng** (mục 8).

## 3. Toàn cảnh các bảng

Chín bảng mới, chia ba cụm:

| Cụm | Bảng | Một dòng của bảng là gì |
|---|---|---|
| Yêu cầu | `tab_production_request` | Một yêu cầu sản xuất |
| | `tab_production_request_line` | Một sản phẩm trong yêu cầu |
| Đơn hàng | `tab_production_order` | Một đơn hàng sản xuất |
| | `tab_production_order_line` | Một sản phẩm trong đơn |
| | `tab_production_order_line_request` | Một mối nối: dòng đơn này làm bao nhiêu cho dòng yêu cầu kia |
| | `tab_production_receipt` | Một lần nhập kho của một dòng đơn (một dòng trong bảng gõ như Excel) |
| | `tab_production_status_log` | Một lần đơn đổi trạng thái |
| Bộ phận | `tab_production_dept`, `tab_production_dept_field` | Một bộ phận duyệt; một ô mà bộ phận phải ghi |
| | `tab_production_order_dept_info` | Phần một bộ phận ghi cho một dòng đơn |

Cách chúng nối nhau, đọc từ trên xuống:

```text
tab_production_request  1 ── n  tab_production_request_line
                                        │ n
                                        │        (bảng nối nhiều-nhiều, có số lượng)
                                        │ n
tab_production_order    1 ── n  tab_production_order_line ── n  tab_production_order_dept_info ── tab_production_dept
        │                               │ 1
        │ 1                             │ n
        n                       tab_production_receipt ──(0..1)── tab_stock_doc (phiếu kho, đã có)
tab_production_status_log
```

Bảng đã có được dùng lại, không tạo mới: phiếu kho, kho, sản phẩm, nơi gia công (nhà cung cấp có cờ gia công), thương hiệu, công ty, luồng duyệt, tệp đính kèm, trao đổi, nhật ký thao tác, công nợ phải trả, yêu cầu thanh toán.

## 4. Các bảng mới

Ký hiệu cột *Bắt buộc*: **có** là không được trống; *không* là được trống. Mọi bảng đều có sẵn `id`, `created_at`, `created_by`, `updated_at`, `updated_by`, không nhắc lại.

### 4.1 `tab_production_request`: yêu cầu sản xuất

Có thêm khuôn xóa mềm (`is_deleted`, `deleted_at`, `deleted_by`).

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `code` | chữ 30, duy nhất | có | Số yêu cầu, máy cấp theo id như phiếu kho, ví dụ `YCSX00012` |
| `company_id` | id tới `tab_company` | có | Công ty của yêu cầu |
| `brand_id` | id tới `tab_product_brand` | không | Thương hiệu |
| `request_date` | ngày | có | Ngày lập |
| `requester_id` | id nhân sự | có | Người lập |
| `department_id` | id phòng | có | Phòng của người lập, dùng để giới hạn ai thấy |
| `status` | số nhỏ | có | 1 nháp, 2 chờ duyệt, 3 đã duyệt, 4 bị trả lại, 5 đã hủy |
| `progress` | số nhỏ | có | Máy tính: 0 chưa tới, 1 chờ lên đơn, 2 đang thực hiện, 3 hoàn thành |
| `has_blocked_order` | đúng sai | có | Máy tính: có đơn liên kết đang Tạm ngưng, Bổ sung Pháp lý hoặc Chờ phương án (nút lọc *Đang vướng*) |
| `received_pct` | số 5,2 | có | Máy tính: phần trăm đã nhận về, cho thanh tiến độ ở danh sách |
| `approved_at` | ngày giờ | không | Lúc được duyệt |
| `note` | chữ 500 | có | Ghi chú |
| `decision_reason` | chữ 500 | có | Lý do trả lại hoặc hủy |

### 4.2 `tab_production_request_line`: sản phẩm trong yêu cầu

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `request_id` | id tới `tab_production_request`, xóa theo | có | Yêu cầu chứa dòng |
| `line_no` | số nhỏ | có | Thứ tự dòng |
| `product_id` | id tới `tab_product` | có | Mã thành phẩm |
| `product_code` | chữ 50 | có | Chép mã hàng để tìm nhanh và in |
| `unit_id` | id tới `tab_unit` | có | Đơn vị lẻ (gói, chai) |
| `pack_size` | số nguyên | có | Số đơn vị lẻ một thùng, **chép lại lúc lập** vì quy cách không nằm trên bảng sản phẩm |
| `qty_carton` | số lượng | có | Số thùng Kinh doanh yêu cầu |
| `qty` | số lượng | có | Số đơn vị lẻ, bằng số thùng nhân quy cách |
| `need_date` | ngày | có | Ngày yêu cầu sẵn kho nơi gia công |
| `wish_processor_id` | id tới `tab_supplier` | không | Nơi gia công Kinh doanh đề xuất |
| `request_kind` | chữ 50 | có | Loại yêu cầu, ghi *Mới* hoặc *Xử lý*. **Tạm là ô chữ theo ý chủ dự án**, sau này đổi kiểu |
| `bdm_btp_code` | chữ 50 | có | Mã BDM BTP Kinh doanh chọn |
| `label_plan_ref` | chữ 100 | có | Đã dự trù nhãn, mã yêu cầu |
| `semi_plan_ref` | chữ 100 | có | Đã dự trù BTP, mã yêu cầu |
| `other_material_note` | chữ 500 | có | Vật tư khác |
| `customer_material_note` | chữ 500 | có | NVL khách mang qua |
| `label_approval` | số nhỏ | có | Nơi gia công duyệt nhãn: 0 chưa, 1 đã duyệt |
| `packaging_survey` | số nhỏ | có | Khảo sát VTBB: 0 chưa, 1 đã khảo sát |
| `min_sale_price` | đơn giá | không | Giá bán thấp nhất theo CSBH. **Chỉ ghi nhận**, không kiểm, không ràng buộc |
| `note` | chữ 500 | có | Yêu cầu khác |
| `qty_ordered` | số lượng | có | Máy cộng: đã lên đơn (bỏ đơn đã hủy) |
| `qty_produced` | số lượng | có | Máy cộng: nơi gia công đã làm |
| `qty_received` | số lượng | có | Máy cộng: đã nhận về |
| `is_open` | đúng sai | có | Máy tính: còn số chưa lên đơn (cho thẻ *Chờ lên đơn*) |
| `extra` | JSON | không | Chỗ để thêm ô chỉ ghi nhận sau này mà chưa cần sửa bảng. Ô nào cần lọc hay sắp xếp thì không để ở đây |

### 4.3 `tab_production_order`: đơn hàng sản xuất

Có thêm khuôn xóa mềm.

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `code` | chữ 30, duy nhất | có | Số đơn, ví dụ `DHSX00031` |
| `company_id` | id tới `tab_company` | có | Công ty của đơn |
| `processor_id` | id tới `tab_supplier` | có | Nơi gia công thực tế, cả đơn một nơi |
| `order_date` | ngày | có | Ngày đơn |
| `owner_id` | id nhân sự | có | Người phụ trách |
| `approval_state` | số nhỏ | có | 1 chưa gửi duyệt, 2 đang duyệt, 3 đủ duyệt, 4 bị trả lại, 5 bị từ chối |
| `approved_at` | ngày giờ | không | Ngày nội bộ duyệt đủ điều kiện |
| `status` | số nhỏ | có | Một trong 18 trạng thái; mã cách nhau 10 đơn vị để chen thêm được |
| `status_mode` | số nhỏ | có | 1 máy tự đặt, 2 đặt tay |
| `status_reason` | chữ 500 | có | Lý do khi đặt tay |
| `status_set_by`, `status_set_at` | id nhân sự, ngày giờ | không | Ai đặt tay, lúc nào |
| `sent_date` | ngày | không | Ngày gửi đơn cho nơi gia công |
| `send_delay_days` | số nhỏ | không | Máy tính lúc ghi ngày gửi: số ngày từ ngày đơn tới ngày gửi (cho cảnh báo) |
| `material_ready_date` | ngày | không | Ngày nơi gia công xác nhận đủ NVL |
| `expected_date` | ngày | không | Ngày dự kiến nơi gia công có hàng |
| `last_receipt_date` | ngày | không | Máy tính: ngày nhập kho gần nhất |
| `closed_at` | ngày giờ | không | Lúc đóng đơn |
| `close_reason` | chữ 500 | có | Lý do đóng khi nhận thiếu |
| `plan_change_note` | chữ 1000 | có | Diễn giải biến động kế hoạch sản xuất |
| `processor_note` | chữ 500 | có | Ghi chú nơi gia công |
| `note` | chữ 500 | có | Ghi chú của đơn |
| `split_from_id` | id tới chính bảng này | không | Đơn gốc, khi đơn này sinh ra do tách |
| `line_count` | số nhỏ | có | Máy cộng: số dòng |
| `qty_ordered_total`, `qty_produced_total`, `qty_received_total` | số lượng | có | Máy cộng, cho ba cột số ở danh sách |
| `amount_payable`, `amount_paid` | tiền | có | Máy cộng, cho thẻ công nợ và lọc còn nợ về sau |

### 4.4 `tab_production_order_line`: sản phẩm trong đơn

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_id` | id tới `tab_production_order`, xóa theo | có | Đơn chứa dòng |
| `line_no` | số nhỏ | có | Thứ tự dòng |
| `product_id`, `product_code` | id tới `tab_product`, chữ 50 | có | Mã thành phẩm |
| `unit_id`, `pack_size` | id tới `tab_unit`, số nguyên | có | Đơn vị lẻ và quy cách thùng, chép lúc lập |
| `qty_ordered` | số lượng | có | Số đặt. Sửa được cả sau khi đã gửi, có nhật ký |
| `qty_sample` | số lượng | có | Số mẫu Lab |
| `unit_price` | đơn giá | không | Đơn giá gia công, không bắt buộc |
| `qty_produced`, `qty_invoiced`, `qty_received`, `qty_returned` | số lượng | có | Máy cộng từ các lần nhập đã vào sổ |
| `note` | chữ 500 | có | Ghi chú dòng |
| `extra` | JSON | không | Như ở dòng yêu cầu |

Số gửi nơi gia công bằng số đặt cộng số mẫu; số còn lại chưa sản xuất bằng số gửi trừ số đã làm. Hai số này tính lúc đọc, không lưu.

### 4.5 `tab_production_order_line_request`: nối dòng đơn với dòng yêu cầu

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_line_id` | id tới `tab_production_order_line`, xóa theo | có | Dòng đơn |
| `request_line_id` | id tới `tab_production_request_line` | có | Dòng yêu cầu |
| `qty` | số lượng | có | Dòng đơn này làm bao nhiêu cho dòng yêu cầu kia |

Duy nhất theo cặp (`order_line_id`, `request_line_id`).

Giai đoạn này mỗi dòng đơn chỉ nối một dòng yêu cầu, màn hình không cho nối nhiều. Làm sẵn thành bảng nối để sau này gộp hai yêu cầu cùng mã vào một dòng đơn, hoặc một dòng đơn bù cho nhiều yêu cầu, mà không phải sửa cấu trúc. Ví dụ: yêu cầu 12 cần 5.000 gói mã A, yêu cầu 15 cần 2.000 gói mã A; sau này một dòng đơn 7.000 gói nối hai dòng yêu cầu với số 5.000 và 2.000.

Dòng đơn không từ yêu cầu nào thì không có dòng nối.

### 4.6 `tab_production_receipt`: lần nhập kho của dòng đơn

Mỗi dòng trong bảng *Nhập kho nhiều lần* ở popup là một dòng của bảng này. Tương đương bảng lần giao hàng của Đơn mua hàng.

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_id` | id tới `tab_production_order` | có | Chép từ dòng, để lọc theo đơn không phải nối |
| `order_line_id` | id tới `tab_production_order_line` | có | Dòng đơn |
| `receipt_no` | số nhỏ | có | Lần thứ mấy |
| `kind` | số nhỏ | có | 1 nhập thành phẩm, 2 nhập mẫu, 3 nhập dư, 4 nhận về kho, 5 trả hàng. Để dành 6, 7 cho xuất xử lý, nhập sau xử lý |
| `doc_date` | ngày | có | Ngày |
| `qty` | số lượng | có | Số lượng lẻ |
| `from_warehouse_id`, `to_warehouse_id` | id tới `tab_warehouse` | không | Kho xuất, kho nhận, máy điền theo loại |
| `lot_no` | chữ 50 | có | Mã lô |
| `mfg_date`, `exp_date` | ngày | không | Ngày sản xuất; hạn sử dụng máy tính rồi lưu |
| `invoice_no`, `invoice_date` | chữ 50, ngày | có, không | Hóa đơn của lần nhập |
| `lab_request_code` | chữ 50 | có | Mã yêu cầu test mẫu Lab |
| `lab_sent_date`, `lab_reply_date` | ngày | không | Ngày gửi mẫu, ngày Lab phản hồi |
| `lab_result` | số nhỏ | có | 0 chưa có, 1 đạt, 2 không đạt |
| `lab_resolved` | đúng sai | có | Đã có phương án khi không đạt |
| `vehicle_no`, `driver_name` | chữ 30, chữ 100 | có | Biển số, tài xế |
| `note` | chữ 500 | có | Ghi chú |
| `state` | số nhỏ | có | 1 đã ghi, chưa vào sổ kho; 2 đã vào sổ; 3 đã hủy; 4 vào sổ lỗi |
| `stock_doc_id` | id tới `tab_stock_doc` | không | Phiếu kho hiện hành của lần nhập |
| `sync_error` | chữ 500 | có | Lỗi khi lập phiếu kho, để người dùng thấy và xử lý |

Lần nhập bị bỏ thì giữ dòng, đổi `state` sang đã hủy; không xóa.

### 4.7 `tab_production_status_log`: nhật ký trạng thái đơn

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_id` | id tới `tab_production_order`, xóa theo | có | Đơn |
| `from_status`, `to_status` | số nhỏ | có | Từ trạng thái nào sang trạng thái nào |
| `mode` | số nhỏ | có | 1 máy tự đặt, 2 đặt tay, 3 trả về tự động |
| `reason` | chữ 500 | có | Lý do khi đặt tay |
| `actor_id` | id nhân sự | không | Người đổi; trống khi máy tự đặt |

Có bảng riêng thay vì chỉ dựa vào nhật ký thao tác chung, vì sau này phòng sẽ cần biết đơn nằm ở mỗi trạng thái bao lâu, và đó cũng là dữ liệu để viết luật tự động cho mười hai trạng thái đang đổi tay.

### 4.8 `tab_production_dept` và `tab_production_dept_field`: bộ phận duyệt và các ô của bộ phận

`tab_production_dept`:

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `code` | chữ 20, duy nhất | có | Mã bộ phận, cũng là tên nhánh trên Luồng phê duyệt |
| `name` | chữ 100 | có | Tên hiện trên màn hình |
| `stage` | số nhỏ | có | 1 duyệt trước (Pháp lý), 2 duyệt cùng lúc |
| `state_set` | số nhỏ | có | Bộ giá trị trạng thái: 1 bộ chung (Chờ duyệt, Duyệt, Hủy, Chưa đủ TT duyệt), 2 bộ của Nguyên liệu (Đủ tồn, Chuyển kho, Mua, Tồn NCC, Chờ phối BTP) |
| `sort_order` | số nhỏ | có | Thứ tự hiện |
| `is_active` | đúng sai | có | Còn dùng |

`tab_production_dept_field`:

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `dept_id` | id tới `tab_production_dept` | có | Bộ phận |
| `field_key` | chữ 50 | có | Khóa của ô, không đổi |
| `label` | chữ 150 | có | Nhãn hiện trên màn hình |
| `data_type` | số nhỏ | có | 1 chữ, 2 ngày, 3 số, 4 chọn |
| `options` | JSON | không | Danh sách lựa chọn khi là ô chọn |
| `sort_order` | số nhỏ | có | Thứ tự |
| `is_active` | đúng sai | có | Còn dùng |

Duy nhất theo cặp (`dept_id`, `field_key`). Bảy bộ phận và khoảng 35 ô ở plan mục 6.4 được nạp sẵn bằng dữ liệu khởi tạo.

### 4.9 `tab_production_order_dept_info`: phần một bộ phận ghi cho một dòng đơn

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_line_id` | id tới `tab_production_order_line`, xóa theo | có | Dòng đơn |
| `dept_id` | id tới `tab_production_dept` | có | Bộ phận |
| `state` | số nhỏ | có | Trạng thái của bộ phận cho dòng |
| `ready_date_internal`, `ready_date_tax` | ngày | không | Ngày đủ nội bộ, ngày đủ thuế. Tách thành cột vì dùng để tính *Ngày đủ NVL* và sẽ dùng cho luật trạng thái |
| `data` | JSON | không | Các ô còn lại, khóa theo `field_key` |
| `locked_at` | ngày giờ | không | Lúc bộ phận duyệt xong; có giá trị là phần này khóa |

Duy nhất theo cặp (`order_line_id`, `dept_id`). Ai duyệt, lúc nào, ý kiến gì không nằm ở đây mà nằm ở Luồng phê duyệt.

## 5. Bảng có sẵn dùng lại

| Việc | Bảng có sẵn | Cách dùng | Cần thêm gì |
|---|---|---|---|
| Phiếu kho của đơn | `tab_stock_doc`, `tab_stock_doc_line` | Phiếu trỏ về đơn bằng `source_type`, `source_id`, `source_code`; dòng phiếu trỏ về lần nhập bằng `source_line_id`. Đúng cách Đơn mua hàng đang làm | Chốt dùng mã nguồn nào: hai mã *yêu cầu sản xuất* và *giao thành phẩm* đã để sẵn, chưa có mã cho đơn hàng sản xuất |
| Lô, ngày sản xuất, hạn dùng | `tab_stock_lot` | Lần nhập có `lot_no`; khi lập phiếu kho máy tìm hoặc tạo lô | Không |
| Kho tại nơi gia công | `tab_warehouse` (loại nơi gia công, có `supplier_id`) | Máy chọn ngăn *Dùng được* của kho thuộc nơi gia công của đơn | Không |
| Nơi gia công | `tab_supplier` có cờ gia công | `processor_id`, `wish_processor_id` trỏ tới | Không |
| Sản phẩm, đơn vị, thương hiệu, công ty | `tab_product`, `tab_unit`, `tab_product_brand`, `tab_company` | Trỏ bằng id | Không |
| Duyệt | Các bảng của Luồng phê duyệt; chứng từ nối bằng tên loại và id | Khai hai loại `production_request`, `production_order` | Phần mở rộng nhiều nhánh cùng lúc (gói G1), có thiết kế riêng |
| Tệp, trao đổi, lịch sử thao tác | `tab_file_link`, `tab_comment`, `tab_audit_log` | Khai hai loại chứng từ mới | Ba bảng này chỉ có index rời trên loại và trên id; khi dữ liệu lớn cần index ghép hai cột. Đây là bảng dùng chung, đề nghị làm thành một thay đổi riêng |
| Công nợ | `tab_payable`, `tab_payment_request`, `tab_payment_request_line` | Mỗi lần nhập thành phẩm có đơn giá sinh một khoản phải trả trỏ về lần nhập | Loại nguồn mới; `tab_payable` chưa có index trên cặp loại tham chiếu và id tham chiếu, dòng yêu cầu thanh toán chưa có index trên khoản phải trả. Cũng là bảng dùng chung, làm riêng |
| Quyền | Sổ quyền và các sổ đăng ký đi kèm | Hai khóa quyền mới, thêm một khóa cho đơn giá gia công | Theo hướng dẫn thêm loại chứng từ mới của repo |

## 6. Số cộng sẵn và cách giữ cho đúng

Các cột ghi *máy cộng* hoặc *máy tính* ở mục 4 chỉ được ghi bởi **một** hàm tính lại, không ai gán tay. Chuỗi tính đi một chiều:

```text
lần nhập đổi  →  tính lại dòng đơn  →  tính lại đầu đơn và trạng thái  →  tính lại dòng yêu cầu  →  tính lại đầu yêu cầu
```

- Mỗi bước tính lại **từ gốc** cho đúng một dòng (cộng lại các lần nhập của dòng đó), không cộng dồn chênh lệch. Cộng dồn nhanh hơn nhưng sai một lần là sai mãi.
- Chạy trong cùng một giao dịch với thay đổi gây ra nó.
- Có lệnh tính lại toàn bộ để đối chiếu; kết quả phải trùng với số đang lưu.

Đây là cách Đơn mua hàng đang làm với số đã nhận của dòng.

## 7. Từ lần nhập tới phiếu kho

Màn hình cho gõ thoải mái rồi mới hỏi xác nhận. Dữ liệu đi như sau:

1. Người dùng gõ trong popup: chưa lưu gì.
2. Bấm *Xác nhận*: máy lưu các dòng vào `tab_production_receipt` với `state` = đã ghi, chưa vào sổ. Bước này luôn thành công nếu dữ liệu hợp lệ.
3. Ngay sau đó máy lập phiếu kho cho từng dòng và ghi `stock_doc_id`, `state` = đã vào sổ. Phiếu kho lập không được (ví dụ kỳ kho đã khóa) thì dòng ở `state` = vào sổ lỗi kèm lý do; người dùng thấy ngay trên cột *Sổ kho* và bấm làm lại được. Số của đơn chỉ cộng các lần nhập **đã vào sổ**.
4. Sửa một lần nhập đã vào sổ: **không sửa phiếu kho tại chỗ**, vì phiếu đã vào sổ không được sửa. Theo đúng cách Đơn mua hàng đang làm: số tăng thì lập thêm phiếu cho phần chênh; số giảm hoặc đổi lô, đổi ngày thì hủy phiếu cũ (sinh phiếu đảo) rồi lập phiếu mới. Riêng số hóa đơn và ngày hóa đơn sửa được thẳng trên phiếu.
5. Bỏ một lần nhập: hủy phiếu kho của nó, dòng chuyển `state` = đã hủy.

Vì vậy câu hỏi trên màn hình ghi *tạo n phiếu, cập nhật m phiếu, hủy k phiếu* là nói theo cách người dùng hiểu; bên dưới *cập nhật* có thể là hủy rồi lập lại.

## 8. Index đối chiếu với ô lọc

Tên index theo mẫu của ERP: `ix_tab_<bảng>_<mục đích>`, duy nhất là `uq_tab_<bảng>_<mục đích>`.

| Bảng | Index (các cột theo thứ tự) | Phục vụ |
|---|---|---|
| `tab_production_request` | duy nhất `code` | Tìm theo số yêu cầu |
| | `company_id`, `status`, `request_date` | Lọc công ty, trạng thái, khoảng ngày; sắp theo ngày |
| | `company_id`, `progress`, `request_date` | Lọc Chờ lên đơn, Đang thực hiện, Hoàn thành |
| | `requester_id`, `request_date` | Lọc người lập; phạm vi của Kinh doanh |
| | `department_id`, `request_date` | Phạm vi theo phòng |
| | `brand_id` | Lọc thương hiệu |
| | `has_blocked_order` | Nút Đang vướng |
| `tab_production_request_line` | duy nhất `request_id`, `line_no` | Mở chi tiết yêu cầu |
| | `product_id` | Tìm theo mã hàng |
| | `is_open`, `need_date` | Thẻ Chờ lên đơn, sắp theo ngày cần |
| | `wish_processor_id` | Lọc nơi gia công mong muốn |
| `tab_production_order` | duy nhất `code` | Tìm theo số đơn |
| | `company_id`, `status`, `order_date` | Lọc trạng thái, khoảng ngày |
| | `processor_id`, `order_date` | Lọc nơi gia công |
| | `owner_id`, `status` | Lọc người phụ trách |
| | `approval_state`, `order_date` | Nút Đang duyệt |
| | `status_mode` | Nút Đặt tay |
| | `sent_date`, `order_date` | Cảnh báo cho đơn chưa gửi; sắp theo ngày gửi |
| | `send_delay_days` | Cảnh báo cho đơn đã gửi |
| | `expected_date` | Sắp theo dự kiến có hàng |
| | `split_from_id` | Tìm đơn tách ra từ một đơn |
| `tab_production_order_line` | duy nhất `order_id`, `line_no` | Mở chi tiết đơn |
| | `product_id` | Tìm theo mã hàng |
| `tab_production_order_line_request` | duy nhất `order_line_id`, `request_line_id` | Từ dòng đơn ra yêu cầu |
| | `request_line_id` | Từ dòng yêu cầu ra các đơn (thẻ Đơn liên kết, tiến độ) |
| `tab_production_receipt` | `order_line_id`, `receipt_no` | Mở popup dòng |
| | `order_id`, `doc_date` | Thẻ Nhập kho của đơn |
| | `doc_date` | Màn Tiến độ lọc theo ngày phiếu |
| | `state` | Tìm lần nhập chưa vào sổ hoặc lỗi |
| | `stock_doc_id` | Từ phiếu kho ra lần nhập |
| | `lot_no`; `invoice_no` | Tìm theo lô, theo hóa đơn |
| `tab_production_status_log` | `order_id`, `created_at` | Lịch sử trạng thái của đơn |
| | `to_status`, `created_at` | Báo cáo theo trạng thái về sau |
| `tab_production_order_dept_info` | duy nhất `order_line_id`, `dept_id` | Mở khung ghi của bộ phận |
| | `dept_id`, `state` | Tìm dòng mà một bộ phận chưa đạt |

Cảnh báo *Lưu ý* và *Trễ đơn* không lưu thành cột vì với đơn chưa gửi nó đổi theo ngày hôm nay. Câu lọc là: đơn chưa gửi có ngày đơn cũ hơn ngưỡng, hoặc đơn đã gửi có `send_delay_days` lớn hơn ngưỡng. Cả hai vế đều có index.

Tìm theo chữ ở ô tìm: tìm theo đầu mã (số đơn, mã hàng) dùng được index; tìm theo giữa chuỗi thì không. Bản đầu làm như các danh sách khác của ERP; nếu chậm thì chuyển sang tìm theo đầu chuỗi.

## 9. Vì sao mở rộng được

| Sau này cần | Làm thế nào, có phải sửa cấu trúc không |
|---|---|
| Thêm bộ phận duyệt thứ tám | Thêm một dòng ở danh mục bộ phận và một nhánh trên Luồng phê duyệt. Không sửa cấu trúc |
| Thêm một ô cho bộ phận Pháp lý | Thêm một dòng ở bảng khai báo ô. Không sửa cấu trúc |
| Một ô của bộ phận cần lọc hoặc báo cáo | Tách ô đó thành cột thật, như đã làm với hai ngày đủ. Một migration nhỏ |
| Thêm trạng thái thứ mười chín | Thêm một mã (các mã cách nhau 10 nên chen được vào giữa). Không sửa cấu trúc |
| Bật tự động cho một trạng thái đang đổi tay | Thêm một hàm luật. Không sửa cấu trúc |
| Gộp nhiều yêu cầu vào một dòng đơn | Bảng nối đã cho phép. Chỉ sửa màn hình |
| Luồng xử lý lại hàng sự cố | `request_kind` đổi từ chữ sang mã; thêm hai loại lần nhập 6, 7 đã để dành; thêm cột trỏ sự cố và đơn gốc |
| Thêm ô chỉ ghi nhận trên dòng | Để vào `extra`. Không sửa cấu trúc |
| Mẫu in riêng từng nơi gia công (lát 2) | Thêm một bảng nhỏ: nơi gia công, tệp mẫu, cấu hình cột |
| Giao kho thật cho bộ phận kho | Không đổi dữ liệu, chỉ đổi quyền |

## 10. Khi dữ liệu lớn

Ước lượng để thiết kế: 100.000 đơn, 300.000 dòng đơn, 1.000.000 lần nhập. Thực tế của phòng nhỏ hơn nhiều; thiết kế theo mức này để không phải làm lại.

- **Danh sách không cộng lại.** Mọi số ở danh sách là cột cộng sẵn; mở danh sách chỉ đọc một bảng theo index, phân trang ở máy chủ.
- **Trang chi tiết tải từng phần.** Gói chính là đầu chứng từ và các dòng (vài chục dòng). Lần nhập, duyệt, tệp, trao đổi, lịch sử, công nợ mỗi thứ một đường gọi riêng, khớp với cách màn hình tải từng thẻ.
- **Màn Tiến độ** đọc bảng lần nhập nối dòng đơn nối đơn. Lọc luôn bắt đầu từ bảng đơn theo index rồi mới nối xuống. Phân trang theo vị trí như các màn khác; nếu trang sâu chậm thì đổi sang phân trang theo mốc id.
- **Bảng nhật ký thao tác chung** đã chia theo năm sẵn.
- **Dữ liệu JSON** (phần bộ phận ghi, `extra`) không dùng để lọc hay sắp xếp, nên không làm chậm danh sách.
- **Đơn cũ**: chưa cần chuyển kho lưu trữ. Khi cần, đơn đã đóng quá một số năm có thể chuyển sang bảng lưu trữ mà không đổi cấu trúc.
- **Xuất Excel** đọc theo từng lô vài nghìn dòng, không tải hết vào bộ nhớ; quá 10.000 dòng thì chạy nền.

## 11. Điểm phải rà với mã và câu còn mở

Agent 5 rà trước khi khóa:

1. Cột id nhân sự (`requester_id`, `owner_id`, `actor_id`): các bảng hiện có để id nhân sự không có khóa ngoài. Theo luật mới hay theo thói quen cũ.
2. Mã nguồn của phiếu kho: dùng hai mã đã để sẵn hay thêm mã riêng cho đơn hàng sản xuất.
3. Phần bộ phận ghi: ERP đã có một bộ thuộc tính dùng chung cho sản phẩm (bảng giá trị thuộc tính trỏ theo loại nguồn và id nguồn). Dùng lại bộ đó hay giữ ba bảng riêng ở mục 4.8 và 4.9. A1 nghiêng về bảng riêng vì gọn và đúng nghiệp vụ, nhưng phải cân nhắc.
4. Hàng chờ lập phiếu kho: Đơn mua hàng có một bảng hàng chờ riêng gắn chặt với đơn mua. Dùng cột `state` trên lần nhập như ở đây có đủ không, hay cần bảng hàng chờ tương tự.
5. Số yêu cầu, số đơn cấp theo id (như đơn mua, phiếu kho) hay theo dãy số riêng.
6. Lập phiếu kho cho năm loại lần nhập dùng loại nhập xuất nào trong danh mục; loại nào còn thiếu (nhập mẫu, trả hàng cho nơi gia công).
7. Ba index ghép cho bảng dùng chung ở mục 5: tách thành thay đổi riêng, có ảnh hưởng dữ liệu đang chạy nên chủ dự án chọn thời điểm.

Chờ chủ dự án:

- Xem cấu trúc này có đúng ý *tổng quát, mở rộng được* không, nhất là cụm bộ phận (mục 4.8, 4.9) và bảng nối (mục 4.5).
