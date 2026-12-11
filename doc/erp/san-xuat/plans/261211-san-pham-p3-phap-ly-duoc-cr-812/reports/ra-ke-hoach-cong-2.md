# Rà độc lập cổng 2: kế hoạch P3 phần Sản phẩm, pháp lý (duoc-CR-812)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | Agent rà (code-reviewer) | Hiệu lực | duoc-CR-812-san-pham-p3-phap-ly |

Đối tượng rà: `plan.md`, `phase-01-du-lieu.md`, `phase-02-man-hinh.md`, `phase-03-kiem-thu.md` bản 0.1. Đối chiếu: tệp 01 bản 1.2 (mục 4.0, 4.8, 5,
6.8, 8, 9, 10, 11.4, 11.5, 15), tệp 02 (B10, B11), tệp 03 (C5, C21, C25, D8, E8, F1, F2, F11), README phần Sản phẩm, bản chạy được
`03-truy-xuat.py`, hai lượt rà cổng 2 và hai lượt rà mã của P1, P2, mã nguồn nhánh `feature-product` (đầu `062015d92`), MySQL local
`procurement`, `prod_snap`, `sp_thu` (chỉ đọc) và database tạm `rv_p3` (đã xóa). Không sửa kế hoạch, không viết mã, không commit.

**Kết luận: Đạt sau khi sửa các mục Chặn.**

Kế hoạch bám thiết kế rất sát (đúng chín bộ mã, năm bảng, bốn bước 6.8, ba loại tệp, quyền PUBLIC, mười hai chỗ khai quyền), đã tránh
được phần lớn bẫy P1, P2 (migration chạy lại được, không seed, không `raise` sau DDL, chỉ kiểm *đang dùng* khi đặt mới, `fk_db`, bài canh BB-4
không miễn trừ, danh sách CHO cho script M). Còn **một chỗ viết sai bài học khóa dòng của P2** (kéo theo ca (M) xanh giả) và **hai chỗ làm bài
canh đỏ ngay lần chạy đầu**; ba điểm này phải sửa chữ trong kế hoạch trước khi lập trình. Không có mục nào chặn hướng đi.

## 1. Số đo đã kiểm lại

| Điều | Kết quả | Ý nghĩa |
|---|---|---|
| Gắn khóa ngoài `legal_name_id` lên `tab_product` (6.881 mã chép từ `prod_snap`, MySQL 8.0.46, `foreign_key_checks` mặc định) | **109 ms**; không sinh chỉ mục mới (chỉ `ix_tab_product_legal_name` của P1 đỡ khóa ngoài) | Rủi ro *khóa bảng lúc deploy* của plan.md mục 8 đúng là thấp. Nguy cơ thật là chờ khóa siêu dữ liệu (N6), không phải thời gian chép |
| `CHECK ck_legal_scope_one` cùng `ON DELETE RESTRICT` ở bốn khóa ngoài của phạm vi | MySQL nhận; chèn dòng một đối tượng được, chèn dòng không đối tượng báo `3819` | Điều kiện `(a IS NOT NULL) + (b IS NOT NULL) + ... = 1` chạy được cả MySQL (không lỗi 3823 với RESTRICT) |
| Hàm kiểm trên `sp_thu` (bản nạp thật 10/12, schema chạy thử), tính cho **cả 5.712 mã gắn tên một lượt** theo mẫu `03-truy-xuat.py` | 96 ms | D8 (T7, trang đầu) và `POST /api/legal-checks` 200 mã dư xa ngưỡng 200 ms; kế hoạch không cần chỉ mục thêm |
| Quy mô thật của `sp_thu` | 270 tên, 375 hồ sơ, 1.003 giấy, 878 bên, 295 dòng phạm vi, 5.712 mã gắn tên | Dữ liệu tổng hợp của (M) (262/366/~1.000/~6.000/300) đúng quy mô. Tệp 01 mục 10.1 ghi *khoảng 2.000 giấy* là ước lượng cũ, không phải số đo |
| `sp_thu` không có `alembic_version` | Là bản dựng từ `01-schema.sql` chạy thử, không phải từ migration `phaply812` | Số đo D8 trên `sp_thu` chỉ đo hình dạng truy vấn, **không chứng minh migration** (xem N5) |
| Bài P1 `test_legal_name_id_has_no_foreign_key` | Có, và sẽ đỏ khi gắn khóa ngoài | Xem B2 |
| Thứ tự định tuyến `PUT /api/products/legal-name` so với `/{pid}` | An toàn: router sản phẩm chỉ có GET, PATCH, DELETE trên `/{pid}`, không có PUT; Starlette dùng khớp đầy đủ trước khớp một phần | Không cần đặt thứ tự `include_router` đặc biệt |

## 2. Chặn (phải sửa kế hoạch trước khi lập trình)

### B1. Bài học khóa dòng của P2 bị viết ngược; ca (M) tương ứng sẽ xanh giả

- `phase-01-du-lieu.md:75-77` (hồ sơ): *khóa dòng tên `FOR UPDATE` rồi mới đọc `MAX(record_no)` (MySQL repeatable-read: đọc thường sau khi khóa
  thấy ảnh chụp cũ)*. `:78` (bên) và `:82` (phạm vi): *khóa dòng hồ sơ trước* rồi đọc bộ hiện có để tính phần chênh. `:221` ở bảng bẫy:
  *Khóa dòng cha **trước**, rồi mới đọc*.
- Thứ tự không cứu được. Engine không đặt mức cô lập (`core/database.py:39`), mặc định REPEATABLE-READ; mỗi request đã đọc `user`, quyền, bản
  ghi cha ở dependency **trước** khi vào service, nên ảnh chụp đã lập. `SELECT ... FOR UPDATE` đợi lock rồi đọc bản mới nhất, nhưng câu
  `SELECT MAX(record_no)` hay `SELECT` các dòng bên / phạm vi **ngay sau đó là đọc thường** và vẫn thấy ảnh chụp cũ. Bài học P2 (rà mã N1) và
  bộ nhớ dự án (CR-628, CR-676, CR-717) đều chốt cách sửa là **bản thân câu đọc phải là đọc khóa** (`with_for_update()`), không phải đổi thứ tự.
- Hậu quả: hai người cùng thêm hồ sơ cho một tên ra hai `record_no` bằng nhau (nhãn *hồ sơ 2* trùng, chỉ mục không duy nhất nên không báo);
  hai `PUT` song song cùng một hồ sơ tính phần chênh trên ảnh cũ, một bên bị ghi đè hoặc sinh dòng bên / phạm vi trùng mà luật 21 cấm.
- **Ca (M) ở `phase-03-kiem-thu.md:24` sẽ xanh giả.** *Hai luồng cùng tạo hồ sơ cho một tên: hai số khác nhau* chạy bằng script với phiên mới, câu
  đầu của mỗi luồng là chính `FOR UPDATE`, nên chưa có ảnh chụp, câu `MAX` sau đó đọc bản mới nhất: đạt, trong khi đường HTTP thật hỏng.
- Sửa kế hoạch: (a) `MAX(record_no)` và việc đọc dòng bên, phạm vi hiện có đều dùng đọc khóa (`select ... with_for_update()`), sửa lại ba câu
  trên và dòng 221; (b) ca (M) phải **đọc một bảng khác trước khi vào service** (mô phỏng dependency xác thực) rồi mới gọi hàm, hoặc đi qua
  `TestClient` thật; ghi rõ trong ca. Kèm một ca (M) cho `PUT parties` song song.

Ghi chú mức: P2 xếp cùng loại là Nên sửa; ở đây xếp Chặn vì kế hoạch ghi **đích danh sai cách** và tự nhận đã áp bài học, nên người lập trình sẽ làm đúng như chữ.

### B2. Hai bài canh của bộ đã có sẽ đỏ ngay, kế hoạch không liệt kê

- `test/backend/test_san_pham_p1_don_vi_cr809.py:164` `test_legal_name_id_has_no_foreign_key` chèn `Product(legal_name_id=12345)` và khẳng định
  **không** có khóa ngoài (chú thích *P3 mới thêm khóa ngoài*). Sau P3 với `fk_db` bài này ném `IntegrityError`. Phase-03 mục 2 chỉ nói *bộ P1
  không đỏ thêm*; phải ghi rõ bài này được **đảo** (thành: id lạ thì `IntegrityError`, NULL thì được) trong cùng commit.
- `test/backend/test_san_pham_p1_bo_ma_va_cot_cr809.py:70, :115, :171` khẳng định `legal_name_id` có ở `ProductOut`, không có ở schema ghi;
  giữ nguyên là đúng với quyết 3, nhưng phase-03 dòng *Hợp đồng* (`:35`) nên chỉ rõ giữ danh sách khóa cũ của P1 để bài này canh.
- Sửa kế hoạch: thêm vào mục *Sửa* của `phase-01` mục 9 và vào ca *Cấu trúc* hai bài P1 nói trên.

### B3. Bài khai `entity_models.py` mâu thuẫn với luật của chính tệp đó

- `phase-01-du-lieu.md:204` (mục 7 dòng 3): thêm `"legal_name": ("app.modules.legal_name.model", "LegalName")` vào `core/entity_models.py`, trong khi
  dòng 2 khai `legal_name` là `PUBLIC`.
- `core/entity_models.py:19-23` (docstring): *Entity khai `PUBLIC` ở `SCOPE_FIELDS` **KHÔNG** có mặt ở đây*; `.claude/skills/them-entity-moi/SKILL.md` bước 3 nhắc
  lại. `modules/audit/controller.py:123-128` coi `model_of(...) is None` là *entity không lọc theo dòng*. Khai thêm làm `model_of("legal_name")` trả `LegalName` và
  `scope_condition` chạy với một entity PUBLIC: không lỗi hôm nay, nhưng phá hợp đồng của tệp và bài canh phía test (`scope_factory.ENTITY_MODEL_PATHS`,
  `test_pham_vi_luat_bat_bien.py:62-71` đã viết đúng chiều ngược *khai PUBLIC thì bỏ khỏi map*).
- Sửa kế hoạch: bỏ dòng 3 của mục 7 (còn mười một chỗ), sửa số đếm ở `phase-01` mục 7 và câu *mười hai chỗ* nếu có.

## 3. Nên sửa

| # | Vấn đề | Dẫn chứng | Đề xuất |
|---|---|---|---|
| N1 | **`best` của bước 4 phải bỏ hồ sơ không giấy.** Bản chạy được dùng `MIN(CASE WHEN áp AND rs.st>0 THEN rs.st END)` (`03-truy-xuat.py:252`). Mục 4 của plan (`phase-01:160-164`) chỉ ghi `COALESCE(MAX(state),0)` cho hồ sơ và *tốt nhất* cho mã, không nói loại `st = 0`. Làm theo chữ (MIN trên mọi hồ sơ áp) thì mã có một hồ sơ chưa nhập giấy cạnh một hồ sơ hết hạn ra `0 + 2 = 2` (*đủ, chuyển tay*) thay vì *hết hạn*. Ca C25 (`phase-03:18`) có *hồ sơ không giấy ra 0* và *áp dụng đều không giấy ra legal_status* nhưng thiếu ca **trộn** | `phase-01:160-164`; `phase-03:18`; `03-truy-xuat.py:252-253` | Ghi tường minh: `best` chỉ xét hồ sơ áp có `st > 0`, `n_app` đếm cả hồ sơ không giấy. Thêm ca: một hồ sơ không giấy + một hồ sơ hết hạn ra *hết hạn* (7); hai hồ sơ không giấy ra `legal_status` |
| N2 | **Tham số ngưỡng không có đường tiêm cho bài kiểm, và thêm một truy vấn.** Chữ ký hàm (`phase-01:151`) không có `warn_days`; ngưỡng đọc từ `app_settings`, có cache theo thời gian và tiến trình. Hai ca nhạy: *đổi ngưỡng sang 90* (`phase-03:17`) phải xóa cache; *đếm truy vấn bằng 1* (`:21`) lệch khi cache nguội (một truy vấn đọc `tab_setting` trong phần đếm). `app_settings._cast` còn nuốt lỗi thành `0` (`app_settings.py:232-234`): ngưỡng 0 làm dải *sắp hết hạn* biến mất | `phase-01:60,151`; `phase-03:17,21`; `core/app_settings.py` | Thêm tham số `warn_days: int \| None = None` (mặc định đọc cấu hình **một lần ở controller**, ngoài phần đếm); kẹp ngưỡng về `[1, 3650]` khi đọc; ca (S) đổi ngưỡng bằng tham số, không bằng cache |
| N3 | **Khai thiếu ô trên màn Cấu hình hệ thống.** Kế hoạch chỉ thêm khóa vào `REGISTRY` và `config.py` (`phase-01:60`) nhưng nói *ngưỡng ở sổ cấu hình*. Màn Cấu hình lấy ô từ `modules/setting/service.py` `FIELDS` (mẫu `labor_contract_warn_days`, `:241-251`, có `min`/`max`); không có dòng ở đó thì khóa không sửa được trên giao diện, và `PUT` không kiểm dải. Cũng nhớ bẫy *màn Lưu gửi mọi ô* (ô để trống phải được chấp nhận, `setting/service.py:355-359`) | `phase-01:60`; `modules/setting/service.py:241,340-362` | Thêm dòng `FIELDS` (`group: "system"`, `type: "int"`, `min 1`, `max 3650`, nhãn tiếng Việt) vào danh sách *Sửa*; ca (S) lưu trống, lưu 0, lưu 90 |
| N4 | **Ca (M) tạo hồ sơ chạy tay không đi qua dependency** (đã nêu ở B1) và các ca (M) khác chạy bằng script cũng không mô phỏng được `FOR UPDATE` + ảnh chụp. Cũng chưa có ca (M) cho: xóa tên có hồ sơ có giấy có dây tệp **qua HTTP** (cascade ORM cộng cascade DB); `PUT scopes` hai luồng; `PUT` gắn tên 500 mã song song với xóa mã | `phase-03:24,29` | Thêm các ca (M) này; chạy một phần qua `TestClient` đối với MySQL thật (đã có tiền lệ ở P2) |
| N5 | **Script (M) cho phép `sp_thu` ghi.** `phase-01:224` và `phase-03:9`: script `kiem_san_pham_p3_mysql.py` chỉ nhận database tên bắt đầu `sp_` hoặc `rv_`. `sp_thu` bắt đầu bằng `sp_` và là **bản nạp thật 10/12**, không tái dựng nhanh; trong khi cùng script vừa dựng dữ liệu tổng hợp, vừa chạy `alembic downgrade`, vừa là công cụ đo D8 trên `sp_thu` (`phase-03:31`). Gõ nhầm `--db sp_thu` là xóa / lùi / chèn trên bản thật. Ngoài ra `sp_thu` không có `alembic_version` (đo ở mục 1), nên đo trên đó không kiểm chứng migration | `phase-01:224`; `phase-03:9,31,55`; P2 rà mã G5 | Hai chế độ: *ghi* chỉ nhận tiền tố hẹp `sp_p3_` / `rv_` (loại `sp_thu` tường minh); *đo chỉ đọc* là hàm riêng, mở kết nối `READ ONLY` (`SET SESSION TRANSACTION READ ONLY`), không có đường tới `CREATE/ALTER/INSERT/DELETE`. Ghi vào kế hoạch rằng D8 trên `sp_thu` chỉ đo hình dạng truy vấn |
| N6 | **Chờ khóa siêu dữ liệu khi gắn khóa ngoài.** `lock_wait_timeout` của MySQL local và mặc định là 31.536.000 giây (đã đo). `ALTER TABLE tab_product ADD FOREIGN KEY` cần khóa siêu dữ liệu độc quyền trên `tab_product` **và** `tab_legal_name`; một giao dịch dài (việc Celery, phiên Adminer, bản `api` cũ chưa tắt) giữ đọc `tab_product` thì `start.prod.sh` (`set -e`) **treo** chứ không lỗi, lần khởi động nối tiếp đứng im. Thời gian chép (109 ms) không phải vấn đề | `phase-01:55`; `plan.md:` rủi ro dòng 1 | Trong migration đặt `SET SESSION lock_wait_timeout = 60` trước DDL của bước 7 (hết hạn thì lỗi, bước chạy lại được), ghi vào docstring cùng cách gỡ khi kẹt (`SHOW PROCESSLIST`); ca (M) mô phỏng một giao dịch mở rồi chạy migration |
| N7 | **Lùi bỏ khóa ngoài theo tên.** `phase-01:57` nói bỏ `fk_tab_product_legal_name`. Cơ sở dữ liệu dựng bằng `create_all` + `stamp head` (`start.prod.sh:35-38`, conftest) có khóa ngoài tên tự sinh; khóa ngoài do chính migration gắn mới có tên này. P1 đã có khuôn dò theo **cột** (`sanpham809:342`). Bước 7 *kiểm bằng `insp.get_foreign_keys`* cũng cần dò theo cặp (cột, bảng được trỏ), không theo tên | `phase-01:55,57`; `sanpham809_san_pham_p1.py:342,459` | Dò khóa ngoài theo `constrained_columns` + `referred_table` ở cả lên và lùi (dùng lại hàm của P1) |
| N8 | **`PUT` bên / phạm vi gọi `get` từng dòng.** Tối đa 50 bên, 200 phạm vi, mỗi dòng đặt mới kiểm công ty / nhà cung cấp / thương hiệu / mã *có thật và đang dùng* (`phase-01:78-85`): viết ngây thơ là tới ~200 truy vấn một lần lưu. Trần 200 cũng là trần API; `P7` nạp bằng script (không qua trần) nhưng sẽ bị `is_processor` chặn (xem G3) | `phase-01:78-85`; `core/base_controller` luật 3 mục 10.4 | Gom id theo chiều rồi một truy vấn `IN` cho mỗi chiều; ca đếm truy vấn cho `PUT scopes` 200 dòng |
| N9 | **Lan đổi tên xuống mã chạy vòng ORM, không trần.** `phase-01:114` (*khuôn lan tên đơn vị*) nạp mọi mã mang tên đó; với dữ liệu thật mỗi tên trung bình ~21 mã nhưng bộ theo dõi sẽ ghi từng dòng. Tên nhiều mã nhất (nhiều trăm) thành vài trăm dòng nhật ký trong một yêu cầu `PATCH` tên. Không sai, nhưng nên biết và đo | `phase-01:114`; `sync_rules.py:119-124` | Ghi trần dự kiến và thêm ca (M) đo đổi tên một tên có 1.000 mã; nếu quá 1 s, chuyển sang cập nhật gom có ghi một dòng nhật ký tóm tắt |
| N10 | **Quyền lọc `apply_scope` ở các controller nhỏ chưa được nêu.** Kế hoạch tuyên bố *không xin miễn trừ BB-4* (`phase-01:194`) nhưng chỉ chỉ ra `get_scoped` cho lấy một bản ghi. BB-4 là **bài đếm chuỗi** trong mọi `*controller*.py` (`test_pham_vi_luat_bat_bien.py:410-449`): `check_controller.py` (POST kiểm) và `document_controller.py` (T7 `expiring`) chỉ gom số liệu, nếu không có lời gọi `apply_scope` / `get_scoped` / `scope_condition` thật thì bài đỏ, và một lời gọi chỉ để qua bài là chính điều bài canh cấm | `phase-01:24-26,194`; BB-4 | Nêu cụ thể: `check_controller` gọi `apply_scope(query(Product.id), Product, "product", ...)` để loại id lạ trước khi tính; `expiring` bọc truy vấn bằng `apply_scope(..., LegalDocument, "legal_name", ...)`. Cả hai là lọc thật dù PUBLIC |
| N11 | **README sẽ tự mâu thuẫn sau P3.** README hàng P3 (`:88`) ghi *tệp đính kèm của giấy tờ*, hàng P6 (`:91`) vẫn ghi *Hai khóa quyền mới, ba loại đối tượng tệp*. Plan chuyển khóa `legal_name` và cả ba loại tệp sang P3 (hợp lý, xem mục 5) nhưng chỉ ghi *README (cổng P3)* chung chung | `README` các dòng 88, 91; `plan.md` mục 6 quyết 1, 8 | Ghi cụ thể trong danh sách tài liệu: README hàng P6 còn `bom`, hàng P3 nhận `legal_name`, F1, F2 *một phần*, F11 trọn; tệp 03 dòng F1, F2 chú thích *phần `legal_name` xong ở P3* |

## 4. Gợi ý

- **G1. Xóa mã qua nhiều đường, chỉ một đường được `commit_or_conflict`.** `phase-01:129` đổi `delete_product` (`product/service.py:122-127`) nhưng xóa nhiều
  (`product/controller.py:101`), CSV và Excel cũng `commit` riêng; một dòng phạm vi chèn đúng giữa lúc đếm và commit vẫn là 500 ở ba đường kia. P2 rà mã G6 cùng loại.
- **G2. Thiếu `revert_blockers` cho hoàn tác lô Công ty / Nhà cung cấp.** Adapter Excel của hai danh mục này (`catalog_import.py:247,306`) không có hook; hoàn tác lô xóa bản ghi do lô tạo, nếu nay đã là bên / phạm vi
  / công ty nhận hóa đơn của một hồ sơ thì chạm khóa ngoài RESTRICT. Dòng *xóa* thường đã được `except Exception` bắt (`:555-560`), chỉ hoàn tác là rơi. Cùng lớp lỗi P1 đã sửa cho Đơn vị / Phân loại
  (`reference_revert_blockers`); nếu không muốn làm ở P3 thì ghi vào nợ.
- **G3. `supplier_id` của phạm vi đòi `is_processor` khi đặt mới** (`phase-01:84-85`) là luật kế hoạch tự thêm, không có ở mục 8 tệp 01. Hợp lý cho API, nhưng script nạp P7 phải gán cờ trước (tệp 01 mục 15.2 dòng 5:
  ánh xạ nơi gia công sang nhà cung cấp là dữ liệu do người cung cấp); ghi vào việc cho P7 để khỏi vấp 400.
- **G4. `document_url` (500 ký tự) hiển thị thành liên kết ở P9.** Nên kiểm schema chỉ `http://`, `https://` hoặc chữ trơn không có dấu hai chấm kiểu `javascript:`; người có `legal_name.write` đặt được giá trị, người đọc thì nhiều hơn. Một dòng ở `schema_record.py` + một ca.
- **G5. Hai hồ sơ cùng tên khác mức *ngưng kinh doanh***: quyết 6 và câu 3 để `biz_status` không ảnh hưởng hàm kiểm, còn T7 mặc định chỉ hồ sơ `biz_status = 1` (B11). Mã có một hồ sơ *ngưng sử dụng* với giấy hết hạn sẽ ra
  nhãn *hết hạn* ở hàm kiểm nhưng không vào danh sách nhắc gia hạn. Chấp nhận được (chỉ cảnh báo), nhưng ghi một dòng cho người dùng ở phần *Khác với cách làm hiện tại* để P9 khỏi bị hỏi.
- **G6. Nhập Excel sửa chữ tên pháp lý của mã đã gắn** (quyết 4, câu 1) im lặng chép lại: dòng nhập báo *cập nhật* nhưng giá trị không đổi. Nên thêm một dòng cảnh báo mức INFO vào nhật ký lô (không phải lỗi) để người nhập hiểu vì sao.
- **G7. Chặn xóa công ty gộp.** `company/merge_service.py` tự dò cột có chữ `compan` (đúng, `invoice_in_company_id` được chuyển), nhưng gộp có thể sinh **hai dòng phạm vi trùng** (cùng hồ sơ, cùng `company_id`) mà luật 21 cấm và khóa duy nhất không chặn được. Ghi vào ca kiểm gộp hoặc dọn trùng sau gộp.
- **G8. Ô chọn tên pháp lý cho người không có `legal_name.read`.** Tệp 01 mục 9 đã nói *ô chọn nơi gia công đi đường riêng chỉ trả mã và tên*; ô chọn **tên pháp lý** trên màn mã (P9) cũng cần đường rút gọn gác `product.read` hoặc `legal_name.read`, và kế hoạch `phase-02:24` chưa ghi. Thêm vào bảng *Việc để P9 nhận*.
- **G9. Dòng 6.8 `ProductLegalDisplay` 1 và 2 đi theo `legal_status` tay.** Sau khi gắn tên có hồ sơ có giấy, nhãn đổi theo giấy; mã đã được người phụ trách chuyển *đủ (2)* trước đó vẫn lưu `legal_status = 2` nhưng không còn hiện. Hợp thiết kế, nhưng ca C5 nên có một mã *đủ, chuyển tay* rồi gắn tên có giấy hết hạn để chứng minh nhãn đổi mà `legal_status` không bị ghi.
- **G10. Import vòng.** `product/legal_name_sync.py` được `sync_rules.py` gọi, và `sync_rules.py` được `core/database.py:68` import lúc nạp; cho `legal_name_sync` import `LegalName` ở **đầu tệp** chỉ an toàn nếu `legal_name/model.py` chỉ import `core.base_model` (như `product/model.py`). Chốt bằng một dòng trong plan (P1 gợi ý 9).
- **G11. `record(...)` mặc định commit** (`core/audit.py:27`). Gọi `legal_change` sau `db.commit()` của lần lưu (như `delete_product`) để không nhả khóa dòng giữa chừng; hoặc `commit=False` khi còn trong giao dịch.
- **G12. Gộp công ty và tên mã sinh.** Quyết 11 nêu mẫu `MEKONGVIL-5SC`: đây là **tên thật** (có trong tệp 01 mục 4.8 và đặt ở ca *Ghi tên* của `phase-03:23`), trong khi `phase-03:11` và `plan.md:123` cấm chép giá trị thật vào bài kiểm. Đổi sang tên giả (*Tên thử L9001* sinh `TEN-THU-L9001`) ở quyết 11 và ca *Ghi tên*; tệp 01 mục 4.8 là chuyện của thiết kế, không chặn.

## 5. Các điều tự quyết và năm câu chờ chốt

| Mục | Đánh giá | Ghi chú |
|---|---|---|
| Quyết 1: khóa `legal_name` ngay ở P3 | **Hợp lý, nên giữ.** `product.read` là quyền mọi tài khoản; không có khóa riêng thì năm đường đọc / ghi hồ sơ và bản quét giấy phải gác bằng `product` và lộ ra cả công ty. Trái README chỉ ở chỗ chuyển sớm, không phá thiết kế: README hàng P3 đã gán F11 cho P3 và F11 cần cha `legal_name` | Phải cập nhật README (N11); `admin` có đủ nhờ `ensure_admin_role` (`seed.py:1119`), `pur_manager` không nhận vì `_SYS_ENTITIES` (`seed.py:217,289`) |
| Quyết 2: `legal_status` vẫn gác `product.write` đến P6 | Chấp nhận (chốt P1). Rủi ro cũ: ai có `product.write` đặt được *đủ (2)* | Không thêm việc ở P3 |
| Quyết 3: đường gắn tên riêng, PATCH cũ không nhận `legal_name_id` | Đúng; khớp `ProductUpdate` P1. Người chỉ có `legal_name.write` không có `product.write` vẫn đổi được `legal_name_id` và chữ `legal_name` của mã: đúng ý, ghi vào bảng khác biệt | Cần `product.read` để `apply_scope` ra mã (không thì mọi id thành *id lạ*); chấp nhận vì mọi tài khoản có |
| Quyết 4: id thắng chữ, không 400; id về NULL giữ chữ | **Chấp nhận** ngoại trừ một khác biệt với hai cặp có sẵn: `_sync_pair` (`sync_rules.py:182-185`) khi id về trống **xóa luôn chữ**; cặp mới giữ chữ. Có lý (chữ là thứ Thu mua hiển thị, 850 mã). Nên ghi đối chiếu để người đọc mã P1 không tưởng nhầm | Xem G6 |
| Quyết 5: dọn mồ côi bằng đặt NULL, không `raise` | **Đúng và an toàn.** Bảng cha vừa tạo rỗng nên mọi id khác NULL chắc chắn mồ côi; ghi log số đếm; chạy lại được. Thao tác phá dữ liệu duy nhất (mất liên kết) chỉ xảy ra trên dữ liệu viết tay ngoài API | Không đổi |
| Quyết 6, 7 | Đúng thiết kế; xem N1, N2 | |
| Quyết 8: ba loại tệp ở P3 | Hợp lý (F11 là của P3 theo README). Nhớ `delete_product_links` đổi `==` thành `in_` (một chỗ, đúng cho cả năm đường xóa) | |
| Quyết 9, 10 | Đúng luật 6 của `san-xuat-tai-lieu-va-thiet-ke`; xem B1 | |
| Quyết 11, 12, 13, 14 | Đúng; xem G12, G11 | |
| Câu 1 (chép lại hay báo lỗi) | Mặc định chép lại là an toàn hơn 400 vì CSV / Excel cũ không có ô báo lỗi theo dòng cho luật này | Xem G6 |
| Câu 2 (ai sửa trước P6) | Chỉ `admin` là đúng cho thời gian đầu | |
| Câu 3 (hồ sơ ngưng kinh doanh có bị loại không) | Mặc định *không loại* chấp nhận được, hậu quả chỉ là nhãn cảnh báo; T7 và hàm kiểm đang lệch nhau, xem G5 | Không nguy hiểm |
| Câu 4 (một ngưỡng 180 ngày) | Đúng thiết kế (mục 15 điều 13) | Cần N3 |
| Câu 5 (xóa tên đang gắn mã) | Chặn, đúng; cùng luật 1 mục 8 | |

**Điểm nguy hiểm duy nhất** trong các điều tự quyết là quyết 9 và 10 khi đi kèm cách khóa sai ở B1; phần còn lại chỉ ảnh hưởng nhãn cảnh báo, không đụng dữ liệu hay tiền.

## 6. Ca kiểm xanh giả và ca còn thiếu

| Ca | Vấn đề |
|---|---|
| Hai luồng tạo hồ sơ (M) | Xanh giả (B1) |
| Ca kiểm `C5` bằng bài canh soi mã *không `HTTPException` từ kết quả kiểm* | Chỉ là so chuỗi; vô nghĩa nếu ai ném lỗi bằng đường khác. Giữ ca hành vi ở cùng dòng (lưu mã, đổi `legal_status`, gắn tên đều 200) làm ca chính; bài soi mã chỉ là phụ |
| Số truy vấn bằng 1 | Lệch khi cache cấu hình nguội (N2) |
| `Cấu trúc, migration` (S) soi model | SQLite không chạy được `ALTER ... ADD FOREIGN KEY`; mọi phần *khóa ngoài thật* của migration chỉ chứng minh được ở (M). Kế hoạch đã gán (M); đừng để (S) đạt rồi tính là xong |
| Migration chạy lại / dừng giữa chừng | Cần thêm ca *dừng sau bước 5* (năm bảng có, chưa gắn khóa ngoài) rồi chạy lại, và *dừng sau bước 6* (đã đặt NULL, chưa gắn khóa) |
| Mồ côi `legal_name_id` rác trước khi lên (S) | Bước 6 dùng `UPDATE ... NOT IN (SELECT id ...)`; trên SQLite chạy được, nhưng bước 7 không. Tách bước 6 thành hàm thuần nhận kết nối để (S) kiểm riêng, bước 7 kiểm ở (M) |
| D8 trên dữ liệu tổng hợp | Không biết *độ lệch phân phối*: mã dùng chung tên (hơn 1.000 mã một tên) làm số mã bị ảnh hưởng nhảy. Sinh dữ liệu tổng hợp có một tên rất lớn (đúng đuôi dài thật) rồi đo |
| Ca C25 mã có tên nhưng `product.brand_id` NULL | Có (*mã thương hiệu trống bỏ qua chiều thương hiệu*); thêm cặp ngược (hồ sơ giới hạn thương hiệu A, mã chưa có thương hiệu: không loại) để chứng minh đúng bước 3b |
| Bài P1 đảo (B2) | Cần cho `fk_db` |

## 7. Việc đã soát và thấy đúng

- Bốn bước 6.8 khớp `03-truy-xuat.py`: biên 181 ngày là còn hạn (`valid_to > today + 180` tương đương `>= today + 181`), `valid_to >= today` là sắp hết, quá hạn có `is_renewing` là 4, vô hạn là 1, loại 3 và 4 không ngày là 1, loại khác không ngày là 3; hồ sơ lấy `COALESCE(MAX,0)` với bẫy `LEFT JOIN`; hiện trên mã `best + 2`.
- `NO_EXPIRY_DOC_TYPES = {3, 4}` đúng, loại 5 xét hạn đúng chốt 10/12.
- Sổ loại tệp: ba dòng khai ở `file_registry` (`:14-64`), `PRIVATE_ENTITIES` (`:150`), `parent_records` (`attachment_scope.py:42`, mẫu `customs_pesticide` có kiểm tồn tại ở `:175-180`); bài canh `test_pham_vi_dinh_kem_b08.py` (mọi dòng `FILE_POLICY` phải tra được cha) và sàn 50 MB (`test_attachment_ext.py:61`, `product_artwork` cho `cdr` đúng, `product` giữ 5 MB) khớp.
- `product/service.py:118-136` `delete_product_links` thật sự là nơi chung của cả năm đường xóa (xác nhận ở rà mã P2), nên một chỗ sửa là đủ; `product/service.count_references` nhận mã chuỗi nên cần tra id (kế hoạch ghi đúng).
- Sổ chặn xóa: `reference_guard.register` nối thêm theo entity (`reference_guard.py:48-52`); nhãn `_LABELS.setdefault` nên khai thêm `company`, `product_brand` ở tệp mới không đè nhãn cũ. `stock/references.py` là khuôn đã chạy thật.
- Bảy sổ quyền của skill *them-entity-moi* đều có mặt trong mục 7 của phase-01 (trừ lỗi B3): `permissions.py`, `scoping.py` + `BB3_PUBLIC_CO_LY_DO`, `seed.py _SYS_ENTITIES`, `permission-types.ts` + `permission-groups.ts` (nhóm `production-stock` có thật, `permission-groups.ts:54`), `action_catalog.py`, `test_canh_do_dai_o_chu_cr538.py`, `test_pham_vi_duong_vong.py`. Số đếm `95 -> 96` đúng (`test_pham_vi_khai_du_b07.py:220-221`); `test_dong_bo_giao_dien_v2.py:104` so khớp độ dài giao diện.
- Cặp `legal_name_id ↔ legal_name` đi vào `before_flush` cạnh hai cặp có sẵn mà không thêm truy vấn khi mã không đụng cột (`_sync_pair` thoát sớm), đúng khuôn N1 của P1.
- Định tuyến `PUT /api/products/legal-name` không va `/{pid}` (mục 1).
- Không có dữ liệu thật trong tài liệu kế hoạch ngoài mẫu `MEKONGVIL-5SC` (G12); các con số chỉ là số đếm.

## 8. Ước lượng

Kế hoạch 8 ngày. Sau khi thêm B1 đến B3, N1 đến N11 và các ca (M) bổ sung: khoảng **9 ngày** (bước 5 +0,5 cho ca trộn và tham số ngưỡng, bước 7 +0,5 cho các ca (M) qua `TestClient`).

## 9. Điều chưa rõ

1. Chủ dự án có muốn T7 và hàm kiểm cùng loại hồ sơ *ngưng sử dụng* (G5) không, hay để lệch như kế hoạch?
2. Ô chọn tên pháp lý ở màn mã (P9) dùng quyền nào cho người không có `legal_name.read` (G8)?
3. Hoàn tác lô Công ty / Nhà cung cấp có nằm trong phạm vi P3 (G2) hay ghi nợ?

**Status:** DONE_WITH_CONCERNS
**Summary:** Rà cổng 2 kế hoạch P3 pháp lý (duoc-CR-812) so với thiết kế, mã nguồn và MySQL local; kết luận *Đạt sau khi sửa các mục Chặn* (3 Chặn, 11 Nên sửa, 12 Gợi ý). Báo cáo ghi ở `doc/erp/san-xuat/plans/261211-san-pham-p3-phap-ly-duoc-cr-812/reports/ra-ke-hoach-cong-2.md`.
**Concerns/Blockers:** Ba Chặn: (B1) kế hoạch viết ngược bài học khóa dòng của P2 và ca (M) hai luồng tạo hồ sơ sẽ xanh giả; (B2) bài P1 `test_legal_name_id_has_no_foreign_key` sẽ đỏ, chưa được liệt kê; (B3) khai `legal_name` vào `entity_models.py` trái luật PUBLIC của chính tệp. Database tạm `rv_p3` đã xóa; không đụng `procurement`, `prod_snap`, `sp_thu` ngoài truy vấn đọc.
