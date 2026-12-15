# RÀ SOÁT ĐỘC LẬP PHASE-02 LƯỢT 2: BẢN 0.2 (CHUYỂN HAI BƯỚC, CHUYỂN HỦY, DUYỆT, MẪU IN)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 2.0 | 15/12/2026 | agent rà độc lập | Hiệu lực. Bản 1.0: lượt 2 trên phase-02 bản 0.2 (NHẬN KÈM SỬA). Bản 2.0: thêm lượt 3 trên bản 0.3 ở [mục 8](#8-lượt-3-đối-chiếu-bản-03) (NHẬN KÈM SỬA nhỏ: giao lập trình được ngay, một mục N mới ghi thêm vào thiết kế, không cần rà lại) | bao-CR-810 |

Tệp được rà: [phase-02-chuyen-hai-buoc-va-mau-in.md](../phase-02-chuyen-hai-buoc-va-mau-in.md) bản 0.2 và
[mockup-mau-in-phieu-kho.html](../mockup-mau-in-phieu-kho.html) bản 0.2. Lượt 1: [ra-soat-phase-02.md](ra-soat-phase-02.md).
Đối chiếu với mã nhánh `erp-v2` ở cây làm việc (HEAD `e4e3eed4f`, sau commit `4b56393b3` của bản 0.2). Không sửa mã, không sửa thiết
kế, không chạy gì trên DB.

**Kết luận: NHẬN KÈM SỬA.** Bốn mục C của lượt 1 đã được sửa đúng hướng; mười hai mục N đều có chỗ sửa. Bản 0.2 còn **2 mục C mới**
phải sửa trong tệp phase-02 trước khi giao phần A và B: (C-a) tiền đi lạc khi dòng ra có số tiền cố định làm dòng tồn về 0, gồm ca hủy
phiếu gửi đã có điều chỉnh giá trị; (C-b) rút phiên duyệt khi hủy phiếu bằng `action_service.withdraw` sẽ chặn chính việc hủy. Chín mục N
sửa cùng lượt; mục G tùy người viết. Sửa xong không cần lượt rà thứ ba cho toàn tệp, chỉ cần người rà soát lại đúng các chỗ C, N.

## Mục lục

1. [Đối chiếu từng mục của lượt 1](#1-đối-chiếu-từng-mục-của-lượt-1)
2. [Mức C mới](#2-mức-c-mới)
3. [Mức N mới](#3-mức-n-mới)
4. [Mức G](#4-mức-g)
5. [Phần mới của bản 0.2: kết quả đối chiếu với mã](#5-phần-mới-của-bản-02-kết-quả-đối-chiếu-với-mã)
6. [Góc người dùng](#6-góc-người-dùng)
7. [Chia việc mục 14](#7-chia-việc-mục-14)
8. [Lượt 3: đối chiếu bản 0.3](#8-lượt-3-đối-chiếu-bản-03)

## 1. Đối chiếu từng mục của lượt 1

| Mã | Chỗ sửa ở 0.2 | Kết quả | Ghi chú |
|---|---|---|---|
| C1 | 5.5, 9, 14 A, 16 điểm 9 | **Giải quyết, còn một lỗ** | Ý đúng: dòng ra của phiếu hủy lấy `amount` gốc. Nhưng dòng ra có số cố định mà làm dòng tồn về 0 thì đoạn *không để sót tiền lẻ* của `_simulate` kéo nốt phần dư ra mà bên nhận không nhận (C-a) |
| C2 | 4, 5.3, 5.6, 6, 10 | Giải quyết | `_cancel_once` đã chỉ giành phiếu có `reverses_doc_id` trống (`posting_service.py:721-723`); `transit_service._posted` đã loại phiếu hủy (`:50-51`); 0.2 đưa điều kiện vào mọi định nghĩa |
| C3 | 5.6 luật 23, 6 (thứ tự đường nhận, đường hủy) | Giải quyết | Đường hủy đã commit trước rồi câu đầu là UPDATE giành phiếu (`controller.py:451-455`, `posting_service.py:721`), nên đếm phiếu nhận sau khi giành là thấy dữ liệu mới. Gợi ý gọn hơn cho luật 23 ở `/confirm` ở G4 |
| C4 | 2, 3.5, 5.4, 5.6, 7.1, 10, 16 điểm 10 | Giải quyết | Đúng với mã: `scope_guard.py:57-67` trả kho nhận khi kho đi thuộc kho hệ thống; phiếu Kho cảng giữ một bước nên kho nhận là kho đến thật; chuông chờ xác nhận lọc theo luật xác nhận cũng ra đúng thủ kho kho đến. Còn một câu sót ở mục 8 (G3) |
| N1 | 5.6 luật 33, 34 | Giải quyết | |
| N2 | 4, 5.5, 5.6 | **Giải quyết một phần** | Nạp tồn, điều chỉnh số lượng: đủ. Điều chỉnh chỉ đổi giá trị trỏ dòng gửi: tỷ lệ vào tồn / vào chi phí của `_simulate` sai khi dòng tồn có chuyến khác (N-b); hủy phiếu gửi đã có điều chỉnh làm mất tiền (C-a) |
| N3 | 5.4, 5.5, 6, 18 dòng 8 | Giải quyết | Chữ *như đang từ chối phiếu mã 2, 3* dễ đọc nhầm (G1); thứ tự ưu tiên của hai điều kiện `fixed_amount` cần ghi (G2) |
| N4 | 5.1, 6 bước 1, 7.1 | Giải quyết | `StockSourceType.STOCK_DOC` = 7 có sẵn (`stock_codes.py:89`); `KEEPER_WAREHOUSE_COLUMNS` gồm `dest_warehouse_id` (`warehouse_rules.py:335`) |
| N5 | 3.5, 5.6 luật 34, 7.1, 16 điểm 13 | Giải quyết | |
| N6 | 3.2, 7.1, 14 A | Giải quyết | |
| N7 | 3.3, 5.2, 6, 8, 13.6, bản phác | Giải quyết | Hai ô *Nhận dùng được*, *Nhận lỗi*; ví dụ *5 lỗi, 15 mất* làm được trong một lần nhận |
| N8 | 11.1, 16 điểm 32 | Chấp nhận quyết định A1 | Giữ điền sẵn hết tồn, bù bằng tổng số lượng, tổng giá trị, nhãn *Hủy hết tồn* và bước xác nhận. Ghi đủ trong điểm tự quyết |
| N9 | 3.2, 3.3, 13.6, 16 điểm 23 | Giải quyết | Bản đi đường và bản lưu, máy tự chọn theo dữ liệu |
| N10 | 3.5, 7.1, 16 điểm 14 | Giải quyết | |
| N11 | 5.3 | Giải quyết | Còn ca phiếu nháp cũ đi ra khỏi Đang vận chuyển (G9) |
| N12 | 2, 11.4, 11.6, 13.7, 15, 18 | Giải quyết | |
| D1, D3, D6 đến D10 | 12, 13 | Giải quyết | `fallback_employee_id` có trên bước (`flow_model.py:202`); vai `ROLE_CHECK`, `ROLE_APPROVE` có (`flow_model.py:20-21`) |
| D2 | 6, 12.3 | Giải quyết | |
| D4 | 9, 12.4 | **Chưa đúng** | Cách rút phiên theo nghỉ phép không dùng được cho phiếu kho (C-b); *ẩn Trả lại* chưa có chỗ trong mã (N-e) |
| D5 | 12.6 | **Giải quyết một phần** | Hàm đọc của phân hệ Duyệt đúng; nhưng người duyệt không có `stock_doc.read` vẫn không mở được phiếu (N-f) |

## 2. Mức C mới

### C-a. Dòng ra có số tiền cố định làm dòng tồn về 0: phần dư bị kéo ra mà bên nhận không nhận

- **Chỗ trong thiết kế:** mục 5.5 gạch 1, 2, 3 (dòng nhận lấy theo tỷ lệ dòng gửi; dòng ra của phiếu hủy lấy đúng `amount` gốc, *chặn trên*
  bằng giá trị đang có); mục 4 *giá trị còn lại của một dòng gửi* (cộng điều chỉnh giá trị trỏ dòng gửi); mục 9 dòng *Phiếu gửi*.
- **Chỗ trong mã:** `backend/app/modules/stock/posting_service.py:355-357` (bên giao của phiếu chuyển ghi `transfer_amount[line.id]` **trước**
  bước dưới), `:410-413` (tồn về 0 mà giá trị khác 0 thì `amount -= new_value`: dòng ra lấy thêm phần dư), `:367-370` (bên nhận lấy
  `transfer_amount` đã ghi trước đó). Hôm nay không lộ vì dòng ra lấy `_out_amount`, mà `_out_amount` đưa tồn về 0 thì đã lấy hết giá trị
  (`:273-274`). Số tiền cố định là cái mới của 0.2 nên lần đầu đi vào nhánh này.
- **Lý do:** khi dòng ra có số cố định nhỏ hơn giá trị đang có mà lại lấy hết số lượng, sổ ghi dòng ra lớn hơn dòng vào: Kho tổng mất tiền
  không có chứng từ nào giải thích, trái luật *chuyển giữ nguyên giá trị* (`:368-369`).
- **Ví dụ số:** Đang vận chuyển chỉ có PC20140: 1.000 vỏ chai, 2.000.000 đ. Kế toán ghi phiếu điều chỉnh giá trị 300.000 đ cước trỏ dòng
  gửi (đúng lối mục 5.6 luật 23 cho phép): dòng tồn 1.000 cái, 2.300.000 đ. Xe chưa chạy thì phát hiện gửi nhầm, hủy PC20140 (mục 9 cho
  phép vì chưa có phiếu nhận). Dòng ra lấy cố định 2.000.000 đ, tồn về 0 còn 300.000 đ, nhánh `:411` đổi dòng ra thành 2.300.000 đ;
  *DEGOCT › Bao bì* nhận 2.000.000 đ. Kho tổng hụt 300.000 đ, không dòng chi phí nào ghi. Cùng lỗi ở lần nhận cuối của một chuyến khi dòng
  tồn còn tiền lẻ của chuyến khác đã đóng (làm tròn, dữ liệu một bước cũ).
- **Cách sửa gợi ý:** ghi vào mục 5.5 một luật: *dòng ra có số tiền cố định mà làm dòng tồn về 0 thì lấy hết giá trị đang có, và bên nhận
  nhận đúng số cuối cùng đó* (trong mã: ghi `transfer_amount` sau bước `:411`, không trước). Thêm vào mục 9: hủy phiếu gửi mà còn phiếu
  điều chỉnh giá trị đã xác nhận trỏ dòng gửi thì **chặn**, câu *Phiếu gửi đã có điều chỉnh giá trị PDxxxx; hủy điều chỉnh trước* (hoặc cho
  phiếu hủy cộng cả phần điều chỉnh vào số cố định; chọn một, ghi điểm tự quyết). Tiêu chí xong phần A thêm bài: dòng tồn chỉ có một chuyến,
  có điều chỉnh giá trị, hủy phiếu gửi; và bài lần nhận cuối khi dòng tồn có tiền lẻ: tổng `amount` hai bên của mỗi phiếu chuyển bằng nhau.

### C-b. Rút phiên duyệt khi hủy phiếu: cách của nghỉ phép sẽ chặn việc hủy

- **Chỗ trong thiết kế:** mục 12.4 dòng *Phiếu bị hủy ... Rút phiên đang chạy như `leave/approval_bridge.withdraw_running_approval`*, mục 9
  dòng *Phiếu nhận ... phiên duyệt của chuyến (nếu đã mở) bị rút*, mục 6 dòng `/cancel` *rút phiên duyệt đang chạy*, mục 14 phần B
  *hủy phiếu rút phiên*.
- **Chỗ trong mã:** `backend/app/modules/approval/action_service.py:241-248`: `withdraw` chỉ cho **người trình** (403 *Chỉ người trình duyệt
  mới rút lại được*) và chỉ khi **chưa ai duyệt** (400 *Đã có người duyệt nên không rút lại được*). `leave/approval_bridge.py:98-147` dùng
  đúng hàm đó và để lỗi bay lên (cố ý, vì với đơn nghỉ người hủy là người nộp).
- **Lý do:** với phiếu kho, người trình là người bấm xác nhận / người bấm nhận lần cuối (mục 12.3), còn người hủy là quản lý kho (thủ kho
  không có `stock_doc.cancel`, mục 7.3). Làm theo chữ của thiết kế thì: (1) quản lý kho hủy phiếu đang có phiên là nhận 403, phiếu không hủy
  được; hoặc nếu bọc `try/except` thì phiên vẫn chạy và kế toán vẫn duyệt một phiếu đã hủy; (2) kế toán đã duyệt bước *Kiểm tra* rồi thì
  không ai rút được nữa; (3) phiên đã duyệt xong mà chuyến mở lại (hủy phiếu nhận), thiết kế không nói gì: bản in vẫn in tên, ảnh chữ ký
  kế toán, trưởng bộ phận của dữ liệu cũ. Trái nguyên tắc *duyệt không chặn hàng đi* ở mục 12.1.
- **Cách sửa gợi ý:** ghi trong mục 12.4: hủy phiếu (và mở lại chuyến) đóng phiên bằng một hàm **của hệ thống**, không phải `withdraw` của
  người nộp: hủy các việc đang chờ (`action_service._cancel_pending_tasks`), ghi dấu vết *Phiếu kho đã hủy: PCxxxx, lý do ...*, đặt trạng
  thái phiên kết thúc (dùng mã rút hoặc thêm một mã *đóng theo chứng từ*), không đòi người trình, cho cả khi đã có người ký; chạy **sau**
  khi giao dịch hủy phiếu đã commit, lỗi chỉ ghi log (như mở phiên ở 12.3). Phiên đã **duyệt xong** của chuyến bị mở lại: giữ nguyên dấu
  vết, khối `review` báo *dữ liệu đã đổi sau khi duyệt*, bản in lấy phiên **mới nhất** và để trống ô kế toán, trưởng bộ phận khi phiên mới
  nhất chưa duyệt xong. Hàm đóng phiên đặt ở phân hệ Duyệt (đổi lõi một chỗ, có bài kiểm), ghi vào mục 12.7 và phần B.

## 3. Mức N mới

### N-a. `expected_transfer_kind` phải tự biết mã 3, 4, không phải một hàm thứ hai chạy cạnh

- **Thiết kế:** mục 5.4 (*`route_via_transit` gọi cạnh `apply_transfer_kind`*), 5.6 luật 32 (*miễn mã 3, 4 khỏi câu chỉ dùng giữa hai kho con*).
- **Mã:** `doc_service.py:317, 362` (mỗi lần tạo, sửa nháp đều chạy `apply_transfer_kind`), `:413-424` (`expected_transfer_kind` trả 0 cho mọi
  cặp khác kho vật lý), `rules.py:499-501` (luật 32 còn câu thứ ba: `transfer_kind` khác `expected_transfer_kind` là chặn).
- **Lý do:** gọi `route_via_transit` trước thì `apply_transfer_kind` đặt lại mã 3 thành 0; gọi sau thì lúc xác nhận câu thứ ba của luật 32
  vẫn chặn mọi phiếu gửi (*lưu lại phiếu để máy xếp lại*), vì miễn ở 0.2 chỉ nói tới câu thứ nhất (`:494-495`).
- **Sửa:** ghi rõ: `expected_transfer_kind` là **một chỗ duy nhất** trả 0, 1, 2, 3, 4 (kho nhận là kho con Đang vận chuyển, kho đi là kho
  vật lý thường thì 3; kho đi là kho con Đang vận chuyển thì 4); `route_via_transit` chỉ đặt kho (`to_warehouse_id`, `dest_warehouse_id`)
  rồi để `apply_transfer_kind` xếp mã. Luật 32 khi đó không cần miễn riêng câu thứ ba.

### N-b. Phiếu điều chỉnh giá trị trỏ dòng gửi: tỷ lệ vào tồn / vào chi phí sai khi dòng tồn có chuyến khác

- **Thiết kế:** mục 5.6 luật 23 (*phiếu điều chỉnh chỉ đổi giá trị: được, mỗi dòng có `ref_line_id` trỏ dòng gửi còn hàng*), mục 4 *giá
  trị còn lại của một dòng gửi*, mục 5.6 luật 18 (sửa).
- **Mã:** `posting_service.py:395-406`: phần vào tồn = tổng × `min(1, tồn của dòng tồn ÷ số của dòng gốc)`, phần còn lại vào chi phí
  (`expense`). Dòng tồn ở Đang vận chuyển là chung của mọi chuyến cùng khóa.
- **Ví dụ số:** PC20140 gửi 1.000, đã nhận 980, còn 20; dòng tồn còn có PC20135 500 cái (tổng 520). Ghi 300.000 đ cước trỏ dòng gửi
  PC20140: tỷ lệ = 520 ÷ 1.000 = 0,52, nên 156.000 đ vào tồn, 144.000 đ vào chi phí. Đúng ra chỉ 20 ÷ 1.000 = 6.000 đ còn trên đường (hoặc
  cả 300.000 đ thuộc chuyến nếu kế toán muốn dồn vào lần nhận cuối). 156.000 đ vào dòng tồn chung rồi đi theo lần nhận cuối của PC20140,
  hàng 20 cái mang 7.800 đ / cái.
- **Sửa:** ghi vào mục 5.5 công thức riêng cho điều chỉnh giá trị trỏ dòng gửi: tỷ lệ = *số còn phải nhận của dòng gửi ÷ số gửi*; phần đã
  nhận vào chi phí (hoặc chặn điều chỉnh khi dòng gửi đã nhận một phần, cho gọn: chỉ cho khi chưa nhận lần nào). *Giá trị còn lại của dòng
  gửi* cộng phần **vào tồn** (`amount` của dòng điều chỉnh sau khi xác nhận, `_write` ở `:574-581`), không cộng tổng.

### N-c. Luật 21 cho chuyển hủy xét theo mã loại `CHUYEN_HUY` thì phiếu vào Hủy lập tay bằng loại khác lọt

- **Thiết kế:** mục 5.6 luật 21 (sửa), 16 điểm 33, 11.5 (cổng `stock_scrap` xét theo **kho nhận là kho con Hủy** để phiếu cũ cũng qua).
- **Mã:** `rules.py:433` (`needs_checker` theo loại phiếu điều chỉnh hoặc mã loại `XUAT_HUY`). Phiếu chuyển lập ở biểu mẫu vào kho con Hủy
  có thể chọn *Phát hiện lỗi* (`PHAT_HIEN_LOI`, `reason_seed.py:44`) hay *Chuyển kho*.
- **Lý do:** cùng một việc (đưa hàng vào Hủy, khó lùi) mà cổng hủy xét theo kho, cổng người xác nhận xét theo mã loại: thủ kho lập tay phiếu
  vào Hủy với loại khác rồi tự xác nhận được.
- **Sửa:** luật 21 thêm điều kiện *phiếu chuyển có kho nhận là kho con Hủy* (cùng điều kiện với 11.5), không theo mã loại. `CHUYEN_HUY` vẫn
  là loại mặc định của đường `scrap-draft`.

### N-d. `stock_scrap` không nằm trong `_SYS_ENTITIES` thì Quản lý thu mua tự có quyền hủy phiếu chuyển hủy

- **Thiết kế:** mục 11.5 (*Seed: thêm vào vai Quản lý sản xuất ... Mã không viết tên vai*), 16 điểm 36.
- **Mã:** `backend/app/seed.py:298` (`_PUR_MANAGER_PERMS` = mọi entity trừ `_SYS_ENTITIES`, đủ hành động, phạm vi `all`), `:217-297` (khóa Kho
  hiện cố ý **không** nằm trong `_SYS_ENTITIES`, `test_pham_vi_khai_du_b07.py:217-218`).
- **Lý do:** khai `stock_scrap` như ba khóa Kho cũ thì vai *Quản lý thu mua* (`pur_manager`) tự nhận `stock_scrap.cancel` toàn hệ ở seed local
  và khi chạy `SEED_FORCE_SYNC` trên prod. Trái quyết định của chủ dự án 15/12 (*chỉ quản lý kho hủy được*).
- **Sửa:** ghi vào 11.5: thêm `stock_scrap` vào `_SYS_ENTITIES` (kèm chú thích như các khóa nhạy cảm khác); bài kiểm vai trong tiêu chí A2
  thêm câu *`pur_manager` không có `stock_scrap`*.

### N-e. Từ chối, Trả lại: thẻ lịch sử duyệt không có nút; hộp duyệt chung luôn có *Trả lại* và câu hậu quả sai với phiếu kho

- **Thiết kế:** mục 12.4 (*Trả lại: ẩn nút này với `stock_doc`*; *Từ chối: không đổi phiếu, chỉ báo*), 12.5 (*nút Duyệt / Từ chối của thẻ hiện
  với người được giao việc*), bản phác dòng 551-557.
- **Mã:** `frontend-v2/src/modules/approval/components/approval-trail-card.tsx:61-90, 221-236` (thẻ nhận `instanceId`, chỉ có nút *In*; không
  có nút duyệt). Nút duyệt nằm ở hộp chung `approval-action-dialog.tsx:64-90` với bốn thẻ cố định, có *Trả lại* (*Phiếu còn sống, người nộp sửa
  rồi gửi lại*) và *Từ chối* (*Phiếu dừng hẳn, phải làm phiếu mới*); hộp này dùng ở hộp việc chờ duyệt và màn văn bản. Máy chủ
  `instance_controller.py:300` cho `send_back` với mọi loại chứng từ.
- **Lý do:** người lập trình phần C sẽ không tìm thấy *nút của thẻ*; ẩn *Trả lại* phải sửa hộp dùng chung và chặn ở máy chủ, không thì kế
  toán vẫn trả lại được từ hộp việc chờ duyệt, phiên chuyển *Trả lại* mà phiếu kho không có đường *gửi lại*. Câu *phải làm phiếu mới* làm kế
  toán tưởng từ chối là hủy phiếu kho.
- **Sửa:** ghi vào 12.4, 12.7: (1) máy chủ chặn `send_back` cho `stock_doc` (một tập entity không có *Trả lại* trong phân hệ Duyệt, hoặc
  `on_returned` của cầu nối ném `HookVeto`); (2) hộp duyệt chung nhận danh sách thẻ theo entity (`stock_doc`: Duyệt, Từ chối, Ghi ý kiến) và
  câu hậu quả của *Từ chối* theo entity (*Phiếu kho giữ nguyên; người lập và quản lý kho được báo*); (3) màn chi tiết phiếu kho tự đặt nút
  *Duyệt / Từ chối* mở hộp đó khi người xem có việc đang chờ, như `document-approval-tab.tsx:318`; thẻ gắn `hidePrint` (phiếu kho có bản in
  riêng). Sửa câu 12.5 và bản phác cho khớp.

### N-f. Người duyệt không có `stock_doc.read` không mở được phiếu

- **Thiết kế:** mục 12.6 gạch 1 (*người đang được giao việc duyệt phiếu đó được đọc phiếu dù không có `stock_doc.read`*), 12.7 dòng
  `ENTITY_LINKS` (`/inventory/docs/{id}`).
- **Mã:** `controller.py:221-229` (`GET /docs/{id}` gác `require("stock_doc", "read")` trước khi tới phạm vi), đường in mới cũng gác
  `stock_doc.print`. Hàm đọc của phân hệ Duyệt (`entity_hooks.can_read`) chỉ mở thẻ lịch sử, không mở phiếu.
- **Lý do:** trưởng bộ phận sản xuất (vai không thuộc Kho) bấm chuông *việc chờ duyệt* là vào màn phiếu và nhận lỗi quyền; duyệt mà không
  thấy phiếu. Nghỉ phép đã gặp đúng ca này và nới `_get_or_404` (`.claude/rules/hr-leave.md`, mục *Duyệt NGAY trong màn Nghỉ phép*).
- **Sửa:** chọn một, ghi vào 12.6: (a) luật cấu hình: người được khai vào bước duyệt phải có `stock_doc.read`, `stock_doc.print` phạm vi công
  ty (bài HDSD ghi; gọn, không đổi mã gác); hoặc (b) nới `GET /docs/{id}` và `GET /docs/{id}/print` cho người đang có việc chờ trên phiếu
  (bỏ `require` khỏi route, kiểm bên trong), cộng gác route giao diện. Gợi ý (a) cho đợt này.

### N-g. Đường trang in lệch khuôn `/print/...` và bài canh NF-20

- **Thiết kế:** mục 13.9 (*Trang `/inventory/docs/:id/print`*), 13.1 dòng *Gác quyền trang*.
- **Mã:** mọi trang in đứng ngoài `ModuleLayout` có đường `/print/...` (`frontend-v2/src/shared/constants/app-routes.ts:76-127`);
  `app/router/print-route-guard.test.tsx:49-58` gom đường `/print/` trong `appRoutes` và đòi khớp hai chiều với `PRINT_ROUTE_ACCESS`.
- **Lý do:** đường `/inventory/docs/:id/print` nằm trong cây route của phân hệ (bọc `ModuleLayout`, khác ý *đứng ngoài*), bài canh không gom
  được nên dòng khai ở `PRINT_ROUTE_ACCESS` thành *khai thừa* và đỏ.
- **Sửa:** `appRoutes.inventory.stockDocPrint = (id) => /print/stock-doc/${id}`, khai `PRINT_ROUTE_ACCESS` `{entity: 'stock_doc', action: 'print'}`.

### N-h. Thủ kho kho đi không sửa được số thực xuất trên phiếu do Điều phối lập

- **Thiết kế:** mục 3.1 (Điều phối lập), 3.2 (thủ kho A chỉ *Xác nhận xuất*), 7.3 (vai thủ kho có `stock_doc.write` phạm vi của mình), 13.6
  tờ 1 có hai cột *SL yêu cầu* và **SL thực xuất**.
- **Mã:** `scope_guard.py:29, 74-75`: grant *của mình* chỉ sửa, xóa, hủy được **phiếu chính mình lập**.
- **Lý do:** lúc bốc hàng số thực xuất khác số đề nghị là việc thường ngày; thủ kho A không sửa được dòng, phải gọi Điều phối sửa hoặc xác
  nhận sai số. Cột *SL thực xuất* khác *SL yêu cầu* gần như không bao giờ xảy ra.
- **Sửa:** chọn một, ghi vào 3.2, 7.1 và điểm tự quyết: (a) thủ kho kho đi được sửa **số lượng dòng** (`qty`, giữ `qty_requested`) của phiếu
  nháp ở kho mình (một ngoại lệ hẹp trong `_check_own_rule` cho `write`); hoặc (b) hộp *Xác nhận xuất* có cột *Thực xuất* điền sẵn bằng số
  yêu cầu, sửa được, máy ghi vào `qty` ngay trong giao dịch xác nhận. Cách (b) vẫn ba bước và không mở quyền sửa đầu phiếu.

### N-i. Chia việc chưa đủ cho ba người song song

Xem mục 7.

## 4. Mức G

| # | Chỗ thiết kế | Chỗ mã | Gợi ý |
|---|---|---|---|
| G1 | 5.4 *như đang từ chối phiếu mã 2, 3* | `doc_service.py:273-276` | Đó là `po_sync_mode` 2, 3, không phải `transfer_kind`. Viết rõ để khỏi lẫn với *mã 3, 4* của tệp |
| G2 | 5.5 gạch 3 (hai điều kiện đặt `fixed_amount`) | `posting_service.py:761` | Phiếu hủy phiếu gửi có dòng `ref_line_id` = dòng gửi và đi ra khỏi Đang vận chuyển, nên trúng cả hai điều kiện. Ghi: phiếu hủy xét trước (số gốc), rồi mới tới công thức tỷ lệ |
| G3 | 8 gạch 2 *hàng chờ kiểm (ví dụ từ Kho cảng › Chờ thông quan gửi tiếp)* | | Kho cảng nay một bước, không qua hộp nhận; đổi ví dụ sang hàng tình trạng Chờ kiểm gửi giữa hai kho vật lý thường |
| G4 | 5.6 luật 23 *khi `lock=True`, tổng đã nhận đọc có khóa* | | Gọn hơn và cùng một chỗ khóa với đường nhận: luật 23 ở `/confirm` khóa **đầu phiếu gửi** (`FOR UPDATE`) rồi mới đếm. Sau N3 chỉ còn phiếu điều chỉnh giá trị đi lối này |
| G5 | 13.1 dòng *Ba chế độ*, 16 điểm 22, 27 | `procurement/utils/purchase-request-print-template.ts:8-13, 23-26, 41-46, 103` | Tệp có cả hai mẫu thu mua và `resolvePrintTemplate` đọc `ALL_PRINT_TEMPLATES`: chỉ dời ba mẫu chung và hàm giải mã của chúng, phần thu mua ở lại. Mã chế độ ở URL của YCMH là chuỗi (`normal-signed`, `tax`, tham số `mau`), còn 0.2 khai `StockPrintMode` số: chọn một. Tham số `mode` của `GET .../print` thừa vì máy chủ luôn gửi đủ (13.3 cuối) |
| G6 | 12.7 | `approval/task_notification.py:32-47`; `approval/flow_service.py:27`; `seed.py` `ROLE_DESCRIPTIONS` | Thêm `ENTITY_LABELS["stock_doc"]` phía máy chủ (bài canh `test_nghi_phep_thong_bao_duyet.py`), cầu nối kiểm công tắc `ApprovalSwitch` trước khi `start` (mặc định tắt), mô tả vai `stock_keeper` |
| G7 | 6 dòng `start-review` *Người lập, thủ kho, quản lý kho* | `seed.py:809-814` | Điều phối (người lập) không có `approve`; sửa cột *Ai bấm* |
| G8 | 13.5 *trong phiên của phiếu* | `instance_service.py:83-133` | Một phiếu có thể có nhiều phiên (mở lại chuyến, *Gửi kiểm duyệt lại*): ghi *phiên mới nhất* |
| G9 | 10, 5.3 bước 1 | | Phiếu nháp cũ đi ra khỏi Đang vận chuyển (nhãn 4 sau migration, không `ref_line_id`) không sửa được (5.4 chặn) và không xác nhận được (luật 23): ghi *chỉ xóa, rồi nhận bằng nút Nhận hàng*; migration in số phiếu loại này |
| G10 | 11.6 dòng *Quyền yếu hơn hôm nay*, 6 dòng `internal-move` | `scope_guard.py:86-106`, `controller.py:156-165` | Người không có `approve` thì `doc_scope_error` trả chuỗi rỗng, `_ensure_in_scope` ra câu chung, không ra câu 403 thiết kế ghi. Kiểm quyền `approve` trước, rồi mới kiểm phạm vi |
| G11 | 11.1, 16 điểm 33 | `rules.py:74-76` (ô cấu hình mặc định bật) | Thủ kho tự bấm *Chuyển hủy* thì không tự xác nhận được; bài HDSD ghi *người khác xác nhận (quản lý kho)* |
| G12 | 11.5 `SCOPE_FIELDS["stock_scrap"]` | | Chỉ có cột công ty: ghi *chỉ dùng phạm vi công ty / tất cả*, phạm vi của mình không có nghĩa |
| G13 | 12.4 | `action_service.py:225-264` | Người nộp (thủ kho) vẫn tự *Rút* được phiên khi chưa ai ký: ghi cho hay không, và *Gửi kiểm duyệt lại* sau khi rút |
| G14 | 14 tiêu chí *bài hai phiên đồng thời chạy trên MySQL* | `test/backend/test_cong_cu_san_pham_cr821_mysql.py:1-50` | Bộ kiểm chạy SQLite; ghi rõ khuôn: bài bật bằng biến môi trường, dựng DB tạm, hai phiên hai luồng, như bài CR-821 |

## 5. Phần mới của bản 0.2: kết quả đối chiếu với mã

| Phần | Kết quả | Mục |
|---|---|---|
| Vai `stock_keeper`: quyền, phạm vi | Đúng với mã: `own` trên `stock`, `stock_doc` đọc bảng gán thủ kho (`core/scoping.py:45, 771-783`), *kho mình* gồm kho vật lý và mọi kho con (`warehouse_rules.py:316-329`); `goods_receipt` `own` dùng bảng gán ở phân hệ nhận hàng (`goods_receipt/receiving_service.py:3, 59-73`). Thiếu: sửa số thực xuất (N-h) | 7.3 |
| Seed không ghi đè prod | Đúng: `seed_standard_roles` chỉ nạp quyền cho vai **mới** (`seed.py:972-1003`), `seed_prod.run` gọi nó (`seed_prod.py:81-89`); vai không tự gán ai. Thêm mô tả vai (G6) | 7.3 |
| Ba chế độ in, dời ô ký sang `shared/print` | Làm được. `PurchaseOrderPrintSignatureBox` chỉ hai chỗ dùng; `PRINT_TEMPLATES` cần tách phần thu mua (G5). Đường trang in sai khuôn (N-g) | 13.1, 13.3 |
| Luồng duyệt: cầu nối, mỗi chuyến một phiên, từ chối chỉ báo | `start` tự commit và cần id nhân sự người nộp (`instance_service.py:83-133`): thiết kế đã xếp đúng chỗ gọi. Hủy rút phiên sai (C-b); *Trả lại* chưa có chỗ ẩn (N-e); người duyệt không đọc được phiếu (N-f) | 12 |
| Thẻ lịch sử duyệt | Thẻ có sẵn nhận `instanceId`, `extraEvents`, `trailingEvents` (`approval-trail-card.tsx:61-90`): đủ để chèn *Các bước kho*; không có nút duyệt (N-e) | 12.5 |
| Kho cảng một bước | Đúng (mục 1, C4) | 3.5, 5.4 |
| Hai ô *Nhận dùng được* / *Nhận lỗi*, nút *Đủ như phiếu* | Đúng ý, vẫn ba bước; bản phác khớp | 3.3, 8 |
| Ra khỏi Lỗi bằng ghi nhận nội bộ | Đúng hướng; `XU_LY_XONG` có, cùng loại phiếu chuyển (`reason_seed.py:45`); câu báo 403 (G10) | 11.6 |
| `CHUYEN_HUY` vào luật 21 | Nên xét theo kho nhận Hủy (N-c) | 5.6 |
| Quyền `stock_scrap.cancel` | Bảy sổ liệt kê đủ theo skill *them-entity-moi*; thiếu `_SYS_ENTITIES` (N-d) | 11.5 |

## 6. Góc người dùng

| Vai | Việc hằng ngày | Nhận xét |
|---|---|---|
| Thủ kho kho đi | Mở phiếu, *Xác nhận xuất*, xác nhận trong hộp: ba bước | Đạt số bước, không thấy giá. Không sửa được số thực xuất khi khác số đề nghị (N-h) |
| Thủ kho kho đến | Bấm chuông, *Nhận hàng*, *Đủ như phiếu* hoặc gõ số, chọn cách cho phần thiếu, xác nhận: ba bước | Đạt. Chữ rõ (*Nhận dùng được*, *Nhận lỗi*, *Vẫn còn đang đi*, *Hao hụt*). Không thấy tồn và tiền kho đi: câu thiếu tồn ở Đang vận chuyển đã che theo `stock.read` (`scope_guard.py:225-227`) |
| Điều phối | Lập phiếu một ô *Kho đến*, theo dõi thẻ *Đang vận chuyển* | Gọn. Không bấm *Gửi kiểm duyệt lại* được (G7) |
| Kế toán | Duyệt chuyến ở hộp việc chờ duyệt | Hộp duyệt chung còn *Trả lại* và câu *phải làm phiếu mới* gây hiểu sai (N-e). Mỗi chuyến một việc; duyệt nhiều phiếu để đợt sau: chấp nhận, đã ghi |
| Trưởng bộ phận | Bấm chuông việc duyệt, mở phiếu | Không có `stock_doc.read` thì không mở được (N-f) |
| Quản lý kho | Hủy phiếu, nhận thay nơi gia công | Hủy phiếu đang có phiên sẽ bị chặn nếu làm theo thiết kế (C-b) |

Không lộ số / tiền kho khác: đạt ở hộp nhận, bản in (máy chủ bỏ ô tiền theo `stock_value`), danh sách và câu báo lỗi.

## 7. Chia việc mục 14

**Giao được cho ba người song song: chưa, sửa nhỏ là được.**

1. **Người.** Bảng giao A, A2 cho Agent 2; B cho *Agent 2 hoặc người làm phần C*; C và D cùng Agent 5. Thực tế là hai người, và người giao
   diện gánh cả màn phiếu lẫn trang in. Gợi ý chia theo ba vai đã nêu: **máy chủ** = A + A2 + nửa duyệt của B (cầu nối, `start-review`, khối
   `review`, hàm đóng phiên của C-b); **giao diện** = C; **mẫu in** = nửa in của B (`print_service`, `print_signature_cells`, đường `GET .../print`)
   + D. Nửa in của B chỉ đọc dữ liệu, không đụng tệp ghi sổ, nên tách được khỏi người máy chủ.
2. **Hợp đồng trước.** *C và D nối khi A đẩy schema* chưa đo được. Thêm bước 0 (người máy chủ, nửa ngày): `stock_codes.py` mã mới +
   `gen_status_ts.py`; Pydantic ra của khối `transit`, `review`, `TransitReceiveIn`, `ScrapDraftIn`, dữ liệu in (13.9); `api.md` mục 6; đẩy
   trước mọi logic. Giao diện, mẫu in dựng trên dữ liệu giả theo đúng kiểu đó.
3. **Chồng tệp.** A và A2 cùng sửa `rules.py` (luật 32 ở cả hai), `doc_service.py`, `controller.py`; nửa duyệt sửa `controller.py` (`confirm`,
   `cancel`). Giữ ba phần này ở **một** người là đúng; nếu tách thì ghi thứ tự gộp (A trước, A2 sau, duyệt sau cùng). D dời ô ký và
   `PRINT_TEMPLATES` của `procurement/`: báo người đang sửa phân hệ Thu mua trước khi đẩy.
4. **Thứ tự phụ thuộc:** bước 0 → (A, A2, nửa in của B song song) → nửa duyệt của B (cần chỗ gọi trong `confirm`, `receive`, `cancel` của A) →
   C nối thật khi A và nửa duyệt đã lên dev; D nối khi nửa in đã lên. E chạy theo từng phần.
5. **Tiêu chí xong:** A, A2, B đo được bằng bài kiểm có tên; thêm các bài của C-a, C-b, N-c, N-d. *Bài hai phiên trên MySQL* cần khuôn chạy
   (G14). D: *bản in khớp bản phác* chưa đo được: đổi thành danh sách kiểm (mỗi mẫu đủ ô theo 13.4 đến 13.7, ba chế độ xóa đúng bảng 13.3,
   bộ hai tờ ngắt trang, bài canh NF-20 xanh, `vitest src/modules/procurement` xanh sau khi dời). C: thêm *đọc phiếu được bằng tài khoản người
   duyệt* (N-f) vào phần thử trên trình duyệt.

## 8. Lượt 3: đối chiếu bản 0.3

Tệp được rà: phase-02 bản 0.3 và bản phác 0.3 (commit `89aa3e3bc`, mục 19 bảng *Lượt rà 2*). Chỉ rà các mục C-a, C-b, N-a đến N-i của lượt 2
và bốn phần mới của 0.3; đối chiếu với mã cùng commit. Không sửa thiết kế, không sửa mã, không commit.

**Kết luận lượt 3: NHẬN KÈM SỬA (nhỏ).** Hai mục C và chín mục N của lượt 2 đã giải quyết đúng; giao lập trình được ngay. Còn **một mục N mới**
(N-j, hủy phiếu điều chỉnh giá trị trỏ dòng gửi sau khi dòng gửi đã nhận) ghi thêm vào mục 9 và tiêu chí phần A, không cần lượt rà thứ tư.

### 8.1. Từng mục của lượt 2

| Mã | Chỗ sửa ở 0.3 | Kết quả | Đối chiếu mã |
|---|---|---|---|
| C-a | 4, 5.5, 6, 9, 14.4 | **Giải quyết** | `_build_legs` xếp chân ra trước chân vào (`posting_service.py:158-159`; phiếu hủy đi ngược thứ tự ghi, `:139-147`), nên ghi `transfer_amount` sau bước gom (`:410-413`) là bên nhận nhận đúng số cuối. Chặn hủy phiếu gửi còn điều chỉnh giá trị đặt ở `_cancel_once` sau câu giành phiếu: đúng chỗ. Ví dụ 40.003 đ và bài kiểm *tổng hai bên bằng nhau* đo được. Còn một ca tiền ở chiều ngược (hủy phiếu điều chỉnh), xem N-j |
| C-b | 6, 9, 12.4, 12.7, 13.5, 14.4 | **Giải quyết** | `close_by_source` không đòi người trình, cho cả khi đã có người ký, dùng `_cancel_pending_tasks` (`action_service.py:426-441`) và mã 5 *Đã rút* có sẵn (`instance_model.py:21`); không gọi `fire` là đúng (`withdraw` gọi `fire("withdrawn")` để trả chứng từ về nháp, `:261`, việc phiếu kho không cần). Phiên đã duyệt xong giữ nguyên, `changed_after_approval`, bản in lấy phiên mới nhất: đủ. Chú thích nhỏ ở G16, G17 |
| N-a | 5.4, 5.6 luật 32, 14.4 | **Giải quyết** | `expected_transfer_kind` (`doc_service.py:413-424`) là chỗ duy nhất `apply_transfer_kind` dùng (`:433`) và luật 32 so (`rules.py:499`); cho hàm trả 3, 4 là cả hai đường cùng đúng. Câu `kind and not same_site` (`rules.py:494`) giới hạn cho mã 1, 2 như 0.3 ghi. Phiếu hủy được miễn sẵn (`rules.py:491-492`) |
| N-b | 4, 5.5, 14.4 | **Giải quyết** | Công thức *số còn phải nhận ÷ số gửi* thay nhánh `ratio = min(1, have_qty / ref_qty)` (`posting_service.py:399-400`); nhánh `po_split` mới của việc giá ĐMH (`:395-398`) không đụng phiếu gửi. *Giá trị còn lại* cộng phần vào tồn, đúng |
| N-c | 5.6 luật 21, 14.4 | **Giải quyết** | Xét theo kho nhận là kho con Hủy, cùng điều kiện cổng `stock_scrap`. Bài kiểm *Phát hiện lỗi vào Hủy, người lập không tự xác nhận* có tên |
| N-d | 11.5, 14.2, 14.4 | **Giải quyết** | Thêm `stock_scrap` vào `_SYS_ENTITIES`; bài canh b07 đổi kèm lý do; bài *`pur_manager` không có `stock_scrap`* có tên |
| N-e | 12.4, 12.5, 12.7, 14.4, bản phác màn 8 | **Giải quyết, còn một khe nhỏ** | `on_returned` ném `HookVeto` thì `fire` cuộn lại (`entity_hooks.py:70-75`): chặn được *trả về người nộp*. Nhưng *trả về một bước trước* (`to_seq`, `instance_controller.py:294-300`) đi nhánh `open_stage`, **không gọi** `fire` (`action_service.py:209-218`), nên vẫn chạy với `stock_doc`. Vô hại với phiếu (phiếu không đổi, người ký bước trước ký lại) nên để G15 |
| N-f | 7.1, 12.6, 14.4 | **Giải quyết** (chọn luật cấu hình) | Hợp lý. Lưu ý cách chọn người duyệt ở G18 |
| N-g | 2, 6, 13.1, 13.9, 14.3 | **Giải quyết** | `/print/stock-doc/:id`, khóa `appRoutes.inventory.stockDocPrint`, dòng `PRINT_ROUTE_ACCESS`; bài canh NF-20 trong tiêu chí Agent 5 |
| N-h | 3.2, 5.6 luật 37, 6, 7.1, 14.4, bản phác màn 9 | **Giải quyết** | Đi qua `/confirm`, không mở `PATCH` nên `_check_own_rule` giữ nguyên; `qty_requested` có sẵn (`stock/model.py:158`). Chỗ đặt trong mã ở G19 |
| N-i | 14 viết lại | **Giải quyết** | Bốn người, mỗi tệp một chủ, bước 0 hợp đồng có tiêu chí đo được, tiêu chí từng người là bài kiểm có tên, Agent 5 có danh sách kiểm thay *khớp bản phác*. Agent 2 gánh A, A2, duyệt, dữ liệu in và bước 0 nên là đường găng: chấp nhận vì ba người kia dựng trên dữ liệu giả của bước 0; nếu chậm thì tách đường dữ liệu in (`print_service.py`, `print_signature_cells.py`, chỉ đọc) cho Agent 5 |

### 8.2. Phần mới của 0.3

| Phần | Kết quả | Đối chiếu |
|---|---|---|
| Đầu phiếu in tên công ty như bản in ĐMH, bỏ dòng *Đơn vị* | Đúng | Khối đầu trang ĐMH đúng ở `purchase-order-print-order-form.tsx:31-33`; `tab_company` có `address`, `tax_code` (`company/model.py:26-27`). Bản phác 0.3 ba mẫu có đủ ba dòng, không còn *Đơn vị:*. Cột *Thương hiệu* chỉ hiện khi có dòng đổi thương hiệu: gọn |
| Ô *Thực xuất*, luật 37, qua `/confirm` | Đúng hướng, cần ghi chỗ đặt | G19, G20 |
| Đóng phiên bằng mã 5 *Đã rút* | Đúng | G16 (báo cáo Duyệt đếm chung với rút của người nộp) |
| Luật cấu hình: người duyệt phải có `stock_doc.read` | Đúng | G18 (kiểu chọn người duyệt động) |

### 8.3. Mức N mới

**N-j. Hủy phiếu điều chỉnh giá trị trỏ dòng gửi sau khi dòng gửi đã nhận: tiền dời sang chuyến khác**

- **Thiết kế:** mục 9 chỉ chặn hủy **phiếu gửi** khi còn điều chỉnh; chưa nói gì về hủy chính **phiếu điều chỉnh** trỏ dòng gửi. Ví dụ ở mục 9
  (*hủy PD20160 rồi hủy PC20140*) chỉ đúng khi chưa nhận lần nào.
- **Mã:** phiếu hủy của dòng chỉ đổi giá trị lấy đúng phần vào tồn gốc, trừ thẳng vào dòng tồn đang có (`posting_service.py:382-387`); dòng
  tồn ở Đang vận chuyển là chung của mọi chuyến cùng khóa.
- **Ví dụ số:** PC20140 còn 20 vỏ chai, PD20160 300.000 đ cước, vào tồn 6.000 đ (N-b). Nhận nốt 20 cái: AGRI nhận cả 6.000 đ. Sau đó kế toán
  hủy PD20160: phiếu hủy trừ 6.000 đ khỏi dòng tồn Đang vận chuyển, mà dòng đó lúc này chỉ còn 500 cái của PC20135. Kết quả: AGRI giữ 6.000 đ
  không còn chứng từ nào sinh ra, PC20135 thiếu 6.000 đ; lần nhận cuối của PC20135 lấy theo *giá trị còn lại của dòng gửi* sẽ lớn hơn giá
  trị đang có của dòng tồn.
- **Sửa:** thêm một dòng vào mục 9: hủy phiếu điều chỉnh giá trị trỏ dòng gửi bị **chặn** khi dòng gửi đã có phiếu nhận hoặc phiếu hao hụt
  xác nhận **sau** phiếu điều chỉnh, câu *Chuyến PC20140 đã nhận hàng sau điều chỉnh PD20160 (PC20151); hủy các phiếu nhận trước*. Kiểm
  trong `_cancel_once` sau câu giành phiếu, cùng chỗ khóa đầu phiếu gửi (mục 6). Thêm một ca vào `test_chuyen_hai_buoc_cr810.py`.

### 8.4. Mức G thêm

| # | Chỗ thiết kế | Chỗ mã | Gợi ý |
|---|---|---|---|
| G15 | 12.4 dòng *Trả lại* | `action_service.py:209-218`, `instance_controller.py:294-300` | Chặn ở đầu `send_back` theo một tập entity không có *Trả lại* (cả hai nhánh), thay vì chỉ dựa `on_returned`; hoặc ghi rõ *trả về một bước trước vẫn cho* và bài kiểm gửi cả hai dạng |
| G16 | 12.4 hàm đóng phiên | `report_fan_groups.py:30-40` | Mã 5 được báo cáo Duyệt đếm là *rút*; ghi một câu trong tài liệu báo cáo, hoặc phân biệt bằng dòng dấu vết (người rút khác người trình) |
| G17 | 6 dòng `start-review`, 12.5 *Gửi kiểm duyệt lại* | | Phiên bị đóng do hủy phiếu nhận thì chuyến đang mở lại: `can_restart` phải thêm điều kiện *chuyến đã xong* với phiếu gửi, không thì thủ kho mở được phiên trên chuyến chưa xong |
| G18 | 12.6 luật cấu hình | `approval/flow_model.py:40-67` | Bước dùng *Người cụ thể* hay *Theo vai trò* thì luật cấu hình giữ được; bước dùng *Trưởng bộ phận người nộp*, *Quản lý trực tiếp*, *Lên N cấp* ra người theo người nộp (thủ kho), dễ thiếu `stock_doc.read`; *Người có quyền duyệt* (mã 9) trên `stock_doc` lại ra chính các thủ kho. Bài HDSD nêu hai kiểu nên dùng và hai kiểu nên tránh |
| G19 | 3.2, 6 dòng `/confirm` | `posting_service.py:591-605, 662-680` | Ghi số *Thực xuất* **bên trong** `_post_once` sau bước khóa dòng (`:602-603`) và trước `_build_legs`, truyền vào bằng tham số; không ghi ở route trước `db.commit()` (`controller.py:424`), vì vòng thử lại `_Retry` và nhánh cảnh báo đều cuộn giao dịch. Nhánh cảnh báo cuộn mất số đã sửa: hộp *Xác nhận* phải gửi lại `lines` khi bấm lần hai có `acknowledged` |
| G20 | 5.6 luật 37 | `stock/model.py:158-161` | Dòng có đơn vị giao dịch (`qty = entry_qty × entry_factor`): ô *Thực xuất* gõ theo đơn vị nào, và sửa `qty` thì `entry_qty` tính lại hay xóa. Dòng chưa có `qty_requested` (phiếu lập tay) thì máy chép `qty` cũ vào trước khi ghi số mới |
