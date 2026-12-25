# HỢP ĐỒNG API: QUY ĐỔI ĐƠN VỊ ĐỢT 2

| | |
|---|---|
| Bản | 0.3 |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (Agent 3 máy chủ, Agent 2 giao diện) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 (Kho) |
| Thiết kế | [plan.md](plan.md) bản 0.4 mục 5.2 đến 5.5, 9, 10; [ra-doc-lap.md](ra-doc-lap.md) N2, N5, N6, N7, N14, N15, N16 |

Tên trường lấy theo đề xuất của giao diện (Agent 2, 23/12). Vắng mọi trường mới thì máy chủ chạy đúng như đợt 1.

## 1. Từ dùng trong tệp

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| Đơn vị ĐMH | Đơn vị của dòng đơn mua | Chai, Thùng, Kg |
| Đơn vị tồn | Đơn vị của mã trong kho | Chai, Gram |
| Đơn vị đếm | Đơn vị thủ kho đếm khi nhập theo quy cách (`entry_unit_id`) | Thùng, Kiện, Bao |
| Quy cách | 1 đơn vị đếm bằng bao nhiêu đơn vị tồn (`entry_factor`) | 1 Thùng = 24 Chai |
| Số vào kho | Số theo đơn vị tồn (`stock_qty` khi gửi lên, `qty` của dòng phiếu) | 238 Chai |
| Nhập thẳng | Không gửi `entry_unit_id`: gõ số theo đơn vị ĐMH như đợt 1 | 240 Chai |
| Nhập theo quy cách | Có `entry_unit_id` | 10 Thùng × 24 |
| Không quy cách | Nhập theo quy cách mà `entry_factor` là null: gõ tổng vào số vào kho | 3 Kiện, 2.150 Cái |
| Sửa tay | Số vào kho khác số kiện × quy cách vì thủ kho chỉnh (`qty_overridden`) | 240 thành 238 |

Lưu ở dòng phiếu kho, không thêm bảng, cột: `entry_unit_id`, `entry_qty`, `entry_factor` (**0 là không quy cách**, chỉ trong cơ sở
dữ liệu; API luôn trả và nhận `null`), `qty`. Dòng có sửa tay hay không không lưu riêng: so `qty` với `entry_qty × entry_factor`.

## 2. Ghi lần nhận

`POST /api/goods-receipt/purchase-orders/{po_id}/receipts`, quyền `goods_receipt.write`. Thêm vào `ReceiptIn`:

| Trường | Kiểu | Nghĩa |
|---|---|---|
| `entry_unit_id` | id đơn vị hoặc vắng | Có là nhập theo quy cách. Vắng là nhập thẳng |
| `entry_qty` | số > 0 | Số kiện theo đơn vị đếm. Bắt buộc khi có `entry_unit_id` |
| `entry_factor` | số > 0 hoặc null | Quy cách. Null là không quy cách |
| `stock_qty` | số > 0 hoặc vắng | Số vào kho. Máy chủ chỉ dùng khi `qty_overridden` là true |
| `qty_overridden` | bool, mặc định false | Thủ kho đã sửa số vào kho |
| `qty` | số > 0 | Giữ nguyên: số theo đơn vị ĐMH, cộng vào đơn. Giao diện tính sẵn, máy chủ tính lại và so |

### 2.1. Máy chủ tính

1. Số vào kho `S` = `stock_qty` nếu `qty_overridden`, không thì `entry_qty × entry_factor` (làm tròn 3 số lẻ).
2. Số cộng vào đơn, theo đơn vị ĐMH:

| Dòng ĐMH | Số cộng vào đơn | Ví dụ |
|---|---|---|
| Đơn vị ĐMH là đơn vị đếm | `entry_qty` | Đặt 20 Thùng, nhận 10 Thùng / 238 Chai: đơn 10 Thùng |
| Đơn vị ĐMH là đơn vị tồn | `S` | Đặt 480 Chai: đơn 238 Chai |
| Đơn vị ĐMH đổi được ra đơn vị tồn bằng hệ số chung | `S ÷ hệ số chung` | Đặt 500 Kg, nhận 20 Bao × 25.000 Gram: đơn 500 Kg |
| Khác cả ba | 400: *Đơn đặt theo Thùng: đếm theo Thùng, số vào kho sửa được* (N3) | Đặt Thùng, đếm theo Kiện |

`qty` gửi lên lệch số máy tính quá 0,0005 thì 400 *Số theo đơn vị ĐMH không khớp số kiện và số vào kho: tải lại trang rồi ghi lại*.

### 2.2. Kiểm

| Ca | Trả |
|---|---|
| `entry_unit_id` là đơn vị tồn | 400 *Đơn vị đếm trùng đơn vị tồn: nhập thẳng* |
| Đơn vị đếm đổi được ra đơn vị tồn bằng hệ số chung (Kg với Gram) | Máy tự đặt quy cách; `entry_factor` gửi khác hệ số chung thì 400 |
| `entry_factor` null mà không có `qty_overridden` và `stock_qty` | 400 *Không quy cách: gõ tổng số vào kho* |
| `qty_overridden` mà thiếu `stock_qty` | 422 |
| `stock_qty` có mà không có `entry_unit_id` | 422 (nhập thẳng không có số vào kho riêng) |
| Kho chưa bật sổ hoặc mã không quản tồn, có `entry_unit_id` (N14) | 400 *Kho chưa bật sổ kho: nhập thẳng số theo đơn vị ĐMH*. Giao diện ẩn nút *Nhập theo quy cách* theo `uses_stock_ledger` của kho |
| Gửi kiểu đợt 1: `entry_factor` mà không có `entry_unit_id`, đơn đặt khác đơn vị tồn | Như nhập theo quy cách với đơn vị đếm là đơn vị ĐMH, `entry_qty = qty`, không sửa tay |

### 2.3. Lô, seri (N15)

Có `entry_unit_id` thì `lots[].qty` và phần chưa lô tính theo **đơn vị tồn**; tổng các lô không vượt `S`. Mỗi dòng phiếu nhận
`entry_qty` theo tỷ lệ số vào kho của dòng, làm tròn 3 số lẻ; **dòng cuối lấy phần dư** để tổng đúng bằng `entry_qty`.
Ví dụ 10 Thùng / 238 chia lô 100 và 138: 4,202 và 5,798 Thùng. Nhập thẳng thì `lots[].qty` vẫn theo đơn vị ĐMH như đợt 1.

### 2.4. Hai ô in

Đơn vị đếm tên *Thùng*: máy điền `pack_qty = entry_qty`, `pack_size = entry_factor` (khi là số nguyên). Giao diện ẩn hai ô này
khỏi biểu mẫu. Đơn vị khác Thùng: để trống.

### 2.5. Trả về

Thêm vào kết quả: `stock_qty` (số vào kho), `stock_unit` (tên đơn vị tồn). Các khóa cũ giữ nguyên.

## 3. Sửa số nhận (N5)

`POST /api/goods-receipt/receipts/{doc_id}/correct`. Thêm vào `CorrectIn` cùng bộ trường mục 2: `entry_unit_id`, `entry_qty`,
`entry_factor`, `stock_qty`, `qty_overridden`; luật tính và kiểm như mục 2.1, 2.2.

| Gửi | Máy làm |
|---|---|
| Có `entry_unit_id` | Ghi lại theo quy cách bằng đúng bộ số gửi lên |
| `entry_unit_id: null` (gửi hẳn null) | Bỏ quy cách, ghi lại theo kiểu nhập thẳng bằng `qty` |
| Không gửi `entry_unit_id`, phiếu cũ nhập thẳng | Như đợt 1 |
| Không gửi `entry_unit_id`, phiếu cũ đếm theo đúng đơn vị ĐMH (hộp bản cũ) | Giữ đơn vị đếm và quy cách cũ: `entry_qty = qty`, số vào kho theo **tỷ lệ thật** của phiếu cũ (238 / 10 × 9 = 214,2) |
| Không gửi `entry_unit_id`, phiếu cũ đếm theo đơn vị khác đơn vị ĐMH | Như đợt 1: ghi lại kiểu nhập thẳng (phiếu cũ 3 Kiện × 100 của đơn 300 Cái là lỗi trước đợt 1, không mang theo) |

Phiếu nhiều lô theo quy cách: **luôn** gửi đủ bộ quy cách (`entry_unit_id`, `entry_qty` sửa được, `entry_factor`, `stock_qty` bằng tổng các lô), `lots[].qty` theo đơn vị tồn, dòng không gửi giữ nguyên; `entry_qty` của từng dòng chia như mục 2.3. Không gửi `entry_unit_id` thì 400 *... tải lại trang rồi sửa lại*, kể cả đơn đặt theo Thùng, Bao (biên bản rà lượt 2 N2-1: số Thùng từng lô nhân tỷ lệ ra số lẻ ở đơn và kho).

## 4. Dòng phiếu kho lập tay

`POST /api/stock/docs`, `PATCH /api/stock/docs/{id}`: thêm vào mỗi dòng `StockDocLineIn`:

| Trường | Kiểu | Nghĩa |
|---|---|---|
| `qty_overridden` | bool, mặc định false | Giữ `qty` gửi lên làm số vào kho |
| `entry_factor` | số > 0 hoặc **null** | Null là không quy cách (mặc định vẫn 1 như cũ) |

Luật tính `qty` khi dòng có `entry_unit_id` và `entry_qty` (N2):

1. `qty_overridden` true: giữ `qty` gửi lên.
2. Không cờ, dòng đã lưu (`id`) mà đơn vị đếm, `entry_qty`, `entry_factor` đều không đổi so với bản đang lưu: **giữ `qty` đang lưu**.
   Giao diện bản cũ mở phiếu 238 bấm Lưu không bị về 240.
3. Còn lại: `qty = entry_qty × entry_factor`. Đổi 10 thành 12 Thùng sau khi sửa tay thì ra 288.
4. `entry_factor` null mà không có cờ: 400 *Dòng N: không quy cách thì gõ số vào kho*.

Tiền (N7): có `entry_unit_cost` thì `amount = entry_qty × entry_unit_cost`, **`unit_cost = amount ÷ qty`** (làm tròn 4 số lẻ). Ví dụ
10 Thùng × 240.000 = 2.400.000, 238 Chai: đơn giá 10.084,0336. Giá lấy từ ĐMH ở phiếu nhập mua cũng theo luật này.

Hai ô `pack_qty`, `pack_size`: như mục 2.4, máy điền và bỏ qua số gửi lên khi đơn vị đếm là Thùng.

Sao chép phiếu (N16): giữ nguyên `qty`, `entry_qty`, `entry_factor` của dòng gốc.

## 5. Xác nhận phiếu, ô Thực xuất (N6)

`POST /api/stock/docs/{id}/confirm`, `lines[]`. Dòng **sửa tay** (`qty_overridden` của dòng là true) hoặc không quy cách phải gửi
`qty` theo đơn vị tồn; gửi `entry_qty` thì 400 *Dòng N: số vào kho đã sửa tay, gửi Thực xuất theo đơn vị tồn*. `qty` không lớn hơn số
vào kho trên phiếu. Dòng khác giữ luật cũ.

## 6. Danh sách quy cách

`GET /api/stock/pack-factors?product_id=&unit_id=`. Quyền: một trong `goods_receipt.read`, `stock_doc.read`. Không đòi `unit.read`.

| Tham số | |
|---|---|
| `product_id` | Bắt buộc |
| `unit_id` | Đơn vị đếm đang chọn. Vắng thì `items` rỗng, chỉ trả danh sách đơn vị |
| `po_item_id` | Tùy chọn, thêm 25/12/2026. Hộp Ghi lần nhận gửi dòng ĐMH để máy lọc theo nhà cung cấp của đơn. Dòng không có, hoặc đơn ngoài phạm vi xem (màn thủ kho, hoặc `purchase_order.read`): trả như đơn không có nhà cung cấp (không nhóm `product`), không 404 (biên bản rà R5-2). Phiếu kho lập tay không gửi |

Trả về:

```json
{
  "stock_unit": {"id": 3, "name": "Chai", "category": 1},
  "units": [{"id": 9, "name": "Thùng", "category": 6, "auto_factor": null},
            {"id": 4, "name": "Kg", "category": 2, "auto_factor": 1000}],
  "items": [{"factor": 24, "source": "product", "used_count": 3},
            {"factor": 40, "source": "other", "used_count": 12},
            {"factor": 20, "source": "preset", "used_count": 0}],
  "selected_factor": 24
}
```

- `units`: mọi đơn vị đang dùng, trừ đơn vị tồn của mã; xếp đóng gói (`category` 6) trước. `auto_factor`: hệ số chung ra đơn vị
  tồn (Kg ra Gram); có số thì giao diện không hiện ô *Quy cách*.
- `items` xếp theo mục 5.3 của plan, mỗi số một lần:
  1. `product`: quy cách đã dùng cho chính mã này với đơn vị đếm này, gần nhất trước;
  2. `other`: mã khác cùng đơn vị tồn, dùng nhiều trước;
  3. `preset`: đơn vị đếm tên Thùng và đơn vị tồn thuộc nhóm đếm (Chai, Cái): 20, 30, 40, 50, 100.
- Có `po_item_id` thì nhóm `product` chỉ còn quy cách của **nhà cung cấp trên đơn**. Quy cách mã này đã dùng với nhà khác thành nhóm
  `supplier_other`, đứng sau `product`, kèm `supplier_name` (null khi người xem không có `supplier.read`). Hai nhà cùng một số thì số đó là `product`.
  Nhóm `product` này chỉ tính phiếu **nhập mua** (nguồn ĐMH hoặc loại Nhập mua); phiếu nhập khác của chính nhà đó (hàng trả về, nhập trả) vào
  `supplier_other`, không chọn sẵn (biên bản rà R5-1).
- Chỉ tính phiếu **đã xác nhận**, không tính phiếu hủy, phiếu máy tự sinh và dòng không quy cách. Tối đa 50 số.
- `selected_factor`: số đầu của nhóm `product`, không có thì null.

Hệ số gợi ý của hộp Ghi lần nhận (`unit_plan.suggested_factor`), phiếu máy tự sinh và *ĐMH đang về* chỉ tính **phiếu nhập** đã xác nhận (biên bản rà lượt 2 V2-1), từ 25/12/2026 thêm điều kiện **cùng nhà cung cấp** của đơn và chỉ phiếu **nhập mua** (R5-1); danh sách `items` ở trên lấy mọi loại phiếu vì người dùng còn chọn lại.

## 7. Đọc lại để hiện thiếu, thừa (mục 10 plan)

Câu thiếu, thừa máy tính từ số đang lưu, không lưu riêng, không ghi vào ghi chú.

### 7.1. Dòng phiếu kho

Chi tiết phiếu (`GET /api/stock/docs/{id}`), mỗi dòng thêm:

| Khóa | Ví dụ |
|---|---|
| `entry_factor` | 24; **null** khi không quy cách |
| `qty_overridden` | true |
| `pack_expected_qty` | 240 (`entry_qty × entry_factor`; null khi không có quy cách) |
| `pack_diff_qty` | -2 (`qty − pack_expected_qty`; null như trên) |
| `pack_diff_text` | *Thiếu 2 Chai so với 10 Thùng × 24*; *Thừa 3 Chai ...*; rỗng khi khớp hoặc không có quy cách |

### 7.2. Lần nhận của lần giao

Ở màn Nhận hàng (`GET /api/goods-receipt/purchase-orders/{po_id}`, `deliveries[].receipts[]`) và màn đơn mua (`stock_sync` của
lần giao), mỗi lần nhận thêm: `entry_unit_name`, `entry_qty`, `entry_factor`, `stock_unit`, `pack_expected_qty`, `pack_diff_qty`,
`pack_diff_text`. `stock_qty` có sẵn là số vào kho theo đơn vị tồn. Lần nhận nhiều lô cộng các dòng; mỗi `lots[]` thêm `stock_qty` là số vào kho của lô theo đơn vị tồn (200 Cái), `lots[].qty` giữ nghĩa cũ theo đơn vị ĐMH.

Mỗi lần giao thêm:

| Khóa | Ví dụ |
|---|---|
| `stock_unit` | Chai |
| `stock_unit_qty` | 238: số kho thực nhập theo đơn vị tồn, chỉ phiếu đã xác nhận |
| `pack_diff_qty` | -2 |
| `pack_diff_text` | *Kho thực nhập 238 Chai, thiếu 2*; rỗng khi không có lần nhận theo quy cách lệch |

Khóa `stock_qty` cũ của lần giao giữ nghĩa cũ (số kho theo đơn vị ĐMH).

### 7.3. Bản in phiếu nhập

`PrintLineOut` thêm `entry_qty`, `entry_unit_name`. Cột `pack_qty` in số thùng (máy điền theo mục 2.4), cột `qty` in số vào kho. Ô
`note` in thêm câu `pack_diff_text` sau ghi chú của thủ kho, ngăn bằng dấu chấm phẩy.

## 8. Chưa làm ở đợt này

- Đơn đặt Thùng mà đếm theo Chai: bỏ (N3).
- Hỏi đơn vị tồn ngay ở hộp nhận cho mã chưa có đơn vị (N8, phần sau).

## 9. Lịch sử bản

| Bản | Ngày | Đổi |
|---|---|---|
| 0.1 | 23/12/2026 | Bản đầu |
| 0.2 | 23/12/2026 | Mục 3: hộp bản cũ chỉ giữ quy cách khi phiếu cũ đếm theo đúng đơn vị ĐMH; phiếu cũ đếm theo đơn vị khác ghi lại kiểu nhập thẳng như đợt 1 |
| 0.3 | 23/12/2026 | Theo biên bản rà lượt 2: mục 3 phiếu nhiều lô luôn sửa theo đơn vị tồn (N2-1); mục 6 hệ số tự sinh, gợi ý, đang về chỉ lấy phiếu nhập (V2-1); mục 7.2 thêm `lots[].stock_qty` |
