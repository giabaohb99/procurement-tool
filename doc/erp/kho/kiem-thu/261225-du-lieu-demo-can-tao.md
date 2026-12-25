# Dữ liệu DEMO cần tạo trên dev cho các ca chưa kiểm được

Bản 0.1, 25/12/2026, Agent 4 (quản lý kiểm thử). Người tạo: **A1** (chỉ A1 ghi dữ liệu dev). Agent kiểm chỉ đọc sau khi A1 báo xong.

## 1. Hiện trạng dev (đọc 25/12, chỉ đọc, qua container api)

| Câu hỏi | Kết quả |
|---|---|
| Số seri trùng nhau ở hai mã | **0**. Cả dev có 27 seri trên 2 mã: NAP0070 (17, DEMO-HUY1 đến DEMO-SN010), HH00005 (10, DEMO-IT001 đến DEMO-IT010) |
| Phiếu kho có *Công ty mua* (counter_company_id) | **0** phiếu |
| Mã chưa có đơn vị tồn mà chữ ĐVT không khớp danh mục Đơn vị tính | **0** mã |
| Công ty đang có tồn | DEGO, IDA |

Vì vậy N4, N25, B5 không thể kiểm bằng dữ liệu đang có. L4-4 không cần dữ liệu mà cần ngắt mạng.

## 2. Dữ liệu cần tạo

Mọi phiếu ghi chú *[DEMO] dữ liệu kiểm N4 / N25 / B5*. Không dùng seri DEMO-IC001 đến 010, DEMO-SN001 đến 010, DEMO-IT001 đến 010 (để dành demo).

| Ca | Cần kiểm gì | Dữ liệu A1 tạo | Agent kiểm đọc ở đâu |
|---|---|---|---|
| **N4** | Một số seri **đã ra** ở hai mã thì khối báo seri ở ô tìm Tồn kho có link cho **cả hai mã** (biên bản 24/12 N4: `left-serial-notice.tsx` chỉ lấy dòng đầu) | Một số seri mới, ví dụ **DEMO-N4-01**, ghi ở hai mã có theo dõi seri: (1) Nhập khác 1 Cái NAP0070 seri DEMO-N4-01 rồi Xuất khác đúng seri đó; (2) Nhập khác 1 Cái HH00005 seri DEMO-N4-01 rồi Xuất khác đúng seri đó. Xác nhận cả bốn phiếu. Tồn hai mã sau cùng không đổi (vào 1, ra 1) | Màn Tồn kho, ô tìm gõ DEMO-N4-01: khối *seri đã ra* phải có link tới NAP0070 **và** HH00005. Chỉ có một link là lỗi N4 còn (chủ: Agent 2) |
| **N25** | Lịch sử seri, cột *Đối tác* của phiếu xuất bán nội bộ ghi công ty bên kia | Một phiếu **Xuất bán nội bộ** của DEGO, chọn **Công ty mua = IDA**, 1 Cái NAP0070 kèm một seri mới (ví dụ **DEMO-N25-01**, nhập khác trước rồi mới bán). Xác nhận phiếu | Chi tiết mã NAP0070 › lịch sử seri DEMO-N25-01: cột Đối tác ghi IDA. Phụ: xem phiếu bán nội bộ có sinh phiếu nhập ở phía IDA không, ghi lại |
| **B5** (màn Mã chưa có đơn vị) | Mã có chữ ĐVT không khớp danh mục hiện dòng *chữ đang ghi: X, chưa khớp danh mục* | Một mã DEMO ở danh mục Sản phẩm, ví dụ **DEMO-B5-01**, ô ĐVT chữ là *Hũ 50g* (không có trong danh mục Đơn vị tính), **để trống đơn vị tồn**. Nếu màn Sản phẩm bắt chọn đơn vị trong danh mục thì thử nhập Excel; vẫn không được thì báo Agent 4: ca này chỉ có ở dữ liệu cũ, đổi B5 thành *không cần kiểm trên dev* | Kho › Mã chưa có đơn vị, tìm DEMO-B5-01: có dòng chữ trên. **CHỈ NHÌN, KHÔNG BẤM** Ghi đơn vị |
| **L4-4** | Bấm Lập phiếu nháp gặp đứt mạng thì thẻ cho bấm lại | Không cần dữ liệu. Công cụ trình duyệt của agent không ngắt được mạng | Giữ bài vitest của Agent 2 (71674ad42, phần lỗi mạng của thẻ Lập phiếu nháp đã rà đạt). Gặp lỗi mạng tự nhiên ở lượt nào thì ghi. Đề nghị A1 đóng ca này |

## 3. Sau khi kiểm

- N4, N25: A1 quyết giữ hay hủy các phiếu. Phiếu đã xác nhận chỉ hủy bằng tài khoản không phải người lập.
- B5: mã DEMO-B5-01 xóa được nếu chưa có phiếu nào.
- Kết quả ghi vào bảng lượt kiểm kế tiếp và [tổng kết](261224-tong-ket-kiem-thu.md) mục 2.
