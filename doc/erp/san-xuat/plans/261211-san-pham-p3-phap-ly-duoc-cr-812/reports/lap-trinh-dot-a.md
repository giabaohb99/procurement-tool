# Báo cáo lập trình đợt A — P3 Sản phẩm: pháp lý (duoc-CR-812)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | agent lập trình (chưa commit, chưa push) | Nháp | duoc-CR-812-san-pham-p3-phap-ly |

Nhánh `feature-product`. Dữ liệu thử đều giả (*Tên thử L9001*, *Bên nhận A (giả)*).

## 1. Tệp thêm

Backend: `core/legal_codes.py` (chín bộ mã) · `modules/legal_name/` (`model`, `schema`, `schema_record`, `locking`, `name_service`, `record_service`,
`record_party_scope_service`, `document_service`, `product_link_service`, `serializer`, `references`, `controller`, `record_controller`,
`document_controller`, `product_link_controller`) · `modules/product/legal_name_sync.py` · `migrations/versions/phaply812_san_pham_p3_phap_ly.py`.
Bài kiểm: `san_pham_p3_factory_cr812.py` + bốn tệp `test_san_pham_p3_{ghi_ho_so,dong_bo_ten,xoa_va_tep,quyen_va_bang}_cr812.py`.

## 2. Tệp sửa

`core/{code_sets,all_models,action_catalog,permissions,scoping}.py` (không `entity_models.py`, B3) · `seed.py` (`_SYS_ENTITIES`) · `main.py` (4 router + import
`references`) · `product/{model,service,controller,sync_rules}.py` · `product_attribute/code_gen.py` (`sep`, `upper`, mặc định giữ nguyên) ·
`supplier/service.py` · `company/merge_service.py` · `import_tool/{catalog_import,product_import_hooks}.py` · `frontend-v2` `permission-types.ts`,
`permission-groups.ts`, `statuses.ts` (sinh, chỉ thêm 187 dòng). Bài canh: `test_canh_do_dai_o_chu_cr538`, `test_pham_vi_khai_du_b07` (95 thành 96),
`test_pham_vi_luat_bat_bien` (lý do PUBLIC), `test_san_pham_p1_don_vi_cr809` (B2 đảo bài khóa ngoài thành `test_legal_name_id_has_foreign_key_after_p3`).

## 3. Đã làm (theo phase-01)

- Năm bảng + `CHECK ck_legal_scope_one` + chỉ mục mục 10.2 + khóa ngoài `tab_product.legal_name_id` (RESTRICT); model chỉ import `core` nên không vòng import.
- Migration `phaply812` chạy lại được, 8 bước log, `PHAPLY812_DUNG_SAU_BUOC`, bước 6 là hàm thuần `_clear_orphan_legal_name_ids` (đặt NULL, log đếm + tối đa 50 id), bước 7 dò khóa ngoài theo (cột, bảng được trỏ).
- Khóa quyền `legal_name`: `ENTITIES`, nhãn, `SCOPE_FIELDS` PUBLIC (+ lý do BB-3), `_SYS_ENTITIES`, action catalog (`legal_change`, `product_legal_name`), frontend, bài đếm 96, độ dài cr538.
- `legal_name_sync.py`: id thắng chữ, id về trống giữ chữ, chỉ chữ + có id thì chép lại (không 400), chỉ chữ không id thì giữ, đổi tên lan xuống mã; `sync_rules.py` chỉ thêm hai lời gọi + thoát sớm.
- Service + controller: tên (tạo/sửa/ngưng/xóa), hồ sơ, bên và phạm vi (PUT phần chênh, đọc khóa `with_for_update` + `populate_existing`, gom `IN` mỗi chiều), giấy tờ (gia hạn `replaces_id` ngưng giấy cũ cùng giao dịch), `PUT /api/products/legal-name`. Mọi controller gọi `apply_scope` / `get_scoped` thật, BB-4 xanh không miễn trừ.
- Sổ chặn xóa: mã (`product.service.count_references` theo id phạm vi), nhà cung cấp (bên, giấy, phạm vi), công ty, thương hiệu hàng hóa, tên pháp lý (`references.py`); nút xóa và xóa nhiều mã đổi sang `commit_or_conflict`; hoàn tác lô Công ty (`reference_revert_blockers`) và Nhà cung cấp (`supplier_revert_blockers`); gộp công ty bỏ dòng bên / phạm vi trùng.
- Nhập Excel danh mục: mã đã gắn id mà chữ bị chép lại thì dòng thành công kèm cảnh báo `legal_name_text_kept` (cơ chế `counts["warning"]`).

## 4. Lệnh và kết quả

| Việc | Kết quả |
|---|---|
| `pytest` tệp mới `test_san_pham_p3_*_cr812.py` | 13 + 24 + 12 + 26 (1 skip: không có `frontend-v2` trong container) |
| Gộp: P3 + `*_cr809` + `*_cr811` + BB-4, duong_vong, khai_du_b07, cr538, cr358, dong_bo_giao_dien, cr523, cr660, import_catalog, kho_danh_muc, dinh_kem_b08, attachment_ext, bao_mat_tai_tep, gop_cong_ty | **684 passed, 3 skipped** |
| `ruff check app` | 0 lỗi |
| `tsc --noEmit` (host) | 1 lỗi cũ ngoài việc này: `procurement/components/packaging-bom-import-button.tsx` (tệp chưa theo dõi của người khác, khóa `packaging_cost`) |
| `vitest src/core/authorization src/modules/system` (host) | 39 tệp, 379 passed |
| `alembic upgrade/downgrade/upgrade` trên `procurement` | đạt; một khóa ngoài `fk_tab_product_legal_name`, chỉ mục P1 còn |
| Bản sao `prod_snap` (database tạm `sp_p3_a`, 6.881 mã, đã xóa) | `d5f7a9c1b3e2` lên `phaply812` nguyên chuỗi (809, 811, 812); xuống rồi lên; chạy hai lần liền; dừng sau bước 5 rồi chạy lại; dừng sau bước 6 với 3 mã mồ côi (DML lùi theo giao dịch) rồi chạy lại: dọn 3, xong; tên khóa ngoài tự sinh (`tab_product_ibfk_99`) vẫn lùi được, giữ `ix_tab_product_legal_name`; autogenerate không sinh dòng nào chạm năm bảng / `legal_name_id` |
| `lock_wait_timeout` | Giữ giao dịch đọc `tab_product` 150 giây: **bước 5** (bảng phạm vi có khóa ngoài tới `tab_product`) lỗi 1205 sau đúng 60 giây, không treo; chạy lại xong. Phát hiện: bản kế hoạch chỉ đặt timeout trước bước 7 thì chờ cả 108 giây ở bước 5, nên đã **đặt ngay đầu `upgrade`** |
| (M) hai luồng thật qua service trên MySQL (phiên đã đọc `tab_user` trước khi vào service) | tạo hồ sơ song song: `record_no` [2, 3]; `PUT scopes` song song hai bộ khác nhau: đúng một bộ, 0 dòng trùng, 0 lỗi; **đối chứng tắt mọi `with_for_update`: 6/6 lần trùng `record_no`** (ca không xanh giả); `CHECK` chặn 3819 cả hai dạng (không đối tượng, hai đối tượng); tên *Ten thu l9001* bị chặn trùng với *Tên thử L9001* |

Ghi chú: ca (M) chạy bằng script tạm ngoài repo (`/tmp`), chưa đưa vào `scripts/kiem_san_pham_p3_mysql.py` (xem mục 6).

## 5. Lệch kế hoạch

1. `lock_wait_timeout` đặt đầu `upgrade` thay vì trước bước 7 (lý do ở trên).
2. Gộp công ty, dòng **bên**: bỏ dòng của bản trùng khi hồ sơ đã có dòng cùng công ty **cùng vai** (kế hoạch ghi chung "hồ sơ đã có công ty giữ"); khác vai thì giữ, tránh mất thông tin. Dòng phạm vi: theo hồ sơ như kế hoạch.
3. Controller gắn tên lọc mã bằng `apply_scope(product, "read")`: người chỉ có `legal_name.write` mà **không có** `product.read` sẽ báo "mã không có hoặc ngoài phạm vi". Kế hoạch coi mọi tài khoản có `product.read`; bài kiểm cấp sẵn khóa đó.
4. Chi tiết `GET /api/legal-names/{id}` chưa có `state` (tình trạng hạn) của từng giấy: hàm tính thuộc hàm kiểm (đợt B).
5. `api.md` chưa sửa: ảnh Docker `procurement-tool-api:latest` thiếu `jwt` nên `scripts/dung_bang_api.py` không chạy được; để pass tài liệu.

## 6. Việc để đợt B (và tài liệu)

- `legal_check.py` (`check_product_legal`, `doc_state_expr`, `read_legal_warn_days`), `check_controller.py` (`POST /api/legal-checks`), `expiry_service.py` + T7, ô ngưỡng (`config.py`, `app_settings.REGISTRY`, `setting/service.py`) cùng bài `test_san_pham_p3_kiem_phap_ly_cr812.py`.
- Tệp đính kèm F11: ba loại đối tượng (`file_registry`, `attachment_scope`, `PRIVATE_ENTITIES`), `file_links.py` + gọi ở xóa giấy / hồ sơ / tên, `delete_product_links` xóa dây ba loại. Hiện xóa giấy / hồ sơ / tên **chưa dọn dây tệp** vì chưa có loại `legal_document`.
- `scripts/kiem_san_pham_p3_mysql.py` hai chế độ (`write` chỉ nhận `sp_p3_*` / `rv_*`; `measure` chỉ đọc), D8 trên dữ liệu tổng hợp; đưa ca đồng thời ở mục 4 vào script này.
- Ca E8 qua **CSV hạ xuống ngưng** và **Excel xóa dòng / hoàn tác lô mã** mới kiểm gián tiếp (cả năm đường dùng chung `product.service.count_references` + `ensure_deletable`); nút, xóa nhiều, hoàn tác lô Nhà cung cấp / Công ty đã có bài trực tiếp.
- Tài liệu cùng commit: `api.md` (dòng `Mã backend: legal_name`, chạy `dung_bang_api.py` khi có ảnh dùng được), tệp 01 mục 4.8 / 15, tệp 03 dòng F1, F2, F11, README phần Sản phẩm, `change-log.md`, `nhat-ky-task.md`, cẩm nang / HDSD nếu có; `kiem_tai_lieu.py` chưa chạy.
- `alembic heads`: một đầu `phaply812` lúc này; chạy lại ngay trước commit.
- Chưa chạy agent rà mã (`code-reviewer`).

## 7. Câu hỏi còn mở

- Người chỉ có `legal_name.write` mà thiếu `product.read` (hiếm) có nên gắn được không? Hiện bị chặn; đổi thì bỏ lọc `apply_scope` ở `product_link_controller.py`.
- Có muốn `GET /api/legal-names/{id}` trả `state` giấy ngay đợt B bằng `doc_state_expr` (kế hoạch ngầm hiểu có) không.
