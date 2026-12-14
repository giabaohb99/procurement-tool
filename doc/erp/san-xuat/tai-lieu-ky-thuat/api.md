# TÀI LIỆU API — SẢN XUẤT

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chưa giao (bản dựng tự động từ mã) |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

**Tra tham số đầy đủ:** trang `/docs` (Swagger do FastAPI sinh từ mã — dev `https://deverp.degoholding.vn/docs`, prod `https://erp.degoholding.vn/docs`).
Tệp này giữ phần Swagger không nói được: **quyền, phạm vi, luật nghiệp vụ, ai gọi**.

**Phong bì chung:** mọi đường trả `{success, message, data}`; lỗi trả `{success: false, error: {code, message, details}}`.

> Bảng mục 1 dựng TỰ ĐỘNG từ `app.routes` bằng `backend/scripts/dung_bang_api.py` (lần cuối 14/12/2026): *Mục đích* = dòng đầu docstring (không có thì tên hàm — sửa docstring trong mã, đừng sửa tay); *Quyền* = `require(entity, action)` / `require_report` gắn trên đường; *Phạm vi* và *Ai gọi* ghi tay được giữ, chữ *tự dò:* là máy dò từ frontend-v2 và cổng MCP. *Phạm vi* trống nghĩa là **chưa soát** (có thể lọc ở service).

Mã backend: `legal_name`, `bom`, `product_supplier_code`, `product_history`, `allowed_processor`, `formula_view_session`, `processor_check`

## 1. Bảng đường API

| Phương thức | Đường | Mục đích | Quyền (`entity.action`) | Phạm vi | Ai gọi |
|---|---|---|---|---|---|
| GET | `/api/allowed-processors` | Ma trận B12: nơi gia công nào được làm tên pháp lý nào, theo hồ sơ đang dùng (số hồ sơ, quan hệ, tình trạng hạn, ghi chú). | một trong: `bom.read` / `legal_name.read` | PUBLIC (cổng `require_any`) |  |
| GET | `/api/boms` | Danh sách bản định mức kèm số dòng và số dòng chưa có mã (lõi báo cáo B05). | `bom.read` | `apply_scope` |  |
| POST | `/api/boms` | Lập bản định mức NHÁP mới hẳn cho một mã (số bản tự tăng, mã `BDM_<mã>_<NN>` nếu không gõ tay). | `bom.create` |  |  |
| GET | `/api/boms/where-used` | Tra ngược một tầng: mã này là thành phần của những bản định mức nào (báo cáo B06). | `bom.read` | `scope_condition` |  |
| GET | `/api/boms/{bom_id}` | Chi tiết một bản kèm dòng (công thức một tầng) và cảnh báo tính lúc đọc. | `bom.read` | `get_scoped` |  |
| PATCH | `/api/boms/{bom_id}` | Sửa đầu phiếu theo trạng thái: nháp sửa mọi cột (trừ mã, số bản); hiệu lực chỉ `note`, `valid_to`; hết hiệu lực chỉ `note`. | `bom.write` | `get_scoped` |  |
| DELETE | `/api/boms/{bom_id}` | Xóa bản NHÁP (dòng đi theo). | `bom.delete` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/activate` | Cho bản nháp lên hiệu lực. | `bom.approve` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/explode` | Bung `qty` (đơn vị tồn của mã đầu ra, 0 đến 10^9) thành vật tư từng tầng, kèm số tầng, mã cha, bên lo. | `bom.read` | `get_scoped` |  |
| GET | `/api/boms/{bom_id}/export` | Xuất Excel một bản định mức (một tầng hoặc mọi tầng), tên tệp `dinh-muc-<mã bản>`. | `bom.export` | `get_scoped` |  |
| PUT | `/api/boms/{bom_id}/lines` | Lưu CẢ BỘ dòng của một bản nháp theo phần chênh: có `id` thì sửa, không `id` thì thêm, dòng cũ vắng mặt thì bỏ. | `bom.write` | `get_scoped` |  |
| GET | `/api/boms/{bom_id}/print` | Dữ liệu phiếu in một bản định mức (B04): đầu phiếu, dòng một tầng hoặc kết quả bung mọi tầng, cảnh báo. | `bom.print` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/retire` | Cho bản đang hiệu lực hết hiệu lực; BẮT BUỘC ghi chú lý do (chép vào đầu ghi chú của bản). | `bom.approve` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/revise` | Lập bản thay NHÁP từ một bản đang hiệu lực (chép đầu phiếu và mọi dòng, giữ ghim và mã cùng ruột). | `bom.create` | `get_scoped` |  |
| POST | `/api/boms/{bom_id}/set-default` | Đặt bản đang hiệu lực làm mặc định của bộ (mã, nơi làm, mục đích, công ty); bản mặc định cũ thôi mặc định. | `bom.approve` | `get_scoped` |  |
| POST | `/api/formula-view-sessions` | Mở một phiên đo thời lượng xem công thức của một bản định mức. | `bom.read` | `get_scoped` |  |
| POST | `/api/formula-view-sessions/{sid}/beat` | Một nhịp của phiên xem: số thứ tự nhịp và hai khoảng đo (chủ động, hiện trên màn) tính bằng mili giây. | đăng nhập | chỉ chủ phiên |  |
| POST | `/api/formula-view-sessions/{sid}/end` | Đóng phiên xem và cộng phần đo còn dư (không chịu luật khoảng cách 5 giây). | đăng nhập | chỉ chủ phiên |  |
| GET | `/api/formula-view-stats` | Thời lượng xem công thức của một bản theo từng người: số phiên, khoảng phiên, hiện trên màn, chủ động, phiên rỗng, lượt xem không đo được. | `bom.read` + `bom.approve` | `get_scoped` (approve) |  |
| PATCH | `/api/contracts/{cid}/processing-flags` | Đổi cờ hợp đồng gia công, cờ đang gia hạn, ghi chú gia hạn và ngày hết hạn của một hợp đồng. | `supplier_license.write` | `apply_scope` (đọc hợp đồng) |  |
| POST | `/api/legal-checks` | Kiểm pháp lý của tối đa 200 mã: nhãn, câu cảnh báo nói rõ giấy nào, kèm từng hồ sơ khi `detail`. | `legal_name.read` | `apply_scope` |  |
| GET | `/api/legal-documents/expiring` | Danh sách giấy pháp lý sắp hết hạn, đã hết hạn hoặc đang gia hạn, kèm số mã bị ảnh hưởng. | `legal_name.read` | `apply_scope` |  |
| PATCH | `/api/legal-documents/{did}` | Sửa giấy tờ (loại, số, ngày, vô hạn, đang gia hạn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-documents/{did}` | Xóa một giấy tờ pháp lý (dây tệp bản quét đi theo). | `legal_name.delete` |  |  |
| GET | `/api/legal-names` | Danh sách tên pháp lý kèm số hồ sơ và số mã đang gắn. | `legal_name.read` | `apply_scope` |  |
| POST | `/api/legal-names` | Tạo tên pháp lý. | `legal_name.create` |  |  |
| GET | `/api/legal-names/export` | Xuất Excel danh sách tên pháp lý (B10) theo đúng bộ lọc và thứ tự của danh sách. | `legal_name.export` | `apply_scope` |  |
| GET | `/api/legal-names/{name_id}` | Chi tiết một tên pháp lý kèm hồ sơ, bên, giấy tờ (cả giấy ngưng), phạm vi. | `legal_name.read` | `get_scoped` |  |
| PATCH | `/api/legal-names/{name_id}` | Đổi tên, loại, hoạt chất, ghi chú, ngưng / bật một tên pháp lý. | `legal_name.write` | `get_scoped` |  |
| DELETE | `/api/legal-names/{name_id}` | Xóa tên pháp lý chưa gắn mã nào (hồ sơ, bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` | `get_scoped` |  |
| POST | `/api/legal-names/{name_id}/records` | Thêm một hồ sơ pháp lý dưới một tên (số hồ sơ tự tăng). | `legal_name.create` | `get_scoped` |  |
| PATCH | `/api/legal-records/{rid}` | Sửa hồ sơ pháp lý (tình trạng kinh doanh, hình thức sở hữu, công ty nhận hóa đơn, ghi chú, ngưng dùng). | `legal_name.write` |  |  |
| DELETE | `/api/legal-records/{rid}` | Xóa hồ sơ pháp lý (bên, giấy tờ, phạm vi đi theo). | `legal_name.delete` |  |  |
| POST | `/api/legal-records/{rid}/documents` | Thêm giấy tờ vào hồ sơ; gửi kèm `replaces_id` là gia hạn (giấy cũ ngưng trong cùng giao dịch). | `legal_name.create` | `get_scoped` |  |
| PUT | `/api/legal-records/{rid}/parties` | Lưu cả bộ bên của hồ sơ theo phần chênh (có `id` là sửa, không `id` là thêm, vắng mặt là xóa). | `legal_name.write` |  |  |
| PUT | `/api/legal-records/{rid}/scopes` | Lưu cả bộ phạm vi của hồ sơ theo phần chênh; mỗi dòng đúng một thương hiệu, công ty, nơi gia công hoặc mã. | `legal_name.write` |  |  |
| POST | `/api/processor-checks` | Kiểm một nơi gia công trước khi gửi làm: hợp đồng gia công, giấy phép, pháp lý và nơi được phép của các mã. | `supplier.read` | `apply_scope` (hợp đồng, mã) |  |
| GET | `/api/processor-documents/due` | Hạn giấy tờ nơi gia công: hợp đồng gia công và giấy phép, kèm bốn số đếm cho bốn ô đầu màn. | một trong: `supplier_license.read` / `contract.read` | `apply_scope` (hợp đồng) |  |
| GET | `/api/processors/options` | Ô chọn nơi gia công rút gọn: chỉ `id`, `code`, `name` của nhà cung cấp đang dùng có cờ nơi gia công. | một trong: `bom.read` / `legal_name.read` | PUBLIC (cổng `require_any`) |  |
| GET | `/api/product-history` | Lịch sử một mã, một bản định mức hoặc một tên pháp lý: dòng hành động kèm dòng thay đổi của chính bản ghi đó và các dòng con. | một trong: `product.read` / `bom.read` / `legal_name.read` | `get_scoped` |  |
| GET | `/api/product-supplier-codes` | Danh sách cặp mã nhà cung cấp kèm mã, tên của mình, đơn vị bên họ, người duyệt (lõi báo cáo B13). | một trong: `bom.read` / `supplier.read` | `apply_scope` |  |
| POST | `/api/product-supplier-codes` | Thêm một cặp mã vào CHỜ DUYỆT. | `product.write` |  |  |
| POST | `/api/product-supplier-codes/approve` | Duyệt một hay nhiều cặp mã (tối đa 500), CẢ LÔ HOẶC KHÔNG GÌ. | `product.approve` | `apply_scope` |  |
| GET | `/api/product-supplier-codes/{pair_id}` | Chi tiết một cặp kèm cảnh báo tính lúc đọc. | một trong: `bom.read` / `supplier.read` | `get_scoped` |  |
| PATCH | `/api/product-supplier-codes/{pair_id}` | Sửa cặp mã. | `product.write` | `get_scoped` |  |
| DELETE | `/api/product-supplier-codes/{pair_id}` | Xóa cặp ở mọi trạng thái (không bảng nào trỏ vào cặp). | `product.write` | `get_scoped` |  |
| POST | `/api/product-supplier-codes/{pair_id}/reopen` | Mở lại cặp đã ngưng: về CHỜ DUYỆT (phải duyệt lại). | `product.write` | `get_scoped` |  |
| POST | `/api/product-supplier-codes/{pair_id}/set-default` | Đặt cặp chưa ngưng làm MẶC ĐỊNH của bộ (mã, nhà cung cấp, tình trạng); cặp mặc định cũ thôi mặc định. | `product.write` | `get_scoped` |  |
| POST | `/api/product-supplier-codes/{pair_id}/stop` | Ngưng cặp (chờ duyệt hay đã duyệt sang ngưng dùng); ghi chú ngưng tùy chọn tối đa 200 ký tự, chép vào ĐẦU ghi chú của cặp. | `product.write` | `get_scoped` |  |
| PUT | `/api/products/legal-name` | Gắn một tên pháp lý cho một hay nhiều mã (tối đa 500), hoặc bỏ tên khi `legal_name_id` là null. | `legal_name.write` | `apply_scope` |  |
| GET | `/api/products/{product_id}/card` | Thẻ một mã: thương hiệu, đơn vị, bản định mức đang dùng kèm dòng, tình trạng pháp lý. | `product.read` | `get_scoped` |  |
| PATCH | `/api/supplier-licenses/{lid}` | Sửa giấy đang dùng; đánh dấu *đang gia hạn* (`is_renewing`, `renewal_note`) cũng đi đường này. | `supplier_license.write` | PUBLIC |  |
| DELETE | `/api/supplier-licenses/{lid}` | Xóa hẳn một giấy lẻ (chưa thay giấy nào, chưa bị thay), kèm dây tệp đính kèm. | `supplier_license.delete` | PUBLIC |  |
| POST | `/api/supplier-licenses/{lid}/deactivate` | Ngưng một giấy (không xóa); lý do ghi nối vào ghi chú của giấy. | `supplier_license.write` | PUBLIC |  |
| POST | `/api/supplier-licenses/{lid}/renew` | Gia hạn: thêm giấy mới thay giấy cũ; giấy cũ ngưng trong cùng giao dịch. | `supplier_license.write` | PUBLIC |  |
| GET | `/api/suppliers/{sid}/licenses` | Giấy phép của một nhà cung cấp, kèm tình trạng hạn và số ngày còn lại. | `supplier_license.read` | PUBLIC |  |
| POST | `/api/suppliers/{sid}/licenses` | Thêm một giấy phép cho nhà cung cấp. | `supplier_license.create` | PUBLIC |  |
| POST | `/api/suppliers/{sid}/processing-contracts/mark` | Đánh dấu gia công cả các hợp đồng chưa tích của một nhà cung cấp (nút *Đánh dấu cả N*); trả số đã đánh dấu. | `supplier_license.write` | `apply_scope` (trong câu UPDATE) |  |
| PATCH | `/api/suppliers/{sid}/processor-flag` | Bật cờ *nơi gia công* của nhà cung cấp; chỉ bật, không ghi trường nào khác. | `supplier_license.write` | PUBLIC |  |

## 2. Dữ liệu vào / ra chính

- Khóa quyền `legal_name` (PUBLIC ở phạm vi dòng; giấu bằng quyền, chỉ `admin` có sẵn). Chưa có màn: đường API do P4 (yêu cầu sản xuất, thẻ sản phẩm) và P9 (màn pháp lý) gọi.
- `PUT .../parties`, `PUT .../scopes`: lưu CẢ BỘ theo phần chênh (có `id` thì sửa, không `id` thì thêm, vắng mặt thì xóa); gửi lại y nguyên thì không ghi gì. Tối đa 50 bên, 200 dòng phạm vi. Mỗi dòng phạm vi đúng một trong thương hiệu, công ty, nơi gia công, mã.
- `POST /api/legal-checks`: `{product_ids (1 đến 200), company_id?, processor_id?, detail}` trả `{id mã: {display, label, warning, records?}}`. CHỈ cảnh báo, không bao giờ chặn. Ngưỡng *sắp hết hạn* đọc từ ô *Báo giấy pháp lý sắp hết hạn trước (ngày)* ở màn Cấu hình hệ thống (1 đến 3650, mặc định 180).
- `GET /api/legal-documents/expiring`: `within_days`, `state` (soon, expired, renewing, missing_date; lặp được), `doc_type`, `only_in_business`, `page`, `size` (tối đa 200). Mặc định chỉ hồ sơ đang kinh doanh.
  **Hợp đồng đã ghim (duoc-CR-819):** màn Hạn giấy tờ của phần Kho / Hợp đồng đọc đường này, nên tên đường, sáu tham số, phong bì `{success, message, data}`, `data` (`total, page, size, within_days, items`) và mười tám khóa của mỗi dòng không được đổi mà không báo trước; bài canh `test_san_pham_p3_khoa_hop_dong_expiring_cr819.py`. Hạn hợp đồng gia công lấy từ phân hệ Hợp đồng; giấy loại *Hợp đồng với nơi gia công* (7) vẫn do phần pháp lý quản và vẫn có trong danh sách này.
- Tệp đính kèm đi qua `/api/attachments` chung với ba loại đối tượng mới: `legal_document` (bản quét giấy, riêng tư, gác `legal_name`), `product_artwork`, `product_certificate` (gác `product`), trần 50 MB.

### Định mức sản phẩm (duoc-CR-814, module `bom`)

- Khóa quyền `bom` (PUBLIC ở phạm vi dòng; giấu bằng quyền, chỉ `admin` có sẵn). `read` xem, bung, tra ngược, thẻ có dòng; `create` lập bản và bản thay; `write` sửa nháp và lưu dòng; `delete` xóa nháp; `approve` lên hiệu lực, đặt mặc định, cho hết hiệu lực. Chưa có màn (P9); người gọi là Kho K2 (hàm `explode_bom`, không qua HTTP), P7 (script nạp) và P8.
- Mọi đường ghi chạy trong khóa tên `<database>:bom_write` (`BOM_LOCK_WAIT_SECONDS`, mặc định 10 giây); hết chờ là 409. Lỗi khóa duy nhất, khóa ngoài lúc đẩy là 400, khóa chết là 409.
- `POST /api/boms`: `{product_id, code?, processor_id?, carton_qty, box_qty, base_qty, base_unit_id?, density?, purpose (1 nội bộ, 2 thuế), company_id?, valid_from?, valid_to?, note}`. Trả bản nháp kèm `lines` rỗng. Mã trống thì sinh `BDM_<mã>_<NN>`; trùng thì thử `NN + 1` tối đa 20 lần rồi 409.
- `PUT /api/boms/{id}/lines`: `{items: [{id?, line_no?, line_role, component_id?, component_text, component_bom_id?, qty?, qty_basis, unit_id?, density?, loss_pct?, supplied_by, same_as_product_id?, note}]}` tối đa 200 dòng. Trả bản kèm `changes {added, updated, removed}`; gửi lại y nguyên thì không ghi, không nhật ký.
- `POST /api/boms/{id}/revise` trả 201 khi lập mới, 200 khi đã có bản thay đang mở (trả chính bản đó). `POST .../retire` nhận `{note}` bắt buộc 1 đến 500 ký tự, trả `warnings` có `default_lost` khi bản vừa là mặc định.
- `POST /api/boms/{id}/explode`: `{qty (0 đến 10^9, theo đơn vị tồn của mã đầu ra), levels? (1 đến 10), order_brand_id?}` trả `{lines[], warnings[]}`; mỗi dòng có `level`, `parent_product_code`, `qty` (đã làm tròn sau khi cộng), `supplied_by`, `effective_supplied_by`, `child_bom_id`. Chỉ đọc.
- `GET /api/boms`: lọc `product_id`, `status` (lặp được), `processor_id` (0 là dùng chung), `purpose`, `company_id`, `is_default`, `q`; xếp `sort_by` (updated_at mặc định giảm dần, code, product_code, status, valid_from, version_no) và `sort_dir`; khóa lạ là 422. `GET /api/boms/where-used?component_id=`: mặc định chỉ bản hiệu lực; `status`, `default_only`, `processor_id`, `page`, `page_size` (50, tối đa 200).
- `GET /api/products/{id}/card?processor_id=&bom_id=`: gác `product.read`. Dòng và cảnh báo của bản chỉ trả khi có thêm `bom.read` (thiếu thì chỉ `carton_qty`, `box_qty`); nhãn và câu cảnh báo pháp lý trả cho mọi người, `records` chỉ khi có `legal_name.read`. Nhiều bản mặc định mà không chọn nơi làm thì trả `candidates` (xếp theo số bản), không trả dòng.
- Cảnh báo (`warnings`, tính lúc đọc, không lưu, không chặn): `missing_container`, `pack_qty_zero`, `internal_processor_line`, `processor_out_of_legal_scope`, `unit_category_mismatch`, `missing_density`, `unit_no_factor`, `component_no_stock_unit`, `product_no_stock_unit`, `neck_mismatch`, `carton_count_mismatch`, `component_inactive`, `component_paused`, `pinned_bom_retired`.
- Nhật ký yêu cầu che khóa `lines`, `items`, `density` của mọi đường `/api/boms*` (giữ che lúc ghi). Nhật ký thay đổi từ duoc-CR-816 **lưu giá trị thật** của dòng định mức và che LÚC ĐỌC theo `bom.read` của người xem (xem mục *Lịch sử, xem công thức, nơi được phép* bên dưới).

### Cặp mã nhà cung cấp (duoc-CR-815, module `product_supplier_code`)

- **Không có khóa quyền riêng** (quyết 1 của kế hoạch P5). ĐỌC (`GET` danh sách, chi tiết) gác MỘT TRONG HAI `bom.read`, `supplier.read` (`require_any`); phạm vi theo khóa người đó thật sự giữ (`pick_read_entity`: có `supplier.read` thì tính theo `supplier`, không thì theo `bom`; cả hai PUBLIC nên người chỉ có `bom.read` vẫn thấy mọi cặp, không rỗng). Hệ quả đã nhận: `supplier.read` nằm trong `_CATALOG_READ` nên mọi Trưởng phòng, Quản lý công ty, Thu mua và Kho đọc được mọi cặp (tên, mã bên họ, đơn vị, hệ số; không có tiền, không có công thức). Thêm, sửa, xóa, đặt mặc định, ngưng, mở lại gác `product.write`; duyệt gác `product.approve` (hôm nay: Quản lý thu mua và `admin`). Lấy dòng ghi bằng `get_scoped(..., "product", ..., "write")`.
- **Không có đường HTTP để đổi mã**: Kho K3 gọi hàm Python `app.modules.product_supplier_code.resolve.resolve_supplier_items` (nhiều mã, một truy vấn) / `resolve_supplier_item` (một mã); đường HTTP là nợ của P7 / P9 khi cần nạp tệp hay màn thử đổi mã. Cặp đã duyệt của mã hay nhà cung cấp đã NGƯNG vẫn được trả khớp: Kho tự báo qua `product_biz_status` (cảnh báo chỉ có ở chi tiết cặp). Hợp đồng: nhận *nhà cung cấp, mã bên họ, tình trạng*; trả mã của mình kèm `conversion_factor` (`lượng của mình, tính theo đơn vị tồn của mã = lượng bên họ x conversion_factor`), đơn vị bên họ, đơn vị tồn; chỉ dùng cặp ĐÃ DUYỆT; lý do khi không đổi được: `empty_code`, `pending_only`, `not_found`, `ambiguous`, `bad_condition`.
- `POST /api/product-supplier-codes`: `{product_id, supplier_id, supplier_item_code?, supplier_item_name?, supplier_unit_id?, conversion_factor?, stock_condition? (1 thường, 2 lỗi, 3 thu hồi; mặc định 1), note?}`; trả 201 kèm cặp ở trạng thái 1 (chờ duyệt). Dòng đầu chưa ngưng của bộ *(mã, nhà cung cấp, tình trạng)* tự thành mặc định. Không gửi `conversion_factor` thì tự tính khi hai đơn vị cùng nhóm vật lý (khối lượng, thể tích, dài, diện tích), còn lại là 1. Trường lạ (`status`, `is_default`...) là 422; `conversion_factor: null`, 0, âm, quá 6 số lẻ, `NaN`, quá `999999999999.999999` là 422.
- `PATCH /api/product-supplier-codes/{id}`: `{supplier_item_code?, supplier_item_name?, supplier_unit_id?, conversion_factor?, note?}`; mã sản phẩm, nhà cung cấp, tình trạng KHÔNG sửa (xóa rồi thêm lại). Cặp ĐÃ DUYỆT đổi mã bên họ, đơn vị hay hệ số thì về chờ duyệt (câu trả nói rõ); gửi lại y nguyên thì 200 *Không có gì thay đổi*, không ghi, không nhật ký. Cặp ĐÃ NGƯNG chỉ sửa được tên bên họ và ghi chú; đổi mã bên họ, đơn vị, hệ số là 400 (mở lại rồi mới sửa).
- `POST /api/product-supplier-codes/approve`: `{ids: [1..500]}`, CẢ LÔ HOẶC KHÔNG GÌ. Trả `{approved[], skipped[], approved_count, skipped_count}`. Id đã duyệt thì bỏ qua; đã ngưng thì 400; id không có HOẶC ngoài phạm vi người duyệt cùng một câu 400 *Không có cặp mã id N* (không lộ id có thật hay không), cả lô không ghi gì; mã bên họ đã trỏ sang mã khác (cặp đã duyệt cùng nhà cung cấp, mã bên họ, tình trạng) hay hai cặp trong lô cùng mã bên họ khác mã thì 400 liệt kê tối đa 20 dòng.
- `POST .../{id}/stop` thân `{note?}` tối đa 200 ký tự, chép vào ĐẦU ghi chú dạng `Ngưng: <ghi chú>`; ghép xong dài quá 500 là 400 (không tự cắt). `POST .../{id}/reopen` đưa cặp ngưng về chờ duyệt. `POST .../{id}/set-default` chỉ cho cặp chưa ngưng. Ngưng hay xóa cặp mặc định thì cặp chưa ngưng kế tiếp của bộ nhận cờ (ưu tiên cặp đã duyệt, rồi `id` nhỏ nhất).
- `GET /api/product-supplier-codes`: lọc `supplier_id`, `product_id`, `supplier_item_code` (đúng hay đầu mã; dưới 2 ký tự bỏ qua), `q` (đầu mã hay tên của mình), `stock_condition`, `status` (lặp được, tối đa 3); xếp `sort_by` (`supplier_code` mặc định rồi mã bên họ, `supplier_item_code`, `supplier_item_name`, `product_code`, `stock_condition`, `status`, `conversion_factor`, `updated_at`) và `sort_dir`; khóa lạ là 422; ô trống xuống cuối, khóa phụ `id`; `page`, `page_size` (mặc định 50, tối đa 200). Trả `{total, items[]}`, mỗi dòng có mã, tên, đơn vị của mình và của bên họ, `status` + `status_label`, `stock_condition` + `stock_condition_label`, người duyệt. Chi tiết thêm `warnings[]`: `factor_differs_from_units`, `product_no_stock_unit`, `product_stopped`, `supplier_inactive`.
- Nhật ký: bộ theo dõi tự ghi từng dòng của `tab_product_supplier_code` (không che cột nào); thêm một dòng hành động `product_supplier_code` (*Đổi mã theo nhà cung cấp của sản phẩm*) ở CẤP MÃ (entity `product`) sau mỗi lần thêm, sửa có đổi, duyệt (mỗi mã một dòng), đặt mặc định, ngưng, mở lại, xóa.

### Lịch sử, xem công thức, nơi được phép, in và xuất (duoc-CR-816, modules `product_history`, `allowed_processor`, `bom`, `legal_name`)

- **Vai trò mẫu** (chưa gán ai, tạo bằng seed, không đụng vai có sẵn): `mfg_manager`, `mfg_bom_editor`, `mfg_legal`, `mfg_bom_viewer`. Không thêm khóa quyền mới (`ENTITIES` giữ 97).
- `GET /api/product-history?object=product|bom|legal_name&id=&before_id=&limit=50&views=all|none|only`: lịch sử MỘT bản ghi, mới nhất trước. Mỗi mục `{id, at, by_id, by, action, action_label, message, changes[]}`; `changes[]` có `table_name, row_id, op, op_label, field, before_value, after_value, snapshot_json, is_masked, mask_reason`. Quyền theo loại đối tượng: `product.read` (mã), `bom.read` (bản), `legal_name.read` (tên pháp lý); có bản ghi mới tính (không có, kể cả đã xóa hẳn, là 404). `limit` 1 đến 200; `views` lọc dòng *Xem công thức*. Dòng thay đổi của bảng con **quy về đúng cha** (một lượt gọi chạm nhiều mã không lẫn dữ liệu mã khác); không quy được thì bỏ. Dòng con quy về cha TRƯỚC, rồi mới cắt trần 2.000 dòng thay đổi mỗi trang (giữ phần MỚI nhất, cắt phía cũ), chạm trần thì `truncated = true`. Dòng sửa của dòng con đã bị xóa ở trang khác vẫn quy được (một câu tra dòng thêm / xóa cũ). Số truy vấn cố định.
- **Giới hạn đường lịch sử** (cần biết khi dựng màn B15): thay đổi không kèm dòng hành động (nhập Excel danh mục, script nạp gộp `actor_kind = 3`, việc nền `request_id` rỗng) không hiện; bản ghi đã xóa cứng là 404; lượt gọi chạm hơn 500 ô chỉ có dòng gộp của bộ theo dõi; khi hai dòng hành động của cùng đối tượng chung `request_id` thì dòng thay đổi gắn vào dòng mới nhất (không lặp).
- **Che lúc đọc** (một chính sách cho mọi đường trả nhật ký: Nhật ký hệ thống danh sách và chi tiết, `/api/audit-logs`, đường lịch sử): giá trị cột định mức (`qty`, `loss_pct`, `density`, `component_*`, `same_as_product_id`, `note` của dòng; `density` của đầu phiếu) chỉ hiện khi người xem có `bom.read`, thiếu thì `null` kèm `is_masked = true`, `mask_reason = "no_permission"` (`"not_stored"` là dòng ghi từ P4 tới P6 vốn không lưu giá trị). Dòng thay đổi của `tab_product_supplier_code` và câu hành động `product_supplier_code` cần `bom.read` hoặc `supplier.read`; câu `legal_change` cần `legal_name.read`; thiếu cổng thì thấy câu chung. Người có `audit.read` mà thiếu `change_log.read` vẫn thấy câu hành động đã che. Ô `search` của `/api/audit-logs` không khớp vào câu bị che.
- **Xem công thức** (`formula_view`, nhóm XEM): ghi ở sáu đường ĐỌC khi dữ liệu trả về có dòng nguyên liệu (vai 9) hay phụ gia (vai 10): `GET /api/boms/{id}`, `POST /api/boms/{id}/explode` (mọi bản trong kết quả bung), `GET /api/products/{pid}/card` (khi trả dòng), `GET /api/boms/where-used`, `GET /api/boms/{id}/print`, `GET /api/boms/{id}/export`. Một dòng mỗi (người, bản) trong 10 phút (mốc theo đồng hồ cơ sở dữ liệu), tối đa **100 bản mỗi lượt** (dòng cuối ghi *và N bản khác*: màn B15 không được hứa *mọi bản*), một câu chèn. Bảy đường GHI trả `lines` (tạo, sửa đầu phiếu, lưu dòng, lập bản thay, lên hiệu lực, đặt mặc định, hết hiệu lực) không ghi: đã có `bom_change` / `bom_status` cùng nhật ký thay đổi. Hàm nội bộ cho Kho (`explode_bom`, `pick_boms`, `where_used`, `get_product_card`) không ghi; nơi nào ngoài `modules/bom` gọi chúng phải gọi `log_formula_views` (bài canh bắt). Lỗi ghi không làm hỏng việc đọc. Không đếm vào hồ sơ cách làm việc. Hai lượt gọi đồng thời của cùng người, cùng bản có thể cùng ghi (thừa một dòng, vô hại). `GET /api/audit-logs` mặc định ẩn dòng này cho đỡ ngập dòng thời gian: gửi `include_views=true` để hiện (lọc `action=formula_view` cũng hiện).
- `GET /api/boms/{id}/print?levels=1|all&qty=`: dữ liệu phiếu in B04 (`mode`, `qty`, `bom`, `lines`, `warnings`); cần `bom.read` VÀ `bom.print`; ghi dòng `print`. `GET /api/boms/{id}/export?levels=1|all&qty=`: Excel `dinh-muc-<mã bản>-<ngày>.xlsx` (nhật ký xuất ghi đúng tên tệp có ngày); cần `bom.read` VÀ `bom.export`; ghi `tab_export_log` (`entity = "bom"`, `filter_summary` có mã bản, số tầng, lượng, `file_id = 0`). `qty` lớn hơn 0, tối đa 10^9, 6 số lẻ.
- `GET /api/legal-names/export?q=&category=&is_active=&sort_by=&sort_dir=`: Excel danh sách tên pháp lý (B10) theo đúng bộ lọc, thứ tự của danh sách; `legal_name.export`; tối đa 5.000 dòng (quá là 400); ghi `tab_export_log`. Khai TRÊN `/{name_id}`.
- `GET /api/processors/options?q=&limit=50`: ô chọn nơi gia công, chỉ `{id, code, name}` của nhà cung cấp đang dùng có cờ nơi gia công; `bom.read` hoặc `legal_name.read` (KHÔNG nhận `supplier.read`). `GET /api/allowed-processors?processor_id=&legal_name_id=&relation_type=&name_type=&biz_status=&page=&page_size=&sort_by=&sort_dir=`: ma trận B12 (nơi gia công, tên pháp lý, số hồ sơ, quan hệ, tình trạng hạn, ghi chú), xếp tại máy chủ theo `processor_name` (mặc định), `legal_name`, `record_no`; lọc theo tên thì thêm `unrestricted_records` (hồ sơ của tên không giới hạn nơi làm). Thẻ sản phẩm thêm `allowed_processors {has_records, unrestricted, processors[]}` khi người xem có `bom.read` hoặc `legal_name.read`. Ngưỡng *sắp hết hạn* đọc từ cấu hình `legal_expiry_warn_days` (cùng cảnh báo pháp lý của thẻ). Chỉ thông tin, không chặn việc nào.
- `POST /api/products/{pid}/status`: đổi **giá trị** `legal_status` cần `legal_name.write`; đổi `biz_status` / `design_status` cần `product.write`; gửi lại nguyên giá trị không đòi quyền (403 nói rõ thiếu khóa nào).

### Hợp đồng và giấy phép nơi gia công (bao-CR-818, modules `processor_check`, `contract`, `supplier`)

- Đường có sẵn đổi theo: `GET /api/contracts` nhận thêm lọc nâng cao `is_processing__eq`, `company_id__eq`, `signed__eq`, `start_date__*`; mỗi dòng thêm `is_processing`, `is_renewing`, `renewal_note`, `days_left`, `processor_expiry`, `processor_expiry_label`, `can_edit`. Dòng gia công thì nhãn cũ `expiry` cũng tính theo ngưỡng gia công (90 ngày, cấu hình `processor_expiry_warn_days`) cho khớp bộ lọc `expiry`; dòng thường giữ luật cũ.
- `POST /api/contracts`: chỉ tự đặt `is_processing` theo cờ nơi gia công của bên ký khi người lập có `supplier_license.write` (phòng Sản xuất) và không gửi trường; người khác không gửi thì `false`.
- `PATCH /api/contracts/{cid}`: `renewal_note: null` hiểu là xóa ghi chú. Sau khi ghi tạm, hỏi lại phạm vi cả SỬA lẫn ĐỌC trên giá trị mới; lọt ra ngoài thì 403, không ghi gì.
- `GET /api/suppliers/{sid}` thêm `license_count` (đếm cả giấy đã ngưng) để màn quyết định hiện tab *Giấy phép*.
- `POST /api/processor-checks`: ghi chú gia hạn chỉ hiện khi người xem đọc được hợp đồng đó. `GET /api/processor-documents/due`: ô trống (không có ngày) luôn nằm cuối, cả khi xếp giảm dần; khóa phụ là id nên phân trang không lặp.
- Chuông: hợp đồng gia công đã hủy không nhắc (khớp màn hạn); hợp đồng thường giữ luật cũ.

## 3. Lỗi riêng của phân hệ

- 400: tên trùng sau bỏ dấu; mã gõ tay trùng; xóa tên còn mã gắn; ngày hết hạn trước ngày bắt đầu; dòng phạm vi không đúng một đối tượng, trùng dòng, nơi gia công chưa bật cờ, quan hệ ở dòng không phải nơi gia công; `replaces_id` của hồ sơ khác hoặc giấy đã ngưng; id mã không có hoặc ngoài phạm vi khi gắn tên; xóa mã, nhà cung cấp, công ty, thương hiệu hàng hóa đang nằm trong hồ sơ pháp lý.
- 422: chuỗi dài hơn cột, danh sách vượt trần, `document_url` không bắt đầu bằng http(s), ngày ngoài 1950 đến 2100, tham số T7 sai.
- Định mức: 400 khi vòng lặp hoặc chuỗi quá 10 tầng (câu lỗi nêu chuỗi mã), sửa cột bị khóa của bản đã hiệu lực (nêu tên cột), lưu dòng bản đã hiệu lực, lập bản thay từ bản không hiệu lực, lên hiệu lực bản không phải nháp, hết hiệu lực thiếu ghi chú, ghim bản sai mã, bung tràn số hoặc quá 5.000 dòng / 10 tầng, xóa mã / đơn vị / nhà cung cấp / công ty đang nằm trong định mức; 409 khi khóa ghi bị giữ quá thời gian chờ hoặc khóa chết; 422 khi `qty`, `levels`, độ dài chuỗi, số dòng quá 200 sai.
- Cặp mã nhà cung cấp: 400 khi trùng cặp (cùng mã bên họ sau khi bỏ khoảng trắng, dấu, hoa thường trong cùng bộ), mã hay nhà cung cấp đã ngưng lúc đặt mới, đơn vị bên họ không có, đặt mặc định cặp đã ngưng, ngưng cặp đã ngưng, mở lại cặp chưa ngưng, sửa ô then chốt của cặp đã ngưng, ghi chú sau khi ghép dài quá 500, duyệt xung đột mã bên họ, xóa mã / nhà cung cấp / đơn vị đang có cặp, đổi đơn vị tồn của mã còn cặp chưa ngưng; 403 thiếu `product.write` / `product.approve` hay thiếu cả `bom.read` lẫn `supplier.read`; 404 không có cặp hoặc ngoài phạm vi; 409 khóa chết / chờ khóa quá lâu (thử lại); 422 chuỗi dài hơn cột, hệ số sai dải, tình trạng ngoài 1 đến 3, danh sách id rỗng hay quá 500, khóa xếp lạ.

## 4. Bộ lọc danh sách

Chưa có.

### Đo thời lượng xem công thức (duoc-CR-818, module `formula_view_session`)

Tra tham số ở `/api/docs`, nhóm `formula-view-session`. Công tắc `formula_view_timing_enabled` (mặc định bật, màn Cấu hình hệ thống, nhóm `system`); `/api/auth/me` trả `formula_view_timing`. Số đo là **cận trên do trình duyệt khai, không phải bằng chứng** (máy chủ chỉ kẹp theo đồng hồ cơ sở dữ liệu); `span_seconds` là số duy nhất máy chủ tự thấy. Không thêm khóa quyền (`ENTITIES` giữ 97).

| Phương thức, đường | Quyền, phạm vi | Vào | Ra | Lỗi riêng |
|---|---|---|---|---|
| `POST /api/formula-view-sessions` | `bom.read`; `get_scoped` hành động `read` | `{bom_id}` (số nguyên, không chuỗi) | `{session_id, beat_seconds: 30, idle_seconds: 120}`; `session_id = null` khi công tắc tắt hoặc bản chỉ có bao bì | 404 bản không có hoặc ngoài phạm vi; 413 thân quá 2 KB; 422; **429** trần 20 lượt mỗi phút mỗi tài khoản (`core/rate_limit.py`, Redis hỏng thì cho qua) |
| `POST /api/formula-view-sessions/{sid}/beat` | đăng nhập; chỉ chủ phiên (không cần `bom.read`: phiên đã mở thì đo tiếp, dữ liệu đã ở trình duyệt) | `{seq, active_ms, visible_ms}`: `seq` 1 đến 100000, hai số đo 0 đến 120000, đều số nguyên | `{accepted, beat_count, closed}`; `accepted = false` khi gửi lại `seq` cũ, gửi dồn dưới 5 giây, hay công tắc đã tắt (kèm `closed = true`) | 404 phiên không có hoặc của người khác (không lộ phiên có tồn tại); 409 với `error.details.code`: `closed` (kèm `end_reason`, `beat_count`), `seq_gap` (kèm `beat_count`), `conflict` (hai nhịp chen nhau, kèm `beat_count` đọc lại) |
| `POST /api/formula-view-sessions/{sid}/end` | như nhịp | như nhịp | `{beat_count}` | 404; 409 `seq_gap`, `conflict`; phiên đã đóng: 200 không đổi gì; không chịu luật 5 giây, không có trần tần suất riêng |
| `GET /api/formula-view-stats?bom_id=&days=90` | `bom.read` **và** `bom.approve`; `get_scoped` hành động **`approve`** (không phải `read`) | `days` 1 đến 450 | `{items, period_days}`; mỗi dòng: `user_id, user_name, sessions, span_seconds, visible_seconds, active_seconds, longest_active_seconds, last_viewed_at, silent_sessions, unmeasured_views`, xếp theo `span_seconds` giảm; không email, không IP | 403 thiếu `bom.approve`; 404 bản ngoài phạm vi duyệt; 422 `days` ngoài khoảng |

- **Giao thức.** Mở, nhịp 30 giây khi tab hiện, đóng bằng `fetch(..., {keepalive: true})` kèm `Authorization: Bearer`. Đồng hồ chỉ ở cơ sở dữ liệu; thân không có trường giờ (`extra="forbid"`). Kẹp theo **tổng dồn**: mỗi nhịp cộng `min(khai, max(0, (lúc nhận - lúc mở) + 2 giây - đã có))`, nên `visible_ms <= (nhịp cuối - lúc mở) + 2 giây` sau mọi nhịp; `active_ms <= visible_ms`. Ghi bằng một câu `UPDATE ... WHERE beat_count = seq - 1 AND end_reason = 0` (chống gửi lại, chen nhau). Im quá 10 phút: phiên coi như đóng (nhịp sau 409 `closed`, việc đêm 04:25 đóng hẳn `TIMEOUT`); quá 4 giờ: đóng `CAP`.
- **Không ghi `tab_request_log`**: `/api/formula-view-sessions` nằm trong `SKIP_PATH_PREFIXES`; `/api/formula-view-stats` vẫn ghi (dấu vết ai xem số liệu).
- **`silent_sessions` (phiên rỗng):** phiên đã đóng (hay im quá 10 phút) mà `visible_ms` dưới 3 giây, trừ khi phiên **kế tiếp** của cùng người (theo id, mọi bản) bắt đầu trong khoảng từ 2 giây trước đến 10 giây sau lúc phiên này kết thúc (lướt qua bản). Phiên khác bắt đầu **trong lúc** phiên rỗng còn sống (tab khác) không tính là đi tiếp (rà mã N-1). Tính bằng một lượt quét cửa sổ `LEAD` theo người, không dùng truy vấn con tương quan (rà mã N-2). **`unmeasured_views`:** dòng `formula_view` của người đó trong kỳ không có phiên nào trỏ tới (gồm cả dòng có trước khi tính năng lên, và lượt mở bị 429). Hai số này cùng là *không đo được*.
- **Lịch sử của bản** (`GET /api/product-history?object=bom`): dòng *Xem công thức* thêm `view_active_seconds`, `view_visible_seconds`, `view_sessions` (tổng các phiên trỏ tới dòng đó) **chỉ khi** người xem có `bom.read` + `bom.approve` kèm phạm vi duyệt của bản; người khác không có ba khóa. Số câu SQL cố định.
- **Giới hạn đã biết (rà mã G-1, G-4, G-5):** (1) mở bị 429 (20 lượt mỗi phút mỗi tài khoản) thì không có phiên; lượt xem do `GET /api/boms/{id}` ghi vẫn nằm ở `formula_view` nên hiện ở `unmeasured_views`, không biến mất (bài `test_g4_*`); người duyệt lướt nhanh qua nhiều bản sẽ tự tạo tín hiệu *không đo được* giả. (2) `end` bằng `fetch keepalive` dùng token đang lưu, không làm mới: token hết hạn lúc rời trang thì `end` ăn 401, phiên nằm `OPEN` tới việc đêm, mất phần đo cuối (tối đa khoảng 30 giây và phần dư). (3) Thời lượng trên lịch sử chỉ gắn ở `object=bom`; dòng `formula_view` ở lịch sử đối tượng khác không có ba khóa `view_*` và không ghi *không đo được* (chủ ý, chờ xác nhận).
- **Nợ:** lời thông báo cho người xem hứa *liên hệ phòng Nhân sự để xem số liệu về mình*, nhưng **chưa có đường API nào cho người thường xem số của chính mình** (câu chờ chốt 3: không trên màn; Nhân sự xuất theo yêu cầu). Cần Nhân sự có quy trình thật (xuất từ cơ sở dữ liệu qua yêu cầu chính thức) hoặc làm đường riêng ở CR sau, và pháp chế xác nhận có đủ cho quyền của chủ thể dữ liệu.
- **`formula_view` thêm đường thứ bảy:** mở phiên gọi `log_formula_views` (chống lặp 10 phút sẵn) với chữ `(phiên xem)`, nên lần mở lại từ bộ đệm giao diện (không gọi GET) cũng để dấu.
- **Giữ 500 ngày** rồi xóa hẳn theo lô (không gói R2); kỳ số liệu tối đa 450 ngày để mép hạn không làm *không đo được* sai.

## 5. Thay đổi gần đây

| Ngày | CR | Đổi gì (thêm / sửa / bỏ đường) |
|---|---|---|
| 03/11/2026 | bao-CR-712 | Dựng bản đầu từ mã |
| 11/12/2026 | duoc-CR-812 | Thêm đường pháp lý sản phẩm: tên, hồ sơ, bên, phạm vi, giấy tờ, gắn tên cho mã, kiểm pháp lý, giấy sắp hết hạn |
| 12/12/2026 | duoc-CR-814 | Thêm đường định mức sản phẩm: danh sách, tra ngược, chi tiết, lập, sửa, xóa nháp, lưu dòng, bản thay, lên hiệu lực, đặt mặc định, hết hiệu lực, bung lượng; thẻ sản phẩm `/api/products/{id}/card` |
| 12/12/2026 | duoc-CR-815 | Thêm đường cặp mã nhà cung cấp: danh sách, chi tiết, thêm, sửa, xóa, duyệt một hay nhiều cặp, đặt mặc định, ngưng, mở lại; hàm đổi mã `resolve_supplier_items` cho Kho (không qua HTTP) |
| 12/12/2026 | duoc-CR-816 | Thêm đường lịch sử theo bản ghi `/api/product-history`; in, xuất một bản định mức; xuất danh sách tên pháp lý; ô chọn nơi gia công, ma trận nơi được phép, `allowed_processors` ở thẻ; `formula_view` ở sáu đường đọc; che nhật ký lúc đọc; đổi `legal_status` cần `legal_name.write` |
| 12/12/2026 | duoc-CR-815 (rà mã) | Duyệt lô: id không có hoặc ngoài phạm vi là 400 cùng một câu, cả lô không ghi gì; cặp đã ngưng không sửa mã bên họ, đơn vị, hệ số |
| 14/12/2026 | duoc-CR-818 | Thêm đo thời lượng xem công thức: `POST /api/formula-view-sessions` (+ `/{sid}/beat`, `/{sid}/end`), `GET /api/formula-view-stats`; ba khóa `view_*` ở dòng *Xem công thức* của `/api/product-history` (chỉ người duyệt); `/api/auth/me` thêm `formula_view_timing` |
| 14/12/2026 | bao-CR-818 | Thêm đường giấy phép nơi gia công, cờ hợp đồng gia công, hàm kiểm, màn hạn gộp; đổi đường hợp đồng có sẵn (lọc, trường mới, tự đặt cờ chỉ cho phòng Sản xuất, hỏi lại phạm vi đọc khi sửa); `license_count` ở chi tiết nhà cung cấp |
