# KHO: LÔ, HẠN DÙNG VÀ SỐ SERI

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 21/12/2026 |
| Người phụ trách | Agent 5 (A1 Điều phối giao) |
| Trạng thái | Nháp thiết kế, chưa lập trình |
| Trạng thái kế hoạch | chờ rà: A1 cho một agent khác rà so với mã nguồn, rồi trình chủ dự án |
| CR liên quan | bao-CR-810 (Kho) |
| Thiết kế | [08 Lô, hạn dùng và số seri](../../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) |
| Nguồn | Chủ dự án chốt lô, hạn dùng, seri là phần làm đầu tiên trong nhóm chức năng còn thiếu; biên bản [chấm 122 tình huống](../../kiem-thu/261221-cham-122-tinh-huong-nghiem-thu.md) NT-59, NT-60, NT-72 |

## 1. Mục đích

Thủ kho ghi được lô, ngày sản xuất, hạn dùng, số seri ngay lúc nhận; xuất thì máy gợi ý lô hết hạn trước; mỗi lô giữ giá riêng;
tra được một số seri đang ở đâu, đã xuất cho ai. Hàng không quản lô không bị hỏi thêm gì. Chi tiết người dùng làm gì ở mục 3
tệp 08.

## 2. Chia đợt

Hai đợt, đợt L1 dùng được ngay không cần L2.

### Đợt L1: lô và hạn dùng

| Bước | Việc | Chủ | Xong khi |
|---|---|---|---|
| L1.0 | Viết bài kiểm trước: NT-59, NT-60, NT-72, luật L1 đến L4, tách theo hạn gần trước (120 + 130), mã không quản lô không đổi | Backend | Bài đỏ đúng chỗ thiếu |
| L1.1 | Migration: `tab_stock_lot` thêm `is_auto_no`, `first_receipt_date` | Backend | `alembic heads` một đầu |
| L1.2 | `lot_service.py`: tìm hoặc tạo lô, tự điền hạn từ `shelf_life_days`, tự đặt số `L<ngày>`; ba đường `/api/stock/lots` | Backend | Bài L1.0 phần lô xanh |
| L1.3 | `doc_service`: dòng tăng tồn trống lô thì tự đặt lô (L1); dòng giảm tồn trống lô thì tách theo hạn gần trước (L2); `rules.py` thêm L3, L4 | Backend | Bài luật xanh, bộ bài phiếu kho cũ vẫn xanh |
| L1.4 | Nhận hàng ĐMH: `ReceiptIn.lots`, `record_receipt` tách dòng phiếu nhập theo lô | Backend | NT-59, NT-60 xanh |
| L1.5 | Ô chọn mã của Kho trả `track_lot`, `shelf_life_days`; màn sản phẩm có khối Kho | Backend + giao diện | Bật cờ trên màn, ô Lô hiện ở phiếu |
| L1.6 | Giao diện: khối Lô ở hộp *Ghi lần nhận*; ô Lô sửa được ở phiếu nhập; hộp chọn lô xếp hạn gần trước ở phiếu xuất, chuyển | Giao diện | vitest + soát 1440 và 1024 |
| L1.7 | Màn *Lô và hạn dùng* (dựa KB05) + chi tiết lô sửa được | Giao diện | Sửa lô máy đặt tạm thành số thật |
| L1.8 | Kiểm kê hiện cột Lô, thêm dòng lô lạ | Cả hai | Bài kiểm kê theo lô xanh |
| L1.9 | Nạp tồn đầu kỳ đọc ba cột lô của mẫu B | Backend | Chạy thử chế độ chỉ in ra đúng lô |
| L1.10 | Trang in có cột lô, hạn dùng khi có | Giao diện | So mẫu in tệp 04 |
| L1.11 | HDSD: bài *Nhập và xuất hàng có lô, hạn dùng*; sinh lại tệp 09; ghi sổ | Tài liệu | `kiem_tai_lieu` không lỗi mới |

### Đợt L2: số seri

| Bước | Việc | Chủ | Xong khi |
|---|---|---|---|
| L2.0 | Bài kiểm trước: S1 đến S7, hủy phiếu trả seri về chỗ cũ, đi đường giữ seri, đếm seri trong kho không vượt tồn | Backend | Bài đỏ đúng chỗ thiếu |
| L2.1 | Migration: `tab_product.track_serial`, `tab_stock_serial`, `tab_stock_serial_line`; enum `StockSerialStatus` + `gen_status_ts` | Backend | `alembic heads` một đầu |
| L2.2 | `serial_service.py`: tách chữ dán, sinh dải số, kiểm trùng; đường `/api/stock/serials` (parse, tìm, lịch sử) | Backend | Bài tách và dải số xanh |
| L2.3 | Lưu dòng phiếu với `serial_nos`; `posting_service` đổi chỗ seri cùng giao dịch, hủy phiếu trả về `prev_snapshot` | Backend | Bài S1 đến S7 xanh |
| L2.4 | Nhận hàng ĐMH nhận `serial_nos`; đi đường chuyển trạng thái *Đang đi đường* | Backend | Bài nhận và đi đường xanh |
| L2.5 | Giao diện: hộp Số seri (dán, quét, dải số), hộp chọn seri khi xuất, màn *Số seri* + lịch sử | Giao diện | Quét thử bằng bàn phím (Enter sau mỗi số) |
| L2.6 | Nạp tồn đầu kỳ đọc cột số seri; kiểm kê theo seri để sau | Backend | Chạy thử chế độ chỉ in |
| L2.7 | HDSD bài *Số seri*; sinh lại 09; ghi sổ | Tài liệu | `kiem_tai_lieu` không lỗi mới |

## 3. Thứ tự và phụ thuộc

- L1.1 → L1.2 → (L1.3, L1.4 song song) → L1.6. L1.5 làm song song với L1.2.
- L1.7 đến L1.10 làm song song sau L1.3.
- L2 bắt đầu khi L1.3 xong (L2 dùng lô trên dòng phiếu đã có).
- Chạm cùng tệp với người khác: `stock-doc-line-fields.tsx`, `doc_service.py`, `rules.py`, `posting_service.py` là tệp chung;
  fetch và gộp trước khi sửa, báo A1 khi giữ tệp lâu.

## 4. Việc để sau, câu chưa chốt

Xem mục 9 và mục 10 tệp 08. Ba câu Q1 đến Q3 đều có mặc định nên không chặn lập trình.

## 5. Tiến độ

| Ngày | Việc |
|---|---|
| 21/12/2026 | Bản 0.1 thiết kế + kế hoạch; chờ rà so với mã nguồn |
