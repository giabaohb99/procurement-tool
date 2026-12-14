# Rà mã độc lập: D18, D19, N4-1..N4-5 và dòng giá cập nhật trên phiếu nhập (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi:

| Commit | Nội dung |
|---|---|
| `1414d04b4` | D18 / D19: giá phiếu kho theo ĐMH, thủ kho không thấy không nhập tiền, `po_price_sync` |
| `bd4b7f414` | N4-1..N4-5 (ghi nhận nội bộ, bên nhận theo bên gửi, lập lại khi ghi trùng, giữ lý do, api.md) |
| `2f0e3e1cd` | Bài canh phạm vi, độ dài ô chữ, dựng lại bảng api.md Kho |
| `3fe7b3f0a` (merge `9678d3879`) | Giao diện: câu *Giá đã cập nhật theo ĐMH ngày ...*, ô `current_unit_cost` / `current_amount` trên phiếu nhập |

## 1. Kết luận

**TRẢ LẠI.** Hai lỗi chặn ở phần D19 / D18 (mục 2). N4-1..N4-5 đạt. Phần giao diện đạt (mục 6), chỉ có một lỗi nhỏ kéo theo lỗi
làm tròn ở máy chủ.

Những điều Agent 2 báo đã kiểm từng điều trong mã và đều đúng, trừ chỗ ghi *price_adjust_service.update_po*: hàm thật là
`price_adjust_service.adjust_prices` (đã móc đúng).

## 2. Lỗi chặn

### C1. Hàng đã chuyển sang kho / kho con khác bị coi như đã xuất: toàn bộ phần chênh vào chi phí

- Chỗ: `backend/app/modules/stock/posting_service.py:376-387` (luật chia của phiếu điều chỉnh giá trị) được
  `backend/app/modules/stock/po_price_sync.py:116-122` dùng nguyên: phiếu ngầm lập ở `warehouse_id` của phiếu nhập gốc, dòng mang
  đúng khóa tồn của dòng nhập (kho, thương hiệu, tình trạng, lô, chủ hàng). Tỷ lệ vào tồn = `tồn hiện tại của ĐÚNG dòng tồn đó /
  số nhập`.
- Kịch bản đã chạy thật (bài thử tay ngoài repo): nhập 60 cái theo ĐMH giá 1.000 vào kho HL, lập phiếu chuyển 60 cái sang kho BS
  (hàng vẫn nằm trong kho), Thu mua sửa giá lên 1.200. Kết quả: phiếu ngầm `amount = 0`, `expense_amount = 12.000`; kho BS vẫn
  60 cái giá trị 60.000. Đúng luật D19 phải là 12.000 vào giá trị tồn.
- Mức ảnh hưởng: luồng thường gặp nhất của mô hình ba cấp là nhập vào một kho con rồi *ghi nhận nội bộ* sang kho con khác (Chờ kiểm
  sang Dùng được) hoặc chuyển sang kho vật lý khác. Mọi lần sửa giá sau đó đều đẩy hết phần chênh vào chi phí, giá trị tồn sai
  vĩnh viễn (không có đường sửa tay vì D19 cấm sửa giá trên phiếu kho).
- Chiều ngược cũng lệch (thấy trong bài thử tay thứ hai): nhập 10 theo ĐMH A, xuất hết 10, nhập 10 khác (không theo ĐMH) vào cùng
  dòng tồn, sửa giá ĐMH A: 2.000 vào giá trị tồn dù hàng của ĐMH A đã xuất hết. Chiều này là giới hạn của giá bình quân, chấp nhận
  được nếu chủ dự án đồng ý; chiều hàng-đã-chuyển thì sai luật rõ.
- Gợi ý sửa: phiếu ngầm không dùng một dòng tồn của kho nhập. Tính số còn tồn theo mã trên mọi kho của cùng công ty (hàng của mình,
  trừ kho Hủy nếu chủ dự án muốn coi Hủy là đã mất), `ratio = min(1, tổng tồn / số nhập)`; phần vào tồn chia cho các dòng tồn đang
  có hàng theo tỷ lệ số lượng (mỗi dòng tồn một dòng phiếu ngầm, có thể phải cho phiếu ngầm nhiều kho, hoặc mỗi kho một phiếu).
  Cách gọn hơn: lần theo phiếu chuyển (ghi nhận nội bộ, chuyển thường, chuyển lỗi / hủy) đi ra từ dòng tồn của phiếu nhập để biết
  hàng đang nằm đâu. Cần bài kiểm: nhập, ghi nhận nội bộ sang kho con khác, sửa giá; nhập, chuyển kho vật lý khác, sửa giá.

### C2. Giá mua gần nhất đọc cả đơn bị trả lại, đơn chờ duyệt và đơn của công ty khác

- Chỗ: `backend/app/modules/stock/po_receipt_sync.py:166-184` (`last_purchase_costs`), dòng 176 chỉ loại `draft`, `cancelled`;
  không lọc công ty.
- Kịch bản đã chạy thật:
  1. Có một ĐMH trạng thái `rejected` (Bị trả lại) giá 9.999; lập và xác nhận phiếu *Nhập khác* cùng mã: phiếu nhận đơn giá 9.999.
  2. Có một ĐMH đã duyệt của công ty ABA giá 7.777; phiếu *Nhập khác* của công ty IDA nhận đơn giá 7.777.
  Đơn `submitted` (chờ duyệt), `processing` cũng lọt theo cùng cách. Chính docstring của hàm ghi *Đơn chưa duyệt, đã hủy không
  tính*, mã làm khác.
- Vì sao chặn: phiếu nhập không theo ĐMH không bao giờ được máy cập nhật lại giá (D19 chỉ đồng bộ phiếu theo ĐMH) và không ai được
  sửa giá trên phiếu kho, nên một giá sai ở đây nằm luôn trong giá trị tồn; muốn sửa chỉ còn cách hủy phiếu lập lại. Giá của pháp
  nhân khác chảy vào giá vốn của pháp nhân này là lệch phạm vi công ty (điểm soi 4).
- Gợi ý sửa: lọc `PurchaseOrder.status.in_(("approved", "partial", "received", "completed"))` (cùng bộ với
  `serializer._PO_APPROVED_STATUSES`) và `PurchaseOrder.company_id == doc.company_id` (truyền công ty của phiếu vào hàm). Nếu chủ
  dự án muốn khi công ty mình chưa từng mua thì lấy giá công ty khác, ghi rõ thành luật và thêm cảnh báo. Thêm `limit` theo mã
  (hiện hàm nạp MỌI dòng ĐMH của các mã rồi lọc bằng Python). Bài kiểm: đơn bị trả lại, đơn chờ duyệt, đơn công ty khác không được
  lấy giá.

## 3. Lỗi nhỏ

1. **Làm tròn sinh phiếu ngầm 0,01 đồng.** `po_price_sync.py:63-67` (`base_amount`): phiếu nhập theo đơn vị giao dịch có chi phí kèm
   tính vào tồn thì lấy `qty × unit_cost` (đơn giá đã làm tròn 4 số lẻ) thay cho tổng tiền chứng từ. Bài thử tay: ĐMH 10 cuộn ×
   50.000, hệ số 24, chi phí kèm 1.000 vào tồn; ngay lần đồng bộ đầu (giá ĐMH không đổi) máy lập phiếu ngầm `amount = 0,01`. Kéo
   theo: màn hiện câu *Giá đã cập nhật theo ĐMH ngày ...* và *lúc nhập ...* dù giá không đổi. Sửa: khi `entry_qty` có thì dùng
   `entry_qty × giá một đơn vị giao dịch` (tính lại từ `line.amount` trừ phần chi phí kèm, hoặc lưu riêng phần chi phí kèm của dòng).
2. **Phiếu điều chỉnh giá trị lập tay trỏ dòng nhập theo ĐMH bị máy xóa im lặng.** `value_adjustments` (`po_price_sync.py:41-60`)
   cộng cả phiếu tay. Bài thử tay: kế toán lập phiếu điều chỉnh +5.000 trỏ dòng nhập theo ĐMH; lần *Lưu* đơn kế tiếp (giá không đổi)
   máy lập phiếu ngầm -5.000. Đúng tinh thần D19 (giá trị theo ĐMH) nhưng người lập không được báo. Nên chặn ngay lúc lưu / xác nhận
   phiếu tay trỏ dòng nhập theo ĐMH (câu: *Dòng nhập theo ĐMH, giá trị đi theo giá ĐMH*), hoặc chủ dự án quyết bỏ phiếu tay khỏi phép
   tính.
3. **Phiếu sao chép giữ ô tiền cho người thiếu quyền.** `controller.copy_stock_doc` không gọi `_clear_money`: thủ kho sao chép một
   phiếu điều chỉnh giá trị / phiếu xuất bán của kế toán là có phiếu nháp mang số tiền (không thấy, nhưng xác nhận được). Thêm
   `_clear_money` như đường tạo.
4. **Xếp theo cột che.** `GET /api/stock/docs` nhận `sort_by=extra_cost` (cột thật của `StockDoc`, `apply_sort_from_request`) với
   mọi người: người thiếu `stock_value.read` dò được thứ tự chi phí kèm (luật chung mục 8). Chặn khóa tiền khi `_value_doc_ids` rỗng.
5. **Trả nhà cung cấp theo giá lúc nhập.** `posting_service.py:333-337` lấy giá trả theo `ref.amount / ref.qty` của dòng nhập gốc, không
   cộng các phiếu ngầm: sau khi giá ĐMH đổi, trả hàng làm lệch giá trị còn lại. Dùng `current_costs` cho giá trả.
6. **Hủy theo ngày gốc.** `_cancel_once` hủy dây chuyền phiếu ngầm với cùng `on_date`: chọn *lấy ngày phiếu gốc* thì phiếu hủy của
   phiếu ngầm mang ngày sớm hơn chính phiếu ngầm. Nên để phiếu hủy của phiếu ngầm lấy ngày hôm nay.
7. **Tài liệu cũ.** Docstring `controller.get_stock_doc` (dòng 154) và bảng `api.md` dòng `GET /api/stock/docs/{doc_id}` còn ghi
   *giá của phiếu xuất, phiếu chuyển chỉ có khi giữ `stock_value.read`*; từ D18 là mọi loại phiếu.
8. **Nhật ký thay đổi.** `tab_stock_doc_line` (đơn giá, thành tiền) ghi giá trị thật vào `tab_change_log`, không che theo
   `stock_value.read` như `tab_bom_line`. Chỉ người có quyền nhật ký hệ thống đọc được nên không gấp; nên khai che ở
   `core/change_log_read_policy.py` cho đủ luật D18.
9. **Bài kiểm còn mỏng ở đường `adjust_prices`** (nút *Điều chỉnh giá*) và vòng lập lại `ConcurrentWrite` của `sync_po_prices`: hai
   đường này chưa có bài riêng.

## 4. Những gì đã kiểm (theo sáu điểm soi)

| Điểm | Kết quả | Căn cứ |
|---|---|---|
| 1. `sync_po_prices` commit giữa giao dịch Sửa giá | **Đạt.** Mọi nơi gọi (`reprice_po`, `adjust_prices`, `sync_po` trong `update_po`, nhận hàng, nhập Excel, sau xác nhận / hủy phiếu) đều gọi SAU commit chính của ĐMH. `db.commit()` đầu hàm chỉ đẩy nốt việc phụ đã ghi (nhật ký, sổ giá) vốn sẽ commit ở cùng request. Không còn bước nào sau đó có thể lùi Sửa giá, nên phiếu ngầm không lệch vì Sửa giá lùi. Lỗi trong phần kho bị nuốt (bài `test_loi_khi_cap_nhat_gia_khong_chan_sua_gia_dmh` đạt) | đọc mã + pytest |
| 2. Cộng đôi | **Đạt** cho gọi lại, đổi giá hai lần, xuất một phần, phiếu nhập đã hủy, hủy phiếu nhập kéo hủy phiếu ngầm. Phần chênh tính lại từ đầu (`amount + expense_amount` của phiếu điều chỉnh đã xác nhận, chưa hủy), khóa phiếu nhập `FOR UPDATE` trước khi đọc. **Không đạt** khi hàng đã chuyển kho (C1) và lệch 0,01 (lỗi nhỏ 1) | pytest + bài thử tay |
| 3. Lộ tiền | **Đạt** ở: danh sách (`total_amount`, `extra_cost`), chi tiết (mọi ô `MONEY_LINE_KEYS`, `price_updated_at`), xem trước / xác nhận / hủy / ghi nhận nội bộ (`as_dict(show_value)` bỏ `amount`; câu cảnh báo không có số tiền), báo cáo và xuất Excel (`Column.money`), thẻ kho (`item_detail`), tồn kho vật lý / kho tổng / kho con (`Viewer.sees_money`), `po-lines` (không có giá). Ô tiền gửi lên bị bỏ đúng như Agent 2 báo; ô không gửi giữ số đã lưu. Còn: xếp theo `extra_cost` (lỗi nhỏ 4), sao chép phiếu (lỗi nhỏ 3), nhật ký thay đổi (lỗi nhỏ 8) | đọc mã + pytest |
| 4. Phạm vi công ty | Phiếu ngầm lập đúng `company_id`, `warehouse_id` của phiếu nhập; `ref_line_id` kiểm cùng công ty (`doc_service._sync_lines`). **Không đạt** ở giá mua gần nhất (C2) | đọc mã + bài thử tay |
| 5. Lập lại N4-3 | **Đạt.** `internal-move` và `sync_po_prices` lặp tối đa `RETRIES` (3) lần; `post_stock_doc(retry=False)` lùi giao dịch trước khi ném `ConcurrentWrite` nên phiếu nháp mất theo, không để dòng rác (bài đếm số phiếu trước sau đạt); chỉ bắt `ConcurrentWrite`, lỗi khác đi tiếp (internal-move) hoặc ghi log rồi bỏ phiếu đó (`sync_po_prices`) | đọc mã + pytest |
| 6. Bài kiểm có kiểm luật thật | Phần lớn có: so số tiền cụ thể (12.000; 8.000 / 4.000; 12.000 rồi -18.000), so tồn và giá trị, đếm phiếu, gọi qua API với hai vai. Thiếu ca chuyển kho (C1), ca giá mua gần nhất bị lọc (C2), ca `adjust_prices` | đọc bài |
| N4-1 | Đạt: `touches_defect` xét cả hai đầu; ghi nhận nội bộ ra khỏi Lỗi / Hủy trả 400; phiếu chuyển thường cùng kho vật lý chạm Lỗi / Hủy máy xếp kiểu 2 và bắt lý do lúc xác nhận | đọc mã + pytest |
| N4-2 | Đạt: gửi lại ô bên nhận cũ thì theo bên gửi mới; ô bên nhận khác bên gửi cũ thì giữ | đọc mã + pytest |
| N4-4 | Đạt: phiếu kiểu 2 đã xác nhận gửi ghi chú rỗng / toàn dấu cách / `null` đều 400; sửa sang lý do khác được | đọc mã + pytest |
| N4-5 | Đạt: `api.md` mục 4 ghi rõ ca dòng giữ hộ không thương hiệu | đọc tài liệu |

## 5. Kết quả chạy kiểm

- Máy chủ: `pytest` 11 tệp (`test_gia_kho_theo_dmh_cr810`, `test_ghi_nhan_noi_bo_cr810`, `test_kho_ba_cap_cr810`,
  `test_kho_phieu_nhap`, `test_kho_phieu_nhap_xuat`, `test_pham_vi_duong_vong`, `test_canh_do_dai_o_chu_cr538`,
  `test_sua_gia_dmh_sau_duyet_cr794`, `test_sua_gia_sau_duyet_dmh`, `test_lich_su_mua_tu_luc_nhan_hang_cr790`,
  `test_so_gia_san_pham_cr784`): **268 đạt, 0 hỏng** (111 giây, `-n 3`).
- Bài thử tay (5 ca, để ở thư mục tạm ngoài repo, không commit): xác nhận C1, C2, lỗi nhỏ 1, lỗi nhỏ 2 như mô tả.
- Giao diện: xem mục 6.

## 6. Giao diện (commit `3fe7b3f0a`)

Kết luận phần giao diện: **đạt**, một lỗi nhỏ.

| Kiểm | Kết quả |
|---|---|
| Người thiếu `stock_value.read` không thấy số tiền, không thấy câu | Đạt. Câu chỉ hiện khi `!hideMoney && doc.price_updated_at` (`stock-doc-detail-page.tsx:803`); `hideMoney` = thiếu quyền HOẶC máy chủ trả `can_see_value = false`. Máy chủ cũng trả `null` cho `price_updated_at`, `current_*`, `unit_cost`, `amount` nên dù cờ phía trình duyệt sai vẫn không có số. Cột đơn giá, thành tiền không dựng khi `hideMoney` (`getStockDocLineLayout`). Ô `amount` / `unit_cost` gặp `null` không hiện `0`, không hiện *lúc nhập* |
| Màn khớp trường máy chủ trả | Đạt. Kiểu `StockDocLine.current_unit_cost`, `current_amount`, `StockDoc.price_updated_at` khớp `serialize_doc`; `lineFromDoc` đọc đủ; `buildDocPayload` KHÔNG gửi `current_*` lên (chỉ trải `preserved` gồm `aged_from`, `to_lot_id`, `source_line_id`, `ref_line_id`). Đơn giá hiện tại so với `unit_cost` (cùng cơ sở: chưa gồm chi phí kèm), thành tiền hiện tại so với `amount` (cùng cơ sở: có chi phí kèm) |
| Lỗi nhỏ | Ngưỡng lệch `0,001` của `priceChanged` nên lệch 0,01 do lỗi làm tròn máy chủ (mục 3, lỗi nhỏ 1) cũng hiện *lúc nhập* và câu cập nhật. Sửa ở máy chủ là đủ. Ngoài ra cột *Tổng tiền* ở danh sách phiếu vẫn là tổng lúc nhập, trong khi màn chi tiết hiện thành tiền hiện tại: nên ghi rõ ở bài HDSD hoặc cho máy chủ trả thêm tổng hiện tại |
| `npm run typecheck` | 0 lỗi |
| `npx vitest run src/modules/inventory` | 38 tệp, 470 bài đạt, 0 hỏng (242 giây) |
