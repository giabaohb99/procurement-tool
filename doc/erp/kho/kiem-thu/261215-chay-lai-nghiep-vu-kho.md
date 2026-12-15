# Chạy lại nghiệp vụ Kho và hợp đồng gia công trên máy local (bao-CR-810, bao-CR-818)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | A1 Điều phối (agent chạy thử) | Nháp | bao-CR-810, bao-CR-818 |

Lượt chạy lại sau các bản sửa L1..L8, cụm (b) thủ kho, giá vòng 4 và bản sửa thương hiệu DEGO của Agent 5 (`584622b9c`). Nhánh
`erp-v2` (cây local, HEAD `50ee18bb8`, giao diện 2.33.1), màn `http://localhost:8083`, API trong container `api`, cơ sở dữ liệu
local. Không đụng dev, prod; không sửa mã; không xóa dữ liệu.

Câu hỏi cần trả lời: thủ kho, thu mua, quản lý dùng các màn này làm việc hằng ngày có trôi chảy và đúng số không.

## Mục lục

1. [Cách chạy](#1-cách-chạy)
2. [Kết quả: 14 kịch bản Kho của lần 1](#2-kết-quả-14-kịch-bản-kho-của-lần-1)
3. [Kết quả: thủ kho, thương hiệu, hợp đồng gia công](#3-kết-quả-thủ-kho-thương-hiệu-hợp-đồng-gia-công)
4. [Lỗi tìm thấy](#4-lỗi-tìm-thấy)
5. [Góc người dùng](#5-góc-người-dùng)
6. [Kết luận cho chủ dự án](#6-kết-luận-cho-chủ-dự-án)
7. [Dữ liệu thử](#7-dữ-liệu-thử)

## 1. Cách chạy

- **Trên giao diện** (tài khoản quản trị local và hai tài khoản thử mới): kịch bản 1 (ghi lần nhận), 3 (gõ số kiểu Việt), 5b / L6
  (hộp *Chuyển giữa kho con* › phiếu chuyển lỗi / hủy), L7 (nhãn), L8 (thẻ kho), C (phiếu xuất, thương hiệu), toàn bộ phần thủ kho
  (gán, gỡ, đăng nhập bằng tài khoản thủ kho và tài khoản chưa gán), toàn bộ phần hợp đồng gia công.
- **Bằng script** gọi đúng đường API qua `TestClient` trong container `api` (`D:/tmp/k15_*.py`, dùng lại `D:/tmp/kho_api.py`): kịch
  bản 2, 4 đến 10, 11 (sửa giá ĐMH), 13 (đối chiếu sổ), các ca chặn của thủ kho. Tài khoản thủ kho ở script là tài khoản thật vừa
  tạo, quyền đọc từ cơ sở dữ liệu (không dựng quyền trong bộ nhớ như lần 1).
- Không có vai trò dùng chung nào mang `stock` / `stock_doc` phạm vi *của mình* (`stock_coordinator`, `stock_manager` đều phạm vi
  công ty; `warehouse_receiver` chỉ có `goods_receipt`). Nên tạo **một vai trò thử riêng** chép quyền vai *Kho sản xuất — Điều
  phối kho* nhưng đổi `stock`, `stock_doc` sang *của mình*, thêm `goods_receipt` (đọc, sửa, *của mình*). Không sửa vai trò dùng chung.
- Cấu hình `stock_distinct_confirmer` vẫn bật: phiếu điều chỉnh, xuất hủy, hủy phiếu phải người khác người lập.

## 2. Kết quả: 14 kịch bản Kho của lần 1

Mã THI0002 (chưa có thương hiệu ở danh mục, nhập kho là DEGO), kho vật lý Kho Lab Dego (19): Nguyên liệu 271 (*NL*), Bao bì 272
(*BB*), Bán thành phẩm 273, Chờ kiểm 275 (*Q*), Lỗi 276, Hủy 277. Dego Cần Thơ (5), kho con Bao bì 32.

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| 1 | Màn *Nhận hàng theo ĐMH* › DEMO-CP453-01 › THI0002 › *Ghi lần nhận*, chọn *Chờ kiểm (KHOLABDEGOQ)*, 2 Cái, gõ ghi chú dài ở ô kết quả kiểm › *Xác nhận* | Phiếu nhập tự sinh, giá ĐMH, thương hiệu theo luật L3 | *Đã ghi lần nhận, phiếu PN20127*. Thương hiệu DEGO, giá 190.000. Dòng hàng ghi *Thương hiệu: Chưa có thương hiệu (nhập kho là DEGO)*, khớp phiếu (L3 đã sửa). Còn: nhãn dòng vẫn *Đã đặt hàng* khi đã nhận 99 / 120 (L9); ô *Kho nhận* mặc định *Hàng DEGO (ADU)* (L11); ô ghi ngắn cắt ở 19 ký tự, không lên ghi chú phiếu (L10) | Q 39 → 41; lần giao 2 (id 410) nhận 2 | Đạt, còn lỗi nhỏ L9, L10, L11 |
| 2 | Phiếu nhập khác vào BB: THI0002 × 2 gửi kèm giá gõ tay 1 đồng; THI0001 × 1 | Giá mua gần nhất, bỏ giá gõ tay; THI0001 giá 0 kèm cảnh báo; thương hiệu DEGO | Đúng. Cảnh báo *Mã THI0001 chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0*; xác nhận chưa đánh dấu đã đọc bị trả *Phiếu có cảnh báo, đọc rồi xác nhận lại*. PN20128: THI0002 giá 190.000, cả hai dòng thương hiệu DEGO | BB THI0002 DEGO 0 → 2 (380.000) | Đạt |
| 3 | Kho Lab Dego › *Chuyển giữa kho con* › Chờ kiểm › Nguyên liệu › THI0002 (tồn 41): gõ `1.000` › *Ghi nhận*; gõ `2,5`; gõ `2` › *Ghi nhận* | 1.000 là một nghìn, bị chặn; 2,5 đọc đúng | Ô số lượng nay để trống, có nút *Chuyển hết 41 Cái*. Gõ `1.000`: dòng dưới ô ghi *Sẽ chuyển 1.000 Cái*, bấm *Ghi nhận* báo *Số lượng vượt tồn của dòng này (41)*, không ghi sổ. Gõ `2,5`: *Sẽ chuyển 2,5 Cái*. Gõ `2`: *Đã chuyển 2 THI0002 sang Kho Lab Dego › Nguyên liệu* (PC20105) | Q 41 → 39; NL 15 → 17 | Đạt (L1 đã sửa) |
| 4 | Ghi nhận nội bộ NL › Lỗi; phiếu chuyển NL › Lỗi không ghi lý do; rồi ghi lý do | Ghi nhận nội bộ bị chặn; phiếu tự xếp chuyển lỗi / hủy, bắt lý do | Đúng cả ba: *Đưa hàng vào hoặc lấy hàng ra khỏi kho con Lỗi, Hủy phải lập phiếu chuyển lỗi / hủy, không ghi nhận nội bộ*; PC20130 kiểu 2; *Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)*; ghi lý do xong vào sổ | NL −1, Lỗi +1 | Đạt |
| 5 | Chuyển NL › Hủy 1 (PC20131), xuất hủy 1 (PX20132): người lập tự xác nhận, rồi người khác | Người lập bị chặn, người khác được | Đúng: *Phiếu điều chỉnh và phiếu xuất hủy phải do người khác người lập xác nhận*; người khác xác nhận được | Hủy 0 → 1 → 0 | Đạt |
| 5b | Trên màn: *Chuyển giữa kho con*, kho con đi Lỗi, đến Nguyên liệu, THI0002, 1 › *Mở phiếu chuyển lỗi / hủy* › gõ lý do › *Lưu nháp* › *Xác nhận* › *Đồng ý xác nhận* | Phiếu điền sẵn kho, mã, số, **loại nhập xuất** (L6) | Hộp báo trước *Hàng vào hoặc ra kho con Kho Lab Dego › Lỗi cần phiếu chuyển có ghi lý do*. Phiếu mở ra điền sẵn **Loại nhập xuất: Xử lý xong**, kho giao Lỗi, kho nhận Nguyên liệu, mã, 1 Cái, nhãn *Chuyển lỗi / hủy*. Lưu nháp PC20106, hộp xác nhận hiện tồn trước / sau từng kho con, xác nhận xong hàng về NL tình trạng *Dùng được* | Lỗi 4 → 3; NL 17 → 18 | Đạt (L6 đã sửa phần điền sẵn loại; xem mục 5 về số bước) |
| 6 | Xuất khác 9.999 từ NL | Chặn, câu dễ hiểu, kèm tên kho vật lý (L7) | *Không đủ tồn: mã THI0002, Kho Lab Dego › Nguyên liệu, thương hiệu DEGO: tồn 11, cần 9999* | Không đổi | Đạt (L7 đã sửa ở câu báo) |
| 7 | Phiếu chuyển một bước NL (Kho Lab Dego) › Bao bì (Dego Cần Thơ), xem trước | Theo bản chốt: L4 để cụm (c), máy chủ chưa chặn | Xem trước không lỗi, không cảnh báo: vẫn xác nhận được một bước giữa hai kho vật lý (phiếu nháp PC20134 để lại, không xác nhận) | Không đổi | Không đạt (L4 đã biết, đã hoãn sang cụm c) |
| 8 | Hủy PN20063 khi hàng đã chuyển, xuất | Chặn, câu nói hàng đi đâu, phải hủy phiếu nào trước (L5) | *Không hủy được phiếu nhập PN20063: hàng của phiếu đã chuyển hoặc xuất ở PC20065, PC20067, PC20105; hủy các phiếu đó trước rồi hủy phiếu nhập* | Không đổi | Đạt (L5 đã sửa) |
| 9 | Kiểm kê NL: phiếu điều chỉnh, *Lấy tồn sổ*, số đếm = sổ + 2; người lập rồi người khác xác nhận | Thừa cộng, giá bình quân; người lập không tự xác nhận | PD20157: *Đã thêm 1 dòng tồn của kho vào phiếu*, chênh +2 giá 190.000; người lập bị chặn, người khác xác nhận được | NL 11 → 13 | Đạt |
| 10 | Trả nhà cung cấp 1 Cái từ Chờ kiểm theo dòng nhập PN20127 (PX20156) | Bắt chứng từ gốc; giá theo dòng nhập; số nhận giảm | Thiếu chứng từ gốc bị chặn *Loại "Xuất trả nhà cung cấp" bắt buộc có chứng từ gốc*; ghi ĐMH xong vào sổ, giá 190.000; lần giao 2 từ 2 xuống 1, màn nhận hàng ghi *Đã nhận 98* | Q 41 → 40 | Đạt (xem ghi chú N5 ở mục 4) |
| 11 | Sửa giá ĐMH 373 dòng 423 (đường *Sửa giá*): 150.000 → **140.000** (giảm); xuất 5 Cái từ NL (PX20114); rồi 140.000 → **190.000** (tăng lại) | Mỗi lần: phiếu ngầm từng kho có tồn, phần còn tồn vào giá trị tồn, phần đã xuất vào chi phí; giảm không làm dòng âm; tổng hai phần = chênh giá × số nhập 100 | Xem bảng 2.1. Lần giảm (lần đầu chạy được kể từ lỗi L2): 7 phiếu ngầm PD20107 đến PD20113, mọi dòng tồn hàng ĐMH về 140.000, dòng hàng tặng giá 0 không âm (phần giảm của nó vào chi phí). Lần tăng: 7 phiếu ngầm PD20115 đến PD20121, mọi dòng hàng ĐMH về đúng 190.000. Mỗi lần: vào tồn + vào chi phí đúng bằng chênh giá × 100. Màn PN20063: *lúc nhập 185.000*, giá hiện tại 190.000. Thu mua nhận *Đã cập nhật giá 1 dòng*, không có câu lỗi | Bảng 2.1 | Đạt (L2 đã sửa; hai lỗi nhỏ N1, N2 ở mục 4) |
| 12 | Vai thủ kho không `stock_value.read` | Không ô tiền nào có số | Chạy bằng tài khoản thật TEST_THUKHO_1512 (mục 3, B2): 36 phiếu, 3 màn tồn, thẻ kho, tra cứu, nhận hàng, chi tiết phiếu: không ô tiền nào có số; màn chi tiết kho không có cột giá, giá trị | — | Đạt |
| 13 | Đối chiếu từng dòng tồn với tổng sổ; thẻ kho; L8 | Khớp, không âm; dòng phiếu hủy ghi rõ và mở được phiếu gốc | 9 dòng tồn THI0002 và 2 dòng THI0001 khớp sổ cả số lượng và giá trị, không dòng âm, không dòng sổ trỏ phiếu nháp. Thẻ kho Kho Lab Dego 55 dòng, dòng nào cũng có số phiếu. Dòng PX20085 ghi *Hủy phiếu PX20079*, là liên kết *Mở phiếu gốc*, bấm mở đúng PX20079 (nhãn *Đã hủy*, nút *Xem phiếu hủy PX20085*) | — | Đạt (L8 đã sửa) |

**Tổng phần này:** 13 / 14 Đạt; 1 Không đạt (kịch bản 7, L4 đã được hoãn có chủ ý sang cụm c). Lần 1: 11 / 14.

### 2.1. Số liệu sửa giá ĐMH (kịch bản 11)

Tồn THI0002 công ty DEGO HOLDING, mọi kho. Trước lượt này sổ kho vẫn mang giá 200.000 dù ĐMH đã là 150.000 (hệ quả của L2 ở lần 1).

| Thời điểm | Tổng số lượng | Tổng giá trị tồn | Lũy kế phần vào chi phí (phiếu ngầm) | Đổi lần này (tồn + chi phí) | Mong đợi |
|---|---|---|---|---|---|
| Trước | 93 | 14.600.000 | 405.000 | — | — |
| Sau sửa 140.000 | 93 | 10.220.000 | −1.215.000 | −4.380.000 − 1.620.000 = −6.000.000 | (140.000 − 200.000) × 100 = −6.000.000 |
| Sau xuất 5 Cái NL | 88 | 9.520.000 | −1.215.000 | −700.000 (xuất theo 140.000) | 5 × 140.000 |
| Sau sửa 190.000 | 88 | 12.920.000 | 385.000 | +3.400.000 + 1.600.000 = +5.000.000 | (190.000 − 140.000) × 100 = +5.000.000 |

Chi tiết lần sửa 190.000: sáu dòng hàng ĐMH (68 Cái) mỗi Cái +50.000 vào tồn; phần đã xuất (7 Cái tính theo tổng tồn) +600.000
vào chi phí ở kho Chờ kiểm; dòng hàng tặng Bán thành phẩm (20 Cái, giá 0) không nhận phần tăng, +1.000.000 vào chi phí với ghi
chú *Phần giảm vượt giá trị dòng tồn: vào chi phí* (xem N1, N2). Bình quân sau cùng: mọi dòng hàng ĐMH 190.000, dòng hàng tặng 0.

## 3. Kết quả: thủ kho, thương hiệu, hợp đồng gia công

| # | Thao tác | Mong đợi | Thực tế | Số liệu | Kết quả |
|---|---|---|---|---|---|
| B1 | Quản trị: Kho Lab Dego › thẻ *Thông tin chung*, ô *Thủ kho* › *Gán thủ kho* › chọn TEST_THUKHO_1512, *Mọi công ty*, ghi chú › *Gán thủ kho*; sau khi thử xong bấm thùng rác › *Gỡ* | Gán ở kho vật lý, gồm mọi kho con; gỡ được | *Đã gán thủ kho*, bảng ghi *Gán ở: Cả kho (mọi kho con)*, thẻ Thông tin chung ghi *TEST_THUKHO_1512 · Mọi công ty*. Gỡ có hộp hỏi lại, *Đã gỡ thủ kho*, bảng về *Kho này chưa giao cho thủ kho nào* | Dòng gán id 6 | Đạt |
| B2 | Đăng nhập TEST_THUKHO_1512: chi tiết kho, Kho tổng, Phiếu kho, Nhận hàng theo ĐMH, chi tiết phiếu; lập phiếu xuất ở Bao bì Dego Cần Thơ; ghi nhận nội bộ ở Dego Cần Thơ; phiếu chuyển Dego Cần Thơ › NL 999 xem trước; phiếu xuất NL 999 | Chỉ thấy kho mình, không thấy tiền; kho khác bị chặn câu dễ hiểu; *Không đủ tồn* ở kho khác không lộ số | Chi tiết Kho Lab Dego: không cột giá, giá trị. Kho tổng: chỉ cột Kho Lab Dego có số (Dego Cần Thơ có 5 Cái không hiện), phiếu đang đi PC20082 (kho mình gửi). Phiếu kho: 35 phiếu của kho mình, không ô tiền. Nhận hàng: 1 đơn (DEMO-CP453-01). Phiếu PD20115 ở Dego Cần Thơ: 404 *Không tìm thấy phiếu kho*. Lập phiếu ở kho khác, ghi nhận nội bộ ở kho khác: 403 *Phiếu có kho không thuộc kho bạn được giao: chỉ lập, sửa, xác nhận phiếu ở kho mình* (trên màn hiện thành thông báo nổi). Phiếu chuyển Dego Cần Thơ › NL: lưu nháp được (kho nhận là kho mình), xem trước *Không đủ tồn: mã THI0002, kho Dego Cần Thơ › Bao bì, thương hiệu DEGO*, **không có số**. Phiếu xuất ở NL: *... Kho Lab Dego › Nguyên liệu, thương hiệu DEGO: tồn 13, cần 999* (kho mình có số). Bấm xác nhận: *Không có quyền: approve stock_doc* | — | Đạt (câu xác nhận khó hiểu, mục 5) |
| B3 | Đăng nhập TEST_CHUAGAN_1512 (cùng vai, chưa gán kho): Kho tổng, Phiếu kho; API bốn đường tồn, nhận hàng, tồn theo sản phẩm | Câu *Chưa được giao kho nào* | Kho tổng và Phiếu kho: *Chưa được giao kho nào. Liên hệ quản lý kho để được giao.*; mọi đường tồn, phiếu, nhận hàng trả 0 dòng kèm `scope_message` đúng câu đó | — | Đạt |
| C | Tải lại trang (bản `584622b9c`), Phiếu xuất mới, công ty DEGO HOLDING, kho Nguyên liệu, chọn THI0002 (mã chưa có thương hiệu) | Ô thương hiệu chọn sẵn DEGO | Dòng trống ghi *Chưa có thương hiệu*; chọn mã xong ô đổi thành **DEGO** | — | Đạt |
| D1 | Hợp đồng gia công: nạp bộ demo (`seed_demo_processor_docs.py --apply`); danh sách hợp đồng; DEMOHD03 (hết hạn) › *Đánh dấu đang gia hạn* kèm ghi chú › *Gia hạn hợp đồng* chọn ngày mới | Chip *Gia công*, cột *Còn lại*; gia hạn xong nhãn đổi, cờ đang gia hạn tự bỏ | Demo: *Đã tạo: 4 nhà cung cấp, 7 hợp đồng, 8 giấy phép*. Danh sách có chip *Gia công*, cột *Còn lại* (*còn 58 ngày*, *đã quá 13 ngày*), *Hiệu lực* (*Sắp hết hạn*, *Hết hạn, đang gia hạn*). Đánh dấu: nút đổi thành *Bỏ đánh dấu đang gia hạn*. Gia hạn tới 01/07/2027: *Đã cập nhật hợp đồng*, chip *còn 198 ngày*, cờ đang gia hạn tự bỏ, danh sách ghi *Còn hạn* | — | Đạt (bước *Đánh dấu là nơi gia công*, *Đánh dấu cả N* không chạy: nơi demo đều đã bật cờ) |
| D2 | Nơi gia công D › tab *Giấy phép* › *Thêm giấy phép*: loại *đủ điều kiện sản xuất phân bón*, số DEMO-THU-1512, ngày cấp 15/12/2026, ngày hết hạn 01/12/2026 rồi 21/01/2027 | Ngày hết hạn trước ngày cấp bị chặn; lưu được; nhãn theo hạn | Câu đỏ dưới ô *Ngày hết hạn phải sau ngày cấp*. Lưu xong giấy id 9, *còn 37 ngày*, *Sắp hết hạn*; khung cảnh báo đầu tab đổi theo | — | Đạt (không thử gắn tệp) |
| D3 | Nơi gia công B › giấy DEMO-PB-123 (hết hạn) › *Gia hạn*: số mới, ngày cấp, *Không thời hạn* › *Lưu giấy mới*; bật *Xem cả giấy đã thay* | Giấy mới thay giấy cũ; giấy cũ hiện khi bật xem | Khung chi tiết ghi *Hết hạn · đã quá 13 ngày*. Giấy mới id 10 *Còn hạn*, giấy cũ biến khỏi bảng; bật xem: giấy cũ mờ kèm *được thay bằng DEMO-PB-123-GH1512* | — | Đạt |
| D4 | *Hạn giấy tờ nơi gia công*: bốn ô đếm; bấm ô *Đã hết hạn*; bấm dòng DEMOHD03 | Lọc đúng; bấm dòng mở chi tiết | Ô đếm 1 / 4 / 2 / 1. Bấm *Đã hết hạn*: còn đúng 1 dòng (DEMOHD03). Bấm dòng: mở `/production/contracts/493` (chậm khoảng 5 giây, không có dấu hiệu đang tải) | — | Đạt |
| D5 | Nhập Excel giấy phép (tải mẫu, chạy thử, ghi, hoàn tác) | — | **Chưa chạy** trong lượt này (hết giờ); có nút *Nhập Excel giấy phép*, *Nhập Excel hợp đồng gia công*; repo không có tệp mẫu điền sẵn | — | Chưa chạy |

**Tổng toàn lượt:** 21 / 22 kịch bản đã chạy Đạt (Kho 13 / 14, thủ kho 3 / 3, thương hiệu 1 / 1, hợp đồng gia công 4 / 4); D5 chưa
chạy. Lỗi chặn: 0.

## 4. Lỗi tìm thấy

Không có lỗi **Chặn**. Lỗi cũ L1, L2, L3, L5, L6 (phần điền sẵn loại), L7 (câu báo), L8 đã sửa đúng.

| Mã | Mức | Lỗi | Tệp / màn | Tái hiện, số liệu |
|---|---|---|---|---|
| L4 | Nhỏ (đã hoãn) | Phiếu chuyển một bước giữa hai kho vật lý vẫn xác nhận được | `stock/rules.py`, cụm (c) | PC20134 (nháp) xem trước không lỗi |
| L9 | Nhỏ (còn) | Dòng ĐMH đã nhận 98 / 120 vẫn nhãn *Đã đặt hàng* | Màn *Nhận hàng theo ĐMH* | `tab_po_item.progress_status` = `ordered` |
| L10 | Nhỏ (còn) | Ô *Hoặc ghi ngắn* của *Kết quả kiểm* cắt ở 19 ký tự không báo; ghi chú phiếu nhập là câu máy đặt | Hộp *Ghi lần nhận* | Gõ câu dài, ô giữ *THU NGHIEP VU 15/12*; PN20127 ghi *Thủ kho ghi lần nhận ĐMH ... lần giao 2* |
| L11 | Nhỏ (còn) | Lần nhận mới mặc định kho *Hàng DEGO (ADU)* dù lần giao trước của dòng là Kho Lab Dego › Chờ kiểm; danh sách dài, chỉ tên kho con và mã | Hộp *Ghi lần nhận* | DEMO-CP453-01, dòng THI0002 |
| N1 | Nhỏ | Sửa giá **tăng**: dòng hàng tặng giá 0 không nhận phần tăng, phần đó vào chi phí với ghi chú *Phần giảm vượt giá trị dòng tồn: vào chi phí* (chữ *giảm* sai nghĩa ở lần tăng). Tổng vẫn đúng | `stock/po_price_sync.py`, `posting_service.py` (hằng ghi chú) | PD20119, +1.000.000 |
| N2 | Nhỏ (hỏi chủ dự án) | Phần chênh giá ĐMH chia cho cả dòng tồn không thuộc ĐMH (hàng tặng 20 Cái, hàng nhập khác *Chưa có thương hiệu* 7 Cái): hàng nhập khác bị đổi bình quân theo ĐMH; phần của hàng tặng thành chi phí (lần giảm −1.200.000, lần tăng +1.000.000) | `po_price_sync._split` | Đúng luật C1 / N2 đã chốt; ghi lại để chủ dự án xem lại câu hỏi 1 của lần 1 |
| N3 | Nhỏ | Dòng tồn cũ *Chưa có thương hiệu* (trước luật L3) nằm cạnh dòng DEGO cùng mã cùng kho con (BB: THI0002 7 Cái không thương hiệu + 2 Cái DEGO; THI0001 2 + 1). Phiếu xuất mới chọn sẵn DEGO nên xuất từ dòng cũ phải tự đổi thương hiệu | Dữ liệu local; có thể có trên dev nếu đã nhập trước L3 | Cần script gộp hoặc lưu ý khi nạp tồn ban đầu |
| N4 | Nhỏ | Ô *Kho* của biểu mẫu phiếu và cột *Kho* hộp xác nhận chỉ ghi tên kho con (*Bao bì*, *Lỗi*, *Nguyên liệu*); danh sách ô *Kho* có hàng chục dòng *Hủy*, *Lỗi* chỉ phân biệt bằng mã; với thủ kho vẫn liệt kê mọi kho của công ty | Biểu mẫu phiếu kho, màn nhận hàng (cột *Kho* ghi `KHOLABDEGOQ`) | L7 mới sửa ở câu báo, chưa ở ô chọn |
| N5 | Nhỏ (cần xem) | Sau phiếu trả nhà cung cấp, cột `tab_po_item.qty_received` vẫn 99 trong khi lần giao và màn nhận hàng ghi 98 | `po_receipt_sync` / màn ĐMH của Thu mua | PX20156; nếu màn ĐMH Thu mua đọc cột này thì lệch 1 |
| N6 | Nhỏ | Thủ kho bấm *Xác nhận* phiếu nhận câu *Không có quyền: approve stock_doc* (chữ kỹ thuật) | Đường `confirm`, lớp quyền chung | Vai thử chép vai Điều phối kho (không `approve`); cần câu kiểu *Bạn chưa được giao quyền xác nhận phiếu kho* |
| N7 | Nhỏ | Hợp đồng *Thanh lý* (DEMOHD06) vẫn hiện *Sắp hết hạn* ở cột *Hiệu lực* | Danh sách hợp đồng | Dễ làm người theo dõi hạn đi gia hạn hợp đồng đã thanh lý |
| N8 | Nhỏ | Biểu mẫu hợp đồng: ô *Công ty pháp nhân* có hai dòng *CÔNG TY TNHH DEGO HOLDING* và dòng nhắc *Cần quyền đọc danh mục Công ty mới thấy danh sách* hiện cả với quản trị | `/production/contracts/493` | — |

## 5. Góc người dùng

1. **Đưa hàng lỗi sửa xong về dùng (việc hằng ngày) vẫn dài.** Đã đỡ: phiếu mở ra điền sẵn loại *Xử lý xong*, kho, mã, số. Còn:
   mở hộp, chọn kho đi, kho đến, mã, gõ số, *Mở phiếu*, gõ lý do, *Lưu nháp*, *Xác nhận*, *Đồng ý xác nhận*: khoảng mười thao tác,
   bốn thao tác sau khi phiếu mở. Nên gộp *Lưu nháp* và *Xác nhận* thành một nút *Lưu và xác nhận* cho phiếu chuyển lỗi / hủy cùng
   kho vật lý.
2. **Chọn kho trên biểu mẫu khó.** Ô *Kho* của phiếu và ô *Kho nhận* khi nhận hàng là danh sách dài, nhiều dòng trùng tên (*Hủy*,
   *Lỗi*, *Hàng khách trả lỗi*), không có tên kho vật lý; với thủ kho vẫn liệt kê kho của người khác rồi mới báo lỗi khi lưu. Nên
   ghi *Kho vật lý › Kho con* và với thủ kho chỉ liệt kê kho mình. Lần nhận mới nên mặc định kho của lần giao trước.
3. **Chữ khó hiểu và phản hồi chậm.** *Không có quyền: approve stock_doc*; ghi chú *Phần giảm vượt giá trị dòng tồn* ở lần tăng giá;
   thông báo đã chuyển không kèm số phiếu. Bấm dòng ở màn hạn giấy tờ mở chi tiết hợp đồng mất khoảng 5 giây mà không có dấu hiệu
   đang tải (máy local, cần đo lại trên dev).
4. Màn chi tiết mã (ĐMH có mã này) cột *Phiếu nhập kho* liệt kê 22 số phiếu, phần lớn là phiếu ngầm điều chỉnh giá (PD...): người
   kho không cần, nên gộp thành *PN20063 (+ 20 phiếu điều chỉnh giá)*.
5. Hộp gỡ thủ kho chỉ nói người đó *không còn thấy đơn ở màn Nhận hàng*, trong khi họ mất cả tồn và phiếu của kho: nên nói đủ.
6. Bảng thủ kho trong hộp gán và bảng lần giao ở màn nhận hàng còn cột *Thao tác* (trái luật D16 danh sách không cột Thao tác).
7. Điểm tốt đáng giữ: câu chặn kho khác của thủ kho rõ; câu *Không đủ tồn* có tên kho vật lý và che số ở kho khác; câu hủy phiếu nhập
   nói phải hủy phiếu nào trước; hộp chuyển kho con báo *Sẽ chuyển 1.000 Cái* ngay dưới ô.

## 6. Kết luận cho chủ dự án

- Đúng số: sau 40 phiếu thử hai ngày, sổ và tồn khớp từng dòng, không dòng âm; sửa giá ĐMH giảm rồi tăng, có hàng xuất xen giữa,
  tổng vào tồn + vào chi phí luôn bằng chênh giá × số nhập; hàng của ĐMH luôn về đúng giá ĐMH.
- Thủ kho: chỉ thấy kho mình, không thấy tiền, không lập được phiếu ở kho khác, chưa gán kho thì có câu hướng dẫn.
- Không còn lỗi chặn. Kiến nghị: có thể lên dev; các lỗi nhỏ L9, L10, L11, N1 đến N8 xử lý ở lượt sau, ưu tiên N4 (chọn kho) và
  N6 (câu quyền) vì thủ kho gặp hằng ngày.
- Cần chủ dự án quyết: (1) N2, phần chênh giá ĐMH có chia cho hàng không thuộc ĐMH không; (2) N3, gộp dòng tồn cũ không thương hiệu
  vào DEGO trước khi lên dev hay để thủ kho tự chuyển; (3) vai trò thủ kho chính thức (phạm vi *của mình*) chưa có trong bộ vai trò
  mẫu: cần thêm trước khi giao cho thủ kho thật.

## 7. Dữ liệu thử

Tất cả trên cơ sở dữ liệu local, công ty DEGO HOLDING (id 1). Ghi chú mở đầu *THU NGHIEP VU 15/12* trừ phiếu máy lập.

| Nhóm | Id |
|---|---|
| Tài khoản thử | TEST_THUKHO_1512 (id 307), TEST_CHUAGAN_1512 (id 308); đăng nhập bằng tên tài khoản ở ô *Mã nhân viên* |
| Vai trò thử | `test_thukho_1512` (id 115) *TEST_THUKHO_1512 vai thủ kho thử (chạy thử 15/12, xóa sau)*, gán cho cả hai tài khoản |
| Gán thủ kho | Dòng gán id 6 ở Kho Lab Dego: đã gỡ trên màn |
| Phiếu đã xác nhận | PC20105, PC20106, PX20114, PN20127, PN20128, PC20130, PC20131, PX20132, PX20156, PD20157 |
| Phiếu ngầm điều chỉnh giá | PD20107 đến PD20113, PD20115 đến PD20121 |
| Phiếu nháp | 20124 (thủ kho, Dego Cần Thơ › NL 999), 20125 (thủ kho, xuất NL 999), 20133 (xuất 9.999), 20134 (chuyển một bước) |
| ĐMH | DEMO-CP453-01 (id 373) dòng 423: giá 150.000 → 140.000 → **190.000**; lần giao 2 (id 410) nhận 2, trả 1 |
| Hợp đồng gia công | Bộ demo nạp mới: nhà cung cấp 194 đến 197 (DEMOGCA..D), hợp đồng 491 đến 497 (DEMOHD01..07), giấy phép 1 đến 8; thêm giấy 9 (DEMO-THU-1512), giấy 10 (gia hạn của giấy 5); DEMOHD03 ngày hết hạn 01/12/2026 → 01/07/2027. Gỡ bằng `seed_demo_processor_docs.py <tệp> --db <DB local> --remove --apply` |
| Script | `D:/tmp/k15_mkuser.py`, `k15_gia.py`, `k15_keeper.py`, `k15_rerun.py`, `k15_*.py` khác (ngoài repo); mật khẩu sinh ngẫu nhiên lưu ở `D:/tmp/k15_pw.txt` |

Mật khẩu hai tài khoản thử (chỉ máy local) không ghi vào repo; xem tệp ngoài repo ở dòng trên.
