# Phase 05. Danh sách mã có cột pháp lý và định mức, tệp của mã, mã nhà cung cấp, nhật ký, xuất Excel

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Xong** (đợt 3a máy chủ, 3b giao diện, rà mã độc lập đã sửa; menu Nhật ký sản phẩm riêng đã làm ở duoc-CR-915; còn: tách `product-crud.tsx` 309 dòng; chờ ca tay B1 đến B6) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 4,5 ngày. Đợt 3. Làm sau [phase 04](phase-04-tra-cuu-dinh-muc.md). Chặn bởi BE-1 (D1), BE-5 (xuất B05), BE-6 (xuất
B13), BE-7 (xuất danh sách mã); mục nào chưa có backend thì bỏ qua mục đó, không làm nửa vời. Căn cứ: B01, B13, B15 ở
[02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); nợ P9 ở mục 7 của [CR-817](../261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md).

## 1. Việc

| # | Việc | Gác | Backend |
|---|---|---|---|
| 1 | Hai cột trên danh sách mã: *Có định mức* (dấu tích khi có bản hiệu lực), *Pháp lý* (nhãn chín giá trị); lọc nhanh *Có định mức* (có / chưa). **Trước khi BE-1 có**: cột *Trạng thái pháp lý* dùng `legal_status_label` (ba giá trị lưu sẵn, máy chủ đã trả), xếp được theo `legal_status`; cột *Có định mức* chưa có | `product.read`; ô *Pháp lý* trống (`<span>—</span>`) khi máy chủ trả `null` (thiếu `legal_name.read`), cột chín giá trị không xếp | BE-1 (phần chín giá trị, định mức) |
| 2 | Tab *Tệp thiết kế, chứng nhận* trên trang mã: hai khối `DocumentAttachmentsCard` loại `product_artwork`, `product_certificate` | Xem `product.read`; tải lên, xóa `product.write` | Có sẵn |
| 3 | Màn *Mã nhà cung cấp* (B13) `/production/supplier-codes`: gộp màn duyệt (quyết 15); mục menu `entities: ['bom','supplier']` thay mục cũ gác `product.approve`; `routes.test.ts` gõ thẳng URL không quyền bị chặn | Một trong `bom.read`, `supplier.read`; duyệt `product.approve` | Có sẵn; xuất cần BE-6 |
| 4 | Lối tắt nhật ký (B15): màn *Nhật ký thao tác* có sẵn hiểu ba loại đối tượng `bom`, `legal_name`, `product_supplier_code` (nhãn, đường mở bản ghi); mục menu *Nhật ký Sản phẩm* mở màn đó lọc sẵn | Theo quyền sẵn có của màn nhật ký | Có sẵn |
| 5 | Ẩn khối *Hoạt động* ở tab Thông tin của trang mã (trùng tab Lịch sử thay đổi): cờ tùy chọn `hideActivity` ở `shared/crud/types.ts` | | Không |
| 6 | Nút *Xuất Excel*: B05 (`bom.read` + `bom.export`), B13 (`bom.export` hoặc `supplier.export`), danh sách mã (`product.export`, qua `renderToolbarExtra` của khung CRUD); cùng bộ lọc và thứ tự đang xem | Như cột trái | BE-5, BE-6, BE-7 |

## 2. Bản phác

Danh sách mã (thêm hai cột, một lọc nhanh):

```
│ [Tìm…] [Loại mã ▾] [Có định mức ▾]  [Bộ lọc]                                     [Xuất Excel] │
│ Ảnh │ Mã hàng │ Tên hàng │ Loại mã │ Phân loại │ ĐVT │ Có định mức │ Pháp lý       │ Trạng thái │ Ngày cập nhật │
│     │ SP001   │ …        │ Thành phẩm │ …      │ chai│ ✓           │ Sắp hết hạn   │ Đang dùng  │ …             │
```

Màn *Mã nhà cung cấp*:

```
Mã nhà cung cấp                                                         [Xuất Excel]
│ [Mã bên họ…] [Tìm mã, tên của mình…] [Nhà cung cấp ▾] [Tình trạng hàng ▾] [Trạng thái: Chờ duyệt ▾]  │
│ [ ] │ Nhà cung cấp │ Mã bên họ │ Tên bên họ │ Mã của mình ↗ │ Tên │ Đơn vị bên họ │ Hệ số │ Tình trạng │ Trạng thái │ Người duyệt │
Đã chọn 12 cặp · [Duyệt]                                     (thanh chọn chỉ khi có product.approve)
```

Khổ 390: thẻ như màn duyệt CR-817 (`supplier-code-card.tsx`).

## 3. Hành vi

1. **D1**: phase 01 đã gửi `item_role__in`; thêm `include: 'bom,legal'` vào `fixedListParams`. Cột *Pháp lý* màu theo `PRODUCT_LEGAL_DISPLAY_CODE`. Lọc
   *Có định mức* gửi `has_active_bom=true|false`; bỏ chọn là không gửi.
2. **Tệp của mã**: tab mới ở `product-detail-tabs.tsx`; hai khối có tiêu đề *Tệp thiết kế (file in, bản duyệt mẫu)* và *Tệp chứng nhận*; tối đa 50 MB
   một tệp (sổ `file_registry.py`).
3. **B13**: `GET /api/product-supplier-codes` lọc `supplier_id`, `supplier_item_code`, `q`, `stock_condition` (1 đến 3, lọc giá trị 4 như quyết 11 của
   CR-817), `status`; xếp tại máy chủ theo khóa backend nhận; 50 dòng. Đường cũ `/production/supplier-codes/pending` chuyển hướng tới
   `/production/supplier-codes?status=1`. Chọn nhiều + *Duyệt* dùng lại `use-supplier-code-selection.tsx`, `use-approve-supplier-codes.ts`,
   `supplier-code-approve-error-dialog.tsx` (lỗi lô hiện nguyên chuỗi). Bấm dòng mở trang mã, tab Mã nhà cung cấp.
4. **B15**: màn `system/pages/audit-log-list-page.tsx` thêm `ENTITY_LABELS` và `ENTITY_ROUTES` cho `bom` (mở trang bản), `legal_name` (trang tên),
   `product_supplier_code` (trang mã của cặp: cần `product_id` trong dòng nhật ký; không có thì không có nút mở). Mục menu *Nhật ký Sản phẩm* ở nhóm
   *Danh mục* của Sản xuất trỏ màn đó kèm tham số lọc đối tượng **nếu** màn đọc tham số đó từ đường dẫn (soát trước; không đọc thì không thêm mục menu,
   chỉ thêm nhãn). Giá trị che theo quyền do backend lo, giao diện không tự giấu.
5. **Ẩn khối Hoạt động**: `hideActivity?: boolean` ở `CrudConfig`, `crud-detail-page.tsx` không vẽ `AuditTimeline` khi bật; `product-crud.tsx` bật.
6. **Xuất**: `downloadFile(url, filename, params)` với đúng `params` của bảng (gồm `sort_by`, `sort_dir`, bỏ `page`, `page_size`); khóa bấm đúp; câu lỗi
   chung của khung khi 403.

## 4. Tệp

| Tạo | Sửa |
|---|---|
| `components/product-files-tab.tsx`; `pages/supplier-code-list-page.tsx` (thay `supplier-code-approval-page.tsx`, giữ bài kiểm chuyển sang); `components/export-excel-button.tsx` (riêng phân hệ, nếu chưa có bản dùng chung) | `config/product-crud.tsx` (cột, lọc nhanh, `include`, `hideActivity`, nút xuất); `config/product-detail-tabs.tsx` (tab tệp); `routes.tsx` (route B13, chuyển hướng, menu); `shared/crud/types.ts`, `shared/crud/crud-detail-page.tsx` (`hideActivity`); `modules/system/pages/audit-log-list-page.tsx` (nhãn, đường mở); `pages/bom-list-page.tsx` (nút xuất) |

## 5. Bài kiểm

- `product-crud.test.ts`: `fixedListParams` có `include`; cột *Pháp lý* trống khi `legal_display` null; cột không bật xếp.
- `supplier-code-list-page.test.tsx`: chuyển từ màn duyệt; đường cũ chuyển hướng giữ `status=1`; thiếu `product.approve` không có ô chọn; xuất gửi đúng bộ
  lọc.
- `product-files-tab.test.tsx`: thiếu `product.write` không có nút tải lên.
- `crud-detail-page.test.tsx`: `hideActivity` bật thì không có khối Hoạt động; mặc định vẫn có.
- `routes.test.ts`: mục *Mã nhà cung cấp* hiện với một trong `bom.read`, `supplier.read`.

## 6. Việc làm

- [x] Backend 3a (16/12/2026): BE-1, BE-5 xuất, BE-6, BE-7, bài kiểm hợp đồng và ca MySQL
- [x] D1 hai cột + lọc (BE-1 đã có) (3b, 16/12/2026)
- [x] Tab tệp của mã (3b)
- [x] Màn B13 gộp màn duyệt, chuyển hướng (3b)
- [x] B15 nhãn (bom, legal_name, giấy tờ pháp lý) và đường mở bản ghi; KHÔNG thêm mục menu *Nhật ký Sản phẩm* vì màn nhật ký chỉ lọc MỘT đối tượng, mà nhật ký Sản phẩm trải trên nhiều đối tượng (3b). Đã thêm ở duoc-CR-915, khi máy chủ nhận nhiều đối tượng
- [x] `hideActivity` (3b)
- [x] Ba nút xuất (xuất mã dùng `GET /api/products/export`, không dùng `export/csv`) (3b)
- [x] Bài kiểm mục 5; ba cổng; chạy thêm `src/shared/crud`, `src/modules/system` (3b)
- [ ] Rà mã sau lập trình (agent khác); bài HDSD đợt 3 và sửa tên mục *Duyệt mã nhà cung cấp* ở `chuc-nang/17` và bài CR-820

## 7. Xong khi

Ca 06-B1 đến 06-B6 ở [phase 06](phase-06-kiem-thu.md) đạt.

## 8. Rủi ro

| Rủi ro | Giảm |
|---|---|
| BE-1 làm chậm danh sách mã của Thu mua | `include` chỉ gửi từ màn Sản xuất; backend không gửi thì như cũ; đo lại bằng script CR-823 (P01, P04) |
| Gộp màn duyệt làm người duyệt mất lối quen | Đường cũ chuyển hướng; HDSD đổi tên mục |
| Sửa màn Nhật ký của phân hệ Hệ thống | Chỉ thêm khóa vào hai bảng tra; bài kiểm của màn đó chạy lại |

## 9. Bảo mật

Cột *Pháp lý* chỉ có giá trị khi máy chủ thấy người gọi có `legal_name.read`; cột *Có định mức* là có / không, không lộ công thức. Xuất ghi
`tab_export_log` ở backend.
