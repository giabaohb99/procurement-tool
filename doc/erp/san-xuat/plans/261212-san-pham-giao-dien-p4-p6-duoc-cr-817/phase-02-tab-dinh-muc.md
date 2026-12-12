# Phase 02. Tab Định mức

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 2 ngày. Cần [phase 01](phase-01-nen-chung.md). Căn cứ: B04, B08 (phần danh sách bản) ở
[02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); đường `/api/boms*` ở [api.md](../../tai-lieu-ky-thuat/api.md).

## 1. Ai thấy gì

| Người xem | Thấy |
|---|---|
| Thiếu `bom.read` | **Không có tab** (khai `permission: { entity: 'bom', action: 'read' }`); link `?tab=bom` rơi về tab Thông tin |
| Có `bom.read` | Danh sách bản, chi tiết, cảnh báo, bung lượng, khối lịch sử của bản |
| Thêm `bom.approve` | Nút *Lên hiệu lực*, *Đặt mặc định*, *Hết hiệu lực* |
| Thêm `bom.export` | Nút *Xuất Excel* (backend đòi cả `bom.read` lẫn `bom.export`) |

Hôm nay chỉ `admin` có khóa `bom` (bốn vai mẫu `mfg_*` của P6 chưa gán ai), nên tab chỉ hiện với admin cho tới khi gán vai.

## 2. Bản phác

```
[Thông tin] [Lịch sử mua hàng] [Tồn kho] [Định mức] [Mã nhà cung cấp] [Lịch sử thay đổi]
┌ Các bản định mức của mã ─────────────────────────────────────────── [Tải lại] [Cột] ┐
│ Bản │ Mã bản        │ Trạng thái  │ Mặc định │ Nơi làm    │ Mục đích │ Thùng │ Dòng │ Chưa mã │ Hiệu lực      │
│ 3 ▸ │ BDM_SP001_03  │ Nháp        │          │ Dùng chung │ Nội bộ   │ 24    │ 7    │ 0       │               │
│ 2   │ BDM_SP001_02  │ Hiệu lực    │ có        │ Dùng chung │ Nội bộ   │ 24    │ 7    │ 1       │ 01/12/2026 –  │
└─────────────────────────────────────────────────────────────────────────────────────┘
┌ BDM_SP001_02 · bản 2 · Hiệu lực · Mặc định ──── [Đặt mặc định] [Hết hiệu lực] [Xuất Excel] ┐
│ Nơi làm: Dùng chung · Mục đích: Nội bộ · Thùng 24 · Hộp 0 · Đơn vị gốc 1 chai · Ghi chú …│
│ (!) Cảnh báo (2): Thiếu bao bì chứa · Dòng 4: đơn vị khác nhóm với đơn vị tồn             │
│ Vai │ Mã thành phần │ Tên │ Lượng │ Cách tính │ Đơn vị │ Hao hụt % │ Bên lo │ Ghi chú      │
│ (!) Nhãn │ NH-001     │ …   │ 1     │ Theo đơn vị đầu ra │ cái │ 2 │ Bên mình │            │
│ Ruột │ BTP-07 ↗ (mở bản BDM_BTP07_01) │ … │ 0,5 │ … │ lít │ │ Bên mình │                 │
├ Bung lượng thử: Số lượng [ 1000 ] chai · Tầng (•) Một tầng ( ) Mọi tầng [Bung]          ┤
│ Tầng │ Mã cha │ Mã │ Tên │ Lượng │ Đơn vị │ Bên lo │                                     │
├ Lịch sử của bản (thu gọn, mở ra mới tải) ───────────────────────────────────────────────┤
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

Khổ 390: hai bảng dùng `mobileCard` (mỗi bản một thẻ: mã bản, trạng thái, mặc định, nơi làm; mỗi dòng một thẻ: vai, mã, lượng kèm đơn vị, bên lo);
nút vòng đời xuống dòng, không tràn ngang.

## 3. Hành vi

1. Mở tab: gọi `GET /api/boms?product_id=<id>&sort_by=version_no&sort_dir=desc&page_size=200`. Chọn bản theo thứ tự: tham số `?bom=<id>` trên
   đường dẫn (giữ bằng `useUrlParamState`, gửi link được) → bản đang hiệu lực và mặc định → bản số lớn nhất. Rỗng: câu *Mã này chưa có bản định mức
   nào.* (không có bộ lọc nên chỉ một câu rỗng).
2. Bản đã chọn: `GET /api/boms/{id}` (ghi *xem công thức* nếu có dòng vai 9, 10; chống lặp 10 phút ở backend). Nhãn trạng thái, vai, cách tính, bên lo
   lấy từ `*_label` backend trả; màu nhãn chọn theo mã so với `BOM_STATUS_CODE` sinh tự động, **không gõ tay chữ trạng thái**.
3. Cảnh báo chỉ hiện, **không chặn** nút nào (luật 7 cụm Sản xuất). Cảnh báo có số dòng thì gắn dấu cạnh dòng đó.
4. Dòng ruột có `component_bom_id`: ô mã là link tới `/production/products/<component_id>?tab=bom&bom=<component_bom_id>`. Dòng chưa có mã: hiện
   `component_text` chữ nghiêng kèm nhãn *chưa có mã*.
5. Ba nút vòng đời theo hàm thuần `getBomActions(bom, can)` ở `utils/bom-actions.ts`:

   | Trạng thái | Nút (đều cần `bom.approve`) | Đường |
   |---|---|---|
   | Nháp | *Lên hiệu lực* (hộp xác nhận) | `POST .../activate` |
   | Hiệu lực, chưa mặc định | *Đặt mặc định* (hộp xác nhận: bản mặc định cũ của cùng bộ thôi mặc định) | `POST .../set-default` |
   | Hiệu lực | *Hết hiệu lực* (hộp `ReasonConfirmDialog`, ghi chú bắt buộc 1 đến 500 ký tự) | `POST .../retire` |
   | Chờ duyệt, Hết hiệu lực | không nút | |

   Trả về có `warnings` chứa `default_lost` thì báo *Mã không còn bản mặc định cho bộ này*. Lỗi 400 hiện nguyên câu backend (`extractErrorMessage`);
   409 hiện *Đang có người sửa định mức, thử lại sau ít giây*. Chặn bấm đúp bằng `useSingleFlight` (đổi ngay trong tick), `disabled` chỉ để báo hiệu.
6. Bung lượng: ô số lượng (`NumberInput`, lớn hơn 0, tối đa 10^9, 6 số lẻ), chọn *Một tầng* (`levels=1`) hoặc *Mọi tầng* (bỏ `levels`). Nút *Bung*
   gọi mutation; kết quả là bảng chỉ đọc (tầng, mã cha, mã, tên, lượng `formatDecimal`, đơn vị, bên lo hiệu lực) kèm cảnh báo. Không gọi gì lúc mở.
   Ô số nằm trong khối riêng, không trong `<form>` cha (tab nằm ngoài biểu mẫu Thông tin); nếu bọc `<form>` riêng thì Enter là *Bung*, nút khác
   `type="button"`.
7. *Xuất Excel*: `downloadFile('/api/boms/{id}/export?levels=1')`; đang bung mọi tầng với số lượng thì xuất theo đúng `levels=all&qty=`.
8. Khối *Lịch sử của bản* dùng component của [phase 04](phase-04-tab-lich-su.md) với `object=bom`; thu gọn sẵn, mở ra mới tải.

## 4. Tệp

| Tệp (dưới `modules/production/`) | Việc | Cỡ ước |
|---|---|---|
| `components/product-bom-tab.tsx` | Khung tab: danh sách bản, chọn bản, tham số `?bom=` | 110 |
| `components/bom-version-table.tsx` | `DataTable` các bản, `mobileCard`, `storageKey` `production.bom-versions` | 120 |
| `components/bom-detail-panel.tsx` | Đầu phiếu, cảnh báo, bảng dòng, nút | 140 |
| `components/bom-lines-table.tsx` | `DataTable` dòng chỉ đọc, `mobileCard`, `storageKey` `production.bom-lines` | 140 |
| `components/bom-warning-list.tsx` | Danh sách cảnh báo | 50 |
| `components/bom-lifecycle-actions.tsx` | Ba nút, hai hộp xác nhận, hộp lý do | 130 |
| `components/bom-explode-panel.tsx` | Ô số lượng, chọn tầng, bảng kết quả | 150 |
| `utils/bom-actions.ts` | `getBomActions(bom, can)` | 40 |
| `config/product-detail-tabs.tsx` | Thêm tab `bom` *Định mức* | +8 |

Cột `columns` bọc `useMemo`; ô hành động `stopPropagation`; ô trống trả `<span>—</span>` chứ không trả chuỗi `'—'` (bảng nuốt chuỗi đó).

## 5. Việc cần làm

- [ ] `utils/bom-actions.ts` kèm bài kiểm (mọi trạng thái × có / thiếu `bom.approve`, trạng thái lạ 0, 99)
- [ ] Bảng bản, bảng dòng, cảnh báo, chọn bản qua `?bom=`
- [ ] Ba nút vòng đời kèm hộp xác nhận, chặn bấm đúp
- [ ] Bung lượng, xuất Excel
- [ ] Thêm tab vào `product-detail-tabs.tsx`
- [ ] Bài kiểm `product-bom-tab.test.tsx` (danh sách ở [phase 05](phase-05-kiem-thu.md))
- [ ] Chụp ảnh 1440 và 390 gửi anh Được làm mốc duyệt bản phác

## 6. Xong khi

Ca D1 đến D9 ở [phase 05](phase-05-kiem-thu.md) đạt trên local; ba cổng xanh.

## 7. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Mở tab ghi *xem công thức* thừa | Thấp × Thấp | Backend chống lặp 10 phút; `staleTime`, tắt `refetchOnWindowFocus`; bung bằng mutation |
| Nút vòng đời hiện cho người thiếu quyền | Thấp × Trung bình | Hàm thuần có bài kiểm; backend vẫn chặn 403 |
| Số lẻ bị cắt khi hiện lượng | Trung bình × Cao | `formatDecimal(…, 6)`, bài kiểm với `0.000001`, `"1.500000"` |
| Chưa có dữ liệu định mức local để bấm thử | Cao × Trung bình | Dựng dữ liệu bằng API theo [phase 05](phase-05-kiem-thu.md) mục 3 |

## 8. Bảo mật

Không thêm khóa; tab ẩn theo `bom.read` chỉ để gọn, chặn thật ở backend (`require(bom, read)` cùng phạm vi). Không hiện giá (định mức không có cột giá).

## 9. Quay lui

Bỏ dòng tab `bom` ở `product-detail-tabs.tsx` là tab biến mất; các tệp mới không ai khác nhập.
