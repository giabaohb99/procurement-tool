# Phase 02. Tab Định mức

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026; sửa theo rà cổng 2 (B1, B2, B3, B8, B9, C1, C3, C4, C5) | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 2,5 ngày. Làm sau [phase 01](phase-01-nen-chung.md) và [phase 04](phase-04-tab-lich-su.md) (khối lịch sử của bản
dùng component của phase 04). Căn cứ: B04, B08 (phần danh sách bản) ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); đường `/api/boms*` ở
[api.md](../../tai-lieu-ky-thuat/api.md).

## 1. Ai thấy gì

| Người xem | Thấy |
|---|---|
| Thiếu `bom.read` | **Không có tab** (khai `permission: { entity: 'bom', action: 'read' }`); link `?tab=bom` rơi về tab Thông tin |
| Có `bom.read` | Danh sách bản, chi tiết, cảnh báo, bung lượng, khối lịch sử của bản |
| Thêm `bom.approve` | Nút *Lên hiệu lực*, *Đặt mặc định*, *Hết hiệu lực* |
| Có cả `bom.read` lẫn `bom.export` | Nút *Xuất Excel* (backend đòi cả hai) |

Hôm nay chỉ `admin` có khóa `bom` (bốn vai mẫu `mfg_*` của P6 chưa gán ai), nên tab chỉ hiện với admin cho tới khi gán vai.

## 2. Bản phác

```
[Thông tin] [Lịch sử mua hàng] [Tồn kho] [Định mức] [Mã nhà cung cấp] [Lịch sử thay đổi]
┌ Các bản định mức của mã ─────────────────────────────────────────── [Tải lại] [Cột] ┐
│ Bản │ Mã bản        │ Trạng thái  │ Mặc định │ Nơi làm    │ Mục đích │ Thùng │ Dòng │ Chưa mã │ Hiệu lực      │
│ 3 ▸ │ BDM_SP001_03  │ Nháp        │          │ Dùng chung │ Nội bộ   │ 24    │ 7    │ 0       │               │
│ 2   │ BDM_SP001_02  │ Hiệu lực    │ có       │ Dùng chung │ Nội bộ   │ 24    │ 7    │ 1       │ 01/12/2026 –  │
└─────────────────────────────────────────────────────────────────────────────────────┘
┌ BDM_SP001_02 · bản 2 · Hiệu lực · Mặc định ──── [Đặt mặc định] [Hết hiệu lực] [Xuất Excel] ┐
│ Nơi làm: Dùng chung · Mục đích: Nội bộ · Thùng 24 · Hộp 0 · Đơn vị gốc 1 chai · Ghi chú …│
│ (!) Cảnh báo (2): Thiếu bao bì chứa · Dòng 4: đơn vị khác nhóm với đơn vị tồn           │
│ Vai │ Mã thành phần │ Tên │ Lượng │ Cách tính │ Đơn vị │ Hao hụt % │ Bên lo │ Ghi chú      │
│ (!) Nhãn │ NH-001   │ …   │ 1     │ Theo đơn vị đầu ra │ cái │ 2 │ Bên mình │            │
│ Ruột │ BTP-07 ↗ (mở bản BDM_BTP07_01) │ … │ 0,5 │ … │ lít │ │ Bên mình │                 │
├ Bung lượng thử: Số lượng [ 1000 ] chai · Tầng (•) Một tầng ( ) Mọi tầng [Bung]          ┤
│ Tầng │ Mã cha │ Mã thành phần │ Vai │ Lượng │ Đơn vị │ Bên lo │ Cảnh báo │               │
├ Lịch sử của bản (thu gọn, mở ra mới tải) ───────────────────────────────────────────────┤
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

Khổ 390: hai bảng dùng `mobileCard` (mỗi bản một thẻ: mã bản, trạng thái, mặc định, nơi làm; mỗi dòng một thẻ: vai, mã, lượng kèm đơn vị, bên lo);
nút vòng đời xuống dòng, không tràn ngang.

## 3. Hành vi

1. Mở tab: gọi `GET /api/boms?product_id=<id>&sort_by=version_no&sort_dir=desc&page_size=200` (đường này không ghi nhật ký). Chọn bản theo thứ tự:
   tham số `?bom=<id>` trên đường dẫn (giữ bằng `useUrlParamState`, gửi link được) **nếu id đó nằm trong danh sách bản của mã đang xem** → bản đang
   hiệu lực và mặc định → bản số lớn nhất. `?bom=` trỏ bản của mã khác hoặc không có: bỏ qua, về mặc định. Rỗng: *Mã này chưa có bản định mức nào.*
2. Chi tiết tự tải (quyết 2, đã chốt): `GET /api/boms/{id}` **đúng một lượt** khi mở tab hay đổi bản (ghi *xem công thức* nếu có dòng vai 9, 10;
   backend chống lặp 10 phút). `staleTime` 5 phút, `refetchOnWindowFocus: false`. Mở tab không gọi `/explode`, `/export`, `/print`. Nhãn trạng thái, vai,
   cách tính, bên lo lấy `*_label` backend trả; màu nhãn so mã với `BOM_STATUS_CODE` sinh tự động, **không gõ tay chữ trạng thái**.
3. Cảnh báo chỉ hiện, **không chặn** nút nào (luật 7 cụm Sản xuất). Cảnh báo có `line_no` thì gắn dấu cạnh dòng đó.
4. Bảng dòng: `DataTable` chỉ đọc, `idColumn={false}`, tắt phân trang (nạp đủ, tối đa 200 dòng), xếp ở trình duyệt. Số (`qty`, `loss_pct`, `density`) qua
   `formatDecimal`, ô trống `<span>—</span>`. Dòng ruột có `component_bom_id`: ô mã là link tới
   `/production/products/<component_id>?tab=bom&bom=<component_bom_id>`. Dòng chưa có mã: `component_text` chữ nghiêng kèm nhãn *chưa có mã*.
5. Nút vòng đời theo hàm thuần `getBomActions(bom, can)` ở `utils/bom-actions.ts`:

   | Trạng thái | Nút | Quyền | Đường |
   |---|---|---|---|
   | Nháp, Chờ duyệt | *Lên hiệu lực* (hộp xác nhận; bản có `replaces_bom_id` thì hộp nói rõ *bản cũ sẽ hết hiệu lực và bản này nhận cờ mặc định*) | `bom.approve` | `POST .../activate` |
   | Hiệu lực, chưa mặc định | *Đặt mặc định* (hộp xác nhận: bản mặc định cũ cùng bộ thôi mặc định) | `bom.approve` | `POST .../set-default` |
   | Hiệu lực | *Hết hiệu lực* (`ReasonConfirmDialog`, lý do bắt buộc, **trần 200 ký tự**; hộp nói rõ lý do được ghép vào đầu ghi chú và ghi chú cũ quá dài sẽ bị cắt ở 500) | `bom.approve` | `POST .../retire` |
   | Mọi trạng thái | *Xuất Excel* | `bom.read` và `bom.export` | `downloadFile` |
   | Hết hiệu lực | chỉ *Xuất Excel* | | |

   `default_lost` chỉ nằm trong `data.warnings` của chính phản hồi *Hết hiệu lực* (tải lại là mất), nên báo **ngay** bằng toast *Mã không còn bản mặc
   định cho bộ này*. Lỗi 400, 404 hiện nguyên câu backend (`extractErrorMessage`); 409 hiện *Đang có người sửa định mức, thử lại sau ít giây*. Chặn bấm
   đúp bằng `useSingleFlight`, `disabled` chỉ để báo hiệu.
6. Bung lượng: ô số lượng (`NumberInput`, lớn hơn 0, tối đa 10^9, 6 số lẻ), chọn *Một tầng* (`levels=1`) hoặc *Mọi tầng* (bỏ `levels`). Nút *Bung* gọi
   mutation; không gọi gì lúc mở. Bảng kết quả theo đúng thân trả về (kiểu `BomExplodeLine`, phase 01):
   - **Không có cột Tên** (đường bung không trả tên): ô *Mã thành phần* hiện `component_code`, dòng không mã hiện `component_text` chữ nghiêng.
   - *Vai*: `line_roles` đổi nhãn bằng `BOM_LINE_ROLE` sinh tự động, nhiều vai nối bằng dấu phẩy. *Bên lo*: `effective_supplied_by` đổi nhãn bằng
     `BOM_SUPPLIER` (đường này không có `*_label`).
   - *Cảnh báo* của dòng: `warnings` là mã trần nên chỉ hiện **số cảnh báo**; câu đầy đủ liệt kê ở khối cảnh báo chung bên trên bảng từ
     `result.warnings[]` dạng *<product_code>: <message>*.
   - Dòng không có `id`: `getRowId` tổng hợp `<level>-<parent_product_code>-<component_code hoặc component_text>-<chỉ số>`, `idColumn={false}`.
   - Lượng qua `formatDecimal`. 400 (tràn số, quá 5.000 dòng, quá 10 tầng) hiện nguyên câu.
   Ô số nằm trong khối riêng, không trong `<form>` cha (tab nằm ngoài biểu mẫu Thông tin); bọc `<form>` riêng thì Enter là *Bung*, nút khác `type="button"`.
7. *Xuất Excel*: `exportBom(bom, {levels: '1'})`; đang có kết quả bung mọi tầng thì xuất `{levels: 'all', qty}`. Tên tệp do backend đặt (bắt đầu
   `dinh-muc-<mã bản>`); tên truyền cho `downloadFile` chỉ là dự phòng.
8. Khối *Lịch sử của bản*: `ProductHistoryTimeline` của phase 04 với `object=bom`, thu gọn sẵn, mở ra mới tải.

## 4. Tệp

| Tệp (dưới `modules/production/`) | Việc | Cỡ ước |
|---|---|---|
| `components/product-bom-tab.tsx` | Khung tab: danh sách bản, chọn bản, tham số `?bom=` | 120 |
| `components/bom-version-table.tsx` | `DataTable` các bản, `mobileCard`, `storageKey` `production.bom-versions` | 120 |
| `components/bom-detail-panel.tsx` | Đầu phiếu, cảnh báo, bảng dòng, nút, khối lịch sử | 150 |
| `components/bom-lines-table.tsx` | `DataTable` dòng chỉ đọc, `mobileCard`, `storageKey` `production.bom-lines` | 140 |
| `components/bom-warning-list.tsx` | Danh sách cảnh báo (dùng cho chi tiết và kết quả bung) | 50 |
| `components/bom-lifecycle-actions.tsx` | Ba nút, hai hộp xác nhận, hộp lý do, nút xuất | 150 |
| `components/bom-explode-panel.tsx` | Ô số lượng, chọn tầng, bảng kết quả | 170 |
| `utils/bom-actions.ts` | `getBomActions(bom, can)` | 50 |
| `utils/bom-explode-rows.ts` | `getExplodeRowId`, nhãn vai nối, nhãn bên lo | 50 |
| `config/product-detail-tabs.tsx` | Thêm tab `bom` *Định mức* | +8 |

Cột `columns` bọc `useMemo`; ô hành động `stopPropagation`; ô trống trả `<span>—</span>` chứ không trả chuỗi `'—'` (bảng nuốt chuỗi đó).

## 5. Việc cần làm

- [ ] `utils/bom-actions.ts` kèm bài kiểm: Nháp và Chờ duyệt đều có *Lên hiệu lực*; Hiệu lực đã mặc định không có *Đặt mặc định*; Xuất cần cả hai khóa;
  trạng thái lạ 0, 99 không nút nào
- [ ] `utils/bom-explode-rows.ts` kèm bài kiểm (`getRowId` không trùng khi hai dòng cùng mã ở hai mã cha, dòng không mã, nhiều vai)
- [ ] Bảng bản, bảng dòng, cảnh báo, chọn bản qua `?bom=`
- [ ] Ba nút vòng đời kèm hộp xác nhận, chặn bấm đúp, toast `default_lost`
- [ ] Bung lượng, xuất Excel
- [ ] Thêm tab vào `product-detail-tabs.tsx`
- [ ] Bài kiểm `product-bom-tab.test.tsx` (danh sách ở [phase 05](phase-05-kiem-thu.md))
- [ ] Chụp ảnh 1440 và 390 gửi anh Được làm mốc duyệt bản phác

## 6. Xong khi

Ca D1 đến D10 ở [phase 05](phase-05-kiem-thu.md) đạt trên local; ba cổng xanh.

## 7. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Mở tab ghi *xem công thức* thừa | Thấp × Thấp | Backend chống lặp 10 phút; `staleTime`, tắt `refetchOnWindowFocus`; bài kiểm *mở tab đúng 1 lượt chi tiết, 0 lượt bung* |
| Nút vòng đời hiện cho người thiếu quyền | Thấp × Trung bình | Hàm thuần có bài kiểm; backend vẫn chặn 403 |
| Số lẻ bị cắt hay làm tròn khi hiện lượng | Trung bình × Cao | `formatDecimal` xử lý chuỗi, bài kiểm 18 chữ số |
| Lý do *Hết hiệu lực* dài làm cắt mất ghi chú cũ | Trung bình × Thấp | Trần 200, câu báo trong hộp |
| Chưa có dữ liệu định mức local để bấm thử | Cao × Trung bình | Dựng dữ liệu bằng API theo [phase 05](phase-05-kiem-thu.md) mục 3 |

## 8. Bảo mật

Không thêm khóa; tab ẩn theo `bom.read` chỉ để gọn, chặn thật ở backend (`require(bom, read)` cùng phạm vi); hook truyền `enabled: can('bom','read')`.
Không hiện giá (định mức không có cột giá).

## 9. Quay lui

Bỏ dòng tab `bom` ở `product-detail-tabs.tsx` là tab biến mất; các tệp mới không ai khác nhập.
