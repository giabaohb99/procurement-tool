# Phase 02. Script nạp: lập kế hoạch, ghi qua service, chế độ chạy

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) A1 đến A5, B1 đến B6, B10, C6, C7 | duoc-CR-822-san-pham-p7-script-nap-du-lieu |

Thuộc [kế hoạch P7](plan.md). Đầu vào là dòng trung gian của [phase 01](phase-01-doc-va-doi-chieu.md); mã loại lệch `Lnn` ở
[phase 03 mục 1](phase-03-kiem-thu-va-bao-cao-lech.md). Số *quyết N* trỏ mục 5 của plan. Cột *Đợt* ghi a, b, c theo plan mục 2.

## 1. Luồng dữ liệu

```
.xlsx / .json -> sheet_reader / json_reader -> SourceRows (theo mã, chưa có id)
  -> planner_* trên PHIÊN READ ONLY (so khóa tự nhiên, dò vòng lặp và luật 16 trên đồ thị nguồn) -> Plan: [Action] + [Discrepancy dự đoán]
  chạy thử: -> báo cáo .xlsx ngoài repo -> HẾT (MySQL từ chối mọi câu ghi, lỗi 1792)
  ghi:      -> target_guard (kết nối thật) -> khóa tên cả lượt <db>:p7_import -> dọn lô RUNNING cũ -> ImportBatch RUNNING
            -> applier: mỗi Action = phiên mới, khóa dòng, ĐỌC LẠI, tính chênh lúc ghi, gọi service; 200 việc một lần flush nhật ký thay đổi
            -> reconcile theo dấu lô -> báo cáo -> ImportBatch DONE/FAILED -> thêm 1 dòng nhật ký tổng hợp
```

Kế hoạch dùng cho chạy thử và để đếm; **quyết định ghi hay không là của bộ chạy** sau khi đọc lại đối tượng đã khóa (rà A5: khoảng hở
15 đến 30 phút giữa lập kế hoạch và ghi trên dev có người dùng). Phiên lập kế hoạch đóng trước khi bộ chạy bắt đầu (không giữ ảnh chụp
REPEATABLE READ lâu). Con số của chạy thử (B1) là **kế hoạch**, không phải kết quả: lỗi service chỉ dự đoán được một phần.

## 2. Tệp

Module mới `backend/app/modules/production_data_loader/` (tên dài để khỏi nhầm với `import_tool/product_import_hooks.py` và
`scripts/import_product.py` đã có). Mỗi tệp dưới 200 dòng.

| Tệp | Việc | Đợt |
|---|---|---|
| `backend/scripts/import_production_products.py` | Dòng lệnh: tham số, mở ngữ cảnh script, gọi các bước, in tóm tắt (chỉ số) | a |
| `.../header_dictionary.py` | Vai nguồn, gợi ý tên sheet, chữ ký, trường, tên gọi, neo năm khối giấy, `bom_roles` mặc định | a (b thêm vai định mức) |
| `.../sheet_reader.py` | Mở tệp an toàn (mục 8), dò sheet, dò dòng tiêu đề, nhận cột, đọc bằng `iter_rows` | a |
| `.../value_parsers.py` | Số, ngày (cả ô ngày lỗi), đo lường, kích thước, ô lỗi công thức | a |
| `.../source_rows.py` | Dataclass dòng trung gian | a |
| `.../json_reader.py` | `mau-san-pham.json` ra dòng trung gian (B12) | a |
| `.../value_mapping.py` | Nạp tệp ánh xạ, gộp mặc định, kiểm khối sai kiểu | a |
| `.../planner_catalogs.py`, `planner_legal.py`, `planner_products.py`, `planner_attributes.py` | Lập kế hoạch | a |
| `.../planner_boms.py` | Vân tay, nhánh định mức, nhóm cùng ruột, dò vòng và luật 16 trên đồ thị nguồn | b |
| `.../applier_core.py` | Vòng chạy: phiên mới, bắt lỗi, thử lại, `rollback`, nghỉ giữa việc, flush nhật ký | a |
| `.../apply_products.py`, `apply_legal.py`, `apply_attributes.py` | Đọc lại + tính chênh lúc ghi + gọi service | a |
| `.../apply_boms.py` | Như trên cho định mức, `--len-hieu-luc`, `--xoa-lo` | b |
| `.../change_log_batching.py` | Gộp dòng gộp cùng (bảng, thao tác) rồi `flush_changes` | a |
| `.../target_guard.py` | Kiểm đích trên kết nối thật, phiên READ ONLY cho chạy thử, đường báo cáo | a |
| `.../reconcile.py` | Đếm theo dấu lô, so với kế hoạch | a |
| `.../discrepancy_report.py` | Ghi `.xlsx`, trường không in giá trị, chống ô công thức | a |
| `.../run_batch.py` | Lô nhập, khóa tên cả lượt, dọn lô treo, dòng nhật ký tổng hợp | a |
| `backend/scripts/kiem_san_pham_p7_mysql.py` | Ca (M) ở phase 03 | a, b |

Không có hàm chuẩn hóa mới: mã dùng `product_supplier_code/normalize.normalize_item_code`, tên pháp lý dùng
`catalog/name_key.normalize_name_key` (đúng hàm service dùng), tên phân loại và đơn vị dùng hàm của bộ đồng bộ P1 (rà B1).

**Sửa tệp có sẵn** (không đụng `core/audit.py`, `core/request_context.py`, các tệp CR-821):

| Tệp | Sửa | Đợt |
|---|---|---|
| `backend/app/modules/import_tool/model.py` | `ImportModule.PRODUCT_MASTER = 25` | a |
| `backend/app/modules/import_tool/service.py` | 25 vào nhánh *chưa hỗ trợ hoàn tác* (bắt buộc, thiếu là rơi về hoàn tác của Khảo sát); 25 vào `_SUBSYSTEM_MODULES["production"]` | a |
| (cả ba tệp `import_tool`) | Câu báo trỏ `--xoa-lo` **không** chứa hai chuỗi tên bảng và lớp định mức (bài canh P6 cấm trong `import_tool`) | a |
| Nhãn mã 25 ở giao diện lọc màn Nhập dữ liệu | Theo nơi khai nhãn module hiện có (soát khi làm) | a |
| `backend/app/modules/bom/header_service.py` | `create_bom(db, fields, user_id, *, import_batch_id: int = 0)`; không vào `CREATE_FIELDS` | b |
| `backend/app/modules/bom/lifecycle_service.py` | `revise_bom(..., *, import_batch_id: int = 0)` gán cho bản thay **mới tạo** | b |
| `backend/requirements.txt` | `defusedxml` (quyết 12) | a |

Gác xem lô: **không thêm bước** (`_guard_module` không có bước xem; màn chỉ gác `import.read`). Bù lại dòng lô và `error_summary` **chỉ
chứa số đếm**, không mã, không tên.

## 3. Thứ tự nạp

| Bước | Việc | Service gọi | Đợt |
|---|---|---|---|
| 0 | Kiểm trước: đích (mục 6), đầu migration, đơn vị chuẩn và 15 tính chất P2, từ điển đủ trường bắt buộc | chỉ đọc | a |
| 1 | Nơi gia công: `is_processor`, `is_internal` | ORM trong phiên (không có service riêng; bộ nghe `before_flush` vẫn chạy) | a |
| 2 | Thương hiệu | ORM `ProductBrand` qua phiên | a |
| 3 | Tên pháp lý | `name_service.create_name` (mã `LN-<băm>`) / `update_name` chỉ ô trống | a |
| 4 | Hồ sơ + bên + giấy + phạm vi | `create_record`, `set_parties`, `set_scopes`, `create_document` | a |
| 5 | Mã: vật tư rồi danh sách tổng | `create_product` / `update_product` (chỉ trường còn trống lúc ghi) | a |
| 6 | Trạng thái mã | `apply_status_change` + commit; xấu hơn truyền ghi chú *Nạp từ nguồn, lô <id>* | a |
| 7 | Gắn tên pháp lý | `link_products`, lô 500 mã một tên, chỉ mã còn trống tên lúc ghi | a |
| 8 | Giá trị tính chất | `add_option`, `save_product_values` chỉ tính chất còn trống lúc ghi | a |
| 9 | Định mức | mục 4.2 | b |
| 10 | Cặp mã | `create_pair` | c |
| 11 | Đối chiếu, báo cáo, đóng lô, dòng tổng hợp | | a |

Chạy từng bước được (`--buoc 3-5`). Yêu cầu bước 9 mà thiếu `--sheet bom_source` thì thoát mã khác 0, đầu và cuối báo cáo ghi *định
mức chưa nạp: chưa chọn nguồn*.

## 4. Khóa tự nhiên, không đè sửa tay

### 4.1 Bảng chung

| Bảng | Khóa | Lúc ghi (sau khi khóa dòng và đọc lại) |
|---|---|---|
| `tab_supplier` (cờ) | mã nhà cung cấp qua `processor_alias` | Cờ đã bật: bỏ qua; không có nhà cung cấp: L03 |
| `tab_product_brand` | `code` | Chỉ điền tên trống |
| `tab_legal_name` | `code = LN-<băm tên nguồn>`, rồi `normalize_name_key(tên)` | Chỉ điền ô trống; trùng khóa tên với tên khác mã: L02 |
| `tab_legal_record` | `source_ref` (quyết 9) | Đã có: không đụng hồ sơ và con, khác nguồn: L11; băm mới mà số hồ sơ của tên đã bằng số dòng nguồn của tên: L11 *có thể là sửa số giấy*, không tạo |
| `tab_product` | `normalize_item_code(code)` | Chỉ trường **còn trống lúc ghi**; khác mà đã có: L04, trừ `--ghi-de <cột>` |
| Trạng thái mã | mã | Chỉ mã do lô này tạo, hoặc đang ở mặc định (1, 0) |
| Gắn tên pháp lý | mã | Đã có: giữ; khác: L02 |
| `tab_attribute_value` | (mã, tính chất) | Chỉ khi còn trống lúc ghi; khác: L08 |
| `tab_product_supplier_code` | (mã, nhà cung cấp, tình trạng, mã bên họ chuẩn hóa) | Bỏ qua nếu có |

### 4.2 Định mức (P7b)

**Vân tay** dựng **sau chuẩn hóa ở cả hai phía**: dòng nguồn đi qua `line_rules.normalize_line` cùng mặc định đơn vị (đơn vị tồn của
thành phần, `component_code` tự điền) như service làm; so trên `VALUE_FIELDS` + `component_code`, lượng 6 số lẻ, kèm đầu phiếu
(`carton_qty`, `base_unit_id`). Nhờ vậy lượt hai ra 0 việc (B8).

**Bản được coi là của lô và chưa bị người đụng** khi: `import_batch_id > 0` **và** `updated_by` là tài khoản nạp liệu **và** `updated_at`
không sau `finished_at` của lô đã ghi nó (có chỉ mục `updated_at`). Ngược lại là *người đã đụng*.

| Trên DB (bộ mã, nơi làm, mục đích 1, công ty trống) | Nguồn | Việc |
|---|---|---|
| Không có bản chưa hết hiệu lực | | `create_bom` nháp (`import_batch_id` = lô) + `save_lines` |
| Nháp của lô, chưa bị đụng | Giống / khác | Bỏ qua / `update_header` + `save_lines` |
| Nháp của lô **đã bị người đụng**, hoặc nháp người lập | | Không đụng; L11 |
| Hiệu lực **của lô** (`import_batch_id > 0`), không có bản thay mở | Khác | `revise_bom(import_batch_id = lô)` + `save_lines` (B10) |
| Hiệu lực **người lập** (`import_batch_id = 0`) | Khác | **Không** tạo bản thay; L11 |
| Hiệu lực, có bản thay mở | | `revise_bom` trả bản mở (`created = False`): **kiểm lại** bản đó là của lô và chưa bị đụng **trước** `save_lines`, không thì L11 |
| Nhiều bản cùng bộ | | Không đụng; L11 |

`--len-hieu-luc <tệp mã>`: kiểm tài khoản có `bom.approve` trước; mỗi mã chỉ nháp **của lô, chưa bị đụng**; `activate_bom` từng bản;
mỗi bản giữ dòng nhật ký `bom_status` của service. `--xoa-lo <id>`: `delete_draft` từng bản (cấm xóa hàng loạt, bài canh P6), bản bị
ghim ở nơi khác hay bị đụng thì bỏ qua, đi tiếp, in danh sách bản không xóa được.

## 5. Bộ chạy: lỗi, thử lại, giao dịch

| Lỗi | Nhận biết | Việc |
|---|---|---|
| Đang có người khác lưu định mức | `HTTPException(409)` với `detail == write_guard.BUSY_MESSAGE` | Thử lại, giãn 0,5 / 1 / 2 / 4 / 8 giây, **trần 30 giây mỗi việc**; hết trần: L17 |
| Xung đột ràng buộc | `409` khác chữ trên, `IntegrityError` (vd `create_product` commit trần khi trùng mã) | **Không** thử lại; L18 |
| Hết chờ khóa dòng, khóa chết | `OperationalError` mã 1205, 1213 | Thử lại tối đa 3 lần; rồi L17 |
| Luật ghi chặn | `HTTPException(400)` | L18 kèm câu lỗi |
| Dữ liệu không qua schema | `pydantic.ValidationError` khi dựng `ProductCreate`... | L13; độ dài lấy từ ràng buộc `Str*` của schema để kiểm **trước** khi dựng, không viết cứng |
| Khác | `Exception` | Chỉ ở vòng ngoài cùng: lô FAILED, ghi số đếm tới lúc dừng |

Mọi nhánh lỗi: `db.rollback()` rồi đóng phiên trước khi sang việc kế (service ném từ trong `commit()` để phiên hỏng). Không in
`str(exc)` của lỗi kết nối, chỉ tên lớp và mã lỗi (tránh lộ chuỗi kết nối).

**Khóa định mức theo từng bản** (nợ P7 của P4): mỗi lời gọi service tự lấy và nhả `<database>:bom_write`; script không giữ cả lượt.
`GET_LOCK` không xếp hàng nên script nghỉ `--nghi-ms` giữa hai bản (mặc định 0 ở `rv_`, 50 ms ở dev) để người dùng có lượt.

**Khóa cả lượt** `<database>:p7_import` (qua `core/named_lock`, chờ 0 giây): hai người không chạy trùng. Đầu lượt ghi, lô mã 25 còn
RUNNING (tiến trình trước bị giết) được đánh FAILED.

## 6. Nhật ký

- Ngữ cảnh: `open_context(source=script, user_id=<tài khoản nạp liệu>, actor_kind=ACTOR_KIND_SCRIPT)`. **Nhật ký thao tác giữ nguyên** như
  thao tác tay (quyết 4): khoảng 35.000 dòng `tab_audit_log` một lượt đầu (mã khoảng 13.000 tạo và điền, tính chất khoảng 6.000, pháp lý
  khoảng 2.000, định mức khoảng 9.000, trạng thái, gắn tên); lượt sau gần 0 vì chỉ việc có chênh mới gọi service. Hồ sơ cách làm việc
  không đếm các dòng này (lọc `actor_kind == USER`). **Trần**: kế hoạch dự kiến hơn 60.000 lời gọi service thì dừng ở chạy thử, đòi
  `--chap-nhan-nhat-ky-lon`.
- **Thêm** một dòng tổng hợp cuối lượt: `record(db, user_id, "product", 0, "import", "<số đếm theo bảng>", doc_code="LO-<id lô>")`, câu
  chỉ có số. Hành động `import` đã có trong `action_catalog`.
- **Nhật ký thay đổi** (rà A3): một ngữ cảnh cả lượt làm `ctx.changes` dài hàng trăm nghìn phần tử, `_add_aggregate` duyệt ngược cả danh
  sách (bậc hai), và tiến trình bị giết là mất hết. `change_log_batching.flush_every(ctx, 200)` sau mỗi 200 việc: gộp các dòng gộp **đã
  commit** cùng (bảng, thao tác) thành một (cộng `agg_count`) rồi gọi `flush_changes(ctx)` (hàm công khai, tự dọn danh sách). Bài canh
  kiểm hình dạng `PendingChange` mà hàm gộp dựa vào, để `change_tracker` đổi là đỏ. Trần ước: khoảng 70.000 commit / 200 x khoảng 10 cặp
  (bảng, thao tác) = **khoảng 3.500 dòng** `tab_change_log` một lượt đầu. Dòng gộp không lưu giá trị nên không lộ công thức.

## 7. Chế độ chạy và đích

| Chế độ | Tham số | Kết nối | Đích được phép |
|---|---|---|---|
| Chạy thử (mặc định) | không `--ghi` | `SET SESSION TRANSACTION READ ONLY` qua `init_command` (khuôn `kiem_san_pham_p5_mysql.read_only_engine`) và kiểm `@@session.transaction_read_only = 1` trước câu đầu | Mọi database, kể cả `sp_thu`, `prod_snap`, `procurement`: ghi nhầm là MySQL từ chối |
| Ghi bản sao | `--ghi --nguoi-chay <email>` | Tài khoản MySQL `p7_loader` chỉ có quyền trên `` `rv\_%`.* `` và `` `sp\_p7\_%`.* `` (ca M-1 tạo một lần bằng root) | `SELECT DATABASE()` bắt đầu `rv_` / `sp_p7_`; `@@hostname` là máy chủ local (container `db`); `APP_ENV` thuộc `("", "dev")` đúng chữ |
| Ghi dev | `--ghi --cho-ghi-dev --xac-nhan-db <tên>` | Tài khoản ứng dụng của dev | `APP_ENV == "dev"` đúng chữ; `SELECT DATABASE()` bằng `--xac-nhan-db` **và** bằng tên người vận hành xác nhận (câu chờ chốt 5; chưa có thì đường này tắt); đã sao lưu (mục 9) |
| Lên hiệu lực / xóa lô | `--len-hieu-luc <tệp>` / `--xoa-lo <id>` (kèm `--ghi`) | Như dòng ghi tương ứng | Như trên |

Không bao giờ ghi: `APP_ENV` khác `""` và `"dev"`; database `sp_thu`, `prod_snap`; `procurement` khi **không** ở đường dev. Mọi kiểm
dựa trên **kết quả của kết nối đã mở** (chỉ đọc trước, rồi mới mở kết nối ghi), không dựa `DB_NAME` hay tham số người gõ.

Ví dụ (đường dẫn giả):

```bash
docker cp "<thư mục ngoài repo>/nhan-mac.xlsx" procurement-tool-api-1:/tmp/p7/nhan-mac.xlsx   # tương tự tệp pháp lý, tệp ánh xạ
docker compose exec -T api python -m scripts.import_production_products \
  --nhan-mac /tmp/p7/nhan-mac.xlsx --phap-ly /tmp/p7/phap-ly.xlsx --anh-xa /tmp/p7/anh-xa.json --bao-cao /tmp/p7/bao-cao-lech.xlsx
docker cp procurement-tool-api-1:/tmp/p7/bao-cao-lech.xlsx "<thư mục ngoài repo>/"   # ngay, /tmp mất khi tạo lại container
```

## 8. Bảo mật

- Tệp nguồn, ánh xạ, báo cáo chứa dữ liệu thật: luôn ngoài repo. Đường báo cáo: `os.path.realpath` rồi so với gốc repo và mọi điểm gắn
  của container (`/app`, `/repo`); trong đó là từ chối. `.gitignore` thêm `bao-cao-lech-*.xlsx` làm lưới cuối.
- Đọc `.xlsx`: chỉ đuôi `.xlsx` (từ chối `.xlsm`, `.xlsb`, tệp không phải zip), trần 50 MB và 200.000 dòng mỗi sheet trước khi đọc,
  `load_workbook(read_only=True, data_only=True, keep_links=False)`, `defusedxml` có mặt (quyết 12). Script để ngoài thư mục dữ liệu.
- **Trường không in giá trị** ở mọi loại lệch (chỉ in mã, loại, tên cột): công thức pháp lý, quy cách sản phẩm và nguyên liệu của dòng
  ruột, mọi dòng vai 8, 9, 10, cột nghi là thành phần, hàm lượng (danh sách khai trong `discrepancy_report.py`).
- Chống ô công thức: chuỗi bắt đầu bằng `=`, `+`, `-`, `@`, tab, xuống dòng đặt `cell.data_type = "s"` sau khi gán; bài đọc lại tệp không
  `data_only` xác nhận kiểu ô.
- Màn hình in chỉ số đếm; mật khẩu chỉ qua `settings`, không in `db_url`.

## 9. Quay lại

| Đích | Cách |
|---|---|
| `rv_*`, `sp_p7_*` | Xóa database, dựng lại |
| Dev | **Bắt buộc** `mysqldump` ngay trước lượt ghi (tên tệp vào biên bản). Sai định mức: `--xoa-lo`. Sai mã, pháp lý: nạp lại tệp sao lưu (mã không mang số lô) |
| Mã | `git revert` commit P7 không đụng dữ liệu đã nạp; tham số `import_batch_id` mặc định 0 nên lùi không ảnh hưởng API |

## 10. Rủi ro

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đè chỗ người dùng sửa, kể cả giữa lập kế hoạch và ghi | Trung bình x Cao | Mục 4; tính chênh lúc ghi trên dòng đã khóa; M-4 |
| Ghi nhầm database | Thấp x Cao | Mục 7: phiên READ ONLY, kiểm trên kết nối, tài khoản giới hạn |
| Một dòng bẩn làm chết cả lô | Trung bình x Trung bình | Mục 5 |
| 409 *trùng* bị thử lại như *bận* (4.500 bản x 15 giây) | Trung bình x Trung bình | Tách theo chữ `BUSY_MESSAGE`, trần 30 giây |
| Thời gian lượt đầu | Trung bình x Thấp | Ước tạm khoảng 70.000 commit x 5 đến 15 ms = 6 đến 18 phút + chờ khóa, **chưa có cơ sở**: ca M-2s đo trên dữ liệu tổng hợp trước tệp thật; trần chấp nhận 45 phút, vượt thì gom `save_product_values`, `link_products` theo lô |
| Nhật ký phình | Thấp x Trung bình | Mục 6: khoảng 35.000 + 3.500 dòng, có trần |
| Người dùng dev đói khóa định mức | Thấp x Trung bình | `--nghi-ms`, chạy ngoài giờ; M-6 với 50 luồng |
| Collation, gộp `đ` của tên pháp lý | Thấp x Thấp | Dùng đúng hàm của service; M-7 |
| Đụng CR-821 | Thấp x Thấp | Không chung tệp (plan mục 6) |

## 11. Việc của phase này

P7a:
- [x] Module 25, nhánh không hoàn tác, nhóm `production`, nhãn; `defusedxml`
- [x] `target_guard` (kết nối thật, READ ONLY, tài khoản giới hạn), khóa cả lượt, dọn lô treo. **Đổi so với bản 0.2:** anh Được cho ghi vào `procurement` của compose local; đích đó qua được khi có `--cho-ghi-local --xac-nhan-db procurement`, `DB_HOST == db`, `APP_ENV` rỗng và tên máy MySQL khớp biến `P7_LOCAL_DB_HOSTNAME` (lấy từ container `db`). Đường ghi dev không làm.
- [x] Bộ lập kế hoạch và bộ chạy bước 1 đến 8; bắt lỗi theo mục 5; tính chênh lúc ghi (không có cờ `--buoc`; tài khoản nạp liệu tạo trực tiếp, vì `provision_user` đòi hồ sơ nhân sự)
- [x] `change_log_batching`, dòng tổng hợp, đối chiếu (kế hoạch với thực ghi, số đếm trước / sau), báo cáo lệch an toàn. Đo thật trên local: 137 giây lượt đầu, 33.543 dòng nhật ký hành động, 180 dòng nhật ký thay đổi
P7b:
- [ ] `import_batch_id` ở `create_bom`, `revise_bom` + bài API không nhận trường đó
- [x] `--xoa-lo` (phần mã, pháp lý, tính chất của P7a) và `--nghi-ms` đã có ở P7a; riêng phần xóa bản định mức của `--xoa-lo` ở P7b
- [ ] Vân tay qua `normalize_line`, bảng nhánh 4.2, `--len-hieu-luc`
P7c:
- [ ] Từ điển và bộ lập kế hoạch cặp mã khi có tệp (CR con)

## 12. Xong khi

Chạy thử trên phiên READ ONLY in đủ số mỗi bảng; lượt ghi trên `rv_p7_<ngày>` ra số theo mục 7 phase 03; lượt hai thêm 0, sửa 0; các dòng
B của đợt đạt theo phase 03.

## 13. Sửa theo rà mã ([báo cáo](reports/ra-ma-sau-lap-trinh.md), 14/12/2026)

Không có điểm chặn; tám điểm nên sửa đã sửa, mỗi điểm kèm bài ở `test_san_pham_p7_ra_ma_cr822.py` và `test_san_pham_p7_dich_ghi_cr822.py`:

| Điểm | Sửa |
|---|---|
| N1 | `sheet_reader` gọi `reset_dimensions()` trước `iter_rows` (dimension sai như `A1:A1` không còn cắt cụt); cột con không đòi tiêu đề nằm ngoài dòng vẫn hợp lệ |
| N2 | `applier_core` bắt `DataError` và `OperationalError` mã dữ liệu (1264, 1265, 1292, 1366, 1406, 1411) như lỗi của một đối tượng, L13, lô không chết; `planner_attributes` đặt trần 10^13 (cột `Numeric(18,4)`), cả sau khi đổi đơn vị và kích thước, vượt thì L08 và không ghi |
| N3 | `check_zip_safety`: trần giải nén 600 MB, 5.000 phần tử, tỉ lệ nén 250 lần mỗi mục (tệp thật tối đa khoảng 36), từ chối tên mục có `..` hoặc đường tuyệt đối; bài canh `openpyxl.DEFUSEDXML` |
| N4 | Đường ghi local đòi thêm `--xac-nhan-may <@@server_uuid>`: giá trị đọc từ chính kết nối, câu từ chối in ra để người chạy gõ lại có chủ ý. **Giới hạn nói rõ:** `DB_HOST`, `APP_ENV`, `P7_LOCAL_DB_HOSTNAME` và uuid đều là thứ người chạy đặt được hoặc đọc được từ máy chủ đích, nên người cố ý trỏ vào máy chủ khác vẫn qua được; không có tín hiệu bất khả giả từ phía mã. Lớp phòng thủ còn lại: mặc định từ chối mọi đích ngoài `sp_p7_*` / `rv_*` và `procurement` của compose local, cổng sao lưu bắt buộc. Đường ghi dev, prod không tồn tại; muốn có thì CR riêng với tín hiệu do hạ tầng cấp |
| N5 | `--xoa-lo` in cảnh báo cố định (không hoàn tác điền ô trống mã cũ, giá trị tính chất mã cũ, tên đã gắn mã cũ, cờ nơi gia công; lùi hẳn dùng bản sao lưu), đòi `--xac-nhan-xoa-lo <id>`, qua cùng phép kiểm đích, lấy khóa `<db>:p7_import`, cuối lượt in số bản ghi không xóa được |
| N6 | `backup_gate`: đường local từ chối nếu không có `--da-sao-luu <tệp>` (mới trong 24 giờ, kết thúc `Dump completed`) hoặc tự chạy `mysqldump` vào thư mục báo cáo ngoài repo (quyền 0600, mật khẩu qua `MYSQL_PWD`) |
| N7 | `apply_names` dựng từ điển khóa tên sang id một lần |
| N8 | Mục 11 tích `[x]` cho `--xoa-lo`, `--nghi-ms` của P7a |
| G1, G4 đến G7 | Ô trống nhất quán (`trade_name` chỉ khoảng trắng là trống), `ensure_loader_user` bắt `IntegrityError`, báo cáo `.xlsx` và `.md` sinh ra quyền 0600 (umask), `.gitignore` thêm `.p7-loader.env` và thư mục kết quả, `planner_products.py` còn 189 dòng (tách `planner_products_merge.py`, `planner_product_name.py`) |
| G2, G3 | Ghi nhận: chữ giữ chỗ (`x`, `?`, `-`, `0`) trên DB coi là tên trống; người cố ý xóa trắng một ô thì lượt chạy lại điền lại (luật điền ô trống) |
| G8 | Ca MySQL (READ ONLY thật, `GET_LOCK`, khóa dòng) chỉ chạy bằng `kiem_san_pham_p7_mysql.py`, chạy lại mỗi lần đổi bộ ghi |
