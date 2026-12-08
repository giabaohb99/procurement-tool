# Đối chiếu câu hỏi vòng 2 với tài liệu phòng Sản xuất

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Tài liệu nền để soạn câu hỏi vòng 2 bản 4.0
([`../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md`](../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md)). Đối chiếu bộ câu hỏi bản 3.3 (50 câu)
với tài liệu phòng đã có: tệp QUY TRÌNH SẢN XUẤT (bản chữ ở `du-lieu/09-quy-trinh-ban-giao-sheets/`), Drive đầu vào SX, hai tệp
xuất nhập tồn, tệp Quản lý nhãn mác, tệp Đối chiếu tồn kho. Số câu trong hai phần dưới là số của bản 3.3. Phần A đọc theo quy
trình viết sẵn; phần B đọc theo dữ liệu trong sheet. Hai phần có chỗ đề xuất khác nhau, bản 4.0 đã chọn một.

Sau khi phòng gửi bản tài liệu 07/12/2026, một số câu vòng 2 (bản 4.2) đã có trả lời một phần trong tài liệu: xem
[`25-tong-hop-tai-lieu-phong-san-xuat-0712.md`](25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 5.

Dùng lại được cho thiết kế: danh sách đơn vị tính đang dùng và cách viết lệch (B mục C), cột chính từng sheet (B mục B), các chỗ
quy trình hay sheet khác câu trả lời vòng 1 (A mục C, B mục D).

## A. Theo quy trình viết sẵn

| | |
|---|---|
| Ngày | 07/12/2026 |
| Phạm vi | Mục 2 (đơn vị tính, quy đổi), 3 (trạng thái mã), 4 (giá), 5 (kho), 7 (bảy quy trình), 9 (người mới) của `chuc-nang/cau-hoi/04-cau-hoi-vong-2.md` bản 3.3 |
| Nguồn đối chiếu | `du-lieu/09-quy-trinh-ban-giao-sheets/*.txt` (bản 09/07/2026, mục lục cập nhật 14/8/2026) và `nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md` |
| Trạng thái | Nháp, chỉ đọc, chưa sửa tệp nào trong repo |

**Cách đọc số hiệu bước.** Bản chép ra chữ bị Sheets đổi số bước thành ngày: `2026-01-02` nghĩa là bước **2.1**, `2026-03-01`
là **1.3**, `2026-02-04` là **4.2** (tháng = số sau dấu chấm, ngày = số trước dấu chấm). Bảng dưới ghi lại theo số bước thật.

**Tên viết tắt tệp nguồn** dùng trong bảng:

| Viết tắt | Tệp | Sheet gốc |
|---|---|---|
| QT02 | `03-qt02-khai-bao-sx.txt` | 2. QT KHAI BÁO SX |
| QT03 | `04-qt03-khao-sat-va-tinh-gia-von.txt` | 3. QT KHẢO SÁT VÀ TÍNH GIÁ VỐN |
| QT04 | `05-qt04-ql-don-hang-sx-gc.txt` | 4. QT QL ĐƠN HÀNG SX GC |
| QT05 | `06-qt05-phap-ly-san-xuat.txt` | 5. QT PHÁP LÝ SẢN XUẤT |
| QT06 | `07-qt06-quan-ly-ncc-gc.txt` | 6. QT QUẢN LÝ NCC GC |
| QT07 | `08-qt07-bdm-thue.txt` | 7. QT BĐM THUẾ |
| QT08 | `09-qt08-ql-nlbtp.txt` | 8. QT QL NLBTP |
| QT09 | `10-qt09-ql-vtbb.txt` | 9. QT QL VTBB |
| QT10 | `11-qt10-ql-dvvc.txt` | 10. QT QL DVVC |
| QT11 / QT12 | `12-qt11-...`, `13-qt12-...` | Xử lý sự cố trong / sau sản xuất |
| QT14 | `14-qt14-mau-bieu.txt` | 14. MẪU BIỂU |
| TĐ | `01-tien-do-drive.txt` | TIẾN ĐỘ DRIVE (danh sách sheet của từng Drive và mục đích) |

---

### A. Bảng từng câu trong phạm vi

Tổng 37 câu: **Gạch 3 · Giữ 8 · Viết lại hẹp hơn 26**.

#### Mục 2. Đơn vị tính và quy đổi

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 2.1 | Một phần | Danh sách đơn vị tính nằm ở sheet **Admin** của Drive *Dữ liệu Data 1 - Drive đầu vào SX* (danh sách chọn chung cho cả phòng: công ty, bộ phận, kho, đơn vị tính, loại xuất nhập tồn, ...). Drive Xuất nhập tồn NL/BTP có thêm sheet *1. Danh mục* chứa đơn vị tính. Chưa nói ai được thêm đơn vị, chưa có quy định cách viết. | TĐ dòng Drive Dữ liệu Data 1 › Admin; TĐ dòng Drive Xuất nhập tồn NL/BTP › 1.Danh mục | **Viết lại:** *Ai được thêm một đơn vị mới vào danh sách Đơn vị tính ở sheet Admin của Drive Dữ liệu đầu vào SX?* Ví dụ để hiểu: có mã mới cần đơn vị *cuộn* mà danh sách chưa có. |
| 2.2 | Một phần | Quy trình không ghi đơn vị đếm tồn theo nhóm. Có gợi ý: BĐM BTP tính trên 1.000 ml/gram; BĐM VTBB và BĐM TP tính trên 1 đơn vị sản phẩm; nhập NL có *biên bản cân tổng khối lượng*. Cột ĐVT của từng mã có sẵn ở Data NL/BTP, Data VTBB, Data HH: DX tự đọc được. | QT07 mục I và A.2; QT08 E.2; TĐ Drive Dữ liệu Data 1 | **Viết lại (chỉ hỏi ngoại lệ):** *Nguyên liệu và bán thành phẩm dạng lỏng đang đếm tồn theo kg hay theo lít, hay tùy mã?* Ví dụ để hiểu: cùng là thuốc dạng lỏng, mã này ghi tồn 200 lít, mã kia ghi 180 kg. |
| 2.3 | Không | Không thấy. | — | **Giữ, viết gọn một ý:** *Số lượng tồn nguyên liệu, bán thành phẩm đang ghi tới mấy chữ số sau dấu phẩy?* (bỏ phần *ai quyết định làm tròn*). |
| 2.4 | Một phần | Quy tắc đặt tên đã ghi đơn vị một số thông số: chai ghi *thể tích chứa tối đa* và *trọng lượng + g*; xô, can, lon ghi *thể tích chứa + L/ml* (tức là có lúc L, có lúc ml); thùng ghi *D x R x C x độ dày giấy + cm*, là kích thước phủ bì. Chưa có đơn vị của size cổ, chiều cao, đường kính chai. | QT02 mục 3.3.2 đến 3.3.10 | **Viết lại:** *Size cổ chai và chiều cao chai đang ghi theo đơn vị nào?* Ví dụ để hiểu: tên chai có chữ *Cổ 28*, chưa rõ 28 là mm hay số hiệu cổ. |
| 2.5 | Có | Mỗi nhóm mã có người khai và kiểm riêng: Thu mua (NL, BTPR, BTPNK, chi phí nhập khẩu), ĐP NL/BTP (BTPM), QLDL (BTPCT, phí phối, phí đóng gói, NCC GC), ĐP VTBB (VTBB), ĐP TP (kho, công ty nội bộ), Thiết kế (HH), Lab (BTP R&D, Lab đưa cả đơn vị tính). Người khai nhóm nào là người xác nhận đơn vị nhóm đó. | QT02 bước 1.1 đến 1.12 và 2.1 | **Gạch.** DX lấy người khai theo nhóm làm người xác nhận đơn vị. |
| 2.6 | Không | Quy trình không có đơn vị mua / lưu / gửi / bán và không có hệ số đổi. | — | **Viết lại, tách hai câu:** (a) *Nhóm vật tư nào mua theo một đơn vị nhưng sổ kho đếm theo đơn vị khác?* Ví dụ để hiểu: nhãn mua theo kg, kho đếm theo cái. (b) *Số quy đổi giữa hai đơn vị đó đang ghi ở tệp nào, cột nào?* |
| 2.7 | Một phần | Với thành phẩm: tên mã HH chứa *quy cách sản phẩm* và *quy cách thùng*; đổi bất kỳ điều gì trong tên là khai mã mới, nên số chai một thùng cố định theo mã HH. Với vật tư mua về (kiện của nhà cung cấp) thì không có. | QT02 mục 3.5 (Hàng hóa), 3.3.10 (Thùng); vòng 1 SP-4.6 | **Viết lại, hẹp về vật tư mua:** *Số lượng trong một kiện của nhà cung cấp (chai/kiện, nhãn/cuộn) có ghi ở đâu không, hay khi nhập chỉ ghi tổng số cái?* Ví dụ để hiểu: phiếu giao ghi 50 kiện chai. |
| 2.8 | Không | Không thấy (câu thuộc Kế toán). | — | **Giữ,** ghi rõ *Kế toán trả lời*. |
| 2.9 | Không | Không thấy. | — | **Giữ.** |
| 2.10 | Không | Không thấy cho quy đổi. Chỉ có sai số khi phối BTP (vượt sai số cho phép thì báo QLSX), không phải sai số do hệ số. | QT08 F.2 | **Giữ.** |
| 2.11 | Một phần | BĐM BTP ghi lượng trên 1.000 ml/gram; với phân bón dùng **tỷ trọng**, với thuốc BVTV dùng **hàm lượng**; tỷ trọng và hàm lượng lấy từ Lab hoặc NCC GC, người lập là ĐP NL/BTP. | QT07 A.2, A.4.2 | **Viết lại:** *Tỷ trọng ghi trong BĐM BTP phân bón có được dùng để đổi lít sang kg khi nhập kho, xuất kho không, hay chỉ dùng lúc lập định mức?* |
| 2.12 | Một phần | Chuỗi tính có sẵn: số TP × lượng BTP trên 1 đơn vị (BĐM TP) ra lượng BTP; lượng BTP × BĐM BTP (trên 1.000 lít/kg) ra lượng NL (sheet *3.1 Tính lượng NL & giá BTP*). Sheet *2. MOQ, % hao hụt* giữ tỷ lệ hao hụt từng BTP, TP *phục vụ tính nhu cầu*. Mỗi đơn cộng thêm mẫu thành phẩm 2 đơn vị tính nhỏ nhất. Chưa rõ hao hụt cộng vào lúc tính hay chỉ để kiểm sau. | QT07 C.2; QT04 2.5, 3.1; TĐ Drive Xuất nhập tồn NL/BTP › 2, 3, 3.1 | **Viết lại:** *Khi tính lượng BTP và vật tư cần gửi cho một đơn, anh chị có cộng tỷ lệ ở sheet 2. MOQ, % hao hụt vào số tính theo BĐM không?* Ví dụ để hiểu: BĐM ra 500 lít, tỷ lệ hao hụt 2%. |
| 2.13 | Một phần | Mỗi dòng BĐM có cột đơn vị tính: BĐM BTP (loại NL, ĐVT, lượng trên 1.000 ml/gram), BĐM VTBB và BĐM TP (mã, tên, ĐVT, lượng trên 1 đơn vị sản phẩm). Chưa nói ai đổi khi ĐVT định mức khác ĐVT tồn. | QT07 A.2, B.2, C.2 | **Viết lại:** *Khi ĐVT một dòng BĐM khác ĐVT tồn kho của mã đó, phép đổi đang làm ở sheet nào?* Ví dụ để hiểu: BĐM ghi gam trên 1 chai, sổ tồn ghi kg. |
| 2.14 | Một phần | ĐP NL/BTP và ĐP VTBB làm bước *đồng bộ mã công ty và mã NCC GC* bằng biểu mẫu *Đồng bộ mã Công ty - NCC GC*; Drive Data đầu vào có sheet *Data đồng bộ NCC GC* làm cơ sở đối chiếu mã, tên. Chưa thấy cột hệ số đổi đơn vị. | QT08 G.1; QT09 H.1.1; TĐ Drive Dữ liệu Data 1 › Data đồng bộ NCC GC | **Viết lại:** *Biểu mẫu Đồng bộ mã Công ty - NCC GC có cột hệ số đổi đơn vị không? Nếu không, hệ số ghi ở đâu?* |
| 2.15 | Không | Không thấy cho vật tư mua. (Thành phẩm đổi quy cách thùng là khai mã mới, xem 2.7.) | QT02 mục 3.5 | **Giữ,** sửa ví dụ cho rõ là vật tư mua (chai, nhãn), không phải thành phẩm. |
| 2.16 | Không | Không thấy (câu hỏi ý muốn). | — | **Giữ.** |

#### Mục 3. Trạng thái của mã

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 3.1 | Một phần | Đầu đời của mã đã có: khai theo mẫu → kiểm trùng → trình duyệt (Thu mua trình QL Thu mua; QLDL, các ĐP trình QLSX) → gửi Kế toán tạo trên Misa → nhận phản hồi → chép từ Misa vào Drive. Cuối đời chưa có; chỉ có BTPM *dự kiến bỏ năm 2027*. | QT02 bước 2.1 đến 2.5, mục 3.2.2 | **Viết lại, hẹp về cuối đời:** *Khi một mã hàng hóa hoặc vật tư không dùng nữa, anh chị đánh dấu ở sheet nào, cột nào, ai đánh dấu?* |
| 3.2 | Một phần | Có sự cố pháp lý (giấy tờ hết hạn, thiếu) thì ngưng sản xuất / gia công liên quan, kiểm vật tư đã chuẩn bị có chuyển sang đơn khác được không, chờ đủ pháp lý mới chạy tiếp. Công thức phối không đạt thì ngưng tới khi mẫu đạt, hoặc hủy đơn. Pháp lý SX nhận danh sách đơn cần tạm ngưng do sự cố và cảnh báo sớm vật tư liên quan. Người thực hiện là ĐP TP; **QT11 không có cột Người duyệt**, nên chưa rõ ai quyết định dừng hay chạy tiếp. | QT11 bước 4.1, 4.4; QT12 bước 4.1; QT05 bước 2.1 | **Viết lại, tách hai câu:** (a) *Trong QT11, ai quyết định ngưng hay cho chạy tiếp một đơn đang gặp sự cố?* (b) *Khi một mã đang bị tạm ngưng, đơn mới của mã đó bị chặn ở bước nào của QT04?* Ví dụ để hiểu: Kinh doanh vẫn gửi đơn mới trong lúc giấy đăng ký sản phẩm đang chờ gia hạn. |
| 3.3 | Một phần | Có sẵn các nhánh xử lý: dùng tiếp, hủy (nơi gia công thuê đơn vị tiêu hủy, lập phiếu xuất hủy), *Phiếu đề nghị đưa vào chi phí* (khi VTBB cần lấy về chi phí công ty), đơn hủy thì ghi nhận chi phí cho bộ phận yêu cầu hủy. QLSX duyệt phương án. Chưa có trường hợp *đổi mẫu nhãn*. | QT09 G.3; TĐ Drive Xuất nhập tồn VTBB › Phiếu đề nghị đưa vào chi phí; QT04 B.2.1 | **Viết lại:** *Nhãn mẫu cũ còn tồn sau khi đổi mẫu mới đi theo nhánh nào: hủy theo QT09 mục G.3, hay lập Phiếu đề nghị đưa vào chi phí?* |
| 3.4 | Không | Chỉ có bước chặn khai trùng (*cùng thông tin với mã đã khai thì không khai*), không có xóa. | QT02 bước 2.1 | **Giữ.** |

#### Mục 4. Cấu trúc giá

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 4.1 | Một phần | Bản quy trình vẫn tách hai giá: Giá vốn tính cả GVSX và GVKD, giữ bảo mật giữa các bộ phận; QT14 có hai biểu mẫu riêng *Bảng giá vốn sản xuất* và *Bảng giá vốn kinh doanh*, duyệt qua hai nhóm Zalo khác nhau; Drive 1 có GVSX (sheet 5.1) và GVKD (sheet 5.2 lấy từ 5.1). *Phiếu duyệt giá* theo đơn còn ghi **ba mức**: giá vốn nội bộ, giá vốn tính thuế, giá Kinh doanh bán. Sheet *1. Quy tắc tính GV* (xác định khoản vào / không vào giá vốn) đang làm dở. | QT03 A.1; QT14 dòng 29 đến 31; QT04 bước 2.7; TĐ Drive 1 › 1. Quy tắc tính GV, 5.1, 5.2 | **Viết lại:** *Sheet 1. Quy tắc tính GV ở Drive 1 đã chốt chưa? Nếu chốt, GVKD cộng thêm những khoản nào so với GVSX?* |
| 4.2 | Một phần | Không có bước tính lại hàng loạt. Giá vốn tính theo yêu cầu (KD hoặc Giám đốc báo thị trường thay đổi), theo từng đơn, và khi NCC GC báo giá BTP mới hoặc phí phối đổi (ĐP NL/BTP tính lại giá BTP, trình QLSX). Đổi BĐM thì tính lại, trình QLSX rồi KD. | QT03 A.1, B.3.1; QT08 J.1; QT14 dòng 29, 30 | **Viết lại:** *Khi giá nhập một mã chai tăng, các mã hàng hóa dùng chai đó có được tính lại giá vốn ngay không, hay chỉ tính lại khi có đơn mới của từng mã?* |
| 4.3 | Có | Giá GVSX, GVKD đã duyệt và giá thực tế lưu ở Drive giá vốn, làm căn cứ so cho lần khảo sát kế tiếp. Bản gốc bảng giá do Giá vốn và Xử lý dữ liệu giữ. Drive 4 sheet 6.1: khi KD bấm duyệt, giá được lưu sang bảng giá đã duyệt; Drive 2 sheet 13 lấy giá gần nhất để so. | QT03 C.1; QT14 dòng 29 đến 31; TĐ Drive 2 › 13, Drive 4 › 6.1 | **Gạch.** DX tự đọc Drive 2 và Drive 4. |
| 4.4 | Một phần | Vận chuyển Grab: chi phí **phân bổ theo thương hiệu** (một bộ nội bộ chia theo thương hiệu, một bộ thuế lấy về một công ty). Chuyển kho bằng xe: KD chọn phương án (xe công ty riêng, ghép chuyến, thuê ngoài). Khi trả GVKD cho KD có kèm *lưu ý chi phí giao hàng*, tức vận chuyển là khoản ghi riêng. Chưa nói vận chuyển NL/BTP về kho có cộng vào giá BTP không. | QT10 bước 2, 5; QT08 D.1; QT03 B.1.5 | **Viết lại:** *Phí xe chở NL/BTP từ kho này sang kho nơi gia công (QT08 mục D) được tính vào giá BTP, hay ghi thành chi phí của thương hiệu?* |

#### Mục 5. Kho

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 5.1 | Có | Kho và công ty nội bộ do **ĐP TP** khai (quy tắc kho ghi thêm ĐP VTBB, ĐP NL/BTP); thông tin cần: tên đơn vị, mã số thuế, địa chỉ, tên công ty trên Misa, người liên hệ. Quy tắc tên: *KHO NCC_ tên viết tắt* (kho thường) và *KHO NCCXL _ tên viết tắt* (kho xử lý, không có địa điểm thật thì không cần địa chỉ). Trình QLSX duyệt, gửi Kế toán tạo trên Misa. Việc dựng kho làm trước đơn hàng đầu tiên với nơi gia công mới. | QT02 bước 1.12, 2.1 đến 2.3, mục 3.7; QT01 bước 7 | **Gạch.** |
| 5.2 | Có | Cùng công ty: phiếu đề nghị chuyển kho nội bộ. Khác công ty: phía Thuế lập phiếu xuất hóa đơn, xuất kho, nhập kho; phía Nội bộ lập phiếu xuất bán nội bộ, xuất kho, nhập kho; kèm chứng từ có chữ ký hai bên, QLSX ký, gửi Kế toán trong ngày. VTBB thêm: khác phần mềm Misa thì dùng phiếu xuất bán thay phiếu chuyển. Phần còn thiếu là **giá ghi trên phiếu xuất bán / hóa đơn nội bộ** (M9 vòng 1). | QT08 D.2, D.3; QT09 E.2.1, E.3; QT11 5.1.3, 5.2.4 | **Viết lại thành câu M9:** *Phiếu xuất bán nội bộ và hóa đơn giữa hai công ty nội bộ ghi đơn giá nào?* Ví dụ để hiểu: chuyển 100 kg BTP từ công ty này sang công ty kia. |
| 5.3 | Một phần | Có nhắc *kiểm kê định kỳ* là một nguồn phát hiện hao hụt NL/BTP; lệch thì yêu cầu nơi gia công giải thích, so tỷ lệ hao hụt cho phép theo hợp đồng, trong hạn mức lập phiếu đưa vào chi phí, vượt hạn mức thì nơi gia công đền (hàng hoặc tiền). Vòng 1 KHO-4.6: DEGO cử người đếm tại kho nơi gia công theo kỳ. Chưa có: kho nào, bao lâu một lần, ai đếm. | QT08 F.3; vòng 1 KHO-4.6 | **Viết lại:** *Việc đếm hàng thật trên kệ (kiểm kê) đang làm ở những kho nào, mấy tháng một lần, ai đi đếm?* (bỏ phần xử lý lệch vì QT08 F.3 đã có). |
| 5.4 | Một phần | QT14 ghi *nơi duyệt* phần lớn phiếu NL/BTP/VTBB (BĐM, đề nghị nhập, xuất, chuyển, xuất bán, xuất hóa đơn) là **TNĐP** (Trưởng nhóm Điều phối); BĐM TP, biên bản đối chiếu do QLSX; lệnh sản xuất, phiếu xuất bán TP, đề nghị nhập kho công nợ NCC do QLDL; giấy tạm ứng, thanh toán do Trưởng nhóm QLDL. Bảng bước QT08, QT09 lại ghi người duyệt là QLSX. Chuyển kho VTBB theo đơn: QLSX / QLTH. Chưa có người duyệt thay và ngưỡng giá trị. | QT14 dòng 3 đến 35; QT08, QT09 cột Người duyệt; QT09 E.1.1 | **Viết lại, tách hai câu:** (a) *Khi QLSX và Trưởng nhóm Điều phối cùng vắng, ai duyệt thay phiếu kho?* (b) *Có loại phiếu kho nào phải thêm người duyệt ngoài Sản xuất không?* Ví dụ để hiểu: phiếu chuyển hàng sang công ty khác. |

#### Mục 7. Các quy trình (chi tiết ở phần B)

Cả bảy câu đều hỏi năm ý chung a đến e. Quy trình viết sẵn đã trả lời phần lớn ý **a** (việc gì thì bắt đầu), một phần ý **b**,
**c** (gửi cho ai, qua nhóm nào) và **e** (người thực hiện, người duyệt hiện nay). Ý **d** (bước hay sai) không có ở đâu.

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 7.1 | Một phần | Xem B.1 | QT02 | **Viết lại** thành các câu ở B.1; giữ một câu chung cho ý d. |
| 7.2 | Một phần | Xem B.2 | QT02 mục 1, 3; vòng 1 SP-7.8 | **Viết lại** thành các câu ở B.2. |
| 7.3 | Một phần | Xem B.3 | QT07; QT08 A; QT09 A; QT06 A.2 | **Viết lại** thành các câu ở B.3. |
| 7.4 | Một phần | Xem B.4 | QT03; QT04 2.4, 2.7; QT08 J | **Viết lại** thành các câu ở B.4. |
| 7.5 | Một phần | Xem B.5 | QT08 E; QT09 F; QT04 4, 5; QT06 A.3, A.4, B | **Viết lại** thành các câu ở B.5. |
| 7.6 | Một phần | Xem B.6 | QT08 F.1, F.2; QT09 G.1, G.2; QT06 A.4; TĐ Drive Xuất nhập tồn NL/BTP › 6.1 | **Viết lại** thành các câu ở B.6. |
| 7.7 | Một phần | Xem B.7 | QT06 A.6, A.7; QT08 G; QT09 H; QT14 dòng 27, 28 | **Viết lại** thành các câu ở B.7. |

Đề xuất bố cục cho mục 7: bỏ khối năm ý a đến e; mỗi quy trình chỉ còn 3 đến 6 câu cụ thể ở phần B, cộng **một** câu chung cuối mục
cho ý d: *Trong bảy việc trên, ba bước nào anh chị hay phải làm lại nhất?*

#### Mục 9. Hướng dẫn người mới

| Mã câu | Đã có đáp án | Đáp án tìm thấy | Nguồn | Đề xuất |
|---|---|---|---|---|
| 9.1 | Một phần | Tài liệu sẵn có: chính tệp QUY TRÌNH SẢN XUẤT; sheet *16. Thuật ngữ, viết tắt*; sheet *SƠ ĐỒ SX & MTCV* (mô tả công việc theo vị trí, đang *Cần kiểm tra lại*, chưa có trong bản chép ra chữ); Drive 3 sheet *1. Danh mục* hướng dẫn KD dùng Drive; Drive Xuất nhập tồn VTBB có sheet *HƯỚNG DẪN*; *Mẫu 05 Biên bản bàn giao nội bộ* khi tiếp quản thông tin một NCC GC. Không có bước đào tạo, không ghi ai kèm. | 00-muc-luc dòng 22; 15-qt16; TĐ Drive 3 › 1, Drive Xuất nhập tồn VTBB › HƯỚNG DẪN, Checklist NCC GC mới › Mẫu 05 | **Viết lại:** *Người mới vào được ai kèm, kèm trong bao lâu?* (DX tự xin sheet SƠ ĐỒ SX & MTCV, không hỏi lại phần tài liệu). |
| 9.2 | Không | Không thấy. | — | **Giữ.** |

---

### B. Bảy quy trình ở mục 7: quy trình đã nói gì, còn hổng gì

Câu đề xuất đánh số `7.x-n`. Mỗi câu một ý; ví dụ chỉ để hiểu câu, không gợi ý đáp án.

#### B.1 Khai mã mới (QT02, mục lục ghi *Cần kiểm tra lại*)

**Quy trình đã nói**

- **Bắt đầu:** khi phát sinh dữ liệu mới. Cụ thể từng loại: NL khi Lab hoặc ĐP NL/BTP báo NL mới hay đổi hàm lượng; BTPR khi đổi
  dạng, dòng V, màu, hàm lượng; BTPM khi Giá vốn / QLDL báo; BTPNK khi nhập khẩu BTP mới; BTPCT theo đơn hàng nếu chưa có mã; BTP
  R&D do Lab đưa mã, tên, đơn vị tính; VTBB khi Thu mua báo VTBB mới hay đổi chất liệu, kích thước, màu, hình dạng; phí phối, phí
  đóng gói mỗi lần NCC GC báo giá; HH khi có hàng mới hoặc đổi BĐM, VTBB (dung tích, chất liệu); NCC, đơn vị vận chuyển, kho, công
  ty nội bộ khi có đơn vị mới.
- **Người khai:** Thu mua (NL, BTPR, BTPNK, chi phí nhập khẩu, NCC thu mua, đơn vị vận chuyển); ĐP NL/BTP (BTPM); QLDL (BTPCT,
  phí phối, phí đóng gói, NCC GC); ĐP VTBB (VTBB); ĐP TP (kho, công ty nội bộ, khoản mục chi phí); Thiết kế (HH, có Pháp lý
  chung và ĐP VTBB phối hợp); Lab (BTP R&D).
- **Các bước:** (1) nhập theo MẪU KHAI BÁO; (2.1) kiểm trùng, trùng thì không khai và báo lại; (2.2) trình duyệt: Thu mua trình
  QL Thu mua, các bên còn lại trình QLSX; (2.3) sau duyệt gửi tệp khai báo vào nhóm Zalo chung với Kế toán; (2.4) Kế toán phản
  hồi, cập nhật Drive Data SX, báo nhóm nội bộ; (2.5) chép thông tin đã khai từ Misa vào Drive *1. DATA DỮ LIỆU ĐẦU VÀO SX*, bổ
  sung chi tiết.
- **Quy tắc mã và tên:** đủ cho mọi tiền tố (mục 3). DX tự đọc.
- **Biểu mẫu / nơi ghi:** MẪU KHAI BÁO; Drive Data đầu vào SX; sổ QUẢN LÝ NHÃN MÁC (cho HH); hai nhóm Zalo khai báo với Kế toán.
- **Đầu ra:** mã có trên Misa và có dòng trên Drive Data đầu vào SX.
- **Mốc thời gian:** cột thời lượng để trống (vòng 1 SP-4.8 nói làm trong ngày khi đủ thông tin).

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.1-1 | Mã HH do Thiết kế khai, QT02 bước 2.2 không ghi ai duyệt mã HH (vòng 1 nói QLSX; M2). | *Mã hàng hóa do Thiết kế khai: sau bước kiểm của Pháp lý chung và ĐP VTBB, ai là người duyệt cuối?* | Thiết kế khai một mã HH mới cho thương hiệu mới. |
| 7.1-2 | Bước 2.3 đến 2.5 luôn qua Misa; không nói loại mã nào bỏ bước Misa (vòng 1 SP-4.2 có loại *chỉ dùng trong Sản xuất*). | *Những tiền tố mã nào không gửi Kế toán tạo trên Misa?* | Mã BTP R&D đặt theo quy tắc của Lab. |
| 7.1-3 | Số thứ tự 4 số của mã (NLT0012, CAN0105) không nói ai cấp, nên hai người có thể lấy trùng số. | *Số thứ tự 4 số trong mã lấy từ đâu: người khai tự xem số cuối trên Drive, hay Kế toán cấp?* | Hai người cùng khai chai mới trong một buổi sáng. |
| 7.1-4 | Bước 2.5 chép từ Misa vào Drive, tức là Misa đang là gốc của mã và tên; chưa rõ Kế toán có sửa mã, tên khi tạo không. | *Kế toán có khi nào tạo trên Misa với mã hoặc tên khác tệp khai báo không? Nếu có, bên nào sửa theo bên nào?* | Tệp khai ghi *Chai PET tròn*, Misa ghi *Chai nhựa PET*. |
| 7.1-5 | Không có nhánh khi bị từ chối duyệt. | *Khi QLSX không duyệt một mã, người khai sửa rồi trình lại trên cùng mã, hay bỏ và khai mã khác?* | Khai thiếu màu sắc trong tên chai. |
| 7.1-6 | Mã nhãn (N...), hộp (HOP...), nhãn dán thùng (NDT...) lấy 4 số cuối của mã HH, nên mã HH phải có trước; vòng 1 SP-4.3 lại nói khai VTBB trước rồi mới khai thành phẩm. | *Mã nhãn lấy 4 số cuối mã hàng hóa, vậy mã hàng hóa được cấp số trước khi khai nhãn, hay khai nhãn trước rồi ghép số sau?* | Nhãn của mã HH0223 sẽ là NHD0223. |
| 7.1-7 | Không có thời lượng chờ Kế toán, trong khi ERP cần một trạng thái *chờ tạo trên Misa*. | *Từ lúc gửi tệp khai báo vào nhóm Zalo tới lúc Kế toán báo đã tạo trên Misa thường mất mấy ngày làm việc?* | Gửi sáng thứ Hai. |

#### B.2 Sửa thông tin mã, tạo mã có hậu tố

**Quy trình đã nói**

- QT02 **không có bước sửa mã**. Quy trình chỉ quy định đổi thông tin thì **khai mã mới**: NL đổi hàm lượng; BTPR đổi dạng, dòng V,
  màu, hàm lượng; VTBB đổi chất liệu, kích thước, màu, hình dạng; HH đổi BĐM hoặc VTBB.
- Mã có hậu tố (HH0223.1) **không xuất hiện** trong bất kỳ quy trình nào. Dòng ghi chú đầu QT02 còn treo: *xem lại quy tắc đặt
  mã đơn đặt hàng, mã đơn xử lý lại, mã đơn sự cố, mã các BĐM*. QT12 có *đơn hàng xử lý lại* (thay nhãn, xử lý lại BTP) nhưng
  không nói có tạo mã mới không.
- Vòng 1 đã có: chỉ QLSX sửa, người khai gửi yêu cầu, chỉ sửa khi sai sót; mã hậu tố là mã riêng có mã gốc.

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.2-1 | Không biết khi nào tạo mã hậu tố thay vì mã mới. | *Mã có hậu tố được tạo trong trường hợp nào?* | HH0223.1 ra đời khi nào, trong khi đổi tên thì lại khai mã HH mới. |
| 7.2-2 | Tồn riêng hay chung (đã có trong câu 7.2 gốc). | *Mã có hậu tố và mã gốc có tồn kho riêng không?* | Kho còn 100 chai HH0223 và 50 chai HH0223.1. |
| 7.2-3 | Sửa tên trên Drive thì Misa ai sửa. | *Khi QLSX sửa tên một mã đã có trên Misa, ai báo Kế toán sửa, báo qua nhóm nào?* | Sửa lỗi chính tả tên nhãn. |
| 7.2-4 | Có mã mới thay mã cũ thì đơn đang chạy dùng mã nào. | *Khi khai mã mới thay mã cũ, các đơn đang chạy chuyển sang mã mới hay giữ mã cũ tới hết đơn?* | Chai đổi từ PET sang HDPE giữa lúc có 3 đơn đang chạy. |
| 7.2-5 | Không có quy định giữ lịch sử khi sửa. | *Sau khi sửa một ô thông tin của mã, giá trị cũ có được ghi lại ở đâu không?* | Sửa dung tích ghi nhầm từ 450 ml thành 500 ml. |

#### B.3 Lập định mức (QT07; QT08 mục A; QT09 mục A; QT06 bước A.2)

**Quy trình đã nói**

- **Bắt đầu:** yêu cầu của bộ phận liên quan hoặc đơn hàng KD mà ĐP TP đã cập nhật lên Drive Điều phối thành phẩm. Bỏ qua khi mua
  thành phẩm trọn gói từ NCC GC.
- **BĐM BTP** (ĐP NL/BTP lập; phối hợp Pháp lý SX, Lab, NCC GC): xác định đơn vị cấu thành, bên chuẩn bị; loại NL, ĐVT, lượng trên
  1.000 ml/gram, hàm lượng (thuốc), tỷ trọng (phân), phí phối; kiểm tồn; tra BĐM cũ theo tên pháp lý, có rồi thì không lập; lập
  mới khi đổi dạng, hàm lượng (thuốc), tỷ trọng (phân). Thuốc chưa có công thức: Lab xác định, QLSX làm với NCC GC phối và test
  mẫu, đạt thì lưu *DSQL BTP*. Thuế: tra Danh sách quản lý BĐM BTP thuế; NCC cấu thành thì không cần.
- **BĐM VTBB** (ĐP VTBB lập; theo mockup của Thiết kế): hạng mục phí sang chai, chai, nắp, nhãn, nhãn dán thùng, cốc, seal, tem,
  thùng; mã, tên, ĐVT, lượng trên 1 đơn vị sản phẩm; nơi sản xuất; lưu ý tên trên hóa đơn và VTBB không lấy được hóa đơn. Lập mới
  khi đổi quy cách, chất liệu. Sau khi đồng bộ mã Thuế - Nội bộ thì chỉ còn một bảng.
- **BĐM TP** (QLDL lập): nhận mã BĐM BTP và BĐM VTBB, tra BĐM cũ theo tên pháp lý + quy cách; phân biệt chai / túi / xô và chuẩn
  bị toàn bộ / một phần. Làm **trước khi gửi đơn NCC GC**.
- **Duyệt và lưu:** in BĐM, trình QLSX ký (QT07 D.1); bản gốc qua QLDL gửi Kế toán; tệp BĐM BTP, BĐM TP gửi Kế toán qua nhóm Zalo
  thuế theo từng công ty; QLDL lưu bản quét. Đổi vật tư giữa chừng thì lập BĐM mới gửi QLDL.
- **Biểu mẫu:** Mẫu BĐM BTP, Mẫu BĐM VTBB, Mẫu BĐM TP, Phiếu ký duyệt BĐM, DSQL BTP.

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.3-1 | Quy tắc mã BĐM còn treo (ghi chú đầu QT02), dù vòng 1 SP-7.4 trỏ về sheet 2 và 2.1. | *Mã của một BĐM (BTP, VTBB, TP) đặt theo quy tắc nào? Ghi một mã giả làm ví dụ.* | Một mã HH có ba BĐM TP thì ba mã BĐM khác nhau ở phần nào. |
| 7.3-2 | Người duyệt BĐM BTP, BĐM VTBB lệch nhau: QT07 ghi QLSX, QT14 ghi Trưởng nhóm Điều phối. | *Khi có Trưởng nhóm Điều phối, BĐM BTP và BĐM VTBB chỉ cần Trưởng nhóm ký, hay QLSX vẫn phải ký?* | |
| 7.3-3 | Nhiều BĐM TP dùng song song (vòng 1 SP-7.5) nhưng quy trình không nói ai chọn BĐM cho một đơn, chọn ở bước nào. | *Khi một mã hàng hóa có nhiều BĐM TP còn dùng, ai chọn BĐM cho một đơn, chọn ở bước nào của QT04?* | Cùng HH0223 có BĐM làm ở hai nơi gia công. |
| 7.3-4 | Không có trạng thái ngưng cho BĐM cũ. | *Khi lập BĐM mới vì đổi vật tư, BĐM cũ có được đánh dấu ngưng dùng không?* | Đổi nắp thường sang nắp có seal. |
| 7.3-5 | Không rõ lượng trong BĐM đã gồm hao hụt chưa (Bảng tỷ lệ hao hụt để riêng). | *Lượng ghi trong BĐM VTBB đã cộng hao hụt chưa, hay hao hụt tính riêng theo Bảng tỷ lệ hao hụt?* | BĐM ghi 1 nhãn cho 1 chai. |
| 7.3-6 | Thời lượng trống, mà BĐM TP chặn việc gửi đơn. | *Từ lúc có đủ BĐM BTP và BĐM VTBB tới lúc BĐM TP được QLSX ký thường mất mấy ngày làm việc?* | |

#### B.4 Khảo sát và duyệt giá vốn (QT03; QT04 bước 2.4, 2.7; QT08 mục J)

**Quy trình đã nói**

- **Ba lúc tính giá:**
  1. *Khảo sát* theo yêu cầu KD hoặc Giám đốc qua Zalo: Pháp lý SX kiểm pháp lý; Giá vốn xác định cấu thành và nguồn (NCC đã sản
     xuất / đã giao dịch / mới), trình QLSX trên Zalo; gửi QLDL lấy giá NCC GC, ĐP VTBB lấy giá VTBB (qua Thu mua), ĐP NL/BTP lấy
     giá BTP (NL + phí phối), Thu mua lấy giá BTP mua ngoài (Form 2); Giá vốn tổng hợp bảng cấu thành giá (Form 3), trình QLSX;
     gửi GVKD cho KD theo nhóm thương hiệu (Form 4), kèm lưu ý chiết khấu, công nợ, giao hàng, lưu kho; KD đồng ý hoặc đưa nguồn
     tốt hơn.
  2. *Có đơn:* đổi mã BTP Kinh doanh sang mã BTP Sản xuất theo *file quy đổi*; xem cấu thành nội bộ; đơn ngoài dự trù cộng 3 ngày
     khảo sát; biên âm hoặc thấp hơn yêu cầu thì gửi KD kiểm lại giá bán, KD đồng ý thì đi đơn, không thì ngưng hoặc hủy; cập
     nhật Drive ĐP TP. *Phiếu duyệt giá* ba mức (giá vốn nội bộ, giá vốn tính thuế, giá KD bán), QLSX ký, QLDL giữ bản gốc.
  3. *Sau sản xuất:* QLDL so giá NCC báo tính tiền với giá đã báo; lệch thì yêu cầu NCC sửa; NCC không sửa thì Giá vốn làm với KD
     chốt giá. BĐM đổi thì tính lại, trình QLSX rồi KD. Giá vốn nhận LSX từ QLDL, tính giá vốn, **gửi Kế toán trong ngày**.
- **Giá BTP** (ĐP NL/BTP): giá tạm khi khảo sát, giá chính thức khi quyết định mua, điều chỉnh khi phí phối đổi; giá = NL (Thu mua
  đưa) + phí phối + hao hụt NL khi phối (nếu có) + phí khác; trình QLSX.
- **Lưu:** Drive giá vốn (GVSX, GVKD đã duyệt, giá thực tế). Báo cáo KD định kỳ về sản lượng, tiến độ, phí phạt, lãi quá hạn.
- **Mốc:** +3 ngày cho đơn ngoài dự trù; trong ngày nhận LSX.

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.4-1 | *Biên thấp hơn yêu cầu* ở bước 2.3 không nói mức yêu cầu do ai đặt, ghi ở đâu. | *Mức biên yêu cầu ở bước 2.3 QT03 do ai đặt và ghi ở sheet nào?* | |
| 7.4-2 | Bước 3.1 không có ngưỡng lệch giá. | *Ở bước 3.1 QT03, giá NCC báo lệch bao nhiêu thì QLDL phải phản hồi NCC: mọi mức lệch, hay có ngưỡng?* | Giá báo 12.000 đồng, NCC tính 12.050 đồng. |
| 7.4-3 | Không có hạn dùng của một giá khảo sát đã duyệt (Thu mua có trả *thời hạn áp dụng giá*). | *Một giá vốn khảo sát đã duyệt được dùng cho đơn trong bao lâu thì phải khảo sát lại?* | Khảo sát tháng 3, đơn tới tháng 8. |
| 7.4-4 | Form 1 đến Form 5 không đính kèm. | *Form 1 đến Form 5 trong QT03 là sheet nào trên Drive?* | |
| 7.4-5 | *File quy đổi* mã BTP KD sang mã BTP SX không ghi tên. | *File quy đổi mã BTP Kinh doanh sang mã BTP Sản xuất ở bước 2.1 QT03 là tệp nào, sheet nào?* | |
| 7.4-6 | Giá vốn tính thuế trên Phiếu duyệt giá chưa rõ cách lấy. | *Giá vốn tính thuế trên Phiếu duyệt giá khác giá vốn nội bộ ở những khoản nào?* | |

#### B.5 Nhập kho (QT08 mục E; QT09 mục F; QT04 bước 4, 5; QT06 bước A.3, A.4, mục B)

**Quy trình đã nói**

- **Nhập mua NL/BTP từ Thu mua:** Thu mua báo ngày hàng về (trong ngày hoặc trước 1 ngày) → ĐP TP báo kho nhận → kho nhận gửi ảnh
  chứng từ nhập / phiếu xuất (ký hai bên), ảnh lô hàng và nhãn, **biên bản cân tổng khối lượng** → ĐP TP báo ĐP NL/BTP và Thu mua
  → ĐP NL/BTP nhận kết quả test của Lab, cập nhật tồn. Ngày sản xuất trên bao bì NL phải trước hoặc bằng ngày nhận hóa đơn.
- **Test trước nhập:** ngoại dạng 1 đến 2 ngày, hàm lượng 14 ngày; mỗi lần 2 đến 4 mẫu, lưu mẫu đối chứng.
- **Nhập mua tại NCC GC (qua QLDL):** ĐP NL/BTP lập đề nghị mua và đề nghị nhập kho mua gửi QLDL; QLDL lấy hóa đơn gửi Kế toán; ĐP
  NL/BTP ghi Drive. Nơi nhận khác nơi mua thì QLDL lập đề nghị chuyển kho, ĐP NL/BTP ký nháy.
- **Nhập sau phối:** phối xong, ĐP NL/BTP xác nhận lượng BTP trong sai số cho phép, chuyển trạng thái *có BTP*, ghi số thực tế;
  vượt sai số thì báo QLSX; lập đề nghị nhập kho BTP + nhập phí phối gửi QLDL.
- **Nhập đổ thu / dư sau sản xuất NL/BTP:** ghi *sẽ xây dựng sau*. VTBB dư: phía Thuế QLDL yêu cầu NCC xuất bán lại, lập phiếu nhập
  kèm LSX, ĐP VTBB làm chuyển kho.
- **Nhập cho tặng:** ký nháy trên phiếu Misa nội bộ, ghi Drive.
- **Nhập VTBB mua tại NCC GC khi thiếu:** khai mã, Kế toán khai Misa, lập BĐM thay đổi.
- **Nhập thành phẩm:** NCC báo có hàng → ĐP TP ghi số lượng, trạng thái *Chưa lấy hóa đơn*, lập đề nghị nhập kho TP gửi QLDL → QLDL
  lấy hóa đơn (ngày hóa đơn không trước ngày LSX) → kho Dr Xanh nhận, kiểm số thùng và ngoại dạng, ký phiếu của NCC, gửi ảnh vào
  nhóm chứng từ → ĐP TP chuyển *Đã nhận hàng* khi đủ số.
- **Duyệt:** cột Người duyệt ghi QLSX; QT14 ghi nơi duyệt phiếu nhập là Trưởng nhóm Điều phối; bản gốc về Kế toán.
- **Nhập tạm:** chỉ có tên trong danh sách loại nhập (sheet *7. Nhập kho*), không có bước.

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.5-1 | Không nói ngày nào là ngày nhập trên sổ (TĐ ghi riêng: ngày xuất kho mới là ngày ghi nhận công nợ NCC). | *Ngày ghi trên dòng nhập kho là ngày hàng tới kho, ngày trên hóa đơn, hay ngày lập phiếu?* | Hàng tới ngày 28, hóa đơn ngày 02 tháng sau. |
| 7.5-2 | Biên bản cân lệch với phiếu bên bán: không có cách xử lý. | *Khi biên bản cân tổng khối lượng lệch với số trên phiếu xuất của bên bán, sổ tồn ghi theo số nào?* | Phiếu ghi 1.000 kg, cân được 992 kg. |
| 7.5-3 | Kết quả hàm lượng về sau 14 ngày, lúc đó lô đã nằm trong tồn. | *Khi kết quả hàm lượng về không đạt mà lô đã nhập kho, anh chị chuyển lô đó sang tồn lỗi bằng phiếu nào?* | |
| 7.5-4 | Nhập tạm không có bước. | *Dòng Nhập tạm trong sheet 7. Nhập kho được sửa thành Nhập mua khi có hóa đơn, hay ghi thêm dòng mới?* | |
| 7.5-5 | Nhập đổ thu / dư sau sản xuất NL/BTP chưa xây dựng. | *Hiện nay phần NL/BTP đổ thu hoặc dư sau sản xuất đang ghi ở tệp nào?* | |
| 7.5-6 | Một đơn thành phẩm nhận nhiều đợt (Drive Hóa đơn theo dõi số lượng lấy hóa đơn theo từng lần nhận). | *Đơn thành phẩm nhận làm nhiều đợt thì mỗi đợt lập một phiếu đề nghị nhập kho TP, hay gộp một phiếu khi đủ?* | Đơn 2.000 chai, NCC giao 1.200 rồi 800. |

#### B.6 Xuất vật tư theo đơn thành phẩm (QT08 F.1, F.2; QT09 G.1, G.2; QT06 A.4)

**Quy trình đã nói**

- **BTP:** ĐP NL/BTP chuyển trạng thái BTP trên Drive Dữ liệu BTP (*chưa đủ BTP* → *có BTP*), ghi xuất kho trên Drive Điều phối
  thành phẩm. Ngày NCC báo có hàng: lập phiếu đề nghị xuất kho BTP (+ LSX nếu làm ở nhà máy) gửi QLDL; QLDL gửi Kế toán bộ chứng từ
  (phiếu xuất BTP / VTBB, hóa đơn NCC, phiếu nhập TP).
- **VTBB không bán cho NCC:** ĐP VTBB chuyển trạng thái, **xuất kho tạm**; ngày NCC báo có hàng lập phiếu đề nghị xuất kho, gửi
  QLDL; cập nhật trạng thái xuất tạm.
- **VTBB có bán cho NCC:** phía Thuế xuất bán ngay sau khi duyệt đơn; ngày có hàng QLDL so số đã xuất với thực tế (thiếu thì xuất
  bổ sung; dư thì để cho đơn sau hoặc NCC xuất trả); phía Nội bộ lập phiếu xuất khi có thành phẩm; ngoài ngưỡng hao hụt thì NCC
  xuất trả.
- **Phiếu tổng của QLDL:** LSX TP + đề nghị nhập kho (mua mới từ NCC GC) + đề nghị xuất kho TP theo LSX + đề nghị chuyển kho, gửi Kế
  toán. Phiếu xuất NL/BTP, VTBB phải lập **trước hoặc cùng ngày** LSX.
- **Drive:** sheet *XUẤT KHO VTBB SX* nhập mã đơn thì thông tin đơn tự chạy sang, nhập mã BĐM thì tự trích VTBB.
- **Trạng thái dòng xuất (sheet 6.1 Xuất kho theo đơn hàng ĐP):** Xuất SX tạm · Xuất hoàn thành · Hủy đơn · Chưa đủ BTP · BTP NCC -
  không tồn kho · Đơn hàng đã trừ thực tế.
- **Người duyệt:** QLSX.

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.6-1 | Không nói mốc đổi từ Xuất SX tạm sang Xuất hoàn thành. | *Dòng xuất chuyển từ Xuất SX tạm sang Xuất hoàn thành vào lúc nào?* | Lúc NCC báo có hàng, lúc QLDL lập LSX, hay lúc kho Dr Xanh nhận đủ. |
| 7.6-2 | Hai trạng thái *Xuất hoàn thành* và *Đơn hàng đã trừ thực tế* chưa rõ khác nhau. | *Trạng thái Đơn hàng đã trừ thực tế khác Xuất hoàn thành ở điểm nào?* | |
| 7.6-3 | Số trừ khi hoàn thành: vòng 1 KHO-7.3 nói theo số TP thực nhận, nhưng QLDL lại so với số NCC đã dùng. | *Khi xuất hoàn thành, lượng vật tư trừ khỏi tồn là số thành phẩm thực nhận nhân định mức, hay số NCC báo đã dùng?* | Nhận 980 chai, NCC báo dùng 1.000 nhãn. |
| 7.6-4 | Đơn hủy khi dòng đang xuất tạm. | *Đơn bị hủy khi dòng xuất đang Xuất SX tạm thì vật tư được trả lại tồn ngay, hay chờ NCC xác nhận vật tư còn nguyên?* | |
| 7.6-5 | Ai đổi trạng thái *BTP NCC - không tồn kho*. | *Trạng thái BTP NCC - không tồn kho do ai chọn, ở bước nào?* | Đơn mà NCC tự chuẩn bị BTP. |

#### B.7 Đối chiếu tồn với nơi gia công và chốt số cuối tháng (QT06 A.6; QT08 G; QT09 H; QT14 dòng 27, 28)

**Quy trình đã nói**

- **Bắt đầu:** NCC GC tự gửi biên bản đối chiếu (trường hợp 1), hoặc không gửi thì hai bên thỏa thuận ngày đối chiếu hằng tháng
  (trường hợp 2). VTBB có hai cách: theo tháng, hoặc **theo từng đơn** (xác nhận qua tin nhắn, cộng dồn ra số tổng).
- **Các bước:** QLDL nhận danh sách tồn và phí lưu kho của NCC → chia cho ĐP NL/BTP, ĐP VTBB, ĐP TP (thành phẩm sau sản xuất), XLSC
  (hàng lỗi tại NCC) → mỗi bên đồng bộ mã công ty với mã NCC GC, so **Drive tồn kho, Misa Thuế, Misa Nội bộ** → lệch thì lập *Biên
  bản kiểm tra và giải trình* (nội bộ), rồi lập *Biên bản xác nhận tồn kho* → QLSX duyệt cả hai → gửi QLDL làm với NCC, giải trình
  và điều chỉnh → chốt số tổng qua mail / Zalo → NCC gửi biên bản chính thức, QLSX ký nháy (có giấy ủy quyền QLSX ký), trình ký nội
  bộ, mỗi bên giữ một bản. QLDL lập *Biên bản đối chiếu tồn kho (nội bộ)* trình QLSX. Bản gốc về Kế toán.
- **Công cụ:** Drive *9. ĐỐI CHIẾU TỒN KHO TẤT CẢ NCC*; sheet *ĐỐI CHIẾU NCC* ở Drive Xuất nhập tồn VTBB tự đối chiếu khi đã dán số
  của NCC; Drive Công nợ có sheet *2. Tồn kho NCC* (dán số NCC gửi) và *2.1 So sánh các lần gửi*.
- **Phí lưu kho:** chỉ ba nơi gia công có thu; mỗi nhóm điều phối kiểm phần mình, đề xuất cắt giảm, trả QLDL chi phí theo thương
  hiệu; QLDL thanh toán.
- **Mốc:** hằng tháng. Đối chiếu **công nợ** có hạn chót trước ngày 20 tháng kế tiếp; đối chiếu **tồn** không có hạn.
- **Lệch:** hao hụt trong hạn mức hợp đồng thì phiếu đưa vào chi phí; vượt hạn mức thì NCC đền hàng hoặc tiền (QT08 F.3).

**Chỗ hổng ERP cần biết**

| Mã | Chỗ hổng | Câu hỏi đề xuất | Ví dụ để hiểu |
|---|---|---|---|
| 7.7-1 | Không có ngày chốt số. | *Số tồn đem đối chiếu là số tại ngày nào: ngày cuối tháng, hay ngày nơi gia công gửi số?* | NCC gửi số ngày 05, hàng vẫn ra vào từ ngày 01 tới ngày 05. |
| 7.7-2 | Đối chiếu tồn không có hạn chót (công nợ thì có ngày 20). | *Biên bản xác nhận tồn kho của tháng trước phải ký xong trước ngày mấy?* | |
| 7.7-3 | Không nói so từng dòng theo khóa nào. | *Khi đối chiếu, anh chị so từng dòng theo mã + kho, theo mã + kho + thương hiệu, hay thêm cả số lô?* | NCC chỉ có một dòng tổng cho một mã, sổ mình chia ba thương hiệu. |
| 7.7-4 | Không có ngưỡng lệch phải lập biên bản giải trình. | *Lệch bao nhiêu thì phải lập Biên bản kiểm tra và giải trình: mọi mức lệch, hay có ngưỡng?* | Lệch 3 nhãn trên 20.000 nhãn. |
| 7.7-5 | Sau khi chốt, phần lệch ghi vào sổ bằng loại phiếu nào ngoài hao hụt chưa rõ. | *Khi hai bên chốt số mà phần lệch không phải hao hụt, anh chị ghi vào sổ bằng loại nhập / xuất nào?* | Đếm dư 50 chai so với sổ. |
| 7.7-6 | Ba nguồn so (Drive, Misa Thuế, Misa Nội bộ) mà vòng 1 chỉ nói *Misa là gốc*. | *Khi Drive, Misa Nội bộ và Misa Thuế ra ba số khác nhau, sửa nguồn nào trước?* | |
| 7.7-7 | Vòng 1 KHO-7.6 nói khóa sổ sau khi khớp, quy trình không có bước khóa. | *Sổ tồn khóa riêng từng nơi gia công khi nơi đó khớp, hay khóa chung cả tháng khi mọi nơi đã khớp?* | 14 nơi đã ký, 1 nơi còn đang giải trình. |
| 7.7-8 | Việc cử người đếm tại kho nơi gia công (vòng 1 KHO-4.6) không có trong quy trình. | *Kết quả đếm tại kho nơi gia công ghi vào biểu mẫu nào, ai ký?* | |

---

### C. Sự thật trong quy trình khác câu trả lời vòng 1

| # | Vòng 1 | Quy trình viết sẵn | Nguồn | Gợi ý |
|---|---|---|---|---|
| C1 | KHO-1.4: hàng lỗi là **một loại tồn trong cùng kho** (M4). | Quy tắc kho có hai tên: *KHO NCC_* và *KHO NCCXL _* (kho xử lý, không có địa chỉ). Xử lý hao hụt, hư hỏng thì *chuyển trạng thái sang kho hàng lỗi / chờ xử lý*, VTBB *chuyển hàng lỗi sang kho tạm*. | QT02 mục 3.7; QT08 F.3, F.4; QT09 G.3 | Nghiêng về có kho xử lý riêng trên giấy; hỏi lại M4 kèm hai trích dẫn này. |
| C2 | KHO-1.8: trạng thái xuất theo đơn là xuất tạm, xuất sản xuất, xuất hoàn thành hoặc hủy (M5). | Sheet 6.1 có sáu trạng thái: Xuất SX tạm, Xuất hoàn thành, Hủy đơn, Chưa đủ BTP, BTP NCC - không tồn kho, Đơn hàng đã trừ thực tế. Không có *chưa xuất* lẫn *xuất sản xuất* riêng. | TĐ Drive Xuất nhập tồn NL/BTP › 6.1 | Dùng danh sách sheet 6.1 làm gốc cho câu 7.6. |
| C3 | KHO-6.2: giá tồn NL/BTP là *trung bình cộng* (M7). | Drive 1 sheet 6.1: *giá bình quân gia quyền liên hoàn*. | TĐ Drive 1 › 6.1 Giá tồn kho NL/BTP | M7 có thể đóng: bình quân gia quyền liên hoàn. Chỉ cần xác nhận một dòng. |
| C4 | SP-6.4: hao hụt **không** cộng vào giá vốn. | Giá BTP = NL + phí phối + **hao hụt NL khi phối (nếu có)** + phí khác. | QT08 J.2 | Hỏi lại: hao hụt khi phối có vào giá BTP không. |
| C5 | SP-6.5: sẽ thống nhất một giá vốn chung (M3). | Phiếu duyệt giá theo đơn có ba mức (nội bộ, tính thuế, KD bán); hai biểu mẫu GVSX và GVKD riêng. | QT04 bước 2.7; QT14 dòng 29 đến 31 | Không hẳn mâu thuẫn (vòng 1 nói *sắp tới*); dùng làm nền cho câu 4.1 viết lại. |
| C6 | SP-8-3, SP-7.8: QLSX duyệt mã. | Mã do Thu mua khai (NL, BTPR, BTPNK, chi phí nhập khẩu) trình **QL Thu mua** duyệt; chỉ các mã do Sản xuất khai mới trình QLSX. | QT02 bước 2.2 | Phân hệ Sản phẩm cần hai người duyệt theo nhóm mã. |
| C7 | SP-4.3: khai VTBB trước rồi khai thành phẩm. | Mã nhãn, hộp, nhãn dán thùng lấy 4 số cuối của mã HH, tức mã HH phải có số trước. | QT02 mục 3.3.1, 3.3.6, 3.3.11 | Câu 7.1-6. |
| C8 | KH-3.7: mã tạo trên phần mềm trước rồi mới tạo Misa (M1). | Thứ tự đang chạy: duyệt nội bộ → Kế toán tạo trên Misa → **chép từ Misa vào Drive**. Drive là bản chép của Misa, không phải gốc. | QT02 bước 2.3 đến 2.5 | Không trái hẳn với KH-3.7 (duyệt nội bộ vẫn đi trước), nhưng cần câu 7.1-4 để biết bên nào là gốc của tên. |
| C9 | KHO-7.4: Điều phối lập phiếu, QLSX duyệt. KHO-8-6: Trưởng nhóm Điều phối duyệt phiếu phối, điều chuyển nếu có người. | QT14 ghi nơi duyệt của **mọi** phiếu NL/BTP/VTBB là Trưởng nhóm Điều phối; lệnh sản xuất, phiếu xuất bán TP, nhập kho công nợ NCC do QLDL duyệt; bảng bước QT08, QT09 vẫn ghi QLSX. | QT14 dòng 3 đến 28 | Câu 5.4 và 7.3-2. |
| C10 | KHO-4.9: vật tư dư sau đơn **để lại nơi gia công**. | VTBB dư: phía Thuế QLDL yêu cầu NCC **xuất bán lại** và lập phiếu nhập; VTBB đã bán cho NCC mà dư thì để cho đơn sau **hoặc** NCC xuất trả. | QT09 F.3, G.2 | Hàng nằm yên ở nơi gia công nhưng sổ Thuế vẫn có nhập lại; ERP cần cả hai chiều. |
| C11 | KHO-4.6, KH-4-8: đối chiếu 1 lần mỗi tháng. | VTBB có thêm cách đối chiếu **theo từng đơn**. | QT09 H.1.2 | Thêm một dòng hỏi: nơi nào đối chiếu theo đơn. |
| C12 | KHO-3.4: khi lệch số thì *Misa là gốc*. | Đối chiếu so ba nguồn: Drive, **Misa Thuế** và **Misa Nội bộ**. Có hai Misa. | QT08 G.1; QT09 H.1.1 | Câu 7.7-6. |
| C13 | KHO-7.3: vật tư trừ theo số thành phẩm thực nhận. | VTBB có bán cho NCC: phía Thuế xuất bán ngay khi duyệt đơn, trước khi có thành phẩm. | QT09 G.2 | Chỉ khác ở sổ Thuế; câu 7.6-3. |

Ghi chú thêm (ngoài phạm vi mục 1, 6, nhưng tình cờ thấy):

- Câu 6.1 (nhập tạm) và 6.5 (tồn tạm): quy trình chỉ có tên loại *Nhập tạm*, *Xuất SX tạm*, không có bước. Câu 7.5-4 chạm cùng chỗ;
  agent lo mục 6 nên tránh hỏi trùng.
- Câu 6.3 (số lô): quy trình chỉ nhắc *số lô* ở xử lý hư hỏng (QT08 F.4) và *lô liên quan* khi lưu dữ liệu sự cố (QT11 bước 4.4).
- Câu 1.4 (ô bắt buộc lúc khai): QT02 mục 1 đã liệt kê *thông tin cần có để khai* cho BTPM (tên pháp lý, thành phần, hàm lượng, đơn
  vị hàm lượng, dòng, dạng, màu), HH (thương hiệu, khách hàng, nhãn hiệu, quy cách sản phẩm, quy cách thùng), NCC / kho (tên, mã số
  thuế, địa chỉ, tên trên Misa).
- Sheet *Data VTBB*, *DS Nguyên liệu* (thông số kỹ thuật) ở Drive Data đầu vào SX đang **Chưa bắt đầu** theo bảng tiến độ; câu 1.2,
  1.5 có thể chưa có chỗ ghi thật.

## B. Theo dữ liệu trong sheet

| Bản | Ngày | Phạm vi | Trạng thái |
|---|---|---|---|
| 1 | 07/12/2026 | Câu 1.1–1.6, 2.1–2.16, 3.1–3.4, 5.1–5.4, 6.1–6.6, 7.7 của `04-cau-hoi-vong-2.md` | Nháp, chỉ đọc, chưa sửa tệp nào |

**Nguồn đã đọc** (chỉ đọc cấu trúc cột, giá trị đơn vị, trạng thái; không chép dòng dữ liệu):

- Tệp tải về: `4. XUẤT NHẬP TỒN - VTBB.xlsx` (gọi tắt **VTBB**), `Bản sao của 3. XUẤT NHẬP TỒN NL, BTP.xlsx` (**NLBTP**),
  `QUẢN LÝ NHÃN MÁC IDA GROUP.xlsx` (**NHÃN**).
- Drive (đọc được, quyền chỉ xem, không sửa gì): **DRIVE ĐẦU VÀO SX 11.09.2026 (chốt)** (lối tắt `1YtC…` trỏ sang bảng
  tính `1r2cd…`; gọi tắt **ĐẦU VÀO**), **7. Đối chiếu tồn kho** (`1yn-…`, gọi tắt **ĐỐI CHIẾU**), **BIÊN BẢN XÁC NHẬN TỒN
  KHO CÁC NCC GC** (`11Yxx…`, gọi tắt **BIÊN BẢN**). Tệp VTBB trên Drive (`1z0UA…`) chỉ xem siêu dữ liệu (sửa lần cuối
  04/12/2026), nội dung dùng bản tải về.
- Giới hạn: BIÊN BẢN chỉ thấy phần đầu (tiêu đề, bên thuê / bên gia công); phần bảng mặt hàng và chữ ký không hiện trong
  bản trích. Tệp BDM thành phẩm (`1Q39…`) và thư mục QUY TRÌNH (`1QAPn…`) không lấy được nội dung qua công cụ Drive
  (tìm theo thư mục cha trả rỗng), nên chưa xác định có bản quy trình mới hơn 09/07 hay không.

**Tổng hợp đề xuất (37 câu trong phạm vi):** Gạch 1 · Giữ 11 · Viết lại hẹp hơn 25.

---

### A. Bảng từng câu

| Mã câu | Mức đã có đáp án | Đáp án tìm thấy | Nguồn (tệp › sheet › cột) | Đề xuất |
|---|---|---|---|---|
| 1.1 | Một phần | Thông tin mã HH rải ở: danh sách nhãn tổng (mã, tên, tên pháp lý, quy cách SP, quy cách thùng, ĐVT, tình trạng in), sheet pháp lý (trạng thái kinh doanh), định mức VTBB theo HH, tồn kho TP. Sheet *Data HH* trên ĐẦU VÀO mới chỉ có 4 cột và gần như trống. | NHÃN › DANH SÁCH TỔNG › Mã HH, QUY CÁCH SẢN PHẨM, QUY CÁCH THÙNG, ĐVT chính, TÌNH TRẠNG SP; VTBB › DATA 1 › khối pháp lý (Trạng thái); VTBB › BDM VTBB; ĐẦU VÀO › Data HH | **Viết lại:** *Sheet Data HH trên Drive đầu vào hiện chỉ có Mã, Tên, Tên pháp lý. Quy cách SP, quy cách thùng, ĐVT của mã HH sẽ lấy từ sheet nào làm gốc? Ví dụ: lấy ở DANH SÁCH TỔNG của tệp nhãn mác, hay chép sang Data HH.* |
| 1.2 | Một phần | Mã VTBB có ở: Data VTBB / KHAI BÁO VTBB (phân loại, chất liệu, tên, ĐVT, thông số), danh mục chai / túi nhãn / thùng của tệp nhãn, bảng đồng bộ mã DEGO với mã NCC, sheet thu mua (MOQ, thời gian mua), THÔNG TIN (Min, MOQ, hao hụt), TỒN KHO. | ĐẦU VÀO › Data VTBB, Data thu mua, Data đồng bộ NCC GC; VTBB › KHAI BÁO VTBB, THÔNG TIN, TỒN KHO; NHÃN › DM CHAI, DM TÚINHÃN, DM THÙNG | **Viết lại:** *Danh mục chai, túi nhãn, thùng trong tệp nhãn mác và sheet Data VTBB trên Drive đầu vào có còn dùng song song không? Nếu có, sheet nào là gốc khi thêm mã mới?* |
| 1.3 | Một phần | Mục lục ĐẦU VÀO đã chốt mỗi phòng giữ một sheet dữ liệu: Admin, Thu mua, ĐP NL/BTP, ĐP VTBB, QLDL, Thiết kế (HH), ĐP TP; sửa phải ghi lịch sử ở Drive riêng của phòng. Chưa nói khi hai sheet ghi khác nhau thì tin bên nào. | ĐẦU VÀO › Mục lục (cột phụ trách, ghi chú lịch sử chỉnh sửa) | **Viết lại:** *Khi tên VTBB trên Misa khác tên ở Data VTBB thì sửa bên nào cho khớp? Ví dụ: Misa ghi tên hóa đơn, Data VTBB ghi tên nội bộ.* |
| 1.4 | Một phần | Data VTBB có hàng ghi nguồn mỗi cột: Nhập tay / Công thức / Click chọn / Lấy từ Misa. Đơn điều phối có hàng Bắt buộc / Không bắt buộc. Trong thực tế các cột thông số chai, nắp (hình dạng, kích thước, trọng lượng, cổ, màu) gần như để trống; chỉ mã, tên, ĐVT, phân loại có đủ. | ĐẦU VÀO › Data VTBB (hàng 2–5); VTBB › KHAI BÁO VTBB (tỉ lệ điền theo cột); VTBB › ĐIỀU PHỐI | **Viết lại:** *Các cột thông số chai, nắp (hình dạng, kích thước, trọng lượng, cổ chai, màu) hiện gần như trống. Khi khai mã VTBB mới trên phần mềm, cột nào bắt buộc ngay, cột nào cho phép để trống? Ví dụ: bắt buộc chất liệu và dung tích, cho trống màu.* |
| 1.5 | Một phần | Quy tắc đặt mã đã ghi công thức tên: chai = chất liệu + thể tích + khối lượng + màu; nắp = chất liệu + hình dáng + khối lượng + màu; thùng = quy cách SP x quy cách thùng + kích thước + màu; nhãn / túi = N + chất liệu + 4 số. Các thuộc tính trong tên là thuộc tính phân biệt mã. | NHÃN › QUY TẮC ĐẶT MÃ (bản cập nhật 31/03/2026) | **Viết lại:** *Hai chai giống hệt nhau chỉ khác màu, hoặc chỉ khác nhà cung cấp, có phải hai mã khác nhau không? Ví dụ: chai PET 500 ml trắng và nâu.* |
| 1.6 | Không | Không có sheet nào tách thông tin dùng chung của một sản phẩm cha với thông tin riêng từng quy cách; mỗi mã HH là một dòng độc lập. | NHÃN › DANH SÁCH TỔNG | **Giữ** |
| 2.1 | Có | Danh sách ĐVT nằm ở sheet Admin, 18 giá trị, Admin giữ; luật viết: viết hoa chữ cái đầu. | ĐẦU VÀO › Nháp chung (dòng ĐVT), Admin › cột Đơn vị tính; Mục lục (Admin phụ trách) | **Gạch** (nếu cần, gộp một ý vào câu 2.5: ai duyệt thêm đơn vị mới) |
| 2.2 | Một phần | VTBB đếm theo Cái (toàn bộ). HH đếm theo Chai, Túi/Gói, Can, Xô, Lon, Bao. NL/BTP lẫn cả Kg và Lít trong cùng sheet nhập kho và tồn. | VTBB › TỒN KHO › ĐVT; NHÃN › DANH SÁCH TỔNG › ĐVT chính; NLBTP › Nhập kho NLBTP, 8. Tồn kho chi tiết SX › ĐVT | **Viết lại:** *Nguyên liệu và bán thành phẩm đang ghi tồn lúc bằng Kg, lúc bằng Lít. Quy tắc chọn là gì? Ví dụ: dạng lỏng ghi Lít, dạng bột ghi Kg, hay theo đơn vị trên hóa đơn.* |
| 2.3 | Không | Không có cột hay ghi chú nào về số lẻ / làm tròn. | (không thấy) | **Giữ** |
| 2.4 | Một phần | Dung tích ghi lẫn ml / lít / L / kg / gr; trọng lượng lẫn g / gr / kg; kích thước nhãn, thùng ghi cm. Có ô kích thước thùng ghi lẫn gr, ml. | NHÃN › DM CHAI › Dung tích, Trọng lượng; DANH SÁCH TỔNG › QUY CÁCH SẢN PHẨM, KT NHÃN, KT THÙNG | **Viết lại:** *Dung tích chai đang ghi lẫn ml, lít, L, kg, gr. Trên phần mềm có thống nhất về một đơn vị cho từng thông số không? Ví dụ: dung tích luôn ml, khối lượng luôn g, kích thước luôn cm.* |
| 2.5 | Một phần | ĐVT của VTBB ghi "Lấy từ Misa", sheet Data VTBB do ĐP VTBB giữ; Data NL/BTP do ĐP NL/BTP giữ; Data HH do Thiết kế nhập tay. Chưa rõ ai xác nhận đơn vị cho mã HH. | ĐẦU VÀO › Data VTBB (hàng nguồn cột), Mục lục | **Viết lại:** *Mã HH thiếu đơn vị tính thì ai xác nhận: Thiết kế (người tạo mã) hay Điều phối TP? Ai duyệt khi cần thêm một đơn vị mới vào danh sách Admin?* |
| 2.6 | Không | Không có cột hệ số đổi ở bất kỳ sheet danh mục nào; chỉ có quy cách thùng (số SP / thùng) và cột quy đổi trong sheet xuất theo đơn TP. | NHÃN › DANH SÁCH TỔNG › QUY CÁCH THÙNG; NLBTP › 6.1 Xuất kho theo ĐH TP | **Giữ** |
| 2.7 | Không | Quy cách thùng ghi một số trên mỗi mã HH; chưa thấy chỗ nào cho thấy số này đổi theo NCC. | NHÃN › DANH SÁCH TỔNG › QUY CÁCH THÙNG | **Giữ** |
| 2.8 | Không | Sheet không nói gì về khai nhiều đơn vị trên Misa. | (không thấy) | **Giữ** (câu cho Kế toán) |
| 2.9 | Không | Phiếu nhập kho chỉ có một cột ĐVT và một cột lượng nhập; không có cột đơn vị NCC. Cột giá ghi gồm VAT và vận chuyển. | VTBB › NHẬP KHO VTBB › ĐVT, Lượng nhập, Giá | **Giữ** |
| 2.10 | Không | Không có cột chênh lệch giữa số đếm và số tính theo hệ số. | (không thấy) | **Giữ** |
| 2.11 | Một phần | Có cột tỷ trọng BTP sau phối (ghi nguồn lab / NCC) và cột tỷ trọng trong sheet xuất theo đơn TP để đổi lít sang kg. | NLBTP › 3.BDM BTP › Tỷ trọng của BTP sau phối; 6.1 Xuất kho theo ĐH TP › Tỷ trọng, Tổng KG/LIT | **Viết lại:** *Tỷ trọng dùng đổi Lít sang Kg lấy từ phiếu kiểm nghiệm của lab hay số NCC báo? Khi đổi lô nguyên liệu thì có cập nhật lại tỷ trọng không?* |
| 2.12 | Một phần | Lượng ruột = quy cách SP x số lượng TP x tỷ trọng (sheet 6.1). Lượng VTBB = định mức x số TP (sheet xuất VTBB SX). Có sheet hao hụt % theo NCC GC, nhưng công thức xuất chưa thấy cộng hao hụt. | NLBTP › 6.1 › Quy cách, Quy cách quy đổi, Tổng BTP theo DVT, Tổng KG/LIT; VTBB › XUẤT KHO VTBB SX › Định mức, Tổng cần xuất; VTBB › THÔNG TIN › % hao hụt | **Viết lại:** *Khi tính lượng VTBB và ruột cần gửi đi, anh chị có cộng thêm % hao hụt của nơi gia công không? Cộng ở bước nào? Ví dụ: đơn 1000 chai, hao hụt nhãn 2% thì gửi 1020 nhãn.* |
| 2.13 | Một phần | Định mức VTBB ghi theo Cái trên mỗi đơn vị TP; định mức BTP ghi lượng NL (kg) trên 1000 kg BTP. Tiêu đề định mức BTP có ghi chú chưa có ĐVT tính BTP. | VTBB › BDM VTBB › ĐVT VTBB, Định mức/TP; NLBTP › 3.BDM BTP › Lượng NL (kg)/1000kg | **Viết lại:** *Định mức BTP đang ghi kg nguyên liệu trên 1000 kg BTP. Khi BTP tồn kho ghi bằng Lít thì ai đổi sang Kg, dùng tỷ trọng nào?* |
| 2.14 | Một phần | Bảng đồng bộ mã DEGO với mã NCC (gần 1700 dòng) không có cột hệ số đổi. Tồn NCC gửi về ghi theo đơn vị của NCC (ví dụ lit). | ĐẦU VÀO › Data đồng bộ NCC GC; ĐỐI CHIẾU › Tồn kho từ NCC GC › DVT | **Viết lại:** *Bảng đồng bộ mã với nơi gia công chưa có cột hệ số đổi. Khi nơi gia công báo tồn theo thùng hoặc lít còn mình ghi theo cái hoặc kg, ai đổi số trước khi đối chiếu?* |
| 2.15 | Không | Không có lịch sử hệ số. | (không thấy) | **Giữ** |
| 2.16 | Không | Sheet tồn VTBB chỉ một đơn vị; danh sách nhãn cũ có tồn lẻ và tồn thùng song song. | VTBB › TỒN KHO; NHÃN › DANH SÁCH TỔNG › tồn lẻ / tồn thùng | **Giữ** (có thể thêm ví dụ: tồn nhãn vừa theo cái vừa theo thùng) |
| 3.1 | Một phần | Pháp lý có 5 giá trị: Đang KD, Chưa KD, Ngưng KD, Ngưng sử dụng, Cập nhật khi có nhu cầu. VTBB có cột ghi chú Ngưng sử dụng + Ngày áp dụng. Tình trạng SP trong danh sách nhãn là chữ tự do (đã in, chưa in, tạm ngưng, ngưng KD, mua thành phẩm). Giá vốn BTP có 4 trạng thái áp dụng. | VTBB › DATA 1 › Trạng thái pháp lý, Ghi chú, Ngày áp dụng; NHÃN › DANH SÁCH TỔNG › TÌNH TRẠNG SP; ĐẦU VÀO › Nháp chung (giá vốn) | **Viết lại:** *Mã ở trạng thái nào thì không được đặt đơn gia công mới? Ví dụ: Chưa KD, Ngưng KD, Ngưng sử dụng, tạm ngưng. Ai đổi trạng thái này?* |
| 3.2 | Một phần | Có 12 trạng thái sự cố (Nghi ngờ lỗi, Chờ phương án, Chờ tiêu hủy... và các kết cục Hoàn thành) và sheet yêu cầu xử lý lại đơn có cột Phương án, Tiến độ. | NLBTP › Data 1 (mới) › Trạng thái sự cố; ĐẦU VÀO › Admin › Trạng thái sự cố; VTBB › YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG | **Viết lại:** *Khi một mã đang ở trạng thái sự cố (ví dụ Chờ phương án), có chặn tạo đơn gia công mới cho mã đó không? Ai bỏ chặn?* |
| 3.3 | Một phần | Có dấu vết xử lý: tồn cọc nhãn (hủy nhãn, thanh lý), thùng ghi hết tồn thì hủy quy cách, xuất ngoài có loại xử lý lỗi và hao hụt / đổ bỏ. | ĐẦU VÀO › Data NCC GC (cọc nhãn); NHÃN › DM THÙNG › Tình Trạng; ĐẦU VÀO › Admin › Xuất ngoài | **Viết lại:** *VTBB ngưng dùng còn tồn thì xử lý theo cách nào: dùng hết rồi mới ngưng, hủy, hay thanh lý? Ai ký quyết định hủy?* |
| 3.4 | Không | Không có dấu vết xóa mã. | (không thấy) | **Giữ** |
| 5.1 | Một phần | Luật đã chốt: mỗi NCC GC chỉ có 2 kho, kho mang tên NCC và kho XL + tên viết tắt; thông tin kho gồm tên, mã, thủ kho, địa chỉ, pháp lý kho; Admin nhập. Danh sách kho có 9 kho XL đánh dấu bổ sung sau. | ĐẦU VÀO › Nháp chung (luật kho), Admin › danh sách kho; VTBB › DATA 1 › Tên kho, Mã kho, Người nhận, Địa chỉ | **Viết lại:** *Kho của nơi gia công mới do Admin tạo theo luật hai kho. Ai duyệt trước khi kho được dùng, và cần ký hợp đồng gia công xong mới tạo kho không?* |
| 5.2 | Một phần | Có sẵn mẫu phiếu đề nghị xuất bán nội bộ (kho xuất, kho nhận), phiếu yêu cầu xuất hóa đơn, phiếu đề nghị chuyển kho; loại xuất ngoài có Xuất bán. | VTBB › các sheet phiếu mẫu; ĐẦU VÀO › Admin › Xuất ngoài | **Viết lại:** *Chuyển hàng giữa hai công ty nội bộ có luôn phải xuất hóa đơn bán nội bộ không, hay chỉ khi khác pháp nhân thuế? Ai lập phiếu yêu cầu xuất hóa đơn?* |
| 5.3 | Một phần | Có biên bản kiểm kê tồn tại đơn vị gia công (mỗi NCC một sheet) và cột ngày kiểm tồn tại NCC; chưa thấy kiểm kê kho riêng của Dego. | BIÊN BẢN › tiêu đề; VTBB › ĐỐI CHIẾU CÁC LẦN › Ngày kiểm tồn tại NCC | **Viết lại:** *Ngoài kiểm kê tại nơi gia công, kho của Dego có kiểm kê định kỳ không? Bao lâu một lần, ai đếm?* |
| 5.4 | Một phần | Phiếu chuyển kho có ô Trưởng bộ phận ký; lệnh sản xuất BTP có ô Giám đốc ký; điều phối NL/BTP có cột duyệt của nhiều phòng. | VTBB › Phiếu đề nghị chuyển kho; NLBTP › 5.2 Điều phối ĐH NLBTP | **Viết lại:** *Khi QLSX vắng thì ai duyệt phiếu kho thay? Phiếu nào cần thêm Giám đốc ký?* |
| 6.1 | Một phần | Có loại nhập Nhập tạm (định nghĩa: chưa kiểm duyệt, nhập tạm đợi xử lý) và cột Nhập (Tạm), Tồn (Tạm) riêng. Phiếu nhập VTBB ghi bắt buộc có mã đơn Misa. | ĐẦU VÀO › Admin › Nhập; VTBB › NHẬP KHO VTBB (ghi chú hàng 1), TỒN KHO › Nhập (tạm), Tồn (tạm) | **Viết lại:** *Hàng nhập tạm khi có hóa đơn thì làm phiếu chuyển từ tạm sang thực tế, hay sửa lại dòng nhập tạm cũ? Ai làm?* |
| 6.2 | Có / Một phần | Hàng lỗi ghi theo hai cách cùng lúc: cột Nhập lỗi, Xuất lỗi, Tồn lỗi trên cùng dòng mã; và sổ di chuyển hàng lỗi có kho dạng tên NCC + lỗi, tên NCC + sử dụng, cùng trạng thái từ / đến. Danh sách kho Admin lại có kho XL riêng. | VTBB › TỒN KHO › cột lỗi; VTBB › LỊCH SỬ TỪ SỰ CỐ › Kho xuất, Kho nhập, Trạng thái; ĐẦU VÀO › Admin › kho XL | **Viết lại:** *Hàng lỗi trên phần mềm sẽ ghi vào kho XL riêng (như danh sách kho Admin) hay là cột tồn lỗi trong cùng kho (như sheet tồn VTBB)? Hai cách đang dùng song song.* |
| 6.3 | Có / Một phần | Có cột Số lô, NSX, HSD (và HSD còn lại ở điều phối) trong nhập kho, xuất kho, tồn kho NL/BTP. Thực tế số lô điền rất ít (khoảng 4 trên 111 dòng nhập), NSX và HSD gần như trống. VTBB không có lô. | NLBTP › Nhập kho NLBTP, 6. Xuất kho ngoài SX, 8. Tồn kho chi tiết SX, 5.2 › Số lô, NSX, HSD | **Viết lại:** *Cột số lô, NSX, HSD đã có nhưng hầu như để trống. Số lô lấy từ phiếu kiểm nghiệm (COA) của NCC hay do Dego tự đặt? Vì sao hiện ít điền?* |
| 6.4 | Không | Sheet xuất theo đơn TP có cột số lô NL/BTP nhưng chưa có liên kết lô TP với lô NL. | NLBTP › 6.1 › Số lô NL/BTP | **Giữ** |
| 6.5 | Một phần | Tồn có thể SX tách riêng khỏi Tồn tạm + chưa xuất; Admin định nghĩa ba loại tồn. Chưa ghi trường hợp nào cộng tồn tạm. | VTBB › TỒN KHO › Tồn (có thể SX), Tồn (tạm); ĐẦU VÀO › Admin › Tồn | **Viết lại:** *Tồn tạm được tính vào tồn có thể SX trong trường hợp nào? Ví dụ: hàng đã về đủ, chỉ chờ hóa đơn.* |
| 6.6 | Một phần | Sổ kho đang mở kỳ từ 01/06/2026 bằng các dòng Nhập đầu kỳ (VTBB khoảng 2200 dòng, NL/BTP khoảng 90 dòng, có cả đầu kỳ lỗi). | VTBB › NHẬP KHO VTBB › Phân loại = Nhập đầu kỳ; VTBB › TỒN KHO THEO KỲ; NLBTP › Nhập kho NLBTP | **Viết lại:** *Sheet đang lấy tồn đầu kỳ từ 01/06/2026. Khi chuyển sang phần mềm, lấy số chốt cuối tháng nào làm đầu kỳ, sau lần đối chiếu với nơi gia công nào?* |
| 7.7 | Một phần | Tệp ĐỐI CHIẾU có mục lục ba luồng (nhận tồn từ NCC GC, đối chiếu VTBB, đối chiếu BTP), bảng so phát sinh và tồn NCC với hệ thống, cột chênh lệch, Kết luận khớp / lệch, sheet so các lần, sheet lịch sử có Hướng điều chỉnh, Nguyên nhân, Trạng thái xử lý. Có mẫu biên bản xác nhận tồn mỗi NCC. Không có cột ngưỡng lệch; chưa thấy phần ký của biên bản. Sau đối chiếu có khóa sổ (vòng 1 KHO-7.6). | ĐỐI CHIẾU › Mục lục, Đối chiếu tồn kho VTBB / BTP / TP / hàng lỗi, Lịch sử đối chiếu; BIÊN BẢN; VTBB › ĐỐI CHIẾU NCC | **Viết lại:** chỉ giữ ý d, e và thêm hai ý hẹp: *(1) Lệch bao nhiêu thì chấp nhận, bao nhiêu thì phải tìm nguyên nhân? Ví dụ: lệch dưới 1% hoặc dưới 10 cái. (2) Biên bản xác nhận tồn do ai bên Dego và ai bên nơi gia công ký?* Ý a, b, c đã có trong mục lục tệp đối chiếu. |

---

### B. Cột chính của từng sheet đã đọc

Không chép dòng dữ liệu; nghĩa cột là đoán từ tên cột và ghi chú tiêu đề.

#### B.1 VTBB (`4. XUẤT NHẬP TỒN - VTBB.xlsx`)

| Sheet | Cột chính | Nghĩa đoán |
|---|---|---|
| DATA 1 | Tên kho, Mã kho, Người nhận, Địa chỉ, Định nghĩa · Trạng thái pháp lý · danh sách loại Nhập / Xuất ngoài / Tồn / Xuất theo đơn · NCC GC, phí lưu kho, ĐVT phí · Đơn vị tính · % hao hụt · NL (CAS) · dạng BTP · bảng mã DEGO với mã NCC · Phân loại VTBB, thời gian mua, Ghi chú ngưng dùng, Ngày áp dụng · Mã VTBB, Tên, ĐVT, số ngày SX, MOQ · Mã HH, Tên, Tên pháp lý, DVT | Sheet danh mục cũ gộp nhiều bảng con đặt cạnh nhau |
| DATA 2 | Mã VTBB, Tên, ĐVT | Danh sách VTBB rút gọn |
| DATA MỚI | như DATA 1 | Bản danh mục mới, khớp sheet Admin trên Drive |
| ĐIỀU PHỐI | thông tin đơn, các hàng Bắt buộc / Không bắt buộc, trạng thái đơn | Điều phối đơn gia công |
| YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG | đơn, Phương án, Tiến độ | Yêu cầu làm lại đơn lỗi |
| LỊCH SỬ TỪ SỰ CỐ | Kho xuất, Kho nhập, ĐVT, Trạng thái từ, Trạng thái đến, Phân loại nhóm lỗi | Sổ di chuyển hàng lỗi giữa kho lỗi, kho sử dụng, phát sinh, tiêu hủy |
| KHAI BÁO VTBB | khối chai / nắp / xô / can: Phân loại, Chất liệu, Mã, Tên, ĐVT, Tên viết tắt, Hình, NCC tham khảo, Hình dạng, Kích thước, Trọng lượng, Cổ chai, Màu, Nhận diện riêng, KT nhãn phù hợp · khối túi / nhãn: Khách hàng / Thương hiệu, KT nhãn gồm mép, NCC GC, Mã HH, Tên pháp lý, Thể tích, Tên hóa đơn · khối thùng: KT phủ bì, KT lọt lòng, Trọng lượng, Số lớp, Cán màng, Màu | Khai thông số VTBB (cột thông số phần lớn trống) |
| BDM VTBB | Mã BDM, ĐVT TP, Trọng lượng TP, SL TP / hộp, SL TP / thùng, Bên cấp (DEGO / NCC), Nhóm, Mã VTBB, ĐVT VTBB, Định mức / TP, Người duyệt, Ngày duyệt | Định mức VTBB cho một đơn vị TP |
| NHẬP KHO VTBB | Ngày, Phân loại nhập, Tên kho, Thương hiệu, Mã VTBB, Tên, ĐVT, Lượng nhập, Mã ĐMH Misa, Đơn vị nhận HĐ, Số HĐ, Tên HĐ, Ghi chú, Ảnh phiếu, Mã đơn KD, Giá (gồm VAT và vận chuyển), NCC, Ngày thu mua, Người yêu cầu, Mã nối, Tài xế, Số xe | Sổ nhập kho |
| XUẤT KHO VTBB SX | Phân loại (xuất SX tạm...), Kho, Mã đơn TP, NCC, Mã HH, ĐVT, SL KD đặt, SL đặt NCC, BDM, Định mức, Tổng cần xuất, SL ĐP chốt, TP lần 1–3, SL xuất lần 1–3, SL đang xuất tạm, Cảnh báo âm | Xuất VTBB theo đơn TP, xuất nhiều lần |
| XUẤT KHO VTBB NGOÀI SX | Ngày, Phân loại, Kho, Thương hiệu, Mã, Tên, ĐVT, Lượng, Số HĐ, Ghi chú, Ảnh, Mã phiếu | Xuất ngoài đơn |
| TỒN KHO | Kho, Thương hiệu, Mã, Tên, ĐVT · Đầu kỳ (sử dụng được / lỗi) · Nhập (thực tế / tạm / lỗi) · Xuất (thực tế / tạm + chưa xuất / lỗi) · Tồn (tạm / có thể SX / lỗi) · Ngày nhập, xuất, GD cuối · Cảnh báo, Min, MOQ, Trạng thái Min/MOQ · Số ngày tồn, Giá trị tồn, Kho chuẩn hóa | Tồn tổng theo kho và mã; ghi chú tồn thực tế và tồn lỗi đều tính phí lưu kho |
| TỒN KHO THEO KỲ | giao dịch, tồn chạy TT / Tạm / Lỗi, cảnh báo âm | Sổ tồn chạy theo từng giao dịch |
| TỒN KHO MẪU | dòng kho, dòng kho lỗi tách riêng | Mẫu trình bày tồn, kho lỗi là một dòng kho riêng |
| THÔNG TIN | Min, MOQ, % hao hụt theo NCC | Ngưỡng tồn và hao hụt |
| DỮ LIỆU NCC | Mã NCC, Tên NCC, ĐVT (ghi chú Cái / Thùng...), số lượng | Số nơi gia công gửi về |
| ĐỐI CHIẾU NCC | Phát sinh NCC, Phát sinh hệ thống, Chênh lệch, Tồn NCC, Tồn hệ thống, Chênh lệch, Kết luận | Đối chiếu một kỳ |
| ĐỐI CHIẾU CÁC LẦN | Tồn cuối, Dư cuối, Ngày kiểm tồn tại NCC, Số lần gửi, Lần trước, Chênh lệch | So các lần đối chiếu |
| LỊCH SỬ ĐỐI CHIẾU | như trên + Hướng điều chỉnh NCC GC, Nguyên nhân, Trạng thái xử lý chênh lệch | Theo dõi xử lý lệch |
| Phiếu mẫu (đề nghị mua, xuất HĐ, xuất bán nội bộ, xuất kho, nhập kho, chuyển kho, đưa vào chi phí, BDM VTBB TP) | Phân loại, Kho xuất, Kho nhập, dòng mặt hàng, ô ký Trưởng bộ phận | Mẫu in phiếu |

#### B.2 NLBTP (`Bản sao của 3. XUẤT NHẬP TỒN NL, BTP.xlsx`)

| Sheet | Cột chính | Nghĩa đoán |
|---|---|---|
| QUẢN LÝ NHÃN MÁC | như DANH SÁCH TỔNG của NHÃN | Bản chép danh sách mã HH |
| Data 1 (mới) | danh mục như Admin + Trạng thái sự cố (12 giá trị) | Danh mục dùng chung |
| Điều Phối (mới) | đơn, Trạng thái đơn (18 giá trị) | Điều phối đơn NL/BTP |
| 3.BDM BTP | Mã BTP, Mã NL, Lượng NL (kg) / 1000 kg, Tỷ trọng BTP sau phối | Công thức phối BTP |
| 3.1, 3.2 Khảo sát giá | Lượng BTP cần phối (lít / kg), ĐVT, giá khảo sát | Khảo sát giá NL |
| 4. DS PHỐI BTP | lệnh phối | Danh sách lệnh phối |
| 5.2 Điều phối ĐH NLBTP | ĐVT (Ml / Gr), Số lô, NSX, HSD, HSD còn lại, cột duyệt các phòng | Điều phối NL/BTP theo đơn |
| 6. Xuất kho ngoài SX | Phân loại (xuất khác, NL phối BTP, chuyển kho, mẫu thử, xử lý hàng lỗi), ĐVT, Lượng (Kg / Lít) + gram / ml, Số lô, NSX, HSD, CAS, Trạng thái chứng từ (Đã gửi / Chưa gửi), Trạng thái (Hoàn thành / Đã gửi lệnh phối chờ nhập kho / Chốt chuyển kho chờ vận chuyển) | Xuất NL/BTP ngoài đơn |
| 6.1 Xuất kho theo ĐH TP | Quy cách (chai / túi), DVT BTP (ml), Quy cách quy đổi, Quy cách thùng, Tổng BTP theo DVT, Tỷ trọng, Tổng KG / LIT, Số lô NL/BTP | Tính ruột cần xuất từ số TP |
| Nhập kho NLBTP | Phân loại nhập (đầu kỳ, mua, sau phối, đầu kỳ lỗi, chuyển kho, lỗi, đổ thu, tạm), ĐVT, LAB TEST, Hàm lượng thực tế, Số lô, NSX, HSD | Sổ nhập NL/BTP |
| 8. Tồn kho chi tiết SX | Kho, Mã, ĐVT, Số lô, Trạng thái (Sử dụng được / Không sử dụng được), đơn đang treo, Min | Tồn chi tiết theo lô (cột lô trống) |
| 8.1 Tổng SX | Đầu kỳ, Nhập TT / Tạm / Lỗi, Xuất TT / Tạm / Lỗi, Tồn Tạm / TT / Lỗi, Đơn giá bình quân gia quyền | Tồn tổng có giá |
| 9, 9.1 | như 8, 8.1 | Bản cho Kinh doanh |
| 10.x | như các sheet đối chiếu của VTBB | Đối chiếu NL/BTP |
| Báo cáo, Chi tiết báo cáo, Báo cáo xử lý | | Báo cáo |

#### B.3 NHÃN (`QUẢN LÝ NHÃN MÁC IDA GROUP.xlsx`)

| Sheet | Cột chính | Nghĩa đoán |
|---|---|---|
| DANH SÁCH TỔNG | Mã HH (cả mã nhãn, hộp), Tên, Tên pháp lý, TÌNH TRẠNG SP, QUY CÁCH SẢN PHẨM, QUY CÁCH THÙNG, ĐVT chính, KT NHÃN, KT THÙNG, tồn đầu kỳ / phát sinh / tồn cuối (lẻ, thùng), tồn tối thiểu (thùng) | Danh mục mã HH + nhãn, có tồn cũ |
| DM CHAI | Mã, Tên, Dung tích, Trọng lượng, ĐVT | Danh mục chai, nắp |
| DM TÚINHÃN | Phân loại, Mã, Tên, ĐVT | Danh mục túi, nhãn, hộp |
| DM THÙNG | Mã, Tên, Kích thước, Tình Trạng, ĐVT | Danh mục thùng |
| QUY TẮC ĐẶT MÃ | Loại mã, Quy tắc mã, Quy tắc tên, Chức danh phụ trách | Luật đặt mã từng loại (HH, nhãn, chai, nắp, cốc, seal, hộp, xô, can, lon, thùng, NL, BTP, chi phí...) |
| ĐỊNH MỨC TỒN (ẩn) | Mã, ĐVT (Thùng), mức tồn | Tồn tối thiểu |
| XUẤT KHO NHÃN MÁC (ẩn) | xuất từ Misa cũ, ĐVT | Dữ liệu cũ |

#### B.4 Drive

| Tệp › sheet | Cột chính | Nghĩa đoán |
|---|---|---|
| ĐẦU VÀO › Nháp chung | luật kho, luật ĐVT, phân loại XNT, trường Data NL/BTP, Data VTBB, Data HH, đồng bộ mã NCC, trạng thái giá vốn BTP | Từ điển dữ liệu đã chốt |
| ĐẦU VÀO › Mục lục | Sheet, Phòng phụ trách, Ghi chú lịch sử sửa | Ai giữ sheet nào |
| ĐẦU VÀO › Admin | ĐVT (18), Xuất theo đơn (4), Tồn (3), Nhập (10), Xuất ngoài, Trạng thái sự cố (12), Danh sách kho (có cột ghi BỎ / bổ sung sau) | Danh mục gốc |
| ĐẦU VÀO › Data HH | STT, Mã HH, Tên HH, Tên pháp lý | Mới dựng, gần như trống |
| ĐẦU VÀO › Data NL/BTP | Mã, Tên, ĐVT, Nhóm theo mã, Phân loại, Dòng, Tên thương phẩm, Dạng ruột, Màu, Độ trong suốt, Thành phần, Hàm lượng | Chỉ có tiêu đề |
| ĐẦU VÀO › Data VTBB | như KHAI BÁO VTBB + khối VTBB khác (bao, tem, seal, túi zip, thông số kỹ thuật); hàng ghi nguồn cột | Danh mục VTBB chốt |
| ĐẦU VÀO › Data thu mua | ĐVT, thời gian mua, MOQ, tiêu chuẩn NL | Do Thu mua giữ |
| ĐẦU VÀO › Data NCC GC | % hao hụt theo loại, phí lưu kho + ĐVT, MOQ, cọc nhãn, chính sách | Thông tin nơi gia công |
| ĐẦU VÀO › Data QLDL | ĐVT, Hiện trạng, Trạng thái (đã gửi khai báo Misa) | Theo dõi khai báo |
| ĐẦU VÀO › Data đồng bộ NCC GC | Mã DEGO, Tên DEGO, Mã NCC, Tên NCC, NCC GC, Phân loại | Bảng nối mã, không có hệ số |
| ĐẦU VÀO › Data TP | thông tin NCC GC, giờ làm việc | Thông tin giao nhận TP |
| ĐỐI CHIẾU › Mục lục | ba luồng | Quy trình đối chiếu |
| ĐỐI CHIẾU › Tồn kho từ NCC GC | Mã vật tư (mã NCC), Tên, DVT, Số lượng, Giá trị | Số NCC gửi |
| ĐỐI CHIẾU › Đối chiếu VTBB / BTP / TP / hàng lỗi / Tổng hợp | phát sinh, tồn hai bên, chênh lệch, kết luận | Đối chiếu kỳ |
| ĐỐI CHIẾU › So sánh các lần, Lịch sử đối chiếu | + Hướng điều chỉnh, Nguyên nhân, Trạng thái xử lý | Theo dõi lệch |
| BIÊN BẢN › mỗi NCC một sheet | tiêu đề biên bản xác nhận kiểm kê tồn tại đơn vị gia công, bên thuê (tên, địa chỉ, MST), bên gia công | Mẫu biên bản (phần thân chưa xem được) |

---

### C. Giá trị đơn vị tính đang dùng

Số đếm là ước lượng theo số dòng có giá trị, làm tròn.

| Nơi | Giá trị và số dòng xấp xỉ |
|---|---|
| ĐẦU VÀO › Admin (danh sách chốt, 18) | Cái, Bộ, Kg, Lít, Ml, Gram, Cuộn, Bịch, Can, Thùng, Lon, Bao, Xô, Chai, Gói, Pallet, Lô, M2 |
| VTBB › DATA 1 (danh sách cũ, 18) | như trên nhưng có ml (thường) và Mẻ thay cho M2 |
| ĐẦU VÀO › Data VTBB | Cái khoảng 3300 dòng (toàn bộ) |
| VTBB › DATA 2, BDM VTBB, NHẬP KHO, TỒN KHO | Cái (khoảng 6100 / 900 / 2500 dòng) |
| VTBB › DATA 1 › mã HH | Chai 3700, Túi/Gói 1200, Can 190, Xô 76, Lon 42, Bao 22, chai 15, Cái 10, Hộp 8, viên 5, CAN 3, Thùng 1, Tank 1, Túi nhôm 1 |
| NHÃN › DANH SÁCH TỔNG › ĐVT chính | Cái 4900, Chai 3800, Túi/Gói 1700, Can 210, Xô 79, Lon 42, Bao 24, Hộp 17, chai 16, Bộ 3, viên 3, CAN 3, cái 2, Túi nhôm 2, Thùng 1, Tank 1 |
| NHÃN › DM CHAI | ĐVT: Cái 165, Bộ 63 · Dung tích: ml 190, lít 53, L 19, kg 17, gr 5 · Trọng lượng: g 63, gr 63, kg 9 |
| NHÃN › QUY CÁCH SẢN PHẨM | ml 6500, gr 1900, L 1500, kg 970 |
| NHÃN › ĐỊNH MỨC TỒN | Thùng 38 |
| NHÃN › XUẤT KHO NHÃN MÁC (cũ) | Gói 1080, Chai 1070, Xô 214, Lon 78, Kg 55, Can 53, Túi 45, Cal 12, Cái 12, Lít 5, Hộp 3, Bao 2, Viên 1, kg 1 |
| NLBTP › Nhập kho NLBTP | Lít 63, Kg 48 |
| NLBTP › 8. Tồn kho chi tiết SX | Lít 47, Kg 40, lỗi công thức 35 |
| NLBTP › 6. Xuất kho ngoài SX | Kg 19, Lít 6 |
| NLBTP › 3.2 Khảo sát giá | kg 42, Lít 15, Kg 7 |
| NLBTP › 5.2 Điều phối | Ml, Gr |
| ĐỐI CHIẾU › Tồn kho từ NCC GC | lit |
| Phí lưu kho NCC GC | m2, thùng |

**Cách viết không thống nhất:**

- Hoa / thường: Chai / chai; Can / CAN; Cái / cái; Kg / kg; Ml / ml; Lít / lít / lit; Gram / gram.
- Cùng nghĩa khác chữ: Gram / gr / g; Lít / L / lit; Túi/Gói / Gói / Túi; viên / Viên; Cal (có thể là Can gõ sai).
- Đơn vị ghép: Túi/Gói là một giá trị nhưng gộp hai đơn vị; Túi nhôm, Tank không có trong danh sách Admin.
- Danh sách Admin thiếu: Hộp, Túi, Viên, Tank (đang dùng cho mã HH) nhưng có Pallet, Lô, Cuộn ít thấy dùng.
- Cùng loại mã mà ĐVT khác: mã nhãn tên NTN có khoảng 480 dòng Túi/Gói và 310 dòng Cái; mã NHG có khoảng 70 dòng Chai,
  mã NHD có Chai và Can lẫn vào (nhiều khả năng đó là mã HH đặt nhầm tiền tố hoặc ĐVT của sản phẩm thay vì của nhãn).
- Phân loại VTBB ở DM TÚINHÃN cũng lệch chữ: Nhãn / [Nhãn]; Nhãn thùng / [Nhãn Thùng] / [Nhãn thùng]; HỘP / [HỘP] / [Hộp];
  nhãn phụ có năm cách viết.

---

### D. Mâu thuẫn giữa sheet và câu trả lời vòng 1

| # | Vòng 1 nói | Sheet cho thấy | Nguồn |
|---|---|---|---|
| D1 | KHO-1.1: KHO SX_VTBB là kho VTBB, tách khỏi kho NL/BTP | Danh sách kho Admin đánh dấu KHO SX_VTBB là BỎ | ĐẦU VÀO › Admin › danh sách kho |
| D2 | KHO-1.8: trạng thái dòng xuất theo một bộ riêng | Có ba bộ khác nhau: DATA 1 cũ (Xuất SX tạm, Xuất sản xuất, Xuất hoàn thành, Hủy đơn); Admin và DATA MỚI (Chưa xuất, Xuất tạm, Xuất sản xuất, Hủy - không xuất); câu vòng 1 khác cả hai (đã ghi M5) | VTBB › DATA 1, DATA MỚI; ĐẦU VÀO › Admin |
| D3 | KHO-1.4: hàng lỗi là một loại tồn trong cùng kho | Ba cách cùng có: cột tồn lỗi trong cùng dòng; kho dạng tên NCC + lỗi trong sổ sự cố; kho XL riêng trong danh sách Admin và luật hai kho mỗi NCC (đã ghi M4) | VTBB › TỒN KHO, LỊCH SỬ TỪ SỰ CỐ; ĐẦU VÀO › Nháp chung, Admin |
| D4 | KHO-6.2: nhập kho bắt buộc có hóa đơn | Có loại Nhập tạm và cột tồn tạm riêng (đã ghi M6) | ĐẦU VÀO › Admin › Nhập; VTBB › TỒN KHO |
| D5 | KHO-6.1: giá nhập không gồm vận chuyển | Tiêu đề cột giá phiếu nhập VTBB ghi gồm VAT và vận chuyển | VTBB › NHẬP KHO VTBB › cột giá |
| D6 | SP-4.2: ĐVT lấy từ Misa | Admin vẫn giữ một danh sách ĐVT nhập tay riêng; Data VTBB ghi ĐVT lấy từ Misa | ĐẦU VÀO › Admin, Data VTBB |
| D7 | SP-2.3: cột tình trạng trong sổ nhãn không dùng | Cột TÌNH TRẠNG SP có khoảng 640 ô có giá trị (đã in, chưa in, tạm ngưng, ngưng KD...) | NHÃN › DANH SÁCH TỔNG |
| D8 | KHO-7.1: chặn xuất âm | Sổ tồn có cột cảnh báo âm và có dòng tồn âm thật | VTBB › TỒN KHO THEO KỲ, XUẤT KHO VTBB SX |
| D9 | KHO-2.9: VTBB không có lô | Khớp: sheet VTBB không có cột lô. Riêng NL/BTP có cột lô nhưng gần như trống, trái với KHO-2.1 coi lô, NSX, HSD là trường tồn | NLBTP › Nhập kho, 8. Tồn kho |
| D10 | KHO-1.1: Agri Future và kho NCC AGRIFUTURE là một | Khớp: danh sách Admin đánh dấu bản trùng là BỎ | ĐẦU VÀO › Admin |
| D11 | KHO-2.2: thông tin kho có người nhận + điện thoại | Khớp: cột Thủ kho (tên và số điện thoại) | ĐẦU VÀO › Nháp chung; VTBB › DATA 1 |
| D12 | SP-2.14: hai bên có thể khác đơn vị | Khớp, nhưng bảng nối mã với NCC không có cột hệ số, nên chưa có chỗ ghi cách đổi | ĐẦU VÀO › Data đồng bộ NCC GC |
