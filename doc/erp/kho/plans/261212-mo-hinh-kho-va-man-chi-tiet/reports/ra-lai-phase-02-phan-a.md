# RÀ LẠI BẢN VÁ PHẦN A (bao-CR-810 phase-02, chuyển hai bước), commit 7c6d1176a

| | |
|---|---|
| Ngày | 15/12/2026 |
| Phạm vi | Chỉ các chỗ commit `7c6d1176a` sửa, đối chiếu báo cáo `reports/ra-ma-phase-02-phan-a.md` và thiết kế phase-02 mục 6, 8, 9, luật 18, 21, 23, 32-37 |
| Cây chạy bài | Cây local `0400d7832` (đã chứa `7c6d1176a` và hai commit sau: A2 chuyển hủy, dữ liệu in). Số dòng dưới đây theo cây này |
| Bài dò | `D:\tmp\rvA2_810\` (chép vào `api:/tmp/rvA2/`): `test_ra_phan_a_cr810.py` (bài cũ của lượt 1), `test_ra_dong_thoi_cr810_mysql.py` (bài cũ, MySQL), `test_ra2_khoa_cho_cr810_mysql.py` (mới, MySQL). Nhật ký: `p1.log`, `p1_doichung.log` |

Mọi bài MySQL chạy trên DB tạm `kho_cr810_<số>` do khung của bài tác giả dựng rồi xóa; không ghi DB dùng chung. Không sửa mã repo.

## 1. Bảng các mục cũ

| Mã | Kết luận | Tệp:dòng | Ghi chú |
|---|---|---|---|
| C1 | Đã vá đúng gốc về **số liệu**; sinh lỗi mới K1 (mục 2) | `transit_service.py:59-62` (`_locked`), `:163-176`, `:196-245`, `:249-261`; `transit_receive_service.py:98`, `:173`; `posting_service.py:155`, `:176`, `:870-895`; `rules.py:607`, `:628` (truyền `ctx.lock`); `controller.py:500`, `:539`, `:609` | Hai lớp: lấy `user.id`, `may_backdate` trước `db.commit()` ở ba đường, và mọi câu đếm của chuyến sau khóa đầu phiếu gửi đọc `LOCK IN SHARE MODE` (đọc bản mới nhất đã commit, không lệ thuộc ảnh REPEATABLE READ). Rà thứ tự đọc: đường xác nhận (`_post_once`) và đường hủy (`_cancel_once`) vẫn có câu đọc thường trước khóa đầu phiếu gửi (`db.get(Warehouse)` trong `_transit_money`, `is_receive_made`), nên ảnh đọc vẫn lập trước khóa, nhưng mọi số đếm dùng để chặn hay chia tiền đều đã qua `_locked`, các câu đọc thường còn lại chỉ đọc dữ liệu không đổi (kho, dòng gốc, id dòng sổ của chính phiếu). Không còn đường nào đếm chuyến bằng ảnh cũ. Bài cũ `test_ra_dong_thoi_cr810_mysql.py` (đọc trước khóa và không đọc): cả hai **qua**; bài tác giả 6 ca MySQL qua (7 phút 48 giây) |
| C2 | Đã vá đúng | `doc_service.py:469-481`; `transit_service.py:56`, `:163-176`, `:97-101` (`open_transits`), `:289-293` (`in_transit_send_ids`), `:311-314`, `:335`, `:360` (`transit_block`) | Phiếu nhận, hao hụt chỉ là mã 3 hoặc 2; phiếu điều chỉnh trỏ phiếu gửi đi lối N-j và luật 21. Bài cũ `r1`, `r1b` qua |
| C3 | Đã vá đúng | `rules.py:592-603`; `transit_service.py:179-184` (`matches_receiving_side`) | So kho Đang vận chuyển của phiếu gửi, công ty, khóa dòng tồn phía nhận. Bài cũ `r2` qua (bị chặn). Màn v2 chưa có ô chọn `ref_line_id` nên phiếu điều chỉnh giá trị ở Đang vận chuyển chỉ lập qua API / trợ lý; chặn này là lưới dữ liệu đúng chỗ |
| N1 | Đã vá đúng | `controller.py:230-232` | Chỉ khi `status=2` đơn (thẻ *Đã xác nhận* của v2 gửi đúng `status: 2`); mặc định `status__in=1,2` vẫn gồm phiếu gửi, đúng mục 6 |
| N2 | Đã vá đúng | `doc_service.py:401-407`; `migrations/versions/stock823_tinh_trang_nhan_phieu_gui.py` | `apply_sub_conditions` chạy sau `route_via_transit` ở cả `create_doc` (`:322-324`) và `update_doc` (`:368-370`). Migration: một đầu duy nhất (`alembic heads` ra `stock823 (head)`), nối `stock822`; chỉ phiếu chuyển NHÁP, không phiếu hủy, kho nhận là kho con của kho loại 4; hằng số khớp `stock_codes.py`; cột `condition` (từ khóa MySQL) luôn có tiền tố bảng nên hợp lệ; lần hai `plan()` rỗng; đường lùi không làm gì (chấp nhận được). Bài cũ `r5` qua |
| N3 | Đã vá đúng | `transit_receive_service.py:109-114` | Phiếu gửi cũ không có kho đến: kho con nhận phải thuộc kho vật lý thường, khác kho đi |
| N4 | Đã vá đúng | `rules.py:576-578` | Phiếu nhập vào kho con Đang vận chuyển bị chặn; phiếu điều chỉnh số lượng đã bị chặn từ trước, phiếu chuyển vào đó là phiếu gửi, nên không còn lối nào đưa hàng vào Đang vận chuyển ngoài phiếu gửi |

## 2. Phát hiện mới

| Mã | Mức | Tệp:dòng | Lỗi | Tái hiện | Cách sửa |
|---|---|---|---|---|---|
| K1 | C | `transit_service.py:59-62` và các nơi gọi `_locked(..., lock=True)`; `transit_receive_service.py:183-191`; `posting_service.py` `post_stock_doc`, `cancel_stock_doc` | Khóa chia sẻ mới thêm ở bản vá C1 là khóa **kèm khoảng trống** trên chỉ mục `ix_tab_stock_doc_source (source_type, source_id)` và chỉ mục `ref_line_id`. Hai chuyến mới nhất chưa có phiếu nhận cùng khóa một khoảng trống (sau phần tử `source_type = 7` cuối cùng), rồi cả hai chèn phiếu nhận vào đó: MySQL báo kẹt khóa 1213. `receive()` chỉ bắt `ConcurrentWrite`, hai hàm xác nhận / hủy chỉ bắt `_Retry`, nên lỗi bay lên thành **500**, không phải 409 và không tự thử lại như mục 6 bước 5. Đây là ca thường gặp: hai thủ kho ở hai kho nhận hai chuyến khác nhau cùng lúc. Dữ liệu không hỏng (cả giao dịch lùi), người bấm thấy lỗi hệ thống và phải bấm lại | `test_ra2_khoa_cho_cr810_mysql.py::test_p1_hai_chuyen_khac_nhau_nhan_cung_luc`: mỗi vòng lập hai phiếu gửi A, B (cùng NM1 sang TM1), hai luồng cùng nhận đủ A và B. Kết quả **6/6 vòng** một lượt hỏng `OperationalError 1213` tại `INSERT INTO tab_stock_doc` (`p1.log`). Bài đối chứng `test_p1_doi_chung_khong_khoa_chia_se` (thay `_locked` bằng đọc thường như trước bản vá): **6/6 vòng** cả hai lượt được (`p1_doichung.log`), nên kẹt khóa do bản vá sinh ra | Một trong hai, nên làm cả hai: (a) bắt lỗi khóa MySQL (`po_receipt_sync.is_lock_error`, 1213 / 1205) ở `receive()`, `post_stock_doc`, `cancel_stock_doc`, lùi giao dịch rồi chạy lại cả lượt, hết lượt thì 409 *Đang có người nhận hoặc ghi cùng lúc, bấm lại*; (b) bỏ khóa chia sẻ, thay bằng đặt mức cô lập `READ COMMITTED` cho giao dịch của ba đường (đầu giao dịch, trước câu nào khác), để câu đọc thường sau khóa đầu phiếu gửi thấy bản mới nhất mà không khóa khoảng trống. Thêm ca hai chuyến khác nhau vào bài MySQL |
| K2 | H | `posting_service.py:902-925` (hủy giành phiếu nhận trước, khóa phiếu gửi sau) và `transit_service.py:163-176` (nhận khóa phiếu gửi trước, khóa chia sẻ phiếu nhận sau) | Ngược thứ tự khóa: hủy phiếu nhận R1 cùng lúc với nhận tiếp phần còn lại của cùng chuyến kẹt khóa; một bên ra 500 | `test_p2_huy_phieu_nhan_va_nhan_phan_con_lai_cung_luc`: **6/6 vòng** đường hủy hỏng 1213 tại câu khóa đầu phiếu gửi, lượt nhận được | Cách sửa của K1 phủ luôn (thử lại hoặc bỏ khóa chia sẻ) |
| K3 | H | `transit_service.py:238-245` (`adjust_rows` khóa chia sẻ cả dòng và đầu phiếu điều chỉnh NHÁP quét qua chỉ mục) và `posting_service.py` `_post_once` (giành đầu phiếu rồi khóa dòng của chính phiếu) | Xác nhận phiếu điều chỉnh giá trị ở Đang vận chuyển cùng lúc với nhận hàng của chuyến đó kẹt khóa; phiếu điều chỉnh ra 500. Bài MySQL ca 3 của tác giả **đã gặp** lỗi này (nhật ký InnoDB: phiếu điều chỉnh bị lùi lúc khóa dòng của nó) nhưng vẫn qua vì bài chấp nhận phiếu điều chỉnh không được | `test_p3_xac_nhan_dieu_chinh_gia_tri_va_nhan_cung_luc_nhieu_lan`: **6/6 vòng** xác nhận điều chỉnh hỏng 1213 | Như K1. Sửa bài tác giả ca 3: kết quả của phiếu điều chỉnh phải là được hoặc bị chặn bằng câu luật 23, không được là ngoại lệ |
| K4 | H | `warehouse_tree.py:204-212` | Bậc *kho con Dùng được đang có tồn của mã* tự củng cố lựa chọn sai: mã chưa gắn phân loại từng bị nhận nhầm vào kho con Nguyên liệu thì lần sau vẫn được gợi ý Nguyên liệu. Ca thường gặp (mã có `item_group_id` và kho vật lý có gắn phân loại, hoặc kho vật lý chỉ một kho con Dùng được) không đổi kết quả so với trước | Đọc mã | Chấp nhận được; có thể ghi một câu ở tệp 05 rằng gợi ý theo tồn là bậc cuối, sửa gốc là gắn phân loại cho mã |
| K5 | H | `frontend-v2/src/modules/inventory/utils/transit-receive.ts:139-155` | `followups.to_warehouse_id` máy chủ đã trả đúng (kho nhận cấp phiếu, phiếu hao hụt là null) nhưng giao diện vẫn dò kho con lần trước theo tên; commit không đụng giao diện | Đọc mã | Giao diện đổi sang so `to_warehouse_id` (việc của chủ màn) |
| K6 | H | `transit_service.py:59-62` | `_locked` gắn `populate_existing()`: phiên dùng `autoflush=False`, nên nếu sau này có nơi gọi đếm chuyến khi còn thay đổi chưa đẩy trên phiếu nhận / dòng nhận thì thay đổi đó bị ghi đè lặng lẽ. Hiện mọi nơi gọi đều đã `flush` trước (đã soát `receive_once`, `_post_once`, `_transit_cancel_block`) | Đọc mã | Ghi chú ở docstring `_locked`: chỉ gọi sau `flush` |

## 3. Câu hỏi 2: bản vá có làm hỏng chỗ khác không

- Luồng nhận thường (phiếu nhập theo ĐMH, nhập khác): không đụng; `default_receiving_sub` gọi không kèm `product` ở nơi khác (chỉ hai nơi gọi, đều thuộc chuyển hai bước / Kho cảng) nên giữ hành vi cũ. Luật 23 chặn phiếu nhập chỉ khi kho là kho con Đang vận chuyển.
- Hủy phiếu gửi, phiếu nhận, phiếu hao hụt, phiếu điều chỉnh: đúng luật mục 9 trên SQLite; trên MySQL đúng số liệu nhưng có K2, K3 khi đụng cùng lúc.
- Phiếu chuyển một bước cùng kho vật lý: `into_transit` sai với kho nhận thường nên nhánh cũ giữ nguyên; `is_receive_made` không đổi với phiếu này.
- Danh sách `status=2`: đúng (N1). Số đếm thẻ *Đang vận chuyển* không đổi.
- Migration `stock823`: xem N2; một đầu, chạy lại an toàn, chỉ sửa nháp.

## 4. Câu hỏi 3: default_sub_id và followups.to_warehouse_id

- `default_receiving_sub`: thứ tự tra là phân loại theo `item_group_id`, rồi phân loại tra theo chữ `item_group` (tên phân loại là duy nhất nên `scalar()` không ném lỗi nhiều dòng), rồi kho con Dùng được đang có tồn, cuối cùng kho con Dùng được đầu tiên. Kho con người lập chọn làm Kho đến vẫn được ưu tiên trước (`transit_service.py:329-335`; giao diện ưu tiên thêm kho con lần nhận trước). Ca thường gặp không bị chọn sai; ca hiếm ghi ở K4.
- `followups.to_warehouse_id`: đúng, lấy từ đầu phiếu nhận, cùng bộ lọc mã 3 / 2 với danh sách; phiếu hao hụt trả null. Chưa được giao diện dùng (K5).

## 5. Kết quả chạy bài

| Bài | Kết quả |
|---|---|
| `test_ra_lai_phan_a_cr810.py` (SQLite) | 16 qua |
| `test_chuyen_hai_buoc_cr810.py` | 22 qua |
| `test_chuyen_huy_cr810.py`, `test_kho_ba_cap_cr810.py`, `test_kho_phieu_nhap_xuat.py`, `test_kho_sao_chep.py`, `test_kho_cua_thu_kho_cr810.py` | 7, 25, 29, 4, 7 qua |
| Bài cũ của lượt 1 `test_ra_phan_a_cr810.py` (r1 đến r5) | 6 qua |
| `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` (MySQL, DB tạm) | 6 qua; ca 3 có kẹt khóa bị che (K3) |
| Bài cũ của lượt 1 `test_ra_dong_thoi_cr810_mysql.py` (MySQL, đọc trước khóa và không) | 2 qua: C1 đã hết nhận vượt |
| `test_ra2_khoa_cho_cr810_mysql.py` (MySQL) | P1 hỏng 6/6 (K1), P2 hỏng 6/6 (K2), P3 hỏng 6/6 (K3); đối chứng P1 không khóa chia sẻ: qua 6/6 |

TRẢ VỀ

## Quyết định của điều phối (15/12)

- K1, K2, K3 sửa chung một cách: đường nhận, hủy phiếu nhận, xác nhận phiếu (kể cả điều chỉnh giá trị) bắt lỗi kẹt khóa MySQL 1213 / 1205, lùi giao dịch và chạy lại cả lượt tối đa ba lần, quá ba lần trả 409 *Đang có người ghi cùng lúc, bấm lại* (cùng mẫu với ghi nhận nội bộ). Bài MySQL phải có ca hai chuyến khác nhau nhận cùng lúc đều thành công.
- K5 giao giao diện: hộp nhận hàng dùng `followups.to_warehouse_id` thay cho dò theo tên.
- K4, K6 ghi là giới hạn đã biết, không sửa đợt này.

## Lượt 3: rà bản vá K1 đến K3 (commit 7c261da07)

Cách vá: `post_stock_doc`, `cancel_stock_doc` (`posting_service.py`) và `transit_receive_service.receive` bắt `OperationalError` 1213 / 1205
(`is_lock_conflict`), lùi giao dịch, chạy lại cả lượt tối đa ba lần, quá thì 409. `post_stock_doc(retry=False)` đổi lỗi khóa thành
`ConcurrentWrite` cho nơi gọi lập lại. Khóa chia sẻ `_locked` giữ nguyên, K4, K6 ghi giới hạn ở docstring.

### Bài dò chạy lại (MySQL, DB tạm, cây `5cab83a9a`)

| Bài | Lượt 2 | Lượt 3 |
|---|---|---|
| P1 hai chuyến khác nhau nhận cùng lúc | hỏng 6/6 (1213 ở INSERT) | qua 6/6, cả hai lượt được (`l3_probe.log`) |
| P2 hủy phiếu nhận cùng lúc nhận tiếp | hỏng 6/6 | qua 6/6, cả hai được (kết cục tuần tự) |
| P3 xác nhận điều chỉnh giá trị cùng lúc nhận | hỏng 6/6 | qua 6/6, cả hai được |
| `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` của tác giả (có thêm ca K1, K2; ca 3 không còn chấp nhận lỗi khóa) | 6 qua (che K3) | 8 qua (10 phút; gồm ca K1 ba vòng, ca K2, ca 3 không còn lỗi khóa) (`l3_author.log`) |

### Soi diff

| Câu hỏi | Kết luận |
|---|---|
| Lùi giao dịch giữa chừng có xóa việc nơi gọi làm trước trong cùng giao dịch không | Không có ca mới hỏng. Lỗi 1213 thì InnoDB đã lùi CẢ giao dịch trước khi mã bắt được, nên việc của nơi gọi vốn đã mất từ trước bản vá; `db.rollback()` chỉ dọn phiên. Soát từng nơi gọi: (1) `confirm_stock_doc`, `cancel_stock_doc` ở controller, `receiving_service.py:504-530`, `:605-606` đều commit phiếu nháp / kiểm quyền trước rồi mới gọi, nên chạy lại trên phiếu đã có thật; (2) nơi lập phiếu rồi xác nhận trong cùng giao dịch đều gọi `retry=False` và đã bắt `ConcurrentWrite` để lập lại từ đầu: ghi nhận nội bộ `controller.py:345-363`, `po_price_sync.py:392` (vòng `:455-462`), nhận hàng `transit_receive_service.py:168` (vòng `receive`); (3) `po_receipt_sync.py:600-610` gọi `retry=True` sau khi khóa dòng `PoReceiptDelta` trong cùng giao dịch: chạy lại thì mất khóa dòng đó, nhưng phiếu nháp đã commit và câu giành phiếu xếp hàng hai bên, cùng hành vi với nhánh `_Retry` có từ trước |
| Tác dụng phụ chạy hai lần khi lặp | Không. Chuông, nhật ký thao tác, đồng bộ ĐMH sau commit đều ở controller / nơi gọi, chạy một lần sau khi lượt cuối được. `record(..., commit=False)` trong `po_receipt_sync.py:395` và `apply_doc_to_po` nằm trong giao dịch nên lùi theo. Nhật ký thay đổi (`change_tracker.flush_changes`) chỉ ghi mục đã commit. Số phiếu = tiền tố + id (`doc_service.py:67-73`), lượt bị lùi chỉ để hở id, không trùng số |
| 1205 có xử lý đúng không | Đúng về dữ liệu: máy local `innodb_rollback_on_timeout = 0` nên 1205 chỉ lùi một câu, mã gọi `db.rollback()` lùi cả giao dịch rồi chạy lại từ đầu, không ghi nửa chừng. Giới hạn: mỗi lần 1205 là chờ `innodb_lock_wait_timeout` 50 giây, ba lượt có thể quá 150 giây, vượt thời gian chờ của proxy (Cloudflare khoảng 100 giây), người bấm thấy lỗi cổng thay vì 409 (L3-H1) |

### Phát hiện lượt 3

| Mã | Mức | Tệp:dòng | Lỗi | Cách sửa |
|---|---|---|---|---|
| L3-H1 | H | `posting_service.py:821-831`, `:984-993`; `transit_receive_service.py:189-197` | 1205 được thử lại đủ ba lượt, mỗi lượt có thể chờ 50 giây: tổng thời gian vượt thời gian chờ của proxy | 1205 chỉ thử lại một lần hoặc trả 409 ngay; hoặc đặt `innodb_lock_wait_timeout` ngắn cho phiên của ba đường |
| L3-H2 | H | `controller.py:347` (`create_doc` ngoài khối bắt `ConcurrentWrite`), `po_price_sync.py:385-390` | Lỗi khóa nổ ngay ở câu chèn phiếu (trước khi tới `post_stock_doc`) ở đường ghi nhận nội bộ / cập nhật giá theo ĐMH vẫn ra 500 (`po_price_sync` thì nuốt vào nhật ký). Đường nhận hàng đã phủ vì `receive` bắt cả lượt | Bọc cả `create_doc` + `post_stock_doc` trong cùng khối bắt `is_lock_conflict` ở hai nơi này |

Lượt 3: NHẬN

### Quyết định của điều phối sau lượt 3

- Lượt 3 NHẬN: K1..K3 vá đúng ở 7c261da07. K5 đã sửa ở giao diện (94067854a).
- L3-H1 (1205 chờ ba lượt có thể vượt thời gian chờ của proxy) và L3-H2 (kẹt khóa ở câu chèn phiếu trước khi xác nhận, ở ghi nhận nội bộ và cập nhật giá theo ĐMH): ca hiếm, giao tác giả sửa nhỏ kèm commit phần duyệt (1205 trả 409 ngay; bọc chung lập phiếu và xác nhận). Chưa sửa thì ghi giới hạn đã biết.
