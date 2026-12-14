# Rà mã: khóa dòng tồn kho con (N5 phần B) và đổi mã đặt thương hiệu (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

- Commit rà: `263b8bc7e` (frontend-v2, phân hệ Kho, Agent 5)
- Đối chiếu: `backend/app/modules/stock/model.py` (`uq_tab_stock_balance_key`), `backend/app/modules/stock/stock_matrix.py`
  (`_sub_stock`, `_balance_key`), `doc/erp/kho/tai-lieu-ky-thuat/api.md` mục 2 (hợp đồng `qc-done`), bản rà
  `ra-ma-phan-b-vong-2.md` mục N4 / N5

## Kết luận: ĐƯỢC NHẬN

Khóa dòng của bảng tồn kho con nay khớp đủ khóa dòng tồn của máy chủ; hai dòng khác công ty hay khác chủ hàng không còn trùng khóa.
Không có lỗi chặn. Còn một việc phải làm trước khi bật cờ `qcDone` (N1 dưới đây): thân gửi của *Kiểm xong* vẫn không phân biệt
công ty / chủ hàng / lô, lệch hợp đồng `qc-done` đã ghi ở `api.md`.

## 1. Khóa dòng so với máy chủ

Khóa duy nhất của `tab_stock_balance`: `company_id, warehouse_id, product_id, brand_key, condition, lot_key, owner_type, owner_id`
(`brand_key` = `COALESCE(brand_id, 0)`, `lot_key` = `COALESCE(lot_id, 0)`).

`getSubStockRowId` (`frontend-v2/src/modules/inventory/utils/sub-stock-row.ts`) ghép:
`product_id, brand_id ?? 0, condition, company_id ?? 0, lot_id ?? lot_code, owner_type, owner_id ?? 0`.

| Trường máy chủ | Ở khóa giao diện | Nhận xét |
|---|---|---|
| `company_id` | có | Máy chủ luôn gửi số (cột không null); công ty id 0 trên prod và `null` cùng ra `0` nhưng `null` không xảy ra |
| `warehouse_id` | không | Đúng: bảng chỉ một kho con (`sub_id`), mọi dòng cùng kho |
| `product_id` | có | |
| `brand_key` | `brand_id ?? 0` | Cùng luật COALESCE của máy chủ |
| `condition` | có | |
| `lot_key` | `lot_id ?? lot_code` | Máy chủ luôn gửi `lot_id`; `null` thì `lot_code` là chuỗi rỗng (máy chủ `lots.get(None, "")`), không trùng với id số nào |
| `owner_type`, `owner_id` | có | |

Không thiếu, không thừa trường. Máy chủ lọc `qty != 0` trên bảng có khóa duy nhất nên mỗi khóa giao diện đúng một dòng.

Giá trị null / 0: không có cặp hai dòng thật khác nhau mà ra cùng khóa. Ca *`lot_id` null và `lot_code` rỗng* ra đoạn rỗng giữa
hai dấu gạch, khác mọi lô có id.

## 2. Mọi chỗ dùng khóa cũ

Grep `frontend-v2/src/modules/inventory`, `src/modules/production`: khóa cũ chỉ còn ở hai chỗ đã đổi (`site-stock-panel.tsx`
bảng kho con, `qc-done-dialog.tsx`). Bảng mã gộp của kho vật lý (`site-stock-panel.tsx` dòng 681, `product_id-brand_id`) là
`SiteMatrixRow` gộp theo mã + thương hiệu, đúng cấp gộp, không thuộc N5. Hộp *Chuyển giữa kho con* chọn dòng theo `balance.id`
(`internal-move-dialog.tsx` dòng 112..137), đúng dòng.

## 3. Lỗi chặn

Không có.

## 4. Lỗi nhỏ

| Mã | Lỗi | Chỗ | Đề nghị |
|---|---|---|---|
| N1 | *Kiểm xong* dùng khóa mới CHỈ làm `key` React để làm mới ô số khi đổi dòng; dòng bấm đúng (bài kiểm thấy số 40 của dòng thứ hai). Nhưng thân gửi `QcDonePayload` vẫn là `{product_id, brand_id, lot_code, owner_type, passed_qty, failed_qty}`: thiếu `company_id`, `owner_id`, `lot_id`, không có mảng `lines`. Hợp đồng `qc-done` ở `api.md` (ghi 14/12) đòi `lines[{company_id, product_id, brand_id?, lot_id?, owner_type, owner_id, passed_qty, failed_qty}]`. Bấm dòng công ty 2 thì thân gửi giống hệt dòng công ty 1: máy chủ làm theo hợp đồng sẽ trả 422, máy chủ đoán dòng thì có thể chuyển nhầm dòng. Hiện cờ `qcDone` tắt và đường chưa có nên chưa gửi gì | `types/warehouse-site.ts` dòng 253..266, `qc-done-dialog.tsx` `handleSubmit` | Đổi thân gửi theo hợp đồng (`lines` một phần tử, lấy `company_id`, `lot_id`, `owner_type`, `owner_id` từ dòng), sửa chú thích *CHƯA có trong hợp đồng ... bốn khóa* đã cũ; thêm bài kiểm khẳng định thân gửi của dòng thứ hai mang `company_id: 2`. Phải xong trước khi bật cờ `qcDone` |
| N2 | Bài kiểm màn chi tiết (`warehouse-site-detail-page.test.tsx`, ca N5) nhiều khả năng vẫn đạt với khóa cũ: bảng nhận khóa trùng chỉ cảnh báo React, nút vẫn trao đúng `row` đã bấm. Bài thật sự canh lỗi là `sub-stock-row.test.ts` (bốn khóa khác nhau). Không sai, chỉ là bài màn không chứng minh được điều tên bài nói | `warehouse-site-detail-page.test.tsx` | Khi làm N1, cho bài này khẳng định thân gửi (xem N1) thì mới canh đúng |
| N3 | Kiểu lệch nhẹ: `owner_id: number` bắt buộc nhưng hàm vẫn `?? 0`; `lot_id?` tùy chọn trong khi máy chủ luôn gửi. Fixture `PENDING_ROW` không có `lot_id` nên bài đi nhánh `lot_code` | `types/warehouse-site.ts`, `warehouse-site-fixture.ts` | Thống nhất: `lot_id: number \| null` bắt buộc, fixture thêm `lot_id`; giữ `?? 0` hay bỏ tùy ý |
| N4 | Nhánh dự phòng `lot_code` ghép bằng dấu gạch: mã lô có gạch về lý thuyết làm lệch ranh giới đoạn. Thực tế máy chủ luôn gửi `lot_id` nên nhánh này chỉ ra chuỗi rỗng | `sub-stock-row.ts` | Không cần sửa; nếu muốn chắc thì dùng `JSON.stringify` của mảng |
| N5 | Cột *Chủ hàng* (đề nghị ở N4 vòng 2) chưa làm, đã ghi rõ lý do chờ máy chủ gửi `owner_name` ở phase-01 và nhật ký task | | Để lượt sau như đã ghi |

## 5. Đổi mã ở phiếu xuất về `product.brand_id ?? null`

Hành vi mới (`stock-doc-line-fields.tsx` dòng 249..254), mọi loại phiếu:

- Chọn mã có thương hiệu: thương hiệu dòng = thương hiệu của mã, ghi đè thương hiệu đang có trên dòng (kể cả thương hiệu người lập
  đã chọn tay trước đó).
- Chọn mã chưa có thương hiệu: thương hiệu dòng về trống. Thương hiệu người lập đã chọn tay trên dòng bị xóa. Trước commit này,
  phiếu không phải phiếu nhập giữ lại thương hiệu cũ của dòng.
- Chỉ xảy ra lúc đổi mã; đổi ô khác không đụng thương hiệu. Người lập chọn lại thương hiệu được ngay sau khi chọn mã.

Hệ quả cần biết: máy chủ chỉ tự điền thương hiệu (luật L3, mã chưa có thì DEGO) cho dòng NHẬP (`doc_service.py` dòng 159..170).
Phiếu xuất / chuyển của mã chưa có thương hiệu để trống thì máy chủ tìm dòng tồn `brand_key = 0`; hàng nhập theo L3 lại nằm ở
dòng DEGO, nên người lập phải tự chọn DEGO, không thì máy chủ báo thiếu tồn. Đây là hành vi theo A1 chốt (không giữ thương hiệu
của mã cũ, vì thương hiệu mã cũ vốn sai với mã mới), không phải lỗi; ghi lại để chủ dự án biết khi có phản ánh *phiếu xuất báo
thiếu tồn dù kho còn hàng*. Bài kiểm `stock-doc-line-fields.test.tsx` đã đổi kỳ vọng theo hành vi mới.

## 6. Bài kiểm mới

- `sub-stock-row.test.ts`: bốn dòng khác công ty / khác chủ hàng ra bốn khóa, cùng dữ liệu ra cùng khóa. Kiểm thật.
- `warehouse-site-detail-page.test.tsx` ca N5: bốn nút *Kiểm xong*, bấm nút hai thấy số 40. Xem N2.
- `stock-doc-form.test.ts`: dòng đếm `qty` / `book_qty` null đọc không vỡ, `hidesBookQty` đúng, chênh lệch null. Kiểm thật ca máy chủ
  lượt 4.
- `stock-doc-line-fields.test.tsx`: đổi mã ở phiếu xuất về `null`.

## 7. Quy ước

Tên hàm tiếng Anh, động từ (`getSubStockRowId`); chú thích, chuỗi tiếng Việt; không emoji, không ký tự ngoặc kép góc trong diff.
Dòng trống thừa ở `site-stock-panel.tsx` đã bỏ.

## 8. Cổng kiểm (cây chung, HEAD `39fde6f9f`; các tệp commit sửa không đổi sau `263b8bc7e`, trừ `site-stock-panel.tsx` có 4 dòng của việc khác)

| Lệnh | Kết quả |
|---|---|
| `docker compose exec -T erp npm run typecheck` | mã thoát 0 |
| `docker compose exec -T erp npm run lint` | mã thoát 0; 0 lỗi, 30 cảnh báo, không cảnh báo nào ở tệp commit sửa |
| `docker compose exec -T erp npx vitest run src/modules/inventory src/modules/production` | mã thoát 0; 86 tệp, 841 bài đạt |

Không để lại `tsconfig.tsbuildinfo`.
