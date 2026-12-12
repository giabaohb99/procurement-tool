# Tham khảo ERPNext và Odoo: chức năng phụ và thao tác người dùng cho Kho sản xuất

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 12/12/2026 | Agent nghiên cứu | Nghiên cứu, chưa phải yêu cầu. Không sửa mã, không ghi dữ liệu | bao-CR-810 (Kho sản xuất đợt 1) |

**Mục đích.** Rà các **chức năng phụ** và **thao tác người dùng** mà hai hệ làm sẵn (ERPNext bản 15 trở lên, Odoo 18) đang có.
So với thiết kế Kho sản xuất đợt 1 của mình. Tìm chỗ còn thiếu, xếp mức cần cho công ty vừa (20 đến 100 người dùng).

**Căn cứ phía mình.** Bốn tệp thiết kế: [01 cơ sở dữ liệu](../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md),
[02 báo cáo](../tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md), [05 màn hình](../tai-lieu-ky-thuat/05-man-hinh.md),
[06 thiết kế phần mềm](../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md). Thêm soát nhanh mã nguồn ngày 12/12/2026 (phần dùng chung của ERP).
Phần lõi sổ kho của ERPNext đã có bài riêng ở [00 nghiên cứu kho lõi](00-nghien-cuu-kho-erpnext.md); bài này không chép lại.

## Mục lục

1. [Đọc nhanh](#1-đọc-nhanh)
2. [Cách đọc bảng](#2-cách-đọc-bảng)
3. [Nhóm A. Chứng từ và nghiệp vụ kho](#3-nhóm-a-chứng-từ-và-nghiệp-vụ-kho)
4. [Nhóm B. Luật kiểm và cài đặt](#4-nhóm-b-luật-kiểm-và-cài-đặt)
5. [Nhóm C. Khung chung của mọi chứng từ](#5-nhóm-c-khung-chung-của-mọi-chứng-từ)
6. [Nhóm D. Báo cáo](#6-nhóm-d-báo-cáo)
7. [Nhóm E. Thao tác nhanh của thủ kho (cách Odoo làm)](#7-nhóm-e-thao-tác-nhanh-của-thủ-kho-cách-odoo-làm)
8. [Khoảng trống đáng kể và thứ tự đề xuất](#8-khoảng-trống-đáng-kể-và-thứ-tự-đề-xuất)
9. [Những thứ cố ý không làm](#9-những-thứ-cố-ý-không-làm)
10. [Nguồn](#10-nguồn)

## 1. Đọc nhanh

- Rà **100 chức năng** của hai hệ, chia năm nhóm.
- Lõi sổ kho của mình **đã bám sát** ERPNext ở các điểm khó: sổ chỉ ghi thêm, hủy bằng phiếu hủy, cấm tồn âm ở mọi ngày, chốt sổ tháng.
- Mình còn **mạnh hơn** ở một chỗ: dòng tồn đã tách sẵn theo thương hiệu, tình trạng hàng, chủ hàng. ERPNext phải bật thêm *Inventory Dimension* mới có.
- Chỗ hở lớn nằm ở **khung chung của chứng từ**, không nằm ở sổ kho.
- Cụ thể: phiếu kho chưa có đính kèm, bình luận, lịch sử sửa, thông báo, sao chép.
- Hạ tầng cho các việc này **đã có sẵn** ở phần dùng chung của ERP (đính kèm, bình luận, nhật ký thay đổi, chuông thông báo, máy duyệt). Chỉ còn việc khai cho phiếu kho.
- Chỗ hở thứ hai là **thao tác nhập liệu nhanh**: dán nhiều dòng từ Excel, lấy mọi mã của một kho vào phiếu, kiểm kê gõ số đếm.
- Mấy thứ lớn của hai hệ **không cần** cho kho bao bì cỡ mình: phiếu lấy hàng theo vị trí kệ, luật cất hàng, số sê-ri, tính lại giá quá khứ, đóng gói theo kiện.

Đếm theo mức cần:

| Mức | Số chức năng | Ý nghĩa |
|---|---:|---|
| Cần ngay | 26 | Thiếu thì việc hằng ngày bị vướng. **21 đã có**; còn thiếu 5: A7 (kiểm kê bản nhẹ), C1 (đính kèm), C2 (lịch sử sửa), C4 (sao chép), C12 (trang in, đã định L8) |
| Nên có | 23 | Đáng làm trong đợt 1 hoặc đầu đợt 2; phần lớn rẻ vì khung sẵn có |
| Để sau | 31 | Có ích nhưng chờ đợt 2 đến 4, hoặc chờ có nhu cầu thật |
| Không cần | 20 | Không hợp quy mô, hoặc mình đã chọn cách khác có lý do |

## 2. Cách đọc bảng

| Cột | Nghĩa |
|---|---|
| Hệ | **E** là ERPNext (kể cả khung Frappe bên dưới), **O** là Odoo 18 |
| Nguồn | Mã nguồn ở mục 10 |
| Kho mình | **Đã có**: mã đã chạy ở máy lập trình (bước L1 đến L3, L7). **Đã định**: có trong thiết kế, ghi rõ bước hoặc đợt. **Chưa có**: thiết kế chưa nói tới. Thêm *một phần* khi chỉ có một nửa |
| Mức | Cần ngay, nên có, để sau, không cần |

Từ ngữ: *phiếu* là phiếu kho của mình. *Điều phối* lập phiếu, *Quản lý sản xuất* xác nhận (vai trò mẫu ở tệp 06 mục 4).

## 3. Nhóm A. Chứng từ và nghiệp vụ kho

| # | Chức năng | Hệ | Nguồn | Làm gì | Ví dụ ở kho bao bì | Kho mình | Mức | Lý do ngắn |
|---|---|---|---|---|---|---|---|---|
| A1 | Phiếu kho chung nhiều mục đích (*Stock Entry*: nhận, xuất, chuyển, đóng gói lại) | E | E2, E3 | Một chứng từ cho mọi biến động không qua mua bán | Xuất 200 nhãn hỏng, chuyển 5.000 chai từ kho Cần Thơ sang nơi gia công | **Đã có** (L3: nhập, xuất, chuyển, điều chỉnh, phiếu hủy) | Cần ngay | Đã xong |
| A2 | Chuyển hai bước qua kho *hàng đi đường* | E, O | E2, O17 | Gửi hôm nay, nhận vài hôm sau; phần chưa tới nằm ở kho trung chuyển | Gửi 3.000 thùng carton ra Bắc, tới nơi đếm còn 2.950 | **Đã định** L4 (luật 23, nút *Nhận hàng*) | Nên có | Đã có thiết kế, làm đúng bước |
| A3 | Yêu cầu vật tư nội bộ (*Material Request*: xin mua, xin xuất, xin chuyển) | E | E4 | Bộ phận xin hàng; kho hoặc thu mua xử lý tiếp; chưa đổi tồn | Tổ đóng gói xin 2.000 nắp cho đơn tuần sau | **Chưa có** chứng từ xin xuất. Xin mua đã có (yêu cầu mua hàng của Thu mua) | Để sau | Đợt 2 xuất theo đơn gia công sinh ngầm, ít người xin lẻ |
| A4 | Tạo yêu cầu mua hàng nháp từ đề xuất đặt | E, O | E12, O9 | Từ danh sách dưới mức, bấm một nút ra phiếu xin mua | KB06 báo thiếu 10.000 nhãn, bấm *Tạo yêu cầu mua hàng* | **Đã định** để sau (tệp 01 mục 14). Màn tồn cũ của Thu mua có nút tương tự | Nên có | Thu mua đã có màn yêu cầu mua hàng; nối vào rẻ và đỡ gõ lại |
| A5 | Tự sinh yêu cầu mua hàng khi chạm mức (chạy theo lịch) | E, O | E12, O10 | Máy tự lập phiếu xin mua, gửi thư cho người mua | Đêm nào cũng tự lập phiếu xin mua cho mã dưới mức | **Chưa có** | Để sau | Nên để người quyết; tự sinh dễ ra phiếu rác khi mức tối thiểu chưa chuẩn |
| A6 | Phiếu lấy hàng (*Pick List*) theo vị trí kệ, theo lô | E, O | E5, O19 | Gợi ý lấy ở kệ nào, lô nào, cho nhiều đơn | | **Chưa có** | Không cần | Kho bao bì không quản vị trí kệ (tệp 01 mục 14) |
| A7 | Kiểm kê theo đợt: lấy tồn sổ, gõ số đếm, máy tự tính chênh (*Stock Reconciliation*, *Physical Inventory*) | E, O | E6, O5 | Phiếu kiểm kê ghi **số đếm thật**, không ghi số chênh | Cuối tháng đếm kho nắp: sổ 12.400, đếm 12.360, máy ghi thiếu 40 | **Một phần**: đợt 1 dùng phiếu điều chỉnh gõ **số chênh**. Phiếu kiểm kê thật ở đợt 3 (bảng `tab_stock_recon`) | Cần ngay (bản nhẹ) | Người đếm biết số đếm, không biết số chênh; tự trừ tay dễ sai. Xem mục 8 |
| A8 | Nhập tồn ban đầu | E | E17 | Số dư đầu kỳ từng kho tại một ngày | Ngày chốt 31/12, nạp tồn từ sheet TỒN KHO | **Đã có** (script và phiếu *Nhập tồn ban đầu*, luật 25) | Cần ngay | Đã xong |
| A9 | Chứng từ chi phí mua thêm vào giá vốn (*Landed Cost Voucher*) | E, O | E7, O21 | Chia cước, bốc xếp của một hóa đơn vào nhiều phiếu nhập | Một chuyến xe chở hàng của ba đơn mua, cước 3 triệu chia ba | **Một phần**: ô *chi phí kèm lần nhập* trên từng phiếu; phiếu *Điều chỉnh giá trị* | Để sau | Chia một hóa đơn cho nhiều phiếu thuộc phần tiền (tệp 01 mục 14) |
| A10 | Phiếu kiểm chất lượng có chỉ tiêu (*Quality Inspection*) | E | E8 | Ghi từng chỉ tiêu đạt, không đạt; chặn hoặc cảnh báo khi không đạt | Kiểm màu in nhãn, độ kín nắp | **Một phần**: tình trạng *chờ kiểm*, phiếu chuyển *Kiểm đạt*, *Phát hiện lỗi*; kết quả Lab ở lô | Để sau | Bao bì kiểm ngoại quan; ghi kết quả bằng ảnh đính kèm là đủ |
| A11 | Nhận hai hoặc ba bước (nhận, kiểm, cất) | O | O17 | Hàng vào khu nhận, qua khu kiểm rồi mới vào kho | | **Đã có** theo cách nhẹ: tình trạng *chờ kiểm* rồi phiếu chuyển | Không cần | Cách tình trạng hàng gọn hơn, không cần thêm kho ảo |
| A12 | Nhận thiếu thì tự để phần còn lại chờ lần sau (*backorder*) | O | O25 | Xác nhận một phần, máy giữ phần còn thiếu | Đơn 10.000 chai, về 6.000 | **Đã có** tương đương: M3 hiện *còn lại* theo lần giao; KB12 báo lần giao chưa nhập kho | Cần ngay | Đã xong qua lần giao của đơn mua hàng |
| A13 | Trả hàng nhà cung cấp từ phiếu nhập | E, O | E2 | Lập phiếu trả trỏ về lần nhận | Trả 500 nắp lệch màu | **Đã định** L5 (luật 24) | Nên có | Có thiết kế |
| A14 | Xuất hủy, phế liệu (*Scrap*) | O | O7 | Một nút bỏ hàng hỏng ra khỏi tồn, ghi lý do | Hủy 300 nhãn in sai | **Đã có** (loại *Xuất hủy*, *Xuất hao hụt*; luật 21, 26) | Cần ngay | Đã xong |
| A15 | Lô, hạn dùng | E, O | E10, O15 | Theo dõi số lô, ngày sản xuất, hạn dùng | Lô chai nhựa theo ngày ép | **Đã định** L6 | Nên có | Bao bì ít cần, nguyên liệu và ruột cần (đợt 4) |
| A16 | Số sê-ri từng cái | E, O | E11 | Mỗi đơn vị một số | | **Chưa có** | Không cần | Bao bì không quản từng cái |
| A17 | Xuất theo lô gần hết hạn trước (FEFO), tự gợi ý lô | E, O | E1, O16 | Khi xuất, máy chọn lô hết hạn sớm nhất | Xuất ruột thuốc theo lô sắp hết hạn | **Chưa có** (có cảnh báo lô hết hạn, luật 14) | Để sau | Cần ở kho nguyên liệu, ruột (đợt 4) |
| A18 | Giữ hàng cho đơn (*Stock Reservation*) | E, O | E15 | Dành số lượng cho một đơn, chưa trừ tồn | Giữ 5.000 nhãn cho đơn gia công tháng 1 | **Đã định** đợt 2 (K2, `tab_stock_reservation`) | Để sau | Theo lịch K2 |
| A19 | Chiều tách tồn tự khai (*Inventory Dimension*, chủ hàng) | E, O | E16, O20 | Tách tồn theo thêm thông tin ngoài kho, mã | Tồn của thương hiệu A và B trong cùng kho | **Đã có** (thương hiệu, tình trạng, loại chủ hàng, chủ hàng trong dòng tồn) | Cần ngay | Đã xong, còn rõ hơn ERPNext |
| A20 | Giữ mẫu lưu (*Retain Sample*) | E | E28 | Tự chuyển mẫu lưu sang kho mẫu khi nhập lô | | **Chưa có**; có loại *Xuất mẫu thử* | Không cần | Bao bì không lưu mẫu theo lô |
| A21 | Mã thay thế khi thiếu (*Item Alternative*) | E | E29 | Khai mã nào dùng thay mã nào | Hết nắp đỏ, dùng nắp đỏ đậm | **Chưa có** | Để sau | Gắn với xuất theo định mức (K2) |
| A22 | Đóng gói lại, tách bộ (*Repack*, *Disassembly*) | E | E3, E32 | Một mã vào, mã khác ra | Tách 1 thùng 100 chai thành 100 chai lẻ | **Chưa có**; đổi đơn vị qua hệ số trên dòng | Không cần | Hệ số đơn vị giao dịch đã đủ cho bao bì |
| A23 | Phiếu đóng gói, chuyến giao hàng (*Packing Slip*, *Delivery Trip*) | E | E30, E31 | Kê hàng theo kiện, theo chuyến xe | | **Đã định** đợt 2 (danh sách nhận hàng theo chuyến xe) | Để sau | Thuộc giao thành phẩm |
| A24 | Kiện hàng, pallet làm đơn vị quản (*Packages*) | O | O18 | Quản tồn theo từng kiện có mã | | **Chưa có**; số thùng, quy cách thùng chỉ để in | Không cần | Không quản theo kiện |
| A25 | Chuyển theo lô, theo đợt sóng (*Batch*, *Wave transfers*) | O | O19 | Gom nhiều phiếu cho một người đi lấy | | **Chưa có** | Không cần | Ít phiếu mỗi ngày |
| A26 | Luật cất hàng, loại khu chứa (*Putaway Rule*, *Storage Category*) | E, O | E9, O22 | Máy gợi ý cất vào kệ nào | | **Chưa có** | Không cần | Không quản vị trí kệ |
| A27 | Bán nội bộ giữa hai công ty, hai phiếu khớp nhau | E | E1 | Xuất bên bán, nhập bên mua, số khớp | Công ty A bán 2.000 chai cho công ty B | **Đã định** L5 (luật 22, nút *Lập phiếu nhập bên mua*) | Nên có | Có thiết kế |
| A28 | Hàng gửi ở nơi gia công (kho bên thứ ba) | E, O | E3, O20 | Kho đặt tại nhà gia công, theo dõi tồn ở đó | Nhãn gửi xưởng Thu Loan | **Đã có** (loại kho nơi gia công, KB08) | Cần ngay | Đã xong |

## 4. Nhóm B. Luật kiểm và cài đặt

| # | Chức năng | Hệ | Nguồn | Làm gì | Ví dụ ở kho bao bì | Kho mình | Mức | Lý do ngắn |
|---|---|---|---|---|---|---|---|---|
| B1 | Chặn tồn âm (bật tắt được) | E, O | E1 | Không cho xuất quá số đang có | Xuất 1.200 nắp khi còn 1.000 | **Đã có**, chặn ở mọi ngày (luật 7) | Cần ngay | Đã xong |
| B2 | **Chỉ vai trò được phép mới ghi lùi ngày** | E | E1 | Ghi phiếu có ngày trước phiếu cuối cùng của mã đó thì cần quyền riêng | Hôm nay 20/12, có người ghi phiếu xuất ngày 02/12 | **Một phần**: ai cũng ghi lùi được trong tháng còn mở, có cảnh báo (luật 19) | Nên có | Giới hạn bằng quyền hoặc số ngày là rẻ; giảm lệch giá trị theo kỳ |
| B3 | Tự khóa phiếu cũ hơn N ngày; ngày khóa sổ | E | E1 | Không tạo, không sửa phiếu trước ngày khóa | Khóa mọi phiếu cũ hơn 35 ngày | **Một phần**: chốt sổ tháng bấm tay theo kho (L6) | Để sau | Chốt tay hằng tháng đã đủ; tự khóa thêm khi phòng hay quên chốt |
| B4 | Vai trò được sửa trong kỳ đã khóa | E | E1 | Ngoại lệ cho người có quyền | | **Đã định**: mở lại tháng, bắt lý do, người khác người lập (luật 21) | Nên có | Có thiết kế |
| B5 | Dung sai nhận vượt (%) | E | E1 | Cho nhận vượt số đặt trong một tỷ lệ | Đặt 10.000, cho nhận đến 10.500 | **Khác cách**: chặn vượt số đã nhận của lần giao (luật 12) | Không cần | Số nhận đã do Thu mua ghi ở đơn mua hàng |
| B6 | Kiểm chất lượng không đạt: chặn hay cảnh báo | E | E1 | Một ô cấu hình chọn *dừng* hay *cảnh báo* | | **Đã có** theo cùng tinh thần: luật chia *chặn* và *cảnh báo* | Cần ngay | Đã xong |
| B7 | Đơn vị số nguyên không có số lẻ | E | E1 | Chặn 10,5 cái | | **Đã định** (luật 5, chờ cột của phần Sản phẩm) | Nên có | Có thiết kế |
| B8 | Chuyển trong cùng kho chỉ khi đổi chiều tách tồn khác | E | E1 | Kho đi, kho đến được trùng nếu thương hiệu, tình trạng khác | Chuyển thương hiệu trong cùng kho | **Đã có** (luật 10) | Cần ngay | Đã xong, trùng cách ERPNext |
| B9 | Không đổi cách tính giá, đơn vị khi mã đã có giao dịch | E | E1 | Khóa phương pháp tính giá của mã | | **Đã định** (luật 20) | Nên có | Có thiết kế |
| B10 | Số phiếu theo khuôn (*Naming Series*), theo công ty | E | F11 | Khuôn số tự đặt | `PN00031` | **Đã có** (tiền tố + id) | Cần ngay | Đã xong |
| B11 | Tính lại giá các phiếu sau khi có phiếu ghi lùi (*Repost Item Valuation*) | E | E13 | Chạy nền tính lại giá trị mọi dòng sổ sau | | **Cố ý không làm** (tệp 01 mục 13.1 điểm 9) | Không cần | Phức tạp, hay lỗi; chốt tháng đã giới hạn độ lệch |
| B12 | Ảnh chụp số dư cuối kỳ để báo cáo nhanh (*Stock Closing Entry*) | E | E14, E22 | Lưu sẵn tồn cuối kỳ để báo cáo đọc nhanh | | **Chưa có** | Không cần | Dữ liệu nhỏ; báo cáo đo 30 đến 57 ms (tệp 06) |
| B13 | Tồn âm riêng cho từng mã, từng lô | E | E1 | Ngoại lệ cho phép âm | | **Chưa có** | Không cần | Mình chặn hẳn, đúng ý phòng |

## 5. Nhóm C. Khung chung của mọi chứng từ

Đây là nhóm thiếu nhiều nhất. Cột *Hạ tầng sẵn có* cho biết ERP đã có khung dùng chung cho phân hệ khác hay chưa.

| # | Chức năng | Hệ | Nguồn | Làm gì | Ví dụ ở kho bao bì | Kho mình | Hạ tầng sẵn có | Mức | Lý do ngắn |
|---|---|---|---|---|---|---|---|---|---|
| C1 | **Đính kèm tệp** trên phiếu | E, O | F4, O23 | Gắn ảnh, PDF vào chứng từ | Ảnh phiếu nhập có chữ ký thủ kho nơi gia công; biên bản hủy | **Đã có** (12/12/2026, đầu phiếu và từng dòng) | Có (`file_registry`, `attachment_scope`) | **Cần ngay** | Việc 1 của tệp 05 cần đính ảnh; luật 26 cần biên bản hủy. Nên kéo lên trước khi dùng thật |
| C2 | **Lịch sử sửa** từng ô, ai sửa, lúc nào (*Version*, timeline) | E, O | F1, O23 | Dòng thời gian trên chứng từ | Ai đổi số thực từ 5.000 thành 4.800 trước khi xác nhận | **Đã có** (12/12/2026, nhật ký hiện trên màn phiếu) | Có (khối dòng thời gian dùng ở màn Duyệt dấu, Kho skill) | **Cần ngay** | Phiếu nháp qua tay hai người; cần biết ai sửa gì. Rẻ |
| C3 | **Bình luận** trên phiếu, gọi tên người | E, O | F4, O23 | Trao đổi ngay tại chứng từ, chuông báo người được gọi | Quản lý sản xuất hỏi: *sao nhập 4.800 mà đơn ghi 5.000?* | **Đã có** (12/12/2026) | Có (`comment_registry`: một dòng khai) | Nên có | Đỡ gọi điện, lưu lại lý do; rẻ |
| C4 | **Sao chép** phiếu | E | F9 | Tạo phiếu nháp mới cùng nội dung | Lập lại phiếu xuất mẫu như tháng trước | **Đã định** (nút ở M2), màn chưa làm | Không cần khung | **Cần ngay** | Việc 10 của tệp 05 (hủy rồi lập lại) dựa vào nút này |
| C5 | **Hủy rồi sửa đổi** (*Cancel and Amend*): bản mới trỏ về bản đã hủy | E | F10 | Phiếu sửa mang số gốc thêm hậu tố, có liên kết hai chiều | PN00031 sai, hủy, lập PN00040 ghi *thay cho PN00031* | **Một phần**: có phiếu hủy và sao chép; **chưa có liên kết** *thay cho phiếu nào* | Không cần khung | Nên có | Kế toán lần ra phiếu đúng thay phiếu sai; thêm một cột |
| C6 | Giao việc (*Assign To*), luật tự giao | E, O | F2, F3 | Giao chứng từ cho một người, ra việc cần làm | Giao phiếu nháp cho chị A xác nhận | **Chưa có** | Có (phân hệ Công việc, hộp việc chờ duyệt) | Để sau | Phiếu nháp đã là hàng chờ; lọc *nháp* là đủ ở quy mô này |
| C7 | **Thông báo theo sự kiện** (có phiếu chờ xác nhận, phiếu bị hủy, tồn dưới mức) | E, O | F15, O23 | Gửi chuông, thư khi chứng từ đổi trạng thái | Điều phối lưu nháp xong, Quản lý sản xuất nhận chuông | **Chưa có** | Có (chuông, đẩy tin web, hàng đợi thư) | Nên có | Không có thì phiếu nằm nháp nhiều ngày; người lập không biết phiếu bị hủy |
| C8 | Nhắc việc, lịch hẹn trên chứng từ (*Activities*) | O | O23 | Hẹn ngày làm tiếp, quá hạn đổi màu | Nhắc kiểm lô chai chờ kiểm sau 3 ngày | **Một phần**: M4 gắn nhãn hàng chờ kiểm quá số ngày cấu hình | Có một phần | Để sau | Nhãn trên M4 đã đủ cho việc chính |
| C9 | Gắn thẻ (*Tags*) | E | F4 | Thẻ tự do để lọc | | **Chưa có** | Chưa | Không cần | Đã có loại nhập xuất, chứng từ gốc để lọc |
| C10 | Theo dõi chứng từ (*Follow*) | E, O | F5, O23 | Nhận tin mỗi khi chứng từ đổi | | **Chưa có** | Chưa | Không cần | Thông báo theo sự kiện (C7) đã đủ |
| C11 | Chia sẻ một chứng từ cho một người ngoài quyền | E | F6 | Cho người không có quyền xem một phiếu | | **Chưa có** | Chưa | Không cần | Phạm vi theo công ty đã đủ |
| C12 | **In nhiều mẫu**, chọn mẫu, che giá | E, O | F7 | Một chứng từ nhiều mẫu in | Phiếu đề nghị xuất kho, phiếu gửi nơi gia công không giá | **Đã định** L8 (năm mẫu, công tắc *In giá*, chữ *Nháp*) | Có (khuôn trang in của phân hệ khác) | **Cần ngay** | Phòng in phiếu để lấy chữ ký hằng ngày |
| C13 | In hàng loạt nhiều phiếu | E | F7 | Chọn nhiều phiếu, in một lần | In mọi phiếu xuất trong tháng nộp kế toán | **Chưa có** | Chưa | Để sau | KB14 xuất Excel đã thay việc chính |
| C14 | In tem, nhãn mã khi xác nhận | O | O24 | Tự in tem khi nhận hàng | | **Chưa có** | Chưa | Để sau | Chưa dùng mã vạch |
| C15 | Gửi thư từ chứng từ, kèm bản in | E, O | F8, O23 | Gửi thẳng cho nhà cung cấp | Gửi biên bản giao nhận cho nơi gia công | **Chưa có** | Có (mẫu thư, hàng đợi thư) | Để sau | Phòng đang gửi qua Zalo, in giấy ký |
| C16 | Máy duyệt nhiều cấp có điều kiện (*Workflow*) | E | F12 | Bước duyệt theo vai trò, theo giá trị | Phiếu xuất hủy trên 10 triệu cần Giám đốc duyệt thêm | **Một phần**: một bước xác nhận; luật 21 người khác người lập. Nhiều cấp dùng máy duyệt sẵn có (tệp 01 mục 9) | Có (phân hệ duyệt) | Để sau | Một cấp khớp cách phòng làm; nối máy duyệt khi phòng xin |
| C17 | Sửa vài ô sau khi xác nhận (*Allow on Submit*) | E | F10 | Ô được phép sửa sau khi chốt | Sửa số hóa đơn, ghi chú | **Đã có** (các ô được phép sau xác nhận) | | Cần ngay | Đã xong |
| C18 | **Lấy dòng từ chứng từ khác** (*Get Items From*) | E | E2, E4 | Nút kéo dòng từ đơn, từ yêu cầu, từ định mức | | **Một phần**: lấy từ đơn mua hàng (M3), từ phiếu gửi (*Nhận hàng*), từ phiếu bán nội bộ, từ một dòng tồn (M4) | | Nên có | Thiếu: *lấy mọi mã còn tồn của kho* (kiểm kê, chuyển hết kho), *lấy từ đề xuất đặt* |
| C19 | **Nhập dữ liệu từ Excel** (*Data Import*) | E, O | F13 | Nạp hàng loạt chứng từ, danh mục | Nạp 300 dòng mức tối thiểu; nạp phiếu xuất dài | **Một phần**: script tồn ban đầu; M9 định nhập Excel. Phiếu kho chưa nhập được | Có (công cụ nhập chung cho yêu cầu mua hàng, đơn mua hàng) | Nên có | Phòng đang sống trên sheet; dán nhiều dòng vào phiếu là đỡ nhất. Xem mục 8 |
| C20 | Sửa hàng loạt (*Bulk Update*) | E | F14 | Đổi một ô cho nhiều bản ghi | | **Chưa có** | Có (xóa hàng loạt) | Không cần | Sổ chỉ ghi thêm; danh mục ít |
| C21 | Xác nhận hàng loạt từ danh sách | E | F14 | Chọn nhiều phiếu nháp, bấm xác nhận một lần | Cuối ngày xác nhận 15 phiếu xuất nhỏ | **Chưa có** | Chưa | Để sau | Mỗi phiếu cần đọc tồn trước, tồn sau; làm khi số phiếu tăng |
| C22 | Hai người cùng sửa một phiếu: báo *phiếu đã bị sửa sau khi bạn mở* | E | F1 | Chặn lưu đè bản cũ | Điều phối và Quản lý sản xuất cùng mở phiếu nháp | **Một phần**: chặn hai người cùng xác nhận (L11); lưu đè phiếu nháp chưa thấy thiết kế | | Nên có | Mất dữ liệu âm thầm là lỗi khó tìm; cần kiểm ở L11 |
| C23 | Phân quyền theo từng kho (*User Permission*) | E | F17 | Thủ kho chỉ thấy kho của mình | Thủ kho xưởng chỉ thấy kho xưởng | **Để sau** (tệp 01 mục 14) | Có (phạm vi theo công ty) | Để sau | Chưa có vai trò thủ kho thật |
| C24 | Bảng số, biểu đồ tổng quan kho (*Dashboard*) | E, O | F18 | Thẻ số, biểu đồ đầu phân hệ | Giá trị tồn theo kho, số phiếu chờ xác nhận | **Đã định** (chức năng 49, phần màn hình) | Có (màn tổng quan cũ của Thu mua) | Để sau | Báo cáo đã đủ cho đợt 1 |
| C25 | Gửi báo cáo theo lịch qua thư (*Auto Email Report*) | E | F16 | Gửi báo cáo định kỳ | Sáng thứ Hai gửi danh sách mã dưới mức | **Chưa có**; thông báo tồn thấp để đợt 2 | Có (hàng đợi thư) | Để sau | Làm cùng thông báo dưới mức |
| C26 | Khôi phục chứng từ đã xóa | E | F1 | Thùng rác cho chứng từ xóa | | **Chưa có**; chỉ xóa được phiếu nháp | | Không cần | Phiếu đã xác nhận không xóa được |
| C27 | Trợ lý AI đọc sổ kho mới | (riêng của mình) | | Hỏi tồn bằng lời | *Kho Cần Thơ còn bao nhiêu nắp đỏ thương hiệu DEGO?* | **Đã định** sau K1 (tệp 01 mục 10) | Có (cổng MCP, Trợ lý web) | Nên có | Quản lý hay hỏi tồn qua điện thoại |
| C28 | Bài hướng dẫn sử dụng trong hệ thống | E, O | | Trang trợ giúp theo màn | | **Chưa có** bài cho Kho sản xuất | Có (Trung tâm trợ giúp) | Nên có | Phòng chuyển từ sheet sang; cần bài theo 17 việc của tệp 05 mục 11 |

## 6. Nhóm D. Báo cáo

| # | Báo cáo | Hệ | Nguồn | Làm gì | Kho mình | Mức | Lý do ngắn |
|---|---|---|---|---|---|---|---|
| D1 | Sổ kho chi tiết (*Stock Ledger*, *Moves History*) | E, O | E19, O11 | Từng dòng biến động, tồn sau mỗi dòng | **Đã có** (KB02, M5) | Cần ngay | Đã xong |
| D2 | Xuất nhập tồn theo kỳ (*Stock Balance*) | E | E33 | Đầu kỳ, nhập, xuất, cuối kỳ | **Đã có** (KB03) | Cần ngay | Đã xong |
| D3 | Tồn hiện tại nhiều chiều (*Stock Level*, *Stock report*) | E, O | E20, O12 | Tồn thực, đang đặt, đang giữ | **Đã có** (KB01, M4); cột đang giữ ở K2 | Cần ngay | Đã xong |
| D4 | **Tồn dự kiến** = tồn + đang đặt + đang yêu cầu − đang giữ (*Projected Qty*, *Forecast*) | E, O | E18, O13 | Biết bao giờ thiếu | **Một phần**: KB06 trừ *đang đặt*; chưa thành cột ở M4; *đang giữ* chờ K2 | Nên có | Thu mua và Kinh doanh hỏi *tháng sau đủ nhãn không* |
| D5 | Tuổi tồn (*Stock Ageing*) | E, O | E33, O14 | Hàng nằm kho bao lâu | **Đã có** (KB07, kèm chi phí lưu kho ước tính) | Cần ngay | Đã xong |
| D6 | Tồn theo lô (*Batch-wise Balance History*) | E | E33 | Tồn từng lô, hạn dùng | **Đã định** (KB05, L6) | Nên có | Có thiết kế |
| D7 | Tồn theo kho có giá trị và tuổi (*Warehouse wise Item Balance Age and Value*) | E | E33 | Một mã, mọi kho | **Đã có** (KB01 lọc mã; KB13 sổ kho tổng) | Cần ngay | Đã xong |
| D8 | Tra nhanh một mã ở mọi kho (*Quick Stock Balance*) | E | E21 | Gõ mã, ra tồn | **Đã có** qua M4 lọc mã | Cần ngay | Đã xong |
| D9 | Mức đặt hàng lại gợi ý theo lượng dùng (*Itemwise Recommended Reorder Level*) | E | E33 | Tính mức tối thiểu từ lượng xuất bình quân | **Chưa có** | Để sau | Phòng đang có mức MIN, MOQ trên sheet; gợi ý khi đã có vài tháng sổ |
| D10 | Thiếu hàng theo đơn (*Item Shortage*) | E | E33 | Mã nào thiếu cho đơn nào | **Đã định** (KB09, K2) | Để sau | Theo lịch K2 |
| D11 | Dòng sổ của phiếu đã hủy | E | E23 | Soát phiếu hủy | **Đã có** (M5 chữ nghiêng, nhãn *hủy*; M1 liên kết phiếu hủy) | Cần ngay | Đã xong |
| D12 | So giá trị kho với sổ kế toán | E | E24 | Lệch giữa kho và tài khoản 152, 153 | **Để sau** (tệp 01 mục 14) | Để sau | Kế toán dùng MISA; giá trị ERP là số quản trị |
| D13 | Kiểm sổ kho với bảng tồn (*Stock Ledger Variance*) | E | E26 | Tìm chỗ tồn lệch tổng sổ | **Đã định** (script `check_stock_balance.py`, L9) | Nên có | Lưới an toàn khi có lỗi mã |
| D14 | Truy xuất lô xuôi, ngược | E, O | E25 | Lô này đi vào đơn nào | **Để sau** đợt 4 | Để sau | Cần cho nguyên liệu, ruột |
| D15 | Tồn tại một ngày bất kỳ (*Inventory at Date*) | O | O14 | Chọn ngày, ra tồn và giá trị ngày đó | **Đã có** qua cột cuối kỳ của KB03; hàm `get_stock_as_of` | Cần ngay | Đã xong |
| D16 | Báo cáo nhận hàng: hàng vừa về chia cho đơn nào đang chờ (*Reception report*) | O | O8 | Gợi ý giao ngay cho đơn đang thiếu | **Chưa có** | Để sau | Gắn với giữ hàng (K2) |
| D17 | Bảng xoay, biểu đồ tự kéo thả | E, O | O11 | Người dùng tự gom nhóm | **Chưa có**; có xuất Excel | Không cần | Excel đã làm được |

## 7. Nhóm E. Thao tác nhanh của thủ kho (cách Odoo làm)

Odoo dồn sức vào thao tác tại chỗ: thủ kho cầm điện thoại hoặc máy quét, làm xong ngay tại kho.
Cách này hợp kho lớn, nhiều người đi lấy hàng. Kho bao bì của mình ít phiếu, Điều phối ngồi máy tính lập phiếu.
Vì vậy phần lớn để sau. Vài ý tưởng thao tác thì đáng lấy dù không dùng máy quét.

| # | Thao tác | Hệ | Nguồn | Làm gì | Kho mình | Mức | Lý do ngắn |
|---|---|---|---|---|---|---|---|
| E1 | Quét mã để nhận hàng, xuất hàng | O (E có ô quét) | O2, E27, E1 | Quét mã hàng, số tự cộng; xác nhận ngay tại kho | **Chưa có**; tệp 01 mục 14 ghi chưa có nhu cầu | Để sau | Bao bì chưa dán mã vạch nội bộ |
| E2 | Quét để lập phiếu chuyển từ đầu | O | O4 | Quét kho đi, quét hàng, quét kho đến | **Chưa có** | Để sau | Như trên |
| E3 | Đếm kiểm kê bằng điện thoại | O | O3 | Thủ kho thấy danh sách cần đếm, gõ hoặc quét số đếm | **Chưa có** | Để sau | Bản nhẹ trên máy tính (A7) làm trước |
| E4 | Giao việc đếm cho từng người, đặt ngày đếm (*Request a count*) | O | O5 | Quản lý chọn mã, chọn người, chọn ngày | **Đã định** đợt 3 | Để sau | Theo lịch K3 |
| E5 | Kiểm kê luân phiên theo tần suất của từng kho (*Cycle count*) và ngày kiểm kê năm | O | O6 | Kho nào cứ N ngày đếm một lần; mặc định đếm toàn bộ ngày 31/12 | **Đã định** đợt 3 (kiểm kê luân phiên) | Để sau | Theo lịch K3 |
| E6 | Đếm mù: người đếm không thấy số sổ | E, O | O5 | Giấu số sổ để đếm trung thực | **Đã định** đợt 3 (đếm mù) | Nên có (cùng A7) | Bản nhẹ A7 nên có ô *ẩn số sổ khi in phiếu đếm* |
| E7 | Bấm *Áp dụng* số đếm, có lịch sử điều chỉnh, lý do | O | O5 | Số đếm thành điều chỉnh, lưu lại lịch sử | **Đã có** theo cách của mình: phiếu điều chỉnh có lý do, người xác nhận khác người lập | Cần ngay | Đã xong |
| E8 | Hai người đếm cùng mã ra hai số: báo xung đột | O | O5 | Báo lệch giữa hai lần đếm | **Chưa có** | Để sau | Ít người đếm |
| E9 | Nút nhanh trên dòng tồn: *chuyển*, *đếm*, *đặt thêm* | O | O5, O9 | Thao tác ngay từ dòng tồn, không phải mở màn khác | **Một phần**: M4 có *Lập phiếu chuyển* trên dòng | Nên có | Thêm *Lập phiếu xuất*, *Tạo yêu cầu mua hàng* trên dòng là rẻ |
| E10 | Báo cáo bổ sung hàng: sửa số đặt, tạm hoãn một mã, đặt một lần (*Replenishment*, *Snooze*, *Order once*) | O | O9, O10 | Xem gợi ý đặt, sửa số, hoãn | **Một phần**: KB06 đề xuất đặt, chỉ đọc | Nên có (cùng A4) | Thêm ô sửa số đặt và nút tạo yêu cầu mua hàng |
| E11 | Lần ngược bằng nút thông minh (phiếu ra đơn, đơn ra phiếu, mã ra lịch sử) | O | O11 | Một bấm là sang chứng từ liên quan | **Đã có** (việc 14 tệp 05: tồn, sổ, phiếu, đơn mua hàng) | Cần ngay | Đã xong |
| E12 | Ứng dụng di động cho kho | O | O1 | Làm phiếu trên điện thoại | **Một phần**: xem danh sách phiếu, tồn dạng thẻ; lập phiếu làm trên máy tính | Để sau | Đủ cho cách phòng làm hiện nay |
| E13 | Quét theo chuẩn GS1 (lô, hạn dùng trong mã) | O | O1 | Mã vạch chứa lô, hạn dùng | **Chưa có** | Không cần | Chưa dùng mã vạch |
| E14 | Thẻ RFID | O | O1 | Đọc nhiều mã một lúc | **Chưa có** | Không cần | Không hợp quy mô |

## 8. Khoảng trống đáng kể và thứ tự đề xuất

Xếp theo lợi ích trên công sức. Cột *Gắn vào bước* theo bảng L1 đến L11 ở tệp 06 mục 6.

| # | Khoảng trống | Vì sao đáng làm | Công sức | Gắn vào bước |
|---|---|---|---|---|
| 1 | **Đính kèm tệp** trên phiếu (C1) | Việc 1 hằng ngày cần ảnh phiếu có chữ ký; luật 26 cần biên bản hủy | Nhỏ: khai ba nơi, khung có sẵn | Kéo từ L9 lên làm cùng L10 (màn M2) |
| 2 | **Sao chép phiếu** và liên kết *thay cho phiếu đã hủy* (C4, C5) | Sửa phiếu sai = hủy rồi lập lại; thiếu nút thì gõ lại từ đầu | Nhỏ: một nút, một cột `replaces_doc_id` | L4 (cùng phiếu hủy) |
| 3 | **Lịch sử sửa** trên màn phiếu (C2) | Máy chủ đã ghi; chỉ còn hiện | Nhỏ: gắn khối dòng thời gian sẵn có | L10 |
| 4 | **Trang in** năm mẫu (C12) | Phòng in phiếu ký hằng ngày; đã định | Vừa | L8, giữ nguyên |
| 5 | **Kiểm kê bản nhẹ** (A7, E6): trên phiếu điều chỉnh có nút *lấy tồn sổ của kho*, người dùng gõ **số đếm**, máy tính chênh; in phiếu đếm ẩn số sổ | Gõ số chênh bằng tay dễ sai; cuối tháng phòng đã đếm | Vừa: thêm cột *số đếm* trên dòng, máy tính số chênh khi lưu; không cần bảng mới | L4 (phiếu điều chỉnh); bản đủ vẫn ở đợt 3 |
| 6 | **Thông báo** có phiếu chờ xác nhận, phiếu bị hủy (C7) | Không có thì phiếu nằm nháp nhiều ngày | Nhỏ: chuông sẵn có | L10 |
| 7 | **Bình luận** trên phiếu (C3) | Hỏi đáp trước khi xác nhận, lưu lại lý do | Nhỏ: một dòng khai và khung bình luận sẵn có | L10 |
| 8 | **Dán nhiều dòng từ Excel** vào bảng dòng phiếu (C19) | Phòng quen sheet; phiếu xuất dài gõ tay lâu | Vừa | L10 |
| 9 | **Lấy dòng nhanh**: mọi mã còn tồn của một kho; từ đề xuất đặt (C18) | Chuyển hết kho, kiểm kê, đặt hàng đều cần | Nhỏ | L4, L10 |
| 10 | **Nút tạo yêu cầu mua hàng nháp** từ KB06, ô sửa số đặt (A4, E10) | Nối Kho với Thu mua đang chạy; đỡ gõ lại | Vừa | Đầu đợt 2, hoặc L7 nếu Thu mua đồng ý |
| 11 | **Giới hạn ghi lùi** theo quyền hoặc theo số ngày (B2) | Giảm lệch giá trị theo kỳ; ERPNext làm đúng việc này | Nhỏ: một quyền hoặc một ô cấu hình | L6 (cùng chốt sổ tháng) |
| 12 | **Hai người cùng sửa phiếu nháp** (C22) | Lưu đè âm thầm làm mất số | Nhỏ: so mốc sửa cuối khi lưu | L11 |
| 13 | **Cột tồn dự kiến** ở M4 (D4) | Trả lời *tháng sau có đủ không* | Nhỏ sau K2 | Đợt 2 |
| 14 | **Bài hướng dẫn sử dụng** theo 17 việc của tệp 05 mục 11 (C28) | Phòng chuyển từ sheet sang | Vừa | Trước khi mở kho thật |
| 15 | **Trợ lý AI đọc sổ mới** (C27) | Quản lý hỏi tồn qua điện thoại | Vừa | Sau L10 |

Ba việc cần chủ dự án quyết:

| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Kéo **đính kèm** từ L9 lên cùng màn M2 (L10)? | Đồng ý; không có thì việc 1 và luật 26 không làm đủ |
| 2 | Làm **kiểm kê bản nhẹ** (gõ số đếm trên phiếu điều chỉnh) ngay đợt 1, trước đợt 3? | Đồng ý; không thêm bảng, đợt 3 vẫn làm đối chiếu đầy đủ |
| 3 | **Ghi lùi** giới hạn bằng quyền riêng, hay bằng số ngày (ví dụ quá 7 ngày phải có quyền)? | Số ngày cấu hình được, mặc định 7, người có quyền *duyệt* của sổ kho được vượt |

## 9. Những thứ cố ý không làm

| Thứ | Vì sao |
|---|---|
| Tính lại giá quá khứ (*Repost Item Valuation*) | Chạy nền lâu, hay lỗi; mình cảnh báo ghi lùi và chốt sổ tháng (tệp 01 mục 13.1 điểm 9) |
| Phiếu lấy hàng, luật cất hàng, vị trí kệ, kiện hàng, chuyển theo sóng | Kho bao bì không quản vị trí kệ, ít phiếu mỗi ngày |
| Số sê-ri, RFID, GS1 | Bao bì không quản từng cái, chưa dán mã vạch |
| Ảnh chụp số dư cuối kỳ để báo cáo nhanh | Dữ liệu nhỏ; báo cáo dưới 60 ms |
| Gắn thẻ, theo dõi chứng từ, chia sẻ cho người ngoài quyền | Loại nhập xuất, chứng từ gốc và thông báo theo sự kiện đã đủ |
| Sửa hàng loạt | Sổ chỉ ghi thêm |
| Dung sai nhận vượt | Số nhận đã do Thu mua ghi trên lần giao |
| Tồn âm cho riêng một mã | Phòng chọn chặn hẳn |

## 10. Nguồn

Đọc ngày 12/12/2026. ERPNext dẫn bản tài liệu hiện hành ở docs.frappe.io (docs.erpnext.com đã chuyển về đây). Odoo dẫn bản 18.0.

**ERPNext, phân hệ Kho**

- E1 Stock Settings (tồn âm, ghi lùi, ngày khóa, dung sai, kiểm chất lượng chặn hay cảnh báo, ô quét mã, chuyển trong cùng kho): https://docs.frappe.io/erpnext/stock-settings
- E2 Stock Entry: https://docs.frappe.io/erpnext/stock-entry
- E3 Stock Entry Purpose: https://docs.frappe.io/erpnext/stock-entry-purpose
- E4 Material Request: https://docs.frappe.io/erpnext/material-request
- E5 Pick List: https://docs.frappe.io/erpnext/pick-list
- E6 Stock Reconciliation: https://docs.frappe.io/erpnext/stock-reconciliation
- E7 Landed Cost Voucher: https://docs.frappe.io/erpnext/landed-cost-voucher
- E8 Quality Inspection: https://docs.frappe.io/erpnext/quality-inspection
- E9 Putaway Rule: https://docs.frappe.io/erpnext/putaway-rule
- E10 Batch: https://docs.frappe.io/erpnext/batch
- E11 Serial Number: https://docs.frappe.io/erpnext/serial-no
- E12 Auto Creation of Material Request: https://docs.frappe.io/erpnext/auto-creation-of-material-request
- E13 Repost Item Valuation: https://docs.frappe.io/erpnext/repost-item-valuation
- E14 Stock Closing Entry: https://docs.frappe.io/erpnext/stock-closing-entry
- E15 Stock Reservation: https://docs.frappe.io/erpnext/stock-reservation
- E16 Inventory Dimension: https://docs.frappe.io/erpnext/inventory_dimension
- E17 Opening Stock: https://docs.frappe.io/erpnext/opening-stock
- E18 Projected Quantity: https://docs.frappe.io/erpnext/projected-quantity
- E19 Stock Ledger Report: https://docs.frappe.io/erpnext/stock-ledger
- E20 Stock Level Report: https://docs.frappe.io/erpnext/stock-level-report
- E21 Quick Stock Balance: https://docs.frappe.io/erpnext/quick-stock-balance
- E22 Closing Stock Balance: https://docs.frappe.io/erpnext/closing-stock-balance
- E23 Stock Ledger Entries of Cancelled Vouchers: https://docs.frappe.io/erpnext/stock-ledger-entries-of-cancelled-vouchers
- E24 Stock Value and Account Value Comparison: https://docs.frappe.io/erpnext/stock-value-account-value-comparison
- E25 Serial No and Batch Traceability: https://docs.frappe.io/erpnext/serial-and-batch-traceability-report
- E26 Stock Ledger Variance: https://docs.frappe.io/erpnext/stock-reposting
- E27 Track Items Using Barcode: https://docs.frappe.io/erpnext/track-items-using-barcode
- E28 Retaining Sample Stock: https://docs.frappe.io/erpnext/retain-sample-stock
- E29 Item Alternative: https://docs.frappe.io/erpnext/item-alternative
- E30 Packing Slip: https://docs.frappe.io/erpnext/packing-slip
- E31 Delivery Trip: https://docs.frappe.io/erpnext/delivery-trip
- E32 Disassembly Order: https://docs.frappe.io/erpnext/disassembly-order
- E33 Danh sách báo cáo kho chuẩn (Stock Balance, Stock Ageing, Stock Projected Qty, Batch-Wise Balance History, Warehouse wise Item Balance Age and Value, Itemwise Recommended Reorder Level, Item Shortage Report), mã nguồn chính thức: https://github.com/frappe/erpnext/tree/version-15/erpnext/stock/report

**Frappe, khung chung của chứng từ**

- F1 Document Versioning: https://docs.frappe.io/erpnext/document-versioning
- F2 Assignments and Todos: https://docs.frappe.io/framework/assignments-and-todos
- F3 Assignment Rule: https://docs.frappe.io/erpnext/assignment-rule
- F4 Desk (thanh bên của chứng từ: đính kèm, thẻ, bình luận, giao việc): https://docs.frappe.io/framework/user/en/desk
- F5 Document Follow: https://docs.frappe.io/erpnext/document-follow
- F6 Sharing: https://docs.frappe.io/erpnext/sharing
- F7 Print Format: https://docs.frappe.io/erpnext/print-format
- F8 Sending Email from any Document: https://docs.frappe.io/erpnext/sending-email
- F9 Duplicate Records: https://docs.frappe.io/erpnext/duplicate-record
- F10 Amending after Submit: https://docs.frappe.io/erpnext/amending-purchase-order-after-submit
- F11 Naming Series: https://docs.frappe.io/erpnext/naming-series
- F12 Workflows: https://docs.frappe.io/erpnext/workflows
- F13 Data Import: https://docs.frappe.io/erpnext/data-import
- F14 Bulk Update: https://docs.frappe.io/erpnext/bulk-update
- F15 Notification: https://docs.frappe.io/erpnext/notifications
- F16 Auto Email Reports: https://docs.frappe.io/erpnext/auto-email-reports
- F17 User Permissions: https://docs.frappe.io/erpnext/user-permissions
- F18 ERPNext Dashboards: https://docs.frappe.io/erpnext/erpnext-dashboards

**Odoo 18**

- O1 Barcode: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/barcode.html
- O2 Process receipts and deliveries with barcodes: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/barcode/operations/receipts_deliveries.html
- O3 Adjust inventory with barcodes: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/barcode/operations/adjustments.html
- O4 Create transfers from scratch: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/barcode/operations/transfers_scratch.html
- O5 Inventory adjustments: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/inventory_management/count_products.html
- O6 Cycle counts: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/inventory_management/cycle_counts.html
- O7 Scrap inventory: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/inventory_management/scrap_inventory.html
- O8 Reception report: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/inventory_management/reception_report.html
- O9 Replenishment report: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/report.html
- O10 Reordering rules: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/reordering_rules.html
- O11 Moves history: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/reporting/moves_history.html
- O12 Stock report: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/reporting/stock.html
- O13 Forecasted report: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/reporting/forecast.html
- O14 Stock valuation dashboard (tuổi tồn, giá trị tại ngày): https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/reporting/aging.html
- O15 Lots, Expiration dates: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/product_tracking/lots.html · https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/product_tracking/expiration_dates.html
- O16 Removal strategies (FEFO): https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/removal_strategies/fefo.html
- O17 Two-step receipt and delivery: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/daily_operations/receipts_delivery_two_steps.html
- O18 Packages: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/configure/package.html
- O19 Batch picking: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/picking_methods/batch.html
- O20 Consignment, owned stock: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/daily_operations/owned_stock.html
- O21 Landed costs: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/product_management/inventory_valuation/landed_costs.html
- O22 Putaway rules: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/daily_operations/putaway.html
- O23 Chatter (nhắn tin, ghi chú, người theo dõi, đính kèm, lịch hẹn): https://www.odoo.com/documentation/18.0/applications/productivity/discuss/chatter.html
- O24 Print on validation: https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/setup_configuration/print_on_validation.html
- O25 One-step receipt and delivery (xác nhận một phần, phần còn lại chờ lần sau): https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/shipping_receiving/daily_operations/receipts_delivery_one_step.html

**Trong repo**

- Tệp thiết kế Kho: [01](../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) mục 7, 9, 13, 14 · [02](../tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md) · [05](../tai-lieu-ky-thuat/05-man-hinh.md) mục 5, 11 · [06](../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md) mục 5, 6.
- Phần dùng chung đã soát: `backend/app/core/comment_registry.py` (chưa có phiếu kho), `core/file_registry.py`, `core/attachment_scope.py`, `core/logging_policy.py` (phiếu và dòng phiếu có ghi lịch sử), `modules/approval/`, `modules/import_tool/`, `modules/notification/`; `frontend-v2/src/shared/audit/audit-timeline.tsx`; `frontend-v2/src/modules/inventory/pages/stock-doc-detail-page.tsx` (ghi chú *chưa làm*: In, Sao chép, Lập phiếu nhập bên mua, Nhận hàng, tệp đính kèm, khối dòng sổ).
