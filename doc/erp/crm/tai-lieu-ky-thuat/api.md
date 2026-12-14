# TÀI LIỆU API — CRM

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 14/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `backend/app/modules/customer/`, `backend/app/modules/sales_order/` (kế hoạch 261207 P8, P9 — khách hàng, đơn hàng gửi sang sản xuất). Mới chạy trên nhánh `giang/quan-ly-san-xuat` (máy DX), chưa lên dev. Gói: `customer`, `sales_order`.

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/customers` | Danh sách khách hàng trong phạm vi. | `customer.read` |  | tự dò: v2 `customer` |
| POST | `/api/customers` | Thêm khách. 409 khi trùng mã số thuế; 422 khi khách nội bộ chưa chọn công ty. | `customer.create` |  | tự dò: v2 `customer` |
| GET | `/api/customers/options` | Ô chọn khách trên đơn hàng: tối đa 50 khách đang dùng trong phạm vi, kèm liên hệ chính, địa chỉ giao mặc định và số ngày được nợ để đơn tự điền. | `customer.read` |  | tự dò: v2 `customer` |
| GET | `/api/customers/{customer_id}` | Một khách kèm liên hệ và địa chỉ giao. 404 khi không có hoặc ngoài phạm vi. | `customer.read` |  | tự dò: v2 `customer` |
| PATCH | `/api/customers/{customer_id}` | Sửa khách (gửi `contacts` / `addresses` là thay cả bộ). 409 khi trùng mã số thuế. | `customer.write` |  | tự dò: v2 `customer` |
| DELETE | `/api/customers/{customer_id}` | Xóa mềm khách chưa có đơn hàng; đã có đơn thì chỉ ngưng dùng (400). | `customer.delete` |  | tự dò: v2 `customer` |
| GET | `/api/customers/{customer_id}/orders` | Đơn hàng của một khách mà người xem có quyền xem đơn (tab Đơn hàng trên trang khách). | `customer.read` | `apply_scope` | tự dò: v2 `customer` |
| GET | `/api/sales-orders` | Danh sách đơn hàng trong phạm vi. | `sales_order.read` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders` | Lập đơn nháp; mã đơn `<chữ công ty đặt hàng>TP` + ddmmyy ngày yêu cầu + 2 số (vd `ATP20012605`), công ty bỏ trống thì lấy công ty của người lập. 422 khi khách / liên hệ / công ty / NCC đề xuất / mã hàng không có… | `sales_order.create` |  | tự dò: v2 `customer` |
| GET | `/api/sales-orders/approval-limits` | Hạn mức duyệt đơn theo người duyệt. | đăng nhập |  | tự dò: v2 `customer` |
| PUT | `/api/sales-orders/approval-limits` | Đặt hạn mức duyệt cho một người duyệt (thêm hoặc sửa). | `setting.write` |  | tự dò: v2 `customer` |
| DELETE | `/api/sales-orders/approval-limits/{user_id}` | Bỏ hạn mức của một người duyệt (thành không giới hạn). | `setting.write` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/bulk/request-production` | Gửi yêu cầu sản xuất nhiều đơn một lần. | `sales_order.read` |  | tự dò: v2 `customer` |
| GET | `/api/sales-orders/export/xlsx` | Xuất Excel danh sách đơn hàng theo đúng bộ lọc, ô tìm và thứ tự trên màn danh sách; `ids` = chỉ các đơn đã tick. | `sales_order.export` | `apply_scope` | tự dò: v2 `customer` |
| GET | `/api/sales-orders/formula-lines` | Dòng công thức (V1, V2…) chọn được theo tên pháp lý, kèm Màu BTP ruột của từng dòng và mã HH đang dùng, cùng dòng mặc định của mã hàng đang chọn (`product_code`). | `sales_order.read` |  | tự dò: v2 `customer` |
| GET | `/api/sales-orders/lead-days` | Số ngày quy định để có hàng của một mã hàng (theo Phân loại của mã, chưa khai thì 15 ngày) — dùng tính cờ Đơn gấp ngay khi kinh doanh chọn mã hoặc đổi ngày sẵn kho, trước khi lưu. | `sales_order.read` |  | tự dò: v2 `customer` |
| GET | `/api/sales-orders/pick-options` | Phần đầu đơn: người lập (chụp từ tài khoản, kèm bộ phận và trưởng bộ phận), danh sách công ty đặt hàng, người duyệt chọn được (kèm hạn mức) và NCC chọn được làm NCC thành phẩm đề xuất. | `sales_order.read` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/stock-check` | Đối chiếu số đặt với tồn thành phẩm của công ty đặt hàng ngay lúc gõ đơn: khả dụng, thiếu, đang giữ, hết hạn, các lô nên lấy, tồn công ty khác và số đang sản xuất. | `sales_order.read` | `get_scoped` | tự dò: v2 `customer` |
| GET | `/api/sales-orders/{order_id}` | Một đơn kèm dòng hàng, tình trạng sản xuất và cờ `can_approve`. 404 khi ngoài phạm vi. | `sales_order.read` |  | tự dò: v2 `customer` |
| PATCH | `/api/sales-orders/{order_id}` | Sửa đơn nháp / bị trả lại (gửi `lines` là thay cả bộ dòng); đổi công ty đặt hàng hoặc ngày yêu cầu thì cấp lại mã. 400 khi đơn đã duyệt. | `sales_order.write` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/approve` | Duyệt đơn. 403 khi không phải người duyệt; 422 khi đơn vượt hạn mức duyệt của người bấm. | `sales_order.approve` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/cancel` | Hủy đơn kèm lý do. 400 khi đã gửi sản xuất (thu hồi hoặc hủy đơn sản xuất trước). | `sales_order.read` |  | tự dò: v2 `customer` |
| PUT | `/api/sales-orders/{order_id}/lines/{line_id}/batches` | Phía sản xuất ghi các lần sản xuất xong (ngày + SL sẵn kho NCC) và ngày + SL đã nhận của một dòng hàng — thay cả bộ. | `production_order.write` |  | tự dò: v2 `customer` |
| PUT | `/api/sales-orders/{order_id}/lines/{line_id}/production-note` | Phía sản xuất ghi *Nội dung bổ sung theo yêu cầu của SX* cho một dòng hàng (quyền `production_order.write`; đơn phải đã gửi sản xuất và nằm trong phạm vi ghi). 400 khi đơn đã hủy, 404 khi dòng không thuộc đơn. | `production_order.write` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/reject` | Từ chối (đơn thành Đã hủy) kèm lý do. | `sales_order.approve` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/request-production` | Gửi yêu cầu sản xuất: sinh đơn sản xuất, tình trạng xác nhận = Chưa xác nhận. 400 khi đơn chưa duyệt / đã gửi; 422 khi chưa có hạn sản xuất. | `sales_order.read` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/return` | Trả lại người lập kèm lý do. | `sales_order.approve` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/stock-choice` | Kinh doanh chọn lại dùng tồn kho trên đơn đã duyệt: chưa gửi đi, hoặc Điều phối vừa trả lại phương án. | `sales_order.read` |  | tự dò: v2 `customer` |
| GET | `/api/sales-orders/{order_id}/stock-lookup` | Tra cứu số lượng tồn (nút trên bảng hàng hóa): tồn thành phẩm từng mã theo công ty × kho, số đang sản xuất. | `sales_order.read` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/submit` | Trình Trưởng bộ phận duyệt. 422 khi chưa chọn công ty bán / người duyệt, người duyệt không có quyền hoặc đơn vượt hạn mức của họ. | `sales_order.read` |  | tự dò: v2 `customer` |
| POST | `/api/sales-orders/{order_id}/withdraw-production` | Thu hồi yêu cầu sản xuất (chỉ khi phía sản xuất chưa xác nhận — 409 nếu đã xác nhận). | `sales_order.read` |  | tự dò: v2 `customer` |

## 2. Dữ liệu vào / ra chính

Chưa có — người phụ trách điền các trường mang luật nghiệp vụ.

## 3. Lỗi riêng của phân hệ

Chưa có.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 09/12/2026 | chưa cấp (QLSX 261207) | Mã đơn hàng đổi từ `DH` + năm + số sang khuôn sổ đặt hàng `ATP` / `ITP` + ddmmyy ngày đặt + 2 số; đơn sản xuất gửi từ đơn dùng lại đúng mã đó. Đơn cũ giữ mã DH |
| 11/12/2026 | chưa cấp (QLSX 261207) | Các lần sản xuất của dòng: thêm kho nhận, đơn vị vận chuyển, SL gửi / ĐVT VC, đơn giá + thành tiền VC, chi phí khác, số / ngày hóa đơn, ngày cam kết, số ngày QĐ, người / lúc ghi nhận; `PUT …/lines/{line_id}/batches` ghi theo id; người không có `production_order.read` không nhận các cột nhận hàng / hóa đơn / chi phí; `pick-options` thêm `carriers`; đính kèm phiếu giao entity `sales_order_batch` |
| 10/12/2026 | chưa cấp (QLSX 261207) | Đơn hàng bản 1.2 — một đơn nhiều dòng hàng: trường sổ KD xuống dòng (`lines[]` nhận `id` để sửa tại chỗ, `line_code`, `formula_line`, `btp_color`, `proposed_supplier_id`, `customer_materials`, `extra_packaging`…; đọc kèm `coordinator_name`, `batches`); thay `GET /core-materials` bằng `GET /formula-lines` (không trả mã ruột); thay `PUT /{id}/production-note` bằng `PUT /{id}/lines/{line_id}/production-note`; thêm `PUT /{id}/lines/{line_id}/batches`; Xuất Excel mỗi dòng hàng một dòng |
| 10/12/2026 | chưa cấp (QLSX 261207) | Đơn hàng: `is_urgent` thành cờ lưu trên đơn (lập / sửa gửi được, máy tự bật khi lịch gấp, không tự tắt; thêm `schedule_urgent` khi đọc); thêm `core_material_code` và `GET /core-materials` (ruột theo tên pháp lý, màu BTP đọc từ tên ruột); Xuất Excel thêm cột *Mã NL ruột* |
| 10/12/2026 | chưa cấp (QLSX 261207) | Đơn hàng bản 1.1: **Công ty đặt hàng** thay thương hiệu — mã đơn lấy chữ `tab_company.order_letter`, bỏ `brand_id` khỏi lập / sửa và `pick-options`; gỡ `GET /legal-names`, `GET /compose`, `POST /{id}/new-item-code` (đơn không tạo mã, mã mới qua Phiếu khai mã); lập / sửa trả 422 khi mã hàng chưa duyệt hoặc ngưng dùng; thêm `GET /lead-days`; đơn trả thêm `department_head_name`, `standard_production_days`, `is_urgent`. Xem [`../chuc-nang/03`](../chuc-nang/03-du-lieu-don-dat-hang-kinh-doanh.md) |
| 10/12/2026 | chưa cấp (QLSX 261207) | Đơn hàng theo sổ "Cập nhật dữ liệu Drive đặt hàng KD": mã đơn lấy chữ **thương hiệu** (`tab_brand.order_letter`) thay chữ công ty; thêm 23 trường của sổ vào lập / sửa đơn; thêm `GET /export/xlsx`, `GET /legal-names`, `GET /compose`, `POST /{id}/new-item-code`, `PUT /{id}/production-note`; `pick-options` trả thêm thương hiệu, thương hiệu mặc định, NCC đề xuất. Xem [`../chuc-nang/03`](../chuc-nang/03-du-lieu-don-dat-hang-kinh-doanh.md) |
