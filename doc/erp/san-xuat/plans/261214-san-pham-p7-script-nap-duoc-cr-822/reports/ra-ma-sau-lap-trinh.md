# Rà mã độc lập P7a (duoc-CR-822), sau lập trình, chưa commit

Phạm vi: `production_data_loader/*` (32 tệp), 13 tệp bài `*p7*cr822*`, `scripts/kiem_san_pham_p7_mysql.py`, phần module 25 ở `import_tool/{model,service,controller}.py`, `import-meta.ts`, `requirements.txt`, `.gitignore`, tài liệu plan P7. Không rà phần CR-823. Không sửa mã, không ghi DB local (chỉ SELECT), không commit. Báo cáo chỉ có số đếm, tên cột, loại lỗi.

## Kết quả chạy

- Bài `*p7*cr822*`: 89 xanh. Bộ canh P1 đến P3, P6, b07, bất biến phạm vi, cr358, import_catalog: 718 xanh, 3 bỏ qua. Ruff trên `production_data_loader` và `import_tool`: 0 lỗi.
- Đối chiếu DB local bằng SELECT với `tom-tat-nap-local-20261214.md`: khớp hết. Tổng mã 13.435; loại 0/1/4 = 1.206/6.455/5.390; tên pháp lý 262; hồ sơ 366; giấy 1.147; bên 878; phạm vi 5; giá trị tính chất 19.254 trên 12.247 mã; nhãn lựa chọn 158; thương hiệu 9; nơi gia công 6; mã có tên pháp lý 5.692; trạng thái (1,0)/(1,1)/(1,4)/(2,0)/(3,0) = 12.837/103/479/7/9.
- Lô module 25: hai dòng. Lượt 1 DONE; lượt 2 thêm 0, sửa 0, bỏ qua 26.345. Mã tạo bởi tài khoản nạp liệu 6.626; mã chỉ được điền ô trống 6.104 (khớp `updated_by` khác `created_by`).
- Tên bắt đầu `#` hoặc bằng N/A/-/0/rỗng: 0. Mã sai khoảng trắng hoặc chữ thường: 0. ĐVT trỏ id không tồn tại: 0. Phạm vi trỏ nhà cung cấp không tồn tại: 0.
- Dòng bị loại 649 = 106 (L13) + 529 (L19 = 98+421+8+2) + 14 (L21 = 13+1): đúng. Báo cáo lệch: 0 ô công thức, số hàng từng sheet L-xx khớp số lệch.
- Tài khoản nạp liệu: `is_active = 0`, 0 vai trò, `employee_id = 0`. Đăng nhập lọc `is_active` ở `auth/service.py:14,25,57,61`. Nhật ký mang `actor_kind = 3` (script), `created_by` là tài khoản đó, `ip` rỗng. `tab_change_log`: 0 dòng chứa giá trị trước/sau, chỉ dòng gộp.
- `openpyxl` trong container có `DEFUSEDXML = True` (`iterparse` đi qua defusedxml); `defusedxml 0.7.1` đã cài.
- Hai tệp xlsx báo cáo ở `local1`, `local2`: quyền 0600, nằm ngoài repo (`dego-holding` không phải repo git). `.p7-loader.env` quyền 0600, 52 byte, không mở nội dung.

## Chặn (blocker)

Không có. Mã đã nạp và đối chiếu khớp; các điểm dưới đây không làm sai dữ liệu đã nạp, nhưng nên xử trước khi dùng script cho đích khác (dev, prod) hoặc nguồn khác.

## Nên sửa

N1. Bộ đọc cắt cụt im lặng khi `<dimension>` của sheet sai. `sheet_reader.py:123` gọi `ws.iter_rows(values_only=True)` ở chế độ `read_only` mà không `ws.reset_dimensions()`. Đã dựng thử tệp nhỏ trong `/tmp` của container (xóa xong): đổi `ref` của dimension thành `A1:A1` thì `iter_rows` chỉ trả 1 dòng, 1 cột. Một số trình xuất (không phải Excel) ghi dimension sai kiểu này. Hậu quả: thiếu dòng/cột mà không báo; thường bị chặn bởi "không sheet nào đủ trường bắt buộc" nhưng nếu tiêu đề lọt cột A thì đọc thiếu cả nghìn dòng mà vẫn báo thành công. Docstring `sheet_reader.py:1` nói "không dùng max_row" nhưng `iter_rows` vẫn dựa dimension nội bộ. Cách sửa: gọi `ws.reset_dimensions()` trước `iter_rows` (bản read-only), kèm một bài kiểm dựng zip với dimension giả như trên. Dữ liệu thật đã chạy cho đúng số dòng (11.268, 5.988...) nên lần nạp này không bị ảnh hưởng.

N2. Bộ chạy không bắt `sqlalchemy.exc.DataError` (mã MySQL 1264 ngoài dải, 1406 quá dài, 1292). `applier_core.py:64` chỉ bắt `HTTPException, ValidationError, IntegrityError, OperationalError`; `classify` trả None cho phần còn lại và lỗi bay ra vòng ngoài, lô FAILED. `tab_attribute_value.value_num` là `Numeric(18,4)`; `planner_attributes.extract` và `cell_values.parse_measure` không đặt trần trên (chỉ chặn số âm), nên một ô cỡ >= 1e14 (hoặc nhân hệ số `kg`/`l` x1000) làm chết cả lô ở mỗi lượt chạy lại, vì dòng đó luôn còn đó (dòng độc). Cách sửa: thêm `DataError` vào nhóm "reject" L13/L18 (câu ngắn, không chứa `str(exc)`), và chặn trần giá trị ở `parse_measure`/`parse_number` theo cột đích. Thêm bài ở `test_san_pham_p7_bo_chay_loi_cr822.py` cho `DataError`.

N3. Chống bom nén chưa có. `sheet_reader.py:42-44` chỉ giới hạn kích thước tệp nén 50 MB và kiểm `is_zipfile`. `read_only` vẫn nạp cả `sharedStrings` vào bộ nhớ, và một zip 50 MB có thể giải nén hàng chục GB. Nguồn là tệp nội bộ nên rủi ro thấp, nhưng phase 02 mục 8 tuyên bố bộ đọc "an toàn". Cách sửa: duyệt `zipfile.ZipFile(path).infolist()`, cộng `file_size`, từ chối khi quá trần (ví dụ 500 MB) hoặc tỷ lệ nén bất thường, và từ chối tên mục có `..` hoặc đường tuyệt đối.

N4. Cơ chế từ chối đích ghi là "mạnh khi vô ý, yếu khi cố ý". `target_guard.py:95-107`: `DATABASE()` và `@@hostname` lấy từ kết nối thật (tốt), nhưng ba tín hiệu còn lại (`P7_LOCAL_DB_HOSTNAME`, `DB_HOST == "db"`, `APP_ENV == ""`) đều là biến môi trường do người chạy tự đặt. Trên VPS prod, container api có `DB_HOST=db`, tên database cũng là `procurement`, `APP_ENV=prod` (`docker-compose.production.yml:52`): người cố ý chạy `-e APP_ENV= -e P7_LOCAL_DB_HOSTNAME=<tên máy prod>` kèm hai cờ vẫn qua. Lách vô ý (quên cờ, nhầm môi trường dev/prod, nhầm tên DB) thì bị chặn tốt: ca bài `test_san_pham_p7_dich_ghi_cr822.py` phủ hostname lạ, APP_ENV dev/prod/hoa thường, DB_HOST lạ, tên DB cấm. Gợi ý tăng một tín hiệu không đặt được từ ngoài: kiểm thêm tệp đánh dấu chỉ có ở máy local (ví dụ bind-mount `.env` có `LOCAL_DEV=1` không tồn tại trong image prod), hoặc từ chối khi `tab_setting` có khóa chỉ prod. Không bắt buộc cho đợt này.

N5. `--xoa-lo` thiếu cảnh báo ở giao diện dòng lệnh và thiếu khóa lượt. `__main__.py:26` help chỉ ghi "xóa bản ghi còn nguyên do lô này tạo"; không in cảnh báo "KHÔNG hoàn tác phần điền ô trống của mã đã có, giá trị tính chất của mã đã có, tên pháp lý đã gắn vào mã cũ, cờ nơi gia công". Cảnh báo chỉ nằm ở docstring `delete_batch.py` và tóm tắt kết quả. Với dữ liệu hiện tại, 6.104 mã đã có được điền ô trống và 5.692 mã đã gắn tên: xóa lô chỉ gỡ được 6.626 mã mới, tên pháp lý vẫn còn mã cũ trỏ tới nên `delete_name` từ chối (đúng, không xóa dây chuyền) và đếm vào "failed", nên người chạy có thể hiểu là hoàn tác xong. Cách sửa: in một khối cảnh báo cố định đầu lượt `--xoa-lo` và cuối lượt in số "không hoàn tác được vì còn dùng". `delete_batch` cũng không lấy `named_lock(<db>:p7_import)` như `apply_run`, nên xóa chạy song song với nạp được; nên lấy cùng khóa.

N6. Sao lưu trước khi ghi chỉ là quy ước trong tài liệu (phase-02 dòng 201), không nằm trong mã. Lần này đã có tệp sao lưu 237 MB (quyền 600). Nếu muốn chặn lỗi người, thêm cờ `--da-sao-luu <đường tệp>` bắt buộc cho đường `local` và kiểm tệp tồn tại và lớn hơn 0.

N7. `apply_legal.py:34`: mỗi tên pháp lý chưa tìm thấy theo mã lại đọc TOÀN BẢNG `tab_legal_name` vào ORM rồi so khóa trong Python (O(tên x bảng)). 262 tên x 262 dòng không thấy, nhưng prod hoặc nguồn lớn hơn sẽ chậm và đọc lại cả bảng trong từng giao dịch. Nên dựng từ điển khóa tên -> id một lần ở đầu `apply_names` (đọc lại bằng khóa dòng nếu trúng).

N8. Tài liệu lệch mã: `phase-02-script-nap.md:227` vẫn để `[ ]` cho "`--xoa-lo`, `--nghi-ms`" trong khi mã và bài kiểm đã có (`__main__.py`, `delete_batch.py`, `test_san_pham_p7_lo_nhap_cr822.py`); nên đánh dấu rõ phần làm ở P7a với `[x]` và phần P7b còn `[ ]` (vân tay, `--len-hieu-luc`).

## Gợi ý

G1. Điền ô trống coi chuỗi toàn khoảng trắng là "có giá trị" ở `trade_name` (`apply_products.py:30` dùng `not obj.trade_name`) trong khi tên dùng `_blank_name` (bỏ khoảng trắng, ô lỗi, chữ giữ chỗ). Không sai dữ liệu hiện tại (0 trường hợp), chỉ không nhất quán; nên dùng chung một hàm "ô trống".

G2. `_blank_name` coi chữ giữ chỗ `x`, `?`, `-`, `0` trên DB là tên trống rồi ghi đè (`planner_products_db.py:8`, `apply_products.py:28`). Kiểm DB local: 0 tên như vậy trước và sau nạp, nên chấp nhận được; chỉ ghi chú vì với dữ liệu khác một mã tên thật là một chữ cái (hiếm) sẽ bị điền.

G3. Hành vi "người cố ý xóa trắng ô rồi chạy lại" bị điền lại là hệ quả của luật điền-ô-trống; nên ghi một dòng vào tài liệu P7 để người dùng biết (A5 chỉ nói chưa đè giá trị có sẵn).

G4. `ensure_loader_user` (`loader_account.py:15`) không bắt `IntegrityError` khi hai tiến trình đầu tiên cùng tạo; `run_batch.py:79` gọi nó trước khóa lượt. Hiếm; có thể bắt rồi truy vấn lại.

G5. `discrepancy_report.py:68` chmod 0600 sau `wb.save` (có khoảng hở nhỏ), và tệp `.md` đi theo mặc định 0644 (chỉ có số đếm, tên máy MySQL, tên DB). Nên đặt `os.umask(0o077)` trong lúc ghi cả hai tệp.

G6. `.gitignore` chưa có `.p7-loader.env` (tệp hiện nằm ngoài repo nên chưa nguy hiểm). Thêm một dòng làm lưới cuối cùng, cùng chỗ với `bao-cao-lech-*.xlsx`.

G7. `planner_products.py` 228 dòng, quá ngưỡng 200 của quy ước; tách bước hợp nhất (`_merge`, `_finalize`) sang tệp riêng như `planner_products_db.py` đã làm.

G8. `kiem_san_pham_p7_mysql.py` (ca M) không chạy trong CI, bài trong `test/backend` chạy SQLite nên `with_for_update`, READ ONLY thật (1792), `GET_LOCK` và đua khóa chỉ được kiểm bằng ca M. Chấp nhận được nếu ca M chạy lại mỗi lần đổi bộ ghi; ghi điều đó vào phase 03. `test_read_only_session_refuses_when_connection_fails` chỉ chứng minh từ chối ở nhánh lỗi SQLite, không chứng minh nhánh READ ONLY thành công; phần đó do ca M-9 (đã đạt theo tóm tắt).

G9. 6.285/6.626 mã do lô tạo chưa có phân loại (`item_group_id`) và 160 chưa có ĐVT; đúng với thiết kế (L06, L07) nhưng báo cho người dùng biết để họ không tưởng là lỗi nạp.

## Soi theo từng trọng tâm

1. An toàn đích ghi: kiểm `DATABASE()`/`@@hostname` thật (có); chạy thử mở bằng `init_command = SET SESSION TRANSACTION READ ONLY` rồi đọc `@@session.transaction_read_only` trên kết nối đã mở (có, `target_guard.py:52-62`); mật khẩu: không có trong mã, báo cáo hay tóm tắt (grep `password`, `mysql://`, `pymysql` ở mọi tóm tắt: chỉ có tên biến môi trường trong lệnh khôi phục); `.p7-loader.env` 0600 ngoài repo; `p7_loader` chỉ dùng cho DB tạm, lượt nạp `procurement` dùng tài khoản ứng dụng (đúng thiết kế vì đã được duyệt ghi local); tài khoản nạp liệu: không đăng nhập được, 0 vai, ghi nhật ký thành người nạp riêng. Điểm yếu: N4.
2. Idempotency: lượt 2 thêm 0 sửa 0 (đã kiểm bằng DB); mã chuẩn hóa bằng `clean_item_code`/`normalize_item_code` (hoa thường, dấu, khoảng trắng, ký tự vô hình; `Đ` khác `D` theo collation) và tên pháp lý bằng `normalize_name_key` (đ -> d), đúng như B1 ở rà cổng 2; hồ sơ pháp lý khóa `source_ref` băm (độ dài 23). Điền ô trống đọc lại dưới khóa dòng (`with_for_update` rồi `populate_existing`), tính chất chỉ ghi khi chưa có giá trị; trạng thái chỉ đổi khi còn (1,0). G1, G2, G3.
3. Xử lý lỗi (A4): bắt đủ nhóm đã liệt kê, rollback trong `finally`, 409 bận khác 409 ràng buộc theo `BUSY_MESSAGE`, trần 30 s, 1205/1213 thử lại 3 lần, trạng thái xấu có ghi chú cố định. Thiếu: N2.
4. Nhật ký (A1/A3): có một dòng `import` tổng hợp (2 dòng trong DB, mỗi lượt một), nhật ký hành động từng đối tượng (33.543 dòng, đỉnh dưới trần 60.000), `ChangeLogBatcher` flush mỗi 200; bài canh `REQUIRED_FIELDS` so với dataclass `PendingChange` có (`test_san_pham_p7_nhat_ky_cr822.py:14`). Gộp theo (bảng, thao tác) bỏ qua `owner` nhưng danh sách được dọn sau mỗi lần flush nên không nhầm. `flush_changes` nuốt lỗi (cách làm sẵn có của lõi), nghĩa là mất dòng thay đổi mà không báo nếu DB chớp lỗi; chấp nhận được.
5. `--xoa-lo`: phạm vi đúng (`created_by` và `updated_by` là tài khoản nạp liệu, trong khung giờ lô, mã gắn chứng từ bị service từ chối 400 nên không xóa dây chuyền). Chưa đủ cảnh báo: N5.
6. Bộ đọc: `defusedxml` thật sự được dùng ngầm bởi openpyxl (đã kiểm `DEFUSEDXML` và mã nguồn `openpyxl/xml/functions.py`); chưa có bài canh bắt việc gỡ `defusedxml` khỏi `requirements.txt` hoặc đặt `OPENPYXL_DEFUSEDXML=False` (gợi ý thêm một assert `openpyxl.DEFUSEDXML is True`). Ô lỗi `#N/A`, `#REF!`, `ERR:n` vào `errors`, không vào `raw`; chống công thức ở báo cáo: `data_type = "s"` cho chuỗi bắt đầu `= + - @ \t \r \n` và bài kiểm đọc lại không `data_only`; trường công thức, quy cách, nguyên liệu không in giá trị. Đường ngoài repo: `realpath` nên chặn cả symlink. Thiếu: N1, N3.
7. Module 25: `upload_import` từ chối 400, `revert_batch` rẽ riêng, `commit_import` chặn vì không phải chạy thử, nhóm "production" có thêm module, nhãn `import-meta.ts` có. Lô chỉ chứa số đếm. Module 25 không có trong `_MODULE_GUARDS`, nên mọi người có `import.read` xem được dòng lô (chỉ số đếm): chấp nhận được và đúng ghi chú ở `batch_record.py`. Các bài import_catalog xanh nên không thấy hồi quy.
8. Hiệu năng/khóa: mỗi việc một giao dịch, 27.977 việc, 128 đến 137 s; khóa dòng ngắn, riêng gắn tên theo lô 200 mã khóa 200 dòng một lúc (chấp nhận được). `--nghi-ms` có. Local có người dùng thì ảnh hưởng thấp.
9. Đối chiếu số: khớp (xem đầu báo cáo). Không có tên `#N/A`.
10. Bài xanh giả: bài ghi chạy SQLite (xem G8). Dữ liệu thật rò repo: không thấy (mã mẫu dạng `NH0xx`, `CH0xx` tuần tự, tên giả). Quy ước: không emoji, không ngoặc kép góc, định danh tiếng Anh, tệp snake_case trong backend, chuỗi tiếng Việt; `planner_products.py` 228 dòng (G7); `max_length` đầu vào nằm trong `ProductCreate` và các hằng `*_MAX` ở bộ lập kế hoạch.

## Câu hỏi còn mở

- Prod cho ghi qua script này không? Nếu có thì N4, N5, N6 nên làm trước.
- Có chấp nhận `value_num` quá trần bị loại ở bộ lập kế hoạch hay để service từ chối rồi ghi L13/L18 (N2)?

**Status:** DONE_WITH_CONCERNS
**Summary:** Mã P7a sạch với dữ liệu đã nạp: số đếm DB local khớp tóm tắt, lượt 2 thêm 0 sửa 0, 89 bài P7 + 718 bài canh xanh, ruff sạch, không có chặn.
**Concerns/Blockers:** N1 (dimension sai làm bộ đọc cắt cụt im lặng, đã dựng lại được), N2 (DataError làm chết cả lô, dòng độc lặp lại mỗi lượt), N3 (chưa chống bom nén), N4 (kiểm đích prod lách được khi cố ý bằng biến môi trường), N5 (`--xoa-lo` thiếu cảnh báo không hoàn tác ở CLI và thiếu khóa lượt).
