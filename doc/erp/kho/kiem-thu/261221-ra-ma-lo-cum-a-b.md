# Biên bản rà mã lô cụm A, B (bao-CR-810)

Bản 0.2 · 21/12/2026 · Người rà: Agent 4 (rà độc lập, không phải người viết mã) · Người viết mã: Agent 5

## Mục lục

1. [Phạm vi và cách rà](#1-phạm-vi-và-cách-rà)
2. [Kết luận](#2-kết-luận)
3. [Lỗi tìm được](#3-lỗi-tìm-được)
4. [Điểm nhỏ, ghi lại không sửa](#4-điểm-nhỏ-ghi-lại-không-sửa)
5. [Đã soát, không thấy lỗi](#5-đã-soát-không-thấy-lỗi)
6. [Việc tiếp theo](#6-việc-tiếp-theo)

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
đọc lại mã và chạy lại bài. R3 còn chờ: bài kiểm đánh dấu `xfail(strict=True)`, sửa xong bài tự báo xanh bất ngờ và phải bỏ dấu.

| # | Lỗi | Mức | Trạng thái |
|---|---|---|---|
| R1 | Gộp dòng máy chọn giữ đơn vị giao dịch cũ, lần lưu sau mất hàng | Sai số, mất số lặng lẽ | **Đã sửa** |
| R2 | Chia lại lúc xác nhận không tính dòng người chọn cùng lô | Chặn nhầm luật 7 | **Đã sửa** |
| R3 | Xác nhận đã đọc cảnh báo mà máy chia lại sang lô hết hạn thì ghi sổ luôn | Bỏ qua cảnh báo luật 14 | Chờ A1 chia việc (máy chủ + hộp xác nhận) |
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

### R3. Đã đọc cảnh báo rồi máy mới chia lại sang lô hết hạn (chưa sửa)

- **Chỗ:** `stock/controller.confirm_stock_doc`: `refresh_auto_lots` chạy rồi `post_stock_doc(acknowledged=data.acknowledged)`.
- **Dựng lỗi:** lô OK1 còn hạn có 50, lô EXP1 hết hạn có 100. Phiếu xuất 50: máy chọn OK1, bản xem trước không có cảnh báo. Phiếu
  khác lấy 45 của OK1. Người xác nhận bấm Đồng ý (`acknowledged: true`, đã đọc cảnh báo của bản xem trước): máy chia lại 5 OK1 +
  45 EXP1 và ghi sổ luôn. Cảnh báo luật 14 *lô đã quá hạn dùng* không ai được thấy.
- **Hướng sửa (cần hai bên):**
  - Máy chủ: `refresh_auto_lots` trả `True` (có chia lại) thì coi như chưa đọc cảnh báo, gọi `post_stock_doc` với
    `acknowledged=False`.
  - Giao diện: `handleAgree` ở `stock-doc-detail-page.tsx` đang coi mọi lần trả 200 là đã xác nhận. Nhận `posted = false` thì phải
    giữ hộp mở với danh sách cảnh báo mới. Tệp này Agent 2 đang sửa (N1..N4).
- **Bài:** `test_r3_...` (`xfail strict`).

### R4. Sửa số nhận tìm lại lô theo số lô (đã sửa)

- **Chỗ:** `goods_receipt/receiving_service.correct_receipt` dựng `ReceiptLotIn(lot_no, mfg_date, exp_date, qty)` từ lô cũ rồi gọi
  `record_receipt`, nơi `_lot_parts` gọi `ensure_lots` với nhà cung cấp của ĐMH.
- **Dựng lỗi:** nhận 60 lô S1, sau đó người có `stock.write` sửa nơi làm ra của lô S1 ở KB05 (`PATCH /lots`, thiết kế 3.5 cho
  sửa). Sửa số nhận 60 thành 45: không tìm thấy (S1, nhà cung cấp ĐMH) nên máy tạo lô S1 **mới**. Phiếu mới ghi lô mới, hai lô
  cùng số S1 cùng mã.
- **Hướng sửa:** lần ghi lại trỏ thẳng id lô của dòng cũ, không tìm lại theo tên. Ví dụ `ReceiptLotIn` thêm thuộc tính riêng
  (`PrivateAttr`, không nhận từ JSON) mang `lot_id`; `_lot_parts` dùng id đó và chỉ gọi `ensure_lots` cho phần không có id.
  `receiving_service.py` và `ReceiptLotIn` là chỗ cụm C (seri) đang sửa nên để Agent 5 làm.
- **Đã sửa** (Agent 5, f3aa2c048): đúng hướng trên; `correct_receipt` đặt `_lot_id` của dòng cũ, `_lot_parts` chỉ gọi
  `ensure_lots` cho lô chưa có id. Đã bỏ dấu `xfail`.
- **Bài:** `test_r4_sua_so_nhan_giu_dung_lo_cu_khi_noi_lam_ra_cua_lo_da_sua`.

## 4. Điểm nhỏ, ghi lại không sửa

| # | Điểm | Vì sao không sửa |
|---|---|---|
| N1 | `GET /lots?q=` dùng `LIKE '%q%'` không thoát `%`, `_`: gõ `%` ra mọi lô của mã | Chỉ là ô gợi ý, không lộ số tồn, đã khoanh theo mã và luật *lô có dòng sổ hoặc do mình tạo* |
| N2 | Một lần nhận gõ cùng số lô hai lần với hai ngày khác nhau: lô lấy ngày của lần đầu, ngày lần sau bị bỏ không báo | Đúng luật *lô đã có chỉ điền ngày đang trống* (08 mục 4); giao diện nên chặn trùng số lô trong một hộp |
| N3 | `ensure_lots` trả 409 ở bước 1b thì lần giao mới (số 0) của bước 1 nằm lại | Cùng kiểu với lỗi bước 2 có sẵn (`SyncError` sau khi commit bước 1); lần giao rỗng không cộng số |
| N4 | Đổi **ngày** của phiếu không chọn lại lô (chỉ đổi kho, công ty mới chọn lại) | Đúng thiết kế 4.1 dòng *Lưu lại*; lô còn hạn hay hết hạn có thể đổi theo ngày. Lúc xác nhận vẫn có cảnh báo luật 14 |
| N5 | Số luật 41, 42 (seri) đã giữ chỗ ở sổ `rules.RULE_TITLES` | Cụm C thêm luật nhớ khai vào sổ, bài `test_so_luat_kho_khong_trung.py` canh |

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

1. A1 chia R3: phần máy chủ (`controller.confirm_stock_doc`) và phần hộp xác nhận (`stock-doc-detail-page.tsx`) làm cùng một đợt.
   Bỏ dấu `xfail` ở bài R3. Hợp đồng đã chốt với Agent 2: chia lại thì trả `posted = false` kèm cảnh báo mới
   (kiểu trả như xem trước); lần bấm hai không cần mã riêng vì phần chia lại đã lưu, máy không chia nữa.
2. Giao diện ô lô của hộp *Ghi lần nhận* chặn gõ trùng số lô trong một hộp (N2).
