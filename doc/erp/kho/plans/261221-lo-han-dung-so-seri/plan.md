# KHO: LÔ, HẠN DÙNG VÀ SỐ SERI

| | |
|---|---|
| Bản | 0.2 (sửa theo [biên bản rà](../../kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md)) |
| Ngày | 21/12/2026 |
| Người phụ trách | Agent 5 (A1 Điều phối giao) |
| Trạng thái | Nháp thiết kế, chưa lập trình |
| Trạng thái kế hoạch | Chờ chủ dự án duyệt (A1 trình), rồi lập trình đợt L1 |
| CR liên quan | bao-CR-810 (Kho) |
| Thiết kế | [08 Lô, hạn dùng và số seri](../../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) bản 0.2 |
| Nguồn | Chủ dự án chốt lô, hạn dùng, seri là phần làm đầu tiên trong nhóm chức năng còn thiếu. Biên bản [chấm 122 tình huống](../../kiem-thu/261221-cham-122-tinh-huong-nghiem-thu.md): NT-59, NT-60, NT-72 |

## 1. Mục đích

Đợt L1 cho thủ kho làm bốn việc:
- ghi lô, ngày sản xuất, hạn dùng ngay lúc nhận;
- khi xuất, để máy chọn lô hết hạn trước (đổi được);
- giữ giá riêng cho mỗi lô;
- xem và sửa lô ở KB05.

Hàng không quản lô không bị hỏi thêm gì. Đợt L2 (số seri) để sau, đến khi có mã thật cần seri.

## 2. Đợt L1: lô và hạn dùng

| Bước | Việc | Chủ | Xong khi |
|---|---|---|---|
| L1.0 | Sửa tệp 01 mục 4.3 theo 08 mục 11.2 (hai dòng luật). Viết bài kiểm trước theo 08 mục 9 | Backend | Bài đỏ đúng chỗ thiếu |
| L1.1 | Migration: `tab_stock_lot.is_auto_no`, `tab_stock_doc_line.lot_source`. Thêm enum `LotSource` ở `core/stock_codes.py`, chạy `gen_status_ts` | Backend | `alembic heads` một đầu |
| L1.2 | `stock/lot_service.py`: `ensure_lots` (chuẩn hóa số lô, giao dịch ngắn, bắt trùng khóa); ba đường `/api/stock/lots` với quyền theo 08 mục 8.4 | Backend | Bài tìm hoặc tạo, bài hai người cùng tạo xanh |
| L1.3 | Máy đặt lô: `assign_auto_lots` trong `_post_once`, trước `_build_legs`, trùng khóa thì `_Retry`; xem trước chỉ báo. Luật 41, 42; thêm câu cho luật 7 | Backend | Bài máy đặt lô xanh; không cảnh báo phải bấm |
| L1.4 | Máy chọn lô: `fill_lots_by_expiry` cuối `create_doc`, `update_doc`; `_LINE_FIELDS` thêm `lot_source`; dòng có `ref_line_id` lấy lô dòng gốc | Backend | Ví dụ 40 + 120 + 90 đúng; bộ bài phiếu kho cũ vẫn xanh |
| L1.5 | Nhận hàng ĐMH: `ReceiptIn.lots`, bước 1b trong `record_receipt`, `_create_receipt_doc` nhiều dòng, `summarize_deliveries` gom theo phiếu, `correct_receipt` sửa từng lô, `receiving_serializer` trả cờ lô | Backend | NT-59, NT-60 và ba bài màn Nhận hàng xanh |
| L1.6 | `/api/stock/balances` thêm `exp_date`, `is_auto_no`, `order=expiry`. KB05 nối ngoài, ba lọc, dòng *Chưa có lô* | Backend | NT-72 xanh |
| L1.7 | Kiểm kê: dòng lô lạ điền giá bình quân. Nạp tồn đầu kỳ: ba cột lô, tạo lô ở `apply_opening` | Backend | Bài kiểm kê lô lạ xanh; chạy thử chế độ chỉ in ra đúng lô |
| L1.8 | Giao diện: ô sửa `track_lot`, `shelf_life_days` ở màn sản phẩm; khối Lô ở hộp *Ghi lần nhận*, *Sửa số nhận*; ô Lô và hộp chọn lô ở dòng phiếu; chi tiết lô từ KB05 | Giao diện | vitest; soát 1440 và 1024 trên dev |
| L1.9 | Trang in có cột lô, hạn dùng khi có | Giao diện | So mẫu in tệp 04 |
| L1.10 | Script chỉ in danh sách mã ứng viên bật quản lô (Q1); người quản mã bật cờ **trước** khi nạp tồn đầu kỳ | Backend + A1 | Danh sách gửi người quản mã |
| L1.11 | HDSD: bài *Nhập và xuất hàng có lô, hạn dùng*; sinh lại tệp 09; ghi sổ | Tài liệu | `kiem_tai_lieu` không lỗi mới |

## 3. Thứ tự và phụ thuộc

- L1.0 → L1.1 → L1.2 → (L1.3, L1.4, L1.5 song song) → L1.6, L1.7 → L1.8 → L1.9, L1.11.
- L1.10 làm bất cứ lúc nào trước khi nạp tồn đầu kỳ.
- Các tệp sau là tệp chung: `doc_service.py`, `posting_service.py`, `rules.py`, `receiving_service.py`, `po_receipt_sync.py`,
  `stock-doc-line-fields.tsx`. Fetch và gộp trước khi sửa; giữ tệp lâu thì báo A1.

## 4. Đợt L2: số seri, để sau

Phác thảo và ba việc phải giải trước (C3, C3b, C3c) ở 08 mục 10. Mở L2 khi có mã cần seri. Lúc đó viết lại kế hoạch L2 theo luật
bốn cổng.

## 5. Việc để sau, câu chưa chốt

08 mục 11. Ba câu Q1 đến Q3 đều có mặc định, không chặn lập trình.

## 6. Tiến độ

| Ngày | Việc |
|---|---|
| 21/12/2026 | Bản 0.1 thiết kế và kế hoạch |
| 21/12/2026 | Rà độc lập: *sửa rồi lập trình* (3 lỗi chặn, 14 điểm nên sửa). Bản 0.2: sửa đủ, L1 chi tiết, L2 để sau |
