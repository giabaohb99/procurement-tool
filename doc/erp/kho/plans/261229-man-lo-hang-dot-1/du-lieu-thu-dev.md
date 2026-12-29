# Màn Lô hàng đợt 1: bảng tra dữ liệu thử

Tệp do `python -m app.seed_lo_hang_mau --ghi-bang <tệp>` ghi ra, đừng sửa tay. Cách bấm: `huong-dan-bam-thu.md`.

Dữ liệu thử màn Lô hàng, dựng ngày 29/12/2026; cột *còn ngày* tính theo ngày này (dựng lại hôm khác thì
số lượng giữ nguyên, số ngày còn trừ đi số ngày đã qua). Mọi mã hàng LHDEMO01..05, kho LHDEMOA và LHDEMOB.

- Bốn ô số khi gõ `LHDEMO` vào ô tìm, KHO_QL (mọi kho của công ty): Lô còn hàng **29**, Sắp hết hạn **1**, Đã hết hạn **1**, Không dùng được **1**
- Bốn ô số khi gõ `LHDEMO` vào ô tìm, KHO_TK (chỉ kho LHDEMOA): Lô còn hàng **27**, Sắp hết hạn **1**, Đã hết hạn **1**, Không dùng được **1**

| Ca | Lô | Mã hàng | Nơi làm ra | Hạn dùng (còn ngày) | Tồn KHO_QL | Đang ở (KHO_QL) | Tồn KHO_TK | Seri |
|---|---|---|---|---|---|---|---|---|
| D1 | LHD-HAI-KHO | LHDEMO01 | chưa ghi | 17/07/2027 (200) | 100 | Kho DEMO lô hàng A (thủ kho được giao): 60, Kho DEMO lô hàng B (thủ kho không được giao): 40 | 60 |  |
| D10 | LHD-CHI-HUY-GIU | LHDEMO01 | chưa ghi | 29/03/2027 (90) | 0 | - | 0 |  |
| D10 | LHD-CO-HUY | LHDEMO01 | chưa ghi | 28/05/2027 (150) | 45 | Kho DEMO lô hàng A (thủ kho được giao): 45 | 45 |  |
| D12 | L-0512 | LHDEMO01 | chưa ghi | 04/12/2027 (340) | 7 | Kho DEMO lô hàng A (thủ kho được giao): 7 | 7 |  |
| D12 | L0512 | LHDEMO01 | chưa ghi | 09/12/2027 (345) | 3 | Kho DEMO lô hàng A (thủ kho được giao): 3 | 3 |  |
| D3 | LHD-HET-HAN | LHDEMO01 | chưa ghi | 19/12/2026 (-10) | 15 | Kho DEMO lô hàng A (thủ kho được giao): 15 | 15 |  |
| D3 | LHD-KHONG-HAN | LHDEMO01 | chưa ghi | chưa ghi | 30 | Kho DEMO lô hàng B (thủ kho không được giao): 30 | không thấy |  |
| D3 | LHD-SAP-HET | LHDEMO01 | chưa ghi | 10/01/2027 (12) | 25 | Kho DEMO lô hàng A (thủ kho được giao): 25 | 25 |  |
| D4 | LHD-KHONG-DUNG (không dùng được) | LHDEMO01 | chưa ghi | 25/10/2027 (300) | 10 | Kho DEMO lô hàng A (thủ kho được giao): 10 | 10 |  |
| D5 | LHD-HET-HANG | LHDEMO01 | chưa ghi | 05/09/2027 (250) | 0 | - | 0 |  |
| D6 | LHD-TRUNG | LHDEMO01 | Nơi làm ra DEMO 1 | 27/06/2027 (180) | 12 | Kho DEMO lô hàng A (thủ kho được giao): 12 | 12 |  |
| D6 | LHD-TRUNG | LHDEMO01 | Nơi làm ra DEMO 2 | 27/07/2027 (210) | 8 | Kho DEMO lô hàng B (thủ kho không được giao): 8 | không thấy |  |
| D2 | LHD-12-01 | LHDEMO02 | chưa ghi | 17/02/2027 (50) | 4 | Kho DEMO lô hàng A (thủ kho được giao): 4 | 4 |  |
| D2 | LHD-12-02 | LHDEMO02 | chưa ghi | 27/02/2027 (60) | 5 | Kho DEMO lô hàng A (thủ kho được giao): 5 | 5 |  |
| D2 | LHD-12-03 | LHDEMO02 | chưa ghi | 09/03/2027 (70) | 6 | Kho DEMO lô hàng A (thủ kho được giao): 6 | 6 |  |
| D2 | LHD-12-04 | LHDEMO02 | chưa ghi | 19/03/2027 (80) | 7 | Kho DEMO lô hàng A (thủ kho được giao): 7 | 7 |  |
| D2 | LHD-12-05 | LHDEMO02 | chưa ghi | 29/03/2027 (90) | 8 | Kho DEMO lô hàng A (thủ kho được giao): 8 | 8 |  |
| D2 | LHD-12-06 | LHDEMO02 | chưa ghi | 08/04/2027 (100) | 9 | Kho DEMO lô hàng A (thủ kho được giao): 9 | 9 |  |
| D2 | LHD-12-07 | LHDEMO02 | chưa ghi | 18/04/2027 (110) | 10 | Kho DEMO lô hàng A (thủ kho được giao): 10 | 10 |  |
| D2 | LHD-12-08 | LHDEMO02 | chưa ghi | 28/04/2027 (120) | 11 | Kho DEMO lô hàng A (thủ kho được giao): 11 | 11 |  |
| D2 | LHD-12-09 | LHDEMO02 | chưa ghi | 08/05/2027 (130) | 12 | Kho DEMO lô hàng A (thủ kho được giao): 12 | 12 |  |
| D2 | LHD-12-10 | LHDEMO02 | chưa ghi | 18/05/2027 (140) | 13 | Kho DEMO lô hàng A (thủ kho được giao): 13 | 13 |  |
| D2 | LHD-12-11 | LHDEMO02 | chưa ghi | 28/05/2027 (150) | 14 | Kho DEMO lô hàng A (thủ kho được giao): 14 | 14 |  |
| D2 | LHD-12-12 | LHDEMO02 | chưa ghi | 07/06/2027 (160) | 15 | Kho DEMO lô hàng A (thủ kho được giao): 15 | 15 |  |
| D7 | LHD-SERI | LHDEMO03 | chưa ghi | 18/12/2028 (720) | 5 | Kho DEMO lô hàng A (thủ kho được giao): 5 | 5 | 5 |
| D8, D9 | LHD-NHIEU-PHIEU | LHDEMO04 | chưa ghi | 02/02/2028 (400) | 82 | Kho DEMO lô hàng A (thủ kho được giao): 82 | 82 |  |
| D11 | LHD-KHONG-NOI | LHDEMO05 | chưa ghi | 14/11/2027 (320) | 11 | Kho DEMO lô hàng A (thủ kho được giao): 11 | 11 |  |
| D11 | LHD-NOI-KHAC | LHDEMO05 | Nơi làm ra DEMO 2 | 25/10/2027 (300) | 9 | Kho DEMO lô hàng A (thủ kho được giao): 9 | 9 |  |
| D11 | LHD-TRUNG-TRONG | LHDEMO05 | chưa ghi | 04/11/2027 (310) | 4 | Kho DEMO lô hàng A (thủ kho được giao): 4 | 4 |  |
| D11 | LHD-TRUNG-TRONG | LHDEMO05 | Nơi làm ra DEMO 2 | 09/11/2027 (315) | 5 | Kho DEMO lô hàng A (thủ kho được giao): 5 | 5 |  |
| D12 | L-0512 | LHDEMO05 | chưa ghi | 24/11/2027 (330) | 6 | Kho DEMO lô hàng A (thủ kho được giao): 6 | 6 |  |

Chi tiết thêm:
- D10, thẻ *Đang ở đâu* của lô LHD-CO-HUY: Dùng được 45; Chờ hủy 5 (không tính vào tồn). Dòng Tổng: **45**.
- D10, thẻ *Đang ở đâu* của lô LHD-CHI-HUY-GIU: Chờ hủy 6 (không tính vào tồn); Giữ hộ 4 (không tính vào tồn). Dòng Tổng: **0**.
- D8: mã LHDEMO04 có **7** chưa ghi lô ở kho LHDEMOA, cộng lô LHD-NHIEU-PHIEU.
- D9: mã LHDEMO04 có 34 phiếu kho (một phiếu chưa ghi lô, 33 phiếu của lô LHD-NHIEU-PHIEU: 17 nhập, 16 xuất).
- D7: lô LHD-SERI có năm số seri LHDSR0001 tới LHDSR0005.
- D11, D12 dùng cho ca gõ số lô trên phiếu nhập: mã LHDEMO05 chỉ có L-0512; mã LHDEMO01 có cả L-0512 và L0512.
- D11, chốt 3: mã LHDEMO05 có hai lô LHD-TRUNG-TRONG, một lô chưa ghi nơi làm ra và một lô của Nơi làm ra DEMO 2.
