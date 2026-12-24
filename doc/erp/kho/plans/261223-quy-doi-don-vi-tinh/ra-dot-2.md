# RÀ ĐỘC LẬP LƯỢT 2: QUY ĐỔI ĐƠN VỊ ĐỢT 2 VÀ BẢN SỬA RÀ ĐỢT 1

| | |
|---|---|
| Bản | 0.2 (thêm mục 7: lượt rà lại bản sửa) |
| Ngày | 23/12/2026 |
| Người phụ trách | NSU209 (Agent 4 rà, không phải người viết mã) |
| Trạng thái | Đã rà lại: đạt, không còn lỗi mở (mục 7) |
| Rà bản nào | Máy chủ đợt 2 129d4c695; sửa rà đợt 1 2aaf31a3b; giao diện đợt 2 37a820869, d9534e455, 4f0d0aa51, 1ebed4e0f. Đối chiếu [plan.md](plan.md) mục 5.2 đến 5.6, 6, 9, 10; [hop-dong-api.md](hop-dong-api.md); [ra-dot-1.md](ra-dot-1.md). Soát dev máy chủ 705a4319e |

**KẾT LUẬN: một lỗi nặng (N2-1), một lỗi vừa (V2-1), năm điểm nhỏ. Năm điểm của biên bản đợt 1 đã sửa đúng.**

- N2-1 phải sửa trước buổi demo nếu demo có sửa số nhận nhiều lô trên đơn đặt theo Thùng, Bao. Đã tái hiện trên dev.
- Phần còn lại chạy đúng ở các ca nghiệm thu của plan mục 6. Đã thử cả trên máy chủ và trên dev.

Đường dẫn máy chủ dưới đây tính từ `backend/app/modules/`, giao diện tính từ `frontend-v2/src/modules/inventory/`.

## 1. Lỗi nặng

### N2-1. Sửa số nhận nhiều lô của đơn đặt theo đơn vị đóng gói ra số lẻ ở cả đơn lẫn kho

**Ca thử trên dev:** đơn DEMO-QD-BAO, đặt 20 Bao, mã THI0002 tồn theo Cái.

| Bước | Làm | Kết quả |
|---|---|---|
| 1 | Ghi 10 Bao × 50, sửa số vào kho còn 498, chia lô QD-A4-3 200 Cái, QD-A4-4 298 Cái (PN00054) | Đúng: đơn 10 Bao, kho 498 Cái, câu *Thiếu 2 Cái so với 10 Bao × 50* |
| 2 | Xem lần nhận | Hai lô ghi **4,016 Bao** và **5,984 Bao**, không ghi 200 và 298 Cái |
| 3 | Bấm *Sửa số nhận* | Ô từng lô theo Bao, điền sẵn 4,016 và 5,984. Câu dưới bảng: *Tổng mới 10 Bao. Giữ quy cách 10 Bao × 50* |
| 4 | Thủ kho đếm lại lô 2 còn 5 bao, gõ 5, lưu (PN00056) | Đơn **Đã nhận 9,016 Bao**, còn lại 10,984. Kho **448,997 Cái**. Phiếu ghi *9,016 Bao × 50, thiếu 1,803 Cái*. Câu dưới bảng lúc gõ: *Tổng mới 9,016 Bao. Giữ quy cách 10 Bao × 50*, tự mâu thuẫn |

Thủ kho đếm theo Cái hoặc theo bao nguyên, không đếm được 5,984 bao. Gõ số nào vào ô này thì đơn và kho cũng ra số lẻ. Số lẻ trên đơn
kéo theo thành tiền và công nợ lẻ: 9,016 × đơn giá. Đây đúng là ca plan mục 5.5 đã cấm (*chia lẻ ... sẽ cộng dồn sai, đơn kẹt không đủ*).

**Nguyên nhân:**
- `components/receipt-correct-dialog.tsx:83`: `keepLotPack` chỉ bật khi đơn vị đơn trùng đơn vị tồn. Đơn theo Bao đi nhánh cũ, ô lô lấy
  `part.qty` theo đơn vị ĐMH.
- Máy chủ nhận nhánh đó là *giữ quy cách* (`goods_receipt/receiving_service.py:1084`, `:1125`). Số Bao mới của từng lô nhân với tỷ lệ
  thật của lô cũ (`:1129`): 5 × 298 / 5,984 = 248,997 Cái.
- Bài `test_n5_sua_so_nhan_nhieu_lo_don_thung_giu_ty_le` của người viết khóa đúng hành vi này (4,798 Bao ra 114,197 Cái), nên bài kiểm
  đạt mà ca vẫn sai.

**Đề nghị:**
1. Giao diện: lần nhận nhiều lô theo quy cách thì **luôn** sửa theo đơn vị tồn, kể cả đơn theo Bao, Thùng.
   - Ô từng lô theo Cái, điền sẵn số vào kho của từng lô.
   - Thêm ô *Số Bao*, điền sẵn số cũ (10), sửa được.
   - Gửi `entry_unit_id`, `entry_qty` (số Bao), `entry_factor`, `stock_qty` bằng tổng các lô, và `lots[].qty` theo Cái.
   - Máy chủ đã nhận được kiểu này: bài dò của người rà gửi 10 Bao × 24, lô 100 và 130 Cái thì được 200, đơn 10 Bao, kho 230 Cái. Đơn
     ghi số Bao nguyên, kho ghi số Cái đếm được.
2. Danh sách lần nhận (thẻ lần giao): lô của lần nhận theo quy cách hiện số vào kho theo đơn vị tồn (200 Cái, 298 Cái), không hiện 4,016
   Bao.
3. Máy chủ: nhánh *giữ quy cách* với phiếu nhiều lô nên trả 400 *tải lại trang*, để hộp bản cũ không ghi được số lẻ nữa. Sửa bài
   `test_n5_sua_so_nhan_nhieu_lo_don_thung_giu_ty_le` theo luật mới.

Dữ liệu thử để lại trên dev: DEMO-QD-BAO có PN00054 (đã hủy) và PN00056 (9,016 Bao, đang hiệu lực). Sau khi sửa, có thể hủy PN00056 rồi ghi lại.

## 2. Lỗi vừa

### V2-1. Quy cách của phiếu xuất làm đổi số tự sinh và ĐMH đang về

Agent 3 đã ngờ điểm này. Bài dò xác nhận.

**Ca thử:**
- Mã tồn theo Cái. Phiếu nhập đã xác nhận: 10 Thùng × 24.
- Sau đó có một phiếu xuất khác đã xác nhận: 10 Thùng × 36 (thùng hỗn hợp).
- Kết quả: hệ số Thùng của *ĐMH đang về* đổi từ 24 thành **36**.

Cùng hàm này cũng cho số của phiếu tự sinh. Nên khi Thu mua ghi đã nhận 2 Thùng, kho cộng 72 Cái thay vì 48.

**Nguyên nhân:** `stock/pack_spec.py:104` (`posted_factor_query`) lọc phiếu đã xác nhận, không phải phiếu hủy, không phải phiếu máy sinh,
nhưng **không lọc loại phiếu**. `latest_factors` (`:114`) dùng truy vấn này cho cả ba chỗ: phiếu tự sinh, gợi ý hộp Ghi lần nhận, ĐMH đang
về. Plan mục 5.6 ghi *quy cách lần nhận trước*.

**Đề nghị:** `latest_factors` chỉ lấy phiếu nhập (`doc_type` = RECEIPT). Danh sách gợi ý của ô *Quy cách* (`pack_factors`) giữ mọi loại
phiếu cũng được, vì người dùng còn chọn lại. Thêm bài kiểm theo ca trên.

## 3. Điểm nhỏ

| # | Chỗ | Ca và kết quả | Đề nghị |
|---|---|---|---|
| 1 | `purchase_order/base_service.py:92` | `_fold_unit` đổi *đ* thành *d*. MySQL `utf8mb4_unicode_ci` thì không: chạy thật, `'Đôi' = 'Doi'` ra 0. Lần giao cũ ghi *Doi* trên dòng *Đôi*: Python coi là cùng đơn vị, SQL lọc hẹn giao coi là khác. Lần giao lưu mới đã được chuẩn hóa, nên chỉ dính dữ liệu cũ | Bỏ `.replace("đ", "d")` để hai bên so như nhau |
| 2 | `utils/pack-entry.ts:166` (`overrideNote`) | Hộp Ghi lần nhận: sửa 240 thành 238 thì hiện *Đã sửa tay: lệch -2 so với 10 × 24 = 240*, chữ màu đỏ như báo lỗi. Số đúng. Nút *Tính lại* đưa về 240, đúng (ca 3 của Agent 2) | Dùng cùng câu với phiếu và lần nhận: *Thiếu 2 Cái so với 10 Thùng × 24 = 240*; màu nhắc (vàng), không màu lỗi |
| 3 | Hộp Ghi lần nhận, ô *Quy cách* | Trên dev: danh sách quy cách đang mở mà bấm Esc thì đóng **cả hộp**, mất số đã gõ | Esc chỉ đóng danh sách: chặn lan sự kiện ở `SearchSelect`, hoặc `onEscapeKeyDown` của hộp bỏ qua khi danh sách đang mở |
| 4 | Hộp Ghi lần nhận, mở *Nhập theo quy cách* lần đầu | Mã chưa có quy cách: ô *Quy cách* trống, nhưng dòng dưới đã ghi *Không có quy cách: gõ tổng số vào kho*. Người dùng chưa chọn gì | Khi chưa chọn: *Chọn quy cách, hoặc chọn Không có quy cách để gõ tổng* |
| 5 | Hộp Sửa số nhận nhiều lô, đơn theo đơn vị tồn | Ca 1 đúng, nhưng số Bao không sửa được: luôn *Giữ quy cách 10 Bao × 50*. Trả lại 1 bao nguyên thì phải bớt số Cái ở từng lô, phiếu vẫn ghi 10 Bao và báo thiếu thêm 50 Cái | Gộp vào phần sửa N2-1: thêm ô *Số Bao* |

### Ghi nhận, không cần sửa

- Agent 3 ngờ đường nhập Excel đơn chưa chuẩn hóa đơn vị vận chuyển. Thực ra `import_tool/po_import.py:124` (`cat`) đã đổi tên đơn vị
  về đúng tên trong danh mục, như đơn vị dòng. Chỉ tên không có trong danh mục mới giữ nguyên chữ gõ. Rủi ro thấp.
- Bài script dò dữ liệu đỏ khi gắn `backend` vào `/app`: như ra-dot-1 mục 2, do cách gắn thư mục, không phải lỗi mã chạy.
- Đơn đặt theo Kg mà tồn theo Gram: hộp không cho *Nhập theo quy cách* (đếm 20 Bao × 25 Kg). Máy chủ thì nhận được (bài
  `test_thieu_7_dat_500_kg_nhan_20_bao_25_kg`). Đúng plan mục 5.2 (Kg, Gram máy tự đổi). Nếu sau này cần đếm theo Bao thì mở thêm ở giao diện.
- Trên dev, mã THI0002 chưa có quy cách Bao nào lúc bắt đầu soát: ô *Quy cách* của Bao trống, phải gõ 50, chọn *Dùng 1 Bao = 50 Cái*.
  Sau lần nhận ở ca 1, đơn DEMO-QD-BAO đã chọn sẵn 50, đúng ca 4 của plan.

## 4. Năm điểm của biên bản đợt 1

| Điểm | Sửa | Kiểm |
|---|---|---|
| V1 phiếu tự sinh lấy hệ số phiếu nháp, đã hủy | Một luật `latest_factors`: phiếu đã xác nhận, không phiếu hủy, không phiếu máy sinh | Đúng phần đã nêu. Còn dính loại phiếu (V2-1) |
| V2 dòng đơn trống đơn vị | `in_stock_unit` ở `unit_plan`, `resolve_pack`, `stock_line_for`; `stock_factors`, `line_qty_in_po_unit` coi trống là đơn vị tồn | Đạt: bài của người viết cho hộp nhận, đang về, Thu mua gõ số nhận |
| N-a lần giao Chuyến đã nhận một phần | Python và SQL cùng trừ phần còn chờ của các lần giao cùng đơn vị | Đạt. Hai bên ra cùng kết quả, đã đối chiếu từng biểu thức |
| N-b *cai* với *Cái* | Lưu lần giao thì đổi về đúng tên đơn vị dòng; Python so bỏ dấu như MySQL | Đạt trên MySQL thật. Còn lệch chữ *đ* (điểm nhỏ 1) |
| N-c đơn vị tồn của dòng phiếu | `latest_factors` lọc `unit_id` đúng đơn vị tồn hiện nay | Đạt |

## 5. Bốn ca soát dev của Agent 2

Soát trên dev, máy chủ 705a4319e. Chỉ ghi và sửa trên hai đơn DEMO-QD-CAI (id 2407) và DEMO-QD-BAO (id 2408) mà Điều phối tạo cho lượt
rà này. Đơn thật chỉ mở hộp xem, không xác nhận. Bao đóng vai Thùng vì mã không có quy cách Thùng.

| Ca | Kết quả |
|---|---|
| 1. Đơn Cái, 10 Bao × 50 sửa còn 498, hai lô, rồi Sửa số nhận một lô | **Đạt.** PN00051: đơn 498, kho 498, *10 Bao × 50, vào kho 498 Cái*, *Thiếu 2 Cái so với 10 Bao × 50*, lô 200 và 298 Cái. Sửa lô 2 còn 290: PN00051 hủy, PN00053 vẫn *10 Bao × 50*, *Thiếu 10 Cái*, đơn 490, còn 10, đơn mua ghi *Kho thực nhập 490 Cái, thiếu 10* |
| 2. Đơn Bao chia hai lô, ô lô ra số lẻ | **Lỗi nặng N2-1.** Thủ kho không đọc được 4,016 Bao. Gõ 5 thì đơn 9,016 Bao, kho 448,997 Cái. Đề xuất: sửa theo Cái, như mục 1 |
| 3. Câu lệch -2 và nút Tính lại | **Đạt về số**, chữ nên đổi (điểm nhỏ 2) |
| 4. Kho chưa bật sổ thì ẩn nút | Dev không có kho vật lý nào chưa bật sổ để thử. Mã: nút chỉ hiện khi `uses_stock_ledger` (`components/receipt-record-dialog.tsx`, `packAllowed`), có bài vitest *offers no pack entry for a warehouse without the ledger*; máy chủ trả 400 (bài `test_n14_kho_chua_bat_so_thi_nhap_thang`). Đạt theo mã và bài kiểm |

Thêm: lần nhận đơn Bao đặt 20 thì hộp mở sẵn phần quy cách, khóa đơn vị Bao, điền sẵn 20 Bao và 1.000 Cái, ghi *Đơn đặt theo Bao: đếm
theo Bao, đơn ghi đã nhận 10 Bao*. Đúng plan mục 5.5.

## 6. Đã thử

- Bài máy chủ `test_quy_doi_don_vi_dot2_cr810.py` và `test_quy_doi_don_vi_ra_dot1_cr810.py`, cộng 3 bài dò của người rà: 47 đạt trên
  SQLite, 47 đạt trên MySQL 8 tạm.
- Bài dò của người rà đã xóa sau khi ghi biên bản. Số ở mục 1, 2 là số các bài đó in ra:
  - đơn Bao nhiều lô sửa theo quy cách, lô theo Cái: 200, đơn 10, kho 230;
  - đơn Bao nhiều lô sửa kiểu cũ, gõ 4 Bao cho lô 1: đơn 9,798, kho 233,193;
  - phiếu xuất 36 làm đổi hệ số đang về từ 24 sang 36.
- So collation trên MySQL 8: `'Đôi' = 'Doi'` ra 0, `'cái' = 'CAI'` ra 1, `'Thùng ' = 'thung'` ra 1.
- Giao diện: phân hệ Kho và phần Thu mua, 2.115 bài. Có 1 bài quá giờ do máy đang chạy nặng (`report-pr-lines-tab.test.tsx`), chạy lại
  riêng thì đạt 23/23. Typecheck 0 lỗi.

## 7. Lượt rà lại bản sửa

Rà giao diện f171688e1 (Agent 2) và máy chủ ca2facaef (Agent 3), soát trên dev 285c8a807.

**KẾT LUẬN: ĐẠT. N2-1, V2-1 và bốn điểm nhỏ 1, 2, 4, 5 đã sửa đúng. Điểm nhỏ 3 rút lại: tái hiện không ra, cách bấm cũ là thao tác bình
thường.**

| Điểm | Sửa | Kiểm |
|---|---|---|
| N2-1 | Hộp Sửa số nhận: lần nhận nhiều lô theo quy cách luôn sửa lô theo đơn vị tồn, kể cả đơn Thùng, Bao; gửi đủ bộ quy cách, `stock_qty` bằng tổng các lô. Máy chủ chặn nhánh *keep* khi có nhiều dòng (400, bảo tải lại trang). Thẻ lần nhận hiện lô theo đơn vị tồn (`lots[].stock_qty`) | **Đạt trên dev**, xem ca dưới. Đọc mã: lần nhận một lô vẫn đi đường cũ; chỉ đổi số Bao mà không đổi lô thì gửi `lots` rỗng, máy giữ số lô cũ (bài `test_n2_1_sua_so_thung_khong_doi_lo_gui_lots_rong`) |
| V2-1 | `latest_factors` chỉ lấy phiếu nhập; `pack_factors` (danh sách gợi ý) giữ mọi loại phiếu | Đạt theo mã và bài `test_v2_1_quy_cach_phieu_xuat_khong_doi_so_tu_sinh_va_dang_ve` (nhập 24, xuất 36, Thu mua ghi 2 Thùng: kho cộng 48) |
| Nhỏ 1 | `_fold_unit` bỏ đổi *đ* thành *d* | Đạt, cùng kết quả với MySQL đã đo ở mục 6 (bài `test_n_b_chu_d_khac_chu_dd_nhu_mysql`) |
| Nhỏ 2 | Câu sửa tay *Thiếu 2 Cái so với 10 Bao × 50 = 500*, lớp `text-warning` | **Đạt trên dev**: chữ màu cam (rgb 217, 119, 6), không đỏ. Cùng câu ở hộp Ghi lần nhận, hộp Sửa số nhận, dòng phiếu kho |
| Nhỏ 3 | Không sửa mã, thêm bài kiểm canh Esc | **Rút lại.** Trên dev 285c8a807 đã thử danh sách đang mở có chữ tìm và không có chữ tìm: Esc chỉ đóng danh sách, hộp giữ nguyên số đã gõ. Lần soát trước, Esc được bấm ngay sau khi chọn quy cách: danh sách đã tự đóng, nên Esc đóng hộp như mọi hộp khác. Bài kiểm canh của Agent 2 giữ lại |
| Nhỏ 4 | Chưa chọn quy cách thì nhắc *Chọn quy cách, hoặc chọn Không có quy cách để gõ tổng* | Đạt theo mã và bài vitest. Dev không còn mã chưa có quy cách Bao để thử trên màn |
| Nhỏ 5 | Ô *Số Bao* trong hộp sửa nhiều lô | **Đạt trên dev**, ca trả 1 bao dưới |

Ca 2 trên dev, đơn DEMO-QD-BAO (đặt 20 Bao, tồn theo Cái):

1. Hủy PN00056 (phiếu số lẻ của lượt trước) trên màn: đơn về *đã nhận 0*.
2. Ghi lần nhận 10 Bao × 50, sửa tay còn 498 Cái, lô QD-A4-5 200 và QD-A4-6 298: PN00058, đơn 10 Bao, *Kho thực nhập 498 Cái, thiếu 2*.
3. Sửa số nhận PN00058: hộp ghi *Số mới từng lô (Cái)*, *đang ghi 200* và *đang ghi 298*, ô *Số Bao* 10, *Quy cách 1 Bao = 50 Cái*.
   Sửa lô 2 còn 290: PN00060, đơn **10 Bao**, kho 490 Cái, *thiếu 10*. Không còn số lẻ.
4. Sửa số nhận PN00060, *Số Bao* 9, lô 2 còn 240 (trả 1 bao nguyên): PN00062, đơn **9 Bao**, còn lại 11, kho 440 Cái,
   *Thiếu 10 Cái so với 9 Bao × 50*.

Đơn DEMO-QD-BAO để lại PN00062 đang có hiệu lực, các phiếu cũ đã hủy.

Đã thử thêm: bài máy chủ `test_quy_doi_don_vi_dot2_cr810.py` và `test_quy_doi_don_vi_ra_dot1_cr810.py` 48 đạt trên SQLite; vitest phân
hệ Kho 1.290 đạt. Lượt này không chạy lại MySQL vì bản sửa chỉ thêm một điều kiện lọc loại phiếu và bỏ một phép đổi chữ đã đo ở mục 6.
