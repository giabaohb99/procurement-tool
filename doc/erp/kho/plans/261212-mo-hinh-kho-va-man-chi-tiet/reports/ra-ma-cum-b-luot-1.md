# Rà mã độc lập: cụm (b) lượt 1, gán thủ kho theo kho vật lý (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `af6c3d69c` (có trong `origin/erp-v2` từ merge `7109791c6`). Cây chung đang ở `306913a91`, chưa có commit này, nên
rà và chạy kiểm trên bản `git archive origin/erp-v2` trong một container riêng (cùng ảnh `procurement-tool-api`, cùng mạng, DB local),
xong đã dọn.

Đối chiếu: plan.md mục 4.4 và mục 6, 7.2; phase-01 mục 3; `doc/erp/kho/tai-lieu-ky-thuat/api.md`; luật 1, 2, 5 đã chốt.

## 1. Kết luận

**ĐƯỢC NHẬN.** Không có lỗi chặn. Ba đường mới, chặn đường cũ ở kho con đã xếp, luật *kho mình* mới và script dời dòng gán làm đúng
luật đã chốt; bài kiểm kiểm thật luật. Có năm lỗi nhỏ (mục 3); N1 nên sửa trước khi phần A lên prod.

Về câu hỏi bỏ luật `is_defect` trên prod: **không ai mất quyền**. Nhánh `main` (prod 2.33.1, `e88686999`) chưa có bảng
`tab_warehouse_keeper`, chưa có cột `is_defect`, chưa có phân hệ `goods_receipt` (đã kiểm bằng `git grep origin/main`). Khi bao-CR-810
lên prod, migration `stock814` tạo bảng gán rỗng và `stock815` thêm `is_defect` mặc định 0, nên luật cũ cũng không cộng thêm kho nào.
Ảnh hưởng tới Thu mua trên prod: không có.

## 2. Lỗi chặn

Không có.

## 3. Lỗi nhỏ

### N1. Thủ kho gán ở kho vật lý nhận ĐMH thẳng vào kho con Hủy (và Lỗi) không qua phiếu dạng hủy

- Chỗ: `backend/app/modules/goods_receipt/receiving_service.py:224` (`allowed_warehouses` lấy mọi kho con trong *kho mình*, chỉ bỏ kho
  nhóm và kho ngừng dùng).
- Kịch bản (bài kiểm nháp, kho vật lý mẫu Nhà máy): thủ kho gán ở NM, mở ĐMH về NM1, chọn kho NMH (Hủy, `sub_kind` 5) rồi ghi lần nhận:
  200, phiếu nhập PN00005 vào sổ. Plan mục 4.1 bắt mọi lần đưa hàng vào Lỗi hoặc Hủy đi bằng phiếu chuyển dạng hủy có lý do; mục 4.4
  chỉ cho đổi sang Chờ kiểm, Lỗi lúc nhận.
- Vì sao không chặn: chỗ hở có từ trước (người có phạm vi ghi `goods_receipt` rộng chọn được mọi kho; gán ở kho vật lý qua đường cũ, như
  màn phần B đang làm, cũng đã thấy đủ kho con). Cụm b làm nó thành đường thường của thủ kho.
- Gợi ý: lọc kho nhận theo loại kho con (Dùng được, Chờ kiểm, Lỗi; Hủy và Giữ hộ không nhận ĐMH), làm cùng cụm *nhận có phần lỗi*
  (plan mục 4.3, máy tự lập phiếu chuyển dạng hủy cho phần lỗi). Thêm một bài kiểm: chọn kho con Hủy thì 400.

### N2. Đường cũ còn gán được vào Kho cảng, Kho tổng; câu báo ở kho con Kho cảng dẫn tới chỗ bị chặn

- Chỗ: `backend/app/modules/catalog/keeper_controller.py:38` (`_site_parent` chỉ chặn kho con có cha là kho vật lý).
- Kịch bản: `POST /api/warehouses/{KHOCANG}/keepers` trả 201, `POST /api/warehouses/{KHOTONG}/keepers` trả 201; đường mới trên
  Kho cảng trả 400. Gán vào kho con của Kho cảng bằng đường cũ thì nhận câu *Gán thủ kho ở kho vật lý Kho cảng (KHOCANG)*, nhưng đường
  mới lại báo *Kho hệ thống do máy tạo: không sửa, không xóa* (`warehouse_admin.py:161`), câu nói về sửa / xóa kho, không nói về gán
  thủ kho.
- Gợi ý: đường cũ chặn thêm kho cấp 0 và kho hệ thống (cùng câu với đường mới); đường mới dùng câu riêng, ví dụ *Kho hệ thống không gán
  thủ kho*. Nếu hàng nhập khẩu ở Kho cảng cần người nhận theo dòng gán thì cần chủ dự án chốt ai nhận ở Kho cảng.

### N3. Script: gộp ghi chú cắt ngầm ở 255 ký tự, không ghi nhật ký, cờ khác script anh em

- Chỗ: `backend/app/modules/catalog/keeper_service.py:111-112`; `backend/scripts/kho_doi_thu_kho.py:20, 25`.
- Kịch bản: ba dòng gán cùng người ở NM1, NML, NMQ, ghi chú 200 ký tự mỗi dòng: gộp còn một dòng, ghi chú bị cắt còn 255, bản in không
  báo. Script ghi `updated_by = 1` nhưng không gọi `record(...)` như đường gán / gỡ. Script xếp kho cùng đợt (`kho_ba_cap_ghi.py`) dùng
  `--apply`, script này dùng `--ghi`.
- Gợi ý: bản in báo dòng nào bị cắt ghi chú; ghi một dòng nhật ký `warehouse` cho mỗi dòng dời / gộp; thống nhất tên cờ. Bản in nên có
  tên người và tên kho, không chỉ id, để chủ dự án duyệt.

### N4. Bài nhận hàng cũ dựng kho Lỗi làm kho con của kho HL (cấu trúc không có thật)

- Chỗ: `test/backend/test_nhan_hang_ghi_lan_nhan_cr810.py:82`, `test/backend/test_nhan_hang_o_loc_va_don_vi_cr810.py:21`.
- Hai bài vẫn canh đúng điều cũ (vào kho lỗi ĐMH cộng đủ, kho lần giao giữ nguyên; ô lọc *kho của tôi* có kho lỗi), không bị yếu đi, vì
  dòng hàng có `warehouse_code` nên không đi qua `normal_warehouse_of`. Nhưng HL cấp 2 có con cấp 2 thì không phải mô hình cũ (anh em
  dưới kho tổng) cũng không phải mô hình mới (anh em dưới kho vật lý); nếu sau này lần giao trống kho thì `normal_warehouse_of(HL-L)` trả
  chính HL-L chứ không phải HL.
- Gợi ý: dựng HL, HL-L là hai kho con cấp 2 dưới một kho vật lý cấp 1 (như `test_thu_kho_kho_vat_ly_cr810.py`).

### N5. Tài liệu ghi sai ảnh hưởng prod; bài kiểm còn thiếu vài ca nhỏ

- `phase-01-chia-viec-va-api.md` mục cụm (b) lượt 1 ghi *dữ liệu prod chưa xếp sẽ thôi thấy kho lỗi anh em*: prod chưa có bảng gán
  và cờ lỗi (mục 1), nên câu đúng là *không ảnh hưởng prod*.
- Bài kiểm chưa có: `GET` đường mới thiếu `role.read` (403); gán đường mới có `company_id` và tài khoản ngưng (đi chung
  `keeper_service.add_keeper`, đã có bài ở `test_gan_thu_kho_cr810.py` cho đường cũ); `GET` / `DELETE` đường cũ trên kho con đã xếp
  vẫn được (dọn dòng gán cũ).
- `test_dong_gan_o_kho_con_tinh_len_ca_kho_vat_ly` phần *kho cũ chưa xếp* dùng kho HL không cha, nên không chứng minh việc bỏ kho lỗi
  anh em; ca đó đã có ở `test_nhan_hang_theo_kho_cr810.py` (HL-L anh em dưới TONG không còn tính), đủ.

## 4. Soi theo yêu cầu

| Điểm | Kết quả |
|---|---|
| Lọc theo công ty / phạm vi của người gọi | Không lọc, giống đường cũ. `role` và `warehouse` khai `PUBLIC` ở `scoping.py`; `role` nằm trong `_SYS_ENTITIES` của `seed.py` (chỉ quản trị hệ thống). Quản trị *công ty A* không có `role.write` theo seed, nên không có lối gán chéo công ty mới. Ai có `role.write` thì vốn đã cấp được mọi vai trò, gán thủ kho không mở thêm quyền |
| Lấy một dòng theo id qua `get_scoped` | Không; đi `warehouse_admin.load_site` (`db.get` + kiểm cấp 1). `warehouse` là `PUBLIC` nên `get_scoped` cũng không lọc gì; `test_pham_vi_duong_vong` xanh (không thêm `db.get` vào controller) |
| `keeper_id` của kho vật lý khác | `remove_keeper` lọc `warehouse_id IN (kho vật lý, các kho con của nó)`: 404. Bài kiểm có ca Kho cảng |
| Kho chưa xếp gán như cũ | Đúng: `_site_parent` chỉ chặn kho cấp 2 có cha cấp 1. Bài nháp: kho A cấp 2 có cha G cấp 2 (nhóm cũ) gán đường cũ: 201. Màn v1 `frontend/` không có màn gán thủ kho; màn v2 phần B đang gọi đường cũ với id kho vật lý, vẫn chạy |
| Bỏ luật `is_defect` | Bài nháp: G nhóm cũ, A thường, A' lỗi anh em, gán A: *kho mình* chỉ còn A (luật cũ có cả A'). Trên prod không có ca này (mục 1). Trên dữ liệu đã xếp, gán ở kho vật lý thấy mọi kho con nên kho Lỗi vẫn thấy |
| Dòng gán cũ ở kho con | `keeper_root` tính lên kho vật lý cha, giữ công ty của dòng (bài nháp: dòng có công ty IDA ở NML, hỏi công ty ABA ra rỗng, hỏi IDA có NM) |
| Script chỉ in trên DB local | Chạy hai lần: *Tổng: 0 dòng ở kho con; 0 dời, 0 gộp. Chỉ in.* DB local đã xếp kho nhưng chưa có dòng gán nào nên không có việc |
| Gộp trùng | Bài kiểm của commit và bài nháp ba dòng cùng người: dòng đầu dời, hai dòng sau gộp vào dòng đầu, còn một dòng ở kho vật lý; khác công ty giữ dòng riêng; kho chưa xếp không đụng |
| Chạy hai lần | Sau khi ghi, `plan_keeper_moves` trả rỗng (bài kiểm của commit và bài nháp) |
| Chặn chạy nhầm trên prod | Không có chặn kỹ thuật theo môi trường; chặn bằng mặc định chỉ in và câu trong docstring, cùng cách `kho_ba_cap_ghi.py`. Trên prod hiện tại script dừng ở truy vấn đầu vì chưa có cột `level`, không ghi gì. Chấp nhận được |

## 5. Đóng vai

**Quản lý kho gán thủ kho.** Mở chi tiết kho vật lý, nhóm Thủ kho, bấm Gán: chọn người, công ty (trống là mọi công ty), ghi chú. Đường
mới trả danh sách gồm cả dòng gán cũ còn ở kho con, có cột `warehouse_name` để biết dòng đó nằm ở kho con nào, gỡ được ngay tại đây.
Luồng rõ. Hai chỗ chưa tới: màn v2 vẫn gọi đường cũ (việc của giao diện, `use-site-keepers.ts` đã ghi chỗ đổi), nên dòng gán cũ ở kho
con chưa hiện trên màn; Kho cảng không gán được và câu báo nói về *sửa, xóa* (N2).

**Thủ kho mở màn Nhận hàng theo ĐMH.** Gán ở kho con Lỗi NML: thấy ĐMH về NM1, không thấy ĐMH kho khác (404), ô *kho nhận* có đủ bảy
kho con NM1..NMQ, không có chính kho vật lý; ghi lần nhận vào NM1 được. ĐMH cũ ghi thẳng mã kho vật lý NM cũng hiện và nhận vào NM1
được. Chỗ dễ nhầm: ô kho nhận có cả kho con Hủy và nhận được vào đó (N1); bảy mã kho con chỉ khác chữ cuối, nên ô chọn cần hiện tên
kho con kèm mã.

## 6. Điểm đạt

- `keeper_service.py` gom phần chung của hai đường, không chép mã; kiểm tài khoản, công ty, trùng (409) như cũ; nhật ký ghi vào kho được
  gán.
- `keeper_root` gọn, chỉ lên một bậc khi đúng cặp cấp 2 có cha cấp 1; kho cũ chưa xếp, kho vật lý, Kho tổng giữ nguyên.
- `plan_keeper_moves` / `apply_keeper_moves` tách *xem* và *ghi*, ghi một giao dịch, có `flush` từng bước nên khóa duy nhất
  (`warehouse_id, user_id, company_key`) không vướng.
- api.md cập nhật đủ ba đường mới, câu 400 của đường cũ, luật kho mình và script.
- Bài `test_thu_kho_kho_vat_ly_cr810.py` kiểm thật luật: quyền 403 / 409 / 400 / 404, đường cũ 400 có tên kho vật lý, tập kho mình đúng
  từng id, ca nhận hàng đi qua API màn thật, script có cả dời, gộp, khác công ty, kho chưa xếp và chạy lại.

## 7. Kết quả chạy kiểm

Trên bản `origin/erp-v2` (container riêng, SQLite của bộ kiểm):

| Lệnh | Kết quả |
|---|---|
| `test_thu_kho_kho_vat_ly_cr810.py` + ba bài nhận hàng bị đổi (`theo_kho`, `ghi_lan_nhan`, `o_loc_va_don_vi`) | 27 đạt |
| Tám tệp có dòng gán thủ kho (thêm `test_gan_thu_kho_cr810.py`, `khong_lo_gia`, `lan_giao`, `sua_sau_ra`) | 52 đạt |
| `test_kho_ba_cap_cr810.py`, `test_kho_danh_muc.py` (đổi tên `ensure_editable_site`) | 41 đạt |
| Bài canh: `test_pham_vi_khai_du_b07`, `test_pham_vi_luat_bat_bien`, `test_dong_bo_giao_dien_v2`, `test_bo_ma_hanh_dong_cr358`, `test_canh_do_dai_o_chu_cr538`, `test_pham_vi_duong_vong`, `test_trang_tai_lieu_api` | 196 đạt, 4 bỏ qua |
| `scripts/kho_doi_thu_kho.py` chỉ in trên DB local, hai lần | 0 dòng, 0 dời, 0 gộp; không ghi |
| Bài nháp của lượt rà (không đưa vào repo): kho lỗi anh em kiểu cũ, ba dòng trùng và ghi chú dài, ĐMH ghi mã kho vật lý, dòng gán có công ty ở kho con, nhận vào từng loại kho con, đường cũ trên Kho cảng / Kho tổng | Kết quả dùng ở mục 3, 4, 5 |
