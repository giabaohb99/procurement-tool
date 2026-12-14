# RÀ MÃ D15 VÀ CỤM (a) VÒNG 4: GHI NHẬN NỘI BỘ, LÔ / THƯƠNG HIỆU BÊN NHẬN, MỨC CHUNG

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Rà commit `475c8d4f3` (gộp ở `cb076ea13`) so với [plan.md](../plan.md) bản 0.5 mục 4.1, dòng D15 của
`doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md` và [ra-ma-phan-a-cum-a.md](ra-ma-phan-a-cum-a.md) mục Vòng 3 (N3-1, N3-2, G3-1, G3-2).
Số dòng theo bản ở `475c8d4f3`. Đường dẫn ngắn: `stock/` là `backend/app/modules/stock/`. Tự đọc mã và tự chạy thử; không sửa mã, không
ghi DB local chung (chỉ một câu SELECT đọc để đối chứng lỗi C1).

## 1. Kết luận

**Trả lại.** Một lỗi chặn: model `StockReason` có thêm cột `transfer_kind` mà migration không tạo, nên trên MySQL thật (đã nâng `stock820`)
mọi lần nạp loại nhập xuất qua ORM lỗi 1054: lập phiếu kho có loại nhập xuất, xác nhận phiếu, ghi nhận nội bộ, seed loại nhập xuất đều hỏng.
Bộ kiểm chạy SQLite dựng bảng từ model nên không bắt được. DB local chung đang ở `stock820` và đang dính lỗi này.

Phần còn lại đạt ý D15: không lách được bước duyệt vào Lỗi / Hủy, không sang kho vật lý khác, người dùng gửi `transfer_kind` bị bỏ qua, lỗi
giữa chừng lùi hết không để nháp, phạm vi công ty giữ đúng, tồn âm chặn, lô và thương hiệu giữ ở bên nhận. Có năm điểm nên sửa, ba điểm ghi nhận.

## 2. Lỗi

### 2.1. Chặn

**C1. `StockReason.transfer_kind` có ở model, không có ở migration: MySQL thật lỗi 1054 ở mọi đường đọc loại nhập xuất.**

- Tệp: `stock/model.py:38` (dòng thêm nhầm vào lớp `StockReason`; dòng đúng là `:86` của `StockDoc`). Migration `stock820` chỉ thêm cột vào
  `tab_stock_doc`; `stock810` tạo `tab_stock_reason` không có cột này; tài liệu 01 cũng chỉ khai cột ở `tab_stock_doc`.
- Ảnh hưởng: SQLAlchemy chọn mọi cột của `StockReason` khi nạp cả đối tượng: `doc_service._check_header` (`_require(db, StockReason, ...)`,
  chạy ở mọi lần lập và sửa phiếu có `reason_id`), `rules` (đọc `ctx.reason` khi xác nhận), `reason_seed.ensure_stock_reasons` (INSERT có cột
  này), danh sách loại nhập xuất. Đường mới `internal-move` chỉ đọc `StockReason.id` nên qua được bước đầu nhưng chết ở `create_doc`.
- Tái hiện (đã chạy):
  1. MySQL 8.4 tạm: dựng bảng từ model, bỏ cột `transfer_kind` ở hai bảng cho giống DB thật ở `stock819`, `alembic upgrade head`
     (lên `stock820`), rồi `db.query(StockReason).first()`: `OperationalError (1054, "Unknown column 'tab_stock_reason.transfer_kind' in
     'field list'")`; `ensure_stock_reasons`: `(1054, "Unknown column 'transfer_kind' in 'field list'")`.
  2. DB local chung (chỉ SELECT): `alembic_version` = `stock820`, `information_schema` chỉ có `tab_stock_doc.transfer_kind`; chạy cùng câu ORM
     trong container `procurement-tool-api-1` ra đúng lỗi 1054 trên.
- Đề xuất: xóa dòng `stock/model.py:38`. Thêm một bài kiểm canh: mọi cột của `Base.metadata` thuộc bảng `tab_stock_*` phải có trong một
  migration (hoặc chạy `alembic upgrade head` rồi so `compare_metadata` trên MySQL ở CI). Sau khi sửa, thử lại một phiếu thật trên dev.

### 2.2. Nên sửa

**N4-1. Ghi nhận nội bộ lấy hàng ra khỏi kho con Hủy về Dùng được, không duyệt, không lý do.**

- Tệp: `stock/rules.py:468-490` (luật 32 chỉ xét kho con **đến**), `stock/doc_service.py:375-383`.
- Tái hiện (đã chạy): NM1 nhập 10; phiếu chuyển NM1 sang NMH (Hủy) 5, có ghi chú, xác nhận: kiểu 2, đạt. Người chỉ có `stock_doc.create`
  gọi `internal-move` NMH sang NM1 5: 201, NM1 lại 10, NMH 0. Quyết định đưa vào Hủy (có lý do, qua xác nhận) bị gỡ bằng một bước không ai duyệt.
- Căn cứ: plan 4.1 liệt kê lối ghi nhận nội bộ *sang Dùng được, sang Chờ kiểm, sang Giữ hộ, đi ra từ Lỗi* (không có *ra từ Hủy*);
  05-man-hinh dòng 282 ghi *Hủy chỉ xuất hủy tại chỗ*.
- Đề xuất: luật 32 chặn kiểu 1 khi kho con **đi** là Hủy (`SubWarehouseKind.SCRAP`). Lấy hàng ra khỏi Hủy (nếu A1 cho phép) đi phiếu chuyển
  thường có xác nhận, hoặc chặn hẳn theo 05 dòng 282. Cần A1 chốt một câu.

**N4-2. Đổi lô / thương hiệu bên gửi trên dòng đang có mà client gửi lại ô bên nhận cũ thì bên nhận không theo: phiếu thành chuyển lô / chuyển
thương hiệu ngầm.**

- Tệp: `stock/doc_service.py:173-179` (điều kiện `dst not in values`), cộng với biểu mẫu v2 `frontend-v2/src/modules/inventory/utils/stock-doc-form.ts:157`
  (`to_lot_id` nằm trong `PRESERVED_LINE_FIELDS`, gửi lại nguyên giá trị cũ) và `:343` (`to_brand_id ?? brand_id`, cũng gửi lại giá trị cũ).
- Tái hiện (đã chạy): phiếu chuyển NM1 sang NM2, dòng lô L1 (máy điền `to_lot_id` = L1). PATCH đổi `lot_id` = L2 **không** gửi `to_lot_id`:
  bên nhận theo L2, đúng. PATCH giống biểu mẫu (gửi `lot_id` = L1, `to_lot_id` = L2 cũ): dòng thành L1 sang L2, xác nhận đạt, NM2 nhận 3 của
  **lô L2**, không cảnh báo (luật 10 chỉ chặn khi không đổi gì).
- Mức hiện tại: màn v2 chưa có chỗ đổi lô trên dòng đang có (lô chỉ điền lúc lập từ tồn, `stock-doc-prefill.ts:62-74`), nên chưa dính trên màn;
  phần thương hiệu là lỗi có từ trước (màn đổi `brand_id` mà vẫn gửi `to_brand_id` cũ; ô *Thương hiệu nhận* có tô vàng nên người dùng thấy được).
  Lần này máy bắt đầu điền `to_lot_id` nên mọi phiếu chuyển lập trên màn đều mang lô bên nhận cũ trong `preserved`.
- Đề xuất: ở `_sync_lines`, coi ô bên nhận là *đang theo bên gửi* cả khi client gửi lại đúng giá trị cũ:
  `if getattr(line, dst) is None or (before[dst] == before[src] and values.get(dst, before[dst]) == before[dst])`. Hoặc ở biểu mẫu bỏ `to_lot_id`
  khỏi `PRESERVED_LINE_FIELDS` và gửi `to_brand_id` = null khi bằng bên gửi. Thêm bài kiểm *đổi lô bên gửi kèm `to_lot_id` cũ*.

**N4-3. Lỗi khóa dòng tồn khi ghi nhận nội bộ trả 404 *Không tìm thấy phiếu kho* thay vì thử lại.**

- Tệp: `stock/controller.py:166-177`, `stock/posting_service.py:628-642` và `:203-209`.
- Cách xảy ra (đọc mã, chưa dựng được ca đua): `_lock_balances` gặp `IntegrityError` khi hai giao dịch cùng tạo một dòng tồn mới thì ném
  `_Retry`; `post_stock_doc` lùi giao dịch rồi gọi lại `_post_once(doc_id)`. Với đường thường phiếu nháp đã commit nên lần hai chạy được. Với
  `internal-move` phiếu nháp chưa commit, lần lùi xóa luôn phiếu, lần hai `claimed != 1` và trả 404. Không hỏng dữ liệu, nhưng người dùng thấy
  câu sai khi hai người cùng ghi nhận vào một kho con chưa có dòng tồn của mã đó.
- Đề xuất: ở `internal_move` bọc cả *lập + xác nhận* trong vòng thử lại (bắt `_Retry` hoặc 404 do lùi, lập lại phiếu), hoặc cho
  `post_stock_doc` một cờ không tự thử lại để nơi gọi tự làm lại cả bước lập.

**N4-4. Phiếu chuyển lỗi / hủy đã xác nhận vẫn xóa được lý do.**

- Tệp: `stock/doc_service.py:293-308` (`note` thuộc `POSTED_EDITABLE_FIELDS`, giá trị rỗng được nhận).
- Tái hiện (đã chạy): phiếu kiểu 2 ghi chú *Bao rách*, xác nhận; người có `stock_doc.write` PATCH `{"note": ""}`: 200, ghi chú rỗng. Luật 32
  bắt lý do lúc xác nhận nhưng sau đó mất được, phiếu in ra không còn lý do.
- Đề xuất: phiếu `transfer_kind` = 2 đã xác nhận thì không nhận `note` rỗng (400 *phiếu chuyển lỗi / hủy phải giữ lý do*); nhật ký đã ghi lần sửa.

**N4-5. Tài liệu nói dòng giữ hộ không mang mức chung, mã vẫn gắn khi dòng giữ hộ không có thương hiệu.**

- Tệp: `stock/stock_matrix.py:250-254` (`_acc(accs, product_id, None)` trả lại đúng dòng giữ hộ không thương hiệu);
  `doc/erp/kho/tai-lieu-ky-thuat/api.md` (đoạn mức chung: *Dòng chỉ có hàng giữ hộ không tính là dòng tồn và không mang mức chung*).
- Tái hiện (đã chạy): nơi gia công GC, mức chung 50, chỉ có dòng tồn ở GCG (Giữ hộ) thương hiệu trống 7: màn 2 một dòng
  `held_qty` 7, `min_qty` 50, `short_qty` 50, `level_common` true. Số thiếu đúng (dòng giữ hộ dùng được 0), chỉ là mức hiện trên dòng hàng của
  người khác. phase-01 có ghi đúng giới hạn này; api.md thì không.
- Đề xuất: sửa câu api.md cho khớp (ghi rõ ca thương hiệu trống), hoặc tách dòng giữ hộ khỏi khóa `(mã, thương hiệu)` khi gắn mức. Không gấp.

### 2.3. Ghi nhận

| # | Tệp:dòng | Nội dung |
|---|---|---|
| G4-1 | `stock/controller.py:94-95` | Ẩn kiểu 1 mặc định áp cho mọi lời gọi danh sách, kể cả lọc `source_id`. Khi cụm (c) làm *Kiểm xong* (một nhóm gồm ghi nhận nội bộ + phiếu dạng hủy chung chứng từ gốc), màn hiện cả nhóm phải gửi `transfer_kind` hoặc bỏ ẩn khi có `source_id`, không thì thiếu phiếu |
| G4-2 | `stock/posting_service.py:672-676` | Hủy một ghi nhận nội bộ cần người khác người lập (luật 21 cho việc hủy, ô cấu hình mặc định bật). Thủ kho ghi nhầm kho con tự sửa bằng một ghi nhận ngược lại, không tự hủy được. Đúng luật hiện tại; nên ghi vào HDSD |
| G4-3 | `stock/controller.py:154-182` | Đường mới chỉ cần `stock_doc.create` trong phạm vi công ty, không cần `approve`: đúng D15. Hệ quả: người chỉ có quyền lập đưa được hàng từ Lỗi, Chờ kiểm về Dùng được (plan 4.1 cho phép *đi ra từ Lỗi*). Nếu muốn QA gác lối ra Lỗi thì phải là quyết định riêng |

## 3. Từng điểm được giao

### 3.1. D15

| Điểm | Kết quả | Bằng chứng |
|---|---|---|
| Ghi nhận nội bộ vào Lỗi / Hủy | **Chặn đúng** | Luật 32 `rules.py:483`; bài `test_ghi_nhan_noi_bo_chan_loi_huy_khac_kho_vat_ly_va_thieu_ton` (NML, NMH 400) |
| Ghi nhận nội bộ sang kho vật lý khác, kho hệ thống, kho cha | **Chặn đúng** | Thử tay: TM1 (kho vật lý khác), VANCHUYEN1, KHOCANG1: 400 luật 32; NM, KHOTONG: 400 luật 3; cùng kho con NM1: 400 luật 10. Số phiếu trước sau bằng nhau |
| Ghi nhận nội bộ vào Giữ hộ hàng của mình | **Chặn đúng** | Thử tay GC1 sang GCG: 400 luật 31, không để phiếu |
| Ra khỏi Hủy | **Lọt**, xem N4-1 | |
| Người dùng gửi `transfer_kind` | **Bị bỏ qua** | `StockDocCreate`, `StockDocUpdate` không có trường này (Pydantic bỏ trường lạ). Thử tay: POST `/docs` gửi 1, kho đến NML: phiếu ra 2; PATCH gửi 1 kèm đổi kho đến NM2: ra 0 |
| Đổi kho trên nháp | **Đạt** | `apply_transfer_kind` chạy ở `create_doc` và `update_doc`. Thử tay: đổi kho đến NM2 → 0, NMH → 2, đổi kho đi sang TM1 → 0. Phiếu nháp cũ lệch kiểu: luật 32 chặn, lưu lại thì máy xếp đúng (bài có sẵn) |
| Sao chép phiếu ghi nhận nội bộ | **Đạt** | `copy_doc` lấy đầu phiếu theo `StockDocCreate` nên không chép kiểu; thử tay ra nháp kiểu 0, đi đường xác nhận thường |
| Lỗi giữa chừng lùi hết, không nháp mồ côi | **Đạt**, trừ N4-3 | `create_doc` lỗi: `db.rollback()`; ngoài phạm vi: `_ensure_in_scope` lùi; lỗi luật: `_post_once` lùi trước khi trả. Bài có sẵn đếm số phiếu trước sau; thử tay thêm ca 403 phạm vi |
| Quyền và phạm vi công ty | **Đạt** | `require("stock_doc", "create")` + `_ensure_in_scope(..., "create")`. Thử tay: người phạm vi công ty A, `company_id` = B: 403, không còn phiếu; `company_id` = A: 201; người chỉ `read`: 403 |
| Tồn âm | **Đạt** | Luật 7 luôn chặn (`posting_service.py:320-323`), không có cấu hình cho âm; `acknowledged=True` chỉ bỏ qua cảnh báo, không bỏ lỗi chặn. Bài có sẵn: thiếu tồn 400, tồn giữ 10 |
| Lô, thương hiệu | **Đạt** | Thử tay: NM1 lô L1 thương hiệu ABA 10, ghi nhận 4 sang NMQ: NMQ nhận ABA, L1, tình trạng chờ kiểm 4 |
| Phiếu hủy chép kiểu | **Đạt** | `_COPY_DOC_FIELDS` có `transfer_kind`; luật 32 miễn phiếu hủy. Bài có sẵn |
| Danh sách ẩn kiểu 1 | **Đạt**, xem G4-1 | `controller.py:94-95`; `transfer_kind=1` hiện lại |
| `enforce_maker_checker=False` | **Đạt** | Chỉ tắt luật 21; phiếu chuyển vốn không thuộc luật 21 (chỉ điều chỉnh và xuất hủy) nên không mở thêm gì |

### 3.2. Lô và thương hiệu bên nhận (N3-2)

| Ca | Kết quả |
|---|---|
| Chuyển lô L1, kho nhận nhận đúng L1 | **Đạt** (bài `test_chuyen_kho_giu_lo_ben_nhan`; thử tay qua API: dòng lưu `to_lot_id` = L1) |
| Đổi bên gửi sau khi đã có dòng, không gửi ô bên nhận | **Đạt**: đổi `lot_id` L1 → L2 thì `to_lot_id` theo L2; đổi `brand_id` thì `to_brand_id` theo |
| Đổi bên gửi, client gửi lại ô bên nhận cũ | **Lỗi** N4-2 |
| Bên nhận ghi rõ thương hiệu khác (mua bán nội bộ) | **Đạt**: dòng ABA → IDA giữ IDA khi tạo, khi PATCH không gửi `to_brand_id`, và sau xác nhận NM2 nhận IDA |
| Phiếu nháp cũ chưa lưu lại | Chưa điền (máy chỉ điền lúc lưu; `posting_service._line_key` vẫn đọc thẳng ô bên nhận). phase-01 đã ghi việc soát phiếu cũ; nháp cũ nên lưu lại trước khi xác nhận |

### 3.3. N3-1, G3-1, G3-2, tên kho vật lý

| Điểm | Kết quả | Bằng chứng |
|---|---|---|
| N3-1 mã chưa có tồn, có mức IDA và mức chung | **Đạt** | Bài mới `test_muc_chung_khi_ma_chua_co_ton_va_dong_chi_giu_ho`: (trống, 60, thiếu 60, chung) và (IDA, 40, thiếu 40). Thử thêm ca mã đã xuất hết (dòng tồn 0 bị lọc `qty != 0`): cùng kết quả |
| G3-1 `ItemKpi.level_common` | **Đạt** | `warehouse_schema.py:449`, `item_detail.py:67-68`: đúng khi có phần mức chung (ca trên: ô mức 100, `level_common` true). Giao diện `stock-item-page.tsx:312` đọc đúng tên |
| G3-2 dòng chỉ có hàng giữ hộ | **Đạt** với dòng có thương hiệu; còn ca thương hiệu trống, xem N4-5 |
| `warehouse_site_name`, `to_warehouse_site_name` | **Không lộ** | Chỉ trả tên kho cha của kho trên phiếu đã qua phạm vi; tên kho con vốn đã có ở `warehouse_name`. Thử tay: người phạm vi công ty A không thấy phiếu công ty B ở kho *Nhà máy bí mật* (danh sách rỗng). Kho con hệ thống trả rỗng (bài có sẵn) |

## 4. Cổng kiểm đã chạy

Xuất `475c8d4f3` (`backend`, `test`, `scripts`, `frontend-v2/src/shared/constants`) ra `D:/tmp/ra810d15`; container riêng từ ảnh
`procurement-tool-api:latest`, mạng riêng `ra810d15net`, MySQL 8.4 tạm `ra810d15-db`. Xong đã xóa container, mạng và thư mục tạm.

| Lệnh | Kết quả |
|---|---|
| `pytest test_ghi_nhan_noi_bo_cr810.py test_kho_ba_cap_cr810.py` + 14 tệp `test_kho_*.py` `-n 3 --timeout=120` | 213 đạt (132 giây) |
| Bài thử tay `test_ra_tay_d15_v4.py` (chỉ ở thư mục tạm, 11 ca) | Ra N4-1, N4-2, N4-4, N4-5; các ca còn lại đạt như mục 3 |
| `alembic heads` | Một đầu `stock820` |
| MySQL 8.4 tạm ở `stock819`: `upgrade stock820` / `downgrade stock819` / `upgrade stock820` | Đạt: cột `tab_stock_doc.transfer_kind` SMALLINT NOT NULL mặc định 0; lùi thì mất cột; nâng lại có lại |
| Sau `upgrade head`: nạp `StockReason` qua ORM, `ensure_stock_reasons` | **Lỗi 1054**, xem C1 |
| `gen_status_ts.py --check` (chạy với đủ cây repo) | `OK: statuses.ts đã khớp với backend (100 bộ mã)` |

Chưa rà: giao diện cho ghi nhận nội bộ (chưa có trong commit này, để cụm c); `ruff` (ảnh không có).

**Kết luận: trả lại** (C1 chặn; sửa C1 xong thì N4-1..N4-5 làm ở cụm sau được).
