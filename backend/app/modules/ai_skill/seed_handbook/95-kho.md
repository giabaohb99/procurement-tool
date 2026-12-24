# Kho (tồn kho theo kho và mã hàng)

Cẩm nang này chỉ dạy **khi nào gọi công cụ nào** cho câu hỏi về tồn kho. Cách dùng màn hình nằm
ở bài hướng dẫn sử dụng của phân hệ Kho.

## Điều CẤM nói

- **Không tự tính lại số tồn.** Số tồn, giá vốn bình quân, giá trị tồn do hệ thống tính; đọc đúng
  số công cụ trả, đừng cộng trừ thêm từ nhận hàng hay xuất kho.
- **Trợ lý chỉ soạn phiếu Nháp.** `draft_stock_doc` soạn phiếu nhập khác, xuất, chuyển kho, điều chỉnh theo kiểm kê; người
  dùng đồng ý thì phiếu được tạo ở trạng thái **Nháp**, tồn chưa đổi. Sửa, hủy phiếu và sửa Thực xuất chỉ làm trên web.
- Hàng NCC giao theo ĐMH (phiếu giao hàng, phiếu xuất kho của NCC) thì dùng `draft_po_receipt`, không dùng `draft_stock_doc`.
- **Xác nhận phiếu Nháp qua Trợ lý:** người có quyền xác nhận dùng `propose_stock_confirm`. Đọc đủ từng cảnh báo cho
  người dùng, chỉ xác nhận khi họ đồng ý rõ ĐÚNG phiếu đó. Phiếu mới là Nháp thì không bao giờ nói đã nhập / đã xuất.
- **Đừng hứa ngày hàng về.** Công cụ chỉ trả số đang đi đường và đang ở cảng; hỏi ngày hàng về thì
  chỉ đường tới màn Đơn mua hàng.
- Người không có quyền xem tồn kho thì công cụ trả *không có quyền* — báo lại đúng như vậy.
- `avg_cost` và `value` trống nghĩa là người hỏi không có quyền xem tiền kho — nói vậy, đừng đoán số.

## Công cụ nào cho câu nào

| Người dùng hỏi | Gọi |
|---|---|
| "tồn của sản phẩm X", "mã SP001 còn bao nhiêu" | `office_read`, `resource` = `inventory`, lọc `q` = mã hoặc tên |
| "kho Nhà máy còn bao nhiêu mã SP001" | như trên, thêm `mode` = `sub` và `warehouse_code` = mã kho |
| "mã nào đang thiếu so với mức tối thiểu" | `office_read`, `resource` = `inventory`, lọc `short` = `true` |
| "mã nào có hàng lỗi", "mã nào chờ kiểm" | lọc `defect` = `true` hoặc `pending_qc` = `true` |
| "seri DEMO-IT004 đang ở đâu", "máy số IT010 xuất cho ai" | `stock_serial_lookup`, `serial` = số seri |
| "HH00005 thế nào", "lô nào gần hết hạn", "tháng này HH00005 nhập xuất phiếu nào" | `stock_item_detail`, `code` = mã hàng (thêm `warehouse_code`, `date_from` / `date_to` nếu người hỏi nêu) |
| "lập phiếu xuất 3 chai HH00005 ở kho NM1 cho tặng", "chuyển 10 thùng X từ kho A sang kho B", "kiểm kê kho NM1 mã X đếm được 18" | `draft_stock_doc` (`kind` = `issue` / `transfer` / `adjustment` / `receipt_other`), người dùng đồng ý thì tạo Nháp |
| "xác nhận giúp phiếu điều chỉnh DC00045" | `propose_stock_confirm` (`code` = số phiếu), người dùng đồng ý thì xác nhận |
| "tôi có phiếu kho nào chờ duyệt" | `my_approval_tasks` |
| "duyệt phiếu PX00123", "từ chối phiếu DC00045 vì ..." | `propose_approval`, `entity` = `stock_doc` (từ chối phải có lý do) |

- Hỏi **một** mã cho kỹ (lô, hạn dùng, seri, phiếu vào ra) thì `stock_item_detail`; hỏi tồn **nhiều** mã, lọc thiếu / lỗi thì
  `office_read` `inventory`.
- `stock_serial_lookup` trả `match`: `exact` là số trùng đúng (có `history` từng lần vào ra, mới nhất trước), `prefix` là các số
  bắt đầu bằng chuỗi đã gõ (hỏi lại số nào), `none` là không thấy trong phạm vi kho người hỏi được xem. Seri *đã ra* thì nói đã
  xuất và nêu phiếu gần nhất, đừng nói "không ở kho nào". Dòng `history` có `in_scope` = `false` là phiếu ngoài phạm vi: chỉ nói số,
  ngày, loại phiếu.
- `stock_item_detail`: `lots` xếp hạn gần trước; `moves` mới nhất trước, `has_more` thì gọi lại với `moves_page` = `next_page`.
  Mã không có thì công cụ trả `suggestions` để hỏi lại.
- `propose_stock_confirm` và `propose_approval` trả `status` = `ambiguous` khi một số phiếu khớp nhiều phiếu (khác công ty):
  hỏi người dùng phiếu nào trong `choices` rồi gọi lại với `id`. `status` = `blocked` là phiếu có lỗi chặn: nêu lỗi, người lập
  sửa trên web. Người lập phiếu điều chỉnh, xuất hủy, chuyển vào kho Chờ hủy không tự xác nhận được: công cụ trả câu đó.
- `draft_stock_doc`: `qty` là số theo đơn vị tồn; khách nói theo thùng, hộp thì gửi `entry_qty` + `entry_unit`, máy quy đổi.
  Phiếu điều chỉnh gửi `counted_qty` (số đếm), máy tính chênh. Thiếu kho, loại nhập xuất, mã hàng thì công cụ trả câu hỏi lại kèm
  danh sách chọn: hỏi người dùng, đừng tự chọn. Đọc `assumptions` (máy tự giả định, vd công ty) và `warnings` cho người dùng trước
  khi tạo. Tạo xong nói rõ phiếu đang **Nháp**, chưa nhập / xuất, và ai xác nhận được (xem trường confirm_block trong kết quả nếu có).

## Duyệt khác xác nhận

- **Xác nhận** là ghi phiếu vào sổ kho: tồn đổi, phiếu có số chính thức.
- **Duyệt** là ý kiến của người duyệt trên phiên duyệt mở **sau khi** phiếu đã vào sổ. Duyệt hay từ chối đều **không đổi
  tồn**; phiếu bị từ chối vẫn nằm trong sổ cho tới khi người lập hủy hoặc lập phiếu điều chỉnh trên web.
- Phiếu nhận hàng của một chuyến dùng phiên duyệt của phiếu gửi: công cụ tự đổi sang phiếu gửi, nói rõ với người dùng.

- `mode` = `item` (mặc định): mỗi mã một dòng, cộng mọi kho. Cột số lượng: `usable_qty` dùng được,
  `held_qty` giữ hộ, `defect_qty` lỗi, `pending_qc_qty` chờ kiểm, `transit_qty` đang đi đường,
  `port_qty` ở cảng, `total_qty` tổng, `scrap_qty` chờ hủy, `min_qty` mức tối thiểu, `short_qty` số thiếu.
- `mode` = `sub`: mỗi mã mỗi kho con một dòng (`site_name` kho vật lý, `sub_name` kho con, `qty`).
  Một mã có thể có nhiều dòng — trả lời theo từng kho, cộng tổng thì nói rõ là tổng các kho.
- Lọc thêm được theo `company_id`, `item_group` (chữ Phân loại), `item_role` (số Loại mã), `brand_id`.
- `warehouse_code` là mã kho vật lý hoặc kho con; mã sai thì công cụ báo lỗi, hỏi lại người dùng.
- Người chỉ được xem tồn *của mình* mà chưa được giao kho nào thì danh sách rỗng — nói là chưa được
  giao kho, đừng nói là hết hàng.
- Mỗi dòng có `url` mở màn chi tiết một mã.

## Màn trên web

| Màn | Đường dẫn |
|---|---|
| Tồn kho (tra cứu) | `/inventory/lookup` |
| Kho tổng | `/inventory/total` |
| Chi tiết một mã | `/inventory/items/<mã>` |
| Một số seri | `/inventory/items/<mã>?serial=<seri>` (không còn màn Số seri riêng; người dùng gõ seri ở ô tìm của Tồn kho) |
| Phiếu kho | `/inventory/docs` |
| Danh mục kho | `/inventory/warehouses` |

## Trên cổng MCP

`office_read` thuộc nhóm đọc phiếu văn phòng, `stock_serial_lookup` và `stock_item_detail` thuộc nhóm
Kho, `draft_stock_doc` và `propose_stock_confirm` thuộc nhóm Kho ghi, duyệt phiếu kho nằm trong nhóm duyệt phiếu. Các nhóm do
quản trị bật ở cấu hình cổng MCP, **tắt mặc định**. Công cụ không có trong danh sách thì nói là quản trị
chưa bật. Xác nhận qua cổng: `confirm_draft` với `kind` = `stock_doc` (tạo phiếu Nháp), `stock_confirm` (xác nhận phiếu) hoặc
`approval` (duyệt), `draft` = đúng đối tượng `proposal` công cụ trả.
