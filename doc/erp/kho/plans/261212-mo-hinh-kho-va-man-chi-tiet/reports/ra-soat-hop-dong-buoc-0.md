# RÀ HỢP ĐỒNG DỮ LIỆU BƯỚC 0 CỦA PHASE-02 KHO

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Rà commit `c06a266b8` (bước 0 của [phase-02-chuyen-hai-buoc-va-mau-in.md](../phase-02-chuyen-hai-buoc-va-mau-in.md) bản 0.4) theo
mục 5.2, 6, 7.1, 11.3, 11.5, 12.5, 13.2, 13.4, 13.5, 13.9, 14.2 và bảng mục 19 (N-d, N-g, G19, G20). Bước 0 chỉ là hợp đồng nên không
bắt lỗi vì thiếu logic; chỉ xét Agent 3 (giao diện) và Agent 5 (mẫu in) có dựng màn được mà không phải đổi hợp đồng về sau. Số dòng
theo cây chung lúc rà (HEAD `f5afe5240`, chứa `c06a266b8`; ba tệp `schema.py`, `controller.py`, `doc_service.py` không đổi từ commit
tới HEAD). Không sửa mã, không ghi dữ liệu.

**Kết luận: NHẬN KÈM SỬA.** Bộ mã, khóa quyền `stock_scrap` và khung đường đúng thiết kế, cổng kiểm xanh. Còn 6 chỗ thiếu trong hợp
đồng (mức N) sẽ buộc Agent 3 hoặc Agent 5 quay lại xin đổi; nên vá trong một commit nhỏ trước khi hai người dựng màn trên dữ liệu giả.

## 1. Cổng kiểm

| Lệnh | Kết quả |
|---|---|
| `pytest test/backend/test_hop_dong_phase02_buoc0_cr810.py` | 5 đạt |
| `pytest test_pham_vi_khai_du_b07.py`, `test_dong_bo_giao_dien_v2.py`, `test_canh_do_dai_o_chu_cr538.py` (từng tệp) | 21, 4, 54 đạt |
| `python -m scripts.gen_status_ts --check` (chạy ở máy) | Khớp, 105 bộ mã |
| `dung_bang_api.py --repo /repo --kiem` | `doc/erp/kho/.../api.md` không lệch (8 tệp lệch khác thuộc phân hệ khác, có từ trước) |

## 2. Đã đúng

| Mục | Kiểm |
|---|---|
| Bộ mã (5.2) | `TransferKind` 3 `SEND`, 4 `RECEIVE`; `TransitShortageAction` 1, 2; `TransitState` 1, 2; `StockPrintTemplate` 1..8 đúng tên mục 13.2; đã sinh `statuses.ts` (bộ nhãn và bộ `_CODE`) |
| Loại `CHUYEN_HUY` (11.3) | Chèn cuối `SYSTEM_REASONS`, loại chuyển, không `is_loss`, hằng `REASON_SCRAP_TRANSFER` |
| `stock_scrap` (11.5) | Đủ sổ: `ENTITIES`, `ENTITY_LABELS`, `SCOPE_FIELDS = {"company": "company_id"}`, `ENTITY_MODEL_PATHS` (`StockDoc`), `seed.py` (`stock_manager` `cancel` phạm vi công ty), `permission-types.ts`, `permission-groups.ts` (nhóm *Kho sản xuất*); nằm trong `_SYS_ENTITIES`, `pur_manager` không có (N-d); không có mã nhật ký mới nên không phải khai `ACTION_CATALOG` |
| Schema vào | `TransitReceiveIn` đủ `doc_date?, to_sub_id, note?, lines[{line_id, usable_qty, defect_qty, shortage_action?}]`; `ScrapDraftIn` đủ trường mục 11.3; `StockDocConfirm.lines?` (`ConfirmLineIn`, G19 ghi docstring); mọi chuỗi vào có trần (`Str500`, `max_length=500`), mọi danh sách vào có trần `MAX_DOC_LINES`, số lượng có `max_digits` |
| Schema ra | `TransitBlockOut`, `ReviewBlockOut` (có `my_task_id`, `can_restart`, `changed_after_approval`), `StockDocPrintOut` đúng khung mục 13.9: đầu trang `company{name, address, tax_code}` không có thương hiệu, `brand_label` từng dòng và `has_brand_change`, ô ký `{key, role, name, signature, signed_at}`, `copy_kind`, `value_toggle{allowed, default_on}` |
| Đường API (mục 6) | `receive`, `start-review` gác `stock_doc.approve`; `print` gác `stock_doc.print` và `load_scoped_doc(..., "print")`; `scrap-draft` gác `stock_doc.create`; ngoài phạm vi 404 (có bài kiểm); docstring tiếng Việt; `GET /docs/{id}` có khóa `transit`, `review` (null); api.md mục 1, 2, 5 khớp |

## 3. Lỗi

| Mã | Mức | Chỗ | Vấn đề | Cách sửa |
|---|---|---|---|---|
| N1 | N | `doc_service.py:514-577` (`serialize_docs`, dòng 553 chỉ có `to_warehouse_name`), `schema.py:260` | Giao diện không biết phiếu có **kho nhận là kho con Hủy**: đầu phiếu chỉ có `to_warehouse_name`, không có loại kho con. Mục 11.4, 11.5 gác theo kho nhận, không theo mã 2 (phiếu cũ mã 0 vào Hủy cũng phải qua cổng), nên Agent 3 không dựng được luật *nút Hủy phiếu chỉ hiện khi `can('stock_scrap','cancel')`* và dòng đỏ *Hàng sẽ ra khỏi kho Hủy về lại ...*. `can()` lại là quyền chung, không theo công ty của phiếu | Thêm vào đầu phiếu `to_warehouse_kind` (`SubWarehouseKind`) hoặc gọn hơn một cờ máy tính `cancel_needs_scrap` kèm `can_cancel` (đã xét `stock_doc.cancel`, `stock_scrap.cancel` theo phạm vi công ty); ghi vào api.md mục 2 |
| N2 | N | `controller.py:41, 182-220`; api.md mục 2 | Màn 5 thẻ **Đang vận chuyển** (mục 3.4, 6 dòng `GET /docs`) chưa có hợp đồng: lọc `transit_state`, `dest_site_id`, trường `transit_state`, `transit_days` mỗi phiếu gửi, số đếm thẻ. Agent 3 làm thẻ này trong phần C nên phải đoán tên | Ghi hợp đồng ở api.md mục 2 (tên tham số, tên trường, chỗ trả số đếm, ví dụ `counts.in_transit`); khung đường có thể nhận tham số mà chưa lọc. Đầu phiếu trả sẵn `transit_state`, `transit_days` bằng null |
| N3 | N | `schema.py:152-160` | `ConfirmLineIn.qty` mang hai nghĩa: dòng có đơn vị giao dịch thì là số theo đơn vị đó (G20), dòng khác là số theo đơn vị tồn; trùng tên cột `qty` của dòng (luôn là đơn vị tồn). Giao diện dễ gửi nhầm số đơn vị tồn, máy nhân thêm `entry_factor` | Tách: `qty` luôn theo đơn vị tồn và thêm `entry_qty: PositiveQty \| None` (dòng có `entry_unit_id` thì gửi `entry_qty`, máy tính `qty`); hoặc giữ một ô nhưng đổi tên thành `actual_qty` và ghi rõ đơn vị trong api.md |
| N4 | N | `schema.py:305-367` (`PrintDocOut`, `PrintRequesterOut`, `PrintLineOut`) | Thiếu trường mà bảng mẫu 13.6, 13.7 cần: mẫu 7 cột *Tình trạng trước → sau* (không có `condition_label` / `to_condition_label`); mẫu 5 *Đơn giá bán*, *Thành tiền bán* (`sale_price`, `sale_amount`) và *Ngày yêu cầu*; mẫu 8 *Phiếu gốc* của phiếu hủy (`reverses_doc_no`); mẫu 4 *Trưởng phòng ban* của người đề xuất; ô **Ghi chú in trên phiếu** (`print_note`, đang có trên màn phiếu, `stock-doc-detail-page.tsx:777`) không có đường ra giấy | Thêm vào `PrintLineOut`: `condition_label`, `to_condition_label`, `sale_price`, `sale_amount` (null khi không in giá, như ô tiền), `request_date`; `PrintDocOut`: `reverses_doc_no`, `print_note`; `PrintRequesterOut`: `manager_name`. Bổ sung cùng lúc ở thiết kế mục 13.9 |
| N5 | N | `schema.py:370-376` (`PrintSheetOut`) | Mẫu thuế phải **bỏ số các phiếu con** và **ghi chú lúc nhận** (bảng 13.3) nhưng hợp đồng gộp số phiếu con vào chuỗi `number_line` (*PC20140 · nhận: PC20151 ...*) và không có ô ghi chú lúc nhận. Agent 5 phải tách chuỗi hoặc xin thêm trường | Tách `number_line` thành `number_line` (số phiếu chính) và `related_line` (số phiếu con); thêm `receive_note` cho tờ 2 của mẫu 6. Giao diện xóa hai ô này ở Mẫu thuế |
| N6 | N | `schema.py:247-257` (`TransitFollowupOut`) | Thẻ lịch sử, phần *Các bước kho* (12.5) cần *Nhận hàng (người, **giờ**, số phiếu)*; followups chỉ có `doc_date`, `posted_by_name`, không có giờ bấm | Thêm `posted_at: datetime \| None` |
| G1 | G | `schema.py:309`; `core/stock_codes.py` | `copy_kind` 1 / 2 là số trần, không có bộ mã như `TransitState` (luật SMALLINT + IntEnum), giao diện phải gõ số tay | Thêm `StockPrintCopyKind` (1 `ARCHIVE` *Bản lưu*, 2 `IN_TRANSIT` *Bản đi đường*) vào `stock_codes.py`, sinh lại `statuses.ts` |
| G2 | G | `schema.py:380` | `columns` chỉ là khóa; cùng khóa `qty` có nhãn *SL thực xuất* (mẫu 1, 6) và *SL thực nhập* (mẫu 2). Giao diện tự giữ bảng nhãn theo mẫu được, nhưng dễ lệch | Cân nhắc `columns[{key, label}]` để máy chủ quyết nhãn cột |
| G3 | G | `schema.py:296` | `TransitReceiveOut.send: dict` không có kiểu; Swagger không mô tả | Ghi chú *dạng `GET /docs/{id}`* đã có; nếu sau có model đọc phiếu thì trỏ vào |
| G4 | G | `schema.py:222` | `note` của `ScrapDraftIn` nhận chuỗi chỉ có dấu cách (không cắt trắng) dù lý do bắt buộc | Dùng `StringConstraints(strip_whitespace=True, min_length=1, max_length=500)` hoặc kiểm ở phần A2 |
| G5 | G | `controller.py:434, 536` | `confirm` có `lines` trả 501 và `print` có mẫu sai trả 400 **trước** khi tra phạm vi: người ngoài phạm vi nhận 501 / 400 thay vì 404. Không lộ dữ liệu, chỉ lệch thứ tự | Gọi `_load` trước, hoặc để nguyên tới phần A rồi đổi. Tham số `template` khai kiểu `StockPrintTemplate \| None` để Swagger hiện danh sách |
| G6 | G | `controller.py:522`; api.md dòng `start-review` | `start-review` tra phiếu bằng phạm vi **đọc**; mục 6 ghi *trong phạm vi* của `approve`. Thủ kho kho đến thấy phiếu gửi qua `dest_warehouse_id` sẽ lọt qua khi có logic | Phần duyệt dùng `_load(db, doc_id, user, "approve")` và sửa dòng api.md |
| G7 | G | `controller.py:434` | Có `lines` là 501 bất kể số có đổi hay không. Nếu Agent 3 đưa hộp *Xác nhận xuất* mới lên trước phần A và luôn gửi `lines` điền sẵn, mọi lần xác nhận trên dev hỏng | Báo Agent 3: chỉ gửi `lines` cho dòng đã sửa, hoặc chờ phần A mới nối thật (đúng thứ tự mục 14.1) |
| G8 | G | `schema.py:260-271` | Một `to_sub_id` cho cả lần nhận nhưng mỗi dòng có `default_sub_id` riêng; phiếu gửi trộn bao bì và nguyên liệu thì hộp nhận không biết chọn kho con nào. Đây là chỗ thiết kế mục 6 để mở, không phải lỗi của commit | A1 chốt: `to_sub_id` đầu hộp là mặc định, cho thêm `to_sub_id?` từng dòng (đè mặc định), hoặc ghi rõ *một lần nhận một kho con* |
| G9 | G | `permission-groups.ts:54`; `seed.py` | Màn Phân quyền hiện đủ tám hành động và phạm vi *của mình* cho `stock_scrap`, dù chỉ `cancel` và công ty / tất cả có nghĩa; prod cần tick tay cho vai `stock_manager` (seed prod không ghi đè) | Ghi vào bài HDSD phần Kho và sổ việc tick tay prod của đợt; không cần sửa mã |

## 4. Agent nào bị ảnh hưởng

| Người | Chờ gì |
|---|---|
| Agent 3 | N1 (nút hủy phiếu chuyển hủy), N2 (thẻ *Đang vận chuyển*), N3 (ô *Thực xuất* với đơn vị giao dịch), N6 (giờ nhận ở thẻ lịch sử) |
| Agent 5 | N4 (trường mẫu 4, 5, 7, 8 và ghi chú in), N5 (Mẫu thuế bỏ số phiếu con, ghi chú lúc nhận); G1, G2 nếu nhận |
