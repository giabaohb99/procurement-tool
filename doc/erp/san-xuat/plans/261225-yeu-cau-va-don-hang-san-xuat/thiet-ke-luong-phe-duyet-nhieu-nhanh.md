# Thiết kế: Luồng phê duyệt chạy nhiều nhánh cùng lúc

| Bản | Ngày | Người viết | Người rà | Trạng thái |
|---|---|---|---|---|
| 0.1 | 26/12/2026 | Agent 3 | Agent 5 | Nháp cổng 1, chưa lập trình. Viết sau khi đọc mã `backend/app/modules/approval/` tại commit 376d042b6 |
| 0.2 | 26/12/2026 | Agent 3 | Agent 5 (song song) | A1 chốt Q1 A, Q2 A, Q3 A kèm hàm đăng ký danh sách mã nhánh theo loại chứng từ (mục 3.9). Bắt đầu lập trình; rà chạy song song, không chặn |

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

Ví dụ: chặng 2 của DHSX-0001 sinh 11 việc, mỗi việc ghi `node_name` là tên bộ phận, `branch_code` là mã bộ phận (`NVL`, `VTBB`, `GIA_VON`, `SU_CO`, `QLDL`, `QLSX`).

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

- API duyệt nhận thêm `branch_code` (không bắt buộc). Có thì chiếm việc của đúng nhánh đó; không có thì chiếm việc chờ đầu tiên theo thứ tự nhánh, như `pending_task_of` hiện nay.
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

Thêm cờ trên luồng `keep_approved_on_resubmit` (mặc định tắt, luồng cũ không đổi). Khi bật, lúc `start` một phiên mới cho chứng từ mà **phiên mới nhất trước đó** của chính chứng từ đó ở trạng thái *Trả lại* và cùng `flow_id`:

1. Với mỗi bước của bản chụp mới, tìm bước cùng `id` trong bản chụp cũ. Nhánh nào ở phiên cũ **đã xong** (theo mục 3.3) thì phiên mới tạo cho nhánh đó các việc trạng thái mới **Giữ kết quả lần trước** (mã 7), chép `assignee_employee_id` và `decided_at` của việc đã ký, ghi một dòng dấu vết *Giữ kết quả duyệt của lần gửi trước*.
2. Nhánh đã trả lại và nhánh chưa xong mở việc mới như thường.
3. Bước không tìm thấy trong bản chụp cũ (luồng đã sửa cấu trúc) thì duyệt lại, không đoán.
4. Chặng mọi nhánh đều giữ kết quả thì chặng xong ngay và đi tiếp, giống chặng tự qua vì trùng người.

`stage_done` và hàm xét nhánh tính *Giữ kết quả lần trước* là phiếu thuận như *Tự qua vì trùng người*. Bản in dấu vết hiện nó thành chữ riêng, không ghi là *Đã duyệt* trong phiên mới (cùng lý do `TASK_SKIPPED_DUPLICATE` là trạng thái riêng).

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

Trạng thái việc mới: `TASK_KEPT = 7` *Giữ kết quả lần trước*, thêm vào `TASK_STATUS_LABELS`, không vào `TASK_OPEN_STATUSES`. Hành động mới: `ACTION_KEEP = 11` *Giữ kết quả duyệt của lần gửi trước*, thêm vào `ACTION_LABELS` và bảng nhãn hành động ở giao diện.

Chỉ mục: không thêm. Việc của một phiên chỉ vài chục dòng, lọc nhánh làm trong bộ nhớ sau khi đã đọc theo `ix_approval_task_instance (instance_id, node_seq)`.

**Bản chụp luồng.** Thêm `branch_mode`, `branch_code` vào `flow_service.NODE_FIELDS` và `keep_approved_on_resubmit` vào phần đầu bản chụp. Bản chụp cũ không có các khóa này, nên mọi chỗ đọc bản chụp phải dùng `getattr(node, "branch_mode", 0)`, `getattr(node, "branch_code", "")`; `SimpleNamespace` không tự có giá trị mặc định. Đây là chỗ dễ vỡ nhất với phiếu đang chạy lúc lên bản, có bài kiểm riêng (mục 11.2, B10).

**Vá bản chụp khi sửa người duyệt** (`flow_sync_service._patch_snapshot`): hiện đang chép đè **cả** bước, kể cả `seq` và `branch_key`. Ở chế độ mới phải giữ `seq`, `branch_key`, `branch_mode` của bản chụp cũ, chỉ thay phần người duyệt, tên, hạn; nếu không, đổi thứ tự trên màn rồi sửa người duyệt sẽ dời một nhánh của phiếu đang chạy sang chặng khác.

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

Từ đó màn dựng bảng *bộ phận · trạng thái · người ký · lúc ký*: nhánh xong lấy việc có trạng thái 3 hoặc 7; nhánh đang chờ liệt kê người còn việc trạng thái 2. Câu tóm tắt ở danh sách: *Đang ở chặng 2/2 · 1/6 nhánh đã duyệt*. Tên trong ví dụ là tên giả.

Hiệu năng: không thêm truy vấn nào. Phần nhánh tính từ bản chụp (đã có trong dòng phiên) và danh sách việc (hai đường đều đã đọc); `steps_of_entities` vẫn ba truy vấn cho cả trang. Đạt điều kiện *mỗi thẻ tải riêng không quá 200 ms, không quá 4 truy vấn* của [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md).

## 9. Màn thiết kế luồng

Màn `frontend-v2/src/modules/approval/pages/approval-flow-designer-page.tsx` và khung vẽ `flow-canvas`:

1. Chặng có từ hai nhánh trở lên hiện ô chọn ở đầu chặng: *Chọn một nhánh theo điều kiện* / *Chạy mọi nhánh cùng lúc*. Đổi là gọi endpoint đổi chế độ chặng.
2. Chế độ *Chạy mọi nhánh cùng lúc*: ẩn ô *Nhánh mặc định* và cảnh báo *thiếu nhánh mặc định* (`flow-canvas.tsx` dòng 98); nhãn ô điều kiện đổi thành *Chỉ chạy nhánh này khi*.
3. Hộp sửa bước có thêm ô *Mã nhánh* (chữ, không bắt buộc, gợi ý *dùng khi chứng từ cần biết nhánh là bộ phận nào*).
4. Đầu màn luồng có ô đánh dấu *Gửi lại sau khi bị trả lại thì giữ kết quả các nhánh đã duyệt* (cờ mục 5.1).
5. Thẻ lịch sử phê duyệt dùng chung (`document-approval-tab` và các thẻ của từng phân hệ) không phải sửa cho luồng cũ; chỉ Đơn hàng sản xuất đọc `branches`.

Bài kiểm vitest: chặng một nhánh không hiện ô chế độ; chặng hai nhánh hiện ô; chế độ 1 ẩn ô nhánh mặc định và không cảnh báo thiếu nhánh mặc định.

## 10. Khai hai loại chứng từ mới

Mỗi loại `production_request`, `production_order` cần đủ các chỗ sau. Thiếu một chỗ là lỗi đã gặp ở phân hệ khác (thư không có đường dẫn, nhãn ghi *Phiếu*, báo cáo bỏ sót).

| Chỗ | Khai gì | Ghi chú |
|---|---|---|
| `app/modules/production_*/approval_bridge.py` | `entity_hooks.register(ENTITY, on_approved=..., on_rejected=..., on_returned=..., on_withdrawn=..., on_branch_approved=...)` | Đủ bốn kết cục. `on_branch_approved` chỉ đơn hàng dùng |
| Cùng tệp | `entity_hooks.register_subject(ENTITY, fn)` | Bối cảnh: `company_id`, `dept_id` của người lập, `has_incident`, tổng số dòng. Dùng cho điều kiện nhánh và khi sửa luồng |
| Cùng tệp | `entity_hooks.register_reader(ENTITY, fn)` | Ai đọc được chứng từ. Người đang có việc chờ đọc được (`steps_service.has_pending_task`) |
| `app/main.py` | `from app.modules.production_order import approval_bridge as _production_order_bridge  # noqa: F401` và tương tự cho yêu cầu | Không import thì hook không đăng ký |
| `approval/task_notification.py` | `ENTITY_LABELS`: *Yêu cầu sản xuất*, *Đơn hàng sản xuất*. `ENTITY_LINKS`: đường v2 của trang chi tiết | Đường dẫn chốt theo hợp đồng API của Agent 5 |
| `frontend-v2/src/modules/approval/helpers/entity-link.ts` | Nhãn và đường dẫn, cùng bài kiểm `entity-link.test.ts` | Hai bên phải khớp |
| `approval/report_service.APPROVAL_REPORT_SOURCES` | Hai nguồn, dùng `_scoped_ids(Model, entity)` | Để báo cáo Phê duyệt đếm được |
| `approval/permission_approvers._MODELS` | Chỉ thêm khi dùng cách chọn *Người có quyền duyệt* | Phải xác nhận nghĩa phạm vi Phòng ban, Công ty của bảng mới trước |
| `tab_approval_switch` | Dòng bật cho hai loại, nạp bằng dữ liệu khởi tạo | Chưa bật thì `start` trả `None` |
| Dữ liệu khởi tạo luồng | Luồng mặc định Yêu cầu sản xuất một bước *Trưởng bộ phận người nộp*; luồng Đơn hàng sản xuất hai chặng như ví dụ mục 1, chặng 2 chế độ 1, `branch_code` trùng `tab_production_dept.code`, cờ giữ kết quả bật | Người duyệt thật điền khi chủ dự án chốt câu mở số 1 của plan |
| Khóa quyền | `production_request`, `production_order` theo skill *them-entity-moi* | Thuộc gói của Agent 5 |

Hook `approved` của đơn hàng đặt `approval_state = 3` (đủ duyệt) và tính lại trạng thái đơn; `returned` đặt 4 và mở sửa; `rejected` đặt 5 và đưa về người lập; `withdrawn` về nháp. Chi tiết trạng thái thuộc thiết kế của Agent 5.

## 11. Bài kiểm

### 11.1 Luồng cũ chạy như trước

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

Thêm một bài canh mới `test_luong_cu_giu_nguyen_khi_co_nhanh_song_song.py`: với mỗi loại chứng từ trên, dựng luồng hai chặng, chặng 2 hai nhánh có điều kiện ở chế độ 0, chạy hết vòng và so **từng dòng** việc và dấu vết (trạng thái, `node_seq`, người, thứ tự hành động) với kết quả chụp từ mã trước khi sửa. Kết quả mẫu chụp một lần trên commit gốc và lưu cạnh bài kiểm.

### 11.2 Bài mới cho chế độ chạy cùng lúc

| Mã | Ca | Kỳ vọng |
|---|---|---|
| B1 | Chặng 2 sáu nhánh, Pháp lý ký | 11 việc mở cùng lúc, đúng `branch_code`, mỗi người một chuông |
| B2 | Một người nhóm Giá vốn ký | Nhánh Giá vốn xong, hai việc cùng nhóm hủy, việc các nhánh khác còn nguyên, phiếu vẫn chạy |
| B3 | Sự cố cần cả hai, một người ký | Nhánh chưa xong |
| B4 | Đủ sáu nhánh | Phiếu *Đã duyệt*, hook `approved` gọi đúng một lần |
| B5 | Nhánh có điều kiện không khớp | Nhánh không mở, chặng xong khi đủ các nhánh còn lại |
| B6 | Không nhánh nào khớp | Phiếu kẹt, lý do có số chặng |
| B7 | Một nhánh không ra người, không dự phòng | Phiếu kẹt có tên nhánh; nhánh khác vẫn ký được; sửa người duyệt nhánh đó thì phiếu chạy lại và chỉ việc nhánh đó được dựng |
| B8 | Một người ở hai nhánh, duyệt có `branch_code` | Chỉ việc đúng nhánh được chiếm |
| B9 | Nhấp đúp *Duyệt* ở nhánh cuối | Một dòng *Duyệt*, một dòng *Kết thúc*, 409 cho lượt hai (giữ luật `claim_task`) |
| B10 | Phiếu chạy theo bản chụp cũ không có `branch_mode` | Chạy như chế độ 0, không lỗi |
| B11 | Trả lại khi 4/6 xong, gửi lại, cờ bật | Phiên mới: Pháp lý và bốn nhánh *Giữ kết quả lần trước*, hai nhánh mở việc |
| B12 | Như B11 nhưng cờ tắt | Duyệt lại từ đầu |
| B13 | Từ chối rồi gửi lại, cờ bật | Duyệt lại từ đầu |
| B14 | Gửi lại sau khi luồng đổi cấu trúc | Bước không còn trong bản chụp cũ thì duyệt lại |
| B15 | Hook `on_branch_approved` | Gọi một lần mỗi nhánh với đúng `branch_code`; hook lỗi không làm mất chữ ký |
| B16 | Đọc thẻ lịch sử phiếu 6 nhánh | `branches` đủ sáu, đúng trạng thái; không quá 4 truy vấn |
| B17 | Đổi thứ tự bước trên màn rồi sửa người duyệt của một nhánh khi phiếu đang chạy | Bản chụp của phiếu giữ `seq` cũ của nhánh |
| B18 | Rút khi chưa ai duyệt / khi một nhánh đã duyệt | Được / bị chặn như cũ |

Bài kiểm chạy trên SQLite và MySQL tạm (B7, B9, B17 bắt buộc có trên MySQL vì có khóa hàng).

## 12. Rủi ro và câu hỏi cho A1

| Rủi ro | Cách giảm |
|---|---|
| Đường cũ đổi hành vi | Chế độ 0 giữ nguyên thân hàm cũ; bài canh so từng dòng với kết quả trước khi sửa; lên dev riêng lượt (a) và Agent 4 bấm thật từng loại |
| Phiếu đang chạy lúc lên bản | Bản chụp cũ đọc bằng `getattr` có mặc định (B10); việc cũ `node_id` NULL đi đường cũ |
| Nhánh rỗng bị tính là xong | Luật 3.3 và bài B7 |
| Sửa luồng giữa chừng dời nhánh | `_patch_snapshot` giữ `seq`, `branch_key` (B17) |
| Nhóm lớn sinh nhiều việc, nhiều thư | Giữ như đặt xe; Agent 4 đo ca nhóm lớn |

Câu hỏi (em nghiêng phương án A):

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
