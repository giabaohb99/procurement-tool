# Biên bản rà thiết kế BM-037 (thẻ lập bộ tài khoản)

Bản 0.1, 25/12/2026, Agent 4 rà [plan.md](plan.md) và [phieu-kiem.md](phieu-kiem.md) bản 0.1 (590a62f9c) với mã nguồn erp-v2.

## Kết luận: ĐẠT CÓ SỬA

Agent 3 lập trình ngay; năm điểm dưới đây áp trong lúc làm, không cần rà lại thiết kế. Không điểm nào chặn.

## Đã đối chiếu, đúng với mã

| Điều plan nói | Mã |
|---|---|
| `_run_propose` đóng `final_ids` và phạm vi mới vào mã ký, không ghi trạng thái lúc đó | `assistant/tools/account_setup_tool.py:318-321` |
| `confirm_account_setup` gán thẳng `final_ids`; `assign_roles` gỡ vai trò không có trong danh sách | `account_setup_tool.py:381-390`; `user/service.py:305-329` |
| `set_user_scope` xóa hết phạm vi của vai trò rồi ghi lại | `user/service.py:367` trở đi (delete rồi commit) |
| Ba chế độ chạy: đề xuất và xác nhận cùng đọc DB ERP | Chế độ tách: công cụ chạy ở ERP qua cổng B `/tools/run` (`agent_gateway/controller.py:167`); nút xác nhận ở ERP (`assistant/controller.py:344-347`, có `/api/assistant/confirm-account-setup`). Mã ký Fernet suy từ JWT_SECRET chung. Không cần bảng, migration hay cổng B mới |
| Thành phần giao diện để dùng lại | `stock-proposal-parts.tsx:16` `toStockCardError`, `:57` `ProposalError`; thẻ `account-setup-proposal-card.tsx` có sẵn |
| Tệp bài kiểm | `test/backend/test_assistant_account_setup_tool.py` có sẵn |

Ghi thêm cho sổ BM-037: mã hiện nay **đã không ghi** khi không có gì đổi (`account_setup_tool.py:389`, `:398`). Vì vậy bấm lại thẻ cũ chỉ
hại khi có người đổi xen giữa. Hướng của plan (dấu trạng thái, chặn cả lần bấm đầu) là đúng chỗ.

## Điểm phải áp khi lập trình

| # | Mức | Điểm | Cách làm |
|---|---|---|---|
| 1 | Phải sửa nhẹ | Khóa dòng `with_for_update` (mục 4.3 bước 1) **mất khi `assign_roles` commit** (`user/service.py:329`). `set_user_scope` sau đó chạy ngoài khóa, mỗi vai trò một commit. Hai lần bấm gần như cùng lúc: lần hai lấy khóa sau khi lần một đã commit vai trò nhưng chưa ghi phạm vi, nên thấy vai trò đã đúng mà phạm vi chưa. Kết quả là 409 thay vì *đã đúng như đề xuất*. Không ghi sai, chỉ sai câu | Giữ thứ tự khóa, tính dấu, so dấu trước mọi lần ghi (plan đã đúng). Mục 6 Rủi ro thêm dòng: *hàm ghi của màn Phân quyền tự commit nên khóa chỉ che bước kiểm; hai lần bấm sát nhau có thể ra 409, không ghi sai*. Bài kiểm 5 làm tuần tự, không đòi cùng lúc |
| 2 | Phải sửa nhẹ | Bước 4 (*đã đúng như đề xuất*) phải dùng **đúng phép so** của đường ghi. Đường ghi so `old_ids != sorted(final_ids)` và `get_user_scope(...) == ScopeUpdate(**scope).model_dump()` (`:389`, `:398`). Plan viết *so sau khi sắp xếp*; hai cách so lệch nhau thì sẽ có ca dấu lệch mà vẫn ghi, hoặc báo đã đúng mà vẫn còn việc ghi | Một hàm chung, ví dụ `_pending_writes(db, target_id, payload)`, trả danh sách việc cần ghi; hàm này chuẩn hóa (sắp xếp từng danh sách phạm vi) cho cả dấu lẫn phép so. Dấu khớp thì ghi theo danh sách. Dấu lệch mà danh sách rỗng thì trả `already_done`; còn việc ghi thì trả 409. `_proposal_state` cho plan *thẻ còn sau khi tải lại* dùng lại hàm này |
| 3 | Nhỏ | `get_user_scope` trả **tên** phòng ban (`user/service.py:344-364`), nên đổi tên phòng làm dấu lệch. Plan mục 6 đã nhận rủi ro này | Không đổi. Nếu muốn tránh: dấu băm id thô của `UserScope` (dim, value, is_exclude) thay vì kết quả đã đổi sang tên |
| 4 | Nhỏ | Mục 4.2 `"req"` đúng: vai trò được yêu cầu có thể không có dòng phạm vi (`scopes` chỉ có vai trò có `lines`, `:307-310`), nên không suy được từ `scopes` | Không đổi |
| 5 | Nhỏ | Mục 7 *Quay lui*: thẻ phát ở bản mới bấm ở bản cũ thì bản cũ bỏ qua `s`, tức là quay về hành vi ghi đè | Ghi rõ câu này ở mục 7 để người quay lui biết |

## Phiếu kiểm

Theo đúng luật CẤM BẤM: chỉ một TK thử, nút ghi (Lưu, Xác nhận) do A1 bấm, agent không đổi tài khoản, không gõ mật khẩu, có bước trả TK thử
về như cũ (P9).

| # | Mức | Điểm | Đề nghị |
|---|---|---|---|
| K1 | Phải sửa | P7 cần *thẻ còn sau khi tải lại* (plan 3). Từ 2dcab661a, giao diện cố ý **không** dựng lại thẻ lập bộ tài khoản khi mở toàn trang, nên P7 sẽ luôn *Không kiểm được* | Đổi P7: A1 gõ câu Q ở **hai hội thoại** để có hai thẻ đề xuất từ cùng một trạng thái. Bấm Xác nhận thẻ 1, rồi thẻ 2. Thẻ 2 phải báo *đã đúng như đề xuất, không ghi thêm* (đi đúng đường bước 4, không cần plan 3) |
| K2 | Nhỏ | Chưa có dòng cho trường hợp người khác sửa **phạm vi** (bài kiểm tự động 3 có, phiếu tay không có) | Thêm một lượt phụ nếu A1 rảnh: TK thử đã có vai trò X; câu Q đề xuất đổi phạm vi của X (loại trừ một phòng); trong hạn thẻ, A1 sửa phạm vi của X trên màn Phân quyền; bấm Xác nhận thẻ phải ra câu đã đổi. Không bắt buộc |

## Rà mã 7fc49a227 (Agent 3, 25/12): ĐẠT CÓ SỬA, một dòng

Đã áp đủ năm điểm: `_pending_writes` dùng chung cho đường ghi và bước *đã đúng*, dấu có tên phòng, `req` trong mã ký, thiếu `s` trả 400,
lệch dấu mà còn việc ghi thì hoàn tác và 409. Câu trả lời *đã đúng như đề xuất* ở `controller.py` đúng plan.

Còn một chỗ cùng loại với T1 ở biên bản rà gộp: MySQL chạy mức REPEATABLE READ, và trước câu khóa
`with_for_update()` (`account_setup_tool.py:429`) hàm đã đọc nhiều lần (kiểm quyền, `get_scoped`, `_block_admin_removal`). Ảnh chụp đọc
đã lập từ lần đọc đầu, nên `_role_ids` và `get_user_scope` sau câu khóa vẫn đọc số **trước** khi chờ khóa.

| Ca | Hậu quả |
|---|---|
| Hai lần bấm cùng lúc | Lần sau đọc vai trò cũ, dấu khớp, ghi lại đúng bộ vai trò lần trước vừa ghi. Kết quả cuối không sai, sổ thay đổi có hai dòng |
| Quản trị sửa vai trò trên web trong khoảng giữa lần đọc đầu và câu khóa | Thẻ đọc số cũ, dấu khớp, ghi đè thay đổi của quản trị: đúng lỗi BM-037, cửa sổ chỉ vài phần nghìn giây |

Sửa: gọi `db.commit()` ngay trước câu khóa (lúc này chưa ghi gì), để giao dịch mới bắt đầu từ câu khóa và lần đọc sau khóa thấy số mới
nhất. Thêm một bài trên MySQL: phiên thứ hai đổi vai trò sau khi phiên một đã đọc quyền và trước câu khóa, phải ra 409.

Không chặn plan 3: thẻ lập bộ tài khoản được vào `REBUILDABLE_KINDS` sau khi có dòng sửa này.

**Đã sửa 2a3c49551** (Agent 3): `db.commit()` trước câu khóa, bài MySQL `test_bm037_role_changed_after_checks_before_lock_is_409_mysql`; bỏ dòng commit thì bài đỏ. Agent 4 đọc mã: đạt. Thẻ lập bộ tài khoản vào `REBUILDABLE_KINDS` được từ commit này.
