# Rà mã độc lập vòng 7: D19 hướng B, nhiều dòng nhập cùng dòng tồn (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập (chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `b9d8746a7` trên `erp-v2` (lượt sửa sau bản rà vòng 6: C1, N1, N2, N3, G1). Merge sau nó (`6e98fd9b0`) không đổi
`po_price_sync.py`, `posting_service.py` hay bài `test_gia_kho_theo_dmh*`. Chạy trong container `api` đang dựng (SQLite trong bộ
nhớ của bài kiểm, không đụng DB thật); tệp trong container trùng md5 với cây làm việc. Bài thử tay ở
`D:\tmp\rv7_810\test_probe_rv7.py` (ngoài repo, không commit), chép vào `/tmp/rv7` của container cùng `conftest.py`,
`kho_factory.py`, `nhan_hang_factory.py`. Bản vòng 6: [ra-ma-d18-d19-vong6.md](ra-ma-d18-d19-vong6.md).

Mọi ví dụ dưới dùng mã chai, thương hiệu IDA, kho HL (BS là kho thứ hai), giá ĐMH ban đầu 1.000. Cặp *tổng* là (cộng dồn vào tồn,
cộng dồn vào chi phí) của mọi phiếu ngầm theo ĐMH.

## 1. Kết luận

**TRẢ VỀ** vì C1 (hai ĐMH khác nhau cùng vào một dòng tồn: tổng phần còn tồn vẫn vượt hàng đang có, đúng lỗi vòng 6 nhưng qua hai
đơn) và C2 (phần kẹp hoàn theo từng dòng nhập: nhiều dòng nhập cùng khóa thì sửa giá quay về giá cũ mà dòng tồn không về giá trị cũ).

## 2. Bảng từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 vòng 6: nhiều lần giao cùng kho, một ĐMH | **Đạt** | Q1 (60 + 30 + 10, xuất 70, sửa 1.100 / 1.250 / 1.000): HL 30 cái = 33.000 / 37.500 / 30.000, tổng về (0, 0). Tổng `kept` của các dòng = min(tổng số nhập, tồn) nên không vượt tồn |
| Một phiếu hai dòng | **Đạt** | Bài vòng 6 biến thể `mot-phieu-hai-dong`; Q9 (một phiếu 7 + 4, phiếu khác 2): mọi bước không âm, sổ khớp |
| Một lần vào HL, một lần vào BS (khác khóa) | **Đạt** | Q2: giao 60 HL, 40 BS, chuyển 20 HL sang BS, xuất 10 ở BS, sửa 1.100: HL 40 cái = 44.000, BS 50 cái = 54.000, tổng (8.000, 2.000). Phần 20 cái đã chuyển đi vào chi phí đúng luật |
| Phiếu nhập đã hủy trong các lần giao | **Đạt** | Q3: giao 60 + 40, hủy phiếu 40, xuất 30, sửa 1.100: HL 30 cái = 33.000, tổng (3.000, 3.000). `_sum_receipt_qty_by_key` bỏ phiếu đã hủy (`status` đổi thành đã hủy ở `posting_service.py:723`) |
| Phiếu nhập giá tay cùng dòng tồn | **Đạt theo định nghĩa** (G2) | Q4: ĐMH 60 + phiếu nhập thường 40 giá 1.000, xuất 50, sửa 1.100: tổng (5.000, 1.000), HL 55.000. Phiếu giá tay không tính vào tổng số nhập nên ĐMH nhận cả 50 cái còn lại |
| Hai ĐMH khác nhau cùng mã cùng kho | **Không đạt** | C1 dưới |
| Hàng xuất xen giữa nhiều lần sửa giá | **Đạt** | Q6: giao 60 + 40; sửa 1.100 (HL 110.000); xuất 50; sửa 1.200 (HL 60.000 = 50 × 1.200); xuất 25; sửa 1.000 (HL 25.000). Tổng (10.000, -10.000), cộng lại 0 đúng phần chênh cuối cùng |
| Kẹp rồi hoàn, nhiều dòng nhập cùng khóa | **Không đạt** | C2 dưới. Ca Q7 (1.000 -> 0 -> 500 -> 0 -> 1.000) về đúng 50.000 chỉ vì phần chia mỗi dòng đủ hoàn phần kẹp của chính nó |
| Không dòng âm | **Đạt** | Mọi bài thử (Q1 đến Q10, cả giá lẻ) khẳng định giá trị HL, BS không âm sau từng bước và `assert_balance_matches_ledger` |
| Bất biến vào tồn + vào chi phí = phần chênh | **Đạt** từng dòng nhập | `expense = delta - written` (`po_price_sync.py:287`). Q8, Q9: tổng hai phần luôn bằng (giá - giá lúc nhập) × số nhập |
| Làm tròn | **Đạt**, lệch xu (G3) | Q8: ba lần giao 1 cái, giá 1.000,37, xuất 1; qua 1.001,38 / 1.333,33 / 0 / 1.000,37 thì HL 2 cái = 2.000,71 thay vì 2.000,74 |
| G1 khóa theo kho phiếu nhập | **Đạt** | Mục 5 |
| N1 giới hạn đã biết | **Đạt** | Docstring mục 6 (`po_price_sync.py:26-29`), D19 ở `05-man-hinh.md`, bài ghim số HL 48.000 (`test_gia_kho_theo_dmh_vong6_cr810.py:101`) |
| N2 câu chữ cũ | **Đạt phần lớn** | Còn một chỗ, G4 |
| N3 bài chữ ghi chú cũ | **Đạt** | Mục 6 |
| Bài C1 vòng 6 không xanh giả | **Đạt** | Mục 6 |

## 3. Lỗi chặn

### C1. Hai ĐMH khác nhau cùng vào một dòng tồn: tổng phần còn tồn vượt hàng đang có

- Chỗ: `backend/app/modules/stock/po_price_sync.py:203` (`_sum_receipt_qty_by_key` lọc `source_line_id.in_(delivery_ids)`, chỉ lần
  giao của ĐMH đang sửa), dùng ở `_sync_doc` dòng 334 và `_split` dòng 255-256.
- Lỗi: tổng số nhập chỉ cộng các dòng nhập của chính ĐMH đang sửa. Dòng tồn có hàng của ĐMH khác thì mỗi ĐMH coi trọn hàng còn lại
  là của mình, đúng kiểu lỗi C1 vòng 6 nhưng giữa hai đơn. Luật chủ dự án chốt: *nhiều dòng nhập vào cùng một dòng tồn thì tổng phần
  còn tồn không được vượt số hàng đang có ở dòng đó*.
- Tái hiện (Q5): ĐMH A 60 cái, ĐMH B 40 cái cùng mã, cùng nhận vào HL (100 cái, 100.000); xuất 50 (HL 50 cái, 50.000); sửa A lên
  1.100, rồi sửa B lên 1.100.
  - Mã ra: A vào tồn 5.000, chi phí 1.000 (giữ 50 cái); B vào tồn 4.000, chi phí 0 (giữ 40 cái). Tổng hàng được coi là còn: 90 cái,
    trong khi HL chỉ có 50. HL 50 cái = **59.000** (1.180 / cái, giá ĐMH cả hai là 1.100). Xuất nốt 50 cái thì 59.000 vào giá vốn.
  - Đúng luật: tổng phần còn tồn không quá 50 cái; chia theo số nhập thì A giữ 30, B giữ 20: vào tồn 5.000, vào chi phí 5.000,
    HL **55.000**.
  - Thử cách sửa (Q5f, thay tạm hàm bằng bản cộng số nhập của mọi ĐMH vào cùng khóa): A (3.000, 3.000), B (2.000, 2.000), HL 55.000.
- Ca thường gặp: cùng một bao bì mua nhiều đơn liên tiếp về một kho, sau đó sửa giá cả hai đơn.
- Gợi ý sửa: tổng số nhập theo khóa dòng tồn cộng mọi dòng nhập có giá theo ĐMH (mọi ĐMH, `source_line_id` khác rỗng, phiếu đã xác
  nhận, chưa hủy, `po_sync_mode` trong `_PRICED_MODES`) cùng công ty, kho, mã, thương hiệu, tình trạng, lô; lọc theo khóa của các
  dòng nhập đang xét thay vì theo lần giao của ĐMH. Dòng nhập không theo ĐMH vẫn không tính (giữ như Q4). Thêm bài theo số ở trên.
  Sửa luôn câu ở docstring đầu tệp, D19 và `api.md` (hiện ghi *của mọi dòng nhập theo ĐMH đó*).

### C2. Phần kẹp chỉ hoàn bởi chính dòng nhập đã bị kẹp: sửa về giá cũ mà dòng tồn không về giá trị cũ

- Chỗ: `po_price_sync.py:170-190` (`_sum_clamped_by_row` gom phần kẹp theo `ref_line_id` rồi mới theo khóa) và `_split` dòng
  274-280 (`back = min(share, clamped[...])` chỉ xét phần kẹp của dòng nhập đang chia).
- Lỗi: khi giảm giá, các dòng nhập cùng khóa chia lần lượt; dòng xử lý sau gặp giá trị dòng tồn đã bị dòng trước trừ gần hết nên
  gánh gần trọn phần kẹp. Khi tăng lại, dòng xử lý trước không có phần kẹp riêng nên đưa trọn phần chia vào giá trị dòng tồn, còn dòng
  sau chỉ hoàn được tới phần chia của nó; phần kẹp còn lại treo mãi. Luật: *lần tăng sau hoàn phần kẹp còn treo trước* và phần kẹp
  *ghi ở khóa dòng đó*: phần kẹp là của dòng tồn, nên dòng nhập nào tăng vào dòng tồn đó cũng phải hoàn nó trước.
- Tái hiện (Q10, hai phiếu nhập hay một phiếu hai dòng ra cùng số): giao 60 + 40 vào HL, nhập tặng 100 cái giá 0 cùng HL, xuất 100
  (HL 100 cái, 50.000). Sửa 2.000 (HL 150.000), sửa 0 (HL 0; dòng 60 vào tồn -120.000, dòng 40 bị kẹp 50.000), sửa về 1.000:
  - Mã ra: dòng 60 đưa trọn +60.000 vào HL; dòng 40 chia +40.000 chỉ hoàn được 40.000 của phần kẹp, còn treo 10.000. HL 100 cái =
    **60.000**, tổng (10.000, -10.000): cùng giá 1.000 như lúc đầu mà HL dư 10.000, chi phí bớt 10.000.
  - Đúng luật: hoàn trọn 50.000 phần kẹp của dòng tồn trước, phần còn lại 50.000 vào HL: HL **50.000**, tổng (0, 0).
  - Q9 (một phiếu 7 + 4, phiếu khác 2, tặng 5 giá 0, xuất 6; giá 0 / 333,33 / 1.999,99 / 0 / 1.000): về 1.000 thì HL 12 cái =
    **10.153,85** thay vì 8.666,67 lúc đầu, tổng (1.487,18, -1.487,18).
- Thử cách sửa (Q10f): phần kẹp còn treo tính **theo khóa dòng tồn, cộng mọi dòng kẹp và dòng hoàn của mọi dòng nhập của ĐMH** (lấy
  phần âm của tổng ròng), dùng chung cho các dòng nhập vào khóa đó: cả hai biến thể về HL 50.000, tổng (0, 0), không âm, sổ khớp.
  Chú ý: cộng phần âm theo từng dòng rồi mới gộp (như hàm hiện tại rồi gộp) là sai, hoàn hai lần (bản thử đầu ra HL 10.000).
- Lỗi có từ vòng 5 (kẹp theo dòng nhập), không do commit này sinh ra; nhưng nay nhiều dòng nhập cùng khóa là ca chính thức (C1 vòng 6)
  và đây là ca *kẹp rồi hoàn khi có nhiều dòng nhập cùng khóa* phải đúng. Sửa C1 ở trên (gộp mọi ĐMH) thì nên quyết luôn phần kẹp gộp
  theo ĐMH hay theo cả khóa.

## 4. Nên sửa

Không có mục mức N mới.

## 5. Gợi ý

- **G1. Khóa theo kho phiếu nhập: đạt, không kẹt thêm.** `_lock_on_hand` (`po_price_sync.py:137-167`) nay lọc
  `warehouse_id == doc.warehouse_id` (gọi ở dòng 332). Thứ tự vẫn là khóa phiếu nhập rồi các dòng tồn theo `BalanceKey.order`, đúng thứ
  tự của `posting_service._lock_balances` (dòng 213-229); tập khóa là tập con của tập cũ theo cùng thứ tự nên không sinh cặp khóa
  chéo mới. Phiếu ngầm chỉ có dòng ở kho phiếu nhập (dòng tồn của chính lần nhập, dòng kẹp, dòng chi phí) nên lúc xác nhận không
  khóa thêm kho khác. Còn lại như cũ: khóa của dòng chi phí khi dòng tồn đó đã về 0 cái không được khóa trước (bộ lọc `qty > 0`), hàm
  xác nhận khóa nó sau; nếu kẹt thì là `ConcurrentWrite` hoặc lỗi máy, đều đã nuốt và ghi nhật ký ĐMH, không chặn Thu mua.
- **G2. Hàng khác cùng dòng tồn vẫn nhận phần chênh** (đã ghi ở vòng 6 G2, nay thêm ca phiếu nhập giá tay Q4): đúng định nghĩa
  *dòng tồn mà chính dòng nhập đã vào*, ghi lại cho chủ dự án. Cùng gốc này làm ca kẹp đi đường khác nhau ra số khác nhau
  (Q7: đi thẳng 1.000 -> 500 thì HL 0; đi 1.000 -> 0 -> 500 thì HL 20.000).
- **G3. Làm tròn theo từng dòng nhập, lệch vài xu.** `_split` làm tròn phần vào tồn của từng dòng nhập riêng
  (`po_price_sync.py:257`). Q8: ba dòng 1 cái, sau một vòng giá quay về 1.000,37 thì HL 2.000,71 thay vì 2.000,74 (lệch 0,03, nằm ở
  chi phí). Bất biến từng dòng vẫn đúng. Muốn hết lệch thì chia phần còn tồn theo khóa rồi phân phần dư cho dòng cuối.
- **G4. N2 còn sót một câu.** `test/backend/test_gia_kho_theo_dmh_vong3_cr810.py:7` docstring đầu tệp còn ghi *một kho không ghi được
  thì các kho khác vẫn ghi* (dòng 180 đã giải thích nay mỗi phiếu nhập chỉ một kho). Docstring `_sync_doc` (dòng 307) và
  `sync_po_prices` (dòng 393) nói *mỗi kho một phiếu* / *bỏ kho đó* đúng với vòng `skip` đang giữ, chấp nhận được.
- **G5. Bài N3 dùng hằng của mã, không dùng chữ thật.** `test_gia_kho_theo_dmh_vong6_cr810.py:93` gán ghi chú bằng
  `_CLAMP_NOTE_BEFORE_1512`; ai đó sửa chữ của hằng thì bài vẫn xanh mà dữ liệu cũ (chữ *Phần giảm vượt giá trị dòng tồn: vào chi
  phí*) không còn được đọc. Nên gán chữ viết thẳng trong bài.
- **G6. N1 trong D19 chỉ nêu ca nhẹ.** Ca nặng hơn ở vòng 6 (P2b: sửa 2.000 rồi về 0 rồi về 1.000, HL 60 cái còn **0 đồng**) chưa
  ghi; nên thêm một câu để chủ dự án biết mức xấu nhất.
- **G7. Đọc tổng số nhập không khóa.** `_sum_receipt_qty_by_key` đọc bằng ảnh chụp lập trước lúc khóa dòng tồn; một phiếu nhập cùng
  khóa xác nhận đúng giữa hai lúc đó thì lần này tồn đã có hàng mới mà tổng số nhập chưa có. Cửa sổ rất hẹp; ghi lại, chưa cần sửa.

## 6. Bài kiểm có khẳng định thật

- **C1 vòng 6** (`test_hai_lan_nhan_cung_dong_ton_chia_nhau_hang_con_lai`, dòng 59): M1 thay `_sum_receipt_qty_by_key` bằng hàm trả
  rỗng (đúng cách tính cũ): HL 59.000, tổng (9.000, 1.000); bài khẳng định 55.000 và (5.000, 5.000) nên đỏ trên mã cũ. Đạt.
- **N3** (`test_dong_kep_ghi_chu_cu_truoc_1512_van_duoc_hoan`, dòng 79): M2 cho bộ lọc kẹp không nhận chữ cũ: HL 60.000, tổng
  (37.500, -37.500); bài khẳng định 22.500 và (0, 0) nên đỏ. `.one()` cũng bảo đảm có đúng một dòng kẹp. Đạt (xem G5).
- **N1** (`test_gioi_han_hang_chuyen_di_roi_chuyen_ve_khong_ve_dung_gia`, dòng 101): ghim số 48.000 và (-12.000, 12.000), số khớp tay.
- Chưa có bài cho C1, C2 ở trên.

## 7. Kết quả chạy kiểm

- Lệnh được giao (vòng 2 đến 6): **46 đạt, 0 hỏng** (39 giây).
- Các tệp liên quan khác, chạy tuần tự (`test_gia_kho_theo_dmh_cr810`, `test_sua_gia_dmh_sau_duyet_cr794`,
  `test_sua_gia_sau_duyet_dmh`, `test_noi_goi_dong_bo_so_kho_cr810`): **61 đạt, 0 hỏng** (63 giây). Ba tệp `test_dong_bo_*_cr810` và
  `test_nhan_hang_sua_sau_ra_cr810` chưa chạy lại được: container `api` chạm trần 2 GiB bộ nhớ, lượt `-n 3` treo hơn 20 phút nên đã
  dừng; commit không đụng mã đồng bộ số lượng.
- Thử tay `D:\tmp\rv7_810\test_probe_rv7.py`, 18 bài (khẳng định không âm và sổ khớp sau từng bước, in số để đối chiếu): Q1 đến Q10, Q7d,
  Q5b, hai biến thể Q10, thử cách sửa Q5f, Q10f, thử bài đỏ trên mã cũ M1, M2. Số đã ghi ở các mục trên.
- Không chạy migration, không ghi DB thật, không sửa mã, không commit.
