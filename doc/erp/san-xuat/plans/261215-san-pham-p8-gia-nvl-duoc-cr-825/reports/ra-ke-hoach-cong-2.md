# Rà độc lập kế hoạch P8 (duoc-CR-825) cổng 2

Ngày 15/12/2026. Người rà: code-reviewer (độc lập). Chỉ đọc mã và kế hoạch; không sửa kế hoạch, không commit.
Đã đọc: plan.md, phase-01/02/03, tệp 01 mục 6.6, 11.2, 15.3; mã `packaging_cost/` (bom_parts_service, history_product_pairs, history_controller, cost_service, impact_service, price_list_service, last_prices_service, history_service), `bom/pick.py`, `bom/model.py`, `bom/explode.py`, `core/bom_codes.py`, `core/app_settings.py`, `setting/service.py`, `assistant/tools/packaging_cost_tool.py`, các bài canh P6 và CR-821, bộ dựng `so_gia_factory_cr784.py`.

## 0. Kết quả tự grep: có đúng SÁU hàm đọc

Đúng sáu, không có nơi thứ bảy. Đã grep `PackagingBom`, `PackagingBomPart`, `tab_packaging_bom`, `packaging-boms` trong `backend/app`, `backend/scripts`, `frontend`, `frontend-v2`:

- Đọc để tính: `load_bom_rows`, `usage_by_code`, `component_codes_query` (bom_parts_service); `build_bom_pairs`, `count_bom_products` (history_product_pairs); thân `GET /fg-options` (history_controller dòng 90, `db.query(PackagingBom...)`).
- Nơi gọi hết đi qua sáu hàm: impact_service, product_overview_service, price_list_service, last_prices_service, history_service, `packaging_cost_tool` (ba chỗ: `_search_codes`, `_usage`, `_costs_of_products`).
- Còn lại là GHI hoặc màn cũ: bom_controller (CRUD), bom_import (đọc `existing` để upsert), batch_purge_service, `column_property` ở model.py (chỉ CRUD). Không có SQL thô, không có MCP/báo cáo/script nào đọc bảng cũ. `import_tool` chỉ ghi nhãn module.
- Giao diện: chỉ màn CRUD Định mức bao bì (hai giao diện) và ô chọn `fg-options`.

Kết luận mục 0: kế hoạch đúng về phạm vi sáu hàm.

## 1. CHẶN (sửa kế hoạch trước khi code, chi phí khoảng nửa ngày chữ)

### C1. Vai 1 (chai) do khách/nơi gia công lo làm chi phí cả sản phẩm thành rỗng

Plan phase 01 mục 2 và Q2: dòng khách/nơi gia công lo "bỏ khỏi chi phí và tập mã; không báo thiếu mã". Phase 02 mục 4 chỉ sửa `_product_warnings` cho cảnh báo 2 (nắp/nhãn). Nhưng `compute_product_cost.total_raw` trả `None` khi `bottle_part` không có giá, và `_product_warnings` luôn thêm `MISSING_BOTTLE_PRICE` cho vai 1. Hậu quả khi bật: mọi mã gia công mà khách lo chai (rất điển hình với nơi gia công) mất toàn bộ chi phí / chai / thùng, trend `NO_PRICE`, và rơi khỏi mọi số KPI. Q2 mặc định lại chốt đúng hướng này.
Sửa: ghi quy tắc cho vai 1 trong `outsourced_roles`: cộng 0 vào tổng (không `None`), không báo cảnh báo 1; thêm T-05 cho ca "vai 1 khách lo" (kể cả khách lo cả năm vai). Quyết thêm: sản phẩm mà MỌI vai 1 đến 5 do bên khác lo có hiện trong Tổng hợp không (khuyến nghị không, vì chi phí bằng 0 là số giả).

### C2. Quyền tên pháp lý: `legal_name.read` (chỉ admin có sẵn) bị lách

Plan lấy tên pháp lý từ `tab_legal_name.name` qua `legal_name_id`. `core/permissions.py` dòng 219 đến 221 và `scoping.py` dòng 394 đến 397: pháp lý sản phẩm gác bằng QUYỀN `legal_name.read`, cố ý không gác bằng `product`. `product_row` (Tác động, Tổng hợp, công cụ trợ lý) và Excel (`export_columns` cột "Tên pháp lý") đều trả `legal_name`. Hôm nay đó là cột chữ trong bảng cũ. Sau khi bật, người chỉ có quyền Giá NVL đọc được dữ liệu của miền bị gác. Phase 02 mục 6 và Q6 không nhắc `legal_name`.
Sửa: (a) chỉ dùng cột chữ `tab_product.legal_name` (cùng loại dữ liệu bảng cũ đang cho xem), hoặc (b) che `legal_name` thành rỗng khi người gọi thiếu `legal_name.read` (cần truyền cờ xuống `load_bom_rows`, hoặc che ở `product_row`). Ghi vào Q6 và thêm bài T-07.

Liên quan, cần nói thẳng trong Q6: `bom.read` cũng chỉ admin có sẵn (permissions.py dòng 225). Việc Giá NVL đọc vai 1 đến 5 không cần `bom.read` là một quyết định chính sách (đúng hướng CR-792, ít rủi ro vì chỉ vai 1 đến 5, không `formula_view`), nhưng phải ghi là "chủ dự án duyệt", không chỉ là mặc định Q6.

### C3. Thiếu định nghĩa "một dòng mỗi vai" ở tầng SQL: sáu hàm có thể lệch nhau

Phase 01 mục 4 chọn dòng thấp nhất `line_no` trong Python cho `load_bom_rows`, và nói "cả sáu hàm cùng giữ một mã mỗi vai". Nhưng `pick_sql` chỉ có `chosen_internal_boms()` (cấp bản). Bốn hàm trả truy vấn SQL (`usage_by_code`, `component_codes_query`, `build_bom_pairs`, `count_bom_products`) cần thêm một truy vấn con cấp dòng (`ROW_NUMBER() OVER (PARTITION BY bom_id, line_role ORDER BY line_no, id)`). Kế hoạch không có nó; phase 02 mục 3 dòng 3 ghi "select(BomLine.component_code) cùng điều kiện" mà thiếu điều kiện chọn dòng đầu. Nếu làm quên, `usage_by_code` đếm mã nằm ở dòng thứ hai mà `load_bom_rows` bỏ: số "sản phẩm dùng" lệch số dòng sản phẩm bị ảnh hưởng, Lịch sử theo sản phẩm hiện mã không có trong chi phí.
Sửa: thêm vào phase 01 `chosen_packaging_lines()` (truy vấn con dùng chung, một nơi), và ghi THỨ TỰ: lọc đủ điều kiện trước (vai 1 đến 5, `supplied_by IN (0,1)`, `component_id IS NOT NULL`, mã không rỗng) rồi mới lấy dòng đầu. Cần nói rõ ca vai có dòng 1 do khách lo, dòng 2 bên mình lo: lấy dòng 2 hay coi vai đó là do khách lo? Khuyến nghị: lấy dòng đầu TRƯỚC khi lọc bên lo (vai do khách lo thì cả vai bỏ), vì dòng 2 chỉ là dòng bổ sung. Đưa cùng một hàm cho Python reader và SQL, thêm bài so khớp sáu hàm.

### C4. Hệ số `Q0` không có hành vi khi đổi đơn vị thất bại

Phase 01 mục 2: `Q0 = base_qty` đổi sang đơn vị tồn của mã được làm ra qua `factor_to_base`. Không nói gì khi: mã chưa có `stock_unit_id`; `base_unit` và đơn vị tồn khác nhóm (ví dụ cơ sở ML, đơn vị tồn "chai", đếm); `factor_to_base` rỗng hoặc 0. `quantity_math.convert` đã trả `unit_category_mismatch`/`unit_no_factor` cho các ca đó (và cả Chai↔Cái cùng nhóm đếm cũng ra mismatch vì chỉ nhóm vật lý mới đổi). Rơi về hệ số 1 hay `Q0 = base_qty` thô đều âm thầm sai tiền (chênh x1000 ở ca 1000 ml).
Sửa: ghi tường minh: không đổi được thì BỎ dòng (hoặc cả mã) khỏi chi phí và hiện cảnh báo cấp mã lên màn, không phải chỉ biên bản. Khuyến nghị tái dùng `quantity_math.convert`, không viết lại phép đổi. Thêm ca vào T-03. Cùng vấn đề cho đơn vị dòng khác đơn vị tồn của thành phần (xem N-3).

## 2. NÊN SỬA

N-1. Bộ chọn SQL không đẩy bộ lọc mã xuống truy vấn con. `chosen_internal_boms()` không tham số; `fg_codes` (công cụ trợ lý `_costs_of_products`, bộ lọc Lịch sử) lọc ở ngoài `ROW_NUMBER` trên `product_code`, không phải cột phân vùng `product_id`. MySQL sẽ vật chất hóa cả `tab_bom` mỗi lần. Cho nhận `product_codes` và lọc trong WHERE bên trong. Cùng ý cho `uses_codes`.

N-2. Chỉ mục: không cần migration. `ix_tab_bom_line_component (component_id, line_role, bom_id)` đã có; đổi lọc `component_code IN (...)` thành lọc theo `component_id` (tra `tab_product.code` rồi lấy id, `tab_product.code` unique) thì dùng được chỉ mục, tránh quét. Cũng nên đọc mã bằng JOIN `tab_product.code` thay bản chép `component_code` / `tab_bom.product_code` (có bài `test_doi_ten_fg_cr784` chứng tỏ cụm này đã gặp việc đổi mã; bản chép có thể cũ).

N-3. Đơn vị dòng khác đơn vị tồn của thành phần: kế hoạch "vẫn dùng qty, liệt kê ở đối chiếu". Khi bật, màn tính vẫn ra số sai không dấu hiệu. Dùng `convert` như explode (bước 5), không đổi được thì cảnh báo cấp mã lên màn (cảnh báo mới ngoài mã 8, hoặc gộp). Tối thiểu: cho phép ngoại lệ chỉ khi `unit_id` rỗng hoặc trùng đơn vị tồn.

N-4. Bài kiểm, danh sách tám tệp thiếu năm tệp đường đọc. Còn có: `test_bang_gia_tim_moi_ma_cr791.py` (Bảng giá VTBB, số sản phẩm dùng), `test_quyen_rieng_gia_nguyen_lieu_cr800.py` (nhóm NL), `test_loc_nang_cao_tac_dong_cr784.py` (Tác động + Tổng hợp), `test_the_tang_nhieu_nhat_bao_bi_cr784.py` (thẻ KPI), `test_lich_su_bieu_do_theo_thanh_phan_cr784.py` (lịch sử). Cũng `test_dinh_muc_bao_bi_thanh_phan_cr784.py` dựng `BomRow` trực tiếp. Ghi "tám" thành tập chọn theo cách grep `build_bom` mà không phải ghi (như tôi đã làm), và đưa năm tệp trên vào. Thêm bài so thẳng từng hàm (không chỉ `load_bom_rows` ở T-02): `usage_by_code`, tập `component_codes_query`, tập cặp `build_bom_pairs`, `count_bom_products`, `list_bom_products`, trên dữ liệu có vai nhiều dòng, khách lo, hệ số khác 1 (không dùng bộ song sinh "quá giống").

N-5. T-01 chỉ chạy SQLite. Điểm nguy hơn là MySQL (vật chất hóa, đẩy điều kiện). SQLite có `ROW_NUMBER` từ 3.25 và ràng buộc `uq_tab_bom_default` qua cột sinh, nên NULL/collation không làm lệch ở đây (CASE đã loại thứ tự NULL); xanh giả nằm ở hiệu năng và kế hoạch chạy. Dùng khuôn `test_cong_cu_san_pham_cr821_mysql.py` (bài MySQL sẵn có) để chạy T-01 trên MySQL thật ở bản sao dev.

N-6. Bộ dựng song sinh: móc `after_flush` để gọi `mirror_packaging_boms` (phase 03 mục 1). Trong `after_flush` thêm đối tượng mới vào phiên là mảnh mỏng (đẩy lần nữa kéo sự kiện lại, đổi/xóa phần không đồng bộ). Cách bền hơn: fixture `chung` thay `is_shared_bom_source` bằng hàm bọc "dựng lại toàn bộ bảng chung từ bảng cũ (xóa, dựng lại), rồi trả True", chạy ngay trước mỗi lần đọc. Mirror phải: tạo `tab_product` cho MỌI mã bộ phận (kể cả mã không có trong danh mục, vì dòng `component_id` rỗng bị bỏ), đặt `item_group` đúng để bài NL (cr800) còn nghĩa, xử lý xóa theo lô và sửa.

N-7. Công tắc đọc nhiều lần trong một yêu cầu. Bộ nhớ đệm 30 giây mỗi tiến trình, `start.prod.sh` chạy `--workers 2`: trong 30 giây hai worker thấy khác nhau (kế hoạch đã chấp nhận), nhưng còn trường hợp ba hàm đọc trong MỘT phản hồi (Lịch sử chế độ sản phẩm gọi `build_bom_pairs`, `count_bom_products`, `component_codes_query`) cắt đúng ranh giới đệm và trộn hai nguồn. Đọc một lần mỗi yêu cầu (lưu `db.info["packaging_bom_shared"]` ở hàm công tắc, nhận `db`; `build_bom_pairs` hiện không có `db`, nên chấp nhận chữ ký thêm tham số có mặc định hoặc đọc qua contextvar). Hoặc ghi trong plan là chấp nhận có điều kiện. Ngoài ra kiểm khóa có nằm trong `erp.settings_snapshot()` của dịch vụ AI nếu công cụ trợ lý chạy ngoài API chính.

N-8. Điều kiện "phải đủ phủ" chỉ là thủ tục. Bật công tắc không có gì chặn khi còn mã bảng cũ chưa có bản chung. Hậu quả không phải "mất giá" mà là Tác động giá, Tổng hợp, Lịch sử theo sản phẩm lặng lẽ báo ít sản phẩm bị ảnh hưởng hơn thật. Gợi ý rẻ: `GET /bom-source` trả thêm `uncovered` (số mã còn ở bảng cũ mà chưa có bản chung được chọn, đếm bằng `fg_key` ở Python, một truy vấn mỗi bên) và dải báo hiện khi lớn hơn 0 trên năm màn tính, không chỉ trên màn cũ. Cũng nên để đường lưu cấu hình từ chối bật khi `uncovered > 0` trừ khi có cờ rõ (quản trị chủ động). Đường lưu cấu hình đã ghi nhật ký (`setting/service._write_audit`, đã kiểm: có trước và sau), phần "kiểm lại khi làm" của kế hoạch xong.

N-9. Chênh lệch ngữ nghĩa bảng cũ và mới mà kế hoạch tuyên bố "trùng từng số": bảng cũ `load_bom_rows` dùng nối trái (có đầu phiếu không có thành phần vẫn ra một dòng), `count_bom_products` và `fg-options` đếm/liệt kê cả đầu phiếu rỗng; bản mới chỉ thấy mã có ít nhất một dòng vai 1 đến 5. Ghi rõ là đổi có chủ ý, thêm loại lệch "định mức cũ rỗng thành phần" vào B14, và T-02 dùng ca có đầu phiếu rỗng.

N-10. Hao hụt: loại lệch của B14 (phase 01 mục 5) liệt kê chín loại nhưng không có "dòng vai 1 đến 5 có `loss_pct` lớn hơn 0". Thiết kế 11.2 chủ ý bỏ hao hụt, nhưng nếu P7b nạp hao hụt cho bao bì thì giá mới sẽ thấp hơn định mức thật mà không ai thấy. Thêm loại lệch này (chỉ liệt kê, không đổi quy tắc).

N-11. Sai thực tế trong kế hoạch: phase 01 mục 1 và phase 02 mục 7 nói `compute_product_cost` có `lru_cache` theo danh tính `BomRow`. Mã không có: `cost_service.py` chỉ cache `fold_text`. Sửa chữ, bỏ lập luận "ba trường mới không đổi cách băm". (Không phải rủi ro; chỉ sai sự thật làm người đọc sau tin có cache.)

N-12. Giao diện v2: kế hoạch ghi "chỗ cắm sẵn có của cấu hình packaging-bom-crud.tsx". `shared/crud/types.ts` chỉ có `renderToolbarExtra` (đang gắn nút nhập Excel), không có chỗ dải báo trên bảng. Nếu dải báo cần ở đầu trang thì phải sửa `shared/crud` (đang bị CR-824 giữ). Quyết: nhúng thông báo nhỏ vào `renderToolbarExtra` hoặc hoãn chờ 824. Ghi trong plan để khỏi đứng giữa chừng.

N-13. Chạy bóng và bật: giữa bước 3 và bước 7 bảng cũ vẫn có người sửa (kế hoạch thừa nhận "hai nguồn song song"). Script cần chạy lại ngay trước khi đổi công tắc và in `MAX(updated_at)` hai bảng cũ để thấy có bị sửa sau lần đối chiếu cuối.

## 3. GỢI Ý

- (1) Ánh xạ: vai 1 đến 5 trực tiếp đúng (`PACKAGING_ROLES` trùng `PackagingRole`; bài canh có sẵn). Hệ số `qty/C`, `qty × C/Q0`, `qty × C/B` đúng đại số so với `compute_product_cost` (vai 4, 5 chia `carton_qty`). Nên tính theo thứ tự "nhân trước chia sau" bằng `Decimal` và giữ tử/mẫu riêng (khuôn `quantity_math`), tránh nhiễu `1/24 × 24`. Cũng nên lưu hệ số để hiển thị `factor` mà không cộng dồn làm tròn.
- (2) Tương đương với `pick_boms`: đã kiểm bằng đọc. Ở `exact` với nơi làm trống chỉ nhận `processor_id IS NULL`, rơi sang `card` lấy `(version_no, id)` đầu; `uq_tab_bom_default` đảm bảo tối đa một bản mặc định mỗi bộ (processor/company qua COALESCE), nên `ORDER BY CASE processor_id IS NULL, version_no, id` đúng cả ba nhánh. Không có ghim (pins) trong cụm Giá NVL nên bỏ ghim hợp lý. `valid_from/valid_to` pick cũng bỏ qua, khớp. Rủi ro lệch dài hạn là việc `select_bom` đổi: T-01 giữ được, nên canh bằng một bài thứ hai quét AST? Không cần; T-01 chạy mọi lần là đủ.
- (3) Không lùi về bảng cũ khi thiếu bản mới: quyết định ĐÚNG (hai nguồn trộn trong một phép tính làm đối chiếu và `build_bom_pairs` vô nghĩa, khóa hai bảng khác nhau), miễn có N-8.
- (5) Canh P6 và CR-821 không đỏ nếu làm đúng: `test_files_outside_bom_that_import_the_read_functions_must_log_views` chỉ dò `FORMULA_FUNCS = {serialize_bom_detail, get_product_card, explode_bom, where_used, pick_boms}` nhập từ `app.modules.bom`; `shared_bom_reader` nhập `pick_sql.chosen_internal_boms` (không nằm trong tập) nên qua. KHÔNG nhập `pick_boms`/`select_bom` từ `packaging_cost/` (sẽ đỏ vì không gọi `log_formula_views`; EXTERNAL_CALLER_EXEMPT hiện rỗng và nên giữ rỗng). Quét AST CR-821 chỉ nhìn ba thư mục AI; `packaging_cost_tool.py` chỉ nhập `packaging_cost.*`, nên không đỏ. Nhưng nên ghi vào docstring bài `test_ai_cua_dinh_muc_cr821.py` một "nợ có tên": trợ lý AI đọc gián tiếp vai 1 đến 5 của `tab_bom_line` qua cụm Giá NVL (người chốt: anh Được), vì cam kết "AI chỉ qua một cửa" sẽ không còn đúng chữ. Đồng thời thêm bài canh nhỏ: `shared_bom_reader` không SELECT dòng vai 6 trở lên (cột `line_role` trong WHERE `<= 5`), để khỏi vô tình rò vai 9, 10 khi ai đó mở rộng.
- (6) Công cụ đối chiếu: đủ để đi tiếp; "chạy bóng" thực chất là script đọc song song trên bản chụp, không phải bóng trong dòng prod, chấp nhận được vì ít người dùng. Số mã tăng 1.000 lên khoảng 4.547 làm số liệu Lịch sử mua hàng chế độ sản phẩm đổi (số cặp), và Q4 mặc định "chấp nhận": hợp lý nhưng nên nêu cho người dùng trong thông báo bật. Ngưỡng Q7 "0 lệch chưa giải thích" trên hơn 4.000 mã cần có mẫu biên bản gom theo loại lệch, mỗi loại một lý do, mà không cần giải thích từng dòng.
- (7) Không migrate dữ liệu cũ: hệ quả rõ nếu thêm N-8. Một câu cần vào phase 03: khi bật, mã chỉ có ở bảng cũ biến mất khỏi năm màn (không phải hiện giá 0).
- (8) Hiệu năng: số truy vấn cố định, "không cache mới" là đúng. Rủi ro thật là N-1 và N-2 (đã nêu), cộng đo `uses_codes` lúc chọn nhiều mã. Ngưỡng phase 02 mục 7 hợp lý.
- (9) Lùi: tắt công tắc lùi hoàn toàn (P8 không ghi bảng nào), đúng. Điểm cần kiểm: khi tắt, dải báo trên màn cũ phải biến mất (dựa `bom-source`, không tự cache ở FE quá 30 giây).
- (10) Giao diện: xem N-12.
- (11) Làm ngay được khi công tắc tắt: sáu hàm + SQL picker + công cụ đối chiếu + bài kiểm: đồng ý. Điều kiện để khẳng định "công tắc tắt = y hệt bảng cũ" cần: trường mới `BomRow` có mặc định ở CUỐI (mã dùng vị trí: `BomRow("HH", "", "", 10, {...})` ở hai bài kiểm và một nơi trong bom_parts_service; thêm ở cuối là an toàn, không vỡ); `compute_product_cost` dùng `getattr(bom, "factors", {})` (bài kiểm dựng bộ nhỏ, cũng an toàn); `parts[].factor` luôn có `"1"` (chỉ thêm trường, hai giao diện chịu được). Nhưng hiện chỉ có `load_bom_rows` có bài so hai nguồn riêng; cần N-4. Khi MERGE: nhánh `feature-product` mang theo `parts[].factor` và `GET /bom-source` mới, không có migration; cần `ENTITIES`/`SCOPE_FIELDS` không đổi (đường mới dùng `require_any` trên khóa sẵn có, không thêm entity) nên bài B07 (44/44) không đỏ; đường `/bom-source` đặt trong `history_controller` (không có tham số đường dẫn trùng; cả `/history`, `/fg-options` đều chữ cố định) nên không rủi ro thứ tự route. Vẫn thêm vào bài canh "mọi route có docstring" nếu có, và cập nhật `api.md`.
- (12) Người giữ cụm: git log xác nhận `minhduoc-tran` 27 commit, `giabaohb99` 7 commit. Danh sách câu Q1 đến Q10 đủ, thêm bốn câu từ rà này: vai 1 do khách lo (C1), quyền `legal_name.read` (C2), đơn vị không đổi được (C4 và N-3), và lỗi "uncovered" chặn bật (N-8).
- (13) Ước lượng: 7 ngày hơi chặt. Thêm C3 (truy vấn dòng), N-1, N-3, N-4 (13 tệp thay vì 8, hai nguồn), N-6 (viết lại bộ song sinh) và chạy MySQL: ước 9 đến 10 ngày làm việc, chưa tính lịch chờ bật. Mặc định Q hợp lý trừ: Q2 (thiếu vai 1, C1), Q6 (thiếu `legal_name`, C2), Q7 (nên là "mỗi loại lệch có lý do, không đòi từng dòng"). Q1, Q3, Q4, Q5, Q8, Q9, Q10 chấp nhận.

## 4. Điểm tốt

Không ghi dữ liệu, lùi bằng công tắc; chỗ đọc công tắc một nơi; chặn trộn nguồn theo từng mã có lý do; giữ hợp đồng API chỉ thêm trường; có bộ dựng tương đương cho bài kiểm; nhận biết trùng tên `BomRow`/`load_bom_rows` giữa hai phân hệ và import có bí danh; plan tự ghi các việc không làm; cảnh báo 6, 7 cấm tái dùng đúng.

## Câu chưa rõ

1. Dữ liệu prod: có bao nhiêu mã bảng cũ có vai 1 do khách lo hoặc dòng nhiều mỗi vai ở P7b (ảnh hưởng C1 và N-3)? Chưa có số liệu.
2. `stock_unit_id` của sản phẩm thành phẩm có luôn có và cùng nhóm với `base_unit_id` ở dữ liệu P7b không?
3. Công cụ trợ lý chạy trong API chính hay dịch vụ AI riêng (ảnh hưởng đọc công tắc qua `settings_snapshot`)?
