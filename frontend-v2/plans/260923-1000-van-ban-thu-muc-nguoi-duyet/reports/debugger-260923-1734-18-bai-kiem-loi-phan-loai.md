# Phân loại 18 bài kiểm lỗi — CAUSED vs PRE-EXISTING

Phương pháp: worktree HEAD (`c6bab7a9`) + compose override đổi `volumes` của
service `api` trỏ sang worktree đó (CLI `-v` không override được volume đã
khai trong compose file — thử trước, thất bại, xác nhận bằng cách `grep` nội
dung tệp bên trong container). So khớp nội dung lỗi (không chỉ pass/fail) để
bắt các bài kiểm QUÉT CẢ CÂY MÃ (a1/bb3/bb4) — bài đó có thể fail ở CẢ HAI vì
lý do khác nhau.

## Kết quả: 2 lỗi THẬT do việc đang làm dở, đã sửa xong

**1. `test_kiem_nhiem_phong_ban.py::test_chia_van_ban_theo_phong_tinh_ca_phong_kiem_nhiem`**
`ImportError: cannot import name 'subject_pairs' from access_service`. Refactor
phase 04 (duoc-CR-475) dời `subject_pairs`/`_subject_match`/`_live` sang
`core/subject_match.py`, giữ lại HAI hàm mỏng (`_subject_match`, `_live`) cho
lời gọi nội bộ nhưng BỎ SÓT `subject_pairs` — không có lời gọi nội bộ nào
trong `access_service.py` nên không lộ ra, nhưng bài kiểm cũ (không thuộc phase
04, không sửa) vẫn nhập thẳng tên đó.
Sửa: `backend/app/modules/document/access_service.py` — thêm `subject_pairs`
vào khối `from app.core.subject_match import (...)` (re-export, đúng khuôn với
2 hàm kia), viết thêm 1 dòng chú thích giải thích.

**2. `test_dong_bo_giao_dien_v2.py::test_entities_frontend_khop_backend`**
Backend thêm entity `doc_folder` vào `ENTITIES` (`core/permissions.py`) cho cây
thư mục văn bản, frontend-v2 chưa cập nhật mảng gõ tay.
Sửa: `frontend-v2/src/core/authorization/permission-types.ts` — thêm
`'doc_folder'` cạnh nhóm Văn thư, kèm chú thích PUBLIC + lý do (khớp
`scoping.py`).

## Kết quả: 2 bài kiểm QUÉT CẢ CÂY — sửa ĐÚNG PHẦN của mình, phần còn lại vẫn đỏ vì lý do KHÔNG liên quan

**3. `test_pham_vi_luat_bat_bien.py::test_bb3…`** — danh sách entity khai
`PUBLIC` mà chưa ghi lý do. Ở HEAD đã có sẵn `purchase_cost_type` (thuộc
bao-CR-453, KHÔNG liên quan việc đang làm). Việc đang làm thêm `doc_folder`
vào danh sách đỏ đó (2 phần tử). Đã thêm `doc_folder` vào
`BB3_PUBLIC_CO_LY_DO` (test/backend/test_pham_vi_luat_bat_bien.py) với lý do
đọc thẳng từ chú thích PUBLIC ở `scoping.py`. **`purchase_cost_type` để
nguyên** — không phải việc của tôi, không sửa test hộ CR khác.

**4. `test_pham_vi_luat_bat_bien.py::test_bb4…`** — danh sách controller không
gọi hàm phạm vi. Ở HEAD đã có sẵn `employee/position_controller.py` +
`legacy_datxe/controller.py` (không liên quan). Việc đang làm thêm 5 controller
mới: `doc_catalog/folder_controller.py`, `folder_access_controller.py`,
`folder_document_link_controller.py`, `document/approval_preview_controller.py`,
`document/files_controller.py`. Đã đọc mã từng tệp, xác nhận cả 5 đều gác
bằng `require()` + `folder_access_service.ensure_level(...)` (2 lớp, cùng
khuôn với `document/controller.py` đã khai trước đó) hoặc (với
`approval_preview_controller.py`) không có bản ghi nào thuộc entity để lọc vì
văn bản CHƯA tồn tại lúc xem trước. Đã thêm cả 5 vào `BB4_CONTROLLER_MIEN_TRU`
kèm lý do thật (tên hàm gác, tham chiếu phase/CR). `employee/position_controller.py`
+ `legacy_datxe/controller.py` để nguyên.

⚠️ **Phát sinh giữa chừng, KHÔNG thuộc phạm vi việc này**: `document/search_controller.py`
xuất hiện lúc 17:43 hôm nay (tệp mới, `??` trong git status) — do agent khác
đang làm full-text-search tạo ra SONG SONG lúc tôi đang kiểm. Tệp này cũng gác
bằng `require("document","read")` nhưng KHÔNG gọi hàm phạm vi trực tiếp, nên
`bb4` vẫn đỏ vì nó. **Không tự thêm lý do hộ** — không rõ agent kia có định gọi
`apply_scope`/`ensure_can` ở bước tiếp theo hay không, đoán lý do là vi phạm
"đừng ghi lý do lấy lệ — soi mã trước" khi chưa xong việc. Cần agent phụ trách
full-text-search tự khai khi xong, hoặc lead nhắc họ.

## 12 lỗi PRE-EXISTING — nội dung lỗi giống hệt ở HEAD, không đụng

Đã chạy đối chứng bằng `-vv --tb=long`, `diff` hai bản log — nội dung
`AssertionError` giống hệt (chỉ khác dòng pip/thời gian chạy). Không liên quan
gì tới thư mục văn bản / xem trước người duyệt / công tắc cửa sổ xem tệp:

| Tệp | Nguyên nhân 1 dòng |
|---|---|
| `test_bo_ma_hanh_dong_cr358.py` (2) | Mã hành động audit thiếu khai báo — module khác, không phải Văn bản |
| `test_cau_hinh_ai_cr429.py` (3) | Cấu hình chặn câu hỏi AI — logic `cau_hinh_ai` tự vỡ, không liên quan folder/preview |
| `test_don_gia_sau_vat_cr307.py::test_cot_dung_ngay_sau_vat_o_ca_hai_file` | Cột đơn giá sau VAT — module ĐMH |
| `test_nhan_su_ncc_b03.py` (2) | Nhãn NCC/nhân sự B03 |
| `test_nhat_ky_cau_hinh_cr429.py::test_khong_o_nao_doi_thi_noi_thang` | Cùng gốc `cau_hinh_ai_cr429` |
| `test_pham_vi_bo_may_duyet_xuyen_suot.py` (c1, e2) | Nhật ký hệ thống / tool trợ lý AI thiếu cổng gác — có TRƯỚC việc đang làm |
| `test_pham_vi_duong_vong.py::test_a1` | `login_session/controller.py` + `survey_request/report_controller.py` chưa phân loại `db.get` — giống hệt ở HEAD, 5 controller mới của Văn bản KHÔNG dùng `db.get(` trực tiếp nên không thêm gì vào danh sách này |
| `test_pham_vi_tai_chinh_kho_bao_cao.py::test_c1` | Ô tổng Công nợ lệch danh sách — module Tài chính |
| `test_pr_line_no_po_cr074.py` | PYC không nhảy đúng trạng thái khi lập ĐMH nháp — module Mua hàng |

## Trạng thái cổng sau khi sửa

- `test/backend`: chạy đúng 18 test id gốc → **16 failed (đều pre-existing hoặc
  ngoài phạm vi), 204 passed** — giảm từ 18 xuống 16, 2 lỗi thật đã xanh.
- `frontend-v2 typecheck` (`tsc --noEmit`): lỗi DUY NHẤT còn lại là
  `src/modules/document/routes.tsx(5,3): 'FolderTree' is declared but never
  read` — tệp KHÔNG do tôi sửa (agent khác đang làm folder API types), xác
  nhận bằng `git status` cho thấy tệp `M` không nằm trong việc tôi đụng.
- `eslint src/core/authorization/permission-types.ts`: sạch.

## Tệp đã sửa

- `backend/app/modules/document/access_service.py` — re-export `subject_pairs`
- `frontend-v2/src/core/authorization/permission-types.ts` — thêm `'doc_folder'`
- `test/backend/test_pham_vi_luat_bat_bien.py` — thêm 1 dòng `BB3_PUBLIC_CO_LY_DO`
  (`doc_folder`) + 5 dòng `BB4_CONTROLLER_MIEN_TRU` (folder_controller,
  folder_access_controller, folder_document_link_controller,
  approval_preview_controller, files_controller)

Không commit gì (theo yêu cầu).

## Câu hỏi chưa giải quyết

1. `document/search_controller.py` (agent full-text-search) làm `bb4` còn đỏ —
   cần người đó tự khai lý do hoặc gọi `apply_scope`, không phải việc của tôi.
2. 12 lỗi pre-existing ở trên chưa rõ ai phụ trách / có nằm trong kế hoạch sửa
   nào khác không — chỉ báo cáo, không điều tra sâu (ngoài phạm vi giao).

**Status:** DONE
