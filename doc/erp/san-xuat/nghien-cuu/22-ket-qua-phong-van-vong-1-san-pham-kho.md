# Kết quả phỏng vấn vòng 1: Sản phẩm và Kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 14/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án đọc | — |

## Cập nhật theo trả lời sửa 11–12/12 (bản 1.1, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-1.4 | Mục 4 dòng *Hàng lỗi*, mâu thuẫn M4 | Đảo lại: hàng lỗi ở **kho lỗi riêng** của từng nơi. M4 đã giải theo hướng kho riêng (kho con Lỗi) | — |
| SP-1.9 | Mục 3.1 | Phần khách mang qua chỉ chuyển thành *công ty chuẩn bị* khi công ty đã mua lại có hóa đơn; không thì là vật tư của khách | — |
| KHO-6.7, KHO-7.3 | Mục Kho: giá, trừ vật tư | Bỏ điều kiện có hóa đơn mới nhập (giá tạm); trừ vật tư theo số sản xuất, không theo số thực nhận | — |
| SP-2.3, SP-1.4, KH-5.1 | Mục Sản phẩm, mục 8 | Bốn trạng thái mã; BTPCT không quản tồn; phần nơi gia công làm ngay sau dữ liệu gốc | — |

Nguồn: bảng trả lời bộ câu hỏi phòng Sản xuất bản 2.0, xuất từ trang hỏi đáp lúc 08:11 ngày 05/12/2026 (tệp
`[DX] bang-tra-loi-cau-hoi-phong-sx-ban-2.0-20261205-0811.xlsx`, không đưa vào repo). Câu hỏi gốc ở
[`../chuc-nang/cau-hoi/`](../chuc-nang/cau-hoi/README.md). Câu hỏi vòng 2 ở
[`../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md`](../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md).

## 1. Đọc nhanh

- Phòng Sản xuất trả lời **200/201 câu**, xác nhận hoàn tất 158 câu. Chỉ còn SP-3.7 (sheet nào để in) thiếu một phần.
- Phần lớn cách hiểu của team DX được xác nhận **đúng**. Khung dữ liệu Sản phẩm (ba loại định mức, bốn loại bán thành phẩm, ba
  loại nguyên liệu, 11 phân loại vật tư bao bì) và khung Kho (loại tồn, loại nhập, loại xuất) đủ để thiết kế.
- Có **12 chỗ mâu thuẫn hoặc chưa rõ** cần hỏi lại (mục 5). Ba chỗ ảnh hưởng thiết kế nhiều nhất: mã tạo ở phần mềm hay Misa
  trước (M1), giá vốn một mức hay hai mức (M3), hàng lỗi là kho riêng hay tình trạng (M4).
- Khoảng 10 câu được trả lời *xem Drive*: team DX tự đọc Drive, không hỏi lại (mục 6).
- Có 7 câu phòng ghi *không hiểu câu hỏi*. Vòng 2 viết ngắn hơn, mỗi câu một ý, có phương án để chọn (mục 7).

**Quy mô thật** (phần Kế hoạch, mục 4): 47 đến 100 đơn thành phẩm mỗi tháng; khoảng 1.400 mã hàng hóa đang dùng; khoảng 3.000 mã
vật tư bao bì đang dùng; 69 mã bán thành phẩm và nguyên liệu; khoảng 15 nơi gia công; 3 đến 5 mã mới mỗi tháng; đối chiếu tồn
với nơi gia công 1 lần mỗi tháng; trung bình 45 sự cố mỗi tháng; 30 đến 41 yêu cầu khảo sát giá vốn mỗi tháng; khoảng 13 người
trong phòng sẽ dùng phần mềm.

## 2. Nguyên tắc làm việc phòng đã chốt

Phần Kế hoạch (KH-1.1, KH-6.2, KH-7.1, KH-7.2, KH-8):

1. Phần mềm làm theo cách phòng đang làm; chỗ nào đổi cách làm thì hai bên bàn, phòng đồng ý trước. Đổi quy trình thì **Trưởng
   phòng duyệt cuối**.
2. Mỗi bên một đầu mối. Phòng phản hồi trong 2 ngày làm việc; quá hạn thì DX nhắc lại, không tự làm.
3. Mỗi việc xong là dùng được ngay.
4. Một việc **đạt** khi: chạy số liệu thật khớp sheet đang dùng và khớp số kế toán; ít nhất 2 người làm trọn một lượt việc thật
   không quay về sheet; không còn chỗ vướng chặn việc; phân quyền, lịch sử, truy theo lô chạy đúng; có hướng dẫn và phương án dự
   phòng.
5. Dữ liệu gốc (mã hàng, công thức / định mức, nơi gia công, đơn giá gia công) chỉ lưu một nơi, mỗi loại một người chịu.
6. Nơi gia công **không** dùng phần mềm; các bộ phận lấy thông tin và nhập thay.
7. Triển khai lần lượt: Sản xuất trước, các bộ phận khác chạy song song; triển khai xong đồng loạt thì bỏ hẳn sheet.
8. Dữ liệu cũ phải đưa vào: tồn kho, định mức, dữ liệu đầu vào, việc đang dở.
9. Trao đổi trực tiếp, lịch họp báo trước nội dung. Thay đổi yêu cầu báo qua nhóm Zalo, gắn tên thành viên DX.
10. Làm xen thêm: hợp đồng với nơi gia công, cảnh báo hợp đồng hết hạn, hồ sơ giấy phép nơi gia công.

Khó khăn khi dùng sheet (KH-3.1): không theo dõi được lịch sử, không phân quyền bảo mật được, không có tiến trình trước sau khi xử
lý. Báo cáo muốn có thêm (KH-3.5): báo cáo dự chi; giao việc và tiến độ cá nhân; báo cáo trễ hạn và nhắc việc.

## 3. Sản phẩm: điều đã chốt

### 3.1 Định nghĩa và loại mã

| Điều | Đã chốt | Câu |
|---|---|---|
| Sản phẩm | Một mã hàng hóa (HH + 4 số). Dữ liệu nội bộ dùng **mã và tên nội bộ**, không có tên pháp lý; có thêm một ô ghi **mã và tên thuế tương ứng**. Mã có hậu tố (HH0223.1) là mã riêng, ghi mã gốc. | SP-1.1 |
| Tên pháp lý, tên nhãn hiệu | Đúng như DX hiểu: một tên pháp lý nhiều tên nhãn hiệu. | SP-1.2 |
| Thương hiệu và công ty | Đúng: thương hiệu không trùng công ty; dòng tồn mang cả công ty sở hữu hóa đơn và thương hiệu. | SP-1.3, KHO-8-8 |
| Bán thành phẩm | Bốn loại BTPR, BTPM, BTPNK, BTPCT đúng. BTPM tạo mới tới hết 31/12/2026. | SP-1.4 |
| Nguyên liệu | Ba loại NLT, NLNK, NA đúng; tên thật phụ gia NA là bảo mật. | SP-1.5, SP-7.7 |
| Vật tư bao bì | 11 phân loại theo tiền tố đúng. Hộp dùng chung được; 4 số cuối mã hộp chỉ theo sản phẩm đầu tiên. | SP-1.6, SP-2.5 |
| Dòng V, màu | Đúng. | SP-1.7 |
| Định mức | Ba loại BTP, VTBB, TP đúng. | SP-1.8 |
| Cấu thành nội bộ và thuế | Đúng. Thêm: bộ nội bộ ghi được phần khách hàng mang qua; bộ thuế thì phần khách mang qua chuyển thành phần công ty chuẩn bị. Mọi sản phẩm đều phải có định mức thuế. | SP-1.9, SP-7.6 |
| Mua thành phẩm trọn gói | Không lập định mức BTP, VTBB, TP. Mã hàng và giá vốn bằng giá nơi bán đưa. | SP-1.10 |
| Một đơn vị hai vai | **Có** đơn vị vừa là nhà cung cấp vừa là nơi gia công. | SP-1.11 |
| Phí phạt, chiết khấu | Hiện chỉ một nhà cung cấp có. Theo dõi như **chi phí tạm trích**: thống kê, chi khi cần, không chi thì hoàn vào lợi nhuận. Mã riêng: phí phạt `PT` + 2 chữ đầu NCC + 2 số (PTAN01), chiết khấu `PCK` + 2 chữ + 2 số (PCKAN01). | SP-1.12 |
| BTPNL | Là BTPR của nhà máy cũ, **không còn dùng**. Mã dạng công thức - số lô. | SP-1.12 |
| Khái niệm thêm | GVKD (giá vốn kinh doanh, xem M3); đơn hàng hoàn thành là một trạng thái đơn; kho Dr Xanh là kho vật lý chứa thành phẩm; cấp bảo mật nhóm Zalo do phòng tự quy định. | SP-1.13 |

### 3.2 Cấu trúc dữ liệu

- Mã hàng hóa = ruột + bộ vật tư bao bì + phí gia công, nối qua định mức thành phẩm (SP-2.1 đúng). Sổ Quản lý nhãn mác ghi mã bao
  bì trên dòng mã hàng hóa **chỉ để tham khảo**; mã bao bì cho từng đơn làm trên Drive vật tư bao bì.
- Sheet *Bang chi tiet dinh muc* của sổ nhãn mác **không dùng nữa**; chỉ dùng BDM VTBB (SP-3.6, SP-5-b). Báo cáo tình trạng nhãn
  và cột tình trạng trên sổ nhãn mác cũng **không dùng nữa** (SP-2.3, SP-5-c).
- Định mức BTP: phần công ty mang qua thì ghi đủ; phần nơi gia công chuẩn bị chỉ ghi một dòng; phần nơi gia công chuẩn bị theo
  yêu cầu của công ty thì ghi ở cột ghi chú (SP-2.10).
- Lượng ruột trong định mức thành phẩm: theo đàm phán với nơi gia công; đã chốt định mức thì đóng thực tế theo định mức (SP-2.11).
- Bảng đối chiếu mã DEGO với mã nơi gia công: đúng như DX hiểu. Có cả hai chiều một mã ứng nhiều mã; **đơn vị tính hai bên có thể
  khác nhau** (SP-2.12, 2.13, 2.14).
- Cùng một mã hàng hóa làm ở **hai nơi gia công** được, và định mức khác nhau (SP-2.15).
- Danh sách trường của mã hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu, các bảng định mức: phòng trả lời *xem Drive* (mục 6).

### 3.3 Quy trình

- Thứ tự khai: nguyên liệu, rồi bán thành phẩm; bán thành phẩm và vật tư bao bì, rồi thành phẩm (SP-4.3).
- Khai báo mã có **hai hình thức**: mã đưa lên Misa, và mã chỉ dùng trong Sản xuất (bỏ bước tạo trên Misa) (SP-4.2). Xem M1.
- Lập định mức vật tư bao bì năm bước: khai mã vật tư (đối chiếu tránh trùng), thiết kế mockup gắn mã, xác định bên chuẩn bị, lập
  định mức (đối chiếu tránh trùng) rồi trình QLSX hoặc Trưởng nhóm Điều phối duyệt, gửi QLDL để lập định mức thành phẩm (SP-4.4).
- **Đổi bất kỳ điều gì trong định mức thì lập định mức mới; đổi bất kỳ điều gì trong tên hàng hóa thì khai mã hàng hóa mới.** Một
  mã hàng hóa có nhiều định mức thành phẩm; một định mức thành phẩm chỉ thuộc một mã hàng hóa (SP-4.6). Nhiều phiên bản định mức
  dùng song song; chọn định mức theo lô sản xuất (SP-7.5).
- Ít khi khai trùng mã. Khai mã và định mức làm ngay trong ngày khi đủ thông tin (SP-4.7, 4.8).
- Nơi gia công nhận định mức: đơn phối BTP thì Điều phối NL/BTP lập định mức BTP gửi QLDL gửi nơi gia công; đơn đóng gói thì
  Điều phối thành phẩm gửi định mức thành phẩm do QLDL lập (SP-7.9).

### 3.4 Giá

- Giá thành phẩm = giá ruột + giá vật tư bao bì + phí đóng gói + chi phí khác; **mọi đơn giá đã gồm VAT**; tính theo từng quy cách
  (SP-6.1, 6.6).
- Giá bán thành phẩm = nguyên liệu cấu thành + phí phối + phụ gia + vận chuyển (chưa chốt có đưa vào không) + chi phí khác (SP-6.2).
- Nguồn giá: nguyên liệu / ruột lấy giá nhập kho **theo lô**; vật tư bao bì lấy giá nhập kho theo mã đơn mua trên Misa; phí gia công
  theo bảng giá hợp đồng của từng nơi (phí phối theo tên pháp lý + dòng V + màu; phí đóng gói theo khoảng thể tích) (SP-6.3).
- Hao hụt, lưu kho, chiết khấu, phạt **không cộng vào giá vốn** (SP-6.4). Xem M3.
- Giá vốn tính ở ba lúc (khảo sát, có đơn, hàng về kho); **không có giá vốn chuẩn** cho mã hàng hóa vì giá lên xuống liên tục; phí
  gia công tính theo từng nơi (SP-6.7, SP-8-4).
- Điều chỉnh giá đã chốt (SP-6.8): nơi gia công báo giá mới khi đơn chưa đóng thì được sửa, không xóa dòng cũ, ghi lý do; đơn đã
  đóng thì tìm nguyên nhân, nơi gia công xác nhận thì Quản lý duyệt giá; tính sai định mức thì tính lại, chờ QLSX duyệt.

### 3.5 Nguyên tắc, quyền

- Ai khai mã: BTPM do Điều phối NL/BTP; BTPCT, phí phối, phí đóng gói do QLDL (SP-7.3). Quy tắc mã và mã định mức: ở sheet 2 và
  2.1 của tệp Quy trình Sản xuất (SP-7.1, 7.4).
- **Sửa mã đã tạo: chỉ QLSX sửa, người khai gửi yêu cầu. Chỉ sửa khi sai sót; có thay đổi thì tạo mới** (SP-7.8).
- Bảo mật (SP-7.7): bảng quy đổi dòng công thức giữa Kinh doanh và nơi gia công **nay không còn bảo mật**; tên thật phụ gia NA vẫn
  bảo mật; một số công thức ở Drive 3 không bảo mật. Kinh doanh xem như DX hiểu nhưng **chỉ những người quản lý thương hiệu chỉ
  định**; Kế toán xem toàn bộ; Thu mua chỉ xem dữ liệu liên quan mua.
- Báo cáo (SP-5): phòng đánh dấu danh sách mã hàng hóa, phiếu định mức in ký, tính lượng nguyên liệu và giá BTP, theo dõi công thức
  và test mẫu, dữ liệu bao bì cho Kinh doanh, sổ khảo sát công nghệ / cọc nhãn / mẫu tặng đều là **dùng thường xuyên, thiếu là
  không làm được**, phần lớn **đang làm tay**. Muốn thêm: báo cáo cọc nhãn, mã thiếu thông tin, định mức chờ duyệt; mỗi nhóm việc
  và mỗi Drive đều cần báo cáo thống kê.

## 4. Kho: điều đã chốt

### 4.1 Kho, tồn, giao dịch

| Điều | Đã chốt | Câu |
|---|---|---|
| Kho tổng | Không có. | KHO-1.1 |
| KHO SX_VTBB | Là kho quản lý vật tư bao bì, tách khỏi kho NL / BTP. | KHO-1.1 |
| Kho trùng | Gộp Agri Future và kho NCC AGRIFUTURE. | KHO-1.1 |
| Thương hiệu trên sổ | Cùng mã cùng kho có thể nhiều thương hiệu, mỗi thương hiệu một dòng tồn. | KHO-1.2 |
| Loại tồn | Tồn tạm (đã phát sinh nhưng chưa nhập xuất thực tế), tồn thực tế, tồn lỗi, tồn có thể sản xuất. | KHO-1.3 |
| Hàng lỗi | Là **một loại tồn trong cùng kho**, không phải kho riêng. Xem M4. | KHO-1.4 |
| Tồn Sản xuất và tồn Kinh doanh | **Gộp một sổ tồn chung**. | KHO-1.5 |
| Tồn nội bộ và tồn thuế | Phần mềm **theo dõi cả hai**. Tồn nội bộ là số thực tế; tồn thuế là số trên chứng từ kế toán. | KHO-1.6, KH-3.6 |
| Loại nhập | 10 loại: mua (đã kiểm duyệt), sau phối, chuyển kho, cho tặng, đổ thu / dư sau sản xuất, khác, tạm (mua về chưa kiểm duyệt), lỗi / hư hỏng, đầu kỳ, đầu kỳ lỗi. Khớp sheet Admin. | KHO-1.7 |
| Loại xuất | Theo đơn: xuất tạm, xuất sản xuất, xuất hoàn thành hoặc hủy. Ngoài sản xuất: chuyển kho, cho tặng, mẫu thử, xuất tạm, xử lý lỗi, hao hụt / đổ bỏ, nguyên liệu đi phối, xuất bán (giữa thương hiệu, hoặc cho nơi gia công khi họ làm lỗi, mất hàng), khác. Xem M5. | KHO-1.8 |
| Giao dịch thành phẩm | Nhập thành phẩm, nhập mẫu, nhập dư, chuyển kho, trả hàng, xuất xử lý, nhập sau xử lý. | KHO-1.9 |

### 4.2 Dữ liệu

- Tồn theo dõi theo: kho, công ty sở hữu hóa đơn, thương hiệu, mã, số lượng, đơn vị tính, tình trạng (thường / lỗi), giá trị, phân
  loại tồn, hình ảnh. NL / BTP thêm: số lô, ngày sản xuất, hạn dùng, số CAS, kết quả Lab, trạng thái dùng được (KHO-2.1).
- Danh mục kho: tên, viết tắt, mã, người nhận và số điện thoại, địa chỉ, định nghĩa (KHO-2.2).
- Dòng nhập vật tư bao bì: 16 cột (nhà cung cấp, ngày, phân loại, kho, thương hiệu, mã đơn / phiếu, mã và tên vật tư, số lượng, mã
  đơn mua Misa, ảnh phiếu, số và tên trên hóa đơn, đơn giá, đơn vị, thành tiền, ghi chú). Chưa rõ cột nào bắt buộc (KHO-2.3).
- Xuất vật tư theo đơn, phiếu chuyển kho, sổ NL / BTP và thành phẩm: đúng như DX hiểu, có bổ sung (KHO-2.4 đến 2.6).
- Vật tư bao bì **không theo lô** (KHO-2.9).
- Mức tồn tối thiểu: **Kinh doanh đưa ra**, chưa có số, sẽ thống nhất với Kinh doanh; dùng để cảnh báo (KHO-2.7).
- Chính sách kho của nơi gia công: tên, mã kho thường và kho lỗi, địa điểm, quy định nhập xuất, quy định hàng lỗi / trả về, trách
  nhiệm đối chiếu, chi phí lưu kho và hao hụt, điều kiện và thời hạn lưu kho (KHO-2.8).

### 4.3 Quy trình và nguyên tắc

- **Khi lệch số: Misa là gốc**; Misa sai thì sửa Misa trước rồi tới Drive. Biên bản làm việc với nơi gia công là căn cứ điều chỉnh
  (KHO-3.4).
- Mẫu *TỒN KHO MẪU 9.10* là mẫu sau đối chiếu, không thay sổ tồn (KHO-3.5).
- Các quy trình nhập, xuất, chuyển, bán giữa thương hiệu, hao hụt, hàng lỗi: đúng như DX hiểu (KHO-4.1 đến 4.8, 4.10).
- Đối chiếu với nơi gia công: mỗi nơi gửi mẫu riêng, mã riêng; **chưa theo dõi được việc xử lý sau đối chiếu**; DEGO cử người đếm
  tại kho nơi gia công theo kỳ; 1 lần mỗi tháng (KHO-4.6, KH-4-8).
- Vật tư dư sau đơn **để lại nơi gia công** (KHO-4.9).
- **Không cho tồn âm**: thiếu số lượng thì chặn giao dịch và báo lỗi (KHO-7.1, 7.2).
- Vật tư trừ theo **số thành phẩm thực nhận** (KHO-7.3).
- Phiếu nhập, xuất, chuyển: Điều phối lập, QLSX duyệt. Kinh doanh yêu cầu mua / chuyển thì lập phiếu gửi Điều phối, Điều phối lập
  phiếu trình QLSX (KHO-7.4). Phiếu phối trộn, điều chuyển: Trưởng nhóm Điều phối duyệt nếu có người giữ vị trí, không thì QLSX
  (KHO-8-6).
- Hao hụt: mỗi vật tư một tỷ lệ riêng theo hợp đồng / phụ lục với nơi gia công; theo dõi cả theo số lượng (hao hụt / nhập, để theo
  dõi tồn) và theo giá trị (hao hụt / giá trị xuất thực tế, để cấn trừ công nợ); khung thời gian theo năm, 6 tháng hoặc hết chu kỳ
  sản xuất của mã, tùy hợp đồng (KHO-7.5).
- **Khóa sổ kho** khi đã đối chiếu khớp; QLSX được mở lại, lưu lịch sử bản điều chỉnh (KHO-7.6).

### 4.4 Giá trị tồn

- Giá nhập **đã gồm VAT, chưa gồm vận chuyển** và phí khác (KHO-6.1).
- Tính giá mỗi lần nhập; **phải có hóa đơn (có giá) mới nhập kho** (KHO-6.2, 6.7). Xem M6.
- NL / BTP: tồn kho theo giá **trung bình cộng**, chi tiết tồn theo **giá từng lô** để tính giá thành sát. Vật tư bao bì: trung bình
  cộng là đủ, làm được theo lô thì tốt hơn (KHO-6.2). Xem M7.
- Giá tồn tách theo kho + thương hiệu + mã (KHO-6.3).
- Phiếu xuất và phiếu chuyển **không ghi giá** vì gửi nơi gia công; Kế toán tự lấy giá trên Misa (KHO-6.4).
- BTP sau phối: giá = nguyên liệu + phí phối + phụ gia + chi phí khác. Chênh lệch âm tính hao hụt theo hợp đồng; chênh lệch dương
  cộng vào số lượng và giá trị tồn (KHO-6.5).
- Thành phẩm ở nơi gia công do Điều phối thành phẩm quản tồn; về kho Dr Xanh thì Kho quản (KHO-6.6).
- Giá trị tồn **phải khớp Misa**; người phụ trách chịu trách nhiệm số. Tồn tạm và tồn lỗi có tính giá trị nhưng tách loại (KHO-6.8).
- Không ghi giảm giá trị hàng hết hạn, tồn lâu, hàng lỗi (KHO-6.9). Mẫu cho tặng không ghi giá (KHO-6.11).
- Phí lưu kho **không cộng vào giá trị tồn**; tính dựa trên giá trị tồn để trả nơi gia công khi họ yêu cầu (KHO-6.12).

### 4.5 Báo cáo kho

Phòng đánh dấu **cả 11 báo cáo** (a đến l) là *dùng thường xuyên, thiếu là không làm được*, nên chưa biết ưu tiên; câu KHO-5.1
phòng ghi *không hiểu*. Báo cáo NL / BTP (dòng i) đang dùng thật. Muốn thêm: báo cáo QLDL, giá vốn, Điều phối NL/BTP, Pháp lý, sự
cố (KHO-5.2).

## 5. Mâu thuẫn và chỗ chưa rõ (hỏi lại ở vòng 2)

| Mã | Mâu thuẫn | Bên A | Bên B | Hướng đề xuất của DX |
|---|---|---|---|---|
| M1 | Mã tạo ở đâu trước | KH-3.7 (câu trả lời vòng 1): mã của Sản xuất tạo trên phần mềm trước rồi mới tạo Misa | Tạm chốt 30/11 của DX: Misa tạo trước, phần mềm lấy về. Đây là chỗ câu trả lời mới khác tạm chốt cũ, không phải phòng tự mâu thuẫn: SP-4.2 chỉ nói có hai hình thức khai mã (mã Misa; mã chỉ dùng trong Sản xuất), KHO-3.4 nói Misa là gốc khi **số tồn** lệch, không nói về danh mục mã | Phần mềm là nơi khai và duyệt mã; mã cần cho kế toán thì tạo tiếp trên Misa; mã chỉ dùng trong Sản xuất thì không. Misa là gốc cho **số liệu kế toán** (giá trị, tồn thuế), không phải cho danh mục |
| M2 | Ai duyệt mã hàng hóa mới | SP-8-3, SP-7.8: QLSX duyệt, QLSX sửa | Tạm chốt cũ: Thiết kế khai, Pháp lý chung và Điều phối VTBB duyệt | Hỏi lại: các bước Pháp lý và Điều phối VTBB là bước **kiểm** trước khi QLSX duyệt, hay bỏ |
| M3 | Giá vốn một mức hay hai | SP-6.5: sẽ thống nhất một giá vốn chung | SP-1.13: GVKD = giá vốn + chi phí Kinh doanh tự chọn cộng thêm qua một biểu mẫu; khảo sát 10: giá vốn gửi Kinh doanh có tính chiết khấu, lưu kho; SP-6.4: các khoản này không vào giá vốn | Một giá vốn chung (không gồm hao hụt, lưu kho, chiết khấu, phạt); GVKD chỉ là **cách xem** của Kinh doanh, cộng thêm khoản tự chọn, không thay giá vốn |
| M4 | Hàng lỗi | KHO-1.4: tình trạng trong cùng kho | KHO-2.8: chính sách kho nơi gia công có mã kho thường và **kho hàng lỗi** | Một kho, hàng lỗi là tình trạng; mã kho lỗi của nơi gia công chỉ dùng khi đối chiếu với số của họ |
| M5 | Trạng thái xuất theo đơn | KHO-1.8: xuất tạm, xuất sản xuất, xuất hoàn thành hoặc hủy | Sheet Admin: chưa xuất, xuất tạm, xuất sản xuất, hủy | Năm trạng thái: chưa xuất, xuất tạm, xuất sản xuất, hoàn thành, hủy |
| M6 | Nhập tạm khi chưa có hóa đơn | KHO-1.7: có loại *nhập tạm (mua về chưa kiểm duyệt)* | KHO-6.2: phải có hóa đơn có giá mới nhập kho | Nhập tạm ghi số lượng, chưa có giá; có hóa đơn thì chuyển sang nhập mua và ghi giá |
| M7 | *Giá trung bình cộng* | KHO-6.2 | — | Hỏi bằng ví dụ: bình quân theo số lượng (gia quyền) hay cộng đơn giá chia số lần |
| M8 | Tồn có thể sản xuất | KHO-7.1: tồn thực tế đã trừ đơn dự trù, đơn đang sản xuất; tùy trường hợp tính cả tồn tạm | Bản nháp DX: tồn thực tế + tồn tạm | Tồn có thể sản xuất = tồn thực tế − lượng đã giữ cho đơn; tồn tạm hiện riêng để người điều phối tự quyết |
| M9 | Giá trên phiếu xuất bán nội bộ | KHO-6.10: câu trả lời chép từ KHO-6.4 (phiếu gửi nơi gia công) | — | Hỏi lại riêng: hóa đơn nội bộ giữa thương hiệu ghi giá nào |
| M10 | Câu SP-2.2 | Phòng hiểu là hỏi cấu trúc mã | DX hỏi các cột khai cho một mã | Đã giải thích qua Zalo 04/12; DX tự đọc Data HH trên Drive nếu phòng không trả lời lại |
| M11 | Thành phẩm có giá trị tồn trong sổ Sản xuất không | KHO-6.6 chỉ trả lời ai quản tồn | — | Hỏi lại ngắn |
| M12 | Vận chuyển trong giá BTP | SP-6.2: chưa chốt | KHO-6.1: giá nhập chưa gồm vận chuyển | Ai chốt, khi nào; tạm thời tách vận chuyển thành khoản riêng |

## 6. Việc team DX tự làm (không hỏi lại)

| Việc | Đọc ở đâu | Câu |
|---|---|---|
| Danh sách trường của mã hàng hóa, vật tư bao bì, bán thành phẩm, nguyên liệu | DRIVE ĐẦU VÀO SX › Data HH, Data VTBB, Data NLBTP; Quy trình Sản xuất › 18. TT SP | SP-2.2, 2.4, 2.6, 2.7 |
| Cấu trúc ba bảng định mức | Các sheet BDM BTP, BDM VTBB, BDM TP | SP-2.8, 2.9 |
| Quy tắc mã, mã định mức | Quy trình Sản xuất › 2. QT KHAI BÁO SX, 2.1 QT KHAI BÁO MÃ YÊU CẦU ĐẶT HÀNG | SP-7.1, 7.4 |
| Bản chép nào tự lấy, bản nào nhập tay | Mục lục của từng Drive | SP-3.5 |
| Đổi nơi gia công | Quy trình điều phối đơn hàng | SP-2.15 |
| Thuật ngữ | Quy trình Sản xuất › 16. THUẬT NGỮ, VIẾT TẮT | SP-1.13 |
| Tài liệu phòng gửi ngày 04/12 | Dòng ví dụ từng loại mã, dòng ví dụ phiếu nhập / xuất, mẫu in định mức, hai mẫu biên bản, hai tệp xuất nhập tồn, danh sách kho, bản quy trình mới nhất | KH-9-1 đến 9-7 |

## 7. Nhận xét về cách hỏi

- Câu xác nhận cách hiểu (*đúng / chưa đúng*) được trả lời nhanh và rõ. Giữ cách này.
- Bảy câu bị ghi *không hiểu*: SP-4.1, SP-4.5, SP-8-3, KHO-5.1, KHO-7.4, KH-8.1, và SP-7.8 lúc đầu. Điểm chung: câu dài, gộp nhiều ý,
  dùng từ của DX (*quy trình còn lại*, *phiếu kho*, *ba cột cuối*).
- Bảng báo cáo được đánh dấu giống nhau ở mọi dòng, nên không dùng để xếp ưu tiên được. Vòng 2 hỏi **chọn 3 báo cáo cần trước**.
- Vòng 2: mỗi câu một ý, có phương án a / b / c và một ô *cách khác*, không đòi số liệu thật.

## 8. Ảnh hưởng tới thiết kế

| Chỗ | Đổi gì | Tài liệu sửa |
|---|---|---|
| Danh mục mã | Thêm ô mã / tên thuế tương ứng; bỏ tên pháp lý khỏi tên nội bộ; mã có hậu tố là mã riêng có mã gốc | [`11`](../chuc-nang/11-san-pham.md) §3.1, §4.1 |
| Sửa mã | Chỉ QLSX sửa; người khai gửi yêu cầu sửa; sửa chỉ để chữa sai sót, đổi thì tạo mã / định mức mới | `11` §4.6 |
| Định mức | Nhiều phiên bản dùng song song, chọn theo lô; định mức theo từng nơi gia công | `11` §4.3 |
| Đối chiếu mã nơi gia công | Quan hệ nhiều - nhiều, có hệ số quy đổi đơn vị tính | `11` §4.4 |
| Đối tác | Một đơn vị có thể vừa là nhà cung cấp vừa là nơi gia công | `11` §10, danh mục NCC dùng chung với Thu mua |
| Sổ nhãn mác | Bỏ *Bang chi tiet dinh muc* và báo cáo tình trạng nhãn khỏi danh sách sheet được thay | `11` §12.3, §12.5 |
| Bảo mật | Bảng quy đổi dòng công thức không còn bảo mật; Kinh doanh xem theo người được thương hiệu chỉ định | `11` §2.2 |
| Tồn | Khóa tồn thêm công ty; một sổ chung (bỏ hai góc nhìn SX / KD); hàng lỗi là tình trạng; giữ cả tồn thuế | [`12`](../chuc-nang/12-kho.md) §2.2, §2.3, SX-KHO-26, 34, 35 |
| Chặn tồn âm, khóa sổ | Chặn hẳn, không chỉ cảnh báo; khóa sổ sau đối chiếu, QLSX mở lại | `12` SX-KHO-19, §3.9 |
| Giá trị tồn | Bình quân theo kho + thương hiệu + mã; NL / BTP thêm giá theo lô; phiếu xuất không in giá | `12` SX-KHO-33 |

Mục *Kết quả phỏng vấn vòng 1* trong `11` và `12` trỏ về đây; phần thân hai tài liệu sửa dần khi làm từng tính năng.
