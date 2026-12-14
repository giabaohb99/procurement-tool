# Rà mã độc lập: cụm (b) lượt 2, phạm vi *của mình* theo kho được giao và che giá trong nhật ký (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `3841a566b`. Cây chung lúc rà đã ở `b398ef9b5` (sau `45c3bc688` có thêm commit của bao-CR-818); các tệp của
cụm b (scoping, catalog, stock, goods_receipt, change_log_read_policy) không đổi giữa `3841a566b` và `b398ef9b5`, riêng
`test_san_pham_p6_canh_cr816.py` có thêm một sửa của commit sau (dò `before_value` theo cách truy cập), không thuộc commit này.

Đối chiếu: luật đã chốt (D13 / G5), [ra-ma-cum-b-luot-1.md](ra-ma-cum-b-luot-1.md) mục N1–N5, `doc/erp/kho/tai-lieu-ky-thuat/api.md`,
`backend/app/core/scoping.py`, `CLAUDE.md` mục hệ phân quyền hai trục.

## 1. Kết luận

**TRẢ LẠI.** Hai lỗi chặn, sửa đều nhỏ:

- C1: phạm vi *của mình* bỏ sót cột `dest_warehouse_id`, nên thủ kho kho đến không thấy phiếu gửi đang đi đường về kho mình (cả
  danh sách phiếu, cột *Đang về* màn 1 / 2, `transit-docs`, khối đang đi đường ở màn 7).
- C2: hai đường đọc tồn đi vòng qua phiếu tự lập: `POST /api/stock/docs/{id}/count-lines` (lấy tồn sổ cả kho) và
  `POST /api/stock/docs/{id}/preview` (tồn trước, tồn sau từng dòng). Người phạm vi *của mình* lập một phiếu nháp ở kho không được
  giao, bấm *Lấy tồn sổ*, là đọc đủ tồn của kho đó.

Phần còn lại đúng luật: `apply_scope` vẫn là hợp các grant, hai vai own + company thấy cả công ty, dòng gán có công ty không lộ tồn
công ty khác cùng kho vật lý, chưa gán kho thì rỗng và không lùi về công ty, `get_scoped` dùng ở chi tiết phiếu, che giá nhật ký chỉ
thêm dòng khai, N1–N5 đã sửa, bài canh sửa có lý do thật. Ảnh hưởng prod lúc lên: không có ai (mục 4).

## 2. Lỗi chặn

### C1. Phiếu gửi về kho mình (qua Đang vận chuyển) không nằm trong phạm vi *của mình*

- Chỗ: `backend/app/modules/catalog/warehouse_rules.py:247`
  (`columns = [getattr(model, name) for name in ("warehouse_id", "to_warehouse_id") if hasattr(model, name)]`).
- Vì sao sai: phiếu gửi giữa hai kho vật lý theo quy ước ở `stock/transit_service.py` (đầu tệp) có `warehouse_id` = kho con kho đi,
  `to_warehouse_id` = kho con của Đang vận chuyển, `dest_warehouse_id` = kho đến thật. Luật đã chốt là *kho đi hoặc kho đến*; chính
  tệp này (`_doc_uses_warehouse`, dòng 26) cũng coi `dest_warehouse_id` là kho phiếu dùng tới.
- Kịch bản (bài nháp, mục 7): thủ kho gán ở kho vật lý NM, `stock_doc.read` phạm vi *của mình*. Phiếu chuyển do người khác lập từ
  TM1 tới kho trung gian, `dest_warehouse_id` = NM: `GET /api/stock/docs` không có phiếu này. Cùng điều kiện đi qua
  `stock_matrix._transits` (`viewer.scope(StockDoc)` với khóa `stock`), nên cột *Đang về* của màn 2 kho NM, `GET
  /api/stock/transit-docs` và khối đang đi đường của màn 7 cũng trống với thủ kho NM, trong khi thủ kho TM thấy.
- Gợi ý: thêm `"dest_warehouse_id"` vào bộ cột (một dòng), thêm một bài kiểm: phiếu gửi có kho đến là kho mình hiện ở danh sách
  phiếu và ở `transit-docs` / `arriving_qty` của màn 2. Cập nhật câu ở `api.md` (*kho đi hoặc kho đến, kể cả kho đến của phiếu đi
  đường*).

### C2. Đọc tồn kho khác qua phiếu tự lập: `count-lines` và `preview`

- Chỗ: `backend/app/modules/stock/controller.py:294` (`fill_stock_count_lines`, gác `require("stock", "read")` nhưng
  `count_service.get_book_qty` đọc `StockBalance` của cả kho không qua phạm vi `stock`); `controller.py:336`
  (`preview_stock_doc` → `posting_service.preview_stock_doc`, trả `qty_before` / `qty_after` từng dòng, chỉ gác `stock_doc.read`).
- Kịch bản (bài nháp, mục 7): người có `stock.read` + `stock_doc.read/create/write` đều phạm vi *của mình*, gán ở NM. `GET
  /api/stock/lookup?mode=sub` không có TM1 (đúng). Người đó lập phiếu điều chỉnh nháp ở TM1 (được: phiếu mình lập, công ty của
  mình), gọi `count-lines`: 200, phiếu nhận dòng `CHT9001` tồn sổ 7, đúng tồn của TM1. `preview` một phiếu xuất 1 cái ở TM1 trả
  `qty_before = 7`, `qty_after = 6` (chỉ cần `stock_doc.read` + `create`, không cần `stock.read`).
- Vì sao chặn: trước commit này phạm vi *của mình* của `stock` rơi về công ty chính, và phiếu tự lập cũng bị buộc cùng công ty
  (`scope_guard.is_doc_in_scope`), nên hai đường này không lộ gì hơn màn tồn. Nay màn tồn thu về kho được giao mà hai đường này vẫn
  đọc cả công ty: đúng loại *đường vòng* cần chặn. `test_pham_vi_duong_vong.py` không bắt được vì đường này không dùng `db.get`.
- Gợi ý:
  - `count-lines`: kho của phiếu phải nằm trong phạm vi `stock` của người gọi (lọc `get_book_qty` bằng `scope_condition(StockBalance,
    "stock", ...)`, hoặc 404 khi điều kiện phạm vi trên một dòng tồn giả lập ở kho đó không qua). Bài kiểm: thủ kho NM lấy tồn sổ ở
    TM1 bị chặn, ở NM1 được.
  - `preview`: khi kho của phiếu ngoài phạm vi `stock` của người xem thì để trống `qty_before` / `qty_after` (vẫn trả lỗi chặn /
    cảnh báo, nhưng câu *vượt tồn* không kèm số). Hoặc chủ dự án chốt luật khác: người chỉ có phạm vi *của mình* chỉ lập phiếu ở kho
    mình (chặn ở `is_doc_in_scope` cho hành động `create`). Cách sau gọn hơn và bịt luôn mọi đường vòng qua phiếu tự lập, nhưng đổi
    luật *phiếu mình lập ở kho nào cũng được* nên cần chủ dự án quyết.

## 3. Lỗi nhỏ

### N1. Báo cáo KB06 (dưới mức tối thiểu) không lọc mức tồn theo kho

- Chỗ: `backend/app/modules/stock/report_service.py:397` (`StockLevel` đọc thẳng, chỉ phần tồn qua `_scoped`).
- Thủ kho phạm vi *của mình* thấy mọi dòng mức tối thiểu của mọi kho, với *tồn* = 0 (vì tồn kho khác bị lọc) và *đang đặt* theo ĐMH
  toàn hệ: đề xuất đặt sai cho kho không phải của mình. Có từ trước nhưng nay rõ hơn vì phạm vi hẹp lại.
- Gợi ý: lọc `levels` bằng `ctx.stock_cond(StockLevel)` (`keeper_scope_cond` chạy được trên `StockLevel`: có `warehouse_id`, không có
  `company_id`).

### N2. *Của mình* của `stock_doc` nay phủ cả ghi, xóa, xác nhận, hủy; chưa ghi rõ là đã chốt

- Thủ kho có `stock_doc.write` / `delete` / `approve` phạm vi *của mình* nay sửa, xóa, xác nhận được phiếu nháp người khác lập ở kho
  mình (trước chỉ phiếu mình lập). Hợp với câu luật, nhưng plan / api.md chỉ nói về *xem*. Đề nghị ghi một câu vào api.md và cho chủ
  dự án xác nhận.
- Cùng chỗ: `scope_guard.is_doc_in_scope` vẫn buộc *công ty của phiếu là công ty của mình* với người chỉ có *của mình*, nên thủ kho
  gán *mọi công ty* thấy phiếu công ty khác ở kho mình nhưng không sửa / xác nhận được; `is_company_in_scope` (ô *Theo ĐMH*,
  `GET /api/stock/po-lines`) vẫn trả cả công ty, không theo kho. Cần chủ dự án chốt hai chỗ này có giữ không.
- Chuông *chờ xác nhận* (`notify_service`) không tính người có `approve` phạm vi *của mình*, nên thủ kho kho đến không được báo phiếu
  chờ xác nhận ở kho mình. Ghi để biết, không cần sửa nếu người xác nhận luôn là quản lý.

### N3. Hai định nghĩa *kho mình* lệch độ sâu

- `keeper_scope_cond` dừng ở ba tầng kho con (`KEEPER_SCOPE_DEPTH`), `get_keeper_warehouse_ids` (màn nhận hàng) đi hết cây. Trên mô
  hình ba cấp không lệch; kho gom cũ chưa xếp sâu hơn ba tầng thì thủ kho nhận hàng được ở kho mà màn tồn không cho xem. Gợi ý: một
  bài kiểm so hai hàm trên cây mẫu, hoặc ghi giới hạn này vào api.md.

### N4. Câu báo *Chưa được giao kho nào* chỉ xét phạm vi `own`

- `warehouse_rules.keeper_scope_message` coi `assigned`, `proc` là *không phải của mình*, trong khi `_role_scope_cond` cho hai phạm vi
  này rơi về *của mình* (và script đếm tính chung). Người giữ `stock` phạm vi `assigned` chưa gán kho thấy màn rỗng không có câu báo.
  Gợi ý: so với `{"own", "assigned", "proc"}`.
- `GET /api/stock/balances` không trả `scope_message`; giao diện v2 chưa đọc trường này ở màn nào (không thấy `scope_message` trong
  `frontend-v2/src`). Việc của phần giao diện, ghi để không sót.

### N5. Nhật ký và che giá

- Cổng che giá nhật ký theo khóa `stock_value.read`, không theo công ty: đã ghi rõ ở api.md và phase-01, đúng luật *chỉ thêm dòng
  khai*. Chấp nhận.
- `apply_keeper_moves` ghi nhật ký bằng *tài khoản #id* trong khi bản in đã có tên; nên dùng `step["user_name"]` cho người đọc nhật
  ký.

### N6. Bài kiểm còn thiếu

Chưa có bài cho: hai vai (*của mình* + *công ty*) ra hợp; phiếu gửi về kho mình (C1); `count-lines` / `preview` ngoài kho (C2); báo
cáo (`/reports/{code}`, xuất Excel) và `items/{code}` với phạm vi *của mình*; dòng gán có công ty A không lộ phiếu công ty B ở cùng kho
(bài hiện có chỉ kiểm tồn).

## 4. Soi theo yêu cầu

| Điểm | Kết quả |
|---|---|
| Đường đọc tồn đi qua điều kiện mới | Đi qua: `balances` (`apply_scope`), màn 1 / 2 / 3 / `lookup` / `total-matrix` / `expand` (`Viewer.scope` → `scope_condition("stock")` trên `StockBalance`, `StockLedger`, `StockDoc`), màn 7 (`item_detail._ledger_query`), 9 báo cáo KB02–KB14 và bản xuất (`ReportContext._scoped`), đính kèm và bình luận phiếu kho (`attachment_scope`, `comment_registry` qua `stock_doc`). Không qua: `count-lines`, `preview` (C2), mức tối thiểu ở KB06 (N1). `_last_in_by_balance` đọc thẳng nhưng chỉ gắn vào dòng đã lọc; `used_warehouse_ids` chỉ trả cờ có / không |
| Danh sách, chi tiết phiếu | `GET /docs` dùng `apply_scope`, chi tiết, sửa, xóa, xác nhận, hủy dùng `_load` → `get_scoped`. `internal-move` có một `db.get` sau khi đã commit phiếu vừa lập, không phải đường đọc theo id người gõ |
| Hai vai | Bài nháp: *của mình* gán NM (mọi công ty) + *công ty* A: thấy NM1, TM1 (công ty A) và NM2 công ty B (do dòng gán mọi công ty), đúng hợp. *Của mình* chưa gán + *công ty*: thấy cả công ty A, không có câu báo. `_grant_scope_condition` trả `None` ngay khi có grant *tất cả* |
| Dòng gán có `company_id` | Điều kiện `mine.company_id IS NULL OR = model.company_id`. Bài của commit: gán công ty A ở kho con NM1, tồn NM2 công ty B không hiện. Bài nháp: phiếu công ty B ở NM1 không hiện với thủ kho gán công ty A. Phiếu nháp chưa có công ty chỉ hiện với dòng gán mọi công ty |
| Hiệu năng | `EXPLAIN ANALYZE` trên MySQL local (53 phiếu, 58 dòng sổ, 108 kho): tập *kho mình* là bảng dẫn xuất không tương quan, MySQL dựng một lần (`Union all materialize`, `loops=1`) rồi tra theo chỉ mục tự sinh cho từng dòng; không N+1, không truy vấn phụ mỗi dòng ngoài lần tra đó. Phiếu kho dựng hai lần (một cho `warehouse_id`, một cho `to_warehouse_id`; thêm C1 là ba). Vế `OR created_by` làm bảng phiếu quét toàn bảng, như các phạm vi *của mình* khác. Với vài trăm nghìn dòng sổ vẫn là một lần quét kèm tra chỉ mục; chấp nhận được, nên đo lại khi dev có dữ liệu thật |
| Ảnh hưởng prod | `origin/main` (`e88686999`, 2.33.1) chưa có khóa `stock` / `stock_doc` (`git grep` không thấy), nên hôm nay không ai bị ảnh hưởng. Khi bao-CR-810 lên, seed cấp hai khóa này phạm vi *công ty*; chỉ ai bị sửa tay về *của mình* mới thấy ít đi |
| Script `kho_dem_pham_vi_own.py` | Chỉ đọc thật: chỉ `query`, không `add` / `commit`, đóng phiên ở `finally`. In số đếm và id tài khoản, không in tên, thư điện tử, chuỗi kết nối. Chạy trên DB local: *stock: 4 tài khoản có quyền đọc; 0 chỉ có phạm vi của mình*, *stock_doc: 4; 0*. Chỉ đếm người *chỉ có* phạm vi của mình, đúng với luật hợp |
| Thu mua | `goods_receipt` không dùng phạm vi `stock`; đổi duy nhất là `_receivable` (N1 lượt 1): kho con Giữ hộ, Hủy không nhận; kho cũ chưa xếp (`sub_kind` 0) như cũ. Ô lọc bỏ mã kho nhóm của *kho mình*; mã kho trên dòng ĐMH vẫn vào ô lọc từ truy vấn riêng, nên không mất lựa chọn nào đang ra đơn. `skip_delta` gác `stock_doc.approve` qua `is_company_in_scope` (không đổi). Bài nhận hàng xanh |
| Bài canh đã sửa | `test_pham_vi_cap_bac_ma_tran.py`: thêm nhánh mong đợi điều kiện THẬT trên `created_by` / `warehouse_id` / `to_warehouse_id` (bảng không có cột kho thì CHẶN), không nới. `test_san_pham_p6_canh_cr816.py`: thêm hai model vào bảng đối chiếu cột, để bài kiểm cột khai có thật. `test_san_pham_p6_che_nhat_ky_cr816.py`: `REQUIRED_PAIRS` sinh tự động từ bảng khai nên phải thêm `stock_value.read`. Đổi tên biến `before_qty` / `before_value` ở `item_detail.py` thành `prev_*` để khỏi trùng chuỗi dò của bài canh: không đổi hành vi. Cả bốn có lý do thật |
| N1–N5 lượt 1 | N1: `_receivable` + câu 400, bài kiểm có. N2: `ensure_assignable` dùng ở cả hai đường; Kho tổng, kho hệ thống và kho con của chúng 400 với câu riêng. N3: `--apply`, in tên người và kho, báo cắt ghi chú, `record(...)` mỗi bước. N4: HL, HL-L là hai kho con của một kho vật lý. N5: câu prod sửa, thêm bài `role.read` 403 và đường cũ xem / gỡ ở kho con |
| Che giá nhật ký | Chỉ thêm hằng cổng và hai dòng `READ_GATED_COLUMNS`; đủ năm cột tiền của dòng phiếu (`StockDocLine` không có cột tiền nào khác) và `extra_cost`. Bài kiểm có cả `op = 2` và ảnh chụp `op = 1` |

## 5. Đóng vai

**Thủ kho Nhà máy (phạm vi *của mình*, gán NM).** Mở *Tra tồn*: chỉ thấy kho con của NM, đúng. Mở danh sách phiếu: thấy phiếu mình
lập và phiếu ở kho NM, kể cả phiếu chuyển từ kho khác có kho nhận là kho con của NM. Chỗ hụt: hàng Thương mại gửi qua Đang vận chuyển
về NM không hiện ở đâu cả cho tới khi có phiếu nhận (C1). Chỗ thừa: lập thử một phiếu điều chỉnh ở kho Thương mại rồi bấm *Lấy tồn
sổ* là ra đủ tồn kho đó (C2).

**Người mới, chưa gán kho.** Màn tồn rỗng; máy chủ trả *Chưa được giao kho nào* nhưng giao diện chưa hiện câu (N4), người dùng chỉ thấy
bảng trống.

## 6. Điểm đạt

- Một hàm `keeper_scope_cond` dựng cả tập *kho mình* trong một câu SQL, dùng chung cho tồn, sổ, phiếu, báo cáo; cắm vào đúng một chỗ
  ở `_role_scope_cond`, nên mọi đường đã qua `apply_scope` / `scope_condition` / `get_scoped` tự theo.
- Không lùi về công ty khi chưa gán kho, đúng luật; hợp các grant giữ nguyên.
- `keeper_root` bản SQL và bản Python cùng luật (kho con đã xếp tính lên kho vật lý cha).
- `plan_keeper_moves` tính ghi chú gộp và cờ cắt trước, `apply_keeper_moves` chỉ ghi theo kế hoạch: bản in và bản ghi khớp nhau.
- api.md và phase-01 ghi đủ luật mới, cả hạn chế của cổng che giá.

## 7. Kết quả chạy kiểm

| Lệnh | Kết quả |
|---|---|
| `test_pham_vi_duong_vong.py`, `test_pham_vi_cua_minh_theo_kho_cr810.py`, `test_thu_kho_kho_vat_ly_cr810.py`, `test_pham_vi_cap_bac_ma_tran.py` | 752 đạt |
| 19 tệp liên quan: kho (`dinh_kem_binh_luan`, `phieu_nhap`, `ra_soat_tich_hop`, `thong_bao`, `bao_cao`, `kiem_ke_nhe`, `pham_vi_tai_chinh_kho_bao_cao`), nhận hàng (7 tệp `nhan_hang_*_cr810`, `gan_thu_kho_cr810`), bài canh (`p6_canh_cr816`, `p6_che_nhat_ky_cr816`, `khai_du_b07`, `luat_bat_bien`, `trang_tai_lieu_api`) | 274 đạt |
| `scripts/kho_dem_pham_vi_own.py` trên DB local | 4 / 0 cho cả hai khóa; không ghi |
| `EXPLAIN ANALYZE` điều kiện phạm vi trên `tab_stock_doc`, `tab_stock_balance`, `tab_stock_ledger` (DB local, chỉ đọc) | Tập kho dựng một lần mỗi vế, tra chỉ mục; mục 4 |
| Bài nháp của lượt rà (bản sao `test/backend` trong `/tmp` của container, không đưa vào repo) | Hai vai ra hợp; dòng gán công ty A không lộ phiếu công ty B; phiếu gửi có `dest_warehouse_id` là kho mình KHÔNG hiện (C1); `count-lines` ở TM1 trả 200 kèm tồn sổ 7 (C2); `preview` ở TM1 trả `qty_before` 7 (C2); `balances` chỉ kho mình; `total-matrix` chỉ tồn kho mình |
