# Phase 04 — Phân quyền thư mục

**Ưu tiên:** cao · **Trạng thái:** ✅ (BACKEND xong — xem báo cáo
`reports/fullstack-developer-260923-1626-phase-04-phan-quyen-thu-muc.md`) · **Phụ thuộc:** 03

## Bối cảnh
- `backend/app/modules/document/access_model.py` — chủ thể `SUBJECT_EMPLOYEE/DEPARTMENT/COMPANY/ROLE` (:37-46), `EFFECT_ALLOW/DENY`, hiệu lực `valid_from/valid_to`, thu hồi bằng dấu
- `backend/app/modules/document/access_service.py` — `visible_condition` (:220), `can`/`ensure_can` (:356/:453), khớp chủ thể của người dùng
- `backend/app/core/auth.py` — `get_perm_profile` (grant + phạm vi theo pháp nhân), `perm_cache_clear`
- `backend/app/core/scoping.py` — phạm vi `document` theo `company_id`

## Yêu cầu
**Luật thấy cây (chốt 3):** người dùng thấy **nhánh pháp nhân X** khi phạm vi quyền `document.read` của họ **với tới pháp nhân X** (scope `all`, `company` gồm X, hoặc include pháp nhân X). Không với tới pháp nhân nào thì chỉ thấy thư mục được cấp riêng.

**Ba mức quyền trên thư mục** (`FolderAccessLevel`, SMALLINT):
| Mức | Được làm |
|---|---|
| 1 Xem | thấy thư mục + tên + số văn bản mình đọc được |
| 2 Đóng góp | + gắn/gỡ văn bản (mình có quyền sửa) vào thư mục; tạo thư mục con |
| 3 Quản lý | + đổi tên, chuyển, ngừng dùng, xóa, phân quyền thư mục |

**Quyền hiệu lực trên thư mục F** = xét từ gốc xuống F theo `path`:
1. Mức nền: nếu người dùng thấy nhánh pháp nhân → lấy `default_access` của thư mục gần nhất có khai (gốc pháp nhân mặc định **2 Đóng góp**; đặt `0 = Riêng tư` để khóa nhánh con với người chỉ có quyền theo pháp nhân).
2. Cộng mọi dòng **cho** trong ACL của F và tổ tiên (kế thừa xuống) → lấy mức cao nhất.
3. Có dòng **cấm** khớp người dùng ở F hoặc tổ tiên → **không thấy** (cấm thắng).
4. Vai trò có `doc_folder.write` trong phạm vi pháp nhân đó → **Quản lý** (quản trị văn thư), trừ khi bị cấm tường minh? → **Không**: quản trị không bị cấm chặn, để luôn có người gỡ được quyền sai.
5. Thấy F thì thấy **đường dẫn tổ tiên** của F (chỉ tên, không số đếm) — không thì cây gãy.

**Quyền thư mục không mở quyền văn bản** — văn bản trong thư mục vẫn lọc bằng `visible_condition`.

## Thấy một phần (chốt 23/09 — «lỡ user chỉ đọc được 1–2 trong 5»)

Ca thường gặp chứ không phải ca hiếm: thư mục **thấy được** nhưng trong đó có văn bản mật / văn bản có ACL riêng mà người này không đọc được. Luật:

| Chỗ | Làm đúng | Cấm |
|---|---|---|
| Số đếm trên cây, tổng số trang của bảng | chỉ đếm văn bản **đọc được** (`visible_condition`) | «5 văn bản (bạn xem được 2)», hay tổng thật lộ qua `total` phân trang |
| Bảng văn bản, tìm kiếm, đoạn trích, xuất CSV | chỉ văn bản đọc được | trả dòng bị che («Văn bản mật»), trả tiêu đề/số hiệu của văn bản không đọc được |
| Cột/đường dẫn «Thư mục» của một văn bản | chỉ thư mục người xem **thấy** | lộ tên thư mục riêng tư qua văn bản nằm ở hai nơi |
| Chọn hàng loạt / «chọn tất cả» | thao tác trên **danh sách id cụ thể** client gửi lên; backend lọc lại từng id qua `visible_condition` + quyền sửa | «chọn tất cả trong thư mục» chạy phía server không lọc — gỡ/chuyển luôn văn bản người đó không thấy |
| Gỡ khỏi thư mục / chuyển văn bản | văn bản không đọc được coi như **không tồn tại** → nằm trong `denied` với lý do chung «không tìm thấy hoặc không có quyền» | lý do phân biệt «không tồn tại» với «bị cấm» (dò được id) |
| Xóa thư mục (người Quản lý thấy 0 văn bản) | vẫn chặn vì còn văn bản; câu báo: *«Thư mục còn văn bản mà bạn không có quyền xem — nhờ người quản lý văn bản xử lý, hoặc chọn Ngừng dùng»*, **không kèm số, không kèm tên** | xóa được vì «thấy rỗng» → văn bản của người khác thành mồ côi / mất |
| Chuyển / ngừng dùng cả nhánh | cho phép (không đổi nội dung văn bản); hộp xác nhận nói *«n văn bản bạn xem được, và có thể còn văn bản bạn không xem được»* | chỉ chuyển phần mình thấy — tách nhánh làm đôi |
| Thư mục chỉ chứa văn bản không đọc được | vẫn hiện (người đó có quyền thư mục), số đếm 0, bảng rỗng câu *«Không có văn bản nào bạn xem được trong thư mục này»* | ẩn thư mục đi (quyền thư mục đã cho thấy) |
| Tab «Tệp» của văn bản (phase 09) | rẽ 0 / 1 / nhiều theo số tệp **xem được**; tệp trả 403 lúc mở → khung xem báo khóa, cây đánh dấu khóa, nút trước/sau bỏ qua nó | vỡ cả màn vì một tệp lỗi quyền |

Toàn bộ lọc nằm ở **backend**; giao diện không tự trừ bớt.

## Kiến trúc
- `tab_doc_folder_access` (`doc_catalog/folder_access_model.py`): `folder_id` (idx), `subject_kind`, `subject_id`, `effect`, `level`, `valid_from`, `valid_to`, `revoked_at`, `created_by`, timestamps. **Dùng lại hằng chủ thể + hàm khớp chủ thể** của `document/access_model.py`/`access_service.py` — tách phần khớp chủ thể ra hàm dùng chung (`core` hoặc `doc_catalog/subject_match.py`) thay vì chép.
- `folder_access_service.py`:
  - `effective_levels(db, user) -> dict[folder_id, level]` — **3 truy vấn cố định** (toàn bộ thư mục · ACL khớp chủ thể của tôi · pháp nhân tôi thấy), tính cả cây trong Python; cache theo `user_id` trong request.
  - `ensure_level(db, user, folder_id, level)` → 403 với câu tiếng Việt nói rõ thiếu mức nào.
  - `grant/revoke/list` — chỉ người mức Quản lý; ghi `audit.record`.
- Áp vào mọi đường của phase 03: `tree`, `search_folders`, `/{id}` (không thấy → **404**, không 403, để không dò được tên), gắn/gỡ văn bản (≥ 2), CRUD (≥ 2 tạo con, 3 còn lại).
- Lọc văn bản theo thư mục trong `/api/documents`: thư mục không thấy → coi như rỗng.
- Ô chọn thư mục ở màn tạo chỉ liệt kê thư mục mức ≥ 2.
- Thêm `default_access` vào schema sửa thư mục (chỉ mức Quản lý đổi được).

**API**: `GET/POST /api/doc-folders/{id}/access`, `DELETE /api/doc-folders/{id}/access/{access_id}`; `GET /api/doc-folders/{id}` trả thêm `my_level`, `effective_access` (danh sách quyền kể cả kế thừa, đánh dấu *kế thừa từ ‹thư mục›*).

## Tệp
- Tạo: `doc_catalog/folder_access_model.py`, `folder_access_service.py`, `folder_access_controller.py`, hàm khớp chủ thể dùng chung, `test/backend/test_van_ban_thu_muc_quyen.py`
- Sửa: `folder_constants.py`, `folder_service.py`, `folder_tree_service.py`, `folder_link_service.py`, `folder_controller.py`, `document/access_service.py` (dùng hàm khớp chung), migration của phase 03 (gộp chung nếu chưa lên dev)

## Các bước
1. Tách hàm khớp chủ thể; test ACL văn bản cũ phải xanh nguyên.
2. Model + service quyền hiệu lực + test ma trận: thấy/không thấy theo phạm vi pháp nhân; kế thừa; cấm ở cha chặn con; `default_access=0` khóa nhánh; hết hạn `valid_to`; thu hồi; quản trị không bị cấm chặn; tổ tiên chỉ hiện tên.
3. Gắn vào mọi đường của phase 03.
4. API phân quyền.

## Todo
- [x] Bộ luật «Thấy một phần» áp đủ 8 chỗ trong bảng trên + test
- [x] Hàm khớp chủ thể dùng chung
- [x] Model + `effective_levels` + test ma trận
- [x] Áp vào cây / tìm / chi tiết / gắn văn bản / CRUD
- [x] API cấp/thu quyền

## Thành công khi
- Người chỉ có phạm vi pháp nhân A không thấy một cái tên nào của nhánh pháp nhân B (kể cả qua `/search`, `/{id}`, bộ lọc `folder_id` của `/api/documents`).
- `/tree` giữ số truy vấn cố định.

## Rủi ro
- Luật kế thừa + cấm + mức nền dễ lệch giữa backend và giao diện → giao diện **không tự tính**, chỉ đọc `my_level` và `effective_access`.
- Quyền đổi mà cache cũ → tính lại mỗi request (không cache chéo request), hoặc xóa cache khi cấp/thu.

## Bảo mật
- 404 thay 403 cho thư mục không thấy.
- Tên thư mục riêng tư không rò qua breadcrumb của văn bản: serializer `folders` chỉ trả thư mục người xem thấy.
