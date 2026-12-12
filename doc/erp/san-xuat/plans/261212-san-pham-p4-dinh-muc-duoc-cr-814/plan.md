# P4 phần Sản phẩm: định mức

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 12/12/2026 | anh Được (NSU231) | Nháp — đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (2 Chặn, 7 Nên sửa), chờ anh Được duyệt | duoc-CR-814-san-pham-p4-dinh-muc |

Trạng thái kế hoạch: **đã lập trình đợt A và đợt B (12/12/2026), chờ agent rà mã** (bản nháp 0.2 đã nhận đủ B1, B2, N1 đến N7 của lượt rà; nhánh `feature-product`, chưa commit, không gộp `erp-v2` khi chưa xong). Kết quả (M) trên MySQL 8.0 local: `python -m scripts.kiem_san_pham_p4_mysql write` đạt (migration lên / lùi / dừng giữa chừng, cột sinh, khóa duy nhất, tám ca đồng thời kèm đối chứng đỏ, D4 đến D7 trên 20.000 mã tổng hợp đều dưới ngưỡng); lượt chờ khóa 60 giây (A10) chưa chạy lại ở đợt B. Số CR đã giữ chỗ ở
`change-log.md` (commit `2451b6a16`). Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md) bản 1.2 mục 4.4, 4.5, 5 (năm bộ mã định
mức), 6.5 đến 6.7, 8 (luật 6 đến 17), 9, 10, 11.2 (phục vụ P8), 11.6 (điểm Kho bám), 15, 16; [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md)
B03 đến B06 (phần lõi); [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md) dòng C7 đến C16, C23, C24, D4 đến D7, phần *có định mức* của C1
mà P1 để lại, phần định mức của A1, A4 đến A10, A14, E4, E5, E8, F1, F2; bản chạy được [03-truy-xuat.py](../../san-pham/du-lieu/chay-thu/03-truy-xuat.py)
(hàm 1, hàm 2, T5b). Chi tiết: [dữ liệu](phase-01-du-lieu.md), [màn hình](phase-02-man-hinh.md), [kiểm thử](phase-03-kiem-thu.md). Khuôn:
[P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md), [P2](../261211-san-pham-p2-tinh-chat-duoc-cr-811/plan.md),
[P3](../261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md); bẫy rút từ các lượt rà của ba phần đó ở phase-01 mục 11.

## 1. Mục đích

Có **một bảng định mức chung** nhiều tầng, nhiều bản, có dòng dõi phiên bản, cùng ba hàm mọi nơi gọi chung: **chọn bản** (mục 6.6), **bung lượng**
(mục 6.7, trả kèm số tầng và mã cha cho Kho), **kiểm vòng lặp** (luật 7). Đây là nền để thay sheet *Bang chi tiet dinh muc* của sổ Quản lý nhãn mác
(nạp ở P7) và để Kho K2 tính vật tư xuất theo đơn. Chỉ backend; **không có màn** (màn là P9). Thu mua, Kho đang chạy, Giá nguyên vật liệu (hai bảng
định mức bao bì cũ) **không đổi hành vi**, trừ các chỗ ở mục 4.

## 2. Phạm vi

| Làm | Không làm (phần nào làm) |
|---|---|
| Hai bảng `tab_bom`, `tab_bom_line`, ba cột sinh, khóa duy nhất bản mặc định, chỉ mục mục 10.2; năm bộ mã (`core/bom_codes.py`) | Nạp định mức từ sheet, báo cáo lệch (P7) |
| Khóa quyền `bom` khai đủ các sổ (quyết 1, **dời từ P6**) | Vai trò mẫu Sản xuất, che trường nhật ký theo `bom.read` khi đọc, hành động *xem công thức*, đường AI, in, xuất tệp (P6: F3 đến F10) |
| Service ghi: lập bản, sửa đầu phiếu, lưu dòng theo phần chênh, lập bản thay, lên hiệu lực, đặt mặc định, cho hết hiệu lực, xóa nháp; luật 6 đến 17 | Luồng *chờ duyệt* có người duyệt, ngày duyệt (mục 14 của tệp 01); dữ liệu định mức thuế (chỉ để sẵn cột) |
| Kiểm vòng lặp theo mã, trần 10 tầng, trong khóa tên `GET_LOCK` | Chính sách hao hụt theo thương hiệu (Kho K3; P4 chỉ chừa tham số) |
| `pick_boms` (một và nhiều mã, phục vụ cả P8), `explode_bom` (kèm số tầng, mã cha, bên lo) | Chuyển sáu hàm đọc của Giá nguyên vật liệu sang bảng chung (P8) |
| Đường đọc: danh sách định mức (lõi B05), chi tiết một bản kèm cảnh báo (B04 một tầng), bung theo lượng (B04 mọi tầng), thẻ sản phẩm (T4, B03), tra ngược một tầng (T6, B06) | B06 nhiều tầng, B07, B08 so phiên bản, B09, B14, B16, nơi được phép (B12, F4, F5): P6 / P9 |
| Chặn xóa ở năm đường xóa mã (C1 phần định mức), đơn vị, nhà cung cấp, công ty; khóa hệ số đơn vị đã dùng trong định mức | |

## 3. Chức năng

| Mã | Chức năng | Dòng tệp 03 |
|---|---|---|
| P4-01 | Migration `dinhmuc814` chạy lại được: hai bảng, ba cột sinh, khóa duy nhất, khóa ngoài; `lock_wait_timeout` ngay đầu; lên, lùi, lên | A1, A4 đến A7, A9, A10 (phần định mức) |
| P4-02 | Năm bộ mã, sinh `statuses.ts`; khóa quyền `bom` ở mười chỗ, bài đếm 96 thành 97 | A8, F1, F2 (phần `bom`) |
| P4-03 | Lập bản, sửa đầu phiếu, lưu dòng (phần chênh, đọc khóa), luật 6, 9 đến 16 | C7, C10 đến C15 |
| P4-04 | Kiểm vòng lặp theo mã: duyệt từng tầng xuống và lên, trần 10 tầng, đọc khóa, trong `GET_LOCK` | C8, D6 |
| P4-05 | Vòng đời: bản thay, lên hiệu lực, đặt mặc định, cho hết hiệu lực, xóa nháp | C9, C10 |
| P4-06 | Cảnh báo tính lúc đọc: luật 12, 13 (nơi làm ngoài phạm vi pháp lý), 15, 17, thiếu bao bì chứa | C12, C13, C15, C16 |
| P4-07 | `pick_boms`: bốn bước mục 6.6, chế độ *đúng nơi làm* và chế độ *thẻ* (trả danh sách bản mặc định xếp theo `version_no`) | C23 |
| P4-08 | `explode_bom`: tám bước mục 6.7, làm tròn sau khi cộng, trả số tầng, mã cha, bản tầng dưới; tham số `levels`, chỗ trống `order_brand_id` | C24, D5 |
| P4-09 | Thẻ sản phẩm số truy vấn cố định; tra ngược một tầng có phân trang | D4, D7 |
| P4-10 | Chặn xóa: mã (năm đường), đơn vị, nhà cung cấp, công ty, bản định mức đang bị ghim; hoàn tác lô Excel không ra 500 | C1 (phần định mức), E8 (phần định mức) |

## 4. Khác với cách làm hiện tại (Thu mua, Kho, Giá nguyên vật liệu cần biết)

| Chỗ | Trước | Sau P4 |
|---|---|---|
| Xóa mã (năm đường) | Theo bộ đếm P1 đến P3 | Thêm chặn khi mã là **mã được làm ra** của một bản định mức, là **thành phần** hay **mã cùng ruột** của một dòng định mức (mọi trạng thái, kể cả nháp); câu báo nói đang dùng ở đâu |
| Xóa đơn vị, sửa hệ số đơn vị | Chặn khi mã, chứng từ, tính chất dùng | Chặn thêm khi là đơn vị của `base_qty` hay của dòng định mức (hệ số đổi là đổi lượng bung) |
| Xóa nhà cung cấp, công ty | Theo bộ đếm hiện có | Chặn thêm khi là nơi làm của bản định mức, công ty của bản thuế |
| Màn Phân quyền | | Thêm khóa *Định mức sản phẩm*; Quản lý thu mua **không** tự nhận; chỉ `admin` có tới khi P6 làm vai trò mẫu |
| Nhật ký yêu cầu | Chép thân yêu cầu | Đường `/api/boms/...` che khóa `lines` (công thức phối) |
| Định mức bao bì cũ (`tab_packaging_bom`) | | **Không đổi**: không chép dữ liệu, không đổi màn, không đổi sáu hàm đọc (P8) |

## 5. Xong khi

Mọi dòng C7 đến C16, C23, C24, D4 đến D7 và phần định mức của C1, A1, A4 đến A10, A14, E4, E5, E8, F1, F2 đạt theo [phase-03](phase-03-kiem-thu.md), gồm
các ca (M) trên MySQL (khóa ngoài thật, cột sinh và khóa duy nhất bản mặc định trên MySQL 8.0 local, khóa tên và đọc khóa qua `TestClient` có ca đối chứng
đỏ, thời gian D4 đến D7 trên dữ liệu tổng hợp đúng quy mô mục 10.1 và đo chỉ đọc trên `sp_thu`); hai ca số mong đợi của mục 6.7 (2.000 và 802 chai, mỗi ca tám thành phần) và mười sáu ca thêm (mục 2
của phase-03) xanh; ruff 0 lỗi; typecheck và lint `frontend-v2` 0 lỗi; `kiem_tai_lieu.py` không lỗi mới; bộ P1, P2, P3 và cụm Giá nguyên vật liệu không
đỏ thêm; agent rà chấm trên mã thật. **Phần nợ:** mục 8.

## 6. Điều tự quyết (duyệt cùng kế hoạch)

| # | Quyết | Nếu đổi thì sửa gì |
|---|---|---|
| 1 | **Thêm khóa `bom` ngay ở P4**, không đợi P6 (cùng lý do quyết 1 của P3): `product.read` là quyền mọi tài khoản, gác định mức bằng `product` là mở công thức phối (vai 9, 10) cho cả công ty. `PUBLIC` ở `SCOPE_FIELDS` (mục 9 tệp 01: không gác theo dòng), **không** khai `entity_models.py`, nằm trong `_SYS_ENTITIES` | Gác bằng `product`: bỏ mười chỗ khai ở phase-01 mục 9; công thức lộ cho mọi tài khoản |
| 2 | Tách hành động: `read` xem, bung, thẻ có dòng; `create` lập bản, lập bản thay; `write` sửa nháp, sửa `note` / `valid_to` của bản hiệu lực; `delete` xóa nháp; `approve` lên hiệu lực, đặt mặc định, cho hết hiệu lực. `print`, `export` chưa có đường (P6, P9) | Đặt mặc định sang `write`: một dòng `require` ở `lifecycle_controller.py` |
| 3 | **Chưa dùng trạng thái 2 (chờ duyệt)**: lên hiệu lực đi thẳng từ 1 bằng `bom.approve`; trạng thái 2 vẫn được hiểu đúng ở mọi luật (chưa hết hiệu lực, mở lại khi lập bản thay, lên hiệu lực được) để P7 hay luồng duyệt sau ghi vào không phải sửa | Thêm hai đường `submit` (1 sang 2, `write`), `return` (2 sang 1, `approve`); luật sửa dòng chỉ ở 1 |
| 4 | **Một khóa tên toàn cục** `<tên database>:bom_write` (lấy `engine.url.database`, cắt 64 ký tự: `GET_LOCK` có phạm vi cả máy chủ MySQL, database tạm của (M) cùng máy chủ không được chặn `procurement`, rà N2) (`GET_LOCK`, chờ 10 giây, sổ cấu hình `BOM_LOCK_WAIT_SECONDS`) trên **kết nối riêng** lấy từ engine (khóa gắn kết nối, kết nối của phiên trả về pool sau commit); hết chờ trả 409. Không khóa theo mã vì vòng lặp đi qua nhiều mã | Khóa theo mã là không chặn được hai người lưu A chứa B và B chứa A cùng lúc |
| 5 | **Mọi câu đọc dùng để quyết ghi là đọc khóa** (`with_for_update()`, kiểm vòng lặp dùng `with_for_update(read=True)`), kể cả khi đã giữ `GET_LOCK`: ảnh chụp của phiên lập từ bước xác thực, trước khi chờ khóa tên. Gom hai hàm `lock_row`, `lock_rows` của P3 và `named_lock` của `vpn_app` về `core/` (hai tệp cũ giữ một dòng nhập lại) | Bắt đầu giao dịch mới sau khi lấy khóa (`commit` rỗng): phải soát mọi đối tượng hết hạn trong phiên |
| 6 | Kiểm vòng lặp **duyệt từng tầng bằng Python**, mỗi tầng một truy vấn `IN`, cả chiều xuống (thành phần) lẫn chiều lên (mã dùng nó), **không** `WITH RECURSIVE` như T5b của tệp 01: bản `UNION` quét cả dữ liệu đo 13,9 giây ở báo cáo nhận việc; duyệt từ một mã chỉ đụng các mã liên quan; trần tầng tính đúng chuỗi dài nhất (tập theo từng tầng, không gộp các tầng); đọc khóa gắn được từng câu; chạy giống nhau trên SQLite | Viết lại bằng CTE đệ quy (bỏ cột tầng khỏi `UNION` để gộp được), kiểm MySQL nhận đọc khóa trên CTE |
| 7 | Trần 10 tầng tính cho **cả chuỗi đi qua mã đang lưu**: số tầng lên dài nhất cộng số tầng xuống dài nhất không quá 10 (chuỗi M0 chứa M1 ... chứa Mk có k tầng). Bung lượng dừng và báo lỗi khi đọc tầng thứ 11 | Chỉ xét chiều xuống: chuỗi vẫn vượt 10 tầng khi bung từ mã ở trên cùng |
| 8 | Hàm chọn bản có **hai chế độ**: *đúng nơi làm* (bung, P8: nơi làm trống nghĩa là *dùng chung*, đi bước 1, 2, 3) và *thẻ* (chưa biết nơi làm: một bản mặc định thì lấy, nhiều thì trả danh sách xếp `version_no` tăng để P8 lấy bản đầu theo mục 11.2). Lõi là bản **nhiều mã một lần** (`pick_boms`), một truy vấn | Một chế độ như `03-truy-xuat.py` (thẻ ưu tiên bản dùng chung): sửa một nhánh ở `pick.py` |
| 9 | Bung lượng: **hai truy vấn mỗi tầng** (các bản của mọi thành phần có mã, rồi dòng của các bản đã chọn) cộng hai truy vấn mở đầu, không tăng theo số dòng; dòng D5 ghi *mỗi tầng một truy vấn* được hiểu là số truy vấn cố định theo tầng | Gộp hai câu bằng `LEFT JOIN` các bản của thành phần vào câu dòng (dòng nhân theo số bản) |
| 10 | Làm tròn: tính bằng `Decimal` trong `decimal.localcontext(prec=60)` (rà B2: 28 chữ số mặc định tràn ở biên hợp lệ), **nhân trước chia sau**; cộng theo (bản cha, thành phần, bên lo) rồi mới làm tròn; đơn vị `must_be_whole` thì khử nhiễu về 9 số lẻ rồi làm tròn lên, còn lại làm tròn 3 số lẻ **nửa lên** (`ROUND_HALF_UP`, không để mặc định nửa chẵn: bẫy N3 của P2). Dòng không mã làm tròn theo đơn vị của dòng | Đổi số lẻ: một hằng ở `explode.py` |
| 11 | Đổi đơn vị dòng sang đơn vị tồn của thành phần **cả hai chiều** thể tích và khối lượng (nhân hay chia tỷ trọng); khác nhóm khác thì giữ đơn vị dòng kèm cảnh báo (luật 15 ghi *thể tích với khối lượng*, không nói chiều) | Chỉ một chiều: bỏ nhánh chia ở `quantity_math.py` |
| 12 | Bản thay giữ nguyên **bộ** của bản bị thay (mã, nơi làm, mục đích, công ty): đổi các cột đó trên bản thay là 400, vì cờ mặc định chuyển sang theo bộ. Muốn nơi làm khác thì lập bản mới hẳn | Cho đổi: lúc lên hiệu lực chỉ nhận cờ khi bộ mới chưa có bản mặc định |
| 13 | Ghim (`component_bom_id`) khi **đặt mới** phải là bản đang hiệu lực của đúng mã thành phần; dòng cũ gửi lại nguyên ghim đã hết hiệu lực thì nhận (bẫy N2 của P2) | Cho ghim cả bản nháp: bung đi theo chuỗi sẽ luôn đứt và cảnh báo |
| 14 | Cảnh báo *thiếu dòng bao bì chứa* chỉ khi mã được làm ra là **thành phẩm** (`item_role = 4`); bán thành phẩm, vật tư ghép không cần chai | Bỏ điều kiện: một dòng ở `warnings.py` |
| 15 | Cảnh báo **không lưu**, tính lúc đọc và lúc lưu bằng một hàm (`collect_bom_warnings`), số truy vấn cố định; luật 13 phần pháp lý gọi `check_product_legal(..., processor_id, detail=True)` của P3, cảnh báo khi kết quả là 8 và chiều bị loại có *nơi gia công* | Lưu cảnh báo vào cột: thêm cột và việc tính lại khi pháp lý đổi |
| 16 | `code` **nới VARCHAR(64)** (tệp 01 ghi 50; `BDM_` + mã 50 ký tự + `_NN` đã 57; rà N3: nới lúc tạo bảng là rẻ nhất). Mã sinh `BDM_<mã sản phẩm>_<NN>` (`NN` hai chữ số, từ 100 thì ba); mã sinh trùng một mã đã có (gõ tay, P7 nạp mã cũ) thì thử `NN + 1` trong khóa tên, tối đa 20 lần, rồi 409. Mã gõ tay so trùng không phân biệt hoa thường trước khi ghi (400) | Giữ 50: mã sinh dài quá thì 400 yêu cầu gõ tay |
| 17 | Thẻ sản phẩm (`GET /api/products/{pid}/card`) gác `product.read`; dòng định mức chỉ trả khi có `bom.read` (thiếu thì chỉ quy cách thùng, hộp); nhãn và câu cảnh báo pháp lý trả cho mọi người có `product.read` (nhãn sẽ hiện trên danh sách mã cho mọi người, D1), danh sách hồ sơ chỉ khi có `legal_name.read`. Không trả *nơi được phép* (P6) | Ẩn cả nhãn pháp lý khi thiếu `legal_name.read`: một điều kiện ở `card_service.py` |
| 18 | Cho hết hiệu lực một bản (3 sang 4) **bắt buộc ghi chú** (cùng tinh thần luật 4 của mã); bản đang mặc định thì bộ đó không còn bản mặc định, không tự đôn bản khác, câu trả kèm cảnh báo | Bỏ bắt buộc ghi chú: một trường của schema |
| 19 | Nhật ký: bộ theo dõi tự động ghi từng dòng của hai bảng (ghi ORM từng dòng, sửa dòng theo id); thêm hai hành động `bom_change` (*Sửa định mức*: tóm tắt số dòng thêm / sửa / bỏ, **không** ghi lượng hay mã) và `bom_status` (*Đổi trạng thái định mức*: lên hiệu lực, đặt mặc định, hết hiệu lực, lập bản thay), gọi `record(...)` **sau** commit. **Che** ở bộ theo dõi (rà N1, khuôn P3 rà mã N2): `tab_bom_line` các cột `qty`, `loss_pct`, `density`, `component_id`, `component_code`, `component_text`, `same_as_product_id`, `note` vào `_table_field_denylist`; giữ `bom_id`, `line_no`, `line_role`, `qty_basis`, `unit_id`, `supplied_by`, `component_bom_id` (lịch sử *ai đổi dòng nào* còn, F8 đạt; F9 thấy dòng đổi nhưng không thấy giá trị). Che khóa `lines` ở nhật ký yêu cầu. Gọi `record(...)` bọc `try/except` ghi log: lỗi nhật ký sau commit không thành 500 (rà N6c) | Không che: giá trị công thức đọc được qua `change_log` tới khi P6 che lúc đọc; ghi rủi ro đã nhận |
| 20 | Tài liệu API ở `doc/erp/san-xuat/tai-lieu-ky-thuat/api.md`, dòng `Mã backend:` thêm `bom` (thẻ sản phẩm nằm ở module `bom`) | Dời sang Mặt hàng |
| 21 | **`flush_or_conflict(db, message)`** dùng chung (rà B1), đặt cạnh `commit_or_conflict` ở `core/crud.py`: bắt `IntegrityError` (400) và `OperationalError` 1213, 1205 (409), `rollback` rồi ném. **Mọi** `flush` của module `bom` đi qua hàm này; bài canh soi mã: không `db.flush()` trần trong `app/modules/bom/` | Chỉ bọc commit: lỗi khóa duy nhất, khóa ngoài ở bước `flush` giữa chừng thành 500 |
| 22 | Bung lượng có **ba trần** (rà B2): lượng sau mỗi bước vượt 10^15 hay `InvalidOperation` thì `BomOverflow` (400); quá **5.000** dòng đầu ra hay quá **2.000** bản chọn ở một tầng thì `BomTooLarge` (400, *định mức quá lớn để bung*). Trần 200 dòng một bản giữ nguyên: đo chỉ đọc trên `sp_thu` 12/12 bản lớn nhất có 9 dòng, 0 bản quá 50 | Nới trần: hai hằng ở `explode.py` |
| 23 | `ExplodedLine` thêm `effective_supplied_by` (rà N4): bên lo của dòng, nhưng nếu một tổ tiên do khách (2) hay nơi gia công (3) lo thì kế thừa giá trị đó, để giá vốn và Kho không trừ nhầm nguyên liệu của ruột do nơi gia công lo. `supplied_by` giữ nguyên chữ của dòng | Bỏ trường: Kho K2 chỉ dùng `levels=1` nên không ảnh hưởng; giá vốn tự suy |
| 24 | Thứ tự trong khóa tên (rà N6a): lỗi giữa chừng thì `db.rollback()` rõ ràng ở nhánh `except` **trước** khi nhả khóa; kết nối khóa lấy **sau** bước xác thực (đã có trong dependency) | |

## 7. Câu chờ chốt (mặc định áp dụng nếu anh Được không đổi)

| # | Câu | Mặc định |
|---|---|---|
| 1 | Làm khóa `bom` ở P4 (quyết 1) thay vì P6 | Làm ở P4; hàng P6 của README phần Sản phẩm và dòng F1, F2 của tệp 03 đã sửa theo (12/12/2026) |
| 2 | Ai được lên hiệu lực, đặt mặc định trước khi có ma trận P6 | Chỉ `admin`; anh Được tick tay ở màn Phân quyền cho người phòng Sản xuất |
| 3 | Bỏ qua trạng thái *chờ duyệt* ở P4 (quyết 3) | Bỏ qua; luồng duyệt làm khi phòng duyệt trên ERP |
| 4 | Hết hiệu lực bắt buộc ghi chú (quyết 18) | Bắt buộc |
| 5 | Một khóa tên toàn cục, chờ 10 giây (quyết 4) | Có; khối lượng ghi định mức nhỏ |
| 6 | Lên hiệu lực bản thay khi bản cũ đã bị người khác cho hết hiệu lực (rà mục 6) | Bản mới nhận cờ mặc định nếu bộ chưa còn bản mặc định; không thì không nhận |

## 8. Phụ thuộc, nợ, rủi ro

Trước: P1 (`stock_unit_id`, `tab_unit` có nhóm, hệ số, `must_be_whole`, cờ `is_processor` / `is_internal`, `item_role`, bộ đếm năm đường xóa), P2
(`co_chai`, `so_chai_mot_thung` cho luật 17), P3 (`check_product_legal` cho luật 13 và thẻ). Sau: **Kho K2** gọi `explode_bom(levels=1)`; **Kho K3** dùng chỗ
`order_brand_id`; **P6** F3 đến F10, vai trò mẫu, B12 (nơi được phép), ô chọn nơi gia công rút gọn; **P7** script nạp phải giữ khóa `<db>:bom_write` **theo từng bản** (không giữ cả lượt, rà N6d), nạp vào nháp,
bật `is_processor` trước, lấy `base_unit` từ sheet vì 6.420 mã trống đơn vị; **P8** dùng `pick_boms` chế độ thẻ; **P9** màn B03 đến B09, B14, B16, B06 nhiều
tầng, in phiếu. Yêu cầu sản xuất (sau này) đăng ký sổ chặn `bom` khi chứng từ trỏ bản định mức.

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Hai người lưu cùng lúc tạo vòng lặp hay hai bản mặc định vì đọc ảnh chụp cũ (repeatable-read) dù đã giữ `GET_LOCK` | Trung bình x Cao | Quyết 4, 5; ca (M-T) qua `TestClient`, **ca đối chứng tắt đọc khóa phải đỏ** (ra vòng lặp), ca tắt khóa tên phải ra vòng lặp hay 1213 |
| Khóa tên rò sang yêu cầu khác (lấy trên kết nối của phiên, commit trả kết nối về pool) hoặc nhả trước commit | Thấp x Cao | Kết nối riêng trong `with`, nhả ở `finally` **sau** commit; ca (M) gây lỗi giữa chừng rồi kiểm `IS_FREE_LOCK = 1`; mỗi lần ghi dùng thêm một kết nối (ngân sách pool ở `core/database.py` đủ) |
| Kiểm vòng lặp chậm (bản `UNION` 13,9 giây) | Thấp x Trung bình (sau quyết 6) | Duyệt từng tầng từ một mã, tối đa 21 truy vấn; D6 đo trên chuỗi 10 tầng tổng hợp, mã chung có 500 mã dùng, và chỉ đọc trên `sp_thu` (4.534 bản, 24.615 dòng thật) |
| Bung lượng lệch số vì làm tròn từng dòng, nhiễu `Decimal` trước khi làm tròn lên, nửa chẵn | Trung bình x Cao (Kho xuất sai) | Quyết 10; hai ca số mục 6.7 cộng các ca *hai dòng cùng mã 81 không phải 82*, *0,0005 ra 0,001*, *2 chia 3 nhân 3 ra 2* |
| Đổi mặc định, lên hiệu lực trong **một** lần đẩy: SQLAlchemy xếp `UPDATE` theo khóa chính, không theo ý, đụng khóa duy nhất bản mặc định thành 500 | Trung bình x Trung bình | Từng bước có `flush` giữa (mục 4.4 tệp 01) qua `flush_or_conflict` (quyết 21); ca (S) với bản mới có id nhỏ hơn bản cũ, ca (M) |
| Lỗi khóa ngoài, khóa duy nhất, 1213 ở `flush` (không phải `commit`) thành 500, ví dụ xóa mã song song với lưu dòng (xóa mã không giữ khóa tên) | Trung bình x Trung bình | Quyết 21 + bài canh không `flush` trần; ca (M-T) 8 ra 400 |
| Bung lượng tràn số hay nổ số dòng (hình thoi nhiều tầng) làm 500 hoặc nghẽn tiến trình, kéo theo lời gọi của Kho | Thấp x Cao | Quyết 10 (`prec=60`), 22 (ba trần); ca E15, E16 |
| Mỗi lần ghi giữ hai kết nối (phiên + khóa tên); cổng đồng thời `MAX_CONCURRENT_REQUESTS` tính một kết nối mỗi lượt; người chờ khóa tên tới 10 giây vẫn giữ hai | Thấp x Trung bình | Hiện chỉ `admin` ghi định mức; ghi nhận, đo lại khi P6 mở vai trò mẫu; P7 giữ khóa theo từng bản |
| Migration treo vì chờ khóa siêu dữ liệu trên `tab_product`, `tab_supplier`, `tab_unit`, `tab_company` (khóa ngoài mới) | Thấp x Cao | `SET SESSION lock_wait_timeout = 60` **ngay đầu** `upgrade` (bài học đợt A của P3: bước tạo bảng có khóa ngoài cũng chờ); ca (M) giữ giao dịch đọc `tab_product` |
| Cột sinh làm `--autogenerate` trôi, hoặc MySQL 8.0 local khác 8.4 prod với khóa duy nhất trên cột sinh kiểu ảo | Thấp x Trung bình | Migration viết tay; ca (M) autogenerate sau khi lên không sinh dòng nào chạm hai bảng; chèn thử bản mặc định thứ hai trên 8.0 (8.4 đã thử 10/12) |
| SQLite xanh giả: khóa tên, đọc khóa không có tác dụng; `ALTER` khóa ngoài | Trung bình x Cao | Fixture `fk_db`; mọi phần đồng thời và khóa ngoài thật chỉ tính xong ở (M) |
| Kho K2 gọi hàm bung theo hợp đồng khác | Thấp x Cao | Bài kiểm hợp đồng: tên trường và kiểu của `ExplodedLine` cố định; docstring và tệp 01 mục 11.6 ghi tên hàm |
| Lộ công thức qua nhật ký yêu cầu, nhật ký thay đổi, thẻ sản phẩm | Trung bình x Trung bình | Quyết 19 (che ở cả hai lớp nhật ký); thẻ bỏ dòng khi thiếu `bom.read` (ca kiểm); đường AI, in, xuất là F3 ở P6 |
| Hai đầu migration khi nhánh `erp-v2` (Kho bao-CR-810) thêm bản | Trung bình x Thấp | `alembic heads` ngay trước commit; hai đầu thì bản gộp |

Lùi: `alembic downgrade` bỏ `tab_bom_line` rồi `tab_bom` (chưa có thì bỏ qua); revert commit. Không đụng bảng cũ nào nên lùi không mất dữ liệu ngoài hai bảng.

## 9. Các bước

| # | Việc | Ước lượng |
|---|---|---|
| 1 | Rà cổng 2 (xong 12/12, [báo cáo](reports/ra-ke-hoach-cong-2.md)), sửa kế hoạch bản 0.2, anh Được duyệt | 0,5 ngày |
| 2 | Bộ mã, khóa quyền đủ sổ, gom `lock_row` / `named_lock` về `core`, model, migration chạy lại được; lên, lùi, lên trên `procurement` và bản sao `prod_snap` | 1,25 ngày |
| 3 | Service đầu phiếu, dòng (phần chênh, đọc khóa, gom `IN`), luật 6, 9 đến 16; chặn xóa ở mọi bảng cha | 2,25 ngày |
| 4 | Khóa tên, kiểm vòng lặp hai chiều, vòng đời (bản thay, hiệu lực, mặc định, hết hiệu lực, xóa nháp) | 1,5 ngày |
| 5 | `pick_boms`, `explode_bom`, đổi đơn vị, làm tròn, ba trần; hai ca số của mục 6.7 và mười sáu ca thêm | 1,75 ngày |
| 6 | Cảnh báo tính lúc đọc, thẻ sản phẩm, tra ngược, danh sách, đường API, nhật ký | 1,25 ngày |
| 7 | Script (M) hai chế độ, ca đồng thời qua `TestClient` kèm đối chứng, D4 đến D7, cổng kiểm, tài liệu, agent rà mã | 2,25 ngày |

Tổng khoảng **10,75 ngày** (bản 0.1 là 10,25; thêm `flush_or_conflict`, ba trần bung lượng, che nhật ký, các ca N7). `down_revision`: chạy `alembic heads` ngay trước commit (hiện đầu là `phaply812` trên `feature-product`).

**Dữ liệu thật:** P4 xong được **không cần** dữ liệu thật. (M) dùng dữ liệu tổng hợp (khoảng 20.000 mã, 5.000 bản, 30.000 dòng, chuỗi ba tầng thành phẩm,
ruột, nguyên liệu; một chai dùng ở 500 mã; một chuỗi 10 tầng). Đo thêm ở chế độ **chỉ đọc** trên `sp_thu` (bản dựng từ `01-schema.sql` rồi nạp thật 10/12,
không có `alembic_version`): chỉ đo hình dạng truy vấn. Bài kiểm dùng mã giả có số 9 của `03-truy-xuat.py` (HH9036, BTPR9001, NLT9001...); **cấm** chép mã,
tên, nơi gia công thật của sheet hay của tệp mẫu vào bài kiểm, báo cáo; báo cáo chỉ ghi số đếm và thời gian.

## 10. Khác với chữ của thiết kế (tệp 01, 03)

Ghi vào tệp 01 mục 15.1 trong cùng commit với mã.

| Chỗ | Thiết kế ghi | Kế hoạch làm | Quyết |
|---|---|---|---|
| Khóa `bom`, F1, F2 phần `bom` | P6 | P4 | 1 |
| Trạng thái 2 *chờ duyệt* | Có số, có trong vòng đời | Chưa có đường chuyển; luật vẫn hiểu đúng | 3 |
| T5b kiểm vòng lặp | `WITH RECURSIVE ... UNION` | Duyệt từng tầng bằng Python, hai chiều | 6, 7 |
| Chọn bản khi chưa biết nơi làm | Thẻ: một bản mặc định thì lấy, nhiều thì danh sách (bản chạy thử ưu tiên bản dùng chung) | Hai chế độ `exact` / `card` | 8 |
| D5 *mỗi tầng một truy vấn* | Một | Hai mỗi tầng, cố định | 9 |
| Bước 6 của 6.7 *cộng các dòng cùng mã thành phần, bên lo trong một lần bung* (rà N4) | Theo (mã, bên lo) | Theo **(bản cha, mã, bên lo)**, đúng `03-truy-xuat.py`: Kho cần mã cha của từng dòng; hai ca gốc không đổi số | 10 |
| Luật 15 thể tích với khối lượng | Không nói chiều | Hai chiều | 11 |
| Luật 7 *kiểm khi đổi ghim* (rà N5) | Kiểm vòng lặp khi đổi ghim | **Không** gọi riêng: cạnh của đồ thị theo mã, ghim không đổi cạnh nên không thể sinh vòng; đổi ghim nằm trong lưu dòng nên kiểm vẫn chạy | 6 |
| `tab_bom.code` | VARCHAR(50) | VARCHAR(64) | 16 |
| Đầu ra bung lượng | Mã, lượng, đơn vị, bên lo, số tầng, mã cha | Thêm `effective_supplied_by`, `child_bom_id`, `is_stock_item`; ba trần | 22, 23 |

## 11. Sửa theo rà cổng 2 (bản 0.2)

| Mục rà | Sửa ở |
|---|---|
| B1 `flush_or_conflict` | Quyết 21; phase-01 mục 3.1, 12; phase-03 ca *Bài canh flush*, ca (M-T) 8 |
| B2 tràn số, nổ dòng | Quyết 10, 22; phase-01 mục 6; phase-03 E15, E16, ca `POST /explode` |
| N1 che nhật ký thay đổi | Quyết 19; phase-01 mục 9, 10.2; phase-03 ca *Nhật ký* |
| N2 tên khóa theo database | Quyết 4; phase-01 mục 3.1 |
| N3 mã sinh trùng, nới 64 | Quyết 16; phase-01 mục 2, 3.2; phase-03 C10b |
| N4 gom theo bản cha, bên lo kế thừa | Quyết 23; mục 10; phase-01 mục 6; phase-03 E18 |
| N5 ghim không kiểm vòng | Mục 10 |
| N6 rollback trước nhả khóa, hai kết nối, nhật ký sau commit, P7 khóa từng bản | Quyết 19, 24; mục 8 |
| N7 ca thiếu | phase-03 mục 3 (dòng C10b, *Danh sách và tra ngược*, *Đầu vào bung*, *Thẻ*, *Mã không phân biệt hoa thường*) |
| Gợi ý: ca ruột 500 ML, công thức hệ số trong docstring, câu lỗi quá 10 tầng nêu chuỗi | phase-01 mục 3.5, 6; phase-03 E17 |

