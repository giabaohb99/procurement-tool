# Chạy thử nghiệp vụ phiếu kho trên máy local (bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | A1 Điều phối (Agent 2 chạy thử) | Nháp | bao-CR-810 |

Lượt chạy thử đóng vai người dùng thật trên máy local (màn `http://localhost:8083`, API trong container `api`, cơ sở dữ liệu
local), nhánh `erp-v2` bản 2.33.1. Mục đích: tìm lỗi nghiệp vụ mà bài kiểm tự động bỏ sót. Không đụng dev, prod.

## Mục lục

1. [Cách chạy và dữ liệu thử](#1-cách-chạy-và-dữ-liệu-thử)
2. [Kết quả từng kịch bản](#2-kết-quả-từng-kịch-bản)
3. [Danh sách lỗi](#3-danh-sách-lỗi)
4. [Chỗ màn rối, chữ khó hiểu, phải bấm nhiều](#4-chỗ-màn-rối-chữ-khó-hiểu-phải-bấm-nhiều)
5. [Câu hỏi cho chủ dự án](#5-câu-hỏi-cho-chủ-dự-án)
6. [Phiếu và dữ liệu thử đã tạo, cần dọn](#6-phiếu-và-dữ-liệu-thử-đã-tạo-cần-dọn)

## 1. Cách chạy và dữ liệu thử

- **Kho**: kho vật lý *Kho Lab Dego* (id 19), kho con Nguyên liệu (271, Dùng được), Bao bì (272, Dùng được), Bán thành phẩm
  (273, Dùng được), Chờ kiểm (275), Lỗi (276), Hủy (277). Kho vật lý thứ hai *Dego Cần Thơ*, kho con Bao bì (32). Kho hệ thống
  *Đang vận chuyển*, kho con Hàng đang đi đường (83).
- **Mã hàng**: THI0002 (Thùng IDA Chai Pet Vuông 35, đơn vị Cái) theo ĐMH DEMO-CP453-01 (id 373, đã duyệt, công ty DEGO HOLDING,
  dòng 423, đặt 120, giá 185.000); THI0001 (chưa từng mua).
- **Cách làm**: kịch bản 1, 3 (gõ số kiểu Việt), 5b (hộp *Chuyển giữa kho con* với kho con Lỗi) làm trên màn bằng tài khoản
  Dego Admin đang đăng nhập. Các bước còn lại làm **bằng script** gọi đúng các đường API thật qua `TestClient` trong container
  `api` (`D:/tmp/kho_api.py`, `kho_s1.py` đến `kho_s7.py`), vì ô chọn của biểu mẫu phiếu trên khung trình duyệt chậm và chập chờn.
  Script không đổi phân quyền trong cơ sở dữ liệu: người xác nhận khác người lập và vai thủ kho được dựng bằng hồ sơ quyền
  trong bộ nhớ của tiến trình script (vai thủ kho chép đúng quyền vai *Kho sản xuất — Điều phối kho*: không có
  `stock_value.read`, phạm vi công ty DEGO).
- Cấu hình `stock_distinct_confirmer` đang BẬT ở local: phiếu điều chỉnh, phiếu xuất hủy và việc hủy phiếu phải do người khác
  người lập.

## 2. Kết quả từng kịch bản

Tồn ghi theo kho con, mã THI0002 trừ khi ghi khác. *Q* = Chờ kiểm 275, *NL* = Nguyên liệu 271, *BB* = Bao bì 272.

| # | Làm gì | Mong đợi | Thấy gì | Tồn trước → sau | Kết quả |
|---|---|---|---|---|---|
| 1 | Màn *Nhận hàng theo ĐMH* › DEMO-CP453-01 › dòng THI0002 › *Ghi lần nhận*, kho nhận *Chờ kiểm (KHOLABDEGOQ)*, 100 Cái › *Xác nhận* | Tự sinh phiếu nhập vào Chờ kiểm, giá 185.000, ĐMH nhận 100 | Báo *Đã ghi lần nhận, phiếu PN20063*. Phiếu đã xác nhận, giá 185.000, thành tiền 18.500.000, tình trạng Chờ kiểm. Lần giao 409 nhận 100 | Q 0 → 100 (18.500.000) | Đạt, có lỗi nhỏ L3, L9, L10, L11 |
| 2 | Phiếu nhập *Nhập khác* vào BB: THI0002 × 10 (gửi kèm giá gõ tay 1 đồng), THI0001 × 5 | THI0002 lấy giá mua gần nhất 185.000, bỏ giá gõ tay; THI0001 giá 0 kèm cảnh báo | Đúng. Xem trước có cảnh báo luật 13 *Mã THI0001 chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0*. Xác nhận không đánh dấu đã đọc thì máy trả *Phiếu có cảnh báo, đọc rồi xác nhận lại*; đánh dấu thì vào sổ (PN20066) | BB THI0002 0 → 10 (1.850.000); BB THI0001 0 → 5 (0) | Đạt |
| 3 | Màn chi tiết Kho Lab Dego › *Chuyển giữa kho con* › Chờ kiểm sang Nguyên liệu, gõ **1.000** › *Ghi nhận*; lần hai gõ **2,5**; rồi 56,5 bằng script; rồi 9.999 bằng script | 1.000 là một nghìn: vượt tồn 100 phải bị chặn. 2,5 đọc là 2,5 | **1.000 bị đọc thành 1**, máy ghi sổ ngay 1 Cái (PC20064), không báo gì. 2,5 đọc đúng (PC20065). 56,5 vào sổ (PC20067). 9.999 bị chặn: *Không đủ tồn: mã THI0002, kho Chờ kiểm, thương hiệu DEGO, tình trạng Chờ kiểm: tồn 40, cần 9999* | Q 100 → 99 → 96,5 → 40; NL 0 → 1 → 3,5 → 60 | **Lỗi chặn L1** |
| 4 | Chuyển 5 từ NL sang Lỗi: thử ghi nhận nội bộ; rồi phiếu chuyển không ghi lý do; rồi ghi lý do | Ghi nhận nội bộ bị chặn; phiếu chuyển tự xếp kiểu chuyển lỗi / hủy, bắt lý do, có bước xác nhận | Đúng cả ba: *Đưa hàng vào hoặc lấy hàng ra khỏi kho con Lỗi, Hủy phải lập phiếu chuyển lỗi / hủy, không ghi nhận nội bộ*; phiếu nháp kiểu 2; xác nhận không lý do bị chặn *Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)*; ghi lý do xong vào sổ (PC20070) | NL 60 → 55; Lỗi 0 → 5 | Đạt |
| 5 | Chuyển 4 từ NL sang Hủy (PC20071), xuất hủy 2 khỏi Hủy (PX20072) | Chuyển kiểu lỗi / hủy; xuất hủy phải người khác xác nhận | Đúng. Người lập tự xác nhận xuất hủy bị chặn *Phiếu điều chỉnh và phiếu xuất hủy phải do người khác người lập xác nhận*; người khác xác nhận được | NL 55 → 51; Hủy 0 → 4 → 2 | Đạt |
| 5b | Hủy sang NL và Lỗi sang NL, mỗi lần 1: thử ghi nhận nội bộ; phiếu chuyển không lý do; có lý do. Rồi xuất hủy hết phần còn ở Hủy (PX20077) và thử chuyển tiếp 1 về NL. Trên màn: hộp *Chuyển giữa kho con* chọn kho con đi là Lỗi | Ghi nhận nội bộ bị chặn; phiếu tự xếp chuyển lỗi / hủy, bắt lý do; giá trị đi theo hàng; hết hàng thì không chuyển được | Đúng. Ghi nhận nội bộ bị chặn cả hai chiều. Phiếu PC20074 (Hủy › NL), PC20076 (Lỗi › NL) kiểu 2, bắt lý do, giá 185.000 đi theo hàng, hàng về NL mang tình trạng thường. Hết hàng: *Không đủ tồn: mã THI0002, kho Hủy, thương hiệu DEGO, tình trạng Lỗi: tồn 0, cần 1*. Trên màn: chọn kho con đi Lỗi thì nút đổi thành *Mở phiếu chuyển lỗi / hủy*, kèm câu giải thích; bấm mở phiếu chuyển điền sẵn kho, mã, số, nhãn *Chuyển lỗi / hủy*, ô *Ghi chú (lý do chuyển lỗi / hủy)* bắt buộc | Hủy 2 → 1 → 0; Lỗi 5 → 4; NL 51 → 53 (giá trị NL tăng 2 × 185.000) | Đạt, lỗi nhỏ L6 |
| 6 | Xuất khác 20 từ NL (PX20079); xuất 9.999 | Xuất được; quá tồn bị chặn, câu dễ hiểu | Đúng. *Không đủ tồn: mã THI0002, kho Nguyên liệu, thương hiệu DEGO: tồn 33, cần 9999* | NL 53 → 33 | Đạt |
| 7 | Chuyển giữa hai kho vật lý: một bước NL (Kho Lab Dego) › Bao bì (Dego Cần Thơ); hai bước NL › Hàng đang đi đường › Bao bì Cần Thơ, nhận 2 trên 3 gửi; nhận vượt 5 | Một bước phải bị chặn hoặc tự đi qua Đang vận chuyển (05-man-hinh: chuyển giữa hai kho vật lý đi hai bước); hai bước đúng; nhận vượt bị chặn | **Một bước được xác nhận** (PC20081), hàng sang thẳng kho kia. Hai bước đúng: PC20082 gửi, PC20083 nhận 2, *transit-docs* còn PC20082 một dòng. Nhận vượt bị chặn nhưng câu báo theo tồn kho trung gian: *Không đủ tồn: mã THI0002, kho Hàng đang đi đường, thương hiệu DEGO: tồn 1, cần 5* | NL 33 → 30 → 27 (cộng lại về sau); Cần Thơ BB 0 → 3 → 5; đường 0 → 3 → 1 | **Lỗi nhỏ L4** |
| 8 | Hủy PX20079 bởi người lập; bởi người khác. Hủy phiếu nhập PN20063 khi hàng đã chuyển, xuất bớt. Hủy ghi nhận nội bộ PC20064 (số gõ nhầm) | Người lập không tự hủy được (cấu hình bật); phiếu hủy tự sinh, tồn trả lại; hủy phiếu nhập làm tồn âm thì chặn, câu rõ | Đúng: *Người hủy phiếu phải khác người lập phiếu*; người khác hủy được, máy lập PX20085 ngược lại, tồn NL cộng lại 20. PC20064 hủy được, phiếu hủy PC20087 trả 1 về Chờ kiểm. Hủy PN20063 bị chặn đúng nhưng câu chỉ nói *Không đủ tồn: mã THI0002, kho Chờ kiểm, thương hiệu DEGO, tình trạng Chờ kiểm: tồn 40, cần 100*, không nói vì sao, phải làm gì | NL 27 → 47 → 46; Q 40 → 41 | Đạt, lỗi nhỏ L5 |
| 9 | Kiểm kê: phiếu điều chỉnh ở NL, *Lấy tồn sổ*, số đếm = sổ + 2 (PD20088); ở BB số đếm = sổ − 3 cho cả hai mã (PD20089); người khác xác nhận | Thừa cộng, thiếu trừ, giá theo bình quân | Đúng. NL sổ 46, đếm 48, chênh +2 giá 185.000. BB THI0002 sổ 10, đếm 7, chênh −3; THI0001 sổ 5, đếm 2, giá 0 | NL 46 → 48; BB THI0002 10 → 7 (1.850.000 → 1.295.000); BB THI0001 5 → 2 | Đạt |
| 10 | Trả nhà cung cấp 3 Cái từ NL theo dòng nhập của PN20063 (PX20090, lý do *Xuất trả nhà cung cấp*, trỏ lần giao 409) | Xuất 3 theo giá hiện tại của dòng nhập; số nhận của ĐMH giảm 3 | Đúng: giá 185.000, ĐMH dòng 423 và lần giao 409 từ 100 xuống 97 | NL 48 → 45 | Đạt |
| 11a | Xuất dùng thêm 30 từ NL (PX20091) để còn tồn ít hơn số nhập; sửa giá ĐMH 185.000 → 200.000 (đường *reprice*) | Máy lập ngầm phiếu điều chỉnh giá trị: phần còn tồn (73 / 100) vào giá trị tồn từng kho, phần đã xuất (27) vào chi phí | Đúng: sáu phiếu ngầm PD20092 đến PD20097, mỗi kho có tồn một phiếu, tổng 1.095.000 vào tồn (73 × 15.000), một dòng *Phần hàng đã xuất: vào chi phí* 405.000 (27 × 15.000). Màn PN20063 hiện *Giá đã cập nhật theo ĐMH ngày 14/12/2026*, đơn giá 200.000 kèm *lúc nhập 185.000* | Tổng giá trị 13.505.000 → 14.600.000 (73 Cái) | Đạt |
| 11b | Nhập cho tặng 20 Cái vào Bán thành phẩm (PN20098, giá 0, thật ngoài đời là hàng tặng); sửa giá ĐMH 200.000 → 150.000 | Máy lập phiếu ngầm giảm giá trị tồn, phần đã xuất vào chi phí | **Máy không lập phiếu nào**, không đổi giá trị tồn ở bất kỳ kho nào; Thu mua vẫn nhận câu *Đã cập nhật giá 1 dòng*. Màn PN20063 vẫn hiện 200.000 trong khi ĐMH là 150.000. Đây là lỗi C3 đã biết, nặng hơn mô tả cũ: không chỉ bỏ một kho mà bỏ cả lượt | Tổng giá trị 14.600.000 → 14.600.000 (93 Cái); đúng phải là 73 × 150.000 + 0 = 10.950.000 cộng phần vào chi phí | **Lỗi chặn L2** |
| 12 | Vai thủ kho (không `stock_value.read`), bằng script: đọc 13 phiếu (nhập, chuyển, xuất, điều chỉnh, phiếu ngầm), danh sách phiếu, xem trước phiếu nháp, tồn kho vật lý, tồn kho con, chi tiết mã, tra cứu tồn hai cách, Kho tổng và mở dòng, cây kho, phiếu đang vận chuyển, 9 báo cáo kho | Không có số tiền nào | Không có ô tiền nào mang số: mọi ô giá, thành tiền, giá trị, bình quân đều `null`; báo cáo không có cột tiền. Ghi chú phiếu ngầm chỉ ghi *Giá ĐMH ... đổi: cập nhật giá trị phiếu nhập PN20063*, không có số | — | Đạt, ghi chú L13 |
| 13 | Đối chiếu: mỗi dòng tồn của THI0002, THI0001 so với tổng sổ cùng khóa; giá trị âm; thẻ kho Kho Lab Dego | Khớp, không âm, mỗi dòng thẻ kho trỏ phiếu | 9 dòng tồn khớp sổ cả số lượng và giá trị, không dòng âm, không dòng sổ nào trỏ phiếu nháp hay phiếu mất. Thẻ kho 33 dòng, dòng nào cũng có số phiếu và id phiếu | — | Đạt, lỗi nhỏ L8 |

**Tổng:** 14 kịch bản (13 kịch bản giao cộng 5b; kịch bản 11 gồm hai lượt 11a, 11b). Đạt 11, lỗi 3 (kịch bản 3, 7, 11).
Lỗi chặn: 2 (L1, L2).

## 3. Danh sách lỗi

| Mã | Mức | Lỗi | Tái hiện | Số liệu |
|---|---|---|---|---|
| L1 | **Chặn** | Hộp *Chuyển giữa kho con* (màn chi tiết kho vật lý) đọc số kiểu Việt **1.000 thành 1** và ghi sổ ngay, không qua bước xem lại. Ghi nhận nội bộ không có nháp nên gõ sai là sổ sai, phải đi hủy phiếu | Kho Lab Dego › *Chuyển giữa kho con* › Chờ kiểm › Nguyên liệu › THI0002 (tồn 100) › gõ `1.000` › *Ghi nhận* | PC20064 ghi 1 Cái; đúng phải bị chặn vì vượt tồn 100. Gõ `2,5` thì đọc đúng 2,5. Ô số lượng còn điền sẵn số tồn (100): bấm vào rồi gõ tiếp thành `1001.000` |
| L2 | **Chặn** | Sửa giá ĐMH **giảm** mà có kho đang giữ cùng mã với giá trị thấp (hàng giá 0) thì máy bỏ qua **toàn bộ** lượt cập nhật: không phiếu ngầm nào, giá trị tồn mọi kho giữ giá cũ, Thu mua không được báo. Sổ kho và ĐMH lệch nhau mà không ai biết (C3) | ĐMH 373 dòng 423 đang 200.000 (đã cập nhật tồn); nhập cho tặng 20 Cái THI0002 vào Bán thành phẩm (giá 0); *reprice* về 150.000 | Tồn 93 Cái, giá trị 14.600.000 trước và sau. Màn PN20063 vẫn ghi 200.000 *lúc nhập 185.000*, ĐMH ghi 150.000. Lỗi chỉ ghi log `app.stock.po_price_sync` |
| L3 | Nhỏ | Thương hiệu của dòng tồn lệch theo đường vào: nhận theo ĐMH lấy thương hiệu của mã (DEGO) dù màn nhận hàng ghi *Thương hiệu: Dùng chung*; phiếu nhập lập ở màn Phiếu kho mặc định *Dùng chung*. Cùng một mã ở cùng kho vật lý tách hai dòng tồn | Kịch bản 1 và 2 | Bảng tồn Kho Lab Dego có hai dòng THI0002 (DEGO, Dùng chung). Phiếu ngầm của ĐMH chia giá cho cả dòng *Dùng chung* vốn nhập khác |
| L4 | Nhỏ | Phiếu chuyển **một bước** giữa hai kho vật lý khác nhau vẫn xác nhận được, hàng sang thẳng kho kia, bỏ qua Đang vận chuyển | Phiếu chuyển kho đi Nguyên liệu (Kho Lab Dego), kho nhận Bao bì (Dego Cần Thơ), lý do Chuyển kho › xác nhận | PC20081, 3 Cái. Có thể là phần cụm (c) chưa làm; cần chốt có chặn ở máy chủ không |
| L5 | Nhỏ | Hủy phiếu nhập khi hàng đã chuyển đi hoặc xuất bớt: máy chặn đúng nhưng câu báo chỉ là *Không đủ tồn ... tồn 40, cần 100*, không nói hàng đã đi đâu, phải hủy phiếu nào trước | Hủy PN20063 sau kịch bản 3 đến 6 | Câu nên kiểu *Không hủy được: 60 Cái của phiếu này đã chuyển hoặc xuất ở PC20067, ...; hủy các phiếu đó trước* |
| L6 | Nhỏ | Từ hộp *Chuyển giữa kho con*, nút *Mở phiếu chuyển lỗi / hủy* mở phiếu chưa điền **Loại nhập xuất**; bấm *Lưu nháp* mới thấy *Phiếu chưa chọn loại nhập xuất*. Việc hằng ngày (đưa hàng lỗi sửa xong về Dùng được) mất khoảng tám thao tác | Kho Lab Dego › *Chuyển giữa kho con* › kho con đi Lỗi, đến Nguyên liệu, THI0002, 1 › *Mở phiếu chuyển lỗi / hủy* › gõ lý do › *Lưu nháp* | Phiếu nháp PC20104 còn đó. Nên điền sẵn loại (*Xử lý xong* khi ra khỏi Lỗi, *Phát hiện lỗi* khi vào Lỗi) |
| L7 | Nhỏ | Câu báo và ô Kho gọi kho con trơn (*kho Hủy*, *kho Chờ kiểm*, *Kho: Chờ kiểm*) không kèm tên kho vật lý; công ty có hơn chục kho con cùng tên Hủy, Lỗi, Chờ kiểm | Mọi câu *Không đủ tồn*, ô Kho của phiếu PN20063 | Nên ghi *Kho Lab Dego › Hủy* |
| L8 | Nhỏ | Thẻ kho: dòng phiếu hủy mang nhãn loại của phiếu gốc (PX20085 là phiếu hủy của PX20079, hiện *Xuất khác* nhưng làm tồn tăng 20); người đọc không biết đó là phiếu hủy | `GET /api/stock/items/THI0002?site_id=19`, dòng PX20085 | Cần xem lại trên màn thẻ kho |
| L9 | Nhỏ | Màn *Nhận hàng theo ĐMH*: dòng đã nhận 100 / 120 vẫn mang nhãn *Đã đặt hàng* | Kịch bản 1 | `tab_po_item.progress_status` = `ordered` sau khi nhận |
| L10 | Nhỏ | Hộp *Ghi lần nhận*: ô *Hoặc ghi ngắn* của *Kết quả kiểm* cắt chữ ở khoảng 19 ký tự không báo; nội dung không lên Ghi chú của phiếu nhập | Gõ ghi chú dài vào ô đó | Phiếu PN20063 ghi chú là câu máy tự đặt |
| L11 | Nhỏ | Hộp *Ghi lần nhận*: ĐMH không ghi kho thì ô *Kho nhận* mặc định kho đầu danh sách (*Hàng DEGO (ADU)*); danh sách dài, gồm cả kho con Hủy, Giữ hộ của mọi kho; nhiều dòng chỉ có tên kho con và mã (*Hủy (ADUVLH)*) | Mở hộp trên ĐMH DEMO-CP453-01 | Dễ nhận nhầm kho |
| L12 | Nhỏ | Đơn vị *Cái* nhận số lẻ 2,5 không cảnh báo | Kịch bản 3 lần hai | PC20065 |
| L13 | Nhỏ | Phiếu điều chỉnh giá trị do máy lập hiện trong danh sách phiếu của thủ kho với số lượng 0 và mọi ô tiền trống: với thủ kho đó là phiếu không có nội dung | Danh sách phiếu kho, vai thủ kho | PD20092 đến PD20097 |
| L14 | Nhỏ | Số phiếu nhảy khi một lượt ghi nhận nội bộ bị chặn (PC20067 rồi PC20070) vì số phiếu là tiền tố + id | Kịch bản 3, 4 | Không sai sổ; chỉ là sổ số phiếu không liền |

Ngoài phạm vi phiếu kho, ghi lại để chủ khu biết: trang chủ phân hệ Kho (`/inventory`) vẫn đọc tồn của sổ cũ (608 triệu, *Hàng
DEGO (Agama)*...), bảng cảnh báo tồn thấp có cột *Thao tác* (nút *Mua*), trái D16; trình duyệt báo hai dòng trùng khóa React
*Kho F49 - Icare-VT00035* ở bảng đó.

## 4. Chỗ màn rối, chữ khó hiểu, phải bấm nhiều

- Đưa hàng lỗi sửa xong về Dùng được (việc hằng ngày): mở hộp, chọn ba ô, gõ số, bấm *Mở phiếu*, gõ lý do, chọn loại, *Lưu
  nháp*, *Xác nhận*: vượt luật ba bước (L6).
- Phiếu nhập đã xác nhận vẫn hiện các ô Số hóa đơn, Người giao, Tài xế, Số xe nền trắng như đang sửa được; dễ tưởng còn nháp.
- Bảng dòng của phiếu có 21 cột (*Số theo đơn vị giao dịch*, *Hệ số*, *Giá một đơn vị giao dịch*...), phiếu chuyển cũng mang
  đủ; người kho chỉ cần mã, số, tồn trước, tồn sau.
- Màn nhận ĐMH ghi *Thương hiệu: Dùng chung* nhưng phiếu sinh ra ghi *DEGO* (L3): người dùng không đoán được dòng tồn nào.
- Câu báo vượt tồn dễ hiểu (*tồn 33, cần 9999*), nhưng thiếu tên kho vật lý (L7).
- Ô chọn *Loại nhập xuất*, *Công ty* trên biểu mẫu phiếu phản hồi chậm; gõ vào ô tìm có lúc nối chuỗi (*Nhập khácNhập khác*). Có
  thể do khung trình duyệt của lượt thử, cần người thử lại bằng tay.

## 5. Câu hỏi cho chủ dự án

1. Phiếu ngầm theo ĐMH tính *phần còn tồn* theo tổng tồn của mã ở mọi kho, kể cả hàng không thuộc ĐMH đó (10 Cái nhập khác ở
   Bao bì, 20 Cái hàng tặng). Kết quả: phần chênh giá của ĐMH bị chia cho cả hàng nhập khác, còn hàng của ĐMH đã xuất thì không vào
   chi phí. Giữ cách này (đơn giản, theo C1) hay chỉ tính hàng lần ra được từ phiếu nhập gốc?
2. Chuyển một bước giữa hai kho vật lý (L4): chặn ở máy chủ ngay, hay để tới khi cụm (c) có màn gửi / nhận?
3. Thương hiệu mặc định khi nhận theo ĐMH (L3): theo thương hiệu của mã, hay *Dùng chung* như màn đang ghi?

## 6. Phiếu và dữ liệu thử đã tạo, cần dọn

Tất cả ở công ty DEGO HOLDING (id 1), mã THI0002 (id 1) và THI0001 (id 11932), cơ sở dữ liệu local. Ghi chú mở đầu *THU NGHIEP VU
14/12* (trừ PN20063 mang câu máy đặt và sáu phiếu ngầm).

| Nhóm | Phiếu (id) |
|---|---|
| Đã xác nhận | PN20063 (20063), PC20065, PN20066, PC20067, PC20070, PC20071, PX20072, PC20074, PC20076, PX20077, PC20081, PC20082, PC20083, PD20088, PD20089, PX20090, PX20091, PN20098 |
| Đã hủy và phiếu hủy của nó | PC20064 › PC20087; PX20079 › PX20085 |
| Phiếu ngầm điều chỉnh giá trị | PD20092, PD20093, PD20094, PD20095, PD20096, PD20097 |
| Còn nháp | 20078, 20080, 20084, 20104 |

Dữ liệu khác đã đổi:

- ĐMH DEMO-CP453-01 (id 373), dòng 423: giá 185.000 → 200.000 → **150.000** (đường *reprice*), số nhận 0 → 100 → 97; lần giao
  409 (nguồn kho, *ngoài kế hoạch*) do kịch bản 1 tạo.
- Tồn THI0002 hiện ở các kho con 32, 83, 271, 272, 273, 275, 276 (93 Cái, giá trị 14.600.000 đang lệch giá ĐMH do L2); THI0001
  ở 272 (2 Cái).
- Script thử nằm ở `D:/tmp/kho_api.py`, `D:/tmp/kho_s1.py` đến `D:/tmp/kho_s7.py`, `D:/tmp/kho_ma.py` (ngoài repo).
