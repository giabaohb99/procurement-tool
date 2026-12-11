# Đợt 1 Kho, phần kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp | Cấp số CR khi bắt đầu lập trình |

Thuộc [kế hoạch đợt 1](plan.md). Danh sách đầy đủ nằm ở [tài liệu nghiệm thu](../../tai-lieu-ky-thuat/03-nghiem-thu.md) (112 tình huống). Bảng dưới là các kịch bản chính để Điều phối thử tay.

## Các kịch bản sẽ có, theo đúng việc hằng ngày của Điều phối

| # | Kịch bản | Kết quả mong đợi |
|---|---|---|
| 1 | Hàng mua về kho của nơi gia công: lập phiếu nhập từ đơn mua hàng, chọn thương hiệu, xác nhận | Tồn tăng đúng kho, đúng thương hiệu; giá lấy từ đơn |
| 2 | Hàng về chưa kiểm, rồi kiểm đạt một phần, lỗi một phần | Ba số tách riêng: chờ kiểm, dùng được, lỗi |
| 3 | Xuất hao hụt, xuất cho tặng, xuất hủy | Tồn giảm; báo cáo hao hụt có số |
| 4 | Xuất nhiều hơn số đang có | Bị chặn, câu báo nêu tồn hiện có và lượng cần |
| 5 | Chuyển kho giữa hai nơi gia công; chuyển hàng giữa hai thương hiệu | Bên giao giảm, bên nhận tăng, giá trị giữ nguyên |
| 6 | Hủy một phiếu đã xác nhận | Tồn và giá trị về đúng như trước; phiếu cũ còn dấu vết |
| 7 | Nhập phiếu có ngày của tuần trước làm tồn âm ở giữa | Bị chặn |
| 8 | Chốt sổ tháng rồi nhập phiếu có ngày trong tháng đó | Bị chặn |
| 9 | Tồn xuống dưới mức tối thiểu | Có cảnh báo và số đề xuất đặt |
| 10 | Đơn mua hàng bị sửa số lượng sau khi đã lập phiếu nhập | Báo cáo so lệch hiện dòng đó |
| 11 | Hai tuần chạy song song với sheet ở kho thử | Tồn hai bên khớp theo kho, thương hiệu, mã |
