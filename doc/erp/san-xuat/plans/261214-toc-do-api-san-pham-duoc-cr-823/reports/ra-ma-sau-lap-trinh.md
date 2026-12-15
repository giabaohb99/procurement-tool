# Rà mã độc lập duoc-CR-823 (sau lập trình)

Phạm vi: bước 1 (lọc số), 3 (tìm một LIKE, nối hoãn, with_total), 4 (giao diện), 5 (đệm danh mục Redis). Nhánh `feature-product`, chưa commit. Đối chiếu `bao-cao-do.md`, `de-xuat.md`, `bao-cao-sua.md`.

## Kết quả chạy

- pytest 808 passed / 5 skipped: `*cr823*`, b07, bất biến phạm vi, cr358, cr538 (3 tệp), P1-P4, `test_search_product_cr069`. Không lọc `-k`.
- ruff `app`: 2 lỗi F401, cả hai ở `stock/stock_matrix.py`, `stock/warehouse_schema.py` (không thuộc CR-823, không nằm trong diff).
- `tsc --noEmit`: đúng 1 lỗi cũ (`packaging-bom-import-button.tsx`, tệp chưa theo dõi, không thuộc CR này). eslint các tệp sửa: sạch. vitest `production shared/crud shared/data-table inventory procurement/api`: 115 tệp, 1080 bài xanh.
- MySQL thật, DB tạm `rv_cr823` (đã xóa): `alembic upgrade head` từ trống tới `cr823stxt` chạy được; `alembic heads` = 1 đầu (`cr823stxt`, `down_revision=gopfv821` đúng). Sắp xếp nối hoãn vs truy vấn cũ: 10 cột x 2 chiều x 4 trang offset, dữ liệu có trống/trùng/khoảng trắng/`_`/`%`/`Đ`: 0 lệch. Tìm `a_b`, `_x`, `50%`, `%`, `a%b`, `Đá`: đúng tập, mã chứa `_` vẫn tìm được. Backfill: sửa 7 dòng lệch, chạy lại 0.

## CHẶN

Không có.

## NÊN SỬA

### S1. Đệm danh mục tăng phiên bản sớm / làm mất dấu khi có savepoint
`backend/app/core/catalog_read_cache.py:127-143` (`_after_commit`, `_forget`). SQLAlchemy 2.0.35 bắn `after_commit` / `after_rollback` cả khi nhả / hủy `begin_nested()`. Đã chứng minh bằng thử trong container (SQLite, tệp tạm đã xóa):
- Nhả savepoint (outer chưa commit) -> `bump_version('unit')` chạy ngay, set dirty bị `pop`. Người đọc chen giữa thấy dữ liệu CŨ rồi ghi vào khóa phiên bản MỚI, tồn tại tới 60 s sau commit thật.
- Ghi dòng ở outer rồi một savepoint khác rollback -> `_forget` xóa dấu của dòng outer; commit thật KHÔNG tăng phiên bản (kết quả thử: `final bumps ['unit']` chỉ một lần, của savepoint).
Đường dính: `import_tool/catalog_import.py:560/674/712` (mỗi dòng một savepoint, nhập đơn vị / phân loại / thương hiệu bằng Excel), `product_attribute/standard_seed.py:112/134`. Hậu quả giới hạn bởi TTL 60 s nên không chặn, nhưng bài kiểm `test_rollback_does_not_bump` không bắt được vì không có savepoint.
Cách sửa (đã kiểm: trong `after_commit` `session.in_nested_transaction()` là True khi nhả savepoint, False ở gốc):
```python
def _after_commit(session):
    if session.in_nested_transaction():
        return
    ...
def _forget(session, *args):
    if session.in_nested_transaction():
        return          # hủy savepoint: giữ dấu, tăng thừa vô hại
    session.info.pop(_DIRTY_KEY, None)
```
Thêm bài kiểm: ghi một dòng trong `begin_nested()`, nhả, rồi đọc: phiên bản chưa đổi trước commit gốc; ghi + savepoint rollback + commit: vẫn tăng.

### S2. Tạp lẫn CR khác trong diff chưa commit
Không thuộc CR-823 nhưng đang nằm trong cây: `.gitignore`, `backend/requirements.txt` (defusedxml), `import_tool/{controller,model,service}.py` (PRODUCT_MASTER = 25), `frontend-v2/.../import-meta.ts`, `backend/CLAUDE.md`, `production_data_loader/`, `kiem_san_pham_p7_mysql.py`: đều của CR-822 (P7). Riêng `doc/tai-lieu-ky-thuat/change-log.md` có CẢ dòng CR-822 và CR-823 trong cùng một hunk. Khi commit CR-823: `git add` đúng tệp, `git add -p` cho `change-log.md`, KHÔNG kéo `import_tool`/`requirements.txt`/`.gitignore`. Lưu ý `defusedxml` trong requirements làm đổi image khi deploy: tách riêng.

### S3. Docstring migration trỏ bài kiểm không tồn tại
`backend/migrations/versions/cr823stxt_dung_bu_search_text_san_pham.py:11` ghi `test_san_pham_cr823_tim_chu_mot_like.py`; tệp thật là `test_san_pham_cr823_loc_va_xep.py` (`test_backfill_migration_fixes_drifted_rows_and_is_rerunnable`). Sửa tên tệp trong docstring.

## GỢI Ý

- G1. `catalog_read_cache.py:73` `_client()` dựng `redis.Redis.from_url` MỖI lượt (không tái dùng pool): mỗi yêu cầu đệm mở kết nối TCP mới, 2-3 lệnh. Giải thích một phần vì đo "độ trễ gần như không đổi" ở mục 3.4 báo cáo sửa. Giữ một client mức mô-đun (kèm cooldown hiện có) rẻ hơn. Cùng mẫu với `customs/read_cache.py`, nên không chặn.
- G2. Khóa đệm `attribute` không theo dõi `tab_unit`, mà đầu ra có `unit_name`: đổi tên đơn vị -> tính chất hiện tên cũ tới 60 s. Thêm `tab_unit` vào nhóm `attribute` (một nhóm có thể có nhiều bảng; bảng `unit` vẫn bump nhóm `unit`) nếu muốn nhất quán; hoặc chấp nhận bằng TTL.
- G3. Đọc phiên bản trong cùng REPEATABLE READ: `require()` đã mở snapshot trước khi `cached()` đọc phiên bản. Nếu ghi + tăng phiên bản chen giữa, dữ liệu cũ vào khóa mới (cửa sổ vài ms, TTL chặn). Chấp nhận được; ghi chú vào docstring.
- G4. Khóa đệm gồm cả tham số lạ (`request.query_params.multi_items()` toàn bộ): người đã đăng nhập gửi `?x=<ngẫu nhiên>` sinh khóa Redis vô hạn (mỗi cái 60 s). Lọc theo whitelist tham số (page, page_size, sort_*, cột lọc) hoặc chặn độ dài khóa. Rủi ro thấp (công cụ nội bộ).
- G5. Tìm chữ: `search_text` cắt 1.200 ký tự, trước đây 4 LIKE cũ tìm được cả đuôi dài. Thực tế sáu trường ngắn nên không xảy ra; ghi nhận. `%`/`_` nay là chữ thường (đã ghi ở `bao-cao-sua.md` mục 3.2).
- G6. FE: đường dẫn lưu sẵn `?is_active=true` của ô lọc nhanh "Trạng thái" cũ không còn tác dụng (ô nay là `biz_status`). Chỉ ảnh hưởng URL cũ đã lưu.
- G7. FE `listStaleTime: 60s` của danh sách sản phẩm: sản phẩm ghi từ nơi khác (nhập Excel ở màn Hệ thống, người khác sửa, loader P7) không làm mới danh sách đã ở bộ nhớ trình duyệt, tới 60 s. Chấp nhận; chỉ `useCrudSave/Delete` invalidate.
- G8. P04 p95 90,5 ms (lần hai 96,3) sát ngưỡng 100 ms, nhiễu máy; P12 `page_size=5000` xấu hơn ~10% (`IN` 5.000 id): không đáng lo vì FE trần 100, nhưng `dossier-reference-sources.ts` và `useCrudSourceOptions` gọi `/api/products?page_size=1000`: kiểm một lần nếu còn dùng.
- G9. Tệp `test_san_pham_cr823_loc_va_xep.py` 248 dòng, `catalog_read_cache.py` 166: dưới/gần trần 200 (test không bắt buộc).

## Đối chiếu từng trọng tâm

1. Lọc: từng tham số đúng (test parametrize ~40 ca + 15 ca 422 gồm tiêm SQL, chữ số Unicode toàn chiều rộng, quá 19 chữ số, quá 50 giá trị). `0` là giá trị thật, `-1` = IS NULL chỉ ở 3 cột khóa ngoài. `item_group` khớp bằng; mất xử lý số nhiều `item_groups`/`item_roles` cũ của `apply_filters`: `item_roles` được giữ lại ở `list_filters`, `item_groups` không có ai gọi (grep FE v1/v2 + backend: 0). `validate_item_role_params` vẫn chạy TRƯỚC `has_item_role_param` nên `item_role=,` hay `-` ra 422, không âm thầm bỏ lọc mặc định Thu mua. Người gọi `/api/products`: 3 ô chọn mã v2 (nay `with_total=false`, không đọc `total`), danh sách CRUD v2, v1 (`ProductPicker`, `Inventory.tsx`, CRUD `products`, không gửi tham số đổi nghĩa), `dossier-reference-sources`; không có công cụ AI/MCP/import gọi đường này (đi service riêng). `product` khai PUBLIC; B07 + bất biến phạm vi xanh; xuất CSV vẫn `apply_scope(..., "export")`.
2. Sắp xếp: thứ tự giữ nguyên (MySQL thật + SQLite), không lặp/mất dòng; `with_total=false` chỉ do ô chọn gửi, xuất CSV đi đường riêng.
3. `search_text`: dựng ở `before_flush` cho mọi đường ORM (import, seed, P7 sẽ đi ORM); SQL thô `update_invoice_name.py` bù bằng migration + `rebuild_product_search_text.py`. Migration: không DDL, đọc theo lô 1.000 theo `id`, chạy lại 0 dòng, đầu duy nhất, một giao dịch (60.000 dòng ~ vài giây, chấp nhận; nếu muốn nhẹ hơn thì commit từng lô).
4. Đệm: xem S1, G1-G4. Đúng: `require()` trước đệm; chỉ entity PUBLIC (`unit`, `item_group`, `product`(thương hiệu), `supplier`) hoặc `attribute` (require `product.read`, PUBLIC); không đệm thẻ/chi tiết bản/bung/where-used/lịch sử/stats/nơi được phép (bài canh soi mã); Redis chết: tính thẳng, nghỉ 10 s, không ném; khóa chứa đường + toàn bộ tham số; chỉ MySQL (SQLite không đệm).
5. Giao diện: `useCrudList` / `CrudTab` / `CrudConfig` chỉ THÊM trường tùy chọn (không phá API công khai); prefetch chỉ danh sách bản (`bomApi.list`), không gọi chi tiết (formula_view), tab chỉ hiện khi có `bom.read`; `prefetchQuery` dùng cùng khóa/`staleTime` với `useProductBoms`. Ba tệp procurement/inventory chỉ đổi kiểu trả về sang `PickerResult` + cờ; không chỗ nào đọc `total`. Ô lọc `item_group_id` ẩn khi thiếu `item_group.read`; giá trị chọn gửi id số, `all` là chuỗi riêng nên id 0 không bị nuốt.
6. Số đo `bao-cao-sua.md` khớp nhận xét thực tế (số SQL 3 -> 4, P12 xấu hơn, P04 sát ngưỡng, 20 luồng chưa kiểm: đã tự ghi). Đệm gần như không đổi độ trễ: xem G1.
7. Quy ước: kebab-case, tiếng Việt, không emoji / ngoặc kép góc (đã grep diff). Docstring tiếng Việt cho đường mới.
8. Bài kiểm: thứ tự và `LIKE` đã đối chiếu thêm trên MySQL thật (0 lệch). `test_cache_off_on_sqlite_without_patch` giữ SQLite không đệm nên không có false green giữa hai DB; chỗ chưa có bài là savepoint (S1). `_ALLOWED` thêm `kiem_toc_do_san_pham_cr823_du_lieu.py`: hợp lý (SQL trần có cổng tên DB `rv_perf_*` / `sp_perf_*`, từ chối `procurement`).
9. Dữ liệu thật: không thấy (mã giả `ZZPERF*`, không tên / email / mật khẩu trong các tệp CR-823).

## Câu hỏi còn mở
- Có muốn sửa S1 trong cùng CR hay để CR sau? (sửa ~6 dòng + 2 bài kiểm).
