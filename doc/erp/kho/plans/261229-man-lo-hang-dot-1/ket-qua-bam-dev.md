# Màn Lô hàng đợt 1: kết quả bấm trên dev

| Bản | Ngày | Người bấm | Nội dung |
|---|---|---|---|
| 0.2 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Bấm lại trên dev bản 0f0b42186 (build 12:26) các chỗ đã sửa: L-1 tới L-5, C06, đổi nhà cung cấp trên phiếu nhập. Tất cả đạt (mục 6) |
| 0.1 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Bấm đủ 11 bài của [huong-dan-bam-thu.md](huong-dan-bam-thu.md) và ba điểm chủ dự án nhắc, trên dev bản máy chủ 6db8f3f17 (build 11:28), dữ liệu LHDEMO |

## 1. Mục đích

Ghi lại từng bài đã bấm, số thấy trên màn so với bảng tra [du-lieu-thu-dev.md](du-lieu-thu-dev.md), và các chỗ lệch cần sửa trước khi chủ dự án bấm.

## 2. Cách bấm

- Dev: deverp.degoholding.vn, phiên bản 2.35.0, máy chủ 6db8f3f17.
- Tài khoản đổi ở menu *Đổi tài khoản nhanh*: KHO_QL, KHO_TK, KHO_KT. Người không có quyền kho: SX_CV.
- Bài lập phiếu chỉ gõ thử rồi bấm *Lưu nháp* để thấy câu trả lời 409. Máy chủ từ chối nên không có phiếu nháp nào được lưu, không có lô nào được tạo. Không đổi số của lô LHDEMO nào.

## 3. Kết quả từng bài

| Bài | Tài khoản | Thấy trên màn | Kết quả |
|---|---|---|---|
| 1. Bốn ô số | KHO_QL | Gõ `LHDEMO`: 29 / 1 / 1 / 1. Bấm ô *Đã hết hạn*: còn đúng LHD-HET-HAN, bốn số giữ nguyên. Tick *Gồm lô đã hết hàng*: bốn số giữ nguyên, tổng 31 lô | Đạt |
| 2. Một lô ở hai kho | KHO_QL | LHD-HAI-KHO một dòng, Tồn 100, cột *Đang ở* ghi *2 kho*, rê chuột ra A 60, B 40. Chọn kho B: Tồn 40. Trang lô: hai dòng, Tổng 100; bảng phiếu hai phiếu, Tồn sau 60 rồi 100 | Đạt |
| 3. Hết hàng, Chờ hủy, Giữ hộ | KHO_QL | Mặc định không thấy LHD-HET-HANG, LHD-CHI-HUY-GIU; tick thì thấy, Tồn 0, nhãn *Hết hàng*. LHD-CO-HUY Tồn 45; trang lô: *Dùng được 45*, *Chờ hủy 5* ghi *không tính vào tồn* (số xám), Tổng 45. LHD-CHI-HUY-GIU: *Chờ hủy 6*, *Giữ hộ 4* đều không tính, Tổng 0. Phiếu chuyển chờ hủy ra hai dòng; dưới bảng có câu *Tồn sau gồm cả hàng Chờ hủy, Giữ hộ.* | Đạt |
| 4. Hạn dùng | KHO_QL | LHD-HET-HAN *đã hết hạn*, LHD-SAP-HET *còn 12 ngày*, LHD-KHONG-DUNG nhãn *Không dùng được*. Xếp Hạn dùng tăng và giảm: LHD-KHONG-HAN nằm cuối cả hai chiều | Đạt, kèm lệch nhỏ L-1 |
| 5. Trùng số hai nơi làm ra | KHO_QL | LHD-TRUNG hai dòng: Nơi làm ra DEMO 1 Tồn 12 ở A, Nơi làm ra DEMO 2 Tồn 8 ở B | Đạt |
| 6. Lô có seri | KHO_QL | LHD-SERI cột Số seri 5; trang lô có thẻ *Số seri của lô* LHDSR0001–LHDSR0005 | Đạt |
| 7. Phiếu kho của lô | KHO_QL | LHD-NHIEU-PHIEU Tồn 82; bảng phiếu 33 phiếu, 10 dòng một trang, dòng đầu Tồn sau 82. Xếp theo *Nhập*: xếp trên toàn bộ (phiếu 50 lên đầu), mỗi phiếu giữ đúng Tồn sau, có câu *Tồn sau tính theo thứ tự ngày*. Lọc ngày 11/12–21/12: còn 6 phiếu, gồm cả hai ngày đầu cuối, Tồn sau không đổi | Đạt |
| 8. Các lô của mã | KHO_QL | LHDEMO02: *12 lô còn hàng*, 10 dòng một trang, Tổng (mọi trang) 114. LHDEMO04: *Chưa ghi lô* 7, Tổng 89, bằng Kho tổng của mã | Đạt |
| 9. Phạm vi thủ kho | KHO_TK | Gõ `LHDEMO`: 27 / 1 / 1 / 1, không thấy LHD-KHONG-HAN và LHD-TRUNG của nơi làm ra 2. LHD-HAI-KHO Tồn 60, *Đang ở* chỉ kho A; trang lô chỉ một dòng A, Tổng 60, bảng phiếu chỉ phiếu ở A. Mở thẳng trang lô LHD-KHONG-HAN và LHD-TRUNG (nơi 2): *Không tìm thấy lô* | Đạt |
| 10. Gõ số lô trên phiếu nhập | KHO_TK | Mã LHDEMO05, nhà cung cấp DEMO 1: `LHD-NOI-KHAC` hỏi *Dùng lô của Nơi làm ra DEMO 2* hoặc *Tạo lô mới cho nơi này*; `LHD-KHONG-NOI` hỏi *Dùng lô chưa ghi nơi làm ra* hoặc tạo mới; `L0512` ghi *Lô mới* và nhắc *Có phải lô L-0512 không?*. Bỏ nhà cung cấp, gõ `LHD-TRUNG-TRONG`: *Số lô này có ở nhiều nơi làm ra. Chọn một:* hai lô, không có nút tạo mới; bấm *Lưu nháp* thẳng: máy chủ trả 409, báo *Dòng 1: số lô LHD-TRUNG-TRONG…*, không lưu. Đổi mã sang LHDEMO01: `L0512` ghi *Lô đã có* (09/12/2027), không hỏi; `LHD-TRUNG` hỏi hai lô. Enter ở ô Lô chuyển sang ô kế | Đạt, kèm lỗi L-2 và lệch nhỏ L-5 |
| 11. Quyền | KHO_KT, SX_CV | KHO_KT mở trang lô LHD-CO-HUY: không có nút *Sửa*. SX_CV mở màn Lô hàng: trang 403 *Không có quyền truy cập*. Gọi thẳng PATCH không bấm được trên màn (không lấy khóa đăng nhập), đã có bài kiểm máy chủ | Đạt |

### 3.1 Ba điểm chủ dự án nhắc

| Điểm | Thấy trên màn (KHO_QL, mã LHDEMO04 và LHDEMO01) | Kết quả |
|---|---|---|
| Phiếu kho của mã này 10 dòng một trang | Kỳ mặc định tháng này: *1–10 trong 14 dòng phiếu*; trang 2 có dòng *Tồn đầu kỳ 75* ở cuối. Kỳ 01/10–29/12: *1–10 trong 34 dòng phiếu* | Đạt |
| Sắp xếp theo cột | Xếp *Nhập* giảm: phiếu +50 (24/10) lên đầu dù không ở trang đầu khi xếp theo ngày; xếp *Số phiếu* tăng: PN00302 đầu tiên. Tồn sau từng phiếu giữ nguyên, có câu *Tồn sau tính theo thứ tự ngày*, không có dòng Tồn đầu kỳ | Đạt |
| Lọc theo thời gian | Đổi kỳ thì số dòng đổi đúng (14 và 34), Tồn sau không bị tính lại theo kỳ | Đạt |

Thêm: màn Tồn kho, cách xem mỗi mã, cột *Nhập gần nhất* có ngày, xếp giảm đúng (LHDEMO04 25/12, LHDEMO01 22/12, LHDEMO05 21/12, LHDEMO03 17/12, LHDEMO02 11/12). LHDEMO01 không lấy ngày 27/12 của phiếu vào ngăn Giữ hộ, đúng luật chỉ tính ngăn cộng vào tồn.

## 4. Các chỗ lệch

| Mã | Mức | Chủ khu | Chỗ lệch | Cách tái hiện | Đề nghị |
|---|---|---|---|---|---|
| L-2 | Cần sửa | Agent 6 | Sau khi lưu bị 409, đổi mã hàng của dòng thì ô Lô xóa chữ nhưng danh sách lô để chọn của lần lưu trước (lô của mã cũ) vẫn treo ở dòng. Bấm vào sẽ gắn một lô của mã khác vào dòng | Phiếu nhập, mã LHDEMO05, không nhà cung cấp, gõ LHD-TRUNG-TRONG, bấm Lưu nháp (409), rồi đổi mã dòng sang LHDEMO01: vẫn hiện *Dùng lô chưa ghi nơi làm ra / Dùng lô của Nơi làm ra DEMO 2* | Xóa `lot_conflict` khi đổi mã hàng (như khi đổi nhà cung cấp). Máy chủ nên kiểm `lot_id` thuộc đúng mã của dòng |
| L-4 | A1 quyết | Agent 3 (có từ trước đợt này) | Trang chi tiết mã LHDEMO01 có ba số tồn cuối khác nhau: ô *Kho tổng (không gồm Chờ hủy, Giữ hộ)* 255, biểu đồ *tồn cuối 266*, dòng mới nhất bảng phiếu *Tồn sau 270*. Câu dưới bảng ghi Tồn sau *không gồm ngăn Chờ hủy*, nhưng số đang gồm cả Chờ hủy và Giữ hộ | Mở /inventory/items/LHDEMO01, kỳ 14/12–29/12 | Hoặc sửa câu cho đúng số (Tồn sau gồm mọi ngăn, như trang lô), hoặc sửa số theo câu. Trang lô đang ghi *Tồn sau gồm cả hàng Chờ hủy, Giữ hộ*, hai trang nên cùng một cách |
| L-1 | Nhỏ | Agent 2 | Danh sách lô: lô chưa ghi hạn để trống ô Hạn dùng; hướng dẫn bài 4 ghi phải hiện *Chưa ghi hạn* (trang lô thì có) | Gõ LHDEMO01, dòng LHD-KHONG-HAN | Hiện *Chưa ghi hạn* chữ xám ở ô Hạn dùng |
| L-3 | Nhỏ | Agent 2 | Nút *Xem và xuất ở KB05* đưa chữ ở ô tìm sang ô Số lô của KB05; ô tìm còn tìm theo mã, tên hàng, nên gõ `LHDEMO` thì KB05 lọc số lô "LHDEMO" và ra rỗng | Gõ LHDEMO rồi xem đường dẫn của nút: `/inventory/reports/KB05?lot_no=LHDEMO` | Chỉ mang sang khi chữ tìm khớp đúng một số lô, hoặc mang theo mã hàng khi chữ tìm là mã |
| L-5 | Nhỏ | Agent 3 | Câu báo 409 của phiếu không nhà cung cấp ghi *đã có ở nơi làm ra khác*, còn dòng phiếu ghi *có ở nhiều nơi làm ra* | Bài 10, bước lưu thẳng LHD-TRUNG-TRONG | Phiếu không nhà cung cấp dùng câu *có ở nhiều nơi làm ra, chọn đúng lô* |

## 5. Kết luận

Cả 11 bài và ba điểm chủ dự án nhắc đều chạy đúng số của bảng tra. Một lỗi cần sửa trước khi lên prod (L-2), một chỗ có từ trước chờ A1 quyết (L-4), ba lệch nhỏ.

## 6. Lượt bấm lại (dev 0f0b42186)

| Việc | Tài khoản | Thấy trên màn | Kết quả |
|---|---|---|---|
| C06 trang mã LHDEMO01, Kho tổng, để trống kỳ | KHO_KT | Ô *Kho tổng (không gồm Chờ hủy, Giữ hộ)* 255 / 255.000; biểu đồ *tồn cuối 255*; Tồn sau dòng mới nhất 255, Giá trị tồn sau 255.000; *Giá trị cuối kỳ* 255.000; *Hàng Chờ hủy* 11.000 ghi riêng; thẻ Các lô *Tổng (mọi trang)* 255. Ba dòng phiếu chạm Chờ hủy, Giữ hộ ghi *không tính vào tồn*, Tồn sau giữ 255; câu dưới bảng ghi *không gồm ngăn Chờ hủy, Giữ hộ* | Đạt |
| C06 theo từng kho | KHO_KT | Kho LHDEMOA: tồn 177, biểu đồ 177, Tồn sau 177, Giá trị cuối kỳ và Giá trị tồn sau 177.000. Kho LHDEMOB: 78 ở cả bốn chỗ, 78.000 | Đạt |
| C06 trang lô | KHO_KT | LHD-CO-HUY: Tồn sau dòng mới nhất 45 = Tổng 45, dòng Chờ hủy ghi *không tính vào tồn*. LHD-CHI-HUY-GIU: 0 = Tổng 0. Dưới bảng ghi *Tồn sau không gồm hàng Chờ hủy, Giữ hộ.* | Đạt |
| L-1 | KHO_KT | Danh sách lô, LHD-KHONG-HAN: ô Hạn dùng ghi *Chưa ghi hạn* | Đạt |
| L-3 | KHO_KT | Nút KB05: gõ `LHDEMO` thì không mang gì; gõ `LHD-HAI-KHO` mang `lot_no`; gõ `LHDEMO01` hoặc `lhdemo01` mang mã hàng, KB05 mở ra lọc đúng LHDEMO01 | Đạt |
| L-5 | KHO_TK | Phiếu nhập không nhà cung cấp, LHDEMO05, gõ LHD-TRUNG-TRONG, Lưu nháp: *Dòng 1: có nhiều lô cùng số LHD-TRUNG-TRONG, chọn một lô*, không lưu | Đạt |
| L-2 | KHO_TK | Ngay sau 409 trên, đổi mã dòng sang LHDEMO01: ô Lô trống, không còn danh sách lô của LHDEMO05 | Đạt |
| Đổi nhà cung cấp | KHO_TK | LHDEMO01, không nhà cung cấp, gõ LHD-TRUNG, chọn *Dùng lô của Nơi làm ra DEMO 1*; rồi chọn nhà cung cấp *Nơi làm ra DEMO 2*: dòng so lại, ghi *Lô đã có 27/07/2027* (lô của DEMO 2) | Đạt |

Thêm: KHO_KT mở trang lập phiếu nhập thì ghi *Không có quyền lập phiếu kho*. Lượt này cũng không lưu phiếu nào, không tạo lô; bốn ô số của KHO_TK vẫn 27 / 1 / 1 / 1.

Kết luận lượt bấm lại: năm chỗ lệch đã sửa đúng trên dev, ba số tồn ở trang mã và trang lô khớp nhau. Màn Lô hàng đợt 1 sẵn sàng cho chủ dự án bấm theo hướng dẫn.
