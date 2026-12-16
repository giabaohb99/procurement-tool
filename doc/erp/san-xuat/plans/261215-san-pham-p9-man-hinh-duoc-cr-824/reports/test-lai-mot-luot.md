# Test lại một lượt phần Sản phẩm (P1–P6, CR-817…825, P9 đợt 1a–1c)

Ngày: 15/12/2026 · HEAD: beaa33c10 (feature-product, đã gộp erp-v2) · Chỉ kiểm, không sửa mã, không commit.
Dữ liệu: DB local. Không chép giá trị dữ liệu thật.

## 1. Tóm tắt

| Nhóm | Kết quả | Lỗi mới |
|---|---|---|
| (1) Backend Sản phẩm (127 tệp, 5 đợt) | 2.093 passed · 11 skipped · 0 failed · 1 lỗi thu thập (cr784, lỗi môi trường, đã chạy lại 50/50 passed) | 0 |
| (1b) Cổng tài liệu bản host | 0 lỗi MỚI (6 lỗi nền cũ) | 0 |
| (2) ruff app | 2 lỗi F401 ở phần Kho (không phải Sản phẩm) | 2 (Kho) |
| (2) ruff scripts | 36 lỗi tổng, 2 lỗi thuộc Sản phẩm | 2 |
| (2) alembic | một đầu: cr823stxt = current = head | 0 |
| (3) tsc | 1 lỗi = lỗi cũ đã biết (packaging-bom-import-button.tsx:43) | 0 |
| (3) eslint | 0 lỗi, 30 cảnh báo, 0 cảnh báo trong src/modules/production | 0 |
| (3) vitest production+shared+core+app | 247 tệp · 2.602 passed · 1 expected-fail · 0 failed | 0 |
| (4) bấm tay admin, 1440 + 390 | 19/20 đạt · 1 "lỗi" là 404 `/production/boms` (màn chưa có) | 0 lỗi hồi quy |
| (4) bấm tay tương tác danh sách | 5/5 đạt (tìm, lọc loại mã, xếp, phân trang) | 0 |
| (4) phân quyền ZZDEMO_READ / ZZDEMO_BOM | 12/13 đạt · 1 fail do kịch bản (không đọc được token) | 0 |
| (4) luồng GHI (sửa nháp, 409, lập bản sửa, duyệt NCC, CRUD pháp lý) | CHƯA BẤM | — |
| (5) hiệu năng | đạt mọi mục tiêu (xem mục 5) | 0 |
| (6) dữ liệu P7a | khớp mốc; 0 `#N/A` | 0 |

## 2. Backend (pytest, SQLite trong bộ nhớ)

Chia 5 đợt (chạy full một lần làm container api chết, không có dòng tổng kết; đợt chia chạy xong hết).

- Đợt 1: 281 passed · 3 skipped · 1 error (cr784 thu thập)
- Đợt 2: 484 passed
- Đợt 3: 646 passed · 3 skipped
- Đợt 4: 366 passed · 3 skipped
- Đợt 5: 316 passed · 2 skipped

- Lỗi thu thập `test_dinh_muc_bao_bi_thanh_phan_cr784.py` = `StopIteration` tại dòng 30: test tìm `backend/migrations` từ gốc `/app` trong container, đường này không có. Lỗi môi trường (đã biết). Chạy lại kèm liên kết tạm `/app/backend/migrations` (đã gỡ): `test_dinh_muc_bao_bi_thanh_phan_cr784.py` + `test_dinh_muc_bao_bi_cr784.py` = 50 passed.
- Bài đỏ đã biết (test_assistant_gon_luot_dot2_cr192, test_agent_hub_bien_ban_khong_bia, 4 biên bản họp thiếu ffmpeg, StopIteration cr792/800/804): không thuộc nhóm này, không chạy.
- Bài đỏ MỚI: không có.
- Nhóm import: `test_import_catalog.py` đã trong đợt chạy. Không có tệp `test_import_tool*`; các tệp `test_import_*` khác (document, help_center, datxe, documents) ngoài phạm vi, không chạy.
- Cổng tài liệu: chạy bản host `KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py`: 0 MỚI, 6 trong nền, 1 dòng nền đã hết (chạy `--cap-nhat-nen` để gỡ). Bản trong container không chạy (thiếu mount /repo, đã biết).

## 3. Lint, migration, frontend

- ruff `app`: 2 lỗi, cả hai ở Kho (commit 7facc5b9e, bao-CR-810), không thuộc Sản phẩm nhưng làm đỏ cổng "phải 0 lỗi":
  - `app/modules/stock/stock_matrix.py:15` F401 `datetime.date` không dùng
  - `app/modules/stock/warehouse_schema.py:18` F401 `datetime.datetime` không dùng
- ruff `scripts`: 36 lỗi tổng (phần lớn từ script cũ). Thuộc Sản phẩm:
  - `scripts/kiem_san_pham_p3_mysql_ca.py:176` C408 `dict()` thừa (duoc-CR-812)
  - `scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py:414` F541 f-string không có placeholder (CR-820)
- alembic: `heads` = một đầu `cr823stxt`; `current` = `cr823stxt` (head). Không chạy upgrade/downgrade (đã ở head).
- tsc: đúng 1 lỗi cũ `packaging-bom-import-button.tsx(43,65)` TS2345 `packaging_cost` không thuộc union.
- eslint: 0 errors, 30 warnings (khớp mốc 30). Không có cảnh báo nào trong `src/modules/production`.
- vitest `src/modules/production src/shared src/core src/app`: 247 tệp, 2.602 passed, 1 expected-fail, 0 failed. Thời gian ~112 s.

## 4. Bấm tay (Chrome qua Playwright, Vite :8083, API :8000)

Đã làm:
- Admin, 1440: Sản phẩm & Vật tư, lọc loại mã, Bản định mức 12, Tên pháp lý, chi tiết pháp lý 134, Duyệt mã NCC, Hạn giấy tờ nơi gia công, Hợp đồng, chi tiết mã (6 tab: Thông tin, Tồn kho, Định mức, Mã NCC, Pháp lý, Lịch sử thay đổi). Console 0 lỗi, pageerror 0, HTTP >= 400 từ app: 0. Tab "Giấy sắp hết hạn" có mặt, bấm được.
- Admin, 390: Sản phẩm, Bản định mức 12, Tên pháp lý, Duyệt mã NCC. Chi tiết mã 390: scrollWidth = viewport (không tràn ngang), tab cuộn ngang đúng thiết kế.
- Tương tác danh sách 1440 (đối chiếu tham số thật gửi API):
  - tìm "ZZ-CR824" → 3 mã, gửi `search=`
  - lọc loại mã "Thành phẩm" → 5.391, gửi `item_role=4`
  - xếp cột Mã hàng → `sort_by=code&sort_dir=asc`
  - sang trang 2 → `page=2`
  - tổng mặc định "Tất cả loại mã" → 13.438 (khớp DB)
- ZZDEMO_READ (chỉ product.read): chi tiết mã mở được; tab Định mức, Mã nhà cung cấp, Pháp lý bị ẩn; gõ thẳng `/production/boms/12`, `/production/legal-names`, `/production/legal-names/134`, `/production/supplier-codes/pending` đều ra trang 403 "Không có quyền truy cập".
- ZZDEMO_BOM: mở được Bản định mức 12; không có nút "Duyệt". Nút "Xóa nháp", "Lập bản sửa" không hiện (kết quả tùy quyền, chưa xác định đúng hay sai vì chưa có bản nháp để so).

Chưa làm (không có công cụ ghi được chấp thuận cho dữ liệu ZZ-TEST-; cần lệnh rõ để làm):
- Sửa nháp bản định mức: ô số sai chặn Lưu, thêm dòng, lưu, 409 khi hai phiên, Lập bản sửa, Xóa nháp, "Sửa ghi chú" bản hiệu lực.
- Duyệt mã nhà cung cấp, CRUD tên pháp lý, gia hạn giấy, bản quét.
- Mobile 390 cho các tab chi tiết mã (chỉ kiểm chi tiết tổng thể).
- Phần này hiện dựa vào pytest (test_san_pham_p4_*, p5_*, p7_*, p9_*) và vitest (bom-detail-page, legal-*, supplier-code-*), chưa có bằng chứng bấm tay.

Lỗi/ghi nhận từ bấm tay:
- `/production/boms` (danh sách bản định mức) → 404. Mục menu gác `hidden: true`, không có route danh sách. Ghi trong `routes.tsx` là đợt 2 CR-824. Hiện chỉ vào được qua tab Định mức của mã. Không phải hồi quy, nhưng nếu có nơi nào liên kết tới `/production/boms` thì sẽ 404.
- Trang đăng nhập: iframe Google Sign-In trả 403 (gsi, origin localhost). Môi trường, không thuộc Sản phẩm.

## 5. Hiệu năng (Docker Mac, 20 lượt mỗi đường, tuần tự)

| Đường | p50 | p95 | Mục tiêu |
|---|---|---|---|
| list mặc định | 11 ms | 20 ms | list p95 < 300 ms: đạt |
| list lọc loại mã=4 | 10 ms | 11 ms | đạt |
| list lọc brand | 10 ms | 11 ms | đạt |
| list lọc biz_status | 15 ms | 21 ms | đạt |
| list lọc design_status | 12 ms | 15 ms | đạt |
| list lọc legal_status | 10 ms | 11 ms | đạt |
| list tìm chữ | 21 ms | 22 ms | đạt |
| list xếp theo name | 26 ms | 28 ms | đạt |
| list trang sâu (page 200) | 8 ms | 10 ms | đạt |
| thẻ /products/{id}/card | 7 ms | 10 ms | < 100 ms: đạt |
| chi tiết mã | 4 ms | 5 ms | đạt |
| GET /api/boms | 7 ms | 8 ms | đạt |
| chi tiết bản | 9 ms | 10 ms | đạt |
| GET /api/legal-names | 8 ms | 10 ms | đạt |
| chi tiết pháp lý | 6 ms | 7 ms | đạt |
| legal-documents/expiring | 14 ms | 16 ms | đạt |
| product-supplier-codes | 7 ms | 8 ms | đạt |
| 20 luồng x 5 lượt (list mặc định) | 193 ms | 234 ms | 20 luồng p95 < 1 s: đạt; wall 1,01 s |

Tất cả status 200. Số truy vấn cố định: chưa đo riêng; pytest nhóm CR-823 (cache danh mục, lọc và xếp) đều đạt.

## 6. Dữ liệu P7a (SELECT đếm, local)

- tab_product: 13.438 (mốc 13.4xx: đạt); loại 4: 5.391 (đạt); tab_legal_name: 262 (đạt); tab_legal_record: 366 (đạt); tab_legal_document: 1.147 (đạt).
- `#N/A` trong tab_product (name/code/invoice_name) = 0; trong tab_legal_name = 0.
- Migration cr823stxt đã áp (đầu của alembic_version).
- Dữ liệu thử còn lại (KHÔNG do lượt này tạo, không xóa): khoảng 9 mã tiền tố `ZZ-` (từ CR-817 và CR-824), 11 bản định mức, 10 dòng mã NCC ở DB local. Lượt này không ghi dữ liệu nào.
- Lượt này không tạo bản ghi ZZ-TEST- nào. Không có gì cần dọn từ phía tester.

## 7. Lỗi cần xử lý (xếp theo mức độ)

1. [Trung bình] ruff `app` đỏ 2 lỗi F401 ở phần Kho (`stock_matrix.py:15`, `warehouse_schema.py:18`, commit 7facc5b9e). Cổng yêu cầu 0 lỗi trước khi đẩy. Cách tái hiện: `docker compose exec -T api sh -c "python -m ruff check app"`.
2. [Thấp] ruff `scripts` có 2 lỗi thuộc Sản phẩm: `kiem_san_pham_p3_mysql_ca.py:176` (C408) và `seed_help_san_pham_dinh_muc_ma_ncc_cr820.py:414` (F541). Không nằm trong cổng `app`, nên không chặn.
3. [Thấp, quan sát] `GET /api/products` không tham số trả 8.046 (chỉ loại mã 0,1,2 theo docstring), trong khi UI "Tất cả loại mã" = 13.438. Là thiết kế có ghi, nhưng dễ gây hiểu nhầm cho người gọi API/MCP. Tái hiện: `curl /api/products?page=1&page_size=1`.
4. [Thấp] `/production/boms` → 404 (không có màn danh sách; đợt 2). Tái hiện: gõ URL khi đăng nhập admin.
5. [Chưa kiểm] Luồng ghi trên màn định mức, mã NCC, pháp lý chưa bấm tay (xem mục 4). Rủi ro: 409 hai phiên, chặn Lưu khi ô số sai.
6. [Môi trường] Test cr784 không thu thập được trong container api (đường dẫn migrations). Cần sửa test để tìm migration từ gốc repo hoặc từ `/repo` để chạy trong Docker không cần symlink.
7. [Môi trường] Container api không chạy được `test_kiem_tai_lieu_cr712` (thiếu mount /repo); chạy bản host thay thế.

## 8. Ảnh (ngoài repo)

Thư mục: `/Users/tmduoc/.claude/jobs/91498357/tmp/`
- `test-lai-404-boms-list.png` (404 `/production/boms`)
- `test-lai-rbac-read-403-legal.png` (READ bị chặn màn pháp lý)
- `test-lai-list-1440.png` (danh sách 1440, tổng 13.438)
- `test-lai-filter-loai-ma.png` (lọc loại mã)
- `test-lai-detail-390.png` (chi tiết mã 390)

## 9. Câu hỏi chưa giải quyết

- Có cần chạy luồng GHI (sửa nháp, 409, duyệt NCC, pháp lý) trên ZZ-TEST- không? Nếu có, cần đại ca xác nhận được ghi trên DB local.
- 9 mã `ZZ-`, 11 bản định mức và 10 dòng mã NCC còn lại từ đợt trước: giữ hay dọn?
- Lỗi ruff ở Kho (mục 7.1) có thuộc phần Kho đang làm không, hay phải sửa trong lượt này?
- Có muốn `/api/products` mặc định khớp UI (đủ loại 0–5) không? Đây là quyết định sản phẩm, không phải lỗi kỹ thuật.

**Status:** DONE_WITH_CONCERNS
**Summary:** Backend 2.093 passed, 0 đỏ mới; frontend tsc chỉ lỗi cũ, eslint 0 lỗi, vitest 2.602 passed; bấm tay đạt trừ luồng ghi chưa làm; hiệu năng đạt mọi mục tiêu; dữ liệu P7a khớp.
**Concerns/Blockers:** Ruff app đỏ 2 lỗi Kho; luồng ghi UI chưa bấm tay; test cr784 lỗi môi trường trong container.
