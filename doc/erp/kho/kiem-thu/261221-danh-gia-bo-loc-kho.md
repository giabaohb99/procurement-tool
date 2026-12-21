# Đánh giá bộ lọc các màn danh sách Kho theo việc hằng ngày (bao-CR-810)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 21/12/2026 | Agent 3 (soát dev) | Nháp | bao-CR-810 |

Câu hỏi của chủ dự án: *với thao tác người dùng thì bộ lọc hiện tại đã đủ chưa*. Soát trên dev
(`deverp.degoholding.vn`, máy chủ `3bc8ae3ae`, bản 2.34.0) và đối chiếu mã `frontend-v2/src/modules/inventory`. Không
sửa mã. Đóng ba vai: thủ kho, kế toán kho, quản lý / thu mua.

## Mục lục

1. [Bộ lọc đang có trên từng màn](#1-bộ-lọc-đang-có-trên-từng-màn)
2. [Câu hỏi hằng ngày theo vai](#2-câu-hỏi-hằng-ngày-theo-vai)
3. [Lọc thừa, khó hiểu, lệch tên giữa các màn](#3-lọc-thừa-khó-hiểu-lệch-tên-giữa-các-màn)
4. [Đề xuất xếp ưu tiên](#4-đề-xuất-xếp-ưu-tiên)
5. [U5: cách gọi đã chốt và lý do](#5-u5-cách-gọi-đã-chốt-và-lý-do)

## 1. Bộ lọc đang có trên từng màn

| Màn | Ô tìm (tìm theo gì) | Ô lọc |
|---|---|---|
| Nhận hàng theo ĐMH | số ĐMH, mã MISA, nhà cung cấp, mã hàng | Kho nhận · Công ty · Thương hiệu · Tình trạng nhận (Chờ nhận / Nhận một phần / Đã nhận đủ) |
| Phiếu kho | số phiếu, số hóa đơn, chứng từ gốc (không tìm theo mã hàng) | Loại phiếu · Trạng thái (Nháp và đã xác nhận / Đang vận chuyển / Mọi trạng thái / Nháp / Đã xác nhận / Đã hủy) · Loại nhập xuất · Kho · Kho đến (khi xem phiếu chuyển) · Công ty · Nhà cung cấp · Người lập (có *Phiếu tôi lập*) · Ngày phiếu; nút *Đang vận chuyển (N)* |
| Kho tổng | mã, tên hàng | Công ty · Loại mã · Phân loại · Thương hiệu (có *chưa gắn*) · Có hàng ở kho · Chỉ mã thiếu · Chỉ mã có lỗi |
| Tồn kho | mã, tên hàng | Xem theo (Theo mã / Theo kho / Chỉ Lỗi / Chỉ Chờ hủy / Chỉ Giữ hộ) · cùng bộ lọc với Kho tổng, thêm Kho |
| Chi tiết mã | không | Kho (Đang xem tại) · Công ty · kỳ của biểu đồ (90 ngày / Quý / 6 tháng / Năm / Tự chọn) · kỳ của bảng phiếu |
| Danh mục kho | mã, tên, mã liên kết, địa chỉ | Loại địa điểm · Công ty · Tỉnh / thành · Trạng thái · Chỉ kho có mã thiếu |
| Loại nhập xuất | mã, tên loại | Loại phiếu · Trạng thái · Đổi ngăn |
| KB02 Sổ giao dịch | số phiếu, chứng từ gốc | Từ / đến ngày · Kho · Mã hàng · Thương hiệu · Tình trạng · Loại phiếu · Loại nhập xuất |
| KB03 Xuất nhập tồn theo kỳ | không | Từ / đến ngày · Kho · Thương hiệu · Loại mã · Phân loại · Mã hàng · Tình trạng hàng · Một dòng là |
| KB05 Tồn theo lô và hạn dùng | không | Kho · Mã hàng · Thương hiệu · Hết hạn trong N ngày · Chỉ lô hết hạn · Chỉ lô không dùng được |
| KB06 Cần đặt thêm | không | Kho · Nhà cung cấp, nơi gia công · Loại mã · Phân loại · Chỉ dòng cần đặt |
| KB07 Tuổi tồn và chi phí lưu kho | không | Kho · Thương hiệu · Phân loại · Nhóm |
| KB08 Tồn tại nơi gia công | không | Nơi gia công · Thương hiệu · Mã hàng · Chủ hàng · Cách xem |
| KB12 So phiếu nhập kho với ĐMH | không | Loại lệch · Kho · Từ / đến ngày |
| KB13 Sổ tổng theo kho tổng | không | Kho tổng · Thương hiệu · Mã hàng · Chỉ hàng đang đi đường · Từ / đến ngày |
| KB14 Bảng kê gửi kế toán | không | Từ / đến ngày · Công ty · Kho · Loại phiếu · Hiện cả chuyển trong cùng kho vật lý |
| KB15 Hàng lỗi và chờ tiêu hủy | không | Kho · Loại · Phân loại |
| KB16 Giá trị tồn theo kho | không | Công ty · Phân loại |

Còn một màn cũ `/inventory/stock` (`inventory-list-page.tsx`) vẫn có đường vào nhưng không nằm trong menu, bộ lọc kiểu
khác hẳn (*Tất cả kho*, *Trạng thái tồn*).

## 2. Câu hỏi hằng ngày theo vai

Ký hiệu: **Được** = một bước lọc; **Nhiều bước** = trả lời được nhưng phải đi vòng; **Không** = không trả lời được bằng
bộ lọc.

### Thủ kho

| Câu hỏi | Kết quả | Cách làm hiện tại / thiếu gì |
|---|---|---|
| Hôm nay (tuần này) đơn nào hẹn giao về kho tôi | **Không** | Nhận hàng có cột *Hẹn giao gần nhất* nhưng không lọc theo ngày, cũng không bấm xếp được cột đó |
| Hôm nay tôi đã nhận / xuất gì | Được | Phiếu kho: Ngày phiếu = hôm nay, Kho = kho tôi |
| Phiếu nào tôi lập còn nháp | Được | Phiếu kho: Người lập = Phiếu tôi lập, Trạng thái = Nháp |
| Mã X còn bao nhiêu ở kho tôi | Được | Tồn kho: tìm mã, chọn Kho. Không có lựa chọn nhanh *kho của tôi* như màn Nhận hàng |
| Phiếu nháp nào có mã X | **Không** | Ô tìm Phiếu kho không tìm theo mã hàng; Chi tiết mã chỉ có phiếu đã xác nhận |
| Hàng lỗi, chờ hủy đang nằm đâu | Được | Tồn kho: Xem theo *Chỉ Lỗi* / *Chỉ Chờ hủy*; hoặc KB15 |

### Kế toán kho

| Câu hỏi | Kết quả | Cách làm hiện tại / thiếu gì |
|---|---|---|
| Phiếu tháng này theo loại nhập xuất và công ty | Được | Phiếu kho: Ngày phiếu + Loại nhập xuất + Công ty |
| Phiếu đã hủy trong tháng | Được | Phiếu kho: Trạng thái = Đã hủy + Ngày phiếu. Phiếu hủy do máy lập là một phiếu riêng, phải chọn *Mọi trạng thái* mới thấy cả cặp |
| Xuất nhập tồn tháng của từng công ty | **Không** | KB03 không có ô Công ty; chỉ lọc được theo kho, mà một kho chứa hàng của nhiều công ty |
| Giá trị xuất theo kho trong tháng | Được | KB03: kỳ + Kho |
| Bảng kê gửi kế toán theo loại nhập xuất | **Nhiều bước** | KB14 có Công ty, Loại phiếu nhưng không có Loại nhập xuất; phải xuất Excel rồi lọc |
| Sổ giao dịch của một công ty | **Không** | KB02 không có ô Công ty |

### Quản lý / thu mua

| Câu hỏi | Kết quả | Cách làm hiện tại / thiếu gì |
|---|---|---|
| Mã nào dưới mức tối thiểu | Được | Kho tổng: Chỉ mã thiếu; hoặc KB06 |
| ĐMH nào chưa nhận đủ | **Nhiều bước** | Nhận hàng: Tình trạng nhận chỉ chọn một giá trị, phải xem *Chờ nhận* rồi *Nhận một phần*; thiếu lựa chọn *Chưa nhận đủ* |
| ĐMH nào quá hẹn giao mà chưa về | **Không** | Không lọc, không xếp được theo *Hẹn giao gần nhất* |
| ĐMH nào số nhận lệch sổ kho | **Nhiều bước** | Màn Nhận hàng chỉ hiện chữ *Lệch* khi mở từng đơn; phải sang KB12 |
| Tồn theo thương hiệu / công ty | Được | Kho tổng: Thương hiệu + Công ty |
| Hàng đang đi đường quá hạn | Được | Kho tổng: *Chỉ quá N ngày*; hoặc KB13 *Chỉ hàng đang đi đường* |

## 3. Lọc thừa, khó hiểu, lệch tên giữa các màn

1. **Cùng một ý (ngăn trong kho) mà mỗi màn gọi một kiểu**: *Lấy từ* / *Đưa vào* (phiếu), *Tình trạng* (KB02, dòng
   phiếu), *Tình trạng hàng* (KB03), *Loại* (KB15), *Xem theo: Chỉ Lỗi* (Tồn kho), *Ngăn* / *Kho con* (Chi tiết mã).
2. **Cùng chữ mà hai nghĩa**: *Tình trạng nhận* ở màn Nhận hàng là tiến độ nhận của đơn (Chờ nhận / Nhận một phần / Đã
   nhận đủ); *Tình trạng nhận* ở dòng phiếu chuyển là ngăn hàng vào (Dùng được / Lỗi).
3. **Ba kiểu chữ cho ô chưa chọn**: *Mọi kho* (Phiếu kho), *Tất cả kho nhận* (Nhận hàng), *Kho: Tất cả* / *Có hàng ở kho:
   Tất cả* (Kho tổng, Tồn kho, Loại nhập xuất). Nên chọn một kiểu.
4. **Ba kiểu chọn ngày**: *Ngày phiếu...* (Phiếu kho), *Trong kỳ...* (Chi tiết mã), hai ô *Từ ngày* / *Đến ngày* (báo cáo).
5. **Ô Kho của báo cáo** ghi *Kho (chọn kho tổng là gộp kho con)*: nhãn dài, lời giải thích nên để ở dấu (?); KB13 lại
   gọi là *Kho tổng*.
6. **Phiếu kho có hai lối vào *Đang vận chuyển***: nút *Đang vận chuyển (N)* và một lựa chọn trong ô Trạng thái.
7. **Kho tổng và Tồn kho trùng gần hết bộ lọc**: chính màn Tồn kho ghi *Đang vận chuyển tạm để chung ở đây, sau sẽ tách
   màn riêng*. Người dùng không biết nên vào màn nào.
8. **Loại nhập xuất**: ô *Đổi ngăn: Hệ thống (khóa ngăn) / Sửa được ngăn* là chữ kỹ thuật. Lọc *Sửa được ngăn* còn lệch
   với hộp chi tiết: mười loại nhập nằm trong nhóm này nhưng mở ra không sửa được ngăn nào (lỗi 8-1 đã báo).
9. **Tìm không dấu ra kết quả lạ**: gõ *hủy* ở Loại nhập xuất ra cả *Chuyển kho*, *Chuyển thương hiệu* (vì *c-huy-ển*).
10. **Màn cũ `/inventory/stock`** còn đường vào với bộ lọc khác hẳn; nên bỏ hoặc chuyển về Tồn kho.

## 4. Đề xuất xếp ưu tiên

### Nên có ngay

| # | Màn | Thêm gì | Lý do theo vai |
|---|---|---|---|
| U1 | Nhận hàng theo ĐMH | Lọc theo **ngày hẹn giao** (hôm nay / tuần này / quá hẹn / tự chọn) và cho bấm xếp cột *Hẹn giao gần nhất* | Thủ kho chuẩn bị chỗ nhận; thu mua đôn đốc đơn trễ. Đây là câu hỏi mỗi sáng mà hiện không trả lời được |
| U2 | Nhận hàng theo ĐMH | Thêm lựa chọn **Chưa nhận đủ** (gộp Chờ nhận + Nhận một phần) và lựa chọn **Lệch sổ kho** | Quản lý xem đơn còn treo trong một lần bấm |
| U3 | KB03, KB02 (và KB15, KB05) | Thêm ô **Công ty** | Kế toán khóa sổ theo từng công ty; một kho chứa hàng nhiều công ty nên lọc theo kho không thay được |
| U4 | Phiếu kho | Ô tìm nhận thêm **mã hàng**, hoặc thêm ô Mã hàng | Thủ kho tìm phiếu nháp có mã X; hiện không có đường nào |
| U5 | Mọi màn | Thống nhất tên **ngăn** (một từ cho Lấy từ / Tình trạng / Tình trạng hàng / Loại) và đổi tên *Tình trạng nhận* ở Nhận hàng thành *Tiến độ nhận* (cột cùng màn đã gọi vậy) | Người dùng không phải học hai nghĩa cho một chữ |

### Để sau

| # | Màn | Thêm gì | Lý do |
|---|---|---|---|
| S1 | KB14 | Ô Loại nhập xuất | Kế toán đang xuất Excel rồi lọc được, không gấp |
| S2 | Tồn kho, Kho tổng | Lựa chọn nhanh *Kho của tôi* như màn Nhận hàng | Thủ kho chọn một lần, có URL nhớ |
| S3 | Phiếu kho | Lọc theo trạng thái kiểm duyệt (*chờ duyệt*, *bị trả lại*) | Đã có hộp việc chờ duyệt chung; thêm sau khi luồng duyệt bật thật |
| S4 | Mọi màn | Một kiểu chữ cho ô chưa chọn, một kiểu chọn ngày | Đồng bộ giao diện, không chặn việc |
| S5 | Kho tổng / Tồn kho | Quyết gộp hay tách hai màn; bỏ màn cũ `/inventory/stock` | Cần chủ dự án chọn trước |
| S6 | Loại nhập xuất | Sửa ô *Đổi ngăn* thành lời thường và cho khớp với hộp chi tiết | Màn thiết lập, ít người dùng |

## 5. U5: cách gọi đã chốt và lý do

Agent 5 rà ngày 21/12/2026 và thấy chữ *Tình trạng* đang mang ba nghĩa khác nhau. Chỗ để hàng trong kho cũng có bốn tên. A1 chốt
ngày 21/12, đối chiếu với [00-giai-thich-tu-ngu.md](../tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md) mục 4.

| Nghĩa | Trước đây gọi là | Chốt | Lý do chọn |
|---|---|---|---|
| Chỗ để hàng trong một kho vật lý (Dùng được, Lỗi, Chờ hủy, Giữ hộ) | *Ngăn* (Tra tồn, Danh mục kho, Loại nhập xuất, HDSD), *Kho con* (hộp chuyển, phiếu in, chi tiết mã), *Loại* (KB15), *Tình trạng nhận* (dòng phiếu chuyển) | **Ngăn**; dòng phiếu chuyển là **Ngăn nhận** | Thủ kho nói *để vào ngăn lỗi*, không nói *kho con lỗi*. *Kho con* làm người đọc tưởng là một kho riêng có thủ kho riêng. Màn mới nhất và HDSD đã dùng *ngăn*, nên đổi ít chỗ nhất. *Kho con* chỉ còn trong tài liệu kỹ thuật và mã |
| Hàng đang ở dạng nào (thường, chờ kiểm, lỗi, thu hồi) | *Tình trạng* (dòng phiếu, hộp ghi lần nhận), *Tình trạng hàng* (KB03) | **Tình trạng hàng**, luôn đủ ba chữ | 00-giai-thich-tu-ngu đã định nghĩa đúng tên này. Viết tắt *Tình trạng* thì lẫn với hai nghĩa còn lại |
| Tồn so với mức tối thiểu (Thiếu N, Đủ, Chưa đặt mức) | *Tình trạng* (Tồn kho, Kho tổng, chi tiết kho) | **Đủ / thiếu** (giá trị giữ nguyên) | Tên cột nói luôn câu trả lời người xem cần: kho đủ hay thiếu |
| Tiến độ nhận của ĐMH ở màn Nhận hàng | Ô lọc *Tình trạng nhận*, cột *Tiến độ nhận* | **Tiến độ nhận** cho cả ô lọc và cột | Cột cùng màn đã gọi vậy; *Tình trạng nhận* trùng chữ với dòng phiếu chuyển |
| Hàng ở ngăn Lỗi, Chờ hủy đang chờ xử lý | Cột *Tình trạng* ở chi tiết kho | **Xử lý** (giá trị *Chờ xử lý*, *Chờ tiêu hủy*) | Không phải ngăn, không phải tình trạng hàng; tên cột ngắn, đọc cùng giá trị là hiểu |

Phân việc: Agent 5 đổi giao diện Kho, câu báo của máy chủ (trừ `posting_service`, `report_service`), phiếu in, HDSD và tài liệu
05–09. Agent 2 đổi ba tệp màn phiếu kho, Agent 3 đổi chữ trong báo cáo kho (KB02, KB03, KB13, KB15, KB16), Agent 4 đổi câu
báo trong `posting_service`. Bài kiểm so chuỗi đổi cùng commit.

**Soát trên dev 21/12 (bản 65eadb4d9, vai thủ kho, khổ 1440 và 1024).** Agent 5 đi qua các màn: Nhận hàng (danh sách,
chi tiết, hộp ghi lần nhận), Phiếu kho (21 phiếu nhập, xuất, chuyển), trang in phiếu, Kho tổng, năm cách xem Tồn kho, chi
tiết mã, Danh mục kho và chi tiết kho (ngăn Lỗi, hộp chuyển giữa ngăn), Loại nhập xuất. Chữ cũ chỉ còn ở ba tệp màn phiếu
kho của Agent 2; bản đó đã đẩy sau (459c8f7f7), dev kế sẽ có. Ở 1024 không nhãn mới nào bị cắt. Hai câu báo thử cố ý đều
đọc được: thiếu ngăn (*Kho cảng chưa có ngăn Lỗi; thêm ở màn Danh mục kho*) và thiếu tồn (*Dòng 1: Không đủ tồn: mã …, kho
Dego Cần Thơ (ngăn Dùng được), … tồn 240, cần 9999999*; số chưa có dấu chấm ngăn nghìn). Sửa thêm một câu đọc vấp ở hộp
chuyển giữa ngăn (*ra ngăn Dego Cần Thơ › Lỗi* thành *ra Dego Cần Thơ › Lỗi*). Hộp nhận hàng đi đường chưa xem được vì dev
không còn chuyến đang đi đường. Phiếu thử: PX00026 (nháp, ghi chú [THU], không xác nhận).
