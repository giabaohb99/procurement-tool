# Rà mã công cụ AI Kho phần 2 (Agent 4)

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 4 |
| Đối tượng | 70535893e (Agent 3): `propose_approval` cho phiếu kho, `propose_stock_confirm`, nhóm G7 `stock_write` |
| So với | [plan.md](plan.md) bản 0.3 mục 14 (K1-K4, các điểm nên sửa) |
| Kết quả | **Đạt.** Không có lỗi chặn. Nên thêm 1 nhóm bài kiểm (T1), 2 điểm nhỏ |

## 1. Cổng kiểm

`test_cong_cu_ai_kho_duyet_xac_nhan_cr810.py` (18 bài) cùng các bộ kiểm trợ lý, cổng MCP, nhóm công cụ, phạm vi duyệt có
dính phần đổi: **163/163 đạt**.

## 2. Đối chiếu K1-K4

| Điểm | Mã | Kết quả |
|---|---|---|
| K1 số phiếu trùng nhiều phiếu | `stock_doc_tool.find_stock_docs` lấy mọi phiếu khớp `doc_no` hoặc `code` (tối đa 20). Duyệt: `_pick_stock_doc` đổi từng phiếu sang phiếu mang phiên, chỉ giữ phiếu người hỏi có việc chờ. Xác nhận: `_pick_confirmable` chỉ giữ phiếu Nháp xác nhận được. Còn hơn một thì `ambiguous` trả danh sách (công ty, kho, ngày) để hỏi lại theo `id`. Số hiện ra dùng `doc_no or code` | Đạt |
| K2 route trả JSONResponse | `_body` đọc mã trạng thái và thân. Khác 200 thì ném `HTTPException` để cổng lùi giao dịch; `posted=false` (cảnh báo mới hoặc máy chia lại lô) thì 409 | Đạt |
| K3 lô trong dòng tồn | `stock_tool.py` 190 gọi `sub_rows(..., by_stock_line="1", product_ids=...)` (phần 1) | Đạt |
| K4 luật người nộp | `_stock_decision` chỉ đi đường bộ máy duyệt (`pending_task_of`, rồi `instance_controller.approve / reject`), nên luật I08 và người duyệt chỉ định giống hệt web | Đạt |

Các điểm nên sửa ở mục 14.2 cũng đã làm:

- Dấu xem trước không băm tồn trước / tồn sau.
- Kiểm cả `stock_doc.read` và `approve`.
- Không gọi thẳng `post_stock_doc`.
- Phạm vi xác nhận qua `scope_guard.load_scoped_doc`.
- `decision_path` xét phiếu kho trước bước kiểm PENDING.
- Nhãn nhóm `approve` có ghi phiếu kho.
- Tóm tắt không còn dòng *Thực xuất*.

## 3. Nên sửa

### T1. Chưa có bài kiểm cho nhánh phiếu có cảnh báo

18 bài mới không bài nào dựng phiếu có cảnh báo. Ba đường dưới đây chưa được kiểm:

1. Phiếu có cảnh báo, ví dụ lô hết hạn (luật 14):
   - đề xuất phải trả đủ `warnings`;
   - xác nhận cùng các cảnh báo ấy thì vào sổ, vì `acknowledged=True`.
2. Giữa hai bước có cảnh báo mới thì dấu lệch, trả 409.
3. Máy chia lại lô lúc xác nhận (`lots_reassigned`), có cảnh báo: trả 409, phiếu vẫn Nháp.

Đây là đúng chỗ K2 sửa, nên có bài kiểm.

### N1. Câu *Chưa ghi gì* không đúng hẳn khi máy đã chia lại lô

`confirm_stock_doc` commit việc chia lại lô (controller 588-592) **trước** khi ghi sổ. Ghi sổ bị chặn (400) hoặc trả
`posted=false` thì cổng MCP vẫn lùi giao dịch và nối thêm *Chưa ghi gì* (`mcp.py` 458). Nhưng lô của dòng phiếu đã đổi.
Tồn không đổi, và web cũng làm y như vậy, nên không sai số. Chỉ câu báo nói quá. Có thể đổi câu 409 của nhánh
`lots_reassigned` thành *... lô trên phiếu đã được chia lại, tồn chưa đổi*.

### N2. Nhật ký ghi hai dòng cho một lần xác nhận

Route ghi một dòng *Xác nhận phiếu, số chính thức …*, công cụ ghi thêm *Xác nhận phiếu kho … qua AI*. Cách duyệt qua AI
đang có cũng ghi như vậy. Chấp nhận được; chỉ ghi lại để màn nhật ký không bị coi là ghi trùng.

## 4. Chưa thử trên Trợ lý

A1 sẽ bật `stock_write`, `approve` và công tắc duyệt phiếu kho trên dev rồi tự thử. Khi thử nên đi ba ca:

- xác nhận phiếu Nháp không có cảnh báo;
- xác nhận phiếu có cảnh báo, Trợ lý phải đọc đủ cảnh báo;
- duyệt phiếu nhận của chuyến, phiên phải nằm ở phiếu gửi.

Không dùng các đơn và lô để dành cho demo: NM01, QC01, TM02, DEMO-DMH-NM02, DEMO-L11, DEMO-L12, dải DEMO-IC.

## 5. Xem lại phần sửa T1, N1 (7380127bd, 24/12)

- **T1:** đạt. Thêm ba bài: phiếu có cảnh báo thì vào sổ, có cảnh báo mới thì 409, máy chia lại lô thì 409 (phiếu vẫn
  Nháp, tồn không đổi). Tệp chạy 21/21 đạt.
- **N1:** đạt. Câu 409 nói *lô trên phiếu đã được chia lại, tồn chưa đổi*, và `mcp.py` không nối thêm *Chưa ghi gì*.
  Còn một ca hiếm: máy chia lại lô rồi ghi sổ bị lỗi chặn (400) thì câu vẫn có *Chưa ghi gì*. Ca này không sai tồn, để
  vậy được.
- **N2:** Agent 3 giữ hai dòng nhật ký. Chấp nhận.
