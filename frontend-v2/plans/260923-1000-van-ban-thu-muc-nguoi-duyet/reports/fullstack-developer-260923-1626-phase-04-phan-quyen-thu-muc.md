# Phase 04 — Phân quyền thư mục — Báo cáo triển khai (BACKEND only)

Status: DONE

CR: duoc-CR-475 (cùng CR phase 03). Không đụng frontend.

## Tệp đã tạo

`backend/app/core/subject_match.py` (71d) — hàm khớp CHỦ THỂ + hiệu lực (còn
hạn/chưa thu hồi) DÙNG CHUNG cho `tab_document_access` và `tab_doc_folder_access`
(bước 1 của plan: "tách hàm khớp chủ thể"). Import LẠI (không định nghĩa lại)
`SUBJECT_*`/`EFFECT_*` từ `document/access_model.py` (tệp đó vẫn là nguồn gốc,
tôi không sửa nó). Ba hàm public: `subject_pairs(profile)`,
`subject_match_condition(model, profile)`, `still_live_condition(model, today)`.

`backend/app/modules/doc_catalog/`:
- `folder_access_model.py` (64d) — `DocFolderAccess` (`tab_doc_folder_access`), cùng
  hình dạng `DocumentAccess` nhưng MỘT cột `level` (`FolderAccessLevel`) thay ba
  cờ `can_read/write/delete`.
- `folder_access_schema.py` (40d) — `FolderAccessGrantIn` (tự kiểm `subject_kind`/
  `effect`/`level`/`valid_from<=valid_to` bằng `model_validator`), `FolderAccessRevokeIn`.
- `folder_access_service.py` (189d) — **điểm nối DUY NHẤT**: `effective_levels(db, user, profile=None) -> dict[folder_id, level]`,
  `my_level(...)`, `ensure_level(...)` (404 không thấy / 403 thiếu mức). Luật đúng
  4 bước của đặc tả (mức nền theo pháp nhân → cộng ACL cho → cấm thắng → quản trị
  không bị cấm chặn). 2 truy vấn SQL cố định (toàn bộ `tab_doc_folder` + toàn bộ
  `tab_doc_folder_access` khớp chủ thể); phần "pháp nhân tôi thấy" tính từ `profile`
  có sẵn, không hỏi DB thêm.
- `folder_access_grant_service.py` (85d) — `grant`/`revoke`/`list_direct` (ghi ACL,
  cùng khuôn "sửa dòng còn sống thay vì thêm mới" của `document/access_service`).
- `folder_access_view_service.py` (121d) — `serialize_rows`/`list_effective` (ACL +
  kế thừa, kèm tên), `annotate_detail` (gắn `my_level`/`effective_access` vào node
  chi tiết, `effective_access` CHỈ trả khi `my_level >= MANAGE`).
- `folder_access_controller.py` (67d) — `GET/POST /api/doc-folders/{id}/access`,
  `DELETE /api/doc-folders/{id}/access/{access_id}`.
- `folder_document_link_controller.py` (54d) — TÁCH khỏi `folder_controller.py` (giữ
  <200 dòng): `PUT /api/documents/{id}/folders`, nay có thêm cửa ĐÓNG GÓP.
- `test/backend/test_van_ban_thu_muc_quyen.py` (26 ca) — ma trận đầy đủ: thấy/không
  thấy theo pháp nhân (`all`/`company`/`dept`/include công ty khác), kế thừa mức
  nền, `default_access=PRIVATE` khóa nhánh, ACL cho xuyên rào không cần pháp nhân,
  cấm ở cha chặn con, cùng ACL theo phòng ban/pháp nhân, hết hạn, thu hồi, quản trị
  không bị cấm chặn, `ensure_level` 404/403, ca "5 văn bản chỉ thấy 2" (1 mật loại
  `is_personal` · 1 bị cấm đích danh · 1 phòng khác · 2 thấy), lọc rỗng khi thư mục
  không thấy, cửa ĐÓNG GÓP khi gắn văn bản, grant/revoke, `default_access` sai dải
  bị chặn, `annotate_detail` che `effective_access` với người không phải Quản lý.

## Tệp đã sửa

- `doc_catalog/folder_tree_service.py` — `_visible_folder_ids` nay gọi thẳng
  `folder_access_service.effective_levels(...)`, luôn trả một TẬP CỤ THỂ (không còn
  `None`="thấy tất" của phase 03). `get_detail` gọi
  `folder_access_view_service.annotate_detail` gắn `my_level`/`effective_access`.
- `doc_catalog/folder_controller.py` — mọi route ghi thêm `ensure_level(...)` SAU
  `require(...)` (không thay); `get_folder` (`/{id}`) thêm `ensure_level(VIEW)` →
  404 khi không thấy. `create_folder` cần CONTRIBUTE trên CHA; `update_folder`/
  `move_folder`/`reorder_folders`/`delete_folder` cần MANAGE; `move_folder` thêm
  CONTRIBUTE trên CHA MỚI. Bỏ `document_folder_router` (dời sang tệp riêng).
- `doc_catalog/folder_link_bulk_service.py` — `move_documents`/`bulk_unlink` thêm
  `ensure_level(CONTRIBUTE)` trên thư mục ĐÍCH TRƯỚC vòng lặp (một lần cho cả lô);
  `folders_for_documents` thêm tham số TÙY CHỌN `user=None` — có thì lọc bớt thư mục
  người xem không thấy.
- `doc_catalog/folder_link_query.py` — `folder_documents_condition` thêm bắt buộc
  `user, profile`; thư mục không thấy → `Document.id == -1` (rỗng thật, không lộ
  gì); `include_subfolders` giao thẳng trong SQL với tập thư mục thấy được (con
  riêng tư không góp văn bản vào lượt duyệt thư mục cha).
- `doc_catalog/folder_service.py` — `update_folder` xử lý `default_access` (kiểm
  dải `FolderAccessLevel`, 400 nếu sai).
- `doc_catalog/folder_schema.py` — `FolderUpdate` thêm `default_access: int | None`.
- `document/access_service.py` — bỏ `subject_pairs`/`_subject_match`/`_live` tự
  viết, gọi qua `core/subject_match.py` (hai hàm mỏng `_subject_match`/`_live` giữ
  lại để KHÔNG phải sửa mọi lời gọi trong tệp — hành vi y hệt cũ, 27+ bài
  `test_document_access.py` xanh nguyên).
- `document/serializer.py` — `serialize_many`/`serialize` thêm tham số TÙY CHỌN
  `user=None`; có thì `folders` lọc theo `folder_access_service.effective_levels`.
- `document/controller.py` (**SHARED**, có agent khác đang sửa song song — chỉ
  thêm đối số, KHÔNG đổi chữ ký hàm nào) — `_list_query` truyền `user, profile`
  vào `folder_documents_condition`; MƯỜI MỘT lời gọi `serializer.serialize(_many)`
  thêm `user=user` (list, detail, create, copy, update, submit, approve, reject,
  review, revoke, export CSV).
- `core/all_models.py` — nạp `folder_access_model` cho alembic autogenerate.
- `main.py` (**SHARED**, additive only) — thêm import + `include_router` cho
  `doc_folder_access_router`; đổi import `document_folder_router` sang tệp mới.
- `test/backend/test_van_ban_thu_muc.py` — 2 ca (`test_tree_khong_dem_van_ban_...`,
  `test_search_folders_gap_dau`) VIẾT CHO PHASE 03 (giả định "chưa có ACL = thấy
  hết"), nay phase 04 bật ACL thật nên actor không grant gì thì không thấy gì nữa
  — ĐÚNG Ý đặc tả, không phải lỗi của tôi. Sửa tối thiểu: ca đầu cấp ACL đích danh
  cho thư mục (giữ đúng ý gốc "thấy thư mục ≠ đọc văn bản", chỉ đổi CƠ CHẾ cấp thấy
  từ ngầm định sang ACL tường minh); ca sau cấp `document.read scope=company`.

Migration: `backend/migrations/versions/1c035ad17323_duoc_cr475_phan_quyen_thu_muc.py`
(viết tay theo mẫu `a41c7d5e9b02`, `down_revision=e4a1c9d572b6`, head mới
`1c035ad17323`). Xác nhận không lệch: `alembic revision --autogenerate` sau khi
`upgrade head` → grep `doc_folder_access`/`folder_access` trong diff → RỖNG (phần
lệch ~650 dòng còn lại là nợ kỹ thuật cũ, không đụng). Round-trip `upgrade head` →
`downgrade -1` → `upgrade head` sạch. Đã `alembic upgrade head` trên DB local.

## Luật đã cắm (đúng đặc tả phase 04)

1. Mức nền: thấy nhánh pháp nhân (qua `document.read`) → lấy `default_access`
   TỔ TIÊN gần nhất có khai (gốc pháp nhân = CONTRIBUTE, đặt PRIVATE khóa nhánh).
2. ACL cho của thư mục + tổ tiên → cộng vào (max), MỞ ĐƯỢC thư mục dù KHÔNG với
   tới pháp nhân (chia sẻ xuyên rào) — test `test_acl_cho_dich_danh_mo_duoc_nhanh...`.
3. ACL cấm của thư mục hoặc tổ tiên → không thấy, cấm thắng, kế thừa xuống cháu.
4. `doc_folder.write` với tới pháp nhân → luôn MANAGE, đè cả cấm.
5. Breadcrumb (`breadcrumb_map`) không lọc lại — thấy F là thấy tên tổ tiên của F
   (đúng ý "cây không gãy"), không lộ pháp nhân khác vì F đã qua cửa `ensure_level`.

"Thấy một phần": số đếm cây (`document_count`/`_branch`) và bộ lọc `folder_id=` của
`/api/documents` CHỈ đếm/trả văn bản `access_service.visible_condition` cho đọc —
kiểm bằng ca 5-văn-bản (1 mật · 1 cấm đích danh · 1 phòng khác · 2 thấy → đúng 2).
Gắn/gỡ hàng loạt vẫn theo cơ chế `{moved, denied}` sẵn có của phase 03 (mỗi văn
bản một lý do CHUNG "Không tìm thấy hoặc không có quyền"), phase 04 chỉ thêm MỘT
cửa CONTRIBUTE trên thư mục đích, không đổi hình dạng response.

## API — hình dạng JSON cho frontend (phase 05/06)

Tất cả bọc `{success, message, data}` như chuẩn chung.

### `GET /api/doc-folders/{id}` — bổ sung so với phase 03
```json
{
  "...": "mọi trường của node phase 03 (id, company_id, parent_id, kind, name,
          path, depth, status, document_count, document_count_branch)",
  "description": "...", "breadcrumb": [{"id": 5, "name": "..."}],
  "my_level": 2,
  "effective_access": [
    {
      "id": 12, "folder_id": 9, "folder_name": "Hợp đồng",
      "is_inherited": false,
      "subject_kind": 2, "subject_kind_label": "Phòng ban",
      "subject_id": 5, "subject_name": "Phòng Kế toán",
      "effect": 1, "effect_label": "Cho phép",
      "level": 2, "level_label": "Đóng góp",
      "valid_from": null, "valid_to": null, "reason": "",
      "is_active": true, "revoked_at": ""
    }
  ]
}
```
`my_level`: `0` (không có, không xảy ra vì không thấy thì cả API 404) ·
`1` Xem · `2` Đóng góp · `3` Quản lý. `effective_access` CHỈ có nội dung khi
`my_level >= 3` — người mức 1/2 nhận mảng RỖNG (không phải lỗi, không phải thiếu
trường). `is_inherited=true` khi `folder_id != id` của thư mục đang xem — giao diện
ghép "kế thừa từ ‹`folder_name`›" bằng chính `folder_name` trong dòng đó.

**Thư mục không thấy → 404** (không phải 403) trên CẢ `GET /{id}` lẫn mọi route
ghi (`PATCH`, `move`, `reorder`, `DELETE`) — đúng luật cũ của `document/access_service`,
không dò được tên thư mục riêng bằng cách thử id.

### `GET /api/doc-folders/{folder_id}/access`
`data` = mảng cùng hình dạng object ở trên (`serialize_rows`), nhưng CHỈ dòng
TRỰC TIẾP trên thư mục này (`is_inherited` luôn `false`). Cần mức Quản lý (403
nếu thiếu, 404 nếu không thấy thư mục).

### `POST /api/doc-folders/{folder_id}/access` — body `FolderAccessGrantIn`
```json
{"subject_kind": 2, "subject_id": 5, "effect": 1, "level": 2,
 "valid_from": null, "valid_to": null, "reason": ""}
```
`subject_kind`: 1 Người(id NHÂN SỰ) · 2 Phòng ban · 3 Pháp nhân · 4 Vai trò.
`effect`: 1 Cho phép · 2 Cấm (khi cấm, `level` bị BỎ QUA — server tự ép về `0`,
đừng đọc lại giá trị gửi lên). Trả `data` = MỘT object cùng hình dạng trên, 201.
Đã có dòng CÙNG (`folder_id`, `subject_kind`, `subject_id`, `effect`) còn sống
→ SỬA dòng đó (không tạo dòng mới) — gọi lại API này để "cập nhật mức" là đúng
cách dùng, không cần gọi revoke trước.

### `DELETE /api/doc-folders/{folder_id}/access/{access_id}` — body `FolderAccessRevokeIn`
```json
{"reason": "lý do thu hồi"}
```
⚠️ DELETE có BODY — `fetch`/`axios` cần gửi `body`/`data` tường minh (một số client
mặc định bỏ body trên DELETE, kiểm kỹ). Trả `data` = dòng vừa thu hồi (`is_active:false`).

### `PATCH /api/doc-folders/{folder_id}` — `FolderUpdate` thêm field
```json
{"default_access": 2}
```
`null`/bỏ trống = không đổi. Dải hợp lệ 0-3 (`FolderAccessLevel`), sai → 400. CHỈ
người mức Quản lý gọi được route này (đã gác ở tầng route, không cần FE tự kiểm
lại — nhưng ẩn ô nhập nếu `my_level < 3` cho gọn giao diện).

### Đổi hành vi (không đổi HÌNH DẠNG) của API phase 03
- `GET /api/doc-folders/tree`, `/search`: kết quả nay PHỤ THUỘC người gọi — hai
  người khác quyền gọi cùng lúc ra hai cây khác nhau (đúng ý, không phải cache lỗi).
- `POST /api/doc-folders` (tạo con): 403 nếu thiếu ĐÓNG GÓP trên `parent_id`, kèm
  câu "Cần quyền Đóng góp trở lên trên thư mục này — bạn đang ở mức ...".
- `POST /documents/link|unlink`, `PUT /api/documents/{id}/folders`: có thêm khả
  năng 403/404 TRƯỚC KHI chạm tới logic `{moved, denied}` cũ — nếu thư mục ĐÍCH
  (hoặc BẤT KỲ thư mục nào trong `folder_ids` của PUT) không đủ Đóng góp, cả
  request bị chặn (không phải từng văn bản rơi vào `denied`).
- `GET /api/documents?folder_id=X`: `X` không thấy → danh sách RỖNG (trước đây
  không có khái niệm "thấy thư mục" nên luôn lọc theo thư mục nếu tồn tại).
- `DocumentOut.folders[]` (trong list/detail văn bản): nay CHỈ liệt kê thư mục
  người xem thấy — văn bản ở 3 thư mục mà người xem chỉ thấy 1 thì mảng chỉ có 1
  phần tử (không lộ 2 thư mục riêng tư kia).

## Việc CÒN TREO / không thuộc phạm vi sở hữu tệp của tôi

1. **`document/service.py`** (create_document/update_document gọi
   `folder_link_service.set_folders` khi người dùng gửi `folder_ids` lúc
   tạo/sửa văn bản) — CHƯA có cửa CONTRIBUTE. Chỉ `PUT /api/documents/{id}/folders`
   (route riêng, tôi sở hữu) có cửa đó. Ai chạm `document/service.py` sau này nên
   thêm `folder_access_service.ensure_level(..., CONTRIBUTE)` cho từng `folder_ids`
   NẾU người dùng có gửi (rỗng thì bỏ qua, đó là tự động rơi về mặc định).
2. **`document/dashboard_service.py`** ("Gần đây") và **`document/scope_controller.py`**
   (phạm vi áp dụng) gọi `serializer.serialize_many` KHÔNG truyền `user` — `folders`
   ở hai chỗ đó CHƯA lọc theo ACL thư mục (hai tệp ngoài phạm vi sở hữu của tôi).
   Rủi ro thấp (không phải màn chính hiển thị breadcrumb thư mục) nhưng nên vá khi
   có dịp.
3. Phase 05 (màn Quản lý cây thư mục) cần đọc `my_level` để ẩn/hiện nút theo mức —
   `tree()`/`search()` HIỆN CHƯA trả `my_level` từng node (chỉ `/{id}` có). Nếu màn
   cây cần biết mức trên MỌI node cùng lúc (vd để khóa nút "Tạo con" ngay trên cây),
   gọi `GET /{id}` cho node đang chọn, hoặc báo tôi/agent kế tiếp thêm `my_level`
   vào `_node()` của `folder_tree_service.py` (không tốn thêm truy vấn — `tree()`
   đã có sẵn `effective_levels` qua `_visible_folder_ids`, chỉ cần truyền tiếp).

## Kiểm thử

- `py_compile` sạch toàn bộ tệp mới+sửa; `import app.main` chạy được, 14 route
  `doc-folders`/`documents/.../folders` đăng ký đúng.
- Mới: `test_van_ban_thu_muc_quyen.py` 26 ca — PASS.
- Hồi quy bắt buộc: `test_van_ban_thu_muc.py` (35, 2 ca sửa) + `test_van_ban_thu_muc_gan.py` (18) +
  `test_document_access.py` (27) + `test_pham_vi_khai_du_b07.py` (10) = **111 passed**.
- Hồi quy mở rộng (document): `test_document_access/test_van_ban_chong_xss/test_xuat_excel_van_ban/test_document_version/test_cay_tai_lieu_ban_clone/test_document_quan_he_cha_con/test_document_revoke_keeps_number/test_van_ban_trong_so/test_van_ban_xem_truoc_nguoi_duyet/test_sao_chep_van_ban/test_clone_phap_nhan_con/test_clone_tu_sinh_khi_ban_hanh` = **169 passed**; `test_pham_vi_van_thu.py` = **31 passed** (ca lỗi phase 02 từng ghi trong báo cáo phase 03 nay đã xanh, không phải do tôi sửa).
- `pytest -k "folder or thu_muc or document_access"` toàn `test/backend` = **98 passed** (net rộng hơn, không full suite).
- Không chạy `npm run check`/full suite theo đúng giới hạn tài nguyên máy.

## Quyết định không đoán / đã ghi lại

- Constants `SUBJECT_*`/`EFFECT_*` KHÔNG di chuyển khỏi `document/access_model.py`
  (ngoài phạm vi sở hữu tệp của tôi) — `core/subject_match.py` import lại, không
  định nghĩa hai lần.
- `document_folder_router` dời từ `folder_controller.py` sang
  `folder_document_link_controller.py` MỚI (không đổi đường dẫn API, không đổi tên
  biến `document_folder_router` mà `main.py` import) — thuần lý do 200-dòng/tệp.
- CONTRIBUTE-gate của gắn/gỡ văn bản đặt ở `folder_link_bulk_service.py` (hai hàm
  ĐÃ nhận `user`/`profile`) thay vì thêm tham số vào `folder_link_service.set_folders`
  (được gọi từ `document/service.py`, ngoài sở hữu) — tránh đổi chữ ký hàm dùng ở
  chỗ tôi không kiểm soát được.
- `annotate_detail` đặt ở `folder_access_view_service.py` (không phải
  `folder_access_service.py`) — tránh vòng phụ thuộc ngược và giữ
  `folder_access_service.py` thuần "tính mức", không lẫn "dựng JSON".

Không còn câu hỏi treo với phạm vi BACKEND của phase 04 — ba mục "Việc còn treo"
ở trên là bàn giao có chủ ý cho agent/phase sau, không phải thiếu sót.

**Status: DONE**
