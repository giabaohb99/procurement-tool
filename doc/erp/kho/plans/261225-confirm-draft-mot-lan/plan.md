# Mỗi bản nháp chỉ tạo một phiếu khi xác nhận qua MCP

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (Agent 6 viết) | Chờ Agent khác rà với mã nguồn, chưa lập trình | bao-CR-810 |
| 0.2 | 25/12/2026 | NSU209 (Agent 6 sửa) | Sửa theo [biên bản rà](bien-ban-ra.md), chờ Agent 4 đọc lại phần đổi. Mục 3, 4, 6, 8 | bao-CR-810 |
| 0.3 | 25/12/2026 | NSU209 (Agent 3 lập trình) | Đã lập trình theo bản 0.2 và hai lưu ý của biên bản rà; sổ task `MCP-CONFIRM-DRAFT-MOT-LAN-2512`. Chờ Agent 4 rà mã, A1 dựng dev | bao-CR-810 |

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
| `confirm_draft` nghỉ phép, nghỉ bù, YCBG, YCMH, hỗ trợ, đặt xe, duyệt dấu, đề nghị thanh toán, phiếu kho, **việc** (`work_task`), **kế hoạch công việc** (`work_plan`) | **Chưa có**. Kế hoạch công việc khi đang bật duyệt thì không ra việc mà ra một đề xuất chờ duyệt; gọi lại là ra đề xuất thứ hai |

Có thêm một đường dẫn tới phiếu trùng: `submit=true`, phiếu lập được nhưng gửi duyệt lỗi, thì `_confirm_draft` chỉ trả `error`, **không nói
phiếu đã có**. Model đọc thấy lỗi sẽ gọi lại từ đầu.

## 4. Cách làm

Nguyên tắc: **ghi dấu và lưu trước, tạo phiếu sau**, giống cách bot Telegram đang làm (`agent_hub/service.py`, đoạn *Chốt dấu TRƯỚC khi ghi
phiếu*). Đã cân nhắc ghi dấu trong cùng giao dịch với phiếu và **không chọn**, vì ba lý do đọc từ mã:

- Các hàm tạo phiếu tự lưu và tự hoàn tác bên trong (`audit.record` lưu ngay; `payment_request/service.py`, `leave/comp_request_service.py`,
  `stock/controller.py` có `rollback`). Một lần hoàn tác giữa chừng sẽ xóa luôn dấu mà không ai biết, lần gọi sau lại lập phiếu.
- Lần gọi thứ hai sẽ phải đứng chờ lần đầu xong, có thể quá 30 giây chờ của cổng B. Dấu lưu trước thì lần hai được trả lời ngay.
- Dấu lưu trước cho phân biệt *đang ghi* với *đã xong*.

Cái giá phải trả: tạo phiếu bị từ chối thì phải gỡ dấu, như bot đổi sang *đã bỏ nháp*. Gỡ khi nào, giữ khi nào: mục 4.3.

### 4.1. Bảng mới ở DB ERP

`tab_assistant_once`. Tên cố ý không mở đầu bằng `tab_agent_` để bảng nằm ở DB ERP (`core/agent_tables.py`). Chỉ cần **một** migration ở
chuỗi ERP, không đụng `migrations_agent`.

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `user_id` | BIGINT | Người xác nhận |
| `once_key` | VARCHAR(64) | Dấu của bản nháp |
| `content_hash` | VARCHAR(64) | Băm nội dung bản nháp; chỉ để biết lần gọi sau có khác nội dung không |
| `kind` | VARCHAR(20) | Loại phiếu (`leave`, `payment`, `stock_doc`...) |
| `state` | SMALLINT | IntEnum: 1 đang ghi, 2 đã xong, 3 lỗi chưa rõ, 4 đã ghi một phần |
| `entity_id` | BIGINT, mặc định 0 | Id phiếu; nhiều phiếu thì id phiếu đầu |
| `doc_code` | TEXT, cho phép null | Mã phiếu; đề nghị thanh toán có thể tách tới 200 mã, ngăn bằng dấu phẩy |
| `message` | TEXT, cho phép null | Câu đã trả cho người dùng khi dừng ở trạng thái 4 |
| `submitted` | BOOLEAN, mặc định sai | Đã gửi duyệt chưa |
| cột chung | | `AuditMixin` |

Ràng buộc duy nhất `(user_id, once_key)`. Đây là chốt thật: hai lần gọi cùng lúc thì chỉ một lần chèn được.

`doc_code` không dùng VARCHAR(500): tràn cột thì bước `finish` hỏng **sau khi phiếu đã lập**.

Dọn: một việc hằng ngày trong `core/celery_app.py` xóa dòng quá 90 ngày, làm ngay từ đầu.

### 4.2. Dấu của bản nháp

- Cổng MCP, `call_tool`: kết quả của công cụ soạn nháp có `draft` là dict thì thêm `draft["draft_id"]` là 16 ký tự ngẫu nhiên. Đặt
  **trước** nhánh `draft_payment_request` vì nhánh này trả về sớm.
- ERP tính dấu, cổng MCP không tính, để chỉ có một nơi quyết:

| Bản nháp | `once_key` | Hạn |
|---|---|---|
| **Có** `draft_id` | sha256 của `kind` và `draft_id`, **không** kèm nội dung | Không hết hạn (tới khi dọn sau 90 ngày) |
| **Không có** (model bỏ mất trường, hoặc nháp soạn trước lúc nâng cấp) | sha256 của `kind` và nội dung đã chuẩn hóa: khóa xếp theo thứ tự, chữ về Unicode NFC, số nguyên viết dạng thập phân (`5.0`) về `5` | 15 phút, để hai phiếu giống nhau cách nhau nửa giờ vẫn lập được |

- Không kèm nội dung khi đã có mã là cố ý: model hay viết lại bản nháp ở lần gọi hai, ví dụ số lượng `5` thành chữ `"5"`. Kèm nội dung thì
  ra dấu khác và lập phiếu thứ hai, đúng lỗi đang muốn chặn.
- Cùng `draft_id` mà `content_hash` khác, và phiếu đã lập: trả phiếu cũ, thêm câu *Nội dung gửi lần này khác bản đã lập. Muốn phiếu khác
  thì soạn nháp mới.*
- Người dùng nhờ sửa số lượng rồi mới xác nhận **lần đầu**: chưa có dấu nên lập theo nội dung mới, bình thường.
- Bỏ `draft_id` khỏi bản nháp trước khi đưa vào hàm tạo phiếu.

### 4.3. Hàm chốt

Lỗi lúc tạo phiếu chia ba loại, mỗi loại một cách xử lý dấu:

| Loại lỗi | Ví dụ | Dấu |
|---|---|---|
| `DraftError`: chắc chắn **chưa lưu gì** | Thiếu quyền; khoản nợ đã trả hết; phiếu kho thiếu tồn | **Gỡ**. Sửa xong gọi lại đúng bản nháp là lập được |
| `DraftKept` (mới, lớp con của `DraftError`): **đã lưu một phần** | Nhận hàng ghi xong ĐMH 1, lỗi ở ĐMH 2. Kế hoạch công việc đã lưu thành đề xuất chờ duyệt | **Giữ**, trạng thái 4, lưu mã đã ghi và câu báo |
| Lỗi khác | Mã hỏng, cơ sở dữ liệu từ chối | **Giữ**, trạng thái 3. Không biết phiếu đã lưu chưa |

`DraftKept` là lớp con nên bot Telegram và nơi khác đang bắt `DraftError` chạy như cũ, không phải sửa. Hai chỗ ném lỗi này:

- `po_receipt_tool.confirm_receipt` (đoạn `except HTTPException` trong vòng lặp ĐMH): `done` có ít nhất một mã thì ném `DraftKept` với
  câu *Đã ghi ĐMH-A. ĐMH-B chưa ghi: lý do. Phần còn lại thì soạn nháp mới, chỉ gồm ĐMH-B.* `done` rỗng thì vẫn `DraftError`. Không gỡ dấu
  được ở ca này: `_check_po` kiểm mọi ĐMH trước khi ghi, nên gọi lại sẽ dừng ngay ở ĐMH-A và báo *Chưa ghi gì*, sai sự thật.
- `draft_create._hold_plan_for_review`: `submit_for_review` đã lưu đề xuất rồi mới báo, nên câu *CHƯA tạo việc: đã lưu thành đề xuất...*
  đổi sang `DraftKept`, chữ giữ nguyên. Nhánh `PlanInvalid` vẫn là `DraftError`.

Nhánh phiếu kho của `draft_create.create` chỉ bắt `HTTPException`. Lỗi kiểm dữ liệu khi dựng `StockDocCreate` xảy ra trước lúc lưu, nên bắt
thêm `ValidationError` ở đó và đổi thành `DraftError`.

Tệp mới `backend/app/modules/assistant/once.py`, chạy ở ERP. Phác thảo:

```python
def create_once(db, user, kind, draft, source=0) -> dict:
    key, content_hash, has_id = once_key(kind, draft)
    clean = {k: v for k, v in draft.items() if k != "draft_id"}
    if not has_id:
        delete_older_than(db, user.id, key, minutes=15)     # tự commit, tách khỏi lệnh chèn để khỏi khóa chéo nhau
    row_id = claim(db, user.id, key, content_hash, kind)    # INSERT rồi commit; trùng khóa -> rollback, trả None
    if row_id is None:
        return existing(db, user.id, key, content_hash)
    try:
        code, oid = draft_create.create(db, user, kind, clean, source=source)
    except draft_create.DraftKept as e:
        db.rollback()
        keep(db, row_id, state=PARTIAL, code=e.codes, oid=e.oid, message=str(e))
        raise
    except draft_create.DraftError:
        db.rollback()
        release(db, row_id)
        raise
    except Exception:
        db.rollback()
        log.exception("confirm_draft %s: lỗi chưa rõ, giữ dấu #%s", kind, row_id)
        keep(db, row_id, state=UNCLEAR)
        raise draft_create.DraftError(UNCLEAR_MESSAGE) from None
    finish(db, row_id, code, oid)                           # state = 2, commit
    return {"code": code, "id": oid, "once_id": row_id, "already_done": False, "submitted": False}
```

- `claim` gặp khóa chéo (MySQL báo 1213) thì hoàn tác và thử lại đúng một lần.
- `UNCLEAR_MESSAGE`: *Chưa rõ phiếu đã ghi xong chưa. Người dùng mở danh sách phiếu trên web xem trước; chưa có thì soạn lại bản nháp.*
- Người lập trình soát từng loại phiếu: loại nào còn báo `DraftError` sau khi đã lưu thì đổi sang `DraftKept`.

`existing` khi gặp dấu cũ:

| Dấu | Trả về |
|---|---|
| 2, phiếu còn | `code`, `id`, `once_id`, `submitted`, `already_done: true` |
| 2, phiếu đã bị xóa | Lỗi: *Phiếu YCMH00123 lập từ bản nháp này đã bị xóa. Cần phiếu mới thì soạn lại bản nháp.* |
| 4 | Lỗi: *Bản nháp này đã xử lý trước đó.* kèm nguyên câu đã lưu ở `message` |
| 1, chưa tới 2 phút | Lỗi: *Bản nháp này đang được ghi. Chờ khoảng 30 giây rồi gọi lại đúng bản nháp này để lấy kết quả, đừng soạn nháp mới.* |
| 3, hoặc 1 đã quá 2 phút (máy tắt giữa chừng) | `UNCLEAR_MESSAGE` |

### 4.4. Nối vào hai chế độ

- `agent_hub/erp.py`: thêm `create_draft_once(db, user, kind, draft, source)` trả dict. `_Local` gọi thẳng `once.create_once`. `_Remote` gọi
  cổng B `/draft/create` với thêm `"once": true`.
- `agent_gateway/controller.py`: `DraftCreateIn` thêm `once: bool = False`. Bật thì đi `create_once`, trả thêm `already_done`, `submitted`.
  Tắt thì như cũ.
- **Giữ nguyên** `erp.create_draft` cho bot và cho việc lấy từ biên bản họp (`meeting_actions.py`). Một cuộc họp có thể sinh hai việc trùng
  tên thật, không được gộp.
- `submit_draft` nhận thêm `once_id` (mặc định 0). Gửi duyệt xong thì đánh dấu `submitted` theo **id dòng dấu**, sau khi kiểm dòng đó của
  chính người gọi. Không tìm theo loại và id phiếu, vì hai cột đó không có chỉ mục.
- Chế độ tách, ERP trả lời quá 30 giây: `_Remote.create_draft_once` bắt riêng `ReadTimeout` và trả câu *Chưa nhận được kết quả từ ERP. Chờ
  khoảng 30 giây rồi gọi lại đúng bản nháp này, đừng soạn nháp mới.* Hiện nay model chỉ thấy *Không gọi được ERP (ReadTimeout)* và dễ đi
  soạn nháp khác.
- Kênh ghi vào sổ thay đổi: cổng B đang ghi cứng là Telegram (`GATEWAY_SOURCE`). Thân `/draft/create` thêm `source`, dịch vụ AI gửi đúng
  kênh MCP; thiếu trường này thì giữ như cũ.
- Lệch bản: dịch vụ AI mới gọi ERP cũ thì trường `once` bị bỏ qua, chạy như hôm nay. ERP mới với dịch vụ AI cũ cũng vậy.

### 4.5. Sửa `_confirm_draft` ở `agent_hub/mcp.py`

1. Gọi `create_draft_once` thay `create_draft`.
2. `submit=true`: chỉ gửi duyệt khi `submitted` còn sai. Lần gọi lại sau một lần gửi duyệt hỏng thì **gửi duyệt phiếu đã có**, không tạo
   phiếu mới. Truyền `once_id` cho `submit_draft`.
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

- Không đổi thẻ phiếu kho trên Trợ lý web. Chốt ở đó khóa dòng người dùng rồi mới tra dấu, và dấu lưu cùng lúc với phiếu. Hai kiểu chốt
  chạy song song; Agent 3 ghi sổ việc để sau: chuyển thẻ web sang bảng này.
- Không đổi bot Telegram.
- Không chặn người dùng lập hai phiếu giống nhau từ hai bản nháp.

## 6. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Model đổi nội dung bản nháp ở lần gọi hai mà còn giữ `draft_id` | Trả phiếu đã lập, kèm câu nội dung có khác |
| Model bỏ `draft_id` chỉ ở lần gọi hai | Dấu khác nên ra phiếu thứ hai, bằng tình trạng hôm nay. Mô tả công cụ dặn gửi nguyên bản. Không thêm luật đoán, vì đoán sai sẽ chặn phiếu hợp lệ |
| Máy tắt giữa lúc ghi | Dấu treo *đang ghi*; người dùng được bảo kiểm trên web. Thà hỏi lại còn hơn lập trùng đề nghị thanh toán |
| ERP xử lý quá 30 giây (thời gian chờ của cổng B) | Lần gọi sau nhận *đang được ghi* hoặc phiếu đã xong. Trước đây ra phiếu trùng |
| Bảng lớn dần | Mỗi lần xác nhận một dòng nhỏ; việc hằng ngày xóa dòng quá 90 ngày. Gọi lại một bản nháp cũ hơn 90 ngày thì lập được phiếu mới, chấp nhận |
| Lần nhận hàng ghi được ĐMH thứ nhất, lỗi ở ĐMH thứ hai | Giữ dấu, nói rõ đơn nào đã ghi, đơn nào chưa. Gọi lại thì nhận đúng câu đó, không cộng hai lần |
| Lỗi chưa rõ mà thật ra chưa lưu gì | Người dùng phải soạn lại bản nháp. Chấp nhận, vì ngược lại là lập trùng |

## 7. Quay lui

Đưa mã về bản trước, không cần gỡ bảng: bản cũ không biết bảng này. Có thể quay lui riêng ERP hoặc riêng dịch vụ AI. Muốn gỡ hẳn thì chạy
`downgrade`, chỉ mất dấu chống trùng, không mất phiếu nào.

## 8. Bài kiểm tự động

1. Gọi `confirm_draft` hai lần cùng bản nháp: một phiếu, lần hai `already_done` cùng mã. Chạy cho **từng** loại phiếu ở mục 3.
2. Hai lần gọi cùng lúc trên MySQL thật (theo mẫu `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py`): một phiếu.
3. Hai lần soạn nháp nội dung giống nhau: hai `draft_id`, hai phiếu.
4. Không có `draft_id`: trong 15 phút ra một phiếu; quá 15 phút ra phiếu thứ hai.
5. Có `draft_id`: đảo thứ tự khóa, `5` thành `"5"`, thêm khoảng trắng, bỏ trường null: vẫn một phiếu, câu trả lời có dòng *nội dung khác*.
   Không có `draft_id`: đảo khóa, `5` thành `5.0` thì cùng dấu.
6. `DraftError` lần đầu, sửa quyền rồi gọi lại cùng bản nháp: lập được.
7. Lỗi lạ giữa chừng: trạng thái 3 ngay ở lần đầu, gọi lại không lập phiếu, câu trả lời là `UNCLEAR_MESSAGE`.
   Nhận hàng hai ĐMH, giả lỗi ở ĐMH thứ hai: trạng thái 4; gọi lại không ghi gì thêm, câu nêu đúng ĐMH đã ghi. Lỗi ngay ở ĐMH thứ nhất: dấu
   được gỡ. Kế hoạch công việc khi bật duyệt: gọi hai lần, một đề xuất.
8. `submit=true` lỗi ở bước gửi duyệt: kết quả có mã phiếu; gọi lại thì gửi duyệt đúng phiếu đó. `submit=true` thành công, gọi lần hai: không
   gửi duyệt lần nữa. `once_id` của người khác: không đánh dấu được.
9. Chế độ tách (`AGENT_MODE=service`): bài 1 qua cổng B, theo mẫu `test_agent_hub_nhat_ky_qua_cong_b_cr226.py`.
10. Hai người khác nhau, cùng nội dung bản nháp: hai phiếu.
11. Sửa `test_cong_mcp_confirm_draft_va_report_issue`: bài này thay hàm `draft_create.create` bằng hàm giả nhận bốn tham số, cần nhận thêm
    `source`.

## 9. Việc theo từng Agent

| Agent | Việc |
|---|---|
| Agent 3 | Toàn bộ mục 4, bài kiểm mục 8, sửa đoạn cuối mục `draft_stock_doc` ở `doc/agent-hub/06-cong-mcp.md`, đóng sổ task, ghi việc để sau ở mục 5 |
| Agent 4 | Rà mã sau khi đẩy; chạy [phieu-kiem.md](phieu-kiem.md) phần đọc kết quả |
| A1 | Dựng ERP và dịch vụ AI; chạy phần cần khóa MCP |
