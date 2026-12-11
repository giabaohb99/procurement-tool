# Đợt 1 Kho, phần dữ liệu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp | Cấp số CR khi bắt đầu lập trình |

Thuộc [kế hoạch đợt 1](plan.md). Cột, kiểu, khóa, luật của từng bảng **không chép lại ở đây**: nằm ở
[cơ sở dữ liệu sổ kho](../../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) mục 4 đến 7.

## 1. Bảng của đợt 1

| # | Bảng | Việc | Mục trong thiết kế |
|---|---|---|---|
| 1 | `tab_warehouse` (thêm 10 cột) | Danh mục kho, kho tổng và kho con | 4.1 |
| 2 | `tab_stock_reason` | Lý do nhập, xuất, chuyển, điều chỉnh | 4.2 |
| 3 | `tab_stock_lot` | Lô và hạn dùng | 4.3 |
| 4 | `tab_stock_doc` | Đầu phiếu kho | 4.4 |
| 5 | `tab_stock_doc_line` | Dòng phiếu kho | 4.5 |
| 6 | `tab_stock_ledger` | Sổ kho, chỉ ghi thêm | 4.6 |
| 7 | `tab_stock_balance` | Tồn hiện tại | 4.7 |
| 8 | `tab_stock_period` | Chốt sổ tháng theo kho | 4.8 |
| 9 | `tab_stock_level` | Mức tồn tối thiểu, lượng đặt tối thiểu | 4.9 |
| 10 | `tab_stock_doc_seq` | Bộ đếm số phiếu chính thức | 4.13 |

Bốn bảng còn lại của thiết kế (giữ hàng, hao hụt cho phép, đối chiếu) **không tạo ở đợt này**.

## 2. Migration

| Việc | Ghi chú |
|---|---|
| Không chờ phần Sản phẩm | Migration của Kho tạo luôn bảng thương hiệu `tab_product_brand` và khai bộ mã `StockCondition`; đơn vị tồn tạm đọc từ cột `unit` của mã (mục 12 của thiết kế) |
| Một migration cho 9 bảng mới, bảng thương hiệu và 10 cột của kho | Sinh bằng Alembic; kiểm tay ba thứ Alembic hay bỏ sót: cột sinh, ràng buộc `CHECK`, khóa duy nhất có cột sinh |
| Bộ mã | `WarehouseType`, `StockDocType`, `StockDocStatus`, `StockOwner`, `StockSourceType`, `StockReportGroup`, `StockPeriodStatus`; `StockCondition` (Kho khai, phần Sản phẩm dùng lại) |
| Dữ liệu nạp trong migration | Bộ loại nhập xuất ban đầu (mục 4.2 của thiết kế), nạp bằng mã Python để chữ tiếng Việt không hỏng |
| Điền lùi | Kho đang có: loại để 0, cờ sổ mới để tắt. Không tự bật cho kho nào |

## 3. Dữ liệu nạp sau khi có bảng

| Dữ liệu | Cách nạp | Nguồn |
|---|---|---|
| Loại kho, nơi gia công, công ty của từng kho | Sửa trên màn danh mục kho | Phòng cung cấp (mục 8 của kế hoạch) |
| Số tồn ban đầu của kho thử | Script đọc tệp Excel theo mẫu, tạo **phiếu nhập đầu kỳ nháp**; người phụ trách xem rồi xác nhận | Phòng cung cấp |
| Mức tồn tối thiểu | Nhập Excel theo mẫu | Sheet THÔNG TIN |

## 4. Chạy thử trước khi lập trình

Trên database thử của phần Sản phẩm: dựng 9 bảng, viết hàm xác nhận phiếu, chạy các ví dụ ở mục 6.3
của thiết kế, thử hai phiếu xác nhận cùng lúc. Kết quả ghi vào mục 15 của tài liệu thiết kế.
