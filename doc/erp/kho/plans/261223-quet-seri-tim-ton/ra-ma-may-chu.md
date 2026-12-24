# Rà mã máy chủ quét seri tìm tồn (mục 2 và mục 4)

| Bản | Ngày | Người rà | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 23/12/2026 | Agent 4 | Rà xong: không lỗi chặn, 1 lỗi nên sửa (M1), 3 điểm nhỏ | bao-CR-810 |

Mã rà: erp-v2 6a72fb544 (mục 2) và 22bc5b6c8 (mục 4) của Agent 5, so với `plan.md` bản 0.4 (mục 2, 4, 5 R1–R7). Giao diện của
Agent 2 chưa đẩy, rà sau.

## 1. Kết quả

| Chỗ | Kết quả | Ghi chú |
|---|---|---|
| R1 một số ở hai mã | Đạt | `matched_items` trả mọi cặp (mã, thương hiệu); có bài `test_seri_chua_co_thuong_hieu_va_cung_so_o_hai_ma` |
| R2 tra một lần | Đạt | `with_serial_hits` tra ở `build_lookup`, `build_total_matrix`, `build_site_matrix`; `_kpi` gửi `_serial_hits` rỗng nên không tra; `sub_rows` của chi tiết mã không tra |
| R3 seri đã ra | Đạt (máy chủ) | Thương hiệu lấy từ dòng phiếu gần nhất là đúng: `serial_posting` xóa cả `brand_id` khi seri ra (`_PLACE`). Câu báo *Seri X đã ra khỏi kho* khi bảng trống thì máy chủ không trả cờ: giao diện tự gọi `GET /api/stock/serials?q=X` (đã đủ) |
| R4 lọc `brand_id` | Đạt | `_kpi`, `_ledger_query`, `transit_lines`, `_period_expense` (theo `StockDocLine.brand_id`), `/items/{code}/flow` |
| R5 *đã ra* chỉ ở Kho tổng | Đạt | `serial_left_qty` null khi xem một kho, đúng như plan 0.4 |
| R6 gộp dải | Đạt | `compact_ranges` chỉ gộp số liền nhau, đúng độ rộng như `expand_range` (*IT009 → IT010*, *SN-9 → SN-10*), tối đa 3 dải kèm `more` |
| R7 lọc `serial` ở bảng phiếu | Đạt | Lấy dòng phiếu theo `serial_id` (nháp chưa có `serial_id` nên không lọt), bỏ giới hạn kỳ, tính Tồn sau trên mọi dòng sổ rồi mới lọc; phiếu hủy có seri chép từ phiếu gốc nên hiện, đúng ý *lịch sử vào ra của một cái* |
| `has_serials` | Đạt | Một câu `EXISTS` theo `product_id` |

Điểm Agent 5 tự chọn:

- **So seri bằng `LIKE` không ký tự đại diện, rồi so lại `serial_key`:** chấp nhận. `_`, `%` đã thoát (có bài `A%1`, `A_1`), `LIKE`
  không đầu `%` đi được chỉ mục `ix_tab_stock_serial_serial_no`. So lại bằng `serial_key` chỉ thu hẹp tập MySQL trả về, không mở
  rộng, nên không lệch với MySQL.
- **S3 đọc các số seri Trong kho theo ô thay vì `GROUP BY`:** chấp nhận. Muốn gộp dải thì phải có đủ các số; câu đã lọc `product_id`,
  `status` trước. Vài nghìn seri một mã là vài nghìn chuỗi ngắn, sắp xếp trong Python không đáng kể. Khi một mã lên hàng chục nghìn
  seri Trong kho thì mới cần tính lại (ví dụ dải tính ở MySQL).
- **Lọc `serial` gồm cả phiếu hủy, Tồn sau tính trên mọi dòng:** đúng R7. Lúc lọc thì đọc mọi dòng sổ của mã (không giới hạn kỳ),
  chỉ khi có `serial`.
- **`serial_left_qty` null khi xem một kho:** đúng R5.

## 2. Lỗi

| Số | Mức | Lỗi | Cách thấy | Sửa |
|---|---|---|---|---|
| M1 | Nên sửa | Khóa nội bộ `_serial_hits` lấy được từ đường dẫn: `_params` chép nguyên `query_params`, `with_serial_hits` thấy có khóa thì giữ, `_match_product` làm `(mã, thương hiệu) in "x"` nên lỗi `TypeError`, máy trả 500 | Bài tạm: `GET /api/stock/lookup`, `/total-matrix`, `/items/{code}` kèm `?q=QS-1&_serial_hits=x` đều ra 500 (đã xóa bài tạm). Không lộ dữ liệu, chỉ người có `stock.read` tự làm lỗi | `with_serial_hits` luôn ghi đè trừ khi giá trị là `set`; hoặc `_params` bỏ các khóa bắt đầu bằng `_`. Thêm một bài kiểm |

Không có lỗi chặn.

## 3. Điểm nhỏ (không chặn)

1. **Tử số S2 lớn hơn mẫu số được:** `serial_in_stock_qty` đếm seri Trong kho ở mọi kho con, kể cả ngăn Chờ hủy và hàng giữ hộ,
   còn ô tồn (`on_hand`) chỉ cộng Dùng được, Chờ kiểm, Lỗi. Seri nằm ở ngăn Chờ hủy thì ô có thể ghi *6 / 5*. Nên lọc tử số cùng
   các ngăn với ô tồn, hoặc giao diện ghi rõ.
2. `out_count` lọc `brand_id=0` bằng nối ngoài: seri đã ra mà không có `last_doc_line_id` cũng tính là *chưa có thương hiệu*. Thực
   tế seri đã ra luôn có dòng phiếu, nên chỉ là chỗ cần biết.
3. `has_serials` không theo phạm vi: người chỉ thấy một công ty vẫn thấy các chỗ seri (số 0) nếu mã có seri ở công ty khác. Chỉ lộ
   việc *mã này có quản lý seri*, chấp nhận.

## 4. Đã chạy

- `test/backend/test_quet_seri_tim_ton_cr810.py`: **18 passed** (SQLite, container api, erp-v2 22bc5b6c8). MySQL không chạy lại.
- Bài tạm M1: 3 failed đúng như mô tả (500), đã xóa.
- Không chạy trên dev, không ghi DB.
