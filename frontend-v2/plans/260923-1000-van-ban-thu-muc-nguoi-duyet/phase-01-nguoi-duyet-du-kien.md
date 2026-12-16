# Phase 01 — Người duyệt dự kiến

**Ưu tiên:** cao · **Trạng thái:** ☐ · **Phụ thuộc:** không

## Bối cảnh
- `backend/app/modules/approval/flow_service.py` — `is_enabled`, `pick_flow` (:103), `nodes_of`, `step_of_stage` (:234)
- `backend/app/modules/approval/approver_resolver.py` — `resolve(db, node, subject, submitter_employee_id)`, 7 kiểu người duyệt
- `backend/app/modules/approval/instance_service.py:135-190` — luật lúc chạy (`open_stage`): bỏ người nộp, bỏ người đã duyệt chặng trước, `on_no_approver`, bỏ node CC
- `backend/app/modules/document/approval_bridge.py:25-44` — `entity_context(doc)`: `doc_type_id, company_id, department_id, secrecy_level, urgency, owner/drafter/signer_employee_id`
- `backend/app/modules/assistant/tools/document_tool.py:87-200` — bản xem trước "thô" đang nằm trong trợ lý AI
- `frontend-v2/src/modules/document/pages/document-create-page.tsx` — 3 bước `FormStepper`, bấm "Tiếp tục" bước 1 đã lưu nháp

## Yêu cầu
- Ngay trên màn tạo, người soạn thấy: luồng nào sẽ áp, từng chặng tên gì, ai duyệt (tên + chức vụ), chặng nào **chưa tìm ra người** và hệ xử lý ra sao.
- Tự cập nhật khi đổi Loại · Pháp nhân · Phòng ban · Độ mật · Độ khẩn · Người ký.
- Ba trạng thái phải nói thành câu: *luồng nhiều chặng* · *duyệt một bước kiểu cũ (không luồng nào khớp / tắt bộ máy)* · *loại này không cần duyệt* (`DocType.needs_approval = false`).
- Chặng kiểu FIELD (người ký) khi chưa chọn người ký → «Sẽ là người ký — chưa chọn», không phải "không có ai".
- Cũng hiện ở **màn chi tiết khi văn bản còn nháp** (trước nút Gửi duyệt). Đã gửi thì thẻ này nhường chỗ cho tab Phê duyệt thật.

## Kiến trúc
**Backend**
- Tệp mới `approval/preview_service.py`: `preview_flow(db, entity, subject, submitter_employee_id, company_flow_only=False) -> dict`
  - `is_enabled` → `pick_flow` → mỗi `seq`: `step_of_stage(snapshot, seq, subject)` → `resolve` → áp đúng luật `open_stage` có thể áp trước (bỏ người nộp trừ kiểu EMPLOYEE, bỏ trùng người đã duyệt chặng trước, `on_no_approver` → người dự phòng / chặn) → bỏ CC nhưng trả riêng danh sách CC.
  - Tách phần lọc của `open_stage` thành hàm thuần dùng chung, **đừng chép** — lệch là màn xem trước nói một đằng, lúc gửi ra một nẻo.
  - Trả: `{mode: "flow"|"legacy"|"none", flow_name, steps:[{seq, name, rule_label, approvers:[{employee_id, name, position}], unresolved_reason, fallback_used, pending_field}], cc:[...] }`. Câu `rule_label` dựng ở backend (tái dùng `_describe_step` của `document_tool.py`, chuyển sang `preview_service`, trợ lý AI gọi lại hàm mới).
- Đường API `POST /api/documents/approval-preview` (ở `document/controller.py` hoặc tệp controller mới nếu controller đã quá dài), `require("document", "create")`. Body = các trường của `entity_context` (không có `id`); với `source_document_id` ≠ 0 thì `company_flow_only=True`. Người nộp = nhân sự của người đang đăng nhập.
- Không commit, không ghi audit.

**Frontend**
- `api/document-api.ts`: `previewApproval(body)`; hook `hooks/use-document-approval-preview.ts` (TanStack Query, khóa ở `shared/constants/query-keys.ts`, debounce 400ms, `placeholderData: keepPreviousData`).
- Component `components/document-approver-preview-card.tsx`: danh sách chặng dọc (số chặng · tên · người duyệt dạng avatar + tên; chặng rỗng tô cảnh báo kèm câu lý do). Có dòng chú thích: *«Dự kiến theo thông tin hiện tại — người duyệt thực tế chốt lúc gửi duyệt.»*
- Màn tạo: đặt thẻ **luôn thấy qua cả 3 bước** — lưới 2 cột ở màn rộng (form trái, thẻ phải `sticky top-*`), màn hẹp thì xếp dưới thanh bước.
- Màn chi tiết: hiện thẻ khi `status === DRAFT` (và các trạng thái sửa được), đọc giá trị từ bản ghi.

## Tệp
- Tạo: `backend/app/modules/approval/preview_service.py`, `frontend-v2/src/modules/document/hooks/use-document-approval-preview.ts`, `.../components/document-approver-preview-card.tsx` (+ `.test.tsx`), `test/backend/test_van_ban_xem_truoc_nguoi_duyet.py`
- Sửa: `approval/instance_service.py` (tách hàm lọc), `assistant/tools/document_tool.py` (gọi service mới), `document/controller.py` + `schema.py`, `document-api.ts`, `query-keys.ts`, `document-create-page.tsx`, `document-detail-page.tsx`

## Các bước
1. Tách luật lọc của `open_stage` ra hàm thuần; `open_stage` gọi lại → chạy test duyệt hiện có, phải xanh nguyên.
2. Viết `preview_service` + chuyển `_describe_step` sang; sửa trợ lý AI dùng lại.
3. Schema + đường API; kiểm bằng pytest (luồng 2 chặng, nhánh theo điều kiện, DEPT_HEAD khi người nộp chính là trưởng phòng, FIELD chưa chọn người ký, không luồng khớp, tắt bộ máy, `needs_approval=false`, bản sao chỉ lấy luồng pháp nhân).
4. Hook + thẻ + gắn vào màn tạo và chi tiết nháp.
5. typecheck · lint · `vitest run src/modules/document`.

## Todo
- [ ] Tách hàm lọc chung với `open_stage`
- [ ] `preview_service` + test
- [ ] Đường API + schema
- [ ] Trợ lý AI dùng service chung
- [ ] Hook + thẻ + gắn 2 màn
- [ ] Ba cổng frontend

## Thành công khi
- Đổi Loại văn bản trên màn tạo → danh sách người duyệt đổi trong < 1s, không toast lỗi.
- Gửi duyệt xong, người được giao việc **trùng** danh sách xem trước (với dữ liệu tổ chức không đổi) — có test so hai bên.

## Rủi ro
- Xem trước lệch thực tế nếu người gửi khác người tạo, hoặc sơ đồ tổ chức đổi giữa chừng → câu chú thích + test so khớp.
- Gọi API mỗi lần gõ → debounce, chỉ theo dõi đúng 7 trường, không theo `title`.

## Bảo mật
- Endpoint trả tên người duyệt của luồng — ai có `document.create` là thấy, giống trợ lý AI hiện nay. Không trả thông tin nhạy cảm (chỉ tên + chức vụ).
