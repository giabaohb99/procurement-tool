# Rà tích hợp Sản phẩm (anh Được, CR-809..829) và Kho (anh Bảo, bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 16/12/2026 | Agent rà soát (cho anh Được) | Hiệu lực | duoc-CR-830, bao-CR-810 |

Ngày 16/12/2026, nhánh `feature-product` (HEAD `94fa94b85`, đã gộp `origin/erp-v2`). Chỉ đọc mã, SELECT trên DB local, bài kiểm thử
tạm trong `/tmp` của container; KHÔNG sửa mã. Mã số CR: duoc-CR-830.

**Kết luận ngắn:** chưa có lỗi làm mất dữ liệu hay vỡ build. Nhưng Kho **không đọc** trạng thái mã của Sản phẩm (ngưng dùng, không phải hàng tồn, loại phí dịch vụ), và bộ chặn đổi đơn vị tồn của Sản phẩm **không nhìn thấy sổ kho mới**. Hai điều này đã dựng lại được bằng bài kiểm thử (mục 1 và 2). Sửa hai điều này trước khi cho hai phần chạy chung ở dev.

## 1. Bài kiểm đã chạy

| Việc | Kết quả |
|---|---|
| pytest hẹp 23 tệp giao nhau (`san_pham_p1_*`, `san_pham_cr823_cache`, `kho_ra_soat_tich_hop`, `pham_vi_khai_du_b07`, `doi_ton_chua_thuong_hieu`, `thuong_hieu_dong_nhap`, `ma_danh_muc_viet_lien`, `cot_model_khop_migration_*`, `dong_bo_dmh_sang_kho`, `dong_bo_kho_sang_dmh`, `noi_goi_dong_bo_so_kho`, `kho_nhan_he_thong`, `vai_thu_kho`, `p5_quyen_api`, `p6_quyen_duong`, `gia_nvl_doc_dinh_muc_chung`, `ten_danh_muc_san_pham`) | 370 đạt, 1 bỏ qua, **3 đỏ** (bảng dưới) |
| `test_dong_bo_giao_dien_v2.py` + `gen_status_ts --check` | Đạt; `statuses.ts` khớp backend (106 bộ mã) |
| `ruff check app` | 1 lỗi F401 cũ ở `stock/stock_matrix.py` (đã biết) |
| `alembic heads` | Một đầu `gopsp823` (mergepoint) |

Ba bài đỏ:

| Bài | Nguyên nhân | Chủ |
|---|---|---|
| `test_san_pham_p5_quyen_api_cr815.py::test_no_new_permission_key_was_added` (dòng 77 đòi `len(ENTITIES) == 98`) | Kho thêm `stock_scrap` thành 99; bài P4 (`p4_quyen_va_canh`) và P6 đã sửa lên 99, bài P5 sót. `pham_vi_khai_du_b07` đã là 99 | Sản phẩm (sửa số trong bài) |
| `test_san_pham_p1_seed_va_script_cr809.py::test_no_code_writes_tab_product_around_the_orm` | `backend/scripts/nap_thu_ui_san_pham_local_cr825_xoa_lo.py` có `UPDATE tab_product` thô, qua mặt bộ đồng bộ `before_flush` (và bộ chặn đổi đơn vị) | Sản phẩm (đưa vào `_ALLOWED` kèm lý do, hoặc đi qua ORM) |
| `test_doi_ton_chua_thuong_hieu_cr810.py::test_apply_ghi_phieu_chuyen_thuong_hieu_dego` | Script `kho_doi_ton_chua_thuong_hieu.run` lập phiếu chuyển giữa hai kho vật lý, nay `route_via_transit` đòi có kho con của Đang vận chuyển (400 "Chưa có kho con của kho Đang vận chuyển") | Kho (script và bài chưa theo phase-02) |

## 2. Lỗi chặn

Không có lỗi chặn. Hai mục "Nên sửa" ngay dưới đáng ưu tiên nhất.

## 3. Nên sửa

| # | Mức | Phát hiện và đường chứng minh | Chủ | Đề xuất |
|---|---|---|---|---|
| N1 | Cao | **Bộ chặn đổi đơn vị tồn của Sản phẩm không soi sổ Kho mới.** `product/sync_rules.py:99-104` (`_has_stock_or_moves`) chỉ tra `Inventory` / `InventoryMove` (kho Thu mua cũ), không tra `StockBalance` / `StockLedger` / `StockDocLine`. Bài thử dựng: nhập kho 5 Cái rồi sửa `unit` sang "Cuộn" => **cho đổi**, `stock_unit_id` 1 -> 2 (dòng phiếu cũ vẫn `unit_id` = Cái, tồn tính bằng Cái, mã nay là Cuộn). Lưu ý `product/service.py:98-110` (chặn xóa) thì đã soi Kho đúng | Sản phẩm (sửa), Kho (xác nhận luật) | Thêm `StockBalance`, `StockDocLine` (và `StockLot`) vào `_has_stock_or_moves` (import trong thân hàm như chỗ khác). Thêm bài ở `test_san_pham_p1_dong_bo_cot_cr809.py` |
| N2 | Cao | **Kho không kiểm trạng thái mã.** `grep` toàn `modules/stock` và `goods_receipt` không có `biz_status`, `is_active` của mã, `is_stock_item`, `item_role == 5`, `track_lot`. Bài thử dựng: đặt `biz_status = 3` (ngưng), phiếu nhập 3 vẫn **xác nhận được**, tồn 3. Chặn duy nhất nằm ở giao diện: `frontend-v2/.../inventory/api/stock-catalog-api.ts:87-92` gửi `is_active: true, item_role__ne: 5`. Đường khác (API trực tiếp, trợ lý AI, nạp tồn `opening_import.py`, nhận theo ĐMH, `po_lines_controller.py:94`) không có chặn. Trong khi `bom/warnings.py:114-116`, `product_supplier_code/write_rules.py:94` đều chặn / cảnh báo mã ngưng. `is_active: true` ở ô chọn còn để lọt mã **Tạm ngưng** (`biz_status` 2 vẫn `is_active`) | Cả hai | Chốt luật rồi đặt ở `stock/rules.py`: nhập vào mã ngưng (3) bị chặn, xuất / chuyển / hủy tồn còn lại vẫn cho; tạm ngưng (2) chỉ cảnh báo; `is_stock_item = false` và loại 5 chặn mọi phiếu. Dữ liệu local hiện chưa có tồn của mã ngưng (SELECT = 0) nên chưa ai dính |
| N3 | Trung bình | **Tab Tồn kho cộng cả hàng không dùng được.** `product-stock-tab.tsx` tính "Tổng tồn" = mọi dòng và "dùng được" = `condition === NORMAL`. Nhưng Kho gán `condition` = 1 cho kho con **Giữ hộ** (`warehouse_tree.derive_condition`) và hàng ở **Đang vận chuyển** cũng có `condition` 1; màn Tồn kho tách chúng ra riêng (`balance_bucket`, `condition_bucket`). `/api/stock/balances` (`report_controller.py:76-165`) không trả loại kho con, chủ hàng chỉ có `owner_type`. Local: 3000 đơn vị ở kho `warehouse_type = 4` (Đang vận chuyển) điều kiện 1 bị tab tính là "dùng được" | Cả hai | Backend `/balances` trả thêm `sub_kind`, `warehouse_type` (hoặc `bucket`) và tên kho cha; tab chỉ cộng "dùng được" khi `owner_type = 1` và kho thường / Dùng được. Hoặc tab đổi nhãn thành "Tổng mọi kho" và bỏ câu "dùng được" |
| N4 | Trung bình | **Tab Tồn kho: tổng chỉ cộng 100 dòng đầu.** `PAGE_SIZE = 100`; khi `total > 100` tab vẫn in "Tổng tồn" từ trang đầu (có chú thích nhỏ). Và phạm vi `own` của thủ kho (`stock_keeper`) làm tổng chỉ là phần kho mình, tab chỉ báo `scope_message` khi rỗng | Sản phẩm | Lấy tổng từ máy chủ (`/api/stock/items/{code}` đã có KPI) hoặc ghi rõ "tổng các dòng đang hiện" |
| N5 | Trung bình | **Hai nơi giữ hệ số đơn vị.** Kho nhớ hệ số theo "dòng phiếu gần nhất" (`po_receipt_sync.previous_factor`, bắt thủ kho ghi lần đầu), còn Sản phẩm có `tab_product_supplier_code` (P5) và `tab_unit.factor_to_base`. `grep resolve_supplier_item` trong `stock/`, `goods_receipt/`, `purchase_order/` = 0 kết quả: P5 chưa nối vào ĐMH và nhận hàng (K3 như đã biết). P5 chỉ dùng tình trạng 1, 2, 3; Kho có thêm 4 (chờ kiểm) nên khi nối phải quyết cặp cho tình trạng 4 | Cả hai | Hỏi anh Bảo: hệ số P5 có thay thế `previous_factor` không. Chưa nối thì giữ nguyên, ghi rõ trong tài liệu |
| N6 | Thấp, nên ghi | **128 thành phẩm (loại 4) chưa có đơn vị tồn** (324 mã loại 0, 29 mã loại 2 cũng trống; tổng cột `unit` rỗng = `stock_unit_id` rỗng, hai cột khớp nhau). Kho chặn đúng ở `doc_service.py:~183` ("chưa có đơn vị tính"), nên **không nhập kho được cho đến khi có đơn vị**. Cần dữ liệu thật hoặc nạp từ sheet. Nhận theo ĐMH thì `ensure_stock_unit` tự điền từ đơn vị ĐMH (không ghi đè) | Sản phẩm (dữ liệu) | Giữ nguyên chặn; thêm nút / báo cáo "mã chưa có đơn vị tồn" |
| N7 | Thấp | **Kho tự ghi vào `tab_product`.** `po_receipt_sync.ensure_stock_unit` gán `product.unit` (chữ) và `product_fill.apply_fill` tạo mã mới (regex `^[A-Z]{2,5}\d{2,6}(\.\d{1,3})?$`, loại mã 0). Đi qua ORM nên bộ đồng bộ P1 tự gắn `stock_unit_id` (đã thử: đúng). Chấp nhận được, nhưng ghi nhận: mã do Kho tạo có `item_role` = 0 và không thương hiệu | Kho | Ghi vào tài liệu P1 là có hai đường ghi ngoài màn Sản phẩm |

## 4. Gợi ý, đã kiểm và ổn

| Chủ đề | Kết quả |
|---|---|
| Đơn vị tồn | `stock/doc_service.py:43-54` (`resolve_stock_unit`) còn đọc theo **chữ** `unit` (docstring "sau P1 đổi sang cột đơn vị tồn" đã cũ). Hiện ổn vì bộ đồng bộ giữ chữ và id khớp nhau (local: 0 mã lệch). Nên đổi sang `stock_unit_id` để khỏi so tên không dấu. `/balances` cũng lấy `unit_name` từ chữ |
| Thương hiệu | Mã không thương hiệu thì nhập kho là DEGO (`receipt_brand.py`), đúng luật chủ dự án. Sản phẩm ghi "NULL là dùng chung": hai chữ khác nghĩa ở hai phần, nhưng mỗi bên tự nhất quán. Local: 34 dòng tồn DEGO + 3 IDA của mã `brand_id` NULL; không dòng tồn nào lệch thương hiệu của mã có thương hiệu. Đổi `brand_id` của mã không chạm tồn cũ (đúng thiết kế). Thương hiệu `is_active = false` vẫn được Kho dùng (chưa bị chặn) |
| Mã danh mục viết liền | `core/code_format.py` ghi rõ KHÔNG áp cho mã sản phẩm; không xung đột. Mã thương hiệu mới viết liền, tìm DEGO không phân biệt hoa thường: ổn |
| Bộ mã | `StockCondition` 1-4 dùng chung một tệp `product_codes.py`, nhãn Kho giữ nguyên. `gen_status_ts --check` khớp. Khóa `ItemRole` 0-5 và `ProductBizStatus` 1-3 không đụng nhãn của Kho |
| Quyền và phạm vi | `ENTITIES` = `SCOPE_FIELDS` = 99; `bom`, `legal_name` là PUBLIC; `stock*` theo `company` (và `own` qua bảng gán kho). Vai `mfg_*` không có `stock.read` nên tab Tồn kho ẩn, vai kho (`stock_*`) chỉ có `product.read`, không `bom` / `legal_name`: đúng thiết kế, không ghi đè lẫn nhau trong `seed.py` |
| ĐMH và nhận hàng | Kho ghi `received_qty` qua `apply_doc_to_po` rồi gọi `recompute_effects` và `after_receipt_saved` (lịch sử mua, sổ giá). Các đường khác ghi `received_qty` (màn ĐMH, nhập Excel, trợ lý AI `po_receipt_tool`) đều đi qua `update_po` / `po_import` có `receipt_delta.capture`. Giá phiếu nhập = giá dòng ĐMH * tỷ giá (`po_line_costs`), không đọc giá nguyên vật liệu (`packaging_cost`) |
| Định mức | Kho **không** đọc `tab_bom` hay `tab_packaging_bom` (grep = 0); công tắc `packaging_bom_source_shared` không ảnh hưởng đường Kho. `product/service.py` chặn xóa mã còn tồn / dòng phiếu / lô / mức tồn tối thiểu của Kho: đúng |
| Migration | Một đầu. Chuỗi `stock810 -> sanpham809 -> sanpham811 -> (phaply812 / stock812) ... gopsp817 -> stock818...stock823 + cr823stxt -> gopsp823`. `tab_product_brand` tạo idempotent ở cả hai (`_has_table`) và có bài canh cột. Lưu ý thấp: `sanpham809.merge_duplicate_units` (dòng 189-206) xóa `tab_unit` trùng và ghi chú "chưa có bảng nào trỏ theo id", nhưng `stock810` chạy trước đã có khóa ngoài `unit_id`. An toàn chỉ vì lúc đó bảng Kho còn trống (chưa lên prod). Nếu có DB đã có phiếu kho trước `sanpham809`, bước này sẽ lỗi khóa ngoài. Hai bên cùng thêm migration mới vẫn có thể sinh hai đầu: nhớ `alembic heads` trước khi đẩy |
| Bộ đệm | `catalog_read_cache` (CR-823) chỉ đệm unit, item_group, product_brand, attribute, supplier cho ô chọn; `warehouse` không đệm; ghi qua ORM (kể cả Kho) tăng phiên bản sau commit gốc (có kiểm `in_nested_transaction`, khớp posting của Kho dùng savepoint). SQL thô không qua sự kiện, TTL 60 giây đỡ |
| Hiệu năng | `/balances?product_id=` có chỉ mục `ix_tab_stock_balance_product`; 6 câu truy vấn theo lô, không N+1. Mỗi lần gọi nạp cả bảng đơn vị (`Unit.all()`): nhỏ, có thể dùng bộ đệm `unit` |
| Frontend dùng chung | `statuses.ts`, `app-routes.ts`, `query-keys.ts` khớp (kiểm bằng `gen_status_ts --check` và bài đồng bộ giao diện). Tab Tồn kho dùng hook `useStockBalances` của module `inventory` (module `production` import chéo sang `inventory`: chấp nhận được vì chỉ đọc, nhưng khi Kho đổi kiểu `StockRow` thì tab vỡ trước; bài `product-stock-tab.test.tsx` dùng mock nên chưa bắt được lệch kiểu) |
| Dữ liệu local | Không dòng phiếu / tồn nào trỏ mã không tồn tại; `product_code` chép trên dòng phiếu, tồn khớp mã sản phẩm 100%; `unit_id` dòng phiếu khớp `stock_unit_id`; không mã ngưng còn tồn; 8 mã `SP-*` trong ĐMH mẫu không có trong `tab_product` (`po_lines_controller` trả `product_id` rỗng, đúng thiết kế, không nhận được). Một mã `item_role` 3 / 2 không trong Kho. 4 dòng định mức trỏ thành phần đang ngưng (việc của P4) |

## 5. Top rủi ro

1. N2: nhập / xuất mã ngưng, mã phí dịch vụ, mã không phải hàng tồn qua đường không phải giao diện.
2. N1: đổi đơn vị mã đang có tồn Kho, dẫn đến tồn và dòng phiếu hai đơn vị.
3. N3: số "dùng được" ở tab Tồn kho cộng cả hàng giữ hộ và đang vận chuyển.
4. Bài đỏ P5 (số entity) làm cổng kiểm đỏ ngay; sửa một số là xong.
5. N5: hai nguồn hệ số đơn vị khi P5 nối vào Kho.

## 6. Việc nên hỏi anh Bảo

1. Luật mã ngưng và Tạm ngưng trong phiếu kho: chặn nhập, cho xuất tồn còn lại? Có áp cho nhận theo ĐMH và nạp tồn ban đầu không?
2. `is_stock_item`, `item_role = 5`, `track_lot` và `shelf_life_days` của Sản phẩm: Kho có định đọc không (hiện bỏ qua cả bốn)?
3. `/api/stock/balances` trả thêm loại kho con, loại kho vật lý, tên kho cha, và một con số "tồn dùng được" tính sẵn được không?
4. Hệ số quy đổi: nối P5 (`tab_product_supplier_code`) vào ĐMH và nhận hàng ở đợt nào; cặp tình trạng 4 xử lý ra sao?
5. Script `kho_doi_ton_chua_thuong_hieu.py` cập nhật theo kho Đang vận chuyển (bài đỏ mục 1).
6. Có cho `resolve_stock_unit` đổi sang đọc `stock_unit_id` ngay (phần Sản phẩm P1 đã xong)?

## 7. Kết luận

**Hai phần chạy chung chưa đủ an toàn cho dev dùng thật, nhưng chỉ vì hai khe hở N1 và N2.** Cấu trúc dữ liệu, migration, bộ mã, quyền, phạm vi, bộ đệm và đồng bộ ĐMH với kho khớp nhau; 370 bài giao nhau đạt, 3 bài đỏ đều là bảo trì (một số đếm cũ, một script thử, một script Kho). Sau khi sửa N1, N2 (kèm bài) và ba bài đỏ thì có thể chạy chung. N3 và N4 nên làm cùng đợt vì người dùng nhìn thấy số sai ngay ở tab.
