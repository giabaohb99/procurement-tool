# Thiết kế: Luồng phê duyệt chạy nhiều nhánh cùng lúc

| Bản | Ngày | Người viết | Người rà | Trạng thái |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | Agent 3 | Agent 5 | Nháp cổng 1, chưa lập trình. Viết sau khi đọc mã `backend/app/modules/approval/` tại commit 376d042b6 |
| 0.2 | 26/12/2026 | Agent 3 | Agent 5 (song song) | A1 chốt Q1 A, Q2 A, Q3 A kèm hàm đăng ký danh sách mã nhánh theo loại chứng từ (mục 3.9). Bắt đầu lập trình; rà chạy song song, không chặn |
| 0.3 | 26/12/2026 | Agent 3 | Agent 5 | Đã lập trình. Chữ ký đăng ký chứng từ ở mục 10.1, có tham số duyệt lại từ đầu `restart_approvals` (A1 giao 26/12). Nhận mười điểm rà L1–L10 của Agent 5: khóa dòng phiên (3.4), định nghĩa nhánh đang chạy (3.4), `branch_code` cho cả trả lại và từ chối (3.7), mã `PHAP_LY` (3.2), giữ kết quả theo `previous_instance_id` và dấu nhánh xong (5.1), bảy cột (6), trạng thái nhánh `kept` (8), bài B19 trên MySQL (11.2) |

Tài liệu cha: [plan.md](plan.md) mục 6.2, 6.3, 6.4 và [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md) gói G1, phiếu T12, T13, T14. Thiết kế dữ liệu của hai chứng từ: [thiet-ke-du-lieu.md](thiet-ke-du-lieu.md).

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng trong mã](#2-hiện-trạng-trong-mã)
3. [Luật chạy mới](#3-luật-chạy-mới)
4. [Người duyệt: một người đích danh hoặc một nhóm](#4-người-duyệt-một-người-đích-danh-hoặc-một-nhóm)
5. [Trả lại, từ chối, rút, gửi lại](#5-trả-lại-từ-chối-rút-gửi-lại)
6. [Thay đổi dữ liệu và migration](#6-thay-đổi-dữ-liệu-và-migration)
7. [Thay đổi mã theo từng tệp](#7-thay-đổi-mã-theo-từng-tệp)
8. [Dữ liệu cho thẻ Lịch sử phê duyệt](#8-dữ-liệu-cho-thẻ-lịch-sử-phê-duyệt)
9. [Màn thiết kế luồng](#9-màn-thiết-kế-luồng)
10. [Khai hai loại chứng từ mới](#10-khai-hai-loại-chứng-từ-mới)
11. [Bài kiểm](#11-bài-kiểm)
12. [Rủi ro và câu hỏi cho A1](#12-rủi-ro-và-câu-hỏi-cho-a1)
13. [Thế nào là xong G1](#13-thế-nào-là-xong-g1)

---

## 1. Mục đích

Đơn hàng sản xuất cần một cách duyệt mà bộ máy hiện chưa có: Pháp lý duyệt trước, rồi sáu bộ phận nhận việc **cùng lúc**, đủ sáu mới xong. Mỗi bộ phận là một người đích danh hoặc một nhóm; người nào trong nhóm ký cũng xong phần của nhóm, và chứng từ phải hiện được *bộ phận nào đã duyệt, ai ký, lúc nào*.

Ràng buộc lớn nhất: bộ máy này đang chạy cho phiếu kho, nghỉ phép, nghỉ bù, thanh toán phép, duyệt dấu, đặt xe, đặt phòng họp, văn bản. Mọi luồng đang có phải chạy **y như trước**: chế độ mới là tùy chọn, giá trị mặc định là cách cũ, bài kiểm cũ không sửa mà vẫn xanh.

**Ví dụ xuyên suốt.** Đơn DHSX-0001 hai dòng. Luồng *Duyệt đơn hàng sản xuất*:

| Chặng | Nhánh | Người duyệt | Cách xét đủ |
|---|---|---|---|
| 1 | Pháp lý | 1 người đích danh | Một người là đủ |
| 2 | Nguyên liệu và bán thành phẩm | nhóm 2 người | Một người là đủ |
| 2 | Vật tư bao bì | 1 người | Một người là đủ |
| 2 | Giá vốn | nhóm 3 người | Một người là đủ |
| 2 | Sự cố | 2 người đích danh | Tất cả phải duyệt |
| 2 | QLDL | 1 người | Một người là đủ |
| 2 | Quản lý sản xuất | nhóm 2 người | Một người là đủ |

Chặng 2 đặt chế độ *Chạy mọi nhánh cùng lúc*. Pháp lý ký lúc 09:00 thì máy mở 2 + 1 + 3 + 2 + 1 + 2 = 11 việc cho sáu nhánh trong cùng một lượt. Một người Giá vốn ký lúc 09:20: nhánh Giá vốn xong, hai việc còn lại của nhóm Giá vốn tự hủy, chặng 2 là 1/6. Sự cố cần cả hai người ký mới tính xong nhánh. Khi nhánh thứ sáu xong, phiếu duyệt kết thúc *Đã duyệt* và đơn sang *Chưa gửi đơn · đủ duyệt*.

## 2. Hiện trạng trong mã

Đã đọc ngày 26/12/2026:

| Chỗ | Đang làm gì | Hệ quả với nhu cầu mới |
|---|---|---|
| `flow_model.ApprovalNode` | Một bước có `seq` (chặng) và `branch_key`. Nhiều bước cùng `seq` là các nhánh của một chặng. `UNIQUE(flow_id, seq, branch_key)` | Đã có chỗ khai nhiều nhánh |
| `flow_service.add_step(is_branch=True)` và `flow_controller` lưu thứ tự | Đánh lại `branch_key` thành `n1..nk` mỗi lần thêm nhánh hay đổi thứ tự | `branch_key` không ổn định, không dùng làm mã bộ phận được |
| `flow_service.step_of_stage` | Trả **một** bước: nhánh đầu tiên khớp điều kiện, không khớp thì nhánh mặc định, không có thì `None` (phiếu kẹt) | Đây là chỗ chỉ chọn một nhánh |
| `instance_service.open_stage` | Mở việc cho bước `step_of_stage` trả về | Chỉ một nhánh có việc |
| `instance_service.stage_done` | Đếm mọi việc có `node_seq == seq` theo `multi_mode` của một bước | Nhiều nhánh cùng `seq` sẽ bị gộp chung một phép đếm |
| `action_service.approve` | Duyệt xong thì gọi lại `step_of_stage`, xét `stage_done`, hủy mọi việc còn treo của **cả chặng** rồi đi tiếp | Nhánh A xong sẽ hủy luôn việc của nhánh B |
| `ApprovalTask` | Có `node_seq`, `node_name`; **không** có nhánh | Không biết việc thuộc nhánh nào |
| `flow_sync_service._rebuild_tasks` | Sửa người duyệt một bước thì hủy và dựng lại việc của mọi việc có `node_seq == node.seq` | Sửa một nhánh sẽ đá văng việc của các nhánh bên cạnh |
| `steps_service._planned_steps` | Chặng nhiều nhánh lấy tên nhánh đầu làm nhãn | Thẻ lịch sử không kể được từng bộ phận |
| `upcoming_stages_service`, `preview_service.walk_stages` | Xem trước theo `step_of_stage` | Xem trước chỉ hiện một nhánh |
| `vehicle_booking/approver_expand.py` | Gọi `step_of_stage` cho chặng hiện tại | Luồng đặt xe vẫn chọn một nhánh, không đổi |
| Chọn người duyệt | `APPROVER_EMPLOYEE` (nhiều id), `APPROVER_ROLE` (mã vai trò), `APPROVER_PERMISSION` cộng `MULTI_ANY` | Duyệt theo nhóm đã có sẵn, chỉ cần chạy đúng trong từng nhánh |
| Dấu vết `ApprovalAction` | Ghi `actor_employee_id` (người bấm thật), `on_behalf_of_id`, `delegation_id`, `task_id` | Tên người ký thật đã được ghi |

Kết luận: phần khai nhánh đã có; phần chạy cần thêm *chế độ chặng*, *nhánh trên việc duyệt*, và đếm đủ theo từng nhánh.

## 3. Luật chạy mới

### 3.1 Chế độ của chặng

Mỗi chặng có một trong hai chế độ:

| Mã | Tên trên màn | Nghĩa |
|---|---|---|
| 0 | Chọn một nhánh theo điều kiện | Như hiện nay. Mặc định |
| 1 | Chạy mọi nhánh cùng lúc | Mới |

Chặng chỉ có một bước thì hai chế độ chạy như nhau. Mọi luồng đang có mang mã 0 sau migration, nên `open_stage`, `stage_done`, `approve` đi đúng nhánh mã cũ.

### 3.2 Mở việc ở chặng chạy cùng lúc

`open_stage` lấy **mọi nhánh** của chặng (hàm mới `flow_service.branches_of_stage`), rồi với từng nhánh làm đúng những gì nó đang làm cho một bước: tìm người duyệt, bỏ người nộp (I08), tách người trùng chặng trước (I06), mở việc, báo chuông và thư. Mỗi việc mang thêm `node_id` (id của bước trong bản chụp) và `branch_code` (mã nhánh, mục 3.9).

Ví dụ: chặng 2 của DHSX-0001 sinh 11 việc, mỗi việc ghi `node_name` là tên bộ phận, `branch_code` là mã bộ phận (`NVL`, `VTBB`, `GIA_VON`, `SU_CO`, `QLDL`, `QLSX`). Bước Pháp lý ở chặng 1 mang mã `PHAP_LY`. Mã viết hoa, trùng `tab_production_dept.code` của [thiet-ke-du-lieu.md](thiet-ke-du-lieu.md).

**Mọi chỗ tạo việc đều ghi `node_id`, `branch_code`** (rà L2): mở việc thường, việc tự qua vì trùng người, việc giao người dự phòng, việc dựng lại khi sửa luồng, việc *Giữ kết quả lần trước*. Người kế của nhánh *lần lượt* chỉ mở trong đúng nhánh (lọc `node_id`).

### 3.3 Nhánh xong

Một nhánh xong theo `multi_mode` **của nhánh đó**, chỉ đếm việc của nhánh đó (lọc `node_id`), bỏ việc đã hủy như hiện nay:

| `multi_mode` | Nhánh xong khi | Ví dụ |
|---|---|---|
| Một người là đủ | Có một việc *Đã duyệt* hoặc *Tự qua vì trùng người* | Giá vốn: 1/3 ký là xong |
| Tất cả phải duyệt | Không còn việc chờ | Sự cố: 2/2 |
| Lần lượt | Không còn việc chờ; người kế được mở khi người trước ký | |
| Đủ tỷ lệ | Số thuận đạt tỷ lệ trên số việc chưa hủy | Nhóm 4 người, 50%: 2 người ký |

Nhánh xong thì hủy các việc còn treo **của riêng nhánh đó** (hai người Giá vốn còn lại), không đụng nhánh khác.

**Khác chặng một nhánh ở một điểm:** nhánh không có việc nào thì **chưa xong**. Hàm cũ `stage_done` trả `True` khi chặng không có việc nào; giữ nguyên câu đó cho chế độ 0, còn chế độ 1 thì nhánh rỗng nghĩa là nhánh đang kẹt (mục 3.6), coi là xong là duyệt qua một bộ phận không ai ký.

### 3.4 Chặng xong

Chặng chạy cùng lúc xong khi **mọi nhánh đang chạy** đều xong. Khi đó `advance` sang chặng kế, hết chặng thì phiếu *Đã duyệt* và gọi hook `approved` của chứng từ như hiện nay.

Ví dụ: 09:20 Giá vốn xong (1/6), 10:05 Sự cố người thứ nhất ký (vẫn 1/6, Sự cố cần 2/2), 10:30 Sự cố người thứ hai ký (2/6), ... nhánh thứ sáu ký lúc 15:10 thì phiếu kết thúc.

**Nhánh đang chạy** (rà L3) = nhánh đã có việc trong phiên này. Không tính lại điều kiện bằng bối cảnh mới lúc xét chặng xong: chứng từ sửa giữa chừng không được làm nảy thêm hay rơi mất một nhánh. Phiên *kẹt* nghĩa là còn nhánh chưa có người, nên chặng chưa xong.

**Hai người ký hai nhánh cuối cùng lúc** (rà L1). Ở REPEATABLE READ của MySQL, mỗi giao dịch đọc ảnh chụp đầu giao dịch nên cả hai đều thấy nhánh kia còn chờ và phiếu treo dù đủ chữ ký. Luồng có chặng chạy cùng lúc thì duyệt, từ chối, trả lại, rút đều khóa dòng phiên (`SELECT ... FOR UPDATE`) trước khi xét, và đọc việc bằng câu khóa dòng. Luồng cũ không khóa thêm. Bài B19 chạy trên MySQL thật; bỏ khóa thì bài đỏ.

### 3.5 Điều kiện trên nhánh

Ở chế độ 1, điều kiện của nhánh nghĩa là *nhánh này có chạy với phiếu này không*: nhánh không khai điều kiện luôn chạy; nhánh có điều kiện chỉ chạy khi khớp. Ô *nhánh mặc định* không có nghĩa ở chế độ 1 và màn hình ẩn nó.

Ví dụ: nhánh Sự cố khai điều kiện `has_incident = 1`. Đơn không có dòng nào gắn sự cố thì chặng 2 chỉ mở năm nhánh và đủ năm là xong.

Không nhánh nào khớp: phiếu **kẹt** (`INSTANCE_BLOCKED`) với lý do *Chặng 2: không nhánh nào khớp điều kiện*, đúng tinh thần hiện tại (không tự duyệt qua khi không ai ký).

### 3.6 Nhánh không tìm được người duyệt

Nhánh không ra ai sau khi bỏ người nộp: xử như một bước hiện nay. Có người dự phòng thì giao cho người dự phòng; không có thì phiếu **kẹt**, lý do ghi tên nhánh: *Chặng 2, nhánh Giá vốn: không tìm được người duyệt*.

Các nhánh khác vẫn giữ việc và vẫn ký được trong lúc phiếu kẹt (trạng thái kẹt vẫn là phiên mở). Phiếu chỉ đi tiếp khi nhánh kẹt có người: quản trị sửa người duyệt của nhánh đó, `flow_sync_service` dựng việc cho đúng nhánh đó (mục 7) và đưa phiếu về *Đang chạy* khi **không còn nhánh nào rỗng**.

Ca mọi người của một nhánh đều đã ký ở chặng 1 và nhánh bật *bỏ qua khi trùng người*: nhánh có việc *Tự qua vì trùng người*, nên nhánh xong, không kẹt.

### 3.7 Một người ở hai nhánh

Ví dụ: một người thuộc cả nhóm QLDL và nhóm Quản lý sản xuất. Người đó có hai việc. Một lần bấm *Duyệt* chỉ chiếm một việc, để dấu vết nói đúng người đó đã duyệt phần nào.

- API duyệt, từ chối, trả lại nhận thêm `branch_code` (không bắt buộc, rà L5). Có thì chiếm việc của đúng nhánh đó, không có việc ở nhánh đó thì 403; không có mã thì chiếm việc chờ đầu tiên theo thứ tự nhánh, như `pending_task_of` hiện nay.
- Màn Đơn hàng sản xuất luôn gửi `branch_code` vì nút *Duyệt* mở từ ô bộ phận (plan mục 6.4).
- Màn *Việc của tôi* đã hiện mỗi việc một dòng với `node_name`, nên người đó thấy hai dòng *QLDL* và *Quản lý sản xuất*.

### 3.8 Bước nhận bản sao trong chặng chạy cùng lúc

Nhánh là bước nhận bản sao thì ghi dấu vết như hiện nay và tính là nhánh đã xong ngay lúc mở chặng. Không gọi `advance` từ trong vòng lặp mở nhánh; xét chặng xong một lần sau khi mở hết các nhánh.

### 3.9 Mã nhánh

`branch_key` bị máy đánh lại `n1..nk` mỗi khi thêm nhánh hay đổi thứ tự, nên không dùng để nối với bộ phận. Thêm cột `branch_code` trên bước: chữ do người khai luồng gõ (ví dụ `GIA_VON`), không bắt buộc, không đổi khi đổi thứ tự, không trùng nhau trong cùng một chặng khi có giá trị. Đơn hàng sản xuất dùng nó để nối nhánh với `tab_production_dept.code` ([thiet-ke-du-lieu.md](thiet-ke-du-lieu.md) mục 4.8).

**Danh sách mã nhánh theo loại chứng từ (A1 chốt Q3 ngày 26/12).** Bộ máy dùng chung không đọc bảng của Sản xuất. Mỗi loại chứng từ được đăng ký một hàm cung cấp danh sách mã nhánh, cùng kiểu `register_subject`: `entity_hooks.register_branch_codes(entity, fn)`, `fn(db) -> [{"code": ..., "label": ...}]`. Màn khai luồng gọi `GET /api/approval-flows/branch-codes?entity=`: loại có đăng ký thì ô *Mã nhánh* là ô chọn, không có thì gõ tay. Máy chủ kiểm mã khi lưu bước: loại có đăng ký thì mã phải nằm trong danh sách. Sản xuất đăng ký hàm trả mã từ `tab_production_dept` đang dùng.

## 4. Người duyệt: một người đích danh hoặc một nhóm

Không thêm cách chọn mới. Mỗi nhánh dùng một trong các cách đã có:

| Nhu cầu | Khai trên nhánh | Kết quả lúc chạy |
|---|---|---|
| Một người đích danh | *Người cụ thể*, một id | 1 việc |
| Nhóm người đích danh | *Người cụ thể*, nhiều id, *Một người duyệt là đủ* | Mỗi người một việc, một người ký là xong nhánh |
| Nhóm theo vai trò | *Theo vai trò*, mã vai trò, *Một người duyệt là đủ* | Mỗi người giữ vai trò một việc |
| Nhóm theo quyền | *Người có quyền duyệt (theo phân quyền)* | Như trên, theo khóa quyền `production_order` |

Tên người ký thật nằm ở `ApprovalAction.actor_employee_id`; ký thay theo ủy quyền có thêm `on_behalf_of_id` và `delegation_id`. Không cần cột mới cho việc này.

Kiểm thêm khi lập trình: nhóm 30 người theo vai trò sinh 30 việc và 30 thư. Giữ như hiện nay (đặt xe đã chạy kiểu này), ghi vào phiếu kiểm của Agent 4 một ca nhóm lớn để đo thời gian gửi duyệt.

## 5. Trả lại, từ chối, rút, gửi lại

| Hành động | Hiện nay | Ở chặng chạy cùng lúc |
|---|---|---|
| Duyệt | Chiếm việc, xét chặng xong | Chiếm việc, xét nhánh xong, xét chặng xong (mục 3.3, 3.4) |
| Từ chối | Phiếu *Từ chối*, hủy mọi việc treo, hook `rejected` | Không đổi. Hook của Đơn hàng sản xuất đưa đơn về người lập. Gửi lại là phiên mới, duyệt lại từ đầu |
| Trả lại người nộp | Phiếu *Trả lại*, hủy mọi việc treo, hook `returned` | Không đổi ở lúc trả. Khác ở lúc **gửi lại** (mục 5.1) |
| Trả về một bước phía trước | Hủy việc từ bước đó trở đi, mở lại bước đó | Không đổi. Luồng có bật *giữ kết quả khi gửi lại* thì màn ẩn lựa chọn này (câu hỏi Q2) |
| Rút | Chỉ khi chưa ai duyệt | Không đổi |
| Người nộp tự rút giữa chừng khi đã có nhánh ký | Không được | Không đổi |

### 5.1 Gửi lại sau khi bị trả lại: giữ kết quả đã duyệt

Plan mục 6.2: *sửa xong gửi lại, chỉ nhánh đã trả lại và các nhánh chưa duyệt phải duyệt*.

Thêm cờ trên luồng `keep_approved_on_resubmit` (mặc định tắt, luồng cũ không đổi). Khi bật, lúc `start` một phiên mới cho chứng từ mà **phiên mới nhất trước đó** của chính chứng từ đó ở trạng thái *Trả lại* và cùng `flow_id`, phiên mới ghi `previous_instance_id` = id phiên đó (rà L8). Việc giữ kết quả làm ở `open_stage`, lúc mở từng chặng, theo cột này:

1. Mỗi bước được mở, tìm ở phiên cũ **dấu nhánh xong** của đúng bước đó (`ApprovalAction.node_id` = id bước, hành động *Nhánh đã đủ duyệt* mã 12 hoặc *Giữ kết quả* mã 11). Có dấu thì phiên mới tạo cho bước đó các việc trạng thái mới **Giữ kết quả lần trước** (mã 7), chép `assignee_employee_id`, `decided_at`, thứ tự của việc đã ký ở phiên cũ, ghi một dòng dấu vết *Giữ kết quả duyệt của lần gửi trước* và gọi `on_branch_approved` cho nhánh đó. Chỉ nhìn việc thì không đủ: việc bị hủy vì phiếu bị trả lại trông y như việc bị hủy vì nhánh đã có người ký.
2. Nhánh đã trả lại và nhánh chưa xong mở việc mới như thường.
3. Bước không tìm thấy trong bản chụp cũ (luồng đã sửa cấu trúc) thì duyệt lại, không đoán.
4. Chặng mọi nhánh đều giữ kết quả thì chặng xong ngay và đi tiếp, giống chặng tự qua vì trùng người.

Dấu nhánh xong được ghi mỗi khi một nhánh đủ duyệt ở luồng bật cờ, kể cả chặng một bước (chặng xong là nhánh duy nhất của nó xong). Luồng tắt cờ ở chặng chọn một nhánh không ghi dấu nào, dấu vết y như cũ.

`stage_done`, hàm xét nhánh và phép tìm người đã duyệt phía trước (`_previously_approved`, dùng cho *bỏ qua khi trùng người*) tính *Giữ kết quả lần trước* là phiếu thuận như *Tự qua vì trùng người*. Bản in dấu vết hiện nó thành chữ riêng, không ghi là *Đã duyệt* trong phiên mới (cùng lý do `TASK_SKIPPED_DUPLICATE` là trạng thái riêng).

Ví dụ: DHSX-0001 lần gửi đầu, Pháp lý ký, chặng 2 có Giá vốn, Sự cố, Vật tư bao bì, NVL đã xong; QLDL bấm *Trả lại* kèm lý do *sai mã chính sách giá*. Đơn về người lập, sửa, gửi lại. Phiên mới: chặng 1 Pháp lý giữ kết quả, chặng 2 bốn nhánh giữ kết quả, chỉ mở việc cho QLDL và Quản lý sản xuất. Thẻ Lịch sử phê duyệt hiện bốn bộ phận *Giữ kết quả lần trước · tên người ký · ngày ký lần trước*.

Từ chối thì phiên cũ là *Từ chối*, không thỏa điều kiện ở bước 1, nên gửi lại duyệt từ đầu, đúng phiếu T14.

## 6. Thay đổi dữ liệu và migration

Một migration, chỉ thêm cột khi thiếu, mọi cột có giá trị mặc định bằng cách cũ. Không đổi kiểu, không xóa cột, không chép dữ liệu.

| Bảng | Cột mới | Kiểu | Mặc định | Ý nghĩa |
|---|---|---|---|---|
| `tab_approval_node` | `branch_mode` | SMALLINT NOT NULL | 0 | Chế độ chặng (mục 3.1). Ghi giống nhau trên mọi bước của cùng chặng |
| `tab_approval_node` | `branch_code` | VARCHAR(50) NOT NULL | '' | Mã nhánh ổn định (mục 3.9) |
| `tab_approval_flow` | `keep_approved_on_resubmit` | BOOLEAN NOT NULL | 0 | Mục 5.1 |
| `tab_approval_task` | `node_id` | BIGINT NULL | NULL | Id bước trong bản chụp. Việc cũ để NULL |
| `tab_approval_task` | `branch_code` | VARCHAR(50) NOT NULL | '' | Chép từ bước lúc mở việc, để lọc và hiện mà không đọc bản chụp |
| `tab_approval_action` | `node_id` | BIGINT NULL | NULL | Bước của dòng dấu vết. Dấu *nhánh đã đủ duyệt* dựa vào đây (mục 5.1) |
| `tab_approval_instance` | `previous_instance_id` | BIGINT NULL | NULL | Phiên bị trả lại mà phiên này giữ kết quả (mục 5.1, rà L8) |

Bảy cột, migration `apbranch26` (nối sau `prdaily916`, đầu duy nhất của erp-v2 lúc đẩy). Trạng thái việc mới: `TASK_KEPT = 7` *Giữ kết quả lần trước*, thêm vào `TASK_STATUS_LABELS`, không vào `TASK_OPEN_STATUSES`. Hành động mới: `ACTION_KEEP = 11` *Giữ kết quả duyệt của lần gửi trước*, `ACTION_BRANCH_DONE = 12` *Nhánh đã đủ duyệt*, thêm vào `ACTION_LABELS`.

Chỉ mục: không thêm. Việc của một phiên chỉ vài chục dòng, lọc nhánh làm trong bộ nhớ sau khi đã đọc theo `ix_approval_task_instance (instance_id, node_seq)`.

**Bản chụp luồng.** Thêm `branch_mode`, `branch_code` vào `flow_service.NODE_FIELDS` và `keep_approved_on_resubmit` vào phần đầu bản chụp. Bản chụp cũ không có các khóa này, nên mọi chỗ đọc bản chụp phải dùng `getattr(node, "branch_mode", 0)`, `getattr(node, "branch_code", "")`; `SimpleNamespace` không tự có giá trị mặc định. Đây là chỗ dễ vỡ nhất với phiếu đang chạy lúc lên bản, có bài kiểm riêng (mục 11.2, B10).

**Vá bản chụp khi sửa người duyệt** (`flow_sync_service._patch_snapshot`): trước đây chép đè **cả** bước, kể cả `seq` và `branch_key`. Nay giữ `seq`, `branch_key`, `branch_mode`, `branch_code` của bản chụp cũ, chỉ thay phần người duyệt, tên, hạn; phần dựng lại việc cũng đọc bước trong bản chụp đã vá chứ không đọc bước đang sống. Lỗi cũ dựng lại được bằng bài B17d: đổi thứ tự hai chặng trên màn rồi sửa người duyệt của bước bị kéo lên thì việc chặng 1 của phiếu đang chạy bị giao cho người của chặng 2. Lỗi này có cả ở luồng cũ, nay đã sửa luôn.

Kiểm trước khi đẩy: `alembic heads` chỉ một đầu; chạy migration hai lần không lỗi.

## 7. Thay đổi mã theo từng tệp

| Tệp | Thay đổi | Luồng cũ |
|---|---|---|
| `flow_model.py` | Hai cột trên bước, một cột trên luồng, hằng `BRANCH_PICK_ONE = 0`, `BRANCH_ALL = 1` và nhãn | Mặc định 0 |
| `instance_model.py` | Hai cột trên việc, `TASK_KEPT`, `ACTION_KEEP` | Không đụng mã cũ |
| `flow_service.py` | Thêm `stage_mode(raw, seq)`, `branches_of_stage(raw, seq, subject) -> list` (chế độ 0 trả đúng một phần tử là kết quả của `step_of_stage`), `node_by_id(raw, node_id)`. Giữ nguyên `step_of_stage` | `step_of_stage` không đổi một dòng |
| `instance_service.open_stage` | Chế độ 1: lặp nhánh, mở việc theo nhánh, ghi `node_id`, `branch_code`; nhánh rỗng thì xử như 3.6; xét chặng xong một lần cuối. Chế độ 0: giữ thân hàm hiện tại, chỉ thêm ghi `node_id`, `branch_code` cho việc mới | Hàm cũ chạy nguyên, thêm hai giá trị ghi vào việc |
| `instance_service` | Thêm `branch_done(db, instance, node)`; `stage_done` ở chế độ 1 gọi `branch_done` cho mọi nhánh đang chạy | Chế độ 0 không đổi |
| `instance_service.start` | Mục 5.1 khi cờ luồng bật | Cờ tắt thì không vào nhánh này |
| `action_service.approve` | Tìm bước của việc bằng `node_by_id` khi `task.node_id` có giá trị, không thì `step_of_stage` như cũ. Chế độ 1: nhánh xong thì hủy việc treo của nhánh; chặng xong thì đi tiếp. Nhận thêm `branch_code` cho `pending_task_of` | Việc cũ `node_id` NULL đi đường cũ |
| `action_service._cancel_pending_tasks` | Thêm tham số lọc `node_id` | Gọi cũ không truyền thì như cũ |
| `flow_sync_service._rebuild_tasks` | Lọc việc theo `node_id` khi chặng ở chế độ 1; mở khóa phiếu kẹt chỉ khi không còn nhánh rỗng; `_patch_snapshot` giữ `seq`, `branch_key`, `branch_mode` | Chế độ 0 lọc theo `node_seq` như cũ |
| `steps_service` | Mỗi chặng thêm `branches: [{node_id, branch_code, name, state, assignees}]`; `_planned_steps` ở chế độ 1 đặt tên chặng *n nhánh cùng lúc* | Chặng chế độ 0 có `branches` một phần tử, các khóa cũ giữ nguyên |
| `serializer.instance_out` | Việc trả thêm `branch_code`, `node_id`; bản chi tiết thêm `stages` (mục 8) | Thêm khóa, không bỏ khóa |
| `preview_service.walk_stages`, `upcoming_stages_service` | Chế độ 1 liệt kê mọi nhánh chạy được với bối cảnh hiện tại | Chế độ 0 không đổi |
| `flow_controller` | Lưu, sửa bước nhận `branch_mode`, `branch_code`; endpoint đổi chế độ chặng `PUT /api/approval-flows/{id}/stages/{seq}/mode` ghi cho mọi bước cùng `seq`; kiểm `branch_code` không trùng trong chặng; lưu thứ tự: bước chuyển sang chặng khác nhận chế độ của chặng đó | Không gửi trường mới thì giữ mặc định |
| `entity_hooks.register` | Thêm tùy chọn `on_branch_approved(db, entity_id, instance, branch_code)`, gọi khi một nhánh xong, nuốt lỗi như `fire`, riêng `HookVeto` thì cuộn lại | Không khai thì không gọi |
| `report_step_metrics` | Không đổi ở G1. Chặng nhiều nhánh gộp thời gian theo `node_seq`; báo cáo theo nhánh để lát sau | Không đổi |
| `vehicle_booking/approver_expand.py` | Không đổi. Luồng đặt xe ở chế độ 0 | Không đổi |

`on_branch_approved` để Đơn hàng sản xuất khóa phần bộ phận (`tab_production_order_dept_info.locked_at`) đúng lúc nhánh xong, kể cả khi nhánh xong do người khác trong nhóm ký.

## 8. Dữ liệu cho thẻ Lịch sử phê duyệt

Hai đường đọc có sẵn cùng trả thêm khối nhánh, dựng bằng **một** hàm chung trong `steps_service` để hai chỗ không nói khác nhau:

- `GET /api/approvals/of/{entity}/{entity_id}` (trang chi tiết, `serializer.instance_out(with_details=True)`): thêm khóa `stages`, mỗi chặng như dưới.
- `GET /api/approvals/steps` (danh sách, `steps_service.steps_of_entities`): mỗi chặng trong `steps` thêm các khóa như dưới.

Một chặng:

```json
{
  "seq": 2,
  "name": "6 nhánh cùng lúc",
  "mode": 1,
  "state": "current",
  "branches": [
    {"node_id": 812, "branch_code": "GIA_VON", "name": "Giá vốn", "state": "done",
     "assignees": [{"employee_id": 41, "name": "NV Giá vốn 1", "status": 3, "decided_at": "2026-12-26T09:20:00"},
                   {"employee_id": 42, "name": "NV Giá vốn 2", "status": 6, "decided_at": null}]},
    {"node_id": 813, "branch_code": "SU_CO", "name": "Sự cố", "state": "current",
     "assignees": [{"employee_id": 51, "name": "NV Sự cố 1", "status": 3, "decided_at": "2026-12-26T10:05:00"},
                   {"employee_id": 52, "name": "NV Sự cố 2", "status": 2, "decided_at": null}]}
  ],
  "done_branches": 1,
  "total_branches": 6
}
```

`state` của nhánh (rà L9): `todo` chưa tới, `current` đang chờ, `done` đủ duyệt, `kept` giữ kết quả lần gửi trước (mọi việc còn hiệu lực đều mã 7), `rejected`, `returned` (chỉ nhánh có người bấm trả lại; nhánh chưa duyệt khác của phiên bị trả lại là `todo`, góp ý Agent 6 ngày 26/12), `cancelled`, `blocked` (phiên kẹt vì nhánh này không ra người). Màn chứng từ khóa phần dữ liệu của nhánh khi `state` là `done` hoặc `kept`. Chặng chưa mở liệt kê mọi nhánh trong bản chụp với `todo`; chặng đã mở chỉ liệt kê nhánh đang chạy (mục 3.4) cộng nhánh kẹt. `instance_out(with_details=True)` trả thêm `previous_instance_id`.

Từ đó màn dựng bảng *bộ phận · trạng thái · người ký · lúc ký*: nhánh xong lấy việc có trạng thái 3 hoặc 7; nhánh đang chờ liệt kê người còn việc trạng thái 2. Câu tóm tắt ở danh sách: *Đang ở chặng 2/2 · 1/6 nhánh đã duyệt*. Tên trong ví dụ là tên giả.

Hiệu năng: không thêm truy vấn nào. Phần nhánh tính từ bản chụp (đã có trong dòng phiên) và danh sách việc (hai đường đều đã đọc); `steps_of_entities` vẫn ba truy vấn cho cả trang. Đạt điều kiện *mỗi thẻ tải riêng không quá 200 ms, không quá 4 truy vấn* của [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md).

## 9. Màn thiết kế luồng

Màn `frontend-v2/src/modules/approval/pages/approval-flow-designer-page.tsx` và khung vẽ `flow-canvas`:

Bản đã làm ở G1 (lát đầu, đủ để khai luồng Đơn hàng sản xuất):

1. Phần *Tùy chỉnh thêm* của hộp sửa bước có ô *Cách chạy các nhánh của chặng này* (đổi ở một bước là máy chủ ghi cho cả chặng). Endpoint `PUT /api/approval-flows/{id}/stages/{seq}/mode` có sẵn cho ô chọn ở đầu chặng nếu Agent 2 muốn đưa lên khung vẽ sau.
2. Chế độ *Chạy mọi nhánh cùng lúc*: ẩn ô *Nhánh mặc định*; khung vẽ không cảnh báo *thiếu nhánh mặc định* và ghi *n nhánh chạy cùng lúc* ở đầu chặng.
3. Ô *Mã nhánh*: loại chứng từ có đăng ký danh sách mã thì là ô chọn, không thì gõ tay.
4. Bảng cài đặt luồng có công tắc *Gửi lại thì giữ nhánh đã duyệt* (cờ mục 5.1).
5. Màn cũ không gửi ba ô mới thì máy chủ giữ giá trị đang có (ô để `None` trong `NodeIn`, `FlowIn`).
5. Thẻ lịch sử phê duyệt dùng chung (`document-approval-tab` và các thẻ của từng phân hệ) không phải sửa cho luồng cũ; chỉ Đơn hàng sản xuất đọc `branches`.

Bài kiểm vitest `approval-node-advanced.test.tsx`: ô mã nhánh gõ tay khi không đăng ký, ô chọn khi có đăng ký; chế độ 1 ẩn ô nhánh mặc định.

## 10. Khai hai loại chứng từ mới

Mỗi loại `production_request`, `production_order` cần đủ các chỗ sau. Thiếu một chỗ là lỗi đã gặp ở phân hệ khác (thư không có đường dẫn, nhãn ghi *Phiếu*, báo cáo bỏ sót).

| Chỗ | Khai gì | Ghi chú |
|---|---|---|
| `app/modules/production_*/approval_bridge.py` | `entity_hooks.register(ENTITY, on_approved=..., on_rejected=..., on_returned=..., on_withdrawn=..., on_branch_approved=...)` | Đủ bốn kết cục. `on_branch_approved` chỉ đơn hàng dùng |
| Cùng tệp | `entity_hooks.register_subject(ENTITY, fn)` | Bối cảnh đơn hàng: `company_id`, `processor_id`, `has_incident`, `line_count`; yêu cầu: `company_id`, `department_id` (rà L10). Dùng cho điều kiện nhánh và khi sửa luồng |
| Cùng tệp | `entity_hooks.register_branch_codes(ENTITY, fn)` | Danh sách mã nhánh từ `tab_production_dept` đang dùng (mục 3.9). Chỉ đơn hàng |
| Cùng tệp | `entity_hooks.register_reader(ENTITY, fn)` | Ai đọc được chứng từ. Người đang có việc chờ đọc được (`steps_service.has_pending_task`) |
| `app/main.py` | `from app.modules.production_order import approval_bridge as _production_order_bridge  # noqa: F401` và tương tự cho yêu cầu | Không import thì hook không đăng ký |
| `approval/task_notification.py` | `ENTITY_LABELS`: *Yêu cầu sản xuất*, *Đơn hàng sản xuất*. `ENTITY_LINKS`: đường v2 của trang chi tiết | Đường dẫn chốt với Agent 2 (thiết kế màn), dự kiến `/san-xuat/don-hang/{id}` và `/san-xuat/yeu-cau/{id}` (rà L10) |
| `dashboard/controller.py` (thẻ Việc cần tôi xử lý) | Việc *Chờ tôi duyệt* lấy đường theo loại chứng từ (`sign_task_link`, đọc `ENTITY_LINKS` của hai loại sản xuất); loại khác giữ `/document/pending-approval` | Đã làm ở G1 (plan mục 15 điều 11) |
| Ô lọc *Chờ tôi duyệt* ở danh sách | `steps_service.filter_pending_for_me(query, model, entity, employee_id)`: chồng lên câu danh sách, giữ chứng từ mà người đó đang giữ việc còn treo (nhánh nào cũng tính); không gắn nhân sự thì rỗng | Đã làm ở G1 (plan mục 15 điều 14); API danh sách của Agent 5 gọi hàm này |
| `frontend-v2/src/modules/approval/helpers/entity-link.ts` | Nhãn và đường dẫn, cùng bài kiểm `entity-link.test.ts` | Hai bên phải khớp |
| `approval/report_service.APPROVAL_REPORT_SOURCES` | Hai nguồn, dùng `_scoped_ids(Model, entity)` | Để báo cáo Phê duyệt đếm được |
| `approval/permission_approvers._MODELS` | Chỉ thêm khi dùng cách chọn *Người có quyền duyệt* | Phải xác nhận nghĩa phạm vi Phòng ban, Công ty của bảng mới trước |
| `tab_approval_switch` | Dòng bật cho hai loại, nạp bằng dữ liệu khởi tạo | Chưa bật thì `start` trả `None` |
| Dữ liệu khởi tạo luồng | Luồng mặc định Yêu cầu sản xuất một bước *Trưởng bộ phận người nộp*; luồng Đơn hàng sản xuất hai chặng như ví dụ mục 1, chặng 2 chế độ 1, `branch_code` trùng `tab_production_dept.code`, cờ giữ kết quả bật | Người duyệt thật điền khi chủ dự án chốt câu mở số 1 của plan |
| Khóa quyền | `production_request`, `production_order` theo skill *them-entity-moi* | Thuộc gói của Agent 5 |

Hook `approved` của đơn hàng đặt `approval_state = 3` (đủ duyệt) và tính lại trạng thái đơn; `returned` đặt 4 và mở sửa; `rejected` đặt 5 và đưa về người lập; `withdrawn` đặt 1 (rà L9). Khóa phần bộ phận Agent 5 tính từ `stages[].branches[].state` (`done` hoặc `kept`) hoặc ghi ngay trong `on_branch_approved`. Chi tiết trạng thái thuộc thiết kế của Agent 5.

### 10.1 Chữ ký phần đăng ký chứng từ (chốt cho cầu nối của Agent 5)

Cầu nối của hai chứng từ (tệp thuộc Agent 5) gọi đúng các hàm dưới, không gọi hàm nội bộ nào khác của bộ máy.

| Hàm | Chữ ký | Ghi chú |
|---|---|---|
| Đăng ký kết cục và nhánh | `entity_hooks.register(entity, *, on_approved=None, on_rejected=None, on_returned=None, on_withdrawn=None, on_branch_approved=None)` | Bốn kết cục nhận `(db, entity_id, instance)`. `on_branch_approved` nhận `(db, entity_id, instance, branch_code: str)`, gọi khi một nhánh đủ duyệt **hoặc** được giữ kết quả lần gửi trước; phiên vẫn chạy. Lỗi thường bị nuốt và ghi log (chữ ký không mất); muốn chặn thì ném `entity_hooks.HookVeto` trước khi đổi gì của chứng từ |
| Danh sách mã nhánh | `entity_hooks.register_branch_codes(entity, fn)`, `fn(db) -> list[{"code": str, "label": str}]` | Màn khai luồng đọc qua `GET /api/approval-flows/branch-codes?entity=`; máy chủ từ chối mã không có trong danh sách (422) |
| Bối cảnh, quyền đọc | `register_subject(entity, fn)`, `register_reader(entity, fn)` | Không đổi so với các loại đang có |
| Gửi duyệt | `instance_service.start(db, entity, entity_id, subject, submitter_employee_id, actor, entity_code="", entity_title="", *, company_flow_only=False, restart_approvals=False)` | Trả `None` khi chưa có luồng nào áp (hoặc công tắc tắt) |
| Duyệt lại từ đầu khi gửi lại | tham số `restart_approvals=True` của `start` | Mặc định `False`: luồng bật cờ thì giữ nhánh đã duyệt. Chứng từ tự quyết lúc gửi lại, ví dụ đơn sản xuất truyền `True` khi người sửa đổi nơi gia công hoặc công ty so với lần gửi trước. Luồng tắt cờ thì tham số không có tác dụng |
| Duyệt, từ chối, trả lại từ màn chứng từ | `POST /api/approvals/{id}/approve` · `/reject` · `/return`, thân có thêm `branch_code` (không bắt buộc) | Màn đơn gửi `branch_code` của ô bộ phận đang bấm |
| Mã nhánh người xem đang được giao | `steps_service.my_branch_codes(db, entity, entity_id, employee_id) -> list[str]` | Nhánh mà người đó đang giữ việc còn treo; khung ghi bộ phận dùng để quyết `can_edit` (hợp đồng API mục 4) |
| Đọc trạng thái nhánh | `GET /api/approvals/of/{entity}/{entity_id}` → `stages[].branches[] {node_id, branch_code, name, state, assignees}`; `GET /api/approvals/steps` cùng khối | `state` mục 8; khóa phần bộ phận khi `done` hoặc `kept` |

## 11. Bài kiểm

### 11.1 Luồng cũ chạy như trước

**Đổi so với trước ở luồng cũ (Agent 4 kiểm riêng trên tám loại chứng từ).** G1 đổi đúng một hành vi của luồng đang chạy, là sửa lỗi: khi quản trị **đổi thứ tự chặng** trên màn khai luồng rồi **sửa người duyệt** của một bước trong lúc có phiếu đang chạy, trước đây bản chụp của phiếu bị chép đè cả `seq` nên việc của chặng phiếu đang đứng bị hủy và giao cho người của bước vừa kéo lên. Nay bản chụp giữ chặng cũ của bước (`seq`, `branch_key`, `branch_mode`, `branch_code`), chỉ người duyệt, tên, hạn bám theo. Ca kiểm: phiếu đang ở chặng 1, kéo bước chặng 2 lên đầu, sửa người duyệt bước đó, mở phiếu: chặng 1 vẫn chờ đúng người cũ, tới chặng 2 thì giao người mới (bài `b17d`). Mọi hành vi khác của luồng cũ giữ nguyên.


Chạy **không sửa** các bài sau, trước và sau thay đổi, trên SQLite và trên MySQL tạm:

| Loại chứng từ | Bài kiểm |
|---|---|
| Lõi bộ máy | `test_bo_may_phe_duyet.py` (gồm ba bài rẽ nhánh chọn một nhánh), `test_bo_may_phe_duyet_hanh_dong.py`, `test_bo_may_duyet_ca_hiem.py`, `test_bo_may_duyet_chiu_tranh_chap.py`, `test_bo_may_duyet_chiem_quyen.py`, `test_bo_may_duyet_quan_ly_truc_tiep.py`, `test_sua_luong_thi_phieu_bam_theo.py`, `test_them_buoc_duyet.py`, `test_hai_luong_mac_dinh_trung_nhau.py`, `test_luong_duyet_len_ban_moi.py`, `test_dau_vet_duyet_con_lai_sau_khi_xong.py`, `test_nhan_hanh_dong_dau_vet.py`, `test_bao_cao_phe_duyet.py`, `test_bao_cao_phe_duyet_gom_sql.py`, `test_pham_vi_bo_may_duyet_xuyen_suot.py` |
| `stock_doc` | `test_duyet_phieu_kho_cr810.py`, `test_ra_duyet_phieu_kho_cr810.py`, `test_gui_lai_kiem_duyet_cr810.py`, `test_cong_cu_ai_kho_duyet_xac_nhan_cr810.py` |
| `leave_request` | `test_nghi_phep_qua_bo_may_duyet.py`, `test_nghi_phep_don_va_duyet.py`, `test_nghi_phep_hop_viec_duyet.py`, `test_nghi_phep_stress_luong_duyet.py`, `test_luong_nghi_phep_khai_dung.py`, `test_nghi_phep_thong_bao_duyet.py` |
| `leave_comp_request` | `test_nghi_phep_nghi_bu_cr715.py` |
| `leave_encashment` | `test_nghi_phep_thanh_toan_cr719.py` |
| `seal_request` | `test_duyet_dau.py`, `test_duyet_dau_luong_duyet_runtime.py`, `test_duyet_dau_thong_bao.py`, `test_duyet_dau_sua_khi_cho_duyet_cr806.py` |
| `vehicle_booking` | `test_dat_xe_luong_duyet_runtime.py`, `test_dat_xe_luong_6_buoc.py`, `test_dat_xe_stress_luong_duyet.py`, `test_dat_xe_chon_nguoi_duyet_cr681.py`, `test_duyet_xe_cung_quyen_cr706.py` |
| `room_booking` | `test_dat_phong_hop_duyet.py` |
| `document` | `test_van_ban_qua_bo_may_duyet.py`, `test_van_ban_tra_ve_va_tu_choi.py`, `test_stress_luong_van_ban_dau_cuoi.py`, `test_van_ban_xem_truoc_nguoi_duyet.py` |

Bài canh cách cũ nằm trong `test/backend/test_duyet_nhieu_nhanh_g1.py`, chạy cho **cả tám** loại chứng từ (A1 yêu cầu 26/12): luồng hai chặng, chặng 2 hai nhánh chọn một theo điều kiện cộng nhánh mặc định, chạy hết vòng; kiểm đúng một nhánh mở, việc mới có `node_id`, phiếu *Đã duyệt*, hook `approved` một lần, không có dấu *nhánh đã đủ duyệt*. Bài B10 cùng tệp chạy phiếu có bản chụp cũ (xóa ba khóa mới, việc `node_id` NULL) cho tám loại.

### 11.2 Bài mới cho chế độ chạy cùng lúc

Tệp `test/backend/test_duyet_nhieu_nhanh_g1.py` (SQLite, và chạy lại trên MySQL tạm bằng plugin) và `test_duyet_nhieu_nhanh_dong_thoi_g1_mysql.py` (MySQL thật, hai luồng):

| Bài | Ca | Kỳ vọng |
|---|---|---|
| b1 | Pháp lý ký, chặng 2 ba nhánh | Mọi nhánh mở việc cùng lúc, đúng `branch_code`, có `node_id` |
| b2 | Ký đủ từng nhánh | Phiếu chỉ *Đã duyệt* khi nhánh cuối xong; hook `approved` một lần, hook nhánh mỗi nhánh một lần |
| b3 | Nhóm *một người là đủ*, một người ký | Việc còn lại của nhóm hủy, nhánh khác còn nguyên |
| b4 | Hai nhánh *lần lượt* | Ký người đầu nhánh A chỉ mở người kế nhánh A |
| b5 | Nhánh có điều kiện không khớp | Không mở, chặng xong khi đủ nhánh còn lại |
| b6 | Nhánh không ra người | Kẹt, lý do có tên nhánh; nhánh khác vẫn ký; sửa người duyệt nhánh đó thì chạy lại và duyệt xong |
| b6b | Nhánh không ra người, có người dự phòng | Việc của người dự phòng mang mã nhánh |
| b7 | Nhánh nhận bản sao | Không chặn chặng |
| b8 | Một người ở hai nhánh, duyệt có `branch_code` | Chỉ việc đúng nhánh được chiếm; lần hai 403 |
| b9 | Từ chối ở một nhánh | Phiếu *Từ chối*, không còn việc chờ |
| b10 | Bản chụp cũ | Như mục 11.1 |
| b11 | Trả lại khi Pháp lý và một nhánh đã xong, gửi lại, cờ bật | `previous_instance_id` đúng; Pháp lý và nhánh đã xong *Giữ kết quả*, hai dấu vết mã 11, hook nhánh gọi; `branches[].state` = `kept`; ký nốt thì xong |
| b12 | Như b11, cờ tắt | Duyệt lại từ đầu |
| b13 | Cờ bật, trả về chặng giữa | 400 |
| b14 | Từ chối rồi gửi lại, cờ bật | Duyệt lại từ đầu |
| b14b | Chặng một bước trong luồng bật cờ | Được giữ khi gửi lại |
| b15 | Hook nhánh ném lỗi | Chữ ký vẫn còn |
| b16 | Khối chặng / nhánh cho màn hình | Tên *3 nhánh cùng lúc*, đếm nhánh xong, câu tóm tắt, `stages` trong bản chi tiết |
| b17, b17b, b17c | Khai luồng | Mã nhánh không trùng trong chặng, theo danh sách đăng ký; màn cũ không gửi ô mới thì giữ giá trị; đổi chế độ cả chặng |
| b17d | Đổi thứ tự rồi sửa người duyệt khi phiếu đang chạy | Bản chụp giữ chặng cũ, việc không bị giao nhầm chặng |
| b18, b18b | Sửa người duyệt một nhánh; nhánh *tất cả phải duyệt* | Chỉ dựng lại việc của nhánh đó, nhánh đã xong không mở lại; đủ mọi người mới xong |
| B19 | Hai người ký hai nhánh cuối cùng lúc (MySQL thật, ba lượt) | *Đã duyệt* đúng một lần, hook một lần. Bỏ khóa thì đỏ |

## 12. Rủi ro và câu hỏi cho A1

| Rủi ro | Cách giảm |
|---|---|
| Đường cũ đổi hành vi | Chế độ 0 giữ nguyên đường mã cũ; bài canh tám loại chứng từ (mục 11.1); mọi bài cũ chạy không sửa; lên dev riêng lượt (a) và Agent 4 bấm thật từng loại |
| Phiếu đang chạy lúc lên bản | Bản chụp cũ đọc bằng `getattr` có mặc định (B10); việc cũ `node_id` NULL đi đường cũ |
| Nhánh rỗng bị tính là xong | Luật 3.3 và bài b6 |
| Sửa luồng giữa chừng dời nhánh | `_patch_snapshot` giữ `seq`, `branch_key`, `branch_mode`, `branch_code`; dựng lại việc theo bản chụp (b17d) |
| Hai nhánh cuối ký cùng lúc treo phiếu | Khóa dòng phiên ở luồng có chặng chạy cùng lúc (mục 3.4, B19) |
| Nhóm lớn sinh nhiều việc, nhiều thư | Giữ như đặt xe; Agent 4 đo ca nhóm lớn |

Câu hỏi (người viết nghiêng phương án A):

A1 đã chốt ngày 26/12/2026: Q1 **A**, Q2 **A**, Q3 **A** kèm hàm đăng ký danh sách mã nhánh (mục 3.9).

- **Q1.** Gửi lại sau khi trả lại có giữ kết quả của **cả chặng 1 Pháp lý** không? A: giữ, đúng câu plan *chỉ nhánh đã trả lại và các nhánh chưa duyệt phải duyệt*. B: Pháp lý luôn duyệt lại vì nội dung đã sửa.
- **Q2.** Luồng bật cờ giữ kết quả có cho *Trả về một bước phía trước* không? A: ẩn, chỉ trả về người lập (đúng plan 6.2, đỡ một ca chéo phức tạp). B: cho, và bước được trả về cùng các bước sau duyệt lại hết.
- **Q3.** Mã nhánh `branch_code` để người khai luồng gõ tay (A) hay chọn từ danh mục bộ phận của Sản xuất (B, buộc bộ máy dùng chung biết tới bảng của Sản xuất)?

## 13. Thế nào là xong G1

1. Agent 5 rà bản này với mã, không còn điểm chưa trả lời; A1 chốt Q1 tới Q3.
2. Migration một đầu, chạy hai lần không lỗi; mọi bài ở 11.1 xanh không sửa; bài canh luồng cũ xanh; B1 tới B18 xanh trên SQLite, phần bắt buộc xanh trên MySQL.
3. `ruff check app` sạch; nạp được ba chế độ của dịch vụ AI; `kiem_tai_lieu.py` không lỗi mới.
4. Màn thiết kế luồng có ô chế độ chặng, ô mã nhánh, cờ giữ kết quả; vitest xanh.
5. A1 dựng dev lượt (a); Agent 4 bấm thật phiếu kho, nghỉ phép, duyệt dấu, đặt xe mỗi loại một vòng, và một luồng thử sáu nhánh.
