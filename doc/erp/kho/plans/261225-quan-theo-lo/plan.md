# Quản theo lô: chờ kiểm, dùng được, lỗi

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (A1 Điều phối giao, Agent 6 viết) | **Nháp để sẵn.** Chờ chủ dự án quyết mục 2.1 của [tài liệu 30](../../../san-xuat/nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md) và chờ Agent khác rà với mã nguồn. Chưa giao lập trình | bao-CR-810 |

Cỡ việc: **lớn** (thêm cột, thêm quyền, đổi cách tính số *Dùng được* ở mọi màn tồn). Mã đọc tại `90f950994`.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Đang đổi gì so với quyết định cũ](#2-đang-đổi-gì-so-với-quyết-định-cũ)
3. [Người dùng làm gì](#3-người-dùng-làm-gì)
4. [Số tồn hiện ra sao](#4-số-tồn-hiện-ra-sao)
5. [Máy lấy lô khi xuất](#5-máy-lấy-lô-khi-xuất)
6. [Cách làm trong mã](#6-cách-làm-trong-mã)
7. [Quyền](#7-quyền)
8. [Dữ liệu đang có](#8-dữ-liệu-đang-có)
9. [Chia đợt](#9-chia-đợt)
10. [Bài kiểm viết trước](#10-bài-kiểm-viết-trước)
11. [Chủ dự án cần quyết](#11-chủ-dự-án-cần-quyết)
12. [Không làm đợt này](#12-không-làm-đợt-này)

## 1. Mục đích

Nguyên liệu, bán thành phẩm về kho thì **chưa có kết quả kiểm là chưa nên dùng**. Kiểm không đạt thì **cả lô** phải thành hàng lỗi, kèm kết quả kiểm làm
căn cứ. Phòng Sản xuất trả lời như vậy ở câu 7.4, 9.1, 9.2, 9.4 của [vòng 2](../../../san-xuat/nghien-cuu/29-tra-loi-vong-2-2412.md).

Hôm nay ERP chưa làm được. Ví dụ: ngày 05 nhận 500 Kg lô L-0512, ngày 08 Lab báo không đạt. Từ ngày 05 đến ngày 08 màn Tồn kho vẫn ghi 500 Kg đó là *Dùng
được*, và máy vẫn tự lấy lô đó khi có người lập phiếu xuất.

Làm xong việc này thì:

- thủ kho nhận hàng xong, hàng chưa kiểm nằm ở cột **Chờ kiểm**, không lẫn vào *Dùng được*;
- Quản lý sản xuất bấm một nút **Đạt** hoặc **Không đạt** cho cả lô, dù lô nằm ở mấy kho;
- máy không tự lấy lô chờ kiểm và lô lỗi;
- tra được một số lô đã vào, ra những phiếu nào.

## 2. Đang đổi gì so với quyết định cũ

Chủ dự án đọc bảng này trước: đồng ý với bản thiết kế nghĩa là đồng ý đổi các dòng ghi **Đổi**.

| Quyết định cũ | Bản này | |
|---|---|---|
| 16/12: bỏ ngăn *Chờ kiểm*, mỗi kho vật lý một ngăn *Dùng được* | Vẫn không có ngăn *Chờ kiểm*. Chờ kiểm là **trạng thái của lô**, hàng nằm yên một chỗ, không phải lập phiếu chuyển | Giữ |
| 16/12: lúc nhận chỉ chọn *Dùng được* hoặc *Lỗi* | Thêm lựa chọn thứ ba *Chờ kiểm*, chỉ hiện khi dòng có số lô | **Đổi** |
| 16/12: màn kho vật lý bỏ cột *Chờ kiểm* | Cột hiện lại khi kho có lô chờ kiểm; không có thì vẫn ẩn | **Đổi** |
| 21/12 số 1: không có cờ theo mã; mã nào cũng ghi được lô | Mã nào cũng vẫn ghi được lô. Thêm ô **Theo dõi lô** ở trang mã, chỉ để biết mã nào cần nhắc và mặc định chờ kiểm | **Đổi** |
| 21/12 số 2: để trống thì để trống, không cảnh báo thiếu lô | Mã bật *Theo dõi lô* mà thiếu số lô, ngày sản xuất hay hạn dùng thì **nhắc, vẫn cho xác nhận**. Mã không bật thì im như cũ | **Đổi** |
| 21/12 số 2: máy không tự đặt số lô | Như cũ | Giữ |
| 21/12 số 8: máy lấy lô có hạn dùng gần nhất | Như cũ, nhưng bỏ qua lô chờ kiểm và lô lỗi | **Đổi** |
| 21/12 mục 11.1: phong tỏa lô xếp *để sau* | Làm ở đây, ở mức máy không tự lấy và có cảnh báo; chưa chặn hẳn | **Đổi** |
| Cảnh báo, không chặn | Như cũ. Câu 9.2 phòng muốn **chặn** khi thiếu lô: để chủ dự án chọn ở mục 11 | Giữ |

Khác với lời phòng ở một điểm: câu 7.4 muốn đổi trạng thái là xong, *không cần lập phiếu điều chuyển kho*. Ở đây người dùng đúng là không lập phiếu nào,
nhưng máy tự lập phiếu *Phát hiện lỗi* phía sau. Không có phiếu thì sổ kho và báo cáo Hàng lỗi, chờ hủy (KB15) không biết hàng đã thành lỗi từ ngày nào.

## 3. Người dùng làm gì

### 3.1. Thủ kho nhận hàng

Hộp *Ghi lần nhận* và phiếu nhập kho. Ví dụ nhận 500 Kg, mã đã bật *Theo dõi lô*:

1. Gõ số lô **L-0512**, ngày sản xuất, hạn dùng như hiện nay.
2. Ô *Tình trạng* có ba lựa chọn: **Chờ kiểm** (chọn sẵn vì mã bật *Theo dõi lô*), *Dùng được*, *Lỗi*. Mã không bật thì chọn sẵn *Dùng được* như cũ.
3. Bấm ghi. Hàng vào đúng kho, chữ dưới dòng: *Lô L-0512 chờ kiểm: chưa tính vào số dùng được.*

| Trường hợp | Máy làm gì |
|---|---|
| Chọn *Chờ kiểm* mà ô số lô trống | Nhắc: *Chưa có số lô nên không giữ chờ kiểm được; hàng sẽ tính là dùng được.* Vẫn cho ghi |
| Mã bật *Theo dõi lô*, thiếu số lô hoặc ngày | Nhắc rõ thiếu ô nào. Vẫn cho ghi, sửa sau ở KB05 hoặc bằng phiếu *Đổi lô, gộp lô* |
| Giao tiếp phần còn lại của lô **đã kiểm đạt** | Lô giữ *Dùng được*. Nhắc: *Lô này đã kiểm đạt, hàng nhận thêm tính là dùng được.* |
| Giao tiếp của lô **đang Lỗi** | Nhắc: *Lô này đang ở trạng thái Lỗi.* Hàng nhận thêm tính vào cột *Lỗi* |
| Chọn *Lỗi* (vỡ, đổ lúc giao) | Như hiện nay: vào ngăn *Lỗi*, không đổi trạng thái của lô |

Phân biệt hai chuyện hay lẫn: **vài kiện hỏng** thì vẫn lập phiếu *Phát hiện lỗi* cho đúng số đó, phần còn lại của lô vẫn dùng được. **Cả lô không đạt** thì
dùng nút *Không đạt* ở mục 3.3.

### 3.2. Lab ghi kết quả

Mở KB05 *Tồn theo lô và hạn dùng*, lọc *Trạng thái lô* = **Chờ kiểm**, bấm dòng để mở hộp *Chi tiết lô*. Ghi ô *Kết quả kiểm*, đính tệp kết quả. Lab
**không** đổi được trạng thái: câu 9.4 ghi Quản lý sản xuất là người quyết.

### 3.3. Quản lý sản xuất quyết

Cùng hộp *Chi tiết lô*. Thay công tắc *Dùng được* hôm nay bằng trạng thái và nút theo tình huống:

| Lô đang là | Nút |
|---|---|
| Chờ kiểm | **Đạt** · **Không đạt** |
| Dùng được | **Chuyển lô sang Lỗi** · *Đưa về chờ kiểm* |
| Lỗi | *Kiểm lại đạt* |

- **Đạt:** lô thành *Dùng được* ngay. Không có phiếu nào, vì hàng không đi đâu.
- **Không đạt** và **Chuyển lô sang Lỗi** là một việc, khác tên cho dễ hiểu. Hộp hỏi lý do (bắt buộc), nhắc đính kết quả kiểm nếu chưa có tệp, và cho xem
  trước: *Lô L-0512 còn 420 Kg: Kho A 300, Kho B 120. Máy sẽ lập 2 phiếu chuyển sang ngăn Lỗi.* Bấm một lần là xong; thủ kho của từng kho nhận chuông.
- **Kiểm lại đạt:** lô thành *Dùng được*. Hàng đã nằm ở ngăn *Lỗi* thì **không tự quay về**, vì trong ngăn đó có thể có cả kiện vỡ thật. Hộp chỉ ra các phiếu
  máy đã lập để hủy, hoặc lập phiếu *Xử lý xong* cho đúng số còn tốt. Người hủy phải **khác** người đã bấm *Không đạt* (luật bốn mắt đang có), thường là Quản
  lý kho; hộp ghi rõ câu này để người bấm nhầm biết phải nhờ ai.

Phần nào máy chưa chuyển được (kho không có ngăn *Lỗi*, hàng đang trên đường, phiếu bị một luật khác chặn) thì lô **vẫn thành Lỗi**, hộp ghi *Còn 120 Kg ở Kho
B chưa vào ngăn Lỗi: kho này chưa có ngăn Lỗi* và có nút **Chuyển phần còn lại**.

### 3.4. Người lập phiếu xuất

Không phải làm gì thêm: máy tự bỏ qua lô chờ kiểm và lô lỗi. Hộp chọn lô vẫn liệt kê chúng ở **cuối**, có nhãn *Chờ kiểm*, *Lỗi*. Chọn tay thì được, kèm cảnh
báo lúc xác nhận. Lý do không chặn: lấy mẫu gửi Lab và trả nhà cung cấp đều phải xuất đúng lô đó.

### 3.5. Tra một số lô

Thêm ô lọc **Số lô** ở KB02 *Sổ giao dịch* và KB05. Gõ *L-0512* ra mọi phiếu của lô: nhận 500, xuất 80, chuyển sang lỗi 420, còn 0. Đây chưa phải tra ngược từ
thành phẩm về nguyên liệu; việc đó cần lệnh sản xuất.

## 4. Số tồn hiện ra sao

Ví dụ một mã nguyên liệu ở Kho A: lô L-1101 còn 300 Kg đã kiểm đạt, lô L-0512 mới về 500 Kg chờ kiểm.

| Lúc | Dùng được | Chờ kiểm | Lỗi | Tổng |
|---|---:|---:|---:|---:|
| Hôm nay, chưa làm việc này | 800 | 0 | 0 | 800 |
| Sau khi làm, ngày 05 | 300 | 500 | 0 | 800 |
| Ngày 08 bấm *Đạt* | 800 | 0 | 0 | 800 |
| Hoặc ngày 08 bấm *Không đạt* | 300 | 0 | 500 | 800 |

- Tổng và giá trị tồn không đổi khi đổi trạng thái; chỉ cột thay đổi.
- *Cần đặt thêm* (KB06) và số mã thiếu tính theo *Dùng được*, nên lô chờ kiểm **làm mã hiện thiếu**. Đúng ý câu 9.4, nhưng người đặt hàng dễ đặt trùng. Vì
  vậy dòng thiếu có thêm chữ *đang chờ kiểm 500*.
- Hàng đang vận chuyển, hàng giữ hộ, hàng chờ hủy giữ cột như cũ, không xét trạng thái lô.

## 5. Máy lấy lô khi xuất

Vẫn kho ví dụ ở mục 4 (300 Kg dùng được, 500 Kg chờ kiểm):

| Phiếu xuất | Máy làm |
|---|---|
| 200 Kg | Lấy 200 của L-1101 |
| 350 Kg | Lấy 300 của L-1101, thiếu 50. Luật 7 (không cho tồn âm) chặn như cũ, thêm câu: *Còn 500 Kg ở lô L-0512 đang chờ kiểm.* |
| 350 Kg, người lập tự tách 50 Kg và chọn L-0512 | Cho xác nhận, có cảnh báo luật 14: *Lô L-0512 đang chờ kiểm* |
| Quét seri của một thùng thuộc L-0512 | Giữ đúng lô của seri, vì người ta đang cầm thùng đó; cảnh báo như trên |

Phiếu nháp lập hôm trước, máy đã chọn L-1101, hôm nay lô đó bị chuyển Lỗi: lúc xác nhận máy chọn lại lô khác. Lô do **người** chọn thì không đổi, chỉ cảnh báo.

**Chỉ né khi lấy hàng từ ngăn *Dùng được*.** Phiếu lấy từ ngăn *Lỗi* hay *Chờ hủy* (trả nhà cung cấp, xuất hủy) thì hàng ở đó vốn là lô lỗi; né nữa thì không
xuất được gì.

## 6. Cách làm trong mã

### 6.1. Dữ liệu

`tab_stock_lot` thêm cột `qc_status` SMALLINT, không trống, mặc định 1. Giá trị dùng lại số của `StockCondition` cho khỏi thêm bộ mã mới: **1** Dùng được, **2**
Lỗi, **4** Chờ kiểm.

- `is_usable` bỏ hẳn khỏi bảng, không giữ hai nơi cùng nói một chuyện. API vẫn trả `is_usable` tính từ `qc_status` cho tới khi giao diện thôi dùng.
- Migration: lô nào `is_usable` đang tắt thì thành **Chờ kiểm**, không thành Lỗi, vì chưa ai quyết là lỗi và chưa có phiếu.
- Không đụng khóa dòng tồn, không ghi gì vào `tab_stock_balance`. Trạng thái nằm trên lô nên áp cho **mọi kho và mọi công ty** đang giữ lô đó.
- Không thêm bảng lịch sử kiểm: ai đổi, lúc nào, lý do gì đọc từ nhật ký (`record(..., "stock_lot", ...)` đã có).

### 6.2. Chỗ đụng

| Tệp | Việc |
|---|---|
| `stock/warehouse_tree.py`, `balance_bucket` | Thêm tham số trạng thái lô. Chỉ khi kết quả là *Dùng được* và không phải kho Đang vận chuyển thì: Chờ kiểm → cột *Chờ kiểm*, Lỗi → cột *Lỗi* |
| `stock/stock_matrix.py` (:436, :464, :704, :842, :1046), `report_controller.py:257`, `item_serials.py:59` | Truyền trạng thái lô. Mỗi lần đọc nạp **một lần** danh sách lô khác *Dùng được* (ít dòng) rồi tra trong bộ nhớ, không nối bảng từng dòng |
| `stock_matrix.site_rows` | Ô số theo ngăn (`cells`) cộng theo id ngăn nên lô chờ kiểm vẫn lọt vào cột *Tồn*. Cột đó phải lấy `qty[USABLE]` |
| `report_service.py`, `_line_bucket`, KB15, KB16 | `_line_bucket` là bản chép thứ hai của luật ngăn, phải đổi cùng. KB15 đang chọn dòng theo loại ngăn (:1201), đổi sang chọn theo cột để khớp Kho tổng |
| `lot_service.py`, `lot_pick_order` và `pick_order_sql` | Lô chờ kiểm, lô lỗi xếp cuối cùng, sau cả lô hết hạn. Đổi **cả hai hàm** |
| `lot_service.py`, `_LotStock.take` | Bỏ qua lô bị giữ khi ngăn đi là *Dùng được*. Lọc ở đây, **không** lọc ở `ordered`: hàm `free` của đường seri cần thấy đủ lô |
| `lot_service.py`, `fill_lots_by_expiry` nhánh thiếu hàng | **Bẫy:** khi không lấy được phần nào, nhánh này gán `ordered[0].lot_id`. Nếu ngăn chỉ còn lô bị giữ thì chính lô đó được gán, đủ số, và phiếu lọt qua. Phải để dòng không lô |
| `lot_service.py`, `fill_lots_by_serial` nhánh `ordered[0]` | Cùng bẫy: chỉ dùng lô theo seri, không rơi về lô bị giữ |
| `lot_service.py`, `refresh_auto_lots` | Hôm nay chỉ chia lại khi lô thiếu hàng; thêm điều kiện lô máy chọn vừa bị giữ |
| `posting_service.py:605` | Câu luật 7 kể thêm số đang ở lô chờ kiểm, lô lỗi |
| `rules.py`, luật 14 | Câu theo trạng thái. Áp thêm cho phiếu **chuyển kho** thường. Miễn khi ngăn đi là *Lỗi*, *Chờ hủy*, và cho loại *Phát hiện lỗi*, *Chuyển chờ hủy* |
| `rules.py`, luật mới 44 | Nhắc thiếu số lô, ngày sản xuất, hạn dùng: phiếu nhập, mã bật *Theo dõi lô*; miễn phiếu hủy và phiếu nhập tồn ban đầu |
| `goods_receipt/receiving_schema.py`, `receiving_service.py:917-932` | `ReceiptLotIn` thêm trạng thái muốn đặt. **Không** dùng `condition = 4` có sẵn: giá trị đó đi theo ngăn và sẽ bị xếp thành *Dùng được* |
| `ensure_lots` | Nhận trạng thái cho lô **mới tạo**; lô đã có thì giữ nguyên trạng thái. Lô tạo từ phiếu nháp rồi bỏ nháp vẫn còn đó, không có tồn nên không ảnh hưởng số nào |
| `report_service.py`, KB02 và KB05 | Ô lọc *Số lô*. Ở KB02 phải lọc trong `keys` để số đầu kỳ cũng lọc theo; lọc sau như ô *Số phiếu* thì *Tồn sau giao dịch* vẫn đúng nhưng đọc thừa cả sổ |
| `assistant/tools/stock_draft_tool.py:492` | Đang **bỏ số lô** nếu mã không bật *Theo dõi lô*, trái quyết định 21/12 số 1. Sửa: luôn giữ số lô |
| `assistant/tools/stock_tool.py` | Trả trạng thái lô, để Trợ lý không nói lô chờ kiểm là dùng được |
| Giao diện | `stock-lot-dialog.tsx`, `stock-lot-picker.tsx`, `receipt-lots-editor.tsx`, `receipt-record-dialog.tsx`, `site-stock-panel.tsx`, trang sửa mã (ô *Theo dõi lô*). Hộp `qc-done-dialog.tsx` và công tắc `qcDone` viết cho ngăn *Chờ kiểm* cũ: gỡ |

### 6.3. Đường đổi trạng thái

`POST /api/stock/lots/{id}/qc-status` nhận trạng thái mới và lý do. Chạy hai bước:

1. **Đổi trạng thái trước**, khóa dòng lô, ghi nhật ký, commit. Từ lúc này máy hết tự lấy lô.
2. Nếu là *Lỗi*: với mỗi công ty và mỗi ngăn *Dùng được* còn lô, lập một phiếu chuyển loại *Phát hiện lỗi*, kiểu `TO_DEFECT`, ghi chú là lý do, rồi xác nhận
   bằng `post_stock_doc`. Mỗi phiếu một giao dịch. Phiếu nào không được thì ghi lại lý do và làm tiếp phiếu sau.

Vì sao không gộp thành một giao dịch: một kho thiếu ngăn *Lỗi* mà hỏng cả lượt thì lô lỗi lại tiếp tục được xuất ở mọi kho khác. Bấm lại là an toàn: máy chỉ
chuyển phần còn ở ngăn *Dùng được*, bấm lần hai mà hết rồi thì không lập phiếu nào.

Phiếu ghi người bấm là người lập và **không** đánh dấu phiếu máy (`is_auto`), vì phiếu máy không hủy tay được, còn phiếu này phải hủy được khi bấm nhầm. Hệ quả:
`four_eyes_cancel_error` không cho chính người bấm hủy, giữ nguyên, không miễn. Luồng duyệt đi như phiếu *Phát hiện lỗi* lập tay.

`GET /api/stock/lots/{id}` trả thêm lô đang ở những kho nào, bao nhiêu, phần nào chưa vào ngăn *Lỗi*, để hộp xem trước. Đính tệp cho lô phải khai `stock_lot` ở
`file_registry.py`, `entity_models.py`, `attachment_scope.py`; phạm vi theo công ty đang giữ lô như `_check_lot_scope`.

## 7. Quyền

Thêm khóa quyền `stock_lot`, tách khỏi `stock.write` (đang gồm sửa số lô, sửa ngày). Không dùng `stock.approve`: quyền đó đang mở việc ghi phiếu lùi ngày.

| Vai | Xem lô | Ghi kết quả, đính tệp (`stock_lot.write`) | Đổi trạng thái (`stock_lot.approve`) |
|---|---|---|---|
| Thủ kho | Có, trong phạm vi hiện nay | Không | Không, trừ chọn trạng thái ban đầu lúc nhận lô mới |
| Kế toán kho | Có | Không | Không |
| Lab (vai mới) | Có, không thấy giá | Có | Không |
| Quản lý sản xuất (vai mới, hoặc gán kèm) | Có, không thấy giá | Có | Có |
| Quản lý kho | Có | Có | Có, để có người thay khi Quản lý sản xuất vắng |

- Người đổi trạng thái không cần là thủ kho của kho đang giữ lô: quyết định thuộc về chất lượng, thủ kho nhận chuông để dời hàng thật. Đây là điểm **nới** so
  với phiếu *Phát hiện lỗi* lập tay, người rà xem kỹ.
- Lô nằm ở hai công ty mà người bấm chỉ có phạm vi một công ty thì bị từ chối như khi sửa lô hôm nay. Vai Quản lý sản xuất và Lab nên gán phạm vi mọi công ty.

## 8. Dữ liệu đang có

Đếm trên dev ngày 25/12/2026, chỉ đọc. Prod chưa có sổ kho mới.

| Mục | Số | Ý nghĩa |
|---|---:|---|
| Lô đã tạo | 12 | Phần lớn là dữ liệu demo; đổi cấu trúc lúc này rẻ |
| Lô đang tắt *Dùng được* | 0 | Chuyển cột không mất thông tin nào |
| Lô thiếu hạn dùng | 7 trên 12 | Để tự do thì hơn nửa số lô không có hạn dùng |
| Lô thiếu ngày sản xuất | 9 trên 12 | Như trên |
| Lô còn tồn | 8 | Mỗi lô chỉ ở một kho của một công ty |
| Dòng tồn còn hàng, có số lô | 8 trên 65 | 57 dòng còn lại không lô nên không giữ chờ kiểm được |
| Mã bật *Theo dõi lô* | 0 trên 6.815 | Phải bật theo loại mã, không bật tay từng mã |
| Mã có sẵn số ngày hạn dùng | 0 trên 6.815 | Máy chưa tự tính được hạn dùng từ ngày sản xuất; người nhận phải gõ |
| Kho vật lý còn ngăn *Chờ kiểm* | 1 trên 22 | Ngăn cũ này giữ cách chạy cũ |

Mã theo loại mã: vật tư bao bì 6.419, nguyên liệu 382, chưa phân loại 14, **bán thành phẩm 0, thành phẩm 0**. Rút ra:

- Bật *Theo dõi lô* lúc này chỉ chạm **382 mã nguyên liệu**. Hàng ngày nhận chai, nhãn, thùng không ai bị nhắc gì thêm.
- Bán thành phẩm, thành phẩm có mã rồi mới bật; quy tắc *mã mới bật sẵn* lo phần đó.
- Muốn đỡ gõ hạn dùng thì phòng cho số ngày hạn dùng của 382 mã; ô này ở trang mã đã có, đang trống hết.
- Một lần bấm *Không đạt* hôm nay chỉ ra một phiếu. Vẫn giữ cách lập nhiều phiếu ở mục 6.3, vì lô chuyển kho một phần là nằm ở hai kho ngay.

Cách bật và dữ liệu cũ:

- **Bật cờ:** một script bật theo loại mã Nguyên liệu, Bán thành phẩm, Thành phẩm, chạy thử in danh sách trước. Mã mới thuộc ba loại đó thì bật sẵn. Vật tư bao
  bì không bật (vòng 1 phòng ghi không theo lô).
- **Tồn đầu kỳ:** lô nạp từ tệp là *Dùng được*. Không bắt kiểm lại hàng đang dùng.
- **Hàng không có số lô:** không giữ chờ kiểm được, luôn tính theo ngăn như cũ.

## 9. Chia đợt

| Đợt | Nội dung | Cần chủ dự án gật |
|---|---|---|
| 1 | Ô lọc *Số lô* ở KB02, KB05; Trợ lý thôi bỏ số lô; máy né lô đang tắt *Dùng được* | Hai việc đầu: không. Né lô: có, vì đổi quyết định 21/12 số 8 |
| 2 | Cột trạng thái, *Chuyển lô sang Lỗi*, *Đạt*, *Không đạt*, cột *Chờ kiểm*, quyền, đính tệp | Có |
| 3 | Ô *Theo dõi lô*, bật theo loại mã, nhắc thiếu lô, chọn sẵn *Chờ kiểm* lúc nhận | Có, và chỉ bật khi đã biết số lô lấy từ đâu |

Nếu chủ dự án chọn **phương án A** của tài liệu 30 (giữ như nay): làm đợt 1 và riêng phần *Chuyển lô sang Lỗi* của đợt 2, bỏ phần còn lại.

## 10. Bài kiểm viết trước

- Tồn: bốn dòng của bảng mục 4 ở Kho tổng, màn kho vật lý, KB06, KB15, KB16 và tab Tồn kho của mã; các màn ra cùng một số.
- Máy lấy lô: bốn dòng của bảng mục 5. Riêng ca **ngăn chỉ còn lô chờ kiểm** thì dòng không được gán lô đó.
- Hộp chọn lô (`order=expiry`) và máy cho cùng thứ tự, có đủ lô còn hạn, không hạn, hết hạn, chờ kiểm, lỗi.
- Xuất trả nhà cung cấp từ ngăn *Lỗi*: máy vẫn lấy được lô lỗi.
- Không đạt: lô ở hai kho, một kho không có ngăn *Lỗi* thì một phiếu được lập, phần kia báo còn; bấm lại không lập phiếu trùng; hai người bấm cùng lúc chỉ ra
  một bộ phiếu; người khác hủy phiếu thì số quay về, người bấm tự hủy thì bị từ chối kèm lý do.
- Nhận hàng: lô mới thành *Chờ kiểm*; nhận tiếp lô đã đạt không kéo lô về chờ kiểm; thiếu lô chỉ nhắc.
- Quyền: Lab ghi được kết quả, bấm *Đạt* bị 403; người chỉ có một công ty không đổi được lô nằm ở hai công ty.
- KB02 lọc *Số lô*: đầu kỳ, từng dòng và *Tồn sau giao dịch* khớp phép cộng tay.
- Migration: lô `is_usable` tắt thành *Chờ kiểm*; chạy lùi được.

## 11. Chủ dự án cần quyết

| Số | Câu | Bản này đang viết theo | Lựa chọn khác |
|---|---|---|---|
| 1 | Mã bật *Theo dõi lô* mà thiếu số lô, ngày sản xuất, hạn dùng | **Nhắc**, vẫn cho xác nhận (phương án C) | **Chặn** (phương án B, đúng lời phòng ở câu 9.2). Đổi luật 44 từ nhắc sang chặn, còn lại giữ nguyên |
| 2 | Người lập phiếu tự chọn lô *Chờ kiểm* để xuất cho sản xuất | **Cảnh báo**, vẫn cho | Chặn riêng loại xuất cho sản xuất; vẫn cho lấy mẫu và trả nhà cung cấp |
| 3 | Thủ kho đổi *Chờ kiểm* thành *Dùng được* ngay lúc nhận | **Cho**, có ghi nhật ký | Chỉ Quản lý sản xuất được chọn *Dùng được* cho mã theo dõi lô |

Tài liệu 30 nghiêng về phương án B, bản này viết theo C. Lý do: chặn hay nhắc chỉ khác một chỗ trong mã, còn câu *số lô lấy từ đâu* phòng chưa trả lời. Bắt đầu
bằng nhắc, xem tháng đầu thiếu bao nhiêu rồi mới bật chặn thì đỡ cảnh người nhận gõ đại một số lô cho qua.

Còn thiếu từ phòng, không cần chủ dự án quyết: số lô lấy ở đâu (nhãn nhà cung cấp hay kho tự đặt) và những ai dùng vai Lab, Quản lý sản xuất trên ERP.

## 12. Không làm đợt này

- Tra ngược lô thành phẩm về lô nguyên liệu: cần lệnh sản xuất.
- Phiếu kiểm nghiệm nhiều chỉ tiêu, hàm lượng, tỷ trọng theo lô: tạm dùng ô *Kết quả kiểm* và tệp đính kèm.
- Tách một lô thành phần đạt và phần không đạt: dùng phiếu *Phát hiện lỗi* cho phần hỏng, hoặc *Đổi lô, gộp lô* để tách số lô.
- Chặn xuất hàng hết hạn: đã chốt chỉ cảnh báo.
- Màn riêng cho Lab: dùng KB05 lọc *Chờ kiểm*; đông việc rồi mới tính.
