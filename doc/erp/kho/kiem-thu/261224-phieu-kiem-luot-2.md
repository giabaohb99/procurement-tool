# Phiếu kiểm lượt 2 trên dev 24/12: kiểm lại sau sửa

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) |
| Lượt 1 | [kết quả kiểm dev](261224-ket-qua-kiem-dev.md), dev 5c146f647 |
| Bản sửa | C1 3252d02dd, lỗi nhỏ AI Kho 263da8486 (Agent 3); U1 đến U3 máy chủ 30669b7c4 (Agent 5); U1, U4, U5 giao diện 78de36e8d (Agent 2); đợt lỗi nhỏ A3 (phiếu riêng) |
| Môi trường | dev do A1 dựng; ghi mã commit dev vào bảng kết quả. Luật dữ liệu như hai phiếu lượt 1 |
| Ghi đơn vị | **KHÔNG bấm Ghi** ở màn Mã chưa có đơn vị (chờ chủ dự án trả lời Agent 2). Nhập Excel chỉ tới bước xem trước |

Chạy theo thứ tự: phần 1 (Trợ lý) và phần 2 (màn đơn vị) giao hai Agent song song; phần 3 [phiếu lỗi nhỏ A3](261224-phieu-kiem-loi-nho-a3.md)
chạy sau phần 1 vì N22 cần lô DEMO-AI01 do B2, C2 tạo.

## 1. Công cụ AI Kho: chạy lại theo [phiếu AI Kho](../plans/261223-cong-cu-ai-kho/phieu-kiem.md)

Chạy lại toàn bộ phiếu (A1 đến E2). Các dòng phải thấy khác lượt 1:

| # | Phải thấy gì thêm |
|---|---|
| A5 | Không còn chữ kỹ thuật *track_lot*; thay bằng nhãn lời thường (theo dõi lô hay không) |
| B1 | Thẻ có NSX 01/12/2026, HSD 01/12/2027 của lô DEMO-AI01; công ty là công ty quản Kho Lab Dego (DEGO HOLDING), không phải công ty người dùng; dòng kho kèm tên kho vật lý; ghi chú đúng lời người dùng *[DEMO] kiểm AI* |
| B2, B5, B7 | Không còn 500. Ra phiếu Nháp, câu báo đủ, link Mở phiếu. Ghi nguyên văn câu B2 |
| B4 | Gõ *Dego Cần Thơ* hoặc *Cần Thơ* đều nhận ra kho |
| B5b | Câu báo nói rõ chưa có phiếu nháp, mã chưa có quy cách Thùng; không nói *đã soạn nháp* |
| C1 đến C4 | Kiểm được. Ghi nguyên văn câu C2, C3, C4. C4: thẻ cũ mất khi tải lại trang, nên làm trong cùng một lần mở trang: hỏi xác nhận phiếu B5 để ra thẻ, sửa phiếu đó ở tab khác, quay lại bấm thẻ |
| D3 | Duyệt PN00069 (phiếu DEMO chạy thử) chặng 1 qua thẻ; phiếu sang chặng kế, tồn không đổi. Ghi nguyên văn |
| D1 | Ghi lại câu số phiếu chờ và số dòng liệt kê (lượt 1: báo 38, hiển thị 20, liệt kê 10) |

## 2. Màn Mã chưa có đơn vị: kiểm lại theo [phiếu đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/phieu-kiem.md)

Chạy lại A, B, C, D, E, G (bỏ F). Các dòng phải thấy khác lượt 1:

| # | Phải thấy gì |
|---|---|
| U1 | Ô lọc Phân loại hàng có Bao, Bồn, Can, Chai, ICARE; chọn Bao ra 15 mã (hoặc gần đó) |
| U2 | CHT0169 thuộc *Một đơn vị*, Cái, 6 lần mua; không còn dòng *Cá́i* |
| U3 | BAO0009 lý do ghi 2 lần mua; BAO0012 ghi 1 lần; popup không còn hai dòng trùng ngày, số lượng, NCC |
| U4 | Ở 1440 cột Mã rộng, mã dài như 01RR0035V3 không bị cắt; lúc tải không hiện cột *ID*; hai ô lọc hiện ngay; nút đóng popup đọc là *Đóng*; câu một lần mua không có chữ *đều* (nếu Agent 5 đã sửa) |
| U5 | Ở 1024 thấy ít nhất 5 dòng bảng không cần cuộn trang; dòng đếm nằm ở mô tả đầu trang |
| Thứ tự | Mã có gợi ý đứng trước mã chưa mua lần nào (ba1436613) |
| Chọn nhanh | Hộp xác nhận Ghi sau Chọn nhanh nói rõ *đã chọn N trong M mã khớp bộ lọc* (00a6ff489). Mở hộp rồi bấm **Hủy**, không Ghi |
| X1 | **Xuất Excel**: chủ dự án đã cho tải tệp từ dev. Tệp tải về có cột Mã, Tên, Phân loại hàng, Đơn vị gợi ý, Đơn vị chọn; số dòng khớp bộ lọc đang xem (thử với bộ lọc `q=CAN00`). Tệp để trong một thư mục mới riêng, đọc xong thì xóa |
| X2 | **Nhập Excel**: sửa tệp X1 (2 dòng điền Đơn vị chọn *Cái*, 1 dòng điền đơn vị không có trong danh mục, 1 dòng mã không tồn tại), tải lên. Bảng xem trước ghi đúng từng dòng (hợp lệ / lỗi kèm lý do). **Không bấm Ghi**, đóng hộp. Không có công cụ tải tệp lên thì ghi *Không kiểm được* |

## 3. Phiếu lỗi nhỏ A3

Chạy trọn [phiếu lỗi nhỏ A3](261224-phieu-kiem-loi-nho-a3.md) sau phần 1.
