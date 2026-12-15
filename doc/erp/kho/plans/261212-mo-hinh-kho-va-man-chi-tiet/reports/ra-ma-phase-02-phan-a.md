# RÀ MÃ PHASE-02 PHẦN A: CHUYỂN HAI BƯỚC GIỮA HAI KHO VẬT LÝ

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 15/12/2026 |
| Người phụ trách | agent rà độc lập |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Bản này rà commit `0aa993f23` (19 tệp; chính là `backend/app/modules/stock/` cùng migration `stock822_chuyen_hai_buoc.py` và hai bài
`test_chuyen_hai_buoc_cr810.py`, `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py`). Đối chiếu với
[phase-02-chuyen-hai-buoc-va-mau-in.md](../phase-02-chuyen-hai-buoc-va-mau-in.md) bản 0.4 (mục 3, 4, 5.4 đến 5.6, 6, 7.1, 8, 9, 10, 14.4,
19) và luật sổ kho ở `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` mục 6. Phần A2 (chuyển hủy), duyệt, dữ liệu in chưa làm nên không
tính. Số dòng ghi theo cây `erp-v2` ở `8af5f4e3c` (các tệp đã rà không đổi so với `0aa993f23`).

Chỉ đọc mã, không sửa tệp mã nào. Bài thử của người rà để ngoài repo, ở `D:\tmp\rvA_810\` (`test_ra_phan_a_cr810.py` chạy SQLite;
`test_ra_dong_thoi_cr810_mysql.py` chạy MySQL bằng đúng khung DB tạm của bài tác giả, tự xóa DB khi xong).

## 1. Kết luận

**TRẢ VỀ.** Ba lỗi chặn:

- **C1**: hai người bấm *Nhận hàng* cùng lúc qua đường API nhận vượt số gửi khi dòng tồn ở Đang vận chuyển có chuyến khác; cùng gốc
  với đường hủy và đường xác nhận điều chỉnh giá trị. Đã tái hiện trên MySQL.
- **C2**: phiếu điều chỉnh giá trị ở Đang vận chuyển chọn chứng từ gốc là phiếu gửi (ô người lập được chọn) thì tiền điều chỉnh đi
  sang chuyến khác, chặn N-j và luật *người hủy khác người lập* bị lọt.
- **C3**: luật 23 không so khóa dòng tồn của phiếu điều chỉnh giá trị với phía nhận của dòng gửi: tiền ghi vào dòng tồn của chuyến khác
  mà tính cho chuyến được trỏ.

Phần làm đúng (đã kiểm bằng đọc mã và bài thử):

- Tiền chuyến theo mục 5.5: phiếu nhận, phiếu hao hụt ra theo giá trị còn lại của dòng gửi, lần cuối lấy hết; `transfer_amount` ghi sau
  bước gom tiền lẻ nên tổng `amount` hai bên của mỗi phiếu chuyển bằng nhau (kể cả tiền lẻ); phiếu hủy của phiếu gửi, phiếu nhận, phiếu
  hao hụt ra đúng `amount` dòng sổ gốc; chuyến khác cùng dòng tồn giữ nguyên tiền.
- Câu hỏi 1 của tác giả: phần điều chỉnh không vào tồn **không mất**: `_simulate` đặt `expense = total_diff - amount`
  (`posting_service.py:526`), `_write` ghi vào `tab_stock_doc_line.expense_amount` của dòng điều chỉnh (`:701-708`), như phiếu điều chỉnh
  theo ĐMH đang có. Bất biến *tiền vào = tiền ra + tồn + chi phí dòng điều chỉnh* giữ. Không cần dòng sổ chi phí riêng ở đợt này.
- Câu hỏi 2: chuông *chờ xác nhận* lọc bằng `is_doc_in_scope(..., "approve")` sau khi gom vai có grant *của mình*
  (`notify_service.py:115-129`): thủ kho kho đến và thủ kho chưa gán kho không nhận; bài `test_api_thu_kho_kho_di_xac_nhan_kho_den_nhan`
  khẳng định.
- Câu hỏi 3: migration giữ `to_condition` của dòng nháp cũ; hệ quả đi chung với N2 dưới đây.
- Khóa đầu phiếu gửi đúng chỗ (đường nhận, `_transit_money(lock=True)`, `_transit_cancel_block`), thứ tự khóa *phiếu của mình rồi phiếu
  gửi rồi dòng tồn* giống nhau ở ba đường nên không sinh kẹt khóa mới. Lỗi C1 là chuyện **đọc sau khóa vẫn thấy ảnh cũ**, không phải
  thiếu khóa.
- Quyền: thủ kho kho đi nhận bị 403, thủ kho kho đến xác nhận xuất bị 403, quản lý nhận thay, thủ kho kho đến thấy phiếu nhận do quản lý
  lập, thủ kho không thấy tiền, ngoài phạm vi 404 (`_load` đọc trước).
- Migration `stock822`: chỉ ký tự ASCII, chạy hai lần không đổi thêm, bỏ qua phiếu hủy và Kho cảng, nối đúng `gopfv821`, là đầu duy nhất.
- Luật 18, 21, 32, 33, 34, 36, 37 đúng mức như bảng 5.6.

## 2. Bảng lỗi

| Mã | Mức | Tệp:dòng | Lỗi | Tái hiện | Cách sửa |
|---|---|---|---|---|---|
| C1 | C | `controller.py:559`, `:478`, `:511`; `transit_service.py:151-226`; `posting_service.py:155, 176, 874-895`; `rules.py:591` | Ba đường *Nhận hàng*, *Xác nhận*, *Hủy* gọi `db.commit()` rồi đọc `user.id` (đối tượng hết hạn sau commit nên SQLAlchemy phát một câu `SELECT tab_user`). Ở MySQL `REPEATABLE READ` câu đó lập ảnh đọc của giao dịch mới **trước** câu `SELECT ... FOR UPDATE` đầu phiếu gửi. Các câu đếm sau khóa (`followup_docs`, `send_line_states`, `value_adjustment_docs`, luật 23) là câu đọc thường nên đọc ảnh cũ: người thứ hai chờ khóa xong vẫn thấy chuyến chưa nhận. Luật tồn không âm chỉ cứu khi dòng tồn ở Đang vận chuyển chỉ có một chuyến | Bài `test_ra_dong_thoi_cr810_mysql.py`: tồn 10 chai giá 10, chuyến A gửi 4, chuyến B gửi 4 cùng khóa dòng tồn (Đang vận chuyển 8 chai). Hai luồng, mỗi luồng đọc một đối tượng sau commit (như `user.id`), rồi cùng nhận 4 chai của chuyến A. Kết quả: **cả hai lượt được** (`[True, True]`), TM1 có 8 chai 80 đ, Đang vận chuyển 0: chuyến A nhận 8 trên 4 gửi, hàng của chuyến B biến mất. Ca đối chứng không đọc trước khóa: một lượt được, một lượt bị chặn (kết quả ở mục 3). Hủy phiếu gửi đồng thời với nhận, xác nhận điều chỉnh đồng thời với nhận lần cuối cùng gốc. Bài MySQL của tác giả gọi thẳng service bằng số id, không có câu đọc nào trước khóa, và dòng tồn chỉ một chuyến, nên không bắt được | Cách gọn: các câu đếm chạy sau khóa dùng đọc có khóa chia sẻ (`with_for_update(read=True)`) khi `lock=True`, như `_ledger_after`, `_count_diffs` đang làm; hoặc lấy `user_id = user.id` và `may_backdate` **trước** `db.commit()` ở cả ba đường và ghi chú cấm đọc gì trước câu khóa. Cách thứ nhất bền hơn vì không lệ thuộc nơi gọi. Thêm ca hai chuyến cùng dòng tồn và có câu đọc trước khóa vào bài MySQL |
| C2 | C | `doc_service.py:449-456`; `transit_service.py:151-163`, `:196-201`; `posting_service.py:879-881`, `:917-920` | `is_receive_made` chỉ xét `source_type` = 7 và kho đi là kho con Đang vận chuyển, không xét loại phiếu. Người lập phiếu điều chỉnh giá trị ở Đang vận chuyển chọn chứng từ gốc là phiếu gửi (ô `source_type`, `source_id` của biểu mẫu nhận 0 đến 7, và đúng là cách *mỗi phiếu trỏ về chứng từ gốc*) thì: `followup_docs` coi phiếu điều chỉnh là phiếu nhận, `send_line_states` cộng `abs(amount)` vào `value_out` trong khi `adjust_rows` đã cộng vào `value_in`, nên giá trị còn lại của dòng gửi bỏ mất phần điều chỉnh; `_transit_cancel_block` coi nó là phiếu nhận nên bỏ qua chặn N-j; `_cancel_once` miễn luật người hủy khác người lập | Bài `test_r1_...`: tồn 10 chai giá 10, chuyến A 4 chai, chuyến B 4 chai; điều chỉnh +8 đ trỏ dòng gửi A, chứng từ gốc phiếu gửi A. Nhận đủ A: TM1 được **40 đ** (đúng phải 48), Đang vận chuyển còn 4 chai 48 đ; nhận đủ B: 48 đ (đúng 40). Bài `test_r1b_...`: cùng phiếu điều chỉnh, nhận 1 chai của A sau điều chỉnh, rồi **chính người lập** hủy phiếu điều chỉnh: hủy được (phải bị chặn cả vì N-j lẫn luật 21) | `is_receive_made` thêm điều kiện `doc_type` là phiếu chuyển hoặc phiếu xuất; `followup_docs` lọc `doc_type IN (chuyển, xuất)`; `in_transit_send_ids` cũng lọc loại phiếu ở vế `got` cho đồng bộ. Thêm bài: điều chỉnh có chứng từ gốc là phiếu gửi |
| C3 | C | `rules.py:555-572` | Luật 23 với phiếu điều chỉnh giá trị chỉ kiểm có `ref_line_id` và dòng gửi còn hàng; không kiểm kho của phiếu điều chỉnh là đúng `to_warehouse_id` của phiếu gửi, không kiểm thương hiệu, tình trạng, lô, chủ hàng của dòng điều chỉnh bằng phía nhận của dòng gửi (luật 18 chỉ so mã). `value_in` tính cho chuyến được trỏ nhưng tiền vào dòng tồn khác | Bài `test_r2_...`: chuyến A thương hiệu nhận IDA, chuyến B thương hiệu nhận ABA, mỗi chuyến 4 chai 40 đ. Điều chỉnh +8 đ trỏ dòng gửi A nhưng dòng mang thương hiệu ABA: xác nhận được. Nhận đủ A: TM1 **40 đ** (giá trị còn lại 48 bị chặn trên bằng 40 của dòng tồn IDA); nhận đủ B: 48 đ | Luật 23 cho phiếu điều chỉnh giá trị: `ctx.warehouse.id == send.to_warehouse_id`, cùng công ty, và khóa dòng (mã, thương hiệu, tình trạng, lô, chủ hàng) bằng phía nhận của dòng gửi, như đoạn so `same` đang có cho phiếu nhận (`rules.py:599-603`); gom một hàm dùng chung |
| N1 | N | `controller.py:221-226`; `frontend-v2/.../stock-doc-list-params.ts` | Mục 6 bảng đường API: *Thẻ Đã xác nhận không đếm lại phiếu đang vận chuyển*. Máy chủ không làm: lọc `status=2` vẫn trả phiếu gửi đang vận chuyển, trùng với thẻ *Đang vận chuyển*. Câu tự khai số 4 của tác giả chưa đúng | Lập một phiếu gửi, xác nhận; `GET /api/stock/docs?status=2` và `?transit_state=1` cùng có phiếu đó | Khi lọc `status=2` (hoặc `status__in` có 2) mà không gửi `transit_state`, loại `id IN in_transit_send_ids`; hoặc chốt với A1 là thẻ *Đã xác nhận* vẫn gồm phiếu gửi rồi sửa câu ở mục 6 |
| N2 | N | `doc_service.py:402-404` (gọi từ `route_via_transit`, `update_doc`); migration `stock822` bước 2 | Phiếu nháp từng có kho nhận là kho con Lỗi / Chờ kiểm (máy đã ghi `to_condition` theo kho đó), đổi Kho đến sang kho vật lý khác: kho nhận thành Đang vận chuyển, `apply_sub_conditions` giữ `line.to_condition` cũ thay vì tình trạng của dòng. Hàng tốt vào Đang vận chuyển dạng Lỗi, khi nhận `_usable_target` đẩy vào kho con Lỗi của kho đến dù người nhận chọn kho con dùng được. Nháp cũ được migration đổi sang phiếu gửi cũng giữ `to_condition` của kho nhận cũ (câu hỏi 3) | Bài `test_r5_...`: nháp NM1 sang NML (Lỗi) rồi đổi Kho đến sang TM1: dòng `condition` 1, `to_condition` 2; xác nhận, nhận 2 chai chọn TM1: TM1 0, **TML 2 chai** | Kho nhận là kho con Đang vận chuyển thì đặt `to_condition = condition` (tình trạng của dòng, đúng câu ở mục 5.1). Migration bước 2: đặt lại `to_condition = condition` cho dòng của nháp đổi sang phiếu gửi, in số dòng đổi |
| N3 | N | `transit_receive_service.py:101-108` | Phiếu gửi cũ không có kho đến: kho đến lấy theo `to_sub_id`, chỉ chặn Hủy, Giữ hộ, kho ngưng dùng. Không chặn kho con của kho hệ thống (Đang vận chuyển khác, Kho cảng) hay của chính kho đi; chuyến bị đánh dấu nhận đủ trong khi hàng vẫn nằm ở kho hệ thống | Đọc mã; ca chọn đúng kho con Đang vận chuyển của chuyến bị luật chuyển cùng kho chặn tình cờ (`test_r4_...`), ca kho con Đang vận chuyển khác hoặc Kho cảng không có gì chặn | Thêm điều kiện `is_normal_site_sub(to_sub)` (kho vật lý thường) và kho vật lý khác kho đi |
| N4 | N | `rules.py` (không có luật); `route_via_transit` | Phiếu **nhập** (mã 1) lập thẳng vào kho con Đang vận chuyển không bị chặn. Hàng đó không thuộc chuyến nào nhưng nằm chung dòng tồn, bị lần nhận cuối của một chuyến gom mất (`posting_service.py:531-533`), làm lệch tiền chuyến | Đọc mã: luật 23 chỉ xét phiếu đi ra khỏi Đang vận chuyển và phiếu điều chỉnh; mục 5.6 chặn nạp tồn ban đầu nhưng không nói phiếu nhập thường | Chặn phiếu nhập có kho là kho con của kho hệ thống Đang vận chuyển (một câu ở luật 23), ghi thêm vào mục 5.6 |
| G1 | G | `notify_service.py:219-241` | Chuông *hàng đang tới* gửi mọi người có `approve` phạm vi rộng thấy phiếu (mọi quản lý kho), không chỉ thủ kho kho đến; mục 3.2 chỉ nói thủ kho kho đến, mục 3.5 nói quản lý khi thủ kho thuộc công ty khác | Đọc mã | Có thủ kho kho đến nhận được thì chỉ báo họ; không có mới báo người phạm vi rộng |
| G2 | G | `transit_service.py:166-173` | Dòng gửi có `to_condition` Lỗi: phần *Nhận dùng được* vào kho con Lỗi rồi được đếm vào `defect_qty` của khối `transit`, nên màn hiện *nhận lỗi* dù thủ kho gõ ô *dùng được* | Đọc mã | Đếm theo ô người nhận đã gõ (ví dụ đánh dấu theo kho con đích lúc lập), hoặc ghi rõ ở tệp 05 |
| G3 | G | migration `stock822` `plan()` | Không có kho con Đang vận chuyển đang dùng thì nháp một bước giữa hai kho vật lý bị bỏ qua lặng lẽ, không vào nhóm nào khi in; nháp có kho nhận là kho con Hủy / Giữ hộ của kho khác vẫn bị đổi thành phiếu gửi; đường lùi đặt `to_warehouse_id` bằng `dest_warehouse_id` có thể là kho vật lý cấp 1 | Đọc mã | In thêm nhóm *nháp không đổi được (thiếu kho con Đang vận chuyển, kho nhận Hủy / Giữ hộ)*; đường lùi chỉ trả lại khi `dest_warehouse_id` là kho con |

## 3. Kết quả chạy kiểm

| Bài | Kết quả |
|---|---|
| `test/backend/test_chuyen_hai_buoc_cr810.py` (SQLite) | 22 qua |
| `test/backend/test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py` (`CR810_MYSQL=1`, DB tạm) | 3 qua |
| `D:\tmp\rvA_810\test_ra_phan_a_cr810.py` (SQLite) | `r1`, `r1b`, `r2`, `r5` hỏng đúng như C2, C3, N2; `r3` (chuỗi hai chuyến khác giá, nhận lẻ, hao hụt, điều chỉnh, hủy phiếu nhận, nhận lại: sổ khớp tồn, không dòng tồn âm, Đang vận chuyển về 0) qua; `r4` qua (bị chặn tình cờ, xem N3) |
| `D:\tmp\rvA_810\test_ra_dong_thoi_cr810_mysql.py` (MySQL, DB tạm) | Có câu đọc trước khóa (như đường API): **hỏng**, hai lượt cùng được, TM1 8 chai 80 đ, Đang vận chuyển 0 (C1). Không có câu đọc trước khóa (như bài tác giả): qua, lượt sau nhận 400 *Chỉ nhận hàng được ở phiếu gửi ... còn hàng trên đường*, TM1 4 chai 40 đ, Đang vận chuyển 4 chai 40 đ |
| `python backend/scripts/kiem_tai_lieu.py` | 0 lỗi mới (7 trong nền) |

## 4. Việc kế

1. Tác giả sửa C1, C2, C3 (kèm bài thử cho từng lỗi, bài MySQL thêm ca hai chuyến cùng dòng tồn có câu đọc trước khóa), N1 đến N4.
2. Rà lại một lượt chỉ các chỗ sửa; chạy lại hai bài của tác giả và hai bài thử ở `D:\tmp\rvA_810\`.
