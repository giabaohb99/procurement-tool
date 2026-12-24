# Rà mã đơn vị tồn theo id (0fe85b6fa) so với plan bản 0.3

| | |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 3 (rà chéo, Agent 5 nhờ) |
| Mã rà | `0fe85b6fa` (Agent 5, gộp `6a70ea4bd`): `product/sync_rules.py`, `stock/doc_service.py`, `count_service.py`, `posting_service.py`, `po_receipt_sync.py`, `incoming_split.py`, `rules.py`, `opening_import.py`, `assistant/tools/stock_tool.py`; bài `test_kho_don_vi_ton_theo_id_cr810.py` |
| So với | [plan.md](plan.md) bản 0.3 mục 3 |
| Cách rà | Đọc diff. Tìm mọi nơi còn gọi `resolve_stock_unit`, `_unit_map` và còn đọc chữ `product.unit`. Chạy lại 94 bài trên SQLite ở đầu erp-v2 hiện tại (bài mới, bài lập phiếu nhập, công cụ AI Kho đọc và lập Nháp, quy đổi đợt 2), đều đạt |
| Kết luận | **Đạt.** Không có điểm phải sửa; 2 điểm nên sửa, 1 điểm ghi nhận |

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
