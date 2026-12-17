# Phase 03. Đợt 1c: tên pháp lý, hồ sơ, giấy tờ; tab Pháp lý trên mã; giấy sắp hết hạn

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Xong** (đợt 1c; còn: lọc theo bên và phạm vi chờ BE-3, gia hạn chỉ đòi `legal_name.create` ở máy chủ; chờ ca tay L1 đến L10) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 6,5 ngày. Làm sau [đợt 1a](phase-01-nen-chung.md) (nối tiếp sau 1b theo mặc định, song song được). **Cần BE-9** (tên
của thương hiệu, công ty, nơi gia công, mã trong API pháp lý). Căn cứ: B10, B11
ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); việc *để P9* và hợp đồng với màn Hạn giấy tờ ở
[P3 phase 02](../261211-san-pham-p3-phap-ly-duoc-cr-812/phase-02-man-hinh.md) mục 2, 3; màn của anh Bảo ở
[bao-CR-818 phase 02](../261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/phase-02-man-hinh.md) mục 4 (chỉ đọc để tránh trùng; **không sửa** tệp nào của màn
đó, quyết 12). Khuôn: `license-detail-sheet.tsx`, `supplier-licenses-tab.tsx` (bao-CR-818), `DocumentAttachmentsCard`.

## 1. Ai thấy gì

| Người xem | Thấy |
|---|---|
| Thiếu `legal_name.read` | Không có mục menu *Tên pháp lý*, không có tab *Pháp lý* trên trang mã; ô chữ *Tên pháp lý* trên biểu mẫu mã vẫn đọc được (chữ in trên bao bì, không nhạy cảm) |
| `legal_name.read` | Danh sách tên, chi tiết, giấy sắp hết hạn, tab Pháp lý trên mã (nhãn chín giá trị, câu cảnh báo), xem bản quét |
| `legal_name.create` | *Thêm tên*, *Thêm hồ sơ*, *Thêm giấy*, *Gia hạn* |
| `legal_name.write` | Sửa tên, hồ sơ, bên, phạm vi, giấy; ngưng; tải bản quét; *Gắn tên* cho mã; *Đổi trạng thái pháp lý* của mã |
| `legal_name.delete` | Xóa tên (chưa gắn mã nào), hồ sơ, giấy |
| `legal_name.export` | *Xuất Excel* danh sách tên |

Vai mẫu: `mfg_legal` đủ hết; `mfg_manager` đọc, in, xuất; `mfg_bom_editor`, `mfg_bom_viewer` chỉ đọc.

## 2. Bản phác

Màn `/production/legal-names` (menu *Sản xuất › Danh mục › Tên pháp lý*), hai tab:

```
Tên pháp lý                                                         [Thêm tên] [Xuất Excel]
[Tên pháp lý] [Giấy sắp hết hạn]
┌──────────────────────────────────────────────────────────────────────────────────────┐
│ [Tìm mã, tên, hoạt chất…]  [Loại ▾]  [Đang dùng ▾]                  [Tải lại] [Cột] │
│ Mã       │ Tên pháp lý            │ Loại      │ Hoạt chất       │ Hồ sơ │ Mã đang gắn │ Đang dùng │
│ PL-0001  │ <tên>                  │ Phân bón│ <hoạt chất>     │ 2     │ 37          │ có        │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

Tab *Giấy sắp hết hạn* (`?view=expiring`), B11:

```
│ Trong [180 ngày ▾]  Tình trạng [Sắp hết hạn, Hết hạn, Đang gia hạn, Thiếu ngày ▾]  Loại giấy [▾]  [x] Chỉ hồ sơ đang kinh doanh │
│ Tên pháp lý / hồ sơ số │ Loại giấy │ Số giấy │ Ngày hết hạn │ Còn lại │ Tình trạng │ Ghi chú gia hạn │ Mã bị ảnh hưởng │
```

Trang chi tiết `/production/legal-names/:id`:

```
Sản xuất › Tên pháp lý › <tên>
┌ <tên> · PL-0001 · Phân bón · Đang dùng ──────────────────────── [Sửa] [Ngưng] [Xóa] ┐
│ Hoạt chất: …   Ghi chú: …                                                                │
└──────────────────────────────────────────────────────────────────────────────────────────┘
[Hồ sơ] [Mã đang gắn (37)] [Lịch sử]
┌ Hồ sơ số 1 · Đang kinh doanh · Thuê tên độc quyền · [Sắp hết hạn] ── [Sửa hồ sơ] [⋯] ┐
│ Cung ứng: … · Công ty nhận hóa đơn: … · Đường dẫn hồ sơ: … · Ghi chú: …                 │
│ Các bên ──────────────────────────────────────────────────────── [Sửa các bên]          │
│   Bên cho thuê tên: <công ty> · Bên nhận thuê tên: <công ty>                             │
│ Phạm vi áp dụng ─────────────────────────────────────────────── [Sửa phạm vi]          │
│   Nơi gia công: <nơi> (Nhận ủy quyền) · Thương hiệu: <thương hiệu>    (trống: Không giới hạn) │
│ Giấy tờ ───────────────────────────── [ ] Hiện giấy đã ngưng   [Thêm giấy]              │
│   Loại giấy        │ Số     │ Cấp     │ Từ      │ Đến     │ Tình trạng   │ Bản quét │     │
│   Ủy quyền         │ 12/UQ  │ …       │ …       │ …       │ Sắp hết hạn  │ 1 tệp    │ ⋯   │
│                                         (⋯: Sửa · Gia hạn · Ngưng · Bản quét · Xóa)    │
└──────────────────────────────────────────────────────────────────────────────────────────┘
[Thêm hồ sơ]
```

Hộp *Gia hạn* (tệp riêng, không gộp vào hộp giấy): loại giấy (chỉ xem, theo giấy cũ) · số mới · ngày cấp · từ · đến hoặc [x] Vô hạn · ghi chú · câu *Lưu là
giấy cũ thành Ngưng ngay* · [Lưu] → hộp chuyển sang bước *Bản quét* của giấy mới (`DocumentAttachmentsCard` loại `legal_document`) · [Xong]. Đóng hộp giữa
chừng thì giấy mới vẫn đã lưu: dòng giấy chưa có bản quét hiện nút *Thêm bản quét* ngay trên dòng (điểm 4).

Tab *Pháp lý* trên trang mã (gác `legal_name.read`):

```
Tên pháp lý: <tên> ↗            [Đổi tên] [Bỏ tên]      (chưa gắn: Chưa gắn tên pháp lý [Gắn tên])
Tình trạng giấy tờ (máy tính): [Sắp hết hạn]  Ủy quyền số 12/UQ hết hạn 01/03/2027 (còn 76 ngày)
Trạng thái pháp lý (người phụ trách đặt): Đủ        [Đổi trạng thái pháp lý]
Hồ sơ áp dụng cho mã này:
  Hồ sơ số 1 · Thuê tên độc quyền · Sắp hết hạn
  Hồ sơ số 2 · Sở hữu · Còn hạn
```

Khổ 390: danh sách và B11 dùng `mobileCard` (tên, loại, số hồ sơ; giấy: tên, loại giấy, ngày hết hạn, tình trạng); trang chi tiết xếp một cột, bảng giấy
thành thẻ; hộp chiếm toàn màn.

## 3. Hành vi

1. **Danh sách tên**: `GET /api/legal-names` lọc `q`, `category`, `is_active`, xếp tại máy chủ (`sort_by` tên, mã, loại), 50 dòng; bộ lọc trên đường
   dẫn; *Xuất Excel* gọi `/api/legal-names/export` cùng bộ lọc và thứ tự. Câu bảng rỗng tách *rỗng vì lọc* và *chưa có tên nào*.
2. **Thêm tên**: hộp (tên bắt buộc, mã, loại `LEGAL_CATEGORY`, hoạt chất, ghi chú) → `POST` → mở trang chi tiết. Trùng tên thì hiện nguyên câu backend.
3. **Chi tiết**: `GET /api/legal-names/{id}` một lượt (năm truy vấn cố định ở backend), trả mọi hồ sơ, bên, giấy (cả giấy ngưng), phạm vi, kèm `state`.
   Mọi thao tác ghi xong thì **tải lại chi tiết** (đường ghi con trả bản ghi con, không trả cả tên). Tên của thương hiệu, công ty, nơi gia công, mã ở bên, phạm vi,
   giấy lấy từ trường BE-9 (`*_name`, `product_code`); không gọi thêm đường tra theo id.
4. **Hồ sơ**: *Thêm hồ sơ* (`POST /api/legal-names/{id}/records`, số hồ sơ tự tăng); *Sửa hồ sơ* (`PATCH /api/legal-records/{rid}`: hiện trạng
   `LEGAL_BIZ_STATUS`, sở hữu `LEGAL_OWNERSHIP`, cung ứng `LEGAL_SUPPLY_MODE`, công ty nhận hóa đơn, đường dẫn hồ sơ, ghi chú, đang dùng); xóa hỏi lại,
   câu hỏi ghi rõ *bên, giấy tờ, phạm vi, bản quét đi theo*.
5. **Các bên, phạm vi** sửa **cả bộ** trong hộp có bảng nhỏ (thêm, bớt dòng) rồi `PUT .../parties`, `PUT .../scopes` (backend so phần chênh theo `id`).
   Mỗi dòng phạm vi chọn **đúng một** loại: Thương hiệu, Công ty, Nơi gia công (`/api/processors/options`), Mã (ô chọn mã như phase 02), kèm quan hệ
   `LEGAL_RELATION` và ghi chú. Phạm vi rỗng hiện *Không giới hạn*. Hộp không đặt trong `<form>` của trang; Enter trong ô không lưu. Ô chọn phụ gác theo quyền
   danh mục nguồn (`/api/product-brands` `product.read`, `/api/companies` `company.read`, `/api/processors/options` `bom.read` hoặc `legal_name.read`); thiếu quyền
   thì loại đó không có trong ô chọn loại, dòng cũ loại đó hiện chỉ xem (điểm 10).
6. **Giấy tờ**: bảng ẩn giấy ngưng mặc định (công tắc *Hiện giấy đã ngưng*); tình trạng hạn lấy `state_label` backend trả, màu theo
   `LEGAL_EXPIRY_STATE_CODE`. *Thêm giấy* và *Sửa* một hộp (loại `LEGAL_DOC_TYPE`, số, ngày cấp, từ, đến, vô hạn, đang gia hạn + ghi chú gia hạn, nơi gia
   công liên quan, ghi chú). *Vô hạn* tắt ô *Đến*. *Gia hạn* = `POST .../documents` kèm `replaces_id`. *Ngưng* = `PATCH is_active=false` kèm hộp hỏi.
   *Bản quét* mở ngăn bên (khuôn `license-detail-sheet.tsx`) có `DocumentAttachmentsCard entity="legal_document"`, `canManage = can('legal_name','write')`.
   **Tải `PATCH` giấy** (điểm 3): backend dùng `exclude_unset`, nên xóa ngày hay bật *Vô hạn* phải gửi tường minh `valid_to: null` (và `valid_from: null` khi xóa);
   hàm thuần `buildDocumentPatch(old, form)` chỉ gửi ô đổi, ô bị xóa gửi `null`.
7. **Mã đang gắn tên**: bảng máy chủ `GET /api/products?legal_name_id=<id>&item_role__in=0,1,2,3,4,5` (cột mã, tên, loại mã, thương hiệu, trạng thái pháp
   lý); bấm dòng mở trang mã tab Pháp lý. *Gắn thêm mã* (`legal_name.write`): hộp chọn nhiều mã (tối đa 500) → `PUT /api/products/legal-name`.
8. **Lịch sử**: `ProductHistoryTimeline object="legal_name"` (CR-817).
9. **Tab Pháp lý trên trang mã**: `POST /api/legal-checks {product_ids:[id], detail:true}` (mutation chạy khi mở tab, không tải trước; đường không ghi
   nhật ký nhưng giữ một khuôn với tab Định mức), hiện nhãn `PRODUCT_LEGAL_DISPLAY`, câu cảnh báo, từng hồ sơ. *Gắn tên* / *Đổi tên*: hộp ô chọn tên
   (`GET /api/legal-names?q=&is_active=true`) → `PUT /api/products/legal-name {product_ids:[id], legal_name_id}`. *Bỏ tên*: hộp hỏi ghi rõ *chữ tên pháp lý
   cũ vẫn giữ trên mã* (luật đồng bộ P3) → `legal_name_id: null`. Xong thì làm mới chi tiết mã và kết quả kiểm.
   **Đổi trạng thái pháp lý** (điểm 11, quyết 18): nút cần `legal_name.write`, hộp chọn `PRODUCT_LEGAL_STATUS` + ghi chú (bắt buộc khi xấu hơn, câu backend) →
   `POST /api/products/{id}/status {legal_status, note}` (chỉ gửi trường này). Hai nhãn tách tên: *Tình trạng giấy tờ (máy tính)* và *Trạng thái pháp lý (người
   phụ trách đặt)*; không nhãn nào *thắng*.
10. **Giấy sắp hết hạn (B11)**: `GET /api/legal-documents/expiring` qua hàm riêng `listLegalDocumentsExpiring` ở `api/legal-api.ts` (không sửa `processor-api.ts`
    của anh Bảo), phân trang máy chủ 50 dòng (tham số `page`, `size`; `state` lặp), tham số trên đường
    dẫn; ô *Trong N ngày* mặc định bỏ trống để máy chủ dùng ngưỡng ở Cấu hình hệ thống (180), hiện con số `within_days` máy chủ trả. Bấm dòng mở
    trang tên, cuộn tới hồ sơ `#record-<legal_record_id>` và tô giấy đó. Khi BE-4 có: thêm ô nơi gia công, thương hiệu, tìm chữ.
11. **Không sửa màn Hạn giấy tờ của anh Bảo** (quyết 12, câu chờ chốt 4 mặc định *không*). Cách phối hợp ở mục 10 của [plan.md](plan.md).
12. Kiểm tuân thủ **chỉ hiện nhãn và câu**, không chặn lưu (luật 7 của cụm Sản xuất). Bấm đúp mọi nút ghi chặn bằng `useRef`.

## 4. Đối chiếu sheet *PHÁP LÝ SẢN PHẨM (TỪ 30.10.25)*

| Khối cột trên sheet | Trên màn | Ghi chú |
|---|---|---|
| A STT, B Phân loại, C Tên pháp lý, D Công thức pháp lý | Tên: loại, tên, hoạt chất | Một tên nhiều hồ sơ (sheet: mỗi dòng một hồ sơ) |
| E, F Hiện trạng kinh doanh | Hồ sơ: hiện trạng | |
| G đến N Ủy quyền (ngày, bên cho thuê, bên nhận thuê, hình thức sở hữu, số, cảnh báo) | Giấy loại *Ủy quyền* + bảng *Các bên* + hồ sơ: hình thức sở hữu | Cột cảnh báo do máy tính |
| O đến V Giấy đăng ký / lưu hành; X đến AF Công bố, thông báo tiếp nhận hợp quy | Giấy tờ, mỗi loại một dòng | Không giới hạn năm khối cố định |
| AM đến AS Thông tin NCC 1 đến 3 và phân loại sở hữu | Phạm vi loại *Nơi gia công* kèm quan hệ | |
| AW đến BB Hợp đồng nội bộ | Giấy loại hợp đồng | Hạn hợp đồng gia công nhắc ở màn của anh Bảo (quyết 18 của bao-CR-818) |
| BD đến BI các cột thương hiệu đang dùng tên | Phạm vi loại *Thương hiệu* | Sáu cột thành dòng |
| Bản quét (để ngoài sheet) | Bản quét của từng giấy | Riêng tư, gác `legal_name` |

## 5. Tệp

| Tạo | Sửa |
|---|---|
| `pages/legal-name-list-page.tsx` (hai tab); `pages/legal-name-detail-page.tsx`; `components/legal-name-form-dialog.tsx`; `components/legal-record-card.tsx`; `components/legal-record-form-dialog.tsx`; `components/legal-parties-dialog.tsx`; `components/legal-scopes-dialog.tsx`; `components/legal-document-table.tsx`; `components/legal-document-form-dialog.tsx` (thêm, sửa); `components/legal-document-renew-dialog.tsx` (gia hạn + bước bản quét, tách riêng cho dưới 200 dòng); `components/legal-document-scan-sheet.tsx`; `components/legal-expiring-table.tsx`; `components/legal-name-products-table.tsx`; `components/product-legal-tab.tsx`; `components/product-legal-status-dialog.tsx`; `components/legal-name-picker-dialog.tsx`; `hooks/use-legal-names.ts`; `hooks/use-legal-mutations.ts`; `utils/legal-scope-row.ts` + test; `utils/legal-document-patch.ts` + test | `config/product-detail-tabs.tsx` (tab *Pháp lý*, `permission: legal_name.read`); `routes.tsx` (mục *Tên pháp lý* `path: /production/legal-names` gác `legal_name.read`; hai route) + `routes.test.ts` |

## 6. Bài kiểm

- `legal-scope-row.test.ts`: dòng có hai loại bị từ chối trước khi gửi; dòng rỗng bị bỏ; giữ `id` dòng cũ.
- `legal-document-patch.test.ts`: bật *Vô hạn* gửi `valid_to: null`; xóa ngày gửi `null`; ô không đổi không gửi.
- `legal-document-form-dialog.test.tsx`, `legal-document-renew-dialog.test.tsx`: *Vô hạn* tắt ô *Đến*; *Gia hạn* gửi `replaces_id`; lưu xong chuyển bước bản quét;
  đóng giữa chừng thì dòng giấy mới có nút *Thêm bản quét*; bấm đúp một lượt.
- `legal-name-detail-page.test.tsx`: thiếu `legal_name.write` không có nút sửa; giấy ngưng ẩn mặc định; phạm vi rỗng hiện *Không giới hạn*.
- `product-legal-tab.test.tsx`: mở tab gọi `legal-checks` đúng một lượt với `detail: true`; *Bỏ tên* có câu *chữ cũ vẫn giữ*; thiếu `legal_name.write` không có nút
  đổi trạng thái; hộp đổi trạng thái chỉ gửi `legal_status` + `note`.
- `legal-name-list-page.test.tsx`: tab B11 gửi đúng tham số; bộ lọc đổi thì về trang 1 (`usePageResetOnFilterChange`); câu rỗng hai nghĩa.
- `routes.test.ts`: mục mới cần `legal_name.read`; gõ thẳng `/production/legal-names/1` không có quyền bị chặn.
- Hiện tên phạm vi, bên từ trường BE-9; thiếu trường (máy chủ cũ) thì hiện `#id`, không lỗi.

## 7. Việc làm

- [ ] Danh sách tên + hộp thêm tên + xuất; dựng khung trang chi tiết (đã làm); **ảnh 1440 + 390 gửi duyệt (quyết 16): đã chụp, chờ anh Được duyệt** (bộ ảnh cuối ở `$CLAUDE_JOB_DIR/tmp/cr824-1c-final-*.png`: `list-`, `detail-`, `docs-`, `renew-`, `expiring-`, `product-legal-` mỗi loại hậu tố `1440` và `390`)
- [x] Trang chi tiết: đầu tên, thẻ hồ sơ, bên, phạm vi
- [x] Bảng giấy, thêm, sửa, gia hạn, ngưng, xóa, bản quét
- [x] Mã đang gắn, gắn thêm mã, lịch sử
- [x] Tab Pháp lý trên trang mã, hộp đổi trạng thái pháp lý
- [x] Tab Giấy sắp hết hạn
- [x] Bài kiểm mục 6; ba cổng

Ghi chú làm 1c: kiểm pháp lý dùng `useQuery` (tab dựng lười nên chạy khi mở tab); danh sách lọc loại, đang dùng, tìm chữ (lọc theo bên, phạm vi, tình trạng hạn, công ty chờ BE-3); cột *Bản quét* của bảng giấy là nút, chưa có số tệp (cần máy chủ trả `scan_count`); danh sách mã đang gắn chưa có cột thương hiệu (máy chủ chưa trả tên).

**Nợ backend (rà mã 1c, chưa đổi ở CR này):** `POST /api/legal-records/{rid}/documents` kèm `replaces_id` chỉ đòi `legal_name.create` nhưng ngưng giấy cũ (việc của `write`); bước tải bản quét lại cần `write`. Giao diện hiện đòi cả hai: người chỉ có `create` thấy mục *Gia hạn* mờ kèm câu giải thích. **Câu mở cho chủ CR-812:** có chủ ý để `create` đủ ngưng giấy cũ không? Nếu không thì backend đòi thêm `write` khi có `replaces_id`. Gia hạn bắt buộc ngày hết hạn hoặc Vô hạn (giao diện chặn).

## 8. Xong khi

Ca 06-L1 đến 06-L10 ở [phase 06](phase-06-kiem-thu.md) đạt.

## 9. Rủi ro

| Rủi ro | Giảm |
|---|---|
| Lưu cả bộ bên / phạm vi từ bản cũ trong bộ đệm làm mất dòng người khác vừa thêm | Mở hộp là tải lại chi tiết; lưu xong tải lại; hai người cùng sửa một hồ sơ hiếm |
| Xóa tên kéo theo hồ sơ, giấy, bản quét | Hộp hỏi ghi số hồ sơ, giấy sẽ mất; backend chặn nếu tên còn gắn mã |
| Gia hạn đóng giữa chừng: giấy mới không bản quét, giấy cũ đã ngưng giữ bản quét | Câu trong hộp; nút *Thêm bản quét* trên dòng giấy mới |
| Hai nhãn pháp lý lệch nhau làm người đọc rối | Tách tên nhãn (quyết 18); HDSD giải thích |
| Bản quét lộ qua đường dẫn thẳng | Loại `legal_document` riêng tư (`PRIVATE_ENTITIES`): xem qua `/api/attachments/{id}/view`, không dùng `url` |

## 10. Bảo mật

Mọi đường gác `legal_name.*`; bản quét riêng tư. Tab Pháp lý không hiện cho người thiếu `legal_name.read` (không để mở rồi ăn câu *chưa được cấp quyền*,
cùng cách tab Tồn kho).
