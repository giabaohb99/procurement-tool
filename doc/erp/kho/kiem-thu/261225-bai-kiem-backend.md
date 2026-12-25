# Bài kiểm backend cả bộ trên erp-v2, 24–25/12/2026

Bản 0.1, 25/12/2026, Agent 5 (A1 giao). Đo cả bộ `test/backend` trước và sau đợt dọn bài đỏ 24/12, liệt kê bài còn đỏ và bài
bỏ qua vì cần MySQL.

## 1. Cách chạy

- Ảnh `kho-kiem:local` (đủ `requirements.txt`, có `defusedxml`), SQLite, mạng `procurement-tool_default` để `redis` phân giải được.
- Lệnh (tệp `D:/tmp/c9/full.sh` trên máy kiểm): `python -m pytest -p no:cacheprovider -q -n 2 --timeout=120 -W ignore --tb=line -rfE
  test/backend`, container `--memory=5g`, gắn `backend` vào `/app`, `test` vào `/app/test`, `frontend-v2/src` vào `/app/fe-src`.
- Hai bẫy đã gặp, làm số sai nếu bỏ qua:
  - `-p no:logging` gỡ fixture `caplog`, sinh 697 lỗi giả. Không dùng cờ này.
  - Trần RAM 3,5 GB với `-n 3`: container dùng swap, bài treo hết trần thời gian thành lỗi giả. Dùng 5 GB và `-n 2`.

## 2. Số trước và sau

| Lượt | Mã | Đạt | Đỏ | Lỗi thu thập / lỗi | Bỏ qua | Thời gian |
|---|---|---|---|---|---|---|
| Trước (24/12) | 68c4f0360 | 16.574 | 30 | 778 (gần hết là lỗi giả do hai bẫy trên) | 42 | |
| Trước, chạy lại riêng 48 tệp bị ảnh hưởng | 68c4f0360 | | **22 đỏ thật** | 0 | | |
| Sau (25/12) | b3154aa45 | **17.585** | **3** (chập chờn, mục 3) | **0** | 39 | 1 giờ 4 phút |

22 bài đỏ thật được sửa trong ba commit 24/12 (gộp b3154aa45): ff6ef89e4 (đường dẫn), 0bf71a886 (bài kiểm lệch mã), 319ea59b2
(mã: `job_run/registry.py`, cẩm nang 95-kho), cộng ab8893dd6 của Agent 3 (cr192). Không bài nào bị hạ chuẩn.

Các commit sau b3154aa45 (db05fa83c, 75b8c19e1, ab5613183, 3b5145eaf, ad3f3e8c6) chạy riêng theo nhóm tệp liên quan, đều đạt.

## 3. Bài còn đỏ ở lượt cả bộ

Cả ba chỉ đỏ khi chạy cả bộ; chạy riêng ba tệp (55 bài) ba lần liền đều đạt. Không bài nào thuộc phần Kho, không phải lỗi mã.

| Bài | Loại | Nguyên nhân |
|---|---|---|
| `test_ep_tai_so_task_cr675.py::test_kiem_trung_key_khong_bac_hai` | Chập chờn theo thời gian | Bài đo thời gian chạy phải dưới 1,5 giây; lúc máy tải nặng đo được 9,1 giây |
| `test_payment_request_export_cr525.py::test_export_follows_list_filter_and_company_scope` | Chập chờn theo thứ tự chạy | Chỉ đỏ trong cả bộ; nghi trạng thái do bài khác cùng tiến trình để lại. Chưa tìm ra bài gây |
| `test_po_submit_guard.py::test_thieu_ca_ncc_lan_truong_phong_thi_bao_ca_hai` | Chập chờn theo thứ tự chạy | Như trên |

## 4. Bài bỏ qua

39 bài bỏ qua ở lượt cả bộ. Nhóm cần MySQL đã chạy riêng, đều đạt:

| Tệp | Số bài | Cần gì | Kết quả chạy riêng |
|---|---|---|---|
| `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` | 10 | `CR810_MYSQL=1` | Đạt |
| `test_kho_seri_dong_thoi_cr810_mysql.py` | 2 | `CR810_MYSQL=1` | Đạt |
| `test_kho_seri_ra_ma_cum_8_cr810_mysql.py` | 4 | `CR810_MYSQL=1` | Đạt |
| `test_cong_cu_san_pham_cr821_mysql.py` | 3 | `CR821_MYSQL=1` | Đạt |
| `test_san_pham_p9_khoa_lac_quan_mysql_cr824.py` | 2 | `CR824_MYSQL=1` và mật khẩu root | Đạt (cần thêm `DB_USER`, `DB_PASSWORD`, `DB_NAME` vì khóa tên dùng engine của ứng dụng) |
| `test_san_pham_p9_ra_ma_dot_3a_mysql_cr824.py` | 2 | `CR824_MYSQL=1` và mật khẩu root | Đạt |
| `test_san_pham_p9_tra_cuu_dinh_muc_mysql_cr824.py` | 1 | `CR824_MYSQL=1` và mật khẩu root | Đạt |
| `test_truy_van_gia_moi_nhat_cr784.py` | 4 | `PKG784_MYSQL_URL`: MySQL thật có sổ giá | Đạt, chạy trên bản chép DB dev ở MySQL local, chỉ đọc |

Bảy nhóm đầu (24 bài) chạy trên MySQL 8.0 tạm (container `--tmpfs /var/lib/mysql`, xóa khi dừng):

```
docker run -d --rm --name kho-kiem-mysql --network procurement-tool_default --memory=1g --tmpfs /var/lib/mysql \
  -e MYSQL_ROOT_PASSWORD=<mật khẩu tạm> mysql:8.0
```

rồi chạy bài với `CR810_MYSQL=1 CR810_MYSQL_HOST=kho-kiem-mysql CR810_MYSQL_PASSWORD=...`, `CR821_MYSQL=1
CR821_MYSQL_ROOT_PASSWORD=...`, `CR824_MYSQL=1 CR824_MYSQL_ROOT_PASSWORD=...` và `DB_HOST=kho-kiem-mysql DB_USER=root
DB_PASSWORD=... DB_NAME=mysql`.

Bỏ qua còn lại không cần MySQL: 4 bài Sản phẩm tìm tệp giao diện theo đường dẫn không gắn trong container
(`statuses.ts`, `frontend-v2`), và 7 bài bỏ qua theo điều kiện môi trường của từng bài.
