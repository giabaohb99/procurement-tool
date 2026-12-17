# RÚT GỌN KHO CON: MỖI KHO VẬT LÝ MỘT NGĂN DÙNG ĐƯỢC, GOM THEO LOẠI MÃ

| | |
|---|---|
| Bản | 0.3 (sửa theo rà độc lập 16/12, mục 11; rà phần máy chủ, mục 11.2) |
| Ngày | 16/12/2026 |
| Người phụ trách | A1 Điều phối |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | đang làm |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án chốt 16/12/2026; thay một phần [nhập tự xếp kho con](../261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md) (mục 2.2 bước 2, mục 3.3) và [mô hình kho ba cấp](../261212-mo-hinh-kho-va-man-chi-tiet/plan.md) (mẫu kho con mục 2.4) |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Mô hình sau khi rút gọn](#2-mô-hình-sau-khi-rút-gọn)
3. [Thay đổi theo từng chỗ mã](#3-thay-đổi-theo-từng-chỗ-mã)
4. [Dời dữ liệu local và dev](#4-dời-dữ-liệu-local-và-dev)
5. [Script điền Loại mã](#5-script-điền-loại-mã)
6. [Bài kiểm](#6-bài-kiểm)
7. [Khác với cách làm hiện tại và điểm tự quyết](#7-khác-với-cách-làm-hiện-tại-và-điểm-tự-quyết)
8. [Xong khi, khối lượng, chia việc](#8-xong-khi-khối-lượng-chia-việc)
9. [Rủi ro và câu còn mở](#9-rủi-ro-và-câu-còn-mở)
10. [Tài liệu phải sửa theo](#10-tài-liệu-phải-sửa-theo)
11. [Sửa sau rà](#11-sửa-sau-rà-16122026)
12. [Để sau](#12-để-sau)

## 1. Mục đích

Người dùng nghĩ về kho theo **chỗ để hàng** (*Dego Cần Thơ*) và **loại hàng** (bao bì, nguyên liệu), không theo *ngăn trong máy*.
Hiện mỗi nhà máy có bốn kho con Dùng được (Nguyên liệu, Bao bì, Bán thành phẩm, Thành phẩm) nên cùng một chỗ để hàng bị chẻ làm bốn
cột, máy phải đoán mã nào vào ngăn nào, mã chưa gắn phân loại thì rơi nhầm ngăn, muốn dời mã sang ngăn khác phải lập phiếu.

Sau đợt này:

- Mỗi kho vật lý chỉ **một chỗ hàng dùng được**. Màn kho *Dego Cần Thơ* hiện tồn của chính kho đó, gom theo **Loại mã** rồi **Phân
  loại** của mã hàng. Ví dụ dòng gom đầu màn: *Bao bì 1.200 cái (Nhãn 800, Chai 400) · Nguyên liệu 50 kg*.
- Loại mã và Phân loại là **thuộc tính của mã hàng**: đổi Loại mã của một mã chỉ là sửa mã ở màn Sản phẩm, **không cần phiếu kho**,
  tồn không dịch chuyển.
- Kho con thật chỉ còn ba loại có ý nghĩa nghiệp vụ: **Lỗi**, **Chờ hủy / Hủy**, **Giữ hộ**. Hàng vào ra ba ngăn này vẫn phải có
  phiếu như hiện nay.
- Kế toán nhận **một mã kho Misa cho một kho vật lý**; chuyển hàng sang Lỗi, Hủy trong cùng kho không phải là chuyển kho bên Misa.

## 2. Mô hình sau khi rút gọn

### 2.1. Người dùng thấy gì

| Chỗ | Trước | Sau |
|---|---|---|
| Màn kho vật lý *Dego Cần Thơ* | Cột Nguyên liệu, Bao bì, Bán thành phẩm, Thành phẩm, Chờ kiểm, Lỗi, Hủy; dải nút chọn kho con | Cột **Tồn** (dùng được), Lỗi, Chờ hủy, Giữ hộ (nơi gia công); thêm cột **Loại mã**, **Phân loại**; dòng gom theo Loại mã → Phân loại; lọc Loại mã và Phân loại |
| Ô *Kho* ở phiếu, báo cáo, câu báo | *Dego Cần Thơ › Bao bì* | *Dego Cần Thơ* (ngăn Dùng được mang tên kho vật lý); *Dego Cần Thơ › Lỗi* với ngăn thật |
| Danh mục kho (màn 4) | Danh sách kho con, mỗi kho con chọn loại, ô *Nhận phân loại hàng*, ô mã Misa riêng | Chỉ liệt kê Lỗi, Hủy, Giữ hộ (thêm, đổi tên, tắt được); ngăn Dùng được không hiện; không còn ô phân loại hàng; mã Misa chỉ ở kho vật lý |
| Phiếu nhập, hộp nhận theo ĐMH | Ô *Tình trạng* Bình thường / Chờ kiểm / Lỗi; cột *Vào kho con* | Ô *Tình trạng* chỉ **Dùng được / Lỗi**; cột chỉ xem **Loại mã** và cột *Vào kho con* (*Kho Dego Cần Thơ* hoặc *Lỗi*), chủ dự án duyệt bản phác 16/12; dòng gom *8 dòng dùng được (Bao bì 5, Nguyên liệu 3) · 1 dòng Lỗi* |
| Báo cáo KB03, KB06 | Gom, lọc theo kho con | Thêm lọc **Loại mã**, cột Loại mã |

### 2.2. Dữ liệu

Không thêm bảng, không thêm cột, **không migration**. Khung ba cấp giữ nguyên (Kho tổng → kho vật lý cấp 1 → kho con cấp 2), chỉ đổi
luật:

| Chỗ | Trước | Sau |
|---|---|---|
| Kho con *Dùng được* (`sub_kind` 1) | Nhiều ngăn mỗi kho vật lý, chia theo loại hàng | **Đúng một ngăn đang dùng** mỗi kho vật lý; gọi là *ngăn Dùng được* (hay *ngăn giữ* khi nói về lần gộp); máy luôn tạo; người dùng không thấy, không thêm được ngăn thứ hai. Các ngăn đã gộp vào nó: *ngăn thừa*, `is_active = 0` |
| Kho con *Chờ kiểm* (2) | Có ở mẫu nhà máy | Không tạo nữa; ngăn đang có được gộp như ngăn thừa (mục 4). Hướng sau: *Chờ kiểm* là tình trạng hàng ở ngăn Dùng được, có nút *Kiểm xong* (chưa làm) |
| Lỗi (3), Giữ hộ (4), Hủy (5) | Như nay | Như nay |
| `tab_warehouse_item_group` (phân loại hàng của kho con) | Máy xếp đọc để chọn ngăn | **Giữ bảng, không đọc, không ghi nữa**; màn bỏ ô. Xóa bảng ở CR dọn sau |
| `tab_product.item_role` (Loại mã) | 6.442 mã bằng 0 trên local | Điền hàng loạt theo Phân loại (mục 5); là chiều gom chính của màn và báo cáo |
| `tab_warehouse.misa_code` | Kho con Dùng được có mã riêng, kho vật lý trống | **Mã ở kho vật lý**; mã của kho con không đọc nữa (giữ cột để nạp tồn tìm kho theo tên cũ) |
| Mẫu kho con khi tạo kho vật lý (`SUB_TEMPLATES`) | Nhà máy 7 ngăn | Nhà máy: Dùng được, Lỗi, Hủy. Nơi gia công: Dùng được, Lỗi, Hủy, Giữ hộ. Thương mại: Dùng được, Hàng khách trả lỗi (Lỗi), Hủy |

### 2.3. Từ ngữ

- **Loại mã**: nhóm lớn của mã hàng (Bao bì, Nguyên liệu, Bán thành phẩm, Thành phẩm, Phí dịch vụ). Ví dụ mã NHAN-001 Loại mã *Bao bì*.
- **Phân loại**: nhóm nhỏ trong Loại mã (Nhãn, Thùng, Chai, NL...). Ví dụ NHAN-001 Phân loại *Nhãn*.
- **Ngăn Dùng được**: chỗ máy giữ tồn dùng được của một kho vật lý. Người dùng gọi đó là *tồn của kho Dego Cần Thơ*.

## 3. Thay đổi theo từng chỗ mã

Đọc mã ngày 16/12/2026 (sau commit 9813a416f). Ghi `tệp:hàm`; đường dẫn tính từ `backend/app/modules/` trừ khi ghi khác.

### 3.1. Lõi cây kho: `stock/warehouse_tree.py`

| Hàm | Việc |
|---|---|
| Mới `usable_sub_of(db, site_id)` | Ngăn Dùng được đang dùng của kho vật lý (thứ tự `sort_order`, mã); không có thì None. Mọi chỗ cần *kho con Dùng được* gọi hàm này |
| Mới `resolve_active_sub(db, warehouse)` | Ngăn **Dùng được hoặc Chờ kiểm đã tắt** của một kho vật lý thường → ngăn Dùng được đang dùng của cùng kho vật lý; kho khác trả chính nó. Dùng ở mọi chỗ tìm kho theo mã cũ (mục 3.2, 3.8, 3.9) |
| Mới `merged_sub_ids(db, warehouse)` | Tập id {ngăn giữ + mọi ngăn Dùng được, Chờ kiểm đã tắt của cùng kho vật lý}; kho khác trả {chính nó}. Dùng ở sửa giá ĐMH (mục 3.9) |
| `default_receiving_sub` | Bỏ ba bậc (phân loại khai ở kho con, tra theo chữ phân loại, ngăn đang có tồn); chỉ gọi `usable_sub_of`. Giữ tên và chữ ký để script `kho_doi_ton_chua_thuong_hieu.py` khỏi sửa |
| `route_receipt_line` | Bình thường → `usable_sub_of`. Lỗi → `sub_of_kind(DEFECT)`. Chủ hàng khác → Giữ hộ. Chờ kiểm / Thu hồi: có ngăn Chờ kiểm đang dùng thì vào đó, **không có thì vào ngăn Dùng được** (không báo lỗi như nay). Vẫn là hàm duy nhất mọi lối nhập gọi |
| `purchase_receipt_message` | Câu đuôi đổi thành *chọn kho vật lý hoặc ngăn Lỗi của kho vật lý* |
| `balance_bucket`, `derive_condition`, `sub_counted`, `receipt_route_kind`, chuyển hai bước | **Không đổi** (vẫn theo loại kho con) |

### 3.2. Nhập kho và nhận theo ĐMH

| Chỗ | Việc |
|---|---|
| `stock/receipt_split_service.py:split_and_post` | **Không đổi logic.** Dòng Bình thường giờ luôn về một ngăn nên phiếu chỉ tách khi có dòng Lỗi hoặc hàng giữ hộ |
| `stock/controller.py:route_receipt_lines` (`POST /api/stock/receipt-route`) | Trả thêm `item_role`, `item_role_label`, `item_group` của mã từng dòng để màn điền cột *Loại mã* và dòng gom |
| `goods_receipt/receiving_service.py:resolve_receipt_warehouse` | Kho đọc từ mã của lần giao / dòng ĐMH đi qua `resolve_active_sub` **trước** khi xét kho vật lý hay kho con (lần giao đã nhận giữ mã ngăn cũ, mục 4.2 bước 5) |
| `goods_receipt/receiving_service.py:allowed_warehouses` | Không đổi luồng (vẫn trả kho vật lý kèm kho con nhận được, nay là ngăn Dùng được và Lỗi) |
| `stock/po_lines_controller.py` (lần nhận mới) | Kho của dòng ĐMH qua `resolve_active_sub` rồi `route_receipt_line` như nay |
| `stock/po_receipt_sync.py:normal_warehouse_of` | Đang lấy kho anh em *không lỗi, không nhóm* theo id, chưa lọc `is_active`: đổi sang `usable_sub_of(parent)` |
| `stock/po_receipt_sync.py:_load_group_context` | Tìm kho theo `warehouse_code` rồi qua `resolve_active_sub` (phần chênh số nhận còn treo với mã ngăn cũ) |
| `import_tool/po_import.py:resolve_wh` | Mã kho trong tệp nhập ĐMH khớp ngăn đã tắt thì ra mã ngăn giữ (`resolve_active_sub`) |
| Tra kho theo TÊN: `purchase_request/warehouse_ref.py:WarehouseCatalog`, `import_tool/po_import.py:build_warehouse_map`, `stock/opening_import.py:WarehouseIndex` | Cùng một thứ tự tra `warehouse_tree.warehouse_lookup_order`: kho đang dùng trước rồi id nhỏ; ngăn đã gộp tính như kho đang dùng và ra ngăn giữ của ĐÚNG kho vật lý đó; đọc cả tên cũ trong `alias` (cách nhau dấu phẩy). Tên cũ vì vậy ra đúng kho vật lý như trước lần gộp (rà phần máy chủ, mục 11.2 điểm 3) |

### 3.3. Chuyển hai bước, nhận từ Đang vận chuyển và Kho cảng

| Chỗ | Việc |
|---|---|
| `stock/doc_service.py:route_via_transit` | Không đổi (nhánh Kho cảng đã gọi `route_receipt_line`); chọn kho vật lý làm kho đến vẫn chạy |
| `stock/transit_service.py` (ô *Kho con nhận* gợi ý) | Không đổi (đã gọi `route_receipt_line`) |
| `stock/transit_receive_service.py:_need_sub`, `_usable_target` | Loại Chờ kiểm không có ngăn thì lùi về `to_sub` (ngăn Dùng được) thay vì 400, cùng luật với `route_receipt_line` |
| Kho cảng (`KHOCANG1`, `KHOCANGQ`) | **Giữ nguyên** (dòng máy tạo ở migration `stock815`, kho hệ thống không sửa) |

### 3.4. Luật kho: `stock/rules.py`, `stock/warehouse_admin.py`, `catalog/warehouse_rules.py`

| Chỗ | Việc |
|---|---|
| Luật 3, 31, 32, 35, 39 (`rules.py`) | **Không đổi**: mọi phiếu vẫn vào kho con; ngăn đã tắt bị luật 3 chặn như mọi kho ngưng dùng |
| `warehouse_admin.create_site` | Mẫu mới (mục 2.2); gói gửi lên thiếu ngăn Dùng được thì máy thêm (màn không còn hiện ngăn này) |
| `warehouse_admin` thêm / sửa kho con | Luật mới, mức chặn: kho vật lý đã có ngăn Dùng được đang dùng thì không thêm ngăn Dùng được thứ hai, không đổi loại sang Dùng được, không bật lại ngăn Dùng được đã tắt. Câu báo: *Kho Dego Cần Thơ đã có chỗ hàng dùng được; hàng mọi loại mã nằm chung, phân biệt bằng Loại mã của mã hàng*. Không cho tắt hay xóa ngăn Dùng được đang dùng |
| `warehouse_admin.set_item_groups` | Bỏ lời gọi từ màn; hàm giữ lại tới CR dọn bảng |
| `catalog/warehouse_rules.py:warehouse_labels` | Ngăn Dùng được của kho vật lý thường ghi **tên kho vật lý** (*Dego Cần Thơ*); kho con khác giữ *Kho vật lý › Kho con*. Một chỗ sửa, mọi câu báo, màn danh sách phiếu, bản in, báo cáo theo |
| `stock_codes.SUB_TEMPLATES` | Theo mục 2.2 |

### 3.5. Bảng tồn và màn: `stock/stock_matrix.py`

| Hàm | Việc |
|---|---|
| `_match_product` | Tham số `product_group` (đang nhận số Loại mã hoặc chữ nhóm) tách thành hai: `item_role` (số Loại mã, nhận cả `0` *Chưa phân loại*) và `item_group` (chữ Phân loại); màn đổi theo cùng commit |
| `build_site_matrix` | Trả thêm khối `role_summary`: mỗi Loại mã một mục, cộng **Dùng được** theo đơn vị (khác đơn vị thì tách: *1.200 cái · 30 cuộn*), kèm danh sách Phân loại cũng cộng theo đơn vị; tính trên dòng đã lọc. Cột `subs` bỏ ngăn đã tắt không còn tồn; ngăn còn lại vẫn trả đủ, có `sub_kind` để màn đổi cột ngăn Dùng được thành *Tồn* |
| `_site_flags`, kpi | Giữ; màn tự ẩn phần Chờ kiểm khi kho không còn ngăn Chờ kiểm |
| `_total_rows`, `build_lookup`, `sub_rows` | Không đổi số; đã trả `item_role`, `group_name` |
| `serialize_sub` | Giữ khóa `item_group_ids`, `item_group_names` (rỗng) tới CR dọn bảng; `item_groups_of` không gọi nữa |

### 3.6. Báo cáo: `stock/report_service.py`

| Báo cáo | Việc |
|---|---|
| Chung | Bộ lọc mới `F_ROLE = Filter("item_role", "Loại mã", "select", options=ITEM_ROLE)` (kiểu `select` có sẵn, màn không phải sửa); `_product_filters` lọc `Product.item_role` như đang lọc `item_group` |
| KB03 Xuất nhập tồn | Thêm `F_ROLE`, cột Loại mã ở cách xem *Kho + thương hiệu + mã* và *Gộp theo mã*. Nhãn kho theo `warehouse_labels` mới nên dòng ngăn Dùng được ghi tên kho vật lý. Gộp theo kho vật lý và theo mã Misa giữ luật triệt tiêu chuyển trong nhóm |
| KB06 Cần đặt thêm | Thêm `F_ROLE`, cột Loại mã; số không đổi (đã dựng trên `stock_matrix`) |
| KB14 Bảng kê kế toán | Mặc định bỏ phiếu chuyển có kho đi và kho nhận **cùng một kho vật lý** (`column_of` của hai kho trùng), thay luật *cùng mã Misa*; ô lọc đổi tên *Hiện cả chuyển trong cùng kho vật lý*. Cột mã Misa đọc theo mục 3.7 |
| KB15, KB16 | Không đổi ở đợt này (lọc và cách xem theo Loại mã: mục 12) |
| KB02, KB05, KB07, KB08, KB12, KB13 | Không đổi (nhãn kho tự theo `warehouse_labels`) |

### 3.7. Mã Misa: `stock/misa_code.py`, `backend/scripts/kho_dien_ma_misa_kho_vat_ly.py`, `stock/opening_import.py`

- `effective_misa_code(warehouse, tree)`: **chỉ đọc mã của kho vật lý** chứa kho đó (kho vật lý thì chính nó); mã của kho con không
  đọc. Kho cũ chưa xếp (không cha cấp 1) đọc mã của chính nó như nay. Hai mã trống vẫn không coi là trùng.
- `plan_site_misa_fill`: xét mã của **mọi kho con** (gồm cả ngăn đã tắt sau mục 4) của kho vật lý trống mã; một mã duy nhất thì điền,
  nhiều mã thì *conflict* để kế toán chọn (câu mở 9.1). Script giữ cách chạy thử / `--apply`.
- `opening_import.prepare_warehouses`: đang ghi mã Misa trong tệp danh mục vào kho tìm được, kể cả khi đó là kho con; đổi sang ghi vào
  **kho vật lý** chứa kho đó (chỉ khi kho vật lý còn trống mã).
- Màn danh mục kho bỏ ô mã Misa ở kho con; API vẫn nhận.
- Thứ tự với việc đẩy mã: **không ràng buộc**. KB14 bỏ phiếu theo kho vật lý (mục 3.6) nên chưa điền mã chỉ làm cột mã Misa trống,
  không làm hiện sai phiếu.

### 3.8. Nạp tồn ban đầu và mức tối thiểu: `stock/opening_import.py`

- `plan_opening`: kho tìm được (theo mã, tên, mã Misa cũ như *KHO VTBB_DEGO CT*) là kho vật lý hoặc ngăn Dùng được, Chờ kiểm (kể cả
  ngăn đã tắt) → `usable_sub_of(kho vật lý)`; tên `XL_...` → ngăn Lỗi của kho vật lý đó. Kho vật lý không có ngăn cần thì báo lỗi dòng
  như nay.
- `apply_levels`: đã nhận mức ở kho vật lý (plan 261216 mục 7 điểm 11); không đổi.

### 3.9. Sửa giá ĐMH sau khi gộp: `stock/po_price_sync.py`

Phiếu nhập cũ trỏ ngăn thừa; hàng đã dời sang ngăn giữ. Nếu không sửa: phần chênh của hàng đã dời bị coi là *hàng đã chuyển đi* và vào
hết chi phí (hướng B), và phiếu điều chỉnh ngầm đặt ở ngăn đã tắt bị luật 3 chặn (*đang ngưng dùng*). Sửa: mọi chỗ đang so
`warehouse_id == doc.warehouse_id` đổi sang `warehouse_id IN merged_sub_ids(doc.warehouse_id)`:

| Hàm | Việc |
|---|---|
| `_sync_doc` (khóa dòng tồn của phiếu nhập, quanh dòng 350) | Khóa dòng tồn theo tập ngăn gộp, không chỉ `doc.warehouse_id` |
| `_sum_clamped_by_key` (quanh dòng 182) | Lọc phiếu điều chỉnh theo tập ngăn gộp; khóa gộp theo ngăn giữ |
| `_sum_receipt_qty_by_key` (quanh dòng 212) | Lọc phiếu nhập theo tập ngăn gộp; khóa gộp theo ngăn giữ |
| `_is_own_row` | So `row.warehouse_id` trong tập ngăn gộp |
| Nơi đặt kho phần vào chi phí (`out.setdefault(doc.warehouse_id, ...)` trong `_split`) | Dùng `resolve_active_sub(doc.warehouse_id)` |

### 3.10. Script xếp kho ba cấp cho prod: `backend/scripts/kho_ba_cap_ghi.py`

Prod chưa chạy ba cấp. Sửa để chạy prod ra mô hình mới, phần gộp để cho script gộp (một chỗ duy nhất làm việc dời tồn và tắt ngăn):

1. Bước 3, 4 (kho cũ thành kho con): **như nay**, mọi kho cũ thường thành ngăn Dùng được **còn bật**; không đổi tên theo
   `RENAME_BY_PREFIX` nữa.
2. Bước 5 (mẫu): theo `SUB_TEMPLATES` mới; chỉ thêm ngăn Dùng được khi kho vật lý chưa có ngăn Dùng được nào.
3. Bỏ bước 6 (gắn phân loại hàng) và đoạn in *hàng nằm sai kho con* cuối script.
4. Ngay sau `kho_ba_cap_ghi.py --apply`, chạy `kho_gop_ngan_dung_duoc.py` (mục 4): chọn ngăn giữ, dời tồn sổ kho (nếu kho cũ đã bật
   sổ), đổi chỗ trỏ, tắt ngăn thừa. Tồn Thu mua cũ (`tab_inventory`) không đụng: vào sổ kho qua nạp tồn ban đầu, đi vào ngăn Dùng được
   theo mục 3.8.
5. Bài kiểm `test_kho_ba_cap_chay_lai_cr810.py` phải vẫn đạt (chạy lại không đổi gì).

### 3.11. Giao diện: `frontend-v2/src/modules/inventory`

| Chỗ | Việc |
|---|---|
| `components/site-stock-panel.tsx` | Cột ngăn Dùng được đổi tiêu đề thành **Tồn**, không có nút chọn riêng; dải nút kho con chỉ còn Lỗi, Hủy, Giữ hộ; thêm cột Loại mã, Phân loại; dòng gom từ `role_summary` (bấm một Loại mã hay Phân loại là lọc); lọc Phân loại; ẩn ô *Chỉ mã chờ kiểm* và phần chờ kiểm của ô số khi kho không có ngăn Chờ kiểm; sửa chú thích bảng |
| `components/stock-matrix-filter-bar.tsx`, `hooks/use-stock-matrix-filters.ts` | Nhãn *Nhóm hàng* đổi *Loại mã*, thêm *Chưa phân loại*; thêm ô Phân loại; gửi `item_role`, `item_group` |
| `pages/total-stock-page.tsx`, `pages/stock-lookup-page.tsx` | Cột *Nhóm hàng* đổi *Phân loại*, thêm cột Loại mã; bỏ lựa chọn Chờ kiểm ở ô cách xem kho con |
| `pages/stock-item-page.tsx` | Danh sách kho con của mã: ngăn Dùng được hiện tên kho vật lý, không huy hiệu loại kho con; ngăn đã tắt không hiện |
| `components/site-info-cards.tsx` | Thẻ kho con bỏ ngăn Dùng được (và ngăn đã tắt); còn Lỗi, Hủy, Giữ hộ |
| `components/internal-move-dialog.tsx` | Ô kho con đi / đến: ngăn Dùng được ghi tên kho vật lý; không liệt kê ngăn đã tắt, ngăn Chờ kiểm đã tắt |
| `components/sub-warehouse-editor.tsx`, `utils/sub-warehouse-draft.ts`, `components/site-form-dialog.tsx` | Mẫu kho con mới; ẩn ngăn Dùng được; loại chọn được: Lỗi, Hủy, Giữ hộ; bỏ ô *Nhận phân loại hàng*, ô mã Misa kho con; bảng mẫu trong hộp tạo kho theo mẫu mới |
| `components/stock-doc-line-fields.tsx`, `utils/receipt-route.ts`, `components/receipt-route-summary.tsx` | Ô Tình trạng chỉ Dùng được / Lỗi (giữ cách hiện giá trị cũ khi phiếu đang mang tình trạng khác); giữ cột *Vào kho con* (hiện tên kho vật lý hoặc *Lỗi*), thêm cột chỉ xem Loại mã; dòng gom theo Loại mã và dòng Lỗi |
| `components/receipt-record-dialog.tsx` | Ô Tình trạng như trên |
| `components/transit-receive-dialog.tsx` | Ô *Kho con nhận* tự chọn ngăn Dùng được, ẩn khi kho đến chỉ có một ngăn nhận được |
| `utils/warehouse-label.ts` | Cùng luật với `warehouse_labels` (ngăn Dùng được ghi tên kho vật lý) |
| `config/sub-warehouse-kind-style.ts` | Thứ tự loại dùng ở màn tạo: bỏ Dùng được, Chờ kiểm |
| `components/stock-report-filter-bar.tsx` | Nhãn ô *Hiện cả chuyển cùng mã Misa* của KB14 theo tên mới (mục 3.6) nếu màn viết tay nhãn |

### 3.12. Chỗ KHÔNG cần đổi

Sổ kho và tồn (`posting_service.py`, bảng `tab_stock_ledger`, `tab_stock_balance`), luật 3, 31, 32, 35, 39, tách phiếu nhập và hủy cả
nhóm (`receipt_split_service.py`, `posting_service._cancel_once`), duyệt phiếu (`approval_bridge.py`), chuyển hai bước và nhận hàng
(`transit_service.py` trừ mục 3.3), chuyển hủy (`scrap_service.py`), phạm vi thủ kho (`scope_guard.py`, gán thủ kho đã ở kho vật lý),
mẫu in (`print_service.py`, nhãn theo `warehouse_labels`), Kho tổng gom theo kho vật lý, migration, sổ Thu mua cũ (`tab_inventory`,
`tab_inventory_move`, `tab_goods_receipt`). Phần Sản phẩm: không đổi mã; chỉ điền dữ liệu cột Loại mã (mục 5).

## 4. Dời dữ liệu local và dev

### 4.1. Số liệu hiện có

| Nơi | Kho vật lý | Ngăn Dùng được | Tồn ở ngăn Dùng được | Chờ kiểm |
|---|---|---|---|---|
| Local (đọc 16/12) | 22 (gồm Đang vận chuyển, Kho cảng) | 27; Dego Cần Thơ 4 (NL_DEGO, VTBB_DEGO, BTP_DEGO, TP_DEGO), Kho Lab Dego 4, mỗi kho còn lại 1 | 15 dòng: VTBB_DEGO 14, TP_DEGO 1 | 3 ngăn không tồn (Dego Cần Thơ, Kho Lab Dego, Kho cảng); KHOLABDEGOQ có chỗ trỏ: 2 lần giao, 1 dòng `tab_inventory` |
| Dev (chủ dự án báo 16/12) | 21 | 39; Dego Cần Thơ 6, Kho Lab Dego 6, Agama 3, Pesticidex 3, vài kho 2 | 40 dòng ở 7 ngăn | 1 ngăn, trống |

Chỗ trỏ tới ngăn Dùng được trên local: dòng ĐMH (`tab_po_item.warehouse_code`) 72 dòng, lần giao 70 (1 trỏ VTBB_DEGO), phiếu nháp 1
(TP_DEGO), mức tối thiểu 0, gán thủ kho 0 (đã ở kho vật lý), phân loại hàng của kho con 140 dòng.

### 4.2. Script `backend/scripts/kho_gop_ngan_dung_duoc.py`

Mặc định **chỉ in**; `--apply` mới ghi; `--site <mã>` chạy một kho vật lý. Ghi qua ORM, mỗi kho vật lý một giao dịch (một kho lỗi thì
lùi kho đó, in lý do, chạy tiếp kho khác). Người ghi: id 1. DB dev phải hỏi chủ dự án trước khi `--apply`. **Chạy lại được**: lần sau
chỉ làm phần còn thiếu.

**Ngăn xét**, ở mỗi kho vật lý thường (không xét Đang vận chuyển, Kho cảng):

- *Ngăn giữ*: ngăn Dùng được đang dùng duy nhất; có nhiều thì chọn ngăn có nhiều chỗ trỏ nhất (dòng tồn khác 0 + phiếu + dòng ĐMH,
  lần giao, dòng YCMH), bằng nhau thì `sort_order` rồi id nhỏ. Local: Dego Cần Thơ giữ VTBB_DEGO, Kho Lab Dego giữ KHOLABDEGO1. Mã giữ
  nguyên; **tên đổi thành tên kho vật lý**, tên cũ của ngăn giữ và của các ngăn thừa chép vào `alias` (mục 11.2 điểm 3). Chọn tên kho
  vật lý chứ không phải *Dùng được*: tên ngăn chép vào cột chữ `warehouse` của dòng YCMH, báo cáo, tệp Excel và dùng để tra tên ra mã;
  *Dùng được* trùng nhau ở mọi kho vật lý nên tra tên ra sai kho, còn tên kho vật lý chỉ một kho có và khớp nhãn màn hình.
- *Ngăn thừa*: mọi ngăn Dùng được và Chờ kiểm khác ngăn giữ, **đang dùng hoặc đã tắt mà còn tồn hay còn chỗ trỏ**.

Các bước:

1. **Kiểm chặn trước khi ghi** (mục 4.3): ca nào không tự xử được thì bỏ kho đó, in ra.
2. **Dời tồn bằng phiếu**, không sửa thẳng sổ: mỗi (ngăn thừa, công ty) một phiếu chuyển kiểu *ghi nhận nội bộ*
   (`TransferKind.INTERNAL`, loại nhập xuất `REASON_TRANSFER`), **`is_auto = True`**, ngày hôm nay, ghi chú *Gộp ngăn Dùng được
   (bao-CR-810)*; mỗi dòng tồn `qty > 0` một dòng phiếu đủ khóa (mã, thương hiệu, tình trạng, lô, chủ hàng), đủ số lượng. Lập bằng
   `doc_service.create_doc`, chỉnh dòng theo mục 4.3 ca 1 và 2, xác nhận bằng `posting_service.post_stock_doc(acknowledged=True,
   enforce_maker_checker=False, retry=False)` như `controller.internal_move`. Ngăn thừa đã tắt thì bật tạm trong giao dịch để luật 3 cho
   qua, xác nhận xong tắt lại (cùng giao dịch, không ai thấy trạng thái giữa). Giá trị đi theo bình quân nên ngăn thừa về đúng 0 cả số lẫn
   tiền.
3. **Giữ ngày nhập**: phiếu gộp làm `last_in_date` của dòng tồn đích thành ngày gộp (`posting_service._write`, quanh dòng 757), làm sai
   *số ngày nằm* KB15 và tuổi tồn KB07. Script đặt lại `last_in_date` của dòng tồn đích = ngày lớn hơn giữa giá trị của dòng đích trước
   phiếu và của dòng nguồn (cột chỉ để hiện, không phải sổ; cùng giao dịch).
4. **Phiếu nháp**: đổi kho qua đường cập nhật phiếu `doc_service.update_doc` (để `apply_sub_conditions`, `route_via_transit` chạy lại),
   không sửa thẳng cột. Phiếu **nhập** nháp **lập tay** ở ngăn thừa đặt `warehouse_id` về **kho vật lý** (máy tách lúc xác nhận ở màn).
   Phiếu nhập **máy sinh** (`is_auto`, `po_sync_mode` = 3 theo ĐMH, hoặc đã gắn dòng phần chênh) đặt về **ngăn giữ**:
   `po_receipt_sync._run_round` xác nhận thẳng bằng `post_stock_doc`, không qua bước tách, nên ở kho vật lý luật 3 chặn mãi. Phiếu khác
   đặt về ngăn giữ. Phiếu chuyển nháp giữa hai ngăn sẽ gộp (kho đi trùng kho đến sau khi gộp): in cảnh báo.
5. **Đổi chỗ trỏ theo mã** (`warehouse_code`), chỉ ở chỗ chưa vào sổ Thu mua:
   - `tab_po_delivery.warehouse_code`: chỉ lần giao **chưa nhận** (`received_qty = 0`, không có `InventoryMove` `ref_type = gr` của lần
     giao đó). Lần giao đã nhận giữ mã cũ: `delivery_service._post_received_delivery` chạy lại sẽ gọi `inventory.apply_delivery` với mã
     mới và dời dòng `InventoryMove` sang khóa kho khác, làm trôi tồn Thu mua.
   - `tab_po_item.warehouse_code`: chỉ khi dòng ĐMH không có lần giao đã nhận nào **dựa vào mã của dòng** (lần giao đã nhận mà mã lần
     giao trống, vì `_post_received_delivery` lấy `d.warehouse_code or it.warehouse_code`).
   - `tab_purchase_request_item.warehouse_code` **và** cột chữ `warehouse`, đổi cùng nhau qua `purchase_request/warehouse_ref.py`
     (`WarehouseCatalog`, `sync_line_warehouse`).
   - `tab_po_receipt_delta.warehouse_code`: dòng chưa xử lý.
   - Chỗ còn mã cũ (lần giao đã nhận, sổ Thu mua, phiếu đã xác nhận) đọc qua `resolve_active_sub` (mục 3.2).
   - Mức tối thiểu và gán thủ kho còn sót ở ngăn thừa: dời lên kho vật lý (trùng khóa thì giữ dòng ở kho vật lý, in ra).
   - **Không đổi**: `tab_inventory`, `tab_inventory_move`, `tab_goods_receipt`, phiếu đã xác nhận, đã hủy, sổ kho.
6. **Tắt ngăn thừa**: `is_active = 0`, không xóa (phiếu cũ, sổ kho vẫn trỏ id).
7. Không xóa `tab_warehouse_item_group` (bảng không còn đọc).
8. **Ghi vết**: in JSON ra **stdout** (giữa hai dòng `=== GHI VẾT ===`), **mỗi kho một khối, in ngay sau khi kho đó commit**: ngăn giữ,
   ngăn thừa, id phiếu gộp, tên và `alias` cũ của ngăn giữ, mọi chỗ trỏ đã đổi kèm giá trị cũ. Một kho lỗi bất kỳ (kể cả kẹt khóa,
   máy trả 409 chứ không phải lỗi chặn của script) thì lùi kho đó, in lý do, chạy tiếp kho khác; vết của các kho đã ghi không mất. Người chạy chuyển hướng stdout vào tệp **trên máy** (local: `docker compose exec -T api python
   scripts/kho_gop_ngan_dung_duoc.py --apply > D:/tmp/kho_gop_<ngày>.log`; dev: tệp trong thư mục người chạy trên VPS, ngoài container).
   Không ghi tệp trong `/tmp` của container (mất khi dựng lại container; `/repo` chỉ đọc).

Bảng in khi chạy thử: kho vật lý, ngăn giữ, ngăn thừa, số dòng tồn sẽ dời (số lượng, giá trị theo công ty), dòng sẽ chỉnh tình trạng
hay đi Giữ hộ, số chỗ trỏ sẽ đổi theo từng bảng, kho bị bỏ và lý do.

### 4.3. Kiểm chặn trước khi ghi

| Ca | Vì sao chặn | Cách xử lý |
|---|---|---|
| 1. Tình trạng của dòng tồn khác tình trạng máy suy theo kho đi | `doc_service.apply_sub_conditions` (quanh dòng 406) ép `condition` của dòng chuyển theo loại ngăn đi (Dùng được → Bình thường, Chờ kiểm → Chờ kiểm) nên dòng tồn Lỗi / Thu hồi nằm sai ngăn không khớp khóa, báo tồn âm | Script tự xử: sau `create_doc`, đặt `condition` của dòng phiếu theo dòng tồn và `to_condition` = Bình thường (hàng Lỗi thì `to_condition` = Lỗi và **kho đến là ngăn Lỗi** của kho vật lý, phiếu riêng); `apply_sub_conditions` chỉ chạy lúc lưu, không chạy lúc xác nhận. Kho không có ngăn Lỗi: bỏ kho, in ra |
| 2. Chủ hàng khác (khách, nơi gia công) ở ngăn Dùng được / Chờ kiểm | Luật 31 chặn hàng của người khác vào kho con không phải Giữ hộ | Script tự xử: dòng đó vào phiếu riêng có kho đến là **ngăn Giữ hộ** của kho vật lý. Kho không có ngăn Giữ hộ: bỏ kho, in ra; người phụ trách thêm ngăn Giữ hộ ở màn 4 rồi chạy lại |
| 3. Mã phí / dịch vụ, mã đã tắt ô *Hàng tồn kho*, mã chưa có đơn vị tính | Luật 4 chặn dòng | Bỏ kho, in mã; người phụ trách sửa mã ở màn Sản phẩm (gắn đơn vị, bật lại ô *Hàng tồn kho* nếu mã còn tồn thật) rồi chạy lại. Script không tự sửa mã |
| 4. Đơn vị tồn của mã đổi so với dòng tồn | Luật 4 (đơn vị đổi sau khi lập phiếu) không xảy ra vì phiếu lập và xác nhận cùng giao dịch; nếu `resolve_stock_unit` không ra đơn vị thì như ca 3 | Như ca 3 |
| 5. Dòng tồn `qty = 0` mà `value` khác 0 | Không dời được giá trị bằng phiếu chuyển | Bỏ kho, in ra; người phụ trách xử bằng phiếu điều chỉnh giá trị |
| 6. Tháng của ngày gộp đã chốt sổ ở ngăn thừa hoặc ngăn giữ | Luật 8 chặn | Bỏ kho, in ra (chỉ xét tháng của ngày gộp) |
| 7. Ngăn thừa là kho đi của phiếu gửi chưa nhận xong | Hủy phiếu gửi về sau trả hàng vào ngăn tắt | In cảnh báo, vẫn gộp; chạy lại script sau khi chuyến đã nhận xong hoặc đã hủy (mục 4.5) |

### 4.4. Thứ tự chạy (local trước, dev sau) và kiểm sau khi chạy

1. Sao lưu DB (dev: `mysqldump` DB dev riêng, theo luật VPS 2).
2. `kho_gop_ngan_dung_duoc.py` chạy thử, đọc bảng; chủ dự án gật trên dev.
3. `kho_gop_ngan_dung_duoc.py --apply`, lưu ghi vết.
4. `kho_dien_ma_misa_kho_vat_ly.py` (bản mới mục 3.7) chạy thử; kho *conflict* chờ kế toán chọn; `--apply` các kho *fill*.
5. `kho_dien_loai_ma_theo_phan_loai.py` (mục 5) chạy thử rồi `--apply`.
6. Đẩy mã mới (gói máy chủ + giao diện). Mã mới chạy được cả khi chưa gộp (lấy ngăn Dùng được đầu tiên), nên không có thứ tự bắt buộc
   giữa bước 6 và các bước dữ liệu; khuyên làm liền nhau trong một buổi.

Kiểm sau khi chạy (script tự so và in):

- Mỗi kho vật lý thường đúng **một** ngăn Dùng được đang dùng; không còn ngăn Chờ kiểm đang dùng ở kho vật lý thường.
- Ngăn đã tắt: mọi dòng tồn `qty = 0`, `value = 0`.
- **Tổng theo kho vật lý không đổi**: tổng số lượng, giá trị theo (kho vật lý, công ty, mã, thương hiệu, tình trạng, lô, chủ hàng) trước
  và sau lệch 0.
- **Sổ khớp tồn**: với mọi dòng tồn của kho vật lý đã gộp, tổng `qty`, `amount` của sổ kho theo khóa dòng tồn bằng `qty`, `value`.
- Không còn lần giao chưa nhận, dòng YCMH, phần chênh chưa xử lý, phiếu nháp trỏ ngăn đã tắt.
- Màn kho *Dego Cần Thơ* trên dev: cột Tồn bằng tổng các cột cũ; KB03 gộp theo kho vật lý trong ngày chạy không có dòng nhập / xuất do
  phiếu gộp.

### 4.5. Hàng quay về ngăn đã tắt (hủy phiếu cũ)

Hủy một phiếu xuất / chuyển cũ có kho đi là ngăn thừa sinh phiếu hủy trả hàng về ngăn đã tắt (phiếu hủy miễn luật 3), hàng nằm đó không
ai thấy trên màn. **Chọn: chạy lại script gộp**, không thêm luật chặn. Lý do: luật chặn hủy làm kẹt việc sửa sai đúng lúc cần; script đã
nhận ngăn đã tắt còn tồn nên chạy lại là gom hết. Canh: bước chạy thử của script in *ngăn đã tắt còn tồn*; Điều phối chạy thử mỗi tuần
trên dev tới khi lên prod, và một lần ngay trước khi lên prod.

### 4.6. Đường lùi

- Trước bước 3 của mục 4.4: không có gì để lùi.
- Sau khi gộp: hủy các phiếu gộp (đọc id trong ghi vết) bằng `posting_service` hủy phiếu với `allow_auto=True` (phiếu `is_auto` miễn
  luật bốn mắt ở `four_eyes_cancel_error`); tồn về ngăn cũ; bật lại ngăn thừa và trả các chỗ trỏ, tên và `alias` của ngăn giữ theo giá
  trị cũ trong ghi vết (lệnh tay hoặc script nhỏ, mục 12).
- Đường lùi **không đặt lại `last_in_date`**: dòng tồn ở ngăn giữ giữ ngày đã đặt ở bước 3; dòng tồn về lại ngăn cũ mang ngày của phiếu
  hủy (tuổi tồn KB07, số ngày nằm KB15 của các dòng đó tính lại từ ngày lùi).
- Local, dev có bản sao lưu: chưa có phiếu mới sau lần gộp thì lùi DB từ bản sao lưu là gọn nhất.

## 5. Script điền Loại mã

Script `backend/scripts/kho_dien_loai_ma_theo_phan_loai.py`; mặc định chỉ in, `--apply` mới ghi; ghi qua ORM theo lô 500 mã (bộ đồng bộ
`before_flush` của `tab_product` và nhật ký thay đổi chạy như mọi đường ghi khác).

| Phân loại (chữ `item_group`, so không phân biệt hoa thường, bỏ khoảng trắng đầu cuối) | Loại mã điền | Số mã loại 0 trên local |
|---|---|---|
| Nhãn, Nhãn Thùng, Thùng, Chai, Nắp, Hộp, Can, Nhãn Phụ, Bao, Túi, ICARE | Bao bì (`PACKAGING` = 1) | 6.376 (Nhãn 4.032, Nhãn Thùng 1.107, Thùng 319, ICARE 304, Chai 269, Nắp 186, Hộp 64, Can 34, Nhãn Phụ 32, Bao 15, Túi 14) |
| NL | Nguyên liệu (`MATERIAL` = 2) | 0 (381 mã NL đã là 2; bộ đồng bộ sản phẩm vẫn ép NL về 2) |
| NDT, Cóc, Xô, Lon, Tem, Seal, Bồn, Băng keo, Vật tư (chốt 17/12) | 1 Bao bì | 59 |
| Còn lại | để trống (0), in danh sách | 7 mã trống Phân loại |

- Chỉ ghi mã đang `item_role = 0`; mã đã có Loại mã khác 0 không đụng (kể cả khi lệch bảng, chỉ in ra).
- Chữ `item_group` trống mà có `item_group_id` thì lấy tên phân loại theo id rồi so bảng.
- Tài sản, công cụ dụng cụ: không thêm (để sau).
- In: mỗi Phân loại một dòng (số mã, sẽ điền gì), danh sách Phân loại chưa ánh xạ kèm số mã, tổng.
- Lọc mặc định của Thu mua (duoc-CR-809) chỉ hiện loại mã 0, 1, 2: điền Bao bì (1), Nguyên liệu (2) **không** làm mã nào biến khỏi màn
  Thu mua, công cụ AI, số đếm trang chủ, xuất Excel.
- Cột thuộc phần Sản phẩm (anh Được): **báo anh Được và chủ dự án trước khi chạy prod**; dev và local chạy được ngay sau khi chủ dự án gật.

## 6. Bài kiểm

Chỉ chạy bài của phần vừa sửa (luật phạm vi kiểm tối thiểu); pytest trong container `api`, `--timeout=120`.

**Bài mới** `test/backend/test_rut_gon_kho_con_cr810.py`:

- Tạo kho vật lý nhà máy: ra đúng Dùng được, Lỗi, Hủy; gói gửi thiếu Dùng được thì máy thêm.
- Thêm ngăn Dùng được thứ hai, đổi loại sang Dùng được, bật lại ngăn Dùng được đã tắt: 400 đúng câu; tắt ngăn Dùng được đang dùng: 400.
- `route_receipt_line`: mã bao bì, mã nguyên liệu, mã chưa phân loại đều vào một ngăn; Lỗi vào ngăn Lỗi; Chờ kiểm khi không có ngăn Chờ
  kiểm vào ngăn Dùng được.
- `resolve_active_sub`: ngăn Dùng được đã tắt và ngăn Chờ kiểm đã tắt đều ra ngăn giữ; ngăn Lỗi giữ nguyên.
- Phiếu nhập ở kho vật lý có mã NL, mã bao bì, một dòng Lỗi: ra hai phiếu (Dùng được, Lỗi).
- `warehouse_labels`: ngăn Dùng được ghi tên kho vật lý, ngăn Lỗi ghi *Kho › Lỗi*.
- Màn kho vật lý: `role_summary` cộng đúng theo Loại mã, Phân loại, đơn vị; lọc `item_role=0`, `item_role=1`, `item_group=Nhãn`.
- KB14: bỏ phiếu chuyển sang Lỗi cùng kho vật lý kể cả khi hai kho chưa có mã Misa; giữ phiếu chuyển giữa hai kho vật lý cùng mã.
- Sửa giá ĐMH sau khi gộp: phiếu nhập cũ ở ngăn đã tắt, hàng đã dời; tăng rồi giảm giá thì phần chênh vào dòng tồn ở ngăn giữ, phần kẹp
  và số nhận cộng đúng theo tập ngăn gộp, không vào chi phí, không bị luật 3 chặn.
- Nhận theo ĐMH: lần giao đã nhận mang mã ngăn đã tắt, ghi lần nhận mới vào ngăn giữ.
- Nạp tồn: tên kho cũ *VTBB_DEGO* (ngăn đã tắt), mã Misa cũ, `XL_...` vào đúng ngăn; `prepare_warehouses` ghi mã Misa vào kho vật lý.
- Script gộp: chạy thử không ghi; `--apply` dời tồn bằng phiếu `is_auto`, tổng theo kho vật lý không đổi, sổ khớp tồn, giữ
  `last_in_date`; dòng Lỗi ở ngăn Dùng được đi ngăn Lỗi, dòng chủ hàng khác đi ngăn Giữ hộ; đổi lần giao chưa nhận, không đổi lần giao đã
  nhận; đổi YCMH cả mã lẫn chữ; phiếu nhập nháp về kho vật lý qua `update_doc`; tắt ngăn thừa, ngăn Chờ kiểm; chạy lại không làm gì;
  hủy một phiếu xuất cũ trả hàng về ngăn tắt rồi chạy lại thì gom về ngăn giữ; kho có mã không quản tồn bị bỏ và in lý do; hủy phiếu gộp
  với `allow_auto` trả tồn về như cũ.
- Script điền Loại mã: chạy thử không ghi; `--apply` chỉ đổi mã loại 0 có Phân loại trong bảng; in Phân loại chưa ánh xạ.

**Bài đang có phải sửa** (thêm dòng lý do trong bài):

| Tệp | Vì sao |
|---|---|
| `test_nhap_tu_xep_kho_con_cr810.py` | `test_tach_ba_kho_con_nguyen_lieu_bao_bi_loi` đang chờ ba phiếu Nguyên liệu, Bao bì, Lỗi; fixture gắn phân loại cho NM1, NM2 |
| `test_kho_ba_cap_cr810.py` | `test_tao_kho_vat_ly_theo_mau...` chờ loại `[1, 1, 1, 1, 2, 3, 5]`; `test_kho_con_co_phieu_khoa_ma_loai...` thêm kho con *Phụ liệu* loại Dùng được |
| `test_ra_lai_phan_a_cr810.py` | Hai bài gợi ý kho con theo chữ phân loại và theo ngăn đang có tồn: bỏ, thay bằng bài một ngăn |
| `test_doi_ton_chua_thuong_hieu_cr810.py` | Chọn kho con theo `WarehouseItemGroup` |
| `test_bao_cao_kho_cum_d_cr810.py` | KB03 gộp theo mã Misa, KB14 đổi luật bỏ phiếu (cùng kho vật lý), script điền mã Misa (đang dựng mã ở kho con) |
| `test_kho_ton_ban_dau.py` | Tìm kho theo mã Misa ở kho con |
| `test_kho_ba_cap_chay_lai_cr810.py` | Theo `kho_ba_cap_ghi.py` mới |
| Chạy lại, chờ đạt không sửa | `test_thu_kho_kho_vat_ly_cr810.py`, `test_kho_nhan_he_thong_cr810.py`, `test_pham_vi_cua_minh_theo_kho_cr810.py`, `test_chuyen_hai_buoc_cr810.py`, `test_chuyen_huy_cr810.py`, `test_gia_kho_theo_dmh_cr810.py` và các vòng `vong2` đến `vong8`, `test_the_kho_tien_dieu_chinh_cr810.py`, `test_kho_danh_muc.py`, `test_nhan_hang_theo_kho_cr810.py`, `test_ycmh_dong_luu_ma_kho_cr759.py` |

**Vitest** (`frontend-v2/src/modules/inventory`): sửa `site-stock-panel.test.tsx`, `sub-warehouse-editor.test.tsx`,
`site-form-dialog.test.tsx`, `receipt-route-summary.test.tsx`, `stock-doc-line-fields.test.tsx`, `receipt-record-dialog.test.tsx`,
`transit-receive-dialog.test.tsx`, `internal-move-dialog.test.tsx`, `utils/sub-warehouse-draft.test.ts`, `utils/receipt-route.test.ts`,
`utils/warehouse-label.test.ts`, `utils/site-stock.test.ts`, `config/sub-warehouse-kind-style.test.ts`; chạy lại
`pages/stock-matrix-pages.test.tsx`. Thêm bài dòng gom Loại mã và ô lọc Phân loại.

## 7. Khác với cách làm hiện tại và điểm tự quyết

### 7.1. Khác với cách làm hiện tại (phòng xác nhận)

| Việc | Đang làm (sổ, sheet, Misa) | Sau đợt này |
|---|---|---|
| Kho bao bì và kho nguyên liệu ở Cần Thơ | Bốn kho riêng trên Misa (*KHO NL_DEGO CT*, *KHO VTBB_DEGO CT*, *KHO BTP_DEGO CT*, *KHO TP_DEGO CT*) | ERP một kho *Dego Cần Thơ*, chia bằng Loại mã của mã hàng; bên Misa phải gộp hoặc chọn một mã (câu mở 9.1) |
| Đổi một mã từ loại này sang loại khác | Lập phiếu chuyển kho trên Misa | Sửa Loại mã của mã ở màn Sản phẩm, không phiếu |
| Hàng mới về chưa kiểm | Ghi tạm trên sheet | Nhập thẳng Dùng được hoặc Lỗi; chưa có trạng thái chờ kiểm trên ERP |

### 7.2. Điểm tự quyết (A1, 16/12/2026)

| Điểm | Đã chọn | Nếu đổi thì sửa gì |
|---|---|---|
| Ngăn Dùng được ở mức dữ liệu | Giữ là một kho con cấp 2 (ẩn), không cho kho vật lý mang tồn | Muốn tồn nằm thẳng ở kho vật lý: sửa luật 3, `balance_bucket`, `stock_matrix`, sổ kho; việc lớn, không nên |
| Ngăn giữ khi gộp | Nhiều chỗ trỏ nhất, rồi `sort_order`, id; tên, mã giữ nguyên | Hằng số chọn trong script; hoặc tham số `--keep <mã>` |
| Chỗ làm việc tắt ngăn | Chỉ script gộp tắt ngăn (kể cả trên prod sau `kho_ba_cap_ghi.py`) | Cho `kho_ba_cap_ghi.py` tắt luôn: phải chép phần dời tồn vào đó |
| Chặn ngăn Dùng được thứ hai | Chặn ở mã (`warehouse_admin`), không đặt khóa duy nhất trong DB (MySQL không có chỉ mục có điều kiện gọn) | Thêm cột sinh + khóa duy nhất bằng migration |
| Bảng phân loại hàng của kho con | Giữ, không đọc; xóa ở CR dọn | Xóa ngay: migration bỏ bảng, bỏ `set_item_groups`, `item_groups_of`, khóa `item_group_ids` |
| Chờ kiểm khi không còn ngăn | Hàng tình trạng Chờ kiểm / Thu hồi (chuyến hàng cũ, API) vào ngăn Dùng được, máy ghi tình trạng thường | Muốn chặn: trả lại 400 ở `route_receipt_line`, `_need_sub` |
| Chờ kiểm của Kho cảng | Giữ (kho hệ thống) | Thêm Kho cảng vào phần *ngăn xét* của mục 4.2 |
| Dòng gom đầu màn kho | Cộng phần **Dùng được** (không gồm Lỗi, Hủy, Giữ hộ), tách theo đơn vị | Đổi sang *Tồn tại kho* (gồm Lỗi): đổi trường cộng trong `role_summary` |
| Mã Misa | Chỉ đọc ở kho vật lý; cột của kho con giữ để nạp tồn tìm theo tên cũ | Cho kho con Lỗi / Hủy mang mã riêng: trả lại nhánh *mã của chính nó* trong `effective_misa_code` |
| KB14 bỏ phiếu nào | Phiếu chuyển trong cùng kho vật lý | Quay lại luật *cùng mã Misa*: đổi điều kiện trong `build_accounting` |
| Mã kho ở sổ Thu mua và lần giao đã nhận | Không đổi; đọc qua `resolve_active_sub` | Đổi luôn: phải dời cả `InventoryMove`, `tab_inventory` (dễ trùng khóa) |
| Hàng quay về ngăn tắt khi hủy phiếu cũ | Chạy lại script gộp (mục 4.5) | Thêm luật chặn hủy phiếu có kho đi là ngăn đã tắt |
| `last_in_date` sau phiếu gộp | Script đặt lại theo ngày của dòng nguồn | Bỏ bước 3 mục 4.2 và ghi là giới hạn đã biết (KB07, KB15 tính tuổi từ ngày gộp) |
| Phân loại NL NK, NL Icare, NL Nhập khẩu (PL014, PL015, PL070) | Không thêm vào bảng ánh xạ (hiện 0 mã dùng chữ đó) | Thêm ba dòng vào bảng của script |
| Ghi Loại mã | Qua ORM, có nhật ký thay đổi từng mã | Ghi SQL thẳng: nhanh hơn nhưng mất nhật ký, cấm với chữ tiếng Việt |

## 8. Xong khi, khối lượng, chia việc

### 8.1. Xong khi

- Local và dev: mọi kho vật lý thường có đúng một ngăn Dùng được đang dùng, không còn ngăn Chờ kiểm đang dùng; tổng tồn theo kho vật lý
  trước và sau bằng nhau; sổ khớp tồn; ngăn đã tắt không còn tồn.
- Không còn lần giao chưa nhận, YCMH, phiếu nháp trỏ ngăn đã tắt (truy vấn đếm bằng 0); lần nhận mới trên lần giao đã nhận mang mã cũ vào
  đúng ngăn giữ.
- Màn *Dego Cần Thơ* trên dev: một cột Tồn; dòng gom Loại mã → Phân loại đúng số với bảng; lọc Loại mã, Phân loại chạy.
- Tạo kho vật lý mới ra đúng mẫu mới; thêm ngăn Dùng được thứ hai bị chặn.
- Phiếu nhập, hộp nhận ĐMH: ô Tình trạng hai lựa chọn; mã bao bì và mã nguyên liệu vào cùng một chỗ; dòng Lỗi tách phiếu như nay.
- Loại mã: local và dev còn 0 mã loại 0 thuộc 11 Phân loại bao bì; danh sách 66 mã chưa ánh xạ đã gửi chủ dự án.
- KB14 không hiện phiếu chuyển trong cùng kho vật lý; cột mã Misa lấy ở kho vật lý.
- Sửa giá một ĐMH có phiếu nhập trước khi gộp chạy được, phần chênh vào dòng tồn ở ngăn giữ.
- Bài kiểm mục 6 đạt; typecheck, lint, ruff, `python backend/scripts/kiem_tai_lieu.py` 0 lỗi mới; rà mã độc lập nhận; soát màn trên dev.

### 8.2. Khối lượng ước

| Gói | Nội dung | Ước |
|---|---|---|
| Máy chủ | Mục 3.1 đến 3.10 (thêm ba hàm cây kho, `po_price_sync` bốn chỗ, các lối đọc mã kho cũ), bài kiểm máy chủ | 2 ngày |
| Giao diện | Mục 3.11, vitest | 1,5 ngày |
| Dữ liệu | Script gộp (bảy ca kiểm chặn, ghi vết, chạy lại được), script Loại mã, sửa script Misa, chạy local rồi dev, kiểm sau khi chạy | 1,5 ngày |
| Tài liệu | Mục 10 | 0,5 ngày |

Tổng khoảng 5,5 ngày công (bản 0.1: 4,5 đến 5); tăng ở script gộp và `po_price_sync`, giảm ở báo cáo (KB07, KB15, KB16 để sau) và
script lùi.

### 8.3. Chia việc

| Gói | Ai | Ghi chú |
|---|---|---|
| Máy chủ + dữ liệu | agent backend | Làm `warehouse_tree.py`, `misa_code.py` trước để gói giao diện có API |
| Giao diện | agent giao diện | Sau khi có `role_summary`, `item_role` trong `receipt-route` |
| Rà | agent rà độc lập | Đã rà kế hoạch bản 0.1 (mục 11); rà mã sau khi xong |

## 9. Rủi ro và câu còn mở

### 9.1. Câu còn mở (cần chủ dự án hoặc kế toán)

1. **Mã Misa của Dego Cần Thơ**: ĐÃ CHỐT 17/12/2026, mã mới **KHO DEGO CT** cho cả kho vật lý. Script điền mã chạy với
   `--set "Dego Cần Thơ=KHO DEGO CT"`. Kho Lab Dego chưa có mã, kế toán điền ở màn 4 khi có.
2. **66 mã Phân loại chưa ánh xạ**: ĐÃ CHỐT 17/12/2026, NDT (nhãn dán thùng), Cóc, Xô, Lon, Tem, Seal, Bồn, Băng keo, Vật tư đều là
   **Bao bì**; chỉ 7 mã trống Phân loại để trống Loại mã.
3. **Mã mới sau này** có tự điền Loại mã theo Phân loại không (như luật NL đang ép về Nguyên liệu)? Nếu có là việc của phần Sản phẩm
   (`product/sync_rules.py`), cần anh Được.
4. **ICARE**: chủ dự án đã chốt là **Bao bì** (loại 1), không phải Thành phẩm; script điền theo đó. Lọc mặc định loại 0, 1, 2 của Thu mua
   (duoc-CR-809) không ảnh hưởng: 304 mã ICARE vẫn hiện ở Thu mua như trước.
5. Có cần vẽ bản phác màn kho vật lý sau rút gọn trước khi làm gói giao diện không (luật cụm Sản xuất: bản phác duyệt xong mới lập
   trình; bản phác 9 của màn kho đã duyệt, đợt này chỉ bớt cột và thêm dòng gom).

### 9.2. Rủi ro

| Rủi ro | Cách giữ |
|---|---|
| Hủy phiếu nhập cũ ở ngăn đã tắt sau khi gộp bị chặn tồn âm (hàng đã dời sang ngăn giữ) | Câu báo của lần hủy gợi ý lập phiếu xuất / điều chỉnh ở kho vật lý; ghi vào HDSD. Trên dev chỉ có phiếu thử |
| Hủy phiếu xuất / chuyển cũ trả hàng về ngăn đã tắt | Mục 4.5: chạy lại script gộp |
| Sửa giá ĐMH của phiếu nhập trước khi gộp | Mục 3.9 (`merged_sub_ids` ở bốn chỗ), có bài kiểm |
| Đổi mã kho của lần giao đã nhận làm trôi sổ Thu mua | Không đổi (mục 4.2 bước 5), đọc qua `resolve_active_sub` |
| Mã mới chạy khi DB chưa gộp (nhiều ngăn Dùng được) | `usable_sub_of` lấy ngăn đầu, màn vẫn hiện đủ cột ngăn; số không sai, chỉ chưa gọn |
| Script gộp chạy trên dev khi có người đang lập phiếu | Chạy giờ vắng; mỗi kho một giao dịch, gặp ghi cùng lúc thì lùi kho đó và báo |
| Đổi Loại mã 6.376 mã chạm phần Sản phẩm đang được anh Được sửa | Báo trước; chạy theo lô; nhật ký thay đổi giữ vết từng mã |
| Luồng duyệt phiếu kho (dev đang tắt) có điều kiện theo id kho con | Script gộp in mọi cấu hình duyệt (điều kiện của luồng và của từng bước, `entity = stock_doc`) có nhắc id ngăn thừa để sửa tay |
| Giới hạn đã biết, `po_price_sync`: ngăn Chờ kiểm có dòng tình trạng Chờ kiểm trước khi gộp (phiếu gộp đổi sang Bình thường) | Khóa dòng tồn của phiếu nhập cũ theo tình trạng Chờ kiểm không còn khớp dòng ở ngăn giữ, phần chênh giá đi hướng chi phí. Local, dev chưa có dữ liệu như vậy. Gặp thì xử tay: lập phiếu điều chỉnh giá trị ở ngăn giữ theo phần chênh, ghi chú số ĐMH |
| Giới hạn đã biết, `po_price_sync`: tồn dùng chung ở ngăn giữ sau gộp | Phần chênh giá của phiếu nhập cũ chia theo tồn còn lại của cả ngăn giữ (gồm hàng vốn ở ngăn giữ), nên có thể vào tồn thay vì vào chi phí khi hàng của chính phiếu đã xuất hết. Local, dev chưa có dữ liệu. Gặp thì xử tay: phiếu điều chỉnh giá trị đưa phần đó về chi phí |
| `_latest_auto_receipt` (`po_receipt_sync`) không xét ngăn đã gộp | Cố ý: phiếu nhập tự sinh ở ngăn thừa không hủy được sau gộp (hàng đã dời); máy lập phiếu điều chỉnh giảm ở ngăn giữ, thương hiệu lấy theo lần nhập ở cả các ngăn đã gộp (`_find_received_brand`). Có bài kiểm |

## 10. Tài liệu phải sửa theo

Sửa cùng commit với mã (luật một sự thật một chỗ):

- `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`: màn kho vật lý, danh mục kho, phiếu nhập, Kho tổng, Tra tồn theo mục 2.1 và 3.11.
- `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md`: luật kho con (một ngăn Dùng được), mẫu kho con, mã Misa ở kho vật lý,
  bảng phân loại hàng của kho con không còn dùng.
- `doc/erp/kho/tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md`: *Loại mã*, *Phân loại*, *ngăn Dùng được* kèm ví dụ mục 2.3.
- `doc/erp/kho/tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md`: lọc Loại mã ở KB03, KB06; luật bỏ phiếu của KB14.
- `doc/erp/kho/tai-lieu-ky-thuat/api.md`: dựng lại bảng bằng `dung_bang_api.py` (khóa mới `role_summary`, `item_role`, `item_group`).
- Plan [nhập tự xếp kho con](../261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md): thêm dòng *mục 2.2 bước 2 và mục 3.3 thay bằng plan
  này*.

## 11. Sửa sau rà (16/12/2026)

### 11.1. Rà kế hoạch bản 0.1

Bản rà độc lập của bản 0.1. Mỗi điểm ghi đã xử lý thế nào trong bản 0.2.

| Điểm rà | Xử lý |
|---|---|
| 1. Mục 3.10 vênh mục 4.2: `kho_ba_cap_ghi` tắt sẵn ngăn thừa thì script gộp không làm gì, tồn kẹt | `kho_ba_cap_ghi` để mọi ngăn còn bật (mục 3.10 bước 1); chỉ script gộp tắt. Script gộp xét cả ngăn đã tắt còn tồn hay còn chỗ trỏ, bật tạm trong giao dịch để dời, chạy lại được (mục 4.2) |
| 2. `po_price_sync`: `_sync_doc`, `_sum_clamped_by_key`, `_sum_receipt_qty_by_key` cũng lọc theo `doc.warehouse_id` | Thêm `merged_sub_ids`; bảng bốn chỗ ở mục 3.9; bài kiểm tăng rồi giảm giá |
| 3. Ngăn Chờ kiểm có chỗ trỏ (KHOLABDEGOQ) | Ngăn Chờ kiểm là ngăn thừa như ngăn Dùng được (dời tồn, đổi chỗ trỏ, tắt); `resolve_active_sub` nhận cả ngăn Chờ kiểm đã tắt (mục 3.1, 4.1, 4.2) |
| 4. Bốn ca chặn khi dời bằng phiếu | Bảng kiểm chặn mục 4.3: tình trạng (script đặt lại dòng sau `create_doc`, hàng Lỗi sang ngăn Lỗi), chủ hàng khác (sang ngăn Giữ hộ), mã phí / không quản tồn / thiếu đơn vị (bỏ kho, in, người phụ trách sửa mã rồi chạy lại), đơn vị đổi |
| 5. Đường lùi: phiếu gộp `is_auto`, hủy `allow_auto`; tệp ghi vết không để trong `/tmp` container | Mục 4.2 bước 2 (`is_auto = True`), bước 8 (ghi vết ra stdout, lưu ở máy); mục 4.6 (hủy với `allow_auto=True`) |
| 6. Hủy phiếu cũ trả hàng về ngăn tắt | Chọn chạy lại script gộp, không thêm luật; lý do và lịch chạy thử ở mục 4.5 |
| 7. Phiếu gộp đặt lại `last_in_date` | Chọn giữ ngày: script đặt lại theo ngày lớn hơn của dòng đích và dòng nguồn (mục 4.2 bước 3) |
| 8. Không đổi mã kho của lần giao đã nhận | Chỉ đổi lần giao chưa nhận và dòng ĐMH không có lần giao đã nhận dựa vào mã dòng; lý do `apply_delivery` / `InventoryMove` ở mục 4.2 bước 5; đọc mã cũ qua `resolve_active_sub` (mục 3.2) |
| 9. Phiếu nháp đi qua đường cập nhật phiếu | `doc_service.update_doc`; phiếu nhập nháp về kho vật lý (mục 4.2 bước 4) |
| 10. Cột chữ `warehouse` của dòng YCMH | Đổi cùng `warehouse_code` qua `warehouse_ref.py` (mục 4.2 bước 5) |
| 11. KB14 theo *cùng kho vật lý*; bỏ ràng buộc thứ tự | Mục 3.6 (KB14), 3.7 (không ràng buộc), 4.4 bước 6 |
| 12. ICARE đã chốt là Bao bì | Mục 9.1 điểm 4, mục 5 (hệ quả lọc duoc-CR-809); bỏ ví dụ ICARE sang Thành phẩm ở mục 1 |
| Nhỏ: `prepare_warehouses` ghi mã Misa vào kho con | Ghi vào kho vật lý (mục 3.7) |
| Nhỏ: `po_import.resolve_wh` ra ngăn tắt | Qua `resolve_active_sub` (mục 3.2) |
| Nhỏ: `internal-move-dialog.tsx`, `site-info-cards.tsx`, `stock-item-page.tsx` | Thêm vào mục 3.11 và vitest |
| Bỏ / để sau: đổi tên ngăn giữ, đổi `dest_warehouse_id` phiếu gửi đã xác nhận, giữ `product_group` cũ, `--undo`, chặn theo mọi tháng chốt sổ, KB16 kho + Loại mã, lọc Loại mã ở KB07, KB15 | Dời xuống mục 12; kiểm chốt sổ chỉ xét tháng của ngày gộp (mục 4.3 ca 6); `product_group` đổi hẳn (mục 3.5) |

### 11.2. Rà phần máy chủ (16/12/2026)

| Điểm rà | Xử lý |
|---|---|
| 1. Phiếu nhập nháp máy sinh bị đặt về kho vật lý, `po_receipt_sync` xác nhận thẳng nên luật 3 chặn mãi | Phiếu nhập máy sinh về ngăn giữ, chỉ phiếu nhập lập tay về kho vật lý (mục 4.2 bước 4); có bài kiểm |
| 2. Ghi vết in sau cả vòng lặp; kẹt khóa ném 409 làm script dừng, mất vết | In vết từng kho ngay sau commit; bắt mọi lỗi của một kho để lùi kho đó rồi chạy tiếp (mục 4.2 bước 8); có bài kiểm |
| 3. Ngăn giữ giữ tên cũ (*Bao bì*, *Nguyên liệu*): dòng YCMH ghi sai chữ kho, tra tên *Nguyên liệu* rơi sang Kho Lab Dego | Chuyển từ mục 12 vào làm: đổi tên ngăn giữ thành tên kho vật lý, tên cũ vào `alias`; ba chỗ tra tên đọc cùng thứ tự (mục 3.2, 4.2) |
| 4. `_find_received_brand`, `_latest_auto_receipt` lọc đúng ngăn giữ | `_find_received_brand` xét `merged_sub_ids`. `_latest_auto_receipt` giữ lọc đúng kho, lý do ở mục 9.2; bài kiểm cho cả hai ca |
| 5. `kho_ba_cap_ghi` bước 5 tính cả ngăn đã tắt; `min(sort_order) - 1` có thể âm | Chỉ tính ngăn đang dùng; thứ tự nhỏ nhất là 0 thì dời các ngăn lùi một bậc |
| 6. Script điền Loại mã không ghi nhật ký thay đổi | Mở ngữ cảnh ghi (nguồn Script, người ghi id 1, kiểu hệ thống để mỗi mã một dòng), ghi xuống sau mỗi lô; bài kiểm soát dòng nhật ký |
| Nhỏ | Cảnh báo phiếu chuyển nháp trùng kho sau gộp; in cấu hình duyệt nhắc id ngăn thừa; đường lùi không đặt lại `last_in_date` (mục 4.6); `create_site` gói gửi thứ tự 0 thì giữ thứ tự danh sách; hai ca biên của `po_price_sync` ghi ở mục 9.2 |

Theo yêu cầu của gói giao diện (16/12/2026): script gộp có thêm một bước riêng, chạy trước khi gộp, đổi tên kho con loại `SCRAP` còn tên mặc định cũ *Hủy* thành *Chờ hủy* (tên cũ vào `alias`, tên người dùng tự đặt giữ nguyên, một khối ghi vết riêng); danh sách và chi tiết phiếu kho trả `warehouse_kind`, `to_warehouse_kind` (loại kho con của kho đi, kho đến; null khi không phải kho con) để màn hiện *Kho X* thay *Kho X › Dùng được*.

**Duyệt bản phác (16/12/2026).** Chủ dự án duyệt [mockup-man-kho-theo-loai-ma.html](mockup-man-kho-theo-loai-ma.html) theo hai đề xuất: phiếu nhập giữ cả cột *Loại mã* và cột *Vào kho con*; ngăn hủy hiển thị là **Chờ hủy** (mã loại vẫn `SCRAP` = 5, chỉ đổi chữ hiện).

## 12. Để sau

- Đổi `dest_warehouse_id` của phiếu gửi đã xác nhận đang trỏ ngăn thừa (đọc qua `resolve_active_sub` khi cần; hiện không có dòng nào).
- Giữ tham số `product_group` cũ của bảng tồn cho màn cũ.
- Script `--undo` đọc tệp ghi vết; hiện lùi bằng hủy phiếu gộp và sao lưu (mục 4.6).
- Chặn cả kho theo mọi dòng chốt sổ tháng (hiện chỉ xét tháng của ngày gộp).
- KB16 cách xem *kho vật lý + Loại mã*; lọc Loại mã ở KB07, KB15, KB16.
- Xóa bảng `tab_warehouse_item_group` và các hàm `set_item_groups`, `item_groups_of`.
- Nút *Kiểm xong* và Chờ kiểm là tình trạng ở ngăn Dùng được.
