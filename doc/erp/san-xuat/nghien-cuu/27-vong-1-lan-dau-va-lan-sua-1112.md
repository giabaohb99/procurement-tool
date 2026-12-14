# Vòng 1: câu trả lời lần đầu và lần sửa 11–12/12

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 14/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Nguồn:

- **Lần đầu:** bảng trả lời xuất từ trang hỏi đáp lúc 08:11 ngày 05/12/2026, đã tổng hợp ở
  [`22-ket-qua-phong-van-vong-1-san-pham-kho.md`](22-ket-qua-phong-van-vong-1-san-pham-kho.md).
- **Lần sửa:** trang hỏi đáp, đọc ngày 14/12/2026. Ms Mi mở lại và sửa **25 câu**: 3 câu ngày 11/12 (SP-1.2, SP-1.4, SP-1.9), 22
  câu ngày 12/12.

Tệp chỉ ghi ý chính, không chép nguyên văn. Mỗi câu có ba dòng: lần đầu, lần sửa, khác gì và ảnh hưởng tới phần đang làm.

## Đọc nhanh

| Nhóm | Câu | Ý nghĩa |
|---|---|---|
| A. Đổi ý, lệch với thiết kế đang làm | KHO-7.3, KHO-6.7, KHO-1.4, SP-2.3, SP-1.4, SP-1.9, KH-5.1 | Phải sửa tài liệu thiết kế; KHO-7.3, KHO-6.7, SP-1.4 đụng mã Kho đang viết |
| B. Nói rõ thêm, thiết kế chưa có | KHO-2.3, KHO-7.6, KHO-7.2, KH-3.6, KH-1.2, KH-2.2, KHO-5.2 | Bổ sung chức năng hoặc ô dữ liệu |
| C. Chỉ thêm ý, không lệch | SP-1.2, SP-4.1, SP-4.2, SP-6.5, SP-6.7, KH-3.1, KH-3.2, KH-3.3, KH-3.5, KH-8.3, KH-8.4 | Ghi nhận, không đổi thiết kế |

## A. Đổi ý, lệch với thiết kế đang làm

### KHO-7.3. Số thành phẩm nhận về khác số nơi gia công báo thì vật tư trừ theo số nào?

- **Lần đầu:** trừ theo *sản xuất thực tế (số thực tế nhận)*; chưa thành phẩm thì không trừ.
- **Lần sửa:** trừ theo số thành phẩm **thực sản xuất tại nơi gia công**, ghi **lúc nơi gia công báo có hàng**. Nhận về khác số:
  nơi gia công báo nhầm thì sửa số sản xuất và lượng đã trừ; sản xuất đủ nhưng thiếu hoặc hỏng lúc giao nhận thì **giữ nguyên**
  lượng đã trừ, ghi thiếu / lỗi thành phẩm, bên có lỗi chịu. Đơn chỉ *hoàn thành* khi khớp ba số: số sản xuất, số hóa đơn, số
  thực nhận.
- **Khác gì:** lần đầu gộp *sản xuất* với *thực nhận*; lần sửa tách hai số, trừ vật tư theo số sản xuất. Lệch điểm tự quyết 15
  của Kho (`01-co-so-du-lieu-so-kho.md`: lượng xuất theo tổng thành phẩm **thực nhận**).

### KHO-6.7. Giá bình quân tính lúc nào; giá về muộn có tính lại không; hàng chưa có giá ghi thế nào?

- **Lần đầu:** tính giá mỗi lần nhập, **bắt buộc có hóa đơn (có giá) mới nhập kho**. NL / BTP: tồn theo giá trung bình cộng, chi
  tiết theo giá từng lô; VTBB trung bình cộng là đủ.
- **Lần sửa:** tính lại ngay sau mỗi lần nhập có giá. Giá về muộn hoặc sửa sau: **kỳ chưa khóa thì tính lại giá tồn và các phiếu
  đã xuất** từ lần nhập đó, có lịch sử; kỳ đã khóa thì không sửa số cũ, ghi phần chênh vào kỳ hiện tại theo hướng dẫn Kế toán.
  Hàng chưa có giá: vẫn nhập số lượng, lấy **giá trên đơn mua hoặc hợp đồng làm giá tạm**, gắn cờ *giá tạm*, nhắc khi quá hạn chưa
  có hóa đơn; có hóa đơn thì thành giá chính thức.
- **Khác gì:** bỏ điều kiện *có hóa đơn mới nhập*; thêm giá tạm và tính lại phiếu đã xuất. Lệch thiết kế Kho: nhập chưa có giá thì
  giá 0 kèm cảnh báo rồi lập phiếu điều chỉnh giá trị; không tính lại giá các phiếu sau (tệp 01, luật giá bình quân và điểm tự
  quyết 9).

### KHO-1.4. Hàng lỗi theo dõi ở kho riêng hay là một loại tồn trong cùng kho?

- **Lần đầu:** hàng lỗi là **một loại tồn trong cùng kho**.
- **Lần sửa:** hàng lỗi ở **kho hàng lỗi riêng** của từng nơi (KHO NCCXL_...), là kho trên sổ, hàng có thể nằm cùng chỗ với kho
  thường. Phát hiện lỗi thì lập phiếu chuyển sang kho lỗi; xử lý xong dùng được thì chuyển ngược, hủy thì xuất hủy. Báo cáo tồn có
  cột *Tồn lỗi* lấy số từ kho lỗi.
- **Khác gì:** đảo ngược hẳn. **Khớp** mô hình kho ba cấp chốt 12/12 (kho con loại Lỗi). Chỉ còn tài liệu cũ ghi ngược: tệp 22 mục
  M4, `12-kho.md`, phần tình trạng lỗi trong khóa tồn của tệp Kho 01.

### SP-2.3. Mỗi loại mã có những tình trạng nào; mã ngưng dùng xử lý ra sao?

- **Lần đầu:** *không cần quan tâm đến cột đó* (cột tình trạng trên sổ nhãn mác).
- **Lần sửa:** không dùng cột cũ. Phần mềm dùng **một bộ bốn trạng thái chung** cho mọi loại mã: *Chờ duyệt* (chưa được dùng),
  *Đang dùng*, *Tạm ngưng* (không tạo đơn mới, vẫn xử lý đơn dở và tồn), *Ngưng hẳn* (chỉ tra cứu, chỉ chuyển khi **hết tồn và hết
  công nợ**). Không xóa, không dùng lại mã cũ. Trạng thái nơi gia công duyệt nhãn **theo dõi riêng trên đơn hàng**. Người chuyển
  trạng thái: QLSX và người đang quản lý khai báo.
- **Khác gì:** lần đầu không có ý kiến; lần sửa đưa ra bộ trạng thái cụ thể. Lệch mã Sản phẩm: `ProductBizStatus` chỉ có ba giá
  trị (Đang dùng, Tạm ngưng, Ngưng), **thiếu Chờ duyệt**, chưa kiểm hết tồn / công nợ khi ngưng; `design_status` trên mã có
  *Chờ nơi gia công duyệt* trong khi phòng muốn theo dõi việc này trên đơn.

### SP-1.4. Bán thành phẩm là gì, có mấy loại?

- **Lần đầu:** *đúng* (xác nhận cách hiểu bốn loại BTPR, BTPM, BTPNK, BTPCT).
- **Lần sửa:** viết lại định nghĩa: BTPR là ruột mua về tự phối, **hoặc hình thành từ BTPNK + chi phí nhập khẩu, hoặc nguyên liệu
  + phí phối**; BTPM mua từ nơi gia công, dự kiến bỏ năm 2027; BTPNK ghi công nợ nhà cung cấp nước ngoài, **chưa gồm chi phí nhập
  khẩu**; BTPCT ghi công nợ khi nơi gia công bán gộp ruột với chai, thùng hoặc phí đóng gói, **dùng để tính giá vốn, không theo dõi
  như tồn ruột**.
- **Khác gì:** thêm nguồn hình thành BTPR và tính chất BTPCT. Lệch Kho đợt 1: đang coi mọi mã đều quản tồn, BTPCT phải là mã không
  quản tồn.

### SP-1.9. Cấu thành nội bộ và cấu thành thuế là gì?

- **Lần đầu:** đúng; cấu thành nội bộ ghi được phần khách hàng mang qua, còn cấu thành thuế thì **phần khách mang qua chuyển thành
  bên mình chuẩn bị**.
- **Lần sửa:** cấu thành nội bộ có **ba bên**: công ty, khách hàng, nơi gia công. Cấu thành thuế ghi theo hóa đơn, chứng từ của
  công ty đứng ra cấu thành; phần khách mang qua **chỉ ghi là công ty chuẩn bị khi công ty đã mua lại và có hóa đơn, chứng từ hợp
  lệ**; khách chỉ gửi để gia công thì theo dõi riêng là **vật tư của khách**. Hai bảng có thể khác nhau nhưng phải đối chiếu và
  giải thích được phần chênh.
- **Khác gì:** từ *luôn chuyển* thành *chỉ chuyển khi có hóa đơn*. Khớp kho con *Giữ hộ* (không tính vào tổng); tệp 22 mục 3.1
  đang ghi theo lần đầu.

### KH-5.1. Chia việc và thứ tự làm có ổn không?

- **Lần đầu:** làm xen: hợp đồng với nơi gia công, cảnh báo hợp đồng hết hạn, hồ sơ giấy phép của nơi gia công.
- **Lần sửa:** đồng ý cách chia. Làm xen **ngay sau phần dữ liệu gốc**: hợp đồng nơi gia công, cảnh báo hết hạn **trước 3 tháng
  và đếm ngược ngày**, hồ sơ giấy phép nơi gia công, **giấy tờ pháp lý sản phẩm**. Lý do: phần này độc lập, có hạn pháp lý, chặn
  được rủi ro gửi đơn khi giấy tờ hết hạn. **Giá vốn làm sau kho** vì phụ thuộc số kho và chờ Kế toán chốt cách tính.
- **Khác gì:** thêm thời điểm (sau dữ liệu gốc), mốc 3 tháng, pháp lý sản phẩm và thứ tự giá vốn. Lệch lộ trình 26/11: phần nơi gia
  công đang ở phase 8.

## B. Nói rõ thêm, thiết kế chưa có

### KHO-2.3. Một dòng nhập kho VTBB ghi gì; cột nào bắt buộc?

- **Lần đầu:** liệt kê 16 cột, chưa nói cột nào bắt buộc.
- **Lần sửa:** **bắt buộc**: ngày nhập, phân loại nhập, kho, thương hiệu, mã VTBB, số lượng, **mã đơn mua trên Misa** (với nhập
  mua), **ảnh phiếu nhập**. **Tự lấy**: tên, đơn vị tính, nhà cung cấp, đơn vị nhận hóa đơn, số hóa đơn, tên trên hóa đơn, đơn
  giá. **Tự tính**: thành tiền. Tùy chọn: mã đơn / mã phiếu nhập, ghi chú. Hóa đơn về sau thì bổ sung, không chặn nhập tạm.
- **Khác gì:** có phân loại bắt buộc / tự lấy / tùy chọn. Thiết kế Kho chưa có ô mã đơn mua Misa, đính kèm chưa bắt buộc, thương
  hiệu trống thì tự đưa về DEGO.

### KHO-7.6. Có khóa sổ kho theo tháng không; ai mở lại?

- **Lần đầu:** nên khóa khi số đã khớp; QLSX mở lại, ghi lịch sử bản sao lưu điều chỉnh.
- **Lần sửa:** khóa sau khi đã đối chiếu với nơi gia công và Misa. Sau khóa không thêm, sửa, xóa; sai sót ghi **phiếu điều chỉnh ở
  tháng hiện tại**. Mở lại: chỉ QLSX, có lý do; **kỳ đã gửi số cho Kế toán thì cần Kế toán đồng ý**; lưu bản trước khi mở.
- **Khác gì:** thêm điều kiện Kế toán đồng ý và cách xử lý sai sót. Thiết kế Kho đã có chốt / mở lại có lý do và nhật ký; chưa có
  bước Kế toán đồng ý và bản chụp trước khi mở.

### KHO-7.2. Xuất quá tồn thì xử lý thế nào?

- **Lần đầu:** chặn giao dịch, báo lỗi để người dùng kiểm lại số lượng và giao dịch trước đó.
- **Lần sửa:** chặn theo kho + thương hiệu + mã (và lô nếu có), **báo rõ thiếu bao nhiêu và các giao dịch gần nhất**. Cách gỡ:
  ghi bổ sung phiếu nhập thiếu, chuyển kho, mua bán nội bộ giữa thương hiệu, hoặc giảm số xuất. **Không có quyền bỏ qua.**
- **Khác gì:** cùng ý chặn; thêm nội dung câu báo và cách gỡ. Thiết kế Kho đã chặn; cần thêm số thiếu và giao dịch gần nhất vào câu
  báo.

### KH-3.6. Giữ cả tồn nội bộ và tồn thuế, hay tồn thuế vẫn ở Misa?

- **Lần đầu:** cần theo dõi cả hai.
- **Lần sửa:** tồn nội bộ ghi trực tiếp trên phần mềm; **tồn thuế lấy từ Misa theo công ty, chỉ xem, không sửa**. Phần mềm hiện
  chênh lệch và nguyên nhân để xử lý **trước khi** duyệt đơn, chuyển kho, xuất bán.
- **Khác gì:** rõ cách lấy tồn thuế và chỗ dùng. Chưa có trong thiết kế (cần nạp tồn Misa và màn chênh lệch; theo luật tuân thủ thì
  chỉ cảnh báo).

### KH-1.2. Bảng phòng ban tham gia đã đúng và đủ chưa?

- **Lần đầu:** đủ, có tên người gặp từng bộ phận; nơi gia công không dùng app, các bộ phận lấy thông tin và cập nhật thay.
- **Lần sửa:** giữ nguyên danh sách; thêm: **cần chức năng nạp tệp của nơi gia công và xuất tệp / phiếu gửi nơi gia công**.
- **Khác gì:** thêm nhu cầu nạp / xuất tệp. Chưa có trong thiết kế.

### KH-2.2. Ngoài 13 quy trình còn quy trình nào chưa có?

- **Lần đầu:** *quy trình chính thức*.
- **Lần sửa:** 13 quy trình là bản phòng chọn để xây phần mềm. Còn thiếu hoặc chưa hoàn chỉnh: (1) nhập kho ruột thu hồi, vật tư dư
  sau sản xuất; (2) khảo sát nguyên liệu, ruột (đang dùng chung mẫu bao bì); (3) xử lý hao hụt phía thuế; (4) test mẫu với Lab; (5)
  phân quyền ký hồ sơ; (6) kiểm đếm và khóa sổ kho tháng.
- **Khác gì:** từ một câu thành danh sách sáu việc. Điểm (1) cần ghi nhớ cạnh câu cũ KHO-4.9 (vật tư dư để lại nơi gia công): hàng
  vẫn để ở nơi gia công nhưng phải nhập trên sổ.

### KHO-5.2. Còn báo cáo kho nào chưa có; báo cáo nào gửi Kinh doanh, Kế toán, Ban giám đốc?

- **Lần đầu:** chỉ liệt kê nhóm báo cáo: QLDL, giá vốn, ĐP NL/BTP, pháp lý, sự cố.
- **Lần sửa:** thêm người nhận. **Kinh doanh:** tồn theo thương hiệu, hàng sắp thiếu, tồn lâu, phí lưu kho, tiến độ. **Kế toán:**
  xuất nhập tồn tháng, biên bản đối chiếu tồn, công nợ, giá vốn thực tế, hàng chưa có hóa đơn. **Ban giám đốc:** tổng hợp giá trị
  tồn, tồn lâu, sự cố, công nợ.
- **Khác gì:** có danh sách theo người nhận. Cần đối chiếu với báo cáo KB01..KB14 của Kho.

## C. Chỉ thêm ý, không lệch

| Câu | Lần đầu | Lần sửa | Khác gì |
|---|---|---|---|
| SP-1.2 Tên pháp lý và tên nhãn hiệu | *Đúng* | Viết lại định nghĩa; mã hàng hóa xác định theo SP-1.1, **không chỉ theo tên nhãn hiệu + quy cách**; hai tên pháp lý chỉ dùng chung ruột khi thành phần, hàm lượng, dạng thuốc phù hợp đăng ký của cả hai và Pháp lý sản xuất xác nhận | Sửa một chỗ trong cách hiểu của DX về cách xác định mã |
| SP-4.1 Quy trình liên quan sản phẩm | *Câu hỏi chưa rõ* | Tám quy trình: khai báo mã (QT2), công thức và test mẫu (QT8), định mức BTP (QT8), định mức VTBB (QT9), định mức TP (QT6), định mức thuế (QT7), **duyệt pháp lý theo đơn (QT5)**, **khảo sát và tính giá vốn (QT3)**; ba sổ phụ: khảo sát công nghệ, cọc nhãn, mẫu cho tặng | Từ không trả lời thành danh sách đủ, thêm QT5 và QT3 |
| SP-4.2 Khai báo mã mới | Đúng với mã Misa; còn hình thức thứ hai không qua Misa | Hai luồng: **A** mã cần trên Misa: kiểm trùng, lập mã, QLSX duyệt (mã Thu mua thì quản lý Thu mua), gửi Kế toán qua nhóm Zalo, Kế toán tạo trên Misa, rồi chuyển *Đang dùng*; **B** mã chỉ dùng trong sản xuất (mã định mức, mã yêu cầu): lập, duyệt, dùng ngay. Làm khi phát sinh | Nêu rõ ví dụ luồng B và bước chuyển *Đang dùng*; khớp hướng M1 của DX (khai trên phần mềm trước) |
| SP-6.5 Giá vốn sản xuất và giá vốn kinh doanh | Sắp thống nhất một giá vốn chung | Hiện có hai giá; sắp tới **một giá vốn chung**; khoản Kinh doanh cộng thêm tách thành **giá tham chiếu bán**; số liệu cũ giữ hai cột để tra | Thêm tên *giá tham chiếu bán*, khớp hướng M3 |
| SP-6.7 Giá vốn gắn với cái gì | Tính ở ba lúc; phí gia công theo nơi; không có giá vốn chuẩn | Gắn với **từng đơn**: mã + nơi gia công + phiên bản định mức + thời điểm; hiện giá thực tế gần nhất, **cảnh báo khi giá mới lệch nhiều** | Thêm khóa gắn giá và cảnh báo lệch; ý *không có giá vốn chuẩn* giữ nguyên |
| KH-3.1 Khó khăn khi làm bằng sheet | Lịch sử, phân quyền, không có tiến trình | Thêm: **không xác định được ai làm gì, tần suất, sai sót, độ trễ** | Thêm một ý |
| KH-3.2 Muốn đổi điều gì trước | Thay Drive bằng app | Chín ưu tiên theo thứ tự: dữ liệu gốc; kho nhập một lần dùng chung; giá vốn tức thời; pháp lý tự kiểm theo giấy phép gốc; lịch sử trễ của đơn; sự cố; hợp đồng nơi gia công đối soát tự động; luồng ký có thể ký số; nối phần mềm Thu mua, Thiết kế, Kế toán, Kinh doanh | Từ một câu thành danh sách ưu tiên |
| KH-3.3 Mong phần mềm giúp gì nhất | Xử lý được mọi vấn đề nêu trên | Bảy điều: nhập một lần dùng chung; giá vốn tức thời; tồn đúng thực tế, chặn xuất quá tồn; tiến độ từng đơn, nhắc trễ; đối chiếu nơi gia công và Kế toán nhanh; phân quyền và lịch sử; giảm thủ tục, ký chứng từ, nhập tay | Cụ thể hóa |
| KH-3.5 Báo cáo muốn có | Dự chi; giao việc và tiến độ cá nhân; trễ hạn và nhắc việc | Dự chi **theo nơi gia công, theo ngày / tuần / tháng**; thêm **khối lượng công việc** và **KPI** (bảng KPI gửi sau) | Thêm hai báo cáo |
| KH-8.3 Đổi yêu cầu sau khi đã xác nhận | Báo trong nhóm Zalo, gắn tên thành viên DX | Năm bước: báo nhóm Zalo gắn tên đầu mối phòng và DX; đầu mối ghi **sổ thay đổi** (nội dung, lý do, mức gấp); DX báo ảnh hưởng và thời gian; **sửa nhỏ đầu mối duyệt, đổi quy trình / cách tính / phân quyền thì Trưởng phòng duyệt**; DX chỉ làm khi đã duyệt | Thành quy trình có người duyệt |
| KH-8.4 Trao đổi trực tiếp hay văn bản | Trực tiếp, lịch họp báo trước | Đề xuất của DX: gửi vấn đề kèm phương án lên nhóm Zalo, Trưởng phòng chốt. Vấn đề cần trao đổi: **dưới 3 vấn đề** gửi Zalo hoặc gặp Trưởng phòng; **từ 3 vấn đề** họp trực tiếp, báo nội dung trước; **sau họp DX gửi biên bản** để phòng xác nhận | Thêm phân cấp theo số vấn đề và biên bản sau họp |
