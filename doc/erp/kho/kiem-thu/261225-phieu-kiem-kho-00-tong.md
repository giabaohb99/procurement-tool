# Phiếu kiểm toàn phân hệ Kho trước buổi demo: phiếu tổng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | Agent 6 (thiết kế, phiếu kiểm) | Nháp, chưa chạy; chờ Agent 4 đối chiếu và chia người | bao-CR-810 |
| 0.2 | 25/12/2026 | Agent 6 | Ghi tình trạng điều kiện K1 đến K5 theo tin Điều phối trên dev 03447b55f; thêm sáu phiếu dữ liệu N4, N25. Chưa chạy | bao-CR-810 |

## 1. Mục đích

Trả lời một câu: **đưa Kho cho thủ kho, thu mua, kế toán xem được chưa**. Các lượt 1 đến 7 kiểm từng chỗ vừa sửa. Bộ này đi hết mọi
màn Kho, từng ô lọc, rồi so cùng một con số ở nhiều màn. Ví dụ tồn mã THC0004 ở Kho tổng, Tồn kho, Chi tiết một mã và
báo cáo KB03 phải là một số.

Đạt để demo khi: không có lỗi làm dừng một bước trong
[kịch bản demo](261221-kich-ban-demo-kho.md), và mọi dòng so số ở phiếu 6 đều khớp.

## 2. Bộ phiếu và thứ tự chạy

| Phiếu | Màn | Có ghi dữ liệu | Số dòng | Chạy khi nào |
|---|---|---|---|---|
| [1](261225-phieu-kiem-kho-01-nhan-hang.md) | Nhận hàng theo ĐMH | **Có**: một lần nhận, một lần sửa số | 14 | Đợt A, đầu tiên |
| [2](261225-phieu-kiem-kho-02-phieu-kho.md) | Phiếu kho: danh sách, chi tiết, bản in | Không | 15 | Đợt A, cùng lúc với phiếu 1 được |
| [3](261225-phieu-kiem-kho-03-chuyen-xuat-kiem-ke.md) | Lập phiếu chuyển, nhận hàng đi đường, phiếu xuất, kiểm kê | **Có** | 13 | Đợt B, sau phiếu 1 |
| [7](261225-phieu-kiem-kho-07-danh-muc.md) | Danh mục kho, Loại nhập xuất, Mã chưa có đơn vị | Không | 15 | Đợt B, cùng lúc với phiếu 3 được |
| [4](261225-phieu-kiem-kho-04-kho-tong-ton-kho.md) | Kho tổng, Tồn kho | Không | 15 | Đợt C, sau phiếu 3 |
| [5](261225-phieu-kiem-kho-05-chi-tiet-ma.md) | Chi tiết một mã, lô, số seri | Không | 13 | Đợt C, cùng lúc với phiếu 4 được |
| [6](261225-phieu-kiem-kho-06-bao-cao.md) | Báo cáo kho, Sổ giao dịch; so số giữa các màn | Không | 15 | Đợt D, sau cùng |
| [Lượt 7](261225-phieu-kiem-luot-7.md) | Trợ lý Kho | **Có** | theo phiếu | Riêng, khi có tài khoản thứ hai |

- Tối đa hai Agent cùng lúc. Trình duyệt có trần chín tab: mỗi Agent một tab, thêm một tab khi xem bản in, xong thì đóng.
- Đợt C, D không chạy khi phiếu 1, phiếu 3 còn đang ghi: số tồn đổi giữa chừng thì so sai. Lượt 7 ghi trên CAN0002, chạy cùng lúc được khi thiếu
  thời gian.
- Hai lỗi giao diện nhỏ Agent 2 đã sửa ở 10da76c27, có trong dev 03447b55f; còn gặp thì ghi là **lỗi**: tiêu đề cột *Phân loại hàng* bị cắt chữ ở màn Mã chưa có đơn vị; nút *Nhập
  theo đơn vị khác* tràn khỏi ô Quy cách ở phiếu nháp.

### Điều kiện trước khi chạy (Điều phối xác nhận)

| # | Điều kiện | Cần cho |
|---|---|---|
| K1 | Dev đã dựng bản có các sửa giao diện mới nhất của Agent 2 (màn Mã chưa có đơn vị, nhãn Đóng). Ghi mã build vào đây | Tất cả |
| K2 | DEMO-DMH-QC00 còn 10 Thùng CPT0234 và 1.000 Cái CHT0117 chưa nhận | Phiếu 1, 3 |
| K3 | Kho Dego Cần Thơ và Kho Lab Dego đã gắn công ty DEGO HOLDING. Màn Danh mục kho cho gắn công ty lần đầu cả khi kho đã có phiếu (luật N3 mới) | Phiếu 3, 7, lượt 7 |
| K4 | Báo cho Agent kiểm biết PN00071 (5 Cái HH00005 của công ty IDA ở Kho Lab Dego) **đã hủy hay chưa**. Điều phối hủy bằng DEGO0001; KHO_QL không có phạm vi công ty IDA nên không hủy được phiếu này | Phiếu 4, 5, 6 |
| K5 | Ba tài khoản demo Kho đã sẵn sàng: **KHO_TK** (Thủ kho: lập, xác nhận, nhận hàng; không xem giá, không hủy, không xuất tệp), **KHO_QL** (Quản lý kho: xác nhận điều chỉnh, hủy phiếu người khác lập, xem giá), **KHO_KT** (Kế toán kho: xem giá, báo cáo, xuất tệp; không xác nhận, không hủy). Người lập không tự hủy được phiếu đã xác nhận, nên phải có tài khoản thứ hai thì mới dọn được dữ liệu thử | Phiếu 1, 3 |

**Tình trạng Điều phối báo ngày 25/12, dev 03447b55f:**

| # | Tình trạng |
|---|---|
| K1 | Đạt. Bản này chưa có chữ *Kiểm lúc giao* (fe831d3c3): ô ở hộp Ghi lần nhận còn ghi *Kết quả kiểm*, không phải lỗi |
| K2 | Đạt. Điều phối đọc dev 25/12: CPT0234 đặt 20 Thùng, còn 10; CHT0117 đặt 2.000 Cái, còn 1.000 |
| K3 | Đạt. Gắn qua màn, 14 ngăn chép theo, tồn không đổi |
| K4 | PN00071 **chưa hủy**, sẽ hủy sau dòng Q3 của lượt 7. Trước lúc đó dòng tồn IDA còn 5 Cái HH00005. Không hủy khi phiếu 4, 5, 6 đang chạy |
| K5 | Đạt. KHO_QL là người duyệt chặng 1 cùng NSU209 |

**Phiếu 1 và 3 đã được Điều phối cho phép ghi thật** trên CHT0117 của DEMO-DMH-QC00, với điều kiện đủ K3 và K5. Agent 4 là người cho chạy. Chưa
đủ thì chạy trước phiếu 2 và phiếu 7 (trừ dòng D1, D5).

Thiếu K2: đừng lấy đơn khác thay. Báo Điều phối tạo thêm một ĐMH giống QC00.

## 3. Dữ liệu

### Để dành cho buổi demo, không ghi gì lên

| Loại | Mã |
|---|---|
| ĐMH | DEMO-DMH-TM02, DEMO-DMH-NM01, DEMO-DMH-NM02, DEMO-DMH-QC01 (cả bốn phải còn *Chờ nhận*) |
| Phiếu kho | PD00035 (kiểm kê nháp), PX00036 (chờ hủy), PN00067, PN00069, PN00071 |
| Lô, seri | DEMO-L11, DEMO-L12; DEMO-IC001 đến 010, DEMO-SN001 đến 010, DEMO-IT001 đến 010 |

Mở xem thì được; không bấm nút ghi, không gõ lại các số lô và seri này vào phiếu khác.

### Dùng được

| Dữ liệu | Số đã biết ngày 24/12 | Dùng ở |
|---|---|---|
| DEMO-DMH-QC00, mã CHT0117 | Đặt 2.000 Cái, đã nhận 1.000 | **Ghi** ở phiếu 1, 3 |
| DEMO-DMH-QC00, mã CPT0234; PN00063 | Nhận 10 Thùng, vào kho 1.995 Cái, thiếu 5; đơn giá 2.005,0125 | Chỉ xem |
| DEMO-DMH-NM03, mã NAP0029 | Đặt 20.000, đã nhận 11.500, còn 8.500 | Chỉ xem, mở hộp rồi đóng |
| THC0004 | Dego Cần Thơ 3.000; Kho Lab Dego 620 dùng được và 30 lỗi; tổng 3.650 | So số |
| PX00068 | NAP0029: lô DEMO-T21 7.000, lô DEMO-T22 1.000 | Chỉ xem |
| PC00030, PC00031, PC00032, PX00033 | Gửi 1.000, nhận 950, lỗi 30, hao hụt 20 | Chỉ xem |
| HH00005 | Kho Lab Dego: 7 Cái của DEGO (seri DEMO-IT004 đến 010), thêm 5 Cái của IDA nếu PN00071 chưa hủy | So số |
| PN00084 đến PX00089 (sáu phiếu dữ liệu N4, N25, Kho Lab Dego) | Mã NAP0070 và HH00005, seri theo [tệp dữ liệu](261225-du-lieu-demo-can-tao.md) mục 2. Nhập bao nhiêu xuất bấy nhiêu nên tồn cuối không đổi, chỉ thêm dòng phiếu và seri *đã ra*. PX00089 bán nội bộ cho IDA, **không** sinh phiếu nhập phía IDA | Chỉ xem |

Số thật khác số ở bảng này thì ghi lại cả hai và tìm phiếu làm đổi số (Chi tiết một mã › *Phiếu kho của mã này*). Có phiếu
giải thích được thì vẫn Đạt.

### Chuỗi số của mã CHT0117

Phiếu 1 và 3 làm một chuỗi trên cùng mã, phiếu 4 đến 6 đọc lại. Người chạy phiếu 1 điền **A** (tồn dùng được ở Dego Cần Thơ
trước khi nhận) và **L** (tồn dùng được ở Kho Lab Dego trước khi chuyển).

| Sau việc | Dego Cần Thơ | Kho Lab Dego, dùng được | Kho Lab Dego, Lỗi | Đang vận chuyển | Kho tổng tăng so với đầu |
|---|---|---|---|---|---|
| Trước khi làm | A | L | số có sẵn | số có sẵn | 0 |
| Phiếu 1: nhận 500, sửa còn 480 | A + 480 | L | không đổi | không đổi | + 480 |
| Phiếu 3: gửi 100 sang Kho Lab | A + 380 | L | không đổi | + 100 | + 480 |
| Phiếu 3: nhận 90 tốt, 5 lỗi, hao hụt 5 | A + 380 | L + 90 | + 5 | về như đầu | + 475 |
| Phiếu 3: xuất sản xuất 20 | A + 380 | L + 70 | + 5 | như đầu | + 455 |
| Phiếu 3: kiểm kê đếm thiếu 2, để **Nháp** | A + 380 | L + 70 | + 5 | như đầu | + 455 |

## 4. Không kiểm trong bộ này

- Hủy phiếu, xác nhận phiếu điều chỉnh, duyệt bằng người thứ hai: chờ tài khoản demo Kho; Điều phối làm, xem lượt 7 phần P.
- N4, N25, B5: chờ dữ liệu ở [261225-du-lieu-demo-can-tao.md](261225-du-lieu-demo-can-tao.md).
- Các việc chủ dự án đã gác (đồng bộ dữ liệu kho, chốt sổ tháng, sửa Mức tối thiểu, in seri trên phiếu): thấy thiếu thì không báo lỗi.

## 5. Gộp kết quả

Agent 4 gộp vào một tệp kết quả, xếp theo ba mức: **chặn demo** (người dùng không đi tiếp được, hoặc số sai), **nên sửa trước
demo** (chữ khó hiểu, vỡ khung), **để sau**. Mỗi lỗi ghi khu để giao đúng người.
