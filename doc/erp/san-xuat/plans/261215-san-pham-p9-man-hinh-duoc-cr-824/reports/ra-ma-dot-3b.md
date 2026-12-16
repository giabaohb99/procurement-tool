# Báo cáo đợt 3b (giao diện), duoc-CR-824

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 16/12/2026 | agent (fullstack) | Xong, chờ rà mã | duoc-CR-824-san-pham-p9-man-hinh |

## Đã làm (frontend-v2, không đổi backend)
1. Danh sách mã: cột *Có định mức* (dấu tích), *Pháp lý* (nhãn máy chủ, gạch khi `null`), đặt sau ĐVT cho thấy ở 1440; `fixedListParams` thêm `include: 'bom,legal'`; lọc nhanh *Định mức* gửi `has_active_bom=true|false`; thẻ mobile thêm chip Có định mức và chip pháp lý; hai cột không bật `sortable` (máy chủ không nhận khóa).
2. Tab *Tệp thiết kế, chứng nhận*: hai `DocumentAttachmentsCard` (`product_artwork`, `product_certificate`), `canManage = product.write`; thẻ dùng chung thêm prop tùy chọn `title`. Không bọc `ProductTabSection` để khỏi lồng thẻ trong thẻ (mỗi thẻ đã có đầu riêng).
3. Màn Mã nhà cung cấp `/production/supplier-codes` thay `supplier-code-approval-page` (git mv): trạng thái mặc định Chờ duyệt (không ghi lên URL), lọc thêm tình trạng hàng (1 đến 3), nút Duyệt chỉ khi `product.approve`; menu `entities: ['bom','supplier']` thay mục Duyệt; `/pending` là `Navigate` về `?status=1`; `buildSupplierCodeColumns` scope `approval` đổi thành `list` (thêm Trạng thái, Người duyệt).
4. Nhật ký: `config/audit-log-entity-meta.ts` (tách khỏi page) có nhãn `bom`, `legal_name`, `legal_document`, đường mở `bom` và `legal_name`; thêm hai giá trị vào ô lọc Đối tượng.
5. `hideActivity` (types + `crud-detail-page`, cả bố cục thẻ lẫn phẳng); chỉ `product-crud` bật.
6. Ba nút Xuất Excel dùng `ExportExcelButton` (khóa bấm đúp, bóc câu lỗi từ blob, 403 báo thiếu quyền). Khung CRUD: `renderToolbarExtra(ctx)` nhận `listParams` (bỏ phân trang), thêm `renderMobileToolbarExtra` và `extraButton` ở thanh công cụ gọn CR-833; nút mobile vuông 32px chỉ biểu tượng.

## Lệch so với đặc tả (cần anh Được biết)
- **Không có mục menu *Nhật ký Sản phẩm***: màn nhật ký gọi API với MỘT `entity`; nhật ký Sản phẩm trải trên `product`, `bom`, `legal_name`, nên một mục menu lọc sẵn không phủ được (phase-05 mục 3.4 cho phép bỏ). Cặp mã nhà cung cấp ghi dưới đối tượng `product` (`journal.py`), không có loại `product_supplier_code`, nên không thêm nhãn đó.
- Đường mở bản ghi chỉ có cho `bom` và `legal_name`; `legal_document` (id là của giấy) có nhãn, không nút mở.
- Cột *Đơn vị bên họ* + *Hệ số* của bản phác gộp trong cột *Quy đổi* có sẵn (câu "1 Bao = 25 Kg"), không tách lại.
- Màn B13: không tách riêng khỏi `use-supplier-code-selection` và các hộp lỗi; tái dùng nguyên.

## Kiểm
- `tsc --noEmit`: 0 lỗi mới (còn 1 lỗi cũ ở `packaging-bom-import-button.tsx` untracked của người khác).
- `eslint .`: 0 lỗi, 35 cảnh báo, không cảnh báo nào ở tệp của đợt này.
- vitest `src/modules/production src/app/router src/shared/constants src/shared/crud src/modules/system`: xanh (kết quả cuối ở tin báo); thêm `src/modules/procurement/components` + `config` (837 bài xanh) vì đụng `DocumentAttachmentsCard` và `customs-config-tab`.
- Bài mới: `export-excel-button`, `product-export-button`, `bom-export-button`, `product-files-tab`, `supplier-code-list-page` (viết lại, có ca `/pending`), `product-crud` (đổi `.ts` thành `.tsx`), `product-list-card`, `crud-detail-page` (hideActivity), `crud-list-fixed-params` (listParams), `routes.test` (menu, chặn gõ thẳng), `audit-log-entity-meta`.
- Ảnh (Playwright, thiết bị iPhone 12 cho 390, 1440 x 900 cho rộng, sáng và tối, `admin`): `reports/cr824-d3b-danh-sach-ma-*`, `-ma-ncc-cho-duyet-*`, `-tab-tep-*`, `-dinh-muc-*`. `scrollWidth` = 390 ở mọi ảnh 390: không tràn ngang.
- Chưa thử bấm thật: tải tệp Excel về máy (chỉ kiểm bằng bài kiểm đơn vị: đúng URL, đúng tham số), duyệt lô ở màn mới bằng `THUUIMFG1`, ca 06-B3 bằng hai vai.

## Còn lại
- HDSD đợt 3 (`seed_help_san_pham_man_hinh_cr824.py`), sửa tên mục *Duyệt mã nhà cung cấp* ở `chuc-nang/17` và bài CR-820, `01-yeu-cau-chuc-nang.md` (trạng thái chức năng), rà mã bởi agent khác.
- Ca tay 06-B1 đến B6 bằng đúng vai (chỉ mới nhìn bằng `admin`).

## Vấn đề chưa giải quyết
- Anh Được muốn mục menu *Nhật ký Sản phẩm* thì cần backend nhận nhiều `entity` (`entity__in`) cho `/api/audit-logs`; chưa làm.
- Ảnh đại diện hỏng ở `THUUI2-T07` là dữ liệu thử, không phải lỗi đợt này.
