# Mỗi bản nháp chỉ tạo một phiếu khi xác nhận qua MCP

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (Agent 6 viết) | Chờ Agent khác rà với mã nguồn, chưa lập trình | bao-CR-810 |

Cỡ việc: **lớn** (bảng mới, đụng đường tạo mọi loại phiếu qua AI). Mã đọc tại `60f150fed`. Nguồn: sổ task
`TRO-LY-XAC-NHAN-MOT-LAN-DE-SAU-2412-2`.

## 1. Mục đích

Nhân sự dùng ChatGPT hoặc Claude nối với ERP qua **cổng MCP** (cửa để ứng dụng AI bên ngoài gọi công cụ của ERP). Muốn tạo phiếu thì đi
hai bước: AI gọi công cụ soạn nháp, người dùng xem và đồng ý, rồi AI gọi `confirm_draft` để tạo thật.

Bước hai có thể bị gọi hai lần: mạng chập chờn, ứng dụng AI tự thử lại, hoặc model tưởng lần đầu hỏng. Hiện nay mỗi lần gọi ra một phiếu.
Làm xong việc này thì **một bản nháp chỉ ra một phiếu**; gọi lại thì nhận đúng phiếu đã lập, kèm câu nói rõ là không lập thêm.

## 2. Người dùng thấy gì

Ví dụ: người dùng nhờ ChatGPT lập đề nghị thanh toán ba khoản nợ. ChatGPT gọi `confirm_draft`, ERP lập YCTT00120 nhưng câu trả lời về chậm,
ChatGPT gọi lại.

| | Hiện nay | Sau khi sửa |
|---|---|---|
| Số phiếu | YCTT00120 và YCTT00121, giống hệt nhau | Chỉ YCTT00120 |
| Câu ChatGPT nhận ở lần hai | Đã tạo YCTT00121 | *Bản nháp này đã lập YCTT00120 trước đó, không lập thêm.* kèm link |
| Người dùng phải làm | Tự phát hiện và xóa phiếu thừa | Không phải làm gì |

Muốn lập **hai phiếu giống nhau thật** (ví dụ xuất hai đợt cùng mã, cùng số): nhờ AI soạn nháp lần nữa rồi xác nhận. Bản nháp mới là
bản nháp khác, nên ra phiếu thứ hai bình thường. Không ai bị chặn.

## 3. Hiện trạng trong mã

| Chỗ | Đã có chốt chưa |
|---|---|
| Trợ lý web, thẻ phiếu kho | Có, từ `5709556ac` |
| `confirm_draft` loại sửa, xóa, duyệt, xác nhận phiếu kho | Có: mã ký 15 phút và so dấu trạng thái phiếu |
| `confirm_draft` loại quản trị skill, khóa AI | Có: mã ký và dấu tập khóa (`mcp_admin.py`) |
| Bot Telegram | Có: `agent_hub/service.py` ghi *đã dùng nháp* và lưu trước khi tạo phiếu. **Không cần sửa** |
| `confirm_draft` loại lần nhận hàng, nhập báo giá | Một phần: gọi lại thì báo *đơn đã có người ghi, soạn nháp mới*. Câu này xúi AI soạn nháp mới và ghi trùng |
| `confirm_draft` nghỉ phép, nghỉ bù, YCBG, YCMH, hỗ trợ, đặt xe, duyệt dấu, đề nghị thanh toán, phiếu kho | **Chưa có** |

Có thêm một đường dẫn tới phiếu trùng: `submit=true`, phiếu lập được nhưng gửi duyệt lỗi, thì `_confirm_draft` chỉ trả `error`, **không nói
phiếu đã có**. Model đọc thấy lỗi sẽ gọi lại từ đầu.

## 4. Cách làm

Nguyên tắc: **ghi dấu và lưu trước, tạo phiếu sau**, giống cách bot Telegram đang làm (`agent_hub/service.py`, đoạn *Chốt dấu TRƯỚC khi ghi
phiếu*). Đã cân nhắc ghi dấu trong cùng giao dịch với phiếu và **không chọn**, vì ba lý do đọc từ mã:

- Các hàm tạo phiếu tự lưu và tự hoàn tác bên trong (`audit.record` lưu ngay; `payment_request/service.py`, `leave/comp_request_service.py`,
  `stock/controller.py` có `rollback`). Một lần hoàn tác giữa chừng sẽ xóa luôn dấu mà không ai biết, lần gọi sau lại lập phiếu.
- Lần gọi thứ hai sẽ phải đứng chờ lần đầu xong, có thể quá 30 giây chờ của cổng B. Dấu lưu trước thì lần hai được trả lời ngay.
- Dấu lưu trước cho phân biệt *đang ghi* với *đã xong*.

Cái giá phải trả: tạo phiếu bị từ chối thì phải gỡ dấu, như bot đổi sang *đã bỏ nháp*.

### 4.1. Bảng mới ở DB ERP

`tab_assistant_once`. Tên cố ý không mở đầu bằng `tab_agent_` để bảng nằm ở DB ERP (`core/agent_tables.py`). Chỉ cần **một** migration ở
chuỗi ERP, không đụng `migrations_agent`.

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `user_id` | BIGINT | Người xác nhận |
| `once_key` | VARCHAR(64) | Dấu của bản nháp |
| `kind` | VARCHAR(20) | Loại phiếu (`leave`, `payment`, `stock_doc`...) |
| `state` | SMALLINT | 1 đang ghi, 2 đã xong (IntEnum) |
| `entity_id` | BIGINT, mặc định 0 | Id phiếu; nhiều phiếu thì id phiếu đầu |
| `doc_code` | VARCHAR(500) | Mã phiếu; đề nghị thanh toán có thể tách nhiều mã, ngăn bằng dấu phẩy |
| `submitted` | BOOLEAN, mặc định sai | Đã gửi duyệt chưa |
| cột chung | | `AuditMixin` |

Ràng buộc duy nhất `(user_id, once_key)`. Đây là chốt thật: hai lần gọi cùng lúc thì chỉ một lần chèn được.

### 4.2. Dấu của bản nháp

- Cổng MCP, `call_tool`: kết quả của công cụ soạn nháp có `draft` là dict thì thêm `draft["draft_id"]` là 16 ký tự ngẫu nhiên. Đặt
  **trước** nhánh `draft_payment_request` vì nhánh này trả về sớm.
- `once_key` = sha256 của `kind` và bản nháp nhận được, sau khi chuẩn hóa: khóa xếp theo thứ tự, chữ về Unicode NFC, số nguyên viết dạng
  thập phân (`5.0`) về `5`. ERP tính, cổng MCP không tính, để chỉ có một nơi quyết.
- Bản nháp **có** `draft_id`: dấu không hết hiệu lực. **Không có** (model bỏ mất trường, hoặc nháp soạn trước lúc nâng cấp): dấu hết hiệu
  lực sau 15 phút, để hai phiếu giống nhau cách nhau nửa giờ vẫn lập được.
- Bỏ `draft_id` khỏi bản nháp trước khi đưa vào hàm tạo phiếu.
- Người dùng nhờ sửa số lượng trên bản nháp rồi mới xác nhận lần đầu: nội dung khác, dấu khác, lập bình thường.

### 4.3. Hàm chốt

Tệp mới `backend/app/modules/assistant/once.py`, chạy ở ERP. Phác thảo:

```python
def create_once(db, user, kind, draft, source=0) -> dict:
    key, has_id = once_key(kind, draft)
    clean = {k: v for k, v in draft.items() if k != "draft_id"}
    if not has_id:
        delete_older_than(db, user.id, key, minutes=15)
    row = claim(db, user.id, key, kind)            # INSERT rồi commit; IntegrityError -> rollback, trả None
    if row is None:
        return existing(db, user.id, key)          # mục 4.4
    row_id = row.id
    try:
        code, oid = draft_create.create(db, user, kind, clean, source=source)
    except draft_create.DraftError:
        db.rollback()
        release(db, row_id)                        # xóa dấu, commit: sửa xong gọi lại được
        raise
    finish(db, row_id, code, oid)                  # state = 2, commit
    return {"code": code, "id": oid, "already_done": False, "submitted": False}
```

Gỡ dấu khi gặp `DraftError` chỉ đúng nếu lỗi này xảy ra **trước** khi phiếu được lưu. Người lập trình phải soát từng loại phiếu; loại nào
có thể báo lỗi sau khi đã lưu phiếu thì giữ dấu cho loại đó.

Lỗi khác `DraftError` (mã hỏng, máy tắt giữa chừng): dấu ở lại trạng thái *đang ghi*, **không xóa**, vì không biết phiếu đã lưu chưa.

`existing` khi gặp dấu cũ:

| Dấu | Trả về |
|---|---|
| Đã xong, phiếu còn | `code`, `id`, `submitted`, `already_done: true` |
| Đã xong, phiếu đã bị xóa | Lỗi: *Phiếu YCMH00123 lập từ bản nháp này đã bị xóa. Cần phiếu mới thì soạn lại bản nháp.* |
| Đang ghi, chưa tới 2 phút | Lỗi: *Bản nháp này đang được ghi. Chờ khoảng 30 giây rồi gọi lại đúng bản nháp này để lấy kết quả, đừng soạn nháp mới.* |
| Đang ghi, quá 2 phút | Lỗi: *Lần xác nhận trước chưa rõ đã ghi xong chưa. Người dùng mở danh sách phiếu trên web xem trước; chưa có thì soạn lại bản nháp.* |

### 4.4. Nối vào hai chế độ

- `agent_hub/erp.py`: thêm `create_draft_once(db, user, kind, draft, source)` trả dict. `_Local` gọi thẳng `once.create_once`. `_Remote` gọi
  cổng B `/draft/create` với thêm `"once": true`.
- `agent_gateway/controller.py`: `DraftCreateIn` thêm `once: bool = False`. Bật thì đi `create_once`, trả thêm `already_done`, `submitted`.
  Tắt thì như cũ.
- **Giữ nguyên** `erp.create_draft` cho bot và cho việc lấy từ biên bản họp (`meeting_actions.py`). Một cuộc họp có thể sinh hai việc trùng
  tên thật, không được gộp.
- `submit_draft` thành công thì đánh dấu `submitted` cho dòng có cùng người, loại, id phiếu.
- Lệch bản: dịch vụ AI mới gọi ERP cũ thì trường `once` bị bỏ qua, chạy như hôm nay. ERP mới với dịch vụ AI cũ cũng vậy.

### 4.5. Sửa `_confirm_draft` ở `agent_hub/mcp.py`

1. Gọi `create_draft_once` thay `create_draft`.
2. `submit=true`: chỉ gửi duyệt khi `submitted` còn sai. Lần gọi lại sau một lần gửi duyệt hỏng thì **gửi duyệt phiếu đã có**, không tạo
   phiếu mới.
3. Gửi duyệt lỗi thì không trả `error` trơn nữa mà trả: `ok: true`, mã phiếu, link, `submitted: false`, `submit_error` là lý do, và câu
   *Đã lập phiếu X ở Nháp nhưng chưa gửi duyệt được: lý do.*
4. Đề nghị thanh toán giữ nguyên `_payment_created(asked_submit=...)`: loại này không gửi duyệt qua AI, câu *đã bỏ qua submit* phải còn, kể
   cả ở lần gọi lại.
5. `already_done`: dựng kết quả bằng đúng các nhánh hiện có (thanh toán, lần nhận, báo giá, phiếu kho, còn lại), thêm `already_done: true`
   và đặt lên đầu `note` câu *Bản nháp này đã lập X trước đó, không lập thêm. Báo người dùng đúng phiếu này.* Lần nhận hàng và báo giá dùng
   chữ *đã ghi vào*.
6. Mô tả công cụ `confirm_draft` thêm: gửi nguyên `draft`, kể cả `draft_id`; không rõ kết quả thì gọi lại **đúng bản nháp đó**, đừng soạn
   nháp mới.

## 5. Phạm vi không làm

- Không đổi thẻ phiếu kho trên Trợ lý web. Chốt ở đó khóa dòng người dùng rồi mới tra dấu, và dấu lưu cùng lúc với phiếu.
- Không đổi bot Telegram.
- Không chặn người dùng lập hai phiếu giống nhau từ hai bản nháp.

## 6. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Model đổi một chữ trong bản nháp ở lần gọi hai | Dấu khác nên ra phiếu thứ hai, bằng tình trạng hôm nay. Mô tả công cụ dặn gửi nguyên bản |
| Model bỏ `draft_id` chỉ ở lần gọi hai | Như trên. Không thêm luật đoán, vì đoán sai sẽ chặn phiếu hợp lệ |
| Máy tắt giữa lúc ghi | Dấu treo *đang ghi*; người dùng được bảo kiểm trên web. Thà hỏi lại còn hơn lập trùng đề nghị thanh toán |
| ERP xử lý quá 30 giây (thời gian chờ của cổng B) | Lần gọi sau nhận *đang được ghi* hoặc phiếu đã xong. Trước đây ra phiếu trùng |
| Bảng lớn dần | Mỗi lần xác nhận một dòng nhỏ. Chưa cần dọn; vượt 100.000 dòng thì thêm việc dọn dòng quá 90 ngày |
| Lần nhận hàng ghi được ĐMH thứ nhất, lỗi ở ĐMH thứ hai | `DraftError` nói rõ đơn nào đã ghi, dấu được gỡ. Gọi lại thì chốt *đã nhận đổi* có sẵn chặn đơn thứ nhất, không cộng hai lần |

## 7. Quay lui

Đưa mã về bản trước, không cần gỡ bảng: bản cũ không biết bảng này. Có thể quay lui riêng ERP hoặc riêng dịch vụ AI. Muốn gỡ hẳn thì chạy
`downgrade`, chỉ mất dấu chống trùng, không mất phiếu nào.

## 8. Bài kiểm tự động

1. Gọi `confirm_draft` hai lần cùng bản nháp: một phiếu, lần hai `already_done` cùng mã. Chạy cho **từng** loại phiếu ở mục 3.
2. Hai lần gọi cùng lúc trên MySQL thật (theo mẫu `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py`): một phiếu.
3. Hai lần soạn nháp nội dung giống nhau: hai `draft_id`, hai phiếu.
4. Không có `draft_id`: trong 15 phút ra một phiếu; quá 15 phút ra phiếu thứ hai.
5. Bản nháp đảo thứ tự khóa, `5` thành `5.0`: cùng dấu.
6. `DraftError` lần đầu, sửa quyền rồi gọi lại cùng bản nháp: lập được.
7. Lỗi lạ giữa chừng: dấu còn, gọi lại không lập phiếu, câu trả lời đúng bảng 4.3.
8. `submit=true` lỗi ở bước gửi duyệt: kết quả có mã phiếu; gọi lại thì gửi duyệt đúng phiếu đó.
9. Chế độ tách (`AGENT_MODE=service`): bài 1 qua cổng B, theo mẫu `test_agent_hub_nhat_ky_qua_cong_b_cr226.py`.
10. Hai người khác nhau, cùng nội dung bản nháp: hai phiếu.
11. Sửa `test_cong_mcp_confirm_draft_va_report_issue`: bài này thay hàm `draft_create.create` bằng hàm giả nhận bốn tham số, cần nhận thêm
    `source`.

## 9. Việc theo từng Agent

| Agent | Việc |
|---|---|
| Agent 3 | Toàn bộ mục 4, bài kiểm mục 8, sửa đoạn cuối mục `draft_stock_doc` ở `doc/agent-hub/06-cong-mcp.md`, đóng sổ task |
| Agent 4 | Rà mã sau khi đẩy; chạy [phieu-kiem.md](phieu-kiem.md) phần đọc kết quả |
| A1 | Dựng ERP và dịch vụ AI; chạy phần cần khóa MCP |
