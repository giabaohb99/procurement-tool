# Phase 03. Kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 11/12/2026 | anh Được (NSU231) | Đã sửa theo rà cổng 2 | duoc-CR-<chưa cấp số> |

Thuộc [kế hoạch P2](plan.md). Dòng nghiệm thu theo [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md). P2 không có màn nên không có kịch bản dùng thử của phòng.
(S) = pytest SQLite, fixture `fk_db` bật khóa ngoài (khuôn P1, `san_pham_p1_factory_cr809.py`). (M) = MySQL 8 trên database tạm chép từ `prod_snap`, xóa sau (khuôn
`kiem_san_pham_p1_mysql.py`, script mới `kiem_san_pham_p2_mysql.py` từ chối `procurement` / `prod_snap`).

## 1. Ca kiểm

| Dòng | Ca kiểm | Tệp | Nơi |
|---|---|---|---|
| C17 | Gõ 1 Lít lưu `value_num = 1000` (đơn vị gốc ML) và hiện lại 1 l; bảng chuyển đổi cho mọi cặp đơn vị chuẩn cùng nhóm (Lít, ML; Kg, Gram; m, mm...); đơn vị khác nhóm: 400; đơn vị khi tính chất không có đơn vị: 400; lựa chọn của tính chất khác: 400; lựa chọn đã ngưng: 400; kiểu chọn lưu lần hai vẫn một dòng; có / không: dòng 1, dòng 0, `null` xóa; quá 4 số lẻ làm tròn; số âm, `NaN`: 422; quá 60 giá trị: 400 | `test_san_pham_p2_gia_tri_cr<số>.py` | S, M (1 Lít, khóa duy nhất) |
| C18 | Tạo trùng tên sau bỏ dấu: 400; mã tự sinh có hậu tố khi trùng (`mau`, `mau_2`); xóa tính chất hoặc lựa chọn đang có giá trị: 400; đổi `data_type`, `unit_id` khi đã có giá trị: 400 (cả tính chất người dùng tạo); `is_system` không xóa, không đổi kiểu; quá 300 lựa chọn: 400; trùng nhãn lựa chọn sau bỏ dấu: 400; kiểu 3, 5, 7, 8 và nguồn khác 1: 422. (M) tên `Cổ chai` và `co chai` trùng theo `name_key` và theo so chữ của MySQL | `test_san_pham_p2_tu_dien_cr<số>.py` | S, M |
| C19 | Chỉ có `product.write`: thêm được lựa chọn, tạo tính chất mới: 403; có `product.approve`: tạo, ngưng, đổi tên, gán bộ ô được; thiếu `product.read`: 403 | `test_san_pham_p2_tu_dien_cr<số>.py` | S |
| C1 (phần tính chất) | Xóa mã có giá trị tính chất: giá trị mất ở **cả năm đường** (nút, xóa nhiều, CSV, Excel, hoàn tác lô); mã có chứng từ vẫn bị chặn và giá trị còn nguyên | `test_san_pham_p2_xoa_ma_cr<số>.py` | S, M (Excel) |
| C26 | Chèn giá trị trỏ mã không còn (ghi thẳng SQL): lệnh soát in đúng số đếm; chạy lại sạch; `--delete` xóa đúng dòng mồ côi và không đụng dòng khác | `test_san_pham_p2_xoa_ma_cr<số>.py` | S |
| D3 | Lọc ba tính chất cùng lúc (một kiểu chọn, một khoảng số, một có / không) trên 6.881 mã với 100.000 giá trị tổng hợp: dưới 200 ms (đo trung vị 5 lần), `EXPLAIN` chỉ để chẩn đoán | `kiem_san_pham_p2_mysql.py` | M |
| T3 | `apply_attribute_filters`: kết quả đúng với dữ liệu nhỏ (AND nhiều điều kiện, khoảng số đổi đơn vị 0,5 l = 500 ml, ba lựa chọn của có / không gồm *chưa ghi*) | `test_san_pham_p2_loc_cr<số>.py` | S |
| Bộ ô | Gán, thay cả bộ, chép từ phân loại khác; gán tính chất đã ngưng: 400; xóa phân loại / tính chất thì dòng gán mất theo (khóa ngoài CASCADE bật) | `test_san_pham_p2_tu_dien_cr<số>.py` | S |
| Dữ liệu ban đầu | `ensure_standard_attributes` trên DB trống: **15** tính chất, **31** lựa chọn, bộ ô theo họ tên với fixture mô phỏng cây nhóm THẬT (`Chai Pet`, `Chai Hdpe`, **không có** nhóm `Chai`); chạy hai lần: 0 dòng thêm; có sẵn tính chất tên *Màu sắc* mã `mau` rồi chạy: 0 lỗi, không chèn trùng; lựa chọn trùng nhãn khác mã: bỏ qua; bỏ hết bộ ô của một nhóm hoặc xóa một lựa chọn chưa dùng rồi chạy lại: vẫn trống / vẫn xóa (đánh dấu phiên bản); thiếu đơn vị: bỏ tính chất và log; hàm không ném lỗi ra ngoài | `test_san_pham_p2_seed_cr<số>.py` | S |
| Seed khởi động | `seed_prod` chạy hai lần liên tiếp và với dữ liệu xung đột: thoát 0, API khởi động | `kiem_san_pham_p2_mysql.py` | M |
| Sổ chặn đơn vị, phân loại | Có giá trị nhập bằng Lít: sửa hệ số, nhóm, cờ gốc của Lít: 400; xóa ML đang là đơn vị gốc của *Dung tích*: 400 câu "đang được dùng"; xóa phân loại đang có bộ ô: 400 | `test_san_pham_p2_tu_dien_cr<số>.py` | S, M |
| Đồng thời, số, làm tròn | Hai luồng cùng đổi lựa chọn của một mã: còn đúng một dòng (khóa dòng mã); Tấn lớn đổi sang Gram vượt `10**14`: 400 không 500; `0.00005` thành `0.0001` (nửa lên) trên MySQL; đơn vị nhập thiếu hệ số: 400; đơn vị gốc không `is_base`: 400 khi tạo tính chất | `test_san_pham_p2_gia_tri_cr<số>.py`; `kiem_san_pham_p2_mysql.py` | S, M |
| Mã sinh | Tên toàn ký hiệu, hai nhãn khác nhau cùng mã, cắt 50 ký tự kèm hậu tố, `Mau` / `mau` trùng theo so chữ MySQL | `test_san_pham_p2_tu_dien_cr<số>.py` | S, M |
| Cascade | Xóa tính chất có lựa chọn và bộ ô: mất theo (`ON DELETE CASCADE` thật), có giá trị thì `RESTRICT`; nhật ký ghi từng dòng khi xóa qua ORM | `kiem_san_pham_p2_mysql.py` | M |
| Số truy vấn | `GET /api/attributes` kèm lựa chọn: số truy vấn cố định (một `IN`), không tăng theo số tính chất | `test_san_pham_p2_tu_dien_cr<số>.py` | S |
| Cấu trúc | Bốn bảng, khóa duy nhất, ba chỉ mục theo mục 10.2, khóa ngoài; migration lên, lùi, lên trên `procurement` và bản sao `prod_snap`; autogenerate không sinh dòng nào chạm bốn bảng; `SHOW INDEX` không có chỉ mục tự đẻ | `kiem_san_pham_p2_mysql.py` | M |
| Hợp đồng | `ProductOut` và các schema cũ chỉ thêm trường (không đổi); GET `/api/products/{pid}/attributes` trả bộ ô của phân loại | `test_san_pham_p2_gia_tri_cr<số>.py` | S |

Thêm:
- Độ dài ô chữ: `name` 101, `label` 101, `value_text` 501, `code` 51 ký tự: `ValidationError`; khai schema ghi mới ở `test_canh_do_dai_o_chu_cr538.py`.
- Bài canh BB-4 xanh với controller mới (miễn trừ có lý do); mô tả API trên `/api/docs` ghi *tính chất*, không ghi *thuộc tính*.
- Nhật ký: mỗi lần lưu giá trị có thay đổi ghi đúng **một** dòng `product_attribute`; lưu không đổi gì thì không ghi; mỗi thay đổi từ điển ghi một dòng `attribute_change` ở cấp tính chất.
- Migration chạy hai lần liền và lùi (kiểm tồn tại); BB-4 kiểm cả chiều ngược (miễn trừ thừa làm đỏ).
- Thoát sớm: lưu giá trị của một mã không chạy truy vấn thừa theo số tính chất (đếm truy vấn: số cố định, không tăng theo 60 giá trị).
- Bài canh soi mã: không tệp nào ghi `tab_attribute_value` bằng SQL thô ngoài migration và script soát.

## 2. Lệnh chạy

```bash
docker compose exec -T api python -m pytest test/backend/test_san_pham_p2_*_cr*.py -q --timeout=120
# E4: bộ test liên quan của P1 (Sản phẩm, Thu mua, Kho, nhập tệp) chạy lại, chia nhóm 40 tệp, không có lỗi mới
docker compose exec -T api sh -c "python -m ruff check app"
KIEM_TAI_LIEU_ROOT=$PWD python3 backend/scripts/kiem_tai_lieu.py
```

(M): tạo database tạm từ `prod_snap`, `alembic upgrade head`, `python -m scripts.kiem_san_pham_p2_mysql`, lùi một bước rồi lên lại, xóa database (khuôn mục 3 của phase-03 của P1).
