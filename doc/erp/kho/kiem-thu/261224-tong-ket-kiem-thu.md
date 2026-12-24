# Tổng kết kiểm thử Kho ngày 24/12/2026

Bản 0.2 · Người lập: Agent 4 (quản lý kiểm thử) · Bản dev cuối: ERP và agent-hub 3ee449b55 (build 17:27).
Luật chung cho mọi phiếu kiểm: [00-luat-chung-phieu-kiem.md](00-luat-chung-phieu-kiem.md).

## 1. Kết quả theo nghiệp vụ

| Nghiệp vụ | Kết quả | Lượt / nguồn | Còn mở |
|---|---|---|---|
| Màn **Mã chưa có đơn vị** (lọc, thứ tự, chọn nhanh, chi tiết một mã) | **Đạt** | Lượt 1: 26/27 đạt; lượt 2 và kiểm lại sau ffc0e6911: đạt hết | B5 không kiểm được (cần dữ liệu riêng). Lỗi U1 đến U5 đã sửa và kiểm đạt ở lượt 2 |
| Mã chưa có đơn vị: **xuất / nhập Excel** | **Đạt** | Lượt 2 X1 (tệp 30 dòng khớp lọc), X2 (xem trước đủ bốn trạng thái, không Ghi) | Không bấm Ghi trên dev; ghi thật để buổi demo |
| **Chặn tự điền đơn vị** khi ĐMH ghi đơn vị đóng gói | **Đạt** | Lượt 2: Chặn-1 trả 400 đúng câu; Chặn-2 tự điền Cái (PN00075). Kiểm lại 9935ec3b1: bị chặn không còn để lại lần giao rỗng | Không |
| **Chín lỗi nhỏ của Agent 3** (N1, N2, N3, N20, N22, N23, N24, N25 và ô ngày N20c) | **Đạt**, một dòng chưa kiểm được | Lượt 2; N20c sửa ở 879a4dcc2, đạt ở lượt 3, 4 | N25 không kiểm được (PX00070 để trống Công ty mua). N1 đạt một phần (câu đếm chưa hiện vì ít phiếu) |
| **Trợ lý AI Kho: tra cứu** (seri, tồn, lô) | **Đạt** | Lượt 1, 2 (A1 đến A5) | Không |
| **Trợ lý AI Kho: thẻ Lập phiếu nháp** (công ty, thương hiệu, lô, loại, đơn vị chứa) | **Đạt** | Sáu lượt; lượt 6 đạt hết (X1, X2, B1, C1) | Hai câu chữ của 1335187e0 đã đọc lại, đạt (mục 4). Nguồn *(công ty quản kho)* chưa kiểm được |
| Trợ lý AI Kho: **phiếu kiểm kê** (tồn sổ, chênh) | **Đạt** | Lượt 3 K2a, K2b: thẻ, phiếu và màn tồn khớp (đếm 7, tồn sổ 7, chênh 0) | Không |
| Trợ lý AI Kho: **thẻ dùng một lần** (R1) | **Đạt** | Lượt 4, 5 | Tải lại trang thì thẻ ở /assistant mất: giới hạn đã biết |
| Trợ lý AI Kho: **câu chat do máy dựng** | **Đạt** | Lượt 6: *Đây là đề xuất phiếu ..., CHƯA có phiếu nào...*; *Chưa lập được đề xuất...* | Không |
| Trợ lý AI Kho: **Xác nhận vào sổ** qua thẻ | Đạt ở lượt 2 (C1 đến C5) | Lượt 2 | Chưa kiểm lại sau các bản sửa thẻ (cần xác nhận phiếu thật) |
| Trợ lý AI Kho: **duyệt phiếu** qua Trợ lý (D2, D3) | Đạt phần duyệt ở lượt 2 (PN00069 sang chặng 2) | Lượt 2 | D3 câu thông báo *Đã duyệt phiếu kho X.*: **hoãn**, chờ tài khoản thứ hai |
| Trợ lý AI Kho: **danh sách chờ duyệt** (D1) | **Đạt** | Lượt 3: việc có hạn trước, việc không hạn mới trước | Không |
| Màn Trợ lý: **báo lỗi khi gửi hỏng** | **Đạt** | A1 kiểm T1 (trang /assistant) và T1b (bong bóng chat) | L4-4 (lỗi mạng cho bấm lại) chưa kiểm được trên dev |
| **Câu giá bình quân** luật 13 (R3) | **Đạt** | Lượt 4, 5: *giá bình quân hiện là 63.158 đ / Cái* | Câu hỏi chờ kế toán (lấy giá bình quân làm giá nhập) chưa làm |
| **Nhãn Đóng** ở hộp Kho (d055c1ec4, N6) | **Đạt** | Lượt 3, 4 | Không |
| **Bài HDSD Trợ lý Kho** (bài 21) | **Đạt** | Lượt 6 S1; Agent 3 sửa hai chỗ lệch ở 26874d6d0; Agent 2 gắn ảnh thứ sáu ở d2ec3ff66; đọc lại trên devhelp bản 3ee449b55 (mục 5) | Không |
| **Rà gộp cuối ngày** 9 commit việc nhỏ / vừa | **Đã sửa hết** R1 đến R5 | [biên bản](261224-bien-ban-ra-gop-cuoi-ngay.md); R1, R2, R3 kiểm đạt ở lượt 4 đến 6 | N1 hoãn cùng D3 |
| **Bộ soát tự động local** (`scripts/soat_kho_local.py`) | **Đạt** | Lần chạy đầy đủ: 158 trạng thái, 0 lỗi, 232 giây; sau khi đổi sang DB `procurement_local_devdata`: menu 1440 9/9 đạt | Không |

## 2. Việc hoãn

| Việc | Lý do | Chờ |
|---|---|---|
| D3: câu *Đã duyệt phiếu kho X.* khi duyệt qua Trợ lý | Phải xác nhận một phiếu thật; người lập không tự hủy được, tồn demo sẽ đổi | Tài khoản thứ hai cho buổi demo |
| N1: bấm lại thẻ Xác nhận vào sổ sau khi đã xác nhận | Cùng lý do D3 | Tài khoản thứ hai |
| N4: một số seri đã ra ở hai mã thì có link cho cả hai | Dev không có dữ liệu như vậy | Dữ liệu thật hoặc dựng dữ liệu DEMO |
| L4-4: lỗi mạng khi bấm thẻ thì cho bấm lại | Công cụ trình duyệt không ngắt mạng được | Bài kiểm vitest của Agent 2 đã che; gặp tự nhiên thì ghi |
| B5 (Mã chưa có đơn vị), N25 (cột Đối tác phiếu xuất bán nội bộ) | Thiếu dữ liệu phù hợp trên dev | Dữ liệu thật |

## 3. Dữ liệu thử còn trên dev

| Dữ liệu | Trạng thái | Ghi chú |
|---|---|---|
| PN00071 | Đã xác nhận, chờ duyệt | Nhập khác 5 Cái HH00005 Kho Lab Dego, công ty IDA (lỗi K1 lượt 2). Sinh dòng tồn IDA 5 Cái. Để nguyên theo A1; người lập không tự hủy được |
| PN00067 | Đã xác nhận; bị duyệt nhầm chặng 1 lúc 15:51 (lượt 4) | Phiếu chạy thử của DEMO-DMH-NM03, không thuộc nhóm để dành demo. A1 quyết để nguyên |
| PN00069 | Chờ chặng 2 | Duyệt chặng 1 qua Trợ lý ở lượt 2 |
| PN00075 | Đã xác nhận | Chặn-2, CAN0002 100 Cái Dego Cần Thơ |
| Phiếu nháp thử | Đã xóa | PX00072, PD00073, PX00074 (lượt 2); PX00076, PD00077, PN00078 (lượt 3); PX00079, PC00080, PN00081 (lượt 4); PX00082 (lượt 5); PX00083 (lượt 6). Lần giao rỗng 2096 cũng đã xóa |
| Đơn vị Cái của CAN0003, CAN0027, CAN0028 | Đã ghi (lượt 1, dòng F) | A1 bảo để nguyên |
| Trần câu hỏi Trợ lý trên dev | 500 câu / người / ngày | Nâng từ 50 (chủ dự án gật trong phiên A1) |
| Nhóm để dành demo | Còn nguyên | DEMO-DMH-QC01, TM02, NM01, NM02 (Chờ nhận), lô DEMO-L11, L12, seri DEMO-IC001 đến 010, PD00035, PX00036 |

## 4. Đọc lại hai câu chữ 1335187e0 trên bản cuối

**Đạt** (ERP 3af0ca892, 17:05 đến 17:07, không lập phiếu). Chi tiết ở [kết quả lượt 6](261224-ket-qua-kiem-luot-6.md) mục 5:

- Nói IDA: dòng Công ty *DEGO Holding (lấy theo tồn ở kho)*, giả định *...; bạn nói IDA Global nhưng công ty đó không có tồn mã này ở kho.*
- Không nói công ty: *DEGO Holding (lấy theo tồn ở kho)*.
- Nói DEGO: *DEGO Holding (người dùng nói)*.
- Nguồn *(công ty quản kho)* chưa kiểm được vì không có sẵn kho gắn công ty.

## 5. Đọc lại bài 21 và hỏi Trợ lý trên bản 3ee449b55

Bản dev dựng 17:27, ERP và agent-hub cùng 3ee449b55; seed_help_kho 22 bài, nạp lại chỉ mục 280/280. Chỉ đọc, không bấm nút ghi nào.

| Dòng | Kết quả | Ghi chú |
|---|---|---|
| Bài *Kho — Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI* trên devhelp: lời 26874d6d0 | **Đạt** | Có đủ câu *bạn nói IDA nhưng công ty đó không có tồn mã này ở kho*, câu ba nguồn dòng Công ty *(người dùng nói), (công ty quản kho) hoặc (lấy theo tồn ở kho)*, và câu *thẻ thu lại thành một thanh có dấu tích ... và nút Mở phiếu* |
| Ảnh thứ sáu (d2ec3ff66) | **Đạt** | Bài có sáu ảnh, cả sáu tải được; ảnh `tro-ly-the-da-lap.webp` (481 điểm ảnh ngang) đứng sau ảnh thẻ Lập phiếu nháp, chú thích *Sau khi bấm Lập phiếu nháp: thẻ thay bằng dòng Đã lập phiếu kho PX00083 ...* |
| Hỏi Trợ lý một câu tra cứu: *seri DEMO-IT004 đang ở đâu?* | **Đạt** | Trả lời: mã ICARE Chanh Trà Xanh 500ml, đang ở Kho Lab Dego, trạng thái Trong kho, phiếu nhập gần nhất PN00069 ngày 23/12. Không có thẻ, không lập phiếu |

## 6. Bài học trong ngày

- Phiếu kiểm không được bảo bấm một nút khi chưa đối chiếu nút đó làm gì. Nút Duyệt phiếu kho duyệt ngay khi bấm (CN-KHO-24), và lượt 4 đã duyệt nhầm PN00067 vì phiếu kiểm viết *mở hộp duyệt*. Đã thêm luật chung có danh sách cấm bấm.
- Bản dev có thể đổi giữa lượt: kiểm mã build trước khi ghi kết quả. Bản sửa đẩy sau giờ dựng thì đưa sang lượt sau.
- Khung trình duyệt có trần 9 tab: trước mỗi lượt đóng tab kiểm cũ của mình.
- Trần câu hỏi Trợ lý trên dev từng chặn cả một lượt (429). Chạy nhiều lượt trong ngày thì kiểm trần trước.
