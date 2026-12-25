# Chốt ngày kiểm thử Kho 25/12/2026

Bản 0.2, 25/12/2026 15:15, Agent 4 (quản lý kiểm thử); 0.2 thêm phần M trên dev e0dc46271. Viết theo lệnh dừng mở việc mới của chủ dự án lúc 14:10.

Chi tiết từng dòng ở [261225-ket-qua-kiem-luot-8.md](261225-ket-qua-kiem-luot-8.md). Phiếu ở [261225-phieu-kiem-luot-8.md](261225-phieu-kiem-luot-8.md)
bản 0.11. Biên bản rà mã ở [261225-bien-ban-ra-gop.md](261225-bien-ban-ra-gop.md) (mục 8 đến 17) và
[../plans/261225-tro-ly-xuat-bao-cao-kho/bien-ban-ra.md](../plans/261225-tro-ly-xuat-bao-cao-kho/bien-ban-ra.md).

Dev cuối ngày: ERP và agent-hub `e0dc46271`, alembic `stock829`, `agent0018`. **Không có lỗi chặn** ở bản dev nào trong ngày.

## 1. Đã kiểm trên màn thật (dev)

| Việc | Bản dev | Kết quả |
|---|---|---|
| Quy cách theo nhà cung cấp, nút Hướng dẫn, hai lỗi giao diện (A, B, C) | 5606297c8 | Đạt (A5 không kiểm theo phiếu) |
| Kiểm lại B1 sau T4: số lô chỉ lấy từ yêu cầu hiện tại (D) | 5606297c8 | Đạt D1, D3, D4; D2 qua H5 |
| Thẻ đề xuất còn sau khi tải lại (E, T1–T13) | 5606297c8, 40e7e04d9 | Đạt; T12 đạt ở H3 |
| Việc B: tự điền đơn vị tồn theo luật mới (F) | 5606297c8 | Đạt |
| Quản theo lô đợt 1: ô Số lô, nút Xem mọi phiếu của lô, `lot_id` (G) | 40e7e04d9; G2 lại ở 250f53ac8 | Đạt |
| Lỗi nhỏ lượt 8 L8-1 đến L8-5, L8-8 (H1–H6) | 40e7e04d9 → ad3dcb35a | Đạt |
| Trợ lý xuất Excel báo cáo Kho, nút Tải báo cáo (H4) | 250f53ac8 | Đạt (c=66, KB03 40 dòng) |
| Xuất Excel theo lô, theo ngày kết thúc (R2, R4) | 80388713a | Đạt (c=67 lô DEMO-T22 1 dòng; c=68 đến 20/12) |
| Việc B hai đường ghi, tự sang sổ sau Ghi đơn vị (I) | 250f53ac8, trên DEMO-DMH-FB3 | Đạt I1, I2, I3, I5 (PN00093, khung xanh) |
| Câu *Không đủ tồn* (K1) | ad3dcb35a | Đạt (PX00094 bị chặn luật 7) |
| Nhãn Lệch đơn ghi kho tổng (K2) | ad3dcb35a | Không đạt về câu chữ (L8-11) |
| Nút Chọn quy cách (L) | 80388713a, trên DEMO-DMH-QCB2 | Đạt L1, L3, L6; L2 một phần (chưa thấy *cùng nhà lên trước* vì Cẩm Hùng chưa có hệ số) |
| Đơn ghi kho vật lý về ngăn Dùng được, ghi bù đơn cũ, nhãn Lệch mới (M1–M3) | e0dc46271, trên FB2, FB1 | Đạt (PN00097, PN00098) |
| Câu Không đủ tồn mới (M4) | e0dc46271 | Đạt một phần: hết lặp chữ, chưa nêu 5 Cái chênh |
| Năm chỗ Agent 2 tự soát: Ngày hóa đơn, lọc Chưa có số hóa đơn, ô Lô sắp hết hạn, phiếu máy sinh chỉ mở ô hóa đơn, màn Mã chưa có đơn vị | 250f53ac8 | Đạt (Agent 2 báo) |

## 2. Mới qua bài tự động, chưa kiểm tay

| Việc | Bài kiểm | Lý do chưa kiểm tay |
|---|---|---|
| Phần J: Trợ lý ghi lần nhận mà sổ kho chưa ghi (7acbe8ddb) | `test_tro_ly_ghi_lan_nhan_so_kho_cho_cr810.py` 4 đạt (SQLite local; MySQL theo Agent 3) | Chỉ có ở cổng MCP, cần khóa MCP ghi trên dev; chủ dự án quyết để sau (25/12). Dữ liệu DEMO-DMH-FC1 / DEMO-FC-01 để nguyên |
| Câu báo nhóm A, B, C (e993f70c1, f7165b23d, 5ca1284c6) | 5 tệp, 44 đạt | Câu chỉ hiện khi có lỗi thật; dev không có dòng chờ lỗi. Một phần đã thấy thật ở I1, I2, K1, L1 |
| L4 bấm Chọn quy cách hai lần ra 400 | `test_nhan_hang_ghi_lan_nhan_cr810.py` | Nút mất sau lần đầu (đúng); gọi lại thẳng thì cần token, agent không cầm token |
| L5 tài khoản ngoài phạm vi kho | `test_chon_quy_cach_*` | Không đổi tài khoản trong khung trình duyệt |
| R1, R3 (export_stock_report: đếm đủ mã khớp, dựng báo cáo một lần) | `test_tro_ly_xuat_bao_cao_kho_cr810.py` | Không quan sát được trên màn |

## 3. Chưa kiểm (kèm lý do)

| Việc | Lý do |
|---|---|
| A5 | Theo phiếu |
| I6 ca dự phòng của f41d10c21 | Cần thêm mã và ĐMH thử; bài máy chủ đã phủ |
| L2 ý *cùng nhà cung cấp lên trước* | Cần một ĐMH Cẩm Hùng mới (nhà này nay đã có hệ số 24) |
| Phiếu 2, phiếu 7 (bỏ D1, D5), lượt 7 | Lượt 7 cần chủ dự án đổi sang tài khoản KHO_QL trong khung trình duyệt |
| Câu Trợ lý tra bài hướng dẫn Kho | Khóa nhúng hết hạn mức ngày; chỉ mục HDSD Kho trên dev thiếu bài. Ghi *chờ hạn mức nhúng*, không tính lỗi |

## 4. Lỗi nhỏ còn mở

| # | Người giữ | Nội dung | Trạng thái |
|---|---|---|---|
| L8-9 | Agent 5 | Màn đơn mua ghi *Đã nhận: ... đ* theo tiền đặt khi chưa nhận | Đã sửa 2a2c4b744 (Nhân bản đơn đặt thành tiền 0), A1 sửa dữ liệu DEMO; kiểm theo bài tự động |
| L8-10 | Chủ màn đơn mua (A1 giao) | Lưu đơn mà sổ kho còn chờ: màn chỉ báo *Đã lưu đơn mua hàng* | Mở |
| L8-11 / Q-I2 | Agent 5 | Đơn ghi kho vật lý không vào sổ, nhãn Lệch câu nội bộ | **Đã sửa** 2a2c4b744, kiểm M1–M3 đạt |
| L8-12 | Agent 5 | Câu *Không đủ tồn*: tồn 7 khác 12 trên màn Tồn kho mà câu không nói 5 Cái kia | Hết lặp chữ (ea9814193); phần 5 Cái nằm ở khóa khác (lô / tình trạng / chủ hàng / thương hiệu), Agent 5 dò |
| L8-13 | Agent 2 | Nhãn Lệch bảo bấm Ghi vào sổ kho nhưng nút nằm trong phần mở rộng dòng lần giao | Mở |
| X1 | Agent 3 (nếu cần) | Câu trả lời xuất Excel theo lô không nói số dòng (model bỏ dù `note` có dặn) | Ghi nhận, không chặn |

Đã đóng trong ngày: L8-1 đến L8-8, R1 đến R4, T11, T12.

## 5. Dữ liệu DEMO để lại trên dev

| Dữ liệu | Trạng thái |
|---|---|
| PN00092 (lần nhận FA1) | Đã xác nhận |
| PX00090, PX00091 | Nháp, ghi chú *[DEMO] kiểm thẻ tải lại lượt 8* |
| DEMO-DMH-FB1 (2415), PN00098 | Lần giao 2108 nhận 10 Chai (M3), PN00098 vào ngăn Dùng được, chờ duyệt 1/2 |
| DEMO-DMH-FB2 (2416), PN00097 | Nhận 20 Chai; ghi bù PN00097 20 Chai (M2), hết Lệch, chờ duyệt 1/2 |
| DEMO-DMH-FB3 (2417), PN00093 | Nhận 20; PN00093 20 Chai chờ duyệt chặng 1/2 |
| DEMO-FB-01 | Có đơn vị tồn Chai |
| DEMO-DMH-FC1 (2418), DEMO-FC-01 | Chưa đụng, để dành kiểm tay phần J |
| PX00094 | Nháp (K1). Chưa xóa: chờ chủ dự án gật trong phiên kiểm thử, không thì A1 dọn |
| DEMO-DMH-QCB2 (2419), PN00095, PN00096 | Nhận 10 Thùng; hai phiếu 120 Cái, Đã xác nhận; quy cách CPT0234 nhà Cẩm Hùng 1 Thùng = 24 Cái |
| Hội thoại Trợ lý c=62 đến c=68 | Có tệp Excel riêng của người hỏi (không tải) |

Bẫy dữ liệu thử ghi lại cho lượt sau: các đơn DEMO-DMH-QC00, QC01, QCB1, FA1, FB1, FB2 ghi mã kho vật lý DEGOCANTHO (id 62). Trước
2a2c4b744, đường Thu mua gõ số trên các đơn này không vào sổ; từ bản đó máy dẫn về ngăn Dùng được *Dego Cần Thơ* (id 5).
