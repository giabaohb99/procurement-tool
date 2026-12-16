# NHẬP KHO TỰ XẾP VÀO KHO CON VÀ BÁO CÁO KHO CHO KẾ TOÁN

| | |
|---|---|
| Bản | 0.2 (sửa theo rà thiết kế 16/12, mục 7) |
| Ngày | 16/12/2026 |
| Người phụ trách | NSU209 (A1 Điều phối) |
| Trạng thái | Hiệu lực: chủ dự án duyệt bản phác 16/12/2026 |
| Trạng thái kế hoạch | đang làm |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án giao ngày 16/12/2026; plan gốc `../261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 3 điểm 3 (C1), 3.1, 3.3, 8 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Phần A: nhập kho tự xếp vào kho con](#2-phần-a-nhập-kho-tự-xếp-vào-kho-con)
3. [Phần B: báo cáo](#3-phần-b-báo-cáo)
4. [Ngoài phạm vi](#4-ngoài-phạm-vi)
5. [Tiêu chí xong](#5-tiêu-chí-xong)
6. [Chia việc](#6-chia-việc)
7. [Sửa sau rà thiết kế](#7-sửa-sau-rà-thiết-kế-16122026-bắt-buộc-khi-lập-trình)

## 1. Mục đích

Chủ dự án nói ngày 16/12/2026:

- Người nhập kho **chỉ chọn kho** (ví dụ *Dego Cần Thơ*). Máy tự đưa từng dòng vào kho con đúng loại hàng (Nguyên liệu, Bao bì, Bán
  thành phẩm, Thành phẩm). Người dùng không biết phân loại; kho con chỉ là chỗ **gom số cho dễ nhìn**.
- Màn phải **dễ nhất có thể**: không bắt người dùng chọn kho con.
- Hàng vào kho con **Hủy** thì phải có **phiếu hủy**; không nhập thẳng vào Hủy.
- Làm báo cáo: *Cần đặt thêm*, *Hủy với kế toán*, *mã Misa*.

Hiện trạng (khảo sát mã 16/12): mọi lối nhập bắt chọn thẳng kho con (luật 3 ở `rules.py:140`); phiếu nhập lập tay **vào được** kho con Hủy;
KB06 tính sai khi mức đặt ở kho vật lý (tồn chỉ nằm ở kho con nên luôn báo thiếu cả mức); KB03, KB14 chưa biết kho con Hủy và mã Misa.

## 2. Phần A: nhập kho tự xếp vào kho con

### 2.1. Người dùng thấy gì

**Phiếu nhập lập tay** (`/inventory/docs/new?type=1`):

| Chỗ | Trước | Sau |
|---|---|---|
| Ô *Kho* | Danh sách kho con (*Dego Cần Thơ › Bao bì*) | Chỉ **kho vật lý** (*Dego Cần Thơ*) |
| Bảng dòng | Mã, số lượng, giá... | Thêm cột chỉ xem **Vào kho con** (máy điền khi chọn mã), và ô **Tình trạng** (*Bình thường* mặc định, *Chờ kiểm*, *Lỗi*); không có *Hủy* |
| Trên bảng dòng | | Một dòng gom: *Nguyên liệu 3 dòng · Bao bì 5 dòng* để người dùng thấy máy sẽ xếp ra sao |
| Sau khi bấm *Xác nhận* | Một phiếu | Nếu các dòng vào nhiều kho con: máy tách thành nhiều phiếu, **một lần bấm, một giao dịch**; phiếu đang xem hiện băng *Lần nhập này gồm 3 phiếu: PN.., PN.., PN..* bấm mở được |

Ví dụ: nhập ở *Dego Cần Thơ* 3 mã nguyên liệu và 5 mã chai nắp. Máy ra 2 phiếu: phiếu gốc vào *Nguyên liệu* (3 dòng), một phiếu mới vào
*Bao bì* (5 dòng). Một mã đánh *Lỗi* thì thêm một phiếu vào kho con *Lỗi*. Số phiếu là PN + id nên có thể không liền nhau.

**Nhận hàng theo ĐMH** (hộp *Ghi lần nhận*): ô *Kho nhận* chỉ hiện kho vật lý; máy chọn kho con theo mã của dòng ĐMH; ô *Tình trạng*
như trên. Mỗi lần nhận một dòng ĐMH nên không phải tách phiếu.

Người cần chọn đúng một kho con (thủ kho rành việc) vẫn chọn được ở biểu mẫu cũ? **Không** ở bản này: giữ một cách cho dễ; muốn đổi kho con
sau khi nhập thì dùng phiếu chuyển nội bộ như hiện nay.

### 2.2. Luật xếp kho con (một hàm dùng chung)

`warehouse_tree.route_receipt_line(db, site_id, product, condition) -> Warehouse | None`:

1. Tình trạng *Lỗi* → kho con loại Lỗi đầu tiên của kho vật lý; *Chờ kiểm* → kho con loại Chờ kiểm đầu tiên. Không có thì chặn, câu báo
   *Kho Dego Cần Thơ chưa có kho con Lỗi*.
2. Tình trạng *Bình thường* → `default_receiving_sub(db, site_id, item_group_id, product)` đang có: phân loại hàng được khai cho kho con ở
   màn 4, rồi kho con Dùng được đang có tồn của mã, rồi kho con Dùng được đầu tiên.
3. Không bao giờ trả kho con Hủy. Dòng hàng của người khác (chủ hàng không phải mình) vào kho con Giữ hộ (luật 31).

Chủ dự án chốt 16/12: **trước mắt xếp theo phân loại sản phẩm**; sau này kho có **điều kiện tự tạo** (người dùng tự khai luật xếp). Vì vậy
mọi lối nhập chỉ gọi đúng một hàm `route_receipt_line`; khi có bảng điều kiện thì chỉ sửa hàm đó, không sửa màn hay luồng xác nhận.

Dữ liệu thật trên dev (16/12): 6.427 mã loại 0 nhóm bao bì (Nhãn, Thùng, Chai, Nắp...), 381 mã NL. Script xếp kho ba cấp đã khai
nhóm NL → *Nguyên liệu*, nhóm còn lại → *Bao bì*, nên hai loại chính chạy đúng ngay. Bán thành phẩm, Thành phẩm chưa có mã trong danh mục;
khi có thì khai phân loại cho kho con đó ở màn 4 (không phải sửa mã). Nhóm *ICARE* (304 mã) đang vào *Bao bì*: cần chủ dự án xem lại ở
màn 4 nếu đó là thành phẩm.

### 2.3. Tách phiếu khi xác nhận (C1 của plan gốc)

- Phiếu **nhập** (`RECEIPT`) ở trạng thái **nháp** lưu được với `warehouse_id` là **kho vật lý** (lúc lưu chỉ kiểm kho tồn tại, đã như
  vậy). **Luật 3 giữ nguyên**: tách xong mới gọi xác nhận, nên phiếu nào vào sổ cũng ở kho con (xem mục 7).
- Bấm *Xác nhận* phiếu nhập đặt ở kho vật lý: máy xếp từng dòng theo mục 2.2, gom theo kho con. Nhóm đầu ở lại phiếu gốc (đổi
  `warehouse_id` sang kho con đó); mỗi nhóm còn lại sinh một phiếu mới chép đầu phiếu gốc (công ty, ngày, loại nhập xuất, nguồn, ghi chú,
  đính kèm trỏ chung), dời dòng sang. Mọi phiếu xác nhận trong **một giao dịch**; một phiếu bị luật chặn thì không phiếu nào vào sổ và
  phiếu gốc giữ nguyên ở kho vật lý (nháp).
- Liên kết nhóm: cột mới `tab_stock_doc.group_doc_id` (BIGINT, trống = không thuộc nhóm; phiếu tách ra trỏ về phiếu gốc). Không dùng
  `source_type/source_id` vì phiếu nhập theo ĐMH đang dùng hai cột đó.
- **Hủy cả nhóm**: hủy phiếu gốc hoặc một phiếu con thì máy hủy mọi phiếu cùng nhóm trong một giao dịch (luật nhóm của plan gốc M8).
- **Duyệt**: chỉ phiếu gốc mở phiên; phiếu con dùng phiên của phiếu gốc (`approval_bridge.review_target` trả phiếu gốc, như phiếu nhận dùng
  phiên phiếu gửi).
- **In**: in phiếu gốc in cả nhóm thành một tờ, thêm cột *Kho con*; in phiếu con in riêng phiếu đó.
- Chuông, thẻ kho, danh sách phiếu: không đổi (mỗi phiếu con là phiếu thường).

### 2.4. Chặn nhập thẳng vào Hủy (luật 39)

Luật mới ở `rules.py`, mức **chặn**: phiếu nhập, và phiếu điều chỉnh tăng, có kho là kho con **Hủy** thì chặn: *Hàng vào kho Hủy phải đi
bằng phiếu hủy (Chuyển chờ hủy)*. Phiếu hủy (đảo phiếu) được miễn như mọi luật. Đường vào Hủy còn lại đúng một: phiếu chuyển dạng hủy
(`scrap-draft`, luật 32 đã có).

### 2.5. Thay đổi mã

| Chỗ | Việc |
|---|---|
| `warehouse_tree.py` | Hàm `route_receipt_line` |
| `model.py` + migration | Cột `group_doc_id` ở `tab_stock_doc` (chỉ mục) |
| `rules.py` | Luật 39 (luật 3 không đổi) |
| Mới `receipt_split_service.py` | `split_and_post(db, doc_id, actor)`; nhánh hủy cả nhóm |
| `controller.py` | Đường xác nhận phiếu nhập ở kho vật lý đi qua `split_and_post`; `POST /api/stock/receipt-route` trả kho con cho từng dòng (để màn điền cột *Vào kho con* trước khi lưu); khối `group` (các phiếu cùng nhóm) trong chi tiết phiếu |
| `approval_bridge.py` | `review_target` theo `group_doc_id` |
| `print_service.py` | In nhóm |
| `goods_receipt/receiving_service.py` | Ô kho nhận nhận kho vật lý; máy gọi `route_receipt_line`; `allowed_warehouses` trả kho vật lý |
| frontend `stock-doc-detail-page.tsx`, `stock-doc-form.ts`, `receipt-record-dialog.tsx` | Ô kho chỉ kho vật lý, cột *Vào kho con*, ô *Tình trạng*, dòng gom, băng nhóm phiếu |

## 3. Phần B: báo cáo

### 3.1. Cần đặt thêm (viết lại KB06)

Dựng trên `stock_matrix` (cùng số với màn Kho vật lý và Kho tổng), không đọc thẳng `StockBalance.warehouse_id == mức.warehouse_id` nữa.

| Cột | Cách tính |
|---|---|
| Kho | Kho vật lý hoặc *Kho tổng* (nơi đặt mức) |
| Mã, Tên hàng, ĐVT, Thương hiệu | |
| Mức tối thiểu | Mức chung hoặc theo thương hiệu (quy ước 14 đang có) |
| Dùng được | Tồn ở các kho con Dùng được của kho vật lý (kho tổng: mọi kho vật lý), không gồm Giữ hộ |
| Đang tới | Hàng đang vận chuyển về kho đó |
| Thiếu so với mức | mức − (dùng được + đang tới), nhỏ hơn 0 thì 0 |
| ĐMH đang về | Số còn phải nhận của ĐMH đang chạy về kho đó |
| **Cần đặt thêm** | thiếu so với mức − ĐMH đang về, nhỏ hơn 0 thì 0 |
| Lượng đặt tối thiểu, Đặt theo lượng tối thiểu | Cột phụ: làm tròn lên *Cần đặt thêm* theo lượng đặt tối thiểu của nhà cung cấp (luật cũ giữ làm gợi ý) |
| Nhà cung cấp phụ trách | |

Mặc định chỉ hiện dòng *Cần đặt thêm* lớn hơn 0. Ví dụ: mức 1.000, dùng được 300, đang tới 200, ĐMH đang về 400 → thiếu 500, cần đặt thêm 100.

### 3.2. Hủy với kế toán

- **KB03 Xuất nhập tồn**: mặc định lấy **mọi tình trạng** (đổi `condition_view` mặc định từ *thường* sang *tất cả*); thêm *Gộp theo* **Kho
  vật lý** và **Mã kho Misa**: khi gộp như vậy, phiếu chuyển giữa hai kho con cùng nhóm triệt tiêu (chuyển sang Hủy **không phải xuất**);
  chỉ phiếu xuất hủy mới là xuất. Chú thích dưới bảng viết lại theo luật này.
- **Báo cáo mới KB15 *Hàng lỗi và chờ tiêu hủy***: dòng tồn ở kho con Lỗi và Hủy. Cột: Kho vật lý, Kho con, Loại (*Lỗi* / *Chờ hủy*), Mã,
  Tên hàng, ĐVT, Thương hiệu, Số lượng, Giá trị (cột tiền), Vào kho con ngày, Số ngày nằm. Lọc: Kho, Loại, Nhóm hàng.
- **Báo cáo mới KB16 *Giá trị tồn theo kho*** (cần quyền xem tiền): mỗi kho vật lý một dòng: Dùng được, Chờ kiểm, Lỗi, Chờ hủy, **Tổng sổ
  sách (gồm Hủy)**, Giữ hộ (của người khác, chỉ số lượng mã, không cộng vào tổng). Dòng cuối *Kho tổng*. Số lấy từ `stock_matrix._total_accs`
  để khớp màn Kho tổng.

### 3.3. Mã Misa

- Hàm `warehouse_tree.effective_misa_code(sub)`: mã Misa của kho con; trống thì của kho vật lý (plan gốc mục 2, N9).
- **KB14 Bảng kê chứng từ cho kế toán**: thêm cột *Mã kho Misa* (kho đi, kho đến); mặc định **bỏ** phiếu chuyển giữa hai kho con cùng mã
  Misa (ô tích *Hiện cả chuyển cùng mã Misa* để xem lại). Xuất Excel theo đúng bảng đang lọc.
- KB03 gộp theo mã Misa dùng cùng hàm.

## 4. Ngoài phạm vi

Kiểm xong (tách Chờ kiểm), Kiểm kê, Chốt sổ tháng, bán nội bộ, cột trái bốn nhóm của màn danh sách báo cáo, đổi ô kho ở màn ĐMH / YCMH
sang kho vật lý (C4). Chủ dự án nói 16/12: chưa cần liền.

## 5. Tiêu chí xong

- Lập phiếu nhập ở *Dego Cần Thơ* với mã NL, mã bao bì và một dòng *Lỗi*: xác nhận ra đúng ba phiếu ở ba kho con, cùng nhóm; một dòng bị
  chặn (ví dụ thiếu đơn vị) thì không phiếu nào vào sổ.
- Hủy một phiếu trong nhóm thì cả nhóm hủy; tồn về như trước.
- Phiếu nhập lập tay vào kho con Hủy bị chặn (luật 39); phiếu chuyển chờ hủy vẫn chạy.
- Hộp nhận theo ĐMH chọn kho vật lý, hàng vào đúng kho con theo mã; ĐMH cộng đúng số.
- KB06 ra *Cần đặt thêm* đúng ví dụ mục 3.1 ở cả kho vật lý và kho tổng.
- KB03 gộp theo kho vật lý: chuyển sang Hủy cùng kho không hiện là xuất; tổng giá trị cuối kỳ gồm Hủy.
- KB14 bỏ phiếu chuyển giữa hai kho con cùng mã Misa; có cột mã Misa.
- KB15, KB16 số khớp màn Kho tổng.
- Bài kiểm backend theo từng phần; vitest màn phiếu và hộp nhận; typecheck, lint, ruff, cổng tài liệu sạch.
- Rà mã độc lập nhận; soát trên dev.

## 6. Chia việc

| Gói | Nội dung | Ai |
|---|---|---|
| A-be | Mục 2.2 đến 2.5 phía máy chủ, migration, bài kiểm | agent backend |
| A-fe | Màn phiếu nhập, hộp nhận ĐMH | agent giao diện (sau khi A-be có đường `receipt-route`) |
| B | Mục 3, bài kiểm | agent backend thứ hai (tệp khác A-be: `report_service.py`, `warehouse_tree.effective_misa_code`) |
| Rà | Rà thiết kế trước khi làm; rà mã sau khi xong | agent rà độc lập |

## 7. Sửa sau rà thiết kế (16/12/2026, bắt buộc khi lập trình)

**Phần A**

1. **Luật 3 không nới.** `split_and_post` tách trước rồi mới gọi xác nhận. Xem trước phiếu nháp ở kho vật lý: xếp dòng ảo theo mục 2.2
   rồi xem trước từng nhóm (tồn trước / tồn sau đúng kho con); màn gộp kết quả theo dòng.
2. **Giao dịch**: đầu lần tách khóa phiếu gốc (`with_for_update`), kiểm lại *còn nháp và còn ở kho vật lý* (hai người bấm cùng lúc không
   sinh hai bộ phiếu con). Xác nhận bằng `post_stock_doc(..., retry=False)`; gặp `ConcurrentWrite` thì lập lại **cả lần tách** (mẫu ở
   `controller.py` internal-move). Lỗi chặn hoặc cảnh báo chưa xác nhận: lùi hết, phiếu gốc về nguyên trạng.
3. **Nhóm ở lại phiếu gốc**: nhóm của dòng có `line_no` nhỏ nhất. Phiếu con chép `source_*`, `po_sync_mode`; **không** đặt `is_auto`.
4. **Nhận theo ĐMH**: `record_receipt` đổi kho vật lý sang kho con (theo `route_receipt_line`) **trước** mọi bước kiểm (`is_group`,
   `purchase_receipt_block`, `uses_stock_ledger`), vì kho vật lý mang cờ cũ `is_group=1`, `uses_stock_ledger=0` (nếu không: số nhận cộng
   thẳng vào lần giao mà không lập phiếu). `allowed_warehouses` trả kho vật lý có ít nhất một kho con nhận được. Cùng sửa *Lần nhận mới*
   (`po_lines_controller.py`) và ô kho màn phiếu (đang lọc `uses_stock_ledger && !is_group`). Giao diện hỏi hệ số đơn vị theo kho con máy
   trả về, không theo cờ của kho vật lý.
5. **Ô Tình trạng** của hộp nhận thay nút *Nhận vào kho lỗi*; ô *Kết quả kiểm* (`qc_result`) giữ nguyên.
6. **`route_receipt_line`** tự lọc: bước phân loại chỉ lấy kho con **Dùng được** (sửa luôn `default_receiving_sub` bậc 1, vì màn 4 khai
   được phân loại cho cả Lỗi, Hủy); chủ hàng khác → Giữ hộ. Nhận chuyển tới và `route_via_transit` dùng chung hàm.
7. **Hủy cả nhóm** đặt trong `posting_service._cancel_once` (theo mẫu hủy kèm phiếu điều chỉnh giá), để mọi lối hủy (màn phiếu,
   `receiving_service.cancel_receipt`) đều hủy cả nhóm; controller xác nhận và hủy truyền id cả nhóm cho `after_doc_saved`.
8. **Duyệt chung một phiên**: sửa `review_target` (phiếu con → phiếu gốc), `_ineligible` (phiếu con: *dùng phiên phiếu gốc*),
   `entity_context` (tổng tiền và kho con tính trên cả nhóm), câu của `close_review`, `review_block`.
9. **Đính kèm**: phiếu con đọc đính kèm của phiếu gốc (không chép).
10. **Luật 39** chỉ chặn: phiếu nhập, hoặc phiếu điều chỉnh có dòng `qty > 0`, vào kho con Hủy. Miễn: phiếu hủy, phiếu `is_auto` (điều chỉnh
    giá ĐMH), loại nhập xuất tồn ban đầu (`REASON_OPENING`), dòng kiểm kê (`book_qty` có giá trị).

**Phần B**

11. **KB06**: dựng trên `stock_matrix` (`build_site_matrix` / `_total_row` đã có `short_qty`, `reorder_qty`); mở rộng `_levels_many` trả
    thêm `moq`, `supplier_id`; giữ lọc mức theo *kho mình* (bài kiểm `test_pham_vi_cua_minh_theo_kho_cr810.py`). Sửa `opening_import.apply_levels`
    nhận mức ở kho vật lý (đang bỏ kho `is_group`).
12. **KB15, KB16** dựng từ `stock_matrix.sub_rows(viewer, params, site_id=)` gộp theo kho vật lý và loại kho con (không dùng `_total_accs`).
    *Số ngày nằm* tính từ lần nhập gần nhất (`last_in_date`).
13. **KB03**: đổi mặc định sang mọi tình trạng; khi gộp theo kho vật lý hoặc mã Misa thì không tách tình trạng, và tự trừ chuyển đến với
    chuyển đi trong cùng nhóm (sổ không lưu kho bên kia). Sửa bài kiểm `test_kho_bao_cao.py` theo mặc định mới, ghi lý do.
14. **Mã Misa**: hàm đặt ở tệp riêng của báo cáo (không sửa chung `warehouse_tree.py` với gói A). Hai mã **trống không coi là trùng**. Dữ
    liệu hiện chỉ kho con Dùng được có mã Misa; script điền mã Misa cho kho vật lý từ mã chung của các kho con Dùng được (chỉ khi mọi kho
    con đó cùng một mã), chạy thử trước, ghi khi được duyệt.
