# Yêu cầu và Đơn hàng sản xuất: hợp đồng API

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.9 | 29/12/2026 | Agent 5 | **Đã có ở máy chủ** (migration sxdh843). Plan 0.24, điều 59 (bản 0.10), 61 L05, L11, L12, 62, 63, 67, 68 (bao-CR-810). Bốn ô `label_approval`, `packaging_survey`, `label_plan_ref`, `semi_plan_ref` chuyển từ dòng yêu cầu sang **dòng đơn** (migration chép giá trị cũ), đường đổi riêng `PATCH .../lines/{line_id}/checks` và `lines[].can_set_checks` (mục 6.11); `POST`, `PUT` đơn nhận trong một lần bốn ô, ghi chú dòng, đơn giá, ba ô chữ đầu đơn, `qty`/`qty_carton` (mục 6.3); dòng yêu cầu trả chữ, ngày đồng bộ và mảng `orders` tính từ đơn (mục 5.2); danh sách yêu cầu trả ngày dự kiến muộn nhất (5.1); gói đơn trả `created_at`, `last_return_date`, `processor_mismatch_codes`, `lines[].need_date`, `lines[].request_info` (6.4). | bao-CR-810 |
| 0.8 | 29/12/2026 | Agent 5 | Plan điều 61 L25 (bao-CR-810): hai người cùng sửa một phiếu. Yêu cầu và đơn có `content_version` (số nguyên, tăng mỗi lần nội dung sửa được đổi; migration sxdh841); Lưu (`PUT`) và Gửi duyệt (`POST .../submit`) nhận số màn đã đọc, lệch thì 409 mã `stale_document` (mục 2, dòng *Hai người cùng sửa*). Lập và sửa yêu cầu bỏ qua thêm `label_plan_ref`, `semi_plan_ref` (L05; trước đó sửa mà không gửi thì mất mã cũ) | bao-CR-810 |
| 0.7 | 29/12/2026 | Agent 3 | L08, L09 (mục 5.6), L13, L24, ngày gửi trước ngày đơn chỉ nhắc (mục 6.5). Plan điều 71: trả lại yêu cầu đã duyệt `POST .../return-approved`, cờ `can_return_approved` (mục 5.6). Plan điều 70: hộp đổi trạng thái `GET .../status-options` (nhóm, câu giải thích, hợp với đơn lúc này, hủy đơn tách riêng); lý do chỉ bắt buộc với Tạm ngưng, Chờ phương án, Hủy đơn; nhớ trạng thái tự động lúc đặt tay (`manual_auto_status`, `auto_moved`); `meta/statuses` thêm `group_code`, `hint`, `reason_required` (mục 6.7). Plan điều 69 (mục 6.9), ngày đủ NVL của đơn (mục 6.4) | bao-CR-810 |
| 0.6 | 29/12/2026 | Agent 3 | Plan điều 64: thẻ Công nợ nơi gia công trả thêm ba phần không chồng nhau `split`, mỗi khoản có số hóa đơn, yêu cầu thanh toán của khoản, người lập phiếu, ba phần của khoản; `unpriced_lines`, `has_content` (mục 8.1). Plan điều 66: định nghĩa ô bảy khối có nhóm hiển thị, nhãn ngắn, hàng và cột của bảng cấu thành; khung trả `groups[]` (mục 6.9) | bao-CR-810 |
| 0.5 | 29/12/2026 | Agent 3 | Plan điều 61 (bao-CR-810): L15 ô bảy khối có `lookup` và đường `meta/dept-lookup` (mục 6.9); L16 sửa ngày đủ sau khi khối đã duyệt `PATCH .../depts/{code}/ready-dates`, cờ `can_edit_dates` của khung (mục 6.9); L18 kho của lần nhập chỉ nhận kho của đơn, L20 nhắc ngày (mục 7.2); L22 đơn giá xét phạm vi công ty, chặn đơn đã đóng, đã hủy (mục 8.1) | bao-CR-810 |
| 0.4 | 29/12/2026 | Agent 5 | Plan điều 59 (bao-CR-810): dòng yêu cầu nhận `qty` (số chai, gói là số gốc, máy chủ lưu đúng số gửi lên); `request_kind` thành số (1 *Mới*, 2 *Xử lý*) kèm `request_kind_label`; lập và sửa bỏ qua `label_approval`, `packaging_survey`; gửi duyệt báo thiếu số lượng ở ô `lines[n].qty`; Excel xuất thêm cột *Loại yêu cầu*. Bản nháp đầu của 0.4 có đường `PATCH .../lines/{line_id}/checks` và cờ `can_set_checks` trên yêu cầu; plan 0.10 chuyển hai ô sang dòng đơn hàng nên đã bỏ, chưa từng lên máy chủ. Phần đồng bộ từ đơn (chữ duyệt nhãn, khảo sát, mã dự trù, ngày) chờ bản sau | bao-CR-810 |
| 0.3 | 26/12/2026 | Agent 5 | Khớp mã đã lập trình (lát b, c, d phía Agent 5) và plan mục 15 điều 18 tới 42. Thêm đường: `production-requests/meta/companies`, `/meta/requesters`, `/meta/pack-sizes`; `production-orders/meta/companies`, `/meta/processors`, `/meta/owners`; khung ghi bộ phận; lần nhập kho có `restore`; Tiến độ sản xuất. Ghi rõ: lỗi thiếu lý do 400 theo ô `reason` (điều 37), công ty trong phạm vi (điều 34, 42), đóng thiếu trả phần thiếu về chờ (điều 41), hai ô ngày khi chưa gửi chỉ nhắc (điều 38), ngày theo giờ Việt Nam (điều 39), hàm đồng bộ lần nhập (7.2b). In (6.10, 7.5) do Agent 3 làm theo thiết kế mẫu in | |
| 0.2 | 26/12/2026 | Agent 5 | Lát b đã lập trình. Thêm: lỗi theo ô nằm ở `error.details.errors`; nhận `sort_by`/`sort_dir`; nghĩa ba việc `write`, `approve`, `cancel` của đơn (mục 3.1); cảnh báo `no_flow`; Bỏ phần còn lại, danh mục gọn, `ids` khi xuất, tìm theo `legacy_code` (mục 6.1, 6.2; đề xuất của Agent 2) | |
| 0.1 | 26/12/2026 | Agent 5 | Nháp cổng 1, chờ Agent 3 rà. Dựng từ danh sách dữ liệu từng màn của Agent 2 (đọc từ bản mẫu màn hình) và [thiết kế dữ liệu 0.2](thiet-ke-du-lieu.md) | Cấp số khi bắt đầu lập trình |

Tài liệu này đi cùng [plan](plan.md), [bản mẫu màn hình](ban-mau-man-hinh.html), [thiết kế dữ liệu](thiet-ke-du-lieu.md) và [điều kiện xong](dieu-kien-nghiem-thu.md). Màn hình (Agent 2) đặt tên trường theo tài liệu này; chỗ nào màn cần mà ở đây thiếu thì báo Agent 5, không tự thêm.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Luật chung cho mọi đường gọi](#2-luật-chung-cho-mọi-đường-gọi)
3. [Quyền và phạm vi](#3-quyền-và-phạm-vi)
4. [Lát a: Luồng phê duyệt nhiều nhánh](#4-lát-a-luồng-phê-duyệt-nhiều-nhánh)
5. [Lát b: Yêu cầu sản xuất](#5-lát-b-yêu-cầu-sản-xuất)
6. [Lát c: Đơn hàng sản xuất tới bước gửi nơi gia công](#6-lát-c-đơn-hàng-sản-xuất-tới-bước-gửi-nơi-gia-công)
7. [Lát d: Nhập kho và tiến độ](#7-lát-d-nhập-kho-và-tiến-độ)
8. [Lát e: Lát 2](#8-lát-e-lát-2)
9. [Bảng tổng hợp đường gọi và ngưỡng](#9-bảng-tổng-hợp-đường-gọi-và-ngưỡng)
10. [Câu còn mở](#10-câu-còn-mở)

---

## 1. Mục đích

Liệt kê đủ mọi đường gọi mà mười hai màn M1 tới M12 ở [điều kiện xong mục 4.1](dieu-kien-nghiem-thu.md) cần: vào gì, ra gì, ai được gọi, lọc và sắp xếp theo gì, nhanh tới đâu. Chia theo năm lát làm và lên dev (plan mục 14): mỗi lát lên dev được một mình, lát sau chỉ thêm đường, không đổi đường của lát trước.

Đọc nhanh một đường gọi:

```text
GET /api/production-requests?status=20&company_id=3&page=1
→ 200 {"success": true, "data": {"total": 41, "items": [...], "status_counts": {...}}, "message": ""}
```

## 2. Luật chung cho mọi đường gọi

Theo luật API của ERP (`.claude/rules/chung-dat-ten-va-quy-uoc.md`), không đặt luật riêng.

| Luật | Cụ thể |
|---|---|
| Đường | Danh từ số nhiều, gạch nối: `/api/production-requests`, `/api/production-orders`. Việc không phải sửa dữ liệu thường (gửi duyệt, tách đơn, đóng đơn) là `POST .../{id}/<việc>` |
| Phong bì | Mọi kết quả bọc `success(data, message)`. Lỗi trả mã 400, 403, 404, 409 kèm câu tiếng Việt người dùng đọc được |
| Lỗi theo ô | Lỗi kiểm dữ liệu trả mã 400, phong bì lỗi chung của ERP: `error.code` = `validation_error`, `error.message` là câu đầu (kèm *và n lỗi khác*), `error.details.errors: [{"field": "lines[1].need_date", "message": "..."}]` để màn tô đúng ô. Một lần trả hết lỗi, không dừng ở lỗi đầu. Sai kiểu, số âm, chữ quá dài bị chặn ở schema, trả 422 như mọi phân hệ |
| Cảnh báo không chặn | Trả `warnings: [{"code": "...", "message": "..."}]` kèm dữ liệu đã lưu. Kiểm pháp lý, vượt số yêu cầu, bộ phận còn dòng chưa đạt đều là cảnh báo |
| Phân trang | `page` (từ 1), `page_size` mặc định 20, **trần 200** (dùng một hàm phân trang riêng; hàm `pagination` chung đang cho tới 5.000). Trả `total` và `items` |
| Sắp xếp | `sort=<trường>&order=asc|desc` (nhận cả `sort_by`, `sort_dir` của bảng dữ liệu chung), sắp ở máy chủ. Ô trống luôn nằm cuối dù chiều nào; hai dòng bằng nhau thì sắp tiếp theo `id` giảm dần để trang sau không lặp dòng |
| Trạng thái | Trả mã số kèm nhãn: `status`, `status_label`. Màu do giao diện giữ. Bảng mã nằm ở `status_catalog.py` và sinh ra TypeScript bằng `gen_status_ts.py` |
| Ngày | Chuỗi ISO: ngày `2026-12-26`, ngày giờ `2026-12-26T08:30:00`. Ngày trống là `null` |
| Số | Số lượng, tiền trả dạng chuỗi số thập phân như các phân hệ khác (`"3000.000"`), để không mất số lẻ |
| Tên đi kèm id | Người, công ty, nơi gia công, kho, sản phẩm trả kèm tên (`processor_id` và `processor_name`), màn không phải tra thêm |
| Khối thao tác | Gói chính của mỗi trang chi tiết trả `actions` do máy chủ tính (mục 3.3). Màn chỉ ẩn hiện nút theo khối này, không tự suy luật |
| Hai người cùng sửa (plan điều 61 L25) | Gói chi tiết của yêu cầu (5.2) và đơn (6.4), cùng kết quả lập đơn (`POST /api/production-orders`), trả `content_version` (số nguyên, phiếu mới là 1). Màn giữ số đọc được **lúc bắt đầu sửa** và gửi lại trong thân `PUT /api/production-requests/{id}`, `PUT /api/production-orders/{id}`, và thân `POST .../{id}/submit` (`{"content_version": 3}`; lưu kèm `submit: true` thì nằm ngay trong thân `PUT`). Lệch số đang lưu thì 409, `error.code` = `stale_document`, câu *Phiếu vừa có người khác lưu. Tải lại trang để xem bản mới rồi sửa lại*; bản 0.9 thêm `error.details` = `{"updated_by_name": "Nhân sự a2", "updated_at": "2026-12-29T10:15:07", "content_version": 5}` (người và giờ lưu sau cùng, số đang lưu); không đổi gì. Không gửi `content_version` (hoặc `null`, hoặc Gửi duyệt không có thân) thì máy chủ không kiểm, lưu như cũ: dành cho màn cũ và đường gọi tay. **Số chỉ tăng khi nội dung sửa được đổi**: lưu cả phiếu (`PUT`), sửa đầu đơn (`PATCH /production-orders/{id}`), ngày mốc (`/dates`), sửa dòng đơn (`/lines/{line_id}`); mỗi lượt cộng 1. Gửi duyệt, duyệt, trả lại, ghi lần nhập, tính lại trạng thái, khối bộ phận **không** tăng số, nên màn không bị 409 vì việc không đụng tới chữ đang gõ. Lưu xong trả gói mới kèm số mới; màn thay số đang cầm bằng số đó thì lần lưu tiếp ở cùng khung không bị 409 nhầm. Hai lượt tới cùng lúc thì máy chủ khóa phiếu, cho đi lần lượt: lượt sau thấy số mới và nhận 409 |
| Đếm câu truy vấn | Ngưỡng *số câu truy vấn* ở từng đường đo bằng bài kiểm đếm câu SQL, như bài kiểm hiệu năng của danh mục Sản phẩm. Ngưỡng thời gian đo trên dữ liệu thử 100.000 đơn |

Ví dụ phong bì khi lưu có cảnh báo:

```json
{"success": true, "message": "Đã lưu đơn DHSX00031",
 "data": {"id": 31, "warnings": [{"code": "over_request", "message": "Mã A: đặt 6.000, yêu cầu còn chờ 5.000"}]}}
```

## 3. Quyền và phạm vi

### 3.1 Khóa quyền

Ba khóa mới, khai đủ bảy sổ theo hướng dẫn thêm khóa quyền của repo.

| Khóa | Hành động dùng | Ai thường có |
|---|---|---|
| `production_request` | read, create, write, cancel, approve, export, print | Kinh doanh lập; Sản xuất xem |
| `production_order` | read, create, write, approve, cancel, export, print | Chuyên viên, Quản lý sản xuất, bảy bộ phận duyệt (chỉ xem) |
| `production_price` | read, write | Đơn giá gia công, thẻ công nợ. Giống khóa xem giá trị kho |

Bản 0.2 (theo phiếu kiểm Q10, Q22, Q26, Q27 và plan điều 30):

- `production_order.create` / `write`: lập, sửa, tách, gửi duyệt đơn, ghi lần nhập; `create` còn mở thẻ *Chờ lên đơn*. Chuyên viên và Quản lý sản xuất đều có (plan điều 30: Quản lý làm được mọi việc của Chuyên viên).
- `production_order.approve`: đổi trạng thái tay, *Trả về tự động*, *Bỏ phần còn lại*. Chuyên viên và Quản lý đều có. Duyệt của bảy bộ phận đi theo nhánh trên Luồng phê duyệt, không theo khóa này.
- `production_order.cancel`: chọn *Hủy đơn*, *Mở lại đơn* đã đóng, hoàn lại phần đã bỏ, đổi trạng thái hoặc trả về tự động trên đơn đang *Hủy đơn*. Chỉ Quản lý.
- Yêu cầu (plan điều 22): vai `mfg_sales` phạm vi *của mình* (lập, sửa, hủy), gán kèm `mfg_sales_team` phạm vi phòng (chỉ xem); `mfg_sales_head` phạm vi phòng có sửa, hủy, duyệt.

### 3.2 Phạm vi

| Khóa | Cột phạm vi (`SCOPE_FIELDS`) |
|---|---|
| `production_request` | `company`: `company_id`; `dept_id`: `department_id`; `owner`: `created_by`. Giống Yêu cầu mua hàng |
| `production_order` | `company`: `company_id`; `owner`: `created_by` |

Lấy một bản ghi theo id luôn qua `get_scoped`. Người không có quyền xem công ty nào thì không thấy đơn, yêu cầu, lần nhập của công ty đó ở bất kỳ đường nào, kể cả danh sách *Chờ lên đơn* và màn Tiến độ.

### 3.3 Khối thao tác

Gói chính của trang chi tiết trả:

```json
"actions": {
  "can_edit": true, "can_submit": false, "can_cancel": false, "can_approve": false, "can_return": false,
  "can_split": true, "split_disabled_reason": "",
  "can_close": false, "can_reopen": false,
  "can_change_status": true, "can_set_cancelled": false,
  "can_edit_sent_date": true, "can_edit_dates": true, "can_edit_texts": true,
  "can_edit_price": false, "can_upload": true, "can_create_order": false
}
```

Trường nào không áp cho chứng từ đó thì không trả (yêu cầu không có `can_split`). Lý do khóa nút trả ở trường `<tên>_disabled_reason` khi màn cần hiện câu giải thích.

### 3.4 Kinh doanh và dữ liệu của đơn

Kinh doanh có `production_request.read` nhưng không có `production_order.read`. Mọi chỗ yêu cầu hiện dữ liệu của đơn (thẻ đơn liên kết, thẻ nhập kho, nhãn đang vướng) đọc thẳng từ bảng đơn ở máy chủ, không qua quyền đơn, nhưng **bỏ `order_id` và `stock_doc_id`** khỏi kết quả và trả `can_open_order: false`. Gọi thẳng đường của đơn hay của phiếu kho thì nhận 403.

## 4. Lát a: Luồng phê duyệt nhiều nhánh

Phần bộ máy dùng chung do Agent 3 thiết kế (gói G1). Ở đây chỉ ghi những gì hai chứng từ cần từ bộ máy, để hai bên khớp.

| Cần | Cách đáp |
|---|---|
| Khai hai loại chứng từ | `production_request` (luồng một bước, chế độ cũ), `production_order` (chặng 1 Pháp lý; chặng 2 sáu nhánh chạy cùng lúc) |
| Mã nhánh trên việc duyệt | `branch_code` trên bước và trên việc duyệt bằng đúng `tab_production_dept.code` (`PHAP_LY`, `NVL`, `VTBB`, `GIA_VON`, `SU_CO`, `QLDL`, `QLSX`). Sản xuất đăng ký danh sách mã cho bộ máy để màn khai luồng chọn (plan 0.7, A1 chốt 8). Khung ghi của bộ phận (M9) dùng mã này trong đường dẫn: `/depts/NVL` |
| Bộ phận nào người xem thuộc về | Bộ máy trả danh sách mã nhánh mà người xem là người duyệt được (đích danh hoặc theo vai trò) cho một phiên duyệt. Khung ghi dùng danh sách này để quyết `can_edit` |
| Gọi lại khi đổi | Khi một nhánh xong (`on_branch_approved`), phiên trả lại, từ chối, rút, hoặc đủ duyệt, bộ máy gọi cầu nối của chứng từ trong cùng giao dịch. Cầu nối cập nhật `approval_state` (đủ duyệt 3, trả lại 4, từ chối 5, rút về 1), `approval_done`, `approval_total`, `approved_at`, khóa hoặc mở phần ghi của bộ phận theo luật ở thiết kế dữ liệu mục 4.9, rồi tính lại trạng thái đơn |
| Lịch sử phê duyệt | Thẻ *Lịch sử phê duyệt* đọc đường chung `GET /api/approvals/of/production_order/{id}` của bộ máy; khóa `stages[].branches[]` (thiết kế G1 mục 8) cho bảng *bộ phận, trạng thái, người ký, lúc ký*. Màn ghép `branches[].branch_code` với `dept_code` của khung ghi |
| Việc cần duyệt | Màn duyệt chung hiện hai loại chứng từ mới với số, tên nơi gia công hoặc công ty, người lập |

Ba đường riêng của đơn đi qua bộ máy (chi tiết ở mục 6.9): *Lưu và duyệt* của bộ phận, *Trả lại*, *Từ chối*. Lát a lên dev một mình được: chưa có chứng từ sản xuất thì bộ máy chạy luồng cũ y như trước.

## 5. Lát b: Yêu cầu sản xuất

Gốc đường: `/api/production-requests`.

### 5.1 Danh sách (M1)

`GET /api/production-requests`

| | |
|---|---|
| Vào | `q` (số yêu cầu, mã hoặc tên hàng, tên công ty), `status` (một hoặc nhiều mã, cách nhau dấu phẩy), `company_id`, `brand_id`, `requester_id`, `date_from`, `date_to` (theo ngày lập), `blocked=1`, `page`, `page_size`, `sort` (`code`, `request_date`, `status`), `order` |
| Ra | `total`, `items[]`, `status_counts` |
| Một dòng | `id`, `code`, `request_date`, `company_id`, `company_name`, `brand_id`, `brand_name`, `product_codes` (mảng mã hàng của các dòng), `received_pct` (chỉ có nghĩa từ khi đã duyệt; trước đó `null`), `status`, `status_label`, `blocked_statuses` (mảng mã trạng thái đơn đang vướng), `requester_id`, `requester_name`, và (bản 0.9, điều 62, 71) `expected_date` (ngày dự kiến có hàng **muộn nhất** trên mọi dòng, tính từ các đơn chưa hủy; `null` khi chưa đơn nào có ngày), `expected_diff_days` và `expected_need_date` (của dòng lệch nhiều nhất: số ngày dự kiến trừ ngày yêu cầu sẵn kho, dương là muộn, âm là sớm, 0 là đúng hẹn; `null` khi không dòng nào có cả hai ngày) |
| `status_counts` | Số yêu cầu theo từng trạng thái **với cùng bộ lọc trừ chính ô trạng thái**, ví dụ `{"10": 2, "20": 3, "40": 17}`. Màn hiện *Chờ duyệt (3)* trong ô chọn |
| Quyền | `production_request.read`, lọc theo phạm vi |
| Ngưỡng | 300 ms, tối đa 6 câu truy vấn (đếm, trang, đếm theo trạng thái, mã hàng của các dòng trong trang, tên) |
| Index dùng | `company_id, status, request_date`; `requester_id, request_date`; `department_id, request_date`; `company_id, blocked_mask`; `brand_id` |

Tìm `q` theo mã hàng là một điều kiện có dòng trỏ mã đó (`EXISTS` trên bảng dòng, index `product_code`). Ví dụ `q=A01` trả các yêu cầu có số bắt đầu bằng A01 hoặc có dòng mã A01.

`GET /api/production-requests/export` nhận đúng bộ lọc trên, trả tệp Excel đủ cột của danh sách kèm từng dòng sản phẩm (có cột *Loại yêu cầu* ghi chữ *Mới*, *Xử lý*; bản 0.9 thêm cột *Dự kiến có hàng* của từng dòng). Ngưỡng ở mục 7.6.

### 5.2 Gói chính của trang chi tiết (M2, M4)

`GET /api/production-requests/{id}`

| | |
|---|---|
| Ra: đầu | `id`, `code`, `request_date`, `company_id`, `company_name`, `brand_id`, `brand_name`, `requester_id`, `requester_name`, `department_name`, `status`, `status_label`, `approval_text` (ví dụ *Chờ Trưởng phòng Kinh doanh*), `approved_at`, `note`, `decision_reason`, `received_pct`, `blocked_statuses`, `actions` |
| Ra: `lines[]` | `id`, `line_no`, `product_id`, `product_code`, `product_name`, `legal_name`, `category_name`, `unit_id`, `unit_name`, `pack_size`, `lead_days`, `qty_carton`, `qty`, `need_date`, `wish_processor_id`, `wish_processor_name`, `qty_ordered`, `qty_produced`, `qty_received`, `qty_remaining` (số chưa lên đơn), `blocked_statuses`, và **mọi ô của popup dòng**: `request_kind` (số: 1 *Mới*, 2 *Xử lý*), `request_kind_label`, `bdm_btp_code`, `other_material_note`, `customer_material_note`, `min_sale_price`, `note` |
| Ra: `lines[]`, đồng bộ từ đơn (bản 0.9) | Xem bảng *Đồng bộ từ đơn* ngay dưới. Bốn ô `label_approval`, `packaging_survey`, `label_plan_ref`, `semi_plan_ref` **không còn** trên dòng yêu cầu |
| Ra: đầu (bản 0.9) | `created_at` (ngày giờ lập tới giây, UTC không múi như mọi mốc giờ của ERP; màn đổi giờ qua `toDate`), `content_version` (L25) |
| Ra: đầu, điều 72 | `earliest_need_date` (ngày yêu cầu sẵn kho sớm nhất trong các dòng), `expected_date`, `expected_diff_days`, `expected_need_date` (như danh sách mục 5.1), `order_count` (số đơn chưa hủy đã lên từ yêu cầu), `waiting_line_count` (số dòng còn chờ lên đơn). `department_name`, `requester_name` đã có |
| Quyền | `production_request.read`, `get_scoped` |
| Ngưỡng | 200 ms, tối đa 8 câu |

Popup dòng (M4) lấy dữ liệu từ gói này, không gọi thêm. `actions` gồm `can_edit`, `can_submit`, `can_cancel`, `can_approve`, `can_return`, `can_create_order` (chuyên viên có `production_order.create` và còn dòng chưa lên hết).

**Đồng bộ từ đơn** (plan điều 59 bản 0.10, L05, điều 62, 68; bản 0.9). Máy tính lúc đọc từ các đơn **chưa hủy** có dòng nối tới dòng yêu cầu, không lưu bản chép, cả yêu cầu trong một câu (không đọc từng dòng):

| Trường | Nghĩa | Ví dụ |
|---|---|---|
| `order_count` | Số đơn chưa hủy của dòng | 2 |
| `label_approved_count`, `packaging_surveyed_count` | Số đơn đã duyệt nhãn, đã khảo sát | 1, 2 |
| `label_approval_text` | `order_count` 0: *Chưa lên đơn*; đủ: *Đã duyệt*; một phần: *Đã duyệt 1/2 đơn*; chưa đơn nào: *Chưa duyệt* | *Đã duyệt 1/2 đơn* |
| `packaging_survey_text` | Như trên với *Đã khảo sát*, *Đã khảo sát 1/2 đơn*, *Chưa khảo sát* | *Đã khảo sát* |
| `label_plan_text`, `semi_plan_text` | Mã dự trù theo từng đơn, đơn chưa ghi thì *chưa ghi*; chưa lên đơn thì *Chưa lên đơn* | *DHSX00050: NH-12; DHSX00052: chưa ghi* |
| `sent_date`, `material_ready_date`, `expected_date` | Ngày gửi NCC, NCC đủ NVL, dự kiến có hàng: ngày **muộn nhất** trong các đơn; `null` khi chưa đơn nào có | `2027-01-24` |
| `expected_date_count` | Số đơn đã có ngày dự kiến (màn ghi *1/2 đơn có ngày*) | 1 |
| `expected_diff_days` | `expected_date` trừ `need_date`, dương là muộn, âm là sớm, 0 đúng hẹn; `null` khi thiếu một trong hai | 4 |
| `last_received_date` | Ngày nhận về kho công ty gần nhất (lần nhập loại 4 *Nhận về kho*, chưa bỏ) | `2027-01-10` |
| `orders[]` | Mỗi đơn của dòng: `order_id` (bỏ khi người xem không mở được đơn, mục 3.4), `order_code`, `processor_name`, `qty_ordered` (phần của dòng yêu cầu này), `expected_date`, `qty_produced`, `qty_received`, `label_approval`, `packaging_survey`, `label_plan_ref`, `semi_plan_ref`. **Không** có đơn giá, phần bộ phận ghi | |

`lead_days` (*Số ngày sản xuất*) tính lúc đọc bằng `need_date` trừ `request_date` (công thức sheet, plan 0.7 A1 chốt 9). Ví dụ lập 26/12, cần 20/01: 25 ngày.

### 5.3 Thẻ Đơn hàng sản xuất liên kết

`GET /api/production-requests/{id}/orders`

| | |
|---|---|
| Ra | `order_count` (số đơn khác nhau, cho chữ *n đơn*), `can_open_order` (người xem có `production_order.read` hay không), `items[]` một dòng cho mỗi dòng đơn trỏ tới yêu cầu |
| Một dòng | `order_id` (bỏ khi người xem không mở được đơn), `order_code`, `order_date`, `processor_name`, `request_line_id`, `product_code`, `status`, `status_label`, `approval_state`, `approval_done`, `approval_total`, `is_manual`, `warning` (`null`, `notice`, `late`), `sent_date`, `expected_date`, `qty_ordered`, `qty_produced`, `qty_received` |
| Quyền | `production_request.read`; xem mục 3.4 |
| Ngưỡng | 200 ms, tối đa 4 câu |

Số của dòng là phần của dòng đơn dành cho dòng yêu cầu này (cột `qty` của bảng nối), không phải cả dòng đơn.

### 5.4 Thẻ Nhập kho của yêu cầu

`GET /api/production-requests/{id}/receipts`

| | |
|---|---|
| Ra | `doc_count`, `can_open_order`, `items[]`: các lần nhập **đã vào sổ** (`state` 2, chưa bỏ) của mọi dòng đơn nối tới yêu cầu, mới nhất trước |
| Một dòng | `doc_date`, `stock_doc_code`, `kind`, `kind_label`, `product_code`, `qty`, `lot_no`, `warehouse_label` (kho nhận, ví dụ *Kho nơi gia công X / Dùng được*), `order_code`, `order_id` (bỏ khi không mở được đơn) |
| Quyền | `production_request.read`; xem mục 3.4 |
| Ngưỡng | 200 ms, tối đa 4 câu |

### 5.5 Lập, sửa, gửi duyệt (M3)

| Đường | Việc |
|---|---|
| `POST /api/production-requests` | Lập nháp. Quyền `create` |
| `PUT /api/production-requests/{id}` | Sửa khi nháp hoặc bị trả lại. Quyền `write`, `get_scoped` |
| `POST /api/production-requests/{id}/submit` | Gửi duyệt. Quyền `write` |
| `POST /api/production-requests/{id}/cancel` | Hủy khi chưa dòng nào lên đơn, kèm `reason`. Quyền `cancel` |

Vào của lập và sửa:

```json
{"company_id": 3, "brand_id": 7, "request_date": "2026-12-26", "note": "", "submit": false,
 "lines": [
   {"id": null, "product_id": 120, "qty_carton": "50", "qty": "5000", "pack_size": 100, "need_date": "2027-01-20",
    "wish_processor_id": 15, "request_kind": 1, "bdm_btp_code": "", "label_approval": 0, "packaging_survey": 0,
    "label_plan_ref": "", "semi_plan_ref": "", "other_material_note": "", "customer_material_note": "",
    "min_sale_price": null, "note": ""}
 ]}
```

- **Số chai, gói là số gốc (plan điều 59).** Gửi `qty` (chuỗi số thập phân, tối đa ba số lẻ, không âm) thì máy chủ lưu đúng số đó làm `qty`, và `qty_carton` = `qty` chia `pack_size` làm tròn ba số lẻ. Ví dụ quy cách 12, gửi `qty` 1000: lưu `qty` 1000, `qty_carton` 83,333 (không thành 999,996). `pack_size` 0 (mã chưa có quy cách) thì giữ `qty_carton` gửi lên. Không gửi `qty` (hoặc `null`) thì như cũ: `qty` = `qty_carton` nhân `pack_size` (50 thùng, 100 gói một thùng ra 5.000 gói). Màn nên luôn gửi cả hai ô.
- `request_kind` là số: 1 *Mới* (mặc định khi không gửi), 2 *Xử lý*. Số khác, hoặc chữ, trả 422. Bộ mã `production_request_kind` có trong `statuses.ts` sinh tự động.
- `label_approval`, `packaging_survey`, `label_plan_ref`, `semi_plan_ref`: bản 0.9 bỏ khỏi dòng yêu cầu (ghi trên dòng đơn, mục 6.11). Lập và sửa yêu cầu gửi kèm thì máy chủ bỏ qua, không lỗi. Plan điều 59 bản 0.10: hai ô này ghi trên dòng đơn hàng, yêu cầu chỉ hiện kết quả đồng bộ (bản hợp đồng sau). Màn gửi hay không gửi đều không lỗi.
- Gửi duyệt (lưu kèm `submit: true` hoặc POST `/submit`) đòi mỗi dòng có `qty` > 0 (lỗi ở ô `lines[n].qty`, chữ *Dòng n: chưa có số lượng*), `pack_size` từ 1 (`lines[n].pack_size`) và ngày yêu cầu sẵn kho. Ô `lines[n].qty_carton` không còn báo lỗi khi gửi duyệt.
- Dòng có `id` là sửa, `id` trống là thêm, dòng cũ không gửi lên là xóa. Chỉ được xóa dòng chưa lên đơn.
- `submit: true` là lưu rồi gửi duyệt. Chưa khai luồng duyệt cho Yêu cầu sản xuất (hoặc bộ máy tắt cho loại này) thì vẫn lưu, yêu cầu ở lại nháp, trả cảnh báo `no_flow`.
- Ra: gói chính như mục 5.2, kèm `warnings`.
- Ngưỡng: 300 ms cho yêu cầu 20 dòng.

### 5.6 Duyệt, trả lại của yêu cầu

Đi qua đường chung của Luồng phê duyệt (luồng một bước, chế độ cũ). Cầu nối của yêu cầu: đủ duyệt thì `status` sang 30 *Đã duyệt, chờ lên đơn* và các dòng mở ra ở thẻ *Chờ lên đơn*; trả lại thì sang 60 kèm `decision_reason`. Yêu cầu không có trạng thái *bị từ chối* riêng: người duyệt bấm *Từ chối* thì yêu cầu cũng sang 60 kèm lý do, nhật ký ghi hành động `reject` (trả lại ghi `return`); người lập sửa rồi gửi lại, hoặc hủy. Rút lại khi đang chờ duyệt thì về 10 *Nháp*.

Phần trăm đã nhận về của yêu cầu (`received_pct`) là trung bình phần trăm từng dòng trên số còn hiệu lực (`qty - qty_skipped`; dòng bỏ hết không tính), mỗi dòng chặn 100 (plan điều 28). Ô lọc *Người lập* đọc `GET /api/production-requests/meta/requesters` trả `[{id, name}]` những người đã lập yêu cầu trong phạm vi người xem. Gửi duyệt (POST `/submit` hoặc lưu kèm `submit: true`) cần thương hiệu, thiếu thì 400 theo ô `brand_id` (plan điều 33); lưu nháp được thiếu (điều 31). Công ty của yêu cầu (plan điều 42): máy chủ chỉ nhận công ty trong phạm vi ghi của người lập và là công ty trên hồ sơ của họ (công ty chính, kiêm nhiệm), sai thì 400 theo ô `company_id`; ô Công ty đọc `GET /api/production-requests/meta/companies` (trang lập, cần quyền lập) hoặc `...?request_id=` (trang sửa, cần quyền sửa yêu cầu đó), trả `[{id, name}]`. Lập yêu cầu cần tài khoản đã gắn hồ sơ nhân sự có phòng ban; chưa gắn thì trả 400 theo ô `requester_id`.

**Ngày lập và ngày sẵn kho (plan điều 61, L08, L09, bản 0.7).** Lập yêu cầu thì máy đặt `request_date` là hôm nay (giờ Việt Nam); sửa thì giữ ngày cũ; giá trị `request_date` gửi lên bị bỏ qua (ô trong thân không còn bắt buộc). Dòng có `need_date` trước ngày lập thì vẫn lưu, `warnings` có `need_before_request` với `field` `lines[i].need_date` (đếm từ 1 như lỗi của trang lập).

**Trả lại yêu cầu đã duyệt (plan điều 71, bản 0.7).** `POST /api/production-requests/{id}/return-approved` với `{"reason": "..."}` (bắt buộc, 400 theo ô `reason`). Quyền `production_request.approve` trong phạm vi (Trưởng phòng Kinh doanh). Chỉ khi yêu cầu ở 30 *Đã duyệt, chờ lên đơn* và không có đơn nào chưa hủy (kể cả đơn đã đóng) chứa dòng của nó; khác thì 409 (*Yêu cầu đã lên đơn DHSX... nên không trả lại được*). Máy khóa các dòng yêu cầu trước khi kiểm, cùng chiều với lập đơn, nên lập đơn và trả lại cùng lúc thì một bên đi sau và thấy bản mới. Kết quả: `status` 60 *Bị trả lại*, `decision_reason` là lý do, dòng rời thẻ *Chờ lên đơn*, ghi lịch sử *return*; người lập sửa rồi gửi duyệt lại như yêu cầu bị trả lại thường. Ra gói chính (5.2). Khối thao tác có thêm `can_return_approved`.

### 5.7 Danh mục cho trang lập

| Đường | Ra | Ghi chú |
|---|---|---|
| `GET /api/production-requests/meta/approver-preview?company_id=&department_id=` | Tên người hoặc nhóm sẽ nhận việc duyệt bước đầu | Ô *Người duyệt* trước khi gửi. Như đường xem trước người duyệt của Đơn mua hàng |
| `GET /api/products?...` (đường có sẵn) | `product_code`, tên, tên pháp lý, phân loại, đơn vị | Dùng lại đường tìm sản phẩm của danh mục; nếu thiếu tên pháp lý thì thêm trường, không lập đường mới |
| `GET /api/suppliers?is_processor=1` (đường có sẵn) | Nơi gia công | Lọc nhà cung cấp có cờ gia công |
| `GET /api/production-requests/meta/bom-lookup?q=&product_id=` (bản 0.9, L07) | Tối đa 20 mục `[{value, label}]`: `value` là mã bảng định mức, `label` là *mã · mã hàng*; có `product_id` thì chỉ bảng của mã đó | Ô *Mã BDM BTP* gõ tìm; mã chưa có vẫn gõ tay được, màn nhắc. Quyền `production_request.create` hoặc `write`. Cùng hàm với `production-orders/meta/dept-lookup?source=bom` |

`pack_size` gợi ý: lấy quy cách thùng gần nhất của mã (bảng quy cách của phần Kho). Người dùng sửa được; số trên dòng là số chép lại lúc lập. Đường: `GET /api/production-requests/meta/pack-sizes?product_ids=1,2` trả `[{product_id, pack_size}]` (quy cách của dòng phiếu kho đã xác nhận gần nhất; chưa có thì 0), quyền `production_request.create`.

## 6. Lát c: Đơn hàng sản xuất tới bước gửi nơi gia công

Gốc đường: `/api/production-orders`.

### 6.1 Danh sách đơn (M5, thẻ Danh sách đơn)

`GET /api/production-orders`

| | |
|---|---|
| Vào | `q` (số đơn, số đơn cũ trên sheet `legacy_code`, mã hàng, tên nơi gia công), `status` (một hoặc nhiều trong 18 mã, cách nhau dấu phẩy), `processor_id`, `warning` (`notice`, `late`), `owner_id`, `date_from`, `date_to` (theo ngày đơn), `approving=1` (đang duyệt), `manual=1` (đặt tay), `my_approval=1` (*Chờ tôi duyệt*: đơn có việc duyệt đang chờ người xem, như lọc *Duyệt của tôi* của Đơn mua hàng; đọc `tab_approval_task` theo index `assignee_employee_id, status` rồi lọc `entity_id`), `page`, `page_size`, `sort` (`code`, `order_date`, `sent_date`, `expected_date`), `order` |
| Ra | `total`, `items[]`, `status_counts` (như mục 5.1), `waiting_line_count` (số dòng yêu cầu đang chờ lên đơn, cho số trên thẻ *Chờ lên đơn*) |
| Một dòng | `id`, `code`, `order_date`, `processor_id`, `processor_name`, `product_codes`, `status`, `status_label`, `approval_state`, `approval_done`, `approval_total`, `is_manual`, `warning`, `sent_date`, `expected_date`, `qty_ordered_total`, `qty_produced_total`, `qty_received_total`, `owner_id`, `owner_name` |
| Quyền | `production_order.read`, lọc theo phạm vi |
| Ngưỡng | 300 ms, tối đa 6 câu |

Cảnh báo tính lúc đọc từ hai ngưỡng ở cấu hình (mặc định 3 và 5 ngày). Ví dụ: đơn lập ngày 18/12, hôm nay 26/12, chưa gửi: 8 ngày, quá 5, ra `late`. Đơn lập 18/12 gửi 20/12: 2 ngày, không cảnh báo. Lọc `warning=late` là: (chưa gửi và ngày đơn trước hôm nay quá 5 ngày) hoặc (đã gửi và `send_delay_days` lớn hơn 5).

`GET /api/production-orders/export` nhận cùng bộ lọc, thêm `ids=1,2,3` để xuất các đơn đã chọn; trả tệp Excel một dòng mỗi dòng đơn.

### 6.2 Thẻ Chờ lên đơn (M5)

`GET /api/production-orders/waiting-lines`

| | |
|---|---|
| Vào | `company_id`, `wish_processor_id`, `q` (mã hàng), `page`, `page_size`; sắp theo `need_date` tăng, rồi `id` |
| Một dòng | `request_line_id`, `request_id`, `request_code`, `product_id`, `product_code`, `product_name`, `qty`, `qty_ordered`, `qty_remaining`, `need_date`, `wish_processor_id`, `wish_processor_name`, `company_id`, `company_name`, `request_info` (bản 0.9, khối *Kinh doanh ghi* ở mục 6.4) |
| Quyền | `production_order.create` (thẻ chỉ hiện cho người lên đơn được), phạm vi công ty theo `production_order` |
| Ngưỡng | 300 ms, tối đa 6 câu |
| Index dùng | `is_open, need_date` trên dòng yêu cầu |

Bỏ phần còn lại (plan điều 19, tên theo màn của Agent 2):

- `POST /api/production-orders/waiting-lines/{request_line_id}/skip` với `{"reason": "..."}` (bắt buộc). Bỏ đúng số còn chờ lúc bấm. Quyền `production_order.approve`.
- `POST .../{request_line_id}/restore` với `{}`. Đưa phần đã bỏ về 0. Quyền `production_order.cancel` (Quản lý).
- Dòng trả thêm `qty_skipped`, `skip_reason`, `skipped_by_name`, `skipped_at`, `can_skip`, `can_restore`. Tham số `skipped=1` trả các dòng đã bỏ để hoàn lại.
- Số còn chờ = `qty - qty_ordered - qty_skipped`.

Danh mục gọn cho bộ lọc và form: `GET /api/production-orders/meta/processors?q=` trả `[{id, code, name}]` các nhà cung cấp có cờ nơi gia công còn dùng (người có `production_price.read` nhận thêm `vat_rate`, tỉ lệ như `processor_vat_rate`, ví dụ `"0.08"`, `"0"` là không tính thuế); `GET /api/production-orders/meta/owners` trả `[{id, name}]` những người đang phụ trách đơn. `GET /api/production-orders/meta/companies` trả `[{id, name}]` các công ty người xem lập đơn được (đúng điều kiện phạm vi `production_order.create` máy chủ kiểm khi lưu, plan điều 34); ô Công ty ở trang tạo, sửa đơn đọc đường này.

### 6.3 Trang tạo đơn (M6)

`GET /api/production-orders/prefill?request_line_ids=11,12,40`

Trả `suggested_processor_id`, `suggested_processor_name` (nơi mong muốn của dòng đầu), `suggested_company_id`, `suggested_company_name` (công ty của yêu cầu đầu), và mỗi dòng: `request_line_id`, `request_code`, `company_id`, `product_id`, `product_code`, `product_name`, `legal_name`, `unit_name`, `pack_size`, `brand_name`, `wish_processor_name`, `qty_remaining`, `request_info`, `category_name` (bản 0.9). Ngưỡng 200 ms, 4 câu. Hỏi đích danh nên trả cả dòng không còn số chờ; `qty_remaining` là số thô đã trừ mọi đơn kể cả đơn đang sửa (trang sửa đơn tự cộng lại phần dòng đó đang giữ).

`POST /api/production-orders`

```json
{"company_id": 3, "processor_id": 15, "order_date": "2026-12-26", "note": "",
 "lines": [{"request_line_id": 11, "product_id": 120, "qty_ordered": "5000", "qty_sample": "20"},
           {"request_line_id": null, "product_id": 131, "qty_ordered": "300", "qty_sample": "0"}]}
```

- Dòng có `request_line_id` thì máy tạo dòng nối với `qty` bằng `qty_ordered`; trống là dòng không từ yêu cầu.
- Đặt vượt số còn chờ: cảnh báo `over_request`, vẫn lưu. Ví dụ dòng yêu cầu 5.000, đã lên đơn 4.000, đơn này đặt 2.000: cảnh báo *đặt 2.000, còn chờ 1.000*.
- Nơi gia công khác nơi Kinh doanh mong muốn: cảnh báo, vẫn lưu.
- Dòng thuộc yêu cầu của công ty khác công ty của đơn: cảnh báo `company_mismatch`, vẫn lưu (plan 0.7 mục 15, A1 chốt 1). Phiếu kho của đơn ghi theo công ty của đơn.
- Ra: `id`, `code`, `content_version`, `warnings`. Quyền `production_order.create`. Ngưỡng 400 ms cho đơn 20 dòng.

**Bản 0.9 (plan điều 67, L05, L11, L12): `POST` và `PUT` nhận đủ ô của trang tạo và đơn nháp trong MỘT lần.** Thân thêm:

```json
{"company_id": 3, "processor_id": 15, "order_date": "2026-12-29", "note": "", "processor_note": "", "plan_change_note": "",
 "content_version": 4,
 "lines": [{"id": 77, "request_line_id": 11, "product_id": 120, "qty_ordered": "5000", "qty_sample": "20",
            "qty": "5000", "qty_carton": "250", "pack_size": 20, "note": "ghi chú của Sản xuất",
            "unit_price": "1250", "label_approval": 1, "packaging_survey": 0, "label_plan_ref": "NH-12", "semi_plan_ref": ""}]}
```

| Ô | Luật |
|---|---|
| `processor_note`, `plan_change_note` | Tùy chọn; không gửi (hoặc `null`) là giữ nguyên. Ghi cùng giao dịch với cả đơn |
| `lines[].qty_carton`, `lines[].qty` | L11: dòng đơn có ba ô thùng, quy cách, chai như điều 59. `qty_ordered` vẫn là số đặt (chai, gói) và là số gốc. Gửi `qty_carton` mà không gửi `qty_ordered` thì máy tính `qty_ordered` = thùng nhân quy cách. Gói ra có `qty_carton` = `qty_ordered` chia `pack_size`, ba số lẻ (quy cách 0 thì `null`). `qty` là tên khác của `qty_ordered`, gửi một trong hai |
| `lines[].pack_size` | L12: không gửi thì điền sẵn theo mã: dòng từ yêu cầu lấy quy cách của dòng yêu cầu; dòng ngoài yêu cầu lấy quy cách gần nhất của mã như `meta/pack-sizes` (chưa có thì giữ số đang lưu, dòng mới là 1 như trước) |
| `lines[].note` | Ghi chú của Sản xuất (L23). Không gửi (hoặc `null`) là giữ nguyên; dòng mới để trống |
| `lines[].unit_price` | Theo quyền: người có `production_price.write` thì ghi (có nhật ký như đường đơn giá 8.1); người không có quyền gửi thì bỏ qua, giữ số đang lưu, không báo lỗi. Không gửi là giữ nguyên |
| Bốn ô nhãn | Theo quyền như mục 6.11 từng ô; ô không có quyền thì bỏ qua, giữ số đang lưu, không báo lỗi. Không gửi là giữ nguyên; dòng mới là 0 và chuỗi rỗng |
| Dòng | Một đơn có cả dòng từ yêu cầu lẫn dòng ngoài yêu cầu; `PUT` thêm được dòng từ yêu cầu khác (đúng luật phạm vi và cảnh báo đang có) |
| Đổi nơi gia công | `PUT` đổi `processor_id` thì `label_approval` mọi dòng về 0 (nhãn do nơi gia công duyệt), ghi lịch sử, trả cảnh báo mã `label_reset` |

`PUT /api/production-orders/{id}` nhận đúng thân như trên, kèm `id` ở dòng đã có. Dùng cho nút *Sửa* khi đơn còn nháp, bị trả lại hoặc bị từ chối (plan 0.7, A1 chốt 2): đổi công ty, nơi gia công, ghi chú, số lượng, thêm và bỏ dòng. Dòng không gửi lên là bỏ; dòng đã có lần nhập vào sổ thì không bỏ được. Quyền `write`.

- Đổi `processor_id` hoặc `company_id` thì lần gửi duyệt sau **duyệt lại từ đầu** cả bảy bộ phận: máy bỏ cờ giữ kết quả cho lần gửi đó và mở khóa mọi phần bộ phận ghi. Sửa thứ khác thì giữ kết quả các nhánh đã duyệt (plan mục 15, A1 chốt 11).
- Ra kèm `approval_reset: true|false` để màn báo *Đổi nơi gia công hoặc công ty: bảy bộ phận sẽ duyệt lại từ đầu*.
- Đơn không từ yêu cầu thêm được nhiều dòng: mọi dòng `request_line_id` trống, `product_id` chọn tự do (A1 chốt). Hai dòng cùng mã trong một đơn: cảnh báo, không chặn.

Bản 0.3 (lát c phần một, đã có ở máy chủ): `POST` trả `warnings` mã `over_request`, `processor_mismatch`, `company_mismatch`, `duplicate_product`; lỗi theo ô như mục 2. Dòng có `pack_size` tùy chọn (trống thì lấy của dòng yêu cầu). Dòng yêu cầu chỉ lên một dòng trong một đơn, mã hàng phải đúng mã của dòng yêu cầu. `approval_reset` đã trả; cờ *không giữ kết quả* cho lần gửi sau nối vào bộ máy khi bản G1 lên. Sửa sau rà của Agent 4: dòng yêu cầu ngoài phạm vi lên đơn của người gọi trả 400 theo ô `lines[i].request_line_id` (không lộ số chờ hay mã yêu cầu); công ty đích ngoài phạm vi ghi trả 400 theo ô `company_id`; `approval_reset` chỉ đúng khi đơn đã từng gửi duyệt. `can_close` chỉ đúng khi đã nhận về một phần và đơn chưa đóng, chưa hủy (đóng đơn chưa nhận gì trả 409). Ngày đủ NVL và ngày dự kiến ghi khi chưa có ngày gửi thì vẫn lưu, trả `warnings` mã `no_sent_date` (điều 26, nhắc không chặn). Đơn *Hoàn thành* hoặc *Hủy đơn* không có cảnh báo trễ. Hủy đơn đang duyệt đưa `approval_state` về 1. Mọi thao tác bắt lý do (hủy yêu cầu, bỏ phần còn lại, đổi trạng thái tay, đóng đơn thiếu): thiếu hoặc toàn khoảng trắng trả 400 theo ô `reason` (plan điều 37). Kiểm phạm vi dòng yêu cầu và công ty nằm trong hàm lưu đơn nên áp cho cả lập, sửa và thêm dòng lẻ (`POST /lines`). Tách đơn: phần các bộ phận đã ghi đi theo dòng và được mở khóa (điều 35).

**Điều 36 (đã có từ khi nối G1):** `PATCH .../lines/{line_id}` nhận người có `production_order.read` đang giữ việc duyệt nhánh `SU_CO`: chỉ sửa được `qty_sample` (ô khác 403). Sửa số đặt lúc đơn đang duyệt thì máy ghi thông báo cho những người đã duyệt hoặc được giữ kết quả trong phiên đang chạy. Lưới bảy bộ phận: màn đọc `GET /api/approvals/of/production_order/{id}` của bộ máy (`stages[].branches[]`, `state` done hoặc kept là phần đó đã khóa).

### 6.4 Gói chính của trang chi tiết (M7 thẻ 1 và 2)

`GET /api/production-orders/{id}`

| | |
|---|---|
| Ra: đầu | `id`, `code`, `company_id`, `company_name`, `requests` (mảng `{id, code}`), `processor_id`, `processor_name`, `owner_id`, `owner_name`, `order_date`, `sent_date`, `material_ready_date`, `expected_date`, `plan_change_note`, `processor_note`, `note`, `split_from` (`{id, code}` hoặc `null`) |
| Ra: trạng thái | `status`, `status_label`, `status_mode` (1 máy, 2 tay), `auto_status`, `auto_status_label` (luật tự động lúc này cho ra gì), `manual_by_name`, `manual_at`, `manual_reason`, `closed`, `close_reason`, `fully_received` |
| Ra: duyệt | `approval_state`, `approval_done`, `approval_total`, `approved_at` |
| Ra: số máy tính | `warning`, `delay_days`, `material_ready_all_date` (ngày muộn nhất trong các ngày đủ **nội bộ** của khối Nguyên liệu và khối Vật tư bao bì trên mọi dòng; `null` khi còn dòng nào thiếu ở một trong hai khối, màn ghi *Chưa đủ*; sửa ngày đủ ở khung hoặc qua `PATCH .../ready-dates` thì số này đổi theo; đã có ở máy chủ từ bản 0.6), `processor_check` (`match` *Đúng NCC* hoặc `mismatch` *Sai NCC*: nơi gia công thực tế so với nơi Kinh doanh đề xuất; `null` khi không dòng nào có nơi đề xuất), `last_receipt_date`, `qty_invoiced_not_received_total` |
| Ra: `lines[]` | `id`, `line_no`, `product_id`, `product_code`, `product_name`, `legal_name`, `category_name`, `unit_name`, `pack_size`, `brand_name`, `qty_ordered`, `qty_sample`, `qty_sent`, `qty_produced`, `qty_invoiced`, `qty_received`, `qty_returned`, `qty_remaining`, `produce_label` (`under`, `exact`, `over`), `receipt_count`, `request_line_id`, `request_code`, `wish_processor_name` |
| Ra: `lines[]`, bản 0.9 | `qty_carton` (L11), `qty_invoiced_not_received` (điều 72, có hóa đơn mà chưa nhận về, không âm), `note`, `unit_price` (chỉ khi người xem có `production_price.read`, không thì không có khóa), `label_approval`, `packaging_survey`, `label_plan_ref`, `semi_plan_ref`, `can_set_checks` (mục 6.11), `need_date` (ngày yêu cầu sẵn kho của dòng yêu cầu, `null` khi dòng ngoài yêu cầu), `request_info` (bên dưới) |
| Ra: đầu, điều 72 | `requests[]` thêm `brand_name`, `requester_name` của yêu cầu nguồn; `earliest_need_date`; `processor_vat_rate` (tỉ lệ, ví dụ `0.08`; chỉ có khóa khi `actions.can_view_price`); `last_receipt_date` là *NCC nhập kho gần nhất*: chỉ lần nhập thành phẩm, mẫu, dư (nhận về, trả hàng không tính); đơn cũ tính lại bằng `scripts/tinh_lai_ngay_nhap_san_xuat.py --ghi`. Mọi trường chỉ xem có ở cả đơn nháp |
| Ra: đầu, bản 0.9 | `created_at` (ngày giờ lập tới giây), `content_version` (L25), `last_return_date` (ngày nhận về kho công ty gần nhất: lần nhập loại 4 *Nhận về kho*, chưa bỏ; khác `last_receipt_date` là ngày nhập kho ở nơi gia công), `processor_mismatch_codes` (mảng mã hàng của dòng có nơi Kinh doanh đề xuất khác nơi gia công của đơn, dải *Cần chú ý*), `qty_invoiced_not_received_total` (đã có) |
| Ra | `actions` (mục 3.3) |
| Quyền | `production_order.read`, `get_scoped` |
| Ngưỡng | 200 ms, tối đa 8 câu |

Số tính lúc đọc, ví dụ dòng đặt 5.000, mẫu 20, đã làm 3.000: `qty_sent` 5.020, `qty_remaining` 2.020, `produce_label` `under`.

`request_info` (bản 0.9, plan điều 66, 67: *Kinh doanh ghi ở yêu cầu*, chỉ xem), `null` khi dòng ngoài yêu cầu: `{request_id, request_code, request_kind, request_kind_label, bdm_btp_code, other_material_note, customer_material_note, note, need_date, wish_processor_id, wish_processor_name, brand_name, requester_name}`. Cùng khối này có ở `waiting-lines` (6.2), `prefill` (6.3) và popup dòng (7.1).

### 6.5 Sửa đầu đơn, ngày mốc, số đặt

| Đường | Vào | Luật |
|---|---|---|
| `PATCH /api/production-orders/{id}` | Một hoặc nhiều trong: `owner_id`, `order_date`, `plan_change_note`, `processor_note`, `note` | Sửa nhanh từng ô ở mọi bước. Đổi nơi gia công, công ty, dòng thì qua `PUT` ở mục 6.3. Quyền `write` |
| `PATCH /api/production-orders/{id}/dates` | `sent_date`, `material_ready_date`, `expected_date` (gửi `null` để xóa) | `sent_date` chỉ nhận khi đơn đủ duyệt (`can_edit_sent_date`). Ghi ngày gửi thì máy tính `send_delay_days`. Lưu xong tính lại trạng thái |
| `PATCH /api/production-orders/{id}/lines/{line_id}` | `qty_ordered`, `qty_sample`, `note` | Sửa được cả sau khi gửi, không phải duyệt lại, có nhật ký (plan mục 15, câu 10). Bộ phận Sự cố sửa được `qty_sample` |
| `POST /api/production-orders/{id}/lines` và `DELETE .../lines/{line_id}` | Như một dòng ở mục 6.3 | Chỉ khi chưa gửi duyệt hoặc bị trả lại |
| `POST /api/production-orders/{id}/submit` | không | Gửi duyệt cả đơn. Quyền `write` |

Ra của ba đường đầu: gói chính rút gọn gồm đầu, trạng thái, `actions`, `status_changed` (`{from_label, to_label}` hoặc `null`) để màn báo *Trạng thái đơn: Đã có lịch SX*. Ngưỡng 300 ms.

**Ngày đơn và ngày gửi (plan điều 61, L24; A1 chốt, bản 0.7).** Lập đơn thì máy đặt `order_date` là hôm nay (giờ Việt Nam); sửa cả đơn (`PUT`) giữ ngày cũ; `order_date` gửi lên ở `POST`, `PUT`, `PATCH` bị bỏ qua (ô trong thân không còn bắt buộc). `PATCH .../dates` với `sent_date` trước ngày đơn (đơn lập trên ERP sau khi đã gửi nơi gia công) vẫn lưu, `warnings` có `sent_before_order` với `field` `sent_date`; `send_delay_days` khi đó là 0, không âm. Các chặn khác về ngày gửi giữ nguyên (đơn chưa đủ duyệt, sau hôm nay).

**Hạ số đặt (plan điều 61, L13, bản 0.7).** `PATCH .../lines/{line_id}` và lưu lần nhập (7.2) có `qty_ordered` thấp hơn số đã nhận về của dòng thì vẫn lưu, `warnings` có `ordered_below_received`. Số còn phải làm `qty_remaining` ở popup dòng và kết quả lưu lần nhập không âm (thấp nhất 0).

**Người phụ trách (plan điều 70, L14, bản 0.7).**
- `GET /api/production-orders/{id}/owner-options` (quyền `production_order.write` trong phạm vi): `[{"id", "name", "code", "is_current"}]`, nhân sự có `production_order.write` phạm vi Phòng ban, Công ty hoặc Tất cả mà phạm vi phủ được đơn này (tài khoản đang mở, hồ sơ đang làm, không tính vai Quản trị), xếp theo tên; luôn kèm người đang phụ trách.
- `PATCH /{id}` với `owner_id` khác người hiện tại: chỉ người có `production_order.cancel` trong phạm vi (Quản lý sản xuất) đổi được, khác thì 403; người được chọn phải nằm trong `owner-options`, khác thì 400 theo ô `owner_id`; mỗi lần đổi ghi lịch sử *người phụ trách A -> B*. Gửi lại đúng người cũ không tính là đổi.
- Đơn đã đóng hoặc đã hủy: đổi `owner_id` trả 409; ba ô ghi chú vẫn sửa được (`order_date` luôn bị bỏ qua, L24).
- Gói chính `actions` có thêm `can_edit_owner` (có `cancel` trong phạm vi và đơn chưa đóng, chưa hủy): đúng thì màn vẽ ô chọn người phụ trách ở Thông tin chung, lưu ngay; sai thì chỉ xem.

Ví dụ: đơn *Chưa gửi đơn, đủ duyệt*; ghi `sent_date` 26/12 thì trạng thái sang *Chưa có lịch SX*; ghi thêm `expected_date` 10/01 thì sang *Đã có lịch SX*.

### 6.6 Tách đơn (M12)

| Đường | Vào, ra |
|---|---|
| `GET /api/production-orders/{id}/split-targets` | Đơn đích hợp lệ: cùng công ty, cùng nơi gia công, chưa gửi, chưa gửi duyệt, chưa hủy. Mỗi đơn `id`, `code`, `product_codes` |
| `POST /api/production-orders/{id}/split` | `{"line_ids": [52], "target_order_id": null}`. Trống là đơn mới. Ra `target_order_id`, `target_order_code` |

Luật: chỉ khi đơn gốc chưa gửi nơi gia công; không chuyển hết mọi dòng (400 *Phải giữ lại ít nhất một dòng ở đơn gốc*); dòng chuyển mang theo dòng nối yêu cầu và phần các bộ phận đã ghi; đơn gốc giữ phiên duyệt; đơn mới có `split_from_id` và duyệt lại từ đầu; nhật ký hai đơn ghi dòng nào đi đâu. Quyền `write`. Ngưỡng 400 ms.

### 6.7 Đổi trạng thái tay, trả về tự động (M12)

| Đường | Vào, ra |
|---|---|
| `GET /api/production-orders/meta/statuses` | 18 trạng thái: `code`, `label`, `group` (`manual` nhóm đổi tay, đứng trước; `auto` nhóm máy thường tự đặt, đứng sau, chỉ chọn khi máy đặt sai), `manager_only` (chỉ Quản lý sản xuất: *Hủy đơn*). Đọc một lần, màn giữ lại |
| `POST /api/production-orders/{id}/status` | `{"status": 130, "reason": "Nơi gia công báo chờ kiểm nhãn"}` (130 là *Kiểm tra nhãn*, bảng mã ở thiết kế dữ liệu mục 4.3). Lý do chỉ bắt buộc với Tạm ngưng, Chờ phương án, Hủy đơn (điều 70). Ra như mục 6.5 |
| `POST /api/production-orders/{id}/status/auto` | Bỏ đặt tay, máy tính lại ngay. Ra như mục 6.5 |

**Hộp đổi trạng thái (plan điều 70, bản 0.7).** Luật tự đặt và 18 trạng thái giữ nguyên.

`GET /api/production-orders/{id}/status-options` (quyền `production_order.approve` trong phạm vi):

```json
{"status": 60, "status_mode": 2, "auto_status": 40, "auto_status_label": "Đã có lịch SX",
 "groups": [{"code": "blocked", "name": "Đang vướng", "items": [
   {"code": 160, "label": "Tạm ngưng", "hint": "Dừng lại, chưa làm tiếp", "reason_required": true, "suitable": true}]}],
 "hidden_count": 4, "can_cancel": true,
 "cancel": {"code": 180, "label": "Hủy đơn", "reason_required": true}}
```

- Lựa chọn đầu tiên trên màn là *Để máy tự đặt*, ghi `auto_status_label`; chọn nó thì gọi `POST .../status/auto`. Trạng thái máy tự đặt (sáu trạng thái) và *Hoàn thành* không nằm trong `groups`.
- Ba nhóm theo thứ tự: `blocked` *Đang vướng* (Tạm ngưng, Kiểm tra nhãn, Chờ ký BB nhãn, Chờ nhập kho NL/BTP, Chờ phương án, Chờ lấy hóa đơn); `at_processor` *Đang làm ở nơi gia công* (Thành phẩm dở dang, Hàng sẵn kho, TP lẻ tồn kho NCC); `arrived` *Hàng đã về* (Đã lấy hàng chờ kq, Đủ điều kiện giao hàng). Mỗi mục có `hint` một câu.
- `suitable`: hợp với đơn lúc này. Màn mặc định chỉ hiện mục `suitable`, nút *Xem thêm `hidden_count` trạng thái* hiện hết; chọn mục không hợp vẫn được, máy không chặn. Luật hợp (số cộng các dòng): Tạm ngưng luôn hợp; Kiểm tra nhãn, Chờ ký BB nhãn khi đơn chưa đóng; Chờ nhập kho NL/BTP khi đã gửi đơn và chưa sản xuất được gì; Chờ phương án khi đã sản xuất được; Chờ lấy hóa đơn khi đã nhận về và số có hóa đơn ít hơn số đã sản xuất; Thành phẩm dở dang khi đã gửi đơn và sản xuất ít hơn số gửi (đặt cộng mẫu); Hàng sẵn kho, TP lẻ tồn kho NCC khi sản xuất nhiều hơn nhận về; Đã lấy hàng chờ kq, Đủ điều kiện giao hàng khi đã nhận về. Trạng thái đang đặt tay luôn `suitable`.
- `cancel` tách riêng (nút đỏ ở chân hộp), chỉ khi `can_cancel` (có `production_order.cancel`).
- `GET .../meta/statuses` trả thêm `group_code` (`blocked`, `at_processor`, `arrived`, `auto`, `final`), `hint`, `reason_required` cho màn khác dùng.

Lý do (`POST .../status`): **chỉ bắt buộc với Tạm ngưng (160), Chờ phương án (100), Hủy đơn (180)**; thiếu thì 400 theo ô `reason`. Trạng thái khác gửi lý do rỗng được.

Nhắc khi trạng thái đặt tay đã cũ: lúc đặt tay máy nhớ trạng thái tự động khi đó. Gói chính đơn (6.4) trả thêm `manual_auto_status`, `manual_auto_status_label` (trạng thái tự động lúc đặt tay; `null` khi đang tự động hoặc đơn đặt tay từ trước bản này) và `auto_moved` (`true` khi đang đặt tay mà trạng thái tự động hiện tại `auto_status` khác lúc đặt tay). Màn hiện ở dải *Cần chú ý*: *Đơn đã sang bước {auto_status_label}* kèm nút *Để máy tự đặt lại*. Chỉ nhắc, máy không tự đè.

Mỗi lần đổi ghi một dòng `tab_production_status_log`. *Hoàn thành* không chọn tay (đi qua *Đóng đơn*), gửi lên thì 400 theo ô `status`; `meta/statuses` trả thêm `selectable`. Hủy đơn đã có lần nhập vào sổ trả `warnings` mã `has_receipts`. Chọn *Hủy đơn* cần `production_order.cancel`; đơn đã có lần nhập vào sổ thì cảnh báo, không chặn. Đơn đang *Hủy đơn* thì chỉ người có `production_order.cancel` đổi trạng thái hoặc trả về tự động (plan 0.7, A1 chốt 4).

### 6.8 Đóng đơn, mở lại

| Đường | Luật |
|---|---|
| `POST /api/production-orders/{id}/close` (plan điều 41: đóng khi nhận thiếu thì phần chưa nhận quay lại *Chờ lên đơn* của yêu cầu, như hủy đơn; ví dụ đặt 2.100, nhận 500, đóng: 1.600 quay lại chờ) | `{"reason": ""}`. `fully_received` sai thì lý do bắt buộc. Bỏ chế độ đặt tay, trạng thái sang *Hoàn thành*. Ba số đã sản xuất, có hóa đơn, đã nhận về của một dòng chưa khớp nhau thì trả `warnings` `numbers_mismatch`, vẫn đóng (plan 0.7, A1 chốt 3 và 6). Quyền `write` |
| `POST /api/production-orders/{id}/reopen` | Chỉ Quản lý sản xuất (`cancel`). Trạng thái tính lại. Phần thiếu lại tính là đã lên đơn; dòng yêu cầu lúc đó đã lên nơi khác thì trả `warnings` mã `over_request`, không chặn (plan điều 41) |

### 6.9 Khung ghi của bộ phận (M9)

`GET /api/production-orders/{id}/depts/{dept_code}`

| | |
|---|---|
| Ra | `dept_code`, `dept_name`, `stage`, `fields[]` (`field_key`, `label`, `data_type`, `options`), `state_options[]`, `locked`, `can_edit`, `approved_by_name`, `approved_at`, `rows[]` |
| Một dòng | `order_line_id`, `product_code`, `product_name`, `qty_ordered`, `unit_name`, `state`, `ready_date_internal`, `ready_date_tax`, `values` (khóa theo `field_key`), và `qty_sample` khi là bộ phận Sự cố |
| Quyền | `production_order.read` để xem; `can_edit` đúng khi người xem là người duyệt được của nhánh này và phần chưa khóa |
| Ngưỡng | 200 ms, tối đa 4 câu |

| Đường | Việc |
|---|---|
| `PUT /api/production-orders/{id}/depts/{dept_code}` | `{"rows": [{"order_line_id": 52, "state": 1, "ready_date_internal": "2027-01-05", "values": {"formula": "CT-01"}}]}`. Lưu, chưa duyệt |
| `POST /api/production-orders/{id}/depts/{dept_code}/approve` | Như trên kèm `comment`. Lưu rồi duyệt nhánh trong cùng giao dịch. Còn dòng chưa ở trạng thái đạt của khối thì trả `warnings`, vẫn duyệt |
| `POST /api/production-orders/{id}/depts/{dept_code}/return` | `{"reason": ""}`. Trả lại để sửa; lý do bắt buộc |
| `POST /api/production-orders/{id}/depts/{dept_code}/reject` | `{"reason": ""}`. Từ chối cả đơn |

Định nghĩa ô lấy từ `tab_production_dept_field` (thiết kế dữ liệu mục 4.8), **màn dựng khung theo đúng định nghĩa, không viết cứng ô**:

| Trường | Ý nghĩa |
|---|---|
| `field_key` | Khóa không đổi, cũng là khóa trong `values` |
| `label` | Nhãn hiện trên màn |
| `data_type` | 1 chữ, 2 ngày, 3 số, 4 chọn |
| `options` | Mảng `{value, label}` khi là ô chọn; `null` khi không |

Hai ngày đủ không nằm trong `fields` mà là hai cột cố định `ready_date_internal`, `ready_date_tax`; trả thêm `has_ready_dates` (đúng ở khối Nguyên liệu và khối Vật tư bao bì) để màn biết có hiện hai cột này không. `state_options` là mảng `{value, label}` của bộ trạng thái khối (`state_set`).

Ví dụ một phần kết quả của khối Nguyên liệu:

```json
{"dept_code": "NVL", "has_ready_dates": true, "locked": false, "can_edit": true,
 "state_options": [{"value": 1, "label": "Đủ tồn"}, {"value": 3, "label": "Mua"}],
 "fields": [{"field_key": "formula", "label": "Công thức", "data_type": 1, "options": null}],
 "rows": [{"order_line_id": 52, "product_code": "A01", "state": 3, "ready_date_internal": "2027-01-05",
           "ready_date_tax": null, "values": {"formula": "CT-01"}}]}
```

**Ô chọn có gõ tìm (plan điều 61, L15, bản 0.5).** Mỗi phần tử `fields[]` có thêm `lookup`:

| `lookup` | Ô | Danh mục |
|---|---|---|
| `company_or_processor` | Pháp lý: *Đơn vị sản xuất trên nhãn* | Công ty và nơi gia công |
| `processor` | Pháp lý: *Đơn vị nơi gia công bán hàng* | Nơi gia công |
| `company` | Pháp lý: *Công ty cấu thành*, *Công ty nhận hóa đơn từ nơi gia công* | Công ty |
| `bom` | Nguyên liệu, Vật tư bao bì: *Mã bảng định mức (nội bộ)*, *(thuế)* | Bảng định mức |
| `null` | Mọi ô khác, kể cả năm ô cấu thành | Ô chữ như cũ |

- `data_type` của các ô này vẫn là 1 (chữ). Giá trị lưu vẫn là chữ trong `values`: chọn từ danh sách thì màn ghi đúng `value` của mục chọn; người dùng vẫn gõ tay được chữ không có trong danh mục. Dữ liệu cũ giữ nguyên.
- `GET /api/production-orders/meta/dept-lookup?source=<lookup>&q=<chữ gõ>&product_id=<id>` trả tối đa 20 mục `[{"value", "label"}]`. Công ty: `value` là tên công ty, `label` là *mã · tên*. Nơi gia công: `value` là tên, `label` là *mã · tên*. Bảng định mức: `value` là mã bảng, `label` là *mã · mã hàng*; gửi `product_id` (mã hàng của dòng) thì chỉ lấy bảng của mã đó. Tìm theo mã hoặc tên chứa chữ gõ. `source` lạ trả 400. Quyền `production_order.read`. Ngưỡng 150 ms, 1 câu (`company_or_processor` 2 câu).
- Lưu (`PUT`, `approve`) mà chữ của ô có `lookup` không khớp mục nào trong danh mục (so không phân biệt hoa thường, bỏ khoảng trắng đầu cuối) thì vẫn lưu và trả cảnh báo `not_in_list` (*Chưa có trong danh mục: Dòng 1, Mã bảng định mức (nội bộ): BDM-X*).

**Nhóm hiển thị (plan điều 66, bản 0.6).** Mỗi phần tử `fields[]` có thêm `group_code`, `group_name`, `short_label` (nhãn ngắn trong nhóm; rỗng thì màn chỉ hiện tên nhóm), `grid_row`, `grid_col` (chỉ ô cấu thành có, còn lại chuỗi rỗng). `fields[]` đã xếp theo thứ tự hiện. Khung trả thêm `groups[]` đúng thứ tự hiện, màn vẽ theo đây, không viết cứng:

| Trường của nhóm | Ý nghĩa |
|---|---|
| `code`, `name` | Mã nhóm, tên nhóm hiện bên trái |
| `layout` | `fields`: các ô của nhóm (lọc `fields[]` theo `group_code`) xếp cạnh nhau, nhãn là `short_label`. `grid`: bảng, hàng là `rows`, cột là `cols`, ô ở giao `grid_row` và `grid_col`; giao không có ô thì để trống. `ready_dates`: hai cột cố định `ready_date_internal`, `ready_date_tax`, nhãn trong `items` |
| `rows`, `cols` | Chỉ ở `grid`: mảng `{code, label}` |
| `items` | Chỉ ở `ready_dates`: `[{"key": "ready_date_internal", "label": "Nội bộ"}, {"key": "ready_date_tax", "label": "Thuế"}]` |

Cách chia (mẫu BG, CTM ở bản mẫu 2.1):

| Khối | Nhóm theo thứ tự |
|---|---|
| Pháp lý | `LABEL` *Trên nhãn* (Ngày sản xuất in trên bao bì, Đơn vị sản xuất trên nhãn); `INVOICE` *Hóa đơn* (Đơn vị NCC bán hàng, Công ty nhận hóa đơn, Công ty cấu thành, Dòng hóa đơn); `CONCLUSION` *Kết luận* (Rủi ro phải chấp nhận, Ghi chú) |
| Nguyên liệu | `READY_DATES` *Ngày đủ*; `BOM` *Mã định mức* (Nội bộ, Thuế); `SEMI` *Bán thành phẩm* (Ngày sản xuất, Công thức, Màu); `COMPOSITION` *Cấu thành*; `NOTE` *Ghi chú* |
| Vật tư bao bì | `READY_DATES`; `BOM`; `PACKAGING` *Vật tư* (Chai, xô, can; Nắp; Nhãn, túi; NDT; Thùng); `COMPOSITION`; `NOTE` |
| Sự cố | `INCIDENT` *Sự cố* (Sự cố có liên quan); `NOTE` |
| QLDL | `POLICY` *Chính sách* (Mã số chính sách giá, Hóa đơn lấy từ NCC); `NOTE` |
| Giá vốn, Quản lý sản xuất | `NOTE` |

Nhóm, nhãn ngắn, hàng, cột là cột của `tab_production_dept_field` (`group_code`, `group_name`, `short_label`, `grid_row`, `grid_col`, migration sxdh840 điền cho các ô đang có và đặt lại thứ tự của chúng; quản trị đổi trong bảng thì màn đổi theo). Seed chỉ điền ô còn trống nhóm, không đè nhóm quản trị đã đặt.

Bảng cấu thành: hàng `internal` *Nội bộ*, `tax` *Thuế*; cột `own` *Bên mình*, `customer` *Khách hàng*, `processor` *NCC*. Hàng Thuế không có ô Khách hàng. Ô do quản trị thêm sau mà chưa có nhóm thì vào nhóm `OTHER` *Khác* ở cuối. Khóa ô, kiểu ô và giá trị đã ghi không đổi.

**Kết quả cho sản phẩm (plan điều 69, bản 0.6).** `state_options` của bộ trạng thái chung không còn *Chờ duyệt* (chỉ *Duyệt*, *Hủy*, *Chưa đủ TT duyệt*); khối Nguyên liệu giữ nguyên năm tình trạng tồn. Dòng cũ đang mang *Chờ duyệt* trả `state` 0 (chưa ghi); gửi lên *Chờ duyệt* cũng lưu là 0. `POST .../approve` của bộ trạng thái chung: sau khi lưu, mọi dòng của đơn còn chưa ghi kết quả (0) được máy ghi *Duyệt* (2) rồi mới duyệt nhánh. Khối Nguyên liệu không tự ghi, thiếu thì vẫn cảnh báo `not_passing`. *Chưa đủ TT duyệt* của Pháp lý giữ nguyên nên luật tự đặt *Bổ sung Pháp lý* không đổi.

**Sửa ngày đủ sau khi khối đã duyệt (plan điều 61, L16, bản 0.5).** Khung trả thêm `can_edit_dates`: đúng khi khối có hai ngày đủ (`has_ready_dates`), phần đã khóa (`locked`), đơn chưa đóng, chưa hủy, và người xem là người được giao việc duyệt nhánh này trên phiên mới nhất (đã duyệt hay chưa đều được). Khi `can_edit` đúng thì sửa ngày bằng `PUT` như cũ.

`PATCH /api/production-orders/{id}/depts/{dept_code}/ready-dates`

```json
{"rows": [{"order_line_id": 52, "ready_date_internal": "2027-01-12", "ready_date_tax": null}]}
```

- Chỉ hai ô ngày đủ đổi; trạng thái khối và các ô khác giữ nguyên. Khóa không gửi thì giữ ngày cũ; `null` là xóa ngày.
- Ra `{"changed": 1}`. Mỗi dòng đổi ghi một dòng lịch sử thao tác của đơn: *Ngày đủ khối Nguyên liệu và bán thành phẩm, dòng 1 (A01): nội bộ 05/01/2027 -> 12/01/2027*.
- Lỗi: khối không có ngày đủ 400; phần chưa khóa 409 (*Phần này chưa duyệt, sửa trong khung ghi*); đơn đã đóng hoặc đã hủy 409; người không được giao nhánh này 403; dòng không thuộc đơn hoặc ngày sai 400 theo ô `rows[i].order_line_id`, `rows[i].ready_date_internal`.
- Quyền `production_order.read` và phạm vi đọc như khung (bộ phận ngoài phạm vi đọc qua việc duyệt đã giao). Ngưỡng 300 ms cho 20 dòng.

Ngưỡng ghi: 400 ms cho đơn 20 dòng. Giá trị của ô kiểm theo `data_type` (ngày phải là ngày, chọn phải nằm trong `options`); ô lạ không có trong khai báo thì bỏ qua và trả cảnh báo. Đã có ở máy chủ (bản 0.3): quyền mở là `production_order.read` (bảy bộ phận ngoài phạm vi đọc qua việc duyệt đang giữ); sửa, duyệt, trả lại, từ chối theo `steps_service.my_branch_codes` của bộ máy, nhánh không giữ việc trả 403, nhánh đã khóa trả 409. `locked` tính từ nhánh trên phiên mới nhất (`done` hoặc `kept`), phiên bị trả lại, từ chối, rút thì mở. Lỗi theo ô dạng `rows[i].values.<field_key>`, `rows[i].state`; cảnh báo `unknown_field` (ô lạ) và `not_passing` (duyệt khi còn dòng chưa đạt: bộ chung là *Duyệt*, khối Nguyên liệu là *Đủ tồn* hoặc *Tồn NCC*). Trả lại và từ chối thiếu lý do: 400 theo ô `reason`.

### 6.11 Duyệt nhãn, khảo sát, dự trù trên dòng đơn (bản 0.9; plan điều 59 bản 0.10, 61 L05)

`PATCH /api/production-orders/{id}/lines/{line_id}/checks`

| | |
|---|---|
| Vào | Một hoặc nhiều trong: `label_approval` (0, 1), `packaging_survey` (0, 1), `label_plan_ref`, `semi_plan_ref` (chữ tới 100 ký tự). Không gửi ô nào thì 400 |
| Ra | Gói chính như mục 6.4, kèm `warnings` (rỗng) |
| Ai đổi được ô nào | Xem được đơn (ngoài phạm vi thì 404), rồi: có `production_order.write` và công ty của đơn trong phạm vi `write`: cả bốn ô. Người duyệt nhánh *Vật tư bao bì* (`VTBB`): `label_approval`, `packaging_survey`, `label_plan_ref`. Người duyệt nhánh *Nguyên liệu* (`NVL`): `semi_plan_ref`. Người duyệt nhánh là người được khai ở bước duyệt nhánh đó của luồng duyệt Đơn hàng sản xuất đang bật, áp cho công ty của đơn (luồng của đúng công ty hoặc luồng dùng chung); không cần đơn đã gửi duyệt, không thêm khóa quyền mới. Gửi ô không được đổi thì 403, không ô nào được ghi |
| Khi nào | Từ lúc lập tới khi đơn hoàn thành, đóng hoặc hủy (409). Đổi được cả khi khối bộ phận đã duyệt và sau khi gửi nơi gia công. Không chặn lên đơn hay gửi duyệt |
| Lịch sử | Một dòng lịch sử của đơn mỗi lần đổi, ví dụ *Dòng 1 (SXA01): Trạng thái NCC duyệt nhãn: Chưa duyệt → Đã duyệt; Dự trù nhãn: (trống) → NH-12*. Gửi đúng số đang lưu thì không ghi |
| L25 | Đổi thật thì `content_version` của đơn tăng 1 |
| Ngưỡng | 300 ms |

`lines[].can_set_checks` ở gói 6.4 và popup 7.1: **mảng tên ô** người xem đổi được trên dòng đó, ví dụ `["label_approval", "packaging_survey", "label_plan_ref"]` cho Vật tư bao bì, `["semi_plan_ref"]` cho Nguyên liệu, đủ bốn cho Chuyên viên, Quản lý; `[]` là chỉ xem (đơn đóng, hủy cũng là `[]`).

Bốn ô theo đơn:

- Đổi nơi gia công (`PUT`, mục 6.3): `label_approval` mọi dòng về 0, cảnh báo `label_reset`, ghi lịch sử. Ba ô kia giữ.
- Tách đơn: dòng mang cả bốn ô sang đơn đích; đơn đích khác nơi gia công thì `label_approval` về 0.
- Nhân bản: cả bốn ô về 0 và chuỗi rỗng.
- Dữ liệu cũ: migration chép bốn ô từ dòng yêu cầu sang mọi dòng đơn đang nối dòng đó (đơn nào cũng nhận giá trị của dòng yêu cầu), rồi bỏ bốn cột ở dòng yêu cầu. Hạ thì dựng lại bốn cột ở dòng yêu cầu, lấy giá trị lớn nhất trong các dòng đơn nối tới.

### 6.10 In đơn (M11, mẫu mặc định)

`GET /api/production-orders/{id}/print?format=xlsx` trả tệp Excel theo mẫu mặc định (plan mục 18.5). Quyền `production_order.print`. Bộ điền mẫu thuộc gói G6 của Agent 3; đường này chỉ gọi bộ điền với dữ liệu gói chính và phần các bộ phận ghi.

Đã có ở máy chủ (Agent 3, `production/print_service.py`): `GET /api/production-orders/{id}/print-preview` cho hộp xem trước, trả `template_name`, `is_custom`, `draft`, `banner`, `header[] {key, label, value}`, `columns[] {key, label}` (STT và 18 cột), `rows[]` (chuỗi đã định dạng, cùng giá trị với ô Excel), `totals {so_thung, so_thanh_pham}`. `format` khác `xlsx` trả 400. Đơn ngoài phạm vi 404; thiếu quyền `print` 403; người đang được giao duyệt đơn in được. Chi tiết cột và đầu tờ ở [thiet-ke-mau-in.md](thiet-ke-mau-in.md) mục 3, 9.

## 7. Lát d: Nhập kho và tiến độ

### 7.1 Popup dòng đơn (M8)

`GET /api/production-orders/{id}/lines/{line_id}`

| | |
|---|---|
| Ra: dòng | Mọi trường của dòng ở mục 6.4 (bản 0.9 gồm bốn ô nhãn, `can_set_checks`, `request_info`, `qty_carton`, `unit_price` theo quyền), thêm `request_code`, `need_date`, `request_note`, `shelf_life_months` (hạn dùng của mã, để màn tính sẵn hạn khi gõ ngày sản xuất) |
| Ra: kho | `warehouses`: `{"processor": {"id", "label"}, "company": {"id", "label"}}`, ngăn *Dùng được* của kho nơi gia công và của kho công ty mặc định. Màn điền sẵn kho xuất, kho nhận theo loại; `null` khi nơi gia công chưa có kho bật sổ |
| Ra: quyền | `can_edit_receipts`, `can_edit_qty`, `can_edit_sample` |
| Ra: `receipts[]` | `id`, `receipt_no`, `kind`, `doc_date`, `qty`, `from_warehouse_id`, `from_warehouse_label`, `to_warehouse_id`, `to_warehouse_label`, `lot_no`, `mfg_date`, `exp_date`, `invoice_no`, `invoice_date`, `lab_request_code`, `lab_sent_date`, `lab_reply_date`, `lab_result`, `lab_resolved`, `vehicle_no`, `driver_name`, `note`, `is_cancelled`, `state` (1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ, 4 ghi sổ lỗi), `posted_qty`, `stock_doc_code`, `sync_error`. Gồm cả lần nhập đã bỏ |
| Quyền | `production_order.read` |
| Ngưỡng | 200 ms, tối đa 4 câu |

Kho theo loại:

| `kind` | Loại nhập xuất | Kho xuất | Kho nhận |
|---|---|---|---|
| 1 Nhập thành phẩm | `NHAP_TP` | không | Kho nơi gia công |
| 2 Nhập mẫu | `NHAP_MAU` | không | Kho nơi gia công |
| 3 Nhập dư | `NHAP_DU` | không | Kho nơi gia công |
| 4 Nhận về kho | `CHUYEN_KHO` | Kho nơi gia công | Kho công ty |
| 5 Trả hàng | `CHUYEN_KHO` | Kho công ty | Kho nơi gia công |

Lý do chọn loại ở [thiết kế dữ liệu mục 11, điểm 6](thiet-ke-du-lieu.md).

### 7.2 Lưu các lần nhập một lượt (M8)

`POST /api/production-orders/{id}/lines/{line_id}/receipts`

```json
{"qty_ordered": null, "qty_sample": null,
 "create": [{"kind": 1, "doc_date": "2026-12-26", "qty": "3000", "lot_no": "L2612", "mfg_date": "2026-12-24",
             "to_warehouse_id": 88, "invoice_no": "", "lab_request_code": "", "note": ""}],
 "update": [{"id": 905, "qty": "3500"}],
 "cancel": [906]}
```

Máy làm theo hai bước (lý do ở thiết kế dữ liệu mục 7):

1. Một giao dịch: kiểm hết dữ liệu, ghi các lần nhập (thêm, sửa, hủy mềm) và số đặt, số mẫu nếu có. Lỗi kiểm là trả 400 kèm `errors` theo ô (`create[0].doc_date`), không ghi gì.
2. Với mỗi lần nhập có thay đổi đụng sổ kho: lập, lập thêm phần chênh, hoặc hủy rồi lập lại phiếu kho, **mỗi lần nhập một giao dịch riêng**. Lỗi ở một lần nhập không làm lùi các lần khác; lần đó ở trạng thái *vào sổ lỗi* kèm `sync_error`.

Ra:

```json
{"receipts": [{"id": 905, "state": 2, "stock_doc_code": "PN00412", "sync_error": ""},
              {"id": 907, "state": 4, "stock_doc_code": "", "sync_error": "Tháng 12 của kho đã chốt"}],
 "line": {"qty_produced": "3500.000", "qty_received": "0.000", "qty_remaining": "1520.000", "produce_label": "under"},
 "status_changed": {"from_label": "Đã có lịch SX", "to_label": "Đang nhận hàng"},
 "summary": {"created": 1, "updated": 1, "cancelled": 1, "failed": 1}}
```

- Câu hỏi *tạo n, cập nhật m, hủy k phiếu* màn tự đếm trước khi gửi. `summary` là kết quả thật sau khi lưu.
- Đã có ở máy chủ (bản 0.3): chỉ số trong ô lỗi đếm từ 0 (`create[0].doc_date`, `update[1].kind`, `cancel[0]`). Kho xuất, kho nhận trống thì máy điền theo bảng 7.1 (chưa có kho bật sổ thì lỗi theo ô). Có ngày sản xuất mà không gửi `exp_date` thì máy tính theo hạn dùng của mã. Không đổi loại của lần nhập đã lưu (lỗi theo ô `update[i].kind`). Chỉ đổi ô Lab, biển số, tài xế, ghi chú thì không gọi đồng bộ sổ kho (`receipts` không có lần đó). `summary`: lần ghi sổ lỗi chỉ đếm ở `failed`. Thân nhận thêm `restore: [id]` (*Thôi bỏ*): lần đã bỏ mà phiếu chưa gỡ được (`state` 1 hoặc 4) trở lại như chưa bỏ; lần đã gỡ xong (`state` 3) không thôi bỏ được (lỗi ô `restore[i]`). Thứ tự ghi sổ trong một lượt: bỏ lần nhận về, trả hàng trước; rồi lần nhập loại 1, 2, 3; rồi nhận về, trả hàng; bỏ lần nhập sau cùng, để tồn không âm giữa chừng.
- Ngày của lần nhập không được sau hôm nay (luật phiếu kho số 9): kiểm ở bước 1, báo theo ô.
- Kho (plan điều 61, L18, bản 0.5): kho xuất, kho nhận gửi lên phải là kho (hoặc ngăn của kho vật lý) **đúng chỗ theo bảng 7.1**: chỗ *Kho nơi gia công* chỉ nhận kho thuộc nơi gia công của đơn, chỗ *Kho công ty* chỉ nhận kho thuộc công ty của đơn. Khác thì 400 theo ô (`create[0].to_warehouse_id`: *Lần nhập mới 1: kho nhận phải là kho của nơi gia công của đơn*). Loại không cần kho xuất thì giá trị gửi lên bị bỏ qua như cũ. Lần nhập đã lưu mà không gửi lại ô kho thì không kiểm lại (đơn đổi nơi gia công sau đó không làm hỏng lần cũ).
- Đơn chưa đủ duyệt (plan điều 61, L19): thêm lần nhập vẫn lưu, `warnings` có `order_not_approved` (*Đơn chưa đủ duyệt mà đã ghi lần nhập*).
- Nhắc ngày (plan điều 61, L20, bản 0.5), không chặn, chỉ khi lượt này ghi ô đó: `warnings` có `date_after_today` với `field` là ô (`create[0].mfg_date`, `update[1].invoice_date`) khi ngày sản xuất hoặc ngày hóa đơn sau hôm nay; `lab_reply_before_sent` với `field` `...lab_reply_date` khi ngày Lab phản hồi trước ngày gửi mẫu.
- Sửa riêng số hóa đơn, ngày hóa đơn, ô Lab, biển số, tài xế, ghi chú không lập lại phiếu kho.
- Quyền `production_order.write`.
- Ngưỡng: 800 ms cho 20 lần nhập.

`POST /api/production-orders/{id}/receipts/{receipt_id}/retry` làm lại bước 2 cho một lần nhập *vào sổ lỗi* hoặc *chưa vào sổ*. Ra một phần tử như `receipts[]` ở trên. Ngưỡng 300 ms.

Nhận về và trả hàng (A1 chốt 28/12): sau cả lượt, tổng Nhận về của dòng không nhỏ hơn tổng Trả hàng; lượt làm lệch thêm thì lỗi theo ô (`update[i].qty`, `cancel[i]`, `create[i].qty`), không ghi gì, cùng câu với lúc ghi sổ ("Không giảm được: ... đã trả lại nơi gia công ...", "Không trả được: dòng này mới nhận về ..."). Số ròng nhận về (nhận về trừ trả hàng) lớn hơn đã sản xuất (nhập loại 1, 2, 3) thì chỉ nhắc: `warnings` có `received_over_produced` ("Đã nhận về 400 nhiều hơn đã sản xuất 300, kiểm lại số"), chỉ khi lượt làm lệch thêm.

Lượt lớn (plan điều 53, đã có ở máy chủ): lượt lưu có tới 3 lần nhập cần ghi sổ (thêm, sửa ô kho, bỏ, thôi bỏ) thì ghi sổ ngay như trên. Nhiều hơn 3 thì máy chỉ làm bước 1 (lưu tất cả ở *chờ ghi sổ*, `state` 1), KHÔNG ghi sổ trong lượt, và trả thêm `pending_ids` (id các lần chờ, ĐÚNG thứ tự phải ghi sổ để tồn không âm giữa chừng) cùng `summary.pending`. Màn gọi `retry` lần lượt từng id trong `pending_ids`, hiện *Đang ghi sổ k/n* và nút *Ghi sổ tiếp* khi người dùng dừng giữa chừng; `retry` nhận cả lần *chờ ghi sổ*, mỗi lần trả `warnings` công nợ nếu có. Số trên dòng đơn, đơn, yêu cầu chỉ tính lần đã khớp sổ (`posted_qty`). Lượt nhỏ trả `pending_ids` rỗng. `GET .../lines/{line_id}` (7.1) cũng trả `pending_ids` (các lần đang chờ ghi sổ, đúng thứ tự ghi) để mở lại popup giữa chừng thì *Ghi sổ tiếp* chạy tiếp. Ngưỡng: bước lưu 500 ms, mỗi lần ghi sổ 250 ms, số câu mỗi lần ghi sổ không tăng theo số lần nhập đã có của dòng (công nợ chỉ ghi lại khoản đổi số).

### 7.2b Hàm đồng bộ lần nhập sang phiếu kho (giữa Agent 5 và Agent 3)

Tệp `backend/app/modules/production/receipt_sync.py`, Agent 3 viết thân; Agent 5 gọi. Chữ ký:

```python
@dataclass(frozen=True)
class SyncResult:
    receipt_id: int
    state: int            # 1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ, 4 ghi sổ lỗi
    posted_qty: Decimal
    stock_doc_id: int | None
    stock_doc_code: str
    sync_error: str       # rỗng khi không lỗi, tối đa 500 ký tự

def sync_receipt(db: Session, receipt_id: int, actor_user_id: int) -> SyncResult: ...
```

| Điều | Luật |
|---|---|
| Giao dịch | Mỗi lần gọi một giao dịch riêng, hàm tự commit hoặc rollback. Nơi gọi đã commit giao dịch 1 (ghi lần nhập) trước, gọi lần lượt từng lần nhập `state` 1 hoặc 4 |
| Việc với phiếu | Theo bảng thiết kế dữ liệu mục 7: lập, lập phiếu chênh, hủy rồi lập lại (`cancel_stock_doc(..., allow_auto=True)`); lần nhập đã bỏ thì hủy phiếu, `state` 3 |
| Phiếu | `source_type` 8 (Đơn hàng sản xuất, Agent 3 thêm vào `stock_codes.py`, chỉ thêm dòng), `source_id` id đơn, `source_code` số đơn, dòng phiếu `source_line_id` id lần nhập, `is_auto` đúng, công ty theo công ty của đơn |
| Ghi gì | Chỉ bốn cột của lần nhập (`posted_qty`, `stock_doc_id`, `state`, `sync_error`); rồi gọi `order_status.apply_receipt_totals(db, [order_line_id])` của Agent 5 trong cùng giao dịch để tính lại dòng đơn, đơn, yêu cầu |
| Lỗi | Lỗi nghiệp vụ không ném: rollback, mở giao dịch mới ghi `state` 4 và `sync_error`, trả kết quả. Chỉ lỗi lập trình mới ném |

Trong lúc chờ, tệp là hàm giữ chỗ trả nguyên tình trạng đang có của lần nhập.

### 7.3 Thẻ Nhập kho của đơn (M7 thẻ 4)

`GET /api/production-orders/{id}/receipts`

| | |
|---|---|
| Ra | `active_count` (số lần nhập chưa hủy), `items[]` mọi lần nhập của các dòng, kể cả đã hủy (màn gạch ngang) |
| Một dòng | `id`, `order_line_id`, `doc_date`, `stock_doc_code`, `kind`, `kind_label`, `warehouse_label`, `product_code`, `qty`, `posted_qty`, `lot_no`, `lab_sent_date`, `lab_result`, `lab_resolved`, `invoice_no`, `is_cancelled`, `state`, `sync_error` |
| Quyền | `production_order.read` |
| Ngưỡng | 200 ms, tối đa 4 câu |

### 7.4 Màn Tiến độ sản xuất (M10)

`GET /api/production-progress`

| | |
|---|---|
| Một dòng | Một lần nhập chưa hủy; dòng đơn chưa có lần nhập nào vẫn ra một dòng (các cột của lần nhập để trống) |
| Cột | `order_id`, `order_code`, `request_id`, `request_code`, `company_name`, `brand_name`, `processor_name`, `owner_name`, `order_date`, `product_code`, `product_name`, `unit_name`, `qty_ordered`, `status`, `status_label`, `sent_date`, `expected_date`, `receipt_id`, `receipt_kind`, `stock_doc_code`, `doc_date`, `receipt_qty`, `lot_no`, `lab_result`, `invoice_no`, `invoice_date`, `line_qty_produced`, `line_qty_received`, `receive_state` (`none`, `partial`, `full`), `warning`, `file_count` |
| Vào | `q` (số đơn, số yêu cầu, nơi gia công, mã hoặc tên sản phẩm, số phiếu), `company_id`, `processor_id`, `status`, `receive_state`, `date_field` (`order_date` hoặc `doc_date`), `date_from`, `date_to`, `page`, `page_size`, `sort` (mọi cột), `order` |
| Quyền | `production_order.read`, phạm vi công ty |
| Ngưỡng | 400 ms, tối đa 6 câu |

Câu đọc bắt đầu từ bảng đơn (lọc theo index), nối xuống dòng đơn rồi nối trái sang lần nhập. Sắp theo cột của lần nhập thì dòng không có lần nhập nằm cuối. Nếu trang sâu chậm thì chuyển sang phân trang theo mốc, không đổi tên trường.

`GET /api/production-progress/export` cùng bộ lọc, đủ 27 cột. Đã có ở máy chủ (bản 0.3): mỗi dòng thêm `order_line_id` (khóa dòng của bảng), `lab_sent_date` (màn phân biệt *Chờ kết quả* với chưa gửi mẫu), `receipt_kind_label`; `sort` nhận mọi tên cột kể cả `receive_state`, `warning`, `lab_result`, `file_count`, tên lạ thì về mặc định (ngày đơn mới nhất). `file_count` đếm tệp gắn vào đơn.

**Bổ sung khi Agent 3 nhận khu này (26/12; mã `production/progress_query.py`, `progress_controller.py`), giữ nguyên tên trường ở trên:**

| Điều | Luật |
|---|---|
| Quyền, phạm vi | `production_order.read` thấy các đơn trong phạm vi đơn. Kinh doanh (chỉ có `production_request.read`) thấy các dòng đơn nối với yêu cầu trong phạm vi yêu cầu của mình (plan mục 11, phiếu F5-05). Có cả hai thì thấy hợp hai phần. Không có khóa nào: 403. Xuất Excel: `export` của một trong hai khóa, cùng luật phạm vi |
| Nhãn thêm | `status_label`, `receive_state_label` (*Chưa nhận*, *Nhận một phần*, *Nhận đủ*), `lab_result_label` (trống khi chưa gửi Lab), `warning_label` (*Lưu ý*, *Trễ đơn*) |
| `request_code` | Số yêu cầu nhỏ nhất nối với dòng đơn; ô tìm khớp mọi yêu cầu nối với dòng |
| Tham số sai | `receive_state` ngoài `none`, `partial`, `full` hoặc `date_field` ngoài `order_date`, `doc_date`: 400; `page_size` quá 200: 422 |
| Số câu | Một trang = hai câu (đếm thẳng `count(*)` trên các phép nối, lấy trang); tên yêu cầu và số tệp là câu con theo dòng, không gom cả bảng liên kết thành bảng tạm |
| Xuất Excel | Đếm trước; quá 10.000 dòng trả 400 *lọc bớt* (chạy nền để lát sau); theo đúng bộ lọc và sắp xếp đang chọn; nhãn cột đúng phiếu kiểm M10-04 (*Mã ĐHSX*, *Mã YCSX*, ..., *Hồ sơ CT*) |

### 7.5 Danh sách hàng cần nhận (M11, bản in)

`GET /api/production-orders/{id}/receiving-list?format=xlsx` (thêm `format=json` để màn xem trước). Mỗi dòng: `product_code`, `product_name`, `legal_name`, `unit_name`, `cartons`, `loose`, `total`, `latest_mfg_date`. Chỉ lấy dòng còn hàng ở kho nơi gia công: nhập thành phẩm cộng nhập dư, trừ nhận về, cộng trả hàng (theo số đã vào sổ; **không tính nhập mẫu**, phiếu T33 và bản mẫu). Ví dụ nhập thành phẩm 3.000, nhập dư 20, nhập mẫu 20, đã nhận về 2.000, quy cách 100: còn 1.020, ra 10 thùng và 20 lẻ. Bản JSON (Agent 3): `header {so_don, noi_gia_cong, ngay_in, bien_so, tai_xe}`, `columns[]` 10 cột, `items[]` thêm `stt`, `note` (trống để ghi tay); số là chuỗi. `format` khác `json`, `xlsx` trả 400.

### 7.6 Xuất Excel

Ba đường xuất (yêu cầu, đơn, tiến độ) theo khuôn xuất chung của repo (plan điều 48, A1 chốt 26/12): đếm trước, quá trần dòng của `check_row_limit` thì trả lỗi kèm câu gợi ý lọc hẹp lại; trong trần thì trả tệp ngay. Không đọc theo lô, không chạy nền ở đợt này. Quyền `export` của khóa tương ứng (Tiến độ: `export` của đơn hoặc của yêu cầu, xem tệp của Agent 3).

Ghi chú bản 0.3 cho lát d: phiếu kho sinh từ lần nhập (nguồn 8) chỉ đổi qua lần nhập ở popup dòng đơn; màn Phiếu kho không có nút sửa, hủy cho phiếu này, gọi thẳng đường sửa hay hủy của phần Kho cũng trả 400 *Phiếu do hệ thống sinh từ chứng từ khác* (plan điều 44, có bài kiểm). Ghi lần nhập trên đơn chưa đủ duyệt hoặc chưa có ngày gửi vẫn được; `POST .../receipts` trả `warnings` mã `order_not_approved`, `order_not_sent` để màn nhắc (điều 46). Nhận về kho hoàn tất ngay, hàng vào tồn kho công ty cùng lượt (điều 47, phần hàm đồng bộ của Agent 3 đang sửa). Nhiều người cùng ghi một dòng: máy khóa dòng đơn và đi lần lượt; số lần nhập duy nhất trong dòng (ràng buộc ở `sxdh833`), đụng thì 409.

## 8. Lát e: Lát 2

### 8.1 Đơn giá và công nợ (M7 thẻ 6)

| Đường | Vào, ra |
|---|---|
| `GET /api/production-orders/{id}/payables` | `payable`, `requested`, `paid`, `remaining`; `lines[]` (`order_line_id`, `product_code`, `unit_price`); `entries[]` khoản phải trả theo lần nhập (`date`, `stock_doc_code`, `product_code`, `qty`, `unit_price`, `amount`) kèm `entries_total`; `payment_requests[]` (`id`, `code`, `date`, `amount`, `status`, `status_label`, `creator_name`, `note`) |
| `PATCH /api/production-orders/{id}/lines/{line_id}/price` | `{"unit_price": "1250.0000"}` (null là xóa). Quyền `production_price.write`. Tính lại khoản của MỌI lần nhập đã có của dòng; trả `{warnings}` (xem luật bên dưới) |
| `GET /api/production-orders/{id}/payment-request-prefill` | `source_type` (`production`), `source_ref_id`, `company_id`, `supplier_code`, `supplier_name`, `payable_ids` (khoản còn nợ chưa nằm trong yêu cầu thanh toán nào đang chạy) để mở trang tạo Yêu cầu thanh toán của Tài chính điền sẵn |

Quyền đọc thẻ: `production_price.read`. Người không có quyền này gọi gói chính vẫn được, nhưng không có `unit_price` ở bất kỳ đâu. Ngưỡng 200 ms, 4 câu.

Thẻ bày lại (plan điều 64, bản 0.6). Không đổi cách tính tiền; các trường cũ giữ nguyên, trả thêm:

| Trường | Ý nghĩa |
|---|---|
| `split` | `{"paid", "pending", "unrequested"}`: ba phần không chồng nhau, cộng lại đúng bằng `payable` (tổng phải trả gồm thuế). `paid` đã trả; `pending` đang đề nghị (nằm trong yêu cầu thanh toán còn sống chưa chi: nháp, chờ duyệt, đã duyệt); `unrequested` phần còn lại |
| `entries[]` thêm | `invoice_no` (rỗng thì màn ghi *Chưa có số hóa đơn*); `receipt_creator_name` người lập lần nhập trên đơn (họ tên, không có hồ sơ nhân sự thì email); `paid`, `pending`, `unrequested` ba phần của khoản (cộng lại bằng `total` của khoản); `payment_requests[]` các yêu cầu thanh toán chạm khoản: `id`, `code`, `status`, `status_label`, `creator_name` (**người lập phiếu** ở plan điều 64 là người lập yêu cầu thanh toán, A1 chốt), `amount` (phần của khoản này) |
| `entries[]` thêm (30/12, Agent 6) | `stock_doc_id` (id phiếu kho của lần nhập, `null` khi chưa ghi sổ; màn bấm dòng mở phiếu nhập ở phân hệ Kho), `receipt_id` (id lần nhập), `order_line_id` (mở popup dòng đơn) |
| `unpriced_lines[]` | Dòng đã nhập hàng (số đã sản xuất lớn hơn 0) mà chưa có đơn giá: `order_line_id`, `product_code`, `qty`, `unit_name`. Màn nhắc *SXDEMO03 đã nhập 200 chai nhưng chưa có đơn giá nên chưa tính nợ* |
| `has_content` | `true` khi có khoản phải trả, hoặc có yêu cầu thanh toán, hoặc `unpriced_lines` không rỗng; `false` thì màn ẩn cả thẻ |

Luật chia ba phần của một khoản:
- `paid` = tiền đã trả của khoản, kẹp trong khoảng 0 tới `total`.
- `pending` = phần của khoản trong các dòng yêu cầu thanh toán còn sống chưa chi, kẹp không quá `total` trừ `paid`. Một dòng yêu cầu gom nhiều khoản (cùng số đơn, số hóa đơn) thì số tiền của dòng chia lần lượt cho các khoản theo thứ tự id khoản, mỗi khoản tối đa bằng `total` của nó.
- `unrequested` = `total` trừ hai phần trên.
- *Đang đề nghị* tính cả yêu cầu **nháp** (chủ ý: đã có người lập yêu cầu cho khoản, chưa chi). Chi một phần (A1 chốt): phần đã chi vào *Đã trả*, phần còn lại của yêu cầu đó vẫn là *Đang đề nghị*, phần chưa nằm trong yêu cầu nào là *Chưa đề nghị*. Cách máy làm: tiền đã chi luôn đọc từ `paid` của khoản (Tài chính chi thì cả yêu cầu thành *Đã chi*, phân hệ Yêu cầu thanh toán chưa có trạng thái chi dở), phần đang đề nghị kẹp không quá `total` trừ `paid`, nên ba số luôn cộng đúng tổng.
- Yêu cầu bị từ chối hoặc đã hủy không tính vào `pending` (vẫn hiện trong `payment_requests[]` của khoản với nhãn trạng thái). Yêu cầu đã chi tính qua `paid` của khoản. Phiếu trả trước (`prepay`) không tính vào `pending`; khi Tài chính cấn trừ vào khoản thì hiện ở `paid`.
- Khoản giữ số (`kept`, điều 50) chia theo số đang ghi của khoản.

Quyền như cũ: thiếu `production_price.read` thì 403, không trả gì.

Sửa đơn giá (plan điều 61, L22, bản 0.5): `PATCH .../price` xét phạm vi công ty của khóa `production_price.write` trên đơn; đơn ngoài phạm vi đó trả 404 cùng câu với đơn không có. Đơn đã đóng hoặc đã hủy trả 409. Cờ `can_edit_price` ở gói chính chỉ đúng khi có quyền, đơn trong phạm vi đó và đơn chưa đóng, chưa hủy.

Ví dụ: lần nhập 3.000 gói, đơn giá 1.250: khoản phải trả 3.750.000. Đã có yêu cầu thanh toán 2.000.000 đã chi: `paid` 2.000.000, `remaining` 1.750.000.

Luật khoản (bản 0.3, rà của Agent 4 và Agent 3):

- Tiền = `posted_qty` × đơn giá, kể cả lần đã bỏ mà phiếu kho chưa gỡ được. Lần gỡ xong khỏi sổ hoặc dòng xóa đơn giá: khoản chưa có tiền trả, chưa nằm trong yêu cầu thanh toán thì GỠ hẳn (như luồng goods). Khoản đã có tiền trả hoặc yêu cầu thanh toán thì giữ nguyên số và trả cảnh báo `payable_has_payment` (có ở `PATCH .../price`, ở `POST .../receipts/batch` trong `warnings`, ở `POST .../receipts/{id}/retry` trong `warnings`).
- Đã đề nghị: một dòng yêu cầu thanh toán gom nhiều khoản cùng (số đơn, số hóa đơn), nên khoản nào khớp dòng theo luật lúc chi của Tài chính đều tính là đã đề nghị (`not_requested` false, không vào `payable_ids` điền sẵn). `requested` cộng số tiền của từng dòng yêu cầu đang chạy (nháp, chờ duyệt, đã duyệt, đã chi) một lần.
- Thẻ (`GET .../payables`, plan điều 50, 51): `entries[]` thêm `kept` (khoản giữ số vì đã có đề nghị hoặc đã trả, số đang ghi khác số tính theo lần nhập) và `expected_amount` (số tính theo `posted_qty` × đơn giá); `warnings[]` có `payable_kept` khi có khoản như vậy; `can_create_payment_request` true khi người xem có `payment_request.create` và phạm vi công nợ phủ ít nhất một khoản của đơn (nút *Tạo yêu cầu thanh toán* chỉ hiện khi true).
- Ai lập, duyệt (plan điều 52): Chuyên viên Sản xuất lập, Quản lý sản xuất duyệt yêu cầu thanh toán nguồn `production`, như Thu mua; hai vai chỉ thấy công nợ và yêu cầu thanh toán của nguồn `production` (cờ `source_limit` trên vai, plan điều 55, AND vào phạm vi của grant; `GET/POST/PUT /api/roles` đọc, ghi ô `source_limit`, vd `production`, rỗng là không giới hạn); ghi nhận đã chi và hoàn tiền vẫn ở Tài chính (403 với người chỉ có vai giới hạn nguồn).
- Tài chính chi tiền thì `amount_paid` của đơn cộng lại ngay. Đổi người phụ trách, công ty hoặc nơi gia công của đơn thì khoản đi theo (phòng, công ty, nơi gia công). Cảnh báo đến hạn gom theo số đơn sản xuất.

Hộp *Tạo yêu cầu thanh toán* mở trang của Tài chính với dữ liệu điền sẵn, không lập thẳng trong hộp: duyệt và chi vẫn ở phần Tài chính (plan mục 10).

Tên trường màn đã dựng (Agent 2, dữ liệu mẫu 526b2f396), máy chủ giữ đúng các tên này khi làm: `entries[]` thêm `payable_id` (id thật của `tab_payable`, để mở trang tạo yêu cầu thanh toán của Tài chính `/finance/payment-requests/new?payables=<id,...>` như màn Công nợ phải trả, không cần đường điền sẵn riêng), `vat`, `total`, `not_requested` (khoản còn lập yêu cầu được). Tiền dạng chuỗi số. Theo plan điều 49, thuế suất lấy theo nơi gia công nên `lines[]` KHÔNG có `vat_rate`; đầu thẻ trả một ô `vat_rate` chỉ đọc của nơi gia công. `PATCH /api/production-orders/{id}/lines/{line_id}/price` nhận `{unit_price}` (null là xóa), quyền `production_price.write`, trả `{warnings}`: máy tính lại khoản của các lần nhập đã có, khoản đã có yêu cầu thanh toán thì nhắc. Đã có ở máy chủ (plan điều 25, 49): `GET /{id}/payables` (quyền `production_price.read`), `PATCH /{id}/lines/{line_id}/price` (`production_price.write`), `GET /{id}/payment-request-prefill` trả `source_type` `production`, `source_ref_id`, `company_id`, `supplier_code`, `supplier_name`, `payable_ids` (khoản còn nợ chưa lập yêu cầu). `vat_rate` là tỉ lệ (0.08), lấy theo cột `vat` của nơi gia công qua một hàm duy nhất; khoản đã sinh giữ thuế suất lúc sinh. Khoản thuộc công ty của đơn và phòng người phụ trách. Yêu cầu thanh toán nhận nguồn `production`; nhãn *Gia công* ở xuất Excel sổ phải trả, yêu cầu thanh toán và Trợ lý.

### 8.2 Vật tư đã xuất (M7 thẻ 5)

`GET /api/production-orders/{id}/materials`: các dòng phiếu kho đã xác nhận có chứng từ gốc là đơn này, trừ phiếu nhập của chính các lần nhập. Mỗi dòng `group` (`packaging`, `material`, `semi`), `item_code`, `item_name`, `qty`, `unit_name`, `warehouse_name`, `stock_doc_code`. Không có phiếu nào thì `items` rỗng. Ngưỡng 200 ms, 4 câu.

`GET /api/production-orders/{id}/issue-request-prefill`: vật tư theo định mức của các dòng, để mở trang phiếu đề nghị xuất kho điền sẵn. Mã chưa có định mức thì không có dòng.

### 8.3 Mẫu in theo nơi gia công, bộ hồ sơ

Thuộc gói G6 (Agent 3 thiết kế, Agent 2 rà). Đường dự kiến, để màn biết chỗ gọi:

| Đường | Việc |
|---|---|
| `GET /api/production-print-templates` | Danh sách: `processor_id`, `processor_name`, `template_file`, `is_custom`, `column_count` |
| `PUT /api/production-print-templates/{processor_id}` | Tải mẫu lên, chọn cột trong 18 khóa cột |
| `DELETE /api/production-print-templates/{processor_id}` | Về mẫu mặc định |
| `GET /api/production-orders/{id}/dossier.zip` | Tải bộ hồ sơ |

### 8.4 Tệp, trao đổi, lịch sử thao tác

Dùng đường chung theo loại chứng từ, khai thêm hai loại `production_request`, `production_order` ở sổ tệp, sổ trao đổi, phạm vi tệp. Ngưỡng mỗi thẻ 200 ms, 4 câu; ba bảng dùng chung cần index ghép ở thiết kế dữ liệu mục 11, điểm 7.

Danh mục loại tệp (cột `doc_type` của `tab_file_link`), khai cùng chỗ với loại tệp của các chứng từ khác:

| Chứng từ | `doc_type` | Nhãn |
|---|---|---|
| `production_order` | `processor_order` | Đơn gửi nơi gia công |
| | `invoice` | Hóa đơn |
| | `handover` | Biên bản giao nhận |
| | `stock_receipt` | Phiếu nhập kho |
| | `mockup` | Mockup |
| | `other` | Khác |
| `production_request` | `mockup` | Mockup |
| | `other` | Khác |

Thẻ tệp lấy danh mục này qua đường danh mục loại tệp chung theo `entity`; lát b đã cần cho yêu cầu, lát c cho đơn.

### 8.5 Nhân bản (plan điều 58, 28/12)

| Đường | Quyền | Ra |
|---|---|---|
| `POST /api/production-requests/{id}/copy` | `production_request.create`, bản gốc xem được theo phạm vi người bấm (không thì 404) | 201 `{"id": 120, "code": "YCSX00120"}`, câu "Đã nhân bản thành yêu cầu nháp YCSX00120" |
| `POST /api/production-orders/{id}/copy` | `production_order.create`, bản gốc xem được (không thì 404) | 201 `{"id": 340, "code": "DHSX00340"}`, câu "Đã nhân bản thành đơn nháp DHSX00340" |

- Thân rỗng. Bản gốc ở mọi trạng thái, kể cả đã hủy. Máy lập bản nháp mới qua đúng hàm lập (`save_request` / `save_order`), nên kiểm công ty trong phạm vi tạo, mã hàng, nơi gia công y như bấm Lưu ở trang lập; lỗi trả 400 theo ô như trang lập (vd `lines[2].product_id` "Dòng 2: mã hàng không có trong danh mục"), không 500.
- Yêu cầu: chép công ty, thương hiệu, ghi chú; mọi ô của dòng trừ ngày yêu cầu sẵn kho, hai ô mã dự trù (`label_plan_ref`, `semi_plan_ref`), duyệt nhãn, khảo sát bao bì và các số máy cộng. Ngày yêu cầu là hôm nay; người yêu cầu, phòng ban theo người bấm.
- Đơn hàng: chép công ty, nơi gia công, ghi chú; ở dòng: mã, thương hiệu, đơn vị, quy cách thùng, số đặt, số mẫu, ghi chú. Đơn giá chỉ chép khi người bấm có `production_price.read`. Dòng KHÔNG gắn yêu cầu cũ (số đã lên đơn của yêu cầu không đổi). Ngày đơn là hôm nay, người phụ trách là người bấm. Không chép ngày gửi, ngày mốc, trạng thái, duyệt, phần bộ phận, lần nhập, công nợ, tệp, trao đổi.
- Lịch sử thao tác ghi cả hai bên: bản gốc "Nhân bản thành …", bản mới "Nhân bản từ …".
- Cờ `can_copy`: ở `actions` của gói chi tiết (5.2, 6.4) và ở cấp gói của danh sách (5.1, 6.1), theo quyền tạo của người xem.

## 9. Bảng tổng hợp đường gọi và ngưỡng

| Lát | Đường | Màn | Ngưỡng | Câu tối đa |
|---|---|---|---|---|
| b | `GET /production-requests` | M1 | 300 ms | 6 |
| b | `GET /production-requests/export` | M1 | 15 s tới 10.000 dòng | theo lô |
| b | `GET /production-requests/{id}` | M2, M4 | 200 ms | 8 |
| b | `GET /production-requests/{id}/orders` | M2 | 200 ms | 4 |
| b | `GET /production-requests/{id}/receipts` | M2 | 200 ms | 4 |
| b | `POST`, `PUT /production-requests`, `/submit`, `/cancel` | M3 | 300 ms | không đặt |
| b | `GET /production-requests/meta/approver-preview` | M3 | 200 ms | 4 |
| b | `GET /production-requests/meta/companies`, `/meta/requesters`, `/meta/pack-sizes` | M1, M3, M4 | 200 ms | 4 |
| c | `GET /production-orders` | M5 | 300 ms | 6 |
| c | `GET /production-orders/waiting-lines` | M5 | 300 ms | 6 |
| c | `POST /production-orders/waiting-lines/{id}/skip`, `/restore` | M5 | 300 ms | không đặt |
| c | `GET /production-orders/meta/companies`, `/meta/processors`, `/meta/owners` | M5, M6 | 200 ms | 4 |
| c | `GET /production-orders/prefill` | M6 | 200 ms | 4 |
| c | `POST /production-orders`, `PUT /production-orders/{id}` | M6 | 400 ms | không đặt |
| c | `GET /production-orders/{id}` | M7 | 200 ms | 8 |
| c | `PATCH /production-orders/{id}`, `/dates`, `/lines/{line_id}` | M7, M8 | 300 ms | không đặt |
| c | `GET /production-orders/{id}/split-targets`, `POST /split` | M12 | 200 ms, 400 ms | 4 |
| c | `PATCH /production-orders/{id}/lines/{line_id}/checks` (bản 0.9) | M7, M8 | 300 ms | không đặt |
| c | `GET /meta/statuses`, `POST /status`, `/status/auto` | M12 | 300 ms | không đặt |
| c | `POST /close`, `/reopen` | M12 | 300 ms | không đặt |
| c | `GET /depts/{dept_code}` | M9 | 200 ms | 4 |
| c | `PUT /depts/{dept_code}`, `/approve`, `/return`, `/reject` | M9 | 400 ms | không đặt |
| c | `PATCH /depts/{dept_code}/ready-dates` (điều 61) | M9 | 300 ms | không đặt |
| c | `GET /production-orders/meta/dept-lookup` (điều 61) | M9 | 150 ms | 2 |
| c | `GET /production-orders/{id}/print` (Agent 3, G6) | M11 | 3 s | không đặt |
| d | `GET /production-orders/{id}/lines/{line_id}` | M8 | 200 ms | 4 |
| d | `POST .../lines/{line_id}/receipts` | M8 | 800 ms cho 20 lần nhập | không đặt |
| d | `POST .../receipts/{receipt_id}/retry` | M8 | 300 ms | không đặt |
| d | `GET /production-orders/{id}/receipts` | M7 | 200 ms | 4 |
| d | `GET /production-progress`, `/export` | M10 | 400 ms; 15 s | 6 |
| d | `GET /production-orders/{id}/receiving-list` (Agent 3, G6) | M11 | 1 s | 4 |
| e | `GET /payables`, `PATCH /price`, `GET /payment-request-prefill` | M7, M12 | 200 ms | 4 |
| e | `GET /materials`, `/issue-request-prefill` | M7 | 200 ms | 4 |
| e | Mẫu in, bộ hồ sơ | M11 | do G6 đặt | |

## 10. Câu còn mở

1. Kho công ty mặc định khi *Nhận về kho*: lấy kho công ty đầu tiên bật sổ của công ty đơn, hay để người dùng chọn ở popup. Bản này trả một kho gợi ý và cho sửa ô kho nhận.
2. Trả hàng (`kind` 5) đang hiểu là hàng của mình quay lại kho nơi gia công (phiếu chuyển). Nếu phòng hiểu là trả đứt cho nơi gia công (hàng ra khỏi sở hữu) thì đổi sang phiếu xuất; hợp đồng không đổi tên trường.
