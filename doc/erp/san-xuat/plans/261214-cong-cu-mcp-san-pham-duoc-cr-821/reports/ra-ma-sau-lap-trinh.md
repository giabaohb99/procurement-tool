# Rà mã độc lập sau lập trình duoc-CR-821 (14/12/2026)

Phạm vi: các tệp thuộc CR-821 trên nhánh `feature-product`, chưa commit. Không sửa mã, không commit. Đối chiếu plan bản 0.2 và `reports/ra-ke-hoach-cong-2.md`.

## Kết quả chạy

- pytest (`--timeout=120`, từng tệp, không lọc `-k`): `*cr821*`, bài canh sửa, cr207/cr213, G7 (cr216), tool router, bài đếm 103, P4–P6, CR-818, cr358, b07, bất biến phạm vi, y_dinh_tu_nho, `test_assistant_*`, `test_agent_hub_*`, `test_ai_skill*`: **452 passed, 5 skipped** (nhóm 1); **1153 passed, 1 failed, 3 errors** (nhóm rộng).
  - 1 failed: `test_assistant_gon_luot_dot2_cr192.py::test_khong_khop_nhom_thi_du_cong_cu_va_doc_cam_nang_bang_tool` (danh mục cẩm nang bị cắt ở trần 1500 ký tự nên thiếu `nha-may-he-thong-cong-viec`). **Có sẵn ở HEAD, không do CR-821**: tôi chạy lại bản `git archive HEAD` trong `/tmp` của container, vẫn đỏ y hệt.
  - 3 errors: `test_agent_hub_bien_ban_khong_bia.py` (môi trường, không liên quan).
  - 3 skipped của `_mysql.py` (cần `CR821_MYSQL=1`); tài khoản `app` không có quyền tạo DB `rv_*` (lỗi 1044) và không có mật khẩu root, nên **tôi không chạy được phần MySQL**. Savepoint của `log_formula_views` và đồng hồ `func.now()` chỉ được chứng minh trên SQLite (pysqlite xử lý savepoint khác MySQL, xem memory "pysqlite savepoint false green").
- `ruff check app`: 2 lỗi F401 ở `stock/stock_matrix.py`, `stock/warehouse_schema.py`; hai tệp này không nằm trong diff, có sẵn. Tệp CR-821 sạch.
- Không có ngoặc kép góc, emoji, dấu xung đột trong diff.
- `git stash list`: 2 mục, ngày 11/12 (CR-811) và 03/11, đều có trước phiên này; không có mục mới, cây làm việc đúng danh sách tệp CR-821, không thấy gì bị mất. Không kiểm được `git stash pop` đã chạy hay chưa (không để lại dấu), nhưng không có tệp lạ trong `git status`.
- Probe tạm trong `/tmp` của container (đã xóa): ma trận `qty` xấu, race ngân sách, rò bộ nhớ đếm.

Đối chiếu B1–B5, N1–N10, G1–G3: B1, B2, B3, B4 (một phần, xem C2), B5, N1, N2, N3, N4, N5, N6, N7, N8, N9, N10, G3 đều **có thật trong mã**. B2 và B4 còn lỗ (xem dưới).

---

## CHẶN (nên sửa trước khi commit)

### C1. Công thức lọt ra ngoài chat riêng qua `search_chat_history` và sổ nhớ
- Cơ chế: câu trả lời của bot ở chat riêng (kèm dòng thành phần, lượng) được lưu vào `AgentMessage` (`action = tra_loi`). `search_chat_history` (nhóm `mine`, **bật mặc định ở MCP**, và chạy được cả ở chat nhóm) trả lại 400 ký tự của các câu trả lời đó. Bộ lọc kênh không riêng ở `agent_hub/personal_memory.py:514` (`hide_salary`) chỉ lọc chữ lương / phụ cấp / thu nhập; `assistant/tools/personal_tool.py:54` truyền `hide_salary=not is_private_conversation(ctx)`. Không có gì lọc câu trả lời của `product_bom_card` / `product_bom_explode`.
- Hệ quả: người dùng bật MCP (nhóm `product_bom` TẮT, ngân sách `formula_per_min` không áp, không ghi `formula_view`) hay hỏi ở nhóm chat vẫn lấy lại được công thức đã hỏi ở chat riêng. Lời hứa "công thức chỉ ở chat riêng / MCP khi quản trị bật nhóm" bị vô hiệu. Đây đúng là lớp lỗi đã gặp ở CR-757 (memory `channel-gate-bypass-history-and-model-args`) nhưng CR-821 không áp lại.
- Cùng lớp: sổ nhớ tự rút (`personal_memory._SECRET_RE` không có công thức), `search_notes` ở MCP. Câu dặn "đừng chép công thức vào ghi chú" (`SAFE_NOTE` ở `product_bom_tool.py:48`) chỉ là lời dặn mô hình, không có máy chặn.
- Cách sửa tối thiểu: mở rộng `salary_turn_spans` (`personal_memory.py:478`, nó đã dò sổ ý định `tab_agent_intent.tools` theo tên tool) thành "lượt riêng tư" gồm cả `product_bom_card`, `product_bom_explode`; đổi tham số thành `hide_private=not is_private_conversation(ctx)`. Ở `intent_ledger.TOOL_SUB` hai tool này dùng chung nhãn `LOOKUP_PRODUCT` nên **không** dùng nhãn được, phải dò theo tên tool trong cột `tools`. Thêm vào bài canh: ca "câu trả lời công thức ở chat riêng, rồi MCP và chat nhóm gọi `search_chat_history`" phải rỗng. Sổ nhớ: thêm dòng có `component_code` / tên tool công thức vào `_SECRET_RE`-tương đương hoặc ghi nợ có tên.

### C2. Bài canh AST khóa "một cửa" nhưng phần còn lại của ba thư mục AI chỉ được canh bằng dò chuỗi, lách được dễ
`test_tep_ngoai_danh_sach_trang_khong_co_chu_modules_bom` (`test_ai_cua_dinh_muc_cr821.py:133`, và `test_ai_modules_do_not_reach_bom` của P6) chỉ tìm chuỗi `modules.bom`, `tab_bom`, `BomLine`. Tôi kiểm các dạng sau đều **không bị bắt**:
- `from app.modules import bom` · `from ...bom.controller import list_bom_headers` (import tương đối).
- Cách đang có sẵn trong repo: `erp_read_tool._route("bom.explode_controller", "explode")` (`erp_read_tool.py:33`, dựng `app.modules.{module}` bằng `importlib` lúc chạy); `report_summary_tool._route(...)` cùng khuôn. Thêm một resource `erp_read` / báo cáo trỏ về `bom.*` là xong, chuỗi không chứa `modules.bom`. Đây chính là điểm "resource name" bạn hỏi.
- `from app.modules.product_history...`, `formula_view_session...` (đọc giá trị công thức qua lịch sử, không có chữ `bom`).
- Phần "AST + danh sách trắng" chỉ áp cho `product_bom_tool.py`; `agent_hub/policy.py` nằm trong danh sách trắng nguyên tệp nên có thể import bất cứ gì.

Cách sửa:
1. Quét AST **mọi** tệp trong ba thư mục: giải quyết import tương đối theo đường tệp rồi cấm module chứa phân đoạn `bom`, `product_history`, `formula_view_session`, `change_log_read_policy`; cấm `importlib` / `__import__` ngoài `erp_read_tool.py` và `report_summary_tool.py`.
2. Bài canh trên bảng chạy thật: duyệt `erp_read_tool` resources và `report_summary_tool` routes, khẳng định không mục nào có module bắt đầu bằng `bom.`, `legal_name.` (trừ công cụ mới), `formula_view_session.`, `product_history.`.
3. Tránh `policy.py` phải vào danh sách trắng: đặt sáu tiền tố mới ở một tệp ngoài ba thư mục, ví dụ `app/core/ai_write_deny_tables.py` (`PRODUCT_TABLE_DENY_PREFIXES = (...)`), rồi `policy.py` chỉ `DATA_DENY_TABLE_PREFIXES = (...) + PRODUCT_TABLE_DENY_PREFIXES`. Khi đó danh sách trắng chỉ còn đúng một tệp (cửa), và bài `test_danh_sach_trang_cua_bai_canh_p6_chi_co_hai_tep` thành "đúng một tệp".

### C3. Ngân sách công thức MCP: kiểm rồi mới tăng (không nguyên tử) và tính theo khóa chứ không theo người
- `mcp_log.py:126-136`: `_count(by=0)` đọc, so, rồi mới `_count(+1)`. Gọi song song vượt trần. Tôi chạy 200 luồng với trần 10/phút: **189 lượt được qua** (đường bộ nhớ; Redis có độ trễ mạng nên cửa sổ đua còn rộng hơn). Vét công thức đúng là chuyện song song.
  - Sửa: `INCRBY` trước rồi so (`n = _count(...); if n > limit: block`), như `over_limit` ngay phía dưới. Lượt bị chặn đã tăng bộ đếm cũng không sao (chặn không tốn tài nguyên).
- Bộ đếm tính theo `key.id` (`mcp.py:612`). Khóa dán tay tối đa 5 mỗi người, nhưng **khóa OAuth không tính vào trần** (`mcp_keys.py:50`, mỗi lần bấm "Cho phép" là một khóa mới) nên một người đổi khóa / cấp lại OAuth là có ngân sách mới, kể cả ngày 300. Sửa: khóa bộ đếm theo `key.user_id` (đã có trên `AgentMcpKey`).

---

## NÊN SỬA

### N-1. `_item_inputs` bậc hai theo kích thước đầu vào (`product_master_tool.py:56-65`)
Vòng lặp duyệt toàn bộ `items` và kiểm `(code, cond) not in out` trên `list`; chỉ cắt `[:cap]` **sau** vòng lặp. Đo: 5.000 mã 0,14 s; 20.000 mã 2,3 s; thân yêu cầu 1 MB (cỡ 100 nghìn mã ngắn) ước chừng vài chục giây CPU trong một luồng. Người dùng có khóa MCP + nhóm `product_master` bật là đủ. Sửa: dừng khi `len(out) >= cap` (`break`), dùng `set` để khử trùng, hoặc cắt `raw[:cap * 4]` trước.

### N-2. `days_left` dùng ngày UTC (`product_master_tool.py:126`)
`date.today()` trong container chạy UTC; module pháp lý dùng `today_and_warn_until` → `vn_today()` (`legal_state.py:43`). Từ 00:00 đến 06:59 giờ VN `days_left` của công cụ lệch 1 so với `state_label` / `expiry_service` (cùng kết quả mà hai con số mâu thuẫn). Dự án đã có `app.core.vn_time.vn_today` kèm chú thích đúng lỗi này. Thay `date.today()` bằng `vn_today()`; thêm ca kiểm giờ 17:30 UTC.

### N-3. `supplier_item_resolve` chiều `to_theirs` có thể trả "không có" sai (`product_master_tool.py:89-105`)
Gọi route danh sách với `q = mã của mình`, `page_size = 50`, rồi lọc đúng mã trong Python. Route lọc `q` theo **đầu mã hoặc đầu tên** (`list_service.apply_filters`), bỏ qua nếu dưới 2 ký tự, và xếp theo `supplier_code`. Một họ mã dài (`HH0417` trùng 60 biến thể cùng nhà cung cấp) đẩy mã đúng ra ngoài trang 1 và câu trả lời thành "Chưa có cặp mã đã duyệt" (sai). Sửa: tra `Product.id` bằng `apply_scope(Product)` theo mã đúng rồi truyền `product_id` cho route (lọc chính xác); chiều này cũng bỏ `stock_condition` của người hỏi (`_cond`), nên ghi rõ hoặc lọc theo `stock_condition`.

### N-4. Chuỗi do người nhập nằm ngoài khóa `*_text`
Câu dặn chống tiêm lệnh chỉ nói về các khóa `*_text`, nhưng các khóa sau mang chữ người gõ mà tên không có hậu tố: `supplier_item_code` (to_theirs, lấy từ DB, tới 100 ký tự, `product_master_tool.py:96`), `record_no` (số hồ sơ pháp lý, `:144`, `:158`), `unit_name` / `supplier_unit_name` (danh mục), `label` (pháp lý). Mức độ thấp nhưng mâu thuẫn với lời hứa "chữ tự do chỉ trong `*_text`". Đổi tên thành `supplier_item_code_text`, `record_no_text`, và cho bài so chuỗi quét mọi giá trị chuỗi.

### N-5. `guarded` nuốt lỗi DB mà không dọn phiên (`product_spec_common.py:97-99`)
Ngoại lệ chung chỉ `log.exception` rồi trả câu chung. Lỗi mức cơ sở dữ liệu (đứt kết nối, deadlock) có thể để phiên ở trạng thái cần `rollback`, sau đó `mcp.handle` ghi `mcp_log` bằng cùng phiên sẽ ném `PendingRollbackError` (mất dòng nhật ký, hoặc 500). Cổng MCP có `db.rollback()` cho ngoại lệ thoát ra khỏi `call_tool`; `guarded` làm ngoại lệ không thoát ra nữa. Sửa: ở nhánh `except Exception` gọi `ctx.db.rollback()` (cổng MCP làm vậy) nhưng chú thích rằng ở chế độ nhúng nó bỏ việc dở của lượt chat; hoặc dùng savepoint quanh phần gọi route. Bài `test_ngoai_le_la_thanh_cau_chung` hiện chỉ giả lập ném `RuntimeError` từ `call_route`, không kiểm phiên dùng tiếp được.

### N-6. Hồi quy nhỏ ở bộ đếm trong bộ nhớ (`mcp_log.py:106`)
Khi Redis hỏng, bản cũ quét mọi khóa không thuộc cửa sổ hiện tại; bản mới chỉ quét khóa **cùng bucket** (`mcp:rl:{bucket}:`). Bucket theo IP / khóa không bao giờ quay lại thì không bao giờ được dọn. Đo: 1000 bucket cũ → 1000 khóa còn nguyên. Redis sập + quét khóa sai từ nhiều IP = tăng bộ nhớ không giới hạn. Sửa: lưu `(đếm, hạn)` và quét theo hạn, hoặc quét toàn cục theo cửa sổ của từng khóa. Cũng ghi nhận: Redis hỏng thì bộ đếm ngày là theo từng tiến trình.

### N-7. Câu chặn ngân sách gộp hai trần và nhãn lý do sai
`mcp.py:612-617`: câu luôn nói "đủ {per_min} lượt trong phút này (hoặc {per_day} trong ngày)" dù chỉ trần ngày chạm; AI sẽ khuyên "chờ một phút rồi hỏi lại" và lặp. Nhật ký ghi `REASON_ROW_BUDGET` ("Quá ngân sách dữ liệu") cho cả lượt công thức nên màn nhật ký không tách được. Cho `formula_over_limit` trả `"minute" | "day" | None` và đặt lý do riêng. Ngoài ra kiểm ngân sách chạy **trước** `tool_blocked` (nhóm tắt), nên khóa gọi công cụ của nhóm đang tắt vẫn đốt ngân sách và nhận câu "đủ lượt" thay vì "nhóm tắt".

### N-8. Web và bot không có ngân sách công thức (nợ đã ghi, nhưng nên có chốt)
Đã ghi nợ trong tài liệu (`06-cong-mcp.md`, `04-bao-mat-va-van-hanh.md`) nên đúng quy trình. Vì web và bot chính là kênh chủ đạo, đề xuất cùng `_count` theo `user_id` (khoảng 6 dòng) cho `_channel_allowed()` ở `product_bom_tool.py`, đặt `formula_per_day` riêng; để bản sau nếu anh Được chốt hoãn thì giữ nguyên nợ.

### N-9. Dedup / thời lượng CR-818 (đúng, kèm lưu ý)
- Lọc `ai_channel` ở `formula_view_log.py:70-74` và `formula_view_session/service.py:33` đúng: phiên web không còn gắn nhầm dòng do AI ghi, lượt AI không bị nuốt sau lượt web.
- `open_session` gọi `log_formula_views(... VIA)` rồi `_latest_view_audit_id` cùng kênh 0, khớp nhau. Lượt AI không có phiên nên vào `unmeasured_views` của người đó (`stats_service.py:70`) **không kèm kênh**; tài liệu nói "kèm tên kênh", thực tế chỉ dòng lịch sử có chữ "qua ..." trong `message`. Sửa chữ tài liệu hoặc thêm cột kênh vào thống kê.
- Savepoint đúng chủ ý (N3), `return 0` trong khối `with` phát hành savepoint bình thường. Cạnh còn lại: `begin_nested()` tự flush việc dở; nếu chính flush đó lỗi thì rơi vào `except` với `committing=False`, không rollback, phiên để lại hỏng. Hiếm, nhưng phiên nhúng có việc dở của lượt chat; nên `rollback` khi lỗi do flush hoặc ghi chú rõ.
- Chưa chạy được bài MySQL (xem phần "Kết quả chạy"); CI mặc định không chạy `_mysql.py`, nên phần savepoint và `func.now()` trên MySQL chưa có người kiểm độc lập.

---

## GỢI Ý (thấp)

1. `processor_id` rác ("abc") bị kẹp thành `0` nghĩa là "chỉ bản dùng chung" (`product_bom_tool.py:117`), âm thầm đổi ý. Nên báo lỗi tham số hoặc bỏ lọc.
2. `_legal_expiring`: `offset` không chia hết 25 bị làm tròn xuống (`product_master_tool.py:165`), AI lặp lại dòng.
3. `fmt_exact` ghi "không qua float" nhưng chiều `to_theirs` đi qua `call_route` (`jsonable_encoder` đổi Decimal thành float): hệ số trên 15 chữ số có nghĩa sai âm thầm và không có cờ như `fmt_qty`. Thực tế hệ số nhỏ nên ít rủi ro; sửa chữ chú thích hoặc thêm cờ.
4. Kích thước: `product_bom_tool.py` 243 dòng và `product_master_tool.py` 212 dòng (ngưỡng 200 của quy ước); bài kiểm `*_dinh_muc.py` 347 dòng. Tách `_line/_head/_explode_lines` ra tệp riêng nằm **trong** danh sách trắng AST hoặc để nguyên và ghi lý do.
5. `_item_inputs` nhận `code` là dict / list và chuyển thành chuỗi `str(...)`; chỉ chấp nhận `str`.
6. Nhật ký: CLAUDE.md yêu cầu ghi cả `change-log.md` lẫn `nhat-ky-task.md`; trong diff mới chỉ có `change-log-ai.md`. Cần thêm mục sổ nhật ký khi gộp.
7. HDSD / RAG (`seed_help_ket_noi_ai_mcp.py`, reindex) giao CR-820; ghi nhận vì quy ước "xong tính năng thì cập nhật HDSD + RAG".

---

## Đã kiểm, đạt

- **Quyền, kênh**: thiếu `bom.read` thì cùng một câu `denied` dù mã có hay không (kiểm quyền trước, tra mã sau); `product_bom_card` cần thêm `product.read`; chat nhóm, tài khoản lùi, kênh 0 bị từ chối; cổng B ký `x-agent-ai-channel` và `x-agent-private-chat`, đổi sau khi ký là 401; thiếu header thì công thức bị từ chối còn hai tool kia vẫn chạy.
- **G7**: hai nhóm tắt mặc định (cấu hình đã lưu cũ vẫn tắt vì `saved_groups.get(key, default_on)`), `tool_listed` ẩn khỏi `tools/list`, `tool_blocked` chặn gọi thẳng, mỗi tool đúng một nhóm. FE đọc giới hạn qua `describe()` nên không cần sửa khóa mới.
- **Không có đường vòng khác ra công thức**: không tool nào đọc `ChangeLog` / `AuditLog`; `erp_read`, `dataset_query`, `report_summary`, `product_search`, `search_docs` không có tài nguyên `bom`; bài `test_khong_co_tool_nao_khac_tra_dong_thanh_phan` đạt (nhưng xem C2 cho khả năng thêm sau).
- **Dữ liệu trả**: danh sách trắng thật (không `note`, `density`, `same_as_product_id`, tên người duyệt); `component_text` chỉ dòng chưa có mã, cắt 120; `warning_text` cắt 400; số 6 chữ số, `1.2e-05` thành `0.000012`; cờ "chữ số cuối có thể sai" trên 15 chữ số có nghĩa.
- **`qty` xấu** (probe thật): `"abc"`, `NaN`, `Infinity`, `1e30`, `"1e-7"`, `True`, `[1]`, `{}`, `-1`, `0`, `1e9+0.01`, `10**400`, chuỗi 400 chữ số đều trả câu lỗi chuẩn, không 500, không lộ ngoại lệ; `1e9` đúng biên được qua; `"1_000"` và chữ số Ả Rập được Decimal chấp nhận (vô hại).
- **Chặn GHI bot quản trị**: 13 mô hình + `tab_formula_view_session` đều dưới tiền tố bị chặn (kiểm bằng registry), `tab_packaging_bom`, `tab_brand` không bị chặn nhầm, bài canh dùng `__tablename__` thật.
- **Tiêm lệnh**: cả bốn mô tả có câu dữ liệu-không-phải-chỉ-dẫn, có bài so chuỗi; chuỗi do người nhập đi qua `cut()` và khóa `*_text` (trừ N-4).
- **Khai đủ theo skill them-cong-cu-mcp**: sổ công cụ, `READ_TOOLS`, `FORMULA_TOOLS`, `ROW_BUDGET_TOOLS` (cho `supplier_item_resolve`), nhóm G7, `tool_router` có `\b` và không có "het han" trơn, `TOOL_SUB`, bảng E2, bài đếm 103, handbook, tài liệu 06 / 02 / 04. `core/config.py` thêm hai dòng là hợp lý vì `mcp_settings.LIMITS` đọc mặc định từ `settings` và các khóa `AGENT_MCP_*` khác đã ở đó.

## Câu hỏi còn mở

1. C1: anh Được chốt cách lọc: dò theo tên tool trong `tab_agent_intent.tools` (đề xuất) hay thêm nhãn ý định riêng?
2. C3: ngân sách theo người (`user_id`) hay theo khóa như plan bản 0.2? Đề xuất theo người vì khóa OAuth không bị trần.
3. Có root MySQL để chạy `CR821_MYSQL=1` trước khi commit không? Tôi không chạy được.
4. Bài `test_assistant_gon_luot_dot2_cr192.py` đỏ có sẵn ở HEAD: ai giữ? (liên quan trần 1500 ký tự danh mục cẩm nang, không thuộc CR-821.)
