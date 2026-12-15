# Rà mã độc lập vòng 8: D19 hướng B, phần kẹp theo dòng tồn qua nhiều ĐMH (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập (chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `e0dfbc6fe` trên `erp-v2` (lượt sửa sau bản rà vòng 7: C1, C2, G4, G5, G6). Tệp `po_price_sync.py` và bài
`test_gia_kho_theo_dmh_vong6_cr810.py` trong container `api` trùng md5 với cây làm việc. Chạy bằng SQLite trong bộ nhớ của bài kiểm,
không đụng DB thật. Bài thử tay ở `D:\tmp\rv8_810\` (ngoài repo, không commit): `test_probe_rv8.py` (R1 đến R5, M3 đến M5),
`test_probe_rv8b.py` (R5, R6, thử cách sửa), `pps_old.py` (bản `po_price_sync.py` trước commit, để chạy bài mới trên mã cũ).
Bản vòng 7: [ra-ma-d18-d19-vong7.md](ra-ma-d18-d19-vong7.md).

Mọi ví dụ dùng mã chai, thương hiệu IDA, kho HL, giá ĐMH ban đầu 1.000. Cặp *tổng* là (cộng dồn vào tồn, cộng dồn vào chi phí) của
mọi phiếu ngầm của một ĐMH. Bộ dựng chung của R1 đến R3, R6: ĐMH A 60 cái, ĐMH B 40 cái cùng vào HL, nhập tặng 200 cái giá 0, xuất
150: HL 150 cái = 50.000.

## 1. Kết luận

**TRẢ VỀ** vì C1 (phần kẹp gộp qua mọi ĐMH: ĐMH khác sửa giá rồi sửa lại khi tồn không đổi thì dòng tồn không về như cũ) và C2 (hủy
phiếu nhập để lại dòng hoàn mồ côi, sửa giá đi một vòng khi tồn không đổi thì dòng tồn không về như cũ, kể cả chỉ một ĐMH).

## 2. Bảng từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 vòng 7: hai ĐMH cùng dòng tồn chia nhau hàng còn lại | **Đạt** | Q5 vòng 7 nay HL 55.000, A (3.000, 3.000), B (2.000, 2.000). Bài mới chạy trên mã cũ (M3) ra 59.000 nên bài đỏ trên mã cũ |
| C2 vòng 7: phần kẹp của dòng tồn được mọi dòng nhập của cùng ĐMH hoàn | **Đạt** | Q10 hai biến thể HL 50.000, tổng (0, 0); Q9 về 8.666,67. Mã cũ (M4, M5): 60.000 và 10.153,85 |
| Hai ĐMH, chỉ A đổi giá lên xuống nhiều lần | **Đạt** | R1: A qua 0 / 1.500 / 0 / 2.000 / 300 / 0 / 1.000: mọi bước không âm, sổ khớp; về HL 50.000, A (0, 0), B (0, 0) |
| Hai ĐMH, B hoàn phần kẹp do A để lại | **Không đạt** | C1 dưới (R5, R6 B); thêm G1 về tổng riêng từng ĐMH (R2) |
| Hủy phiếu nhập của một ĐMH sau khi có kẹp | **Không đạt** | C2 dưới (R3, R3c) |
| Ba ĐMH cùng khóa, số lẻ, hàng xuất xen giữa | **Đạt** | R4 (giá 1.000,37 / 999,99 / 1.234,5; 7 + 5 + 3, tặng 4, xuất 6; mười bước có xuất xen): không âm, sổ khớp, vào tồn + vào chi phí của từng ĐMH về 0 khi giá về như cũ. R4b (tồn không đổi, ba ĐMH đi vòng xen kẽ): HL về đúng 10.746,24 |
| Dòng tồn hết hàng rồi nhập lại | **Không đạt** | R5, thuộc C1 |
| Bất biến vào tồn + vào chi phí = phần chênh | **Đạt** | Từng ĐMH ở R1 đến R6; dòng `expense = delta - written` (`po_price_sync.py:295`) |
| Không dòng âm | **Đạt** | Mọi bài thử khẳng định HL, BS không âm sau từng bước và `assert_balance_matches_ledger` |
| Thứ tự khóa, kẹt khóa | **Đạt**, có N1 | Mục 5 |
| G4, G5, G6 vòng 7 | **Đạt** | Docstring bài vòng 3, bài N3 gán chữ viết thẳng (`test_gia_kho_theo_dmh_vong6_cr810.py:92`), D19 và docstring dòng 28-31 nêu ca 0 đồng |
| Bài kiểm mới khẳng định thật | **Đạt** | Mục 6 |
| Bài thử cũ vòng 6, vòng 7 chạy lại | **Đạt** | Q1 đến Q10, P1 đến P6: số như bản vòng 7 trừ Q5 (nay 55.000), Q9, Q10 (nay đúng); bốn bài thử cũ dùng hàm đã bỏ (`_sum_clamped_by_row`) không chạy lại |

## 3. Lỗi chặn

### C1. Phần kẹp gộp qua mọi ĐMH: ĐMH không gây kẹp đi một vòng giá thì dòng tồn mất tiền

- Chỗ: `backend/app/modules/stock/po_price_sync.py:172-194` (`_sum_clamped_by_key` cộng dòng kẹp và dòng hoàn của mọi ĐMH ở khóa
  đó) và `_split` dòng 281-288 (`back = min(share, clamped[...])`: lần tăng nào vào khóa đó cũng hoàn trước).
- Lỗi: khi lần tăng hoàn phần kẹp, lần giảm sau chỉ kẹp lại nếu giá trị dòng tồn đã về 0. Dòng tồn có hàng mới vào sau lúc kẹp (nên
  giá trị dương) mà phần kẹp cũ còn treo thì lần tăng của ĐMH B bị đổ vào chi phí, còn lần giảm của B trừ thẳng vào giá trị dòng.
  B sửa giá nhầm rồi sửa lại (tồn không đổi) là dòng tồn mất tiền. Vi phạm luật chủ dự án chốt: *sửa giá A -> B -> A khi tồn không
  đổi thì mọi dòng tồn và tổng chi phí về như cũ*. Trước commit này phần kẹp theo từng dòng nhập nên B không đụng phần kẹp của A.
- Tái hiện R5 (dòng tồn hết hàng rồi nhập lại): A 60 cái, tặng 100 giá 0, xuất 100 (HL 60 cái = 22.500); A sửa 0 (HL 0, kẹp
  37.500); xuất nốt 60 (HL 0 cái); ĐMH B nhập 40 cái (HL 40 cái = 40.000). B sửa 1.100 rồi về 1.000:
  - Mã ra: B lên 1.100 giữ 16 cái (40 × 40 / 100, vì phiếu nhập của A vẫn tính vào tổng số nhập), phần 1.600 vào tồn bị dùng hoàn
    phần kẹp của A; về 1.000 thì trừ 1.600 vào HL. HL **38.400**, B (-1.600, 1.600).
  - Đúng luật: HL về **40.000**, B (0, 0).
- Tái hiện R6 B: bộ dựng chung; A sửa 0 (HL 0, kẹp 10.000); phiếu nhập tay 50 cái giá 1.000 (HL 200 cái = 50.000). B sửa 1.500 rồi
  về 1.000: mã ra HL 60.000 rồi **40.000** (B (-10.000, 10.000)); đúng luật **50.000**.
- Ca thực tế: một mã bao bì mua liên tục nhiều đơn về cùng kho; có một đơn từng giảm giá sâu (kẹp) rồi hàng mới về; người khác sửa
  giá đơn mới rồi sửa lại.
- Về lựa chọn của người sửa (phần kẹp gộp theo khóa qua mọi ĐMH): ngoài ca trên, tổng riêng từng ĐMH lệch (G1). Không có chỗ nào
  làm tổng sai khi mọi ĐMH đều đi trọn vòng (R2 cả hai thứ tự về HL 50.000, tổng hai ĐMH (0, 0)), nhưng ca chỉ một ĐMH đổi giá trong
  lúc dòng tồn có giá trị là sai như trên.
- Thử cách sửa (`test_probe_rv8b.py`, `by_po=True`): phần kẹp còn treo tính theo **(ĐMH, khóa dòng tồn)**, thêm điều kiện
  `StockDoc.source_id == po_id` vào `_sum_clamped_by_key`: R5 về 40.000, R6 B về 50.000, Q10 và Q9 (bài C2 vòng 7) vẫn đạt, nhiều
  dòng nhập cùng ĐMH vẫn dùng chung phần kẹp. Gộp với cách sửa C2 dưới. Sửa luôn câu ở docstring dòng 21-22, D19 và `api.md` (*mọi
  ĐMH*).

### C2. Hủy phiếu nhập để lại dòng hoàn mồ côi; tổng ròng dương bù trừ lần kẹp sau

- Chỗ: `po_price_sync.py:189-194` (tổng ròng theo khóa, giữ cả phần dương) cùng `posting_service.py:741-750` (hủy phiếu nhập hủy
  các phiếu ngầm trỏ vào nó: hủy dòng kẹp của phiếu đó nhưng dòng hoàn do dòng nhập khác ghi vẫn còn).
- Lỗi: dòng nhập X bị kẹp, dòng nhập Y (khác phiếu, hay khác ĐMH) hoàn phần kẹp đó; hủy phiếu nhập của X thì dòng kẹp mất, dòng hoàn
  của Y còn, tổng ròng ở khóa thành dương. Hàm bỏ phần dương lúc trả nhưng lần kẹp sau cộng vào tổng ròng đó nên bị bù mất một
  phần: lần tăng sau chỉ hoàn phần còn lại, phần dư vào giá trị dòng. Trước commit này kẹp và hoàn cùng dòng nhập, hủy phiếu nhập
  hủy cả hai nên không có dòng mồ côi; lỗi sinh ra từ C2 vòng 7 (gộp theo khóa) và xảy ra **cả khi chỉ có một ĐMH**.
- Tái hiện R3c (một ĐMH, hai phiếu nhập 60 + 40, tặng 200 giá 0, xuất 150): sửa 0 (phiếu 1 kẹp 10.000, phiếu 2 kẹp 40.000), sửa 500
  (phiếu 1 hoàn 30.000, phiếu 2 hoàn 20.000), hủy phiếu nhập 2 (tổng ròng kẹp ở khóa +20.000), sửa 1.000 (HL 110 cái = 30.000). Từ
  đây tồn không đổi, sửa 0 rồi về 1.000: mã ra HL **50.000** (lần kẹp 30.000 bị bù 20.000 nên chỉ hoàn 10.000); đúng luật **30.000**.
- Tái hiện R3 (hai ĐMH): bộ dựng chung, A sửa 0, B sửa 1.100 (B hoàn 4.000 của A), hủy phiếu nhập A (HL 90 cái = 30.000, tổng ròng
  kẹp +4.000). B sửa 0 rồi về 1.100 (tồn không đổi): mã ra **34.000**; đúng luật **30.000**. Đối chứng không có bước B tăng trước khi
  hủy (R3n): về đúng 30.000.
- Thử cách sửa (`test_probe_rv8b.py`): tính phần kẹp còn treo bằng cách **đi lại các dòng kẹp và dòng hoàn theo thứ tự id, không cho
  xuống dưới 0** (`treo = max(0, treo - (amount + expense_amount))`): dòng hoàn mồ côi bị bỏ qua. R3 và R3c về 30.000 ở cả hai cách
  gộp; Q10, Q9 vẫn đạt.
- Thêm bài cho R3c và R5 (hoặc R6 B) theo số ở trên.

## 4. Nên sửa

### N1. Đọc phần kẹp và tổng số nhập của ĐMH khác bằng ảnh chụp lập trước lúc khóa dòng tồn

- Chỗ: `_sync_doc` (`po_price_sync.py:322-343`). Câu đọc thường đầu tiên (dòng 325, `PODelivery`) lập ảnh chụp của MySQL (mức mặc
  định REPEATABLE READ, mã không đổi mức); khóa dòng tồn ở dòng 341; hai hàm cộng dồn ở dòng 342-343 đọc theo ảnh chụp cũ đó. Chú
  thích dòng 413-414 chỉ đúng cho dữ liệu cùng phiếu nhập (khóa phiếu nhập có trước ảnh chụp).
- Ảnh hưởng: nay hai hàm đọc dữ liệu của MỌI ĐMH, mà hai ĐMH khác nhau khóa hai phiếu nhập khác nhau; chỗ nối tiếp duy nhất là khóa
  dòng tồn, đến sau ảnh chụp. Hai người sửa giá hai ĐMH cùng mã cùng kho cùng lúc: lần chạy sau thấy giá trị dòng tồn mới (đọc có
  khóa) nhưng phần kẹp còn treo cũ, có thể hoàn hai lần cùng một phần kẹp hoặc bỏ sót. G7 vòng 7 (phiếu nhập xác nhận chen giữa) nay
  rộng ra cả phiếu nhập của ĐMH khác. Cửa sổ hẹp, SQLite không tái hiện được; kết luận từ đọc mã và cách MySQL lập ảnh chụp.
- Gợi ý: khóa dòng tồn ngay sau khóa phiếu nhập, trước mọi câu đọc thường (mã của phiếu nhập lấy bằng câu đọc có khóa, hoặc khóa theo
  mọi mã của phiếu nhập), rồi mới đọc phần còn lại.

### N2. Chính ĐMH gây kẹp đi một vòng giá sau khi có hàng mới vào dòng tồn cũng không về như cũ (có từ vòng 5)

- Tái hiện R6 A: bộ dựng chung, A sửa 0 (kẹp 10.000), nhập tay 50 cái giá 1.000 (HL 50.000); A sửa 500 rồi về 0: HL 70.000 rồi
  **40.000**, đúng luật 50.000. Cả hai cách sửa thử ở C1, C2 vẫn ra 40.000.
- Gốc: hai luật chủ dự án chốt va nhau khi dòng tồn đang treo phần kẹp mà có giá trị (*lần tăng hoàn phần kẹp trước* và *A -> B -> A
  về như cũ*): lần tăng hoàn, lần giảm không kẹp lại vì dòng còn giá trị.
- Cần *chủ dự án* chọn: (a) ghi thành giới hạn đã biết ở D19 cạnh N1 vòng 6; hoặc (b) cho lần giảm **lấy lại phần đã hoàn** của cùng
  ĐMH, cùng khóa trước (đưa lại vào phần kẹp còn treo), chỉ phần dư mới trừ giá trị dòng, để lên và xuống đối xứng. Hướng (b) chưa
  thử.

## 5. Thứ tự khóa và kẹt khóa

- Không thêm câu khóa mới: vẫn khóa phiếu nhập rồi các dòng tồn ở kho của phiếu nhập theo `BalanceKey.order`
  (`po_price_sync.py:139-169`), đúng thứ tự của hàm xác nhận phiếu. Hai hàm cộng dồn mới là câu đọc thường, không khóa khoảng, nên
  không sinh cặp khóa chéo với phiếu nhập hay phiếu ngầm của ĐMH khác. Kẹt khóa vẫn đổi thành `ConcurrentWrite`, thử lại, quá số
  lần thì ghi nhật ký ĐMH, không chặn Thu mua.
- Điểm cần sửa là chỗ đọc ảnh chụp cũ, ghi ở N1.

## 6. Bài kiểm có khẳng định thật

- `test_hai_dmh_khac_nhau_cung_dong_ton_chia_nhau_hang_con_lai` (`test_gia_kho_theo_dmh_vong6_cr810.py:119`): chạy cùng kịch bản
  bằng mã trước commit (M3) ra HL 59.000, A (5.000, 1.000), B (4.000, 0); bài khẳng định (3.000, 3.000), (2.000, 2.000) nên đỏ trên
  mã cũ. Đạt.
- `test_phan_kep_cua_dong_ton_duoc_moi_dong_nhap_hoan` hai biến thể (dòng 147): mã cũ (M4) ra HL 60.000, tổng (10.000, -10.000);
  bài khẳng định 50.000 và (0, 0). Đạt.
- `test_phan_kep_so_le_mot_phieu_hai_dong_va_phieu_khac_ve_dung_gia_tri` (dòng 167): mã cũ (M5) ra 10.153,85; bài khẳng định
  8.666,67. Đạt.
- Chưa có bài cho C1, C2 ở trên (R5, R6 B, R3, R3c).

## 7. Gợi ý

- **G1. Tổng riêng từng ĐMH lệch khi hoàn chéo.** R2 thứ tự A về trước: cả hai ĐMH đã về 1.000 mà A (4.000, -4.000), B (-4.000,
  4.000); tổng hai ĐMH (0, 0). Hiện chưa có màn hay báo cáo nào cộng chi phí theo ĐMH (`expense_amount` không có ở frontend-v2,
  backend không gom theo `source_id`), chỉ thấy trên dòng của phiếu ngầm: phiếu *Giá ĐMH B đổi* mang dòng hoàn phần kẹp của A. Sửa C1
  theo (ĐMH, khóa) thì hết.
- **G2. Tổng số nhập vẫn tính phiếu nhập của lượt hàng đã đi hết** (R5: phiếu A 60 cái đã xuất hết vẫn làm B chỉ giữ 16 trên 40
  cái, 2.400 của 4.000 vào chi phí dù hàng của B còn nguyên). Đúng định nghĩa *tổng số nhập vào dòng tồn* của C1 vòng 7 và giới hạn
  hướng B (không lần theo lượt hàng); ghi lại cho *chủ dự án*.
- **G3. Làm tròn** như G3 vòng 7 (Q8 lệch 0,03), không đổi.

## 8. Kết quả chạy kiểm

- Lệnh được giao, từng tệp riêng, không `-n`: vòng 2 **13 đạt**, vòng 3 **14 đạt**, vòng 4 **5 đạt**, vòng 5 **10 đạt**, vòng 6
  **8 đạt**; 0 hỏng.
- Thêm: `test_gia_kho_theo_dmh_cr810` **9 đạt**, `test_sua_gia_dmh_sau_duyet_cr794` **28 đạt**.
- Thử tay vòng 8: `test_probe_rv8.py` 13 bài (R3, R3c hỏng đúng như C2, còn lại đạt); `test_probe_rv8b.py` 18 bài (in số mã hiện tại
  và hai cách sửa thử). Bài thử vòng 6, vòng 7 chạy lại: 22 đạt.
- Không chạy migration, không ghi DB thật, không sửa mã, không commit.
