# Phase 03. Kiểm thử, báo cáo lệch, phòng Sản xuất soát

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) B3, B6, B10, B11, C3 | duoc-CR-822-san-pham-p7-script-nap-du-lieu |

Thuộc [kế hoạch P7](plan.md). Dòng nghiệm thu: [tệp 03](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) B1 đến B14. Bộ (S) chạy SQLite
trong container, chỉ dùng **tệp giả dựng trong bài** (mã số 9 như `03-truy-xuat.py`), không đọc tệp thật. SQLite không có collation
`unicode_ci`, khóa tên, phiên READ ONLY: các điểm đó chỉ (M) chứng minh được, (S) xanh không đủ. Bộ (M) chạy MySQL 8 local trên database
tạm bằng tài khoản `p7_loader` (không phải root, trừ bước tạo tài khoản ở M-1).

## 1. Báo cáo lệch

Tệp `.xlsx` do `--bao-cao` chỉ định, **ngoài repo**, không commit, không gửi qua kênh công khai. Mỗi lượt một tệp (tên kèm ngày giờ, id lô
khi ghi). Trường **không in giá trị** (phase 02 mục 8) áp cho mọi sheet.

| Sheet | Nội dung |
|---|---|
| `tong-hop` | Chế độ, database (từ `SELECT DATABASE()`), sheet đã nhận cho từng vai, lô; số mỗi bảng: nguồn, kế hoạch thêm, sửa, bỏ, lệch dự đoán, thực ghi, lệch; số mỗi loại lệch; dòng *định mức chưa nạp: chưa chọn nguồn* khi thiếu |
| `cot` | Từng vai: trường nào nhận cột nào, cột không trường nào nhận (L15), khối ánh xạ đang dùng mặc định (L16) |
| một sheet mỗi loại lệch có dòng | `loai`, `muc` (bỏ dòng / để trống / cảnh báo / thông tin), `sheet`, `dong`, `khoa`, `cot`, `gia_tri_nguon`, `gia_tri_db` (để trống với trường không in giá trị), `xu_ly`, `bo_phan_soat` |
| `da-tao` | Chỉ khi ghi: mã, tên pháp lý, bản định mức đã tạo trong lượt |

### 1.1 Loại lệch

Tám loại của tệp 01 mục 13 điểm 8 giữ nghĩa (cột *Tệp 01*); P7 thêm các loại còn lại. *Dự đoán* là bộ lập kế hoạch báo được ở chạy thử.

| Mã | Loại | Tệp 01 | Dự đoán | Xử lý | Bộ phận soát |
|---|---|---|---|---|---|
| L01 | Mã ở định mức không có ở danh mục | 1 | Có | vật tư: dòng chữ; mã hàng: bỏ bản | Điều phối VTBB |
| L02 | Tên pháp lý không khớp, trùng khóa tên khác mã, mã đã gắn tên khác | 2 | Có | Để trống | Pháp lý |
| L03 | Nơi gia công không khớp | 3 | Có | Dùng chung / không phạm vi / không cờ | Điều phối |
| L04 | Hai nguồn ghi khác nhau về một mã (sheet với sheet, sheet với DB) | 4 | Có | Theo ưu tiên, không đè DB | Thiết kế, Thu mua |
| L05 | Loại mã không suy được | | Có | 0 | Thu mua |
| L06 | Phân loại không có trong danh mục | | Có | Trống | Thu mua |
| L07 | Mã thiếu đơn vị, đơn vị lạ | 7 | Có | Trống; định mức của mã đó không lập | Thu mua, Thiết kế |
| L08 | Tính chất không chắc, lặp, lệch cổ, số chai một thùng | 5, 6 | Có | Không ghi / cảnh báo | Thiết kế |
| L09 | Ô ngày không phải ngày, ô ngày lỗi | 8 | Có | Giấy không ngày | Pháp lý |
| L10 | Số không phải số | | Có | 0 hoặc trống | Điều phối VTBB |
| L11 | Đã có trên DB, nguồn khác, không đụng (hồ sơ, nháp bị người đụng, hiệu lực người lập, *có thể là sửa số giấy*) | | Có (lúc ghi xét lại) | Cờ ghi đè nếu phòng muốn | Người giữ dữ liệu |
| L12 | Giá trị không vào được cột mã (sở hữu tự do, link, công ty lạ) | | Có | Vào ghi chú | Pháp lý |
| L13 | Chữ dài hơn ràng buộc schema, ô kiểu lạ, `ValidationError` | | Có | **Không cắt**, bỏ ô | Người nhập sheet |
| L14 | Khối thiết kế ghi trống mà nay có chữ | | Có | Thông tin | Người viết thiết kế |
| L15 | Cột không trường nào nhận | | Có | Thông tin | Người viết từ điển |
| L16 | Đang dùng ánh xạ mặc định | | Có | Thông tin | Người chạy |
| L17 | Hết trần thử lại khi bận (409 bận, 1205, 1213) | | Không | Chạy lại | Người chạy |
| L18 | Service từ chối (400, 409 ràng buộc, `IntegrityError`) kèm câu lỗi | | Một phần (vòng lặp, luật 16 dò trên đồ thị nguồn) | Bỏ việc | Theo câu lỗi |
| L19 | Mã sai khuôn, mã lặp, ô lỗi công thức ở cột khóa, dòng có chữ mà không mã | | Có | Bỏ dòng (lặp: lấy dòng đầu) | Người nhập sheet |
| L20 | Ký tự lạ đã làm sạch (U+200B, khoảng trắng không ngắt, xuống dòng trong mã) | | Có | Thông tin | |

Báo cáo B16 đọc DB, không đọc tệp này; hai bên bổ sung nhau (B14).

## 2. Đối chiếu sau nạp

- **Đếm theo dấu lô**, không đếm toàn bảng (dev có người dùng song song): mã, pháp lý, tính chất theo `created_by` = tài khoản nạp liệu và
  `created_at` từ lúc lô bắt đầu; định mức theo `import_batch_id`.
- **Kỳ vọng = kế hoạch thêm - (L17 + L18 phát sinh lúc ghi) - L11 phát sinh lúc ghi.** Lệch khác 0 sau khi trừ: lô FAILED, báo cáo nêu
  bảng lệch.
- Phép cân: mã hàng (B2): nạp mới + đã có + bỏ (kèm loại lệch) = dòng nguồn có mã; `tab_item_group` không tăng. Pháp lý (B4): số tên =
  số tên khác nhau; số hồ sơ = số dòng có tên; lượt hai 0 hồ sơ mới. Định mức (B5): bản mới + bỏ qua + L01, L07, L11, L17, L18 = số mã
  hàng của sheet định mức.

## 3. Bài (S): SQLite

Tệp `test/backend/test_san_pham_p7_<chủ đề>_cr822.py`, mỗi tệp dưới 200 dòng, bộ dựng tệp giả dùng chung. Lệnh:
`docker compose exec -T api python -m pytest test/backend/test_san_pham_p7_*_cr822.py -q --timeout=120`.

| Tệp | Ca | Dòng 03 | Đợt |
|---|---|---|---|
| `_doc_tieu_de_` | Tiêu đề ba tầng điền sang phải; theo tên; theo neo; chèn cột giữa khối; đổi tên qua `headers`; thiếu trường bắt buộc -> dừng; cột mơ hồ -> dừng; **năm sheet gần trùng chữ ký, gợi ý tên chọn đúng sheet chính**; không gợi ý mà hai sheet đủ chữ ký -> dừng; khối dời -> dừng; sheet `read_only` có chiều rỗng vẫn đọc đủ; ô tiêu đề lỗi công thức | B11 | a |
| `_gia_tri_` | Số `1.000`, `1,5`; số Excel ngày; ô ngày lỗi (số ngoài giới hạn) -> L09 không ném; *x*, *vô thời hạn*; `#N/A`; `500ml`, `1 L`, `0,5kg`, khoảng; kích thước | B4 (ô ngày) | a |
| `_ke_hoach_` | Lượt hai ra 0 việc (B8); ô đã có giữ, cờ ghi đè đổi đúng cột (B9); dòng sản phẩm vào tính chất, `tab_item_group` không tăng (B2); **ô trống lúc lập kế hoạch mà người điền trước lúc ghi: bộ chạy không đè** | B2, B8, B9 | a |
| `_bo_chay_loi_` | Mã quá dài -> L13, việc sau vẫn chạy; `IntegrityError` -> L18, phiên được `rollback`; 409 bận thử lại rồi thành công; **409 ràng buộc không thử lại**; trần 30 giây; đổi sang *ngưng* có ghi chú tự động | | a |
| `_phap_ly_` | Mỗi dòng một hồ sơ; chèn dòng tên khác lên đầu, lượt hai 0 hồ sơ mới; sửa số giấy -> L11 *có thể là sửa số giấy*; tên chỉ khác `đ`/`d` -> một tên, L02 (không L18); đổi tên trên màn rồi nạp lại -> tìm theo mã `LN-`, không tạo trùng; hồ sơ đã có không thay con | B4 | a |
| `_noi_gia_cong_` | `is_processor`, `is_internal` theo `processor_alias`, `internal_processors`; nhà cung cấp chưa có -> L03, không tạo | B7 | a |
| `_nhat_ky_` | Lượt ghi: `tab_audit_log` có dòng thao tác `actor_kind = 3` của từng đối tượng **và** đúng một dòng `import` câu chỉ có số; `tab_change_log` chỉ dòng gộp, đã gộp theo (bảng, thao tác) mỗi 200 việc; bài canh hình dạng `PendingChange`; hồ sơ cách làm việc của tài khoản nạp liệu không đổi | | a |
| `_lo_nhap_` | Mã 25: `/revert`, `/commit` trả 400; lọc nhóm `production` thấy lô; dòng lô chỉ số đếm; lô RUNNING cũ được đánh FAILED; tệp `import_tool` không chứa hai chuỗi bị bài canh P6 cấm | | a |
| `_mau_json_` | Nạp `mau-san-pham.json` vào DB trống: số dòng từng bảng khớp số phần tử từng khối (không phải `counts_in_source` của `_meta`); số đổi về đơn vị gốc (rà P2 G7); không tên khách thành thương hiệu | B12, B13 | a, b |
| `_dich_` | Từ chối theo **kết quả kết nối** (giả `SELECT DATABASE()`): `procurement` ngoài đường dev, `sp_thu`, `prod_snap`, `APP_ENV` lạ, dev thiếu xác nhận; đường báo cáo trong repo qua `..` và liên kết mềm; `.xlsm` bị từ chối; ô `=...`, `@...`, tab ghi ra kiểu chữ (đọc lại không `data_only`); trường không in giá trị để trống | | a |
| `_dinh_muc_` | Nháp mang `import_batch_id`; đủ dòng; dòng ruột; gốc cùng ruột là mã nhỏ nhất; **vân tay qua `normalize_line` ổn định, lượt hai 0 việc**; hiệu lực của lô + nguồn đổi -> bản thay nháp; **hiệu lực người lập -> L11, không bản thay**; **nháp của lô bị người sửa -> L11, không đè**; `revise_bom` trả bản thay mở của người -> L11; vòng A-B dự đoán ở chạy thử; POST/PATCH có `import_batch_id` trong thân -> 400 | B5, B6, B10 | b |
| `_hieu_luc_xoa_lo_` | `--len-hieu-luc` thiếu `bom.approve` -> dừng; mã không có nháp của lô / nháp của người -> bỏ, báo; `--xoa-lo` bản bị ghim -> bỏ qua, đi tiếp; xóa lô rồi nạp lại ra lại đúng số | B10 | b |

## 4. Bài (M): MySQL local, `kiem_san_pham_p7_mysql.py`

Khuôn các script (M) P3 đến P6. Chế độ ghi kiểm đích như phase 02 mục 7. Xóa database tạm khi xong (trừ `rv_` dùng để soát).

| Ca | Việc | Đạt khi | Đợt |
|---|---|---|---|
| M-1 dựng | Tạo tài khoản `p7_loader` (quyền chỉ `rv\_%`, `sp\_p7\_%`); `rv_p7_<ngày>` = dữ liệu `prod_snap` rồi `alembic upgrade head` (diễn tập migration P1 đến P6 trên dữ liệu thật) | Lên đầu nhánh; `p7_loader` ghi vào `procurement` bị MySQL từ chối | a |
| M-2s đo tổng hợp | `sp_p7_do`: dữ liệu giả có phân bố như thật (6.500 vật tư, 5.500 mã hàng, 366 hồ sơ, 4.500 bản, 25.000 dòng); đo thời gian từng bước, khóa giữ lâu nhất, độ dài `ctx.changes` đỉnh, số dòng `tab_audit_log`, `tab_change_log` tăng, bộ nhớ đỉnh | **Lấy số này làm ước lượng** trước khi chạy tệp thật; dưới 45 phút, khóa giữ lâu nhất dưới 200 ms, `ctx.changes` không quá vài nghìn, `tab_change_log` dưới 5.000 | a, b |
| M-2 lượt đầu | Chạy thử rồi ghi tệp thật (ngoài repo) lên `rv_` | Kỳ vọng theo mục 2 đạt; số đo gần M-2s | a, b |
| M-3 lượt hai | Chạy lại cùng tệp | Thêm 0, sửa 0 (B8) | a, b |
| M-4 sửa tay | Sửa tay một ô mã, một giá trị tính chất, một hồ sơ, một dòng nháp của lô; điền một ô **trong lúc** script đang chạy bước đó | Năm chỗ giữ nguyên, có L04, L11 (B9) | a, b |
| M-5 bản thay | Lên hiệu lực 10 bản bằng `--len-hieu-luc`, đổi một ô ở bản sao tệp (ngoài repo), nạp lại | Bản thay nháp, bản hiệu lực không đổi; mỗi bản có dòng `bom_status` (B10) | b |
| M-6 đồng thời | Trong lúc script ghi định mức, **50 luồng** gọi `PUT` dòng định mức qua `TestClient`; với `--nghi-ms 50` | Không luồng người dùng nào nhận 409 sau 10 giây chờ; L17 của script bằng 0 hoặc chạy lại hết | b |
| M-7 collation | Tên pháp lý, mã chỉ khác hoa thường, khoảng trắng cuối, U+200B, **dấu, `đ`/`d`, NFD với NFC**; đo theo collation của **từng bảng** | Không `IntegrityError`; tên pháp lý theo luật của `normalize_name_key`, mã theo `normalize_item_code` | a |
| M-8 B16 | SQL B16 của `03-truy-xuat.py` trên `rv_` sau nạp | Chạy được; số từng loại vào biên bản (B14) | a |
| M-9 chạy thử | Chạy thử trỏ `prod_snap`, `sp_thu`, `procurement` | `@@session.transaction_read_only = 1`; cố ý gọi một câu ghi trong bài thì MySQL trả 1792 | a |
| M-10 hai lượt | Hai tiến trình `--ghi` cùng lúc | Tiến trình sau dừng ngay vì khóa `<db>:p7_import` | a |

## 5. Ca kẻ phá (tệp giả trong bài hoặc trong `/tmp`)

| Ca | Tệp | Đạt khi |
|---|---|---|
| K-1 | Đổi đuôi, zip hỏng, tệp rỗng, `.xlsm`, quá 50 MB | Dừng trước khi mở kết nối ghi, exit khác 0 |
| K-2 | Thiếu cột bắt buộc | Dừng ở chạy thử, liệt kê tiêu đề đã thấy |
| K-3 | Mã trùng trong sheet, chỉ khác hoa thường, có U+200B | Lấy dòng đầu, L19; không `IntegrityError` |
| K-4 | 100.000 dòng danh sách tổng giả (S: bộ đọc + lập kế hoạch; M: ghi lên `sp_p7_`) | S: dưới 60 giây, bộ nhớ đỉnh dưới 1 GB; M: số khớp |
| K-5 | Emoji, chữ Hán, ký tự điều khiển, chuỗi 10.000 ký tự, ô bắt đầu `=` | Không cắt im lặng (L13); báo cáo mở được, ô `=` là chữ |
| K-6 | Định mức vòng hai tầng, ba tầng, 11 tầng | Dự đoán ở chạy thử; lúc ghi service chặn, L18 nêu chuỗi mã; bản khác nạp |
| K-7 | Ô ngày là chuỗi, số Excel âm, ngày năm 1900, ô ngày lỗi | L09, giấy không ngày |
| K-8 | Chèn cột giữa, đổi thứ tự, tiêu đề xuống dòng, tiêu đề có công thức lỗi | Nhận đúng; cột mới vào L15 |
| K-9 | Tệp ánh xạ khóa thừa, khối sai kiểu, JSON hỏng | Dừng, nêu khối sai |
| K-10 | Giết tiến trình ở bước 8 rồi chạy lại | Lô cũ FAILED ở đầu lượt mới; nhật ký thay đổi tới lần flush cuối còn; nạp tiếp phần thiếu, không nhân đôi |
| K-11 | Tệp có hai sheet đủ chữ ký pháp lý, không sheet nào khớp gợi ý | Dừng, đòi `--sheet` |

## 6. Phòng Sản xuất soát (P7b)

1. Gửi câu nhóm 1, nhóm 2 ([phase 01 mục 5](phase-01-doc-va-doi-chieu.md)); có SX-1 mới chạy bước định mức.
2. Sau M-2 trên `rv_p7_<ngày>`: gửi phòng báo cáo lệch qua kênh nội bộ; mở tab Định mức (CR-817) trên máy local trỏ `rv_` để soát tay
   10 mã (B5, B6) và 10 tên pháp lý nhiều hồ sơ (B4, Pháp lý soát).
3. Phòng trả **danh sách mã được lên hiệu lực** (tệp mã, trưởng phòng ký); không có thì không bản nào lên hiệu lực.
4. Lặp: phòng sửa sheet -> chạy thử -> báo cáo mới, tới khi L01, L03, L07 được chấp nhận.
5. Biên bản theo mẫu tệp 03 mục 10, **chỉ số đếm**, ghi `reports/bien-ban-nap-rv.md`; liệt kê khối ánh xạ còn thiếu và người điền.
6. Ghi dev chỉ khi biên bản đạt, có tên database dev từ người vận hành, chủ dự án đồng ý, hai việc giao diện *Trước P7* đã xong hoặc đã
   báo người dùng dev; prod là CR riêng.

## 7. Ứng với dòng nghiệm thu

| Dòng | Kiểm bằng | Đợt |
|---|---|---|
| B1 | S `_ke_hoach_`, M-9 | a |
| B2 | S `_ke_hoach_`, mục 2, M-2 | a |
| B3 | M-2 (số theo D1 phase 01) | a |
| B4 | S `_phap_ly_`, M-2, soát tay 10 tên | a |
| B5, B6 | S `_dinh_muc_`, soát tay 10 mã | b |
| B7 | S `_noi_gia_cong_`, M-2 (cần khối `internal_processors`) | a |
| B8 | S `_ke_hoach_`, `_dinh_muc_`, M-3 | a, b |
| B9 | S `_ke_hoach_`, M-4 | a |
| B10 | S `_dinh_muc_`, `_hieu_luc_xoa_lo_`, M-5 | b |
| B11 | Mở tệp: đủ L01 đến L04, L07 đến L09 (loại 5, 6 của tệp 01 nằm trong L08) | a |
| B12, B13 | S `_mau_json_`; soát tài liệu, tệp mẫu | a, b |
| B14 | M-8 | a |

## 8. Việc của phase này

- [x] Bài (S) P7a: đợt 2 thêm `_dich_ghi_`, `_bo_chay_loi_`, `_nhat_ky_`, `_ghi_`, `_phap_ly_ghi_`, `_lo_nhap_` (P7b chưa)
- [~] `kiem_san_pham_p7_mysql.py`: M-1, M-2, M-3, M-4, M-9, M-10, K-10 đạt; còn M-5, M-6 (P7b), M-7 (collation), M-8 (B16), K-4 bản M
- [ ] M-2s trước khi chạm tệp thật; cập nhật ước lượng thời gian ở phase 02 mục 10 bằng số đo
- [ ] Chạy `rv_`, gửi báo cáo, nhận danh sách lên hiệu lực (P7b)
- [ ] Biên bản (chỉ số đếm); cột kết quả B1 đến B14 ở tệp 03; hàng P7 ở README phần Sản phẩm
- [ ] `change-log.md`, `nhat-ky-task.md`; rà mã bởi agent tài liệu và kiểm thử

## 9. Xong khi

P7a: bài (S) xanh, `ruff` sạch, M-1 đến M-4, M-7 đến M-10 đạt, biên bản B1 đến B4, B7 đến B9, B11 đến B14. P7b: thêm B5, B6, B10, M-5,
M-6, phòng ký danh sách (hoặc ghi rõ chưa ký).

## 10. Sửa theo rà mã

Thêm bài `test_san_pham_p7_ra_ma_cr822.py` (dimension sai, bom nén, `DataError`, trần số, cổng sao lưu, cảnh báo xóa lô, tên đọc một lần, ô trống, báo cáo 0600) và ca `--xac-nhan-may` ở `_dich_ghi_`. Ca MySQL chạy lại trên DB tạm sau sửa (M-1 đến M-4, M-9, M-10, K-10). Chi tiết ở [phase 02 mục 13](phase-02-script-nap.md).
