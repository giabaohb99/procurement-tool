# Phase 02: công tắc và sáu hàm đọc

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 15/12/2026 | anh Được (NSU231) | Nháp; sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) C1, C2, C4, N-7, N-8, N-11, N-12 | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Phụ thuộc [phase 01](phase-01-doc-va-doi-chieu.md). Làm ngay được: công tắc mặc định TẮT nên người dùng không thấy gì
đổi cho tới khi bật.

## 1. Luồng dữ liệu

```
Đường API cụm Giá NVL / công cụ trợ lý
        |  (không đổi: cùng hàm, cùng tham số; ba hàm thêm tham số db=None ở cuối)
        v
sáu hàm đọc --> is_shared_bom_source(db)  [đọc MỘT lần mỗi lượt gọi]
        |-- False --> tab_packaging_bom + _part                                (như hôm nay)
        |-- True  --> chosen_internal_boms() + chosen_packaging_lines() + tab_product
        v
BomRow / dict / Select / Subquery cùng hình dạng --> compute_product_cost (hệ số, bên khác lo, đơn vị) --> JSON chỉ THÊM trường
```

## 2. Công tắc

| Mục | Quyết |
|---|---|
| Tên | `packaging_bom_source_shared` (bool) |
| Chỗ | `core/config.py` `PACKAGING_BOM_SOURCE_SHARED: bool = False`; `core/app_settings.REGISTRY`; mục cấu hình nhóm `system` ở `setting/service.py`: nhãn *Giá nguyên vật liệu đọc định mức chung*, gợi ý *Tắt: đọc màn Định mức bao bì cũ. Bật: đọc bản định mức hiệu lực ở phần Sản phẩm. Chỉ bật được khi mọi mã ở định mức cũ đã có bản ở phần Sản phẩm. Đổi xong chờ một phút* |
| Mặc định | TẮT. Không có dòng `tab_setting` thì rơi về `.env`, không khai thì `False` |
| Phạm vi | **Toàn cục**: bảng cũ không có cột công ty, bản nội bộ bắt buộc `company_id` trống |
| Đọc ở đâu | **Một chỗ**: `packaging_cost/bom_source_switch.py` `is_shared_bom_source(db=None) -> bool`; phần đọc thô tách thành `_read_setting()` (bài kiểm thay được) |
| Đọc **một lần mỗi lượt gọi** (N-6 của điều phối, N-7 của báo cáo) | Prod chạy `--workers 2`, bộ đệm cấu hình 30 giây mỗi tiến trình: một phản hồi gọi ba hàm (Lịch sử chế độ sản phẩm: `build_bom_pairs`, `count_bom_products`, `component_codes_query`) có thể cắt đúng ranh giới đệm và trộn nguồn. Cách chặn: lần đọc đầu trong lượt gọi lưu kết quả vào ngữ cảnh lượt gọi sẵn có (`core/request_context`, thêm một ô nhớ nhỏ); các lần sau trong cùng lượt đọc lại ô đó. Ngoài lượt gọi HTTP (script, việc nền) thì đọc thẳng. Ba hàm chưa có `db` (`component_codes_query`, `build_bom_pairs`, `count_bom_products`) thêm tham số `db=None` ở **cuối** để truyền xuống khi cần; người gọi cũ không vỡ |
| Hai tiến trình khác nhau | Trong tối đa 30 giây sau khi đổi, hai worker có thể trả khác nhau giữa **hai** lượt gọi (không trong một lượt). Chấp nhận; gợi ý *chờ một phút* |
| Dịch vụ AI riêng | `erp.settings_snapshot()` trả **mọi** khóa của `tab_setting` nên khóa mới tự có; không sửa |
| Ai đổi | Màn Cấu hình hệ thống. Đường lưu cấu hình đã ghi nhật ký trước / sau (`setting/service._write_audit`, người rà đã kiểm) |
| **Chặn bật** (N-8 của báo cáo) | Đường lưu cấu hình: đổi khóa này sang bật mà `count_uncovered(db) > 0` thì 422 *Còn N mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm*. Tắt luôn được. Mã phòng xác nhận bỏ thì xóa ở màn cũ (Q12) |
| Thiếu dữ liệu khi đã bật | **Không** rơi về bảng cũ từng mã (Q5): mã không có bản được chọn thì biến mất khỏi năm màn. `uncovered` hiện ở dải báo (mục 5) nếu ai đó sửa bảng cũ sau khi bật |

## 3. Sáu hàm đọc

Mỗi hàm cũ giữ nguyên tên, chỗ ở; dòng đầu thân hàm rẽ nhánh sang bản ở `shared_bom_reader` (import trong thân hàm, tránh vòng import).

| # | Hàm, chữ ký, trả về | Nơi gọi (màn / công cụ) | Bản bảng chung |
|---|---|---|---|
| 1 | `load_bom_rows(db, *, fg_codes=None, uses_codes=None) -> list[BomRow]` | `impact_service.compute_impact` (Tác động giá; công cụ trợ lý tác động giá), `product_overview_service.build_product_overview` (Tổng hợp theo sản phẩm; công cụ chi phí bao bì), `packaging_cost_tool._costs_of_products` | Một truy vấn trên hai truy vấn con; `fg_codes` truyền vào `chosen_internal_boms(product_codes)`; `uses_codes` đổi sang `component_ids` rồi giữ bản có ít nhất một dòng được chọn mang mã đó |
| 2 | `usage_by_code(db, codes=None) -> dict[str, int]` | `price_list_service._component_usage` (Bảng giá VTBB), `last_prices_service` (Giá mua gần nhất), `packaging_cost_tool._usage` | `COUNT(DISTINCT bom_id)` theo mã trên `chosen_packaging_lines` (dòng được chọn, bên mình lo, đổi được đơn vị **hoặc không**: mã vẫn được đếm để người dùng thấy) |
| 3 | `component_codes_query(db=None) -> Select` (một cột) | `history_service` (tập mã VTBB, `union` báo giá), `packaging_cost_tool._search_codes` | Một cột `code` từ `chosen_packaging_lines`, bên mình lo |
| 4 | `build_bom_pairs(fg_codes, db=None) -> Subquery` cột `fg_code, fg_name, code, role` | `history_service.build_history` chế độ sản phẩm (danh sách, Excel) | Từ `chosen_packaging_lines` nối `tab_product`; `MIN(line_role)` gom như cũ; `fg_codes` đẩy vào truy vấn con |
| 5 | `count_bom_products(fg_codes, db=None)` truy vấn con vô hướng | `history_service` (thẻ *Số sản phẩm*) | `COUNT(DISTINCT product_id)` trên `chosen_packaging_lines`, bên mình lo |
| 6 | Thân `GET /fg-options` | Ô chọn sản phẩm của Lịch sử mua hàng (hai giao diện) | Tách thành `list_bom_products(db) -> list[tuple[str, str]]` (rẽ nhánh); đường trả đúng `{items: [{code, name}]}` |

Hợp đồng ra ngoài **chỉ thêm trường**: mỗi phần tử `parts` thêm `factor` (chuỗi số, luôn có, `"1"` khi đọc bảng cũ). `legal_name` của `product_row`
và cột Excel *Tên pháp lý* lấy cột chữ `tab_product.legal_name` (C2), không nối `tab_legal_name`.

## 4. `cost_service` và cảnh báo

| Đổi | Quy tắc |
|---|---|
| Hệ số | Mỗi phần nhân `getattr(bom, "factors", {}).get(vai, 1)` trước khi cộng; vai 4, 5 vẫn chia `carton_qty`; chai cũng nhân |
| Vai do bên khác lo (`outsourced_roles`, C1) | Cộng **0** (không `None`), kể cả vai 1: chai do khách lo **không** làm chi phí rỗng, **không** báo cảnh báo 1 hay 2; thêm cảnh báo 9 cho vai đó |
| Đơn vị không đổi được (`unconvertible_roles`, C4) | Chi phí cả mã rỗng (`None`), xu hướng *không có giá*; cảnh báo 10 cho vai đó; không báo cảnh báo 1 trùng cho vai 1 |
| Vai nhiều dòng (`multi_line_roles`) | Cảnh báo 8 |
| Mã mà mọi vai do bên khác lo | Không tới đây (không vào cụm, phase 01 mục 4) |

Ba mã mới ở `core/packaging_price_codes.CostWarning` (6, 7 đã bỏ, cấm tái dùng): `MULTI_LINE_ROLE = 8` *Vai có nhiều dòng, đang tính dòng đầu*;
`OUTSOURCED_ROLE = 9` *Do khách hoặc nơi gia công lo, không tính tiền*; `UNIT_NOT_CONVERTIBLE = 10` *Không đổi được đơn vị, chưa tính được chi phí*.
Chạy `backend/scripts/gen_status_ts.py` (v2 tự có nhãn; mã lạ v2 hiện *Mã n*); v1 viết tay ba nhãn ở `frontend/src/utils/packaging-price.ts`.

## 5. Giao diện

| Chỗ | Đổi |
|---|---|
| Đường mới `GET /api/packaging-cost/bom-source` | `{shared: bool, uncovered: int}`; gác `require_any` `read` trên sáu khóa của cụm (như `fg-options`); `uncovered` chỉ tính khi `shared` (một truy vấn mỗi bảng, so `fg_key` ở Python); docstring tiếng Việt; dòng `api.md` của thu-mua bằng script dựng bảng |
| Màn Định mức bao bì cũ, khi `shared` | Thông báo *Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá.* |
| Năm màn tính, khi `shared` và `uncovered > 0` | Thông báo *N mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính* (năm màn là trang riêng của cụm, không qua `shared/crud`) |
| Nhãn nguồn dữ liệu trên năm màn khi mọi thứ bình thường | Không làm (YAGNI) |

**v2, màn cũ** (N-11 của điều phối): `shared/crud/types.ts` chỉ có `renderToolbarExtra` (đang gắn nút nhập Excel), chưa có chỗ dải báo đầu bảng, và
`shared/crud` đang do agent CR-824 giữ. P8 **không sửa `shared/crud`**: nhúng thông báo ngắn vào `renderToolbarExtra` của `packaging-bom-crud.tsx`
(chữ nhỏ màu cảnh báo cạnh nút nhập). Dải báo đầu trang đầy đủ là nợ, làm khi CR-824 trả `shared/crud`. **v1**: gắn ở cấu hình `packaging-cruds.tsx`
(Q10). Hook đọc `bom-source` dùng `staleTime` tối đa 30 giây để tắt công tắc thì thông báo biến mất trong một phút.

## 6. Quyền

| Câu | Quyết | Lý do |
|---|---|---|
| Đường của cụm có cần `bom.read` khi đọc bảng chung? | **Quyết định chính sách, chủ dự án duyệt** (plan Q6). Đề xuất: không cần; giữ khóa từng màn của bao-CR-792 và khóa nguyên liệu bao-CR-800 | `bom.read` mặc định chỉ admin. Giải pháp không cần quyền mới: chỉ đọc vai 1 đến 5 (điều kiện ở WHERE, có bài canh), không đọc dòng khác, không bản nháp, không nơi làm, không ghi `formula_view`. Cùng loại thông tin màn Định mức bao bì cũ đang cho người có `packaging_bom.read` xem |
| Tên pháp lý (C2) | Chỉ cột chữ `tab_product.legal_name`; **không** nối `tab_legal_name` | `legal_name.read` mặc định chỉ admin, gác miền pháp lý. Cột chữ là bản chép đã trả qua API sản phẩm cho mọi `product.read`, nên Giá NVL không mở rộng quyền. Nếu chủ dự án coi cột chữ cũng nhạy cảm thì đó là việc của P3, không phải P8 |
| Dấu *xem công thức* (`formula_view`) | Không ghi | `FORMULA_ROLES` = vai 9, 10; không bao giờ đọc |
| Bài canh P6, CR-821 | Không đỏ nếu không import `pick_boms` / `select_bom` vào `packaging_cost/` (chỉ `pick_sql`) | Báo cáo rà mục 3 gợi ý 5 |
| Người chỉ có khóa Giá NVL | Thấy mã bao bì và chi phí như hôm nay; không mở được trang bản định mức | Tách quyền như CR-792 |
| `SCOPE_FIELDS`, `ENTITIES` | Không đổi (đường mới dùng khóa sẵn có), bài B07 44/44 không đỏ | |
| Script đối chiếu | Tài khoản máy chủ, không có đường API; nếu về sau mở API thì gác **cả** `bom.read` và `packaging_bom.read` | |

## 7. Hiệu năng và bộ nhớ đệm

- **Số truy vấn cố định**: mỗi hàm một truy vấn ở cả hai vị trí; bài đếm truy vấn so hai vị trí (T-06).
- **Lọc đẩy vào trong** (N-1): `fg_codes` lọc trong `chosen_internal_boms` trước `ROW_NUMBER`; `uses_codes` đổi sang id và lọc theo `component_id`
  bằng chỉ mục `ix_tab_bom_line_component` sẵn có (N-2). **Không migration, không chỉ mục mới.**
- **Ngưỡng** (bản sao dev sau P7b, so cùng đường khi tắt): `load_bom_rows` toàn bộ dưới 3 lần thời gian cũ và dưới 100 ms; Lịch sử mua hàng chế độ
  sản phẩm, mọi sản phẩm, trang 1 dưới 0,5 s (CR-784 đo 0,24 s); Bảng giá VTBB không chậm hơn 20%; Tác động giá chọn 200 mã dưới 0,5 s.
- Rủi ro lớn nhất: vũ trụ mã tăng (khoảng 1.000 lên khoảng 4.547) làm số cặp *lần mua × sản phẩm* tăng; đường đó đã gom bằng `pair_counts`. **Đo
  trên bản sao dev sau P7b trước khi bật.**
- Bộ nhớ đệm: **không thêm** (ngoài ô nhớ một lượt gọi của công tắc). `cost_service` không có cache theo `BomRow` (bản 0.1 ghi sai, đã bỏ). Ô chọn
  `fg-options` vài nghìn dòng không phân trang: chấp nhận, đo kích thước ở T-07.

## 8. Tệp liên quan

| Loại | Tệp |
|---|---|
| Tạo | `backend/app/modules/packaging_cost/bom_source_switch.py` |
| Sửa | `packaging_cost/bom_parts_service.py`, `packaging_cost/history_product_pairs.py`, `packaging_cost/history_service.py` (truyền `db`), `packaging_cost/history_controller.py` (`fg-options`, `bom-source`), `packaging_cost/cost_service.py`, `packaging_cost/impact_service.py` (`factor` trong `parts`), `assistant/tools/packaging_cost_tool.py` (truyền `db`), `core/packaging_price_codes.py`, `core/config.py`, `core/app_settings.py`, `core/request_context.py` (ô nhớ một lượt gọi), `modules/setting/service.py` (mục cấu hình, chặn bật), `frontend-v2/src/shared/constants/statuses.ts` (sinh máy), `frontend-v2/src/modules/procurement/` (hook `bom-source`, `packaging-bom-crud.tsx`, thông báo năm màn), `frontend/src/utils/packaging-price.ts`, `frontend/src/config/packaging-cruds.tsx`, thông báo năm màn v1 |
| Không đụng | `bom/controller.py`, `bom/serializer.py`, `legal_name/`, `frontend-v2/src/shared/crud`, `frontend-v2/src/modules/production` |

## 9. Các bước

1. Công tắc: config, registry, mục cấu hình, `bom_source_switch` đọc một lần mỗi lượt gọi, chặn bật.
2. Rẽ nhánh sáu hàm; `fg-options` qua `list_bom_products`; truyền `db` ở `history_service`, công cụ trợ lý.
3. `cost_service` (hệ số, bên khác lo kể cả chai, đơn vị, ba cảnh báo); `gen_status_ts.py`.
4. `bom-source`; thông báo hai giao diện; `api.md`.
5. Cổng: `ruff`; bài phase 03 ở hai vị trí; `npm run typecheck`, `npm run lint`, `npx vitest run src/modules/procurement`.

## 10. Việc cần làm

- [ ] Công tắc, đọc một lần mỗi lượt gọi, chặn bật khi `uncovered > 0`
- [ ] Rẽ nhánh sáu hàm (`db=None` ở cuối cho ba hàm)
- [ ] `cost_service`: hệ số, bên khác lo, đơn vị, cảnh báo 8, 9, 10
- [ ] Đường `bom-source` + docstring + `api.md`
- [ ] Thông báo v2 (`renderToolbarExtra`, năm màn), v1
- [ ] Cổng kiểm backend, frontend

## 11. Xong khi

Công tắc tắt: 13 tệp bài cũ xanh không sửa số mong đợi. Công tắc bật trên bộ song sinh: cùng số trừ các khác nghĩa đã ghi (đầu phiếu rỗng). Lưu
cấu hình bật bị chặn khi `uncovered > 0`.

## 12. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Giá sai khi đọc nguồn mới (hệ số, chọn bản, chọn dòng) | Vừa × Cao | Chạy bóng so từng sản phẩm; bật dev trước; lùi bằng tắt công tắc |
| Chai do khách lo làm mất chi phí cả mã | Đã xử lý (C1) | Cộng 0 + cảnh báo 9; T-05 |
| Người sửa màn cũ sau khi bật, tưởng có tác dụng | Cao × Vừa | Thông báo; `uncovered` trên năm màn; bước 5 khóa màn |
| Trộn nguồn trong một phản hồi | Đã xử lý | Đọc một lần mỗi lượt gọi; T-10 |
| Ô nhớ trong `request_context` đụng việc khác | Thấp × Thấp | Một khóa riêng, chỉ `bom_source_switch` đọc / ghi |

## 13. Kế hoạch lùi

Tắt công tắc (luôn được phép): trong 30 giây mọi tiến trình đọc lại bảng cũ, thông báo biến mất trong một phút. P8 không ghi bảng dữ liệu nào nên
lùi không mất gì. Lùi mã: revert commit P8; dòng `tab_setting` còn lại vô hại.
