# Biên bản rà bộ phiếu kiểm toàn Kho (00 đến 07)

Bản 0.1, 25/12/2026, Agent 4 rà bộ phiếu kiểm Agent 6 viết (e4079bea5), đối chiếu tên nút và công thức với mã erp-v2.

## Kết luận: ĐẠT CÓ SỬA, sửa hai dòng rồi chạy được

Thứ tự đợt A đến D, chuỗi số CHT0117 và điều kiện K1 đến K5 hợp lý. Có hai chỗ phải sửa trước khi chạy, ba chỗ nhỏ.

## Ba điểm Agent 6 nhờ xem

| Điểm | Kết quả |
|---|---|
| Khối CẤM BẤM thêm *Sao chép, Lập lại từ phiếu này, Lấy tồn sổ của kho, Lưu và kiểm tồn, Ghim* | Đúng. Cả năm nhãn có thật trong `frontend-v2/src/modules/inventory`, đều là nút ghi |
| Nút được bấm ở phiếu 3 (*Lưu và kiểm tồn, Lưu nháp, Xác nhận xuất, Xác nhận, Đồng ý xác nhận, Nhận hàng, Xác nhận nhận hàng, Lấy tồn sổ của kho*) | Đủ, tên khớp mã. Thêm một lưu ý ở điểm n1 |
| Công thức KB03 ở phiếu 6 dòng R3 | Đúng với mã (`backend/app/modules/stock/report_service.py`, đoạn tính `closing`): Đầu kỳ + Nhập mua + Nhập khác - Xuất cho sản xuất - Xuất khác + Chuyển đến - Chuyển đi + Điều chỉnh. *Trong đó hao hụt* chỉ cộng từ phiếu xuất có loại hao hụt, đã nằm trong cột xuất. Tổng 3.650 của THC0004 gồm 30 lỗi, khớp vì ô *Tình trạng hàng* để trống thì gộp mọi ngăn |

## Phải sửa

| # | Phiếu | Điểm | Sửa |
|---|---|---|---|
| P1 | 3, mục *Mục đích* | Ghi *Chạy trước phiếu 1*, ngược với phiếu tổng (đợt B, sau phiếu 1) và với chính câu sau (cần 480 Cái vừa nhận, số A, L) | Đổi thành *Chạy sau phiếu 1* |
| P2 | 3, dòng C10 | **Lấy tồn sổ của kho** ở Kho Lab Dego lập phiếu kiểm kê nháp thứ hai trên cùng kho với PD00035 (để dành cho bước 8 của kịch bản demo). Máy thêm dòng cho mọi mã đang có hàng, gồm HH00005 có seri DEMO-IT004 đến 010. Để nguyên tới buổi demo thì danh sách có hai phiếu kiểm kê nháp ở Kho Lab, người xem dễ nhầm | Ghi chú phiếu *[DEMO] kiểm toàn Kho lượt N*; thêm vào mục *Trả về*: Điều phối hủy phiếu này trước buổi demo. Không gõ gì vào dòng có seri, lô để dành |

## Nhỏ

| # | Phiếu | Điểm |
|---|---|---|
| n1 | 3 | Nút đầu phiếu đổi tên theo trạng thái: có sửa chưa lưu là *Lưu và kiểm tồn*, không sửa gì là *Kiểm tồn* (`stock-doc-detail-page.tsx:964`). Ghi cả hai tên để người chạy khỏi báo *không thấy nút* |
| n2 | 6, dòng R3 | Khi *Một dòng là* đặt *Theo mã* hoặc *Mã Misa*, chuyển giữa hai kho trong cùng nhóm tự trừ nhau, nên cột Chuyển đến, Chuyển đi có thể bằng 0. Không phải lỗi; ghi một câu kẻo người chạy báo nhầm |
| n3 | 00 | Lượt 7 ghi trên CAN0002 ở Dego Cần Thơ, không chạm chuỗi CHT0117. Giữ luật không chạy song song cũng được, nhưng nếu thiếu thời gian thì đợt C, D chạy được trong lúc lượt 7 chạy |

## Bộ soát tự động local cùng ngày

Chạy hết 158 trạng thái ở 1440 và 1024 (sau khi vá lỗi báo Đạt giả): 150 đạt, 8 lỗi, chỉ là hai lỗi giao diện nhỏ, đã báo Agent 2:

- Màn Mã chưa có đơn vị: tiêu đề cột *Phân loại hàng* bị cắt chữ, cả hai bề rộng.
- Chi tiết phiếu kho nháp, ô Quy cách: nút *Nhập theo đơn vị khác* tràn ra ngoài ô (nằm ở phần bảng phải cuộn ngang mới thấy).

Hai lỗi này trùng với phiếu 2 và phiếu 7; người chạy gặp thì ghi *đã biết*, không tính chặn demo.
