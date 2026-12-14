# Rà mã độc lập: cụm (b) lượt 3, thủ kho chỉ thấy và chỉ thao tác ở kho mình (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `aaf2b15b9` so với lượt 2 (`3841a566b`), chỉ các tệp của cụm b (`catalog/warehouse_rules.py`,
`catalog/keeper_service.py`, `stock/controller.py`, `stock/scope_guard.py`, `stock/report_service.py`, bài kiểm, `api.md`,
phase-01). Phần gộp `erp-v2` và Sản phẩm nằm trong dải `3841a566b..aaf2b15b9` nhưng ngoài phạm vi. Mục 8 rà thêm commit
`ccfda266e` (theo yêu cầu bổ sung). Các tệp cụm b ở HEAD (`0864e3650`) giống `ccfda266e`.

Đối chiếu: [ra-ma-cum-b-luot-2.md](ra-ma-cum-b-luot-2.md), luật chủ dự án chốt cho lượt 3 (a, b), `doc/erp/kho/tai-lieu-ky-thuat/api.md`,
`backend/app/core/scoping.py`.

## 1. Kết luận

**TRẢ LẠI.** C1 lượt 2 đã đóng. C2 lượt 2 mới đóng một phần. Còn ba lỗi chặn:

- C1: người có hai grant (*của mình* + *công ty* hoặc phạm vi rộng khác) không bị luật kho mình gác, nên vế *phiếu mình lập* của grant
  *của mình* cho lập phiếu ở công ty bất kỳ, kho bất kỳ. Phép hợp sai ở đường ghi.
- C2: vẫn đọc được tồn ở kho ngoài phạm vi `stock`: câu lỗi *Không đủ tồn ... tồn 9, cần 1000* ở `preview` / `confirm`, các dòng
  kết quả của `confirm`, và dòng đếm gõ tay trên phiếu điều chỉnh (lưu xong máy điền `book_qty`).
- C3: một bài kiểm cũ đỏ do đổi luật: `test_kho_phieu_nhap.py::test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap`.

## 2. Lỗi chặn

### C1. Hai grant: vế *phiếu mình lập* mở lập / sửa / xác nhận ở mọi công ty, mọi kho

- Chỗ: `backend/app/modules/stock/scope_guard.py:48-60` (`doc_scope_error`): `if not has_only_own_scope(profile, action): return None`.
- Vì sao sai: `get_scoped` lấy HỢP các grant, và grant *của mình* của `stock_doc` có vế `created_by == user`
  (`scoping.py:777`, `include_created=True`). Phiếu vừa lập luôn khớp vế đó, nên với người có thêm bất kỳ grant nào không tính như
  *của mình* thì `doc_scope_error` trả None ngay, bỏ luôn luật kho mình. Phép hợp đúng là: được nếu grant rộng cho phép, HOẶC luật
  kho mình cho phép. Hiện tại là: được nếu grant rộng cho phép, HOẶC *mình lập* (luôn đúng).
- Kịch bản (bài nháp, mục 7):
  - Thủ kho gán NM, `stock_doc` *của mình* đủ hành động, cộng `stock_doc` *công ty* với công ty A. `POST /api/stock/docs` công ty B,
    kho TM1: **201** (mong 403: không phải kho mình, không phải công ty mình). Đây là đi qua ranh pháp nhân.
  - Cùng thủ kho, grant *công ty* khi chưa gắn công ty (grant đó không phủ gì, log `scope chan`): lập ở TM1 vẫn **201**.
  - Sau đó sửa, xác nhận (nếu có người khác xác nhận), xóa phiếu này đều qua cùng đường.
- Lỗ này có từ trước (lượt 2 cũng trả True khi có grant rộng), nhưng nay là đúng chỗ lượt 3 phải đóng (C2 a), và đề bài hỏi riêng
  *hai grant OR đúng không*. Bài `test_hai_vai_phieu_cua_minh_cong_tat_ca_khong_bi_luat_kho_minh` chỉ thử grant `all`, nên không bắt.
- Gợi ý: tách grant như `is_company_in_scope` đã làm: `others` = grant không thuộc `OWN_LIKE_SCOPES`; nếu `others` có và
  `get_scoped(..., {**profile, "grants": others}, action)` thấy phiếu thì None; không thì xét luật kho mình / người lập theo các grant
  *của mình* (nếu không có grant *của mình* thì trả `""`). Bài kiểm: *của mình* NM + *công ty* A lập phiếu công ty B ở TM1 là 403,
  công ty A ở TM1 là 201, công ty B ở NM1 (dòng gán mọi công ty) là 201.

### C2. Vẫn đọc được tồn kho ngoài phạm vi `stock`

Ba đường, cùng loại *đường vòng* với `count-lines` mà lượt 3 đã chặn:

1. **Câu lỗi của hàm xác nhận mang số tồn.** `posting_service.py:338` *Không đủ tồn: ...: tồn {have_qty}, cần {need}* (và `:446`
   *Ghi lùi làm tồn âm ... thiếu ...*). Controller chỉ che `qty_before` / `qty_after` (`controller.py:357-363`), không che câu lỗi.
   Kịch bản (bài nháp): thủ kho NM (`stock`, `stock_doc` đều *của mình*) lập phiếu chuyển TM1 → NM1 số lượng 1000 (được, vì kho
   nhận là kho mình, đúng luật a), bấm xem trước: `errors[0].message` = *Không đủ tồn: mã CHT9001, Kho TM › Nguyên liệu, thương hiệu
   IDA: tồn 9, cần 1000*. Ngay cả khi bỏ số, có / không có lỗi vẫn cho dò tồn bằng cách đổi số lượng; nhưng số thẳng trong câu là lộ
   trực tiếp.
2. **Kết quả `confirm` không che.** `controller.py:378-395`: `result.as_dict(...)` trả đủ `qty_before` / `qty_after` của mọi dòng;
   `_blocked` trả câu lỗi kèm số. Bài nháp: thủ kho NM xác nhận phiếu chuyển TM1 → NM1 do người khác lập: dòng kho TM1 trả
   `qty_before 5.0, qty_after 4.0`.
3. **Dòng đếm gõ tay.** `doc_service._apply_count_mode` + `count_service.refresh_count_lines` (gọi sau mỗi lần lưu) điền `book_qty`
   = tồn sổ của kho phiếu, `qty` = số đếm − tồn sổ, không xét phạm vi `stock`. Kịch bản (bài nháp): người có `stock_doc` *toàn bộ*,
   `stock` *của mình* gán NM, lập phiếu điều chỉnh ở TM1 với một dòng `is_count_line: true, counted_qty: 1`: `GET` phiếu trả
   `book_qty 9.0, qty -8.0` (đúng tồn TM1). `count-lines` bị 403 nhưng con đường này thì không. Người không có `stock.read` nào cũng
   làm được (đường này không đòi `stock.read`). Sao chép phiếu có dòng đếm cũng đi qua.

Gợi ý:
- (1) và (2): cho hàm xác nhận biết kho nào người xem không được thấy tồn (ví dụ tham số `hidden_warehouse_ids` hoặc hàm hỏi
  `stock_scope_allows`), câu lỗi ở kho đó bỏ số (*Không đủ tồn ở kho ... để xuất*), dòng kết quả để null; dùng chung cho `preview`,
  `confirm`, `_blocked`, `cancel`. Gom phần che hiện ở `preview_stock_doc` thành một hàm, gọi ở cả bốn đường.
- (3): ở `create` / `update` / `copy`, phiếu điều chỉnh có dòng đếm mà kho phiếu ngoài phạm vi `stock.read` thì 403 cùng câu với
  `count-lines`; hoặc `serialize_doc` để null `book_qty` và `qty` của dòng đếm khi người xem không có `stock.read` phủ kho phiếu (cách
  đầu gọn hơn và hợp nghĩa: không có quyền xem tồn thì không kiểm kê).
- Bài kiểm cho cả ba, viết theo kịch bản trên.

### C3. Bài kiểm cũ đỏ

- `test/backend/test_kho_phieu_nhap.py:183` `test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap`: người *của mình* chưa gán kho lập
  phiếu, nay nhận 403 (đúng luật mới), bài đọc `["data"]` nên `KeyError`. Đỏ ở cả `aaf2b15b9` và HEAD. Commit báo chạy bài liên quan
  nhưng tệp này không nằm trong bộ đã chạy.
- Gợi ý: gán kho cho a1 và a2 (hoặc lập phiếu bằng `make_doc`) rồi giữ ý bài: a2 không thấy phiếu a1 ở kho không phải của a2.
  Chạy lại cả bộ kho (mục 7) trước khi gửi rà.

## 3. Lỗi nhỏ

- **N1. Giao diện hiện 0 khi `qty_before` / `qty_after` null (đổi hành vi, cần sửa giao diện).**
  `frontend-v2/src/modules/inventory/utils/stock-doc-form.ts:390-391` (`toNumber(...) ?? 0`) nên cột *Tồn trước* / *Tồn sau* của
  dòng phiếu hiện `0` / `0`; `components/stock-confirm-dialog.tsx:79` hiện *Tồn sau* `0` (cột *Tồn trước* thì trống vì
  `formatQuantity(null)` ra chuỗi rỗng). Không ra NaN, không báo thiếu sai (thiếu chỉ khi `after < 0`), nhưng người dùng đọc là kho
  hết hàng. Cần sửa giao diện: null thì để trống hoặc ghi *Không có quyền xem tồn*, `LineStockView` mang cờ ẩn. Kiểu
  `StockPreviewLine.qty_before` nên cho `null`. Việc của phần giao diện; nên làm cùng đợt với C2 vì `confirm` cũng sẽ trả null.
- **N2. Hiệu năng câu đệ quy.** MySQL 8.0.46 local (108 kho, 53 phiếu): CTE dựng MỘT lần (`Materialize recursive CTE ... loops=1`,
  có khử trùng), không N+1. Nhưng điều kiện `warehouse_id IN (warehouse_id, to_warehouse_id, dest_warehouse_id)` làm MySQL quét cả
  bảng CTE cho mỗi dòng ngoài (`Table scan on anon_2 ... loops=26`), trong khi bản lượt 2 tra theo chỉ mục tự sinh. Với thủ kho gán
  kho tổng (mọi kho) và vài trăm nghìn dòng sổ là vài chục triệu phép so. Gợi ý: ba vế `column IN (SELECT warehouse_id FROM mine
  WHERE ...)` nối bằng OR, hoặc đo lại trên dev có dữ liệu thật trước khi lên prod.
- **N3. Thủ kho kho nhận lập / xác nhận được phiếu chuyển rút hàng từ kho người khác.** Đúng chữ luật (a) *chạm kho mình*, bài nháp
  xác nhận TM1 → NM1 bởi thủ kho NM: 200, tồn TM1 giảm. Chủ dự án nên xác nhận có muốn vậy không (thường kho giao mới xác nhận phần
  xuất). Không chặn.
- **N4. Đính kèm của phiếu.** `file_registry` gác tệp phiếu kho bằng `stock_doc.write` + phạm vi (`get_scoped`), không qua
  `doc_scope_error`, nên thủ kho gắn / gỡ tệp được ở phiếu người khác lập ở kho mình, trái câu *sửa chỉ phiếu mình lập*. Tệp không đổi
  tồn; chủ dự án quyết có cần không.
- **N5. `POST /api/stock/po-lines/{id}/deliveries`** (*Lần nhận mới*) chỉ xét công ty qua `is_company_in_scope`, không xét
  `data.warehouse_id` thuộc kho mình. Tạo lần giao ở kho khác (chưa phải phiếu kho). Nên thêm một câu kiểm.
- **N6. Lọc `warehouse_id` ở `GET /api/stock/docs`** chỉ so `warehouse_id` / `to_warehouse_id`; phiếu đi đường về kho đó
  (`dest_warehouse_id`) có trong phạm vi nhưng không ra khi lọc theo kho đến. Thêm cột cho cùng nghĩa với C1.
- **N7. Gọi lặp.** `_load` gọi `get_scoped` rồi `doc_scope_error` lại gọi `get_perm_profile` + `get_scoped` lần hai; đường ghi gọi
  thêm lần ba ở `_ensure_in_scope`. Không sai, chỉ thừa truy vấn.

## 4. Soi theo yêu cầu

| Điểm | Kết quả |
|---|---|
| C1 lượt 2 (`dest_warehouse_id`) | Đóng. `KEEPER_WAREHOUSE_COLUMNS` dùng ở `keeper_scope_cond`, nên danh sách (`apply_scope`), chi tiết (`get_scoped`), `transit-docs`, báo cáo và bản xuất (`ReportContext.stock_cond` trên `StockDoc`) cùng theo. Không có đường xuất Excel riêng cho danh sách phiếu. Bài `test_c1_...` kiểm danh sách, chi tiết, `transit-docs`, và dòng gán công ty khác không thấy |
| Đường ghi qua `doc_scope_error` | Tạo, ghi nhận nội bộ, sao chép (phiếu mới, phiếu nguồn chỉ cần đọc), sửa (trước và sau khi ghi: đổi kho sang kho khác bị 403 và cuộn lại), `count-lines`, xóa, xác nhận (`_load` + `_ensure_in_scope`), hủy. Không có đường đổi dòng riêng (dòng đi qua PATCH). Lọt: hai grant (C1), dòng đếm gõ tay (C2), tệp đính kèm (N4) |
| Người có quyền rộng | `company` / `all` không bị luật kho mình (`has_only_own_scope` sai) nên không bị chặn nhầm; bài `all` + `own` xanh |
| Hai grant OR | Đọc: đúng hợp. Ghi: sai (C1). `is_company_in_scope` tách grant đúng (bài `test_cong_ty_trong_pham_vi_theo_dong_gan_thu_kho`) |
| Phiếu tự sinh | Nhận hàng ĐMH (`receiving_service`), phiếu hủy hệ thống, `po_receipt_sync`, `po_price_sync` gọi thẳng `doc_service` / `posting_service`, không qua `scope_guard`: không bị 403 vì commit này. Hủy lần nhận ở màn thủ kho gác bằng `goods_receipt` + kho mình. `skip_delta` qua `is_company_in_scope`: nay theo dòng gán, người *của mình* chưa gán kho mất nút *Bỏ qua* (đúng luật). 451 bài nhận hàng / đồng bộ / giá theo ĐMH xanh |
| Câu SQL đệ quy | Chạy trên SQLite (bài kiểm) và MySQL 8.0.46 local (giao dịch, rollback): đúng số dòng, `Query.count()` đặt `WITH RECURSIVE` lên đầu câu, hai CTE trong một câu chạy được, `_evaluate` (thay cột bằng hằng) chạy được. Vòng cha con hỏng (A cha B, B cha A): dừng nhờ `UNION` khử trùng, ra đúng hai kho, cả SQLite và MySQL. Hiệu năng: N2 |
| Preview null | Mục N1: giao diện hiện 0, cần sửa |
| KB06 màn và Excel | Cùng `build_reorder`, cùng bộ lọc `keeper_scope_cond(StockLevel)` khi mọi grant đọc `stock` là *của mình*; bài kiểm cả hai. Người hai grant (*của mình* + *công ty*) thấy mức của mọi kho (bảng mức không có công ty), như trước |
| Một định nghĩa *kho mình* | `get_keeper_scopes` và `keeper_scope_cond` cùng đọc `keeper_warehouses`; bài cây cũ năm tầng so hai hàm. Luật kho con đã xếp tính lên kho vật lý giữ nguyên |
| `scope_message` | Chỉ báo khi mọi grant đọc thuộc `own` / `assigned` / `proc` và chưa gán kho; bài có ca `all` và ca `assigned` |
| Script dời dòng gán | Ghi *tên (tài khoản #id)*, bài kiểm có |
| Tên, chữ | Hàm động từ tiếng Anh (`keeper_warehouses` là danh từ nhưng trả câu SQL, chấp nhận), chuỗi và docstring tiếng Việt, không emoji, không dấu ngoặc kép góc |
| Bài kiểm mới | Đảo điều kiện thì đỏ: bỏ `dest_warehouse_id` làm `test_c1` đỏ; bỏ `WAREHOUSE_BOUND_ACTIONS` làm `test_c2a` đỏ; bỏ `CREATOR_ONLY_ACTIONS` làm `test_phieu_cua_minh_theo_hanh_dong` đỏ; bỏ che `preview` làm `test_c2b_xem_truoc` đỏ. Thiếu: hai grant có grant `company` (C1), câu lỗi có số (C2), dòng đếm tay (C2), `confirm` |

## 5. Đóng vai

**Thủ kho NM (chỉ *của mình*).** Danh sách phiếu có phiếu đi đường về NM: đạt. Lập phiếu ở TM1: 403 kèm câu rõ: đạt. Lập phiếu chuyển
TM1 → NM1 số lớn rồi xem trước: câu lỗi đọc ra tồn TM1 (C2). Màn phiếu hiện *Tồn trước 0, Tồn sau 0* ở dòng kho ngoài phạm vi (N1).

**Thủ kho NM kiêm kế toán công ty A (thêm `stock_doc` *công ty*).** Lập phiếu cho công ty B ở kho Thương mại: được (C1).

**Kế toán có `stock_doc` toàn bộ, `stock` chỉ NM.** *Lấy tồn sổ* ở TM1 bị chặn: đạt. Gõ một dòng đếm tay rồi lưu: thấy tồn sổ TM1 (C2).

## 6. Điểm đạt

- Luật (a) dồn vào một chỗ (`scope_guard`), hằng `WAREHOUSE_BOUND_ACTIONS` / `CREATOR_ONLY_ACTIONS` đọc ra đúng câu chủ dự án chốt;
  không đổi lõi `apply_scope`.
- `_ensure_in_scope` chạy sau khi ghi và cuộn lại: đổi kho của phiếu sang kho khác bị chặn mà không để lại dữ liệu.
- Câu 403 phân biệt *kho* và *người lập*; ngoài phạm vi xem vẫn 404.
- Một câu SQL đệ quy thay hai định nghĩa lệch độ sâu, chịu được vòng cha con.
- `is_company_in_scope` tách grant *của mình* / grant khác đúng phép hợp.

## 7. Kết quả chạy kiểm

| Lệnh | Kết quả |
|---|---|
| `test_pham_vi_cua_minh_theo_kho_cr810`, `test_thu_kho_kho_vat_ly_cr810`, `test_kho_phieu_nhap_xuat`, `test_pham_vi_duong_vong`, `test_pham_vi_cap_bac_ma_tran` | 791 đạt |
| 37 tệp kho / nhận hàng / đồng bộ ĐMH / giá theo ĐMH / bài canh (`dong_bo_*_cr810`, `gan_thu_kho_cr810`, `ghi_nhan_noi_bo_cr810`, `gia_kho_theo_dmh*`, `kho_*` 17 tệp, `nhan_hang_*_cr810` 6 tệp, `noi_goi_dong_bo_so_kho_cr810`, `pham_vi_khai_du_b07`, `pham_vi_luat_bat_bien`, `pham_vi_tai_chinh_kho_bao_cao`, `san_pham_p6_canh_cr816`, `san_pham_p6_che_nhat_ky_cr816`, `trang_tai_lieu_api`, `tro_ly_ghi_lan_nhan_kho_bat_so_cr810`, `tong_quan_ton_kho_theo_kho_nt2_8`) | 450 đạt, **1 đỏ** (C3) |
| HEAD (gồm `ccfda266e`): `test_pham_vi_cua_minh_theo_kho_cr810`, `test_thu_kho_kho_vat_ly_cr810`, `test_nhan_hang_theo_kho_cr810`, `test_kho_phieu_nhap`, `test_gan_thu_kho_cr810` | 46 đạt, **1 đỏ** (C3) |
| Bài nháp của lượt rà (bản sao `test/backend` trong `/tmp` của container, không đưa vào repo), 8 ca | Hai grant lập phiếu công ty B ở TM1: 201 (C1); hai grant với grant công ty rỗng: 201 (C1); xem trước lộ *tồn 9* (C2); dòng đếm tay ra `book_qty 9` (C2); xác nhận TM1 → NM1 trả `qty_before 5` ở TM1 (C2, N3); chưa gán kho lập phiếu: 403 (đạt); vòng cha con: dừng (đạt); 409 không chặn người gán ở kho con của kho vật lý khác (mục 8, đạt) |
| Script MySQL local (`keeper_warehouses`, `keeper_scope_cond`, `_evaluate`, `EXPLAIN ANALYZE`, vòng cha con; trong giao dịch, rollback) | Chạy đúng; số liệu ở mục 4 và N2 |

## 8. Rà thêm commit `ccfda266e` (scope_message ba đường danh sách, 409 gán trùng dòng kho con)

Kết luận phần này: **ĐƯỢC NHẬN**, hai lỗi nhỏ.

| Điểm | Kết quả |
|---|---|
| `GET /api/stock/balances` | `keeper_scope_message(..., "stock")`: chỉ khi mọi grant đọc `stock` thuộc `own` / `assigned` / `proc` và chưa có dòng gán. Cùng luật bốn đường tồn. Đúng |
| `GET /api/stock/docs` | Cùng luật trên `stock_doc`, cộng điều kiện *chưa lập phiếu nào* (`created_by == user`), không theo ô lọc. Người có grant rộng hơn: None. Đúng luật. Bài kiểm có ca đã lập phiếu, ca lọc `status`, ca đã gán kho |
| `GET /api/goods-receipt/purchase-orders` | Báo khi danh sách rỗng, không phải thủ kho, không có `has_broad_read`; giữ `message` cũ. Đúng luật sẵn có của màn thủ kho |
| 409 ở `POST /api/stock/sites/{id}/keepers` | Chỉ xét kho con TRỰC TIẾP của kho vật lý đang gán (`Warehouse.parent_id == warehouse.id`), chỉ khi kho đang gán là kho vật lý. Bài nháp: người có dòng ở TM1 được gán NM (201); không chặn nhầm kho vật lý khác. Đường cũ `catalog/keeper_controller.py:57` cũng gọi `add_keeper` nên hai đường cùng luật |

Lỗi nhỏ:
- **M1.** 409 không xét công ty: người có dòng ở NM1 cho công ty B bị chặn khi gán NM cho công ty A (bài nháp: 409), dù hai dòng
  khác nghĩa. Comment ghi là cố ý; chủ dự án nên xác nhận, hoặc chỉ chặn khi cùng `company_key`.
- **M2.** Chiều ngược chưa chặn: đã có dòng ở kho vật lý NM, gán thêm ở kho con NM1 (nếu `ensure_assignable` cho gán kho con) vẫn ra
  hai dòng cho một người. Thêm câu kiểm đối xứng hoặc ghi rõ là để script dời xử lý.
- Giao diện: `scope_message` đã được đọc ở màn tồn (`stock-scope.ts`, các màn 1 / 2 / 3 / 7); danh sách phiếu kho và màn nhận hàng
  chưa đọc trường mới. Việc của phần giao diện.
