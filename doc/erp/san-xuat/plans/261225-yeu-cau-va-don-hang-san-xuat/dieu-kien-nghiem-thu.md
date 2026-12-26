# Yêu cầu và Đơn hàng sản xuất: chia việc song song và điều kiện xong

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 25/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số khi bắt đầu lập trình |

Tài liệu này đi cùng [plan](plan.md), [bản mẫu màn hình](ban-mau-man-hinh.html) và [thiết kế dữ liệu](thiet-ke-du-lieu.md).

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Ba thứ khóa trước khi chia việc](#2-ba-thứ-khóa-trước-khi-chia-việc)
3. [Các gói việc và gói nào chạy cùng lúc](#3-các-gói-việc-và-gói-nào-chạy-cùng-lúc)
4. [Điều kiện xong](#4-điều-kiện-xong)
5. [Ai kiểm và nộp bằng chứng gì](#5-ai-kiểm-và-nộp-bằng-chứng-gì)
6. [Bảng theo dõi](#6-bảng-theo-dõi)

---

## 1. Mục đích

Nhiều agent làm cùng lúc thì dễ vướng hai chuyện: người này chờ người kia, và mỗi người hiểu *xong* một kiểu. Tài liệu này giải cả hai:

- Chỉ ra thứ gì phải chốt trước để không ai phải chờ ai.
- Ghi điều kiện xong thành các dòng **đo được**, có người kiểm và có bằng chứng. Không có chữ *cơ bản xong*.

Ví dụ một điều kiện đo được: *API danh sách đơn trả trang 20 dòng trong 300 mili giây khi bảng có 100.000 đơn*. Ví dụ một điều kiện không đo được, không dùng: *API chạy nhanh*.

## 2. Ba thứ khóa trước khi chia việc

Ba thứ dưới đây là hợp đồng chung. Đã khóa thì ai muốn đổi phải báo A1, A1 sửa tài liệu rồi báo mọi agent.

| Hợp đồng | Nội dung | Tình trạng |
|---|---|---|
| Màn hình | [ban-mau-man-hinh.html](ban-mau-man-hinh.html): mọi màn, mọi cột, mọi nút, kiểu từng ô | Chủ dự án duyệt 25/12/2026 |
| Dữ liệu | [thiet-ke-du-lieu.md](thiet-ke-du-lieu.md): bảng, cột, kiểu, khóa, index | Nháp, chờ chủ dự án xem; Agent 5 rà với mã rồi khóa |
| API | Danh sách đường gọi, dữ liệu vào ra của từng đường | Agent 5 viết ngay sau khi dữ liệu khóa; Agent 3 rà |

Vì sao khóa ba thứ này là đủ để làm song song: người làm màn hình chỉ cần hợp đồng API (dựng màn với dữ liệu giả đúng hình dạng rồi nối thật sau); người làm máy chủ chỉ cần hợp đồng dữ liệu và API; người kiểm chỉ cần bản mẫu và tài liệu này.

## 3. Các gói việc và gói nào chạy cùng lúc

| Gói | Việc | Ai làm | Cần có trước | Chạy cùng lúc với |
|---|---|---|---|---|
| G0 | Rà thiết kế dữ liệu với mã, viết hợp đồng API | Agent 5 viết, Agent 3 rà | Bản mẫu đã duyệt | G1, G7, G8 |
| G1 | Mở rộng Luồng phê duyệt: các nhánh của một chặng chạy cùng lúc, tên nhánh trên việc duyệt, luồng cũ giữ nguyên | Agent 3 | Không | G0, G7, G8 |
| G2 | Bảng, quyền, API Yêu cầu sản xuất | Agent 5 | G0 | G1, G5, G6 |
| G3 | Bảng, API Đơn hàng sản xuất: lên đơn, tách đơn, ngày mốc, trạng thái, công nợ | Agent 5 | G0, G2 | G5, G6 |
| G4 | Lần nhập kho của dòng đơn: lưu như gõ, xác nhận thì tạo hoặc cập nhật phiếu kho, cộng số về đơn và yêu cầu | Agent 5 | G3 | G5, G6 |
| G5 | Màn hình theo bản mẫu. Bước một dựng với dữ liệu giả theo hợp đồng API, bước hai nối API thật | Agent 2 | G0 | G1 tới G4, G6 |
| G6 | In đơn ra Excel theo mẫu, danh sách hàng cần nhận, tải bộ hồ sơ | Agent 3 | G0 | G2 tới G5 |
| G7 | Tài liệu chức năng, bài hướng dẫn sử dụng | Agent 6 | Bản mẫu đã duyệt | Mọi gói |
| G8 | Phiếu kiểm theo mục 4, dữ liệu thử lớn, rà mã, kiểm trên dev | Agent 4 | Bản mẫu đã duyệt | Mọi gói |

Thứ tự nối: G0 xong thì G2, G5, G6 chạy; G2 xong thì G3; G3 xong thì G4. G1 phải xong trước khi G3 nối duyệt. A1 gộp mã, dựng dev khi xong trọn một nghiệp vụ theo thứ tự: (a) G1 kèm kiểm lại các luồng cũ, (b) Yêu cầu sản xuất, (c) Đơn hàng tới bước gửi nơi gia công, (d) nhập kho và tiến độ, (e) phần lát 2.

Luật làm việc giữ như cũ: đây là việc lớn nên thiết kế rà với mã trước khi lập trình; mỗi agent một bản mã riêng, gộp bằng merge; chỉ A1 dựng dev.

## 4. Điều kiện xong

### 4.1 Màn hình giống bản mẫu

Cách kiểm: mở bản mẫu và màn thật cạnh nhau, đi từng màn trong bảng dưới. Với mỗi màn so năm thứ: thứ tự các thẻ, danh sách và thứ tự cột, tên nút và chỗ đặt nút, kiểu từng ô (ô khóa, ô chữ, ô số, ô ngày, ô chọn), hành vi khi bấm.

| Mã | Màn | Điểm phải khớp, ngoài năm thứ chung |
|---|---|---|
| M1 | Danh sách Yêu cầu sản xuất | Không có tiêu đề lớn, có dòng mô tả; hàng lọc đúng thứ tự; bấm dòng mở chi tiết; không cột thao tác |
| M2 | Chi tiết Yêu cầu | Bảy thẻ đúng thứ tự: Thông tin chung, Sản phẩm yêu cầu và tiến độ, Đơn hàng sản xuất liên kết, Nhập kho, Lịch sử phê duyệt, Trao đổi, Lịch sử thao tác. Đơn liên kết là thẻ riêng, không nằm trong dòng sản phẩm |
| M3 | Trang tạo và sửa Yêu cầu | Là một trang, không phải hộp thoại; nút Lưu, Gửi duyệt, Hủy ở đầu trang; thẻ danh sách có nút Thêm SP |
| M4 | Popup dòng yêu cầu | Đủ mọi ô của dòng dù bảng ngoài hiện ít cột |
| M5 | Danh sách Đơn hàng sản xuất | Hai thẻ Danh sách đơn, Chờ lên đơn; lọc trạng thái bằng ô chọn, không bày dãy thẻ trạng thái |
| M6 | Trang tạo Đơn hàng | Là một trang; điền sẵn các dòng đã tick |
| M7 | Chi tiết Đơn hàng | Chín thẻ đúng thứ tự; mọi thẻ mặc định mở; thẻ chưa có dữ liệu hiện khung đang tải tại chỗ; cột Hành động chỉ là nút cây viết, không chữ; bảng sản phẩm không có cột Bảy bộ phận |
| M8 | Popup dòng đơn | Bảng Nhập kho nhiều lần gõ thẳng vào ô; đang gõ không tạo phiếu; đóng popup có thay đổi thì hỏi một lần; không có nút xem phiếu; không chứa thông tin bộ phận duyệt |
| M9 | Khung ghi của bộ phận | Mở từ ô bộ phận ở thẻ Lịch sử phê duyệt; nút Duyệt mở khung này; đã duyệt thì khóa |
| M10 | Tiến độ sản xuất | Bảng phẳng như Tiến độ đơn mua hàng; cột mã đơn đứng yên khi cuộn ngang; không ô số tổng, không biểu đồ |
| M11 | Mẫu in theo nơi gia công, bản in đơn, bản in danh sách hàng cần nhận | Đủ cột theo plan mục 18.5 và 18.6 |
| M12 | Hộp thoại Tách đơn, Đổi trạng thái, Đóng đơn, Tạo yêu cầu thanh toán | Nội dung và nút như bản mẫu |

Không tính là lệch: dải vàng đổi vai, nhóm *Chỉ có ở bản mẫu*, dòng *Duyệt thay mọi bộ phận*, ba nút đổi trạng thái phiếu thanh toán. Đó là phần chỉ để thử.

**Đạt khi:** danh sách chỗ khác bản mẫu bằng không, hoặc mỗi chỗ khác có lý do ghi rõ và A1 chấp nhận. Màn dùng đúng thành phần sẵn có của ERP v2 (bảng dữ liệu, thẻ, hộp thoại, ô ngày), không tự vẽ lại.

### 4.2 Đủ tính năng

Mỗi thao tác có trên bản mẫu là một dòng. Mỗi dòng phải có: đường API, ít nhất một bài kiểm tự động, và một lần bấm thật trên dev.

| Mã | Thao tác | Lát |
|---|---|---|
| T01 | Kinh doanh tạo yêu cầu nháp, thêm và xóa dòng, ghi chi tiết dòng | 1 |
| T02 | Sửa yêu cầu khi còn nháp hoặc bị trả lại | 1 |
| T03 | Gửi duyệt; Trưởng phòng duyệt hoặc trả lại kèm lý do | 1 |
| T04 | Hủy yêu cầu khi chưa lên đơn, kèm lý do | 1 |
| T05 | Xem tiến độ từng dòng: tổng trên mọi đơn; đơn đã hủy chỉ tính số đã nhận về | 1 |
| T06 | Thẻ Đơn hàng sản xuất liên kết và thẻ Nhập kho trên yêu cầu | 1 |
| T07 | Kinh doanh không mở được màn đơn hàng và phiếu kho | 1 |
| T08 | Thẻ Chờ lên đơn: dòng đã duyệt còn số chưa lên đơn | 1 |
| T09 | Lên đơn từ nhiều dòng, chọn nơi gia công, chỉnh số từng dòng | 1 |
| T10 | Đặt vượt số còn chờ thì nhắc, không chặn | 1 |
| T11 | Lập đơn không từ yêu cầu | 1 |
| T12 | Gửi duyệt đơn: Pháp lý trước, sáu bộ phận còn lại nhận việc cùng lúc | 1 |
| T13 | Bộ phận ghi thông tin theo từng sản phẩm rồi Lưu và duyệt; đã duyệt thì khóa | 1 |
| T14 | Trả lại để sửa: gửi lại thì chỉ nhánh chưa duyệt phải duyệt. Từ chối: duyệt lại từ đầu | 1 |
| T15 | Bộ phận khai theo nhóm: ai trong nhóm ký cũng xong, ghi đúng tên người ký | 1 |
| T16 | Tách đơn: đơn gốc giữ phiên duyệt, đơn mới duyệt từ đầu, vẫn gắn cùng yêu cầu | 1 |
| T17 | Ô Ngày gửi đơn NCC chỉ mở khi đơn đủ duyệt | 1 |
| T18 | Sáu trạng thái máy tự đặt đúng bảng ở plan mục 5.1 | 1 |
| T19 | Đổi tay trạng thái kèm lý do; máy không đè; Trả về tự động | 1 |
| T20 | Hủy đơn chỉ Quản lý sản xuất chọn được | 1 |
| T21 | Cảnh báo Lưu ý quá 3 ngày, Trễ đơn quá 5 ngày; hai ngưỡng nằm ở cấu hình | 1 |
| T22 | Sửa số đặt khi đơn đang duyệt hoặc đã gửi nơi gia công: không duyệt lại, có nhật ký, báo các bộ phận đã duyệt | 1 |
| T23 | Popup dòng: thêm, sửa, bỏ lần nhập ngay trong bảng; mỗi cột đúng kiểu ô | 1 |
| T24 | Đóng popup có thay đổi thì hỏi một lần; Xác nhận thì tạo, cập nhật, hủy phiếu kho đúng số đã báo | 1 |
| T25 | Số trên dòng đơn tự cộng từ phiếu kho; tiến độ dồn về yêu cầu; hủy phiếu thì số lùi lại | 1 |
| T26 | Ghi Lab và hóa đơn trên từng lần nhập | 1 |
| T27 | Đóng đơn; nhận thiếu thì kèm lý do; Quản lý sản xuất mở lại được | 1 |
| T28 | Đính tệp theo mục; trao đổi; lịch sử thao tác | 1 |
| T29 | Lọc và xuất Excel ở hai màn danh sách | 1 |
| T30 | In đơn ra Excel theo mẫu mặc định | 1 |
| T31 | Mỗi thẻ của trang chi tiết tải riêng, có khung đang tải | 1 |
| T32 | Mẫu in riêng theo nơi gia công | 2 |
| T33 | Bản in Danh sách hàng hóa cần nhận | 2 |
| T34 | Tải bộ hồ sơ của đơn | 2 |
| T35 | Lập phiếu yêu cầu xuất kho từ đơn; thẻ Vật tư đã xuất | 2 |
| T36 | Công nợ nơi gia công: đơn giá, phải trả theo phiếu nhập, yêu cầu thanh toán, đã trả, còn nợ | 2 |
| T37 | Màn Tiến độ sản xuất: lọc, sắp xếp, phân trang, xuất Excel | 2 |
| T38 | Sửa đơn khi còn nháp, bị trả lại, bị từ chối; đổi nơi gia công hoặc công ty thì duyệt lại từ đầu | 1 |
| T39 | Bỏ phần còn lại của dòng ở thẻ Chờ lên đơn, kèm lý do; Quản lý sản xuất hoàn lại được | 1 |
| T40 | Hủy đơn đã có hàng về: số đã nhận vẫn tính vào tiến độ yêu cầu | 1 |

**Đạt khi:** mọi dòng của lát đang làm đều có đủ ba thứ (API, bài kiểm, lần bấm thật). Dòng nào chưa làm thì ghi rõ để sang đợt nào, không lặng lẽ bỏ.

**Nhiều người cùng lúc.** Mọi đường ghi (lưu lần nhập, lên đơn, tách đơn, duyệt, bỏ phần còn lại, đóng đơn) phải có bài kiểm nhiều luồng trên MySQL thật: nhiều lượt cùng lúc trên cùng một dòng và trên các đơn khác nhau, không lượt nào trả lỗi máy chủ, không sinh trùng chứng từ, số cộng sẵn bằng số tính lại từ gốc, tồn kho khớp. Thêm ngày 26/12 sau khi lượt thử ráp tìm ra lỗi lập trùng phiếu kho và số trên đơn thiếu so với sổ kho khi hai người lưu cùng lúc.

### 4.3 Đủ trường

Nguồn đối chiếu là plan mục 18 (danh sách trường lấy từ sheet của phòng) và cột *Trên ERP* của nó.

**Đạt khi:** với **mỗi trường** ở mục 18 chỉ ra được ba chỗ: cột trong cơ sở dữ liệu, tên trường trong API, ô trên màn hình. Agent 4 lập một bảng ba cột đó; ô nào trống là chưa đạt. Trường chỉ ghi nhận (ví dụ giá bán thấp nhất, loại yêu cầu) vẫn phải lưu và hiện lại đúng.

### 4.4 Hiệu năng API

Đo trên bộ dữ liệu thử lớn do Agent 4 sinh ở máy thử (không đụng prod): 50.000 yêu cầu, 100.000 đơn, 300.000 dòng đơn, 1.000.000 lần nhập kho. Mỗi đường gọi đo 20 lần, lấy lần chậm thứ hai (gần bằng mức 95 phần trăm).

| Đường gọi | Thời gian máy chủ | Số câu truy vấn |
|---|---|---|
| Danh sách yêu cầu, danh sách đơn (trang 20 dòng, có lọc) | không quá 300 ms | không quá 6, không tăng theo số dòng |
| Thẻ Chờ lên đơn | không quá 300 ms | không quá 6 |
| Gói chính của trang chi tiết (Thông tin chung và Sản phẩm) | không quá 200 ms | không quá 8 |
| Mỗi thẻ tải riêng (duyệt, nhập kho, vật tư, công nợ, tệp, lịch sử) | không quá 200 ms | không quá 4 |
| Thẻ Trao đổi (đường dùng chung của cả ERP) | không quá 200 ms | không quá 12, không tăng theo số bình luận và số người viết |
| Mở popup dòng | không quá 200 ms | không quá 5 (hai câu là gác quyền và phạm vi của khung chung) |
| Lưu popup dòng, tới 3 lần nhập (ghi sổ ngay) | không quá 800 ms | không tăng theo bình phương số dòng |
| Lưu popup dòng với 20 lần nhập (plan điều 53) | bước lưu không quá 500 ms; ghi sổ mỗi lần nhập không quá 250 ms, có hiện tiến độ | số câu mỗi lần nhập không tăng theo số lần nhập đã có của dòng |
| Tiến độ sản xuất (trang 20 dòng, có lọc và sắp xếp) | không quá 400 ms | không quá 6 |
| Xuất Excel 10.000 dòng | không quá 15 giây; nhiều hơn thì chạy nền | |

Luật chung: mọi danh sách phân trang ở máy chủ, mặc định 20 dòng một trang, các đường gọi mới tự đặt trần 200 dòng (khung chung của ERP cho tới 5.000 dòng, quá rộng cho bảng lớn); không tải cả bảng rồi lọc ở trình duyệt; không gọi truy vấn trong vòng lặp theo từng dòng; trang chi tiết không gọi lại API của thẻ đã có dữ liệu.

Các con số trên là A1 đề nghị; nếu quy định hiệu năng chung của ERP chặt hơn thì theo quy định chung.

**Đạt khi:** có bảng số đo thật cho từng dòng, kèm số câu truy vấn, đều trong ngưỡng.

### 4.5 Lọc, sắp xếp, báo cáo, xuất Excel

| Màn | Ô lọc phải có | Sắp xếp |
|---|---|---|
| Danh sách yêu cầu | Tìm theo số yêu cầu, mã hàng, công ty; trạng thái; công ty; thương hiệu; người lập; khoảng ngày lập; nút Đang vướng | Số yêu cầu, ngày lập, trạng thái |
| Danh sách đơn | Tìm theo số đơn, mã hàng, nơi gia công; trạng thái; nơi gia công; cảnh báo; người phụ trách; khoảng ngày đơn; nút Đang duyệt, Đặt tay | Số đơn, ngày đơn, ngày gửi, dự kiến có hàng |
| Chờ lên đơn | Công ty, nơi gia công mong muốn, mã hàng | Ngày yêu cầu sẵn kho |
| Tiến độ sản xuất | Tìm; công ty; nơi gia công; tiến độ; tình trạng nhận; theo ngày đơn hoặc ngày phiếu kèm khoảng ngày | Mọi cột |

**Đạt khi:**

- Mọi ô lọc chạy ở máy chủ và kết hợp được với nhau. Ví dụ lọc *Nơi gia công 1* cùng *Trễ đơn* cùng tháng 12 ra đúng các đơn thỏa cả ba.
- Số *Tổng n dòng* dưới bảng khớp số dòng đếm thẳng trong cơ sở dữ liệu với cùng điều kiện.
- Xuất Excel ra đúng tập dòng đang lọc, đủ cột đang hiện, không chỉ trang đang xem.
- Kinh doanh chỉ thấy yêu cầu trong phạm vi của mình ở cả danh sách, tiến độ và tệp xuất.

### 4.6 Index và dữ liệu lớn

Danh sách index nằm ở [thiết kế dữ liệu](thiet-ke-du-lieu.md), mỗi index ghi rõ phục vụ ô lọc hay phép nối nào.

**Đạt khi:**

- Mỗi ô lọc, mỗi cột sắp xếp ở mục 4.5 và mỗi phép nối bảng đều chỉ ra được index phục vụ.
- Với bộ dữ liệu thử lớn, kế hoạch chạy của từng câu truy vấn danh sách không quét cả bảng. Agent 5 nộp kết quả lệnh xem kế hoạch chạy cho từng đường gọi ở mục 4.4.
- Không thừa: index nào không gắn được với một ô lọc, một phép nối hay một ràng buộc duy nhất thì bỏ.
- Migration chạy lên và lùi lại được trên bản sao dữ liệu dev; ghi thời gian chạy.
- Các số tổng hiện ở danh sách (đã sản xuất, đã nhận về) đọc từ cột đã cộng sẵn, không cộng lại từ bảng lần nhập mỗi lần mở danh sách. Có lệnh tính lại toàn bộ để đối chiếu, chạy ra kết quả trùng.

### 4.7 Quyền

**Đạt khi** bảng *Ai thấy gì* ở plan mục 11 đúng với từng vai, kiểm cả ở API chứ không chỉ ẩn nút:

- Kinh doanh gọi thẳng API đơn hàng hoặc phiếu kho bị từ chối.
- Bộ phận nào chỉ sửa được phần của bộ phận đó.
- Đơn giá gia công và công nợ chỉ ai có quyền mới nhận được trong dữ liệu trả về.
- Dữ liệu khác công ty không lọt qua.

### 4.8 Kiểm thử tự động

**Đạt khi:**

- Bảng luật trạng thái: mỗi trạng thái tự động một bài kiểm, thêm bài cho đổi tay và trả về tự động.
- Chuỗi phiếu kho tới đơn tới yêu cầu: tạo, sửa, hủy lần nhập đều có bài kiểm số cộng đúng.
- Duyệt nhiều nhánh cùng lúc: đủ nhánh mới xong chặng; trả lại; từ chối; duyệt theo nhóm.
- Tách đơn: dòng mang theo thông tin, phiên duyệt đơn gốc còn nguyên.
- Màn hình: mỗi màn ở mục 4.1 có bài kiểm dựng được và các thao tác chính.
- Cả bộ kiểm của máy chủ và của giao diện đều xanh. Bài đỏ thì sửa ngay, không để lại.

### 4.9 Không làm hỏng cái đang chạy

**Đạt khi:**

- Mọi luồng duyệt đang có, đủ tám loại chứng từ (văn bản, nghỉ phép, nghỉ bù, thanh toán phép, đặt phòng họp, duyệt dấu, phiếu kho, đặt xe), chạy y như trước khi mở rộng: bài kiểm cũ không sửa mà vẫn xanh, và Agent 4 bấm thật từng loại một lần trên dev.
- Phiếu kho lập từ đơn sản xuất không làm đổi cách nhận hàng theo đơn mua hàng.
- Phân hệ Sản xuất đang có (sản phẩm, định mức, nơi gia công) không đổi hành vi.

### 4.10 Tài liệu và hướng dẫn

**Đạt khi:** tài liệu chức năng viết theo ba vai, có ví dụ số; bài hướng dẫn sử dụng có ảnh chụp màn thật; ba nơi (màn hình, hướng dẫn, tài liệu) nói cùng một tên nút và tên ô; mục *Có gì mới* ghi bằng lời người dùng.

## 5. Ai kiểm và nộp bằng chứng gì

| Nhóm điều kiện | Người làm tự kiểm | Người kiểm độc lập | Bằng chứng |
|---|---|---|---|
| 4.1 Màn hình | Agent 2 | Agent 4, Agent 6 rà chéo | Bảng 12 màn, mỗi màn ghi Khớp hoặc danh sách chỗ khác; ảnh chụp cạnh nhau |
| 4.2 Tính năng | Agent 5, Agent 2 | Agent 4 | Bảng 40 thao tác có tên bài kiểm và kết quả bấm thật |
| 4.3 Trường | Agent 5 | Agent 4 | Bảng trường: cột dữ liệu, trường API, ô màn hình |
| 4.4 Hiệu năng | Agent 5 | Agent 4 | Bảng số đo, số câu truy vấn |
| 4.5 Lọc, xuất | Agent 5, Agent 2 | Agent 4 | Từng ô lọc một dòng kết quả; tệp Excel mẫu |
| 4.6 Index | Agent 5 | Agent 3 | Kế hoạch chạy của từng câu; thời gian migration |
| 4.7 Quyền | Agent 5 | Agent 4 | Kết quả gọi API bằng từng vai |
| 4.8 Kiểm thử | Mọi agent | Agent 4 | Kết quả chạy cả bộ |
| 4.9 Cái cũ | Agent 3 | Agent 4 | Kết quả bài kiểm cũ, ghi chép bấm thật |
| 4.10 Tài liệu | Agent 6 | Agent 4 | Bảng đối chiếu ba nơi |

Người kiểm không sửa hộ. Thấy lệch thì ghi vào phiếu kiểm, người làm sửa, người kiểm kiểm lại đúng dòng đó.

## 6. Bảng theo dõi

A1 cập nhật bảng này mỗi khi một gói đổi tình trạng.

| Gói | Thiết kế đã rà | Mã đã đẩy | Điều kiện mục 4 đã đạt | Đã lên dev |
|---|---|---|---|---|
| G0 Hợp đồng dữ liệu và API | chưa | không có mã | | |
| G1 Luồng phê duyệt | chưa | chưa | chưa | chưa |
| G2 Yêu cầu sản xuất | chưa | chưa | chưa | chưa |
| G3 Đơn hàng sản xuất | chưa | chưa | chưa | chưa |
| G4 Nhập kho của dòng đơn | chưa | chưa | chưa | chưa |
| G5 Màn hình | chưa | chưa | chưa | chưa |
| G6 Mẫu in, hồ sơ | chưa | chưa | chưa | chưa |
| G7 Tài liệu | không cần | chưa | chưa | chưa |
| G8 Phiếu kiểm, dữ liệu thử | không cần | chưa | chưa | chưa |
