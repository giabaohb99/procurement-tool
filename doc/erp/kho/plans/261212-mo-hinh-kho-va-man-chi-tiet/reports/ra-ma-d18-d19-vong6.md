# Rà mã độc lập vòng 6: D19 hướng B, ghi chú phần kẹp (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập (chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `87af0c985` trên `erp-v2` (hướng B chủ dự án chốt 15/12/2026, N1 và N2 của kiểm thử lần 2). Các merge sau nó
(`bbea546de`, `8dfb3104f`) không đổi `po_price_sync.py`, `posting_service.py` hay bài `test_gia_kho_theo_dmh*` (chỉ thêm
`warehouse_tree.py`). Chạy trong container `api` đang dựng (SQLite trong bộ nhớ của bài kiểm, không đụng DB thật); tệp trong
container trùng md5 với cây làm việc. Bài thử tay ở `D:\tmp\rv6_810\test_probe_rv6.py` (ngoài repo, không commit), chép vào
`/tmp/rv6` của container cùng `conftest.py`, `kho_factory.py`, `nhan_hang_factory.py`. Bản vòng 5:
[ra-ma-d18-d19-vong5.md](ra-ma-d18-d19-vong5.md).

## 1. Kết luận

**TRẢ VỀ** vì C1: một dòng ĐMH nhận làm hai lần vào cùng một kho (hai phiếu nhập, hoặc hai dòng trong một phiếu) thì khi sửa giá,
phần chênh vào tồn bị tính hai lần trên cùng một số hàng còn lại; phần của hàng đã xuất không vào chi phí đủ.

## 2. Bảng từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| Chỉ dòng tồn của chính lần nhập nhận phần chênh | **Đạt** | `po_price_sync.py:214-218`: `own` lọc theo `_is_own_row` (kho của phiếu nhập, thương hiệu, tình trạng, lô của dòng nhập), khớp khóa mà hàm xác nhận dùng cho phiếu nhập (`posting_service._line_key`, kho lấy ở phiếu, thương hiệu / tình trạng / lô lấy ở dòng). Không chỗ nào sửa thương hiệu, lô của dòng lúc xác nhận |
| Hàng ngoài ĐMH ở kho khác không đổi | **Đạt** | Bài mới `test_hang_ngoai_dmh_cung_ma_o_kho_khac_khong_doi_gia_tri` (vòng 5, dòng 162): BS giữ 10.000 qua ba lần sửa, mã cũ sẽ đỏ bài này |
| Hàng đã chuyển đi, đã xuất vào chi phí | **Đạt** khi chỉ một dòng nhập vào khóa đó | Vòng 2 dòng 81: 60 cái, chuyển 30, xuất 20, chênh 18.000: HL 3.000, chi phí 15.000, BS giữ 30.000. Hai dòng nhập cùng khóa: xem C1 |
| Không dòng âm, phần kẹp ghi riêng | **Đạt** | `po_price_sync.py:226-232`. Thử tay P6 (giá lẻ 1.000,37, 7 cái, xuất 3, chuỗi 1.333,33 / 999,99 / 0 / 1.000,37 / 17,01): mọi bước dòng không âm, dòng 4 cái luôn bằng 4 × giá, sổ khớp |
| Hoàn phần kẹp đúng dòng | **Đạt** | Bài vòng 5 dòng 140 (dựng lại trong dòng của phiếu nhập): kẹp -37.500 ở khóa HL, lên lại 1.000 thì HL về 22.500, tổng (0, 0). Số trong bài tính tay khớp: 60 cái ĐMH + 100 cái tặng giá 0, xuất 100, còn 60 cái mang 60.000 × 60 / 160 = 22.500 |
| Bất biến vào tồn + vào chi phí = phần chênh | **Đạt** | `expense = delta - written` (dòng 247). P6: tổng hai phần mỗi bước đúng (giá − 1.000,37) × 7, ví dụ 999,99: -1,52 + -1,14 = -2,66 |
| Chữ ghi chú kẹp mới, chữ cũ vẫn đọc | **Đạt mã**, thiếu bài (N3) | `_sum_clamped_by_row` (dòng 170) đọc cả `PO_CLAMP_NOTE` và `_CLAMP_NOTE_BEFORE_1512`. `posting_service.py:400` chỉ cần chữ mới vì phiếu ngầm lập và xác nhận ngay, không còn phiếu nháp chữ cũ; phiếu hủy đảo dòng kẹp qua `expense_amount`, không đọc ghi chú. Thử tay P3: đổi dòng kẹp về chữ cũ thì lần tăng vẫn hoàn đủ (HL 22.500, tổng (0, 0)); đổi sang chữ khác thì không hoàn (HL 60.000, tổng (37.500, -37.500)), nên đúng là nhờ chữ cũ được đọc |
| Nơi khác còn đọc chữ ghi chú | **Đạt** | Grep cả repo (backend, frontend-v2, frontend): chữ ghi chú chỉ đọc ở `po_price_sync.py:170` và `posting_service.py:400`; giao diện không lọc theo ghi chú |
| Phiếu nhập đã hủy | **Đạt** | `_receipt_doc_ids` bỏ phiếu đã hủy; thử tay P5: về 0, lên 500 (hoàn một phần), hủy phiếu nhập: mọi phiếu ngầm hủy theo, tổng (0, 0), HL 0 / 0, sửa giá tiếp không lập phiếu |
| Lỗi đồng bộ không chặn Thu mua | **Đạt** | Đường lỗi giữ nguyên (`sync_po_prices` dòng 372-400). Vòng 3 dòng 175: kho phiếu nhập khóa sổ thì không ghi gì, ĐMH có nhật ký, lần lưu sau bù đủ 12.000 |
| Khóa ghi, thứ tự khóa | **Đạt**, rộng hơn cần (G1) | Khóa phiếu nhập rồi khóa dòng tồn theo `BalanceKey.order`, như hàm xác nhận |
| Đổi số ở bài cũ | **Hợp lý** | Mỗi chỗ đổi có câu lý do và số đúng theo hướng B (kiểm tay từng bài): vòng 2 dòng 66 (chi phí 12.000, BS 60.000), dòng 81 (3.000 / 15.000), dòng 97 (một phiếu ngầm); vòng 3 (BS 60.000; kho lỗi đổi sang kho phiếu nhập); vòng 4 dòng 50 (-10.000 / -50.000, BS 10.000); vòng 5 dòng 114 (HL 40.000, BS giữ 24.000, tổng (4.000, -4.000)) |
| Bài không xanh giả | **Đạt phần lớn** | Bài BS không đổi và các bài đổi số đều đỏ trên mã cũ. Còn thiếu bài cho chữ cũ (N3) và hai dòng nhập cùng khóa (C1) |

## 3. Lỗi chặn

### C1. Hai dòng nhập cùng khóa dòng tồn: phần còn tồn tính hai lần

- Chỗ: `backend/app/modules/stock/po_price_sync.py:216` (`kept = min(receipt_qty, tổng tồn của own)`), gọi cho từng dòng nhập ở
  `_sync_doc` dòng 296-298 và cho từng phiếu nhập ở `sync_po_prices` dòng 372.
- Lỗi: mỗi dòng nhập coi **toàn bộ** hàng còn lại của dòng tồn là của mình. Hai dòng nhập cùng vào một dòng tồn (hai lần giao của
  một dòng ĐMH về cùng kho, hoặc hai dòng trong một phiếu) thì tổng `kept` vượt số hàng đang có. `planned` chỉ giữ cho khỏi âm khi
  giảm, không giới hạn số lượng.
- Tái hiện (thử tay P1, P1b): ĐMH một dòng giá 1.000, hai lần giao 60 và 40 cái, nhận cả hai vào HL (100 cái, 100.000); xuất 50;
  sửa giá 1.100 (chênh 6.000 + 4.000).
  - Mã ra: vào tồn **9.000** (5.000 + 4.000), vào chi phí **1.000**; HL 50 cái = **59.000** (1.180 / cái trong khi giá ĐMH 1.100).
  - Đúng luật: còn 50 / 100 cái nên vào tồn 5.000, vào chi phí 5.000; HL 50 cái = 55.000.
  - Lệch 4.000 = phần của 40 cái đã xuất, đáng lẽ vào chi phí, lại nằm trong tồn; xuất nốt 50 cái thì 59.000 đi vào giá vốn.
  - Hai lần giao trong hai phiếu (P1) và hai dòng trong một phiếu (P1b) ra cùng số.
- Lỗi này đã có từ vòng 3 (mã cũ cũng tính `kept` riêng từng dòng), không do commit này sinh ra; nhưng đây đúng là ca *hai dòng nhập
  cùng mã* mà luật mới phải đáp ứng (*chỉ chia cho hàng còn lại của chính lần nhập*), và là ca thường gặp (một dòng ĐMH giao nhiều
  lần về một kho rồi sửa giá).
- Gợi ý sửa: trước vòng lặp phiếu ở `sync_po_prices`, cộng số nhập của mọi dòng nhập (mọi phiếu nhập của ĐMH này, cả dòng không
  đổi giá) theo khóa dòng tồn; khi chia, `kept` của một dòng = số nhập × min(1, tồn của dòng tồn / tổng số nhập của ĐMH vào khóa
  đó). Dòng tồn có thêm hàng ngoài ĐMH (tổng số nhập nhỏ hơn tồn) thì giữ như hiện nay. Thêm bài kiểm theo đúng số ở trên.

## 4. Nên sửa

- **N1. Hàng chuyển đi rồi chuyển về cùng dòng: giá trị không về đúng giá ĐMH, có ca về 0 (cần chủ dự án biết và quyết).** Hệ quả
  của hướng B cộng thuật toán *mỗi lần chia phần chênh của lần đó*; mã làm đúng chữ của luật nhưng số ra lệch xa giá ĐMH.
  - P2: 60 cái giá 1.000 ở HL; chuyển hết sang BS; sửa 1.200 (12.000 vào chi phí vì hàng đã đi); chuyển 60 cái về HL (60.000);
    sửa về 1.000: HL 60 cái = **48.000** (800 / cái), chi phí +12.000. Mã trước commit: 60.000.
  - P2b: như trên nhưng sửa 2.000 rồi về 0 rồi về 1.000: lần về 0 kẹp HL ở 0 (phần kẹp -60.000), lần về 1.000 hoàn hết phần kẹp
    trước, HL 60 cái = **0 đồng**, chi phí +60.000. Mã trước commit: 60.000.
  - Chuyển đi rồi về là việc thường (gửi kho gia công rồi nhận phần thừa về, kho con Lỗi rồi về kho thường). Bất biến, không âm
    vẫn giữ; sổ khớp. Nếu chủ dự án coi đây là sai luật thì mục này nâng thành C. Cách xử lý gần nhất mà không lần theo phiếu
    chuyển: ghi vào tài liệu D19 như giới hạn đã biết, hoặc làm phần *lần theo phiếu chuyển* đang để sau.
- **N2. Câu chữ cũ còn sót, nói ngược luật mới.**
  - `po_price_sync.py:24` *Mỗi kho một phiếu ngầm*; dòng 31-33 *Một kho không ghi được thì bỏ kho đó, các kho khác vẫn ghi (L2a)*;
    docstring `_lock_on_hand` dòng 130 *ở mọi kho cùng công ty*: nay mỗi phiếu nhập chỉ một phiếu ngầm ở kho của nó.
  - `posting_service.py:399` chú thích *Máy đã chia theo tổng tồn của mã ở mọi kho cùng công ty*.
  - `test/backend/test_gia_kho_theo_dmh_vong2_cr810.py:3` docstring đầu tệp còn ghi C1 cũ (*hàng đã chuyển vẫn là còn tồn*);
    tên bài dòng 97 `..._o_moi_kho`.
- **N3. Thiếu bài kiểm cho chữ ghi chú kẹp cũ.** Mã đúng (P3), nhưng không bài nào trong repo giữ đường này; bỏ
  `_CLAMP_NOTE_BEFORE_1512` khỏi bộ lọc dòng 170 thì 42 bài vẫn xanh. Nên thêm bài: tạo kẹp, đổi ghi chú dòng kẹp về chữ cũ, tăng
  giá, khẳng định HL về 22.500 và tổng (0, 0).

## 5. Gợi ý

- **G1.** `_lock_on_hand` (`po_price_sync.py:138-150`) vẫn khóa mọi dòng tồn của mã ở mọi kho cùng công ty, trong khi nay chỉ cần
  dòng tồn ở kho của phiếu nhập. Thứ tự khóa vẫn đúng nên không kẹt, nhưng khóa thừa làm phiếu xuất, phiếu chuyển ở kho khác phải
  chờ. Có thể lọc thêm `warehouse_id == doc.warehouse_id`. Vòng `skip` ở `sync_po_prices` nay chỉ còn một kho, giữ được.
- **G2.** Hàng của lần nhập đã đi hết rồi dòng nhận hàng khác cùng khóa (N21 vòng 5) vẫn còn, nay gặp cả ở ca chuyển đi: P4, chuyển
  60 cái sang BS, nhập 60 cái khác giá 500 vào HL, sửa ĐMH 1.200: HL (hàng không thuộc ĐMH) lên 42.000 thay vì 30.000, chi phí 0.
  Mã trước commit ra cùng số. Đúng định nghĩa *dòng tồn mà chính dòng nhập đã vào* nên không tính lỗi; ghi lại cho chủ dự án.
- **G3.** Phần kẹp đã ghi trước 15/12 ở dòng tồn kho khác nay không bao giờ hoàn (docstring dòng 19-20 đã ghi). Nếu dữ liệu dev có
  phiếu ngầm loại này thì dòng kho khác giữ giá trị bị kẹp; nên kiểm dữ liệu dev trước khi lên.

## 6. Kết quả chạy kiểm

- Lệnh được giao (vòng 2, 3, 4, 5): **42 đạt, 0 hỏng** (31 giây).
- Các tệp liên quan khác (`test_gia_kho_theo_dmh_cr810`, `test_sua_gia_dmh_sau_duyet_cr794`, `test_sua_gia_sau_duyet_dmh`, ba tệp
  `test_dong_bo_*_cr810`, `test_noi_goi_dong_bo_so_kho_cr810`, `test_nhan_hang_sua_sau_ra_cr810`), `-n 3`: **102 đạt, 0 hỏng**.
- Thử tay `D:\tmp\rv6_810\test_probe_rv6.py`, 9 bài in số (không khẳng định số đúng, chỉ in để đối chiếu): P1, P1b (C1), P2, P2b
  (N1), P3 hai biến thể (chữ cũ / chữ khác), P4 (G2), P5 (hủy phiếu nhập), P6 (giá lẻ). Số đã ghi ở các mục trên.
- Không chạy migration, không ghi DB thật, không sửa mã, không commit.
