# Phiếu kiểm: thẻ đề xuất còn sau khi tải lại trang

## CẤM BẤM (đọc trước khi làm)

Luật đầy đủ ở [00-luat-chung-phieu-kiem.md](../../kiem-thu/00-luat-chung-phieu-kiem.md). Tóm tắt:

- Trên phiếu, ĐMH, lần nhận **không do lượt này lập**, KHÔNG bấm: **Duyệt, Từ chối, Trả về, Gửi kiểm duyệt lại, Xác nhận, Xác nhận
  vào sổ, Ghi lần nhận, Ghi, Lưu, Hủy phiếu, Hủy lần nhận, Bỏ qua phần chờ, Xóa, Ghi đơn vị, Áp dụng, Chọn nhanh**. Nút **Duyệt** của
  phiếu kho duyệt ngay khi bấm, không hỏi lại.
- Nút ghi được bấm trong lượt này: **Lập phiếu nháp**, chỉ ở dòng T3 (một lần) và T8 (hai lần trên
  **cùng một thẻ** của lượt: tab 1 một lần, tab 2 một lần). Nút **Bỏ qua** trên thẻ Trợ lý ở T6.
- Thẻ **Xác nhận vào sổ**, **Xác nhận sửa**, **Xác nhận xóa**, thẻ duyệt, thẻ lập bộ tài khoản: CHỈ NHÌN, KHÔNG BẤM.
- Không đụng DEMO-DMH-QC01, TM02, NM01, NM02, lô DEMO-L11, L12, seri DEMO-IC001 đến IC010, DEMO-SN001 đến SN010, DEMO-IT001 đến
  IT010, PD00035, PX00036, PN00067, PN00069.
- Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh*, không đăng xuất, không đụng tab không do mình mở.

## Thông tin lượt

| Mục | Nội dung |
|---|---|
| Bản | 0.2, 25/12/2026, Agent 6 viết từ [plan.md](plan.md) bản 0.2, **trước khi lập trình**; sửa theo [biên bản rà](bien-ban-ra.md). Tên nút mới phải đối chiếu lại với mã trước khi chạy |
| Môi trường | dev, tài khoản đã đăng nhập sẵn. Ghi mã bản ERP và agent-hub trước khi chạy |
| Bề rộng | 1440 x 900; riêng T2, T4 làm thêm ở 1024 x 768 |
| Ghi chú phiếu | *[DEMO] kiểm thẻ tải lại lượt N* |

**Điều kiện trước khi chạy (A1):** đã dựng cả ERP và dịch vụ AI, đã chạy migration ở hai cơ sở dữ liệu; **BM-037 đã lên dev** (ghi mã commit); mã CAN0002 còn tồn ở Dego Cần Thơ.

## Các dòng kiểm

Câu gõ dùng chung, gọi là **câu P**: *Lập phiếu xuất khác ở Dego Cần Thơ: CAN0002 1 cái, ghi chú [DEMO] kiểm thẻ tải lại lượt N*. Dego Cần Thơ
đã gắn công ty thì Trợ lý lấy công ty quản kho, không hỏi; còn hỏi thì trả lời *DEGO HOLDING* và ghi lại.

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| T1 | Trang `/assistant`, hội thoại mới, gõ câu P. Ghi giờ thẻ hiện | Thẻ *Đề xuất lập Phiếu xuất*, có nút **Lập phiếu nháp** và **Bỏ qua**. Chưa bấm nút nào |
| T2 | Chạy sau T1, trong vòng 10 phút: tải lại trang (F5). Làm ở 1440 rồi 1024 | Thẻ hiện lại dưới câu trả lời cuối; tóm tắt, cảnh báo, giả định giống hệt T1; nút **Lập phiếu nháp** sáng. Mất thẻ là Không đạt |
| T3 | Chạy sau T2, vẫn trong 10 phút: bấm **Lập phiếu nháp** một lần | *Đã lập phiếu kho PX... ở trạng thái Nháp, tồn chưa đổi*, nút **Mở phiếu**. Ghi mã phiếu |
| T4 | Chạy sau T3: tải lại trang. Làm ở 1440 rồi 1024 | Câu có đúng mã phiếu của T3 (dạng *Đề xuất này đã lập phiếu PX... trước đó, không lập thêm*), nút **Mở phiếu**. **Không có** nút Lập phiếu nháp |
| T5 | Chạy sau T3, trước T8. Màn Phiếu kho, tìm ghi chú *[DEMO] kiểm thẻ tải lại lượt N* | Đúng **một** phiếu, là phiếu của T3 |
| T6 | Hội thoại mới, gõ câu P, bấm **Bỏ qua**, rồi tải lại trang | Sau khi Bỏ qua thẻ mất. Sau khi tải lại thẻ **không** hiện lại |
| T7 | Hội thoại mới, gõ câu P, không bấm gì, chờ đủ **16 phút**, tải lại trang | Tóm tắt còn đọc được, câu báo *quá 15 phút* và cách làm tiếp. **Không có** nút Lập phiếu nháp |
| T8 | Mở hai tab cùng hội thoại mới có thẻ câu P. Tab 1 bấm **Lập phiếu nháp**; tab 2 (không tải lại) bấm **Lập phiếu nháp** | Tab 2 báo phiếu đã lập, **cùng mã** với tab 1. Màn Phiếu kho không có phiếu thứ hai của lần này |
| T9 | Bong bóng chat (mở từ màn Tồn kho): Trò chuyện mới, gõ câu P, tải lại trang, mở lại bong bóng | Bong bóng mở đúng hội thoại vừa rồi và có thẻ, nút sáng. Không bấm Lập phiếu nháp |
| T10 | Hội thoại ở T9: gõ *cảm ơn*, chờ trả lời, tải lại trang | Không còn thẻ (câu trả lời cuối không có đề xuất) |
| T11 | Hội thoại mới: *Xuất Excel tồn kho Dego Cần Thơ*, chờ nút **Tải báo cáo**, tải lại trang | Nút **Tải báo cáo** còn, ghi đúng tên tệp. CHỈ NHÌN, không tải tệp. Trợ lý không xuất tệp thì ghi *Không kiểm được* và nguyên văn câu trả lời |
| T12 | Mở hội thoại ở T4 vào hôm sau (hoặc sau ít nhất 1 giờ) | Vẫn báo đã lập phiếu, đúng mã; **không** báo quá hạn |
| T13 | Suốt lượt, xem Network | `/api/assistant/*` không có 5xx. `proposal-status` trả 200. Lần bấm Bỏ qua ở T6 có lệnh `DELETE .../offers` trả 200 (đi qua proxy). Mã ký không xuất hiện trên đường dẫn nào |

## Dòng không giao Agent kiểm

| # | Việc | Ai làm |
|---|---|---|
| N1 | Thẻ sửa phiếu, duyệt phiếu, xác nhận vào sổ, lập bộ tài khoản: bốn trạng thái sau khi tải lại; thẻ lập bộ tài khoản không có nút khi `proposal-status` lỗi | Bài kiểm tự động (vitest và pytest) |
| N2 | Người khác không đọc được thẻ của mình | Bài kiểm tự động |

## Trả về

- Bảng kết quả: Đạt / Không đạt / Không kiểm được kèm lý do; Không đạt thì ghi bước tái hiện.
- Nguyên văn câu trên thẻ ở T4, T7, T8 (tab 2).
- Mã phiếu đã lập ở T3, T8 để A1 dọn.
- Lỗi API kèm giờ máy.
