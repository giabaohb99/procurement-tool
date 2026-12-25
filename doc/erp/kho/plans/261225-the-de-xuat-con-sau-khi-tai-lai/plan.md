# Thẻ đề xuất của Trợ lý còn nguyên sau khi tải lại trang

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (Agent 6 viết) | Chờ Agent khác rà với mã nguồn, chưa lập trình | bao-CR-810 |
| 0.2 | 25/12/2026 | NSU209 (Agent 6 sửa) | Sửa theo [biên bản rà](bien-ban-ra.md), chờ Agent 4 đọc lại phần đổi. Mục 2, 4, 6, 8, 9 | bao-CR-810 |
| 0.3 | 25/12/2026 | NSU209 (Agent 3 làm) | Phần máy chủ 4.1 - 4.3 đã làm ở erp-v2, bài kiểm 1 - 7. Lệch nhỏ so với bản viết: migration ERP nối sau `asonce810` (không còn `attrsec895`), chuỗi agent là `agent0018`; khoảng giờ tìm dấu nới thêm một phút mỗi đầu cho lệch đồng hồ; hai loại thẻ *Tạo mã* và *sửa danh mục gốc* (duoc-CR-902/903) cũng trả `used` khi có dấu. Mục 4.4 chờ Agent 2 | bao-CR-810 |

Cỡ việc: **lớn** (thêm cột ở hai cơ sở dữ liệu, thêm hai đường API). Mã đọc tại `60f150fed`.

## 1. Mục đích

Trợ lý trả lời xong thì hiện một **thẻ đề xuất** dưới khung chat, ví dụ thẻ *Lập phiếu nháp*. Thẻ là chỗ duy nhất có nút bấm để
việc được làm thật. Hiện nay tải lại trang (F5), đóng trình duyệt rồi mở lại, hoặc sang máy khác thì thẻ biến mất. Câu chat vẫn
còn và vẫn bảo *bấm Lập phiếu nháp trên thẻ bên dưới*, nhưng bên dưới không có thẻ nào.

Làm xong việc này thì:

- tải lại trang vẫn thấy đúng thẻ của câu trả lời cuối cùng;
- thẻ nói đúng tình trạng: còn bấm được, đã dùng rồi, đã quá hạn, hay phiếu đã đổi;
- không ai lập trùng phiếu vì mất thẻ rồi hỏi lại từ đầu.

## 2. Người dùng thấy gì

Ví dụ: 09:00 thủ kho gõ *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái*. Trợ lý hiện thẻ *Đề xuất lập Phiếu xuất*.

| Tình huống | Hiện nay | Sau khi sửa |
|---|---|---|
| 09:02 bấm F5, chưa bấm nút trên thẻ | Mất thẻ | Thẻ hiện lại đủ tóm tắt, cảnh báo, nút **Lập phiếu nháp** và **Bỏ qua** |
| 09:03 đã lập PX00090, rồi F5 | Mất thẻ, không biết đã lập chưa | *Đề xuất này đã lập phiếu PX00090 trước đó, không lập thêm.* và nút **Mở phiếu** |
| 09:03 đã lập PX00090, sau đó phiếu bị hủy, rồi F5 | Mất thẻ | *Đề xuất này đã lập phiếu PX00090 trước đó; phiếu nay đã hủy.* và nút **Mở phiếu** |
| 09:20 mới F5, chưa bấm nút lần nào (quá 15 phút) | Mất thẻ | Tóm tắt còn đọc được, **không có** nút lập phiếu. Câu: *Đề xuất đã quá 15 phút nên không bấm được nữa. Nhắn Trợ lý "soạn lại" để có đề xuất mới.* |
| Thẻ *Xác nhận sửa*, phiếu đã được sửa hoặc đã đổi rồi F5 | Mất thẻ | *Đề xuất này đã dùng rồi, hoặc phiếu đã đổi sau lúc đề xuất.* và nút **Mở phiếu** |
| Bấm **Bỏ qua** rồi F5 | Không có thẻ | Vẫn không có thẻ |
| Hỏi thêm một câu khác, câu đó không có đề xuất | Thẻ cũ được gỡ | Như cũ: thẻ chỉ đi với câu trả lời cuối cùng |
| Nút **Tải báo cáo** (Trợ lý xuất Word, Excel) rồi F5 | Mất nút | Nút còn, tải được |

Áp dụng cho cả năm loại thẻ (sửa / xóa phiếu, lập bộ tài khoản, duyệt phiếu, lập phiếu kho nháp, xác nhận phiếu kho) và ở cả bong
bóng chat lẫn trang `/assistant`.

**Không làm đợt này:** nút *Tạo yêu cầu báo giá*, *Tạo yêu cầu mua hàng*, *Tạo đơn nghỉ phép*, *Tạo đề nghị thanh toán* (nút mở
form điền sẵn) vẫn mất sau khi tải lại. Phiếu do form tạo ra không báo ngược về Trợ lý, nên nếu giữ nút thì người đã tạo phiếu rồi
vẫn thấy nút *Tạo* và dễ tạo lần hai. Điều phối đã chốt ngày 25/12; xem [mục 10](#10-việc-để-sau).

## 3. Vì sao thẻ mất

- `assistant/conversation.py`, hàm `chat`: chỉ lưu chữ của câu trả lời, `tool_calls` (nơi chứa thẻ) trả về giao diện rồi bỏ.
- Giao diện nhớ thẻ trong bộ nhớ của tab (`frontend-v2/src/modules/assistant/utils/proposal-results.ts`), tải lại trang thì trống.
- Khi ERP và dịch vụ AI tách riêng (dev, prod), tin nhắn nằm ở cơ sở dữ liệu `agent_hub`, còn nút xác nhận chạy ở ERP
  (`ERP_LOCAL_PATHS` trong `assistant/controller.py`). Vì vậy bên lưu thẻ **không biết** thẻ đã bấm hay chưa.

Cách giải: dịch vụ AI lưu nội dung thẻ; lúc mở lại, giao diện hỏi ERP tình trạng của thẻ. Hai bên không phải ghi chéo dữ liệu.

## 4. Cách làm

### 4.1. Lưu thẻ cùng tin nhắn (Agent 3)

Thêm một cột vào `tab_assistant_message`:

| Cột | Kiểu | Nội dung |
|---|---|---|
| `offers` | MEDIUMTEXT, **cho phép null** | JSON danh sách lượt gọi công cụ có thẻ hoặc có tệp; null hoặc rỗng là không có |

- Khai trong model: `Text().with_variant(mysql.MEDIUMTEXT(), "mysql")`, giống `ai_skill/model.py`. Không dùng `Text` thường: phiếu
  kho 500 số seri có mã ký dài, trần 64 KB dễ chạm.
- **Hai migration cùng nội dung**, chỉ thêm khi chưa có cột: chuỗi ERP nối sau `attrsec895`, chuỗi `migrations_agent` nối sau
  `agent0017`. Chạy lại `alembic heads` trước khi đẩy vì hai chuỗi có thể đã dài thêm.
- Cho phép null là cố ý: MySQL không cho cột TEXT có giá trị mặc định, nên cột không null sẽ làm bản mã cũ (không biết cột này) lỗi khi
  thêm tin nhắn. Bản cũ còn chạy trong lúc dựng và khi quay lui.
- Trong `chat`, dựng nội dung cột từ `result["tool_calls"]`:

```python
OFFERS_MAX = 200_000   # ký tự; dài hơn thì không lưu, thẻ mất khi tải lại như trước

def _offers_json(tool_calls) -> str:
    keep = []
    for c in tool_calls or []:
        kept = {k: dict(c[k]) for k in ("proposal", "file") if isinstance(c.get(k), dict)}
        if not kept:
            continue
        kept.get("file", {}).pop("download_once_path", None)      # đường tải không cần đăng nhập, không lưu
        keep.append({"name": c.get("name"), "rows": c.get("rows"), **kept})
    text = json.dumps(keep, ensure_ascii=False, default=str) if keep else ""
    return text if len(text) <= OFFERS_MAX else ""
```

- Lưu thẻ hỏng không được làm hỏng câu trả lời: lỗi dựng JSON thì lưu rỗng và ghi một dòng log.
- `GET /api/assistant/conversations/{id}`: **chỉ tin cuối cùng** của hội thoại mang `offers` (danh sách, rỗng nếu là tin người dùng),
  các tin khác trả danh sách rỗng. Giao diện chỉ dùng tin cuối, trả cả lịch sử thì nặng vô ích.
- `offers` **không** đưa vào lịch sử gửi cho model.
- Ghi tin trợ lý mới thì xóa `offers` của các tin trước trong cùng hội thoại (một câu `UPDATE`, cùng giao dịch). Chỉ tin cuối được hiện thẻ
  nên giữ của tin cũ chỉ tốn chỗ, và mã ký không nằm lại lâu trong cơ sở dữ liệu.
- `chat` giữ lại tin trợ lý vừa thêm và trả thêm **`message_id`** là id của tin đó. Giao diện cần id này để **Bỏ qua** thẻ của lượt vừa trả
  lời; hiện nay `chat` không trả id nào.

### 4.2. Bỏ qua thẻ (Agent 3)

`DELETE /api/assistant/messages/{message_id}/offers`: kiểm tin thuộc hội thoại của chính người gọi (`get_owned`), rồi **chỉ
bỏ phần `proposal`** trong cột, giữ phần `file` (tin có cả thẻ lẫn tệp thì nút **Tải báo cáo** còn). Không còn gì thì để null. Trả thành công. Không phải của mình hoặc không có thì 404. Đường này đi qua proxy sang dịch vụ AI như các đường hội thoại khác,
**không** thêm vào `ERP_LOCAL_PATHS`.

### 4.3. Hỏi tình trạng thẻ (Agent 3)

`POST /api/assistant/proposal-status`, thân `{"token": "..."}`. Dùng POST để mã ký không nằm trên đường dẫn. **Chỉ đọc**, không
ghi gì. Chạy ở ERP: **thêm vào `ERP_LOCAL_PATHS`**, quên bước này thì dev và prod sẽ hỏi nhầm cơ sở dữ liệu `agent_hub` và trả 500
(đúng lỗi đã gặp ngày 24/12 với `confirm-update`).

Kết quả: `{"state": "...", "message": "...", "result": {...} | null}`.

| `state` | Khi nào | `result` |
|---|---|---|
| `open` | Còn hạn, chưa dùng, phiếu chưa đổi | null |
| `used` | Biết chắc mã ký này đã làm xong việc. Riêng lập bộ tài khoản: tài khoản **đã đúng như đề xuất**, không cần biết do ai | Cùng dạng kết quả của lần bấm, có `already_done: true` |
| `changed` | Phiếu hoặc tài khoản không còn như lúc đề xuất | null |
| `expired` | Quá 15 phút hoặc mã ký không đọc được | null |

Hàm `proposal_status` đặt trong `tools/update_tool.py`. Giải mã xong thì **rẽ nhánh trước**: mã lập bộ tài khoản ghi loại ở khóa `k`
(`account_setup_tool.PROPOSAL_KIND`), bốn loại kia ghi ở khóa `a`. Thứ tự kiểm:

1. Giải mã **không** xét hạn. Không đọc được thì `expired`. Mã của người khác thì 403.
2. Xét **đã dùng** trước khi xét hạn, để ba ngày sau mở lại vẫn thấy *Đã lập phiếu PX00090*:
   - Truy vấn hẹp: thêm điều kiện người tạo là chính người gọi và `created_at` nằm trong khoảng từ lúc ký đến lúc ký cộng 16 phút (lấy
     giờ ký bằng `extract_timestamp` của Fernet). Mã ký chỉ bấm được trong 15 phút nên dấu không thể nằm ngoài khoảng này; mã đã quá hạn cũng
     chỉ đọc một khoảng ngắn của nhật ký, không quét cả bảng.
   - Giờ ký là UTC, còn `created_at` theo múi giờ của MySQL. So **trong SQL** bằng `FROM_UNIXTIME(giờ ký)` để hai bên cùng múi giờ, đừng tự cộng
     7 tiếng trong Python. Lệch múi thì máy không thấy dấu và báo nhầm *quá hạn*. Đặt phép đổi giờ vào một hàm nhỏ, vì bài kiểm chạy trên
     SQLite không có `FROM_UNIXTIME`.
   - `stock_draft`: `_used_proposal` có dòng thì `used`, kết quả lấy từ `_already_created`. Hàm này hiện không xét trạng thái phiếu: phiếu đã
     hủy thì thêm vào câu *; phiếu nay đã hủy* (mục 2). Phiếu đã bị xóa thì hàm này ném 409: đổi
     thành `changed` với câu *Phiếu lập từ đề xuất này không còn.*
   - `stock_confirm`: `_confirmed_by` có dòng thì `used` (đã lọc theo id phiếu có chỉ mục, không cần khoảng giờ). Tách đoạn dựng kết quả `already_done` trong `confirm_stock_confirm` thành
     một hàm để hai nơi dùng chung.
   - Lập bộ tài khoản: dùng `_proposal_state` của [thiết kế BM-037](../261225-the-bo-tai-khoan-bam-lai/plan.md); trạng thái hiện tại đã
     trùng đề xuất thì `used`, câu *Tài khoản đã đúng như đề xuất.* Không nói *đã dùng*, vì có thể người khác đã sửa đúng như vậy.
   - Thẻ sửa phiếu và thẻ duyệt không để lại dấu theo mã ký, nên không phân biệt được *đã dùng* với *người khác vừa sửa*. Hai thẻ này
     chỉ có `open`, `changed`, `expired`; câu của `changed` nói cả hai khả năng.
3. Quá hạn thì `expired`.
4. So dấu trạng thái: sửa phiếu dùng `_state_sig` của `update_tool`; duyệt phiếu dùng `_state_sig` của `approval_action_tool`; xóa
   phiếu xét phiếu còn hay đã xóa; xác nhận phiếu kho xét phiếu còn Nháp hay không (không chạy xem trước, việc đó nặng và lúc bấm máy
   vẫn kiểm đủ). Lệch thì `changed`.
5. Còn lại là `open`.

Việc này **phải lên sau hoặc cùng lúc với BM-037**. Thẻ lập bộ tài khoản hiện là thẻ duy nhất máy chủ không chặn bấm lại; cho nó sống qua
tải lại trang trước khi vá thì lỗi ghi đè vai trò dễ gặp hơn (biên bản rà gộp 25/12, mục R1).

Nút bấm vẫn đi đường cũ và vẫn kiểm lại từ đầu. Đường này chỉ để **hiện cho đúng**, không phải để cho phép.

### 4.4. Giao diện (Agent 2)

- `types/assistant.ts`: `AssistantMessage` thêm `offers?: AssistantToolCall[]`.
- Thẻ hiện theo thứ tự: thẻ của lượt vừa trả lời (như hiện nay), không có thì thẻ của **tin cuối** trong hội thoại, đọc bằng chính
  `pickUpdateOffer` và `pickFileOffer` sẵn có (đưa vào `{conversation_id, tool_calls: offers}`).
- Bỏ phần nhớ `offers` theo hội thoại trong `proposal-results.ts` (`rememberConversationOffer`, `recallConversationOffer`), vì đã có
  nguồn từ máy chủ. Giữ phần `results` nhớ kết quả theo mã ký. **Giữ** danh sách `REBUILDABLE_KINDS`
  (bản vá 2dcab661a) làm cửa lọc cho thẻ lấy từ máy chủ, và mở rộng thêm thẻ sửa, xóa phiếu và thẻ duyệt.
- **Thẻ lập bộ tài khoản đứng ngoài danh sách này** cho tới khi BM-037 đã gộp vào erp-v2. Thêm nó vào là một commit riêng, làm sau, ghi mã
  commit BM-037 trong lời commit. Trước đó máy chủ chưa chặn bấm lại, nên hiện nút sau F5 là mở lại đúng lỗi ghi đè vai trò.
- Thẻ lấy từ máy chủ thì gọi `proposal-status` một lần trước khi hiện nút:
  - đang hỏi: hiện tóm tắt, nút mờ;
  - `open`: thẻ bình thường;
  - `used`: `rememberProposalResult(token, result)` rồi để thẻ tự vẽ trạng thái đã xong. Hai thẻ *sửa phiếu*, *duyệt phiếu* và *lập bộ
    tài khoản* hiện giữ trạng thái xong trong chính thẻ, cần đọc thêm `recallProposalResult` như thẻ phiếu kho;
  - `changed`, `expired`: tóm tắt còn, bỏ nút chính, hiện câu của máy chủ, nút **Mở phiếu** nếu thẻ có `url`, nút **Bỏ qua**;
  - hỏi tình trạng bị lỗi (mạng, 5xx): bốn loại thẻ phiếu thì hiện thẻ bình thường, máy chủ vẫn chặn khi bấm. Thẻ lập bộ tài khoản thì
    **không hiện nút Xác nhận**, chỉ hiện khi máy trả `open`; câu *Chưa kiểm được đề xuất này còn dùng được không. Tải lại trang để thử lại.*
- **Bỏ qua**: gọi `DELETE .../offers` với `message_id` của lượt vừa trả lời hoặc id của tin cuối, đồng thời bỏ `proposal` của tin đó trong bộ
  nhớ đệm React Query để thẻ không nháy lại. Nút **Tải báo cáo** của cùng tin thì giữ. Gọi hỏng thì vẫn ẩn thẻ, không báo lỗi.
- Sửa chú thích *không lưu DB* ở `types/assistant.ts` và *Tải lại trang thì mất* ở `proposal-results.ts` cho khỏi sai.

## 5. Ba chế độ chạy

| Chế độ | Lưu và đọc thẻ | Hỏi tình trạng, bấm xác nhận |
|---|---|---|
| Nhúng (một tiến trình) | DB ERP | DB ERP |
| Tách: dịch vụ AI (`service`) | DB `agent_hub` | Không làm |
| Tách: ERP (`erp`) | Chuyển tiếp sang dịch vụ AI | DB ERP |

Mã ký giải được ở cả hai bên vì khóa suy từ `JWT_SECRET` dùng chung.

## 6. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Dựng ERP mới mà quên dựng dịch vụ AI | Không có `offers` trả về: thẻ của lượt sống vẫn hiện như cũ, chỉ mất khi tải lại. Không hỏng gì thêm |
| Dựng dịch vụ AI mới mà chưa chạy migration `agent_hub` | Lưu tin nhắn lỗi, Trợ lý không trả lời được. Bắt buộc chạy `alembic_agent upgrade` **trước** khi chạy mã mới (`agenthub_dev.sh` đã làm) |
| Mã ký nằm trong cơ sở dữ liệu | Chỉ dùng được trong 15 phút, chỉ bởi đúng người đó sau khi đăng nhập; hội thoại vốn là dữ liệu riêng của người đó |
| Người dùng mất quyền sau khi có thẻ | Thẻ cũ vẫn đọc được như chữ trong hội thoại; bấm thì máy chủ kiểm lại quyền và từ chối |
| Hai tab cùng mở một thẻ | Chốt dùng một lần ở máy chủ đã có; tab kia nhận `already_done` |

## 7. Quay lui

Đưa mã ERP và dịch vụ AI về bản trước. Không cần chạy `downgrade`: cột `offers` cho phép null nên bản cũ vẫn thêm tin nhắn bình thường,
cột để lại vô hại.

## 8. Bài kiểm tự động

1. `chat` có đề xuất: cột `offers` có `proposal`, không có `args`, `draft` và `download_once_path`. Không có đề xuất: cột rỗng. Kết quả có
   `message_id` đúng tin trợ lý. Hỏi câu kế: `offers` của tin trước thành null.
2. Đọc hội thoại: chỉ tin cuối có `offers`; người khác đọc thì 404.
3. `offers` không lọt vào lịch sử gửi model.
4. `DELETE offers`: đúng chủ xóa được, người khác 404; tin có cả thẻ và tệp thì còn tệp. Chạy được qua proxy ở chế độ `erp`.
5. `proposal-status`: đủ bốn trạng thái cho `stock_draft`; `used` vẫn đúng khi mã đã quá hạn; mã người khác 403;
   phiếu đã hủy thì câu có *đã hủy*. Mã lập bộ tài khoản đi đúng nhánh `k`.
6. `proposal-status` không ghi dòng nào vào cơ sở dữ liệu.
   Thêm một bài chạy trên MySQL thật cho chỗ đổi múi giờ: phiên MySQL đặt `+07:00` thì vẫn phải tìm ra dấu.
7. Đường mới có trong `ERP_LOCAL_PATHS` và chạy được ở chế độ `erp`.
8. Giao diện: tin cuối có `offers` thì hiện thẻ; bốn trạng thái; Bỏ qua xong không hiện lại; lỗi mạng khi hỏi tình trạng: thẻ
   phiếu vẫn có nút, thẻ lập bộ tài khoản **không** có nút.

## 9. Việc theo từng Agent

| Agent | Việc |
|---|---|
| Agent 3 | BM-037 trước, rồi mục 4.1, 4.2, 4.3; bài kiểm 1–7; cập nhật bài HDSD Trợ lý Kho (câu nói thẻ mất khi tải lại, nếu có) |
| Agent 2 | Mục 4.4; bài kiểm 8. Làm song song được, trừ dòng thêm thẻ lập bộ tài khoản vào `REBUILDABLE_KINDS`: chờ BM-037 gộp erp-v2 |
| Agent 4 | Chạy [phieu-kiem.md](phieu-kiem.md) |
| A1 | Dựng cả ERP lẫn dịch vụ AI |

## 10. Việc để sau

| Việc | Vì sao chưa làm | Muốn làm thì cần gì |
|---|---|---|
| Nút mở form điền sẵn (*Tạo yêu cầu báo giá*, *Tạo yêu cầu mua hàng*, *Tạo đơn nghỉ phép*, *Tạo đề nghị thanh toán*) còn sau khi tải lại trang | Phiếu do form tạo ra không báo ngược về Trợ lý. Ví dụ: 09:00 bấm *Tạo đơn nghỉ phép*, lưu đơn, F5; nút *Tạo* hiện lại như chưa làm gì và người dùng dễ nộp đơn thứ hai | Form mang theo mã của đề xuất; lưu phiếu xong thì ghi dấu *đề xuất này đã ra phiếu nào*. Có dấu rồi thì nút hiện lại được dưới dạng *Mở phiếu* |
