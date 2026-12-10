# Rà độc lập cổng 2: kế hoạch P1 phần Sản phẩm (duoc-CR-809)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 10/12/2026 | Agent rà (code-reviewer) | Hiệu lực | duoc-CR-809-san-pham-p1-ma-don-vi-thuong-hieu |

Đối tượng rà: `plan.md`, `phase-01-du-lieu.md`, `phase-02-man-hinh.md`, `phase-03-kiem-thu.md` bản 0.1. Mã nguồn đối chiếu:
`erp-v2` `45ed27a11`; MySQL local `procurement` (dev) và `prod_snap`, chỉ đọc.

Căn cứ: tệp 01 bản 1.2 (mục 4.0 đến 4.3, 4.7, 5, 8, 9, 10.2, 11), tệp 03 (A2, A10 đến A13, C1 đến C6, C20, E1 đến E8),
README phần Sản phẩm, luật repo. Hai điểm chủ dự án đã chốt (`tab_product` là bảng mã; `legal_name_id` không khóa ngoài ở
P1) không bị coi là lỗi.

**Kết luận: Đạt sau khi sửa các mục Chặn.** Kế hoạch bám thiết kế tốt, đo hiện trạng đúng (đã đo lại khớp: 6.881 mã, 6.420 trống
đơn vị, 380 mã `NL`, 678 mã phân loại không khớp trên `prod_snap`), danh sách tám đường ghi, năm đường xóa, các đường đọc phải
lọc / không lọc đều đúng với mã thật. Còn hai điểm sẽ làm hỏng chạy thật (khởi động prod và nhập Excel), phải sửa kế hoạch
trước khi lập trình.

## 1. Số đo kiểm lại

| Điều | Kết quả (`prod_snap`) | Ý nghĩa |
|---|---|---|
| Mã bị ẩn khỏi Thu mua ngay sau điền lùi | **0** (điền lùi chỉ cho ra loại 0 hoặc 2) | E1 không đổi gì lúc gộp, đúng mục 4 của `plan.md` |
| Trùng tên đơn vị sau `fold` | 0 (cả dev và prod) | Nhánh gộp trùng không có dữ liệu để thử thật (xem N7) |
| Trùng tên phân loại sau `fold` | 0 | Bảng tra `fold(name) -> id` không mơ hồ ở dữ liệu hiện có |
| Mã **bị đổi chữ phân loại** khi điền lùi chép tên chuẩn | **1.122**: *Nhãn thùng* thành *Nhãn Thùng* (1.090), *Nhãn phụ* thành *Nhãn Phụ* (32) | Kế hoạch chưa ghi (xem N6) |
| Mã đổi chữ đơn vị | 0 | |
| Trôi dạt autogenerate sẵn có trên bốn bảng P1 (dev) | 0 trong 185 dòng trôi dạt (so bằng `compare_metadata`, không ghi tệp) | A10 dùng được cách `grep` của kế hoạch |
| Độ dài tối đa của sáu cột nguồn cộng lại | 1.125 ký tự lý thuyết | `search_text` 1.200 đủ |

## 2. Chặn (phải sửa kế hoạch trước khi code)

### B1. Migration chạy lúc khởi động prod: lỗi giữa chừng làm API khởi động lặp chết

- `backend/start.prod.sh:2` có `set -e`, dòng 41 gọi `command.upgrade(cfg, "head")`: migration ném lỗi là container `api`
  không lên.
- MySQL tự commit sau mỗi câu DDL. Kế hoạch (phase-01 mục 4) chạy bước 1 tạo `tab_product_brand`, bước 2 thêm cột `tab_unit`,
  bước 3 **xóa dòng đơn vị bị gộp**, rồi mới tới bước 4 kiểm trùng và `raise` (điều tự quyết số 7). Nếu `raise` ở bước 4 (hay
  bất kỳ lỗi nào ở bước 5 đến 8), `alembic_version` chưa đổi nhưng bảng, cột, dữ liệu đã đổi; lần khởi động sau chạy lại bước 1
  thì vấp *Table already exists*, lặp chết mãi, phải sửa tay trên prod.
- Bản chụp `prod_snap` không thay được dữ liệu lúc deploy: `tab_unit.name` hiện **không unique**, người dùng tạo được *kg* bên
  cạnh *Kg* bất cứ lúc nào trước ngày gộp.

Sửa kế hoạch:
1. Bước kiểm trùng (dựng nhóm gộp và chứng minh sau gộp không còn trùng theo `GROUP BY name`) chạy **trước mọi DDL**, chỉ đọc;
   không chắc thì `raise` khi chưa đụng gì.
2. Mỗi bước DDL kiểm tồn tại trước (`inspect(bind)`: có bảng, có cột, có chỉ mục, có khóa ngoài thì bỏ qua) để chạy lại được
   sau một lần hỏng giữa chừng; ghi điều này vào docstring và thêm một ca (M): chạy `upgrade`, giết giữa bước 5, chạy lại.
3. Ghi trong `plan.md` mục 8 cách gỡ khi prod kẹt (lệnh xem `alembic_version`, câu kiểm trạng thái từng bước).

### B2. Nhập Excel danh mục sản phẩm: mã khác hoa thường làm hỏng cả lô

- `import_tool/catalog_import.py:614` gán `data[dedupe] = code`; dòng 616 tìm bản ghi bằng `Product.code == code` (MySQL
  `utf8mb4_unicode_ci` không phân biệt hoa thường); dòng 620 `setattr` **mọi** khóa của `data`, gồm cả `code`.
- Tệp có `thi0002` trong khi DB có `THI0002`: hôm nay cập nhật bình thường (và lặng lẽ đổi hoa thường của mã). Sau P1, luật
  *đổi `code` của mã đã lưu thì 400* (phase-01 mục 5.1, điều tự quyết 10) ném `HTTPException` trong `before_flush` ở
  `db.flush()` dòng 623, không có `try` nào bắt; `import_tool/tasks.py:96` đánh **cả lô FAILED** kèm traceback, kể cả lượt
  xem trước. Đây là đổi hành vi của đường ghi Thu mua đang chạy (trục 4).
- Cùng chỗ đó, mọi lỗi 400 khác của bộ đồng bộ (luật 3 đơn vị tồn, `brand_id` lạ) trên đường Excel cũng làm hỏng cả lô thay
  vì ghi lỗi từng dòng như khuôn của bộ nhập Excel.

Sửa kế hoạch: nhánh cập nhật của `catalog_import` **không gán lại khóa `dedupe`** (bỏ `code` khỏi vòng `setattr`), và bọc mỗi
dòng sản phẩm trong `begin_nested()` + bắt `HTTPException` thành lỗi dòng (`log(..., "sync_rejected", ...)`, đếm *bỏ qua*). Thêm
ca (S) vào C2 / C3: tệp Excel có mã viết thường và một dòng vi phạm luật 3, lô vẫn xong, dòng đó báo lỗi. Lưu ý ca mã viết thường
chỉ tái hiện được trên MySQL (SQLite so phân biệt hoa thường), nên ghi thêm một ca (M) trong `kiem_san_pham_p1_mysql.py`.

## 3. Nên sửa

| # | Vấn đề | Dẫn chứng | Đề xuất |
|---|---|---|---|
| N1 | Bộ nghe gắn ở lớp `Session` chạy cho **mọi flush của cả hệ thống**. Bước 2 của mục 5.1 *đọc DB một lần mỗi lượt* nếu viết thẳng sẽ thêm hai truy vấn vào mọi flush (duyệt, nhân sự, Celery...); nhập Excel flush từng dòng (`catalog_import.py:623`) nên 7.000 dòng thành 14.000 truy vấn thừa | `core/database.py:64-79`; `change_tracker.py:461-470` | Ghi rõ: thoát ngay khi `session.new/dirty` không có `Product`, `Unit`, `ItemGroup`; bảng tra để trong `session.info`, chỉ dựng lại khi có `Unit`/`ItemGroup` đổi |
| N2 | Lan tên phân loại làm đổi phạm vi Giá nguyên vật liệu: đổi tên phân loại *NL* trong danh mục sẽ đổi chữ của 380 mã; `material_scope.py:32,43` nhận nguyên liệu bằng `item_group == "NL"`, luật *NL thì loại 2* cũng theo chữ. Trước P1 đổi tên danh mục không đụng mã nên không có rủi ro này (E5, E6) | `packaging_cost/material_scope.py:32`; phase-01 mục 5.1 bước 1 | `unit_rules` có bản tương tự cho phân loại: chặn đổi tên phân loại mà `fold(name) == "nl"` (câu lỗi nêu lý do), thêm ca (S) |
| N3 | Đường xóa Excel và hoàn tác lô **không xóa dây ảnh**: mục 7 chỉ cho hai đường này gọi `ensure_deletable`, trong khi C1 và luật 1 mục 8 tệp 01 đòi dây ảnh đi theo ở cả năm đường | `catalog_import.py:519-531`, `:700-724`; phase-01 mục 7 | Khóa `before_delete` của adapter gọi `ensure_deletable` **và** xóa `FileLink` (tách phần đó khỏi `delete_product_with_links` thành hàm không gọi `db.delete`). Hoàn tác dùng hook sẵn có `revert_blockers` (`import_tool/service.py:234-241`) thay vì thêm khóa mới, để từ chối cả lượt kèm danh sách mã như khuôn ai-CR-169 |
| N4 | Router thương hiệu truyền `entity="product"` vào `make_crud_router`; `delete_item` gọi `reference_guard.ensure_deletable(db, entity, o)` với chính entity đó. Hôm nay `product` chưa đăng ký nên vô hại, nhưng mục 11.5 tệp 01 và docstring `reference_guard.py:4-6` đều định dời bộ đếm sản phẩm vào sổ chung; khi đó xóa thương hiệu sẽ đếm tham chiếu của **sản phẩm** theo `id` của thương hiệu | `core/crud.py:221`; phase-01 mục 3.4 | Thêm tham số `reference_entity` (mặc định bằng `entity`) cho `make_crud_router`, router thương hiệu truyền `"product_brand"`, bỏ `before_delete` thừa. Cùng lý do, `_label("product")` làm `/api/docs` ghi *Danh sách sản phẩm* cho `/api/product-brands` (luật mô tả API mục 3): cần nhãn riêng |
| N5 | Thứ tự lùi sai: mục 4 ghi *bỏ chỉ mục, khóa ngoài, 15 cột*. MySQL từ chối bỏ chỉ mục đang đỡ khóa ngoài (lỗi 1553) với `ix_tab_product_group_active_code`, `ix_tab_product_brand_role`, `ix_tab_product_stock_unit`. Chiều lên: thêm khóa ngoài trước chỉ mục thì MySQL tự đẻ chỉ mục ẩn, có thể còn sót thành chỉ mục trùng (A5) | phase-01 mục 4 | Lên: tạo chỉ mục rồi mới khóa ngoài. Lùi: bỏ khóa ngoài trước, chỉ mục sau. Script (M) in `SHOW INDEX FROM tab_product` để chứng minh không có chỉ mục tự đẻ |
| N6 | Điền lùi đổi chữ phân loại của **1.122 mã** trên prod (*Nhãn thùng*/*Nhãn phụ* thành tên chuẩn của danh mục). Không vỡ truy vấn SQL (so chữ không phân biệt hoa thường) nhưng là thay đổi người dùng thấy, nhật ký thay đổi không ghi (migration không qua ORM), và dòng YCMH mới sẽ chép chữ mới | Đo trên `prod_snap` (mục 1); `catalog/lead_time.py:27` đã ghi đúng hiện tượng này | Ghi vào mục 1 phase-01 và bảng *Khác với cách làm hiện tại* của `plan.md`; log số này ở bước 9 |
| N7 | Bài kiểm (S) chạy SQLite so chữ phân biệt hoa thường, nên ba chỗ sẽ **xanh giả** so với MySQL: (a) nhánh *nhóm theo `GROUP BY name` của MySQL* trong `merge_duplicate_units` không bao giờ chạy thử (prod không có trùng); (b) CSV chung tìm dòng có sẵn theo `Model.name == ...` (`crud.py:295-297`): trên MySQL dòng *kg* khớp *Kg* thành **cập nhật** (đổi hoa thường tên gốc, lan xuống mã), không phải *bỏ qua dòng* như C20 mong; (c) B2 ở trên | `core/crud.py:295-297`; phase-03 C20, A11 | Ca (M) trên database tạm: chèn *Kg/kg/KG *, *Lít/Lit*, *Đ...* rồi chạy `upgrade`; ghi rõ hành vi mong đợi của CSV khi tên khác hoa thường trên MySQL và kiểm bằng script |
| N8 | Mâu thuẫn về `legal_name_id`: điều tự quyết 12 và mục 3.1 ghi *không vào schema API*, mục 5.5 ghi `ProductOut` có `legal_name_id` | `plan.md` mục 6 dòng 12; phase-01 mục 5.5 | Chọn một; nếu trả ra thì sửa điều 12 |
| N9 | Bài canh BB-4 sẽ đỏ: `product/brand_controller.py` không gọi `apply_scope`/`get_scoped`/`scope_condition` trong tệp (mọi thứ nằm trong `make_crud_router`), phải có tên trong danh sách miễn trừ. Kế hoạch không liệt kê tệp bài canh này | `test/backend/test_pham_vi_luat_bat_bien.py:219`, `:432-453` | Thêm vào danh sách *Sửa* của mục 10 và lý do miễn trừ (PUBLIC qua `make_crud_router`) |
| N10 | Đường Excel đơn vị đi vòng luật đơn vị: adapter chỉ có mã, tên, hoạt động nhưng **đổi tên** một đơn vị có sẵn sang tên đã có sẽ vấp `uq_tab_unit_name` ở `db.flush()` (`catalog_import.py:623`), không ai bắt, cả lô FAILED. Kiểm trùng `natural_key` (dòng 634) chỉ chạy ở nhánh tạo mới, và so bằng collation chứ không bằng `fold` | `catalog_import.py:325-334`, `:616-643` | Adapter `UNIT` thêm `apply_row` hoặc hook kiểm gọi chung hàm `fold` của `unit_rules`, cả nhánh sửa lẫn tạo; lỗi thành lỗi dòng |
| N11 | `factor_to_base` chỉ có `gt=0`: `Numeric(24,10)` nhận tối đa 14 chữ số phần nguyên, 10 chữ số lẻ; số lớn hơn là MySQL 1264, trả 500 (luật trần đầu vào) | phase-01 mục 3.2; `.claude/rules/backend-input-limits.md` | `Field(gt=0, le=10**13, max_digits=24, decimal_places=10)` và ca (S) `ValidationError` |
| N12 | Các chỗ đang gọi `/api/products` mà theo mục 11.1 phải *truyền tham số để thấy mọi loại* chưa được ghi lại để phần sau nhận: ô chọn mã của Kho v2 `inventory/api/inventory-catalog-api.ts:50`, ô tham chiếu Hồ sơ `dossier/types/dossier-reference-sources.ts:64-70`, màn Tồn kho v1 `frontend/src/pages/Inventory.tsx:103` (nạp 2.000 mã để tra tên). Lúc gộp chưa có mã loại 3 đến 5 nên chưa vỡ, nhưng Kho đang làm song song | phase-02 mục 3 | Thêm ba dòng này vào bảng *Màn để sau*, ghi rõ ô Hồ sơ cần làm trước P7 (khi nạp 11.800 mã hàng) |

## 4. Gợi ý

1. Chuẩn hóa tên dùng **một hàm** (`fold` + `strip` + gộp khoảng trắng) cho cả gộp trùng, điền lùi, bộ đồng bộ, `unit_rules`.
   Mục 4.2 hiện viết `fold(unit)` không `strip`; MySQL coi *Kg * bằng *Kg* (PAD SPACE) nên hai bên có thể lệch.
2. Nhận diện *có truyền tham số loại mã* nên tính cả `item_roles=` (dạng số nhiều, `base_controller.py:86-93` biến thành `IN`),
   không thì `item_roles=3,4` cộng lọc mặc định ra rỗng.
3. Định nghĩa rõ khi id bị gửi về `NULL` (vd `stock_unit_id: null`): xóa chữ hay giữ chữ; nếu giữ chữ thì lượt sau tra chữ sẽ gắn
   lại id, tức không bao giờ bỏ được đơn vị tồn.
4. Luật đơn vị gốc nên xét cả khi bỏ cờ gốc của gốc duy nhất, đổi nhóm của đơn vị đang là gốc, đổi nhóm của đơn vị đã có dữ liệu
   dùng (luật 20 chỉ nói hệ số nhưng đổi nhóm cũng đổi nghĩa); `before_unit_update` phải xét trên giá trị gộp `obj + values`.
5. DB mới dựng bằng `create_all` + `stamp head` (`start.prod.sh:35-38`, conftest) không chạy bước 5 nên không có 13 đơn vị chuẩn
   và nhóm, hệ số; `seed.py:1589-1590` nạp sản phẩm mẫu **trước** đơn vị (`:1627-1632`) nên mã mẫu không có `stock_unit_id`. Cho
   bước 5 thành một hàm dùng chung, seed gọi lại; đổi thứ tự nạp.
6. Đơn vị chèn ở bước 5: ghi rõ `code` (vd bằng tên), `created_at`, `created_by = 0`. Lùi nhận ra đơn vị *do bước 5 thêm* bằng danh
   sách tên có thể xóa nhầm đơn vị người dùng tự tạo trùng tên trước đó (dev chưa có, nhưng nên lưu danh sách id đã chèn vào
   một bảng tạm hoặc so `created_at` với mốc migration).
7. Bài canh SQL thô nên soát thêm `query(Product)...update(`, `.delete(`, `bulk_insert_mappings`, `bulk_update_mappings`,
   `insert(Product`. Lệnh `grep` của A10 khớp chuỗi con `tab_product`, sau này sẽ bắt nhầm trôi dạt của `tab_product_*` khác.
8. Tìm `search_text LIKE` nên thoát `%`, `_` (`autoescape=True`).
9. `sync_rules.py` được import từ `core/database.py`: chỉ import model ở đầu tệp, mọi thứ khác (service, `reference_guard`, model
   kho) import trong thân hàm để khỏi vòng import.
10. Ô *Phân loại (mã/tên)* của Excel (`catalog_import.py` adapter `PRODUCT`) cho gõ **mã** phân loại; bộ đồng bộ chỉ tra theo tên
    nên mã gõ vào sẽ ra `item_group_id` trống. Cân nhắc tra cả `ItemGroup.code`.
11. Bảng tra trong `before_flush` có thể cache theo phiên (gộp với N1).
12. Ca (M) của E8 cho `tab_product_brand`: prod chưa có thương hiệu nào nên phải chèn một thương hiệu và một mã trỏ tới trong giao
    dịch rồi mới thử xóa.

## 5. Mười hai điều tự quyết (và tham số `validate_import_row`)

| # | Đánh giá | Ghi chú |
|---|---|---|
| 1 Đường đổi trạng thái gác `product.write` | Dùng được; **nên hỏi chủ dự án** | Ai có `product.write` (Thu mua) đều đặt được *bỏ*, *thiếu giấy tờ*. Tệp 01 mục 9 giao `legal_status` cho `legal_name.write` |
| 2 E7 chỉ hai ô chọn | Đúng mục 11.5; **nên hỏi** | Còn năm ô chọn nhà cung cấp khác ở v2 vẫn thấy nhà máy riêng: xử lý YCMH (`purchase-request-process-card.tsx:403,682`), chọn NCC (`purchase-request-choose-card.tsx:96`), xử lý YCBG (`survey-request-process-card.tsx:566`), phiếu khảo sát (`survey-detail-page.tsx:173`), báo giá bao bì. Tệp 01 ghi *công nợ*, kế hoạch hiểu là YCTT trắng: nên xác nhận |
| 3 Lọc mặc định khi thiếu tham số | Đúng | Xem gợi ý 2 |
| 4 Điền lùi chỉ `NL` thành 2 | Chấp nhận được | Lệch tệp 01 (*NL NK*, *NL Icare* phải là nguyên liệu) nhưng đã ghi nợ |
| 5 A10 hiểu hẹp | Đúng | Đã đo: trôi dạt sẵn có không chạm bốn bảng |
| 6 Kiểm trên bản sao | Đúng | |
| 7 Không `raise` trừ unique | **Nguy hiểm như đang viết** | Xem B1 |
| 8 Luật `NL` thành 2 trong bộ đồng bộ | Đúng, nhưng cần N2 | |
| 9 Hệ số trống sang có | Chấp nhận | Xem gợi ý 4 về đổi nhóm |
| 10 Chặn đổi `code` | Đúng ý, **gây B2** | Sửa ở đường Excel, không nới luật |
| 11 Giữ bốn `LIKE` cũ | Đúng (tập kết quả chỉ lớn lên) | |
| 12 `legal_name_id` | Đã chốt | Mâu thuẫn văn bản, xem N8 |
| Tham số `validate_import_row` | An toàn (tùy chọn, mặc định `None`, không đổi danh mục khác) | Trên MySQL dòng khác hoa thường đi nhánh *cập nhật* chứ không vào kiểm tạo mới (N7b); nên kiểm cả các dòng trùng ngay trong cùng tệp (phiên `autoflush=False` nên dòng vừa thêm không thấy khi truy vấn) |

## 6. Điều đã soát và thấy đúng

- Thứ tự bộ nghe: `event.listen` gọi theo thứ tự đăng ký; gắn `install_product_sync_listener()` trước `install_change_tracker()`
  ở `core/database.py:64-66` thì `_collect` (`change_tracker.py:373-383`) thấy cột suy ra. Không chỗ nào khác gọi
  `install_change_tracker`.
- Tám đường ghi khớp mã: PATCH, CSV (`product/controller.py:139-277`), Excel, `po_import.py:152`, `seed.py:1590`, ba script; không
  có `query.update`, `bulk_*` trên `Product`; SQL thô chỉ `update_invoice_name.py:97`. `sync_phanloai.py` không ghi mã.
- Năm đường xóa đúng chỗ; `crud.delete_item` đúng là commit trần (`crud.py:223`).
- Đường đọc: danh sách, xuất CSV, ba công cụ AI, trang chủ, xuất Excel chung đúng tên hàm; các đường tra đúng mã (`option_service`,
  `query_service`, `market_tool.py:272`, Giá nguyên vật liệu) không lọc.
- Ô chọn mã của Thu mua ở cả hai giao diện đều đi qua `GET /api/products` (`ProductPicker.tsx:15`,
  `purchase-request-support-api.ts:177`), nên lọc ở đường danh sách là đủ.
- `SCOPE_FIELDS` không cần entity mới (`product`, `supplier`, `unit`, `item_group` đều `PUBLIC`, `scoping.py:119-135`).
- `tab_unit.id` hiện không bị cột nào trỏ; `ItemGroup.name` đã unique; không xung đột tên bộ mã mới với bộ đã có.
- Kích thước dòng `tab_product` sau khi thêm cột còn dưới trần 65.535 byte của InnoDB.
- Mục 8 (giữ nguyên cho Kho) đủ các điểm của mục 11.6 tệp 01, gồm `StockCondition` bốn số.

## 7. Câu hỏi còn mở

1. E7: chỉ hai ô chọn, hay ẩn nhà máy riêng ở cả các ô chọn nhà cung cấp của xử lý YCMH, YCBG, khảo sát? *Công nợ* trong tệp 01
   có phải là YCTT trắng?
2. Đường đổi trạng thái ở P1 có cần tách `legal_status` sang khóa khác ngay, hay chấp nhận `product.write` đến P6?
3. Đổi tên phân loại *NL* sau P1: chặn hẳn (đề xuất N2) hay cho đổi kèm cảnh báo?
