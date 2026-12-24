# Phase 04: số tóm tắt trên thẻ đóng

Cỡ: **nhỏ**. Chờ: 03. Trạng thái: chờ. Tổng quan: [plan.md](plan.md).

## Số lấy ở đâu

| Thẻ | Nguồn |
|---|---|
| Tồn kho | Đã có: nhãn đầu trang gọi `useStockBalances` cùng tham số, đọc lại bộ nhớ đệm |
| Pháp lý | Đã có trên bản ghi: `legal_name`, `legal_status_label` |
| Định mức, Dùng trong sản phẩm, Lịch sử mua hàng, Mã nhà cung cấp, Tệp | **Chưa có**, cần một API |
| Lịch sử thay đổi | Không hiện số; đếm nhật ký tốn mà không giúp quyết định |

Không gọi các API danh sách để lấy `total`: năm lượt gọi cho thứ đang đóng, và riêng `/where-used` sẽ ghi dấu xem.

## API mới

`GET /api/products/{pid}/section-summary`, gác `product.read`, lấy mã qua `get_scoped`. Một lượt cho cả trang, số truy vấn cố định:

```json
{ "boms": {"total": 3, "active": 1}, "where_used": 4, "purchases": 12,
  "supplier_codes": {"total": 3, "pending": 1}, "files": 2 }
```

- `boms`, `where_used`: `null` khi thiếu `bom.read`. `supplier_codes`: `null` khi thiếu cả `bom.read` lẫn `supplier.read`. Đếm **sau** phạm vi của
  đúng khóa quyền mà danh sách dùng, để số khớp khi mở thẻ.
- `where_used` đếm dòng ở bản đang hiệu lực, cùng điều kiện với danh sách: tách hàm đếm trong `where_used_service.py`, hai nơi gọi chung.
- Chỉ trả số, không trả mã thành phần hay mã bản, nên **không** gọi `log_lines_views` / `log_detail_views`.

## Tệp

- Tạo `BE/product/section_summary_service.py`, `BE/product/section_summary_controller.py`; gắn router ở `backend/app/main.py`.
- Sửa `BE/bom/where_used_service.py` (tách hàm đếm).
- Tạo `SX/hooks/use-product-section-summary.ts`, `SX/utils/section-summary-text.ts` và bài kiểm; sửa `SX/config/product-detail-tabs.tsx`,
  `product-crud.tsx`, `FE/shared/constants/query-keys.ts`, `FE/shared/crud/types.ts` (chỗ nạp tóm tắt một lần cho trang).
- Tạo `test/backend/test_san_pham_tom_tat_the_<mã CR>.py`; dựng lại `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` bằng script.

## Bước làm

1. Viết service, controller có docstring tiếng Việt. Kiểm `EXPLAIN` trên MySQL cho năm câu đếm; các cột lọc đã có chỉ mục hoặc khóa duy nhất ở
   `tab_bom`, `tab_bom_line`, bảng cặp mã, `tab_file_link`; lịch sử mua hàng có `ix_ph_product_date`.
2. Hook giữ 60 giây, làm mới khi ghi định mức, cặp mã, tệp. Lỗi hoặc đang tải thì thẻ chỉ có tên, **không** hiện số 0.
3. Chữ tóm tắt phân biệt ba trạng thái: có số, *Chưa có*, không biết (để trống).

## Bài kiểm

- Gọi API khi mã có dòng nguyên liệu: không thêm dòng `formula_view` nào.
- Thiếu từng quyền thì đúng khóa `null`; phạm vi hẹp thì số bằng `total` của danh sách tương ứng.
- Số truy vấn không đổi khi 1 bản hay 50 bản; mã không tồn tại là 404.
- Giao diện: API lỗi vẫn mở được mọi thẻ; lập bản xong quay lại thì số đổi.

## Xong khi

Bảy thẻ (trừ Thông tin và Lịch sử thay đổi) có tóm tắt đúng quyền; số khớp bảng khi mở; trang mã chỉ thêm đúng một lượt gọi.

## Rủi ro

| Rủi ro | Mức | Giảm |
|---|---|---|
| Số lộ thông tin người thiếu quyền | thấp / cao | `null` theo quyền, có bài kiểm từng khóa |
| Số lệch với bảng | vừa | Dùng chung điều kiện lọc và phạm vi |
| Làm chậm trang mã | thấp | Gọi song song, không chặn vẽ, đo trước khi đẩy |
