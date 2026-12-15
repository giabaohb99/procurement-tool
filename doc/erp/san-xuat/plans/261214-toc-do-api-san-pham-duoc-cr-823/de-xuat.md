# Đề xuất tăng tốc API, lọc, bộ nhớ đệm phần Sản phẩm (duoc-CR-823)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | duoc | Nháp, chờ duyệt; chưa sửa mã, chưa migration | duoc-CR-823 |

Căn cứ: [`bao-cao-do.md`](bao-cao-do.md). Mọi con số "trước" lấy từ báo cáo đó (60.000 mã, MySQL 2 CPU). Cột *Thử* ghi kết quả thử tạm trên DB tạm (CREATE INDEX hoặc SQL viết lại, đã gỡ). Cột *Ước* là suy ra, CHƯA đo.

## Thứ tự ưu tiên

| # | Việc | Loại | Công | Thu được | Rủi ro |
|---|---|---|---|---|---|
| 1 | Mở bộ lọc còn thiếu của `GET /api/products` và sửa ba lỗi lọc | Chức năng, truy vấn | nhỏ | Lọc theo thương hiệu, nhóm, trạng thái: 0,1 đến 2 ms (đã có chỉ mục) | thấp |
| 2 | Tìm chữ: một LIKE trên `search_text`, đường tắt đầu mã, ô chọn bỏ câu đếm | Truy vấn | nhỏ | Tìm hiếm 56+36 xuống 45+21 ms; ô chọn bỏ 17 đến 38 ms đếm | thấp |
| 3 | Bớt ghi trên đường đọc: gộp / bất đồng bộ `tab_request_log` GET, xem lại ghi `formula_view` | Truy vấn, hạ tầng | vừa | `COMMIT` 22% thời gian câu chậm khi đồng thời | vừa (nhật ký là yêu cầu bao-CR-312) |
| 4 | Xếp theo cột chữ: nối hoãn | Truy vấn | nhỏ | 84 xuống 47 ms (tên, đơn vị), 63 xuống 32 ms (mã HH) | thấp |
| 5 | Bộ nhớ đệm đếm tổng và danh mục | Bộ nhớ đệm | vừa | bỏ 20 đến 38 ms đếm lặp; danh mục ~5 đến 24 ms | vừa (vô hiệu) |
| 6 | Giao diện: ô chọn không cần tổng, `staleTime` danh mục | Giao diện | nhỏ | ít lượt gọi | thấp |
| 7 | Phân trang bắt buộc cho xuất CSV, giới hạn `page_size` | Truy vấn | nhỏ | tránh 0,8 đến 1,7 s | thấp |
| 8 | Chỉ mục thiếu (ít, chọn lọc) | Chỉ mục | nhỏ | xem mục 1 | thấp |
| 9 | Theo dõi: cặp mã mặc định, `formula-view-stats` | Theo dõi | - | chỉ khi vượt ngưỡng | - |

Chưa nên làm: FULLTEXT cho mã (mục 2.4), Redis cho danh sách mã (mục 3.4), ảo hóa bảng.

## 1. Chỉ mục thiếu (kèm thử tạm)

Kết luận: gần như không thiếu. Mọi cột lọc hiện có đều dùng chỉ mục (`bao-cao-do.md` mục 5.3). Chỉ có:

1. `tab_product (legal_status, id)`: lọc `legal_status` hiện KHÔNG có chỉ mục. Thử tạm trên 60.000 mã: COUNT 11,4 xuống 1,7 ms, trang 1,1 xuống 1,1 ms. Lợi nhỏ; chỉ thêm khi mở bộ lọc `legal_status` (mục 2.1) và số mã vượt ~100.000. Cột ba giá trị nên chỉ mục chọn lọc kém; chỉ có ích cho đếm.
2. KHÔNG thêm chỉ mục cho sắp xếp theo cột chữ: `ORDER BY CASE ... TRIM(col)` không dùng được chỉ mục thường; chỉ mục hàm trên `CASE` buộc câu SQL khớp từng chữ và phình dung lượng (`tab_product` đã 18,6 MB chỉ mục).
3. KHÔNG thêm FULLTEXT: thử ngram trên `search_text` chậm hơn LIKE với từ hiếm (77 ms so với 56 ms), dựng 2,8 s, dính bẫy từ dừng (phải `innodb_ft_enable_stopword = 0` ở mọi lần dựng lại).
4. `tab_formula_view_session`: không thêm chỉ mục; vấn đề là truy vấn (mục 2.6).
5. Theo luật "index gom 1 migration": nếu duyệt mục 1.1 thì gộp vào MỘT migration cùng các chỉ mục của đợt, kèm test canh chỉ mục (`EXPECTED_INDEXES` như P4), không đưa vào ở bước này.

## 2. Viết lại truy vấn

### 2.1 Mở bộ lọc (ưu tiên 1)
Đưa vào `FILTERABLE` hoặc tham số riêng ở `product/controller.py`: `brand_id`, `item_group_id`, `biz_status`, `design_status`, `legal_status`, `legal_name_id`, `stock_unit_id`. `apply_filters` đã xử lý `*_id` và cột số bằng so khớp chính xác, nên chỉ cần thêm tên vào danh sách. Thêm bài canh "mọi tham số lọc được khai đều làm đổi `total`" (hôm nay thiếu: gửi `brand_id=1` vẫn trả 30.000, không báo gì).
Sửa kèm: `item_role=1,2` (cả hai vế đã chấp nhận ở `validate_item_role_params`) phải cho kết quả như `item_roles=1,2`, hoặc báo 422; `item_group` LIKE chữ khớp nhầm ("Nhóm 3" kéo "Nhóm 30 đến 39") nên giao diện chuyển sang `item_group_id`.
Thử: các câu tương đương 0,1 đến 2 ms ở 60.000 mã. Kèm test đếm câu SQL: số câu giữ 3.

### 2.2 Tìm chữ (ưu tiên 2)
- Thay năm điều kiện `OR` của `build_search_condition` bằng MỘT điều kiện `search_text` (đã chứa mã, tên, tên hóa đơn, mã HH, tên HH; collation `utf8mb4_unicode_ci` đã bỏ qua dấu và hoa thường). Thử: hiếm 56 xuống 45 ms (trang), 36 xuống 21 ms (đếm); phổ biến câu đếm 38 xuống 18 ms. ĐIỀU KIỆN: kiểm `search_text` đã dựng đủ cho mọi mã (câu hỏi 2 của báo cáo); mã chưa có `search_text` phải backfill trước khi bỏ bốn LIKE cũ.
- Đường tắt: chuỗi không có khoảng trắng, chỉ chữ số và chữ cái, dài từ 4 ký tự: thử `code LIKE 'xxx%'` trước (0,7 ms, dùng `uq` của `code`); có kết quả thì trả luôn, không có thì rơi về tìm giữa chuỗi. Giữ hành vi tìm giữa chuỗi cho người gõ tên.
- Ô chọn (`page_size=30`): thêm tham số `with_total=false` (mặc định true) để bỏ câu đếm; ô chọn không dùng `total`. Bỏ 17 đến 38 ms mỗi lần gõ.

### 2.3 Sắp xếp theo cột chữ (ưu tiên 4)
Nối hoãn trong `product/service.list_products`: truy vấn trong chọn `id` đã sắp xếp, `LIMIT/OFFSET`; truy vấn ngoài nối lại để lấy dòng rộng. Thử: tên 84 xuống 47 ms, đơn vị 84 xuống 48 ms, mã HH 63 xuống 32 ms ở 60.000 mã (một nửa). Cùng kết quả, cùng khóa phụ `id`. Không đổi luật blank-last.
Ước: ở 120.000 mã vẫn ~100 ms. Chưa cần chỉ mục hàm.

### 2.4 Trang đầu khi lọc `item_role` (ghi nhận)
`item_role = ? ORDER BY id DESC LIMIT offset` ở trang sâu đọc ~16.000 dòng qua chỉ mục `role_active_code` rồi sắp xếp theo `id` (203 ms mỗi lần dưới tải). Xử lý bằng nối hoãn (mục 2.3) hoặc chỉ mục `(item_role, id)`; ưu tiên nối hoãn trước, đo lại.

### 2.5 Danh sách cặp mã nhà cung cấp (theo dõi)
Mặc định `supplier.code, supplier_item_code` nối 3 bảng rồi filesort: 20.000 cặp p95 303 ms. Chỉ mục không cứu được (xem báo cáo mục 3.3, thử bỏ CASE, bỏ `id`, `STRAIGHT_JOIN`: 48 xuống 34 đến 40 ms). Lựa chọn khi cần: đổi thứ tự mặc định thành `psc.id DESC` (không nối để xếp, chạy theo khóa chính, ~vài ms) và giữ xếp theo mã nhà cung cấp là lựa chọn của người bấm tiêu đề. Cần chủ dự án xác nhận (đổi hành vi hiển thị). Với vài nghìn cặp thật thì bỏ qua.

### 2.6 `formula-view-stats` (theo dõi)
Truy vấn `nxt` (hàm cửa sổ `LEAD` theo người) và câu con `DISTINCT user_id` đều quét toàn bộ phiên trong kỳ. Chỉ người duyệt gọi; chạy 68 ms ở 30.000 phiên. Nếu số phiên vượt ~200.000: bộ nhớ đệm 60 giây theo `(bom_id, days, người xem)` (mục 3.3), hoặc tính trước theo đêm. Chưa làm.

### 2.7 Xuất CSV và `page_size` lớn (ưu tiên 7)
`/api/products/export/csv` đọc hết `.all()` vào bộ nhớ: 777 ms (30.000), 1,5 đến 1,7 s (60.000) tuyến tính. Chuyển sang `yield_per` (luồng) hoặc trần 5.000 dòng như xuất tên pháp lý (đã có luật "quá thì 400"). `page_size` trần 5.000 của `pagination()` cho P12: 438 ms vì tuần tự hóa Pydantic của 5.000 dòng (DB chỉ 66 ms); không có chỗ gọi như thế ở giao diện sản phẩm (ô chọn dùng 30). Hạ trần riêng cho `/api/products` xuống 200 (đủ cho mọi màn) nếu `grep` các chỗ gọi xác nhận.

### 2.8 Bớt ghi trên đường đọc (ưu tiên 3)
Bằng chứng: dưới 20 luồng, `COMMIT` tốn 28,6 s trong 127 s thời gian câu chậm (239 lần, trung bình 120 ms). Hai nguồn ghi mỗi lượt GET: `tab_request_log` (mọi GET, trừ `SKIP_GET_PREFIXES`) và `formula_view` của thẻ, chi tiết bản, bung lượng (SAVEPOINT + insert, chống lặp 10 phút).
- Thêm các đường danh sách thuần tìm / lọc / ô chọn của phần Sản phẩm (`/api/products`, `/api/boms` danh sách, `/api/product-supplier-codes` danh sách, `/api/processors/options`) vào `SKIP_GET_PREFIXES` hoặc ghi mẫu; GIỮ ghi cho đường xem công thức (dấu truy vết theo yêu cầu bao-CR-312, duoc-CR-816).
- Hoặc gom: đẩy dòng nhật ký vào hàng đợi trong bộ nhớ, ghi theo lô mỗi giây (rủi ro mất dòng khi tiến trình chết: cần chủ dự án chấp nhận).
- Nên đo lại với đĩa của VPS trước khi quyết: `COMMIT` 120 ms phản ánh fsync Docker Mac; trên đĩa thật có thể nhỏ hơn nhiều.

## 3. Bộ nhớ đệm

Nguyên tắc: cache KHÔNG được lộ dữ liệu giữa người khác quyền, và KHÔNG được để dữ liệu sau ghi sai quá ngưỡng đã định.

### 3.1 Nên cache (an toàn, dùng chung mọi người)
| Thứ | Vì sao an toàn | Khóa | Vô hiệu | Hiệu quả |
|---|---|---|---|---|
| Danh mục: đơn vị, thương hiệu hàng hóa (`/api/product-brands`), nhóm hàng, danh mục tính chất và lựa chọn (`/api/attributes`, 395 lựa chọn đo được) | Dữ liệu danh mục `PUBLIC` ở phạm vi (đã khai ở `SCOPE_FIELDS`), ít đổi | tên đường + tham số, theo phiên bản bảng | Sau mọi ghi vào bảng đó (tăng số phiên bản trong Redis); TTL 5 phút làm lưới | 5 đến 14 ms mỗi lượt; giảm tải DB nhẹ |
| Danh sách nhà cung cấp 1.000 dòng (D03, 24 ms) | giữ nguyên quyền `supplier.read` trong khóa | như trên + khóa quyền | sau ghi nhà cung cấp | 24 ms |
| `read_legal_warn_days()` | cấu hình hệ thống | - | khi sửa cấu hình | đã gọi một lần mỗi lượt |
| `get_perm_profile` | đã có 60 giây | theo người dùng | `perm_cache_clear` | đã có |

Cache phía trình duyệt đã có: danh mục `staleTime` 5 phút (`useCrudOptions`). Ưu tiên giữ ở trình duyệt; cache máy chủ cho danh mục chỉ thêm khi đo thấy DB là nút nghẽn.

### 3.2 Số đếm tổng (cân nhắc, ưu tiên 5)
Câu đếm là 20 đến 38 ms trong tìm chữ ở 60.000 mã và lặp lại ở mỗi lần đổi trang. Giữ `total` của MỘT bộ lọc trong bộ nhớ tiến trình 30 giây, khóa `(người dùng, tham số lọc đã chuẩn hóa, không có page, không có sort)`. Theo người dùng vì phạm vi `PUBLIC` hôm nay chưa lọc, nhưng đã có `apply_scope` ở các đường định mức, cặp mã; khóa theo người dùng giữ an toàn nếu phạm vi đổi sau này. Lệch tối đa TTL sau thêm / xóa mã (chấp nhận, như `customs/read_cache.py`). Bằng chứng giá trị còn nhỏ ở quy mô này: chỉ làm sau mục 2.2.

### 3.3 KHÔNG cache
- Mọi thứ phụ thuộc quyền xem công thức: thẻ sản phẩm (`bom.read`, `legal_name.read`), chi tiết bản, bung lượng, `where-used`, lịch sử (che giá trị theo người xem), `formula-view-stats`, `allowed_processors`. Lý do: gỡ quyền phải có hiệu lực ngay (luật cũ ở `report_cache.py` loại `payroll-fund`); và các đường này GHI dấu *xem công thức* nên HIT sẽ nuốt dòng nhật ký.
- Đường có phạm vi theo người (`/api/boms`, cặp mã, tên pháp lý): chỉ cache theo `(người dùng, tham số)` ở trình duyệt (TanStack Query, đã có), không dùng cache chung máy chủ.
- Danh sách mã theo trang: không cache máy chủ (nhiều biến thể tham số, tỷ lệ HIT thấp; DB trả < 60 ms).

### 3.4 Công cụ
Redis có sẵn trong compose (`REDIS_URL`) nhưng không chạy ở dev này; `report_cache.py` (khóa theo `sha256(token)`, mở khi Redis chết) và `customs/read_cache.py` (khóa có phiên bản) là hai mẫu có sẵn. Nếu làm 3.1 thì dùng mẫu `customs/read_cache.py` (khóa phiên bản, mở khi Redis chết, TTL làm lưới). Cache trong tiến trình (như `_PERM_CACHE`) chỉ cho dữ liệu nhỏ vì prod có 2 tiến trình (`--workers 2`), mỗi tiến trình một bản.

## 4. Giao diện (`frontend-v2`)

Hiện có và tốt (giữ): `keepPreviousData`, debounce 350 ms, `usePageResetOnFilterChange`, phân trang máy chủ (trần 100 dòng), tab Radix chỉ dựng tab đang mở, `staleTime` 5 phút cho định mức.

| # | Đề xuất | Chỗ sửa | Lý do |
|---|---|---|---|
| G1 | Ô chọn mã gửi `with_total=false` | `purchase-request-support-api.ts`, `stock-catalog-api.ts`, `inventory-catalog-api.ts` | bỏ câu đếm (mục 2.2) |
| G2 | Lọc nhóm hàng gửi `item_group_id` thay cho chữ | `product-crud.tsx` (`source` của bộ lọc nhóm) | LIKE khớp nhầm (báo cáo 3.1) |
| G3 | Thêm bộ lọc thương hiệu, trạng thái sử dụng / thiết kế / pháp lý vào `filterConfig` | `product-crud.tsx` | sau mục 2.1 |
| G4 | `staleTime` 60 giây cho danh sách mã và danh sách cặp mã (hiện 30 giây mặc định); giữ làm mới sau ghi bằng `invalidateProductData` | `use-crud.ts` (tham số tùy chọn theo cấu hình), `use-product-supplier-codes.ts` | ít lượt gọi lại khi quay lại tab |
| G5 | `staleTime` 5 phút cho tab Lịch sử khi người xem không ghi; `useProductHistory` hiện mặc định 30 giây | `use-product-history.ts` | lịch sử đổi chậm, đã tự làm mới khi ghi |
| G6 | Prefetch bản định mức mặc định khi mở tab Định mức thay vì đợi danh sách bản | `use-boms.ts` | bớt một vòng chờ nối tiếp (hiện 2 lượt nối tiếp) |
| G7 | Hủy lời gọi cũ khi gõ tiếp: TanStack Query tự hủy khi khóa đổi; kiểm `signal` được truyền xuống `apiGet` | `core/api` | tránh dồn tải tìm chữ |
| G8 | Không cần ảo hóa bảng khi trần 100 dòng; chỉ bàn lại nếu mở trang 200 dòng | - | chưa đo trình duyệt |

## 5. Ngưỡng theo dõi (tự báo khi vượt)

Thêm vào đợt kiểm định kỳ: chạy lại `kiem_toc_do_san_pham_cr823.py` khi số mã vượt 60.000, số cặp mã vượt 15.000, số phiên xem công thức vượt 200.000. Ngưỡng báo: p95 danh sách / lọc / tìm > 300 ms, thẻ / chi tiết > 100 ms, số câu SQL đổi theo cỡ trang, `COMMIT` trung bình > 50 ms dưới 20 luồng.

## 6. Nghiệm thu khi làm

Bài kiểm đếm câu SQL theo cỡ trang (như P4); bài canh "mọi tham số lọc khai ra đều đổi `total`" cho `/api/products`; đo lại bằng đúng tập script `kiem_toc_do_san_pham_cr823*.py` trên DB tạm cùng quy mô và so với cột 60k của báo cáo; mục tiêu sau sửa: sắp xếp cột p95 < 100 ms và tìm p95 < 60 ms ở 60.000 mã, 20 luồng p95 < 1 s (hôm nay 1,4 đến 2,5 s).

## Điểm tự quyết và câu hỏi chờ chốt

1. (tự quyết) Không đề xuất FULLTEXT và Redis cho danh sách mã: số đo không ủng hộ.
2. Đổi thứ tự mặc định danh sách cặp mã (mục 2.5) có cần không?
3. Chấp nhận ghi nhật ký GET theo lô, hoặc bỏ ghi GET cho đường danh sách Sản phẩm (mục 2.8)?
4. Cấu hình MySQL prod thật để đo lại phần đồng thời.
5. `search_text` đã backfill đủ cho mọi mã chưa (điều kiện của mục 2.2)?
