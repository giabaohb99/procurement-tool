# Rà mã công cụ AI Kho phần 3 và 4 (Agent 4)

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 4 |
| Đối tượng | 7380127bd (phần 3, `draft_stock_doc`), 0af40e224 (phần 4, hợp đồng thẻ), 63a34361f (link seri sang chi tiết mã) |
| So với | [plan.md](plan.md) mục 5, 14.1, 14.2 điểm 5-7, 15.1 |
| Kết quả | **Đạt, có 1 điểm phải sửa** (L1, lô của nhập khác), 2 điểm nhỏ |

## 1. Cổng kiểm

Ba tệp `test_cong_cu_ai_kho_*_cr810.py` cùng các bộ kiểm cổng MCP, nhóm công cụ, nhãn ý định, độ dài, trợ lý:
**302 đạt**, 8 lỗi. Cả 8 lỗi nằm ở `test_cong_cu_san_pham_cr821_cong_mcp.py`, do bài cần máy MySQL `db` mà container kiểm
không có (`Can't connect to MySQL server on 'db'`). Không liên quan phần này.

## 2. Đã soát, đúng

- **Soạn không ghi gì.** `build` chỉ đọc. Bước xác nhận soạn lại từ đầu từ `draft`, không tin id trong đó.
  - Bài `test_ban_nhap_bi_sua_sang_kho_ngoai_pham_vi_thi_khong_ghi` canh việc này.
  - Mã ký thẻ web gắn đúng người (`u`) và hết hạn theo `CONFIRM_TTL_SECONDS`.
- **Đi đúng route.** Phiếu tạo qua `create_stock_doc`, nên phạm vi tạo, che tiền, chuông và nhật ký giống web. Chỉ tạo
  Nháp. Kết quả đọc mã trạng thái và thân của `JSONResponse`, giữ đúng bài học K2.
- **Quyền và phạm vi.**
  - Cần `stock_doc.create`.
  - Kho phải nằm trong phạm vi lập phiếu (`scope_guard.is_warehouse_allowed(..., "create")`). Kho đến của phiếu chuyển
    ngoài phạm vi thì chỉ nhắc.
  - Đối tác cần `supplier` read.
  - Đơn giá cần `stock_value`, và chỉ nhận ở phiếu nhập khác.
- **Đơn vị.** Đọc qua `resolve_stock_unit`, nên sau bản đơn vị theo id thì tool này đọc theo id luôn. Quy đổi đơn vị giao
  dịch chỉ theo `pack_spec.latest_factors`; chưa có quy cách thì báo, không đoán.
- **Trần.** 50 dòng, 200 seri một dòng, 500 seri một phiếu (bản rà 14.2 điểm 7). `normalize` giữ thêm một phần tử để
  vẫn bắt được trường hợp vượt trần.
- **Luật 21.** Câu *người lập không tự xác nhận* lấy từ đúng hàm của nút Xác nhận mờ.
- **Nhóm G7.** `stock_write` tắt mặc định. Nhóm tắt thì chặn cả bước soạn lẫn bước tạo. Cổng MCP bỏ thẻ web khỏi kết quả.
- **Phần 4.** Hợp đồng hai thẻ ở mục 15.1 đủ để Agent 2 làm. Kết quả có `message`, nên `confirm-update` trả đúng câu
  *Đã lập phiếu kho … ở trạng thái Nháp, tồn chưa đổi*.
- **63a34361f.** `stock_serial_lookup` trả `/inventory/items/<mã>?serial=<seri>`. Sau bản sửa G1, trang chi tiết mã ghim
  đúng cả seri đã ra. Không còn trỏ tới màn Số seri đã bỏ.

## 3. Phải sửa

### L1. Nhập khác tìm lô không theo nhà cung cấp

- `_lot` (`stock_draft_tool.py`) tìm lô theo `(mã, số lô)`. Nhưng khóa lô của Kho là `(mã, nhà cung cấp, số lô)`
  (`lot_service._find_lot` dòng 35, so `coalesce(supplier_id, 0)` và `lower(lot_no)`). Plan mục 14.2 cũng đã ghi điều này.
- Ca sai: phiếu nhập khác của NCC B, số lô *L01*, trong khi kho đã có lô *L01* của NCC A.
  - Tool thấy đúng một lô, nên gắn dòng vào lô của NCC A.
  - Màn web (gọi `ensure_lots` với NCC B) thì tạo lô mới cho B.
  - Sau đó truy lô theo NCC bị sai.
- Sửa:
  - Phiếu nhập khác tìm lô bằng đúng `_find_lot(db, product.id, partner_id, lot_no)`. Không có thì là lô mới, để
    `ensure_lots` tạo.
  - Phiếu xuất, chuyển, điều chỉnh giữ cách hiện nay: trùng số ở nhiều NCC thì hỏi lại. Nên so không phân biệt hoa
    thường cho khớp `_find_lot`; SQLite và MySQL đang so khác nhau.
- Thêm bài kiểm: kho có lô *L01* của NCC A, nhập khác *L01* cho NCC B thì tạo lô mới thuộc B.

## 4. Điểm nhỏ

- **M1. Bấm hai lần ra hai phiếu Nháp.**
  - Mã ký `stock_draft` dùng lại được trong thời hạn. Gọi `confirm_draft` hai lần, hoặc bấm đúp nút *Lập phiếu nháp*,
    thì ra hai phiếu Nháp giống nhau.
  - Các loại bản nháp khác cũng chưa chặn ca này, nên không phải lỗi riêng của Kho.
  - Phía giao diện (Agent 2) nên khóa nút ngay sau lần bấm đầu bằng `useRef`, theo bẫy biểu mẫu đã ghi.
  - Phiếu thừa vẫn là Nháp, xóa được; tồn không đổi.
- **M2. Lô mới có trước phiếu.** `ensure_lots` tự commit trước `create_stock_doc`, như màn web. Phiếu lỗi thì lô vẫn còn.
  Docstring đã ghi, chấp nhận.

## 5. Chưa thử trên Trợ lý

A1 đang bật `stock_write` trên dev để tự thử. Nên đi ba ca:

- nhập khác có lô mới kèm hạn dùng;
- xuất theo đơn vị giao dịch, ví dụ 2 Thùng của mã đã có quy cách;
- phiếu điều chỉnh kiểm kê.

Dùng dữ liệu `[DEMO]` mới, không đụng NM01, QC01, TM02, DEMO-DMH-NM02, DEMO-L11, DEMO-L12, dải DEMO-IC.

## 6. Xem lại L1 (3401dde94, 24/12)

**Đạt, L1 đóng.**

- Phiếu nhập khác tìm lô bằng `lot_service._find_lot(mã, partner_id, số lô)`, không có thì là lô mới. Phiếu khác so
  số lô không phân biệt hoa thường.
- Bài mới `test_nhap_khac_lo_cung_so_khac_ncc_la_lo_moi` kiểm hai ca: lô cùng số của NCC khác ra lô mới, và nhập lại
  *l01* vào đúng lô vừa tạo. Tệp chạy 14/14 đạt.
- M1 để Agent 2 khóa nút.
