# RÀ MÃ PHẦN A CỤM (a): API KHO BA CẤP

| | |
|---|---|
| Bản | 1.1 |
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

## Vòng 2 (14/12/2026)

Rà `1d4128d1c` (gộp ở `ffaa3ed4d`) cùng `dd7b33e35`, `f23651970` (đã nằm trong khoảng `cdb1551e3..ffaa3ed4d`), và theo lời nhờ thêm của
điều phối: `c508db962` (D6, số phiếu lần vào gần nhất ở tồn kho con). Số dòng theo bản ở `ffaa3ed4d` trừ chỗ ghi `c508db962`. Chỉ đọc mã.

### V2.1. Kết luận

**Trả lại, một lỗi chặn nhỏ (C6).** Cả năm lỗi chặn vòng 1 đã gỡ thật, dựng lại bằng bài thử tay đều hết (V2.2). C6 là lỗ phạm vi mới
thấy ở phần cụm (a) chưa soi vòng 1, cùng loại với C3 nên giữ cùng mức. Sửa C6 xong chỉ cần kiểm lại C6 và bài kiểm của nó, không cần rà
vòng 3 toàn bộ. Các mục NÊN SỬA làm được trong cụm (b) / (c).

### V2.2. Các điểm của vòng 1 và bước 1

| Điểm | Tình trạng | Chỗ, bằng chứng |
|---|---|---|
| C1 BB4 | **Gỡ.** Có tên miễn trừ kèm chỗ lọc thật, lý do khớp mã | `test_pham_vi_luat_bat_bien.py:460-465`; bài canh xanh |
| C2 mức chung | **Gỡ.** Mức riêng gắn trước, mức chung gắn vào dòng chưa có mức riêng và so với tổng các dòng đó. Thử tay: IDA 30, ABA 50, chung 60 ra `short_items = 0`; thêm IDA mức 40 thì IDA thiếu 10, ABA thiếu 10 | `stock_matrix.py:222-269`. Còn hai chỗ, xem N2-1, N2-2 |
| C3 phiếu đang vận chuyển | **Gỡ.** `open_transits` nhận `scope` và lọc `StockDoc`; mọi đường đi qua `_transits`. Thử tay: phạm vi công ty A gọi `transit-docs` ra 0 phiếu, màn 2 `arriving_qty = 0`, `arriving_docs = 0`, màn 7 `transit = []` | `transit_service.py:54-72`, `stock_matrix.py:272-276` |
| C4 ĐMH | **Gỡ.** `_incoming` và `_purchase_orders` qua `apply_scope(PurchaseOrder, purchase_order)` + `company_id`; YCTT qua `apply_scope(PaymentRequest, payment_request)`. Thử tay: ĐMH công ty B không hiện ở màn 7 (có và không có `company_id`), `incoming_qty = 0` ở Kho tổng | `stock_matrix.py:177-202`, `item_detail.py:175-205` |
| C5 đường cũ | **Gỡ.** `is_system_warehouse` gồm kho con của kho hệ thống; không đổi sang loại 4 / 5; `POST /api/warehouses` 400; CSV có `validate_import_row`. Thử tay: sáu dòng máy tạo x (PATCH tên + loại, PATCH ngừng dùng, DELETE) đều 400; NM sang 5, NM1 sang 4 ra 400; CSV đổi tên KHOTONG, ngừng KHOCANG, xóa KHOCANGQ, đổi tên VANCHUYEN1, thêm dòng mới: 400, dữ liệu không đổi | `catalog/warehouse_rules.py:61-138`, `catalog/controller.py:21` |
| N-a | **Gỡ** ở mã (`site_type_of` ở `doc_service.py:322-331`, `rules.py:137-149`). Migration: xem N2-4 | |
| N-b | **Chưa làm**, đã ghi rõ ở `api.md:105-106` và chú thích `warehouse_schema.py` | Đúng như người viết báo |
| N-c | **Gỡ.** Màn 1 dùng `_site_short_accs` cùng `_short` của màn 2 | `stock_matrix.py:365-412` |
| N-d | **Gỡ một phần.** POST và dòng mới của CSV trả 400 kèm câu chỉ sang màn mới. PATCH vẫn lờ bốn cờ trong im lặng (`WarehouseUpdate` không khai, Pydantic bỏ qua); chấp nhận được vì không ghi gì sai | `warehouse_rules.py:134-138` |
| N-e | **Gỡ một phần** (người viết tự báo). Mức đọc một truy vấn (`_levels_many`), màn 7 dựng một mã, `open_transits` lọc trước. Còn: đọc toàn bộ bảng tồn mỗi lần gọi, `warehouse-tree` đọc hai lần (`stock_matrix.py:492`, `:498`), chưa có chỉ mục. Lọc trước sinh lỗi mới N2-3 | |
| N-f | **Gỡ.** Bỏ dòng Hủy khỏi `total_value` | `stock_matrix.py:844`; bài kiểm có |
| N-g | **Gỡ.** api.md ghi phạm vi từng đường, N-b, nhật ký đổi | `api.md:50`, `:55`, `:136` |
| N-h | **Gỡ** phần lớn: có bài phạm vi công ty, mức chung, màn 1 trừ đang tới, đường cũ PATCH / DELETE / CSV, sổ màn 7 phân trang, ghi phiếu theo kho cha, tra cứu theo kho con | `test_kho_ba_cap_cr810.py:115-480` |
| G1, G2, G3 | **Gỡ** | `from_site_id` / `to_site_id`; `warehouse_admin.py:187-189`; `short_count` null |
| G4..G7 | Chưa làm (G7 chờ A1) | |
| N1..N7 bước 1 | **Gỡ** cả bảy ở máy chủ: N1 (`site_type_of` + `stock818`), N2 (`NON_PURCHASING_WAREHOUSE_TYPES` có PORT, `is_purchasing_warehouse` theo cấp, cờ `purchasable`), N3, N4 (`_ours` dừng migration, thử thật ở V2.4), N5 (VANCHUYEN1 loại 0, tên *Hàng đang đi đường*), N6 (bài bộ mã, mẫu kho con, `contact_email` 422 ở `test_kho_danh_muc.py:288-320`), N7. Ô chọn kho phía giao diện dùng `purchasable` là việc cụm (b) | |

### V2.3. Lỗi

**Chặn**

**C6. Số phiếu lần nhập gần nhất ở tra cứu theo kho con, mở dòng Kho tổng, màn 7 lộ phiếu của công ty khác.** `stock_matrix.py:911-927`
(`_last_in_docs`, gọi ở `sub_rows` `:891`, `:899`) lấy dòng sổ dương mới nhất theo cặp (mã, kho con), không theo công ty và không qua phạm
vi. Kho con hệ thống (Kho cảng, Đang vận chuyển) không thuộc công ty nào nên luôn chứa hàng nhiều công ty; kho vật lý dùng chung cũng vậy.
Kịch bản (đã chạy): công ty A nhập 5 vào Hàng về cảng, sau đó công ty B nhập 7; người phạm vi công ty A gọi `lookup?mode=sub` thấy dòng
5 của mình kèm `last_in_doc_code = PN00002` và `last_in_doc_id` là phiếu của công ty B. Cùng hàm chạy cho `total-matrix/expand` và
`items/{code}` (`subs[]`). Sửa: khóa thêm `company_id` (dòng của `sub_rows` gộp nhiều công ty thì lấy phiếu mới nhất trong các công ty
người xem thấy), hoặc thêm `scope_condition(StockLedger, "stock", ...)` vào truy vấn; thêm một bài kiểm hai công ty ở kho con hệ thống.

**Nên sửa**

**N2-1. Mức chung khi mọi thương hiệu đã có mức riêng sinh dòng ma.** `stock_matrix.py:222-232`: không còn dòng nào chưa có mức riêng thì
`_host` tạo dòng (mã, không thương hiệu) trống và gắn mức chung vào đó. Kịch bản (đã chạy): IDA 30 mức 40, ABA 50 mức 60, thêm mức chung 60:
màn 2 có thêm dòng tồn 0, mức 60, thiếu 60; `short_items = 3`, màn 1 `short_count = 3`. Mã chỉ thiếu 20 nhưng báo thiếu 80. Sửa: khi mọi
dòng đã có mức riêng thì bỏ qua mức chung (hoặc so mức chung với tổng mọi dòng); cần A1 chốt một luật rồi ghi vào api.md.

**N2-2. Dòng mang mức chung không có cờ ở hợp đồng.** `Acc.level_common` không ra ngoài (`stock_matrix.py:587-590`, `:742-748`). Ca IDA 30,
ABA 50, mức chung 60: dòng IDA hiện `min_qty = 60`, `short_qty = 0`, dòng ABA trống mức. Người xem đọc là *IDA có mức 60*. Sửa: trả
`level_common: bool` ở `SiteMatrixRow`, `TotalMatrixRow`, `LookupItemRow` để màn ghi *mức chung của mã*.

**N2-3. Lọc trước phiếu gửi theo TỔNG số làm mất dòng còn trên đường.** `transit_service.py:73-84` so tổng số gửi với tổng số đã nhận của cả
phiếu, trong khi phần sau (`:95-107`) tính theo từng khóa (mã, thương hiệu, tình trạng, chủ hàng). Kịch bản (đã chạy, dựng phiếu nhận tay
vì cụm c chưa có): phiếu gửi chai 10 + nhãn 10; phiếu nhận chai 12 + nhãn 8. Trước khi nhận: hai dòng còn đi. Sau khi nhận: tổng 20 = 20 nên
phiếu bị lọc, nhãn còn thiếu 2 biến mất khỏi *Đang tới*, `transit-docs`, Kho tổng. Bản trước lần sửa vẫn hiện nhãn 2. Sửa: nhóm cả hai phía
theo (phiếu, mã, thương hiệu, tình trạng, chủ hàng) trong SQL, giữ phiếu có ít nhất một nhóm còn dương; hoặc ghi luật cụm c *phiếu nhận
không được vượt số gửi của từng dòng* và kiểm ở luật phiếu.

**N2-4. `stock818` bị sửa sau khi đã đẩy và đã chạy.** `stock818` có từ `dd7b33e35` (đã ở `origin/erp-v2` và `origin/feature-product` lúc
09:07); `1d4128d1c` thêm câu chép loại 4 / 5 (`stock818_vanchuyen1_khong_loai.py:29-33`). DB nào đã ở `stock818` (local của người viết
theo lời điều phối; dev nếu đã nâng trong khoảng 09:07..09:55) sẽ không chạy câu mới. Thiệt hại chỉ có khi DB đó chạy `stock815` bản đầu
(`8ae195f8d` / `aef7f7b62`, kho con hệ thống loại 0); bản từ `4273aa306` đã chép loại sẵn. Với mã hiện tại, ghi phiếu, luật 31, cây kho,
bảng tồn, cờ `purchasable` đều đọc theo kho cha nên đúng; còn hai chỗ đọc cột của chính kho con: KB13 *Sổ tổng theo kho tổng*
(`report_service.py:662`, cột *Đang đi đường* ra 0) và `toIsTransit` của màn phiếu v2 (`stock-doc-detail-page.tsx`). Rủi ro thấp,
nhưng lệ đã chạy thì không sửa. Đề nghị: thêm `stock819` chỉ chứa ba câu UPDATE đó (chạy lại được, đã thử ở V2.4), giữ `stock818` như
hiện tại (không sửa nữa); hoặc nếu A1 xác nhận dev chưa nâng thì chạy tay câu UPDATE ở local và ghi vào phase-01. Không cần lùi.

**N2-5. Người không có `purchase_order.read` thấy *ĐMH đang về* = 0 và *Cần đặt thêm* phồng lên.** `stock_matrix.py:189`, `:741`.
Kịch bản (đã chạy): Kho tổng mức 100, dùng được 30, ĐMH còn về 50. Người có quyền ĐMH: thiếu 70, đang về 50, cần đặt thêm 20. Người
chỉ có `stock.read` (vai quản trị kho mẫu): thiếu 70, đang về 0, cần đặt thêm 70; lọc `incoming=1` ra 0 mã. Hai người nhìn cùng một mã
ra hai con số đặt hàng, người thứ hai có thể đặt trùng 50. api.md (`:50`) có ghi *thiếu quyền thì 0* nhưng màn không phân biệt được *0 thật*
với *không được xem*. Đề nghị: thiếu `purchase_order.read` thì `incoming_qty = null`, `reorder_qty = null` (vẫn trả `short_qty`), thêm
`can_see_incoming: bool` ở gốc (cạnh `can_see_value`); màn hiện ô *Cần đặt thêm* là *—* kèm gợi ý *cần quyền xem ĐMH*; `incoming=1`
trả 400 hoặc bỏ qua khi thiếu quyền. Người có quyền ĐMH phạm vi hẹp (phòng, công ty) vẫn nhận số trong phạm vi: ghi rõ ở api.md là
*Cần đặt thêm* chỉ trừ ĐMH trong phạm vi người xem.

**Gợi ý**

| # | Tệp:dòng | Mô tả |
|---|---|---|
| G2-1 | `item_detail.py:156-158` | Trang vượt cuối (`moves` rỗng) trả `moves_opening_qty` = tồn cuối kỳ (thử: 6 111) thay vì tồn đầu kỳ (1 150). Vô hại vì không có dòng; nên trả `period.opening` hoặc 0 cho nhất quán |
| G2-2 | `catalog/warehouse_rules.py:72-74` | PATCH đường cũ vẫn đổi `warehouse_type` của kho con thường sang 1..3 (NM1 sang 2 ra 200). Mã kho mới đọc theo cha nên không hỏng số, nhưng `report_service.py:508` lọc nơi gia công theo cột của chính kho. Nên chặn đổi loại ở cấp 2 có cha |
| G2-3 | `c508db962` `stock_matrix.py` `_last_in_by_balance` | Dòng sổ dương của phiếu hủy (đảo một phiếu xuất) cũng thành *lần vào gần nhất*. Có thể lọc `is_reversal = false` nếu D6 muốn phiếu vào thật |
| G2-4 | `stock815_kho_ba_cap.py` | Dừng ở mã trùng thì cột mới đã thêm (DDL MySQL không lùi), dòng chưa ghi; chạy lại sau khi đổi mã thì qua. Ghi câu này vào phase-01 để người chạy prod khỏi hoảng |

### V2.4. `c508db962` (D6) theo lời nhờ của điều phối

- **Lộ phiếu công ty khác qua `last_in_doc_code` ở `SubStockRow`: không.** `_last_in_by_balance` khóa theo đủ khóa dòng tồn, gồm
  `company_id`; chỉ trả cho dòng tồn đã qua `scope_condition(StockBalance, "stock")`, nên phiếu trả ra cùng công ty với dòng tồn. Truy vấn
  có đọc dòng sổ của công ty khác trong kho con (không lọc phạm vi) nhưng không đưa ra ngoài. Lỗ thật nằm ở hàm cũ `_last_in_docs` (C6).
- **N+1: không.** Bốn truy vấn cố định mỗi lần gọi (gộp `max(id)`, đọc dòng sổ, phiếu, lý do), không theo số dòng. Truy vấn gộp quét mọi
  dòng sổ dương của kho con (không lọc mã theo trang); chấp nhận được, đo lại khi dữ liệu thật vào.
- Chưa chạy bài kiểm của commit này (container rà dựng từ `ffaa3ed4d`).

### V2.5. Đã chạy

Xuất `ffaa3ed4d` ra `D:\tmp\ra810a2`; container riêng `ra810a2` (ảnh `procurement-tool-api:latest`, mount `backend` vào `/app`, `test`
vào `/app/test`, `PYTHONPATH=/app`) cùng MySQL tạm `ra810a2-db` (mysql:8.0, mạng riêng, bí danh `db`). Không đụng cây chung, không đụng
`procurement-tool-db-1`. Đã xóa hai container và mạng sau khi chạy.

| Lệnh | Kết quả |
|---|---|
| `pytest test_kho_ba_cap_cr810.py test_kho_danh_muc.py test_pham_vi_luat_bat_bien.py --timeout=300` | 90 đạt (59 giây), BB4 xanh |
| `pytest test/backend/test_kho_*.py -n 3 --timeout=300` (15 tệp) | 200 đạt. Có MySQL tạm làm `db` nên không còn chậm vì dò tên máy như vòng 1 |
| Bài thử tay `test_ra_tay_810a_v2.py` (chỉ ở thư mục tạm, tám ca) | C2, C3, C4, C5 hết; sổ màn 7 với 123 dòng trong kỳ + 3 dòng trước kỳ, ngày lộn xộn so với id, nhiều dòng cùng giờ: trang 1, 2, 3 đúng dòng (50, 50, 23), đúng thứ tự, `moves_opening_qty` 4 100 / 2 023 / 1 150 khớp tính tay, `moves_opening_value` và cột *Tồn sau* khớp; ra N2-1, N2-3, N2-5, C6, G2-1, G2-2 |
| Migration trên MySQL tạm (bảng tối thiểu ở `stock814`) | `upgrade stock815` / `downgrade stock814` / `upgrade` / `upgrade head` qua `gopsp817` tới `stock818`: đúng sáu dòng, đúng cấp, loại, cờ; lùi chỉ xóa dòng máy tạo, giữ kho cũ. Mã `KHOCANG` của người dùng có sẵn: dừng kèm câu báo, không ghi đè, `alembic_version` giữ `stock814`; đổi mã rồi chạy lại qua. Giả lập DB chạy bản đầu (kho con loại 0, VANCHUYEN1 loại 1 tên cũ) rồi chạy lại `stock818`: ra loại 4 / 5, VANCHUYEN1 loại 0, tên *Hàng đang đi đường*. `alembic heads` một đầu `stock818` |

Chưa rà: giao diện (`typecheck`, `vitest`), đối chiếu từng trường với bản phác 9, dev đã nâng `stock818` bản đầu hay chưa (quyết định N2-4).

## Vòng 3 (14/12/2026)

Rà `84a79f7bf` (gộp ở `12317ea26`). Khoảng `84a79f7bf..12317ea26` không đổi `backend/app/modules/stock` và `backend/migrations`. Số dòng theo
bản ở `12317ea26`. Tự đọc mã và tự chạy thử, không dựa vào lời báo của người viết.

### V3.1. Kết luận

**Không còn lỗi chặn.** C6 đã gỡ thật, thử trên mọi màn dùng hàm. N2-1..N2-5 đạt; còn một ca biên của mức chung lệch với api.md (N3-1)
và một lỗi ghi phiếu chuyển có từ trước, không thuộc lần sửa này (N3-2, lỗi `to_brand_id` Agent 2 nêu, kèm lỗi cùng gốc với lô).

### V3.2. Từng điểm

| Điểm | Kết quả | Bằng chứng |
|---|---|---|
| C6 số phiếu lần vào gần nhất | **Đạt** | `_last_in_docs` (`stock_matrix.py:952-975`) khóa theo (mã, thương hiệu, kho con), lọc `viewer.scope(StockLedger)` (`:963`), lọc `company_id` gửi lên, bỏ phiếu hủy. Thử tay ở KHOCANG1: A nhập 5, B nhập 7, rồi B nhập 3 thương hiệu ABA. Người phạm vi công ty A gọi `lookup?mode=sub` (không lọc, `company_id` = A, `company_id` = B), `total-matrix/expand`, `items/{code}` (Kho tổng và `site_id` = Kho cảng), màn 2 `sub_id` = KHOCANG1: mọi `last_in_doc_id` là phiếu của A, `company_id` = B ra rỗng. Kho con thường NM1 hai công ty: cùng kết quả ở `lookup?mode=sub`, `items?site_id=`, màn 2 `sub_id`; người xem mọi công ty lọc `company_id` = A ra phiếu A, không lọc ra phiếu mới nhất (B), đúng |
| C6 đường khác trả số phiếu, ngày | **Đạt** | Đã soát mọi chỗ trả `doc_code` / `doc_no` / `last_in_*` ở `stock_matrix.py` và `item_detail.py`: `_last_in_by_balance` (màn 2 cách xem kho con) đọc sổ không lọc phạm vi nhưng khóa theo đủ khóa dòng tồn gồm `company_id`, chỉ gắn vào dòng tồn đã qua phạm vi; sổ màn 7 qua `_ledger_query` có `scope_condition(StockLedger, "stock")`; `transit[]`, `transit-docs` qua `_transits` có phạm vi trên `StockDoc`; phiếu nhận của ĐMH ở màn 7 chỉ lấy theo ĐMH đã qua phạm vi `purchase_order`. Không trả tên người. Thử tay: B chuyển 4 từ NM1 sang Đang vận chuyển; người phạm vi A thấy sổ màn 7 chỉ phiếu A, `transit[]` và `transit-docs` rỗng |
| N2-1 mức chung | **Đạt**, trừ N3-1 | `_attach_levels` (`stock_matrix.py:233-246`). IDA 30 mức 40, ABA 50 mức 60, thêm mức chung 60 (cả kho vật lý và Kho tổng): màn 2, 3, 8 đều hai dòng, không dòng ma, `short_items` = 2, màn 1 `short_count` = 2. ABA mức 60 + mức chung 60, không mức IDA: dòng IDA mang mức chung, thiếu 30; ABA thiếu 10. Mã chưa có tồn, chỉ mức chung 60: một dòng không thương hiệu, thiếu 60 |
| N2-2 cờ `level_common` | **Đạt** | Có ở `SiteMatrixRow`, `TotalMatrixRow`, `LookupItemRow`; đúng `true` ở dòng mang mức chung, `false` ở dòng mức riêng trên cả ba màn. Xem G3-1 về màn 7 |
| N2-3 *Đang tới* theo dòng gửi | **Đạt** | `transit_service.py:76` (gửi: `to_brand_id`, `to_condition`) và `:86` (nhận: `brand_id`, `condition`) khớp `posting_service._line_key(receiving=True)` (`posting_service.py:108-111`) và khóa bên ra của phiếu nhận. Bài `test_dong_con_tren_duong_tinh_theo_tung_dong_gui` (chai 12 / nhãn 8 trên gửi 10 / 10) xanh; thử thêm hàng Lỗi `condition` 3 → `to_condition` 3: còn 6 trước khi nhận, hết sau khi nhận. Thử phiếu gửi không ghi `to_brand_id`: số dư VANCHUYEN1 và `open_transits` đều mang thương hiệu trống, khớp nhau (lỗi nằm ở chỗ ghi sổ, xem N3-2) |
| N2-4 migration | **Đạt** | `stock818` ở `12317ea26` giống hệt bản `dd7b33e35` (`git diff` rỗng). `stock819` trên MySQL 8.4 tạm (bảng tối thiểu, `alembic_version` = `stock818`, kho con hệ thống loại 0, thêm một dòng mã `KHOCANG` cấp 2 của người dùng): `upgrade` ra VANCHUYEN1 4, KHOCANG1 5, KHOCANGQ 5, không đụng dòng cấp 2 trùng mã và kho thường; `downgrade stock818` chạy, không đổi dữ liệu (đúng thiết kế); đặt lại loại 0 rồi `upgrade` lần hai: cùng kết quả. Câu `UPDATE ... IN (SELECT id FROM (SELECT ...) AS p)` không vướng lỗi 1093 trên 8.4. `alembic heads` một đầu `stock819` |
| N2-5 quyền ĐMH | **Đạt** | Người thiếu `purchase_order.read`: màn 2, 3, 8 (`item`), màn 7 (Kho tổng và theo kho) trả `incoming_qty` / `reorder_qty` null, `can_see_incoming` = false; `_incoming` trả rỗng ngay đầu hàm nên không số ĐMH nào vào `Acc`. Không lộ qua đường khác: `kpi` không có trường dựa trên ĐMH; xếp theo `incoming_qty` / `reorder_qty` ra 200 với mọi ô null (thứ tự không dò được gì); lọc `incoming=1` bị bỏ qua; lọc `short=1` chỉ dựa `short_qty` (không trừ ĐMH); `lookup?mode=sub` không có trường ĐMH; màn 1 không có trường ĐMH; `purchase_orders` màn 7 null |

### V3.3. Phân trang sổ màn 7 (theo lời nhờ thêm của điều phối)

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| Số dư đầu trang + các dòng = Tồn sau từng dòng | **Đạt** | `item_detail.py:145-163`. Thử tay 80 dòng trong kỳ chia hai công ty (ngày lộn xộn so với id), tồn trước kỳ A 100, B 1 000; người phạm vi công ty A có `stock_value.read` phạm vi công ty: trang 1 đúng 40 dòng của A, `moves_total` 40, `moves_opening_qty` 100 (chỉ tính A), cộng dồn từng dòng khớp `balance_qty`, `moves_opening_value` 1 000 khớp. Vòng 2 đã thử 123 dòng một công ty, ba trang |
| Không lộ tiền khi thiếu `stock_value.read` | **Đạt** | `moves_opening_value`, `period`, `unit_cost`, `in_value`, `out_value`, `balance_value`, `purchase_orders` đều null |
| Trang trống (G2-1) | **Đạt** | Trang 9: `moves` rỗng, `moves_opening_qty` 100 = tồn đầu kỳ, `moves_opening_value` 1 000 |
| Giao diện | **Đạt** | `stock-item-page.tsx:725-799`: nút *Xem cũ hơn* khi `page < pages`, *Xem mới hơn* khi `page > 1`; dòng đầu bảng là *Tồn trước các dòng này* hoặc *Tồn đầu kỳ* ở trang cuối; cột Tồn sau ghi `0` khi số dư bằng 0 (`:883-893`). Trang này không đổi từ `12317ea26` tới `HEAD` (`c98317a3b`). `vitest run src/modules/inventory` trong container `erp`: 39 tệp, 396 bài đạt |

### V3.4. Lỗi

**Chặn:** không có.

**Nên sửa**

**N3-1. Mức chung của mã chưa có tồn bị bỏ khi một thương hiệu đã có mức riêng.** `stock_matrix.py:242`. api.md (`:106-107`) ghi mức
chung có hiệu lực khi *mã chưa có dòng tồn nào*. Nhưng mức riêng gắn trước tạo dòng (mã, IDA) trống, nên `rows` khác rỗng, `free` rỗng và
mức chung bị bỏ. Tái hiện (đã chạy): mã không có tồn, mức IDA 40, mức chung 60 ở kho vật lý và Kho tổng: màn 2, 3 chỉ một dòng IDA thiếu
40, không báo mức chung 60. Sửa: xét `rows` theo dòng có tồn thật (bỏ dòng chỉ do mức riêng tạo), hoặc sửa api.md nếu A1 muốn luật hiện tại.
Ca hiếm, không chặn.

**N3-2. Phiếu chuyển không ghi `to_brand_id` / `to_lot_id` thì hàng sang kho nhận mất thương hiệu / mất lô.** Nhận xét của Agent 2 là
**đúng**, và lỗi rộng hơn: `posting_service.py:110` lấy thẳng `line.to_brand_id`, `line.to_lot_id` cho chân nhận, không lùi về `brand_id`,
`lot_id`. Lỗi có từ trước, không do `84a79f7bf`; `transit_service` chỉ đọc khớp với sổ nên không sai thêm.
- Thương hiệu: biểu mẫu v2 điền sẵn `to_brand_id ?? brand_id` (`frontend-v2/.../utils/stock-doc-form.ts:343`) nên phiếu lập trên màn không
  dính. Dính khi gọi thẳng `POST /api/stock/docs` (Swagger, script, công cụ sau này) mà bỏ trống. Tái hiện (đã chạy): NM1 có IDA 15, chuyển
  10 sang Đang vận chuyển không ghi `to_brand_id`: số dư VANCHUYEN1 thương hiệu trống 10. Số trên màn: Kho tổng tách thành dòng IDA tồn 5
  và một dòng không thương hiệu (`transit_qty` 10, `arriving_qty` 10); màn 2 kho nhận hiện *Đang tới* 10 ở dòng không thương hiệu, nên mức
  riêng của IDA ở kho nhận không được trừ phần đang tới (báo thiếu cao hơn thật); nhận xong hàng nằm ở kho nhận với thương hiệu trống mãi,
  lệch mọi số theo thương hiệu (mức riêng, lọc `brand_id`, xếp hàng giữ hộ).
- Lô: biểu mẫu v2 **không** điền `to_lot_id` (chỉ giữ lại nếu dòng cũ đã có, `stock-doc-form.ts:157`; không có ô nhập). Tái hiện (đã
  chạy): NM1 có lô L1 10, chuyển 4 sang TM1 ghi đủ `to_brand_id`, `to_condition`: TM1 nhận 4 **không lô**. Mọi phiếu chuyển lập trên màn
  của hàng theo lô đều mất lô ở kho nhận.
- Đề nghị: ở `doc_service._sync_lines` (phiếu chuyển), khóa nào không gửi thì chép từ bên đi (`to_brand_id = brand_id`, `to_lot_id =
  lot_id`), còn muốn bỏ thương hiệu thì phải có cách ghi rõ; luật 10 (`rules.py:200-205`) giữ nguyên. Thêm bài kiểm chuyển không ghi hai
  khóa. Việc của phần phiếu (cụm c hoặc CR riêng), không chặn cụm (a). Hàng đã ghi sai trên DB nào thì phải soát bằng sổ.

**Gợi ý**

| # | Tệp:dòng | Mô tả |
|---|---|---|
| G3-1 | `item_detail.py:62-66`, `warehouse_schema.py:439`; `stock-item-page.tsx:312` | Giao diện màn 7 đọc `kpi.level_common` để ghi *(mức chung)*, máy chủ không trả trường này ở `ItemKpi` (Pydantic còn lọc bỏ). Màn 7 không bao giờ ghi *mức chung*. Thêm vào `ItemKpi` (đúng khi mọi mức cộng vào là mức chung) hoặc bỏ ở giao diện |
| G3-2 | `stock_matrix.py:240-245` | Mức chung có thể gắn vào dòng chỉ có hàng giữ hộ (dòng đó đứng đầu `free` khi thương hiệu trống); số thiếu vẫn đúng vì dòng giữ hộ dùng được 0, chỉ là dòng hiện mức nằm ở dòng hàng của người khác. Chưa dựng được ca thật (mẫu kho con không có loại Giữ hộ) |

### V3.5. Đã chạy

Xuất `12317ea26` (`backend`, `test`) ra `D:\tmp\ra810v3`; chạy trong container riêng từ ảnh `procurement-tool-api:latest`, mạng riêng
`ra810v3net` có MySQL 8.4 tạm `ra810v3-db` (bí danh `db`). Không đụng cây chung, không đụng DB local chung. Đã xóa container và mạng tạm.

| Lệnh | Kết quả |
|---|---|
| `pytest test_kho_ba_cap_cr810.py test_kho_danh_muc.py test_pham_vi_luat_bat_bien.py -n 3 --timeout=300` | 94 đạt (60 giây), BB4 xanh |
| `pytest test/backend/test_kho_*.py -n 3 --timeout=300` (15 tệp) | 204 đạt (173 giây) |
| Bài thử tay `test_ra_tay_810a_v3.py` (chỉ ở thư mục tạm, 13 ca): C6 kho con hệ thống / kho con thường / sổ và phiếu đang chuyển, mức chung bốn ca, *Đang tới* không ghi `to_brand_id` và hàng Lỗi, ĐMH qua kpi / xếp / lọc, sổ màn 7 phạm vi công ty, lô khi chuyển | 13 đạt; ra N3-1, N3-2 |
| `alembic upgrade stock819` / `downgrade stock818` / `upgrade stock819` lần hai trên MySQL 8.4 tạm, `alembic heads` | Như V3.2 N2-4 |
| `npx vitest run src/modules/inventory` (container `erp`, chỉ đọc) | 396 đạt |

Chưa rà: `typecheck` / `lint` giao diện; đối chiếu từng trường với bản phác 9.

**Kết luận vòng 3: được nhận.** N3-1, N3-2 và G3-x làm ở cụm sau, không chặn cụm (a).
