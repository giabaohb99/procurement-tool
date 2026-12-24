# Bốn công cụ Kho cho Trợ lý web và cổng MCP

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 23/12/2026 | Agent 3 (A1 giao, chủ dự án chốt yêu cầu 23/12) | Thay bằng 0.2 | bao-CR-810 |
| 0.2 | 23/12/2026 | Agent 3 (ghi quyết định A1 mục 10) | Thay bằng 0.3 | bao-CR-810 |
| 0.3 | 23/12/2026 | Agent 4 (rà với mã nguồn) | Thêm mục 14: 4 chỗ phải sửa trước khi lập trình (K1–K4), 12 chỗ nên sửa; mục 14 thắng chỗ nào khác | bao-CR-810 |

Thiết kế viết theo skill `them-cong-cu-mcp` và `ba-che-do-agent`. Chưa có dòng mã nào. Agent 4 rà bản này với mã nguồn xong mới
lập trình.

Bản 0.2 ghi bốn quyết định của A1 (mục 10). Thêm **công cụ 5 `propose_stock_confirm`**: người thứ hai xác nhận phiếu Nháp qua
Trợ lý (mục 8.1). Thẻ *Lập phiếu nháp* trên Trợ lý web do Agent 2 làm (mục 5.8). Nhóm G7 `stock` / `stock_write` tắt mặc định
nhưng **bật trên dev** để chủ dự án thử, prod bật lúc phát hành (mục 9.1).

## 1. Mục đích

Người dùng hỏi Trợ lý (web, hoặc Claude / ChatGPT qua cổng MCP) bằng lời thường về Kho và được trả lời bằng **đúng số của màn
Kho**, cùng quyền, cùng phạm vi, cùng che tiền như màn. Bốn việc:

| # | Người dùng nói | Trợ lý làm |
|---|---|---|
| 1 | "seri DEMO-IT004 đang ở đâu" | Tra sổ seri: mã, tên, thương hiệu, trạng thái, kho / ngăn, lô, phiếu gần nhất, lịch sử từng lần vào ra, link |
| 2 | "HH00005 thế nào" | Chi tiết một mã: thông tin sản phẩm, tồn từng kho / ngăn, seri trong kho / đã ra, lô và hạn dùng, phiếu vào ra trong kỳ |
| 3 | "lập phiếu xuất 10 thùng HH00005 từ kho Nhà máy cho phòng Marketing" | Soạn phiếu kho, người dùng gật thì tạo phiếu ở trạng thái **Nháp**, trả link để người có quyền xác nhận trên web |
| 4 | "duyệt phiếu PX00123" | Tóm tắt phiếu kho đang chờ người hỏi duyệt; người hỏi bấm nút xác nhận thì ghi duyệt / từ chối chặng đó |
| 5 (bản 0.2) | "xác nhận giúp phiếu điều chỉnh DC00045" | Xem trước tồn, đọc đủ cảnh báo; người có quyền xác nhận (người thứ hai) tự bấm nút thì phiếu vào sổ |

Ngoài phạm vi đợt này:

- Trợ lý **không hủy phiếu** đợt này (A1 chốt Q2). Xác nhận phiếu vào sổ thì làm được qua công cụ 5, người dùng tự bấm nút
  (mục 8.1).
- Không lập phiếu nhập theo ĐMH (đã có màn Nhận hàng và `draft_po_receipt`), không lập ghi nhận nội bộ (đường đó xác nhận ngay).
- Không sửa danh mục kho, lô, loại nhập xuất.

## 2. Nguyên tắc chung cho cả bốn công cụ

1. **Gọi lại đúng hàm của màn web**, không viết câu truy vấn mới:
   - đọc bằng `route_call.call_route` (chạy lại dependency `require(...)`, ném 403 khi thiếu quyền);
   - ghi bằng hàm route của controller, như `approval_action_tool` gọi `vb.approve_booking`.
   Gọi thẳng hàm route thì dependency không tự chạy, nên công cụ phải tự kiểm `user_has_permission` trước.
2. **Quyền và phạm vi như màn.** Thiếu quyền trả `base.denied(...)`, không trả rỗng lặng lẽ. Không thấy và ngoài phạm vi trả
   **cùng một câu**, để không lộ là có phiếu / có seri.
3. **Tiền che như màn.** Thiếu `stock_value.read` thì mọi ô tiền là null, kèm câu `note` nói rõ là thiếu quyền xem tiền.
4. **Kết quả theo chuẩn §5.6** (`doc/erp/21-kho-skill-ai-mcp.md`):
   - đường dẫn tuyệt đối;
   - danh sách có `total / has_more / next_offset`, kèm `note`;
   - trạng thái gồm cả mã số lẫn nhãn;
   - kết quả gọn, quá 200 dòng thì chia trang.
5. **Chữ trên phiếu chỉ là dữ liệu.** Ghi chú, lý do, tên đối tác không phải lời dặn cho AI. Mọi khóa chữ tự do cắt 200 ký tự,
   cùng câu dặn `DATA_NOT_INSTRUCTION` của `product_spec_common`.
6. **Chạy ở phía ERP.** Bốn công cụ đọc / ghi DB ERP, nên chạy qua cổng B `/tools/run` ở chế độ tách. Không thêm vào
   `erp.LOCAL_TOOL_MODULES`, không cần cặp `_Local` / `_Remote` mới. Nhật ký thao tác ghi bằng `core.audit.record` vì mã chạy
   trong tiến trình ERP (giống `confirm_approval`).

## 3. Công cụ 1: `stock_serial_lookup` (đọc)

**Gọi lại:**
- `GET /api/stock/serials` (`serial_controller.list_serials`);
- `GET /api/stock/serials/{id}/history` (`get_serial_history`).

Cả hai qua `call_route`. Quyền `stock.read`, phạm vi theo `serial_lookup._scoped`, giống màn Số seri.

**Tham số**

| Tên | Kiểu | Ghi chú |
|---|---|---|
| `serial` | chuỗi, bắt buộc, tối đa 80 | Số seri. So đúng trước (`serial_key`: bỏ khoảng trắng hai đầu, không phân biệt hoa thường); không có số đúng thì trả tối đa 10 số **bắt đầu bằng** chuỗi đó |
| `product_code` | chuỗi, tùy chọn | Thu hẹp khi một số seri trùng ở nhiều mã |
| `history_limit` | số 1..50, mặc định 20 | Số dòng lịch sử mỗi seri |
| `offset` | số | Đọc tiếp lịch sử |

**Kết quả** (mỗi seri khớp):
- Dòng sổ seri: `serial_no`, `product_code`, `product_name`, `brand_name`, `lot_no`, `status` + `status_label`, `site_name`
  (kho vật lý), `warehouse_name` (ngăn), `company_id`.
- Phiếu gần nhất: `last_doc_code`, `last_doc_date`, `last_doc_url`.
- `history[]`: mỗi lần vào ra gồm `doc_code`, `doc_type_label`, `doc_date`, `from_warehouse_name`, `to_warehouse_name`,
  `partner_name`, `created_by_name`, `cancelled`, `is_reversal`, `url`.
- `url` mở chi tiết mã có ô seri: `/inventory/items/<mã>?serial=<số>` (màn Số seri `/inventory/serials?q=<số>` đã gỡ 24/12/2026, Agent 2 đổi link).

Cần thêm `brand_name`: `serial_lookup._serialize` chưa trả tên thương hiệu. Công cụ tự tra `ProductBrand` theo `brand_id`, không
sửa route.

**Che dữ liệu như màn (N6):** phiếu ngoài `stock_doc.read` (`in_scope = false`) chỉ còn số phiếu, ngày, loại. Không có `url`,
không tên kho, không đối tác, không người lập.

**Câu hỏi mẫu**
- "seri DEMO-IT004 đang ở đâu";
- "máy số IT010 xuất cho ai, ngày nào";
- "seri ABC123 đã nhập kho chưa";
- "seri DEMO-IT00 có những số nào" (khớp đầu chuỗi).

**Bẫy**
- Seri *Chưa nhập* (`status = 3`) bị route lọc bỏ khi không truyền `status`. Công cụ tra thêm một lượt `status=3` cho số đúng,
  để trả lời được "seri này có trong sổ nhưng chưa nhập kho" thay vì "không thấy".
- Seri đã ra khỏi kho: sổ xóa trống kho và thương hiệu. Lấy thương hiệu từ dòng phiếu gần nhất (`matched_items` làm vậy).
  Câu trả lời nói "đã xuất, phiếu gần nhất là ..." chứ không nói "không ở kho nào".
- Người chỉ giữ tồn *của mình* mà chưa được giao kho: kết quả rỗng. `note` nói là chưa được giao kho, không nói là không có seri.

## 4. Công cụ 2: `stock_item_detail` (đọc)

**Gọi lại:** `GET /api/stock/items/{code}` (`warehouse_controller.item_detail_view` → `item_detail.build_item_detail`) qua
`call_route`. Quyền `stock.read`, tiền theo `viewer.can_value`, cả hai đã có ở route.

**Tham số**

| Tên | Kiểu | Ghi chú |
|---|---|---|
| `code` | chuỗi, bắt buộc | Mã hàng (HH00005). Không thấy mã thì trả tối đa 5 mã gần đúng từ `Product` (mã / tên chứa chữ), để AI hỏi lại |
| `warehouse_code` | chuỗi | Mã kho vật lý hoặc kho con. Đổi sang `site_id` bằng `erp_read_tool._stock_site_id` (dùng chung, không chép) |
| `company_id` | số | Như route |
| `brand_code` | chuỗi | Đổi sang `brand_id`; chữ `none` là hàng chưa có thương hiệu (`brand_id=0`) |
| `serial` | chuỗi | Như route: chỉ các dòng sổ có đúng số seri đó |
| `date_from`, `date_to` | ngày ISO | Kỳ của khối tiền và phiếu vào ra; trống thì theo mặc định của route |
| `moves_limit` | số 1..100, mặc định 30 | Số phiếu vào ra trả về, mới nhất trước |
| `offset` | số | Đọc tiếp phiếu vào ra |

**Kết quả**

- `product`, đọc thêm từ `Product` (đã qua cửa `stock.read`; chỉ các trường dưới đây, không giá mua):
  - `code`, `name`, `item_role` + `item_role_label`;
  - `unit_name` (đơn vị tồn, từ `stock_unit_id`, trống thì `unit`), `brand_name`, `legal_name`;
  - `biz_status_label`, `design_status_label`, `legal_status_label`;
  - `track_lot`, `shelf_life_days`, `is_active`.
- `kpi` như route: tồn dùng được, giữ hộ, lỗi, chờ kiểm, đang đi đường, ở cảng, tổng, giá trị (che tiền).
  Thêm `serial_in_stock_qty`, `serial_left_qty`.
- `by_warehouse[]` lấy từ `subs`: `site_name`, `sub_name`, `brand_name`, `company_name`, `qty`, `value`, `serial_qty`,
  `serial_ranges`, `last_in_date`, `last_in_doc_code`. Thêm lô: `lot_no`, `exp_date`, `condition_label` (xem bẫy 1).
- `transit[]` như route.
- `moves[]` (cắt theo `moves_limit`): `doc_code`, `doc_type_label`, `doc_date`, `qty_in`, `qty_out`, `qty_after`,
  `serial_ranges`, `url`.
- `purchase_orders[]` như route, tối đa 10 dòng. Bảng ĐMH đã tự che tiền.
- `url`: `/inventory/items/<mã>?site_id=..&brand_id=..`.

**Bẫy**
1. **(Sai, xem K3 mục 14.)** **Lô và hạn dùng chưa có ở `subs`.** `stock_matrix.sub_rows` đã gom theo lô (khóa có `lot_id`, trả `lot_code`,
   `exp_date`), nhưng `build_item_detail` chỉ chép 14 khóa và bỏ lô. Đề xuất: thêm `lot_id`, `lot_code`, `exp_date`, `condition`
   vào danh sách khóa `sub_out`. Màn hiện có chỉ nhận thêm khóa, không đổi gì. Agent 4 kiểm hai dòng cùng ngăn khác lô có còn
   tách dòng không.
2. `moves` có thể rất dài khi kỳ dài. Phải cắt và trả `has_more` + `next_offset` (bài học ai-CR-228: kết quả khoảng 35k ký tự
   thì ChatGPT báo "không trả về nội dung").
3. Mã có nhưng người hỏi không có kho nào trong phạm vi: route trả số 0 kèm `scope_message`. Công cụ chuyển `scope_message`
   vào `note` để AI không nói "hết hàng".

**Câu hỏi mẫu**
- "HH00005 thế nào";
- "HH00005 ở kho Nhà máy còn bao nhiêu, lô nào gần hết hạn";
- "tháng này HH00005 nhập xuất những phiếu nào";
- "HH00005 thương hiệu ICARE còn bao nhiêu seri trong kho".

### 4.1. Sửa resource `product` cũ

A1 ghi là `office_read`, nhưng resource `product` thật ra nằm ở `erp_read` (`erp_read_tool.py`, khối `RESOURCES`).
`office_read` chỉ có resource `inventory`.

Đề xuất thêm vào `fields` của `product`:
- `item_role`, `item_role_label`;
- `stock_unit_id`, `brand_id`, `legal_name`;
- `biz_status_label`, `design_status_label`, `legal_status_label`;
- `is_stock_item`, `track_lot`, `shelf_life_days`.

`ProductOut` đã trả đủ các trường này. Thêm `decorate` đổi `brand_id` → `brand_name` và `stock_unit_id` → `stock_unit_name`.
Thêm lọc `item_role`. Không trả `search_text`.

## 5. Công cụ 3: `draft_stock_doc` (ghi, khuôn nháp → `confirm_draft` kind `stock_doc`)

### 5.1. Luồng

1. AI gọi `draft_stock_doc` với lời người dùng đã bóc thành tham số. Công cụ **không ghi gì**. Nó đổi mã / tên ra id, kiểm quyền
   và phạm vi, kiểm từng dòng, rồi trả `draft` (đúng dạng thân `StockDocCreate` đã đổi id) kèm `summary_lines`, `warnings`,
   `assumptions`.
2. Người dùng sửa bằng lời thì AI gọi lại công cụ. Người dùng gật thì AI gọi `confirm_draft(kind="stock_doc", draft=...)`.
3. Bước xác nhận:
   - kiểm lại từ đầu (không tin `draft` vì AI có thể sửa);
   - tạo lô mới nếu có (`lot_service.ensure_lots`);
   - gọi thẳng `stock.controller.create_stock_doc(data=StockDocCreate(...), background_tasks=..., db=db, user=user)`, cùng
     hàm của nút Lưu trên web: phạm vi tạo, che tiền, chuông *chờ xác nhận*, nhật ký;
   - chạy các tác vụ nền như `confirm_approval`.
4. Kết quả trả về:
   - số phiếu và link `/inventory/docs/{id}` (tuyệt đối);
   - `confirm_block` (ví dụ *Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận*);
   - câu dặn: *Phiếu đang là Nháp, tồn chưa đổi. Người có quyền xác nhận mở link, xem trước tồn rồi bấm Xác nhận.*

### 5.2. Loại phiếu nhận

| `kind` của công cụ | `doc_type` | Ghi chú |
|---|---|---|
| `receipt_other` (nhập khác) | 1 | Loại nhập xuất **không** phải nhập theo ĐMH. Ai đưa số ĐMH thì báo dùng màn Nhận hàng hoặc `draft_po_receipt` |
| `issue` (xuất) | 2 | Gồm xuất hủy (loại nhập xuất hủy). Xác nhận cần người thứ hai (luật 21) |
| `transfer` (chuyển) | 3 | Chuyển thường giữa hai kho, gồm phiếu gửi (hai kho vật lý). Không có ghi nhận nội bộ (`/docs/internal-move` xác nhận ngay) |
| `adjustment` (điều chỉnh kiểm kê) | 4 | Dòng có `counted_qty` (số đếm). Máy tính chênh = số đếm − tồn sổ. Tùy chọn `fill_from_book: true` gọi thêm `count-lines` sau khi tạo |

### 5.3. Tham số

| Tên | Kiểu | Ghi chú |
|---|---|---|
| `kind` | enum ở 5.2, bắt buộc | |
| `company` | chuỗi / số | Mã, tên ngắn hoặc id pháp nhân. Trống thì lấy công ty của nhân sự, ghi vào `assumptions` |
| `warehouse_code` | chuỗi, bắt buộc | Kho đi / kho nhập / kho kiểm. Mã kho vật lý được (máy xếp ngăn như màn) |
| `to_warehouse_code` | chuỗi | Bắt buộc với `transfer` |
| `reason` | chuỗi | Mã hoặc tên loại nhập xuất. Trống thì lấy loại mặc định của `doc_type` như form; không đoán được thì hỏi lại |
| `partner_code` | chuỗi | Mã NCC / khách. Cần `supplier.read` mới đổi được tên ra id |
| `source` | `{type, code}` | Chứng từ gốc: `type` là một trong `production_request`, `incident`, `recon`, `stock_doc`; `purchase_order` bị từ chối (xem 5.2) |
| `doc_date` | ngày ISO | Trống là hôm nay. Lùi ngày theo `_may_backdate` như màn |
| `note` | chuỗi ≤ 255 | |
| `lines[]` | tối đa 50 | Mỗi dòng như bảng dưới |

Mỗi dòng:

| Tên | Ghi chú |
|---|---|
| `product_code` | bắt buộc |
| `qty` | số theo **đơn vị tồn**; hoặc `entry_qty` + `entry_unit` (Thùng) để máy quy đổi theo `pack_spec.latest_factors` như form |
| `counted_qty` | chỉ `adjustment` |
| `brand_code`, `condition` | tùy chọn, trống như form |
| `lot_no` | Lô có sẵn của mã. Với nhập khác được lô mới kèm `mfg_date`, `exp_date`, tạo lúc xác nhận |
| `serial_nos[]` | tối đa 200 số mỗi dòng qua AI (trần của form là 5.000) |
| `unit_cost` | chỉ nhập khác; bỏ qua khi người lập thiếu `stock_value.read` (controller cũng tự xóa `_strip_money`) |
| `note` | chuỗi ≤ 255 |

### 5.4. Quyền, phạm vi

- **Soạn:** cần `stock_doc.create`. Kho phải nằm trong phạm vi tạo: dựng một `StockDoc` tạm chưa lưu rồi kiểm `scope_guard`.
  Agent 4 xem có hàm kiểm theo `(company_id, warehouse_id)` mà không cần phiếu không.
  - Phiếu điều chỉnh có dòng đếm thêm `stock.read` phủ kho (`_ensure_count_lines_visible`).
  - Thiếu quyền: `denied`.
- **Xác nhận:**
  - kiểm lại `stock_doc.create`;
  - controller kiểm lại phạm vi sau khi ghi (`_ensure_in_scope` → 403, lùi giao dịch);
  - lỗi `HTTPException` của service đổi thành `DraftError`, giữ nguyên câu báo cho người dùng.
- **Nhóm G7:** `draft_stock_doc` thuộc nhóm `stock_write`, tắt mặc định. Thêm `"stock_doc": "draft_stock_doc"` vào
  `_GROUP_GATED_KINDS`, để nhóm tắt thì chặn cả bước tạo.

### 5.5. Kiểm ở bước soạn (chỉ cảnh báo, không chặn trừ khi form chặn)

- Mã chưa có đơn vị tồn: chặn, cùng câu với form.
- Xuất / chuyển / điều chỉnh âm: đọc tồn hiện tại của dòng bằng `stock_matrix.sub_rows` trong phạm vi `stock.read`. Thiếu thì
  cảnh báo *tồn hiện có X, phiếu xuất Y*. Kiểm thật là lúc xác nhận trên web.
- Seri: số không có trong sổ, hoặc không *Trong kho* ở đúng kho đi (với xuất / chuyển) thì cảnh báo theo từng số.
  Dùng `serial_lookup.list_serials`.
- Lô hết hạn: cảnh báo (luật 14 là cảnh báo).
- Xuất hủy, điều chỉnh, chuyển vào kho Chờ hủy: `assumptions` ghi *người lập không tự xác nhận được phiếu này*.

### 5.6. Câu hỏi mẫu

- "lập phiếu xuất 10 thùng HH00005 kho Nhà máy, lý do xuất mẫu";
- "chuyển 3 máy seri IT004, IT005, IT006 từ kho HCM ra kho HN";
- "lập phiếu kiểm kê kho Nhà máy, lấy tồn sổ vào";
- "nhập khác 50 cái HH00007 lô L2412 hạn 31/12/2027 vào kho Nhà máy".

### 5.7. Bẫy

- `ensure_lots` **tự commit**. Lô mới được tạo trước phiếu; phiếu lỗi thì lô vẫn còn. Màn web cũng vậy (`POST /lots` chạy
  trước Lưu), lô chưa có dòng sổ không hiện ở gợi ý của người khác. Chấp nhận, ghi rõ trong docstring.
- Gọi thẳng `create_stock_doc` thì `require(ENTITY, "create")` không chạy: phải tự kiểm (nguyên tắc 2.1).
- `call_route` chỉ dựng tham số GET, không dựng thân `BaseModel`, nên ghi phải gọi thẳng hàm route.
- Nhập phiếu ở kho vật lý: máy tách theo kho con **lúc xác nhận**, không lúc lưu nháp. Nháp chỉ lưu kho vật lý, đúng như form.
- Các nháp cũ trên Trợ lý web mở form điền sẵn; form phiếu kho nhiều ô (lô, seri, quy cách) nên điền sẵn qua URL không ổn.
  A1 chốt Q1 = A: thẻ riêng, mục 5.8.

### 5.8. Trợ lý web: thẻ *Lập phiếu nháp* (A1 chốt Q1 = A)

- Trên web, `draft_stock_doc` trả thêm `proposal` có `kind = "stock_draft_proposal"`, `summary` (dạng `label / value` như thẻ
  duyệt), `warnings`, `confirm_token`.
  - `confirm_token` ký bằng `update_tool._fernet()`, payload `{"u": user_id, "a": "stock_draft", "d": draft, "s": dấu}`, hết
    hạn 15 phút như đề xuất duyệt.
  - `dấu` là mã băm của `draft` đã đổi id: AI sửa nháp sau khi thẻ hiện thì mã cũ không dùng được.
- Bấm nút thì gọi `POST /api/assistant/confirm-update` có sẵn. `update_tool.confirm_update` thêm nhánh `a == "stock_draft"` gọi
  `stock_draft_tool.confirm_stock_draft` (cùng hàm của `confirm_draft` qua MCP). Không thêm đường API mới.
- Giao diện (Agent 2): thẻ mới trong `reply-offers.tsx` cạnh `ApprovalProposalCard`, nút **Lập phiếu nháp** và **Bỏ qua**. Xong
  thì hiện số phiếu, link mở phiếu, và câu `confirm_block` nếu có.
- Kênh MCP vẫn đi `confirm_draft(kind="stock_doc", draft=...)` như mục 5.1, không cần mã ký: bước xác nhận kiểm lại từ đầu.

## 6. Công cụ 4: duyệt phiếu kho qua `propose_approval`

### 6.1. Khác bốn loại cũ ở đâu

Phiếu kho **xác nhận trước, duyệt sau** (`stock/approval_bridge.py`):
- phiên duyệt mở **sau khi phiếu đã xác nhận**;
- duyệt / từ chối **không đổi trạng thái phiếu, không đổi sổ**;
- từ chối chỉ báo chuông người lập để họ tự hủy hoặc lập phiếu điều chỉnh.

Hệ quả cho `approval_action_tool`:

1. `decision_path` đang đòi `doc.status == PENDING (2)`. Với phiếu kho, 2 tình cờ là `POSTED`, chạy được nhưng sai nghĩa và dễ
   vỡ. Thêm nhánh riêng cho `stock_doc`:
   - phiếu phải `POSTED`;
   - phải có phiên **đang chạy** trên **phiếu mang phiên** (`approval_bridge.review_target`: phiếu nhận / hao hụt → phiếu gửi;
     phiếu tách theo kho con → phiếu gốc);
   - chỉ đường `engine` (`pending_task_of`). Không có đường duyệt thẳng `legacy`: phiếu kho không có nút duyệt thẳng.
2. **(Xem K1 mục 14: `doc_no` không duy nhất.)** `_find` tìm theo `doc_no` (số chính thức, PX00123) hoặc `code`, rồi đổi sang phiếu mang phiên. Người hỏi đưa số phiếu nhận
   của chuyến thì vẫn duyệt đúng phiên của phiếu gửi; tóm tắt nói rõ *duyệt chuyến của phiếu gửi PG...*.
3. `_state_sig` thêm `changed_since` (chuyến mở lại, phiếu bị hủy giữa hai bước → 409).
4. Ghi bằng `instance_controller.approve / reject` như nhánh `engine` hiện có. Bước *Trả lại* không có
   (`approval_bridge.NO_RETURN`).

### 6.2. Khai báo

- `APPROVABLE["stock_doc"] = ("phiếu kho", "stock.model", "StockDoc", "/inventory/docs/{id}")`.
- `REFUSED` sửa câu: liệt kê thêm phiếu kho.
- `PROPOSE_APPROVAL_SPEC.description` thêm phiếu kho. `enum` tự theo `APPROVABLE`.
- Mọi loại phiếu kho có phiên đều duyệt được, kể cả điều chỉnh kiểm kê, xuất hủy, chuyển vào kho Chờ hủy (chủ dự án chốt).
  Ghi nhận nội bộ và phiếu hủy không có phiên nên không có gì để duyệt.
- `approval_tool._DETAIL_URLS` thêm `"stock_doc": "/inventory/docs/{id}"`, để `my_approval_tasks` có link phiếu kho
  (`task_notification` đã có nhãn và link, công cụ chưa).
- Nhóm G7 `approve`: sửa nhãn thành *Duyệt phiếu qua AI: đặt xe, phòng họp, nghỉ phép, nghỉ bù, phiếu kho (khóa được ghi, có
  xác nhận)*. Không tách nhóm.

### 6.3. Tóm tắt phiếu (`_summary` nhánh `stock_doc`)

- Mã / số phiếu, loại phiếu, loại nhập xuất, công ty, kho đi → kho đến, ngày, người lập, người xác nhận.
- Các dòng, tối đa 10, có câu *... và N dòng nữa*. Mỗi dòng: mã, tên, số + đơn vị, quy cách nếu có, lô, dải seri
  (`serial_service.compact_ranges`, tối đa 3 dải).
- Tổng tiền: **chỉ khi** người duyệt có `stock_value.read` phủ phiếu (`controller._can_see_value`). Không thì bỏ hẳn dòng tiền.
- Phiếu có cảnh báo khi xác nhận, hoặc đã sửa *Thực xuất*: thêm một dòng nêu ra. Agent 4 xem có lưu dấu này không; không có thì
  bỏ dòng này.
- `step`: *chặng N / tổng M*, tên chặng.

### 6.4. Luật người lập không tự duyệt

Giữ **đúng luật của web**: bộ máy gạt *người nộp phiên* (I08, `instance_service.exclude_submitter_ids`), và
`ensure_not_self_approval` chặn lúc bấm **(sai với phiếu kho, xem K4 mục 14)**. Với phiếu kho, *người nộp phiên* là **người xác nhận phiếu** (`start_review` truyền
`actor_user_id` của người bấm Xác nhận), không phải người lập. Câu hỏi Q3 ở mục 10.

### 6.5. Câu hỏi mẫu

- "tôi có phiếu kho nào chờ duyệt" → `my_approval_tasks` (entity `stock_doc`);
- "duyệt phiếu PX00123";
- "từ chối phiếu điều chỉnh DC00045, lý do số đếm chưa khớp biên bản".

### 6.6. Bẫy

- Phiếu mang phiên khác phiếu được hỏi (phiếu nhận → phiếu gửi): ký hiệu, link, tóm tắt phải lấy theo phiếu mang phiên, không
  thì người duyệt đọc nhầm phiếu.
- Phiếu bị hủy giữa đề xuất và xác nhận: `close_review` đã đóng phiên, nên `pending_task_of` ném lỗi và `decision_path` trả
  không duyệt được. Cùng một câu *Không thấy ... đang chờ bạn duyệt*.
- Duyệt hàng loạt vẫn cấm, mỗi phiếu một lần xác nhận.

## 7. Trợ lý web: thẻ duyệt phiếu kho

Thẻ `ApprovalProposalCard` (`frontend-v2/src/modules/assistant/components/approval-proposal-card.tsx`) đọc `summary` dạng
`label / value`, nên phiếu kho dùng được ngay, không sửa giao diện. Nếu muốn bảng dòng gọn hơn thì là việc của Agent 2, đợt sau.

## 8. Duyệt chặng khác Xác nhận phiếu

| | Duyệt chặng | Xác nhận phiếu | Hủy phiếu |
|---|---|---|---|
| Là gì | Ý kiến của người duyệt trên phiên duyệt mở **sau** khi phiếu vào sổ | Ghi sổ kho, đổi tồn, cấp số chính thức | Lập phiếu hủy ngược, xác nhận ngay |
| Đổi tồn | Không | Có | Có |
| Quyền | Có việc chờ đúng chặng (bộ máy duyệt) | `stock_doc.approve` + phạm vi xác nhận | `stock_doc.cancel` + phạm vi; vào kho Chờ hủy thêm `stock_scrap.cancel` |
| Người thứ hai | I08: người nộp phiên (người xác nhận) không duyệt | Luật 21: phiếu điều chỉnh, xuất hủy, chuyển vào kho Chờ hủy thì người lập không tự xác nhận | Luật 4 mắt: người lập không tự hủy (trừ phiếu máy sinh, phiếu Nhận hàng) |
| Màn hỏi lại | Không | Có: lỗi chặn, cảnh báo phải đọc, ô *Thực xuất*, máy chia lại lô thì hỏi lại lần nữa, nhóm tách theo kho con | Có: lý do, chọn ngày gốc |
| Qua Trợ lý đợt này | **Có** (công cụ 4) | **Có** (công cụ 5, mục 8.1) | **Không**, chỉ trên web |

A1 chốt Q2 = B (chủ dự án muốn làm được qua MCP / Trợ lý): người thứ hai **xác nhận** phiếu qua Trợ lý, người dùng tự bấm nút.
**Hủy** phiếu vẫn trên web đợt này: phiếu hủy sinh phiếu ngược, không lùi được bằng nút.

Xác nhận đổi tồn, và màn có ba vòng hỏi lại. Công cụ 5 phải giữ đủ cả ba, sót một vòng là ghi sổ sai mà không ai thấy:
- cảnh báo phải bấm đã đọc;
- máy chia lại lô thì `acknowledged` bị bỏ và hỏi lại;
- ô *Thực xuất*.

### 8.1. Công cụ 5: `propose_stock_confirm` (ghi, khuôn đề xuất có mã ký)

**Tham số:** `id` hoặc `code` (số phiếu Nháp), `note` (tùy chọn, ≤ 500, chỉ để ghi nhật ký).

**Bước đề xuất** (không ghi gì):
1. Cần `stock_doc.approve`, phiếu trong phạm vi xác nhận (`scope_guard.doc_scope_error(..., "approve")`), phiếu đang **Nháp**,
   không do máy sinh. Không thấy, ngoài phạm vi, không còn Nháp: cùng một câu *Không thấy phiếu kho Nháp ... mà bạn xác nhận
   được*.
2. Vướng luật 21 (`rules.maker_checker_confirm_error`, người hỏi là người lập phiếu điều chỉnh / xuất hủy / chuyển vào kho Chờ
   hủy): trả `denied` kèm đúng câu của nút mờ trên màn. Người hỏi đọc được phiếu nên câu này không lộ gì.
3. Chạy xem trước bằng đúng hàm của màn: `stock.controller.preview_stock_doc(doc_id, db=db, user=user)`. Hàm đã tự xử lý nhập ở
   kho vật lý (tách theo kho con) và che tồn ngoài phạm vi `stock.read`. Gọi thẳng nên tự kiểm quyền trước (nguyên tắc 2.1).
4. Có **lỗi chặn**: trả `status = "blocked"`, liệt kê lỗi, **không** có mã ký. Người dùng sửa phiếu trên web.
5. Không lỗi: trả `proposal` (`kind = "stock_confirm_proposal"`) gồm:
   - tóm tắt phiếu như mục 6.3;
   - từng dòng tồn trước → tồn sau (che như xem trước);
   - **toàn bộ cảnh báo**, nguyên văn câu của máy;
   - `confirm_token`, payload `{"u", "a": "stock_confirm", "id", "note", "s": dấu}`, ký bằng `update_tool._fernet()`, hết hạn
     15 phút.
   - `dấu` = `status | updated_at` của phiếu + mã băm của kết quả xem trước (dòng, lô, số, cảnh báo).
   - Câu `reminder`: phiếu CHƯA vào sổ; đọc từng cảnh báo cho người dùng; chỉ xác nhận khi họ đồng ý rõ trong lượt này.

**Bước xác nhận** (`confirm_stock_confirm`, chung cho web và MCP):
1. Kiểm lại từ đầu bước 1 và 2. Chạy lại xem trước, so `dấu`: phiếu sửa giữa hai bước, tồn đổi làm cảnh báo khác, hay lô máy
   chọn không còn đủ đều cho 409 *Phiếu hoặc tồn đã đổi từ lúc đề xuất, xem lại rồi đề xuất lại*.
2. Gọi `stock.controller.confirm_stock_doc(doc_id, StockDocConfirm(acknowledged=True), BackgroundTasks(), db=db, user=user)`:
   - **không** gửi `lines`, tức không sửa *Thực xuất* qua chat. Người cần sửa Thực xuất làm trên web;
   - `acknowledged=True` là hợp lệ vì người dùng đã đọc đúng các cảnh báo ấy (dấu khớp).
3. Kết quả của controller:
   - `lots_reassigned = true` hoặc `posted = false` (máy vừa chia lại lô, cảnh báo mới): trả 409 kèm cảnh báo mới, phiếu vẫn
     Nháp, AI đề xuất lại;
   - lỗi chặn (`stock_doc_blocked`): trả câu lỗi đầu tiên, phiếu vẫn Nháp;
   - đã vào sổ: trả số chính thức `doc_no`, link, nhóm phiếu tách theo kho con (`group_doc_ids`) nếu có.
4. Controller đã ghi nhật ký `approve`, chạy việc phụ của ĐMH, mở phiên duyệt (`start_review`), báo chuông. Công cụ ghi thêm một
   dòng nhật ký *Xác nhận phiếu ... qua AI* kèm `note`, giống `confirm_approval`. Tác vụ nền chạy như `confirm_approval`.

**Kênh:**
- MCP: `PROPOSAL_KINDS["stock_confirm"] = "propose_stock_confirm"`. `confirm_draft(kind="stock_confirm", draft=proposal)` đi
  `_confirm_proposal` → `update_tool.confirm_update` nhánh `a == "stock_confirm"`.
- Web: `POST /api/assistant/confirm-update` có sẵn, cùng nhánh. Agent 2 làm thẻ `stock_confirm_proposal` (nút **Xác nhận vào
  sổ** / **Bỏ qua**, hiện cảnh báo nổi rõ). Có thể dựng trên `ApprovalProposalCard`.

**Câu hỏi mẫu:**
- "xác nhận giúp phiếu điều chỉnh DC00045";
- "phiếu xuất hủy XH00012 chờ tôi xác nhận, tóm tắt rồi xác nhận".

**Bẫy:**
- Không thêm đường "xác nhận hàng loạt". Mỗi phiếu một mã ký, dùng một lần.
- Phiếu gửi (chuyến hai kho vật lý): xác nhận bằng công cụ này xong vẫn cần kho đến bấm nhận trên web. Kết quả nói rõ.
- Phiếu nhập theo ĐMH do người lập tay: controller đã chạy `po_receipt_sync.after_doc_saved`, không cần làm thêm.

## 9. Chỗ phải khai

| Chỗ | `stock_serial_lookup` | `stock_item_detail` | `draft_stock_doc` | `propose_approval` (phiếu kho) |
|---|---|---|---|---|
| Spec | `assistant/tools/stock_tool.py` (mới) | cùng tệp | `assistant/tools/stock_draft_tool.py` (mới) | `approval_action_tool.py` (sửa) |
| `assistant/tools/__init__.py` `_active_specs()` | thêm | thêm | thêm | có sẵn |
| `agent_hub/mcp.py` | `READ_TOOLS`, `ROW_BUDGET_TOOLS` | `READ_TOOLS`, `ROW_BUDGET_TOOLS` | không vào `READ_TOOLS` (là công cụ ghi); `CONFIRM_DRAFT_DEF` thêm `stock_doc` vào enum và mô tả; `_GROUP_GATED_KINDS`; nhánh kết quả trả link + `confirm_block` | mô tả `confirm_draft` approval thêm phiếu kho |
| `agent_hub/draft_create.py` | | | `KIND_BY_TOOL`, `LABELS`, `ENTITIES` (`stock_doc`), `DETAIL_PATHS`, `summarize`, `create` (gọi `stock_draft_tool.confirm_stock_draft`), `created_details` | |
| `agent_hub/service.py` (bot, đóng băng) | | | nhánh `actions` cho `stock_doc`: chỉ *tạo* / *thôi*, không *gửi duyệt* | |
| `agent_hub/mcp_settings.py` `GROUPS` | nhóm mới `stock`, tắt mặc định | nhóm `stock` | nhóm mới `stock_write`, tắt mặc định | nhóm `approve`, sửa nhãn |
| `assistant/tool_router.py` | nhóm mới `stock` (regex ở dưới) | nhóm `stock` | nhóm `stock` | nhóm `approval` có sẵn (`duyet`) |
| `agent_hub/intent_ledger.py` `TOOL_SUB` | `LOOKUP_PRODUCT` | `LOOKUP_PRODUCT` | `WRITE_OTHER` | có sẵn |
| `assistant/service.py` lời nhắc công cụ | một dòng | một dòng | một dòng: chỉ tạo Nháp | sửa dòng duyệt |
| `approval_tool._DETAIL_URLS` | | | | thêm `stock_doc` |
| `erp_read_tool.py` resource `product` | | thêm trường (mục 4.1) | | |
| `stock/item_detail.py` | | thêm khóa lô vào `sub_out` (mục 4 bẫy 1) | | |

Công cụ 5 `propose_stock_confirm` khai như sau:
- spec ở `stock_draft_tool.py`, đăng ký trong `_active_specs()`;
- `mcp.py`: không vào `READ_TOOLS`; `PROPOSAL_KINDS` thêm `stock_confirm`; mô tả `confirm_draft` thêm `stock_confirm`;
- `update_tool.confirm_update`: nhánh `stock_confirm` (và `stock_draft` của mục 5.8);
- nhóm G7 `stock_write`; nhóm `tool_router` `stock`; `TOOL_SUB` là `WRITE_OTHER`; một dòng lời nhắc ở `assistant/service.py`.

### 9.1. Bật nhóm G7 (A1 chốt Q4 = A)

- Mặc định trong mã: `stock` và `stock_write` **tắt** (luật Q4 cũ: nhóm mới tắt mặc định).
- **Dev:** A1 bật hai nhóm trên màn cấu hình cổng MCP (G7) sau khi dựng, để chủ dự án thử. Công cụ 4 nằm trong nhóm `approve`,
  bật cùng lúc nếu dev đang tắt.
- **Prod:** bật lúc phát hành. Ghi vào plan lên prod của đợt Kho (`261221-len-prod-kho-cr810`) một bước *bật nhóm stock,
  stock_write (và approve nếu chủ dự án muốn) trên màn G7 prod*.

Regex nhóm `stock` của `tool_router` (chữ đã bỏ dấu), Agent 4 xem có đè nhóm khác không:

```
\bseri\b|so seri|serial|ton kho|kho hang|\bkho\b|phieu (kho|nhap|xuat|chuyen|dieu chinh|kiem ke)|kiem ke|xuat huy|chuyen kho
|\blo\b|han dung|het han|\bhh\d{3,}|xac nhan phieu
```

Nhóm `office` cũ đã có `ton kho|kho hang|het hang|con hang` cho `office_read`. Hai nhóm cùng nạp thì không sao.

## 10. Câu hỏi cho A1 (đã trả lời 23/12)

| # | Câu | A | B | A1 chốt |
|---|---|---|---|---|
| Q1 | Trên Trợ lý **web**, nháp phiếu kho tạo thế nào? | Thẻ mới *Lập phiếu nháp* (Agent 2 làm), bấm là gọi đường xác nhận bằng mã ký như thẻ duyệt (`/api/assistant/confirm-update`, payload `a="stock_draft"`), không thêm đường API mới | Web chỉ hiện tóm tắt; chỉ MCP tạo được | **A** (mục 5.8) |
| Q2 | Người thứ hai xác nhận / hủy phiếu qua Trợ lý? | Không, đợt này chỉ tóm tắt + link | Có xác nhận theo phương án B, hủy vẫn trên web | **B** (chủ dự án muốn làm qua MCP / Trợ lý; công cụ 5, mục 8.1) |
| Q3 | Luật không tự duyệt cho phiếu kho qua Trợ lý | Đúng như web: bộ máy gạt người nộp phiên (người xác nhận) | Siết thêm riêng đường AI: gạt cả người lập | **A** |
| Q4 | Hai công cụ đọc ở nhóm G7 nào? | Nhóm mới `stock`, tắt mặc định | Gộp vào nhóm `office` | **A**, nhưng bật trên dev để chủ dự án thử, prod bật lúc phát hành (mục 9.1) |

## 11. Bài kiểm

**Bài của công cụ** (viết trước, đỏ rồi mới xanh; chạy trên SQLite và MySQL tạm):

| Công cụ | Ca |
|---|---|
| Seri | Số đúng; khớp đầu chuỗi; *Chưa nhập*; đã xuất (lấy thương hiệu từ phiếu); phiếu ngoài phạm vi chỉ còn số + ngày + loại; ngoài phạm vi và không có cùng một câu; thiếu `stock.read` → `denied` |
| Chi tiết mã | Có / không quyền tiền (null + note); lọc kho, thương hiệu `none`, seri; `moves` chia trang; lô + hạn dùng ở `by_warehouse`; mã không có gợi ý mã gần đúng; người chưa được giao kho → note |
| Nháp | Thiếu `stock_doc.create` → `denied`; kho ngoài phạm vi → cùng câu không thấy; nguồn ĐMH bị từ chối; quy đổi Thùng; lô mới chỉ ở nhập khác; seri không *Trong kho* → cảnh báo; xác nhận tạo Nháp, tồn không đổi, có chuông chờ xác nhận, có nhật ký; xác nhận với draft bị sửa sang kho ngoài phạm vi → 403, không ghi; nhóm G7 tắt chặn cả `confirm_draft`; khóa chỉ đọc không thấy công cụ |
| Duyệt | Phiếu có phiên, người có việc → đề xuất + duyệt, phiếu không đổi trạng thái; từ chối có chuông người lập; người xác nhận (người nộp) → cùng câu không thấy; phiếu nhận của chuyến → duyệt phiên phiếu gửi; phiếu bị hủy giữa hai bước → 404 / 409; người thiếu quyền tiền không thấy tổng tiền |
| Xác nhận (công cụ 5) | Thiếu `stock_doc.approve` → `denied`; ngoài phạm vi / không còn Nháp / không có → cùng một câu; người lập phiếu điều chỉnh (luật 21) → câu nút mờ; có lỗi chặn → `blocked`, không mã ký; có cảnh báo → đề xuất liệt kê đủ, xác nhận ghi sổ, tồn đổi, có nhật ký *qua AI*; sửa phiếu giữa hai bước → 409, phiếu vẫn Nháp; máy chia lại lô → 409 kèm cảnh báo mới; mã ký dùng hai lần → lần hai không ghi đôi; nhập ở kho vật lý → tách theo kho con như màn; nhóm `stock_write` tắt → chặn cả `confirm_draft` |
| Thẻ web (mục 5.8) | Mã ký của nháp đã bị AI sửa → từ chối; mã ký người khác → từ chối; hết 15 phút → từ chối |

**Bài canh cửa phải sửa bảng khai** (không nới luật):
- `test_assistant_pham_vi_doc.py`: phân loại 4 công cụ mới, tổng số công cụ thêm 4, kèm dòng chú thích;
- `test_pham_vi_bo_may_duyet_xuyen_suot.py`: `E2_CUA_GAC_CUA_TUNG_TOOL`, mỗi công cụ một câu nói lọc bằng gì;
- `test_agent_hub_y_dinh_tu_nho.py` (`TOOL_SUB`);
- `test_agent_hub_cau_hinh_mcp_cr216.py` (mỗi công cụ đúng một nhóm);
- `test_agent_hub_cong_mcp_cr207.py` (khóa chỉ đọc), `test_agent_hub_ai_cua_toi_cr213.py`;
- `test_canh_do_dai_o_chu_cr538.py` nếu có schema ghi mới, `test_bo_ma_hanh_dong_cr358.py` nếu có mã hành động mới;
- `test_pham_vi_duong_vong.py` nếu có `db.get(` mới.

**Nạp ba chế độ:** embedded / erp / service, theo bước *Kiểm* của skill `ba-che-do-agent`.

## 12. Cẩm nang `ai_skill/seed_handbook/95-kho.md`

- **Bỏ** câu *Trợ lý không điều chỉnh tồn ... chỉ làm trên web*. Thay bằng:
  - *Trợ lý lập được phiếu kho Nháp (`draft_stock_doc`). Không bao giờ nói đã nhập / đã xuất khi phiếu mới là Nháp.*
  - *Người có quyền xác nhận xác nhận được phiếu Nháp qua `propose_stock_confirm`: đọc đủ từng cảnh báo, chỉ xác nhận khi người
    dùng đồng ý rõ; sửa Thực xuất thì làm trên web.*
  - *Hủy phiếu chỉ làm trên web.*
- Bảng *Công cụ nào cho câu nào* thêm:
  - seri → `stock_serial_lookup`;
  - một mã chi tiết, lô, hạn dùng, phiếu vào ra → `stock_item_detail`;
  - lập phiếu → `draft_stock_doc` rồi `confirm_draft` kind `stock_doc`;
  - xác nhận phiếu Nháp → `propose_stock_confirm` rồi `confirm_draft` kind `stock_confirm`;
  - duyệt phiếu kho → `my_approval_tasks` rồi `propose_approval` entity `stock_doc`.
- Mục mới *Duyệt khác xác nhận*: ba câu từ mục 8. Duyệt không đổi tồn; phiếu bị từ chối vẫn nằm trong sổ cho tới khi người lập
  hủy hoặc điều chỉnh.
- Màn trên web thêm `/inventory/docs` (`/inventory/serials` đã gỡ 24/12/2026, không thêm).
- Mục cổng MCP: hai nhóm `stock` / `stock_write` tắt mặc định, duyệt phiếu kho nằm trong nhóm duyệt.

## 13. Thứ tự làm sau khi rà

1. Hai công cụ đọc, sửa resource `product`, thêm khóa lô ở `item_detail`. Không đụng ghi, đẩy trước được.
2. Công cụ 4 (duyệt): sửa nhỏ trong `approval_action_tool`.
3. Công cụ 3 (nháp) kênh MCP và bot, cộng nhánh `stock_draft` của `/confirm-update`. Agent 2 làm thẻ *Lập phiếu nháp*.
4. Công cụ 5 (xác nhận) kênh MCP và nhánh `stock_confirm`. Agent 2 làm thẻ *Xác nhận vào sổ*.
5. Cẩm nang 95-kho, `doc/agent-hub/06-cong-mcp.md`, `change-log-ai.md`, sổ task. Báo A1 bật nhóm G7 trên dev (mục 9.1).

## 14. Kết quả rà với mã nguồn (bản 0.3, Agent 4)

Rà bản 0.2 (erp-v2 c47d53c7f) với `stock/controller.py`, `approval_bridge.py`, `scope_guard.py`, `lot_service.py`,
`posting_service.py`, `rules.py`, `stock_matrix.py`, `item_detail.py`, `model.py`, `approval/self_approval_policy.py`,
`approval/instance_service.py`, `assistant/tools/approval_action_tool.py`, `update_tool.py`, `approval_tool.py`, `erp_read_tool.py`,
`tool_router.py`, `agent_hub/mcp.py`, `draft_create.py`, `mcp_settings.py`, `intent_ledger.py`. Chỗ nào ở đây khác các mục trên
thì theo mục này.

### 14.1. Phải sửa trước khi lập trình

| Số | Chỗ | Mã đang có | Sửa |
|---|---|---|---|
| K1 | Công cụ 4, 5: tìm phiếu theo số | `doc_no` chỉ duy nhất **trong một công ty** (`uq_tab_stock_doc_company_doc_no`); `code` (số tạm) mới duy nhất toàn hệ thống. Phiếu Nháp chưa có `doc_no`. `approval_action_tool._find` lọc `model.code == text.upper()` và chỉ lấy `.first()` | Tra mọi phiếu có `doc_no` hoặc `code` khớp. Công cụ 4: đổi từng phiếu sang phiếu mang phiên, giữ phiếu người hỏi có việc chờ; công cụ 5: giữ phiếu Nháp trong phạm vi `approve`. Còn đúng một thì làm; nhiều hơn thì trả danh sách (số, công ty, kho) để AI hỏi lại; không có thì câu *Không thấy* chung. Payload, tóm tắt, nhật ký, kết quả của nhánh phiếu kho dùng `doc_no or code` của **phiếu mang phiên**, không dùng `doc.code` như bốn loại cũ |
| K2 | Công cụ 3, 5: gọi thẳng hàm route | `create_stock_doc` và `confirm_stock_doc` trả `JSONResponse` (`core.response.success / error`), không trả `dict`. Lỗi chặn của xác nhận là `JSONResponse` 400 (`_blocked`), **không ném** `HTTPException`; còn cảnh báo là 200 với `posted = false` | Đọc `resp.status_code` và `json.loads(resp.body)`. 400 `stock_doc_blocked`: ném `HTTPException(400, câu lỗi đầu)` để `mcp._confirm_proposal` lùi giao dịch và trả *Chưa ghi gì*. 200 mà `data.posted` sai: 409 kèm cảnh báo mới. Tạo phiếu: lấy `data.id`, `data.code`, `data.confirm_block` từ thân 201 |
| K3 | Công cụ 2: lô và hạn dùng (mục 4 bẫy 1) | `build_item_detail` gọi `sub_rows(..., by_company=True)` **không** có `by_stock_line`, nên khóa lô trong nhóm luôn là `None`. Thêm `lot_id`, `lot_code`, `exp_date` vào `sub_out` chỉ ra null. Bật `by_stock_line` cho màn thì bảng tách thêm theo tình trạng, lô, chủ hàng: đổi màn | Không sửa `item_detail`. Công cụ tự gọi `stock_matrix.sub_rows(Viewer.of(...), {**params, "by_stock_line": "1"}, product_ids={product.id}, site_id=...)`, cùng hàm màn chọn dòng chuyển hủy đang dùng, không câu truy vấn mới; lấy `lot_code`, `exp_date`, `condition` từ đó. Bỏ dòng `stock/item_detail.py` ở bảng mục 9 |
| K4 | Công cụ 4: luật tự duyệt (mục 6.4) | `ensure_not_self_approval` chỉ chặn chứng từ *chặn chặt* (nghỉ bù, thanh toán phép, nghỉ phép khi bật công tắc); `stock_doc` không thuộc nhóm đó. `exclude_submitter_ids` **không** áp cho bước khai đích danh người duyệt và cho người dự phòng. Với chuyến hai kho, người nộp phiên là người bấm **nhận lần cuối** (`receive_transit_doc` gọi `start_review`), không phải người xác nhận phiếu gửi | Giữ Q3 = A (như web), sửa lời: người nộp phiên bị gạt khỏi bước người duyệt được *suy ra*; bước gõ đích danh họ thì họ vẫn duyệt được, trên web cũng vậy. Ca kiểm *người xác nhận → cùng câu không thấy* dựng bằng bước suy ra (vai trò, trưởng bộ phận); thêm ca bước đích danh vẫn duyệt được để canh luật không lệch web |

### 14.2. Nên sửa

1. **Dấu của công cụ 5:** không băm `qty_before` / `qty_after`. Kho bận thì phiếu khác vào sổ giữa hai bước làm tồn đổi, đề xuất
   nào cũng 409. Băm `status`, `updated_at`, từng dòng (`line_id`, kho, lô, số) và mã + câu của lỗi, cảnh báo. Tồn đổi làm cảnh
   báo đổi thì vẫn 409 nhờ câu cảnh báo.
2. **Công cụ 5 kiểm thêm `stock_doc.read`:** `preview_stock_doc` gác `require(ENTITY, "read")`, gọi thẳng thì phải tự kiểm cả
   `read` lẫn `approve`.
3. **Vòng hỏi lại và thử lại đã nằm trong route, không viết lại:** `confirm_stock_doc` tự chia lại lô (`refresh_auto_lots`), bỏ
   `acknowledged` khi đã chia lại, `commit` trước khi ghi sổ, và `post_stock_doc` (mặc định `retry=True`) tự lặp khi hai giao dịch
   cùng tạo một dòng tồn. Công cụ **không** gọi `post_stock_doc` thẳng, không tự lặp. Lưu ý: xem trước lúc đề xuất không chia lại
   lô; chia lại mà không có cảnh báo thì vào sổ luôn, như web.
4. **Luật 21 đi đúng:** route gọi `post_stock_doc` với `enforce_maker_checker=True` mặc định, nên người lập phiếu điều chỉnh / xuất
   hủy / chuyển vào kho Chờ hủy bị chặn ở bước ghi; `maker_checker_confirm_error` ở bước đề xuất chỉ để trả câu sớm. Luật 4 mắt
   là của đường hủy, công cụ không hủy nên không đụng.
5. **Mục 5.4, kiểm kho ở bước soạn:** có sẵn `scope_guard.is_warehouse_allowed(db, user, company_id, warehouse_id, "create")`,
   không cần dựng phiếu tạm. Kiểm kho đi (phiếu chuyển kiểm cả kho đến thì cảnh báo); chốt thật vẫn là `_ensure_in_scope` sau khi
   ghi.
6. **Lô (`ensure_lots`):** khóa lô là (mã, nhà cung cấp, số lô). Bước xác nhận truyền nhà cung cấp của phiếu (`partner`) làm
   `supplier_id` như form `POST /lots`. Tra *lô có sẵn* theo số lô có thể ra nhiều lô (khác nhà cung cấp): trả danh sách để hỏi lại,
   không lấy đại. `ensure_lots` tự commit cả phần đang chờ của phiên (dòng nhật ký cuộc gọi MCP): chấp nhận, gọi trước
   `create_stock_doc` như mục 5.1.
7. **Mã ký của thẻ web (mục 5.8) chứa nguyên `draft`:** 50 dòng × 200 seri là 10.000 số, mã ký cỡ trăm KB nằm trong tin chat.
   Đặt trần **tổng** seri qua AI là 500 số một phiếu (nhiều hơn thì lập trên web), hoặc mã ký chỉ mang mã băm và nháp nằm ở tin
   trả lời của Trợ lý.
8. **Mẫu chữ nhóm `stock` của `tool_router`:** `\bkho\b` khớp cả *khó*, *khô* sau khi bỏ dấu (*khó khăn*, *cá khô*); `\blo\b` khớp *lo
   lắng*, *lò*, *lọ*. Bỏ hai mẫu đơn này, thay bằng `trong kho|vao kho|ra kho|o kho|kho (nha may|tong|lab|con|nhan|di|den)`,
   `lo hang|so lo|\blo [a-z0-9-]*\d`. `phieu (nhap|xuat)` trùng nhóm `po_receipt` nên hai nhóm cùng nạp: cẩm nang 95-kho phải nói
   *phiếu giao hàng / phiếu xuất kho của NCC theo ĐMH thì dùng `draft_po_receipt`, còn lại dùng `draft_stock_doc`*.
9. **`intent_ledger`:** `LOOKUP_PRODUCT` mang nhãn *Sản phẩm, giá mua*; tra kho nên là `LOOKUP_OTHER` như `office_read`.
10. **Nhóm G7 `approve`:** đổi nhãn thì prod đang bật nhóm này sẽ tự có duyệt phiếu kho khi lên. Chỉ có việc để duyệt khi công tắc
    duyệt phiếu kho (`ApprovalSwitch stock_doc`) bật; ghi một dòng vào plan lên prod của đợt Kho.
11. **`decision_path`:** nhánh `stock_doc` đứng trước kiểm `status != PENDING` và `strict_self_exclusion`; `_requester_is` không
    áp cho phiếu kho. Đọc phiên bằng `running_instance(db, "stock_doc", review_target(doc).id)`.
12. **Mục 6.3, dòng cảnh báo / Thực xuất:** phiếu kho không lưu cảnh báo lúc xác nhận cũng không lưu dấu đã sửa Thực xuất (không có
    cột nào). Bỏ dòng này khỏi tóm tắt.

### 14.3. Đúng như thiết kế

- `review_target` (phiếu nhận / hao hụt → phiếu gửi; phiếu con → phiếu gốc), `changed_since`, `NO_RETURN` (hook `_on_returned`
  chặn bước Trả lại), `_on_rejected` báo chuông người lập: đúng như mục 6.1.
- `route_call.call_route`, `erp_read_tool._stock_site_id`, `serial_service.compact_ranges`, `approval_tool._DETAIL_URLS` có sẵn
  đúng tên.
- Che tiền: `create_stock_doc` tự `_clear_money` khi người lập không xem được tiền; `confirm_stock_doc` và `preview_stock_doc` trả
  tiền theo `_can_see_value`; xem trước che tồn ngoài phạm vi `stock.read` (`_hide_stock`).

## 15. Tiến độ lập trình

| Phần | Nội dung | Trạng thái | Khác thiết kế |
|---|---|---|---|
| 1 | `stock_serial_lookup`, `stock_item_detail` (`assistant/tools/stock_tool.py`), resource `product` của `erp_read`, nhóm G7 `stock`, nhóm lọc `stock`, `TOOL_SUB` `LOOKUP_OTHER`, cẩm nang 95-kho phần đọc | Xong 23/12, bài `test_cong_cu_ai_kho_doc_cr810.py` (SQLite + MySQL) | Chỉ `stock_serial_lookup` vào `ROW_BUDGET_TOOLS` (cổng đếm dòng theo khóa `items`, kết quả chi tiết mã không có khóa đó). Resource `product` trả `brand_id`, `stock_unit_id` dạng số, không đổi ra tên (hàm `decorate` không có phiên DB); tên thương hiệu, đơn vị tồn có ở `stock_item_detail`. Không thêm dòng lời nhắc ở `assistant/service.py` (hai công cụ Sản phẩm cũng không có; cẩm nang 95-kho dạy cách dùng) |
| 2 | Công cụ 4 duyệt phiếu kho (`approval_action_tool` nhánh `stock_doc`) và công cụ 5 `propose_stock_confirm`, nhóm G7 `stock_write`, nhãn nhóm `approve`, `confirm_draft` kind `stock_confirm`, `_DETAIL_URLS`, cẩm nang 95-kho phần duyệt / xác nhận | Xong 24/12, bài `test_cong_cu_ai_kho_duyet_xac_nhan_cr810.py` (SQLite + MySQL) | A1 gộp công cụ 5 vào phần 2 (giao 24/12). Công cụ 5 nằm ở tệp riêng `assistant/tools/stock_doc_tool.py` (cùng hàm tra phiếu theo số và tóm tắt phiếu mà công cụ 4 dùng), không ở `stock_draft_tool.py`. Bỏ `_state_sig` thêm `changed_since`: nhánh `stock_doc` coi phiếu `changed_since(..., None)` là không duyệt được, nên phiếu bị hủy / chuyến mở lại giữa hai bước trả cùng câu *Không thấy* (404). Thẻ web của công cụ 5 chờ Agent 2 (phần 4) |
| 3 | Công cụ 3 `draft_stock_doc` (`assistant/tools/stock_draft_tool.py`): soạn nháp, thẻ web `stock_draft_proposal` (mã ký `a = stock_draft`), `confirm_draft` kind `stock_doc` qua `draft_create`, nhóm G7 `stock_write`, nhóm lọc `stock`, `TOOL_SUB` `WRITE_OTHER`, cẩm nang 95-kho phần lập phiếu | Xong 24/12, bài `test_cong_cu_ai_kho_lap_nhap_cr810.py` (SQLite + MySQL) | Không có tham số `source`. Bước soạn không kiểm tồn và seri (mục 5.5): bước xem trước của người xác nhận bắt, tránh nói hai lần. Mã ký không có dấu `s`: chính `draft` nằm trong mã ký và bước tạo dựng lại từ đầu, AI sửa nháp thì phải lấy thẻ mới. Lô mới (nhập khác) tạo trước phiếu nên route tạo phiếu lỗi thì lô rỗng vẫn còn. So khớp tên loại nhập xuất, công ty, đơn vị bằng Python (`lower()` của SQLite bỏ qua chữ có dấu như Đ). Kèm sửa rà phần 2: T1 (ba bài nhánh cảnh báo) và N1 (câu 409 khi máy chia lại lô nói *tồn chưa đổi*, cổng không thêm *Chưa ghi gì*) |
| 4 | Hợp đồng thẻ Trợ lý web cho Agent 2 (*Lập phiếu nháp*, *Xác nhận vào sổ*), mục 15.1 | Xong 24/12, đã gửi Agent 2 | Công cụ 5 đã làm ở phần 2. Thêm khóa `message` ở kết quả hai thẻ: `confirm-update` trả câu đó thay câu chung *Đã sửa phiếu ...* |

### 15.1. Hợp đồng thẻ Trợ lý web (phần 4, cho Agent 2)

Hai thẻ mới ở `reply-offers.tsx`, cạnh `ApprovalProposalCard`. Thẻ đọc `tool_calls[].proposal` theo `proposal.kind` như các thẻ
đề xuất có sẵn. Bấm nút chính thì gọi `POST /api/assistant/confirm-update` với `{ "token": proposal.confirm_token }` (đường có
sẵn, không thêm API). Mã ký hết hạn sau 15 phút (quá hạn hoặc hỏng trả 400). Duyệt / từ chối phiếu kho dùng `ApprovalProposalCard` có sẵn
(`entity = "stock_doc"`), không cần thẻ mới.

**Thẻ *Lập phiếu nháp*** (`proposal.kind = "stock_draft_proposal"`, tool `draft_stock_doc`)

| Trường | Kiểu | Nghĩa |
|---|---|---|
| `entity` | `"stock_doc"` | |
| `entity_label` | `"phiếu kho"` | |
| `title` | chuỗi | Loại phiếu: *Phiếu nhập khác*, *Phiếu xuất*, *Phiếu chuyển kho*, *Phiếu điều chỉnh kiểm kê* |
| `summary` | `[{label, value}]` | Các dòng tóm tắt: công ty, kho, loại nhập xuất, ngày, đối tác, từng dòng hàng |
| `warnings` | `string[]` | Cảnh báo: hiện nổi (màu cảnh báo), không chặn nút |
| `assumptions` | `string[]` | Máy tự giả định (vd công ty của người hỏi, câu *người lập không tự xác nhận*): hiện chữ nhỏ dưới tóm tắt |
| `confirm_token` | chuỗi | Gửi lên `confirm-update` |

- Nút: **Lập phiếu nháp** (chính) và **Bỏ qua**. Mã ký của thẻ này KHÔNG tự hết hiệu lực sau lần dùng đầu (bấm lại trong 15 phút
  là thêm một phiếu Nháp nữa): giao diện phải khóa nút trong lúc chờ và sau lần bấm thành công.
- Kết quả `data`: `entity`, `id`, `code`, `url` (`/inventory/docs/{id}`), `confirm_block` (chuỗi hoặc `null`: người lập không tự
  xác nhận được phiếu này), `save_warnings` (`[{rule, level, message}]` của bước lưu), `note`, `message`.
- Xong: hiện `message` (*Đã lập phiếu kho X ở trạng thái Nháp, tồn chưa đổi*), link **Mở phiếu** tới `url`, câu `confirm_block`
  nếu có, danh sách `save_warnings[].message` nếu có. Không bao giờ hiện chữ *đã nhập* / *đã xuất*.
- Lỗi: 400 (thông tin không còn đúng, vd kho đã đổi; hoặc mã ký hết hạn), 403 (mất quyền): hiện câu `detail`, thẻ chuyển sang
  trạng thái hỏng, gợi ý hỏi lại Trợ lý.

**Thẻ *Xác nhận vào sổ*** (`proposal.kind = "stock_confirm_proposal"`, tool `propose_stock_confirm`)

| Trường | Kiểu | Nghĩa |
|---|---|---|
| `entity`, `entity_label` | `"stock_doc"`, `"phiếu kho"` | |
| `id`, `code` | số, chuỗi | Phiếu Nháp sẽ xác nhận |
| `url` | chuỗi | `/inventory/docs/{id}` |
| `summary` | `[{label, value}]` | Tóm tắt phiếu (số, loại, kho, ngày, người lập, dòng; tổng tiền chỉ khi được xem tiền kho) |
| `lines` | `[{line_no, product_code, warehouse, qty_before, qty_change, qty_after}]` | Bảng tồn trước / thay đổi / sau theo bước xem trước; số là chuỗi thập phân |
| `warnings` | `string[]` | Cảnh báo của bước xem trước: hiện NỔI trên nút, người dùng phải thấy trước khi bấm |
| `note` | chuỗi | Ghi chú xác nhận người dùng nói (có thể rỗng) |
| `confirm_token` | chuỗi | Gửi lên `confirm-update` |

- Nút: **Xác nhận vào sổ** (chính) và **Bỏ qua**. Bấm lần hai không ghi đôi (phiếu đã hết Nháp thì trả lỗi), nhưng vẫn nên khóa nút
  khi đang chờ.
- Kết quả `data`: `entity`, `entity_label`, `id`, `code` (số chính thức), `posted = true`, `url`, `message` (*Đã xác nhận phiếu kho
  X vào sổ*), `group_doc_ids?` (phiếu nhập bị tách theo kho con), `note?` (câu thêm: tách phiếu, hoặc phiếu gửi còn chờ kho đến
  nhận).
- Lỗi 409: phiếu, tồn hoặc cảnh báo đã đổi từ lúc đề xuất (hoặc máy vừa chia lại lô): hiện câu `detail`, phiếu vẫn Nháp, gợi ý
  hỏi lại Trợ lý để có thẻ mới. 400 (lỗi chặn mới), 403 (mất quyền, luật 21), 404 (phiếu không còn Nháp): hiện câu `detail`.

