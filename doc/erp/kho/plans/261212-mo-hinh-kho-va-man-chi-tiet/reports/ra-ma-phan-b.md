# RÀ MÃ PHẦN B: MENU KHO, MÀN 1, MÀN 2, HỘP MÀN 4, HỘP D15

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (rà độc lập) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Bản này rà sáu commit giao diện phần B của Agent 3: `0e83402f1`, `2b7c42a62` (màn 1, D16, tùy chọn `rowKeyboardOpen`), `0036c7cf9`,
`710337e74`, `e7d000068` (màn 2, hộp D15, N4-1), `3a94af7d3` (hộp màn 4). Số dòng ghi theo cây `erp-v2` ở `60c51f37f`; từ `3a94af7d3`
tới đó các tệp được rà chỉ đổi thêm ở `1487d35fa` (màn phiếu, phần C).

Căn cứ: [05-man-hinh.md](../../../tai-lieu-ky-thuat/05-man-hinh.md) mục 1.2, 4.1, 4.2, 4.4, mục 11 (D1..D19), mục 12; [plan.md](../plan.md)
bản 0.6 mục 4.1; bản phác [mockup-chi-tiet-kho.html](../mockup-chi-tiet-kho.html); luật `.claude/rules/frontend-v2-ui-conventions.md` và
`frontend-v2/.claude/rules/*.md`; máy chủ thật: `stock/warehouse_schema.py`, `warehouse_controller.py`, `controller.py`, `rules.py`,
`core/stock_codes.py`, `core/code_format.py`.

Không sửa mã, không ghi dữ liệu. Trên localhost:8083 chỉ mở màn, mở hộp rồi bấm *Hủy* / *Đóng*; một lần bấm *Mở phiếu chuyển lỗi / hủy*
(chỉ chuyển trang tới biểu mẫu phiếu nháp, không lưu).

## 1. Cổng kiểm

| Lệnh | Kết quả |
|---|---|
| `docker compose exec -T erp npm run typecheck` | 0 lỗi |
| `docker compose exec -T erp npm run lint` | 0 lỗi, 30 cảnh báo cũ; riêng `src/modules/inventory` + `src/shared/data-table`: 1 cảnh báo cũ (`data-table-pagination.tsx:17`), không có cảnh báo mới |
| `docker compose exec -T erp npx vitest run src/modules/inventory src/shared/data-table` | 59 tệp, 661 bài, đạt hết |

## 2. Lỗi chặn

### C1. Ô số lượng của hộp D15 đọc `1.000` thành 1, mà ghi nhận nội bộ ghi sổ ngay

- Tệp: `frontend-v2/src/modules/inventory/components/internal-move-dialog.tsx:130` (đọc số bằng `parseQcQty`), `:242` (ô `Input` trơn);
  `frontend-v2/src/modules/inventory/utils/qc-split.ts:11-15` (không có dấu phẩy thì dấu chấm là dấu thập phân).
- Vì sao chặn: cả màn bày số theo kiểu Việt (dòng gợi ý của chính hộp ghi *tồn 1.000 Cái*, mục 1.2: dấu chấm ngăn nghìn). Người gõ `1.000`
  để chuyển một nghìn thì máy gửi `qty = 1`; gõ `2.024` thì gửi 2,024 cái. Ghi nhận nội bộ không có nháp, không có bước xác nhận (D15),
  nên số sai vào sổ ngay và không ai thấy. Phép kiểm *vượt tồn* ở dòng 135 cũng không bắt vì 1 nhỏ hơn tồn.
- Tái hiện (theo mã, không bấm *Ghi nhận* thật): màn 2 kho id 5 › *Chuyển giữa kho con* › kho con đi *Bao bì*, kho con đến *Bán thành
  phẩm* › mã BAO0014 (*tồn 1.000 Cái*) › xóa ô số, gõ `1.000` › *Ghi nhận*: thân gửi `lines[0].qty = 1`.
- Cách sửa: dùng ô số chung `shared/ui/number-input.tsx` (chuẩn chấm ngăn nghìn, phẩy thập phân, đã có bài kiểm) cho hộp D15 và hộp
  *Kiểm xong*; hoặc tối thiểu hiện dòng *Sẽ chuyển: 1.000 Cái* ngay dưới ô trước khi bấm. Thêm bài kiểm gõ `1.000`.

### C2. Hộp Sửa kho lưu được một nửa thì bấm Lưu lần nữa tạo trùng kho con hoặc kẹt hộp

- Tệp: `frontend-v2/src/modules/inventory/components/site-form-dialog.tsx:184-202` (lỗi thì giữ hộp, giữ nguyên bảng nháp),
  `:194` (`diffSubWarehouses(site.subs, subs)` tính lại từ đầu); `frontend-v2/src/modules/inventory/hooks/use-warehouse-sites.ts:188-192`
  (gửi tuần tự, dừng ở việc lỗi).
- Vì sao chặn: tệp 05 mục 4.4 bắt *một lệnh lỗi thì dừng, giữ hộp* để người dùng sửa rồi lưu lại. Nhưng các việc đã chạy xong không được
  đánh dấu: dòng kho con mới đã tạo vẫn có `id = null` trong bảng nháp, dòng đã xóa vẫn có `removed = true` với id cũ. Lưu lại thì:
  kho con mới bị tạo **lần hai** (mã trống thì máy chủ gợi ý mã khác, không báo trùng), còn kho con đã xóa bị gửi `DELETE` lần hai, ăn
  lỗi, và từ đó **mọi lần Lưu đều hỏng ở việc đầu tiên** tới khi đóng hộp.
- Tái hiện (đừng chạy trên DB chung): *Sửa kho* một kho có kho con chưa có phiếu › thêm kho con A, mã để trống › thêm kho con B, gõ mã
  trùng một mã đang có (ví dụ `DEGOCANTHOQ` ở kho 5) › *Lưu*: A tạo xong, B trả 409 *Mã kho con ... đã có*, hộp giữ nguyên › sửa mã B ›
  *Lưu*: A được tạo thêm một lần nữa. Biến thể kẹt hộp: đánh xóa kho con X (chưa có phiếu) và thêm B mã trùng › *Lưu* › sửa B › *Lưu*:
  `DELETE` X trả lỗi, lần nào cũng vậy.
- Cách sửa: sau mỗi việc thành công cập nhật bảng nháp (gắn id cho dòng vừa tạo, bỏ dòng vừa xóa), hoặc khi có lỗi thì dựng lại nháp từ
  cây kho vừa nạp lại và giữ lại phần người dùng chưa lưu; nêu câu máy chủ trả ở đúng dòng (xem N7). Thêm bài kiểm *lưu lỗi giữa chừng
  rồi lưu lại*.

## 3. Nên sửa

| Mã | Lỗi | Tệp:dòng | Tái hiện |
|---|---|---|---|
| N1 | Nút *Thêm kho con* và nút xóa kho con chỉ dựa vào `warehouse.write` (người mở được hộp), trong khi máy chủ đòi `warehouse.create` cho `POST /sites/{id}/subs` và `warehouse.delete` cho `DELETE /subs/{id}`. Người chỉ có quyền sửa ăn 403 giữa chừng, rơi đúng vào C2 | `sub-warehouse-editor.tsx:230-245`, `:286`; máy chủ `warehouse_controller.py:57-58`, `:77-78` | Tài khoản có `warehouse.write`, thiếu `warehouse.create`: *Sửa kho* › *Thêm kho con* › *Lưu* → 403 sau khi phần thông tin kho đã lưu |
| N2 | Nút *Kiểm xong* ở từng dòng kho con Chờ kiểm gọi `POST /api/stock/subs/{id}/qc-done`, đường này **chưa có** ở máy chủ (không có chữ `qc-done` nào trong `backend/app`). Người có `stock_doc.create` + `approve` bấm là ăn 404 | `site-stock-panel.tsx:438-449`; `api/warehouse-site-api.ts:38` (`completeQc`) | Màn 2 › chọn kho con *Chờ kiểm* có hàng › *Kiểm xong* › nhập số › xác nhận → lỗi không tìm thấy. Ẩn nút (giữ câu hướng dẫn) tới khi cụm c có đường |
| N3 | Hộp D15: đổi *Kho con đi* thì danh sách mã vẫn bày dòng tồn của kho con CŨ trong lúc tải (`placeholderData: keepPreviousData`). Chọn trúng dòng đó thì gửi `from_sub_id` mới với lô, thương hiệu của kho con cũ; máy chủ trả lỗi thiếu tồn khó hiểu | `internal-move-dialog.tsx:77-86`; `hooks/use-stock-balances.ts:8` | Mạng chậm (localhost hôm nay mất hơn 10 giây mỗi lượt): đổi kho con đi từ *Bao bì* sang *Thành phẩm*, mở ô mã ngay: vẫn thấy 14 mã của Bao bì. Sửa: lọc `balanceItems` theo `warehouse_id === Number(fromId)` hoặc bỏ giữ dữ liệu cũ ở hộp này |
| N4 | Hộp D15 mở với *Kho con đi* là kho con Dùng được đầu tiên kể cả khi nó trống; thủ kho phải đổi thêm một bước | `site-stock-panel.tsx:601` | Kho 5: mở hộp, kho con đi là *Nguyên liệu* (Trống), hàng nằm ở *Bao bì*; ô mã báo không có mã nào. Chọn kho con Dùng được đầu tiên có `item_count > 0` |
| N5 | Khóa dòng của bảng kho con thiếu `owner_id`, `company_id` (máy chủ tách dòng theo bảy trường, `stock_matrix.py:933`); hai dòng Giữ hộ cùng mã khác chủ hàng trùng khóa React, cột *Chủ hàng* chỉ ghi loại chủ nên hai dòng nhìn y hệt | `site-stock-panel.tsx:360`, `:661` | Kho gia công có Giữ hộ cùng một mã của hai khách: chọn kho con Giữ hộ, hai dòng giống nhau, bảng cảnh báo trùng `key` |
| N6 | Ô số 0 không để trống (trái tệp 05 mục 1.2): cột *Tồn tại kho* và *Giá trị tồn* ghi `0` cho mã chỉ có ĐMH đang về | `site-stock-panel.tsx:297`, `:303` | Kho 5, xem *Tất cả kho con*: CAN0029, NAP0029, THC0043, THC0308 ghi *Tồn tại kho 0*, *Giá trị tồn 0* |
| N7 | Lỗi máy chủ của hộp Thêm / sửa kho chỉ hiện bằng thông báo chung ở góc màn, không ở đúng dòng như tệp 05 mục 4.4 | `site-form-dialog.tsx:197-199` | Sửa kho, đổi mã một kho con sang mã đã có › *Lưu*: chỉ có thông báo góc màn, bảng không chỉ dòng nào sai |
| N8 | Ô *Nhận phân loại hàng* bày hết thẻ: kho con Bao bì của kho 5 có khoảng 70 thẻ, một dòng chiếm gần cả chiều cao hộp, khó soát các dòng khác | `sub-warehouse-editor.tsx:187-196` (`chipsInTrigger`) | Kho 5 › *Sửa kho con* › cuộn tới dòng 2. Gộp thẻ dạng *+N phân loại* |
| N9 | Hộp D15 ở khổ 800 điểm ảnh: nút *Mở phiếu chuyển lỗi / hủy* tràn ra ngoài mép phải hộp | `internal-move-dialog.tsx:263-283` (hộp `sm:max-w-lg`) | Cửa sổ rộng 800: chọn kho con đến *Lỗi*, nhìn hàng nút cuối hộp |

## 4. Ghi nhận

| Mã | Điểm | Tệp:dòng |
|---|---|---|
| G1 | *Sửa kho con* mở hộp ở đầu, không cuộn tới phần kho con như tệp 05 mục 4.2 | `warehouse-site-detail-page.tsx:106` |
| G2 | Câu báo của hộp D15 *Lỗi là kho con Lỗi: hàng ra, vào kho con này không ghi nhận nội bộ được* lặp chữ khi tên trùng loại, và *ghi nhận nội bộ* là chữ của thiết kế. Đề xuất: *Hàng vào hoặc ra kho con Lỗi, Hủy cần phiếu chuyển có ghi lý do. Bấm nút dưới để mở phiếu điền sẵn.* | `internal-move-dialog.tsx:246-249` |
| G3 | Mã kho, mã kho con không chặn quá 25 ký tự; mã kho con CŨ chưa có phiếu sửa thành mã có gạch không bị chặn ở giao diện. Cả hai ra 422 của máy chủ | `site-form-dialog.tsx:172`, `utils/sub-warehouse-draft.ts:257` |
| G4 | Hộp *Thêm kho*: đổi *Loại địa điểm* xóa mọi chỗ đã sửa trong bảng kho con, không hỏi | `site-form-dialog.tsx:205-208` |
| G5 | Phía máy chủ N4-1 chưa sửa: `internal-move` vẫn nhận kho con đi là Lỗi / Hủy (`rules.py:483` chỉ xét kho đến); phiếu chuyển ra khỏi Lỗi được máy xếp là phiếu thường (`doc_service.py:381`), máy chủ không bắt lý do. Giao diện đã gác đúng, gọi thẳng API thì lọt. Thuộc phần A | `backend/app/modules/stock/rules.py:483`, `doc_service.py:375-383` |
| G6 | `rowKeyboardOpen`: hàng nhận Tab nhưng không có vai trò, nhãn đọc màn hình; Ctrl + Enter không mở tab mới như Ctrl + bấm chuột | `shared/data-table/data-table.tsx:886-896` |
| G7 | Tệp 05 lệch mã: mục 4.1 bảng cột còn dòng *(thao tác) Xem, Sửa* (trái D16); mục 2 và 3 còn ghi màn 1, 2, 4 *chưa nối đường*; mục 4.4 còn tả nút *Xóa kho* (D7 đã bỏ) | `05-man-hinh.md:129`, `:143-146`, `:191`, `:378-380` |
| G8 | Biểu mẫu phiếu chuyển mở từ hộp D15: ô *Công ty*, *Kho giao*, *Kho nhận* hiện số id (1, 32, 259) khi danh mục chưa tải xong (localhost chậm hơn 15 giây). Thuộc màn phiếu, phần C | `pages/stock-doc-detail-page.tsx` |
| G9 | Bảng *Mẫu kho con khi tạo kho mới* vẫn hiện trong hộp *Sửa kho*, chỉ có nghĩa lúc tạo | `site-form-dialog.tsx:341-362` |
| G10 | Mã chết, trùng: không có tệp nào của phân hệ mà không ai nạp (trừ `utils/warehouse-site-fixture.ts`, cố ý chỉ cho bài kiểm). `hooks/use-site-keepers.ts` chỉ bọc `use-receiving`, có chú thích lý do (chờ đường `sites/{id}/keepers`). Hai hàm gọi `/api/warehouses` (`api/stock-catalog-api.ts:72`, `api/inventory-catalog-api.ts:40`) có từ trước phần B. Hộp D15 tự đọc số bằng `parseQcQty` thay vì ô số chung (xem C1) | |

## 5. Phần đạt

| Điểm soi | Kết quả |
|---|---|
| D16 màn 1 | Không có cột Thao tác; bấm dòng mở màn 2 (kho vật lý, kho hệ thống chỉ xem), dòng Kho tổng mở màn 3; Ctrl / chuột giữa mở tab mới; Sửa ở màn 2. Thử trên trình duyệt: Enter ở ô tìm không mở dòng; đưa focus tới dòng *Kho Lab Dego* rồi Enter mở `/inventory/warehouses/19` |
| `rowKeyboardOpen` có đổi bảng khác không | Không: mặc định tắt, chỉ ba chỗ bật (màn 1, `stock-doc-table.tsx:417`, `total-stock-page.tsx:543`). Bảng khác không có `tabIndex`, không có `onKeyDown`. Ở bảng bật: Enter trong ô nhập, ô tick, liên kết trong ô không mở dòng vì điều kiện `event.target !== event.currentTarget`; có bài kiểm ô nhập |
| Menu (D1) | Bốn nhóm; *Sổ giao dịch* ẩn khỏi menu, giữ đường; *Danh mục kho* ở *Thiết lập*; màn 2 cùng chốt quyền `warehouse` |
| D15, N4-1 | Ghi nhận nội bộ chỉ khi cả hai đầu không phải Lỗi / Hủy; có đầu Lỗi / Hủy thì không gọi `internal-move`, nút đổi thành *Mở phiếu chuyển lỗi / hủy* (thử trên trình duyệt: Bao bì sang Lỗi mở `/inventory/docs/new?type=3...` điền mã, thương hiệu, số, kho đi, kho đến). *Lập phiếu chuyển ra* ở Lỗi / Hủy mở thẳng phiếu |
| Bấm đúp | Chặn bằng `useRef` ở hộp D15 và hộp màn 4; có bài kiểm |
| Lô, chủ hàng, thương hiệu, công ty | Gửi đúng `lot_id`, `owner_type`, `owner_id`, `brand_id`, `condition` của dòng tồn và `company_id` của dòng tồn, khớp `InternalMoveIn` (`stock/schema.py:128-146`) |
| Lỗi 400 / 403 / 409 ở hộp D15 | Gọi im lặng; 400 `stock_doc_blocked` bày danh sách lỗi trong hộp, lỗi khác bày câu máy chủ (`extractErrorMessage`) trong hộp, hộp giữ nguyên |
| Quyền `stock_doc.create` | Thiếu thì không có *Lập phiếu*, *Chuyển giữa kho con*, *Lập phiếu chuyển ra*; kho hệ thống, kho ngừng dùng cũng không |
| D18 | Màn 1 không có ô tiền. Màn 2: ô *Giá trị tồn tại kho*, cột giá bình quân, giá trị ẩn khi thiếu `stock_value.read` hoặc máy chủ trả `can_see_value = false`; khóa xếp theo tiền bị bỏ (`allowedSort`). Hộp D15 không bày tiền. Có bài kiểm hai lớp gác |
| Màn 4 | Bảng kho con điền theo mẫu, khớp `SUB_TEMPLATES` của máy chủ (`core/stock_codes.py:305-319`); đổi loại thì điền lại; chặn bảng rỗng; `subs` gửi đúng năm trường của `SiteSubIn` (`code`, `name`, `sub_kind`, `sort_order`, `item_group_ids`); mã kho theo `isPlainCode`, khớp `code_format.py`; không có nút *Xóa kho* (D7); mã kế toán, mã liên kết của kho con ở dòng mở rộng, mở sẵn khi đã có (D8); hộp *Thêm kho* không có dòng mở rộng vì `SiteSubIn` không nhận hai mã đó; Enter trong ô của bảng con bị chặn |
| Cờ kỹ thuật | Không có ô `is_group`, `is_defect`, `uses_stock_ledger`, `counted` trên hộp; *Tính vào kho tổng* chỉ là chữ xám, *Chưa bật sổ* là nhãn (đúng mục 1.2) |

## 6. Đóng vai người dùng

**Thủ kho** (có `warehouse.read`, `stock.read`, `stock_doc.create`; không có `stock_value.read`, `warehouse.write`). Đi theo mục 9 tệp 05:

- Xem tồn kho mình: *Danh mục kho* › bấm dòng kho › màn 2: hai bước, không thấy tiền, không thấy *Sửa kho*, không thấy thủ kho (thiếu
  `role.read`).
- Chuyển hàng giữa hai kho con thường: màn 2 › *Chuyển giữa kho con* › chọn kho con đi (thường phải đổi, N4) › kho con đến › mã › *Ghi
  nhận*: ba tới bốn bước. Rủi ro lớn nhất là gõ số kiểu Việt (C1).
- Việc 5, 8 (đưa vào Lỗi, ra khỏi Lỗi): hộp chỉ đúng sang phiếu chuyển; thêm bước lưu nháp và xác nhận ở màn phiếu, đúng D15.
- Việc 4 *Kiểm xong*: nút hiện mà máy chủ chưa có đường (N2).
- Chữ trên màn dễ hiểu; chỗ còn chữ thiết kế là câu báo của hộp D15 (G2). Dòng tiêu đề cột kho con ghi mã kho con (`NL_DEGO`), đúng bản
  phác.

**Quản lý kho** (thêm `warehouse.create` / `write`, `stock_value.read`, `role.read` / `write`):

- Thêm kho (việc 15): *+ Thêm kho* › gõ mã, tên, loại, công ty › bảng kho con điền sẵn › *Lưu*: đạt ba bước; câu gợi ý *Chữ không dấu và
  số viết liền* rõ.
- Sửa kho, kho con: *Sửa kho* hoặc *Sửa kho con* mở cùng hộp ở đầu (G1); bảng kho con dài vì thẻ phân loại (N8); lưu lỗi giữa chừng rồi
  lưu lại là hỏng dữ liệu (C2).
- Giao thủ kho (việc 16): thẻ *Thông tin chung* › *Gán thủ kho* › hộp thủ kho cũ: đạt.

## 7. Kết luận

Hai lỗi chặn: **C1** (ô số lượng của hộp D15 đọc `1.000` thành 1 trong khi ghi nhận nội bộ ghi sổ ngay) và **C2** (hộp Sửa kho lưu dở
rồi lưu lại tạo trùng kho con hoặc kẹt hộp). Nên sửa cùng lượt: N1 (gác quyền thêm, xóa kho con, gắn với C2), N2 (ẩn *Kiểm xong* tới khi có
đường), N3. Các điểm còn lại sửa khi tiện.

Kết luận: **trả lại**.
