# Phase 02. Đợt 1b: biểu mẫu bản định mức (lập, sửa, vòng đời)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Xong** (đợt 1b, rà mã độc lập đã sửa; còn hỏi: dòng cũ xóa trắng ô có cần xác nhận không; chờ ca tay D1 đến D13) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 5 ngày. Làm sau [đợt 1a](phase-01-nen-chung.md) và sau khi anh Được gật ảnh mốc duyệt. **Cần BE-2** (409 chữ ký dòng); BE-10
chỉ để hiện tên. Căn cứ: B04 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); luật ghi ở mục 8 của [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md);
đường `/api/boms*` ở [api.md](../../tai-lieu-ky-thuat/api.md). Khuôn: `modules/inventory/pages/stock-doc-detail-page.tsx`, `stock-doc-lines-table.tsx`,
`stock-doc-line-dialog.tsx` (rẽ nhánh `useIsMobile`); chặn rời trang: `modules/hr/pages/labor-contract-template-editor-page.tsx`.

## 1. Ai thấy gì

| Người xem | Thấy |
|---|---|
| Thiếu `bom.read` | Không vào trang (mục ẩn `/production/boms` gác); tab Định mức không hiện (CR-817) |
| `bom.read` | Trang bản chỉ xem (khung 1a) |
| `bom.create` | *Lập bản mới* (tab Định mức), *Lập bản sửa* (bản hiệu lực) |
| `bom.write` | Nháp, chờ duyệt: sửa đầu phiếu và dòng. Hiệu lực: *Ghi chú*, *Hiệu lực đến*. Hết hiệu lực: *Ghi chú* |
| `bom.delete` | *Xóa nháp* |
| `bom.approve` | *Lên hiệu lực*, *Đặt mặc định*, *Hết hiệu lực* (CR-817) |

Vai mẫu: `mfg_manager` đủ hết; `mfg_bom_editor` mọi thứ trừ duyệt; `mfg_legal`, `mfg_bom_viewer` chỉ xem.

## 2. Bản phác

Tab Định mức trên trang mã: thêm nút *Lập bản mới* trên bảng bản; khối chi tiết bản thêm *Sửa*, *Lập bản sửa*, *Xóa nháp*, *Mở trang bản*.

Hộp *Lập bản mới*: Nơi làm (trống = Dùng chung) · Mục đích (Nội bộ / Thuế) · Công ty (chỉ khi Thuế) · Quy cách thùng · Mã bản (trống = tự sinh) · [Hủy] [Lập bản].
Lập xong mở trang bản với `?edit=1`.

Trang bản `/production/boms/:id` (khổ 1440, chế độ sửa):

```
Sản xuất › Định mức › BDM_SP001_03
┌ BDM_SP001_03 · bản 3 · [Nháp] · thay cho BDM_SP001_02 ↗ ─── Sửa lần cuối: <người>, 15/12 10:42 ┐
│ Mã sản phẩm  SP001 · Tên sản phẩm (link về trang mã, tab Định mức)                            │
│ Nơi làm [Dùng chung]  Mục đích [Nội bộ]  Công ty [—]   (bản thay: ba ô chỉ xem)                 │
│ Quy cách thùng [24]  Quy cách hộp [0]  Lượng gốc [1] [chai ▾]  Tỷ trọng [   ]                     │
│ Hiệu lực từ [  /  /    ]  đến [  /  /    ]   Ghi chú [..........................................]  │
└───────────────────────────────────────────────────────────────────────────────────────────────┘
(!) Cảnh báo (2): Thiếu bao bì chứa · Dòng 4: đơn vị khác nhóm với đơn vị tồn          (chỉ hiện, không chặn)
┌ Dòng thành phần (7/200) ──────────────────── [Thêm dòng] [Bảng rút gọn] [Cột] ┐
│ STT│ Vai          │ Mã thành phần            │ Mô tả (khi chưa có mã) │ Ghim bản      │ Lượng │ Cách tính      │ Đơn vị │ Hao hụt % │ Bên lo       │   │
│ 1  │ Bao bì chứa ▾│ [VT-CHAI-01 ▾] Chai 500  │                        │               │ 1     │ Theo đơn vị ▾  │ cái ▾  │ 2         │ Bên mình ▾   │✎ ✕│
│ 5  │ Thùng ▾      │ [VT-THUNG-01 ▾] Thùng 24 │                        │               │ 1     │ Theo một thùng │ cái ▾  │           │ Bên mình ▾   │✎ ✕│
│ 6  │ Ruột ▾       │ [BTP-07 ▾] Ruột A        │                        │ [BDM_BTP07_01]│ 0,5   │ Theo đơn vị ▾  │ lít ▾  │           │ Bên mình ▾   │✎ ✕│
│ 7  │ Nhãn ▾       │ [        ▾]              │ Nhãn do nơi gia công in│               │       │ Theo đơn vị ▾  │ ▾      │           │ Nơi gia công │✎ ✕│
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
Thanh dưới (dính đáy): Có thay đổi chưa lưu · [Hủy thay đổi] [Lưu]        (chế độ xem: [Sửa] [Lập bản sửa] [Xuất Excel] ...)
```

Cột phụ (ẩn ở *Bảng rút gọn*, có trong hộp dòng): Tỷ trọng, Mã cùng ruột, Ghi chú. Hộp chi tiết dòng (bút chì) có đủ ô, nhóm *Thành phần* (vai, mã, mô tả, ghim
bản, mã cùng ruột), *Lượng* (lượng, cách tính, đơn vị, tỷ trọng, hao hụt), *Khác* (bên lo, ghi chú), nút *Xóa dòng*.

Khổ 390 (`useIsMobile`, **không** qua `LinesTable` vì nó không có chế độ thẻ): đầu phiếu một cột; `bom-line-card-list.tsx` mỗi dòng một thẻ (vai · mã hoặc mô tả ·
lượng kèm đơn vị · bên lo · dấu cảnh báo), chạm thẻ mở cùng hộp dòng; *Thêm dòng* mở hộp trống; thanh Lưu dính đáy.

## 3. Ô đầu phiếu

| Ô | Kiểu | Sửa khi | Ghi chú |
|---|---|---|---|
| Mã bản | chỉ xem | Không | `ReadOnlyValue` + `CopyButton` |
| Mã, tên sản phẩm | chỉ xem, link | Không | |
| Nơi làm | ô chọn `/api/processors/options` | Nháp, chờ duyệt, **và không phải bản thay** (`replaces_bom_id == null`) | Backend 400 nếu bản thay đổi nơi làm, mục đích, công ty: ba ô là `ReadOnlyValue` ở bản thay |
| Mục đích | `BOM_PURPOSE` | Như trên | Thuế thì hiện Công ty |
| Công ty | ô chọn công ty | Như trên | Chỉ khi Thuế |
| Quy cách thùng, hộp | số nguyên | Nháp, chờ duyệt | |
| Lượng gốc + đơn vị gốc | `DecimalTextInput` 4 số lẻ + ô chọn đơn vị | Nháp, chờ duyệt | Cùng luật số chuỗi (B2) |
| Tỷ trọng | `DecimalTextInput` 4 số lẻ | Nháp, chờ duyệt | |
| Hiệu lực từ, đến | ngày | Từ: nháp, chờ duyệt; Đến: thêm hiệu lực | |
| Ghi chú | chữ 500 | Mọi trạng thái | |

Ô chọn phụ gác theo quyền của danh mục nguồn (điểm 10): `/api/companies` cần `company.read`, `/api/units` cần `unit.read`, `/api/processors/options` cần `bom.read`
hoặc `legal_name.read`. Thiếu quyền thì ô hiện giá trị đang có dạng chỉ xem kèm câu *Không đủ quyền chọn*, không dựng ô rỗng ăn 403 im lặng.

## 4. Hành vi

1. **Bật chế độ sửa** (*Sửa* hoặc `?edit=1`): `refetch` chi tiết rồi khởi state từ đó. Đo thời lượng của khung 1a giữ nguyên, cờ *có dòng công thức* lấy từ **dòng
   máy chủ** (điểm 5).
2. **State nháp** (`utils/bom-draft.ts`): `header`, `lines` (mỗi dòng có `uid` ổn định: id thật hoặc chuỗi tạm), số đã qua `normalizeDecimal` (chuỗi hoặc `null`). Hai
   **mốc gốc** riêng: `baseHeader`, `baseLines` + `baseSignature` (`lines_signature` của BE-2). State **chỉ khởi lại** khi đổi `bom.id` hoặc khi bật chế độ sửa; dữ liệu
   truy vấn đổi tham chiếu (làm mới, `setQueryData` sau lượt `PATCH`) **không** đụng state (điểm 6). Lưu xong chỉ nâng mốc gốc tương ứng.
3. **Có đổi** so **theo giá trị đã chuẩn hóa** (`decimalEquals`, so từng khóa), không theo cờ: đầu phiếu đổi khi một ô khác mốc; dòng đổi khi số dòng, thứ tự hoặc một giá trị khác.
4. **Bản mới rỗng**: năm dòng trống vai 1 đến 5, vai 4, 5 cách tính *Theo một thùng*. Dòng trống (không mã, không mô tả) **bị bỏ khi lưu**. Chọn mã cho dòng mà lượng trống
   thì điền `'1'` và đơn vị tồn của mã.
5. **Ô chọn thành phần**: `GET /api/products?search=&item_role__in=<ALL_ITEM_ROLES>&is_active=true&with_total=false&page_size=30` (ở đây không có bộ lọc *hoặc* nên
   toán tử an toàn; dùng chung hằng với 1a), hoãn 300 ms, từ 2 ký tự; dòng kết quả: mã, tên, loại mã, đơn vị tồn. Giá trị đang chọn hiện từ dòng (mã, tên của máy chủ), kể cả
   mã đã ngưng. Đổi mã thì xóa *Mô tả*, xóa *Ghim bản*.
6. **Ghim bản**: bật khi dòng có mã; lựa chọn từ `GET /api/boms?product_id=<mã thành phần>&status=3`, và **luôn thêm giá trị đang ghim vào danh sách** (lấy
   `component_bom_code` của BE-10, thiếu thì *bản #id*) dù bản đó không còn hiệu lực, để ô Radix không hiện trống. Mã không có bản nào: *Mã này chưa có định mức*.
7. **Mã cùng ruột**: chỉ ở dòng vai 8 không có mã; hiện `same_as_product_code` + tên (BE-10); thiếu BE-10 thì một lượt `GET /api/products/{id}` cho các id đó.
8. **Lượng trống** hợp lệ chỉ khi bên lo *Nơi gia công* và dòng không mã (chữ mờ *Nơi gia công tự tính*). `'0'` không phải trống: kiểm trước khi gửi *lượng phải lớn hơn 0*.
9. **Kiểm trước khi gửi** (`validateBomLinesDraft`, luật dễ, còn lại để backend): có mã hoặc mô tả; lượng có và lớn hơn 0 (trừ mục 8); số lẻ đúng trần; tối đa 200 dòng (*Thêm
   dòng* tắt ở 200). Dòng sai tô viền đỏ, cuộn tới dòng sai đầu tiên.
10. **Tải `PUT`** (điểm 2): dựng bằng danh sách **14 khóa cố định** cho **mọi dòng** (trống là `null`, không bỏ khóa: khóa vắng là máy chủ lấy mặc định), cắt hết
    `component_code`, `*_label`, `bom_id`, `component_name`...; `line_no` = vị trí; kèm `expected_signature = baseSignature`.
11. **Lưu** (`hooks/use-bom-save.ts`, quyết 3): khóa bấm đúp bằng `useRef`; `PATCH` chỉ ô đầu phiếu đổi; rồi `PUT .../lines` nếu dòng đổi. Mỗi lượt trả `BomDetail`:
    `setQueryData(bom(id))`, làm mới gốc `allBoms`; nâng mốc gốc. Không có gì đổi thì không gọi.
12. **Lỗi**: 400 hiện nguyên câu trên bảng (*Dòng N: ...*, vòng lặp, quá 10 tầng), giữ dòng. **422**: hiện câu, tô dòng theo `details[].loc[2]` (vị trí trong `items`).
    409 `BUSY_MESSAGE`: nút *Thử lại* (gửi lại đúng tải). **409 chữ ký (BE-2)**: hộp *<câu của máy chủ>* với [Mở lại bản mới] (hỏi lại rồi bỏ thay đổi của mình, tải
    lại) và [Ở lại] (giữ bản đang gõ để chép tay); **không** xóa im lặng, **không** tự gửi lại đè. 403, 404: câu chung.
13. **Rời trang khi chưa lưu**: `useBlocker` (cả nút Quay lại của trình duyệt) + `beforeunload`; *Hủy thay đổi* hỏi lại rồi về mốc gốc.
14. **Không có `<form>`** bao trang: *Lưu* là `type="button"`; Enter trong ô không làm gì; nút mở hộp, xóa dòng đều `type="button"`.
15. **Lập bản sửa**: `reviseBom` đọc `message`; 201 *Đã lập bản thay*, 200 *Đã có bản thay đang mở* (kèm *Sửa lần cuối* của bản đó); mở bản nhận được với `?edit=1`.
16. **Xóa nháp**: hộp xác nhận ghi mã bản; xong về tab Định mức; 400 hiện nguyên câu.
17. **Lên hiệu lực khi đang bẩn**: nút tắt kèm câu *Lưu trước khi cho lên hiệu lực*.
18. **Hiệu năng 200 dòng** (điểm 7): `LinesTable` gọi `renderCell(key, row, index)`, không có component dòng; `memo` ở **ô** (`BomLineCell` nhận `value` + `uid`), **một**
    callback ổn định `onCellChange(uid, key, value)` (đổi một phần tử mảng). Đo ngay sau khi dựng bảng (việc đầu của phase), không để cuối.

## 5. Đối chiếu sheet *Bang chi tiet dinh muc*

| Cột trên sheet | Trên màn | Ghi chú |
|---|---|---|
| Mã HH | Mã sản phẩm (đầu phiếu) | Một mã nhiều bản |
| Tên nội bộ | Tên sản phẩm, chỉ xem | Sửa ở trang mã |
| Tên pháp lý | Tab Pháp lý của mã | Không nằm trên bản |
| Quy cách chai, gói | Tính chất của mã (P2) | Không nằm trên bản |
| Quy cách thùng | Quy cách thùng | |
| Nơi đóng | Nơi làm | Trống = Dùng chung |
| Mô tả chai, túi, xô / nắp / nhãn / nhãn dán thùng / hộp / thùng / VTBB khác 1 đến 3 | Cột *Mô tả* của dòng **chưa có mã** | Dòng có mã lấy tên từ mã |
| Mã VTBB: Chai, Nắp, Nhãn chai / Túi, Hộp, NDT, Thùng, VTBB khác 1, 2, 3 | Một dòng một ô: vai Bao bì chứa, Nắp, Nhãn, Hộp, Nhãn dán thùng, Thùng, Vật tư khác | Một vai nhiều dòng được |
| (không có) | Lượng, Cách tính, Đơn vị, Hao hụt, Bên lo, Ghim bản, Hiệu lực, Mặc định | Sheet ngầm hiểu 1 cái một đơn vị, thùng 1 cái một thùng |

## 6. Tệp (mỗi tệp dưới 200 dòng)

| Tạo | Sửa |
|---|---|
| `components/bom-header-form.tsx`; `components/bom-edit-lines-table.tsx` (`LinesTable`); `components/bom-line-cell.tsx` (ô `memo`); `components/bom-line-card-list.tsx` (390); `components/bom-line-dialog.tsx`; `components/bom-line-fields.tsx`; `components/bom-component-picker.tsx`; `components/bom-pin-select.tsx`; `components/bom-create-dialog.tsx`; `components/bom-save-bar.tsx`; `components/bom-conflict-dialog.tsx`; `hooks/use-bom-save.ts`; `hooks/use-bom-mutations.ts` (lập, lập bản sửa, xóa); `hooks/use-unsaved-guard.ts`; `utils/bom-draft.ts` (khởi state, hai mốc, dòng trống, có đổi, tải 14 khóa, `validateBomLinesDraft`, `buildStarterLines`) + test; `utils/bom-line-columns.ts` | `pages/bom-detail-page.tsx` (khung 1a: thêm chế độ sửa); `components/product-bom-tab.tsx`; `components/bom-lifecycle-actions.tsx`, `utils/bom-actions.ts` (thêm `edit`, `revise`, `delete`, `openPage`) |

## 7. Bài kiểm (vitest, cạnh tệp)

- `bom-draft.test.ts`: dòng trống bị bỏ; nhận `0.1`, `1.0`, `0.000001` (số JSON) mở rồi không sửa thì *không đổi*, không dựng tải; tải luôn đủ 14 khóa, không có khóa lạ;
  `line_no` = vị trí; dòng nơi gia công lo không mã được lượng `null`; `'0'` bị chặn; 201 dòng bị chặn; năm dòng khởi đầu; bản thay khóa ba ô.
- `bom-actions.test.ts`: `edit`, `revise`, `delete` theo trạng thái và quyền; trạng thái lạ không nút.
- `bom-detail-page.test.tsx`: thiếu `bom.write` không có *Sửa*; lưu chỉ đầu phiếu thì không gọi `PUT`; **làm mới truy vấn giữa lúc bẩn không mất dòng**; lượt hai lỗi giữ dòng và
  câu *Đã lưu đầu phiếu*; 400 hiện nguyên câu; 422 tô đúng dòng; 409 chữ ký hiện hộp, không gửi lại; 409 bận có *Thử lại*; bấm *Lưu* năm lần một lượt; Enter không gọi API;
  rời trang khi bẩn hiện hộp; thêm dòng nguyên liệu khi đang sửa không mở phiên đo mới.
- `bom-create-dialog.test.tsx`, `bom-component-picker.test.tsx` (gửi `item_role__in`, `with_total=false`), `bom-pin-select.test.tsx` (giá trị ghim ngoài danh sách vẫn hiện).

## 8. Việc làm

- [x] Bảng `LinesTable` sửa được với ô `memo`; **đo 200 dòng ngay** (ghi số vào `reports/`)
- [x] Đầu phiếu theo trạng thái và bản thay; ô chọn phụ gác quyền
- [x] Hộp dòng, thẻ 390, ô chọn thành phần, ghim, cùng ruột
- [x] Lưu hai lượt, 400, 422, 409 bận, 409 chữ ký, chặn rời trang
- [x] *Lập bản mới*, *Lập bản sửa*, *Xóa nháp*. Khóa *Lên hiệu lực* khi bẩn: KHÔNG áp dụng, chế độ sửa không có nút này (chủ ý, thoát chế độ sửa rồi bấm ở chế độ xem). Bản hiệu lực / hết hiệu lực có nút riêng *Sửa ghi chú* (ghi chú, hiệu lực đến), tách khỏi sửa dòng
- [x] Bài kiểm mục 7; ba cổng xanh; đã sửa theo rà mã đợt 1b (reports/ra-ma-dot-1b.md): B1, B2, N1 đến N8, G1, G3 đến G7

## 9. Xong khi

Ca 06-D1 đến 06-D13 ở [phase 06](phase-06-kiem-thu.md) đạt.

## 10. Rủi ro

| Rủi ro | Giảm |
|---|---|
| Ghi đè nháp của người khác | BE-2 + hộp xung đột; ca hai phiên 06-D10 |
| Đặt lại nháp khi truy vấn đổi | Mục 4.2; bài kiểm làm mới giữa lúc bẩn |
| Lưu hai lượt, lượt hai lỗi | Câu riêng, giữ dòng, ở lại chế độ sửa |
| Bảng 200 dòng chậm | Mục 4.18, đo đầu phase |
| Giá trị trên 15 chữ số có nghĩa | Giới hạn của đường đọc (plan mục 4); số thật dưới 10 chữ số |

## 11. Bảo mật

Chỉ gọi đường đã gác; nút ẩn chỉ để gọn, backend vẫn chặn. Đọc chi tiết ghi *xem công thức* và có đo thời lượng. Không lưu dòng định mức vào `localStorage` (chỉ bố cục cột).
