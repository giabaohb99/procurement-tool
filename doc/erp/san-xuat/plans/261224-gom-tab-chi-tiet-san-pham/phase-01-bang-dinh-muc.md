# Phase 01: thẻ Định mức thành bảng các bản

Cỡ: **vừa**. Chờ: không. Trạng thái: chờ. Tổng quan: [plan.md](plan.md).

## Quyết định: bấm dòng thì sang trang bản

Chọn trang `/production/boms/:id` có sẵn, không bung dưới bảng. Lý do:

- Trang đó đã đủ mọi thứ tab đang có: `BomDetailPage` dựng cùng `BomDetailPanel` với `mode="page"`, thêm chế độ sửa và cảnh báo rời trang.
- Mở tại chỗ là nhét đầu phiếu, bảng dòng, tính vật tư, ai đã xem, lịch sử vào trong thẻ gập: khung lồng khung, trang rất dài.
- Dấu *Xem công thức* và phép đo thời lượng chỉ còn một nơi sinh ra, đúng lúc người ta chủ động mở.
- Đã có đường về: `bom-detail-page.tsx:70` trỏ `?tab=bom&bom=<id>`, bảng dùng `bom` để tô dòng vừa xem.

## Cột (chỉ lấy trường có thật trong `BomSummary`, `SX/types/bom.ts`)

| Cột | Trường | Xếp tại máy chủ | Rộng dự kiến |
|---|---|---|---|
| So (ô tick) | | | 44 |
| Mã định mức | `code` | `code` | 170 |
| Bản | `version_no` | `version_no` | 76 |
| Trạng thái, kèm nhãn Mặc định | `status_label`, `is_default` | `status` | 140 |
| Làm tại | `processor_name`, trống là *Làm trong nhà* | không | 140 |
| Công thức cho (số lượng gốc) | `base_qty`, `base_unit_name` | không | 100 |
| Số dòng, dấu vàng khi còn dòng chưa có mã | `line_count`, `unnamed_line_count` | không | 76 |
| Hiệu lực (từ, đến, hai dòng) | `valid_from`, `valid_to` | `valid_from` | 100 |
| Cập nhật | `updated_at` | `updated_at` | 96 |
| Ẩn sẵn: Mục đích, Quy cách thùng, Ngày lập | `purpose_label`, `carton_qty`, `created_at` | không | |

Tổng khoảng 940, nhắm vừa màn 1280 có thanh bên; **phải đo thật** rồi chỉnh. Bản mục đích Thuế ghi thêm dòng nhỏ dưới mã, để không lẫn khi cột
Mục đích đang ẩn.

**Không có cột Người lập**: `bom_out` (`BE/bom/serializer.py`) chỉ trả `updated_by` là số id, không trả người lập. *Nơi đóng gói* cũng không có
trường riêng; chỉ có nơi làm. Muốn có thì là việc backend riêng.

## Hành động đang có ở tab thì về đâu

| Hôm nay | Về đâu |
|---|---|
| Lập bản mới, Tải lại | Thanh công cụ của bảng |
| So sánh | Tick hai dòng, dùng lại `useBomComparePicks` + `BomCompareBar`. Điện thoại: nút *So với bản trước* ở trang bản |
| Lên hiệu lực, Đặt mặc định, Sửa, Lập bản sửa, In, Sửa ghi chú, Xuất Excel, Hết hiệu lực, Xóa nháp | Trang bản: `BomActionBar` đã có đủ khi `mode="page"` |
| Tính vật tư, Ai đã xem, Lịch sử của bản | Trang bản |
| Mở trang bản | Chính là bấm dòng |

Không thêm menu thao tác trên dòng: `BomActionBar` cần `BomDetail`, mà nạp chi tiết là ghi dấu xem.

## Tệp

- Tạo `SX/config/product-bom-columns.tsx` (dưới 90 dòng), `SX/config/product-bom-columns.test.tsx`.
- Sửa `SX/components/product-bom-tab.tsx` (và bài kiểm): thay thân bằng `DataTable`.
- Sửa `SX/components/bom-list-card.tsx`: thêm `hideProduct`, vì trên trang mã tên và mã sản phẩm chỉ lặp lại.
- Sửa `SX/hooks/use-boms.ts`: hàm nạp trước dùng đúng tham số trang đầu của bảng (phase 03 sẽ gỡ hẳn).
- Sửa `SX/utils/bom-links.ts` (và bài kiểm): dòng ghim bản dẫn thẳng `bomDetail(component_bom_id)`.
- Gỡ `bom-version-chips.tsx` + bài kiểm, `pickInitialBomId`, nhánh `mode="tab"` ở `bom-detail-panel.tsx`, `bom-action-bar.tsx` và bài kiểm tương ứng.

## Bước làm

1. Viết bộ cột. Ô trạng thái, nhãn mặc định, *Làm tại* dùng lại `BomStatusBadge`, `BomDefaultBadge`, `whereUsedPlace`.
2. Thân tab gọi `useBomList({ product_id, page, page_size: 20, sort_by, sort_dir })`, mặc định `version_no` giảm dần như nay. Phân trang và xếp
   tại máy chủ (luật xếp cột mục 8); đổi xếp thì về trang 1. Trang và chiều xếp để ở state, không lên URL.
3. `onRowClick` + `getRowHref` cùng trỏ trang bản để Ctrl + bấm mở tab mới. `rowClassName` tô dòng có id bằng `?bom=`.
4. Quy cách tham chiếu của hộp *Lập bản mới*: gọi `useProductBoms` với `enabled` khi hộp mở, giữ nguyên luật chọn ở `product-bom-tab.tsx:30`.
   Dữ liệu về sau khi hộp mở vẫn được: `bom-create-dialog.tsx:97` đọc thẳng prop, không chép vào state.
5. Truyền `filtersActive={false}` để tham số `bom` trên URL không làm hiện nút *Xóa lọc*.
6. Điện thoại: `mobileCard` là `BomListCard hideProduct`; thanh trên dùng `ProductTabHeader` như các thẻ khác.
7. `storageKey="production.product.boms"`; câu rỗng: *Mã này chưa có bản định mức nào.*
8. Gỡ mã chết sau khi grep chắc không còn nơi dùng.

## Bài kiểm

- Mở tab: đúng một lượt `/api/boms?product_id=`, **không** lượt `/api/boms/{id}` nào, kể cả khi URL có `?bom=`.
- Bấm dòng đi đúng trang; bấm ô tick không đi; đủ hai tick thì *So hai bản* ra đường so sánh, bản số nhỏ là bản cũ.
- Đổi xếp gửi đúng `sort_by` / `sort_dir`; mọi khóa cột bật xếp đều nằm trong `SORT_KEYS` của máy chủ.
- `?bom=` của mã khác: không tô, không lỗi. Thiếu `bom.create`: không có nút lập. Thiếu `bom.read`: không gọi API.
- Các ca vòng đời đang nằm ở `product-bom-tab.test.tsx` (lên hiệu lực, hết hiệu lực, tính vật tư) **chuyển sang** bài của trang bản, không xóa.

## Xong khi

Mã có 25 bản hiện hai trang, xếp được; mở tab không sinh dòng `formula_view` trong nhật ký; ba cổng kiểm xanh.

## Rủi ro

| Rủi ro | Mức | Giảm |
|---|---|---|
| Người quen xem công thức ngay trong tab phải bấm thêm một lần | vừa | Đúng yêu cầu người chủ; ghi trong HDSD |
| Link cũ `?bom=<id>` nay chỉ tô dòng, không mở bản | thấp | Dòng tô rõ; link sinh mới từ dòng ghim đi thẳng trang bản |
| Số lượt xem ở *Ai đã xem* giảm so với trước | thấp | Đúng hơn; ghi vào change-log để người đọc thống kê không hiểu nhầm |
| Mất ca kiểm vòng đời khi gỡ `mode="tab"` | vừa | Chuyển ca trước, gỡ sau, trong cùng commit |

Quyền: không đổi, `bom.read` vẫn gác thẻ và API.
