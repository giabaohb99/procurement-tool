# Kế hoạch đợt 1: nền sản phẩm (loại mã, đơn vị và quy đổi, mã theo nhà cung cấp)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt**.

## 1. Mục đích

Dựng phần nền của bảng sản phẩm để phân hệ Sản xuất dùng được ngay và để các đợt sau (thuộc tính, lô, biến thể, bán hàng)
chỉ việc thêm vào, không phải sửa lại:

1. Mỗi mã biết mình thuộc **loại** nào (sản phẩm đơn, có biến thể, biến thể) và **danh mục** nào theo id.
2. Mỗi mã có **đơn vị tồn** rõ ràng và **quy đổi** sang đơn vị mua, gửi gia công, bán.
3. Mỗi mã lưu được **mã, tên, đơn vị bên từng nhà cung cấp**.
4. Ô chọn mã trên chứng từ **nhanh** khi số mã lên 100 nghìn, và chỉ trả thông tin cơ bản.
5. Phân hệ Thu mua đang chạy (cả thumua lẫn erp, chung một cơ sở dữ liệu) **không đổi hành vi**.

Đo đạt khi: mọi mã cũ chạy y như trước trên cả hai giao diện; khai được quy đổi và mã nhà cung cấp cho một mã trên màn; ô chọn
mã dùng đường mới; bài kiểm các cổng chặn xanh.

## 2. Phạm vi

| Làm | Không làm ở đợt này |
|---|---|
| Thêm cột vào `tab_product`, `tab_unit`; hai bảng mới `tab_product_unit`, `tab_product_supplier_code` | Thuộc tính, nhóm thuộc tính, mẫu (đợt 2) |
| Đường API `options`, `lookup`, đơn vị quy đổi, mã nhà cung cấp | Lô, hạn dùng (đợt 3, đi cùng phiếu nhập kho) |
| Bốn chỗ sửa kèm ở Thu mua (tài liệu 02 mục 8a) | Màn tạo biến thể, nút tách sản phẩm (chỉ thêm cột, chưa có màn) |
| Hai tab mới trên màn sản phẩm v2; ô chọn mã v2 đổi sang đường mới | Sửa giao diện thumua (bản cũ đóng băng; máy chủ tự chặn) |
| Script đề xuất đơn vị tồn cho mã đang trống | Nạp đơn vị khi phòng chưa duyệt |

Thiết kế gốc: [02](../../tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md),
[03](../../tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md),
[04](../../tai-lieu-ky-thuat/04-quy-mo-chi-muc-va-api-theo-tang.md).

## 3. Các bước

### P1. Bảng và migration (khoảng 1 ngày)

| Việc | Chi tiết |
|---|---|
| `tab_product` thêm cột | `item_group_id` BIGINT mặc định 0, `product_kind` SMALLINT mặc định 1, `parent_id` BIGINT NULL, `variant_key` VARCHAR(255) NULL, `stock_unit_id` BIGINT mặc định 0, `search_text` VARCHAR(600), `replaced_by_code` VARCHAR(50) mặc định rỗng |
| Chỉ mục `tab_product` | `(item_group_id, is_active, code)`, `(parent_id)`, unique `(parent_id, variant_key)`, `FULLTEXT (search_text) WITH PARSER ngram` bằng `op.execute` như duoc-CR-477 |
| `tab_unit` thêm cột | `category`, `symbol`, `factor_to_base` NULL, `is_base`, `must_be_whole` |
| Bảng mới | `tab_product_unit`, `tab_product_supplier_code` đúng cột ở tài liệu 03 mục 3, tài liệu 02 mục 4.10 |
| Điền sẵn trong migration | `item_group_id` theo tên phân loại; `stock_unit_id` theo tên đơn vị khớp `tab_unit`; `search_text` = mã + tên + tên hóa đơn + mã HH, bỏ dấu, chữ thường. In số mã chưa khớp phân loại, chưa khớp đơn vị |
| Bộ mã | `ProductKind`, `UnitCategory`, `SupplierCodeStatus` khai ở `status_catalog.py` + `code_sets.py`, chạy `gen_status_ts.py` |
| Dữ liệu đơn vị chuẩn | Script nạp (không để trong seed) các đơn vị vật lý: g, kg, ml, l, gal, mm, cm, m, cái kèm hệ số |

### P2. Luật ghi và bốn chỗ sửa kèm (khoảng 1 ngày)

| Việc | Tệp |
|---|---|
| Lưu mã thì ghi song song `item_group` chữ và `item_group_id`; `unit` chữ và `stock_unit_id`; dựng lại `search_text` | `product/service.py` |
| Đổi tên phân loại thì cập nhật cột chữ `item_group` của các mã thuộc phân loại đó | `catalog` (phân loại) |
| Khóa đổi đơn vị tồn khi mã đã có dòng tồn hoặc biến động kho | `product/service.py` |
| Hai cổng kiểm mã dòng YCMH chặn thêm mã loại 2 | `purchase_request/line_status_service.py`, `purchase_request/option_service.py` |
| Hai nơi tự tạo mã khi nhập tệp điền `product_kind = 1`, `item_group_id`, `stock_unit_id` | `import_tool/po_import.py`, `import_tool/catalog_import.py` |
| Đường danh sách nhận thêm lọc `product_kind`; công cụ MCP tìm mã lọc bỏ loại 2 | `product/controller.py`, `assistant/tools/catalog.py` |

### P3. Đường API (khoảng 1,5 ngày)

| Đường | Quyền | Ghi chú |
|---|---|---|
| `GET /api/products/options` | `product.read` | Tầng 0: `id, code, name, unit, product_kind, is_active, specs`; tìm bằng FULLTEXT trên `search_text` + `code LIKE 'kw%'`; không đếm tổng, không ảnh; mặc định bỏ loại 2 và mã ngưng |
| `POST /api/products/lookup` | `product.read` | Nhận tối đa 500 mã, trả tầng 0 |
| `GET/PUT /api/products/{id}/units` | `product.read` / `product.write` | Đơn vị quy đổi của mã; dòng đơn vị tồn hệ số 1 tự có |
| `GET/POST/PATCH/DELETE /api/products/{id}/supplier-codes` | `product.read` / `product.write` | Mã bên nhà cung cấp; tra ngược `GET /api/product-supplier-codes?supplier_id=&code=` |
| Hàm dùng chung `convert_qty(product, qty, from_unit, to_unit, supplier_id=None)` | — | Tìm hệ số theo thứ tự nhà cung cấp, theo mã, chung; không tìm ra thì báo lỗi rõ |
| Đơn vị tính (CRUD đang có) | `unit.*` đang có | Thêm năm cột mới vào biểu mẫu |

Không tạo khóa quyền mới. Duyệt cặp mã nhà cung cấp tạm dùng `product.write`; đổi khi vòng 2 trả lời ai duyệt.
Docstring tiếng Việt cho mọi đường mới; dựng lại `api.md` bằng `dung_bang_api.py`.

### P4. Giao diện v2 (khoảng 2 ngày)

| Việc | Chỗ |
|---|---|
| Màn sản phẩm thêm hai tab: *Đơn vị quy đổi*, *Mã nhà cung cấp*; tab chỉ gọi API khi mở | `frontend-v2/src/modules/production/` |
| Biểu mẫu đơn vị tính thêm nhóm, ký hiệu, hệ số, đơn vị gốc, chỉ nhận số nguyên | `production/config/unit-crud.tsx` |
| Ô chọn mã ở YCMH, kho đổi sang `options` | `procurement/api/purchase-request-support-api.ts`, `inventory/api/inventory-catalog-api.ts` |
| Bộ mã sinh từ `gen_status_ts.py`, không viết tay | |

### P5. Dọn đơn vị tồn cho mã đang trống (phụ thuộc phòng)

1. Script đề xuất đơn vị tồn cho từng mã đang trống: theo phân loại (chai, nắp, nhãn, thùng là cái; nguyên liệu là kg) và theo
   tên hàng; xuất Excel có cột *đề xuất*, *lý do*, *duyệt*.
2. Phòng Sản xuất và Thu mua duyệt trên tệp.
3. Script nạp phần đã duyệt, ghi nhật ký, chạy được nhiều lần.
4. Mã còn trống sau đợt duyệt: hiện cảnh báo trên màn sản phẩm, chặn khai quy đổi cho mã đó.

### P6. Kiểm, tài liệu, lên dev (khoảng 1 ngày)

- Bài kiểm backend (`test/backend/test_nen_san_pham_<mã CR>.py`): điền sẵn khi migration; ghi song song cột chữ; chặn mã loại 2
  ở hai cổng YCMH; nhập tệp tạo mã có đủ cột mới; `convert_qty` ba tầng và báo lỗi khi thiếu hệ số; khóa đổi đơn vị tồn;
  `options` không trả loại 2 và mã ngưng; `lookup` trần 500 mã.
- Kiểm hồi quy: chạy bài kiểm của `purchase_request`, `purchase_order`, `import_tool`, `product`, `inventory`, `packaging_cost`
  (phạm vi quyền giá NVL đọc cột chữ `item_group`).
- frontend-v2: typecheck, lint cả cây; vitest `src/modules/production`, `src/modules/procurement`, `src/modules/inventory`.
- Tài liệu: `01-yeu-cau-chuc-nang.md`, `02-yeu-cau-phi-chuc-nang.md`, `api.md` của phân hệ Mặt hàng; bài HDSD hai tab mới; mục
  sổ nhật ký.
- Lên dev, soát màn trên trình duyệt (skill `soat-man-dev`), kiểm thumua vẫn chọn mã, lập YCMH, ĐMH bình thường.
- Lên prod: theo luật xác nhận trước khi đẩy, một tin gồm thay đổi, migration, cách quay lui.

## 4. Rủi ro

| Rủi ro | Cách chặn |
|---|---|
| Cột chữ `item_group` lệch `item_group_id`, làm sai phạm vi quyền giá NVL | Ghi song song trong một service; bài kiểm; đổi tên phân loại cập nhật cột chữ |
| FULLTEXT ngram có từ dừng, tìm ra khác kỳ vọng | Đi kèm `code LIKE 'kw%'`; bài kiểm các chuỗi ngắn; xem luật `document-folders-search.md` |
| Mã loại 2 lọt vào chứng từ qua bản cũ | Máy chủ chặn ở cổng kiểm, không dựa vào giao diện |
| Dữ liệu đơn vị đề xuất sai | Không nạp khi chưa duyệt; nạp ghi nhật ký, chạy lại được |
| Đụng cây git dùng chung | Commit bằng `git add` đúng tệp, merge không rebase |

## 5. Chờ chốt (không chặn P1 đến P4)

| # | Câu | Nguồn trả lời | Ảnh hưởng |
|---|---|---|---|
| 1 | Ai duyệt cặp mã nhà cung cấp, ai ghi hệ số quy đổi | Hệ số: vòng 2 câu 2.3, 2.4, 2.6, 2.10; cặp mã nhà cung cấp chưa có câu, hỏi phòng Thu mua | Quyền ở P3 |
| 2 | Mã hậu tố là biến thể hay phiên bản định mức | Vòng 2 câu 1.7, 1.8 | Không chặn đợt 1 |
| 3 | Phòng nào duyệt đơn vị đề xuất ở P5 | Chủ dự án; quy trình khai báo đã ghi người khai từng nhóm mã ([`24`](../../../san-xuat/nghien-cuu/24-doi-chieu-cau-hoi-vong-2-voi-tai-lieu-phong.md)) | P5 |

## 6. Ước lượng

Khoảng 6,5 ngày làm cho P1 đến P4 và P6; P5 tùy thời gian phòng duyệt.
