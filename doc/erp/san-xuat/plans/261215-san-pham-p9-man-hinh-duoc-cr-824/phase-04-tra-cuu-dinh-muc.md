# Phase 04. Tra cứu định mức: danh sách, dùng ở đâu, so hai bản, phiếu in, nơi được phép

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 16/12/2026 | anh Được (NSU231) | **Xong** (đợt 2a: danh sách, Dùng ở đâu; đợt 2b: so hai bản, phiếu in, nơi được phép; rà mã độc lập đã sửa; chờ ca tay 06-R3 đến R8) | duoc-CR-824-san-pham-p9-man-hinh |

Thuộc [kế hoạch](plan.md). Ước lượng 5 ngày. Đợt 2. Làm sau [phase 02](phase-02-bieu-mau-dinh-muc.md) (trỏ tới trang bản) và [phase 03](phase-03-phap-ly.md)
(B12 gần rỗng tới khi có hộp *Sửa phạm vi*). Căn cứ: B04, B05, B06, B08,
B12 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md).

## 1. Ai thấy gì

| Màn | Gác | Ghi chú |
|---|---|---|
| Định mức (B05) | `bom.read` | Danh sách không có dòng nên **không** ghi *xem công thức* |
| Tab *Dùng ở đâu* (B06) trên trang mã | `bom.read` (khai `permission` của tab) | Đường ghi *xem công thức* cho bản cha có dòng nguyên liệu, phụ gia |
| So hai bản (B08) | `bom.read` | Hai lượt chi tiết, hai dấu *xem công thức* |
| Phiếu in (B04) | `bom.print` (khai ở `print-route-access.ts`) | Đường ghi *xem công thức* loại *in* |
| Nơi được phép (B12) | một trong `bom.read`, `legal_name.read` | Ô lọc tên pháp lý chỉ hiện khi có `legal_name.read` |

## 2. Bản phác

Định mức `/production/boms`:

```
Định mức                                                                        [Xuất Excel*]
│ [Tìm mã bản, mã sản phẩm…] [Trạng thái ▾ (nhiều)] [Nơi làm ▾] [Mục đích ▾] [Mặc định ▾]  [Bộ lọc]  │
│ Mã bản       │ Mã SP  │ Tên SP │ Bản │ Trạng thái │ Mặc định │ Nơi làm    │ Thùng │ Dòng │ Chưa mã │ Hiệu lực từ │ đến │ Sửa lúc  │
```

`*` nút xuất thêm ở phase 05 khi BE-5 có. *Bộ lọc* (nâng cao) chứa bốn ô của BE-5, chỉ khai khi backend đã nhận (máy chủ bỏ qua tham số lạ trong im lặng,
khai sớm là lọc giả).

Tab *Dùng ở đâu* trên trang mã:

```
Mã VT-NAP-01 đang nằm trong 37 bản định mức     Đường tra: VT-NAP-01 › BTP-07 (bấm để quay lại tầng)
[x] Chỉ bản hiệu lực  [ ] Chỉ bản mặc định  Nơi làm [Tất cả ▾]
│ Mã SP │ Tên SP │ Mã bản ↗ │ Bản │ Trạng thái │ Mặc định │ Vai │ Lượng │ Cách tính │ Đơn vị │ Bên lo │ [Tra tiếp ↑] │
```

So hai bản `/production/boms/compare?a=<id>&b=<id>`:

```
So BDM_SP001_02 (bản 2, Hiệu lực) với BDM_SP001_03 (bản 3, Nháp)        [Đổi chiều] [ ] Ẩn dòng giống
Đầu phiếu: Quy cách thùng 24 → 30 · Ghi chú: … → …          (chỉ ô khác)
│ Thay đổi │ Vai  │ Mã thành phần │ Lượng       │ Cách tính │ Đơn vị │ Hao hụt % │ Bên lo           │ Ghim bản │
│ Đổi      │ Nhãn │ VT-NHAN-01    │ 1 → 1,02    │           │        │ 2 → 0     │                  │          │
│ Thêm     │ Hộp  │ VT-HOP-01     │ 1           │ …         │ cái    │           │ Bên mình         │          │
│ Bỏ       │ Thùng│ VT-THUNG-01   │ 1           │ …         │ cái    │           │ Bên mình         │          │
```

Phiếu in `/print/production/boms/:id?levels=1|all&qty=` (ngoài khung, A4 dọc): đầu phiếu (mã bản, bản số, trạng thái, mã và tên sản phẩm, tên pháp lý,
nơi làm, quy cách thùng, hiệu lực), bảng dòng theo câu chờ chốt 3, chân *In lúc, người in*; nút *In* và *Đóng* ẩn khi in.

Nơi được phép `/production/allowed-processors`:

```
Xem theo (•) Nơi gia công ( ) Tên pháp lý    [Nơi gia công ▾] [Tên pháp lý ▾] [Quan hệ ▾] [Loại tên ▾] [Hiện trạng ▾]
│ Nơi gia công │ Tên pháp lý ↗ │ Hồ sơ số │ Quan hệ │ Tình trạng hạn │ Ghi chú │
Hồ sơ không giới hạn nơi làm (chỉ hiện khi lọc một tên): Hồ sơ số 2 ↗
```

Khổ 390: bốn bảng dùng `mobileCard`; trang so thành thẻ mỗi dòng đổi (vai, mã, *cũ → mới* từng ô); trang in không cần khổ hẹp.

## 3. Hành vi

1. **B05**: `GET /api/boms` lọc `status` (nhiều), `processor_id` (*Dùng chung* là 0; *tất cả* là bỏ tham số, không dùng 0 làm mốc), `purpose`,
   `company_id`, `is_default`, `q`; xếp tại máy chủ theo đúng sáu khóa backend nhận (`updated_at` mặc định giảm dần, `code`, `product_code`, `status`,
   `valid_from`, `version_no`), cột khác không bật xếp; bộ lọc trên đường dẫn; đổi lọc về trang 1. Bấm dòng mở trang bản.
2. **B06**: `GET /api/boms/where-used?component_id=` một tầng, 50 dòng, tải khi mở tab (không tải trước khi rê chuột: đường ghi dấu). *Tra tiếp* đặt mã cần
   tra sang `product_id` của dòng, nối vào *đường tra* trên đường dẫn (`?wu=<id>,<id>`), tối đa 10 tầng (trần định mức). Thiếu `processor_name`,
   `unit_name` trong dòng trả về: BE-8 (mục 7); trước khi có, đơn vị tra bằng danh mục đơn vị đã nạp, cột nơi làm ẩn.
3. **B08**: vào từ tab Định mức (tick hai bản, nút *So hai bản*) và trang bản (*So với bản trước* khi có `replaces_bom_id`). Hai `useQuery` chi tiết (dùng
   chung khóa `bom(id)` nên mở lại từ bộ đệm), hai phiên đo thời lượng. Hàm thuần `diffBomLines(a, b)` (quyết 10): khóa ghép = (vai, `component_id` hoặc
   mô tả đã chuẩn hóa chữ thường, bỏ dấu cách thừa); trùng khóa ghép theo thứ tự; ô so: lượng (máy chủ gửi số JSON: so sau `normalizeDecimal` 6 số lẻ), cách tính,
   đơn vị, tỷ trọng, hao hụt, bên lo, ghim bản, mã cùng ruột, ghi chú. Hai bản khác mã sản phẩm vẫn so được (đầu trang ghi rõ hai mã).
4. **B04**: nút *In* trên trang bản (cần `bom.print`) mở hộp nhỏ: (•) Một tầng ( ) Mọi tầng với số lượng [ ] → mở tab mới tới route in. Trang in gọi
   `GET /api/boms/{id}/print` và `GET /api/products/{product_id}` (lấy chữ tên pháp lý; 403 thì **ẩn dòng tên pháp lý**, phiếu vẫn in); gắn đo thời lượng; không in
   cột giá. Route in đi qua `guardedPrintLazy`, khai quyền ở `print-route-access.ts`. `staleTime` lớn (StrictMode dev gọi hai lần, mỗi lượt ghi một dòng *in*).
   **CSS in** (điểm 15): `@page { size: A4 portrait; margin: 12mm }`, chế độ *Mọi tầng* đổi `A4 landscape`; `thead { display: table-header-group }` lặp tiêu đề;
   `tr { break-inside: avoid }`; cỡ chữ 10pt; nút ẩn bằng `print:hidden`.
5. **B12**: `GET /api/allowed-processors`, 50 dòng; *Xem theo* đổi `sort_by` (`processor_name` / `legal_name`) và gom dòng liền nhau cùng nhóm (ô nhóm chỉ
   hiện ở dòng đầu); ô lọc nơi gia công dùng `GET /api/processors/options`; ô tên pháp lý gọi `/api/legal-names` (chỉ khi có `legal_name.read`). Có
   `unrestricted_records` thì hiện khối riêng. Bấm tên, hồ sơ mở trang tên (khi có quyền đọc pháp lý).

## 4. Tệp

| Tạo | Sửa |
|---|---|
| `pages/bom-list-page.tsx`; `pages/bom-compare-page.tsx`; `pages/bom-print-page.tsx`; `pages/allowed-processor-page.tsx`; `components/bom-where-used-tab.tsx`; `components/bom-compare-table.tsx`; `components/bom-print-dialog.tsx`; `hooks/use-bom-where-used.ts`; `hooks/use-allowed-processors.ts`; `utils/bom-diff.ts` + test; `utils/where-used-trail.ts` + test | `routes.tsx` (mục ẩn `/production/boms` thành mục hiện *Định mức*; mục *Nơi được phép* `entities: ['bom','legal_name']`; route so, B05, B12); `app/router/app-router.tsx` + `print-route-access.ts` (route in); `config/product-detail-tabs.tsx` (tab *Dùng ở đâu*); `components/bom-version-table.tsx` (tick hai bản, nút so); trang bản phase 02 (nút *In*, *So với bản trước*) |

## 5. Bài kiểm

- `bom-diff.test.ts`: thêm, bỏ, đổi, giống; hai dòng cùng vai cùng mã ghép theo thứ tự; lượng `1.000000` và `1` là giống; dòng không mã ghép theo mô tả bỏ
  dấu cách thừa; đổi mã thành phần là *Bỏ* + *Thêm*.
- `where-used-trail.test.ts`: trần 10 tầng; quay lại một tầng cắt đuôi; tham số lạ trên đường dẫn bị bỏ.
- `bom-list-page.test.tsx`: *Dùng chung* gửi `processor_id=0`, *Tất cả* không gửi; cột không xếp được thì không có nút xếp.
- `bom-where-used-tab.test.tsx`: không gọi API trước khi mở tab; *Tra tiếp* gọi với mã cha.
- `bom-print-page.test.tsx`: mặc định một tầng; *Mọi tầng* gửi `qty`; thiếu `bom.print` không có nút.
- `allowed-processor-page.test.tsx`: thiếu `legal_name.read` không có ô tên; có `unrestricted_records` hiện khối riêng.
- `routes.test.ts`: mục *Định mức* cần `bom.read`; *Nơi được phép* hiện với một trong hai khóa; gõ thẳng `/production/boms/compare`, `/production/allowed-processors`
  không quyền bị chặn; `print-route-access` chặn route in khi thiếu `bom.print`.

## 6. Việc làm

- [x] B05 trang danh sách + mục menu (2a, 16/12/2026)
- [x] B06 tab *Dùng ở đâu* (2a, 16/12/2026)
- [x] B08 trang so + lối vào ở danh sách (tick hai bản, khổ rộng) và trang bản (2b, 16/12/2026; thẻ điện thoại không có ô tick vì thẻ là một nút)
- [x] B04 hộp in + route in (2b, 16/12/2026)
- [x] B12 trang + mục menu (2b, 16/12/2026)
- [ ] Bài kiểm mục 5; ba cổng

## 7. Việc backend thêm của phase này

BE-8 (bảng mục 4 của [plan.md](plan.md)): dòng của `GET /api/boms/where-used` thêm `processor_name`, `unit_name` (một lượt nối, không thêm truy vấn theo
dòng). BE-5 cho bốn ô lọc nâng cao của B05.

## 8. Xong khi

Ca 06-R1 đến 06-R8 ở [phase 06](phase-06-kiem-thu.md) đạt.

## 9. Rủi ro

| Rủi ro | Giảm |
|---|---|
| Trang so gọi chi tiết hai bản làm người xem dò công thức nhiều bản liên tục | Mỗi lượt đã ghi dấu, đo thời lượng; người có `bom.approve` xem được ở bảng *Ai đã xem bản này* (CR-818) |
| Ô lọc khai trước khi backend nhận (lọc giả) | Bốn ô BE-5 chỉ khai sau khi BE-5 vào nhánh; bài kiểm ở backend |
| Tra tiếp vòng lặp (dữ liệu bẩn) | Trần 10 tầng ở `where-used-trail.ts`; mã đã có trong đường tra thì nút *Tra tiếp* tắt |

## 10. Bảo mật

Không thêm đường mới ngoài BE-8. Trang so, trang in bày công thức nên có đo thời lượng (quyết 8); B05 không bày dòng.
