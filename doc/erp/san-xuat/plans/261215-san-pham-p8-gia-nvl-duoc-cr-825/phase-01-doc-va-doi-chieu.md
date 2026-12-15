# Phase 01: đọc bảng chung và đối chiếu hai nguồn

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 15/12/2026 | anh Được (NSU231) | Nháp; sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) C1 đến C4, N-1, N-2, N-8 đến N-11 | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Ưu tiên cao: mọi phase sau dùng hai truy vấn con và bộ đọc ở đây. Làm ngay được; lượt chạy thật của script cần dữ liệu P7b.

## 1. Điều thấy khi soát mã (15/12/2026, người rà độc lập xác nhận)

- **Sáu hàm đọc** đúng như mục 11.2 tệp 01, không có chỗ đọc thứ bảy: `load_bom_rows`, `usage_by_code`, `component_codes_query`
  (`packaging_cost/bom_parts_service.py`); `build_bom_pairs`, `count_bom_products` (`history_product_pairs.py`); thân `GET /fg-options`
  (`history_controller.py`). Còn lại là **ghi** (màn CRUD `bom_controller.py`, `bom_import.py`, `batch_purge_service.py`) và `column_property` của
  `model.py` (chỉ màn CRUD). Giao diện đọc `/api/packaging-boms` **chỉ** ở màn CRUD Định mức bao bì (hai giao diện).
- `BomRow` (cũ) = `fg_code, fg_name, legal_name, carton_qty, codes{vai: mã}`; có nơi dựng theo **vị trí** (`BomRow("HH", "", "", 10, {...})`) nên
  trường mới phải thêm ở **cuối**, có mặc định. `compute_product_cost` đọc `carton_qty` và `code_of(vai)`, vai 4, 5 chia quy cách thùng, vai khác
  lượng 1; chai không có giá thì **cả chi phí rỗng** và luôn báo cảnh báo 1. `cost_service` **không** cache theo `BomRow` (chỉ `fold_text` có
  `lru_cache`).
- `bom/pick.py` có tên **trùng** `load_bom_rows` và `BomRow` với `packaging_cost` nhưng khác nghĩa: import có bí danh. Không import `pick_boms` /
  `select_bom` vào `packaging_cost/` (bài canh P6 đòi mọi nơi gọi các hàm đó ghi `formula_view`; danh sách miễn trừ giữ rỗng).
- `PackagingRole` 1 đến 5 trùng số `BomLineRole` 1 đến 5. Vai 1 của bảng chung rộng hơn: chai, can, xô, túi.
- Chỉ mục `tab_bom_line`: `(bom_id, line_no)`, `(component_id, line_role, bom_id)`. Lọc theo `component_id` dùng được chỉ mục, **không cần migration**.
- `bom/quantity_math.convert(qty, src, dst, density)` trả `Converted(qty, ok, reason)`; lý do hỏng: `unit_missing`, `unit_no_factor`,
  `unit_category_mismatch`, `missing_density`. Chỉ nhóm vật lý mới đổi được; `chai` sang `cái` (nhóm đếm, khác id) là `unit_category_mismatch`.
- Quyền: `legal_name` và `bom` là khóa riêng, mặc định chỉ admin. Cột chữ `tab_product.legal_name` là **bản chép** tên pháp lý do bộ đồng bộ
  `before_flush` ghi, đã trả qua API sản phẩm cho mọi người có `product.read`.
- Dữ liệu local: `tab_packaging_bom` 1.000 mã (vai 1: 1.000, vai 2: 991, vai 3: 983, vai 4: 104, vai 5: 0); `tab_bom` 10 bản thử. Số prod chưa đo.

## 2. Bảng ánh xạ cột và khái niệm

| Bảng cũ | Bảng chung | Quy tắc đọc ở P8 | Ánh xạ được? |
|---|---|---|---|
| `tab_packaging_bom.fg_code` (unique, chuỗi) | `tab_product.code` nối qua `tab_bom.product_id` (không dùng bản chép `tab_bom.product_code`) | Khóa `BomRow.fg_code`. So hai nguồn dùng `bom_import.fg_key` | Có |
| `fg_name` | `tab_product.name` | Đổi nguồn tên | Có, giá trị có thể khác |
| `legal_name` (chữ) | **Chỉ** cột chữ `tab_product.legal_name` | Không nối `tab_legal_name` (C2): người chỉ có khóa Giá NVL không đọc miền gác bằng `legal_name.read`; cột chữ đã mở cho `product.read` nên không rộng thêm quyền | Có |
| `carton_qty` | `tab_bom.carton_qty` | | Có |
| Một định mức mỗi mã | Nhiều bản mỗi mã | Chọn **một** bản: mục 3 | Có, qua bộ chọn |
| Đầu phiếu không có thành phần | Bản không có dòng vai 1 đến 5 | **Không** vào cụm (đổi có chủ ý, N-8); B14 liệt kê *định mức cũ rỗng thành phần* | Khác nghĩa |
| `part_type` 1 đến 5 | `line_role` 1 đến 5 | Chỉ đọc vai 1 đến 5 (điều kiện ở WHERE) | Có |
| (không có) | `line_role` 6 đến 13 | Bỏ qua (Q9) | **Không** |
| Mỗi vai một mã | Mỗi vai nhiều dòng | `chosen_packaging_lines()` mục 4; cảnh báo 8 | Một phần |
| `part_code` chuỗi | `component_id` (mã đọc qua `tab_product.code`) | Dòng `component_id` trống bị lọc | Một phần |
| Lượng ngầm 1 | `qty` + `qty_basis` + `base_qty`, `box_qty` | Hệ số theo nghĩa cũ (bảng dưới) | Có |
| (không có) | `loss_pct` | **Không** nhân hao hụt (mục 11.2); B14 liệt kê dòng vai 1 đến 5 có hao hụt lớn hơn 0 (N-9) | Bỏ qua có chủ ý |
| (không có) | `unit_id` của dòng | Đổi về đơn vị tồn của thành phần qua `convert`; trống hoặc trùng thì không đổi; hỏng thì mục 5 | Có, có điều kiện |
| Chai luôn bên mình mua | `supplied_by` 2 khách, 3 nơi gia công | Vai do bên khác lo: cộng 0, cảnh báo 9 (mục 6) | Có |
| (không có) | `component_bom_id`, `density`, `same_as_product_id` | Không dùng | Không cần |

**Hệ số theo nghĩa cũ** (để `compute_product_cost` giữ công thức *vai 4, 5 chia quy cách thùng*). `C` = `carton_qty`, `B` = `box_qty`, `Q0` =
`base_qty` đổi từ `base_unit_id` sang đơn vị tồn của mã được làm ra bằng `convert`; `q` = `qty` đã đổi về đơn vị tồn của thành phần:

| `qty_basis` | Vai 1, 2, 3 (tính theo đơn vị) | Vai 4, 5 (hàm cũ chia `C`) |
|---|---|---|
| 1 theo đầu ra | `q / Q0` | `q × C / Q0` |
| 2 theo thùng | `q / C` (C = 0: cảnh báo 4 *thiếu quy cách thùng*, như cũ) | `q` |
| 3 theo hộp | `q / B` (B = 0: mục 5) | `q × C / B` |

Tính bằng `Decimal` trong `localcontext` của `quantity_math` (độ chính xác 60), **nhân trước chia sau**, giữ tử và mẫu đến bước cuối để tránh
nhiễu `1/24 × 24`; không làm tròn hệ số. Dữ liệu cũ tương đương (mọi dòng `qty = 1`, vai 1 đến 3 theo đầu ra, `Q0 = 1`, vai 4, 5 theo thùng) cho mọi
hệ số bằng 1.

## 3. Truy vấn con chọn bản: `chosen_internal_boms(product_codes=None)`

Lý do dạng SQL: `build_bom_pairs`, `count_bom_products` trả **truy vấn con** để nối sổ giá trong SQL (CR-784 đo 6,7 s xuống 0,24 s); `pick_boms`
chọn trong Python nên không nối được. Tệp mới `backend/app/modules/bom/pick_sql.py`, chỉ đọc:

```
SELECT id, product_id, carton_qty, box_qty, base_qty, base_unit_id
FROM (SELECT b.*, ROW_NUMBER() OVER (PARTITION BY b.product_id
        ORDER BY CASE WHEN b.processor_id IS NULL THEN 0 ELSE 1 END, b.version_no, b.id) AS rn
      FROM tab_bom b [JOIN tab_product p ON p.id = b.product_id AND p.code IN (:product_codes)]
      WHERE b.status = 3 AND b.is_default = 1 AND b.purpose = 1 AND b.company_id IS NULL) t
WHERE rn = 1
```

- **Lọc mã đẩy vào trong** (N-1): `product_codes` (khi có) lọc ở WHERE bên trong, trước `ROW_NUMBER`, để MySQL không vật chất hóa cả `tab_bom`.
- Tương đương `pick_boms(mode="exact", processor_id=None, purpose=1, company_id=None)`, rơi sang `mode="card"` lấy `candidates[0]` khi bước 3
  trống. `uq_tab_bom_default` bảo đảm tối đa một bản mặc định mỗi bộ, nên thứ tự trên đúng cả ba nhánh. Không ghim (cụm Giá NVL không có ghim).
- Bài T-01 (phase 03) so từng mã với `pick_boms`, chạy cả SQLite lẫn MySQL.

## 4. Truy vấn con chọn dòng: `chosen_packaging_lines(product_codes=None, component_ids=None)` (C3)

Một chỗ duy nhất định nghĩa *một dòng mỗi vai*; **cả sáu hàm** (bốn hàm SQL và bộ đọc Python) đều đi qua nó, để *số sản phẩm dùng* bằng số dòng
sản phẩm bị ảnh hưởng, và Lịch sử theo sản phẩm không hiện mã nằm ngoài chi phí. Cùng tệp `pick_sql.py`.

Thứ tự **lọc trước, chọn sau**:

1. Lọc đủ điều kiện: dòng thuộc bản ở `chosen_internal_boms`; `line_role BETWEEN 1 AND 5`; `component_id IS NOT NULL` (mã đọc qua `tab_product.code`,
   khác rỗng). **Không** lọc bên lo ở bước này.
2. Chọn: `ROW_NUMBER() OVER (PARTITION BY bom_id, line_role ORDER BY line_no, id) = 1`; kèm `COUNT(*) OVER (PARTITION BY bom_id, line_role)` để
   biết vai có nhiều dòng.
3. Bên lo quyết **theo dòng đã chọn** (Q13): `supplied_by IN (2, 3)` thì vai đó là *do bên khác lo* (không vào tập mã, không tính tiền, cảnh báo 9).
   `0` chưa khai và `1` bên mình: tính.
4. Bộ lọc `component_ids` (dùng cho `uses_codes`, `usage_by_code(codes)`): đổi mã sang id bằng một lần tra `tab_product.code` (unique), rồi lọc ở
   bước 1 theo `component_id` (dùng chỉ mục `ix_tab_bom_line_component`, N-2).

Cột ra: `bom_id, product_id, fg_code, line_role, component_id, code, qty, qty_basis, unit_id, supplied_by, loss_pct, line_count`. Mã có bản được chọn
mà **mọi** vai đều do bên khác lo, hoặc không còn dòng nào: không vào cụm.

## 5. Đơn vị không đổi được (C4, Q11)

Hai lần đổi đều qua `quantity_math.convert` (không viết lại phép đổi):

| Lần đổi | Từ, sang | Hỏng khi |
|---|---|---|
| `Q0` | `base_unit_id` sang `tab_product.stock_unit_id` của mã được làm ra | Thiếu đơn vị tồn (`unit_missing`); khác nhóm (`unit_category_mismatch`, kể cả `chai` sang `cái`); thiếu hoặc 0 hệ số (`unit_no_factor`) |
| `q` | `unit_id` của dòng sang đơn vị tồn của thành phần (bỏ qua khi `unit_id` trống hoặc trùng) | Như trên |
| Hộp | `qty_basis = 3` mà `box_qty = 0` | Luôn hỏng |

Khi hỏng: **không** rơi về hệ số 1, **không** dùng `base_qty` thô. Dòng bị **loại khỏi phép tính tiền**: vai được đánh dấu trong
`unconvertible_roles`, không có hệ số; chi phí **cả mã rỗng** (như thiếu giá chai, vì không biết đúng tiền); cảnh báo 10 *không đổi được đơn vị*
kèm vai lên màn; B14 liệt kê kèm lý do của `convert`. Mã thành phần vẫn ở `codes` và ở cả sáu hàm (cùng một tập với `chosen_packaging_lines`), để
mã đó vẫn hiện ở Tác động, Bảng giá, Lịch sử và người dùng thấy mà sửa dữ liệu. Hệ số hợp lệ khác 1 cũng vào B14 (để soát).

## 6. Bộ đọc bảng chung

Tệp mới `backend/app/modules/packaging_cost/shared_bom_reader.py`:

- `load_bom_rows`: một truy vấn trên `chosen_packaging_lines` nối `chosen_internal_boms`, `tab_product` (mã được làm ra: `code`, `name`, `legal_name`
  chữ, `stock_unit_id`), đơn vị nạp bằng `quantity_math.load_units` (một truy vấn, hoặc gộp); gom ở Python, xếp `fg_code` tăng như cũ.
- `BomRow` thêm **ở cuối**, có mặc định: `factors: dict[int, Decimal]`, `outsourced_roles: frozenset[int]`, `multi_line_roles: frozenset[int]`,
  `unconvertible_roles: frozenset[int]`. Bộ đọc cũ không điền.
- Bài canh: `shared_bom_reader` và `pick_sql` có điều kiện `line_role` từ 1 đến 5 ở WHERE (không vô tình đọc vai 9, 10 khi ai đó mở rộng).

## 7. Dịch vụ đối chiếu (B14) và so số

Tệp mới `backend/app/modules/packaging_cost/legacy_bom_diff.py`, chỉ đọc:

1. **Cấu trúc** (khớp mã bằng `fg_key`). Loại lệch: chỉ ở bảng cũ · chỉ ở bảng chung · khác mã thành phần (theo vai) · khác quy cách thùng · vai có
   nhiều dòng · vai do bên khác lo (tách riêng *chai do bên khác lo*) · mọi vai do bên khác lo · mã chỉ có bản mặc định theo nơi làm cụ thể · hệ số
   khác 1 · đơn vị không đổi được (kèm lý do) · định mức cũ rỗng thành phần · dòng vai 1 đến 5 có hao hụt lớn hơn 0 · vai 6 trở lên có dòng (Q9).
2. **So số** (chạy bóng): cùng phiên, cùng trạng thái giá (`get_price_states` một lần cho hợp tập mã): so **cả sáu hàm** (`usage_by_code`, tập
   `component_codes_query`, tập cặp `build_bom_pairs`, `count_bom_products`, `list_bom_products`) và `compute_product_cost` **từng sản phẩm**
   (chi phí / chai, / thùng, cảnh báo). Ngưỡng tiền 0,0001.
3. In giờ chạy, `MAX(updated_at)` của `tab_packaging_bom`, và **dấu vân tay** bảng thành phần (số dòng + băm của các bộ `bom_id, part_type,
   part_code` xếp theo `id`; bảng thành phần không có cột thời gian), để thấy bảng cũ có bị sửa sau lần đối chiếu trước không (N-13). Kết quả gom **theo loại lệch** (số dòng mỗi loại + mẫu năm dòng) để biên bản ghi một lý do mỗi loại (Q7).

Script `backend/scripts/doi_chieu_dinh_muc_bao_bi.py`: chạy trong container `api`, phiên chỉ đọc (khuôn P7), xuất `.xlsx` ra đường truyền qua tham
số (ngoài repo; có chi phí bao bì, coi là tài liệu nội bộ). `--chi-cau-truc` bỏ phần so số. Hàm `count_uncovered(db)` (số mã bảng cũ không có bản
được chọn ở bảng chung) đặt ở đây, dùng lại cho đường `bom-source` và chặn bật (phase 02).

## 8. Tệp liên quan

| Loại | Tệp |
|---|---|
| Tạo | `backend/app/modules/bom/pick_sql.py`, `packaging_cost/shared_bom_reader.py`, `packaging_cost/legacy_bom_diff.py`, `backend/scripts/doi_chieu_dinh_muc_bao_bi.py` |
| Sửa | `packaging_cost/bom_parts_service.py` (bốn trường cuối của `BomRow`) |
| Chỉ đọc | `bom/pick.py`, `bom/model.py`, `bom/quantity_math.py`, `packaging_cost/bom_import.py` (`fg_key`), `product/model.py` |

## 9. Các bước

1. `chosen_internal_boms`, `chosen_packaging_lines` (docstring nêu tương đương `pick_boms` và tên bài canh).
2. Hệ số và đổi đơn vị qua `convert`; bốn trường của `BomRow`.
3. `shared_bom_reader` (sáu hàm, một truy vấn mỗi hàm).
4. `legacy_bom_diff` (cấu trúc, so số, `count_uncovered`) và script; chạy thử local.

## 10. Việc cần làm

- [ ] `pick_sql.py`: hai truy vấn con, lọc mã đẩy vào trong
- [ ] Hệ số, đổi đơn vị, bốn trường `BomRow` ở cuối
- [ ] `shared_bom_reader.py`
- [ ] `legacy_bom_diff.py`, `count_uncovered`, script; chạy thử local

## 11. Xong khi

T-01 đến T-04, T-11, T-12 (phase 03) xanh; script chạy trên local ra đủ các loại lệch; `ruff` sạch.

## 12. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Bộ chọn SQL lệch `pick_boms` khi P4 đổi luật chọn | Vừa × Cao | T-01 so từng mã, SQLite và MySQL |
| Sáu hàm lệch nhau về *một dòng mỗi vai* | Vừa × Cao | Một truy vấn con dùng chung; T-11 so sáu hàm |
| Hệ số, đơn vị sai làm sai giá | Vừa × Cao | `convert` dùng chung với bung lượng; hỏng thì chi phí rỗng + cảnh báo 10; T-03 |
| Đọc `tab_legal_name` lách `legal_name.read` | Thấp (đã chặn) × Cao | Chỉ cột chữ; T-07 |

## 13. Bảo mật

Không trả dòng vai 6 trở lên (không có công thức vai 9, 10), không đọc bản nháp, không trả nơi làm, không ghi `formula_view`, không nối
`tab_legal_name`. Script chỉ đọc, tệp ra ngoài repo. Chính sách đọc không cần `bom.read` chờ chủ dự án duyệt (plan Q6).
