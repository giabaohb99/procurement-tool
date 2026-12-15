# Rà mã độc lập vòng 9: D19 hướng B, phần kẹp theo (ĐMH, dòng tồn) và dòng hoàn mồ côi (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập (chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `fd4272d43` trên `erp-v2` (sửa theo bản rà vòng 8: C1, C2, N1, N2). Tệp `po_price_sync.py`, `posting_service.py` và bài
`test_gia_kho_theo_dmh_vong8_cr810.py` trong container `api` trùng md5 với cây làm việc. Chạy bằng SQLite trong bộ nhớ của bài kiểm,
không đụng DB thật. Bài thử tay ở `D:\tmp\rv9_810\` (ngoài repo, không commit): `test_probe_rv9.py` (T1 đến T9), `test_probe_rv8.py`,
`test_probe_rv8b.py` (chép từ vòng 8, chạy lại trên mã mới), `test_v8_on_v7.py` + `pps_v7.py` (bài vòng 8 chạy trên bản
`po_price_sync.py` của `e0dfbc6fe`). Bản vòng 8: [ra-ma-d18-d19-vong8.md](ra-ma-d18-d19-vong8.md).

Mọi ví dụ dùng mã chai, thương hiệu IDA, kho HL, giá ĐMH ban đầu 1.000. Cặp *tổng* là (cộng dồn vào tồn, cộng dồn vào chi phí) của
mọi phiếu ngầm của một ĐMH. Bộ dựng chung: ĐMH A 60 cái, ĐMH B 40 cái cùng vào HL, nhập tặng 200 cái giá 0, xuất 150: HL 150 cái =
50.000.

## 1. Kết luận

**ĐƯỢC NHẬN.** C1 và C2 vòng 8 đã sửa đúng, bài mới khẳng định thật (đỏ trên mã vòng 7). Ca thường gặp (một ĐMH sửa lên xuống nhiều
lần, xuất xen giữa, hủy phiếu nhập rồi nhập lại, hai ĐMH cùng khóa mỗi ĐMH đi vòng riêng hoặc xen kẽ, có xuất xen giữa) đều giữ bất
biến, không dòng âm, sổ khớp tồn, đi một vòng khi tồn không đổi thì về như cũ. Còn lại chỉ là ca biên hiếm (chuỗi nhiều điều kiện cùng
lúc) và một chỗ N1 chưa trọn (đua ghi đồng thời, cửa sổ hẹp), liệt kê ở mục 4 để ghi vào D19.

## 2. Bảng từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| 1. C1: phần kẹp theo (ĐMH, khóa), lọc `source_id == po_id` | **Đạt** | `po_price_sync.py:192`. R6 B: HL 200 cái về 50.000, B (0, 0). R5: HL về 40.000, B (0, 0). Mã vòng 7 ra 60.000 ở bước giữa của R6 B và 40.000 (không lên 41.600) ở R5: hai bài mới đỏ |
| 1. C2: đi lại dòng kẹp / dòng hoàn theo id, không xuống dưới 0 | **Đạt** | `po_price_sync.py:198-204`. R3c: về 30.000; R3: về 32.400. Mã vòng 7: R3c ra 50.000, R3 ra điểm đầu 30.000: hai bài mới đỏ |
| 2. Số của ca R3 (30.000 hay 32.400) | **32.400 đúng** | Mục 3 |
| 3. N1: thứ tự khóa trong `_sync_doc` | **Không thêm kẹt khóa mới; chưa trọn ý** | Mục 5: câu tìm khóa dòng tồn trong `_lock_on_hand` (`po_price_sync.py:155-160`) là câu đọc thường, vẫn lập ảnh chụp TRƯỚC khi khóa dòng tồn |
| 4. Hồi quy vòng 2 đến 8 | **Đạt** | Mục 7: 92 bài trong repo đạt; thử tay vòng 7, vòng 8 chạy lại đạt (trừ hai bài vòng 7 gọi hàm đã bỏ `_sum_clamped_by_row`, như vòng 8 đã ghi) |
| 4. Ca thường gặp thêm (T2, T3, T5, T7, T9) | **Đạt** | Mục 6 |
| 4. Ca biên tìm thêm (T4, T6, T8b, T1b) | **Ca biên hiếm**, không chặn | Mục 4, GH3 đến GH5 |
| 5. N2 ghi giới hạn đã biết, có bài ghim | **Đạt** | Docstring mục 7 (`po_price_sync.py:33-36`), D19 *Giới hạn đã biết thứ hai* (`05-man-hinh.md` dòng D19), bài `test_gioi_han_dmh_da_kep_co_hang_moi_vao_roi_di_mot_vong_gia` ghim HL 70.000 rồi 40.000; đạt trên cả mã vòng 7 và mã mới (đúng là ghim, không đổi hành vi) |
| Bất biến vào tồn + vào chi phí = phần chênh | **Đạt** | Mọi bước của T2, T5 kiểm `a + e = (giá hiện tại - 1.000) x số nhập` của từng ĐMH; R4 ba ĐMH về (0) mỗi ĐMH |
| Không dòng âm, sổ khớp tồn | **Đạt** | `_check` sau từng bước ở mọi bài thử tay |

## 3. Ca R3: 32.400 là số đúng, không phải 30.000

Diễn từng bước (T1, mã hiện tại):

| Bước | HL | Tổng A | Tổng B |
|---|---|---|---|
| Bộ dựng chung | 150 cái = 50.000 | (0, 0) | (0, 0) |
| A sửa 0 | 150 cái = 0 | (-50.000, -10.000), kẹp 10.000 | (0, 0) |
| B sửa 1.100 | 150 cái = **4.000** | như trên | (4.000, 0) |
| Hủy phiếu nhập A (hủy luôn phiếu ngầm của A) | 150 cái = 54.000, rồi rút 60 cái theo bình quân: **90 cái = 32.400** | (0, 0) | (4.000, 0) |
| B sửa 0 rồi về 1.100 | 90 cái = 0, rồi **32.400** | (0, 0) | (-28.400, -11.600), rồi (4.000, 0) |

Lý do 32.400 đúng theo yêu cầu nghiệp vụ:

- Lúc B sửa 1.100, cả 40 cái của B còn trong HL (số còn = 40 x min(1, 150 / 100) = 40), nên +4.000 phải vào HL. Hàng cùng mã ngoài ĐMH
  B và phần kẹp của ĐMH A không được đụng (luật C1 vòng 8). HL 4.000 là đúng.
- Hủy phiếu nhập là luật chung của sổ kho, không thuộc D19: phiếu hủy của phiếu nhập rút hàng theo **giá bình quân** lúc hủy
  (`posting_service._build_legs`, dòng `fixed = -amount if qty >= 0 else None`: dòng ra không giữ số tiền gốc). Phiếu ngầm của A bị
  hủy trước (+50.000 vào HL), nên HL 150 cái = 54.000, rút 60 cái = 21.600, còn 90 cái = 32.400.
- Số 30.000 của bản vòng 8 sinh ra từ chính lỗi C1: mã vòng 7 cho lần tăng của B hoàn phần kẹp của A (4.000 vào chi phí thay vì vào HL),
  nên lúc hủy A thì HL chỉ có 50.000 / 150 cái. Sửa C1 xong thì 4.000 của B nằm đúng chỗ (HL) và điểm đầu đổi thành 32.400. Đối chứng
  R3n (không có bước B tăng trước khi hủy) vẫn ra 30.000 và về đúng 30.000.
- Điều cần đạt là *đi một vòng khi tồn không đổi thì về như cũ*: B đi 0 / 1.100 / 500 / 1.100 / 2.000 / 1.100 sau khi hủy, HL luôn về
  32.400.

Ghi thêm (GH5 ở mục 4): nếu B sửa 1.100 SAU khi hủy A thì HL là 34.000 (T1b, T1c), không phải 32.400. Chênh 1.600 = 4.000 x 60 / 150
là phần tăng của B bị phiếu hủy của A mang ra theo bình quân. Đây là hệ quả của luật hủy theo bình quân, không phải lỗi của D19.

## 4. Giới hạn đã biết (đề xuất ghi vào D19)

Phân loại theo luật kết luận vòng 9: mọi ca dưới đều cần ít nhất hai điều kiện hiếm cùng lúc (giảm giá vượt giá trị dòng tồn, hủy phiếu
sau khi đã sửa giá, hai ĐMH cùng bị kẹp, ghi đồng thời cùng giây). Không ca nào phá bất biến *vào tồn + vào chi phí = phần chênh*,
không dòng âm, sổ khớp tồn, và mọi vòng sửa giá khi tồn không đổi đều về như cũ.

- **GH1 (đã có ở D19, mở rộng thêm ca hủy phiếu xuất).** Hàng đi rồi về không về đúng giá ĐMH; ngoài phiếu chuyển đi rồi chuyển về,
  còn ca **hủy phiếu xuất lập trước lần sửa giá** (T6): ĐMH 100 cái giá 1.000; xuất 50; sửa 1.200 (HL 50 cái = 60.000, 10.000 vào chi
  phí vì 50 cái đã đi); hủy phiếu xuất (50 cái quay về theo giá lúc xuất): HL 100 cái = **110.000**, đúng ra 120.000; sửa về 1.000: HL
  90.000, chi phí còn +10.000. Vì sao hiếm: phải có hủy phiếu xuất SAU một lần sửa giá ĐMH, phiếu xuất đó lại lập TRƯỚC lần sửa. Cùng
  gốc với GH1 (không lần theo từng phiếu), làm cùng hướng C.
- **GH2 (đã có ở D19, N2 vòng 8).** ĐMH đã kẹp, dòng tồn có hàng mới vào, rồi chính ĐMH đó lên rồi xuống: R6 A, HL còn 40.000, đúng
  ra 50.000. Có bài ghim.
- **GH3 (mới, cùng gốc GH2).** Hai ĐMH cùng khóa **cùng bị kẹp**, rồi một ĐMH tăng lại: trạng thái giữa phụ thuộc đường đi (T4, T9).
  Bộ dựng chung; A sửa 0 (HL 0, A kẹp 10.000); B sửa 0 (HL 0, B kẹp cả 40.000); A về 1.000 (hoàn 10.000, +50.000): HL **50.000** trong
  lúc B vẫn giá 0. Đi thẳng từ đầu chỉ B sửa 0 thì HL 10.000. B về 1.000 thì HL về đúng 50.000 (hai thứ tự đều về). Gốc: phần kẹp còn
  treo của B nằm cạnh dòng tồn có giá trị (như GH2); C1 vòng 8 chủ ý không cho ĐMH khác hoàn phần kẹp này. Vì sao hiếm: cả hai ĐMH
  đều phải giảm vượt giá trị dòng tồn.
- **GH4 (mới, do cách sửa C2).** Hủy phiếu nhập đã kẹp mà phần kẹp của nó đã được phiếu nhập khác cùng ĐMH hoàn: dòng hoàn mồ côi bị
  bỏ qua, phần tiền đã hoàn nằm lại ở chi phí (T8, T8b). Một ĐMH hai phiếu nhập 60 + 40 cùng HL, tặng 200, xuất 150; sửa 0, sửa 500, hủy
  phiếu 2, sửa 1.000: HL 110 cái = **30.000**, tổng ĐMH (-20.000, +20.000) dù giá đã về 1.000. Hủy phiếu 2 ngay ở giá 1.000 (không sửa
  giá) thì HL 110 cái = 36.666,67. Đi một vòng sau đó vẫn về đúng 30.000 (bài R3c). Vì sao hiếm: cần cùng lúc giảm vượt giá trị dòng tồn,
  tăng lại một phần, hai phiếu nhập cùng ĐMH cùng khóa, rồi hủy phiếu nhập đã kẹp.
- **GH5 (luật hủy theo bình quân).** Hủy phiếu nhập sau khi ĐMH khác cùng dòng tồn đã sửa giá thì phiếu hủy mang theo một phần tiền
  sửa giá đó theo bình quân: R3 ra 32.400, sửa sau khi hủy ra 34.000 (mục 3). Không thuộc D19; ghi để người đọc số không bất ngờ.
- **GH6 (phần N1 chưa trọn, đua ghi đồng thời).** Mục 5. Hai người sửa giá CÙNG một ĐMH có hai phiếu nhập cùng dòng tồn, hoặc một
  phiếu nhập theo ĐMH được xác nhận vào cùng dòng tồn, đúng lúc phiếu ngầm đang chờ khóa dòng tồn: phiếu ngầm có thể đọc phần kẹp còn
  treo hay tổng số nhập cũ (hoàn hai lần, bỏ sót, hay chia sai tỷ lệ số còn). Bất biến và không âm vẫn giữ vì giá trị dòng tồn đọc có
  khóa và phần chi phí luôn là phần còn lại. Ở SQLite không tái hiện được.

## 5. N1: thứ tự khóa và kẹt khóa

- **Không có kẹt khóa mới.** `_sync_doc` khóa phiếu nhập (ghi), dòng phiếu nhập (chia sẻ), rồi dòng tồn theo `BalanceKey.order`
  (`po_price_sync.py:332-344`). Hàm xác nhận phiếu (`posting_service._post_once`, dòng 593-609) giành và khóa CHÍNH phiếu của nó, dòng
  của nó, dòng sổ gốc (phiếu hủy, khóa chia sẻ), rồi dòng tồn theo cùng thứ tự. Chỉ hai đường cùng chạm dòng phiếu nhập: hủy phiếu
  nhập (`_cancel_once` khóa phiếu nhập trước, rồi `_original_rows` khóa chia sẻ dòng phiếu nhập) và chính lúc xác nhận phiếu nhập
  (khóa ghi, nhưng phiếu ngầm chỉ chạy với phiếu đã xác nhận). Cả hai đều giành khóa phiếu nhập trước nên nối tiếp với `_sync_doc` ở
  khóa đầu tiên; khóa chia sẻ dòng phiếu nhập hợp với khóa chia sẻ của `_original_rows`. Không tìm thấy chỗ nào ghi lên dòng phiếu
  nhập đã xác nhận (`po_receipt_sync.fill_po_prices` và `fill_receipt_prices` chỉ chạy lúc xác nhận).
- **Còn một câu đọc thường đứng trước khóa dòng tồn.** `_lock_on_hand` tìm id các dòng tồn bằng câu đọc thường
  (`po_price_sync.py:155-160`), rồi mới khóa từng dòng (dòng 166). Ở MySQL mức REPEATABLE READ, ảnh chụp đọc lập ở câu đọc thường đầu
  tiên của giao dịch; hai câu khóa phiếu và dòng phiếu trước đó là câu đọc có khóa nên không lập ảnh chụp, vậy câu tìm id này lập ảnh
  chụp. Nếu giao dịch khác đang giữ khóa dòng tồn, phiếu ngầm chờ ở dòng 166, giao dịch kia commit, phiếu ngầm lấy được khóa và đọc dòng
  tồn mới (câu có khóa), nhưng mọi câu đọc thường sau đó (`PODelivery`, `po_line_costs`, `value_adjustments`, `_sum_clamped_by_key`,
  `_sum_receipt_qty_by_key`) vẫn theo ảnh chụp lập trước lúc kia commit. Đúng kịch bản N1 vòng 8 muốn chặn; chú thích dòng 335-337 nói
  ảnh chụp lập sau khóa là chưa đúng.
- **Ảnh hưởng nay hẹp hơn vòng 8:** sau C1 phần kẹp chỉ đọc của chính ĐMH, nên hai ĐMH khác nhau sửa giá cùng lúc không còn đọc phần
  kẹp của nhau. Còn hai ca ở GH6. Không phải ca thường gặp nên không chặn.
- **Gợi ý sửa (rẻ):** chạy giao dịch của một phiếu ngầm ở mức READ COMMITTED (đặt ngay sau `db.commit()` ở đầu vòng, trước câu khóa
  phiếu nhập, ví dụ `db.connection(execution_options={"isolation_level": "READ COMMITTED"})`), khi đó mỗi câu đọc thường sau lúc có khóa
  đều thấy dữ liệu đã commit mới nhất; hoặc tìm id dòng tồn bằng câu có khóa. Sửa luôn chú thích dòng 335-337.
- **Ghi chú có từ trước (không do commit này):** dòng chi phí của phiếu ngầm nằm ở khóa của dòng nhập; khi dòng tồn đó đã hết hàng
  (`qty = 0`) thì `_lock_on_hand` không khóa nó, `post_stock_doc` của phiếu ngầm khóa nó sau các dòng đã giữ, lệch `BalanceKey.order`.
  Kẹt khóa nếu có thì MySQL cắt một bên, phiếu ngầm thử lại (`ConcurrentWrite`). Không chặn.

## 6. Ca thường gặp thử thêm (đạt)

| Ca | Kết quả |
|---|---|
| T2: một ĐMH, một phiếu 100 cái; 1.200, xuất 30, 800, xuất 20, 0, 1.500, xuất 10, 1.000, 0, 1.000 | Mọi bước không âm, sổ khớp, tổng ĐMH đúng bất biến; vòng 0 / 1.000 cuối khi tồn không đổi về đúng HL 40 cái = 40.000 |
| T3: một ĐMH + tặng cùng khóa, 500 / 0 / 500 / 1.000 / 0 / 1.000 (có kẹp ở nấc 0) | Cùng giá thì cùng HL (500: 0; 1.000: 50.000), tổng (0, 0) khi về 1.000 |
| T5: hai ĐMH, xuất xen giữa, mười bước, cuối cả hai về 1.000 | Không âm, sổ khớp, mỗi ĐMH `a + e = 0` khi về giá gốc (A (1.200, -1.200), B (4.000, -4.000): phần đi theo hàng đã xuất) |
| T7: một ĐMH kẹp, hủy phiếu nhập, nhập lại cùng lần giao, đi vòng 1.000 / 0 | Về đúng 11.538,46 |
| T9: hai ĐMH, mỗi ĐMH đi trọn vòng riêng, xen kẽ (A 0 / 1.000, B 0 / 1.000, A 1.500 / 1.000, B 2.000 / 1.000) | Mỗi bước về 50.000, tổng hai ĐMH (0, 0) |
| R1, R2 (hai thứ tự), R3, R3n, R3c, R4, R4b, R5, R6 B của vòng 8 | Đạt; R2 nay tổng riêng từng ĐMH đều (0, 0) (G1 vòng 8 hết) |

## 7. Kết quả chạy kiểm

- Lệnh được giao, từng tệp riêng, không `-n`: `test_gia_kho_theo_dmh_vong8_cr810` **5 đạt**, `test_gia_kho_theo_dmh_cr810` **9 đạt**,
  vòng 2 **13 đạt**, vòng 3 **14 đạt**, vòng 4 **5 đạt**, vòng 5 **10 đạt**, vòng 6 **8 đạt**, `test_sua_gia_dmh_sau_duyet_cr794`
  **28 đạt**; 0 hỏng.
- Bài vòng 8 chạy trên mã vòng 7 (`test_v8_on_v7.py`): 4 hỏng (C1 R6 B, C1 R5, C2 R3c, C2 R3), 1 đạt (bài ghim N2, đúng vì N2 không
  sửa): bài mới khẳng định thật.
- Thử tay: `test_probe_rv9.py` **14 đạt**; `test_probe_rv8.py` + `test_probe_rv8b.py` (bỏ các bài vá thử cũ và bài chạy mã cũ) **12
  đạt**; `test_probe_rv7.py` **16 đạt**, 2 hỏng vì gọi hàm đã bỏ `_sum_clamped_by_row` (không phải lỗi mã).
- `python backend/scripts/kiem_tai_lieu.py`: 0 lỗi mới.
- Không chạy migration, không ghi DB thật, không sửa mã, không commit.
