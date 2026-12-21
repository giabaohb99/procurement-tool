# Hợp đồng API cụm seri

| Bản | Ngày | Người | Ghi chú | CR |
|---|---|---|---|---|
| 1.0 | 21/12/2026 | NSU209 (Agent 2 đề xuất, Agent 5 chỉnh và gật) | Chốt để làm song song: Agent 5 máy chủ (plan bước 6–9) và trang in (bước 11), Agent 2 giao diện (bước 10) | bao-CR-810 |

Theo [thiết kế 08](../../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) mục 3.6, 6, 7 và [plan](plan.md). Seri chỉ **cảnh báo**,
không chặn, không bắt khớp số lượng.

## 1. Dòng phiếu kho

- Vào (`StockDocCreate` / `Update`), mỗi dòng: `serial_nos: string[]`, tùy chọn.
- Chuẩn hóa như số lô: cắt khoảng trắng hai đầu, giữ hoa thường như gõ, so trùng không phân biệt hoa thường.
- Trùng trong cùng một dòng: máy chủ giữ lần đầu, bỏ lặp (khóa duy nhất dòng + seri). Trùng giữa các dòng: luật 41.
- Quá 5.000 số một dòng hoặc một số dài quá 80 ký tự: 422, câu báo có số dòng.
- Dòng kiểm kê (`is_count_line`): chưa ghi seri. Giao diện ẩn ô; máy chủ trả 400 nếu vẫn gửi.
- Ra: dòng trong chi tiết phiếu (nháp và đã xác nhận) trả `serial_nos: string[]` theo thứ tự đã lưu. Danh sách phiếu không trả.
- Luật 41, 42 đi qua danh sách `issues` sẵn có của xem trước / xác nhận, mức cảnh báo, `rule` = 41 hoặc 42.

## 2. Nhận hàng theo ĐMH

- Vào (`ReceiptIn`): `serial_nos: string[]` ở cấp lần nhận (phần không lô) và `lots[].serial_nos: string[]`.
- Ra (`receiving_serializer`): mỗi lần nhận trả `serial_nos` của phần không lô; mỗi phần tử `lots[]` trả `serial_nos`.
- *Sửa số nhận*: máy chủ tự chép seri sang lần ghi mới, hộp sửa không gửi seri.

## 3. `POST /api/stock/serials/parse`

Quyền `stock_doc.read` **hoặc** `goods_receipt.write`.

- Vào: `{product_id?: number, text?: string (≤ 200 KB), range_from?: string, range_to?: string}`.
- `text` tách theo xuống dòng, dấu phẩy, chấm phẩy, tab, khoảng trắng. Mẩu dạng `SN-24001..SN-24005` cũng sinh dải (dùng chung
  hàm với cột seri của nạp tồn đầu kỳ). Dải sinh tối đa 5.000 số, giữ phần chữ và số chữ số.
- Ra: `{serial_nos: string[], items: [{serial_no, duplicate: bool, location: string | null, status: number | null}], errors: string[]}`.
  - `duplicate`: trùng trong danh sách vừa gửi.
  - `location`: tên kho / ngăn khi seri đang *Trong kho*; chỉ điền khi có `product_id` và người gọi có `stock.read` phủ pháp nhân
    của seri, còn lại null.
  - `status`: trạng thái trong sổ seri, null = chưa có trong sổ seri.
  - `errors` không chặn: `serial_nos` vẫn trả phần hợp lệ; mẩu dài quá 80 ký tự bị bỏ và ghi vào `errors`.
- Giao diện gọi khi dán, khi bấm sinh dải, khi đóng hộp quét (gửi các số đã quét, mỗi số một dòng).

## 4. `GET /api/stock/serials`

Quyền `stock.read`, phạm vi theo `company_id` của seri.

- Lọc: `q` (đúng số hoặc đầu chuỗi), `product_id`, `warehouse_id`, `brand_id`, `condition`, `lot_id`, `owner_type`, `owner_id`,
  `status`, `page`, `page_size` (trần 200). Xếp `serial_no` tăng dần.
- Ra: `{items, total}`, mỗi dòng: `id, serial_no, product_id, product_code, product_name, lot_id, lot_no, status, status_label,
  company_id, warehouse_id, warehouse_name, site_name, last_doc_id, last_doc_code, last_doc_date, last_partner_name`.
- Hộp chọn seri khi xuất, chuyển gửi `status=1` cùng đủ khóa dòng tồn. Thiếu `stock.read` thì hộp chỉ cho gõ tay.

## 5. `GET /api/stock/serials/{id}/history`

Cùng quyền mục 4. Ngoài phạm vi và không tồn tại trả cùng một 404.

- Ra: `{serial: <dòng như mục 4>, items: [{doc_id, doc_code, doc_type, doc_date, line_id, from_warehouse_name, to_warehouse_name,
  partner_name, created_by_name, is_reversal: bool, cancelled: bool}]}`, mới nhất trước, chỉ phiếu đã xác nhận.
  - `is_reversal`: mục này là phiếu hủy (phiếu đảo chép dòng nối nên có mục riêng).
  - `cancelled`: phiếu gốc này đã bị hủy.

## 6. Enum và màn

- `StockSerialStatus`: 1 Trong kho · 2 Đã ra khỏi kho · 3 Chưa nhập; sinh sang TS bằng `gen_status_ts`.
- Màn tra *Số seri*: route `/inventory/serials`, quyền `stock.read` (Agent 2 khai route, menu).

## 7. Thứ tự đẩy của máy chủ

| Cụm | Nội dung |
|---|---|
| 6–7 | Bảng, enum, lưu nháp `serial_nos` (phiếu và `ReceiptIn`), đường `parse` |
| 8 | Xác nhận, hủy, luật 41, 42 |
| 9 | `/serials`, `history`, nạp tồn đầu kỳ |

Giao diện làm trước theo hợp đồng này với dữ liệu giả trong bài kiểm; mỗi cụm máy chủ đẩy xong thì nối thật.
