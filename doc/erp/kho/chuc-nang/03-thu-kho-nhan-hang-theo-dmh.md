# THỦ KHO NHẬN HÀNG THEO ĐƠN MUA HÀNG — THIẾT KẾ

| | |
|---|---|
| Bản | 1.2 |
| Ngày | 25/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Nháp; chủ dự án đã chốt các điểm ở mục 13.1; điểm thiết kế tự quyết ở mục 13.2; phần máy chủ đã lập trình (bao-CR-810, điểm tự quyết khi lập trình ở mục 13.3) |
| CR liên quan | Cấp số khi bắt đầu lập trình; nối tiếp bao-CR-810 (sổ kho sản xuất). Gộp tồn theo thu mua vào sổ: [tệp 04](04-gop-ton-thu-mua-vao-so-kho.md) |

Tài liệu này là thiết kế, chưa phải mã. Căn cứ là mã thật trên `erp-v2` ngày 12/12/2026, các tệp ghi ở từng mục.
Từ ngữ của sổ kho xem [giải thích từ ngữ](../tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md).

**Bản 0.2, 0.3** chốt phạm vi theo kho được giao, lần nhận ngoài kế hoạch, cắt giá, không gọi đồng bộ trong vòng nhập liệu.
**Bản 0.4** đổi lõi sang đồng bộ hai chiều theo phần chênh, thêm kho thường và kho lỗi ở mỗi nơi gia công.

**Bản 1.2** (25/12/2026): ĐMH ghi kho vật lý thì phần chênh vào ngăn Dùng được của kho đó; Kho tổng, kho vật lý thiếu ngăn thì vào dòng chờ
(mục 8.6 ca 7, mục 8.8, mục 13.3 điểm g; 2a2c4b744).

**Bản 1.1** (25/12/2026): dòng chờ thiếu quy cách có nút *Chọn quy cách* (mục 8.5; 9961460a3).

**Bản 1.0** (25/12/2026): câu báo dòng chờ viết lại, nói rõ ai làm gì (mục 8.3, 8.4, 8.5, 8.6; [bảng soát câu báo](../kiem-thu/261225-soat-cau-bao-kho.md)).

**Bản 0.9** (25/12/2026): máy chỉ tự điền đơn vị tồn khi màn *Mã chưa có đơn vị* cũng chọn sẵn đúng một đơn vị (mục 8.5; plan
[261224](../plans/261224-goi-y-don-vi-theo-dmh/plan.md) mục 2.3).

**Bản 0.8** (25/12/2026): hệ số lần trước nhớ theo từng nhà cung cấp, không mượn của nhà khác (mục 8.5; plan [261223](../plans/261223-quy-doi-don-vi-tinh/plan.md) mục 5.3).

**Bản 0.7** (23/12/2026): số nhận luôn theo đơn vị của dòng đơn, không theo đơn vị vận chuyển; Kg với Gram, Lít với ML máy tự đổi (mục 8.5).

**Bản 0.6** theo lượt rà cuối:

- Phiếu tự sinh được miễn luật *loại nhập xuất ngưng dùng*, để dùng `DC_DOI_CHIEU`.
- Nhập liệu và hoàn tác lô không commit giữa chừng; chỉ khóa và đọc lại.
- Đơn vị ĐMH khác đơn vị tồn: hộp ghi lần nhận hỏi hệ số.
- Móc ghi ĐMH đọc lại lần giao có khóa. Lỗi khóa thành thử lại.
- Linh hoạt hơn: sửa trên form cũ thì cộng phần mình sửa rồi cảnh báo; mã chưa có đơn vị tồn thì máy điền (luật này đổi ở bản 0.9); phần trước khi bật sổ có
  nhãn riêng, không báo lệch.

**Bản 0.5** theo lượt rà thứ ba:

- Chiều kho → ĐMH cộng, trừ số nhận **ngay trong giao dịch xác nhận hoặc hủy phiếu**. Bỏ trạng thái từng dòng phiếu; chỉ phần
  không ghi ngay được mới nằm ở bảng phần chênh.
- Chụp số nhận sau khi mở giao dịch mới và khóa; phiếu trỏ lần giao phải đúng đơn, đúng công ty; ô chọn ĐMH và *Bỏ qua* lọc theo
  phạm vi.
- Linh hoạt hơn: đơn chưa duyệt, đơn vị không đổi được vẫn cho xác nhận phiếu, phần ĐMH để chờ; thu mua giảm số nhận mà không còn
  phiếu tự sinh để hủy thì máy tự lập phiếu điều chỉnh giảm.
- Giá ĐMH điền lúc xác nhận; gộp nguồn lần giao *kho thêm* thành một mã; màn danh sách bỏ ba cột tổng hợp.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Mã đang chạy thế nào](#2-mã-đang-chạy-thế-nào)
3. [Phương án chọn](#3-phương-án-chọn)
4. [Ai thấy đơn nào, ghi được lần giao nào](#4-ai-thấy-đơn-nào-ghi-được-lần-giao-nào)
5. [Màn hình](#5-màn-hình)
6. [API và quyền](#6-api-và-quyền)
7. [Ghi số nhận, thêm lần nhận, hai người cùng sửa](#7-ghi-số-nhận-thêm-lần-nhận-hai-người-cùng-sửa)
8. [Đồng bộ hai chiều với sổ kho sản xuất](#8-đồng-bộ-hai-chiều-với-sổ-kho-sản-xuất)
9. [Dữ liệu cũ](#9-dữ-liệu-cũ)
10. [Thay đổi dữ liệu](#10-thay-đổi-dữ-liệu)
11. [Bài kiểm](#11-bài-kiểm)
12. [Rủi ro và việc để sau](#12-rủi-ro-và-việc-để-sau)
13. [Điểm đã chốt và điểm tự quyết](#13-điểm-đã-chốt-và-điểm-tự-quyết)
14. [Tệp sẽ đụng khi lập trình](#14-tệp-sẽ-đụng-khi-lập-trình)

## 1. Mục đích

- Thủ kho có một màn riêng: thấy các đơn mua hàng (ĐMH) đã duyệt có hàng về **kho mình được giao**, mở một đơn, **ghi từng lần
  nhận** (số, ngày, kho nhận, kết quả kiểm), xem mỗi lần giao đã nhận mấy lần và kết quả kiểm.
- Thu mua vẫn gõ số nhận ở tab lần giao trên ĐMH như cũ.
- Số nhận trên lần giao và sổ kho **đồng bộ hai chiều**, mỗi thay đổi đi sang bên kia đúng một lần.
- Thủ kho **không thấy giá**. Máy chủ cắt giá khỏi dữ liệu trả về.

**Kế hoạch giao** là các lần giao thu mua lập ở tab vận chuyển của ĐMH. Một lần giao có thể nhận **nhiều lần**; mỗi lần nhận ở kho
đã bật sổ là **một phiếu nhập kho**.

Tiêu chí *lập phiếu nhập từ ĐMH không quá ba bước* của [kế hoạch đợt 1](../plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md)
mục 6 đạt bằng màn này: mở đơn, bấm *Ghi lần nhận*, gõ số rồi xác nhận.

## 2. Mã đang chạy thế nào

| Việc | Ở đâu | Điều cần biết |
|---|---|---|
| Trạng thái đơn | `PurchaseOrder.status` (chuỗi) | `STATUS_AFTER_APPROVE` (`purchase_order/model.py`) = `approved`, `partial`, `received`, `processing`, `completed`. Duyệt đơn ở `controller.approve_po` |
| *Đã đặt hàng* | `POItem.progress_status = ordered` | Trạng thái của **dòng**; tự lên khi đơn đã duyệt và có Mã đơn MISA |
| Lần giao | `PODelivery` | `received_qty`, `received_date`, `warehouse_code`, `ship_qty`, `promised_date`, `qc_result`, các ô tiền vận chuyển |
| Lưu lần giao | `delivery_service._save_deliveries` qua `edit_service.update_po` | Màn ĐMH gửi **cả đơn**. Lần giao không có trong dữ liệu gửi lên thì **bị xóa ngầm** (dòng 56 đến 59). Không có khóa lạc quan |
| Hiệu ứng nhận hàng | `delivery_service.recompute_effects` | Phiếu nhập ngầm, tồn theo thu mua (`tab_inventory`), công nợ hàng, công nợ vận chuyển |
| Nơi gọi `recompute_effects` | `create_po`, `update_po`, `price_adjust_service`, `reprice_service`, `po_import.py`, `import_tool/service._revert_po` | Nhập liệu ghi lần giao bằng `upsert_delivery` (dòng 273), commit ở dòng 350 khi `apply=True`; `revert_batch` commit ở dòng 263 |
| Sổ kho sản xuất | `doc_service.create_doc`, `posting_service.post_stock_doc`, `cancel_stock_doc` | Không tự commit. Lỗi thì lùi **cả giao dịch**; đụng người khác thì tự lùi rồi thử lại ba lần. `create_doc` đòi là lần ghi đầu của giao dịch. Một lần xác nhận khóa dòng tồn trước rồi mới đọc thường |
| Mở giao dịch mới trước khi khóa | `stock/controller.py` dòng 258 | `confirm_stock_doc` gọi `db.commit()` trước khi xác nhận để đọc được dữ liệu mới nhất |
| Phiếu tự sinh | `StockDoc.is_auto` | `ensure_draft` ném 400 với phiếu `is_auto`, nên `delete_doc` không xóa được. Hủy cần `allow_auto=True` |
| Phiếu hủy | `posting_service._cancel_once` | Chép đầu phiếu theo `_COPY_DOC_FIELDS`, dòng theo `_COPY_LINE_FIELDS` kèm `ref_line_id`; **không** chép ba cột đơn vị giao dịch. Chặn người hủy trùng người lập khi luật đó bật |
| Đơn vị giao dịch của dòng phiếu | `entry_unit_id`, `entry_qty`, `entry_factor` | `qty = entry_qty × entry_factor`, `qty` theo đơn vị tồn |
| Luật so với lần giao | `rules._check_deliveries` (luật 12, 24, 26) | Hiện nay: nhập trừ trả của lần giao không vượt `received_qty`; kho phiếu khác kho lần giao thì cảnh báo |
| Loại điều chỉnh có sẵn | `reason_seed.py`: `DC_DOI_CHIEU` *Điều chỉnh theo đối chiếu* | Cần chứng từ gốc, đang **ngưng dùng** (`is_active = False`, dòng 51). Luật 2 chặn loại ngưng dùng (`rules.py` dòng 104, 105) |
| Kho | `Warehouse`: `warehouse_type`, `uses_stock_ledger`, `is_group`, `parent_id`; `get_descendant_ids` | Chưa có cờ kho lỗi; chưa có bảng gán người với kho |
| Quyền có sẵn | `goods_receipt` (phạm vi `company_id` + `created_by`); phiếu kho `stock_doc` (`create`, `write`, `approve` để xác nhận, `cancel`); giá `stock_value` | Seed: `pur_admin` `goods_receipt.read` phạm vi `all`, `pur_dept_admin` phạm vi `company` |

## 3. Phương án chọn

**Đồng bộ hai chiều theo từng lần thay đổi.** Mỗi bên chỉ đẩy **phần vừa đổi** sang bên kia, đúng một lần.

| Chiều | Khi nào | Bên kia đổi gì |
|---|---|---|
| Kho → ĐMH | Phiếu *Nhập mua* hoặc *Trả nhà cung cấp* trỏ một lần giao được xác nhận, hoặc bị hủy (lập ở màn phiếu kho hay do màn thủ kho lập) | `received_qty` cộng (nhập) hoặc trừ (trả); hủy thì ngược lại. Làm **ngay trong giao dịch xác nhận, hủy** |
| ĐMH → kho | Thu mua, nhập liệu hoặc hoàn tác lô đổi `received_qty` ở kho đã bật sổ | Chỉ **phần chênh** (mới trừ cũ, bắt trong cùng giao dịch lưu) thành phiếu tự sinh: nhập thêm khi tăng; hủy phiếu tự sinh hoặc điều chỉnh giảm khi giảm. Lưu lại mà số không đổi thì không làm gì |

Ví dụ: thủ kho ghi lần nhận 60, phiếu PN00101 xác nhận, ĐMH thành 60 trong cùng giao dịch. Thu mua sửa 60 thành 70: phần chênh +10
thành phiếu tự sinh PN00102 (10). PN00102 xác nhận **không** cộng ngược vào ĐMH.

Ba luật:

1. **Chống vòng lặp.** Chiều kho → ĐMH ghi thẳng `received_qty`, không đi qua chỗ bắt phần chênh. Phiếu tự sinh mang dấu *từ ĐMH*
   nên xác nhận hay hủy đều không đụng ĐMH.
2. **Đúng một lần.** Chiều kho → ĐMH nằm chung giao dịch với việc ghi sổ. Chiều ĐMH → kho: mỗi phần chênh có trạng thái *chờ* hoặc
   *xong*, chuyển sang *xong* trong cùng giao dịch với phiếu.
3. **Không mất.** Phần chưa ghi được nằm ở bảng phần chênh, trạng thái *chờ*, kèm lý do. Lần lưu sau, lúc duyệt đơn, hoặc nút *Thử
   ghi lại sổ kho* chạy tiếp; người có quyền *Bỏ qua* được.

Lịch sử không tràn vào sổ, không cần mốc ngày, phiếu lập sớm vẫn cộng đúng. Đổi lại hai bên **có thể lệch**; cách thấy ở mục 8.8.

Phiếu do màn thủ kho lập và phiếu tự sinh **xác nhận ngay**, không qua người thứ hai (chủ dự án duyệt).

**Hai kho ở mỗi nơi gia công.** Mỗi nơi là một **kho tổng** có hai kho con: kho thường và kho lỗi (cờ mới `Warehouse.is_defect`).
Hàng lỗi nhập vào kho lỗi; tình trạng dòng tồn luôn là *thường*.

Kho **chưa bật** sổ: không có phiếu; màn thủ kho ghi thẳng vào lần giao (7.4).

## 4. Ai thấy đơn nào, ghi được lần giao nào

### 4.1. Bảng gán thủ kho với kho

Bảng mới `tab_warehouse_keeper`, **nhiều với nhiều**.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| `id` + AuditMixin | | |
| `warehouse_id` | BIGINT, khóa ngoài `tab_warehouse.id` | Kho được giao. Gán **kho tổng** là gồm mọi kho con |
| `user_id` | BIGINT, khóa ngoài `tab_user.id` | Tài khoản thủ kho |
| `company_id` | BIGINT, khóa ngoài `tab_company.id`, cho phép trống | Chỉ nhận hàng của công ty này. Trống là **mọi công ty** |
| `note` | VARCHAR(255) | |

Khóa duy nhất (`warehouse_id`, `user_id`, `company_key`), `company_key` là cột sinh `COALESCE(company_id, 0)`. Model ở
`catalog/model.py`, khai vào `core/all_models.py`.

Quản trị gán ở **màn chi tiết kho**, nhóm *Thủ kho*: xem cần `role.read`, thêm và gỡ cần `role.write`. Xóa kho thì hàm xóa kho xóa
tường minh các dòng gán trước; không khai bảng gán vào `reference_guard`.

**Kho mình** = các kho được gán (kể cả kho con), **cộng** kho lỗi cùng kho tổng với một kho mình.

### 4.2. Ai thấy đơn nào

Ba điều chung: `is_deleted = false`; `status` thuộc `STATUS_AFTER_APPROVE` (`completed` chỉ xem); có ít nhất một dòng không
`cancelled`. Dòng chưa tới *Đã đặt hàng* vẫn hiện, gắn nhãn *Chưa đặt hàng*.

| Đường thấy | Ai | Thấy gì |
|---|---|---|
| **Theo kho được giao** | Người có dòng trong `tab_warehouse_keeper` | Đơn có ít nhất một dòng hàng thuộc kho mình, công ty khớp dòng gán (trống thì khớp mọi đơn) |
| **Theo phạm vi quyền** | Có `goods_receipt.read` phạm vi rộng | `apply_scope(PurchaseOrder, "goods_receipt", ...)`; thấy cả đơn |

Hai đường cộng lại (hợp). **Kho hiệu lực** của lần giao = `d.warehouse_code or it.warehouse_code`. **Dòng hàng thuộc kho mình** khi
kho của dòng, kho hiệu lực của một lần giao, hoặc kho của một phiếu nhập trỏ lần giao của dòng, thuộc kho mình. Dòng giao về nhiều
kho thì thủ kho chỉ thấy và ghi lần giao về kho mình.

Vai trò mẫu thủ kho mang `goods_receipt` phạm vi **`own`** nên chỉ thấy qua bảng gán. ĐMH mang `company_id = 0`: đường theo kho vẫn
thấy nếu dòng gán để trống công ty; trước khi lên, đếm và sửa các đơn này theo YCMH nguồn.

### 4.3. Ghi được lần giao nào

Cần `goods_receipt.write`, và: lần giao (hoặc dòng hàng, khi thêm lần nhận) thuộc kho mình, kho nhận chọn trong kho mình, **hoặc**
đơn nằm trong `apply_scope(..., "write")`; đơn thuộc `STATUS_AFTER_APPROVE` trừ `completed`, không khóa vì YCMH trả về; dòng không
`completed`, không `cancelled`. Dòng *Chưa đặt hàng* ghi được, kèm cảnh báo. Không ghi được thì vẫn hiện, kèm lý do.

### 4.4. Lọc trên màn

Kho nhận (chỉ kho mình), công ty, thương hiệu (`Product.brand_id`; mã chưa có thương hiệu hiện *Chưa có thương hiệu (nhập kho là DEGO)*: mọi lối nhập lấy thương hiệu của mã, không có thì DEGO), tiến độ nhận (Chờ nhận · Nhận một
phần · Đã nhận đủ), ô tìm theo số ĐMH, Mã đơn MISA, nhà cung cấp, mã hàng.

## 5. Màn hình

Hai màn mới trong phân hệ Kho của giao diện v2 (`frontend-v2/src/modules/inventory`), làm theo skill `them-man-v2`; nhóm *Thủ kho*
và cờ kho lỗi ở màn kho; ô chọn *Theo ĐMH* ở màn phiếu kho (5.4).

### 5.1. Danh sách: Nhận hàng theo ĐMH (`/inventory/receiving`)

Cột: Số ĐMH, Mã đơn MISA, Nhà cung cấp, Công ty, Ngày đặt, Kho nhận (các kho người xem thấy), Hẹn giao gần nhất, Tiến độ nhận (số
dòng đã nhận đủ trên số dòng còn hiệu lực). Không có cột tiền. Số lần nhận, kết quả kiểm, phần chờ chỉ ở màn chi tiết.

### 5.2. Chi tiết: một đơn (`/inventory/receiving/:poId`)

Đầu màn: số ĐMH, Mã đơn MISA, nhà cung cấp, công ty, ngày đặt, người phụ trách. **Không** đưa ghi chú của đơn, tệp đính kèm, bình
luận.

| Mức | Chỉ xem | Thủ kho làm được |
|---|---|---|
| Dòng hàng | Mã, tên, quy cách, thương hiệu, đơn vị, SL đặt, SL đã nhận, còn lại, tiến độ, nhãn *Chưa đặt hàng* | **Ghi lần nhận** |
| Lần giao | Lần số; nhãn *Kế hoạch* hoặc *Ngoài kế hoạch*; kho; đơn vị vận chuyển; SL giao; ngày hẹn; SL đã nhận; **số lần nhận**; ngày nhận gần nhất; ba số đối chiếu và phần chờ (8.8) | Sửa **Kết quả kiểm** (Đạt, Thiếu, Lỗi, kèm ghi chú) |
| Lần nhận (mở dưới lần giao) | Số phiếu, ngày, số lượng, **kho nhận** (kho lỗi có nhãn *Lỗi*), nguồn (*Kho* hay *Từ ĐMH*), người lập | **Hủy** phiếu do kho lập (bắt buộc lý do) |

**Ghi lần nhận** (hộp thoại):

| Ô | Mặc định | Ghi chú |
|---|---|---|
| Lần giao | Lần giao kế hoạch còn thiếu đầu tiên ở kho mình | Hoặc *Lần nhận ngoài kế hoạch* |
| Kho nhận | Kho hiệu lực của lần giao (kho thường) | Nút gợi ý **kho lỗi cùng kho tổng**; chọn được mọi kho mình |
| Số lượng | Còn thiếu của lần giao; lần giao gửi theo Kiện, Chuyến thì phần còn lại của dòng | Theo đơn vị của dòng đơn (8.5); lớn hơn 0 |
| Hệ số | Hệ số lần trước của mã với đơn vị này, cùng nhà cung cấp trên đơn | Chỉ hiện và **bắt buộc** khi đơn vị dòng đơn khác đơn vị tồn mà máy không tự đổi được (8.5): *1 thùng = ? cái* |
| Ngày nhận | Hôm nay | Không ở tương lai |
| Kết quả kiểm | Trống | Ghi vào lần giao |

Bấm **Xác nhận**: kho đã bật sổ thì máy lập và xác nhận một phiếu nhập (7.1); chưa bật thì cộng thẳng vào lần giao (7.4). Tổng nhận
vượt SL đặt, dòng chưa đặt hàng: chỉ cảnh báo.

Ví dụ: lần giao 100 hẹn ngày 10. Ngày 10 về 60, nhận kho thường. Ngày 14 về 40, trong đó 5 lỗi: ghi 35 kho thường và 5 kho lỗi. Lần
giao hiện *3 lần nhận, đã nhận 100*.

**Sửa sai:** hủy lần nhận (phiếu hủy, ĐMH trừ lại) rồi ghi lại. Phiếu do màn thủ kho lập được **miễn** luật *người hủy khác người
lập*: thủ kho tự hủy được lần nhận mình ghi.

**Thử ghi lại sổ kho:** hiện khi đơn còn phần chờ, hoặc còn phiếu nháp do màn này lập mà chưa xác nhận được.

**Xóa lần nhận ngoài kế hoạch:** chỉ khi số nhận bằng 0 và không còn phiếu hiệu lực nào trỏ tới.

### 5.3. Thay đổi trên tab lần giao của ĐMH (màn thu mua)

- Mỗi lần giao hiện thêm: nhãn nguồn, số lần nhận, ba số đối chiếu và phần chờ kèm lý do, danh sách phiếu kho (bấm mở nếu có quyền).
- Lần giao đã có hàng vào sổ mà đổi kho: cảnh báo *Hàng đã vào sổ kho, đổi kho ở đây không chuyển hàng; kho lập phiếu chuyển*.
- Form giữ **số gốc lúc tải** của ba ô nhận hàng (7.3). Xóa lần nhận ngoài kế hoạch: gửi id trong `delete_delivery_ids` (7.2).

### 5.4. Ô chọn *Theo ĐMH* trên màn phiếu kho

Phiếu *Nhập mua* hoặc *Trả nhà cung cấp* có ô chọn *Theo ĐMH*: tìm ĐMH theo số đơn, mã hàng, nhà cung cấp, **chỉ đơn cùng công ty
với phiếu và trong phạm vi `stock_doc` của người gọi**; chọn lần giao, hoặc **Lần nhận mới** (máy tạo ngay một lần giao nguồn 2, số
nhận 0, kho của phiếu). Đây là đường để kho lập phiếu sớm. Ô chọn không hiện giá. Phiếu nháp **không** mang giá ĐMH; giá điền lúc
xác nhận (8.3).

## 6. API và quyền

### 6.1. Quyền

**Không thêm khóa quyền mới.**

| Hành động | Nghĩa |
|---|---|
| `goods_receipt.read` | Xem danh sách và chi tiết ĐMH **đã cắt giá**, theo 4.2 |
| `goods_receipt.write` | Ghi lần nhận (máy lập và xác nhận phiếu thay thủ kho), hủy lần nhận, sửa kết quả kiểm, thêm và xóa lần nhận ngoài kế hoạch, *Thử ghi lại sổ kho*; theo 4.3 |
| `stock_doc.approve` | **Bỏ qua** một phần chờ (chủ dự án duyệt), trong phạm vi `stock_doc` của người gọi theo công ty của đơn |
| `stock_doc.create` | Ô chọn *Theo ĐMH* và *Lần nhận mới*, trong phạm vi `stock_doc` của người gọi |
| `role.read`, `role.write` | Xem, gán, gỡ thủ kho ở màn chi tiết kho |

- Vai trò mẫu `warehouse_receiver` chỉ thêm trong `seed.py` cho máy lập trình: `goods_receipt` (`read`, `write`) phạm vi `own`;
  `warehouse`, `product`, `unit`, `company` chỉ `read`. Trên prod cấu hình tay.
- **Không** cấp `purchase_order`, `stock_doc`, `stock_value` cho thủ kho. Màn thủ kho gọi thẳng hàm sổ kho với người làm là thủ kho.
- `pur_dept_admin` có `goods_receipt` phạm vi `company` nên ở màn này thấy rộng hơn màn ĐMH (đã cắt giá). **Trước khi lên prod, tra
  quyền `goods_receipt` của mọi vai trò trên database prod.**

### 6.2. Đường API

Màn thủ kho ở `backend/app/modules/goods_receipt/` (`receiving_controller.py`, `receiving_service.py`, `receiving_serializer.py`).
Đồng bộ ở `backend/app/modules/stock/po_receipt_sync.py` và `receipt_delta.py` (mới). Hàm *kho mình* (`get_keeper_warehouse_ids`) ở
`catalog/warehouse_rules.py`.

| Đường | Quyền | Làm gì |
|---|---|---|
| `GET /api/goods-receipt/purchase-orders` | `goods_receipt.read` | Danh sách 5.1; lọc `warehouse_code` (mã kho vật lý thì gồm mọi ngăn bên dưới), `company_id`, `brand_id`, `receipt_state` (thêm `not_full`, `stock_gap`), `promised_from` / `promised_to`, `q`; phân trang, xếp tại máy chủ (gồm `next_promised_date`) |
| `GET /api/goods-receipt/purchase-orders/{po_id}` | `goods_receipt.read` | Chi tiết 5.2. Không thấy theo 4.2 thì 404 |
| `GET /api/goods-receipt/filter-options` | `goods_receipt.read` | Kho của tôi (kho được gán, gồm kho con, kho lỗi) và giá trị ô lọc kho (`warehouses`: mỗi kho vật lý một dòng `is_site`, có `warehouse_type` để chia nhóm, ngăn có trên đơn ở `subs`), công ty, thương hiệu lấy từ chính các đơn thấy được; không đòi `warehouse.read`, `company.read`, `product.read` (thêm khi lập trình) |
| `POST /api/goods-receipt/purchase-orders/{po_id}/receipts` | `goods_receipt.write` | Ghi một lần nhận: `delivery_id` (trống là lần nhận mới), `po_item_id`, `warehouse_code`, `qty`, `receipt_date`, `qc_result` |
| `POST /api/goods-receipt/receipts/{doc_id}/cancel` | `goods_receipt.write` | Hủy lần nhận: phiếu mã 1 hoặc 2 (8.1), kho mình; bắt buộc lý do |
| `PATCH /api/goods-receipt/deliveries/{delivery_id}` | `goods_receipt.write` | Sửa kiểm lúc giao (trước 25/12 gọi là kết quả kiểm). Kho chưa bật sổ: sửa cả số nhận, ngày nhận (kèm `base`, 7.3) |
| `DELETE /api/goods-receipt/deliveries/{delivery_id}` | `goods_receipt.write` | Xóa lần nhận ngoài kế hoạch còn trống |
| `POST /api/goods-receipt/purchase-orders/{po_id}/stock-sync` | `goods_receipt.write` | Thử ghi lại: xác nhận phiếu nháp còn sót của màn này, chạy `sync_po` |
| `POST /api/goods-receipt/receipt-deltas/{id}/skip` | `stock_doc.approve` | Bỏ qua một phần chờ, bắt buộc lý do; lọc phạm vi |
| `GET /api/stock/po-lines` | `stock_doc.create` | Ô chọn *Theo ĐMH*, không giá; lọc phạm vi và công ty của phiếu |
| `POST /api/stock/po-lines/{po_item_id}/deliveries` | `stock_doc.create` | Tạo *Lần nhận mới* (nguồn 2); lọc phạm vi |
| `GET`, `POST`, `DELETE /api/stock/sites/{id}/keepers[/{keeper_id}]` | `role.read`, `role.write` | Xem, gán, gỡ thủ kho theo kho vật lý (gồm mọi kho con); danh sách gồm cả dòng gán cũ còn ở kho con. Màn v2 dùng đường này từ 14/12/2026 (bao-CR-810 cụm b); đường cũ `/api/warehouses/{id}/keepers` vẫn còn ở máy chủ |

### 6.3. Cắt giá

- `receiving_serializer.py` dựng dữ liệu bằng **danh sách trắng**, không gọi serializer của ĐMH. Bị loại: mọi ô tiền, thuế, tỷ giá,
  chi phí thu mua, hóa đơn, điều khoản thanh toán, ghi chú tự do, tệp đính kèm, bình luận. Lần nhận chỉ trả số phiếu, id, số lượng,
  kho, ngày, người lập.
- **Giá ĐMH điền lúc xác nhận**, không lưu vào phiếu nháp: phiếu mã 1, 2, 3 để trống `unit_cost` khi lập; hàm xác nhận điền
  `price × tỷ giá` của dòng ĐMH trước khi tính giá. Người sửa phiếu nháp không gõ được giá cho dòng trỏ lần giao.
- `hides_cost` che giá phiếu có `po_sync_mode` khác 0 với người thiếu `stock_value.read`. `copy_doc`: từ chối phiếu mã 2, 3; phiếu
  mã 1 chép **không kèm giá**.
- Lỗi lạ khi đồng bộ chỉ ghi câu chung *Lỗi hệ thống khi ghi sổ kho, báo quản trị*; chi tiết ghi log.

Các sửa ở `stock/` làm sau khi phần kiểm kê gộp.

## 7. Ghi số nhận, thêm lần nhận, hai người cùng sửa

### 7.1. Ghi một lần nhận, kho đã bật sổ

Tách phần đuôi của `update_po` thành `after_receipt_saved(db, po, user_id)`: `apply_auto_progress`, `_sync_pr`,
`sync_po_price_ledger`, `sync_po_history_safe`. Chạy **sau commit** mỗi khi `received_qty` đổi.

**Luật khóa chung** cho mọi chỗ đọc số nhận rồi ghi: gọi `db.commit()` (hoặc `db.rollback()`) **ngay trước** khi khóa, để mở giao
dịch mới; rồi khóa đơn bằng `with_for_update().populate_existing()` (đọc lần giao cũng `with_for_update()`), như `confirm_stock_doc`
(`stock/controller.py` dòng 258). Không làm vậy thì MySQL đọc lại ảnh chụp cũ của giao dịch và tính sai phần chênh.

**Ngoại lệ:** `po_import` và `_revert_po` chạy **một giao dịch cho cả lô** (chạy thử thì lùi cả lô), nên **không** commit hay
rollback giữa chừng. Ở đó chỉ khóa đơn bằng `with_for_update().populate_existing()` rồi chụp số nhận, **trước** `upsert_delivery`
(hoặc trước khi xóa, dựng lại lần giao) của từng đơn.

`receiving_service.record_receipt`, mỗi bước một giao dịch:

1. Mở giao dịch mới, khóa đơn, kiểm theo 4.3. Lần nhận ngoài kế hoạch thì tạo `PODelivery` (`created_source = 2`, `received_qty = 0`,
   `ship_qty = 0`, kho thường của kho nhận đã chọn). Ghi `qc_result` nếu có. Commit.
2. `create_doc` (lần ghi đầu) lập phiếu nháp *Nhập mua*, `po_sync_mode = 2`, một dòng trỏ lần giao, kho nhận đã chọn, tình trạng
   *thường*, đơn vị giao dịch = đơn vị dòng ĐMH (8.5), **không** giá. Commit.
3. `post_stock_doc(acknowledged=True, enforce_maker_checker=False, may_backdate=True)`; trong cùng giao dịch ĐMH cộng số (8.3).
   Commit. Hỏng thì phiếu nháp nằm lại, màn báo lý do; *Thử ghi lại* xác nhận tiếp, hoặc thủ kho bỏ phiếu nháp.
4. `after_receipt_saved`, rồi `sync_po` (8.7).
5. Nhật ký `record(..., "receive", "Ghi lần nhận 60 mã VT001 lần giao 2, kho GC Bình Dương, phiếu PN00101")`.

Hủy lần nhận: `cancel_stock_doc(...)` (ĐMH trừ lại trong cùng giao dịch), commit, `after_receipt_saved`, `sync_po`.

`update_po` của thu mua thêm: mở giao dịch mới và khóa đơn trước khi đọc; luật 7.2, 7.3; bắt phần chênh (8.2) trước commit; sau
commit `after_receipt_saved`, `sync_po`.

### 7.2. Lưu ĐMH không xóa ngầm lần nhận của kho

Cột mới `tab_po_delivery.created_source` SMALLINT (bộ mã `DeliverySource`): 1 thu mua lập (mặc định mọi lần giao cũ); 2 **kho thêm**
(màn thủ kho hoặc *Lần nhận mới* ở màn phiếu kho). Sửa ba chỗ:

1. `_save_deliveries` (`delivery_service.py` dòng 56 đến 59), theo luật dưới.
2. `_save_items` (`item_service.py` dòng 197, 209 đến 213): bỏ `delete_delivery_ids` khỏi `model_dump` của dòng, chuyển cho
   `_save_deliveries`.
3. `block_edit_approved_order` (`edit_service.py` dòng 369 đến 373): bỏ qua khóa `delete_delivery_ids`.
4. `_delete_dropped_items` (`item_service.py` dòng 167 đến 175): dòng hàng bị bỏ khỏi dữ liệu gửi lên thì xóa luôn mọi lần giao của
   dòng, kể cả nguồn 2. Lối này cũng theo luật chặn dưới (lần giao còn phiếu kho thì không xóa dòng được) và cũng sinh phần chênh
   âm (8.2: chụp số trước, lần giao mất sau).

Luật:

- Lần giao nguồn 1 không có trong dữ liệu gửi lên: xóa như hiện nay.
- Lần giao nguồn 2 không có trong dữ liệu gửi lên: **giữ**, trừ khi id nằm trong `delete_delivery_ids` của dòng.
- Lần giao còn phiếu kho mã 1 hoặc 2 đã xác nhận, chưa hủy trỏ tới: **không xóa được** (luật toàn vẹn), kể cả xóa ngầm: báo *Lần
  giao 2 đã có phiếu nhập kho PN00101, hủy phiếu trước*.

| Đường | Cư xử |
|---|---|
| Màn ĐMH v2 | Form mở từ trước khi kho thêm lần nhận: lưu không mất lần nhận đó |
| Màn ĐMH v1 (đóng băng) | Không xóa được lần nhận nguồn 2; lưu không làm mất chúng |
| Trợ lý AI (`po_receipt_tool`) | Dựng danh sách từ mọi lần giao đang có, nên không xóa gì |
| Nhập liệu (`upsert_delivery`) | Không xóa lần giao nào; lần giao mới mang nguồn 1 |
| Hoàn tác lô (`_revert_po`) | Xóa rồi dựng lại từ bản chụp, giữ `created_source`. Lần giao có phiếu kho thì bị chặn như trên, báo lỗi cho cả lô |

### 7.3. Người không chạm ô thì giữ số đang lưu

Ba ô `received_qty`, `received_date`, `qc_result`. Người gửi kèm số gốc lúc tải màn (`base`).

- Ô gửi lên **bằng** số gốc: không chạm, giữ số đang lưu.
- Ô khác số gốc, số đang lưu **vẫn bằng** số gốc: ghi số gửi lên.
- `received_qty` khác số gốc mà số đang lưu **đã khác** số gốc (kho vừa ghi lần nhận): **không chặn**. Máy cộng phần người sửa
  (số gửi lên − số gốc) vào số đang lưu, rồi cảnh báo *Số nhận vừa được kho đổi thành 150; đã cộng phần bạn sửa (+10) thành 160,
  kiểm lại*. Hai ô kia thì người lưu sau thắng.

Không gửi `base` (v1, trợ lý AI, nhập liệu) thì ghi như cũ. `_save_deliveries` **bóc `base` ra** trước vòng `setattr` và trước
`PODelivery(**data)`.

### 7.4. Kho chưa bật sổ

Không có phiếu. *Ghi lần nhận* cộng thẳng: `received_qty += qty`, `received_date` = ngày nhận nếu mới hơn, `qc_result`; một giao dịch
có khóa đơn (luật khóa 7.1); rồi `recompute_effects`, commit, `after_receipt_saved`. Không bắt phần chênh. Cột *số lần nhận* để trống.
Sửa sai: sửa số ở lần giao (PATCH kèm `base`).

## 8. Đồng bộ hai chiều với sổ kho sản xuất

### 8.1. Dấu trên phiếu và bảng phần chênh

Cột mới `tab_stock_doc.po_sync_mode` SMALLINT (bộ mã `PoSyncMode`):

| Mã | Nghĩa | Xác nhận, hủy thì |
|---|---|---|
| 0 | Phiếu không theo ĐMH | Không đụng ĐMH |
| 1 | Kho lập ở màn phiếu kho, dòng trỏ lần giao | Cộng, trừ ĐMH ngay (8.3) |
| 2 | Màn thủ kho lập | Cộng, trừ ĐMH ngay (8.3) |
| 3 | Tự sinh từ phần chênh của ĐMH (`is_auto = true`) | **Không** đụng ĐMH |

Phiếu *Nhập mua*, *Trả nhà cung cấp* có `source_type = 1` lập ở màn phiếu kho thì máy đặt mã 1. Phiếu hủy chép mã của phiếu gốc (thêm
`po_sync_mode` vào `_COPY_DOC_FIELDS`).

Bảng mới `tab_po_receipt_delta`: phần chênh **chờ** ghi sang bên kia.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| `id` + AuditMixin | | |
| `direction` | SMALLINT (`ReceiptDeltaDirection`) | 1 ĐMH → kho (mọi phần chênh của ĐMH); 2 kho → ĐMH (chỉ phần **không ghi ngay được**, 8.3) |
| `po_id` | BIGINT, khóa ngoài | |
| `po_item_id`, `delivery_id` | BIGINT, **không** khóa ngoài | Giữ được cả khi dòng, lần giao bị xóa |
| `delivery_no`, `product_code`, `warehouse_code` | | Kho: chiều 1 là kho hiệu lực lúc bắt; chiều 2 là kho của phiếu |
| `receipt_date` | DATE | Ngày nhận lúc bắt; trống hoặc hỏng thì ngày lưu |
| `qty_delta` | DECIMAL(18,3) | Theo đơn vị dòng ĐMH; dương hoặc âm, khác 0 |
| `cause` | SMALLINT (`ReceiptDeltaCause`) | 1 lưu ĐMH, 2 nhập liệu, 3 hoàn tác lô, 4 phần còn lại khi hủy phiếu tự sinh, 5 phiếu kho chưa ghi được vào ĐMH, 6 trước bật sổ (8.8) |
| `state` | SMALLINT (`ReceiptDeltaState`) | 1 chờ, 2 xong, 3 bỏ qua |
| `stock_doc_id` | BIGINT, khóa ngoài `ON DELETE SET NULL`, trống | Phiếu liên quan (phiếu đang xử lý, hoặc phiếu kho gây ra dòng chiều 2). Xóa phiếu nháp thì ô tự về trống |
| `error` | VARCHAR(500) | Lý do đang chờ |
| `note` | VARCHAR(255) | Lý do bỏ qua |

Chỉ mục (`po_id`, `state`), (`delivery_id`, `state`).

### 8.2. Bắt phần chênh của ĐMH

`receipt_delta.snapshot(po)` chụp `received_qty` mọi lần giao **ngay sau khi mở giao dịch mới và khóa đơn** (luật khóa 7.1, kể cả
ngoại lệ nhập liệu, hoàn tác lô; đọc lần giao bằng `with_for_update().populate_existing()`). `receipt_delta.capture(db, po, before, actor_id, cause)` chạy **trước commit**:

- Lần giao còn: chênh = mới − cũ. Lần giao mới: chênh = số mới. Lần giao bị xóa: chênh = − số cũ.
- Chỉ thêm khi chênh khác 0; đơn thuộc `STATUS_AFTER_APPROVE` hoặc `cancelled`, chưa xóa mềm; kho hiệu lực đang bật sổ, không phải
  kho tổng.
- **Không bao giờ ném lỗi**: ngày hỏng thì lấy ngày lưu; thiếu thông tin thì vẫn ghi dòng, để bước sau báo lỗi.

Chỉ **số lượng** sinh phần chênh. Đổi kho, mã, ngày của lần giao đã có hàng vào sổ thì không tự chuyển hàng; kho mới chỉ dùng cho
phần chênh về sau.

Nơi gọi, cùng giao dịch lưu: `update_po`; `po_import` (mỗi đơn; chạy thử `apply=False` lùi cả giao dịch nên không để lại gì);
`_revert_po`. **Không** gọi ở: chiều kho → ĐMH (chống vòng lặp); `create_po`; `price_adjust_service`, `reprice_service`; đường ghi
của kho chưa bật sổ.

### 8.3. Kho → ĐMH

Một móc `po_receipt_sync.apply_doc_to_po(db, doc)` gọi ở cuối `posting_service._post_once`, sau khi ghi sổ, **trong cùng giao dịch**,
với phiếu mã 1, 2 (cả phiếu hủy của chúng, vì `_cancel_once` cũng xác nhận phiếu hủy qua `_post_once`). Thứ tự khóa: hàm xác nhận đã
khóa dòng tồn; móc khóa đơn sau. Không chỗ nào khóa đơn rồi mới khóa dòng tồn, nên không kẹt nhau. Móc **đọc lại** đơn và lần giao
bằng `with_for_update().populate_existing()`, vì `rules._check_deliveries` đã nạp lần giao vào phiên từ trước khi khóa. Lỗi khóa của
MySQL (`OperationalError` mã 1213 kẹt khóa, 1205 chờ khóa quá lâu) đổi thành `_Retry` để vòng thử lại sẵn có của hàm xác nhận chạy
lại cả lần xác nhận.

Với mỗi dòng phiếu có `source_line_id`:

1. Tính số theo đơn vị ĐMH (8.5). Dấu: Nhập mua cộng, Trả nhà cung cấp trừ; phiếu hủy thì ngược lại.
2. Ghi được ngay thì: `received_qty` cộng số đó; với Nhập mua chưa hủy: `received_date` = ngày phiếu nếu trống hoặc mới hơn, lần
   giao chưa có kho thì lấy kho thường của kho phiếu. **Không** đổi `warehouse_code` khi phiếu nhập vào kho lỗi. `recompute_effects`.
   **Không** gọi `capture`.
3. Không ghi ngay được thì **không chặn phiếu**: thêm một dòng chiều 2, trạng thái *chờ*, kèm lý do:

| Ca | Lý do ghi ở dòng chờ | Tự chạy lại khi |
|---|---|---|
| Đơn chưa duyệt, chờ duyệt, bị từ chối | *Đơn chưa duyệt: máy tự ghi ở lần đồng bộ sau khi đơn được duyệt (hoặc bấm Thử ghi lại sổ kho)* | Duyệt đơn (`approve_po` gọi `sync_po` sau commit) |
| Đơn vị không đổi được sang đơn vị ĐMH (8.5) | *Đơn vị phiếu kho (Cái) khác đơn vị trên đơn (Thùng) nên máy không tự cộng vào số nhận của đơn ... Bấm Thử ghi lại sổ kho không giải quyết được* | Không. Thu mua sửa số nhận trên đơn cho đúng, rồi người có quyền duyệt phiếu kho bấm *Bỏ qua* kèm lý do |
| Lần giao không còn, đơn đã xóa mềm | *Lần giao đã bị xóa nên phần chờ này không ghi được nữa: ...* (đơn bị xóa: *Đơn đã bị xóa nên ...*) | Không; người có quyền duyệt phiếu kho bấm *Bỏ qua* kèm lý do |
| Số nhận sau khi trừ sẽ âm | *Phiếu kho trừ 40 nhưng số nhận trên đơn chỉ còn 30: Thu mua kiểm lại số nhận của lần giao; đúng thì ...* | Thu mua sửa số sai rồi *Thử ghi lại sổ kho*; số trên đơn đã đúng thì người có quyền duyệt phiếu kho bấm *Bỏ qua* kèm lý do |

**Đơn đã hủy:** móc ghi thẳng như thường, không để chờ. Sổ đi theo hàng thật: hàng đã về thì số nhận vẫn phải đúng.

Sau commit, nơi gọi (controller phiếu kho, màn thủ kho) chạy `after_receipt_saved` và `sync_po` cho các đơn mà phiếu trỏ tới, **cho
cả mã 1 và mã 2**, khi xác nhận và khi hủy.

**Phiếu nhập vào kho lỗi:** ĐMH cộng đủ (ĐMH chỉ đếm số đã nhận từ nhà cung cấp); hiệu ứng cũ của `recompute_effects` theo kho trên
lần giao như hiện nay; sổ kho giữ đúng chỗ thật là kho lỗi.

**Giá:** trước khi tính giá, hàm xác nhận điền `unit_cost` cho dòng phiếu mã 1, 2, 3 trỏ lần giao bằng `price × tỷ giá` chưa VAT
của dòng ĐMH (6.3).

**Luật 12, 24, 26 đổi** (`rules._check_deliveries`, sau khi phần kiểm kê gộp):

| Kiểm | Mức |
|---|---|
| Lần giao không thuộc đơn `source_id` của phiếu | Chặn |
| Công ty của đơn khác công ty phiếu (đơn `company_id = 0` thì so với công ty của kho lần giao) | Chặn |
| Đơn chưa duyệt, bị từ chối, đã hủy; dòng chưa *Đã đặt hàng*; tổng nhận của dòng vượt SL đặt; đơn vị không đổi được | Cảnh báo |
| Nhập mua vượt `received_qty` (luật 12 cũ) | **Bỏ** cho phiếu mã 1, 2: chính phiếu làm số nhận tăng |
| Trả nhà cung cấp vượt số nhận hiện có của lần giao (luật 24) | Cảnh báo (so với `received_qty`); tồn âm vẫn chặn riêng ở hàm xác nhận |
| Kho phiếu khác kho lần giao (luật 26) | Cảnh báo, **trừ khi** cùng một kho tổng |

Phiếu mã 3 không qua luật 12, và được **miễn luật 2 phần *loại nhập xuất ngưng dùng*** khi `doc.is_auto` (sửa `rules.py` dòng 104,
105). Chọn miễn thay vì bật `DC_DOI_CHIEU`, để loại này vẫn ẩn khỏi ô chọn của người dùng.

**Xem trước** (`preview_stock_doc`) điền giá ĐMH **trong bộ nhớ** như lúc xác nhận, để phiếu nháp theo đơn không bị cảnh báo luật 13
*nhập chưa có giá*.

### 8.4. ĐMH → kho

`po_receipt_sync.apply_po_deltas(db, po_id, actor_id)`. Các dòng chờ chiều 1 gom **nhóm theo lần giao và kho**; N = tổng các dòng chưa
gắn phiếu. Mỗi nhóm lặp tối đa **10 vòng**, mỗi vòng **một giao dịch** (mở giao dịch mới trước):

| Thấy gì | Làm gì (một giao dịch) |
|---|---|
| Có dòng chờ gắn một phiếu nháp | Xác nhận phiếu đó; xong thì cùng giao dịch chuyển các dòng gắn phiếu sang *xong* |
| N = 0 (như +10 rồi −10) | Chuyển cả nhóm sang *xong*, không lập phiếu |
| N > 0 | `create_doc` (lần ghi đầu) phiếu nháp *Nhập mua* mã 3, số N (8.6); khóa các dòng của nhóm, kiểm lại chưa gắn phiếu (có người gắn trước thì lùi giao dịch); gắn `stock_doc_id` |
| N < 0, giảm D = −N, còn phiếu *Nhập mua* mã 3 của lần giao ở kho đó | Hủy phiếu **mới nhất** (số q, `allow_auto=True`); cùng giao dịch chuyển nhóm sang *xong* và thêm dòng chờ cho phần còn lại: **+(q − D)** nếu q lớn hơn D (lý do 4, ngày của phiếu bị hủy), **−(D − q)** nếu q nhỏ hơn D |
| N < 0, không còn phiếu mã 3 để hủy (hàng vào bằng phiếu kho lập, hoặc trước khi bật sổ) | `create_doc` phiếu nháp **điều chỉnh giảm** mã 3, loại `DC_DOI_CHIEU`, số −D, kho của nhóm; gắn nhóm; vòng sau xác nhận. Chỉ báo lỗi khi tồn âm |
| Không còn dòng chờ | Dừng |

Dòng chờ chiều 2 (8.3) chạy trong cùng `sync_po`: mỗi dòng một giao dịch, khóa đơn, kiểm lại ca gây chờ; hết lý do thì ghi số nhận
như 8.3 bước 2, chuyển *xong*.

Lỗi ở bước nào: lùi giao dịch, mở giao dịch mới ghi `error` lên các dòng của nhóm, commit, dừng nhóm đó. Dòng vẫn *chờ*. Hết 10 vòng:
lỗi *Chưa ghi xong vào sổ kho, bấm Thử ghi lại sổ kho*.

Lập nháp và xác nhận tách hai vòng vì `post_stock_doc` tự lùi rồi thử lại. Phiếu đang xử lý là chỗ giành nhau: bên thua gặp lỗi 400,
404 hoặc 409 thì coi là *đổi trạng thái*, tính lại ở vòng sau, không ghi lỗi.

**Bỏ qua** (`stock_doc.approve`, lọc phạm vi): chuyển một dòng chờ sang *bỏ qua*, bắt buộc lý do, ghi nhật ký. Dòng đang gắn phiếu
nháp mã 3 thì máy **tự xóa phiếu nháp đó** bằng `doc_service.delete_doc(..., allow_auto=True)` (cờ mới, chỉ dùng cho đường này).

### 8.5. Đơn vị tính

*Viết lại ngày 23/12/2026 theo đợt 1 của [kế hoạch quy đổi đơn vị](../plans/261223-quy-doi-don-vi-tinh/plan.md).*

**Đơn vị ĐMH của số nhận LUÔN là đơn vị của dòng đơn** (`item.unit`, hàm `po_receipt_sync.po_unit_of`). Đơn vị vận chuyển của lần giao
(`delivery.ship_unit`: Kiện, Chuyến) chỉ để tính cước và đối chiếu với xe. Số trên sổ theo đơn vị tồn của mã. So tên không phân biệt
hoa thường.

Ví dụ: đơn đặt 300 Cái, lần giao ghi 3 Kiện. Hộp ghi lần nhận hỏi *Số lượng (Cái)*, điền sẵn 300, nhắc *Lần giao ghi 3 Kiện*. Nhận 300
thì đơn đủ. Thu mua gõ đã nhận 300 thì kho cũng cộng 300 Cái.

**Đổi từ đơn vị dòng đơn sang đơn vị tồn**, theo thứ tự:

1. Trùng đơn vị, hoặc mã chưa có đơn vị tồn mà máy điền được (xem dưới): dùng thẳng.
2. Hai đơn vị cùng nhóm đo lường (Kg với Gram, Lít với ML): máy tự đổi theo hệ số chung ở danh mục Đơn vị (`auto_factor`), không hỏi.
   Hộp chỉ ghi *Sổ kho ghi 5.000 Gram*.
3. Còn lại (dòng đơn đặt theo Thùng, mã tồn theo Chai): hộp hỏi **hệ số** (*1 thùng = 24 chai*), bắt buộc, chọn sẵn hệ số lần trước của
   mã với đơn vị đó, **cùng nhà cung cấp** (dòng phiếu nhập mua đã xác nhận gần nhất). Hệ số của nhà cung cấp khác chỉ là gợi ý, không chọn sẵn.

Dòng phiếu ở ca 2, 3: `entry_unit_id` = đơn vị dòng đơn, `entry_qty` = số gõ, `entry_factor` = hệ số, `qty = entry_qty × entry_factor`.
Giá: `amount` = `entry_qty` × giá ĐMH quy VND (khớp công nợ), `unit_cost` = giá đó chia hệ số.

- **Mã chưa có đơn vị tồn** (luật từ 25/12/2026, Việc B): máy chỉ điền khi màn *Mã chưa có đơn vị* cũng chọn sẵn đúng một đơn vị cho mã, tức
  mọi lần mua ghi cùng một đơn vị có trong danh mục và không có cảnh báo. Ví dụ 5 lần đều mua theo *Cái* thì máy điền *Cái*, ghi nhật ký
  *Máy điền đơn vị từ ĐMH PO00045*, không cần `product.write`. Không bao giờ ghi đè đơn vị đã có.
  - Máy **không** điền khi: đơn vị thuộc nhóm đóng gói (Thùng, Bao, Kiện, Pallet, Lốc và cả Chai, Hộp, Gói, Lon, Túi, Bịch, Cuộn, Xô, Can); mã
    từng mua theo nhiều đơn vị khác nhau; hoặc mã có cặp mã NCC khai quy cách. Câu báo nêu mã, lý do và chỗ bấm: *Kho › Mã chưa có đơn vị*.
  - Thủ kho bấm **Ghi lần nhận** ở ca đó: máy từ chối, không lưu gì; chọn đơn vị xong ghi lại. Thu mua gõ số nhận trên ĐMH: số trên đơn vẫn
    lưu, phần sổ kho chờ; ghi đơn vị ở màn *Mã chưa có đơn vị* xong thì máy tự ghi phần chờ vào sổ
    (f41d10c21), nút **Thử ghi lại sổ kho** để dự phòng. Không ghi lại lần nhận (số nhận sẽ bị cộng hai lần).
  - Bảng ví dụ đủ ca và lý do đổi: plan [gợi ý đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/plan.md) mục 2.3.
- **Số còn chờ của một lần giao** (`purchase_order.base_service.open_delivery_qtys`, trả ra ở `remaining_qty`): lần giao cùng đơn vị dòng
  thì SL gửi trừ SL nhận. Lần giao gửi theo Kiện, Chuyến thì là phần còn lại của cả dòng, khi lần đó chưa nhận gì hoặc là lần cuối
  thuộc loại này. Trạng thái *Giao thiếu*, hẹn giao gần nhất, lọc trễ hẹn và số điền sẵn đều lấy số này.
- **Đổi đơn vị vận chuyển** của lần giao đã nhận: cho phép, vì số nhận và phiếu kho không tính theo nó.
- **Màn hình cũ còn mở** gửi hệ số khi không cần: máy chủ trả 400, nhắc tải lại trang, không ghi gì. Hệ số gửi lên đúng bằng hệ số
  chung thì vẫn nhận.
- **Kho → ĐMH:** đơn vị giao dịch của dòng phiếu trùng đơn vị dòng đơn thì lấy `entry_qty`; đơn vị tồn trùng thì lấy `qty`; đổi được
  bằng hệ số chung thì `qty` chia hệ số (phiếu ghi 500.000 Gram, đơn nhận 500 Kg); không thì dòng chờ chiều 2 (8.3). Dòng phiếu hủy
  đọc đơn vị giao dịch ở dòng gốc qua `ref_line_id`.
- **ĐMH → kho:** đổi theo ba bước trên, bước 3 dùng hệ số lần trước của chính nhà cung cấp đó vì không có ai để hỏi. Chưa có thì dòng chờ báo
  *Số nhận trên đơn đã lưu nhưng chưa biết 1 Thùng bằng bao nhiêu Cái của mã VT001 với nhà cung cấp này, nên chưa sang sổ kho ...*. Cách làm: người có
  quyền ghi Nhận hàng ở lần giao đó bấm *Chọn quy cách* trên dòng chờ, chọn 1 Thùng = 24 Cái rồi bấm *Ghi vào sổ kho*. Hàng vào sổ đúng một lần, số đã nhận trên đơn giữ
  nguyên (10 Thùng thì sổ cộng 240 Cái), hệ số được nhớ cho nhà cung cấp đó. Không ghi thêm lần nhận, vì số nhận bị cộng hai lần; *Sửa số nhận* không dùng
  được vì phần chờ chưa có phiếu kho nào. Đường dự phòng: Thu mua đưa số nhận về như cũ, rồi thủ kho ghi lần nhận kèm quy cách.
- **Thu mua giảm số nhận:** phiếu giảm trừ theo tỷ lệ thật của chính lần giao (tổng số đã vào kho chia tổng số đã nhận), không lấy hệ số
  gần nhất của mã; giảm về 0 thì trừ đúng số đã vào. Phiếu tự sinh bị hủy rồi nhập lại phần còn giữ hệ số của phiếu vừa hủy.
- **ĐMH đang về** đổi sang đơn vị tồn theo ba bước trên, bước 3 lấy hệ số của lần nhận đã xác nhận gần nhất cùng nhà cung cấp. Chưa có thì ghi riêng *và
  10 Thùng chưa quy đổi*, không cộng, không trừ vào *Cần đặt thêm*.

Dò phiếu cũ đã ghi theo Kiện, Chuyến và mã bị điền nhầm đơn vị tồn: `backend/scripts/list_receipts_in_ship_unit.py` (chỉ đọc).

### 8.6. Phiếu tự sinh và các ca biên

Phiếu mã 3: một dòng, một lần giao. `is_auto = true`, `source_type = 1`, `source_id` = id đơn, `source_code` = số ĐMH, `partner_id` =
nhà cung cấp, chủ hàng là của mình, tình trạng *thường*, giá điền lúc xác nhận. Ghi chú: *Tự sinh từ ĐMH PO00045 lần giao 2 (thu mua
sửa 100 thành 110)*.

| Thông tin | Lấy từ |
|---|---|
| Công ty | `PurchaseOrder.company_id`; bằng 0 thì `Warehouse.company_id`; vẫn trống thì lỗi *Đơn chưa có công ty và kho không gắn công ty: Thu mua chọn công ty cho đơn, rồi bấm Thử ghi lại sổ kho* |
| Kho | Kho của nhóm |
| Mã | `Product` theo `POItem.product_code`; không có thì lỗi |
| Thương hiệu | Thương hiệu của dòng tồn ban đầu của mã ở kho đó; không có hoặc nhiều thì `Product.brand_id`; trống thì `DEGO` |
| Ngày phiếu | `receipt_date`. Tháng đã chốt sổ thì lấy **hôm nay**, ghi chú ngày thật |

Ca biên:

| # | Ca | Cư xử |
|---|---|---|
| 1 | Hai người cùng lưu một đơn | Mở giao dịch mới và khóa đơn; phần chênh tính trên số đã khóa |
| 2 | Thu mua sửa số nhận trên form cũ trong lúc kho vừa ghi | 7.3: cộng phần người sửa vào số đang lưu, cảnh báo |
| 3 | Thu mua giảm số nhận mà không còn phiếu mã 3 để hủy | Máy lập phiếu điều chỉnh giảm mã 3 (8.4). Tồn âm thì lỗi, dòng chờ |
| 4 | Hủy phiếu mã 3 bị chặn vì tồn âm | Lỗi, dòng chờ; kho xử lý rồi *Thử ghi lại* hoặc *Bỏ qua* |
| 5 | Lần giao bị xóa | Phần chênh âm như ca thường. Lần giao còn phiếu kho mã 1, 2 thì không cho xóa (7.2) |
| 6 | Kho bật sổ sau khi lần giao đã nhận | Số cũ không vào sổ (đã nằm trong tồn ban đầu, tệp 04); chỉ phần chênh về sau |
| 7 | Kho tắt sổ, hoặc thành kho tổng, khi còn dòng chờ | Dòng chờ nói rõ cách gỡ. Không tìm thấy kho: Thu mua sửa kho của lần giao, hoặc người có quyền duyệt phiếu kho bấm *Bỏ qua* kèm lý do. Kho tổng: Thu mua đổi kho của lần giao sang một kho vật lý hoặc một ngăn rồi *Thử ghi lại sổ kho*. Kho vật lý chưa có ngăn Dùng được: người quản lý kho thêm ngăn ở Danh mục kho rồi *Thử ghi lại sổ kho*. Kho đã tắt sổ: người quản lý kho bật lại sổ rồi *Thử ghi lại sổ kho*, hoặc người có quyền duyệt phiếu kho bấm *Bỏ qua* kèm lý do |
| 8 | Đơn hoặc dòng bị hủy sau khi nhận | Sổ giữ nguyên |
| 9 | Phiếu kho lập khi đơn chưa duyệt hoặc dòng chưa đặt hàng | Xác nhận được; đơn chưa duyệt thì phần ĐMH chờ tới lúc duyệt |
| 10 | Kho xác nhận +60 và thu mua lưu +10 cùng lúc | Khóa xếp hàng hai việc; 7.3 cộng phần thu mua sửa; ĐMH 70, sổ 70 |
| 11 | Phiếu nhập vào kho lỗi | ĐMH cộng đủ; không cảnh báo khác kho nếu cùng kho tổng |

### 8.7. Nơi chạy `sync_po`

`po_receipt_sync.sync_po(db, po_id, actor_id)` chạy dòng chờ chiều 2 rồi `apply_po_deltas`. Bắt mọi ngoại lệ, tự `db.rollback()`, ghi
lỗi; không ném ra nơi gọi. Tự commit từng bước, nên **chỉ gọi ở hàm ngoài cùng, sau commit cuối**.

| Nơi | Ghi chú |
|---|---|
| `update_po` sau commit (màn ĐMH, trợ lý AI) | |
| `approve_po` sau commit | Chạy dòng chờ *Đơn chưa duyệt* |
| Màn thủ kho sau mỗi lần ghi, hủy | |
| `confirm_stock_doc`, `cancel_stock_doc` của controller phiếu kho, sau commit, phiếu mã 1 hoặc 2 | Cho mọi đơn mà dòng phiếu trỏ tới |
| `po_import.run` sau commit cuối, **chỉ khi `apply=True`**; `revert_batch` sau commit cuối | Gom id đơn; không gọi trong vòng từng đơn, không gọi trong `_revert_po` |
| Nút *Thử ghi lại sổ kho* | |

Bài dò mã canh hai luật, theo khuôn duoc-CR-784: (1) mọi hàm ghi `received_qty` hoặc gọi `_save_deliveries`, `upsert_delivery` phải
gọi `capture`; (2) mọi hàm gọi `capture` phải để hàm ngoài cùng gọi `sync_po` sau commit. Danh sách miễn kèm lý do: `apply_doc_to_po`
(chống vòng lặp), `create_po` (đơn nháp), đường ghi của kho chưa bật sổ, `po_import.run` phần trong vòng, `_revert_po`.

### 8.8. Lệch hai bên và đối chiếu

Hai bên có thể lệch vì: số nhận từ trước khi bật sổ; dòng chờ bị bỏ qua hoặc còn lỗi; đổi kho sau khi vào sổ.

**Mốc lúc bật sổ.** Nút *Bật sổ* ([tệp 04](04-gop-ton-thu-mua-vao-so-kho.md) mục 4), trong cùng giao dịch, thêm cho mỗi lần giao của
kho đó đang có `received_qty` khác 0 một dòng `tab_po_receipt_delta` chiều 1, trạng thái *bỏ qua*, lý do 6 *Trước bật sổ*, số = số nhận
lúc đó. Không thêm cột mới.

Màn chi tiết thủ kho và tab lần giao hiện ba số mỗi lần giao: **ĐMH đã nhận**; **Sổ kho** (Nhập mua trừ Trả nhà cung cấp đã xác nhận
trỏ lần giao, cộng điều chỉnh mã 3, mọi kho, đổi về đơn vị ĐMH); **Chờ ghi** (tổng phần chờ hai chiều); kèm dòng nhỏ **Trước bật sổ** (tổng dòng lý do 6) và **Đã bỏ qua** (dòng bỏ qua khác).
Nhãn *Lệch* chỉ hiện khi ĐMH đã nhận khác Sổ kho + Chờ ghi + Trước bật sổ + Đã bỏ qua. Rê chuột lên nhãn thấy câu máy ghép (`mismatch_hint`): lệch bao nhiêu, vì sao, làm gì. Đơn ghi kho
vật lý đã nhận trước 2a2c4b744 còn *Lệch* thì bấm *Ghi vào sổ kho* để ghi bù vào ngăn Dùng được.

Đợt sau: KB12 (`report_service.build_po_gap`) liệt kê lần giao *Lệch* theo ba số trên.

### 8.9. Ví dụ số

Một lần giao, đơn vị ĐMH trùng đơn vị tồn, kho thường A và kho lỗi A' cùng kho tổng.

| Việc | ĐMH | Máy làm | Tồn A | Tồn A' |
|---|---|---|---|---|
| Thủ kho ghi lần nhận 60 vào A | 60 | PN00101 (mã 2) xác nhận, cùng giao dịch ĐMH +60 | 60 | 0 |
| Thủ kho ghi 35 vào A và 5 vào A' | 100 | PN00102, PN00103; ĐMH +35, +5 | 95 | 5 |
| Thu mua lưu lại, không đổi số | 100 | Không làm gì | 95 | 5 |
| Thu mua sửa 110 | 110 | Phần chênh +10 thành PN00104 (mã 3) vào A | 105 | 5 |
| Thu mua sửa 104 | 104 | Phần chênh −6: hủy PN00104 (−10), thêm +4, lập PN00105 (4) | 99 | 5 |
| Kho trả nhà cung cấp 5 từ A', trỏ lần giao | 99 | Phiếu trả (mã 1); ĐMH −5 | 99 | 0 |
| Thủ kho tự hủy PN00102 (ghi nhầm) | 64 | Phiếu hủy; ĐMH −35 | 64 | 0 |
| Thu mua sửa 54 | 54 | Phần chênh −10: hủy PN00105 (−4), còn −6; không còn phiếu mã 3: lập điều chỉnh giảm 6 (mã 3) ở A | 54 | 0 |

ĐMH 54, sổ 54, không còn phần chờ.

## 9. Dữ liệu cũ

Sổ kho sản xuất **chưa lên prod**, nên không cần script bù.

Chỉ **phần chênh** đi vào sổ, nên số nhận đã có trên ĐMH lúc bật sổ không tự vào sổ; số đó nằm trong tồn ban đầu, lập từ tồn theo thu
mua lúc bấm *Bật sổ* ([tệp 04](04-gop-ton-thu-mua-vao-so-kho.md) mục 4). Sau khi bật sổ, mỗi lần nhận là một lần cộng; thủ kho tự quyết
số và kho nhận.

Rủi ro đếm trùng còn lại: số đếm đã gồm hàng về **trước lúc đếm** mà thủ kho ghi lần nhận **sau lúc đếm**. Ví dụ: đếm ngày 01/12 được
500 hộp, gồm 100 hộp về ngày 30/11 mà tới 02/12 mới ghi lần nhận: tồn thành 600. Cách tránh: ghi hết lần nhận rồi mới đếm.

Lần giao cũ nhận `created_source = 1` theo mặc định của migration. Thu mua sửa số nhận của lần giao cũ: tăng thì lập phiếu tự sinh;
giảm thì phiếu điều chỉnh giảm tự sinh (8.4).

Rủi ro đếm trùng thứ hai (ghi khi lập trình, bao-CR-810): lô nhập liệu ĐMH từ Excel **tạo đơn mới** thì số nhận trước lô coi là 0, nên
toàn bộ số nhận lịch sử trên tệp của lần giao ở kho đã bật sổ thành phiếu nhập mã 3. Nếu số đó đã nằm trong tồn ban đầu thì tồn bị
đếm hai lần. Ví dụ: tồn ban đầu kho HL có 300 hộp, gồm 100 hộp của đơn Misa X; sau đó lần đầu nạp đơn X từ Excel với số nhận 100 thì
máy lập thêm phiếu nhập 100, tồn thành 400. Cách tránh: nạp đủ ĐMH cũ **trước** khi bật sổ cho kho; đã lỡ thì hủy phiếu mã 3 vừa
sinh (hoặc *Bỏ qua* dòng chờ nếu chưa ghi) và ghi lý do.

## 10. Thay đổi dữ liệu

Migration ở `backend/migrations/versions/`, chỉ thêm. Nối sau đầu hiện tại `stock813` (kiểm lại bằng `alembic heads`). Phần đụng bảng
sổ kho làm sau khi phần kiểm kê gộp. Mọi cột mới có `server_default`. Bảng mới khai vào `core/all_models.py`.

| Thay đổi | Kiểu | Vì sao |
|---|---|---|
| Bảng `tab_warehouse_keeper` | Mục 4.1 | Thủ kho thấy theo kho được giao |
| `tab_warehouse.is_defect` | BOOLEAN, mặc định 0 | Kho lỗi của mỗi nơi |
| `tab_po_delivery.created_source` | SMALLINT, mặc định 1 (`DeliverySource`) | Lưu ĐMH không xóa ngầm lần nhận của kho (7.2) |
| `tab_stock_doc.po_sync_mode` | SMALLINT, mặc định 0 (`PoSyncMode`) | Phiếu nào cộng sang ĐMH, phiếu nào sinh từ ĐMH (8.1) |
| Bảng `tab_po_receipt_delta` | Mục 8.1 | Phần chênh chờ, hai chiều |

Bộ mã mới khai ở `status_catalog` / `code_sets`, sinh bản TypeScript bằng `gen_status_ts.py`: `DeliverySource`, `PoSyncMode`,
`ReceiptDeltaDirection`, `ReceiptDeltaCause`, `ReceiptDeltaState`.

Bỏ so với các bản trước: `stock_condition`, `stock_sync_error` trên lần giao, `stock_ledger_since` trên kho, trạng thái đồng bộ trên
dòng phiếu kho.

`DeliveryIn` thêm khối `base`; `POItemIn` thêm `delete_delivery_ids`; máy chủ bỏ qua `created_source` nếu người dùng gửi lên.

## 11. Bài kiểm

Đặt ở `test/backend/test_<chủ đề không dấu>_<mã CR>.py`; chạy trong container api, chỉ tệp vừa sửa, kèm `--timeout=120`.

| Chủ đề tệp | Kiểm gì |
|---|---|
| `test_nhan_hang_khong_lo_gia_<CR>` | JSON mọi đường của màn thủ kho không có khóa cấm (đệ quy); thủ kho gọi `GET /api/purchase-orders/{id}` bị 403; phiếu nháp mã 1, 2, 3 không mang giá, giá có sau khi xác nhận; không gõ được giá cho dòng trỏ lần giao; `copy_doc` từ chối mã 2, 3, chép mã 1 không giá; người thiếu `stock_value.read` không thấy giá; lỗi lạ chỉ hiện câu chung |
| `test_nhan_hang_theo_kho_<CR>` | Thấy theo kho được gán, kho tổng gồm kho con, kho lỗi cùng kho tổng chọn được; dòng gán có công ty, trống công ty, đơn `company_id = 0`; dòng giao hai kho; không gán thì trống; phạm vi `company` thấy cả đơn; ngoài kho mình 404 |
| `test_nhan_hang_ghi_lan_nhan_<CR>` | Ghi lần nhận lập phiếu mã 2, xác nhận và ĐMH cộng **trong cùng giao dịch** (lỗi giả ở bước cộng thì sổ cũng lùi); vào kho lỗi thì ĐMH cộng đủ, kho lần giao giữ nguyên; thủ kho tự hủy được phiếu mình lập dù luật người hủy khác người lập đang bật; xác nhận hỏng thì nháp nằm lại; kho chưa bật sổ cộng thẳng; đơn vị ĐMH khác đơn vị tồn thì bắt buộc hệ số, gợi ý hệ số lần trước, `qty`, `unit_cost`, `amount` đúng công thức 8.5; mã chưa có đơn vị tồn thì máy điền từ đơn vị ĐMH |
| `test_nhan_hang_lan_giao_<CR>` | Lần nhận ngoài kế hoạch và *Lần nhận mới* đều nguồn 2; lưu cả đơn không mất lần giao nguồn 2; `delete_delivery_ids` xóa được, không lọt vào `POItem`, không bị `block_edit_approved_order` báo nhầm; lần giao còn phiếu kho không xóa được; `base` đúng ba ca 7.3; bỏ dòng hàng (`_delete_dropped_items`) có lần giao còn phiếu kho bị chặn; sửa trên form cũ thì cộng phần người sửa và cảnh báo |
| `test_dong_bo_kho_sang_dmh_<CR>` | Phiếu mã 1, 2: Nhập mua cộng, Trả nhà cung cấp trừ, hủy ngược lại; phiếu trỏ lần giao của đơn khác, công ty khác bị chặn; đơn chưa duyệt, đơn vị không đổi được, số sẽ âm: phiếu vẫn xác nhận, có dòng chờ chiều 2; duyệt đơn thì dòng chờ tự ghi; luật 26 không cảnh báo khi cùng kho tổng; phiếu mã 3 không đụng ĐMH; ô chọn *Theo ĐMH* lọc phạm vi; móc đọc lại lần giao đã nạp trước (`populate_existing`); lỗi khóa 1213, 1205 được thử lại; đơn đã hủy ghi thẳng; trả nhà cung cấp vượt số nhận chỉ cảnh báo; xem trước không cảnh báo luật 13 |
| `test_dong_bo_dmh_sang_kho_<CR>` | Từng dòng ví dụ 8.9; chụp số sau khi mở giao dịch mới thấy số người khác vừa commit; lưu không đổi số thì không có dòng chờ; kho chưa bật sổ, đơn nháp không bắt; ngày hỏng không ném lỗi; nhập liệu chạy thử không để lại gì; nhóm theo lần giao và kho; +10 rồi −10 triệt tiêu; chênh âm hủy phiếu mới nhất, thêm phần còn lại; không còn phiếu mã 3 thì lập điều chỉnh giảm; tồn âm giữ dòng chờ; *Bỏ qua* xóa phiếu nháp mã 3 gắn kèm, lọc phạm vi; 400, 404, 409 lúc giành phiếu không ghi lỗi; hết 10 vòng ghi lỗi; phiếu điều chỉnh giảm mã 3 dùng `DC_DOI_CHIEU` ngưng dùng vẫn xác nhận được, phiếu tay chọn loại đó vẫn bị chặn; nhập liệu và hoàn tác lô không commit giữa chừng, chạy thử để lại không gì; xóa phiếu nháp thì `stock_doc_id` về trống; dòng *Trước bật sổ* không làm hiện nhãn *Lệch* |
| `test_noi_goi_dong_bo_so_kho_<CR>` | Dò mã hai luật 8.7 với danh sách miễn; nhập thật và hoàn tác lô đồng bộ sau commit cuối, đơn trước trong lô không bị lùi |
| `test_gan_thu_kho_<CR>` | Gán, gỡ cần `role.write`; trùng bị chặn; xóa kho có thủ kho được gán thì xóa được, dòng gán đi theo |
| Giao diện v2 (vitest) | Danh sách không có cột tiền; hộp ghi lần nhận gợi ý kho lỗi; hủy lần nhận; form ĐMH gửi `base`, `delete_delivery_ids`; tab lần giao hiện nguồn, số lần nhận, ba số đối chiếu; ô chọn *Theo ĐMH*; bài đồng bộ tuyến và quyền của `them-man-v2` |

Bài chụp kết quả tiền ĐMH `test_chup_ket_qua_tien_dmh_cr719.py` phải vẫn xanh.

## 12. Rủi ro và việc để sau

| Rủi ro | Cách giảm |
|---|---|
| Hai bên lệch | Ba số đối chiếu và nhãn *Lệch* (8.8); KB12 về sau |
| Đếm trùng giữa tồn ban đầu và lần nhận ghi sau lúc đếm | Mục 9; hướng dẫn nạp tồn ban đầu |
| Giao dịch xác nhận phiếu dài hơn vì kèm `recompute_effects` | Một đơn mỗi dòng phiếu; phiếu theo đơn thường ít dòng. Đo trên dev trước khi lên |
| Điều chỉnh giảm tự sinh che mất chỗ sai thật của kho | Phiếu ghi rõ *thu mua sửa 64 thành 54*; nhật ký; KB12 về sau |
| Phần lớn mã chưa có đơn vị tính | Điền trước khi bật sổ (tệp 04 mục 3); lỗi hiện ở dòng chờ, không chặn |
| Lộ giá qua phiếu kho | Giá điền lúc xác nhận; `hides_cost` theo `po_sync_mode`; chặn, bỏ giá khi sao chép; không cấp `stock_doc`, `purchase_order` cho thủ kho |
| Thủ kho quên được gán kho | Câu báo trên màn trống: *Bạn chưa được giao kho nào, nhờ quản trị gán ở màn chi tiết kho* |
| Chặn xóa lần giao có phiếu kho làm thu mua vướng khi lưu cả đơn | Câu báo nêu số phiếu |
| `pur_dept_admin` thấy rộng hơn ở màn này | Mục 6.1; tra quyền trên prod trước khi lên |
| Đụng việc của agent đang sửa `stock/` | Tệp đồng bộ là tệp mới; sửa `rules.py`, `posting_service.py`, `doc_service.py` và bảng sổ kho sau khi phần kiểm kê gộp |

**Để sau, ngoài đợt này:** quy đổi đơn vị giữa ĐMH và sổ; việc chạy ngầm định kỳ quét dòng chờ; KB12 theo ba số đối chiếu; công cụ trợ
lý AI gửi `base`; thủ kho đính kèm ảnh phiếu giao có chữ ký.

## 13. Điểm đã chốt và điểm tự quyết

### 13.1. Chủ dự án đã chốt

Chốt ngày 12/12/2026.

| # | Điểm | Ghi ở |
|---|---|---|
| 1 | Thủ kho thấy theo **kho được giao** (bảng gán nhiều với nhiều); có lọc công ty, thương hiệu; người quyền rộng thấy theo phạm vi `goods_receipt` | Mục 4 |
| 2 | Thủ kho **được thêm lần nhận** ngoài kế hoạch, không xóa lần giao do thu mua lập | Mục 5.2, 7.2 |
| 3 | Mỗi nơi gia công có **kho thường và kho lỗi**; *loại hàng* là **chọn kho nhận**, gợi ý kho lỗi cùng kho tổng | Mục 3, 5.2, 8.3 |
| 4 | Trả hàng nhà cung cấp: kho lập phiếu trả trỏ lần giao; số nhận trên ĐMH tự trừ | Mục 8.3 |
| 5 | **Không cắt theo ngày**, không mốc ngày bật sổ: mỗi lần nhận là một lần cộng | Mục 9 |
| 6 | Màn thủ kho chỉ **hỗ trợ** ghi và thống kê. Đồng bộ **hai chiều theo phần chênh**; phiếu kho lập trỏ đơn cộng sang ĐMH; phiếu lập sớm vẫn nhập được | Mục 3, 8 |
| 7 | Phiếu do màn thủ kho lập **xác nhận ngay**, không qua người thứ hai | Mục 3, 7.1 |
| 8 | **Bỏ qua** phần chờ cần `stock_doc.approve` | Mục 6.1, 8.4 |
| 9 | Linh hoạt: đơn chưa duyệt, đơn vị không đổi được vẫn cho xác nhận phiếu, phần ĐMH chờ; thu mua giảm số thì máy tự điều chỉnh giảm, chỉ lỗi khi tồn âm; thủ kho tự hủy được lần nhận mình ghi; sửa trên form cũ thì cộng phần người sửa; mã chưa có đơn vị tồn thì máy điền | Mục 5.2, 8.3, 8.4 |
| 10 | Gộp tồn theo thu mua vào sổ kho, một màn Tồn kho | [Tệp 04](04-gop-ton-thu-mua-vao-so-kho.md) |

### 13.2. Điểm thiết kế tự quyết

Đổi được; cột cuối ghi cần sửa gì.

| # | Điểm | Chọn | Nếu đổi thì sửa gì |
|---|---|---|---|
| a | Đổi kho, đổi mã của lần giao đã vào sổ | Không tự chuyển hàng; cảnh báo | Thêm phần chênh hai kho (−cũ, +mới) ở 8.2 |
| b | Xóa lần giao còn phiếu kho mã 1, 2 | Chặn | Cho xóa; phiếu hủy về sau sinh dòng chờ chiều 2 *lần giao đã bị xóa* |
| c | Thu mua sửa số nhận trên form cũ | Cộng phần người sửa vào số đang lưu, cảnh báo | Chặn, bắt tải lại |
| d | Phiếu trỏ lần giao của đơn khác, công ty khác | Chặn | Hạ thành cảnh báo ở luật 12 |
| e | Chênh âm: hủy phiếu mã 3 trước, hết mới điều chỉnh giảm | Giữ đúng giá vốn từng phiếu | Luôn điều chỉnh giảm, không hủy phiếu |

### 13.3. Điểm tự quyết khi lập trình phần máy chủ (bao-CR-810, 12/12/2026)

| # | Điểm | Chọn |
|---|---|---|
| f | Dòng ĐMH có đơn vị trống | Coi như khác đơn vị tồn: phần chênh để chờ, không tự đoán hệ số |
| g | Lần giao có kho hiệu lực không phải ngăn bật sổ | Kho chưa bật sổ, kho nhóm kiểu cũ, mã kho không có: `capture` bỏ qua. Từ 25/12/2026 (2a2c4b744): kho vật lý thì ghi vào ngăn Dùng được của nó; kho vật lý chưa có ngăn đó, hoặc Kho tổng, thì vẫn ghi phần chờ để báo cách gỡ |
| h | Phiếu kho cũ `po_sync_mode = 0` trỏ lần giao | Giữ nguyên luật 12, 24, 26 cũ; báo cáo KB12 vẫn theo cách tính cũ cho phiếu mã 0. Với phiếu mã 1: trả nhà cung cấp vượt số đã nhận của lần giao chỉ cảnh báo (luật 24); luật 7 tồn không âm vẫn chặn |
| i | ĐMH trả số đối chiếu với sổ kho | Thêm khóa riêng `stock_sync` (theo id lần giao) ở dữ liệu ra của ĐMH, không trộn vào từng lần giao; lần giao thêm `created_source`, `created_source_label` |
| j | Hoàn tác lô nhập liệu ĐMH khi lần giao đã có phiếu kho mã 1, 2 đã xác nhận | Chặn hoàn tác, nêu số phiếu (cùng tinh thần điểm b). `_revert_po` cũ vẫn gọi `delete_po` (chỉ cho đơn nháp / bị từ chối, có commit giữa chừng): không đổi trong đợt này |
| k | Ô chọn *Theo ĐMH* lấy đơn nào | Mọi đơn chưa xóa, trừ nháp / bị từ chối / đã hủy (gồm đơn đang chờ duyệt, theo ca biên đơn chưa duyệt vẫn cho xác nhận phiếu); dòng có thêm `product_id` |
| l | Nhận vào kho lỗi | Không đổi kho của lần giao; phiếu ghi kho lỗi, lần nhận hiện nhãn kho lỗi |
| m | Nhật ký thao tác của màn thủ kho | Thêm mã hành động `receive` (*Nhận hàng*) vào sổ hành động |
| n | Cổng phạm vi theo công ty cho ô chọn *Theo ĐMH*, *Bỏ qua* | Hàm mới `is_company_in_scope` ở `stock/scope_guard.py` |
| o | Quyền xem tồn | Không thêm `stock.read`, `stock_value.read`, quyền màn thủ kho vào vai trò chuẩn nào (`STD_ROLES`, `seed_prod`), không migration cấp quyền; vai trò mẫu `warehouse_receiver` chỉ ở seed local |
| p | Gợi ý tìm kho theo tên (`find_warehouse`, tệp 04) | Chưa làm |

| q | Lần giao / dòng hàng bị xóa (lưu ĐMH, *Hủy duyệt* rồi bỏ dòng, hoàn tác lô nhập liệu) mà đã có phiếu mã 3 | Phần chênh âm vẫn hủy phiếu mã 3 mới nhất qua lần giao của dòng phiếu; cần điều chỉnh giảm thì lấy mã ở dòng chờ, đơn vị ở dòng phiếu mã 3 cũ. Đơn chưa duyệt vẫn bắt phần chênh CẢ HAI CHIỀU của lần giao đã có lịch sử phiếu mã 3 (kể cả phiếu đã hủy): giảm 10 thành 4 rồi tăng lại 10 thì sổ kho cũng về 10; lần giao chưa từng có phiếu mã 3 thì không bắt. Phần dư dương còn lại sau khi hủy phiếu mã 3 (dòng *phần còn lại*) của lần giao đã xóa vẫn nhập lại được |
| r | Form ĐMH không gửi `base` (màn ĐMH bản cũ v1) | Lần giao ở kho đã bật sổ có số gửi lên khác số đang lưu: từ chối 409 "kho đã bật sổ, sửa số nhận ở ERP v2 hoặc màn Nhận hàng theo ĐMH" (thiếu số gốc thì không phân biệt được người sửa với form tải trước khi kho ghi); gửi đúng số đang lưu thì lưu được; kho chưa bật sổ giữ như cũ. Trợ lý AI gửi số gốc (số nhận lúc soạn nháp) nên không bị chặn. Mã kho bật sổ nạp một lần cho cả lần lưu đơn |
| z | Lưu ĐMH kẹt khóa | Trước commit chính: 409 thử lưu lại. Sau commit chính (đơn đã lưu, đang cập nhật YCMH / sổ kho): trả thành công kèm cảnh báo, dòng chờ còn nguyên để *Thử ghi lại* |
| aa | Ghi lần nhận, người ghi theo phạm vi | Kho nhận vẫn phải nằm trong danh sách kho chọn được (kho thường cùng công ty với đơn hoặc kho không ghi công ty, cộng kho mình được giao); gọi thẳng API với kho công ty khác bị chặn 400 |
| ab | PATCH lần giao kho chưa bật sổ | Trần số nhận (không âm, không vượt DECIMAL(18,3)) kiểm SAU khi ghép số gốc. Chặn sửa số chỉ khi lần giao có phiếu kho đã xác nhận còn hiệu lực (phiếu nháp, phiếu đã hủy không tính) |
| ac | Số gốc có khóa mà giá trị null hoặc chuỗi rỗng | Ô đó vẫn được bảo vệ (số gốc là ô trống): kho vừa ghi ngày nhận, kết quả kiểm vào ô đang trống thì form không đụng ô đó giữ số của kho. Khóa vắng hẳn trong `base` mới là không bảo vệ |
| s | Đổi đơn vị vận chuyển của lần giao đã có số nhận | Cho phép từ 23/12/2026: số nhận, phiếu kho luôn theo đơn vị dòng đơn (8.5) |
| t | Đổi kho của lần giao cùng lúc giảm số | Phần giảm ghi vào kho CŨ (nơi hàng đã vào sổ), phần tăng vào kho mới |
| u | Phiếu nháp cũ mã 0 sửa | Chỉ tính lại `po_sync_mode` khi chứng từ gốc hoặc loại nhập xuất thật sự đổi |
| v | *Thử ghi lại sổ kho* | Chỉ xác nhận phiếu nháp mã 2 ở kho của người bấm (người ghi theo phạm vi: mọi kho); phiếu tự sinh mã 3 của phần chờ ghi người bấm là người xác nhận, không giới hạn kho, vì nó chỉ phản ánh số thu mua đã lưu |
| w | Hủy lần nhận khi đơn hoàn thành, chưa duyệt, đang khóa vì YCMH trả về | Chặn 400, `can_cancel` false |
| x | Ô lọc của thủ kho (không có phạm vi rộng) | Kho, thương hiệu chỉ lấy từ dòng, lần giao thuộc kho mình |
| y | Nhập liệu ĐMH tìm đơn theo mã Misa | Tìm id không khóa (cột `misa_code` không có chỉ mục), khóa theo khóa chính và chỉ khi chạy thật; chưa thêm chỉ mục |

Bài kiểm mục 11 chưa phủ: nhập liệu chạy thử / hoàn tác chạy thật đầu cuối, lỗi khóa sau mười lần thử, hai người tranh khóa (409),
đọc lại bằng `populate_existing`, loại nhập xuất `DC_DOI_CHIEU` ngưng dùng.

## 14. Tệp sẽ đụng khi lập trình

| Tệp | Việc |
|---|---|
| `backend/app/modules/goods_receipt/receiving_controller.py`, `receiving_service.py`, `receiving_serializer.py` (mới) | Đường API màn thủ kho 6.2; ghi, hủy lần nhận 7.1, 7.4 |
| `backend/app/modules/stock/po_receipt_sync.py`, `receipt_delta.py` (mới) | `snapshot`, `capture`, `apply_doc_to_po`, `apply_po_deltas`, `sync_po` |
| `backend/app/modules/stock/model.py`, `rules.py`, `posting_service.py`, `doc_service.py`, `controller.py`, `references.py` | `po_sync_mode`; luật 12, 24, 26 mới, miễn luật 2 *ngưng dùng* cho phiếu `is_auto`; móc `apply_doc_to_po` (đọc lại có khóa, lỗi khóa thành `_Retry`) và điền giá ĐMH trong `_post_once`, điền giá trong bộ nhớ ở `preview_stock_doc`; `_cancel_once` chép `po_sync_mode`, miễn luật người hủy khác người lập cho mã 2; `delete_doc(allow_auto=True)`; `hides_cost`, `copy_doc`; gọi `sync_po` sau xác nhận, hủy phiếu mã 1, 2; ô chọn *Theo ĐMH* (sau khi phần kiểm kê gộp) |
| `backend/app/modules/catalog/model.py`, `controller.py`, `warehouse_rules.py`; `backend/app/core/all_models.py` | `tab_warehouse_keeper`, `is_defect`, đường gán thủ kho, `get_keeper_warehouse_ids`; xóa kho xóa dòng gán |
| `backend/app/modules/purchase_order/edit_service.py`, `item_service.py`, `delivery_service.py`, `controller.py`, `schema.py`, `model.py`, `serializer.py` | Mở giao dịch mới và khóa đơn trong `update_po`; `after_receipt_saved`; `capture` trước commit, `sync_po` sau commit; `approve_po` gọi `sync_po`; luật 7.2 (gồm `_delete_dropped_items`), 7.3; `created_source`; lần giao trả thêm nguồn, số lần nhận, phần chờ |
| `backend/app/modules/import_tool/po_import.py`, `service.py` | `capture` trong giao dịch; `sync_po` sau commit cuối, chỉ khi ghi thật |
| `backend/app/core/status_catalog.py` hoặc `stock_codes.py`, `code_sets.py` | Năm bộ mã mới |
| `backend/app/seed.py` | Vai trò mẫu `warehouse_receiver` |
| `backend/migrations/versions/` | Migration mục 10 |
| `frontend-v2/src/modules/inventory/` (trang, api, hook, tuyến, menu; nhóm Thủ kho và cờ kho lỗi; ô chọn *Theo ĐMH*), `src/shared/constants/app-routes.ts` | Mục 4.1, 5 |
| `frontend-v2/src/modules/procurement/components/purchase-order-deliveries-table.tsx`, `purchase-order-delivery-card.tsx`, `types/purchase-order-detail.ts` | Mục 5.3 |
| `doc/erp/kho/chuc-nang/01-yeu-cau-chuc-nang.md`, `doc/erp/kho/tai-lieu-ky-thuat/api.md`, `doc/erp/nhan-hang/README.md`, bài HDSD | Cập nhật khi lập trình xong |
