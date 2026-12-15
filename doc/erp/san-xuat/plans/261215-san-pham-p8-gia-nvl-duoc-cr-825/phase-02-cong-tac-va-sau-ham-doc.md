# Phase 02: công tắc và sáu hàm đọc

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Phụ thuộc [phase 01](phase-01-doc-va-doi-chieu.md) (bộ chọn SQL, bộ đọc). Làm ngay được: công tắc mặc định TẮT nên
người dùng không thấy gì đổi cho tới khi bật.

## 1. Luồng dữ liệu

```
Đường API cụm Giá NVL / công cụ trợ lý
        |  (không đổi: cùng hàm, cùng tham số)
        v
sáu hàm đọc (bom_parts_service, history_product_pairs, list_bom_products)
        |-- is_shared_bom_source() = False --> tab_packaging_bom + _part       (như hôm nay)
        |-- is_shared_bom_source() = True  --> chosen_internal_boms() + tab_bom_line vai 1..5
        v
BomRow / dict / Select / Subquery cùng hình dạng --> compute_product_cost (+ hệ số, + vai bên khác lo) --> JSON chỉ THÊM trường
```

## 2. Công tắc

| Mục | Quyết |
|---|---|
| Tên | `packaging_bom_source_shared` (bool) |
| Chỗ | `core/config.py` `PACKAGING_BOM_SOURCE_SHARED: bool = False`; `core/app_settings.REGISTRY`; mục trong danh sách cấu hình hiện trên màn (`setting/service.py`, nhóm `system`): nhãn *Giá nguyên vật liệu đọc định mức chung*, gợi ý *Tắt: đọc màn Định mức bao bì cũ. Bật: đọc bản định mức hiệu lực ở phần Sản phẩm. Đổi xong chờ một phút* |
| Mặc định | TẮT (đọc bảng cũ). Không có dòng `tab_setting` thì rơi về `.env`, `.env` không khai thì `False` |
| Phạm vi | **Toàn cục**, không theo công ty: bảng cũ không có cột công ty, bản nội bộ (`purpose = 1`) cũng bắt buộc `company_id` trống; danh mục định mức đã khai `PUBLIC` |
| Đọc ở đâu | **Một chỗ**: `packaging_cost/bom_source_switch.py` `is_shared_bom_source() -> bool` gọi `app_settings.get` |
| Ai đổi | Màn Cấu hình hệ thống (quyền sẵn có của màn đó). Đổi được ghi nhật ký trước / sau qua đường lưu cấu hình sẵn có (kiểm lại khi làm) |
| Hiệu lực | Bộ đệm cấu hình 30 giây mỗi tiến trình: trong tối đa 30 giây sau khi đổi, các tiến trình có thể đọc khác nhau, một phản hồi có thể trộn hai nguồn. Chấp nhận (đổi vài lần cả đời công tắc); ghi vào gợi ý của mục cấu hình |
| Thiếu dữ liệu khi bật | **Không** rơi về bảng cũ từng mã (Q5): mã không có bản được chọn thì coi như không có định mức (như mã không có dòng ở bảng cũ hôm nay). Chặn bằng điều kiện bật (đối chiếu loại *chỉ ở bảng cũ* phải bằng 0 hoặc phòng xác nhận) |

Vì sao không rơi về từng mã: hai nguồn trộn trong một phép tính làm đối chiếu vô nghĩa, khóa mã hai bảng khác nhau (`fg_code` tự do và `product_code`),
và `build_bom_pairs` phải hợp hai truy vấn con.

## 3. Sáu hàm đọc

Mỗi hàm cũ giữ nguyên tên, chữ ký, chỗ ở; dòng đầu thân hàm rẽ nhánh sang bản ở `shared_bom_reader` (import trong thân hàm để tránh vòng import, vì
bộ đọc mới dùng `BomRow` của `bom_parts_service`).

| # | Hàm, chữ ký, trả về | Nơi gọi (màn / công cụ) | Bản bảng chung |
|---|---|---|---|
| 1 | `load_bom_rows(db, *, fg_codes=None, uses_codes=None) -> list[BomRow]` | `impact_service.compute_impact` (Tác động giá; công cụ trợ lý tác động giá), `product_overview_service.build_product_overview` (Tổng hợp theo sản phẩm; công cụ chi phí bao bì), `assistant/tools/packaging_cost_tool._costs_of_products` | Một truy vấn (phase 01 mục 4); `fg_codes` lọc `product_code`; `uses_codes` giữ bản có ít nhất một dòng vai 1 đến 5 mang mã đó; xếp `product_code` |
| 2 | `usage_by_code(db, codes=None) -> dict[str, int]` | `price_list_service._component_usage` (Bảng giá VTBB: cột *số sản phẩm dùng*, tập mã `bom`), `last_prices_service` (Giá mua gần nhất: tập mã thành phần), `packaging_cost_tool._usage` (tra giá VTBB) | `COUNT(DISTINCT bom_id)` theo `component_code` trên các bản được chọn, vai 1 đến 5, bên mình lo, một dòng mỗi vai |
| 3 | `component_codes_query() -> Select` (một cột) | `history_service` (tập mã VTBB của Lịch sử mua hàng, `union` với báo giá), `packaging_cost_tool._search_codes` | `select(BomLine.component_code)` cùng điều kiện; vẫn **một cột** để `union` không vỡ |
| 4 | `build_bom_pairs(fg_codes: list[str]) -> Subquery` cột `fg_code, fg_name, code, role` | `history_service.build_history` chế độ sản phẩm (danh sách, Excel) | `product_code AS fg_code`, `tab_product.name AS fg_name`, `component_code AS code`, `MIN(line_role) AS role`; gom như cũ |
| 5 | `count_bom_products(fg_codes: list[str])` truy vấn con vô hướng | `history_service` (thẻ *Số sản phẩm*) | `COUNT(DISTINCT product_code)` trên bản được chọn có dòng bao bì |
| 6 | Thân `GET /api/packaging-cost/fg-options` | Ô chọn sản phẩm của Lịch sử mua hàng (hai giao diện) | Tách thành `list_bom_products(db) -> list[tuple[str, str]]` trong `bom_parts_service` (rẽ nhánh như năm hàm kia); đường API trả đúng `{items: [{code, name}]}` |

Hợp đồng ra ngoài **chỉ thêm trường**: phần tử `parts` của chi phí một mã thêm `factor` (chuỗi số, chỉ khác `"1"` khi đọc bảng chung có lượng khác 1)
để người xem hiểu vì sao tổng khác tổng giá từng phần. Không đổi tên, không bỏ trường nào; `fg_code`, `fg_name` vẫn giữ tên cũ.

## 4. `cost_service` và cảnh báo

- `compute_product_cost`: mỗi phần nhân `factor = getattr(bom, "factors", {}).get(vai, 1)` trước khi cộng (vai 4, 5 vẫn chia `carton_qty` như cũ, hệ số
  đã quy theo nghĩa cũ ở phase 01 mục 2). Chai cũng nhân. Bảng cũ: hệ số 1, kết quả trùng từng số (bài T-05).
- `_product_warnings`: vai trong `outsourced_roles` không báo *chưa khai mã* (2); vai trong `multi_line_roles` thêm cảnh báo mới.
- Mã cảnh báo mới `CostWarning.MULTI_LINE_ROLE = 8` (6, 7 đã bỏ, cấm tái dùng) ở `core/packaging_price_codes.py`, nhãn *Vai có nhiều dòng, đang tính
  dòng đầu*. Chạy `backend/scripts/gen_status_ts.py` (v2 tự có nhãn); v1 viết tay nhãn ở `frontend/src/utils/packaging-price.ts` (bảng số sang chữ).
  Nếu Q3 chọn *chỉ ghi biên bản* thì bỏ mục này.

## 5. Giao diện

| Chỗ | Đổi | Lý do |
|---|---|---|
| Năm màn tính của cụm | **Không đổi** | Hình dạng dữ liệu giữ nguyên; tên sản phẩm có thể khác (plan mục 7) |
| Màn Định mức bao bì cũ (hai giao diện) | Dải báo khi công tắc bật: *Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá.* | Màn cũ vẫn sửa được (bước 2 mục 11.2) nên phải nói rõ |
| Đường mới | `GET /api/packaging-cost/bom-source` -> `{shared: bool}`, gác `require_any` `read` trên sáu khóa của cụm (như `fg-options`); docstring tiếng Việt; thêm dòng ở `doc/erp/thu-mua/tai-lieu-ky-thuat/api.md` bằng script dựng bảng | Hai giao diện cần biết vị trí công tắc |

v2: gắn dải báo qua chỗ cắm sẵn có của cấu hình `packaging-bom-crud.tsx`; **nếu** phải sửa `frontend-v2/src/shared/crud` thì chờ CR-824 đợt 1a gộp xong
(agent đó đang giữ tệp). v1: gắn ở màn CRUD chung theo khuôn `packaging-cruds.tsx` (v1 đóng băng, nhưng cụm Giá NVL đang chạy prod ở `thumua`; người
giữ cụm quyết, Q10 ở [plan mục 8](plan.md#8-câu-chờ-chốt-kèm-mặc-định)). Nhãn nguồn dữ liệu trên năm màn tính: **không làm** (YAGNI).

## 6. Quyền

| Câu | Quyết | Lý do |
|---|---|---|
| Đường của cụm có cần `bom.read` khi đọc bảng chung? | **Không**; giữ nguyên khóa từng màn của bao-CR-792 (`packaging_impact`, `packaging_product_summary`, `packaging_price_list`, `packaging_last_price`, `packaging_history`, `packaging_bom`) và khóa nguyên liệu bao-CR-800 | Bộ đọc chỉ lấy dòng vai 1 đến 5 (chai, nắp, nhãn, nhãn dán thùng, thùng) của bản hiệu lực: cùng loại thông tin màn Định mức bao bì cũ đang cho người có `packaging_bom.read` xem. Không có dòng vai 9, 10 (công thức), không có bản nháp, không có nơi gia công |
| Dấu *xem công thức* (`formula_view`, CR-816 / CR-818) | Không ghi | `FORMULA_ROLES` = vai 9, 10; bộ đọc không bao giờ trả hai vai đó |
| Che nhật ký theo `bom.read` (P6) | Không liên quan | Cụm Giá NVL không đọc nhật ký định mức |
| Người chỉ có quyền Giá NVL, không có `bom.read` | Thấy mã bao bì và chi phí như hôm nay; không mở được trang bản định mức (liên kết, nếu có về sau, gác `bom.read`) | Tách quyền như CR-792: quyền màn nào xem màn đó |
| Phạm vi (`SCOPE_FIELDS`) | Không đổi | Định mức nội bộ không có cột pháp nhân; giá vẫn lọc theo pháp nhân trên sổ giá như cũ |
| Script đối chiếu | Chạy bằng tài khoản máy chủ, không có đường API. Nếu về sau mở API thì gác **cả** `bom.read` và `packaging_bom.read` | Hai bên dữ liệu thuộc hai khóa |

Rủi ro còn lại: mã nguyên liệu (nhóm `NL`) không bao giờ là vai 1 đến 5, nên `material_scope` không đổi; vẫn để bài T-08 canh.

## 7. Hiệu năng và bộ nhớ đệm

- **Số truy vấn cố định**: mỗi hàm một truy vấn ở cả hai vị trí; bài đếm truy vấn so hai vị trí trên cùng một đường (T-06).
- **Ngưỡng** (đo bằng script trên bản sao dev sau P7b, so với cùng đường khi công tắc tắt): `load_bom_rows` toàn bộ dưới 3 lần thời gian cũ và dưới
  100 ms; Lịch sử mua hàng chế độ sản phẩm, mọi sản phẩm, trang 1 dưới 0,5 s (CR-784 đo 0,24 s ở bảng cũ); Bảng giá VTBB không chậm hơn 20%.
- Rủi ro lớn nhất: vũ trụ mã tăng (khoảng 1.000 lên vài nghìn mã hàng) làm số cặp *lần mua × sản phẩm* của chế độ sản phẩm tăng theo (một mã thùng dùng ở
  275 sản phẩm hôm nay có thể lên hơn nghìn). Đường đó đã gom bằng `pair_counts`; đo trước khi bật.
- Chỉ mục: `uses_codes` và `usage_by_code` lọc theo `component_code`, bảng dòng chưa có chỉ mục cột đó. Khoảng 25.000 dòng vai 1 đến 5 thì quét vẫn
  nhanh; **chỉ** khi đo vượt ngưỡng mới thêm `(component_code, line_role)` trong **một** migration kèm bài canh chỉ mục (luật *index gom một migration*,
  cách CR-823 đề xuất mục 1).
- Bộ nhớ đệm: **không thêm**. Công tắc đi qua bộ đệm cấu hình sẵn có; `compute_product_cost` giữ `lru_cache` cũ (khóa theo danh tính `BomRow`, ba
  trường mới không đổi cách băm). Ô chọn `fg-options` vài nghìn dòng không phân trang: chấp nhận (khoảng 200 KB), đo kích thước trả về ở T-07.

## 8. Tệp liên quan

| Loại | Tệp |
|---|---|
| Tạo | `backend/app/modules/packaging_cost/bom_source_switch.py` |
| Sửa | `packaging_cost/bom_parts_service.py` (rẽ nhánh ba hàm, `list_bom_products`), `packaging_cost/history_product_pairs.py` (rẽ nhánh hai hàm), `packaging_cost/history_controller.py` (`fg-options` gọi `list_bom_products`, đường `bom-source`), `packaging_cost/cost_service.py`, `packaging_cost/impact_service.py` (thêm `factor` vào phần tử `parts` nếu `product_row` dựng ở đây), `core/packaging_price_codes.py`, `core/config.py`, `core/app_settings.py`, `modules/setting/service.py`, `frontend-v2/src/shared/constants/statuses.ts` (sinh máy), `frontend-v2/src/modules/procurement/config/packaging-bom-crud.tsx`, `frontend/src/utils/packaging-price.ts`, `frontend/src/config/packaging-cruds.tsx` |
| Không đụng | `bom/controller.py`, `bom/serializer.py`, `legal_name/`, `frontend-v2/src/shared/crud`, `frontend-v2/src/modules/production` (agent CR-824) |

## 9. Các bước

1. Công tắc (config, registry, mục cấu hình, `bom_source_switch`).
2. Rẽ nhánh sáu hàm; `fg-options` qua `list_bom_products`.
3. `cost_service` (hệ số, vai bên khác lo, cảnh báo 8); `gen_status_ts.py`.
4. Đường `bom-source`; dải báo hai giao diện; `api.md` bằng script dựng bảng.
5. Cổng: `ruff`, bài kiểm của phase 03 ở hai vị trí; `npm run typecheck`, `npm run lint`, `npx vitest run src/modules/procurement`.

## 10. Việc cần làm

- [ ] Công tắc, một chỗ đọc
- [ ] Rẽ nhánh `load_bom_rows`, `usage_by_code`, `component_codes_query`, `build_bom_pairs`, `count_bom_products`, `list_bom_products`
- [ ] `cost_service`: hệ số, vai bên khác lo, mã cảnh báo 8
- [ ] Đường `bom-source` + docstring + `api.md`
- [ ] Dải báo v2, v1
- [ ] Cổng kiểm backend, frontend

## 11. Xong khi

Công tắc tắt: mọi bài cũ của cụm xanh không sửa số mong đợi. Công tắc bật trên bộ dựng song sinh: cùng số. Màn cũ hiện dải báo khi bật.

## 12. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Giá sai khi đọc nguồn mới (hệ số, chọn bản) | Vừa × Cao | Chạy bóng phase 03; bật dev trước; lùi bằng tắt công tắc |
| Người đang sửa màn cũ sau khi bật, tưởng có tác dụng | Cao × Vừa | Dải báo; thông báo người dùng cụm; bước 5 khóa màn |
| Trộn nguồn trong 30 giây sau khi đổi | Thấp × Thấp | Gợi ý *chờ một phút*; không đổi giờ cao điểm |
| Vòng import `bom_parts_service` và `shared_bom_reader` | Thấp × Thấp | Import trong thân hàm |

## 13. Kế hoạch lùi

Tắt công tắc trên màn Cấu hình hệ thống: trong 30 giây mọi tiến trình đọc lại bảng cũ. Không có dữ liệu nào bị đổi (P8 không ghi bảng nào), nên lùi
không mất gì. Lùi mã: revert commit P8; dòng `tab_setting` còn lại vô hại (khóa không còn trong `REGISTRY` thì không ai đọc).
