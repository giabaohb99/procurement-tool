# Phase 03: kiểm thử và đổi số

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | anh Được (NSU231) | Nháp | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Phần bài kiểm làm cùng phase 01, 02 (không chờ). Phần chạy bóng, bật dev, bật prod chờ P7b và người giữ cụm.

## 1. Bộ dựng dữ liệu song sinh

Hiện có 21 tệp trong `test/backend` đụng bảng cũ (kể cả hai bộ dựng), dựng định mức qua **một** hàm `so_gia_factory_cr784.build_bom(**fields)` (trả `PackagingBom` chưa `add`). Không
viết lại các tệp đó; thêm vào `so_gia_factory_cr784.py`:

- `mirror_packaging_boms(db)`: với mỗi `PackagingBom` trong phiên, dựng bản tương ứng ở bảng chung: mã `tab_product` (tạo nếu chưa có, tên = `fg_name`),
  đơn vị `cái` (tạo nếu chưa có), `tab_bom` trạng thái 3, mặc định, nội bộ, nơi làm trống, cùng `carton_qty`; mỗi phần một dòng: vai = `part_type`,
  `component_code` = `part_code`, `qty = 1`, vai 1 đến 3 theo đầu ra, vai 4, 5 theo thùng, bên mình lo. Ghi thẳng ORM (bài kiểm, SQLite), không qua
  service định mức.
- Fixture `bom_source` tham số `["cu", "chung"]` (khai ở `conftest.py` của thư mục, chỉ dùng khi tệp xin): vị trí `chung` đặt
  `app_settings._cache["packaging_bom_source_shared"] = "true"` (khuôn fixture `_isolate_app_settings`) và đăng ký sự kiện `after_flush` trên phiên
  của bài để gọi `mirror_packaging_boms` mỗi lần đẩy xuống; gỡ sự kiện khi xong bài.

Tám tệp chạy hai vị trí (đủ sáu hàm, năm màn, công cụ trợ lý, tách quyền): `test_tac_dong_gia_bao_bi_cr784.py`, `test_phan_trang_tac_dong_gia_bao_bi_cr784.py`,
`test_tong_hop_theo_san_pham_cr784.py`, `test_gia_5_lan_gan_nhat_cr784.py`, `test_lich_su_mua_bao_bi_cr784.py`, `test_lich_su_theo_san_pham_cr784.py`,
`test_cong_cu_gia_bao_bi_cr784.py`, `test_tach_quyen_gia_nvl_cr792.py`. Các tệp còn lại là phần ghi (màn cũ, nhập Excel, xóa theo lô) hoặc canh
chung: chạy một vị trí như cũ. Bài nào so `fg_name` mà mã đã có sẵn với tên khác thì sửa bộ dựng của bài đó cho trùng tên, không nới số mong đợi.

## 2. Bài kiểm mới

Tệp `test/backend/test_gia_nvl_doc_dinh_muc_chung_cr825.py` (tách tệp nếu quá 200 dòng). Bộ dựng bảng chung dùng `san_pham_p4_factory_cr814.py`.

| Mã | Kiểm | Dữ liệu |
|---|---|---|
| T-01 | `chosen_internal_boms` chọn đúng bản như `pick_boms(exact, nơi làm trống)` rơi `card` lấy bản đầu, **từng mã** | 200 mã sinh ngẫu nhiên với hạt cố định: nháp, chờ duyệt, hiệu lực, hết hiệu lực; mặc định và không; nơi làm trống và cụ thể; bản thuế có công ty |
| T-02 | `load_bom_rows` hai nguồn trên bộ song sinh: cùng `fg_code`, `fg_name`, `legal_name`, `carton_qty`, `codes`; ba bộ lọc `fg_codes`, `uses_codes`, cả hai | Bộ song sinh 5 mã |
| T-03 | Hệ số: chín ô bảng phase 01 mục 2, cộng `carton_qty = 0`, `box_qty = 0`, `base_qty` 1.000 ml so đơn vị tồn lít | Một mã mỗi ô |
| T-04 | Đối chiếu: mỗi loại lệch của phase 01 mục 5 ra đúng một dòng | Một ca mỗi loại |
| T-05 | `compute_product_cost`: hệ số 1 trùng từng số bảng cũ; hệ số 2 nhân đôi phần đó; vai bên khác lo không báo cảnh báo 2; vai nhiều dòng báo cảnh báo 8 | Giá dựng tay |
| T-06 | Đếm truy vấn hai vị trí cho sáu đường (Tác động, Tổng hợp, Bảng giá, Giá mua gần nhất, Lịch sử chế độ sản phẩm, `fg-options`) | Bộ song sinh |
| T-07 | `fg-options` và `bom-source`: cùng hình dạng hai vị trí; tài khoản không có khóa nào của cụm bị 403; có một khóa bất kỳ thì vào | Hai tài khoản |
| T-08 | Bật công tắc: mã nhóm `NL` không lọt vào các màn VTBB (bao-CR-800) | Một mã `NL` cố tình gắn vai 1 |
| T-09 | Không đọc: bản nháp, chờ duyệt, hết hiệu lực, bản thuế, dòng vai 6 trở lên, dòng không có mã, dòng khách lo | Một mã đủ loại |
| T-10 | Công tắc đọc đúng một chỗ: đặt `_cache` đổi kết quả; không có khóa thì theo `.env` (tắt) | Không dữ liệu |

Giao diện: `npx vitest run src/modules/procurement` có bài dải báo hiện khi `shared = true`, ẩn khi `false`.

## 3. Ma trận kiểm

| Tầng | Công tắc tắt | Công tắc bật |
|---|---|---|
| Đơn vị (SQLite) | Tám tệp cũ + T-05, T-10 | Tám tệp cũ (song sinh) + T-01 đến T-09 |
| Tích hợp MySQL (bản sao dev, script) | Đo thời gian gốc | Đo thời gian, script đối chiếu, chạy bóng |
| Đầu cuối (người giữ cụm soát tay trên dev) | Bản chụp 10 mã mẫu | Cùng 10 mã: chi phí / chai, / thùng, cảnh báo, số sản phẩm dùng |

Lệnh: `docker compose exec -T api python -m pytest test/backend/<tệp> -q --timeout=120` từng tệp; không quét cả thư mục.

## 4. Đổi số: chạy bóng, bật dev, bật prod

| Bước | Việc | Ai | Điều kiện qua |
|---|---|---|---|
| 1 | P7b nạp định mức lên bản sao dev | Lập trình viên P7, phòng Sản xuất | Lô nạp xong, B5, B6 của P7 đạt |
| 2 | Chạy `doi_chieu_dinh_muc_bao_bi.py` (đủ hai phần) | Lập trình viên P8 | Có tệp lệch |
| 3 | Giải thích từng dòng lệch: sửa dữ liệu ở bảng chung (qua màn P9 hoặc nạp lại P7b), hoặc phòng xác nhận bảng cũ sai, hoặc ghi lý do chấp nhận | Người giữ cụm, phòng Sản xuất | 0 dòng chưa giải thích (Q7) |
| 4 | Chụp số 10 mã mẫu khi tắt; bật công tắc trên dev; soát năm màn và công cụ trợ lý | Người giữ cụm | Khớp, hoặc lệch đúng như biên bản |
| 5 | Diễn tập lùi: tắt, so lại bản chụp bước 4 | Lập trình viên P8 | Trùng từng số |
| 6 | Chạy một kỳ trên dev (gợi ý một tuần), chạy lại script cuối kỳ | Người giữ cụm | Không lệch mới |
| 7 | Bật prod: mã P8 đã lên prod (sau khi `feature-product` gộp và deploy theo quy trình), chạy script trên bản chụp prod chỉ đọc, chủ dự án duyệt, đổi công tắc | Anh Được, chủ dự án | Điều kiện mục 11.2 tệp 01 |

Biên bản ghi số đếm từng loại lệch (không chép giá, không chép tên khách) vào `reports/` của thư mục kế hoạch; tệp `.xlsx` để ngoài repo.

## 5. Tài liệu đi kèm khi bật

- `doc/erp/thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md`: nguồn định mức, quy tắc hệ số, cảnh báo 8.
- HDSD cụm giá (`seed_help_*` của cụm), nạp lại chỉ mục trợ giúp; cẩm nang AI của công cụ giá bao bì nếu nói về *màn Định mức bao bì*.
- `doc/erp/san-xuat/san-pham/README.md` hàng P8; tệp 01 mục 11.2 ghi bước đã qua; `change-log.md`, `nhat-ky-task.md`.

## 6. Việc cần làm

- [ ] `mirror_packaging_boms` + fixture `bom_source`
- [ ] Tám tệp cũ chạy hai vị trí, xanh
- [ ] T-01 đến T-10, vitest dải báo
- [ ] (chờ P7b) bước 2 đến 6 trên dev, biên bản
- [ ] (chờ duyệt) bước 7 prod
- [ ] Tài liệu mục 5

## 7. Xong khi

Bài mục 1, 2 xanh; biên bản bước 3 không còn lệch chưa giải thích; bước 5 trùng số; công tắc bật trên dev một kỳ.

## 8. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Bộ song sinh che lỗi vì dựng bảng chung *quá giống* bảng cũ (mọi hệ số 1) | Cao × Vừa | T-03, T-04, T-09 dựng dữ liệu khác bảng cũ có chủ ý |
| P7b trễ (SX-1) làm P8 treo ở bước 1 | Cao × Thấp | Mã gộp được khi công tắc tắt; chỉ lịch bật bị trễ |
| Thời gian bộ kiểm tăng gấp đôi ở tám tệp | Vừa × Thấp | Chỉ tám tệp; đo trước, sau |
| Hai nguồn song song kéo dài, hai nhóm cùng sửa | Vừa × Vừa | Từ bước 4, mọi sửa định mức bao bì làm ở bảng chung; màn cũ có dải báo |
