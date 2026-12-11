# TÀI LIỆU API — SẢN XUẤT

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

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 11/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `legal_name`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| POST | `/api/legal-checks` | Kiểm pháp lý của tối đa 200 mã: nhãn, câu cảnh báo nói rõ giấy nào, kèm từng hồ sơ khi `detail`. | `legal_name.read` | `apply_scope` |  |
| GET | `/api/legal-documents/expiring` | Danh sách giấy pháp lý sắp hết hạn, đã hết hạn hoặc đang gia hạn, kèm số mã bị ảnh hưởng. | `legal_name.read` | `apply_scope` |  |
| PATCH | `/api/legal-documents/{did}` | Sửa giấy tờ (loại, số, ngày, vô hạn, đang gia hạn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-documents/{did}` | Xóa một giấy tờ pháp lý (dây tệp bản quét đi theo). | `legal_name.delete` |  |  |
| GET | `/api/legal-names` | Danh sách tên pháp lý kèm số hồ sơ và số mã đang gắn. | `legal_name.read` | `apply_scope` |  |
| POST | `/api/legal-names` | Tạo tên pháp lý. | `legal_name.create` |  |  |
| GET | `/api/legal-names/{name_id}` | Chi tiết một tên pháp lý kèm hồ sơ, bên, giấy tờ (cả giấy ngưng), phạm vi. | `legal_name.read` | `get_scoped` |  |
| PATCH | `/api/legal-names/{name_id}` | Đổi tên, loại, hoạt chất, ghi chú, ngưng / bật một tên pháp lý. | `legal_name.write` | `get_scoped` |  |
| DELETE | `/api/legal-names/{name_id}` | Xóa tên pháp lý chưa gắn mã nào (hồ sơ, bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` | `get_scoped` |  |
| POST | `/api/legal-names/{name_id}/records` | Thêm một hồ sơ pháp lý dưới một tên (số hồ sơ tự tăng). | `legal_name.create` | `get_scoped` |  |
| PATCH | `/api/legal-records/{rid}` | Sửa hồ sơ pháp lý (tình trạng kinh doanh, hình thức sở hữu, công ty nhận hóa đơn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-records/{rid}` | Xóa hồ sơ pháp lý (bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` |  |  |
| POST | `/api/legal-records/{rid}/documents` | Thêm giấy tờ vào hồ sơ; gửi kèm `replaces_id` là gia hạn (giấy cũ ngưng trong cùng giao dịch). | `legal_name.create` | `get_scoped` |  |
| PUT | `/api/legal-records/{rid}/parties` | Lưu cả bộ bên của hồ sơ theo phần chênh (có `id` là sửa, không `id` là thêm, vắng mặt là xóa). | `legal_name.write` |  |  |
| PUT | `/api/legal-records/{rid}/scopes` | Lưu cả bộ phạm vi của hồ sơ theo phần chênh; mỗi dòng đúng một thương hiệu, công ty, nơi gia công hoặc mã. | `legal_name.write` |  |  |
| PUT | `/api/products/legal-name` | Gắn một tên pháp lý cho một hay nhiều mã (tối đa 500), hoặc bỏ tên khi `legal_name_id` là null. | `legal_name.write` | `apply_scope` |  |

## 2. Dữ liệu vào / ra chính

- Khóa quyền `legal_name` (PUBLIC ở phạm vi dòng; giấu bằng quyền, chỉ `admin` có sẵn). Chưa có màn: đường API do P4 (yêu cầu sản xuất, thẻ sản phẩm) và P9 (màn pháp lý) gọi.
- `PUT .../parties`, `PUT .../scopes`: lưu CẢ BỘ theo phần chênh (có `id` thì sửa, không `id` thì thêm, vắng mặt thì xóa); gửi lại y nguyên thì không ghi gì. Tối đa 50 bên, 200 dòng phạm vi. Mỗi dòng phạm vi đúng một trong thương hiệu, công ty, nơi gia công, mã.
- `POST /api/legal-checks`: `{product_ids (1 đến 200), company_id?, processor_id?, detail}` trả `{id mã: {display, label, warning, records?}}`. CHỈ cảnh báo, không bao giờ chặn. Ngưỡng *sắp hết hạn* đọc từ ô *Báo giấy pháp lý sắp hết hạn trước (ngày)* ở màn Cấu hình hệ thống (1 đến 3650, mặc định 180).
- `GET /api/legal-documents/expiring`: `within_days`, `state` (soon, expired, renewing, missing_date; lặp được), `doc_type`, `only_in_business`, `page`, `size` (tối đa 200). Mặc định chỉ hồ sơ đang kinh doanh.
- Tệp đính kèm đi qua `/api/attachments` chung với ba loại đối tượng mới: `legal_document` (bản quét giấy, riêng tư, gác `legal_name`), `product_artwork`, `product_certificate` (gác `product`), trần 50 MB.

## 3. Lỗi riêng của phân hệ

- 400: tên trùng sau bỏ dấu; mã gõ tay trùng; xóa tên còn mã gắn; ngày hết hạn trước ngày bắt đầu; dòng phạm vi không đúng một đối tượng, trùng dòng, nơi gia công chưa bật cờ, quan hệ ở dòng không phải nơi gia công; `replaces_id` của hồ sơ khác hoặc giấy đã ngưng; id mã không có hoặc ngoài phạm vi khi gắn tên; xóa mã, nhà cung cấp, công ty, thương hiệu hàng hóa đang nằm trong hồ sơ pháp lý.
- 422: chuỗi dài hơn cột, danh sách vượt trần, `document_url` không bắt đầu bằng http(s), ngày ngoài 1950 đến 2100, tham số T7 sai.

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 11/12/2026 | duoc-CR-812 | Thêm đường pháp lý sản phẩm: tên, hồ sơ, bên, phạm vi, giấy tờ, gắn tên cho mã, kiểm pháp lý, giấy sắp hết hạn |
