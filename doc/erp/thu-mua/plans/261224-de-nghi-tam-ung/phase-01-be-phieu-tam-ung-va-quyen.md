# Phase 01 — Backend: phiếu tạm ứng, quyền, migration

Ưu tiên P1 · chờ · khoảng 25 phút agent · Phụ thuộc: câu 1 và 2 · [Tổng quan](plan.md)

## Mô hình dữ liệu

Phân hệ mới `backend/app/modules/advance_request/`. Tiền chỉ dùng VND, `DECIMAL(18,2)`, tính bằng `Decimal`.

**`tab_advance_request`** (AuditMixin, SoftDeleteMixin)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `code` | String(50), unique | `PDNTU00001`, cấp sau flush như YCTT; tạm dùng NULL trước khi có mã để không đụng unique |
| `po_id`, `po_code` | BIGINT, String(50), index | Một phiếu một đơn |
| `company_id`, `department_id` | BIGINT, index | Chụp từ ĐMH; phòng = `payable.service.debt_dept_of(po, db)` |
| `receiver_employee_id`, `receiver_name` | BIGINT index, String(255) | Mặc định nhân sự của người lập |
| `request_date`, `payment_method`, `note` | String(10), SMALLINT, Text | Hình thức: 1 chuyển khoản, 2 tiền mặt |
| `head_of_dept_id`, `head_of_dept` | BIGINT, String(255) | Chỉ để in, như YCTT |
| `total` | DECIMAL(18,2) | Máy chủ tính từ dòng |
| `status` | SMALLINT, index | `AdvanceStatus` 1..4 |
| `return_reason` | Text | Lý do trả lại gần nhất |
| `approved_by/at`, `paid_by/at` | BIGINT, DateTime | |
| `paid_date`, `payment_ref` | String(10), String(100) | Ngày chi, số chứng từ chi |

**`tab_advance_request_line`**

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `request_id` | BIGINT, index | |
| `debt_kind` | SMALLINT | 1 Tiền hàng, 2 Vận chuyển, 3 Chi phí thu mua; ánh xạ một chỗ sang `goods` / `shipping` / `import_cost` |
| `cost_type` | SMALLINT | Mã `tab_po_cost_type`, bắt buộc khi `debt_kind=3` |
| `po_item_id` | BIGINT | 0 = áp cho cả đơn |
| `po_cost_id` | BIGINT | 0 = chưa gắn dòng chi phí |
| `supplier_code`, `supplier_name` | String(50), String(255) | **Bên đã nhận tiền**, không phải NSTM |
| `description`, `doc_no`, `doc_date` | String(355), String(100), String(10) | |
| `amount` | DECIMAL(18,2) | > 0 |

**`tab_advance_settlement`** (tạo ở phase này để chỉ có một migration, dùng ở phase 02)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `advance_request_id`, `advance_line_id` | BIGINT, index | |
| `kind` | SMALLINT | 1 cấn trừ vào YCTT, 2 hoàn lại công ty |
| `status` | SMALLINT | 1 đang giữ, 2 đã thực hiện, 3 đã nhả |
| `payment_request_id`, `payable_id` | BIGINT, index | 0 khi hoàn ứng |
| `amount` | DECIMAL(18,2) | > 0 |
| `settled_date`, `doc_no`, `note` | String(10), String(100), String(500) | |

Không trỏ tới id dòng YCTT: `update_request` xóa rồi tạo lại toàn bộ dòng mỗi lần lưu nên id đổi.
Không xóa dòng sổ; nhả là đổi `status=3`, còn vết để tra.

**Thêm cột cho bảng cũ**, có `server_default`:
`tab_payment_request_line.advance_amount DECIMAL(18,2) = 0` (số chụp, luôn bằng tổng sổ của dòng);
`tab_payment_request.advance_skip_reason String(500) = ''`.

## Vòng đời và quyền

| Bước | Từ → đến | Quyền | Chốt thêm |
|---|---|---|---|
| Lập, sửa, xóa | Nháp | `create` / `write` / `delete` | ĐMH đã duyệt, chưa hủy, trong phạm vi đọc ĐMH của người lập |
| Gửi duyệt | 1 → 2 | `write` | Có dòng, tiền > 0, có người nhận, mỗi dòng có bên nhận tiền, có ít nhất một tệp đính kèm |
| Duyệt | 2 → 3 | `approve` | Không phải người lập hoặc người nhận |
| Trả lại | 2 hoặc 3 → 1 | `approve` | Bắt buộc lý do |
| Đã thanh toán | 3 → 4 | `approve` | Không phải người nhận; cần `paid_date` |
| Bỏ ghi nhận thanh toán | 4 → 3 | `approve` | Bắt buộc lý do; chưa có dòng sổ nào đang giữ hoặc đã thực hiện |

Không dùng `write` cho bước thanh toán (khác YCTT): NSTM có `write` nên sẽ tự xác nhận mình đã nhận tiền.

Entity mới `advance_request`, phạm vi `company` / `dept_id` / `owner` / `self=receiver_employee_id`.

| Vai trò | Quyền | Phạm vi |
|---|---|---|
| `pur_staff`, `pur_dept_staff`, `pur_dept_manager` | read, create, write, delete, print, export | company (như YCTT) |
| `pur_admin` | như trên + approve | all |
| `pur_manager` | đủ, tự có qua `_PUR_MANAGER_PERMS` | all |
| `pur_dept_admin` | read, export | company |

`pur_admin` đang chỉ đọc YCTT; giữ nguyên, chỉ mở quyền trên entity mới.

## API (`/api/advance-requests`)

`GET ""` · `POST ""` · `GET /export/xlsx` · `GET /{id}` · `PATCH /{id}` · `DELETE /{id}` · `POST /{id}/submit|approve|return|pay|undo-pay` · `GET /{id}/print`.
Đường tĩnh khai trước `/{id}`. Lấy một bản ghi bằng `get_scoped` với đúng hành động của đường. Chi tiết trả từng dòng kèm `held`, `settled`, `refunded`, `remaining` và danh sách dòng sổ.

## Tệp

- Tạo: `advance_request/{__init__,model,schema,service,lifecycle_service,serializer,controller,export}.py`; một migration.
- Sửa sổ entity: `core/permissions.py`, `core/scoping.py`, `core/entity_models.py`, `core/all_models.py`, `core/action_catalog.py`, `core/code_sets.py`, `app/seed.py`, `app/main.py`; `permission-types.ts`, `permission-groups.ts`, tệp mã sinh bằng `gen_status_ts.py`.
- Sửa đính kèm và chuông: `core/file_registry.py`, `core/attachment_scope.py`, `notification/service.py` (`_SCOPED_MODELS`, nhãn, sự kiện `advance_submitted/approved/returned/paid`).
- Sửa tham chiếu khi xóa danh mục: `supplier/service.py`, `employee/references.py`, `department/references.py`, `company/references.py`.
- Sửa `payment_request/model.py`: chỉ hai cột mới.

## Các bước

1. Gộp `origin/erp-v2`, kiểm `alembic heads` còn một đầu. Cây chung đang có `attrsec895` chưa commit của người khác: không lấy làm cha nếu nó chưa lên origin.
2. Model, migration (autogenerate rồi gọt phần trôi dạt), bộ mã.
3. Migration cấp quyền cho vai trò đã có trên DB thật, chỉ chèn khi vai trò chưa có dòng `advance_request` (seed prod không ghi đè). Gọi xóa cache quyền không cần vì api khởi động lại.
4. Service vòng đời: khóa phiếu bằng `lock_row`, kiểm trạng thái nguồn sau khi khóa. API, đính kèm, chuông, Excel.

## Bài kiểm

`test/backend/test_phieu_tam_ung_<mã CR>.py`: tổng tiền do máy chủ tính; đủ bảng chuyển trạng thái đúng và sai; tự duyệt bị chặn; NSTM gọi `/pay` nhận 403; phiếu ngoài phạm vi 404; ĐMH nháp hoặc đã hủy bị chặn; gửi duyệt thiếu tệp bị chặn; bỏ ghi nhận thanh toán khi đã có sổ bị chặn; tiền 0, âm, vượt 18 số; chuỗi quá dài ra 422.
Cụm bài canh entity trong skill `them-entity-moi`; số đếm hiện là 99 → 100 (đọc lại lúc làm).

## Xong khi

Phiếu đi trọn Nháp → Đã thanh toán qua API; cụm bài kiểm xanh; ruff 0 lỗi; migration lên rồi xuống được trên bản sao MySQL.

## Rủi ro và quay lui

| Rủi ro | Mức | Giảm |
|---|---|---|
| Vai trò trên prod không có quyền mới | Cao | Migration cấp quyền, kiểm lại ở phase 06 |
| Hai nhánh migration | Vừa | Kiểm `alembic heads` ngay trước khi đẩy |
| Lộ số tài khoản nhân sự | Vừa | Bản in ghi *kế toán tự điền* trừ khi có `employee_sensitive.read`, như YCTT nghỉ phép |

Quay lui: gỡ mã, giữ bảng và cột (đều có mặc định, mã cũ bỏ qua). Chỉ `downgrade` khi ba bảng còn rỗng.
