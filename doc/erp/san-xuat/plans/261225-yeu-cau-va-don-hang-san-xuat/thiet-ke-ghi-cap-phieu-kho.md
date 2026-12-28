# Ghi cặp phiếu kho khi sửa lần nhập: kiểm tồn một lần sau khi ghi cả phiếu gỡ lẫn phiếu mới

| Bản | Ngày | Người viết | Trạng thái |
|---|---|---|---|
| 0.1 | 28/12/2026 | Agent 3 | Bản nháp, chờ Agent 5 (chủ khu Kho) rà. Chưa lập trình |
| 0.1a | 28/12/2026 | Agent 5 | Rà mục 3, mục 6 so với `posting_service` (mục 7 bên dưới). Đồng ý hướng; sáu điểm phải chốt trước khi lập trình |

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

## 7. Rà của Agent 5 (chủ khu Kho), so với `posting_service` hiện tại

Đồng ý hướng ghi cặp. Sáu điểm phải chốt vào mục 3 và mục 6 trước khi lập trình, vì mã hiện tại không cho "chỉ đổi chỗ kiểm"
như mục 4 viết:

1. **Bước 4 không tách khỏi bước tính tiền.** `_simulate` đi từng lần đổi tồn, kiểm `need > have_qty` ngay tại lần đó và
   tính giá ra bằng `_out_amount(need, have_qty, have_value)`. Dời phần kiểm về cuối mà vẫn đi theo thứ tự *gỡ trước, ghi
   sau* thì giữa chừng tồn có thể âm (đúng ca ví dụ mục 2), lúc đó giá bình quân không xác định. Đề nghị: gộp các lần đổi
   tồn của mọi phiếu trong cặp theo từng dòng tồn, cho **lần tăng chạy trước lần giảm** trên cùng dòng tồn. Tồn đầu và tồn
   cuối không âm thì giữa chừng không bao giờ âm, nên vẫn kiểm từng lần như cũ được, không cần chế độ "kiểm cuối". Lần gỡ
   mang giá của dòng sổ gốc (`fixed_amount`) nên không bị ảnh hưởng; chỉ lần ra của phiếu mới lấy giá bình quân sau lần
   vào. Thay câu chốt ở mục 6 *Giá trị* bằng luật này (lệch giá so với ghi từng phiếu là có, nhưng cố định và giải thích
   được).
2. **Bước 5 phải gộp theo ngày của từng phiếu.** `_check_dates` hiện lấy một `doc.doc_date`. Cặp có hai ngày (phiếu gỡ mang
   ngày gốc 22, phiếu mới ngày 24). Bản cho cặp: `net[(dòng tồn, ngày)]` cộng thay đổi của mọi phiếu theo đúng ngày của
   phiếu đó; đọc sổ từ ngày sớm nhất của dòng tồn đó trong cặp; `số dư trước = tồn trước cặp − tổng sổ từ ngày đó`, rồi
   cộng dồn theo ngày. Cảnh báo luật 19 (ghi lùi) giữ như cũ cho từng phiếu.
3. **Ghi tồn một lần.** `_write` gán `row.qty, row.value` từ `state` của chính phiếu đó. Cặp phải dùng MỘT `state` chung
   (khóa một lần, mục 6), ghi dòng sổ của từng phiếu với `doc_id` của phiếu đó, rồi mới gán tồn cuối và `flush` một lần.
   Flush giữa hai phiếu là đụng ràng buộc `ck_tab_stock_balance` nếu tồn giữa chừng âm (khi không theo điểm 1).
4. **Giành phiếu và khóa theo một thứ tự.** Mỗi đường hiện tự giành phiếu (`DRAFT -> POSTED`, `POSTED -> CANCELLED`) rồi
   khóa phiếu, dòng, dòng sổ gốc, rồi dòng tồn. Cặp: giành và khóa các phiếu theo id tăng dần (phiếu cũ trước, phiếu mới
   sau), rồi khóa hợp mọi dòng tồn của cả cặp một lần bằng `_lock_balances` (đã sắp theo khóa), rồi sổ seri. Chỗ gọi
   (`receipt_sync`) đang giữ khóa dòng đơn và lần nhập trước đó, đúng thứ tự chung dòng đơn → lần nhập → phiếu kho → tồn.
5. **Cặp có thể quá hai phiếu.** Phiếu gửi qua Đang vận chuyển kéo theo phiếu nhận (mục 3 đã nêu), nên hàm nên là
   `post_group(db, new_doc_ids, cancel_doc_ids, ...)`: gỡ nhận rồi gỡ gửi, ghi gửi rồi ghi nhận, với `_transit_money` tính
   trên trạng thái trong nhóm. Seri: `revert` của phiếu gỡ chạy trước `prepare/apply` của phiếu mới.
6. **Làm lại và luật từng phiếu.** Luật phiếu (`rules.check_doc_rules`: bốn mắt, tháng chốt, `allow_auto`, chuỗi Sản xuất)
   vẫn chạy cho TỪNG phiếu; một phiếu bị chặn thì lùi cả nhóm. Vòng làm lại khi khóa chéo hoặc trùng seri (`_Retry`,
   `is_lock_conflict`) phải bọc cả nhóm, và `receipt_sync` đã có vòng làm lại riêng: chỉ giữ một tầng, kẻo một lần khóa chéo
   thành chín lần thử.

Bài kiểm thêm (mục 5):

- Nhóm có phiếu mới bị luật chặn (tháng đã chốt ở ngày mới): cả nhóm lùi, phiếu cũ còn nguyên, lần nhập *ghi sổ lỗi*.
- Ca ví dụ mục 2 kiểm thêm giá trị tồn hai kho bằng tổng tiền của sổ, giá bình quân không âm.
- Kho có mã theo lô và hàng ký gửi (chủ sở hữu khác) trong cùng nhóm: dòng tồn tách đúng, không gộp nhầm.
- Hai bài Kho cũ chạy lại nguyên bộ (xác nhận, hủy từng phiếu không đổi), như mục 6 đã nêu.

