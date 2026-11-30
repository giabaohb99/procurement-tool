# CÂU HỎI KHO 1 — HIỆN TRẠNG VÀ QUYẾT ĐỊNH CẤU TRÚC

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Cách trả lời và ý nghĩa các loại câu (H, T, S, Q, R, D): xem [`README.md`](README.md). Số trong ngoặc *(0.1: ...)* là số câu ở bản phụ lục cũ, để tra ngược.

## 2H. Hiện trạng: ai quản kho, hàng đi thế nào

| # | Câu hỏi |
|---|---|
| H1 | **Ai quản tồn kho chính?** Sổ nào đang được coi là số đúng khi có chênh lệch: sổ Drive của phòng Sản xuất, Misa nội bộ, hay biên bản của NCC? |
| H2 | **Có kho tổng không?** Hàng của DEGO nằm ở những đâu: kho DEGO, kho tại từng NCC gia công, kho thành phẩm của thương hiệu? Kho nào do người của DEGO giữ, kho nào do NCC giữ? |
| H3 | **Nhập kho:** hàng mua về thì ai nhận, căn cứ chứng từ nào, ghi vào sổ nào, lúc nào? Hàng NCC giao thẳng cho NCC gia công (không qua kho DEGO) ghi thế nào? |
| H4 | **Xuất kho:** xuất cho sản xuất dựa trên đơn hay trên BĐM? Ai lập phiếu, ai duyệt? Xác nhận quy tắc *xuất nội bộ khi NCC có thành phẩm*. (0.1: C7) |
| H5 | **Lưu chuyển kho:** chuyển giữa kho DEGO và kho NCC, giữa các NCC, giữa các thương hiệu diễn ra thế nào; trường hợp chỉ chuyển số liệu (hàng không di chuyển) có cần phiếu in không? (0.1: C24) |
| H6 | **Đối chiếu:** đang đối chiếu tồn với NCC theo chu kỳ nào (tuần, tháng, theo đơn), ngày chốt số, NCC không gửi báo cáo thì làm thế nào? DEGO có cử người đếm tại kho NCC không? (0.1: C16, C17) |

## 2S. Câu quyết định cấu trúc

| # | Khu vực | Câu hỏi | Phương án | Đề xuất |
|---|---|---|---|---|
| S1 | Tồn đếm theo chiều nào | Tồn theo Kho + Mã hàng, hay Kho + **Thương hiệu** + Mã hàng như sổ hiện tại? Thương hiệu trên sổ kho có ứng một – một với pháp nhân không; việc gom DEGO AGROCHEM, DEGO, BAMBOO về IDA ở sổ BTP là cố định hay tạm thời? (0.1: A3, C2) | A: Kho + Mã. B: Kho + Thương hiệu + Mã. | B, vì sổ hiện tại và phí lưu kho đều theo thương hiệu |
| S2 | Lô và hạn dùng | NL, BTP, thành phẩm có bắt buộc số lô, ngày sản xuất, hạn dùng, kết quả Lab không; VTBB có cần lô không (nhãn in theo đợt)? Có xuất lô hết hạn trước không? Cảnh báo trước hạn bao nhiêu ngày (báo cáo ghi 90)? (0.1: A1, C22) | A: mọi loại hàng theo lô. B: chỉ NL, BTP, thành phẩm theo lô; VTBB không. | B |
| S3 | Hàng lỗi | Mỗi NCC một kho lỗi riêng như danh mục, hay dùng trạng thái *lỗi* trong cùng kho? Các kho lỗi ghi *Bổ sung kho sau* đã có mã Misa chưa? (0.1: C15) | A: kho lỗi riêng. B: trạng thái trong cùng kho. | B |
| S4 | Sổ nội bộ và sổ thuế | ERP giữ cả tồn nội bộ lẫn tồn thuế, hay chỉ giữ tồn nội bộ còn tồn thuế vẫn ở Misa? (0.1: A2, C1) | A: chỉ sổ nội bộ, thêm ô *đủ tồn thuế* do kế toán tích. B: hai sổ. | A |
| S5 | Hai góc nhìn tồn BTP | Tồn theo Sản xuất và theo Kinh doanh (chênh do đóng tối ưu thể tích): giữ cả hai hay một? Sổ nào là gốc đối chiếu với NCC? Phần chênh hạch toán ra sao? (0.1: A4, C21) | A: một sổ (Sản xuất), góc nhìn Kinh doanh là báo cáo quy đổi. B: hai sổ. | A |
| S6 | Thời điểm hàng là của DEGO | Thành phẩm nằm tại kho NCC sau sản xuất tính là tồn của DEGO từ ngày nào (ngày NCC báo có hàng hay ngày nhận hóa đơn)? Kho thành phẩm do phòng Sản xuất hay kho Dr.Xanh quản trên ERP? (0.1: C23) | A: ngày NCC báo có hàng. B: ngày nhận hóa đơn. | Cần phòng Sản xuất và kế toán cùng chốt |
| S7 | Loại giao dịch và tồn có thể sản xuất | Ba nguồn ghi ba cách: (a) tồn thực tế = đầu kỳ + nhập − xuất, tồn tạm tính riêng; (b) tồn thực tế + tồn tạm; (c) tồn − xuất tạm − đơn chờ xuất. (0.1: A5, C3) | Chọn (a), (b) hoặc (c) | (c), hiển thị đủ ba thành phần |
| S8 | Xuất âm kho | Chặn cứng hay chỉ cảnh báo? (0.1: C6) | A: chặn xuất thực tế, cho giữ hàng vượt tồn khi có người duyệt. B: chỉ cảnh báo. | A |
| S9 | Giá tồn | Bình quân gia quyền cả kỳ, bình quân sau mỗi lần nhập, hay trung bình cộng các lần nhập? Tính theo từng kho, từng thương hiệu hay gộp? Giá nhập trước hay sau VAT, có gồm vận chuyển không? (0.1: A5, C4, C5) | A: bình quân sau mỗi lần nhập, giá chưa VAT cộng chi phí thu mua phân bổ. B: cách khác. | A, để khớp cách ERP Thu mua đang tính |
