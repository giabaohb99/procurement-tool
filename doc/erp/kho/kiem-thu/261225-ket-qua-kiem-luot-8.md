# Kết quả kiểm lượt 8 (25/12/2026)

Phiếu: [261225-phieu-kiem-luot-8.md](261225-phieu-kiem-luot-8.md) bản 0.5. Dev v2 `deverp.degoholding.vn`, chân trang *2.35.0 · máy chủ
5606297c8 · build 25/12/2026 11:46*; agent-hub 960acb4cf. Hai agent kiểm chạy song song 11:45 đến 12:13: một agent phần A, B, C, F; một agent
phần D, E. Phần G và H chạy chiều 25/12 trên bản 40e7e04d9 (mục cuối).

## Tóm tắt

- **Lỗi chặn: không có.**
- Đạt: A1–A4, B1–B2, C1–C3, F1–F3, D1, D3, D4, T1–T10, T13.
- Không kiểm được: A5 (theo phiếu), D2 (Trợ lý không hỏi lại), T11 (Trợ lý trả lời rỗng). Chưa tới giờ: T12. Chưa chạy: phần G.
- Lỗi nhỏ: 6 (bảng cuối).
- Phần G, H (40e7e04d9): **không lỗi chặn**. Đạt G1–G6, H1–H3, H5; H4 đạt một nửa (có câu dự phòng, chưa có nút Tải báo cáo vì
  8616449ca chưa lên dev). Lỗi nhỏ thêm L8-7, L8-8.
- Phần I, kiểm lại (250f53ac8): **không lỗi chặn**. I1, H4, G2 đạt; I2–I5 không kiểm được vì ĐMH thử FB2 ghi kho tổng DEGOCANTHO (không bật sổ);
  H6 chờ eabf7068d. Lỗi nhỏ L8-9, câu hỏi Q-I2.
- Chạy lại I2–I5 trên FB3 (kho thường): **đạt hết**, máy tự sang sổ sau Ghi đơn vị (PN00093, khung xanh). Phần J đạt theo bài tự
  động, kiểm tay qua MCP để sau. Lỗi nhỏ L8-10.
- Bản ad3dcb35a: H6 đạt; câu báo nhóm A, B, C đạt theo bài tự động (44 đạt), chưa kiểm tay vì cần ghi để tạo lỗi.
- Phần K: K1 đạt (PX00094 để lại Nháp); K2 câu nhãn Lệch còn tối nghĩa, không chỉ cách gỡ (L8-11); L8-12 câu Không đủ tồn.
- Bản 80388713a: phần L đạt (L1, L3, L6; L2 một phần; L4, L5 theo bài tự động); xuất Excel theo lô và đến ngày đạt.
- Bản e0dc46271: phần M đạt M1–M3 (PN00097, PN00098 vào ngăn Dùng được); M4 một phần (chưa nêu 5 Cái chênh); L8-13.

## Phần A, B, C, F

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| A1 | Đạt | QC00 › CPT0234, lần nhận PN00063 23/12: *10 Thùng × 200, vào kho 1.995 Cái*, *Thiếu 5 Cái so với 10 Thùng × 200*. **Q = 200** |
| A2 | Đạt | QCB1 › Ghi lần nhận: ô Quy cách trống, không số nào chọn sẵn. Danh sách: *1 Thùng = 200 Cái / của CÔNG TY CỔ PHẦN BAO BÌ NHỰA THÀNH PHÁT*, rồi 100, 20, 30, 40, 50, *Không có quy cách*. Không có tiêu đề nhóm riêng, chỉ có tên nhà cung cấp dưới số 200. Đóng xong đơn vẫn Đã nhận 0 |
| A3 | Đạt | QC01 › Ghi lần nhận: chọn sẵn *1 Thùng = 200 Cái*, chú thích *lần trước của nhà cung cấp này*; 20 kiện, vào kho 4.000. Đóng xong vẫn Chờ nhận |
| A4 | Đạt | Chi tiết mã CPT0234: QCB1 *5 Thùng / 0 Thùng / 5 Thùng chưa quy đổi*; QC01 *20 Thùng = 4.000 Cái*; thẻ đầu trang *6.500 ĐMH đang về, và 5 Thùng chưa quy đổi*. Không mượn Q |
| A5 | Không kiểm được | Theo phiếu, ca 15 không chạy lượt này |
| B1 | Đạt | Slug `kho-nhan-hang-theo-don-mua-hang-dmh`, đúng bài. Khung trình duyệt nhúng mở trong cùng tab (nút có `target=_blank`) |
| B2 | Đạt | Slug `kho-dien-don-vi-cho-ma-chua-co-don-vi`, đúng bài |
| C1 | Đạt | *Phân loại hàng* đọc đủ ở 1440 và 1024 |
| C2 | Đạt | PN00078 không còn; xem PX00090 (Nháp). Nút *Nhập theo đơn vị khác* ở cột Đơn vị giao dịch, xuống hai dòng, gọn trong ô ở 1440 và 1024 |
| C3 | Đạt | Nút X hộp *Nhập khác* có tên *Đóng hộp* (tên cho máy đọc màn hình, rê chuột không hiện nhãn nổi). Hộp Ghi lần nhận cố ý đặt *Đóng*. Không còn *Close* |
| F1 | Đạt | DEMO-FA-01: gợi ý Kg, *1 lần mua ghi Kg; gần nhất DEMO-DMH-FA1*, chọn sẵn Kg, không cảnh báo. DEMO-FB-01: gợi ý Chai, cảnh báo *Chai là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì.*, ô trống |
| F2 | Đạt | FA1 ghi một lần 100 Kg: *Đã ghi lần nhận, phiếu PN00092*. PN00092 Nhập mua, 1 dòng DEMO-FA-01, Kg, 100. Màn Mã chưa có đơn vị không còn FA-01 |
| F3 | Đạt (theo bản 0.5) | FB1 Ghi lần nhận 50 Chai: hộp không đóng, không lưu, không phiếu. Câu báo: *Mã DEMO-FB-01 chưa có đơn vị tồn và máy không tự điền: Chai là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì. Vào Kho › Mã chưa có đơn vị để chọn đơn vị tồn rồi ghi lại lần nhận*. Không nêu số đơn, nhà cung cấp. FB-01 vẫn ở màn Mã chưa có đơn vị. Bản 0.4 ghi nhầm mong đợi (đường Thu mua), Agent 6 báo, đã sửa |

## Phần D (kiểm lại B1 sau T4) và phần E (thẻ còn sau khi tải lại, N = 8)

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| D1 | Đạt | Thẻ nhập khác, dòng *CAN0002 ... 1 Cái · lô DEMO-AI03 (lô mới)*. Không còn câu *máy bỏ số lô*, không hỏi lại loại |
| D2 | Không kiểm được | Hai lần, Trợ lý không hỏi số lượng mà tự đặt 1 Cái; thẻ giữ lô DEMO-AI04. Lần 2 tự thêm HSD 25/12/2027 |
| D3 | Đạt | Sau câu hỏi tồn lô, thẻ nhập khác **không** mang lô DEMO-AI03 |
| D4 | Đạt (ghi nhận) | Thẻ phiếu xuất không mang lô |
| T1 | Đạt | Thẻ *Đề xuất lập Phiếu xuất*, công ty lấy theo kho, có Bỏ qua và Lập phiếu nháp |
| T2 | Đạt | Tải lại ở 1440 và 1024: thẻ y hệt, nút sáng |
| T3 | Đạt | *Đã lập phiếu kho PX00090 ở trạng thái Nháp, tồn chưa đổi* |
| T4 | Đạt | Tải lại: *Đề xuất này đã lập phiếu PX00090 trước đó, không lập thêm.*, chỉ còn Mở phiếu |
| T5 | Đạt | Đúng một phiếu PX00090 (đối chiếu bằng danh sách vì ô tìm không tìm theo ghi chú) |
| T6 | Đạt | Bỏ qua rồi tải lại: thẻ không hiện lại. `DELETE /api/assistant/messages/388/offers` 200 |
| T7 | Đạt | Sau gần 17 phút: *Đề xuất đã quá 15 phút nên không bấm được nữa. Nhắn Trợ lý "soạn lại" để có đề xuất mới.*, chỉ còn Bỏ qua |
| T8 | Đạt | Tab 1 lập PX00091; tab 2: *đã lập phiếu PX00091 trước đó*, cùng mã. Tổng phiếu 63 lên 64 |
| T9 | Đạt | Bong bóng sau tải lại mở đúng hội thoại, có thẻ |
| T10 | Đạt | Sau *cảm ơn*, tải lại: không còn thẻ |
| T11 | Không kiểm được | Hai lần câu trả lời rỗng (bong bóng trống); model chỉ gọi `office_read`, không gọi công cụ xuất tệp |
| T12 | Chưa tới giờ | Mở lại hội thoại của T4 sau 12:58 |
| T13 | Đạt | `/api/assistant/*` không 5xx; `proposal-status` 200; không đường dẫn nào chứa mã ký. Lệnh lúc T1–T4 đã trôi khỏi bộ đệm |

Dữ liệu lượt này để lại trên dev: PN00092 (lần nhận FA1), PX00090, PX00091 (Nháp, ghi chú *[DEMO] kiểm thẻ tải lại lượt 8*). DEMO-DMH-FB1
không có lần nhận.

## Lỗi nhỏ, gửi chủ khu

| # | Chủ | Lỗi |
|---|---|---|
| L8-1 | Agent 2 | Chi tiết phiếu kho PX00090 ở 1440: tiêu đề *Số theo đơn vị giao dịch* tràn 47px, *Quy cách thùng* tràn 14px, bị cắt đầu chữ |
| L8-2 | Agent 2 | Ô tìm màn Phiếu kho không tìm theo ghi chú phiếu (phiếu kiểm hay dùng ghi chú *[DEMO]* để tìm) |
| L8-3 | Agent 3 | T11: Trợ lý trả lời rỗng cho *Xuất Excel tồn kho Dego Cần Thơ*; màn hiện bong bóng trống, không câu dự phòng |
| L8-4 | Agent 3 | D2: thiếu số lượng thì Trợ lý tự đặt 1, không hỏi, không ghi giả định; lần 2 tự thêm hạn dùng người dùng không nói |
| L8-5 | Agent 3 | D3, D4: câu trả lời tồn kho lộ cờ kỹ thuật *(track_lot: false)* |
| L8-6 | Agent 5 | Câu báo F3 kết bằng *rồi ghi lại lần nhận*: đúng ở màn Kho (chưa lưu gì), nhưng cùng câu ở đường Thu mua dễ làm ghi trùng (Agent 6 đã đề nghị) |

Ghi chú phiếu: ô ghi ngắn của hộp Ghi lần nhận tối đa 20 ký tự, đã sửa ghi chú F2, F3 ở bản 0.5.

## Phần G và H (dev ERP và agent-hub 40e7e04d9, alembic stock829, 25/12 chiều)

Hai người kiểm chạy song song, mỗi người một tab riêng, đã đóng khi xong. Không bấm Lưu, Xác nhận, Lập phiếu nháp; không tải tệp. Hai
thẻ ở H5 bấm Bỏ qua. Lượt này không để lại dữ liệu mới trên dev (chỉ thêm hội thoại Trợ lý c=62 đến c=65).

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| G1 | Đạt | KB05, ô *Số lô* sau Mã hàng, gõ `demo-t22`: đúng 1 dòng NAP0029 lô DEMO-T22 (HD 10/09/2027). Bật *Gồm hàng không lô*: vẫn 1 dòng |
| G2 | Đạt | Gõ `%` rồi `_`: cả hai lần *Không có dòng nào khớp bộ lọc.* (không lọc có 8 dòng) |
| G3 | Đạt | Hộp *Lô DEMO-T22* có nút **Xem mọi phiếu của lô** (nút Lưu mờ, không bấm) |
| G4 | Đạt | Mở KB02, điền sẵn NAP0029, DEMO-T22, kỳ từ 23/12/2026 (ngày phiếu đầu). 4 phiếu PN00065 +4.000, PN00066 -4.000, PN00067 +3.500, PX00068 -1.000; tồn sau giao dịch về 2.500, khớp KB05. Mở rộng kỳ từ 01/01 vẫn 4 phiếu |
| G5 | Đạt | Từ G4 đường dẫn có `lot_id=11`, chỉ lô DEMO-T22. KB02 mới gõ tay `DEMO-T2`: chỉ `lot_no`, ra 8 dòng của hai lô DEMO-T21 và DEMO-T22, tồn tính riêng từng lô |
| G6 | Đạt | KB02, KB05 có nút *Xuất Excel đúng bộ lọc và thứ tự đang xem*; không tải |
| H1 | Đạt | PX00090 ở 1440: hai tiêu đề đọc đủ chữ, đo chiều rộng chữ vừa ô (149/149, 96/96) |
| H2 | Đạt | Gõ `kiểm thẻ tải lại lượt 8` ra PX00091, PX00090 (*Tổng 2 phiếu*). Chữ gợi ý có *ghi chú* |
| H3 (T12) | Đạt | c=50 sau hơn 1 giờ: *Đề xuất này đã lập phiếu PX00090 trước đó, không lập thêm.*, chỉ nút Mở phiếu, không báo quá hạn |
| H4 (L8-3) | Đạt một nửa | Câu dự phòng 5cf344496 chạy: không còn bong bóng trống (c=62, chạy lại c=63, cùng kết quả, gemini-3.5-flash-lite, 1.577 token ra). Chưa có nút **Tải báo cáo**: bản sửa gốc `export_stock_report` (8616449ca) chưa lên dev này. Kiểm lại ở lượt dựng sau |
| H5 / D2 (L8-4) | Đạt | Trợ lý hỏi *Chưa lập được đề xuất, chưa có phiếu nào. ... người dùng chưa nói số lượng của mã CAN0002.* Trả lời *1 cái*: thẻ giữ lô DEMO-AI04, không tự thêm hạn dùng (c=64) |
| H5 / D3 (L8-5) | Đạt | Câu tồn kho không còn chữ *track_lot*; thẻ câu 2 không mang lô DEMO-AI03 (c=65) |

T11 của phần E coi như đã kiểm qua H4 (cùng câu). Phần I chờ lượt dựng có f41d10c21.

### Lỗi nhỏ thêm từ phần G, H

| # | Chủ | Lỗi |
|---|---|---|
| L8-7 | Agent 3 | D2 (c=64): câu hỏi lại số lượng kèm dòng *Đã ghi nhận: ... Dòng 1: CAN0002 · 1 · lô DEMO-AI04*, tức đang hỏi số lượng mà dòng ghi nhận đã điền sẵn 1, dễ hiểu lầm |
| L8-8 | Agent 2 | Màn Phiếu kho ở 1440: chữ gợi ý ô tìm bị cắt ở *...chứng từ gốc, mã hà*, người dùng không thấy chữ *ghi chú*. Đã sửa eabf7068d (bỏ cụm *chứng từ gốc* khỏi chữ gợi ý), kiểm lại ở phiếu H6 lượt dựng sau |

## Phần I và kiểm lại H4, G2, H6 (dev ERP và agent-hub 250f53ac8, 25/12 chiều)

Bản có f41d10c21 + 30dbc7bed, 8616449ca + 58599cecb, 79add8bc1; chưa có eabf7068d. Hai người kiểm song song, tab riêng, đã đóng.

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| I1 | Đạt | /inventory/receiving/2415 (FB1), Ghi lần nhận 50 Chai, Xác nhận một lần: hộp không đóng, khung đỏ *Mã DEMO-FB-01 chưa có đơn vị tồn và máy không tự điền: Chai là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì. Lần nhận này chưa được lưu: vào Kho › Mã chưa có đơn vị chọn đơn vị tồn cho mã, rồi ghi lại lần nhận.* POST receipts 400; FB1 vẫn đã nhận 0 |
| I2 | Không kiểm được (dữ liệu thử) | Màn đơn mua 2416 (FB2), Thêm lần giao, SL nhận 20, Lưu đơn: PATCH 200, *Đã lưu đơn mua hàng*. Số nhận 20 đã lưu. Nhưng **không có phần chờ sang sổ**: `stock_sync.pending` rỗng, sổ kho 0, nhãn *Lệch*. Đọc DB dev (chỉ đọc): kho của dòng và lần giao là DEGOCANTHO (id 62), `is_group = 1`, `uses_stock_ledger = 0`, tức kho tổng. `receipt_delta._capture` cố ý bỏ qua kho tổng (*số nhận không vào sổ kho sản xuất*), có từ 7b8a734ab, không phải lỗi mới. ĐMH thử phải ghi kho thường đang bật sổ (một ngăn của Dego Cần Thơ) |
| I3 | Không kiểm được | Dừng trước Ghi đơn vị: không có phần chờ thì không kiểm được tự sang sổ, ghi rồi lại mất dữ liệu chạy lại (DEMO-FB-01 có đơn vị) |
| I4 | Không cần | Bản có f41d10c21; nút Thử ghi lại không hiện (`show_retry: false`) |
| I5 | Không kiểm được | Tìm `DEMO-DMH-FB2` ở Phiếu kho: *Không có phiếu kho nào khớp bộ lọc.* (đúng với lúc chưa chạy I3) |
| I6 | Không kiểm được | Theo phiếu |
| H4 (L8-3) | Đạt | c=66: *Em đã xuất xong báo cáo Nhập xuất tồn theo kỳ (KB03) cho kho Dego Cần Thơ từ ngày 01/12/2026 đến 25/12/2026 với 40 dòng dữ liệu...*, dòng tên tệp `bao-cao-kho-kb03-25122026.xlsx`, nút **Tải báo cáo**. Mạng: công cụ `export_stock_report`, rows 40, tệp id 457, 11.026 byte. Tải lại trang: nút còn. Không tải tệp |
| G2 (79add8bc1) | Đạt | KB05 gõ `%`, `_`: *Không có dòng nào khớp bộ lọc.*; `demo-t22`: đúng một dòng NAP0029, tồn 2.500 |
| H6 (L8-8) | Chưa có bản sửa | Chữ gợi ý vẫn *Tìm số phiếu, hóa đơn, chứng từ gốc, mã hà...* (ô 270px, chữ khoảng 351px) |

Agent 2 soát riêng năm chỗ trên cùng bản, chỉ đọc, đều đạt: ô Ngày hóa đơn (PN00092), nút lọc *Chưa có số hóa đơn*, ô *Lô sắp hết hạn*
(2, khớp KB05 `expiring_days=30`), phiếu máy sinh PN00025 chỉ mở hai ô hóa đơn, màn Mã chưa có đơn vị.

Dữ liệu lượt này để lại trên dev: DEMO-DMH-FB2 (id 2416) có lần giao 1 (delivery 2104) nhận 20 Chai, đơn sang *Đã nhận*, sổ kho 0, nhãn
Lệch. FB1 không lưu gì. Chưa ghi đơn vị cho DEMO-FB-01.

Để chạy lại I2–I5 cần một ĐMH thử mới, kho là **kho thường đang bật sổ** (không phải DEGOCANTHO kho tổng), mã chưa có đơn vị tồn, ĐMH
ghi Chai.

### Lỗi nhỏ và câu hỏi thêm

| # | Chủ | Nội dung |
|---|---|---|
| L8-9 | Phần thu mua (A1 giao) | Màn đơn mua FB2 trước khi lưu: chân bảng dòng hàng ghi *Đã nhận: 64.800 đ* trong khi tiến độ giao 0/20. Agent 2 tìm ra gốc ở máy chủ: `purchase_order/serializer.py` khoảng dòng 310 tính tổng theo `amount - qty_received × price`, `amount` theo số đặt nên chưa nhận gì vẫn ra cả tiền đặt. Không phải lỗi giao diện |
| Q-I2 | Agent 5, A1 | ĐMH ghi kho tổng (DEGOCANTHO) mà Thu mua gõ số nhận thì số đó không bao giờ vào sổ, màn Nhận hàng hiện *Lệch* mà không có nút gỡ. Đúng thiết kế từ 7b8a734ab, nhưng đơn thật có ghi kho tổng không, và có cần câu báo chỉ cách (đổi kho của lần giao sang kho thường) không |

## Chạy lại I2–I5 trên DEMO-DMH-FB3 (kho thường) và trạng thái phần J (dev 250f53ac8, 25/12 chiều)

FB3 (id 2417) do A1 tạo: DEMO-FB-01 chưa có đơn vị tồn, 20 Chai, kho dòng là ngăn *Dego Cần Thơ* (id 5, bật sổ). Kho lần giao tự điền đúng
mã ngăn (id 5 và id 62 cùng tên hiển thị, đã đọc giá trị ô chọn).

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| I2 | Đạt | Màn đơn mua 2417, Thêm lần giao, SL nhận 20, Lưu đơn: PATCH 200; `stock_sync` lần giao 2105: một phần chờ 20 kho *Dego Cần Thơ*, `pending_qty` 20, `stock_qty` 0, `is_mismatch` false. Màn Nhận hàng 2417: *Sổ kho 0 · Chờ ghi 20*, câu đủ ba đoạn, không bị cắt: *... Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ: vào Kho › Mã chưa có đơn vị chọn đơn vị tồn cho mã, máy tự sang sổ phần chờ (nút Thử ghi lại sổ kho ở màn Nhận hàng chỉ để dự phòng). Không ghi lại lần nhận, kẻo số nhận bị cộng hai lần.* Chưa có phiếu kho |
| I3 | Đạt | Mã chưa có đơn vị, chỉ dòng DEMO-FB-01, chọn Chai, Ghi đơn vị (hộp hỏi lại, bấm Ghi một lần). Khung **xanh** (`border-emerald-500/40 bg-emerald-500/5`): *Đã ghi đơn vị cho 1 mã. 1 lần nhận đang chờ đã sang sổ kho.* POST `/api/stock/unit-suggestions/apply` 200, `receipt_sync` posted 1, pending 0. FB3 hết phần chờ, hết nhãn Lệch, *Sổ kho 20*, đúng một phiếu **PN00093** 20 Chai, số đã nhận vẫn 20. PN00093: Nhập mua, Đã xác nhận, kho Dego Cần Thơ, ghi chú *Tự sinh từ ĐMH DEMO-DMH-FB3 lần giao 1 (thu mua sửa 0 thành 20)*; lập phiếu *Hệ thống*, xác nhận là người bấm Ghi đơn vị. Phiếu tự vào luồng duyệt 2 chặng, đang chờ chặng 1 (không bấm Duyệt) |
| I4 | Không cần | Bản có f41d10c21; sau I3 nút Thử ghi lại không còn |
| I5 | Đạt | Phiếu kho tìm `DEMO-DMH-FB3`: *Tổng 1 phiếu*, PN00093 |

Kiểm phụ (chỉ đọc API): FB1 không đổi (nhận 0); FB2 không đổi (nhận 20, sổ 0, Lệch: đúng vì ghi kho tổng, A1 giữ làm mẫu Q-I2);
DEMO-B5-01 vẫn chưa có đơn vị.

Dữ liệu để lại trên dev: FB3 lần giao 2105 nhận 20 Chai, đơn *Đã nhận*; DEMO-FB-01 có đơn vị tồn Chai; PN00093 (id 93) chờ duyệt chặng 1/2.

**Phần J (7acbe8ddb):** đạt theo bài tự động SQLite + MySQL (Agent 4 chạy lại `test_tro_ly_ghi_lan_nhan_so_kho_cho_cr810.py` trên SQLite:
4 đạt). Kiểm tay qua cổng MCP: để sau theo quyết định chủ dự án 25/12; không ai xin khóa. Dữ liệu DEMO-DMH-FC1 / DEMO-FC-01 để nguyên.

| # | Chủ | Lỗi nhỏ |
|---|---|---|
| L8-10 | Màn đơn mua (A1 giao) | Lưu đơn có số nhận mà sổ kho phải chờ (mã chưa có đơn vị): màn đơn mua chỉ báo *Đã lưu đơn mua hàng*, không nói phần sổ kho đang chờ; câu báo chỉ thấy ở màn Nhận hàng. Thu mua dễ không biết |

## H6 và câu báo nhóm A, B, C (dev ERP và agent-hub ad3dcb35a, 25/12 14:10)

Agent 4 tự kiểm, chỉ đọc. Hạn mức nhúng hết trong ngày: không hỏi Trợ lý câu tra hướng dẫn, không chạy reindex.

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| H6 (L8-8) | Đạt | Phiếu kho ở 1440: chữ gợi ý *Tìm số phiếu, hóa đơn, mã hàng, ghi chú…* đọc đủ (chữ 193px trong ô 270px; ảnh phóng to thấy hết đến *ghi chú…*). Gõ chứng từ gốc `DEMO-DMH-FB3`: *Tổng 1 phiếu*, PN00093 |
| Câu báo nhóm A (e993f70c1), B (f7165b23d), C (5ca1284c6) | Đạt theo bài tự động; chưa kiểm tay | Các câu chỉ hiện khi có lỗi thật (phần chờ lỗi, không đủ tồn, thiếu loại nhập xuất...), muốn thấy trên màn phải ghi để tạo lỗi, lượt này không được ghi. Đọc DB dev (chỉ đọc): cả dev chỉ có 2 dòng `tab_po_receipt_delta`, không dòng nào đang chờ, nên không có màn sẵn để soi câu mới. Bài kiểm `test_cau_bao_kho_nhom_a/b/c`, `test_nhan_hang_ghi_lan_nhan`, `test_dong_bo_kho_sang_dmh` (SQLite, local): 44 đạt. Câu I1, I2 ở trên là câu nhóm A/B đã thấy thật trên màn (bản 250f53ac8) |

## Phần K: câu báo nhóm B, C kiểm tay (dev ad3dcb35a, A1 cho phép 25/12)

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| K1 | Đạt | PX00094 (Xuất khác nháp, Kho Lab Dego, HH00005 1.012 Cái, ghi chú *[DEMO] kiểm câu báo lượt 8 phần K*), Xác nhận một lần: hộp *Chưa xác nhận được phiếu*, *Sửa các lỗi dưới đây rồi xác nhận lại. Phiếu vẫn là nháp, tồn chưa đổi.*, câu *Dòng 1: Không đủ tồn: mã HH00005, Kho Lab Dego (ngăn Dùng được), thương hiệu DEGO, công ty CÔNG TY TNHH DEGO HOLDING: tồn 7, cần 1.012*. `POST /api/stock/docs/94/preview` 200, `posted: false`, luật 7 chặn. Phiếu vẫn Nháp. Dòng không lô và hàng của mình, nên ý *nêu lô, nêu chủ hàng* chưa thấy trên màn (bài tự động đã phủ) |
| K2 | Không đạt (câu chữ) | /inventory/receiving/2416 (FB2): *Sổ kho 0*, nhãn đỏ **Lệch**, rê chuột: *ĐMH đã nhận khác sổ kho cộng phần chờ, trước bật sổ và đã bỏ qua*. Ô Đã nhận rê chuột: *Đã nhận bên Thu mua, chưa có phiếu nhập kho cho lần giao này*. Không có câu nào nói kho tổng / kho vật lý, không chỉ cách gỡ |

PX00094 để lại ở Nháp, không xóa (xóa dữ liệu cần chủ dự án gật); nhờ A1 dọn.

### Câu còn tối nghĩa, đã gửi Agent 5 và A1

| # | Chỗ | Nguyên văn | Vì sao |
|---|---|---|---|
| L8-11 | Nhãn Lệch, màn Nhận hàng | *ĐMH đã nhận khác sổ kho cộng phần chờ, trước bật sổ và đã bỏ qua* | Công thức nội bộ; không nói lệch bao nhiêu, vì sao (lần giao ghi kho tổng nên không vào sổ), người dùng làm gì (đổi kho lần giao sang ngăn). Đi cùng Q-I2 |
| L8-12 | Câu Không đủ tồn | *... công ty CÔNG TY TNHH DEGO HOLDING: tồn 7, cần 1.012* | Lặp chữ *công ty*; không nói nên làm gì (giảm số xuất, xem tồn). Màn Tồn kho ghi HH00005 ở ngăn này 12 Cái mà câu ghi tồn 7: cần Agent 5 xem 5 Cái kia nằm đâu (lô, tình trạng, chủ hàng hay phần giữ chỗ) và câu có nên nói ra không |

## Phần L (nút Chọn quy cách) và xuất Excel theo lô (dev ERP và agent-hub 80388713a, 25/12 14:40)

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| L1 | Đạt | QCB2 (2419), thêm lần giao kho *Dego Cần Thơ* (ngăn id 5), nhận 5, Lưu đơn: PATCH 200, dòng chờ id 3 `needs_pack` true. Màn Nhận hàng: *Sổ kho 0 · Chờ ghi 5*, câu *Số nhận trên đơn đã lưu nhưng chưa biết 1 Thùng bằng bao nhiêu Cái của mã CPT0234 với nhà cung cấp này, nên chưa sang sổ kho: bấm Chọn quy cách trên dòng chờ ở màn Nhận hàng của đơn. Không ghi thêm lần nhận, kẻo số nhận bị cộng hai lần*, nút **Chọn quy cách** |
| L2 | Đạt một phần | Hộp *Chọn quy cách: CPT0234* nói rõ số trên đơn giữ nguyên. Gợi ý *1 Thùng = 200 Cái* kèm tên nhà khác (Thành Phát), rồi 100, 20, 30, 40, 50. Cẩm Hùng chưa có hệ số nên chưa thấy được ý *cùng nhà lên trước* |
| L3 | Đạt | Gõ 24, **Ghi vào sổ kho**: POST `/receipt-deltas/3/pack` 200 *Đã ghi vào sổ kho*, `doc_id` 95, `pending_count` 0. PN00095 *5 Thùng × 24, vào kho 120 Cái*, Từ ĐMH, Đã xác nhận. Dòng chờ mất, Đã nhận vẫn 5 |
| L4 | Không kiểm được qua màn | Nút mất sau L3 (đúng). Gọi lại POST bằng fetch trần: 401 (ứng dụng gửi token ở header). Không sinh phiếu thứ hai. Ý *bấm hai lần ra 400* theo bài tự động |
| L5 | Theo bài tự động | `test_chon_quy_cach_*` |
| L6 | Đạt | Thêm lần giao 2 nhận 5, Lưu đơn: tự sinh PN00096 120 Cái (`entry_factor` 24), không dòng chờ, Đã nhận 10, sổ tổng 240 Cái |
| X1 (R2) | Đạt, lệch nhỏ | c=67 *Xuất Excel tồn lô DEMO-T22*: `export_stock_report` KB05 `lot_no` DEMO-T22, rows 1, có nút Tải báo cáo. Câu trả lời không nói số dòng (model bỏ, `note` có dặn) |
| X2 (R4) | Đạt | c=68 *... đến ngày 20/12/2026*: KB03 `date_to` 2026-12-20, 31 dòng, câu *từ ngày 01/12/2026 đến ngày 20/12/2026* |

Dữ liệu để lại: QCB2 hai lần giao (2106, 2107), đơn *Đã nhận*; PN00095, PN00096 (120 Cái mỗi phiếu, Đã xác nhận); quy cách nhớ CPT0234
nhà Cẩm Hùng 1 Thùng = 24 Cái. Hội thoại Trợ lý c=67, c=68 (tệp id riêng của người hỏi, không tải).

## Phần M: đơn ghi kho vật lý, nhãn Lệch, Không đủ tồn (dev ERP và agent-hub e0dc46271, 25/12 15:10)

| Mã | Kết quả | Đọc trên màn |
|---|---|---|
| M1 | Đạt | FB2: nhãn Lệch rê chuột *Đơn đã nhận nhiều hơn sổ kho 20 Chai, phần này chưa vào sổ kho: bấm Ghi vào sổ kho để ghi bù*; `stock_gap_qty` 20. Nút **Ghi vào sổ kho 20 Chai** chỉ hiện khi mở dòng lần giao (L8-13) |
| M2 | Đạt | Hộp *Ghi vào sổ kho lần giao 1* nói rõ số trên đơn giữ nguyên. `POST /deliveries/2104/stock-fill` 200 *Đã ghi vào sổ kho*. PN00097 20 Chai, ngăn *Dego Cần Thơ* (id 5, ngăn Dùng được của DEGOCANTHO). Đã nhận vẫn 20, hết Lệch |
| M3 | Đạt | FB1 (kho dòng DEGOCANTHO), thêm lần giao nhận 10, Lưu đơn: PATCH 200, tự sinh PN00098 10 Chai vào ngăn id 5, không dòng chờ, không Lệch. Màn Nhận hàng *Đặt 50 · Đã nhận 10 · Còn lại 40*, *Sổ kho 10* |
| M4 | Đạt một phần | PX00094 Xác nhận: máy chặn, *Dòng 1: Không đủ tồn: mã HH00005, Kho Lab Dego (ngăn Dùng được), thương hiệu DEGO, của CÔNG TY TNHH DEGO HOLDING: tồn 7, cần 1.012*. Hết lặp chữ *công ty*. Không có đoạn *kho còn 5 của công ty khác*: theo mã, đoạn đó chỉ hiện khi công ty khác có tồn cùng khóa (ngăn, mã, thương hiệu, tình trạng, chủ hàng, lô), nên 5 Cái chênh nằm ở khóa khác. Đã báo Agent 5 dò (L8-12 còn mở phần này) |
| M5 | Theo bài tự động | Nhân bản đơn ra *Đã nhận: 0 đ* |
| M6 | Theo bài tự động | `test_dmh_ghi_kho_vat_ly_cr810.py` |

Dữ liệu để lại: PN00097 (FB2 ghi bù 20 Chai), PN00098 (FB1 lần giao 2108, 10 Chai), cả hai Đã xác nhận, chờ duyệt chặng 1/2; FB1 *Đang
nhận* 10/50; PX00094 vẫn Nháp.

| # | Chủ | Lỗi nhỏ |
|---|---|---|
| L8-13 | Agent 2 | Nhãn Lệch bảo *bấm Ghi vào sổ kho* nhưng nút nằm trong phần mở rộng của dòng lần giao; nên mở sẵn dòng khi có `stock_gap_qty` hoặc đổi câu |
