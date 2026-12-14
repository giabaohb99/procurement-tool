# Rà mã độc lập: cụm (b) lượt 4, thủ kho chỉ thấy và chỉ thao tác ở kho mình (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `924319b28` (Agent 2) so với lượt 3 (`aaf2b15b9`, `ccfda266e`). Các tệp mã của cụm b (`core/scoping.py`,
`core/attachment_scope.py`, `catalog/keeper_service.py`, `catalog/warehouse_rules.py`, `stock/*`, `goods_receipt/receiving_*`) ở HEAD
(`cd97795dd`) giống hệt `924319b28`, nên bài kiểm chạy trên cây hiện tại. Phần gộp Sản phẩm (duoc-CR-821) ngoài phạm vi.

Đối chiếu: [ra-ma-cum-b-luot-3.md](ra-ma-cum-b-luot-3.md), mục *Cụm (b) lượt 4* của `phase-01-chia-viec-va-api.md`,
`doc/erp/kho/tai-lieu-ky-thuat/api.md`, luật chủ dự án / A1 chốt cho lượt 4 (C1, C2, xác nhận phiếu chuyển, đính kèm, *Lần nhận mới*,
lọc kho, hiệu năng, 409, `reverses_doc_id`, nhãn thương hiệu, N14..N18).

## 1. Kết luận

**ĐƯỢC NHẬN.** C1, C2, C3 của lượt 3 đã đóng, các điểm chủ dự án chốt cho lượt 4 đều có mã và bài kiểm. Không còn lỗi chặn. Còn
sáu lỗi nhỏ (mục 3), trong đó N1 (lõi `scoping` vỡ với tài khoản không phải bản ghi ORM) và N2 (câu thiếu tồn có số ở đường nhận
hàng / đồng bộ ĐMH, ngoài năm đường đã chốt) nên làm ở đợt kế; còn lại tùy chủ dự án.

## 2. Lỗi chặn

Không có.

## 3. Lỗi nhỏ

- **N1. Lõi `scoping` ném lỗi khi tài khoản không phải bản ghi ORM.** `backend/app/core/scoping.py:777`:
  `object_session(user)` với đối tượng không ánh xạ (vd `SimpleNamespace(id=...)`, `ErpUser`) ném `UnmappedInstanceError` thay vì lùi
  về câu đệ quy (bài nháp P2: *SIMPLENS RAISES UnmappedInstanceError*). Trước lượt 4 nhánh này chỉ đọc `user.id`. Hiện chưa có nơi
  gọi nào truyền tài khoản giả vào phạm vi `stock` / `stock_doc` (đã dò `assistant`, `agent_hub`, `notify_service`, chuông, tệp
  đính kèm), nên chưa vỡ thật, nhưng là bẫy ở lõi dùng chung. Gợi ý: `state = sqlalchemy.inspect(user, raiseerr=False)`;
  `db = state.session if state is not None else None`. Tài khoản tách phiên (đóng phiên, `expunge`) thì `object_session` trả None và
  lùi về câu đệ quy đúng nghĩa (bài nháp P2 đạt).
- **N2. Câu thiếu tồn có số ở các đường ngoài năm đường đã chốt.** `_hide_stock` chỉ gắn ở `preview` / `confirm` / `cancel` /
  `internal-move` (và `_blocked`). Câu gốc *Không đủ tồn: ...: tồn X, cần Y* vẫn ra nguyên ở:
  `goods_receipt/receiving_service.py:496`, `:591`, `:712` (màn thủ kho: ghi / hủy lần nhận), `stock/po_receipt_sync.py:604`, `:646`
  (`SyncError` hiện ở màn ĐMH khi sửa số nhận), `stock/po_price_sync.py:308`. Người ở màn ĐMH thường không có `stock.read`. Đúng chữ
  luật lượt 4 (năm đường), nhưng cùng loại lộ với C2. Gợi ý: một hàm `mask_issues(db, user, company_id, issues)` tách từ `_hide_stock`,
  gọi ở các đường trên (hoặc ở `SyncError` chỉ dùng `masked_message` khi có). Chủ dự án quyết có mở rộng không.
- **N3. 409 gán thủ kho bỏ qua dòng *mọi công ty*.** `catalog/keeper_service.py:72` so công ty bằng nhau tuyệt đối: dòng trống công
  ty (phủ mọi công ty) ở kho vật lý NM vẫn cho gán thêm NM1 công ty A, và ngược lại (bài nháp P8: cả hai chiều đều ra hai dòng cho
  một người). Đúng chữ *cùng công ty*, nhưng dòng trống đã phủ công ty A nên dòng mới là thừa, đúng thứ 409 muốn chặn. Gợi ý: coi
  trống chồng lên mọi công ty (`company_id IS NULL OR company_id = :c`, và khi gán trống thì mọi dòng ở kho con / kho cha đều chặn).
- **N4. Tên hàm mới không phải động từ.** `stock/scope_guard.py:55` `_approving_warehouse`, `:68` `_own_rule_error`, `:84`
  `scoped_doc`, `:115` `attach_error`, `:132` `warehouse_allowed`; `stock/controller.py:126` `_stock_visibility` (và `doc_scope_error`
  từ lượt 3). Gợi ý: `_get_approving_warehouse_id`, `_check_own_rule`, `load_scoped_doc`, `get_attach_error`, `is_warehouse_allowed`,
  `_make_stock_visibility_check`.
- **N5. Đọc lại *kho mình* nhiều lần mỗi yêu cầu.** Mỗi lần dựng điều kiện (`keeper_scope_cond(db=...)`) chạy một câu CTE đọc dòng
  gán; một lần xác nhận đi qua `scoped_doc` (1 đến 2), `touches_my_warehouses` hoặc `get_keeper_warehouse_ids`, `stock_scope_allows`
  (mỗi kho một lần), `_serialize`. Câu nhỏ (MySQL local: cả câu lọc kèm điều kiện 5 đến 16 ms), không N+1 theo số dòng, nên không chặn. Muốn
  gọn: nhớ kết quả `get_keeper_scopes` theo `(user_id)` trong `db.info` của một phiên.
- **N6. Chữ nhỏ ở câu báo.** `stock/posting_service.py:298`: thương hiệu có id mà danh mục không còn tên thì câu ghi *thương hiệu*
  rồi bỏ trống (trước ghi *dùng chung*); nên lùi về `#id`. Cảnh báo luật 13 (`:372`, *chưa có giá và dòng tồn chưa từng có hàng*) chỉ
  hiện khi tồn ở kho đó bằng 0, nên với kho bị che vẫn dò được *có / không có hàng*; cùng loại với *có / không có lỗi thiếu tồn* đã
  chấp nhận ở lượt 3, chỉ ghi lại.

## 4. Soi theo yêu cầu

| Điểm | Kết quả |
|---|---|
| Lõi `core/scoping.py` (`object_session`) | Chỉ đổi nhánh `scope == "own" and entity in KEEPER_SCOPED_ENTITIES`; entity khác không đi qua. Toàn bộ 19 tệp `test_pham_vi_*.py` (gồm `khai_du_b07`, `cap_bac_ma_tran`, `duong_vong`, `luat_bat_bien`): 1210 đạt, 1 đỏ không liên quan (mục 6). Lỗi ở tài khoản giả: N1 |
| Hai cách (IN và đệ quy) cùng kết quả | SQLite (bài nháp P1): bốn dòng gán (kho con mọi công ty nâng lên kho vật lý, kho vật lý công ty B, kho cũ chưa xếp), so trên `StockBalance`, `StockDoc` (có và không vế người lập), `StockLevel`: trùng. MySQL 8 local (giao dịch, rollback; ba dòng gán tạm): `StockBalance` 16/16, `StockLedger` 20/20, `StockDoc` 12/12 cả hai kiểu, `StockLevel` 278/278, trùng. Bài mới `test_dieu_kien_kho_minh_doc_id_kho_mot_lan_va_du_ba_cot` cũng so hai cách |
| `object_session` None ở đâu, cache 60 giây | `get_current_user` nạp tài khoản trong phiên của yêu cầu, nên đường API đi nhánh IN. None khi phiên đã đóng (việc chạy sau trả lời) hoặc tài khoản bị `expunge`: lùi về câu đệ quy, cùng kết quả (P2). Cache `_PERM_CACHE` chỉ giữ hồ sơ quyền (dict), không giữ tài khoản, không giữ id kho; id kho đọc lại mỗi lần dựng điều kiện, nên gán / gỡ thủ kho có hiệu lực ngay, không cần `perm_cache_clear` (dòng gán không đổi vai trò) |
| `test_pham_vi_cap_bac_ma_tran` đổi kỳ vọng | Lý do thật: hồ sơ mẫu chưa gán kho, nhánh IN không còn vế kho, nên `stock` là `false()` (chặn hẳn, trước là điều kiện trỏ cột kho nhưng không ra dòng) và `stock_doc` chỉ còn `created_by`. Không nới luật (kết quả thấy được giữ nguyên, phần `stock` còn chặt hơn về hình thức). Vế ba cột kho chuyển sang canh ở bài N2 mới |
| C1 hai grant | `scoped_doc` tách grant: grant rộng thấy phiếu thì được; không thì xét grant *của mình* bằng `_own_rule_error`. Bài mới: *của mình* NM + *công ty* A: công ty B ở TM1 403, công ty A ở TM1 201, công ty B ở NM1 201; grant công ty khi không gắn công ty: TM1 403, NM1 201. Bài nháp P4: xác nhận phiếu chuyển công ty B TM1 → NM1 403 (không phải kho giao), NM1 → TM1 200; sửa phiếu người khác lập ở công ty B 403, ở công ty A 200 |
| Mọi đường ghi qua `scoped_doc` | Tạo, ghi nhận nội bộ, sao chép (qua `_ensure_in_scope`), sửa, `count-lines`, xóa, xác nhận, hủy (qua `_load`). Đọc vẫn là `get_scoped` hợp mọi grant. Không còn đường ghi nào bỏ qua |
| Người có `company` / `all` | Không bị chặn nhầm: grant rộng thấy phiếu là trả được ngay. Bài cũ `all` + `own` và các bài kho có grant `company` xanh |
| Phiếu tự sinh | Nhận hàng ĐMH, phiếu hủy hệ thống, `po_receipt_sync`, `po_price_sync` gọi thẳng `doc_service` / `posting_service`, không qua `scope_guard`; 658 bài của 54 tệp kho, nhận hàng, đồng bộ, giá theo ĐMH, sửa giá ĐMH xanh (mục 6) |
| C2 che tồn | Một hàm `_hide_stock` cho `preview`, `confirm` (xong và bị chặn), `cancel`, `internal-move`; `Issue` mang `warehouse_id` + `masked_message` (không ra JSON). Hai câu có số (*Không đủ tồn*, *Ghi lùi làm tồn âm*) đều có câu che. Bài nháp: hủy phiếu nhập ở kho bị che khi hàng đã xuất: `error.message` là câu gợi ý không số, `details.errors[1]` = *Không đủ tồn: mã ..., Kho TM › Nguyên liệu, thương hiệu IDA* (không số) (P5); ghi nhận nội bộ thiếu tồn ở kho bị che: 400, câu không số (P6). 409 của xác nhận (*Đang có người ghi cùng lúc*) và câu luật 7 *Phiếu làm tồn hoặc giá trị tồn âm* không có số. Đường ngoài năm đường: N2 |
| C2 dòng đếm | `_ensure_count_lines_visible` đọc `book_qty IS NOT NULL` từ DB sau flush, 403 + lùi giao dịch ở tạo / sửa nháp / sao chép. Bài nháp P7: phiếu đếm ở NM1 rồi đổi kho sang TM1 (bị che): 403, phiếu giữ NM1. Đọc phiếu: `is_count_line` tính trước, rồi `book_qty`, `qty` null. Giao diện đã đọc null (`hidesBookQty`, `stock-confirm-dialog` không biến null thành 0) |
| Xác nhận phiếu chuyển | Kho nguồn quyết; nguồn là kho con của kho hệ thống thì kho nhận. Bài mới: thủ kho kho nhận 403, kho giao 200. Bài nháp P3: phiếu từ *Hàng đang đi đường* về NM1: thủ kho NM 200, thủ kho TM 404 |
| Đính kèm | `attachment_scope.ensure_in_scope` nhánh ghi của `stock_doc`: grant rộng thấy phiếu thì được, chỉ grant *của mình* thì chỉ phiếu mình lập; xem tệp giữ luật cũ. Bài mới có ca 403, ca phiếu mình lập, ca xem, ca grant `all` |
| *Lần nhận mới* | `warehouse_allowed`: bài mới 403 ở TM1, 200 ở NM1. Bài nháp P9: hai grant (*của mình* NM + *công ty* A), đơn công ty A ở TM1: 200 (grant rộng) |
| Lọc `warehouse_id` gồm kho đến thật | Có, bài mới kiểm phiếu đi đường lọc theo NM1 |
| 409 gán thủ kho | Theo công ty, chặn cả chiều kho con; dòng trống công ty: N3 |
| `reverses_doc_id` | Thẻ kho trả id phiếu gốc ở dòng phiếu hủy, null ở dòng thường; bài vòng 3 thêm khẳng định |
| Nhãn thương hiệu | *Chưa có thương hiệu* ở tồn, báo cáo; *Chưa có thương hiệu (nhập kho là DEGO)* ở nhận hàng; hai hằng ở `receipt_brand.py`, giao diện cùng chữ (`stock-brand.ts`). Không còn chuỗi *Dùng chung* làm nhãn ở backend |
| N14..N18 giá kho | N14 `_find_received_brand` lấy thương hiệu của lần nhập gần nhất đã xác nhận, chưa hủy, cùng kho, cùng lần giao; N15 `_is_inbound_line` gồm dòng điều chỉnh tăng gõ tay, bỏ dòng đếm; N16 câu chưa bật sổ dùng `warehouse_label`; N17 tra DEGO một lần mỗi phiếu (bài đếm số lần gọi = 1); N18 đổi tên `list_site_names`, `find_default_brand_id`. Bốn bài mới xanh |
| Tên, chữ | Docstring, chú thích tiếng Việt; không emoji, không ngoặc kép góc (dò cả bản diff). Tên hàm: N4. `ruff` trên các thư mục đụng tới: 2 lỗi cũ ở `stock_matrix.py`, `warehouse_schema.py` (không thuộc commit này) |
| Bài kiểm mới kiểm thật | Bản sao mã đã đột biến trong container (không đụng `/app`): cho vế người lập qua luật kho, bỏ che câu báo, đổi kho quyết xác nhận phiếu chuyển sang kho nhận, bỏ che dòng đếm khi đọc: 5 / 13 bài của `test_pham_vi_cua_minh_luot4_cr810` đỏ đúng chỗ (hai bài C1, câu thiếu tồn, đọc dòng đếm, phiếu chuyển) |
| Đổi kỳ vọng ở bài cũ | `test_kho_phieu_nhap_xuat`, `test_kho_kiem_ke_nhe`: thêm `stock.read` công ty cho người xác nhận để giữ số; người lập không có `stock.read` thì nhận câu không số. Lý do thật, không nới luật. `test_kho_phieu_nhap` (C3) gán kho cho a1, a2, giữ ý bài |

## 5. Đóng vai

**Thủ kho NM (chỉ *của mình*).** Lập phiếu chuyển TM1 → NM1 rồi xem trước: dòng TM1 không có tồn trước / sau / số đổi, câu thiếu tồn
không số: đạt. Bấm xác nhận: 403 *Phiếu chuyển do thủ kho kho giao hàng xác nhận*: câu rõ, đúng luật chốt. Phiếu từ hàng đi đường
về NM1: tự xác nhận được: đạt.

**Thủ kho NM kiêm kế toán công ty A.** Lập phiếu công ty B ở kho Thương mại: 403. Công ty A ở kho Thương mại: được. Công ty B ở kho
mình: được. Đạt.

**Kế toán toàn quyền phiếu, xem tồn chỉ NM.** Lập phiếu kiểm kê ở TM1: 403 *không lấy tồn sổ được*; đổi phiếu kiểm kê NM1 sang TM1:
403, phiếu giữ nguyên; hủy phiếu nhập TM1 đã bị xuất: câu báo nêu phiếu đã lấy hàng, không số tồn. Đạt.

**Người thu mua sửa số nhận trên ĐMH** (không có `stock.read`; suy từ mã, chưa chạy): đồng bộ sang sổ kho bị chặn vì kho đã xuất thì
câu lỗi `SyncError` vẫn mang câu gốc *tồn X, cần Y* (N2).

## 6. Kết quả chạy kiểm

| Lệnh | Kết quả |
|---|---|
| `test_pham_vi_cua_minh_luot4_cr810`, `test_thuong_hieu_dong_nhap_luot4_cr810`, `test_pham_vi_cua_minh_theo_kho_cr810`, `test_thu_kho_kho_vat_ly_cr810`, `test_gan_thu_kho_cr810`, `test_kho_phieu_nhap`, `test_nhan_hang_theo_kho_cr810` (`-n 3`) | 64 đạt |
| 19 tệp `test_pham_vi_*.py` (`-n 3`) | 1210 đạt, 1 đỏ: `test_pham_vi_bo_may_duyet_xuyen_suot::test_c3_duong_don_du_lieu_dev_chi_song_khi_bat_co_dev_mode` đòi `DEV_MODE` tắt, máy local đang bật trong `.env`; bài thêm ở duoc-CR-821 sau commit rà, không liên quan |
| 54 tệp kho / nhận hàng / đồng bộ ĐMH / giá theo ĐMH / sửa giá ĐMH (`test_kho_*`, `test_nhan_hang_*`, `test_dong_bo_*_cr810`, `test_gia_kho_theo_dmh*`, `test_sua_gia_*`, `test_ghi_nhan_noi_bo_cr810`, `test_noi_goi_dong_bo_so_kho_cr810`, `test_tro_ly_ghi_lan_nhan_kho_bat_so_cr810`, `test_lich_su_mua_tu_luc_nhan_hang_cr790`, `test_lui_trang_thai_khi_go_nhan_hang_cr803`, `test_assistant_ghi_lan_nhan_hang_cr740`, `test_trang_tai_lieu_api`, `test_san_pham_p6_*`, ...), bỏ hai tệp `test_thoi_luong_xem_*_cr818` | 658 đạt |
| Bài nháp của lượt rà (bản sao `test/backend` trong `/tmp` của container, không đưa vào repo), 11 ca | P1 IN = đệ quy trên bốn bảng; P2 tài khoản tách phiên lùi đệ quy đúng, `SimpleNamespace` ném lỗi (N1); P3 phiếu từ hàng đi đường: kho nhận xác nhận 200; P4 hai grant xác nhận / sửa đúng luật; P5 hủy phiếu nhập kho bị che: câu không số; P6 ghi nhận nội bộ kho bị che: câu không số; P7 đổi kho phiếu đếm sang kho bị che: 403; P8 409 với dòng trống công ty: cho gán (N3); P9 *Lần nhận mới* hai grant: 200; P10 chuông chờ xác nhận chỉ đi vai trò phạm vi phòng / công ty / tất cả (thủ kho *của mình* không nhận, như trước) |
| Script MySQL local (giao dịch, rollback) | IN và đệ quy trùng kết quả trên năm phép so (mục 4) |
| Đột biến mã (bản sao trong container) | 5 / 13 bài mới đỏ đúng chỗ (mục 4) |
