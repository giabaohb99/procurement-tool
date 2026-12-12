# Phase 04. Tab Lịch sử thay đổi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 1 ngày. Cần [phase 01](phase-01-nen-chung.md); phase 02 dùng lại component của phase này cho khối *Lịch sử
của bản* (làm phase 04 trước phần đó, hoặc để khối đó cuối phase 02). Căn cứ: B15 ở [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md); mục
*Lịch sử, xem công thức* của [api.md](../../tai-lieu-ky-thuat/api.md); dòng B15 ở [phase 02 của P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/phase-02-man-hinh.md).

## 1. Ai thấy gì

Tab không gác thêm: ai mở được trang chi tiết mã (`product.read`) thì xem được lịch sử của mã (luật B15). Backend tự che: thiếu `bom.read` thì giá trị
dòng định mức là `null` kèm `mask_reason`; câu cặp mã cần `bom.read` hoặc `supplier.read`; câu `legal_change` cần `legal_name.read`. Giao diện **không**
tự che thêm, chỉ hiện đúng lý do. Khối lịch sử của bản (`object=bom`) nằm trong tab Định mức nên đã gác `bom.read`.

## 2. Bản phác

```
┌ Lịch sử thay đổi ─────────────────────────────── [ ] Hiện lượt xem công thức ┐
│ o 12/12/2026 14:05 · Nguyễn A · Sửa định mức                                  │
│   BDM_SP001_02: lưu dòng (1 thêm, 1 sửa)                    [Xem 3 ô đổi v]   │
│     Dòng định mức #45 · Lượng      : Không đủ quyền xem → Không đủ quyền xem  │
│     Dòng định mức #46 · Thêm dòng  : Vai Nhãn, mã NH-002 …                    │
│ o 11/12/2026 09:12 · Trần B · Đổi mã theo nhà cung cấp của sản phẩm          │
│     Cặp mã nhà cung cấp #7 · Mã bên họ : A-77 → A-778                         │
│ ...                                                                           │
│ (!) Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống                            │
│                                [Xem thêm]                                     │
└───────────────────────────────────────────────────────────────────────────────┘
```

Khổ 390: dòng thời gian một cột, ô đổi xuống dòng (*cũ* trên, *mới* dưới), không có bảng nên không tràn ngang.

## 3. Hành vi

1. `GET /api/product-history?object=product&id=<id>&limit=50&views=none` bằng `useInfiniteQuery`; *Xem thêm* gửi `before_id = next_before_id`;
   `next_before_id` rỗng thì ẩn nút. Công tắc *Hiện lượt xem công thức* đổi `views` sang `all` (khóa truy vấn có `views` nên tải lại từ đầu).
2. Mỗi mục: lúc (`formatDateTime`), người (`by`), `action_label`, `message`; danh sách `changes` thu gọn sẵn, mở ra theo từng mục.
3. Một ô đổi hiện bằng hàm thuần `describeHistoryChange(change)` (`utils/history-change-text.ts`):

   | Điều kiện | Hiện |
   |---|---|
   | `is_masked` và `mask_reason = 'no_permission'` | *Không đủ quyền xem* |
   | `is_masked` và `mask_reason = 'not_stored'` | *Không lưu giá trị (ghi trước 12/2026)* |
   | `is_masked` mà lý do lạ hoặc rỗng | *Không đủ quyền xem* (không bao giờ để ô trống) |
   | Giá trị `null` hay chuỗi rỗng, không che | *(trống)* |
   | `op` là thêm, xóa (có `snapshot_json`) | `op_label` kèm vài cặp *ô: giá trị* đầu của bản chụp |

   Tên bảng, tên ô đổi sang tiếng Việt qua bảng nhỏ `utils/history-field-labels.ts` cho các bảng của P1, P4, P5 (`tab_product`, `tab_bom`,
   `tab_bom_line`, `tab_product_supplier_code`); ô chưa có trong bảng thì hiện nguyên tên cột (không đoán). Số hiện bằng `formatDecimal`.
4. `truncated = true`: dòng *Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống*, kèm link `/system/audit-logs` khi người xem có `audit.read`.
5. 404 (bản ghi đã xóa hẳn): *Bản ghi không còn, không có lịch sử để xem.* Lỗi khác: câu lỗi chung kèm nút *Thử lại*.
6. Lượt *xem công thức* ghi tối đa 100 bản mỗi lượt (dòng cuối *và N bản khác*): giao diện hiện nguyên `message`, không hứa *mọi bản*.
7. Thay đổi không kèm dòng hành động (nhập Excel danh mục, script nạp gộp, việc nền) **không** có ở đây; câu chú thích nhỏ dưới tiêu đề nói rõ để người
   dùng không tưởng mất dữ liệu.

## 4. Tệp

| Tệp (dưới `modules/production/`) | Việc | Cỡ ước |
|---|---|---|
| `components/product-history-timeline.tsx` | Dòng thời gian dùng lại cho `object=product` và `object=bom`; nhận `object`, `id`, `collapsible?` | 150 |
| `components/product-history-change-list.tsx` | Danh sách ô đổi của một mục | 80 |
| `utils/history-change-text.ts` | `describeHistoryChange` | 60 |
| `utils/history-field-labels.ts` | Nhãn bảng, nhãn ô | 70 |
| `config/product-detail-tabs.tsx` | Tab `change-history` *Lịch sử thay đổi* | +6 |

Dùng `TimelineItem` (`shared/ui/timeline-item.tsx`) cho trục dọc; không sửa `shared/audit`.

## 5. Điều tự quyết riêng phase này

| Quyết | Lý do | Nếu đổi thì sửa gì |
|---|---|---|
| Bảng nhãn ô viết ở giao diện cho bốn bảng | Backend trả tên cột thô; màn tổng B15 của P9 cũng cần, khi đó nên để backend trả `field_label` | Backend thêm `field_label` thì xóa `history-field-labels.ts`, sửa `describeHistoryChange` |
| Không gộp với khối *Hoạt động* ở tab Thông tin | Xem quyết 8 ở plan.md | |

## 6. Việc cần làm

- [ ] `history-change-text.ts`, `history-field-labels.ts` kèm bài kiểm
- [ ] `product-history-timeline.tsx`, `product-history-change-list.tsx`
- [ ] Thêm tab; gắn khối lịch sử của bản vào `bom-detail-panel.tsx`
- [ ] Bài kiểm ở [phase 05](phase-05-kiem-thu.md)

## 7. Xong khi

Ca L1 đến L7 ở [phase 05](phase-05-kiem-thu.md) đạt; ba cổng xanh.

## 8. Rủi ro

| Rủi ro | Khả năng × Tác động | Giảm |
|---|---|---|
| Ô che hiện trống, người xem tưởng giá trị rỗng | Trung bình × Trung bình | Bảng ở mục 3, bài kiểm từng nhánh kể cả lý do lạ |
| Hai lịch sử (khối *Hoạt động* và tab mới) làm người dùng rối | Trung bình × Thấp | Câu chú thích; P9 ẩn khối cũ |
| `snapshot_json` lớn làm dòng quá dài | Thấp × Thấp | Chỉ hiện vài cặp đầu, mở ra mới hiện đủ |

## 9. Quay lui

Bỏ tab ở `product-detail-tabs.tsx` và khối ở `bom-detail-panel.tsx`.
