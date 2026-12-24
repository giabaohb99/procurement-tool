# Rà giao diện quét seri tìm tồn (Agent 4)

| Mục | Nội dung |
|---|---|
| Ngày | 23/12/2026 |
| Người rà | Agent 4 |
| Đối tượng | Giao diện ea2339d3d (Agent 2), HDSD 140992d01, gộp erp-v2 b99b1dfe0 |
| So với | [plan.md](plan.md) bản 0.4 mục 2, 4, 5 |
| Kết quả | **Đạt.** G1 (phía máy chủ) đã sửa ở 522e37324, kiểm lại trên dev đạt (mục 6). N1-N4 để đợt sau. |

## 1. Cổng kiểm

- vitest `src/modules/inventory`: 1319/1319 đạt (95 tệp).
- typecheck sạch; eslint 11 tệp đổi sạch.

## 2. Đi thử trên dev (b99b1dfe0, 2.35.0, màn 1024)

| # | Bước | Kết quả |
|---|---|---|
| 1 | Tồn kho, gõ *DEMO-IT004* | Mở `/inventory/items/HH00005?brand_id=1&serial=DEMO-IT004`. Đạt |
| 2 | S2 Kho tổng | *7 / 247*, dòng nhỏ *3 đã ra*. Đạt |
| 3 | S3 bảng Số lượng ở | Kho Lab Dego 7, *DEMO-IT004 → DEMO-IT010*; Kho Dr. Xanh 240 *0 (chưa ghi)*. Đạt |
| 4 | S4 khối Số seri của mã này | 7 seri, DEMO-IT004 đứng đầu có viền. Đạt |
| 5 | Lọc phiếu theo seri | Ô lọc điền sẵn DEMO-IT004, chỉ còn PN00069, Tồn sau 250, ẩn dòng Tồn đầu kỳ. Đạt |
| 6 | Bấm x ở ô seri đầu trang | Bỏ `serial`, giữ `brand_id=1`. Đạt |
| 7 | Quay lại bảng tìm | Không tự mở lần nữa. Đạt |
| 8 | Gõ *DEMO-IT001* (đã ra) | Mở `HH00005?brand_id=1&serial=DEMO-IT001`; bảng phiếu còn PN00069 (IT001 → IT010, 250) và PX00070 (IT001 → IT003, 247). Đạt |
| 9 | S4 với seri đã ra | Dòng ghim **không phải** DEMO-IT001, dòng đầu là DEMO-IT004 không viền. **Lỗi G1** |

## 3. Lỗi

### G1 (nên sửa trước prod): lọc thương hiệu bỏ sót seri đã ra

- Chỗ: `backend/app/modules/stock/serial_lookup.py` dòng 59-61, `list_serials` lọc `StockSerial.brand_id`.
- Gốc: seri ra khỏi kho thì sổ seri xóa trống chỗ đứng gồm cả `brand_id`. `matched_items` và `out_count` đã biết điều này
  (lấy thương hiệu của dòng phiếu gần nhất), riêng `list_serials` thì chưa.
- Dấu hiệu trên dev: `GET /api/stock/serials?q=DEMO-IT001&product_id=7308&brand_id=1&page_size=20` trả 0 dòng.
- Hệ quả:
  1. Ghim seri đã ra ở S4 không bao giờ chạy khi đường dẫn có `brand_id`, mà quét seri thì luôn có `brand_id`. Bài HDSD
     mục 12 ghi *Seri ở ô đầu trang đứng đầu bảng, có viền*: sai với seri đã ra.
  2. S4 chọn một thương hiệu, trạng thái *Trong kho và đã ra* chỉ ra seri trong kho (Tổng 7), trong khi S2 ghi *3 đã ra*.
  3. Chọn *Chưa có thương hiệu* (`brand_id=0`) thì kéo vào mọi seri đã ra của mã, sai thương hiệu.
- Cách sửa đề xuất (Agent 5): khi lọc thương hiệu, seri trạng thái OUT so theo `StockDocLine.brand_id` của
  `last_doc_line_id` (join ngoài như `out_count`); seri khác giữ `StockSerial.brand_id`. Thêm bài kiểm ba ca trên.
  Giao diện không cần đổi.

## 4. Điểm nhỏ (không chặn)

- N1: Dòng đếm dưới bảng phiếu vẫn ghi *… trong {total} dòng của kỳ* và ô chọn kỳ vẫn hiện khi đang lọc seri, trong khi
  lọc seri bỏ qua kỳ (`pages/stock-item-page.tsx` dòng 984). Nên đổi chữ thành *… phiếu có seri này* và làm mờ ô kỳ.
- N2: Ô Thương hiệu lấy nhãn qua `useProductBrands` cần `product.read`; người chỉ có `stock.read` thấy *Thương hiệu N*.
  Có thể lấy nhãn từ `brand_name` trên dòng tồn.
- N3: Màn Tồn kho đang xem một kho mà quét seri thì mở chi tiết không mang `site_id` (về Kho tổng). Chấp nhận được vì
  plan 0.4 không ghi; ghi lại để quyết.
- N4: Tử số S2 đếm cả seri ở ngăn hỏng / giữ lại còn `on_hand` không đếm (đã nêu ở [ra-ma-may-chu.md](ra-ma-may-chu.md)),
  vẫn còn: có thể ra kiểu *6 / 5*.
- Lệch có chủ ý: S4 không có ô kho riêng, dùng ô *Đang xem tại* của trang. Chấp nhận (A1 đã đồng ý), HDSD mô tả đúng.

## 5. HDSD 140992d01

- Bài Xem tồn mục 11 *Tìm theo số seri*, bài Chi tiết một mã mục 12 *Mã có số seri*, bài Số seri mục 19 hai lối tra:
  khớp màn trên dev, trừ câu ghim có viền ở G1. Sửa G1 xong thì câu đó đúng, không cần sửa bài.
- Chưa có ảnh (bài tự ghi).

## 6. Kiểm lại G1 trên dev 522e37324 (23/12)

| Ca | Kết quả |
|---|---|
| `HH00005?brand_id=1&serial=DEMO-IT001`: dòng ghim ở S4 | API trả DEMO-IT001 (Đã ra khỏi kho, PX00070); dòng đứng đầu, có viền. Đạt |
| S4 thương hiệu ICARE, trạng thái *Trong kho và đã ra* | *Tổng 10 seri*, DEMO-IT001 → DEMO-IT010. Đạt |
| `HH00005?brand_id=0` (*Chưa có thương hiệu*) | Không kéo seri đã ra vào: *Chưa có seri nào trong phạm vi đang xem.* Đạt |

G1 đóng. Câu *Seri ở ô đầu trang đứng đầu bảng, có viền* ở HDSD mục 12 nay đúng.

## 7. Rà bản vá 61d3f3f9c (Agent 2) trên dev 71e8beee4 (24/12)

Bản vá hai lỗi Agent 2 tự soát: dải seri ngắt giữa số ở cột hẹp; xóa ô tìm rồi quét lại đúng seri cũ thì không tự mở.

- Mã: `SerialRangesView` (`stock-item-serial-parts.tsx`) bọc mỗi số seri trong khối `whitespace-nowrap`, chỉ xuống dòng
  quanh mũi tên và dấu phẩy; chữ ghép ra giống hệt `serialRangesText` (cùng dấu `, `, cùng câu *và N seri khác*).
  `useOpenSerialMatch` quên chuỗi cũ khi ô trống. Nút dải seri ở bảng phiếu giữ `aria-label` bằng chữ dải.
- Cổng: vitest `src/modules/inventory` 1320/1320 (95 tệp, thêm 1 bài quét lại); typecheck sạch; eslint 4 tệp đổi sạch.

| Bước trên dev, màn 1024 | Kết quả |
|---|---|
| Quét *DEMO-IT004* ở Tồn kho | Mở `HH00005?brand_id=1&serial=DEMO-IT004`. Đạt |
| Cột Có seri, bảng Phiếu kho | *DEMO-IT004*, *DEMO-IT010*, *DEMO-IT001* mỗi số nằm trọn một dòng. Đạt |
| Quay lại bảng | Không tự mở lại. Đạt |
| Xóa ô, quét lại *DEMO-IT004* | Mở lại chi tiết mã. Đạt (trước bản vá: không mở) |
| Bấm dải *DEMO-IT001 → DEMO-IT010* ở PN00069 | Hộp *Số seri trên phiếu PN00069*, 10 seri. Đạt |

Kết quả: **Đạt**, không có lỗi mới.
