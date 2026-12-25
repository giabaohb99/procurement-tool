# Hợp đồng đợt 1: lọc theo số lô, đổi chữ Kiểm lúc giao

Bản 0.1, 25/12/2026, Agent 6 viết theo [plan.md](plan.md) mục 3.1, 3.5, 9. A1 đồng ý tách ra làm trước ngày 25/12/2026, Agent 4 đọc lại đạt (fe02bfdb9).
Không có migration, không khóa quyền mới, không đổi cách tính tồn.

## Mục đích

- Gõ một số lô là thấy lô đó đã vào, ra những phiếu nào và còn ở đâu, không phải dò từng dòng.
- Thủ kho không hiểu nhầm ô ghi lúc giao hàng là kết quả kiểm của Lab.

## Chia việc

| Phần | Ai | Phụ thuộc |
|---|---|---|
| M1, M2, M3 máy chủ | Agent 5, sau việc quy cách theo nhà cung cấp | Không |
| G1 đổi chữ, G2 nút ở hộp lô, G3 HDSD | Agent 2 | G1 không chờ ai. G2 chờ M2. Phần HDSD của ô lọc chờ M1 |
| Trợ lý giữ số lô | Agent 3, đã giao riêng | Không nằm trong hợp đồng này |

## Máy chủ (Agent 5)

### M1. Ô lọc *Số lô* ở KB02 và KB05

`GET /api/stock/reports/KB02`, `/KB05` và hai đường `/export` nhận thêm:

| Tham số | Kiểu ô | Nhãn | Bắt buộc |
|---|---|---|---|
| `lot_no` | `text` | Số lô | Không |

- Khớp **một phần**, không phân biệt hoa thường, bỏ khoảng trắng hai đầu. Gõ `l-05` ra L-0512, L-0533. Ký tự `%`, `_` là chữ thường, thoát như `serial_lookup._escape_like`.
- Lọc trong SQL theo `lot_id` thuộc các lô có `lot_no` khớp. **KB02 phải thêm vào `keys`** trước khi tính `opening`, để số đầu kỳ và *Tồn sau giao dịch* cùng đi theo lô; lọc sau như ô `q` thì
  đọc thừa cả sổ và dễ vướng trần số dòng.
- KB05: có `lot_no` thì dòng *Không lô* không hiện, dù đang bật *Gồm hàng không lô*.
- Không có lô nào khớp: danh sách rỗng, không lỗi. Quyền, phạm vi, che tiền giữ nguyên.
- **Siết 25/12 (A1):** KB02 nhận thêm tham số ẩn `lot_id` (số nguyên), khớp **đúng một lô**. Không nằm trong danh sách ô lọc máy chủ trả (`Filter.hidden`), chỉ nhận qua đường dẫn; sai kiểu trả 400; có cả `lot_id` và `lot_no` thì thỏa cả hai. Bản xuất ghi *Lô: <số lô>* ở dòng bộ lọc.
- Vị trí ô: KB02 sau *Phân loại hàng*; KB05 sau *Mã hàng*. Giao diện tự dựng ô theo danh sách máy chủ trả nên **không cần sửa gì** ở `stock-report-filter-bar.tsx`.
- Tệp Excel ghi *Số lô: ...* ở khối bộ lọc đầu tệp như các ô khác.

### M2. `GET /api/stock/lots/{id}` thêm một trường

| Trường | Kiểu | Nghĩa |
|---|---|---|
| `first_doc_date` | ngày hoặc null | Ngày phiếu sớm nhất của lô trong sổ kho, chỉ tính dòng sổ trong phạm vi `stock.read` của người gọi. Chưa có dòng nào thì null |

Các trường cũ giữ nguyên. Chỉ đường này có, `GET /lots` không thêm.

### M3. Chữ trong nhật ký lần giao

`CHANGE_LABELS["qc_result"]` ở `receiving_service.py:1221` đổi thành *kiểm lúc giao*. Khóa `qc_result`, cột và giá trị Đạt, Thiếu, Lỗi **không đổi**.

### Bài kiểm máy chủ

1. Dữ liệu: lô L-0512 nhận 500 ngày 20/11, xuất 80 ngày 05/12; lô L-1101 cùng mã nhận 300 ngày 01/12. KB02 từ 01/12, `lot_no=l-0512`: một dòng −80, *Tồn sau giao dịch* **420** (đầu kỳ 500 đã cộng).
2. Cùng dữ liệu, KB05 `lot_no=0512`: một dòng 420. Thêm `include_no_lot=1`: vẫn một dòng.
3. `lot_no=%` không ra mọi lô; `lot_no=khong-co` ra rỗng, mã 200.
4. Hai mã khác nhau có cùng số lô: ra cả hai; thêm `product_id` thì còn một.
5. Người chỉ có phạm vi một công ty: không thấy dòng lô của công ty kia, `first_doc_date` không lộ ngày của công ty kia.
6. Bản xuất Excel cùng số dòng với bản xem.

Cập nhật `tai-lieu-ky-thuat/api.md`: bảng lịch sử một dòng.

## Giao diện (Agent 2)

### G1. Đổi chữ *Kết quả kiểm* thành *Kiểm lúc giao*

Chỉ ở phân hệ Kho. Màn đơn mua hàng của Thu mua (*Kết quả QC*) và báo cáo khảo sát (*Kết quả kiểm nghiệm*) **không** đổi.

| Tệp trong `modules/inventory` | Chữ cũ | Chữ mới |
|---|---|---|
| `components/receipt-record-dialog.tsx:539` | Kết quả kiểm | Kiểm lúc giao |
| `components/delivery-qc-dialog.tsx:95` | Kết quả kiểm lần giao 1 | Kiểm lúc giao, lần giao 1 |
| `components/delivery-qc-dialog.tsx:100` | Ghi ngắn kết quả kiểm khi nhận hàng... | Ghi ngắn hàng có đủ số, bao bì có nguyên không... (phần sau giữ) |
| `components/delivery-qc-dialog.tsx:117` | Kết quả kiểm | Kiểm lúc giao |
| `components/receiving-item-card.tsx:225` | Kết quả kiểm | Kiểm lúc giao |
| `components/receiving-item-card.tsx:294, 299` | Sửa kết quả kiểm ... | Sửa kiểm lúc giao ... |
| `utils/receipt-form.ts:342` | Kết quả kiểm tối đa ... | Kiểm lúc giao tối đa ... |

Dưới ô ở hộp *Ghi lần nhận* và hộp sửa lần giao thêm một câu chữ xám: *Chỉ nói về số lượng và bao bì khi hàng tới, không phải kết quả kiểm nghiệm của Lab.*

Sửa các bài vitest đang tìm theo chữ cũ (`delivery-qc-dialog.test.tsx`, `receiving-detail-page.test.tsx`). Nút Đạt, Thiếu, Lỗi, trần 20 ký tự và dữ liệu gửi đi giữ nguyên.

### G2. Nút *Xem mọi phiếu của lô* ở hộp *Chi tiết lô*

- Mở `/inventory/ledger` với `product_id` của lô, `lot_no` là số lô, `date_from` là `first_doc_date`. Tên tham số lấy từ bộ ô lọc KB02 máy chủ trả, theo cách `buildSubLedgerUrl`; ô `lot_no` tìm theo khóa
  vì KB02 có hai ô kiểu `text`.
- Gửi kèm `lot_id` của lô (siết 25/12): hai lô có số gần giống (L-05, L-0512) thì ô `lot_no` khớp một phần ra cả hai, `lot_id` giữ đúng lô đang xem. Vẫn gửi `lot_no` để ô lọc hiện số lô cho người đọc.
- `first_doc_date` là null, hoặc máy chủ cũ chưa có trường này: **ẩn nút**.
- Cần nút này vì *Từ ngày* của KB02 mặc định là đầu tháng: người gõ số lô bằng tay dễ thấy trống và tưởng lô không có phiếu nào.
- Bài kiểm: có ngày thì đường dẫn đủ ba tham số, số lô có dấu `/` hay khoảng trắng vẫn đúng; null thì không có nút.

### G3. Hướng dẫn sử dụng

Sửa cặp `backend/scripts/seed_help_kho.py` và `doc/erp/kho/chuc-nang/09-huong-dan-su-dung-kho.md`:

- Đổi chữ ở bài *Ghi lần nhận* (dòng 195, 210, 221 của seed) và bài sửa lần giao (272, 298, 299).
- Bài *Ô Lô*: thêm ba dòng về lọc *Số lô* ở KB02, KB05 và nút *Xem mọi phiếu của lô*. Đẩy phần này sau M1.

## Xong khi

- Bài kiểm máy chủ và vitest của phần mình đạt; cổng tài liệu 0 lỗi mới.
- Trên dev: gõ một số lô có thật vào KB02 và KB05, tổng cộng tay khớp nhau; phân hệ Kho không còn chữ *Kết quả kiểm*.
