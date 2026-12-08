# Tổng hợp tài liệu phòng Sản xuất cập nhật ngày 07/12/2026

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Phòng Sản xuất báo đã cập nhật xong tệp và bảng biểu. Tài liệu này ghi lại **bản mới nhất phòng đưa cho nhóm chuyển đổi số**:
có gì mới so với bộ nhận ngày 26/11/2026, phần nào dùng được ngay cho thiết kế sản phẩm, phần nào vẫn chưa có, và những chỗ
còn lệch cần hỏi lại. Bộ câu hỏi vòng 2 ([`04-cau-hoi-vong-2.md`](../chuc-nang/cau-hoi/04-cau-hoi-vong-2.md), bản 4.2) đã gửi
cấp trên nên không sửa; câu nào nay đã có trả lời một phần ghi ở mục 5.

## Mục lục

1. [Nguồn và cách so](#1-nguồn-và-cách-so)
2. [Kết luận nhanh](#2-kết-luận-nhanh)
3. [Phần mới dùng được ngay cho thiết kế](#3-phần-mới-dùng-được-ngay-cho-thiết-kế)
4. [Thay đổi theo từng tệp](#4-thay-đổi-theo-từng-tệp)
5. [Câu vòng 2 đã có trả lời một phần](#5-câu-vòng-2-đã-có-trả-lời-một-phần)
6. [Chỗ còn lệch và câu cần hỏi lại](#6-chỗ-còn-lệch-và-câu-cần-hỏi-lại)

## 1. Nguồn và cách so

| Bộ | Số tệp | Ngày sửa trong bộ | So với |
|---|---|---|---|
| Gói tài liệu chung (quy trình, Drive đầu vào, xuất nhập tồn nguyên liệu và bán thành phẩm, sự cố, pháp lý, biên bản tồn kho, checklist bàn giao) | 7 | 26/11 đến 06/12 | Gói *FORM DRIVE PHÒNG SẢN XUẤT (MỚI)* ngày 26/11 |
| Drive quản lý giá vốn | 6 | 29/11 đến 06/12 | Thư mục *Drive QL Giá vốn* trong gói 26/11 |
| Drive quản lý dữ liệu | 9 | 29/11 đến 04/12 | Thư mục *Drive QLDL (mới)* trong gói 26/11 |
| Tệp *4. Bảng giá vốn kinh doanh* | 1 | 07/12 | Không có bản cũ (tệp không tải về được, đọc trực tiếp trên Google Sheets ở chế độ chỉ xem) |

Cách so: đọc mọi sheet của bản cũ và bản mới, so theo nội dung từng dòng (chèn dòng không làm lệch), ghi sheet thêm, sheet
bỏ, dòng thêm, dòng bỏ, ô đổi. Ô do công thức tự tính theo ngày (đếm ngày không giao dịch, chữ *còn hạn / sắp hết hạn*) không
tính là cập nhật.

## 2. Kết luận nhanh

| Nhóm | Mức thay đổi | Dùng cho |
|---|---|---|
| Mẫu khai mã có ô chọn (*21.MẪU KHAI BÁO*), quy tắc đặt mã chứng từ, định mức vật tư bao bì có quy cách thùng, công thức tính lượng ở bảng giá vốn | **Mới thật, dùng được ngay** | Thuộc tính sản phẩm (đợt 2), đơn vị và quy đổi (đợt 1), định mức |
| Hao hụt: tham số theo dạng, biên bản hao hụt, phiếu xác định chi phí hao hụt | Mới, phần lớn là mẫu trống | Phiếu kho, đối chiếu tồn |
| Drive giá vốn, Drive quản lý dữ liệu | Sắp xếp lại, thêm tệp hướng dẫn, xóa dữ liệu cũ chỉ để lại mẫu | Hiểu luồng giá vốn và công nợ |
| Drive đầu vào sản xuất (đơn vị, danh mục hàng hóa, vật tư bao bì, nguyên liệu) | **Không đổi một ô** | — |

Điều cần biết khi đọc: nhiều sheet mới có dòng *SHEET MỚI BỔ SUNG (29/11 hoặc 30/11) – nếu không dùng, xóa sheet này* và
*dòng chữ xám nghiêng là ví dụ*; nhiều dòng dữ liệu ghi *VÍ DỤ*. Đó là **mẫu đề xuất**, chưa phải cách đang làm thật. Checklist
bàn giao có mã ví dụ sai quy tắc của chính phòng (mục 6).

## 3. Phần mới dùng được ngay cho thiết kế

### 3.1 Mẫu khai mã có ô chọn (quy trình, sheet *21.MẪU KHAI BÁO*)

Sheet mới, quy trình số 2 (khai báo sản xuất) trỏ tới nó làm biểu mẫu. Mỗi nhóm mã một bảng; cột *Tên* ghép tự động từ các ô
chọn. Đây chính là bộ thuộc tính theo nhóm của thiết kế 02
([`02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md`](../../mat-hang/tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md)).

| Nhóm mã | Thuộc tính (ô chọn sẵn nếu có) | Tên ghép |
|---|---|---|
| Bán thành phẩm thuốc bảo vệ thực vật | Nhóm (BTPR, BTPM); phân loại (Thuốc trừ sâu, Thuốc trừ bệnh, Thuốc trừ cỏ, Thuốc trừ ốc, Phân bón); tên pháp lý; dòng V (V1, V2); dạng (WP, WG, SC, SL); màu; thành phần (lấy theo tên pháp lý) | Nhóm + phân loại + tên pháp lý + dòng V + dạng + màu + thành phần |
| Bán thành phẩm phân bón | Nhóm; phân loại; tên pháp lý; thành phần | Nhóm + phân loại + tên pháp lý + thành phần |
| Nguyên liệu | Hàm lượng; đơn vị hàm lượng (ví dụ 95, %) | Tên nguyên liệu + hàm lượng |
| Bán thành phẩm cấu thành | Tên hàng hóa; tên pháp lý; nhà cung cấp. Mã = BTPCT + 4 số cuối mã hàng hóa | BTPCT + tên hàng hóa + tên pháp lý + nhà cung cấp |
| Phí sang chai đóng gói, phí phối trộn | Nơi gia công; loại vật tư; khoảng dung tích; tên pháp lý; dòng V; màu | Theo quy tắc quy trình số 2 mục 3.4 |

Cột *Mã*, *Tên*, *ĐVT* ghi *Drive + Misa*: ba cột khai lên cả hai nơi; các thuộc tính còn lại chỉ lưu trên Drive.

Hở của mẫu (đưa vào mục 6): ô *dạng* thiếu EC trong khi hàng thật có (PROTOCOL 340EC); ô *dòng V* chỉ có V1, V2 trong khi bảng
giá vốn dùng *Thường*, *Cải tiến*; ô *ĐVT* vẫn gõ tay (*ml*, *gram*, *lít*, *Kg/Lit*); màu gõ tay dù sheet *QUY TẮC* của tệp
xuất nhập tồn đã có bảng viết tắt màu (Đỏ ĐO, Trắng TR, Hồng HO, Cam CA, Vàng VA, Tím TI).

### 3.2 Quy tắc đặt mã chứng từ (quy trình, sheet *2.1 Khai báo mã yêu cầu đặt hàng*)

Bản 26/11 chép nhầm một quy tắc cho cả 14 loại mã; bản mới sửa từng dòng, thêm mô tả và người khai.

| Loại mã | Quy tắc | Ví dụ | Người khai |
|---|---|---|---|
| Đặt hàng thành phẩm | Viết tắt thương hiệu + TP + ddmmyy + số thứ tự trong ngày (2 số) | ATP25112601 | Điều phối thành phẩm |
| Tiếp nhận sự cố | SC. + ddmmyy + số thứ tự | SC.25112605 | Xử lý sự cố |
| Đặt hàng xử lý lại | Viết tắt thương hiệu + YC + ddmmyy + số thứ tự | AYC25112601 | Xử lý sự cố |
| Yêu cầu phối bán thành phẩm | Viết tắt thương hiệu + PBTP + ddmmyy + số thứ tự | APBTP25112603 | Điều phối bán thành phẩm |
| Yêu cầu khảo sát vật tư, nguyên liệu, bán thành phẩm | Viết tắt thương hiệu + YCKS + ddmmyy + số thứ tự | AYCKS25112602 | Điều phối vật tư bao bì, điều phối bán thành phẩm |
| Yêu cầu mua vật tư bao bì | Viết tắt thương hiệu + VTBB + ddmmyy + số thứ tự | AVTBB25112601 | Điều phối vật tư bao bì |
| Yêu cầu mua nguyên liệu, bán thành phẩm | Viết tắt thương hiệu + BTP + ddmmyy + số thứ tự | ABTP25112601 | Điều phối bán thành phẩm |
| Khảo sát vật tư hợp công nghệ | Viết tắt thương hiệu + YCKSCN + ddmmyy + số thứ tự | AYCKSCN25112603 | Điều phối vật tư bao bì |
| Định mức bán thành phẩm | BDMBTP_ + viết tắt tên pháp lý + _ + 2 ký tự màu + _ + dòng V + _ + số thứ tự | BDMBTP_CT3.6_XL_V2_02 | Điều phối bán thành phẩm |
| Định mức vật tư bao bì | BDMVTBB_ + mã hàng hóa + _ + số thứ tự | BDMVT_HH4997_01 (lệch quy tắc) | Điều phối vật tư bao bì |
| Định mức thành phẩm | BDMTP_ + mã hàng hóa + _ + số thứ tự | BDMTP_HH4999_01 | Quản lý dữ liệu |
| Lệnh sản xuất bán thành phẩm | LSX_ + mã yêu cầu phối + _ + số thứ tự | LSX_APBTP200520602_03 | Điều phối bán thành phẩm |
| Lệnh sản xuất thành phẩm | LSX_ + mã đơn đặt hàng + _ + số thứ tự | LSX_TP200520602_01 | Quản lý dữ liệu |
| Số chứng từ Misa | Kế toán tạo trên Misa theo số tự động; bộ phận khác không tự tạo | — | Kế toán |

Trình duyệt chỉ khi đặt mã ngoài quy tắc hoặc cần quy tắc mới (duyệt: Quản lý sản xuất).

### 3.3 Định mức vật tư bao bì có quy cách thùng (Drive quản lý dữ liệu, tệp *4. BDM thành phẩm*, sheet *BĐM VTBB*)

Bản 26/11 sheet trống; bản mới có dữ liệu thật. Mỗi định mức (mã *VT_HH4995_01*) ghi:

- Thông tin thành phẩm: mã đơn đặt hàng đại diện, mã hàng hóa, tên pháp lý, **ĐVT thành phẩm** (Chai), **trọng lượng** (450ml),
  **số thành phẩm mỗi hộp**, **số thành phẩm mỗi thùng** (40).
- Cấu thành vật tư: bên cấp (Dego hay nơi gia công), danh sách mã theo thứ tự chai, nắp, nhãn, nhãn, thùng, nhãn dán thùng.

Tức là quy cách thùng đang nằm trên **định mức**, không nằm trên danh mục mã.

### 3.4 Công thức tính lượng và giá thành phẩm (tệp *4. Bảng giá vốn kinh doanh*, sheet *6. Bảng giá TP – KD yêu cầu*)

Kinh doanh chọn nơi gia công, tên pháp lý, quy cách sản phẩm, quy cách vật tư, chai, nhãn, nhãn dán thùng, thùng, phí sang
chai, số thùng, % hao hụt bán thành phẩm; bảng tự tính:

| Đại lượng | Công thức phòng ghi trên sheet |
|---|---|
| Số thành phẩm (chai, túi) | Số thùng × quy cách vật tư (số chai một thùng) |
| Lượng bán thành phẩm (lít, kg) | Số thành phẩm × quy cách (ml, g) × (1 + % hao hụt bán thành phẩm); ô hao hụt trống thì là 0 % |
| Chai, nhãn, nhãn dán thùng, thùng cần | Theo số thành phẩm, cộng hao hụt vật tư 2 % (một ô chung cho cả bảng); thùng làm tròn lên số nguyên |
| Giá vật tư bao bì | Giá cao nhất của 3 lần mua gần nhất, cộng VAT, cộng 2 % hao hụt |
| Giá thành phẩm | Bốn mức: 1 (tiền mặt), 1.1 (công nợ), 2, 3; gồm giá bán thành phẩm, phí sang chai, vật tư, chi phí khác |

Dòng thật duy nhất: 10 thùng, quy cách 240 ml, 40 chai một thùng: 400 chai, 96 lít bán thành phẩm, 408 nhãn, 11 thùng.

Quy cách ghi trên bảng giá: *Chai · 40/thùng · 250 ml*. Cùng mã HH0001 có hai dòng giá theo dòng *Thường* và *Cải tiến*.

Các sheet khác của tệp này: công nợ và điều kiện đặt đơn theo từng nơi gia công (10 nơi: số ngày công nợ, tiền mặt hay công nợ,
lãi trả chậm, phí lưu kho theo thùng theo ngày); phí phối trộn và phí sang chai theo khoảng dung tích; theo dõi số lượng theo
hợp đồng; phí thuê tên, đăng ký danh mục, hợp quy, kiểm nghiệm (**ghi rõ không đưa vào giá vốn**); chi phí khác theo đơn
(vận chuyển, kiểm nghiệm, phí phạt, bên chịu).

### 3.5 Hao hụt

| Chỗ | Nội dung |
|---|---|
| Drive giá vốn tệp 1, sheet *Tỷ giá & cước vận chuyển* (mới) | Bảng tham số dùng chung: tỷ giá, cước vận chuyển theo kg, **hao hụt theo dạng bán thành phẩm** (ví dụ dạng bột 2 %). Mỗi lần đổi thêm dòng có *từ ngày*, *đến ngày*, không ghi đè. Ba dòng đầu ghi *ví dụ* |
| Drive quản lý dữ liệu tệp 6, sheet *Biên bản hao hụt* (mới) | Mẫu trống: số lượng theo chứng từ, số lượng thực tế, hao hụt, tỷ lệ, nguyên nhân, khả năng thu hồi, ý kiến nơi gia công |
| Drive quản lý dữ liệu tệp 6, sheet *Chi phí hao hụt* (mới) | Mẫu trống: thành tiền = số lượng hao hụt đã xác nhận × đơn giá; chọn bên chịu: nơi gia công, công ty, hay chia hai |
| Checklist bàn giao, mẫu phiếu định mức | Mỗi dòng định mức có *định mức chuẩn*, *% hao hụt*, *định mức gồm hao hụt* |

## 4. Thay đổi theo từng tệp

### 4.1 Gói tài liệu chung

| Tệp | Thay đổi |
|---|---|
| QUY TRÌNH SẢN XUẤT 09.07.2026 | Thêm sheet *21.MẪU KHAI BÁO* (mục 3.1); viết lại sheet *2.1* (mục 3.2); quy trình dừng làm việc nơi gia công đổi tên thành *1.1*, thêm mục đánh giá của Tài chính kế toán, Kho, Kinh doanh; bỏ sheet nháp tình huống sự cố; *TIẾN ĐỘ DRIVE* từ 207 còn 132 dòng, nhiều việc chuyển *Hoàn thành*; quy trình số 9, 11, 12 thêm tên Drive và nhóm làm việc; mẫu biểu thêm checklist kiểm hàng thành phẩm nhận từ nơi gia công; thêm 2 nhóm Zalo |
| DRIVE ĐẦU VÀO SX 11.09.2026 (chốt) | Không cập nhật. Chỉ 22 ô *còn hạn / sắp hết hạn* ở sheet pháp lý do công thức tự đổi theo ngày |
| Bản sao của 3. XUẤT NHẬP TỒN NL, BTP | Mục lục viết lại 34 dòng, mỗi sheet có mục đích, nguồn, ghi chú; *QUẢN LÝ NHÃN MÁC* thêm 96 mã nhãn và nhãn thùng, sửa 136 dòng (ví dụ thương hiệu DEGO đổi ABA, sửa màu, sửa loại nhãn); *Data 1 (cũ)* thêm 4 mã nguyên liệu NLT0345 đến NLT0348 và vài mã BTPR, một số mã chuyển *Ngưng KD*. Các sheet nhập, xuất, tồn không đổi |
| Sự cố sản xuất | Chỉ đổi một ngày gửi và một liên kết mục lục |
| Pháp lý sản xuất | Chỉ ô công thức tự đổi theo ngày |
| Biên bản xác nhận tồn kho các NCC GC (mới) | Mẫu trống, mỗi nơi gia công một sheet (9 nơi), chia ba nhóm: nguyên liệu, vật tư bao bì, hàng hóa và bán thành phẩm; cột đơn vị, số tồn thực tế, tình trạng; ghi *căn cứ lập báo cáo tài chính cuối năm 2025* |
| Checklist tài liệu bàn giao bản 2.0 (mới) | 7 mục phòng phải gửi nhóm chuyển đổi số, cả 7 đang *Chưa gửi*; kèm 5 sheet ví dụ: một dòng mỗi loại mã, dòng phiếu nhập và phiếu xuất, mẫu phiếu định mức bán thành phẩm và thành phẩm, mẫu biên bản tồn kho và giải trình chênh lệch, danh sách 7 kho |

### 4.2 Drive quản lý giá vốn

Đánh lại số tệp và thêm hai tệp: *0. Hướng dẫn* (luồng 6 bước, chi tiết B1 đến B14, nhịp ngày, tuần, tháng), *6. Báo cáo giá
vốn gửi Kế toán* (báo cáo giá vốn và sổ thay đổi giá, Kế toán xác nhận ở ba cột).

| Tệp mới (số cũ) | Thay đổi |
|---|---|
| 1. Đầu vào giá vốn (1) | Thêm 8 sheet: tỷ giá và cước vận chuyển, phí thuê tên, tổng pháp lý, yêu cầu xử lý lại, trả kết quả khảo sát dùng chung, tính lượng nguyên liệu và giá bán thành phẩm, khảo sát công nghệ vật tư; bỏ sheet hướng dẫn cũ. Bảng giá vốn có cột mã đơn ghi theo mã đơn mua hàng trên ERP (ĐMH00867) |
| 2. Kinh doanh, chính sách nơi gia công, khảo sát giá, đặt hàng (3) | Thêm tổng pháp lý, khảo sát công nghệ vật tư; bỏ 4 sheet trống |
| 3. Khảo sát giá vốn (4) | Làm lại gần hết, 18 sheet mới: tách yêu cầu kinh doanh thành nguyên liệu, bán thành phẩm và vật tư; tính giá bán thành phẩm hai cách (nhận từ điều phối, tự tính) rồi so sánh trình duyệt; xử lý giá phí phối và phí đóng gói (giữ giá cũ hay giá mới); bảng giá nơi gia công; nhật ký duyệt giá; nhắc việc; theo dõi số lượng theo hợp đồng |
| 4. Bảng giá vốn kinh doanh | Xem mục 3.4 |
| 5. Duyệt đơn hàng bán thành phẩm và thành phẩm (2) | Thêm sheet cập nhật bảng giá kinh doanh, yêu cầu xử lý lại |

### 4.3 Drive quản lý dữ liệu

Thêm tệp *0. Hướng dẫn* (luồng 8 bước, danh sách Drive, chi tiết từng sheet). Phần lớn thay đổi là dọn: xóa dữ liệu cũ chỉ để lại
mẫu.

| Tệp | Thay đổi |
|---|---|
| 1. Đầu vào nơi gia công | Thêm điều khoản thanh toán; bỏ đánh giá định kỳ; phí phối và phí đóng gói xóa dòng cũ (55 còn 23, 40 còn 18); bảng giá thêm cột *loại báo giá* (theo đơn, kiểm giá, tham khảo) |
| 2. Đầu vào nội bộ | *XK SX VTBB* xóa dữ liệu, từ 1.013 dòng còn 15 |
| 3. Duyệt đơn hàng | Thêm *Nhật ký phê duyệt* chiết khấu, phí phạt, xử lý sự cố (mẫu, dòng ví dụ) |
| 4. BDM thành phẩm | *BĐM VTBB* có dữ liệu (mục 3.3); bỏ ba sheet trống; xuất kho vật tư, xuất kho bán thành phẩm, công nợ thành phẩm đóng gói xóa dữ liệu chỉ để mẫu |
| 5. Theo dõi mua | Mục lục thêm cột, sửa vài ô |
| 6. Ghi nhận công nợ, chi phí, hóa đơn | Thêm biên bản hao hụt, phiếu chi phí hao hụt, phiếu in xuất bán thành phẩm |
| 7. Đối chiếu tồn kho | Ba sheet phí lưu kho và hao hụt chuyển sang tệp 8 |
| 8. Đối chiếu công nợ, thanh toán, dự chi | Nhận ba sheet phí lưu kho và hao hụt; thêm báo cáo dự chi theo tháng; thêm *Lịch kỳ đối chiếu*: rà hóa đơn hạn ngày 28, đối chiếu tồn hạn ngày 05 tháng sau, đối chiếu công nợ với Misa hạn ngày 07, lưu lịch sử hạn ngày 10 |

## 5. Câu vòng 2 đã có trả lời một phần

Số câu theo bản 4.2. Chỉ ghi phần tài liệu trả lời được; phần còn lại vẫn cần phòng trả lời.

| Câu | Tài liệu trả lời | Còn thiếu |
|---|---|---|
| 1.6 Thông tin chung và riêng từng quy cách | Mục 3.1: bộ thuộc tính từng nhóm mã; quy cách thùng nằm trên định mức (mục 3.3) | Thuộc tính của mã hàng hóa (thành phẩm) chưa có trong mẫu khai |
| 2.2 Đơn vị số lẻ, số nguyên | Mục 3.4: thùng làm tròn lên số nguyên | Số chữ số lẻ cho kg, lít |
| 2.3, 2.4 Mua theo đơn vị này, kho đếm đơn vị khác; số trong một kiện | Mục 3.3, 3.4: chai một thùng ghi theo từng mã hàng hóa trên định mức | Kiện của nhà cung cấp vật tư (chai một kiện, nhãn một cuộn) chưa thấy |
| 4.1 Mã định mức | Mục 3.2 | Ví dụ mã định mức vật tư lệch quy tắc |
| 4.4 Hao hụt trong định mức vật tư | Mục 3.5: định mức có cả số chuẩn, % hao hụt, số gồm hao hụt; bảng giá dùng 2 % chung | Số trên checklist có thể là số mẫu (mục 6) |
| 5.1 Giá vốn cộng những khoản nào | Mục 3.4: phí thuê tên, danh mục, hợp quy, kiểm nghiệm không đưa vào giá vốn | Giá vốn kinh doanh khác giá vốn sản xuất ở đâu |
| 5.4 Hao hụt khi phối có cộng vào giá bán thành phẩm | Mục 3.4: lượng bán thành phẩm nhân (1 + % hao hụt) | Hao hụt lúc phối (nguyên liệu sang bán thành phẩm) chưa thấy |
| 6.x Danh mục kho | Checklist: danh sách 7 kho kèm người giữ | Thiếu kho xử lý; cần xác nhận là danh sách thật |
| 10.1, 10.2 Kỳ đối chiếu | Mục 4.3: lịch kỳ đối chiếu (tồn hạn ngày 05, công nợ hạn ngày 07) | Biên bản tồn kho mẫu ghi *cuối năm*, lịch ghi *hằng tháng*: hỏi kỳ nào ký biên bản |

Các câu về đơn vị đếm tồn của nguyên liệu và bán thành phẩm (2.1), quy đổi trên Misa (2.5), ai đổi đơn vị khi nhập kho (2.6),
tỷ trọng (2.8, 2.9), hệ số với nơi gia công (2.10) **chưa có tài liệu nào trả lời**.

## 6. Chỗ còn lệch và câu cần hỏi lại

| # | Chỗ lệch | Nguồn | Hỏi lại |
|---|---|---|---|
| L1 | Đơn vị vẫn ghi lẫn lộn: mẫu khai ghi *ml* cho bán thành phẩm, *gram* cho nguyên liệu, *Kg/Lit* cho bán thành phẩm cấu thành; checklist ghi *Lít*, *Kg*; Drive đầu vào vẫn Gram / gr / g | Mục 3.1, checklist, Drive đầu vào | Đã có câu 2.1 vòng 2 |
| L2 | Ô *dạng* thiếu EC; ô *dòng V* chỉ V1, V2 trong khi bảng giá dùng *Thường*, *Cải tiến* | Mục 3.1, 3.4 | Danh sách dạng và dòng đầy đủ là gì; *Cải tiến* có phải V2 |
| L3 | Quy tắc mã định mức vật tư ghi *BDMVTBB_*, ví dụ ghi *BDMVT_*; ví dụ lệnh sản xuất có phần ngày 9 chữ số và lệnh thành phẩm thiếu chữ viết tắt thương hiệu | Mục 3.2 | Chốt một dạng |
| L4 | Ví dụ mẫu khai cho BTPM vẫn ghi mã BTPR0001 | Mục 3.1 | Sửa mẫu |
| L5 | Checklist dùng mã nguyên liệu *NL0045*, *NL0046* không đúng quy tắc NLNK / NLT / NA; trạng thái cả 7 mục *Chưa gửi* | Checklist | Số trong checklist là số thật hay số mẫu |
| L6 | Nhiều sheet mới ghi *nếu không dùng, xóa sheet này* và dòng *VÍ DỤ* | Mục 2 | Sheet nào đang dùng thật |
| L7 | Bán thành phẩm mua (BTPM) ghi *dự kiến bỏ năm 2027* | Quy trình số 2 mục 3.2.2 | Khi bỏ thì mã BTPM cũ chuyển thành gì |
| L8 | Tệp *4. Bảng giá vốn kinh doanh* đang chia sẻ cho *bất kỳ ai có đường liên kết* | Mục 1 | Thu hẹp quyền chia sẻ (bảng giá vốn) |

Thiết kế liên quan đã ghi theo tài liệu này: đơn vị và quy cách thùng ở
[`03-thiet-ke-don-vi-va-he-so-quy-doi.md`](../../mat-hang/tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md) mục 5b.
