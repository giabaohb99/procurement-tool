# Rà mã độc lập vòng 4: D18, D19 sửa theo bản rà vòng 3 (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `70c8dca1c` (cha trực tiếp `28e702ee7`, là merge `origin/erp-v2` lên trên `54f90358f` đã rà vòng 3). Bản rà dựng
riêng bằng `git archive 70c8dca1c` và `git archive 70c8dca1c^` ra `D:\tmp\rv4_810` (`src`, `parent`, `parent_new` = mã cha + bài
kiểm mới, `manual` = bài thử tay), chạy trong container riêng dựng từ `procurement-tool-api:latest` (`docker run --rm`, SQLite trong
bộ nhớ). Một lượt đọc DB local (chỉ `SELECT`, rollback). Bản vòng 3: [ra-ma-d18-d19-vong3.md](ra-ma-d18-d19-vong3.md).

## 1. Kết luận

**TRẢ LẠI**, vì một lỗi chặn (C5, mục 3): bản sửa N6 làm hỏng ca thường gặp hơn ca nó sửa. Khi giữa hai lần sửa giá có hàng ra khỏi
dòng tồn (xuất, chuyển kho, trả nhà cung cấp), lần sửa sau trừ **toàn bộ** phần các phiếu ngầm trước đã ghi vào dòng đó, dù phần lớn
đã đi theo hàng ra. Ví dụ: 60 cái giá 1.000, sửa 1.200, xuất 50, sửa lại 1.000: 10 cái còn lại thành **0 đồng** (đúng 10.000), chi phí
không bù -10.000. Mã cha (`28e702ee7`, thuật toán vòng 3) cho đúng ở cả ba ca thử. Bất biến *vào tồn + vào chi phí = phần chênh*,
không dòng âm, sổ khớp dòng tồn vẫn giữ; lỗi là chia sai giữa tồn và chi phí, sai đơn giá còn lại.

C4 (thương hiệu) đóng ở mọi lối nhập đang có mã; N7, N8, N10, N11 đạt. Gộp tồn Thu mua chưa lập trình (tệp 04 ghi *chưa lập trình*),
nên luật chưa áp được ở lối đó.

## 2. Bảng từng mục vòng 3

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C4 thương hiệu mọi lối nhập | **Đạt** (một lỗi nhỏ kèm: N13) | `stock/receipt_brand.py:21-27` một hàm; gọi ở `po_receipt_sync.py:408-413` (nhận theo ĐMH, phiếu mã 3 tăng và giảm), `receiving_service.py:538` (màn thủ kho, qua `_brand_for`), `doc_service.py:143-150` (phiếu nhập lập tay bỏ trống), `opening_import.py:157-161` (nạp tồn ban đầu). Bài `test_ton_ban_dau_roi_nhan_theo_dmh_cung_ma_cung_kho_mot_dong_ton`: một dòng DEGO 16 cái. Thử tay: phiếu tay chọn ABA giữ ABA; chuyển kho giữ DEGO của dòng nguồn, kể cả khi bỏ trống thương hiệu đích; phiếu hủy chép nguyên thương hiệu dòng gốc (`posting_service._COPY_LINE_FIELDS`), không đi qua hàm mới. DB local: DEGO có (id 10), 6.823 / 6.823 mã chưa có thương hiệu, 19 dòng tồn DEGO, 3 dòng trống, 0 cặp kho + mã đang tách |
| N6 sửa giá A → B → A | **Đạt ca tồn không đổi, hỏng ca tồn đổi**: lỗi chặn C5 | Mục 3 |
| N7 thứ tự khóa | **Đạt** | `po_price_sync.py:129-147` xếp theo `BalanceKey(...).order()`, trùng `posting_service._lock_balances` (dòng 210, `sorted(set(keys), key=BalanceKey.order)`); khóa phiếu nhập trước, rồi dòng tồn, như đường hủy phiếu nhập. Kẹt khóa (`is_lock_error`, 1213 / 1205) thành `ConcurrentWrite`, `sync_po_prices` thử lại `RETRIES` lần rồi ghi nhật ký. Thử tay giả lỗi 1213 ở câu khóa dòng tồn: `_lock_on_hand` ném `ConcurrentWrite`; `sync_po_prices` trả 0, một dòng `stock_sync_failed` *đang có người ghi kho cùng lúc*; `POST .../reprice` và `POST .../adjust-prices` trả **200** kèm câu *Chưa cập nhật được giá trị kho, xem Lịch sử của đơn.*; bỏ giả lỗi thì lần sau ghi đủ. Kẹt khóa thật không thử được trên SQLite |
| N8 giá mua gần nhất, đơn không công ty | **Đạt** | `po_receipt_sync.py:180-200`: kho của công ty gồm kho con lấy công ty của kho vật lý cha (`coalesce(nullif(company_id, 0), cha.company_id)`), xét cả kho ghi riêng ở lần giao (`exists` trên `PODelivery`). Bài `test_gia_mua_gan_nhat_don_khong_cong_ty_xet_kho_o_lan_giao_va_kho_vat_ly_cha` (đỏ trên mã cha: `{}`) |
| N9, N12 | Ghi lại, không sửa (A1), đúng như phase-01 | |
| N10 `PATCH` | **Đạt** | `api.md` mục D19 |
| N11 tên kho trong câu báo | **Đạt** | `warehouse_rules.site_names` (bỏ kho vật lý hệ thống, chỉ cha cấp kho vật lý), `warehouse_labels`, `warehouse_label`; dùng ở `rules.py:131/133/159/176`, `receiving_service.py:397`, `posting_service.py:458/709`, `po_price_sync._warehouse_label`, màn danh sách (`doc_service._site_names` gọi lại `site_names`). Dạng đúng *Kho vật lý › Kho con*; kho con của *Đang vận chuyển* giữ tên; cha là kho tổng không ghép nữa. Bài `test_mot_ham_ten_kho_cho_cau_bao` so chuỗi *Kho NM › Dùng được* trong câu chốt sổ |

## 3. Lỗi chặn

### C5. N6: phần các phiếu ngầm đã ghi bị coi là vẫn nằm nguyên trong dòng tồn, nên lần sửa sau rút giá trị của hàng còn lại

- Chỗ: `backend/app/modules/stock/po_price_sync.py:220-226` (`share = want - written[_row_key(row)]`, kẹp ở giá trị dòng), cùng
  `_written_by_row` dòng 150-172 (cộng mọi `amount` phiếu ngầm theo khóa dòng tồn, không trừ phần đã ra theo hàng) và `base` dòng
  281-282. Docstring đầu tệp (dòng 17) và phase-01 ghi giới hạn *hàng chuyển, xuất giữa hai lần sửa giá thì phần đã ghi đi theo hàng,
  lần sau chỉ sửa phần còn lại*, nhưng mã làm ngược lại: trừ cả phần đã đi khỏi phần còn lại.
- Kịch bản (bài thử tay `D:\tmp\rv4_810\manual\test_ra_tay_vong4.py`, mã mới / mã cha):

| Ca | Mã `70c8dca1c` | Mã cha | Đúng |
|---|---|---|---|
| 60 cái giá 1.000 ở HL; sửa 1.200; xuất 50; sửa 1.000 | HL 10 cái = **0**; vào tồn 0, chi phí 0 | HL 10.000; chi phí -10.000 | HL 10.000; chi phí -10.000 |
| Như trên, sửa 1.100 thay 1.000 | HL 10 cái = **1.000** (100 đồng / cái khi giá là 1.100); chi phí **+5.000** | HL 11.000; chi phí -5.000 | HL 11.000; chi phí -5.000 |
| Sửa 1.200; chuyển 20 HL → BS; sửa 1.000 | HL 40 cái = **36.000**, BS 20 cái = **24.000** | 40.000 / 20.000 | 40.000 / 20.000 |
| Sửa 1.200; xuất hết 60; nhập lại 60 cái giá 1.000 (phiếu khác) cùng dòng HL; sửa 1.000 | HL **48.000** | HL **48.000** (giới hạn cũ *không lần theo phiếu*) | HL 60.000; chi phí -12.000 |

  Chuỗi dài 13 bước (tặng giá 0 + tồn đầu ABA ở BS, chuyển, xuất, trả nhà cung cấp, sửa về 0, hủy phiếu xuất, hủy phiếu chuyển, HL
  hết hàng rồi nhập lại): bất biến đúng mọi bước, không dòng âm, sổ khớp. Cuối chuỗi giá về 1.000: dòng ABA về đúng 5.000 (mã cha
  24.157, tức N6 có cải thiện ca tồn không đổi), nhưng dòng hàng tặng 100 cái giá 0 vẫn mang 19.706 và HL 70 cái chỉ 60.888.
- Vì sao chặn: ca *sửa giá sau khi đã xuất một phần* là ca thường ngày (Thu mua sửa giá ĐMH khi hàng đã dùng dần), thường hơn ca N6
  (sửa nhầm rồi sửa lại khi tồn đứng yên). Giá trị tồn còn lại về 0 hoặc sai dấu so với hướng sửa; chi phí của hàng đã xuất không
  được bù. Trái luật chủ dự án *giá về như cũ thì mọi dòng tồn và chi phí về như cũ*, và đi lùi so với mã đã nhận ở vòng 3.
- Bài kiểm của bên làm không bắt được: hai bài N6 trong `test_gia_kho_theo_dmh_vong4_cr810.py` đều xuất hàng TRƯỚC lần sửa đầu, tồn
  không đổi suốt chuỗi.
- Gợi ý (chủ dự án chọn):
  1. Giữ cách cộng dồn, nhưng thay `written` bằng **phần đã ghi còn nằm trong dòng**: dựng lại từ sổ kho của dòng đó, mỗi lần hàng
     ra sau phiếu ngầm thì phần đó giảm theo tỷ lệ (bình quân gia quyền: còn lại × số sau / số trước); phần đi theo phiếu chuyển cộng
     sang khóa dòng nhận. Phần đã ra theo hàng tự thành *đã vào chi phí* (vì `delta = cộng dồn − đã ghi` đã tính nó). Đúng cả bốn ca
     trên; tốn một lượt đọc sổ theo khóa dòng.
  2. Trở lại thuật toán vòng 3 (chia phần chênh của lần này) và chỉ vá ca N6: ghi lại phần bị kẹp ở từng dòng (phần vượt vào chi
     phí), lần tăng sau hoàn phần đó cho đúng dòng trước khi chia. Ít đổi hơn; ca tồn không đổi về gần như cũ.
  3. Trở lại thuật toán vòng 3 và nhận N6 là giới hạn đã biết.
  Cách nào cũng thêm bài kiểm cho ba ca đầu bảng trên (xuất một phần, giảm nhẹ, chuyển kho giữa hai lần sửa), so từng dòng tồn và
  phần chi phí, không chỉ tổng.

## 4. Lỗi nhỏ

- **N13. Danh mục chưa có DEGO thì nhận theo ĐMH vào dòng trống, nạp tồn ban đầu sau đó khai DEGO: cùng mã cùng kho tách hai dòng.**
  `receipt_brand.resolve_receipt_brand` trả `None` khi danh mục thiếu DEGO (dòng 26-27); `opening_import` khai DEGO khi `prepare`.
  Thử tay: nhận 6 cái theo ĐMH ra dòng trống, kế hoạch nạp tồn đòi khai DEGO; từ đó mọi lần nhận vào DEGO. Local có DEGO (id 10);
  không có seed nào tạo thương hiệu DEGO (`seed.py`, `seed_prod.py` chỉ có công ty DEGO), nên dev / prod tùy dữ liệu. Gợi ý: seed
  (hoặc migration dữ liệu) bảo đảm có DEGO, để hàm không bao giờ trả trống; hoặc kiểm trước khi bật sổ kho đầu tiên.
- **N14. Phiếu mã 3 giảm số (`po_receipt_sync._create_auto_doc(decrease=True)`) lấy thương hiệu theo luật mới, không theo dòng đã
  nhập.** Hàng đã nhập vào dòng trống trước bản vá (local còn 3 dòng trống có hàng) thì lần giảm tìm dòng DEGO: *không đủ tồn*, ghi
  lỗi nhóm (không chặn Thu mua). Gợi ý: phiếu giảm lấy thương hiệu của dòng nhập gốc của lần giao khi có.
- **N15. Phiếu điều chỉnh tăng (kiểm kê thừa, điều chỉnh khác) bỏ trống thương hiệu vẫn vào dòng trống.** Không nằm trong danh sách
  lối nhập chủ dự án nêu; ghi lại để chủ dự án quyết có áp luật DEGO không.
- **N16. Còn một câu báo gọi kho con trơn:** `opening_import.py:148` *kho "<tên>" chưa bật sổ kho sản xuất* (nạp tồn từ Excel). Bài
  kiểm câu Giữ hộ / Hủy ở màn nhận hàng (`test_thu_kho_kho_vat_ly_cr810.py:246`) và câu chưa bật sổ / ngưng dùng / Giữ hộ chọn chủ
  hàng chưa so dạng *Kho vật lý › Kho con* (chỉ câu chốt sổ có bài).
- **N17. `doc_service._sync_lines` gọi `resolve_receipt_brand` từng dòng**, mỗi dòng mã chưa có thương hiệu một câu tra DEGO (phiếu
  1.500 dòng là 1.500 câu). `opening_import` đã tra sẵn một lần; nên làm như vậy.
- **N18. Đặt tên.** Hàm mới tên danh từ: `site_names`, `default_brand_id`, `_written_by_row`, `_row_key` (luật dự án: hàm là động từ,
  ví dụ `list_site_names`, `find_default_brand_id`). Theo nếp có sẵn của tệp (`warehouse_labels`, `value_adjustments`), không chặn.
  Chuỗi, docstring tiếng Việt; không emoji, không ký tự góc kép.
- **N8 hệ quả.** Giá mua gần nhất đã xét công ty của kho vật lý cha, nhưng lúc nhận (`po_receipt_sync.py:507`,
  `receiving_service.py:524`) vẫn chỉ lấy `warehouse.company_id` của kho con: đơn không công ty nhận vào kho con không ghi công ty thì
  báo *Đơn chưa có công ty*. Có từ trước, ngoài phạm vi commit.

## 5. Điểm đạt

- Một hàm thương hiệu, bốn chỗ gọi; phiếu tay chọn thương hiệu khác không bị ghi đè; chuyển kho, trả nhà cung cấp, phiếu hủy giữ
  thương hiệu dòng nguồn.
- N6 đúng ở ca nó nhắm (tồn không đổi): ca vòng 3 BS 100 cái giá 100 về đúng 10.000, chi phí về 0; sửa lại cùng giá không lập phiếu.
- Bất biến giữ ở mọi bước mọi ca thử (kể cả C5): tổng vào tồn + vào chi phí = (giá − giá nhập) × số nhập; không dòng âm; sổ khớp.
- Không bao giờ chặn Thu mua: kẹt khóa, lỗi kho đều ra 200 kèm câu báo và dòng nhật ký trên ĐMH.
- Tài liệu (`api.md`, phase-01, tệp 03 mục 4.4) cập nhật cùng commit.

## 6. Kết quả chạy kiểm

- Mã `70c8dca1c`: `test_gia_kho_theo_dmh_vong4_cr810.py` + `test_gia_kho_theo_dmh_vong3_cr810.py`: **19 đạt** (36 giây).
- Bài mới trên mã cha (`70c8dca1c^` + bài của commit): **8 đỏ, 18 xanh** trong ba tệp vòng 4, vòng 3, ô lọc. Đỏ đúng chỗ: hai bài N6
  (BS 50.000 thay 10.000; chi phí -40.000 thay 0), N7 (thứ tự kho `[2, 1]`), N8 (`{}`), N11 (chưa có `site_names`), hai bài C4 (thương
  hiệu trống; tồn ban đầu và ĐMH tách hai dòng), tên ô lọc. Bài kiểm mới kiểm thật.
- Mã `70c8dca1c`, 67 tệp liên quan (mọi tệp `*cr810*`, `test_kho_*`, sửa giá ĐMH cr794 và bản cũ, lịch sử mua cr790, lùi trạng
  thái cr803, trợ lý ghi lần nhận cr740, sắp xếp cột cr744, phạm vi tài chính kho, cr358, cr312, mọi tệp cr818), `-n 3
  --timeout=120`: **1.089 đạt, 1 hỏng, 61 lỗi dựng** (30 phút). Hỏng: `test_kho_phieu_nhap.py::test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap`,
  lỗi đã biết của cụm (b) (C3), không tính. 61 lỗi dựng đều ở `test_thoi_luong_xem_cong_thuc_cr818.py` và
  `test_thoi_luong_xem_ke_pha_cr818.py`: hai tệp này nối MySQL thật (`db`), container riêng của lượt rà không có mạng tới `db`;
  ngoài phạm vi (lọt vào danh sách vì khớp chữ cr818), không liên quan commit.
- Bài thử tay `D:\tmp\rv4_810\manual\test_ra_tay_vong4.py` (ngoài repo, không commit), mã mới: 12 bài, **4 đỏ** đều là C5 (xuất một
  phần, giảm nhẹ, chuyển kho, nhập lại cùng dòng); 8 xanh (chuỗi 13 bước giữ bất biến, ca chuẩn N6, hai bài N7, bốn bài C4). Mã cha:
  xuất một phần, giảm nhẹ, chuyển kho **xanh**; nhập lại cùng dòng đỏ như mã mới; ca chuẩn N6 đỏ (N6 cũ).
- Hai lượt đồng bộ chạy cùng lúc: không thử được trên SQLite. Đọc mã: mỗi lượt khóa phiếu nhập trước (`_sync_doc` dòng 256) rồi mới
  đọc phiếu ngầm đã ghi và khóa dòng tồn theo cùng thứ tự, nên lượt sau thấy phần lượt trước vừa ghi; hai phiếu nhập khác nhau cùng mã
  khóa dòng tồn cùng thứ tự, không khóa chéo.
- Không chạy migration, không ghi DB. Thư mục nháp: `D:\tmp\rv4_810` (`src`, `parent`, `parent_new`, `manual`, `testlist.txt`,
  `run_related.log`, `q_brand.py`).
