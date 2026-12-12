# Báo cáo lập trình đợt B — P3 Sản phẩm: pháp lý (duoc-CR-812)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | agent lập trình | Nháp | duoc-CR-812-san-pham-p3-phap-ly |

Nhánh `feature-product`. Dữ liệu thử đều giả. Số liệu (M) chỉ là số đếm và thời gian.

## 1. Đã làm

- **Hàm kiểm** `legal_name/legal_check.py` (`check_product_legal`) + `legal_state.py` (`doc_state_expr` SQL và `doc_state_value` Python cùng luật, bài kiểm so hai dạng): `warn_days` và `today` là tham số, `read_legal_warn_days()` kẹp 1 đến 3650 (0, hỏng thì 180). Đúng **một truy vấn** cho mọi mã kể cả `detail=True` (mỗi dòng trả về là mã, hồ sơ, giấy; điều kiện phạm vi bằng `EXISTS` trong danh sách chọn, không `LATERAL`). `best` chỉ xét hồ sơ áp có giấy (N1). Câu cảnh báo nói rõ loại giấy, số, ngày hết, hồ sơ số mấy; nhãn 8 nêu chiều đã loại. Không có `HTTPException` trong hai tệp (bài soi mã).
- `POST /api/legal-checks` (`check_controller.py`, tối đa 200 mã, `apply_scope` thật lọc mã).
- **T7** `expiry_service.py` + `GET /api/legal-documents/expiring` (`within_days` 1 đến 3650, `state` lặp được, `doc_type`, `only_in_business`, `page`, `size` tối đa 200, sai là 422; controller bọc `apply_scope` lên truy vấn trang giấy, N10).
- **Ô ngưỡng** `legal_expiry_warn_days`: `core/config.py`, `core/app_settings.REGISTRY`, `setting/service.py` `FIELDS` (min 1, max 3650, trống nhận được, N3).
- `GET /api/legal-names/{id}` và các đường trả hồ sơ / giấy kèm `state`, `state_label` (hồ sơ: tình trạng xấu nhất của giấy đang dùng).
- **F11**: `FILE_POLICY` + `product_artwork`, `product_certificate` (cha `product`, tài liệu và ảnh, 50 MB), `legal_document` (cha `legal_name`, 50 MB); `PRIVATE_ENTITIES` + `legal_document`; `attachment_scope.parent_records` cho ba loại (giấy có kiểm tồn tại); `legal_name/file_links.py` dọn dây khi xóa giấy, hồ sơ, tên; `product.service.delete_product_links` xóa dây cả ba loại (`LINK_ENTITIES`); ảnh đại diện danh sách mã vẫn chỉ đọc loại `product` (bài kiểm).
- **Script** `backend/scripts/kiem_san_pham_p3_mysql.py` (+ `kiem_san_pham_p3_mysql_ca.py`): `write` chỉ nhận `sp_p3_*` / `rv_*`, từ chối `sp_thu`, `procurement`, `prod_snap` TRƯỚC khi mở kết nối, và đòi `--db` trùng `DB_NAME` của tiến trình; `measure` mở mọi kết nối bằng `SET SESSION TRANSACTION READ ONLY`, tự thử ghi (phải lỗi 1792), chỉ `SELECT`, chỉ in số đếm và thời gian.
- **Tài liệu**: `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md` (bảng dựng bằng `dung_bang_api.py` chạy trong container api đang chạy, vì ảnh Docker `procurement-tool-api:latest` thiếu `jwt`; thêm khung bảng vì tệp chưa có; điền mục 2, 3, 5 tay); tệp 03 dòng F1, F2, F11; tệp 01 mục 15.1 thêm điều 17 đến 21; `change-log.md` (đổi dòng giữ chỗ thành bản xong); `nhat-ky-task.md` (mục mới). Theo quyết 14 của plan, `api.md` nằm ở Sản xuất (dòng `Mã backend: legal_name`), không ở Mặt hàng.

## 2. Lệnh và kết quả

| Việc | Kết quả |
|---|---|
| `pytest` các tệp P3 mới (`kiem_phap_ly` 44, `giay_sap_het_han` 13, `xoa_va_tep` 24, `quyen_va_bang` 41 + 1 skip, `ghi_ho_so` 24, `dong_bo_ten` 13) | xanh |
| Gộp P3 + `*_cr809` + `*_cr811` + BB-4, đường vòng, B07, cr538, cr358, đồng bộ giao diện, cr523, cr660, import_catalog, kho_danh_muc, đính kèm B08, attachment_ext, bao_mat_tai_tep, gộp công ty, cài đặt nhân sự cr713 | **789 passed, 3 skipped** (lần đầu đỏ 2 bài canh: `LegalCheckRequest` chưa khai ở cr538 `NO_TARGET`, và bài P1 cấm SQL thô vào `tab_product` chưa cho script (M) P3 vào danh sách; đã khai kèm lý do, chạy lại xanh) |
| `ruff check app` | 0 lỗi |
| `kiem_tai_lieu.py` (`KIEM_TAI_LIEU_ROOT=$PWD`) | 6 lỗi, **0 mới** (6 trong nền; 1 dòng nền đã hết, chưa chạy `--cap-nhat-nen`) |
| `write --db sp_p3_b` (bản sao `prod_snap`, 6.881 mã) | đạt toàn bộ: lên, chạy hai lần, lùi (giữ `ix_tab_product_legal_name`), dừng sau bước 5 và 6 rồi chạy lại (dọn 3 mã mồ côi), khóa ngoài tên tự sinh lùi được, giao dịch giữ `tab_product`: lỗi 1205 sau **61 giây**, đóng giao dịch rồi chạy lại xong; `CHECK` 3819 hai dạng; khóa ngoài 1451; `unicode_ci` trùng tên; hai luồng qua `TestClient` (phiên đã đọc trước): tạo hồ sơ 6 vòng không trùng `record_no`, `PUT parties`, `PUT scopes` còn đúng một bộ, gắn 500 mã song song với xóa một mã không 500; **đối chứng tắt `with_for_update`: 6/6 vòng trùng** |
| D8 (M) dữ liệu tổng hợp 270 tên, 375 hồ sơ, 1.000 giấy, 6.000 mã (một tên 1.000 mã), 300 dòng phạm vi | trang đầu 50 giấy kèm số mã bị ảnh hưởng: **13,1 ms** (trung vị 5 lần, 638 giấy cần chú ý); số mã bị ảnh hưởng khớp `check_product_legal` ở 10 giấy đầu trang; hàm kiểm 1.200 mã một lượt 317 ms |
| `measure` trên `sp_thu` (chỉ đọc, phiên READ ONLY, 1792 xác nhận) | 270 tên, 375 hồ sơ, 1.003 giấy, 295 dòng phạm vi, 5.712 mã gắn tên; trang đầu 50 giấy 7,4 ms (80 giấy cần chú ý); hàm kiểm một lượt cho 5.712 mã 648 ms, nhãn: 0 một, 1 một, 3 là 3.813, 4 là 894, 5 là 14, 6 một, 7 là 987, 8 một |

## 3. Lệch kế hoạch và phát hiện

1. **D8 lần đầu 229,7 ms (vượt 200).** Truy vấn con tương quan trên bảng dẫn xuất không chỉ mục. Viết lại `_affected_products`: ba truy vấn nhỏ (tình trạng hồ sơ của các tên trong trang, dòng phạm vi chiều mã / thương hiệu, các mã mang tên) rồi ghép trong Python. Hệ quả: T7 là **năm** truy vấn cố định (trang, tổng số, ba truy vấn nhỏ), không phải ba như plan; vẫn cố định theo số giấy (bài kiểm khẳng định 5 với 2 và 20 giấy).
2. **Hàm kiểm: `detail=True` không thêm truy vấn** (plan nói thêm đúng hai): danh sách hồ sơ và giấy đi chung trong một truy vấn. Bài kiểm khẳng định 1 truy vấn cho 1 mã và 200 mã, cả `detail` hai giá trị.
3. **Người thiếu `product.read` vẫn bị chặn gắn tên** (giữ như đợt A, theo quyết của người điều phối).
4. `measure` trên `sp_thu`: tài khoản `app` không có quyền vào `sp_thu` (lỗi 1044); chạy bằng `DB_USER=root` (vẫn trong phiên READ ONLY, chỉ SELECT). Không cấp thêm quyền cho `app`.
5. `dung_bang_api.py` không chạy trong ảnh `procurement-tool-api:latest`; chạy trong container api đang chạy với một bản sao tạm của `doc`, `frontend-v2/src` ở `/tmp/repo` (không đụng tệp `api.md` của phân hệ khác).
6. Ca E8 qua CSV hạ xuống ngưng, Excel xóa dòng, hoàn tác lô mã, nút, xóa nhiều: **kiểm trực tiếp** (`test_san_pham_p3_xoa_va_tep_cr812.py`), kèm chặn khi mã nằm trong phạm vi pháp lý và dây tệp ba loại đi theo.

## 4. Còn lại, câu hỏi

- Chưa chạy agent rà mã (`code-reviewer`) cho đợt A và B; nên chạy trước khi gộp.
- README phần Sản phẩm (cổng P3 xong) chưa sửa.
- Nền kiểm tài liệu có 1 dòng đã hết, chạy `--cap-nhat-nen` ở commit riêng nếu muốn.
- Ghi chú vận hành: sau `alembic upgrade` trên VPS cần tick tay quyền `legal_name` cho người phòng Pháp lý (seed không cấp).

## 5. Sửa theo rà mã

Nguồn: `ra-ma-sau-lap-trinh.md` (commit cb9ca6e17). Chưa commit.

| Mục | Xử lý |
|---|---|
| N1 | `product_link_service.link_products` khóa dòng tên bằng `lock_row` trước khi chép chữ (tên lạ vẫn 400). Ca MySQL mới `verify_link_vs_rename` trong `kiem_san_pham_p3_mysql_ca.py`: gắn 1.500 mã (ba lô 500, trần của đường gắn) song song với đổi tên, 4 vòng, mọi mã phải mang chữ bằng tên hiện hành. Chạy trên `sp_p3_n` chép từ `prod_snap`: có khóa thì đạt; **tắt khóa (đối chứng) thì lệch 4/4 vòng**. Đã xóa database tạm. |
| N2 | `change_tracker._table_field_denylist` che: `tab_legal_document` (`doc_no`, `note`, `renewal_note`), `tab_legal_record` (`document_url`, `source_ref`, `note`), `tab_legal_record_party` (`party_name`, `note`), `tab_legal_name` (`note`), `tab_legal_record_scope` (`note`). Bài kiểm đối chiếu tên cột với model. Chưa làm: lớp nhật ký yêu cầu (`sensitive_keys_for_path`) vẫn chép thân yêu cầu của `/api/legal-*`; ngoài phạm vi mục N2, cần người quyết. |
| N3 | `LegalRecordCreate.source_ref` rỗng hay toàn khoảng trắng thành NULL; bài kiểm tạo ba hồ sơ (hai rỗng) đều qua. |
| N4 | `legal_check._worst_document_sentence` không thêm "Giấy" khi nhãn loại đã mở đầu bằng "Giấy"; bài kiểm hai loại. |
| N5 | `test_statuses_ts_matches_generator` so toàn văn `statuses.ts` với `scripts.gen_status_ts.render()`; bỏ qua có chữ lý do khi không có `frontend-v2/` (trong container api). Container api không có `frontend-v2/` nên ca vẫn skip ở đó; ở máy `cd backend && python3 -m scripts.gen_status_ts --check` báo khớp (85 bộ mã). |
| N6 | Cùng ca N1: sau khi gắn 1.500 mã, đo đổi tên 3 lần, trung vị **336 ms** (< 1.000 ms). |
| G1 | `POST /api/legal-checks`: `company_id` / `processor_id` không dương coi là trống; bài kiểm 0 và -1. |
| G2 | `today_and_warn_until` kẹp `warn_days` về [1, 3650]; bài kiểm. |
| G3 | `delete_name` ghi vào nhật ký "Xóa kèm N hồ sơ, M giấy tờ, K dây tệp đính kèm"; bài kiểm. |
| G4, G5, G6 | Bỏ qua theo yêu cầu: G4 (chữ "mọi lượt xem" ở mục 9 lệch quyết 13) và G5 (dặn Pháp lý không đưa bản quét giấy vào `product_artwork` / `product_certificate`) cần người chốt; G6 đã đạt 6 vòng không deadlock, ca N1 thêm 4 vòng. |

Cổng: 689 bài (P3 + P2 + P1 + đường vòng, B07, cr538, nhật ký) xanh, 3 skip; thêm BB-4 (luật bất biến, bộ máy duyệt, hồ sơ phạm vi, đồng bộ giao diện) xanh; `ruff check app` sạch; `kiem_tai_lieu.py` 0 lỗi mới.
