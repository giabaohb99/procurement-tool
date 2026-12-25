# Biên bản rà thiết kế confirm_draft một lần (MCP)

Bản 0.1, 25/12/2026, Agent 4 rà [plan.md](plan.md) và [phieu-kiem.md](phieu-kiem.md) bản 0.1 (590a62f9c) với mã nguồn erp-v2 (một agent rà
riêng đọc mã, Agent 4 kiểm lại bốn điểm nặng).

## Kết luận: ĐẠT CÓ SỬA, sửa plan trước khi lập trình

Hướng đi đúng: bảng ở DB ERP, ghi dấu trước rồi mới tạo phiếu. Nhưng luật **gỡ dấu** và **cách tính dấu** có bốn chỗ sai với mã. Lập trình
theo bản 0.1 sẽ sinh phiếu trùng hoặc kẹt bản nháp. Agent 6 sửa plan theo mục *Phải sửa*; Agent 4 chỉ đọc lại phần đổi (không rà lại từ đầu)
rồi báo Agent 3 lập trình.

## Đã đối chiếu, đúng với mã

| Điều plan nói | Mã |
|---|---|
| Ba chế độ: nhúng chạy trên DB ERP; tách thì tạo phiếu ở ERP sau cổng B | `agent_hub` `_Local` trên DB ERP; chế độ tách gọi ERP qua cổng B |
| Bảng ở chuỗi migration ERP | `tab_assistant_once` không thuộc danh sách bảng của dịch vụ AI (`agent_hub/agent_tables.py:9-13`). Đầu chuỗi hiện tại: ERP `attrsec895`, agent `agent0017` (đọc down_revision); kiểm lại ngay trước khi commit |
| Hai lần bấm cùng lúc | Ràng buộc duy nhất + commit ngay ở `claim` đủ chặn trên MySQL InnoDB; bài kiểm song song phải chạy MySQL |

## Phải sửa (trước khi lập trình)

| # | Điểm | Mã | Hỏng thế nào | Sửa |
|---|---|---|---|---|
| 1 | Lần nhận hàng ghi được ĐMH 1, lỗi ở ĐMH 2: plan (mục 6) **gỡ dấu**, cho rằng gọi lại thì chốt *đã nhận đổi* lo phần đã ghi | Mỗi ĐMH lưu ngay (`assistant/tools/po_receipt_tool.py:870-889`, `done.append`); `_check_po` kiểm mọi ĐMH trước khi ghi đơn nào và báo *Chưa ghi gì* (`:760`, `:767-768`) | Gọi lại thì hỏng ngay ở ĐMH 1 với câu *Chưa ghi gì*, sai sự thật; ĐMH 2 không bao giờ ghi được bằng bản nháp này | `done` có ít nhất một đơn thì **giữ dấu** ở trạng thái đã xong một phần, lưu các mã đã ghi; trả câu nói rõ phần đã ghi, phần còn lại thì soạn nháp mới |
| 2 | Mục 3 thiếu `work_task`, `work_plan` | Cả hai có trong LABELS (`agent_hub/draft_create.py:49-50`). `work_plan` khi bật duyệt: `submit_for_review` **lưu đề xuất và commit** (`ai_plan/service.py:382`) rồi mới `raise DraftError` (`draft_create.py:429`) | Gỡ dấu khi gặp DraftError: gọi lại sinh đề xuất thứ hai | Thêm hai loại vào mục 3 và bài kiểm 1. Ca *đã lưu đề xuất* thì giữ dấu (tách thành lỗi riêng, hoặc trả kết quả thường thay cho DraftError) |
| 3 | Lỗi khác DraftError để dấu treo *đang ghi* | Nhánh phiếu kho chỉ bắt HTTPException (`draft_create.py:329-333`); lỗi kiểm dữ liệu khi dựng `StockDocCreate(**body)` (`stock_draft_tool.py:890`) hay IntegrityError lọt ra, **chưa tạo gì** | Dấu treo: mỗi lần gọi lại, model nhận *chờ rồi gọi lại*, vô ích | Bắt `Exception`, chuyển dấu sang trạng thái 3 *lỗi chưa rõ*, trả ngay câu *kiểm trên web*. Từng loại phiếu: lỗi nào chắc chắn trước lúc lưu thì gỡ dấu, còn lại để trạng thái 3 |
| 4 | Dấu = sha của `kind` + cả bản nháp đã chuẩn hóa (mục 4, dòng *once_key*) | Chuẩn hóa chỉ lo thứ tự khóa, NFC, `5.0` thành `5`; không lo `"5"` với `5`, null bị bỏ, khoảng trắng | Model viết lại JSON ở lần gọi hai thì ra dấu khác: lập phiếu thứ hai, đúng ca plan muốn chặn | Có `draft_id` thì dấu chỉ là `(kind, draft_id)`; nội dung lưu một cột riêng. Cùng mã mà khác nội dung thì trả phiếu cũ kèm câu *muốn phiếu khác thì soạn nháp mới*. Không có `draft_id` thì giữ cách băm nội dung, hạn 15 phút như plan |

## Nhỏ (áp khi lập trình)

| # | Điểm | Sửa |
|---|---|---|
| 5 | `delete_older_than` chung giao dịch với lệnh chèn có thể gây deadlock 1213 (OperationalError) trên MySQL, mà `claim` chỉ bắt IntegrityError (chưa chắc) | Commit lệnh xóa riêng, hoặc dọn bằng việc định kỳ |
| 6 | Chế độ tách: quá 30 giây (`agent_hub/erp.py:29`) model chỉ nhận *Không gọi được ERP (ReadTimeout)* (`erp.py:556-557`, `719-720`), dễ đi soạn nháp mới. Cổng B ghi kênh là Telegram (`agent_gateway/controller.py:29`, `251`) | Đường `once` trả câu riêng *gọi lại đúng bản nháp*; truyền kênh MCP qua cổng B |
| 7 | Đánh dấu `submitted` tìm theo người, loại, id phiếu, không chỉ mục. `doc_code` VARCHAR(500) có thể không đủ cho đề nghị thanh toán tách theo NCC và công ty (tới 200 khoản, `draft_create.py:388`), làm `finish` hỏng **sau khi phiếu đã tạo**. Không ai canh mốc 100.000 dòng | Cập nhật theo id dòng của dấu; `doc_code` dùng TEXT; dọn dòng quá 90 ngày ngay từ đầu |
| 8 | Hai kiểu chốt song song: thẻ phiếu kho trên Trợ lý web chốt bằng nhật ký thao tác (tìm LIKE, `stock_draft_tool.py:830`, `879-900`); đường MCP không truyền nonce (`draft_create.py:329`) | Ghi việc để sau: chuyển thẻ web sang bảng mới |
| 9 | Plan ghi `draft_create` ở `assistant/` | Đúng là `agent_hub/draft_create.py` |

## Phiếu kiểm

Phần web chỉ đọc, việc dọn do A1, agent không đổi tài khoản: theo luật CẤM BẤM.

| # | Mức | Điểm | Sửa |
|---|---|---|---|
| K1 | Phải sửa | A5 không thử được gỡ dấu: thiếu dữ liệu bị chặn trước khi chạm tới dấu (`agent_hub/mcp.py:345-347`); bổ sung mục đích làm đổi nội dung nên ra dấu khác | Dựng ca lỗi **sau** khi đã ghi dấu rồi gọi lại đúng bản nháp. Không dựng được trên dev thì ghi rõ để bài kiểm tự động số 6 lo |
| K2 | Phải sửa | Thiếu ca `submit=true` gọi hai lần (phải thấy `submitted`, không gửi duyệt lần nữa), ca `work_task`, và câu ghi dev đang chạy chế độ nào (nhúng chỉ có bài kiểm tự động) | Thêm ba dòng |
| K3 | Phải sửa | A5 với `submit=true` gửi YCBG vào hàng chờ người duyệt thật trên dev | Ghi điều kiện trước: A1 báo người duyệt, hoặc dùng `submit=false` |
| K4 | Nhỏ | A7 ghi *không có dấu nào được ghi* nhưng không nói cách xem | Thêm bước A1 đọc bảng trên DB dev |
| K5 | Nhỏ | B1, B3, B4 chưa ghi CHỈ NHÌN | Thêm |

## Bản 0.2: đọc lại phần đổi (7e5aeb5fe), ĐẠT, lập trình được

Agent 4 đọc phần đổi của plan và phiếu kiểm, không rà lại từ đầu.

| Điểm | Bản 0.2 | Kết quả |
|---|---|---|
| 1. Nhận hàng ghi một phần | Lớp `DraftKept` (con của `DraftError`), giữ dấu ở trạng thái 4 kèm mã đã ghi và câu đã trả | Đạt |
| 2. Việc, kế hoạch công việc | Thêm `work_task`, `work_plan`; `_hold_plan_for_review` đổi sang `DraftKept` | Đạt |
| 3. Lỗi khác `DraftError` | `except Exception`: hoàn tác, giữ dấu trạng thái 3, trả `UNCLEAR_MESSAGE` | Đạt |
| 4. Cách tính dấu | Có `draft_id`: chỉ `kind` + `draft_id`, thêm `content_hash` để báo nội dung khác | Đạt |
| 5–9 | `doc_code` TEXT, việc dọn 90 ngày, `submit_draft` theo `once_id`, `ReadTimeout` có câu riêng, `source` cho sổ thay đổi | Đạt |
| K1–K5 phiếu kiểm | A5 đổi thành gọi lại `submit=true`, thêm A8, A9, B5, chế độ chạy, đếm dòng ở A7, CHỈ NHÌN | Đạt |

Hai lưu ý cho người lập trình, không cần sửa plan:

- `except DraftKept` phải đứng **trước** `except DraftError`, vì là lớp con.
- Bắt `ValidationError` ở nhánh phiếu kho chỉ đúng khi lỗi xảy ra lúc dựng `StockDocCreate`, trước khi lưu. Bài kiểm số 7 nên có một ca này.

Thứ tự giữ như A1 đã chốt: Agent 3 lập trình sau khi BM-037 gộp erp-v2.

## Rà mã 369889ab8 (Agent 3, 25/12): ĐẠT

Agent 4 đọc `assistant/once.py`, phần đổi ở `agent_hub/mcp.py`, đăng ký việc dọn ở `core/celery_app.py`; chạy lại
`test_mcp_confirm_draft_mot_lan_cr810.py` trên SQLite: 41 đạt, 1 bỏ qua (bài MySQL, Agent 3 đã chạy).

- Đúng plan: ghi dấu rồi commit ngay; trùng khóa thì đọc lại sau khi đã hoàn tác (ảnh chụp mới, thấy dòng của lần gọi trước); bắt
  `DraftKept` trước `DraftError`; lỗi khác giữ trạng thái 3; dấu có `draft_id` chỉ gồm loại và mã; `content_changed` khi gửi lại khác nội dung;
  gửi duyệt theo `once_id` của chính người gọi; `ReadTimeout` có câu riêng; việc dọn 90 ngày chạy 02:35.
- Giờ: `now_utc()` trả giờ UTC không múi, cùng kiểu cột `created_at`, nên phép trừ 2 phút không lỗi.

Nhỏ, không chặn:

- Phiếu kho đã lập rồi bị **hủy**: gọi lại trả `already_done` như phiếu còn hiệu lực, câu không nói *đã hủy*. Plan 3 có câu này cho thẻ
  web; cổng MCP nên có cùng câu.
