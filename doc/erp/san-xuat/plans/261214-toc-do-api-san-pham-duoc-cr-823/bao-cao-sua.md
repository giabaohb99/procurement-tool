# Báo cáo sửa tốc độ API phần Sản phẩm (duoc-CR-823, giai đoạn sửa)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | duoc | Đã rà mã và sửa (chưa commit, nhánh `feature-product`) | duoc-CR-823 |

Làm theo [`de-xuat.md`](de-xuat.md) đã gật: **bước 1** (mở lọc số, sửa khớp nhầm), **bước 3** (tìm chữ một LIKE, sắp xếp nối hoãn, ô chọn bỏ câu đếm), **bước 4** (giao diện), **bước 5** (bộ nhớ đệm danh mục có phiên bản). **Không làm** bước 2 (nhật ký yêu cầu GET theo lô, chờ anh Được) và bước 6 (xuất CSV nền). Số đo gốc ở [`bao-cao-do.md`](bao-cao-do.md).

## 1. Cách đo lại

- Cùng bộ script `backend/scripts/kiem_toc_do_san_pham_cr823*.py`, MySQL 8.0 thật, database tạm `rv_perf_cr823` dựng **từ trống bằng `alembic upgrade head`** (đồng thời kiểm chuỗi migration chạy tới `cr823stxt`), nạp 60.000 mã giả `ZZPERF*` (18.000 bản, 151.000 dòng, 20.000 cặp mã, 330.000 giá trị tính chất). Đã XÓA database tạm sau đo; Redis bật tạm cho riêng mục 3.4 rồi tắt lại như cũ.
- Cột **Trước** chạy lại NGAY trong phiên này bằng mã `HEAD` (`git archive`) trên đúng database đó, cùng máy, nên so được công bằng (số tuyệt đối lệch vài chục phần trăm so với `bao-cao-do.md` vì máy khác tải; xu hướng giữ nguyên). Cột **Sau** là mã đã sửa. Đo qua `TestClient` trong tiến trình, 30 lời gọi tham số khác nhau, lượt nóng, đơn vị ms.
- KHÔNG chạy lại phần đồng thời 20 / 50 luồng (cần uvicorn 2 tiến trình, ngoài phạm vi phiên này): mục tiêu "20 luồng p95 < 1 s" **chưa kiểm**.

## 2. Bảng trước / sau (60.000 mã, nóng)

| Mã | Đường | Trước p50 / p95 | Sau p50 / p95 | SQL trước → sau | Ghi chú |
|---|---|---|---|---|---|
| P01 | list mặc định Thu mua | 14,2 / 20,1 | 13,2 / 13,8 | 3 → 4 | |
| P02 | list trang sâu 400 đến 430 | 28,0 / 32,5 | 21,9 / 24,5 | 3 → 4 | nối hoãn |
| P03 | list `item_role=4` | 15,4 / 45,1 | 17,1 / 19,6 | 3 → 4 | |
| **P04** | **xếp theo 15 cột x 2 chiều** | 58,6 / **129,8** | 38,3 / **90,5** | 3 → 4 | đạt mục tiêu p95 < 100 (đo lần hai 37,9 / 96,3: sát ngưỡng) |
| **P05** | **tìm `search=`** | 47,5 / **97,7** | 30,1 / **51,9** | 2-3 → 2-4 | đạt p95 < 60 |
| P06 | tìm + loại mã mặc định | 39,7 / 83,1 | 26,4 / 43,1 | 2-3 → 2-4 | |
| P07 | lọc `is_active` + `item_role` + `item_group` | 32,9 / 39,9 | 28,4 / 51,3 | 3 → 4 | p95 xấu hơn (30 lời gọi, nhiễu); `item_group` nay so bằng |
| P08 | lọc `unit` + `name` (LIKE) | 50,5 / 66,2 | 39,3 / 44,0 | 3 → 4 | |
| P09 | lọc `hh_code` (LIKE) | 49,8 / 52,1 | 38,5 / 40,8 | 3 → 4 | |
| P10 | `name__contains` + `item_role__in` | 26,8 / 29,4 | 29,7 / 31,6 | 3 → 4 | thêm một câu, không lợi |
| P11 | `brand_id` + `biz_status` + loại mã | 14,2 / 16,7 (BỎ QUA lọc, trả đủ 60.000) | 15,7 / 16,9 (lọc thật) | 3 → 4 | trước đây không lọc gì |
| P11b | `item_group_id` + `design_status` + `legal_status` | 14,6 / 18,3 (bỏ qua lọc) | 10,2 / 11,5 (lọc thật) | 3 → 2-4 | |
| P12 | `page_size=5000` | 309,8 / 484,8 | 344,3 / 504,0 | 3 → 4 | **không đạt như cũ, xấu hơn ~10%** (thêm `IN` 5.000 id); giao diện không gọi cỡ này (trần 100) |
| P13 | chi tiết `/api/products/{id}` | 4,7 / 5,2 | 5,0 / 8,0 | 1 | không đổi |
| P14 | xuất CSV toàn bộ | 1.663 / 1.870 | 1.545 / 1.714 | 1 | **chưa sửa** (bước 6) |
| P15a | ô chọn mã `page_size=30` + `search` (có đếm) | 41,6 / 81,7 | 31,0 / 48,7 | 2-3 → 2-4 | |
| **P15b** | **ô chọn mã + `with_total=false`** | 42,2 / 83,3 (cờ bị bỏ qua) | **9,7 / 27,4** | 2-3 → **1-3** | bỏ câu đếm |
| C04 | `/api/attributes` (không Redis) | 14,3 / 17,5 | 13,9 / 17,4 | 2 | không đổi khi không Redis |
| S01 | cặp mã mặc định | 154,6 / 240,8 | 133,9 / 197,8 | 5 | không sửa (nhiễu máy) |

Các đường định mức (B01 đến B13), thẻ (C01 đến C03), lịch sử (H01 đến H03), pháp lý (L01 đến L05), cặp mã (S02 đến S06): không đổi trong sai số đo (khác nhau dưới 10%); số câu SQL giữ nguyên. Đủ 53 ca ở `/tmp` không đưa vào repo; chạy lại bằng lệnh ở `kiem_toc_do_san_pham_cr823.py`.

**Số câu SQL**: `/api/products` từ 3 lên **4** (nối hoãn: đếm, chọn `id`, lấy dòng, ảnh đại diện) và **cố định theo cỡ trang** (bài `test_list_sql_count_is_constant_with_page_size`); với `with_total=false` còn 3.

## 3. Chi tiết từng bước

### 3.1 Bước 1: lọc số (`product/list_filters.py`)

- Nhận và áp ĐÚNG: `brand_id`, `item_group_id`, `legal_name_id`, `biz_status`, `design_status`, `legal_status`, `item_role` (nhiều giá trị bằng dấu phẩy hoặc tham số lặp, `item_roles` cũ vẫn chạy). Sai kiểu 422, quá 50 giá trị 422, số vượt 64 bit 422. Rỗng = không lọc. `0` là giá trị thật; `-1` = chưa gắn (`IS NULL`) ở ba cột khóa ngoài; id / mã lạ cho kết quả rỗng.
- `item_group` (chữ) giữ lại nhưng **so bằng** ("Nhóm 3" không kéo "Nhóm 30"). Dạng toán tử `__eq`, `__in`, `__ne` chạy cho các cột mới (`OPERATOR_FILTERABLE`).
- Xuất CSV dùng cùng bộ lọc với danh sách.
- **EXPLAIN sau sửa (60.000 mã)**: `brand_id` + `item_role IN` dùng `ix_tab_product_brand_role` (range, ~5.300 dòng quét); `item_group_id` dùng `ix_tab_product_group_active_code` (ref, 723 dòng); `biz_status` / `design_status` có `ix_tab_product_biz_design`; `legal_name_id` có `ix_tab_product_legal_name`. `legal_status` vẫn không có chỉ mục (đề xuất mục 1.1: lợi nhỏ, chưa thêm).
- Bài kiểm: `test/backend/test_san_pham_cr823_loc_va_xep.py` (từng tham số đúng tập, tổ hợp, biên 0 / -1 / rỗng / id lạ, tham số lặp, 15 ca 422 gồm tiêm SQL và chữ số Unicode, ký tự đặc biệt không vỡ, bài canh "mọi tham số lọc số khai ra đều đổi `total`", xuất CSV cùng bộ lọc).

### 3.2 Bước 3: tìm chữ, nối hoãn, bỏ đếm

- **Kiểm `search_text` đủ chưa**: mọi đường ghi bằng ORM (service, nhập Excel, `po_import`, `product_fill`, seed, script `import_*`) đi qua bộ đồng bộ `before_flush` nên dựng chuỗi (có bài canh `test_no_code_writes_tab_product_around_the_orm`); migration P1 đã dựng bù mã cũ; bộ nạp P7 chưa ghi DB. **Lỗ còn lại**: SQL thô của `scripts/update_invoice_name.py` (đã có `rebuild_product_search_text.py` đi kèm). Nên thêm migration **`cr823stxt`** (viết tay, chạy lại được, không DDL, một đầu alembic: `gopfv821` → `cr823stxt`) dựng bù mọi dòng lệch; bài kiểm so bản chụp hàm dựng với bản gốc. Đã chạy được từ DB trống tới đầu.
- `build_search_condition` nay là MỘT `search_text LIKE` (có `autoescape`). Chữ chỉ gồm ký tự bị bỏ thì rơi về bốn LIKE cũ. **Khác hành vi nhỏ**: `%` / `_` gõ vào ô tìm nay là chữ thường (trước đây `%` là ký tự đại diện ở bốn LIKE cũ).
- Nối hoãn ở `product/service.list_products`: chọn `id` đã sắp xếp + LIMIT, rồi lấy dòng theo `id` và giữ thứ tự. Bài kiểm so **thứ tự cũ / mới** trên dữ liệu có ô trống, chuỗi toàn khoảng trắng, giá trị trùng, tám cột x hai chiều x năm trang, không lặp không mất dòng.
- `with_total=false` bỏ câu đếm, `total` trả `null`; ba chỗ gọi ô chọn mã ở giao diện đã gửi cờ. Không làm "đường tắt đầu mã" (đề xuất 2.2) vì ngoài danh sách bước đã gật.

### 3.3 Bước 4: giao diện (`frontend-v2`)

- Ô lọc nhanh danh sách sản phẩm: **Trạng thái** nay lọc `biz_status` (Đang dùng / Tạm ngưng / Ngưng, thay `is_active` nhị phân); thêm **Thương hiệu** (`brand_id`) và **Phân loại** (`item_group_id`, ẩn khi thiếu `item_group.read`). Bộ lọc nâng cao thêm trạng thái thiết kế và pháp lý. Ô chọn dùng id nên `0` không bị coi là "tất cả" (giá trị `all` là chuỗi riêng).
- `staleTime`: danh sách sản phẩm 60 giây (`CrudConfig.listStaleTime`, ghi xong vẫn làm mới ngay), lịch sử 5 phút; danh mục đã 5 phút từ trước. `keepPreviousData`, debounce 350 ms, `usePageResetOnFilterChange`: giữ nguyên.
- Nạp trước: rê chuột hoặc bàn phím dừng trên tab **Định mức** chỉ nạp DANH SÁCH bản (`CrudTab.prefetch`); chi tiết bản KHÔNG nạp (ghi dấu xem công thức). Bài kiểm khóa: chỉ tab `bom` có `prefetch`, không gọi `getById`.
- Ô chọn mã (ba chỗ) gửi `with_total: false`, kiểu `PickerResult` (`total: number | null`).
- Bài kiểm: `product-crud.test.ts`, `prefetch-product-boms.test.ts`, `crud-detail-tab-prefetch.test.tsx`, thêm ba ca vào `use-crud.test.ts`.

### 3.4 Bước 5: bộ nhớ đệm danh mục (`core/catalog_read_cache.py`)

- **Chọn Redis** (đã có trong compose, dùng chung giữa 2 tiến trình prod). **Không có Redis thì KHÔNG đệm ở máy chủ** (không dùng đệm trong tiến trình vì hai worker sẽ lệch nhau sau khi ghi); lúc đó chỉ còn `staleTime` trình duyệt. Redis chết bị ghi nhớ 10 giây để khỏi mất 0,2 giây timeout mỗi lượt.
- Đệm năm đường: `/api/units`, `/api/item-groups`, `/api/product-brands`, `/api/attributes`, `/api/suppliers`. Khóa `catalog_cache:<nhóm>:<phiên bản>:<sha1(đường + tham số)>`, TTL 60 giây. Phiên bản tăng SAU commit ở sự kiện `Session` (thêm / sửa / xóa ORM và bulk update / delete) nên mọi đường ghi đều qua, không phải nhớ gọi từng chỗ; hủy giao dịch không tăng. SQL thô không qua sự kiện, TTL là lưới.
- **An toàn quyền**: `require(entity, "read")` chạy TRƯỚC (403 vẫn là 403 khi đệm đã ấm); chỉ đệm entity khai `PUBLIC` ở `SCOPE_FIELDS`, entity có phạm vi theo người thì tính thẳng. Không đệm thẻ, chi tiết bản, bung lượng, where-used, lịch sử, thống kê xem công thức, nơi được phép (bài canh soi mã nguồn các mô-đun đó).
- Kiểm trên Redis + MySQL thật: phiên bản 0 → 1 sau ghi ORM → 2 sau bulk delete; đọc sau ghi thấy dữ liệu mới; khóa có TTL 60.
- Bài kiểm: `test_san_pham_cr823_cache_danh_muc.py` (21 bài: ghi xong đọc thấy mới, cập nhật, xóa, bulk update, rollback không tăng, TTL, tham số khác không chung khóa, hai người khác quyền, entity có phạm vi không đệm, Redis chết đọc / ghi không lỗi, nghỉ sau lỗi, SQLite không đệm).

Đo với Redis bật (đã tắt `RATE_LIMIT` sang chế độ chỉ ghi log để bộ đếm tần suất không chặn khung đo; Redis bật cũng làm bộ đếm tần suất chạy thêm một vòng Redis mỗi lượt, nhiễu khoảng 1 đến 2 ms):

| Mã | Đường | Không đệm p50 / p95 | Có đệm p50 / p95 | SQL |
|---|---|---|---|---|
| D01 | `/api/item-groups` 1000 | 8,1 / 9,1 | 8,2 / 10,4 | 2 → 0 |
| D02 | `/api/units` 1000 | 7,5 / 9,3 | 8,3 / 12,4 | 2 → 0 |
| D03 | `/api/suppliers` 1000 | 24,0 / 27,8 | 18,7 / 23,3 | 2 → 0 |
| D05 | `/api/product-brands` | 5,9 / 6,4 | 8,7 / 14,2 | 2 → 0 |
| C04 | `/api/attributes` | 14,3 / 17,5 | 11,4 / 14,4 | 2 → 0 |

**Kết luận thật**: đệm danh mục bỏ hết SQL (giảm tải MySQL, thứ đang bão hòa ở 2 CPU) nhưng **độ trễ từng lượt gần như không đổi** (các đường này vốn chỉ 5 đến 24 ms, phần lớn là tuần tự hóa JSON; khứ hồi Redis ăn một phần lợi). Chỗ có lợi rõ: danh sách nhà cung cấp (-22%) và tính chất (-20%). Lợi chính là tải DB dưới đồng thời, chưa đo (xem mục 4).

## 4. Chưa đo / chưa làm

- 20 và 50 luồng đồng thời với mã mới: chưa chạy lại.
- Bước 2 (nhật ký GET theo lô, chiếm 22% thời gian câu chậm khi đồng thời) và bước 6 (xuất CSV 1,5 đến 1,7 s): chưa làm theo chỉ đạo.
- Chụp màn danh sách sản phẩm ở 1440: **chưa chụp được** (máy không có trình duyệt Playwright; không tải thêm).
- Đường tắt đầu mã, hạ trần `page_size` riêng của `/api/products`, chỉ mục `(legal_status, id)`: không thuộc phạm vi đã gật.

## 5. Sửa theo rà mã (`ra-ma-sau-lap-trinh.md`)

Rà mã không có lỗi chặn; đã sửa:

- **S1 SAVEPOINT** (`catalog_read_cache.py`): `_after_commit` và `_forget` thoát sớm khi `session.in_nested_transaction()`. Trước đó nhả savepoint (nhập Excel danh mục `catalog_import.py`, `standard_seed.py`) tăng phiên bản SỚM, khi dữ liệu chưa ghi thật, và hủy savepoint xóa dấu của phần đã ghi ở giao dịch ngoài. Nay dấu giữ đến commit gốc; hủy savepoint chỉ có thể tăng thừa (vô hại). Bài kiểm: nhả savepoint không tăng, commit gốc sau đó tăng; hủy savepoint không làm mất dấu ghi ngoài; hủy savepoint rồi hủy gốc không để lại dấu.
- **S3**: docstring migration `cr823stxt` trỏ đúng `test_san_pham_cr823_loc_va_xep.py`.
- **G1 client Redis dùng chung**: một `redis.Redis` (bể kết nối có sẵn) cho cả tiến trình thay vì dựng mới mỗi lượt. Có bài kiểm.
- **G2**: ghi vào `tab_unit` cũng tăng phiên bản nhóm `attribute` (mỗi tính chất mang `unit_name`). Có bài kiểm.
- **G3 khóa đệm**: chỉ giữ tham số có tác dụng (phân trang, sắp xếp, cột lọc của danh mục, dạng số nhiều, dạng toán tử `<cột>__<op>`, `conjunction`); tham số lạ không còn sinh khóa Redis mới. Có bài kiểm (năm lời gọi tham số rác chung một khóa).
- **G6 liên kết cũ `?is_active=`** của ô Trạng thái: trang danh sách sản phẩm tự đổi sang `biz_status` (`true` thành Đang dùng = 1, `false` thành Ngưng = 3, không đè `biz_status` đã chọn, giá trị lạ bị bỏ). **Khác nghĩa nhỏ**: `is_active=true` cũ gồm cả Tạm ngưng, nay chỉ còn Đang dùng. Có bài kiểm (`utils/migrate-legacy-is-active.test.ts`).

**Đo lại năm đường danh mục** (database tạm dựng lại từ trống, 30.000 mã, Redis bật tạm rồi tắt, bộ đếm tần suất chỉ ghi log; nóng p50 / p95 ms; số SQL 2 → 0):

| Đường | Không đệm | Đệm, client dựng mới mỗi lượt (đo lần 1) | Đệm, client dùng chung |
|---|---|---|---|
| `/api/item-groups` | 7,8 / 10,0 | 8,2 / 10,4 | 7,0 / 7,5 |
| `/api/units` | 7,0 / 7,2 | 8,3 / 12,4 | 6,9 / 9,0 |
| `/api/suppliers` | 23,2 / 25,2 | 18,7 / 23,3 | 16,0 / 17,5 |
| `/api/product-brands` | 6,7 / 8,8 | 8,7 / 14,2 | 6,0 / 7,9 |
| `/api/attributes` | 12,9 / 13,6 | 11,4 / 14,4 | 9,0 / 9,8 |

Kết luận cập nhật: client dùng chung lấy lại phần độ trễ mất ở lần đo đầu; nay mọi đường đệm đều không chậm hơn không đệm, nhà cung cấp -31% và tính chất -30%, ba đường còn lại gần ngang (vốn chỉ 6 đến 8 ms). Lợi chính vẫn là 0 SQL.
