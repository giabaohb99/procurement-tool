# Câu trả lời vòng 2 của phòng Sản xuất (xong 24/12/2026)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 25/12/2026 | NSU209 (A1 Điều phối giao, Agent 3 ghi) | Nháp | — |

Nguồn, đọc ngày 25/12/2026, chỉ đọc:

- Trang hỏi đáp, tab ERP, bộ câu vòng 2: dữ liệu trả lời của trang (`/api/answers`, kho `v2-ms-pham-khanh-ngan`) và nhật ký trang
  (`/api/lich-su`, 200 dòng gần nhất). Không mở trang giao diện, không bấm gì.
- Câu hỏi gốc: [`../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md`](../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md) bản 4.3 (73 câu). Trang đang
  dùng bản 4.2 (71 câu).

Tài liệu này chỉ **ghi lại** câu trả lời: không diễn giải, không kết luận khớp hay lệch với ERP. Phần đối chiếu với ERP ở
[tài liệu 30](30-doi-chieu-tra-loi-vong-2-voi-erp.md). Theo luật dữ liệu phòng Sản xuất: không ghi tên người (ghi chức danh), không ghi giá, không ghi tên khách.
Câu trả lời chép **nguyên văn**, xuống dòng trong câu trả lời ghi bằng dấu ngắt dòng trong ô; chỉ bỏ dòng trống ở đầu câu (2.4, 2.9, 9.1, 9.5). Tên tệp đính kèm không chép, chỉ ghi số tệp. Ngày là ngày lưu cuối của câu.

## Mục lục

1. [Tổng quan](#tổng-quan)
2. [Mục 1. Cấu trúc sản phẩm](#mục-1-cấu-trúc-sản-phẩm)
3. [Mục 2. Đơn vị tính và quy đổi](#mục-2-đơn-vị-tính-và-quy-đổi)
4. [Mục 3. Khai mã, sửa mã và trạng thái của mã](#mục-3-khai-mã-sửa-mã-và-trạng-thái-của-mã)
5. [Mục 4. Định mức](#mục-4-định-mức)
6. [Mục 5. Giá vốn](#mục-5-giá-vốn)
7. [Mục 6. Kho và người duyệt phiếu kho](#mục-6-kho-và-người-duyệt-phiếu-kho)
8. [Mục 7. Nhập kho](#mục-7-nhập-kho)
9. [Mục 8. Xuất vật tư theo đơn thành phẩm](#mục-8-xuất-vật-tư-theo-đơn-thành-phẩm)
10. [Mục 9. Tồn kho, lô và hàng lỗi](#mục-9-tồn-kho-lô-và-hàng-lỗi)
11. [Mục 10. Đối chiếu tồn với nơi gia công và chốt sổ](#mục-10-đối-chiếu-tồn-với-nơi-gia-công-và-chốt-sổ)
12. [Mục 11. Báo cáo và việc hay phải làm lại](#mục-11-báo-cáo-và-việc-hay-phải-làm-lại)
13. [Mục 12. Hướng dẫn người mới](#mục-12-hướng-dẫn-người-mới)

## Tổng quan

| | Số liệu |
|---|---|
| Câu đã trả lời | **71/71**, cả 71 câu đã bấm *xác nhận hoàn tất* |
| Ô góp ý mục tiêu | 12/12 có nội dung; mục 1 góp ý về nguồn dữ liệu của trang Sản phẩm, kèm 3 tệp |
| Câu chờ họp | 5.1 (phần giá vốn kinh doanh cộng thêm khoản nào), 5.2: phòng ghi *sẽ trao đổi trực tiếp trong buổi họp* |
| Câu chưa chốt | 6.5: phòng ghi *chưa có thông tin chốt* về tần suất kiểm kê và người đếm |
| Bảng người cần gặp | Còn trống (7 dòng, chưa điền dòng nào) |
| Thời gian trả lời | 22/12 đến 24/12/2026 (giờ Việt Nam; câu 1.1 và ô góp ý mục 1 lưu 22/12, còn lại 23/12 và 24/12). Lần lưu cuối 24/12 lúc 21:02 |
| Nhật ký 200 dòng gần nhất | 91 lần xác nhận hoàn tất, 90 lần sửa câu trả lời, 15 lần mở lại để sửa (10 ô góp ý mục tiêu và các câu 4.2, 6.1, 7.4), 4 lần xóa câu trả lời; một người trả lời |

**Ghép số câu giữa trang (bản 4.2) và tài liệu (bản 4.3).** Mười một mục có cùng số câu và cùng thứ tự. Chỉ mục 4 lệch: trang có
4.1 đến 4.4, tài liệu có 4.1 đến 4.6. Đã ghép theo nội dung: bốn câu trên trang khớp đúng 4.1 đến 4.4 của tài liệu (quy tắc đặt mã
định mức, người ký định mức, ai chọn định mức thành phẩm, hao hụt trong định mức vật tư bao bì). Câu **4.5** (sheet *BDM VTBB* thay
sheet cũ) và **4.6** (hai phiếu định mức riêng hay gộp) thêm ở bản 4.3 nên trang chưa hỏi, chưa có câu trả lời.

**Các phần khác trên trang hỏi đáp**

| Phần | Tình trạng |
|---|---|
| Vòng 1 | 201/201, không đổi từ 12/12/2026 (lần sửa cuối ghi ở [`27`](27-vong-1-lan-dau-va-lan-sua-1112.md)) |
| Vòng 3 (tab Tool) | 0/50, chưa trả lời |
| Bộ *Chọn hướng làm công cụ Sản xuất* | Đã trả lời trước 18/12, chọn Hướng 2; ghi ở [`28`](28-cap-nhat-quy-trinh-va-chon-huong-1812.md). Lượt này không đọc lại |

## Mục 1. Cấu trúc sản phẩm

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 1.1 | Sheet Data HH trên Drive có mã, tên, tên pháp lý; quy cách và đơn vị tính lấy ở đâu | Sổ Quản lý nhãn mác IDA GROUP › DANH SÁCH TỔNG đây là dữ liệu gốc *(kèm 1 tệp)* | 22/12 |
| 1.2 | Danh mục chai, túi nhãn, thùng ở tệp Quản lý nhãn mác và sheet Data VTBB còn dùng song song không | Chỉ sử dụng Drive dữ liệu đầu vào > Data VTBB | 23/12 |
| 1.3 | Tên trên Misa khác tên trên Drive thì sửa bên nào | Nên lấy Drive làm dữ liệu chuẩn để đối chiếu, sau đó kiểm tra và đề nghị bộ phận phụ trách MISA điều chỉnh tên trên MISA cho khớp.<br>- Nếu Drive đúng theo tên sản phẩm/hồ sơ đã được duyệt: sửa MISA.<br>- Nếu Drive sai: cập nhật Drive theo thông tin chính xác đã được xác nhận.<br>- Không tự ý sửa khi chưa xác định được tên nào là chính xác. | 23/12 |
| 1.4 | Cột thông số chai, nắp ở Data VTBB gần như trống: khi khai mã, cột nào bắt buộc | - Bắt buộc: Mã, tên VTBB, loại vật tư, kích thước, màu sắc (nếu có phân biệt), cổ chai (đối với chai).<br>- Có thể bổ sung sau: Hình dạng, trọng lượng nếu chưa có thông tin xác nhận.<br>- Nguyên tắc: Không tự ước tính thông số; ghi nhận chờ bổ sung và cập nhật khi có thông tin từ NCC. | 23/12 |
| 1.5 | Hai vật tư giống hệt, khác nhà cung cấp: một mã hay hai mã | một mã | 23/12 |
| 1.6 | Sản phẩm nhiều quy cách: thông tin nào dùng chung, thông tin nào riêng từng mã hàng hóa | Thông tin dùng chung cho sản phẩm: Tên sản phẩm, hoạt chất, hàm lượng, nhà sản xuất, xuất xứ, công dụng, dạng thành phẩm (SC, EC, WG...), công thức sản phẩm, đặc tính kỹ thuật, số đăng ký lưu hành.<br>Thông tin riêng từng mã hàng hóa: Mã hàng, thương hiệu, dung tích/khối lượng, quy cách đóng gói, số lượng chai/gói trong thùng, loại chai, nắp, bao bì, kích thước, trọng lượng, đơn vị tính, hình ảnh quy cách, giá vốn và giá bán theo từng quy cách.<br>Nguyên tắc: Một sản phẩm có nhiều quy cách thì dùng chung thông tin sản phẩm gốc, mỗi quy cách có mã hàng hóa riêng. | 23/12 |
| 1.7 | Mã có hậu tố (vd HH0223.1) tạo trong trường hợp nào | Hiện không còn sử dụng mã có hậu tố (ví dụ HH0223.1); quản lý theo mã hàng hóa thống nhất, không tạo mã hậu tố mới. | 23/12 |
| 1.8 | Mã hậu tố và mã gốc tồn riêng hay chung | Hiện không còn áp dụng tạo mã hậu tố mới. | 23/12 |

**Góp ý cho mục tiêu mục 1** (22/12, kèm 3 tệp):

> Thông tin có trên trang Sản phẩm (hàng hóa)<br>
> Có 3 Nhóm lấy không tin không đúng:<br>
> Định danh: không đúng. Lấy thông tin từ Sổ Quản lý nhãn mác IDA GROUP › DANH SÁCH TỔNG.<br>
> Tồn kho: không đúng: Lấy thông tin từ: Tồn kho VTBB: 4. XUẤT NHẬP TỒN - VTBB > TỒN KHO<br>
> Tồn kho NL/BTP: Bản sao của 3. XUẤT NHẬP TỒN NL, BTP >8. Tồn kho chi tiết SX và 8.1 Tồn kho Tổng SX<br>
> Ghi chú: không đúng: - Drive Sổ Quản lý nhãn mác IDA GROUP › DANH SÁCH TỔNG Chỉ ghi Chỉnh lại từ mã nào sang mã nào của bên thiết kế nhãn túi, không bao gồm tất cả thông tin về sản phẩm.<br>
> - Tùy theo từng sản phẩm và yêu cầu cụ thể của khách hàng, sẽ có những lưu ý riêng cần bổ sung.

## Mục 2. Đơn vị tính và quy đổi

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 2.1 | Nguyên liệu, BTP tồn lúc Kg lúc Lít: chọn theo gì | Chọn đơn vị tính theo hồ sơ kỹ thuật, đơn vị mua bán và cách NCC giao nhận thực tế. Mỗi mã phải thống nhất một đơn vị tính trên Drive và MISA; nếu quy đổi Kg/Lít phải có tỷ trọng hoặc hệ số quy đổi được xác nhận. | 23/12 |
| 2.2 | Đơn vị nào được số lẻ, mấy chữ số sau dấu phẩy | - Được ghi số lẻ: Kg, Lít, mét; tối đa 2 chữ số sau dấu phẩy.<br>- Chỉ ghi số nguyên: Chai, lọ, gói, thùng, bao, cái, bộ.<br>- Nguyên tắc: Theo dõi tồn kho và quy đổi thống nhất giữa Drive và MISA, tránh sai lệch số lượng. | 23/12 |
| 2.3 | Nhóm vật tư mua một đơn vị, kho đếm đơn vị khác; số quy đổi ghi ở đâu | Cần căn cứ thực tế từng nhóm nguyên liệu, BTP và VTBB. Không mặc định quy đổi theo thùng/chai. Hệ số quy đổi phải được ghi rõ trong danh mục mã hàng hoặc bảng quy đổi đơn vị tính được thống nhất giữa Kho, QLDL và Kế toán. | 23/12 |
| 2.4 | Số lượng một kiện của NCC cố định theo mã hay đổi theo NCC, theo lần mua | Có thể thay đổi theo nhà cung cấp hoặc từng lần mua. Cần ghi nhận số lượng thực tế mỗi lần theo từng NCC và cập nhật khi có thay đổi, không mặc định cố định theo mã. | 23/12 |
| 2.5 | (Kế toán) Misa có khai nhiều đơn vị kèm hệ số không; hóa đơn khác đơn vị thì làm gì | Trên MISA, sử dụng đơn vị tính đã khai báo cho mã hàng. Nếu hóa đơn khác đơn vị, quy đổi số lượng trước khi nhập theo đơn vị chuẩn. | 23/12 |
| 2.6 | Hóa đơn theo đơn vị NCC: ai đổi sang đơn vị kho, đổi lúc nào | Bộ phận tiếp nhận hàng căn cứ chứng từ và quy cách thực tế để xác nhận số lượng, đơn vị kho; Kế toán thực hiện nhập kho theo đơn vị đã thống nhất và quy đổi đơn giá tương ứng. | 23/12 |
| 2.7 | Đếm thực tế lệch số tính theo hệ số thì sổ kho ghi số nào | Ghi theo số lượng thực tế kiểm đếm, lập biên bản xác nhận chênh lệch và điều chỉnh hệ số quy đổi nếu phát hiện sai. | 23/12 |
| 2.8 | Tỷ trọng đổi Lít sang Kg lấy từ Lab hay nơi gia công; mỗi lô một tỷ trọng không | Lấy tỷ trọng theo kết quả kiểm nghiệm của Lab hoặc tiêu chuẩn kỹ thuật được phê duyệt. Theo dõi, so sánh tỷ trọng từng lô với tiêu chuẩn Lab để kiểm tra mức độ phù hợp và xác định lô có đạt yêu cầu hay không. | 23/12 |
| 2.9 | Định mức BTP ghi kg; BTP tồn bằng Lít thì đổi ở bước nào | Phép quy đổi Lít sang Kg được thực hiện tại bảng tính định mức BTP, căn cứ tỷ trọng của từng lô đã được Lab kiểm nghiệm. | 23/12 |
| 2.10 | Bảng đồng bộ mã chưa có hệ số đổi; nơi gia công báo theo thùng, lít thì đổi thế nào | QLDL phối hợp NCC GC xác nhận số lượng và quy cách thực tế, quy đổi theo hệ số đã thống nhất cho từng mã; bổ sung hệ số quy đổi vào bảng đồng bộ mã để thống nhất số liệu tồn kho. | 23/12 |

**Góp ý cho mục tiêu mục 2** (24/12):

> Mục tiêu cần mở rộng từ quản lý đơn vị tính và quy đổi sang chuẩn hóa, kiểm soát và tự động hóa toàn bộ việc quy đổi số lượng giữa các đơn vị tính, nhằm đảm bảo dữ liệu thống nhất giữa định mức, đơn hàng, kho, giá vốn và báo cáo.<br>
> 1. Thiết lập quy đổi tự động: Cho phép khai báo quan hệ quy đổi giữa các đơn vị (thùng, chai, gói, kg, lít...) theo từng mã hàng.<br>
> 2. Quản lý quy cách đóng gói: Lưu số chai/thùng, thể tích/chai, khối lượng/gói... và tự động tính tổng số lượng.<br>
> 3. Kiểm soát đơn vị tính: Cảnh báo khi nhập sai hoặc sử dụng đơn vị không phù hợp với mã hàng.<br>
> 4. Đồng bộ dữ liệu: Tự động quy đổi thống nhất giữa đơn hàng, định mức, phiếu nhập – xuất, tồn kho và giá vốn.<br>
> 5. Lưu lịch sử thay đổi: Khi thay đổi quy cách hoặc hệ số quy đổi, lưu phiên bản và thời điểm áp dụng, không làm sai lệch dữ liệu giao dịch cũ.<br>
> 6. Hỗ trợ quy đổi hai chiều: Tự động tính từ đơn vị lớn sang nhỏ và ngược lại, hạn chế tính toán thủ công trên Excel.<br>
> Mục tiêu cuối cùng: Giảm nhập liệu và tính toán thủ công, hạn chế sai lệch số lượng, giá trị tồn kho và giá vốn do nhầm đơn vị tính.

## Mục 3. Khai mã, sửa mã và trạng thái của mã

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 3.1 | Số thứ tự 4 số trong mã lấy từ đâu | Phần mềm tự động cấp số thứ tự tiếp theo khi tạo mã mới, tránh trùng số khi nhiều người khai mã cùng lúc. | 24/12 |
| 3.2 | Mã hàng hóa do Thiết kế khai: sau Pháp lý chung và Điều phối VTBB, ai duyệt cuối | QLSX là người duyệt cuối cùng sau khi Pháp lý chung và Điều phối VTBB hoàn tất kiểm tra. | 24/12 |
| 3.3 | Loại mã nào không gửi Kế toán tạo trên Misa | Các loại mã không gửi Kế toán tạo trên MISA gồm:<br>1. Mã BTP R&D do Lab đặt.<br>2. Mã bán thành phẩm chỉ phục vụ nghiên cứu, thử nghiệm nội bộ.<br>3. Mã mẫu phối, mẫu thử nghiệm không phát sinh giao dịch kho và kế toán.<br>4. Mã kỹ thuật phục vụ theo dõi nội bộ sản xuất, không sử dụng để nhập xuất kho hoặc hạch toán. | 24/12 |
| 3.4 | Khai và duyệt trên phần mềm trước, Kế toán tạo trên Misa sau: cách này vướng gì | Có thể vướng với mã đã tồn tại trên MISA, mã dùng chung nhiều bộ phận và mã cần tạo gấp để phục vụ sản xuất. Cần kiểm tra trùng mã, thời gian chờ Kế toán và cơ chế đồng bộ mã trước khi đưa vào sử dụng. | 24/12 |
| 3.5 | Khai mã mới thay mã cũ: đơn đang chạy chuyển mã mới hay giữ mã cũ | Giữ mã cũ cho các đơn đang chạy. Bộ phận quản lý có thể chủ động thay thế bằng mã mới khi cần thiết. | 24/12 |
| 3.6 | Năm trạng thái ở sheet pháp lý: trạng thái nào chặn đơn mới, ai đổi trạng thái | Mã ở trạng thái Ngưng kinh doanh, Ngưng sử dụng không được tạo đơn gia công mới. Bộ phận Pháp lý phụ trách cập nhật trạng thái sản phẩm; các bộ phận liên quan phối hợp xác nhận trước khi thay đổi. | 24/12 |
| 3.7 | Đơn đang chạy gặp sự cố: ai quyết ngưng hay chạy tiếp | QLSX phối hợp với Pháp lý và các bộ phận liên quan đánh giá sự cố, báo cáo cấp có thẩm quyền quyết định tạm dừng hoặc tiếp tục đơn hàng. | 24/12 |
| 3.8 | Mã đang tạm ngưng: đơn mới bị chặn ở bước nào | Chặn tại bước kiểm tra pháp lý và xác nhận điều kiện sản xuất trước khi Điều phối thành phẩm chuyển đơn cho NCC gia công. | 24/12 |
| 3.9 | VTBB ngưng dùng còn tồn: dùng hết, hủy hay đưa vào chi phí; ai ký | Tùy tình trạng vật tư: ưu tiên xem xét sử dụng hết, nếu không còn khả năng sử dụng thì lập đề xuất xử lý hoặc đưa vào chi phí. Các bộ phận phối hợp xử lý, QLSX duyệt ký cuối cùng. | 24/12 |
| 3.10 | Có khi nào xóa hẳn một mã; ai được xóa | Không xóa hẳn mã đã phát sinh giao dịch hoặc tồn kho; chỉ khóa/ngưng sử dụng. Chỉ xem xét xóa mã tạo nhầm, trùng và chưa phát sinh giao dịch, do người có thẩm quyền phê duyệt. | 24/12 |

**Góp ý cho mục tiêu mục 3** (24/12):

> Mục tiêu phù hợp.<br>
> Đề xuất bổ sung quy định thống nhất về tạo mã mới, chỉnh sửa mã, khóa mã ngừng sử dụng và quản lý lịch sử thay đổi.<br>
> Phần mềm nên cảnh báo mã trùng, kiểm tra thông tin bắt buộc, phân quyền người tạo và người duyệt, đồng bộ dữ liệu giữa Drive và MISA để hạn chế sai sót và nhập liệu nhiều lần.

## Mục 4. Định mức

Trang hỏi bốn câu 4.1 đến 4.4 (bản 4.2). Câu 4.5, 4.6 của bản 4.3 chưa hỏi (xem [Tổng quan](#tổng-quan)).

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 4.1 | Mã định mức đặt theo quy tắc nào; ghi một mã ví dụ | - Định mức BTP: Viết tắt tên sản phẩm + màu + dòng sản phẩm + lần thay đổi.<br>Ví dụ: ABB_TI_V1_01 – ABASBA 50EC, màu tím, dòng V1, lần 01.<br>- Định mức VTBB: VT_Mã HH_Lần thay đổi.<br>Ví dụ: VT_HH4995_01 – Vật tư bao bì mã HH4995, lần 01.<br>- Định mức TP: BĐMTP_Mã HH_Lần thay đổi.<br>Ví dụ: BĐMTP_HH3309_01 – Định mức thành phẩm mã HH3309, lần 01. | 24/12 |
| 4.2 | Định mức BTP, VTBB: Quản lý sản xuất ký hay Trưởng nhóm Điều phối ký | Hiện tại chưa có trưởng nhóm điều phối. Nên người thực hiện ký là QLSX | 24/12 |
| 4.3 | Mã hàng hóa nhiều định mức thành phẩm còn dùng: ai chọn cho đơn, ở bước nào | Đúng quy trình là QLDL chịu trách nhiệm chọn định mức thành phẩm (BDM TP) cho từng đơn hàng.<br>Thời điểm thực hiện: Khi nhận được đơn hàng thành phẩm, QLDL sẽ:<br>1. Kiểm tra cấu thành của BDM BTP.<br>2. Kiểm tra cấu thành của BDM VTBB.<br>3. Đối chiếu các cấu thành để xác định BDM TP phù hợp cần sử dụng cho đơn hàng. | 24/12 |
| 4.4 | Định mức VTBB đã cộng hao hụt chưa | Định mức VTBB chưa bao gồm hao hụt. Hao hụt được tính riêng theo tỷ lệ hao hụt được duyệt tại từng nơi gia công. | 24/12 |
| 4.5 | Sheet *BDM VTBB* thay sheet cũ (thêm ở bản 4.3) | *Trang chưa hỏi* | — |
| 4.6 | Định mức VTBB và định mức TP: hai phiếu riêng hay gộp (thêm ở bản 4.3) | *Trang chưa hỏi* | — |

**Góp ý cho mục tiêu mục 4** (24/12):

> Mục tiêu phù hợp.<br>
> bổ sung:<br>
> 1. Quản lý phiên bản định mức: Theo dõi lịch sử tạo mới, chỉnh sửa, người thực hiện, người duyệt và thời gian hiệu lực; không ghi đè dữ liệu cũ.<br>
> 2. Tự động kiểm tra cấu thành: Cảnh báo khi thiếu nguyên liệu, VTBB, sai mã hàng, sai đơn vị tính hoặc định mức chưa đầy đủ.<br>
> 3. Kiểm soát định mức trùng lặp: Cảnh báo khi tạo định mức có cấu thành giống hoặc gần giống định mức đang tồn tại.<br>
> 4. Tự động chọn và gợi ý định mức: Khi tiếp nhận đơn hàng, phần mềm lọc các định mức còn hiệu lực và hỗ trợ QLDL chọn định mức phù hợp.<br>
> 5. Liên kết định mức với giá vốn: Tự động lấy cấu thành và giá nguyên liệu, BTP, VTBB tương ứng để tính giá vốn dự kiến.<br>
> 6. Kiểm soát thay đổi định mức: Khi thay đổi cấu thành, phần mềm xác định những đơn hàng bị ảnh hưởng và chỉ áp dụng phiên bản mới cho các đơn hàng phù hợp.<br>
> 7. Phân quyền và luồng phê duyệt: Phân biệt người lập, người kiểm tra và người duyệt theo đúng trách nhiệm từng bộ phận.<br>
> 8. Báo cáo đối chiếu: So sánh định mức với lượng sử dụng thực tế, nhận diện chênh lệch và hao hụt để phục vụ điều chỉnh.

## Mục 5. Giá vốn

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 5.1 | Sheet *1. Quy tắc tính giá vốn* đã chốt chưa; giá vốn kinh doanh cộng thêm khoản nào | - Drive Giá vốn: Đã chốt.<br>Giá vốn kinh doanh cộng thêm những khoản nào so với giá vốn sản xuất (sẽ trao đổi trực tiếp trong buổi họp) | 24/12 |
| 5.2 | Giá vốn tính thuế trên Phiếu duyệt giá khác giá vốn nội bộ ở khoản nào | (Sẽ trao đổi trực tiếp trong buổi họp) | 24/12 |
| 5.3 | Giá nhập vật tư tăng: tính lại giá vốn mã hàng hóa ngay hay khi có đơn mới | Đề xuất: Khi giá nhập vật tư tăng, phần mềm nên tự động cập nhật giá vốn dự kiến của tất cả mã hàng hóa sử dụng vật tư đó, không cần chờ có đơn hàng mới.<br><br>Khi phát sinh đơn hàng, hệ thống lấy giá vốn mới nhất đã được duyệt để tính giá cho đơn. Giá vốn các đơn cũ vẫn giữ lịch sử tại thời điểm duyệt. | 24/12 |
| 5.4 | Hao hụt khi phối có cộng vào giá bán thành phẩm không | Không. hao hụt được tính vào chi phí của thương hiệu. | 24/12 |
| 5.5 | Giá trên phiếu nhập kho có gồm phí vận chuyển không | Phiếu nhập kho chỉ ghi nhận số lượng, không có giá.<br>Giá nhập kho được xác định riêng, bao gồm giá mua và phí vận chuyển | 24/12 |
| 5.6 | Phí xe chở NL, BTP sang kho nơi gia công: vào giá bán thành phẩm hay chi phí | Phí vận chuyển nguyên liệu, BTP từ NCC GC này đến nơi NCC gia công khác được ghi nhận vào chi phí của thương hiệu, không cộng trực tiếp vào giá bán BTP. | 24/12 |
| 5.7 | Giá vốn khảo sát đã duyệt dùng bao lâu thì khảo sát lại | Giá vốn khảo sát đã được duyệt mua sẽ được áp dụng cho các đơn hàng tiếp theo đến khi hết tồn kho. Chỉ thực hiện khảo sát lại khi Kinh doanh hoặc Ban lãnh đạo có nhu cầu. | 24/12 |

**Góp ý cho mục tiêu mục 5** (24/12):

> Mục tiêu đã đúng<br>
> - Bổ sung<br>
> 1. Tự động tổng hợp giá vốn: Liên kết định mức BTP, VTBB, TP với giá nguyên liệu, phí gia công, phí phối và các chi phí liên quan để hạn chế nhập liệu nhiều lần.<br>
> 2. Quản lý lịch sử giá: Lưu giá cũ, giá mới, ngày áp dụng, nguồn báo giá, nhà cung cấp và người cập nhật.<br>
> 3. Kiểm soát giá được duyệt: Giá đã khảo sát và được duyệt mua tiếp tục áp dụng cho các đơn hàng đến khi sử dụng hết lượng tồn tương ứng; chỉ khảo sát lại khi KD hoặc Ban quản lý yêu cầu.<br>
> 4. Theo dõi giá theo lô: Liên kết giá mua với số lượng tồn thực tế, giúp xác định lượng nguyên liệu còn lại theo từng mức giá.<br>
> 5. Quản lý chi phí phát sinh: Theo dõi riêng phí phối, hao hụt, vận chuyển và các chi phí khác; tránh tính trùng hoặc bỏ sót chi phí.<br>
> 6. So sánh giá nhà cung cấp: Tự động tổng hợp và so sánh giá nguyên liệu, BTP, phí gia công, năng lực cung ứng và điều kiện thanh toán.<br>
> 7. Đối chiếu giá dự kiến và thực tế: Sau khi hoàn thành đơn hàng, tự động tổng hợp chi phí thực tế và so sánh với giá vốn dự kiến, chỉ ra khoản chênh lệch.<br>
> 8. Phân quyền và phê duyệt: Lưu người lập, người kiểm tra, người duyệt và lịch sử điều chỉnh; không cho phép tự ý sửa giá đã chốt.<br>
> 9. Báo cáo cảnh báo: Cảnh báo khi giá đầu vào, phí gia công hoặc chi phí thực tế thay đổi bất thường; hỗ trợ xuất báo cáo theo sản phẩm, đơn hàng, lô và nhà cung cấp.

## Mục 6. Kho và người duyệt phiếu kho

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 6.1 | Kho *KHO SX_VTBB* sheet Admin ghi BỎ, vòng 1 coi là kho VTBB: còn dùng không | VTBB và NL/BTP được quản lý chung một kho, không cần tách thành hai kho riêng trên phần mềm. VTBB, NL/BTP được phân biệt bằng mã NL/BTP và mã loại vật tư. | 24/12 |
| 6.2 | Phiếu xuất bán nội bộ và hóa đơn giữa hai công ty nội bộ ghi đơn giá nào | Phiếu xuất bán nội bộ và hóa đơn giữa hai công ty cần ghi đơn giá bán/đơn giá chuyển giao đã được hai bên phê duyệt, không mặc định lấy giá vốn sản xuất. | 24/12 |
| 6.3 | Sheet 14 ghi Trưởng nhóm Điều phối duyệt phiếu; bảng bước quy trình ghi khác: ai duyệt | Quản lý sản xuất chưa có trưởng nhóm điều phối | 24/12 |
| 6.4 | Loại phiếu kho nào cần thêm người ký ngoài phòng Sản xuất | Phiếu xuất kho, phiếu điều chuyển kho và phiếu xuất bán nội bộ cần bổ sung chữ ký của bộ phận liên quan và người nhận hàng. | 24/12 |
| 6.5 | Kho của công ty có kiểm kê định kỳ không; kho nào, bao lâu, ai đếm | Chưa có thông tin chốt về tần suất kiểm kê và người trực tiếp kiểm đếm. | 24/12 |

**Góp ý cho mục tiêu mục 6** (24/12):

> Mục tiêu phù hợp.<br>
> - Phần mềm tự động xác định người duyệt theo loại phiếu và bộ phận phụ trách.<br>
> - Thiết lập luồng duyệt và phân quyền rõ ràng, tránh duyệt sai thẩm quyền.<br>
> - Tự động kiểm tra tồn kho trước khi lập phiếu xuất.<br>
> - Cảnh báo khi số lượng xuất vượt tồn, sai mã hàng hoặc sai đơn vị tính.<br>
> - Lưu lịch sử lập, sửa, duyệt và hủy phiếu để dễ truy xuất.<br>
> - Tự động cập nhật tồn kho sau khi phiếu được duyệt.<br>
> Mục tiêu: Giảm thao tác thủ công, hạn chế sai sót, rút ngắn thời gian xử lý và kiểm soát trách nhiệm của từng bộ phận.

## Mục 7. Nhập kho

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 7.1 | Ngày trên dòng nhập kho là ngày hàng tới, ngày hóa đơn hay ngày lập phiếu | Ngày nhập kho: Ngày hàng thực tế đến kho. | 24/12 |
| 7.2 | Biên bản cân lệch phiếu xuất của bên bán: sổ tồn ghi số nào | Sổ tồn ghi theo khối lượng thực tế cân nhận tại kho. Nếu lệch với phiếu xuất của bên bán, cần lập biên bản chênh lệch và xác nhận với bên bán trước khi hoàn tất nhập kho. | 24/12 |
| 7.3 | Hàng nhập tạm có hóa đơn: sửa dòng nhập tạm hay ghi dòng mới | Khi có hóa đơn, chuyển nhập tạm thành nhập mua, giữ nguyên ngày thực tế nhập kho và lưu lịch sử ngày nhập tạm để truy xuất. | 24/12 |
| 7.4 | Hàm lượng không đạt mà lô đã nhập kho: chuyển sang tồn lỗi bằng phiếu nào | Cập nhật trạng thái lô hàng từ Kho sử dụng được sang Kho lỗi trên phần mềm, không cần lập phiếu điều chuyển kho; đồng thời lưu kết quả kiểm nghiệm không đạt làm căn cứ. | 24/12 |
| 7.5 | Đơn thành phẩm nhận nhiều đợt: mỗi đợt một phiếu đề nghị nhập hay gộp | Mỗi đợt hàng thực tế nhập kho lập một phiếu đề nghị nhập kho riêng, không chờ nhận đủ toàn bộ đơn hàng. | 24/12 |

**Góp ý cho mục tiêu mục 7** (24/12):

> Mục tiêu phù hợp.<br>
> - Tự động cập nhật tồn kho sau khi phiếu nhập được duyệt.<br>
> - Cảnh báo nhập sai mã hàng, đơn vị tính hoặc số lượng.<br>
> - Cho phép đính kèm hóa đơn, chứng từ và biên bản giao nhận.<br>
> - Theo dõi nguồn nhập, lô hàng, hạn sử dụng và kho nhận.<br>
> - Đối chiếu số lượng thực nhập với đơn đặt hàng và chứng từ.<br>
> - Lưu lịch sử chỉnh sửa, hủy phiếu nhập.<br>
> Mục tiêu: Giảm nhập liệu thủ công, hạn chế sai sót và dễ dàng truy xuất nguồn gốc hàng nhập.

## Mục 8. Xuất vật tư theo đơn thành phẩm

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 8.1 | Ba bộ trạng thái xuất theo đơn khác nhau: dùng bộ nào | sheet Admin (Chưa xuất, Xuất tạm, Xuất sản xuất, Hủy - không xuất) | 24/12 |
| 8.2 | Dòng xuất chuyển từ xuất tạm sang xuất hoàn thành lúc nào | Chuyển từ Xuất tạm sang Xuất hoàn thành khi đơn hàng hoàn thành. | 24/12 |
| 8.3 | Tính lượng vật tư, ruột gửi cho đơn có cộng % hao hụt của nơi gia công không | Không cộng % hao hụt của nơi gia công vào lượng vật tư và ruột tính theo định mức khi gửi cho đơn hàng. Hao hụt được theo dõi và tính riêng vào chi phí. | 24/12 |
| 8.4 | Xuất hoàn thành trừ tồn theo thành phẩm thực nhận nhân định mức hay số nơi gia công báo | Số thành phẩm thực nhận × định mức. Định kì đối chiếu tồn kho với NCC GC hàng tháng. | 24/12 |
| 8.5 | Tồn không đủ mà đơn vẫn cần chạy: đang xử lý thế nào | Cần xác định nguyên nhân tồn âm trước khi xử lý. Nếu đơn hàng vẫn cần chạy, cần đối chiếu số tồn thực tế, phiếu nhập – xuất và lượng vật tư đang ở nơi gia công để xác định phần thiếu, tránh tự ý xuất vượt tồn trên hệ thống. | 24/12 |

**Góp ý cho mục tiêu mục 8** (24/12):

> Mục tiêu phù hợp.<br>
> - Tự động liên kết đơn hàng với BDM BTP, BDM VTBB đã được QLDL xác định.<br>
> - Tự động tính nhu cầu xuất theo sản lượng từng đợt sản xuất.<br>
> - Tự động trừ số lượng đã xuất, tránh xuất trùng giữa các đợt.<br>
> - Cảnh báo chênh lệch giữa định mức, lượng xuất và lượng thực tế sử dụng.<br>
> - Tự động đối chiếu vật tư xuất – hoàn trả – hao hụt theo từng đơn và NCC gia công.<br>
> - Cho phép tra cứu tồn kho vật tư tại kho công ty và kho NCC gia công.<br>
> - Tự động tổng hợp chi phí vật tư thực tế theo từng đơn hàng, thương hiệu và sản phẩm.<br>
> - Lưu lịch sử thay đổi định mức, phiếu xuất và người phê duyệt.<br>
> Mục tiêu: Tự động hóa việc cấp phát, kiểm soát tiêu hao và đối chiếu vật tư; giảm thao tác thủ công, hạn chế thất thoát và hỗ trợ tính giá vốn thực tế chính xác hơn.

## Mục 9. Tồn kho, lô và hàng lỗi

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 9.1 | Hàng lỗi đang ghi theo ba cách: giữ cách nào | Đề xuất quản lý hàng lỗi bằng trạng thái lô hàng riêng (Kho lỗi) trên cùng mã hàng, không cần tạo nhiều kho lỗi theo từng cách ghi.<br><br>Khi chuyển sang trạng thái lỗi, phần mềm lưu kết quả kiểm nghiệm hoặc biên bản sự cố làm căn cứ và vẫn truy xuất được nơi gia công, lô hàng, số lượng. | 24/12 |
| 9.2 | Số lô, NSX, HSD hầu như trống: số lô lấy từ đâu, vì sao để trống | Bắt buộc nhập số lô, ngày sản xuất và hạn sử dụng khi nhập kho. Phần mềm cần thiết lập trường bắt buộc, không cho hoàn tất phiếu nhập nếu thiếu thông tin. | 24/12 |
| 9.3 | Tìm lô nguyên liệu của một lô thành phẩm bằng cách nào, mất bao lâu | Đề xuất ERP liên kết số lô nguyên liệu – BTP – thành phẩm theo từng đơn gia công để truy xuất nhanh. | 24/12 |
| 9.4 | Tồn tạm tính vào tồn có thể sản xuất khi nào; ai quyết | Tồn tạm chỉ được tính vào tồn có thể sản xuất khi hàng đã được xác nhận đủ điều kiện sử dụng. QLSX quyết định | 24/12 |
| 9.5 | Chuyển sang phần mềm: lấy số chốt cuối tháng nào làm tồn đầu kỳ | Nên lấy số tồn đã đối chiếu và chốt tại ngày trước ngày chính thức chuyển sang phần mềm làm tồn đầu kỳ, bảo đảm số liệu liên tục và không trùng nhập – xuất. | 24/12 |
| 9.6 | Sổ phòng Sản xuất có theo dõi giá trị tồn thành phẩm không | Sổ kho của phòng Sản xuất nên theo dõi số lượng tồn; giá trị tồn thành phẩm do bộ phận Giá vốn theo dõi. | 24/12 |

**Góp ý cho mục tiêu mục 9** (24/12):

> Mục tiêu phù hợp.<br>
> - Theo dõi tồn kho theo mã hàng, lô, kho và trạng thái sử dụng.<br>
> - Tự động cảnh báo tồn âm, tồn thấp, hàng gần hết hạn và hàng tồn lâu.<br>
> - Theo dõi lịch sử nhập – xuất – điều chuyển của từng lô.<br>
> - Cho phép chuyển trạng thái lô từ kho sử dụng được sang kho lỗi, lưu kèm kết quả kiểm nghiệm.<br>
> - Tự động đối chiếu tồn kho thực tế với tồn trên hệ thống.<br>
> - Theo dõi riêng hàng lỗi, hàng chờ kiểm nghiệm và hàng được phép sử dụng.<br>
> - Truy xuất nguồn gốc lô hàng từ nguyên liệu, BTP đến thành phẩm và đơn gia công.<br>
> - Hỗ trợ kiểm kê, ghi nhận chênh lệch và lưu lịch sử điều chỉnh.<br>
> Mục tiêu: Kiểm soát chính xác số lượng, chất lượng và tình trạng từng lô hàng; giảm đối chiếu thủ công, hạn chế tồn âm và thất thoát vật tư.

## Mục 10. Đối chiếu tồn với nơi gia công và chốt sổ

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 10.1 | Số tồn đem đối chiếu là số tại ngày cuối tháng hay ngày nơi gia công gửi | Ngày NCC GC gửi số liệu tồn kho đối chiếu | 24/12 |
| 10.2 | Biên bản xác nhận tồn tháng trước ký xong trước ngày mấy | Cần thống nhất thời hạn nội bộ. Đề xuất hoàn tất ký biên bản xác nhận tồn kho tháng trước trước ngày 10 của tháng kế tiếp. | 24/12 |
| 10.3 | Đối chiếu từng dòng theo mã và kho, thêm thương hiệu, hay thêm số lô | Đối chiếu theo mã hàng, kho, thương hiệu và số lô (nếu có) để đảm bảo truy xuất chính xác tồn kho. | 24/12 |
| 10.4 | Lệch bao nhiêu thì phải lập Biên bản kiểm tra và giải trình | Chênh lệch trong ngưỡng hao hụt đã thỏa thuận trong hợp đồng với NCC GC thì không cần lập biên bản. Nếu vượt ngưỡng, phải lập Biên bản kiểm tra và giải trình. | 24/12 |
| 10.5 | Drive, Misa Nội bộ, Misa Thuế ra ba số khác nhau: sửa nguồn nào trước | Cần đối chiếu với chứng từ gốc và xác định nguyên nhân chênh lệch trước, sau đó xác định hệ thống cần điều chỉnh. Không mặc định sửa Drive, MISA Nội bộ hay MISA Thuế trước. | 24/12 |
| 10.6 | Phần lệch không phải hao hụt ghi bằng loại nhập hay xuất nào | Ghi nhận bằng phiếu điều chỉnh tăng hoặc giảm tồn kho theo kết quả đối chiếu. Phần chi phí chênh lệch sẽ xem xét và xác định bên chịu trách nhiệm. | 24/12 |
| 10.7 | Khóa sổ riêng từng nơi gia công hay khóa chung cả tháng | Nên khóa riêng sổ tồn từng NCC GC ngay khi hai bên đã đối chiếu và xác nhận khớp, không cần chờ tất cả NCC GC hoàn tất. | 24/12 |

**Góp ý cho mục tiêu mục 10** (24/12):

> Mục tiêu phù hợp.<br>
> - Tự động tổng hợp tồn kho tại từng NCC gia công theo mã hàng, số lô và đơn hàng.<br>
> - Đối chiếu số liệu tồn trên hệ thống với số liệu NCC xác nhận.<br>
> - Cảnh báo chênh lệch nhập – xuất – tồn và các lô chưa xác nhận.<br>
> - Theo dõi nguyên nhân chênh lệch, người phụ trách và tình trạng xử lý.<br>
> - Lưu biên bản xác nhận tồn kho định kỳ của từng NCC.<br>
> - Tự động khóa dữ liệu kỳ đã chốt, chỉ cho phép điều chỉnh khi có phân quyền.<br>
> - Xuất báo cáo tồn kho, công nợ vật tư và giá trị tồn theo từng NCC.<br>
> Mục tiêu: Giảm đối chiếu thủ công, kiểm soát chính xác hàng tại nơi gia công và đảm bảo số liệu tồn kho được xác nhận, thống nhất trước khi chốt kỳ.

## Mục 11. Báo cáo và việc hay phải làm lại

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 11.1 | Ba báo cáo cần nhất: ai xem, lúc nào, để quyết gì | 1. Báo cáo tiến độ đơn hàng: QLSX, Điều phối TP xem hằng ngày để theo dõi tiến độ và đơn hàng chậm.<br>2. Báo cáo nhập – xuất – tồn: QLSX, Điều phối VTBB, ĐP NL/BTP xem hằng ngày để kiểm soát NL/BTP/VTBB.<br>3. Báo cáo giá vốn sản phẩm: Giá vốn, Kinh doanh, QLSX xem khi khảo sát giá hoặc duyệt đơn hàng. | 24/12 |
| 11.2 | Ba bước hay phải làm lại nhất; vì sao hay sai | 1. Cập nhật giá vốn: Phải kiểm tra, điều chỉnh khi giá đầu vào hoặc phí gia công thay đổi.<br>2. Cập nhật định mức BTP, VTBB, TP: Dễ sai do có nhiều phiên bản định mức và thay đổi cấu thành.<br>3. Kiểm tra điều kiện đơn hàng: Phải kiểm tra lại do thiếu thông tin hoặc dữ liệu chưa được cập nhật. | 24/12 |

**Góp ý cho mục tiêu mục 11** (24/12):

> Mục tiêu phù hợp.<br>
> - Tự động tổng hợp báo cáo giá vốn, nhập – xuất – tồn, hàng lỗi và tồn tại NCC GC.<br>
> - Theo dõi tiến độ đơn hàng, phiếu duyệt giá và hồ sơ thanh toán.<br>
> - Tự động cảnh báo dữ liệu thiếu, sai lệch hoặc chưa được xác nhận.<br>
> - Lưu lịch sử chỉnh sửa và truy xuất người thực hiện.<br>
> - Cho phép xuất báo cáo theo mã hàng, thương hiệu, NCC GC, đơn hàng và thời gian.<br>
> - Tự động đối chiếu dữ liệu giữa Drive, MISA Nội bộ và MISA Thuế.<br>
> - Có bảng theo dõi công việc tồn đọng, nguyên nhân và bộ phận chịu trách nhiệm.<br>
> - Cho phép thiết lập mẫu báo cáo tự động, hạn chế tổng hợp Excel thủ công.<br>
> Mục tiêu: Giảm nhập liệu và làm lại nhiều lần, tăng khả năng truy xuất, kiểm soát tiến độ và đảm bảo số liệu báo cáo thống nhất giữa các bộ phận.

## Mục 12. Hướng dẫn người mới

| Mã | Câu hỏi (rút gọn) | Câu trả lời nguyên văn | Ngày |
|---|---|---|---|
| 12.1 | Người mới được ai kèm, bao lâu thì tự làm được | - Người kèm: Trưởng nhóm hoặc nhân viên có kinh nghiệm trực tiếp hướng dẫn theo từng nghiệp vụ.<br>- Thời gian: Dự kiến 2–4 tuần, tùy vị trí và mức độ phức tạp của công việc. | 24/12 |
| 12.2 | Việc nào người mới hay làm sai nhất | 1. Chọn định mức: Chọn nhầm phiên bản BDM BTP, VTBB hoặc TP khi một sản phẩm có nhiều định mức còn hiệu lực.<br>2. Kiểm tra điều kiện đơn hàng: Bỏ sót hoặc xác nhận sai các điều kiện trước khi đơn hàng được triển khai.<br>3. Tính lượng nguyên liệu, BTP, VTBB: Nhập sai số lượng, đơn vị tính hoặc mã vật tư theo định mức.<br>4. Cập nhật giá vốn: Nhập nhầm giá, phí gia công, điều kiện thanh toán hoặc sử dụng giá chưa được duyệt.<br>5. Theo dõi nhập – xuất – tồn: Nhầm mã hàng, lô hàng, kho hoặc trạng thái xuất tạm và xuất hoàn thành.<br>Yêu cầu phần mềm: Nên có hướng dẫn chi tiết, dữ liệu kiểm tra và cảnh báo tại từng bước; đặc biệt là bước chọn định mức, kiểm tra điều kiện đơn hàng và cập nhật giá vốn. | 24/12 |

**Góp ý cho mục tiêu mục 12** (24/12):

> Mục tiêu phù hợp.<br>
> - Tích hợp quy trình hướng dẫn theo từng vị trí công việc và quyền hạn được phân công.<br>
> - Xây dựng hướng dẫn thao tác trực tiếp trên từng màn hình ERP.<br>
> - Có dữ liệu mẫu và môi trường thực hành trước khi thao tác dữ liệu thật.<br>
> - Tự động kiểm tra lỗi, cảnh báo thiếu thông tin và hướng dẫn cách khắc phục.<br>
> - Có chức năng tìm kiếm hướng dẫn theo từ khóa, mã hàng, nghiệp vụ.<br>
> - Lưu lịch sử đào tạo, kết quả kiểm tra và mức độ hoàn thành của nhân viên mới.<br>
> - Tự động cập nhật tài liệu hướng dẫn khi quy trình hoặc phần mềm thay đổi.<br>
> - Có chatbot nội bộ hỗ trợ giải đáp nghiệp vụ và hướng dẫn thao tác 24/7.<br>
> Mục tiêu: Giúp nhân viên mới tự học, tự thao tác và xử lý nghiệp vụ đúng quy trình; giảm phụ thuộc vào nhân viên cũ, hạn chế sai sót và rút ngắn thời gian đào tạo.
