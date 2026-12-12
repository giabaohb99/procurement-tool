# Rà độc lập kế hoạch P4 Sản phẩm (duoc-CR-814, Định mức), cổng 2

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 12/12/2026 | agent rà (code-reviewer) | Hiệu lực | duoc-CR-814-san-pham-p4-dinh-muc |

Phạm vi: `plan.md`, `phase-01-du-lieu.md`, `phase-02-man-hinh.md`, `phase-03-kiem-thu.md` đối chiếu tệp 01 (4.4, 4.5, 5, 6.5 đến 6.7, 8, 9, 10, 11), tệp 03 (C7 đến C16, C23, C24, D4 đến D7, C1, F1, F2), bản chạy được `03-truy-xuat.py` và mã thật (`legal_name/locking.py`, `vpn_app/named_lock.py`, `core/permissions.py`, `scoping.py`, `database.py`, `change_tracker.py`, `audit/controller.py`, `seed.py`, `legal_check.py`). Không sửa kế hoạch, không commit.

## 0. Đã tự kiểm (không phải suy đoán)

- **Đầu migration**: chỉ một đầu, `phaply812` (script dò toàn `migrations/versions`); `origin/erp-v2` chưa thêm migration nào so với nhánh này.
- **MySQL 8.0.46 local** (database tạm `rv_p4`, đã xóa): dựng đúng DDL của kế hoạch (ba cột sinh `VIRTUAL`, unique `(default_slot, processor_key, purpose, company_key)`, khóa ngoài tự trỏ `replaces_bom_id`, `ON DELETE CASCADE` cho dòng, khóa ngoài RESTRICT trên cột gốc của cột sinh). Kết quả: tạo được trong một lượt; chèn bản mặc định thứ hai cùng bộ bị từ chối (1062); hai bản không mặc định cùng mã được; `SELECT DISTINCT ... JOIN ... FOR SHARE` chạy được. Isolation của máy là REPEATABLE-READ, `lock_wait_timeout` mặc định 31536000 (đúng điều kế hoạch lo). Không phát hiện vướng ở mục 1.
- **Số 6.7 tính lại độc lập bằng tay** (Decimal, nhân trước chia sau): Q = 2.000: BTPR 2.000 x 1,05 = 2.100; nhãn 2.000 + 2.000/20 = 2.100; thùng 100; NLT9001 2.100 x 52,6/1.000 = 110,46; NLT9002 2.100 x 947,4/1.000 = 1.989,54; phí 2.100. Q = 802: ruột 842,1; nhãn 802 + 40,1 = 842,1 lên 843; thùng 40,1 lên 41; NLT9001 842,1 x 52,6/1.000 = 44,29446 thành 44,294; NLT9002 797,80554 thành 797,806; phí 842,1. **Khớp tuyệt đối** với bảng phase-03 mục 2. Các ca thêm cũng khớp: E3 (2.200 / 115,72 / 2.084,28), E4 (2.142; 118,30266 thành 118,303; 2.029,3308 thành 2.029,331), E5/E6 (80,2 thành 81; 40,1 + 40,1 = 80,2 thành 81, không 82), E7 (110,46 và 21), E10 (0,0005 thành 0,001), E11 (2,1 Tấn x 52,6 = 110,46), E14 (1.604 + 80,2 = 1.684,2 thành 1.685). Không có sai lệch số.

## 1. Kết luận

**Cho đi tiếp, sau khi sửa kế hoạch ở các điểm CHẶN (B1, B2) và nên sửa (N1 đến N7).** Thiết kế dữ liệu, công thức và quyết định khóa quyền ở P4 đều đứng vững; không có lỗi số. Hai điểm chặn đều là sửa chữ trong kế hoạch, không đổi kiến trúc.

## 2. CHẶN (sửa kế hoạch trước khi viết mã)

**B1. `IntegrityError` ném ở `flush`, không ở `commit`; kế hoạch chỉ bọc `commit_or_conflict`.** (phase-01 dòng 63, 96, 104 đến 109, 277; plan dòng 118; phase-03 mục 4 ca 8, dòng 104)
Kế hoạch chủ động `flush` giữa các bước (lên hiệu lực, đặt mặc định, trước kiểm vòng lặp, lập bản lấy id), còn `commit_or_conflict` (`core/crud.py:32`) chỉ bắt lỗi ở `commit`. Lỗi duy nhất, khóa ngoài (mã bị xóa song song), hay `1213` xảy ra ở `flush` sẽ bay ra `unhandled_exception_handler` thành 500. Chính ca 8 của phase-03 (xóa mã song song với lưu dòng, mong "không 500") sẽ đỏ: xóa mã không giữ khóa tên `bom_write`, nên người đến sau vấp khóa ngoài đúng ở `flush` của dòng. Cùng lớp lỗi đã ghi ở bộ nhớ review (CR-758: 409 chỉ bọc commit thì chết).
Sửa: thêm vào phase-01 mục 3.1 một quy tắc và một hàm dùng chung `flush_or_conflict(db, message)` (bắt `IntegrityError` và `OperationalError` mã 1213, 1205; rollback; 400 hoặc 409) cho **mọi** `db.flush()` trong `bom/`; bài canh soi mã: không `db.flush()` trần trong module `bom` (như bài canh `query.delete()`). Ca (M-T) thêm: xóa mã trỏ bởi dòng đang lưu, ra 400.

**B2. Bung lượng có thể ném 500 và có thể nổ số dòng; chưa có trần.** (phase-01 mục 6, dòng 169 đến 194; quyết 10)
(a) Decimal mặc định 28 chữ số. Biên hợp lệ: `Q` 10^9, `qty` 10^12, hao hụt 100 phần trăm, `base_qty` nhỏ nhất 0,0001, đổi Tấn nhân 10^6: tích vượt 10^28, `quantize(0.001)` ném `InvalidOperation` thành 500. Dữ liệu xấu một bản định mức làm hỏng cả đường `explode` lẫn lời gọi của Kho K2.
(b) Mỗi bản tối đa 200 dòng, tối đa 10 tầng, cộng theo (bản cha, thành phần, bên lo) rồi bung từng nhánh: hai tầng "hình thoi" lặp đã cho 2^n nhánh; không có trần số dòng đầu ra. Người có `bom.read` gọi `POST /explode` là đủ làm nghẽn tiến trình.
Sửa: bung trong `decimal.localcontext()` với `prec` 60; bắt `InvalidOperation` và kết quả vượt 10^15 thành `BomOverflow` (400); trần số dòng đầu ra (ví dụ 5.000, 400 nêu "định mức quá lớn") và trần số bản chọn cho mỗi tầng; thêm ca E15 (qty lớn, Tấn) và E16 (hình thoi 15 tầng đôi, bị chặn bằng trần).

## 3. NÊN SỬA

**N1. Quyết 19 để lộ công thức qua nhật ký thay đổi (che cột tại `change_tracker`).** (plan dòng 91; phase-01 mục 10.2; so `change_tracker.py:97 _table_field_denylist`, P3 rà mã N2)
P3 đã che `tab_legal_*` ở bộ theo dõi vì "nhật ký hệ thống không được thành đường vòng đọc khóa riêng". Tệp 01 mục 9 nói thẳng người xem nhật ký thay đổi mà không có `bom.read` bị che trường `tab_bom_line`. Kế hoạch bỏ che để giữ lịch sử F9 và dời che sang P6: giữa P4 và P6, bất kỳ ai giữ `change_log` (vai tùy biến tick tay) đọc `qty`, `component_id`, `loss_pct`, `density` của công thức ruột. Chấp nhận được **chỉ khi** ghi rõ là rủi ro đã nhận. Hai cách: (a) che `qty, loss_pct, density, component_id, component_code, component_text, same_as_product_id` ở bộ theo dõi, giữ `bom_id`, `line_no`, `line_role` (lịch sử "ai đổi dòng nào" còn, F8 vẫn đạt); hoặc (b) giữ nguyên nhưng đưa vào mục *Nợ* của plan một dòng "lộ qua `change_log` tới khi P6 che khi đọc" và ca kiểm xác nhận `change_log` chỉ admin có.

**N2. Tên khóa `bom_write` toàn máy chủ, không theo database.** (quyết 4; phase-01 mục 3.1)
`GET_LOCK` là phạm vi máy chủ MySQL. Các database tạm `sp_p4_*`, `rv_*`, `prod_snap`, `sp_thu` cùng máy chủ với database `procurement` đang chạy; ca (M-T) số 6 giữ khóa 10 giây sẽ chặn luôn người đang dùng app local. Sửa: tên khóa `f"{DB_NAME}:bom_write"` (dưới 64 ký tự), lấy từ `engine.url.database`.

**N3. Mã sinh `BDM_<mã>_<NN>` có thể trùng mã gõ tay hoặc mã cũ.** (quyết 16; phase-01 dòng 77)
Mã sinh không có luật khi `BDM_X_02` đã bị người khác gõ tay cho mã khác (hoặc P7 nạp mã cũ), kế hoạch chỉ nói so trùng với mã gõ tay. Sửa: mã sinh trùng thì thử `NN+1` trong khóa tên (tối đa 20 lần) rồi 409. Cân nhắc nới `code` lên VARCHAR(64) ngay trong migration mới (rẻ nhất lúc này): `BDM_` + 50 ký tự mã + `_NN` đã là 57.

**N4. Bước 6 của 6.7: kế hoạch cộng theo (bản cha, thành phần, bên lo), tệp 01 nói (mã thành phần, bên lo) trong một lần bung.** (phase-01 dòng 187; quyết 10)
Kế hoạch bám đúng `03-truy-xuat.py` (cộng theo từng bản), kết quả hai ca gốc không đổi, nhưng đây là lệch so với chữ của 6.7 chưa được ghi trong 3 chỗ lệch. Ghi thêm vào tệp 01 mục 15.1 (đã có trong danh sách tài liệu cùng commit) hoặc thêm một dòng vào quyết. Kèm: với `levels=None`, chưa nói "bên lo" của dòng cha (khách, nơi gia công lo ruột) có truyền xuống tầng dưới không. Nay ruột do nơi gia công lo vẫn bung ra nguyên liệu bên mình lo. Đề xuất: thêm trường `effective_supplied_by` (kế thừa từ tổ tiên khi tổ tiên là 2 hoặc 3) để Kho/giá vốn khỏi trừ nhầm; nếu chưa muốn thì ghi vào Nợ "K2 chỉ dùng `levels=1`".

**N5. Chỗ lệch chưa ghi: ghim không kiểm vòng lặp.** (phase-01 dòng 117, 125; tệp 01 luật 7 "khi đổi ghim")
Kế hoạch đúng về mặt toán (cạnh theo mã, ghim không đổi cạnh) nhưng lệch chữ luật 7 và tệp 03 C8; ghi thành một quyết hoặc dòng vào 15.1. Ba chỗ lệch đã ghi (quyết 3, 6, 8/9) chấp nhận được: không dùng trạng thái 2 mà luật vẫn hiểu đúng; duyệt từng tầng bằng Python thay CTE (có đo 13,9 giây làm căn cứ); hai chế độ chọn bản và hai truy vấn mỗi tầng. Lệch chưa ghi: N4, N5, và việc dời F1/F2 phần `bom` từ P6 sang P4 (đã có ở câu chờ 1 nhưng chưa ở bảng *Khác với thiết kế*).

**N6. Lỗ nhỏ về đồng thời và hạ tầng.** (quyết 4, 5; phase-01 mục 3.1; `core/database.py`, `concurrency_gate`)
(a) Khóa tên nhả ở `finally` **trước** khi `get_db` rollback khi lỗi giữa chừng. Vẫn an toàn vì người sau phải qua `FOR UPDATE` / `FOR SHARE` chờ người trước rollback, nhưng nên `db.rollback()` rõ ràng ở nhánh `except` trước khi nhả (một dòng, và khớp ca 7).
(b) Mỗi lần ghi giữ hai kết nối; cổng đồng thời của tiến trình bằng `pool - 5` giả định mỗi lượt giữ một kết nối (`config.py: MAX_CONCURRENT_REQUESTS`). Hàng đợi chờ khóa tên (tối đa 10 giây) làm mỗi lượt chờ giữ 2. Với 20 người ghi định mức cùng lúc là 40 kết nối so với 25. Hiếm (`bom.write` chỉ admin lúc này), nhưng nên ghi vào rủi ro, và lấy kết nối khóa **sau** khi chắc không còn xác thực nặng (như đã làm).
(c) `record(...)` sau commit ném lỗi thì người dùng thấy 500 dù đã ghi xong: bọc `try/except` ghi log.
(d) Script nạp P7 phải giữ khóa theo **lô nhỏ** (mỗi bản một lần), không giữ cả lượt: giữ cả lượt làm mọi người khác nhận 409.

**N7. Ca kiểm thiếu.** (phase-03)
- `POST /revise` từ bản nháp (trạng thái 1, 2): 400 (kế hoạch chỉ nói bản 4).
- Retire bản đang có bản thay nháp, rồi activate bản thay (bản cũ đã 4, cờ phải sang bản mới vì bộ chưa còn mặc định).
- Chèn thẳng bản thứ hai cùng `replaces_bom_id` (A7 yêu cầu M và S; phase-03 dòng 87 không có).
- Gộp công ty (`merge_service`) khi `tab_bom.company_id` của hai công ty đụng `uq_tab_bom_default`: 400 không 500 (phase-01 dòng 255 chỉ nói "rủi ro ghi ở nợ").
- `list_boms`: lọc, xếp mọi khóa cột có bài "mọi khóa xếp được", ô trống xuống cuối, khóa phụ `id` (tệp 00 mục 8 của quy ước), khóa xếp lạ 422; không có ca nào trong mục 3.
- `where_used`: chức năng (chỉ bản hiệu lực, chỉ mặc định, phân trang, quyền); mới có D7 (thời gian).
- `POST /explode`: `qty` 0, âm, vượt 10^9: 422; `levels` 0 hoặc 11: 422; thiếu `bom.read`: 403.
- Thẻ sản phẩm chế độ `card` có hai bản mặc định: trả danh sách; không có `legal_name.read`: nhãn có, danh sách hồ sơ không (quyết 17).
- Mã tự sinh trùng mã gõ tay (N3).
- Khóa duy nhất mã không phân biệt hoa thường ở SQLite xanh giả: ca (M) chèn `BDM_x` rồi `bdm_X` qua API phải 400 trên MySQL.
- Hợp đồng `ExplodedLine`: thêm kiểm trường `level` luôn bắt đầu 1 và tăng đúng.

## 4. GỢI Ý

- Ví dụ 6.7 nên thêm ca ruột bằng mL (500 ML) để kiểm chiều đổi thể tích sang khối lượng với hệ số thật: `ML x factor / 1000 x density`, vì kế hoạch chỉ nói "nhân tỷ trọng" (phase-01 dòng 185) mà không viết công thức hệ số. Công thức script là `qty x f(from) / 1000 x density x 1000 / f(to)`; viết nó thẳng vào `quantity_math.py` docstring.
- Làm tròn: "khử nhiễu về 9 số lẻ rồi làm tròn lên" đã che nhiễu `Decimal` cho ca E9; không cần đổi sang `Fraction`, nhưng ghi giới hạn (một lượng thật 2,0000000004 sẽ thành 2).
- Kiểm vòng lặp: nếu dữ liệu nạp từ P7 đã có vòng ở nơi khác thì mọi lần lưu mã đứng trên vòng đó nhận "quá 10 tầng". Câu lỗi nên nêu chuỗi mã đã đi tới tầng 11 để người dùng tìm ra vòng.
- `named_lock` mất kết nối giữa chừng làm khóa tự nhả (khối lượng nhỏ, bỏ qua); nếu muốn kín hơn, kiểm `IS_USED_LOCK` trước khi commit. Có thể bỏ.
- `get_scoped` với entity `PUBLIC` trả `db.get` (có thể lấy bản đã nằm trong identity map). Không sao vì `lock_row` có `populate_existing`, nhưng nên ghi trong docstring `write_guard.py` để người sau không bỏ `lock_row` ở đường PATCH.

## 5. Trả lời từng câu hỏi của yêu cầu rà

1. **Dữ liệu và migration**: chạy được trên MySQL 8 (đã thử, mục 0). Cột sinh ảo, khóa duy nhất trên cột sinh, khóa ngoài tự trỏ, chỉ mục: đạt. Chạy lại được và lùi đúng thứ tự (dòng trước bảng đầu) là đúng; chú ý chỉ bù **chỉ mục** khi bảng đã có, chưa bù cột sinh (bảng tạo bằng `create_all` + `stamp` sẽ có cột sinh nên ổn). `lock_wait_timeout` đặt đầu `upgrade` là đúng bài học P3.
2. **Đồng thời**: `GET_LOCK` toàn cục + đọc khóa là đủ về chính xác vì `FOR UPDATE` / `FOR SHARE` đọc bản mới nhất bất chấp ảnh chụp repeatable-read, và đọc khóa chờ dòng chưa commit của người trước. Lỗ hổng thật: B1 (flush), N2 (tên khóa theo máy chủ), N6 (thứ tự nhả/rollback, hai kết nối mỗi lượt), đường xóa mã không qua khóa tên (ca 8 sẽ lộ B1). Kết nối riêng + `finally` đúng; kết nối khóa trả về pool có `RELEASE_LOCK` trước nên không rò.
3. **Công thức**: không có ca sai về số (mục 0). Rủi ro nằm ở tràn và bùng nổ (B2) và bên lo không kế thừa (N4).
4. **Quyền**: khóa `bom` ở P4 hợp lý (quyết 1): `product.read` là quyền mọi tài khoản nên gác bằng `product` mở công thức cho cả công ty. Đã kiểm: `ENTITIES` 96, `SCOPE_FIELDS` 96 (`test_pham_vi_khai_du_b07.py:222`), `PUBLIC` cho `legal_name` đã có tiền lệ; không cần khai `entity_models.py`; `ensure_admin_role` tự cấp đủ cho `admin`; `_PUR_MANAGER_PERMS` lọc theo `_SYS_ENTITIES` (đúng chỗ phải thêm). Mười chỗ khai đủ so với mười ba của tệp 01 (hai chỗ tệp đính kèm là không áp dụng, một chỗ che trường dời P6, xem N1). Cần bổ sung vào danh sách: không có chỗ nào thiếu cứng; nhớ `permission-groups.ts` và `test_dong_bo_giao_dien_v2.py`. Entity nhật ký `bom` không đụng `packaging_bom` (khác khóa).
5. **Chỗ lệch thiết kế**: ba chỗ đã ghi chấp nhận được; còn N4, N5 chưa ghi (mục 3).
6. **Ca thiếu và xanh giả**: xem N7. Các ca SQLite không chứng minh được (khóa tên, đọc khóa, khóa ngoài thêm bằng ALTER, so chữ hoa thường) đều đã được kế hoạch đẩy sang (M); thêm hai ca ở N7 (so chữ hoa thường, gộp công ty) cần MySQL.
7. **Dữ liệu thật**: kế hoạch chỉ ghi số đếm (4.534 bản, 24.615 dòng, 6.420 mã, 82 trên 575 chai) và dùng mã giả số 9; script (M) từ chối `sp_thu`, `procurement`, `prod_snap` ở chế độ ghi; `measure` chạy phiên chỉ đọc. Đạt. Không tìm thấy mã, tên hay nơi gia công thật trong bốn tệp kế hoạch.

## 6. Câu hỏi chưa rõ

- Lên hiệu lực bản thay khi bản cũ đã được người khác cho hết hiệu lực: kế hoạch ngầm hiểu cờ mặc định đến bản mới nếu bộ chưa còn mặc định; xác nhận đúng ý phòng.
- Bao lâu thì bỏ trần 200 dòng một bản (định mức thật có khi hơn)? Chưa có số liệu `tab_bom_line` lớn nhất trên `sp_thu`; nên đo một lần chỉ đọc.
