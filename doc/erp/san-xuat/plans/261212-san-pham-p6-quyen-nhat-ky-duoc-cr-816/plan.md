# P6 phần Sản phẩm: quyền, nhật ký

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 12/12/2026 | anh Được (NSU231) | Đã lập trình và sửa theo [rà mã](reports/ra-ma-sau-lap-trinh.md) (chưa commit); kế hoạch 0.2 đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-816-san-pham-p6-quyen-nhat-ky |

Trạng thái kế hoạch: **đang làm** (xong 12/12/2026: đã lập trình đợt A, B và sửa theo lượt rà mã N1 đến N5, G1, G3 đến G5, G8, G9; chưa commit; nhánh `feature-product`, không gộp `erp-v2` khi chưa xong). Số CR đã
giữ chỗ ở `change-log.md` (commit `142dd26ed`). Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) bản 1.2 mục 9 (quyền, nhật
ký, nhiều công ty), 15.1 (điểm 3, 12, 17, 22, 27, 28), 16; [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md) B03 (phần nơi được phép), B12,
B15; [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) dòng F3 đến F10, F12. Chi tiết: [dữ liệu và quyền](phase-01-du-lieu-va-quyen.md),
[màn hình](phase-02-man-hinh.md) (không áp dụng), [kiểm thử](phase-03-kiem-thu.md). Khuôn: [P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/plan.md),
[P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md) cùng các lượt rà của hai phần đó; [P3](../261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md),
[P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md).

## 1. Mục đích

Đóng phần **quyền và nhật ký** của bộ dữ liệu sản phẩm trước khi có màn (P9) và trước khi nạp thật (P7): có **vai trò mẫu** để gán người phòng
Sản xuất mà không phải tick tay từng khóa; công thức (dòng định mức) **không lộ** qua bất kỳ đường đọc nào với người thiếu `bom.read`, kể cả nhật
ký; người có quyền thì **thấy được giá trị cũ, mới** của dòng định mức trong lịch sử của bản; mỗi lượt *đọc* công thức để lại dấu; có đường đọc
*nơi gia công được phép*; `legal_status` trên mã thuộc người giữ pháp lý. Chỉ backend; **không có màn**, **không có migration** (trừ khi đo thấy cần
chỉ mục, quyết 5), **không thêm khóa quyền** (bài đếm giữ 97). Thu mua, Kho, Giá nguyên vật liệu **không đổi hành vi**, trừ các chỗ ở mục 4.

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| Bốn vai trò mẫu `mfg_*` trong `STD_ROLES` (quyết 1), seed chỉ tạo khi thiếu; tạo vai và quyền trong **một** giao dịch | Gán vai trò cho người cụ thể; vai trò cho Kinh doanh, Thiết kế (câu chờ chốt 1) |
| Che **lúc đọc** giá trị cũ, mới của `tab_bom_line`, `tab_bom.density` theo `bom.read`; bỏ che lúc ghi của P4 (quyết 2); script che lại khi lùi | Đổi cách che năm bảng pháp lý ở nhật ký thay đổi (giữ che lúc ghi, quyết 3) |
| Che lúc đọc dòng hành động `product_supplier_code` (cổng `bom.read` / `supplier.read`) và `legal_change` (cổng `legal_name.read`), dòng thay đổi của cặp mã; chặn ô tìm dò qua câu bị che (quyết 4) | Màn B15 (P9) |
| Đường lịch sử theo bản ghi (lõi B15) cho mã, bản định mức, tên pháp lý; dòng con **quy về cha** (quyết 5) | Màn tổng B15 mới: dùng màn Nhật ký hệ thống có sẵn |
| Hành động *xem công thức* `formula_view` ở **sáu đường đọc**, chống lặp 10 phút, một câu chèn (quyết 6) | Ghi ở đường ghi (bảy đường, lý do ở quyết 6); ghi khi Kho, giá vốn gọi hàm nội bộ (nợ Kho, có bài canh) |
| In, xuất một bản định mức (`bom.read` **và** `bom.print` / `bom.export`); xuất danh sách tên pháp lý B10 (`legal_name.export`) (quyết 7) | Xuất danh sách định mức B05, xuất B13: P9 cùng màn, khóa đã chốt ở quyết 7 |
| Ô chọn nơi gia công rút gọn (F5), hàm và đường *nơi được phép* (B12 lõi, F4), thẻ sản phẩm trả nơi được phép (quyết 8, 9) | So phiên bản B08 (P9 gọi hai lần chi tiết) |
| Tách `legal_status` của `POST /api/products/{pid}/status` sang `legal_name.write`, kiểm theo trường **thực sự đổi** (quyết 10) | |
| Bài kiểm F3 đến F10, F12; sửa bài P1, P3, P4 bị đảo | Gom `safe_record` về `core` (bỏ, quyết 11) |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P6-01 | Bốn vai trò mẫu: Quản lý sản xuất, Lập định mức và khai mã, Pháp lý sản xuất, Xem định mức; mô tả vai trò; seed chạy lại không lỗi, không đụng vai trò có sẵn, vai và quyền cùng một giao dịch | F1, F2 (giữ đạt) |
| P6-02 | Chính sách đọc nhật ký `core/change_log_read_policy.py`: cột che theo quyền (kèm lý do che), bảng che theo quyền, câu hành động che theo quyền; áp ở danh sách và chi tiết Nhật ký hệ thống, `/api/audit-logs` (kể cả ô tìm), đường lịch sử | F3 (nhật ký), F4 (phần nhật ký cặp mã) |
| P6-03 | Đường lịch sử `GET /api/product-history` cho `product`, `bom`, `legal_name`: dòng hành động kèm dòng thay đổi của bảng chính và bảng con **thuộc đúng bản ghi đó**, đã che theo người xem; trần số dòng, cờ `truncated`; lọc dòng xem | F7, F8, F9 |
| P6-04 | `formula_view`: ghi ở sáu đường đọc trả dòng vai 9, 10; một dòng mỗi (người, bản) trong 10 phút; một câu chèn qua `record_many` | F10 |
| P6-05 | `GET /api/boms/{id}/print`, `GET /api/boms/{id}/export`, `GET /api/legal-names/export`; in ghi `print`, xuất ghi `tab_export_log` kèm bộ lọc | F3 (in, xuất), F6 |
| P6-06 | `GET /api/processors/options` (mã, tên), `GET /api/allowed-processors` (B12 lõi), hàm `list_allowed_processors`; thẻ sản phẩm thêm `allowed_processors` | F4 (phần nơi được phép), F5 |
| P6-07 | `legal_status` đổi giá trị thì cần `legal_name.write`; hai trạng thái kia đổi giá trị thì cần `product.write`; gửi lại nguyên giá trị không đòi quyền | Tệp 01 mục 9 |
| P6-08 | Bài kiểm F7 (13 bảng, ba bảng cũ, dòng con theo đầu phiếu), F8, F12; bài canh: đường đọc giá trị nhật ký, công cụ AI, xóa hàng loạt, người gọi hàm đọc định mức ngoài `modules/bom` | F3 (AI), F7, F8, F12 |

## 4. Khác với cách làm hiện tại (Thu mua, Kho, quản trị cần biết)

| Chỗ | Trước | Sau P6 |
|---|---|---|
| Màn Phân quyền | Không có vai trò Sản xuất; `bom`, `legal_name` chỉ `admin` | Thêm bốn vai trò mẫu (chưa gán ai). Vai trò đã có trên DB **không đổi**; không cần `SEED_FORCE_SYNC` |
| Nhật ký thay đổi của dòng định mức | Không lưu lượng, mã thành phần, hao hụt, tỷ trọng (che lúc ghi, P4) | **Lưu** giá trị; ai thiếu `bom.read` thấy ô bị che (*không đủ quyền*). Dòng ghi từ P4 tới P6 hiện *không lưu giá trị*, kể cả với người có quyền |
| Lịch sử của một mã (`/api/audit-logs?entity=product`), danh sách và chi tiết Nhật ký hệ thống | Câu *Đổi mã theo nhà cung cấp* hiện mã bên họ, tên nhà cung cấp cho mọi `product.read` / `audit.read`; câu `legal_change` hiện số giấy cho người có `audit.read` / `setting.read` | Thiếu cổng thì thấy câu chung (*ai, lúc nào* còn). Áp **cả** cho người có `audit.read` mà không có `change_log.read`. Ô tìm không khớp vào câu bị che |
| Đổi trạng thái pháp lý của mã | `product.write` | Đổi giá trị `legal_status` cần `legal_name.write`; đổi trạng thái sử dụng, thiết kế cần `product.write` |
| Mở chi tiết, bung, thẻ, tra ngược, in, xuất định mức | Không ghi gì | Ghi `formula_view` khi trả dòng nguyên liệu, phụ gia; một lần mỗi người mỗi bản trong 10 phút |
| Thẻ sản phẩm | Không có nơi được phép | Thêm `allowed_processors` khi người xem có `bom.read` hoặc `legal_name.read` |
| Hồ sơ cách làm việc (`usage_profile`) | Đếm mọi dòng hành động do người làm | Không đếm `formula_view` (không phải thao tác người dùng chủ động) |

## 5. Xong khi

Mọi ca của F3 đến F10, F12 đạt theo [phase-03](phase-03-kiem-thu.md); F1, F2 vẫn đạt sau khi đảo hai bài canh; bài P1, P3 về trạng thái pháp lý
đã sửa theo luật mới và xanh; ca (M) chạy seed hai lần trên database tạm `sp_p6_*` không tạo trùng, không đổi vai trò có sẵn, database tạm đã xóa;
đường lịch sử số truy vấn cố định (3 và 50 dòng bằng nhau), đo trên MySQL dữ liệu tổng hợp có phân bố giống thật dưới 150 ms và `EXPLAIN` dùng
chỉ mục; ruff 0 lỗi; typecheck, lint `frontend-v2` 0 lỗi; `kiem_tai_lieu.py` không lỗi mới; bộ P1 đến P5, `test_pham_vi_luat_bat_bien`,
`test_pham_vi_khai_du_b07`, `test_bo_ma_hanh_dong_cr358`, `test_man_nhat_ky_he_thong_cr407` xanh; agent rà chấm trên mã thật. **Phần nợ:** mục 8.

## 6. Điều tự quyết (duyệt cùng kế hoạch)

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | **Bốn vai trò mẫu**, mã tiền tố `mfg_`: `mfg_manager` *Sản xuất — Quản lý sản xuất*, `mfg_bom_editor` *Sản xuất — Lập định mức và khai mã* (QLDL, Điều phối), `mfg_legal` *Sản xuất — Pháp lý*, `mfg_bom_viewer` *Sản xuất — Xem định mức* (Giá vốn, Kế toán, Lab; **không** `bom.export`, câu chờ chốt 9). Ma trận ở phase-01 mục 2. Thêm bằng `STD_ROLES` + `ROLE_DESCRIPTIONS`; `seed_standard_roles` chỉ tạo vai còn thiếu, không gán ai, không đụng vai có sẵn. Sửa nhỏ `seed_standard_roles`: vai **mới** tạo bằng `flush` rồi thêm quyền, mô tả, **một** `commit` (hôm nay hai commit: sập giữa chừng để lại vai rỗng mà lần sau coi là *đã có*). `bom`, `legal_name` vẫn trong `_SYS_ENTITIES` | Thêm, bớt vai: sửa một khối ở `seed.py`; trên DB đã chạy thì vai đã tạo không tự đổi (D-018) |
| 2 | **Che lúc đọc, không che lúc ghi** cho định mức: bỏ `tab_bom`, `tab_bom_line` khỏi `_table_field_denylist`; bảng `READ_GATED_COLUMNS` (tám cột P4 đã chọn và `tab_bom.density`, gác `bom.read`) ở `core/change_log_read_policy.py`; mọi đường trả giá trị nhật ký đi qua `mask_changes_for_viewer`. Ô bị che mang `mask_reason`: `no_permission` (thiếu quyền) hay `not_stored` (dòng ghi lúc còn che lúc ghi, `is_masked` sẵn). Che nhật ký yêu cầu (`lines`, `items` của `/api/boms`) **giữ** che lúc ghi. Hệ quả đã nhận (câu chờ chốt 10): giá trị công thức nằm trong `tab_change_log` 16 tháng và trong gói lưu trữ tháng; bản nháp bị xóa còn giá trị ở `snapshot_json` (chỉ quản trị đọc). Lùi: script `che_lai_nhat_ky_dinh_muc.py` (phase-01 mục 3.4) | Giữ che lúc ghi (bản P4): bỏ bảng `READ_GATED_COLUMNS`, F9 chỉ thấy *dòng nào đổi* |
| 3 | Năm bảng pháp lý **giữ che lúc ghi** của P3 ở nhật ký thay đổi; câu hành động `legal_change` (có số giấy) che lúc đọc theo `legal_name.read` (quyết 4) | Dời năm bảng sang `READ_GATED_COLUMNS` gác `legal_name.read` |
| 4 | Câu hành động gác lúc đọc (`READ_GATED_ACTIONS`): `product_supplier_code` *một trong hai* `bom.read`, `supplier.read`; `legal_change` cần `legal_name.read`. Bảng gác (`READ_GATED_TABLES`): `tab_product_supplier_code` như trên. Thiếu cổng: dòng thay đổi bị bỏ; câu hành động thành câu chung, `changed_fields` giữ. Áp trên **mọi** chỗ trả câu hành động: `/api/audit-logs`, danh sách Nhật ký hệ thống (khóa `summary`), chi tiết (`audit[]`, **cả khi** không có `change_log.read`), đường lịch sử. Hàm nhận `(action, message, gates)` nên không phụ thuộc tên khóa. Ô `search` của `/api/audit-logs`: với người thiếu cổng, câu `LIKE` trên `message` chỉ áp cho hành động không bị gác | Bỏ hẳn dòng hành động thay vì đổi câu: một nhánh ở `audit_message_for_viewer` |
| 5 | **Đường lịch sử** `GET /api/product-history?object=&id=&before_id=&limit=&views=` (module `product_history/`): phân trang theo dòng hành động (mới nhất trước, con trỏ `before_id`); dòng thay đổi lấy theo `request_id` của trang rồi **quy về cha**: bảng chính lọc `row_id = id`; bảng con op 1, 3 đọc khóa cha trong `snapshot_json` (`bom_id`, `product_id`, `source_type` + `source_id`, `legal_name_id`, `legal_record_id`; các cột này không bị che), op 2 giao với tập id con của cha (dòng con hiện có, một truy vấn mỗi tầng, cộng id học được từ op 1, 3 trong cùng lô); không quy được thì bỏ. Trần 2.000 dòng thay đổi mỗi trang, chạm trần trả `truncated = true`. `views=all\|none\|only` lọc `formula_view`. Số truy vấn cố định (tối đa sáu cho `legal_name`). Không đổi bảng; nếu (M) đo thấy `tab_audit_log` không dùng chỉ mục thì thêm chỉ mục `(entity, entity_id, id)` bằng **một** migration chạy lại được (ngoại lệ có điều kiện của quyết 12) | Thêm cột cha vào `tab_change_log` (bảng nhiều triệu dòng, `ALTER` lâu) |
| 6 | `formula_view` (*Xem công thức*, nhóm XEM) chỉ ở **đường đọc**: `GET /api/boms/{id}`, `POST /api/boms/{id}/explode`, `GET /api/products/{pid}/card` (khi trả dòng), `GET /api/boms/where-used`, `GET /{id}/print`, `GET /{id}/export`. **Bảy đường ghi** trả `serialize_bom_detail` (tạo, sửa đầu phiếu, lưu dòng, lập bản thay, lên hiệu lực, đặt mặc định, hết hiệu lực) **không ghi**: người gọi đã để dấu `bom_change` / `bom_status` cùng nhật ký thay đổi trong cùng lượt gọi, và dữ liệu trả về là bản họ vừa có quyền sửa. Một dòng mỗi **(người, bản)**: bỏ bản đã có `formula_view` của cùng người trong **10 phút** (mốc tính bằng đồng hồ cơ sở dữ liệu), tối đa 100 dòng mỗi lượt (dòng cuối *và N bản khác*), ghi bằng **một** câu chèn qua hàm mới `record_many` ở `core/audit.py`. Hàm nội bộ (`explode_bom`, `pick_boms`, `where_used`, `get_product_card`) không ghi; bài canh: mọi controller gọi bốn hàm đó hay `serialize_bom_detail` phải nằm trong danh sách *ghi* hoặc *miễn kèm lý do*, nhập bốn hàm từ ngoài `modules/bom` phải gọi `log_formula_views` | Ghi cả đường ghi: thêm bảy lời gọi; bỏ chống lặp: bỏ một truy vấn |
| 7 | In, xuất một bản: gác `bom.read` **và** `bom.print` / `bom.export` (dependency `require` một khóa, kiểm khóa kia trong thân; cùng ranh giới với chính sách che). `GET /api/boms/{id}/print` (dữ liệu phiếu B04), `GET /api/boms/{id}/export` (Excel), `GET /api/legal-names/export` (Excel B10 theo bộ lọc danh sách, `legal_name.export`, tối đa 5.000 dòng). In ghi dòng hành động `print`; xuất ghi `tab_export_log` (`entity`, `fmt`, `row_count`, `filename`, `filter_summary`, `file_id = 0`: khuôn `usage_profile/list_export.py`, bảng thứ ba của B15). Khóa đã chốt cho P9: xuất B05 `bom.export`; xuất B13 `require_any(bom.export, supplier.export)` | Gác một khóa: bỏ kiểm trong thân; lưu tệp đã xuất: `file_id` theo khuôn xuất chung |
| 8 | **Nơi được phép** gác *một trong hai* `bom.read`, `legal_name.read` (theo B03, B12 tệp 02), **không** nhận `supplier.read` như tệp 01 mục 9, 15.1 điểm 12 và tệp 02 mục 6 điểm 5 ghi: ma trận B12 có số hồ sơ, quan hệ, hạn; `supplier.read` nằm trong `_CATALOG_READ`. Sửa ba chỗ đó cùng commit | Thêm `supplier.read`: một cặp trong `require_any` ở hai đường và thẻ |
| 9 | `list_allowed_processors(db, product_ids, company_id=None)` (module `allowed_processor/`): cùng luật áp hồ sơ của `legal_check` (bỏ chiều nơi gia công khi xét); hồ sơ áp không có dòng nơi gia công thì `unrestricted`; không hồ sơ nào áp: `unrestricted = True`, `has_records = False`. Hai truy vấn cố định. Ô chọn `GET /api/processors/options` trả `id`, `code`, `name` của nhà cung cấp `is_processor` đang dùng | Coi *không hồ sơ* là *không được làm*: trái nguyên tắc chỉ cảnh báo |
| 10 | `POST /api/products/{pid}/status`: dependency `require_any(product.write, legal_name.write)`; đọc mã (`get_scoped(..., "read")`, mã là PUBLIC), tính các trường **có giá trị khác hiện tại**, rồi đòi `legal_name.write` nếu `legal_status` đổi, `product.write` nếu `biz_status` / `design_status` đổi (403 nói rõ thiếu khóa nào). Gửi lại nguyên giá trị không đòi quyền, không 403 oan khi màn gửi cả ba trường. Không trường nào đổi: 200 *Không có gì thay đổi* như hôm nay | Kiểm theo trường gửi lên: hợp đồng *chỉ gửi trường đổi* ở `api.md` |
| 11 | **Bỏ** việc gom `safe_record` về `core` (bản 0.1): lợi tám dòng, rủi ro đỏ `test_bo_ma_hanh_dong_cr358` (quét theo tên hàm `RECORD_FUNCS`, sổ `DYNAMIC_ACTION_SITES` có `bom/write_guard.py::safe_record`). Thêm `record_many` thì khai `record_many` vào `RECORD_FUNCS` (mã ở vị trí 4 như `record`); lời gọi duy nhất truyền hằng `"formula_view"` nên sổ chỗ động không đổi. `record` tách phần dựng dòng thành hàm riêng dùng chung, hành vi không đổi | Gom: sửa `RECORD_FUNCS`, thêm `core/audit.py::record_safe` vào sổ chỗ động, giữ dòng `write_guard` |
| 12 | **Không migration** (vai trò qua seed, cùng nếp bốn vai Kho bao-CR-810), trừ ngoại lệ có điều kiện của quyết 5. Dòng nhật ký cũ của định mức (P4 tới P6) giữ nguyên, không điền lùi | |
| 13 | Tài liệu API ở `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md`, dòng `Mã backend:` thêm `product_history`, `allowed_processor`; ghi rõ giới hạn đường lịch sử (thay đổi không kèm dòng hành động, bản ghi đã xóa cứng 404, `request_id` rỗng) và trần 100 của `formula_view` | Dời sang Mặt hàng |
| 14 | `usage_profile/daily_sources.py` (Q4) loại `formula_view`: hành động hệ thống tự ghi khi đọc, không phải thao tác người dùng | Giữ đếm: chỉ số *số thao tác* của người phòng Sản xuất tăng theo số lần mở bản |

## 7. Câu chờ chốt (mặc định áp dụng nếu anh Được không đổi)

| # | Câu | Mặc định |
|---|---|---|
| 1 | Vai trò mẫu gồm những vai nào, gán cho ai | Bốn vai ở quyết 1, **chưa gán ai**: anh Được gán ở màn Phân quyền sau deploy. Kinh doanh, Thiết kế **không** có vai mẫu |
| 2 | Có đụng `seed_prod.py`, có ghi đè phân quyền người dùng đã sửa không | Không sửa `seed_prod.py`; seed chỉ **thêm** vai trò thiếu; không bật `SEED_FORCE_SYNC` (bật thì vòng nạp quyền **chèn lại** dòng quyền đã bị gỡ hẳn khỏi vai `mfg_*`, không ghi đè dòng còn). Trước khi gộp, đọc `prod_snap` xem đã có vai trò mã `mfg_*` chưa |
| 3 | Pháp lý sản xuất có được đọc công thức (`bom.read`) | **Có** (`read`, `print`); mỗi lượt xem ghi `formula_view` |
| 4 | Hành động *xem công thức* ghi ở đâu | Quyết 6: sáu đường đọc; đường ghi không ghi; hàm nội bộ không ghi |
| 5 | Ai thấy giá trị cũ, mới của dòng định mức trong lịch sử | Người có `bom.read` (đường lịch sử của bản); màn Nhật ký hệ thống cần **cả** `change_log.read` **và** `bom.read` |
| 6 | Nơi được phép gác `bom.read` / `legal_name.read` (quyết 8, lệch tệp 01 và tệp 02 mục 6) | Theo quyết 8 |
| 7 | Làm đường lịch sử theo bản ghi (lõi B15) ở P6 | Có (quyết 5) |
| 8 | Chống lặp `formula_view` khi giao diện tự gọi lại (thiết kế ghi *không chống lặp*) | **Có**, một dòng mỗi (người, bản) trong 10 phút |
| 9 | `mfg_bom_viewer` có `bom.export` (xuất trọn công thức ra Excel) | **Không** (chỉ `read`, `print`) |
| 10 | Chấp nhận giá trị công thức nằm lâu dài trong `tab_change_log` (16 tháng) và gói lưu trữ tháng (chỉ quản trị tải được) | **Chấp nhận**, ghi vào tệp 01 mục 15.1 |

## 8. Phụ thuộc, nợ, rủi ro

Trước: P1 (`status_controller`, `legal_status`), P2 (hành động `product_attribute` ở cấp mã), P3 (khóa `legal_name`, `legal_check`, năm bảng, che lúc
ghi), P4 (khóa `bom`, che lúc ghi, thẻ, tra ngược, bung), P5 (cổng đọc cặp mã, `journal.safe_record`). Không cần dữ liệu thật. Sau: **P7** script
nạp ghi một dòng tổng hợp mỗi lần nạp, nhật ký thay đổi của script đi gộp (`actor_kind = 3`) nên đường lịch sử không thấy chi tiết từng dòng nạp;
**P9** màn B15, B12, ô chọn nơi gia công, in phiếu B04, nút xuất B05, B10, B13, so phiên bản B08, HDSD và nạp lại RAG; **Kho** màn nào hiện dòng vai
9, 10 lấy từ hàm nội bộ thì gọi `log_formula_views` (bài canh bắt). **Nợ ngoài phạm vi** (ghi để không bị coi là đã đóng ở F4): câu cảnh báo pháp
lý trên thẻ (`check_product_legal`, `_doc_phrase`) có số giấy và trả cho mọi `product.read` (P3, P4); kênh truy vấn quản trị của bot đọc được mọi
bảng (có từ trước, không thuộc F3).

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| **Lộ công thức qua một đường đọc nhật ký bị sót** sau khi bỏ che lúc ghi | Trung bình x Cao | Quyết 2, 4: một chính sách; bài canh quét `app/` tìm `before_value`, `after_value`, `snapshot_json`, `serialize_change` (danh sách trắng có lý do); ca F3 ở danh sách và chi tiết Nhật ký hệ thống, `/api/audit-logs` (kể cả `search`), đường lịch sử, với người có `audit.read` không `change_log.read` và người có `setting.read` |
| Giá trị công thức nằm lâu trong `tab_change_log`, gói lưu trữ, `snapshot_json` của bản nháp đã xóa | Chắc chắn x Trung bình | Câu chờ chốt 10; chỉ quản trị đọc thô; script che lại khi lùi |
| **Lịch sử lẫn dữ liệu bản ghi khác** khi một lượt gọi chạm nhiều mã (`PUT /api/products/legal-name`, lưu tính chất nhiều mã, duyệt cặp mã hàng loạt) | Trung bình x Trung bình | Quyết 5: quy dòng con về cha; ca (S) một lượt gắn tên pháp lý cho ba mã, duyệt cặp của hai mã: lịch sử mã 1 chỉ thấy dòng của mã 1 |
| Trang lịch sử kéo quá nhiều dòng thay đổi (500 ô x 50 dòng hành động) | Thấp x Trung bình | Trần 2.000, `truncated` |
| `tab_audit_log` chỉ có chỉ mục đơn: câu lịch sử quét ngược khóa chính ở bản xem nhiều | Trung bình x Trung bình | (M-D) dữ liệu có `formula_view` chiếm đa số; `EXPLAIN`; ngoại lệ migration chỉ mục của quyết 5 |
| `formula_view` phình nhật ký, làm chậm GET | Trung bình x Thấp | Chống lặp 10 phút, một câu chèn, trần 100; lỗi ghi `rollback`, vẫn 200, phiên dùng tiếp được cho `flush_changes` |
| Đỏ `test_bo_ma_hanh_dong_cr358` khi thêm hàm ghi mới | Trung bình x Thấp | Quyết 11; sửa `RECORD_FUNCS` cùng commit |
| Seed tạo vai `mfg_*` trùng mã vai trò tự tạo trên prod; seed sập giữa chừng để lại vai rỗng | Thấp x Trung bình | Câu chờ chốt 2 (đọc `prod_snap`); một giao dịch (quyết 1); ca (M-S) seed hai lần, gỡ một dòng quyền rồi chạy lại |
| Tách `legal_status` làm đỏ bài P1, P3 và 403 oan ở màn | Chắc chắn x Thấp | Quyết 10 (kiểm theo trường đổi); sửa ba bài (phase-01 mục 10) |
| Đảo bài canh P3, P4 làm lỏng canh | Trung bình x Trung bình | So **bằng** tập `{admin, mfg_manager, mfg_bom_editor, mfg_legal, mfg_bom_viewer}`; `pur_manager` vẫn không |
| Router đường xuất nạp sau `/{name_id}` ra 422 | Trung bình x Thấp | Khai trong cùng controller, phía trên; ca 405 cho `PATCH`, `DELETE` `/export` |

Lùi: (1) chạy `che_lai_nhat_ky_dinh_muc.py --from <ngày deploy> --apply` (phase-01 mục 3.4) **trước**; (2) revert commit (đưa hai bảng lại vào
`_table_field_denylist`). Không làm bước 1 thì sau revert người có `change_log.read` đọc thẳng giá trị đã lưu (P4 không có đường đọc che). Gói
lưu trữ tháng đã đẩy lên kho ngoài thì không sửa được (ghi nhận). Bốn vai trò đã tạo thì xóa tay ở màn Phân quyền nếu cần. Không đổi bảng nên lùi
không mất dữ liệu nghiệp vụ.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Rà cổng 2 (xong 12/12), sửa kế hoạch bản 0.2, anh Được duyệt | 0,5 ngày |
| 2 | Vai trò mẫu, mô tả, một giao dịch trong seed, đảo bài canh P3, P4 | 0,75 ngày |
| 3 | Chính sách đọc nhật ký (cột, bảng, câu hành động, `mask_reason`); bỏ che lúc ghi; áp ở danh sách, chi tiết Nhật ký hệ thống, `/api/audit-logs` (kể cả `search`); script che lại; bài canh đường đọc | 1,5 ngày |
| 4 | Đường lịch sử, quy dòng con về cha, trần, `views`, đếm truy vấn | 1,75 ngày |
| 5 | `record_many`, `formula_view` ở sáu đường, chống lặp, bài canh đường ghi / người gọi ngoài; loại khỏi `usage_profile` | 1,25 ngày |
| 6 | In, xuất một bản định mức; xuất B10 vào `tab_export_log` | 1 ngày |
| 7 | Nơi được phép: hàm, ô chọn, B12 lõi, thẻ; tách `legal_status` theo trường đổi, sửa bài P1, P3 | 1,5 ngày |
| 8 | Bài kiểm F7, F8, F12, F3 (AI, xuất chung); script (M) seed, đo, `EXPLAIN`; tài liệu; agent rà mã | 1,5 ngày |

Tổng khoảng **9,75 ngày**. Không có `down_revision` (trừ ngoại lệ chỉ mục của quyết 5); vẫn chạy `alembic heads` trước commit.

**Dữ liệu thật:** không cần. Bài kiểm dùng mã giả số 9 (HH9036, BTPR9001, NLT9001, CHT9001), nơi gia công `NGC9001` *Nơi gia công A (giả)*,
`NGC9002` *Nơi gia công B (giả)*, tên pháp lý giả *Tên pháp lý giả 01*. **Cấm** chép tên, mã, nơi gia công, số hồ sơ thật vào bài kiểm, báo cáo.
Ca (M-S) chép `tab_role`, `tab_permission` của `prod_snap` vào database tạm: báo cáo chỉ in số đếm và mã `mfg_%`, không in tên vai trò; xóa
database tạm sau khi chạy.

## 10. Khác với chữ của thiết kế (tệp 01, 02, 03)

Ghi vào tệp 01 mục 15.1 (điểm 34 trở đi) trong cùng commit với mã.

| Chỗ | Thiết kế ghi | Kế hoạch làm | Quyết |
|---|---|---|---|
| Tệp 01 mục 9 *chưa có vai trò mẫu, ma trận viết cùng phần màn hình* | Vai trò làm cùng màn | Bốn vai làm ở P6 | 1 |
| Che dòng định mức trong nhật ký | Che khi người xem thiếu `bom.read` | Đúng chữ thiết kế; bỏ che lúc ghi tạm của P4 (tệp 01 15.1 điểm 27) | 2 |
| Nơi được phép ai xem | Tệp 01 mục 9, 15.1 điểm 12, tệp 02 mục 6 điểm 5: `bom.read` hoặc `supplier.read`; tệp 02 B03, B12: `bom.read` hoặc `legal_name.read` | `bom.read` hoặc `legal_name.read` | 8 |
| *Xem công thức* ghi khi | Mở, bung, so phiên bản, in, xuất; không chống lặp | Thêm thẻ (khi trả dòng) và tra ngược; so phiên bản qua hai lượt mở; đường ghi không ghi; chống lặp 10 phút | 6 |
| Xuất tệp *theo khuôn xuất dòng hải quan* | Ghi dòng nhật ký xuất kèm bộ lọc | `tab_export_log` có `filter_summary`, không lưu tệp | 7 |
| B15 ai xem | Người không có `bom.read` không thấy giá trị dòng định mức | Thêm: câu hành động cặp mã, `legal_change` che theo cổng đọc của chúng | 4 |

## 11. Tiến độ lập trình (12/12/2026)

| Việc | Trạng thái |
|---|---|
| Bước 2 đến 3: vai trò mẫu, chính sách đọc nhật ký, che lúc đọc, script che lại (đợt A) | Xong |
| Bước 4: đường lịch sử theo bản ghi `product_history/` (quy dòng con về cha, trần 2.000, `views`) | Xong; MySQL dưới 10 ms mỗi trang 50 |
| Bước 5: `record_many`, `formula_view` ở sáu đường đọc, bài canh đường ghi / người gọi ngoài, loại khỏi `usage_profile` | Xong |
| Bước 6: in, xuất một bản định mức; xuất danh sách tên pháp lý; `tab_export_log` | Xong |
| Bước 7: nơi được phép (hàm, ô chọn, B12 lõi, thẻ); tách `legal_status` | Xong |
| Bước 8: bài kiểm F7, F8, F12, F3; script (M) seed, core, history; tài liệu | Xong (agent rà mã: chưa) |

Khác kế hoạch (ghi để người rà biết): (1) không cần migration chỉ mục `(entity, entity_id, id)`: `EXPLAIN` dùng chỉ mục `entity_id`, 5,3 ms; (2) F8
mỗi dòng sửa kèm một dòng `updated_by` (cột người sửa của AuditMixin luôn được ghi), vẫn đúng MỘT dòng định mức đổi; (3) ba bài P4 sửa theo hành vi mới
(số đường `/api/boms*` 13 thành 15; hai bài đếm truy vấn làm nóng dấu *xem công thức* trước khi đo); (4) không có schema ghi mới nên bài độ dài ô chữ
không đổi; (5) ca (M-R) đọc `prod_snap` KHÔNG chạy (anh Được đọc xem đã có vai mã `mfg_*` chưa trước khi gộp); (6) `product_history` không có `schema.py`
(chỉ tham số truy vấn, trả dict) và in / xuất nằm ở `print_export_controller.py`; (7) ca (M) chạy trên database tạm dựng bằng `create_all` từ mô hình
(`procurement` cục bộ chưa lên P4), đã xóa.

## 12. Sửa theo lượt rà mã (12/12/2026)

[Báo cáo rà mã](reports/ra-ma-sau-lap-trinh.md): 0 Chặn, 5 Nên sửa, đã sửa hết, mỗi điểm có bài kiểm hành vi ở `test_san_pham_p6_ra_ma_cr816.py`.

| Điểm | Sửa |
|---|---|
| N1 | Dòng sửa của dòng con đã bị xóa ở trang khác: `parent_resolver._learn_from_history`, một câu tra dòng thêm / xóa cũ của bảng con |
| N2 | Quy về cha TRƯỚC, cắt trần sau, giữ phần mới nhất (cắt phía cũ); kéo thô có trần an toàn `FETCH_CAP` |
| N3 | Thân yêu cầu `/api/boms*` che thêm `density` |
| N4 | Nơi được phép và ma trận B12 đọc `legal_expiry_warn_days` như thẻ |
| N5 | Gỡ hàm `_filtered_query` trùng tên |
| G1, G3, G4, G5, G8, G9 | Dựng danh sách id trong khối bắt lỗi (`log_lines_views`); `/api/audit-logs` mặc định ẩn `formula_view` (`include_views`); phiếu in không lặp dòng; nhật ký xuất ghi tên tệp có ngày; script (M) dọn vai thử bằng `finally` và công thức dựng DB tạm; sửa chữ ở tệp 03 |
| G2, G6, G7, G10 | Ghi nhận, không đổi (G2 ghi ở `api.md`) |

**Nợ ghi rõ (không đổi ở P6):** kênh truy vấn quản trị của bot đọc được mọi bảng, kể cả `tab_change_log` nay chứa giá trị công thức (tệp 01 mục 15.1 điểm 42).
