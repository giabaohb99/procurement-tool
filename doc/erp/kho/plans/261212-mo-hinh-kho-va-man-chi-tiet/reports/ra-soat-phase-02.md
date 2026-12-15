# RÀ SOÁT ĐỘC LẬP PHASE-02: CHUYỂN HAI BƯỚC, MẪU IN, CHUYỂN HỦY NHANH

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 15/12/2026 | agent rà độc lập | Hiệu lực (bản rà thiết kế, chưa có mã) | bao-CR-810 |

Tệp được rà: [phase-02-chuyen-hai-buoc-va-mau-in.md](../phase-02-chuyen-hai-buoc-va-mau-in.md) bản 0.1 và
[mockup-mau-in-phieu-kho.html](../mockup-mau-in-phieu-kho.html). Đối chiếu với mã nhánh `erp-v2` ở cây làm việc (HEAD `6ff3e19c8`, sau commit
`1b764f090` mà thiết kế ghi), thiết kế nền 00, 01, 04, 05, [plan.md](../plan.md), luật `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md`.
Không sửa mã, không sửa thiết kế, không chạy gì trên DB.

**Kết luận: NHẬN KÈM SỬA.** Hướng thiết kế đúng yêu cầu của chủ dự án (hai bước, ba cách xử lý thiếu, bộ hai tờ năm ô ký, chuyển hủy
nhanh, khóa ra khỏi Hủy, quyền riêng không viết tên vai trò). Có **4 mục C** phải sửa trong tệp phase-02 trước khi giao phần A (máy chủ):
hai mục sai tiền khi hủy phiếu và khi nhận đồng thời, một mục phiếu hủy bị coi là phiếu gửi, một mục Kho cảng không ai xác nhận được.
Các mục N sửa cùng lượt; mục G tùy người viết.

## Mục lục

1. [Mức C: chặn](#1-mức-c-chặn)
2. [Mức N: nên sửa](#2-mức-n-nên-sửa)
3. [Lối ra khỏi kho con Lỗi bằng ghi nhận nội bộ (quyết định A1, 15/12)](#3-lối-ra-khỏi-kho-con-lỗi-bằng-ghi-nhận-nội-bộ-quyết-định-a1-1512)
4. [Mức G: gợi ý](#4-mức-g-gợi-ý)
5. [Đối chiếu khẳng định về mã (mục 17 của thiết kế và các mục khác)](#5-đối-chiếu-khẳng-định-về-mã-mục-17-của-thiết-kế-và-các-mục-khác)
6. [Lối ghi đã xét](#6-lối-ghi-đã-xét)
7. [Góc người dùng](#7-góc-người-dùng)
8. [Điểm tự quyết và câu hỏi chủ dự án](#8-điểm-tự-quyết-và-câu-hỏi-chủ-dự-án)
9. [Nối phiếu kho với luồng duyệt dùng chung và ba chế độ in (bổ sung 15/12)](#9-nối-phiếu-kho-với-luồng-duyệt-dùng-chung-và-ba-chế-độ-in-bổ-sung-1512)

## 1. Mức C: chặn

### C1. Hủy phiếu gửi, hủy phiếu nhận không trả đúng số tiền như thiết kế khẳng định

- **Chỗ trong thiết kế:** mục 9 (*Phiếu hủy chuyển hàng từ Đang vận chuyển về kho đi, đúng số tiền đã trừ (luật phiếu hủy đã có)*; *Phiếu
  hủy trả hàng về Đang vận chuyển với đúng số tiền*), mục 3.3 *Tiền đi theo chuyến*, mục 5.5.
- **Chỗ trong mã:** `backend/app/modules/stock/posting_service.py:141-147` (phiếu hủy chỉ đặt `fixed_amount` cho dòng sổ có số lượng
  dương; dòng ra để `None`), `:347-357` (dòng ra lấy `_out_amount`, tức bình quân của dòng tồn đang có), `:367-370` (bên nhận của phiếu hủy
  phiếu chuyển nhận đúng số vừa trừ ra theo bình quân).
- **Lý do:** luật phiếu hủy đang chạy cho phiếu chuyển **không** trả lại số tiền gốc; nó lấy bình quân của dòng tồn ở đầu bị trừ, chỉ giữ cho
  kho tổng không đổi. Khi dòng tồn ở Đang vận chuyển (hoặc ở kho con nhận) có hàng của chuyến khác cùng mã, thương hiệu, tình trạng, lô,
  tiền chuyển sang chuyến khác, đúng điều mục 3.3 muốn tránh.
- **Ví dụ số (hủy phiếu gửi):** Đang vận chuyển có PC20135 500 vỏ chai 1.050.000 đ và PC20140 1.000 vỏ chai 2.000.000 đ (1.500 cái,
  3.050.000 đ). Hủy PC20140: dòng ra ở Đang vận chuyển lấy 1.000 × 3.050.000 / 1.500 = 2.033.333 đ; *DEGOCT › Bao bì* nhận lại 2.033.333 đ
  thay vì 2.000.000 đ. Đang vận chuyển còn 500 cái 1.016.667 đ; lần nhận PC20135 theo tỷ lệ phiếu gửi đòi 1.050.000 đ, bị chặn trên còn
  1.016.667 đ. AGRI thiếu 33.333 đ, DEGOCT thừa 33.333 đ.
- **Ví dụ số (hủy phiếu nhận):** *AGRI › Hàng DEGO* đã có 1.000 vỏ chai IDA giá 2.500 đ (2.500.000 đ). Nhận PC20151 980 cái 1.960.000 đ:
  1.980 cái, 4.460.000 đ. Hủy PC20151: dòng ra lấy 980 × 4.460.000 / 1.980 = 2.207.475 đ trả về Đang vận chuyển. AGRI còn 1.000 cái
  2.252.525 đ (bình quân 2.252,53 thay vì 2.500); dòng gửi PC20140 *còn phải nhận* 980 cái nhưng ở Đang vận chuyển mang 2.207.475 đ.
- **Cách sửa gợi ý:** ghi rõ trong mục 5.5 và 9: phiếu hủy của phiếu gửi, phiếu nhận, phiếu hao hụt đặt `fixed_amount` cho **dòng ra** bằng
  đúng `amount` của dòng sổ gốc (chặn trên bằng giá trị đang có, như dòng ra của phiếu nhận), bên nhận nhận đúng số đó. Kho tổng vẫn không
  đổi. Thêm vào tiêu chí xong của phần A một bài: hai chuyến cùng dòng tồn khác giá, hủy phiếu gửi và hủy phiếu nhận, mỗi chuyến giữ đúng tiền.
  Nếu A1 muốn giữ bình quân cho phiếu hủy thì phải bỏ câu *đúng số tiền* và nói rõ tiền lệch sang chuyến khác.

### C2. Phiếu hủy của phiếu gửi bị coi là phiếu gửi đang vận chuyển

- **Chỗ trong thiết kế:** mục 4 (điều kiện *Đang vận chuyển*: `status` = 2, còn dòng có số còn phải nhận), mục 5.3 bước 1 (điền `transfer_kind`
  theo kho đi / kho nhận), mục 5.6 luật 23 (*chứng từ gốc là một phiếu gửi đã xác nhận, chưa hủy*), mục 6 `can_receive`, lọc `transit_state`.
- **Chỗ trong mã:** `posting_service.py:686-689` (`_COPY_DOC_FIELDS` chép `transfer_kind`, `warehouse_id`, `to_warehouse_id`,
  `dest_warehouse_id` sang phiếu hủy), `:753` (phiếu hủy được xác nhận, `status` = 2). `transit_service.py:50-51` loại phiếu hủy bằng
  `reverses_doc_id IS NULL`, nhưng thiết kế mới tính theo `ref_line_id` và mã 3 thì không nhắc điều kiện này.
- **Lý do:** phiếu hủy của PC20140 có đầu phiếu y hệt một phiếu gửi (kho đi *DEGOCT › Bao bì*, kho nhận VANCHUYEN1, kho đến AGRI, mã 3,
  đã xác nhận, không dòng nhận nào trỏ về). Theo đúng chữ của mục 4 nó là *Đang vận chuyển* mãi mãi, hiện ở thẻ *Đang vận chuyển*, có nút
  *Nhận hàng*, và luật 23 nhận nó làm chứng từ gốc. Nhận hàng trên phiếu hủy là rút hàng của chuyến khác ra khỏi Đang vận chuyển: sai tồn,
  sai tiền. Migration bước 1 cũng sẽ đặt mã 3 / 4 cho phiếu hủy cũ.
- **Cách sửa gợi ý:** thêm *`reverses_doc_id` trống* vào mọi định nghĩa phiếu gửi / phiếu nhận (mục 4, `TransitState`, luật 23, lọc danh
  sách, `can_receive`, migration bước 1). Phiếu hủy giữ mã chép của phiếu gốc để in, nhưng không bao giờ là phiếu gửi.

### C3. Nhận cùng lúc và hủy cùng lúc: cách khóa chưa đủ, có thể nhận vượt và rút hàng của chuyến khác

- **Chỗ trong thiết kế:** mục 6 bước 1 (*Khóa dòng phiếu gửi SELECT ... FOR UPDATE*), mục 5.6 luật 23 (tổng nhận không vượt số gửi), mục 9
  (chặn hủy phiếu gửi đã nhận ở `_cancel_once`), lỗi 409 *hai người nhận cùng lúc*.
- **Chỗ trong mã:** `posting_service.py:7-8` (cảnh báo: đọc thường trước khi khóa thì MySQL không thấy phiếu người khác vừa ghi),
  `controller.py:421-424` (đường xác nhận phải `db.commit()` sau khi tra phạm vi rồi mới gọi hàm xác nhận), `rules.py` (mọi luật đọc thường,
  không khóa). `_check_own_rule` / `get_perm_profile` / `create_doc` đều đọc thường.
- **Lý do:** ở MySQL REPEATABLE READ, nếu trong giao dịch nhận đã có một lần đọc thường trước khi khóa (tra phạm vi, lập phiếu nháp), thì
  tổng đã nhận đọc ở luật 23 là ảnh cũ, không thấy lần nhận vừa commit của người kia. Khi Đang vận chuyển có chuyến khác cùng dòng tồn, kiểm
  tồn (đọc có khóa) vẫn qua, nên nhận vượt số gửi và rút hàng, tiền của chuyến khác. Ví dụ: PC20135 500 cái và PC20140 1.000 cái cùng dòng
  tồn; hai thủ kho cùng bấm *Nhận hàng* 1.000 cái trên PC20140; cả hai qua; Đang vận chuyển còn 0 thay vì 500 của PC20135. Hủy phiếu gửi và
  nhận hàng chạy song song cũng vậy: hủy kiểm *chưa có phiếu nhận* bằng đọc thường, nhận khóa dòng phiếu (không khóa đầu phiếu), hai bên
  cùng qua. Ngoài ra luật 23 còn chạy ở đường `/confirm` cho phiếu lập tay có `ref_line_id` (xem N3), nơi không có bước khóa nào.
- **Cách sửa gợi ý:** ghi rõ trong mục 6: (1) tra phạm vi, quyền rồi `db.commit()` như `confirm_stock_doc`; (2) câu đầu tiên của giao dịch
  mới là `SELECT ... FOR UPDATE` **đầu phiếu gửi** (không chỉ dòng), kiểm lại `status` = 2 và `reverses_doc_id` trống; (3) đường hủy, sau khi
  giành phiếu (UPDATE đầu phiếu, đã khóa dòng đó), mới đếm phiếu nhận trỏ về, nên hai đường xếp hàng trên cùng một dòng khóa; (4) luật 23
  khi `lock=True` đếm tổng đã nhận bằng đọc có khóa (hoặc khóa đầu phiếu gửi ngay trong `rules`), để đường `/confirm` cũng an toàn. Thêm bài
  kiểm hai phiên đồng thời trên MySQL (SQLite của bộ kiểm không lộ lỗi này).

### C4. Gửi từ Kho cảng qua Đang vận chuyển thì không thủ kho nào xác nhận xuất được

- **Chỗ trong thiết kế:** mục 5.4 dòng 1 (*Kho con của kho vật lý X (hoặc Kho cảng)* → phiếu gửi), mục 7 (*Xác nhận xuất: thủ kho kho đi;
  đã có: `_get_approving_warehouse_id` trả kho đi*), mục 5.3 bước 2 (đổi cả phiếu nháp từ Kho cảng).
- **Chỗ trong mã:** `scope_guard.py:57-67`: kho đi là kho con của kho hệ thống (Đang vận chuyển, **Kho cảng**) thì kho quyết quyền xác nhận
  là **kho nhận**. Sau khi máy xếp phiếu, kho nhận là VANCHUYEN1; không ai được gán thủ kho kho hệ thống (`warehouse_rules.py:93-107`).
  [plan.md](../plan.md) mục 2.2: Kho cảng do Điều phối giữ; `seed.py:809-814` vai Điều phối không có `stock_doc.approve`.
- **Lý do:** hôm nay phiếu từ Kho cảng về nhà máy do thủ kho kho nhận xác nhận (hàng đi đường về). Theo thiết kế, phiếu đó thành phiếu gửi,
  kho nhận là Đang vận chuyển, nên thủ kho nào cũng nhận câu *Phiếu chuyển do thủ kho kho giao hàng xác nhận*; chỉ người có grant rộng xác
  nhận được. Khẳng định ở mục 7 sai với Kho cảng, và việc hằng ngày của thủ kho nhận hàng nhập khẩu bị chặn.
- **Cách sửa gợi ý:** chọn một và ghi vào mục 5.4, 7, 15: (a) Kho cảng **không** đi qua Đang vận chuyển (hàng ở cảng vốn là hàng đang về;
  luật 33 chỉ áp giữa hai kho vật lý thường), giữ một bước như hôm nay; hoặc (b) phiếu gửi có kho đi thuộc kho hệ thống thì kho quyết quyền
  xác nhận xuất là kho vật lý **đến** (`dest_warehouse_id`), thủ kho kho đến bấm hai lần. Cách (a) ít bước hơn và khớp plan mục 2.2 *Đang
  vận chuyển chỉ cho hàng gửi giữa hai kho*; plan 4.6 ghi *chở về thì chuyển hai bước* nên nếu chọn (a) phải sửa câu đó.

## 2. Mức N: nên sửa

### N1. Luật 33, 34 chưa miễn phiếu hủy: không hủy được phiếu một bước cũ

- **Thiết kế:** mục 5.6 (luật 33 không ghi miễn phiếu hủy; luật 23, 35 có), mục 10 dòng 1 (giữ nguyên phiếu một bước đã xác nhận).
- **Mã:** `rules.py:490-491` (luật 32 miễn phiếu hủy ở đầu hàm), `posting_service.py:751-764` (phiếu hủy chạy đủ `check_doc_rules`).
- **Lý do:** phiếu hủy của PC20081 (một bước, DEGOCT sang Kho Lab) là phiếu chuyển giữa hai kho vật lý, không qua Đang vận chuyển, nên luật
  33 chặn: phiếu cũ không bao giờ hủy được.
- **Sửa:** luật 33, 34 trả rỗng khi `ctx.is_reversal`, như luật 32.

### N2. Luật 23 chưa nói về phiếu điều chỉnh, nạp tồn ban đầu ở Đang vận chuyển

- **Thiết kế:** mục 5.6 luật 23 (*phiếu đi ra khỏi kho con Đang vận chuyển, trừ phiếu hủy*), mục 5.5 (tiền theo dòng gửi).
- **Mã:** `opening_import.py:223` (nạp tồn ban đầu lập phiếu nhập vào kho bất kỳ, không loại kho hệ thống); `count_service.fill_count_lines`
  (kiểm kê lấy tồn sổ của kho bất kỳ); [plan.md](../plan.md) dòng 171-172 (thuế, cước nhập khẩu ghi bằng phiếu điều chỉnh chỉ đổi giá trị
  *đặt ở kho con hàng đang nằm*, có thể là VANCHUYEN1).
- **Lý do:** (1) phiếu điều chỉnh giảm số lượng ở VANCHUYEN1 (kiểm kê) rút hàng mà không trỏ chuyến nào, làm số *còn phải nhận* lớn hơn hàng
  thật; (2) nạp tồn ban đầu vào VANCHUYEN1 tạo hàng không thuộc phiếu gửi nào, luật 23 chặn mọi lối ra nên hàng kẹt mãi; (3) phiếu điều chỉnh
  chỉ đổi giá trị ở VANCHUYEN1 cộng tiền vào dòng tồn chung, còn phiếu nhận lấy tiền theo dòng gửi nên phần cộng thêm không đi theo chuyến.
  Ví dụ: kế toán ghi 300.000 đ cước cho PC20140 khi hàng còn trên xe; Đang vận chuyển còn chuyến PC20135. Nhận đủ PC20140 lấy 2.000.000 đ;
  300.000 đ nằm lại và rơi vào lần nhận cuối của PC20135.
- **Sửa:** ghi rõ trong luật 23: phiếu điều chỉnh **số lượng** ở kho con Đang vận chuyển bị chặn; phiếu điều chỉnh **chỉ đổi giá trị** được
  phép nhưng phải trỏ dòng gửi (`ref_line_id`) và tiền của nó cộng vào *giá trị còn lại của dòng gửi* (mục 5.5 tính *amount dòng gửi + điều
  chỉnh trỏ dòng đó − đã chuyển ra*); nạp tồn ban đầu vào kho con của kho hệ thống bị chặn (hàng đang đi lúc chuyển đổi ghi ở kho đi rồi lập
  phiếu gửi).

### N3. Phiếu ra khỏi Đang vận chuyển vẫn lập tay được; câu *chỉ lập qua nút Nhận hàng* không đúng

- **Thiết kế:** mục 5.4 dòng 4 (*Chỉ lập qua nút Nhận hàng, luật 23 chặn lối khác vì thiếu dòng gửi*), mục 5.5 (tiền theo dòng gửi cho phiếu
  mã 4 hoặc phiếu xuất có `ref_line_id`).
- **Mã:** `schema.py:53` (`ref_line_id` nằm trong `StockDocLineIn`), `doc_service.py:30-33, 186-190` (lưu `ref_line_id` người gửi lên),
  `doc_service.py:263-291` (`copy_doc` chép cả `ref_line_id`, `source_*`).
- **Lý do:** người có `stock_doc.create` lập phiếu chuyển từ VANCHUYEN1, gõ `ref_line_id` trỏ dòng gửi và chứng từ gốc là phiếu gửi, thì qua
  luật 23 và xác nhận ở `/confirm` (kho quyết quyền là kho nhận, thủ kho kho đến bấm được), không qua bước chọn cách xử lý thiếu, không có khóa
  của đường nhận (C3). Sao chép một phiếu nhận đã hủy cũng ra đúng phiếu như vậy.
- **Sửa:** (1) `create_doc` / `update_doc` chặn phiếu có kho đi là kho con Đang vận chuyển (trừ hàm của đường nhận, gọi thẳng `doc_service`
  với một cờ); (2) `copy_doc` từ chối phiếu nhận mã 4 và phiếu hao hụt ở Đang vận chuyển (như đang từ chối phiếu mã 2, 3); (3) điều kiện lấy
  `fixed_amount` dựa vào dữ liệu (dòng ra khỏi kho con Đang vận chuyển có `ref_line_id` trỏ dòng phiếu gửi), không dựa vào mã 4.

### N4. Phiếu hao hụt: không có dấu để miễn luật và để thủ kho kho đến thấy

- **Thiết kế:** mục 5.1 (phiếu hao hụt: `doc_type` 2, kho con Đang vận chuyển, không có kho đến), mục 7 (miễn *người hủy khác người lập* cho
  phiếu lập bằng nút *Nhận hàng*), mục 6 bước 4.
- **Mã:** `rules.py:492-493` (phiếu không phải phiếu chuyển mà có `transfer_kind` khác 0 thì chặn: phiếu hao hụt không mang mã 4 được);
  `posting_service.py:737-740` (miễn hiện chỉ theo `po_sync_mode`); `scope_guard.py:70-82` và `warehouse_rules.py:336-366` (phiếu chỉ có
  VANCHUYEN1 thì không thuộc *kho mình* của ai); `controller.py:280` (`_ensure_in_scope(..., "create")` như đường ghi nhận nội bộ).
- **Lý do:** (1) không có cột nào cho biết phiếu hao hụt do nút *Nhận hàng* lập, nên không cài được miễn trừ; (2) nếu đường nhận gọi
  `_ensure_in_scope` cho từng phiếu như `internal_move` thì phiếu hao hụt của thủ kho B bị 403; (3) khi Quản lý nhận thay, thủ kho B không thấy
  phiếu hao hụt (không do mình lập, kho không thuộc kho mình), không in được mẫu 4 để ký.
- **Sửa:** phiếu nhận và phiếu hao hụt máy lập ghi `dest_warehouse_id` = kho vật lý đến của phiếu gửi (thủ kho kho đến thấy qua
  `keeper_scope_cond`), `source_type` 7 + `source_id` phiếu gửi; dấu *lập bằng Nhận hàng* = (`source_type` 7, kho đi là kho con Đang vận
  chuyển). Ghi rõ đường nhận chỉ kiểm `get_receive_error` trên phiếu gửi, không kiểm phạm vi từng phiếu con.

### N5. Chuyển khác công ty: thủ kho kho đến có thể không thấy, không nhận được

- **Thiết kế:** mục 5.6 luật 34 (chỉ cảnh báo), mục 7 (*grant của mình thì kho vật lý của `dest_warehouse_id` phải thuộc
  `get_keeper_warehouse_ids(user, company của phiếu gửi)`*), mục 2 (cặp phiếu bán nội bộ để L5).
- **Mã:** `warehouse_rules.py:316-331` và `:336-366`: dòng gán thủ kho có công ty thì *kho mình* chỉ khớp phiếu cùng công ty.
- **Lý do:** AGRI gán thủ kho B cho công ty IDA; phiếu gửi của công ty DEGO (dòng tồn ở Đang vận chuyển theo công ty DEGO). Thủ kho B không
  thấy phiếu, không có chuông, `can_receive` sai; chỉ Quản lý công ty DEGO nhận được. Hàng vào AGRI vẫn đứng tên DEGO.
- **Sửa:** ghi rõ ca này trong mục 7 và 3: ai nhận (grant rộng của công ty phiếu), câu báo cho thủ kho, chuông gửi ai. Nếu muốn thủ kho kho
  đến nhận được thì luật nhận xét *kho vật lý đến thuộc kho mình ở bất kỳ công ty nào* và giải thích hàng vào sổ của công ty nào.

### N6. Chuông *chờ xác nhận* của phiếu gửi nháp sẽ báo cả thủ kho kho đến

- **Thiết kế:** mục 3.2 (chuông *Phiếu chờ xác nhận* cho thủ kho A), mục 13 phần A (`notify_transit_sent`).
- **Mã:** `notify_service.py:82-119` (người nhận chuông = phạm vi `approve` bằng `scope_condition`, gồm cột `dest_warehouse_id`), khác
  `scope_guard._check_own_rule` (`scope_guard.py:73-77`, chỉ thủ kho kho đi). Đầu `scope_guard.py` dặn hai nơi phải cùng một điều kiện.
- **Lý do:** mỗi phiếu gửi nháp thủ kho B nhận chuông *chờ xác nhận* mà bấm vào thì bị 403; sau đó lại nhận chuông *hàng đang tới*.
- **Sửa:** lọc người nhận chuông chờ xác nhận bằng chính luật xác nhận (`is_doc_in_scope(..., "approve")` từng người, hoặc thêm điều kiện kho
  đi vào câu SQL). Ghi vào mục 13 phần A.

### N7. Ví dụ chia phần thiếu *5 lỗi, 15 mất* không làm được như mô tả

- **Thiết kế:** mục 8 gạch đầu dòng 1 (*lần sau gõ thực nhận 5 và chọn cách cho 15 còn lại, ví dụ trong bản phác*), điểm tự quyết 4.
- **Mã:** không có (thiết kế mới); bản phác không có ví dụ này.
- **Lý do:** ở lần nhận thứ hai, *thực nhận 5* là hàng thường vào `to_sub_id` (*AGRI › Hàng DEGO*), không vào Lỗi; muốn 5 cái vào Lỗi phải đổi
  kho con nhận của cả lần nhận sang *AGRI › Lỗi*, điều mục 8 không nói. Về nghiệp vụ, *hàng lỗi* là hàng đã tới tay thủ kho, không phải phần
  thiếu; đặt nó vào ô *phần thiếu xử lý thế nào* làm thủ kho phải nghĩ ngược.
- **Sửa:** theo phương án ở điểm tự quyết 4 nhưng gọn hơn: mỗi dòng hai ô số *Nhận dùng được* và *Nhận lỗi* (mặc định 0), phần còn lại mới
  chọn *Vẫn còn đang đi* hoặc *Hao hụt*. Vẫn ba bước. Không đổi thì phải sửa ví dụ (lần hai đổi kho con nhận sang Lỗi).

### N8. Hộp *Chuyển hủy* điền sẵn bằng hết tồn

- **Thiết kế:** mục 11.1 bước 2, mục 11.2 dòng cuối; bản phác hộp *Lập phiếu chuyển hủy*.
- **Lý do:** việc vào Hủy gần như không lùi được (chỉ Quản lý hủy phiếu). Tick dòng 4.000 vỏ chai để hủy 35 cái mà quên sửa số là phiếu
  4.000 cái; thủ kho xác nhận theo thói quen là hàng tốt vào Hủy. Ví dụ trong chính bản phác phải sửa cả hai dòng.
- **Sửa:** ô số để trống, bắt buộc gõ, có nút nhỏ *Hết tồn* từng dòng. Không thêm bước.

### N9. Giấy tờ: hai bản tờ nhập kho, chưa rõ bản nào ký và lưu

- **Thiết kế:** mục 3.2 (thủ kho A in tờ xuất, giao tài xế cùng tờ nhập), mục 3.3 (*thủ kho B in tờ phiếu nhập kho, hai thủ kho ký cả hai
  tờ*), mục 12.4.
- **Lý do:** tờ nhập in lúc xuất có cột nhận để trống, thủ kho A ký rồi theo xe; sau khi nhận, thủ kho B in tờ nhập mới có số thực nhận. Thủ kho
  A không có mặt ở AGRI để ký tờ mới. Hai tờ cùng số, khác nội dung: kế toán không biết lưu bản nào.
- **Sửa:** ghi một luồng giấy: tờ nhập in lúc xuất là bản ký (thủ kho B ghi tay số nhận, ký, chụp gắn tệp vào phiếu nhận), bản in lại sau khi
  nhận ghi chữ *Bản in lại, đối chiếu* ở chân. Hoặc hỏi phòng (mục 8, câu mới).

### N10. Nơi nhận không có thủ kho trên ERP (nơi gia công, kho thương mại)

- **Thiết kế:** mục 5.6 luật 33 áp mọi cặp kho vật lý; mục 7 nhận hàng chỉ thủ kho kho đến hoặc grant rộng.
- **Mã:** `seed.py:809-821` (Điều phối không có `approve`; Quản lý có, phạm vi công ty).
- **Lý do:** gửi bao bì sang nơi gia công là việc thường ngày; nơi gia công không có tài khoản thủ kho. Ai bấm *Nhận hàng* cho AGRI khi AGRI là
  nơi gia công? Thiết kế không nói; thực tế chỉ Quản lý sản xuất, mỗi chuyến một lần bấm.
- **Sửa:** ghi ca này ở mục 3 và 7 (người nhận thay, theo chứng từ nơi gia công gửi về; đính kèm ảnh biên bản); cân nhắc cho Điều phối
  quyền nhận hàng ở kho vật lý loại *Nơi gia công* qua một khóa riêng.

### N11. Migration: bước 1 và bước 3 nói ngược nhau, thiếu phiếu hủy và Kho cảng

- **Thiết kế:** mục 5.3.
- **Lý do:** bước 1 điền `transfer_kind` cho *phiếu đã có* (gồm phiếu đã xác nhận), bước 3 ghi *phiếu đã xác nhận không đổi*. Bước 1 chưa loại
  phiếu hủy (C2). Bước 2 đổi cả phiếu nháp từ Kho cảng (C4).
- **Sửa:** bước 1 ghi rõ *chỉ đổi cột nhãn `transfer_kind`, không đổi sổ*, loại `reverses_doc_id` khác trống; bước 2 theo cách chọn ở C4.
  In số phiếu theo từng nhóm (gửi, nhận, nháp đổi) để chủ dự án duyệt trước khi chạy dev / prod.

### N12. Mục 2, 11.4, 12.5, 14, 17 chưa theo quyết định *ra khỏi Lỗi là ghi nhận nội bộ*

Xem mục 3 của bản rà này: chữ trong thiết kế còn nói lối ra khỏi Lỗi là phiếu chuyển dạng hủy và in mẫu 7 *PHIẾU CHUYỂN HÀNG RA KHỎI KHO
LỖI*. Sửa trong cùng lượt.

## 3. Lối ra khỏi kho con Lỗi bằng ghi nhận nội bộ (quyết định A1, 15/12)

A1 chốt: lấy hàng ra khỏi kho con **Lỗi** về kho con khác cùng kho vật lý trở lại là **ghi nhận nội bộ** (plan bản 0.5), vì luật 35 đã
chặn hẳn lối ra khỏi Hủy. Rà coi đây là yêu cầu.

**Chỗ thiết kế phải sửa cho khớp:**

| Chỗ | Đang ghi | Sửa |
|---|---|---|
| Mục 2 câu cuối | *phiếu chuyển dạng hủy khi vào hoặc ra khỏi Lỗi / Hủy* | *vào Lỗi / Hủy*; ra khỏi Lỗi là ghi nhận nội bộ; ra khỏi Hủy không có |
| Mục 11.4 đoạn cuối | *Lỗi về Dùng được không đổi trong đợt này* | Đổi trong đợt này; nêu mã sửa (dưới) |
| Mục 12.5 mẫu 7 | Tiêu đề *PHIẾU CHUYỂN HÀNG RA KHỎI KHO LỖI* | Bỏ (ghi nhận nội bộ không in) |
| Mục 14, mục 17 dòng 17 | Lệch chưa chọn | Ghi đã chọn và ngày |

**Mã phải sửa (chưa có trong mục 13 phần A, C):** `doc_service.py:408-424` (`touches_defect` / `expected_transfer_kind`: chỉ *kho con đến*
là Lỗi / Hủy, hoặc *kho con đi* là Hủy, mới thành mã 2), `rules.py:496-498` (luật 32: ghi nhận nội bộ chỉ cấm khi kho con đến là Lỗi / Hủy
hoặc kho con đi là Hủy), `frontend-v2/src/modules/inventory/components/internal-move-dialog.tsx:40, 135-138` (đang rẽ sang phiếu chuyển khi
đầu đi là Lỗi, và mở phiếu với loại *Xử lý xong*), `site-stock-panel.tsx` chú thích *Lập phiếu chuyển ra ở Lỗi / Hủy*. Phiếu nháp mã 2 đi ra
khỏi Lỗi đang có trên dev sẽ bị luật 32 chặn lúc xác nhận (*lưu lại phiếu để máy xếp lại*) cho tới khi người dùng lưu lại: ghi vào mục 10.

**Rủi ro (ghi riêng theo yêu cầu A1):**

| # | Rủi ro | Vì sao | Gợi ý giảm, không đổi quyết định |
|---|---|---|---|
| L1 | **Mất dấu vết lý do** | Ghi nhận nội bộ không bắt ghi chú, dùng loại *Chuyển kho* (`controller.py:267-272`), mặc định ẩn khỏi danh sách phiếu (`controller.py:180-181`), không in. Hàng lỗi thành hàng dùng được mà không ai biết vì sao. Báo cáo theo loại *Xử lý xong* (`XU_LY_XONG`) mất số liệu | Ghi nhận nội bộ có kho con đi là Lỗi: bắt ô lý do (một ô, không thêm bước), máy gắn loại *Xử lý xong* thay *Chuyển kho*; danh sách không ẩn các phiếu này (hoặc thẻ kho con Lỗi có lịch sử *đã lấy ra*) |
| L2 | **Quyền yếu hơn hôm nay** | Hôm nay (mã 2) phải có `stock_doc.approve` của thủ kho kho đi. Ghi nhận nội bộ chỉ cần `stock_doc.create` (`controller.py:260`), không kiểm người xác nhận khác người lập. Vai Điều phối phạm vi công ty (`seed.py:809-814`) đưa được hàng lỗi ở mọi kho vật lý của công ty sang Dùng được mà thủ kho kho đó không hay | Ghi nhận nội bộ ra khỏi Lỗi đòi thêm `stock_doc.approve` trong phạm vi kho đó (thủ kho kho đó hoặc grant rộng); hoặc báo chuông thủ kho kho đó |
| L3 | **Tiền** | Không lệch: phiếu chuyển giữ nguyên giá trị (`posting_service.py:367-370`); tình trạng đổi theo kho con (`apply_sub_conditions`) | Không cần |
| L4 | **Chờ kiểm** | Lỗi sang Chờ kiểm bằng ghi nhận nội bộ thì hàng mang tình trạng *Chờ kiểm*; đúng ý *đưa đi kiểm lại*. Lỗi sang Hủy vẫn là chuyển hủy (đích là Hủy) | Ghi một câu trong mục 11.4 |

## 4. Mức G: gợi ý

| # | Chỗ thiết kế | Chỗ mã | Gợi ý |
|---|---|---|---|
| G1 | Mục 5.5 *cơ chế `fixed_amount` đã có ... đang dùng cho phiếu hủy* | `posting_service.py:146, 367-372` | Cơ chế hiện chỉ dùng cho **dòng vào** của phiếu hủy; dùng cho dòng ra là mới. Tiền lệ gần nhất là giá trả nhà cung cấp theo dòng nhập gốc (`:347-352`, có chặn trên). Ghi đúng để người lập trình khỏi tìm |
| G2 | Mục 5.4 (người dùng gửi *Kho đến* ở `to_warehouse_id`) | `controller.py:338` (`exclude_unset`) | Một cột hai nghĩa (vào: kho đến; ra: VANCHUYEN1) dễ sai ở giao diện và bài kiểm. Nên nhận `dest_warehouse_id` làm ô *Kho đến*, máy tự đặt `to_warehouse_id` |
| G3 | Mục 12.2 mã `StockPrintTemplate` 1 đến 8 | [04-giay-to-in.md](../../../tai-lieu-ky-thuat/04-giay-to-in.md) mục 2 | Số trùng nghĩa khác (04: số 6 là *Phiếu yêu cầu xuất hóa đơn*, số 9 là *3.1 PHIẾU NXC*). Khi sửa 04 lên 0.2 ghi bảng đối chiếu hai bộ số |
| G4 | Bản phác mẫu 7 *Tình trạng trước → sau: Dùng được → Chờ hủy* | `warehouse_tree.py:74-88` (kho con Hủy ghi tình trạng *Lỗi*) | Không có tình trạng *Chờ hủy*; in *Dùng được → Lỗi (kho con Hủy)* hoặc in tên kho con |
| G5 | Mục 12.6 công tắc *In giá* mặc định bật | | Tờ xuất theo xe tới thủ kho kho đến (không có quyền xem giá). Mẫu 6 nên mặc định tắt giá, như bản gửi nơi gia công |
| G6 | Mục 6 *Nhận hàng* `to_sub_id`, mục 3.1 *Kho đến* | `warehouse_tree.py:183-197` | Chặn chọn kho con Hủy, Giữ hộ, kho hệ thống làm kho đến hay `to_sub_id` hàng thường; lỗi thiếu kho con ghi cả *Chờ kiểm* (hàng từ Kho cảng › Chờ thông quan) |
| G7 | Mục 12.1 trang in | `frontend-v2/src/shared/constants/app-routes`, `app/router/print-route-access.ts` | Thêm khóa `appRoutes.inventory.stockDocPrint` (bài kiểm route in đối chiếu khóa) |
| G8 | Mục 11.2 chọn nhiều dòng ở màn 2, màn 8 | `shared/data-table/selection-column.tsx`; bảng phân trang ở máy chủ | Ghi luật khi đổi trang / đổi lọc: bỏ chọn hay giữ; giữ thì hộp phải nạp lại tồn của dòng đã chọn |
| G9 | Mục 3.3 *Thực nhận điền sẵn bằng số còn phải nhận* | | Thủ kho dễ bấm xác nhận không đếm. Cân nhắc để trống kèm nút *Đủ như phiếu* một chạm (vẫn ba bước) |
| G10 | Mục 15 điểm 5 (dùng `XUAT_HAO` chung) | `reason_seed.py` | Kế toán cần tách hao hụt vận chuyển khỏi hao hụt sản xuất ở bảng kê; ít nhất báo cáo lọc theo *kho đi là Đang vận chuyển* |
| G11 | Mục 5.6 luật 8 chốt sổ | `rules.py:175-186`; chưa có đường chốt sổ | Khi làm chốt sổ, VANCHUYEN1 phải nằm trong danh sách kho chốt và có báo cáo *hàng đang đi đường cuối tháng theo chuyến, có giá trị* cho kế toán |
| G12 | Mục 8 *hàng thừa lập phiếu nhập khác* | | Phiếu nhập khác lấy giá mua gần nhất, không phải giá chuyến. Thừa thường là kho đi xuất thiếu sổ: hướng dẫn kho đi lập phiếu điều chỉnh rồi gửi thêm |
| G13 | Mục 4, 10 phiếu gửi cũ có phiếu nhận không trỏ dòng | `transit_service.py:84-92` | Ghi cách chia phiếu nhận cũ cho các dòng gửi cùng khóa (theo thứ tự dòng) khi lần nhận mới có `ref_line_id` |
| G14 | Mục 11.5 cổng `stock_scrap.cancel` *phiếu chuyển dạng hủy có kho nhận là kho con Hủy* | | Xét theo kho nhận là kho con Hủy, không cần mã 2 (phiếu cũ mã 0 vào Hủy cũng phải qua cổng) |
| G15 | Mục 11.1 thủ kho tự lập rồi tự xác nhận phiếu chuyển hủy | `rules.py:430-436` (luật 21 chỉ phiếu điều chỉnh, xuất hủy) | Ghi rõ có cho không; vì vào Hủy khó lùi, có thể thêm `CHUYEN_HUY` vào luật 21 (theo ô cấu hình *người xác nhận khác người lập*) |
| G16 | Bản phác hộp *Nhận hàng* | | Cột *Thực nhận* đang trống dù chữ ghi *điền sẵn*; thiếu ví dụ chia phần thiếu mà mục 8 trỏ tới |

## 5. Đối chiếu khẳng định về mã (mục 17 của thiết kế và các mục khác)

| Khẳng định | Kết quả |
|---|---|
| 17.1 luật 23 chưa có, không gì chặn L4 | Đúng (`rules.py:6-7`, không hàm nào) |
| 17.2 luật 32 chặn mã khác 0 khác kho vật lý | Đúng (`rules.py:494-495`) |
| 17.3 luật 18 chỉ dòng phiếu nhập | Đúng (`rules.py:458-460`) |
| 17.4 dòng ra lấy bình quân | Đúng (`posting_service.py:354`); còn một nhánh giá trả nhà cung cấp |
| 17.5 `open_transits` gộp theo khóa, không lô | Đúng (`transit_service.py:77-92`); có loại phiếu hủy (`:50-51`) mà thiết kế mới chưa chép (C2) |
| 17.6 `expected_transfer_kind` chỉ 0, 1, 2 | Đúng (`doc_service.py:413-424`) |
| 17.7 không có đường `receive`, `print` | Đúng |
| 17.9 `_get_approving_warehouse_id` trả kho nhận khi kho đi thuộc kho hệ thống | Đúng; nhưng mục 7 *trả kho đi* sai với Kho cảng (C4) |
| 17.11 ô *Kho sẽ tới*, chú thích *Chưa làm: In, Nhận hàng* | Đúng (`stock-doc-detail-page.tsx:89, 690-702`) |
| 17.12 ô ký ở `procurement/components/` | Đúng; hai nơi dùng: `purchase-order-print-goods-form.tsx`, `purchase-order-print-order-form.tsx`. Kiểu `PrintSignatureCell` nằm ở `procurement/types/purchase-request-detail.ts:87-93`, khác props của component ô ký (`title, hint, dateLine, signature, name`): ghi rõ dời cái nào |
| 17.13 vai thủ kho chưa có | Đúng (`seed.py:1030-1037` chỉ có `warehouse_receiver`) |
| 17.19 G5 cũ, luật 32 đã chặn ghi nhận nội bộ đi từ Lỗi / Hủy | Đúng (`rules.py:496-498`); sẽ đổi một nửa theo mục 3 |
| Mục 7 *`keeper_scope_cond` đọc cả `dest_warehouse_id`* | Đúng (`warehouse_rules.py:333`) |
| Mục 7 *`print` không nằm trong nhóm buộc kho* | Đúng (`scope_guard.py:28`) |
| Mục 5.1 *`apply_sub_conditions` giữ tình trạng khi kho nhận là Đang vận chuyển* | Đúng (`doc_service.py:367-397`) |
| Mục 5.1 *không thêm cột* | Đúng là đủ cột; `ref_line_id` là khóa ngoài nên MySQL có chỉ mục cho phép cộng theo dòng gửi |
| Mục 11.4 *ghi nhận nội bộ từ Hủy đã chặn*, *chuyển dạng hủy ra khỏi Hủy được* | Đúng |
| Mục 11.4 *chặn được mọi lối ghi (biểu mẫu, ghi nhận nội bộ, nhập Excel, trợ lý AI)* | Không sai, nhưng hiện không có nhập Excel phiếu kho hay công cụ AI nào lập phiếu kho (mục 6) |
| Mục 12.1 trang in, `guardedPrintLazy`, `PRINT_ROUTE_ACCESS`, `numberToVietnameseWords`, `GET /api/purchase-orders/{id}/print` | Đúng (`app-router.tsx:71-110`, `print-route-access.ts`, `shared/utils/number-to-vietnamese-words.ts`, `purchase_order/controller.py:186`) |
| Mục 12.5 mẫu 4 *Giám đốc = người đại diện của công ty* | Có cột `legal_representative_id` (`company/model.py:30`) |
| Mục 9 *phiếu hủy trả đúng số tiền (luật đã có)* | **Sai** với phiếu chuyển (C1) |
| Mục 3.2, 3.3 số liệu ví dụ, bản phác (tổng, bằng chữ) | Đúng hết (2.476.000; 2.436.000; 11.730.000; 82.000; 1.992.667; 32.667) |

## 6. Lối ghi đã xét

| Lối ghi | Ảnh hưởng | Thiết kế đã xét chưa |
|---|---|---|
| Biểu mẫu v2 `POST/PATCH /docs`, `copy` | Máy xếp phiếu; lập tay phiếu ra khỏi Đang vận chuyển | Một phần (N3) |
| Ghi nhận nội bộ `/docs/internal-move` | Lối ra khỏi Lỗi mới (mục 3); VANCHUYEN1 chỉ một kho con nên không chuyển nội bộ trong Đang vận chuyển được | Chưa theo quyết định mới |
| Xác nhận `/confirm` | Luật 23, 33 và khóa (C3) | Một phần |
| Hủy `/cancel` | Tiền phiếu hủy (C1), chặn hủy phiếu gửi (C3), luật 33 với phiếu hủy (N1), cổng `stock_scrap` | Một phần |
| Màn thủ kho nhận ĐMH (`goods_receipt/receiving_service.py:522, 559, 598`) | Chỉ phiếu nhập vào kho con; không đi qua Đang vận chuyển | Không cần |
| Đồng bộ ĐMH (`po_receipt_sync.py`), điều chỉnh giá theo ĐMH (`po_price_sync.py`, hướng B chỉ ở kho của phiếu nhập) | Không chạm VANCHUYEN1; hàng đã gửi đi được coi là đã ra, phần chênh vào chi phí như hôm nay | Không cần |
| Nạp tồn ban đầu (`opening_import.py:223`) | Nạp vào VANCHUYEN1 hoặc kho con Hủy | Chưa (N2) |
| Kiểm kê (`count_service`) | Điều chỉnh số lượng ở VANCHUYEN1 | Chưa (N2) |
| Điều chỉnh giá trị tay (thuế, cước nhập khẩu, plan 4.6) | Tiền ở VANCHUYEN1 không theo chuyến | Chưa (N2) |
| Giao diện v1 (`frontend/`), nhập Excel phiếu kho, trợ lý AI / MCP | Không có lối nào ghi phiếu kho (`grep` `stock_doc` ngoài `modules/stock` chỉ ra catalog, goods_receipt, product, supplier, purchase_order) | Không cần |
| Chốt sổ tháng | Chưa có đường chốt; luật 8 đã xét kho đi, kho nhận | G11 |
| Phiếu cũ, dữ liệu cũ, migration | Mục 10, 5.3 | Một phần (C2, N11) |

## 7. Góc người dùng

| Vai | Việc hằng ngày | Nhận xét |
|---|---|---|
| Thủ kho kho đi | Mở phiếu, *Xác nhận xuất*, xác nhận trong hộp: ba bước | Đạt. Bị chuông thừa khi phiếu gửi nháp của kho khác đến kho mình (N6). Không thấy giá: đúng. Chưa có vai thủ kho chính thức (câu 1) |
| Thủ kho kho đến | Bấm chuông, *Nhận hàng*, sửa số, chọn cách, xác nhận: ba bước | Đạt về số bước. Chữ *Phần thiếu xử lý thế nào* với lựa chọn *Hàng lỗi* ngược nghĩa (N7). Không thấy tồn và tiền kho đi: đúng (`_hide_stock`, `serialize_doc`). Khác công ty không thấy phiếu (N5). Nhận từ Kho cảng bị chặn (C4) |
| Điều phối | Lập phiếu một ô *Kho đến*, theo dõi thẻ *Đang vận chuyển* | Gọn, không phải biết Đang vận chuyển. Không nhận thay được ở nơi gia công (N10). Lấy hàng lỗi ra dùng được mà thủ kho không biết (mục 3, L2) |
| Kế toán | Đọc phiếu, in mẫu 4 cho hao hụt, đối chiếu tờ hai | Tiền theo chuyến đúng khi nhận, sai khi hủy (C1). Hai bản tờ nhập (N9). Cần tách hao hụt vận chuyển (G10) |
| Quản lý kho | Hủy phiếu chuyển hủy bằng quyền riêng | Đạt; cổng nên theo kho nhận Hủy (G14). Là người duy nhất xác nhận được phiếu từ Kho cảng nếu giữ thiết kế (C4) |
| QA, người lập chuyển hủy | Tick dòng, *Chuyển hủy*, gõ số và lý do, *Lập phiếu* | Ba bước. Số điền sẵn bằng hết tồn nguy hiểm (N8) |

In ra có đủ để ký và lưu: đủ ô (năm ô, cùng người vẫn hai ô; theo quyết định 15/12 tên ô thủ kho lấy từ người bấm, xem mục 9),
có *Đơn vị DEGO --> IDA*, có chữ *NHÁP*.
Thiếu: luồng giấy của tờ nhập (N9); chân tờ nên có *Số chứng từ gốc kèm theo* như mẫu 1, 2.

## 8. Điểm tự quyết và câu hỏi chủ dự án

**Điểm tự quyết (mục 15):** hợp lý cả 25 điểm, trừ:

- Điểm 4 (một cách xử lý mỗi dòng): đổi theo N7.
- Điểm 2 (kho đến lưu ở `dest_warehouse_id`): giữ, nhưng nhận vào bằng `dest_warehouse_id` (G2).
- Điểm 7 (thủ kho tự hủy phiếu nhận): giữ, cần dấu nhận biết (N4).
- Thiếu hai điểm nên ghi thêm: Kho cảng có đi hai bước không (C4); số lượng mặc định của hộp *Chuyển hủy* (N8).

**Câu cần hỏi chủ dự án (mục 16):**

| # | Câu | Nhận xét |
|---|---|---|
| 1 | Vai *Kho sản xuất — Thủ kho* | Thật sự phải hỏi; không có vai này thì mọi luồng của thủ kho chỉ chạy bằng vai tạm. Thêm vào đề xuất: vai thủ kho **không** có `stock_scrap` |
| 2 | Năm hay ba ô ký | Chủ dự án đã chốt 15/12: năm ô. Bỏ khỏi mục 16 |
| Mới | Luồng giấy của tờ nhập (N9): tờ ký lúc xuất có ghi tay số nhận là bản lưu, hay in lại sau khi nhận và ký lại | Hỏi phòng Điều phối, vì A1 không đoán được thói quen ký |
| Mới | Hàng từ Kho cảng về nhà máy đi một bước hay hai bước (C4) | Tự quyết được (đề xuất một bước); chỉ hỏi nếu chọn hai bước vì đổi người bấm |

## 9. Nối phiếu kho với luồng duyệt dùng chung và ba chế độ in (bổ sung 15/12)

Yêu cầu chủ dự án 15/12 (A1 chuyển): năm ô ký; ô thủ kho xuất / nhập lấy người bấm *Xác nhận xuất* / *Nhận hàng*; ô kế toán, trưởng bộ
phận lấy từ **luồng duyệt cấu hình được** (`backend/app/modules/approval/`), bật / tắt theo loại phiếu, **không chặn hàng đi**; màn chi
tiết phiếu hiện lịch sử duyệt; trang in ba chế độ như bản in YCMH. Thiết kế phase-02 hiện chưa có phần này (mục 12 chỉ có công tắc *In giá*,
mục 16 còn hỏi năm hay ba ô).

**Kết luận phần này: làm được với mã hiện tại, không cần bảng mới, không cần khóa quyền mới.** Cần một tệp cầu nối ở phân hệ kho và khai
thêm vào sáu chỗ đăng ký có sẵn. Có tám điểm thiết kế phải ghi rõ trước khi lập trình (D1 đến D8, mức N), hai gợi ý (D9, D10).

### 9.1 Cái đã có, dùng lại được

| Cần | Đã có ở đâu | Ghi chú |
|---|---|---|
| Luồng duyệt theo loại chứng từ, rẽ theo điều kiện | `approval/flow_service.py:103-146` `pick_flow`: lọc theo `entity`, luồng riêng pháp nhân trước, điều kiện xét trên *bối cảnh* phiếu; không luồng nào khớp thì trả `None` | Bật / tắt theo loại phiếu kho = luồng có điều kiện trên `doc_type`, `transfer_kind`, mã loại nhập xuất. Loại không có luồng thì không mở phiên: đúng ý *không chặn* |
| Công tắc cả loại chứng từ | `approval/flow_model.py` `ApprovalSwitch` (một dòng mỗi `entity`), `flow_controller.py:168-210` | Một công tắc cho `stock_doc`; không có công tắc theo từng loại phiếu, nhưng điều kiện luồng làm được việc đó. Không cần màn cấu hình mới |
| Mở phiên, chống mở trùng | `approval/instance_service.py:83-133` `start`; UNIQUE `(entity, running_slot)` ở `instance_model.py:93-121` | Xem D2 về chỗ gọi |
| Cầu nối chứng từ | `approval/entity_hooks.py`: `register` (bốn kết cục), `register_subject`, `register_reader`, `register_task_notify_filter`, `register_task_mailer` | Tiền lệ: `leave/approval_bridge.py:257-311`, `seal_request/approval_bridge.py`, `meeting_room/approval_bridge.py` |
| Lịch sử duyệt trên màn chi tiết | Đường `GET /api/approval-instances/of/{entity}/{entity_id}`, `/{id}/trail` (`instance_controller.py:184-254`); thẻ `frontend-v2/src/modules/approval/components/approval-trail-card.tsx` | Gắn thẻ vào `stock-doc-detail-page.tsx` như màn nghỉ phép |
| Cột *kiểm duyệt* ở danh sách | `GET /api/approval-instances/steps?entity=&ids=` (`instance_controller.py:124`) | Trạng thái duyệt tính ra, không thêm cột vào `tab_stock_doc` |
| Ảnh chữ ký | `core/audit.py:118` `resolve_signature_by_employee`, `:133` `resolve_signature` (theo id người dùng) | Ô thủ kho dùng `resolve_signature(posted_by)`, ô bước duyệt dùng theo id nhân sự của việc đã duyệt |
| Người bấm xác nhận | `stock/model.py:89-90` `posted_at`, `posted_by` | Đủ cho ô thủ kho xuất (phiếu gửi) và thủ kho nhập (phiếu nhận) |
| Ba chế độ in | `frontend-v2/src/modules/procurement/utils/purchase-request-print-template.ts:8-13` (`PRINT_TEMPLATES`), `utils/purchase-request-signature-cells.ts:56-72` (`resolvePrintSignatureCells`), thanh chọn ở `pages/purchase-request-print-page.tsx:569` | Bộ ô do máy chủ quyết (`purchase_request/print_signature_cells.py`), giao diện chỉ áp chế độ. Nhập chéo phân hệ đã có tiền lệ (`inventory/components/stock-doc-line-dialog.tsx:14`) |

### 9.2 Phải thêm

| Chỗ | Thêm gì |
|---|---|
| `backend/app/modules/stock/approval_bridge.py` (mới) | `ENTITY = "stock_doc"`; `entity_context(doc)` (`company_id`, `doc_type`, `transfer_kind`, `reason_code`, `warehouse_id`, `dest_warehouse_id`, `source_type`, tổng tiền nếu muốn rẽ theo tiền); `start_review(db, doc, user)`; `register(...)` bốn kết cục không đổi trạng thái phiếu (D4); `register_subject`; `register_reader` (D5); nạp tệp này lúc khởi động như các bridge khác |
| `approval/task_notification.py:54` `ENTITY_LINKS` | Dòng `"stock_doc": "/inventory/docs/{id}"` (đúng đường v2). Thiếu thì chuông bấm không đi đâu (chú thích ngay tại chỗ) |
| `stock/print_signature_cells.py` (mới) hoặc trong `doc_service.serialize_doc` | Dựng năm ô `{key, role, name, signature, signed_at}` ở máy chủ như `purchase_request/print_signature_cells.py` |
| `frontend-v2/src/modules/approval/helpers/entity-link.ts:10-37` | `ENTITY_LABELS.stock_doc`, `ENTITY_ROUTES.stock_doc` |
| `frontend-v2/src/modules/approval/hooks/use-approvals.ts:261` | Khóa truy vấn của kho để duyệt xong thì màn phiếu nạp lại |
| `frontend-v2/src/modules/approval/config/condition-fields.ts:119` | `CONDITION_FIELDS_BY_ENTITY.stock_doc` (loại phiếu, loại chuyển, loại nhập xuất, kho) và `APPROVER_FIELDS_BY_ENTITY` nếu dùng cách *lấy từ ô trên phiếu*; phải khớp `entity_context` (chú thích ở `seal_request/approval_bridge.py:36`) |
| Màn chi tiết phiếu kho | Thẻ lịch sử duyệt; nút *Duyệt / Từ chối* dùng chung của thẻ |
| Trang in phiếu kho | Ô chọn ba mẫu; dời `PRINT_TEMPLATES` và `resolvePrintSignatureCells` sang `shared/` hoặc nhập thẳng từ procurement |

Không cần: bảng mới, migration, khóa quyền mới (cấu hình luồng đã gác bằng `approval_flow`), bảy sổ đăng ký quyền.

### 9.3 Điểm phải ghi rõ trong thiết kế

**D1 (N). YCMH không chạy trên bộ máy duyệt dùng chung.** Câu *như YCMH / nghỉ phép đang dùng* đúng với nghỉ phép, đặt xe, phòng họp, xin
dấu, văn bản; YCMH có bước duyệt riêng, ô ký lấy từ cột của phiếu (`purchase_request/serializer.py:249-270`, `_approval_signers`). Phần
dùng lại được từ YCMH chỉ là **cách dựng ô ở máy chủ và ba chế độ in ở giao diện**; nguồn tên ô kế toán, trưởng bộ phận phải đọc từ việc
duyệt (`ApprovalTask`) của phiên. Ghi đúng để người lập trình không đi tìm *bridge của YCMH*.

**D2 (N). Mở phiên ở đâu để không chặn hàng đi.** `instance_service.start` tự `db.commit()` (`instance_service.py:131`) và ném lỗi 400 khi
luồng chưa có bước hoặc đang có phiên (`:89`, `:98`). Gọi nó **bên trong** giao dịch xác nhận thì hoặc commit nửa chừng việc ghi sổ, hoặc làm
hỏng lần xác nhận. Thiết kế phải ghi: mở phiên **sau** khi giao dịch ghi sổ đã commit, **ngoài** vòng thử lại `ConcurrentWrite`, bọc
`try/except` và chỉ ghi log; hỏng thì màn phiếu có nút *Gửi kiểm duyệt lại*. Không mở phiên cho phiếu hủy (`reverses_doc_id` khác trống) và
cho phiếu máy lập từ ĐMH nếu không muốn (điều kiện trên `source_type` trong bối cảnh).

**D3 (N). Phiên gắn vào phiếu nào của một chuyến.** Một chuyến có phiếu gửi, một hay nhiều phiếu nhận, có khi phiếu hao hụt. Mỗi phiếu một
phiên thì kế toán duyệt hai, ba lần cho một chuyến, và tờ nhập không biết lấy ô kế toán từ phiên nào. Gợi ý: phiên gắn vào **phiếu gửi** (một
chuyến một phiên), mở khi chuyến **xong** (nhận đủ hoặc đã xử lý hết phần thiếu) để kế toán xem cả hao hụt; cả hai tờ in lấy ô kế toán,
trưởng bộ phận từ phiên đó. Phiếu một bước (nhập, xuất, điều chỉnh, chuyển hủy) mỗi phiếu một phiên. Đây là điểm tự quyết; ghi vào mục 15.

**D4 (N). Kết cục duyệt không đổi trạng thái phiếu; hủy phiếu phải đóng phiên.** Phiếu đã xác nhận rồi mới vào duyệt, nên bốn hàm kết cục
không được đổi `status`, không đổi sổ. Phải nói rõ: *Từ chối* = báo người lập và Quản lý kho (họ tự hủy hoặc lập phiếu điều chỉnh); *Trả
lại* không có nghĩa với phiếu đã xác nhận (không sửa được), coi như từ chối hoặc ẩn nút. Khi phiếu bị hủy (hoặc phiếu gửi bị hủy), phiên
đang chạy phải đóng theo, như `leave/approval_bridge.py:98-148` (`withdraw_running_approval`, `cancel_request`); không thì kế toán vẫn nhận
việc duyệt một phiếu đã hủy.

**D5 (N). Phải khai hàm kiểm quyền đọc, không thì lộ phiếu.** `entity_hooks.can_read` (`entity_hooks.py:130-145`) trả **True** khi loại
chứng từ chưa khai hàm đọc. Đường `/of/stock_doc/{id}` mở cho mọi người đăng nhập (`instance_controller.py:184-215`), nên ai gõ số id cũng
đọc được số phiếu, tên luồng, người duyệt, ý kiến. Hàm đọc dùng `scope_guard.load_scoped_doc(..., "read")`. Thêm ngoại lệ: người đang được
giao việc duyệt phiếu đó được đọc phiếu (trưởng bộ phận sản xuất có thể không có `stock_doc.read`), tiền vẫn che theo `stock_value` như
`serialize_doc` đang làm.

**D6 (N). Chọn người duyệt cho đúng công ty.** Cách *theo vai trò* (`approver_resolver.py:125-148`) lấy mọi người có vai trò, **không lọc
công ty**: khai *kế toán kho* theo vai trò thì kế toán của mọi công ty cùng nhận việc. Cách *người có quyền duyệt* (kiểu 9) chỉ mở cho năm
loại chứng từ (`permission_approvers.py:48-56`) và trả người giữ `stock_doc.approve`, tức thủ kho, Quản lý, không phải kế toán. Cách dùng
được: luồng riêng từng pháp nhân (`company_id` trên luồng) với người cụ thể; trưởng bộ phận = *trưởng bộ phận của người nộp* (người nộp =
người bấm xác nhận, phải đổi id người dùng sang id nhân sự). Phiếu do máy lập không có người nộp nên bước trưởng bộ phận rỗng, rơi vào
*không có người duyệt* (mặc định dừng phiên và báo quản trị): ghi luật cho ca này (người dự phòng của bước).

**D7 (N). Lượng việc và thông báo.** Kho có hàng chục phiếu mỗi ngày; mỗi phiếu một việc, một chuông (và thư nếu khai `register_task_mailer`)
cho kế toán. Bộ máy không có duyệt nhiều phiếu một lần (chỉ có bàn giao, `instance_controller.py:217`). Gợi ý: chỉ bật luồng cho loại
phiếu cần (điều kiện luồng), không khai thư cho `stock_doc`, dùng `register_task_notify_filter` nếu chỉ muốn báo một người; thêm màn *Phiếu
chờ kế toán xem* có chọn nhiều và nút *Duyệt các phiếu đã chọn* (một đường mới gọi `action_service.approve` từng phiếu). Nếu không làm thì
ghi rõ là việc sau, và ô kế toán sẽ trống trên đa số tờ in.

**D8 (N). Ô in nào lấy bước duyệt nào.** Bước duyệt không có mã, tên bước người quản trị gõ tự do, thứ tự sửa được. Cần một luật cố định:
ví dụ ô *Kế toán* = việc đã duyệt cuối cùng của bước có vai *Kiểm tra* (`flow_model.py:20`, `ROLE_CHECK`), ô *Trưởng bộ phận* = của bước có
vai *Phê duyệt* (`ROLE_APPROVE`). Đọc theo ảnh luồng lưu trong phiên (`flow_snapshot`), nên sửa luồng sau không đổi tờ đã duyệt. Bước chỉ
nhận thông báo (`NODE_CC`) không lên ô. Chưa duyệt thì ô trống để ký tay (đúng yêu cầu).

### 9.4 Gợi ý

**D9 (G). Ba chế độ in trên phiếu kho.** Ở YCMH, *Không chữ ký* và *Mẫu thuế* cùng xóa tên và ảnh ở ô (`resolvePrintSignatureCells`,
`blank = taxMode || !showSignature`); khác nhau ở chỗ *Mẫu thuế* xóa thêm các dòng thông tin người đề xuất. Phiếu kho không có các dòng đó,
nên hai mẫu sẽ in ra **giống hệt**. Thiết kế phải nói *Mẫu thuế* của phiếu kho xóa thêm gì (ví dụ giờ xác nhận, ghi chú nội bộ, cột lô), hoặc
chỉ giữ hai mẫu. Công tắc *In giá* vẫn riêng, không gộp vào ba mẫu. Ô thủ kho in kèm giờ (`posted_at`), như yêu cầu.

**D10 (G). Ca người bấm không phải thủ kho.** Quản lý kho nhận thay (N10, C4) thì ô *Thủ kho nhập* in tên Quản lý; Điều phối không xác nhận
được nên không rơi vào ô. Ghi một câu để phòng không hỏi lại. Phiếu một bước (nhập từ ĐMH, chuyển hủy) chỉ có một thủ kho: ô kia để trống
hay in cùng người; nên ghi theo từng mẫu ở mục 12.5.

**Rủi ro còn lại:** (1) nếu mở phiên lúc xác nhận mà luồng hỏng, kế toán không biết có phiếu chưa vào duyệt; cần danh sách *phiếu chưa có
phiên* cho quản trị. (2) Dữ liệu cũ: phiếu đã xác nhận trước khi bật luồng không có phiên, ô trống, đúng như ký tay; không cần chạy bù.
(3) Lượng việc treo (D7) làm *Việc chờ duyệt* của kế toán dài; nên bật thử ở một loại phiếu trước.
