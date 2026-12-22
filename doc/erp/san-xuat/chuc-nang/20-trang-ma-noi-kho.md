# 20 — TRANG MÃ SẢN PHẨM NỐI VỚI KHO: TỒN DÙNG ĐƯỢC, LÔ, HẠN DÙNG

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 22/12/2026 |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Hiệu lực (đã chạy trên local, nhánh `erp-v2`; chưa deploy dev) |
| CR liên quan | duoc-CR-854 (làm phần này); dựa trên duoc-CR-813 (tab Tồn kho), bao-CR-810 (sổ kho, lô, hạn dùng, trang Chi tiết một mã) |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/production`: `components/product-stock-chips.tsx`, `components/product-stock-tab.tsx`, `components/stock-balance-card.tsx`, `utils/product-stock.ts`, `config/product-crud.tsx` (`chips`, `chipsSuffix`, tab `stock`) |
| Lớp dùng chung | `frontend-v2/src/shared/crud`: `types.ts` (`chipsSuffix`), `crud-detail-page.tsx`, `crud-detail-flat-layout.tsx` |
| Dùng lại của Kho | `modules/inventory/hooks/use-stock-balances.ts`, `modules/inventory/utils/lot-expiry.ts`, đường `appRoutes.inventory.stockItem` |
| Đường API | Chỉ ĐỌC `GET /api/stock/balances` của Kho, không thêm đường mới, không đổi máy chủ. Hợp đồng: [`../../kho/tai-lieu-ky-thuat/api.md`](../../kho/tai-lieu-ky-thuat/api.md) |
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
| Tồn dùng được | Có quyền `stock.read` và đã nạp xong số tồn | **Tồn dùng được: N đơn vị**. Rê chuột: *Tổng tồn X, dùng được Y* | Mở tab **Tồn kho** (`?tab=stock`) |
| Hết hàng | Có quyền, không kho nào còn mã này | **Hết hàng** (chữ mờ) | Mở tab **Tồn kho** |
| Có lô sắp hết hạn | Có ít nhất một lô **dùng được** còn từ 0 đến 30 ngày | Chữ cam | Mở tab **Tồn kho** |
| Có lô đã hết hạn | Có ít nhất một lô **dùng được** đã quá hạn | Chữ đỏ (thắng nhãn cam) | Mở tab **Tồn kho** |
| Hạn dùng: N ngày | Mã có `shelf_life_days` lớn hơn 0 (ô **Số ngày hạn dùng** anh Bảo thêm) | **Hạn dùng: 1.095 ngày** | Không bấm được (nhãn tĩnh) |

Không có quyền `stock.read` thì ba nhãn đầu không hiện và **không gọi API**. Nhãn **Hạn dùng: N ngày** là thông tin của chính
mã nên ai xem được mã đều thấy.

### 2.2 Tab Tồn kho

- Thêm cột **Hạn dùng** ngay sau cột **Lô**, chỉ dựng khi có ít nhất một dòng có lô (cùng luật với cột **Lô** sẵn có).
- Chữ trong ô:

  | Trường hợp | Ô hiện | Màu |
  |---|---|---|
  | Lô còn hơn 30 ngày | `30/06/2028` | thường |
  | Lô còn 1 đến 30 ngày | `01/01/2027 (còn 10 ngày)` | cam |
  | Lô hết hạn đúng hôm nay | `22/12/2026 (hết hạn hôm nay)` | cam, **chưa** tính là quá hạn |
  | Lô đã quá hạn | `21/12/2026 (đã hết hạn)` | đỏ |
  | Lô không ghi hạn, hoặc dòng không lô | `—` | mờ |

- Trên điện thoại, thẻ của dòng có lô hiện thêm ô **Hạn dùng** cùng chữ và màu như trên.
- Nút **Mở màn Tồn kho** (màn chung) đổi thành **Xem chi tiết ở Kho**, mở `/inventory/items/<mã>` của phần Kho: số theo từng
  kho con, nhập xuất và tiền trong kỳ, đơn mua hàng liên quan, biểu đồ hàng vào ra. Mã có ký tự đặc biệt được mã hóa trong
  đường dẫn (`CPT 0075/A` thành `CPT%200075%2FA`).

## 3. Luật tính

| Luật | Nội dung | Nguồn |
|---|---|---|
| L1. Hàng dùng được | Dòng tồn có `bucket = usable` **và** không nằm ở kho đang vận chuyển (`site_kind = transit`) hay kho cảng (`port`). Máy chủ cũ chưa trả `bucket` thì lùi về: tình trạng thường (`condition = 1`) và hàng của mình (`owner_type = 1`) | Bản rà tích hợp Sản phẩm - Kho N3 ngày 16/12/2026; `utils/product-stock.ts` `isUsableStock` |
| L2. Số tồn ở nhãn | Cộng `qty` của các dòng dùng được; đơn vị lấy theo `unit_name` của dòng đầu | `sumStockQty` |
| L3. Trần dòng | Đọc tối đa 100 dòng tồn (`has_stock=1`). Máy chủ báo `total` lớn hơn số dòng nhận được thì nhãn thêm dấu `+` (*Tồn dùng được: 10+ chai*) để không ai đọc nhầm phần đầu là con số đủ; tab ghi *hiện 100 / N dòng đầu* | `PRODUCT_STOCK_PAGE_SIZE` |
| L4. Mức hạn | Ngày hôm nay theo giờ máy người xem. Còn từ 0 đến 30 ngày là **sắp hết hạn**, âm là **đã hết hạn**; hạn bằng hôm nay vẫn còn hạn, cùng luật máy chọn lô khi xuất kho (`lot_service.pick_order_sql`) | `inventory/utils/lot-expiry.ts` của anh Bảo, dùng lại nguyên |
| L5. Nhãn hạn chỉ xét lô dùng được | Lô quá hạn mà đã nằm ở ngăn lỗi, hủy, giữ hộ, hoặc số lượng 0, thì không nhắc nữa | `worstUsableExpiry` |
| L6. Một lần gọi | Nhãn và tab gọi `useStockBalances` với CÙNG bộ tham số `{ product_id, has_stock: 1, page_size: 100 }` (`buildProductStockParams`), nên TanStack Query dùng chung một mục cache: mở trang chỉ một request, bấm sang tab là có số ngay | `utils/product-stock.ts` |
| L7. Lỗi không làm vỡ trang | Đang tải, lỗi, hoặc máy chủ trả thiếu `items` thì nhãn không vẽ gì; lỗi đã có tab Tồn kho báo | `product-stock-chips.tsx` |
| L8. Quyền và tiền | Thiếu `stock.read`: không gọi, không nhãn, không tab. Cột **Giá trị** trong tab vẫn theo `stock_value.read` và phạm vi công ty như trước; nhãn không bao giờ hiện tiền | duoc-CR-813 |

## 4. Hợp đồng dữ liệu với Kho

Phần này **chỉ đọc** `GET /api/stock/balances` của anh Bảo. Trang mã dựa vào các khóa dưới; đổi tên hay đổi nghĩa khóa nào thì
trang mã sai lặng lẽ (không lỗi build vì kiểu nằm ở `inventory/types/stock-doc.ts` dùng chung). Khi đổi, báo người giữ phần Sản
phẩm và chạy `npx vitest run src/modules/production`.

| Khóa | Trang mã dùng để |
|---|---|
| `items`, `total` | Danh sách dòng và biết có bị cắt ở 100 dòng không (L3) |
| `qty`, `unit_name` | Số tồn và đơn vị (L2) |
| `bucket`, `site_kind`, `condition`, `owner_type` | Hàng dùng được (L1) |
| `lot_no`, `exp_date` | Cột Lô, cột Hạn dùng, nhãn hạn (L4, L5) |
| `scope_message` | Câu *Chưa được giao kho nào* thay cho *không còn tồn* |
| `can_see_value`, `value` | Cột Giá trị (không đổi) |

Trang **Chi tiết một mã** của Kho nằm ở `/inventory/items/:productCode`, cùng chốt quyền `stock.read` với tab (route khai
`matchPaths` dưới mục menu **Tồn kho**). Đổi đường này thì sửa `appRoutes.inventory.stockItem`; tab gọi qua hàm đó nên tự theo.

## 5. Lớp dùng chung: `chipsSuffix`

`CrudConfig.chips` chỉ nhận chữ tĩnh tính từ bản ghi. Nhãn tồn phải tự gọi API nên lớp CRUD có thêm
`chipsSuffix?: (row) => ReactNode`, vẽ ngay sau các chip ở cả hai bố cục (thẻ danh tính `RecordIdentityCard` và bố cục phẳng
`CrudDetailFlatLayout`). Chỉ vẽ khi đã có bản ghi (trang Thêm mới không có). Màn khác cần nhãn tự nạp dữ liệu thì dùng chỗ
này, đừng nhồi vào `chips`.

## 6. Bài kiểm

| Tệp | Kiểm |
|---|---|
| `utils/product-stock.test.ts` | L1 (gồm nhánh máy chủ cũ), L2, L5, mức hạn xấu nhất theo mọi thứ tự, hạn bằng hôm nay, cùng bộ tham số cho nhãn và tab |
| `components/product-stock-chips.test.tsx` | Không quyền thì không gọi, không vẽ; đang tải không vẽ; thiếu `items` không vỡ; chỉ cộng hàng dùng được; Hết hàng; dấu `+`; nhãn cam, đỏ; lô hết hạn ở ngăn lỗi không nhắc; liên kết `?tab=stock` |
| `components/product-stock-tab.test.tsx` | Nút **Xem chi tiết ở Kho** mở đúng mã đã mã hóa; cột Hạn dùng chỉ khi có lô; chữ và màu bốn trường hợp; hạn bằng hôm nay không đỏ |
| `config/product-crud.test.tsx` | Nhãn **Hạn dùng: N ngày** chỉ khi số ngày lớn hơn 0; có `chipsSuffix` |

Ngày trong bài kiểm cố định bằng `vi.setSystemTime`, không phụ thuộc ngày chạy. Kết quả 22/12/2026: vitest `src/modules/production`
và `src/shared/crud` 939/939, typecheck và eslint sạch. Soát ảnh trên local khổ 1440 và iPhone 13 với mã `THUUI-NL1`.

## 7. Chưa làm (không hứa trong bài hướng dẫn)

| Việc | Vì sao chưa | Ghi chú |
|---|---|---|
| Tab **Nhập xuất** (lịch sử vào ra của mã từ sổ kho) | Anh Được để đợt sau (mục 3 của đề xuất 22/12) | Nguồn: sổ kho KB02 hoặc `/api/stock/items/{code}/flow` |
| Mã hàng trên màn Kho bấm mở trang sản phẩm | Nằm trong mã của anh Bảo, cần báo trước (mục 5) | Chiều ngược của nút Xem chi tiết ở Kho |
| Ô **Theo dõi lô** (`track_lot`) trên biểu mẫu | Kho hiện ghi lô cho mọi mã, không đọc cờ này; chờ anh Bảo chốt (mục 6) | Cột đã có ở `tab_product` |
| Nhãn hạn theo ngưỡng riêng từng mã | Dùng chung 30 ngày của Kho cho nhất quán | Đổi thì đổi ở `lot-expiry.ts`, hai bên theo |

## 8. Lên dev

Không có migration, không đổi máy chủ. Deploy giao diện `erp` là có. Sau deploy chạy lại bài hướng dẫn và cẩm nang:

```bash
python scripts/seed_help_san_pham_man_hinh_cr824.py
python scripts/publish_handbook_update.py --only quy-trinh-thu-mua
python scripts/reindex_help_rag.py
```
