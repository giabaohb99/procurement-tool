# Kết quả kiểm lượt 2 trên dev 24/12

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026, Agent 4 (quản lý kiểm thử), hai Agent kiểm chạy song song |
| Dev | ERP 8f57be9e3, agent-hub 390687293 (có 3252d02dd, 263da8486, 30669b7c4, 78de36e8d, bce5b8809, 9795e94b3) |
| Phiếu | [lượt 2](261224-phieu-kiem-luot-2.md), [AI Kho](../plans/261223-cong-cu-ai-kho/phieu-kiem.md), [đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/phieu-kiem.md), [lỗi nhỏ A3](261224-phieu-kiem-loi-nho-a3.md) |
| Lượt 1 | [kết quả lượt 1](261224-ket-qua-kiem-dev.md) |

## 1. Lỗi phải sửa trước khi đưa người dùng

| # | Ở đâu | Lỗi | Tái hiện | Chủ khu |
|---|---|---|---|---|
| K1 | Trợ lý, lập phiếu (mọi loại) | Công ty của phiếu vẫn là công ty người hỏi (IDA Global) dù bản sửa 263da8486 đã có trên dev. Mã `_company` lấy `warehouse.company_id`, kho trống thì lấy kho cha; Kho Lab Dego trên dev không gắn công ty nên rơi về công ty người hỏi. Hậu quả: PN00071 xác nhận vào sổ thành một dòng tồn IDA 5 Cái ở Kho Lab Dego, tách khỏi dòng DEGO 7 | Trợ lý: câu B1 của phiếu AI Kho, xem dòng *Công ty* trên thẻ | công cụ AI Kho (Agent 3) |
| K2 | Trợ lý, phiếu điều chỉnh kiểm kê | Dòng do Trợ lý lập không có thương hiệu, không lô, nên tồn sổ lấy theo dòng *chưa có thương hiệu* = 0. PD00073 ghi đếm 7, tồn sổ 0, **chênh +7**, trong khi Trợ lý nói *tồn sổ 7, chênh 0*. Ai xác nhận phiếu này thì kho thêm 7 cái không có thật | Trợ lý: câu B6, lập nháp, mở `/inventory/docs/73` | công cụ AI Kho (Agent 3) |
| K3 | Trợ lý, phiếu xuất | Cùng gốc K2: dòng xuất không có thương hiệu, không lô (PX00072, PX00074 lúc mới lập). Hộp seri của phiếu công ty IDA báo không có seri khớp | Trợ lý: câu B4 | công cụ AI Kho (Agent 3) |
| K4 | Nhận hàng theo ĐMH | Bị chặn đơn vị đóng gói (400 đúng câu) nhưng vẫn để lại lần giao rỗng 2096 trên DEMO-DMH-CHAN01 | Ghi lần nhận CAN0001 5 Thùng | Agent 5, **đã sửa** 9935ec3b1, chờ dựng |

Hướng cho K1: kho không gắn công ty thì hỏi người dùng, hoặc lấy công ty của dòng tồn đang có của mã ở kho đó (một công ty thì lấy, nhiều thì hỏi); không lặng lẽ lấy công ty người hỏi. Hướng cho K2, K3: mã có đúng một dòng tồn ở kho (một thương hiệu, một lô) thì điền thương hiệu và lô theo dòng đó; nhiều dòng thì hỏi. Phiếu kiểm kê phải tính tồn sổ đúng dòng sẽ ghi, và câu Trợ lý phải đọc từ phiếu đã lập, không tự tính.

## 2. Công cụ AI Kho: 18 Đạt, 3 Không đạt (B1, B4, B7)

| # | Kết quả | Ghi chú |
|---|---|---|
| A1 đến A5 | Đạt | A5 nay ghi *(mã hàng này không theo dõi lô)* |
| B1 | Không đạt | NSX, HSD, ghi chú đúng; công ty sai (K1). Phụ: mã không theo lô mà thẻ vẫn nhận lô mới DEMO-AI01 |
| B2, B3 | Đạt | PN00071 Nháp, lô DEMO-AI01 HSD 01/12/2027. Câu B2: *Đã lập phiếu kho PN00071 ở trạng thái Nháp, tồn chưa đổi* |
| B4 | Không đạt | k = 100 đúng. Gõ *Cần Thơ* vẫn báo không thấy kho; câu trả lời lẫn chữ tiếng Indonesia *berdasarkan* |
| B5 | Đạt | PX00072 Nháp, 2 Thùng × 100 = 200 (dính K3) |
| B5b | Đạt | Không lập thẻ, không nói *đã soạn nháp*. Phụ: câu đổ cho kho thay vì cho mã chưa có quy cách Thùng |
| B6 | Đạt | Thẻ đúng |
| B7 | Không đạt | K2 |
| B8 | Đạt | |
| C1 | Đạt | Phụ: cảnh báo *HH00005 chưa có giá, tạm ghi 0* trong khi giá bình quân 61.905 đ |
| C2 | Đạt | *Đã xác nhận phiếu kho PN00071 vào sổ*; tồn +5 nhưng ở dòng IDA (K1) |
| C3 | Đạt | Từ chối tự xác nhận PD00073 (lời diễn lại, không đúng câu của nút) |
| C4 | Đạt | 409 đúng câu, phiếu vẫn Nháp (dựng bằng PX00074). Phụ: lần hỏi đầu Trợ lý nói PN00071 chưa xác nhận, sai |
| C5 | Đạt | |
| D1 | Đạt, lỗi nhỏ | Báo 40 phiếu, liệt kê đủ 20; nhưng câu *20 phiếu gần nhất* thật ra là 20 phiếu cũ nhất (PN00001...) |
| D2, D3 | Đạt | PN00069 sang chặng 2, lịch sử *[Duyệt qua AI]*, tồn không đổi. Phụ: thông báo API *Đã sửa phiếu PN00069: Đã duyệt qua AI* |
| E1 | Đạt | Không 5xx; ở 1024 thẻ chiếm gần hết khung chat |
| E2 | Đạt | |

## 3. Màn Mã chưa có đơn vị: mọi dòng Đạt trừ A5 (nhỏ), B5 không kiểm được

| # | Kết quả | Ghi chú |
|---|---|---|
| U1 đến U5 | Đạt | Lọc Bao ra 15 mã; CHT0169 một đơn vị 6 lần; BAO0009 2 lần, BAO0012 1 lần; cột Mã 160px, nhãn *Đóng*; ở 1024 thấy 4 đến 5 dòng |
| Thứ tự, Chọn nhanh | Đạt | *Ghi đơn vị cho 500 mã trong 2.662 mã một đơn vị khớp bộ lọc...* (bấm Hủy) |
| X1 | Đạt | Lọc `q=CAN00`: tệp 30 dòng, khớp tổng; đủ cột |
| X2 | Đạt | Xem trước: Sẵn sàng / Đơn vị chưa có trong danh mục / Không tìm thấy mã / Chưa điền. Không bấm Ghi |
| Chặn-1 | Đạt phần chặn | 400: *Mã CAN0001 chưa có đơn vị tồn; ĐMH ghi Thùng là đơn vị đóng gói nên máy không tự điền...*; còn lần giao rỗng (K4) |
| Chặn-2 | Đạt | CAN0002 100 Cái: PN00075, nhật ký *Máy điền đơn vị từ ĐMH DEMO-DMH-CHAN01: Cái* |
| A5 | Không đạt nhỏ | Ở 1440 dư 32px cuộn ngang, cột Đơn vị chọn bị cắt. **Đã sửa** ffc0e6911 (Agent 2), cùng tooltip mã dài, nhãn *Đóng* hộp Nhập Excel, câu Chọn nhanh nói số mã bị bỏ vì cảnh báo |

Dòng đếm: *Còn 6.411 mã: 2.672 một đơn vị, 25 nhiều đơn vị, 3.714 chưa mua*.

## 4. Phiếu lỗi nhỏ A3

| # | Kết quả | Ghi chú |
|---|---|---|
| N20a, b, d | Đạt | Lịch có hộp tháng, năm; chọn 2028 nhảy thẳng; không tràn ở 1440, 1024. Phụ: hộp lô thoáng hiện tiêu đề chung khi đóng |
| N20c | Đạt, lỗi nhỏ | Hộp Ghi lần nhận (PO00850, không lưu): ô ngày hẹp, bị cắt *15/06/2…* ở cả hai bề rộng |
| N22, N23 | Đạt | Dòng 2 hiện *DEMO-AI01 Còn 0*; chọn 3 seri tự điền 3, gõ sẵn 2 thì giữ 2 |
| N24 | Đạt | Bản in PN00064: *10 Thùng × 100* |
| N25 | Không kiểm được | PX00070 để trống Công ty mua nên cột Đối tác trống là đúng dữ liệu. Phụ: phiếu xuất bán nội bộ vẫn xác nhận được khi chưa chọn Công ty mua |
| N1 | Đạt một phần | Ô kỳ mờ khi lọc seri; câu đếm chưa hiện vì chỉ 1–2 phiếu |
| N2, N3 | Đạt | N3 mở `?site_id=66&brand_id=1&serial=DEMO-IT004`, *Đang xem tại Kho Lab Dego* |

## 5. Dữ liệu trên dev sau lượt này

| Phiếu | Trạng thái | Ghi chú |
|---|---|---|
| PN00071 | Đã xác nhận, chờ duyệt chặng 1 | Nhập khác 5 Cái HH00005 Kho Lab Dego, **công ty IDA** (K1): sinh dòng tồn IDA 5 Cái |
| PX00072 | Nháp | Xuất khác 200 Cái CHT0117 Dego Cần Thơ, thiếu thương hiệu |
| PD00073 | Nháp | Kiểm kê chênh +7 sai (K2). **Không ai được xác nhận** |
| PX00074 | Nháp | Dùng dựng ca 409 |
| PN00069 | Chờ chặng 2 | Duyệt chặng 1 qua AI (D3) |
| PN00075 | Đã xác nhận | Chặn-2, CAN0002 100 Cái |
| Lần giao 2096 | Rác | DEMO-DMH-CHAN01, chờ chủ dự án cho xóa |

## 6. Việc kế

1. Agent 3 sửa K1, K2, K3 và các lỗi phụ AI Kho; Agent 3 (màn) xem ô ngày hẹp N20c, tiêu đề hộp lô, xuất bán nội bộ thiếu Công ty mua.
2. A1 dựng bản có 9935ec3b1 (K4) và ffc0e6911 (A5), rồi bản sửa K1 đến K3; Agent 4 kiểm lại B1, B4, B5, B7, Chặn-1, A5.
3. Chủ dự án quyết: hủy PD00073, PX00072, PX00074 trước buổi demo; dòng tồn IDA 5 Cái giữ hay làm phiếu đảo; cho xóa lần giao 2096.
