# 12. KHO — PHÂN HỆ SẢN XUẤT GIA CÔNG

| | |
|---|---|
| Bản | 1.0 (25/12: cập nhật theo trả lời vòng 2). 0.9 (25/12: soát theo dev `erp-v2` 3ee449b55; không dòng nào đổi trạng thái: Trợ lý AI lập phiếu kho, đơn vị tồn theo id và màn *Mã chưa có đơn vị* không có dòng riêng ở bảng này). 0.8 (cập nhật cột *ERP đã có* theo dev `erp-v2` 19af4a18b, ghi việc chủ dự án gác; ghi ý tưởng để sau ở SX-KHO-34, 35, 38 đến 42). 0.7: theo dev 72aa8ba1a |
| Ngày | 25/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-810 (cột *ERP đã có*) |

## Cập nhật theo trả lời vòng 2 (bản 1.0, 25/12/2026)

Phòng Sản xuất trả lời xong vòng 2 ngày 24/12/2026 ([nguyên văn](../nghien-cuu/29-tra-loi-vong-2-2412.md), [đối chiếu với ERP](../nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md)). Bảng này chỉ ghi các ý **không trái**
quyết định cũ; các ý trái quyết định cũ nằm ở mục *Chờ chủ dự án quyết* của bản đối chiếu, tài liệu này chưa đổi theo. Chỗ nào mục này nói
khác thân tài liệu thì **theo mục này**.

| Câu | Phần được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| 8.1, 8.2, 8.4 | SX-KHO-17, 18, 20 | Bốn trạng thái xuất theo đơn: *Chưa xuất*, *Xuất tạm*, *Xuất sản xuất*, *Hủy - không xuất*. Dòng ở *Xuất tạm* cho tới khi **đơn hoàn thành** mới sang *Xuất sản xuất*; còn **tồn trừ theo từng lần thực nhận thành phẩm** × định mức | Chưa lập trình (Phase 4). Câu 8.2 ghi chữ *Xuất hoàn thành*, không có trong bốn trạng thái ở câu 8.1: hiểu là *Xuất sản xuất*, nói lại với phòng khi trình màn |
| 6.1 | Mục 2.1, mục 9 | Vật tư bao bì và nguyên liệu, bán thành phẩm **chung một kho**, phân biệt bằng loại mã; không tách *KHO SX_VTBB* riêng (thay câu trả lời vòng 1) | ERP đã làm vậy |
| 8.3 | SX-KHO-15, 16 | Lượng gửi không cộng % hao hụt (tệp 11 mục 4.9) | — |
| 8.5 | SX-KHO-19 | Xuất vượt tồn: **chặn cứng**, đã chốt | ERP đã làm |
| 10.1, 10.3, 10.4 | SX-KHO-39 | Mốc so là ngày nơi gia công gửi số; so theo mã, kho, thương hiệu, số lô tới mức chi tiết nhất mà số họ gửi có; lệch trong ngưỡng hợp đồng thì không cần biên bản | Để sau, chưa thiết kế |
| 10.5, 10.6 | SX-KHO-40 | Ba nguồn khác số thì soát chứng từ gốc trước, không mặc định sửa nguồn nào; phần lệch ghi bằng phiếu điều chỉnh tăng hoặc giảm | Để sau |
| 10.2, 10.7 | SX-KHO-42, 44 | Phòng đề xuất ký biên bản trước ngày 10 tháng sau. Khóa riêng từng nơi gia công ngay khi hai bên khớp, không chờ cả tháng | Để sau |

## Cập nhật theo sheet quy trình sửa 18/12 (21/12/2026)

Phòng thêm quy trình riêng cho nơi gia công Mê Kông: công ty nhận hóa đơn **xuất bán vật tư bao bì** cho Mê Kông (mỗi loại vật tư một phiếu, theo số thực nhận) và nhận lại thành phẩm bằng phiếu xuất bán của Mê Kông. Kho dùng loại phiếu có sẵn *Xuất bán cho nơi gia công* và *Nhập thành phẩm*, không đổi thiết kế. Checklist nhận hàng của phòng có số lô, ngày sản xuất, hạn dùng. Chi tiết: [nghiên cứu 28](../nghien-cuu/28-cap-nhat-quy-trinh-va-chon-huong-1812.md).

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.6, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-1.4 | Các loại nhập, xuất *Lỗi*; mục hàng lỗi | Hàng lỗi ở kho lỗi riêng của từng nơi (kho con Lỗi), chuyển bằng phiếu; báo cáo có cột *Tồn lỗi* lấy từ kho lỗi | Đã có trong mô hình kho ba cấp |
| KHO-7.3 | Trừ vật tư khi nhập thành phẩm | Trừ theo số thực sản xuất, ghi lúc nơi gia công báo có hàng; đơn hoàn thành khi khớp ba số | Tệp Kho 01 mục 6.5 |
| KHO-6.7 | Giá bình quân | Nhập với giá tạm khi chưa có hóa đơn; giá về muộn tính lại kỳ chưa khóa | Tệp Kho 01 |
| KHO-2.3 | Phiếu nhập VTBB | Cột bắt buộc, tự lấy, tùy chọn như tệp 27 | Tệp Kho 05 mục 6 |
| KHO-7.6, KHO-7.2 | Khóa sổ tháng; xuất quá tồn | Mở lại kỳ đã gửi Kế toán cần Kế toán đồng ý; câu báo vượt tồn ghi số thiếu | Tệp Kho 01 |
| KHO-5.2 | Mục 10 (báo cáo) | Báo cáo theo người nhận: Kinh doanh, Kế toán, Ban giám đốc | Tệp Kho 02 |
| KH-2.2 | Mục 9 (câu hỏi) | Còn thiếu quy trình nhập ruột thu hồi, vật tư dư sau sản xuất (nhập trên sổ dù hàng để ở nơi gia công) và kiểm đếm, khóa sổ tháng | Ghi cạnh câu KHO-4.9 |

## Phần này là gì

Tài liệu này mô tả **chức năng Kho** mà phòng Sản xuất DEGO Holding đang làm bằng Google Sheets, để làm căn cứ dựng phần Kho của phân hệ Sản xuất gia công trên ERP. Phần lớn hàng gia công ở nhà cung cấp gia công (DEGO có thêm nhà máy riêng ở Cần Thơ, Đồng Tháp, nhận đơn như một nơi gia công): nguyên liệu (NL), bán thành phẩm (BTP) và vật tư bao bì (VTBB) được mua về rồi **gửi tại kho của nhà cung cấp gia công (NCC GC)**; NCC GC đóng thành phẩm (TP); DEGO nhận TP về kho và xuất bán. Vì vậy kho của phòng Sản xuất chủ yếu là **kho đặt tại bên thứ ba**, số liệu phải ghi theo chứng từ của mình và đối chiếu định kỳ với số NCC GC báo.

Nguồn rút tính năng: tệp *4. XUẤT NHẬP TỒN - VTBB* (37 sheet), tệp *3. XUẤT NHẬP TỒN NL, BTP* (36 sheet), thư mục *Drive QLDL (mới)* (tệp 1, 2, 5, 7), thư mục *Drive QL Giá vốn* (phần giá nhập kho và tồn có giá), tệp *BC VTBB* và hai quy trình QT8 (quản lý NL / BTP), QT9 (quản lý VTBB) trong tệp *QUY TRÌNH SẢN XUẤT*. **Dữ liệu trong các tệp là mô phỏng**; tài liệu chỉ rút quy tắc, cột, công thức và biểu mẫu, không coi số dòng là dữ liệu thật. Phần đối chiếu ERP lấy từ mã nhánh `erp-v2` (module `inventory`, `goods_receipt`, `catalog`, `purchase_order`) và bộ tài liệu `doc/erp/kho/`.

Bản 0.5 (07/12/2026) sửa theo đợt rà soát lại giá, sản phẩm, kho: thêm loại giao dịch còn thiếu, hàng nhập khẩu đi đường,
chủ sở hữu hàng tại kho nơi gia công, kiểm kê cuối năm theo pháp nhân, cọc nhãn (mục 3.12 đến 3.14), năm tính năng SX-KHO-51 đến
55; ghi các bẫy công thức của sổ tồn. Bảng điểm rà soát ở
[`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md).

Viết tắt: NL = nguyên liệu; BTP = bán thành phẩm (ruột); VTBB = vật tư bao bì; TP = thành phẩm; NCC GC = nhà cung cấp gia công; ĐP = điều phối; QLDL = quản lý dữ liệu; QLSX = quản lý sản xuất; KD = kinh doanh; P TCKT = phòng Tài chính kế toán; BĐM = bảng định mức; LSX = lệnh sản xuất; ĐMH = đơn mua hàng; YCMH = yêu cầu mua hàng; NSX = ngày sản xuất; HSD = hạn sử dụng; NB = sổ nội bộ; XLSC = xử lý sự cố.

---

## 1. Mục đích và người dùng

### 1.1. Mục đích

1. Biết **tại từng kho, của từng thương hiệu, từng mã hàng đang có bao nhiêu**, trong đó bao nhiêu dùng được ngay, bao nhiêu đang giữ cho đơn chưa sản xuất, bao nhiêu là hàng lỗi.
2. Trả lời nhanh câu hỏi của điều phối thành phẩm khi có đơn: **đủ VTBB chưa, đủ NL / BTP chưa**, thiếu thì chuyển kho, mua hay phối.
3. Ghi đủ mọi lần hàng vào, hàng ra tại kho NCC GC, kèm chứng từ (phiếu có chữ ký hai bên, ảnh), để **đối chiếu tồn với NCC GC** hằng tháng hoặc theo đơn và quyết toán hao hụt.
4. Kiểm soát **hao hụt, hư hỏng, tồn lâu, phí lưu kho**; cảnh báo dưới mức tồn an toàn và đề xuất số lượng đặt theo MOQ.
5. Cung cấp **giá trị tồn** và số liệu nhập xuất cho giá vốn, công nợ và kế toán (hai sổ: nội bộ và thuế).

### 1.2. Người dùng và vai trò

| Vai trò | Làm gì ở phần Kho | Sổ / sheet đang dùng |
|---|---|---|
| Điều phối VTBB (ĐP VTBB) | Chủ sổ kho VTBB: nhập, xuất cho sản xuất theo đơn, xuất ngoài sản xuất, chuyển kho; khai Min / MOQ; duyệt *đủ VTBB* cho đơn; đối chiếu tồn VTBB với NCC GC; lập phiếu đề nghị nhập / xuất / chuyển / đưa vào chi phí | Tệp 4: NHẬP KHO VTBB, XUẤT KHO VTBB SX, XUẤT KHO VTBB NGOÀI SX, TỒN KHO, THÔNG TIN, DỮ LIỆU NCC, ĐỐI CHIẾU NCC, phiếu 1 đến 9; tệp BC VTBB |
| Điều phối NL / BTP (ĐP NL/BTP) | Chủ sổ kho NL, BTP: nhập (mua, sau phối), xuất NL đi phối, xuất BTP theo đơn TP, chuyển kho; theo dõi lô, NSX, HSD, kết quả Lab; duyệt *đủ NL / BTP* cho đơn; đối chiếu tồn BTP | Tệp 3: Nhập kho NLBTP, 6. Xuất kho ngoài sản xuất, 6.1 Xuất kho theo ĐH thành phẩm, 4. DS PHỐI BTP, 4.1 LSX BTP, 8 / 8.1, 9 / 9.1, 10.x |
| Điều phối thành phẩm (ĐP TP) | Lên đơn TP; ghi số TP có sẵn tại kho NCC GC theo từng lần; ghi nhập, chuyển, trả, xuất xử lý TP; lập phiếu nhập kho TP, phiếu xuất bán | Sổ ĐIỀU PHỐI, NHẬP-XUẤT TP, BC tồn kho tại NCC GC |
| Quản lý dữ liệu (QLDL) | Nhận số từ các điều phối và từ NCC GC; đối chiếu tồn bốn nhóm (VTBB, BTP, TP, hàng lỗi); ghi phí lưu kho, hao hụt; gửi bộ chứng từ cho P TCKT; làm việc với NCC GC | Drive QLDL: tệp 1, 2, 5, 7 |
| Quản lý sản xuất (QLSX) | Duyệt phiếu, duyệt phương án thiếu hàng, ký biên bản đối chiếu (theo giấy ủy quyền), duyệt chính sách lưu kho | Chữ ký trên phiếu, cột duyệt |
| Kho (thủ kho NCC GC, kho Dr.Xanh, kho DEGO Cần Thơ) | Thực nhận, thực xuất; ký phiếu, chụp ảnh lô hàng; KCS thành phẩm khi nhận về | Phiếu giấy, ảnh, sổ KCS |
| Thu mua | Mua NL, BTP, VTBB; báo ngày hàng về, kho nhận, số hóa đơn, giá | Sổ *Thu mua trả kết quả* (đã có trên ERP) |
| Kinh doanh (KD) | Xem tồn theo thương hiệu; chốt điều chuyển, mua dự trù, bán giữa thương hiệu; duyệt phiếu có liên quan chi phí của thương hiệu | 9 / 9.1 Tồn kho Kinh doanh; báo cáo tồn |
| Kế toán (P TCKT), kế toán giá vốn | Nhận phiếu trong ngày để hạch toán trên Misa nội bộ và Misa thuế; xác nhận đủ tồn thuế; dùng giá trị tồn và giá nhập kho | Phiếu in; sổ giá nhập kho; sổ tồn có giá |
| Lab | Test ngoại dạng, hàm lượng trước khi cho nhập thực tế; giám định hàng lỗi | Cột LAB TEST, phiếu yêu cầu test |
| Xử lý sự cố (XLSC) | Ghi chuyển hàng lỗi giữa các kho và trạng thái | LỊCH SỬ TỪ SỰ CỐ, YÊU CẦU XỬ LÝ LẠI |

---

## 2. Khái niệm và quy tắc kho của phòng Sản xuất

### 2.1. Các loại kho

Danh mục kho nằm ở sheet *DATA 1* (cột *Tên kho viết tắt*, *Mã kho*, *Thông tin nhận*, *Địa chỉ kho*, *Định nghĩa*; mã kho ghi chú *Lấy từ Misa*).

| Loại kho | Ví dụ trong danh mục | Ý nghĩa |
|---|---|---|
| Kho của DEGO tại Cần Thơ, chia theo loại hàng | `BTP_DEGO` (KHO BTP_DEGO CT), `TP_DEGO`, `VTBB_DEGO`, `NL_DEGO` | Kho BTP, TP, VTBB, NL của nhà máy DEGO Cần Thơ |
| Kho lỗi của DEGO | `XL_DEGO` (KHO NCCXL_DEGO CT) | Kho hàng lỗi của nhà máy DEGO Cần Thơ |
| Kho thành phẩm thương mại | `MEKONG` (KHO CHINH _ MK), `XL_MEKONG` | Kho chính Dr.Xanh (thành phẩm) và kho Dr.Xanh thu hàng lỗi, hỏng từ khách về |
| Kho tại NCC GC | `An Nông` (KHO NCC_ANNONG), `Hà Long`, `Yamato`, `Basel`, `Đại Tâm`, `Âu Việt`, `ATC`, `Dubai`, `Thái Nông`, `Niềm Tin Việt`, `Adu`, `Thu Loan`, `Agri Future` | Hàng của DEGO gửi tại kho NCC GC; mỗi NCC một kho |
| Kho lỗi tại NCC GC | `XL_An Nông` (KHO NCCXL_ ANNONG), `XL_Hà Long`, `XL_Basel`, `XL_Niềm Tin Việt`... | Kho chứa hàng lỗi tại từng NCC GC; một số kho mới khai tên, ghi *Bổ sung kho sau* |
| Kho sản xuất VTBB | `KHO SX_VTBB` | Kho sản xuất vật tư bao bì (chưa có định nghĩa) |
| Kho ảo trong luồng sự cố | `(Phát sinh)`, `(Tiêu hủy)`, `(Xuất chi phí)`, `<NCC>_lỗi`, `<NCC>_Sử dụng` | Dùng ở sổ chuyển hàng lỗi để thể hiện điểm đầu, điểm cuối |
| Kho khác gặp trên sổ sự cố và sổ điều phối | kho của một nơi gia công mới, kho sàn giao dịch BVTV, kho một khách thương mại, kho lỗi của kho thương mại | Chưa có trong danh mục *DATA 1*; cần khai trước khi nạp số (vòng 3) |
| Hàng đi đường, kho cảng | (chưa có) | Hàng nhập khẩu đã thuộc DEGO nhưng chưa về kho: đi đường (ví dụ 25 ngày) hoặc nằm cảng (có hàng tới 120 ngày). Đề xuất hai kho ảo *Đi đường*, *Kho cảng* (SX-KHO-51) |

Quy tắc đặt mã kho rút ra: `KHO NCC_<TÊN NCC>` cho kho thường tại NCC GC; `KHO NCCXL_<TÊN NCC>` cho kho lỗi cùng NCC; kho DEGO theo mẫu `KHO <LOẠI HÀNG>_DEGO CT`. Tên viết tắt thêm tiền tố `XL_` cho kho lỗi. Danh mục hiện có tên kho trùng nghĩa (ví dụ *Agri Future* và *kho nhà cung cấp AGRIFUTURE* cùng một mã kho), sổ tồn phải có cột *Kho đã chuẩn hóa* để gộp.

Chính sách kho theo NCC GC (cùng sheet *DATA 1*): có hay không **phí lưu kho**, chi tiết phí và đơn vị tính phí (ví dụ theo pallet / m² mỗi tháng, hoặc theo thùng mỗi ngày), **% hao hụt cho phép** (ví dụ *theo thực tế*, 0, ±3%, 3%), số ngày sản xuất. Sổ VTBB (khối 2 sheet *THÔNG TIN*) ghi % hao hụt chi tiết hơn: theo **NCC × thương hiệu × nhóm VTBB**, kèm ghi chú chính sách. Ô % hao hụt đang trộn chữ và số (*theo thực tế*); ERP tách thành số + cờ *theo thực tế*.

**Chủ sở hữu hàng tại kho nơi gia công**: kho nơi gia công có thể chứa hàng của DEGO, hàng **khách mang sang** (vật tư, nguyên
liệu của khách) và hàng **của chính nơi gia công** dùng cho đơn DEGO. Chỉ hàng của DEGO vào tồn và giá trị tồn; hàng của khách
theo dõi số lượng riêng (SX-KHO-52).

### 2.2. Khóa của tồn kho

Mọi sổ tồn khớp dữ liệu theo **ba trường: Kho + Thương hiệu + Mã hàng**. Tên hàng và đơn vị tính chỉ để hiển thị, không dùng để khớp (hướng dẫn ghi rõ lý do: tránh lỗi gõ khác nhau giữa các sheet).

- **Thương hiệu** là chủ hàng nội bộ: IDA, ABA, DEGO, DR XANH, BAMBOO, N2SBIO, LAB, và giá trị **Dùng chung** (NL chưa gắn cho thương hiệu nào). Cùng một mã ở cùng một kho có thể thuộc nhiều thương hiệu, mỗi thương hiệu một dòng tồn.
- Với NL / BTP, sổ chi tiết còn theo **lô**: số lô, ngày sản xuất, hạn sử dụng, số CAS, kết quả Lab, trạng thái *Sử dụng được / Không sử dụng được*.
- Với BTP, tên hàng đi kèm **dòng V** (V1, V2... — dòng công thức; có dòng V sản xuất và dòng V kinh doanh) và **màu**. Phiếu nhập giữ cả dòng V kinh doanh và dòng V sản xuất.
- Khóa dùng **mã kho**, không dùng tên kho (sổ hiện khớp bằng tên nên kho trùng nghĩa bị tách đôi). Công thức tồn trên sổ chỉ chạy tới một số dòng cố định; ERP không có giới hạn này.
- **Mượn hoặc chia hàng giữa thương hiệu** đang ghi bằng cặp chuyển kho cùng kho, khác thương hiệu; hai thương hiệu có hai đơn giá khác nhau cho cùng một mã. ERP ghi thành giao dịch *chuyển thương hiệu* (một phiếu, hai dòng), đơn giá theo bên chuyển đi (tệp 13 mục 4.7). Mượn có phải trả lại không: vòng 3.

### 2.3. Loại tồn

| Loại tồn | Định nghĩa theo nguồn | Dùng để |
|---|---|---|
| Tồn thực tế | Nhập thực tế trừ xuất thực tế; hàng đã phát sinh và đã trừ thật | Số chính để đối chiếu với NCC GC |
| Tồn tạm | Lượng nhập tạm, xuất tạm: đã phát sinh nhưng chưa nhập / xuất thật vì chưa kiểm duyệt hoặc chưa chốt số cho đơn | Biết phần đang treo |
| Tồn lỗi | Hàng nhập lỗi / hư hỏng trừ hàng đã xuất xử lý lỗi | Theo dõi kho lỗi |
| Tồn có thể sản xuất | Phần còn dùng được cho đơn mới, sau khi trừ lượng đã giữ cho đơn chưa sản xuất | Trả lời *đủ hay thiếu* cho đơn |
| Tồn trừ đơn chưa sản xuất | Tồn sau khi trừ *xuất tạm* và *đơn chờ xuất* (sheet *TỒN KHO MẪU 9.10*: Còn thiếu = Tồn − Xuất tạm − Đơn chờ xuất) | Cân đối hàng khi chưa đủ cho đơn |
| Tồn SX và tồn KD | Hai sổ tồn BTP cùng cấu trúc: một sổ trừ theo **quy cách thực tế sản xuất**, một sổ trừ theo **quy cách kinh doanh nắm** (ví dụ chai 450 ml đóng tối ưu 435 ml) | SX biết lượng ruột thật; KD biết lượng theo quy cách đã cam kết |
| Tồn nội bộ và tồn thuế | Sổ trên Drive là **dữ liệu nội bộ**, *chưa bao gồm dữ liệu thuế*. Tồn thuế nằm ở Misa Thuế theo từng pháp nhân | Kiểm đủ cả hai phía trước khi duyệt đơn, chuyển kho, xuất bán |

Lưu ý: ba nguồn định nghĩa **tồn có thể sản xuất** chưa trùng nhau (xem câu hỏi 3 ở mục 9).

Bẫy công thức trên sổ (rà soát 07/12):

1. Cột *Tồn (Tạm)* = đầu kỳ + tổng nhập − tổng xuất là **tồn gộp** cả thực tế, tạm, lỗi; không phải tồn tạm. **Min và MOQ phải
   so với tồn có thể sản xuất**, không so với cột này.
2. Sổ tồn NL / BTP (sheet 8.1, 9.1): hai cột cộng xuất thực tế, xuất tạm đang lỗi tham chiếu nên rỗng, tức sổ **không trừ
   xuất**. Không dùng số cuối của hai sheet này làm số dư đầu kỳ khi chuyển dữ liệu (SX-KHO-07).
3. Sổ NL / BTP tính *Xuất xử lý hàng lỗi* vào cả nhóm xuất thực tế lẫn nhóm xuất lỗi, nên **trừ hai lần**. Sổ VTBB thì đúng (chỉ
   nhóm lỗi). Luật ERP: **mỗi loại giao dịch thuộc đúng một nhóm tồn**.
4. Hai sổ tồn Sản xuất (9.1) và Kinh doanh (8.1) đều đọc khối số của Kinh doanh; khối của Sản xuất không ai đọc.
5. Sổ VTBB: xuất thực tế gồm chuyển kho, cho / tặng, mẫu thử, hao hụt / đổ bỏ, khác, xuất hoàn thành nhưng **không có xuất
   bán**; nếu đúng vậy thì xuất bán VTBB không trừ tồn (vòng 3).
6. Sổ VTBB ghi *tồn thực tế và tồn lỗi đều tính phí lưu kho*; trạng thái Min / MOQ có ba giá trị *Đủ*, *Dưới MOQ*, *Dưới Min*;
   tồn âm tô đỏ; cột *sheet giao dịch cuối* để dò lỗi.

### 2.4. Loại giao dịch

Danh mục phân loại giao dịch dùng chung cho VTBB và NL / BTP (sheet *DATA 1*, có cột diễn giải). Mỗi loại thuộc một **chiều** (nhập hay xuất) và một **nhóm tồn** (thực tế, tạm, lỗi).

**Nhập**

| Phân loại | Diễn giải của phòng Sản xuất | Nhóm tồn |
|---|---|---|
| Nhập mua | Mua NL / BTP, VTBB **đã kiểm duyệt** đúng chất lượng | Thực tế |
| Nhập sau phối | BTP có được sau khi đem NL đi phối (chỉ NL / BTP) | Thực tế |
| Nhập chuyển kho | Chuyển từ NCC GC này sang NCC GC khác | Thực tế (không tính vào giá trị nhập) |
| Nhập cho / tặng | Nhận hàng cho tặng từ NCC khác | Thực tế |
| Nhập đổ thu / dư sau sản xuất | Hàng lấy lại sau khi đã xuất sản xuất, hoặc đổ thu | Thực tế |
| Nhập khác | Phát sinh không thuộc các loại còn lại | Thực tế |
| Nhập tạm | Mua về **chưa kiểm duyệt**, nhập tạm đợi xử lý | Tạm |
| Nhập lỗi / hư hỏng | Hàng phát hiện lỗi, hư hỏng | Lỗi |
| Nhập đầu kỳ | Chuyển hàng dùng được từ cuối kỳ trước sang đầu kỳ mới | Thực tế (số dư đầu) |
| Nhập đầu kỳ lỗi | Chuyển hàng không dùng được sang đầu kỳ mới | Lỗi (số dư đầu) |
| Nhập hàng đổi (đề xuất thêm) | Nhà cung cấp giao hàng thay cho hàng đã trả | Thực tế |
| Điều chỉnh tăng (đề xuất thêm) | Chốt số sau đối chiếu, sau kiểm kê; thay cho việc giấu hao hụt, đóng dư trong ô số lượng | Thực tế, có lý do |

**Xuất ngoài sản xuất**

| Phân loại | Diễn giải | Nhóm tồn |
|---|---|---|
| Xuất chuyển kho | Chuyển từ NCC GC này sang NCC GC khác | Thực tế (không tính vào giá trị xuất) |
| Xuất cho / tặng | Xuất hàng cho tặng NCC khác | Thực tế |
| Xuất mẫu thử | Đem NL / BTP, VTBB đi test hoặc làm mẫu | Thực tế |
| Xuất tạm | Xuất hàng chưa kiểm duyệt, đợi xử lý | Tạm |
| Xuất xử lý hàng lỗi / hư hỏng | Xuất sau khi phát hiện hàng lỗi, hư hỏng | Lỗi |
| Xuất hao hụt / đổ bỏ | Hao hụt phát hiện khi đối chiếu cuối tháng, **trong mức hao hụt đã thỏa thuận**; đổ bỏ do sự cố đã tìm được nguyên nhân | Thực tế, đánh dấu là hao hụt |
| Xuất khác | Phát sinh không thuộc các loại còn lại | Thực tế |
| Xuất NL phối BTP | Đem NL đi phối BTP tại NCC GC (chỉ NL / BTP) | Thực tế |
| Xuất bán | Xuất bán giữa các thương hiệu, công ty thuế; xuất bán cho NCC GC khi NCC làm lỗi hoặc làm mất hàng | Thực tế |
| Xuất trả nhà cung cấp (đề xuất thêm) | Trả hàng mua lỗi hoặc sai cho nhà cung cấp; đi cặp *Nhập hàng đổi* | Thực tế hoặc lỗi theo hàng trả |
| Điều chỉnh giảm (đề xuất thêm) | Như điều chỉnh tăng | Thực tế, có lý do |

**Xuất theo đơn hàng thành phẩm** (trạng thái của dòng xuất theo đơn)

| Phân loại | Diễn giải |
|---|---|
| Xuất SX tạm | Xuất cho sản xuất nhưng **chưa chốt số lượng chính xác** cho đơn |
| Xuất sản xuất | Đã xuất cho đơn hàng |
| Xuất hoàn thành | Đơn hoàn thành: chuyển trạng thái từ xuất sản xuất hoặc xuất tạm sang hoàn thành |
| Hủy đơn | KD báo hủy đơn; số lượng đơn đổi về 0 |
| Chưa đủ BTP | Chưa đủ BTP để đóng đơn (chỉ NL / BTP) |
| BTP NCC - không tồn kho | BTP của NCC GC, mua theo đơn, không qua tồn kho của DEGO |
| Đơn hàng đã trừ thực tế | BTP đã được trừ theo lượng thực tế |
| BTP NCC đã dự trù mua | BTP dự trù hoặc mua từ NCC GC |

**Thành phẩm** (sổ NHẬP-XUẤT TP): 1. Nhập TP, 2. Nhập mẫu, 3. Nhập dư, 4. Chuyển kho, 5. Trả hàng, 6. Xuất xử lý, 7. Nhập sau xử lý. Mã số trạng thái này lệch giữa các sheet nhập và xuất TP. Nhập TP còn chia theo **nguồn số lượng**: hàng cấn trừ, hàng mới, **chiết khấu bằng hàng**, mẫu; phần chiết khấu bằng hàng và mẫu có giá 0.

**Các điểm lệch của danh mục loại giao dịch** (rà soát 07/12):

- *DATA 1* bản mới và bản cũ cùng tồn tại, khác nhau vài loại; có hai loại cùng tên *Xuất tạm* (ngoài sản xuất và theo đơn).
- Sheet *DATA MỚI* của sổ VTBB có bộ trạng thái xuất theo đơn thứ tư: *Chưa xuất*, *Xuất tạm*, *Xuất sản xuất*, *Hủy - không
  xuất* (vòng 2 đã hỏi ba bộ kia).
- Sổ sự cố có 12 trạng thái chuyển hàng lỗi, trong đó có *Nghi ngờ lỗi*, *Đã đổ thu BTP*, *Khách hàng tự xử lý*, *Trả trừ công
  nợ*; danh sách đủ ở SX-KHO-26.
- **Nhập cho / tặng** (vào tồn thực tế, ví dụ dữ liệu: 100 chai nhận tặng) khác **mẫu cho tặng** (không quản tồn, SX-KHO-27):
  hàng tặng dùng được cho sản xuất thì là *Nhập cho / tặng*; mẫu chỉ để test, chụp, lưu thì ghi sổ mẫu.
- **Pha lại BTP** (dòng V1 thành V2): ghi bằng cặp *Xuất NL phối BTP* (BTP cũ) và *Nhập sau phối* (BTP mới), không sửa mã trên
  dòng tồn.

**Giao dịch chứng từ đi kèm** (không phải loại tồn riêng, nhưng phát sinh phiếu): xuất bán nội bộ, yêu cầu xuất hóa đơn, đưa vào chi phí, xuất hủy, chuyển kho nội bộ.

### 2.5. Quy tắc mã hàng, mã phiếu

| Đối tượng | Quy tắc rút từ nguồn | Ví dụ |
|---|---|---|
| Mã VTBB | Ba ký tự đầu cho biết loại: CPT / CHT / CET... chai, lọ; NAP nắp; THC / THI / THA thùng; HOP hộp; NHG / NTN / NDT / TEM nhãn, tem; BAO / TUI túi; VT0 khác | CPT0009, NAP0156, THC0072, NHG4995 |
| Mã NL | NLT + số (nguyên liệu), NA + số (phụ gia) | NLT0004, NA0001 |
| Mã BTP | BTPR = BTP ruột do DEGO chuẩn bị; BTPM = BTP mua của NCC GC | BTPR0124, BTPM0047 |
| Mã thành phẩm | HH + số | HH4995 |
| Mã BĐM VTBB | `VT_<Mã HH>_<số thứ tự 2 chữ số>` | VT_HH4995_01 |
| Mã BĐM BTP | `<tên rút gọn>_<mã màu>_<dòng V>_<số thứ tự>`; mã màu hai chữ (ĐO, TR, HO, CA, VA, TI, XD, XL, ĐE) | CT3.6_XL_V2_02 |
| Mã lệnh phối BTP | `BTP<số>/<năm>` hoặc `BTP<số>/<năm>/<thương hiệu>-<NCC>` | BTP09/2026; BTP132/2026/IDA-HL |
| Mã đơn TP | Tiền tố thương hiệu + TP + ngày ddmmyy + số thứ tự | ATP25062603, ITP02062602 |
| Số phiếu đề nghị | `<số thứ tự>/<ddmm>` | 01/0605 |
| Mã sự cố, mã yêu cầu xử lý lại | ISC. + ngày + số; IYC. + ngày + số | ISC.0201261, IYC.0801261 |
| Mã nối phiếu mua | Số nguyên do người nhập gán, dùng để gom các dòng nhập kho lên một phiếu in | 1 |

Mã vật tư của NCC GC khác mã DEGO (ví dụ NCC dùng TUIDA00159 cho nhãn mà DEGO gọi NTN3458; BTIDA00015 cho BTP DEGO gọi BTPR0030), nên có **bảng ánh xạ mã DEGO, mã NCC theo từng NCC GC** (hiện mới đủ cho Hà Long). Ánh xạ là **nhiều - một**: một mã DEGO có thể ứng với nhiều mã NCC, và có mã NCC **mang trạng thái** (hàng lỗi, hàng đổ thu là mã riêng phía NCC). Nơi gia công còn có mã thành phẩm riêng (dạng `TP` + viết tắt + số).

### 2.6. Thời điểm ghi nhận và các mốc bắt buộc

1. **Xuất nội bộ cho sản xuất được ghi nhận khi NCC GC có thành phẩm** (ghi chú đầu sheet *XUẤT KHO VTBB SX*). Trước thời điểm đó, lượng cần cho đơn nằm ở trạng thái *xuất SX tạm*.
2. Phiếu xuất BTP / VTBB phải **lập trước hoặc cùng ngày lệnh sản xuất**.
3. Phía thuế: nếu có bán VTBB cho NCC GC thì xuất bán **ngay khi duyệt đơn**; ngày có hàng QLDL so số đã xuất với số thực sản xuất (thiếu thì xuất bổ sung, dư thì để đơn sau hoặc NCC xuất trả).
4. Nhập mua chỉ ghi **nhập thực tế** khi hàng đã kiểm duyệt; chưa có kết quả thì ghi **nhập tạm**. Thời gian test: ngoại dạng 1 đến 2 ngày, hàm lượng 14 ngày; mỗi lần lấy 2 đến 4 mẫu và lưu mẫu đối chiếu.
5. Ngày sản xuất in trên bao bì NL phải **trước hoặc bằng ngày nhận hóa đơn NL**.
6. Chuyển kho: báo NCC **trước 1 ngày**; **trong ngày** phải nhận bản chụp phiếu có chữ ký hai bên và gửi P TCKT.
7. Đối chiếu tồn với NCC GC: **hằng tháng** hoặc theo đơn; cuối tháng có thể lưu ảnh sổ tồn để đối chiếu về sau. Dự trù NL / BTP định kỳ ngày 15.
8. HSD thành phẩm = NSX + 2 năm; HSD còn lại = HSD − ngày giao dịch.
9. NSX của BTP: nếu NCC cung cấp thì lấy theo NCC; nếu không thì lấy theo NSX của NL và yêu cầu NCC đóng theo ngày đó.
10. **Hóa đơn từng phần, hóa đơn về trước hàng**: một lần nhận có thể có nhiều hóa đơn và ngược lại; hóa đơn có thể về trước
    hàng. Dòng nhập giữ số hóa đơn riêng, một hóa đơn nối nhiều dòng nhập.
11. **Giao thẳng kho nơi gia công**: hàng mua giao thẳng tới kho nơi gia công, không qua kho DEGO; phiếu nhập ghi kho nơi gia
    công, kèm ảnh phiếu nơi gia công ký.
12. **HSD còn lại** đang có hai định nghĩa (theo ngày giao dịch và theo ngày hôm nay); ERP dùng theo ngày hôm nay cho cảnh báo,
    theo ngày giao dịch cho lịch sử.

### 2.7. Dung sai kỹ thuật ảnh hưởng tới số kho

- **Sai số phối chế** (hàm lượng hoạt chất so với đăng ký): đến 2,5% khối lượng thì ±15% (dạng lỏng) hoặc ±25% (dạng rắn); trên 2,5 đến 10% thì ±10%; trên 10 đến 25% thì ±6%; trên 25 đến 50% thì ±5%; trên 50% thì ±2,5%. BTP phối xong nằm trong sai số thì chuyển *có BTP*; vượt thì báo QLSX.
- **Sai số chiết rót và đóng tối ưu thể tích**: mỗi mức thể tích có khung sai số cho phép và thể tích chốt đóng (ví dụ nhãn 450 ml chốt đóng 440 ml; một số sản phẩm chốt 97,5% thể tích chai). Phần chênh giữa quy cách thực đóng và quy cách KD nắm đang được đưa vào chi phí KD. Đây là lý do có hai sổ tồn SX và KD.
- **Số lượng gửi NCC lớn hơn số KD đặt** vì cộng mẫu Lab (ví dụ đặt 200 thì gửi 202; phía BTP cộng 1 đơn vị). Phần dư này là mẫu, không phải hao hụt. Các sổ đang dùng bốn công thức khác nhau; công thức thống nhất đề xuất ở tệp 11 mục 4.9.
- **Hao hụt nhãn** thực tế 5 đến 10 %; hao hụt bao bì vượt 2 % thì cấn trừ công nợ nơi gia công; phí lưu bãi sau 2 ngày và phí bốc xếp do bên nào chịu theo hợp đồng.

---

## 3. Quy trình hiện tại

### 3.1. Nhập kho VTBB

| | |
|---|---|
| Ai làm | Thu mua báo ngày hàng về; kho NCC GC nhận và ký; ĐP VTBB ghi sổ; QLDL nhận dữ liệu giá |
| Sheet / phiếu | *NHẬP KHO VTBB*; *DATA THU MUA TRẢ KQ* (nguồn tra); *5. Phiếu đề nghị nhập*; *1. Phiếu đề nghị mua hàng hóa dịch vụ* |
| Đầu vào | Ngày nhập, phân loại nhập, kho, thương hiệu, mã VTBB, lượng nhập, mã ĐMH (mã đơn Misa), mã đơn KD nếu có |
| Đầu ra | Dòng nhập trong sổ giao dịch; tồn tăng theo nhóm tồn của phân loại; giá nhập cho giá vốn |

Các bước:

1. Thu mua mua hàng theo đề nghị, báo kho NCC GC nhận, ngày hàng về (trong ngày hoặc trước 1 ngày).
2. Kho nhận hàng, gửi chứng từ có chữ ký hai bên và ảnh lô hàng.
3. ĐP VTBB ghi một dòng nhập: chọn phân loại, kho, thương hiệu; gõ mã hoặc chọn tên VTBB (tên và ĐVT tự hiện); nhập lượng; **nhập mã ĐMH**.
4. Từ mã ĐMH, sổ tự tra từ kết quả mua của Thu mua: đơn vị nhận hóa đơn, số hóa đơn, tên trên hóa đơn, tên NCC, ngày thu mua. **Giá đã gồm VAT và vận chuyển** được tra theo bốn điều kiện cùng lúc: ngày nhận thực tế, mã VTBB, số lượng đã nhận, mã ĐMH; không khớp thì hiện *Không tìm thấy*.
5. Đính ảnh phiếu nhập kho của NCC GC.
6. Nếu là nhập chuyển kho: ghi tài xế, số xe, đơn vị làm việc với NCC, ghi chú trên phiếu gửi NCC.
7. Gán *mã nối* để gom các dòng lên một phiếu đề nghị in.

Trường hợp đặc biệt theo QT9: mua VTBB ngay tại NCC GC đang sản xuất khi thiếu (trình KD loại và giá, khai mã, lập phiếu mua và BĐM thay đổi gửi QLDL); nhập từ dư sản xuất phía thuế (QLDL yêu cầu NCC xuất bán lại, lập phiếu nhập kèm LSX).

### 3.2. Nhập kho NL / BTP

| | |
|---|---|
| Ai làm | Thu mua hoặc QLDL (bên mua); kho NCC GC; Lab; ĐP NL/BTP ghi sổ |
| Sheet / phiếu | *Nhập kho NLBTP*; *5.2 Điều phối ĐH NLBTP*; phiếu đề nghị nhập kho BTP; phiếu yêu cầu test của Lab |
| Đầu vào | Số phiếu yêu cầu, ngày nhập, phân loại, kho, thương hiệu, mã NL / BTP, lượng, giá, số lô, NSX, HSD, số CAS, kết quả Lab, hàm lượng thực tế, đơn vị nhận hóa đơn, mã số yêu cầu |
| Đầu ra | Dòng nhập theo lô; tồn thực tế hoặc tồn tạm; thành tiền = lượng × giá |

Các bước:

1. Thu mua báo ngày hàng về; kho gửi chứng từ ký hai bên, ảnh lô hàng, nhãn, **biên bản cân tổng khối lượng**.
2. Lấy mẫu gửi Lab (ngoại dạng, hàm lượng; tiêu chí gồm mã CAS). Chưa có kết quả thì ghi *Nhập tạm*; đạt thì chuyển *Nhập mua*; không đạt thì sang *Nhập lỗi / hư hỏng* và mở sự cố hoặc đổi trả.
3. Ghi dòng nhập: mã kho tự tra từ tên kho; tên hàng, dòng V, màu tự tra từ mã; nhập lượng, giá (cột giá ghi chú *Giá vốn sản xuất*), số lô, NSX, HSD, số CAS.
4. Đơn mua giao nhiều lần: sổ điều phối đơn NL / BTP ghi tới 3 lần nhập (ngày, số lượng), tổng đã nhập, HSD còn lại (ngày).
5. Mua qua QLDL có hai kiểu: mua từ NCC GC này chuyển sang NCC khác, Lab hoặc kho khác (QLDL lập đề nghị chuyển kho); mua BTP đóng trực tiếp tại NCC GC.
6. Chứng từ kèm: phiếu đề nghị mua, phiếu nhập kho mua, COA hoặc phiếu kiểm tra chất lượng, hợp đồng, hóa đơn, phiếu kiểm soát chất độc.

Nhập từ *đổ thu / dư sản xuất* có trong danh mục phân loại nhưng quy trình ghi **chưa xây dựng**. Hàng cho tặng tại NCC: ký nháy đối chiếu trên Misa nội bộ rồi cập nhật sổ.

### 3.3. Phối BTP (xuất NL, nhập BTP sau phối)

| | |
|---|---|
| Ai làm | ĐP NL/BTP lập; QLSX duyệt; QLDL gửi lệnh phối cho NCC và đối chiếu công nợ phí phối |
| Sheet / phiếu | *4. DS PHỐI BTP*; *4.1 LSX BTP* (lệnh sản xuất bán thành phẩm); *6. Xuất kho ngoài sản xuất* (phân loại *Xuất NL phối BTP*); *Nhập kho NLBTP* (phân loại *Nhập sau phối*) |
| Đầu vào | Mã lệnh phối, NCC, mã BĐM BTP, số lượng BTP cần phối |
| Đầu ra | Lượng NL thực xuất, lượng BTP thực phối, chênh lệch; BTP vào tồn |

Các bước:

1. Kiểm pháp lý và số lượng; lập yêu cầu phối: chọn mã BĐM thì BTP cần phối, dòng V, màu và danh sách NL tự hiện.
2. Lượng NL cần = định mức NL cho 1.000 lít (kg) BTP × số lượng BTP cần phối / 1.000.
3. Xuất NL đi phối: dòng xuất phân loại *Xuất NL phối BTP*, gắn mã lệnh phối (mã NL và lượng xuất tự lấy theo lệnh phối). Trạng thái dòng: *Chưa gửi lệnh phối*, *Đã gửi lệnh phối chờ nhập kho*, *Hoàn thành*; trạng thái chứng từ: *Chưa gửi*, *Đã gửi*.
4. NCC phối xong: ghi lượng BTP thực phối được; chênh lệch NL = lượng cần − lượng thực xuất; chênh lệch BTP = số cần phối − số thực phối. Trong sai số cho phép thì nhập kho BTP (*Nhập sau phối*) và trạng thái đơn chuyển *có BTP*; vượt thì báo QLSX.
5. Lập đề nghị nhập kho BTP và nhập phí phối; QLDL đối chiếu công nợ, nhận hóa đơn phối trộn (cột *Đơn vị nhận hóa đơn phối trộn*).
6. Tiến độ lệnh phối: *Chưa gửi lệnh*, *NCC đang phối*, *Hoàn thành*.

### 3.4. Xuất VTBB cho sản xuất theo đơn thành phẩm

| | |
|---|---|
| Ai làm | ĐP TP lên đơn và ghi số TP có hàng; ĐP VTBB duyệt và ghi xuất; QLDL gửi bộ chứng từ cho P TCKT |
| Sheet / phiếu | *ĐIỀU PHỐI* (bản chép từ sổ ĐP TP, có khối *Duyệt vật tư bao bì trả về ĐP*); *BDM VTBB*; *XUẤT KHO VTBB SX*; phiếu đề nghị xuất kho |
| Đầu vào | Mã đơn TP, mã BĐM VTBB, kho xuất, phân loại |
| Đầu ra | Trạng thái *đủ VTBB* trả về ĐP TP (ngày đủ nội bộ, ngày đủ thuế, ngày duyệt, mã BĐM nội bộ và thuế); các dòng xuất tạm, xuất thực tế |

Các bước:

1. Nhận đơn mới trên sổ điều phối; lấy mockup; xác định BĐM VTBB của mã hàng (lập mới nếu chưa có, trình QLSX ký *Phiếu BĐM VTBB TP*).
2. Trên sheet xuất: chọn phân loại và kho, **nhập mã đơn** thì thông tin đơn tự hiện (NCC, ngày yêu cầu, thương hiệu, mã hàng, tên pháp lý, ĐVT, SL KD đặt, SL đặt NCC); **nhập mã BĐM** thì bung ra từng VTBB với định mức trên một thành phẩm.
3. Tổng VTBB cần xuất = định mức × số lượng đặt NCC. ĐP VTBB chốt lại số cần sản xuất (nhập tay, làm tròn theo thực tế).
4. Kiểm tồn: đủ thì trả trạng thái *Đủ VTBB* kèm số tồn (nội bộ và thuế). Tồn ở kho hoặc công ty khác: đề xuất chuyển kho hoặc xuất bán nội bộ. Hết tồn: báo KD đổi VTBB hoặc mua.
5. Khi đơn được duyệt, dòng ở trạng thái **Xuất SX tạm**: lượng VTBB đang xuất tạm = số TP chưa sản xuất × định mức.
6. NCC GC có thành phẩm (tối đa 3 lần: ngày và số lượng TP mỗi lần): lượng VTBB xuất thực tế lần i = định mức × số TP lần i. Lượng tạm giảm tương ứng.
7. Ngày NCC có hàng: lập đề nghị xuất kho VTBB gửi QLDL (trước hoặc cùng ngày LSX); đính ảnh chứng từ xuất.
8. Đơn xong: chuyển *Xuất hoàn thành*. Đơn hủy: *Hủy đơn*, số lượng về 0.
9. Sổ có cột **Cảnh báo xuất âm kho** và cột kiểm tra dòng xuất có khớp dòng BĐM hay không (*Đã khớp / Không tồn tại*), kèm ngày duyệt BĐM.

### 3.5. Xuất BTP cho sản xuất theo đơn thành phẩm

| | |
|---|---|
| Ai làm | ĐP NL/BTP |
| Sheet / phiếu | *6.1 Xuất kho theo ĐH thành phẩm*; sổ điều phối; phiếu đề nghị xuất kho BTP; LSX |
| Đầu vào | Mã kho xuất, mã đơn; quy cách thực tế (nếu đóng khác quy cách nhãn); tỷ trọng; số lô |
| Đầu ra | Trạng thái duyệt NL / BTP trả về ĐP TP; lượng BTP trừ thực tế và lượng xuất tạm, theo hai cách tính SX và KD |

Các bước:

1. Nhập mã đơn, các thông tin đơn tự hiện từ sổ điều phối (NCC, ngày, thương hiệu, mã hàng, tên pháp lý, dòng V, màu, ĐVT, SL thành phẩm, SL mẫu Lab, tổng SL gửi NCC).
2. Quy đổi nhu cầu BTP: tách số và đơn vị từ quy cách (ví dụ 350ml thành 350 và ml); tổng theo đơn vị nhỏ = quy cách × SL gửi NCC; đổi sang kg hoặc lít (chia 1.000 nếu đơn vị là ml hoặc gam) rồi nhân tỷ trọng.
3. Chọn **trạng thái duyệt**: *Đủ tồn*, *Chuyển kho*, *Mua*, *Tồn NCC*, *Chờ phối BTP*; ghi ngày đủ NL / BTP nội bộ và thuế, mã BĐM nội bộ và thuế, ngày sản xuất BTP, cấu thành nội bộ và thuế (bên mình, khách, NCC).
4. Khi NCC có TP: lượng trừ thực tế = tổng TP sẵn kho tại NCC (3 lần) × quy cách (dùng quy cách thực tế nếu có nhập, không thì quy cách nhãn), đổi về kg / lít. Lượng xuất tạm = (SL gửi NCC − TP đã có) × quy cách.
5. Hai khối số song song: *Số lượng thực tế trừ đơn theo Sản xuất* và *theo Kinh doanh* (mỗi khối một cột quy cách thực tế riêng).
6. Cảnh báo tiến độ: còn lại chưa sản xuất âm thì *CHƯA SX HẾT*; bằng 0 thì *SX ĐỦ ĐH*; dương thì *SX VƯỢT ĐH*.
7. Phân loại dòng: *Xuất SX tạm*, *Xuất hoàn thành*, *Hủy đơn*, *Chưa đủ BTP*, *BTP NCC - không tồn kho* (không trừ tồn của DEGO), *Đơn hàng đã trừ thực tế*.
8. Ngày NCC có hàng: lập đề nghị xuất kho BTP và LSX gửi QLDL; QLDL gửi P TCKT bộ chứng từ (phiếu xuất BTP / VTBB, hóa đơn NCC, phiếu nhập kho TP).

### 3.6. Xuất ngoài sản xuất

| | |
|---|---|
| Ai làm | ĐP VTBB hoặc ĐP NL/BTP lập; QLSX duyệt; KD duyệt khi liên quan chi phí thương hiệu |
| Sheet / phiếu | *XUẤT KHO VTBB NGOÀI SX*; *6. Xuất kho ngoài sản xuất*; *4. Phiếu đề nghị xuất*; *7. Phiếu đề nghị đưa vào chi phí*; *2. Phiếu đề nghị xuất bán nội bộ*; *3. Phiếu yêu cầu xuất hóa đơn* |
| Đầu vào | Ngày xuất, phân loại, kho, thương hiệu, mã, lượng, số hóa đơn, ghi chú, ảnh phiếu xuất, mã số phiếu; với NL / BTP thêm lô, giá, thành tiền, nhân sự yêu cầu, lý do gửi NCC, tài xế, số xe |
| Đầu ra | Dòng xuất; phiếu in gửi NCC và P TCKT |

Các nhánh:

1. **Xuất mẫu thử, cho tặng, xuất khác**: ghi dòng xuất, in phiếu đề nghị xuất kho (người nhận, địa chỉ giao, lý do, kho xuất; dòng hàng có SL yêu cầu và SL thực xuất, đơn giá, thành tiền, tiền bằng chữ).
2. **Hao hụt**: phát hiện qua kiểm kê định kỳ hoặc sản xuất thực tế; NCC xác định nguyên nhân; so với % hao hụt cho phép theo hợp đồng; chuyển sang kho lỗi / chờ xử lý. *Trong hạn mức*: lập *Phiếu đề nghị đưa vào chi phí* (khoản mục chi phí, công ty chịu) rồi ghi *Xuất hao hụt / đổ bỏ*. *Vượt hạn mức*: NCC đền hàng (chuyển từ kho lỗi về kho dùng sau khi QLDL ký với NCC) hoặc đền tiền (lập đề nghị xuất kho hao hụt, P TCKT theo dõi hoàn hoặc cấn trừ).
3. **Hư hỏng**: nhận hình, số lô, khối lượng, biên bản; chuyển kho lỗi; Lab giám định; phương án: tiếp tục dùng, **hủy** (NCC thuê đơn vị tiêu hủy, biên bản tiêu hủy, phiếu xuất hủy), hoặc **tái chế** (chỉ BTP, phải xác định lại công thức và pháp lý, có xác nhận của Pháp lý và P TCKT).
4. **Xuất chi phí theo yêu cầu bộ phận khác**: đối chiếu tồn nội bộ và thuế; cùng công ty thì xuất kho nội bộ; khác công ty thì xuất hóa đơn và xuất kho (thuế) hoặc xuất bán nội bộ (nội bộ).
5. **Xuất bán**: bán giữa các thương hiệu, công ty; bán cho NCC GC khi NCC đóng lỗi hoặc làm mất hàng.

### 3.7. Chuyển kho

| | |
|---|---|
| Ai làm | KD chốt; ĐP VTBB / ĐP NL/BTP hoặc QLDL thực hiện; QLSX duyệt; kho hai đầu ký |
| Sheet / phiếu | *6. Phiếu đề nghị chuyển* (kho xuất, kho nhập, phân loại, dòng hàng với SL yêu cầu và SL thực xuất; ký Trưởng bộ phận, Người lập, Kế toán); một dòng *Xuất chuyển kho* và một dòng *Nhập chuyển kho* trong sổ |
| Đầu vào | Loại hàng, số lượng, đơn liên quan, kho chuyển, kho nhận, phương án vận chuyển |
| Đầu ra | Tồn giảm ở kho xuất, tăng ở kho nhập; chứng từ cho P TCKT |

Các bước:

1. Lý do chuyển: theo đơn hàng; NCC yêu cầu rút vật tư; theo yêu cầu xử lý sự cố hoặc bộ phận khác.
2. KD chốt loại, số lượng, kho; chọn vận chuyển: xe công ty đặt riêng, xe công ty ghép chuyến, hoặc thuê ngoài qua Thu mua. Chuyển BTP giữa NCC thì Lab bảo đảm tiêu chí chất lượng; VTBB phải kiểm điều kiện lưu trữ.
3. Nhận thông tin tài xế, ngày, địa chỉ; báo NCC trước 1 ngày; gửi đề nghị xuất kho cho NCC xuất và đề nghị nhập kho cho NCC nhập.
4. Trong ngày nhận bản chụp có chữ ký hai bên; cập nhật **số thực** xuất, thực nhận.
5. Chứng từ theo quan hệ pháp nhân: cùng công ty lập phiếu đề nghị chuyển kho nội bộ; khác công ty lập phiếu yêu cầu xuất hóa đơn + xuất kho + nhập kho (sổ thuế) hoặc phiếu xuất bán nội bộ + xuất + nhập (sổ nội bộ). Nội bộ khác phần mềm Misa cũng dùng phiếu xuất bán.
6. Trạng thái dòng chuyển (NL / BTP): *Chốt chuyển kho, chờ vận chuyển*, *Đang vận chuyển*, *Hoàn thành*.
7. **Bán giữa các thương hiệu** (chỉ chuyển số liệu, hàng không di chuyển): KD chốt số lượng chia lại; kiểm tồn trên Misa thuế và Misa nội bộ; lập chứng từ nội bộ và thuế.

### 3.8. Nhận thành phẩm

| | |
|---|---|
| Ai làm | ĐP TP; tài xế; kho Dr.Xanh (KCS); QLDL |
| Sheet / phiếu | Sổ NHẬP-XUẤT TP; danh sách nhận hàng; kết quả KCS kho; phiếu đề nghị nhập kho TP; phiếu đề nghị xuất kho bán hàng |
| Đầu vào | Mã đơn, kho xuất (NCC GC), kho nhận, trạng thái giao dịch (1 đến 7), mã hàng, SL thùng và SL lẻ, mã lô, số hóa đơn, NSX, HSD, kết quả Lab, biển số, tài xế |
| Đầu ra | Tồn TP tại NCC GC và tại kho DEGO; trạng thái đơn; căn cứ xuất VTBB / BTP thực tế |

Các bước:

1. NCC báo có hàng; ĐP TP ghi ngày và số TP sẵn kho tại NCC (tối đa 3 lần). Số này là **mốc để trừ thực tế VTBB và BTP** ở mục 3.4, 3.5.
2. Lấy mẫu gửi Lab; đạt thì lên danh sách nhận hàng cho tài xế.
3. Kho nhận, KCS: SL yêu cầu nhận, SL thực nhận, NSX, số lô, HSD, phụ kiện đi kèm, ngoại dạng, chứng từ NCC khớp hay không, SL đạt, SL không đạt, nguyên nhân.
4. Lập phiếu đề nghị nhập kho TP (SL mới, SL mẫu; ô ký *Duyệt đủ VTBB*, *Duyệt đủ NL*).
5. Hàng dư: KD nhận thì ghi *Nhập TP*; KD chưa nhận thì chuyển sự cố.
6. Xuất bán cho công ty nội bộ bằng phiếu đề nghị xuất kho bán hàng (có thể nhiều lần).
7. Tồn TP tại NCC GC = Nhập TP + Nhập mẫu + Nhập dư − Chuyển kho + Trả hàng − Xuất xử lý + Nhập sau xử lý; theo dõi số ngày tồn tại NCC và HSD còn lại.

### 3.9. Đối chiếu tồn với NCC GC định kỳ

| | |
|---|---|
| Ai làm | ĐP VTBB, ĐP NL/BTP đối chiếu phần mình; QLDL tổng hợp bốn nhóm; QLSX duyệt và ký biên bản |
| Sheet / phiếu | *DỮ LIỆU NCC*, *ĐỐI CHIẾU NCC*, *ĐỐI CHIẾU CÁC LẦN*, *LỊCH SỬ ĐỐI CHIẾU* (cả tệp 3 và tệp 4); tệp *7. Đối chiếu tồn kho* của QLDL; biên bản xác nhận tồn kho; biên bản kiểm tra và giải trình chênh lệch; giấy ủy quyền QLSX ký biên bản |
| Đầu vào | Báo cáo tồn NCC gửi (email, Excel, biên bản), mỗi NCC một mẫu, dùng mã của NCC |
| Đầu ra | Kết luận từng dòng; hướng điều chỉnh; biên bản hai bên |

Các bước:

1. Dán số liệu NCC vào bảng: ngày báo cáo, tên NCC, **kho (bắt buộc)**, mã NCC và tên NCC của vật tư; mã DEGO tự tra qua bảng ánh xạ; SL giao nhận theo NCC (không bắt buộc), tồn cuối kỳ theo NCC, ghi chú.
2. Bấm đối chiếu: với từng dòng, so số giao dịch trong kỳ và số tồn giữa NCC và sổ của mình **trên đúng kho đó**.
3. Kết luận tự động: *Khớp*; *Lệch*; *Không tìm thấy Mã + Kho trong sổ tồn*; *Thiếu Kho*. Dung sai khi so là **% hao hụt cho phép của NCC đó**.
4. So với lần NCC gửi trước (tồn cuối, dư cuối, ngày kiểm tồn tại NCC, số lần gửi); khác 0 thì tô đỏ.
5. Kiểm thêm Misa thuế và Misa nội bộ; lập biên bản giải trình chênh lệch và biên bản xác nhận tồn; QLSX duyệt; NCC gửi biên bản chính thức, mỗi bên một bản.
6. Lưu kết quả vào lịch sử kèm *hướng điều chỉnh với NCC GC*, *nguyên nhân*, *trạng thái xử lý chênh lệch*. Mục lục ghi rõ hai chỗ còn thiếu: chưa theo dõi xử lý sau đối chiếu, chưa xác định phiếu in.
7. Hao hụt phát hiện khi đối chiếu đi tiếp theo mục 3.6 nhánh 2.
8. Song song, QLDL đối chiếu **phí lưu kho và hao hụt** cuối tháng theo biên bản tồn của NCC.

### 3.10. Kiểm kê và cân đối khi phát sinh lỗi

Sheet *TỒN KHO MẪU 9.10* (có ở cả hai tệp) là mẫu mới nhất phòng Sản xuất phác ra, gộp ba tình huống trên một dòng mã + kho:

| Khối | Cột | Ý nghĩa |
|---|---|---|
| Khi phát sinh lỗi | Mã, Kho (kho thường và kho lỗi là hai dòng riêng) | Hàng lỗi tách sang kho lỗi, vẫn nhìn cùng một bảng |
| Đối chiếu NCC | Nhập, Xuất thực tế, Xuất, Tồn (= Nhập − Xuất) | Số dùng để so với NCC |
| Cân đối hàng | Xuất tạm (khi đủ cho đơn), Đơn chờ xuất (khi chưa đủ cho đơn), Còn thiếu (= Tồn − Xuất tạm − Đơn chờ xuất) | Biết thiếu bao nhiêu để mua, chuyển, phối |

Hàng lỗi được ghi ở sổ chuyển hàng lỗi (mỗi dòng một lần chuyển giữa hai kho và / hoặc hai trạng thái): phát sinh thì vào kho lỗi của NCC; chốt phương án (xử lý lại chính nó, chuyển thành hàng khác, tiêu hủy, đổ thu BTP); hoàn thành thì về kho sử dụng, hoặc ra *(Tiêu hủy)* / *(Xuất chi phí)*. Tồn lỗi = số phát sinh − số đã hoàn thành. Yêu cầu xử lý lại lấy *SL đạt* và *SL hao hụt / tiêu hủy* từ sổ kho theo mã yêu cầu, tính tỷ lệ thu hồi và đánh giá đúng hạn / trễ hạn.

Tài liệu nguồn **không có quy trình kiểm kê thực tế do DEGO tự đếm** tại kho NCC GC; việc kiểm tồn dựa trên biên bản của NCC.

### 3.11. Báo cáo tồn theo kỳ

1. **Tồn tức thời** (*TỒN KHO*): tự cập nhật từ ba sổ nhập, xuất SX, xuất ngoài SX.
2. **Tồn theo kỳ** (*TỒN KHO THEO KỲ*): chọn từ ngày, đến ngày; liệt kê từng giao dịch kèm tồn thực tế, tồn tạm, tồn lỗi **sau giao dịch** và cảnh báo tồn âm; giao dịch trước kỳ được gộp thành nhóm *Đầu kỳ*.
3. **Báo cáo VTBB hằng tháng** (tệp *BC VTBB*, khoảng 2 phút mỗi tháng): chép sổ giao dịch sang, thêm mã mới vào danh mục, đổi ngày báo cáo, xem ô kiểm tra dữ liệu (các số phải bằng 0). Ra báo cáo tháng, quý, khoảng tùy chọn, dashboard.
4. **Báo cáo KD**: tồn từng thương hiệu và tổng; lịch sử sử dụng theo BĐM; tỷ lệ hao hụt theo loại VTBB và theo NCC; MOQ; đơn giá lưu kho; giá min / max 5 lần mua gần nhất.
5. **Báo cáo NL / BTP** (mới có khung): tồn theo kỳ, lô sắp hết hạn, tồn vượt mức tối đa, tỷ lệ hao hụt, thiếu hóa đơn, kèm sổ theo dõi vấn đề và hành động.

### 3.12. Hàng nhập khẩu đi đường và kho cảng

1. Đặt hàng nhập khẩu xong, hàng thuộc DEGO từ lúc giao lên tàu (theo điều kiện giao hàng): ghi *nhập kho Đi đường* theo bộ giá
   dự kiến (tệp 13 mục 4.6).
2. Hàng tới cảng chưa lấy về: chuyển *Kho cảng*; phát sinh lưu kho cảng, hư container ghi vào chi phí lần nhận.
3. Hàng về kho DEGO hoặc kho nơi gia công: chuyển kho từ *Kho cảng*; khi đủ chứng từ thì giá lô đổi sang bộ thực tế.
4. Mốc thời gian trên sổ: khoảng 25 ngày đi đường; có lô nằm cảng tới 120 ngày. Báo cáo tuổi tồn tính cả hai kho ảo.

### 3.13. Kiểm kê cuối năm theo pháp nhân

1. Cuối năm có **thông báo kiểm kê** theo từng pháp nhân (mỗi công ty nội bộ một biên bản), khác đối chiếu hằng tháng với nơi gia
   công.
2. Số kiểm kê ghi bằng *Điều chỉnh tăng / giảm* có lý do; biên bản xác nhận tồn ký tại nơi gia công dùng làm căn cứ báo cáo tài
   chính cuối năm.
3. Biên bản hiện không có mã và không ghi giá trị; ERP cấp mã biên bản và ghi giá trị theo đơn giá bình quân tại ngày kiểm.

### 3.14. Cọc nhãn

Quy trình ở tệp 11 mục 5.8. Phần liên quan Kho: tồn nhãn của mã đang cọc phải theo dõi tới khi hoàn cọc. Vòng đời trên sổ VTBB:
tiếp nhận, chốt phương án, ký hợp đồng, thanh toán cọc, hoàn cọc. Sổ ghi nơi gia công, mã HH, mã nhãn, công ty trên hợp đồng cọc,
số lượng dự kiến, tiền cọc, văn bản (số, loại, hiệu lực, hết hạn), ngày cọc, điều kiện hoàn, xác nhận của ĐP VTBB, **hiện trạng
tồn kho**, nguyên nhân kết thúc; khi hoàn: số tiền hoàn (= cọc − khấu trừ, đang gõ tay), hình thức (có cấn trừ công nợ), văn bản
thanh lý, ngày xử lý, ảnh ủy nhiệm chi. Thương hiệu đang suy từ số La Mã trong tên nhãn; ERP lấy từ mã HH.

---

## 4. Danh sách tính năng

Cột **ERP đã có** đối chiếu ngày 25/12/2026 với bản đang chạy trên dev (`erp-v2` commit `3ee449b55`, chưa lên prod): *Có* = dùng được ngay; *Một phần* = có nền nhưng thiếu phần phòng Sản xuất cần (ghi sau dấu gạch); *Đang làm* = đang lập trình; *Chưa* = chưa có mã. Bằng chứng là màn trong menu Kho (`/inventory/...`) và bài [HDSD Kho](../../kho/chuc-nang/09-huong-dan-su-dung-kho.md) (ghi *HDSD 09 mục n*); mọi dòng thuộc bao-CR-810 trừ khi ghi CR khác. Hiện trạng ERP tóm tắt: sổ kho mới `tab_stock_doc`, `tab_stock_ledger`, `tab_stock_balance`, khóa tồn *công ty + kho + mã + thương hiệu + tình trạng hàng + lô + chủ hàng*; kho ba cấp (kho vật lý, ngăn, Kho tổng) và hai kho hệ thống Kho cảng, Đang vận chuyển; 38 loại nhập xuất; phiếu nhập, xuất, chuyển (một bước, hai bước), điều chỉnh, có xác nhận, hủy, duyệt, in; nhận hàng theo ĐMH ghi thẳng sổ kho; lô, hạn dùng, seri cơ bản, tìm theo seri ở ô tìm Tồn kho; quy đổi đơn vị hai đợt (nhập theo quy cách); công cụ AI Kho cho Trợ lý và cổng MCP; báo cáo KB02 đến KB16. Ghi ở [Kho 01](../../kho/chuc-nang/01-yeu-cau-chuc-nang.md), không có dòng riêng trong bảng này: đang làm đọc đơn vị tồn theo id (CN-KHO-32); mã thùng cho seri chai chờ câu 9.6 đến 9.8 (CN-KHO-29); màn Số seri bỏ khỏi menu 24/12. **Chủ dự án đã gác** (chưa làm): ô sửa mức tối thiểu (SX-KHO-05), màn chốt sổ tháng (SX-KHO-44), màn đồng bộ dữ liệu kho (SX-KHO-38). **Chưa có**: lệnh phối BTP, xuất theo đơn TP và BĐM, giữ hàng cho đơn, tồn có thể sản xuất, đối chiếu và nạp số liệu nơi gia công, chốt kỳ trên màn.

| Mã | Tính năng | Mô tả ngắn | Quy trình / sheet nguồn | ERP đã có | Ưu tiên |
|---|---|---|---|---|---|
| SX-KHO-01 | Danh mục kho gia công | Kho có loại (DEGO, tại NCC GC, kho lỗi, thương mại), gắn NCC GC, kho lỗi đi cặp, loại hàng chứa, mã kho Misa | DATA 1 (kho) | Có — kho vật lý có loại địa điểm (Nhà máy, Nơi gia công, Thương mại), nhà cung cấp gia công, mã kho Misa; hàng lỗi ở ngăn Lỗi của cùng kho (HDSD 09 mục 15) | Cao — nền của mọi phiếu |
| SX-KHO-02 | Danh mục loại giao dịch kho | Mỗi loại có chiều, nhóm tồn, nhóm báo cáo, cờ hao hụt, phạm vi (dùng chung / chỉ NL-BTP) | DATA 1; BC VTBB › CẤU HÌNH | Có — `tab_stock_reason` 38 loại: loại phiếu, nhóm báo cáo, cờ hao hụt, giá 0, ngăn đi / đến; màn Loại nhập xuất `/inventory/reasons` (HDSD 09 mục 16) | Cao — quyết định cách tính tồn |
| SX-KHO-03 | Tồn theo thương hiệu | Thêm chiều thương hiệu (và *Dùng chung*) vào khóa tồn | Mọi sổ nhập, xuất, tồn | Có — thương hiệu nằm trong khóa dòng tồn `tab_stock_balance`; loại *Chuyển thương hiệu* | Cao — sổ hiện tại khớp theo ba trường |
| SX-KHO-04 | Ánh xạ mã vật tư NCC GC | Bảng mã DEGO, mã NCC, tên NCC đặt, theo từng NCC GC | DATA 1 (mã của DEGO, mã của NCC); DỮ LIỆU NCC | Có — Sản phẩm, thẻ Mã nhà cung cấp (`tab_product_supplier_code`: mã, tên bên nhà cung cấp, hệ số đơn vị); Kho chưa dùng để đổi mã khi nạp số liệu (SX-KHO-38) | Cao — không có thì không đối chiếu được |
| SX-KHO-05 | Khai báo Min, MOQ theo mã + kho | Tồn an toàn, số đặt tối thiểu, NCC phụ trách, số đang đặt chưa về, ghi chú | THÔNG TIN khối 1; BC VTBB › MIN MOQ | Một phần — `tab_stock_level` (mức tối thiểu, lượng đặt tối thiểu, nhà cung cấp, ghi chú), ĐMH đang về tự tính; mức chỉ nạp từ tệp, ô sửa trên màn chủ dự án đã gác (HDSD 09 mục 15) | Trung bình — cần cho cảnh báo và đề xuất đặt |
| SX-KHO-06 | Chính sách kho theo NCC GC | % hao hụt cho phép (theo NCC, theo loại hàng), phí lưu kho, đơn vị tính phí, số ngày miễn phí | DATA 1; THÔNG TIN khối 2; Data NCC GC | Một phần — `tab_supplier` có hồ sơ NCC; KB07 ước tính chi phí lưu kho theo một tỷ lệ chung; thiếu % hao hụt, phí lưu kho theo từng NCC | Trung bình — dùng làm dung sai đối chiếu |
| SX-KHO-07 | Số dư đầu kỳ | Nhập tồn đầu (dùng được và lỗi) khi chuyển sổ, có đơn giá đầu kỳ | Nhập đầu kỳ, Nhập đầu kỳ lỗi | Một phần — loại *Nhập tồn ban đầu*, script nạp tạo phiếu nháp (dùng được và lỗi, giá mua gần nhất); chưa có màn nạp tệp | Cao — phải có để chạy thật |
| SX-KHO-08 | Nhập kho từ mua hàng | Nhận hàng theo ĐMH vào kho NCC GC, theo thương hiệu, có ảnh phiếu, số hóa đơn | 3.1; NHẬP KHO VTBB | Có — Nhận hàng theo ĐMH `/inventory/receiving` ghi phiếu nhập theo thương hiệu, số hóa đơn, tệp đính kèm (HDSD 09 mục 2; CN-KHO-18) | Cao |
| SX-KHO-09 | Nhập NL / BTP theo lô | Số lô, NSX, HSD, số CAS, hàm lượng thực tế, kết quả Lab trên dòng nhập | 3.2; Nhập kho NLBTP | Một phần — `tab_stock_lot`: số lô, NSX, HSD, số CAS, ghi chú Lab (HDSD 09 mục 18); hàm lượng thực tế chưa có ô riêng, kết quả Lab chỉ ghi chữ | Cao — bắt buộc với hóa chất |
| SX-KHO-10 | Nhập tạm chờ kiểm duyệt | Hàng về chưa có kết quả Lab ghi tồn tạm; đạt thì chuyển thực tế, không đạt chuyển lỗi | 2.4; QT8 mục E | Có — tình trạng *Chờ kiểm* (ngăn Chờ kiểm), chuyển *Kiểm đạt* sang dùng được, *Phát hiện lỗi* sang Lỗi (HDSD 09 mục 8) | Cao — tách hàng chưa dùng được |
| SX-KHO-11 | Lệnh phối BTP | Xuất NL đi phối, nhập BTP sau phối, so định mức, chênh lệch, tiến độ | 3.3; 4. DS PHỐI BTP, 4.1 LSX BTP | Chưa — loại *Xuất nguyên liệu đi phối*, *Nhập sau phối* đã nạp nhưng để ngưng; chưa có lệnh phối | Cao — cách tạo BTP chính |
| SX-KHO-12 | Nhập khác: đổ thu, dư sau sản xuất, cho tặng | Các loại nhập không qua mua | 2.4; QT8 E4, E5 | Một phần — loại *Nhập cho tặng*, *Nhập dư sau sản xuất*, *Nhập khác* dùng được; *Nhập ruột thu hồi* (đổ thu) nạp sẵn, chưa bật | Thấp — quy trình nguồn chưa xây |
| SX-KHO-13 | Nhập, chuyển, trả thành phẩm | Bảy trạng thái giao dịch TP; lô, NSX, HSD; KCS khi nhận | 3.8; sổ NHẬP-XUẤT TP | Một phần — loại *Nhập thành phẩm*, chuyển kho, lô và HSD, Kiểm đạt có; chưa có bảy trạng thái giao dịch TP, chưa gắn đơn gia công | Cao — khép vòng đơn gia công |
| SX-KHO-14 | Duyệt đủ vật tư cho đơn TP | ĐP VTBB, ĐP NL/BTP trả trạng thái, ngày đủ nội bộ, ngày đủ thuế, mã BĐM | 3.4, 3.5; khối *Duyệt VTBB trả về ĐP* | Chưa — cần đơn hàng gia công | Cao — điều kiện gửi đơn NCC |
| SX-KHO-15 | Xuất VTBB theo đơn TP và BĐM | Nhập mã đơn + mã BĐM, hệ thống bung dòng và tính số cần xuất | 3.4; XUẤT KHO VTBB SX | Một phần — phiếu xuất loại *Xuất sản xuất theo đơn* có, gõ số đơn ở Chứng từ gốc; chưa bung dòng theo BĐM | Cao |
| SX-KHO-16 | Xuất BTP theo đơn TP | Quy đổi quy cách × số lượng × tỷ trọng ra kg / lít | 3.5; 6.1 Xuất kho theo ĐH TP | Chưa | Cao |
| SX-KHO-17 | Xuất tạm và giữ hàng cho đơn | Đơn duyệt thì giữ (*Xuất tạm*); mỗi lần nhận thành phẩm thì trừ tồn phần tương ứng; đơn hoàn thành thì dòng sang *Xuất sản xuất* | 3.4, 3.5; cột *đang xuất tạm* | Chưa — dòng phiếu có cột giữ chỗ để sẵn, chưa có bảng và luồng giữ hàng | Cao — lõi của *tồn có thể sản xuất* |
| SX-KHO-18 | Ghi nhận xuất theo lần NCC có thành phẩm | Tối đa 3 lần (nên không giới hạn): ngày, số TP, tự tính VTBB / BTP đã dùng | 2.6; 3.4 bước 6 | Chưa | Cao |
| SX-KHO-19 | Cảnh báo và chặn xuất âm kho | Báo khi số xuất vượt tồn; liệt kê dòng gây âm | Cột *Cảnh báo xuất âm kho*; TỒN KHO cột Cảnh báo | Có — xác nhận phiếu báo *Không đủ tồn* và chặn, nêu dòng thiếu và công ty khác đang có hàng (HDSD 09 mục 6; CN-KHO-23) | Cao |
| SX-KHO-20 | Hủy đơn và hoàn giữ hàng | Đơn hủy thì số giữ về 0, tồn có thể sản xuất tăng lại; dòng sang *Hủy - không xuất* | Phân loại *Hủy đơn* trên sổ | Chưa — chờ SX-KHO-17 | Trung bình |
| SX-KHO-21 | Xuất ngoài sản xuất | Mẫu thử, cho tặng, xuất khác, xuất bán; có lý do, người nhận, ảnh phiếu | 3.6; XUẤT KHO VTBB NGOÀI SX; 6. Xuất kho ngoài SX | Có — loại *Xuất mẫu thử*, *Xuất cho tặng*, *Xuất khác*; người nhận, ghi chú, tệp đính kèm (HDSD 09 mục 4) | Cao |
| SX-KHO-22 | Chuyển kho | Một phiếu sinh xuất ở kho đi và nhập ở kho đến; SL yêu cầu, SL thực; tài xế, xe; trạng thái vận chuyển | 3.7; phiếu 6 | Có — chuyển hai bước qua kho Đang vận chuyển; số yêu cầu, số thực; tài xế, số xe; trạng thái chuyến (HDSD 09 mục 7) | Cao |
| SX-KHO-23 | Xuất bán nội bộ và yêu cầu xuất hóa đơn | Chuyển quyền sở hữu giữa thương hiệu / pháp nhân, có đơn giá, thành tiền | 3.7 bước 5, 7; phiếu 2, 3 | Một phần — loại *Xuất bán nội bộ*, ô Công ty mua, đơn giá bán, mẫu in phiếu xuất bán hàng nội bộ; chưa có yêu cầu xuất hóa đơn | Trung bình — phụ thuộc quyết định hai sổ |
| SX-KHO-24 | Đưa vào chi phí | Phiếu đề nghị đưa hàng vào chi phí: khoản mục, công ty chịu, giá trị | 3.6; phiếu 7 | Có — loại *Xuất đưa vào chi phí*, ô Khoản mục chi phí, mẫu in phiếu đưa vào chi phí (HDSD 09 mục 4, 9) | Trung bình |
| SX-KHO-25 | Hao hụt, đổ bỏ, xuất hủy | Ghi hao hụt, so định mức, rẽ nhánh trong / vượt hạn mức; biên bản tiêu hủy | 3.6 nhánh 2, 3 | Một phần — loại *Xuất hao hụt, đổ bỏ*, *Xuất hủy*, ngăn Chờ hủy, nút Chuyển hủy (HDSD 09 mục 8); chưa so định mức, chưa rẽ nhánh theo hạn mức | Cao — căn cứ cấn trừ NCC |
| SX-KHO-26 | Kho lỗi và chuyển trạng thái hàng lỗi | Nhập lỗi, chuyển giữa kho lỗi và kho dùng, gắn mã sự cố, mã yêu cầu xử lý lại | 3.10; LỊCH SỬ TỪ SỰ CỐ | Một phần — ngăn Lỗi, loại *Phát hiện lỗi*, *Xử lý xong*, KB15 (HDSD 09 mục 8); chưa gắn mã sự cố (phân hệ Sự cố chưa có) | Cao |
| SX-KHO-27 | Mẫu cho tặng không quản tồn | Ghi nhận mẫu được cho tặng: mục đích, thông số, việc cần làm (test, chụp, lưu, gửi) | MẪU CHO TẶNG VTBB; QT8 mục I | Chưa | Thấp |
| SX-KHO-28 | Bộ phiếu in kho | Đề nghị nhập, xuất, chuyển, xuất bán nội bộ, đưa vào chi phí, nhập kho TP; số phiếu, chữ ký, tiền bằng chữ | Phiếu 2 đến 7 | Có — mẫu in theo loại phiếu: đề nghị nhập, xuất, chuyển, đưa vào chi phí, xuất bán nội bộ; có chữ ký, không chữ ký, mẫu thuế (HDSD 09 mục 9) | Trung bình |
| SX-KHO-29 | Tồn tức thời ba nhóm | Theo kho × thương hiệu × mã: đầu kỳ, nhập, xuất, tồn thực tế, tồn tạm, tồn lỗi, tồn có thể sản xuất | TỒN KHO; 8.1 Tồn kho tổng | Một phần — màn Kho tổng, Tồn kho, màn một kho: dùng được, chờ kiểm, lỗi, chờ hủy, đang tới (HDSD 09 mục 11); chưa có tồn có thể sản xuất (cần giữ hàng) | Cao |
| SX-KHO-30 | Tồn chi tiết theo lô | Từng lô: ngày nhập, NSX, HSD, tồn, đơn giá, trạng thái dùng được, đơn đang treo | 8. Tồn kho chi tiết SX | Một phần — KB05 Tồn theo lô và hạn dùng, hộp Chi tiết lô (HDSD 09 mục 18); chưa có đơn đang treo | Cao |
| SX-KHO-31 | Sổ giao dịch kho | Mọi giao dịch theo thời gian, lọc kho, thương hiệu, mã, loại; truy về phiếu gốc | LỊCH SỬ; TỒN KHO cột *Sheet GD cuối* | Có — màn Sổ giao dịch `/inventory/ledger`, KB02, mọi loại phiếu, bấm mở phiếu gốc (HDSD 09 mục 12, 13) | Cao |
| SX-KHO-32 | Tồn theo kỳ | Chọn khoảng ngày; tồn đầu, nhập, xuất, tồn cuối; tồn lũy kế sau từng giao dịch | TỒN KHO THEO KỲ | Có — KB03 Xuất nhập tồn theo kỳ; KB02 ghi tồn sau từng lần (HDSD 09 mục 13) | Cao |
| SX-KHO-33 | Giá trị tồn và đơn giá bình quân | Đơn giá theo nhóm nhập; giá trị tồn; sổ tổng hợp có giá | 8.1 (cột Đơn giá BQGQ); 10. Sổ tổng hợp tồn kho có giá | Có — giá bình quân lúc xác nhận, KB16 Giá trị tồn theo kho (HDSD 09 mục 13) | Cao — đầu vào giá vốn |
| SX-KHO-34 | Hai góc nhìn tồn SX và KD | Trừ BTP theo quy cách thực đóng và theo quy cách KD | 8 / 8.1 và 9 / 9.1 | Chưa | Trung bình — cần chốt có giữ hai sổ không |
| SX-KHO-35 | Tồn nội bộ và tồn thuế | Hai sổ tồn; kiểm đủ cả hai khi duyệt đơn | TỒN KHO (ghi chú); QT8, QT9 | Chưa — chỉ có mẫu in thuế, chưa có sổ tồn thuế | Trung bình — cần quyết định lớn |
| SX-KHO-36 | Cảnh báo tồn | Tồn âm; không giao dịch quá n ngày; dưới Min; dưới MOQ; sắp hết hạn | TỒN KHO cột X, AA; 8.1 cột AM, AN | Một phần — chặn tồn âm, cột Đủ / thiếu theo mức tối thiểu, KB05 hạn dùng, KB07 ngày không xuất; chưa báo chủ động qua chuông | Trung bình |
| SX-KHO-37 | Tồn thành phẩm tại NCC GC | Tồn TP theo NCC × mã × NSX; số ngày tồn; HSD còn lại | BC tồn kho tại NCC GC | Một phần — KB08 Tồn tại nơi gia công theo nơi, thương hiệu, mã; chưa có số ngày tồn và HSD còn lại riêng cho thành phẩm | Trung bình |
| SX-KHO-38 | Nạp số liệu tồn NCC GC gửi | Dán / nhập tệp theo mẫu từng NCC; tự đổi mã NCC sang mã DEGO | DỮ LIỆU NCC; Tồn kho từ NCC GC | Chưa — màn đồng bộ dữ liệu kho đã gác 23/12/2026 | Cao |
| SX-KHO-39 | Đối chiếu tự động với NCC GC | So tồn theo mã, kho, thương hiệu, số lô (tới mức chi tiết nhất mà số nơi gia công gửi có) tại ngày họ gửi số; dung sai theo % hao hụt hợp đồng; kết luận | ĐỐI CHIẾU NCC; tệp 7 (4 nhóm) | Chưa | Cao — rủi ro tiền hàng lớn nhất |
| SX-KHO-40 | Lịch sử đối chiếu và xử lý chênh lệch | Lưu từng kỳ; hướng điều chỉnh, nguyên nhân, trạng thái xử lý | LỊCH SỬ ĐỐI CHIẾU | Chưa | Cao |
| SX-KHO-41 | So sánh các lần NCC gửi | Lần gần nhất so lần trước; khác thì cảnh báo | ĐỐI CHIẾU CÁC LẦN | Chưa | Thấp |
| SX-KHO-42 | Biên bản xác nhận tồn và giải trình chênh lệch | In biên bản hai bên ký; đính bản ký | QT8 mục G; QT9 mục H | Chưa | Trung bình |
| SX-KHO-43 | Phí lưu kho và hao hụt NCC tính | Ghi phía mình, ghi phía NCC, đối chiếu, hạn thanh toán | Tệp 7 (3 sheet) | Một phần — KB07 ước tính chi phí lưu kho phía mình; chưa ghi phía NCC, chưa đối chiếu; công nợ `payable` chỉ sinh từ ĐMH | Trung bình |
| SX-KHO-44 | Chốt kỳ kho | Khóa riêng từng nơi gia công ngay khi hai bên khớp; lưu ảnh tồn, chặn sửa giao dịch kỳ đã chốt | TỒN KHO (ghi chú lưu tệp cuối tháng) | Một phần — bảng `tab_stock_period` và luật chặn ghi vào tháng đã chốt có; màn chốt sổ chủ dự án đã gác (HDSD 09 mục 14) | Trung bình |
| SX-KHO-45 | Báo cáo xuất nhập tồn theo kỳ | Tháng, quý, tùy chọn; theo loại hàng, thương hiệu, kho, NCC; so cùng kỳ | BC VTBB › BÁO CÁO THÁNG, QUÝ, TỔNG HỢP TÙY CHỌN | Một phần — KB03 theo khoảng ngày, theo kho, thương hiệu, mã kho Misa; chưa so cùng kỳ | Trung bình |
| SX-KHO-46 | Tuổi tồn, tồn lâu, tồn chết | Số ngày tồn, nhóm tuổi, nhóm luân chuyển, top tồn lâu | BC VTBB › XNT VTBB, DASHBOARD | Có — KB07 Tuổi tồn và chi phí lưu kho: số ngày từ lần nhập, lần xuất cuối, nhóm tuổi | Trung bình |
| SX-KHO-47 | Đề xuất đặt hàng theo Min, MOQ | Danh sách mã dưới Min kèm số đề xuất; tạo YCMH nháp | BC VTBB › XNT VTBB | Một phần — KB06 Cần đặt thêm tính số đề xuất sau hàng đang tới và ĐMH đang về; chưa tạo YCMH nháp | Trung bình |
| SX-KHO-48 | Báo cáo hao hụt và lỗi nhập | Tỷ lệ hao hụt so định mức theo loại, theo NCC GC; tỷ lệ lỗi nhập theo NCC bán | BC VTBB › BÁO CÁO THÁNG | Một phần — KB15 Hàng lỗi và chờ tiêu hủy; chưa có tỷ lệ hao hụt so định mức, tỷ lệ lỗi theo NCC | Trung bình |
| SX-KHO-49 | Dashboard kho và kiểm tra dữ liệu | Chỉ số chính, tồn theo loại / thương hiệu / kho, ô kiểm tra dữ liệu | BC VTBB › DASHBOARD | Một phần — Báo cáo kho tổng quan (bốn ô số, ba biểu đồ, HDSD 09 mục 13); chưa có ô kiểm tra dữ liệu | Thấp |
| SX-KHO-50 | Báo cáo NL / BTP và sổ theo dõi vấn đề | Lô sắp hết hạn, tồn vượt tối đa, thiếu hóa đơn; sổ vấn đề và hành động | Báo cáo, Chi tiết báo cáo, Báo cáo xử lý | Một phần — KB05 lô sắp hết hạn; chưa có tồn vượt tối đa, thiếu hóa đơn, sổ vấn đề | Thấp — nguồn mới có khung |
| SX-KHO-51 | Hàng nhập khẩu đi đường và kho cảng | Hai kho ảo *Đi đường*, *Kho cảng*; ghi theo lần nhận của ĐMH nhập khẩu; giá dự kiến rồi thực tế; tuổi tồn | QT8 (CPNK, BTPR); khối *Tổng giá vốn* tệp 1 | Một phần — kho hệ thống Kho cảng, Đang vận chuyển có, cộng vào Kho tổng (HDSD 09 mục 11); chưa có giá dự kiến rồi giá thực tế | Trung bình — đi cùng tệp 13 SX-GV-10 |
| SX-KHO-52 | Hàng của khách và của nơi gia công tại kho nơi gia công | Cờ chủ sở hữu (DEGO / khách / nơi gia công) trên dòng nhập, xuất; tồn của khách theo dõi số lượng, không vào giá trị | Sổ điều phối (cấu thành BÊN MÌNH / KHÁCH HÀNG / NCC) | Có — chủ hàng trên dòng (của mình, của khách, của nơi gia công), hàng không phải của mình giá trị 0; ngăn Giữ hộ không tính vào tồn (HDSD 09 mục 1, 11) | Trung bình |
| SX-KHO-53 | Xuất trả nhà cung cấp và nhập hàng đổi | Hai loại giao dịch đi cặp, trỏ về lần nhận gốc của ĐMH; trừ công nợ khi trả | Chưa có trên sổ (ghi lẫn vào xuất khác) | Một phần — loại *Xuất trả nhà cung cấp* (gắn ĐMH), *Nhập hàng đổi*; chưa đối chiếu phần trừ công nợ | Cao |
| SX-KHO-54 | Phiếu điều chỉnh tồn | Điều chỉnh tăng, giảm có lý do (đối chiếu, kiểm kê, hao hụt, đóng dư), người duyệt; thay cho sửa thẳng ô số lượng | Sổ đang giấu hao hụt và đóng dư trong ô số lượng | Có — phiếu điều chỉnh có loại (*Điều chỉnh theo kiểm kê*, *Điều chỉnh khác*...), người xác nhận khác người lập, luồng duyệt sau xác nhận (HDSD 09 mục 6, 10) | Cao |
| SX-KHO-55 | Kiểm kê cuối năm theo pháp nhân | Kỳ kiểm kê, thông báo, phiếu đếm theo kho, biên bản theo từng công ty nội bộ, sinh phiếu điều chỉnh | Thông báo kiểm kê; Biên bản xác nhận tồn kho các NCC GC | Một phần — kiểm kê bản nhẹ trên phiếu điều chỉnh (HDSD 09 mục 10); chưa có kỳ kiểm kê, thông báo, biên bản theo công ty | Trung bình |

Tổng: 55 tính năng; 30 ưu tiên Cao, 20 Trung bình, 5 Thấp. Trên ERP (dev 25/12/2026, đếm lại cột *ERP đã có*): 17 *Có*, 24 *Một phần*, 0 *Đang làm*, 14 *Chưa* (không đổi so với 23/12 và 24/12: việc mới của Kho không có dòng riêng ở đây; ba việc gác vẫn tính *Một phần* / *Chưa*). SX-KHO-51 đến
55 thêm ở bản 0.5 (rà soát 07/12).

---

## 5. Chi tiết từng tính năng

### SX-KHO-01 — Danh mục kho gia công

- **Đầu vào:** tên viết tắt, mã kho (trùng mã Misa), tên đầy đủ, địa chỉ, người nhận hàng, định nghĩa; loại kho; NCC GC sở hữu địa điểm; kho lỗi đi cặp; loại hàng chứa (NL, BTP, VTBB, TP).
- **Đầu ra:** danh sách chọn kho trên mọi phiếu; cột *kho đã chuẩn hóa* trên báo cáo.
- **Quy tắc:** mỗi NCC GC có một kho thường và một kho lỗi; mã theo mẫu `KHO NCC_<TÊN>` và `KHO NCCXL_<TÊN>`. Tên kho trùng nghĩa phải gộp về một kho.
- **Ràng buộc:** không cho hai tên viết tắt trỏ cùng một mã kho; kho đã có giao dịch thì không xóa, chỉ ngưng dùng.
- **Liên kết:** SX-KHO-06 (chính sách theo NCC), SX-KHO-26 (kho lỗi), hồ sơ NCC GC.

### SX-KHO-02 — Danh mục loại giao dịch kho

- **Đầu vào:** tên loại, chiều (+1 nhập, −1 xuất), nhóm tồn (Thực tế, Tạm, Lỗi), nhóm báo cáo (Nhập, Xuất, Đầu kỳ, Chuyển kho), cờ hao hụt / hủy, phạm vi (dùng chung hay chỉ NL / BTP), diễn giải.
- **Đầu ra:** danh sách chọn *Phân loại* trên phiếu; luật cộng trừ tồn.
- **Quy tắc:** *Đầu kỳ* và *Chuyển kho* chỉ làm đổi tồn, **không** tính vào giá trị nhập, giá trị xuất của kỳ. Loại có cờ hao hụt vào chỉ tiêu hao hụt. Danh sách chuẩn ở mục 2.4.
- **Ràng buộc:** người dùng **chọn**, không gõ tay (sổ hiện tại bắt *gõ đúng chữ* nên hay lệch); loại lạ phải được quản trị thêm vào danh mục trước.
- **Liên kết:** SX-KHO-29, 45, 48.

### SX-KHO-03 — Tồn theo thương hiệu

- **Đầu vào:** thương hiệu trên mỗi dòng nhập, xuất; danh mục thương hiệu có giá trị *Dùng chung*.
- **Đầu ra:** tồn theo kho × thương hiệu × mã; tổng hợp tất cả thương hiệu.
- **Quy tắc:** hàng của thương hiệu nào chỉ xuất cho đơn của thương hiệu đó; muốn dùng của thương hiệu khác phải qua xuất bán nội bộ (SX-KHO-23). Sổ BTP quy ước gom một số thương hiệu về IDA khi tra đơn (DEGO AGROCHEM, DEGO, BAMBOO được tính là IDA) — cần chốt lại quy tắc này.
- **Ràng buộc:** thương hiệu bắt buộc trên mọi dòng.
- **Liên kết:** quan hệ thương hiệu với pháp nhân (`company_id` của ERP) phải chốt, xem câu hỏi 2.

### SX-KHO-04 — Ánh xạ mã vật tư NCC GC

- **Đầu vào:** NCC GC, mã vật tư của NCC, tên vật tư của NCC, mã DEGO, tên DEGO.
- **Đầu ra:** tự đổi mã khi nạp tồn NCC gửi; in mã NCC trên phiếu gửi NCC.
- **Quy tắc:** tra theo mã NCC; không có mã thì tra theo tên NCC. Một mã DEGO có thể ứng với mã khác nhau ở từng NCC. Có dòng đặc biệt *không có mã* (ví dụ BTP do NCC dự trù, không nhập kho DEGO).
- **Ràng buộc:** dòng NCC gửi không ánh xạ được phải hiện ở danh sách *chưa ánh xạ*, không bỏ qua im lặng.
- **Liên kết:** SX-KHO-38, 39.
- **Rà soát 07/12:** ánh xạ nhiều - một; mã NCC có thể mang trạng thái (lỗi, đổ thu); thêm phân loại thành phẩm, hàng hóa của nơi gia công (mục 2.5).

### SX-KHO-05 — Khai báo Min, MOQ theo mã + kho

- **Đầu vào:** mã hàng, kho, Min (tồn an toàn), MOQ (số đặt tối thiểu, lấy của NCC có MOQ nhỏ nhất), NCC phụ trách, thương hiệu, số đang đặt chưa về, ghi chú (hợp đồng, chu kỳ đặt).
- **Đầu ra:** trạng thái Min / MOQ trên sổ tồn; số đề xuất đặt.
- **Quy tắc:** tồn nhỏ hơn Min thì báo cần đặt; mỗi lần đặt không nhỏ hơn MOQ. Mục lục ghi hướng mở rộng: khi KD xác nhận định mức tồn thì **tự cộng định mức của tất cả thương hiệu** cho cùng mã + kho.
- **Ràng buộc:** cặp mã + kho không có trong sổ tồn thì báo *Không khớp Mã / Kho*.
- **Liên kết:** SX-KHO-36, 47. Số đang đặt chưa về nên lấy tự động từ ĐMH còn mở trên ERP.
- **Rà soát 07/12:** so Min, MOQ với **tồn có thể sản xuất**; trạng thái *Đủ* / *Dưới MOQ* / *Dưới Min*; MOQ lấy của nhà cung cấp có MOQ nhỏ nhất. Ngưỡng cứng 500 / 200 trên báo cáo VTBB bỏ, dùng Min / MOQ khai theo mã.

### SX-KHO-06 — Chính sách kho theo NCC GC

- **Đầu vào:** NCC GC; % hao hụt cho phép (chung, hoặc theo nhóm: BTP, chai / túi / can, nhãn, thùng, khác); có / không phí lưu kho; chi tiết và đơn vị tính phí; số ngày lưu kho miễn phí (TP; VTBB và NL); ghi chú điều khoản hợp đồng.
- **Đầu ra:** dung sai cho đối chiếu; ngưỡng cảnh báo hao hụt; căn cứ tính phí lưu kho.
- **Quy tắc:** hao hụt thực tế = số lượng hao hụt / số lượng nhập × 100%; lớn hơn % cho phép thì tô đỏ và nêu tên NCC. % này cũng là dung sai khi đối chiếu. Giá trị *theo thực tế* nghĩa là chưa có con số thỏa thuận.
- **Ràng buộc:** chỉ một nguồn chuẩn cho % hao hụt (hiện có bốn nơi ghi khác nhau, xem câu hỏi 8).
- **Liên kết:** SX-KHO-25, 39, 43, 48; hợp đồng NCC.
- **Rà soát 07/12:** % hao hụt cho phép theo **NCC × thương hiệu × nhóm VTBB** (khối 2 *THÔNG TIN*), có ghi chú chính sách; tách số và cờ *theo thực tế*.

### SX-KHO-07 — Số dư đầu kỳ

- **Đầu vào:** ngày đầu kỳ, kho, thương hiệu, mã, số lượng dùng được, số lượng lỗi, đơn giá đầu kỳ; với NL / BTP thêm lô, NSX, HSD.
- **Đầu ra:** cột *Đầu kỳ* và *Đầu kỳ (lỗi)* trên sổ tồn.
- **Quy tắc:** số dư đầu không tính vào nhập của kỳ; ngày nhập đầu kỳ không dùng để tính tuổi tồn (dùng ngày nhập thật nếu biết), nếu không sẽ làm sai số ngày tồn.
- **Ràng buộc:** mỗi khóa tồn chỉ một dòng đầu kỳ cho một ngày chuyển sổ; cần người duyệt.
- **Liên kết:** SX-KHO-44 (chốt kỳ), SX-KHO-46.
- **Rà soát 07/12:** không lấy số cuối của sheet 8.1, 9.1 làm đầu kỳ (không trừ xuất, mục 2.3); đơn giá đầu kỳ tính lại theo bình quân gia quyền.

### SX-KHO-08 — Nhập kho từ mua hàng

- **Đầu vào:** ĐMH và lần giao; kho nhận; thương hiệu; mã, lượng nhận; số hóa đơn, tên trên hóa đơn, đơn vị nhận hóa đơn; ảnh phiếu nhập của kho NCC GC; mã đơn KD (nếu mua theo đơn).
- **Đầu ra:** dòng *Nhập mua* (hoặc *Nhập tạm*); tồn tăng; giá nhập.
- **Quy tắc:** giá nhập kho VTBB hiện lấy **giá đã gồm VAT và vận chuyển**, tra theo ngày nhận + mã + số lượng + mã ĐMH. Trên ERP, lần giao đã có đủ số nhận, kho, ngày, số hóa đơn, tiền vận chuyển, nên phần tra tay này bỏ được.
- **Ràng buộc:** bắt buộc có mã ĐMH khi phân loại là *Nhập mua*; số nhận không vượt số đặt trừ khi có dung sai.
- **Liên kết:** Thu mua (ĐMH, nhận hàng), SX-KHO-09, 10, 33.
- **Rà soát 07/12:** sheet *DATA THU MUA TRẢ KQ* của sổ VTBB ghi mong muốn **IT làm báo cáo này trên phần mềm**: ngày tiếp nhận, ngày yêu cầu có hàng, dự kiến, thực tế, bộ phận đặt, pháp nhân lấy hóa đơn, nhà cung cấp, mã đơn Misa, kho nhận, đơn vị vận chuyển, số lượng yêu cầu / đặt / đã nhận, số lần nhận, đơn giá, VAT, phí vận chuyển, mã phiếu đề xuất. Lượng nhập lấy theo ngày nhận thực tế + mã + mã ĐMH. Giá trên dòng nhập VTBB nhập tay, đã gồm VAT và vận chuyển. Hóa đơn từng phần, hóa đơn trước hàng, giao thẳng kho nơi gia công: mục 2.6.

### SX-KHO-09 — Nhập NL / BTP theo lô

- **Đầu vào:** như SX-KHO-08, thêm số lô, NSX, HSD, số CAS, dòng V sản xuất, dòng V kinh doanh, màu, kết quả Lab (Đạt / Không đạt), ghi chú Lab, hàm lượng thực tế.
- **Đầu ra:** tồn theo lô; HSD còn lại.
- **Quy tắc:** thành tiền = lượng nhập × giá; HSD còn lại (ngày) = HSD − hôm nay; NSX trên bao bì NL không sau ngày nhận hóa đơn. Hàm lượng thực tế so với đăng ký theo bảng sai số ở mục 2.7.
- **Ràng buộc:** NL / BTP không có số lô thì không cho ghi nhập thực tế; cảnh báo lô đã hết hạn.
- **Liên kết:** SX-KHO-30, 50; phân hệ lô và hạn dùng của ERP (đang ở mức nghiên cứu).

### SX-KHO-10 — Nhập tạm chờ kiểm duyệt

- **Đầu vào:** dòng nhập ở trạng thái tạm; kết quả Lab.
- **Đầu ra:** chuyển *Nhập tạm* thành *Nhập mua* (đạt) hoặc *Nhập lỗi / hư hỏng* (không đạt).
- **Quy tắc:** tồn tạm không được tính là dùng được ngay; khi chuyển trạng thái phải giữ nguyên ngày nhận gốc và ghi thêm ngày duyệt.
- **Ràng buộc:** hàng nhập tạm quá số ngày test quy định (2 ngày ngoại dạng, 14 ngày hàm lượng) mà chưa có kết quả thì cảnh báo.
- **Liên kết:** Lab; SX-KHO-26; khối đổi trả của Thu mua.

### SX-KHO-11 — Lệnh phối BTP

- **Đầu vào:** mã lệnh phối (của NCC và nội bộ), ngày yêu cầu, người yêu cầu, NCC, mã BĐM BTP, số lượng BTP cần phối, đơn vị nhận hóa đơn phối trộn.
- **Đầu ra:** danh sách NL cần xuất; phiếu *Lệnh sản xuất bán thành phẩm*; dòng xuất NL và dòng nhập BTP; chênh lệch.
- **Quy tắc:** lượng NL cần = định mức cho 1.000 lít (kg) × số BTP cần phối / 1.000. Chênh lệch NL = lượng cần − lượng thực xuất. Chênh lệch BTP = số cần phối − số thực phối được. Giá BTP sau phối = giá NL + phí phối + hao hụt NL khi phối + phí khác (thuộc phần Giá vốn).
- **Ràng buộc:** không gửi lệnh khi NL chưa đủ tồn thực tế tại kho NCC phối; BTP thực phối lệch quá sai số thì chặn tự nhập, chờ QLSX quyết.
- **Liên kết:** BĐM BTP (SX-SP), Giá vốn (giá BTP), Công nợ (phí phối), SX-KHO-21.
- **Rà soát 07/12:** lượng thực xuất đi phối trên sổ bằng chính công thức định mức nên chênh lệch luôn 0; ERP ghi số thực xuất do nơi gia công báo. Pha lại BTP V1 thành V2 ghi bằng cặp xuất phối, nhập sau phối (mục 2.4).

### SX-KHO-12 — Nhập khác: đổ thu, dư sau sản xuất, cho tặng

- **Đầu vào:** phân loại, kho, thương hiệu, mã, lượng, đơn TP hoặc LSX liên quan, lý do.
- **Đầu ra:** tồn thực tế tăng.
- **Quy tắc:** dư sau sản xuất phía thuế cần NCC xuất bán lại và phiếu nhập kèm LSX. Hàng cho tặng nhập với giá 0 hay giá ước tính cần chốt.
- **Ràng buộc:** quy trình nguồn ghi *sẽ xây dựng sau*, nên trước mắt chỉ cần loại giao dịch và trường liên kết đơn.
- **Liên kết:** SX-KHO-18 (số dư = đã xuất − đã dùng theo định mức).
- **Rà soát 07/12:** phân biệt *Nhập cho / tặng* (vào tồn thực tế, dùng được cho sản xuất) với mẫu cho tặng (SX-KHO-27).

### SX-KHO-13 — Nhập, chuyển, trả thành phẩm

- **Đầu vào:** ngày, số phiếu, mã đơn, loại đơn (hàng mới / hàng xử lý), thương hiệu, kho xuất, kho nhận, trạng thái (1 đến 7), mã hàng, tên pháp lý, SL sản phẩm trên thùng, SL thùng, SL lẻ, mã lô, số hóa đơn, NSX, HSD, kết quả Lab, biển số, tài xế; kết quả KCS của kho nhận.
- **Đầu ra:** tồn TP theo kho; phiếu đề nghị nhập kho TP; số TP đã nhận của đơn.
- **Quy tắc:** tổng TP = SL thùng × SL trên thùng + SL lẻ; HSD = NSX + 2 năm; kho đã KCS đạt thì lỗi phát sinh do bảo quản về sau kho tự chịu.
- **Ràng buộc:** SL thực nhận khác SL yêu cầu phải có nguyên nhân; SL không đạt tự sang kho lỗi và mở sự cố.
- **Liên kết:** Đơn hàng gia công, Sự cố, SX-KHO-18, 37.
- **Rà soát 07/12:** nhập TP chia nguồn số lượng: cấn trừ, mới, chiết khấu bằng hàng, mẫu; mã số trạng thái TP lệch giữa sheet nhập và xuất.

### SX-KHO-14 — Duyệt đủ vật tư cho đơn TP

- **Đầu vào:** đơn TP; BĐM; tồn có thể sản xuất tại kho NCC GC của đơn.
- **Đầu ra:** trả về đơn: trạng thái duyệt, ngày đủ nội bộ, ngày đủ thuế, ngày duyệt, mã BĐM nội bộ, mã BĐM thuế, cấu thành (bên mình, khách hàng, NCC), ghi chú.
- **Quy tắc:** VTBB: *Đủ VTBB* kèm số tồn thực. NL / BTP: một trong *Đủ tồn*, *Chuyển kho*, *Mua*, *Tồn NCC*, *Chờ phối BTP*. Đủ ở kho khác thì đề xuất chuyển kho; đủ ở thương hiệu khác thì đề xuất xuất bán nội bộ.
- **Ràng buộc:** đơn chỉ được coi là đủ điều kiện khi cả hai nhóm (VTBB và NL / BTP) đã duyệt.
- **Liên kết:** Đơn hàng gia công (luồng duyệt nhiều bộ phận), SX-KHO-17, 22, 23.
- **Rà soát 07/12:** sổ điều phối có cột phân loại trễ: *Chưa gán NCC*, *Nội bộ (chưa đủ VTBB)*, *Nội bộ (chưa đủ điều kiện)*, *NCC trễ hẹn*, *Đúng / sớm hẹn*, tính từ số ngày giữa ngày nơi gia công sản xuất và ngày yêu cầu. ERP giữ phân loại này để báo cáo trễ do nội bộ hay do nơi gia công.

### SX-KHO-15 — Xuất VTBB theo đơn TP và BĐM

- **Đầu vào:** mã đơn TP, mã BĐM VTBB, kho xuất, phân loại; số ĐP VTBB chốt.
- **Đầu ra:** các dòng xuất theo từng VTBB của BĐM.
- **Quy tắc:**
  - Số lượng đặt NCC = số KD đặt + số mẫu Lab.
  - `Tổng VTBB cần xuất = Định mức trên 1 thành phẩm × Số lượng đặt NCC`.
  - Định mức thùng và nhãn thùng = 1 / số thành phẩm trong một thùng (ví dụ 1 / 40 = 0,025).
  - `VTBB xuất thực tế lần i = Định mức × Số TP có hàng lần i`.
  - `VTBB đang xuất tạm = (Số lượng đặt NCC − Tổng TP đã sản xuất) × Định mức`.
- **Trường chính:** phân loại, kho, mã đơn, NCC, ngày yêu cầu, thương hiệu, mã hàng, tên pháp lý, ĐVT, SL KD đặt, SL đặt NCC, mã BĐM, nhóm VTBB, mã VTBB, định mức, tổng cần xuất, số chốt, ngày và SL TP ba lần, SL VTBB xuất ba lần, SL đang xuất tạm, ngày duyệt BĐM, kết quả khớp BĐM, ảnh chứng từ.
- **Ràng buộc:** dòng xuất phải khớp một dòng của BĐM đã duyệt; BĐM chưa duyệt thì cảnh báo; không vượt tồn (SX-KHO-19).
- **Liên kết:** định mức bao bì của ERP (`tab_packaging_bom`, `tab_packaging_bom_part`) cần mở rộng cho đủ nhóm VTBB; SX-KHO-17, 18.
- **Rà soát 07/12:** sổ VTBB tính: tổng = định mức × số đặt nơi gia công; lần 1..3 = định mức × số TP lần đó; tạm = (số đặt − tổng đã sản xuất) × định mức, ghi *xuất chưa có hao hụt*; cột kiểm khớp BĐM (*Đã khớp* / *Không tồn tại*). Số gửi theo tệp 11 mục 4.9; vật tư đếm cái làm tròn lên.

### SX-KHO-16 — Xuất BTP theo đơn TP

- **Đầu vào:** mã kho xuất, mã đơn; quy cách (tra từ danh mục nhãn mác theo mã hàng); tỷ trọng; quy cách thực tế (nếu có); số lô BTP.
- **Đầu ra:** nhu cầu BTP của đơn (kg / lít); lượng trừ thực tế; lượng xuất tạm.
- **Quy tắc:**
  - Số lượng gửi NCC = số thành phẩm (gồm khuyến mãi) + 1 trên sổ; ERP theo công thức thống nhất ở tệp 11 mục 4.9. Xuất tạm trên sổ lấy max với 0 nên không bao giờ âm, che mất đơn xuất vượt.
  - `Tổng theo đơn vị nhỏ = Quy cách × Số lượng gửi NCC`.
  - `Nhu cầu BTP (kg / lít) = (Tổng theo đơn vị nhỏ / 1.000 nếu đơn vị là ml hoặc gam; giữ nguyên nếu là lít hoặc kg) × Tỷ trọng`.
  - `Lượng trừ thực tế = Tổng TP sẵn kho tại NCC × Quy cách thực tế (hoặc quy cách nhãn)`, đổi về kg / lít.
  - `Lượng xuất tạm = (Số lượng gửi NCC − Tổng TP sẵn kho) × Quy cách`, đổi về kg / lít.
- **Ràng buộc:** dòng *BTP NCC - không tồn kho* không trừ tồn của DEGO; đơn hủy thì số lượng về 0.
- **Liên kết:** SX-KHO-30 (xuất theo lô, ưu tiên lô hết hạn trước), SX-KHO-34.

### SX-KHO-17 — Xuất tạm và giữ hàng cho đơn

- **Đầu vào:** đơn TP đã duyệt đủ vật tư.
- **Đầu ra:** lượng giữ theo đơn; tồn có thể sản xuất giảm; tồn thực tế chưa đổi.
- **Quy tắc:** bốn trạng thái (vòng 2 câu 8.1, 8.2, 8.4): *Chưa xuất* (đang chờ, thiếu) → *Xuất tạm* (đã giữ cho đơn) → *Xuất sản xuất* (đơn hoàn thành), hoặc *Hủy - không xuất* (đơn hủy). **Tồn không chờ trạng thái**: mỗi lần nhận thành phẩm thì trừ ngay thực nhận × định mức, dòng vẫn ở *Xuất tạm* và hiện hai số *đã trừ*, *còn giữ*. Ví dụ đơn 1.000 chai: duyệt đơn giữ 1.000; nhận lần một 600 thì tồn trừ 600, còn giữ 400; nhận lần hai 390 rồi đơn hoàn thành thì trừ thêm 390, nhả 10 còn giữ, dòng sang *Xuất sản xuất*. Cân đối: `Còn thiếu = Tồn − Xuất tạm − Đơn chờ xuất`; âm nghĩa là thiếu hàng.
- **Trường chính:** đơn, mã, kho, thương hiệu, số giữ, số đã trừ thực tế, số còn giữ, trạng thái.
- **Ràng buộc:** không giữ quá tồn có thể sản xuất, trừ khi người duyệt chấp nhận *đơn chờ xuất*.
- **Liên kết:** SX-KHO-14, 18, 20, 29.

### SX-KHO-18 — Ghi nhận xuất theo lần NCC có thành phẩm

- **Đầu vào:** đơn TP; từng lần: ngày TP sẵn kho tại NCC, số TP.
- **Đầu ra:** tự sinh dòng xuất thực tế VTBB và BTP của lần đó; giảm số giữ.
- **Quy tắc:** lượng trừ = số thành phẩm **thực nhận** × định mức, không lấy số NCC báo (vòng 2 câu 8.4). Thời điểm ghi xuất nội bộ = ngày NCC có TP. Tổng TP đã sản xuất = tổng các lần. So với số đặt NCC: nhỏ hơn thì *chưa sản xuất hết*, bằng thì *đủ*, lớn hơn thì *vượt đơn*.
- **Ràng buộc:** sổ hiện giới hạn 3 lần; ERP nên cho số lần tùy ý. Phiếu xuất phải có ngày không sau ngày LSX.
- **Liên kết:** SX-KHO-13 (nhập TP), SX-KHO-25 (dùng thực tế vượt định mức là hao hụt).

### SX-KHO-19 — Cảnh báo và chặn xuất âm kho

- **Đầu vào:** mọi phiếu xuất, chuyển, giữ hàng.
- **Đầu ra:** thông báo ngay trên phiếu; danh sách khóa tồn đang âm kèm giao dịch cuối và phiếu gốc.
- **Quy tắc:** kiểm trên đúng khóa kho + thương hiệu + mã và đúng nhóm tồn. Sổ hiện tại chỉ **cảnh báo** (tô đỏ, ghi *Tồn âm* với số thực tế, tạm, lỗi) và chỉ cách dò: xem sheet giao dịch cuối, ngày giao dịch cuối rồi sửa.
- **Ràng buộc:** xuất thực tế vượt tồn thì **chặn cứng**, đã chốt (vòng 1 và vòng 2 câu 8.5: tìm nguyên nhân thiếu trước, không xuất vượt tồn trên hệ thống); ERP đang chặn đúng vậy. Với giữ hàng, đề xuất cho phép giữ vượt có lý do (*đơn chờ xuất*).
- **Liên kết:** SX-KHO-29, 36.

### SX-KHO-20 — Hủy đơn và hoàn giữ hàng

- **Đầu vào:** đơn TP bị KD hủy, hoặc giảm số lượng.
- **Đầu ra:** số giữ về 0 hoặc giảm theo; dòng chuyển trạng thái *Hủy - không xuất*.
- **Quy tắc:** phần đã trừ thực tế không hoàn tự động; phần BTP đã phối dư ở lại tồn (có ghi chú đơn gốc).
- **Ràng buộc:** hủy sau khi NCC đã sản xuất một phần phải ghi rõ số đã làm.
- **Liên kết:** Đơn hàng gia công.

### SX-KHO-21 — Xuất ngoài sản xuất

- **Đầu vào:** ngày xuất, phân loại, kho, thương hiệu, mã, lượng, số hóa đơn, ghi chú, ảnh phiếu xuất, mã số phiếu; NL / BTP thêm: số phiếu yêu cầu, mã lệnh phối, lô, NSX, HSD, số CAS, giá, thành tiền, mã yêu cầu dự trù KD, nhân sự yêu cầu, nhân sự làm việc với NCC, lý do gửi NCC, tài xế, số xe, trạng thái chứng từ, trạng thái xử lý.
- **Đầu ra:** dòng xuất; phiếu đề nghị xuất kho.
- **Quy tắc:** lượng xuất gam / ml = lượng kg / lít × 1.000; thành tiền = lượng × giá.
- **Ràng buộc:** bắt buộc lý do; xuất mẫu thử phải có nơi nhận (Lab, khách, NCC); không vượt tồn.
- **Liên kết:** SX-KHO-11, 22, 23, 24, 25, 28.
- **Rà soát 07/12:** xuất bán VTBB chưa nằm trong nhóm xuất thực tế của sổ tồn VTBB (mục 2.3); thêm loại xuất trả nhà cung cấp ở SX-KHO-53.

### SX-KHO-22 — Chuyển kho

- **Đầu vào:** người đề nghị, bộ phận, kho xuất, kho nhập, lý do, đơn liên quan; dòng hàng: mã, SL yêu cầu, SL thực xuất, SL thực nhận, đơn giá; phương án vận chuyển, tài xế, số xe; bản chụp phiếu ký hai bên.
- **Đầu ra:** một dòng *Xuất chuyển kho* và một dòng *Nhập chuyển kho*; phiếu in.
- **Quy tắc:** chuyển kho không tính vào giá trị nhập, xuất; giữ nguyên thương hiệu, lô, đơn giá. Trạng thái: *Chốt chuyển kho, chờ vận chuyển* → *Đang vận chuyển* → *Hoàn thành*. Trong lúc đang vận chuyển, hàng đã rời kho đi nhưng chưa vào kho đến.
- **Ràng buộc:** SL thực nhận khác SL thực xuất phải ghi chênh lệch và nguyên nhân; khác pháp nhân thì không dùng phiếu chuyển kho mà dùng xuất bán nội bộ.
- **Liên kết:** SX-KHO-23, Đặt xe (xe công ty), Thu mua (thuê ngoài).
- **Rà soát 07/12:** mượn hoặc chia hàng giữa thương hiệu là *chuyển thương hiệu* (mục 2.2); đơn giá theo bên chuyển đi; tài liệu này có thêm số lượng thực nhận mà sổ chưa có.

### SX-KHO-23 — Xuất bán nội bộ và yêu cầu xuất hóa đơn

- **Đầu vào:** bên bán, bên mua (pháp nhân hoặc thương hiệu), kho xuất, kho nhận, dòng hàng (ngày yêu cầu, mã, SL, đơn giá, thành tiền); với hóa đơn: tên khách hàng, tên pháp lý sản phẩm, thuế suất, hình thức thanh toán, email nhận hóa đơn, công ty xuất hóa đơn, lý do, mã nội bộ.
- **Đầu ra:** tồn chuyển từ thương hiệu bán sang thương hiệu mua; phiếu in; yêu cầu gửi kế toán.
- **Quy tắc:** bán giữa thương hiệu có thể **chỉ chuyển số liệu**, hàng không rời kho. Trước khi lập phải kiểm tồn ở cả Misa nội bộ và Misa thuế.
- **Ràng buộc:** đơn giá bán nội bộ do kế toán cân đối; thiếu tồn thuế thì phải có phương án chứng từ trước.
- **Liên kết:** Công nợ nội bộ, Giá vốn, SX-KHO-35.
- **Rà soát 07/12:** phiếu 2 (xuất bán nội bộ giữa thương hiệu) tính đơn giá = thành tiền / số lượng; đơn giá nào ghi trên phiếu đã hỏi ở vòng 2.

### SX-KHO-24 — Đưa vào chi phí

- **Đầu vào:** người đề xuất, bộ phận, nguyên nhân, thời gian; dòng hàng: tên, mã, ĐVT, số lượng, đơn giá, thành tiền; khoản mục chi phí; công ty / thương hiệu chịu.
- **Đầu ra:** phiếu *Đề nghị đưa vào chi phí*; dòng xuất tương ứng; khoản chi phí cho kế toán.
- **Quy tắc:** dùng cho hao hụt trong hạn mức, chênh lệch đóng tối ưu thể tích, hàng xuất cho bộ phận khác. Danh mục khoản mục chi phí lấy từ Misa.
- **Ràng buộc:** phải có người duyệt (QLSX; KD nếu thương hiệu chịu).
- **Liên kết:** SX-KHO-25, Giá vốn, kế toán.

### SX-KHO-25 — Hao hụt, đổ bỏ, xuất hủy

- **Đầu vào:** nguồn phát hiện (đối chiếu, sản xuất thực tế, sự cố); kho, mã, lô, số lượng; nguyên nhân; hình ảnh, biên bản.
- **Đầu ra:** dòng *Xuất hao hụt / đổ bỏ*; kết luận trong hay vượt hạn mức; phiếu đưa vào chi phí hoặc yêu cầu NCC bồi thường; biên bản tiêu hủy.
- **Quy tắc:** `Tỷ lệ hao hụt thực tế = Số lượng hao hụt / Số lượng nhập × 100%` (sổ VTBB) so với % cho phép của NCC. Trong hạn mức: DEGO chịu, đưa vào chi phí. Vượt: NCC đền hàng hoặc đền tiền (cấn trừ công nợ).
- **Ràng buộc:** xuất hủy bắt buộc có biên bản tiêu hủy; VTBB in thương hiệu phải hủy có biên bản.
- **Liên kết:** SX-KHO-06, 39, 43, 48; Công nợ (khoản thu NCC).
- **Rà soát 07/12:** đổ bỏ do sự cố khác hao hụt trong mức; căn cứ đơn giá hao hụt, cách xử lý (cấn trừ, thu tiền, chi phí), kỳ cấn trừ, nơi phát sinh chưa định nghĩa (vòng 3); hao hụt nhãn thực tế 5 đến 10 %.

### SX-KHO-26 — Kho lỗi và chuyển trạng thái hàng lỗi

- **Đầu vào:** ngày, mã sự cố, mã hàng, NCC GC, kho xuất, kho nhập, số lượng, trạng thái từ, trạng thái đến, mã yêu cầu xử lý lại, diễn giải.
- **Đầu ra:** tồn lỗi theo kho lỗi và theo trạng thái; giá trị hàng lỗi = số lượng × giá vốn đơn vị.
- **Quy tắc:** dòng ghi nhận sự cố có kho xuất *(Phát sinh)*. Trạng thái: Phát sinh → Chờ phương án → Chờ xử lý lại chính nó / Chờ chuyển thành hàng khác / Chờ tiêu hủy / Chờ đổ thu BTP → Hoàn thành, sử dụng được / Tiêu hủy / Xuất chi phí. `Tồn lỗi = Số phát sinh − Số đã hoàn thành`. `Tỷ lệ thu hồi = SL sử dụng được / (SL sử dụng được + SL tiêu hủy)` (theo sheet *YÊU CẦU XỬ LÝ LẠI*; bản 0.4 ghi mẫu số là SL yêu cầu). Trạng thái yêu cầu xử lý lại: *Chờ hàng về*, *Đang xử lý*, *Hoàn thành*; đánh giá đúng / trễ hạn. Danh sách trạng thái sổ sự cố có thêm *Nghi ngờ lỗi*, *Đã đổ thu BTP*, *Khách hàng tự xử lý*, *Trả trừ công nợ*.
- **Ràng buộc:** hàng ở kho lỗi không được tính vào tồn có thể sản xuất; chuyển về kho dùng phải có duyệt.
- **Liên kết:** phần Sự cố; SX-KHO-10, 25.

### SX-KHO-27 — Mẫu cho tặng không quản tồn

- **Đầu vào:** ngày tiếp nhận, bộ phận yêu cầu, mục đích, đơn vị cho tặng và người liên hệ, mã và tên vật tư theo NCC, chất liệu, hình dạng, thông số, màu, ĐVT, số lượng, lưu ý, thời gian và cách nhận, người phụ trách, việc cần làm (test, chụp, lưu, gửi), tiến độ, kết quả, trạng thái, đánh giá, liên kết hình.
- **Đầu ra:** sổ tham khảo để đề xuất phương án vật tư thay thế.
- **Quy tắc:** mẫu cho tặng **không dùng cho sản xuất, không xuất chi phí, không quản tồn thực**.
- **Liên kết:** khảo sát VTBB phù hợp công nghệ NCC GC.
- **Rà soát 07/12:** sổ VTBB có dòng *Nhập cho / tặng* vào tồn thực tế, trong khi sheet mẫu cho tặng ghi *không dùng sản xuất, không xuất chi phí*: hai khái niệm khác nhau, xem mục 2.4. Sheet mẫu còn ghi đánh giá lợi ích (ví dụ có thể thay một mã đang dùng).

### SX-KHO-28 — Bộ phiếu in kho

- **Đầu vào:** dữ liệu từ phiếu kho tương ứng.
- **Đầu ra:** bản in: Phiếu đề nghị xuất kho; Phiếu đề nghị nhập kho; Phiếu đề nghị chuyển kho; Phiếu đề nghị xuất bán hàng nội bộ; Phiếu yêu cầu xuất hóa đơn; Phiếu đề nghị đưa vào chi phí; Giấy đề nghị nhập kho thành phẩm; Lệnh sản xuất BTP.
- **Quy tắc:** đầu phiếu ghi pháp nhân (chọn từ danh mục công ty), số phiếu, ngày; dòng hàng có SL yêu cầu và SL thực; tổng tiền bằng chữ; ô ký: Trưởng bộ phận, Người lập, Kế toán (phiếu nhập TP thêm *Duyệt đủ VTBB*, *Duyệt đủ NL*).
- **Ràng buộc:** phiếu phải gửi P TCKT trong ngày phát sinh.
- **Liên kết:** khung in chứng từ sẵn có của ERP.
- **Rà soát 07/12:** phiếu 5 (đề nghị nhập) có ô đơn giá đặt bằng ngày hôm nay (lỗi công thức); phiếu 7 (đưa vào chi phí) thành tiền = số lượng × đơn giá; phiếu 9 (BĐM) có cột luồng hóa đơn; thành tiền trên một số phiếu đang tính theo số đặt, không theo số thực.

### SX-KHO-29 — Tồn tức thời ba nhóm

- **Đầu vào:** sổ giao dịch.
- **Đầu ra:** mỗi khóa kho × thương hiệu × mã một dòng: đầu kỳ (dùng được, lỗi); tổng nhập (thực tế, tạm, lỗi); tổng xuất (thực tế, tạm, lỗi); tồn tạm, tồn thực tế / có thể sản xuất, tồn lỗi; ngày nhập cuối, ngày xuất cuối, ngày giao dịch cuối, nguồn giao dịch cuối; cảnh báo; Min, MOQ, trạng thái; số ngày tồn; giá trị tồn. Dòng tổng theo bộ lọc.
- **Quy tắc (sổ NL / BTP, có công thức rõ):**
  - `Tổng nhập = Nhập thực tế + Nhập tạm + Nhập lỗi`.
  - `Tổng xuất = Xuất thực tế + Xuất tạm + Xuất lỗi`.
  - `Tồn thực tế = Đầu kỳ + Nhập thực tế − Xuất thực tế`.
  - `Tồn lỗi = Đầu kỳ lỗi + Nhập lỗi − Xuất lỗi`.
  - Cột *Tồn (Tạm)* đang tính `Đầu kỳ + Tổng nhập − Tổng xuất`, tức **tồn gộp** cả thực tế, tạm, lỗi (bản 0.4 ghi nhầm là tồn sau khi trừ hết phần tạm và lỗi). Min, MOQ so với tồn có thể sản xuất, không so với cột này.
  - Bẫy: sheet 8.1, 9.1 rỗng cột cộng xuất (lỗi tham chiếu) nên không trừ xuất; *Xuất xử lý hàng lỗi* bị trừ hai lần ở sổ NL / BTP (mục 2.3). ERP: mỗi loại giao dịch một nhóm tồn.
  - Xuất tạm gồm *Xuất tạm* ở sổ ngoài sản xuất cộng lượng *Xuất SX tạm* ở sổ theo đơn.
- **Ràng buộc:** định nghĩa *tồn có thể sản xuất* phải chốt một công thức (câu hỏi 3).
- **Liên kết:** mọi tính năng khác.

### SX-KHO-30 — Tồn chi tiết theo lô

- **Đầu vào:** dòng nhập theo lô; dòng xuất có chọn lô.
- **Đầu ra:** theo kho × thương hiệu × mã × lô: ngày nhập, phân loại nhập, số lô, NSX, HSD, nhập, xuất, tồn, đơn giá, giá trị tồn, trạng thái (*Sử dụng được / Không sử dụng được*), đơn hàng đang treo, tổng lượng đang treo, ngày xuất cuối, mã đơn đóng gần nhất, cảnh báo số ngày không giao dịch, Min.
- **Quy tắc:** giá trị tồn = tồn × đơn giá; ưu tiên xuất lô hết hạn trước (nguồn chưa viết thành luật, là đề xuất).
- **Ràng buộc:** lô hết hạn hoặc *Không sử dụng được* không cho xuất sản xuất.
- **Liên kết:** SX-KHO-09, 16, 50.
- **Rà soát 07/12:** sheet tồn chi tiết theo lô hiện chỉ là khung, chưa có công thức; không có dữ liệu để chuyển.

### SX-KHO-31 — Sổ giao dịch kho

- **Đầu vào:** mọi phiếu kho đã ghi sổ.
- **Đầu ra:** bảng: ngày giao dịch, nguồn (loại phiếu), chiều, phân loại, kho, thương hiệu, mã, tên, ĐVT, số lượng; mở được phiếu gốc.
- **Quy tắc:** là sổ cái của kho, chỉ ghi thêm; sửa sai bằng dòng đảo, không sửa đè.
- **Ràng buộc:** không cho xóa dòng đã ghi sổ của kỳ đã chốt.
- **Liên kết:** SX-KHO-32, 44, 45.

### SX-KHO-32 — Tồn theo kỳ

- **Đầu vào:** từ ngày, đến ngày; bộ lọc kho, thương hiệu, mã, NCC.
- **Đầu ra:** tồn đầu kỳ, nhập, xuất, tồn cuối kỳ theo ba nhóm; bảng chi tiết từng giao dịch kèm tồn lũy kế sau giao dịch và cảnh báo âm; số giao dịch trong kỳ.
- **Quy tắc:** giao dịch trước *từ ngày* gộp thành đầu kỳ (thực tế và lỗi).
- **Liên kết:** SX-KHO-45; đối chiếu NCC theo kỳ.

### SX-KHO-33 — Giá trị tồn và đơn giá bình quân

- **Đầu vào:** đơn giá trên dòng nhập; đơn giá đầu kỳ.
- **Đầu ra:** đơn giá theo từng nhóm (đầu kỳ, nhập thực tế, nhập tạm, nhập lỗi, xuất, tồn); giá trị tồn; sổ tổng hợp tồn kho có giá để đối chiếu kế toán.
- **Quy tắc:** sổ NL / BTP: `Đơn giá bình quân gia quyền của nhóm = Tổng thành tiền các dòng của nhóm / Tổng số lượng của nhóm`; đơn giá xuất lấy bằng đơn giá nhập thực tế bình quân; đơn giá đầu kỳ chung = Σ(số lượng × đơn giá) / Σ số lượng. Sổ VTBB: mục lục ghi *trung bình cộng giá các lần nhập*; báo cáo VTBB lại dùng giá Min / Max của danh mục. ERP: `value = Σ(qty × unit_price)`, `avg_cost = value / qty` trên toàn bộ sổ của khóa.
- **Ràng buộc:** phải chốt một phương pháp và chốt giá trước hay sau VAT (câu hỏi 4, 5).
- **Liên kết:** Giá vốn, chi phí thu mua phân bổ vào giá của ERP.
- **Rà soát 07/12:** đơn giá đầu kỳ trên sổ NL / BTP là **tổng** các đơn giá, và bình quân không tính đầu kỳ. Luật ERP: `(GT đầu kỳ + GT nhập) / (SL đầu kỳ + SL nhập)` theo kho + thương hiệu + mã, giá chưa VAT là gốc. Sổ VTBB dùng trung bình cộng giá các lần nhập: không theo. Chi tiết ở tệp 13 mục 4.7.

### SX-KHO-34 — Hai góc nhìn tồn SX và KD

- **Đầu vào:** quy cách thực tế theo SX và theo KD trên dòng xuất theo đơn.
- **Đầu ra:** hai bộ số trừ thực tế và xuất tạm; hai sổ tồn (chi tiết và tổng) cho SX và cho KD.
- **Quy tắc:** cùng công thức SX-KHO-16, chỉ khác quy cách đem nhân. Chênh giữa hai sổ là phần đóng tối ưu thể tích.
- **Ràng buộc:** nếu giữ hai sổ thì chỉ một sổ là sổ gốc để đối chiếu với NCC (đề xuất: sổ SX).
- **Liên kết:** SX-KHO-24 (chênh lệch đưa vào chi phí KD).
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** ERP giữ **một sổ** theo lượng thật (lượng thực đóng, thực xuất); góc nhìn KD là **báo cáo tính ra** từ sổ đó theo
  quy cách KD, không phải sổ thứ hai (phần mềm khác làm kiểu này, gọi là *catch weight*: hai đơn vị trên một dòng, một đơn vị là
  gốc). Cần phòng Sản xuất xác nhận trước khi thiết kế.

### SX-KHO-35 — Tồn nội bộ và tồn thuế

- **Đầu vào:** giao dịch nội bộ (theo thương hiệu) và giao dịch thuế (theo pháp nhân, theo hóa đơn).
- **Đầu ra:** hai số tồn cho cùng mã + kho; cột *đủ nội bộ*, *đủ thuế* khi duyệt đơn.
- **Quy tắc:** phía thuế tồn chỉ đổi khi có hóa đơn (mua, bán nội bộ, NCC xuất trả); cùng công ty chuyển kho thì thuế không xử lý. Mục tiêu dài hạn nguồn ghi: sau khi đồng bộ mã thuế và mã nội bộ thì BĐM chỉ còn một bảng.
- **Ràng buộc:** quyết định phạm vi: ERP giữ cả hai sổ, hay chỉ sổ nội bộ và nhận số thuế từ Misa (câu hỏi 1).
- **Liên kết:** SX-KHO-23, kế toán, Misa.
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** ERP chỉ giữ **sổ nội bộ**; số tồn thuế nạp từ Misa để hiện cột *đủ thuế* khi duyệt đơn, ERP không tự ghi sổ thuế.
  Cần Kế toán xác nhận trước khi thiết kế.

### SX-KHO-36 — Cảnh báo tồn

- **Đầu vào:** sổ tồn; Min, MOQ; ngưỡng ngày.
- **Đầu ra:** nhãn trên dòng tồn và danh sách cảnh báo.
- **Quy tắc:**
  - *Tồn âm*: tồn thực tế nhỏ hơn 0 (tô đỏ).
  - *Dưới mức an toàn*: tồn nhỏ hơn Min (tô vàng). *Dưới MOQ*: tô cam.
  - *Không giao dịch quá 30 ngày*: sổ VTBB tính từ ngày giao dịch cuối; sổ NL / BTP ghi *Không giao dịch n ngày* tính từ ngày nhập cuối khi chưa từng xuất, hoặc *Giao dịch lần cuối n ngày* tính từ ngày xuất cuối.
  - Sổ NL / BTP dùng ngưỡng cứng: tồn trên 500 *An toàn*; từ 200 đến 500 *Theo dõi*; dưới 200 *Cần nhập hàng* (chung cho mọi đơn vị tính, cần thay bằng Min theo mã).
- **Liên kết:** SX-KHO-05, 46, 47; thông báo của ERP.
- **Rà soát 07/12:** ngưỡng cứng 500 / 200 trên báo cáo VTBB thay bằng Min / MOQ; HSD còn lại theo mục 2.6; thiếu mốc cảnh báo lần 3; ngày đến hạn ghi *tự động* nhưng không có công thức.

### SX-KHO-37 — Tồn thành phẩm tại NCC GC

- **Đầu vào:** sổ nhập, chuyển, trả TP.
- **Đầu ra:** theo NCC × mã hàng × NSX: tổng tồn, số ngày tồn tại NCC, HSD còn lại.
- **Quy tắc:** `Tổng tồn = Nhập TP + Nhập mẫu + Nhập dư − Chuyển kho + Trả hàng − Xuất xử lý + Nhập sau xử lý`; `Số ngày tồn = Hôm nay − Ngày nhập`.
- **Ràng buộc:** tồn quá số ngày lưu kho miễn phí của NCC thì cảnh báo phát sinh phí.
- **Liên kết:** SX-KHO-13, 43.

### SX-KHO-38 — Nạp số liệu tồn NCC GC gửi

- **Đầu vào:** ngày báo cáo, NCC, kho, mã và tên vật tư theo NCC, ĐVT, số giao nhận trong kỳ theo NCC (không bắt buộc), tồn cuối kỳ theo NCC, ghi chú (số biên bản, email); tệp đính kèm gốc.
- **Đầu ra:** bản ghi kỳ đối chiếu, sẵn sàng so.
- **Quy tắc:** mỗi NCC có mẫu báo cáo riêng, nên cần bước ghép cột khi nạp; mã NCC đổi sang mã DEGO qua SX-KHO-04.
- **Ràng buộc:** thiếu kho thì không so được (một mã có thể nằm ở nhiều kho).
- **Liên kết:** SX-KHO-39.
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** đối chiếu với nơi gia công đi theo hướng bot / cổng MCP, áp cho cả SX-KHO-38 đến 42: bot đọc tệp nơi gia công
  gửi, ghép cột theo mẫu của từng nơi, đổi mã nơi gia công sang mã DEGO (SX-KHO-04), nộp một **kỳ đối chiếu nháp**; hệ thống tính
  chênh lệch (SX-KHO-39, 41); người có quyền xem và xác nhận, ghi hướng xử lý (SX-KHO-40); in biên bản (SX-KHO-42). Chủ dự án
  chốt để sau, chưa thiết kế.

### SX-KHO-39 — Đối chiếu tự động với NCC GC

- **Đầu vào:** bản ghi kỳ của NCC; sổ tồn và sổ giao dịch của mình tại ngày báo cáo; dung sai.
- **Đầu ra:** từng dòng: giao dịch theo NCC (G), theo hệ thống (H), lệch số lượng, tồn theo NCC (J), tồn theo hệ thống (K), lệch tồn, kết luận; bảng tổng hợp bốn nhóm VTBB, BTP, TP, hàng lỗi.
- **Quy tắc:** `Lệch số lượng = H − G`; `Lệch tồn = K − J` (dương là sổ mình nhiều hơn NCC báo). Kết luận: *Khớp* (lệch trong dung sai); *Lệch*; *Không tìm thấy Mã + Kho*; *Thiếu Kho*. Dung sai = % hao hụt cho phép trong hợp đồng với NCC: lệch trong ngưỡng thì **không cần biên bản**, vượt ngưỡng thì lập *Biên bản kiểm tra và giải trình* (vòng 2 câu 10.4).
- **Mốc so (vòng 2 câu 10.1):** tồn của mình tại **ngày NCC gửi số**, không phải ngày cuối tháng.
- **Khóa so co giãn (vòng 2 câu 10.3):** so theo mã, kho, thương hiệu, số lô, nhưng chỉ tới mức chi tiết nhất mà số NCC gửi có. Ví dụ họ chỉ gửi mã và số lượng thì cộng mọi thương hiệu, mọi lô của mã đó ở kho của họ rồi mới so; họ gửi kèm số lô thì so từng lô.
- **Ràng buộc:** so với **tồn thực tế** (không gồm phần giữ cho đơn); chỉ tính trên đúng kho của NCC đó; mã có ở sổ mình mà NCC không báo cũng phải hiện ra.
- **Liên kết:** SX-KHO-25, 40, 42.
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** theo hướng bot / cổng MCP ghi ở SX-KHO-38.

### SX-KHO-40 — Lịch sử đối chiếu và xử lý chênh lệch

- **Đầu vào:** kết quả kỳ; hướng điều chỉnh với NCC GC; nguyên nhân, ghi chú; trạng thái xử lý chênh lệch; người xử lý, hạn.
- **Đầu ra:** hồ sơ theo kỳ; danh sách chênh lệch còn mở.
- **Quy tắc:** mỗi dòng lệch phải đóng bằng một trong: sửa sổ mình (phiếu điều chỉnh tăng hoặc giảm), NCC sửa sổ, ghi hao hụt, NCC bồi thường. Drive, Misa nội bộ, Misa thuế ra ba số khác nhau thì soát chứng từ gốc và tìm nguyên nhân trước, không mặc định sửa nguồn nào (vòng 2 câu 10.5, 10.6).
- **Ràng buộc:** nguồn ghi rõ phần này *chưa theo dõi xử lý sau đối chiếu* — là khoảng trống cần ERP lấp.
- **Liên kết:** SX-KHO-25, đánh giá định kỳ NCC GC (tiêu chí đối chiếu tồn).
- **Rà soát 07/12:** sheet đối chiếu của QLDL (tệp 7) không có công thức, đối chiếu tay; cột *Dư cuối* chưa có định nghĩa (vòng 3).
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** theo hướng bot / cổng MCP ghi ở SX-KHO-38.

### SX-KHO-41 — So sánh các lần NCC gửi

- **Đầu vào:** hai kỳ báo cáo liên tiếp của cùng NCC.
- **Đầu ra:** theo mã: tồn cuối và dư cuối lần gần nhất, lần trước, chênh lệch; ngày kiểm tồn tại NCC; số lần gửi.
- **Quy tắc:** `Chênh lệch tồn cuối = Lần gần nhất − Lần trước`; khác 0 thì tô đỏ để xem có giao dịch giải thích không.
- **Liên kết:** SX-KHO-38.
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** theo hướng bot / cổng MCP ghi ở SX-KHO-38.

### SX-KHO-42 — Biên bản xác nhận tồn và giải trình chênh lệch

- **Đầu vào:** kết quả đối chiếu đã duyệt.
- **Đầu ra:** *Biên bản xác nhận tồn kho cuối kỳ* (hai bên ký, mỗi bên một bản); *Biên bản kiểm tra và giải trình chênh lệch* (nội bộ); lưu bản ký.
- **Quy tắc:** QLSX ký theo giấy ủy quyền; biên bản tách theo pháp nhân.
- **Ràng buộc:** mục lục ghi *chưa xác định phiếu in* — cần phòng Sản xuất đưa mẫu.
- **Liên kết:** SX-KHO-44, Công nợ.
- **Rà soát 07/12:** biên bản hiện không có mã, không có giá trị; ERP cấp mã và ghi giá trị theo đơn giá bình quân.
- **Ý tưởng để sau (24/12/2026, chưa duyệt):** theo hướng bot / cổng MCP ghi ở SX-KHO-38.

### SX-KHO-43 — Phí lưu kho và hao hụt NCC tính

- **Đầu vào:** phía mình: loại (phí lưu kho, hao hụt, chi phí khác), số chứng từ Misa, NCC, ngày ghi nhận, diễn giải, số tiền, số ngày công nợ, hình thức thanh toán, số hóa đơn; phía NCC: ngày chứng từ, số hóa đơn, số tiền.
- **Đầu ra:** bảng đối chiếu: chênh lệch tiền, khớp hóa đơn, tình trạng hạn, trạng thái, nguyên nhân và hướng xử lý.
- **Quy tắc:** `Ngày đến hạn thanh toán = Ngày ghi nhận + Số ngày công nợ`; `Chênh lệch = Số tiền nội bộ − Số tiền NCC`; trạng thái *Khớp hoàn toàn / Lệch số tiền / Thiếu bên NCC*; hạn *Trong hạn / Quá hạn n ngày*. Phí lưu kho thực tế theo chính sách từng NCC (theo pallet mỗi tháng, theo thùng mỗi ngày, hoặc miễn phí), phân bổ về thương hiệu.
- **Ràng buộc:** phí lưu kho không sinh từ ĐMH, cần loại công nợ riêng.
- **Liên kết:** Công nợ, Giá vốn, SX-KHO-06, 37.
- **Rà soát 07/12:** phí lưu kho tính trên **tồn thực tế và tồn lỗi** (ghi chú sổ VTBB); đơn giá ví dụ theo pallet / tháng hoặc theo thùng / ngày; phí lưu bãi, bốc xếp; thuế suất phí gia công sang chai 8 %, phần còn lại 5 % đang gõ cứng. Phí lưu kho không vào giá trị tồn (tệp 13 mục 4.7).

### SX-KHO-44 — Chốt kỳ kho

- **Đầu vào:** nơi gia công (kho của họ) và ngày chốt.
- **Đầu ra:** ảnh chụp tồn cuối kỳ theo khóa; kỳ bị khóa.
- **Quy tắc:** khóa **riêng từng nơi gia công** ngay khi hai bên khớp số, không chờ các nơi khác (vòng 2 câu 10.7); ví dụ nơi A khớp ngày 05 thì khóa kho nơi A ngày 05, nơi B còn lệch vẫn mở. Nguồn cũ chỉ ghi *cuối tháng có thể lưu tệp tồn kho để đối chiếu về sau*; trên ERP là thao tác chốt kỳ: lưu số, chặn thêm / sửa giao dịch có ngày trong kỳ đã chốt, mở lại phải có quyền.
- **Liên kết:** SX-KHO-07, 31, 42.

### SX-KHO-45 — Báo cáo xuất nhập tồn theo kỳ

- **Đầu vào:** kỳ (tháng, quý, năm, khoảng tùy chọn); lọc kho, thương hiệu, loại hàng.
- **Đầu ra:** theo loại hàng, theo thương hiệu, theo kho, theo NCC bán: tồn đầu, nhập, xuất thực tế, hao hụt, nhập lỗi, tồn cuối, tỷ lệ, chi phí lưu kho; so cùng kỳ năm trước; tổng toàn bộ.
- **Quy tắc:** công thức ở mục 6.
- **Liên kết:** SX-KHO-02 (nhóm báo cáo), xuất Excel.

### SX-KHO-46 — Tuổi tồn, tồn lâu, tồn chết

- **Đầu vào:** sổ tồn, ngày nhập cuối, ngày xuất cuối; ngưỡng.
- **Đầu ra:** số ngày tồn; nhóm tuổi; cờ tồn lâu; nhóm luân chuyển; 10 mã tồn lâu giá trị lớn nhất.
- **Quy tắc:** công thức ở mục 6.
- **Ràng buộc:** ngày nhập đầu kỳ làm sai tuổi tồn nếu không có ngày nhập thật.
- **Liên kết:** SX-KHO-07, 49.
- **Rà soát 07/12:** ngày xuất cuối trên sổ bỏ qua xuất ngoài sản xuất nên tuổi tồn bị dài ra; ERP lấy mọi loại xuất.

### SX-KHO-47 — Đề xuất đặt hàng theo Min, MOQ

- **Đầu vào:** tồn có thể sản xuất; Min, MOQ; số đang đặt chưa về.
- **Đầu ra:** danh sách mã dưới Min kèm số đề xuất đặt; tạo YCMH nháp.
- **Quy tắc:** `Số đề xuất đặt = Làm tròn lên( max(Min − Tồn có thể sản xuất − Số đang đặt chưa về, 0) / MOQ ) × MOQ`; MOQ bằng 0 thì không làm tròn.
- **Liên kết:** Thu mua (YCMH), SX-KHO-05.

### SX-KHO-48 — Báo cáo hao hụt và lỗi nhập

- **Đầu vào:** giao dịch có cờ hao hụt; giao dịch nhập lỗi; định mức hao hụt theo loại hàng và theo NCC GC.
- **Đầu ra:** tỷ lệ và giá trị hao hụt theo loại, theo NCC GC, tô đỏ khi vượt; tỷ lệ lỗi nhập theo NCC bán hàng.
- **Quy tắc:** công thức ở mục 6.
- **Liên kết:** đánh giá NCC, SX-KHO-25.
- **Rà soát 07/12:** tỷ lệ thu hồi theo công thức mới ở SX-KHO-26 và mục 6.4.

### SX-KHO-49 — Dashboard kho và kiểm tra dữ liệu

- **Đầu vào:** cấu hình: năm báo cáo, kỳ, % chi phí lưu kho giả định, ngưỡng tồn lâu, ngưỡng vượt nhu cầu, ngưỡng luân chuyển, chế độ đơn giá.
- **Đầu ra:** chỉ số chính; tồn theo loại, thương hiệu, kho; tuổi tồn; top tồn lâu; khối kiểm tra dữ liệu (phân loại chưa khai báo, mã ngoài danh mục, thiếu ngày, chênh giữa dashboard và báo cáo tháng).
- **Quy tắc:** các số kiểm tra phải bằng 0 mới tin báo cáo. Khi dữ liệu đã ở ERP, phần *mã ngoài danh mục* và *phân loại lạ* tự hết nhờ chọn từ danh mục.
- **Liên kết:** tổng quan kho `/inventory` của ERP.

### SX-KHO-50 — Báo cáo NL / BTP và sổ theo dõi vấn đề

- **Đầu vào:** kỳ báo cáo; dữ liệu lô, đơn, QC, hóa đơn, dự trù KD.
- **Đầu ra:** chỉ tiêu: tổng tồn, tổng phí lưu kho, số dòng tồn vượt mức tối đa, số lô sắp hết hạn trong 90 ngày, tỷ lệ đơn đúng tiến độ, tỷ lệ QC đạt, tỷ lệ hao hụt, số dòng thiếu hóa đơn, tỷ lệ đáp ứng dự trù KD, tỷ lệ đơn gấp; sổ vấn đề (mã, ngày phát hiện, nhóm, mã hàng, lô / đơn, mô tả, nguyên nhân, ưu tiên, phương án, người phụ trách, hạn, trạng thái, kết quả).
- **Quy tắc:** nguồn mới có khung và tên chỉ tiêu, chưa có công thức; danh sách báo cáo mong muốn còn gồm công suất phối BTP theo NCC, tồn hóa đơn theo số CAS.
- **Liên kết:** SX-KHO-30, 36; phần Công việc của ERP có thể thay sổ vấn đề.

### SX-KHO-51 — Hàng nhập khẩu đi đường và kho cảng

- **Đầu vào:** lần nhận của ĐMH nhập khẩu (số lượng, ngày giao lên tàu, ngày tới cảng, ngày về kho), bộ giá dự kiến và thực tế của lần nhận (tệp 13 SX-GV-10).
- **Đầu ra:** tồn ở hai kho ảo *Đi đường*, *Kho cảng*; tuổi hàng nằm cảng; cảnh báo lô nằm cảng quá ngưỡng.
- **Quy tắc:** quy trình ở mục 3.12; giá trị theo bộ dự kiến tới khi có bộ thực tế; không cho xuất sản xuất từ hai kho ảo.
- **Liên kết:** Thu mua (ĐMH, lần giao), tệp 13 mục 4.6.

### SX-KHO-52 — Hàng của khách và của nơi gia công tại kho nơi gia công

- **Đầu vào:** cờ chủ sở hữu trên dòng nhập, xuất: DEGO, khách hàng (kèm mã khách), nơi gia công.
- **Đầu ra:** tồn theo chủ sở hữu; tồn của khách chỉ có số lượng.
- **Quy tắc:** chỉ hàng DEGO vào giá trị tồn và tồn có thể sản xuất; hàng của khách chỉ dùng cho đơn của chính khách đó.
- **Liên kết:** tệp 11 mục 3.5 (ba bên cấu thành), tệp 13 mục 4.8 (khách cấp vật tư không có giá vốn).

### SX-KHO-53 — Xuất trả nhà cung cấp và nhập hàng đổi

- **Đầu vào:** lần nhận gốc của ĐMH, số trả, lý do, chứng từ; khi đổi: số nhận lại.
- **Đầu ra:** phiếu xuất trả; phiếu nhập hàng đổi trỏ về phiếu trả; khoản giảm công nợ nếu không đổi.
- **Quy tắc:** số trả không vượt số đã nhận của lần nhận gốc; hàng trả đang ở tồn lỗi thì trừ tồn lỗi.
- **Liên kết:** Thu mua (đổi trả khi nhập lỗi), Công nợ.

### SX-KHO-54 — Phiếu điều chỉnh tồn

- **Đầu vào:** kho, thương hiệu, mã, số tăng hoặc giảm, lý do (đối chiếu, kiểm kê, hao hụt, đóng dư, sai nhập), chứng từ gốc.
- **Đầu ra:** giao dịch *Điều chỉnh tăng / giảm*; nhật ký người duyệt.
- **Quy tắc:** bắt buộc lý do và người duyệt; kỳ đã chốt thì điều chỉnh vào kỳ đang mở. Hao hụt, đóng dư không còn ghi gộp vào ô số lượng của dòng xuất.
- **Liên kết:** SX-KHO-39, 42, 44, 55. ERP đã có loại `adjust` trên sổ phát sinh, mở rộng thêm lý do và duyệt.

### SX-KHO-55 — Kiểm kê cuối năm theo pháp nhân

- **Đầu vào:** kỳ kiểm kê, pháp nhân, danh sách kho; số đếm theo mã (và lô với NL / BTP).
- **Đầu ra:** biên bản kiểm kê theo pháp nhân (có mã, có giá trị); phiếu điều chỉnh sinh từ chênh lệch.
- **Quy tắc:** quy trình ở mục 3.13; trong lúc kiểm kê khóa giao dịch của kho đang đếm.
- **Liên kết:** SX-KHO-42, 44, 54; Kế toán.

---

## 6. Báo cáo và chỉ số kho

Nguồn công thức chủ yếu là tệp *BC VTBB* (báo cáo tự tính, người dùng chỉ cập nhật bốn sheet: giao dịch, danh mục, Min MOQ, cấu hình) và các cột công thức ở sổ tồn NL / BTP. Các ngưỡng dưới đây là ô cấu hình, không phải hằng số cứng.

### 6.1. Tồn theo kỳ

| Chỉ số | Công thức | Ghi chú |
|---|---|---|
| Tồn cuối kỳ | `Tồn đầu kỳ + Nhập trong kỳ − Xuất trong kỳ` | Tính riêng cho ba nhóm thực tế, tạm, lỗi |
| Tồn có thể sản xuất (báo cáo VTBB) | `Tồn thực tế + Tồn tạm` | Tồn tạm âm nghĩa là đã xuất giữ cho đơn chưa sản xuất |
| Giá trị nhập, giá trị xuất của kỳ | `Σ Số lượng × Đơn giá dùng` của các giao dịch thuộc nhóm báo cáo *Nhập*, *Xuất* | *Đầu kỳ* và *Chuyển kho* không tính |
| Giá trị tồn | `Tồn × Đơn giá dùng` | Mã chưa có giá thì giá trị 0 và được đếm riêng (chỉ số *thiếu đơn giá*) |
| Đơn giá dùng (báo cáo VTBB) | Đơn giá nhập tay nếu lớn hơn 0; nếu không thì theo chế độ: giá Min, giá Max, hoặc `(Min + Max) / 2` | Trên ERP nên thay bằng đơn giá bình quân của sổ kho |

Các chiều xem: loại hàng (10 loại VTBB suy từ ba ký tự đầu của mã, ghi đè được theo từng mã), thương hiệu, kho, NCC bán hàng, tháng, quý, năm, khoảng ngày tùy chọn, so cùng kỳ năm trước.

### 6.2. Tồn lâu, tồn chết, luân chuyển

| Chỉ số | Công thức | Ngưỡng mặc định |
|---|---|---|
| Số ngày tồn | `Ngày báo cáo − Ngày nhập cuối` (khi tồn lớn hơn 0) | — |
| Tồn lâu | Số ngày tồn lớn hơn ngưỡng của loại hàng | 90 ngày; mỗi loại có thể đặt ngưỡng riêng |
| Nhóm luân chuyển | Theo số ngày kể từ lần xuất cuối: *Nhanh*, *Chậm*, *Tồn chết* | Đến 30 ngày; đến 90 ngày; quá 90 ngày hoặc chưa từng xuất |
| Tuổi tồn | Chia giá trị tồn theo 5 khoảng | 0–30, 31–60, 61–90, 91–180, trên 180 ngày |
| Xuất bình quân ngày | `Xuất thực tế 90 ngày gần nhất / 90` | — |
| Số ngày đủ dùng | `Tồn có thể sản xuất / Xuất bình quân ngày` | — |
| Vượt nhu cầu | Số ngày đủ dùng lớn hơn ngưỡng | 180 ngày |
| Số ngày tồn kho bình quân (DIO) | Theo loại hàng | — |
| Không giao dịch | `Hôm nay − Ngày giao dịch cuối` lớn hơn ngưỡng | 30 ngày (sổ tồn VTBB) |
| Tồn thành phẩm tại NCC | `Hôm nay − Ngày nhập` | So với số ngày lưu kho miễn phí của NCC |
| Tuổi tồn hàng lỗi | `Ngày báo cáo − Ngày ghi nhận sự cố`; nhóm 0–30, 31–60, 61–90, trên 90 ngày | Theo dõi % giá trị tồn lỗi trên 60 ngày |

### 6.3. Min, MOQ và số đề xuất đặt

- Dưới Min: `Tồn có thể sản xuất < Min`.
- `Số đề xuất đặt = Làm tròn lên( max(Min − Tồn có thể sản xuất − Số đang đặt chưa về, 0) / MOQ ) × MOQ`. MOQ bằng 0 thì lấy đúng phần thiếu.
- Ví dụ: Min 500, tồn có thể sản xuất 120, đang đặt 0, MOQ 1.000 thì đề xuất 1.000. Min 5.000, tồn 1.200, đang đặt 1.000, MOQ 1.500 thì thiếu 2.800, đề xuất 3.000.
- Sổ NL / BTP hiện dùng ba mức cứng 500 / 200 cho mọi mã; cần chuyển sang Min theo mã + kho.

### 6.4. Hao hụt so với định mức

| Chỉ số | Công thức | Nguồn |
|---|---|---|
| Tỷ lệ hao hụt theo số lượng | `Số lượng hao hụt / Số lượng nhập × 100%` | Sổ tồn VTBB (khối % hao hụt theo NCC GC) |
| Tỷ lệ hao hụt theo giá trị | `Giá trị hao hụt / Giá trị xuất thực tế` | Báo cáo VTBB theo loại hàng |
| Định mức hao hụt theo loại VTBB | Thùng 2%, nhãn 3%, túi 3%, hộp 2%, chai 1%, nắp 1%, khay 2%, băng keo 2%, bao bì in khác 3%, khác 2% | Báo cáo VTBB › cấu hình |
| Định mức hao hụt theo NCC GC | Theo hợp đồng từng NCC (có NCC ghi *theo thực tế*) | Danh mục NCC GC |
| Vượt định mức | Tỷ lệ thực tế lớn hơn định mức thì tô đỏ, nêu tên NCC | Căn cứ yêu cầu NCC bồi thường |
| Chênh lệch khi phối BTP | `Lượng NL cần theo định mức − Lượng NL thực xuất`; `BTP cần phối − BTP thực phối` | Danh sách phối BTP |
| Quyết toán vật tư với NCC GC | `Đã xuất − Đã dùng theo định mức − Tồn thực tế` | Quy trình ngưng hợp tác NCC |
| Tỷ lệ lỗi nhập | `Giá trị nhập lỗi / Giá trị tổng nhập`, theo NCC bán hàng | Báo cáo VTBB |
| Tỷ lệ thu hồi sau xử lý lại | `Số lượng sử dụng được / (Số lượng sử dụng được + Số lượng tiêu hủy)` | Yêu cầu xử lý lại |

Hai công thức tỷ lệ hao hụt dùng **mẫu số khác nhau** (số lượng nhập và giá trị xuất); phải chốt một cách (câu hỏi 8).

### 6.5. Đối chiếu NCC GC

- `Lệch số lượng giao dịch = Giao dịch theo hệ thống − Giao dịch theo NCC`.
- `Lệch tồn = Tồn theo hệ thống − Tồn NCC báo`.
- Chỉ số theo dõi đề xuất: số dòng khớp / tổng số dòng theo NCC và theo kỳ; giá trị chênh lệch còn mở; số ngày từ khi phát hiện đến khi đóng chênh lệch; số lần NCC gửi báo cáo trong kỳ. Kết quả này là đầu vào tiêu chí *đối chiếu công nợ / tồn* trong đánh giá định kỳ NCC GC.

### 6.6. Giá trị tồn có giá và chi phí lưu kho

- Sổ tổng hợp tồn kho có giá: số lượng và giá trị theo đầu kỳ, nhập, xuất, tồn, *tương tự báo cáo tồn kho trên phần mềm kế toán*, phục vụ giá vốn và đối chiếu kế toán.
- Đơn giá bình quân gia quyền: `Σ Thành tiền nhập / Σ Số lượng nhập` theo khóa kho × thương hiệu × mã.
- Chi phí lưu kho **ước tính** (báo cáo VTBB): `Chi phí một tháng = Giá trị tồn × % chi phí lưu kho` (mặc định 1,5%); `Lũy kế = Giá trị tồn × % × Số ngày tồn / 30`.
- Chi phí lưu kho **thực tế**: theo bảng kê của NCC (đơn giá × số pallet, m² hoặc thùng × thời gian), đối chiếu cuối tháng theo biên bản tồn, phân bổ về thương hiệu.

### 6.7. Chỉ số theo đơn

- `Số TP chưa sản xuất = Số đặt NCC − Tổng TP đã có hàng`.
- `Vật tư đang giữ cho đơn = Số TP chưa sản xuất × Định mức`.
- `Còn thiếu = Tồn − Xuất tạm − Đơn chờ xuất`.
- Số ngày từ lúc đơn duyệt đến *ngày đủ VTBB*, *ngày đủ NL / BTP* (nội bộ và thuế).

---

## 7. Dữ liệu chính

Cột **ERP** ghi bảng hiện có nếu dùng lại được.

### 7.1. Kho

| Trường | Ghi chú | ERP |
|---|---|---|
| Mã kho, tên viết tắt, tên đầy đủ, địa chỉ, đang dùng | Mã trùng mã kho Misa | `tab_warehouse` (`code`, `name`, `address`, `is_active`) |
| Loại kho | DEGO; tại NCC GC; kho lỗi; thương mại; ảo | Chưa |
| NCC GC | Kho đặt tại NCC nào | Chưa |
| Kho lỗi đi cặp | Trỏ tới kho lỗi của cùng địa điểm | Chưa |
| Loại hàng chứa | NL, BTP, VTBB, TP | Chưa |
| Thông tin nhận hàng | Người nhận, giờ làm việc, thời gian báo trước | Chưa |

### 7.2. Loại giao dịch kho

Mã, tên, chiều (+1 / −1), nhóm tồn (thực tế, tạm, lỗi), nhóm báo cáo (nhập, xuất, đầu kỳ, chuyển kho), cờ hao hụt, phạm vi áp dụng, diễn giải, đang dùng. ERP: chưa có (cột `ref_type` của `tab_inventory_move` chỉ nhận `gr`, `adjust`).

### 7.3. Phiếu kho (đầu phiếu)

| Trường | Ghi chú |
|---|---|
| Số phiếu, ngày chứng từ, ngày ghi sổ | Số phiếu theo mẫu `<số thứ tự>/<ddmm>` hoặc theo quy tắc mã chứng từ của ERP |
| Loại phiếu | Nhập; xuất theo đơn; xuất ngoài sản xuất; chuyển kho; xuất bán nội bộ; đưa vào chi phí; nhập / chuyển / trả TP; số dư đầu kỳ; điều chỉnh sau đối chiếu |
| Phân loại giao dịch | Từ danh mục 7.2 |
| Pháp nhân, thương hiệu | Pháp nhân đứng tên phiếu; thương hiệu chủ hàng |
| Kho xuất, kho nhập | Một hoặc cả hai tùy loại phiếu |
| Chứng từ gốc | ĐMH và lần giao; đơn TP; lệnh phối; mã sự cố; mã yêu cầu xử lý lại; kỳ đối chiếu |
| NCC GC, đơn vị làm việc với NCC | — |
| Lý do, ghi chú, ghi chú trên phiếu gửi NCC | — |
| Người đề nghị, người lập, người duyệt, ngày duyệt | — |
| Vận chuyển | Phương án, tài xế, số xe |
| Hóa đơn | Số hóa đơn, đơn vị nhận hóa đơn, tên trên hóa đơn |
| Trạng thái phiếu | Nháp; chờ duyệt; đã ghi sổ; đã hủy |
| Trạng thái thực hiện | Chưa gửi; đã gửi NCC; chờ vận chuyển; đang vận chuyển; hoàn thành |
| Tệp đính kèm | Ảnh phiếu của kho NCC GC, bản chụp có chữ ký hai bên, biên bản |

ERP: chưa có bảng phiếu kho chung; phiếu nhập ngầm `tab_goods_receipt` (mã, ĐMH, lần giao, công ty, kho, mã hàng, số nhận, ngày nhận, kết quả kiểm, ghi chú) không có trạng thái.

### 7.4. Dòng phiếu kho

Mã hàng, tên, ĐVT; số lượng yêu cầu, số lượng thực; đơn giá, thành tiền; nhóm tồn; số lô, NSX, HSD, số CAS; dòng V sản xuất, dòng V kinh doanh, màu; kết quả Lab, hàm lượng thực tế; mã BĐM, định mức; mã đơn TP; ghi chú dòng. ERP: `tab_inventory_move` (`company_id`, `warehouse_code`, `product_code`, `qty`, `unit_price`, `ref_type`, `ref_id`, `note`) — thiếu thương hiệu, nhóm tồn, lô, ngày ghi sổ.

### 7.5. Xuất theo đơn (giữ hàng và trừ thực tế)

Đơn TP; mã hàng TP; NCC GC; kho; thương hiệu; mã BĐM; mã vật tư; định mức; số lượng đặt NCC; tổng cần xuất; số chốt; các lần có thành phẩm (ngày, số TP, lượng vật tư trừ); lượng đang giữ; quy cách nhãn, quy cách thực tế SX, quy cách KD, tỷ trọng (BTP); trạng thái dòng; trạng thái duyệt; ngày đủ nội bộ, ngày đủ thuế. ERP: chưa có.

### 7.6. Tồn kho

| Trường | Ghi chú | ERP |
|---|---|---|
| Pháp nhân, kho, mã hàng | Khóa hiện có | `tab_inventory` (`company_id`, `warehouse_code`, `product_code`) |
| Thương hiệu | Thêm vào khóa | Chưa |
| Lô | Khóa của tồn chi tiết NL / BTP, TP | Chưa |
| Tồn thực tế, tồn tạm, tồn lỗi, đang giữ cho đơn, có thể sản xuất | — | Chỉ có `qty` |
| Đơn giá bình quân, giá trị tồn | — | `avg_cost`, `value` |
| Ngày nhập cuối, ngày xuất cuối, ngày giao dịch cuối | — | Chưa |
| Trạng thái sử dụng | Sử dụng được / không | Chưa |

### 7.7. Min, MOQ

Mã hàng, kho, thương hiệu, Min, MOQ, NCC phụ trách, số đang đặt chưa về, ghi chú. ERP: chưa có.

### 7.8. Lệnh phối BTP

Mã lệnh phối (NCC, nội bộ), ngày yêu cầu, người yêu cầu, NCC GC, mã BĐM BTP, BTP cần phối, dòng V, màu, số lượng cần phối, số lượng thực phối, chênh lệch, tiến độ, đơn vị nhận hóa đơn phối trộn; dòng NL: mã, định mức cho 1.000 lít (kg), lượng cần, lượng thực xuất, chênh lệch. ERP: chưa có.

### 7.9. Ánh xạ mã vật tư NCC GC

NCC GC, mã vật tư NCC, tên vật tư NCC, mã DEGO, ghi chú. ERP: chưa có.

### 7.10. Kỳ đối chiếu tồn NCC GC

- **Đầu kỳ đối chiếu:** NCC GC, kho, ngày báo cáo, ngày kiểm tồn tại NCC, lần gửi thứ mấy, nhóm hàng (VTBB, BTP, TP, hàng lỗi), tệp NCC gửi, trạng thái (nháp, đã đối chiếu, đã ký biên bản), người duyệt, bản biên bản đã ký.
- **Dòng đối chiếu:** mã NCC, mã DEGO, ĐVT, giao dịch theo NCC, giao dịch theo hệ thống, lệch số lượng, tồn theo NCC, tồn theo hệ thống, lệch tồn, dung sai, kết luận, hướng điều chỉnh, nguyên nhân, trạng thái xử lý, phiếu điều chỉnh liên quan.

ERP: chưa có.

### 7.11. Phí lưu kho và hao hụt

Loại (phí lưu kho, hao hụt, chi phí khác), NCC GC, kỳ, ngày ghi nhận, diễn giải, số tiền phía mình, số tiền phía NCC, số chứng từ kế toán, số hóa đơn, số ngày công nợ, ngày đến hạn, hình thức thanh toán, thương hiệu chịu, trạng thái đối chiếu. ERP: chưa có (công nợ `payable` chỉ sinh từ ĐMH).

### 7.12. Chuyển trạng thái hàng lỗi

Ngày, mã sự cố, mã hàng, NCC GC, kho xuất, kho nhập, số lượng, trạng thái từ, trạng thái đến, mã yêu cầu xử lý lại, nhóm lỗi, giá vốn đơn vị, giá trị, diễn giải. ERP: chưa có.

### 7.13. Bổ sung sau rà soát 07/12

| Thực thể | Trường chính | Ghi chú |
|---|---|---|
| Dòng giao dịch kho (bổ sung) | chủ sở hữu (DEGO / khách / nơi gia công), mã khách, dòng V kinh doanh, dòng V sản xuất, nguồn số lượng TP (cấn trừ / mới / chiết khấu bằng hàng / mẫu), số hóa đơn (nhiều - nhiều) | SX-KHO-52, SX-KHO-13 |
| Phiếu trả nhà cung cấp, nhập hàng đổi | lần nhận gốc, số trả, lý do, phiếu đổi đi cặp, trạng thái | SX-KHO-53 |
| Phiếu điều chỉnh | kho, thương hiệu, mã, số, chiều, lý do, chứng từ gốc, người duyệt | SX-KHO-54 |
| Kỳ kiểm kê | pháp nhân, ngày, danh sách kho, trạng thái, biên bản (mã, giá trị) | SX-KHO-55 |
| Phân loại trễ của đơn | đơn, ngày yêu cầu, ngày nơi gia công sản xuất, số ngày lệch, loại trễ (5 giá trị) | SX-KHO-14 |

---

## 8. Liên kết với phần khác

| Phần | Kho nhận gì | Kho trả gì |
|---|---|---|
| Sản phẩm và định mức (SX-SP) | Danh mục mã NL, BTP, VTBB, TP (ERP: `tab_product`, có sẵn mã hàng, tên pháp lý, phân loại, ĐVT, mã HH liên kết); BĐM VTBB của TP (ERP: `tab_packaging_bom`, `tab_packaging_bom_part`); BĐM BTP; quy cách, tỷ trọng, dòng V, màu; nhóm hàng và số ngày quy định (`tab_item_group`) | Lịch sử sử dụng vật tư theo BĐM; tồn theo mã; cảnh báo BĐM chưa duyệt khi xuất |
| Thu mua (YCMH, ĐMH, nhận hàng) | Lần giao của ĐMH (`tab_po_delivery`: kho, số nhận, ngày nhận, số hóa đơn, tiền vận chuyển, kết quả kiểm) sinh nhập kho; số đang đặt chưa về; giá nhập | Đề xuất đặt theo Min / MOQ thành YCMH nháp; kho nhận trên YCMH (`warehouse_code`); số tồn để KD kiểm trước khi dự trù; yêu cầu đổi trả khi nhập lỗi |
| Đơn hàng gia công | Đơn TP (mã đơn, NCC, mã hàng, số KD đặt, số gửi NCC, ngày yêu cầu sẵn kho); số TP có hàng theo từng lần; hủy đơn | Trạng thái duyệt đủ VTBB, đủ NL / BTP (ngày đủ nội bộ, thuế; mã BĐM; cấu thành); số vật tư đã dùng cho đơn; phiếu xuất kho kèm LSX |
| Sự cố | Mã sự cố, phương án, yêu cầu xử lý lại | Tồn lỗi theo kho và trạng thái; số lượng đạt, số hao hụt / tiêu hủy sau xử lý; giá trị hàng lỗi |
| Giá vốn | Phí phối, phí đóng gói, chính sách NCC | Giá nhập kho VTBB, NL / BTP; đơn giá bình quân; giá trị tồn; lượng hao hụt; chênh lệch đóng tối ưu thể tích; phí lưu kho phân bổ theo thương hiệu |
| Công nợ | Số ngày công nợ theo NCC | Khoản phải trả không qua ĐMH: phí lưu kho, phí phối; khoản phải thu NCC: bồi thường hao hụt vượt mức, hàng NCC làm mất; công nợ nội bộ khi xuất bán giữa thương hiệu |
| NCC GC (hồ sơ, đánh giá) | Chính sách hao hụt, lưu kho, MOQ; danh sách kho | Kết quả đối chiếu tồn, tỷ lệ hao hụt, tiến độ xử lý chênh lệch cho đánh giá định kỳ; quyết toán tồn khi ngưng hợp tác |
| Lab | Kết quả test, hàm lượng thực tế | Yêu cầu test khi nhập tạm; mẫu xuất thử |
| Kế toán và Misa | Mã kho, khoản mục chi phí, tồn thuế | Phiếu in gửi trong ngày; sổ tổng hợp tồn có giá |
| Đặt xe | — | Yêu cầu xe khi chuyển kho bằng xe công ty |

---

## 9. Câu hỏi cần phòng Sản xuất chốt

Vòng 1 (gửi 30/11/2026) phòng Sản xuất đã trả lời đủ phần Kho; tổng hợp, mâu thuẫn và ảnh hưởng tới thiết kế ở
[`nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](../nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md). Câu còn hỏi lại ở [`cau-hoi/04-cau-hoi-vong-2.md`](cau-hoi/04-cau-hoi-vong-2.md).

**Kết quả vòng 1 đè lên thân tài liệu này** ở các điểm sau (thân sửa dần khi làm từng tính năng):

- §2.1: không có kho tổng; KHO SX_VTBB là kho vật tư bao bì tách khỏi NL / BTP; gộp kho trùng Agri Future.
- §2.2: khóa tồn gồm kho, công ty sở hữu hóa đơn, thương hiệu, mã (NL / BTP thêm lô).
- §2.3, SX-KHO-26: hàng lỗi là tình trạng trong cùng kho (còn hỏi lại vòng 2 câu 3.1).
- SX-KHO-34: tồn Sản xuất và Kinh doanh gộp một sổ chung. SX-KHO-35: phần mềm giữ cả tồn nội bộ và tồn thuế.
- SX-KHO-19: chặn hẳn giao dịch làm tồn âm, không chỉ cảnh báo. Vật tư trừ theo số thành phẩm thực nhận.
- §3.9: đối chiếu 1 lần mỗi tháng; khóa sổ sau khi đối chiếu khớp, QLSX mở lại, lưu lịch sử. Vật tư dư để lại nơi gia công.
- SX-KHO-33: giá nhập đã gồm VAT, chưa gồm vận chuyển; giá tồn theo kho + thương hiệu + mã, NL / BTP thêm giá theo lô; phiếu xuất
  và chuyển không in giá; phí lưu kho không vào giá trị tồn; không ghi giảm giá trị hàng lỗi, tồn lâu.
- Vật tư bao bì không theo lô. Mức tồn tối thiểu do Kinh doanh đưa ra.

**Tài liệu phòng cập nhật 07/12/2026 đè lên thân tài liệu này** (tổng hợp và nguồn ở
[`nghien-cuu/25`](../nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md)):

- §3.9, SX-KHO-44: Drive quản lý dữ liệu thêm *Lịch kỳ đối chiếu*: rà hóa đơn hạn ngày 28, đối chiếu tồn với nơi gia công hạn
  ngày 05 tháng sau, đối chiếu công nợ với Misa hạn ngày 07, lưu lịch sử hạn ngày 10.
- SX-KHO-42: thêm tệp mẫu *Biên bản xác nhận tồn kho các NCC GC*, mỗi nơi gia công một sheet (9 nơi), chia nhóm NL, VTBB,
  HH và BTP; cột đơn vị, tồn thực tế, tình trạng. Mẫu ghi *căn cứ lập báo cáo tài chính cuối năm*, lịch lại ghi hằng tháng:
  cần hỏi kỳ nào ký biên bản.
- SX-KHO-25, SX-KHO-48: thêm mẫu *Biên bản hao hụt* (số theo chứng từ, số thực tế, hao hụt, tỷ lệ, nguyên nhân, khả năng thu
  hồi, ý kiến nơi gia công) và *Chi phí hao hụt* (thành tiền = số hao hụt đã xác nhận × đơn giá; bên chịu: nơi gia công, công
  ty, hay chia hai). Hao hụt BTP theo dạng là bảng tham số có hiệu lực từ ngày, đến ngày.
- SX-KHO-43: ba sheet phí lưu kho và hao hụt chuyển từ tệp 7 (đối chiếu tồn) sang tệp 8 (đối chiếu công nợ).
- SX-KHO-01, §7.1: checklist bàn giao có danh sách 7 kho kèm người giữ; thiếu kho xử lý, cần xác nhận là danh sách thật.
- SX-KHO-13: quy trình thêm checklist kiểm hàng thành phẩm nhận từ nơi gia công.
- Sheet *XK SX VTBB* và các sheet xuất kho vật tư, xuất kho BTP đã xóa dữ liệu cũ, chỉ để mẫu; các sheet nhập, xuất, tồn của
  tệp xuất nhập tồn NL / BTP không đổi.

**Rà soát lại 07/12/2026** (bảng điểm ở [`nghien-cuu/26`](../nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md)): các điểm
còn để ngỏ của phần Kho gửi ở [`cau-hoi/05-cau-hoi-vong-3.md`](cau-hoi/05-cau-hoi-vong-3.md) mục 4: mượn giữa thương hiệu, trả
nhà cung cấp và đổi hàng, hàng nhập khẩu đi đường, hàng của khách, nhập chiết khấu bằng hàng, xuất bán VTBB có trừ tồn không,
xuất xử lý lỗi trừ tồn nào, kiểm kê cuối năm, kho chưa có trong danh mục, mã nơi gia công mang trạng thái, *Dư cuối*, phí lưu
kho trên tồn tạm.

Danh sách câu hỏi cũ (bản 0.1) giữ ở [`90-phu-luc-cau-hoi-phong-san-xuat.md`](90-phu-luc-cau-hoi-phong-san-xuat.md) mục C.

## 10. Phase, cách dùng, sheet thay thế, báo cáo

Thứ tự phase đã được chủ dự án duyệt ngày 26/11/2026 ([lộ trình](../plans/261126-lo-trinh-san-xuat-gia-cong/plan.md)): phần Kho làm ở **phase 2** (kho lõi, VTBB) và **phase 4** (kho cho sản xuất).

### 10.1 Có những chức năng nào

| Nhóm chức năng | Làm được gì | Tính năng | Phase |
|---|---|---|---|
| Danh mục kho và loại giao dịch | Kho DEGO, kho tại từng NCC gia công (mỗi NCC một kho thường và một kho lỗi), kho thương mại; danh mục loại nhập / xuất để mọi phiếu ghi cùng một cách | SX-KHO-01, 02, 06 | 2 |
| Tồn theo thương hiệu | Tồn ghi theo Kho + Thương hiệu + Mã hàng (nếu phòng Sản xuất chốt giữ cách này) | SX-KHO-03 | 2 |
| Số dư đầu kỳ | Nhập tồn đầu kỳ từ sheet hiện có bằng Excel | SX-KHO-07 | 2 |
| Nhập kho | Nhập từ đơn mua hàng của Thu mua (đã có), nhập khác (đổ thu, dư sau sản xuất, cho tặng) | SX-KHO-08, 12 | 2 |
| Xuất ngoài sản xuất, chuyển kho | Phiếu đề nghị xuất, chuyển giữa kho DEGO và kho NCC, giữa các NCC; chặn xuất âm kho | SX-KHO-19, 21, 22 | 2 |
| Tồn và sổ giao dịch | Tồn tức thời ba nhóm (thực tế, tạm, lỗi), tồn có thể sản xuất, sổ giao dịch từng mã (thẻ kho), giá trị tồn theo đơn giá bình quân | SX-KHO-29, 31, 33 | 2 |
| Min, MOQ và đề xuất đặt | Khai tồn an toàn và số đặt tối thiểu theo mã + kho; hệ đề xuất số cần đặt và chuyển thành yêu cầu mua hàng sang Thu mua | SX-KHO-05, 36, 47 | 2 |
| NL / BTP theo lô | Nhập theo số lô, ngày sản xuất, hạn sử dụng, kết quả Lab; nhập tạm chờ kiểm duyệt; tồn chi tiết theo lô | SX-KHO-09, 10, 30 | 4 |
| Phối BTP | Lệnh phối: xuất nguyên liệu theo BĐM BTP, nhập BTP sau phối | SX-KHO-11 | 4 |
| Xuất cho sản xuất theo đơn | Đơn duyệt thì giữ hàng (xuất tạm); mỗi lần thực nhận thành phẩm thì trừ tồn thực tế = định mức x số thực nhận, không cộng hao hụt; đơn hoàn thành thì dòng sang *Xuất sản xuất*; kiểm đủ vật tư cho đơn; hủy đơn thì hoàn giữ hàng (*Hủy - không xuất*) | SX-KHO-14 … 20 | 4 |
| Thành phẩm | Nhập thành phẩm từ NCC, chuyển về kho, trả hàng, tồn thành phẩm tại NCC | SX-KHO-13, 37 | 4 (cùng phase 5) |
| Hàng lỗi và hao hụt | Chuyển sang kho lỗi theo trạng thái (nghi lỗi, chờ phương án, chờ xử lý lại), xuất hủy, ghi hao hụt, đưa vào chi phí | SX-KHO-24, 25, 26 | 4 |
| Đối chiếu tồn với NCC gia công | Nạp tệp tồn NCC gửi, hệ tự so theo mã + kho (thêm thương hiệu, số lô nếu số họ gửi có) với dung sai hao hụt, lưu lịch sử chênh lệch và cách xử lý, in biên bản | SX-KHO-04, 38 … 42 | 4 |
| Kỳ kho | Chốt kỳ, tồn theo kỳ, phí lưu kho và hao hụt NCC tính | SX-KHO-32, 43, 44 | 4 |
| Phiếu in | Phiếu đề nghị nhập, xuất, chuyển, xuất bán nội bộ, đưa vào chi phí | SX-KHO-23, 28 | 2 (mẫu cơ bản), 4 |
| Hai góc nhìn tồn, tồn thuế | Tồn BTP theo Sản xuất và theo Kinh doanh; tồn nội bộ và tồn thuế | SX-KHO-34, 35 | sau (chờ chốt) |
| Trả nhà cung cấp, điều chỉnh tồn | Xuất trả và nhập hàng đổi theo lần nhận gốc; phiếu điều chỉnh có lý do và người duyệt | SX-KHO-53, 54 | 2 |
| Hàng nhập khẩu, hàng của khách, kiểm kê năm | Kho ảo đi đường và kho cảng; tồn theo chủ sở hữu; kiểm kê cuối năm theo pháp nhân | SX-KHO-51, 52, 55 | sau |

### 10.2 Dùng ra sao

| Ai | Việc hằng ngày trên ERP |
|---|---|
| Điều phối VTBB | Nhận hàng mua về kho NCC (từ đơn mua hàng), lập phiếu chuyển kho, xuất ngoài sản xuất; xem tồn và cảnh báo dưới Min; bấm tạo yêu cầu mua hàng từ số đề xuất |
| Điều phối NL / BTP | Nhập nguyên liệu, BTP theo lô; lập lệnh phối; kiểm đủ BTP cho đơn |
| Điều phối thành phẩm | Ghi lần NCC có thành phẩm (hệ tự trừ VTBB, BTP theo định mức); nhập thành phẩm; chuyển hàng lỗi |
| QLDL | Nạp tệp tồn NCC gửi cuối kỳ, xem bảng chênh lệch, ghi cách xử lý, in biên bản; chốt kỳ |
| Kế toán | Xem giá trị tồn, phiếu xuất bán nội bộ, phiếu đưa vào chi phí |
| Kinh doanh | Tra tồn thành phẩm và tồn BTP có thể đóng hàng |
| Thu mua | Nhận yêu cầu mua hàng sinh từ đề xuất đặt; nhận hàng như hiện nay |

### 10.3 Thay được sheet nào

| Tệp | Sheet thay được | Phase |
|---|---|---|
| 4. XUẤT NHẬP TỒN - VTBB | NHẬP KHO VTBB, XUẤT KHO VTBB NGOÀI SX, TỒN KHO, THÔNG TIN (Min / MOQ), các phiếu đề nghị xuất / nhập / chuyển / xuất bán nội bộ / đưa vào chi phí | 2 |
| 4. XUẤT NHẬP TỒN - VTBB | XUẤT KHO VTBB SX, TỒN KHO THEO KỲ, DỮ LIỆU NCC, ĐỐI CHIẾU NCC, ĐỐI CHIẾU CÁC LẦN, LỊCH SỬ ĐỐI CHIẾU, LỊCH SỬ TỪ SỰ CỐ | 4 |
| BC VTBB (cả tệp) | DASHBOARD, BÁO CÁO THÁNG, BÁO CÁO QUÝ, TỔNG HỢP TÙY CHỌN, XNT VTBB, GIAO DỊCH VTBB, MIN MOQ, CẤU HÌNH | 2 (tồn, Min / MOQ), 4 (hao hụt, tồn lâu) |
| QUẢN LÝ NHÃN MÁC IDA GROUP | NHẬP KHO NHÃN MÁC, XUẤT KHO NHÃN MÁC, BÁO CÁO TỒN KHO NHÃN MÁC, ĐỊNH MỨC TỒN | 2 |
| 3. XUẤT NHẬP TỒN NL, BTP | Nhập kho NLBTP, 6. Xuất kho ngoài sản xuất, 6.1 Xuất kho theo ĐH thành phẩm, 4. DS PHỐI BTP, 4.1 LSX BTP, 8 và 8.1 Tồn kho SX, 9 và 9.1 Tồn kho Kinh doanh, 10 đến 10.3 đối chiếu NCC, Sổ tổng hợp tồn kho có giá, Báo cáo, Chi tiết báo cáo | 4 |
| Drive QLDL 7. Đối chiếu tồn kho (cả tệp) | Toàn bộ | 4 |
| Drive QLDL 1, 2, 4 | Tồn kho NCC (1); NHẬP KHO VTBB, Nhập kho NLBTP, Đối chiếu tồn kho VTBB / BTP, XK SX BTP, XK SX VTBB, XUẤT NHẬP TP (2 và 4) | 2 (nhập), 4 (còn lại) |
| Drive QL Giá vốn 1 và 3 | Tồn kho chi tiết / tổng BTP SX và VTBB SX, Giá nhập kho VTBB, Giá nhập kho NLBTP | 4 |
| ĐIỀU PHỐI THÀNH PHẨM, BC ĐP THÀNH PHẨM | NHẬP-XUẤT TP, BC TỒN KHO TẠI NCC GC, phiếu nhập kho thành phẩm | 4 (cùng phase 5) |

Sheet tồn kho đang bị chép ở ít nhất 6 tệp (hai tệp Xuất nhập tồn, QLDL 2, QLDL 7, Giá vốn 1, Giá vốn 3); sau phase 4
chỉ còn một nơi.

### 10.4 Báo cáo

| Báo cáo | Nội dung | Thay sheet | Tính năng | Phase |
|---|---|---|---|---|
| Tồn tức thời | Tồn thực tế, tạm, lỗi, có thể sản xuất theo kho, thương hiệu, mã | TỒN KHO; 8.1, 9.1 Tồn kho tổng | SX-KHO-29 | 2 |
| Sổ giao dịch (thẻ kho) | Mọi lần nhập, xuất, chuyển của một mã | GIAO DỊCH VTBB, LỊCH SỬ | SX-KHO-31 | 2 |
| Giá trị tồn | Số lượng x đơn giá bình quân theo kho, loại hàng | Sổ tổng hợp tồn kho có giá | SX-KHO-33 | 2 |
| Cần đặt hàng | Mã dưới tồn an toàn, số đề xuất đặt làm tròn theo MOQ, trừ số đang đặt chưa về | MIN MOQ, THÔNG TIN, ĐỊNH MỨC TỒN | SX-KHO-36, 47 | 2 |
| Xuất nhập tồn theo kỳ | Tồn đầu, nhập, xuất, tồn cuối theo tháng, quý, khoảng ngày | BÁO CÁO THÁNG, BÁO CÁO QUÝ, TỔNG HỢP TÙY CHỌN, TỒN KHO THEO KỲ | SX-KHO-32, 45 | 4 |
| Tồn theo lô và hạn sử dụng | Lô nào còn bao nhiêu, sắp hết hạn | 8. Tồn kho chi tiết | SX-KHO-30 | 4 |
| Tuổi tồn, tồn lâu, tồn chết | Mã không phát sinh lâu ngày, chi phí lưu kho ước tính | DASHBOARD của BC VTBB | SX-KHO-46 | 4 |
| Hao hụt và lỗi nhập | Hao hụt thực tế so định mức theo loại vật tư, tỷ lệ lỗi nhập theo NCC | BC VTBB | SX-KHO-48 | 4 |
| Đối chiếu tồn với NCC | Chênh lệch từng mã từng kỳ, trạng thái xử lý, so các lần NCC gửi | ĐỐI CHIẾU NCC, LỊCH SỬ ĐỐI CHIẾU, QLDL 7 | SX-KHO-39 … 42 | 4 |
| Tồn tại NCC gia công | VTBB, BTP, thành phẩm đang nằm ở từng NCC | BC TỒN KHO TẠI NCC GC, Tồn kho NCC | SX-KHO-37 | 4 |
| Đủ vật tư cho đơn | Đơn nào đủ VTBB, đủ BTP để sản xuất | Cột trạng thái ở sheet ĐIỀU PHỐI | SX-KHO-14 | 4 |
| Bảng điều khiển kho và kiểm tra dữ liệu | Số tổng, cảnh báo, dòng dữ liệu sai | DASHBOARD, Kiểm tra dữ liệu | SX-KHO-49 | sau |
