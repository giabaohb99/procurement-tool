# TÀI LIỆU API — SẢN XUẤT

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 14/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `backend/app/modules/item_master/` (loại mã, thuộc tính, mã NCC gia công), `backend/app/modules/decision_log/` (sổ Gói: `production_order`, `outsource_order`, `qc_inspection`.
vết quyết định), bộ nạp `backend/app/modules/import_tool/` loại 25 và 26; điều phối sản xuất (kế hoạch 261207)
`backend/app/modules/production_order/`, `backend/app/modules/outsource_order/`, `backend/app/modules/qc_inspection/`. Mọi đường dưới đây mới chạy trên nhánh
`giang/quan-ly-san-xuat` (máy DX), chưa lên dev.

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/outsource-orders` | Bảng điều phối: lệnh gia công trong phạm vi, mỗi dòng có SL lệnh / đã SX / đã nhập kho, so dung sai, số ngày lệch, cờ trễ. | `outsource_order.read` | `apply_scope` | tự dò: v2 `production` |
| POST | `/api/outsource-orders` | Lập lệnh gia công từ dòng đơn sản xuất đã xác nhận (không quá phần còn chưa lập lệnh) hoặc lệnh Khác; chụp định mức. | `outsource_order.create` |  | tự dò: v2 `production` |
| GET | `/api/outsource-orders/{order_id}` | Một lệnh kèm vật tư (cần / đã yêu cầu chuyển / đã chuyển / đã tiêu hao / đang giữ), các lần báo có hàng, phiếu chuyển. | `outsource_order.read` |  | tự dò: v2 `production` |
| PATCH | `/api/outsource-orders/{order_id}` | Sửa lệnh chưa gửi NCC (đổi SL thì chụp lại định mức). | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/cancel` | Hủy lệnh. | `outsource_order.cancel` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/complete` | Hoàn thành lệnh bằng tay (khi NCC đã có hàng, phần còn lại không làm nữa). | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/pause` | Tạm ngưng / chạy lại lệnh. | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/progress` | Ghi ngày NCC xác nhận đủ NVL, ngày NCC hẹn có hàng (có ngày hẹn thì lệnh sang Đang SX), diễn giải biến động. | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/receipts` | Ghi một lần NCC báo có hàng: cộng SL đã SX, trừ vật tư tại kho NCC theo định mức (409 khi kho NCC thiếu vật tư), 409 khi vượt dung sai mà chưa chọn nhận dư. | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/send` | Gửi đơn cho NCC (Chưa gửi đơn → Chưa có lịch SX). 409 khi NCC đòi đủ vật tư mà còn vật tư chưa chuyển đủ. | `outsource_order.write` |  | tự dò: v2 `production` |
| POST | `/api/outsource-orders/{order_id}/transfer` | Lập phiếu kho chuyển vật tư sang kho tại NCC (nháp; TBP duyệt, Điều phối kho ghi sổ). | `outsource_order.write` |  | tự dò: v2 `production` |
| GET | `/api/production-orders` | Hộp nhận đơn sản xuất trong phạm vi. | `production_order.read` | `apply_scope` | tự dò: v2 `production` |
| GET | `/api/production-orders/coordinator-options` | Nhân sự chọn được làm nhân viên điều phối sản xuất: người giữ vai trò Điều phối thành phẩm / QLSX / Admin SX, cộng CVSX đang phụ trách một NCC gia công. | một trong: `production_order.read` / `production_dispatch.read` |  | tự dò: v2 `production` |
| GET | `/api/production-orders/planning` | Kế hoạch theo NCC (P12): các lệnh gia công còn chạy trong khoảng `from` / `to` (mặc định hôm nay → +60 ngày) xếp theo NCC, kèm ngày yêu cầu sẵn kho, ngày NCC hẹn, cảnh báo rơi vào ngày nghỉ NCC hoặc hẹn trễ hơn hạn. | `production_order.read` |  | tự dò: v2 `production` |
| GET | `/api/production-orders/supplier-profiles/{supplier_id}` | Thông số sản xuất của một NCC GC: số ngày SX tham chiếu, dung sai, cờ đủ vật tư mới gửi đơn, cổng KCS, kho tại NCC, ngày nghỉ. | `production_order.read` |  | tự dò: v2 `production` |
| PUT | `/api/production-orders/supplier-profiles/{supplier_id}` | Lưu thông số sản xuất của NCC GC (có rồi thì cập nhật, chưa có thì tạo). | `production_order.write` |  | tự dò: v2 `production` |
| GET | `/api/production-orders/{order_id}` | Một đơn sản xuất kèm dòng (SL đặt, mẫu, giữ, cần, đã lập lệnh, đã SX, đã nhập kho) và bảng kiểm 7 nhóm có gợi ý. | `production_order.read` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/all-orders-created` | Đánh dấu / bỏ đánh dấu *Đã lập đủ lệnh* — đơn chỉ thành Đã hoàn thành khi có cờ này và mọi lệnh đã xong. | `production_order.write` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/cancel` | Hủy đơn sản xuất kèm lý do, nhả giữ hàng. 409 khi còn lệnh gia công chưa hủy. | `production_order.cancel` |  | tự dò: v2 `production` |
| PUT | `/api/production-orders/{order_id}/checks/{group}` | Một bên ghi kết quả nhóm kiểm của mình (Duyệt / Không đạt kèm lý do / Chưa kiểm) cùng dữ liệu riêng (tối đa 4 KB). | `production_order.read` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/confirm` | QLSX xác nhận sản xuất và chọn NCC GC. 409 khi chưa đủ 7 nhóm Duyệt. | `production_order.approve` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/dispatch/approve` | Trưởng bộ phận sản xuất duyệt đơn và giao chuyên viên điều phối cho từng dòng; Admin sản xuất duyệt thay được. | một trong: `production_dispatch.approve` / `production_dispatch.write` |  | tự dò: v2 `production` |
| PUT | `/api/production-orders/{order_id}/dispatch/coordinators` | Trưởng bộ phận sản xuất / Admin sản xuất đổi chuyên viên điều phối của các dòng sau khi đã duyệt. 409 khi đơn chưa duyệt. | một trong: `production_dispatch.approve` / `production_dispatch.write` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/dispatch/reject` | *Hủy bỏ* trên thanh duyệt điều phối = từ chối sản xuất kèm lý do (hiện trên đơn CRM), do TBP sản xuất / Admin SX bấm. | `production_dispatch.read` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/dispatch/resubmit` | Kinh doanh *Gửi lại* đơn bị sản xuất yêu cầu chỉnh sửa, kèm lời trả lời (tùy chọn). | `sales_order.write` | `get_scoped` | tự dò: v2 `customer`, v2 `production` |
| POST | `/api/production-orders/{order_id}/dispatch/return` | *Yêu cầu chỉnh sửa* (bắt buộc lý do): trả đơn về Kinh doanh, lý do hiện trên đơn CRM. 403 khi người gọi không phải Trưởng bộ phận sản xuất (`production_dispatch.approve`) hay Admin sản xuất (`write`). | `production_dispatch.read` |  | tự dò: v2 `production` |
| PATCH | `/api/production-orders/{order_id}/lines/{line_id}` | Sửa SL mẫu Lab (khác 2 phải ghi lý do), tạm giữ thành phẩm (kho + SL, không quá tồn chưa ai giữ) hoặc bỏ giữ, và các cột sổ điều phối của dòng (NCC sản xuất thực tế, trạng thái đơn, ngày đủ NVL, kế hoạch nhận hàng…;… | `production_order.write` |  | tự dò: v2 `production` |
| GET | `/api/production-orders/{order_id}/materials` | Kế hoạch NVL của đơn: cần theo định mức, đã chuyển NCC, tồn khả dụng của công ty, đang về, thiếu, đã lập YCMH, đề xuất mua, công ty khác có hàng, theo dõi YCMH. | `production_order.read` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/purchase-requests` | Lập một YCMH NHÁP cho các vật tư thiếu đã chọn, nối ngược về đơn (người lập trình YCMH như thường lệ). | `production_order.write` |  | tự dò: v2 `production` |
| POST | `/api/production-orders/{order_id}/reject` | Từ chối sản xuất kèm lý do (hiện trên đơn CRM). 409 khi đơn đã có lệnh gia công. | `production_order.approve` |  | tự dò: v2 `production` |
| GET | `/api/production/batches` | Tiến độ gia công: mỗi dòng là một lần sản xuất / nhận hàng của dòng đơn hàng đã sang sản xuất. | `production_order.read` |  | tự dò: v2 `production` |
| GET | `/api/production/coordinator-assignments` | Bảng phân công chuyên viên điều phối theo NCC gia công: người chính, người dự phòng, phòng phụ trách, số dòng đơn đang mở. | `production_dispatch.read` |  | tự dò: v2 `production` |
| POST | `/api/production/coordinator-assignments/auto` | Tạo phân công tự động cho mọi NCC đã có CVSX phụ trách mà chưa có dòng phân công (không đè dòng đã có). | một trong: `production_dispatch.approve` / `production_dispatch.write` |  | tự dò: v2 `production` |
| PUT | `/api/production/coordinator-assignments/{supplier_id}` | Lưu phân công của một NCC (có rồi thì cập nhật, chưa có thì tạo); chép người chính vào CVSX phụ trách của NCC. 422 khi người đã nghỉ hoặc người dự phòng trùng người chính. | một trong: `production_dispatch.approve` / `production_dispatch.write` |  | tự dò: v2 `production` |
| DELETE | `/api/production/coordinator-assignments/{supplier_id}` | Xóa dòng phân công của một NCC (CVSX phụ trách ghi trên NCC giữ nguyên). | một trong: `production_dispatch.approve` / `production_dispatch.write` |  | tự dò: v2 `production` |
| GET | `/api/production/progress` | Tiến độ sản xuất: các dòng sản phẩm đang sản xuất (đơn đã xác nhận, chưa hoàn thành, dòng chưa Hoàn thành / Hủy đơn). | `production_order.read` |  | tự dò: v2 `production` |
| GET | `/api/production/stock-in` | Quản lý nhập kho: mỗi dòng đơn sản xuất đã xác nhận một dòng — SL cần, đã sẵn kho NCC, đã nhận, đã nhập kho thành phẩm, còn tại NCC, kho nhận, đơn vị vận chuyển, chi phí vận chuyển, số lần có hóa đơn. | `production_order.read` |  | tự dò: v2 `production` |
| GET | `/api/production/stock-in/{line_id}` | Một dòng của bảng Quản lý nhập kho kèm đủ các lần (có `id`), các lần NCC báo có hàng / nhập kho thành phẩm và danh sách đơn vị vận chuyển. | `production_order.read` | `get_scoped` | tự dò: v2 `production` |
| GET | `/api/qc-requests` | Danh sách yêu cầu KTCL trong phạm vi. | `qc_inspection.read` | `apply_scope` | tự dò: v2 `production` |
| POST | `/api/qc-requests` | Lập yêu cầu KTCL cho một lần NCC báo có hàng (KCS mặc định kiểm cả số báo; Lab mặc định 2 mẫu). | `qc_inspection.create` | `get_scoped` | tự dò: v2 `production` |
| POST | `/api/qc-requests/receipts/{receipt_id}/stock-in` | Nhập kho thành phẩm một lần NCC báo có hàng: phần đạt vào tồn thực tế, phần không đạt vào tồn lỗi. 409 khi NCC bật cổng KCS mà chưa có phiếu KCS hoàn thành; 400 khi đã nhập. | `qc_inspection.approve` | `get_scoped` | tự dò: v2 `production` |
| GET | `/api/qc-requests/{request_id}` | Một yêu cầu KTCL kèm các phiếu kiểm. | `qc_inspection.read` |  | tự dò: v2 `production` |
| POST | `/api/qc-requests/{request_id}/inspections` | Lập phiếu kiểm (`complete = true` thì chốt luôn: tính kết luận, cộng số đạt / không đạt vào lần báo). | `qc_inspection.write` |  | tự dò: v2 `production` |
| PATCH | `/api/qc-requests/{request_id}/inspections/{inspection_id}` | Sửa phiếu kiểm chưa chốt (`complete = true` để chốt). | `qc_inspection.write` |  | tự dò: v2 `production` |

### Ghi chú quyền và phạm vi theo nhóm đường (viết tay, giữ từ bản trước khi bảng dựng bằng máy)

| Đường | Mục đích | Quyền | Phạm vi |
|---|---|---|---|
| `GET/POST /api/item-code-types`, `GET/PATCH/DELETE /api/item-code-types/{id}` | Loại mã (tiền tố, quy tắc sinh mã, nhóm, hạn tạo mã) | `item_group` đọc / tạo / sửa / xóa | PUBLIC |
| `GET/PUT /api/item-code-types/{id}/attributes` | Bộ thuộc tính của một loại mã (bắt buộc, định danh, thứ tự) | `item_group` đọc / sửa | PUBLIC |
| `GET/POST /api/attributes`, `GET/PATCH/DELETE /api/attributes/{id}` | Thuộc tính mã hàng | `item_group` | PUBLIC |
| `GET/PUT /api/attributes/{id}/options` | Giá trị chọn của thuộc tính kiểu chọn | `item_group` đọc / sửa | PUBLIC |
| `GET /api/products/meta/suggest-code` | Gợi ý mã kế tiếp theo loại mã (chỉ tham khảo, tạm chốt A2) | `product.create` | — |
| `POST /api/products/meta/check-duplicate` | Kiểm trùng theo thuộc tính định danh | `product.read` | — |
| `GET/PUT /api/products/{pid}/attributes` | Giá trị thuộc tính của một mã | `product` đọc / sửa | PUBLIC |
| `GET/POST /api/supplier-item-maps`, `GET/PATCH/DELETE /api/supplier-item-maps/{id}` | Cặp mã DEGO ↔ mã NCC gia công | `supplier_item_map` | PUBLIC |
| `POST /api/supplier-item-maps/confirm`, `/unconfirm` | Chốt / bỏ chốt nhiều cặp; ghi sổ vết mỗi cặp | `supplier_item_map.approve` | — |
| `GET /api/supplier-item-maps/{id}/decisions` | Sổ vết quyết định của một cặp mã | `supplier_item_map.read` | `get_scoped` |
| `GET /api/item-code-requests`, `GET /api/item-code-requests/{id}` | Phiếu khai mã mới trong phạm vi (lọc `status`, `code_type_id`, `reason_kind`; `search`) | `item_code_request.read` | `apply_scope` / `get_scoped` (công ty, phòng, người khai) |
| `POST /api/item-code-requests`, `PATCH /{id}` | Lập phiếu nháp / sửa nháp — chỉ người khai | `item_code_request.create` | `get_scoped` |
| `POST /{id}/submit`, `/approve`, `/return`, `/cancel` | Gửi duyệt (đủ bắt buộc, không trùng định danh); duyệt một bước (không tự duyệt, chặn khi đang chạy luồng); trả lại / hủy bắt buộc lý do | `create` / `approve` / `approve` / người khai hoặc `cancel` | `get_scoped` |
| `POST /{id}/misa` | Kế toán ghi mã MISA, hệ kích hoạt mã hàng ngay | `item_code_request.write` | `get_scoped` (ghi) |
| `GET /{id}/decisions`, `GET /export/misa` | Sổ vết của phiếu; Excel các phiếu Chờ mã MISA | `read` / `export` | `get_scoped` / `apply_scope` |
| `GET/POST /api/stock-txn-types`, `GET/PATCH/DELETE /{id}` | Loại giao dịch kho (23 loại sheet Admin, có nguồn); loại đã dùng không xóa | `warehouse` | PUBLIC |
| `GET /api/stock-docs`, `GET /{id}`, `POST`, `PATCH /{id}` | Phiếu kho trong phạm vi; lập / sửa nháp (thay cả bộ dòng) | `stock_doc` read / create / write | `apply_scope` / `get_scoped` (công ty, phòng, người lập) |
| `GET /api/stock-docs/pick-options` | Phần đầu phiếu: người lập chụp từ tài khoản (họ tên, chức vụ, bộ phận, trưởng phòng), danh sách công ty, trưởng bộ phận chọn được, người có quyền duyệt phiếu kho | `stock_doc` read | — |
| `POST /api/stock-docs/{id}/submit` | Trình Trưởng bộ phận duyệt (chặn thiếu công ty / người duyệt, người duyệt không có quyền, công ty sở hữu thiếu tồn, sửa giá chuyển không lý do) | `create` + người lập | `get_scoped` write |
| `POST /api/stock-docs/{id}/approve`, `/return`, `/reject` | Duyệt một bước; trả lại / từ chối bắt buộc lý do. Người lập chỉ duyệt khi tự chọn mình làm người duyệt; chặn khi phiếu đang chạy luồng nhiều bước | `approve` | `get_scoped` approve, hoặc là người duyệt được chọn trên phiếu |
| `GET /api/stock-docs/{id}/availability` | Tồn của công ty sở hữu so với số cần xuất; mã thiếu kèm công ty cùng kho có hàng và giá vốn | `read` | `get_scoped` |
| `POST /api/stock-docs/{id}/company-transfer` | Lập phiếu chuyển công ty nháp cho phần thiếu từ `source_company_id` (giá = giá vốn công ty chuyển đi) | `create` | `get_scoped` (phiếu gốc) |
| `POST /api/stock-docs/{id}/post`, `/cancel`, `GET /{id}/decisions` | Ghi sổ phiếu ĐÃ DUYỆT theo công ty (chặn tồn âm, 409 nêu dòng); hủy phiếu chưa ghi sổ (bắt buộc lý do); sổ vết | `write` / người lập hoặc `cancel` / `read` | `get_scoped` |
| `POST /api/imports` (loại 25, 26), rồi `/{bid}/commit`, `/{bid}/revert` | Nạp Excel mã NCC gia công (25), sheet Data VTBB (26) qua Quản lý Import | `import.create` + `supplier_item_map.create` (25) / `product.write` (26) | — |
| `GET /api/production-orders`, `GET /api/production-orders/{id}` | Hộp nhận đơn sản xuất (cờ hạn xử lý 3 / 5 ngày, số nhóm kiểm đã Duyệt); một đơn kèm dòng và bảng kiểm 7 nhóm có gợi ý. Giá bán chỉ trả khi có `production_price.read` | `production_order.read` | công ty, phòng KD gửi đơn |
| `PATCH /api/production-orders/{id}/lines/{line_id}` | Mẫu Lab (khác 2 phải ghi lý do), tạm giữ thành phẩm (không quá tồn chưa ai giữ), bỏ giữ | `production_order.write` | như trên |
| `PUT /api/production-orders/{id}/checks/{group}` | Kết quả một nhóm kiểm (Duyệt / Không đạt có lý do), dữ liệu riêng ≤ 4 KB | `production_order.write` | như trên |
| `POST /api/production-orders/{id}/confirm`, `/reject`, `/cancel`, `/all-orders-created` | QLSX xác nhận và chọn NCC (409 khi chưa đủ 7 nhóm) / từ chối có lý do (409 khi đã có lệnh) / hủy / cờ đã lập đủ lệnh | `approve` · `approve` · `cancel` · `write` | như trên |
| `GET /api/production-orders/{id}/materials`, `POST /api/production-orders/{id}/purchase-requests` | Kế hoạch NVL (cần, đã chuyển NCC, khả dụng theo công ty, đang về, thiếu, đề xuất mua, công ty khác có hàng, theo dõi YCMH); lập YCMH nháp cho dòng thiếu | `read` · `write` | như trên |
| `GET /api/production-orders/planning`, `GET/PUT /api/production-orders/supplier-profiles/{supplier_id}` | Kế hoạch theo NCC (lệnh còn chạy, cảnh báo ngày nghỉ, hẹn trễ); thông số sản xuất của NCC | `read` · `write` | lệnh theo phạm vi `outsource_order` |
| `GET/POST /api/outsource-orders`, `GET/PATCH /api/outsource-orders/{id}` | Bảng điều phối lệnh gia công (lệch ngày, dung sai, `late=1`); lập lệnh từ phần còn lại của dòng đơn sản xuất hoặc lệnh Khác, chụp định mức | `outsource_order` read / create / write | công ty |
| `POST /api/outsource-orders/{id}/transfer`, `/send`, `/progress`, `/pause`, `/receipts`, `/complete`, `/cancel` | Lập phiếu kho chuyển vật tư sang kho NCC; gửi NCC (409 khi NCC đòi đủ vật tư); tiến độ; tạm ngưng; NCC báo có hàng (trừ vật tư theo định mức, 409 vượt dung sai); hoàn thành; hủy (đã gửi thì NCC phải chấp nhận) | `outsource_order.write` (hủy: `cancel`) | công ty |
| `GET/POST /api/qc-requests`, `GET /api/qc-requests/{id}`, `POST/PATCH /api/qc-requests/{id}/inspections` | Yêu cầu KTCL (KCS / Lab) và phiếu kiểm; chốt phiếu tính kết luận, cộng số đạt / không đạt vào lần báo | `qc_inspection` read / create / write | công ty |
| `POST /api/qc-requests/receipts/{receipt_id}/stock-in` | Nhập kho thành phẩm một lần báo: đạt vào tồn thực tế, lỗi vào tồn lỗi; 409 khi NCC bật cổng KCS mà chưa có phiếu KCS xong | `qc_inspection.approve` + đọc được lệnh | công ty |

## 2. Dữ liệu vào / ra chính

- **Chốt / bỏ chốt** nhận `{ids: [...], reason?: string ≤ 500}`; `reason` ghi vào sổ vết (không bắt buộc với hai việc này).
- **Sổ vết quyết định** trả mảng dòng, cũ trước: `action` (bộ mã `decision_action`) + `action_label`, `actor_name`,
  `actor_role_label` (chức vụ · phòng ban; vai trò phân quyền, chụp lúc quyết), `created_at`, `evidence` (mảng
  `{label, value}` chụp lúc quyết), `reason`, `corrects_id` (khác 0 khi dòng sửa sai dòng trước), `files`
  (`{link_id, filename, ...}`, tải qua `/api/attachments/{link_id}/download`, gác bằng quyền đọc phiếu cha),
  `audit_log_id` (nối về nhật ký thao tác để xem trước → sau).

## 3. Lỗi riêng của phân hệ

| Mã | Khi nào |
|---|---|
| 400 | Người nhập hoặc sửa gần nhất của cặp mã tự chốt; chốt cặp ngưng dùng; mã DEGO không có trong danh mục |
| 400 | Phiếu khai mã: người khai tự duyệt; duyệt thẳng khi phiếu đang chạy luồng nhiều bước; ghi mã MISA sai tiền tố / mẫu hoặc phiếu chưa duyệt |
| 409 | Phiếu khai mã: trùng bộ định danh với mã đã có (gửi duyệt, kích hoạt); mã MISA đã có trong danh mục |
| 400 | Sổ vết: trả lại / từ chối / hủy / sửa sai thiếu lý do; sửa sai không trỏ đúng dòng của cùng phiếu; căn cứ quá 40 mục hoặc quá 16 KB |
| 409 | Phiếu kho: ghi sổ làm tồn âm — câu lỗi nêu dòng, mã, kho, công ty, tồn còn, số xuất; không ghi gì |
| 409 | Phiếu kho: trình khi công ty sở hữu không đủ tồn — câu lỗi nêu dòng, mã, số còn / cần / thiếu và công ty cùng kho có hàng |
| 422 | Phiếu kho: trình khi chưa chọn công ty sở hữu / người duyệt; người duyệt (kể cả chính người lập) không có quyền duyệt phiếu kho |
| 400 | Phiếu kho: ghi sổ phiếu chưa duyệt; sửa phiếu đã trình; phiếu chuyển công ty có giá chuyển khác giá vốn công ty chuyển đi mà không ghi lý do |
| 403 | Phiếu kho: người lập duyệt thay khi đã chọn người khác, hoặc người không phải người duyệt được chọn và phạm vi không phủ phiếu |
| 404 | Đọc sổ vết của cặp mã không có hoặc ngoài phạm vi |

## 4. Bộ lọc danh sách

Chưa có.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 30/11/2026 | chưa cấp (QLSX 261128 P1) | Thêm các đường loại mã, thuộc tính, mã NCC gia công, chốt / bỏ chốt, sổ vết quyết định, bộ nạp 25 và 26 |
| 30/11/2026 | chưa cấp (QLSX 261128 P2) | Thêm nhóm đường `/api/item-code-requests` (phiếu khai mã mới có duyệt) |
| 30/11/2026 | chưa cấp (QLSX 261128 P3) | Thêm `/api/stock-txn-types`, `/api/stock-docs`; `/api/inventory` trả thêm `qty_temp`, `qty_defect`, `qty_available`; `/api/inventory/moves` lọc theo `doc_id`, `txn_type_id`, `bucket` |
| 01/12/2026 | chưa cấp (QLSX 261128 P3 lát 2) | Phiếu kho có người lập / công ty sở hữu / Trưởng bộ phận duyệt: thêm `pick-options`, `submit`, `approve`, `return`, `reject`, `availability`, `company-transfer`; `post` nay cần phiếu đã duyệt và quyền `write` (trước là `approve` trên phiếu nháp); `/api/inventory` trả thêm `company_name` |
| 09/12/2026 | chưa cấp (QLSX 261207) | Đơn sản xuất mang lại mã đơn hàng CRM (`ATP20012605`); mã đó đã có đơn sản xuất (thu hồi rồi gửi lại, đơn cũ mã DH) thì cấp mã mới theo ngày tiếp nhận |
