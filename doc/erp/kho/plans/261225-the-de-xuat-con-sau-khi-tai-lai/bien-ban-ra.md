# Biên bản rà thiết kế thẻ đề xuất còn sau khi tải lại

Bản 0.1, 25/12/2026, Agent 4 rà [plan.md](plan.md) và [phieu-kiem.md](phieu-kiem.md) bản 0.1 (590a62f9c) với mã nguồn erp-v2 (một agent rà
riêng đọc mã, Agent 4 kiểm lại hai điểm phải sửa của plan).

## Kết luận: ĐẠT CÓ SỬA, sửa plan trước khi lập trình

Ba chế độ chạy, hai migration, hai đường API đều khớp mã. Hai chỗ phải sửa ở plan, một ở phiếu kiểm. Agent 6 sửa; Agent 4 chỉ đọc lại phần đổi
rồi báo Agent 3, Agent 2. Thứ tự A1 đã chốt (BM-037, rồi confirm_draft một lần, rồi việc này) giữ nguyên.

## Đã đối chiếu, đúng với mã

| Điều plan nói | Mã |
|---|---|
| `tab_assistant_message` ở DB agent_hub khi tách, ở DB ERP khi nhúng | `core/agent_tables.py:12`; `main.py:571` |
| `chat` là nơi duy nhất ghi tin; không có đường stream | `assistant/conversation.py:239-255`; `tool_calls` dựng ở `provider/claude.py:224-236` |
| Đường ERP-local gắn trước proxy; proxy có DELETE | `main.py:567-570` trước `:625-630`; `agent_gateway/proxy.py:62` |
| Không cần cổng B | `proposal-status` chỉ đọc DB ERP; các đường hội thoại chỉ đọc DB agent_hub |
| Hai migration đều cần, điều kiện *chỉ thêm khi chưa có cột* là bắt buộc | Đầu chuỗi: ERP `attrsec895`, agent `agent0017`; `agent0001` dựng bảng bằng `create_all` theo model hiện tại |
| Người khác không đọc được thẻ, không bấm được mã ký của người khác | `conversation.py:47-52` `get_owned`; `update_tool.py:959` trả 403 |

## Phải sửa (trước khi lập trình)

| # | Điểm | Mã / plan | Hỏng thế nào | Sửa |
|---|---|---|---|---|
| 1 | Plan bỏ phần nhớ theo hội thoại trong `proposal-results.ts` (mục 4.4, dòng 136), tức bỏ luôn danh sách `REBUILDABLE_KINDS` của 2dcab661a. Plan cho Agent 2 làm song song (mục 9, dòng 190). Plan cho *lỗi mạng khi hỏi tình trạng thì hiện thẻ bình thường, máy chủ vẫn chặn khi bấm* (dòng 145) | Mã ký lập bộ tài khoản chưa có dấu `s` (`account_setup_tool.py:319`); máy chủ **không** chặn bấm lại cho tới khi BM-037 gộp | Giao diện lên trước BM-037: F5 rồi bấm lại thẻ cũ là ghi đè vai trò. Lối *lỗi mạng thì hiện nút* mở lại đúng lỗ đó | Chốt cứng: thẻ lập bộ tài khoản **không** vào danh sách dựng lại cho tới khi BM-037 đã gộp erp-v2. Với loại này chỉ hiện nút khi máy trả `open`; lỗi mạng thì không hiện nút. Câu *máy chủ vẫn chặn khi bấm* chỉ đúng sau BM-037 |
| 2 | Bỏ qua gọi `DELETE /api/assistant/messages/{message_id}/offers` (mục 4.3, dòng 86) | `chat` thêm tin trợ lý mà không giữ biến, không trả id (`conversation.py:245-266`) | Thẻ của lượt vừa trả lời không có id tin để gọi (T6) | `chat` trả thêm `message_id` của tin trợ lý, hoặc đổi thành `DELETE /conversations/{id}/offers` xóa ở tin cuối |

## Nhỏ (áp khi lập trình)

| # | Điểm | Sửa |
|---|---|---|
| 3 | Lọc dấu theo `created_at` trong khoảng giờ ký cộng 16 phút: `created_at` theo múi giờ MySQL (`base_model.py:15`), giờ ký Fernet là UTC. Lệch múi thì không thấy `used`, báo nhầm `expired` (không ghi sai) | So trong SQL bằng `FROM_UNIXTIME(ts)`. `stock_confirm` không cần khoảng giờ, đã lọc theo `entity_id` có chỉ mục (`stock_doc_tool.py:275-279`) |
| 4 | Lưu nguyên khối `file` có `download_once_path` (`export_tool.py:210`), đường tải không cần đăng nhập, sống 15 phút (`download_tokens.py:1-8`) | Bỏ khóa này trước khi lưu; giao diện web dùng `download_url` |
| 5 | `proposal_status` đặt trong `update_tool`, nhưng mã ký lập bộ tài khoản phân loại bằng khóa `k`, không phải `a` (`account_setup_tool.py:367`). `used` theo BM-037 nghĩa là *tài khoản đã đúng như đề xuất*, không phải *mã ký này đã dùng* | Rẽ nhánh riêng; câu trên thẻ nói đúng nghĩa *Tài khoản đã đúng như đề xuất* |
| 6 | Bỏ qua xóa trắng cả cột: tin có cả thẻ lẫn tệp mất luôn nút Tải báo cáo. `offers` của tin cũ không bao giờ được dọn | Bỏ qua chỉ bỏ `proposal`. Khi ghi tin trợ lý mới thì xóa `offers` của tin trợ lý trước đó, hoặc ghi rõ là chấp nhận |
| 7 | Thẻ lập phiếu nháp mà phiếu đã hủy: `_already_created` chỉ 409 khi phiếu bị xóa hẳn (`stock_draft_tool.py:841-842`), phiếu đã hủy vẫn báo `used` kèm mã (chưa chắc) | Agent 3 xác nhận; nếu đúng thì câu thẻ ghi kèm trạng thái phiếu |

## Phiếu kiểm

| # | Mức | Điểm | Sửa |
|---|---|---|---|
| K1 | Phải sửa | Khối CẤM BẤM ghi *mỗi dòng một lần*, nhưng T8 phải bấm Lập phiếu nháp hai lần (tab 1 và tab 2) | Ghi rõ T8 bấm hai lần trên cùng thẻ của lượt |
| K2 | Phải sửa | Điều kiện trước khi chạy thiếu *BM-037 đã lên dev* | Thêm |
| K3 | Phải sửa | Ghi chú phiếu thiếu *lượt N* (luật chung mục 3): T5 sẽ đếm trùng phiếu của lượt trước | Thêm *[DEMO] kiểm thẻ tải lại lượt N* |
| K4 | Nhỏ | T13 chưa kiểm lệnh DELETE offers trả 200 và đi qua proxy | Thêm vào cột Phải thấy |
| K5 | Nhỏ | Bài kiểm tự động 8 thiếu ca thẻ lập bộ tài khoản không hiện nút khi `proposal-status` lỗi | Thêm |

## Bản 0.2: đọc lại phần đổi (7e5aeb5fe), ĐẠT, lập trình được

Agent 4 đọc phần đổi của plan và phiếu kiểm, không rà lại từ đầu.

| Điểm | Bản 0.2 | Kết quả |
|---|---|---|
| 1. Cửa lọc thẻ | Giữ `REBUILDABLE_KINDS`, mở rộng cho thẻ sửa, xóa, duyệt. Thẻ lập bộ tài khoản thêm bằng commit riêng sau BM-037; hỏi tình trạng lỗi thì thẻ này không có nút | Đạt |
| 2. `message_id` | `chat` trả id tin trợ lý vừa thêm | Đạt |
| 3. Múi giờ | So trong SQL bằng `FROM_UNIXTIME`, tách hàm nhỏ cho SQLite, thêm bài chạy MySQL `+07:00` | Đạt |
| 4. Đường tải một lần | Bỏ `download_once_path` trước khi lưu | Đạt |
| 5. Khóa `k` và `a` | Rẽ nhánh theo `PROPOSAL_KIND` trước khi kiểm | Đạt |
| 6. Bỏ qua giữ tệp | `DELETE offers` chỉ bỏ `proposal`, giữ `file` | Đạt |
| 7. Phiếu đã hủy | Câu có *phiếu nay đã hủy*, thêm dòng ví dụ ở mục 2 | Đạt |
| K1–K5 phiếu kiểm | T8 bấm hai lần trên cùng thẻ, điều kiện BM-037 đã lên dev, ghi chú *lượt N*, T13 kiểm DELETE, N1 có ca thẻ tài khoản | Đạt |

Thêm so với biên bản: xóa `offers` của tin trước khi ghi tin mới. Hợp lý, giảm thời gian mã ký nằm trong DB.

Thứ tự: Agent 3 làm phần máy chủ sau confirm_draft một lần; Agent 2 làm mục 4.4 song song được, trừ dòng thêm thẻ lập bộ tài khoản (chờ BM-037).

## Rà mã phần máy chủ ec05b730f (Agent 3, 25/12): ĐẠT

Agent 4 đọc phần đổi ở `update_tool.py`, `account_setup_tool.py`, `conversation.py`, `controller.py`, hai migration; chạy lại
`test_the_de_xuat_con_sau_tai_lai_cr810.py` trên SQLite: 12 đạt, 1 bỏ qua (bài MySQL phiên +07:00, Agent 3 đã chạy và thử bỏ `FROM_UNIXTIME` thì đỏ).

- Thứ tự kiểm đúng plan: giải mã không xét hạn, rồi *đã dùng*, rồi *quá hạn*, rồi so dấu. Mã người khác 403.
- Múi giờ: `tab_audit_log.created_at` lấy `now()` của MySQL (`base_model.py:15`), cùng múi phiên với `FROM_UNIXTIME` lúc đọc, nên so trong
  SQL là đúng. Nới mỗi đầu 60 giây hợp lý.
- Thẻ lập bộ tài khoản rẽ nhánh theo khóa `k` trước; *đã đúng như đề xuất* dùng chung `_pending_writes` với đường ghi (BM-037).
- `offers` chỉ lưu `proposal` và `file`, bỏ `download_once_path`; xóa `offers` của tin trước trong cùng giao dịch; `message_id` đọc sau commit
  nên có id thật; chỉ tin cuối mang `offers` khi mở hội thoại; Bỏ qua chỉ bỏ `proposal`, giữ `file`, kiểm đúng chủ hội thoại.
- `/api/assistant/proposal-status` nằm trong `ERP_LOCAL_PATHS`; `DELETE .../offers` đi proxy như các đường hội thoại. Hai migration
  `asoffer810` (nối `asonce810`) và `agent0018` (nối `agent0017`), cột MEDIUMTEXT đủ cho trần 200.000 ký tự.

Không có điểm phải sửa. Phần giao diện (Agent 2) rà khi có commit.

## Rà mã phần giao diện 68bd6a375 + a20225323 (Agent 2, 25/12): ĐẠT, một điểm nhỏ

Agent 4 đọc `restored-proposal-gate.tsx`, `reply-offers.ts(x)`, `proposal-results.ts`, `use-assistant.ts` (`useDismissOffer`), phần nối ở
`assistant-widget.tsx` và `assistant-page.tsx`, thẻ lập bộ tài khoản; chạy lại vitest `src/modules/assistant`: 17 tệp, 150 bài đạt.

- Thẻ lượt sống vẫn ưu tiên (`updateOffer ?? restoredOffers.update`); thẻ lấy lại chỉ từ tin cuối, chỉ loại trong `REBUILDABLE_KINDS`, gắn
  `restored`. Tệp báo cáo của tin cuối luôn giữ.
- Cửa hỏi `proposal-status` một lần (`retry: false`, `staleTime: Infinity`, khóa theo mã ký): đang hỏi chỉ tóm tắt, không nút; `open` dựng thẻ;
  `used` có `url` thì ghi kết quả theo mã ký rồi dựng thẻ, thẻ tự vẽ đã xong; còn lại (`changed`, `expired`, `used` không đường) chỉ tóm tắt,
  câu máy chủ, Mở phiếu nếu có đường, Bỏ qua. Hỏi lỗi: thẻ phiếu có nút (máy chủ kiểm lại khi bấm), thẻ lập bộ tài khoản không nút. Đúng mục 4.4.
- Thẻ nhiều mã không qua cửa, dựng thẳng: mỗi dòng có mã ký riêng, máy chủ chốt dùng một lần theo dòng, nên bấm lại sau tải trang chỉ nhận
  *đã làm*. Chấp nhận được.
- Bỏ qua: gỡ `proposal` của đúng tin trong bộ nhớ đệm, giữ `file`, gọi `DELETE .../offers` im lặng, nuốt lỗi; không có `message_id` thì lấy
  tin cuối đã nạp. Không nháy lại thẻ khi hội thoại nạp lại.
- Bỏ bộ nhớ thẻ theo hội thoại (`rememberConversationOffer`) là đúng: nay máy chủ giữ thẻ, hai nguồn sẽ lệch nhau.
- a20225323: thẻ lập bộ tài khoản nhớ kết quả theo mã ký giống thẻ phiếu kho; thêm vào `REBUILDABLE_KINDS` sau BM-037 và bản sửa đọc sau khóa
  2a3c49551, đúng thứ tự đã chốt.

Điểm nhỏ (không chặn): cửa gọi `rememberProposalResult` ngay trong lúc vẽ. Ghi cùng một giá trị nên vô hại, nhưng là việc phụ trong render
(React chế độ chặt vẽ hai lần). Nếu có dịp sửa: truyền kết quả xuống thẻ qua prop, hoặc ghi trong `useQuery` `select` / sau khi có dữ liệu.

Còn lại: phiếu kiểm plan 3 chạy sau khi A1 dựng dev có cả ERP lẫn agent-hub mang ec05b730f và 6b849c5b5 (migration `asoffer810`,
`agent0018`).
