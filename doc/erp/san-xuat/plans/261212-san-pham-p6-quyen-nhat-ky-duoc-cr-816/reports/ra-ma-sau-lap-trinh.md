# Rà mã P6 Sản phẩm: quyền, nhật ký (duoc-CR-816), đợt A + B

Ngày 12/12/2026. Người rà: agent độc lập. Phạm vi: mã chưa commit trên nhánh `feature-product`. Không sửa mã, không commit.

## Kết quả chạy

| Việc | Kết quả |
|---|---|
| `pytest test/backend/test_san_pham_p6_*cr816.py --timeout=120` (11 tệp) | 127 xanh |
| Bài canh và bài P1, P3, P4 đã sửa: `test_bo_ma_hanh_dong_cr358`, `test_pham_vi_luat_bat_bien`, `test_pham_vi_khai_du_b07`, `test_man_nhat_ky_he_thong_cr407`, P1 `cr809`, P3 `cr812`, ba bài P4 | 268 xanh, 3 skip |
| `ruff check app` + ba script mới | 0 lỗi |
| `alembic heads` | một đầu `mancc815` (P6 không có migration, đúng quyết 12) |
| `kiem_tai_lieu.py` | 0 lỗi mới |
| Kiểm ký tự (ngoặc kép góc, emoji, dữ liệu thật) trên tệp mới và phần diff | không có |
| MySQL, DB tạm `rv_p6_review` (đã xóa), script `kiem_san_pham_p6_mysql.py` chế độ `seed`, `core`, `history` | đạt cả ba: seed 48/48 quyền, chạy lại thêm 0; che `snapshot_json` JSON, `request_id` BINARY(16); chống lặp theo đồng hồ MySQL, một câu chèn; lịch sử 2,5 đến 5,4 ms mỗi trang, 4 câu SQL cố định, `EXPLAIN` dùng `ix_tab_audit_log_entity_id` |
| Thử riêng (bài tạm trong `/tmp` của container, đã xóa) | N1 dưới đây tái hiện được |

## Chặn

Không có.

## Nên sửa

**N1. Lịch sử bản định mức (và mã, tên pháp lý) mất dòng sửa của dòng con đã bị xóa về sau, khi dòng xóa nằm ở trang khác.**
`backend/app/modules/product_history/parent_resolver.py:143-146` (op sửa chỉ giữ khi `row_id` thuộc tập con HIỆN CÓ hoặc học được từ dòng thêm, xóa **trong cùng lô** của trang). Đã chạy thử: dòng 777 sửa `qty` ở lượt R1, bị xóa ở lượt R2; `limit=1` thì trang 1 (R2) có dòng xóa, trang 2 (R1) ra `changes = []`. Tức "sửa lượng dòng X" biến mất vĩnh viễn ngay khi dòng X bị bỏ khỏi bản nháp (việc thường ngày: bản nháp lưu lại bộ dòng), trái F9. Bài `test_bom_update_row_resolved_through_...` chỉ thử trường hợp học cùng lô nên xanh giả.
Sửa: thêm MỘT truy vấn (số câu vẫn cố định): với các `row_id` op=2 chưa quy được, lấy `ChangeLog` `op = 3` (và op = 1) của cùng bảng con có `row_id IN (...)`, không giới hạn `request_id`, đọc khóa cha trong `snapshot_json` rồi `_snapshot_parent_ok`. Thêm ca hai trang vào `test_san_pham_p6_lich_su_cr816.py`.

**N2. Trần 2.000 dòng thay đổi cắt TRƯỚC khi quy về cha và cắt đúng phía bất lợi.**
`backend/app/modules/product_history/service.py:42-46`: điều kiện SQL giữ mọi dòng của bảng con (`table_name IN children`) của cả lượt gọi, chưa lọc theo cha, `ORDER BY id LIMIT 2001`, rồi mới `scope_changes`. Một lượt lưu tính chất nhiều mã (hay duyệt cặp hàng loạt) có hàng nghìn dòng con của mã khác sẽ đẩy dòng của đối tượng đang xem ra ngoài trần dù nó chỉ có vài dòng, và phần bị cắt là dòng **mới nhất** (id lớn) của trang. Có `truncated = true` nhưng không nói dòng hành động nào bị mất, nên mục mới nhất hiện `changes = []` như thể không đổi gì.
Sửa: quy về cha (`scope_changes`) rồi mới cắt, hoặc cắt theo từng `request_id` (giữ đủ dòng của dòng hành động mới nhất trước); thêm `truncated` theo từng mục.

**N3. `density` của đầu phiếu vẫn lộ ở thân yêu cầu trong Nhật ký hệ thống, với người thiếu `bom.read`.**
`backend/app/core/logging_policy.py:282` `_BOM_KEYS = {"lines", "items"}` không có `density`; `BomCreate`, `BomUpdate` (`bom/schema.py:29,46`) nhận `density`. Đã chạy: `mask_payload({'density': 1.25, ...}, sensitive_keys_for_path('/api/boms/5'))` trả `density: 1.25` nguyên. `system_log/service.py:~412` trả `request_body` cho người có `change_log.read`, không qua chính sách đọc. P6 coi `tab_bom.density` là cột công thức (`READ_GATED_COLUMNS`) nên đường này là lỗ còn sót của mục tiêu F3. Trước P6 lỗ đã có (P4 che nhật ký thay đổi mà bỏ sót thân yêu cầu), nhưng P6 tuyên bố "không đường đọc nào lộ".
Sửa: thêm `"density"` vào `_BOM_KEYS` (che lúc ghi, như `lines`), thêm ca vào bài canh `test_san_pham_p6_canh_cr816.py`.

**N4. Ngưỡng *sắp hết hạn* của nơi được phép dùng hằng 180 ngày, không đọc cấu hình.**
`backend/app/modules/allowed_processor/service.py:42`, `matrix_service.py:37` gọi `today_and_warn_until(DEFAULT_WARN_DAYS, ...)`; thẻ sản phẩm ngay bên cạnh (`card_service.py:75`) và `check_controller.py` dùng `read_legal_warn_days()` (cấu hình `legal_expiry_warn_days`). Quản trị đổi ngưỡng thì cùng một giấy hiện `sắp hết hạn` ở cảnh báo pháp lý mà `hợp lệ` ở `allowed_processors`/ma trận B12 (hoặc ngược lại).
Sửa: đọc `read_legal_warn_days()` MỘT lần ở controller / `get_product_card` rồi truyền `warn_days` vào hai hàm (giữ mặc định cho bài kiểm).

**N5. Hàm trùng tên chết trong `legal_name/controller.py`.**
`backend/app/modules/legal_name/controller.py:23` và `:36` đều là `_filtered_query`; bản đầu (có tham số `request`, không dùng) bị bản sau đè. Ruff không bắt (bộ luật `ruff.toml` không có F811 hiệu lực ở đây). Xóa bản dòng 23-33; người sửa sau dễ sửa nhầm bản chết.

## Gợi ý

**G1. `log_detail_views` truy cập khóa trước khối `try`.** `bom/formula_view_log.py:34`: `ln["bom_id"]`, `ln["line_role"]` chạy ngoài `try` của `log_formula_views`, nên đổi hình dạng `serialize_bom_detail` (hay thẻ) thì dấu vết hỏng làm 500 đường đọc, trái lời hứa "lỗi ghi không làm hỏng việc đọc". Dời dựng danh sách id vào trong `try`, hoặc dùng `ln.get`.

**G2. Chống lặp `formula_view` không chịu đồng thời.** Hai lượt gọi cùng người, cùng bản, cùng lúc (giao diện gọi đôi) cùng thấy "chưa xem" rồi cùng ghi: thừa một dòng. Vô hại, chấp nhận; ghi ở `api.md` một câu.

**G3. Dòng `formula_view` sẽ ngập dòng thời gian của bản.** `GET /api/audit-logs?entity=bom&entity_id=` (widget `AuditTimeline`) không có cách lọc bỏ `formula_view`, chỉ đường `product-history` có `views`. Nên có tham số `exclude_actions` hay ẩn phía giao diện khi P9 dựng màn.

**G4. Phiếu in một tầng trả `lines` hai lần** (`bom.lines` và `lines`, `print_export_service.py` nhánh `levels == "1"`). Gửi một bản là đủ.

**G5. `ExportLog.filename` thiếu ngày** (`print_export_controller.py:64` ghi `dinh-muc-<mã>.xlsx`) trong khi tệp thật và `api.md` có hậu tố ngày do `xlsx_response` thêm. Đối chiếu nhật ký xuất với tệp sẽ lệch.

**G6. `legal_name.export` không đòi `legal_name.read`** (khác `bom.export` đòi cả `bom.read`). Cùng nếp mọi đường xuất khác của hệ, nên chỉ ghi nhận: vai tự tạo có `export` mà không `read` vẫn tải được danh sách.

**G7. Ma trận B12 trả `record_no` và `note` của dòng phạm vi** cho người chỉ có `bom.read` (vai Giá vốn, Kế toán, Lab). Đúng quyết 8 (đã duyệt), nhưng `note` là chữ tự do; nếu có người ghi số giấy vào đó thì lộ. Cân nhắc bỏ `note` khỏi bản trả cho người không có `legal_name.read`.

**G8. Script (M) để lại vai `p6_tmp` khi chạy hỏng giữa chừng** (`kiem_san_pham_p6_history.py:102`): lần chạy đầu của tôi lỗi vì `procurement` local còn ở `phaply812` (thiếu `tab_bom*`), vai `p6_tmp` ở lại, lần sau đụng khóa duy nhất. Thêm `try/finally` xóa, và ghi vào công thức ở đầu `kiem_san_pham_p6_mysql.py` bước `alembic stamp <đầu của bản chép>` + `alembic upgrade head` (cùng bẫy đã ghi ở rà P5).

**G9. Tài liệu `03-nghiem-thu-co-so-du-lieu.md`:** dòng F4 dán lẫn hai câu ("Phần nơi được phép: P6 Phần nơi được phép và nhật ký cặp mã: đạt ở P6..."); dòng F3 có "giá giá trị" (gõ lặp); `api.md` ghi tên tệp xuất có `<ngày>` còn nhật ký xuất không (G5).

**G10. Bài P4 sửa theo hành vi mới có nới nhẹ, chấp nhận được:** `test_list_and_where_used_query_count_fixed` đổi thành phần so từ nguyên liệu (`nlt1`) sang nắp (`nap`) để khỏi dính ghi `formula_view`; đường tra ngược CÓ ghi nay được bài P6 `test_fresh_view_query_count_...` gánh. Không nới luật. Hai bài canh `cr358` (thêm `record_many` vào `RECORD_FUNCS`) và BB-4 (miễn trừ `allowed_processor/controller.py`, lý do thật: `supplier`, `legal_name` đều `PUBLIC` trong `SCOPE_FIELDS`; thẻ từng mã đã `get_scoped`) hợp lý.

## Đối chiếu từng trọng tâm

1. **Che nhật ký lúc đọc.** Đã lần mọi chỗ chạm `tab_change_log`, `tab_audit_log`: Nhật ký hệ thống (danh sách, chi tiết, cả khi không có `change_log.read`), `/api/audit-logs` (cả ô `search`), `product-history`, gói lưu trữ `audit/tasks.py` (R2 riêng tư, có chốt chặn khi chưa nối R2; hệ quả đã nhận quyết 2), `capability/cycle_sources.py` (chỉ cột `status`), `usage_profile` (không đọc giá trị), `work/activity_service` (chỉ thực thể công việc), MCP / trợ lý AI / `agent_hub` (chỉ GHI nhật ký; bài canh `test_ai_modules_do_not_reach_bom`), không có chỉ mục toàn văn trên nhật ký. Không đường nào lộ giá trị công thức, mã bên NCC, số giấy khi thiếu quyền, **trừ N3** (thân yêu cầu). Bỏ che lúc ghi không để lại lỗ ở chỗ đọc `tab_change_log`; riêng kênh truy vấn quản trị của bot đọc được mọi bảng (có từ trước, tài liệu đã ghi) nay nhìn thấy giá trị mới được lưu, nên mức ảnh hưởng của kênh đó tăng một nấc: nên chốt với chủ dự án bot có đọc `tab_change_log` hay không.
2. **Lịch sử.** Quy dòng con về cha đúng với `PUT legal-name` nhiều mã (chạy MySQL ca 6: chỉ còn `[7001]`); lỗi ở N1, N2. Số truy vấn cố định (4, không đổi giữa 3 và 50 dòng), không N+1 (`resolve_user_names` gom), BB-4 đạt (`get_scoped` theo từng loại, 404 khi ngoài phạm vi hay đã xóa). Một dòng hành động của cùng lượt nằm hai trang thì dòng thay đổi lặp ở cả hai (nhẹ, không ghi).
3. **`formula_view`.** Đủ sáu đường đọc (chi tiết, bung, thẻ, tra ngược, in, xuất), bảy đường ghi miễn có bài canh `test_every_bom_route_reading_formula_data_...`. Chống lặp tính bằng `func.now()` của MySQL, so với `created_at` `server_default now()`: cùng đồng hồ, đo thật đạt (dòng 11 phút thì ghi lại, 9 phút không). `record_many` không trả id: không ai cần; một câu `INSERT` (đo 1 câu cho 150 bản, chạm trần 100 + câu *và N bản khác*). `usage_profile` Q4 loại `formula_view`; không còn nguồn nào khác đếm dòng `view`. Lỗi ghi được nuốt, phiên dùng tiếp được (bài có). Ngoại lệ: G1, G2.
4. **Vai `mfg_*`.** Ma trận từng vai khớp phase-01 mục 2 (viewer không `bom.export`; pháp lý có `bom.read` + `print`; quản lý có `product.approve`). Seed: vai mới + quyền + mô tả trong MỘT giao dịch (`flush`, không `commit` giữa chừng), vai đã có không đụng (`continue` khi không `SEED_FORCE_SYNC`), `SEED_FORCE_SYNC` chỉ chèn dòng quyền thiếu, không ghi đè dòng còn, và `resync_role_perms` chỉ gọi cho `pur_manager`, `pur_admin`. Đã đo trên MySQL: lần hai thêm 0, sửa tay giữ nguyên.
5. **Tách `legal_status`.** Kiểm theo trường thực sự đổi, đúng quyết 10; `legal_status` chỉ có đường này để đổi (PATCH, nhập Excel không nhận; `PUT /products/legal-name` chỉ đổi `legal_name_id`). 404 khi thiếu `product.read` do `get_scoped(..., "read")`: chấp nhận, đã ghi ở tài liệu API; vai `mfg_legal` có `product.read` nên không gặp.
6. **In, xuất.** `bom.read` kiểm trong thân + `bom.print` / `bom.export` ở dependency, phạm vi theo đúng hành động (`print`, `export`); `tab_export_log` ghi bộ lọc; `/legal-names/export` khai trước `/{name_id}` (bài xanh); xuất tên pháp lý chỉ có mã, tên, loại, hoạt chất, số đếm, ghi chú, KHÔNG có số giấy; ô Excel qua `xlsx_response` đã có chốt chống công thức (`=`, `+`, `-`, `@`). Ghi nhận G4, G5, G6.
7. **Nơi được phép.** Lộ cho người có `bom.read` hoặc `legal_name.read` (kể cả vai chỉ xem định mức), theo quyết 8. Không nhận `supplier.read`. Ô chọn chỉ `{id, code, name}`. Xem N4, G7.
8. **Bài canh.** Đã nêu ở G10. Ba bài P4 sửa theo hành vi mới không nới luật (so `nap`, khởi động nguội ghi `formula_view`, đếm 15 đường thay 13).
9. **Migration, script che lại, script (M).** Không có migration; chỉ mục `(entity, entity_id, id)` không cần (EXPLAIN dùng `ix_tab_audit_log_entity_id`, rows 9.540 của bản phổ biến, 5 ms). `che_lai_nhat_ky_dinh_muc.py` đúng: theo lô 2.000, chạy lại được, không `JSON_SET`, mặc định chỉ đếm. Script (M) từ chối mọi DB không có tiền tố `sp_p6_` / `rv_` và đòi `--db == DB_NAME`; chỉ chạm DB tạm. Xem G8.
10. **Chuỗi, định danh, rò dữ liệu thật, F8.** Định danh tiếng Anh, hàm là động từ, chuỗi tiếng Việt, không emoji, không ngoặc kép góc; dữ liệu giả số 9; không dữ liệu thật trong repo. Câu F8 ở tệp 03 khớp bài (đổi một lượng thì chỉ dòng đó có nhật ký); chỗ lệch chữ duy nhất là G9.

## Câu chưa rõ

1. N2: muốn cắt theo từng dòng hành động (giữ trọn dòng thay đổi của mục mới nhất) hay nâng trần?
2. G3: ẩn `formula_view` khỏi `/api/audit-logs` mặc định, hay để màn P9 tự lọc?
3. Kênh truy vấn quản trị của bot: có cần chặn đọc `tab_change_log` nay giá trị công thức nằm đó?

**Status:** DONE_WITH_CONCERNS
**Summary:** Mã P6 đạt: 127 bài P6 và 268 bài canh xanh, ruff 0 lỗi, MySQL tạm (seed, che, chống lặp, lịch sử) đạt, không có migration. 0 Chặn, 5 Nên sửa, 10 Gợi ý. Chính sách che lúc đọc phủ đủ mọi đường đọc nhật ký, trừ thân yêu cầu (N3).
**Concerns/Blockers:** N1 (lịch sử mất dòng sửa của dòng con đã xóa, đã tái hiện), N3 (`density` lộ ở thân yêu cầu cho người có `change_log.read` thiếu `bom.read`), N2 (trần 2.000 cắt trước khi quy về cha), N4 (ngưỡng hạn lệch cấu hình) nên sửa trước khi commit.
