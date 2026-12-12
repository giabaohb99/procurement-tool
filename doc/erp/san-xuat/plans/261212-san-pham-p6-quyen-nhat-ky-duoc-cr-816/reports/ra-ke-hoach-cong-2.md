# Rà độc lập kế hoạch P6 Sản phẩm (duoc-CR-816), cổng 2

Phạm vi: `plan.md`, `phase-01/02/03` đối chiếu mã thật (`change_tracker.py`, `logging_policy.py`, `audit.py`, `system_log/service.py`, `audit/controller.py`, `audit/tasks.py`, `seed.py`, `bom/*`, `product/status_controller.py`, `legal_name/*`, `test_bo_ma_hanh_dong_cr358.py`, các bài P1, P3, P4). Không sửa kế hoạch, không commit, không đo MySQL (chỉ đọc mã).

## CHẶN (phải sửa kế hoạch trước khi lập trình)

### C1. Gom `safe_record` -> `record_safe` làm đỏ `test_bo_ma_hanh_dong_cr358` (mục 8)
- Bài quét `record`/`audit_record` theo TÊN HÀM (`RECORD_FUNCS`), mã ở vị trí 4. `record_safe` không có trong danh sách nên mọi lời gọi `record_safe(...)` vô hình: mất canh mã hằng `"product_supplier_code"`, `"formula_view"`.
- Thân `record_safe` gọi `record(db, ..., action, ...)` với biến -> chỗ động MỚI `core/audit.py::record_safe` chưa khai -> `test_so_cho_truyen_ma_dong_van_dung_nhu_da_khai` đỏ (`added`).
- Dòng sổ `modules/bom/write_guard.py::safe_record` giữ nguyên chỉ khi hàm đó vẫn gọi `record`; nếu thành một dòng gọi `record_safe` thì `removed` đỏ.
- Kế hoạch (phase-01 mục 9, mục 10 "Bài kiểm sửa", plan mục 5) chỉ nói bài này "không đỏ thêm". Sửa: thêm `record_safe` vào `RECORD_FUNCS` (cùng vị trí đối số mã = 4), sổ `DYNAMIC_ACTION_SITES` thêm `modules/core/audit.py::record_safe` (liệt kê `bom_change, bom_status, product_supplier_code, formula_view`), giữ dòng `bom/write_guard.py::safe_record`; ghi bài này vào danh sách bài sửa của phase-01 mục 10.

### C2. Ghép dòng thay đổi bảng con theo `request_id` thiếu lọc cha: lộ lẫn đối tượng (quyết 5, mục 4 phase-01, ca F9)
- Plan: "bảng con giữ hết (lượt gọi đó có dòng hành động của đúng bản ghi này)". Sai khi một request chạm nhiều cha. Có sẵn trong mã: `PUT /api/products/legal-name` (`product_link_service.py:50`) ghi N dòng `product_legal_name` (entity `product`, `commit=False`) trong MỘT request; nhập tính chất / duyệt cặp mã hàng loạt cùng dạng. Lịch sử mã A khi đó kéo theo `tab_attribute_value`, `tab_product_supplier_code` của mã B, C... (dữ liệu mã khác, đã thấy được cho `product.read`, riêng cặp mã còn cổng quyết 4 nhưng bảng khác thì không).
- Dòng bảng chính lọc `row_id = id` đúng; bảng con thì không có khóa cha để lọc (op=2 chỉ có `row_id`, `field`).
- Sửa: quy dòng con về cha bằng (a) op 1/3: `snapshot_json` có sẵn `bom_id` / `product_id` / `legal_record_id` (các cột này KHÔNG bị che: P4 chỉ che 8 cột lượng; kiểm cho từng bảng), (b) op 2: tra `id IN (<id dòng con của cha hiện có>)` bằng một truy vấn theo cha rồi giao; dòng op 2 của dòng đã xóa sau đó không quy được thì bỏ. Thêm ca (S): một request đổi tên pháp lý cho 3 mã, lịch sử mã 1 chỉ thấy dòng của mã 1.
- Thêm trần số dòng thay đổi kéo về mỗi trang (500 ô x 50 dòng hành động = 25.000 dòng) và cờ `truncated` khi chạm trần.

### C3. Đảo bài P1, P3 do tách `legal_status` chưa liệt kê (mục 5, P6-07)
- `test_san_pham_p1_xoa_va_trang_thai_cr809.py`: `_client` chỉ grant `product` (FULL) rồi gửi `legal_status` (các ca dòng 36, 65-68, tham số `("legal_status", 1)`), mong 200. Sau P6 là 403.
- `test_san_pham_p3_kiem_phap_ly_cr812.py:306`: `world.grant("a1","product",...)` rồi `POST /status {"legal_status": 2}` mong 200.
- Cả hai không nằm trong "Bài kiểm sửa" phase-01 mục 10 và không nằm trong lệnh chạy lại phase-03 mục 5 (chỉ có `test_san_pham_p4_*`, `p5_*`). Thêm hai tệp vào danh sách sửa và vào lệnh chạy.
- Quyết 10 kiểm quyền theo trường GỬI LÊN (`not None`), không theo trường ĐỔI. Màn đổi trạng thái v2 (P9) rất dễ gửi cả ba trường (xem nếp "lưu gửi mọi trường" ở trang Cấu hình). Người chỉ có `product.write` gửi lại `legal_status` giữ nguyên sẽ ăn 403 oan. Sửa: kiểm quyền cho các trường THỰC SỰ đổi (sau `apply_status_change` tính `changes`), hoặc nói rõ hợp đồng "chỉ gửi trường đổi" ở `api.md` và test 403 cho trường gửi nguyên giá trị.

### C4. Quy tắc `formula_view` ở quyết 6 tự mâu thuẫn với danh sách "năm đường"
- Quyết 6 viết luật "đường HTTP trả về dòng vai 9, 10 thì ghi", nhưng `serialize_bom_detail` (có `lines`) còn được trả bởi `POST /api/boms` (tạo), `PATCH /{id}`, `PUT /{id}/lines`, `POST /revise` (trả bản vừa chép dòng), `/activate`, `/set-default`, `/retire` (`bom/controller.py`, `lifecycle_controller.py:31`). Bảy đường này không ghi. F10 nghiệm thu "mở, bung, so phiên bản, in, xuất".
- Hoặc (a) chốt miễn có lý do ("người ghi đã có `bom_change` + nhật ký thay đổi") và viết vào quyết 6 + `api.md`, hoặc (b) gắn `log_formula_views` vào hàm dùng chung trả chi tiết. Nên chọn (a) và thêm bài canh "mọi controller gọi `serialize_bom_detail` hoặc `get_product_card` hoặc `explode_bom` hoặc `where_used` đều nằm trong danh sách ghi hoặc danh sách miễn", để thêm đường mới mà quên thì đỏ.

## NÊN SỬA

### S1. Che lúc đọc: ba đường đọc chưa nằm trong kế hoạch hoặc nằm sai chỗ (câu hỏi 1)
Đã dò mọi nơi đọc `tab_change_log`: `system_log/service.py` (`serialize_change`, `build_detail`), `audit/tasks.py` (gói lưu trữ), `capability/cycle_sources.py` (chỉ cột `status`), `anomaly.py`, `machine_cleanup.py` (đếm/xóa). Không có MCP/trợ lý đọc `tab_change_log` (erp_read là danh sách trắng resource; `agent_hub/policy.py` `DATA_DENY_TABLE_PREFIXES` chỉ chặn GHI; câu SELECT của kênh ops quản trị vẫn đọc được mọi bảng, đã có từ trước, nên ghi vào mục "không kiểm soát" của plan). Các lỗ cụ thể:
1. **Danh sách `/api/system-logs`**: `serialize_row` không có khóa `message`, mà là `summary` (= `audit.message` dòng audit đầu) cùng `entity`, `doc_code`. `redact_audit_row(row, gates)` viết cho dict có `message` sẽ không che gì ở danh sách. Phải áp trên đối tượng `AuditLog` trước `serialize_row`, hoặc để hàm nhận cả khóa `summary`. Bài F4 (nhật ký) chỉ kiểm `/api/audit-logs`; thêm ca cho `/api/system-logs` (danh sách và chi tiết).
2. **`build_detail`**: `redact_audit_row` phải chạy cả khi `with_change_log = False` (người có `audit.read` không có `change_log.read` vẫn nhận `audit[]` có message). Phase-01 mục 3.3 đặt chung dòng với nhánh `with_change_log`.
3. **Ô tìm `search` của `/api/audit-logs`** (`AuditLog.message.like`) chạy TRƯỚC khi che: người thiếu quyền gõ `A-001` thấy số dòng đổi, tức dò được mã bên nhà cung cấp. Khi người xem thiếu cổng, loại các hành động bị gác khỏi truy vấn khi có `search`, hoặc không áp `search` lên chúng.
4. **`legal_change`** (entity `legal_name`, `document_service._label` có `doc_no`): P3 che `doc_no` ở nhật ký thay đổi nhưng câu `legal_change` ("Thêm giấy tờ Giấy ... SỐ-GIẢ vào hồ sơ số N") nằm nguyên trong `tab_audit_log`, và `audit/controller._guard` cho mọi người có `audit.read` hoặc `setting.read` đọc (nhánh `is_system_admin`) dù không có `legal_name.read`. Thêm `legal_change` vào `READ_GATED_ACTIONS` (cổng `legal_name.read`) cho nhất quán với đường lịch sử mới.
5. **Dòng đã lưu từ P4 trả `is_masked = True`**: với người CÓ `bom.read`, giao diện P9 sẽ hiện "Không đủ quyền xem", sai. Thêm trường phân biệt (vd `mask_reason`: `no_permission` / `not_stored`) trong `mask_change_row`; sai nghĩa nếu gộp chung.
6. **Đảo quyết định cũ, rủi ro dữ liệu**: (a) mọi dòng op 1/3/2 mới của `tab_bom_line` mang giá trị thật trong `tab_change_log` (và gói lưu trữ R2, đã nhận). Khác với lương HĐLĐ: giá trị che lúc ghi đúng vì không lấy lại được, còn ở đây là chọn để lại giá trị trong kho dài hạn 16 tháng; (b) "Lùi" chỉ đưa lại denylist, không xóa giá trị đã lưu, mà P4 không có đường đọc che nên người có `change_log.read` đọc được ngay. Cần kịch bản lùi kèm lệnh dọn (script UPDATE đặt `before_value/after_value = NULL`, `snapshot_json` che 8 cột cho `table_name IN ('tab_bom','tab_bom_line')` từ ngày deploy), nêu trong mục "Lùi"; (c) bản xóa nháp (`delete_draft`) xóa cứng dòng nhưng giá trị vẫn nằm ở `snapshot_json`: người dùng không còn đường xem, chỉ quản trị. Chấp nhận được nếu ghi rõ.
7. **`print`/`export` chỉ gác `bom.print`, `bom.export`**; chính sách che lại gác `bom.read`. Vai trò có `print` không `read` in ra công thức mà nhật ký lại che giá trị đã in. Gác bằng `bom.read` VÀ `bom.print` (`require` + kiểm thêm trong thân) cho cùng một ranh giới.

### S2. `formula_view`: chi phí và spam (câu hỏi 3)
- `record()` làm `db.flush()` mỗi dòng: 100 dòng = 100 vòng khứ hồi INSERT, mỗi lần `explode` hay mở bản. Dùng `db.add_all` các `AuditLog` dựng sẵn (hoặc một hàm `record_many` trong `core/audit.py`, vẫn gọi `group_of_action`, `bump_audit_count(n)`) rồi một flush, một commit.
- Không chống lặp + giao diện TanStack Query (refetch khi lấy lại tiêu điểm, bung lại khi gõ số lượng) = một người xem một bản sinh hàng chục dòng. Tiền lệ trong mã: `document/file_access_log.py` có đếm và cảnh báo dồn dập. Tối thiểu: giới hạn theo (người, bản, đường) trong cửa sổ 60 giây bằng truy vấn `EXISTS` trên `tab_audit_log` (cùng `request_id` khác nhau) hoặc ghi MỘT dòng cho một lượt bung với danh sách mã trong `message`. Hỏi chủ dự án: thiết kế chốt "không chống lặp (khối lượng nhỏ)" dựa trên người dùng xem tay, chưa tính màn tự gọi lại.
- `usage_profile/daily_sources.py` đọc `AuditLog` theo người: `formula_view` làm phình chỉ số "cách làm việc". Khai nhóm hành động riêng hoặc loại khỏi gom ngày.
- Trần 100: bản thứ 101 trở đi không có dấu vết riêng ("và N bản khác"). Ghi vào `api.md` để P9, B15 không hứa "mọi bản".
- Ghi lỗi: `log_formula_views` bọc `record_safe`/`try` đúng; nhưng khi `commit` trong GET thất bại sau khi `detail` đã dựng, phải `rollback` rồi vẫn trả 200 (ca đã có). Thêm ca lỗi `flush` giữa chừng để chắc phiên còn dùng được cho phần sau của request (`flush_changes`).
- Đọc nội bộ không ghi: hiện chưa có caller ngoài `modules/bom` của `explode_bom`, `pick_boms`, `where_used`, `get_product_card` (đã grep), nên nợ Kho nêu đúng. Thêm bài canh: nhập một trong bốn hàm đó từ ngoài `modules/bom` mà không gọi `log_formula_views` thì đỏ (nợ Kho không rơi thầm).

### S3. Vai trò mẫu `mfg_*` và seed (câu hỏi 2)
- Vị trí khai (sau khối Kho, trước ba vòng cuối) ĐÚNG: các bài `test_lich_lam_viec_bo_ma_va_quyen`, `test_loai_ho_so` bắt mọi vai trò phải có `work_schedule.read`, `dossier_type.read`; vòng `setdefault` cuối tệp cấp cho 4 vai mới. Đã đối chiếu `seed.py` 840-861.
- Seed chỉ thêm vai trò thiếu, không đụng vai trò có sẵn (`seed_standard_roles` dòng 940), `seed_prod.py` đã gọi hàm đó, `force_resync_roles` không đụng `mfg_*`. Với `SEED_FORCE_SYNC=true` vòng `info["perms"]` chạy cho vai đã có: chỉ chèn khóa thiếu, không ghi đè, nên vai `mfg_*` đã sửa tay sẽ được CHÈN LẠI khóa mà quản trị cố ý bỏ (vd bỏ `bom.approve` khỏi khóa-có-dòng thì không, nhưng gỡ cả dòng `legal_name` thì dòng đó mọc lại). Ca (M-S) nên có thêm "bỏ hẳn một dòng quyền rồi bật FORCE_SYNC".
- `Role` insert rồi `commit`, mới thêm `Permission` (dòng 933-954): sập giữa hai commit để lại vai trò không quyền, bản chạy sau coi là "đã có" và không bao giờ nạp quyền. Đã tồn tại từ trước nhưng P6 thêm 4 vai lên prod: nên gộp thành một commit hoặc sửa nhánh `not is_new` khi vai chưa có dòng quyền nào.
- Không có bài/ca kiểm `ROLE_DESCRIPTIONS` có đủ 4 mã (các bài tương tự đã có: `test_vai_tro_*`). Thêm vào `test_san_pham_p6_vai_tro_mau_cr816.py` (đã dự kiến: giữ).
- Ma trận: `mfg_bom_viewer` có `bom.export` (cho Giá vốn, Kế toán, Lab) nghĩa là xuất toàn bộ công thức ra Excel; hỏi lại chủ dự án (kế hoạch ghi R P E trong bảng nhưng mô tả "Xem định mức"). `mfg_legal` có `bom.read`: đã nêu ở câu chờ chốt 3.
- Admin: `ensure_admin_role` cấp mọi khóa, không đổi. Quản lý thu mua: `_PUR_MANAGER_PERMS` loại `_SYS_ENTITIES` (có `bom`, `legal_name`) nên không nhận; P6 không thêm khóa nên không đổi. Đúng.
- Bài canh P3, P4 đảo (`not any(... key != "admin")`): viết lại thành tập `{"admin","mfg_manager","mfg_bom_editor","mfg_legal","mfg_bom_viewer"}` chính xác (`==`), không `issubset`, để vai thứ năm mọc ra là đỏ. Bài `test_pham_vi_thu_mua.py:860` quét phạm vi: bốn khóa PUBLIC nên không dính.

### S4. Nơi được phép (câu hỏi 4)
- Chọn đúng: `bom.read` hoặc `legal_name.read` (tệp 02 B03, B12). Đã xác nhận `supplier` nằm trong `_CATALOG_READ` (seed.py:180) nên thêm `supplier.read` sẽ mở cho mọi vai trò có catalog. Tệp 01 mục 9 (dòng ô chọn) và 15.1 điểm 12 ghi `supplier.read` cho DANH SÁCH nơi được phép: sửa cả hai chỗ cùng commit như kế hoạch nêu; thêm điểm 5 ở tệp 02 dòng 334 ("đã tự quyết gác bằng quyền định mức hoặc quyền nhà cung cấp") vào danh sách sửa của mục 12 phase-01 (hiện chỉ nhắc B03, B12, B15).
- Tên nơi gia công: `is_processor` + tên đã nằm trong `/api/suppliers` cho mọi người có `supplier.read`, nên `/api/processors/options` không lộ thêm. Dữ liệu nhạy là ma trận B12 (số hồ sơ, hạn): đúng đã gác.
- `allowed_processors` trên thẻ: `legal_name.read` mà thiếu `bom.read` vẫn lấy được tên nơi gia công + số hồ sơ + hạn, đúng ý. Nhưng `check_product_legal` của thẻ đã trả câu cảnh báo có số giấy cho mọi `product.read` khi `detail=False`? Kiểm lại `_assemble` dòng 91-105: phần `warning` dùng `_doc_phrase` (có `doc_no`). Đó là việc của P4, ngoài phạm vi, nhưng nên ghi vào "nợ ngoài phạm vi" của P6 để không bị cho là đã đóng ở F4.

### S5. Đường lịch sử (câu hỏi 6)
- Hai truy vấn cố định là đúng hướng; `tab_audit_log` chỉ có chỉ mục đơn `entity_id`, `entity`, `request_id`, `created_at` (không có `(entity, entity_id, id)`). `WHERE entity=? AND entity_id=? AND id<? ORDER BY id DESC LIMIT 51` có thể bị MySQL chọn quét ngược khóa chính khi `entity_id` hiếm; ca (M-D) 4 phải kiểm `EXPLAIN` bằng dữ liệu có phân bố giống thật (`formula_view` chiếm đa số dòng của một bản phổ biến), và dự phòng: thêm `FORCE INDEX`/chỉ mục hợp `(entity, entity_id, id)` bằng migration (hiện ghi "không migration": chấp nhận đổi nếu đo thấy).
- Trang chủ yếu toàn `formula_view` ở bản được xem nhiều: phân trang theo `id` vẫn đúng, nhưng B15 "thấy thay đổi" bị loãng. Thêm tham số `actions` (lọc `formula_view` ra hoặc chỉ lấy nó) hoặc nêu cho P9.
- `get_scoped` với entity PUBLIC trả `db.get` (không quyền theo dòng), nên 404 chỉ xảy ra khi không có thật; mã/bản đã xóa cứng (nháp bị xóa, mã bị xóa) mất lối vào lịch sử dù dòng `delete` còn ở nhật ký tổng. Ghi vào `api.md`.
- BB-4: controller mới gọi `get_scoped` thật (như kế hoạch) thì không cần miễn trừ; `allowed_processor` khai miễn trừ trong `test_pham_vi_luat_bat_bien.py` cần lý do thật, kiểm cấu trúc của bài đó trước khi viết (nó đếm chuỗi theo TỆP).
- `request_id` NULL (việc nền, script có `actor_kind=3` gộp): dòng hành động có nhưng không ghi được con; ghi giới hạn (đã có) và thêm ca.

### S6. Bài kiểm thiếu so với F3-F10, F12 (câu hỏi 8)
- F3: thiếu ca `/api/system-logs` (danh sách `summary`, chi tiết), ca `search` dò, ca người có `audit.read` không `change_log.read`, ca người `setting.read` đọc `entity=bom` và `entity=legal_name` (nhánh `is_system_admin`).
- F4: ca "cặp mã" chỉ kiểm U0; thêm UC (có `audit.read`) và ca lịch sử mã qua `object=product` với người có `bom.read` không `supplier.read` (cổng "một trong hai").
- F7: "13 bảng" thiếu kiểm thực sự qua `TestClient` cho bảng ghi qua đường nhập/ script (bộ theo dõi gộp ở `ACTOR_KIND_SCRIPT`): ghi rõ ngoài phạm vi.
- F9 thiếu ca nhiều đối tượng trong một request (C2), ca lập bản thay đã nêu OK.
- F10: thêm ca đường trả `lines` mà không ghi (C4) và ca `viewer` bị che cũng để lại dấu `formula_view`.
- SQLite xanh giả: (a) JSON `snapshot_json` đọc/ghi và `request_id` BINARY(16) khác kiểu; chỉ ca (M-D) mới chứng minh, nhưng (M-D) hiện chỉ đo thời gian, thêm 1 ca đối chiếu kết quả F3 trên MySQL (đã có ca 5, giữ); (b) `ORDER BY id DESC LIMIT` và chỉ mục (S5); (c) khóa tên, `lock_row` không ảnh hưởng P6.
- Ca "AI không đọc định mức" quét `import`: lỗ trống là SQL tự do của kênh ops (SELECT mọi bảng) và `agent_hub`; ghi rõ ngoài phạm vi, đừng khẳng định "F3 công cụ AI đạt" quá mức.

### S7. Thứ tự đường (câu hỏi 10)
- `GET /api/legal-names/export` PHẢI khai trước `GET /{name_id}` trong `legal_name/controller.py` (hiện `/{name_id}` ở dòng 50 kiểu `int` -> 422). Kế hoạch đã nêu và có ca. Thêm: ca đường `PATCH/DELETE /api/legal-names/export` vẫn 405/422 không trúng nhầm; và `GET /api/boms/{id}/print|export` hai đoạn nên không đụng `/{bom_id}`, nhưng router in/xuất là router mới: kiểm thứ tự nạp với `bom_router` trong `main.py` (không bắt buộc, chỉ để chắc).

## GỢI Ý

1. Tên hành động `formula_view` chưa có nhóm: khai ở khối `_VIEW` (nhóm XEM), cùng nhóm `view_file`; đảm bảo bài `test_moi_ma_deu_co_nhan` đủ.
2. `READ_GATED_*` nên sinh bài canh "mọi bảng có `READ_GATED_COLUMNS` thì KHÔNG nằm trong `_table_field_denylist`" (đã có), thêm chiều ngược: cột trong `READ_GATED_COLUMNS` phải thuộc model (đã có).
3. `viewer_gates` nên nhận danh sách cặp quyền cần kiểm thay vì cố định ba bảng, để P7, P9 thêm bảng gác chỉ cần khai một dòng.
4. Dữ liệu thật (câu hỏi 9): kế hoạch dùng mã giả số 9, đúng. Chỗ cần siết: ca (M-S) chép `tab_role`, `tab_permission` từ `prod_snap` vào `sp_p6_*` là dữ liệu cấu hình thật (tên vai trò do người dùng đặt có thể chứa tên người/phòng). Không in tên vai trò vào báo cáo; chỉ in số lượng và mã `mfg_%`; xóa database tạm sau khi chạy (ghi vào phase-03 mục 4 một bước "DROP DATABASE sp_p6_*"). `rv_*` cũng cần dọn.
5. Tài liệu: `phase-01` mục 12 thêm tệp 02 dòng 334 và 15.1 điểm 12, 27 (đã có), cùng bảng "Khác với cách làm hiện tại" nên nêu rõ người thiếu `change_log.read` vẫn thấy câu hành động đã che (khác hôm nay).
6. Ước lượng 7,5 ngày thấp nếu làm C2 (quy dòng con về cha) và S1-S2; đề nghị 9-10 ngày.

## Kết luận từng câu hỏi (tóm tắt)
1. Che lúc đọc: kế hoạch bỏ sót danh sách `system-logs` (`summary`), nhánh `with_change_log=False`, ô `search`, `legal_change`; đảo quyết định để lại giá trị thật dài hạn và không có script dọn khi lùi.
2. Seed: không ghi đè, không gán ai; rủi ro nhỏ ở hai-commit vai/quyền và FORCE_SYNC chèn lại dòng đã bỏ; vị trí khai đúng; nhớ đảo bài P3, P4 thành so sánh bằng.
3. `formula_view`: thiếu bảy đường trả `lines`; 100 INSERT/flush mỗi lượt, không chống lặp, ảnh hưởng chỉ số cách làm việc.
4. Nơi được phép: chọn `bom|legal_name` đúng; sửa thêm tệp 02 dòng 334.
5. `legal_status`: phá ba tệp bài cũ + kiểm theo trường gửi.
6. `/api/product-history`: ghép theo `request_id` lộ lẫn đối tượng; cần quy con về cha.
7. `record_safe`: làm đỏ bài canh cr358 (chặn).
8. Ca kiểm: thiếu như S6.
9. Dữ liệu thật: ổn, siết bước dọn database tạm.
10. Thứ tự đường: đúng, đã có ca.

**Status:** DONE_WITH_CONCERNS
**Summary:**
1. Hướng chung đúng: không migration, không khóa mới, che lúc đọc theo `bom.read`, vai `mfg_*` khai đúng chỗ trong `seed.py`.
2. Chặn C1: `record_safe` làm đỏ `test_bo_ma_hanh_dong_cr358` (RECORD_FUNCS + sổ chỗ động), kế hoạch chưa liệt kê.
3. Chặn C2: lịch sử ghép dòng con theo `request_id` lộ dữ liệu mã/bản khác khi một request chạm nhiều đối tượng (`PUT /api/products/legal-name`).
4. Chặn C3: tách `legal_status` làm đỏ test P1 và `test_san_pham_p3_kiem_phap_ly_cr812.py:306` chưa có trong danh sách sửa; kiểm theo trường gửi dễ 403 oan.
5. Chặn C4: luật `formula_view` nói mọi đường trả dòng nhưng bỏ bảy đường `serialize_bom_detail` khác.
6. Nên sửa: che danh sách `/api/system-logs` (khóa `summary`), nhánh thiếu `change_log.read`, ô `search`, `legal_change` lộ số giấy, trường phân biệt "không lưu" và "không quyền".
7. Nên sửa: 100 flush mỗi lượt, không chống lặp, kịch bản lùi cần script dọn giá trị đã lưu.
8. Vị trí vai trò, quản lý thu mua, admin, `seed_prod` không phải sửa; nơi được phép chọn `bom|legal_name` đúng.
9. Trả lại kế hoạch sửa C1-C4 (khoảng nửa ngày) rồi cho đi tiếp; ước lượng nên là 9-10 ngày.
10. Không phát hiện vấn đề với thứ tự đường `/legal-names/export` và việc dùng dữ liệu giả.
**Concerns/Blockers:** C1-C4 nêu trên; câu hỏi cho chủ dự án: có chấp nhận không chống lặp `formula_view` khi giao diện tự gọi lại; `mfg_bom_viewer` có `bom.export` không; có chấp nhận giá trị công thức nằm ở `tab_change_log` và gói lưu trữ R2 không.
