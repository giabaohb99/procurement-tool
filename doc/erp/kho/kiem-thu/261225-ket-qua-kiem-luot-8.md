# Kết quả kiểm lượt 8 (25/12/2026)

Phiếu: [261225-phieu-kiem-luot-8.md](261225-phieu-kiem-luot-8.md) bản 0.5. Dev v2 `deverp.degoholding.vn`, chân trang *2.35.0 · máy chủ
5606297c8 · build 25/12/2026 11:46*; agent-hub 960acb4cf. Hai agent kiểm chạy song song 11:45 đến 12:13: một agent phần A, B, C, F; một agent
phần D, E. Phần G chưa chạy (chờ lượt dựng kế).

## Tóm tắt

- **Lỗi chặn: không có.**
- Đạt: A1–A4, B1–B2, C1–C3, F1–F3, D1, D3, D4, T1–T10, T13.
- Không kiểm được: A5 (theo phiếu), D2 (Trợ lý không hỏi lại), T11 (Trợ lý trả lời rỗng). Chưa tới giờ: T12. Chưa chạy: phần G.
- Lỗi nhỏ: 6 (bảng cuối).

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
