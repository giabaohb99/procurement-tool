# GỘP TỒN THEO THU MUA VÀO SỔ KHO SẢN XUẤT — THIẾT KẾ

| | |
|---|---|
| Bản | 0.4 |
| Ngày | 12/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp; chủ dự án đã duyệt hướng gộp; chưa lập trình |
| CR liên quan | Cấp số khi bắt đầu lập trình; nối tiếp bao-CR-810 và [thiết kế thủ kho nhận hàng](03-thu-kho-nhan-hang-theo-dmh.md) |

Tài liệu này là thiết kế, chưa phải mã. Căn cứ là mã thật trên `erp-v2` ngày 12/12/2026. Từ ngữ xem
[giải thích từ ngữ](../tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md).

**Bản 0.2** (chủ dự án chốt 12/12/2026): mã kho viết liền chữ và số; mã kho lỗi = mã kho thường + `L`; đổi mã kho cũ có gạch trong bước Bật sổ, đổi đồng loạt mọi chỗ tham chiếu; thêm cột **Mã liên kết** trên kho để tra mã cũ. **Mã sản phẩm không đổi.**

**Bản 0.3** theo lượt rà cuối: Bật sổ kiểm trước mọi dòng rồi mới ghi, dòng bẩn bỏ và cảnh báo; đơn vị thu mua khác đơn vị tồn; phạm vi theo từng công ty; ô *Dùng sổ kho* ở form kho dẫn về nút Bật sổ; phiếu tồn ban đầu miễn luật ghi lùi; kho `XL_` có tồn; migration quyền chỉ tự cấp `stock.read`, chép cả ghi đè phạm vi của người; báo cáo `/procurement` gác thêm `stock_value.read`.

**Bản 0.4** (chủ dự án chốt 12/12/2026): chưa cấp quyền xem tồn cho ai, kể cả Thu mua; chỉ quản trị hệ thống thấy. Bỏ migration tự
cấp quyền, thay bằng script chỉ in. Khi có dữ liệu thật, chủ dự án đưa danh sách người xem theo kho và loại kho (mục 6.2).

## 1. Mục đích

- **Một sổ kho duy nhất.** Tồn theo thu mua (`tab_inventory`, `tab_inventory_move`, `modules/inventory`) gộp vào sổ kho sản xuất.
  Mọi kho đang dùng, kể cả kho công ty, bật sổ kho sản xuất.
- **Một màn Tồn kho.** Bỏ nhóm menu *Tồn theo Thu mua* ở giao diện v2.
- Người đang xem được tồn **không mất quyền**.
- Linh hoạt: số liệu bẩn thì cảnh báo và để người chọn, không chặn cả đợt.

## 2. Tồn theo thu mua đang chạy thế nào

| Việc | Ở đâu | Điều cần biết |
|---|---|---|
| Tồn | `tab_inventory`: `company_id`, `warehouse_code`, `product_code`, `unit` (chữ), `qty`, `avg_cost`, `value` | Khóa theo **mã chuỗi** kho và mã hàng, không khóa ngoài. Số dẫn xuất từ `tab_inventory_move` |
| Phát sinh | `tab_inventory_move`: `ref_type` = `gr` (lần giao) hoặc `adjust` | Chỉ có nhập theo ĐMH và điều chỉnh tay; không có xuất |
| Ghi | `delivery_service.recompute_effects` gọi `inventory.service.apply_delivery` / `remove_delivery` (`delivery_service.py` dòng 66, 109); `POST /api/inventory/adjust` | Mỗi lần lưu ĐMH |
| Quyền | Khóa `inventory` (`read`, `write`), phạm vi `company` | Seed: năm vai trò có `inventory.read` |

## 3. Bật sổ cho mọi kho đang dùng

Mỗi nơi (kho công ty, nơi gia công) thành **một kho tổng có hai kho con**: kho thường và kho lỗi (`is_defect`, tệp 03 mục 3).
Kho đang có thành kho thường. Mã kho viết liền chữ và số (luật kiểm mã danh mục mới do việc khác làm); mã có gạch thì đổi ở mục 3.1. **Mã sản phẩm không đổi.**

Các bước dữ liệu (chưa chạy). Script để ở `backend/scripts/`, mặc định **chỉ in**, thêm `--apply` mới ghi:

| # | Bước | Ghi chú |
|---|---|---|
| 1 | Liệt kê kho đang dùng: mã kho có trong `tab_inventory` (số khác 0), trong lần giao và dòng ĐMH 24 tháng gần nhất, và kho đang hoạt động | Ra bảng: mã, tên, công ty, số mã hàng, số lượng, giá trị |
| 2 | Mã kho chưa có trong `tab_warehouse` | Tạo mới bằng `opening_import.prepare_warehouses`, hoặc gộp vào kho có sẵn bằng bảng tên gọi khác. Người chọn theo bảng bước 1 |
| 3 | Đổi mã kho có gạch thành viết liền (mục 3.1). Dựng kho tổng cho từng nơi (`is_group`), kho đang dùng thành kho con thường; thêm kho con lỗi (`is_defect`, mã = mã kho thường viết liền + `L`, ví dụ `NLDEGO` thành `NLDEGOL`) | Kho `XL_...` của phòng thành kho lỗi của nơi tương ứng: script đổi mã (mục 3.1) nhận thêm bảng cặp *XL_DEGO → NLDEGOL*, nên dòng `tab_inventory` của kho `XL_` đi theo sang kho lỗi, rồi Bật sổ lập tồn ban đầu cho kho lỗi như mọi kho. Sửa `opening_import`: dòng `XL_` nạp vào kho lỗi, không nạp vào kho chính với tình trạng *lỗi* nữa |
| 4 | Điền đơn vị tính cho mã còn trống | Lấy `tab_inventory.unit`, không thì đơn vị dòng ĐMH gần nhất, khi chỉ có một giá trị. Nhiều giá trị khác nhau thì liệt kê cho người chọn |
| 5 | Bật sổ từng kho con bằng nút **Bật sổ** (mục 4) | Kho tổng không bật sổ |
| 6 | Gán thủ kho ở kho tổng (`tab_warehouse_keeper`, tệp 03 mục 4.1) | |
| 7 | Cấp quyền tồn mới (mục 6) | Trước bước 5 của kho đầu tiên |

Bước 2 đến 4 làm ở màn danh mục kho và danh mục sản phẩm, không viết migration (trừ script đổi mã ở mục 3.1).

### 3.1. Đổi mã kho viết liền và Mã liên kết

**Đổi mã** làm trong bước Bật sổ của từng kho, bằng script `backend/scripts/doi_ma_kho.py`:

1. Mã mới = mã cũ bỏ mọi ký tự không phải chữ, số (`NL_DEGO` thành `NLDEGO`).
2. **Chạy thử** (mặc định): in danh sách *mã cũ → mã mới* và số dòng đụng ở từng bảng. `--apply` mới ghi.
3. Trùng thì **dừng và báo, không gộp**: mã mới đã là mã của kho khác, hai mã cũ ra cùng một mã mới, hoặc mã kho lỗi (`<mã mới>L`)
   đã có.
4. Ghi: mỗi kho **một giao dịch**: đổi `tab_warehouse.code`; điền mã cũ vào **Mã liên kết** (nối thêm nếu ô đã có chữ); đổi mọi cột
   tham chiếu mã kho dạng chuỗi bằng `UPDATE ... WHERE <cột> = <mã cũ>`; commit; ghi nhật ký.

| Bảng | Cột |
|---|---|
| `tab_po_item` | `warehouse_code` |
| `tab_po_delivery` | `warehouse_code` |
| `tab_goods_receipt` | `warehouse_code` |
| `tab_inventory`, `tab_inventory_move` | `warehouse_code` |
| `tab_purchase_request_item` | `warehouse_code` (cột `warehouse` là tên, không đổi) |

Bảng trên lấy theo `catalog/references.py` và grep `warehouse_code` ngày 12/12/2026. Script còn quét `information_schema` tìm mọi cột
tên có chữ `warehouse`: cột lạ chưa khai trong bảng trên thì **dừng và báo**, để người khai thêm rồi chạy lại. Bảng sổ kho, bảng gán
thủ kho nối kho bằng id nên không cần đổi. Nhật ký cũ, ghi chú tự do giữ nguyên chữ cũ (là lịch sử).

Chạy ngoài giờ làm: form ĐMH đang mở từ trước gửi lên mã cũ thì máy chủ tra theo Mã liên kết (dưới đây) và ghi mã mới.

**Cột mới `tab_warehouse.alias`** *Mã liên kết*: VARCHAR(255), người dùng sửa tự do, không theo luật viết liền; nhiều mã cách nhau
bằng dấu phẩy. Hàm chung `catalog.warehouse_rules.find_warehouse(db, text)` tra kho theo thứ tự, so không phân biệt hoa thường:

1. `code`;
2. `alias` (từng mã sau khi tách dấu phẩy);
3. như `opening_import` đang làm: Mã kho bên kế toán, rồi tên.

Bước nào khớp nhiều kho thì **báo** *Mã NL_DEGO khớp hai kho: NLDEGO, NLDEGO2*, không tự chọn. Dùng ở: nhập liệu ĐMH
(`po_import.resolve_wh`), nạp tồn ban đầu (`opening_import`, thay bảng tên gọi khác truyền vào), lưu lần giao và dòng ĐMH khi mã gửi
lên không có trong danh mục, ô tìm kho trên các màn.

**Hai ô khác nhau:**

| | Mã kho bên kế toán (`misa_code`, đã có) | Mã liên kết (`alias`, mới) |
|---|---|---|
| Dùng để | **Xuất ra** phần mềm kế toán: bảng kê, mã kho trên chứng từ gửi kế toán | **Đọc vào**: tra kho từ mã cũ, tên gọi khác trong tệp nhập, form cũ |
| Bao nhiêu giá trị | Đúng một, khớp chính xác bên MISA | Nhiều, cách nhau dấu phẩy |
| Ai sửa | Kế toán, khi bên MISA đổi | Người quản lý danh mục, tự do |

Đề xuất **giữ cả hai**: một ô là mã đầu ra phải đúng tuyệt đối, một ô là danh sách tên gọi đầu vào. Gộp làm một thì thêm tên gọi khác
sẽ làm sai mã gửi kế toán.

**Mã sản phẩm không đổi**, kể cả mã có gạch: `product_code` là hạt nối bảy bảng chứng từ, cấm đổi (luật nền của bảng sản phẩm).

## 4. Số đầu kỳ từng kho

**Chỉnh so với đề xuất ban đầu.** Không dùng phiếu kiểm kê bản nhẹ để nạp số đầu kỳ. Lý do: lúc xác nhận, `posting_service` tính
lại `book_qty` theo sổ (đang là 0) và ghi đè số đã điền (`_count_diffs`). Dùng phiếu **Nhập tồn ban đầu** đã có (`REASON_OPENING`,
`opening_import`); kiểm kê bản nhẹ để cho lần đếm sau.

Nút **Bật sổ** ở màn chi tiết kho. Quyền: `warehouse.write`, và `stock_doc.create` **trong phạm vi của từng công ty** có dòng tồn ở
kho đó; công ty ngoài phạm vi người bấm thì không lập phiếu cho công ty đó, cảnh báo *Không có quyền lập phiếu cho công ty X*.

Ô *Dùng sổ kho sản xuất* (`uses_stock_ledger`) trên form kho **không** bật trực tiếp được nữa: bấm vào thì hiện *Bật sổ bằng nút Bật
sổ để lập tồn ban đầu*. Tắt vẫn được, kèm cảnh báo *Lần giao về kho này sẽ không còn vào sổ*.

**Bước kiểm trước, chưa ghi gì** (giống cách `doc_service._sync_lines` kiểm dòng): với mỗi dòng `tab_inventory` của kho, tra mã hàng;
đơn vị tồn bằng `doc_service.resolve_stock_unit` (phải khớp danh mục đơn vị); thương hiệu (trống thì `DEGO`, phải có trong danh mục);
công ty. Dòng hỏng vào danh sách cảnh báo (bảng dưới), bỏ khỏi phiếu. Màn hiện danh sách đó **trước** khi người bấm xác nhận Bật sổ.

**Bước ghi**, một giao dịch:

1. `create_doc` (lần ghi đầu của giao dịch) lập phiếu nháp *Nhập tồn ban đầu* cho kho đó và từng công ty, ngày phiếu là ngày bật sổ.
2. Mỗi dòng `tab_inventory` của kho (theo `warehouse_code`) có số khác 0 thành một dòng phiếu:
   - `qty_requested` = `tab_inventory.qty` (*Số theo thu mua*, chỉ xem); `qty` = cùng số đó (người sửa được thành số đếm).
   - `unit_cost` = `avg_cost`; bằng 0 thì giá mua gần nhất (`opening_import.last_purchase_prices`); vẫn 0 thì để 0, hàm xác nhận cảnh báo.
   - Thương hiệu: `Product.brand_id`; trống thì **DEGO**. Tình trạng *thường*.
3. Đơn vị tồn còn trống mà khớp danh mục thì **máy điền vào mã** (đường máy, không cần `product.write`, chỉ điền khi trống, ghi nhật ký
   *Máy điền đơn vị khi bật sổ kho NLDEGO*). Đây là đường duy nhất Bật sổ ghi vào danh mục sản phẩm.
4. Thêm dòng mốc *Trước bật sổ* cho các lần giao của kho (tệp 03 mục 8.8).
5. Đặt `uses_stock_ledger = true`. Commit.

Phiếu tồn ban đầu **miễn luật 19** (ghi lùi quá số ngày cho phép): xác nhận trễ vài ngày sau khi bật vẫn được, ngày phiếu giữ là ngày bật sổ.

Bật sổ và chụp số thu mua chung một giao dịch nên không hở: lần nhận theo ĐMH trước lúc bật nằm trong số thu mua; sau lúc bật đi vào
sổ bằng phần chênh (tệp 03 mục 8).

Sau đó:

- **Kho chưa đếm:** người phụ trách xác nhận phiếu với số thu mua.
- **Kho đếm ngay hôm bật:** sửa `qty` thành số đếm rồi xác nhận. Màn phiếu hiện cột chênh *Số đếm − Số theo thu mua*.
- **Kho đếm về sau:** dùng kiểm kê bản nhẹ có sẵn (`POST /api/stock/docs/{id}/count-lines`, `count_service`); số sổ lúc đó đã đúng
  là số đầu kỳ cộng phát sinh.

Dòng không vào được phiếu thì **ghi vào danh sách cảnh báo** trên màn, không dừng cả kho:

| Ca | Cư xử |
|---|---|
| Mã hàng không có trong `tab_product` | Bỏ dòng, cảnh báo; người sửa mã rồi thêm dòng tay |
| Mã chưa có đơn vị tồn | Lấy `tab_inventory.unit` điền vào mã (bước ghi 3) nếu khớp danh mục đơn vị; không khớp thì bỏ dòng, cảnh báo |
| `tab_inventory.unit` khác đơn vị tồn của mã | Bỏ dòng, cảnh báo *Tồn thu mua tính bằng thùng, sổ tính bằng cái; thêm dòng tay với ô đơn vị giao dịch và hệ số*. Không đoán hệ số |
| Thương hiệu `DEGO` chưa có trong danh mục | Dừng cả kho trước bước ghi, báo khai thương hiệu (không tự tạo) |
| `qty` âm | Bỏ dòng, cảnh báo *Tồn thu mua âm, kiểm lại* |
| `company_id = 0` | Lấy `Warehouse.company_id`; trống thì công ty mặc định của thương hiệu; vẫn trống thì bỏ dòng, cảnh báo |
| Kho đã có phiếu tồn ban đầu đã xác nhận cho công ty đó (luật 25) | Không lập thêm; báo *Kho đã có tồn ban đầu* |
| Kho lỗi | Kho lỗi mới dựng: không có dòng thu mua, không lập phiếu. Kho lỗi từ kho `XL_` cũ: có dòng (đã đổi mã theo mục 3.1), lập như kho thường |

## 5. Từ lúc bật sổ

- **ĐMH → sổ kho:** theo đồng bộ hai chiều của tệp 03 mục 8.
- **`tab_inventory` vẫn ghi song song**, vì giao diện v1 trên prod (`thumua.degoholding.vn`) còn đọc. `recompute_effects` giữ nguyên
  hai lệnh gọi `apply_delivery`, `remove_delivery`. Từ đây số này chỉ còn nghĩa *nhập lũy kế theo ĐMH*, không trừ xuất, nên sẽ lệch
  dần với sổ; v1 chỉ để tham khảo.
- `POST /api/inventory/adjust` báo lỗi khi kho đã bật sổ: *Kho đã dùng sổ kho sản xuất, điều chỉnh bằng phiếu kho*.
- **Khi tắt v1 (đợt Đ-15):** bỏ hai lệnh gọi trong `recompute_effects`, bỏ router `/api/inventory`, khóa quyền `inventory`; hai bảng giữ
  chỉ đọc làm lịch sử, xóa bằng migration ở đợt sau.

## 6. Một màn Tồn kho và quyền

### 6.1. Nơi đang đọc tồn theo thu mua

| Nơi | Đọc gì | Chuyển thế nào |
|---|---|---|
| `dashboard/controller.py` (dòng 183, 362) | Giá trị tồn, số mã hết hàng, tám mã tồn thấp, tồn theo kho, gác `inventory.read` | Đọc `tab_stock_balance` với `apply_scope(..., "stock")`; giá trị chỉ khi có `stock_value.read`; tồn thấp so với `tab_stock_level` nếu có mức, không thì số nhỏ nhất |
| `report/controller.py` `/procurement` (dòng 384, 440, 514) | Tổng giá trị tồn, giá trị theo kho | Cộng `tab_stock_balance` qua `apply_scope(..., "stock")`; phần tồn kho chỉ trả khi người xem có `stock_value.read`, không thì để trống |
| `assistant/tools/erp_read_tool.py` (dòng 373) | Tài nguyên *Tồn kho* trỏ `list_inventory` | Trỏ `GET /api/stock/balances`; ô tiền theo `stock_value` |
| `agent_hub/telegram.py` (dòng 183) | Danh sách đường được đọc có `inventory` | Thêm `stock`; bỏ `inventory` ở Đ-15 |
| `product/service.py` (dòng 63), `product/sync_rules.py` (dòng 97) | Chặn xóa mã, đổi mã lan sang hai bảng | Giữ tới khi xóa bảng; bảng sổ kho nối mã bằng id nên không cần lan |
| `catalog/references.py`, `company/references.py`, `company/merge_service.py` | Chặn xóa kho, công ty; gộp công ty | Giữ tới khi xóa bảng |
| `core/entity_models.py`, `sync_phanloai.py` | Khai khóa `inventory`; script cũ | Giữ tới Đ-15 |
| frontend-v2 `inventory-dashboard-page`, `inventory-list-page`, `inventory-adjust-dialog`, `inventory-detail-dialog`, `inventory-product-picker`, `use-inventory`, `inventory-api` | Hai màn *Tổng quan*, *Tồn kho* theo thu mua | Xóa. Số liệu tổng quan đọc từ `/api/dashboard` đã chuyển ở dòng đầu |
| frontend-v2 `routes.tsx` (nhóm menu *Tồn theo Thu mua*) | Hai mục menu | Bỏ nhóm. `/inventory/stock` và `/inventory` chuyển hướng sang màn tồn của sổ (`/inventory/lookup`; Kho tổng `/inventory/total`, chi tiết một mã `/inventory/items/:code`, bao-CR-810 phần C), đổi tên mục thành **Tồn kho** |
| Giao diện v1 (`frontend/`) | `/api/inventory` | Không sửa (đóng băng) |

### 6.2. Quyền

- Màn Tồn kho mới gác `stock.read`; giá trị gác `stock_value.read`.
- **Bản 0.4 (chủ dự án chốt 12/12/2026): chưa cấp cho ai, chỉ quản trị hệ thống thấy tồn kho.** Dữ liệu kho hiện là dữ liệu thử.
  Khi có dữ liệu thật, chủ dự án đưa danh sách **người nào xem tồn, xem ở kho nào, loại kho nào**; lúc đó mới cấp và mới làm phạm
  vi theo kho / loại kho (xem dưới).
  - **Không có migration tự cấp quyền.** Không tự thêm `stock.read` hay `stock_value.read` cho vai trò đang có `inventory.read`, kể
    cả vai trò Thu mua. Seed chỉ để sẵn cho quản trị hệ thống (vai trò mẫu thủ kho chỉ có ở seed local).
  - Thay vào đó, một **script chỉ in** (không ghi) danh sách vai trò và người đang có `inventory.read`, để chủ dự án đối chiếu khi
    lập danh sách.
  - **Việc sau, chờ danh sách:** phạm vi xem tồn theo **kho** và **loại kho** cho từng người. `SCOPE_FIELDS` của `stock` hiện chỉ có
    `company`, chưa lọc được theo kho; cách làm dự kiến là bảng người xem kho nhiều với nhiều (giống `tab_warehouse_keeper` ở
    [tệp 03](03-thu-kho-nhan-hang-theo-dmh.md)) cộng thêm lọc loại kho. Thiết kế chi tiết khi có danh sách.
  - Bỏ menu *Tồn theo Thu mua* thì người Thu mua đang xem màn cũ sẽ không còn thấy tồn cho tới khi được cấp. Chủ dự án đã biết và
    chấp nhận vì dữ liệu đang là dữ liệu thử.
  - Đổi quyền trên màn vai trò thì bộ đệm quyền tự xóa; nếu cấp bằng script thì restart api hoặc chờ 60 giây.
- `inventory.write` (điều chỉnh tay) **không** đổi thành `stock_doc.*`: điều chỉnh ở sổ mới là phiếu, cấp riêng cho quản lý kho.
- Khóa `inventory` giữ tới Đ-15 cho v1.

## 7. Rủi ro và thứ tự làm

| Rủi ro | Cách giảm |
|---|---|
| Kho chưa bật sổ thì màn Tồn kho mới thiếu số | Làm màn mới sau khi bật sổ đủ các kho; trong lúc chuyển, màn mới hiện dòng *Kho chưa bật sổ* kèm số thu mua (cột *Nguồn: thu mua*), bỏ khi bật xong |
| Số thu mua bẩn (mã sai, đơn vị trống, âm, công ty 0) | Danh sách cảnh báo mục 4; bước 4 điền đơn vị trước |
| v1 và sổ mới lệch số | Chủ ý; báo người dùng v1 rằng số kho chuẩn ở giao diện v2 |
| Người đang xem tồn ở màn cũ không còn thấy tồn ở màn mới | Chủ ý (bản 0.4): dữ liệu đang là dữ liệu thử, chỉ quản trị hệ thống xem; script in danh sách người có `inventory.read` để chủ dự án lập danh sách cấp sau |
| Cấp theo công ty thì thấy rộng hơn kho được phép | Chưa cấp cho ai; làm phạm vi theo kho / loại kho khi có danh sách |
| Lần lưu ĐMH đúng lúc bấm Bật sổ | Một giao dịch; khe hở rất nhỏ; ba số đối chiếu của tệp 03 mục 8.8 sẽ lộ |
| Đổi mã kho làm lệch chỗ còn giữ mã cũ (tệp Excel ngoài, bộ lọc đã nhớ trên trình duyệt, cột lạ) | Script quét `information_schema`, dừng khi gặp cột lạ; Mã liên kết tra được mã cũ; chạy ngoài giờ làm |
| Mã mới trùng sau khi bỏ gạch | Script dừng và báo, không gộp |

**Thứ tự làm** (sau phần đồng bộ của tệp 03, vì dùng chung `capture` và đường ghi sổ):

1. Tệp 03: cờ kho lỗi, đồng bộ hai chiều, màn thủ kho.
2. Script chỉ in danh sách người đang có `inventory.read` (mục 6.2); không cấp quyền tự động.
3. Nút **Bật sổ** và phiếu tồn ban đầu từ thu mua (mục 4); sửa `opening_import` cho kho `XL_`.
4. Chạy bước dữ liệu mục 3 trên dev, rồi prod, từng kho.
5. Chuyển dashboard, báo cáo, trợ lý AI sang sổ; bỏ menu cũ, chuyển hướng tuyến; chặn `/api/inventory/adjust` cho kho đã bật sổ.
6. Đ-15: bỏ ghi `tab_inventory`, bỏ `/api/inventory`.

## 8. Tệp sẽ đụng khi lập trình

| Tệp | Việc |
|---|---|
| `backend/app/modules/stock/opening_import.py`, `controller.py` | Phiếu tồn ban đầu từ `tab_inventory`; nút Bật sổ; kho `XL_` thành kho lỗi |
| `backend/app/modules/catalog/model.py`, `schema.py`, `controller.py`, `warehouse_rules.py` | Cột `alias` (có `max_length`); hàm `find_warehouse`; đường *Bật sổ* |
| `backend/app/modules/import_tool/po_import.py`, `purchase_order/delivery_service.py`, `item_service.py` | Tra kho qua `find_warehouse` khi mã không có trong danh mục |
| `backend/app/modules/dashboard/controller.py`, `report/controller.py`, `assistant/tools/erp_read_tool.py`, `agent_hub/telegram.py` | Đọc sổ kho |
| `backend/app/modules/inventory/controller.py` | Chặn điều chỉnh khi kho đã bật sổ |
| `backend/migrations/versions/` | Cột `tab_warehouse.alias` (`server_default` rỗng); không có migration cấp quyền (bản 0.4) |
| `backend/scripts/` | Script bước dữ liệu mục 3 và `doi_ma_kho.py`, mặc định chỉ in |
| `frontend-v2/src/modules/inventory/` (`routes.tsx`, xóa các tệp tồn theo thu mua), `src/shared/constants/app-routes.ts` | Một màn Tồn kho, chuyển hướng tuyến cũ |
