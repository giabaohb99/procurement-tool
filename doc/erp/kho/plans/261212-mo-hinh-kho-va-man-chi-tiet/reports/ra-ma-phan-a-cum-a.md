# RÀ MÃ PHẦN A CỤM (a): API KHO BA CẤP

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã |
| Trạng thái | Hiệu lực |
| CR | bao-CR-810 |

Rà commit `4273aa306` (gộp ở `cdb1551e3`) so với [plan.md](../plan.md) bản 0.4 (mục 2, 3, 4, 6, 7),
[phase-01-chia-viec-va-api.md](../phase-01-chia-viec-va-api.md) mục 3 và [ra-ma-phan-a-buoc-1.md](ra-ma-phan-a-buoc-1.md) (N1..N7).
Chỉ đọc mã; không checkout, không sửa tệp mã. Số dòng theo bản ở `cdb1551e3`. Đường dẫn ngắn: `stock/` là `backend/app/modules/stock/`,
`catalog/` là `backend/app/modules/catalog/`.

## 1. Kết luận

**Trả lại.** Có năm lỗi chặn: một bài kiểm canh đỏ (C1), một số sai so với plan 3.1 (C2), ba lỗ phạm vi dữ liệu (C3, C4) và đường cũ
còn sửa / xóa / đổi loại được kho hệ thống (C5). Mỗi lỗi đã dựng lại bằng bài thử tay (mục 6), không phải suy đoán.

Phần làm tốt: luật số Kho tổng, kho vật lý khớp plan 3.1 ở ca thường (mục 3); tiền ẩn đúng khi thiếu `stock_value.read` và dòng gộp nhiều
công ty; quyền `require` đúng cho cả 13 đường; bỏ `check_parent` sạch; script chỉ đọc; 22 bài kiểm của người viết xanh.

## 2. Bảy điểm của lượt rà trước

| Điểm | Tình trạng | Chỗ |
|---|---|---|
| N1 loại địa điểm của kho con hệ thống | **Gỡ một phần.** Migration nay chép loại của kho vật lý xuống kho con (`stock815_kho_ba_cap.py:92`), nên DB chạy migration lần đầu từ nay là đúng. Còn hai chỗ: (1) sửa một migration đã gộp; DB nào đã chạy `stock815` bản cũ (local của người viết, dev nếu đã nâng) vẫn giữ `VANCHUYEN1.warehouse_type = 0` vì alembic không chạy lại; (2) hàm chung `site_type_of` đã có (`stock/warehouse_tree.py:160`) nhưng `doc_service._derived` (`stock/doc_service.py:328`) và luật 31 (`stock/rules.py:148`) vẫn đọc cột của chính kho con. Xem N-a | |
| N2 Kho cảng, VANCHUYEN1 coi là kho mua hàng | **Còn.** `core/stock_codes.py:263` vẫn chỉ có `TRANSIT`; `catalog/warehouse_rules.py:98-100` vẫn xét loại của chính kho; câu ở phase-01 mục 3.1 chưa sửa | |
| N3 kho hệ thống sửa / xóa được bằng màn cũ | **Gỡ một phần.** `ensure_not_system` (`catalog/warehouse_rules.py:80-87`) chặn cấp 0 và kho hệ thống cấp 1. Chưa chặn kho con hệ thống, chưa chặn đổi `warehouse_type` sang 4 / 5, chưa chặn đường nhập CSV. Ô chọn kho vẫn lộ sáu dòng (việc cụm b). Xem C5 | |
| N4 migration nhận dòng trùng mã, đường lùi xóa | **Còn.** `stock815_kho_ba_cap.py:63-80`, `:114-121` không đổi | |
| N5 VANCHUYEN1 mang loại Dùng được | **Còn** (người viết tự báo). `stock815_kho_ba_cap.py:44`; chú thích `warehouse_schema.py:303`, `:377` vẫn nói Kho cảng có `sub_kind = None`, trong khi mã `stock_matrix.py:766` chỉ trả `None` cho Đang vận chuyển (mã đúng, chú thích sai). Đọc số đã né được nhờ xét `site_kind` của cha (`warehouse_tree.py:58`), nhưng ghi phiếu thì không (N1 điểm 2) | |
| N6 thiếu bài kiểm | **Gỡ một phần.** Có `test_kho_ba_cap_cr810.py` (7 bài). Còn thiếu: bộ mã `warehouse_level` / `sub_warehouse_kind` đã đăng ký, `SUB_TEMPLATES` khớp bảng plan 2.4, `contact_email` sai dạng ra 422. Thiếu thêm các ca của cụm này (mục 4, N-h) | |
| N7 màn cũ cho chọn loại 4, 5 | **Còn.** `validate_warehouse` vẫn nhận mọi loại (`catalog/warehouse_rules.py:16`, `:61`); `warehouse-crud.tsx` không đổi. Nặng hơn trước: PATCH đổi loại một kho vật lý thành 5 là biến nó thành Kho cảng (C5) | |

## 3. Đối chiếu luật số plan 3.1 (ví dụ tự dựng)

Kho vật lý NM có kho con NL (Dùng được), Q (Chờ kiểm), L (Lỗi), H (Hủy), G (Giữ hộ). Một mã, một thương hiệu, một công ty:
NL 100 (1 000 đ), Q 20 (200), L 5 (50), H 7 (70), G 30 hàng của khách. Đang vận chuyển về NM: 10 thường (100), 3 lỗi (30), 4 của khách.
Kho cảng: Hàng về cảng 15 (150), Chờ thông quan 6 (60). Mức ở NM 200, ở Kho tổng 300. ĐMH còn phải nhận vào NL 50.

| Số | Plan | Mã cho ra (đọc `stock_matrix.py`) | Khớp |
|---|---|---|---|
| Tồn NM | 100 + 20 + 5 = 125 | `on_hand` = Dùng được + Chờ kiểm + Lỗi = 125 (`:136-137`) | Có |
| Hủy, Giữ hộ ở NM | đứng riêng, không cộng | `scrap_qty` 7, `held_qty` 30, giá trị không gồm Giữ hộ (`:467`) | Có |
| Giá BQ NM | 1 250 / 125 = 10 | `_avg(on_hand_value, on_hand)` = 10 (`:491`) | Có |
| Đang tới NM | 10 (phiếu gửi) + Hàng về cảng có kho đích NM | 10; **không** cộng Hàng về cảng (`:470-473`, `_arriving_by_site` chỉ đọc phiếu gửi) | Không (N-b) |
| Thiếu so với mức NM | 200 − (100 + đang tới) | 200 − 110 = 90 | Có ở phần phiếu gửi |
| Tồn Kho tổng | 125 + (10 + 3) + (15 + 6) = 159 | `total_qty` = 159 (`:626`), Giữ hộ đang đi bị bỏ (`:579`) | Có |
| Dùng được Kho tổng | 100 (không gồm kho hệ thống) | `qty[USABLE]` chỉ cộng ở cột `site` (`:606-608`) | Có |
| Đang tới Kho tổng | 10 + 15 = 25 (lỗi đang đi, Chờ thông quan không bù) | `transit_usable + port_usable` = 25 (`:615`) | Có |
| Thiếu Kho tổng | 300 − (100 + 25) = 175 | 175 | Có |
| Cần đặt thêm | 175 − 50 = 125 | `reorder` = 125 (`:629`) | Có |
| Giá BQ Kho tổng | (1 250 + 130 + 210) / 159 = 10 | `total_value / total_qty` (`:635`), không gồm Hủy, Giữ hộ | Có |
| Hủy ở Kho tổng | cột riêng, không cộng | `scrap_qty` 7 chỉ lấy ở kho vật lý (`:586-590`) | Có |

Ca sai: mức chung (không thương hiệu) khi tồn chỉ nằm ở các dòng có thương hiệu, xem C2.

## 4. Lỗi

### 4.1. Chặn

**C1. Bài kiểm canh BB4 đỏ.** `stock/warehouse_controller.py` không gọi `apply_scope` / `get_scoped` / `scope_condition` (phạm vi nằm ở
`stock_matrix.py`) và chưa có tên trong `BB4_CONTROLLER_MIEN_TRU` (`test/backend/test_pham_vi_luat_bat_bien.py:221`). Chạy
`test_bb4_controller_khong_loc_pham_vi_phai_co_ten_kem_ly_do` ra *1 controller không gọi ... ['stock/warehouse_controller.py']*. Sửa: thêm
dòng miễn trừ kèm lý do thật (phạm vi ở `stock_matrix._balance_rows`, `item_detail._ledger_query`), sau khi sửa xong C3, C4 để lý do đúng.

**C2. *Thiếu so với mức* sai khi mức chung mà tồn tách theo thương hiệu.** `stock/stock_matrix.py:209-218` (`host`) gắn mức
`brand_id = NULL` vào dòng có thương hiệu đầu tiên khi mã không có dòng hàng dùng chung; `_short` (`:221-229`) thấy dòng đó có thương hiệu nên
chỉ trừ số của chính thương hiệu đó. Kịch bản (đã chạy): NL có IDA 30, ABA 50, mức chung 60. Plan: 60 − 80 → 0. Mã trả `short_qty = 30`
ở dòng IDA, `kpi.short_items = 1`; Kho tổng, `lookup`, `items/{code}`, *Cần đặt thêm* sai theo. Màn 1 lại đúng (`_site_summary` cộng mọi
thương hiệu, `:313`), nên màn 1 và màn 2 lệch nhau. Thêm nữa, nếu IDA có mức riêng thì mức chung ghi đè lên nó tùy thứ tự dict. Sửa: mức chung
tính trên tổng mọi dòng của mã (trừ dòng có mức riêng, như nhánh `covered`), không gắn vào một dòng thương hiệu; trả mức chung ở một dòng
riêng hoặc ghi rõ trong hợp đồng dòng nào mang nó.

**C3. Phiếu đang vận chuyển không lọc phạm vi.** `stock/transit_service.py:53-65` đọc mọi phiếu gửi, chỉ lọc `company_id` khi người gọi
truyền tham số. Ba đường dùng: `/api/stock/transit-docs` (`stock_matrix.py:817-832`), *Đang tới* và `kpi.arriving_docs` của màn 2
(`:470-473`, `:501`), `expand` và `items/{code}` (`:805-814`). Kịch bản (đã chạy): người chỉ có `stock.read` phạm vi công ty A gọi
`transit-docs` thấy phiếu `TCB1` của công ty B (mã phiếu, kho đi, kho đến, số ngày); màn 2 của NM hiện `arriving_qty = 5` lấy từ phiếu đó.
Sửa: lọc `StockDoc` bằng `scope_condition(StockDoc, "stock", ...)` (hoặc `stock_doc`) như `_balance_rows`; ghi vào api.md.

**C4. ĐMH ở màn 7 và *ĐMH đang về* không qua phạm vi ĐMH.** `stock/item_detail.py:166-176` chỉ hỏi *có khóa* `purchase_order.read`,
`payment_request.read` rồi đọc mọi ĐMH của mã; `stock_matrix.py:169-188` (`_incoming`) cộng mọi ĐMH, không lọc `company_id` của tham số.
Kịch bản (đã chạy): người có `purchase_order.read` phạm vi công ty A, gọi `items/CHT9001?company_id=A`, thấy ĐMH `PO00001` của công ty B
kèm nhà cung cấp, đơn giá 12 345, phần đã trả; `total-matrix?company_id=A` có `incoming_qty = 40` lấy từ ĐMH công ty B. Người có phạm vi
*own* / *dept* của ĐMH cũng thấy ĐMH phòng khác. Sửa: `_purchase_orders` đi qua `apply_scope(..., "purchase_order", ...)` và chỉ
trả YCTT trong phạm vi `payment_request`; `_incoming` lọc `PurchaseOrder.company_id` theo tham số (lưu ý ĐMH cũ mang `company_id = 0`) và
theo phạm vi `purchase_order` hoặc ghi rõ trong api.md là *số lượng tổng, không lọc*.

**C5. Đường cũ `/api/warehouses` vẫn sửa, xóa, đổi loại được kho hệ thống.** `ensure_not_system` (`catalog/warehouse_rules.py:80-87`) chỉ
chặn cấp 0 và cấp 1 loại 4 / 5. Kịch bản (đã chạy, mọi lệnh trả 200):
- `PATCH /api/warehouses/{VANCHUYEN1}` đổi tên và `warehouse_type`; `DELETE /api/warehouses/{KHOCANGQ}` xóa luôn kho con hệ thống. Mất
  VANCHUYEN1 thì `open_transits` trả rỗng (`transit_service.py:56-59`), cụm (c) không chuyển hai bước được; migration đã ở đầu nên không tự
  tạo lại.
- `PATCH /api/warehouses/{NM}` với `warehouse_type: 5`: kho vật lý thường thành *Kho cảng*; `site_kind` đọc cột này (`warehouse_tree.py:39`)
  nên tồn của NM chuyển sang cột Kho cảng, thành *Đang tới* của Kho tổng, và từ đó `/api/stock/sites/{NM}` báo *kho hệ thống* không cho sửa
  lại. Đổi ngược 5 → 1 cho KHOCANG thì bị chặn, nhưng đổi kho con của nó thì không.
- `POST /api/warehouses/import/csv` với `KHOTONG,Tổng đổi tên` và `KHOCANG,,ngừng`: đổi tên Kho tổng, ngừng dùng Kho cảng (đường nhập
  không đi qua `before_update`, danh mục kho không khai `validate_import_row`).
Sửa: `ensure_not_system` chặn thêm cấp 2 có cha thuộc kho hệ thống; `validate_warehouse` từ chối đổi `warehouse_type` ở cấp 1, 2 (hoặc
bỏ hẳn trường khỏi `WarehouseUpdate`) và từ chối tạo mới loại 4 / 5 (N7); khai `validate_import_row` cho kho gọi `ensure_not_system`.
Bài `test_kho_he_thong_khong_sua_khong_xoa` (`test_kho_ba_cap_cr810.py:120`) đang xanh giả: gọi `PUT` mà bộ sinh CRUD chỉ có `PATCH`, nên
405 khớp `in (400, 405)` mà không kiểm gì.

### 4.2. Nên sửa

**N-a. Ghi phiếu đọc loại địa điểm từ cột của chính kho con; sửa migration đã gộp.** `stock/doc_service.py:328`, `stock/rules.py:148`. Trên DB
đã chạy `stock815` bản cũ (VANCHUYEN1 loại 0, loại kho con 1): gửi hàng lỗi vào VANCHUYEN1 thì `to_condition` bị ghi thành *thường* (hàng lỗi
thành hàng dùng được ở Kho tổng và bù cho thiếu); gửi hàng của khách thì luật 31 chặn nhầm. Sửa: hai chỗ dùng `site_type_of` (đọc theo cha,
plan mục 6 dòng 4); thêm migration mới `UPDATE` loại cho kho con của VANCHUYEN / KHOCANG thay vì sửa `stock815`. Kèm theo, đường cũ PATCH
đổi được `warehouse_type` của một kho con thường thành 4 (C5) là tắt luôn việc máy ghi tình trạng và luật 31 cho kho con đó.

**N-b. *Đang tới* của kho vật lý thiếu Hàng về cảng có kho đích.** `stock/stock_matrix.py:430-439`, `:470-473`. Plan 3.1 và chú thích
`warehouse_schema.py:216` nói có, mã chưa làm (dòng tồn ở Kho cảng không mang kho đích). Kịch bản: 15 ở Hàng về cảng chờ chở về NM; màn 2
báo NM thiếu 15 hơn thực tế, trong khi Kho tổng thì không. Sửa: lần kho đích qua phiếu nhập vào Kho cảng (plan 4.6), hoặc ghi rõ ở api.md và
chú thích là *chưa tính, làm ở cụm c* để màn B, C không bày số sai.

**N-c. Màn 1 *số mã thiếu* lệch màn 2.** `stock/stock_matrix.py:312-314` chỉ trừ dùng được, không trừ đang tới; màn 2 trừ cả hai. Kịch bản:
mức 200, dùng được 150, đang tới 60: màn 1 đếm thiếu, màn 2 không. Sửa: dùng chung một hàm tính thiếu (sau khi sửa C2).

**N-d. Đường cũ lờ bốn cờ trong im lặng.** `catalog/schema.py:22-33`. Form v2 (`frontend-v2/.../config/warehouse-crud.tsx:35-52`, `:178-229`)
và màn v1 vẫn gửi *Là kho tổng*, *Thuộc kho tổng*, *Dùng sổ kho*, *Là kho lỗi*; máy chủ trả 200 mà không ghi. Hệ quả: kho tạo bằng màn cũ
là cấp 2, không cha, không sổ, không hiện trên cây mới (`build_tree` không trả `orphans`, `stock_matrix.py:406`), và không còn đường nào bật
sổ (script chưa có bước ghi). Không vỡ seed (seed ghi ORM thẳng), không vỡ bài kiểm cũ ngoài hai bài đã sửa. Sửa: trả 400 kèm câu *dùng màn
Danh mục kho mới* khi các cờ gửi lên khác giá trị đang có, hoặc giấu bốn ô ở form v2 ngay trong cụm này; ghi vào plan rằng không đưa lên prod
trước khi màn mới thay màn cũ.

**N-e. Hiệu năng.** Không có truy vấn trong vòng lặp lớn, nhưng:
- `_site_summary` gọi `_levels` một lần mỗi kho vật lý (`stock_matrix.py:312`): N+1 theo số kho; gom một truy vấn `warehouse_id IN (...)`.
- Mỗi lần gọi `total-matrix`, `lookup`, `warehouse-tree` đọc **toàn bộ** `tab_stock_balance` có `qty != 0` vào ORM rồi phân trang trong Python
  (`:69-85`, `:570`); `warehouse-tree` đọc hai lần (`:393`, `:399`). Chỉ mục `ix_tab_stock_balance_wh_qty` bắt đầu bằng `warehouse_id` nên
  câu không lọc kho là quét bảng. Chấp nhận được ở cỡ dữ liệu hiện tại; ghi trần và đo khi dữ liệu thật vào.
- `items/{code}` dựng cả bảng Kho tổng của mọi mã rồi mới lọc một mã (`item_detail.py:48-55` gọi `_total_rows` không truyền `product_ids`).
- `open_transits` đọc mọi phiếu gửi từ trước tới nay cùng mọi dòng của chúng (`transit_service.py:60-77`), không giới hạn ngày: lớn dần theo
  thời gian. Lọc trước phiếu chưa nhận đủ (cột trạng thái tính ra hoặc chỉ mục `(to_warehouse_id, status)`).

**N-f. KPI `lookup?mode=sub` cộng cả giá trị Hủy vào `total_value`.** `stock_matrix.py:713-716`: `total_value` là tổng mọi dòng, gồm dòng
kho con Hủy, trong khi `mode=item` và màn 2, 3 không gồm Hủy (plan 3.3). Kịch bản: cùng dữ liệu mục 3, `mode=item` ra 1 590, `mode=sub` ra
1 660. Sửa: bỏ dòng `sub_kind = 5` khỏi `total_value`.

**N-g. api.md lệch mã.** `doc/erp/kho/tai-lieu-ky-thuat/api.md`: dòng `transit-docs`, `expand`, `items` ghi phạm vi *Như trên* (lọc `stock`)
nhưng phiếu đang vận chuyển và ĐMH không lọc (C3, C4); nhật ký đổi ghi *kho hệ thống không sửa, không xóa (400)* nhưng kho con hệ thống và
CSV vẫn được (C5); không ghi *Đang tới* kho vật lý chưa gồm Kho cảng (N-b).

**N-h. Bài kiểm thiếu ca quan trọng.** Chưa có bài cho: phạm vi công ty ở các đường mới (người phạm vi A không thấy tồn, phiếu, ĐMH của B);
dòng gộp hai công ty mà chỉ xem tiền một công ty thì tiền `null`; mức chung với tồn tách thương hiệu (C2); *Thiếu*, *Cần đặt thêm*, *ĐMH đang
về* có số cụ thể; `transit-docs`, `expand`, `items/{code}` (chưa bài nào gọi); hàng lỗi và hàng giữ hộ đang đi không vào *Đang tới*, giữ hộ
không vào Kho tổng (plan 11.2 đòi); đường cũ PATCH / DELETE / CSV với kho con hệ thống (C5); tình trạng của phiếu chuyển vào Đang vận chuyển
giữ nguyên lỗi.

### 4.3. Gợi ý

| # | Tệp:dòng | Mô tả |
|---|---|---|
| G1 | `stock/item_detail.py:225` | Lọc phiếu đang chuyển theo **tên** kho vật lý; hai kho cùng tên lẫn nhau. So `from_site_id` / `to_site_id` |
| G2 | `stock/warehouse_admin.py:187-188` | `PATCH /api/stock/sites/{id}` với `"is_active": null` gán `None` vào cột NOT NULL: lỗi 500; `"name": null` thành tên rỗng. Bỏ qua khóa có giá trị `None` như `update_sub` |
| G3 | `stock/stock_matrix.py:312-316` | Người chỉ có `warehouse.read` (vai thủ kho mẫu) gọi `warehouse-tree`: không đọc được tồn nên `short_count` bằng số mức đã đặt, như thể mọi mã đều thiếu. Trả `null` khi người xem không có `stock.read` |
| G4 | `stock/stock_matrix.py:98-109` | Kho trung chuyển cũ (loại 4, cấp 2, chưa xếp) bị tính như kho vật lý thường: hàng đang đi thành *Dùng được*. Tạm thời tới khi script ghi; nên đọc `warehouse_type` của gốc nhánh cũ để xếp vào cột Đang vận chuyển |
| G5 | Thủ kho (plan dòng 209) | Các đường mới chỉ lọc theo công ty (`stock`), không lọc theo kho được giao. Vai thủ kho mẫu không có `stock.read` nên hiện chưa lộ; khi cấp `stock.read` cho thủ kho thì họ thấy mọi kho của công ty. `get_keeper_scopes` đã ra đúng *kho vật lý + mọi kho con*; cụm (b) cần chốt có lọc màn tồn theo kho được giao hay không |
| G6 | `scripts/kho_ba_cap_xep_loai.py:97-100` | Mọi kho `is_group` không cha đều xếp thành kho vật lý; plan 7.2 nói *kho tổng chỉ để gom xem thì bỏ, in ra để duyệt*. Đánh dấu DUYỆT cho mọi dòng này |
| G7 | `stock/stock_matrix.py:37` | `LINE_OPEN_EXCLUDE` không loại `not_ordered`: dòng ĐMH đã duyệt nhưng chưa đặt nhà cung cấp vẫn tính *ĐMH đang về*. Cần A1 chốt |

## 5. Các mục khác đã soi

| Mục | Kết quả |
|---|---|
| Quyền từng đường | Đạt. Cây kho `warehouse.read`; tạo `warehouse.create`; sửa `warehouse.write`; xóa kho con `warehouse.delete`; sáu đường bảng tồn và chi tiết mã `stock.read` (`warehouse_controller.py:32-129`). Không có đường xuất nên không cần `export` |
| Tiền | Đạt. `Viewer.sees_money` (`stock_matrix.py:59-62`) đòi người xem được xem tiền mọi công ty trong dòng; xếp theo cột tiền khi thiếu quyền bị bỏ (`:267`); dòng kho con Giữ hộ không có giá (`:544`, `:760`) |
| `company_id = 0` | Không lộ. `param_int` giữ số 0 và lọc `== 0` (`is not None`, không lọc nhầm thành *mọi công ty*); `tab_stock_balance.company_id` là khóa ngoài nên không có dòng 0; người phạm vi công ty không thấy dòng công ty khác. Chỗ còn hở là ĐMH mang `company_id = 0` ở C4 |
| Lấy một dòng theo id | `load_site` / `load_sub` dùng `db.get`; danh mục kho PUBLIC nên chấp nhận được. Tồn, sổ đều qua `scope_condition` |
| Bỏ `check_parent`, `MAX_TREE_DEPTH` | Đạt. `git grep` ở `cdb1551e3` không còn chỗ gọi (`MAX_TREE_DEPTH` còn lại là của `ai_skill`, `document`). `_legacy_root` có tập `seen` chống vòng lặp |
| Luật 31 | Đạt về luật: kho con Giữ hộ đòi chủ hàng khác *của mình*, kho con khác chỉ nhận hàng của mình, miễn phiếu hủy, phiếu xuất, điều chỉnh âm, Đang vận chuyển. Chỗ yếu là đọc loại theo cột của chính kho (N-a) |
| Tình trạng theo loại kho con | Đạt về luật, mọi lối lập phiếu (`receiving_service`, `po_receipt_sync`, `opening_import`, màn) đều qua `create_doc` nên đều được ghi lại; chỉ chạy khi phiếu còn nháp. Chỗ yếu như N-a |
| Script `kho_ba_cap_xep_loai.py` | Đạt. Không có cờ `--apply`, không có lệnh ghi, `finally: db.rollback()`; chạy lại bao nhiêu lần cũng như nhau. Chỉ đọc `tab_warehouse`, phiếu, tồn, mức, gán thủ kho, ĐMH, YCMH, tồn Thu mua; ghi duy nhất tệp CSV khi có `--csv` |
| Ràng buộc nhập liệu | Đạt. Mọi chuỗi ở `SiteCreate`, `SiteUpdate`, `SubCreate`, `SubUpdate` có trần; danh sách có `max_length`; `sub_kind` 1..5; `warehouse_type` 1..3; `page_size` trần 5 000 |
| Docstring | Đạt. 13 hàm đường đều có docstring tiếng Việt |
| Migration | Một đầu (không thêm migration). Sửa một dòng của `stock815` đã gộp: xem N-a |
| Dấu xung đột | Không có (`git grep` ở `cdb1551e3`) |

## 6. Bài kiểm đã chạy

Xuất `cdb1551e3` bằng `git archive` ra `D:\tmp\ra810a`, chạy trong container riêng `ra810a` từ ảnh `procurement-tool-api:latest` (mount
`backend` vào `/app`, `test` vào `/app/test`), không đụng cây chung và DB local.

| Lệnh | Kết quả |
|---|---|
| `pytest test/backend/test_kho_ba_cap_cr810.py test/backend/test_kho_danh_muc.py --timeout=120` | 22 đạt (247 giây) |
| `pytest test/backend/test_pham_vi_luat_bat_bien.py::test_bb4_controller_khong_loc_pham_vi_phai_co_ten_kem_ly_do` | **Đỏ** (C1) |
| Bài thử tay của người rà `test_ra_tay_810a.py` (chỉ ở thư mục tạm, không đưa vào repo): mức chung với hai thương hiệu, đường cũ sửa / xóa / CSV kho hệ thống, phiếu đang vận chuyển công ty khác, ĐMH công ty khác ở màn 7 | Cả bốn ca hỏng đúng như mô tả ở C2, C5, C3, C4 |
| Các bài kho, nhận hàng, đồng bộ ĐMH của bao-CR-810 còn lại (32 tệp) và `test_chot_xoa_danh_muc_chung_cr191.py`, `-n 3` | 335 đạt, 1 quá 120 giây (`test_kho_phieu_nhap_xuat.py::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106`); chạy riêng với trần 300 giây thì đạt (129 giây). Chậm do container riêng không có MySQL nên mỗi lần ghi nhật ký yêu cầu / nhật ký thay đổi phải chờ dò tên máy `db` thất bại, không phải do commit. Không thấy bài cũ nào vỡ vì luật 3, luật 31 hay việc máy ghi tình trạng |

## 7. Chưa rà

- Chưa chạy migration thật trên MySQL; chưa biết dev đã chạy `stock815` bản cũ chưa (quyết định N-a làm migration mới hay không).
- Chưa đối chiếu từng trường trả về với bản phác 9 (`mockup-chi-tiet-kho.html`).
- Chưa chạy `typecheck` / `vitest` giao diện (commit không đổi tệp giao diện).
