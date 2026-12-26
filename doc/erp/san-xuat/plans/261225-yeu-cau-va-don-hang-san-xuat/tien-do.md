# Tiến độ: Yêu cầu sản xuất và Đơn hàng sản xuất

Bảng này để chủ dự án nắm nhanh việc đang ở đâu. A1 cập nhật mỗi khi có một mốc (một phần được đẩy, rà xong, dựng dev). Chi tiết nằm ở [plan.md](plan.md), [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md), [phieu-kiem.md](phieu-kiem.md).

**Cập nhật gần nhất:** 26/12/2026, khoảng 20:30.

## 1. Nhìn nhanh

**Toàn bộ đợt này: `████████░░ 83%`**

| Phần việc | Tỷ trọng | Máy chủ | Màn hình | Agent 4 rà | Trên dev | Tổng | Còn lại |
|---|---|---|---|---|---|---|---|
| **Duyệt nhiều nhánh** | 15% | 100% | 100% | 100% | 50% | `█████████░ 88%` | **Đã lên dev** (bản 8abfce60c). Bộ bài kiểm duyệt cũ 1.816 đạt, 0 đỏ. Còn Agent 4 bấm thật tám loại chứng từ cũ trên dev |
| **Yêu cầu sản xuất** | 20% | 100% | 100% | 100% | 75% | `█████████░ 94%` | Agent 4 bấm thật trên dev: đạt gần hết. Còn một lỗi chặn đang sửa (ô Công ty chỉ được chọn trong phạm vi của người lập, điều 42) và phần chưa thử được vì chờ màn Đơn hàng. Bản sửa múi giờ đã lên dev |
| **Đơn hàng sản xuất (tới bước gửi nơi gia công)** | 35% | 100% | 100% | 75% | 50% | `████████░░ 81%` | Đã lên dev, chạy máy chủ thật. Danh sách đơn còn 401 ms trên dữ liệu lớn (ngưỡng 300), Agent 5 sửa. Agent 2 soát lượt cuối so với bản mẫu. Còn Agent 4 và chủ dự án bấm thật |
| **Nhập kho (lần nhập sinh phiếu kho)** | 20% | 100% | 100% | 50% | 50% | `████████░░ 75%` | Lỗi lập trùng phiếu, số trên đơn thiếu, *Nhận về kho* đã có bản sửa. **Agent 4 tìm thêm hai lỗi nhiều người cùng lúc:** tách hoặc sửa đơn lúc người khác đang ghi sổ thì báo lỗi máy chủ; đóng đơn lúc người khác đang lưu thì lần nhập lọt vào đơn đã đóng. Agent 5 và Agent 3 sửa theo một thứ tự khóa chung. Tốc độ: 20 lần nhập mất 3,6 giây, đổi sang lưu trước rồi ghi sổ lần lượt có hiện tiến độ (plan điều 53) |
| **Tiến độ sản xuất và bản in danh sách hàng cần nhận** | 10% | 100% | 100% | 50% | 50% | `████████░░ 75%` | Màn Tiến độ đã lên dev chạy số thật. Nút In và trang in Danh sách hàng cần nhận đã đẩy, lên dev ở lượt kế. Còn rà và bấm thật |

**Cách tính.** Mỗi phần việc đi qua bốn bước, mỗi bước một phần tư: máy chủ xong, màn hình xong, Agent 4 rà không còn lỗi chặn, lên dev và bấm thật đạt. Bước làm dở là số A1 ước lượng theo các hạng mục đã xong so với còn lại ở cột *Còn lại*, không phải số đo chính xác. Số tổng của cả đợt là trung bình có tỷ trọng; tỷ trọng theo khối lượng việc A1 ước lượng. Con số chỉ lên 100% khi đã bấm thật trên dev, nên mã đẩy xong mà chưa rà, chưa lên dev thì mới được một nửa.

**Chuẩn bị kiểm thử: đủ.** Phiếu kiểm đã có (hơn 130 mục so màn với bản mẫu, hơn 40 thao tác, 28 ca quyền); kịch bản sinh dữ liệu lớn và đo tốc độ đã sẵn; bộ bài kiểm duyệt cũ của tám loại chứng từ đã có mốc: không có bài đỏ có sẵn.

**Mở thêm chiều 26/12, tính riêng: Công nợ nơi gia công `█████░░░░░ 50%`.** Máy chủ đã đẩy (Agent 5): khoản phải trả sinh từ nhập thành phẩm, mẫu, dư; thuế suất theo nơi gia công; khoản thuộc công ty của đơn và phòng của người phụ trách đơn; ba nguồn nợ cũ của Thu mua không đổi, bộ bài kiểm công nợ hiện có chạy lại không bài nào đỏ. Thẻ Công nợ trên đơn đã dựng (Agent 2), chờ bật sang máy chủ thật. Chưa rà, chưa lên dev. Không cộng vào số của đợt.

**Tốc độ trên dữ liệu lớn** (Agent 3 đo hai lượt: 50.000 yêu cầu, 100.000 đơn, hơn một triệu lần nhập): danh sách yêu cầu, chi tiết đơn, popup dòng, thẻ duyệt, tệp, thẻ Công nợ, Tiến độ đều trong ngưỡng. Còn vượt: danh sách đơn 401 ms; lưu 20 lần nhập 3,6 giây (đổi cách làm theo điều 53); hai đường dùng chung của cả ERP là Trao đổi (15 câu truy vấn) và Lịch sử thao tác (300 câu, 341 ms), Agent 3 sửa.

**Dữ liệu thử nhiều ca trên dev** (chủ dự án dặn): Agent 3 đang viết bộ mẫu (khoảng 17 yêu cầu, 22 đơn, đủ 18 trạng thái, các ca duyệt, nhập kho, đóng, hủy) kèm bảng tra chứng từ nào minh họa ca nào. Chạy trên dev ở lượt dựng kế.

**Đợt sau, không tính vào số trên: 0%.** Mẫu in riêng theo nơi gia công, tải bộ hồ sơ, phiếu xuất vật tư từ đơn, chuyển đơn dở từ sheet.

## 2. Ai đang làm gì

| Agent | Đang làm | Việc kế |
|---|---|---|
| Agent 5 (máy chủ) | Hai lỗi nhiều người cùng lúc mới (thứ tự khóa chung) | Hai lỗi công nợ, quyền lập và duyệt yêu cầu thanh toán cho bên Sản xuất, lưu trước ghi sổ sau, danh sách đơn |
| Agent 3 (máy chủ) | Bộ dữ liệu thử nhiều ca cho dev, kèm bảng tra; hàm sinh phiếu kho theo thứ tự khóa chung | Sửa hai đường chung chậm (Trao đổi, Lịch sử thao tác) |
| Agent 2 (màn hình) | Bật thẻ Công nợ sang máy chủ thật; soát màn trên máy chủ tạm ở hai khổ (chờ chủ dự án cho phép đăng nhập tài khoản thử trong phiên của nó) | Sửa chỗ lệch |
| Agent 6 (màn hình) | Đo lại kịch bản nhiều người ghi cùng lúc và ca Nhận về; bấm nút In và trang in | Hết việc đã giao |
| Agent 4 (kiểm thử) | Bấm thật các loại chứng từ cũ trên dev có phần duyệt nhiều nhánh (đang chờ chủ dự án đăng nhập lại phiên dev) | Rà mã phần duyệt nhiều nhánh, hàm sinh phiếu kho |

## 3. Mốc kế tiếp

1. **Chủ dự án bấm thử trọn luồng trên dev** (bản b1ecebd00): yêu cầu, đơn, duyệt bảy bộ phận, nhập kho, tiến độ. Tài khoản thử trong menu đổi tài khoản nhanh, nhóm Sản xuất, mật khẩu bằng mã. Dùng công ty DEGO Holding (công ty duy nhất trên dev có kho nhà đã bật sổ).
2. Agent 3 và Agent 5 sửa lỗi nhiều người ghi nhập kho cùng lúc (ưu tiên số một), rồi ba lỗi máy chủ của nhập kho; Agent 3 đo tốc độ trên dữ liệu lớn.
3. Agent 4 bấm thật trên dev (cần chủ dự án đăng nhập lại phiên dev của Agent 4): các loại chứng từ cũ, rồi Đơn hàng và Nhập kho theo phiếu kiểm.
4. Dựng dev lượt cuối của đợt khi ba việc ở mục 2 xong, rồi nghiệm thu theo điều kiện xong.

## 4. Đang chờ chủ dự án

- Đăng nhập lại khung trình duyệt dev trong phiên Agent 4 (đang ở trang đăng nhập).
- Trả lời phiên Agent 2: cho phép đăng nhập tài khoản thử SX_* trên máy chủ tạm của nó để soát màn.
- Bấm thử phần Yêu cầu sản xuất trên dev và báo chỗ chưa đúng ý.
- Phiên Agent 3 và Agent 6 hiện nhãn chờ trả lời một hộp hỏi.
- Xem các điều A1 chốt thay ở plan mục 15, điều 11 tới 53; thấy sai thì báo. Điều đáng xem nhất: điều 14 (đổi nơi gia công hoặc công ty thì bảy bộ phận duyệt lại), 19 (nút Bỏ phần còn lại), 30 (Quản lý làm được mọi việc của Chuyên viên), 33 (thương hiệu bắt buộc khi gửi duyệt).

## 5. Chỗ màn hình cố ý khác bản mẫu đã duyệt

Agent 2 đã đối chiếu các màn Đơn hàng với bản mẫu 1.1 và sửa các chỗ lệch do lỗi. Các chỗ dưới đây khác bản mẫu **có chủ ý**; chủ dự án thấy không hợp thì báo.

| Chỗ | Bản mẫu | Màn thật | Vì sao |
|---|---|---|---|
| Nút Xuất Excel | Ở đầu trang | Ở thanh công cụ của bảng | Theo khung ERP, giống màn Đơn mua hàng |
| Thứ tự nút | Lưu trước Hủy | Nút chính đứng cuối (Hủy rồi Lưu; Gửi duyệt đứng sau Đổi trạng thái) | Theo luật nút của khung ERP |
| Danh sách đơn | Chỉ có hàng lọc của bản mẫu | Thêm lọc nhanh *Chờ tôi duyệt* và *Lọc thêm* (người phụ trách, khoảng ngày) | Plan điều 11 |
| Thẻ Chờ lên đơn | Bảng dòng chờ | Thêm ô tìm, lọc công ty, lọc nơi mong muốn, xem dòng đã bỏ, nút *Bỏ phần còn lại* và *Hoàn lại* | Plan điều 19, 34 |
| Hộp Đổi trạng thái | Chọn được cả 18 trạng thái | Chia hai nhóm; *Hoàn thành* không chọn tay, phải bấm *Đóng đơn* | Plan điều 5; đóng đơn mới kiểm số nhận |
| Lưới bảy bộ phận | Chữ *Thông tin bộ phận đã ghi* | Chữ *Xem thông tin bộ phận* | Chữ cũ hiện cả khi bộ phận chưa ghi gì |
| Hộp xóa ngày gửi | Không có | Hỏi ba lựa chọn | Plan điều 26 |
| Bộ phận duyệt khi còn ô trống | Không hỏi | Hỏi *Vẫn duyệt?* | Plan điều 40 |
| Câu nhắc vàng và lỗi tại ô | Không có | Có, không chặn | Plan điều 37, 38, 46 |
| Thẻ Vật tư đã xuất, thẻ Công nợ, nút Tải bộ hồ sơ, mẫu in riêng theo nơi gia công | Có trên bản mẫu | **Chưa có** | Xếp ở đợt sau |

## 6. Việc đã gác

- Chuyển đơn đang làm dở từ sheet sang ERP: làm sau, theo ý chủ dự án ngày 26/12. Bản phác giữ ở [thiet-ke-chuyen-don-tu-sheet.md](thiet-ke-chuyen-don-tu-sheet.md).
- Lát 2: mẫu in riêng theo nơi gia công, tải bộ hồ sơ, phiếu xuất vật tư từ đơn.

## 7. Nhật ký mốc

| Ngày giờ | Mốc |
|---|---|
| 25/12 | Chủ dự án duyệt bản mẫu màn hình |
| 26/12 sáng | Có đủ thiết kế dữ liệu, tài liệu API; chia việc theo tính năng cho năm agent |
| 26/12 | Khung giao diện chung; bảng dữ liệu và ba khóa quyền; bốn màn Yêu cầu; màn Tiến độ |
| 26/12 | API Yêu cầu sản xuất, rà đạt, thử ráp thật khớp |
| 26/12 | Màn danh sách đơn, thẻ Chờ lên đơn, trang tạo và sửa đơn; API Đơn hàng phần một |
| 26/12 khoảng 17:10 | **Dựng dev lượt năm** (bản b1ecebd00): Nhập kho và Tiến độ chạy máy chủ thật; cả năm phần không còn dữ liệu mẫu |
| 26/12 khoảng 16:45 | **Dựng dev lượt bốn** (bản 3808ada54): các màn Đơn hàng chạy trên máy chủ thật, sửa công ty của yêu cầu |
| 26/12 khoảng 14:00 | **Dựng dev lượt ba** (bản 8abfce60c): phần duyệt nhiều nhánh, sửa múi giờ, máy chủ Đơn hàng có luồng duyệt bảy bộ phận |
| 26/12 khoảng 12:15 | Phần duyệt nhiều nhánh của Agent 3 lên erp-v2 (chưa lên dev) |
| 26/12 khoảng 11:35 | **Phần Yêu cầu sản xuất lên dev** (bản 390bdee57); 15 tài khoản thử, luồng duyệt một bước, 9 nơi gia công, 5 mã thành phẩm mẫu |
