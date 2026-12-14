# RÀ MÃ PHẦN C: BA MÀN TỒN CỦA MÔ HÌNH KHO BA CẤP

| | |
|---|---|
| Bản | 1.1 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Bản này rà hai commit `f77670d1e` (màu loại kho con dùng chung) và `4aa038f61` (màn 3 Kho tổng, màn 8 Tồn kho, màn 7 Chi tiết một mã; gỡ màn Tồn
kho sản xuất). Tài liệu đối chiếu:

- [plan.md](../plan.md) bản 0.4, mục 3 và mục 5;
- [phase-01-chia-viec-va-api.md](../phase-01-chia-viec-va-api.md), mục 3 và mục 5;
- bản phác [mockup-chi-tiet-kho.html](../mockup-chi-tiet-kho.html), các khối `v-total`, `v-stock`, `v-item`;
- máy chủ thật ở `cdb1551e3`: `warehouse_schema.py`, `warehouse_controller.py`, `stock_matrix.py`, `item_detail.py`.

Em chỉ đọc mã, không checkout và không sửa tệp mã nào. Số dòng ghi theo bản ở `cdb1551e3` (phần giao diện của `cdb1551e3` trùng với `4aa038f61`).

## 1. Kết luận

**Trả lại.** Bản này có một lỗi chặn: khi mở một dòng ở màn 3, phần số theo kho con có thể không khớp với chính dòng đó (lỗi C1). Hai lỗi
sau đây cũng nên sửa trước khi soát màn trên trình duyệt với dữ liệu thật:

- N1: bảng sổ của màn 7 đặt dòng *Tồn đầu kỳ* sai chỗ so với thứ tự máy chủ trả;
- N2: màn 7 báo lỗi chung cho cả màn khi chọn kỳ hỏng, và người dùng mất ô chọn kỳ để sửa.

Những phần đã làm tốt:

- kiểu dữ liệu khớp schema máy chủ;
- giao diện không tự tính lại số;
- cột tiền ẩn đúng luật;
- bảng dùng `DataTable`, sắp xếp và phân trang ở máy chủ;
- đường cũ chuyển hướng gọn;
- ba cổng kiểm đều xanh.

## 2. Cổng kiểm

Em chạy trong một container riêng tên `ra810c`, dùng ảnh `procurement-tool-erp`, mount bản `git archive cdb1551e3 frontend-v2` ở
`D:/tmp/ra810c`, đặt `-m 3g` và `NODE_OPTIONS=--max-old-space-size=2600`. Chạy xong em đã gỡ container.

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` | **0 lỗi**. Lần chạy đầu báo hai lỗi thiếu gói `cmdk`, nhưng đó là do `node_modules` trong ảnh cũ (tệp ngoài phân hệ Kho). Cài `cmdk@^1.1.1` vào volume tạm rồi chạy lại thì đạt |
| `npm run lint` | **0 lỗi**, 30 cảnh báo cũ, không cảnh báo nào nằm trong `modules/inventory` |
| `npx vitest run src/modules/inventory` | **30 tệp, 264 bài, xanh hết** |
| `npm run build` | Đạt |
| Dấu xung đột | Không có |

Thư mục tạm `D:/tmp/ra810c` vẫn còn vì luật cấm `rm -rf`. Đại ca xóa tay giúp em.

## 3. Lỗi chặn

### C1. Mở dòng ở màn 3 gửi thiếu bộ lọc, số theo kho con không khớp dòng

Lỗi nằm ở các chỗ sau:

- `frontend-v2/src/modules/inventory/api/stock-matrix-api.ts:25-28`;
- `pages/total-stock-page.tsx:88-97, 240-244`;
- `shared/constants/query-keys.ts`, khóa `totalMatrixExpand`.

Lỗi có hai mặt.

**Mặt 1: dòng hàng dùng chung (`brand_id = null`).** `splitRowKey` trả `null`, còn `totalMatrixExpand` gửi `brand_id: undefined` nên tham số
này không lên máy chủ. Máy chủ (`stock_matrix.py:799`) chỉ lọc thương hiệu khi có `brand_id`, và `brand_id=0` mới có nghĩa là hàng dùng
chung. Không có tham số thì máy chủ trả kho con và phiếu đang chuyển của **mọi thương hiệu**.

Ví dụ: mã CHA0012 có hai dòng, một dòng DEGO 11.550 và một dòng dùng chung 300. Bấm mở dòng dùng chung thì màn hiện *Dego CT › Bao bì
8.400 · Lỗi 150...*, tức số của dòng DEGO, trong khi cột Kho tổng của dòng đó ghi 300.

**Mặt 2: bộ lọc Công ty.** Lượt gọi mở dòng không gửi `company_id`, khóa cache cũng không có công ty. Máy chủ có nhận `company_id` ở
đường này (`sub_rows` và `transit_lines`).

Ví dụ: chọn *Công ty: AGC* thì dòng hiện số tồn của AGC, nhưng mở dòng ra lại thấy số của mọi công ty. Đổi công ty rồi mở lại trong
vòng 30 giây thì màn vẫn lấy bản cũ trong cache.

**Cách sửa:**

- dòng không có thương hiệu thì gửi `brand_id: 0`;
- gửi thêm `company_id` của bộ lọc;
- khóa `totalMatrixExpand` thêm công ty.

**Bài kiểm cần thêm:** một ca dòng `brand_id: null`, khẳng định máy nhận `brand_id: 0`; một ca có lọc công ty, khẳng định máy nhận
`company_id`.

## 4. Nên sửa

### N1. Bảng sổ màn 7: dòng Tồn đầu kỳ đứng đầu, nhưng máy chủ trả dòng mới nhất trước

Lỗi nằm ở `pages/stock-item-page.tsx:475-480`, đối chiếu với `item_detail.py:150` (`moves.reverse()   # mới nhất trước`).

Giao diện đặt *Tồn đầu kỳ* lên đầu rồi nối các dòng theo thứ tự máy chủ trả. Với dữ liệu thật, dòng *Tồn đầu kỳ 4.580* sẽ nằm ngay
trên dòng mới nhất *11/12 PXK00390 -800, tồn sau 8.550*. Cột *Tồn sau* đọc từ trên xuống thì không cộng trừ ra được, trái với bản phác
`v-item` (bản phác xếp ngày tăng dần, đầu kỳ ở trên).

Bài kiểm không bắt được vì dữ liệu giả xếp ngày tăng dần (`stock-matrix-pages.test.tsx:159-175`). Máy chủ còn cắt trang 50 dòng mới
nhất, nên ở trang đầu dòng đầu kỳ không đứng cạnh dòng nào của nó.

**Cách sửa:** hỏi A1 chốt một thứ tự trong hợp đồng. Một là máy chủ trả ngày tăng dần. Hai là giao diện đặt dòng đầu kỳ xuống cuối khi
thứ tự là mới nhất trước. Sau đó sửa dữ liệu giả cho đúng thứ tự máy chủ.

### N2. Màn 7: lỗi nào cũng thay cả màn bằng câu mã có thể không tồn tại, và mất ô chọn kỳ

Lỗi nằm ở `pages/stock-item-page.tsx:127-128`. Ô chọn kỳ (dòng 502) nằm trong nhánh không lỗi.

Ví dụ: người dùng chọn *Từ 01/01/2027* khi chưa chọn *Đến*. Máy chủ lấy *đến* là hôm nay và trả 400 *Đến ngày phải sau từ ngày*
(`item_detail.py`, hàm `_period_and_moves`). Màn hiện *Không tải được mã CHA0012. Mã có thể không tồn tại.* và ô chọn kỳ biến mất, nên
người dùng chỉ còn cách sửa đường dẫn. Đường dẫn có `?site_id=` trỏ tới kho đã xóa cũng ra cùng câu đó, dù mã vẫn có.

**Cách sửa:** đọc mã lỗi. Lỗi 404 thì báo không thấy mã. Lỗi 400 thì hiện câu máy chủ trả và giữ ô chọn kỳ, hoặc chặn chọn *từ* sau
hôm nay ngay ở giao diện.

### N3. Màn 7: phiếu đang chuyển TỚI kho này vẫn ghi Đang chuyển đi

Lỗi nằm ở `pages/stock-item-page.tsx:306-317`. Máy chủ lọc phiếu theo tên kho ở *từ* hoặc *đến* (`item_detail.py`, cuối hàm
`build_item_detail`), còn giao diện luôn ghi *Đang chuyển đi: 1.000 (PCK00041 sang <to_name>)*.

Ví dụ: đang xem tại Agrifuture, phiếu từ Dego CT sang Agrifuture sẽ hiện *Đang chuyển đi ... sang Agrifuture*.

**Cách sửa:** so `to_name` với kho đang xem để ghi *Đang chuyển tới*. Tốt hơn nữa là nhờ máy chủ trả hướng của phiếu.

### N4. Bảng Đang vận chuyển và ô số phiếu không theo bộ lọc Công ty

Lỗi nằm ở các chỗ sau:

- `api/stock-matrix-api.ts:30-33`;
- `hooks/use-stock-matrix.ts:20-26`;
- `pages/total-stock-page.tsx:84`.

Ô số *Phiếu đang vận chuyển* lấy từ `total-matrix` nên có lọc `company_id`. Bảng phiếu bên dưới thì không gửi `company_id`.

Ví dụ: chọn một công ty, ô số ghi *1 phiếu*, nhưng bảng dưới liệt kê 4 phiếu.

**Cách sửa:** gửi `company_id` và đưa công ty vào khóa `transitDocs`.

### N5. Ô lọc chọn được nhưng máy chủ bỏ qua, người dùng không biết

Lỗi nằm ở `components/stock-matrix-filter-bar.tsx:102-122`. Có ba trường hợp:

- **Màn 8, cách xem *mỗi mã, mỗi kho con*:** máy chủ không áp `short` và `defect` (`stock_matrix.py`, nhánh `mode == "sub"` của
  `build_lookup`). Tích *Chỉ mã thiếu* thì bảng không đổi.
- **Màn 3 và màn 8 cách xem *mỗi mã*, *Loại kho con: Giữ hộ*:** `_total_flags` không có nhánh cho loại 4, và hàng giữ hộ đã bị bỏ khỏi
  Kho tổng. Chọn *Giữ hộ* thì vẫn ra cả bảng.
- **Màn 8, cách xem kho con:** ô *Mã dưới mức tối thiểu* luôn là **0**, vì máy chủ trả cứng `short_items: 0` (`stock_matrix.py:716`).
  Ô hiện `stock-lookup-page.tsx:82` nên người dùng đọc thành *không mã nào thiếu*.

**Cách sửa:** ẩn hoặc khóa các ô lọc vô nghĩa theo cách xem, và ẩn ô số *Mã dưới mức* ở cách xem kho con. Cách khác là xin phần A hỗ trợ
các lọc này.

### N6. Câu giải thích Thiếu so với mức sai công thức của máy chủ

Câu sai nằm ở hai chỗ:

- chú thích dưới bảng `pages/stock-lookup-page.tsx:173-174`;
- chú thích hàm `utils/stock-matrix.ts:57`.

Cả hai ghi *mức trừ (dùng được + đang vận chuyển + Kho cảng)*. Máy chủ tính *mức − (dùng được + đang tới)*, trong đó *đang tới* chỉ gồm
hàng thường ở Đang vận chuyển và *Kho cảng › Hàng về cảng*. Hàng lỗi đang đi và hàng *Chờ thông quan* không được bù (plan 3.1).

Người viết đã tự ghi điểm này ở phase-01 mục 5, việc 2, nhưng chưa sửa.

**Cách sửa:** viết lời thường kèm ví dụ số. Ví dụ: *Mức 12.000, dùng được 10.400, hàng đang tới 1.000: còn thiếu 600. Hàng lỗi và hàng
chờ thông quan không bù.*

### N7. Màn 3 và màn 7 chưa có ghi chú khi tiền để trống vì dòng gộp nhiều công ty

Điểm này ở `pages/total-stock-page.tsx:221-226` và `pages/stock-item-page.tsx:511-515`. Plan 3.2 yêu cầu ghi *để trống kèm ghi chú*.

Hiện người có `stock_value.read` nhưng chỉ được xem tiền của một công ty sẽ thấy ô *Giá trị* trống mà không biết lý do. Người viết đã tự
ghi điểm này ở phase-01 mục 5.

### N8. Tên bài kiểm viết tiếng Việt

Các bài ở `pages/stock-matrix-pages.test.tsx:232-365`, `utils/stock-matrix.test.ts` và `config/sub-warehouse-kind-style.test.ts`. Luật
`frontend-v2/.claude/rules/testing.md` mục *Conventions* quy định tên `it(...)` viết **tiếng Anh**. `routes.test.ts` của cùng commit thì
đã đúng luật.

### N9. Bài kiểm thiếu các ca quan trọng

Ngoài các ca đã nêu ở C1 và N1..N5, còn thiếu:

- **Bấm tiêu đề cột:** chưa có bài khẳng định bấm *Kho tổng* hay *Giá trị* thì gửi `sort_by` và `sort_dir`, lần đầu là `desc`.
- **Cột tiền khi thiếu quyền:** chưa có bài khẳng định không cột tiền nào mang `sortable`. Hiện chỉ kiểm tiêu đề cột vắng mặt, chưa kiểm
  khi đường dẫn có sẵn `sort_by=total_value`.
- **Công ty 0:** đã có ở `buildMatrixParams`, nhưng màn 7 (`stock-item-page.tsx:58`) chưa có bài.

### N10. Tài liệu kỹ thuật còn trỏ đường cũ

Hai tài liệu còn ghi màn Tồn kho là `/inventory/production-stock`:

- `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md:61`;
- `doc/erp/kho/chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md:183`.

**Cách sửa:** đổi sang `/inventory/lookup`, thêm `/inventory/total` và `/inventory/items/:code`.

## 5. Gợi ý

1. **Thông tin chuyển hướng bị mất.** Đường cũ `/inventory/production-stock?q=COC&warehouse_id=5` chuyển sang `/inventory/lookup` nhưng
   mất `q` (`routes.tsx:180`). Nên giữ `q` khi chuyển.
2. **Hằng số màu bị nhân đôi.** `NOT_COUNTED_CELL_CLASS` (`config/sub-warehouse-kind-style.ts:117`) không ai dùng, và trùng
   `OFF_CELL_CLASS` (`components/stock-matrix-cells.tsx:15`). Phase-01 luật 3 bảo đặt màu một chỗ, nên giữ một hằng.
3. **Thuộc tính thừa.** Hai thuộc tính `usable` và `hasValue` của `SUB_KIND_STYLE` chỉ bài kiểm đọc. Bỏ đi, hoặc để phần B dùng.
4. **Từ ngữ chưa thống nhất.** Màn 7 ghi *Đang đi* (`stock-item-page.tsx:211, 397`) trong khi màn 3, màn 8 và cột ghi *Đang vận
   chuyển*. Nhãn Kho tổng *Kho định danh, chỉ xem* (`SUB_KIND_STYLE.total.longLabel`, đầu màn 3) là từ khó hiểu với thủ kho. Nên viết lời
   thường, ví dụ *Cộng mọi kho, chỉ xem, không lập phiếu*. Bảng `00-giai-thich-tu-ngu.md` dòng 100 vẫn định nghĩa *Kho tổng* theo mô hình
   cũ: nên cập nhật cùng plan 0.4 (ngoài phạm vi commit này).
5. **Nhãn loại trống.** Kho con cũ chưa xếp loại có `sub_kind = null` nên ra một nhãn viền trống (`components/sub-kind-badge.tsx:23`).
   Nên ghi *Chưa xếp loại*.
6. **Mức 0 ghi sai trạng thái.** `stockStatus` (`utils/stock-matrix.ts:64`) coi mức 0 là *Chưa đặt mức*. Ai đặt mức bằng 0 thì nên ghi
   *Đủ*.
7. **Ô Đang xem tại có cả kho hệ thống.** Ô này ở màn 7 lấy `sites` máy chủ trả, gồm cả *Đang vận chuyển* và *Kho cảng*. Xem một mã
   *tại Đang vận chuyển* ít ý nghĩa. Nên lọc bớt, hoặc ghi rõ.
8. **Không chọn được nhóm chưa gắn công ty.** Ô *Công ty* chỉ liệt kê công ty có thật, không có mục *Chưa gắn công ty* (`company_id = 0`).
   Chú thích `buildMatrixParams` nói *Dego Organic mang company_id = 0*, nhưng nếu bảng công ty không có id 0 thì nhóm này không chọn được.
9. **Bảng kho con màn 7 tự dựng.** Bảng `MiniTable` ở `stock-item-page.tsx:238` là bảng tay. Bảng nhỏ, nạp đủ dòng, nên chấp nhận được.
   Chú thích *kể cả kho con trống* (dòng 249) thì sai, vì máy chủ chỉ trả kho con có tồn.
10. **Màu nền theo bản phác.** Cột *Kho tổng* trong bản phác có nền xanh nhạt và cột không tính có nền kẻ sọc. Giao diện mới chỉ tô chữ.
11. **Tính lại mỗi lần vẽ.** `physicalSites` (`total-stock-page.tsx:103`) tạo mảng mới mỗi lần vẽ, nên `useMemo` của cột tính lại liên tục.
    Nên đưa vào `useMemo`.

## 6. Đối chiếu tám điểm được giao

| # | Điểm | Kết quả |
|---|---|---|
| 1 | Kiểu TypeScript khớp schema `cdb1551e3` | **Đạt**, trừ một điểm ở C1. `LookupResult.sites` đã có và ô lọc Kho đọc đúng. `product_group` được gửi từ ô *Nhóm hàng* bằng số `ItemRole`. `brand_id=0` (Dùng chung) và `company_id=0` được gửi ở bộ lọc. `item_role` có trong `StockProductRef`. Các trường `TotalMatrixRow`, `LookupItemRow`, `LookupSubRow`, `SubQty`, `TransitLine`, `TransitDocOut`, `ItemDetailOut`, `ItemMove`, `ItemPeriod`, `ItemPurchaseOrder`, ba khối KPI đều trùng tên. Điểm trừ: `brand_id=0` chưa dùng ở đường mở dòng (C1) |
| 2 | Không tự tính lại số | **Đạt.** `short_qty` lấy từ máy chủ (cột *Tình trạng*, ô số màn 7). `reorder_qty` và `arriving_qty` không hiện, đúng plan 3.1: màn kho hiện *Thiếu so với mức*. Giao diện chỉ ghép chữ, không cộng trừ. Chỉ phần chú thích công thức sai (N6) |
| 3 | Ẩn cột tiền, không cho xếp | **Đạt.** Cột tiền chỉ thêm khi có `stock_value.read` và `can_see_value !== false`, nên không có cột thì không có `sortable`. Máy chủ cũng bỏ khóa tiền khi thiếu quyền (`_sort_page`). Ô số tiền ẩn. Khối kỳ và khối ĐMH ẩn theo `null`. Còn thiếu ghi chú dòng gộp nhiều công ty (N7) |
| 4 | DataTable, xếp và phân trang, ô trống | **Đạt** về giao diện: dùng `DataTable`, xếp và phân trang ở máy chủ, đổi lọc thì về trang 1 bằng `usePageResetOnFilterChange`, mốc *tất cả* là `'all'` chứ không phải `0`, câu rỗng có phân biệt rỗng vì lọc. Ô trống: máy chủ đẩy `None` xuống cuối cả hai chiều với cột số. Còn một điểm cho **phần A**: `_sort_page` (`stock_matrix.py:264`) không có khóa phụ, và `_balance_rows` (`stock_matrix.py:85`) không `order_by`. Nhiều mã cùng *Kho tổng* thì thứ tự giữa các trang không chắc ổn định, tức dòng có thể lặp hoặc mất khi lật trang (luật mục 8 đòi khóa phụ `id`) |
| 5 | Đường cũ, menu, quyền | **Đạt.** Trong `frontend-v2/src` không còn chỗ nào trỏ tới trang đã gỡ, chỉ còn đường chuyển hướng và bài kiểm `stock-balance-table.test.tsx:49` dùng chuỗi URL cũ (vô hại). `stock-balance-table.tsx` vẫn được `warehouse-stock-tab.tsx` dùng nên chưa thành mã chết. `help-center` và bài HDSD không nhắc đường cũ. Menu có *Kho tổng* và *Tồn kho* khóa `stock`. Mục ẩn *Chi tiết một mã* giữ chốt `stock.read` và *Tồn kho* sáng nhờ `matchPaths`. Bài kiểm `routes.test.ts` canh đủ. Hai tài liệu kỹ thuật cũ thì còn trỏ đường cũ (N10) |
| 6 | Bài HDSD nhắc màn cũ | **Không có bài nào nhắc.** `backend/scripts/seed_help_*.py` không có bài về màn Kho sản xuất. Ngược lại, ba màn mới chưa có bài HDSD: nên đưa vào việc kế khi màn chạy với API thật |
| 7 | Góc người dùng | **Phần lớn đạt.** Chữ bám bản phác. Không lộ cờ kỹ thuật lên màn, `counted` và `is_system` không hiện. Các lỗi ở N3, N5, N6 và gợi ý 4, 5 làm người dùng đọc sai |
| 8 | Bài kiểm thiếu ca | Thiếu các ca nêu ở C1, N1, N2, N4, N5, N9. Tên bài sai luật (N8) |

## 7. Việc kế

1. Người viết (Agent 4) sửa C1, rồi N1..N5. N6, N7 là việc đã tự ghi ở phase-01 mục 5.
2. A1 chốt với phần A thứ tự `moves` (N1), hướng của phiếu đang chuyển (N3) và khóa phụ khi xếp (mục 6, điểm 4).
3. Sửa xong thì rà lại vòng 2, chỉ trên phần sửa, rồi mới soát màn trên trình duyệt với dữ liệu thật.

## Vòng 2 (14/12/2026)

Rà bản `71f065a47` trên `erp-v2` (gồm `dda596631`, `2e6639e7b`, `fefee87e4`), chỉ phần đổi so với `4aa038f61`. Máy chủ đối chiếu là
`origin/erp-v2` ở cùng mốc `71f065a47` (`warehouse_schema.py`, `warehouse_controller.py`, `stock_matrix.py`, `item_detail.py`). Số dòng
ghi theo bản `71f065a47`; đường dẫn giao diện tính từ `frontend-v2/src/modules/inventory/`.

### V2.1. Kết luận

**Được nhận.** C1 đã gỡ, các điểm N2, N4..N10 đã gỡ. Không còn lỗi chặn. N1 và N3 chỉ còn chờ máy chủ (mục V2.3), không tính là chặn.

Còn một điểm NÊN SỬA mới thấy, có từ vòng 1 (mục V2.4, điểm M1). Điểm này không do lần sửa này gây ra, sửa ở lượt sau cũng được.

### V2.2. Cổng kiểm

Em chạy trong container riêng `ra810c2`, dùng ảnh `procurement-tool-erp`, mount bản `git archive 71f065a47 frontend-v2` ở
`D:/tmp/ra810c2`, đặt `-m 3g` và `NODE_OPTIONS=--max-old-space-size=2600`. `node_modules` để ở volume tạm, có cài thêm `cmdk@^1.1.1`.
Chạy xong em đã gỡ container và volume. Thư mục `D:/tmp/ra810c2` còn lại vì luật cấm `rm -rf`.

| Cổng | Kết quả |
|---|---|
| `npm run typecheck` | 0 lỗi |
| `npm run lint` | 0 lỗi, 30 cảnh báo cũ, không cảnh báo nào trong `modules/inventory` |
| `npx vitest run src/modules/inventory` | 30 tệp, 282 bài, xanh hết (vòng 1: 264 bài) |
| Dấu xung đột | Không có |

### V2.3. Đối chiếu từng điểm vòng 1

| Điểm | Kết quả | Chỗ kiểm |
|---|---|---|
| C1 | **Đã gỡ.** Mở dòng gửi `brand_id: brandId ?? 0` và `company_id`; khóa cache có `brandId ?? 0` và công ty. Máy chủ nhận cả hai: `build_expand` lọc `(brand_id or 0) == brand_id`, `transit_lines` và `sub_rows` lọc `company_id` | `api/stock-matrix-api.ts:28-31`; `pages/total-stock-page.tsx:82, 98-106`; `shared/constants/query-keys.ts:615-616`; bài kiểm `stock-matrix-pages.test.tsx:308-317` |
| N1 | **Chờ máy chủ.** Giao diện giữ dòng *Tồn đầu kỳ* ở đầu và không tự đảo, dữ liệu giả đã xếp ngày tăng dần theo chốt của A1. Máy chủ vẫn `moves.reverse()   # mới nhất trước` (`item_detail.py:150`), nên với dữ liệu thật hiện tại thứ tự vẫn sai như vòng 1 | `pages/stock-item-page.tsx:649-654`; `stock-matrix-pages.test.tsx:160` |
| N2 | **Đã gỡ.** Lỗi 404 báo câu máy chủ; nếu đang xem tại một kho thì có nút *Xem mã này tại Kho tổng*. Lỗi khác hiện câu máy chủ và giữ ô chọn kỳ, có nút *Bỏ chọn kỳ*. `retry` của `query-client.ts` không thử lại lỗi 4xx nên câu báo hiện ngay | `pages/stock-item-page.tsx:145-154, 205-264`; bài kiểm `:466-490` |
| N3 | **Chờ máy chủ.** Giao diện đọc `direction`; nếu chưa có thì so `to_name` với tên kho đang xem. `TransitLine` của máy chủ chưa có `direction` (`warehouse_schema.py`, lớp `TransitLine`). Cách so tên sai khi hai kho trùng tên, xem mục V2.5 | `types/stock-matrix.ts:106-110`; `pages/stock-item-page.tsx:369-373, 448-466`; bài kiểm `:500-515` |
| N4 | **Đã gỡ.** Bảng phiếu đang vận chuyển gửi `company_id`, khóa cache có công ty, máy chủ `build_transit_docs` có nhận | `api/stock-matrix-api.ts:33-36`; `hooks/use-stock-matrix.ts:19-26`; `query-keys.ts:617-618`; `pages/total-stock-page.tsx:93`; bài kiểm `:300-305` |
| N5 | **Đã gỡ.** Ở cách xem kho con, màn ẩn và không gửi *Chỉ mã thiếu* / *Chỉ mã có lỗi*, đồng thời ẩn ô *Mã dưới mức*. Ở màn 3 và màn 8 cách xem mỗi mã, màn bỏ *Giữ hộ* khỏi ô *Loại kho con* và không gửi `sub_kind=4` | `components/stock-matrix-filter-bar.tsx:23-29, 121, 128`; `pages/stock-lookup-page.tsx:71-79, 103-105, 122-123`; `pages/total-stock-page.tsx:84-85, 229-236`; bài kiểm `:336-340, 377-392` |
| N6 | **Đã gỡ.** Câu giải thích đúng công thức *mức − (dùng được + đang tới)*, có ví dụ số | `utils/stock-matrix.ts:57-58`; `pages/stock-lookup-page.tsx:204-207` |
| N7 | **Đã gỡ.** Có ghi chú ô tiền để trống ở dòng gộp nhiều công ty | `pages/total-stock-page.tsx:243`; `pages/stock-item-page.tsx:699-700` |
| N8 | **Đã gỡ.** Tên bài kiểm đã viết tiếng Anh. Còn vài tên chứa nhãn giao diện tiếng Việt (*Đủ*, *Chờ kiểm*, *Chưa xếp loại*), coi là chấp nhận được vì đó là chữ trên màn | `stock-matrix-pages.test.tsx`, `utils/stock-matrix.test.ts`, `config/sub-warehouse-kind-style.test.ts` |
| N9 | **Đã gỡ.** Có bài bấm cột xếp lần đầu `desc`, bài không gửi khóa tiền có sẵn trên đường dẫn khi thiếu quyền (`allowedSort`), bài công ty 0 ở màn 7 | bài kiểm `:320-334, 492-497`; `utils/stock-matrix.ts:126-132` |
| N10 | **Đã gỡ.** Hai tài liệu đã trỏ `/inventory/lookup`, `/inventory/total`, `/inventory/items/:code` | `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md:61`; `doc/erp/kho/chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md:183` |

Gợi ý vòng 1 đã làm: 1 (giữ `q` khi chuyển hướng, `components/production-stock-redirect.tsx`), 2 (`OFF_CELL_CLASS` dùng lại
`NOT_COUNTED_CELL_CLASS`), 5 (*Chưa xếp loại*), 6 (mức 0 ghi *Đủ*), 9 (chú thích bảng kho con), 11 (`physicalSites` có `useMemo`), nhãn Kho
tổng của gợi ý 4. Gợi ý 3, 7 người viết giữ lại, có ghi lý do ở phase-01 mục 5.

### V2.4. Điểm mới

**NÊN SỬA**

- **M1. Hàng đang vận chuyển hiện hai lần ở màn 7 (Kho tổng) và khi mở dòng ở màn 3.** Điểm này có từ vòng 1, vòng 1 không bắt được.
  Ở phạm vi Kho tổng, `sub_rows` của máy chủ trả cả dòng kho con *Đang vận chuyển › Hàng đang đi đường* (`site_kind: 'transit'`,
  `stock_matrix.py`, hàm `sub_rows`). Giao diện lại thêm mỗi phiếu đang chuyển một dòng (`pages/stock-item-page.tsx:487, 538-563`;
  `utils/stock-matrix.ts`, hàm `expandLines`). Ví dụ: Kho tổng 12.550, trong đó có 1.000 đang đi. Bảng ghi dòng *Hàng đang đi đường
  1.000* rồi thêm dòng *PCK00041 Dego CT → Agri 1.000*. Người đọc cộng cột ra 13.550, lệch với dòng *Kho tổng 12.550*. Dòng tổng lấy
  từ `kpi` nên số máy tính không sai, chỉ có bảng đọc sai. Dữ liệu giả của bài kiểm không có dòng kho con đang vận chuyển, nên bài kiểm
  không bắt được.
  **Cách sửa:** bỏ dòng `site_kind === 'transit'` khỏi `subs` khi đã liệt kê phiếu, hoặc chỉ giữ dòng kho con mà không liệt kê phiếu.
  Thêm một dòng như vậy vào dữ liệu giả.

**GỢI Ý**

1. **Ô lọc bị ẩn nhưng giá trị vẫn nằm trên đường dẫn.** Ví dụ: chọn *Giữ hộ* ở cách xem kho con rồi đổi sang cách xem mỗi mã. Màn
   không gửi `sub_kind` nữa, nhưng ô *Loại kho con* hiện trống vì không có mục khớp. `isFiltering` vẫn coi là đang lọc, nên khi bảng
   rỗng thì ghi *Không có mã nào khớp bộ lọc*. Trường hợp *Chỉ mã thiếu* ở cách xem kho con cũng vậy (`pages/stock-lookup-page.tsx:74-79,
   108`). Nên xóa giá trị khỏi đường dẫn khi đổi cách xem.
2. **Câu 404 lặp ý.** Khi không chọn kho, màn hiện *Không thấy mã hàng. Không thấy mã KHONGCO trong danh mục sản phẩm.*
   (`pages/stock-item-page.tsx:233`). Chỉ cần giữ một câu.
3. **Ô số mức tối thiểu ở màn 7 chưa theo gợi ý 6.** Hàm `qtyText(0)` trả chuỗi rỗng, nên mức 0 vẫn ra *Chưa đặt mức tối thiểu*
   (`pages/stock-item-page.tsx:281, 299-308`), trong khi cột *Tình trạng* ở màn 3 và màn 8 đã ghi *Đủ*.
4. **Màn 7 còn chữ *đang đi*.** Nhãn ô số đầu màn vẫn ghi *Kho tổng (dùng được ..., lỗi ..., đang đi ...)*
   (`pages/stock-item-page.tsx:276`). Các chỗ khác đều ghi *Đang vận chuyển*.
5. **Chú thích lạc chỗ.** Chú thích *Một hàng của bảng...* nằm trên `HIDDEN_KINDS_IN_TOTAL` thay vì trên kiểu `MatrixLine`
   (`pages/total-stock-page.tsx:50-52`).
6. **`api.md` chưa ghi tham số mới.** Mục 2 vẫn ghi `total-matrix/expand?product_code=&brand_id=` và `transit-docs?late_days=7&only_late=1`,
   chưa có `company_id` (`doc/erp/kho/tai-lieu-ky-thuat/api.md`, dòng của hai đường này). Hợp đồng nên nói rõ `brand_id=0` là hàng dùng
   chung.
7. **Cho A1 khi máy chủ đổi thứ tự sổ (N1).** Máy chủ cắt 50 dòng mỗi trang và giao diện không gửi `page`. Nếu đổi sang ngày tăng dần
   thì trang 1 là 50 dòng **cũ nhất**: kỳ có hơn 50 dòng sẽ giấu các phiếu mới nhất, dù màn có ghi *thu hẹp kỳ để xem đủ*. Nên chốt
   luôn cách xử lý, ví dụ trả 50 dòng cuối kỳ kèm số dư đầu đoạn, hoặc cho lật trang.

### V2.5. N3 khi hai kho trùng tên

Có sai. Tên kho không có ràng buộc duy nhất: `tab_warehouse.name` là `String(255)` thường (`catalog/model.py`, lớp `Warehouse`), và
cũng không có đoạn mã nào kiểm trùng tên. Hai nơi gia công đều đặt tên *Kho chính* là chuyện có thể xảy ra. Khi máy chủ chưa trả
`direction`, có hai cách sai:

1. **Giao diện ghi sai hướng.** Kho A và kho B cùng tên *Kho chính*, phiếu chuyển từ A sang B. Đang xem tại A thì `to_name` bằng tên
   kho đang xem, nên màn ghi *Đang chuyển tới ... từ Kho chính*, trong khi đúng là *Đang chuyển đi*.
2. **Máy chủ đưa nhầm phiếu.** Máy chủ lọc phiếu theo tên (`item_detail.py:224-225`,
   `site.name in (t["from_name"], t["to_name"])`). Kho A và kho C cùng tên, phiếu từ D sang C cũng hiện khi xem tại A, và màn ghi
   *Đang chuyển tới*. Lỗi này nằm ở máy chủ, giao diện không tự gỡ được.

Mở dòng ở màn 3 (`expandLines`) cũng gộp theo `site_name`. Hai kho trùng tên sẽ dồn số vào một dòng.

**Cách sửa:** phần A trả `direction`, kèm `from_site_id` / `to_site_id`, và lọc theo id thay vì theo tên. Giao diện so `to_site_id` với
`site.id` khi chưa có `direction`, và gộp `expandLines` theo `site_id`. Vì vậy N3 vẫn chỉ ghi là *chờ máy chủ*, nhưng phải nhắc Agent 2
lọc theo id, không chỉ thêm trường `direction`.

### V2.6. Việc kế

1. Agent 2 (phần A): đổi thứ tự `moves` (N1, kèm gợi ý 7); trả `direction` và `from_site_id` / `to_site_id`, lọc phiếu theo id (N3,
   mục V2.5).
2. Agent 4: sửa M1 và các gợi ý 1 đến 6 ở lượt sau; khi máy chủ có trường mới thì đổi phần dự phòng của N3 sang so id.
3. Sau đó soát ba màn trên trình duyệt với dữ liệu thật; lần soát này phải có phiếu đang vận chuyển và mã có sổ dài hơn 50 dòng.
