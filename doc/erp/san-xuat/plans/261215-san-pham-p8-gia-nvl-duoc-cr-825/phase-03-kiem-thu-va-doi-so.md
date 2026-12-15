# Phase 03: kiểm thử và đổi số

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 15/12/2026 | anh Được (NSU231) | Nháp; sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) N-4 đến N-6, N-13, gợi ý 5 đến 7 | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Thuộc [kế hoạch P8](plan.md). Phần bài kiểm làm cùng phase 01, 02 (không chờ). Phần chạy bóng, bật dev, bật prod chờ P7b và người giữ cụm.

## 1. Bộ dựng dữ liệu song sinh

21 tệp trong `test/backend` đụng bảng cũ (kể cả hai bộ dựng); định mức cũ dựng qua **một** hàm `so_gia_factory_cr784.build_bom(**fields)`.
Không viết lại các tệp đó. Bản 0.1 định móc sự kiện `after_flush`: **bỏ** (thêm đối tượng trong `after_flush` kéo sự kiện lại, sửa và xóa không đồng
bộ). Thay bằng:

- `rebuild_shared_from_legacy(db)` ở `so_gia_factory_cr784.py`: **xóa rồi dựng lại** toàn bộ `tab_bom` / `tab_bom_line` từ bảng cũ đang có trong
  phiên: tạo `tab_product` cho **mọi** mã (mã được làm ra và mọi mã thành phần, kể cả mã chưa có trong danh mục, vì dòng `component_id` trống bị lọc);
  mã đã có thì giữ nguyên `item_group` (để bài nguyên liệu bao-CR-800 còn nghĩa); đơn vị `cái` dùng chung cho đơn vị tồn và `base_unit_id`; bản trạng
  thái 3, mặc định, nội bộ, nơi làm trống, cùng `carton_qty`; mỗi phần một dòng (`qty = 1`, vai 1 đến 3 theo đầu ra, vai 4, 5 theo thùng, bên mình lo).
  Ghi thẳng ORM, không qua service định mức.
- Fixture `bom_source` tham số `["cu", "chung"]` (tệp nào xin thì dùng): vị trí `chung` thay `bom_source_switch._read_setting` bằng hàm bọc *dựng lại
  bảng chung rồi trả True*; vì công tắc đọc một lần mỗi lượt gọi, mỗi lượt gọi đường API dựng lại đúng một lần, xóa theo lô và sửa ở bảng cũ tự theo.
  Gọi thẳng hàm dịch vụ (ngoài lượt gọi HTTP) thì dựng lại mỗi lần đọc (dữ liệu bài nhỏ).

**13 tệp chạy hai vị trí** (mọi tệp có đường đọc; tìm bằng cách grep `build_bom` rồi bỏ tệp chỉ ghi):
`test_tac_dong_gia_bao_bi_cr784.py`, `test_phan_trang_tac_dong_gia_bao_bi_cr784.py`, `test_loc_nang_cao_tac_dong_cr784.py`,
`test_the_tang_nhieu_nhat_bao_bi_cr784.py`, `test_tong_hop_theo_san_pham_cr784.py`, `test_gia_5_lan_gan_nhat_cr784.py`,
`test_lich_su_mua_bao_bi_cr784.py`, `test_lich_su_theo_san_pham_cr784.py`, `test_lich_su_bieu_do_theo_thanh_phan_cr784.py`,
`test_bang_gia_tim_moi_ma_cr791.py`, `test_quyen_rieng_gia_nguyen_lieu_cr800.py`, `test_cong_cu_gia_bao_bi_cr784.py`, `test_tach_quyen_gia_nvl_cr792.py`.
Các tệp còn lại là phần ghi (màn cũ, nhập Excel, xóa theo lô) hoặc canh chung: một vị trí như cũ. `test_dinh_muc_bao_bi_thanh_phan_cr784.py` dựng
`BomRow` theo vị trí: giữ nguyên, là bài canh *trường mới ở cuối*. Bài nào so `fg_name` mà mã đã có sẵn với tên khác thì sửa bộ dựng của bài đó cho
trùng tên, không nới số mong đợi. Bộ song sinh **cố ý giống** bảng cũ; mọi ca khác nghĩa nằm ở bài mới mục 2.

## 2. Bài kiểm mới

Tệp `test/backend/test_gia_nvl_doc_dinh_muc_chung_cr825.py` (tách tệp nếu quá 200 dòng). Bảng chung dựng bằng `san_pham_p4_factory_cr814.py`, dữ
liệu **khác** bảng cũ có chủ ý.

| Mã | Kiểm | Dữ liệu |
|---|---|---|
| T-01 | `chosen_internal_boms` chọn đúng bản như `pick_boms(exact, nơi làm trống)` rơi `card` lấy bản đầu, từng mã; có và không có `product_codes` | 200 mã ngẫu nhiên hạt cố định: bốn trạng thái, mặc định và không, nơi làm trống và cụ thể, bản thuế có công ty. **Chạy cả MySQL** theo khuôn `test_cong_cu_san_pham_cr821_mysql.py` trên bản sao dev |
| T-02 | `load_bom_rows` hai nguồn trên bộ song sinh: cùng trường; ba bộ lọc; ca **đầu phiếu rỗng** cho khác nghĩa đã ghi (có ở cũ, không ở mới) | Bộ song sinh 5 mã + 1 rỗng |
| T-03 | Hệ số: chín ô bảng phase 01 mục 2; đơn vị hỏng: thiếu `stock_unit_id`, `chai` sang `cái`, `ml` sang `cái`, hệ số 0, `box_qty = 0`, đơn vị dòng khác đơn vị tồn thành phần: chi phí rỗng + cảnh báo 10, **không** hệ số 1; `1000 ml` sang `l` ra đúng | Một mã mỗi ô |
| T-04 | Đối chiếu: mỗi loại lệch của phase 01 mục 7 ra đúng một nhóm; dấu vân tay bảng cũ đổi khi sửa một thành phần | Một ca mỗi loại |
| T-05 | `compute_product_cost`: hệ số 1 trùng số bảng cũ; hệ số 2 nhân đôi phần đó; **chai do khách lo**: chi phí bằng tổng các vai còn lại, không cảnh báo 1, có cảnh báo 9; nắp do nơi gia công lo: không cảnh báo 2; **mọi vai do khách lo**: mã không vào cụm; vai nhiều dòng: cảnh báo 8 | Giá dựng tay |
| T-06 | Đếm truy vấn hai vị trí cho sáu đường (Tác động, Tổng hợp, Bảng giá, Giá mua gần nhất, Lịch sử chế độ sản phẩm, `fg-options`) | Bộ song sinh |
| T-07 | `fg-options`, `bom-source` cùng hình dạng hai vị trí; tài khoản không có khóa nào của cụm bị 403; **tên pháp lý**: mã có `legal_name_id` trỏ tên khác cột chữ thì màn và Excel trả cột chữ, không có truy vấn tới `tab_legal_name` | Hai tài khoản |
| T-08 | Bật: mã nhóm `NL` không lọt vào các màn VTBB | Một mã `NL` gắn vai 1 |
| T-09 | Không đọc: bản nháp, chờ duyệt, hết hiệu lực, bản thuế, vai 6 trở lên, dòng không có mã; bài canh `line_role` từ 1 đến 5 ở WHERE của `pick_sql`, `shared_bom_reader` | Một mã đủ loại |
| T-10 | Công tắc đọc **một lần mỗi lượt gọi**: đổi `_cache` giữa hai hàm trong cùng lượt không đổi kết quả; lượt sau thì đổi; không khóa thì tắt; lưu cấu hình bật khi `uncovered > 0` bị 422, tắt luôn được | Không dữ liệu nhiều |
| T-11 | **Tương đương sáu hàm** ở vị trí bật, trên dữ liệu có vai nhiều dòng, dòng đầu do khách lo dòng sau bên mình lo (Q13), hệ số khác 1: tập mã của `component_codes_query` = hợp `codes` của `load_bom_rows`; `usage_by_code[m]` = số `BomRow` có `m`; tập cặp `build_bom_pairs` = cặp suy từ `load_bom_rows`; `count_bom_products` = số `BomRow`; `list_bom_products` = mã của `load_bom_rows` | Dữ liệu ngẫu nhiên hạt cố định |
| T-12 | **So từng sản phẩm** qua `legacy_bom_diff.compare_numbers` trên bộ song sinh: 0 lệch tiền | Bộ song sinh |

Giao diện: `npx vitest run src/modules/procurement` có bài thông báo màn cũ và thông báo `uncovered` hiện, ẩn theo `bom-source`.

## 3. Ma trận kiểm

| Tầng | Công tắc tắt | Công tắc bật |
|---|---|---|
| Đơn vị (SQLite) | 13 tệp cũ + T-05, T-10 | 13 tệp cũ (song sinh) + T-01 đến T-12 |
| Tích hợp MySQL (bản sao dev) | Đo thời gian gốc | T-01 MySQL; đo thời gian; script đối chiếu; chạy bóng |
| Đầu cuối (người giữ cụm soát tay trên dev) | Bản chụp 10 mã mẫu | Cùng 10 mã: chi phí / chai, / thùng, cảnh báo, số sản phẩm dùng |

Lệnh: `docker compose exec -T api python -m pytest test/backend/<tệp> -q --timeout=120` từng tệp; không quét cả thư mục.

## 4. Đổi số: chạy bóng, bật dev, bật prod

*Chạy bóng* ở đây là script đọc song song hai nguồn trên bản chụp, không phải chạy kép trong luồng prod (ít người dùng, chấp nhận).

| Bước | Việc | Ai | Điều kiện qua |
|---|---|---|---|
| 1 | P7b nạp định mức lên bản sao dev | Lập trình viên P7, phòng Sản xuất | Lô nạp xong |
| 2 | Đo số sản phẩm, số cặp Lịch sử, thời gian các đường (phase 02 mục 7) | Lập trình viên P8 | Trong ngưỡng; số mã tăng được ghi vào thông báo bật (Q4) |
| 3 | Chạy `doi_chieu_dinh_muc_bao_bi.py` đủ hai phần | Lập trình viên P8 | Có tệp lệch gom theo loại |
| 4 | Giải thích **từng loại** lệch: sửa dữ liệu ở bảng chung, phòng xác nhận bảng cũ sai, xóa mã bỏ ở màn cũ (Q12), hoặc ghi lý do chấp nhận | Người giữ cụm, phòng Sản xuất | Mỗi loại một lý do (Q7); `uncovered = 0` |
| 5 | Chụp số 10 mã mẫu khi tắt; bật trên dev; soát năm màn và công cụ trợ lý | Người giữ cụm | Khớp hoặc lệch đúng biên bản |
| 6 | Diễn tập lùi: tắt, so lại bản chụp bước 5; thông báo biến mất trong một phút | Lập trình viên P8 | Trùng từng số |
| 7 | Một kỳ trên dev (gợi ý một tuần) | Người giữ cụm | Không lệch mới |
| 8 | Bật prod: mã P8 đã lên prod (sau khi `feature-product` gộp, deploy theo quy trình); **chạy lại script ngay trước khi đổi công tắc** trên bản chụp prod chỉ đọc, so dấu vân tay bảng cũ với lần trước; chủ dự án duyệt Q6; đổi công tắc | Anh Được, chủ dự án | Điều kiện mục 11.2 tệp 01; không loại lệch mới |

Biên bản ghi số đếm từng loại lệch kèm lý do (không chép giá, không chép tên khách) vào `reports/` của thư mục kế hoạch; tệp `.xlsx` ngoài repo.
Thông báo bật cho người dùng cụm nói rõ: số sản phẩm tăng, mã chỉ có ở bảng cũ không còn được tính, sửa định mức ở phần Sản phẩm.

## 5. Tài liệu đi kèm

- Khi gộp mã: docstring bài `test_ai_cua_dinh_muc_cr821.py` thêm nợ có tên (Q14); `api.md` thu-mua (đường `bom-source`).
- Khi bật: `doc/erp/thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md` (nguồn định mức, hệ số, cảnh báo 8 đến 10); HDSD cụm giá (`seed_help_*`), nạp lại
  chỉ mục trợ giúp; cẩm nang AI của công cụ giá bao bì nếu nói về *màn Định mức bao bì*; README phần Sản phẩm hàng P8; tệp 01 mục 11.2;
  `change-log.md`, `nhat-ky-task.md`.

## 6. Việc cần làm

- [ ] `rebuild_shared_from_legacy` + fixture `bom_source` (không `after_flush`)
- [ ] 13 tệp cũ chạy hai vị trí, xanh
- [ ] T-01 đến T-12 (T-01 thêm MySQL), vitest thông báo
- [ ] (chờ P7b) bước 1 đến 7 trên dev, biên bản
- [ ] (chờ duyệt) bước 8 prod, chạy lại script ngay trước khi bật
- [ ] Tài liệu mục 5

## 7. Xong khi

Bài mục 1, 2 xanh; biên bản bước 4 mỗi loại lệch có lý do; bước 6 trùng số; công tắc bật trên dev một kỳ.

## 8. Rủi ro

| Rủi ro | Khả năng × tác động | Giảm |
|---|---|---|
| Bộ song sinh che lỗi vì quá giống bảng cũ | Cao × Vừa | T-03, T-04, T-05, T-09, T-11 dựng dữ liệu khác có chủ ý |
| Dựng lại bảng chung mỗi lượt gọi làm bài chậm | Vừa × Thấp | Dữ liệu bài nhỏ; đo trước, sau |
| P7b trễ (SX-1) | Cao × Thấp | Mã gộp được khi tắt; chỉ lịch bật trễ |
| Bảng cũ bị sửa giữa lần đối chiếu và lúc bật | Vừa × Vừa | Chạy lại script ngay trước khi bật; dấu vân tay; `uncovered` chặn bật |
| SQLite xanh mà MySQL khác (vật chất hóa, kế hoạch chạy) | Vừa × Vừa | T-01 và đo thời gian trên MySQL |
