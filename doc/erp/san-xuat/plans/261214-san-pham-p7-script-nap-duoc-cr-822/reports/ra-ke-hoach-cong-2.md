# Rà kế hoạch P7 (duoc-CR-822), cổng 2, độc lập

Ngày 14/12/2026. Phạm vi: `plan.md`, `phase-01/02/03`, đối chiếu mã thật trên `feature-product`, hai tệp nguồn ngoài repo (chỉ đọc cấu trúc, đếm dòng, không chép giá trị). Không sửa kế hoạch, không ghi DB, không commit. Báo cáo chỉ có số đếm và tên cột.

Kết luận: **trả lại sửa kế hoạch (5 điểm chặn), sau đó đi tiếp**. Khung (script riêng + `product_import/`, đi qua service, nháp / chờ duyệt, từ điển tiêu đề, báo cáo ngoài repo) đúng hướng. Các điểm chặn nằm ở thay đổi lõi dùng chung, bảo vệ đích ghi, hiệu năng và "không đè sửa tay" của nhánh định mức.

---

## A. CHẶN (sửa kế hoạch trước khi viết mã)

### A1. Lý do của `quiet_audit` (quyết 4, plan.md mục 5; phase-02 mục 2, 5) sai về sự thật; thay đổi lõi này nên bỏ

- Kế hoạch nói nhật ký từng đối tượng "làm lệch hồ sơ cách làm việc của người chạy (Q4 đếm mọi nhật ký)". **Không đúng**: `usage_profile/daily_sources.py:76` (Q4) và `snapshot_sources.py:112-122` đã lọc `AuditLog.actor_kind == ACTOR_KIND_USER`. Script mở ngữ cảnh với `actor_kind = ACTOR_KIND_SCRIPT` thì 35.000 dòng nhật ký KHÔNG vào hồ sơ. Không còn lý do để tắt.
- Hậu quả nếu cứ làm:
  - Mất dấu vết từng đối tượng: mã nào, bản định mức nào, hồ sơ pháp lý nào do lô tạo. `tab_change_log` của ngữ cảnh script chỉ là dòng gộp `{"_aggregated":true,"rows":N}` (`change_tracker._to_row`), không có `row_id` thật, không có trước / sau. Còn lại duy nhất là "1 dòng tổng hợp toàn là số". Báo cáo `da-tao` nằm trên máy người chạy, không nằm trong DB.
  - `--len-hieu-luc` gọi `activate_bom`, một hành vi **duyệt**; `--xoa-lo` gọi `delete_draft`. Cả hai mất dòng `bom_status` từng bản. Không còn bằng chứng "bản nào được lên hiệu lực theo danh sách của ai".
  - Cờ nằm ở lõi `core/audit.py` (`record` đổi kiểu trả về thành `None`, `record_many` trả 0): mọi mã chạy trong ngữ cảnh đó đều câm. Hiện chỉ script nội bộ gọi được `open_context` (không có đường HTTP), nhưng nó là công tắc im lặng cho cả hệ, và `record_many` là hàm CR-821 (`bom/formula_view_log.py`) đang dùng giá trị trả về `count`.
- Cách sửa (KISS, không đụng lõi): **bỏ `quiet_audit`**; để service ghi nhật ký như cũ với `actor_kind = 3`. Muốn gọn thì chấp nhận ~35.000 dòng `tab_audit_log` một lượt đầu (bảng đã có bulk `record_many`, cỡ này nhỏ). Giữ thêm dòng tổng hợp `import` có `doc_code = LO-<id>` là tốt. Nếu chủ dự án vẫn muốn tắt: chỉ cho tắt các hành động tạo / sửa dữ liệu, **không** tắt `bom_status` (lên hiệu lực, xóa nháp), và điều kiện kích hoạt phải là `source == SOURCE_SCRIPT and actor_kind == ACTOR_KIND_SCRIPT` chứ không chỉ một cờ bool. Câu chờ chốt số 3 đổi theo.
- Bài canh hành động `test_bo_ma_hanh_dong_cr358` không bị ảnh hưởng (đã có mã `import` trong `action_catalog.py:87`), nên "chạy lại để chắc" là đủ.

### A2. Đích ghi: mâu thuẫn tên DB dev và cách kiểm đang tin biến môi trường (quyết 9; phase-02 mục 6)

1. Bảng chế độ cho phép ghi dev "tên khớp `DB_NAME`", nhưng dòng dưới lại "luôn từ chối `procurement`". `.env.example:4` và `config.py:9` đặt `DB_NAME=procurement` mặc định; `docker-compose.dev.yml` không đặt `DB_NAME` riêng (đọc `.env.dev`). Nếu DB dev tên `procurement` thì đường ghi dev **không bao giờ chạy được**; nếu khác thì kế hoạch phải ghi tên đó. Cần chốt tên DB dev bằng cách hỏi người vận hành, không đoán.
2. Khuôn P5 chỉ so `--db` với `settings.DB_NAME` (cả hai đều do người chạy gõ / đặt). Kiểm phải lấy từ **kết nối thật**: `engine.url.database` và `SELECT DATABASE()`, `@@hostname` sau khi mở kết nối chỉ đọc, rồi mới cho mở kết nối ghi. Thêm allowlist host cho chế độ `rv_` / `sp_p7_` (`db`, `127.0.0.1`), vì một DB tên `rv_x` trên máy chủ khác vẫn qua kiểm tên.
3. Kiểm `APP_ENV` dạng "cấm khi bằng prod" yếu: môi trường chưa đặt = `""` (`config.py:54`). Với đường dev nên là allowlist (`== "dev"` chính xác, không `.lower()` lỏng); với đường `rv_` chỉ cho khi `APP_ENV in ("", "dev")`.
4. Khuôn P5 chạy bằng `DB_USER=root`. Nên dùng một tài khoản MySQL chỉ có quyền trên `` `rv\_%`.* `` và `` `sp\_p7\_%`.* `` cho chế độ này, không dùng root: nếu bộ bảo vệ hỏng thì root ghi được mọi DB.
5. **Chạy thử "không ghi" chỉ là cam kết trong mã** (đếm `Com_insert` ở M-9, kiểm sau). Đã có khuôn sẵn ở `kiem_san_pham_p5_mysql.read_only_engine()` (`SET SESSION TRANSACTION READ ONLY` + kiểm `@@session.transaction_read_only`). Chế độ chạy thử phải dùng đúng cơ chế này: ghi nhầm là MySQL từ chối (lỗi 1792), kể cả khi trỏ `sp_thu`, `prod_snap`, `procurement`.

### A3. Hiệu năng bậc hai của `change_tracker` khi cả lượt dùng MỘT ngữ cảnh; "nhật ký thay đổi chỉ dòng gộp" không đúng (phase-02 mục 5, 9; ca M-2)

- `open_context` chỉ gọi `flush_changes` khi thoát. Trong lượt dài, `ctx.changes` cộng dồn mọi dòng gộp (mỗi lần commit đóng dấu `committed=True`, dòng gộp mới phải tạo cho commit kế). Với ~70.000 commit (mã ~13.000 x 2, định mức ~4.500 x 4, tính chất, pháp lý) danh sách lên hàng trăm nghìn phần tử.
- `_add_aggregate` duyệt ngược **toàn danh sách** để tìm dòng gộp chưa commit; `_after_commit` và `_detail_count` cũng duyệt cả danh sách; `_drop_uncommitted` dựng lại danh sách ở mỗi rollback. Tổng là O(n^2): ước hàng chục phút CPU thuần, không phải "dưới 15 phút". Ước lượng 15 phút ở phase-02 mục 9 không tính phần này.
- `tab_change_log` cũng không phải "chỉ dòng gộp": sẽ có khoảng một dòng gộp cho mỗi (commit, bảng, thao tác), tức hàng chục nghìn dòng.
- Bị giết giữa chừng (ca K-10): `flush_changes` chưa chạy, **không còn dòng thay đổi nào** (kết hợp A1 thì không còn dấu vết gì).
- Cách sửa, không đụng lõi: trong bộ chạy, sau mỗi 200 đối tượng gọi `flush_changes(ctx)` (hàm công khai, đã dọn `ctx.changes`); hoặc mở `open_context` mới cho từng nhóm 200 đối tượng. Đo ở M-2 thêm: độ dài `ctx.changes` đỉnh, số dòng `tab_change_log` tăng, thời gian CPU của `_add_aggregate`.

### A4. Xử lý lỗi của bộ chạy hở: một dòng bẩn có thể làm chết cả lô (phase-02 mục 5)

Kế hoạch: "409 thử lại 5 lần, 400 ghi L18, không bắt `Exception` chung". Đối chiếu mã thật:
- `product.service.create_product` / `update_product` dùng `db.commit()` trần (không `commit_or_conflict`): đua tạo trùng mã ném `IntegrityError`, không phải `HTTPException`. `ProductCreate` có `Str50`, `Str255`...: mã hay tên quá dài ném **`pydantic.ValidationError`** (nơi bộ chạy dựng schema), cũng không phải `HTTPException`. Cả hai sẽ đi thẳng ra vòng ngoài và đánh dấu cả lô FAILED. Danh sách bắt: `HTTPException`, `ValidationError`, `IntegrityError`, `OperationalError` (1205 hết chờ khóa, 1213 deadlock, thử lại), luôn `db.rollback()` trước khi sang đối tượng kế (service ném từ trong `commit()` để phiên ở trạng thái hỏng).
- **409 bị dùng cho hai việc khác nhau**: "đang có người khác lưu" (`bom_write_guard`, `BUSY_MESSAGE`) và xung đột ràng buộc (`flush_or_conflict` / `commit_or_conflict`: mã đã có, `source_ref` đã có ...). Thử lại 5 lần (0,5 + 1 + 2 + 4 + 8 = 15,5 giây) cho xung đột có tính quyết định là lãng phí: 4.500 bản x 15,5 giây ~ 19 giờ trong trường hợp xấu. Chỉ thử lại khi `exc.detail == BUSY_MESSAGE` (hoặc bắt `LockBusy` ở lớp dưới); xung đột ràng buộc ghi L18 ngay.
- Phải nạp tính chất `ProductCreate` cắt / từ chối chữ dài **trước** khi gọi (đã có L13), dựa độ dài từ `Str*` của schema chứ không viết cứng.
- Đổi trạng thái xấu hơn (tạm ngưng, ngưng) bắt buộc `note` (`status_controller.apply_status_change`, `Cần ghi chú`): bộ chạy phải truyền ghi chú cố định ("Nạp từ nguồn, lô <id>"), nếu không mọi mã ngưng thành L18. Kế hoạch chưa nhắc.

### A5. "Không đè sửa tay" bị hở ở nhánh định mức và ở khoảng hở lập kế hoạch -> ghi (phase-02 mục 4; B9, B10)

- Bản nháp do lô tạo (`import_batch_id > 0`) mà **người đã sửa tay trên màn** vẫn mang `import_batch_id > 0`; lượt sau nguồn khác, bộ chạy `update_header + save_lines` đè lên chỗ người sửa. Không có cột nào đánh dấu "đã bị người đụng". Cách rẻ: coi là đã đụng (L11, không đè) khi `bom.updated_by != người chạy` hoặc `bom.updated_at > thời điểm ghi cuối của lô` (có `ix_tab_bom_updated_at`). Cần một dòng trong bảng nhánh.
- Bản **hiệu lực do người lập** (`import_batch_id = 0`, đã qua bản thay thủ công) mà khác nguồn: bảng nhánh hiện tạo bản thay nháp từ nguồn đè lên công sức người dùng mỗi lượt. Chỉ nên tạo bản thay khi bản hiệu lực là bản của lô; còn lại L11.
- `revise_bom` trả lại **bản thay nháp đang mở** (`created=False`, `lifecycle_service.py:47-50`), có thể là bản do người lập. Kiểm `import_batch_id` của bản trả về TRƯỚC khi `save_lines`; kế hoạch chỉ kiểm lúc lập kế hoạch.
- Khoảng hở thời gian: bộ lập kế hoạch đọc một lần, bộ chạy ghi sau 15 đến 30 phút, trên dev có người dùng. `update_product` đặt thẳng giá trị (không kiểm lại "ô còn trống"); `save_product_values` sẽ ghi đè giá trị người vừa nhập nếu mục đó nằm trong kế hoạch. Sửa: bộ chạy đọc lại đối tượng (đã khóa dòng) và **tính phần chênh ngay lúc ghi** cho từng đối tượng; kế hoạch dùng cho chạy thử và để đếm.
- Dấu vân tay: phía DB tính trên dòng sau khi service chuẩn hóa (`normalize_line`: `unit_id` mặc định = đơn vị tồn của thành phần, `component_code` tự điền), phía nguồn chưa chuẩn hóa -> vân tay lệch vĩnh viễn, B8 đỏ. Dựng vân tay nguồn bằng chính `normalize_line` + mặc định đơn vị, hoặc chỉ so trên bộ trường `VALUE_FIELDS` đã chuẩn hóa hai phía.

---

## B. NÊN SỬA

### B1. Hàm chuẩn hóa khóa: trùng lặp và dùng nhầm hàm (phase-02 mục 2; phase-01 mục 3.1)
- `text_normalize.py` mới trùng `product_supplier_code/normalize.py::normalize_item_code` (đã có bảng đo collation `utf8mb4_unicode_ci`, không gộp `Đ`/`D`). Dùng lại hoặc rút gọn gọi nó (DRY).
- Riêng tên pháp lý: `name_service._check_name_free` so bằng `catalog/name_key.normalize_name_key` (qua `core/text_fold.fold`, gộp **`đ` -> `d`** và bỏ mọi dấu). Hai tên chỉ khác `đ`/`d` sẽ qua bộ lập kế hoạch (không gộp đ) rồi bị service từ chối 400 -> rơi vào L18, không phải L02 như plan.md mục 7 viết. Bộ lập kế hoạch phải dùng **cùng hàm với service** cho từng loại khóa (tên pháp lý: `normalize_name_key`; mã: theo collation bảng). M-7 cần thêm ca chỉ khác dấu / chỉ khác `đ`, NFD với NFC, không chỉ hoa thường, khoảng trắng, U+200B.
- Người đổi tên pháp lý trên màn giữa hai lượt -> lượt sau không tìm thấy tên, tạo tên trùng nghĩa và cả bộ hồ sơ. Gợi ý: khi tạo, truyền `code` suy ra từ băm tên nguồn (`LN-<băm>`) để tra theo mã sống sót qua đổi tên (service nhận `data.code`).

### B2. Khóa hồ sơ pháp lý `source_ref` (quyết 8)
Băm gồm số giấy đăng ký: sửa lỗi gõ số giấy ở sheet -> băm mới -> thêm hồ sơ thứ hai cho cùng tên, hồ sơ cũ nằm lại (nhân đôi). Chèn một dòng cùng tên thì chỉ dòng mới sinh băm mới (tốt). Gợi ý: khi một tên đã có hồ sơ nguồn "cũ" mà dòng này sinh băm chưa có và số hồ sơ của tên bằng số dòng nguồn của tên, báo L11 "có thể là sửa số giấy" thay vì tạo. Ghi rõ trong kế hoạch phần đánh đổi.

### B3. Đối chiếu sau nạp (phase-02 mục 7)
Quy tắc "DB tăng thật khác kế hoạch thêm -> lô FAILED" tự mâu thuẫn với L17 / L18 (việc bị bỏ là chuyện bình thường) và với người dùng song song trên dev (đếm toàn bảng). Đổi thành: kỳ vọng = kế hoạch - (L17 + L18); đếm theo dấu lô (`created_by` người chạy + `created_at >= bắt đầu lô`, riêng định mức theo `import_batch_id`). Chạy thử không mô phỏng được lỗi dịch vụ (vòng lặp, chuỗi cùng ruột, đơn vị khác nhóm, mã ngưng): kế hoạch nên tự dò vòng và luật 16 trên đồ thị nguồn ở bộ lập kế hoạch (rẻ) để dự đoán L18; nói rõ con số B1 là "kế hoạch", không phải kết quả.

### B4. Cổng tái dùng `tab_import_batch` / module 25 (plan.md mục 5 quyết 1; phase-02 mục 2)
Quyết định **không dùng `import_tool` là đúng**: `catalog_import.HEADER_ROW = 1` cố định, một sheet tên cố định (`"San pham"`), đọc `ws.max_row` (không dùng được ở `read_only`), ghi thẳng model qua adapter (không qua khóa định mức, không qua `bom_write_guard`), nuốt lỗi thành câu chung (`_rejection_text`). (Chỉnh nhỏ: `_cap_strings` nằm ở `doc_import.py`, không ở `catalog_import`.) Tái dùng bảng `tab_import_batch` thì hợp lý, nhưng cần sửa:
- `_MODULE_GUARDS[25]` "xem lô cần `product.write`": **không có bước "xem"**. `_guard_module` chỉ gọi với `create`, `revert`, `file`; `list_imports` (`controller.py:128`), `get`, `logs` chỉ kiểm `import.read` (`_guard_view`). Nghĩa là muốn gác xem lô phải thêm bước mới vào ba đường đó; nếu không thì ai có `import.read` thấy lô (tên tệp, số đếm, `error_summary`). Dòng lô chỉ nên chứa số đếm, không tên mã / tên pháp lý.
- Thêm 25 vào nhánh "chưa hỗ trợ hoàn tác" (`service.revert_batch`, dòng ~213) là bắt buộc; thiếu thì rơi xuống nhánh cuối của Khảo sát. Thêm bài: gọi `/revert` và `/commit` trên lô module 25 trả 400.
- `test_san_pham_p6_canh_cr816.py::test_shared_import_export_registries_do_not_list_bom_tables`: **không tệp nào trong `modules/import_tool` được chứa chuỗi `tab_bom` hay `BomLine`**, kể cả trong chú thích. Câu báo "dùng `--xoa-lo`" phải viết không có hai chuỗi đó.
- Nhãn module 25 ở giao diện lọc / `_SUBSYSTEM_MODULES` (không thêm vào `production` thì không lọc được); màn Nhập dữ liệu hiện số trần nếu thiếu nhãn.
- Lô bị giết (K-10) ở trạng thái RUNNING mãi (không có quét lô treo trong `tasks.py`): đầu lượt mới đánh dấu lô RUNNING cũ của module 25 là FAILED. Thêm khóa tên cả lượt `<db>:p7_import` (qua `core/named_lock`) để hai người không chạy trùng.

### B5. Rủi ro xung đột với CR-821
- Không trùng tệp: `git status` cho thấy CR-821 đang sửa `agent_hub/*`, `assistant/*`, `bom/formula_view_log.py`, `formula_view_session/service.py`, `core/config.py`, và `test_san_pham_p6_canh_cr816.py` (thêm `AI_BOM_WHITELIST`); P7 nếu bỏ `quiet_audit` chỉ còn `bom/header_service.py` + `bom/lifecycle_service.py` (tham số `import_batch_id`) và ba tệp `import_tool`. Hai tệp bom của P7 CR-821 không đụng. Nếu giữ `quiet_audit`: `core/audit.py` trúng `record_many` mà CR-821 phụ thuộc (A1).
- P7 sẽ phải thêm vào bài canh P6 nếu `product_import/` truy cập `Bom`: kiểm `test_ai_modules_do_not_reach_bom` (chỉ quét `assistant`, `agent_hub`, `agent_gateway`) không đụng; nhưng `test_no_bulk_delete_on_the_thirteen_audited_tables` quét cả `app/`: `--xoa-lo` phải đi qua `delete_draft` từng bản, cấm `db.query(Bom).filter(...).delete()`. Tệp bài canh đang bị CR-821 sửa dở: P7 không nên sửa nó; nếu bắt buộc, gộp bằng merge sau khi CR-821 vào.
- `header_service.create_bom(..., *, import_batch_id)` và `lifecycle_service.revise_bom` đúng cách (không vào `CREATE_FIELDS`); thêm bài: PATCH / POST có `import_batch_id` trong thân bị 400 ("Cột không nhận").

### B6. Báo cáo lệch: bảo mật (phase-02 mục 10; phase-03 mục 1)
- Cột `gia_tri_nguon` / `gia_tri_db` sẽ chứa nguyên chữ nguồn cho L04, L08, L10, L12, L13. Trong đó **công thức pháp lý** (`active_ingredient`, L13 "công thức dài hơn cột") là công thức sản phẩm. Kế hoạch mới loại dòng ruột (vai 8). Thêm danh sách trường "không in giá trị" (công thức pháp lý, quy cách sản phẩm của dòng ruột, mọi trường nghi là thành phần / hàm lượng) cho mọi loại lệch; chỉ in mã + loại + tên cột.
- Chống chèn công thức: ngoài `= + - @`, còn `\t`, `\r`. Trong openpyxl chuỗi bắt đầu bằng `=` mặc định thành kiểu công thức: phải đặt `cell.data_type = "s"` sau khi gán (hoặc thêm tiền tố `'`). Kiểm bằng bài đọc lại tệp ra (`load_workbook`, không `data_only`) xác nhận kiểu ô.
- Chặn đường báo cáo trong repo: dùng `os.path.realpath` (cả `..`, liên kết mềm) và so với mọi điểm gắn của container (`/app`, `/repo`, `/app/../`), không chỉ chuỗi tiền tố; báo cáo ở `/tmp` của container mất khi tạo lại container: nhắc `docker cp` ra ngay.
- Đọc `.xlsx` không tin cậy: chỉ nhận `.xlsx` (từ chối `.xlsm`, `.xlsb`), `load_workbook(read_only=True, data_only=True, keep_links=False)`, giới hạn kích thước tệp và số dòng trước khi đọc (ca 100.000 dòng đã có). Xác nhận `defusedxml` có trong `requirements.txt` (openpyxl dùng nếu có, chống XXE).
- Mật khẩu DB: chỉ qua `settings`, không in `db_url`; bắt `OperationalError` in `type(exc).__name__` + mã lỗi, không in `str(exc)` của kết nối.

### B7. Không để sót vì dữ liệu thật khác kế hoạch (đối chiếu cấu trúc, hai tệp thật 08/12)
Đã đếm trực tiếp (không ghi giá trị):
| Điểm kiểm | Kế hoạch | Thực tế đếm | Ghi chú |
|---|---|---|---|
| Số sheet | 23 + 10 | 23 + 10 | Khớp |
| `ws.max_row` / `max_column` ở `read_only` | không nhắc | **`None` ở mọi sheet** | Bộ đọc không được dựa chiều; dùng `iter_rows`, hoặc `reset_dimensions()` |
| DM CHAI, DM THÙNG, DM NSX, DANH SÁCH TỔNG | 574 / 329 / 33 / 11.242 | dòng có dữ liệu 577 / 339 / 34 / 11.270 (cả dòng tiêu đề) | Khớp trong sai số tiêu đề |
| DM TÚINHÃN | 5.586 | 5.990 dòng có dữ liệu | Cần đối chiếu: ~400 dòng khác lệch so với "dòng có mã" (dòng thiếu mã?) |
| Bang chi tiet dinh muc 2023 | "khoảng 1.800 mã" | 2.654 dòng có dữ liệu | Nên đếm mã khác nhau trước khi ghi vào kế hoạch |
| DM VTBB | 11 mã | cột đầu có đúng 11 giá trị; **các cột khác có 77 / 118 / 37 / 52 giá trị** | Có thể là danh sách tra cứu (đơn vị, phân loại) hoặc mã; kế hoạch bỏ cả sheet: cần người đọc xác nhận các cột phụ không chứa mã vật tư |
| DM VTBB PB | không nhắc | 453 dòng, 3 cột, một cột có 113 giá trị cùng một chuỗi | Kế hoạch ghi "sheet khác không nạp": thêm vào bảng kiểm kê để người đọc không hỏi |
| Pháp lý: sheet có chữ ký gần giống | chỉ `(TỪ 30.10.25)` | `(ngưng)` trùng 48 tiêu đề, `rev 28.4` 21, `PTrinh` 34, `THUÊ TÊN` 18 (so với 83 của sheet chính) | Quy tắc "hai sheet cùng đủ chữ ký thì phải chọn `--sheet`" sẽ dừng ngay trên tệp thật nếu chữ ký bắt buộc ít. Cần mặc định cho vai `legal_records` (gợi ý theo tên chứa mốc "TỪ 30.10.25") **và** câu hỏi cho Pháp lý: sheet `(ngưng)` có nạp (mã ngừng, vẫn cần hồ sơ?) hay không |
| Số mã loại 4 | P1 ghi "khoảng 11.800 mã hàng loại 4" (phase 02 P1); P7 ghi tiền tố `HH` 5.550; B2 ghi "11.800 dòng" | 11.800 là số dòng nguồn tổng, loại 4 chỉ ~5.550 | Sửa số ở P1 phase 02 và B2/B3 (cùng commit) để người đọc không tưởng 11.800 mã loại 4 |
| Tệp ánh xạ thật `anh_xa.json` | 13 khối | **3 khối** (`brand`, `processor_alias`, `role_by_group`); `processor_alias` 10 khoản so với 33 nơi gia công ở DM NSX | Chạy thật sẽ cho L16 + nhiều L03; thiếu `internal_processors` thì không có nhà máy riêng (B7); thiếu `unit_alias`, `status_text`, `legal_category`. Nên liệt kê khối nào còn thiếu ở biên bản và ai điền (Kinh doanh, Thu mua, Điều phối, Pháp lý như 15.2) |
| Đường dẫn gói nguồn | `du-lieu-that/` | đúng | Khớp |
| Mã tính chất `mau` vs `mau_sac` | bản nháp sai, P2 dùng `mau_sac` | `seed_data.py:34` là `mau_sac` | Đúng |
| Ô ngày hỏng | L09 | openpyxl cảnh báo "ô đánh dấu ngày nhưng số ngoài giới hạn", trả về giá trị lỗi | Bộ đọc xử lý ô lỗi này như L09 / L13, không ném lỗi |

Thứ tự nạp (tính chất trước định mức, quyết 10) hợp lý; không thấy xung đột thứ tự khác. Lưu ý một ràng buộc đã nhớ trong kế hoạch: trạng thái *ngưng* (3) => `is_active = false` => `create_bom` từ chối (SX-13 đã nêu); *tạm ngưng* (2) vẫn hoạt động, khớp SX-13.

### B8. Phạm vi: bước cặp mã (P7-10, `planner_supplier_codes.py`) viết trên sheet chưa thấy (YAGNI)
Sheet "đồng bộ mã với nơi gia công" không có trong gói; từ điển tiêu đề và bộ lập kế hoạch của nó là mã đoán. Kế hoạch đã nói "chỉ chạy khi có tệp" nhưng vẫn tính công (90 dòng + từ điển + bài). Gợi ý: tách thành CR con (P7c) khi tệp tới; P7 chỉ để chỗ gắn (`--buoc` bỏ qua).

### B9. Ước lượng 9,5 ngày và cách chia
Khối lượng thực: ~20 tệp mã (~2.300 dòng) + 8 tệp bài (S) + script (M) với 9 ca + 10 ca kẻ phá + rà dữ liệu thật + sửa thiết kế (D1…D8) + phối hợp CR-821. Từ điển nhiều tầng + neo năm khối + bộ đọc giá trị (kích thước, thể tích Việt) là phần hay trượt. Ước lượng thận trọng 12 đến 14 ngày, nếu giữ A3, A4, A5. Gợi ý chia để có giá trị sớm và không phụ thuộc SX-1:
- P7a: bộ đọc, chạy thử, nơi gia công, thương hiệu, pháp lý, mã, tính chất (B1 đến B4, B7 đến B9, B11 đến B14).
- P7b: định mức (B5, B6, B10), phụ thuộc SX-1 đến SX-6.
- P7c: cặp mã, chờ tệp.

### B10. Nhịp và công bằng khóa `<db>:bom_write`
`GET_LOCK` không FIFO; script lặp liên tục sẽ có thể đói người dùng trên dev (chờ tối đa `BOM_LOCK_WAIT_SECONDS = 10` rồi 409). Thêm `--nghi-ms` (mặc định 20 đến 50 ms giữa hai bản trên dev) và đo ở M-6 với 50 luồng người dùng chứ không chỉ một luồng PUT.

### B11. Đủ bài kiểm (phase-03): chỗ còn thiếu
- B7 chỉ có ở M-2 (không có bài S): thêm bài S cho `is_processor` / `is_internal` theo `processor_alias` + `internal_processors`.
- Thêm: chạy thử là phiên READ ONLY (A2.5); hai lượt chạy song song bị khóa; lô RUNNING treo được dọn; `--len-hieu-luc` với mã không có nháp của lô / có nháp của người lập; lô sau `--xoa-lo` rồi nạp lại; vân tay ổn định sau `normalize_line` (A5); sửa tay một bản nháp của lô rồi nạp lại không đè (A5); mã quá dài / `ValidationError` (A4); `409 BUSY` thử lại nhưng `409 ràng buộc` không thử lại (A4); đo `tab_change_log` và `ctx.changes` (A3).
- Ca kẻ phá K-1 đến K-10 phủ tốt. Thêm: tệp có hai sheet trùng chữ ký (khớp tệp thật), `max_row = None`, ô lỗi ngày (số ngoài giới hạn), công thức lặp trong ô tiêu đề, `.xlsm`.
- SQLite xanh giả đã được nhận biết (ca M); nhắc thêm: so khớp khóa mã / tên phụ thuộc collation bảng, mỗi bảng đo riêng (không giả sử cùng `unicode_ci`).

---

## C. GỢI Ý

1. **Điều kiện trước (ba việc giao diện "trước P7" của P1 phase 02)**: chỉ hai việc có hậu quả thật cho người dùng dev khi nạp ~12.000 mã (ô Hồ sơ `dossier-reference-sources.ts` và màn Tồn kho v1 nạp 2.000 mã để tra tên). Không chặn lập trình, không chặn `rv_`; **chặn lượt ghi dev** (khớp kế hoạch). Ô chọn mã Kho v2 thì chờ K1. Nên làm hai việc nhỏ đó thành commit riêng trước lượt ghi dev hoặc thông báo trước, và sửa số 11.800 (B7).
2. **Câu hỏi cho phòng Sản xuất (13 câu)**: đủ, hơi nhiều. Chỉ SX-1 chặn (và SX-3, SX-5 đổi nghĩa dữ liệu). SX-2, SX-4, SX-7, SX-8, SX-10, SX-11, SX-13 đều có mặc định an toàn, có thể gom một bảng "mặc định, phòng chỉ nêu ngoại lệ". **Thiếu**: (a) sheet pháp lý nào là nguồn, `(ngưng)` có nạp (B7); (b) mục đích / công ty của bản định mức (mặc định nội bộ, công ty trống: ghi rõ để phòng thấy); (c) người ký danh sách lên hiệu lực (SX-9 đã có) kèm quyền bắt buộc: `activate_bom` ở service không kiểm quyền, nên script nên kiểm `--nguoi-chay` có quyền duyệt định mức trước khi lên hiệu lực.
3. **SX-1 chưa có -> bỏ bước định mức**: ổn, và ổn hơn nếu chia P7a/P7b (B9). Cần in rõ ở đầu và cuối báo cáo "định mức chưa nạp: chưa chọn nguồn" và thoát mã khác 0 cho `--ghi` khi người chạy yêu cầu bước 9 mà thiếu nguồn.
4. **Thiếu sheet đồng bộ mã** -> bước cặp mã chưa chạy: kế hoạch có nói (plan.md mục 6, SX-12), nhưng chưa nói hệ quả: K3 (Kho) cần cặp đã duyệt nên chuỗi sau P7 bị chặn; ghi vào phần "Sau".
5. **Mặc định 6 câu chờ chốt**:
   - #1 nháp: hợp lý. #2 chờ duyệt: hợp lý.
   - #3 tắt nhật ký: **đổi** (A1).
   - #4 ai chạy: nên dùng một tài khoản nạp liệu riêng (đứng tên `created_by` của hàng chục nghìn dòng), không dùng tài khoản quản trị cá nhân: dễ truy vết, không lẫn thao tác tay.
   - #5 tệp ánh xạ: hợp lý, nhưng ghi nhận tệp thật mới có 3 khối (B7).
   - #6 mã mới theo cột tình trạng, không dùng *Chờ duyệt*: hợp lý.
6. `--xoa-lo` dùng `delete_draft`: từ chối khi dòng ở nơi khác đang ghim bản (`lock_rows_exist`), một bản lỗi không được dừng cả lượt xóa; in danh sách bản không xóa được.
7. Đặt tên: `product_import/` (module) và `import_tool/product_import_hooks.py` + `scripts/import_product.py` (đã có) gần nghĩa; đổi thành `product_catalog_loader/` hoặc `production_data_loader/` cho khỏi nhầm khi grep (luật đặt tên tên dài rõ nghĩa).

---

## D. Trả lời theo 10 trọng tâm (tóm tắt)

1. Không dùng `import_tool`: đúng (B4); tái dùng `tab_import_batch` OK nhưng thiếu bước gác "xem", bài hoàn tác 400, nhãn, lô treo.
2. Lõi dùng chung: bỏ `quiet_audit` (A1); `import_batch_id` keyword-only OK; sửa `import_tool` cần tránh chuỗi `tab_bom`/`BomLine`; xung đột tệp CR-821: thấp nếu bỏ `quiet_audit` (B5); nhật ký tổng hợp một dòng/lần KHÔNG đủ truy vết cho lên hiệu lực / xóa lô (A1).
3. Idempotency: khóa tự nhiên nhìn chung đúng; hở ở vân tay (A5), tên đổi tay (B1), số giấy (B2), hàm chuẩn hóa (B1).
4. An toàn: A2, B6; cơ chế từ chối hiện tin biến môi trường, cần kiểm trên kết nối thật + chạy thử READ ONLY.
5. Khóa / đồng thời / hiệu năng: A3, A4, B10; ước lượng "dưới 15 phút" chưa có cơ sở; MySQL RR: đóng phiên lập kế hoạch (snapshot mở lâu), bộ chạy dùng phiên / giao dịch mới cho mỗi đối tượng.
6. Đối chiếu dữ liệu thật: B7.
7. Câu hỏi: C2, C3, C4.
8. Ca kiểm: B11; B1 đến B14 phủ gần đủ, thiếu bài S cho B7.
9. Điều kiện trước: C1.
10. Mặc định 6 câu: C5.

**Status:** DONE_WITH_CONCERNS

**Summary:**
1. Hướng đi đúng, đi qua service, nháp / chờ duyệt, từ điển tiêu đề: giữ.
2. Quyết định không dùng `import_tool` đúng; tái dùng `tab_import_batch` cần thêm gác "xem lô" thực sự.
3. `quiet_audit` dựa trên tiền đề sai (Q4 đã loại nhật ký không phải người): bỏ, giữ nhật ký từng đối tượng.
4. Đích ghi: tên DB dev mâu thuẫn với danh sách từ chối `procurement`; kiểm phải dùng kết nối thật; chạy thử phải là phiên READ ONLY.
5. `change_tracker` bậc hai khi cả lượt dùng một ngữ cảnh: phải `flush_changes` định kỳ; ước lượng thời gian chưa tin được.
6. Bộ chạy thiếu bắt `ValidationError` / `IntegrityError` / deadlock; 409 phải tách "bận" với "ràng buộc".
7. "Không đè sửa tay" hở: nháp của lô bị người sửa, bản hiệu lực của người, vân tay chưa chuẩn hóa, khoảng hở kế hoạch -> ghi.
8. Dữ liệu thật: `max_row = None`, nhiều sheet pháp lý trùng chữ ký, tệp ánh xạ thật chỉ 3 trong 13 khối, vài số đếm cần chỉnh.
9. Tách P7a / P7b / P7c; ước lượng thực tế 12 đến 14 ngày.
10. Cho đi tiếp sau khi sửa năm điểm chặn A1 đến A5; chưa nên bắt đầu lập trình khi chưa sửa.

**Concerns/Blockers:**
- A1 đến A5 (xem trên) cần chủ dự án / người giữ CR chốt: A1 (tắt hay giữ nhật ký) và A2.1 (tên DB dev thật là gì).
- Chưa kiểm được: cách `defusedxml` nằm trong `requirements.txt`; tên DB dev; số mã khác nhau thật của sheet định mức 2023 và các cột phụ của DM VTBB (cần người có quyền đọc giá trị xác nhận).

Câu hỏi chưa giải đáp:
1. Tên database của dev (`deverp`) là gì, có khác `procurement` không?
2. Chủ dự án giữ hay bỏ `quiet_audit` sau khi biết Q4 đã loại nhật ký script?
3. Các cột phụ của DM VTBB (77 / 118 giá trị) là danh sách tra cứu hay mã vật tư?
4. Pháp lý có nạp sheet `(ngưng)` không?
