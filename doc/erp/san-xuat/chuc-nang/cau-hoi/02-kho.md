# CÂU HỎI PHẦN KHO

| | |
|---|---|
| Bản | 0.3 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận; gửi sau khi phần Sản phẩm có trả lời |
| CR liên quan | — |

## Mục lục

1. [Ai quản kho, kho nằm ở đâu](#1-ai-quản-kho-kho-nằm-ở-đâu)
2. [Nhập, xuất, lưu chuyển](#2-nhập-xuất-lưu-chuyển)
3. [Tồn kho đếm theo gì](#3-tồn-kho-đếm-theo-gì)
4. [Sổ nội bộ, sổ thuế](#4-sổ-nội-bộ-sổ-thuế)
5. [Tồn có thể sản xuất, xuất âm](#5-tồn-có-thể-sản-xuất-xuất-âm)
6. [Giá tồn](#6-giá-tồn)
7. [Hao hụt và đối chiếu với nhà cung cấp](#7-hao-hụt-và-đối-chiếu-với-nhà-cung-cấp)
8. [Duyệt phiếu, chốt kỳ, mức tồn](#8-duyệt-phiếu-chốt-kỳ-mức-tồn)
9. [Dữ liệu ban đầu](#9-dữ-liệu-ban-đầu)

Mục 1 đến 6 cần trả lời trước khi thiết kế. Mục 7 đến 9 trả lời sau cũng được.

## 1. Ai quản kho, kho nằm ở đâu

- **1.1** Ai quản tồn kho chính? Khi lệch số thì sổ nào được coi là đúng: sổ Drive của phòng Sản xuất, Misa nội bộ, hay biên bản của
  nhà cung cấp?
- **1.2** Có kho tổng không? Hàng của DEGO nằm ở những đâu: kho DEGO, kho tại từng nhà cung cấp gia công, kho thành phẩm của thương hiệu?
- **1.3** Kho nào do người của DEGO giữ, kho nào do nhà cung cấp giữ?
- **1.4** Kho thành phẩm do phòng Sản xuất hay kho Dr.Xanh quản?
- **1.5** Thành phẩm nằm tại kho nhà cung cấp tính là tồn của DEGO từ ngày nào: ngày họ báo có hàng hay ngày nhận hóa đơn?
- **1.6** `KHO SX_VTBB` là kho gì? *Agri Future* và *kho nhà cung cấp AGRIFUTURE* có gộp không? Nhà cung cấp chưa có kho (ví dụ Việt
  Thắng) thì bổ sung thế nào?

## 2. Nhập, xuất, lưu chuyển

- **2.1** Nhập kho: ai nhận, căn cứ chứng từ nào, ghi vào sổ nào, lúc nào?
- **2.2** Hàng nhà cung cấp giao thẳng cho đơn vị gia công (không qua kho DEGO) ghi thế nào?
- **2.3** Xuất cho sản xuất dựa trên đơn hay trên định mức? Ai lập phiếu, ai duyệt?
- **2.4** Quy tắc *xuất nội bộ khi nhà cung cấp có thành phẩm* có đúng không? Số nhận về kho DEGO khác số họ báo thì trừ vật tư theo số nào?
- **2.5** Chuyển giữa kho DEGO và kho nhà cung cấp, giữa các nhà cung cấp, giữa các thương hiệu diễn ra thế nào?
- **2.6** Chuyển chỉ trên số liệu (hàng không di chuyển) có cần phiếu in không? Xuất bán nội bộ giữa thương hiệu thì ai quyết giá?
- **2.7** Dư vật tư sau một đơn: để lại kho nhà cung cấp cho đơn sau hay họ xuất trả?
- **2.8** Một đơn có thể giao thành phẩm hơn 3 lần không (sổ đang giới hạn 3)?
- **2.9** Mẫu Lab cộng thêm khi xuất: quy tắc chung là gì (vật tư bao bì cộng theo số mẫu, bán thành phẩm cộng cố định 1)?
- **2.10** Hàng cho tặng nhập kho ghi giá 0 hay giá ước tính?

## 3. Tồn kho đếm theo gì

- **3.1** Tồn theo Kho + Mã hàng, hay Kho + Thương hiệu + Mã hàng như sổ hiện tại?
- **3.2** Thương hiệu trên sổ kho có ứng một – một với pháp nhân không? Việc gom DEGO AGROCHEM, DEGO, BAMBOO về IDA là cố định hay tạm?
- **3.3** Nguyên liệu, bán thành phẩm, thành phẩm có bắt buộc số lô, ngày sản xuất, hạn dùng không? Vật tư bao bì có cần lô không?
- **3.4** Có xuất lô hết hạn trước không? Cảnh báo trước hạn bao nhiêu ngày?
- **3.5** Hàng lỗi: mỗi nhà cung cấp một kho lỗi riêng, hay là trạng thái *lỗi* trong cùng kho?
- **3.6** Loại vật tư bao bì suy từ ba ký tự đầu của mã có còn dùng không? Mã `VT0` và mã lạ xếp vào đâu?

## 4. Sổ nội bộ, sổ thuế

- **4.1** ERP giữ cả tồn nội bộ và tồn thuế, hay chỉ tồn nội bộ còn tồn thuế vẫn ở Misa?
- **4.2** Tồn bán thành phẩm theo Sản xuất và theo Kinh doanh (chênh do đóng tối ưu thể tích): giữ cả hai hay một?
- **4.3** Sổ nào là gốc để đối chiếu với nhà cung cấp? Phần chênh hạch toán ra sao?

## 5. Tồn có thể sản xuất, xuất âm

- **5.1** Tồn có thể sản xuất tính theo cách nào: (a) đầu kỳ + nhập − xuất, tồn tạm tính riêng; (b) tồn thực tế + tồn tạm;
  (c) tồn − xuất tạm − đơn chờ xuất?
- **5.2** Xuất âm kho: chặn cứng hay chỉ cảnh báo? Có cho giữ hàng vượt tồn khi có người duyệt không?

## 6. Giá tồn

- **6.1** Giá tồn tính bình quân cả kỳ, bình quân sau mỗi lần nhập, hay trung bình cộng các lần nhập?
- **6.2** Tính theo từng kho, từng thương hiệu hay gộp?
- **6.3** Giá nhập kho trước hay sau VAT, có gồm vận chuyển không?

## 7. Hao hụt và đối chiếu với nhà cung cấp

- **7.1** Định mức hao hụt đang có bốn nguồn (theo nhà cung cấp, theo loại vật tư, mặc định 2%, điều khoản hợp đồng). Nguồn nào dùng
  để cấn trừ?
- **7.2** Tỷ lệ hao hụt tính trên số lượng nhập hay giá trị xuất?
- **7.3** Vật tư dùng vượt định mức ghi nhận theo từng đơn hay khi đối chiếu cuối tháng?
- **7.4** Đối chiếu tồn với nhà cung cấp theo tuần, tháng hay theo đơn? Ngày chốt số? Họ không gửi báo cáo thì làm thế nào?
- **7.5** DEGO có cử người đếm tại kho nhà cung cấp không? Chu kỳ, ai đếm, ai duyệt chênh lệch?
- **7.6** Phí lưu kho: nhà cung cấp nào tính, cách tính, phân bổ về thương hiệu theo tiêu chí nào?

## 8. Duyệt phiếu, chốt kỳ, mức tồn

- **8.1** Loại phiếu kho nào QLSX duyệt, loại nào cần thêm Kinh doanh hoặc kế toán? Có hạn mức giá trị không?
- **8.2** Có khóa sổ kho theo tháng không, ai được mở lại?
- **8.3** Mức tồn tối thiểu và lượng mua tối thiểu đặt theo mã + kho, hay mã + kho + thương hiệu? Ngưỡng 500 / 200 ở sổ nguyên liệu /
  bán thành phẩm có bỏ không?

## 9. Dữ liệu ban đầu

- **9.1** Số dư đầu kỳ khi lên ERP: lấy tại ngày nào, nguồn nào là chuẩn, có đơn giá đầu kỳ cho vật tư bao bì không?
- **9.2** Danh sách kho đang dùng kèm mã Misa và thủ kho từng kho.
- **9.3** Mẫu *Biên bản xác nhận tồn kho cuối kỳ* và *Biên bản kiểm tra và giải trình chênh lệch*.
- **9.4** Cột xuất vật tư bao bì: hướng dẫn ghi AF, AG, AH, AI nhưng sheet đặt ở AG, AH, AI, AJ. Bản nào đúng?
- **9.5** Hai tệp xuất nhập tồn đánh số 1. và 2. (đã nhận tệp 3. và 4.): xin gửi bổ sung.
