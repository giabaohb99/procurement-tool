# Rà mã độc lập vòng 3: D18, D19 sửa theo bản rà vòng 2 và lần chạy thử 14/12 (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `54f90358f` (cha `45c3bc688`). Cây chung đang có merge khác chưa đẩy và một tệp migration đang sửa dở, nên bản rà
dựng riêng bằng `git archive 54f90358f` và `git archive 54f90358f^` ra thư mục nháp `D:\tmp\rv3_810` (`src`, `parent`, `manual`,
`parent_manual`), chạy trong container riêng dựng từ `procurement-tool-api:latest` (`docker run --rm`, SQLite trong bộ nhớ, không nối
DB thật). Bản vòng 2: [ra-ma-d18-d19-vong2.md](ra-ma-d18-d19-vong2.md). Kịch bản chạy thử:
[../../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md](../../../kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md).

## 1. Kết luận

**TRẢ LẠI**, vì một lỗi chặn (C4, mục 4): luật thương hiệu mới của L3 không áp cho đường nạp tồn ban đầu, nên trên dữ liệu thật
(mọi mã đều chưa có thương hiệu) tồn ban đầu nằm ở dòng DEGO còn mọi lần nhận theo ĐMH sau đó vào dòng *Dùng chung*: cùng mã, cùng
kho tách hai dòng tồn một cách hệ thống, đúng điều L3 muốn bỏ. Mã của commit cha không bị (nhận theo ĐMH lấy thương hiệu của tồn ban
đầu). Sửa rẻ nhưng cần chủ dự án chọn một trong hai luật đang chọi nhau.

Phần giá (C3, N1 đến N5, L2a, L2b) đạt đúng luật đã chốt: bất biến *vào tồn + vào chi phí = phần chênh* giữ ở mọi bước của chuỗi
tám lần đổi giá xen chuyển, xuất, trả nhà cung cấp, hủy; không dòng tồn nào âm; sổ khớp dòng tồn. Có một điểm cần chủ dự án quyết
(N6, mục 5): khi giá giảm làm một dòng bị kẹp ở 0 rồi giá tăng lại, phần đã đẩy sang chi phí không quay về, giá trị chạy sang hàng
khác. Ví dụ sửa nhầm giá 1.000 về 0 rồi sửa lại 1.000: 100 cái tồn ban đầu giá 100 ở kho khác thành 50.000 (đúng là 10.000), chi
phí âm 40.000 vĩnh viễn. Nên sửa cùng lượt với C4.

## 2. Bảng từng mục vòng 2

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C3 giá giảm, dòng giá thấp ở kho khác: phiếu ngầm bị chặn | **Đạt** | `po_price_sync.py:158` kẹp phần giảm ở giá trị đang có của dòng (cộng phần đã chia cho dòng đó trong cùng phiếu nhập, `planned`), dòng 165 phần vượt vào chi phí. Bài `test_gia_giam_co_hang_tang_gia_0_o_kho_khac_van_cap_nhat`, `test_gia_giam_ton_ban_dau_gia_thap_o_kho_khac_khong_bi_dung`, `test_gia_giam_dong_khac_khong_du_gia_tri_thi_phan_vuot_vao_chi_phi`. Bài thử tay: hai dòng nhập cùng mã trong một phiếu, HL còn 10, BS 100 cái tặng, giá về 0: vào tồn -10.000, chi phí -50.000, không dòng nào âm (thiếu `planned` thì dòng HL bị trừ hai lần thành -10.000) |
| N1 phần chênh rải sang hàng lần nhập khác khi hàng của phiếu còn nguyên | **Đạt** | `_is_own_row` (dòng 123) + `_split` dòng 145-153: dòng tồn của chính phiếu nhập nhận trước, tối đa số nhập, thiếu mới chia cho dòng khác. Bài `test_ton_lon_hon_so_nhap_hang_cua_phieu_con_nguyen_thi_vao_dong_cua_phieu`: HL 60 cái = 72.000, BS 940 cái giữ 940.000 (vòng 2 là 720 / 11.280) |
| N2 kho Lỗi, Hủy vẫn tính là còn tồn | **Đạt** (giữ luật, đã ghi) | `_lock_on_hand` (dòng 111) chỉ lọc công ty, mã, hàng của mình, `qty > 0`, không lọc loại kho; ghi ở đầu tệp và `api.md` |
| N3 ĐMH không công ty | **Đạt**, một lỗi nhỏ kèm (N8) | `po_receipt_sync.py:184-187`: `company_id` 0 / trống thì so công ty của kho trên dòng ĐMH. Bài `test_gia_mua_gan_nhat_lay_don_khong_cong_ty_theo_cong_ty_cua_kho` |
| N4 giá 0 lúc nhập mất chi phí kèm | **Đạt** | `base_amount` trả 0 khi `total <= extra` (chỉ xảy ra khi giá trị hàng của phiếu bằng 0). Bài `test_don_vi_giao_dich_gia_0_co_chi_phi_kem_khong_mat_chi_phi_kem`: 501.000 |
| N5 khóa đọc rồi khóa ghi | **Đạt** cho hai lần đồng bộ giá cùng lúc; còn một chỗ khóa lệch thứ tự (N7) | `_lock_on_hand`: `with_for_update()` một lần theo id. Không thử được trên SQLite; đánh giá bằng đọc mã |
| Nhỏ 8 vòng 1 (nhật ký thay đổi) | Làm ở cụm (b) lượt 2 (`3841a566b`), ngoài phạm vi commit này, không rà lại | `phase-01-chia-viec-va-api.md` |

## 3. Bảng lỗi chạy thử L2..L8

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| L2 sửa giá giảm có hàng giá 0 thì bỏ cả lượt | **Đạt** | Như C3. Kịch bản chạy thử 11b dựng lại ở bài đầu tệp vòng 3: một phiếu ngầm, tổng -30.000, HL 60 cái = 30.000, BS 100 cái tặng giữ 0 |
| L2a một kho lỗi thì bỏ kho đó | **Đạt** | `sync_po_prices`: `_WarehouseFailed` thêm kho vào `skip`, lập lại phiếu nhập với các kho còn lại. Bài `test_mot_kho_loi_cac_kho_khac_van_ghi_va_co_nhat_ky_tren_dmh`: HL ghi 36.000, BS lỗi; gỡ lỗi rồi lưu lại thì tổng đủ 12.000 |
| L2b nhật ký `stock_sync_failed` + câu báo, vẫn 200 | **Đạt**, một lỗi nhỏ (N9, N10) | `_report_failure` ghi `record(...)` (tự commit, không mất khi giao dịch sau lùi); `controller.py:281/290` (lưu đơn, đường thật là `PATCH`), `427/432` (*Điều chỉnh giá*), `461/466` (*Sửa giá*). Bài `test_sua_gia_tra_cau_bao_khi_phan_kho_loi` (reprice); bài thử tay `test_l2b_duong_adjust_prices_api`: 200, câu *Đã sửa giá 1 dòng. Chưa cập nhật được giá trị kho, xem Lịch sử của đơn.* |
| L3 thương hiệu theo đường vào | **Chưa đạt**: lỗi chặn C4 | Mục 4 |
| L4 chuyển một bước giữa hai kho vật lý | Để cụm (c), đúng phạm vi đã ghi | `phase-01` dòng L4 |
| L5 câu hủy phiếu nhập | **Đạt** | `posting_service._receipt_cancel_hint`: nêu tối đa năm phiếu đã lấy hàng ra từ đúng khóa dòng tồn sau lần nhập, bỏ phiếu đã hủy và phiếu hủy; không có thì nêu kho đang thiếu. Bài `test_huy_phieu_nhap_khi_hang_da_chuyen_cau_bao_neu_phieu_chuyen` |
| L6 hộp *Chuyển giữa kho con* chưa điền loại nhập xuất | Không thuộc commit này (giao diện), commit không nhắc | — |
| L7 câu báo kho con kèm kho vật lý | **Đạt một phần** (N11) | `warehouse_rules.warehouse_labels`; `_names` của câu *Không đủ tồn*; câu Giữ hộ / Hủy ở màn nhận hàng. Bài `test_cau_bao_thieu_ton_ghi_kho_con_kem_kho_vat_ly` |
| L8 thẻ kho dòng phiếu hủy | **Đạt** | `item_detail._reason`: *Hủy phiếu <số gốc>*, `is_reversal`; màn thẻ kho hiện cột Lý do. Bài `test_the_kho_ghi_dong_phieu_huy` |

Các việc được giao soi thêm:

| Việc | Kết quả |
|---|---|
| Gỡ bản vá thì bài mới có đỏ không | **Có.** `test_gia_kho_theo_dmh_vong3_cr810.py` chạy trên mã `54f90358f^`: **12 đỏ, 1 xanh**. 12 bài đỏ đúng chỗ (không lập phiếu ngầm khi giảm giá, 60.720 thay 72.000, giá mua gần nhất rỗng, 500.000 thay 501.000, kho lỗi bỏ cả lượt, không có câu báo, thương hiệu trống, câu hủy phiếu nhập cũ, câu kho thiếu kho vật lý, thiếu `is_reversal`). Bài xanh là `test_chuyen_het_sang_kho_khac_van_chia_theo_so_luong`, bài phủ đường cũ, đúng |
| Chuỗi đổi giá nhiều lần | **Bất biến giữ mọi bước**, xem mục 6. Lệch phân bổ: N6 |
| Tặng giá 0 theo ĐMH | Bất biến giữ; 0 lên 1.000 vào trọn HL (60.000). Xuất 40 rồi về 0: HL 20 cái về 0, **BS 100 cái của lần mua khác (giá 1.000) mất 40.000**, chi phí 0. Đúng chữ luật *thiếu mới chia cho dòng khác* (vòng 2 đã ghi là giới hạn chấp nhận), nêu lại vì nặng ở ca này |
| Hai bài cũ bên sửa đổi (`test_nhan_hang_ghi_lan_nhan_cr810.py`, `test_nhan_hang_o_loc_va_don_vi_cr810.py`, đổi ở `3841a566b`) | **Không làm yếu.** Chỉ thay phần dựng kho (kho con Lỗi đặt cạnh HL dưới một kho vật lý, `site_with_defect_sub`) theo mô hình ba cấp; mọi câu `assert` giữ nguyên. Bản cũ của hai tệp (lấy từ `a0f19273d`) chạy trên mã mới vẫn **16 đạt**, tức bài mới không che lỗi nào bài cũ bắt được. Commit `54f90358f` không sửa bài cũ nào |

## 4. Lỗi chặn mới

### C4. L3: tồn ban đầu vào dòng DEGO, nhận theo ĐMH vào dòng Dùng chung: cùng mã cùng kho tách hai dòng một cách hệ thống

- Chỗ: `backend/app/modules/stock/po_receipt_sync.py:398-402` (`_brand_for` nay chỉ trả `product.brand_id or None`, bỏ lùi về
  thương hiệu của tồn ban đầu) gặp `backend/app/modules/stock/opening_import.py:32` và dòng 153 (nạp tồn ban đầu: thương hiệu trống
  thì về **DEGO**, chủ dự án chốt 11/12). Luật L3 đã chốt là *mọi lối nhập* dùng thương hiệu của mã, không có thì Dùng chung; đường
  nạp tồn ban đầu là một lối nhập nhưng chưa theo.
- Kịch bản (bài thử tay `test_l3_ton_ban_dau_dego_roi_nhan_theo_dmh`): mã không thương hiệu, tồn ban đầu 100 cái nạp vào HL dòng
  DEGO; `_brand_for` trên mã mới trả `None` (lần nhận theo ĐMH kế tiếp vào dòng Dùng chung), trên mã cha trả DEGO (gộp vào dòng tồn
  ban đầu).
- Dữ liệu local (một lượt đọc, không ghi): 6.823 / 6.823 mã chưa có thương hiệu; 13 dòng tồn ban đầu đều DEGO; 19 dòng tồn còn hàng
  mang DEGO, 3 dòng Dùng chung. Mọi mã có tồn ban đầu, lần nhận theo ĐMH sau bản vá sẽ mở dòng Dùng chung thứ hai ở cùng kho. Hiện
  chưa có cặp kho + mã nào đang tách (0). DB dev không đọc (không có lối chỉ đọc trong phạm vi lượt rà); dữ liệu mã dev cùng nguồn
  nên nhiều khả năng giống local. Prod chưa nạp tồn ban đầu nên chưa có dữ liệu hỏng, nhưng lần nạp tới sẽ dính ngay.
- Vì sao chặn: trái chữ luật L3 (*mọi lối nhập*), và làm điều L3 muốn bỏ thành chuyện xảy ra với mọi mã: người xuất phải chọn đúng
  dòng thương hiệu, bình quân tách hai, báo cáo tồn hiện hai dòng. Ở mã cha ca này không xảy ra.
- Gợi ý (chủ dự án chọn một):
  1. Theo L3: `opening_import` để thương hiệu trống thì lấy thương hiệu của mã, không có thì Dùng chung (đổi luật 11/12). Kèm bài
     kiểm *nạp tồn ban đầu rồi nhận theo ĐMH cùng mã cùng kho: một dòng tồn*.
  2. Giữ luật 11/12: thương hiệu trống ở mọi lối nhập (ĐMH, màn thủ kho, phiếu tay) về DEGO, như tồn ban đầu; màn nhận hàng ghi
     *DEGO* thay vì *Dùng chung*.
  Cách nào cũng phải là một hàm dùng chung cho `po_receipt_sync._brand_for`, `doc_service._sync_lines` và `opening_import`.

## 5. Lỗi nhỏ và điểm cần quyết

- **N6 (cần chủ dự án quyết, nên sửa cùng lượt C4). Giảm rồi tăng lại không về chỗ cũ.** `_split` chia **phần chênh của lần này**
  (không phải phần chênh cộng dồn từ lúc nhập). Khi giảm, dòng nào bị kẹp ở 0 thì phần vượt vào chi phí; khi tăng lại, dòng đó nhận
  phần dương theo số lượng như thường. Kết quả: chuỗi A → B → A không đưa sổ về như cũ. Bài thử tay `test_vong_giam_roi_tang_ton_dau_gia_thap`:
  BS 100 cái tồn ban đầu giá 100 (10.000), HL còn 10 cái của ĐMH (đã xuất 50); giá 1.000 → 0 → 1.000. Sau cùng HL 10.000 (đúng),
  BS **50.000** (đúng 10.000), phiếu ngầm cộng dồn vào tồn +40.000, vào chi phí -40.000 (đúng 0 / 0). Ca gặp thật: sửa nhầm giá rồi
  sửa lại; hàng tặng, hàng mẫu giá 0 cùng mã thì giảm bao nhiêu cũng bị kẹp. Theo chữ luật 1 (phần còn tồn = phần chênh × tỷ lệ còn
  tồn) áp cho phần chênh cộng dồn thì lần cuối phải là 0 vào tồn, 0 vào chi phí. Gợi ý: mỗi lần tính chia cho **phần chênh cộng dồn**
  (giá hiện tại − giá lúc nhập) như thể lần đầu, rồi ghi phần khác giữa kết quả đó và tổng các phiếu ngầm đã ghi theo từng dòng tồn
  và theo dòng chi phí; vòng A → B → A khi tồn không đổi sẽ về đúng 0. Bài kiểm: kịch bản trên, kiểm từng dòng tồn về đúng giá trị cũ.
- **N7. Thứ tự khóa dòng tồn lệch với hàm xác nhận.** `_lock_on_hand` khóa theo **id**, `posting_service._lock_balances` khóa theo
  `BalanceKey.order` (công ty, kho, mã, thương hiệu, ...). Đồng bộ giá chạy cùng lúc với một phiếu chuyển cùng mã (khóa hai dòng tồn
  của mã theo thứ tự khóa) vẫn có thể kẹt khóa nếu thứ tự id khác thứ tự khóa. Lỗi kẹt khóa ở `_lock_on_hand` nằm ngoài
  `post_stock_doc` nên không thành `ConcurrentWrite`, rơi vào nhánh *lỗi máy (OperationalError)*: ghi nhật ký, báo người dùng, chờ
  lần lưu sau. Không chặn Thu mua, không lệch tiền. Gợi ý: xếp các dòng theo `BalanceKey.order` trước khi khóa (khóa từng dòng như
  `_lock_balances`) và đổi lỗi khóa (`is_lock_error`) thành `ConcurrentWrite`.
- **N8. N3 chỉ xét kho trên dòng ĐMH.** `last_purchase_costs` nối `Warehouse.code == POItem.warehouse_code`; lần giao ghi kho riêng
  (dòng trống kho) thì ĐMH không công ty vẫn bị bỏ. Kho con không ghi công ty (công ty ở kho vật lý cha, như `site_with_defect_sub`)
  cũng không khớp. Cùng giới hạn với `po_receipt_sync.py:497`, nên chỉ ghi lại.
- **N9. `failed_since` báo nhầm khi hai người cùng sửa một ĐMH.** Mốc là id nhật ký lớn nhất lúc bắt đầu, lọc theo ĐMH. Không báo
  nhầm vì đơn khác (bài thử tay: lỗi của ĐMH khác trong khoảng đó, `failed_since` = False) và không sót lỗi của chính lượt mình (dòng
  nhật ký tự commit, id cấp sau mốc). Nhưng người B cùng ĐMH lỗi trong lúc lượt của A chạy, rồi lượt của A ghi đủ (tính lại từ đầu
  nên sổ đã đúng), A vẫn nhận câu *Chưa cập nhật được giá trị kho* (bài thử tay: True). Hiếm, không hại; nếu muốn chặt thì lọc thêm
  `user_id` của người gọi.
- **N10. Tài liệu ghi `PUT /api/purchase-orders/{id}`**, đường thật là `PATCH` (`api.md` mục mô tả D19). Đường *Duyệt* ĐMH
  (`controller.py:391`) cũng gọi `sync_po` (có thể chạm đồng bộ giá) nhưng không nối câu báo; luật chỉ đòi ba đường nên ghi lại.
  Câu ở lưu đơn bị bỏ dấu chấm cuối (`rstrip(".")`) do ghép chung với các cảnh báo khác.
- **N11. L7 còn sót chỗ.** Câu báo khác của phiếu kho vẫn gọi kho con trơn: chốt sổ tháng (`rules.py:176`), chưa bật sổ / ngưng
  dùng (`rules.py:129-133`), Giữ hộ chọn chủ hàng (`rules.py:159`); ô Kho trên phiếu (giao diện) chưa đổi. `warehouse_labels` không
  bỏ kho vật lý hệ thống như hàm cùng việc ở `doc_service.py:485-494` (bỏ `SYSTEM_SITE_TYPES`), nên kho con của kho *Hàng đang đi
  đường* có thể ra tên lặp. `receiving_service.py:396` ghép tên cha không xét cấp (cha là kho tổng thì ra *Kho tổng › HL*). Nên dùng
  một hàm cho cả ba nơi.
- **N12. L2a phân bổ lại sau khi kho lỗi được gỡ.** Lần lưu sau chia lại phần còn thiếu cho mọi dòng (kể cả kho đã ghi), nên phân bổ
  khác với khi không lỗi. Tổng đúng; ghi lại để biết.

## 6. Kết quả chạy kiểm

- Mã của `54f90358f`, `test_gia_kho_theo_dmh_vong3_cr810.py`: **13 đạt, 0 hỏng** (30 giây).
- Mã của `54f90358f`, 45 tệp liên quan (mọi tệp `*cr810*`, `test_kho_*`, sửa giá ĐMH cr794 và bản cũ, lịch sử mua cr790, lùi trạng
  thái cr803, trợ lý ghi lần nhận cr740, sắp xếp cột cr744, phạm vi tài chính kho, bộ mã hành động cr358, nhật ký lớp máy cr312),
  `-n 3 --timeout=120`: **670 đạt, 0 hỏng** (1.307 giây, máy đang chạy song song container của phiên khác). Đổi luật thương hiệu
  (C4) không làm đỏ bài cũ nào: chưa có bài nào canh lối *nhận theo ĐMH gộp vào dòng tồn ban đầu*.
- Gỡ bản vá (mã `54f90358f^` + bài vòng 3): **12 đỏ, 1 xanh** (mục 3).
- Bản cũ của hai bài bên sửa (`a0f19273d`) trên mã mới: **16 đạt**.
- Bài thử tay vòng 3 (`D:\tmp\rv3_810\manual\test_ra_tay_vong3.py`, ngoài repo, không commit), mã mới **7 đạt**:
  - Chuỗi trên một ĐMH 60 cái giá 1.000 nhập HL; BS có 100 cái tặng (IDA, giá 0) và 50 cái tồn ban đầu ABA giá 100. Các bước: giá
    1.200; chuyển 20 sang BS, giá 800; xuất 30 ở HL, giá 400; trả nhà cung cấp 5, giá 0; giá 1.500; hủy phiếu xuất, giá 1.100; hủy
    phiếu chuyển, giá 1.000; giá 1.000 lần nữa (0 phiếu). Tổng vào tồn + vào chi phí sau mỗi bước = (giá − 1.000) × 60: 12.000,
    -12.000, -36.000, -60.000, 30.000, 6.000, 0, 0. Không dòng tồn âm, `assert_balance_matches_ledger` đạt mọi bước. Cuối chuỗi (giá
    về đúng 1.000) cộng dồn vào tồn +21.000, vào chi phí -21.000; dòng ABA 50 cái từ 5.000 thành 21.157, dòng tặng 100 cái từ 0 thành
    42.314 (N6).
  - Vòng 1.000 → 0 → 1.000 có tồn ban đầu giá thấp: N6.
  - ĐMH giá 0: mục 3.
  - Hai dòng nhập cùng mã một phiếu, giảm về 0: không âm, tổng -60.000.
  - *Điều chỉnh giá* qua API khi phiếu ngầm lỗi: 200 kèm câu báo.
  - `audit_mark` / `failed_since`: N9.
  - L3 tồn ban đầu DEGO: C4.
  Cùng bài trên mã cha: chuỗi đỏ ở bước giá 400 (không lập phiếu ngầm, -12.000 thay -36.000), hai dòng cùng mã đỏ (0 phiếu), vòng
  giảm rồi tăng không lập phiếu nào, `_brand_for` trả DEGO.
- Không chạy migration, không ghi DB; một lượt đọc DB local (đếm mã không thương hiệu, dòng tồn theo thương hiệu, dòng nhập theo loại).
- Thư mục nháp để lại: `D:\tmp\rv3_810` (`src`, `parent`, `manual`, `parent_manual`, `testlist.txt`, `q_l3.sql`, `run_related.log`).
