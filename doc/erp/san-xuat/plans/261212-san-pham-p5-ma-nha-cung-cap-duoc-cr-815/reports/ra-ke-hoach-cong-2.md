# Rà độc lập kế hoạch P5 Sản phẩm (duoc-CR-815, Mã theo nhà cung cấp), cổng 2

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | agent rà độc lập | Hiệu lực (báo cáo rà) | duoc-CR-815 |

## 0. Đã tự kiểm (không phải suy đoán)

- Đọc `plan.md`, `phase-01/02/03`, tệp 01 mục 4.7, 8 (luật 22), 9, 11.6, 15.1, tệp 03 (C22, A10, E8, F4), mã `supplier/service.py`,
  `product/service.py`, `product/sync_rules.py`, `import_tool/catalog_import.py`, `product_import_hooks.py`, `catalog/unit_rules.py`,
  `core/scoping.py`, `core/auth.py` (`require_any`), `core/crud.py`, `core/row_locking.py`, `core/reference_guard.py`, `bom/model.py`, `seed.py`.
- Đo thật trên MySQL 8.0.46 local, database tạm `rv_p5_probe` (đã xóa): so chữ ở hai collation, và hai luồng duyệt song song theo đúng
  câu khóa của phase-01 mục 4.5 bước 2. Không ghi gì vào `procurement`, `prod_snap`, `sp_thu`.
- Đầu migration hôm nay: `dinhmuc814` (down_revision `phaply812`). `origin/erp-v2` có `stock812` (`sanpham811`) và `stock813`; diff `HEAD...origin/erp-v2`
  trên `product/`, `supplier/`, `import_tool/`, `main.py` rỗng, trên `core/` chỉ năm tệp nhỏ không trùng tệp P5 sửa: gộp sẽ chỉ cần một bản gộp đầu.

## 1. Kết luận

**Cho đi tiếp sau khi sửa kế hoạch ở các điểm NÊN SỬA N1 đến N4. Không có điểm CHẶN.** Thiết kế (cột sinh cho luật 22, không thêm khóa quyền,
module riêng, hàm đổi mã hai tầng) đứng vững; các phỏng đoán của kế hoạch về MySQL phần lớn đúng, chỉ lệch ở hướng của sai khác collation và ở
câu khóa của bước duyệt. Mười điểm bên dưới đều sửa chữ kế hoạch hoặc ca kiểm, không đổi thiết kế bảng.

## 2. CHẶN

Không có.

## 3. NÊN SỬA

**N1. Bước duyệt khóa cả dải cặp đã duyệt của nhà cung cấp: hai người duyệt hai mã KHÁC nhau của cùng nhà cung cấp vẫn đụng khóa chết.**
(phase-01 mục 4.5 bước 1 và 2; quyết 17, 18; phase-03 mục 4 ca 1)
Đã đo: hai luồng, mỗi luồng khóa dòng của mình (bước 1) rồi `SELECT ... WHERE supplier_id = 1 AND status = 2 AND code <> '' ORDER BY id FOR UPDATE`
(bước 2) rồi `UPDATE status = 2`. Kết quả: một luồng xong, luồng kia **1213** dù hai mã khác nhau. Lý do: InnoDB khóa mọi bản ghi chỉ mục quét qua
(dải `supplier_id`, gồm cả dòng chờ của luồng kia), nên bước 2 của mỗi luồng chờ dòng bước 1 của luồng kia. Nơi gia công có hàng nghìn cặp (kế
hoạch tự đo 5.000) và P7 sẽ duyệt cả lô: ra 409 giả liên tục, và bước 2 khóa hàng nghìn dòng chỉ để so vài mã.
Sửa: (a) bước 2 chỉ khóa dòng **cùng mã bên họ** (`supplier_id = ? AND supplier_item_code IN (<mã thô của lô>) AND status = 2 AND stock_condition IN (...)`;
chỉ mục `uq_tab_psc_pair` phủ tiền tố `(supplier_id, code)`, collation đã gộp hoa thường và dấu, đo lại cùng kịch bản: **cả hai luồng xong**), rồi vẫn so
`normalize_item_code` trong Python trên tập nhỏ đó; hoặc (b) khóa tên theo nhà cung cấp (`core.named_lock`, tên kèm tên database, bài học N2 của P4) và bỏ
khóa dải. Phải nhớ thứ tự khóa nhất quán: hiện bước 1 khóa id của mình rồi bước 2 khóa dòng người khác, trái quy tắc *cùng chiều* của `lock_rows`.
Sửa ca đồng thời 1: cùng mã khác mã mình, kết quả chấp nhận **200 + 400 hoặc 200 + 409** (quyết 17 vốn nói 1213 ra 409); thêm ca *hai mã khác nhau cùng
nhà cung cấp: cả hai phải 200*. Ca đối chứng của kế hoạch (bỏ `uq_tab_psc_resolve`) giữ nguyên.

**N2. Hướng sai khác giữa collation và hàm chuẩn hóa ghi ngược; migration không ghim collation.** (plan rủi ro 2; phase-01 mục 3 dòng 61, mục 4.1; phase-03 dòng "Collation")
Đã đo `utf8mb4_unicode_ci` so với `normalize_item_code` (NFKD, bỏ dấu, `đ` thành `d`, casefold):

| Cặp | unicode_ci (DB hôm nay) | 0900_ai_ci (mặc định máy chủ) | Python |
|---|---|---|---|
| `A-001` / `a-001`, `Á-001`, `Ａ-００１`, `Ạ`, `Ơ`, `Ư`, `ß`/`SS` | bằng | bằng | bằng |
| `A-001` / `A-001 ` (khoảng trắng cuối), `A-001` + NBSP | **bằng** (PAD SPACE) | khác | bằng (đã strip) |
| `D-1` / `Đ-1` | **khác** | bằng | **bằng** |
| `a` / `a` + U+200B (rộng bằng không) | **bằng** | bằng | **khác** |
| `i` / `ı` | khác | khác | khác |

Hệ quả: chỗ lệch thật là (1) `Đ`: Python gộp, MySQL tách, nên service chặn chặt hơn khóa duy nhất, không sinh 500, nhưng kế hoạch viết hướng ngược
(*MySQL coi bằng mà Python không*); (2) ký tự rộng bằng không: MySQL gộp, Python tách, khóa duy nhất ra 400 câu chung đúng như kế hoạch dự kiến.
Cả hai đều an toàn, chỉ cần sửa câu chữ và ca (M): ghi bảng đo ở trên làm kết quả mong đợi, thêm hai ca `Đ-1`/`D-1` (service 400 cả hai chiều) và
`A-001`/`A-001` + U+200B (service qua, DB bắt, 400 không 500).
Gốc rủi ro: máy chủ mặc định `utf8mb4_0900_ai_ci`; `procurement`, `prod_snap`, `sp_thu` được đặt `utf8mb4_unicode_ci` nhưng trong `procurement` đã có
**một bảng 0900_ai_ci** (`tab_leave_encashment`), tức bảng mới tạo theo mặc định của lúc đó. Migration `mancc815` không ghi collation thì bảng kế thừa
mặc định của database: khóa duy nhất đổi nghĩa theo môi trường (khoảng trắng cuối, `Đ`). Sửa: `op.create_table(..., mysql_charset="utf8mb4",
mysql_collate="utf8mb4_unicode_ci")` (hay khai ở cột `supplier_item_code`) và ca (M) `SHOW TABLE STATUS` đúng collation; bước 2 của migration (bảng có
sẵn) kiểm collation cột, không chỉ chỉ mục.

**N3. Ngưng cặp: chép `note` vào đầu `note` tràn 500 ký tự gây 500.** (phase-01 mục 4.3 dòng *Ngưng*; schema `note`)
Thân `stop` có `note` tùy chọn, chép vào đầu cột `note VARCHAR(500)`. Cặp đang có `note` 500 ký tự cộng ghi chú ngưng: MySQL strict ném `DataError`
bay ra thành 500 (không bắt bằng `flush_or_conflict`, vốn chỉ bắt `IntegrityError`, `OperationalError`). Sửa: trần `note` của thân ngưng đủ nhỏ rồi
cắt hoặc 400 *ghi chú dài quá 500 ký tự sau khi ghép*; thêm ca (S, M) đúng một ghi chú 500 ký tự rồi ngưng kèm ghi chú.

**N4. Đọc khóa kiểu `require_any` phơi mã bên họ rộng hơn câu trong kế hoạch.** (plan mục 4 hàng *Màn Phân quyền*, quyết 1, câu chờ chốt 1)
Kế hoạch ghi `supplier.read` thuộc *Thu mua, bốn vai trò Kho*. `seed.py` cho `_CATALOG_READ` (có `supplier.read`, phạm vi `all`) vào cả
`dept_head` (Trưởng phòng, mọi phòng), `company_head`, `pur_staff`, `pur_dept_*`, `pur_admin`. Tức mọi trưởng phòng đọc được toàn bộ cặp mã nhà cung cấp
(tên và mã bên họ, đơn vị, hệ số). Không có tiền, không có công thức, và tệp 01 mục 15.1 điểm 12 chấp nhận *quyền nhà cung cấp*, nên không chặn; nhưng
câu hỏi chờ chốt phải nói đúng rủi ro để anh Được quyết (kèm cách đổi: khóa mới như `bom`, mười ba chỗ khai). Sửa: viết lại số liệu ở plan mục 4, mục 7
câu 1; thêm vào bài F4 một ca cho vai `dept_head` (đọc được) để người sau thấy hệ quả.

**N5. BB-4 đếm chuỗi theo TỪNG tệp controller; `scope.py` không đủ.** (phase-01 mục 7 dòng cuối; phase-03 F4)
`test_pham_vi_luat_bat_bien.py` (`_SCOPE_CALLS`) đọc văn bản mỗi tệp `*controller*.py` tìm `apply_scope`, `get_scoped` hoặc `scope_condition`. Kế hoạch có
hai controller (`controller.py`, `action_controller.py`) và để lời gọi trong `scope.py`: tệp controller không chứa chuỗi sẽ **làm đỏ BB-4** hoặc phải
xin miễn trừ, trái câu *không xin miễn trừ*. Sửa: mỗi controller gọi trực tiếp `get_scoped` / `apply_scope` ít nhất một lần (đường ghi lấy dòng bằng
`get_scoped(..., "product", ..., "write")` ngay trong controller; đường đọc gọi `scope_pairs` nhưng truyền qua `scope_condition` import trong tệp), hoặc ghi
chuỗi này vào khai báo miễn trừ có lý do. Khai trong phase-01 mục 10 và bài `test_san_pham_p5_quyen_va_canh_cr815.py`.

## 4. GỢI Ý

1. **`ambiguous` đếm theo mã mình khác nhau, không theo số dòng.** (phase-01 mục 5) Hai dòng đã duyệt cùng `product_id` (ví dụ khác tình trạng được kéo
   về cùng khóa vì 4 tra như 1, hay `Đ`/`D` sau chuẩn hóa) không phải mơ hồ. Ghi rõ `len({product_id}) > 1`, thêm ca R9b.
2. **Tự đôn mặc định ưu tiên cặp đã duyệt rồi mới tới chờ duyệt** (quyết 8). Hiện *chưa ngưng, id nhỏ nhất* có thể đôn một cặp chờ duyệt lên mặc định
   trước cặp đã duyệt; chiều thuận (về sau) sẽ đọc `is_default` nên nên chọn cặp đã duyệt trước. Đổi một dòng ở `promote_next_default` và ca C22.
3. **Bài ghi `_ALLOWED`/script (M) chèn `tab_product` SQL thô** đã ghi đủ; thêm vào kiểm *tên database tạm* cả `rv_` lẫn `sp_p5_` đã có. Giữ.
4. **`product_code` chép thêm trên bảng mới** (luật 6.9 của `san-xuat-tai-lieu-va-thiet-ke.md`: bảng mới nối bằng id *chép thêm `product_code`*). Tệp 01 4.7
   không có cột này nên kế hoạch đúng thiết kế; chỉ cần một dòng ở mục 10 *Khác với chữ của thiết kế* nói rõ lý do không chép (danh sách nối `tab_product`,
   không có bảng cũ nào nối mã bằng chuỗi vào bảng này).
5. **Ca đồng thời 4 và 5 thiếu kết quả mong đợi cụ thể** (phase-03 mục 4). Ghi mã trạng thái chấp nhận (200, 400, 409) như ca 1 để ca không đỏ ngẫu nhiên.
6. **Số truy vấn của `resolve_supplier_items`:** tải mọi cặp của nhà cung cấp cho tình trạng được hỏi (kế hoạch ngưỡng 5.000 cặp, 200 ms). Nếu P7 nạp nhiều
   nhà cung cấp vẫn một truy vấn mỗi nhà; thêm bộ lọc `supplier_item_code IN (...)` theo collation khi số mã hỏi nhỏ hơn rất nhiều số cặp, rồi so Python trên
   tập đã thu hẹp, giữ nguyên hợp đồng.

## 5. Trả lời từng câu hỏi của yêu cầu rà

1. **Migration, MySQL.** Cột sinh ảo cộng khóa duy nhất: đúng khuôn `tab_bom` (đã chạy), `NULL` không đụng nhau (đã đo ở bảng thử). Chạy lại được: kế hoạch có hai
   bước kiểm tồn tại và `lock_wait_timeout`; cần thêm N2 (ghim collation). Collation: số liệu ở N2. Lùi: nêu rõ bỏ bảng nếu có, không đổi bảng cũ, ổn.
2. **Luật 22 và duyệt.** Lưới cuối `uq_tab_psc_resolve` đủ để không bao giờ có hai cặp đã duyệt mơ hồ; vấn đề không phải đúng/sai mà là khóa chết giả (N1).
   Một mã bên họ trỏ nhiều mã của mình: chặn đúng ở cả duyệt từng và cả lô; khác tình trạng không đụng nhau đúng thiết kế.
3. **Hàm đổi mã.** Chữ ký `resolve_supplier_item(db, supplier_id, supplier_item_code, stock_condition=1)` khớp tệp 01 mục 4.7 và 11.6; tình trạng 4 tra như 1 và
   2, 3 không lùi: nhất quán với *bảng chỉ nhận 1, 2, 3*; lý do `empty_code`, `pending_only`, `not_found`, `ambiguous`, `bad_condition` đủ cho Kho; số truy vấn cố
   định (một). Chỉ thiếu gợi ý 1.
4. **Quyền.** Không thêm khóa là hợp lý (tệp 01 mục 9, 15.1 điểm 3, 12); `require_any` cộng `scope_pairs` đúng: `scope_condition` trả `false()` khi không grant
   và `None` khi thấy tất cả, nên HỢP cho kết quả đúng (cả hai PUBLIC). Phạm vi ghi bằng `get_scoped(..., "product", ..., "write")` an toàn. Điểm sửa: N4, N5.
   B07 không đụng (không entity mới); đếm 97 giữ. Che dữ liệu theo quyền: không cần (không công thức, không tiền).
5. **Chặn xóa.** Đã kiểm mã thật: `supplier/service.count_references` đã có nhánh `if supplier_id` nên thêm một dòng đủ; nút xóa, xóa nhiều
   (`controller.py` dòng 87), CSV (dòng 191, hạ ngưng) và `supplier_revert_blockers` (`product_import_hooks.py` dòng 91) đều đi qua hàm này. Dòng *xóa* Excel của
   nhà cung cấp hiện không có `before_delete` (xác nhận `catalog_import.py` dòng 308 đến 329 và 555): quyết 15 đúng và cần thiết. Mã: `product/service.count_references`
   có nhánh `if product_id` cho cả năm đường. Đơn vị: khuôn `bom/references.py` đúng; `rg.register` NỐI thêm nên không đè khai báo P4. Trong repo **không có**
   đường *gộp* nhà cung cấp hay mã. Đổi đơn vị tồn: `_check_unit_change_allowed` thoát sớm khi `old_id` trống nên *trống sang có luôn được* đúng; thêm một lời gọi sau
   kiểm tồn ổn (nhập muộn, chỉ chạy khi đổi thật).
6. **Nhật ký che, input limit, xếp cột.** Không che là đúng. Input limit: đủ `max_length` và `le` đúng độ rộng `DECIMAL(18,6)`; chỉ N3 (ghép `note`). Xếp cột: khóa
   phụ `id`, ô trống xuống cuối, khóa lạ 422 đủ; ghi cả cột xếp theo `status` qua `core/code_rank_sql.py` (đã nêu).
7. **Ca kiểm thiếu so với C22 và SQLite xanh giả.** C22 đủ bốn vế; còn thiếu: ca *hai mã khác nhau cùng nhà cung cấp cùng lúc duyệt đều phải 200* (N1), ca
   collation `Đ`, U+200B và ghim collation (N2), ca `note` đầy 500 rồi ngưng (N3), ca vai `dept_head` (N4), chuỗi BB-4 (N5). SQLite xanh giả được khai rõ ở mục
   (S)/(M) và có ca (M) cho khóa, cột sinh, collation: tốt.
8. **Dữ liệu thật không chép.** Mã giả số 9, `NGC9001`, `NCC9002`, mã bên họ `A-001`... : đúng luật; kế hoạch cấm chép khối `supplier_codes` của tệp mẫu. Đạt.
9. **Hai đầu migration khi gộp `erp-v2`.** Đủ: nêu `alembic heads` trước commit và bản gộp. Bổ sung: `erp-v2` đi `sanpham811` rồi `stock812` rồi `stock813`; nhánh này đi
   `phaply812` rồi `dinhmuc814` rồi `mancc815`, nên sau gộp cần **một** bản gộp hai đầu `stock813`, `mancc815` (không cần đổi `down_revision` của `mancc815`). Không tệp nào
   của `stock812`/`813` chạm bảng nhà cung cấp, mã hay đơn vị của P5.

## 6. Điều đã đối chiếu và đúng

- Số khóa chính, khóa ngoài RESTRICT, chỉ mục tự dựng cho `product_id` (nhờ `uq_tab_psc_default`), `supplier_id` (nhờ `uq_tab_psc_pair`), `supplier_unit_id` (MySQL tự tạo).
- Hệ số tự tính đúng chiều: bên họ Kg (1000), đơn vị tồn Gram (1) cho 1000, tức *1 đơn vị họ = 1000 đơn vị mình*; hệ số đơn vị là `DECIMAL(24,10)` nên thương
  số làm tròn 6 số lẻ không tràn `DECIMAL(18,6)` ngoài trường hợp đã nêu (ra 0).
- Không đụng `permissions.py`, `scoping.py`, `seed.py`: giữ bài đếm khóa và BB-1..BB-3.

## Câu hỏi chưa rõ

1. Anh Được có chấp nhận mọi Trưởng phòng và Quản lý công ty đọc được cặp mã (N4), hay muốn khóa riêng ngay từ P5?
2. Nên chọn (a) lọc theo mã hay (b) khóa tên theo nhà cung cấp cho N1? Khuyến nghị (a) vì khóa chết chỉ còn khi cùng mã, đúng chỗ khóa duy nhất cần.

**Status:** DONE_WITH_CONCERNS
**Summary:** Cho đi tiếp sau sửa kế hoạch; không có điểm chặn. Năm điểm nên sửa (N1 khóa chết giả khi duyệt, đã đo; N2 collation ghim và hướng sai khác ghi ngược;
N3 `note` tràn 500; N4 phạm vi người đọc rộng hơn kế hoạch nói; N5 BB-4 đếm chuỗi theo tệp controller) và sáu gợi ý. Database tạm `rv_p5_probe` đã xóa; không sửa kế
hoạch, không commit.
**Concerns/Blockers:** N1 là điểm đáng chú ý nhất vì ảnh hưởng thẳng lúc P7 duyệt cả lô; còn lại sửa chữ và ca kiểm.
