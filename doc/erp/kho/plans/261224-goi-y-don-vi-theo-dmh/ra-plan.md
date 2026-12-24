# Rà plan gợi ý đơn vị tồn theo ĐMH (Agent 4)

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 4, có đóng vai người phòng Sản phẩm điền đơn vị cho khoảng 6.000 mã |
| Đối tượng | [plan.md](plan.md) bản 0.1 (Agent 5), so mã nguồn erp-v2 |
| Kết quả | **Đạt hướng, phải sửa 5 điểm trước khi lập trình** (P1-P5), nên sửa 5 điểm (S1-S5) |

## 1. Đã soát, đúng

- **Nguồn đọc đúng bảng, đúng cột.**
  - `tab_po_item.product_code` / `unit` / `po_id`; `tab_purchase_order.status` là chuỗi, có `cancelled`.
  - Sổ giá `tab_product_price_ledger`: `source_type` 1 là lịch sử cũ nạp Excel, 2 là dòng ĐMH, 3 là sổ Misa
    (ghi chú ở `product_price/model.py`). Bỏ nguồn 2 để không đếm hai lần là đúng.
  - Ghép mã `UPPER(TRIM())` tương đương `normalized()` của Kho (`incoming_split.py` 21).
- **Ghi qua ORM giữ chữ và id khớp.** `sync_rules._sync_pair`: id đổi thì chép tên chuẩn vào chữ. Đặt từ trống sang có
  không bị luật 3 chặn (`_check_unit_change_allowed` thoát ngay khi `old_id is None`).
- **Không chạm tệp của Được.** Máy chủ nằm ở `stock/`, giao diện nằm ở `inventory/`. `UnitCategory.PACKAGING = 6`
  (`core/product_codes.py`) khớp câu đếm.

## 2. Phải sửa trước khi lập trình

### P1. Quyền: `product` read là quyền của MỌI nhân viên

- Vai `employee` (*Nhân sự*, `seed.py` 307-309) có `product` read phạm vi `all`, để lập yêu cầu mua.
- Plan gác menu và hai đường GET bằng `product` read. Vậy:
  1. Mọi nhân viên thấy phân hệ Kho, vì `canOpenModule` đếm mục menu còn hiện, và mục *Mã chưa có đơn vị* hiện cho họ.
  2. Popup chi tiết lộ số ĐMH, số lượng, NCC cho người không có quyền xem ĐMH và NCC.
- Sửa:
  - Menu và đường danh sách: cần `product` write, **hoặc** `stock` read (người Kho).
  - Popup: số ĐMH chỉ hiện khi có `purchase_order` read, tên NCC chỉ hiện khi có `supplier` read; thiếu thì bỏ trống.
    Cột Lý do ở bảng ngoài cũng theo luật này (chỉ ghi *gần nhất 03/12/2026*, không ghi số ĐMH).
  - Bài kiểm 10 thêm hai ca: vai *Nhân sự* không thấy màn; người có `product` read mà thiếu `purchase_order` read thì
    không thấy số ĐMH.

### P2. Lọc sai tập mã

1. **Mã không vào sổ kho.** `Product.is_stock_item = False` hoặc `item_role = FEE_SERVICE` (phí, dịch vụ) thì Kho không
   lập phiếu (luật 4). Plan không lọc, nên các mã này lẫn vào 6.415 dòng, làm người dùng mất công. Phải bỏ khỏi danh sách và
   khỏi dòng đếm. Mã ngưng dùng (`is_active = False`) để ở một ô lọc, mặc định ẩn.
2. **Định nghĩa *chưa có đơn vị* phải theo id.** Plan [261224-don-vi-ton-theo-id](../261224-don-vi-ton-theo-id/plan.md)
   chốt Kho chỉ đọc `stock_unit_id`. Vậy:
   - Màn này lấy `stock_unit_id IS NULL`, không phải chữ `unit` trống.
   - Mục 6.2 *mã đã có đơn vị (id hoặc chữ) thì bỏ qua* phải là *id có thì bỏ qua*.
   - Nếu không, mã có chữ lạ mà id trống (Kho coi là chưa có đơn vị) sẽ không bao giờ lên màn để sửa.
   - Mã có chữ thì hiện thêm *chữ đang ghi: X, chưa khớp danh mục*.
   - Câu đếm ở Phụ lục A viết theo chữ, dùng cho prod hôm nay (chưa có cột) thì được. Màn thì theo id.
3. **ĐMH không phải mua thật.** Ngoài `cancelled` còn ĐMH `rejected` và `draft`, và dòng của ĐMH đang chạy bị hủy riêng
   (`progress_status = 'cancelled'`). Cả ba nên bỏ. Thêm vào bài kiểm 3.

### P3. *Một mã lỗi không làm hỏng các mã khác* chưa có cách làm

- Ghi 500 mã trong một lần `flush`: một mã làm `sync_rules` ném lỗi (ví dụ id đơn vị không còn) là cả lần lưu hỏng.
- Phải kiểm trước từng mã: mã còn id trống, còn vào sổ kho, đơn vị còn trong danh mục. Rồi ghi từng mã trong
  `begin_nested()` (savepoint), mã lỗi vào danh sách *bỏ qua*.
- Đọc lại mã bằng `with_for_update()`: hai người cùng bấm Ghi một mã thì người sau thấy đã có đơn vị.
- Thêm bài kiểm: trong 3 mã có 1 mã lỗi thì 2 mã còn lại vẫn ghi.

### P4. Quyền xuất Excel lệch với bảng người dùng

Bảng 3.1 ghi Kho *xuất Excel gửi Sản phẩm*, nhưng vai Kho chỉ có `product` read (`_STOCK_CATALOG_READS`), còn đường
xuất cần `product` export. Chọn một trong hai cách:

- (a) Xuất theo `product` read cộng điều kiện của P1. Tệp không có giá, chỉ có mã, tên, đơn vị gợi ý.
- (b) Sửa bảng 3.1: Kho không xuất được.

Agent 4 nghiêng (a). Nhập Excel nên dùng `product` import cho khớp màn Sản phẩm; ghi vẫn cần `product` write.

### P5. Dấu hiệu thứ 3 ở mục 5 không bao giờ bật

`pack_spec.latest_factors` chỉ đọc dòng có đơn vị tồn bằng đơn vị tồn **hiện nay** của mã (docstring dòng 115; dòng 124 bỏ
cặp không có đơn vị tồn). Mã chưa có đơn vị thì cũng chưa có dòng phiếu kho. Bỏ dấu hiệu này. Dấu hiệu 2 (cặp mã NCC khai quy
cách) giữ lại: đó là bằng chứng đơn vị mua lớn hơn đơn vị tồn.

## 3. Nên sửa (vai người dùng, 6.000 dòng)

Đóng vai người phòng Sản phẩm: có 2.691 mã một đơn vị, gần hết là *Cái*, mỗi lần ghi tối đa 500.

- **S1. Chọn nhanh vượt trang.** Plan ghi *tick mọi dòng kiểu 1 đang hiện theo bộ lọc*. Có phân trang thì *đang hiện* là một
  trang hay mọi trang? Đề xuất:
  - Nút tick mọi dòng hợp lệ của **bộ lọc**, tối đa 500, máy chủ trả danh sách id.
  - Hộp xác nhận ghi *500 trong 2.691 mã*.
  - Ghi xong bảng tải lại, bấm tiếp. Mất khoảng 6 lần cho 2.691 mã.
- **S2. Lọc theo đơn vị gợi ý.** Thêm ô *Đơn vị gợi ý* (Cái, Bộ, Kg...). Người dùng lọc *Cái*, liếc tên, rồi ghi cả loạt.
  Đó là cách làm nhanh nhất với dữ liệu này.
- **S3. Cỡ trang và ô chọn đơn vị.**
  - Cho chọn 50 / 100 / 200 dòng một trang.
  - Ô *Đơn vị chọn* nên là ô gõ tìm, chỉ dựng khi bấm vào. Dựng sẵn hàng trăm ô chọn đầy đủ danh mục thì màn nặng.
- **S4. *Chai* là đơn vị đóng gói.** Thành phẩm như HH00005 đếm theo *Chai* là đúng, nhưng sẽ dính cảnh báo đóng gói và bị
  loại khỏi Chọn nhanh. Dev hôm nay có 0 mã như vậy. Sau khi A1 đọc số prod (mục 2.2), nếu nhiều thì chỉ cảnh báo khi có
  thêm dấu hiệu 2. Ghi thành câu hỏi ở mục 9.
- **S5. Dòng đếm sau khi ghi.** Ghi xong phải đếm lại theo bộ lọc. Có câu *Đã ghi 118 mã, còn 2.573 mã một đơn vị* thì người
  dùng biết còn bao nhiêu lượt.

## 4. Bài kiểm: 12 bài chưa đủ

Cần thêm (đánh số tiếp):

13. Vai *Nhân sự* không thấy màn; thiếu `purchase_order` / `supplier` read thì không có số ĐMH, tên NCC (P1).
14. Mã `is_stock_item = False` và mã phí, dịch vụ không lên danh sách, không vào dòng đếm (P2.1).
15. Mã có chữ lạ mà `stock_unit_id` trống vẫn lên danh sách, ghi được (P2.2).
16. ĐMH `rejected` / `draft`, dòng `progress_status = 'cancelled'` không đếm (P2.3).
17. Trong 3 mã có 1 mã lỗi: 2 mã còn lại vẫn ghi, mã lỗi có lý do (P3).
18. Chọn nhanh theo bộ lọc trả tối đa 500 id, bỏ dòng có cảnh báo (S1).

Bài 4 (*Kiện không xuất hiện*) đúng hướng. Thêm một ca: sổ giá nguồn 1 / 3 có `unit` là *Kiện* thì vẫn đếm, vì đó là đơn
vị mua thật, không phải `ship_unit`.

## 5. Xem lại bản 0.2 (63cdcdd4d, 24/12)

**Đạt, lập trình được** khi plan đơn vị theo id xong. P1-P5 và S1-S5 đều đã vào plan:

- P1: gác *`product` write hoặc `stock` read*; số ĐMH và tên NCC theo quyền, áp ở cả lý do, popup và Excel.
- P2: tập mã theo id, bỏ mã không quản tồn và mã phí, dịch vụ; bỏ ĐMH bị từ chối, ĐMH nháp và dòng đã hủy.
- P3: ghi từng mã bằng savepoint, đọc lại bằng `with_for_update`.
- P4: xuất theo quyền xem, nhập theo `product` import.
- P5: bỏ dấu hiệu `latest_factors`.
- S1-S5: có đường `quick-pick`, lọc theo đơn vị gợi ý, cỡ trang, ô gõ tìm, đếm lại sau khi ghi. *Chai* thành câu hỏi 4.
- Bài kiểm 13-18 viết đúng các điểm trên.

Một điểm nhỏ khi lập trình: hai đường `quick-pick` và `export` phải khai **trước** `/{product_id}` trong router. Nếu khai
sau thì FastAPI so `export` với tham số id kiểu số và trả 422.
