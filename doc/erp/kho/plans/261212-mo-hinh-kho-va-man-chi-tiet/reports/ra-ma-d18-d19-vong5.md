# Rà mã độc lập vòng 5: D18, D19 sửa theo bản rà vòng 4 (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `ce3129164` và `88041f527` (Agent 4), merge `36e63c789` (merge này không đổi tệp nào ở `backend/`, `test/` so với
`88041f527`); so với `70c8dca1c` (vòng 4). Bản rà dựng riêng bằng `git archive` ra `D:\tmp\rv5_810`: `src` = `36e63c789`, `parent` =
`70c8dca1c` + bài vòng 5, `r3` = `54f90358f` (mã đã rà vòng 3, để so số), `mut` = bản đột biến; chạy trong container riêng dựng từ
`procurement-tool-api:latest` (`docker run --rm`, SQLite trong bộ nhớ). Không nối DB thật, không đọc `.env`. Bản vòng 4:
[ra-ma-d18-d19-vong4.md](ra-ma-d18-d19-vong4.md).

## 1. Kết luận

**ĐƯỢC NHẬN.** Không có lỗi chặn. C5 đóng: ba ca của bảng vòng 4 cho đúng số như mã `54f90358f`; ca N6 (sửa A → B → A khi tồn
không đổi) vẫn về như cũ nhờ phần hoàn; dòng chi phí của hàng đã đi không bị nhầm là phần kẹp. Bất biến *vào tồn + vào chi phí =
phần chênh cộng dồn*, không dòng âm, sổ khớp dòng tồn giữ ở mọi bước của mọi chuỗi thử (kể cả kho lỗi, hủy phiếu xuất, hủy phiếu
chuyển, trả nhà cung cấp, hủy phiếu nhập có dòng kẹp và dòng hoàn). `posting_service.py` chỉ đổi đúng một dòng (cộng hằng
`PO_CLAMP_NOTE`). N13 đạt. Còn sáu lỗi nhỏ (mục 3), không cái nào chặn.

## 2. Bảng từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C5 ca 1: 60 cái 1.000, sửa 1.200, xuất 50, sửa 1.000 | **Đạt** | HL 10 cái = 10.000; vào tồn 10.000, chi phí -10.000 (`test_xuat_mot_phan_giua_hai_lan_sua_thi_hang_con_lai_ve_dung_gia`). Mã vòng 4: 0 |
| C5 ca 2: như trên, sửa 1.100 | **Đạt** | HL 11.000; chi phí -5.000 (`test_giam_nhe_sau_khi_xuat_mot_phan`). Mã vòng 4: 1.000 và +5.000 |
| C5 ca 3: sửa 1.200, chuyển 20 sang BS, sửa 1.000 | **Đạt** | HL 40.000, BS 20.000 (`test_chuyen_kho_giua_hai_lan_sua`). Mã vòng 4: 36.000 / 24.000 |
| 1.000 → 0 → 1.000, không hàng ra | **Đạt** | HL 60 cái về 60.000, tổng phiếu ngầm (0, 0); sửa lại cùng giá không lập phiếu |
| Chi phí của hàng đã đi không bị tính là kẹp | **Đạt** | `_sum_clamped_by_row` (`po_price_sync.py:153-173`) chỉ đọc dòng ghi chú `PO_CLAMP_NOTE`. Bài `test_phan_chi_phi_cua_hang_da_di_khong_bi_hoan_nham_vao_dong_cua_lan_nhan`: 10 cái lên 1.200 = 12.000. Bản đột biến đếm cả `PO_EXPENSE_NOTE` làm bài này đỏ (ra 10.000) |
| Kẹp ở kho khác rồi hoàn đúng dòng | **Đạt** | `test_phan_bi_kep_ghi_o_dong_bi_kep_va_hoan_dung_dong`: dòng kẹp -40.000 ở kho BS, lần tăng hoàn đủ, BS về 10.000 |
| Kẹp ở dòng của chính lần nhận rồi hủy phiếu xuất (thử tay M4) | **Đạt**, tốt hơn vòng 3 | HL: 100 cái tặng giá 0 + 60 cái ĐMH 1.000; xuất 100; về 0 (kẹp -37.500 ở HL); hủy phiếu xuất; về 1.000: HL 160 cái = **60.000**, đúng như trước mọi việc; tổng (0, 0). Mã `54f90358f`: 97.500 |
| Hủy phiếu nhập khi có dòng kẹp và dòng hoàn (M5) | **Đạt** | Về 0 rồi lên 500 (hoàn một phần) rồi hủy phiếu nhập: mọi phiếu ngầm chuyển *đã hủy* trong cùng giao dịch, tổng (0, 0), HL 0 / 0, sổ khớp. Dòng kẹp không có dòng sổ (qty 0, amount 0) nên phiếu hủy đảo phần chi phí qua `_write` (`expense -= origin.expense_amount`) |
| Kho lỗi giữa hai lần sửa (M6) | **Đạt** | Sửa 1.200, chuyển 20 sang tình trạng lỗi cùng kho, về 0, về 1.000: thường 40.000, lỗi 20.000 |
| Chuỗi dài (bài của bên làm 2 chuỗi + thử tay M7 13 bước) | **Đạt bất biến** | Xen chuyển, kho lỗi, xuất, trả NCC, BS xuất 100, hủy xuất, hủy chuyển, HL hết, nhập lại: mọi bước tổng đúng, không dòng âm, sổ khớp; sửa lại cùng giá không lập phiếu. Số từng dòng giống hệt mã `54f90358f` trừ các dòng có kẹp (mục 3, N19 - N21) |
| Hủy phiếu ngầm lẻ | Không có đường | Phiếu `is_auto` chỉ hủy được khi hủy phiếu nhập (`posting_service._cancel_once`, `allow_auto`) hoặc khi Thu mua giảm số nhận (`po_receipt_sync.py:639`, hủy phiếu nhập mã 3, kéo theo phiếu ngầm). Cả hai đều hủy hết phiếu ngầm của phiếu nhập, nên không còn dòng kẹp treo lẻ |
| `posting_service` đổi đúng một dòng | **Đạt** | Thêm hằng `PO_CLAMP_NOTE` (dòng 37-41) và dòng 399 `in (PO_EXPENSE_NOTE, PO_CLAMP_NOTE)`. Grep cả repo: `PO_EXPENSE_NOTE` chỉ dùng ở `po_price_sync.py` (ghi) và `posting_service.py:399` (đọc); không báo cáo, màn hay giao diện nào lọc theo ghi chú này, nên không chỗ nào khác cần tính `PO_CLAMP_NOTE` |
| N13 seed DEGO | **Đạt** | `seed.ensure_default_product_brand` (`seed.py:1310-1322`): tra bằng `find_default_brand_id` (`upper(code) = 'DEGO'`, không phân biệt hoa thường), có thì trả False, không sửa; gọi ở cả `seed.run` và `seed_prod.run` sau `ensure_stock_reasons`, commit riêng. Bài seed: lần hai không thêm; đổi mã thành `dego`, tên *Dego Organic* thì không thêm, không ghi đè. Bảng `tab_product_brand` do migration `sanpham809` / `stock810` tạo, chạy trước seed khi deploy |
| N18 tên hàm | **Đạt phần lớn** | `_build_row_key`, `_sum_clamped_by_row`, `ensure_default_product_brand`, `find_default_brand_id`. Còn `_balance_item` (N22) |
| Chuỗi, chú thích tiếng Việt; không emoji, không ngoặc kép góc | **Đạt** | Quét các dòng thêm của hai commit: 0 ký tự |
| Bài vòng 5 kiểm thật | **Đạt** | Trên `70c8dca1c`: 6 đỏ / 3 xanh. Bốn bài C5 đỏ đúng số của bảng vòng 4 (HL 0; 0; 1.000; 36.000); bài kẹp và bài seed đỏ vì thiếu `PO_CLAMP_NOTE` / `find_default_brand_id`. Ba bài xanh trên mã cũ (về 0 rồi về lại, hai chuỗi bất biến) là bài giữ đường, không phải bài bắt lỗi |
| Tài liệu | **Đạt** | Docstring đầu tệp, `api.md` mục D19 + nhật ký đổi API, phase-01 hai dòng C5 / N13, nhật ký task |

## 3. Lỗi nhỏ

- **N19. Câu *Phần kẹp của dòng nay hết hàng không hoàn nữa* (`po_price_sync.py:19-20`) chỉ đúng khi dòng còn trống lúc lần tăng
  sau.** Phần kẹp gắn theo khóa dòng (kho, thương hiệu, tình trạng, lô), không theo lượt hàng. Dòng hết hàng rồi nhập lại hàng khác
  cùng khóa thì phần kẹp cũ vẫn treo và được hoàn vào hàng mới. Thử tay M3: BS 100 cái giá 100 bị kẹp 40.000; BS xuất hết; nhập lại
  100 cái giá 100 (không dính ĐMH); ĐMH lên 1.000: BS = 20.000 (hoàn 40.000 trong phần chia 50.000). Nếu coi phần kẹp đã hết khi
  dòng về 0 thì BS = 60.000; mã `54f90358f` cũng 60.000; số đúng thật là 10.000 (hàng mới không liên quan ĐMH). Nghĩa là phần hoàn
  ở đây làm số **gần đúng hơn**, không hại. Gợi ý: sửa câu chữ cho khớp mã (phần kẹp treo theo khóa dòng, chỉ bỏ qua khi lúc tăng
  dòng đó không còn hàng); không cần đổi mã.
- **N20. Phần hoàn không co theo số hàng còn lại của dòng bị kẹp.** Thử tay M1: kẹp 40.000 ở BS khi BS có 100 cái; BS xuất 90; ĐMH
  về 1.000: phần chia cho BS 10.000 bị hoàn trọn, 10 cái còn lại ở BS mang **0 đồng** trong khi hàng gốc của BS giá 100 / cái (đúng
  1.000). Mã `54f90358f`: 10.000 (1.000 / cái). Cả hai đều lệch vì luật 2 (*không lần theo phiếu chuyển*: hàng ngoài ĐMH ở kho khác
  bị coi là hàng của ĐMH đã chuyển đi); bản mới lệch ít hơn. Không có dòng âm, bất biến giữ. Ghi lại để chủ dự án biết: sau khi kẹp,
  dòng ở kho khác có thể giữ đơn giá 0 dù giá ĐMH đã về như cũ.
- **N21. Giới hạn cũ vẫn còn (bảng vòng 4, ca 4):** dòng của chính lần nhận hết hàng rồi nhập lại hàng khác cùng dòng thì hàng mới
  nhận phần chênh của ĐMH như hàng của lần nhận. M7 bước cuối: HL nhập lại 40 cái giá 1.000, ĐMH lên lại 1.000 thì HL = **80.000**
  (2.000 / cái). Mã `54f90358f` ra đúng số này; hướng 2 không nhằm sửa ca này. Ghi lại để chủ dự án quyết có cần làm sau không.
- **N22. Tên hàm danh từ:** `_balance_item` (`po_price_sync.py:190`); theo luật nên là `_build_balance_item`.
- **N23. Câu trong bài kiểm lệch số:** docstring `test_phan_chi_phi_cua_hang_da_di_khong_bi_hoan_nham_vao_dong_cua_lan_nhan` (và
  thông điệp commit) nói ca sai ra *22.000*; bản đột biến đếm nhầm dòng chi phí là kẹp thực ra ra **10.000** (phần hoàn nuốt hết phần
  chia). Bài vẫn bắt được lỗi; chỉ sửa câu chữ.
- **N24. Thương hiệu DEGO do seed khai không có công ty mặc định.** Trước đây, khi DEGO chưa có, nạp tồn ban đầu khai DEGO kèm công
  ty theo `--brand-company`; nay DEGO luôn có sẵn nên công ty đó không còn được lưu vào thương hiệu (vẫn dùng được trong lượt nạp vì
  `plan_opening` lấy `brand_companies` cho thương hiệu chưa khai công ty). Thêm hai điểm cần chủ dự án biết: `find_default_brand_id`
  không lọc `is_active`, nên DEGO đã ngưng dùng vẫn là thương hiệu mặc định; DEGO xóa được qua `/api/product-brands` khi chưa mã nào
  dùng, và sẽ được seed tạo lại ở lần deploy sau (đúng ý luật *mã chưa có thương hiệu thì DEGO*, nhưng khác nếp *thứ người dùng đã
  xóa không tự mọc lại*).

## 4. Điểm đạt

- Thuật toán quay về chia phần chênh của từng lần đúng như hướng 2 A1 chốt; mã ngắn hơn vòng 4 (bỏ `written`, `base`, `wanted`).
  Với mọi ca không có kẹp, số từng dòng trùng hẳn mã `54f90358f` đã nhận ở vòng 3 (so trên cùng chuỗi M7).
- Phần kẹp ghi ở khóa của chính dòng bị kẹp, tại phiếu ngầm của kho đó, `qty = 0`, vào chi phí trọn (`ratio = 0`); phần hoàn cũng
  ghi chú kẹp nên tổng theo khóa tự cân (kẹp âm, hoàn dương), không cần bảng phụ.
- Phần hoàn không bao giờ vượt phần chia của dòng ở lần đó (`min(share, clamped)`), nên dòng không bao giờ giảm giá trị khi giá tăng
  và không âm; phần hoàn đúng về chi phí, bất biến giữ.
- Hủy phiếu nhập đảo cả dòng kẹp và dòng hoàn; không có đường hủy phiếu ngầm lẻ.
- Seed an toàn cho prod: chỉ thêm, so mã không phân biệt hoa thường, không ghi đè, commit riêng.
- Không bao giờ chặn Thu mua: đường lỗi (`_WarehouseFailed`, `ConcurrentWrite`, lỗi máy) giữ nguyên như vòng 4.

## 5. Kết quả chạy kiểm

- Mã `36e63c789`, `test_gia_kho_theo_dmh_vong5_cr810.py`: **9 đạt**.
- Bài vòng 5 trên `70c8dca1c`: **6 đỏ, 3 xanh** (mục 2).
- Bản đột biến (`_sum_clamped_by_row` đếm cả `PO_EXPENSE_NOTE`): bài *chi phí của hàng đã đi* đỏ, 8 bài khác xanh.
- Thử tay `D:\tmp\rv5_810\manual\test_ra_tay_vong5.py` (ngoài repo, không commit), 8 bài M1 - M7 (gồm M3b tăng từng nấc): trên mã mới
  **8 xanh** (bất biến, không âm, sổ khớp mọi bước; M4 HL về 60.000; M5 tổng (0, 0) sau hủy phiếu nhập; M6 40.000 / 20.000). Trên
  `54f90358f`: 7 xanh, M4 đỏ (97.500).
- Mã `36e63c789`, 32 tệp (`test_gia_kho_theo_dmh*`, `test_sua_gia*`, `test_kho_*`, `test_dong_bo_*cr810`, `test_nhan_hang*cr810`,
  `test_thuong_hieu_*cr810`), `-n 3 --timeout=120`: **384 đạt, 0 hỏng** (15 phút 29 giây). Bài hỏng đã biết ở vòng 4
  (`test_kho_phieu_nhap.py::test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap`, cụm b) nay xanh.
- Hai tệp `test_thoi_luong_xem_*_cr818` cần MySQL thật: không chạy (theo phạm vi).
- Không chạy migration, không ghi DB. Thư mục nháp: `D:\tmp\rv5_810` (`src`, `parent`, `r3`, `mut`, `manual`, `manual_r3`,
  `testlist.txt`, `run_related.log`).
