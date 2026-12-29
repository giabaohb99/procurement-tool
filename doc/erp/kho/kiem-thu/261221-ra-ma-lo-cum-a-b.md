# Biên bản rà mã lô cụm A, B (bao-CR-810)

Bản 0.25 · 22/12/2026 · Người rà: Agent 4 (rà độc lập, không phải người viết mã) · Người viết mã: Agent 5 (máy chủ), Agent 2
(giao diện, mục 7)

## Mục lục

1. [Phạm vi và cách rà](#1-phạm-vi-và-cách-rà)
2. [Kết luận](#2-kết-luận)
3. [Lỗi tìm được](#3-lỗi-tìm-được)
4. [Điểm nhỏ, ghi lại không sửa](#4-điểm-nhỏ-ghi-lại-không-sửa)
5. [Đã soát, không thấy lỗi](#5-đã-soát-không-thấy-lỗi)
6. [Việc tiếp theo](#6-việc-tiếp-theo)
7. [Giao diện nhận hàng nhiều lô](#7-giao-diện-nhận-hàng-nhiều-lô)
8. [Cụm C: tồn theo hạn, KB05, giá dòng đếm lô lạ, nạp tồn đầu kỳ](#8-cụm-c-tồn-theo-hạn-kb05-giá-dòng-đếm-lô-lạ-nạp-tồn-đầu-kỳ)
9. [Cụm D: giao diện lô trên phiếu kho và KB05](#9-cụm-d-giao-diện-lô-trên-phiếu-kho-và-kb05)
10. [Việc chờ rà ngày 22/12](#10-việc-chờ-rà-ngày-2212)
11. [Giao diện seri phần 1, 2](#11-giao-diện-seri-phần-1-2)
12. [Giao diện seri phần 3: ô Số seri trên dòng phiếu kho](#12-giao-diện-seri-phần-3-ô-số-seri-trên-dòng-phiếu-kho)
13. [Máy chủ seri cụm 6–7](#13-máy-chủ-seri-cụm-67)
14. [Kiểm lại T1, S1, S2, S4](#14-kiểm-lại-t1-s1-s2-s4-2212-sau-07e2c8e5a)
15. [Bảng dòng phiếu thiếu cột và khối Tiền trong kỳ](#15-bảng-dòng-phiếu-thiếu-cột-và-khối-tiền-trong-kỳ)
16. [Kiểm lại T5, T4 và máy chủ seri cụm 8](#16-kiểm-lại-t5-t4-và-máy-chủ-seri-cụm-8)
17. [Máy chủ seri cụm 9: tra seri, lịch sử, nạp tồn đầu kỳ](#17-máy-chủ-seri-cụm-9-tra-seri-lịch-sử-nạp-tồn-đầu-kỳ)
18. [Kiểm lại M1 và giao diện chọn seri](#18-kiểm-lại-m1-và-giao-diện-chọn-seri)
19. [Bản in phiếu kho có số lô, hạn dùng](#19-bản-in-phiếu-kho-có-số-lô-hạn-dùng)
20. [Kiểm lại V1 đến V6, W1, W2, P1 đến P3, M2](#20-kiểm-lại-v1-đến-v6-w1-w2-p1-đến-p3-m2)
21. [Lọc theo kho vật lý, hộp xác nhận, kiểm lại Y1 đến Y3](#21-lọc-theo-kho-vật-lý-hộp-xác-nhận-kiểm-lại-y1-đến-y3)
22. [Tên kho vật lý, cột Còn về, kiểm lại Y4 và Z1](#22-tên-kho-vật-lý-cột-còn-về-kiểm-lại-y4-và-z1)

## 1. Phạm vi và cách rà

| Cụm | Commit | Tệp |
|---|---|---|
| A: máy chọn lô khi xuất, đường `/api/stock/lots` | 0cbc3d3c1 | `stock/lot_service.py`, `stock/lot_controller.py`, migration `stock827`, chỗ gọi ở `doc_service.create_doc` / `update_doc` và `controller.confirm_stock_doc` |
| B: một lần nhận ĐMH nhiều lô | 131a4e2af | `goods_receipt/receiving_service.py` (`record_receipt`, `_lot_parts`, `correct_receipt`), `receiving_schema.py`, `stock/po_receipt_sync.summarize_deliveries` |

Đối chiếu với thiết kế `../tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` bản 0.4, mục 3.1, 3.3, 4, 4.1, 5, 7. Năm hướng soát: đúng số
(tách dòng, chia `qty`, `sale_amount`, đơn vị giao dịch), tranh chấp đồng thời, quyền và phạm vi, giao dịch, ca biên. Mỗi lỗi có
một bài dựng lỗi ở `test/backend/test_kho_lo_ra_ma_cum_ab_cr810.py`; bài chạy đỏ trên mã gốc trước khi sửa.

## 2. Kết luận

Bốn lỗi thật. Hai lỗi đã sửa ngay ở `lot_service.py` (nhỏ, rõ, không đổi thiết kế). R4 Agent 5 sửa ở f3aa2c048, người rà đã
đọc lại mã và chạy lại bài. R3 Agent 5 sửa máy chủ (8be07b690), Agent 2 sửa hộp xác nhận (05a064e4d); người rà đã đọc lại hai đầu và chạy lại bài.

| # | Lỗi | Mức | Trạng thái |
|---|---|---|---|
| R1 | Gộp dòng máy chọn giữ đơn vị giao dịch cũ, lần lưu sau mất hàng | Sai số, mất số lặng lẽ | **Đã sửa** |
| R2 | Chia lại lúc xác nhận không tính dòng người chọn cùng lô | Chặn nhầm luật 7 | **Đã sửa** |
| R3 | Xác nhận đã đọc cảnh báo mà máy chia lại sang lô hết hạn thì ghi sổ luôn | Bỏ qua cảnh báo luật 14 | **Đã sửa** (Agent 5 8be07b690, Agent 2 05a064e4d) |
| R4 | Sửa số nhận tìm lại lô theo số lô + nhà cung cấp của ĐMH | Hàng sang lô mới trùng số | **Đã sửa** (Agent 5, f3aa2c048) |

## 3. Lỗi tìm được

### R1. Gộp dòng máy chọn giữ đơn vị giao dịch cũ (đã sửa)

- **Chỗ:** `lot_service._merge`, gọi từ `reset_auto_lots` (đổi kho, công ty của phiếu) và `refresh_auto_lots` (lúc xác nhận).
- **Dựng lỗi:** phiếu xuất hai dòng cùng mã, dòng 1 gõ 5 cuộn × 10 = 50 cái, dòng 2 gõ 30 cái; cả hai máy chọn cùng lô. Đổi kho
  của phiếu: máy gộp thành một dòng 80 cái nhưng dòng vẫn ghi 5 cuộn. Lần lưu sau giao diện gửi lại `entry_qty = 5`,
  `doc_service.apply_entry_unit` tính lại `qty = 50`: mất 30 cái, không câu báo nào. Phiếu xác nhận ngay thì sổ đúng 80 nhưng mẫu
  in ghi 5 cuộn.
- **Sửa:** gộp từ hai dòng trở lên mà có dòng mang đơn vị giao dịch thì dòng gộp đổi hẳn sang đơn vị tồn, ghi chú *đã đổi sang
  đơn vị tồn khi tách lô*, đúng như lúc tách (08 mục 4.1, dòng *Đơn vị giao dịch*).
- **Bài:** `test_r1_gop_dong_may_chon_khi_doi_kho_khong_giu_don_vi_giao_dich_cu`.

### R2. Chia lại lúc xác nhận không tính dòng người chọn cùng lô (đã sửa)

- **Chỗ:** `lot_service.refresh_auto_lots`: chỉ so số còn của lô với phần **dòng máy chọn của nhóm đang xét**.
- **Dựng lỗi:** lô A1 (hạn gần) có 120, lô A2 có 300. Phiếu xuất: dòng máy chọn 60 lấy A1, dòng người chọn 50 cũng A1. Phiếu khác
  xuất 30 của A1, còn 90. Lúc xác nhận máy thấy 60 ≤ 90 nên không chia lại, nhưng cả phiếu cần 110 của A1: luật 7 chặn *Không đủ
  tồn* dù A2 còn 300. Thiết kế 3.3 nói tổng đủ thì luật 7 không chặn.
- **Sửa:** cộng mọi dòng giảm tồn của phiếu theo từng lô (dòng người chọn và dòng máy chọn của nhóm giữ chỗ khác), so với số còn
  của lô. Thiếu thì gộp nhóm máy chọn rồi chia lại; `fill_lots_by_expiry` sẵn đã trừ phần các dòng khác đang giữ.
- **Bài:** `test_r2_chia_lai_luc_xac_nhan_tinh_ca_dong_nguoi_chon_cung_lo`.

### R3. Đã đọc cảnh báo rồi máy mới chia lại sang lô hết hạn (đã sửa)

- **Chỗ:** `stock/controller.confirm_stock_doc`: `refresh_auto_lots` chạy rồi `post_stock_doc(acknowledged=data.acknowledged)`.
- **Dựng lỗi:** lô OK1 còn hạn có 50, lô EXP1 hết hạn có 100. Phiếu xuất 50: máy chọn OK1, bản xem trước không có cảnh báo. Phiếu
  khác lấy 45 của OK1. Người xác nhận bấm Đồng ý (`acknowledged: true`, đã đọc cảnh báo của bản xem trước): máy chia lại 5 OK1 +
  45 EXP1 và ghi sổ luôn. Cảnh báo luật 14 *lô đã quá hạn dùng* không ai được thấy.
- **Hướng sửa (cần hai bên):**
  - Máy chủ: `refresh_auto_lots` trả `True` (có chia lại) thì coi như chưa đọc cảnh báo, gọi `post_stock_doc` với
    `acknowledged=False`.
  - Giao diện: `handleAgree` ở `stock-doc-detail-page.tsx` đang coi mọi lần trả 200 là đã xác nhận. Nhận `posted = false` thì phải
    giữ hộp mở với danh sách cảnh báo mới. Tệp này Agent 2 đang sửa (N1..N4).
- **Đã sửa:** máy chủ (8be07b690) chia lại thì không tính `acknowledged`, còn cảnh báo thì trả `posted = false` kèm
  `lots_reassigned = true`; bấm lần hai thì ghi sổ. Hộp xác nhận (05a064e4d) nhận `posted = false` thì giữ mở, hiện câu *Tồn đã
  đổi, máy đã chọn lại lô*, nạp lại phiếu.
- **Bài:** `test_r3_...` (đã bỏ `xfail`, thêm bước bấm lần hai) và ba bài ở `stock-doc-detail-page.test.tsx`.

### R4. Sửa số nhận tìm lại lô theo số lô (đã sửa)

- **Chỗ:** `goods_receipt/receiving_service.correct_receipt` dựng `ReceiptLotIn(lot_no, mfg_date, exp_date, qty)` từ lô cũ rồi gọi
  `record_receipt`, nơi `_lot_parts` gọi `ensure_lots` với nhà cung cấp của ĐMH.
- **Dựng lỗi:** nhận 60 lô S1, sau đó người có `stock.write` sửa nơi làm ra của lô S1 ở KB05 (`PATCH /lots`, thiết kế 3.5 cho
  sửa). Sửa số nhận 60 thành 45: không tìm thấy (S1, nhà cung cấp ĐMH) nên máy tạo lô S1 **mới**. Phiếu mới ghi lô mới, hai lô
  cùng số S1 cùng mã.
- **Hướng sửa:** lần ghi lại trỏ thẳng id lô của dòng cũ, không tìm lại theo tên. Ví dụ `ReceiptLotIn` thêm thuộc tính riêng
  (`PrivateAttr`, không nhận từ JSON) mang `lot_id`; `_lot_parts` dùng id đó và chỉ gọi `ensure_lots` cho phần không có id.
  `receiving_service.py` và `ReceiptLotIn` là tệp Agent 5 đang sửa nên để Agent 5 làm.
- **Đã sửa** (Agent 5, f3aa2c048): đúng hướng trên; `correct_receipt` đặt `_lot_id` của dòng cũ, `_lot_parts` chỉ gọi
  `ensure_lots` cho lô chưa có id. Đã bỏ dấu `xfail`.
- **Bài:** `test_r4_sua_so_nhan_giu_dung_lo_cu_khi_noi_lam_ra_cua_lo_da_sua`.

## 4. Điểm nhỏ, ghi lại không sửa

Cột *Trước demo*: điều phối hỏi điểm nào nên sửa trước buổi demo. Không điểm nào cần; lý do ở từng dòng.

| # | Điểm | Vì sao không sửa | Trước demo |
|---|---|---|---|
| N1 | `GET /lots?q=` dùng `LIKE '%q%'` không thoát `%`, `_`: gõ `%` ra mọi lô của mã | Chỉ là ô gợi ý, không lộ số tồn, đã khoanh theo mã và luật *lô có dòng sổ hoặc do mình tạo* | Không: kịch bản demo không gõ `%` |
| N2 | Một lần nhận gõ cùng số lô hai lần với hai ngày khác nhau: lô lấy ngày của lần đầu, ngày lần sau bị bỏ không báo | Đúng luật *lô đã có chỉ điền ngày đang trống* (08 mục 4); giao diện nên chặn trùng số lô trong một hộp | Đã xong: hộp *Ghi lần nhận* (bd85b7584) báo *Số lô … ghi hai lần* và không cho gửi |
| N3 | `ensure_lots` trả 409 ở bước 1b thì lần giao mới (số 0) của bước 1 nằm lại | Cùng kiểu với lỗi bước 2 có sẵn (`SyncError` sau khi commit bước 1); lần giao rỗng không cộng số | Không: chỉ xảy ra khi hai người tạo cùng một lô trong cùng tích tắc |
| N4 | Đổi **ngày** của phiếu không chọn lại lô (chỉ đổi kho, công ty mới chọn lại) | Đúng thiết kế 4.1 dòng *Lưu lại*; lô còn hạn hay hết hạn có thể đổi theo ngày. Lúc xác nhận vẫn có cảnh báo luật 14 | Không: đúng thiết kế |
| N5 | Số luật 41, 42 (seri) đã giữ chỗ ở sổ `rules.RULE_TITLES` | Cụm C thêm luật nhớ khai vào sổ, bài `test_so_luat_kho_khong_trung.py` canh | Không: chỉ là nhắc |

## 5. Đã soát, không thấy lỗi

- **Tách dòng:** tổng `qty` các dòng tách bằng số gốc; `sale_amount` làm tròn đồng, dòng cuối nhận phần dư; `qty_requested` chia
  theo tỷ lệ, dòng cuối nhận phần dư; phiếu chuyển ghi lô nhận theo lô đi; *Đổi lô, gộp lô* không bị tách; dòng đếm, dòng trả
  nhà cung cấp, dòng điều chỉnh tăng không bị xét.
- **Trùng khóa lô:** khóa duy nhất dùng cột tính `supplier_key = COALESCE(supplier_id, 0)` nên lô không nơi làm ra cũng không
  trùng được; `ensure_lots` lùi rồi đọc lại, lần hai 409.
- **Quyền:** `GET /lots` (`stock_doc.read` hoặc `goods_receipt.write`, không số tồn), `POST` (`stock_doc.create` hoặc
  `goods_receipt.write`), `PATCH` (`stock.write` phủ mọi pháp nhân đang giữ tồn của lô, N9) đúng bảng 7.2.
- **Giao dịch:** chia lại lúc xác nhận ghi trong giao dịch đọc rồi `commit` trước khi mở giao dịch xác nhận; phiếu bị chặn vẫn là
  nháp với dòng đã theo tồn mới (đúng 4.1). Gửi ô *Thực xuất* thì không chia lại.
- **Nhận nhiều lô:** tổng các lô vượt số nhận bị chặn trước khi ghi; kho chưa bật sổ bỏ lô kèm cảnh báo và không tạo lô; tổng hợp
  lần giao gom theo phiếu (một phiếu nhiều lô là một lần nhận); sửa số phiếu nhiều lô bắt gửi từng lô, dòng phiếu khác bị chặn.

## 6. Việc tiếp theo

1. R3, R4 đã xong. Hợp đồng R3: chia lại thì trả `posted = false` kèm cảnh báo mới (kiểu trả như xem trước); lần bấm hai
   không cần mã riêng vì phần chia lại đã lưu, máy không chia nữa.
2. N2 đã xong ở giao diện (bd85b7584 chặn trùng số lô trong một hộp).
3. G4 đạt trên dev (ảnh 1024 sau sửa). Còn lại: G1 gợi ý lô cũ (Agent 2 đang làm); cụm C (Agent 5: `/balances` có hạn dùng, hai lọc KB05, kiểm kê lô lạ, nạp tồn đầu kỳ có lô) và cụm
   seri (plan bước 6 đến 10, làm sau) rà độc lập khi đẩy.

## 7. Giao diện nhận hàng nhiều lô

Rà commit bd85b7584 của Agent 2: hộp *Ghi lần nhận* (khối lô), danh sách lần nhận có lô, hộp *Sửa số nhận* từng lô. Đối chiếu
với tệp 08 mục 3.1 và 5, với mã máy chủ sau f3aa2c048 (`ReceiptIn.lots`, `CorrectIn.lots`, `summarize_deliveries`), và với ảnh
chụp dev ở `../du-lieu/261221-nhan-hang-nhieu-lo/`.

**Kết luận:** không thấy lỗi sai số hay sai hợp đồng. Bốn chỗ lệch thiết kế hoặc chưa làm, không chặn demo.

| # | Chỗ | Lệch | Đề nghị | Trước demo |
|---|---|---|---|---|
| G1 | Ô số lô | Thiết kế 3.1: gõ tới đâu gợi ý lô đã có của mã, chọn lô cũ thì điền sẵn hai ngày. Chưa làm. Gõ trùng số lô đã có mà khác ngày thì máy chủ giữ ngày cũ, không báo (luật *lô đã có chỉ điền ngày đang trống*, mục 4): người nhận tưởng đã ghi ngày mới | Thêm gợi ý từ `GET /api/stock/lots?product_id=&q=`; ít nhất báo *Lô đã có, giữ ngày cũ* | Không. Kịch bản demo dùng lô mới, hoặc gõ đúng ngày cũ |
| G2 | Hạn dùng trước ngày sản xuất | Thiết kế 3.1: chỉ là chữ nhắc dưới ô, không chặn lưu. Hộp đang đưa vào danh sách lỗi và chặn *Xác nhận* (`lotErrors`). Máy chủ không chặn | Chủ dự án chọn: giữ chặn (sửa thiết kế) hoặc đổi thành chữ nhắc | Không |
| G3 | Dòng phụ dưới hạn dùng | Thiết kế ghi *tính từ ngày sản xuất + 730 ngày* ở từng dòng; hộp ghi một câu chung dưới bảng | Để vậy được | Không |
| G4 | Bề rộng 1024 | Dòng mở rộng của lần giao nằm trong bảng cuộn ngang: danh sách lô ở bên trái và hai nút *Sửa số nhận*, *Hủy lần nhận* ở bên phải không cùng hiện, phải cuộn (ảnh `nut-sua-bi-day-phai-1024.jpg`). Ở 1440 đủ | Đưa khối *Các lần nhận* ra ngoài vùng cuộn ngang của bảng | Không: màn chiếu 1440 (kịch bản demo mục điều kiện) |

**Đã soát, khớp:**

- Hợp đồng: `lots` gửi theo đơn vị ĐMH, chỉ dòng có số lô và số dương; trống hết thì không gửi (lần nhận như cũ). Sửa số phiếu
  nhiều dòng gửi `lots: [{line_id, qty}]` chỉ dòng đã đổi, không gửi `qty`, đúng `CorrectIn`; dòng không gửi máy chủ giữ số cũ
  chính xác (không qua số lẻ đã làm tròn của giao diện).
- Phiếu một dòng có lô vẫn sửa bằng một ô; máy chủ giữ đúng lô (R4).
- Chặn ở hộp trùng điều kiện máy chủ: tổng lô vượt số nhận, quá 50 lô, số lô quá 50 ký tự, số âm, mọi lô về 0 (nhắc *Hủy lần
  nhận*), số mới bằng số cũ. So trùng số lô không phân biệt hoa thường như `_find_lot`.
- Kho chưa dùng sổ kho thì không có nút *Thêm lô*; đổi kho qua lại không mất dòng đã gõ, nhưng không gửi khi kho chưa bật sổ.
- Hạn dùng tự tính theo lịch địa phương, không lệch một ngày; người dùng tự chọn hạn thì máy thôi tự điền.
- Danh sách lần nhận: một dòng mỗi phiếu, lô liệt kê bên dưới, phần không lô ghi *Không lô*; phiếu một dòng không lô không hiện
  danh sách lô (như cũ).
- HDSD (seed_help_kho, tài liệu 09 mục nhận hàng) tả đúng hành vi hộp, kể cả ví dụ số còn chưa gán lô.

**Điều phối chốt (21/12):**

| # | Kết luận | Ai làm | Khi nào |
|---|---|---|---|
| G1 | Làm gợi ý lô cũ | Agent 2 | **ĐẠT** 1b2b2f920, còn một điểm sau (G1a) |
| G2 | Theo thiết kế: chữ nhắc dưới ô, không chặn *Xác nhận* (luật chung không chặn). **Chủ dự án xác nhận 21/12: tạm thời chỉ nhắc**, ghi ở 08 quyết định 9 | Agent 2 | **Xong** 05a064e4d; dòng có số mà trống số lô cũng chỉ nhắc |
| G3 | Để vậy | | |
| G4 | Đưa khối *Các lần nhận* ra ngoài vùng cuộn ngang | Agent 2 | **ĐẠT** 05a064e4d (khối chi tiết dính trái, rộng bằng phần nhìn thấy). Ảnh dev 1024: `../du-lieu/261221-nhan-hang-nhieu-lo/chi-tiet-lan-nhan-lo-1024-sau-g4.jpg`, lô và hai nút cùng trong tầm nhìn |

**Rà G1 (1b2b2f920, Agent 2):** `GET /api/stock/lots` thêm `supplier_code`; hộp *Ghi lần nhận* gợi ý lô cũ của mã theo nhà cung
cấp của đơn, gõ trùng thì điền sẵn hai ngày, gõ ngày khác ngày đã lưu thì nhắc *máy giữ ngày cũ*.

- Khóa nhà cung cấp khớp `_lot_parts`: cùng `Supplier.code == po.supplier_code` (cột `code` là unique nên `.scalar()` không
  vỡ), đơn không có mã nhà cung cấp thì cả hai cùng lấy lô không nhà cung cấp (`coalesce(supplier_id, 0) = 0`). Hộp chỉ có một
  chỗ gọi (`receiving-detail-page.tsx`), có truyền `po.supplier_code`.
- So trùng số lô như `_find_lot` (bỏ khoảng trắng hai đầu, không phân biệt hoa thường). Gõ dần từng chữ: khớp lô cũ thì điền
  ngày, gõ tiếp sang số khác mà hai ngày chưa sửa thì xóa lại, không để lô mới mang nhầm ngày lô cũ.
- Lô cũ chỉ có hạn dùng, người dùng đã chọn ngày sản xuất: máy chủ điền ngày sản xuất đang trống, giữ hạn cũ; hộp nhắc đúng
  phần hạn dùng.
- Kiểm: ba tệp bài lô máy chủ 32 đạt (có bài lọc theo nhà cung cấp mới); ruff sạch; typecheck 0; vitest `receipt-lots`,
  `receipt-record-dialog` 38 đạt.

| # | Điểm | Đề nghị | Trước demo |
|---|---|---|---|
| G1a | Hộp hỏi `/lots` một lần, không gửi `q`, trần 50 lô xếp hạn gần trước. Mã có hơn 50 lô của cùng nhà cung cấp thì các lô hạn xa (thường là lô vừa nhận gần đây, đúng lô hay giao bù) bị cắt: không gợi ý, không nhắc *giữ ngày cũ*, quay lại đúng lỗi G1 | Danh sách trả đủ 50 lô thì hỏi thêm một lần theo số lô đang gõ (`q`, chờ người dùng ngừng gõ) và so trùng trên kết quả đó | Không: dữ liệu lô mới bắt đầu, chưa mã nào gần 50 lô |
| G1b | Lô do người khác tạo mà chưa có dòng sổ (vd tạo ở phiếu nháp) không hiện trong `/lots` (luật *lô có dòng sổ hoặc do mình tạo*), nhưng `ensure_lots` vẫn tìm thấy và giữ ngày cũ của lô đó | Để vậy: ca hiếm, luật hiện lô là chủ ý (không lộ lô người khác đang nháp) | Không |

**Rà G1a (26ae01959, Agent 2, chỉ giao diện):** danh sách gợi ý đủ 50 lô thì hỏi thêm `/lots?q=` theo số lô vừa gõ (chờ 300 ms),
gộp bỏ trùng theo id, lô về muộn thì điền ngày cho dòng đang trùng mà còn trống ngày (một lần). **ĐẠT.** Chưa đủ 50 thì không hỏi
thêm; `fillFromLots` không ghi đè ngày người dùng đã gõ và không chạy lặp (dòng đã mang `filledFrom` thì bỏ qua). Kiểm: typecheck 0,
eslint các tệp sửa 0, vitest `receipt-lots` + `receipt-record-dialog` 41 đạt.

| # | Điểm | Đề nghị | Trước demo |
|---|---|---|---|
| G1c | Chỉ hỏi thêm theo dòng vừa gõ. Gõ sang dòng 2 thì lô hỏi thêm của dòng 1 rơi khỏi danh sách: ngày đã điền giữ nguyên, nhưng câu nhắc *máy giữ ngày cũ* của dòng 1 không còn nếu người dùng gõ khác ngày | Gộp kết quả hỏi thêm theo mọi số lô đang có trên bảng, hoặc giữ lô đã khớp trong `filledFrom` để so | Không: chỉ khi mã có trên 50 lô |
| G1d | `q` của máy chủ là *chứa chuỗi* (`LIKE`), vẫn trần 50, xếp theo hạn. Gõ `A1` với mã có trên 50 lô chứa `A1` (A10, A11, ... A199) thì lô `A1` vẫn có thể bị cắt | Máy chủ xếp lô trùng đúng số đang gõ lên đầu khi có `q` | Không |


## 8. Cụm C: tồn theo hạn, KB05, giá dòng đếm lô lạ, nạp tồn đầu kỳ

Rà commit 1aa3da41f của Agent 5: `/api/stock/balances` trả `exp_date`, `order=expiry`; KB05 hai lọc *Chưa có hạn dùng*, *Gồm
hàng không lô*; dòng đếm lô lạ điền sẵn giá bình quân (08 mục 3.4); nạp tồn đầu kỳ có ba cột lô (mục 3.7). Bài dựng lỗi ở
`test/backend/test_kho_lo_ra_ma_cum_c_cr810.py`.

**Kết luận:** một lỗi thật, đã sửa. Phần còn lại khớp thiết kế.

### C1. Thủ kho lập phiếu đếm thì giá lô lạ bị xóa (đã sửa)

- **Chỗ:** `stock/controller.create_stock_doc` và `copy_stock_doc` gọi `_clear_money` sau `create_doc` khi người lập thiếu
  `stock_value.read`. `create_doc` vừa chạy `refresh_count_lines` điền giá bình quân cho dòng lô lạ, `_clear_money` xóa luôn.
- **Dựng lỗi:** ngăn có lô B1 10 cái giá 1.000, lô B2 30 cái giá 2.000. Thủ kho (không quyền giá) lập phiếu kiểm kê, đếm thấy 5
  cái lô LA9 chưa có trong sổ. Dòng không có giá. Kế toán xác nhận ngay (không ai lưu lại phiếu): lô LA9 vào sổ giá trị 0, kèm
  cảnh báo 13. Đúng điều mục 3.4 muốn tránh, và thủ kho chính là người hay lập phiếu đếm. Lưu lại phiếu một lần thì máy điền lại
  (đường sửa không xóa ô tiền mà bỏ ô khỏi dữ liệu gửi lên), nên lỗi chỉ ở lần tạo và lần chép.
- **Sửa:** `_clear_money` xóa ô tiền xong thì gọi lại `count_service.refresh_count_lines`: giá máy điền không phải số người
  thiếu quyền gõ. Phiếu không phải phiếu đếm nháp thì hàm này không làm gì.
- **Bài:** `test_c1_thu_kho_khong_quyen_gia_lap_phieu_dem_lo_la_van_giu_gia_binh_quan` (đỏ trước khi sửa, xanh sau; xác nhận ra
  giá trị 5 × 1.750 = 8.750).

### Trả lời ba câu Agent 5 hỏi

| # | Câu | Kết luận |
|---|---|---|
| 1 | Giá bình quân: hàng của công ty, số dương, cùng công ty, cùng ngăn, mọi tình trạng | Đúng mục 3.4 (*các dòng tồn khác cùng ngăn*). Hàng lỗi thường ở ngăn Lỗi riêng nên ít khi kéo giá |
| 2 | Chỉ điền khi `unit_cost` trống; người không quyền giá lưu lại thì máy điền lại | Người không quyền giá **không gửi được** `unit_cost` (`_strip_money` bỏ ô khỏi dữ liệu), dòng đang có giữ số cũ, kể cả giá kế toán đã sửa. Chỉ người có quyền giá xóa trắng ô thì máy điền lại bình quân: chấp nhận được. Lỗ hổng thật nằm ở lần tạo (C1) |
| 3 | Dòng đếm không lô có số sổ 0 thì không điền giá, giữ cảnh báo 13 | Đúng phạm vi mục 3.4 (chỉ nói lô lạ) |

### Điểm nhỏ, không sửa

| # | Điểm | Vì sao không sửa |
|---|---|---|
| C2 | Giá điền lúc lưu. Nếu sau đó có phiếu khác nhập vào chính lô đó ở ngăn này (số sổ không còn 0) trước khi xác nhận, dòng vẫn mang giá bình quân lúc lưu, hàm xác nhận dùng giá đó thay vì giá của dòng tồn | Ca hiếm; giá vẫn hợp lý; lưu lại phiếu không đổi vì ô giá đã có số |
| C3 | `order=expiry` xếp theo ngày hôm nay, còn máy chọn lô khi xuất xếp theo **ngày phiếu** | Chỉ là thứ tự hộp gợi ý; phiếu ghi lùi ngày mới thấy khác |

### Đã soát, khớp

- `pick_order_sql` cùng thứ tự `lot_pick_order`: hạng (còn hạn, không hạn, không lô, hết hạn), rồi hạn, rồi id lô, rồi id dòng
  tồn. Bấm xếp theo cột thì cột thắng `order`.
- KB05 nối ngoài khi bật *Gồm hàng không lô*: lọc *hết hạn*, *không dùng được* vẫn loại dòng không lô (ô lô trống); *Chưa có hạn
  dùng* chỉ lấy lô thật chưa ghi hạn. Dòng có `lot_id` để mở chi tiết lô.
- Nạp tồn đầu kỳ: chạy thử không tạo lô; lô tạo sau khi gỡ phiếu nháp cũ và đã commit, trước khi lập phiếu; số lô quá 50 ký tự báo
  lỗi dòng; cùng số lô khác hoa thường gộp về một lô; tồn đầu kỳ không có nơi làm ra. Tệp mẫu cũ không có ba cột lô vẫn nạp như cũ.
- Kiểm: bài C1, `test_kho_lo_cum_c_cr810.py`, `test_kho_kiem_ke_nhe.py` 35 đạt; ruff sạch.

## 9. Cụm D: giao diện lô trên phiếu kho và KB05

Rà commit c0d11d925 của Agent 5: ô Lô sửa được trên dòng phiếu (hộp chọn lô, tạo lô, nút *Không lô*), hộp chi tiết lô mở từ KB05,
cột hạn dùng ở màn tồn theo kho, `GET /api/stock/lots/{id}`, `exp_date` ở `stock_matrix`. Bài dựng lỗi ở
`frontend-v2/src/modules/inventory/components/stock-lot-picker.review.test.tsx` (tệp này gỡ ngày 29/12/2026: lô không còn tạo lúc gõ, bài thay thế là `stock-lot-input.test.tsx`).

**Kết luận:** một chỗ lệch thiết kế có hậu quả dữ liệu (D1), Agent 5 đã sửa ở d30071892, Agent 4 kiểm lại ĐẠT. Phần còn lại khớp.

### D1. Tạo lô ở phiếu nhập tay không lấy nơi làm ra từ đối tác của phiếu (đã sửa, ĐẠT)

- **Thiết kế 3.2:** *Nơi làm ra lô lấy từ ô đối tác của phiếu nếu có.*
- **Mã:** `StockLotPicker` gọi `POST /api/stock/lots` chỉ với `product_id`, `lot_no`, hai ngày; ngữ cảnh dòng
  (`StockDocLineFieldContext`) không mang `partner_id` của phiếu.
- **Hậu quả:** khóa lô gồm mã + nơi làm ra + số lô. Lô N2612-01 nhận qua ĐMH của nhà cung cấp 7 và lô cùng số nhập tay từ chính nhà
  cung cấp đó (phiếu ghi đối tác 7) thành **hai lô**, KB05 hiện hai dòng cùng số, xuất theo hạn tách đôi. Danh sách gợi ý của hộp
  cũng không lọc theo đối tác nên có thể chọn nhầm lô của nhà cung cấp khác.
- **Đề nghị:** thêm `lotSupplierId` (= `header.partner_id`) vào ngữ cảnh dòng ở hai chỗ gọi của `stock-doc-detail-page.tsx`,
  `stock-doc-lines-table.tsx`, `stock-doc-line-dialog.tsx`; hộp gửi `supplier_id` khi tạo và hỏi `/lots?supplier_code=` hoặc lọc
  theo `supplier_id` như G1.
- **Bài:** `it.fails('gửi supplier_id = partner_id của phiếu khi bấm Tạo lô')`. Đã thử bỏ dấu: bài đỏ đúng chỗ thiếu
  `supplier_id`. Sửa xong bỏ dấu `.fails`.

### Kiểm lại D1 (21/12, sau d30071892)

- Màn chi tiết phiếu truyền `lotSupplierId={header.partner_id}` (hai chỗ: bảng dòng và hộp dòng); ô lô ở dòng nhập nhận
  `supplierId`, *Tạo lô* gửi `supplier_id`, gợi ý ở dòng nhập chỉ bày lô cùng nhà cung cấp; dòng lấy hàng ra không lọc.
- Bài rà `stock-lot-picker.review.test.tsx` đã bỏ `.fails` và xanh; `stock-lot-picker.test.tsx` thêm bài lọc gợi ý. Hai tệp 7 đạt.
- Còn lại cùng gốc D3: lọc theo nhà cung cấp làm ở máy khách, sau trần 50 lô; mã có trên 50 lô của nhiều nơi thì lô của nhà
  cung cấp này có thể nằm ngoài gợi ý. Điểm nhỏ, không chặn.

### Điểm nhỏ, không sửa

| # | Điểm | Vì sao không sửa |
|---|---|---|
| D2 | `GET /lots/{id}` chỉ cần `stock.read`, không lọc phạm vi: người có phạm vi một công ty gõ id vẫn đọc được lô bất kỳ (số lô, ngày, nơi làm ra, ghi chú Lab) | Lô không có công ty; không lộ số tồn, giá. Cùng mức với `GET /lots` đã rà ở mục 5. Nếu muốn chặt: chỉ trả lô có dòng tồn trong phạm vi người xem |
| D3 | Hộp tạo lô ở dòng nhập so trùng trên danh sách gợi ý (trần 50). Lô đã có mà nằm ngoài 50 thì nút *Tạo lô* vẫn hiện; máy chủ trả lô cũ, ngày gõ bị bỏ, không nhắc | Cùng gốc G1a, G1d; chỉ khi mã có trên 50 lô |

### Đã soát, khớp

- `lot_source` gửi lên đúng: chọn lô hay *Không lô* là người chọn (1); đổi mã thì xóa lô, về *chưa chọn* để máy chọn lại; dòng giữ
  `lot_source` của máy (2) khi lưu lại. Khớp `_apply_lot_source`.
- Lô khóa ở dòng theo ĐMH, dòng trả nhà cung cấp (theo dòng gốc), dòng đếm đã có số sổ; dòng đếm lô lạ và dòng nhập chọn hoặc tạo lô.
- Dòng lấy hàng ra (xuất, chuyển, dòng giảm gõ tay) bày tồn theo hạn ở kho của phiếu, gộp cùng lô; người thiếu `stock.read` chỉ thấy số
  lô, hạn dùng.
- Hộp chi tiết lô chỉ gửi ô đã đổi (`PATCH` dùng `exclude_unset`), xóa trắng ngày gửi `null`; KB05 chỉ mở hộp ở dòng có lô (dòng
  *không lô* khi bật lọc không mở).
- Kiểm: vitest phân hệ kho 81 tệp, 1.088 đạt và 1 bài *chờ sửa* (D1); typecheck 0; eslint tệp mới 0; máy chủ
  `test_kho_lo_cum_c_cr810.py`, `test_kho_ba_cap_cr810.py`, `test_kho_lo_ra_ma_cum_c_cr810.py` 34 đạt.

## 10. Việc chờ rà ngày 22/12

Cuối ngày 21/12 mọi bài kiểm đã chạy xong, không còn bài chạy dở. Các việc dưới đây chờ người viết mã đẩy rồi mới rà:

| # | Việc | Chờ ai | Rà theo |
|---|---|---|---|
| 1 | D1 kiểm lại: hộp *Tạo lô* gửi `supplier_id` = nhà cung cấp của phiếu, gợi ý lô lọc theo nhà cung cấp | Xong 21/12 | ĐẠT, xem mục 9 *Kiểm lại D1* |
| 2 | Máy chủ seri cụm 6–7 (hai bảng seri, `serial_service`: tách chữ dán, dải số, `serial_nos` trên dòng phiếu và `ReceiptIn`, lưu nháp) | Xong 22/12 | Mục 13: K1 đã sửa (405aab07d), ĐẠT |
| 3 | Máy chủ seri cụm 8 (xác nhận, hủy, luật 41, 42, nhận chuyến đi đường) | Agent 5 đẩy | P2, P3, N1, N7 |
| 4 | Máy chủ seri cụm 9 (`/api/stock/serials`: tìm, lịch sử, parse; nạp tồn đầu kỳ cột seri) | Agent 5 đẩy | N5, N6 |
| 5 | Giao diện ô seri trên dòng phiếu kho | Mở lại 22/12 | T5 (mục 15): bảng dòng không có cột *Số seri*; chờ Agent 2 sửa |
| 6 | Giao diện seri phần 1 (hộp nhập seri, *Ghi lần nhận*) và phần 2 (màn *Số seri*, lịch sử) | Xong 22/12 | Mục 11 |

Mỗi việc rà xong ghi thêm một mục vào biên bản này (bản 0.8 trở đi) và báo A1.

## 11. Giao diện seri phần 1, 2

Rà 22/12: 93e1940cd (hộp nhập seri dùng chung, *Ghi lần nhận* gửi seri, thẻ nhận hàng hiện seri) và 990247365 (màn *Số seri*
`/inventory/serials`, hộp lịch sử). Đối chiếu `hop-dong-api-seri.md` mục 2 đến 6 và 8, thiết kế 08 mục 3.6.

**Kết luận:** khớp hợp đồng, không lỗi chặn. Máy chủ cụm 6–7, 9 chưa đẩy nên mới kiểm bằng bài kiểm có dữ liệu giả; khi máy chủ
lên thì bấm thử thật trên trình duyệt (dán, quét, dải số, ghi lần nhận nhiều lô có seri, tra seri, mở lịch sử).

### Đã soát, khớp

- Hộp nhập seri: ba cách dùng lẫn được (dán, quét Enter từng số, dải số); đầu hộp đếm *Đã có N seri*, kèm số trùng; seri trùng tô
  vàng chữ *trùng*, seri đang ở kho khác ghi *đang ở …*; chỉ nhắc, vẫn lưu (08 mục 3.6). Tách chữ, sinh dải do `parse` làm; lỗi
  mạng thì chữ dán vẫn tách tại chỗ. Quét liên tục thì hỏi sổ seri một lần cho cả loạt (ngừng 600 ms).
- Trần: một dòng 5.000 số (thêm quá thì bỏ số cuối, có câu báo); cả lần nhận 20.000 số, vượt thì chặn nút ghi với câu báo (P5).
  Mẩu dài quá 80 ký tự bị bỏ, báo.
- *Ghi lần nhận*: `lots[].serial_nos` cho dòng có số lô; seri của dòng lô chưa có số lô cộng vào `serial_nos` cấp lần nhận (máy
  ghi dòng đó thành hàng không lô), bỏ lặp như máy chủ. Kho chưa dùng sổ kho thì nút seri ẩn, không gửi (N4).
- *Sửa số nhận* không gửi seri (hợp đồng mục 2: máy chủ tự chép, N2). Dòng kiểm kê chưa có ô seri.
- Màn *Số seri*: quyền `stock.read`, menu nhóm *Tồn kho*; cột Seri, Mã, Lô, Đang ở, Lần đi gần nhất như 08 mục 3.6; tìm đúng số
  hoặc đầu số, lọc trạng thái; câu *theo phiếu gần nhất có ghi seri*; bấm dòng mở lịch sử (không cột Thao tác).
- Lịch sử: ngày, phiếu (có `stock_doc.read` thì bấm mở phiếu), loại phiếu, *Phiếu hủy* / *Đã hủy*, kho đi → kho đến, đối tác,
  người lập; đối tác, người lập trống thì để trống (khớp N6).
- Kiểm: vitest 7 tệp (hộp ghi lần nhận, thẻ nhận hàng, `receipt-lots`, `serial-input`, màn Số seri, `serial-display`, routes)
  98 đạt; typecheck 0.

### Điểm nhỏ, không chặn

| # | Điểm | Đề nghị |
|---|---|---|
| S1 | Phần không lô gộp seri từ hai nguồn (hộp chung và dòng lô chưa có số lô); mỗi nguồn trần 5.000 nhưng gộp lại có thể quá 5.000, máy chủ trả 422 cho dòng không lô | Đếm trần 5.000 trên danh sách đã gộp, báo trước như trần 20.000 |
| S2 | Lô có số lô đã phủ đủ số nhận (không còn phần không lô) mà người dùng vẫn gõ seri ở nút *Seri phần không lô*: hợp đồng chưa nói máy chủ để seri đó ở đâu | Hỏi Agent 5 khi rà cụm 6–7; giao diện ẩn nút hoặc nhắc khi không còn phần không lô |
| S3 | Lỗi mạng lúc dán: tách tại chỗ không sinh dải từ mẩu `SN-1..SN-5` (thêm nguyên chuỗi làm một số) | Chấp nhận; câu báo *Chưa kiểm được sổ seri* đã có |
| S4 | Lịch sử: phiếu của công ty ngoài phạm vi vẫn có link, bấm vào ra trang 404 | Máy chủ thêm cờ trong phạm vi ở mục lịch sử, hoặc giao diện bỏ link khi đối tác bị ẩn |

### Còn chờ

- Ô seri trên dòng phiếu kho (P1, P3, P4) và hộp chọn seri khi xuất, chuyển: Agent 2 đang làm.
- Máy chủ cụm 6–7, 8, 9: Agent 5. Rà cụm 6–7 hỏi thêm S2.

## 12. Giao diện seri phần 3: ô Số seri trên dòng phiếu kho

Rà 22/12: 0098cecbe (merge ad6b15291) của Agent 2. Đối chiếu hợp đồng seri P1, P3, P4, P5, N4 và plan seri bản 0.5 (chủ dự án
chốt 22/12: chỉ seri cơ bản; không in seri, không seri ở chuyển hai bước, không seri ở kiểm kê). Chưa lên dev, máy chủ cụm 6–7
chưa đẩy: chỉ rà mã và bài kiểm.

**Đính chính (bản 0.14):** kết luận dưới đây chỉ đúng ở mức hàm và ô; bảng dòng vẽ ra không có cột *Số seri*, lượt rà này đã bỏ sót (T5, mục 15).

**Kết luận:** P1, P3, P4, P5, N4 khớp. Một điểm lệch phạm vi bản 0.5 (T1), Agent 2 đã sửa ở 07e2c8e5a, kiểm lại ĐẠT.

### T1. Ô seri vẫn hiện trên phiếu chuyển hai bước (đã sửa, ĐẠT)

- Cột *Số seri* hiện ở mọi phiếu đang sửa trừ phiếu kiểm kê (`getStockDocLineLayout`: `serials: !countMode && ...`). Phiếu chuyển
  giữa hai kho vật lý thường là chuyển hai bước: lưu xong máy đổi sang phiếu gửi qua Đang vận chuyển (luật 33), màn đã biết điều
  này (`twoSteps`, `isSendDoc` ở `stock-doc-detail-page.tsx`).
- Bản 0.5 chốt không làm seri ở chuyển hai bước, hộp nhận chuyến không có ô seri. Người dùng gõ seri ở phiếu gửi thì seri theo
  hàng vào Đang vận chuyển, lúc nhận không ai mang seri sang kho đến: sổ seri ghi seri nằm mãi ở Đang vận chuyển, màn *Số seri*
  báo sai chỗ.
- Đề nghị: giao diện ẩn cột seri (hoặc ghi *Chuyển hai bước chưa ghi seri* như ô N4) khi `twoSteps` hoặc phiếu gửi; máy chủ cụm
  8 bỏ seri ở phiếu gửi kèm cảnh báo như N4, phòng khi phiếu đổi sang hai bước lúc lưu. Agent 2 sửa giao diện, Agent 5 ghi ở cụm
  8.

### Đã soát, khớp

- P4: cờ `serials_changed` chỉ bật khi bấm *Lưu seri*; dòng nạp từ máy chủ, dòng mới đều `false`; payload chỉ gửi `serial_nos`
  khi cờ bật (xóa hết gửi `[]`), bỏ lặp như máy chủ, không gửi ở dòng đếm. Máy chủ chưa trả `serial_nos` thì dòng là `[]`, không
  gửi gì, không xóa nhầm.
- P1: dòng lấy ra chưa có lô mà có seri ghi *máy không chọn lô theo hạn, lấy lô theo seri*; câu *máy chọn lô* dưới bảng không
  tính dòng có seri. Dòng nhập không ghi câu này.
- P3: dòng lấy ra (xuất, chuyển một bước, dòng giảm) hộp seri không ghi *đang ở …*; dòng nhập và dòng điều chỉnh tăng vẫn ghi.
- P5: lưu nháp mà tổng seri cả phiếu quá 20.000 thì chặn kèm câu *Phiếu có N seri, quá 20.000*; trần 5.000 một dòng giữ ở hộp.
- N4: dòng nhập máy xếp vào kho con chưa dùng sổ kho ghi *Kho chưa dùng sổ kho, không ghi seri*, không cho gõ.
- Kiểm kê: không có cột seri (bản 0.5). Phiếu chỉ xem chỉ hiện cột khi có dòng mang seri; hộp chi tiết dòng bày danh sách.
- Kiểm: vitest phân hệ kho 84 tệp 1.122 đạt; typecheck 0; eslint bảy tệp đã sửa 0.

### Điểm nhỏ, không chặn

| # | Điểm | Ghi chú |
|---|---|---|
| T2 | Đổi mã hàng ở dòng thì lô bị xóa, seri giữ nguyên | Chấp nhận: seri là số trên tem của món hàng, chọn nhầm mã rồi sửa thì seri vẫn đúng; luật 41, 42 sẽ nhắc nếu sai |
| T3 | Dòng lấy ra máy đã chọn lô (`lot_source` = 2) rồi người dùng mới gõ seri: giao diện không ghi câu P1 vì dòng đã có lô | Máy chủ cụm 8 theo P1 lấy lại lô theo seri; rà cụm 8 kiểm lại vế này |

### Còn chờ

- Hộp chọn seri khi xuất, chuyển (`GET /serials`, `status=1`): Agent 2.
- Máy chủ cụm 6–7, 8, 9: Agent 5. Rà cụm 6–7 hỏi thêm S2 (mục 11); rà cụm 8 kiểm T1 vế máy chủ và T3.

## 13. Máy chủ seri cụm 6–7

Rà 22/12: cedb48fdb (merge 95903fe1c) của Agent 5, hợp đồng seri bản 1.1 mục 8.5. Đối chiếu P1, P4, P5, N2, N3, N4, N5, N7 và
câu S2 (mục 11).

**Kết luận:** lưu seri ở phiếu nháp và lần nhận khớp hợp đồng. Một lỗi ở đường `parse` (K1), Agent 5 đã sửa ở 405aab07d, kiểm lại ĐẠT.

### K1. `parse` sinh hết mọi dải số rồi mới cắt về 5.000 (đã sửa, ĐẠT)

- `split_text` mở mọi mẩu `A..B` (mỗi mẩu tới 5.000 số) vào một danh sách; `parse` cắt về 5.000 số **sau** đó. Chữ dán được tới
  200 KB: toàn mẩu `A0001..A5000 ` (13 byte) là khoảng 15.700 dải, gần **79 triệu** chuỗi trong bộ nhớ trước khi cắt. Đo trong
  container: 200 dải (1 triệu số) mất 0,3 giây; cả 200 KB là vài GB bộ nhớ, làm tràn bộ nhớ tiến trình API (trần dev 2 GB).
- Ai có `stock_doc.read` hoặc `goods_receipt.write` cũng gọi được; không cần cố ý, dán nhầm một cột dải số dài là đủ.
- Đề nghị: `split_text` (và nhánh `range_from` / `range_to`) dừng sinh khi đã đủ 5.000 số, ghi một câu vào `errors`. Cột seri
  của nạp tồn đầu kỳ (cụm 9) dùng chung hàm này nên cũng cần trần.
- Bài `test/backend/test_kho_seri_ra_ma_cum_67_cr810.py::test_k1_parse_dung_sinh_dai_khi_da_du_tran_mot_dong` (100 dải, đếm số
  lần sinh dải phải không quá 2): đỏ trước khi sửa (`100 <= 2`), đang đánh `xfail(strict=True)`. Sửa xong bỏ dấu `xfail`.

**Kiểm lại K1 (22/12, sau 405aab07d):** `split_text` nhận trần, đủ 5.000 số thì dừng (vượt tối đa một dải, `parse` cắt về
5.000); tách bằng `finditer`, không dựng cả danh sách mẩu; nhánh `range_from` / `range_to` không sinh khi chữ dán đã đủ; câu cắt bớt
báo một lần. Bài K1 đã bỏ `xfail` và xanh; Agent 5 thêm bài nhánh dải đầu, cuối. Đo trong container: 200 KB toàn mẩu
`A0001..A5000` trả 5.000 số trong 0,01 giây (trước là gần 79 triệu chuỗi). Bài seri cụm 6–7 và bài rà: 31 đạt.

### Đã soát, khớp

- P4: `_sync_lines` chỉ ghi seri khi `serial_nos` có trong gói (không gửi thì giữ, `[]` thì xóa); dòng mới ghi sau `flush` để có
  id; bỏ dòng, xóa phiếu thì gỡ dòng nối (MySQL còn `ON DELETE CASCADE`).
- P5: 80 ký tự một số, 5.000 số một dòng (đếm sau khi bỏ lặp), 20.000 số một phiếu (đếm cả dòng không gửi lại), 20.000 số một lần
  nhận; vượt là 422 có tên dòng, không lưu gì. Lớp schema chặn gói quá lớn (200 ký tự, 20.000 phần tử).
- Dòng kiểm kê có seri: 400 (bản 0.5 không làm seri ở kiểm kê). N3: *Sao chép* không chép seri.
- P1 phần chặn: dòng có seri không vào `fill_lots_by_expiry`; dòng máy đã chọn lô nhận seri thì bỏ lô (cả `to_lot_id` của phiếu
  chuyển) và về *chưa chọn*, nên `refresh_auto_lots`, `reset_auto_lots` (chỉ xét dòng máy chọn) không gộp, không xóa dòng có seri.
- N5: so trùng trong một dòng theo khóa bỏ dấu và không phân biệt hoa thường (gần `_ci` của MySQL); `parse` tra sổ bằng câu SQL
  theo cột rồi khớp lại bằng cùng khóa.
- N7: `parse` coi *Chưa nhập* như chưa có trong sổ (`status` null). `location` chỉ điền khi seri *Trong kho* và người gọi có
  `stock.read` phủ dòng đó (`scope_condition` theo `company_id` của seri).
- Lần nhận ĐMH: seri của lô có số vào đúng dòng lô (khớp theo thứ tự lô có số ở `_serial_parts` và `_lot_parts`); lô không tạo
  được thì hàng và seri cùng vào phần không lô; seri cấp lần nhận và seri của lô trống số gộp vào phần không lô. Lỗi seri trả trước
  khi tạo lần giao (cuộn giao dịch), không để lần giao dở.
- S2 (mục 11): lô đã phủ đủ số nhận mà vẫn có seri không lô thì 400 *ghi seri vào từng lô*, không ghi gì. Chấp nhận: chặn để seri
  không mất lặng lẽ. Giao diện nên báo trước (Agent 2, cùng S2).
- N2: *Sửa số nhận* chép seri theo từng dòng; dòng ghi 0 không chép; dòng không lô chép vào `serial_nos` cấp lần nhận. N4: kho
  chưa bật sổ thì cảnh báo, không lưu seri.
- Migration `stock828`: hai bảng, khóa duy nhất mã + seri và dòng + seri, `doc_line_id` xóa theo dòng; đăng ký khóa tham chiếu
  kho, công ty cho sổ seri.
- Kiểm: `test_kho_seri_cum_67_cr810.py` cùng ba tệp lô (`test_kho_lo_ra_ma_cum_ab_cr810.py`, `..._cum_c_...`,
  `test_kho_lo_chon_theo_han_cr810.py`) 55 đạt; bài K1 xfail đúng như mong đợi; ruff sạch.

### Lưu ý khi lên dev

- Từ cụm 6–7 đến cụm 8: dòng xuất có seri bị bỏ lô máy chọn, mà lấy lô theo sổ seri chưa có (cụm 8). Mã có tồn theo lô thì lúc
  xác nhận dòng đó có thể bị luật thiếu tồn chặn. Nên chờ cụm 8 rồi mới cho người dùng thử seri ở phiếu xuất trên dev.
- T1 (mục 12) và lấy lại lô theo seri (T3) làm ở cụm 8; rà cụm 8 kiểm lại.

## 14. Kiểm lại T1, S1, S2, S4 (22/12, sau 07e2c8e5a)

| # | Sửa | Kết quả |
|---|---|---|
| T1 | Màn chi tiết phiếu tính `serialsOff` = nháp sẽ đi hai bước, phiếu gửi hoặc phiếu nhận chuyến; bảng dòng, hộp dòng bỏ cột *Số seri*, hộp dòng ghi *Chuyển hai bước chưa ghi seri*. Lưu nháp hai bước gửi `[]` cho dòng đang có seri (xóa seri đã lưu); bỏ đếm trần 20.000 khi `serialsOff` | ĐẠT. Vế máy chủ (bỏ seri ở phiếu gửi kèm cảnh báo) chờ cụm 8 |
| S1 | `unlotSerialError` đếm trần 5.000 trên danh sách phần không lô đã gộp (nút chung và dòng lô chưa có số lô) | ĐẠT |
| S2 | Cùng hàm: lô có số đã phủ đủ số nhận mà còn seri không lô thì chặn nút ghi với câu *ghi seri vào từng lô*, khớp điều kiện 400 của máy chủ (`_serial_parts`) | ĐẠT |
| S4 | Lịch sử seri bỏ link phiếu khi mục có `in_scope === false`; máy chủ cũ không trả thì giữ link | ĐẠT phía giao diện; trường `in_scope` chờ máy chủ cụm 9 (mục lịch sử) |

Điểm nhỏ mới (T4, không chặn): người dùng gõ seri trước rồi mới chọn kho đến làm phiếu thành chuyển hai bước thì cột seri ẩn đi và
lần lưu xóa seri, chỉ hộp chi tiết dòng ghi lý do. Nên có một câu nhắc ở bảng hoặc lúc lưu (*đã bỏ N seri vì chuyển hai bước*).

Kiểm: vitest phân hệ kho 1.128 đạt; typecheck 0; eslint các tệp đã sửa 0.

## 15. Bảng dòng phiếu thiếu cột và khối Tiền trong kỳ

Rà 22/12 trên erp-v2 7ba348cad, theo hai điểm thấy trên dev (22bde06ca). Chỉ rà, chưa sửa mã.

### T5. Bảng dòng phiếu không có cột Số seri (cần sửa, Agent 2)

- `stock-doc-lines-table.tsx` tính `layout` đủ cờ bằng `getStockDocLineLayout`, rồi trong `useMemo` dựng cột từ một bản **chép tay
  từng cờ**. Bản chép thiếu **ba** cờ, đều là ô tùy chọn (`?`) nên typecheck không báo:

| Cờ thiếu | Người dùng thấy |
|---|---|
| `serials` | Không có cột *Số seri* ở bảng, cả phiếu nháp lẫn phiếu chỉ xem |
| `postedCost` | Phiếu xuất, chuyển đã xác nhận không có cột *Đơn giá* (gợi ý e, soát dev 21/12) |
| `editable` | Phiếu chỉ xem vẫn có dấu sao bắt buộc ở *Mã hàng*, *Số thực* (lỗi 4-1, soát dev 21/12) |

- Hộp chi tiết dòng dùng thẳng `layout` nên không bị.
- **Vì sao lọt:** bài kiểm có sẵn gọi `buildStockDocLineColumns(getStockDocLineLayout(...))`, không vẽ `StockDocLinesTable`. Lượt rà
  mục 12, 14 kết luận ĐẠT dựa vào các bài đó và đọc mã ô, không vẽ bảng: **sót của lượt rà**.
- Đề nghị: truyền thẳng `layout` vào `buildStockDocLineColumns`, bỏ bản chép tay, để cờ thêm sau không sót nữa. `layout` là đối tượng
  mới mỗi lần vẽ nên không đặt nguyên nó làm phụ thuộc của `useMemo`: bỏ `useMemo`, hoặc nhớ `layout` theo đầu vào của nó.
- Bài ở mức bảng vẽ ra: `stock-doc-lines-table.review.test.tsx`, năm ca; bốn ca đỏ thật (đánh `it.fails`), ca *chuyển hai bước không
  có cột* đang xanh nhưng chỉ có nghĩa sau khi sửa. Sửa xong bỏ `.fails`.

### M1. Tiền trong kỳ cộng cả hai chiều của phiếu đã hủy (đã sửa, ĐẠT, xem mục 18)

**Kết luận: lỗi, không phải cố ý.** Tài liệu 01, quy ước 4 về phiếu hủy: *Báo cáo xuất nhập tồn trừ ngược đúng cột của phiếu gốc*.
Biểu đồ (plan 261219 mục 3.2) và KB03 theo luật này; khối *Tiền trong kỳ* (`item_detail._period_and_moves`) xếp nhập, xuất theo dấu
tiền của dòng sổ, không xét `is_reversal`.

Dựng lại ca NAP0070 (nhập 500 và 450, giá 950, hủy phiếu 500):

| Chỗ | Nhập | Xuất |
|---|---|---|
| Khối *Tiền trong kỳ* | 902.500 | 475.000 |
| KB03 (gộp theo mã) | 427.500 | 0 |
| Biểu đồ *Hàng vào ra* | 450 cái | 0 cái |

Hủy phiếu xuất cũng sai như vậy: nhập 100 giá 1.000, xuất 40 rồi hủy thì khối ghi nhập 140.000, xuất 40.000; đúng là 100.000 và 0.
Giá trị đầu kỳ, cuối kỳ, tồn và sổ kho **không sai**, vì hai phần thừa bằng nhau. Cùng gốc với G3 (chạy thử giá kho 15/12): lần đó
mới tách dòng điều chỉnh giá, chưa xét phiếu hủy.

**Các chỗ khác** (đọc mã; riêng KB03 và biểu đồ có chạy đối chứng):

| Chỗ | Cách tính | Kết quả |
|---|---|---|
| KB03, bảng, ô Tóm tắt và hình cột | Theo nhóm loại nhập xuất, cộng có dấu | Đúng luật |
| Biểu đồ *Hàng vào ra* | Theo dấu và `is_reversal` | Đúng luật |
| Tổng quan, *Nhập xuất 90 ngày* | Đếm phiếu, bỏ cả phiếu gốc và phiếu hủy | Đúng |
| KB02 Sổ giao dịch, KB14, bảng *Phiếu kho của mã này* | Mỗi dòng sổ một dòng, phiếu hủy có dòng riêng | Đúng, giữ nguyên |

Không báo cáo KB nào cùng lỗi; chỉ khối này.

**Đề nghị sửa** (hai chỗ, đi cùng nhau):

1. `item_detail.py`, vòng cộng `in_value` / `out_value`: chọn cột theo dấu **số lượng**, đảo lại khi `is_reversal`; hủy phiếu nhập trừ
   vào nhập, hủy phiếu xuất trừ vào xuất. Không đổi công thức cuối kỳ, không đổi bảng từng phiếu.
2. `stock-item-page.tsx`, `PeriodCard`: đang ghép cứng dấu `+` / `-` trước số. Phiếu gốc ở tháng trước, phiếu hủy ở tháng này thì nhập
   trong kỳ âm, màn sẽ ghi *+-475.000*. Cần ghi dấu theo số thật.

Bài: `test/backend/test_kho_ra_tien_trong_ky_phieu_huy_cr810.py`, ba ca: đối chứng biểu đồ và KB03 xanh; hai ca hủy phiếu nhập, hủy phiếu
xuất đỏ thật, đánh `xfail(strict=True)`. Sửa xong bỏ dấu.

**Hai khác biệt còn lại sau khi sửa, không phải lỗi:** biểu đồ mặc định 90 ngày còn khối tiền từ đầu tháng; KB03 để phiếu kiểm kê ở
cột *Điều chỉnh* và tồn ban đầu ở *Đầu kỳ*, còn khối tiền tính vào nhập, xuất.

## 16. Kiểm lại T5, T4 và máy chủ seri cụm 8

Rà 22/12 trên erp-v2 67bd3dce7. Chỉ rà, chưa sửa mã.

### T5 (3e8cde546), T4 (70eb830fd): ĐẠT

- T5: bảng truyền nguyên bố cục, bỏ bản chép tay. Kiểm bằng bài vẽ bảng thật: đủ *Số seri*, *Đơn giá*, không còn dấu sao ở phiếu chỉ
  xem. Bỏ `useMemo` không gây vòng lặp vẽ: `LinesTable`, `useTableLayout` không có hiệu ứng nào chạy theo `columns`. Điều phối soát dev
  cũng thấy cột ở ba phiếu thật.
- T4: đổi sang hai bước mà dòng còn seri thì có dòng nhắc trước khi lưu, không chặn.
- Lưu ý: người đã tự xếp thứ tự cột từ trước sẽ thấy *Số seri* ở cuối bảng, sau *Hành động*; bấm đặt lại bố cục là về đúng chỗ.

### Cụm 8 (4bbf2931d): phần ghi sổ ĐẠT, cần sửa V1 đến V5

Đã sửa, kết quả kiểm lại ở mục 20.

**Đã chạy, đúng:**

| Chuỗi | Kết quả |
|---|---|
| Nhập 3 seri, xuất 2, hủy xuất, hủy nhập | Seri về đúng chỗ từng bước, cuối cùng *Chưa nhập*; tồn khớp sổ kho |
| Nhập, chuyển một bước, xuất; hủy theo cả sáu thứ tự | Đều về *Chưa nhập* |
| Xuất, nhập lại ở kho khác, hủy phiếu xuất | Giữ chỗ mới, có cảnh báo |
| Cùng số seri ở hai mã hàng | Không dính nhau, không cảnh báo sai |
| Xuất 6 từ ba lô giá 1.000, 2.000, 500 | Tách 1, 4, 1; tổng số 6, tổng vốn 9.500, tiền bán giữ đủ; hủy thì tồn và giá trị từng lô về như cũ |
| Tách lô ở phiếu chuyển; lưu lại phiếu đã tách | Lô nhận theo lô đi; không tách thêm |
| Một số ở hai dòng của phiếu xuất | Chỉ cảnh báo 41, hủy trả về đúng |
| Nhận ĐMH có seri đang trong kho | Không chặn, có câu nhắc |
| 20.000 seri một phiếu (SQLite) | Xác nhận 4 đến 6 giây, hủy 7 giây |
| Hai phiếu cùng seri xác nhận cùng lúc (MySQL thật) | Hai bài của Agent 5 đạt |

**Cần sửa:**

| # | Ca | Hiện nay | Đề nghị |
|---|---|---|---|
| V1 | Lô A còn 3, lô B còn 20; xuất 10, gõ một seri của lô A | Cả 10 dồn vào lô A, luật 7 **chặn**: *tồn 3, cần 10*. Không gõ seri thì phiếu qua. Trái *seri chỉ cảnh báo* và 08 mục 7.1 (luật 7 chỉ chặn khi tổng tồn không đủ) | Mỗi lô chỉ lấy đúng số seri của nó; phần không có seri tách thành dòng riêng, máy chia theo hạn như thường. Sửa câu tương ứng ở hợp đồng 8.6 |
| V2 | Nhận ĐMH S1, S2; xuất S1; *Sửa số nhận*; hủy phiếu xuất | S1 về *Chưa nhập* dù hàng đang trong kho, vì phiếu nhận cũ đã hủy còn lần ghi mới không biết S1. Không chép S1 là đúng lúc sửa, nhưng chuỗi hủy bị đứt | Nối seri đã đi tiếp vào dòng mới (không đổi chỗ đứng) và trỏ ảnh chụp của phiếu sau sang lần ghi mới |
| V3 | Dán hai dạng của một số, một dạng có ký tự ẩn (khoảng trắng rộng 0, hay gặp khi chép từ web) | MySQL coi là một, `serial_key` coi là hai. Cùng dòng: lỗi trùng khóa lúc lưu. Hai dòng: xác nhận trả 409 *Đang có người ghi cùng lúc* mãi, bấm lại không qua | Cắt ký tự ẩn (nhóm Unicode `Cf`) ngay ở `normalize_serial`, dùng cho cả `parse` và `serial_key` |
| V4 | Dòng 4 seri, hộp xác nhận sửa *Thực xuất* còn 3 | Tồn trừ 3, sổ seri ghi **cả 4** đã ra khỏi kho, **không nhắc gì** | Cảnh báo 42: *Dòng 1 thực xuất 3 nhưng ghi 4 seri*, đọc rồi xác nhận được. Chỉ xét khi *Thực xuất* nhỏ hơn số trên phiếu; 08 mục 7.1 đang ghi *không cảnh báo số seri khác số lượng*, cần thêm ngoại lệ này |
| V5 | Hủy phiếu mà seri đã đi tiếp | Máy chủ có cảnh báo nhưng người dùng không thấy: `cancel_receipt` không trả `warnings`; hủy cả nhóm phiếu bỏ cảnh báo của phiếu con; màn phiếu kho chỉ hiện *Đã hủy phiếu* | Trả và hiện cảnh báo (máy chủ: Agent 5; giao diện: Agent 2) |

**Nhỏ, không gấp:**

- V6: dòng lấy lô theo seri, người dùng xóa hết seri rồi lưu: dòng vẫn giữ lô của seri, dưới bảng lại ghi máy lấy theo hạn. Nên chọn lại.
- V7 (đã sửa ở 3accc2941, ĐẠT): giao diện chưa đọc `save_warnings`, nên câu *số seri thuộc nhiều lô và nhiều hơn số lượng, chọn lô cho dòng này* chưa ai thấy.

**Sáu điểm Agent 5 tự chọn:** 1, 3, 4, 5 đồng ý. Điểm 2 sửa theo V1 (phần không có seri); số seri nhiều hơn số lượng thì để người chọn,
đồng ý. Điểm 6 đúng nhưng thiếu, xem V2.

**Bài:** `test_kho_seri_ra_ma_cum_8_cr810.py` (V1, V2, V4, V5, V6 đánh `xfail(strict=True)`), `test_kho_seri_ra_ma_cum_8_cr810_mysql.py` (V3,
cần `CR810_MYSQL=1`). Sửa xong bỏ dấu.

**Lên dev:** thử được nhập, xuất, chuyển một bước, hủy. Chưa cho người dùng thử rộng trước khi xong V1 và V4.

## 17. Máy chủ seri cụm 9: tra seri, lịch sử, nạp tồn đầu kỳ

Rà 22/12, commit a81c2b4b0. **Tra seri và lịch sử: ĐẠT. Nạp tồn đầu kỳ: cần sửa W1, W2 trước khi nạp tệp thật có cột Số seri** (đã sửa, xem mục 20).

**Phạm vi quyền (chạy qua đường API):**

| Người xem | Thấy | Không thấy |
|---|---|---|
| Thủ kho chỉ được giao Hà Long, một công ty | Seri đang ở Hà Long của công ty đó | Seri kho Basel, seri công ty khác cùng kho, seri đã ra khỏi kho. Lọc đúng tên, kho, công ty ngoài phạm vi: danh sách rỗng, `total` là 0; mở lịch sử: 404 |
| Thủ kho Hà Long, seri từng nằm ở Basel | Mục của Basel còn **số phiếu, loại, ngày** (đúng N6) | Tên kho, đối tác, người lập của phiếu Basel |
| Người có quyền theo công ty A | Seri của A, kể cả đã ra khỏi kho | Seri của công ty B |

Thủ kho không tra được seri mình vừa xuất vì số đó không còn kho. Đã ghi ở hợp đồng 8.7, khớp thiết kế 08 mục 7.2 (phạm vi theo pháp nhân
của seri); nêu ở đây để người dùng thử không tưởng là lỗi.

**Lọc, phân trang:** ghép mọi trang bằng đúng `total`, không trùng, không sót, ở sáu cách lọc, kể cả hai mã hàng cùng số seri. Tìm theo đầu
chuỗi trên MySQL thật: không phân biệt hoa thường; `%`, `_`, gạch chéo ngược là ký tự thường.

**Lịch sử:** chuyển kho, điều chỉnh giảm và phiếu hủy của chúng ghi đúng kho đi, kho đến.

**Cần sửa ở nạp tồn đầu kỳ** (`import_stock_opening.py`, `opening_import._split_serials`). Hộp nhập seri trên màn cho người dùng xem lại
trước khi lưu; nạp tệp thì không, nên phải báo lỗi dòng:

| # | Ca | Hiện nay | Đề nghị |
|---|---|---|---|
| W1 | Ô ghi *SN 001, SN 002* (seri có khoảng trắng) | Ra ba số *SN*, *001*, *002*, không báo | Ô có dấu phẩy, chấm phẩy hay xuống dòng thì chỉ tách theo các dấu đó; còn khoảng trắng bên trong một số thì báo lỗi dòng |
| W2 | Seri toàn chữ số, dài (trên 15 chữ số), ô Excel để dạng số | Vào sổ thành *1.23456789012345e+19*, không báo. Excel đã làm mất các chữ số cuối nên không khôi phục được | Ô dạng số thực hoặc quá 15 chữ số: báo lỗi *đổi cột Số seri sang định dạng chữ rồi nhập lại* |

Gợi ý, không bắt buộc: chạy thử in thêm tổng số seri đọc được, để người nạp so với tệp.

**Bài:** `test_kho_seri_ra_ma_cum_9_cr810.py` tám ca (W1, W2 đánh `xfail(strict=True)`); bài tìm theo đầu chuỗi nằm ở
`test_kho_seri_ra_ma_cum_8_cr810_mysql.py`.

## 18. Kiểm lại M1 và giao diện chọn seri

Rà 22/12, nền 0dc6acfdd. **M1: ĐẠT, đóng. Giao diện seri: ĐẠT; X1, X2, X3 đã sửa, ĐẠT (xem cuối mục).** Tìm thêm M2, có từ trước, không do bản sửa M1.

### M1 (0dc6acfdd): ĐẠT

| Ca | Kết quả |
|---|---|
| Hủy phiếu nhập, phiếu xuất của kỳ trước | Cột của phiếu gốc âm, cột kia 0; màn ghi *-475.000*, *+190.000*, không còn *+-* |
| Chuyển hai bước, xem ở kho đi | Tính vào xuất; hủy thì xuất về 0, nhập giữ nguyên |
| Chuyển giữa hai ngăn cùng kho, và hủy | Không vào nhập, không vào xuất |
| Dòng số lượng 0 (điều chỉnh giá trị), và hủy | Chỉ vào *Điều chỉnh giá trị* |
| Nhập, xuất, điều chỉnh xen kỳ rồi hủy lần lượt bốn phiếu | Mỗi bước, đầu kỳ + nhập - xuất + điều chỉnh = cuối kỳ = tổng tiền sổ kho |

Lưu ý, không phải lỗi: hủy phiếu nhập lấy hàng ra theo **bình quân lúc hủy** (thiết kế 01 mục 6.2). Ví dụ nhập 50 cái giá 16 khi tồn đang
giá 10, rồi hủy lúc bình quân là 12: *Nhập vào* còn 800 - 600 = 200, không về 0. Câu trong bài hướng dẫn (*không còn 475.000 đ đó*) đúng khi
các lần nhập cùng giá; nên thêm một câu cho trường hợp khác giá.

### M2. Người chỉ thấy một kho, không chọn kho: hàng chuyển đi không vào cột xuất (đã sửa, ĐẠT, xem mục 20)

`_internal_doc_ids` coi mọi phiếu chuyển là nội bộ khi không chọn kho, kể cả khi người xem chỉ thấy một đầu. Thủ kho Kho thương mại nhập 200
giá 10, chuyển đi 80:

| Cách xem | Xuất | Cuối kỳ |
|---|---|---|
| Chọn Kho thương mại | 800 | 1.200 (đúng) |
| Không chọn kho | 0 | **2.000** (sai, sổ kho người này thấy chỉ còn 1.200) |

Chỉ gặp ở người có phạm vi *của mình* **và** được xem giá trị tồn. Vai trò thủ kho mặc định không xem giá trị nên chưa ai gặp; cấp thêm quyền
xem giá là gặp. Đề nghị: coi là nội bộ khi các dòng chuyển của phiếu **mà người xem thấy** cộng lại bằng 0, như `item_flow` đang làm.

### Giao diện seri (82a2f5281, b2f171e68, f6c4f67bd, 3accc2941)

- *Lưu seri* gộp chữ còn trong ô dán, ô quét, dải số: đạt.
- Hộp chọn seri lọc đúng công ty, mã, thương hiệu, chủ hàng; chỉ lọc theo lô người dùng chọn: đạt.
- V7: `save_warnings` hiện thành thông báo sau khi lưu: đạt.

**X1 (đã sửa, ĐẠT).** Xác nhận, hủy, nhận hàng xong, giao diện không nạp lại dữ liệu seri (`stockSerialsAll()` có khai mà chưa chỗ nào
gọi). Dữ liệu giữ 30 giây, nên trong lúc đó hộp chọn và màn Số seri vẫn bày số vừa xuất là *Trong kho*. Sửa ở hai chỗ: `refreshStock` của
`use-stock-docs.ts` và `refreshAll` của `use-receiving.ts`.

**X2 (nhỏ, đã sửa, ĐẠT).** Phiếu chưa lưu thì `header.warehouse_id` là kho vật lý, nên hộp bày cả seri ở ngăn Lỗi, Chờ kiểm; dòng có ghi tên ngăn. Lưu
rồi thì chỉ còn ngăn xuất. Nên lọc theo ngăn đang chọn ngay từ đầu.

**X3 (nhỏ, chú thích, đã sửa).** Chú thích của hộp nói bấm Lưu lần nữa là lưu được; thật ra dải số gõ dở hoặc bị máy chủ từ chối vẫn giữ hộp tới khi xóa
ô đó. Hành vi đúng, sửa câu chú thích.

**Bài:** `test_kho_ra_tien_trong_ky_vong_2_cr810.py` ba ca (M2 đánh `xfail(strict=True)`); `use-stock-docs.test.tsx` thêm ba ca X1 (`it.fails`, đã thử
thêm dòng sửa thì cả ba đổi màu đúng). `use-receiving.ts` chưa có bài. Hộp chọn seri trên trình duyệt dev: điều phối thử, mục này chỉ rà mã
và bài kiểm.

### Kiểm lại X1, X2, X3, V5 và hộp seri đứng yên (22/12, nền 2386e93db): ĐẠT

| Điểm | Kết quả |
|---|---|
| X1 (2386e93db) | Mọi chỗ của phân hệ Kho làm mới tồn đều làm mới seri: xác nhận, hủy, nhận chuyến, ghi / sửa / hủy lần nhận, sửa lô, chuyển trong kho |
| X2 (2386e93db) | Phiếu còn đứng ở kho vật lý, hoặc đang ở ngăn khác loại nhập xuất cần, thì hộp hỏi đúng ngăn sẽ lấy hàng. Bài gốc chỉ thử hàm; người rà thêm hai ca ở mức cả trang |
| X3 | Câu chú thích khớp cách chạy |
| S-LO (2386e93db) | Số lô một dòng, nhãn *máy chọn* và hạn dùng ở dòng dưới; bề rộng cột đã lưu hẹp hơn 156 cũng được nâng lên |
| Hộp seri đứng yên (cd4d40223) | Khung danh sách cao cố định, câu báo nằm dưới cùng, hộp neo mép trên. Chỉ kiểm bằng mã và bài kiểm; vị trí thật trên màn cần bấm thử |
| V5, phần hủy phiếu kho (55382f1b6) | Cảnh báo máy chủ trả khi hủy được hiện, quá bốn câu thì gộp. Phần hủy lần nhận hàng còn chờ máy chủ |

Còn lại ở X2, chấp nhận: kho cũ có nhiều ngăn cùng loại thì vẫn hỏi cả kho vật lý, nên có thể thấy seri ngăn Lỗi; dòng có ghi tên ngăn.

## 19. Bản in phiếu kho có số lô, hạn dùng

Rà 22/12, commit cea41b1d5. **Đúng cột, không lộ giá. Cần sửa P1 (hạn dùng chưa in ra được) và P2 (tràn lề phải); P3 nên sửa cùng lúc.** Đã sửa cả ba, xem mục 20.

| Yêu cầu | Kết quả |
|---|---|
| Mẫu 6, 7 giữ cột *Số lô* khi trống | Đạt |
| Mẫu khác, phiếu không lô: in như trước | Đạt, cột và cỡ chữ không đổi |
| *Hạn dùng* chỉ hiện khi có dòng có hạn | Giao diện đúng; máy chủ chưa gửi, xem P1 |
| Không in seri | Đạt, máy chủ không gửi seri |
| Không lộ giá | Đạt ở mẫu 1, 4, 8: gửi bật *In giá* mà thiếu quyền thì trong câu trả lời không có số tiền nào |
| Không tràn A4 | Chưa đạt ở vài tờ, xem P2 |

**Cách đo khổ giấy:** dựng tờ in bằng đúng thành phần của trang in, in ra PDF A4 dọc bằng Chrome, đo mép phải. 24 trường hợp: mẫu 1, 5, 6, 7, 8; có và không
lô; có và không đổi thương hiệu; mẫu 6 có và không giá. Mỗi tờ 24 dòng, tên hàng 120 ký tự, số lô 50 ký tự (trần của cột), thành tiền một dòng
1.212.625.000.

| # | Lỗi | Đề nghị |
|---|---|---|
| P1 (Agent 5) | `print_service` chỉ đọc số lô và ngày sản xuất của lô, dòng in không có `exp_date`: chưa phiếu nào in ra hạn dùng | Thêm `exp_date` vào `PrintLineOut` và chỗ đọc lô |
| P2 (Agent 2) | Tờ 12 cột có lô vẫn dùng chữ lớn (ngưỡng thu nhỏ là 13): lấn lề phải 2 đến 7 mm ở mẫu 1, 7 có đổi thương hiệu, và tờ xuất mẫu 6 có giá. Tờ nhập mẫu 6 **không lô** lấn nặng hơn, lỗi có từ trước: có giá thì bảng chạy tới mép giấy kể cả khi không đổi thương hiệu, cột *Ghi chú* dễ mất khi in; không giá mà đổi thương hiệu thì lấn 6 mm | Hạ ngưỡng còn 12 và bỏ điều kiện *có lô*. Đã thử: cả 24 trường hợp nằm trong lề. Mẫu khác không có lô không tới 12 cột nên không đổi |
| P3 (Agent 2, có từ trước) | Dòng cao bị cắt đôi ở chân trang: số lô nửa trang này nửa trang sau. Ô ký bị tách: chữ *Người lập* ở trang trước, tên người ở trang sau; có ca sinh một trang trắng | Thêm `break-inside: avoid` cho dòng của bảng và khối ô ký. Đã thử: không còn cắt đôi, không còn trang trắng |

Tiêu đề bảng lặp lại ở mỗi trang: đạt.

**Bài:** `test_kho_ra_ban_in_lo_cr810.py` năm ca (P1 đánh `xfail(strict=True)`). P2, P3 không viết được bài tự động vì bộ kiểm giao diện không dựng khổ giấy; sửa xong
phải in thử lại. Chưa in ra máy in thật.

## 20. Kiểm lại V1 đến V6, W1, W2, P1 đến P3, M2

Rà 22/12, nền 63bb079f6: 9a35598fa, 90cf63cd6 (máy chủ seri), 406f11636 (bản in), 63f56c9a8 (Tiền trong kỳ). **Còn ba việc: Y1 cần sửa trước
khi cho dùng thử rộng, Y2 nên sửa cùng đợt, Y3 nhỏ.** Phần còn lại ĐẠT.

| Điểm | Kết quả |
|---|---|
| V1, và quy tắc mới *seri lạ toàn bộ thì chia theo hạn* | ĐẠT, trừ ca Y2. Lưu đi lưu lại, đổi thứ tự, bớt, thêm seri: tổng số không đổi; hai dòng cùng lô không lấy trùng hàng; phiếu chuyển có lô nhận theo lô đi; thiếu hàng thật vẫn bị luật 7 chặn |
| V2 | ĐẠT: lần nhận hai lô; chuyển rồi xuất rồi hủy ngược; có phiếu xuất đã hủy từ trước. Seri về đúng kho, đúng lô, trỏ phiếu nhận mới |
| V3 | ĐẠT trên MySQL thật |
| V4 | Máy chủ ĐẠT, cả đơn vị giao dịch và phiếu chuyển: chưa đọc cảnh báo thì chưa ghi sổ. **Giao diện chưa đạt, xem Y1** |
| V5 | ĐẠT. Phần giao diện của hủy lần nhận hàng mới đọc mã, chưa có bài kiểm |
| V6 | ĐẠT; người đã chọn lô thì giữ |
| W1, W2 | ĐẠT, trừ ca Y3 |
| P1 | ĐẠT, điều phối đã thấy hạn dùng trên bản in ở dev |
| P2 | ĐẠT 23 trên 24 tờ. Tờ nhập mẫu 6 đủ lô, đổi thương hiệu, có giá (16 cột) còn lấn lề 2 đến 3 mm khi tổng số từ hàng triệu; cách mép giấy hơn 8 mm nên không mất chữ. Chấp nhận |
| P3 | ĐẠT: 79 trang có bảng, không dòng nào, khối ký nào bị cắt đôi |
| M2 | ĐẠT, đóng |
| Khóa khi hai người nhận hai chuyến (c03dc6dee) | ĐẠT trên MySQL, không lần nào kẹt khóa |

**Cần sửa** (đã sửa cùng ngày, kiểm lại ở mục 21):

| # | Ca | Hiện nay | Đề nghị |
|---|---|---|---|
| Y1 (Agent 2) | Dòng 4 seri, hộp xác nhận gõ *Thực xuất* 3 rồi bấm *Đồng ý xác nhận* | **Ghi sổ luôn ở lần bấm đầu**, câu *Dòng 1 thực xuất 3 nhưng ghi 4 seri* không bao giờ hiện: hộp gửi `acknowledged: true` ngay, trong khi cảnh báo này chỉ có sau khi máy chủ biết số mới | Hiện câu nhắc ngay dưới dòng lúc gõ (cạnh *Bốc thiếu 1*), so với số seri của dòng. Hoặc: có sửa *Thực xuất* thì lần đầu gửi `acknowledged: false`, có cảnh báo thì hiện rồi mới cho bấm lần nữa |
| Y2 (Agent 5) | Lô A đã xuất hết bằng phiếu không ghi seri, sổ seri vẫn ghi A1 ở lô A. Lô B còn 15; xuất 5 có quét A1 | Máy ép 1 cái vào lô A, luật 7 **chặn**: *tồn 0, cần 1*. Không quét seri thì phiếu qua. Seri là tùy chọn nên ca này sẽ gặp thường | Lô của seri không còn hàng ở ngăn mà ngăn còn đủ hàng ở lô khác thì chia theo hạn, luật 42 nhắc khác lô |
| Y3 (Agent 5, nhỏ) | Tệp tồn đầu kỳ có ô seri dạng số `24001.0` (như tệp xuất từ Google Sheets) | Seri thành *24001.0* | Số nguyên thì bỏ phần *.0* |

**Bài:** `test_kho_seri_ra_ma_v_cr810.py` (Y2, Y3 đánh `xfail(strict=True)`); `stock-doc-detail-page.test.tsx` thêm ca Y1 (`it.fails`, đã thử sửa tạm một
dòng thì ca này đạt). Sửa xong bỏ dấu.

## 21. Lọc theo kho vật lý, hộp xác nhận, kiểm lại Y1 đến Y3

Rà 22/12, nền af0ea7475. **Không có lỗi chặn dùng thử. Còn hai việc nhỏ cho Agent 5: Y4, Z1.** Phần còn lại ĐẠT.

| Phần | Commit | Kết quả |
|---|---|---|
| Lọc theo kho vật lý, máy chủ | 046679ff9, 6b2220545, 4d6cc1795 | ĐẠT. Người được giao một ngăn, một kho hay không được giao kho nào: lọc theo từng kho chỉ thu hẹp danh sách họ vốn thấy, không thêm phiếu nào. Mười báo cáo (KB02, 03, 05, 06, 07, 12 đến 16) và tồn kho không lộ kho ngoài phạm vi |
| Ô lọc Kho dùng chung | 535f6dadb, eb7ea426e | ĐẠT. Đường dẫn cũ mang mã một ngăn vẫn mở được |
| Hộp xác nhận hiện lô, hạn, số seri | eadabf1c7 | ĐẠT (đọc mã và bài kiểm) |
| Y1 | f39b1318b | ĐẠT. Có sửa *Thực xuất* thì lần bấm đầu chưa ghi sổ, hiện câu nhắc; bấm lại cùng số mới ghi. Đổi số lần nữa thì hỏi lại |
| Y2 | ad10ada75 | ĐẠT, trừ ca Y4. Lưu lại, xác nhận lại không chia lại dòng; hủy phiếu và chuyển kho đưa seri về đúng chỗ |
| Y3 | af0ea7475 | ĐẠT. Ô dạng chữ giữ nguyên |
| Câu nhắc khi hủy lần nhận, tách chữ dán | 562a2433d | ĐẠT (đọc mã và bài kiểm); chưa bấm thử trên dev |
| Khung lỗi và khung cảnh báo tách riêng, bề rộng cột | a16dcd0e9 | ĐẠT |
| Ô Phân loại hàng ở Báo cáo kho | 87e0b7094 | ĐẠT. Thiếu quyền đọc danh mục thì lùi về ô gõ chữ |

Theo luật có sẵn, giao một ngăn là giao cả kho vật lý chứa ngăn đó, nên người này thấy phiếu của mọi ngăn trong kho ấy. Không phải lỗi của đợt lọc.

**Cần sửa, đều nhỏ** (đã sửa cùng ngày, kiểm lại ở mục 22):

| # | Ca | Hiện nay | Đề nghị |
|---|---|---|---|
| Y4 (Agent 5) | A1 ghi ở lô A đã hết. Phiếu nháp quét A1 đã lưu lấy lô B. Trước khi xác nhận, lô C hạn gần hơn nhập về | Máy đổi dòng sang lô C dù lô B còn đủ, nên lệch phiếu đã in và hàng đã bốc. Dòng không ghi seri, hoặc ghi seri lạ, thì giữ lô B. Máy có trả cảnh báo và hỏi lại, không ghi sổ âm thầm | Ở điều kiện giữ dòng của `fill_lots_by_serial`, chỉ xét lô còn hàng: `{x for x in groups if everything.free(key, x) > 0} <= {ln.lot_id}`. Đã thử trên bản chép riêng: 131 bài đạt |
| Z1 (Agent 5, có từ trước đợt này) | Thủ kho chỉ được giao kho NM gõ thẳng `warehouse_code` của kho TM vào đường dẫn màn Nhận hàng | Đơn họ vốn thấy vẫn hiện ra, nên biết đơn đó còn dòng giao về TM. Ô lọc không liệt kê kho TM | Người không có quyền xem rộng: chỉ nhận mã kho thuộc phạm vi của họ |

**Bài:** `test_loc_kho_ra_pham_vi_cr810.py` (mới, Z1 đánh `xfail(strict=True)`); `test_kho_seri_ra_ma_v_cr810.py` thêm ca Y4 (`xfail(strict=True)`), ca hủy phiếu
và chuyển kho. Sửa xong bỏ dấu.
Kiểm: bài seri, lô và lọc kho 210 đạt, 2 xfail; bài seri trên MySQL thật 6 đạt (nền ad10ada75); 40 phiếu sinh ngẫu nhiên giữ đúng tổng số, không bị chặn
oan, chia lại ra đúng kết quả cũ; giao diện phân hệ Kho 1225 đạt; typecheck 0.

## 22. Tên kho vật lý, cột Còn về, kiểm lại Y4 và Z1

Rà 22/12, nền 1f094ef76. **Không có lỗi chặn. Y5 nên sửa vì ra số sai ở từng kho; Y6, Y8 nhỏ; Y7 cần điều phối quyết.**

| Phần | Commit | Kết quả |
|---|---|---|
| Tên kho vật lý ở Nhận hàng, thông báo, luật 26, ĐMH, KB03 | 4e02664a8 | ĐẠT |
| Cột *Còn về* khớp thẻ *ĐMH đang về* | 9ed3fd067 (máy chủ) | ĐẠT ở Kho tổng, một kho, một công ty; đơn nhận dư, tạm ngưng, đã đóng không làm lệch. Trừ Y6 |
| Phạm vi của bảng đơn | 9ed3fd067 | ĐẠT. Thủ kho chỉ thấy đơn trong phạm vi quyền ĐMH của mình; thiếu một trong ba quyền (giá trị kho, ĐMH, yêu cầu thanh toán) thì không có bảng. Vai Thủ kho mẫu không có quyền ĐMH nên không thấy bảng này |
| Y4, Z1 | 189809986 | ĐẠT |
| Cảnh báo không lặp số dòng, nút *Đóng* | a67673b2d | ĐẠT |
| Tên kho trên phiếu kho, hộp xác nhận, số seri | a9d2b15a9, ebaac3c64 | ĐẠT, trừ Y8. Trường mới chỉ là tên kho của phiếu, số seri mà người xem đã được thấy; không thêm phiếu nào |

**Cần sửa:**

| # | Ca | Hiện nay | Đề nghị |
|---|---|---|---|
| Y5 (Agent 3) | Dòng ĐMH 100 về kho A, trong đó một lần giao 40 ghi kho B | Kho A hiện còn về 100, kho B hiện 0. Số trên thẻ sai từ trước; từ 9ed3fd067 đơn này cũng mất khỏi bảng đơn của kho B. Báo cáo *Cần đặt thêm* của kho B dùng cùng số nên có thể đề xuất đặt dư | Tính theo kho của lần giao, trống thì kho của dòng, như màn Nhận hàng (`_effective_code`). Phần chưa lập lần giao tính về kho của dòng. Kho tổng giữ nguyên 100 |
| Y6 (Agent 3, nhỏ) | Mã kho hay mã hàng trên ĐMH gõ khác hoa thường hoặc thừa dấu cách (*kva*, *KVA* kèm dấu cách) | MySQL coi là một nên bảng có dòng, còn thẻ so bằng Python nên ra 0. Đã chạy trên MySQL thật: thẻ 0, cột 10 | Ở `_incoming` và chỗ gắn theo mã hàng, bỏ dấu cách và hoa thường trước khi so. Chưa biết dữ liệu thật có ca này không |
| Y7 (điều phối quyết, có từ trước) | Mã tính tồn bằng Cái, ĐMH đặt 10 Thùng, mức tối thiểu 1.000 | *ĐMH đang về* ghi 10 như thể 10 cái, *Cần đặt thêm* ghi 990 | Có hệ số lần nhận trước thì đổi ra đơn vị tồn; chưa có hệ số thì ghi kèm đơn vị ĐMH và không trừ vào *Cần đặt thêm* |
| Y8 (Agent 2, nhỏ) | Hai chỗ gọi `siteSubLabel` thiếu loại ngăn: `stock-doc-detail-page.tsx:421` (phiếu chuyển một bước, kho đến không có trong danh mục người xem đọc được) và `stock-lookup-page.tsx:339` (dòng *Đã chọn*) | Ngăn Dùng được còn hiện *Kho › Hàng DEGO*. Màn Số seri dùng dấu chấm giữa (*Agama · Lỗi*), chỗ khác dùng *›* | Truyền thêm `to_warehouse_kind`, `sub_kind`; đổi dấu ở `serialPlace` cho cùng kiểu |

**Kiểm lại cùng ngày:** Y8 đã sửa đủ ba chỗ ở 512508865, ĐẠT. Kèm a953cd7b8 (màn Số seri ghi *từ* khi hàng còn trong kho, *cho* khi đã ra), ĐẠT:
phiếu chuyển không mang nhà cung cấp nên không ghi nhầm *từ*. Giao diện phân hệ Kho 1246 đạt, typecheck 0. Còn Y5, Y6, Y7.

**Cập nhật 22/12:** Y5, Y6 đã sửa ở `stock/incoming_split.py`, gỡ dấu `xfail`, chờ chạy lại bài và rà. Y7 ghi vào mục 7.3 của
`tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md`, làm trước khi nạp dữ liệu thật.

**Rà 6d2e4107a (22/12):** Y5, Y6 ĐẠT đúng ca đã nêu; cột *Trạng thái* của Phiếu kho và ô lọc KB03, KB13 ĐẠT ở mức mã và bài. Luật chia mới còn sai
hai ca Y9, Y10. Không chặn demo.

- Cộng các kho luôn bằng Kho tổng: 200.000 ca ngẫu nhiên của hàm chia, và 5 bộ đơn ngẫu nhiên qua API (nhận dư, nhận thiếu nhiều lần, dòng và đơn đã đóng).
- Y6 trên MySQL 8 thật: mã lệch hoa thường, thừa dấu cách ra đúng 160 ở kho A, 40 ở kho B, tổng 200. Với 20.000 dòng ĐMH và 40.000 lần giao, mỗi lần tính dưới 0,1 giây.

| # | Ca | Hiện nay | Đúng ra |
|---|---|---|---|
| Y9 (Agent 3) | Đặt 100. Kho A được giao 100, nhận 60. Lập lần giao 40 sang kho B, kho B mới nhận 20 | Trước khi B nhận: B còn về 40 (đúng). B nhận 20 xong thì 20 còn lại nhảy về A, B ra 0 | 20 vẫn của B |
| Y10 (Agent 3) | Kế hoạch A 60, B 40. Kho A ghi 30 bằng *Lần nhận ngoài kế hoạch* (số giao 0) | A còn 60, B còn 10 | A còn 30, B còn 40 |

Cả hai chỉ xảy ra khi tổng các lần giao còn thiếu lớn hơn số còn lại của dòng. Kho tổng vẫn đúng, chỉ lệch giữa các kho, nên *Cần đặt thêm* của kho
bị thiếu số có thể đề xuất dư. Đề nghị sửa trong `split_remaining`:

1. Lần nhận vượt số giao (kể cả lần ngoài kế hoạch) thì phần vượt trừ trước vào phần còn thiếu của lần giao khác **cùng kho**.
2. Vẫn xét lần giao chưa nhận gì trước; cùng nhóm thì xét **lần giao sau trước**, vì lần sau là lần bù cho lần trước.

Đã thử cách này trên 11 ca, gồm đủ 7 ca Agent 3 viết và Y9, Y10: đúng hết.

**Kiểm lại 67cb80ac8 (22/12):** Y9, Y10 ĐẠT, đúng cách đã đề nghị, hai dấu `xfail` đã gỡ. Điểm tự quyết của Agent 3 (kho có nhiều lần giao còn thiếu thì phần
nhận vượt bù cho lần xếp cuối trước) hợp lý: phần thiếu của lần cũ được xóa trước, lần giao mới giữ nguyên. Đã chạy:

- 200.000 ca ngẫu nhiên: tổng các kho luôn bằng số còn lại của dòng.
- 76.294 ca tính được đáp số từng kho (phần còn lại đúng bằng phần thiếu của các kho): từng kho đều đúng. Cũng các ca đó khi phần còn lại chỉ bằng một nửa: không kho nào vượt phần thiếu của mình.
- 22 tệp bài máy chủ có dùng số còn về 493 đạt, không còn xfail.

**Khung dùng chung sau duoc-CR-861 đến 871 (5bf6325b6):** không thấy ảnh hưởng tới Kho. Màn Kho không dựng bằng khung danh mục `shared/crud`, chỉ lấy hàm kiểm mã
`isPlainCode` (không đổi). Thẻ tệp đính kèm của Phiếu kho có thêm dáng gọn, mặc định tắt. Giao diện Kho và khung dùng chung 2874 đạt, typecheck 0, eslint 0 lỗi.

Kiểm lần này: 97 tệp bài máy chủ của Kho 1099 đạt; tệp bài Còn về 24 đạt, 2 xfail (Y9, Y10); giao diện phân hệ Kho 1246 đạt; typecheck 0, eslint 0 lỗi. Chưa bấm trên dev.

Ghi nhận, không sửa: cột *Phiếu nhập kho* của bảng đơn hiện cả số phiếu ở kho ngoài phạm vi người xem. Chỉ có số phiếu, bấm vào thì bị chặn; cùng cách với lịch sử số seri.

**Bài:** `test_con_ve_dmh_ra_cr810.py` (mới; Y5 từng đánh `xfail(strict=True)`, đã bỏ dấu khi sửa). Y9, Y10 đã sửa, bỏ dấu `xfail`.
Kiểm: 30 tệp bài máy chủ của Kho 387 đạt, 1 xfail; giao diện Kho và khung dùng chung 1561 đạt; typecheck 0, eslint 0 lỗi. Chưa bấm trên dev.
