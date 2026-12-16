# Phase 01 — Người duyệt dự kiến (duoc-CR-473)

## Trạng thái: DONE

## Việc đã làm

### Backend
- `approval/instance_service.py`: tách hai hàm THUẦN khỏi `open_stage`:
  `exclude_submitter_ids(approver_kind, submitter_employee_id, ids)` (I08) và
  `split_duplicate_approvers(ids, skip_duplicate, already_approved)` (I06 —
  phần PHÂN LOẠI, tách khỏi phần GHI ApprovalTask/audit vẫn ở
  `_split_duplicate_approvers`). `open_stage` gọi lại hai hàm này, hành vi y
  hệt cũ (231 test duyệt hiện có xanh nguyên).
- `approval/flow_sync_service.py`: cập nhật gọi `exclude_submitter_ids` mới
  (chỗ duy nhất khác ngoài `instance_service` từng gọi `_exclude_submitter`).
- `approval/serializer.py`: `_approver_names` → `approver_names` (public) —
  cần vì `preview_service` KHÔNG gọi được `node_out` (đụng `node.flow_id`,
  cột không có trong bản chụp JSON của luồng).
- **Mới** `approval/preview_service.py`: `preview_flow(db, entity, subject,
  submitter_employee_id, *, company_flow_only=False) -> dict` — đi hết các
  chặng của bản chụp luồng (`flow_service.step_of_stage`), áp đúng luật
  `open_stage` (bỏ người nộp trừ EMPLOYEE · bỏ trùng người chặng trước bằng
  GIẢ ĐỊNH LẠC QUAN "ai được giao việc rồi cũng duyệt" · FIELD chưa chọn ra
  câu riêng · dự phòng/dừng phiếu), tách CC ra `cc`. Cũng chứa `describe_step`
  (chuyển từ `assistant/tools/document_tool.py`, nay áp thêm
  `exclude_submitter_ids` — trợ lý AI hết nói "phiếu của chính bạn cần bạn
  ký").
- `assistant/tools/document_tool.py`: gọi `describe_step` dùng chung, bỏ hai
  hàm trùng lặp `_employee_names`/`_describe_step`.
- **Mới** `document/approval_preview_controller.py` — `POST
  /api/documents/approval-preview`, `require("document","create")`. Kiểm
  `DocType.needs_approval` trước (mode `"none"`), rồi gọi `preview_flow`.
  KHÔNG đụng `document/{model,schema,serializer,service,controller}.py`.
- `main.py`: thêm import + đăng ký router MỚI, đặt TRƯỚC `document_router`
  (route tĩnh dưới `/api/documents/...`) — `test_thu_tu_route_van_ban.py` tự
  canh việc này, đã chạy qua.
- Test mới `test/backend/test_van_ban_xem_truoc_nguoi_duyet.py` — 15 bài: hai
  luồng legacy (tắt/không khớp) · mode none (qua controller) · luồng 2 chặng ·
  nhánh theo điều kiện · không nhánh nào khớp · DEPT_HEAD khi người nộp là
  trưởng phòng · dự phòng khi không tìm được người · FIELD chưa/đã chọn · bỏ
  trùng người (bật/tắt) · CC tách riêng · bản clone chỉ lấy luồng pháp nhân ·
  **bài quan trọng nhất**: xem trước TRÙNG người được giao việc thật khi gửi
  duyệt (so cả hai chặng, gồm chặng 2 sau khi chặng 1 đã ký).

### Frontend
- `types/approval-preview.ts` (mới): `ApprovalPreviewMode/Approver/Step/CcStep/Result/Input`.
- `api/document-api.ts`: thêm `documentApi.previewApproval`.
- `shared/constants/query-keys.ts`: thêm `document.approvalPreview(params)`.
- `hooks/use-document-approval-preview.ts` (mới): debounce 400ms
  (`useDebouncedValue`) trên input, chỉ dùng ĐÚNG 7 trường
  (doc_type_id/company_id/department_id/secrecy_level/urgency/signer_employee_id/source_document_id)
  làm query key, `keepPreviousData`, `enabled` khi có doc_type_id & company_id.
- `components/document-approver-preview-card.tsx` (+ `.test.tsx`, 17 bài) —
  component THUẦN HIỂN THỊ (nhận `preview`/`isLoading` qua props, không tự gọi
  hook — hai màn dùng nó có vòng đời dữ liệu khác nhau). Danh sách chặng dọc
  dùng `TimelineItem`; bốn nhánh câu chữ đúng ưu tiên backend (có người duyệt
  → FIELD chưa chọn → tự động qua vì trùng → kẹt); CC riêng; câu chú thích
  "dự kiến..." luôn hiện.
- `document-create-page.tsx`: lưới 2 cột `lg:grid-cols-[1fr_320px]`, thẻ
  `sticky lg:top-4`; khổ hẹp thẻ đảo lên TRƯỚC form (`order-1`/`order-2`).
- `document-detail-page.tsx`: thẻ đặt NGOÀI mọi `TabsContent` (cùng chỗ với
  `DocumentApprovalBanner`), hiện khi `isDraft` (đúng cờ có sẵn — bao gồm cả
  trạng thái «Trả về»).

## Hình dạng API

`POST /api/documents/approval-preview` — body:
```json
{"doc_type_id": 5, "company_id": 1, "department_id": 2, "secrecy_level": 2,
 "urgency": 1, "owner_employee_id": 10, "drafter_employee_id": 10,
 "signer_employee_id": 0, "source_document_id": 0}
```
(`doc_type_id`/`company_id` bắt buộc dương, còn lại `0` = chưa chọn)

Trả (bọc trong `{success,message,data}`):
```json
{"mode": "flow", "engine_enabled": true, "flow_name": "Luồng văn bản",
 "steps": [{"seq": 1, "name": "Bước 1", "rule_label": "Người cụ thể: Nguyễn Văn A",
            "approvers": [{"employee_id": 9, "name": "Nguyễn Văn A", "position": "Trưởng phòng"}],
            "unresolved_reason": "", "fallback_used": false, "pending_field": "", "note": ""}],
 "cc": []}
```
`mode`: `none` (loại không cần duyệt) · `flow` · `legacy` (một bước kiểu cũ).

## Cổng đã chạy
- Backend: 231 test approval/document liên quan — xanh. `import app.main` ok.
- Frontend: `npm run typecheck` 0 lỗi · `npm run lint` 0 lỗi TRONG các tệp của
  tôi (repo tổng 32 vấn đề/1 lỗi — lỗi đó nằm ở
  `book-documents-tab.test.tsx`, tệp `??` của agent phase 02, không đụng tới)
  · `npx vitest run src/modules/document` — 42 tệp / 278 bài, xanh hết (gồm
  17 bài mới).

## Việc KHÔNG làm (ngoài phạm vi phase 01 / file ownership)
- Không sửa `document/{model,schema,serializer,service,controller}.py`,
  `doc_catalog/*`.
- Phát hiện một canary test không liên quan bị đỏ khi chạy full suite nền
  (`test_pham_vi_bo_may_duyet_xuyen_suot.py::test_e2_...` — tool trợ lý AI
  mới `propose_account_setup` của một agent khác chưa khai cửa gác) — không
  sửa, ngoài phạm vi.

## Câu hỏi còn treo
- Không có.

Status: DONE
