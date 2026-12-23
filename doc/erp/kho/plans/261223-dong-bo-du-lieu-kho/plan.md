# KHO: MÀN ĐỒNG BỘ DỮ LIỆU KHO

| | |
|---|---|
| Bản | 0.1 (bản phác, chờ chủ dự án duyệt; chưa có người rà độc lập) |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Gác (chủ dự án quyết 23/12/2026: chưa làm màn này) |
| Trạng thái kế hoạch | gác |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án chốt 23/12/2026: số tồn cũ trên prod bỏ, không chuyển sang Kho mới; dữ liệu kho có một chức năng đồng bộ riêng |

## 1. Mục đích

- Kho mới bắt đầu từ 0, không kéo số tồn cũ của prod sang. Số cũ do máy tự cộng theo lần nhận của Thu mua từ lúc chưa có Kho nên
  không dùng được.
- Người phụ trách kho tự đưa dữ liệu vào bằng một màn, không cần chạy script trên máy chủ.
- Chạy lại nhiều lần không cộng đôi, sai thì gỡ được cả lượt.
- **Không sửa gì của Thu mua**: đơn mua, lần nhận, công nợ, lịch sử giá giữ nguyên.

## 2. Hai nguồn số liệu

| Nguồn | Dùng khi | Đã có sẵn |
|---|---|---|
| Tệp tồn đầu: kho, mã, số lượng, lô, hạn dùng | Mở kho: số đếm thật tại ngày chốt | Script `import_stock_opening.py`, ra phiếu nháp *Nhập tồn ban đầu* |
| Lần nhận trên đơn mua, **sau** ngày chốt | Bù các lần nhận từ ngày chốt tới lúc Kho chạy | Nút *Ghi vào sổ kho* cho từng lần giao |

Ví dụ: Dego Cần Thơ đếm tồn hết ngày 31/12, mã THC0004 có 500 Cái. Ngày 02/01 Thu mua ghi nhận 200 Cái. Ngày 05/01 chạy đồng bộ:
tệp đưa vào 500, lần nhận 02/01 đưa thêm 200, sổ kho ra 700. Lần nhận ngày 28/12 không lấy, vì đã nằm trong 500.

## 3. Màn làm việc

Kho, Thiết lập, *Đồng bộ dữ liệu*. Bốn bước:

1. Chọn kho và ngày chốt.
2. Tải tệp tồn đầu (có tệp mẫu). Có thể bỏ qua nếu kho chưa có hàng.
3. Xem trước, **chưa ghi gì**: số dòng đưa vào được; dòng lỗi kèm lý do (mã chưa có, chưa khai đơn vị, chưa có hệ số quy đổi, kho lạ).
   Tải danh sách lỗi về Excel để sửa.
4. Bấm ghi: máy lập phiếu **nháp**, người có quyền xác nhận mới vào sổ.

Mỗi lượt có một dòng lịch sử: ai chạy, lúc nào, kho nào, bao nhiêu phiếu. *Gỡ lượt này*: xóa phiếu nháp, hủy phiếu đã xác nhận.
Hàng đã xuất tiếp thì báo rõ phiếu nào vướng, không gỡ nửa chừng.

## 4. Luật

- Mỗi lần nhận chỉ vào sổ một lần; lượt sau chỉ lấy phần chưa có.
- Mỗi kho và công ty chỉ một phiếu tồn đầu đã xác nhận, như luật đang có.
- Dòng lỗi thì bỏ riêng dòng đó, các dòng khác vẫn vào.
- Lần nhận đổi ra đơn vị tồn theo [thiết kế quy đổi đơn vị](../261223-quy-doi-don-vi-tinh/plan.md). Đợt 1 của thiết kế đó phải xong
  trước, vì hiện máy đọc lần nhận theo đơn vị vận chuyển.
- Chỉ quản lý kho chạy được.

## 5. Số tồn cũ trên prod

Đọc ngày 23/12/2026: `tab_inventory` 592 dòng, `tab_inventory_move` 959 dòng, đều sinh từ 959 lần nhận của Thu mua.

Kho mới dùng sổ riêng nên chỉ cần **không chuyển** các dòng này. Có xóa hẳn hai bảng hay không thì hỏi chủ dự án lúc phát hành, sau khi
sao lưu. Lần nhận (`tab_goods_receipt`), công nợ và lịch sử mua **không thuộc phần bỏ**.

## 6. Thứ tự làm

Quy đổi đơn vị đợt 1, rồi màn đồng bộ này, rồi mới đưa Kho lên prod.
