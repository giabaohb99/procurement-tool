# Ghi cặp phiếu kho khi sửa lần nhập: kiểm tồn một lần sau khi ghi cả phiếu gỡ lẫn phiếu mới

| Bản | Ngày | Người viết | Trạng thái |
|---|---|---|---|
| 0.1 | 28/12/2026 | Agent 3 | Bản nháp, chờ Agent 5 (chủ khu Kho) rà. Chưa lập trình |

## 1. Mục đích

Người dùng sửa một lần nhập của đơn hàng sản xuất (đổi ngày, kho, lô, hoặc số). Khi đó máy gỡ phiếu kho cũ và ghi phiếu
mới. Nếu kết quả cuối hợp lệ thì máy phải lưu được. Tồn cuối mỗi ngày của mọi kho phải giống như thể lần nhập vốn mang
giá trị mới từ đầu. Hiện nay có ca vẫn bị chặn oan, và có ca lưu được nhưng báo cáo tồn theo ngày lệch vài ngày.

## 2. Hiện trạng (mã erp-v2 9fb152d1e)

Kho xác nhận và hủy TỪNG phiếu một. Mỗi phiếu qua hai lớp kiểm của `posting_service`:

- Bước 4: tồn HIỆN TẠI của từng dòng tồn không được âm sau phiếu (câu *Không đủ tồn*).
- Bước 5 (`_check_dates`): với dòng tồn bị giảm, số dư CUỐI MỖI NGÀY từ ngày của phiếu tới nay không được âm (câu *Ghi
  lùi làm tồn âm*).

`receipt_sync` phải chọn một thứ tự: gỡ cũ rồi ghi mới, hoặc ghi mới rồi gỡ cũ. Phiếu gỡ mang ngày gốc trước; Kho chặn
thì làm lại với ngày dự phòng (ghi chú phiếu gỡ nêu khoảng ngày lệch). Có ca mà thứ tự nào cũng âm một nhịp:

**Ví dụ (Agent 6 đo 28/12).** Làm 5.000 ngày 20, nhận về hết 5.000 ngày 22, trả hàng 800 ngày 25. Hiện tại nơi gia công
còn 800, kho công ty còn 4.200. Người dùng đổi ngày nhận về sang 24.

- Gỡ cũ trước: phải trả 5.000 từ kho công ty, mà kho công ty chỉ còn 4.200. Bước 4 chặn.
- Ghi mới trước: phải chuyển 5.000 từ nơi gia công, mà nơi gia công chỉ còn 800. Bước 4 chặn.
- Kết quả cuối thì hợp lệ: nơi gia công 800, kho công ty 4.200. Tồn cuối mỗi ngày từ 20 tới nay đều không âm.

## 3. Luật mới

Thêm một đường Kho: **ghi cặp** (`post_pair`). Đường này xác nhận phiếu mới và hủy các phiếu cũ trong CÙNG một giao dịch.
Mọi dòng sổ được ghi trước. Hai lớp kiểm chạy MỘT lần ở cuối, trên tồn đã gộp:

1. Tồn hiện tại của mọi dòng tồn bị chạm không âm.
2. Số dư cuối mỗi ngày của mọi dòng tồn bị chạm không âm, từ ngày sớm nhất trong cặp tới hôm nay.

Vi phạm thì lùi cả giao dịch. Câu báo giữ nguyên hai câu hiện có, kèm ngày và dòng tồn đầu tiên âm.

Những điều không đổi:

- Phiếu hủy vẫn là phiếu đảo, mang `reverses_doc_id`, ngày bằng ngày của phiếu gốc khi tháng còn mở. Tháng đã chốt thì
  chặn như luật 8. Không còn ngày dự phòng nữa.
- Luật 4 mắt, phạm vi, `allow_auto`, giá trị và giá bình quân tính như khi ghi từng phiếu, theo thứ tự trong cặp:
  gỡ cũ (mới trước cũ sau), rồi ghi mới.
- Phiếu gửi qua Đang vận chuyển: phiếu nhận của nó được gỡ và ghi trong cùng cặp.

## 4. Chỗ gọi

- `posting_service.post_pair(db, new_doc_id, cancel_doc_ids, actor_id, reason)`. Hàm mới, dùng chung các bước 1 tới 3 và
  bước ghi của `_post_once` / `_cancel_once`. Chỉ đổi chỗ kiểm: bước 4 và bước 5 chạy trên trạng thái sau cả cặp.
- `receipt_sync` gọi `post_pair` ở đường *lập lại cả phiếu*, cho cả phiếu nhập lẫn phiếu chuyển. Khi đó bỏ được
  `_post_transfer_first`, `_UndoRetry` và ngày dự phòng.
- Đường *giảm số*, chuyển ngược phần chênh, giữ nguyên: một phiếu, không cần cặp.
- Màn Kho không dùng đường này. Người dùng không tự ghi cặp được.

## 5. Bài kiểm

- Ví dụ mục 2: lưu được. Tồn cuối mỗi ngày hai kho đúng từ ngày 20 tới nay.
- Bộ kb29 (18 ca) và kb33 (22 ca) của Agent 6: lưu đúng và tồn từng ngày đúng ở mọi ca. Không ca nào rơi vào ghi chú
  *Kho không cho ghi lùi*.
- Ca phải chặn vẫn chặn. Ví dụ: giảm nhận về dưới số đã đi tiếp; tháng đã chốt.
- MySQL: hai người cùng sửa một lần nhập; một người ghi cặp trong khi người khác ghi phiếu khác cùng dòng tồn. Mong đợi:
  không khóa chéo kéo dài, không lỗi 500, tồn khớp sổ.
- Bài Kho cũ: xác nhận và hủy từng phiếu không đổi hành vi.

## 6. Rủi ro

- **Khóa.** Một cặp khóa nhiều dòng tồn hơn một phiếu. Phải khóa theo thứ tự khóa của khóa dòng tồn (`_lock_balances`
  sắp theo khóa), cho cả cặp, một lần.
- **Giá trị.** Hủy phiếu chuyển đảo theo giá của phiếu gốc. Ghi mới trước hay sau trong cặp làm giá bình quân kho đến
  khác nhau chút ít. Chốt: gỡ trước, ghi sau, như hiện tại.
- **Phạm vi sửa.** Đụng `posting_service`, khu lõi của Kho. Cần Agent 5 rà, và chạy lại toàn bộ bài Kho.
- **Ước lượng.** Khoảng nửa ngày lập trình và kiểm, cộng một lượt rà.
