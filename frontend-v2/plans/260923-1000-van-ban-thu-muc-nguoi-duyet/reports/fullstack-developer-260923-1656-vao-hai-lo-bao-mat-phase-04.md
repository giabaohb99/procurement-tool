# Vá hai lỗ bảo mật Phase 04 để lại — Báo cáo (BACKEND only)

Status: DONE

CR: duoc-CR-475 (cùng CR phase 04). Không đụng frontend.

## Tệp đã sửa

`backend/app/modules/document/service.py` (+109d) — cửa ĐÓNG GÓP (`CONTRIBUTE`)
khi tạo/sửa văn bản:
- `_ensure_folder_contribute(db, folder_ids, user)` — đòi mức ≥ Đóng góp trên
  MỌI id, dùng `folder_access_service.ensure_level` (không viết lại luật).
  `user=None` → bỏ qua (đường tạo tự động như `leave/approval_bridge.py`, không
  gửi `folder_ids` nên không có gì để kiểm). Thư mục không tồn tại HAY không
  thấy đều ra CÙNG một câu `404 "Không tìm thấy thư mục"` — copy đúng cách
  `folder_link_bulk_service.move_documents` đã làm (kiểm tồn tại trước, kiểm
  mức sau, một câu chung).
- `_existing_folder_ids(db, document_id)` — thư mục văn bản ĐANG có, để tính
  "mới thêm" khi sửa.
- `create_document(..., *, user=None)` — gọi `_ensure_folder_contribute` với
  TOÀN BỘ `data.folder_ids`, đặt NGAY sau `ensure_valid(...)`, TRƯỚC
  `db.add(doc)` — chặn sớm để không để lại văn bản mồ côi (đã ghi nhưng không
  gắn được thư mục nào).
- `update_document(..., *, user=None)` — chỉ kiểm thư mục MỚI THÊM
  (`folder_ids` gửi lên trừ `_existing_folder_ids`), đặt NGAY TRƯỚC
  `folder_link_service.set_folders(...)`. Thư mục ĐÃ CÓ từ trước vẫn lưu lại
  được dù người dùng vừa MẤT Đóng góp ở đó — không chặn sửa đổi khác không
  liên quan.
- Cả hai đều dùng kwarg-only `user=None` (không đổi vị trí tham số cũ) —
  backward-compatible với lời gọi cũ `create_document(db, payload, actor)` của
  `leave/approval_bridge.py` (không sửa tệp đó).

`backend/app/modules/document/controller.py` (2 dòng, file SHARED có agent
khác đang sửa song song — chỉ thêm đối số) — `create_document`/`update_document`
truyền thêm `user=user`.

`backend/app/modules/document/serializer.py` — `serialize_many` đổi MẶC ĐỊNH
khi THIẾU `user`: trước là MỞ (trả hết thư mục, di sản phase 04), nay ĐÓNG
(`folder_map = {}`) — fail closed. Đọc lại tệp ngay trước khi sửa (agent phase
09 đang thêm `has_content` ở đoạn khác, không đụng nhau).

`backend/app/modules/document/dashboard_service.py`,
`backend/app/modules/document/scope_controller.py` — mỗi tệp 1 dòng: truyền
`user=user` vào `serializer.serialize_many(...)` (trước đó gọi trơ, rơi vào
nhánh MỞ cũ → lộ tên thư mục riêng tư qua "Văn bản gần đây" của Tổng quan và
"Áp dụng cho tôi").

## Không sửa (đã kiểm, không phải phạm vi)

- `leave/approval_bridge.py` — vẫn gọi `create_document(db, payload, actor)`
  không `user`; `payload` không set `folder_ids` nên nhánh mới không kích hoạt.
- Grep toàn `app/` xác nhận CHỈ 3 nơi gọi `service.create_document`/
  `update_document`, và CHỈ 2 nơi (`dashboard_service.py`, `scope_controller.py`)
  gọi `serializer.serialize`/`serialize_many` mà thiếu `user` — cả hai đã vá.

## Vòng 2 (theo yêu cầu lead) — vá `primary_folder_path`

Lead xác nhận vá luôn trong đợt này. Đã sửa:

`backend/app/modules/doc_catalog/folder_link_bulk_service.py` —
`primary_folder_path_for_documents(db, document_ids, user=None)` viết lại:
- `user=None` → RỖNG luôn (fail closed TỰ THÂN hàm, khác `folders_for_documents`
  vốn giữ `user=None`="trả hết" cho nợ cũ — hàm này viết lại từ đầu nên không
  mang theo nợ đó).
- Đọc TOÀN BỘ liên kết thư mục của văn bản (không chỉ CHÍNH), sắp CHÍNH trước
  rồi theo `id` tăng — vẫn MỘT truy vấn. Với mỗi văn bản: thư mục CHÍNH thấy
  được thì dùng nó; không thấy thì rơi về thư mục PHỤ ĐẦU TIÊN còn thấy được;
  không thư mục nào thấy được thì rỗng — không dùng `db.get`/vòng lặp per-doc.
- Ancestor bên trong breadcrumb của thư mục ĐÃ CHỌN (vì thấy được) vẫn hiện đủ
  tên — rule 5 phase 04 ("thấy F thì thấy tên tổ tiên của F", cây không gãy),
  chỉ lọc ở bước CHỌN thư mục nào, không lọc lại từng mắt xích của breadcrumb.

`backend/app/modules/document/serializer.py` — truyền `user=user` vào lời gọi
(hàm mới tự fail-closed nên không cần bọc ternary như `folder_map`).

Re-đọc cả hai tệp (`folder_link_bulk_service.py`, `serializer.py`) ngay trước
khi sửa — `has_content` của agent phase 09 vẫn nguyên, không đụng nhau.

### Test thêm (5 ca, cùng tệp `test_van_ban_thu_muc_quyen_ghi.py`)
- Thư mục CHÍNH không thấy, không còn thư mục nào khác → rỗng.
- Thư mục CHÍNH không thấy, còn thư mục PHỤ thấy được → dùng đường dẫn thư
  mục phụ, không lộ tên thư mục chính riêng tư.
- Tổ tiên riêng tư (`PRIVATE`, tự nó không thấy) bên trong breadcrumb của một
  lá được CHIA ĐÍCH DANH (xuyên rào, không với tới pháp nhân) vẫn hiện đủ TÊN
  — đúng rule 5, có kiểm `effective_levels` xác nhận tổ tiên KHÔNG tự thấy
  trước khi assert breadcrumb.
- Không truyền `user` → rỗng hết (fail closed).
- Nối dây đầu-cuối qua `serializer.serialize_many` (có/không `user`).

### Kết quả
`test_van_ban_thu_muc_quyen_ghi.py`: 15 passed (10 cũ + 5 mới). Chạy lại đúng
phạm vi "Run only": 142 passed. `py_compile` + `import app.main` sạch. Không
commit.

## Test

`test/backend/test_van_ban_thu_muc_quyen_ghi.py` (10 ca, MỚI):
- Tạo vào thư mục chỉ Xem → 403, không tạo văn bản mồ côi.
- Tạo vào thư mục đủ Đóng góp (gốc pháp nhân, mặc định CONTRIBUTE) → OK.
- Không gửi `folder_ids` → không bị kiểm (rơi thư mục mặc định).
- Thư mục không tồn tại và thư mục không thấy → CÙNG status + CÙNG message 404.
- Sửa thêm thư mục mới thiếu Đóng góp → 403, thư mục cũ không bị đụng.
- Sửa giữ nguyên thư mục đã mất Đóng góp (hạ còn Xem) + đổi tiêu đề → lưu được.
- Sửa không đụng `folder_ids` dù mất luôn cả Xem (khóa nhánh + thu hồi ACL) →
  vẫn lưu được các trường khác.
- Tổng quan văn thư (`dashboard_service.overview`) không lộ tên thư mục riêng tư.
- "Áp dụng cho tôi" (`scope_controller.applies_to_me`) không lộ tên thư mục
  riêng tư.
- `serializer.serialize_many` không truyền `user` → `folders` rỗng (fail closed).

## Kết quả chạy

```
test_van_ban_thu_muc*.py test_document_access.py
test_document_dashboard_matran.py test_pham_vi_ap_dung.py test_tong_quan_van_thu.py
→ 137 passed
```
Chạy thêm ngoài phạm vi "Run only" để tự tin với 2 tệp SHARED (`controller.py`,
`serializer.py`): `test_pham_vi_van_thu.py` (31), `test_tong_quan_thu_mua.py`
(6), `test_nghi_phep_don_va_duyet.py` + `test_nghi_phep_qua_bo_may_duyet.py`
(65, xác nhận `leave/approval_bridge.py` không hồi quy) — đều xanh.
`py_compile` + `import app.main` sạch. Không chạy `npm run check`/full suite.
Không commit.

## Câu hỏi còn treo

Không còn — lead đã chốt vá `primary_folder_path` trong đợt này, đã xong.

**Status: DONE**
