# Phase 01: đọc bảng chung và đối chiếu hai nguồn

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Ưu tiên cao: mọi phase sau dùng bộ chọn bản và bộ đọc ở đây. Làm ngay được; lượt chạy thật của script cần dữ liệu P7b.

## 1. Điều thấy khi soát mã (15/12/2026)

- **Sáu hàm đọc** đúng như mục 11.2 tệp 01, không có chỗ đọc thứ bảy ngoài phần ghi: `load_bom_rows`, `usage_by_code`, `component_codes_query`
  (`packaging_cost/bom_parts_service.py`); `build_bom_pairs`, `count_bom_products` (`history_product_pairs.py`); thân đường `GET /fg-options`
  (`history_controller.py`, tự `db.query(PackagingBom...)`). Còn lại chỉ là **ghi** (màn CRUD `bom_controller.py` qua `make_crud_router`,
  `bom_import.py`, `batch_purge_service.py`) và cột chỉ đọc `column_property` trong `model.py` (chỉ màn CRUD dùng). Giao diện đọc `/api/packaging-boms`
  **chỉ** ở màn CRUD Định mức bao bì (v2 `packaging-bom-crud.tsx`, v1 `config/packaging-cruds.tsx`).
- `BomRow` (cũ) = `fg_code, fg_name, legal_name, carton_qty, codes{vai: mã}`; `compute_product_cost` đọc `carton_qty` và `code_of(vai)`, vai 4, 5
  chia quy cách thùng, vai khác lượng 1. Hàm này có `lru_cache` theo **danh tính** đối tượng (`BomRow` khai `eq=False`).
- `bom/pick.py` có tên **trùng** `load_bom_rows` và `BomRow` với `packaging_cost/bom_parts_service.py` nhưng khác nghĩa: mã mới import có bí danh.
- `PackagingRole` 1 đến 5 trùng số `BomLineRole` 1 đến 5 (`core/bom_codes.PACKAGING_ROLES` đã khai). Vai 1 của bảng chung rộng hơn: chai, can, xô, túi.
- Chỉ mục `tab_bom_line`: `(bom_id, line_no)`, `(component_id, line_role, bom_id)`; **không** có chỉ mục theo `component_code`.
- Dữ liệu local: `tab_packaging_bom` 1.000 mã (vai 1: 1.000, vai 2: 991, vai 3: 983, vai 4: 104, vai 5: 0); `tab_bom` 10 bản thử. Số prod chưa đo.

## 2. Bảng ánh xạ cột và khái niệm

| Bảng cũ | Bảng chung | Quy tắc đọc ở P8 | Ánh xạ được? |
|---|---|---|---|
| `tab_packaging_bom.fg_code` (unique, chuỗi) | `tab_bom.product_code` của bản được chọn | Khóa của `BomRow.fg_code`. So hai nguồn dùng `bom_import.fg_key` (hoa, bỏ số 0 đầu) | Có |
| `fg_name` | `tab_product.name` | Đổi nguồn tên (plan mục 7) | Có, giá trị có thể khác |
| `legal_name` (chữ) | `tab_legal_name.name` qua `tab_product.legal_name_id`; không có thì `tab_product.legal_name` | | Có |
| `carton_qty` | `tab_bom.carton_qty` | Giữ nghĩa *số đơn vị tồn một thùng* | Có |
| Một định mức mỗi mã (unique) | Nhiều bản mỗi mã (`version_no`, `status`, `is_default`, `processor_id`, `purpose`, `company_id`) | Chọn **một** bản: mục 3 | Có, qua bộ chọn |
| `part_type` 1 đến 5 | `line_role` 1 đến 5 | Chỉ đọc vai 1 đến 5 | Có |
| (không có) | `line_role` 6 đến 13 | Bỏ qua (Q9) | **Không** |
| Mỗi vai một mã | Mỗi vai nhiều dòng | Lấy dòng `line_no` nhỏ nhất (cùng `line_no` thì `id` nhỏ nhất), gắn cảnh báo 8 (Q3) | Một phần |
| `part_code` chuỗi | `component_code` (bản chép), `component_id` | Đọc `component_code`; dòng `component_id` trống (chưa có mã, chỉ có chữ) bỏ qua | Một phần |
| Lượng ngầm 1 | `qty` + `qty_basis` (1 đầu ra, 2 thùng, 3 hộp) + `base_qty`, `box_qty` | Đổi thành **hệ số theo nghĩa cũ** (bảng dưới) | Có |
| (không có) | `loss_pct` | **Không** nhân hao hụt (mục 11.2) | Bỏ qua có chủ ý |
| (không có) | `unit_id` của dòng | Khác đơn vị tồn của thành phần: vẫn dùng `qty`, liệt kê ở đối chiếu | Một phần |
| (không có) | `supplied_by` 2 khách, 3 nơi gia công | Bỏ khỏi chi phí và tập mã; vai đó không báo *thiếu mã* (Q2). 0 chưa khai và 1 bên mình: tính | Có |
| (không có) | `component_bom_id`, `density`, `same_as_product_id` | Không dùng (bao bì không bung tầng) | Không cần |
| `import_batch_id`, ghi `created_by` | Có ở cả hai | Không dùng khi đọc | Không cần |

**Hệ số theo nghĩa cũ** (để `compute_product_cost` giữ nguyên công thức *vai 4, 5 chia quy cách thùng*). `C` = `carton_qty`, `B` = `box_qty`,
`Q0` = `base_qty` đổi sang đơn vị tồn của mã được làm ra (cùng nhóm, hệ số `factor_to_base`):

| `qty_basis` | Vai 1, 2, 3 (tính theo đơn vị) | Vai 4, 5 (hàm cũ chia `C`) |
|---|---|---|
| 1 theo đầu ra | `qty / Q0` | `qty × C / Q0` |
| 2 theo thùng | `qty / C` (C = 0: bỏ dòng, cảnh báo 4 *thiếu quy cách thùng*) | `qty` |
| 3 theo hộp | `qty / B` (B = 0: bỏ dòng, liệt kê) | `qty × C / B` |

Dữ liệu cũ tương đương: mọi dòng `qty = 1`; vai 1 đến 3 theo đầu ra, `Q0 = 1`; vai 4, 5 theo thùng. Khi đó mọi hệ số bằng 1 và kết quả trùng từng số.

## 3. Bộ chọn bản dạng SQL

Lý do: `build_bom_pairs` và `count_bom_products` trả **truy vấn con** để nối với sổ giá trong SQL (lọc, xếp, phân trang tại máy chủ, CR-784 đo
6,7 s xuống 0,24 s); `pick_boms` chọn trong Python nên không nối được. Một truy vấn con dùng chung cho cả sáu hàm.

`chosen_internal_boms()` (tệp mới `backend/app/modules/bom/pick_sql.py`, chỉ đọc):

```
SELECT id, product_id, product_code, carton_qty, box_qty, base_qty, base_unit_id
FROM (SELECT ..., ROW_NUMBER() OVER (PARTITION BY product_id
        ORDER BY CASE WHEN processor_id IS NULL THEN 0 ELSE 1 END, version_no, id) AS rn
      FROM tab_bom WHERE status = 3 AND is_default = 1 AND purpose = 1 AND company_id IS NULL) t
WHERE rn = 1
```

Tương đương `pick_boms(mode="exact", processor_id=None, purpose=1, company_id=None)`, rơi sang `mode="card"` lấy `candidates[0]` khi bước 3 trống
(đúng quy tắc *Chọn bản* của mục 11.2). Hàm cửa sổ chạy được trên MySQL 8 và SQLite của bài kiểm; không dùng `LATERAL`. **Bài kiểm tương đương**
(T-01, phase 03) dựng ngẫu nhiên bản nhiều trạng thái, nhiều nơi làm, rồi so `chosen_internal_boms` với `pick_boms` từng mã: đây là chốt giữ luật
*một hàm chọn bản*; sửa `select_bom` mà quên tệp này thì bài đỏ.

Mã được tính là **có định mức bao bì** khi bản được chọn có ít nhất một dòng vai 1 đến 5 do bên mình lo, có `component_code`. Bản ruột, bản chỉ có
nguyên liệu không lọt vào cụm Giá NVL.

## 4. Bộ đọc bảng chung

Tệp mới `backend/app/modules/packaging_cost/shared_bom_reader.py`, sáu hàm cùng chữ ký và kiểu trả về với bản cũ (bảng ở phase 02 mục 3):

- Một truy vấn cho `load_bom_rows`: `chosen` nối `tab_bom_line` (vai 1 đến 5, `supplied_by IN (0, 1)`, `component_code <> ''`), nối trái `tab_product`
  (tên, `legal_name`, `stock_unit_id`), `tab_legal_name`, `tab_unit` (hệ số của `base_unit_id` và đơn vị tồn); gom ở Python theo `product_code`, xếp
  `product_code` tăng như cũ. Bộ lọc `fg_codes`, `uses_codes` giữ nghĩa cũ.
- `BomRow` thêm ba trường **có mặc định** (người gọi cũ không vỡ): `factors: dict[int, Decimal]` (rỗng = mọi vai hệ số 1), `outsourced_roles:
  frozenset[int]` (vai có dòng do khách hoặc nơi gia công lo, bỏ cảnh báo *thiếu mã*), `multi_line_roles: frozenset[int]` (vai có nhiều dòng). Bộ
  đọc cũ không điền ba trường này.
- Vai có nhiều dòng: chỉ dòng đầu (theo `line_no`, rồi `id`) vào `codes`; **cả sáu hàm** cùng giữ một mã mỗi vai, để số đếm, cặp lịch sử và chi phí
  đi trên cùng một tập. Các dòng sau chỉ hiện ở biên bản đối chiếu.

## 5. Dịch vụ đối chiếu (B14) và so số

Tệp mới `backend/app/modules/packaging_cost/legacy_bom_diff.py`, chỉ đọc, hai phần:

1. **Đối chiếu cấu trúc (B14 tệp 02).** Khớp mã hàng bằng `fg_key`. Loại lệch: chỉ ở bảng cũ · chỉ ở bảng chung · khác mã thành phần (theo vai) ·
   khác quy cách thùng · vai có nhiều dòng · dòng do khách hoặc nơi gia công lo · mã chỉ có bản mặc định theo nơi làm cụ thể · hệ số khác 1 ·
   đơn vị dòng khác đơn vị tồn · vai 6 trở lên có dòng (Q9). Một truy vấn mỗi nguồn, so ở Python.
2. **So số (chạy bóng).** Gọi cả hai bộ đọc trên cùng phiên, cùng trạng thái giá (`get_price_states` một lần cho hợp tập mã): so `usage_by_code`,
   tập `component_codes_query`, tập `fg-options`, số cặp `build_bom_pairs`, và `compute_product_cost` từng mã (chi phí / chai, / thùng, cảnh báo).
   Lệch số tiền dùng ngưỡng 0,0001 (độ làm tròn của `cost_service`).

Script `backend/scripts/doi_chieu_dinh_muc_bao_bi.py`: chạy trong container `api`, **chỉ đọc** (phiên `SET SESSION TRANSACTION READ ONLY` như khuôn
P7), xuất `.xlsx` ra đường truyền qua tham số (ngoài repo: tệp có tên sản phẩm, không có giá bán; có chi phí bao bì nên coi như tài liệu nội bộ, không
gửi ra ngoài). Tham số `--chi-cau-truc` bỏ phần so số. Không có đường API, không có màn (B14 là báo cáo tạm, bỏ ở bước 5).

## 6. Tệp liên quan

| Loại | Tệp |
|---|---|
| Tạo | `backend/app/modules/bom/pick_sql.py`, `backend/app/modules/packaging_cost/shared_bom_reader.py`, `backend/app/modules/packaging_cost/legacy_bom_diff.py`, `backend/scripts/doi_chieu_dinh_muc_bao_bi.py` |
| Sửa | `backend/app/modules/packaging_cost/bom_parts_service.py` (ba trường mặc định của `BomRow`) |
| Chỉ đọc | `bom/pick.py`, `bom/model.py`, `packaging_cost/bom_import.py` (`fg_key`), `product/model.py`, `legal_name/model.py`, `unit` |

## 7. Các bước

1. `pick_sql.chosen_internal_boms()` trả `Subquery`; docstring tiếng Việt nêu tương đương `pick_boms` và tên bài kiểm canh.
2. `shared_bom_reader`: sáu hàm; hàm phụ `_factor(role, line, bom, units)` theo bảng mục 2; một truy vấn mỗi hàm.
3. Ba trường mặc định của `BomRow`.
4. `legacy_bom_diff`: `compare_structure(db) -> list[DiffRow]`, `compare_numbers(db, scope_cond) -> list[NumberDiff]`.
5. Script, kèm `--help` tiếng Việt; chạy thử trên dữ liệu local (10 bản thử + 1.000 bản cũ) để thấy đủ loại lệch.

## 8. Việc cần làm

- [ ] `pick_sql.py` + docstring
- [ ] `shared_bom_reader.py` (sáu hàm, hệ số)
- [ ] `BomRow` thêm ba trường có mặc định
- [ ] `legacy_bom_diff.py` (cấu trúc, số)
- [ ] Script đối chiếu, chạy thử local

## 9. Xong khi

Bài T-01 đến T-04 (phase 03) xanh; script chạy trên local ra đủ các loại lệch; `ruff` sạch.

## 10. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Bộ chọn SQL lệch `pick_boms` khi P4 đổi luật chọn | Vừa × Cao | T-01 so từng mã trên dữ liệu ngẫu nhiên |
| Hệ số sai (đơn vị `base_qty` khác đơn vị tồn) làm sai giá | Vừa × Cao | Bảng mục 2 thành bài T-03 từng ô; đối chiếu liệt kê mọi hệ số khác 1 |
| Trùng tên `BomRow` / `load_bom_rows` giữa hai phân hệ gây import nhầm | Thấp × Vừa | Import có bí danh; `ruff` |

## 11. Bảo mật

Bộ đọc không trả dòng vai 9, 10 (công thức), nên không ghi dấu *xem công thức* (`formula_view`) và không cần che theo `bom.read`. Script chỉ đọc, chạy bằng
tài khoản máy chủ, tệp ra ngoài repo.
