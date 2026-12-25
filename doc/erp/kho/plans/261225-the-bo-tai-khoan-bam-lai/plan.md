# BM-037: thẻ lập bộ tài khoản không ghi đè vai trò người khác vừa đổi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (Agent 6 viết) | Chờ Agent khác rà với mã nguồn, chưa lập trình | bao-CR-810, BM-037 |
| 0.2 | 25/12/2026 | NSU209 (Agent 6 sửa) | Đã rà, đạt có sửa ([biên bản](bien-ban-ra.md)); Agent 3 đang lập trình. Sửa mục 4.3, 6, 7 | bao-CR-810, BM-037 |
| 0.3 | 25/12/2026 | NSU209 (Agent 3 lập trình) | Rà ĐẠT CÓ SỬA ([bien-ban-ra.md](bien-ban-ra.md)); máy chủ đã làm theo năm điểm rà, giao diện chờ Agent 2 | bao-CR-810, BM-037 |

Cỡ việc: ít dòng mã, **không có bảng hay cột mới**, nhưng đụng phân quyền nên đi theo luật việc lớn: rà xong mới lập trình. Mã đọc tại
`60f150fed`.

## 1. Mục đích

Quản trị nhờ Trợ lý *lập bộ tài khoản* cho một nhân sự. Trợ lý hiện thẻ liệt kê vai trò sẽ thêm, sẽ bỏ; bấm **Xác nhận** thì máy gán. Thẻ
sống 15 phút. Trong lúc đó người khác đổi vai trò của tài khoản này trên màn Phân quyền thì bấm thẻ cũ sẽ **xóa mất thay đổi của họ mà
không ai biết**.

Làm xong việc này thì thẻ chỉ ghi khi tài khoản **vẫn đúng như lúc đề xuất**. Đã đổi thì máy không ghi gì và nói rõ.

## 2. Người dùng thấy gì

Ví dụ: tài khoản của nhân sự A đang có vai trò *Nhân viên*.

| Giờ | Việc | Hiện nay | Sau khi sửa |
|---|---|---|---|
| 09:00 | Quản trị 1 nhờ Trợ lý thêm *Nhân viên thu mua* | Thẻ: Nhân viên không đổi, Nhân viên thu mua thêm | Như cũ |
| 09:05 | Quản trị 2 thêm *Trưởng phòng* cho A trên màn Phân quyền | A có Nhân viên, Trưởng phòng | Như cũ |
| 09:07 | Quản trị 1 bấm **Xác nhận** | A còn Nhân viên, Nhân viên thu mua. *Trưởng phòng* **bị xóa lặng lẽ** | Không ghi gì. Thẻ báo *Vai trò hoặc phạm vi của tài khoản này đã đổi sau lúc đề xuất. Chưa ghi gì. Mở phân quyền để xem, rồi nhờ Trợ lý đề xuất lại.* |

Bấm **Xác nhận** hai lần (mạng chập chờn, mở lại thẻ cũ) mà không ai đổi gì xen giữa: lần hai báo *Tài khoản đã đúng như đề xuất, không ghi
thêm*, không báo lỗi.

## 3. Hiện trạng trong mã

`assistant/tools/account_setup_tool.py`:

- `_run_propose` tính sẵn **tập vai trò cuối cùng** (`final_ids`) và phạm vi mới, đóng vào mã ký. Mã ký không ghi tài khoản lúc đó đang có gì.
- `confirm_account_setup` kiểm lại quyền, phạm vi, chống tự nâng quyền, nhưng gán thẳng `final_ids`. `assign_roles` bỏ mọi vai trò không có
  trong danh sách, nên vai trò vừa được người khác thêm bị gỡ, vai trò vừa bị gỡ thì được gán lại.
- `set_user_scope` xóa hết phạm vi của vai trò rồi ghi lại, nên phạm vi người khác vừa sửa cũng mất.

Công cụ này không mở qua MCP (`HIDDEN` trong `agent_hub/mcp.py`); chỉ có nút trên Trợ lý web dùng.

## 4. Cách làm (Agent 3)

Dùng đúng cách `propose_document_update` đang làm: mã ký mang **dấu trạng thái** (một chuỗi ngắn tính từ dữ liệu hiện tại; dữ liệu đổi thì
chuỗi đổi).

### 4.1. Dấu trạng thái

```python
def _account_sig(db, target_id: int, role_ids) -> str:
    """Vai trò đang có + phạm vi của các vai trò trong đề xuất. Đổi một trong hai thì dấu lệch."""
    scopes = {str(rid): {k: sorted(map(str, v)) for k, v in user_service.get_user_scope(db, target_id, rid).items()}
              for rid in sorted(set(role_ids))}
    raw = json.dumps({"roles": user_service._role_ids(db, target_id), "scopes": scopes}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]
```

- `role_ids` là **các vai trò được yêu cầu** trong đề xuất, không phải mọi vai trò: thẻ chỉ ghi phạm vi của các vai trò này, nên người khác
  sửa phạm vi của vai trò không liên quan thì không cần chặn.
- Phạm vi phải sắp xếp trước khi băm, vì thứ tự dòng đọc ra không cố định.

### 4.2. Lúc đề xuất

`payload` thêm `"s"` là dấu và `"req"` là danh sách id vai trò được yêu cầu. Tính dấu **trước** khi tính `final_ids` và phạm vi mới, để dữ
liệu đổi giữa hai bước thì dấu lệch (an toàn) chứ không khớp nhầm.

### 4.3. Lúc bấm Xác nhận

Sau các bước kiểm quyền hiện có, trước khi ghi:

1. Khóa dòng tài khoản đích: `db.query(User.id).filter(User.id == target_id).with_for_update().first()`. Hai lần bấm cùng lúc thì lần sau
   chờ lần trước.
2. Mã ký không có `s` (thẻ phát trước lúc nâng cấp): trả 400 *Đề xuất đã hết hạn hoặc không hợp lệ, nhờ trợ lý đề xuất lại.*
3. Tính lại dấu, và gọi `_pending_writes(db, target_id, payload)`: hàm này trả **danh sách việc còn phải ghi** (gán vai trò, ghi phạm
   vi của vai trò nào). Dấu khớp thì ghi đúng theo danh sách đó.
4. Dấu lệch thì xem danh sách:
   - Rỗng, tức tài khoản **đã đúng như đề xuất**: không ghi, trả 200 cùng dạng cũ với `updated: []`, `already_done: true`.
   - Còn việc: `db.rollback()` rồi trả **409** với câu ở mục 2.

`_pending_writes` là **phép so duy nhất**, thay cho hai phép so đang nằm trong đường ghi (`old_ids != sorted(final_ids)` và so
`get_user_scope` với phạm vi đề xuất). Nó sắp xếp từng danh sách phạm vi trước khi so, dùng chung cách sắp xếp với `_account_sig`. Có hai
phép so riêng thì sẽ có lúc máy báo *đã đúng* mà vẫn còn việc phải ghi.

Tách bước 3 và 4 thành hàm `_proposal_state(db, payload)` trả `open`, `used` hoặc `changed`. Đường hỏi tình trạng thẻ ở
[thiết kế thẻ còn sau khi tải lại](../261225-the-de-xuat-con-sau-khi-tai-lai/plan.md) dùng lại hàm này. **Làm BM-037 trước**: thẻ sống qua tải lại trang thì càng dễ bấm lại thẻ cũ.

### 4.4. Câu báo và giao diện

- `controller.confirm_account_setup_proposal`: `already_done` thì câu là *Tài khoản X đã đúng như đề xuất, không ghi thêm.*
- Agent 2, `account-setup-proposal-card.tsx`: hiện nay lỗi chỉ hiện thông báo góc màn hình rồi mất, nút **Xác nhận** vẫn sáng. Sửa: máy chủ
  trả lỗi (có mã trạng thái) thì hiện câu lỗi **ngay trong thẻ**, bỏ nút **Xác nhận**, giữ **Mở phân quyền** và **Bỏ qua**. Lỗi mạng thì giữ
  nút cho bấm lại. Đây là cách thẻ phiếu kho đang làm (`ProposalError`, `toStockCardError` trong `stock-proposal-parts.tsx`); dùng lại, đừng
  viết mới.

## 5. Phương án đã bỏ

| Phương án | Vì sao không chọn |
|---|---|
| Chỉ cho mã ký dùng một lần | Không chặn được ví dụ ở mục 2: Quản trị 1 mới bấm **lần đầu** mà vẫn xóa mất vai trò Quản trị 2 vừa thêm |
| Lúc bấm, tính lại thêm / bỏ theo vai trò mới nhất rồi ghi luôn | Người bấm sẽ ghi một kết quả khác thứ họ đọc trên thẻ. Với phân quyền thì nên xem lại |

Sổ lỗi ghi BM-037 theo hướng *bấm lại thẻ cũ*. Lỗi rộng hơn: **lần bấm đầu tiên** cũng ghi đè nếu có người đổi xen giữa. Cách ở mục 4 chặn
cả hai. Khi vá xong, sửa mô tả trong sổ lỗi cho đúng.

## 6. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Người khác bấm Lưu trên màn Phân quyền đúng lúc máy đang ghi, cách nhau vài phần nghìn giây | Màn Phân quyền không khóa dòng tài khoản nên khe này còn. Rất hẹp, chấp nhận; cả hai lần ghi đều có nhật ký thao tác |
| Bấm **Xác nhận** hai lần gần như cùng lúc. `assign_roles` tự lưu ngay khi gán xong (`user/service.py:329`) nên khóa ở mục 4.3 mất từ lúc đó; khóa chỉ che bước kiểm, không che phần ghi phạm vi | Lần hai có thể nhận 409 thay vì *đã đúng như đề xuất*. Không ghi sai. Chấp nhận; bài kiểm 5 làm lần lượt, không đòi cùng lúc |
| Đổi tên phòng ban làm dấu lệch dù phạm vi không đổi | Báo 409, nhờ đề xuất lại. Không ghi sai |
| Hệ thống tự cấp vai trò theo chức vụ xen giữa | Cũng là thay đổi thật, chặn là đúng |

## 7. Quay lui

Đưa mã về bản trước. Không có dữ liệu phải hoàn lại. Thẻ phát ra ở bản mới vẫn bấm được ở bản cũ, vì bản cũ bỏ qua
hai trường thêm; khi đó thẻ **quay về hành vi ghi đè** như trước khi sửa. Quay lui xong nên đợi 15 phút (hạn của thẻ) rồi hãy nhờ Trợ lý
lập bộ tài khoản lại.

## 8. Bài kiểm tự động

Thêm vào `test/backend/test_assistant_account_setup_tool.py`:

1. Đề xuất, người khác **thêm** vai trò, xác nhận: 409; vai trò người khác thêm còn nguyên; không có dòng sổ thay đổi mới.
2. Như trên nhưng người khác **gỡ** một vai trò: 409, vai trò không bị gán lại.
3. Người khác sửa **phạm vi** của vai trò trong đề xuất: 409.
4. Người khác sửa phạm vi của vai trò **không** trong đề xuất: vẫn ghi được, phạm vi kia còn nguyên.
5. Xác nhận hai lần liên tiếp: lần hai 200, `already_done`, `updated` rỗng, sổ thay đổi chỉ có một dòng.
6. Xác nhận, người khác đổi vai trò, bấm lại thẻ cũ: 409.
7. Mã ký không có `s`: 400.
8. Phạm vi đọc ra khác thứ tự: dấu không đổi.
9. Giao diện: 409 thì câu lỗi nằm trong thẻ và không còn nút Xác nhận; lỗi mạng thì nút còn.

## 9. Việc theo từng Agent

| Agent | Việc |
|---|---|
| Agent 3 | Mục 4.1–4.3, câu báo ở 4.4, bài kiểm 1–8, cập nhật BM-037 trong `so-ghi-nhan-loi-bao-mat.md` và sổ task |
| Agent 2 | Phần giao diện ở 4.4, bài kiểm 9 |
| Agent 4 | Chạy [phieu-kiem.md](phieu-kiem.md) |
