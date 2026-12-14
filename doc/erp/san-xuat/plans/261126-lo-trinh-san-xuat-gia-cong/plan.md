---
title: "Lộ trình phân hệ Sản xuất gia công: làm phần nào trước"
description: "Thứ tự các phase (không ước thời gian), cách chạy mỗi phase theo bảy bước, dữ liệu ban đầu, tác động lên phân hệ Thu mua, và mô tả hai module viết chi tiết trước: Sản phẩm và Kho — chức năng, cách dùng, thay sheet nào, báo cáo nào"
status: in-progress
priority: P1
branch: erp-v2
tags: [san-xuat, san-pham, kho, bom, lo-trinh]
created: 2026-11-26
---

# Lộ trình phân hệ Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 26/11/2026 | NSU209 (A1 Điều phối) | Nháp | — |
| 2 | 26/11/2026 | NSU209 (A1 Điều phối) | **Chủ dự án đã duyệt thứ tự phase** (26/11/2026) | — |
| 3 | 30/11/2026 | NSU209 (A1 Điều phối) | **Chủ dự án giữ thứ tự phase** (30/11/2026); thêm cách chạy mỗi phase (mục 2.1), dữ liệu ban đầu và hai luồng song song (mục 2.2), tác động lên phân hệ Thu mua (mục 6) | — |
| 4 | 14/12/2026 | NSU209 (A1 Điều phối) | Có cập nhật theo trả lời sửa 11–12/12 (KH-5.1, KH-3.2), xem mục ngay dưới | — |

## Cập nhật theo trả lời sửa 11–12/12 (bản 4, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Thứ tự phase
bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết: [nghiên cứu 27](../../nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md).

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KH-5.1 | Mục 2 (thứ tự phase): phần nơi gia công ở phase 8 | Làm xen **ngay sau dữ liệu gốc** (Sản phẩm): hợp đồng nơi gia công, cảnh báo hết hạn **trước 3 tháng** và đếm ngược ngày, hồ sơ giấy phép nơi gia công, **giấy tờ pháp lý sản phẩm**. Lý do: độc lập, có hạn pháp lý, chặn gửi đơn khi giấy tờ hết hạn. **Giá vốn làm sau Kho**, chờ Kế toán chốt cách tính | Chủ dự án chọn có đưa phần này lên song song với Kho hay không (đụng người làm: Sản phẩm đang giao Được) |
| KH-3.2 | Mục 2 (căn cứ xếp thứ tự) | Chín ưu tiên của phòng: dữ liệu gốc; kho nhập một lần dùng chung; giá vốn tức thời; pháp lý tự kiểm theo giấy phép gốc; lịch sử trễ của đơn; sự cố; hợp đồng nơi gia công đối soát tự động; luồng ký có thể ký số; nối Thu mua, Thiết kế, Kế toán, Kinh doanh | Khớp thứ tự đang làm (Sản phẩm, Kho, đơn hàng, sự cố) |
| KH-2.2 | Danh sách phase | Sáu quy trình chưa có: nhập ruột thu hồi và vật tư dư; khảo sát nguyên liệu, ruột; hao hụt phía thuế; test mẫu với Lab; phân quyền ký hồ sơ; kiểm đếm và khóa sổ kho tháng | Hai việc thuộc Kho (thu hồi, khóa sổ) đã có chỗ trong thiết kế Kho; bốn việc còn lại xếp phase sau |

Tệp này trả lời ba câu: **làm phần nào trước**, **hai module Sản phẩm và Kho gồm những chức năng gì, dùng ra sao**, và
**thay được sheet nào, báo cáo nào** của phòng Sản xuất. Không ước thời gian. Chi tiết từng tính năng (mã SX-SP, SX-KHO) ở
[`chuc-nang/11-san-pham.md`](../../chuc-nang/11-san-pham.md) và [`chuc-nang/12-kho.md`](../../chuc-nang/12-kho.md); bảng
tổng ở [`chuc-nang/01`](../../chuc-nang/01-yeu-cau-chuc-nang.md).

Bản 3 trả lời thêm hai câu: **mỗi phase chạy theo cách nào và khi nào coi là xong** (mục 2.1, 2.2), và **phân hệ Thu mua đang
chạy phải sửa những gì để dùng chung với Sản xuất** (mục 6).

**Mục đích** (chủ dự án chốt 30/11/2026): đưa công việc và quy trình của phòng Sản xuất từ các sheet lên phần mềm, từng việc
một. Việc này không chỉ giúp người quản lý nắm công việc và nhân sự tốt hơn, mà còn giúp người trực tiếp làm đỡ vất vả hơn.
Mọi phase và mọi tính năng đều soi lại với mục đích này trước khi làm.

## 1. Nguyên tắc xếp thứ tự

1. **Dữ liệu gốc trước, nghiệp vụ sau.** Kho cần mã hàng; đơn gia công cần định mức và tồn; giá vốn cần định mức và giá mua;
   sự cố cần đơn hàng và kho lỗi.
2. **Mỗi phase là một lát cắt dùng được ngay**, thay được một nhóm sheet cụ thể, không chờ làm hết mới dùng.
3. **Mở rộng phần đang có, không làm lại**: danh mục sản phẩm, kho, định mức bao bì (cụm Giá nguyên vật liệu sản xuất),
   bộ máy duyệt, nhập Excel, in phiếu đã có trên ERP.
4. **Mỗi phase xong khi số liệu ERP khớp sheet của phòng Sản xuất** trên cùng dữ liệu đầu vào (mục 5).

## 2. Các phase

| Phase | Làm gì | Module | Cần phase trước | Xong khi |
|---|---|---|---|---|
| **0. Chuẩn bị** | Phòng Sản xuất trả lời bộ ba tài liệu câu hỏi ([`chuc-nang/cau-hoi/`](../../chuc-nang/cau-hoi/README.md), bản 2.0, 145 câu: kế hoạch và cách làm việc, Sản phẩm, Kho); nạp thử dữ liệu thật từ sổ Quản lý nhãn mác lên dev (11.150 mã hàng hóa, 4.189 định mức bao bì) | Sản phẩm | — | Có câu trả lời về lô, tồn theo thương hiệu, tồn nội bộ / thuế, quy tắc mã; dữ liệu thật nạp được, đếm lỗi |
| **1. Sản phẩm lõi** | Danh mục mã hàng theo loại, thuộc tính, quy tắc sinh mã, ánh xạ mã DEGO - mã NCC, định mức bao bì có số lượng và đủ loại thành phần | Sản phẩm | 0 | Thiết kế và Điều phối VTBB khai mã, khai định mức trên ERP thay sổ nhãn mác |
| **2. Kho lõi (VTBB)** | Danh mục kho (kể cả kho tại NCC gia công), loại giao dịch, nhập, xuất ngoài sản xuất, chuyển kho, tồn ba nhóm, sổ giao dịch, giá trị tồn, Min / MOQ | Kho | 1 | Tồn VTBB trên ERP khớp sheet *TỒN KHO* của tệp Xuất nhập tồn VTBB |
| **3. Sản phẩm mở rộng (BOM đầy đủ)** | Công thức BTP, test mẫu, BĐM BTP, BĐM thành phẩm gộp (ruột + bao bì + phí gia công), bên cung ứng, phiên bản, duyệt định mức | Sản phẩm | 1 | Lượng nguyên liệu tính theo hàm lượng khớp sheet *BDM BTP*; định mức có phiên bản và người duyệt |
| **4. Kho cho sản xuất** | NL / BTP theo lô, nhập tạm chờ kiểm, phối BTP, xuất theo đơn thành phẩm và định mức, giữ hàng, kho lỗi, hao hụt, tồn theo kỳ, đối chiếu tồn với NCC gia công | Kho | 2, 3 | Tồn NL / BTP khớp sheet *Tồn kho chi tiết / tổng*; chạy được một kỳ đối chiếu với một NCC |
| **5. Đơn hàng gia công** | Kinh doanh lên đơn, duyệt 7 bộ phận, gửi NCC, tiến độ, lệnh sản xuất, KCS, nhận thành phẩm, xuất bán | Đơn hàng (mới) | 3, 4 | Một đơn đi trọn từ lên đơn tới nhập kho thành phẩm, kho tự trừ theo định mức |
| **6. Sự cố sản xuất** | Ghi nhận, phân nhóm lỗi, yêu cầu xử lý lại, chi phí, trách nhiệm, chỉ số NCC | Sự cố (mới) | 4, 5 | Sự cố gắn được với đơn và kho lỗi, ra báo cáo theo khung BC SỰ CỐ SX |
| **7. Giá vốn và công nợ NCC gia công** | Giá vốn thành phẩm từ định mức + giá mua + phí gia công; công nợ ngoài đơn mua (lưu kho, hao hụt, phạt), đối chiếu công nợ | Giá vốn, Công nợ | 3, 4, 5 | Giá vốn một thành phẩm khớp phiếu duyệt giá của phòng |
| **8. NCC gia công và báo cáo tổng** | Đưa NCC vào hợp tác, đánh giá định kỳ, ngưng hợp tác, bảng định mức thuế, vận chuyển, báo cáo điều hành | NCC gia công, Báo cáo | 5, 6 | — |
| **Chen được bất kỳ lúc nào** | **Pháp lý sản phẩm**: hồ sơ ủy quyền, giấy đăng ký, hợp quy, cảnh báo hết hạn 180 ngày | Pháp lý (mới, đứng riêng) | 1 | Nạp 369 dòng hồ sơ thật, có danh sách sắp hết hạn |

Phase 1–4 là hai module viết chi tiết trước (Sản phẩm, Kho), mô tả ở mục 3 và 4. Phase 5–8 mới có nguồn là các tệp Sheets của phòng (tra trong
[bản đồ tệp](../../nghien-cuu/ban-do-tep/README.md)), chưa viết tài liệu chức năng.

### 2.1 Mỗi phase chạy theo bảy bước

Bốn nguyên tắc làm việc với phòng Sản xuất (chủ dự án duyệt 30/11/2026, ghi ở mục 1 của
[`cau-hoi/03`](../../chuc-nang/cau-hoi/03-ke-hoach-va-cach-lam-viec.md)):

1. Phần mềm làm theo cách phòng Sản xuất đang làm; chỗ nào cần đổi thì hai bên bàn và phòng đồng ý trước.
2. Chỉ làm theo nội dung đã xác nhận bằng văn bản; chưa xác nhận thì chưa làm.
3. Mỗi việc làm xong là dùng được ngay.
4. Đạt khi phần mềm ra đúng con số theo cách tính phòng đã chốt và người dùng thử không còn vướng.

Mỗi phase đi đủ bảy bước, không nhảy bước:

| Bước | Làm gì | Ai làm | Kết quả |
|---|---|---|---|
| 1. Hỏi đáp | Gửi câu hỏi của phase, có thể nhiều vòng | Team DX hỏi, phòng Sản xuất trả lời | Bản trả lời bằng văn bản |
| 2. Viết lại và xác nhận | Team DX viết lại cách hiểu thành bản mô tả, phòng đọc và xác nhận từng dòng | Team DX, đầu mối của phòng | Bản mô tả đã xác nhận |
| 3. Chốt phạm vi | Liệt kê tính năng làm trong phase, tiêu chí chấp nhận, sheet sẽ thay | Team DX, chủ dự án | Danh sách tính năng và bộ ca đối chứng |
| 4. Làm phần mềm | Viết mã, bài kiểm, lên dev | Team DX | Bản chạy được trên dev |
| 5. Dùng thử | Người của phòng làm việc thật theo quy trình hiện tại trên phần mềm, song song với sheet | Người dùng thử của phòng | Sổ ghi chỗ vướng |
| 6. Gỡ chỗ vướng | Sửa từng chỗ vướng, ghi cách giải quyết | Team DX | Sổ chỗ vướng đóng hết |
| 7. Chốt | Số liệu hai bên khớp ổn định thì bỏ sheet của phase đó | Chủ dự án, đầu mối của phòng | Phase xong |

### 2.2 Dữ liệu ban đầu và hai luồng chạy song song

**Làm xong mã mà chưa có dữ liệu thì phase chưa xong.** Cột *Xong khi* ở bảng mục 2 đều là điều kiện về số liệu (tồn khớp
sheet, người của phòng khai mã trên ERP thay cho sổ), nên phải có bước nạp dữ liệu và chạy song song.

Dữ liệu phải nạp cho phase 1 và 2, theo thứ tự: danh mục dùng chung → mã hàng theo loại → định mức vật tư bao bì → bảng đối
chiếu mã với nơi gia công → danh mục kho → tồn đầu kỳ (SX-SP-54, SX-KHO-07). Mỗi bước có báo cáo dòng lỗi.

**Không chờ khớp số mới làm việc kế.** Khớp số là điều kiện để *chốt* phase và bỏ sheet, không phải điều kiện để *bắt đầu*
phase sau. Hai luồng chạy cùng lúc:

| Thời điểm | Phòng Sản xuất | Team DX |
|---|---|---|
| Đang hỏi đáp phase 1, 2 | Trả lời bộ ba tài liệu câu hỏi | Viết lại, xin xác nhận, chốt phạm vi |
| Phần mềm phase 1, 2 lên dev | Nạp dữ liệu, dùng thử, chạy song song với sheet một kỳ | Gỡ chỗ vướng; bắt đầu hỏi đáp phase 3 |
| Số liệu phase 1, 2 khớp ổn định | Bỏ sheet của phase 1, 2 | Làm phần mềm phase 3; hỏi đáp phase 4 |
| Cứ thế cho các phase sau | Dùng thử phase vừa xong | Hỏi đáp phase kế |

**Một chỗ bắt buộc khớp trước:** phần nào tự trừ kho (xuất theo định mức ở phase 4, đơn hàng ở phase 5) chỉ đưa vào dùng
thật khi tồn đầu kỳ của các kho liên quan đã khớp, nếu không số trừ ra sẽ sai ngay từ đầu.

**Thứ tự sau Sản phẩm lõi và Kho lõi:** giữ 3 → 4 → 5. Sản phẩm và Kho mỗi module có hai nửa (phase 1 và 3; phase 2 và
4); đơn hàng gia công đứng sau cả hai nửa sau vì một đơn cần định mức đầy đủ để tính lượng xuất và cần kho nguyên liệu, bán
thành phẩm để trừ. Phương án *đơn hàng rút gọn làm trước* (đơn chỉ theo dõi tiến độ và duyệt, kho chỉ tự trừ vật tư bao bì)
đã cân nhắc và không chọn, vì phòng Sản xuất phải ghi hai nơi lâu hơn, đi ngược mục đích. Xem lại khi phòng Sản xuất trả
lời câu 5.1 của tệp kế hoạch.

**Chưa chốt — ai nạp dữ liệu thật.** Phòng Sản xuất mới gửi biểu mẫu, số liệu thật họ giữ vì bảo mật. Hai cách: (a) phòng
tự nạp bằng chức năng nhập Excel theo tệp mẫu, team DX không thấy số liệu; (b) phòng giao tệp cho team DX nạp. Hướng
nghiêng: cách (a), team DX làm sẵn chức năng nhập và báo cáo dòng lỗi.

## 3. Module Sản phẩm

### 3.1 Có những chức năng nào

| Nhóm chức năng | Làm được gì | Tính năng | Phase |
|---|---|---|---|
| Danh mục mã hàng | Một danh mục cho nguyên liệu, bán thành phẩm, vật tư bao bì, thành phẩm, mã phí; lọc theo loại mã; mỗi loại có thuộc tính riêng (hàm lượng, tỷ trọng, chất liệu, cổ chai, kích thước, thương hiệu, pháp nhân hóa đơn, NCC sản xuất) | SX-SP-01 … 09 | 1 |
| Sinh mã và tên theo quy tắc | Chọn loại mã, hệ tự sinh mã (`NAP0123`, `NHG4995`, `THI0164`...) và ghép tên nội bộ, tên hóa đơn theo mẫu; chặn khai trùng | SX-SP-10, 11, 12 | 1 |
| Khai báo mã mới có duyệt | Người đề nghị lập phiếu khai báo, bộ phận phụ trách duyệt, kế toán nhận để khai Misa | SX-SP-13, 18 | 1 (duyệt ở 3) |
| Đồng bộ mã DEGO - mã NCC | Một mã DEGO ứng với mã nào của từng NCC gia công; dùng khi đối chiếu tồn và công nợ | SX-SP-14 | 1 |
| Hồ sơ nhãn mác | Tình trạng in nhãn, NCC duyệt nhãn, ghi chú độc quyền, hình nhãn và mockup gắn mã | SX-SP-08, 16 | 1 |
| Định mức bao bì | Mỗi thành phẩm dùng chai, nắp, nhãn, hộp, nhãn thùng, thùng, vật tư khác nào, số lượng bao nhiêu, quy cách thùng, nhà máy đóng hàng; tra ngược *mã vật tư này dùng ở sản phẩm nào*; nhập / xuất Excel | SX-SP-28, 29, 30, 38, 39, 41 | 1 |
| Công thức BTP và test mẫu | Danh sách công thức (dòng công thức cho Kinh doanh khác dòng gửi NCC), theo dõi công thức mới, phiếu test mẫu và kết quả Lab, khung sai số hàm lượng và chiết rót | SX-SP-15, 17, 19 … 24, 43, 44 | 3 |
| BĐM BTP | Nguyên liệu cho 1.000 kg / lít BTP, tự tính theo hàm lượng yêu cầu, hàm lượng thực của lô nguyên liệu và tỷ trọng | SX-SP-25, 26, 27 | 3 |
| BĐM thành phẩm | Gộp BTP ruột + bao bì + phí gia công; mỗi dòng ghi công ty hay NCC cung ứng; bung ra nhu cầu vật tư cho một đơn | SX-SP-31, 32, 33, 42 | 3 |
| Phiên bản và duyệt định mức | Định mức có mã phiên bản (`_01`, `_02`), người duyệt, ngày duyệt, in phiếu ký; định mức chưa duyệt không dùng để xuất kho | SX-SP-34, 35, 37 | 3 |
| Bản thuế của định mức | Bộ cấu thành thuế song song bộ nội bộ | SX-SP-36 | sau (chờ nguồn) |
| Sổ phụ theo sản phẩm | Cọc nhãn, khảo sát công nghệ VTBB tại NCC, mẫu cho tặng, tiêu chí KCS, chính sách theo sản phẩm tại NCC | SX-SP-45 … 52 | sau |
| Chuyển dữ liệu ban đầu | Nhập Excel mã hàng, định mức, ánh xạ mã từ các sheet hiện có | SX-SP-54 | 0, 1 |

### 3.2 Dùng ra sao

| Ai | Việc hằng ngày trên ERP |
|---|---|
| Thiết kế | Khai mã hàng hóa mới (hệ sinh mã và tên), gắn hình nhãn / mockup, cập nhật tình trạng in nhãn |
| Điều phối VTBB | Khai chai, nắp, nhãn, thùng mới; lập định mức bao bì cho thành phẩm; tra *đổi chai này thì ảnh hưởng sản phẩm nào* |
| Điều phối NL / BTP | Khai nguyên liệu, BTP; lập BĐM BTP, hệ tự tính lượng nguyên liệu theo hàm lượng lô |
| QLDL | Duyệt mã mới, duyệt định mức, gộp BĐM thành phẩm, giữ bảng ánh xạ mã với NCC |
| Lab / R&D | Nhập kết quả test mẫu, chốt công thức |
| Giá vốn, Thu mua | Đọc định mức và giá để tính chi phí (màn Tác động giá bao bì đã có dùng chính định mức này) |
| Kinh doanh | Tra mã, quy cách, tình trạng sản phẩm; chỉ thấy dòng công thức dành cho Kinh doanh |
| Kế toán | Nhận danh sách mã mới đã duyệt để khai Misa |

### 3.3 Thay được sheet nào

| Tệp | Sheet thay được | Phase |
|---|---|---|
| QUẢN LÝ NHÃN MÁC IDA GROUP | DANH SÁCH TỔNG, QUY TẮC ĐẶT MÃ, Bang chi tiet dinh muc (và bản 2023), DM CHAI, DM TÚINHÃN, DM THÙNG, DM VTBB, DM NSX, DATA | 1 |
| DRIVE ĐẦU VÀO SX | Admin, Data HH, Data NLBTP, Data VTBB, Data đồng bộ NCC GC, Nháp chung | 1 |
| 5 tệp khác | Các bản chép danh mục: *DATA 1*, *Data1*, *Data 1 (mới)*, *DATA MỚI*, *Quản lý nhãn mác* (ở Pháp lý, Điều phối, Giá vốn 1 và 2, hai tệp Xuất nhập tồn) | 1 |
| 4. XUẤT NHẬP TỒN - VTBB | DATA 2, KHAI BÁO VTBB, BDM VTBB, 9. Phiếu BDM VTBB TP | 1 |
| 3. XUẤT NHẬP TỒN NL, BTP | QUY TẮC, 1.1 DS và dòng công thức BTP, 2. Theo dõi công thức mới, 2.1 Theo dõi test mẫu, 3. BDM BTP, 3.1 Tính lượng NL và giá BTP | 3 |
| Drive QLDL 2 và 4 | BĐM VTBB, BĐM BTP (2); BĐM BTP, BĐM VTBB, BDM TP (4) | 1 (VTBB), 3 (BTP, TP) |
| Drive QL Giá vốn 1 và 2 | BDM TP | 3 |
| 4. XUẤT NHẬP TỒN - VTBB | KHẢO SÁT CÔNG NGHỆ VTBB, CỌC NHÃN VTBB, MẪU CHO TẶNG VTBB | sau |

Lợi trực tiếp: danh mục mã và định mức chỉ còn **một nơi**, các bộ phận không phải chép qua 5–6 tệp.

### 3.4 Báo cáo và tra cứu

| Báo cáo / tra cứu | Dùng để | Tính năng |
|---|---|---|
| Danh sách mã theo loại, thương hiệu, NCC sản xuất, tình trạng | Thay việc lọc sheet DANH SÁCH TỔNG | SX-SP-01, 05 |
| Mã thiếu thông tin, định mức thiếu thành phần hoặc thiếu quy cách thùng | Dọn dữ liệu trước khi dùng cho kho và đơn hàng | SX-SP-41 |
| Tra ngược vật tư dùng ở sản phẩm nào | Đổi mẫu chai, đổi NCC bao bì, ngưng mã | SX-SP-39 |
| Chi phí định mức của một thành phẩm (theo chai và theo thùng) | Đã có ở màn *Tác động giá bao bì*; mở rộng khi có BTP và phí gia công | SX-SP-40 |
| Định mức chờ duyệt, định mức theo phiên bản | Kiểm soát thay đổi định mức | SX-SP-34, 35 |
| Phiếu in BĐM có chữ ký | Thay phiếu BĐM in từ sheet | SX-SP-37 |
| Tình trạng nhãn (đã in, chưa in, tạm ngưng, độc quyền) | Thiết kế và Kinh doanh | SX-SP-16 |
| Lịch sử thay đổi mã và định mức | Ai sửa gì, khi nào | SX-SP-53 |
| Dữ liệu VTBB cho Kinh doanh | Kinh doanh tra bao bì, kích thước nhãn | SX-SP-52 |

## 4. Module Kho

### 4.1 Có những chức năng nào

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
| Xuất cho sản xuất theo đơn | Đơn duyệt thì giữ hàng (xuất tạm); mỗi lần NCC có thành phẩm thì trừ tồn thực tế = định mức x số thành phẩm; kiểm đủ vật tư cho đơn; hủy đơn thì hoàn giữ hàng | SX-KHO-14 … 20 | 4 |
| Thành phẩm | Nhập thành phẩm từ NCC, chuyển về kho, trả hàng, tồn thành phẩm tại NCC | SX-KHO-13, 37 | 4 (cùng phase 5) |
| Hàng lỗi và hao hụt | Chuyển sang kho lỗi theo trạng thái (nghi lỗi, chờ phương án, chờ xử lý lại), xuất hủy, ghi hao hụt, đưa vào chi phí | SX-KHO-24, 25, 26 | 4 |
| Đối chiếu tồn với NCC gia công | Nạp tệp tồn NCC gửi, hệ tự so theo mã + kho với dung sai hao hụt, lưu lịch sử chênh lệch và cách xử lý, in biên bản | SX-KHO-04, 38 … 42 | 4 |
| Kỳ kho | Chốt kỳ, tồn theo kỳ, phí lưu kho và hao hụt NCC tính | SX-KHO-32, 43, 44 | 4 |
| Phiếu in | Phiếu đề nghị nhập, xuất, chuyển, xuất bán nội bộ, đưa vào chi phí | SX-KHO-23, 28 | 2 (mẫu cơ bản), 4 |
| Hai góc nhìn tồn, tồn thuế | Tồn BTP theo Sản xuất và theo Kinh doanh; tồn nội bộ và tồn thuế | SX-KHO-34, 35 | sau (chờ chốt) |

### 4.2 Dùng ra sao

| Ai | Việc hằng ngày trên ERP |
|---|---|
| Điều phối VTBB | Nhận hàng mua về kho NCC (từ đơn mua hàng), lập phiếu chuyển kho, xuất ngoài sản xuất; xem tồn và cảnh báo dưới Min; bấm tạo yêu cầu mua hàng từ số đề xuất |
| Điều phối NL / BTP | Nhập nguyên liệu, BTP theo lô; lập lệnh phối; kiểm đủ BTP cho đơn |
| Điều phối thành phẩm | Ghi lần NCC có thành phẩm (hệ tự trừ VTBB, BTP theo định mức); nhập thành phẩm; chuyển hàng lỗi |
| QLDL | Nạp tệp tồn NCC gửi cuối kỳ, xem bảng chênh lệch, ghi cách xử lý, in biên bản; chốt kỳ |
| Kế toán | Xem giá trị tồn, phiếu xuất bán nội bộ, phiếu đưa vào chi phí |
| Kinh doanh | Tra tồn thành phẩm và tồn BTP có thể đóng hàng |
| Thu mua | Nhận yêu cầu mua hàng sinh từ đề xuất đặt; nhận hàng như hiện nay |

### 4.3 Thay được sheet nào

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

### 4.4 Báo cáo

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

## 5. Cách kiểm chứng mỗi phase

1. **Chốt nghiệp vụ:** mỗi tính năng có tiêu chí chấp nhận, người phụ trách bên Sản xuất xác nhận trước khi viết mã.
2. **Đối chứng với sheet:** lấy dòng ví dụ và công thức trong sheet làm bộ ca đối chứng; cùng đầu vào thì ERP phải ra đúng
   con số của sheet. Dữ liệu thật từ sổ Quản lý nhãn mác dùng để thử ở quy mô thật.
3. **Bài kiểm tự động** cho mỗi công thức và mỗi luật chặn (xuất âm kho, dựng lại tồn từ sổ giao dịch phải khớp).
4. **Người dùng chạy thử trên dev**, rồi chạy song song với Google Sheets; số tồn hai bên khớp ổn định thì mới bỏ sheet.

## 6. Tác động lên phân hệ Thu mua

Sản xuất và Thu mua dùng chung mã hàng, kho, nhà cung cấp, định mức và giá. Mục này liệt kê những chỗ Thu mua đang chạy
phải sửa, để biết trước khối lượng và không làm hỏng việc hằng ngày của phòng Thu mua.

Thay đổi theo từng quy trình của Thu mua (nhận hàng chuyển về thủ kho, đối chiếu ba bên, công nợ, thanh toán) và thứ tự
chuyển an toàn viết riêng ở
[`thu-mua/plans/261130`](../../../thu-mua/plans/261130-thu-mua-thay-doi-khi-co-kho-va-san-xuat/plan.md). Luồng chuẩn
và ba nấc nâng kho, công nợ đã nghiên cứu ở [`doc/plans/01`](../../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md).

### 6.1 Hai bên đang nối với nhau ở đâu

Kiểm trên mã nhánh `erp-v2` ngày 30/11/2026:

- **Kho hiện có rất mỏng.** Module `inventory` chỉ có tồn theo *công ty + kho + mã hàng* (một số `qty`, đơn giá bình quân,
  giá trị) và sổ phát sinh hai loại `gr` (nhận hàng), `adjust` (điều chỉnh tay). Chưa có phiếu xuất, chuyển kho, lô, hạn
  dùng, thương hiệu.
- **Thu mua chỉ ghi vào kho ở đúng một chỗ:** lần giao của đơn mua hàng (`purchase_order/delivery_service.py`) sinh phiếu
  nhập ngầm và dòng phát sinh `gr`. Sửa giá hoặc gỡ nhận hàng thì hàm `recompute_effects` ghi lại đúng dòng đó.
- **Dùng chung:** mã hàng `tab_product` (mã bất biến, nối bảy bảng chứng từ); nhà cung cấp `tab_supplier`; kho
  `tab_warehouse` (YCMH và ĐMH đã có `warehouse_code`); định mức bao bì và cụm Giá nguyên vật liệu sản xuất
  (`packaging_cost`, `product_price`); công nợ `payable` (chỉ sinh từ ĐMH).

Vì điểm ghi kho chỉ có một, phần phải sửa ở Thu mua hẹp và khoanh được; phần lớn việc của Sản xuất là **thêm mới bên
cạnh**, không sửa luồng YCMH → YCBG → ĐMH → thanh toán.

### 6.2 Các chỗ phải sửa

| # | Điểm nối | Sản xuất cần thêm | Phase | Thu mua bị ảnh hưởng thế nào | Mức |
|---|---|---|---|---|---|
| 1 | Danh mục mã hàng | Loại mã, vòng đời, thuộc tính theo phân loại (bảng riêng), sinh mã theo quy tắc | 1 | Chỉ thêm trường và bảng; YCMH, YCBG, ĐMH chọn mã như cũ | Thấp |
| 2 | Định mức bao bì, cụm Giá NVL | Số lượng trên dòng, thêm loại thành phần, nhiều mã cùng loại, bên cung ứng | 1 | Công thức chi phí đổi sang *Σ giá × số lượng*, kết quả cũ giữ nguyên; mẫu nhập Excel và API danh mục đổi sang dạng dòng | Vừa |
| 3 | Nhận hàng ĐMH vào kho | Kho có loại và gắn nơi gia công; tồn thêm chiều thương hiệu; danh mục loại giao dịch | 2 | Khóa tồn đổi nên phải chuyển dữ liệu `tab_inventory`; lần giao cần biết thương hiệu (mặc định *Dùng chung*) | Vừa |
| 4 | Giá nhập kho | Sheet lấy giá đã gồm VAT và vận chuyển | 2 | Phải chốt giá ghi vào sổ phát sinh là giá nào; hiện ghi đơn giá gốc của dòng ĐMH, chưa cộng VAT, tiền vận chuyển đi riêng sang công nợ | Vừa — chờ trả lời mục 6 tệp câu hỏi Kho |
| 5 | YCMH sinh từ kho và từ đơn gia công | Đề xuất đặt theo Min / MOQ thành YCMH nháp; bung định mức thành nhu cầu mua | 2, 5 | Thêm nguồn sinh YCMH; luồng duyệt và xử lý của Thu mua không đổi | Thấp |
| 6 | Khai mã mới có duyệt | Phiếu khai báo mã, duyệt theo loại mã | 3 | Hiện tạo mã là dùng ngay; nếu bắt duyệt thì người Thu mua khai nguyên liệu, bán thành phẩm phải chờ | Vừa — chỉ áp cho loại mã của Sản xuất |
| 7 | Phiên bản và duyệt định mức | Số phiên bản, bản hiện hành, trạng thái duyệt | 3 | Mọi truy vấn của cụm Giá NVL phải thêm điều kiện bản hiện hành; phải chuyển dữ liệu | **Cao** — thay đổi lớn nhất ở cụm giá |
| 8 | Nhận nguyên liệu, bán thành phẩm theo lô | Số lô, ngày sản xuất, hạn dùng, hàm lượng thực, kết quả Lab; nhập tạm chờ kiểm | 4 | Màn nhận hàng thêm trường; hàng chờ Lab chưa tính vào tồn dùng được | **Cao** — đổi màn Thu mua dùng hằng ngày |
| 9 | Sửa giá ĐMH sau khi đã nhận hàng | Phiếu xuất mang đơn giá, kỳ kho đã chốt | 4 | Hiện sửa giá thì bình quân tính lại từ sổ phát sinh; khi đã có xuất kho và chốt kỳ thì sửa giá ngược phải có luật (chặn theo kỳ, hoặc ghi dòng chênh lệch) | **Cao** — cần thiết kế riêng |
| 10 | Hồ sơ nhà cung cấp | Chính sách hao hụt, phí lưu kho, đánh giá nơi gia công | 4, 8 | Chỉ thêm trường | Thấp |
| 11 | Công nợ | Khoản ngoài ĐMH: phí lưu kho, phí phối, phạt, bồi thường hao hụt | 7 | `payable` chỉ sinh từ ĐMH; phải thêm nguồn công nợ khác và màn đối chiếu | **Cao** |

### 6.3 Nhận định

- **Phase 1 và 2 gần như chỉ thêm**, Thu mua không đổi cách dùng; chỗ đáng lưu ý duy nhất là khóa tồn thêm thương hiệu
  (dòng 3) và giá nhập kho (dòng 4).
- **Phần sửa nặng dồn về bốn chỗ ở các phase sau:** phiên bản định mức (phase 3), màn nhận hàng theo lô và sửa giá sau
  nhận hàng (phase 4), công nợ ngoài ĐMH (phase 7). Có thời gian để thiết kế kỹ trước khi tới.

### 6.4 Luật giữ Thu mua an toàn

1. **Bật theo nhóm hàng hoặc loại kho.** Trường và bước mới ở màn Thu mua chỉ hiện khi dòng hàng thuộc nhóm của Sản xuất
   (nguyên liệu, bán thành phẩm, vật tư bao bì) hoặc kho nhận là kho gia công; chứng từ khác chạy đúng như hôm nay.
2. **Chỉ thêm cột và bảng**, không đổi nghĩa cột đang dùng; mã hàng giữ luật bất biến.
3. **Một lớp ghi kho duy nhất.** Thu mua tiếp tục ghi qua lần giao ĐMH; phiếu kho mới của Sản xuất đi qua cùng lớp ghi sổ
   phát sinh, không mở đường ghi thứ hai.
4. **Mỗi phase liệt kê tệp Thu mua bị đụng** ở bước chốt phạm vi và chạy lại cổng kiểm của Thu mua (ĐMH, nhận hàng, giá
   NVL, công nợ) trước khi lên dev.
5. **Việc đụng cụm Giá NVL báo trước cho người đang làm cụm đó** (mục 7 dòng 4).

Việc nên làm sớm: trước khi viết mã phase 2, viết một bản thiết kế ngắn cho ba điểm nối (khóa tồn thêm thương hiệu, giá
nhập kho, sửa giá sau nhận hàng), vì ba điểm này quyết định cấu trúc sổ phát sinh dùng cho mọi phase sau.

## 7. Quyết định của chủ dự án

**Ngày 26/11/2026**

| # | Việc | Quyết định |
|---|---|---|
| 1 | Thứ tự phase ở mục 2 | **Duyệt.** |
| 2 | Viết chi tiết trước hai module Sản phẩm và Kho | **Duyệt**: dùng tài liệu đã viết ([`11`](../../chuc-nang/11-san-pham.md), [`12`](../../chuc-nang/12-kho.md)), bổ sung thêm phần cách dùng, sheet thay thế, báo cáo (đã thêm 26/11) |
| 3 | Bản câu hỏi cho phòng Sản xuất | Gom vào phụ lục [`chuc-nang/90`](../../chuc-nang/90-phu-luc-cau-hoi-phong-san-xuat.md) (71 câu, 10 câu chặn ở mục A). Đã thay bằng dòng 5. |
| 4 | Mở rộng định mức bao bì (thêm *Hộp*, *Vật tư khác*, số lượng trên dòng) trong đợt tối ưu duoc-CR-784 | Chủ dự án tự trao đổi với người làm cụm đó sau; chưa giao |

**Ngày 30/11/2026**

| # | Việc | Quyết định |
|---|---|---|
| 5 | Bộ câu hỏi gửi phòng Sản xuất | Ba tài liệu bản 2.0, tổng 145 câu, ở [`chuc-nang/cau-hoi/`](../../chuc-nang/cau-hoi/README.md): kế hoạch và cách làm việc (đọc trước), Sản phẩm, Kho. Chủ dự án đang đọc và cho đồng nghiệp xem thử; chưa gửi phòng Sản xuất |
| 6 | Mục đích và bốn nguyên tắc làm việc | **Duyệt** (đầu tệp và mục 2.1) |
| 7 | Cách chạy mỗi phase | **Duyệt** bảy bước ở mục 2.1: hỏi đáp, viết lại và xác nhận, chốt phạm vi, làm phần mềm, dùng thử, gỡ chỗ vướng, chốt |
| 8 | Thứ tự sau Sản phẩm lõi và Kho lõi | **Giữ 3 → 4 → 5**; không làm đơn hàng rút gọn trước. Xem lại khi phòng Sản xuất trả lời câu 5.1 |
| 9 | Nạp dữ liệu và làm việc kế | Chạy hai luồng song song như mục 2.2; khớp số là điều kiện chốt phase, không phải điều kiện bắt đầu phase sau |
| 10 | Ai nhận hàng và ghi tồn | **Hướng** (chưa chốt chi tiết): nhận hàng thuộc về thủ kho, Thu mua không nhập tồn kho, tiền đi sau khi đối chiếu ba bên (đơn mua hàng, phiếu nhập kho, hóa đơn). Thay đổi theo từng quy trình Thu mua ở [`thu-mua/plans/261130`](../../../thu-mua/plans/261130-thu-mua-thay-doi-khi-co-kho-va-san-xuat/plan.md) |

**Còn chờ chủ dự án quyết**

| # | Việc | Hướng nghiêng |
|---|---|---|
| a | Ai nạp dữ liệu thật của phòng Sản xuất (mục 2.2) | Phòng tự nạp bằng chức năng nhập Excel |
| b | Có viết trước bản thiết kế ba điểm nối với Thu mua không (mục 6.4) | Có, trước khi viết mã phase 2 |
| c | Bản mô tả sản phẩm [`cau-hoi/00`](../../chuc-nang/cau-hoi/00-ban-mo-ta-san-pham.md) giữ hay bỏ | Giữ, dựng lại sau khi phòng Sản xuất trả lời |

Việc tiếp theo: chủ dự án đọc xong bộ ba tài liệu thì gửi phòng Sản xuất; trong lúc chờ trả lời, viết bản thiết kế ba điểm
nối với Thu mua (nếu duyệt dòng b) và tiêu chí chấp nhận, bộ ca đối chứng cho lát cắt đầu (phase 0 + 1 + 2, VTBB).

## 8. Liên kết

- Bộ ba tài liệu gửi phòng Sản xuất (bản 2.0): [`chuc-nang/cau-hoi/`](../../chuc-nang/cau-hoi/README.md)
- Câu hỏi cho phòng Sản xuất (bản cũ, giữ làm lối vào): [`chuc-nang/90`](../../chuc-nang/90-phu-luc-cau-hoi-phong-san-xuat.md)
- Danh sách tính năng: [`chuc-nang/01`](../../chuc-nang/01-yeu-cau-chuc-nang.md), [`11`](../../chuc-nang/11-san-pham.md), [`12`](../../chuc-nang/12-kho.md)
- Nguồn dữ liệu thật: [`nghien-cuu/21`](../../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md)
- Bản đồ tệp Sheets của phòng (sheet nào nhận dữ liệu từ đâu, đi tới đâu): [`nghien-cuu/ban-do-tep`](../../nghien-cuu/ban-do-tep/README.md)
- Đợt tối ưu bảng Giá nguyên vật liệu sản xuất: [`thu-mua/plans/261125`](../../../thu-mua/plans/261125-toi-uu-bang-gia-nvl-duoc-cr-784/plan.md)
