# 08. Lô, hạn dùng và số seri

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 21/12/2026 | NSU209 (Agent 5, A1 Điều phối giao) | Hiệu lực để lập trình. Theo hai quyết định của chủ dự án ngày 21/12 (mục 10) và [biên bản rà](../kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md). Máy tự chọn lô khi xuất là luật **tạm**, chờ phòng Sản xuất trả lời câu 9.1 vòng 3 | bao-CR-810 |

Tệp này là **thiết kế**; cụm lô phần máy chủ (cột `lot_source`, `lot_service.py`, ba đường `/lots`, nhận hàng ĐMH nhiều lô ở mục 5) đã lập trình 21/12/2026, các cụm còn lại theo [plan](../plans/261221-lo-han-dung-so-seri/plan.md). Lô, hạn dùng và số seri làm trong **một đợt**.

Tệp đi cùng:
- [01 cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md): mục 4.3 bảng lô (dòng *Phiếu xuất* đã sửa theo bản 0.4); luật 6, 7, 10, 14.
- [05 màn hình](05-man-hinh.md)
- [06 thiết kế phần mềm](06-thiet-ke-phan-mem.md): quyền
- [07 dữ liệu ban đầu](07-du-lieu-ban-dau-va-trien-khai.md)
- [kế hoạch](../plans/261221-lo-han-dung-so-seri/plan.md)

Từ ngữ theo [00](00-giai-thich-tu-ngu.md) (*ngăn*, *tình trạng hàng*). Mã hàng, nhà cung cấp, số seri, đơn giá trong tệp đều là
số ví dụ.

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng: đã có gì, thiếu gì](#2-hiện-trạng-đã-có-gì-thiếu-gì)
3. [Người dùng làm gì](#3-người-dùng-làm-gì)
4. [Lô: dữ liệu và đường API](#4-lô-dữ-liệu-và-đường-api)
5. [Nhận hàng ĐMH nhiều lô](#5-nhận-hàng-đmh-nhiều-lô)
6. [Số seri: dữ liệu, ghi sổ, khóa](#6-số-seri-dữ-liệu-ghi-sổ-khóa)
7. [Luật, quyền, giới hạn dữ liệu vào](#7-luật-quyền-giới-hạn-dữ-liệu-vào)
8. [Chỗ đụng trong mã nguồn](#8-chỗ-đụng-trong-mã-nguồn)
9. [Bài kiểm viết trước](#9-bài-kiểm-viết-trước)
10. [Quyết định của chủ dự án](#10-quyết-định-của-chủ-dự-án)
11. [Để sau, điểm tự quyết](#11-để-sau-điểm-tự-quyết)
12. [Thay đổi](#12-thay-đổi)

## 1. Mục đích

Chủ dự án chốt: lô, hạn dùng và số seri là phần làm **đầu tiên** trong nhóm chức năng Kho còn thiếu. Ngày 21/12 chốt thêm: **mã
hàng nào cũng có thể có lô và seri; không có thì thôi; chưa cần ràng buộc** (mục 10). Làm xong thì:

1. Lúc nhận hàng, thủ kho **gõ được** số lô, ngày sản xuất, hạn dùng, số seri **cho mọi mã**. Ô nào cũng tùy chọn. Mã có khai
   số ngày hạn dùng thì hạn dùng tự điền (NT-59).
2. Cùng một mã nhập hai lô giá khác nhau thì **mỗi lô giữ giá riêng** (NT-60). KB05 *Tồn theo lô và hạn dùng* có số thật (NT-72).
3. Lúc xuất, dòng không chọn lô thì **máy tự lấy lô hạn dùng gần nhất**, ghi rõ *máy chọn*; người xuất đổi được (mục 4.1, luật
   tạm). Ô Lô gợi ý các lô còn tồn, hạn gần trước, kèm số tồn và hạn dùng.
4. Tra được một số seri **đang ở kho nào, đã xuất cho ai, ngày nào**.
5. Không ai bị hỏi thêm, không câu cảnh báo nào vì thiếu lô hay thiếu seri.

## 2. Hiện trạng: đã có gì, thiếu gì

| Phần | Đã có (erp-v2 ngày 21/12/2026) | Thiếu |
|---|---|---|
| Bảng lô | `tab_stock_lot` (`stock/model.py:57-76`): mã, số lô, nơi làm ra (`supplier_id`), ngày sản xuất, hạn dùng, số CAS, ghi chú Lab, cờ *dùng được*. Khóa không trùng: mã, số lô, nơi làm ra | Không có đường API hay màn nào **tạo** lô |
| Sổ, dòng tồn | `lot_id` trên dòng phiếu, sổ cái, dòng tồn; `to_lot_id` cho dòng chuyển. Khóa dòng tồn có `lot_key`, nên **giá bình quân đã tách theo lô**. Đi đường, kiểm kê, phiếu hủy đã chép lô | Ô Lô trên dòng phiếu chỉ đọc |
| Mã hàng | `Product.shelf_life_days` (số ngày hạn dùng); `/api/products` đã trả | Đã có ô **Số ngày hạn dùng** sửa được ở màn sản phẩm v2 (3119dfd19, quyền `product.write`). Ô trống hoặc 0 đều nghĩa là không tự tính hạn (`lot_service.expiry_from` chỉ cộng khi số lớn hơn 0) |
| Luật | Luật 6 chặn lô không thuộc mã. Luật 10 cho đổi lô khi chuyển theo loại *Đổi lô, gộp lô* (`DOI_LO`). Luật 14 cảnh báo xuất lô quá hạn | |
| Nhận hàng ĐMH | `ReceiptIn`, `record_receipt`; một lần nhận là một phiếu một dòng | Chưa có ô lô. Ba chỗ của màn giả định một phiếu một dòng (mục 5) |
| Nạp tồn đầu kỳ | Mẫu B ở tệp 07 có cột số lô, ngày sản xuất, hạn dùng | `OpeningRow` không có cột lô (`opening_import.py:39-47`) |
| Báo cáo | KB05 (`report_service.build_lots`) | |
| Số seri | Không có gì | Toàn bộ |

`Product.track_lot` có trong bảng nhưng phần Kho **không dùng** (mục 10, quyết định 1).

## 3. Người dùng làm gì

Ví dụ xuyên suốt (số giả):

| Mã | Mô tả |
|---|---|
| NL0001 | Bột nguyên liệu, đơn vị kg, *Số ngày hạn dùng* 730 |
| TP0001 | Chai thành phẩm 500 ml, chưa khai số ngày hạn dùng |
| TB0001 | Máy bơm định lượng, đơn vị cái |

### 3.1 Nhận hàng theo ĐMH

Hộp *Ghi lần nhận* có thêm khối **Lô và seri**, đóng sẵn, bấm *Thêm lô / seri* mới mở. Ai không dùng thì hộp như bây giờ.

| Ô | Thủ kho gõ | Máy làm |
|---|---|---|
| Số lô | `A2612-07` | Gõ tới đâu gợi ý lô đã có của mã tới đó; chọn lô cũ thì điền sẵn hai ngày |
| Ngày sản xuất | 05/12/2026 | |
| Hạn dùng | để trống | Mã có số ngày hạn dùng thì tự điền **05/12/2028** (05/12/2026 + 730 ngày), kèm dòng nhỏ *tính từ ngày sản xuất + 730 ngày*. Sửa tay được. Không có ngày sản xuất thì để trống, không đoán |
| Số lượng của lô | 1.000 | Theo **đơn vị ĐMH** như ô số lượng; mặc định bằng số lượng lần nhận |
| Số seri | dán, quét hoặc dải số (3.6) | Đếm *Đã có 5 seri*. Không bắt khớp số lượng |

- Hạn dùng trước ngày sản xuất: ô hạn dùng viền đỏ nhạt, dòng nhỏ *Hạn dùng trước ngày sản xuất*. Chỉ là chữ nhắc, không phải
  cảnh báo phải bấm, không chặn lưu. **Chủ dự án chốt 21/12/2026 (quyết định 9): tạm thời chỉ nhắc, không chặn**; muốn chặn thì
  đổi `lotErrors` / `lotRowHint` ở `frontend-v2/src/modules/inventory/utils/receipt-lots.ts` và sửa dòng này.
- **Một lần nhận có hai lô:** xe giao 1.000 kg, 600 kg lô A2612-07 và 400 kg lô A2612-09.
  - Bấm *Thêm lô*; dưới hai khối ghi *Cộng 1.000 / 1.000 kg*.
  - Tổng các lô **không vượt** số lượng lần nhận (đây là kiểm ô nhập, không phải ràng buộc lô).
  - Phần chưa gán lô là dòng không lô, như hiện nay.
- **Để trống hết:** lần nhận ghi một dòng không lô, đúng như bây giờ. Máy **không** tự đặt số lô.

Danh sách lần nhận vẫn **một dòng mỗi lần nhận**; dưới số lượng ghi các lô (*600 lô A2612-07, 400 lô A2612-09*). Mỗi lần nhận có
một nút *Hủy* và một nút *Sửa số nhận*; lần nhận hai lô thì hộp *Sửa số nhận* có một ô số cho từng lô (mục 5).

Kết quả với NT-60:

| Lần nhận | Lô | Số | Đơn giá | Giá trị dòng tồn |
|---|---|---|---|---|
| Thứ nhất | A2612-07 | 100 kg | 2.000 | 200.000 |
| Thứ hai | A2612-09 | 100 kg | 2.300 | 230.000 |

Xuất 30 kg lô A2612-07 thì giá vốn là 30 × 2.000 = 60.000, không phải giá bình quân 2.150.

### 3.2 Phiếu nhập tay

- Cột **Lô** trên dòng phiếu (đang chỉ đọc) trở thành ô sửa được cho **mọi dòng**, ở cột ẩn khi bảng hẹp như hiện nay.
- Bấm ô mở hộp nhỏ: số lô, ngày sản xuất, hạn dùng, số seri. Gõ số lô mới thì máy tạo lô ngay (tìm hoặc tạo, mục 4).
- Nơi làm ra lô lấy từ ô đối tác của phiếu nếu có.

### 3.3 Phiếu xuất, phiếu chuyển

Thủ kho chọn mã TP0001, gõ 250 chai, **không chọn lô**, bấm **Lưu**. Ngăn đi đang có:

| Lô | Hạn dùng | Còn | Máy lấy |
|---|---|---|---|
| B0910 | 10/01/2027 (còn 20 ngày) | 120 | 120 |
| B1015 | 15/06/2027 | 300 | 130 |
| B1120 | 20/11/2027 | 300 | 0 |
| (không lô) | | 40 | 0 |
| B0503 | 03/05/2026 (đã hết hạn) | 10 | 0 |

Phiếu còn hai dòng: 120 chai lô B0910 và 130 chai lô B1015. Ô Lô của hai dòng ghi nhãn *máy chọn*, dưới bảng có câu *Máy lấy lô có
hạn dùng gần nhất trước; bấm ô Lô để đổi*.

- **Thứ tự máy lấy:** lô còn hạn, hạn gần trước; rồi lô không có hạn (lô cũ trước); rồi dòng không lô; lô hết hạn cuối cùng. Hộp
  gợi ý khi bấm ô Lô xếp cùng thứ tự đó, mỗi dòng gồm số lô, hạn dùng, còn bao nhiêu ngày, số còn; lô hết hạn chữ đỏ.
- **Đổi lô:** chọn lô khác trong hộp, dòng thành *người chọn*, máy không đụng nữa. Chọn *Không lô* cũng là người chọn.
- **Đủ tồn mà phải lấy từ hai lô:** máy **tách thành hai dòng**, mỗi dòng một lô (lý do ở mục 4.1).
- **Tổng tồn của ngăn không đủ:** máy lấy hết các lô, phần thiếu dồn vào dòng cuối; luật 7 *Không đủ tồn* chặn như mọi lần thiếu
  tồn. Tổng đủ thì luật 7 không chặn vì máy đã chia đúng số còn từng lô.
- **Mã không có lô nào ở ngăn đó:** dòng giữ không lô, như hiện nay.
- **Lô máy lấy đã hết hạn** (chỉ khi các lô khác không đủ): xác nhận được, kèm cảnh báo luật 14 đang có.
- **Phiếu chuyển thường không đổi lô:** ô *Lô nhận* điền bằng lô đi. Chỉ loại **Đổi lô, gộp lô** mới đổi lô. Loại này dùng để gán
  lô cho tồn không lô, gộp hai lô, đổi lô gõ nhầm. Giá trị giữ nguyên, không sinh giá 0.
- **Người không có quyền xem tồn** (`stock.read`): hộp gợi ý chỉ hiện số lô và hạn dùng, không hiện số còn. Việc máy tách dòng vẫn
  để lộ số còn của lô (dòng 120 cho biết lô B0910 còn đúng 120). Chấp nhận, ghi là giới hạn đã biết.

### 3.4 Kiểm kê

- Màn đếm có cột Lô khi có ít nhất một dòng có lô. Mỗi lô một dòng *số sổ / số đếm* (`count_service` đã đếm theo lô).
- Đếm thấy lô lạ: bấm *Thêm dòng*, chọn hoặc gõ lô như 3.2. Số sổ 0, chênh lệch là số đếm.
- Đơn giá dòng lô lạ: máy điền sẵn **giá bình quân của mã ở các dòng tồn khác cùng ngăn**. Người có `stock_value.read` thấy và
  sửa được. Như vậy dòng tồn lô mới không mang giá trị 0.

### 3.5 Xem và sửa lô: dùng KB05

Không thêm mục menu. KB05 thêm hai lọc: *Chưa có hạn dùng* và *Gồm hàng không lô* (tắt sẵn; bật thì hiện dòng tồn không lô bằng
nối ngoài).

Bấm dòng mở **chi tiết lô**: sửa số lô, ngày sản xuất, hạn dùng, nơi làm ra, ghi chú Lab, bật tắt *Dùng được*. Mỗi lần sửa ghi
nhật ký thao tác. Đổi số lô thành số đã có (cùng mã, cùng nơi làm ra) thì báo *Lô A2612-07 đã có; gộp bằng phiếu Đổi lô, gộp
lô*, kèm nút mở phiếu chuyển điền sẵn.

### 3.6 Số seri

**Nhập.** Ô *Số seri* có trên dòng phiếu nhập, dòng nhận hàng ĐMH, dòng điều chỉnh tăng. Ba cách nhập, dùng lẫn được:

| Cách | Người dùng làm | Ví dụ |
|---|---|---|
| Dán danh sách | Dán cột seri từ Excel; mỗi dòng một số (dấu phẩy, chấm phẩy, tab cũng được; không có dấu nào thì tách theo khoảng trắng) | 5 dòng `SN-24001` đến `SN-24005` |
| Quét mã vạch | Con trỏ ở ô quét; mỗi lần quét (súng gõ số rồi Enter) thêm một dòng | Quét 5 tem |
| Dải số | Gõ số đầu, số cuối; máy sinh dãy, giữ phần chữ và số chữ số | `SN-24001` đến `SN-24005` sinh 5 số |

Đầu hộp đếm *Đã có 5 seri*. Seri trùng trong danh sách gạch vàng kèm chữ *trùng*; seri đang nằm trong một kho ghi *đang ở Kho
cảng*. Cả hai chỉ là nhắc, vẫn lưu được.

**Xuất, chuyển.** Ô *Số seri* trên dòng mở hộp liệt kê seri đang ở đúng ngăn, tình trạng hàng, lô của dòng; tích chọn hoặc quét.
Quét seri đang ở kho khác thì lúc xác nhận có cảnh báo *SN-24003 theo sổ seri đang ở Kho cảng* (luật 42), vẫn xác nhận được.

**Tra.** Màn **Số seri** (menu Kho, nhóm tra cứu): gõ `SN-24003` hoặc đầu số `SN-240`:

| Seri | Mã | Lô | Đang ở | Lần đi gần nhất |
|---|---|---|---|---|
| SN-24003 | TB0001 | | Đã xuất | PX00031 ngày 18/12/2026, xuất cho *Đại lý X* |

Bấm dòng mở lịch sử: mọi phiếu đã xác nhận có seri này, ngày, kho đi, kho đến, đối tác, người lập.

**Sổ seri là sổ ghi theo phiếu, không phải ràng buộc.** Hàng đi bằng phiếu không ghi seri (ghi nhận nội bộ, chuyển hủy, phiếu
quên gõ seri) thì sổ seri không biết. Màn tra hiện *Theo phiếu gần nhất có ghi seri*; thủ kho gõ seri ở phiếu sau là sổ tự đúng.

### 3.7 Nạp tồn đầu kỳ

Mẫu B (tệp 07) thêm cột **số seri** cạnh ba cột lô đã có. Mỗi ô có thể ghi nhiều số cách nhau bằng dấu phẩy, hoặc một dải
`SN-24001..SN-24005`. Script đọc cả bốn cột; dòng trống thì nạp như hiện nay.

## 4. Lô: dữ liệu và đường API

**Bảng:** `tab_stock_lot` giữ nguyên. `tab_stock_doc_line` thêm cột `lot_source` SMALLINT, mặc định 0, enum `LotSource` ở
`app/core/stock_codes.py`: 0 chưa chọn · 1 người chọn (kể cả chọn *không lô*) · 2 máy chọn. Cột trả ra màn để hiện nhãn *máy chọn*.

### 4.1 Máy chọn lô khi xuất (luật tạm)

Chủ dự án chốt 21/12 (mục 10, quyết định 8): luật **tạm**, chờ phòng Sản xuất trả lời câu 9.1
[vòng 3](../../san-xuat/chuc-nang/cau-hoi/05-cau-hoi-vong-3.md). Phòng trả lời khác thì chỉ đổi **một chỗ**: mọi luật chọn lô nằm
trong `stock/lot_service.py`. Hàm `lot_pick_order` giữ thứ tự, hàm `fill_lots_by_expiry` giữ phạm vi và cách chia. Không nơi nào
khác tự xếp lô.

| | |
|---|---|
| **Gọi ở đâu** | **Cuối** `create_doc` và `update_doc` (`stock/doc_service.py`): sau `apply_reason_bins`, `route_via_transit`, `apply_sub_conditions`, `apply_transfer_kind`, trước `_refresh_counts`. Lúc này kho của phiếu đã là **ngăn đi** và tình trạng hàng đã đúng; gọi sớm hơn thì kho còn là kho vật lý, hỏi tồn theo lô ra 0 (biên bản rà C1) |
| **Gọi lại lúc xác nhận** | Đường xác nhận (`stock/controller.py`, `confirm_stock_doc`) gọi `lot_service.refresh_auto_lots` trong giao dịch đọc, trước lần `commit` mở giao dịch xác nhận (hàm xác nhận phải bắt đầu giao dịch mới để thấy dữ liệu mới nhất, luật đầu `posting_service.py`). Nhóm dòng `lot_source = 2` cùng mã, thương hiệu, tình trạng, chủ hàng mà có lô không còn đủ hàng thì gộp lại rồi chia lại theo tồn mới nhất; nhóm còn đủ thì giữ nguyên dòng. Lần chia lại được ghi kể cả khi xác nhận sau đó bị chặn (phiếu vẫn là nháp, dòng đã theo tồn mới). Gửi ô *Thực xuất* (`lines`) thì không chia lại vì số gửi lên trỏ đúng id dòng đang có |
| **Loại phiếu** | Phiếu nháp loại xuất, chuyển; dòng giảm tồn gõ tay của phiếu điều chỉnh (`qty < 0`, không phải dòng đếm) |
| **Dòng được xét** | `lot_id` trống **và** `lot_source = 0` |
| **Không xét** | Phiếu `is_auto`. Phiếu lập từ đường nhận chuyến (`from_receive`). Dòng đếm (`counted_qty` có số). Dòng `lot_source = 1`. Dòng có `ref_line_id` (trả nhà cung cấp): lấy lô của dòng gốc, `lot_source = 1` |
| **Điều kiện** | Đúng khóa dòng tồn của dòng (công ty, ngăn đi, mã, thương hiệu, tình trạng hàng, chủ hàng) có **ít nhất một dòng tồn theo lô còn hàng**. Không có thì dòng giữ không lô |
| **Thứ tự** | `lot_pick_order`: 1) lô còn hạn (hạn ≥ ngày phiếu), hạn gần trước; 2) lô không có hạn, `created_at` cũ trước; 3) dòng tồn không lô; 4) lô hết hạn, hạn gần trước. Cùng hạng thì `lot_id` nhỏ trước |
| **Chia số** | Lần lượt lấy hết số còn của từng dòng tồn tới khi đủ. Tổng không đủ thì phần thiếu dồn vào dòng tách cuối (luật 7 chặn) |
| **Một dòng hai lô** | **Tách thành nhiều dòng**, mỗi dòng một lô. Lý do: sổ cái, dòng tồn, giá vốn, luật 7, phiếu hủy, đi đường, mẫu in đều đi theo **một lô một dòng**; một dòng nhiều lô phải thêm bảng con và sửa cả sáu chỗ đó. Tách dòng chỉ dùng cột có sẵn |
| **Dòng tách** | Dòng đầu giữ `id`, `line_no`; dòng mới chèn ngay sau, các dòng sau đánh số lại. Mọi dòng tách có `lot_source = 2` |
| **Đơn vị giao dịch** | Dòng có `entry_unit_id` mà tách ra nhiều dòng: bỏ đơn vị giao dịch, ghi theo đơn vị tồn (`entry_unit_id`, `entry_qty` trống, `entry_factor = 1`), ghi chú dòng *đã đổi sang đơn vị tồn khi tách lô*. Chia `entry_qty` theo tỷ lệ cho số lẻ vô hạn. Không tách (một lô đủ) thì giữ nguyên đơn vị giao dịch |
| **Ô khác** | `qty_requested` chia như `qty`. `sale_amount` chia theo tỷ lệ, làm tròn đồng, dòng cuối nhận phần dư. `reservation_id`, `note`, giá bán giữ ở mọi dòng. Tệp đính kèm theo dòng ở lại dòng đầu |
| **Lưu lại** | Dòng `lot_source = 1` hay `2` không chia lại lúc lưu. Giao diện đặt về `lot_source = 0`, `lot_id` trống khi người dùng đổi mã, số lượng, thương hiệu hay tình trạng của dòng máy chọn. Máy chủ đặt về 0 mọi dòng `lot_source = 2` khi kho của phiếu đổi |
| **Đổi luật** | Tệp 01 mục 4.3 dòng *Phiếu xuất sinh từ đơn* đã sửa theo bản này (ghi chú đổi ở đó) |

**Tìm hoặc tạo lô** (`stock/lot_service.py`, hàm `ensure_lots`), làm theo thứ tự:
1. Chuẩn hóa số lô: cắt khoảng trắng hai đầu, so không phân biệt hoa thường.
2. Đọc lô đã có.
3. Chèn lô thiếu; hạn dùng trống mà có ngày sản xuất và `shelf_life_days` thì tính.
4. **Commit trong giao dịch ngắn riêng.**
5. Gặp `IntegrityError` (hai người cùng tạo một lô): rollback, đọc lại, thử thêm một lần; lần hai vẫn hỏng thì 409 *Lô vừa được
   người khác tạo, bấm Ghi lại*.

Không dùng savepoint, đúng luật đầu `posting_service.py`. Lô tạo ra mà phiếu sau đó không lưu được thì không hại: ô gợi ý không
hiện lô đó với người khác.

| Đường | Việc |
|---|---|
| `GET /api/stock/lots?product_id&q` | Gợi ý số lô, **không có số tồn**. Chỉ trả lô đã có dòng sổ, hoặc lô do chính người gọi tạo; xếp hạn gần trước |
| `POST /api/stock/lots` | Tìm hoặc tạo bằng `ensure_lots` |
| `PATCH /api/stock/lots/{id}` | Sửa số lô, ngày, nơi làm ra, ghi chú Lab, *dùng được*. Trùng khóa thì 409 kèm câu ở 3.5. Ghi nhật ký |
| `GET /api/stock/balances` (sẵn có) | Hộp gợi ý lô khi xuất: lọc `product_id`, `warehouse_id`, `has_stock=1`. Thêm `exp_date` vào mỗi dòng và tham số `order=expiry` (thứ tự 3.3) |
| `GET /api/stock/reports/KB05` (sẵn có) | Hai lọc ở 3.5 |
| Dòng phiếu | `lot_id` đã có trong `_LINE_FIELDS`; thêm `lot_source` và `serial_nos` (mục 6); trả `lot_source`, `exp_date` của lô |

## 5. Nhận hàng ĐMH nhiều lô

Giữ **một lần nhận = một phiếu**. Phiếu có một dòng mỗi lô, mọi dòng cùng `source_line_id` (lần giao), thêm một dòng không lô cho
phần chưa gán lô nếu có.

| Chỗ | Hiện nay | Sửa |
|---|---|---|
| `ReceiptIn` (`goods_receipt/receiving_schema.py`) | Không có lô | Thêm `lots: list[ReceiptLotIn]`, tối đa 50, tùy chọn. Mỗi phần tử có: `lot_no` (`max_length=50`, trống được), `mfg_date`, `exp_date`, `qty` (đơn vị ĐMH, > 0), `serial_nos` (mục 7). Tổng `qty` không vượt `qty` của lần nhận |
| `record_receipt` (`receiving_service.py:565`) | Bước 1 commit lần giao; bước 2 lập phiếu nháp; bước 3 xác nhận | Thêm **bước 1b** giữa bước 1 và 2: `ensure_lots` cho các lô có số (giao dịch ngắn riêng, mục 4) |
| `_create_receipt_doc` | Một dòng | Một dòng cho mỗi phần tử `lots`. Mỗi dòng mang `entry_qty` của lô, cùng `entry_factor` khi hai đơn vị khác nhau (`receiving_service.py:712-717`) |
| `summarize_deliveries` (`stock/po_receipt_sync.py:892-903`) | `count += 1` mỗi dòng | **Gom theo `doc_id`**: cộng số các dòng của một phiếu, đếm một lần nhận mỗi phiếu. Phần tử `receipts` thêm `lots: [{lot_no, qty}]` |
| `correct_receipt` (`receiving_service.py:790`) | Chặn phiếu nhiều dòng (804); dựng lại `ReceiptIn` không lô (835) | Nhận phiếu nhiều dòng khi **mọi dòng cùng `source_line_id`**. Thêm tham số `lots: [{line_id, qty}]`. Phiếu một dòng giữ cách cũ, chép lô và seri sang lần ghi mới. Phiếu nhiều dòng mà không gửi `lots` thì 400 *Lần nhận có nhiều lô: sửa số từng lô*. `ReceiptIn` mới mang đủ số lô, ngày, hạn, seri của dòng cũ |
| `serialize_detail` (`receiving_serializer.py:146-157`) | Danh sách trắng | Thêm `shelf_life_days` của mã để hộp tự tính hạn |
| Hộp *Ghi lần nhận*, *Sửa số nhận* | | Khối Lô và seri (3.1); hộp sửa có một ô số mỗi lô |

## 6. Số seri: dữ liệu, ghi sổ, khóa

### 6.1 Bảng

Hai bảng mới, khai trong `core/all_models.py`. Trạng thái dùng `SMALLINT` + enum `StockSerialStatus` ở `app/core/stock_codes.py`,
chạy `gen_status_ts`.

**`tab_stock_serial`**: một dòng cho mỗi seri đã từng vào phiếu xác nhận.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BigInteger | |
| `product_id`, `product_code` | | |
| `serial_no` | String(80) | Unique (`product_id`, `serial_no`); chuẩn hóa như số lô |
| `lot_id` | null được | Lô của dòng phiếu gần nhất |
| `status` | SMALLINT | 1 Trong kho · 2 Đã ra khỏi kho · 3 Chưa nhập (seri của phiếu nhập đã hủy) |
| `company_id` | | Pháp nhân gần nhất; **giữ cả khi đã ra khỏi kho**, để người có phạm vi công ty vẫn tra được |
| `warehouse_id`, `brand_id`, `condition`, `owner_type`, `owner_id` | null được | Chỗ đứng, trùng khóa dòng tồn; trống khi đã ra khỏi kho. *Đang đi đường* suy ra từ ngăn Đang vận chuyển |
| `last_doc_id`, `last_doc_line_id`, `last_partner_id` | | Phiếu gần nhất; đối tác lấy từ `partner_id` của phiếu |
| `created_at`, `created_by`, `updated_at`, `updated_by` | | AuditMixin |

Chỉ mục: (`warehouse_id`, `product_id`, `status`) cho hộp chọn seri; (`serial_no`) cho ô tìm đúng hoặc tìm theo đầu chuỗi.

**`tab_stock_serial_line`**: nối seri với dòng phiếu, nhiều nhiều.

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | BigInteger | |
| `doc_line_id` | FK | **Không** có `doc_id`: phiếu nhập tách theo ngăn dời dòng sang phiếu con (`receipt_split_service.py:146`), đọc phiếu qua dòng |
| `serial_no` | String(80) | Có ngay từ lúc lưu nháp |
| `serial_id` | FK, null được | Điền lúc xác nhận |
| `prev_snapshot` | JSON, null được | Toàn bộ cột chỗ đứng, `status`, `lot_id`, ba cột `last_*` của seri ngay trước khi phiếu ghi sổ |

Unique (`doc_line_id`, `serial_no`).

### 6.2 Ghi sổ

| Lúc | Làm gì |
|---|---|
| Lưu nháp | Ghi bảng nối theo `serial_nos` của dòng (xóa dòng nối cũ của dòng, ghi lại). Không đụng `tab_stock_serial` |
| Xác nhận (`_post_once`) | Sau khi khóa dòng tồn: chèn seri chưa có (trùng khóa thì `_Retry`), đọc seri của phiếu **có khóa**, rồi tính cảnh báo luật 41, 42 (mục 7). Sau khi ghi sổ: ghi `prev_snapshot`, đổi chỗ đứng |
| Dòng tăng tồn (nhập, điều chỉnh tăng, bên nhận của chuyển) | *Trong kho* ở khóa dòng tồn đích, `lot_id` của dòng |
| Dòng xuất, điều chỉnh giảm | *Đã ra khỏi kho*, giữ `company_id`, ghi `last_partner_id` |
| Dòng chuyển (một bước) | Đổi chỗ đứng sang khóa đích |
| Chuyển hai bước | **Chưa ghi seri** (chủ dự án chốt 22/12/2026, chỉ làm phần cơ bản): phiếu gửi có seri thì máy bỏ kèm cảnh báo, nhận chuyến không đụng sổ seri |
| Hủy phiếu | Seri có `last_doc_line_id` là dòng của phiếu bị hủy thì trả về `prev_snapshot`; seri do chính phiếu nhập tạo thì về *Chưa nhập*. Seri đã đi tiếp bằng phiếu sau thì **không trả**, phiếu hủy ghi cảnh báo *SN-24003 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới*. Phiếu hủy chép dòng nối của phiếu gốc để lịch sử thấy lần hủy |
| Phiếu máy tự lập không có seri (ghi nhận nội bộ, chuyển hủy, phiếu tự sinh từ ĐMH) | Không đụng sổ seri. Đây là giới hạn đã biết, đúng quyết định *chưa ràng buộc* |

### 6.3 Khóa

Không chặn gì, nhưng vẫn khóa để **chỗ đứng và lịch sử đúng thứ tự xác nhận**. Không khóa thì hai phiếu cùng seri xác nhận cùng
lúc ghi đè chỗ đứng của nhau, và `prev_snapshot` của một bên sai.

Cách khóa, theo luật đầu `posting_service.py` (*khóa trước, đọc sau*):
- Sau khi khóa dòng tồn, đọc seri của phiếu bằng `with_for_update()` theo thứ tự cố định (`product_id`, `serial_no`).
- Kẹt khóa MySQL 1213 thì chạy lại bằng đường `check_lock_error` / `_Retry` đã có.
- Xem trước đọc không khóa.

## 7. Luật, quyền, giới hạn dữ liệu vào

### 7.1 Luật

Không có luật mới cho lô. Luật seri chỉ **cảnh báo**. Số luật nối tiếp tệp 01 (đã tới 40); `Issue.rule` là số nguyên.

| Số | Luật | Mức | Câu báo |
|---|---|---|---|
| 41 | Seri trùng trong cùng phiếu, hoặc dòng nhập, điều chỉnh tăng có seri đang *Trong kho* | Cảnh báo | *SN-24003 có ở dòng 1 và dòng 3* · *SN-24003 theo sổ seri đang ở Kho cảng* |
| 42 | Dòng xuất, chuyển có seri không ở đúng kho vật lý, đúng lô của dòng (không so ngăn, tình trạng hàng), đã ra khỏi kho hoặc chưa từng nhập | Cảnh báo | *SN-24003 theo sổ seri đang ở Kho cảng* · *SN-24009 chưa có trong sổ seri* |
| 14 | Xuất lô quá hạn hoặc lô không dùng được | Cảnh báo (đang có) | Giữ nguyên |
| 6 | Lô không thuộc mã | Chặn (đang có) | Giữ nguyên |
| 7 | Không đủ tồn | Chặn (đang có) | Chỉ xảy ra khi tổng tồn của ngăn không đủ, vì máy đã chia theo số còn từng lô (4.1) |

Không cảnh báo khi thiếu lô, thiếu seri, hay số seri khác số lượng. **Một ngoại lệ** (A1 chốt 22/12/2026): hộp xác nhận sửa *Thực xuất* nhỏ
hơn số trên phiếu, và dòng có nhiều seri hơn *Thực xuất*, thì luật 42 nhắc *Dòng 1 thực xuất 3 nhưng ghi 4 seri*. Lý do: sổ seri sẽ ghi cả 4 số
đã ra khỏi kho trong khi tồn chỉ trừ 3. Chỉ nhắc, đọc rồi vẫn xác nhận được.

### 7.2 Quyền

Theo tệp 06 mục 3 (`/api/stock/lots`: xem `stock.read`, sửa `stock.write`), mở thêm cho thủ kho ở màn Nhận hàng. Không thêm entity.

| Đường | Quyền |
|---|---|
| `GET /lots` (không số tồn) | `stock_doc.read` **hoặc** `goods_receipt.write` |
| `POST /lots` | `stock_doc.create` **hoặc** `goods_receipt.write` |
| `PATCH /lots/{id}` | `stock.write`, và phạm vi phủ **mọi** pháp nhân đang giữ tồn của lô (lô không có `company_id`). Không phủ thì 403 *Lô đang có hàng ở pháp nhân X ngoài phạm vi của bạn* |
| `/balances` cho hộp gợi ý lô | `stock.read`, che tồn theo kho như hiện nay (`scope_guard.make_stock_visibility_check`). Không có quyền thì hộp dùng `GET /lots` |
| `GET /api/stock/serials`, `/serials/{id}/history` | `stock.read`, phạm vi theo `company_id` của seri |
| `POST /api/stock/serials/parse` | `stock_doc.read` **hoặc** `goods_receipt.write` |

### 7.3 Giới hạn dữ liệu vào

Theo luật `backend-input-limits`:

| Ô | Giới hạn |
|---|---|
| `lot_no` | `max_length=50` |
| `serial_no` | `max_length=80` |
| `lots` của một lần nhận | Tối đa 50 phần tử |
| `serial_nos` của một dòng | Tối đa 5.000 số |
| Chữ dán vào `parse` | Tối đa 200 KB |
| Dải số | Sinh tối đa 5.000 số |

## 8. Chỗ đụng trong mã nguồn

| Chỗ | Tệp | Đổi gì |
|---|---|---|
| Lô | `stock/lot_service.py` (mới) | `ensure_lots`; `lot_pick_order`, `fill_lots_by_expiry` (mục 4.1, gom một chỗ); giá bình quân cho dòng đếm lô lạ |
| Seri | `stock/serial_service.py` (mới), `stock/model.py`, migration, `core/stock_codes.py` | Hai bảng, enum, tách chữ dán, sinh dải số, ghi sổ seri, hủy |
| Đường | `stock/controller.py`, `stock/report_controller.py` | Ba đường `/lots`, ba đường `/serials`; `/balances` thêm `exp_date`, `order=expiry` |
| Lưu phiếu | `stock/doc_service.py` | `_LINE_FIELDS` thêm `lot_source`, `serial_nos`, ghi bảng nối; gọi `fill_lots_by_expiry` cuối `create_doc`, `update_doc` |
| Xác nhận, hủy | `stock/posting_service.py` | `post_stock_doc` gọi chia lại dòng máy chọn (4.1); khóa, cảnh báo, đổi chỗ seri (6.2, 6.3) |
| Luật | `stock/rules.py` | Luật 41, 42 |
| Đi đường | `transit_receive_service.py` | Chép dòng nối seri |
| Nhận hàng | `goods_receipt/receiving_schema.py`, `receiving_service.py` (`record_receipt`, `_create_receipt_doc`, `correct_receipt`), `receiving_serializer.py`, `stock/po_receipt_sync.py` (`summarize_deliveries`) | Mục 5 |
| Kiểm kê | `count_service.py`, màn đếm | Cột Lô; dòng lô lạ có giá bình quân |
| Nạp tồn đầu kỳ | `stock/opening_import.py` | `OpeningRow` thêm ba cột lô và cột seri. Tạo lô, seri ở `apply_opening`, **không** ở `plan_opening` (chạy thử, chưa ghi) |
| Báo cáo | `report_service.build_lots` | Hai lọc; nối ngoài khi bật *Gồm hàng không lô*; bấm dòng mở chi tiết lô |
| Giao diện | `stock-doc-line-fields.tsx`, hộp *Ghi lần nhận*, *Sửa số nhận*, KB05 (ô sửa `shelf_life_days` ở màn sản phẩm đã có từ 3119dfd19; trống hoặc 0 là không tự tính hạn), màn mới *Số seri* | Ô Lô, hộp gợi ý lô, nhãn *máy chọn*, hộp seri, chi tiết lô, màn tra seri |
| In | Phiếu nhập, xuất (tệp 04) | Cột lô, hạn dùng khi có; trang phụ liệt kê seri khi có |
| HDSD | `seed_help_kho.py`, tệp 09 | Bài *Kho — Ô Lô trên dòng phiếu, hộp Chi tiết lô và hạn dùng* (tệp 09 mục 18, đã có từ e41f9567c); bài *Số seri* |

## 9. Bài kiểm viết trước

| Nhóm | Bài |
|---|---|
| Biên bản nghiệm thu | NT-59, NT-60, NT-72 thành bài đạt |
| Để trống | Nhập, xuất không lô, không seri: hành vi như cũ, không thêm cảnh báo nào. Chạy lại bộ bài phiếu kho đang có |
| Lô | Tìm hoặc tạo chuẩn hóa hoa thường, khoảng trắng; hai giao dịch cùng tạo một lô: không có lỗi 500. Phiếu chuyển *Đổi lô, gộp lô* giữ giá trị |
| Xuất | Ví dụ 3.3 ra đúng 120 + 130, `lot_source = 2`. Phiếu xuất lập ở kho vật lý tách đúng ngăn đi. Lưu lại không tách lại; đổi kho thì chọn lại. Người đổi lô thì máy không đụng. Dòng có đơn vị giao dịch, `sale_amount` chia đúng tổng. Trả nhà cung cấp lấy lô dòng gốc; phiếu `is_auto`, nhận chuyến, dòng đếm không tách. Tồn đổi giữa lưu và xác nhận thì chia lại, tổng đủ không bị chặn. `/balances?order=expiry` đúng thứ tự |
| Nhận hàng | Một lần nhận hai lô: một lần nhận, một nút Hủy, *Sửa số nhận* từng lô, lô và seri chép sang lần ghi mới |
| Kiểm kê | Dòng lô lạ có giá bình quân, không phải 0 |
| Seri | Nhập, xuất, chuyển, nhận chuyến đổi đúng chỗ đứng. Hủy phiếu trả về `prev_snapshot`. Hủy khi seri đã đi tiếp: không trả, có cảnh báo. Luật 41, 42 là cảnh báo, vẫn xác nhận được. Hai phiếu cùng seri xác nhận đồng thời: chỗ đứng theo phiếu xác nhận sau. Phiếu nhập tách theo ngăn giữ dòng nối |
| Quyền | Thủ kho chỉ có `goods_receipt.write` gợi ý và tạo được lô. `PATCH` lô có hàng ở pháp nhân ngoài phạm vi: 403. Seri đã ra khỏi kho vẫn tra được theo pháp nhân |

## 10. Quyết định của chủ dự án

**Ngày 21/12/2026, chủ dự án chốt** (A1 Điều phối chuyển): *mã hàng nào cũng có thể có lô và seri; không có thì thôi; chưa cần
ràng buộc.* Áp vào thiết kế:

| Số | Quyết định | Trong tệp này |
|---|---|---|
| 1 | **Không có cờ theo mã.** `track_lot`, `track_serial` không quyết định có hỏi lô, seri hay không. Mọi mã đều có ô Lô, Ngày sản xuất, Hạn dùng, Số seri, tất cả tùy chọn | 3.1, 3.2, 3.6; không thêm cột `track_serial`; `track_lot` để yên, Kho không đọc |
| 2 | **Để trống thì để trống.** Không tự đặt số lô theo ngày, không cảnh báo thiếu lô hay thiếu seri, không bắt bấm *đã đọc* | 3.1, 7.1; bỏ cột `is_auto_no` |
| 3 | ~~Xuất kho không tự tách dòng theo hạn~~. **Thay bằng quyết định 8** cùng ngày | |
| 4 | **Seri lưu và tra được.** Trùng seri hoặc xuất seri không ở kho đó chỉ cảnh báo. Không bắt số seri khớp số lượng | 3.6, mục 6, luật 41, 42 |
| 5 | Câu Q1 (mã nào bật quản lô), Q2 (hàng nào cần seri) đóng: mọi mã. Q3 (dạng lô máy đặt) bỏ vì không còn lô máy đặt | Bỏ script in mã ứng viên |
| 6 | Vẫn giải các lỗi kỹ thuật không phụ thuộc ràng buộc | C2 ở mục 5; N5 (3.3), N7 (3.5), N8, N9 (7.2), N11 (7.3), N12 (mục 5), N13 (3.4), N14 (6.1, 7.1); khóa seri của C3 ở 6.3 |
| 7 | Seri gọn sau khi bỏ phần chặn nên **gộp lô và seri vào một đợt** | Kế hoạch một đợt, hai cụm việc |
| 8 | **Ngày 21/12/2026, chủ dự án chốt câu lô, chọn A:** xuất kho mà dòng không chọn lô thì **máy tự lấy lô có hạn dùng gần nhất** (còn hạn gần trước, rồi lô không hạn, lô hết hạn cuối), ghi rõ là máy chọn, người xuất đổi được. **Luật tạm**, chờ phòng Sản xuất xác nhận câu 9.1 vòng 3; trả lời khác thì đổi nhanh, nên luật chọn lô gom vào một hàm | 3.3, 4.1, 7.1; cột `lot_source`; tệp 01 mục 4.3 sửa |
| 9 | **Ngày 21/12/2026, chủ dự án chốt:** hạn dùng trước ngày sản xuất (hộp *Ghi lần nhận*, hộp lô) **tạm thời chỉ nhắc bằng chữ dưới dòng, không chặn** lưu hay xác nhận. Máy chủ cũng không chặn. Xem lại khi có dữ liệu thật | 3.1; biên bản rà mã lô mục 7, G2 |

## 11. Để sau, điểm tự quyết

### 11.1 Để sau

| Việc | Vì sao |
|---|---|
| Ràng buộc lô, seri (bắt buộc theo mã, seri khớp số lượng, chặn trùng) | Chủ dự án chốt chưa cần (mục 10) |
| Phong tỏa lô (chờ Lab, cấm xuất) | Tệp 01 đã xếp đợt 4; tạm dùng cờ *dùng được* và luật 14 |
| Chặn xuất hàng hết hạn | Tệp 01 câu Q6 đã chốt chỉ cảnh báo |
| Truy xuất lô nguyên liệu sang lô thành phẩm | Cần lệnh sản xuất |
| Hàm lượng thực tế theo lô, kết quả Lab đầy đủ | Theo thiết kế Sản phẩm; tạm dùng `lab_note` |
| Giữ hàng gắn lô | Chưa có ca thật |
| Seri trên phiếu máy tự lập (ghi nhận nội bộ, chuyển hủy) | Chưa ràng buộc nên chấp nhận sổ seri chỉ ghi theo phiếu có gõ seri (6.2) |
| Kiểm kê theo seri | Chưa có ca thật |

### 11.2 Điểm tự quyết

| Số | Điểm |
|---|---|
| 1 | Một dòng cần hai lô thì tách hai dòng, không làm một dòng nhiều lô (lý do ở 4.1) |
| 2 | Dòng tồn không lô xếp sau lô không hạn, trước lô hết hạn: ưu tiên hàng có hạn dùng sắp tới, hàng hết hạn chỉ lấy khi không còn gì khác |
| 3 | Hạn dùng không đoán từ ngày nhận (luật *thiếu thì bỏ qua, không đoán*) |
| 4 | Không thêm entity; quyền theo tệp 06, mở thêm `goods_receipt.write` cho gợi ý và tạo lô |
| 5 | Sổ seri vẫn khóa dòng seri lúc xác nhận dù không chặn gì, để chỗ đứng và lịch sử đúng |

## 12. Thay đổi

### Bản 0.4 (21/12/2026): chủ dự án chốt câu lô, chọn A

| Đổi | Ở đâu |
|---|---|
| Khôi phục máy tự chọn lô khi xuất (luật tạm, chờ câu 9.1 vòng 3), gom vào `lot_pick_order` và `fill_lots_by_expiry`; cột `lot_source`; chia lại lúc xác nhận nên luật 7 chỉ chặn khi tổng tồn không đủ | 3.3, 4, 4.1, 7.1, 8, 9 |
| Thứ tự: còn hạn, không hạn, không lô, hết hạn | 4.1 |
| Một dòng hai lô tách hai dòng | 4.1 |
| Bỏ nút *Chia theo hạn gần trước* (máy đã chia) | 3.3, 11.2 |
| Lúc lập trình nhận hàng nhiều lô (21/12): phần tử `lots` mang số lô trống thì gộp vào dòng không lô; nơi làm ra lô là NCC của ĐMH; kho chưa bật sổ bỏ lô kèm cảnh báo; phần tử `receipts` có thêm `lots[].line_id` cho hộp sửa số từng lô; `serial_nos` để cụm seri | 5 |
| Lúc lập trình cụm lô (21/12): chia lại lúc xác nhận đặt ở đường xác nhận, trong giao dịch đọc trước `commit`, không ở `post_stock_doc` (giữ luật giao dịch mới của hàm xác nhận); hàm tên `refresh_auto_lots` | 4.1 |
| Sửa tệp 01 mục 4.3 dòng *Phiếu xuất sinh từ đơn* | Tệp 01 |
| Quyết định 3 thay bằng quyết định 8 | 10 |
| Quyết định 9: hạn dùng trước ngày sản xuất tạm thời chỉ nhắc, không chặn (G2 của biên bản rà mã lô) | 3.1, 10 |

### Bản 0.3 (21/12/2026): theo quyết định của chủ dự án

| Bỏ | Lý do |
|---|---|
| Cờ `track_lot` làm điều kiện; cột `track_serial` | Quyết định 1 |
| Máy đặt lô `L<ngày>`, cột `is_auto_no`, câu Q3 | Quyết định 2, 5 |
| `fill_lots_by_expiry`, cột `lot_source`, phần đổi luật tệp 01 mục 4.3 | Quyết định 3 |
| Luật seri chặn S1, S3 đến S7; cảnh báo thiếu seri S2 | Quyết định 4. Còn hai cảnh báo: luật 41, 42 |
| Câu Q1, Q2; script in mã ứng viên | Quyết định 5 |
| Chia hai đợt L1, L2 | Quyết định 7: gộp một đợt |
| Luật 41, 42 cũ về hạn dùng (trước ngày sản xuất, nhập lô hết hạn) | Thành chữ nhắc ở ô nhập (3.1), không phải luật. Số 41, 42 dùng cho seri |

| Giữ (từ bản 0.2) | Ở đâu |
|---|---|
| C2: một lần nhận một phiếu, mỗi lô một dòng; `summarize_deliveries` gom theo `doc_id`; `correct_receipt` nhiều dòng, sửa từng lô; `ensure_lots` giao dịch ngắn, bắt `IntegrityError`, 409 | Mục 4, 5 |
| N4 không đoán hạn dùng | 3.1 |
| N5 phiếu *Đổi lô, gộp lô* | 3.3, 3.5 |
| N6 đổi số lô trùng | 3.5 |
| N7 KB05 dòng không lô | 3.5, thành lọc *Gồm hàng không lô* (tắt sẵn) vì mọi mã đều không lô được |
| N8, N9 quyền | 7.2 |
| N10 seri giữ `company_id` | 6.1 |
| N11 giới hạn | 7.3 |
| N12 serializer, đơn vị ĐMH | Mục 5 |
| N13 giá dòng đếm lô lạ | 3.4 |
| N14 enum ở `stock_codes.py`, số luật nguyên từ 41, `all_models.py`, AuditMixin đủ bốn cột | 6.1, 7.1 |
| C3 khóa seri; C3c `prev_snapshot` đủ cột, trạng thái *Chưa nhập*, bỏ `doc_id` ở bảng nối | 6.1, 6.3 |
| C3b | Không còn cần: không bắt seri khớp tồn. Ghi giới hạn đã biết ở 6.2 |
| G1, G2, G3, G5, G6, G7, G10, G11 | Bỏ `first_receipt_date`; dùng `/balances`; KB05 thay màn Lô; bỏ trạng thái đi đường; chuẩn hóa số lô; nơi làm ra từ `partner_id`; tìm seri theo đầu chuỗi; phiếu hủy chép dòng nối |
| G8 lộ tồn khi tách | Không còn: máy chủ không tách; hộp gợi ý không hiện số còn cho người thiếu `stock.read` |
| G9 ô *Thực xuất* | Không còn: không bắt seri khớp số lượng |

### Bản 0.2 (21/12/2026)

Sửa theo biên bản rà: ba lỗi chặn C1 đến C3, 14 điểm nên sửa, 11 gợi ý. Máy đặt lô, máy chọn lô, cờ theo mã; hai đợt L1, L2. Bản
0.3 thay phần lớn theo quyết định của chủ dự án.

### Bản 0.1 (21/12/2026)

Bản đầu.
