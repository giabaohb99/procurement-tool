# Phase 02 — Backend: giữ chỗ, cấn trừ vào YCTT, hoàn ứng

Ưu tiên P1 · chờ · khoảng 35 phút agent · Phụ thuộc: phase 01 · [Tổng quan](plan.md)

## Luồng dữ liệu

```
PĐNTU Đã thanh toán ──> dòng còn lại > 0
        │  hộp tạo YCTT hỏi gợi ý theo payable_id
        v
YCTT nháp    : sổ = đang giữ      | line.amount = số chi thêm | công nợ chưa đổi
   ├ xóa / từ chối ──> sổ = đã nhả, tạm ứng dùng lại được
   v
YCTT duyệt   : sổ = đã thực hiện  | payable.paid_amount += số cấn trừ
   v
YCTT đã chi  : payable.paid_amount += line.amount (đường cũ, không đổi)

Phần dư ──> người nhận trả lại ──> sổ kind=2, công nợ không đổi
```

YCTT hiện không có đường hủy sau khi duyệt, nên không cần đảo khoản đã trừ. Nếu sau này thêm đường đó thì phải đảo cả `payable` lẫn sổ trong một giao dịch.

## Luật cấn trừ

1. **Nguồn hợp lệ:** phiếu trạng thái 4, chưa xóa, dòng còn lại > 0.
2. **Khớp:** `company_id`, `po_id`, `supplier_code` và loại công nợ của dòng tạm ứng trùng khoản nợ. Khác pháp nhân: không gợi ý, gửi thẳng API trả 400.
3. **Dòng hàng:** `po_item_id > 0` thì chỉ khớp khoản nợ có `ref_id → PODelivery.po_item_id` trùng; `po_cost_id > 0` thì khớp đúng `ref_id`. Bằng 0 thì khớp mọi khoản cùng nhóm.
4. **Gợi ý:** dòng chỉ định hàng trước, dòng cả đơn sau; trong nhóm thì ngày thanh toán cũ trước, rồi id. Mỗi cặp lấy `min(còn tạm ứng, còn nợ chưa phân bổ)`. Người dùng được sửa giảm.
5. **Trần một khoản nợ:** cấn trừ tạm ứng + cấn trừ tiền treo + số chi thêm không vượt nợ còn lại. Nợ còn lại tính cả phần đang bị YCTT nháp khác giữ bằng tạm ứng.
6. **Hai người cùng tạo:** khóa phiếu tạm ứng rồi đọc sổ bằng câu đọc có khóa. Người sau chỉ thấy phần còn lại; thiếu thì 409 kèm mã YCTT đang giữ.
7. **Trừ dần:** một dòng tạm ứng có nhiều dòng sổ thuộc nhiều YCTT.
8. **Không trừ hai nguồn cho cùng một khoản tiền:** đã lập YCTT trả trước cho NCC thì không lập PĐNTU cho chính khoản đó. Máy không tự nhận ra; màn PĐNTU hiện các YCTT trả trước của đơn để người duyệt soát.
9. **Gửi duyệt:** còn tạm ứng khớp mà chưa trừ hết mức có thể và `advance_skip_reason` trống thì chặn 400, nêu mã phiếu và số tiền (câu 3). Áp cho cả v1 và MCP.

Trừ nhiều hơn số NSTM đã đưa cho NCC là NCC bị trả thiếu. Vì vậy ô số tiền sửa giảm được và có câu nhắc *chỉ trừ phần đã thực trả cho nhà cung cấp*.

## Ví dụ kiểm số

Công nợ hàng P1 = 10.800.000 đ (10.000.000 + VAT 8 %).

| Bước | Thiếu (ứng 4.000.000) | Đủ (10.800.000) | Dư (12.000.000) |
|---|---|---|---|
| Lưu YCTT nháp: đang giữ / `amount` | 4.000.000 / 6.800.000 | 10.800.000 / 0 | 10.800.000 / 0 |
| Duyệt: `paid_amount` / còn nợ | 4.000.000 / 6.800.000 | 10.800.000 / 0 | 10.800.000 / 0 |
| Ghi nhận đã chi: `paid_amount` / còn nợ | 10.800.000 / 0 | không đổi | không đổi |
| Tạm ứng còn lại | 0 | 0 | 1.200.000 |
| Hoàn ứng | — | — | 1.200.000, còn lại 0 |
| Công ty thực chi | 4.000.000 + 6.800.000 | 10.800.000 | 12.000.000 − 1.200.000 |

Cả ba trường hợp công ty thực chi đúng 10.800.000 đ.
Trừ dần: ứng 9.000.000, YCTT thứ nhất nợ 5.000.000 trừ hết 5.000.000; YCTT thứ hai nợ 6.000.000 trừ 4.000.000, chi thêm 2.000.000.

## Thay đổi API

- `GET /api/advance-requests/offsetable?payable_ids=1,2`: đòi đọc `payable` đúng phạm vi và `payment_request.create`. Trả các dòng khớp, còn lại, đang bị ai giữ, phân bổ gợi ý.
- `POST` / `PATCH /api/payment-requests` nhận `advances: [{advance_line_id, payable_id, amount}] | null`. `null` = màn cũ không nói gì: giữ phần đang có của khoản nợ còn trên phiếu, nhả phần của khoản đã bỏ. `[]` = bỏ hết.
- `POST /api/advance-requests/{id}/refunds` `{line_id, amount, settled_date, doc_no, note}` và `POST .../refunds/{sid}/void` `{reason}`; quyền `approve`, không phải người nhận.
- YCTT trả thêm `advance_total`, `gross_total`, `advances`, `unused_advance_total`; dòng trả `advance_amount`. `total` và `amount` không đổi nghĩa.

## Tệp

- Tạo: `advance_request/settlement_service.py` (khóa, giữ, nhả, thực thi, hoàn), `advance_request/offset_suggestion.py` (hàm thuần).
- Sửa: `advance_request/controller.py`, `payment_request/{schema,service,controller}.py`, `payable/service.py`, `purchase_order/{edit_service,controller}.py`, `purchase_request/invoice_company_return_service.py`, `import_tool/service.py`.

## Các bước

1. Viết hàm gợi ý và bài kiểm số trước.
2. `settlement_service`, thứ tự khóa cố định: YCTT → PĐNTU → sổ → công nợ, trong mỗi loại theo id tăng dần. Dùng `core/row_locking.py`; đọc thường sau khi khóa vẫn thấy ảnh cũ do REPEATABLE-READ.
3. Nối vào YCTT, **các điểm dễ sót**:
   - `create_requests` tách nhiều phiếu theo NCC / loại / pháp nhân: chia `advances` theo `payable_id` vào đúng phiếu.
   - `_line_rows` tự điền lại nợ còn lại khi `amount <= 0` và không có `offset_amount`: phải tính cả tạm ứng, nếu không trường hợp *đủ* và *dư* sẽ thành chi lại toàn bộ.
   - `_line_rows` gộp nhiều khoản nợ cùng hóa đơn thành một dòng: `advance_amount` là tổng, sổ vẫn giữ `payable_id` thật.
   - `update_request`: giữ hoặc nhả theo luật `null` / `[]`; ghi trong cùng một commit với dòng phiếu.
   - `check_submit`, `check_line_offsets`: thêm trần và luật 9.
   - `plan_refresh`: trừ `advance_amount` khi nháp / chờ duyệt, **không** trừ sau khi duyệt.
   - `set_status`: duyệt thì thực thi sau `apply_line_offsets`, gom `affected_po_ids` để dòng ĐMH tự tiến trạng thái; từ chối thì nhả.
   - `delete_request`: nhả; xóa nhiều đi qua cùng hàm.
4. `payable.payment_block_reason` chặn xóa khoản nợ còn dòng sổ sống.
5. ĐMH: hàm `find_advance_blocker` dùng chung. Có phiếu chưa xóa thì chặn xóa đơn, đổi pháp nhân, bỏ dòng hàng đang được chỉ định; hủy đơn bị chặn khi có phiếu Chờ duyệt / Đã duyệt. Phiếu Đã thanh toán vẫn cho hủy đơn, phần còn lại phải hoàn ứng.

## Ảnh hưởng công nợ và báo cáo

- PĐNTU không tạo công nợ và không đổi tổng chi phí mua. `payable.remaining` chỉ giảm khi YCTT được **duyệt**, đúng thời điểm của CR-260; báo cáo công nợ, tuổi nợ, Trang chủ tự đúng.
- Tổng YCTT đã chi **không còn** bằng tổng công nợ đã trả. Dòng tiền = YCTT đã chi + PĐNTU đã thanh toán − hoàn ứng. Không cộng thêm `advance_amount`.
- Hàng về sau: tiền treo gắn đơn tự trừ trước lúc nhận hàng; nếu nợ còn lại nhỏ hơn phần tạm ứng đang giữ thì chặn duyệt, báo số phải sửa.

## Bài kiểm

`test/backend/test_can_tru_tam_ung_<mã CR>.py`: ba ví dụ và trừ dần; hai khoản nợ chung hóa đơn; chọn một, nhiều, tất cả dòng hàng; khác pháp nhân, NCC, ĐMH; xóa nháp, từ chối, sửa giảm thì nhả; PATCH kiểu v1 (`null`) giữ nguyên; cộng cả tiền treo vượt nợ bị chặn; duyệt lần hai không trừ lại; hoàn vượt còn lại; nạp lại theo công nợ trước và sau duyệt; nhận hàng tự tiến trạng thái khi YCTT 0 đồng.
Bất biến sau mỗi ca: `line.advance_amount` bằng tổng sổ của dòng; còn lại không âm; `payable.remaining` không âm.
Chạy lại: `test_tien_treo_cr268.py`, `test_can_tru_khi_duyet_cr260.py`, `test_yctt_hai_loi_cr511.py`, `test_yctt_cap_nhat_theo_cong_no.py`, `test_prepay_cr146.py`, `test_yctt_thanh_toan_nghi_phep_cr719.py`, `test_cong_no_theo_phong_cr414.py`, `test_chup_ket_qua_tien_dmh_cr719.py`.

## Xong khi

Mọi bài trên xanh; YCTT không có tạm ứng cho kết quả giống hệt trước.

## Rủi ro và quay lui

| Rủi ro | Mức | Giảm |
|---|---|---|
| Trừ hai lần do hai luồng cùng ghi | Cao | Khóa phiếu cha, đọc khóa; thử thật trên MySQL (SQLite bỏ qua khóa) |
| Trừ nhầm nợ của NCC khác | Cao | Khớp bốn khóa ở máy chủ, không tin giao diện |
| YCTT nháp bỏ quên giữ chỗ mãi | Vừa | Hiện mã YCTT và người lập đang giữ; xóa nháp là nhả |
| Khóa chéo với lúc lưu ĐMH | Vừa | Thứ tự khóa cố định; ĐMH không khóa sổ tạm ứng |

Quay lui: tắt bằng cách không gửi `advances` từ v2. Trước khi gỡ hẳn mã, phải xử lý hết sổ *đang giữ*; YCTT đã duyệt vẫn đúng vì số đã nằm trong `paid_amount`.
