# Rà mã P5 Sản phẩm: mã theo nhà cung cấp (duoc-CR-815), đợt A + B

Ngày 12/12/2026. Người rà: agent độc lập. Phạm vi: mã chưa commit trên nhánh `feature-product`. Không sửa mã, không commit.

## Kết quả chạy

| Việc | Kết quả |
|---|---|
| `pytest test/backend/test_san_pham_p5_*cr815.py --timeout=120` | 138 xanh, 1 skip |
| Bài canh: `test_canh_do_dai_o_chu_cr538`, `test_bo_ma_hanh_dong_cr358`, `test_dong_bo_giao_dien_v2`, `test_pham_vi_khai_du_b07`, `test_chot_xoa_danh_muc_*`, `test_san_pham_p1_xoa_va_trang_thai_cr809`, `test_san_pham_p4_xoa_va_bang_cr814`, `test_nhat_ky_lop_may_cr312` | 249 xanh, 1 skip |
| `ruff check app` | 0 lỗi |
| `alembic heads` | một đầu `mancc815` |
| `kiem_tai_lieu.py` | 0 lỗi mới |
| Kiểm ký tự: ngoặc kép góc, emoji, dữ liệu thật | không có; dữ liệu giả `ZZP5*`, `NGC9001`... |
| MySQL, DB tạm `rv_p5_r` (đã xóa), `kiem_san_pham_p5_mysql write --skip-lock-wait` | Migration, collation, ca 1, 1b, 2, 3, 5, API, đối chứng: đạt. Ca 4 lệch 8/8 **do DB tạm dựng từ bản chép `procurement` đang ở `phaply812`, thiếu bảng `tab_bom*`** (xóa mã đếm `BomLine` nên 500). Tạo thêm `tab_bom*` rồi chạy lại ca 4: đạt 8/8. Không phải lỗi mã P5 |

## Chặn

Không có.

## Nên sửa

**N1. Duyệt lô lặng lẽ bỏ id không có, trái "cả lô hoặc không gì" (quyết 18, tài liệu API).**
`backend/app/modules/product_supplier_code/action_controller.py:46-49`: `allowed` lấy từ truy vấn `id IN (...)` nên id không tồn tại (hay ngoài phạm vi) bị loại TRƯỚC khi vào `approve_pairs`; nhánh `Không có cặp mã id N` ở `approve_service.py` thành mã chết qua đường API. Đã chạy thử: `POST /approve {"ids":[<id thật>, 999999]}` ra **200, duyệt 1 cặp, không báo 999999**. Bài `test_san_pham_p5_api_cr815.py:107` chỉ thử `[999999]` đơn lẻ (ra 400 vì danh sách rỗng sau lọc, câu báo sai: "Duyệt từ 1 đến 500 cặp"), nên xanh giả. Tài liệu `api.md` mục "Cặp mã nhà cung cấp" viết ngược hành vi này.
Sửa: bỏ lọc `allowed` ở controller, chuyển id ngoài phạm vi / không có thành lỗi trong service: truyền thêm `allowed` làm tham số (`approve_pairs(db, ids, user_id, allowed=None)`), id không thuộc `allowed` hoặc không có thì cùng đưa vào `errors` với câu `Không có cặp mã id N` (không lộ id có thật hay không). Thêm ca `[id thật, 999999]` ra 400 và id thật vẫn `PENDING`.

**N2. Chặn đổi đơn vị tồn đọc thường, vấp ảnh chụp REPEATABLE-READ của MySQL (cùng nhóm bẫy "khóa rồi đọc thường").**
`unit_guard.py:15-17` (`count_open_pairs`) là `SELECT COUNT` thường, gọi trong `before_flush` TRƯỚC khi UPDATE xin khóa dòng mã; ảnh chụp của yêu cầu đã lập từ lúc đọc quyền. Người khác `create_pair` rồi commit trong khoảng đó thì lượt đổi đơn vị không thấy cặp. Đã dựng trên MySQL: phiên A đọc (ảnh chụp), phiên B thêm cặp rồi commit, phiên A đổi `stock_unit_id` và commit ra **thành công** (đối chứng không có ảnh chụp cũ: 400 đúng). Cặp mới mang hệ số tính theo đơn vị cũ, mất chặn quyết 13. Cửa sổ hẹp (mili giây) nhưng hậu quả là Kho nhận sai số, và cùng khuôn mọi chỗ P4/P5 đã sửa.
Sửa: `.with_for_update(read=True)` (khóa chia sẻ, đọc bản mới nhất) trong `count_open_pairs`, hoặc dùng `fresh_rows` đếm. Có thể bắt khóa chết 1213 thành 409 (đã có `flush_or_conflict` nếu đẩy qua `ws`; ở `before_flush` thì lỗi bay lên: kiểm khi thử). Thêm ca (M) hai phiên vào `kiem_san_pham_p5_mysql_dong_thoi.py` (đổi đơn vị song song thêm cặp: không ra "đổi được mà còn cặp chưa ngưng").

## Gợi ý

**G1. Nhập Excel Đơn vị tính không có `before_delete`**: dòng xóa đơn vị còn cặp mã bị khóa ngoài RESTRICT chặn và bắt bằng `except Exception` (`catalog_import.py:~560`), kết quả đúng nhưng câu báo chung "có thể đang được tham chiếu". Chấp nhận (hành vi cũ của mọi danh mục); ghi lại để P9 / sổ chặn xóa sau này.

**G2. Duyệt không kiểm mã ngưng, nhà cung cấp ngưng.** Đã chạy: duyệt cặp của nhà cung cấp `is_active=False` ra 200. Phù hợp quyết 14 (chỉ kiểm lúc đặt mới, mở lại), nhưng cặp đã duyệt của mã / nhà cung cấp ngưng vẫn được `resolve` trả `SupplierItemMatch`. Cảnh báo `product_stopped` / `supplier_inactive` chỉ ở chi tiết. Hợp đồng đã đưa `product_biz_status` cho Kho; nên ghi thêm một dòng vào mục 11.6 để Kho K3 tự báo, không để lọt im lặng. Hàm đổi mã chưa trả cờ nhà cung cấp ngưng (Kho đã biết nhà cung cấp vì tự truyền `supplier_id`).

**G3. Câu lỗi duyệt có mã của cặp khác** (`approve_service.py`, `đã trỏ mã {prod_code} (cặp id ...)`) lộ mã sản phẩm của cặp ngoài phạm vi người duyệt. Hiện `product` và `supplier` đều `PUBLIC` nên không thật sự rò; nhớ xét lại nếu `product` có phạm vi thật.

**G4. Sửa cặp ĐÃ NGƯNG được phép đổi mã bên họ** (đã chạy: 200, vẫn ngưng). Không hại, nhưng nên ghi ở `api.md` hay chặn nếu P9 muốn cặp ngưng là bất biến.

**G5. Thứ tự khóa**: `lock_rows` dùng `ORDER BY id FOR UPDATE` nhưng InnoDB khóa theo thứ tự quét chỉ mục đã chọn (có thể `uq_tab_psc_default`, không phải khóa chính), nên "id tăng" không bảo đảm tuyệt đối. Chạy 25 vòng duyệt cả bộ song song ngưng mặc định: không ra 1213 (chỉ 400 hợp lệ vì cặp đã ngưng). Chưa thấy lỗi; chỉ ghi nhận, 409 đã có đường lùi.

**G6. Thay đổi lạ trong cây làm việc**: `test/backend/test_nhan_su_ncc_b03.py` có sửa (thêm `is_processor`, `is_internal` vào hàm dựng) không thuộc P5, tham chiếu duoc-CR-809. Soát có phải của việc khác trước khi `git add` (luật: chỉ thêm đúng tệp của mình).

## Đối chiếu từng mục yêu cầu

- **Luật 22, mặc định**: đúng. Dòng đầu chưa ngưng thành mặc định; ngưng, xóa mặc định thì cặp đã duyệt `id` nhỏ nhất nhận cờ, rồi chờ duyệt (`promote_next_default`, flush tách để khỏi vướng `uq_tab_psc_default`); mở lại nhận cờ khi bộ chưa có; không có đường nào ghi `is_default` mà bỏ qua khóa duy nhất. Cột sinh không bao giờ gán.
- **Duyệt**: cả lô hoặc không gì đúng với cặp có mặt (trừ N1); trùng trong lô, trùng cặp đã duyệt khác mã, mã rỗng, đã duyệt bỏ qua, đã ngưng 400: đúng. Khóa gộp một câu theo lô cộng cặp đã duyệt cùng mã (lọc chữ mã thô nhờ collation ghim); lưới `uq_tab_psc_resolve` bắt người duyệt sau (ca 1 đo 200/400, đối chứng bỏ khóa ra 2 cặp).
- **`resolve_supplier_item(s)`**: chữ ký khớp tệp 01 mục 4.7, 11.6; tình trạng 4 tra như 1, 2 và 3 không lùi; `ambiguous` đếm mã của mình khác nhau (`len({r[1] for r in approved}) > 1`) chứ không đếm dòng; lý do `empty_code | pending_only | not_found | ambiguous | bad_condition`; hệ số và đơn vị đúng chiều `lượng của mình = lượng bên họ x hệ số`. Một truy vấn cho cả lô; không khóa, không ghi. Không sai nghiệp vụ.
- **Hệ số, đơn vị**: dải DECIMAL(18,6), 6 số lẻ, `NaN`/`Inf`, ra 0 hay quá lớn đều 400/422; tự tính chỉ khi cùng nhóm vật lý; đổi đơn vị bên họ không gửi hệ số thì tính lại, không tính được thì giữ hệ số cũ (hợp lý).
- **Đồng thời**: mọi đường ghi qua `write_tx` (1213/1205 thành 409, lỗi khác rollback), `flush_or_conflict`, `commit_or_conflict`; không có `db.flush()` / `query.delete()` trần. Đọc quyết ghi là `fresh_rows` / `lock_rows` (populate_existing). Chạy 8 ca MySQL: không 500, một mặc định, không mồ côi. Chỗ thủng duy nhất là N2.
- **Migration**: viết tay, chạy lại được (bước 1 tạo bảng, bước 2 bù chỉ mục và sửa collation), `lock_wait_timeout=60` ngay đầu, không `raise` sau DDL (cờ dừng chỉ do biến môi trường kiểm), downgrade bỏ qua khi chưa có bảng, một đầu `mancc815` trên `dinhmuc814`. Đã chạy lên / lùi / lên / dừng giữa chừng / collation sai trên MySQL 8.0: đạt. Lưu ý khi gộp `origin/erp-v2` (đã có `stock812`, `stock813`): sẽ có hai đầu, cần bản gộp như P4 (plan đã ghi).
- **Bảo mật, phạm vi**: đọc `require_any(bom.read, supplier.read)` cộng `pick_read_entity` (BB-4 đếm chuỗi trong từng tệp controller, đạt); ghi `product.write`, duyệt `product.approve` (403 thiếu quyền, có test); `get_scoped` trước mọi đường theo id; schema `extra="forbid"` nên không tự gán `status`, `is_default`, `approved_*`. Không rò dữ liệu nhạy: bảng không có tiền, công thức.
- **Input limit**: mã 100, tên 255, ghi chú 500, ghi chú ngưng 200 (ghép quá 500 là 400, đo MySQL không 500), duyệt 500 id, `page_size` 200, lọc chữ có `max_length`; bài `test_canh_do_dai_o_chu_cr538` đã khai.
- **Xếp cột**: toàn bộ qua `build_blank_last_order` + `with_stable_tiebreak`, khóa lạ 422; `status`, `stock_condition` theo số cũng là dòng đời / thứ tự nhãn. Đạt.
- **Chặn xóa**: mã (`product.service.count_references`, theo id, mọi trạng thái), nhà cung cấp (`supplier.service.count_references`, kể cả Excel `before_delete` mới và hoàn tác lô), đơn vị (`references.py` đăng ký nối vào sổ `unit`, kéo `unit_rules`): đạt; có bài `test_san_pham_p5_xoa_va_khoa_cr815`.
- **Bài kiểm xanh giả**: SQLite phân biệt hoa thường và bỏ khóa dòng, nên bài ghi khóa chỉ bắt chuỗi SQL; phần MySQL do tập `kiem_san_pham_p5_mysql*.py` gánh (có đối chứng ĐỎ đúng chỗ). Điểm yếu đã nêu: N1 (bài chỉ thử id đơn lẻ), N2 (không có ca đổi đơn vị song song). Các tập lệnh `kiem_*` từ chối ghi DB không tiền tố `sp_p5_` / `rv_`, có kiểm `--db == DB_NAME`.
- **Chuỗi, định danh**: định danh tiếng Anh, hàm là động từ, chuỗi người dùng tiếng Việt, không emoji, không ngoặc kép góc; `statuses.ts` khớp bộ mã (bài đồng bộ xanh). Mã rườm: không đáng kể (`_scoped_or_404` ở `action_controller.py` và `_writable_or_404` ở `controller.py` trùng nhau, cố ý vì BB-4 đếm theo tệp).

## Câu mở: có cần đường HTTP cho `resolve`?

**Không cần ở P5.** Người gọi duy nhất là Kho K3 (cùng tiến trình, đã dùng pattern gọi hàm như `explode_bom` của P4), không có giao diện nào cần đổi mã bên họ trước P7/P9; thêm đường HTTP là thêm mặt phơi bày (một đường nhận 500 mã, đọc phạm vi theo hai khóa) mà không có người dùng. Khi P7 nạp tệp hay P9 cần "thử đổi mã" thì thêm `POST /resolve` mỏng gọi đúng `resolve_supplier_items`, gác như đường đọc (`require_any`), trần 500 mục. Hiện quyết 1 + `api.md` đã ghi "không có đường HTTP", giữ nguyên.

## Câu chưa rõ

1. N1: muốn id ngoài phạm vi báo cùng câu với id không có (không lộ tồn tại), hay báo riêng? Đề xuất cùng câu.
2. G2: Kho K3 có muốn `resolve` trả thêm cờ `supplier_inactive` không, hay Kho tự tra?

**Status:** DONE_WITH_CONCERNS
**Summary:** Mã P5 đúng nghiệp vụ ở luật 22, duyệt, `resolve`, migration, chặn xóa và phạm vi; 138 bài P5, 249 bài canh, ruff, MySQL (DB tạm `rv_p5_r`, đã xóa) đều đạt. 0 Chặn, 2 Nên sửa, 6 Gợi ý.
**Concerns/Blockers:** N1 (duyệt lô bỏ lặng id không có, trái "cả lô hoặc không gì", tài liệu viết ngược) và N2 (chặn đổi đơn vị tồn đọc thường, lọt dưới ảnh chụp REPEATABLE-READ, đã tái hiện trên MySQL) nên sửa trước khi commit.
