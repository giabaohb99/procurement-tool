# Phase 04. Tab Lịch sử thay đổi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026; sửa theo rà cổng 2 (B3, B4, B5, B8, C7) | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 1,5 ngày. Làm **ngay sau** [phase 01](phase-01-nen-chung.md), trước phase 02 (khối lịch sử của bản trong tab Định mức
dùng component của phase này). Căn cứ: B15 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); mục *Lịch sử, xem công thức* của
[api.md](../../tai-lieu-ky-thuat/api.md); dòng B15 ở [phase 02 của P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/phase-02-man-hinh.md).

## 1. Ai thấy gì

Tab không gác thêm: ai mở được trang chi tiết mã (`product.read`) thì xem được lịch sử của mã (luật B15). Backend tự che:

- Thiếu `bom.read`: giá trị dòng định mức (`before_value`, `after_value`) là `null` kèm `is_masked`, `mask_reason`; ở dòng **thêm / xóa** các khóa gác
  trong `snapshot_json` bị đổi thành chuỗi `"***"`. Dòng ghi lúc còn che lúc ghi (P4 đến P6) thì người có quyền cũng thấy `"***"` với
  `mask_reason = 'not_stored'`.
- Dòng thay đổi của bảng cặp mã bị **bỏ hẳn** (không phải che) với người thiếu cả `bom.read` lẫn `supplier.read`; câu `legal_change` cần `legal_name.read`.

Giao diện **không** tự che thêm, chỉ hiện đúng lý do. Khối lịch sử của bản (`object=bom`) nằm trong tab Định mức nên đã gác `bom.read`.

## 2. Bản phác

```
┌ Lịch sử thay đổi ─────────────────────────────── [ ] Hiện lượt xem công thức ┐
│ Chỉ có thay đổi làm trên màn hoặc qua API; nhập Excel, script nạp không hiện │
│ o 12/12/2026 14:05 · Nguyễn A · Sửa định mức                                  │
│   BDM_SP001_02: lưu dòng (1 thêm, 1 sửa)                    [Xem 3 ô đổi v]   │
│     Dòng định mức #45 · Lượng      : Không đủ quyền xem → Không đủ quyền xem  │
│     Dòng định mức #46 · Thêm dòng  : Vai 3, Mã thành phần đã che, Lượng đã che│
│ o 11/12/2026 09:12 · Trần B · Đổi mã theo nhà cung cấp của sản phẩm          │
│     Cặp mã nhà cung cấp #7 · Mã bên họ : A-77 → A-778                         │
│ ...                                                                           │
│ (!) Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống                            │
│                                [Xem thêm]                                     │
└───────────────────────────────────────────────────────────────────────────────┘
```

Khổ 390: dòng thời gian một cột, ô đổi xuống dòng (*cũ* trên, *mới* dưới), không có bảng nên không tràn ngang.

## 3. Hành vi

1. `GET /api/product-history?object=product&id=<id>&limit=50&views=none` bằng `useInfiniteQuery`, khóa `productHistory(object, id, views)` dưới gốc
   `allProductHistory` (mọi mutation định mức, cặp mã làm mới gốc này, phase 01 mục 3). *Xem thêm* gửi `before_id = next_before_id`; `next_before_id`
   rỗng thì ẩn nút. Công tắc *Hiện lượt xem công thức* đổi `views` sang `all` (backend mặc định `all` nên luôn gửi rõ).
2. Mỗi mục: lúc (`formatDateTime`), người (`by`), `action_label`, `message`; danh sách `changes` thu gọn sẵn, mở ra theo từng mục.
3. Một ô đổi dựng bằng hàm thuần `describeHistoryChange(change)` (`utils/history-change-text.ts`):

   | Điều kiện | Hiện |
   |---|---|
   | `is_masked` và `mask_reason = 'no_permission'` | *Không đủ quyền xem* |
   | `is_masked` và `mask_reason = 'not_stored'` | *Không lưu giá trị (ghi trước 12/2026)* |
   | `is_masked` mà lý do lạ hoặc rỗng (lưới an toàn) | *Không đủ quyền xem* |
   | Dòng thêm / xóa có `snapshot_json`: giá trị **đúng bằng `"***"`** | *đã che*; câu lý do (theo `mask_reason`, hai câu trên) hiện **một lần** ở đầu ô đổi |
   | Dòng thêm / xóa: giá trị khác | Nhãn ô kèm giá trị, theo kiểu ô ở mục 4; hiện vài cặp đầu, mở ra mới hiện đủ |
   | Giá trị `null` hay chuỗi rỗng, không che | *(trống)* (không phải ô che, không phải `—`) |
   | Giá trị khác | Theo kiểu ô ở mục 4 |

   Không ô nào hiện trống, không ô nào hiện nguyên `***`.
4. `utils/history-field-labels.ts` khai cho các bảng của P1, P4, P5 (`tab_product`, `tab_bom`, `tab_bom_line`, `tab_product_supplier_code`): nhãn bảng,
   nhãn ô **và kiểu ô** (`number`, `text`, `date`, `code`). **Chỉ ô kiểu `number`** mới qua `formatDecimal`; ô kiểu `code` (vai, trạng thái, bên lo,
   cách tính, tình trạng hàng) đổi nhãn bằng bộ mã sinh tự động tương ứng (`BOM_LINE_ROLE`, `BOM_STATUS`, `BOM_SUPPLIER`, `BOM_QTY_BASIS`,
   `SUPPLIER_CODE_STATUS`, `STOCK_CONDITION`), không gõ tay nhãn; ô `text` và ô chưa khai hiện **nguyên chuỗi** (mã `NH-001`, tên). Ô chưa có trong bảng
   hiện nguyên tên cột (không đoán).
5. `truncated = true`: dòng *Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống*, kèm link `/system/audit-logs` khi người xem có `audit.read`.
6. 404 (bản ghi đã xóa hẳn): *Bản ghi không còn, không có lịch sử để xem.* Lỗi khác: câu lỗi chung kèm nút *Thử lại*.
7. Lượt *xem công thức* ghi tối đa 100 bản mỗi lượt (dòng cuối *và N bản khác*): hiện nguyên `message`, không hứa *mọi bản*.
8. Câu chú thích dưới tiêu đề: thay đổi không kèm dòng hành động (nhập Excel danh mục, script nạp gộp, việc nền) **không** có ở đây, để người dùng không
   tưởng mất dữ liệu.

## 4. Tệp

| Tệp (dưới `modules/production/`) | Việc | Cỡ ước |
|---|---|---|
| `components/product-history-timeline.tsx` | Dòng thời gian dùng lại cho `object=product` và `object=bom`; nhận `object`, `id`, `collapsible?` | 150 |
| `components/product-history-change-list.tsx` | Danh sách ô đổi của một mục | 90 |
| `utils/history-change-text.ts` | `describeHistoryChange`, `describeSnapshot` | 90 |
| `utils/history-field-labels.ts` | Nhãn bảng, nhãn ô, kiểu ô, bộ mã của ô kiểu `code` | 90 |
| `config/product-detail-tabs.tsx` | Tab `change-history` *Lịch sử thay đổi* | +6 |

Dùng `TimelineItem` (`shared/ui/timeline-item.tsx`) cho trục dọc; không sửa `shared/audit`.

## 5. Điều tự quyết riêng phase này

| Quyết | Lý do | Nếu đổi thì sửa gì |
|---|---|---|
| Bảng nhãn ô và kiểu ô viết ở giao diện cho bốn bảng | Backend trả tên cột thô và giá trị dạng chuỗi; màn tổng B15 của P9 cũng cần, khi đó nên để backend trả `field_label`, `field_type` | Backend trả hai trường đó thì xóa `history-field-labels.ts`, sửa `describeHistoryChange` |
| `"***"` trong bản chụp đổi thành *đã che* chỉ khi dòng có `is_masked` | Một giá trị thật có thể là chuỗi `***` ở ô chữ do người gõ; dòng không che thì hiện nguyên | Bỏ điều kiện nếu backend đổi sang khóa riêng cho giá trị bị che |
| Không gộp với khối *Hoạt động* ở tab Thông tin | Xem quyết 8 ở plan.md | |

## 6. Việc cần làm

- [ ] `history-change-text.ts`, `history-field-labels.ts` kèm bài kiểm (ô chữ không bị làm trống, `***` trong bản chụp, `null` không che)
- [ ] `product-history-timeline.tsx`, `product-history-change-list.tsx`
- [ ] Thêm tab; phase 02 gắn khối lịch sử của bản vào `bom-detail-panel.tsx`
- [ ] Bài kiểm ở [phase 05](phase-05-kiem-thu.md)

## 7. Xong khi

Ca L1 đến L7 ở [phase 05](phase-05-kiem-thu.md) đạt; ba cổng xanh.

## 8. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Ô che hiện trống hoặc hiện `***`, người xem tưởng giá trị thật | Trung bình × Trung bình | Bảng ở mục 3, bài kiểm từng nhánh kể cả lý do lạ và bản chụp |
| `formatDecimal` áp lên ô chữ làm ô trống | Trung bình × Trung bình | Chỉ ô khai kiểu `number`; `formatDecimal` trả nguyên chuỗi không phải số |
| Hai lịch sử (khối *Hoạt động* và tab mới) làm người dùng rối | Trung bình × Thấp | Câu chú thích; P9 ẩn khối cũ |
| `snapshot_json` lớn làm dòng quá dài | Thấp × Thấp | Hiện vài cặp đầu, mở ra mới hiện đủ |

## 9. Quay lui

Bỏ tab ở `product-detail-tabs.tsx` và khối ở `bom-detail-panel.tsx`.
