# 20 — TRANG MÃ SẢN PHẨM NỐI VỚI KHO: TỒN DÙNG ĐƯỢC, LÔ, HẠN DÙNG

| | |
|---|---|
| Bản | 0.3 (23/12/2026, duoc-CR-879: thêm số **Đang về**); 0.2 (sửa theo lượt rà độc lập 22/12/2026: 10 câu sai, hai lỗi mã) |
| Ngày | 22/12/2026 |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Hiệu lực (đã chạy trên local, nhánh `erp-v2`; chưa deploy dev) |
| CR liên quan | duoc-CR-854 (làm phần này); dựa trên duoc-CR-813 (tab Tồn kho), bao-CR-810 (sổ kho, lô, hạn dùng, trang Chi tiết một mã) |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/production`: `components/product-stock-chips.tsx`, `components/product-stock-tab.tsx`, `components/stock-balance-card.tsx`, `utils/product-stock.ts`, `config/product-crud.tsx` (`chips`, `chipsSuffix`, tab `stock`) |
| Lớp dùng chung | `frontend-v2/src/shared/crud`: `types.ts` (`chipsSuffix`), `crud-detail-page.tsx`, `crud-detail-flat-layout.tsx` |
| Dùng lại của Kho | `modules/inventory/hooks/use-stock-balances.ts`, `modules/inventory/utils/lot-expiry.ts`, đường `appRoutes.inventory.stockItem` |
| Đường API | Chỉ ĐỌC `GET /api/stock/balances` và (số Đang về) `GET /api/stock/items/{mã}` của Kho, không thêm đường mới, không đổi máy chủ. Hợp đồng: [`../../kho/tai-lieu-ky-thuat/api.md`](../../kho/tai-lieu-ky-thuat/api.md) |
| Bài Help Center | Mục *4. Tồn kho, lô và hạn dùng ngay trên trang mã* của bài **Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm** (`backend/scripts/seed_help_san_pham_man_hinh_cr824.py`) |
| Cẩm nang Trợ lý | Ý *Trang mã nối với Kho* trong `backend/app/modules/ai_skill/seed_handbook/10-quy-trinh-thu-mua.md` |

> Nội dung ở đây, ở bài Help Center và ở cẩm nang phải khớp nhau. Đổi chữ trên nhãn, ngưỡng ngày hay luật tính thì sửa cả ba
> trong cùng đợt.

## 1. Vì sao có phần này

Sau khi anh Bảo làm xong sổ kho mới, lô và hạn dùng (bao-CR-810, 20–21/12/2026), trang chi tiết một mã sản phẩm vẫn chỉ có tab
**Tồn kho** liệt kê số dòng tồn, và nút ở đó dẫn sang màn Tồn kho chung, không mở đúng mã đang xem. Người phụ trách mã muốn
biết ba điều mà không phải sang phân hệ khác: **còn bao nhiêu dùng được**, **có lô nào sắp hoặc đã hết hạn không**, và **mở
nhanh chi tiết mã ở Kho**. Anh Được chọn ba việc 1, 2, 4 trong sáu đề xuất ngày 22/12/2026.

## 2. Người dùng thấy gì

Ví dụ trên local, mã `THUUI-NL1` (Nguyên liệu 1):

```
[THU UI] Nguyên liệu 1 (nhà cung cấp bán theo bao 25 kg)
# THUUI-NL1   Loại mã: Nguyên liệu   ĐVT: Kg   Đang dùng   [kho] Tồn dùng được: 5.250 Kg
```

### 2.1 Nhãn ở đầu trang

| Nhãn | Khi nào hiện | Chữ | Bấm vào |
|---|---|---|---|
| Tồn dùng được | Có quyền `stock.read`, đã nạp xong số tồn, có ít nhất một dòng tồn | **Tồn dùng được: N đơn vị**. Có tồn mà chưa dòng nào dùng được (ví dụ tất cả đang chờ kiểm) thì ghi **Tồn dùng được: 0 đơn vị**, không ghi Hết hàng. Rê chuột: *Tổng tồn X, dùng được Y (trong các kho bạn được xem)* | Mở tab **Tồn kho** (`?tab=stock`) |
| Hết hàng | Có quyền, không kho nào **trong phạm vi bạn được xem** còn mã này | **Hết hàng** (chữ mờ). Rê chuột: *Không còn tồn ở kho nào bạn được xem* | Mở tab **Tồn kho** |
| Có lô sắp hết hạn | Có ít nhất một lô **dùng được** còn từ 0 đến 30 ngày | Chữ cam | Mở tab **Tồn kho** |
| Có lô đã hết hạn | Có ít nhất một lô **dùng được** đã quá hạn | Chữ đỏ (thắng nhãn cam) | Mở tab **Tồn kho** |
| Hạn dùng: N ngày | Mã có `shelf_life_days` lớn hơn 0 (ô **Số ngày hạn dùng** anh Bảo thêm) | **Hạn dùng: 1.095 ngày** | Không bấm được (nhãn tĩnh) |

Số tồn là số **trong phạm vi người xem được giao**: máy chủ lọc dòng tồn theo phạm vi của quyền `stock` (`apply_scope`), nên
người chỉ được xem kho của pháp nhân A thấy tồn của pháp nhân A.

Bốn nhãn tồn và hạn lô (bốn dòng đầu bảng) **không hiện** khi:
- không có quyền `stock.read` (và **không gọi API**);
- mã là phí, dịch vụ hoặc đã tắt ô *Hàng tồn kho* mà không có dòng tồn nào: sổ kho không nhận mã này nên không ghi *Hết hàng* (duoc-CR-857);
- máy chủ báo *Chưa được giao kho nào* (`scope_message`): tab Tồn kho đã có câu giải thích, nhãn không nói *Hết hàng*;
- đang tải, tải lỗi (kể cả lỗi ở lần tải lại), hoặc máy chủ trả thiếu `items`.

Nhãn **Hạn dùng: N ngày** là thông tin của chính mã, **không cần** quyền kho: ai xem được mã đều thấy.

### 2.2 Tab Tồn kho

- Thêm cột **Hạn dùng** ngay sau cột **Lô**. Hai cột dựng cho cả bảng khi có ít nhất một dòng có lô (cùng luật với cột **Lô** sẵn có); dòng không lô trong bảng đó hiện `—`.
- Chữ trong ô:

  | Trường hợp | Ô hiện | Màu |
  |---|---|---|
  | Lô còn hơn 30 ngày | `30/06/2028` | thường |
  | Lô còn 1 đến 30 ngày | `01/01/2027 (còn 10 ngày)` | cam |
  | Lô hết hạn đúng hôm nay | `22/12/2026 (hết hạn hôm nay)` | cam, **chưa** tính là quá hạn |
  | Lô đã quá hạn | `21/12/2026 (đã hết hạn)` | đỏ |
  | Lô không ghi hạn, hoặc dòng không lô | `—` | mờ |

- Trên điện thoại, thẻ của dòng có lô hiện thêm ô **Hạn dùng** cùng chữ và màu như trên.
- Cạnh tổng tồn có số **Đang về** (duoc-CR-879), ví dụ *Đang về: 6.500 Chai*: số còn chờ nhận ở các đơn mua hàng đang mở, đã đổi ra
  đơn vị tồn, chưa nằm trong tổng tồn. Phần đặt theo đơn vị mà mã chưa từng nhận thì ghi riêng, ví dụ *và 10 Thùng chưa quy đổi*,
  không cộng thùng với chai. Mã đã hết hàng vẫn hiện số này. Không có gì đang về thì không ghi. Cần thêm quyền `purchase_order.read`.
- Nút **Mở màn Tồn kho** (màn chung) đổi thành **Xem chi tiết ở Kho**, mở `/inventory/items/<mã>` của phần Kho: số theo từng
  kho con, nhập xuất và tiền trong kỳ, đơn mua hàng liên quan, biểu đồ hàng vào ra. Mã có ký tự đặc biệt được mã hóa trong
  đường dẫn (`CPT 0075/A` thành `CPT%200075%2FA`).

## 3. Luật tính

| Luật | Nội dung | Nguồn |
|---|---|---|
| L1. Hàng dùng được | Dòng tồn có `bucket = usable` **và** không nằm ở kho đang vận chuyển (`site_kind = transit`) hay kho cảng (`port`). Máy chủ cũ chưa trả `bucket` thì lùi về: tình trạng thường (`condition = 1`) và hàng của mình (`owner_type = 1`) | Bản rà tích hợp Sản phẩm - Kho N3 ngày 16/12/2026; `utils/product-stock.ts` `isUsableStock` |
| L2. Số tồn ở nhãn | Cộng `qty` của các dòng dùng được; đơn vị lấy theo `unit_name` của dòng đầu | `sumStockQty` |
| L3. Trần dòng | Đọc tối đa 100 dòng tồn (`has_stock=1`, tức `qty > 0`). Máy chủ báo `total` lớn hơn số dòng nhận được thì nhãn và chữ rê chuột thêm dấu `+` (*Tồn dùng được: 10+ chai*) để không ai đọc nhầm phần đầu là con số đủ; tab ghi *hiện 100 / N dòng đầu*. Nhãn hạn lô cũng chỉ xét 100 dòng đó: lô nằm sau dòng 100 không được nhắc (một mã quá 100 dòng tồn là rất hiếm) | `PRODUCT_STOCK_PAGE_SIZE` |
| L4. Mức hạn | Ngày hôm nay theo giờ máy người xem. Còn từ 0 đến 30 ngày là **sắp hết hạn**, âm là **đã hết hạn**; hạn bằng hôm nay vẫn còn hạn, cùng luật máy chọn lô khi xuất kho (`lot_service.pick_order_sql`) | `inventory/utils/lot-expiry.ts` của anh Bảo, dùng lại nguyên |
| L5. Nhãn hạn chỉ xét lô dùng được | Lô quá hạn mà đã nằm ở ngăn lỗi, hủy, giữ hộ, hoặc số lượng 0, thì không nhắc nữa | `worstUsableExpiry` |
| L6. Một lần gọi | Nhãn và tab gọi `useStockBalances` với CÙNG bộ tham số `{ product_id, has_stock: 1, page_size: 100 }` (`buildProductStockParams`), nên TanStack Query dùng chung một mục cache: mở trang chỉ một request, bấm sang tab là có số ngay | `utils/product-stock.ts` |
| L7. Lỗi không làm vỡ trang | Đang tải, lỗi, hoặc máy chủ trả thiếu `items` thì nhãn không vẽ gì; lỗi đã có tab Tồn kho báo. Lỗi ở lần **tải lại** cũng ẩn nhãn: hook giữ dữ liệu cũ (`keepPreviousData`), hiện số cũ là nói sai | `product-stock-chips.tsx` |
| L8. Quyền, phạm vi và tiền | Thiếu `stock.read`: không gọi, không nhãn tồn, không tab. Số tồn chỉ gồm kho trong phạm vi được giao; chưa được giao kho nào thì không có nhãn. Cột **Giá trị** trong tab vẫn theo `stock_value.read` và phạm vi công ty như trước; nhãn không bao giờ hiện tiền (mã nhãn không đọc `value`) | duoc-CR-813, `product-stock-chips.tsx` |

## 4. Hợp đồng dữ liệu với Kho

Nhãn và bảng **chỉ đọc** `GET /api/stock/balances` của anh Bảo. Trang mã dựa vào các khóa dưới. Đổi TÊN khóa trong kiểu dùng chung
`inventory/types/stock-doc.ts` (`StockBalance`) thì typecheck báo lỗi ngay; cái nguy là **máy chủ đổi mà kiểu không đổi theo**, hoặc
**đổi nghĩa** một khóa: khi đó trang mã sai lặng lẽ. `bucket`, `site_kind` lại là khóa tùy chọn, máy chủ bỏ đi thì L1 lặng lẽ lùi
về luật cũ. Khi đổi, báo người giữ phần Sản phẩm và chạy `npx vitest run src/modules/production`.

| Khóa | Trang mã dùng để |
|---|---|
| `items`, `total` | Danh sách dòng và biết có bị cắt ở 100 dòng không (L3) |
| `qty`, `unit_name` | Số tồn và đơn vị (L2) |
| `bucket`, `site_kind`, `condition`, `owner_type` | Hàng dùng được (L1) |
| `lot_no`, `exp_date` | Cột Lô, cột Hạn dùng, nhãn hạn (L4, L5) |
| `scope_message` | Tab: câu *Chưa được giao kho nào* thay cho *không còn tồn*. Nhãn: có câu này thì không vẽ |
| `can_see_value`, `value` | Cột Giá trị của tab (không đổi; nhãn không đọc) |
| `id`, `warehouse_name`, `site_name`, `brand_name`, `condition_label` | Các cột còn lại của tab và thẻ điện thoại (khóa dòng, Kho, Thương hiệu, Tình trạng), có từ duoc-CR-813 |

Trang **Chi tiết một mã** của Kho nằm ở `/inventory/items/:productCode`, cùng chốt quyền `stock.read` với tab (route khai
`matchPaths` dưới mục menu **Tồn kho**). Đường này dựng từ **hai** hằng ở `shared/constants/app-routes.ts`: `stockItems` (route ở
`inventory/routes.tsx`, `matchPaths`, mục menu ẩn) và `stockItem(code)` (nút của tab). Đổi đường thì sửa **cả hai**; sửa mỗi
`stockItem` là nút dẫn vào trang không có route.

Số **Đang về** (`components/product-incoming-text.tsx`) đọc `GET /api/stock/items/{mã}`, cùng nguồn với trang *Chi tiết một mã* nên hai
nơi ra một con số. Khóa dùng: `kpi.incoming_qty`, `kpi.incoming_unconverted`, `can_see_incoming`, `scope_message`, `product.unit_name`.

## 5. Lớp dùng chung: `chipsSuffix`

`CrudConfig.chips` chỉ nhận chữ tĩnh tính từ bản ghi. Nhãn tồn phải tự gọi API nên lớp CRUD có thêm
`chipsSuffix?: (row) => ReactNode`, vẽ ngay sau các chip ở cả hai bố cục (thẻ danh tính `RecordIdentityCard` và bố cục phẳng
`CrudDetailFlatLayout`). Chỉ vẽ khi đã có bản ghi (trang Thêm mới không có). Màn khác cần nhãn tự nạp dữ liệu thì dùng chỗ
này, đừng nhồi vào `chips`.

## 6. Bài kiểm

| Tệp | Kiểm |
|---|---|
| `utils/product-stock.test.ts` | L1 (gồm nhánh máy chủ cũ), L2, L5, mức hạn xấu nhất qua ba thứ tự trộn, hạn bằng hôm nay, cùng bộ tham số cho nhãn và tab |
| `components/product-stock-chips.test.tsx` | Không quyền thì không gọi, không vẽ; đang tải không vẽ; thiếu `items` không vỡ; `scope_message` không vẽ; lỗi lúc tải lại không vẽ; chỉ cộng hàng dùng được; *Tồn dùng được: 0* khi chưa dòng nào dùng được; Hết hàng kèm chữ rê chuột; dấu `+` ở nhãn và chữ rê chuột; nhãn cam (`text-amber-700`), đỏ (`text-destructive`); lô hết hạn ở ngăn lỗi không nhắc; liên kết `?tab=stock` |
| `components/product-stock-tab.test.tsx` | Nút **Xem chi tiết ở Kho** mở đúng mã đã mã hóa; cột Hạn dùng chỉ khi có lô; chữ và màu của năm trường hợp (xa hạn thường, sắp hết cam, hết hạn hôm nay cam không đỏ, quá hạn đỏ, không ghi hạn gạch mờ) |
| `components/product-incoming-text.test.tsx` | Thiếu quyền thì không gọi; không cộng thùng với chai; không vẽ khi không có gì đang về, lỗi, số của mã trước |
| `config/product-crud.test.tsx` | Nhãn **Hạn dùng: N ngày** chỉ khi số ngày lớn hơn 0; có `chipsSuffix` |

Ngày trong bài kiểm cố định bằng `vi.setSystemTime`, không phụ thuộc ngày chạy. Kết quả 22/12/2026 sau bản 0.2: vitest
`src/modules/production` và `src/shared/crud` 942/942, typecheck và eslint không lỗi. Soát ảnh trên local khổ 1440 và iPhone 13 với mã
`THUUI-NL1`; nhãn cam và đỏ soát bằng cách đổi tạm hạn hai lô thử (`NL1-2612B` còn 14 ngày, `NL1-2611A` quá hạn) rồi trả lại ngày
gốc. Lần soát ảnh bắt được cột Hạn dùng hẹp làm cắt chữ *(còn 14 ngà…*: đã nới từ 190 lên 240px; duoc-CR-879 đặt 200px và cho xuống dòng để bảng vừa màn 1440 không cuộn ngang (người đã tự kéo cột thì
trình duyệt nhớ bề rộng cũ, bấm **Cột** để đặt lại).

Lượt rà độc lập 22/12/2026 (agent không được biết kết luận trước, so từng câu với mã): 92 câu, 77 đúng, 10 sai đã sửa ở bản 0.2,
trong đó hai lỗi nằm ở mã (nhãn *Hết hàng* bỏ qua phạm vi; nhãn hiện số cũ khi tải lại lỗi), đều có bài kiểm mới.

## 7. Chưa làm (không hứa trong bài hướng dẫn)

| Việc | Vì sao chưa | Ghi chú |
|---|---|---|
| Tab **Nhập xuất** (lịch sử vào ra của mã từ sổ kho) | Anh Được để đợt sau (mục 3 của đề xuất 22/12) | Nguồn: sổ kho KB02 hoặc `/api/stock/items/{code}/flow` |
| Mã hàng trên màn Kho bấm mở trang sản phẩm | Nằm trong mã của anh Bảo, cần báo trước (mục 5) | Chiều ngược của nút Xem chi tiết ở Kho |
| Ô **Theo dõi lô** (`track_lot`) trên biểu mẫu | Kho hiện ghi lô cho mọi mã, không đọc cờ này; chờ anh Bảo chốt (mục 6) | Cột đã có ở `tab_product` |
| Nhãn hạn theo ngưỡng riêng từng mã | Dùng chung 30 ngày của Kho cho nhất quán | Đổi thì đổi ở `lot-expiry.ts`, hai bên theo |

## 8. Lên dev

Không có migration, không đổi máy chủ. Deploy giao diện `erp` là có. Sau deploy chạy lại bài hướng dẫn và cẩm nang (lệnh xuất bản PHẢI có `--note`, thiếu thì lịch sử phiên bản ghi nhầm ghi chú mặc định của duoc-CR-670):

```bash
python scripts/seed_help_san_pham_man_hinh_cr824.py
python scripts/publish_handbook_update.py --only quy-trinh-thu-mua --note "Trang mã nối Kho: nhãn tồn, lô, hạn dùng (duoc-CR-854)"
python scripts/reindex_help_rag.py
```
