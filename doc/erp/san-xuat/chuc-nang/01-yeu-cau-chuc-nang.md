# YÊU CẦU CHỨC NĂNG — SẢN XUẤT GIA CÔNG (danh sách tính năng)

| | |
|---|---|
| Bản | 0.8 |
| Ngày | 26/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp, chờ phòng Sản xuất chốt câu hỏi |
| CR liên quan | — |

## Cập nhật 26/12/2026 (bản 0.8)

Phần Đơn hàng gia công (mục 4) đổi hướng: tách thành **hai chứng từ** [Yêu cầu sản xuất](21-yeu-cau-san-xuat.md) và
[Đơn hàng sản xuất](14-don-hang-gia-cong.md), một đơn nhiều sản phẩm, một yêu cầu ra nhiều đơn. Bảng 37 dòng ở mục 4 giữ để tra;
chỗ nào khác hai tài liệu trên thì **theo hai tài liệu trên**.

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.7, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KH-2.2 | Danh sách quy trình | 13 quy trình là bản phòng chọn để xây phần mềm. Còn thiếu: nhập ruột thu hồi và vật tư dư; khảo sát nguyên liệu, ruột; xử lý hao hụt phía thuế; test mẫu với Lab; phân quyền ký hồ sơ; kiểm đếm và khóa sổ kho tháng | Thêm sáu dòng chức năng ở trạng thái *chưa* |
| KH-1.2 | Các bên tham gia | Thêm chức năng nạp tệp của nơi gia công và xuất tệp / phiếu gửi nơi gia công | Tệp 14 |
| KH-3.2, KH-3.3 | Ưu tiên | Chín ưu tiên của phòng (dữ liệu gốc; kho nhập một lần dùng chung; giá vốn tức thời; pháp lý tự kiểm; lịch sử trễ của đơn; sự cố; hợp đồng nơi gia công; luồng ký; nối Thu mua, Thiết kế, Kế toán, Kinh doanh) | Dùng để xếp lộ trình |
| KH-8.3, KH-8.4 | Cách làm việc với phòng | Đổi yêu cầu sau khi đã xác nhận: ghi sổ thay đổi; sửa nhỏ đầu mối duyệt, đổi quy trình / cách tính / phân quyền thì Trưởng phòng duyệt. Từ 3 vấn đề trở lên thì họp, sau họp gửi biên bản | Không phải chức năng phần mềm; ghi để làm theo |

**Đọc trước.** Đây là tệp đọc đầu tiên của phân hệ: mỗi dòng là một tính năng, có mã để tra sang tệp chi tiết. Danh sách
rút từ bộ Google Sheets *quy trình làm việc* phòng Sản xuất gửi ngày 26/11/2026 (dữ liệu trong đó là **mô phỏng**, chỉ dùng
để hiểu quy trình và biểu mẫu). Chưa có dòng mã nào của phân hệ; cột *ERP đã có* so với phần Thu mua, Kho, Sản phẩm và cụm
Giá nguyên vật liệu sản xuất đang chạy. Bản 0.1 (danh sách CN-SX theo nghiên cứu chuẩn Thông tư 99) được thay bằng bản này;
nghiên cứu đó nằm ở [`nghien-cuu/20`](../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md).

**Nguồn dữ liệu thật để nạp ban đầu:** sổ *Quản lý nhãn mác IDA GROUP* của Thiết kế (11.150 mã hàng hóa, quy tắc đặt mã,
định mức bao bì thật của 4.189 mã) — xem [`nghien-cuu/21`](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md).

## 1. Cách tổ chức

Phần lớn là **gia công tại nhà cung cấp gia công (NCC GC)**; DEGO có thêm nhà máy riêng (Dego Cần Thơ, Dego Đồng Tháp)
nhận đơn như một nơi gia công. Tài liệu chia theo **chức năng**, không
theo tệp Excel:

| Thứ tự làm | Phần | Tệp chi tiết | Mã tính năng | Trạng thái tài liệu |
|---|---|---|---|---|
| 1 | **Sản phẩm**: mã hàng, quy tắc, công thức BTP, định mức / BOM, tiêu chí đánh giá | [`11-san-pham.md`](11-san-pham.md) | SX-SP-01 … SX-SP-54 | Đã viết |
| 2 | **Kho**: nhập, xuất, chuyển, kho tại NCC GC, tồn, đối chiếu NCC, trả nhà cung cấp, điều chỉnh, hàng nhập khẩu đi đường, kiểm kê năm, báo cáo | [`12-kho.md`](12-kho.md) | SX-KHO-01 … SX-KHO-55 | Đã viết |
| 2a | **Giá**: bảng giá nơi gia công, biểu phí phối và đóng gói, nguồn giá, giá vốn hàng nhập khẩu, giá trị tồn VTBB và phí lưu kho, khảo sát và duyệt giá, giá BTP và TP, bảng giá Kinh doanh, phiếu duyệt giá TP và NL / BTP, chi phí sự cố, báo Kế toán | [`13-gia-von.md`](13-gia-von.md) | SX-GV-01 … SX-GV-38 | Đã viết (nháp 0.2, 07/12/2026) |
| 3 | **Yêu cầu sản xuất và Đơn hàng sản xuất**: Kinh doanh lập yêu cầu và xem tiến độ; phòng Sản xuất lên đơn, bảy bộ phận duyệt, gửi nơi gia công, nhập kho nhiều lần, đóng và hủy đơn | [`21-yeu-cau-san-xuat.md`](21-yeu-cau-san-xuat.md), [`14-don-hang-gia-cong.md`](14-don-hang-gia-cong.md) | T01 … T37; mã cũ SX-DH-01 … SX-DH-37 | Nháp, viết lại 26/12/2026 |
| 4 | **Sự cố sản xuất**: tiếp nhận, phân nhóm lỗi, yêu cầu bộ phận, phương án, hàng lỗi theo sự cố, yêu cầu xử lý lại, chi phí và bên chịu, đóng sự cố, báo cáo và bảng điểm nơi gia công | [`15-su-co.md`](15-su-co.md) | SX-SC-01 … SX-SC-36 | Đã viết (nháp 0.1, 08/12/2026) |
| 5 | Các phần còn lại: NCC gia công, mua và khảo sát giá, công nợ, pháp lý, báo cáo | chưa viết | SX-NCC, SX-MH, SX-CN, SX-PL, SX-BC | Nguồn: tài liệu nghiên cứu số 15 (tổng hợp 13 quy trình) tới số 19 |

Lý do thứ tự: Kho cần mã hàng để ghi tồn; đơn gia công cần định mức (BOM) để biết xuất bao nhiêu và cần tồn kho để duyệt;
giá vốn cần BOM và giá mua; sự cố cần đơn hàng và kho lỗi.

**Cột Phase** trong bốn bảng dưới theo [lộ trình](../plans/261126-lo-trinh-san-xuat-gia-cong/plan.md), thứ tự đã được chủ
dự án duyệt ngày 26/11/2026:

| Phase | Nghĩa |
|---|---|
| 1 | Sản phẩm lõi: mã hàng, quy tắc mã, đồng bộ mã DEGO - NCC, định mức bao bì có số lượng — đủ để Kho chạy |
| 2 | Kho lõi (VTBB): danh mục kho, loại giao dịch, nhập, xuất ngoài sản xuất, chuyển kho, tồn, sổ giao dịch |
| 3 | Sản phẩm mở rộng: công thức BTP, BĐM BTP, BĐM thành phẩm, bên cung ứng, phiên bản, duyệt |
| 4 | Kho cho sản xuất: lô, xuất theo đơn và BĐM, giữ hàng, kho lỗi, tồn theo kỳ, đối chiếu NCC GC |
| 5 | Đơn hàng gia công: một đơn đi trọn từ lên đơn, bảy bộ phận duyệt, gửi nơi gia công, có hàng theo lần (kho tự trừ theo định mức) tới nhập kho thành phẩm; hủy đơn |
| 6 | Sự cố sản xuất: sự cố gắn được với đơn và kho lỗi, có phương án, chi phí theo bên chịu, ra báo cáo theo khung BC SỰ CỐ SX |
| sau | Mở rộng, làm sau phase chính của phần đó |

Việc xếp từng tính năng vào phase là **đề xuất**, còn chỉnh được.

## 2. Sản phẩm — 54 tính năng

ERP đã có trọn: 2 · có một phần: 18 · chưa có: 34. Chi tiết từng
tính năng (đầu vào, đầu ra, quy tắc, công thức, trường dữ liệu) ở [`11-san-pham.md`](11-san-pham.md) mục 7; cách dùng, sheet
thay được và báo cáo ở mục 12.

| Mã | Tính năng | Mô tả ngắn | ERP đã có | Ưu tiên | Phase |
|---|---|---|---|---|---|
| | **Nhóm A — Danh mục mã hàng** | | | | |
| SX-SP-01 | Danh mục mã hàng theo loại mã | Một danh mục cho NL, BTP, VTBB, TP, phí; mỗi mã có **loại mã** (NLNK, NLT, NA, BTPR, BTPM, BTPNK, BTPCT, VTBB, HH, PPT, PĐG, CPNK) để lọc và áp quy tắc. | Một phần | Cao | 1 |
| SX-SP-02 | Thuộc tính nguyên liệu | Hàm lượng, ĐVT hàm lượng, dạng NL, màu chuẩn, hoạt chất, số CAS, xuất xứ, phân loại. | Chưa | Cao | 1 |
| SX-SP-03 | Thuộc tính BTP | Tên pháp lý, thành phần, dòng V, màu, dạng ruột, độ trong, tỷ trọng, mã công thức Lab, nhóm (thuốc / phân). | Chưa | Cao | 1 |
| SX-SP-04 | Thuộc tính VTBB theo phân loại | Ba khối: chai / nắp / xô / can (chất liệu, hình dạng, cao x đường kính, trọng lượng, cổ chai, màu, nhận diện riêng, kích thước nhãn phù hợp); túi / nhãn / bao (chất liệu, thương hiệu, kích thước nhãn gồm mép dán, NCC GC nhận vật tư, mã HH, tên pháp lý, thể tích); thùng / hộp (quy cách sản phẩm, thương hiệu, kích thước phủ bì, **kích thước lọt lòng**, trọng lượng, số lớp, cán màng, màu chính). | Chưa | Trung bình | 1 |
| SX-SP-05 | Hồ sơ thành phẩm (HH) | Mỗi mã HH: thương hiệu, khách hàng, công ty phân phối, công ty xuất hóa đơn đầu ra, công ty nhận hóa đơn đầu vào, NCC sản xuất, dòng sản phẩm, tên pháp lý, mô tả ruột, tên nhãn hiệu, quy cách SP, quy cách thùng, quy cách hộp / bao, ĐVT chính, đơn vị thể tích (g / ml), thể tích trên nhãn. | Một phần | Cao | 1 |
| SX-SP-06 | Danh mục dùng chung cho thuộc tính | ĐVT; màu (kèm mã 2 ký tự); hình dạng VTBB; dạng NL / BTP (viên, cốm, bột, gel, lỏng); dạng theo quy định (WP, WG, SL, EC, SC...) kèm tên đầy đủ; độ trong; phân loại sản phẩm; dòng V; danh mục hoạt chất + số CAS. | Một phần | Trung bình | 1 |
| SX-SP-07 | Mã chi phí gia công như mặt hàng phi kho | PPT, PĐG, CPNK là mã có tên, ĐVT, NCC, nhưng không nhập kho. | Chưa | Trung bình | sau |
| SX-SP-08 | Hình ảnh và mockup của mã | Ảnh vật tư, ảnh nhãn, mockup có gắn mã VTBB. | Một phần | Thấp | sau |
| SX-SP-09 | Ngưỡng tồn và MOQ theo mã + kho | Min tồn an toàn, MOQ, NCC phụ trách theo từng mã + kho; dùng cảnh báo cần đặt hàng. | Chưa | Thấp | sau |
| | **Nhóm B — Quy tắc** | | | | |
| SX-SP-10 | Sinh mã tự động theo quy tắc | Chọn loại mã, hệ thống gợi ý mã kế tiếp theo tiền tố (và theo 4 số cuối mã HH với nhãn, NDT, hộp, BTPCT). | Chưa | Cao | 1 |
| SX-SP-11 | Sinh tên nội bộ và tên hóa đơn theo mẫu | Ghép tên từ thuộc tính theo mẫu từng loại. | Một phần | Trung bình | sau |
| SX-SP-12 | Kiểm trùng khi khai báo | Cảnh báo khi thuộc tính trùng mã đã có (không chỉ trùng mã). | Một phần | Trung bình | 1 |
| SX-SP-13 | Phiếu khai báo mã mới và duyệt | Phiếu khai báo có trạng thái (nháp, chờ duyệt, đã duyệt, đã có trên Misa), người duyệt theo loại mã, ngày gửi kế toán. | Chưa | Trung bình | sau |
| SX-SP-14 | Đồng bộ mã DEGO - mã NCC GC | Bảng cặp mã theo từng NCC; tự đổi mã khi nhập số liệu NCC gửi. | Chưa | Cao | 1 |
| SX-SP-15 | Bảng dòng công thức KD - NCC | Quy đổi dòng V + màu Kinh doanh gọi sang dòng V + màu NCC gọi, theo từng NCC. | Chưa | Cao | 3 |
| SX-SP-16 | Quản lý nhãn mác | Tình trạng in nhãn, trạng thái NCC duyệt nhãn, ghi chú độc quyền, sáu mã bao bì gắn với HH. | Chưa | Trung bình | sau |
| SX-SP-17 | Bảo mật công thức và nguyên liệu mã hóa | Ai được xem công thức NCC, lượng NL trong BĐM BTP, tên thật của mã `NA`. | Một phần | Cao | 3 |
| SX-SP-18 | Trạng thái vòng đời mã | Năm hiện trạng kinh doanh của tên pháp lý, cảnh báo giấy còn dưới 180 ngày; dự kiến bỏ (vd BTPM năm 2027). | Một phần | Trung bình | sau |
| | **Nhóm C — Công thức BTP** | | | | |
| SX-SP-19 | Danh sách công thức / dòng công thức BTP | Mỗi dòng: tên pháp lý 1, tên pháp lý 2, dòng V áp dụng với KD, màu gốc, màu thực tế, có phụ gia, có pha màu, mô tả phụ gia / pha thêm, mã Lab, mã BTP, công thức áp dụng với NCC, ghi chú, ngày cập nhật. | Chưa | Cao | 3 |
| SX-SP-20 | Theo dõi công thức mới | Sổ yêu cầu công thức mới: NCC, tên pháp lý, thành phần, nhật ký tiến độ, kết quả, công thức chốt (ngày, mã công thức, mã BĐM). | Chưa | Trung bình | sau |
| SX-SP-21 | Theo dõi test mẫu | Phiếu test: mẫu, nguồn mẫu, từng hoạt chất, hàm lượng đăng ký, hàm lượng test, chênh lệch, sai số cho phép, kết quả; kết quả ngoại dạng. | Chưa | Cao | sau |
| SX-SP-22 | Bảng khung sai số hàm lượng | Danh mục khung sai số theo dải hàm lượng và dạng (lỏng / rắn); tự tra sai số cho phép. | Chưa | Trung bình | sau |
| SX-SP-23 | Khung sai số chiết rót và thể tích chốt đóng | Theo thể tích trên nhãn: khung sai số, thể tích chốt đóng; theo sản phẩm + NCC: tỷ lệ đóng tối ưu đã chốt, thông tin KD nắm. | Chưa | Trung bình | sau |
| SX-SP-24 | Màu độc quyền theo khách hàng | Ghi màu dành riêng cho từng khách / nhóm khách của một sản phẩm; cảnh báo khi đơn chọn sai. | Chưa | Thấp | sau |
| | **Nhóm D — Định mức / BOM** | | | | |
| SX-SP-25 | BĐM BTP (đầu phiếu + dòng) | Định mức nguyên liệu trên 1.000 kg / lít BTP, mỗi hoạt chất một dòng. | Chưa | Cao | 3 |
| SX-SP-26 | Tính lượng NL theo hàm lượng và tỷ trọng | Tự tính lượng NL, tỷ lệ hàm lượng yêu cầu / hàm lượng sản phẩm, kiểm khung sai số. | Chưa | Cao | 3 |
| SX-SP-27 | Tính lượng NL cần mua và giá BTP tạm | Từ BĐM BTP + lượng BTP cần phối + giá NL từng NCC + phí phối ra giá BTP; trạng thái *Giá tham khảo* / *Duyệt mua*. | Một phần | Trung bình | sau |
| SX-SP-28 | BĐM VTBB | Định mức bao bì trên 1 thành phẩm theo mã HH. | Một phần | Cao | 1 |
| SX-SP-29 | Mở rộng loại thành phần và nhiều mã cùng loại | Thêm xô, can, lon, túi / gói, bao, hộp, cốc đong, seal, tem, màng co, túi PE, tag, tấm lót; cho phép hai nhãn, hai tem trên một sản phẩm. | Một phần | Cao | 1 |
| SX-SP-30 | Định mức số lượng trên từng dòng | Mỗi dòng có số lượng trên 1 thành phẩm (1; 1 / quy cách thùng; thể tích trên nhãn) và ĐVT. | Một phần | Cao | 1 |
| SX-SP-31 | Bên cung ứng từng thành phần và cấu thành | Mỗi dòng ghi công ty, khách hàng hay NCC; đầu phiếu ghi cấu thành theo từng bên (thương hiệu / công ty nào mang gì). | Chưa | Cao | 3 |
| SX-SP-32 | BĐM thành phẩm gộp | Một BĐM cho 1 thành phẩm gồm dòng BTP ruột + các dòng VTBB + dòng phí gia công; trỏ về BĐM BTP và BĐM VTBB nguồn. | Chưa | Cao | 3 |
| SX-SP-33 | Dòng phí gia công trong BĐM | Dòng *Phí sang chai đóng gói* (mã PĐG theo dải thể tích, số lượng 1 / TP), phí phối trộn theo ml / kg. | Chưa | Trung bình | sau |
| SX-SP-34 | Phiên bản BĐM | Số phiên bản tự cấp, lý do thay đổi, đơn đầu tiên áp dụng, phiên bản hiện hành, không sửa đè bản đã duyệt; khóa phiên bản BĐM TP gồm BĐM VTBB, BTP ruột, BĐM BTP, mã PĐG, nơi gia công. | Chưa | Cao | 3 |
| SX-SP-35 | Duyệt BĐM | Trạng thái nháp / chờ duyệt / đã duyệt / ngưng; người duyệt, ngày duyệt; phiếu ký nhiều ô (bao bì, pháp lý, giá, kế toán trưởng). | Chưa | Cao | 3 |
| SX-SP-36 | BĐM thuế và cấu thành thuế | Bộ định mức thứ hai theo từng công ty nội bộ, kèm luồng hóa đơn; liên kết với bộ nội bộ. | Chưa | Trung bình | sau |
| SX-SP-37 | In phiếu BĐM ký duyệt | Mẫu in *Bảng định mức VTBB thành phẩm* (và BĐM BTP, BĐM TP): đầu phiếu, bảng vật tư, luồng hóa đơn, ô ký. | Một phần (duoc-CR-824 đợt 2b: phiếu định mức một tầng hoặc mọi tầng, không có giá, chưa có luồng hóa đơn và ô ký; xem [`19`](19-huong-dan-san-pham-man-hinh-p9.md)) | Trung bình | sau |
| SX-SP-38 | Nhập và xuất Excel định mức | Nhập hàng loạt từ mẫu Excel, xem trước, xóa theo lô nhập. | Có | Trung bình | 1 |
| SX-SP-39 | Tra ngược mã vật tư dùng ở sản phẩm nào | Chọn một mã VTBB / NL, xem các thành phẩm và BĐM đang dùng. | Có | Trung bình | 1 |
| SX-SP-40 | Chi phí định mức của 1 thành phẩm | Cộng giá × định mức của mọi dòng do công ty cung ứng; tách phần NCC lo. | Một phần | Trung bình | sau |
| SX-SP-41 | Cảnh báo dữ liệu định mức | HH chưa có BĐM duyệt; dòng thiếu mã; thiếu giá; thiếu quy cách thùng; lệch ĐVT; cùng một mã dùng cho hai loại (vd nhãn chính làm nhãn thùng); BĐM dùng mã đã ngưng. | Một phần | Trung bình | sau |
| SX-SP-42 | Bung BĐM cho lệnh sản xuất và xuất kho | Từ mã BĐM TP + số lượng thành phẩm (một công thức số lượng gửi) ra danh sách NVL, VTBB, phí theo bên cung ứng. | Chưa | Cao | 3 |
| | **Nhóm E — Tiêu chí đánh giá, khảo sát, sổ phụ** | | | | |
| SX-SP-43 | Tiêu chuẩn nguyên liệu | Theo mã NL: xuất xứ, ngoại quan, màu, độ tan, độ trong, độ ẩm, pH, hàm lượng, số CAS, thuộc phụ lục nghị định. | Chưa | Trung bình | sau |
| SX-SP-44 | Phiếu yêu cầu test Lab và kết quả | Yêu cầu test cho mẫu công thức, lô nhập, hàng tồn; kết quả ngoại dạng và hàm lượng; hạn trả kết quả. | Chưa | Cao | sau |
| SX-SP-45 | Sổ lưu mẫu đối chứng | Mẫu lưu tại Lab và tại NCC: sản phẩm, lô, ngày lưu, hạn lưu (NCC tối thiểu 2 năm), kỳ đối chiếu 6 tháng. | Chưa | Thấp | sau |
| SX-SP-46 | Tiêu chí KCS thành phẩm theo sản phẩm | Bộ tiêu chí kiểm khi nhận hàng: ngoại dạng, màu, trọng lượng, thể tích, phụ kiện đi kèm, số lô, NSX, HSD, chứng từ. | Một phần | Trung bình | sau |
| SX-SP-47 | Khảo sát VTBB / NL / BTP phù hợp công nghệ NCC | Sổ khảo sát theo mã VTBB + ruột + NCC: hiện trạng, số mẫu gửi, hạn 10-14 ngày, kết quả, đánh giá QLSX, phản hồi KD. | Chưa | Trung bình | sau |
| SX-SP-48 | Ma trận phù hợp VTBB - ruột - NCC | Kết quả khảo sát đạt trở thành dữ liệu tra: NCC nào đóng được vật tư nào với ruột nào. | Chưa | Thấp | sau |
| SX-SP-49 | Cọc nhãn | Sổ cọc theo NCC + mã HH + mã nhãn: số lượng, tiền cọc, hợp đồng, điều kiện hoàn, theo dõi, hoàn cọc. | Chưa | Trung bình | sau |
| SX-SP-50 | Mẫu cho tặng | Sổ mẫu được cho / tặng: đơn vị cho, thông số, việc cần làm (test, chụp, lưu, gửi), kết quả, đánh giá. | Chưa | Thấp | sau |
| SX-SP-51 | Chính sách theo sản phẩm tại NCC | % hao hụt cho phép theo NCC + nhóm vật tư; nhận dự trù BTP hay không; MOQ phối BTP; thể tích đóng tối ưu. | Chưa | Trung bình | sau |
| SX-SP-52 | Báo cáo dữ liệu VTBB cho Kinh doanh | Mã, tên, hình, giá, sản phẩm áp dụng, giá thấp nhất / cao nhất 5 lần mua gần nhất, công nghệ theo NCC. | Một phần | Thấp | sau |
| SX-SP-53 | Lịch sử thay đổi mã hàng và định mức | Ai sửa gì, khi nào, lý do. | Một phần | Thấp | sau |
| SX-SP-54 | Chuyển dữ liệu ban đầu từ Google Sheets | Nhập danh mục VTBB, hồ sơ HH, công thức, BĐM hiện có vào ERP một lần, có đối soát. | Một phần | Cao | 1 |

### Ảnh sản phẩm (duoc-CR-844)

Trên trang Thêm sản phẩm, chọn và sắp xếp ảnh trước khi bấm Tạo sản phẩm. Ảnh chỉ được gửi sau khi tạo thành công.

Bấm ảnh hoặc biểu tượng ở cột Ảnh để mở phần ảnh ở đầu thẻ Thông tin của mã đã lưu. Có thể tải nhiều ảnh, chọn ảnh đại diện và xác nhận gỡ từng ảnh. Kéo tay nắm ở góc trái ảnh để đổi thứ tự. Danh sách hiển thị ảnh đứng đầu. Nút đỏ ở góc phải cho phép gỡ ảnh.

## 3. Kho — 55 tính năng

ERP đã có trọn: 0 · có một phần: 11 · chưa có: 44. Chi tiết ở
[`12-kho.md`](12-kho.md) mục 5; cách dùng, sheet thay được và báo cáo ở mục 10.

| Mã | Tính năng | Mô tả ngắn | ERP đã có | Ưu tiên | Phase |
|---|---|---|---|---|---|
| SX-KHO-01 | Danh mục kho gia công | Kho có loại (DEGO, tại NCC GC, kho lỗi, thương mại), gắn NCC GC, kho lỗi đi cặp, loại hàng chứa, mã kho Misa | Một phần | Cao | 2 |
| SX-KHO-02 | Danh mục loại giao dịch kho | Mỗi loại có chiều, nhóm tồn, nhóm báo cáo, cờ hao hụt, phạm vi (dùng chung / chỉ NL-BTP) | Chưa | Cao | 2 |
| SX-KHO-03 | Tồn theo thương hiệu | Thêm chiều thương hiệu (và *Dùng chung*) vào khóa tồn | Chưa | Cao | 2 |
| SX-KHO-04 | Ánh xạ mã vật tư NCC GC | Bảng mã DEGO, mã NCC, tên NCC đặt, theo từng NCC GC | Chưa | Cao | 2 |
| SX-KHO-05 | Khai báo Min, MOQ theo mã + kho | Tồn an toàn, số đặt tối thiểu, NCC phụ trách, số đang đặt chưa về, ghi chú | Chưa | Trung bình | sau |
| SX-KHO-06 | Chính sách kho theo NCC GC | % hao hụt cho phép (theo NCC, theo loại hàng), phí lưu kho, đơn vị tính phí, số ngày miễn phí | Một phần | Trung bình | sau |
| SX-KHO-07 | Số dư đầu kỳ | Nhập tồn đầu (dùng được và lỗi) khi chuyển sổ, có đơn giá đầu kỳ | Một phần | Cao | 2 |
| SX-KHO-08 | Nhập kho từ mua hàng | Nhận hàng theo ĐMH vào kho NCC GC, theo thương hiệu, có ảnh phiếu, số hóa đơn | Một phần | Cao | 2 |
| SX-KHO-09 | Nhập NL / BTP theo lô | Số lô, NSX, HSD, số CAS, hàm lượng thực tế, kết quả Lab trên dòng nhập | Chưa | Cao | 4 |
| SX-KHO-10 | Nhập tạm chờ kiểm duyệt | Hàng về chưa có kết quả Lab ghi tồn tạm; đạt thì chuyển thực tế, không đạt chuyển lỗi | Chưa | Cao | 4 |
| SX-KHO-11 | Lệnh phối BTP | Xuất NL đi phối, nhập BTP sau phối, so định mức, chênh lệch, tiến độ | Chưa | Cao | 4 |
| SX-KHO-12 | Nhập khác: đổ thu, dư sau sản xuất, cho tặng | Các loại nhập không qua mua | Một phần | Thấp | sau |
| SX-KHO-13 | Nhập, chuyển, trả thành phẩm | Bảy trạng thái giao dịch TP; lô, NSX, HSD; KCS khi nhận | Chưa | Cao | 4 |
| SX-KHO-14 | Duyệt đủ vật tư cho đơn TP | ĐP VTBB, ĐP NL/BTP trả trạng thái, ngày đủ nội bộ, ngày đủ thuế, mã BĐM | Chưa | Cao | 4 |
| SX-KHO-15 | Xuất VTBB theo đơn TP và BĐM | Nhập mã đơn + mã BĐM, hệ thống bung dòng và tính số cần xuất | Chưa | Cao | 4 |
| SX-KHO-16 | Xuất BTP theo đơn TP | Quy đổi quy cách × số lượng × tỷ trọng ra kg / lít | Chưa | Cao | 4 |
| SX-KHO-17 | Xuất tạm và giữ hàng cho đơn | Đơn duyệt thì giữ; có TP thì chuyển thực tế từng lần; đơn xong thì hoàn thành | Chưa | Cao | 4 |
| SX-KHO-18 | Ghi nhận xuất theo lần NCC có thành phẩm | Tối đa 3 lần (nên không giới hạn): ngày, số TP, tự tính VTBB / BTP đã dùng | Chưa | Cao | 4 |
| SX-KHO-19 | Cảnh báo và chặn xuất âm kho | Báo khi số xuất vượt tồn; liệt kê dòng gây âm | Chưa | Cao | 2 |
| SX-KHO-20 | Hủy đơn và hoàn giữ hàng | Đơn hủy thì số giữ về 0, tồn có thể sản xuất tăng lại | Chưa | Trung bình | sau |
| SX-KHO-21 | Xuất ngoài sản xuất | Mẫu thử, cho tặng, xuất khác, xuất bán; có lý do, người nhận, ảnh phiếu | Chưa | Cao | 2 |
| SX-KHO-22 | Chuyển kho | Một phiếu sinh xuất ở kho đi và nhập ở kho đến; SL yêu cầu, SL thực; tài xế, xe; trạng thái vận chuyển | Chưa | Cao | 2 |
| SX-KHO-23 | Xuất bán nội bộ và yêu cầu xuất hóa đơn | Chuyển quyền sở hữu giữa thương hiệu / pháp nhân, có đơn giá, thành tiền | Chưa | Trung bình | sau |
| SX-KHO-24 | Đưa vào chi phí | Phiếu đề nghị đưa hàng vào chi phí: khoản mục, công ty chịu, giá trị | Chưa | Trung bình | sau |
| SX-KHO-25 | Hao hụt, đổ bỏ, xuất hủy | Ghi hao hụt, so định mức, rẽ nhánh trong / vượt hạn mức; biên bản tiêu hủy | Chưa | Cao | 4 |
| SX-KHO-26 | Kho lỗi và chuyển trạng thái hàng lỗi | Nhập lỗi, chuyển giữa kho lỗi và kho dùng, gắn mã sự cố, mã yêu cầu xử lý lại | Chưa | Cao | 4 |
| SX-KHO-27 | Mẫu cho tặng không quản tồn | Ghi nhận mẫu được cho tặng: mục đích, thông số, việc cần làm (test, chụp, lưu, gửi) | Chưa | Thấp | sau |
| SX-KHO-28 | Bộ phiếu in kho | Đề nghị nhập, xuất, chuyển, xuất bán nội bộ, đưa vào chi phí, nhập kho TP; số phiếu, chữ ký, tiền bằng chữ | Chưa | Trung bình | sau |
| SX-KHO-29 | Tồn tức thời ba nhóm | Theo kho × thương hiệu × mã: đầu kỳ, nhập, xuất, tồn thực tế, tồn tạm, tồn lỗi, tồn có thể sản xuất | Một phần | Cao | 2 |
| SX-KHO-30 | Tồn chi tiết theo lô | Từng lô: ngày nhập, NSX, HSD, tồn, đơn giá, trạng thái dùng được, đơn đang treo | Chưa | Cao | 4 |
| SX-KHO-31 | Sổ giao dịch kho | Mọi giao dịch theo thời gian, lọc kho, thương hiệu, mã, loại; truy về phiếu gốc | Một phần | Cao | 2 |
| SX-KHO-32 | Tồn theo kỳ | Chọn khoảng ngày; tồn đầu, nhập, xuất, tồn cuối; tồn lũy kế sau từng giao dịch | Chưa | Cao | 4 |
| SX-KHO-33 | Giá trị tồn và đơn giá bình quân | Đơn giá theo nhóm nhập; giá trị tồn; sổ tổng hợp có giá | Một phần | Cao | 2 |
| SX-KHO-34 | Hai góc nhìn tồn SX và KD | Trừ BTP theo quy cách thực đóng và theo quy cách KD | Chưa | Trung bình | sau |
| SX-KHO-35 | Tồn nội bộ và tồn thuế | Hai sổ tồn; kiểm đủ cả hai khi duyệt đơn | Chưa | Trung bình | sau |
| SX-KHO-36 | Cảnh báo tồn | Tồn âm; không giao dịch quá n ngày; dưới Min; dưới MOQ; sắp hết hạn | Một phần | Trung bình | sau |
| SX-KHO-37 | Tồn thành phẩm tại NCC GC | Tồn TP theo NCC × mã × NSX; số ngày tồn; HSD còn lại | Chưa | Trung bình | sau |
| SX-KHO-38 | Nạp số liệu tồn NCC GC gửi | Dán / nhập tệp theo mẫu từng NCC; tự đổi mã NCC sang mã DEGO | Chưa | Cao | 4 |
| SX-KHO-39 | Đối chiếu tự động với NCC GC | So giao dịch và tồn theo mã + kho; dung sai theo % hao hụt; kết luận | Chưa | Cao | 4 |
| SX-KHO-40 | Lịch sử đối chiếu và xử lý chênh lệch | Lưu từng kỳ; hướng điều chỉnh, nguyên nhân, trạng thái xử lý | Chưa | Cao | 4 |
| SX-KHO-41 | So sánh các lần NCC gửi | Lần gần nhất so lần trước; khác thì cảnh báo | Chưa | Thấp | sau |
| SX-KHO-42 | Biên bản xác nhận tồn và giải trình chênh lệch | In biên bản hai bên ký; đính bản ký | Chưa | Trung bình | sau |
| SX-KHO-43 | Phí lưu kho và hao hụt NCC tính | Ghi phía mình, ghi phía NCC, đối chiếu, hạn thanh toán | Chưa | Trung bình | sau |
| SX-KHO-44 | Chốt kỳ kho | Lưu ảnh tồn cuối tháng, chặn sửa giao dịch kỳ đã chốt | Chưa | Trung bình | sau |
| SX-KHO-45 | Báo cáo xuất nhập tồn theo kỳ | Tháng, quý, tùy chọn; theo loại hàng, thương hiệu, kho, NCC; so cùng kỳ | Chưa | Trung bình | sau |
| SX-KHO-46 | Tuổi tồn, tồn lâu, tồn chết | Số ngày tồn, nhóm tuổi, nhóm luân chuyển, top tồn lâu | Chưa | Trung bình | sau |
| SX-KHO-47 | Đề xuất đặt hàng theo Min, MOQ | Danh sách mã dưới Min kèm số đề xuất; tạo YCMH nháp | Chưa | Trung bình | sau |
| SX-KHO-48 | Báo cáo hao hụt và lỗi nhập | Tỷ lệ hao hụt so định mức theo loại, theo NCC GC; tỷ lệ lỗi nhập theo NCC bán | Chưa | Trung bình | sau |
| SX-KHO-49 | Dashboard kho và kiểm tra dữ liệu | Chỉ số chính, tồn theo loại / thương hiệu / kho, ô kiểm tra dữ liệu | Một phần | Thấp | sau |
| SX-KHO-50 | Báo cáo NL / BTP và sổ theo dõi vấn đề | Lô sắp hết hạn, tồn vượt tối đa, thiếu hóa đơn; sổ vấn đề và hành động | Chưa | Thấp | sau |
| SX-KHO-51 | Hàng nhập khẩu đi đường và kho cảng | Hai kho ảo *Đi đường*, *Kho cảng* theo lần nhận ĐMH nhập khẩu; giá dự kiến rồi thực tế; tuổi hàng nằm cảng | Chưa | Trung bình | sau |
| SX-KHO-52 | Hàng của khách và của nơi gia công tại kho nơi gia công | Cờ chủ sở hữu trên dòng giao dịch; tồn của khách chỉ số lượng, không vào giá trị | Chưa | Trung bình | sau |
| SX-KHO-53 | Xuất trả nhà cung cấp và nhập hàng đổi | Hai loại giao dịch đi cặp, trỏ về lần nhận gốc | Chưa | Cao | 2 |
| SX-KHO-54 | Phiếu điều chỉnh tồn | Điều chỉnh tăng / giảm có lý do và người duyệt, thay cho sửa thẳng ô số lượng | Một phần | Cao | 2 |
| SX-KHO-55 | Kiểm kê cuối năm theo pháp nhân | Kỳ kiểm kê, phiếu đếm, biên bản theo công ty nội bộ, sinh phiếu điều chỉnh | Chưa | Trung bình | sau |

## 4. Đơn hàng gia công — 37 tính năng

ERP đã có trọn: 0 · có một phần: 13 · chưa có: 24. Chi tiết ở
[bản lưu 0.4](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md) mục 6; mã nào nay nằm ở đâu xem [`14`](14-don-hang-gia-cong.md) mục 18. Phần Đơn hàng chỉ
trỏ sang Kho cho duyệt đủ vật tư, xuất theo đơn và BĐM, giữ hàng, trừ theo lần (SX-KHO-14 … 20).

| Mã | Tính năng | Mô tả ngắn | ERP đã có | Ưu tiên | Phase |
|---|---|---|---|---|---|
| SX-DH-01 | Đơn đặt hàng thành phẩm | Kinh doanh lên đơn một mã: số thùng, ngày cần hàng, nơi gia công mong muốn, loại đơn thường / gấp, vật tư khác, yêu cầu khác | Một phần | Cao | 5 |
| SX-DH-02 | Mã đơn tự cấp | Mã đơn TP, đơn xử lý lại, lệnh sản xuất theo quy tắc 07/12; không gõ tay | Một phần | Cao | 5 |
| SX-DH-03 | Tiếp nhận và kiểm đơn | ĐP TP xác nhận, trả Kinh doanh bổ sung có lý do; hạn 3 ngày cập nhật đầu | Một phần | Cao | 5 |
| SX-DH-04 | Số lượng gửi nơi gia công | Kinh doanh đặt + khuyến mãi bằng hàng + mẫu Lab + dư phòng; chai / gói và thùng + lẻ | Chưa | Cao | 5 |
| SX-DH-05 | Chặn mã không đủ điều kiện khi lên đơn | Mã chưa duyệt, nhãn chưa duyệt, chưa khảo sát đạt, tạm ngưng, hết hạn pháp lý | Chưa | Cao | 5 |
| SX-DH-06 | Nơi gia công đề xuất và thực tế | Gợi ý theo mã; cảnh báo sai nơi gia công, mã ngoài nhóm được phép làm | Chưa | Trung bình | sau |
| SX-DH-07 | Ngày cam kết cho Kinh doanh | Số ngày sản xuất theo nơi gia công và cấu thành; lịch nghỉ từng nơi | Chưa | Trung bình | sau |
| SX-DH-08 | Luồng duyệt bảy khối | Pháp lý, Sự cố, ĐP NL/BTP, ĐP VTBB, QLDL, Giá vốn song song, QLSX cuối; ngày đủ điều kiện tự ghi; sửa đơn thì duyệt lại | Một phần | Cao | 5 |
| SX-DH-09 | Khối Pháp lý | NSX in bao bì, đơn vị trên nhãn, công ty cấu thành, công ty nhận hóa đơn, dòng hóa đơn, rủi ro chấp nhận | Chưa | Cao | 5 |
| SX-DH-10 | Khối Sự cố | Sự cố liên quan, số mẫu; đưa vào điều kiện đủ | Chưa | Trung bình | 5 |
| SX-DH-11 | Khối duyệt đủ vật tư | Kết quả SX-KHO-14 ghi vào đơn: ngày đủ nội bộ, thuế, mã BĐM, cấu thành | Chưa | Cao | 5 |
| SX-DH-12 | Khối QLDL | BĐM TP nội bộ và thuế, mã số chính sách giá, Hóa đơn lấy từ NCC | Chưa | Cao | 5 |
| SX-DH-13 | Khối Giá vốn | Giá TP tạm, giá đơn đã duyệt (SX-GV-24, 25); biên âm thì chặn | Chưa | Cao | 5 |
| SX-DH-14 | QLSX duyệt cuối | Sau sáu khối; duyệt thêm khi lần đầu đặt với một nơi gia công | Một phần | Cao | 5 |
| SX-DH-15 | Nhật ký phê duyệt của đơn | Mỗi lần trình, duyệt, trả, hủy, chiết khấu, phạt gắn đơn | Một phần | Trung bình | 5 |
| SX-DH-16 | Phiếu gửi đơn nơi gia công | Sinh từ đơn đã duyệt, kèm mockup, cấu thành; chặn khi chưa đủ điều kiện gửi | Một phần | Cao | 5 |
| SX-DH-17 | Lệnh sản xuất thành phẩm | QLDL lập từ BĐM đúng phiên bản, bung vật tư, ràng buộc ngày phiếu xuất | Chưa | Cao | 5 |
| SX-DH-18 | Trạng thái đơn và cờ việc chờ | Chín trạng thái thay 19 trạng thái trên sổ; tự chuyển theo sự kiện | Chưa | Cao | 5 |
| SX-DH-19 | Cảnh báo hạn | 3 ngày cập nhật đầu, LƯU Ý / TRỄ ĐƠN sau 3 / 5 ngày, hỏi tiến độ sau 2 ngày làm việc | Một phần | Trung bình | 5 |
| SX-DH-20 | Phân loại trễ | Chưa gán nơi gia công, nội bộ thiếu VTBB, nội bộ chưa đủ điều kiện, nơi gia công trễ, đúng hẹn | Chưa | Trung bình | 5 |
| SX-DH-21 | Ngày hẹn và biến động kế hoạch | Ngày đủ nguyên vật liệu, ngày dự kiến có hàng có lịch sử đổi | Chưa | Trung bình | 5 |
| SX-DH-22 | Báo cáo tiến độ hằng ngày | Hàng sẵn kho, chờ hóa đơn, có lịch sản xuất, đơn trễ; trước 16h30 | Chưa | Trung bình | 5 |
| SX-DH-23 | Ghi có hàng theo lần | Không giới hạn số lần; sinh xuất thực tế (SX-KHO-18) và nhập TP tại nơi gia công | Một phần | Cao | 5 |
| SX-DH-24 | Xử lý thiếu, dư | Thiếu: làm tiếp hoặc hủy phần còn; dư: Kinh doanh nhận hoặc chuyển XLSC | Chưa | Trung bình | 5 |
| SX-DH-25 | Đề nghị nhập kho TP và hóa đơn | Lập từ lần có hàng; cờ chưa lấy hóa đơn | Chưa | Cao | 5 |
| SX-DH-26 | Lịch nhận hàng và danh sách nhận | Theo nơi gia công, tài xế, biển số; Kho ký nhận | Chưa | Trung bình | 5 |
| SX-DH-27 | Mẫu Lab của đơn | Đề nghị xuất mẫu, kết quả, hạn trả; không đạt thì mở sự cố | Chưa | Trung bình | 5 |
| SX-DH-28 | Hoàn thành đơn | Nhận đủ, Lab đạt, có hóa đơn; khóa sửa | Một phần | Cao | 5 |
| SX-DH-29 | Hủy đơn | Hai nhánh chưa gửi / đã gửi; QLSX duyệt; chi phí cho bộ phận yêu cầu; hoàn giữ hàng; không xóa | Một phần | Cao | 5 |
| SX-DH-30 | Hủy một phần, giảm số lượng | Giảm số gửi về số đã làm, hoàn giữ phần còn | Chưa | Trung bình | 5 |
| SX-DH-31 | Đơn xử lý lại | Từ yêu cầu của XLSC; đủ bảy khối; tỷ lệ thu hồi; gắn đơn thường | Chưa | Trung bình | sau |
| SX-DH-32 | Tạm ngưng đơn | Có lý do, người duyệt; cờ vật tư gắn đơn tạm ngưng | Một phần | Trung bình | 5 |
| SX-DH-33 | Theo dõi đơn lùi ngày sản xuất | Lịch sử từng lần lùi, lý do, người duyệt | Chưa | Thấp | sau |
| SX-DH-34 | Bảng theo dõi đơn | Các lớp số lượng, khối đang chờ, trạng thái, phân loại trễ; lọc, ô tổng | Một phần | Cao | 5 |
| SX-DH-35 | Báo cáo điều phối tháng và năm | Số đơn, sản lượng, % gấp, % dư / thiếu, % trễ; so năm trước | Chưa | Trung bình | sau |
| SX-DH-36 | Đơn chờ theo nơi gia công | Cấp cho đánh giá nơi gia công | Chưa | Thấp | sau |
| SX-DH-37 | Đơn của một mã và một thương hiệu | Lịch sử đơn theo mã, theo thương hiệu | Chưa | Thấp | sau |

## 5. Sự cố sản xuất — 36 tính năng

ERP đã có trọn: 0 · có một phần: 6 · chưa có: 30. Chi tiết ở
[`15-su-co.md`](15-su-co.md) mục 6; danh mục lỗi và trạng thái hàng lỗi ở mục 3, câu hỏi ở mục 10. Phần Sự cố chỉ trỏ
sang Kho cho sổ chuyển hàng lỗi và tồn lỗi (SX-KHO-25, 26) và sang Đơn hàng cho đơn xử lý lại (SX-DH-31).

| Mã | Tính năng | Mô tả ngắn | ERP đã có | Ưu tiên | Phase |
|---|---|---|---|---|---|
| SX-SC-01 | Phiếu sự cố | Nơi yêu cầu, nơi phát sinh, giai đoạn, mã hàng, số lỗi, NSX, lô, HSD, chi tiết, ảnh / video, ưu tiên; người chủ trì theo giai đoạn | Một phần | Cao | 6 |
| SX-SC-02 | Mã sự cố tự cấp, sự cố mẹ / con | Một quy tắc mã; sự cố con dưới sự cố mẹ | Chưa | Cao | 6 |
| SX-SC-03 | Khối khách hàng và kho Dr.Xanh | Số đã bán theo lô, tồn tại khách, hóa đơn có thể thu hồi; tồn Dr.Xanh | Chưa | Trung bình | 6 |
| SX-SC-04 | Truy đơn gốc và lô | Từ mã hàng, lô, NSX, ngày giao tìm đơn, lần có hàng, nơi gia công | Chưa | Cao | 6 |
| SX-SC-05 | Phân loại nhóm lỗi, loại lỗi | Một danh mục nhóm, loại, giai đoạn, bộ phận chịu mặc định, hướng cải tiến | Chưa | Cao | 6 |
| SX-SC-06 | Lịch sử lỗi và cảnh báo lặp lại | Hiện sự cố cũ cùng mã, cùng nơi gia công; đánh dấu lặp lại | Chưa | Trung bình | 6 |
| SX-SC-07 | Mức ảnh hưởng và gắn đơn đang chạy | Ba mức; Cao đưa đơn tạm ngưng; ghi vào khối Sự cố của đơn | Chưa | Cao | 6 |
| SX-SC-08 | Mở nháp sự cố từ Kho và KCS | Nhập lỗi, KCS không đạt, chênh lệch nhận TP tự sinh nháp | Chưa | Trung bình | 6 |
| SX-SC-09 | Yêu cầu bộ phận hỗ trợ | Nội dung, hạn hai giai đoạn, kết quả, tệp; đúng / trễ hạn | Một phần | Cao | 6 |
| SX-SC-10 | Giám định Lab | Mẫu, kết quả, xác định nguồn lỗi | Chưa | Trung bình | 6 |
| SX-SC-11 | Kiểm hóa đơn và dòng pháp lý | Hóa đơn dính sự cố, việc hủy / điều chỉnh / xuất bổ sung | Chưa | Trung bình | 6 |
| SX-SC-12 | Phương án xử lý và duyệt | Phương án cho từng phần số lượng; trình duyệt | Một phần | Cao | 6 |
| SX-SC-13 | Tác động lên đơn đang chạy | Tạm ngưng, hủy, đổi nơi gia công, đổi vật tư và BĐM điều chỉnh | Chưa | Cao | 6 |
| SX-SC-14 | Thu hồi hàng và biên bản sự việc | Kiểm đếm, thu hồi, biên bản; yêu cầu giao bù cho khách | Chưa | Trung bình | 6 |
| SX-SC-15 | Nguyên nhân và bộ phận chịu trách nhiệm | 11 bộ phận, bốn nhóm đối tượng, căn cứ | Chưa | Cao | 6 |
| SX-SC-16 | Ghi hàng lỗi theo sự cố | Mỗi lần chuyển hàng lỗi mang mã sự cố, mã yêu cầu xử lý lại (ghi sổ ở SX-KHO-26) | Chưa | Cao | 6 |
| SX-SC-17 | Tồn hàng lỗi theo sự cố | Phát sinh, hoàn thành, các trạng thái chờ, tồn lỗi; kiểm tổng | Chưa | Cao | 6 |
| SX-SC-18 | Yêu cầu xử lý lại | Gửi ĐP TP thành đơn xử lý lại; số đạt, tiêu hủy, tỷ lệ thu hồi, hạn | Chưa | Cao | 6 |
| SX-SC-19 | Chứng từ kho sinh từ phương án | Nháp đề nghị xuất, nhập, chuyển, xuất bán nội bộ, xuất hóa đơn, hủy | Chưa | Trung bình | 6 |
| SX-SC-20 | Tiêu hủy và đổ thu BTP | Thủ tục tiêu hủy, đổ thu gắn sự cố | Chưa | Trung bình | 6 |
| SX-SC-21 | Kết thúc đặc biệt | Khách tự xử lý, trả trừ công nợ | Chưa | Thấp | sau |
| SX-SC-22 | Chi phí dự kiến gửi Kinh doanh | Các khoản dự kiến, phiếu in, Kinh doanh xác nhận | Chưa | Trung bình | 6 |
| SX-SC-23 | Chi phí thực tế và phân bổ bên chịu | Các khoản, tổng, phân bổ nhiều bên, hình thức thu, xác nhận, trạng thái | Chưa | Cao | 6 |
| SX-SC-24 | Tổn thất và thiệt hại | Tổn thất hàng, giá trị tồn lỗi, tổng thiệt hại theo giá vốn | Chưa | Cao | 6 |
| SX-SC-25 | Chứng từ thanh toán và cấn trừ | Đề nghị thanh toán, biên bản cấn trừ, biên bản thu hồi; sang công nợ | Một phần | Cao | 6 |
| SX-SC-26 | So sánh chi phí dự kiến và thực tế | Theo sự cố và theo kỳ | Chưa | Thấp | sau |
| SX-SC-27 | Tiến độ chung và bảng theo dõi | Tiến độ tự tính, số ngày xử lý, tuổi tồn lỗi; lọc | Một phần | Cao | 6 |
| SX-SC-28 | Cảnh báo hạn | Yêu cầu quá hạn, xử lý lại quá hạn, tồn lỗi lâu, chi phí chưa xác nhận | Một phần | Trung bình | 6 |
| SX-SC-29 | Đóng sự cố và bài học | Điều kiện đóng; nguyên nhân, loại lỗi, bên chịu, lưu ý cho đơn sau | Chưa | Cao | 6 |
| SX-SC-30 | Sự cố pháp lý sang sổ pháp lý | Sự cố nhóm Pháp lý vào danh sách việc của Pháp lý | Chưa | Thấp | sau |
| SX-SC-31 | Báo cáo tổng quan theo kỳ | Tháng / quý / năm / tuần: số sự cố, tỷ lệ lỗi, % hoàn thành, thiệt hại, xu hướng | Chưa | Trung bình | 6 |
| SX-SC-32 | Báo cáo nhóm lỗi, loại lỗi, tần suất | Tỷ trọng, lặp lại, Pareto, top mã lỗi | Chưa | Trung bình | 6 |
| SX-SC-33 | Bảng điểm nơi gia công | Bốn tiêu chí có trọng số, xếp hạng, xếp loại A–D, thu hồi chi phí | Chưa | Trung bình | 6 |
| SX-SC-34 | Báo cáo bộ phận và trách nhiệm chi phí | Theo bộ phận chịu, nhóm đối tượng; bộ phận hỗ trợ đúng / trễ hạn | Chưa | Trung bình | 6 |
| SX-SC-35 | Báo cáo tồn kho lỗi | Theo kho × trạng thái, giá trị, tuổi tồn, phí lưu kho lỗi | Chưa | Trung bình | 6 |
| SX-SC-36 | Sản lượng gia công làm mẫu số | Số đơn, sản lượng theo nơi gia công × tháng lấy từ Đơn hàng | Chưa | Trung bình | 6 |

## 6. Câu hỏi chặn cần phòng Sản xuất chốt trước khi thiết kế

Toàn bộ câu hỏi (chặn, Sản phẩm, Kho, sổ nhãn mác) gom ở phụ lục
[`90-phu-luc-cau-hoi-phong-san-xuat.md`](90-phu-luc-cau-hoi-phong-san-xuat.md). Các câu quyết định cấu trúc dữ liệu, sửa sau
rất tốn công:

1. **Lô và hạn sử dụng:** NL / BTP có bắt buộc theo dõi số lô, ngày sản xuất, hạn sử dụng, kết quả Lab không; VTBB và thành
   phẩm có theo lô không.
2. **Tồn nội bộ và tồn thuế:** ERP giữ một sổ (nội bộ) hay cả hai sổ; sổ thuế hiện chỉ ở Misa.
3. **Khóa tồn:** tồn theo Kho + Mã hàng, hay Kho + **Thương hiệu** + Mã hàng như sổ hiện tại.
4. **Hai góc nhìn tồn BTP** (theo Sản xuất và theo Kinh doanh, chênh do đóng tối ưu thể tích): giữ cả hai hay một.
5. **Cách tính tồn có thể sản xuất** và **giá tồn**: các sheet đang dùng ba cách khác nhau, cần chọn một.
6. **Định mức hao hụt:** lấy theo hợp đồng NCC, theo loại VTBB, hay theo thực tế; hiện có bốn nguồn.
7. **Phiên bản BĐM:** một thành phẩm có nhiều phiên bản định mức cùng hiệu lực không (theo lô NL khác hàm lượng).
8. **Bản thuế của BĐM:** khác bản nội bộ ở đâu; chưa có ví dụ nào trong tài liệu.
9. **Quy tắc mã:** tiền tố mã BĐM, mã sự cố, mã đơn đang lệch giữa quy trình và sổ; cần chốt một bộ.
10. **Bảo mật công thức:** ai được xem dòng công thức thật, mã NL mã hóa (`NA`), giá vốn.
