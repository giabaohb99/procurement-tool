# CHIA VIỆC VÀ HỢP ĐỒNG API — MÔ HÌNH KHO BA CẤP

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 12/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Thiết kế: [plan.md](plan.md) bản 0.3 (đã gỡ năm điểm chặn của lượt rà). Bản phác: [mockup-chi-tiet-kho.html](mockup-chi-tiet-kho.html) (bản phác 9). Chủ dự án duyệt bản phác
và cho làm trên ERP chính ngày 12/12/2026: **màu sắc, bố cục, cách bày làm theo bản phác**.

## 1. Chia việc

| Phần | Người làm | Nội dung | Phụ thuộc |
|---|---|---|---|
| **A. Nền máy chủ** | Agent 2 | Theo bốn cụm của plan mục 12: (a) mô hình, migration, bộ mã, luật kho con, script chuyển dữ liệu, API danh mục và tồn ở mục 3; (b) màn thủ kho và đồng bộ ĐMH theo kho con mặc định (plan 4.4); (c) chuyển hai bước và tách phiếu (plan 4.2, 4.3, 4.5); (d) báo cáo (Cần đặt thêm, Hủy với kế toán, mã Misa). Danh sách tệp phải đổi: mục 7 của báo cáo rà | Không. Làm TRƯỚC: đẩy mục 3.1 + schema trả về sớm nhất để B, C nối |
| **B. Màn danh mục** | Agent 3 | Menu Kho bốn nhóm; màn 1 Danh mục kho; màn 2 Chi tiết kho vật lý; màn 4 Thêm / sửa kho và kho con | Hợp đồng mục 3; dựng giao diện trước bằng dữ liệu giả trong bài kiểm |
| **C. Màn tồn** | Agent 4 | Màn 3 Kho tổng; màn 8 Tồn kho; màn 7 Chi tiết một mã (thay màn Thẻ kho) | Như B |
| **D. Phiếu, nhật ký, báo cáo** (đợt 2) | Ai xong đợt 1 trước | Màn 5, 6, 9 (làm lại theo bản phác, có hộp Nhận hàng hai bước), màn 10, màn 11 | A xong phần chuyển hai bước |
| Điều phối, rà, gộp | A1 | Chuyển kết quả rà vai thủ kho + kế toán; rà độc lập từng phần trước khi coi là xong; báo chủ dự án | |

Số màn theo bảng mục 5 của `plan.md`.

**Chỗ dừng phần B (12/12/2026, Agent 3).** Mã màn 1, 2, 4 đã viết nhưng CHƯA commit vì chưa qua cổng kiểm (nằm ở worktree
`procurement-cr810b`, chưa nối vào route): kiểu
dữ liệu khớp `warehouse_schema.py` (`types/warehouse-site.ts`), hàm gọi API theo đường mục 3.2 (`api/warehouse-site-api.ts`,
`hooks/use-warehouse-sites.ts`), luật bày số (`utils/site-stock.ts`, `utils/warehouse-tree-rows.ts`,
`utils/sub-warehouse-draft.ts`, `utils/qc-split.ts`), các thành phần (`components/site-form-dialog.tsx`,
`sub-warehouse-editor.tsx`, `site-info-cards.tsx`, `site-stock-panel.tsx`, `qc-done-dialog.tsx`, `sub-warehouse-badges.tsx`)
và hai màn mới ở tệp riêng `pages/warehouse-site-list-page.tsx`, `pages/warehouse-site-detail-page.tsx`; thêm khóa `warehouseTree`, `siteMatrix` ở
`shared/constants/query-keys.ts`, tùy chọn `enabled` cho `useItemGroupOptions`. Route
`/inventory/warehouses` và `/:id` vẫn chạy màn cũ (khung CRUD). Chưa có bài kiểm cho phần mới. Việc kế: (0) chạy cổng kiểm cho phần mã trên rồi commit; (1) viết bài kiểm
dữ liệu giả cho ba màn; (2) nối hai màn mới vào route, gỡ màn cũ (`config/warehouse-crud.tsx`, `warehouse-columns.tsx`, bốn
tab `components/warehouse-*-tab.tsx`, `warehouse-children-table.tsx`, `warehouse-ref-fields.tsx`) và thay
`pages/warehouse-detail-page.test.tsx`; (3) nối API thật khi Agent 2 xong bước 2, link mã hàng đổi sang `appRoutes.inventory.stockItem(code, siteId)` (đường *Kiểm xong*
`POST /api/stock/subs/{id}/qc-done` là tên đề xuất, chưa có trong hợp đồng); (4) sắp lại menu bốn nhóm sau khi merge ba mục
của Agent 4 (Kho tổng, Tồn kho, chuyển hướng `production-stock`), Tồn theo Thu mua chỉ bỏ khỏi menu. Bỏ tab Thủ kho thì
chưa có chỗ gán thủ kho trên giao diện mới: cần A1 chốt chỗ đặt.

**Phần B, các mục rà để lại (14/12/2026).** Lượt rà 1 (`reports/ra-ma-phan-b.md`) đã sửa ở cef0f50d2. G4 (hỏi trước khi
điền lại bảng mẫu) sửa riêng ở 55e898a45. Các mục còn lại, mỗi mục một lý do:

- N5: bảng kho con thiếu `owner_id`, `company_id` ở khóa dòng; phải chờ máy chủ trả thêm hai trường, A1 chuyển Agent 2.
- N8: ô *Nhận phân loại hàng* bày hết thẻ; muốn thu gọn phải sửa ô chọn nhiều dùng chung, để lượt riêng.
- G1: *Sửa kho con* chưa cuộn tới phần kho con; lỗi nhỏ, để lượt sau.
- G3: mã quá 25 ký tự hoặc có gạch đã bị máy chủ chặn bằng 422 kèm câu báo; giao diện chưa chặn trước.
- G5: máy chủ chưa chặn `internal-move` đi từ Lỗi / Hủy; thuộc phần A.
- G6: `rowKeyboardOpen` thiếu vai trò, nhãn đọc màn hình và Ctrl + Enter; nằm ở bảng dùng chung, để lượt riêng.
- G8: phiếu chuyển mở từ hộp D15 hiện số id khi danh mục chưa tải xong; màn phiếu của Agent 4.
- G10: chỉ là ghi nhận mã chết, không có việc phải làm.

## 2. Luật chung cho cả ba phần

1. Làm ở **worktree riêng**, nhánh tính từ `origin/erp-v2`; đẩy lên `erp-v2` theo luật đẩy mã: fetch + merge (cấm rebase, cấm đẩy ép), soát dấu
   xung đột, `git add` đúng tệp của mình, cổng kiểm một lần đúng phần sửa. Có migration thì `alembic heads` phải còn một đầu.
2. Thông điệp commit mở đầu `bao-CR-810 Kho: ...`, cuối có `Co-Authored-By`.
3. Giao diện theo luật frontend-v2 (`DataTable`, TanStack Query, `apiGet`...). Màu nhãn kho con theo bản phác: Dùng được xanh lá, Chờ kiểm vàng,
   Lỗi đỏ, Giữ hộ xanh dương nhạt, Hủy xám, kho hệ thống tím, Kho tổng chàm. Đặt các màu này **một chỗ** trong phân hệ `inventory`, không rải.
4. **Cột tiền chỉ hiện khi có quyền `stock_value.read`**: máy chủ trả `null` cho mọi trường tiền khi thiếu quyền; giao diện ẩn cột, không cho xếp.
5. Không chạy script ghi dữ liệu trên DB dev / prod. Chạy ở local được.
6. Phiên đăng nhập localhost:8083 có thể đã hết hạn: cần soát màn bằng trình duyệt thì báo A1 để nhờ chủ dự án đăng nhập; không gõ mật khẩu.
7. Mỗi phần xong: báo A1 kèm mã commit, danh sách tệp, bài kiểm đã chạy. A1 cho agent rà độc lập rồi mới coi là xong.
8. Đụng tệp chung (`inventory/routes.tsx`, menu phân hệ, `core/stock_codes.py`): chỉ THÊM dòng, fetch + merge ngay trước khi đẩy.

## 3. Hợp đồng API (Agent 2 làm, B và C dùng)

Tên đường dưới là đề xuất; Agent 2 được đổi nhưng phải ghi lại vào mục này và `doc/erp/kho/tai-lieu-ky-thuat/api.md`, rồi báo A1 để chuyển B, C.

### 3.1. Bộ mã và cột mới

- `WarehouseLevel`: `TOTAL = 0`, `SITE = 1`, `SUB = 2` → cột `tab_warehouse.level`.
- `SubWarehouseKind`: `USABLE = 1`, `PENDING_QC = 2`, `DEFECT = 3`, `HELD = 4`, `SCRAP = 5` → cột `tab_warehouse.sub_kind` (chỉ cấp 2).
- `WarehouseType` thêm `PORT = 5` (Kho cảng). `TRANSIT` chỉ còn là Đang vận chuyển.
- Cột mới: `ward`, `province`, `contact_email`, `receiving_hours`, `sort_order` (thứ tự cột kho con). Ghi chú giao hàng dùng `note`.
- Bộ mã khai ở `backend/app/core/stock_codes.py` (nạp qua `code_sets.py`), sinh bản TypeScript bằng `gen_status_ts.py`.
  `SubWarehouseKind` có thêm `NONE = 0` (kho tổng, kho vật lý, kho cũ chưa xếp, và kho con `VANCHUYEN1`). Migration `stock815` tạo
  `KHOTONG`, `VANCHUYEN` (kho con `VANCHUYEN1` *Hàng đang đi đường*, không mang loại kho con: tình trạng của dòng quyết định), `KHOCANG`
  (kho con `KHOCANG1` *Hàng về cảng* Dùng được, `KHOCANGQ` *Chờ thông quan* Chờ kiểm). Kho con hệ thống chép loại địa điểm của cha (4 / 5).
  Migration `stock818` sửa `VANCHUYEN1` ở DB đã chạy bản đầu của `stock815`; `stock819` chép loại 4 / 5 xuống mọi kho con của
  `VANCHUYEN`, `KHOCANG` (mỗi kho cha một câu UPDATE, phủ đủ `VANCHUYEN1`, `KHOCANG1`, `KHOCANGQ`; chạy lại được; không sửa `stock818` đã đẩy).
  **Cảnh báo `stock815` dừng giữa chừng** (gặp mã trùng không phải dòng máy tạo): MySQL không lùi DDL, nên bảy cột mới đã thêm; dòng máy
  tạo trước chỗ dừng có thể đã ghi; `alembic_version` vẫn `stock814`. Đổi mã trùng trên màn danh mục kho rồi chạy lại `upgrade`: cột đã
  có thì bỏ qua, dòng của máy thì đặt lại cấp / loại, không tạo trùng.
- **Ô chọn kho của YCMH, ĐMH chỉ hiện kho vật lý** (plan 4.4; đính chính 14/12: Kho cảng KHÔNG chọn được ở ĐMH, việc nhận ở cảng thuộc
  bước nhận). `GET /api/warehouses` trả thêm `purchasable` cho mỗi dòng; ô chọn của v1, v2 lọc theo cờ này, nhãn của dòng cũ vẫn tra trên
  cả danh sách. Luật ở `catalog/warehouse_rules.py::is_purchasing_warehouse` (kho cũ chưa xếp giữ luật cũ tới khi chạy script chuyển dữ liệu).

### 3.2. Đường API

| Đường | Dùng cho | Trả về chính |
|---|---|---|
| `GET /api/stock/warehouse-tree` | Màn 1 | Kho tổng; mỗi kho vật lý: thông tin, địa chỉ, danh sách kho con (mã, tên, loại, thứ tự, đang có tồn), số mã còn hàng, số mã thiếu; hai kho hệ thống |
| `POST /api/stock/sites` | Màn 4 | Tạo kho vật lý, máy tạo kho con theo mẫu loại địa điểm (plan mục 2.4) |
| `PATCH /api/stock/sites/{id}` | Màn 4 | Sửa thông tin, địa chỉ |
| `POST /api/stock/sites/{id}/subs`, `PATCH /api/stock/subs/{id}`, `DELETE /api/stock/subs/{id}` | Màn 4 | Thêm, sửa (tên, loại khi chưa có phiếu, thứ tự, ngừng dùng), xóa khi chưa có phiếu |
| `GET /api/stock/sites/{id}/matrix` | Màn 2 | Mỗi mã một dòng: số theo từng kho con, tồn tại kho, giá bình quân, giá trị, hủy, đang chuyển tới, ĐMH đang về, mức tối thiểu, thiếu, tình trạng. Lọc: `q`, nhóm hàng, thương hiệu, `short`, `defect`, `pending_qc`, `incoming`. `sub_id=` thì trả tồn riêng một kho con (kèm lần nhập, lần xuất gần nhất) |
| `GET /api/stock/total-matrix` | Màn 3 | Mỗi mã một dòng: số theo từng kho vật lý, Đang vận chuyển, Kho cảng, kho tổng, giá trị, trong đó lỗi, hủy, ĐMH đang về, mức, thiếu; `expand` trả số theo kho con và phiếu đang chuyển của một mã |
| `GET /api/stock/transit-docs` | Màn 3 | Phiếu đang vận chuyển, số ngày, lọc quá N ngày |
| `GET /api/stock/lookup?mode=item\|sub` | Màn 8 | `item`: dùng được, lỗi, chờ kiểm, đang vận chuyển, Kho cảng, kho tổng, hủy, ĐMH đang về, BQ, giá trị, mức, tình trạng. `sub`: mỗi mã mỗi kho con một dòng (có giữ hộ) |
| `GET /api/stock/items/{product_code}?site_id=` | Màn 7 | Không có `site_id` = Kho tổng. Số theo kho con, tiền trong kỳ (đầu kỳ, nhập, xuất, cuối kỳ), các lần nhập xuất kèm tiền, các ĐMH của mã (lần giao, YCTT, đã trả) |
| `POST /api/stock/subs/{id}/qc-done` | Màn 2, 9 (cụm c) | *Kiểm xong* ở kho con Chờ kiểm: mỗi dòng (công ty, mã, thương hiệu, lô, chủ hàng) số đạt, số không đạt; máy tách phiếu chuyển theo C1, xác nhận trong một giao dịch. Dạng dữ liệu ở `api.md` mục 2 |
| `POST /api/stock/docs/internal-move` | Màn 2 (D15, đã có 14/12) | *Ghi nhận* chuyển giữa hai kho con cùng kho vật lý: lập và xác nhận ngay, không duyệt, không bắt lý do; danh sách Phiếu kho ẩn mặc định. Vào Lỗi / Hủy thì dùng phiếu chuyển thường, máy xếp là *chuyển lỗi / hủy* (bắt lý do). Dạng dữ liệu ở `api.md` mục 1 |
| `GET /api/stock/sites/{id}/keepers`, `POST` cùng đường, `DELETE /api/stock/sites/{id}/keepers/{keeper_id}` | Màn 4 (cụm b) | Gán thủ kho theo kho vật lý (gồm mọi kho con), thay tab Thủ kho cũ (plan mục 6, 7.2) |
| `POST /api/stock/docs/{id}/receive` | Màn 6 (đợt 2) | Kho đến nhận phiếu chuyển hai bước, số thực nhận, cách xử lý phần thiếu (còn trên đường, hao hụt, lỗi) |

**Đã chốt 12/12/2026 (Agent 2, theo đề xuất dạng dữ liệu của Agent 4):** dạng trả về đầy đủ ở `doc/erp/kho/tai-lieu-ky-thuat/api.md`
mục 2 và lớp Pydantic `backend/app/modules/stock/warehouse_schema.py`. Đổi so với bảng trên: phần mở dòng màn 3 là đường riêng
`GET /api/stock/total-matrix/expand?product_code=`; `transit-docs` nhận `late_days`, `only_late`; danh sách trả `items` + `total` + `kpi`;
tên trường `incoming_qty` (ĐMH đang về), `by_site` / `by_sub` (số theo cột).

Luật số theo mục 3 của `plan.md` bản 0.3 (bảng theo từng cấp 3.1). Đổi tên so với bản phác 8: cột *Đang chuyển tới* thành **Đang tới**, *Thiếu* thành **Thiếu so với mức**; báo cáo đề xuất đặt dùng **Cần đặt thêm**. Dòng gộp nhiều công ty chỉ trả tiền khi người xem được xem tiền mọi công ty trong dòng (plan 3.2); màn 3, 7, 8 nhận tham số `company_id`.

`SubOut` (cây kho, sửa kho con) có thêm `item_count`: số mã đang có tồn khác 0 trong kho con đó.

**Sửa theo bản rà phần C ([reports/ra-ma-phan-c.md](reports/ra-ma-phan-c.md)), ngày 14/12/2026:** sổ màn 7 (`moves[]`) xếp cũ trước,
khóa phụ `id`, tồn đầu kỳ vẫn ở `period`; `direction` (`out` / `in`) theo kho đang xem trên `transit[]` màn 7 và dòng `transit-docs`
(nhận thêm `site_id`); mọi đường có `sort_by` để ô trống xuống cuối và có khóa phụ cố định (cùng nghĩa `core/sort_order.py`, làm trong
bộ nhớ vì dòng được gộp sau truy vấn), truy vấn tồn có `order_by`. Ô lọc nhận ở máy chủ: *Chỉ mã thiếu* / *Chỉ mã có lỗi* / Chờ kiểm
ở cách xem kho con (`short`, `defect`, `pending_qc` đi cùng `sub_id`), *Giữ hộ* ở Kho tổng (`sub_kind=4`, dòng có `held_qty`).

### 3.3. Thay đổi mã cũ (Agent 2)

Theo mục 6 và 7 của `plan.md`: bỏ kiểm vòng lặp cha ở `catalog/warehouse_rules.py`, suy `condition` và `owner_type` từ loại kho con nhận,
script chuyển dữ liệu cũ (chạy thử in danh sách trước; chỉ chạy ở local), bỏ `is_group` / `is_defect` / `uses_stock_ledger` khỏi API ghi.

Sửa theo bản rà bước 1 ([reports/ra-ma-phan-a-buoc-1.md](reports/ra-ma-phan-a-buoc-1.md)), ngày 14/12/2026:

| Điểm | Đã sửa |
|---|---|
| N1 | Kho con hệ thống mang loại của cha (4 / 5): KB13 và form phiếu dò *đang đi đường* đúng (cụm a) |
| N2 | `NON_PURCHASING_WAREHOUSE_TYPES` thêm Kho cảng; `is_purchasing_warehouse` chỉ nhận kho vật lý thường, loại mọi kho con và `VANCHUYEN1` |
| N3 | Cờ `purchasable` + lọc ô chọn kho YCMH / ĐMH ở v1, v2; danh mục cũ và CSV không sửa / xóa dòng hệ thống (kể cả kho con của chúng); `VANCHUYEN1` đổi tên *Hàng đang đi đường* |
| N4 | `stock815` gặp mã trùng mà không phải dòng máy tạo thì dừng kèm câu báo mã; đường lùi chỉ xóa dòng máy tạo |
| N5 | `VANCHUYEN1` loại 0 (`stock815` mới + `stock818` cho DB cũ); chú thích `warehouse_schema.py` chỉ còn `None` ở Đang vận chuyển |
| N6 | Bài kiểm: bộ mã `warehouse_level`, `sub_warehouse_kind`, `PORT`; mẫu kho con và luật số theo plan 2.3, 2.4; schema `SiteCreate`; cờ `purchasable`, bảy trường của `/api/warehouses`; `item_count` |
| N7 | Danh mục cũ (form v2, API, CSV) không tạo / đổi sang loại 4, 5 |
| G1, G2, G3, G6 | `_columns()` thay `Column.copy()`; câu Kho cảng ở 3.1; chú thích `export_log/registry.py`; chú thích `WarehouseType` |

**Cách thử migration ở local** (người rà lặp lại được; không đụng DB dùng chung): dựng MySQL riêng
`docker run -d --rm --name kho815db --network kho815net -e MYSQL_ROOT_PASSWORD=... -e MYSQL_DATABASE=kho815_thu mysql:8.4`, tạo
`tab_warehouse`, `tab_item_group` tối thiểu và `alembic_version` = `stock814`, rồi chạy `alembic upgrade stock815` / `downgrade stock814` /
`upgrade stock815` trong ảnh `procurement-tool-api` với `DB_HOST=kho815db`. Ba ca: mã `KHOCANG` của người dùng có sẵn (phải dừng, không
ghi đè), lên / lùi / lên, và `stock818` (thêm dòng `mancc815` vào `alembic_version` để qua bản gộp `gopsp817`).

Sửa theo bản rà cụm (a) ([reports/ra-ma-phan-a-cum-a.md](reports/ra-ma-phan-a-cum-a.md)), ngày 14/12/2026. Bản rà soi `cdb1551e3`;
điểm đã gỡ trước ở `b32b0fb7c` (sửa N1..N7 bước 1) ghi *đã có*:

| Điểm | Đã sửa |
|---|---|
| C1 | `stock/warehouse_controller.py` có tên trong miễn trừ BB4 kèm chỗ lọc thật (tồn, sổ, phiếu đang vận chuyển, ĐMH, YCTT) |
| C2 | Mức chung gắn vào một dòng chưa có mức riêng (cờ `level_common`) và so với tổng các dòng chưa có mức riêng; mức riêng không bị ghi đè |
| C3 | `open_transits` nhận điều kiện phạm vi; mọi đường đọc phiếu đang vận chuyển đi qua `stock_matrix._transits` (phạm vi `stock`) |
| C4 | *ĐMH đang về* và ĐMH màn 7 qua `apply_scope(purchase_order)` và `company_id`; YCTT qua `apply_scope(payment_request)` |
| C5 | Đã có ở `b32b0fb7c` (N3, N7: kho con hệ thống, đổi loại 4 / 5, CSV). Bài `test_kho_he_thong_khong_sua_khong_xoa` gọi PATCH, DELETE và CSV thật |
| N-a | `doc_service._derived` và luật 31 đọc loại theo kho cha (`site_type_of`); `stock818` chép loại 4 / 5 xuống kho con hệ thống |
| N-b | Chưa làm: dòng tồn ở Kho cảng chưa mang kho đích. Ghi rõ ở api.md và chú thích schema; làm ở cụm (c) |
| N-c | Màn 1 dùng chung `_short` với màn 2 (trừ cả đang tới) |
| N-d | A1 chọn cách A: `POST /api/warehouses` và dòng mới của CSV trả 400 *Tạo kho ở màn Danh sách kho mới*; sửa kho cũ vẫn được; kho cũ lạc ở `orphans` do script xếp loại xếp. Ghi ở plan mục 7 bước 7 |
| N-e | Mức của mọi kho đọc một truy vấn; màn 7 chỉ dựng dòng của một mã; `open_transits` lọc trước phiếu chưa nhận đủ bằng tổng gửi / tổng nhận. Chưa thêm chỉ mục cho bảng tồn: đo khi có dữ liệu thật |
| N-f | `lookup?mode=sub` không cộng Hủy vào `total_value` |
| N-g | api.md mục 1, 2, 5 |
| N-h | Thêm bài: mức chung hai thương hiệu, màn 1 trừ đang tới, phạm vi công ty (phiếu, ĐMH, ĐMH đang về), Hủy ở `mode=sub`, tình trạng hàng lỗi vào Đang vận chuyển trên DB cũ, phân trang sổ màn 7 |
| G1, G2, G3 | Lọc phiếu theo id kho; `PATCH /api/stock/sites/{id}` bỏ qua `name` / `is_active` null; `short_count` null khi thiếu `stock.read` |
| Thêm (A1) | `lookup?mode=sub` nhận `short`, `defect`, `pending_qc`, trả đúng `short_items` |
| D6 (05-man-hinh) | `SubStockRow` có số phiếu, lý do của lần vào gần nhất (`last_in_doc_id`, `last_in_doc_code`, `last_in_reason`) |
| G5 | A1 chốt: thủ kho chỉ thấy kho vật lý được gán (plan dòng 209); làm ở cụm (b) cùng đường keepers |

Sửa theo bản rà cụm (a) vòng 2 (cùng báo cáo, mục *Vòng 2*), ngày 14/12/2026:

| Điểm | Đã sửa |
|---|---|
| C6 | `stock_matrix._last_in_docs` lọc theo `company_id` của dòng, phạm vi `stock` (`viewer.scope`), khóa (mã, thương hiệu, kho con). Bài: hai công ty ở `KHOCANG1`, người phạm vi công ty A chỉ thấy phiếu của A (lookup `mode=sub` và màn 7) |
| N2-1 | Mức chung chỉ có hiệu lực khi mã còn thương hiệu chưa có mức riêng hoặc chưa có dòng tồn; mọi thương hiệu có mức riêng thì bỏ qua, không sinh dòng trống |
| N2-2 | Cờ `level_common` ở `SiteMatrixRow`, `TotalMatrixRow`, `LookupItemRow` |
| N2-3 | `open_transits` tính còn lại theo từng dòng gửi (mã, thương hiệu nhận, tình trạng nhận, chủ hàng), khóa giống `posting_service._line_key(receiving=True)`. Luật cấm nhận vượt từng dòng ở cụm (c) |
| N2-4 | `stock818` trả về bản `dd7b33e35`; thêm `stock819` (thử hai lần trên MySQL riêng: kho con của `VANCHUYEN`, `KHOCANG` lên 4 / 5, kho con thường giữ nguyên) |
| N2-5 | Thiếu `purchase_order.read`: `incoming_qty`, `reorder_qty` null, cờ `can_see_incoming` |
| G2-1 | Màn 7 trang trống: `moves_opening_*` = tồn đầu kỳ |
| G2-2 | `PATCH /api/warehouses/{id}` đổi loại của kho con: 400 (loại theo kho vật lý) |
| G2-3 | Dòng của phiếu hủy (`is_reversal`) không tính là lần vào gần nhất |
| G2-4 | Câu cảnh báo `stock815` dừng giữa chừng ở mục 3.1 |

Luật chuyển kho con cùng kho vật lý (D15, plan bản 0.5 mục 4.1; A1 chọn cách A ngày 14/12/2026):

| Phần | Đã làm |
|---|---|
| Bộ mã | `TransferKind` (0 chuyển thường, 1 ghi nhận nội bộ, 2 chuyển lỗi / hủy) ở `stock_codes.py`, sinh `statuses.ts` bằng `gen_status_ts.py`; cột `tab_stock_doc.transfer_kind` (migration `stock820`, chạy lại được); `doc_type` vẫn là chuyển |
| Ghi nhận nội bộ | `POST /api/stock/docs/internal-move`: quyền `stock_doc.create`, loại nhập xuất máy gắn *Chuyển kho*, xác nhận ngay (`enforce_maker_checker=False`); lỗi chặn thì lùi cả giao dịch |
| Chuyển lỗi / hủy | Máy xếp lúc lưu phiếu nháp (`doc_service.apply_transfer_kind`): kho đến là Lỗi / Hủy cùng kho vật lý thì 2, đổi kho thì xếp lại |
| Luật 32 | `rules._check_transfer_kind`: kiểu 1, 2 chỉ cùng kho vật lý; kiểu 1 không vào Lỗi / Hủy; kiểu lệch với máy xếp thì chặn (phiếu nháp cũ); kiểu 2 bắt ghi lý do (ô Ghi chú). Phiếu hủy mang theo kiểu của phiếu gốc |
| Danh sách | `GET /api/stock/docs` ẩn kiểu 1 khi không gửi `transfer_kind` |
| Thương hiệu, lô bên nhận | Phiếu chuyển: `to_brand_id` / `to_lot_id` trống thì lấy `brand_id` / `lot_id` lúc lưu (bản rà vòng 3 mục 1: biểu mẫu v2 không có ô lô bên nhận nên trước đây mọi phiếu chuyển làm mất lô); dòng đang theo bên gửi thì theo tiếp khi đổi bên gửi, ô bên nhận ghi rõ thì giữ. Phiếu cũ đã vào sổ không sửa: DB local ngày 14/12 có 1 dòng phiếu chuyển đã xác nhận, 0 dòng mất thương hiệu, 0 dòng mất lô |
| Rà vòng 3 cụm (a) | N3-1: mức chung vẫn áp khi mã chưa có dòng tồn dù đã có mức riêng của một thương hiệu. G3-1: `ItemKpi.level_common`. G3-2: dòng chỉ có hàng giữ hộ không tính là dòng tồn, không mang mức chung (`stock_matrix._held_only`); dòng giữ hộ không thương hiệu thì mức chung vẫn gắn vào dòng không thương hiệu đó |
| Danh sách phiếu | `warehouse_site_name`, `to_warehouse_site_name` (A1 giao thêm 14/12) |
| Để sang cụm (c) | *Kiểm xong* (đạt là ghi nhận, không đạt là chuyển lỗi / hủy), nhận ĐMH và nhận chuyển tới có phần lỗi. Bảng bước duyệt cho phiếu chuyển lỗi / hủy: chưa có cấu hình, phiếu đi đường xác nhận như cũ |

Sửa theo bản rà D15 vòng 4 ([reports/ra-ma-d15-cum-a-vong4.md](reports/ra-ma-d15-cum-a-vong4.md)), ngày 14/12/2026:

| Điểm | Đã sửa |
|---|---|
| C1 | Bỏ cột `transfer_kind` thêm nhầm ở `StockReason`; bài `test_cot_model_khop_migration_kho_cr810.py` chạy `upgrade()` của các migration sổ kho trên SQLite và so cột từng bảng `tab_stock_*` với model |
| N4-1 | A1 chốt: ghi nhận nội bộ chỉ giữa các kho con không phải Lỗi / Hủy. Kho con đi là Lỗi / Hủy (hàng sửa xong đưa về dùng) cũng là phiếu chuyển lỗi / hủy: bắt lý do, có bước xác nhận (`doc_service.touches_defect`, luật 32) |
| N4-2 | Dòng có ô bên nhận trùng bên gửi CŨ thì đổi bên gửi kéo bên nhận theo, kể cả khi biểu mẫu gửi lại ô bên nhận cũ; chỉ giữ riêng khi khác bên gửi cũ |
| N4-3 | `internal-move` gặp hai người cùng tạo dòng tồn thì lập lại cả phiếu (`post_stock_doc(retry=False)` ném `ConcurrentWrite`), quá ba lần trả 409. `po_price_sync` dùng cùng cách |
| N4-4 | Phiếu chuyển lỗi / hủy đã xác nhận: sửa ghi chú thành rỗng trả 400 |
| N4-5 | api.md ghi rõ ca dòng giữ hộ không thương hiệu vẫn mang mức chung |

Giá trên phiếu kho (05-man-hinh D18 + D19; A1 chốt ba câu ngày 14/12/2026). Phần còn lại của cụm (e) tách thành tính năng riêng:
cờ giá tạm, nhãn, nhắc sau N ngày, nút giá chính thức, phân bổ chênh lệch giá ĐMH vào giá thành.

| Phần | Đã làm |
|---|---|
| Không gõ giá phiếu nhập | `stock/controller._strip_money` bỏ `unit_cost`, `entry_unit_cost`, `amount` của dòng phiếu nhập ở `POST` / `PATCH`, mọi người; `copy_doc` chép phiếu nhập không kèm giá. Lúc xác nhận `po_receipt_sync.fill_receipt_prices`: theo ĐMH lấy giá ĐMH (`po_line_costs`), không theo ĐMH lấy `last_purchase_costs`, chưa có thì 0 |
| Luật 13 | Câu mới *Mã ... chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0*; dòng theo ĐMH không cảnh báo |
| Thủ kho không thấy, không nhập tiền | Thiếu `stock_value.read` trong phạm vi công ty của phiếu: bỏ mọi ô tiền gửi lên (sửa thì bỏ trước khi ghi, tạo thì xóa sau khi lập); `serialize_doc` trả `null` mọi ô tiền ở mọi loại phiếu (bỏ `hides_cost`). Ô vắng mặt thì giữ số đã lưu |
| Giá ĐMH đổi | `stock/po_price_sync.sync_po_prices` gọi cuối `po_receipt_sync.sync_po` (*Lưu* đơn), `reprice_service.reprice_po` (*Sửa giá*), `price_adjust_service.update_po`; tự commit từng phiếu, nuốt lỗi. Phần chênh = giá trị theo giá ĐMH hiện tại − (giá trị lúc nhập + các lần điều chỉnh đã xác nhận), khóa phiếu nhập trước khi tính: gọi lại không cộng đôi |
| Hủy phiếu nhập | `posting_service._cancel_once` hủy trước các phiếu ngầm trỏ vào phiếu nhập (mới nhất trước), cùng giao dịch |
| Trả về | Chi tiết phiếu nhập: `price_updated_at`, `current_unit_cost`, `current_amount` (`po_price_sync.current_costs`). `SubStockRow` thêm `company_id`, `lot_id`, `owner_id` (Agent 4 mở phiếu chuyển Lỗi / Hủy từ dòng tồn) |
| Bài kiểm | `test_gia_kho_theo_dmh_cr810.py`: hàng còn nguyên, đã xuất một phần, hai lần đổi liên tiếp, phiếu đã hủy không điều chỉnh, hủy phiếu nhập hủy phiếu ngầm, lỗi không chặn *Sửa giá*, giá mua gần nhất hoặc 0, thủ kho xem phiếu nhập thường, lưu lại không mất giá bán |

**Sửa theo bản rà D18/D19 ([reports/ra-ma-d18-d19-n4.md](reports/ra-ma-d18-d19-n4.md), 14/12/2026):**

| Mục | Đã làm |
|---|---|
| C1 | `po_price_sync._split`: phần còn tồn = min(số nhập, tổng tồn của mã ở mọi kho cùng công ty, hàng của mình), chia cho các dòng tồn có hàng theo số lượng, mỗi kho một phiếu ngầm; phần còn lại một dòng ghi chú `posting_service.PO_EXPENSE_NOTE` ở kho của phiếu nhập. `posting_service._simulate` với phiếu ngầm theo ĐMH: dòng chi phí vào trọn chi phí, dòng khác vào trọn giá trị tồn. Không lần theo phiếu chuyển |
| C2 | `po_receipt_sync.last_purchase_costs`: chỉ ĐMH `approved`, `partial`, `received`, `completed`, cùng `company_id` với phiếu, mỗi mã tối đa 20 dòng mới nhất |
| Nhỏ 1 | `base_amount` dòng đơn vị giao dịch có chi phí kèm: bỏ phần chi phí kèm theo tỷ lệ giá trị, không nhân lại từ đơn giá 4 số lẻ; chênh dưới 1 đồng bỏ qua |
| Nhỏ 2 | Phần chênh chỉ trừ các phiếu ngầm theo ĐMH (`value_adjustments(auto_only=True)`); phiếu tay giữ nguyên, không bị bù |
| Nhỏ 3, 4, 7 | Sao chép phiếu gọi `_clear_money`; `sort_by=extra_cost` chỉ nhận khi có `stock_value.read` phạm vi toàn bộ; docstring `get_stock_doc` và `api.md` |
| Nhỏ 5, 6 | Trả nhà cung cấp theo giá hiện tại của dòng nhập gốc; phiếu hủy của phiếu ngầm mang ngày hôm nay |
| Nhỏ 8 | Làm ở cụm (b) lượt 2 (A1 đồng ý): chỉ thêm dòng khai `READ_GATED_COLUMNS` cho `tab_stock_doc_line` (`unit_cost`, `amount`, `expense_amount`, `sale_price`, `sale_amount`) và `tab_stock_doc.extra_cost`, cổng `stock_value.read`. Hạn chế: cổng theo khóa, không theo công ty; Nhật ký hệ thống không lọc theo phạm vi phiếu |
| Nhỏ 9 + bài kiểm | `test_gia_kho_theo_dmh_vong2_cr810.py`: chuyển hết sang kho khác, chuyển một phần và xuất một phần, hủy phiếu nhập hủy phiếu ngầm ở hai kho, ngày phiếu hủy, giá mua gần nhất (bị trả lại, chờ duyệt, công ty khác), đơn vị giao dịch có chi phí kèm, phiếu tay, trả nhà cung cấp, sao chép, xếp cột tiền, *Điều chỉnh giá*, ghi trùng lập lại / quá số lần |

**Sửa theo bản rà D18/D19 vòng 2 ([reports/ra-ma-d18-d19-vong2.md](reports/ra-ma-d18-d19-vong2.md)) và lần chạy thử 14/12
([../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md](../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md)), A1 chốt:**

| Mục | Đã làm |
|---|---|
| C3 + N1 (L2) | `po_price_sync._split`: phần còn tồn vào dòng tồn của chính phiếu nhập trước (tối đa số nhập), còn thiếu mới chia theo số lượng cho các dòng tồn khác cùng công ty; giá giảm thì mỗi dòng chỉ giảm tới hết giá trị đang có, phần vượt vào chi phí. Bất biến vào tồn + vào chi phí = phần chênh |
| N2 | Giữ luật *mọi kho con*: kho Lỗi, kho Hủy vẫn tính là còn tồn khi chia phần chênh (ghi ở đầu `po_price_sync.py`) |
| N3 | `last_purchase_costs`: ĐMH không ghi công ty (0 hoặc trống) thì lấy công ty của kho trên dòng ĐMH |
| N4 | `base_amount`: mọi dòng giá 0 lúc nhập (chi phí kèm chia theo số lượng) thì giá trị hàng là 0, không mất chi phí kèm |
| N5 | `_lock_on_hand`: khóa ghi các dòng tồn của mọi mã trong phiếu nhập MỘT lần, theo thứ tự id |
| L2a | Một kho không xác nhận được phiếu ngầm thì bỏ kho đó, chạy lại phiếu nhập với các kho còn lại; lần lưu đơn sau tính lại phần còn thiếu |
| L2b | A1 chọn A: log `app.stock.po_price_sync` mức warning + nhật ký `stock_sync_failed` (*Chưa cập nhật được giá trị kho*) trên chính ĐMH. Lưu đơn, *Sửa giá*, *Điều chỉnh giá* nối câu *Chưa cập nhật được giá trị kho, xem Lịch sử của đơn.*, vẫn 200 |
| L3 | MỌI lối nhập (nhận theo ĐMH, màn thủ kho, phiếu nhập lập tay bỏ trống, nạp tồn ban đầu, gộp tồn Thu mua) lấy thương hiệu của mã, mã chưa có thì DEGO (luật chủ dự án chốt 11/12, tệp 04 dòng 128, tệp 03 dòng 516; A1 chốt lại sau bản rà vòng 3 C4). Một hàm `stock/receipt_brand.resolve_receipt_brand` cho `po_receipt_sync._brand_for`, `doc_service._sync_lines`, `opening_import`; danh mục chưa có DEGO thì trống (nạp tồn ban đầu tự khai DEGO). Ô lọc thương hiệu màn thủ kho: id 0 đổi tên thành *Chưa có thương hiệu (nhập kho là DEGO)* |
| L4 | Chuyển một bước giữa hai kho vật lý: để cụm (c) (màn gửi / nhận); chưa chặn ở máy chủ |
| L5 | Hủy phiếu nhập bị chặn vì thiếu tồn: câu báo đầu nêu các phiếu đã chuyển / xuất hàng của phiếu (tối đa năm số), không có thì nêu kho đang thiếu |
| L7 | `warehouse_rules.warehouse_labels`: câu báo của phiếu kho gọi kho con kèm tên kho vật lý (*Kho Lab Dego › Hủy*); câu báo kho Giữ hộ / Hủy ở màn nhận hàng cũng vậy |
| L8 | Thẻ kho (`GET /api/stock/items/{code}`): dòng của phiếu hủy ghi *Hủy phiếu <số gốc>*, thêm `is_reversal` |
| Bài kiểm | `test_gia_kho_theo_dmh_vong3_cr810.py` (13 bài) |

**Giá vòng 4 (14/12/2026, sửa theo [bản rà vòng 3](reports/ra-ma-d18-d19-vong3.md), A1 chốt):**

| Mục | Đã làm |
|---|---|
| C4 | Một hàm `stock/receipt_brand.resolve_receipt_brand` cho mọi lối nhập: thương hiệu của mã, chưa có thì DEGO (dòng L3 ở bảng trên). Tồn ban đầu rồi nhận theo ĐMH cùng mã cùng kho còn một dòng tồn |
| N6 | `po_price_sync._split`: chia trên phần chênh cộng dồn từ lúc nhập như thể lần đầu (kẹp theo giá trị dòng khi bỏ phần mọi phiếu ngầm của phiếu nhập), rồi ghi phần khác so với các phiếu ngầm đã ghi vào từng dòng tồn (`_written_by_row`); phần còn lại vào chi phí. Sửa giá A → B → A khi tồn không đổi thì mọi dòng tồn và chi phí về như cũ. Phần đã ghi vào dòng nay hết hàng tính như đã vào chi phí. Giới hạn: hàng chuyển, xuất giữa hai lần sửa giá thì phần đã ghi đi theo hàng, lần sau chỉ sửa phần còn lại |
| C5 (vòng 5) | Bản N6 ở trên bị trả lại (rà vòng 4 C5). A1 chọn hướng 2: `_split` quay về chia phần chênh của từng lần; phần bị kẹp ghi dòng `posting_service.PO_CLAMP_NOTE` ở khóa dòng bị kẹp (posting_service.py đổi đúng một dòng: ghi chú kẹp cũng vào chi phí), lần tăng sau hoàn về đúng dòng (`_sum_clamped_by_row`). Đổi tên `_row_key` thành `_build_row_key`, bỏ `_written_by_row` (N18). Bài `test_gia_kho_theo_dmh_vong5_cr810.py` |
| N13 (vòng 5) | `seed.ensure_default_product_brand`: `seed.py`, `seed_prod.py` khai thương hiệu DEGO khi danh mục chưa có, không ghi đè |
| N7 | `_lock_on_hand`: khóa từng dòng tồn theo `BalanceKey.order` như hàm xác nhận phiếu; kẹt khóa thành `ConcurrentWrite` (thử lại) |
| N8 | `last_purchase_costs`: đơn không ghi công ty xét cả kho ghi riêng ở lần giao; kho con không ghi công ty theo công ty của kho vật lý cha |
| N9, N12 | Ghi lại, không sửa (A1) |
| N10 | `api.md` mục D19 ghi `PATCH /api/purchase-orders/{id}` |
| N11 | Một luật tên kho: `warehouse_rules.list_site_names` (tên cũ `site_names`, đổi ở cụm b lượt 4 N18) (bỏ kho vật lý hệ thống) dùng cho màn danh sách phiếu, `warehouse_labels` / `warehouse_label` cho mọi câu báo: chưa bật sổ, ngưng dùng, Giữ hộ chọn chủ hàng, tháng đã chốt sổ, kho Giữ hộ / Hủy ở màn nhận hàng |
| Bài kiểm | `test_gia_kho_theo_dmh_vong4_cr810.py` (N6 hai bài, N7, N8, N11); `test_gia_kho_theo_dmh_vong3_cr810.py` thêm ca tồn ban đầu rồi nhận theo ĐMH (C4), sửa ca L3 theo luật DEGO; `test_nhan_hang_o_loc_va_don_vi_cr810.py` sửa tên ô lọc thương hiệu id 0 |

**Việc của cụm (b), ghi trước theo A1:** script chuyển dữ liệu dời các dòng gán thủ kho đang nằm ở kho con (`tab_warehouse_keeper`) lên
kho vật lý cha (plan dòng 224), gộp các dòng trùng, mặc định chỉ in kết quả. Agent 3 dùng `/api/stock/sites/{id}/keepers` khi có đường.

**Cụm (b) lượt 1 (14/12/2026, A1 chốt phương án A cho cả năm câu; đẩy ba lượt: 1+2+5, 3, 4):**

| Việc | Đã làm |
|---|---|
| 1. Đường gán thủ kho | `GET` / `POST /api/stock/sites/{id}/keepers`, `DELETE /api/stock/sites/{id}/keepers/{keeper_id}` (`stock/warehouse_controller.py`, dùng chung `catalog/keeper_service.py`). Danh sách gồm cả dòng gán cũ còn ở kho con. Đường cũ `/api/warehouses/{id}/keepers` gán vào kho con đã xếp: 400 *Gán thủ kho ở kho vật lý <tên> (<mã>)*; kho cũ chưa xếp gán như trước |
| 2. *Kho mình* | `warehouse_rules.keeper_root`: dòng gán ở kho con đã xếp tính lên kho vật lý cha, rồi gồm mọi kho con. Bỏ luật cộng kho lỗi cùng kho tổng theo `is_defect` (không ảnh hưởng prod: prod chưa có bảng gán thủ kho và cờ kho lỗi) |
| 5. Script dời dòng gán | `backend/scripts/kho_doi_thu_kho.py`: mặc định chỉ in; `--apply` ghi một giao dịch, có nhật ký ở kho vật lý nhận dòng; in tên tài khoản, tên kho; dòng trùng (người, kho vật lý, công ty) gộp ghi chú, ghi chú gộp quá 255 ký tự bị cắt thì in rõ dòng nào. Chỉ chạy local; dev / prod xin chủ dự án qua A1 |
| Bài kiểm | `test_thu_kho_kho_vat_ly_cr810.py` (đường mới, đường cũ 400, dòng gán ở kho con tính lên kho vật lý, ca màn nhận hàng theo luật mới, script); ba bài nhận hàng cũ dựng kho lỗi là kho con của HL thay vì anh em cùng kho tổng |

**Cụm (b) lượt 2 (14/12/2026, bước 3: D13 / G5):**

| Việc | Đã làm |
|---|---|
| Phạm vi *của mình* | `core/scoping.KEEPER_SCOPED_ENTITIES` = `stock`, `stock_doc`: nhánh `own` gọi `catalog/warehouse_rules.keeper_scope_cond` (một câu SQL, kho mình khớp công ty dòng gán, kho con tới ba tầng). `stock`: chỉ kho mình, chưa gán kho thì rỗng. `stock_doc`: phiếu mình lập hợp phiếu có kho đi / đến là kho mình |
| Câu báo | `Viewer.scope_message` = *Chưa được giao kho nào* (`warehouse_rules.keeper_scope_message`), trả ở `sites/{id}/matrix`, `total-matrix`, `lookup`, `items/{code}` |
| Script đếm | `backend/scripts/kho_dem_pham_vi_own.py`, chỉ đọc; chưa chạy ở dev / prod |
| Bài kiểm | `test_pham_vi_cua_minh_theo_kho_cr810.py`: tồn theo kho được giao và công ty, chưa gán kho thì rỗng kèm câu, kho cũ chưa xếp, phiếu mình lập hợp phiếu kho mình (cả kho đến), chưa gán kho chỉ phiếu mình lập, nhật ký phiếu kho che cột tiền |
| Sửa theo rà lượt 1 ([reports/ra-ma-cum-b-luot-1.md](reports/ra-ma-cum-b-luot-1.md)) | N1: nhận hàng mua chỉ vào kho con Dùng được, Chờ kiểm, Lỗi (kho cũ chưa xếp như trước); Giữ hộ, Hủy: 400. N2: hai đường gán chung `keeper_service.ensure_assignable` (Kho tổng, kho hệ thống cùng kho con của chúng: 400; kho con đã xếp: gán ở kho vật lý cha). N3: script `--apply`, in tên, báo ghi chú bị cắt, có nhật ký. N4: hai bài nhận hàng cũ dựng HL, HL-L là hai kho con của một kho vật lý. N5: sửa câu prod mục lượt 1, thêm bài kiểm đường mới thiếu `role.read`, đường cũ xem / gỡ dòng ở kho con. Ô lọc kho màn thủ kho bỏ kho nhóm (lọc theo đó không ra đơn) |

**Cụm (b) lượt 3 (14/12/2026, sửa theo [bản rà lượt 2](reports/ra-ma-cum-b-luot-2.md)):**

| Việc | Đã làm |
|---|---|
| C1 kho đến thật | `warehouse_rules.KEEPER_WAREHOUSE_COLUMNS` = `warehouse_id`, `to_warehouse_id`, `dest_warehouse_id`: phiếu đi qua Đang vận chuyển mà kho đến thật là kho mình thì thủ kho nơi nhận thấy ở danh sách phiếu kho và màn Phiếu đang vận chuyển |
| C2 a lập, sửa ở kho mình | `stock/scope_guard.doc_scope_error`: người chỉ có phạm vi *của mình* trên `stock_doc` lập, sửa, xác nhận được phiếu khi kho đi, kho nhận hoặc kho đến thật thuộc kho mình; sửa, xóa, hủy chỉ phiếu mình lập. Sai luật: 403 kèm câu báo (`OUTSIDE_MY_WAREHOUSES`, `NOT_MY_DOC`). Luật ở lớp phân hệ Kho, không đổi lõi `core/scoping.apply_scope`. `is_doc_in_scope`, `is_company_in_scope` (theo công ty của dòng gán thủ kho) cùng luật |
| C2 b tồn ở đường phiếu | `count-lines`: kho của phiếu phải trong phạm vi `stock.read` (`scope_guard.stock_scope_allows`), không thì 403. `preview`: dòng ở kho ngoài phạm vi `stock.read` trả `qty_before` / `qty_after` null. `count-lines` thêm vào bảng chốt `test_pham_vi_duong_vong.CHOT_TRONG_ROUTE_GHI`; `preview` là đường đọc nên canh ở bài kiểm riêng |
| Một định nghĩa kho mình | `warehouse_rules.keeper_warehouses`: câu SQL đệ quy (thay `keeper_root` và vòng Python cũ), hết cây kho; điều kiện phạm vi và `get_keeper_scopes` / `get_keeper_warehouse_ids` cùng đọc câu này |
| KB06 | Người chỉ có phạm vi *của mình* trên `stock` chỉ thấy mức tối thiểu của kho mình (bảng mức không có cột công ty), cả màn lẫn xuất Excel |
| Câu *Chưa được giao kho nào* | Chỉ khi mọi quyền đọc là `own`, `assigned`, `proc`; có thêm quyền công ty, phòng, tất cả thì không báo |
| Script dời dòng gán | Nhật ký ghi tên tài khoản kèm số |
| `scope_message` ba đường nữa (A1 giao thêm) | `GET /api/stock/docs` (chỉ khi chưa lập phiếu nào), `GET /api/stock/balances`, `GET /api/goods-receipt/purchase-orders`; luật ghi ở api.md |
| Gán trùng ở kho con (bản rà giao diện thủ kho) | `keeper_service.add_keeper`: gán ở kho vật lý mà người đó còn dòng gán cũ ở kho con: 409 nêu kho con |
| Bài kiểm | `test_pham_vi_cua_minh_theo_kho_cr810.py` thêm 10 ca: kho đến thật, lập / sửa ngoài kho mình, luật theo hành động, hai vai, lấy tồn sổ, xem trước, công ty theo dòng gán, câu báo khi có quyền rộng hơn, KB06 cùng xuất Excel, cây kho cũ năm tầng. Sửa bảng khai: `test_pham_vi_cap_bac_ma_tran` lấy cột kho từ `KEEPER_WAREHOUSE_COLUMNS` (C1); `test_kho_phieu_nhap_xuat` người lập chưa có `stock.read` thì xem trước không có tồn (C2 b) |

**Cụm (b) lượt 4 (14/12/2026, sửa theo [bản rà lượt 3](reports/ra-ma-cum-b-luot-3.md)):**

| Việc | Đã làm |
|---|---|
| C1 hai grant | `scope_guard.load_scoped_doc`: được khi `get_scoped` với RIÊNG các grant rộng (công ty, phòng, tất cả) thấy phiếu, HOẶC grant *của mình* thấy phiếu và luật kho mình cho phép; vế *phiếu mình lập* không mở đường cho công ty, kho bất kỳ. Grant công ty của người không gắn công ty nào không phủ gì. `_load` gọi `load_scoped_doc` một lần (bỏ lần tra lặp và `_ensure_in_scope` thừa ở xác nhận) |
| C2 một hàm che tồn | `controller._hide_stock` dùng chung cho xem trước, xác nhận (chặn, cảnh báo, xong), hủy, ghi nhận nội bộ: dòng ở kho ngoài phạm vi `stock.read` trả `qty_before` / `qty_after` / `qty_change` null; `rules.Issue` thêm `warehouse_id`, `masked_message` (không ra JSON), câu *Không đủ tồn* và *Ghi lùi làm tồn âm* ở kho bị che bỏ số |
| C2 dòng đếm | Tạo, sửa (phiếu nháp), sao chép phiếu có dòng đếm ở kho ngoài phạm vi `stock.read`: 403, lùi giao dịch (`_ensure_count_lines_visible`, cùng câu với `count-lines`). `serialize_doc(hide_stock=)`: `is_count_line` tính từ dữ liệu thật trước, rồi `book_qty` và `qty` (= đếm trừ sổ) của dòng đếm là null; mọi đường trả phiếu đi qua `controller._serialize`. `refresh_count_lines` không có người gọi để che: kết quả của nó không lưu được với người bị che (403 + lùi) và không có in / xuất Excel một phiếu phía máy chủ |
| C3 bài kiểm cũ | `test_kho_phieu_nhap::test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap` gán kho cho a1, a2 (hai kho khác nhau) |
| Xác nhận phiếu chuyển | A1 quyết: chỉ thủ kho KHO GIAO (kho nguồn) xác nhận; nguồn là kho con của kho hệ thống (hàng đi đường về) thì thủ kho kho nhận (`NOT_SOURCE_KEEPER`) |
| Tệp đính kèm | `attachment_scope.ensure_in_scope` nhánh `stock_doc` ghi: grant rộng thấy phiếu thì được; chỉ grant *của mình* thì chỉ phiếu mình lập (`scope_guard.get_attach_error`); xem tệp giữ luật cũ |
| *Lần nhận mới* | `POST /api/stock/po-lines/{id}/deliveries`: `scope_guard.is_warehouse_allowed`, người chỉ có phạm vi *của mình* chỉ thêm vào kho mình (403) |
| Lọc kho | `GET /api/stock/docs?warehouse_id=` khớp cả `dest_warehouse_id` |
| Hiệu năng | `keeper_scope_cond(db=)`: đọc danh sách id kho mình một lần rồi `cột IN (...)` từng cột; lõi `core/scoping` truyền `object_session(user)` (A1 giao); không có phiên thì giữ câu đệ quy |
| Gán thủ kho 409 | Chỉ khi cùng công ty (trống khớp trống); chặn cả chiều ngược: gán ở kho con mà kho vật lý cha đã có dòng gán cùng người, cùng công ty |
| Thẻ kho (Agent 4, A1 đồng ý) | `GET /api/stock/items/{code}`: mỗi dòng `moves` thêm `reverses_doc_id` (id phiếu gốc ở dòng phiếu hủy) |
| Lỗi nhỏ bản rà giá vòng 4 (A1 gộp vào lượt 4) | N14: phiếu mã 3 giảm số lấy thương hiệu của lần nhập gần nhất của lần giao ở kho đó (`po_receipt_sync._find_received_brand`), kể cả dòng nhập trống thương hiệu trước luật DEGO; chưa có lần nhập thì theo luật chung. N15: dòng điều chỉnh tăng gõ tay bỏ trống thương hiệu theo `resolve_receipt_brand` (`doc_service._is_inbound_line`; dòng đếm, dòng giảm giữ nguyên). N16: câu *chưa bật sổ* của nạp tồn ban đầu gọi *Kho vật lý › Kho con*. N17: `_sync_lines` tra DEGO một lần mỗi phiếu. N18: `site_names` thành `list_site_names`, `default_brand_id` thành `find_default_brand_id`; `_written_by_row`, `_row_key` ở `po_price_sync.py` để Agent 4 đổi cùng C5 (A1 dặn Agent 2 không sửa tệp đó lúc này). Bài kiểm `test_thuong_hieu_dong_nhap_luot4_cr810.py` 4 ca |
| Nhãn thương hiệu trống (A1 chốt) | Bỏ chữ *Dùng chung*: dòng tồn không thương hiệu (`GET /api/stock/balances`, báo cáo tồn và sổ) ghi *Chưa có thương hiệu*; dòng nhận hàng của mã chưa có thương hiệu ghi *Chưa có thương hiệu (nhập kho là DEGO)*. Hai hằng ở `stock/receipt_brand.py`. Câu báo thiếu tồn (`posting_service._describe`) ghi *thương hiệu chưa có* thay *thương hiệu dùng chung* |
| Bài kiểm | `test_pham_vi_cua_minh_luot4_cr810.py` 13 ca, `test_thuong_hieu_dong_nhap_luot4_cr810.py` 4 ca; `test_gia_kho_theo_dmh_vong3_cr810` thêm khẳng định `reverses_doc_id`. Sửa bảng khai kèm lý do: `test_pham_vi_cap_bac_ma_tran` (điều kiện *của mình* dựng từ kho đã gán, hồ sơ mẫu chưa gán kho nên không có vế kho; vế kho canh ở bài N2 mới), `test_kho_phieu_nhap_xuat` và `test_kho_kiem_ke_nhe` (người xác nhận được cấp `stock.read`: phiếu trả về che tồn ở kho ngoài phạm vi xem tồn) |

**Sau lượt 4 (15/12/2026):** lượt 4 được nhận (`reports/ra-ma-cum-b-luot-4.md`). `owner_name` ở dòng tồn kho con (`SubStockRow`): hàm dùng chung `stock/owner_names.list_owner_names` theo `owner_type` (của mình: tên công ty của dòng; của nơi gia công: tên nhà cung cấp gia công theo `owner_id`; của khách: chưa có danh mục, trống; không tra được: trống), bài `test_kho_ba_cap_cr810::test_dong_ton_kho_con_tra_ten_chu_hang_theo_loai`. Khóa dòng bảng kho con là việc giao diện của Agent 5. N1..N5 của bản rà lượt 4 (một commit): N1 `core/scoping` đọc phiên bằng `inspect(user, raiseerr=False)`, tài khoản không ánh xạ lùi về câu đệ quy; N2 câu thiếu tồn ghi vào nơi người khác đọc (nhật ký ĐMH ở `po_price_sync._report_failure`, dòng chờ và màn ĐMH ở `po_receipt_sync._sync_error`) là bản không số (`Issue.public_message`), bản đủ số chỉ vào log máy chủ; đường nhận hàng (`receiving_service`) che theo phạm vi `stock.read` của người bấm qua `scope_guard.stock_issue_texts` (dùng chung `make_stock_visibility_check`, `mask_stock_issues` với màn Kho); N3 409 gán thủ kho coi dòng trống công ty là mọi công ty, chặn cả chiều ngược; N4 đổi tên `load_scoped_doc`, `get_attach_error`, `is_warehouse_allowed`, `_get_approving_warehouse_id`, `_check_own_rule`; N5 `get_keeper_scopes` nhớ theo người trong `db.info` của phiên, quên khi commit / rollback hoặc khi phiên ghi dòng gán thủ kho / kho. Bài kiểm `test_pham_vi_cua_minh_luot4_cr810` (N1, N2, N3, N5). N6 chỉ ghi nhận. Cụm (c), (d) để sau theo chủ dự án.

**Dời tồn chưa có thương hiệu (15/12/2026, kiểm thử lần 2 N3, chủ dự án chốt):** script `backend/scripts/kho_doi_ton_chua_thuong_hieu.py --kho-hh <mã|id> --kho-khac <mã|id> [--apply]`, mặc định chạy thử. Dòng xét: hàng của mình, `brand_id` trống, số lượng khác 0. Mã đầu HH về kho vật lý `--kho-hh`, mã khác về `--kho-khac`; kho con đến là kho con nhận mặc định theo phân loại hàng (`warehouse_tree.default_receiving_sub`, luật nhận theo ĐMH: kho con gắn phân loại trong `tab_warehouse_item_group` đứng trước, không có thì kho con Dùng được đầu tiên); dòng đã ở kho vật lý đích giữ kho con, chỉ đổi thương hiệu. Thương hiệu đến DEGO cho mọi mã. Ghi bằng phiếu chuyển (mỗi công ty, kho con đi, kho con đến một phiếu) qua `posting_service.post_stock_doc`. Chỉ chạy `--apply` ở DB local; dev / prod hỏi chủ dự án. Bài `test_doi_ton_chua_thuong_hieu_cr810`.

**Cụm (b) phần giao diện (14/12/2026, Agent 5, chỉ `frontend-v2`):**

| Việc | Đã làm |
|---|---|
| Gán thủ kho | `api/warehouse-site-api.ts` `siteKeeperApi` gọi `/api/stock/sites/{id}/keepers`; `hooks/use-site-keepers.ts` thôi bọc đường cũ, bỏ `warehouseKeeperApi` và hai hook cũ. Bảng thủ kho thêm cột *Gán ở* (*Cả kho (mọi kho con)* hoặc *Kho con X (dòng gán cũ)*), ô thủ kho ở thẻ Thông tin chung ghi *đang gán ở kho con X*. Gán gọi `_silent`, câu lỗi 400 / 409 hiện nguyên văn dưới ô gán. Nút theo `role.write`, danh sách theo `role.read`. Không còn chỗ nào chọn kho con để gán |
| Câu *Chưa được giao kho nào* | `scope_message` đọc ở bốn đường tồn (`total-matrix`, `lookup`, `sites/{id}/matrix`, `items/{code}`): thay câu bảng trống bằng chữ máy chủ kèm *Liên hệ quản lý kho để được giao.*; màn chi tiết một mã hiện một dòng thông tin. Sau `ccfda266e` đọc thêm ở `GET /api/stock/docs` (bảng phiếu kho), `GET /api/goods-receipt/purchase-orders` (ưu tiên hơn câu `message` cũ) và `GET /api/stock/balances` (tab Tồn kho của sản phẩm) |
| Sửa theo bản rà | Tên hàm `buildScopeNotice`, `formatKeeperPlace`; một hằng `SILENT` ở `api/request-options.ts`; `WarehouseKeeper` dời sang `types/warehouse-site.ts`; câu lỗi gán tắt khi đổi ô chọn; preview phiếu `qty_before` / `qty_after` null (`aaf2b15b9`) ghi dấu gạch kèm *Không có quyền xem tồn kho này*, không tính thiếu (`LineStockView` cho `null`, `formatStockQty`); dòng đếm đã lưu có `book_qty` null (`hidesBookQty`) ghi dấu gạch cùng câu đó, chênh lệch để trống; hộp xác nhận gạch cả cột *Thay đổi* khi tồn bị giấu; thẻ nhận hàng ghi *Chưa có thương hiệu (nhập kho là DEGO)* thay *Dùng chung* (theo `70c8dca1c`). Chữ thương hiệu gom ở `utils/stock-brand.ts`: phiếu nhập để trống ghi *Theo mã (chưa có thì DEGO)*, bỏ mục *Dùng chung*; nơi khác ghi *Chưa có thương hiệu* khi máy chủ để trống. Sửa theo bản rà thương hiệu: gợi ý chỉ khi phiếu nhập đang sửa (`getEmptyBrandLabel`), phiếu đã xác nhận ghi *Chưa có thương hiệu*; đổi mã ở phiếu nhập đặt thương hiệu về trống; mục trống của ô thương hiệu nhận ghi *Giữ thương hiệu nguồn*. N5 phần B: khóa dòng tồn kho con `getSubStockRowId` (`utils/sub-stock-row.ts`) gồm công ty, lô, chủ hàng (`owner_type`, `owner_id`); đổi mã ở mọi loại phiếu đặt thương hiệu theo mã mới. Cột Chủ hàng ghi `owner_name`, chỉ hiện khi có dòng không phải hàng của mình. 15/12: phiếu xuất / chuyển / điều chỉnh, mã chưa có thương hiệu mặc định DEGO (`findDefaultBrandId`, so mã như `receipt_brand.find_default_brand_id`); N3 `SubStockRow.lot_id` bắt buộc |
| Bài kiểm | `warehouse-keepers-tab.test.tsx` (thêm 409 kho con, bảng vẽ lại từ danh sách máy chủ trả), `site-keepers-field.test.tsx`, `utils/site-keepers.test.ts`, `utils/stock-scope.test.ts`, bốn ca mới ở `stock-matrix-pages.test.tsx`; `warehouse-site-detail-page.test.tsx` đổi đường giả sang đường mới |

## 4. Lượt rà thiết kế

Lượt rà theo vai thủ kho và kế toán xong ngày 12/12/2026: [reports/ra-soat-vai-thu-kho-ke-toan.md](reports/ra-soat-vai-thu-kho-ke-toan.md).
Năm điểm chặn đã gỡ ở `plan.md` bản 0.3. Phần chờ kế toán xác nhận (plan mục 8) không chặn lập trình.

## 5. Chỗ dừng ngày 12/12/2026

**Phần A (Agent 2):** cụm (a) đẩy `cdb1551e3` ngày 12/12. Ngày 14/12 sửa N1..N7 của bản rà bước 1 (mục 3.3), thêm `item_count`, ghi hợp
đồng *Kiểm xong* và gán thủ kho theo kho vật lý (mục 3.2); cùng ngày sửa ba điểm máy chủ của bản rà phần C và nhận các ô lọc kho con /
Giữ hộ (mục 3.2). Cùng ngày sửa theo bản rà cụm (a) và rà phần C vòng 2 (mục 3.3), rồi theo bản rà cụm (a) vòng 2 (C6, N2-1..N2-5, G2-1..G2-4); chờ A1
kiểm lại C6 rồi mới mở cụm (b). Script xếp loại kho vẫn chỉ in, chưa chạy trên DB dev.

**Phần C (Agent 4), commit `4aa038f61`:** xong giao diện màn 3 Kho tổng, màn 8 Tồn kho, màn 7 Chi tiết một mã theo schema máy chủ
`35bb60a47`, chạy bằng dữ liệu giả trong bài kiểm; đã gỡ màn Tồn kho sản xuất cũ (đường cũ chuyển hướng sang màn 8). Hai màn
Tồn theo Thu mua giữ nguyên tới khi làm thiết kế 04.

Việc kế của phần C:

1. Nối đường API thật khi phần A đẩy các đường mục 3.2; đề nghị phần A trả thêm `sites` ở `lookup` cho ô lọc Kho của màn 8.
2. Ba chỗ nhỏ theo plan bản 0.3 / 0.4 chưa làm: khối ĐMH ở màn 7 thêm điều kiện giao diện có quyền xem ĐMH và thanh toán (hiện
   chỉ dựa vào máy chủ trả `null`); ghi chú *tiền để trống vì dòng gộp nhiều công ty* ở chú thích màn 3 và màn 7 (màn 8 đã có);
   câu giải thích *Thiếu so với mức* ở chú thích màn 8 và chú thích hàm `stockStatus` đổi sang công thức *mức − (dùng được + đang tới)*.
3. Soát trên trình duyệt với dữ liệu thật; Xuất Excel màn 7 và 8 chờ có đường xuất trong hợp đồng.

**14/12/2026:** mục 1 và 2 xong (giao diện khớp đường API thật `cdb1551e3`, ba chỗ nhỏ đã sửa, bảng phiếu đang vận chuyển nhận
thêm `company_id`). Còn mục 3 và các điểm của lượt rà mã phần C.

**14/12/2026, sửa theo [lượt rà phần C](reports/ra-ma-phan-c.md):** C1 (mở dòng gửi `brand_id=0` cho hàng dùng chung, gửi
`company_id`, khóa cache có công ty), N2 (màn 7 phân biệt 404 với lỗi kỳ, giữ ô chọn kỳ), N5 (ẩn ô lọc máy chủ bỏ qua, ẩn ô số
*Mã dưới mức* ở cách xem kho con), N8 (tên bài kiểm tiếng Anh), N9 (bấm cột xếp, khóa tiền trên đường dẫn khi thiếu quyền, công
ty 0 ở màn 7), N10 (hai tài liệu trỏ đường cũ), mục 7 về chữ và gợi ý 1, 2, 5, 6, 9, 11 đã sửa. N4, N6, N7 đã có ở `dda596631`.
N1 và N3: giao diện đã dựng theo chốt của A1 (dòng sổ cũ trước, không tự đảo; đọc trường `direction` của phiếu đang chuyển, chưa
có thì so tên kho đến), chờ phần A trả trường mới để kiểm với dữ liệu thật. Gợi ý 3 (thuộc tính thừa của bảng màu) giữ vì phần B
có thể dùng; gợi ý 7 (ô *Đang xem tại* có kho hệ thống) chờ máy chủ trả loại kho trong `sites`.
