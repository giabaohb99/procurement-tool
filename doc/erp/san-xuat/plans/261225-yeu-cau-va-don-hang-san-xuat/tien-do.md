# Tiến độ: Yêu cầu sản xuất và Đơn hàng sản xuất

Bảng này để chủ dự án nắm nhanh việc đang ở đâu. A1 cập nhật mỗi khi có một mốc (một phần được đẩy, rà xong, dựng dev). Chi tiết nằm ở [plan.md](plan.md), [dieu-kien-nghiem-thu.md](dieu-kien-nghiem-thu.md), [phieu-kiem.md](phieu-kiem.md).

**Cập nhật gần nhất:** 28/12/2026, 13:10. (Các giờ ghi ở bản trước của tệp này là A1 ước lượng sai, không xem đồng hồ; nay đã sửa theo giờ thật của các lượt dựng.)

## 1. Nhìn nhanh

**Toàn bộ đợt này: `██████████ 99%`** (26/12: 88%; sáng 28/12: 93%). Phần còn lại là chủ dự án bấm thử

| Phần việc | Tỷ trọng | Máy chủ | Màn hình | Agent 4 rà | Trên dev | Tổng | Còn lại |
|---|---|---|---|---|---|---|---|
| **Duyệt nhiều nhánh** | 15% | 100% | 100% | 100% | 92% | `██████████ 98%` | Bấm lại trên dev đạt: nghỉ phép, phiếu kho (chặng 1), đặt xe (tới bước điều phối). Hai bước sau cần tài khoản mang tên người thật nên không bấm |
| **Yêu cầu sản xuất** | 20% | 100% | 100% | 100% | 95% | `██████████ 99%` | Bấm thật trên dev: đạt. Còn chủ dự án bấm thử |
| **Đơn hàng sản xuất (tới bước gửi nơi gia công)** | 35% | 100% | 100% | 100% | 95% | `██████████ 99%` | Bấm thật trên dev: đạt; năm lỗi nhỏ đã sửa và bấm lại đạt. Còn chủ dự án bấm thử |
| **Nhập kho (lần nhập sinh phiếu kho)** | 20% | 98% | 100% | 100% | 95% | `██████████ 98%` | Bấm thật trên dev: đạt, gồm tồn các ngày đã qua. Còn một ca đổi ngày khi đã trả hàng, để đợt sau (mục 1.1) |
| **Tiến độ sản xuất và bản in danh sách hàng cần nhận** | 10% | 100% | 100% | 100% | 95% | `██████████ 99%` | Bấm thật trên dev: đạt, xuất và in được Excel. Còn chủ dự án bấm thử |

### 1.1 Lỗi còn mở

| Lỗi | Mức | Tình trạng |
|---|---|---|
| Đã trả hàng một phần thì đổi ngày lần nhận về có thể bị báo *Không đủ tồn* dù hợp lệ. Đường vòng: bỏ trả hàng, đổi ngày, ghi lại trả hàng | Vừa, số không sai | Có bản thiết kế, làm đợt sau |

Đã sửa và bấm lại đạt trên dev ngày 28/12: số nhận về âm; hủy tay phiếu nhận do đơn sinh ra; đổi ngày lần nhận về; tồn các ngày đã qua khi sửa lần nhập; các câu nhắc; thanh toán gia công từ lập tới chi; năm lỗi nhỏ ở màn; menu đổi tài khoản; ô Người nghỉ. Kết quả từng ca ở [ket-qua-bam-dev-2812.md](ket-qua-bam-dev-2812.md).

**Soát sổ kho trên dev lúc 11:11:** 90 lần nhập, không lần nào lệch với sổ kho.

### 1.2 Kết quả bấm thật sáu kịch bản trên dev (Agent 4, 28/12, bản 90f31cef4)

| Kịch bản | Kết quả |
|---|---|
| Đi trọn một đơn | Đạt |
| Hàng về thiếu, sửa số, đóng đơn | Đạt (ca số nhận về âm đã sửa, bấm lại đạt trên bản 0d3de19d9) |
| Quên thông tin bắt buộc | Đạt |
| Xem đơn nhiều lần nhập | Đạt |
| Quyền xem | Đạt |
| Thanh toán cho nơi gia công | Đạt, YCTT00202 3.780.000 đ |

**Cách tính.** Mỗi phần việc đi qua bốn bước, mỗi bước một phần tư: máy chủ xong, màn hình xong, Agent 4 rà không còn lỗi chặn, lên dev và bấm thật đạt. Bước làm dở là số A1 ước lượng theo các hạng mục đã xong so với còn lại ở cột *Còn lại*, không phải số đo chính xác. Số tổng của cả đợt là trung bình có tỷ trọng; tỷ trọng theo khối lượng việc A1 ước lượng. Con số chỉ lên 100% khi đã bấm thật trên dev, nên mã đẩy xong mà chưa rà, chưa lên dev thì mới được một nửa.

**Chuẩn bị kiểm thử: đủ.** Phiếu kiểm đã có (hơn 130 mục so màn với bản mẫu, hơn 40 thao tác, 28 ca quyền); kịch bản sinh dữ liệu lớn và đo tốc độ đã sẵn; bộ bài kiểm duyệt cũ của tám loại chứng từ đã có mốc: không có bài đỏ có sẵn.

**Mở thêm trưa 26/12, tính riêng: Công nợ nơi gia công `█████████░ 95%`.** Đã lên dev trọn vòng: khoản phải trả, lập yêu cầu thanh toán, Quản lý sản xuất duyệt, giữ số khi bỏ lần nhập. Bên Sản xuất không thấy công nợ mua hàng (Agent 4 rà mã, Agent 6 đo 82 phép gọi). Còn: giới hạn nguồn gắn vào vai trước khi lên prod (plan điều 55). Không cộng vào số của đợt.

**Tốc độ trên dữ liệu lớn** (Agent 3 đo hai lượt: 50.000 yêu cầu, 100.000 đơn, hơn một triệu lần nhập): danh sách yêu cầu, chi tiết đơn, popup dòng, thẻ duyệt, tệp, thẻ Công nợ, Tiến độ đều trong ngưỡng. Danh sách đơn đã về 216 ms (ngưỡng 300), lọc đơn trễ 188 ms. Lưu 20 lần nhập đã đổi cách làm theo điều 53: lưu xong ngay, rồi ghi sổ từng lần, mỗi lần khoảng 216 ms. Trao đổi và Lịch sử thao tác đã sửa xong.

**Dữ liệu thử nhiều ca: đã có trên dev.** 31 yêu cầu, 67 đơn, 2 yêu cầu thanh toán (hai đợt), tạo qua đúng hàm nghiệp vụ (Agent 3). Bảng tra chứng từ nào minh họa ca nào, mở bằng tài khoản nào: [bang-tra-du-lieu-thu-dev.md](bang-tra-du-lieu-thu-dev.md). Hướng dẫn bấm thử cho chủ dự án: [huong-dan-bam-thu.md](huong-dan-bam-thu.md). Agent 6 đã bấm trọn trên máy chủ tạm: 40 trên 41 bài đạt, còn bài C4 (lộ đơn giá).

**Đợt sau, không tính vào số trên: 0%.** Mẫu in riêng theo nơi gia công, tải bộ hồ sơ, phiếu xuất vật tư từ đơn, chuyển đơn dở từ sheet.

## 2. Ai làm gì ngày 28/12

Máy tắt từ 17:49 ngày 26/12 tới sáng 28/12 nên trong thời gian đó không có việc nào chạy.

| Agent | Việc ngày 28/12 |
|---|---|
| Agent 5 (máy chủ) | Danh sách đơn về dưới 300 ms; cờ cho nút *Ghi nhận chi* và *Ghi sổ tiếp*; giới hạn nguồn gắn vào vai (điều 55); lỗi BM-039; bài kiểm nhiều người cùng lúc còn thiếu |
| Agent 3 (máy chủ) | Lỗi nhẹ: giảm số *Nhận về* khi đã có *Trả hàng* thì báo thiếu tồn |
| Agent 2 (màn hình) | Ẩn nút *Ghi nhận chi*, *Hoàn tiền* theo cờ máy chủ (điều 56) |
| Agent 6 (màn hình) | Chờ góp ý của chủ dự án sau khi bấm thử |
| Agent 4 (kiểm thử) | Bấm thật trên dev, gồm ba loại chứng từ cũ: nghỉ phép, đặt xe, phiếu kho |

## 3. Mốc kế tiếp

1. **Chủ dự án bấm thử trên dev** (bản fb4e9a2ff) theo [huong-dan-bam-thu.md](huong-dan-bam-thu.md), tra chứng từ ở [bang-tra-du-lieu-thu-dev.md](bang-tra-du-lieu-thu-dev.md).
2. Agent 4 bấm thật trên dev theo phiếu kiểm.
3. Sửa góp ý cùng các việc ở mục 2, dựng dev một lượt, rồi nghiệm thu theo điều kiện xong.
4. Lên prod: chưa có ngày. A1 lập kế hoạch riêng khi chủ dự án yêu cầu.

## 4. Đang chờ chủ dự án

1. Bấm thử trên dev và báo chỗ chưa đúng ý.
2. Xem các điều A1 chốt thay ở plan mục 15, điều 11 tới 56. Đáng xem nhất: 14, 19, 30, 33.

Bốn câu hỏi ngày 26/12 đã có trả lời, ghi ở plan điều 57. Các chứng từ ghi chú *DXTEST* (14 đơn, 17 yêu cầu) do một máy khác trong mạng văn phòng tạo chiều 26/12, lần cuối 17:46; chưa xóa.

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
| Thẻ Vật tư đã xuất, nút Tải bộ hồ sơ, mẫu in riêng theo nơi gia công | Có trên bản mẫu | **Chưa có** | Xếp ở đợt sau |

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
| 28/12 13:09 | **Dựng dev lượt mười lăm** (bản fb4e9a2ff): đổi tài khoản nhanh vẽ lại màn, gợi ý quy cách cho Chuyên viên, câu nhắc khi nhân bản dòng |
| 28/12 12:34 | **Dựng dev lượt mười bốn** (bản 39c0325b9): nút *Nhân bản* ở Yêu cầu, Đơn hàng và dòng hàng (plan điều 58); bấm thật trên dev đạt đủ |
| 28/12 11:51 | **Dựng dev lượt mười ba** (bản 83235b773): giờ ở Đặt xe, màn sau khi duyệt đơn nghỉ |
| 28/12 11:11 | **Dựng dev lượt mười hai** (bản d218767af): số tồn cuối tháng đúng khi sửa lần nhập ngày cũ, chống lệch khi hai người cùng ghi kho, menu đổi tài khoản gọn |
| 28/12 10:35 | **Dựng dev lượt mười một** (bản 2eab549bc): đổi ngày lần nhận về đúng tồn từng ngày, thanh toán khớp khoản nợ đúng công ty, thêm các câu nhắc |
| 28/12 09:56 | **Dựng dev lượt mười** (bản 0d3de19d9): chặn nhận về âm, khóa phiếu kho do đơn sinh ra, giới hạn xem công nợ theo vai, đổi tài khoản đứng nguyên trang, năm lỗi nhỏ, danh sách đơn nhanh hơn |
| 28/12 08:40 | **Dựng dev lượt chín** (bản 90f31cef4): ẩn nút *Ghi nhận chi*, *Hoàn tiền* với bên Sản xuất; giảm được số *Nhận về* khi đã có *Trả hàng*. Agent 4 bắt đầu bấm sáu kịch bản trên dev |
| 26/12 17:33 | **Dựng dev lượt tám** (bản de5cccdc6): lưu nhiều lần nhập có tiến độ, thanh toán nơi gia công, Rút lại, in đơn dài, che đơn giá, vá BM-038, dữ liệu thử đợt 3 |
| 26/12 15:33 | **Dựng dev lượt bảy** (bản 1bbdbd506): sửa lỗi nhiều người cùng lúc, các màn Đơn hàng sau lượt soát, dữ liệu thử đợt 2, tài khoản SX_TPKD2 |
| 26/12 14:50 | **Dựng dev lượt sáu** (bản 72cd2fa4b): nút In, công nợ nơi gia công, bản sửa nhập kho đợt đầu; nạp bộ dữ liệu thử nhiều ca |
| 26/12 12:40 | **Dựng dev lượt năm** (bản b1ecebd00): Nhập kho và Tiến độ chạy máy chủ thật; cả năm phần không còn dữ liệu mẫu |
| 26/12 12:31 | **Dựng dev lượt bốn** (bản 3808ada54): các màn Đơn hàng chạy trên máy chủ thật, sửa công ty của yêu cầu |
| 26/12 11:38 | **Dựng dev lượt ba** (bản 8abfce60c): phần duyệt nhiều nhánh, sửa múi giờ, máy chủ Đơn hàng có luồng duyệt bảy bộ phận |
| 26/12 10:44 | Phần duyệt nhiều nhánh của Agent 3 lên erp-v2 (chưa lên dev) |
| 26/12 10:26 | **Phần Yêu cầu sản xuất lên dev** (bản 390bdee57); 15 tài khoản thử, luồng duyệt một bước, 9 nơi gia công, 5 mã thành phẩm mẫu |
