# Yêu cầu và Đơn hàng sản xuất: thiết kế dữ liệu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (A1 Điều phối) | Nháp để chủ dự án xem; Agent 5 rà với mã rồi mới khóa | Cấp số khi bắt đầu lập trình |
| 0.2 | 26/12/2026 | Agent 5 | Rà với mã erp-v2 376d042b6, trả lời bảy điểm ở mục 11, chờ Agent 3 rà. Những gì đổi so với 0.1 và vì sao: mục 12 | Cấp số khi bắt đầu lập trình |
| 0.3 | 26/12/2026 | Agent 5 | Khớp mã đã lập trình (erp-v2, migration tới `sxdh832`) và plan mục 15 điều 18 tới 42: bốn cột *Bỏ phần còn lại* trên dòng yêu cầu (điều 19), `legacy_code` và `approval_restart` trên đơn (điều 14), đơn đã đóng tính như đơn hủy (điều 41), luật trạng thái yêu cầu theo plan 5.2, 39 ô bộ phận nạp sẵn kèm năm ô vật tư cho mẫu in (điều 25), bảng duyệt đã có cột nhánh (G1) | |

Tài liệu này đi cùng [plan](plan.md), [bản mẫu màn hình](ban-mau-man-hinh.html), [điều kiện xong](dieu-kien-nghiem-thu.md) và [hợp đồng API](hop-dong-api.md).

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
11. [Bảy điểm đã rà với mã](#11-bảy-điểm-đã-rà-với-mã)
12. [Đổi gì so với bản 0.1](#12-đổi-gì-so-với-bản-01)
13. [Câu còn mở](#13-câu-còn-mở)
14. [Công nợ nơi gia công](#14-công-nợ-nơi-gia-công-đã-lập-trình-2612-plan-điều-25-49)

---

## 1. Mục đích

Chỉ ra dữ liệu của hai chứng từ mới nằm ở những bảng nào, cột nào, nối với nhau và với phần đang có (kho, duyệt, sản phẩm, công nợ) ra sao. Ba yêu cầu của chủ dự án: **tổng quát**, **sau này mở rộng được**, **dữ liệu lớn không sao**.

Bản 0.1 do A1 dựng ngày 25/12/2026. Bản 0.2 do Agent 5 rà từng cột với mã ngày 26/12/2026: Đơn mua hàng, phiếu kho và đường đồng bộ phiếu kho với Đơn mua hàng (`stock/po_receipt_sync.py`, `stock/posting_service.py`), Luồng phê duyệt (`approval/`), công nợ, tệp, trao đổi, nhật ký.

## 2. Nguyên tắc

**Theo luật đang có của ERP** (`.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` và `chung-dat-ten-va-quy-uoc.md`), không tự đặt luật mới:

| Luật | Áp vào đây |
|---|---|
| Tên bảng có tiền tố `tab_`, số ít, chữ thường nối gạch dưới | Mọi bảng mới bắt đầu bằng `tab_production_` |
| Khóa chính là số nguyên lớn tự tăng; mọi bảng có ngày tạo, người tạo, ngày sửa, người sửa | Khuôn chung `AuditMixin`; hai bảng đầu chứng từ thêm `SoftDeleteMixin` (`is_deleted`, `deleted_at`, `deleted_by`) như Đơn mua hàng |
| Trạng thái lưu bằng **số** kèm bảng mã, không lưu chữ | Mọi trạng thái, loại ở đây là `SMALLINT` kèm `IntEnum`, khai ở `status_catalog.py` và `code_sets.py`, sinh TypeScript bằng `gen_status_ts.py` |
| Cột nối là id có khóa ngoài thật; chưa có thì để trống (`NULL`, không phải 0); chép thêm `product_code` | Mọi cột `_id` trỏ bảng khác đều có khóa ngoài, kể cả id nhân sự (mục 11, điểm 1) |
| Quan hệ chưa chắc là một-nhiều thì làm bảng nối nhiều-nhiều ngay | Dòng đơn nối dòng yêu cầu qua một bảng nối |
| Số lượng `DECIMAL(18,3)`, đơn giá `DECIMAL(18,4)`, tiền `DECIMAL(18,2)`, ngày là kiểu ngày | Giữ nguyên |
| Kiểm pháp lý chỉ cảnh báo, không chặn | Không có ràng buộc dữ liệu nào chặn nghiệp vụ. Dòng thuộc yêu cầu của công ty khác công ty của đơn cũng chỉ nhắc (plan 0.7, A1 chốt 1) |
| Một sổ kho; phiếu đã xác nhận không sửa, hủy bằng phiếu đảo; mỗi phiếu kho trỏ chứng từ gốc | Phiếu kho của đơn trỏ về đơn, dòng phiếu trỏ về lần nhập; đổi số thì lập phiếu chênh hoặc hủy rồi lập lại (mục 7) |

**Ba điều làm thêm để đạt yêu cầu của chủ dự án:**

1. **Phần hay đổi thì để thành danh mục, không đóng cứng thành cột.** Bộ phận duyệt và các ô từng bộ phận ghi là bảng danh mục và bảng khai báo; thêm bộ phận hay thêm ô không phải sửa cấu trúc.
2. **Số hay xem thì cộng sẵn.** Danh sách chỉ đọc cột đã cộng sẵn trên dòng và trên đầu chứng từ.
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

```text
tab_production_request  1 ── n  tab_production_request_line
                                        │ n
                                        │        (bảng nối nhiều-nhiều, có số lượng)
                                        │ n
tab_production_order    1 ── n  tab_production_order_line ── n  tab_production_order_dept_info ── tab_production_dept
        │                               │ 1
        │ 1                             │ n
        n                       tab_production_receipt ── 0..n ── dòng phiếu kho (tab_stock_doc_line, đã có)
tab_production_status_log
```

Một lần nhập có thể có nhiều phiếu kho theo thời gian: phiếu đầu, phiếu chênh khi tăng số, phiếu đảo và phiếu lập lại khi giảm số (mục 7).

Bảng đã có được dùng lại, không tạo mới: phiếu kho, kho, lô, sản phẩm, nơi gia công (nhà cung cấp có cờ `is_processor`), thương hiệu, công ty, nhân sự, phòng, Luồng phê duyệt, tệp đính kèm, trao đổi, nhật ký thao tác, công nợ phải trả, yêu cầu thanh toán.

## 4. Các bảng mới

Ký hiệu cột *Bắt buộc*: **có** là không được trống; *không* là được trống. Mọi bảng đều có sẵn `id`, `created_at`, `created_by`, `updated_at`, `updated_by`, không nhắc lại. *Id nhân sự* là khóa ngoài tới `tab_employee`, xóa thì chặn (`RESTRICT`).

### 4.1 `tab_production_request`: yêu cầu sản xuất

Có thêm khuôn xóa mềm.

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `code` | chữ 30, duy nhất | có | Số yêu cầu `YCSX` + id 5 chữ số, ví dụ `YCSX00012`. Cấp sau khi ghi lần đầu, như Đơn mua hàng (mục 11, điểm 5) |
| `company_id` | id tới `tab_company` | có | Công ty của yêu cầu |
| `brand_id` | id tới `tab_product_brand` | không | Thương hiệu. Nháp được trống; gửi duyệt bắt buộc, máy chủ kiểm (plan điều 33) |
| `request_date` | ngày | có | Ngày lập |
| `requester_id` | id nhân sự | có | Người lập |
| `department_id` | id tới `tab_department` | có | Phòng của người lập, cột phạm vi `dept_id` |
| `status` | số nhỏ | có | Bảy giá trị: 10 nháp, 20 chờ duyệt, 30 đã duyệt chờ lên đơn, 40 đang thực hiện, 50 hoàn thành, 60 bị trả lại, 70 đã hủy. 30, 40, 50 do máy chuyển (mục 6) |
| `blocked_mask` | số nhỏ | có | Máy tính: các trạng thái đang vướng của đơn liên kết, cộng bit: 1 Tạm ngưng, 2 Bổ sung Pháp lý, 4 Chờ phương án. 0 là không vướng. Ví dụ 3 là có đơn Tạm ngưng và có đơn Bổ sung Pháp lý |
| `received_pct` | số 5,2 | có | Máy tính: trung bình phần trăm đã nhận về của từng dòng trên số còn hiệu lực (`qty - qty_skipped`; dòng bỏ hết không tính), mỗi dòng chặn 100; không cộng số lượng các dòng vì khác đơn vị (plan điều 28). Ví dụ dòng 5.000 nhận đủ, dòng 1.000 chưa nhận: 50,00 |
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
| `unit_id` | id tới `tab_unit` | có | Đơn vị lẻ (gói, chai), đơn vị tồn của mã lúc lập |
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
| `qty_ordered` | số lượng | có | Máy cộng: đã lên đơn. Đơn đã hủy hoặc đã đóng chỉ tính phần đã nhận về, phần chưa nhận quay lại chờ (plan điều 20, 41). Ví dụ đặt 2.100, nhận 500, đóng: 500 |
| `qty_produced` | số lượng | có | Máy cộng: nơi gia công đã làm |
| `qty_received` | số lượng | có | Máy cộng: đã nhận về (trừ phần trả lại) |
| `qty_skipped` | số lượng | có | *Bỏ phần còn lại* (plan điều 19): số đã bỏ, bằng số còn chờ lúc bấm. Chuyên viên và Quản lý bỏ; chỉ Quản lý hoàn lại (đưa về 0) |
| `skip_reason` | chữ 500 | có | Lý do bỏ (bắt buộc khi bỏ) |
| `skipped_by` | id tới `tab_employee` | không | Người bỏ |
| `skipped_at` | ngày giờ | không | Lúc bỏ (UTC như quy ước phần Kho) |
| `is_open` | đúng sai | có | Máy tính: yêu cầu đã duyệt hoặc đang thực hiện và còn số chờ lên đơn (`qty - qty_ordered - qty_skipped` > 0), cho thẻ *Chờ lên đơn* |
| `extra` | JSON | không | Chỗ để thêm ô chỉ ghi nhận sau này mà chưa cần sửa bảng. Ô nào cần lọc hay sắp xếp thì không để ở đây |

### 4.3 `tab_production_order`: đơn hàng sản xuất

Có thêm khuôn xóa mềm.

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `code` | chữ 30, duy nhất | có | Số đơn `DHSX` + id, ví dụ `DHSX00031` |
| `company_id` | id tới `tab_company` | có | Công ty của đơn, điền sẵn theo yêu cầu, sửa được. Phiếu kho của đơn ghi theo công ty này (tồn tính theo công ty). Dòng thuộc yêu cầu của công ty khác thì nhắc, không chặn |
| `processor_id` | id tới `tab_supplier` | có | Nơi gia công thực tế, cả đơn một nơi |
| `order_date` | ngày | có | Ngày đơn |
| `owner_id` | id nhân sự | có | Người phụ trách |
| `approval_state` | số nhỏ | có | 1 chưa gửi duyệt, 2 đang duyệt, 3 đủ duyệt, 4 bị trả lại, 5 bị từ chối |
| `approval_done`, `approval_total` | số nhỏ | có | Máy ghi từ cầu nối duyệt: số nhánh đã duyệt, tổng số nhánh. Cho chữ *đang duyệt 3/7* ở danh sách mà không phải đọc bảng duyệt |
| `approved_at` | ngày giờ | không | Ngày nội bộ duyệt đủ điều kiện (nhánh cuối cùng duyệt) |
| `status` | số nhỏ | có | Một trong 18 trạng thái (bảng ngay dưới) |
| `status_mode` | số nhỏ | có | 1 máy tự đặt, 2 đặt tay |
| `status_reason` | chữ 500 | có | Lý do khi đặt tay |
| `status_set_by` | id nhân sự | không | Ai đặt tay |
| `status_set_at` | ngày giờ | không | Lúc đặt tay |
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
| `legacy_code` | chữ 50, có index | có | Số đơn cũ trên sheet; ô tìm danh sách tìm cả cột này. Thêm ở `sxdh831`; việc chuyển đơn từ sheet đã gác (plan điều 24), cột để nguyên |
| `approval_restart` | đúng sai | có | Lần gửi duyệt kế tiếp duyệt lại từ đầu: bật khi đổi nơi gia công hoặc công ty của đơn đã từng gửi duyệt, tắt khi gửi (`restart_approvals` của G1, plan điều 14). Thêm ở `sxdh832` |
| `line_count` | số nhỏ | có | Máy cộng: số dòng |
| `qty_ordered_total`, `qty_produced_total`, `qty_received_total` | số lượng | có | Máy cộng, cho ba cột số ở danh sách |
| `amount_payable`, `amount_paid` | tiền | có | Máy cộng (lát 2), cho thẻ công nợ và lọc còn nợ về sau |

Mã 18 trạng thái, cách nhau 10 để chen thêm được. Thứ tự mã là thứ tự khi sắp theo trạng thái:

| Mã | Trạng thái | Máy tự đặt |
|---|---|---|
| 10 | Chưa gửi đơn | có |
| 20 | Bổ sung Pháp lý | có |
| 30 | Chưa có lịch SX | có |
| 40 | Đã có lịch SX | có |
| 50 | Chờ nhập kho NL/BTP | tay |
| 60 | Thành phẩm dở dang | tay |
| 70 | Hàng sẵn kho | tay |
| 80 | Đang nhận hàng | có |
| 90 | Đã lấy hàng, chờ kq test ngoại dạng | tay |
| 100 | Chờ phương án | tay |
| 110 | Chờ lấy hoá đơn | tay |
| 120 | Đủ điều kiện giao hàng | tay |
| 130 | Kiểm tra nhãn | tay |
| 140 | Chờ Ký BB nhãn | tay |
| 150 | TP lẻ tồn kho NCC | tay |
| 160 | Tạm ngưng | tay |
| 170 | Hoàn thành | có (bấm *Đóng đơn*; đóng đơn bỏ luôn chế độ đặt tay) |
| 180 | Hủy đơn | tay, chỉ Quản lý sản xuất |

### 4.4 `tab_production_order_line`: sản phẩm trong đơn

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_id` | id tới `tab_production_order`, xóa theo | có | Đơn chứa dòng |
| `line_no` | số nhỏ | có | Thứ tự dòng |
| `product_id`, `product_code` | id tới `tab_product`, chữ 50 | có | Mã thành phẩm |
| `brand_id` | id tới `tab_product_brand` | không | Thương hiệu sở hữu hàng, chép từ yêu cầu lúc lên đơn. Phiếu kho cần cột này ở từng dòng (`tab_stock_doc_line.brand_id`); một đơn gom được yêu cầu của nhiều thương hiệu nên không để ở đầu đơn |
| `unit_id`, `pack_size` | id tới `tab_unit`, số nguyên | có | Đơn vị lẻ và quy cách thùng, chép lúc lập |
| `qty_ordered` | số lượng | có | Số đặt. Sửa được cả sau khi đã gửi, có nhật ký |
| `qty_sample` | số lượng | có | Số mẫu Lab |
| `unit_price` | đơn giá | không | Đơn giá gia công, không bắt buộc (lát 2) |
| `qty_produced`, `qty_invoiced`, `qty_received`, `qty_returned` | số lượng | có | Máy cộng từ các lần nhập, chỉ phần đã vào sổ (`posted_qty`, mục 4.6) |
| `note` | chữ 500 | có | Ghi chú dòng |
| `extra` | JSON | không | Như ở dòng yêu cầu |

Số gửi nơi gia công bằng số đặt cộng số mẫu; số còn lại chưa sản xuất bằng số gửi trừ số đã làm. Hai số này tính lúc đọc, không lưu. Ví dụ đặt 5.000, mẫu 20, đã làm 3.000: gửi 5.020, còn 2.020.

### 4.5 `tab_production_order_line_request`: nối dòng đơn với dòng yêu cầu

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_line_id` | id tới `tab_production_order_line`, xóa theo | có | Dòng đơn |
| `request_line_id` | id tới `tab_production_request_line` | có | Dòng yêu cầu |
| `qty` | số lượng | có | Dòng đơn này làm bao nhiêu cho dòng yêu cầu kia |

Duy nhất theo cặp (`order_line_id`, `request_line_id`).

Giai đoạn này mỗi dòng đơn chỉ nối một dòng yêu cầu, màn hình không cho nối nhiều. Làm sẵn thành bảng nối để sau này gộp hai yêu cầu cùng mã vào một dòng đơn mà không phải sửa cấu trúc. Ví dụ: yêu cầu 12 cần 5.000 gói mã A, yêu cầu 15 cần 2.000 gói mã A; sau này một dòng đơn 7.000 gói nối hai dòng yêu cầu với số 5.000 và 2.000. Khi đó số đã làm, đã nhận của dòng đơn chia về hai yêu cầu theo tỷ lệ `qty`; giai đoạn này một dòng đơn một dòng nối nên không phải chia.

Dòng đơn không từ yêu cầu nào thì không có dòng nối.

### 4.6 `tab_production_receipt`: lần nhập kho của dòng đơn

Mỗi dòng trong bảng *Nhập kho nhiều lần* ở popup là một dòng của bảng này. Tương đương lần giao hàng của Đơn mua hàng, và là **nguồn duy nhất** của các phiếu kho lập cho nó.

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_id` | id tới `tab_production_order` | có | Chép từ dòng, để lọc theo đơn không phải nối |
| `order_line_id` | id tới `tab_production_order_line` | có | Dòng đơn |
| `receipt_no` | số nhỏ | có | Lần thứ mấy của dòng |
| `kind` | số nhỏ | có | 1 nhập thành phẩm, 2 nhập mẫu, 3 nhập dư, 4 nhận về kho, 5 trả hàng. Để dành 6, 7 cho xuất xử lý, nhập sau xử lý |
| `doc_date` | ngày | có | Ngày hàng vào, ra. Không được sau hôm nay (luật phiếu kho số 9) |
| `qty` | số lượng | có | Số lượng lẻ người dùng ghi |
| `from_warehouse_id`, `to_warehouse_id` | id tới `tab_warehouse` | không | Kho xuất, kho nhận (ngăn *Dùng được*), máy điền theo loại, người dùng sửa được |
| `lot_no` | chữ 50 | có | Mã lô |
| `mfg_date`, `exp_date` | ngày | không | Ngày sản xuất; hạn sử dụng máy tính từ hạn dùng của mã rồi lưu |
| `invoice_no` | chữ 255 | có | Số hóa đơn, cùng độ dài với ô trên phiếu kho |
| `invoice_date` | ngày | không | Ngày hóa đơn |
| `lab_request_code` | chữ 50 | có | Mã yêu cầu test mẫu Lab |
| `lab_sent_date`, `lab_reply_date` | ngày | không | Ngày gửi mẫu, ngày Lab phản hồi |
| `lab_result` | số nhỏ | có | 0 chưa có, 1 đạt, 2 không đạt |
| `lab_resolved` | đúng sai | có | Đã có phương án khi không đạt |
| `vehicle_no`, `driver_name` | chữ 30, chữ 100 | có | Biển số, tài xế |
| `note` | chữ 500 | có | Ghi chú |
| `is_cancelled` | đúng sai | có | Người dùng đã bỏ lần nhập này. Không xóa dòng |
| `state` | số nhỏ | có | Tình trạng với sổ kho: 1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ (lần nhập bị bỏ và phiếu đã hủy xong), 4 ghi sổ lỗi |
| `posted_qty` | số lượng | có | Số đang nằm trong sổ kho của lần nhập: tổng các phiếu còn hiệu lực. Các số cộng sẵn của dòng đơn chỉ cộng cột này |
| `stock_doc_id` | id tới `tab_stock_doc` | không | Phiếu kho mới nhất còn hiệu lực, để hiện số phiếu ở thẻ *Nhập kho* |
| `sync_error` | chữ 500 | có | Lỗi khi ghi sổ, để người dùng thấy và bấm làm lại |

Ví dụ: lần nhập 3.000 gói đã khớp sổ (`posted_qty` 3.000). Người dùng sửa thành 3.500: `state` về 1, máy lập phiếu chênh 500, xong thì `posted_qty` 3.500, `state` 2. Nếu kỳ kho đã chốt thì `state` 4, `posted_qty` vẫn 3.000, số trên đơn vẫn 3.000 cho tới khi làm lại được.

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
| `code` | chữ 20, duy nhất | có | Mã bộ phận, **cũng là mã nhánh trên Luồng phê duyệt** (`branch_code` trên bước duyệt, thiết kế G1 mục 3.9). Chữ hoa như mã loại nhập xuất, khớp ví dụ của thiết kế G1: `PHAP_LY`, `NVL`, `VTBB`, `GIA_VON`, `SU_CO`, `QLDL`, `QLSX`. Sản xuất đăng ký danh sách mã này cho bộ máy duyệt để màn khai luồng chọn, bộ máy không đọc thẳng bảng này (plan 0.7, A1 chốt 8) |
| `name` | chữ 100 | có | Tên hiện trên màn hình |
| `stage` | số nhỏ | có | 1 duyệt trước (Pháp lý), 2 duyệt cùng lúc |
| `state_set` | số nhỏ | có | Bộ giá trị trạng thái khối: 1 bộ chung (Chờ duyệt, Duyệt, Hủy, Chưa đủ TT duyệt), 2 bộ của Nguyên liệu (Đủ tồn, Chuyển kho, Mua, Tồn NCC, Chờ phối BTP) |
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

Duy nhất theo cặp (`dept_id`, `field_key`). Bảy bộ phận và 39 ô ở plan mục 6.4 (khai ở `production/dept_seed.py`, gồm năm ô vật tư `pkg_*` của khối Vật tư bao bì cho mẫu in, plan điều 25) nạp sẵn bằng hàm *chỉ chèn thêm* chạy lúc khởi động, như danh mục loại nhập xuất (`stock/reason_seed.py`): ô đã có thì không ghi đè, để quản trị sửa nhãn trên prod không bị mất.

### 4.9 `tab_production_order_dept_info`: phần một bộ phận ghi cho một dòng đơn

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `order_line_id` | id tới `tab_production_order_line`, xóa theo | có | Dòng đơn |
| `dept_id` | id tới `tab_production_dept` | có | Bộ phận |
| `state` | số nhỏ | có | Trạng thái của bộ phận cho dòng |
| `ready_date_internal`, `ready_date_tax` | ngày | không | Ngày đủ nội bộ, ngày đủ thuế. Tách thành cột vì dùng để tính *Ngày đủ NVL* và sẽ dùng cho luật trạng thái |
| `data` | JSON | không | Các ô còn lại, khóa theo `field_key` |
| `locked_at` | ngày giờ | không | Lúc nhánh của bộ phận duyệt xong; có giá trị là phần này khóa |

Duy nhất theo cặp (`order_line_id`, `dept_id`). Ai duyệt, lúc nào, ý kiến gì không nằm ở đây mà nằm ở Luồng phê duyệt.

Luật khóa, theo thiết kế G1 và plan 0.7 (A1 chốt 8: gửi lại thì giữ kết quả các nhánh đã duyệt, kể cả Pháp lý):

| Sự kiện trên Luồng phê duyệt | Việc với `locked_at` |
|---|---|
| Một nhánh xong (`on_branch_approved`), kể cả do người khác trong nhóm ký | Đặt cho mọi dòng đơn của bộ phận đó |
| Phiên bị trả lại, luồng bật *giữ kết quả* | Giữ nguyên: nhánh đã duyệt vẫn khóa, nhánh trả lại và nhánh chưa duyệt vốn chưa khóa |
| Phiên bị từ chối, hoặc rút | Xóa hết: gửi lại là duyệt từ đầu |
| Dòng đơn thêm sau khi một nhánh đã duyệt (sửa đơn bị trả lại) | Dòng mới của bộ phận đó chưa khóa, bộ phận ghi được; khung ghi nhắc *có dòng mới sau lần duyệt trước* |

`locked_at` chỉ là bản lưu để đọc nhanh. Hook của bộ máy nuốt lỗi có chủ ý, nên khung ghi tính `locked` từ trạng thái nhánh trên phiên duyệt (nhánh xong hoặc giữ kết quả) và lệnh đối chiếu sửa `locked_at` nếu lệch.

## 5. Bảng có sẵn dùng lại

| Việc | Bảng có sẵn | Cách dùng | Cần thêm gì |
|---|---|---|---|
| Phiếu kho của đơn | `tab_stock_doc`, `tab_stock_doc_line` | Phiếu: `source_type` = mã mới **8 Đơn hàng sản xuất**, `source_id` = id đơn, `source_code` = số đơn, `is_auto` = đúng, `po_sync_mode` = 0. Dòng phiếu: `source_line_id` = id lần nhập | Mã nguồn mới (mục 11, điểm 2). Ba loại nhập xuất vào danh sách khóa ngăn; miễn luật *loại đang ngưng dùng* cho phiếu của đơn (điểm 6) |
| Lô, ngày sản xuất, hạn dùng | `tab_stock_lot` | Khi lập phiếu, máy tìm hoặc tạo lô theo (`product_id`, `lot_no`, nơi gia công) với hạn của lần nhập | Không |
| Kho tại nơi gia công | `tab_warehouse` loại *Nơi gia công* (`warehouse_type` 2), cột `supplier_id` trỏ nơi gia công | Máy chọn ngăn *Dùng được* của kho vật lý thuộc `processor_id` của đơn. Kho này phải bật sổ (`uses_stock_ledger`); chưa bật thì lần nhập ghi sổ lỗi kèm câu giải thích | Không |
| Nơi gia công | `tab_supplier`, cờ `is_processor` | `processor_id`, `wish_processor_id` trỏ tới | Không |
| Sản phẩm, đơn vị, thương hiệu, công ty, nhân sự, phòng | `tab_product`, `tab_unit`, `tab_product_brand`, `tab_company`, `tab_employee`, `tab_department` | Trỏ bằng id có khóa ngoài | Không |
| Duyệt | Luồng phê duyệt: `tab_approval_flow`, `tab_approval_node`, `tab_approval_instance`, `tab_approval_task`, `tab_approval_action`; chứng từ nối bằng `entity` và `entity_id` | Hai cầu nối `production_request`, `production_order` đăng ký bằng `entity_hooks.register` như cầu nối duyệt dấu, kèm subject, reader, nhãn và link thông báo, nguồn báo cáo duyệt, công tắc | Phần nhiều nhánh cùng lúc và tên nhánh trên việc duyệt: đã có từ gói G1 (erp-v2 ff3319188), `tab_approval_task` và `tab_approval_action` có `node_id`, `branch_code` |
| Tệp, trao đổi, lịch sử thao tác | `tab_file_link`, `tab_comment`, `tab_audit_log` | Khai hai loại chứng từ ở `file_registry`, `comment_registry`, `attachment_scope` | Index ghép (mục 11, điểm 7) |
| Công nợ | `tab_payable`, `tab_payment_request`, `tab_payment_request_line` | Khoản phải trả: `source_type` = `production` (cột chữ 20, giá trị mới), `ref_type` = `production_receipt`, `ref_id` = id lần nhập. Yêu cầu thanh toán: `source_type` = `production`, `source_ref_id` = id đơn (đã có index `source_type, source_ref_id`) | Thêm `production` vào `SOURCE_TYPES`; index ghép cho `tab_payable` (điểm 7). Lát 2 |
| Quyền | Bảy sổ đăng ký khóa quyền | Ba khóa `production_request`, `production_order`, `production_price` | Theo hướng dẫn thêm khóa quyền của repo |

## 6. Số cộng sẵn và cách giữ cho đúng

Các cột ghi *máy cộng* hoặc *máy tính* ở mục 4 chỉ được ghi bởi **một** hàm tính lại, không ai gán tay. Chuỗi tính đi một chiều:

```text
lần nhập ghi sổ xong  →  dòng đơn  →  đầu đơn và trạng thái  →  dòng yêu cầu  →  đầu yêu cầu (trạng thái 30/40/50, blocked_mask, received_pct)
```

- Mỗi bước tính lại **từ gốc** cho đúng một dòng (cộng lại `posted_qty` các lần nhập của dòng đó), không cộng dồn chênh lệch. Cộng dồn nhanh hơn nhưng sai một lần là sai mãi.
- Chạy trong cùng giao dịch với phiếu kho gây ra nó (mục 7, bước 3).
- Ngoài lần nhập, chuỗi còn chạy khi: lên đơn, sửa số đặt, tách đơn, hủy đơn, đổi trạng thái đơn (đổi `blocked_mask` của yêu cầu), duyệt xong yêu cầu.
- Có lệnh tính lại toàn bộ để đối chiếu; kết quả phải trùng với số đang lưu.
- Thứ tự khóa chung (đã lập trình 26/12, rà nhiều người cùng lúc của Agent 4): dòng đơn → lần nhập → phiếu kho và tồn → đầu đơn → dòng yêu cầu → khoản phải trả. Ghi sổ lần nhập đi đúng chiều này. Tách đơn, sửa cả đơn, đóng, mở lại, đổi trạng thái khóa mọi dòng của đơn trước rồi mới khóa đầu đơn (`lock_order_tree`). Lưu lần nhập kiểm lại đơn còn mở SAU khi khóa dòng, nên đóng hoặc hủy đơn cùng lúc thì lượt lưu trả 409, không lọt lần nhập vào đơn đã đóng. Khóa chéo còn sót ở đường ghi của đơn trả 409 kèm câu thử lại, không ra 500.

Trạng thái yêu cầu do máy chuyển:

| Từ | Sang | Khi |
|---|---|---|
| 30 Đã duyệt, chờ lên đơn | 40 Đang thực hiện | Có ít nhất một dòng nối tới đơn chưa hủy, chưa đóng, hoặc đã có số nhận về |
| 40 | 30 | Mọi đơn liên quan bị hủy chưa nhận gì, hoặc dòng bị gỡ |
| 30, 40 | 50 Hoàn thành | Mọi dòng xong (plan 5.2): không còn số chờ lên đơn (lên hết hoặc phần còn lại đã bỏ) và mọi đơn chứa dòng đã đóng hoặc đã hủy |
| 50 | 40 | Mở lại đơn, hoàn lại phần đã bỏ, hoặc đóng đơn thiếu làm dòng còn số chờ lên đơn (điều 41) |

Một dòng yêu cầu: số đặt lấy theo `qty` của bảng nối, số đã làm và đã nhận lấy theo dòng đơn (giai đoạn này một dòng đơn một dòng nối). Ví dụ dòng yêu cầu 5.000 gói nằm ở hai đơn 3.000 và 2.000 (do tách): `qty_ordered` 5.000; đơn đầu đã nhận 3.000, đơn sau 500: `qty_received` 3.500.

## 7. Từ lần nhập tới phiếu kho

Đã đối chiếu với `stock/po_receipt_sync.py` và `stock/posting_service.py`. Hai điều của mã quyết định cách làm:

- **Xác nhận hoặc hủy phiếu kho lỗi thì lùi cả giao dịch** (`_post_once`, `_cancel_once` gọi `db.rollback()`). Vì vậy không thể lưu lần nhập và lập phiếu trong cùng một giao dịch: phiếu lỗi sẽ cuốn mất cả dòng người dùng vừa gõ.
- **Phiếu `is_auto` không hủy được ở màn phiếu kho** (`_cancel_once`: *Phiếu do hệ thống sinh từ chứng từ khác, không hủy ở đây; đổi ở chứng từ gốc*). Vì vậy lần nhập là nơi duy nhất đổi được phiếu của nó, không có chiều ngược từ kho về đơn.

Các bước:

1. Người dùng gõ trong popup: chưa lưu gì.
2. **Giao dịch 1.** Bấm *Xác nhận*: máy kiểm dữ liệu, ghi các lần nhập (thêm, sửa, đánh dấu bỏ), đặt `state` = 1 cho lần nhập có thay đổi đụng sổ kho, rồi lưu hẳn. Bước này luôn thành công nếu dữ liệu hợp lệ.
3. **Mỗi lần nhập một giao dịch.** Máy so lần nhập với phiếu đang hiệu lực của nó và chọn việc:

   | Thay đổi | Việc với phiếu kho |
   |---|---|
   | Lần nhập mới | Lập một phiếu, xác nhận ngay |
   | Chỉ tăng số | Lập thêm một phiếu cho phần chênh. Ví dụ 3.000 thành 3.500: phiếu chênh 500 |
   | Giảm số, đổi lô, ngày, ngày sản xuất, kho, loại | Hủy mọi phiếu đang hiệu lực của lần nhập (sinh phiếu đảo, `cancel_stock_doc(..., allow_auto=True)`), rồi lập một phiếu mới theo số mới |
   | Bỏ lần nhập | Hủy mọi phiếu đang hiệu lực; xong thì `state` = 3 |
   | Chỉ đổi số hóa đơn, ngày hóa đơn | Sửa thẳng trên các phiếu đang hiệu lực (ô này sửa được sau xác nhận) |
   | Chỉ đổi ô Lab, biển số, tài xế, ghi chú | Không đụng phiếu kho; các ô này chỉ nằm trên lần nhập |

   Trong cùng giao dịch đó: cập nhật `posted_qty`, `stock_doc_id`, `state` = 2, rồi chạy chuỗi tính lại ở mục 6. Lỗi thì giao dịch lùi; máy mở giao dịch mới chỉ để ghi `state` = 4 và `sync_error`. Lần nhập khác vẫn chạy tiếp.
4. Lần nhập *ghi sổ lỗi* hoặc còn *chờ ghi sổ* (ví dụ máy chủ tắt giữa bước 2 và 3) làm lại bằng nút trên popup, hoặc bằng lệnh quét chạy tay.

Phiếu kho theo loại lần nhập (lý do ở mục 11, điểm 6):

| Loại lần nhập | Loại phiếu | Loại nhập xuất | Kho của phiếu | Kho nhận |
|---|---|---|---|---|
| 1 Nhập thành phẩm | Nhập | `NHAP_TP` | Kho nơi gia công | |
| 2 Nhập mẫu | Nhập | `NHAP_MAU` | Kho nơi gia công | |
| 3 Nhập dư | Nhập | `NHAP_DU` | Kho nơi gia công | |
| 4 Nhận về kho | Chuyển thường | `CHUYEN_KHO` | Kho nơi gia công | Kho công ty |
| 5 Trả hàng | Chuyển thường | `CHUYEN_KHO` | Kho công ty | Kho nơi gia công |

Chuyển giữa hai kho vật lý khác nhau mà không qua *Đang vận chuyển* là phiếu chuyển thường (`doc_service.expected_transfer_kind`), máy không bắt lập cặp phiếu gửi, phiếu nhận.

Hủy phiếu có thể bị chặn vì tồn sẽ âm: ví dụ lần nhập thành phẩm 3.000 đã nhận về kho công ty cả 3.000, giờ giảm lần nhập thành phẩm xuống 2.000 thì kho nơi gia công còn 0, hủy phiếu 3.000 sẽ âm. Khi đó lần nhập ghi sổ lỗi kèm câu *Không đủ tồn* của phần Kho, số trên đơn giữ nguyên số cũ; người dùng sửa lần nhận về trước rồi làm lại.

Các số đi theo loại:

| Số của dòng đơn | Cộng `posted_qty` của |
|---|---|
| `qty_produced` | Loại 1, 2, 3 |
| `qty_invoiced` | Loại 1, 2, 3 có số hóa đơn |
| `qty_received` | Loại 4 trừ loại 5 |
| `qty_returned` | Loại 5 |

Vì vậy câu hỏi trên màn hình *tạo n phiếu, cập nhật m phiếu, hủy k phiếu* là nói theo cách người dùng hiểu; bên dưới *cập nhật* có thể là phiếu chênh, hoặc hủy rồi lập lại.

## 8. Index đối chiếu với ô lọc

Tên index theo mẫu của ERP: `ix_tab_<bảng>_<mục đích>`, duy nhất là `uq_tab_<bảng>_<mục đích>`. Cột `is_deleted` đã có index rời từ khuôn xóa mềm.

| Bảng | Index (các cột theo thứ tự) | Phục vụ |
|---|---|---|
| `tab_production_request` | duy nhất `code` | Tìm theo số yêu cầu |
| | `company_id`, `status`, `request_date` | Lọc công ty, trạng thái, khoảng ngày; sắp theo ngày |
| | `requester_id`, `request_date` | Lọc người lập |
| | `department_id`, `request_date` | Phạm vi theo phòng |
| | `created_by` | Phạm vi *của tôi* |
| | `brand_id` | Lọc thương hiệu |
| | `company_id`, `blocked_mask` | Nút Đang vướng |
| `tab_production_request_line` | duy nhất `request_id`, `line_no` | Mở chi tiết yêu cầu |
| | `product_code` | Ô tìm theo mã hàng (tìm đầu chuỗi) |
| | `product_id` | Tìm theo mã đã chọn |
| | `is_open`, `need_date` | Thẻ Chờ lên đơn, sắp theo ngày cần |
| | `wish_processor_id` | Lọc nơi gia công mong muốn |
| `tab_production_order` | duy nhất `code` | Tìm theo số đơn |
| | `company_id`, `status`, `order_date` | Lọc trạng thái, khoảng ngày |
| | `processor_id`, `order_date` | Lọc nơi gia công |
| | `owner_id`, `status` | Lọc người phụ trách |
| | `created_by` | Phạm vi *của tôi* |
| | `approval_state`, `order_date` | Nút Đang duyệt |
| | `status_mode` | Nút Đặt tay |
| | `sent_date`, `order_date` | Cảnh báo cho đơn chưa gửi; sắp theo ngày gửi |
| | `send_delay_days` | Cảnh báo cho đơn đã gửi |
| | `expected_date` | Sắp theo dự kiến có hàng |
| | `split_from_id` | Tìm đơn tách ra từ một đơn |
| `tab_production_order_line` | duy nhất `order_id`, `line_no` | Mở chi tiết đơn |
| | `product_code` | Ô tìm theo mã hàng |
| | `product_id` | Tìm theo mã đã chọn |
| `tab_production_order_line_request` | duy nhất `order_line_id`, `request_line_id` | Từ dòng đơn ra yêu cầu |
| | `request_line_id` | Từ dòng yêu cầu ra các đơn (thẻ Đơn liên kết, tiến độ) |
| `tab_production_receipt` | `order_line_id`, `receipt_no` | Mở popup dòng |
| | `order_id`, `doc_date` | Thẻ Nhập kho của đơn |
| | `doc_date` | Màn Tiến độ lọc theo ngày phiếu |
| | `state` | Lệnh quét lần nhập chờ ghi sổ hoặc lỗi |
| | `stock_doc_id` | Từ phiếu kho ra lần nhập |
| | `lot_no`; `invoice_no` | Tìm theo lô, theo hóa đơn |
| `tab_production_status_log` | `order_id`, `created_at` | Lịch sử trạng thái của đơn |
| | `to_status`, `created_at` | Báo cáo theo trạng thái về sau |
| `tab_production_order_dept_info` | duy nhất `order_line_id`, `dept_id` | Mở khung ghi của bộ phận |
| | `dept_id`, `state` | Tìm dòng mà một bộ phận chưa đạt |

Phiếu kho của một đơn tìm bằng index sẵn có `ix_tab_stock_doc_source` (`source_type`, `source_id`). Dòng phiếu của một lần nhập tìm bằng `ix_tab_stock_doc_line_source_line` (`source_line_id`) **luôn kèm điều kiện `source_type` = 8 của đầu phiếu**, vì `source_line_id` của phiếu theo Đơn mua hàng là id lần giao, hai bên trùng dãy số.

Cảnh báo *Lưu ý* và *Trễ đơn* không lưu thành cột vì với đơn chưa gửi nó đổi theo ngày hôm nay. Câu lọc là: đơn chưa gửi có ngày đơn cũ hơn ngưỡng, hoặc đơn đã gửi có `send_delay_days` lớn hơn ngưỡng. Cả hai vế đều có index.

Tìm theo chữ ở ô tìm: tìm theo đầu mã (số đơn, mã hàng) dùng được index; tìm theo giữa chuỗi thì không. Bản đầu làm như các danh sách khác của ERP; nếu chậm thì chuyển sang tìm theo đầu chuỗi.

## 9. Vì sao mở rộng được

| Sau này cần | Làm thế nào, có phải sửa cấu trúc không |
|---|---|
| Thêm bộ phận duyệt thứ tám | Thêm một dòng ở danh mục bộ phận và một nhánh cùng mã trên Luồng phê duyệt. Không sửa cấu trúc |
| Thêm một ô cho bộ phận Pháp lý | Thêm một dòng ở bảng khai báo ô. Không sửa cấu trúc |
| Một ô của bộ phận cần lọc hoặc báo cáo | Tách ô đó thành cột thật, như đã làm với hai ngày đủ. Một migration nhỏ |
| Thêm trạng thái thứ mười chín | Thêm một mã (các mã cách nhau 10 nên chen được vào giữa). Không sửa cấu trúc |
| Bật tự động cho một trạng thái đang đổi tay | Thêm một hàm luật. Không sửa cấu trúc |
| Gộp nhiều yêu cầu vào một dòng đơn | Bảng nối đã cho phép. Sửa màn hình và hàm chia số theo tỷ lệ |
| Luồng xử lý lại hàng sự cố | `request_kind` đổi từ chữ sang mã; thêm hai loại lần nhập 6, 7 đã để dành; thêm cột trỏ sự cố và đơn gốc |
| Phiếu xuất vật tư cho đơn (lát 2) | Phiếu xuất dùng cùng mã nguồn 8 và id đơn, nên thẻ *Vật tư đã xuất* đọc được ngay. Không sửa cấu trúc |
| Thêm ô chỉ ghi nhận trên dòng | Để vào `extra`. Không sửa cấu trúc |
| Mẫu in riêng từng nơi gia công (lát 2) | Thêm một bảng nhỏ: nơi gia công, tệp mẫu, cấu hình cột (gói G6) |
| Giao kho thật cho bộ phận kho | Không đổi dữ liệu, chỉ đổi quyền |

## 10. Khi dữ liệu lớn

Ước lượng để thiết kế: 100.000 đơn, 300.000 dòng đơn, 1.000.000 lần nhập, 2.000.000 phiếu kho của đơn. Thực tế của phòng nhỏ hơn nhiều; thiết kế theo mức này để không phải làm lại.

- **Danh sách không cộng lại.** Mọi số ở danh sách là cột cộng sẵn; mở danh sách đọc bảng đầu theo index, phân trang ở máy chủ, thêm một câu lấy mã hàng của các dòng trong trang.
- **Trang chi tiết tải từng phần.** Gói chính là đầu chứng từ và các dòng (vài chục dòng). Lần nhập, duyệt, tệp, trao đổi, lịch sử, công nợ mỗi thứ một đường gọi riêng, khớp với cách màn hình tải từng thẻ.
- **Màn Tiến độ** đọc bảng lần nhập nối dòng đơn nối đơn. Lọc luôn bắt đầu từ bảng đơn theo index rồi mới nối xuống. Nếu trang sâu chậm thì đổi sang phân trang theo mốc id.
- **Bảng nhật ký thao tác chung** đã chia theo năm sẵn.
- **Dữ liệu JSON** (phần bộ phận ghi, `extra`) không dùng để lọc hay sắp xếp.
- **Lưu 20 lần nhập một lượt** là tới 20 giao dịch ghi sổ. Mỗi phiếu một dòng nên ước chừng 20 tới 30 ms một phiếu; nếu vượt ngưỡng 800 ms thì bước 3 ở mục 7 chuyển sang chạy nền và popup hiện *đang ghi sổ*, không đổi dữ liệu.
- **Xuất Excel** đọc theo từng lô vài nghìn dòng; quá 10.000 dòng thì chạy nền.

Đếm dữ liệu thật trước khi khóa (plan mục 14): máy local chưa chạy nên chưa đếm. Câu đếm để chạy trên dev, chỉ đọc:

```sql
SELECT item_role, COUNT(*) FROM tab_product GROUP BY item_role;          -- số mã thành phẩm (item_role = 4)
SELECT COUNT(DISTINCT product_id) FROM tab_bom;                          -- số mã đã có định mức
SELECT COUNT(*) FROM tab_supplier WHERE is_processor = 1;                -- số nơi gia công
SELECT COUNT(*) FROM tab_warehouse WHERE warehouse_type = 2 AND uses_stock_ledger = 1;   -- kho nơi gia công đã bật sổ
```

Số đơn và số nơi gia công đang chạy trên sheet do A1 đếm từ sheet, không chép dữ liệu vào tài liệu.

## 11. Bảy điểm đã rà với mã

### Điểm 1. Cột id nhân sự có khóa ngoài không

**Có, khóa ngoài thật tới `tab_employee`, cho phép trống, xóa thì chặn.** Áp cho `requester_id`, `owner_id`, `status_set_by`, `actor_id`.

- Mã hiện có: mọi cột id nhân sự trên chứng từ là số nguyên không khóa ngoài, mặc định 0 (`purchase_order.approver_employee_id`, `nspt_id`; `stock_doc.requested_by`, `posted_by`; `purchase_request.requester_id`; các cột người duyệt của Luồng phê duyệt).
- Đã có tiền lệ khóa ngoài tới nhân sự: `tab_department` (trưởng phòng) và bảng liên hệ nhân sự.
- Luật thiết kế sản xuất ghi rõ bảng mới nối bằng id có khóa ngoài thật. Bảng mới không có dữ liệu cũ nên không vướng.
- Lưu ý khi lập trình: chưa có người thì ghi `NULL`, không ghi 0 (0 sẽ vi phạm khóa ngoài). `created_by`, `updated_by` của khuôn chung vẫn là id tài khoản không khóa ngoài như mọi bảng; phạm vi *của tôi* dùng `created_by` như Yêu cầu mua hàng.

### Điểm 2. Mã nguồn của phiếu kho

**Thêm mã mới `PRODUCTION_ORDER = 8` vào `StockSourceType`. Không dùng hai mã để sẵn.**

- Mã 2 *yêu cầu sản xuất* và mã 3 *đợt giao thành phẩm của đơn* đang không có chỗ nào trong mã dùng tới.
- Phiếu kho phải trỏ về **đơn** (`source_id` = id đơn) để một index `ix_tab_stock_doc_source` lấy được mọi phiếu của đơn: phiếu nhập của lần nhập và cả phiếu xuất vật tư lát 2. Mã 2 trỏ yêu cầu là sai đối tượng; mã 3 nghĩa là một đợt giao, không bao được phiếu xuất vật tư.
- Đổi nghĩa mã 3 cũng được nhưng nhãn đã sinh ra TypeScript và có thể đã lọt vào dữ liệu thử; thêm mã mới rõ hơn và không đụng gì cũ. Mã 2, 3 để nguyên, ghi chú *chưa dùng*.
- Phiếu của đơn đặt `is_auto` = đúng. Mã có sẵn đã chặn hủy phiếu `is_auto` ở màn phiếu kho, miễn luật bốn mắt, không gửi thông báo phiếu. Các đường riêng của Đơn mua hàng (`_is_auto_po_receipt`, `po_price_sync`) đều lọc theo nguồn Đơn mua hàng nên không bắt nhầm phiếu của đơn sản xuất.

### Điểm 3. Phần bộ phận ghi: bảng riêng hay bộ thuộc tính dùng chung

**Giữ ba bảng riêng (mục 4.8, 4.9).** Đã đọc bộ thuộc tính (`product_attribute`: `tab_attribute`, `tab_attribute_value` trỏ theo `source_type`, `source_id`).

| Cần | Bộ thuộc tính | Bảng riêng |
|---|---|---|
| Ô thuộc về một bộ phận, chỉ bộ phận đó sửa | Không có cột bộ phận, phải thêm | Có sẵn `dept_id` |
| Trạng thái khối và khóa sau khi duyệt, theo từng dòng và từng bộ phận | Không có chỗ; phải thêm bảng khác | `state`, `locked_at` trên cùng dòng |
| Mở khung ghi của một bộ phận cho cả đơn | Một dòng giá trị cho mỗi ô: 20 dòng đơn nhân 8 ô là 160 dòng | 20 dòng |
| Ngày đủ dùng để tính và lọc | Lưu ở `value_text` hoặc cột số, phải đổi kiểu khi tính | Cột ngày thật |
| Dùng chung danh mục ô với sản phẩm | Lẫn với thuộc tính sản phẩm trên màn quản trị thuộc tính | Danh mục riêng của Sản xuất |

Bộ thuộc tính hợp với *tính chất của một mã hàng*; phần bộ phận ghi là *ý kiến có chủ, có trạng thái, có khóa* nên bảng riêng đúng nghiệp vụ hơn và ít truy vấn hơn.

### Điểm 4. Hàng chờ lập phiếu kho

**Không cần bảng hàng chờ. Cột `state`, `posted_qty`, `sync_error` trên lần nhập là đủ.**

- Đơn mua hàng cần bảng `tab_po_receipt_delta` vì số nhận có **hai nơi sửa**: màn Đơn mua hàng và màn phiếu kho, cộng thêm phần số nhận có từ trước khi kho bật sổ. Bảng đó giữ phần chênh của từng chiều để hai bên không đè nhau.
- Ở đây chỉ có **một nơi sửa**: lần nhập. Phiếu của đơn là `is_auto`, màn phiếu kho không hủy được. Không có chiều từ kho về đơn, nên không có phần chênh nào phải giữ ngoài hiệu `qty` trừ `posted_qty`.
- Điều phải làm thêm là **tách giao dịch** (mục 7), vì xác nhận phiếu lỗi lùi cả giao dịch; và có lệnh quét lần nhập `state` 1, 4 để làm lại.
- Khác với bản 0.1: một lần nhập có thể có nhiều phiếu (phiếu chênh khi tăng), nên thêm `posted_qty` và đổi nghĩa `stock_doc_id` thành phiếu mới nhất.

### Điểm 5. Cấp số yêu cầu, số đơn

**Tiền tố cộng id 5 chữ số, cấp ngay sau khi ghi lần đầu: `YCSX00012`, `DHSX00031`.**

- Đây là cách đang dùng nhiều nhất: Đơn mua hàng (`PO` + id), Yêu cầu thanh toán (`YCTT` + id), phiếu kho (`PN`, `PX`, `PC`, `PD` + id từ 11/12/2026, bỏ bộ đếm cũ `tab_stock_doc_seq`), hợp đồng, nhận hàng.
- Không khóa dòng, không đụng nhau khi hai người lập cùng lúc. Số có thể nhảy cách (nháp bị xóa), phòng chấp nhận như với Đơn mua hàng.
- Không dùng dãy theo năm (`tab_number_sequence`) vì dãy đó dành cho văn thư, và không dùng *lớn nhất cộng một* vì phải khóa.
- Cột `code` không được trống nên ghi số tạm trước khi ghi lần đầu, như `placeholder_code()` của phiếu kho.

### Điểm 6. Loại nhập xuất cho năm loại lần nhập

**Đủ cả năm, không phải thêm loại mới** (danh mục 38 loại ở `stock/reason_seed.py`).

| Lần nhập | Loại nhập xuất | Ghi chú |
|---|---|---|
| 1 Nhập thành phẩm | `NHAP_TP` *Nhập thành phẩm* | Đang dùng, bắt buộc chứng từ gốc: phiếu của đơn có sẵn |
| 2 Nhập mẫu | `NHAP_MAU` *Nhập mẫu* | **Đang ngưng dùng** và mang giá 0. Miễn luật *loại đang ngưng dùng* cho phiếu `is_auto` nguồn 8, giống miễn trừ đang có cho phiếu tự sinh từ Đơn mua hàng (`rules._check_header`). Không bật loại này trên prod, để màn phiếu kho không tự dưng hiện thêm lựa chọn |
| 3 Nhập dư | `NHAP_DU` *Nhập dư sau sản xuất* | Đang dùng |
| 4 Nhận về kho | `CHUYEN_KHO` *Chuyển kho* | Phiếu chuyển thường giữa kho nơi gia công và kho công ty |
| 5 Trả hàng | `CHUYEN_KHO` | Hiểu là hàng của mình quay lại kho nơi gia công (vẫn của mình). Không dùng `XUAT_TRA` *Xuất trả nhà cung cấp*: loại đó làm hàng ra khỏi sổ và đang gắn với luật đồng bộ Đơn mua hàng. Câu này còn mở (mục 13) |

Phải làm thêm khi lập trình: ba mã `NHAP_TP`, `NHAP_MAU`, `NHAP_DU` vào `BIN_LOCKED_REASONS` (mã gọi đích danh thì khóa đổi ngăn; bài canh `test_ngan_loai_nhap_xuat_sua_cr810.py` dò chuỗi mã loại trong `app/` sẽ đỏ nếu quên). `CHUYEN_KHO` đã có trong danh sách.

Giá vốn để sau (plan mục 2): dòng phiếu nhập để trống đơn giá; luật phiếu kho hiện chỉ cảnh báo *Phiếu nhập chưa có giá*, không chặn.

### Điểm 7. Index ghép cho bảng dùng chung

**Tách thành một thay đổi riêng, không nằm trong CR của hai chứng từ.** Hiện trạng đã kiểm:

| Bảng | Index hiện có | Đề nghị thêm |
|---|---|---|
| `tab_audit_log` | rời `entity`; rời `entity_id`; `created_at` | `entity`, `entity_id`, `created_at` |
| `tab_file_link` | rời `file_id`, `entity`, `entity_id`, `doc_type` | `entity`, `entity_id` |
| `tab_comment` | rời `entity`, `entity_id`, `parent_id` | `entity`, `entity_id` |
| `tab_payable` | rời `source_type`, `ref_id`, `po_code`... không có index ghép | `ref_type`, `ref_id` |
| `tab_payment_request_line` | chỉ `request_id` | `payable_id` |

Thêm index trên bảng lớn đang chạy (nhất là nhật ký thao tác) khóa ghi trong lúc dựng ở một số bản MySQL; nên chạy giờ vắng. Chủ dự án chọn thời điểm. Hai chứng từ mới vẫn chạy đúng khi chưa có các index này, chỉ chậm hơn khi dữ liệu lớn.

## 12. Đổi gì so với bản 0.1

| Chỗ đổi | Bản 0.1 | Bản 0.2 | Vì sao |
|---|---|---|---|
| Trạng thái yêu cầu (4.1) | `status` 5 giá trị cộng `progress` 4 giá trị | Một cột `status` 7 giá trị đúng như plan mục 5.2 | Màn lọc và hiện đúng bảy giá trị; một cột thì một index, không phải ghép hai cột mỗi lần lọc. Agent 2 đã đồng ý tên trường |
| Đang vướng (4.1) | `has_blocked_order` đúng sai | `blocked_mask` cộng bit | Màn cần biết vướng vì trạng thái nào để vẽ nhãn, không chỉ có hay không |
| Id nhân sự (4.1, 4.3, 4.7) | Chưa chốt | Khóa ngoài tới `tab_employee` | Điểm 1 |
| Phòng (4.1) | *id phòng* | Khóa ngoài tới `tab_department` | Luật khóa ngoài thật |
| Duyệt của đơn (4.3) | Chỉ `approval_state` | Thêm `approval_done`, `approval_total` | Danh sách hiện *đang duyệt 3/7* mà không đọc bảng duyệt mỗi dòng |
| Mã 18 trạng thái (4.3) | Chỉ ghi *cách nhau 10* | Bảng mã đủ 18 | Để bảng mã, bài kiểm và giao diện dùng chung một bộ số |
| Công ty của đơn (4.3) | Không nói | Phiếu kho ghi theo công ty của đơn; dòng khác công ty chỉ nhắc | Tồn tính theo công ty; theo plan 0.7, A1 chốt 1 |
| Thương hiệu trên dòng đơn (4.4) | Không có | `brand_id` | Dòng phiếu kho bắt buộc có thương hiệu sở hữu; đơn gom được nhiều thương hiệu |
| Lần nhập (4.6) | `state` 4 giá trị, `stock_doc_id` là phiếu hiện hành | Thêm `is_cancelled`, `posted_qty`; `state` đổi nghĩa; `stock_doc_id` là phiếu mới nhất; `invoice_no` dài 255 | Một lần nhập có nhiều phiếu (phiếu chênh); bỏ lần nhập có thể hủy phiếu không được; ô hóa đơn khớp độ dài trên phiếu kho |
| Nạp sẵn bộ phận (4.8) | *Dữ liệu khởi tạo* | Hàm chỉ chèn thêm, như danh mục loại nhập xuất | Không đè nhãn quản trị đã sửa trên prod |
| Phiếu kho (5, 7) | Chưa chốt mã nguồn, một giao dịch | Mã nguồn 8, `is_auto`, hai bước giao dịch, bảng việc theo thay đổi, bảng loại nhập xuất | Điểm 2, 4, 6; mã xác nhận phiếu lùi cả giao dịch khi lỗi |
| Công nợ (5) | *Loại nguồn mới* | `source_type` `production`, `ref_type` `production_receipt` | Cột `source_type` của sổ phải trả là chữ, không phải bảng mã |
| Index (8) | Theo `progress`, `has_blocked_order` | Bỏ hai index đó; thêm `blocked_mask`, `created_by`, `product_code` | Theo cột mới; phạm vi *của tôi*; ô tìm theo mã hàng |
| Mục 11 | Bảy câu hỏi | Bảy câu trả lời | Đã rà với mã |

## 13. Câu còn mở

1. *Trả hàng* (loại 5): hàng của mình quay lại kho nơi gia công (phiếu chuyển, bản này chọn) hay trả đứt cho nơi gia công (phiếu xuất). Hỏi phòng Sản xuất qua A1.
2. Nơi gia công có nhiều kho vật lý: máy gợi ý kho đầu tiên đang bật sổ, người dùng đổi ở ô kho trong popup. Nếu phòng muốn mỗi nơi gia công một kho mặc định thì thêm một cột ở bảng nhà cung cấp, không đổi bảng của đơn.
3. Chủ dự án xem cấu trúc này có đúng ý *tổng quát, mở rộng được* không, nhất là cụm bộ phận (mục 4.8, 4.9) và bảng nối (mục 4.5).

## 14. Công nợ nơi gia công (đã lập trình 26/12, plan điều 25, 49)

Viết sẵn theo plan mục 10 và điều 23 để khi chủ dự án mở phần này thì làm ngay. Đã đối chiếu với mã `payable/service.py` (`upsert`), `payment_request/service.py` (`SOURCE_TYPES`) ngày 26/12.

**Nguồn tiền.** Dòng đơn đã có cột `unit_price` (đơn giá gia công, cho trống) và khóa quyền `production_price`. Thuế suất theo **nơi gia công** (plan điều 49, chủ dự án chốt chiều 26/12): dùng cột `vat` CÓ SẴN của `tab_supplier` (tỉ lệ, mặc định 0.08; số lớn hơn 1 coi là phần trăm), không thêm cột; chỗ lấy thuế suất gom về MỘT hàm `payable_service.vat_rate_of(db, order)` vì hướng này là tạm. Khoản đã sinh giữ thuế suất lúc sinh (tỉ lệ thuế / tiền đã ghi).

**Sinh khoản phải trả.** Mỗi lần nhập loại 1, 2, 3 (nhập thành phẩm, nhập mẫu, nhập dư, điều 23) có `posted_qty` > 0 và dòng có đơn giá thì một khoản phải trả, gọi `payable.upsert` (đã làm sẵn kiểu *chạy lại không nhân đôi* theo `source_type`, `ref_type`, `ref_id`):

| Ô của `tab_payable` | Giá trị |
|---|---|
| `source_type` | `production` (giá trị mới, chữ 20) |
| `ref_type`, `ref_id` | `production_receipt`, id lần nhập |
| `company_id` | công ty của đơn (công ty đứng tên hóa đơn, điều 49) |
| `department_id` | phòng của người phụ trách đơn (điều 49) |
| `supplier_code`, `supplier_name` | nơi gia công của đơn |
| `po_id`, `po_code` | 0, số đơn hàng sản xuất (cột `po_code` dùng làm số chứng từ gốc để tìm) |
| `invoice_no`, `incur_date` | số hóa đơn, ngày của lần nhập |
| `amount`, `vat` | `posted_qty` × `unit_price`; thuế = tiền × thuế suất của nơi gia công nếu có |
| `due_date` | để trống, hàm tự tính theo số ngày công nợ của nơi gia công |

Gọi ở một hàm `sync_payables(db, order_line_ids)` đặt ngay sau `apply_receipt_totals` trong cùng chuỗi tính lại (mục 6), và khi sửa đơn giá của dòng (`PATCH .../price`, quyền `production_price.write`): dòng chưa có đơn giá thì chưa sinh khoản, ghi đơn giá sau thì máy tính lại cho các lần nhập đã có (điều 49). Lần nhập bị gỡ khỏi sổ (`posted_qty` 0) thì khoản về 0; khoản đã có tiền trả hoặc đã có yêu cầu thanh toán thì giữ, nhắc người dùng (luật `payment_block_reason` có sẵn). Đơn hủy: phần đã nhận vẫn phải trả nên khoản giữ nguyên.

**Yêu cầu thanh toán.** Thêm `production` vào `SOURCE_TYPES`; phiếu ghi `source_type` = `production`, `source_ref_id` = id đơn (đã có index `source_type, source_ref_id`). Đường điền sẵn `GET /api/production-orders/{id}/payment-request-prefill` trả nơi gia công, các khoản còn nợ của đơn; duyệt và chi làm ở phần Tài chính như cũ.

**Bốn số trên thẻ.** Phải trả = cộng `total` các khoản của đơn; đã đề nghị = cộng dòng yêu cầu thanh toán chưa hủy trỏ vào các khoản đó; đã trả = cộng `paid_amount`; còn nợ = phải trả trừ đã trả. Hai cột có sẵn `amount_payable`, `amount_paid` trên đơn cộng sẵn để lọc *còn nợ* ở danh sách; hai số giữa tính lúc đọc.

**Migration** `sxdh835`: chỉ index ghép `ix_tab_payable_source_ref` (`source_type`, `ref_type`, `ref_id`) cho câu tìm của `upsert`. Không thêm cột, không thêm bảng.

**Migration** `sxdh836`: bỏ chỉ mục thường `ix_tab_production_receipt_line` (`order_line_id`, `receipt_no`) vì trùng hai cột với khóa duy nhất `uq_tab_production_receipt_line_no` (sxdh833); khóa duy nhất phục vụ luôn câu tìm theo dòng. Ghi chú phát hành: sxdh833 đánh lại số lần nhập cho CẢ dòng đơn có số trùng (không chỉ các bản trùng), nên chữ *lần nhập N* trên ghi chú phiếu kho cũ của các dòng đó có thể lệch số mới.

Hai câu trước đây còn mở đã chốt ở plan điều 49: thuế suất theo nơi gia công; khoản phải trả thuộc công ty của đơn và phòng của người phụ trách đơn.

