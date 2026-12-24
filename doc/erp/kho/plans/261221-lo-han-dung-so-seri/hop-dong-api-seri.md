# Hợp đồng API cụm seri

| Bản | Ngày | Người | Ghi chú | CR |
|---|---|---|---|---|
| 1.0 | 21/12/2026 | NSU209 (Agent 2 đề xuất, Agent 5 chỉnh và gật) | Chốt để làm song song: Agent 5 máy chủ (plan bước 6–9) và trang in (bước 11), Agent 2 giao diện (bước 10) | bao-CR-810 |
| 1.1 | 22/12/2026 | NSU209 (Agent 5) | Máy chủ cụm 6–7 đã làm: mục 8.5 ghi phần đã có, cách hiểu các điểm chốt và phần để cụm 8, 9 | bao-CR-810 |
| 1.2 | 22/12/2026 | NSU209 (Agent 5) | Máy chủ cụm 8 đã làm: mục 8.6. Tạo, sửa phiếu trả thêm `save_warnings` | bao-CR-810 |
| 1.3 | 22/12/2026 | NSU209 (Agent 5) | Máy chủ cụm 9 đã làm: mục 8.7. Phần máy chủ của seri cơ bản đã đủ | bao-CR-810 |
| 1.4 | 22/12/2026 | NSU209 (Agent 5) | Sửa theo biên bản rà mục 16, 17: chia lô theo seri (mục 8.6), cách tách chữ dán (mục 3), cảnh báo khi hủy lần nhận và thực xuất ít hơn số seri (mục 8.8) | bao-CR-810 |
| 1.5 | 22/12/2026 | NSU209 (Agent 5, A1 chốt) | P1: không số seri nào có trong sổ thì máy chia lô theo hạn, không để trống lô nữa (mục 8.3, 8.6) | bao-CR-810 |
| 1.6 | 22/12/2026 | NSU209 (Agent 4 rà, A1 chốt) | P1, V1: lô của seri đã hết hàng ở ngăn thì phần đó chia theo hạn, luật 42 nhắc khác lô, không chặn (mục 8.3) | bao-CR-810 |
| 1.7 | 22/12/2026 | NSU209 (Agent 4 rà, A1 chốt) | Y4: lô đã lưu ở phiếu nháp còn đủ hàng thì lúc xác nhận giữ nguyên (mục 8.3) | bao-CR-810 |
| 1.8 | 22/12/2026 | NSU209 (Agent 2 nhờ) | `GET /api/stock/serials` thêm `warehouse_kind` (mục 4) | bao-CR-810 |

Theo [thiết kế 08](../../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) mục 3.6, 6, 7 và [plan](plan.md). Seri chỉ **cảnh báo**,
không chặn, không bắt khớp số lượng.

## 1. Dòng phiếu kho

- Vào (`StockDocCreate` / `Update`), mỗi dòng: `serial_nos: string[]`, tùy chọn.
- Chuẩn hóa như số lô: cắt khoảng trắng hai đầu, bỏ ký tự ẩn (khoảng trắng rộng 0, BOM), giữ hoa thường như gõ, so trùng không phân biệt hoa thường.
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
- `text` có dấu phẩy, chấm phẩy, tab hay xuống dòng thì chỉ tách theo các dấu đó, khoảng trắng trong một số giữ nguyên (*SN 001, SN 002*
  là hai số). Không có dấu nào mới tách theo khoảng trắng. Mẩu dạng `SN-24001..SN-24005` cũng sinh dải (dùng chung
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
  company_id, warehouse_id, warehouse_name, warehouse_kind, site_name, last_doc_id, last_doc_code, last_doc_date, last_partner_name`.
  `warehouse_kind` là loại ngăn (`SubWarehouseKind`), `null` khi seri không ở kho nào.
- Hộp chọn seri khi xuất, chuyển gửi `status=1` cùng đủ khóa dòng tồn. Thiếu `stock.read` thì hộp chỉ cho gõ tay.

## 5. `GET /api/stock/serials/{id}/history`

Cùng quyền mục 4. Ngoài phạm vi và không tồn tại trả cùng một 404.

- Ra: `{serial: <dòng như mục 4>, items: [{doc_id, doc_code, doc_type, doc_date, line_id, from_warehouse_name, to_warehouse_name,
  partner_name, created_by_name, is_reversal: bool, cancelled: bool, in_scope: bool}]}`, mới nhất trước, chỉ phiếu đã xác nhận.
  - `is_reversal`: mục này là phiếu hủy (phiếu đảo chép dòng nối nên có mục riêng).
  - `cancelled`: phiếu gốc này đã bị hủy.
  - `in_scope`: phiếu nằm trong phạm vi `stock_doc.read` của người xem (S4 biên bản rà, A1 đồng ý 22/12/2026). Giao diện bỏ link
    tới phiếu khi `false`; vắng thì giữ link.

## 6. Enum và màn

- `StockSerialStatus`: 1 Trong kho · 2 Đã ra khỏi kho · 3 Chưa nhập; sinh sang TS bằng `gen_status_ts`.
- Màn tra *Số seri*: route `/inventory/serials`, quyền `stock.read` (Agent 2 khai route, menu). **Đã gỡ khỏi menu 24/12/2026** (chủ dự án chốt): tra bằng ô tìm Tồn kho và khối Số seri ở chi tiết mã; đường cũ chuyển sang chi tiết mã hoặc Tồn kho. `GET /api/stock/serials` và lịch sử seri giữ nguyên.

## 7. Thứ tự đẩy của máy chủ

| Cụm | Nội dung |
|---|---|
| 6–7 | Bảng, enum, lưu nháp `serial_nos` (phiếu và `ReceiptIn`), đường `parse` |
| 8 | Xác nhận, hủy, luật 41, 42 |
| 9 | `/serials`, `history`, nạp tồn đầu kỳ |

Giao diện làm trước theo hợp đồng này với dữ liệu giả trong bài kiểm; mỗi cụm máy chủ đẩy xong thì nối thật.

## 8. Nhận xét rà trước khi lập trình (Agent 4, 21/12/2026)

Rà theo luật *thiết kế lớn phải rà trước khi lập trình*, đối chiếu thiết kế 08 (mục 3.6, 6, 7) và mã sổ kho đang chạy trên
erp-v2. **P** = phải chốt trước khi viết mã máy chủ; **N** = nên ghi rõ, làm trong lúc lập trình được. Không câu nào cần chủ dự
án: đều là cách làm, chọn theo đề nghị nếu không ai phản đối.

### 8.1 Phải chốt

| # | Chỗ | Vấn đề | Đề nghị |
|---|---|---|---|
| P1 | Máy chọn lô tách dòng (`lot_service.fill_lots_by_expiry`, `_split`; gộp lại ở `_merge` xóa dòng) | Dòng xuất chưa chọn lô mà có `serial_nos` bị máy tách thành nhiều dòng theo lô. Hợp đồng không nói seri theo dòng nào. Để hết ở dòng đầu thì sổ seri ghi sai lô, luật 42 báo sai; `_merge` xóa dòng thì mất dòng nối | Dòng **có seri thì máy không tự chọn lô**: lấy lô theo sổ seri nếu mọi seri cùng một lô, còn lại để không lô cho người chọn (vẫn qua luật 7). Ghi vào 08 mục 4.1 |
| P2 | Nhận chuyến hai bước (`transit_receive_service.receive_once`) | Một dòng gửi nhận thành nhiều phần: dùng được, lỗi (ngăn khác), hao hụt, *vẫn còn đang đi* (nhận nhiều lượt). 08 mục 6.2 chỉ nói *chép dòng nối của dòng gửi sang dòng nhận*: chép hết sang dòng dùng được thì seri hàng lỗi, hàng mất cũng ghi vào ngăn dùng được; chép cho mọi phần thì một seri ở hai chỗ | Mặc định: lượt nhận **đầu tiên có phần dùng được** nhận mọi seri còn ở ngăn Đang vận chuyển của dòng gửi; phần lỗi, hao hụt không mang seri. Hộp nhận hàng có thể cho tích seri từng phần ở đợt sau. Ghi vào hợp đồng mục 2 hoặc mục mới |
| P3 | Luật 41 vế *dòng nhập có seri đang Trong kho ở chỗ khác* | Bên nhận của phiếu chuyển một bước và dòng nhận của phiếu nhận chuyến là dòng tăng tồn; seri lúc đó đang ở kho đi hoặc ở Đang vận chuyển, đúng như mong đợi. Áp nguyên văn thì **mọi** phiếu chuyển có seri đều cảnh báo sai | Vế đó chỉ áp cho phiếu nhập và dòng điều chỉnh tăng. Chân nhận của phiếu chuyển, dòng nhận chuyến không xét luật 41 (bên gửi đã qua luật 42) |
| P4 | Lưu nháp | 08 mục 6.2 ghi *xóa dòng nối cũ, ghi lại*, nhưng `doc_service.update_doc` có luật *dòng đang có chỉ ghi ô được gửi lên* (màn không hiện ô nào thì lưu lại không mất ô đó) | Không gửi `serial_nos` thì giữ nguyên; gửi `[]` thì xóa hết. Ghi rõ ở mục 1 |
| P5 | Trần | 5.000 số mỗi dòng × `MAX_DOC_LINES` 2.000 dòng = 10 triệu dòng nối một phiếu; `ReceiptIn` 50 lô × 5.000. Xác nhận khóa `with_for_update` từng seri thì một phiếu như vậy treo máy | Thêm trần **mỗi phiếu** (đề nghị 20.000 số) và mỗi lần nhận (cùng 20.000), 422 câu báo rõ. Ghi ở 08 mục 7.3 |

### 8.2 Nên ghi rõ

| # | Chỗ | Đề nghị |
|---|---|---|
| N1 | Luật 42 so *đúng ngăn, tình trạng* | Phiếu máy tự lập không mang seri (chuyển hủy `scrap_service`, ghi nhận nội bộ, chuyển ngăn tự động sau này) làm hàng đổi ngăn mà sổ seri không đổi: mọi lần xuất sau đều cảnh báo 42. Đề nghị luật 42 so **kho vật lý** (kho cha) và lô, không so ngăn, tình trạng; câu báo vẫn nêu ngăn theo sổ |
| N2 | Sửa số nhận | Ghi rõ: chép seri **theo từng dòng lô**; lô ghi 0 thì seri của lô đó không chép, về *Chưa nhập* qua bước hủy |
| N3 | Sao chép phiếu (`doc_service.copy_doc`) | Không chép `serial_nos` sang phiếu mới (chép thì gần như chắc trùng, luật 41 báo cả phiếu) |
| N4 | Kho chưa dùng sổ kho | Như lô: bỏ seri kèm cảnh báo, không ghi dòng nối |
| N5 | So trùng | Tìm seri bằng câu SQL theo cột (`serial_no = :x`), không so bằng tập Python `lower()`: cột ở MySQL so không phân biệt hoa thường **và dấu** (`_ci`), so Python khác so DB thì *chèn seri chưa có* đụng khóa duy nhất rồi `_Retry` lặp |
| N6 | `history` | Mục lịch sử là phiếu của công ty ngoài phạm vi người xem (seri đi qua hai pháp nhân) thì chỉ trả số phiếu, ngày; bỏ tên đối tác, người lập |
| N7 | Trạng thái 3 *Chưa nhập* | **Giữ.** Hủy phiếu nhập đã tạo seri mà xóa dòng seri thì dòng nối của phiếu hủy mất `serial_id`, lịch sử đứt; ghi *Đã ra khỏi kho* thì sai nghĩa. Luật 42 coi 3 như *chưa có trong sổ seri*; `parse` trả `location` null |

### 8.3 Điều phối chốt (21/12/2026)

P1 đến P5, N1 đến N7 theo đề nghị ở trên. P1 thêm: seri của dòng thuộc nhiều lô thì máy tách dòng **theo lô của seri**, seri
không lô vào dòng không lô. P5: trần **20.000 số mỗi phiếu** (và mỗi lần nhận). Máy chủ seri (cụm 6–7, 8, 9) làm theo các điểm
này; người rà kiểm lại khi từng cụm đẩy.

**Sửa P1 ngày 22/12/2026 (A1 chốt).** Dòng mà không số seri nào có trong sổ thì máy chia lô theo hạn như dòng không ghi seri, vẫn nhắc luật 42.
Trước đó để không lô cho người chọn, nên luật 7 chặn dù kho còn hàng theo lô. Lý do: chủ dự án chốt seri là tùy chọn, seri lạ không được làm
người kho không xuất được hàng. Lô người dùng tự chọn vẫn giữ.

**Bổ sung P1, V1 cùng ngày (Agent 4 rà Y2, A1 chốt).** Lô ghi ở sổ seri mà ngăn đó không còn hàng (đã xuất bằng phiếu không ghi seri, hoặc
dòng khác của phiếu giữ hết) thì máy coi seri đó như chưa rõ lô: phần của nó chia theo hạn, luật 42 nhắc *dòng ghi lô khác*, không chặn. Lô
còn một phần thì lấy hết phần còn, thiếu bao nhiêu chia theo hạn bấy nhiêu. Tổng ngăn thiếu hàng thật thì luật 7 vẫn chặn. Lô người dùng tự
chọn vẫn giữ, máy không đổi.

**Y4 cùng ngày (Agent 4 rà, A1 chốt).** Phiếu nháp đã lưu lô mà lô đó còn đủ hàng thì lúc xác nhận giữ nguyên, kể cả khi có lô mới hạn gần hơn
vừa nhập về, vì phiếu có thể đã in. Máy chỉ chia lại dòng khi lô đã lưu không còn đủ, hoặc khi lô thật của seri có hàng trở lại. Chia lại thì
theo hạn như lúc lưu, giống dòng không ghi seri.

### 8.4 Đã soát, khớp

- Khóa chỗ đứng của seri (`company_id`, `warehouse_id`, `brand_id`, `condition`, `owner_type`, `owner_id`, `lot_id`) đủ các cột
  khóa dòng tồn `uq` của `tab_stock_balance` (`brand_key`, `lot_key` là cột sinh từ hai cột kia). Lưu `brand_id` trống như dòng tồn.
- Phiếu nhập tách theo ngăn (`receipt_split_service`) dời **cả dòng** sang phiếu con, không chia dòng: bảng nối theo
  `doc_line_id`, không có `doc_id` (08 mục 6.1) là đúng.
- Hủy phiếu: dựa `last_doc_line_id` + `prev_snapshot`, seri đã đi tiếp thì không trả, có cảnh báo. Đúng *trùng chỉ cảnh báo*
  của chủ dự án; không luật nào chặn.
- Quyền và phạm vi mục 3 đến 5 khớp 08 mục 7.2; `parse` không lộ chỗ đứng khi thiếu `stock.read`.

### 8.5 Máy chủ cụm 6–7 đã làm (22/12/2026)

Đã có trên erp-v2 (giao diện gọi được ngay):

- Hai bảng `tab_stock_serial` (sổ seri, khóa duy nhất mã + seri) và `tab_stock_serial_line` (seri của dòng phiếu, khóa duy nhất
  dòng + seri), migration `stock828`. Enum `StockSerialStatus` 1 *Trong kho*, 2 *Đã ra khỏi kho*, 3 *Chưa nhập*, có trong
  `statuses.ts` (`STOCK_SERIAL_STATUS`).
- Dòng phiếu kho (mục 1): lưu nháp ghi `serial_nos`; chi tiết phiếu trả `serial_nos` mỗi dòng (rỗng là `[]`). P4: không gửi thì
  giữ, gửi `[]` thì xóa. P5: 80 ký tự một số, 5.000 số một dòng, 20.000 số một phiếu, vượt là 422 (câu báo có *Dòng n*), không lưu
  gì. Dòng kiểm kê có seri: 400. Bỏ dòng hay xóa phiếu thì seri của dòng mất theo. N3: *Sao chép* không chép seri. N5: trùng trong
  một dòng so theo khóa không phân biệt hoa thường và dấu (như MySQL `_ci`), giữ lần đầu.
- P1 ở cụm này chỉ là phần chặn: dòng xuất có seri thì máy **không** chọn lô theo hạn; dòng máy đã chọn lô (`lot_source` = máy)
  mà nhận seri thì bỏ lô đó. Lấy lô theo sổ seri và tách dòng theo lô của seri làm lúc xác nhận, ở cụm 8 (sổ seri chỉ có dữ liệu
  sau khi xác nhận).
- Nhận hàng ĐMH (mục 2): seri của lô có số vào dòng lô đó; seri cấp lần nhận và seri của lô để trống số lô gộp vào dòng không lô.
  Có seri không lô mà lần nhận không còn phần không lô (các lô đã chiếm hết số nhận): 400 *ghi seri vào từng lô*. Kho chưa bật sổ:
  bỏ seri, cảnh báo (N4). Trần 20.000 số một lần nhận. *Sửa số nhận* chép seri theo từng dòng (N2), dòng ghi 0 thì seri của dòng đó
  không chép. Chi tiết ĐMH trả `serial_nos` ở mỗi lần nhận (phần không lô) và ở mỗi phần tử `lots[]`.
- `POST /api/stock/serials/parse` (mục 3): trả `{serial_nos, items: [{serial_no, duplicate, location, status}], errors}`. Chữ quá
  200 KB (đếm theo byte): 422. Quá 5.000 số: lấy 5.000 số đầu, kèm câu trong `errors`; đủ số thì máy dừng, không sinh tiếp dải sau (sửa rà K1, 22/12). Không gửi `product_id` thì chỉ tách, không tra
  sổ. `status` lấy từ sổ seri, *Chưa nhập* trả `null` như chưa có (N7). `location` chỉ điền khi seri *Trong kho* và người gọi có
  `stock.read` phủ dòng đó; tên là kho vật lý, ngăn khác *Dùng được* ghi thêm tên ngăn.

Phần xác nhận, hủy làm ở cụm 8 (mục 8.6); tra seri, lịch sử, nạp tồn đầu kỳ làm ở cụm 9 (mục 8.7).

### 8.6 Máy chủ cụm 8 đã làm (22/12/2026)

**Xác nhận.** Sau khi khóa dòng tồn, máy khóa các seri của phiếu, số chưa có thì thêm vào sổ, rồi đổi chỗ đứng:

| Dòng phiếu | Sổ seri sau khi xác nhận |
|---|---|
| Nhập, điều chỉnh tăng | *Trong kho* ở đúng dòng tồn nhận hàng, theo lô của dòng |
| Xuất, điều chỉnh giảm | *Đã ra khỏi kho*; giữ pháp nhân, lô; bỏ kho, thương hiệu, tình trạng, chủ hàng |
| Chuyển một bước (cùng kho vật lý) | *Trong kho* ở dòng tồn bên nhận |
| Chỉ đổi giá trị, dòng đếm kiểm kê | Không đổi |

**Cảnh báo 41, 42.** Chỉ cảnh báo, có ở cả xem trước và xác nhận. Nhiều số cùng một lý do trên một dòng gom thành một câu, nêu ba số đầu:
*X0, X1, X2 và 3 số khác chưa có trong sổ seri*.

| Luật | Khi nào | Câu báo |
|---|---|---|
| 41 | Một số ở hai dòng của phiếu | *SN-1 có ở dòng 1 và dòng 3* |
| 41 | Dòng vào có số đang *Trong kho* (P3: không áp cho phiếu chuyển) | *SN-1 theo sổ seri đang ở Kho cảng* |
| 42 | Dòng ra, dòng chuyển có số ở kho vật lý khác (N1) | *SN-1 theo sổ seri đang ở Kho cảng* |
| 42 | Số chưa có trong sổ, hoặc *Chưa nhập* (N7) | *SN-1 chưa có trong sổ seri* |
| 42 | Số đã ra khỏi kho | *SN-1 theo sổ seri đã ra khỏi kho* |
| 42 | Đúng kho, khác lô | *SN-1 theo sổ seri thuộc lô L2, dòng ghi lô L1* |
| 41, 42 | Số đang thuộc pháp nhân khác: không nêu tên kho | *SN-1 theo sổ seri đang thuộc pháp nhân khác* |

Người bấm không có quyền xem tồn ở kho được nêu thì câu đổi thành *đang ở một kho khác* (dòng vào: *đang ở trong kho*).

**Lô theo seri (P1).** Chạy lúc lưu và chạy lại lúc xác nhận, cho dòng lấy hàng ra có seri mà người chưa chọn lô:

- `lot_source` của mọi dòng máy chia = máy.
- Mỗi lô chỉ lấy đúng **số seri** thuộc lô đó; seri không lô thì lấy phần không lô. Phần còn lại của dòng máy chia theo hạn như dòng
  không seri. Hai phần rơi vào cùng một lô thì gộp một dòng. Ví dụ lô A còn 3, lô B còn 20, xuất 10 ghi một seri lô A: ra dòng A 3 (có
  seri), dòng B 7.
- Lô của seri ở ngăn đi không đủ hàng thì chỉ lấy phần còn, phần thiếu chia theo hạn.
- Số chưa có trong sổ đi theo lô có nhiều seri nhất, không chiếm số lượng. Không số nào biết lô: cả dòng chia theo hạn, seri nằm ở
  dòng đầu, luật 42 vẫn nhắc.
- Dòng máy đã chọn lô, seri không đổi, lô vẫn đúng sổ seri và còn đủ hàng: lưu lại không chia lại.
- Thêm, bớt hay xóa hết seri: máy chọn lại lô. Hết seri thì chọn theo hạn. Người đã chọn lô thì giữ.
- Nhiều lô mà số seri nhiều hơn số lượng: không tách, để không lô, ghi chú ở `save_warnings`.
- T3: dòng máy đã chọn lô theo hạn rồi người gõ seri thì máy lấy lại lô theo seri. Người đã chọn lô thì giữ, luật 42 báo nếu lệch.
- Lúc xác nhận mà lô vừa đổi: `lots_reassigned = true`, đọc cảnh báo lại như chia lô theo hạn.

**`save_warnings: string[]`** có ở kết quả tạo và sửa phiếu (`POST`, `PATCH /api/stock/docs`), rỗng là `[]`, không lưu lại. Giao diện hiện
như câu nhắc, không chặn.

**Phiếu gửi hai bước (T1).** Có seri thì máy bỏ và ghi chú *Chuyển giữa hai kho vật lý đi hai bước chưa ghi số seri: đã bỏ số seri của dòng 1*.
Phiếu nháp cũ còn seri thì bỏ lúc xác nhận, kèm cảnh báo 42. P2 (chép seri khi nhận chuyến) vì vậy không làm.
Giới hạn đã biết: chuyển hai bước xong, sổ seri vẫn ghi kho cũ, nên lần xuất ở kho mới có cảnh báo 42.

**Hủy phiếu.** Seri về đúng chỗ trước phiếu; số do chính phiếu nhập đó thêm vào về *Chưa nhập*. Số đã đi tiếp bằng phiếu sau thì giữ
chỗ mới, kết quả hủy có cảnh báo *SN-1 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới*. Phiếu hủy chép seri của phiếu gốc. *Sửa số nhận*
nối các số đã đi tiếp vào lần ghi mới mà không đổi chỗ đứng, nên sau đó hủy phiếu xuất thì số về *Trong kho*.

### 8.7 Máy chủ cụm 9 đã làm (22/12/2026)

**`GET /api/stock/serials`** (mục 4). Thêm so với mục 4:

- Lọc thêm `company_id`. `warehouse_id` là kho vật lý hay Kho tổng thì gồm mọi kho bên dưới, giống `/balances`.
- `brand_id=0` là hàng chưa có thương hiệu, `lot_id=0` là hàng không lô. Không gửi thì không lọc.
- Không gửi `status` thì không gồm số *Chưa nhập*; muốn xem thì gửi `status=3`.
- `q` so đúng số hoặc đầu chuỗi; `%` và `_` là ký tự thường.
- Hộp chọn seri khi xuất gửi `status=1` kèm khóa dòng tồn. `product_id` không bắt buộc.
- Kết quả có thêm `page`, `page_size`. `page_size` quá 200 là 422.
- Người chỉ có quyền tồn kho theo kho được giao thì không thấy số đã ra khỏi kho (số đó không còn kho). Người có quyền theo pháp nhân vẫn thấy.

**`GET /api/stock/serials/{id}/history`** (mục 5):

- Có phiếu đã xác nhận, phiếu đã hủy và phiếu hủy; không có phiếu nháp.
- `in_scope = false`: chỉ còn số phiếu, loại phiếu, ngày, `is_reversal`, `cancelled`; tên kho, đối tác, người lập là `null` (N6). `last_partner_name`
  của seri cũng `null` khi phiếu gần nhất ngoài phạm vi.
- Phiếu hủy ghi kho đi, kho đến ngược phiếu gốc: hủy phiếu xuất thì kho nằm ở `to_warehouse_name`.

**Nạp tồn đầu kỳ.** Tệp có cột *Số seri* thì đọc, tách như chữ dán (nhận cả dải `SN-01..SN-20`). Ô sai (dải hỏng, số quá 80 ký tự, quá 5.000 số,
ô dạng số quá 15 chữ số vì Excel đã làm mất chữ số) thì cả dòng vào danh sách không nạp được kèm lý do, để sửa tệp rồi nạp lại. Dòng có cả tồn tốt và tồn lỗi: seri tính cho phần tồn tốt.
Phiếu tự chia khi quá 20.000 số. Seri vào sổ khi phiếu tồn đầu kỳ được xác nhận.

### 8.8 Sửa theo biên bản rà (22/12/2026)

- **Hủy lần nhận** `POST /api/goods-receipt/receipts/{doc_id}/cancel` trả thêm `warnings: string[]`, rỗng là `[]`. Ví dụ *S1 đã đi tiếp bằng
  PX00035, sổ seri giữ chỗ mới*. Câu báo ở `message` cũng nối các dòng này. *Sửa số nhận* không trả cảnh báo này vì số đó được nối sang phiếu mới.
- **Hủy phiếu kho** `POST /api/stock/docs/{id}/cancel`: `warnings` như cũ (danh sách `{rule, message, line_no}`), nay gồm cả cảnh báo của các
  phiếu con khi hủy cả nhóm phiếu nhập.
- **Thực xuất ít hơn số seri**: hộp xác nhận sửa *Thực xuất* nhỏ hơn số trên phiếu và nhỏ hơn số seri của dòng thì có cảnh báo 42 *Dòng 1 thực
  xuất 3 nhưng ghi 4 seri*. Đọc rồi vẫn xác nhận được, máy không tự bỏ seri. Các trường hợp số seri khác số lượng khác vẫn không nhắc.
- **Trang in** `GET /api/stock/docs/{id}/print`: mỗi dòng có thêm `exp_date` (ngày ISO hoặc `null`), cạnh `mfg_date`.
