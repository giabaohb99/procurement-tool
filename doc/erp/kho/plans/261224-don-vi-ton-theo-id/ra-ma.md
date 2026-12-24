# Rà mã đơn vị tồn theo id (0fe85b6fa) so với plan bản 0.3

| | |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 3 (rà chéo, Agent 5 nhờ) |
| Mã rà | `0fe85b6fa` (Agent 5, gộp `6a70ea4bd`): `product/sync_rules.py`, `stock/doc_service.py`, `count_service.py`, `posting_service.py`, `po_receipt_sync.py`, `incoming_split.py`, `rules.py`, `opening_import.py`, `assistant/tools/stock_tool.py`; bài `test_kho_don_vi_ton_theo_id_cr810.py` |
| So với | [plan.md](plan.md) bản 0.3 mục 3 |
| Cách rà | Đọc diff. Tìm mọi nơi còn gọi `resolve_stock_unit`, `_unit_map` và còn đọc chữ `product.unit`. Chạy lại 94 bài trên SQLite ở đầu erp-v2 hiện tại (bài mới, bài lập phiếu nhập, công cụ AI Kho đọc và lập Nháp, quy đổi đợt 2), đều đạt |
| Kết luận | **Đạt, phải sửa 1 điểm nhỏ (P1, câu báo kiểm kê)**; 2 điểm nên sửa, 1 điểm ghi nhận. Bản đầu (5228db486) ghi *không có điểm phải sửa*, lượt soát theo năm câu của A1 mới thấy P1 |
| Rà lại sau sửa | `eaab5ad53` (Agent 5, 24/12): **ĐẠT, đóng hết P1, N1, N2, G1**, xem mục 4 |

## 0. Phải sửa

**P1. Câu báo 400 ở kiểm kê làm chữ thường mã hàng và chữ Sản phẩm.** (`stock/count_service.py`, `fill_count_lines`)
- Mã gọi `missing_unit_message(code).capitalize()`. Hàm `str.capitalize()` viết hoa chữ đầu nhưng hạ MỌI chữ còn lại.
- Ví dụ: mã TP0001 thành *Mã tp0001 chưa có đơn vị tồn; chọn đơn vị ở màn sản phẩm*. Người dùng không tìm được mã viết thường trên màn Sản phẩm.
- Chưa bài nào phủ đường này: 9 bài mới thử câu báo ở lưu phiếu và nạp tồn đầu, không thử ở *Lấy tồn sổ* của kiểm kê.
- Sửa: chỉ viết hoa chữ đầu (`msg[:1].upper() + msg[1:]`), hoặc cho `missing_unit_message` nhận cờ viết hoa. Thêm một bài cho kiểm kê.

## 0.1 Trả lời năm câu A1 hỏi

**(a) `_after_flush` có truy vấn thừa, có vòng lặp flush không.** Không có vòng lặp:
- Cập nhật đi thẳng qua `session.connection().execute` (lõi, không qua ORM).
- `set_committed_value` không đánh dấu đối tượng là bẩn.
- Trong lúc flush, phiên tắt tự flush, nên `_build_lookup` gọi `session.execute` không kích flush lồng.

Về truy vấn thừa:
- Lần lưu không có đơn vị mới hay đổi tên thì không chạy câu nào. Bài `test_lan_luu_khong_co_don_vi_moi_thi_khong_truy_van_them` canh việc này.
- Có đơn vị mới thì chạy hai câu: đọc cả danh mục đơn vị và quét các mã có chữ mà thiếu id. Hai câu này chạy lại ở mỗi lần flush có đơn vị mới.
- Nhập Excel nhiều dòng, mỗi dòng thêm một đơn vị, thì quét bấy nhiêu lần. Hiếm và chấp nhận được, chỉ ghi nhận.

**(b) `order_by(Unit.id)` ở `_build_lookup`.** Đúng. Cả hai nơi (`_before_flush` và `_after_flush`) đều dựng bảng tra từ hàm này, nên cùng một luật: đơn vị có trước thắng. Bài `test_them_don_vi_trung_khoa_so_thi_noi_vao_don_vi_bang_tra_chon` phủ luật này.

**(c) Còn chỗ nào đọc chữ `product.unit` để TÍNH số không.** Trong Kho không còn.
- Các chỗ tính số đều đã đọc theo id hoặc qua `resolve_stock_unit`: lưu phiếu, ghi sổ, kiểm kê, quy cách, `incoming_split`, luật 12, nạp tồn đầu, nhận hàng, công cụ AI.
- Chỗ còn đọc chữ chỉ để hiện tên (xem N2).
- `item_detail.py` dòng ~327 và `stock_matrix.py` ~215 đọc `POItem.unit` (đơn vị của dòng ĐMH), không phải của mã.
- Ngoài Kho (`packaging_cost`, `product_price`, `assistant/tools/draft_tool.py`, `market_tool.py`) vẫn đọc chữ, nhưng chỉ để hiện ĐVT, không thuộc phạm vi plan.

**(d) Câu báo 400 mới.** Đúng ở lưu phiếu (`dòng N: mã X chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm trước khi lập phiếu`) và nạp tồn đầu. Riêng kiểm kê sai chữ hoa, xem P1.

**(e) 9 bài kiểm.** Đủ các đường chính:
- id thắng chữ khi chữ bị sửa thẳng;
- chữ có mà id trống;
- kiểm kê và quy cách theo id;
- điền đơn vị từ ĐMH;
- thêm đơn vị sau mã;
- đơn vị trùng khóa so;
- mã và đơn vị tạo cùng một lần lưu;
- hệ số hàng đang về và tồn đầu kỳ;
- không truy vấn thừa.

Còn thiếu hai bài:
- câu báo ở kiểm kê (P1);
- ĐỔI TÊN một đơn vị đang có làm mã có chữ trùng tên mới tự nối id (nhánh `session.dirty` + `_changed(obj, "name")` chưa có bài nào chạy).

## 1. Đã kiểm, đúng

- `resolve_stock_unit` chỉ đọc `stock_unit_id`, không còn đường dự phòng theo chữ. Các nơi gọi đều qua hàm này:
  - lưu phiếu, kiểm kê, ghi sổ;
  - `ensure_stock_unit`, `pack_spec`;
  - nhận hàng `goods_receipt/receiving_service.py`;
  - công cụ AI `draft_stock_doc`.

  Không còn nơi nào gọi kiểu bảng tra theo tên cũ.
- Luật 12 (`rules.py`), `incoming_split.stock_factors` và `opening_import` đọc đơn vị theo id. Vì vậy hai đường tính quy cách cho cùng một kết quả, kể cả khi chữ bị sửa thẳng.
- `_after_flush` dùng `session.new` / `session.dirty` và lịch sử thuộc tính. Ở sự kiện này hai thứ đó vẫn là trạng thái trước khi ghi, nên bắt đúng đơn vị mới và đơn vị đổi tên.
  - Lần lưu không có đơn vị mới hay đổi tên thì không truy vấn gì.
  - Nối theo đúng bảng tra (`order_by(Unit.id)`, đơn vị có trước thắng).
  - Đặt lại giá trị cho đối tượng đang nằm trong phiên.
- Màn *Mã chưa có đơn vị* (`unit_suggest._missing_products`) lọc theo `stock_unit_id IS NULL`, khớp với điều kiện Kho chặn. Mã có chữ mà thiếu id vẫn hiện ra để sửa.

## 2. Nên sửa

**N1. `ensure_stock_unit` tra đơn vị khác cách với bộ đồng bộ Sản phẩm.** (`stock/po_receipt_sync.py`, hàm `ensure_stock_unit`)
- Mã dùng `func.lower(Unit.name) == po_unit.lower()` rồi `.first()`, không xếp thứ tự.
- Ca sai:
  - SQLite không hạ chữ hoa có dấu, nên ĐMH ghi *THÙNG* sẽ không khớp đơn vị *Thùng*.
  - Danh mục có cả *Thùng* và *thùng* thì máy lấy đơn vị nào cũng được, tùy CSDL. Trong khi đó bộ đồng bộ chọn đơn vị có id nhỏ nhất.
- Gợi ý: tra bằng `normalize_name_key` giống `_build_lookup` (hoặc gọi thẳng bảng tra đó), hoặc ít nhất thêm `order_by(Unit.id)`.

**N2. Vài màn Kho vẫn hiện đơn vị theo chữ `product.unit`.**
- Các chỗ:
  - `stock_matrix.py` dòng ~180, ~796;
  - `item_detail.py` dòng ~405;
  - `item_flow.py` dòng ~105;
  - `report_controller.py` dòng ~259.
- Hệ quả: mã có chữ mà thiếu id (chữ không có trong danh mục) vẫn hiện đơn vị trên màn tồn. Trong khi đó lập phiếu báo *chưa có đơn vị tồn*, người dùng thấy hai nơi nói ngược nhau.
- Chỉ ảnh hưởng hiển thị. Nên đọc tên theo `stock_unit_id`, hoặc để trống khi id trống.

## 3. Ghi nhận

**G1. Có thể ghi đè chữ đơn vị cũ.** `ensure_stock_unit` gán id theo đơn vị ĐMH cho mã đang có chữ nhưng chữ không có trong danh mục. Khi đó bộ đồng bộ sẽ ghi đè chữ cũ bằng tên đơn vị ĐMH (id thắng).
- Mã cũ cũng ghi đè y như vậy (`product.unit = unit.name`), nên không phải lỗi mới.
- Docstring ghi *không ghi đè* thì chỉ đúng với mã chưa có chữ. Nên sửa câu cho đúng, hoặc bỏ qua mã đã có chữ để màn *Mã chưa có đơn vị* xử lý.

## 4. Rà lại bản sửa `eaab5ad53`

| Điểm | Sửa | Kết quả |
|---|---|---|
| P1 | `count_service` chỉ viết hoa chữ đầu (`message[:1].upper() + message[1:]`); bài kiểm so nguyên câu | Đóng |
| N1 | Hàm mới `po_receipt_sync.unit_by_name`: so bằng `normalize_name_key`, trùng khóa thì id nhỏ thắng, cùng luật bộ đồng bộ Sản phẩm. `ensure_stock_unit` và `stock_line_for` cùng dùng | Đóng. Hàm duyệt cả bảng đơn vị mỗi lần gọi; danh mục đơn vị chỉ vài chục dòng nên chấp nhận được |
| N2 | Năm chỗ hiện đơn vị chỉ khi mã có `stock_unit_id`; báo cáo tồn đọc tên theo id | Đóng. Bốn chỗ còn in chữ `product.unit` (có điều kiện id), báo cáo tồn in tên theo id; hai cách cho cùng kết quả vì bộ đồng bộ chép tên chuẩn vào chữ |
| G1 | Docstring `ensure_stock_unit` nói đúng: không đè id đã có, chữ không khớp danh mục thì id thắng | Đóng |
| Thiếu bài | Thêm bài đổi tên đơn vị nối id (nhánh `session.dirty`) và bài Lấy tồn sổ thiếu id | Đóng |

Đổi kèm: cột Excel màn *Mã chưa có đơn vị* đổi *Nhóm hàng* thành *Phân loại hàng*. Phần nhập lại chỉ đọc cột *Mã* và *Đơn vị chọn* nên tệp cũ vẫn nhập được.

Chạy lại trên SQLite ở đầu erp-v2 `c62bd59d7`: `test_kho_don_vi_ton_theo_id_cr810.py`, `test_bieu_do_bao_cao_kho_cr810.py`, `test_cong_cu_ai_kho_lap_nhap_cr810.py`, 40 bài đạt.
