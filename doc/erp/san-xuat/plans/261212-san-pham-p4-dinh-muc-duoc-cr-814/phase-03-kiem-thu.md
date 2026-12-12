# Phase 03. Kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 12/12/2026 | anh Được (NSU231) | Nháp — đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) | duoc-CR-814-san-pham-p4-dinh-muc |

Thuộc [kế hoạch P4](plan.md). Dòng nghiệm thu theo [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md). P4 không có màn nên không có kịch bản
dùng thử của phòng.

| Ký hiệu | Nơi chạy |
|---|---|
| (S) | pytest SQLite, fixture `fk_db` bật khóa ngoài (`san_pham_p1_factory_cr809.py`) cộng tệp dựng dữ liệu `san_pham_p4_factory_cr814.py`. Không chứng minh được: khóa tên, đọc khóa, khóa ngoài thêm bằng `ALTER`, so chữ không phân biệt hoa thường; (S) đạt **không** tính là xong các phần đó |
| (M-T) | `TestClient` của ứng dụng nối MySQL 8 thật (database tạm `sp_p4_<ngày>` hoặc `rv_*` chép từ `prod_snap`, xóa sau). Mỗi yêu cầu đi qua bước xác thực nên phiên **đã đọc dữ liệu trước khi chờ khóa tên**: cách duy nhất bắt lỗi đọc ảnh chụp cũ |
| (M-W) | `kiem_san_pham_p4_mysql.py write --db sp_p4_<ngày>`: dựng dữ liệu tổng hợp, migration lên / lùi / lên, chèn thẳng SQL. Chỉ nhận tên bắt đầu `sp_p4_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị từ chối trước khi mở kết nối |
| (M-R) | `kiem_san_pham_p4_mysql.py measure --db <tên>`: chỉ đọc, phiên `READ ONLY`, hàm gọi với `lock=False`, chỉ in thời gian và số đếm. Chạy được trên `sp_thu` (4.534 bản, 24.615 dòng nạp thật 10/12, không có `alembic_version`): **chỉ đo hình dạng truy vấn**, không chứng minh migration |

Dữ liệu trong bài kiểm là **giả**: mã có số 9 của `03-truy-xuat.py` (HH9036, HH9050, BTPR9001, CHT9001, NAP9001, NHG9036, THC9001, NLT9001, NLT9002,
PPT9001), nơi gia công *Nơi gia công A (giả)*, *B (giả)*, *C (giả)*; không chép mã, tên, nơi gia công nào của sheet thật hay của khối `boms` trong tệp mẫu.

## 1. Dữ liệu dựng sẵn (`san_pham_p4_factory_cr814.py`)

| Thứ | Dựng |
|---|---|
| Đơn vị | Chai, Cái (đếm / đóng gói, `must_be_whole`); ML (gốc), Lít (1.000); Gram (gốc), Kg (1.000), Tấn (1.000.000) |
| Mã | HH9036 (thành phẩm, Chai), BTPR9001 (bán thành phẩm, Kg), CHT9001, NAP9001, NHG9036, THC9001 (vật tư, Cái), NLT9001, NLT9002 (nguyên liệu, Kg), PPT9001 (phí, Kg, `is_stock_item` sai) |
| Bản mẫu 6.7 | `BDM_HH9036_01`: nơi làm A, thùng 20, 1 Chai, hiệu lực, mặc định; dòng: ruột BTPR9001 1 Lít · CHT9001 1 · NAP9001 1 · NHG9036 1 (vai 3) · NHG9036 1 theo thùng (vai 4) · THC9001 1 theo thùng. `BDM_BTPR9001_01`: dùng chung, 1.000 Kg, tỷ trọng 1,05, hiệu lực, mặc định; dòng: NLT9001 52,6 Kg bên mình lo · NLT9002 947,4 Kg nơi gia công lo · PPT9001 1.000 Kg (vai 11) |
| Bản mẫu 6.5 | HH9050: `_01` (A, thùng 20, hết hiệu lực), `_02` (B, thùng 24, hiệu lực, mặc định), `_03` (thay `_01`, A, hiệu lực, mặc định) |

Bộ dựng có hai lối: qua **service** (dùng cho ca luật ghi) và chèn **ORM thẳng** (chỉ để dựng thứ service cấm, như chuỗi 11 tầng, rồi kiểm hàm đọc).

## 2. Số mong đợi của bung lượng (C24, mục 6.7 tệp 01)

Hai ca gốc, gọi `explode_bom(BDM_HH9036_01, Q)` mọi tầng. Tầng 1 có mã cha HH9036; tầng 2 có mã cha BTPR9001.

| Thành phần (tầng, bên lo) | Q = 2.000 chai | Q = 802 chai |
|---|---|---|
| BTPR9001 (1) | 2100 Kg | 842.1 Kg |
| CHT9001 (1) | 2000 | 802 |
| NAP9001 (1) | 2000 | 802 |
| NHG9036 (1, hai vai cộng một dòng) | 2100 | **843** (802 + 40,1 = 842,1, làm tròn lên) |
| THC9001 (1) | 100 | **41** (40,1) |
| NLT9001 (2, bên mình) | 110.46 Kg | **44.294** Kg |
| NLT9002 (2, nơi gia công) | 1989.54 Kg | **797.806** Kg |
| PPT9001 (2) | 2100 Kg | 842.1 Kg |

Mười sáu ca thêm (cùng tệp `test_san_pham_p4_bung_luong_cr814.py`):

| # | Ca | Mong đợi |
|---|---|---|
| E3 | Dòng ruột ghi tỷ trọng 1,10 (thắng 1,05 của bản), Q 2.000 | BTPR9001 2200 · NLT9001 115.72 · NLT9002 2084.28 · PPT9001 2200 |
| E4 | Hao hụt nhân dồn: dòng ruột 2 %, dòng NLT9001 5 %, Q 2.000 | BTPR9001 2142 (2.040 l x 1,05) · NLT9001 **118.303** (118,30266) · NLT9002 2029.331 · PPT9001 2142 |
| E5 | Dòng không mã vai 7 *Băng keo (giả)*, 2 Cái theo thùng, Q 802 | Một dòng `component_id` trống, chữ mô tả, 81 Cái (80,2 làm tròn theo đơn vị dòng); không bung tiếp |
| E6 | Hai dòng cùng mã NHG9036, cùng bên lo, mỗi dòng 1 theo thùng, Q 802 | **81** (40,1 + 40,1 rồi mới làm tròn), không phải 82 |
| E7 | NLT9001 hai dòng: 52,6 bên mình lo, 10 nơi gia công lo, Q 2.000 | Hai dòng: 110.46 (bên mình) và 21 (nơi gia công) |
| E8 | Bản thùng 0 có dòng theo thùng | Dòng đó không ra lượng; cảnh báo `pack_qty_zero` |
| E9 | Mã đầu ra Cái, `base_qty` 3, dòng 3 Cái, Q 2 | 2 (không thành 3 vì nhiễu `Decimal` trước khi làm tròn lên) |
| E10 | `base_qty` 1.000 Kg, dòng 0,5 Kg, Q 1 Kg | 0.001 (nửa lên), không 0.000 |
| E11 | `BDM_BTPR9001` đổi `base_qty` 1 Tấn, NLT9001 52,6 Kg; gọi trên BTPR9001 với Q 2.100 Kg | 110.46 (đổi Kg sang Tấn ở bước 1) |
| E12 | Chuỗi 10 tầng (dựng ORM thẳng) bung được; chuỗi 11 tầng | 10 tầng: đủ dòng, `level` tới 10; 11 tầng: `BomTooDeep`, đường API 400 |
| E13 | `levels=1`, Q 2.000 | Chỉ năm dòng tầng 1 (không NLT, PPT); dòng BTPR9001 có `child_bom_id` = `BDM_BTPR9001_01`, `is_stock_item` đúng |
| E14 | Gọi Q 802 hai lần rồi Q 1.604 | Hai lần đều 843; Q 1.604 ra 1685 (1.604 + 80,2): hàm không giữ gì giữa hai lần gọi |
| E15 | Biên tràn (rà B2): Q 10^9, `qty` 10^12, hao hụt 100, `base_qty` 0,0001, đơn vị dòng Tấn sang thành phần Gram | `BomOverflow`, đường API 400 (không 500, không `InvalidOperation` lọt ra) |
| E16 | Hình thoi (dựng ORM thẳng): mỗi tầng hai thành phần cùng trỏ một bản tầng dưới có hai dòng, 15 tầng đôi | `BomTooLarge` trước khi vượt 5.000 dòng đầu ra; thời gian dưới 1 giây |
| E17 | Dòng ruột ghi 500 ML (không phải Lít), Q 2.000 | BTPR9001 1050 (1.000 l x 1,05); NLT9001 55.23; NLT9002 994.77; PPT9001 1050 (kiểm công thức hệ số thật của ML) |
| E18 | Ruột BTPR9001 ghi `supplied_by = 3` ở bản HH9036 | Dòng NLT9001 tầng 2 có `supplied_by` 1 nhưng `effective_supplied_by` 3 |

Bài **hợp đồng cho Kho**: `ExplodedLine` có đúng các trường ở phase-01 mục 6 (tên, kiểu); `qty` là `Decimal`; `level` bắt đầu 1 và tầng con luôn bằng tầng
cha cộng 1; `order_brand_id` được nhận mà kết quả không đổi. Đối chiếu: chép hai ca E-802, E-2000 của `03-truy-xuat.py` (hàm 2) thành bài kiểm, ra đúng số.

## 3. Ca kiểm theo dòng nghiệm thu

| Dòng | Ca kiểm | Tệp | Nơi |
|---|---|---|---|
| C7 | Dòng trống cả mã lẫn mô tả: 400. Thành phần đã ngưng khi đặt mới: 400; dòng cũ trỏ thành phần nay đã ngưng gửi lại nguyên: 200 kèm cảnh báo `component_inactive`. Mã được làm ra đã ngưng khi lập bản: 400 | `test_san_pham_p4_ghi_va_vong_doi_cr814.py`, `test_san_pham_p4_api_ghi_cr814.py` | S |
| C8 | Vòng trực tiếp (mã chứa chính nó); A chứa B chứa A; vòng qua ba tầng; vòng chỉ đi qua một bản **không mặc định** của B; vòng qua **bản nháp** của B; vòng mà nếu chỉ xét bản mặc định thì không thấy: bị chặn ngay lúc lưu dòng (vì xét mọi bản chưa hết hiệu lực), đặt mặc định và lên hiệu lực vẫn gọi kiểm lại (đếm lời gọi); bản **hết hiệu lực** của B chứa A: không tính, lưu được. Câu lỗi nêu chuỗi mã. Chuỗi 10 tầng lưu được; thêm tầng thứ 11 ở **dưới cùng** bị chặn; nối một chuỗi 6 tầng lên trên một chuỗi 5 tầng (lên + xuống = 11) bị chặn. Bài soi mã: mọi câu trong `cycle_check.py` có `with_for_update(read=True)` khi `lock=True`. Đếm truy vấn: một tầng một câu | `test_san_pham_p4_vong_lap_cr814.py` | S, M-T |
| C9 | Đặt bản thứ hai làm mặc định: bản cũ thôi mặc định, không vấp khóa duy nhất, **kể cả khi bản mới có id nhỏ hơn** (thứ tự `UPDATE` trong một lần đẩy); hai nơi làm cùng có mặc định; chèn thẳng bản mặc định thứ hai cùng bộ: cơ sở dữ liệu từ chối (S và MySQL 8.0) | `test_san_pham_p4_ghi_va_vong_doi_cr814.py` | S, M-W |
| C10 | Lập bản thay từ bản hiệu lực ra nháp có `replaces_bom_id`, chép đủ dòng; lập lần nữa trả **cùng** bản nháp; lập từ bản hết hiệu lực: 400. Lên hiệu lực: bản cũ sang 4, cờ mặc định chuyển sang; bản cũ không mặc định thì bản mới chỉ nhận cờ khi bộ chưa có mặc định. Hết hiệu lực xóa cờ, thiếu ghi chú: 400. PATCH bản hiệu lực đổi `carton_qty`: 400 nêu cột; đổi `note`, `valid_to`: 200. Bản thay đổi `processor_id`: 400. Lưu dòng bản hiệu lực: 400. Xóa nháp: được, dòng mất theo, nhật ký có từng dòng con; xóa bản đang bị ghim: 400; xóa bản hiệu lực: 400. Sửa một dòng chỉ sinh nhật ký thay đổi của dòng đó (kiểm sớm phần định mức của F8) | `test_san_pham_p4_ghi_va_vong_doi_cr814.py` | S |
| C10b (rà N7) | Lập bản thay từ bản trạng thái 1 hay 2: 400. Cho hết hiệu lực bản cũ khi đã có bản thay nháp, rồi lên hiệu lực bản thay: cờ mặc định sang bản mới (bộ không còn mặc định). Chèn thẳng bản thứ hai cùng `replaces_bom_id`: cơ sở dữ liệu từ chối (A7). Mã sinh trùng một mã gõ tay đã có (`BDM_HH9036_02` gõ cho mã khác): bản mới nhận `_03`; 20 lần trùng liền: 409. Gõ tay `BDM_x` rồi `bdm_X`: 400 (S bằng so không phân biệt hoa thường; M-T trên MySQL) | `test_san_pham_p4_ghi_va_vong_doi_cr814.py` | S, M-W, M-T |
| C11 | `POST /explode` `qty` 0, âm, 10^9 + 1: 422; `levels` 0 hay 11: 422; thiếu `bom.read`: 403. `qty` âm, 0: 422; `qty` trống ở dòng có mã: 400; trống ở dòng nơi gia công lo không mã: 200; hao hụt 150: 422; `base_qty` 0: 422; `NaN`: 422; bản thuế thiếu công ty: 400; bản nội bộ có công ty: 400; `valid_to` trước `valid_from`: 400; 201 dòng: 422 | `test_san_pham_p4_ghi_va_vong_doi_cr814.py`, `test_san_pham_p4_api_ghi_cr814.py` | S |
| C12 | Thùng 0 mà có dòng theo thùng: lưu được, cảnh báo, bung không ra lượng (E8) | `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| C13 | Nơi làm không có cờ nơi gia công khi đặt mới: 400; bản cũ có nơi làm nay mất cờ, PATCH `note`: 200. Nơi làm nhà máy riêng có dòng nơi gia công lo: cảnh báo. Mã có hồ sơ pháp lý giới hạn nơi làm A, bản ở nơi B: cảnh báo `processor_out_of_legal_scope`, vẫn 200 (luật 7: không chặn); mã không gắn tên pháp lý: không cảnh báo | `test_san_pham_p4_ghi_va_vong_doi_cr814.py`, `test_san_pham_p4_api_ghi_cr814.py`, `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| C14 | Ghim bản của mã khác: 400; ghim bản nháp: 400; dòng cũ ghim bản nay đã hết hiệu lực gửi lại: 200 kèm cảnh báo `pinned_bom_retired`. `same_as_product_id` trỏ mã mà dòng ruột của nó trỏ tiếp: 400; mã đang là đích của mã khác lại trỏ đi: 400; trỏ chính mình: 400; đặt ở dòng không phải vai 8 hay dòng có mã: 400 | `test_san_pham_p4_ghi_va_vong_doi_cr814.py`, `test_san_pham_p4_api_ghi_cr814.py` | S |
| C15 | `base_unit_id` khác nhóm đơn vị tồn của mã: 400; mã trống đơn vị không gửi `base_unit_id`: 400; mã trống đơn vị có gửi: 200 kèm `product_no_stock_unit`. Dòng Lít, thành phần tồn Kg, bản thành phần có tỷ trọng: không cảnh báo; không ai có tỷ trọng: `missing_density`; dòng Cái mà thành phần tồn Kg: `unit_category_mismatch`; thành phần trống đơn vị: `component_no_stock_unit` | `test_san_pham_p4_ghi_va_vong_doi_cr814.py`, `test_san_pham_p4_api_ghi_cr814.py`, `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| C16 | Chai cổ 45 với nắp cổ 47 (lựa chọn giả của P2): `neck_mismatch`; thùng `so_chai_mot_thung` 24 với `carton_qty` 20: `carton_count_mismatch`; thiếu giá trị: không cảnh báo | `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| C23 | HH9050 chế độ `exact`: nơi A ra `_03`, nơi B ra `_02`, nơi C (không có bản dùng chung) ra *không có* kèm lý do; ghim `_01` với nơi B ra `_03` theo chuỗi; ghim `_01` khi chuỗi đứt (bản thay đã hết hiệu lực không ai thay) ra cảnh báo rồi bước 2. Chế độ `card`: hai bản mặc định ra `candidates` [`_02`, `_03`] xếp `version_no`, `bom_id` trống; một bản thì lấy bản đó. BTPR9001 nơi A (chỉ có bản dùng chung) ra bản dùng chung; có thêm bản mặc định riêng nơi A thì bung tầng dưới của HH9036 (nơi A) lấy bản riêng (nơi làm của bản cha). Bản thuế công ty X: `purpose=2, company_id=X` ra nó; `purpose=1` không. `pick_boms` 200 mã: một truy vấn. Đối chiếu bảy tình huống C-01 đến C-07 của `03-truy-xuat.py` | `test_san_pham_p4_chon_ban_cr814.py` | S |
| C24 | Mục 2 của tệp này | `test_san_pham_p4_bung_luong_cr814.py` | S, M-T (hai ca gốc qua đường API) |
| C1 (phần định mức) | Có bật khóa ngoài: xóa mã là mã được làm ra của một bản **nháp**, là thành phần, là mã cùng ruột, qua **cả năm đường** (nút, xóa nhiều, CSV hạ xuống ngưng, Excel xóa dòng, hoàn tác lô): bị chặn, câu nói *bản định mức* / *dòng định mức*. Mã không dính định mức vẫn xóa được. Lỗi khóa ngoài lọt bộ đếm (gỡ tạm đăng ký trong bài) ở nút xóa: 400, không 500 | `test_san_pham_p4_xoa_va_bang_cr814.py` | S, M-W |
| Danh sách và tra ngược (rà N7) | `GET /api/boms`: mỗi bộ lọc một ca (`processor_id=0` là dùng chung); mọi khóa xếp khai được đều xếp được (bài *mọi khóa cột đều xếp được*), `status` theo dòng đời, ô trống xuống cuối cả hai chiều, khóa phụ `id`, khóa xếp lạ 422. `where-used`: mặc định chỉ bản hiệu lực; tùy chọn chỉ bản mặc định, nơi làm; phân trang và tổng số; thiếu `bom.read` 403 | `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| Thẻ (rà N7, quyết 17) | Không truyền nơi làm, HH9050 có hai bản mặc định: thẻ trả `candidates`, không trả dòng; truyền `bom_id`: trả bản đó. Người có `product.read` không có `legal_name.read`: có `display`, `label`, `warning`, không có `records` | `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| Gộp công ty (rà N7) | Hai công ty mỗi bên có bản thuế mặc định cùng mã: gộp trả 400 nêu bản định mức, không 500, không đổi gì | `test_san_pham_p4_xoa_va_bang_cr814.py` | S, M-W |
| E8 (phần định mức) | Xóa đơn vị là `base_unit_id` hay đơn vị dòng: 400; sửa hệ số, nhóm của đơn vị đó: 400 (`unit_rules`); xóa nhà cung cấp là nơi làm (nút, xóa nhiều): 400; xóa công ty của bản thuế: 400; hoàn tác lô Excel Đơn vị / Nhà cung cấp / Công ty có bản ghi nay bị định mức trỏ: từ chối cả lượt kèm câu nói ở đâu, không 500 | `test_san_pham_p4_xoa_va_bang_cr814.py` | S, M-W (một ca mỗi bảng cha) |
| E5 | Bộ bài kiểm cụm Giá nguyên vật liệu (`packaging_cost`) xanh; số dòng `tab_packaging_bom`, `tab_packaging_bom_part` trước và sau migration bằng nhau | bộ có sẵn; `kiem_san_pham_p4_mysql.py` | S, M-W |
| E4 | Bộ P1, P2, P3, nhập danh mục, Kho đã có không đỏ thêm (lệnh mục 5) | bộ có sẵn | S |
| F1, F2 (phần `bom`) | Bài đếm 97; BB-3 có lý do PUBLIC; BB-4 xanh **không** miễn trừ; `model_of("bom") is None`; Quản lý thu mua sau `seed` không có dòng `bom`; `admin` sau `ensure_admin_role` đủ; mỗi đường thiếu quyền 403; người chỉ có `product.read`: 403 ở `/api/boms*`, thẻ sản phẩm 200 **không có dòng**; có thêm `bom.read`: thẻ có dòng; có `legal_name.read`: thẻ có hồ sơ | `test_san_pham_p4_quyen_va_canh_cr814.py` | S |
| A3 đến A8, A14 (phần định mức) | (S) soi model: hai bảng, năm cột chuẩn, khóa ngoài và `ON DELETE` đúng, chỉ mục mục 10.2, ba cột sinh có `persisted=False`; năm bộ mã số đúng, `BomLineRole` 1 đến 5 trùng `PackagingRole`; `statuses.ts` sinh lại không lệch. Độ dài: `code` 65, `component_text` 256, `note` 501: 422; khai schema ở `test_canh_do_dai_o_chu_cr538.py`. Bài soi mã: không `query.delete()` trên hai bảng ngoài migration | `test_san_pham_p4_quyen_va_canh_cr814.py` | S, M-T (chuỗi dài hơn cột) |
| A1, A4, A5, A9, A10 | (M-W) `SHOW TABLES`, `information_schema.KEY_COLUMN_USAGE`, `SHOW INDEX` khớp mục 10.2; lên, lùi, lên trên `procurement` và bản sao `prod_snap`; chạy hai lần liền; **dừng sau bước 1** rồi chạy lại; DB dựng bằng `create_all` + `stamp` lùi được; `--autogenerate` sau khi lên không sinh dòng nào chạm hai bảng (cột sinh không trôi); **mở giao dịch giữ đọc `tab_product`** rồi chạy migration: lỗi 1205 sau khoảng 60 giây, không treo; đóng giao dịch chạy lại thì xong | `kiem_san_pham_p4_mysql.py` | M-W |
| Nhật ký | Lưu dòng có đổi: một dòng `bom_change` sau commit, không chứa lượng hay mã; gửi lại y nguyên: không dòng nào; lên hiệu lực, đặt mặc định, hết hiệu lực, lập bản thay: một dòng `bom_status`. Nhật ký yêu cầu của `PUT /api/boms/{id}/lines` không chứa giá trị khóa `lines`. Nhật ký thay đổi của một dòng sửa lượng: có dòng, không có giá trị cũ và mới của `qty`, `component_id`, `component_text`... (quyết 19); `line_role` vẫn thấy; bài đối chiếu tên cột che với model. `record` ném lỗi sau commit: yêu cầu vẫn 200, có dòng log. `test_bo_ma_hanh_dong_cr358.py` xanh |
| Bài canh flush (rà B1) | Soi mã: không `db.flush()` trần trong `app/modules/bom/` (chỉ qua `flush_or_conflict`). `flush_or_conflict` với `IntegrityError` ra 400, với `OperationalError` 1213 ra 409, phiên đã `rollback` | `test_san_pham_p4_quyen_va_canh_cr814.py` | S | `test_san_pham_p4_quyen_va_canh_cr814.py` | S |
| Số truy vấn | Làm nóng bộ nhớ đệm cấu hình và quyền **trước** phần đếm. Lưu dòng 2 và 200 dòng: cùng số truy vấn (không kể các tầng của kiểm vòng lặp); `GET /api/boms/{id}` và thẻ sản phẩm 5 và 50 dòng: cùng số; bung: số truy vấn bằng 2 cộng 2 mỗi tầng; danh sách 50 bản: cố định | `test_san_pham_p4_doc_va_canh_bao_cr814.py` | S |
| Script (M) | `write --db sp_thu` / `procurement` / `prod_snap`: thoát lỗi trước khi mở kết nối ghi; `measure`: mọi câu trong phiên `READ ONLY` (thử chèn một dòng phải lỗi 1792); `_ALLOWED` của bài P1 có tên hai tệp script | `test_san_pham_p4_quyen_va_canh_cr814.py` (phần kiểm tên, không cần MySQL); `kiem_san_pham_p4_mysql.py` | S, M-R |

## 4. Đồng thời và khóa tên (M-T, qua `TestClient`, hai luồng, mỗi luồng một phiên đã đọc người dùng và quyền trước khi vào service)

| # | Ca | Mong đợi | Đối chứng (bản thử tắt, phải **đỏ**) |
|---|---|---|---|
| 1 | Cùng lúc lưu dòng A chứa B và B chứa A | Đúng một 200, một 400 *vòng lặp*; cơ sở dữ liệu không có vòng (kiểm lại bằng `check_bom_graph`) | Tắt đọc khóa ở `cycle_check`: ra vòng lặp trong 6 vòng chạy. Tắt khóa tên: ra vòng lặp hoặc lỗi 1213 |
| 2 | Cùng lúc đặt mặc định hai bản cùng bộ | Đúng một bản mặc định, không 500 | Tắt đọc khóa bản đang mặc định: 500 vì khóa duy nhất |
| 3 | Cùng lúc lập hai bản cho một mã | `version_no` khác nhau, mã định mức khác nhau | Tắt đọc khóa `MAX`: trùng `version_no` (400 do khóa duy nhất, không 500) |
| 4 | Cùng lúc lập bản thay từ một bản hiệu lực | Cả hai nhận **cùng** id bản nháp | Tắt đọc khóa bản thay đang mở: một yêu cầu vấp khóa duy nhất `replaces_bom_id` |
| 5 | Lên hiệu lực bản thay song song với đặt mặc định một bản khác cùng bộ | Mỗi bộ tối đa một bản mặc định; không 500 | |
| 6 | Giữ khóa `<db tạm>:bom_write` bằng một kết nối khác, `BOM_LOCK_WAIT_SECONDS=1`, gọi lưu dòng | 409 sau khoảng 1 giây; cùng lúc một tiến trình nối `procurement` lưu được (tên khóa theo database, rà N2) | |
| 7 | Gây lỗi giữa lần lưu (dòng sai luật sau khi đã lấy khóa) | 400; ngay sau đó `IS_FREE_LOCK('<db tạm>:bom_write') = 1`; yêu cầu kế tiếp lưu được | |
| 8 | Xóa mã song song với lưu dòng trỏ mã đó (xóa mã không giữ khóa tên) | Hoặc xóa bị chặn, hoặc lưu ra **400** từ `flush_or_conflict`; không 500 | Thay `flush_or_conflict` bằng `flush` trần: 500 |

## 5. Lệnh chạy

```bash
docker compose exec -T api python -m pytest test/backend/test_san_pham_p4_*_cr814.py -q --timeout=120
# Canh chung và bộ đã có (chia nhóm, không quét cả test/backend):
docker compose exec -T api python -m pytest test/backend/test_pham_vi_khai_du_b07.py test/backend/test_pham_vi_luat_bat_bien.py \
  test/backend/test_pham_vi_duong_vong.py test/backend/test_canh_do_dai_o_chu_cr538.py test/backend/test_bo_ma_hanh_dong_cr358.py \
  test/backend/test_dong_bo_giao_dien_v2.py test/backend/test_quan_tri_tu_sua_quyen_cr523.py test/backend/test_quyen_xuat_nhap_cr660.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend/test_san_pham_p1_*_cr809.py test/backend/test_san_pham_p2_*_cr811.py \
  test/backend/test_san_pham_p3_*_cr812.py test/backend/test_import_catalog.py test/backend/test_kho_danh_muc.py -q --timeout=120
docker compose exec -T api python -m pytest test/backend -q --timeout=120 -k "packaging"     # cụm Giá nguyên vật liệu (E5)
docker compose exec -T api sh -c "pip install -q ruff && python -m ruff check app"
docker compose exec -T erp npm run typecheck && docker compose exec -T erp npm run lint
docker compose exec -T erp npx vitest run src/modules/system
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
```

(M): tạo database `sp_p4_<ngày>` từ `prod_snap`; `python -m scripts.kiem_san_pham_p4_mysql write --db sp_p4_<ngày>` (migration lên / lùi / lên, dữ liệu
tổng hợp, ca M-W, ca M-T mục 4); `python -m scripts.kiem_san_pham_p4_mysql measure --db sp_p4_<ngày>` rồi `measure --db sp_thu`; xóa database tạm.

## 6. Đo D4 đến D7

Dữ liệu tổng hợp (`write`): khoảng 20.000 mã, 5.000 bản, 30.000 dòng; 300 thành phẩm có chuỗi ba tầng (thành phẩm, ruột, nguyên liệu); một chai dùng ở 500
mã; một chuỗi 10 tầng. Trung vị 5 lần, đo ở tầng cơ sở dữ liệu cộng Python của hàm (không tính HTTP). `EXPLAIN` chỉ khi vượt ngưỡng.

| Dòng | Đo | Ngưỡng |
|---|---|---|
| D4 | Thẻ sản phẩm một thành phẩm có bản 5 dòng và bản 50 dòng | Số truy vấn bằng nhau; dưới 50 ms |
| D5 | `explode_bom` ba tầng cho một thành phẩm; thêm 300 bản thật liên tiếp trên `sp_thu` (tham chiếu: 2,2 ms mỗi bản ở lượt chạy thử 10/12) | Mỗi tầng hai truy vấn; dưới 100 ms một mã |
| D6 | `check_bom_graph` cho mã đầu chuỗi 10 tầng, cho chai dùng ở 500 mã (chiều lên rộng), cho một thành phẩm thật trên `sp_thu` (`lock=False`) | Dưới 100 ms |
| D7 | Tra ngược chai dùng ở 500 mã, trang đầu 50 dòng kèm tổng số | Dưới 100 ms |

Kết quả đo dán vào `reports/` của thư mục này (chỉ thời gian và số đếm, không mã thật).
