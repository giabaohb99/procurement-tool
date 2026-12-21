# Chấm 122 tình huống nghiệm thu Kho theo bài kiểm tự động (bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | NSU209 (Agent 4) | Nháp, chờ A1 quyết phần thiếu | bao-CR-810 |
| 0.2 | 21/12/2026 | NSU209 (Agent 4) | Cập nhật sau ba việc A1 giao, xem mục *Sau khi sửa* | bao-CR-810 |

Chấm từng tình huống NT-01..NT-122 của [03. Nghiệm thu](../tai-lieu-ky-thuat/03-nghiem-thu.md) theo bài kiểm tự động đang có trên
nhánh `erp-v2` (cây `72b001bc5`). Việc này chỉ chấm và báo: không viết bài kiểm mới, không sửa mã. A1 quyết phần thiếu.

## Tổng

| Kết quả | Số | Tình huống |
|---|---|---|
| Đạt | 92 | Mọi tình huống không nêu ở các dòng dưới |
| Đạt một phần | 12 | NT-12, NT-18, NT-26, NT-27, NT-67, NT-71, NT-76, NT-86, NT-88, NT-89, NT-108, NT-110 |
| Đỏ | 3 | NT-38, NT-80, NT-106 (cùng một bài treo) |
| Chưa có bài, chức năng đã có | 4 | NT-64, NT-72, NT-83, NT-87 |
| Chưa có chức năng | 8 | NT-59, NT-60, NT-62, NT-63, NT-65, NT-85, NT-103, NT-104 |
| Lỗi thời | 3 | NT-78, NT-84, NT-90 |
| **Cộng** | **122** | Thêm 5 tình huống *lỗi thời một phần* vẫn chấm theo phần còn đúng: NT-25, NT-27, NT-67, NT-107, NT-109 |

Gộp theo ba nhóm A1 hỏi: **đạt 92**, **đỏ 3**, **chưa có bài 27** (12 một phần + 4 chưa có bài + 8 chưa có chức năng + 3 lỗi thời).

## Sau khi sửa (bản 0.2)

| Tình huống | Trước | Nay | Việc |
|---|---|---|---|
| NT-38, NT-80, NT-106 | Đỏ | Đạt | Bài không treo vì mã hủy phiếu sai: middleware nhật ký request trong bài kiểm mở `SessionLocal()` tới máy `db` thật, mỗi lượt chờ khoảng 4 giây. Fixture `_isolate_side_sessions` ở `test/backend/conftest.py` cắt đường đó; tệp `test_kho_phieu_nhap_xuat` 29/29 trong 48 giây (trước 168 giây). Bài riêng `test_huy_ghi_lui_ton_am_cr810` canh ca hủy ghi lùi trả 400 ngay |
| NT-64, NT-72, NT-83 | Chưa có bài | Đạt | `test_kho_nghiem_thu_bo_sung_cr810` (ba bài) |
| NT-87 | Chưa có bài | Đạt trên MySQL | `test_chuyen_hai_buoc_dong_thoi_cr810_mysql::test_nt87_...` (chạy khi đặt `CR810_MYSQL=1`, cả tệp 9/9) |
| NT-78, NT-84, NT-90 | Lỗi thời | Viết lại ở tệp 03 bản 0.2 | Cần chấm lại theo câu mới |
| NT-25, NT-27, NT-67, NT-107, NT-109 | Lỗi thời một phần | Sửa phần lệch ở tệp 03 bản 0.2 | |

Tổng sau bản 0.2: **đạt 99** (92 + 3 hết đỏ + 4 có bài), đạt một phần 12, chưa có chức năng 8, chờ chấm lại theo câu mới 3.

## Mục lục

1. [Cách chấm](#1-cách-chấm)
2. [Việc cần A1 quyết](#2-việc-cần-a1-quyết)
3. [Bảng chấm từng tình huống](#3-bảng-chấm-từng-tình-huống)

## 1. Cách chấm

- **Tìm bài:** 73 tình huống có bài mang mã trong tên (`test_ntNN_...`) hoặc trong chú thích của bài (`NT-NN`), tìm bằng máy.
  49 tình huống còn lại do hai agent rà đọc nội dung các bài kiểm Kho (khoảng 110 tệp backend và các bài vitest
  `src/modules/inventory`). Họ chỉ tính là phủ khi bài có dòng assert đúng kết quả phải thấy. Cột *Ghi chú* nêu chỗ bài chỉ phủ
  một phần.
- **Chạy:**
  - Backend 22 tệp, từng tệp một (`-n 3 --timeout=120`, container `procurement-tool-api`):
    - test_kho_danh_muc 17, test_kho_gia_va_ton_am 11, test_kho_kiem_ke_nhe 28, test_kho_phieu_nhap 13
    - test_kho_phieu_nhap_xuat 28/29
    - test_kho_ra_soat_tinh_tien 23, test_bo_ma_hanh_dong_cr358 41, test_nhat_ky_lop_may_cr312 63
    - test_nhan_hang_ghi_lan_nhan_cr810 9, test_nhap_tu_xep_kho_con_cr810 21, test_kho_ton_ban_dau 6, test_kho_bao_cao 11
    - test_bao_cao_kho_cum_d_cr810 11, test_chuyen_hai_buoc_cr810 22, test_doi_ton_chua_thuong_hieu_cr810 5
    - test_ghi_nhan_noi_bo_cr810 11, test_chuyen_huy_cr810 7, test_kho_ba_cap_cr810 25, test_bieu_do_bao_cao_kho_cr810 9
    - test_kho_ton_va_loai 3, test_mau_in_phieu_kho_cr810 16
    - test_chuyen_hai_buoc_dong_thoi_cr810_mysql: 8 bỏ qua, vì chỉ chạy khi đặt `CR810_MYSQL=1`
  - Giao diện: `vitest src/modules/inventory` đạt 1003/1003.
- **Mức chấm:**
  - *Đạt*: mọi bài phủ đều xanh và phủ đủ kết quả phải thấy (có thể dùng số khác ví dụ).
  - *Đạt một phần*: bài xanh nhưng chỉ phủ một vế, hoặc là tình huống **(tay)** còn phải thử tay.
  - *Chưa có bài*: chức năng có trong mã nhưng không bài nào assert.
  - *Chưa có chức năng*: mã chưa làm.
  - *Lỗi thời*: thiết kế mới đã đổi nên tình huống không còn đúng. Theo lời giao, không viết bài mới cho nhóm này.

## 2. Việc cần A1 quyết

1. **Bài đỏ, mới phát sinh, cần sửa trước:**
   - Bài `test_kho_phieu_nhap_xuat::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` treo quá 120 giây ở dòng 472.
     Bước đó là `POST /api/stock/docs/{id}/cancel` với `use_original_date: true`, ca mà máy chủ phải trả 400 *Ghi lùi làm tồn âm*.
   - Chạy riêng bài này vẫn treo (148 giây). Các bước trước dòng 472 của NT-80, NT-38, NT-106 đều qua.
   - NT-80 còn bài `test_kho_phieu_nhap::test_nt80_...` đạt.
   - Cần người giữ đường hủy phiếu (posting_service.cancel_stock_doc) xem: rất có thể là treo khóa hoặc treo phiên ở nhánh lỗi
     ghi lùi.
2. **Chưa có chức năng, tám tình huống, cần quyết làm ở đợt nào hay dời khỏi đợt 1:**
   - Lô và hạn dùng (NT-59, NT-60): ứng dụng chưa có đường tạo lô.
   - Chốt và mở lại sổ tháng (NT-62, NT-63): có bảng và luật 8 nhưng chưa có thao tác.
   - Khai mức tối thiểu (NT-65): chưa có API; đường nạp tệp ghi đè thay vì chặn trùng.
   - Dòng chú ở màn tồn Thu mua và tổng giá trị trang chủ (NT-85).
   - Luật 22 cặp phiếu nội bộ (NT-103, NT-104), `rules.py` ghi *L5*.
3. **Chưa có bài, bốn tình huống mà chức năng đã có:**
   - NT-64: luật 8 có xét kho nhận.
   - NT-72: báo cáo KB05 lọc hạn dùng.
   - NT-83: nhật ký xác nhận, hủy.
   - NT-87: hai phiếu xuất cùng lúc trên MySQL.
4. **Nhóm P (nhiều người cùng lúc) chưa có ca nào khớp đúng kịch bản:**
   - Bài MySQL duy nhất là các ca nhận hàng của chuyển hai bước, và chỉ chạy khi đặt `CR810_MYSQL=1`.
   - Điều kiện xong số 1 của tệp 03 đòi nhóm P đạt trên MySQL.
5. **Lỗi thời, đề nghị sửa tệp 03:**
   - **NT-78:** sửa số nhận trên ĐMH nay tự sinh phiếu bù, không còn để lệch *số lượng khác*.
   - **NT-84:** kho bật sổ nay tự lập phiếu nhập khi nhận hàng, nên sổ mới có tăng.
   - **NT-90:** cây kho ba cấp cố định, API bỏ qua kho cha gửi lên.
   - **Năm tình huống lỗi thời một phần:**
     - NT-25: hai kho vật lý chuyển hai bước qua Đang vận chuyển.
     - NT-27: *Phát hiện lỗi* lấy từ ngăn Dùng được.
     - NT-67: bốn tình trạng nay là các ngăn của màn Kho vật lý.
     - NT-107: xuất nhập tồn mặc định ra mọi tình trạng, tách dòng.
     - NT-109: bảng kê có cả phiếu đã hủy và phiếu hủy số âm.
6. **Đạt một phần:** cột *Ghi chú* nêu vế còn thiếu. NT-12, NT-18, NT-110 là tình huống **(tay)**, vẫn phải thử tay trên dev.

## 3. Bảng chấm từng tình huống

Cột *Làm gì* chép phần việc của tình huống. Kết quả phải thấy xem ở tệp 03. Bài kiểm ghi `tệp::tên bài` (backend ở `test/backend/`).
Bài có `.test` là vitest ở `frontend-v2/src/modules/inventory/`.

### A. Danh mục kho và kho tổng

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-01 | Tạo kho loại *kho tại nơi gia công*, gắn nơi gia công, để trống công ty, bật cờ sổ mới | `test_kho_danh_muc::test_nt01_duong_cu_khong_tao_kho_moi_sua_kho_cu_van_duoc` | đạt |  |
| NT-02 | Gắn kho chưa bật cờ sổ mới vào phiếu (gọi API thẳng) rồi xác nhận | `test_kho_phieu_nhap_xuat::test_nt02_nt03_kho_chua_bat_so_moi_va_kho_tong_bi_chan_khi_xac_nhan` | đạt |  |
| NT-03 | Tạo kho tổng gom bốn kho con, lập phiếu nhập thẳng vào kho tổng | `test_kho_danh_muc::test_nt03_co_ky_thuat_va_kho_cha_gui_len_bi_bo_qua`<br>`test_kho_phieu_nhap_xuat::test_nt02_nt03_kho_chua_bat_so_moi_va_kho_tong_bi_chan_khi_xac_nhan` | đạt |  |
| NT-04 | Kho tổng hai tầng; xem tồn lọc theo kho tổng tầng trên | `test_kho_danh_muc::test_nt04_lay_moi_kho_con_cua_kho_tong_hai_tang` | đạt |  |
| NT-05 | Ngưng dùng một kho còn hàng, hoặc còn phiếu nháp | `test_bo_ma_hanh_dong_cr358::test_ma_la_khong_lam_sap_gi_ca`<br>`test_kho_danh_muc::test_nt05_ngung_dung_kho_con_hang_hoac_con_phieu_nhap_bi_chan` | đạt |  |
| NT-06 | Mở ô chọn kho của yêu cầu mua hàng, đơn mua hàng | `test_kho_danh_muc::test_nt06_kho_trung_chuyen_va_kho_tong_khong_chon_duoc_khi_mua_hang` | đạt |  |

### B. Loại nhập xuất

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-07 | Xem danh mục sau khi chạy migration | `test_kho_danh_muc::test_nt07_nap_du_37_loai_nhap_xuat_chu_tieng_viet_dung_va_chay_lai_khong_chen_trung` | đạt |  |
| NT-08 | Phiếu nhập gắn loại nhập xuất của phiếu xuất (API) | `test_kho_phieu_nhap_xuat::test_nt08_nt09_nt11_loai_nhap_xuat_sai_loai_phieu_thieu_chung_tu_goc_hoac_chua_chon` | đạt |  |
| NT-09 | Loại có cờ cần chứng từ gốc, phiếu không có chứng từ gốc | `test_kho_phieu_nhap_xuat::test_nt08_nt09_nt11_loai_nhap_xuat_sai_loai_phieu_thieu_chung_tu_goc_hoac_chua_chon` | đạt |  |

### C. Phiếu nhập

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-10 | Lưu nháp chỉ có công ty, kho và một dòng có mã | `test_kho_phieu_nhap::test_nt10_luu_nhap_chi_co_cong_ty_kho_va_mot_dong_co_ma` | đạt |  |
| NT-11 | Xác nhận phiếu chưa có loại nhập xuất | `test_kho_phieu_nhap_xuat::test_nt08_nt09_nt11_loai_nhap_xuat_sai_loai_phieu_thieu_chung_tu_goc_hoac_chua_chon` | đạt |  |
| NT-12 **(tay)** | Mở một đơn mua hàng, bấm lập phiếu, chọn thương hiệu, xác nhận | `test_nhan_hang_ghi_lan_nhan_cr810::test_ghi_lan_nhan_lap_phieu_ma_2_xac_nhan_va_dmh_cong`<br>`test_nhap_tu_xep_kho_con_cr810::test_nhan_dmh_o_kho_vat_ly_vao_dung_kho_con_va_dmh_cong` | một phần | Kịch bản tay; bài kiểm phiếu, lần giao, giá theo ĐMH, tồn tăng; bước chọn thương hiệu và *không quá ba bước* cần thử tay; còn phải thử tay |
| NT-13 | Lần giao đã nhận 1.000: hai phiếu nhập mua 600 và 400, rồi phiếu thứ ba 1 cái | `test_kho_phieu_nhap_xuat::test_nt13_nhap_mua_theo_lan_giao_cong_vao_dmh_vuot_sl_dat_chi_canh_bao` | đạt |  |
| NT-14 | Nhập mua không gõ giá | `test_kho_phieu_nhap_xuat::test_nt14_nhap_khong_go_gia_co_canh_bao_van_xac_nhan_duoc` | đạt |  |
| NT-15 | Nhập loại *cho tặng* (cờ giá 0) có gõ giá 5.000 | `test_kho_phieu_nhap_xuat::test_nt15_nhap_cho_tang_co_go_gia_van_ghi_tien_0` | đạt |  |
| NT-16 | Nhập 3.000 cái tình trạng chờ kiểm | `test_kho_phieu_nhap_xuat::test_nt16_nhap_cho_kiem_khong_lam_doi_ton_dung_duoc` | đạt |  |
| NT-17 | Nhập hàng chủ hàng là khách, có gõ giá | `test_kho_phieu_nhap_xuat::test_nt17_hang_cua_khach_chi_theo_doi_so_luong_gia_tri_0` | đạt |  |
| NT-18 **(tay)** | Chạy script đọc tệp tồn ban đầu của kho thử | `test_kho_ton_ban_dau::test_ghi_phieu_nhap_chay_lai_thay_nhap_bo_qua_khi_da_xac_nhan`<br>`test_kho_ton_ban_dau::test_tim_kho_theo_ma_ten_ma_ke_toan_ten_khac_va_kho_hang_loi` | một phần | Kịch bản tay; chưa kiểm loại NHAP_DAU và tồn theo từng tình trạng sau xác nhận; còn phải thử tay |

### D. Phiếu xuất

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-19 | Xuất cho tặng 50 cái, không gõ giá | `test_kho_phieu_nhap_xuat::test_nt19_nt96_xuat_cho_tang_he_thong_dien_gia_binh_quan_va_canh_bao_thieu_nguoi_nhan` | đạt |  |
| NT-20 | Xuất hao hụt, đổ bỏ 20 cái | `test_kho_bao_cao::test_kb03_xuat_nhap_ton_theo_ky`<br>`test_bao_cao_kho_cum_d_cr810::test_kb03_mac_dinh_moi_tinh_trang_va_gop_kho_vat_ly_triet_tieu_chuyen_sang_huy` | đạt | Bài dùng 15 thay 20; cột *trong đó hao hụt* có kiểm |
| NT-21 | Xuất hủy 10 cái tình trạng lỗi | `test_kho_phieu_nhap_xuat::test_nt21_xuat_huy_hang_loi_tru_dung_dong_ton_loi` | đạt |  |
| NT-22 | Xuất bán nội bộ có gõ đơn giá bán | `test_kho_phieu_nhap_xuat::test_nt22_xuat_ban_noi_bo_luu_gia_ban_tien_so_kho_theo_gia_von` | đạt |  |
| NT-23 | Xuất trả nhà cung cấp 100 trỏ lần giao đã nhập đủ, rồi nhập mua lại 100 trỏ cùng lần giao | `test_kho_phieu_nhap_xuat::test_nt23_nt95_tra_nha_cung_cap_theo_lan_giao_roi_nhap_lai` | đạt |  |
| NT-24 | Xuất hàng thương hiệu IDA khi IDA còn 0, ABA còn 500 | `test_kho_phieu_nhap_xuat::test_nt24_xuat_thuong_hieu_het_hang_khong_tu_lay_cua_thuong_hieu_khac` | đạt |  |

### E. Phiếu chuyển

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-25 | Chuyển 200 cái từ kho Hà Long sang kho Basel | `test_chuyen_hai_buoc_cr810::test_gui_roi_nhan_du_kho_tong_khong_doi`<br>`test_chuyen_hai_buoc_cr810::test_lan_nhan_cuoi_tien_le_hai_ben_bang_nhau` | đạt | lỗi thời một phần; LỖI THỜI MỘT PHẦN: hai kho vật lý giờ chuyển hai bước qua Đang vận chuyển (luật 33 chặn phiếu một bước); bài hai bước kiểm ra = vào |
| NT-26 | Chuyển thương hiệu IDA sang ABA trong cùng kho | `test_doi_ton_chua_thuong_hieu_cr810::test_apply_ghi_phieu_chuyen_thuong_hieu_dego` | một phần | Chỉ có ca không thương hiệu sang DEGO; chưa có bài CHUYEN_TH IDA sang ABA kiểm hai dòng tồn và tổng giá trị kho |
| NT-27 | Có 3.000 chờ kiểm: phiếu *Kiểm đạt* 2.990, phiếu *Phát hiện lỗi* 10 | `test_kho_gia_va_ton_am::test_nt55_chuyen_het_ton_lay_du_gia_tri_khong_sot_tien_le`<br>`test_kho_ra_soat_tinh_tien::test_nt55_kiem_dat_lay_het_gia_tri_va_huy_ve_so_cu` | một phần | lỗi thời một phần; LỖI THỜI MỘT PHẦN: PHAT_HIEN_LOI nay lấy từ ngăn Dùng được, không từ Chờ kiểm (reason_seed); vế dòng nhập gốc không bị sửa chưa kiểm |
| NT-28 | Dòng chuyển không đổi kho, thương hiệu, tình trạng, lô | `test_kho_phieu_nhap_xuat::test_nt37_huy_phieu_chuyen_hai_ben_ve_so_cu` | đạt | Luật 10 (dòng chuyển không đổi gì) có assert trong bài NT-37 |
| NT-29 | Chuyển 500 khi bên giao còn 300 | `test_ghi_nhan_noi_bo_cr810::test_ghi_nhan_noi_bo_chan_loi_huy_khac_kho_vat_ly_va_thieu_ton`<br>`test_chuyen_huy_cr810::test_vuot_ton_hang_giu_ho_kho_khong_co_huy_bi_chan` | đạt | Chặn vượt tồn có kiểm; vế bên nhận không tăng chỉ suy ra |

### F. Phiếu điều chỉnh và phiếu hủy

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-30 | Điều chỉnh giảm 5 | `test_kho_phieu_nhap_xuat::test_nt30_dieu_chinh_giam_va_tang` | đạt |  |
| NT-31 | Mua 1.000 giá 2.000, đã xuất 600; điều chỉnh giá trị trỏ dòng nhập gốc, chênh lệch +100.000 | `test_kho_phieu_nhap_xuat::test_nt31_nt32_nt99_dieu_chinh_gia_tri_chia_phan_con_ton_va_phan_da_xuat`<br>`test_kho_ra_soat_tinh_tien::test_nt31_nt99_dieu_chinh_gia_tri_chia_ton_va_chi_phi` | đạt |  |
| NT-32 | Điều chỉnh giá trị âm lớn hơn giá trị đang có | `test_kho_phieu_nhap_xuat::test_nt31_nt32_nt99_dieu_chinh_gia_tri_chia_phan_con_ton_va_phan_da_xuat` | đạt |  |
| NT-33 | Hủy một phiếu xuất đã xác nhận | `test_kho_phieu_nhap_xuat::test_nt33_nt34_nt35_huy_phieu_xuat_roi_khong_huy_lai_duoc` | đạt |  |
| NT-34 | Hủy lần hai cùng một phiếu | `test_kho_phieu_nhap_xuat::test_nt33_nt34_nt35_huy_phieu_xuat_roi_khong_huy_lai_duoc` | đạt |  |
| NT-35 | Hủy một phiếu hủy | `test_kho_phieu_nhap_xuat::test_nt33_nt34_nt35_huy_phieu_xuat_roi_khong_huy_lai_duoc` | đạt |  |
| NT-36 | Hủy phiếu nhập mà hàng đã xuất đi | `test_kho_phieu_nhap_xuat::test_nt36_huy_phieu_nhap_khi_hang_da_xuat_di_bi_chan_phieu_goc_giu_nguyen` | đạt |  |
| NT-37 | Hủy một phiếu chuyển | `test_kho_phieu_nhap_xuat::test_nt37_huy_phieu_chuyen_hai_ben_ve_so_cu` | đạt |  |
| NT-38 | Phiếu đã xác nhận: sửa số lượng (API); sửa ghi chú, số hóa đơn | `test_kho_phieu_nhap_xuat::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` | đỏ | bài `test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` treo quá 120 giây ở dòng 472 (hủy phiếu nhập theo ngày gốc, ca phải ra 400 *Ghi lùi làm tồn âm*), chạy riêng vẫn treo |
| NT-39 | Hủy phiếu của tháng đã chốt | `test_kho_phieu_nhap_xuat::test_nt39_huy_phieu_cua_thang_da_chot_lay_ngay_huy_thi_duoc` | đạt |  |

### G. Chặn tồn âm, ngày lùi, giá và giá trị

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-40 | Tồn 1.302, xuất 2.000 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-41 | Đã ghi ngày 1 nhập 100, ngày 5 xuất 100, ngày 10 nhập 100; ghi lùi phiếu xuất 100 ngày 3 | `test_kho_gia_va_ton_am::test_nt41_ghi_lui_lam_ton_am_o_ngay_giua_bi_chan` | đạt |  |
| NT-42 | Đã ghi ngày 1 nhập 100, ngày 5 xuất 50; ghi lùi phiếu xuất 50 ngày 3 | `test_kho_gia_va_ton_am::test_nt42_ghi_lui_hop_le_duoc_kem_canh_bao` | đạt |  |
| NT-43 | Phiếu có ngày là ngày mai | `test_kho_gia_va_ton_am::test_nt43_ngay_phieu_o_tuong_lai_bi_chan` | đạt |  |
| NT-44 | Phiếu xuất hai dòng, một dòng đủ tồn, một dòng vượt | `test_kho_gia_va_ton_am::test_nt44_mot_dong_vuot_ton_thi_ca_phieu_khong_ghi` | đạt |  |
| NT-45 | Nhập mua 1.000 cái giá 2.000 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-46 | Nhập mua tiếp 500 cái giá 2.300 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-47 | Xuất 802 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-48 | Chuyển *Phát hiện lỗi* 10 cái | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-49 | Nhập mua 312 cái giá 2.500 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-50 | Hủy phiếu xuất 802 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-51 | Hủy phiếu nhập 500 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-52 | Xuất hết 1.302 | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |
| NT-53 | Nhập 1.000 cái giá 2.000, chi phí kèm 100.000, có cộng vào giá vốn | `test_kho_gia_va_ton_am::test_nt53_nt54_chi_phi_kem_lan_nhap_cong_hoac_khong_cong_vao_gia_von` | đạt |  |
| NT-54 | Như NT-53 nhưng không cộng | `test_kho_gia_va_ton_am::test_nt53_nt54_chi_phi_kem_lan_nhap_cong_hoac_khong_cong_vao_gia_von` | đạt |  |
| NT-55 | Tồn 30.000 cái giá trị 2.000.000; chuyển *Kiểm đạt* cả 30.000 | `test_kho_gia_va_ton_am::test_nt55_chuyen_het_ton_lay_du_gia_tri_khong_sot_tien_le`<br>`test_kho_ra_soat_tinh_tien::test_nt55_kiem_dat_lay_het_gia_tri_va_huy_ve_so_cu` | đạt |  |
| NT-56 | Phiếu nhập hai dòng giá trị 1.000.000 và 2.000.000, chi phí kèm 100.000 | `test_kho_gia_va_ton_am::test_nt56_chia_chi_phi_kem_theo_gia_tri_dong_cuoi_nhan_phan_le` | đạt |  |
| NT-57 | Sau cả chuỗi trên, chạy script so bảng tồn với tổng của sổ kho | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke` | đạt |  |

### H. Lô, chốt sổ tháng, mức tối thiểu

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-58 | Nhập vật tư bao bì, để trống lô | `test_kho_gia_va_ton_am::test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke`<br>`test_kho_phieu_nhap_xuat::test_nt14_nhap_khong_go_gia_co_canh_bao_van_xac_nhan_duoc` | đạt | Kiểm ngầm: dòng tồn không lô (lot_id rỗng) qua hàm balance của kho_factory |
| NT-59 | Nhập có lô, chỉ gõ ngày sản xuất, mã có số ngày hạn dùng | — | chưa có chức năng | CHƯA CÓ CHỨC NĂNG: ứng dụng không tạo lô, hạn dùng không tự điền (Product.shelf_life_days chưa được phần kho dùng) |
| NT-60 | Cùng mã nhập hai lô, giá 2.000 và 2.300 | — | chưa có chức năng | CHƯA CÓ CHỨC NĂNG: dòng tồn có khóa lô nhưng không có đường API hay màn tạo lô |
| NT-61 | Chốt tháng 11 của kho Hà Long; xác nhận phiếu ngày 28/11 ở Hà Long và ở Basel | `test_kho_phieu_nhap_xuat::test_thang_da_chot_so_thi_khong_xac_nhan_duoc`<br>`test_kho_kiem_ke_nhe::test_phieu_dem_o_thang_da_chot_so_bi_chan_khong_ghi_gi` | đạt | Chỉ có luật 8 chặn tháng đã chốt (bài tự chèn StockPeriod); vế kho khác vẫn được chưa kiểm; luật so đúng id kho con nên chốt ở kho vật lý không lan xuống ngăn |
| NT-62 | Chốt tháng 12 khi tháng 11 chưa chốt | — | chưa có chức năng | CHƯA CÓ CHỨC NĂNG: chỉ có bảng StockPeriod, không có thao tác chốt sổ tháng |
| NT-63 | Mở lại tháng 11 khi tháng 12 đã chốt; rồi khi tháng 12 đang mở | — | chưa có chức năng | CHƯA CÓ CHỨC NĂNG: không có đường mở lại tháng |
| NT-64 | Phiếu chuyển mà kho nhận đã chốt tháng đó | — | chưa có bài | Luật 8 có xét kho nhận nhưng chưa có bài; mô hình hai bước thì đây là phiếu nhận ra khỏi Đang vận chuyển |
| NT-65 | Khai mức tối thiểu cho một kho + mã; khai lần hai cùng kho + mã | — | chưa có chức năng | CHƯA CÓ CHỨC NĂNG khai mức qua API; chỉ có khóa duy nhất ở bảng; đường nạp tệp ghi đè thay vì chặn trùng |
| NT-66 | Cùng kho + mã có dòng chung và dòng riêng cho IDA | `test_bao_cao_kho_cum_d_cr810::test_kb06_muc_chung_va_muc_thuong_hieu_chi_dong_can_dat`<br>`test_kho_ba_cap_cr810::test_muc_chung_so_voi_tong_cac_thuong_hieu` | đạt | Mức chung và mức riêng thương hiệu; mức đặt ở kho vật lý |

### K. Báo cáo

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-67 | Tồn kho hiện tại: mã có đủ bốn tình trạng; bấm vào số dùng được | `test_kho_ba_cap_cr810::test_bang_ton_kho_vat_ly_tach_giu_ho_va_huy`<br>`site-stock.test (frontend)` | một phần | lỗi thời một phần; LỖI THỜI MỘT PHẦN: bốn tình trạng nay là các ngăn kho con của màn Kho vật lý; bấm số mở sổ lọc theo kho con và mã, chưa lọc đúng dòng tồn (thương hiệu) |
| NT-68 | Sổ giao dịch: một mã, một kho, tháng có năm phiếu, trong đó một phiếu ghi lùi | `test_kho_bao_cao::test_kb02_so_giao_dich_ton_sau_tinh_tu_dau_ky_va_dong_loc_khong_lam_lech` | đạt | Có thứ tự và tồn sau giao dịch; chưa có ca phiếu ghi lùi |
| NT-69 | Xuất nhập tồn một tháng có nhập, xuất, chuyển, điều chỉnh | `test_kho_bao_cao::test_kb03_xuat_nhap_ton_theo_ky`<br>`test_bieu_do_bao_cao_kho_cr810::test_kb03_thac_gia_tri_khop_cuoi_ky` | đạt | Đẳng thức số lượng và giá trị có kiểm |
| NT-70 | Xuất nhập tồn tháng có phiếu *Nhập tồn ban đầu* | `test_kho_bao_cao::test_kb03_xuat_nhap_ton_theo_ky` | đạt | NHAP_DAU trong kỳ ra cột đầu kỳ |
| NT-71 | Danh sách phiếu: lọc trạng thái *đã hủy*; tìm theo số hóa đơn | `test_kho_phieu_nhap::test_loc_danh_sach_theo_loai_trang_thai_kho_ngay_va_tu_khoa`<br>`test_kho_phieu_nhap_xuat::test_danh_sach_phieu_co_lien_ket_phieu_huy_nguoi_lap_va_tong_tien` | một phần | Tìm theo số hóa đơn và tổng tiền có; lọc trạng thái đã hủy và số dòng chưa assert |
| NT-72 | Tồn theo lô: lọc hết hạn trong 30 ngày tới | — | chưa có bài | Chức năng có (KB05 lọc hạn dùng, xếp hạn gần trước) nhưng chưa có bài số liệu |
| NT-73 | Đề xuất đặt: mức tối thiểu 500, tồn 120, đang đặt 0, lượng đặt tối thiểu 1.000 | `test_bao_cao_kho_cum_d_cr810::test_kb06_can_dat_them_dung_vi_du_o_kho_vat_ly_va_kho_tong` | đạt | Cùng luật làm tròn theo lượng đặt tối thiểu, số khác ví dụ |
| NT-74 | Đề xuất đặt: mức tối thiểu 5.000, tồn 1.200, đang đặt 1.000, lượng đặt tối thiểu 1.500 | `test_bao_cao_kho_cum_d_cr810::test_kb06_can_dat_them_dung_vi_du_o_kho_vat_ly_va_kho_tong` | đạt | Đúng luật trừ hàng đang đặt rồi làm tròn bội 1.500 |
| NT-75 | Tuổi tồn: dòng tồn giá trị 10 triệu, nhập cuối cách 6 tháng, tỷ lệ 1 % một tháng | `test_kho_bao_cao::test_kb07_tuoi_ton_nhom_va_chi_phi_luu_kho` | đạt | Công thức chi phí lưu kho có kiểm; vế giá trị tồn không đổi chưa assert |
| NT-76 | Tồn tại nơi gia công: lọc một nơi gia công | `test_kho_bao_cao::test_kb08_ton_tai_noi_gia_cong_theo_tinh_trang_va_theo_ma` | một phần | Tách theo nơi gia công và thương hiệu có; lọc một nơi gia công chưa kiểm |
| NT-77 | So với đơn mua hàng: lần giao đã nhận, chưa lập phiếu nhập | `test_kho_bao_cao::test_kb12_so_phieu_nhap_voi_don_mua_hang` | đạt | Nay kho bật sổ tự lập phiếu nhập khi nhận hàng, lệch này chỉ còn khi đồng bộ treo |
| NT-78 | So với đơn mua hàng: sửa số lượng đơn sau khi phiếu nhập đã xác nhận | `test_kho_bao_cao::test_kb12_so_phieu_nhap_voi_don_mua_hang` | lỗi thời | LỖI THỜI: sửa số nhận trên ĐMH nay tự sinh phiếu bù (po_receipt_sync), không còn để lệch *số lượng khác* |
| NT-79 | Sổ tổng: chuyển 500 từ kho con A sang kho hàng đi đường, rồi 495 sang kho con B | `test_kho_bao_cao::test_kb13_so_tong_kho_tong_va_dong_kiem`<br>`test_chuyen_hai_buoc_cr810::test_gui_roi_nhan_du_kho_tong_khong_doi` | đạt | KB13 kiểm bằng chuyển một bước kiểu cũ; ca 500 rồi 495 còn 5 chỉ có ở bài chuyển hai bước |

### M. Quyền và che giá

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-80 | Người không có quyền xác nhận bấm xác nhận, kể cả gọi API thẳng | `test_kho_phieu_nhap::test_nt80_thieu_quyen_thi_bi_tu_choi_tung_hanh_dong`<br>`test_kho_phieu_nhap_xuat::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` | đỏ | bài `test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` treo quá 120 giây ở dòng 472 (hủy phiếu nhập theo ngày gốc, ca phải ra 400 *Ghi lùi làm tồn âm*), chạy riêng vẫn treo |
| NT-81 | Người không có quyền xem giá mở tồn kho, sổ giao dịch, xuất Excel | `test_kho_bao_cao::test_kb02_so_giao_dich_ton_sau_tinh_tu_dau_ky_va_dong_loc_khong_lam_lech`<br>`test_kho_ton_va_loai::test_ton_kho_pham_vi_cong_ty_va_che_gia_theo_cong_ty`<br>`test_kho_bao_cao::test_xep_trang_va_xuat_excel_dung_bo_loc` | đạt | Che giá có assert; vế không xếp được theo cột giá chỉ assert mã 200 |
| NT-82 | Người công ty A mở danh sách phiếu; gõ id phiếu của công ty B vào đường dẫn | `test_kho_phieu_nhap::test_nt82_nguoi_cong_ty_a_khong_thay_phieu_cong_ty_b_o_danh_sach_lan_theo_id`<br>`test_kho_phieu_nhap_xuat::test_nt82_xac_nhan_va_huy_phieu_cua_cong_ty_khac_tra_khong_tim_thay` | đạt |  |
| NT-83 | Xác nhận, hủy, chốt sổ tháng, mở lại | — | chưa có bài | Xác nhận, hủy có ghi nhật ký trong mã nhưng chưa có bài; chốt sổ và mở lại tháng chưa có chức năng |

### N. Sống cạnh sổ cũ của Thu mua

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-84 | Nhận hàng trên đơn mua hàng vào kho đã bật cờ sổ mới | — | lỗi thời | LỖI THỜI: kho bật sổ nay tự lập và xác nhận phiếu nhập khi nhận hàng (test_dong_bo_dmh_sang_kho_cr810 kiểm điều ngược lại) |
| NT-85 | Mở màn tồn của Thu mua cho kho đã bật cờ; xem tổng giá trị tồn ở trang chủ | — | chưa có chức năng | CHƯA LÀM: trang chủ vẫn cộng mọi dòng tồn sổ cũ, không có dòng chú *xem ở sổ kho sản xuất* |

### P. Nhiều người thao tác cùng lúc (thử trên MySQL)

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-86 | Hai người bấm xác nhận cùng một phiếu | `test_kho_gia_va_ton_am::test_phieu_da_xac_nhan_khong_xac_nhan_lai_duoc` | một phần | Chỉ kiểm tuần tự trên SQLite; bài MySQL chỉ có ca nhận hàng chuyển hai bước |
| NT-87 | Hai phiếu xuất khác nhau cùng một dòng tồn, tổng vượt tồn, xác nhận cùng lúc | `test_chuyen_hai_buoc_dong_thoi_cr810_mysql::test_c1_hai_nguoi_nhan_cung_chuyen_co_cau_doc_truoc_khoa_hai_chuyen_chung_dong_ton` | chưa có bài | Ca tương tự qua nhận hàng; chưa có ca hai phiếu xuất cùng lúc trên MySQL; bài MySQL bỏ qua khi không đặt `CR810_MYSQL=1` |
| NT-88 | Hai phiếu nhập đầu tiên của cùng một dòng tồn mới, xác nhận cùng lúc | `test_ghi_nhan_noi_bo_cr810::test_ghi_nhan_noi_bo_trung_dong_ton_thi_lap_lai_ca_phieu` | một phần | Giả lập va chạm trên SQLite; chưa có bài MySQL |
| NT-89 | Hai người xác nhận hai phiếu nhập của cùng công ty cùng lúc | `test_chuyen_hai_buoc_dong_thoi_cr810_mysql::test_k1_hai_chuyen_khac_nhau_nhan_cung_luc_deu_duoc`<br>`test_kho_gia_va_ton_am::test_nt101_nt102_so_phieu_giu_nguyen_tu_luc_tao_toi_luc_xac_nhan` | một phần | Số phiếu theo id nên không trùng; chưa có ca hai phiếu nhập cùng công ty cùng lúc; bài MySQL bỏ qua khi không đặt `CR810_MYSQL=1` |

### A. Danh mục kho và kho tổng

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-90 | Đặt kho A làm cha của kho B, rồi đặt kho B làm cha của kho A | `test_kho_danh_muc::test_nt03_co_ky_thuat_va_kho_cha_gui_len_bi_bo_qua` | lỗi thời | LỖI THỜI: cây ba cấp cố định, API bỏ qua kho cha gửi lên nên không tạo được vòng lặp; bài kiểm việc bỏ qua |
| NT-91 | Bật cờ kho tổng cho một kho đã có phiếu | `test_kho_danh_muc::test_nt91_kho_da_co_phieu_khong_thanh_kho_tong_va_khong_tat_so_moi_khi_co_dong_so` | đạt |  |

### C. Phiếu nhập

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-92 | Xác nhận phiếu *Nhập tồn ban đầu* thứ hai cho cùng kho, cùng công ty | `test_kho_phieu_nhap_xuat::test_nt92_moi_kho_va_cong_ty_chi_mot_phieu_nhap_ton_ban_dau` | đạt |  |
| NT-93 | Nhập 20 cuộn, hệ số 5.000 cái một cuộn, giá 1.500.000 một cuộn | `test_kho_phieu_nhap_xuat::test_nt93_don_vi_giao_dich_20_cuon_he_so_5000` | đạt |  |
| NT-94 | Dòng nhập có số yêu cầu 1.000, số thực 990 | `test_kho_phieu_nhap_xuat::test_nt94_so_yeu_cau_va_so_thuc_nhap` | đạt |  |

### D. Phiếu xuất

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-95 | Xuất trả nhà cung cấp nhiều hơn tổng đã nhập của lần giao | `test_kho_phieu_nhap_xuat::test_nt23_nt95_tra_nha_cung_cap_theo_lan_giao_roi_nhap_lai` | đạt |  |
| NT-96 | Xuất cho tặng không ghi người nhận | `test_kho_phieu_nhap_xuat::test_nt19_nt96_xuat_cho_tang_he_thong_dien_gia_binh_quan_va_canh_bao_thieu_nguoi_nhan` | đạt |  |

### E. Phiếu chuyển

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-97 | Gửi 500 từ kho A vào kho hàng đi đường, ghi kho đích B; rồi nhận 495 ở kho B, trỏ phiếu gửi | `test_chuyen_hai_buoc_cr810::test_dung_duoc_loi_hao_hut_con_di_hai_chuyen_cung_dong_ton_khac_gia`<br>`test_chuyen_hai_buoc_cr810::test_gui_roi_nhan_du_kho_tong_khong_doi` | đạt | Gửi kèm kho đến, nhận một phần, số còn phải nhận đều kiểm; số khác 500/495 |
| NT-98 | Nhận thêm 10 cho cùng chuyến (vượt số đã gửi); hoặc chuyển ra khỏi kho đi đường mà không trỏ phiếu gửi | `test_chuyen_hai_buoc_cr810::test_nhan_vuot_bi_chan_thieu_bat_chon_cach`<br>`test_chuyen_hai_buoc_cr810::test_lap_tay_sao_chep_ra_khoi_dang_van_chuyen_bi_chan` | đạt | Luật 23; phiếu lập tay ra khỏi Đang vận chuyển bị chặn lúc lập |

### F. Phiếu điều chỉnh và phiếu hủy

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-99 | Như NT-31 nhưng hàng đã xuất hết | `test_kho_phieu_nhap_xuat::test_nt31_nt32_nt99_dieu_chinh_gia_tri_chia_phan_con_ton_va_phan_da_xuat`<br>`test_kho_ra_soat_tinh_tien::test_nt31_nt99_dieu_chinh_gia_tri_chia_ton_va_chi_phi` | đạt |  |
| NT-100 | Hủy phiếu không ghi lý do | `test_kho_phieu_nhap_xuat::test_nt33_nt34_nt35_huy_phieu_xuat_roi_khong_huy_lai_duoc` | đạt |  |

### I. Số phiếu, bán nội bộ, người xác nhận

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-101 | Tạo một phiếu nhập nháp rồi xác nhận | `test_kho_gia_va_ton_am::test_nt101_nt102_so_phieu_giu_nguyen_tu_luc_tao_toi_luc_xac_nhan` | đạt |  |
| NT-102 | Công ty A và công ty B cùng xác nhận phiếu nhập | `test_kho_gia_va_ton_am::test_nt101_nt102_so_phieu_giu_nguyen_tu_luc_tao_toi_luc_xac_nhan` | đạt |  |
| NT-103 | Công ty A xuất bán nội bộ 2.000 cái cho công ty B, giá bán 2.200; công ty B lập phiếu nhập mua nội bộ trỏ phiếu đó | — | chưa có chức năng | CHƯA LÀM luật 22 (cặp phiếu nội bộ): phiếu nhập mua nội bộ vẫn gõ tay số và giá |
| NT-104 | Phiếu nhập mua nội bộ thứ hai trỏ cùng phiếu xuất; hoặc sửa số lượng khác phiếu xuất (API) | — | chưa có chức năng | CHƯA LÀM luật 22 |
| NT-105 | Người lập tự xác nhận phiếu điều chỉnh do mình lập (luật 21 đang bật) | `test_kho_phieu_nhap_xuat::test_nt105_nguoi_lap_khong_tu_xac_nhan_phieu_dieu_chinh_va_xuat_huy` | đạt |  |
| NT-106 | Gọi đường *xem trước* cho một phiếu xuất quá phần đang có và một phiếu ghi lùi hợp lệ | `test_kho_phieu_nhap_xuat::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` | đỏ | bài `test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` treo quá 120 giây ở dòng 472 (hủy phiếu nhập theo ngày gốc, ca phải ra 400 *Ghi lùi làm tồn âm*), chạy riêng vẫn treo |

### K. Báo cáo

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-107 | Xuất nhập tồn của mã có cả hàng dùng được, chờ kiểm, lỗi | `test_kho_bao_cao::test_kb03_xuat_nhap_ton_theo_ky` | đạt | lỗi thời một phần; LỖI THỜI MỘT PHẦN: mặc định nay ra mọi tình trạng tách dòng riêng (plan 261216), không chỉ dùng được; vẫn không cộng lẫn |
| NT-108 | Đề xuất đặt: mức tối thiểu 500, tồn 120, lượng đặt tối thiểu 0 | `test_bao_cao_kho_cum_d_cr810::test_kb06_can_dat_them_dung_vi_du_o_kho_vat_ly_va_kho_tong` | một phần | Lượng đặt tối thiểu 0 trả 200 không lỗi; số 380 ở cột Cần đặt thêm; cột đặt theo lượng tối thiểu với 0 chưa assert |
| NT-109 | Bảng kê gửi kế toán: lọc công ty A, tháng 12 | `test_kho_bao_cao::test_kb14_bang_ke_ke_toan_phieu_huy_so_am_va_che_gia_theo_cong_ty`<br>`test_bao_cao_kho_cum_d_cr810::test_kb14_bo_phieu_chuyen_trong_cung_kho_vat_ly` | đạt | lỗi thời một phần; LỖI THỜI MỘT PHẦN: bảng kê lấy cả phiếu đã hủy và phiếu hủy số âm; xuất Excel, số HĐ, tài khoản gợi ý chưa assert |

### L. Giấy tờ in

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-110 **(tay)** | In phiếu đề nghị nhập kho, xuất kho, chuyển kho, đưa vào chi phí, xuất bán nội bộ từ phiếu đã xác nhận | `test_mau_in_phieu_kho_cr810::test_moi_loai_phieu_ra_dung_mau_mo_san`<br>`test_mau_in_phieu_kho_cr810::test_dau_trang_cong_ty_cua_phieu_khong_co_thuong_hieu`<br>`stock-doc-print-page.test (frontend)` | một phần | Kịch bản tay; bài máy phủ từng phần (mẫu, đầu trang, tiền bằng chữ); còn phải thử tay |
| NT-111 | In một phiếu xuất còn nháp | `test_mau_in_phieu_kho_cr810::test_phieu_nhap_thu_cong_nhap_nhap_so_thuc_de_trong`<br>`stock-doc-print-page.test`<br>`apply-stock-print-mode.test (frontend)` | đạt | Dấu NHÁP và dòng tạm tính có kiểm |
| NT-112 | Người không có quyền xem giá in phiếu xuất; in bản gửi nơi gia công | `test_mau_in_phieu_kho_cr810::test_thieu_quyen_xem_tien_khong_co_truong_tien`<br>`test_mau_in_phieu_kho_cr810::test_in_gia_mac_dinh_tat_khi_dinh_noi_gia_cong`<br>`stock-doc-print-page.test (frontend)` | đạt | Bản gửi nơi gia công mặc định tắt giá; người có quyền bật lại được |

### Q. Kiểm kê bản nhẹ trên phiếu điều chỉnh (thêm 12/12/2026)

| Mã | Làm gì (tóm tắt) | Bài kiểm phủ | Kết quả | Ghi chú |
|---|---|---|---|---|
| NT-113 | Phiếu điều chỉnh nháp, bấm *Lấy tồn sổ của kho* | `test_kho_kiem_ke_nhe::test_nt113_lay_ton_so_them_moi_dong_ton_cua_kho_kem_ton_so` | đạt |  |
| NT-114 | Bấm *Lấy tồn sổ của kho* lần hai; phiếu đã có dòng gõ tay của chai | `test_kho_kiem_ke_nhe::test_nt114_bam_lay_ton_hai_lan_khong_them_trung_dong` | đạt |  |
| NT-115 | Đếm chai 95, nhãn 50, xác nhận | `test_kho_kiem_ke_nhe::test_nt115_so_dem_thieu_tinh_chenh_am_va_giam_ton` | đạt |  |
| NT-116 | Đếm chai 110 | `test_kho_kiem_ke_nhe::test_nt116_so_dem_du_tang_ton_theo_binh_quan_hien_co` | đạt |  |
| NT-117 | Lưu đếm chai 95 (chênh −5); người khác xuất 20 cùng ngày; xác nhận | `test_kho_kiem_ke_nhe::test_nt117_phieu_khac_ghi_vao_giua_luc_luu_va_luc_xac_nhan` | đạt |  |
| NT-118 | Dòng nhãn còn trống số đếm, xác nhận | `test_kho_kiem_ke_nhe::test_nt118_dong_dem_trong_so_dem_chan_xac_nhan_neu_ro_dong` | đạt |  |
| NT-119 | Ghi lùi phiếu đếm về ngày trước một phiếu xuất, số đếm làm tồn các ngày sau âm; phiếu đếm ở tháng đã chốt sổ | `test_kho_kiem_ke_nhe::test_nt119_ghi_lui_dem_ngay_cu_lam_ton_sau_do_am_bi_chan` | đạt |  |
| NT-120 | Phiếu có cả dòng gõ chênh tay (nhãn −3) và dòng đếm (chai đếm 97) | `test_kho_kiem_ke_nhe::test_nt120_dong_go_chenh_tay_kieu_cu_van_chay_ben_dong_dem` | đạt |  |
| NT-121 | Người không có quyền xem giá lấy tồn, đếm, người khác xác nhận qua đường API | `test_kho_kiem_ke_nhe::test_nt121_duong_api_lay_ton_va_dem_xac_nhan_nguoi_thieu_quyen_gia` | đạt |  |
| NT-122 | Người chỉ có quyền xem, người sửa được phiếu mà không có quyền xem tồn, người công ty khác bấm *Lấy tồn sổ của kho* | `test_kho_kiem_ke_nhe::test_nt122_lay_ton_can_quyen_sua_va_trong_pham_vi` | đạt |  |
