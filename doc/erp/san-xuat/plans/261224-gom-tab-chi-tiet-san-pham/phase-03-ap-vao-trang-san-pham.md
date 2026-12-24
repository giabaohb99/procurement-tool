# Phase 03: áp vào trang mã sản phẩm

Cỡ: **vừa**. Chờ: 01, 02 và CR-895 đã commit (cùng sửa khối Thuộc tính). Trạng thái: chờ. Tổng quan: [plan.md](plan.md).

## Kiểm kê chín tab

Tần suất là **ước đoán theo nghiệp vụ**, chưa có số đo: đường dẫn ghi nhận sử dụng bị cắt phần sau dấu hỏi (`BE/usage_profile/route_pattern.py`)
nên không tách được từng tab.

| Thẻ (`tab=`) | Dữ liệu và độ dài | Quyền thấy | API khi mở | Ghi dấu | Tần suất | Mở sẵn |
|---|---|---|---|---|---|---|
| 1. Thông tin | Biểu mẫu, ảnh, thuộc tính; dài | `product.read` | chi tiết mã (đã có) | không | cao | **có** |
| 2. Định mức `bom` | Bảng bản, 20 dòng một trang | `bom.read` | `/api/boms?product_id=` | không (sau phase 01) | cao với thành phẩm | nhớ |
| 3. Dùng trong sản phẩm `where-used` | Bảng, 50 dòng một trang | `bom.read` | `/api/boms/where-used` | **có** | vừa | **không nhớ** |
| 4. Tồn kho `stock` | Bảng, thường ngắn | `stock.read` | `/api/stock/balances` (nhãn đầu trang đã gọi cùng tham số) | không | cao | nhớ |
| 5. Lịch sử mua hàng `purchase-history` | Bảng phân trang, có thể dài | `product.read` | `/api/products/{mã}/purchase-history` | không | cao với vật tư | nhớ |
| 6. Mã nhà cung cấp `supplier-codes` | Bảng, tối đa 200 | `bom.read` hoặc `supplier.read` | danh sách cặp mã | không | vừa | nhớ |
| 7. Pháp lý `legal` | Ngắn | `legal_name.read` | kiểm pháp lý một mã | không | vừa | nhớ |
| 8. Tệp đính kèm `files` | Hai khối tệp, ngắn | `product.read` | tệp thiết kế, tệp chứng nhận | không | thấp | nhớ |
| 9. Lịch sử thay đổi `change-history` | Dòng thời gian, dài dần | `product.read` | `/api/product-history` | không | thấp | nhớ |

Không thẻ nào cần đứng riêng: bảng dài đều đã phân trang, phần nặng nhất (chi tiết bản) đã có trang của nó.

## Bản phác màn 1280

```
+----------+---------------------------------------------------------------------------+
| thanh    | <- Danh sách sản phẩm              [In tem] [Nhân bản] [Lưu] [Xóa]  (dính)|
| bên      +---------------------------------------------------------------------------+
|          | Chai PET 500ml   TP-0123 · Thành phẩm · Tồn dùng được: 1.200 Cái          |
|          +---------------------------------------------------------------------------+
|          | v Thông tin                                                               |
|          |   [ảnh] [ảnh] [+]                                                         |
|          |   Loại mã  [Thành phẩm      v]     Phân loại hàng [Chai            v]     |
|          |   Mã hàng  TP-0123                 Tên hàng       [Chai PET 500ml   ]     |
|          |   Thuộc tính ...                                                          |
|          |   > Thông tin thêm   2 ô đã nhập                                          |
|          +---------------------------------------------------------------------------+
|          | v Định mức   3 bản, 1 hiệu lực                                            |
|          |                                  [Tải lại] [Cột] [+ Lập bản mới]          |
|          |   So Mã định mức    Bản Trạng thái      Làm tại   Công thức  Dòng  Hiệu lực   Cập nhật |
|          |   [ ] BDM_TP0123_03  3  Nháp            NM Tân Á  1 Chai     8 (!) -          20/12    |
|          |   [ ] BDM_TP0123_02  2  Hiệu lực  MĐ    NM Tân Á  1 Chai     8     01/10      01/10    |
|          |   [ ] BDM_TP0123_01  1  Hết hiệu lực    Tại nhà   1 Chai     7     01/06-30/9 30/09    |
|          +---------------------------------------------------------------------------+
|          | > Dùng trong sản phẩm   4 dòng định mức                                   |
|          | > Tồn kho               Tồn dùng được 1.200 Cái                           |
|          | > Lịch sử mua hàng      12 lần mua                                        |
|          | > Mã nhà cung cấp       3 cặp, 1 chờ duyệt                                |
|          | > Pháp lý               Đã gắn tên · Hoàn thành                           |
|          | > Tệp đính kèm          2 tệp                                             |
|          | > Lịch sử thay đổi                                                        |
+----------+---------------------------------------------------------------------------+
```

`v` là đang mở, `>` là đang đóng, `MĐ` là nhãn Mặc định. Mỗi mục là một thẻ một khung, thân bên trong không vẽ khung riêng. Dữ liệu là ví dụ.

## Bản phác điện thoại 390

```
+--------------------------------------+
| <-            [tem] [nhân bản] [Lưu] |  dính
+--------------------------------------+
| Chai PET 500ml                       |
| TP-0123 · Tồn dùng được 1.200 Cái    |
+--------------------------------------+
| > Thông tin                          |  bấm để gập / mở
+--------------------------------------+
| v Định mức                           |
|   3 bản, 1 hiệu lực                  |
|              [tải lại] [Lập bản mới] |
| BDM_TP0123_03                 [Nháp] |
| [NM Tân Á] [Bản 3] [8 dòng]        > |
| ------------------------------------ |
| BDM_TP0123_02       [MĐ] [Hiệu lực]  |
| [NM Tân Á] [Bản 2] [8 dòng]        > |
+--------------------------------------+
| > Dùng trong sản phẩm                |
|   4 dòng định mức                    |
+--------------------------------------+
| > Tồn kho                            |
|   Tồn dùng được 1.200 Cái            |
+--------------------------------------+
| ... các thẻ còn lại, cao từ 44px     |
+--------------------------------------+
```

Bản nháp vẽ Thông tin đang gập để thấy cả trang; thật ra mở sẵn. Ở 390 số tóm tắt xuống dòng dưới tiêu đề, vùng bấm tối thiểu 44px.

## Tệp

- Sửa `SX/config/product-crud.tsx` (`detailLayout: 'sections'`, dồn thứ tự thẻ), `SX/config/product-detail-tabs.tsx`, `product-crud.test.tsx`.
- Sửa `SX/components/product-tab-section.tsx`: trong thẻ gập thì bỏ `Card` và bỏ `title` trùng tên thẻ, giữ cụm nút. Ngoài thẻ (trang nhà cung
  cấp, trang tên pháp lý) không đổi.
- Sửa `SX/components/product-files-tab.tsx`, `FE/modules/procurement/components/document-attachments-card.tsx`: prop `bare` (mặc định tắt) bỏ khung;
  tệp này nhiều màn Thu mua dùng nên chỉ thêm prop.
- Sửa `FE/shared/crud/crud-form-fields.tsx`: nhóm gập sẵn khi `divided` thì chỉ còn vạch ngăn; `product-crud.tsx` bật `divideFormSections`.
- Dời `SX/hooks/use-unsaved-guard.ts` sang `FE/shared/hooks/` kèm tùy chọn `ignoreSearch`; sửa hai nơi đang import.
- Sửa `SX/components/product-legal-tab.tsx`: nhận `formDirty`. `CrudTab.render` thêm đối số thứ hai `{ formDirty }`, màn cũ không cần đổi.
- Gỡ `prefetchProductBoms` và bài kiểm (bố cục mới không nạp trước). Giữ cơ chế `prefetch` của lớp chung.
- Sửa `product-stock-tab.tsx`, `product-supplier-code-tab.tsx`: khai `filtersActive={false}`. Không khai thì tham số `bom`, `wu` trên URL làm bảng
  khác trong cùng trang hiện nhầm nút *Xóa lọc* (`filter-reset-button.tsx`, `hasUrlFilter`).
- Sửa `product-stock-chips.tsx`: chỉ chữ *tab Tồn kho* thành *phần Tồn kho*. Soát chữ *tab* tương tự trong `SX` (ví dụ gợi ý ô Tên pháp lý).

## Đường dẫn cũ (đã grep giao diện, backend, HDSD, công cụ AI)

| Nơi sinh | Đích | Sau khi đổi |
|---|---|---|
| `utils/bom-links.ts:12,13` | `tab=bom`, có hoặc không `bom=` | `:12` đã sửa ở phase 01, `:13` giữ |
| `components/bom-header-form.tsx:72`, `hooks/use-bom-edit-handlers.ts:42`, `pages/bom-detail-page.tsx:70` | `tab=bom` | giữ, mở thẻ, cuộn, tô dòng |
| `components/bom-where-used-tab.tsx:93` | đặt `tab: 'bom'` ngay trong trang | giữ, thẻ Định mức mở và cuộn |
| `components/legal-name-products-table.tsx:56` | `tab=legal` | giữ |
| `components/product-stock-chips.tsx:12` | `?tab=stock` | giữ |
| `utils/supplier-code-links.ts:15` | `tab=supplier-codes` | giữ |

Backend và công cụ AI chỉ dẫn tới `/production/products/{id}` trần (`BE/assistant/tools/erp_read_tool.py:221,228`), không kèm `tab`. Thông báo có
`tab=licenses` là của trang **nhà cung cấp**, không thuộc việc này. HDSD chỉ nhắc bằng chữ. Tham số `wu` của thẻ Dùng trong sản phẩm giữ nguyên.

## Bước làm

1. Bật bố cục, xếp thứ tự, `rememberOpen: false` cho `where-used`.
2. Bỏ khung thừa theo danh sách trên; soi từng thẻ ở trạng thái rỗng, lỗi, có dữ liệu. Khung các nhóm thuộc tính là việc CR-895, không đụng.
3. Biểu mẫu sửa dở mà bấm Gắn / Đổi / Bỏ tên hoặc Đổi trạng thái pháp lý: nhắc lưu trước, cùng câu với `product-biz-status-control.tsx`.
4. Cảnh báo rời trang: chỉ hỏi khi đổi `pathname`; tắt trong lúc xóa bản ghi; lưu xong thì hết hỏi.
5. Kiểm nút Lưu chạy khi Thông tin đang đóng.

## Bài kiểm

- Mở trang trần, `localStorage` trống: `apiGet` chỉ nhận chi tiết mã, danh mục của ô chọn, thuộc tính, ảnh, tồn (nhãn đầu trang). Có danh sách
  cấm cho các API ở mục 4 của `plan.md`.
- Bộ tham số tám khóa `?tab=`: đúng thẻ mở, các thẻ khác đóng. Người chỉ có `product.read`: còn bốn thẻ (Thông tin, Lịch sử mua hàng, Tệp, Lịch sử thay đổi), `?tab=bom` không mở gì.
- Mở *Dùng trong sản phẩm*, tải lại trang không có `tab`: thẻ đóng, không gọi API.
- Sửa ô rồi mở thẻ: không hỏi; sửa ô rồi bấm dòng định mức: có hỏi. Sửa dở rồi gắn tên pháp lý: bị nhắc, chữ còn nguyên.
- URL có `?bom=` hoặc `?wu=`: bảng Tồn kho, Mã nhà cung cấp không hiện nút *Xóa lọc*.
- `ProductTabSection` ngoài thẻ vẫn có `Card`; `DocumentAttachmentsCard` không khai `bare` vẫn như cũ.

## Xong khi

Các bài trên xanh; ảnh 1280 và 390 không có khung lồng khung mới; chạy bài kiểm của `procurement` quanh thẻ tệp và `shared` đều xanh.

## Rủi ro

| Rủi ro | Mức | Giảm |
|---|---|---|
| Mất chữ đang gõ khi thẻ khác ghi dữ liệu | cao | Bước 3; soát mọi lệnh ghi làm mới khóa `/api/products` |
| Trang dài khi mở nhiều thẻ | vừa | Mặc định đóng, phân trang, đóng lại một chạm |
| Người nhớ thẻ mở sẵn thì mỗi lần vào gọi thêm API | thấp | Do chính họ chọn; thẻ ghi dấu không bao giờ nhớ |
| Xung đột với CR-895 | cao nếu làm ngay | Chờ commit rồi mới bắt đầu |
| Người quen dải tab không tìm thấy | vừa | Giữ nguyên tên thẻ, thông báo ở HDSD |
