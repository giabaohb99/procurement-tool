# 01. Cơ sở dữ liệu sổ kho và phiếu kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.12 | 16/12/2026 | NSU209 (A1 Điều phối) | Hiệu lực để lập trình đợt 1 (chủ dự án chốt các điểm ở mục 13.3 ngày 11/12/2026); sửa dần khi làm | bao-CR-810 |

## Cập nhật theo plan rút gọn kho con (bản 0.12, 16/12/2026)

Theo [plan 261216 rút gọn kho con theo Loại mã](../plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md) (bao-CR-810). Chỗ nào
phần dưới nói khác thì **theo mục này**.

| Luật | Nay theo |
|---|---|
| Ngăn Dùng được | Mỗi kho vật lý thường (không phải Đang vận chuyển, Kho cảng) **đúng một** kho con loại Dùng được đang dùng (*ngăn giữ*). Hàng mọi Loại mã (bao bì, nguyên liệu, bán thành phẩm, thành phẩm, chưa phân loại) nằm chung ngăn đó, phân biệt bằng `tab_product.item_role` và chữ Phân loại `item_group`. Màn và API chặn thêm ngăn Dùng được thứ hai, đổi loại sang Dùng được, bật lại ngăn Dùng được đã tắt khi đã có ngăn đang dùng; chặn tắt, xóa, đổi loại ngăn đang dùng (400) |
| Mẫu kho con khi tạo kho vật lý | Nhà máy: Dùng được, Lỗi, Chờ hủy. Nơi gia công: Dùng được, Lỗi, Chờ hủy, Giữ hộ. Thương mại: Dùng được, Hàng khách trả lỗi (Lỗi), Chờ hủy (loại `SCRAP` = 5, nhãn hiện *Chờ hủy* theo bản phác duyệt 16/12; kho con đã có tên giữ nguyên). Không còn ngăn theo loại hàng, không còn Chờ kiểm trong mẫu; kho đã có ngăn Chờ kiểm thì giữ, máy xếp hàng Chờ kiểm vào đó, không có thì vào ngăn Dùng được |
| Ngăn đã gộp | Ngăn Dùng được, Chờ kiểm thừa của dữ liệu cũ được script `backend/scripts/kho_gop_ngan_dung_duoc.py` dời tồn bằng phiếu chuyển máy sinh (`is_auto`) về ngăn giữ rồi tắt (`is_active = 0`, không xóa). Mã kho cũ còn trên lần giao đã nhận, sổ Thu mua, phiếu đã xác nhận đọc ra ngăn giữ qua `warehouse_tree.resolve_active_sub`; sửa giá ĐMH tính trên cả tập ngăn đã gộp (`merged_sub_ids`) |
| Tên ngăn giữ sau khi gộp | Script gộp đổi tên ngăn giữ thành **tên kho vật lý** (tên *Dùng được* trùng ở mọi kho vật lý nên tra tên ra sai kho) và chép tên cũ của ngăn giữ, của các ngăn thừa vào `alias` (cách nhau dấu phẩy). Ba chỗ tra kho theo tên (dòng YCMH `WarehouseCatalog`, tệp nhập ĐMH `build_warehouse_map`, nạp tồn `WarehouseIndex`) đọc cùng thứ tự `warehouse_tree.warehouse_lookup_order`: kho đang dùng trước rồi id nhỏ, ngăn đã gộp tính như kho đang dùng và ra ngăn giữ của đúng kho vật lý đó, đọc cả tên trong `alias` |
| Mã Misa | Đọc ở **kho vật lý**; `misa_code` của kho con chỉ để xem (script điền mã Misa cho kho vật lý xét mã của mọi kho con) |
| `tab_warehouse_item_group` | Không còn đọc, không còn ghi; giữ bảng tới khi xóa (để sau) |

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.11, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../../san-xuat/nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-7.3 | Mục 6.5, mục 13.1 điểm 15 | Vật tư trừ theo số thành phẩm **thực sản xuất** tại nơi gia công, ghi lúc nơi gia công báo có hàng (không theo số thực nhận). Nơi gia công báo nhầm thì sửa số sản xuất và lượng đã trừ; thiếu, hỏng lúc giao thì giữ lượng đã trừ, ghi thiếu / lỗi thành phẩm. Đơn chỉ *hoàn thành* khi khớp ba số: sản xuất, hóa đơn, thực nhận | Phiếu xuất sinh ngầm (mục 6.5) lấy số sản xuất; thêm ô số sản xuất và trạng thái ba số trên đơn (phần K2) |
| KHO-6.7 | Mục 6.2, mục 7 dòng 13, mục 13.1 điểm 9 | Bỏ điều kiện *có hóa đơn mới nhập*. Hàng chưa có giá nhập với **giá tạm** lấy từ đơn mua hoặc hợp đồng, gắn cờ *giá tạm*, nhắc khi quá hạn chưa có hóa đơn. Giá về muộn: kỳ chưa khóa thì **tính lại giá tồn và các phiếu đã xuất** từ lần nhập đó, có lịch sử; kỳ đã khóa ghi phần chênh vào kỳ hiện tại | Đổi lớn nhất: thêm cột cờ giá tạm trên dòng phiếu; hàm tính lại giá bình quân từ một lần nhập trở về sau (thay cách *giá 0 + phiếu điều chỉnh giá trị*). Cần Kế toán xác nhận cách ghi phần chênh |
| KHO-1.4 | Mục 4.7 (nhóm tồn Lỗi trong khóa tồn) | Hàng lỗi ở **kho lỗi riêng** của từng nơi, chuyển sang bằng phiếu. Khớp mô hình kho ba cấp (kho con Lỗi, plan 261212 bản 0.5) | Không thêm; mô hình ba cấp đã làm. Nhóm tồn Lỗi trong khóa tồn chỉ còn để đọc dữ liệu cũ |
| SP-1.4 | Mục 4.5, luật xuất | BTPCT chỉ để tính giá vốn, **không quản tồn**; BTPR hình thành thêm từ BTPNK + chi phí nhập khẩu, hoặc nguyên liệu + phí phối | Mã BTPCT mặc định `is_stock_item` = không (bảng Sản phẩm đã có cột); ô chọn mã của Kho đã lọc mã có quản tồn |
| KHO-2.3 | Mục 4.4, 4.5 | Dòng nhập VTBB **bắt buộc**: ngày, phân loại nhập, kho, thương hiệu, mã, số lượng, **mã đơn mua trên Misa** (nhập mua), **ảnh phiếu nhập**. Tự lấy tên, đơn vị, NCC, hóa đơn, đơn giá. Hóa đơn về sau thì bổ sung, không chặn | Thêm cột mã đơn mua Misa trên đầu phiếu; đính kèm bắt buộc với phiếu nhập mua (luật kiểm, chỉ cảnh báo hay chặn: chờ chủ dự án) |
| KHO-7.6 | Mục 4.8 | Khóa sổ sau khi đối chiếu với nơi gia công và Misa; sai sót ghi phiếu điều chỉnh ở tháng hiện tại. Mở lại: chỉ QLSX, có lý do; **kỳ đã gửi số cho Kế toán thì cần Kế toán đồng ý**; lưu bản trước khi mở | Thêm cờ *đã gửi Kế toán*, bước Kế toán đồng ý, bản chụp số dư trước khi mở |
| KHO-7.2 | Mục 7 (luật cấm tồn âm) | Vượt tồn vẫn chặn, không ai được bỏ qua; câu báo ghi **thiếu bao nhiêu** và **các giao dịch gần nhất** của dòng tồn đó | Sửa câu báo; không đổi luật |
| KH-3.6 | Mục 14 (để sau) | Tồn thuế lấy từ Misa theo công ty, **chỉ xem**; phần mềm hiện chênh lệch với tồn nội bộ trước khi duyệt đơn, chuyển kho, xuất bán (chỉ cảnh báo) | Bảng nạp tồn Misa và màn chênh lệch; đợt sau |
| KH-2.2 (1) | Mục 4.2 (loại nhập xuất) | Ruột thu hồi, vật tư dư sau sản xuất để lại nơi gia công vẫn phải **nhập trên sổ** (kho con của nơi gia công) | Đã có loại *Nhập ruột thu hồi*, *Nhập dư sau sản xuất*; chỉ cần ghi rõ trong hướng dẫn |

**Đọc trước:** [00. Giải thích từ ngữ](00-giai-thich-tu-ngu.md), có một ví dụ kể kho làm việc thế nào và nghĩa của các từ dùng
trong tệp này (xác nhận, phiếu hủy, giữ hàng, tình trạng hàng, thu hồi, chốt sổ tháng...).

Thiết kế bảng cho **phần Kho dùng cho Sản xuất gia công**: danh mục kho, phiếu nhập / xuất / chuyển / điều chỉnh, sổ kho,
tồn, lô, giữ hàng cho đơn, chốt sổ tháng, đối chiếu với nơi gia công. Viết theo
[luật tài liệu và thiết kế của cụm Sản xuất](../../../../.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md) mục 6 và 7, và bám vào
phần Sản phẩm ở các điểm ghi tại [mục 11.6 của thiết kế Sản phẩm](../../san-xuat/san-pham/01-co-so-du-lieu.md).

Căn cứ: mã nguồn kho đang chạy của Thu mua (đối chiếu ngày 10/12/2026); 55 tính năng SX-KHO ở
[tài liệu chức năng Kho](../../san-xuat/chuc-nang/12-kho.md); cấu trúc các sổ kho phòng đang dùng (bản đồ tệp
[23](../../san-xuat/nghien-cuu/ban-do-tep/23-4-xuat-nhap-ton-vtbb.md),
[17](../../san-xuat/nghien-cuu/ban-do-tep/17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md),
[31](../../san-xuat/nghien-cuu/ban-do-tep/31-sx-dieu-phoi-thanh-pham.md),
[25](../../san-xuat/nghien-cuu/ban-do-tep/25-bc-vtbb.md)). Chưa có mã nào; chưa chạy thử.

Bản 0.2 sửa theo **lượt rà độc lập ngày 10/12** (hai agent: một agent thử bẻ gãy sổ và tiền bằng kịch bản số, một agent đối
chiếu với mã nguồn đang chạy và 55 tính năng): 15 điểm chặn, 22 điểm nên sửa, xử lý từng điểm ở mục 15.

Bản 0.8 (11/12/2026), theo chủ dự án: khi có đơn hàng gia công, người dùng **làm việc trên màn đơn gia công**, phiếu kho tương ứng
**sinh và xác nhận ngầm** (mục 6.5, luật 28, cột `is_auto`); không vẽ bản phác màn hình, thay bằng mô tả thao tác từng việc ở
[tệp 05](05-man-hinh.md).

Bản 0.10 (11/12/2026): chủ dự án chốt ba điểm về dữ liệu (mục 13.3 dòng 8 đến 10): chạy trước bằng bản sao tệp sổ vật tư đang
có; hàng không ghi thương hiệu đưa về **DEGO**; dữ liệu thiếu (mã hàng, đơn vị) thì **bù vào**. Khớp chỗ đặt tệp với kế hoạch
duoc-CR-809 của phần Sản phẩm (mục 12): bảng thương hiệu và bộ mã tình trạng hàng Kho tạo trước nhưng đặt **đúng tệp** phần Sản
phẩm đã định; đơn vị tính còn thiếu do phần Sản phẩm thêm, Kho không thêm.

Bản 0.9 (11/12/2026): **ướm thiết kế vào dữ liệu thật** (danh mục trên ERP và tệp sổ vật tư bao bì của phòng). Bảng và luật không
đổi; thêm ba điểm tự quyết 29 đến 31 ở mục 13.1, nới luật 26. Kết quả đầy đủ và việc phải xong
trước khi nạp tồn ở [07 mục 7](07-du-lieu-ban-dau-va-trien-khai.md).

Bản 0.7 (11/12/2026): chủ dự án **chốt năm điểm** ở mục 13.3 theo đề xuất; tách tài liệu theo lớp để lập trình không phải hỏi lại:
thêm [05. Màn hình](05-man-hinh.md), [06. Thiết kế phần mềm](06-thiet-ke-phan-mem.md),
[07. Dữ liệu ban đầu và triển khai](07-du-lieu-ban-dau-va-trien-khai.md). Khóa quyền của đợt 1 gọn còn ba khóa mới (mục 9).

Bản 0.6 (11/12/2026) bổ sung sau **lượt rà tổng thể** theo yêu cầu của chủ dự án (ba agent: so với thông lệ quản lý kho trên thế
giới; kiểm kê giấy tờ in; đi từng quy trình của phòng). Thêm: hai số lượng và đơn vị giao dịch trên dòng phiếu; số phiếu chính
thức cấp lúc xác nhận; cặp phiếu bán nội bộ giữa hai công ty; chuyển kho hai bước theo từng chuyến; sửa giá sau khi đã nhập;
các ô để in đủ giấy tờ; quy ước cho người lập trình (mục 16). Kết quả lượt rà ở mục 17. Kèm hai tệp mới:
[03. Nghiệm thu](03-nghiem-thu.md) và [04. Giấy tờ in](04-giay-to-in.md).

Bản 0.5 (10/12/2026): ghi rõ **mục đích của kho tổng** (chuyển hàng giữa các kho con không làm đổi số tổng); thêm **chi phí kèm lần
nhập** (vận chuyển, bốc xếp) trên phiếu nhập, chọn cộng vào giá vốn hay không; báo cáo tuổi tồn thêm **chi phí lưu kho ước tính**.

Bản 0.4 (cùng ngày), theo quyết định của chủ dự án: đổi tiếp từ ngữ (*dòng tồn*, *xác nhận phiếu*, *phiếu hủy*, *dòng nhập / dòng
xuất*, *phiếu chuyển*, *chốt sổ tháng*, *tồn ban đầu*, *loại nhập xuất*, *đợt giao thành phẩm*; giữ *phiếu điều chỉnh* và *chứng từ
gốc*); thêm **kho tổng** và bảng định nghĩa các loại kho (mục 4.1); **Kho làm song song với phần Sản phẩm, không chờ P1** (mục 12).

Bản 0.3 (cùng ngày) **đổi các từ khó hiểu sang từ thường** theo góp ý của chủ dự án (*thu hồi* thay cho *thu hồi*, *dòng tồn* thay cho
*dòng tồn*, *dòng nhập / dòng xuất*, *kho trung chuyển*, *tính vật tư theo định mức*, *mức lệch cho phép*), thêm mục 3.1
*bảng nào phục vụ chức năng nào*, và nói rõ thương hiệu của hàng lấy từ đâu. Không đổi bảng, không đổi luật.

## Mục lục

1. [Tám nguyên tắc](#1-tám-nguyên-tắc)
2. [Hiện trạng và cách sống cạnh sổ cũ](#2-hiện-trạng-và-cách-sống-cạnh-sổ-cũ)
3. [Danh sách bảng](#3-danh-sách-bảng)
4. [Chi tiết từng bảng](#4-chi-tiết-từng-bảng)
5. [Bộ mã](#5-bộ-mã)
6. [Quy tắc xác nhận phiếu (một hàm, mọi nơi cùng gọi)](#6-quy-tắc-xác-nhận-phiếu-một-hàm-mọi-nơi-cùng-gọi)
7. [Luật kiểm khi ghi](#7-luật-kiểm-khi-ghi)
8. [Báo cáo, truy vấn và chỉ mục](#8-báo-cáo-truy-vấn-và-chỉ-mục)
9. [Quyền, nhật ký, nhiều công ty](#9-quyền-nhật-ký-nhiều-công-ty)
10. [Ảnh hưởng tới phần đang chạy](#10-ảnh-hưởng-tới-phần-đang-chạy)
11. [Ánh xạ từ sheet, khác với cách làm hiện tại, tồn ban đầu](#11-ánh-xạ-từ-sheet-khác-với-cách-làm-hiện-tại-tồn-ban-đầu)
12. [Các phần và thứ tự làm](#12-các-phần-và-thứ-tự-làm)
13. [Điều đã tự quyết và dữ liệu cần cung cấp](#13-điều-đã-tự-quyết-và-dữ-liệu-cần-cung-cấp)
14. [Để sau](#14-để-sau)
15. [Kết quả rà độc lập và cách xử lý](#15-kết-quả-rà-độc-lập-và-cách-xử-lý)
16. [Quy ước cho người lập trình](#16-quy-ước-cho-người-lập-trình)
17. [Kết quả lượt rà tổng thể ngày 11/12](#17-kết-quả-lượt-rà-tổng-thể-ngày-1112)

## 1. Tám nguyên tắc

| # | Nguyên tắc | Hệ quả trong thiết kế |
|---|---|---|
| 1 | **Một sổ kho của Sản xuất, chỉ ghi thêm.** Tồn không sửa tay; tồn chỉ đổi khi một phiếu được xác nhận | Bảng sổ kho không có sửa, không có xóa. Hủy một phiếu là lập **phiếu hủy** |
| 2 | **Một loại phiếu chung** cho nhập, xuất, chuyển, điều chỉnh | Một bảng đầu phiếu, một bảng dòng; phân biệt bằng loại phiếu và loại nhập xuất |
| 3 | **Tồn tách theo đúng cách phòng đang tách**: kho + thương hiệu + mã, thêm công ty, tình trạng hàng, lô, chủ hàng. Mỗi bộ thông tin đó là một **dòng tồn**, giống một dòng trên sheet TỒN KHO | Tám thông tin có sẵn từ đầu; thông tin nào chưa dùng thì để giá trị mặc định, không phải đổi cách tách về sau |
| 4 | **Cấm tồn âm** trên từng dòng tồn, ở mọi ngày | Service kiểm trước; cơ sở dữ liệu có ràng buộc trên bảng tồn làm lưới cuối |
| 5 | **Mỗi phiếu trỏ về chứng từ gốc** | Từ số tồn lần ra dòng sổ, từ dòng sổ ra phiếu, từ phiếu ra đơn, lần giao hàng, lệnh phối, sự cố |
| 6 | **Giá đi theo phiếu** | Phiếu nhập mang giá; phiếu xuất lấy giá bình quân lúc xác nhận; ERP không tự ghi sổ kế toán |
| 7 | **Ít phải hỏi nhất** | Chỗ phòng chưa trả lời (chốt sổ tháng theo từng kho hay cả tháng, hàng lỗi là kho riêng hay tình trạng, ai sở hữu hàng) được thiết kế để **cả hai cách đều ghi được**; điểm tự quyết gom ở mục 13 |
| 8 | **Kho không đụng bảng của phần khác** | Không thêm cột vào bảng sản phẩm; không đọc thẳng bảng định mức (gọi hàm tính vật tư theo định mức của phần Sản phẩm, bên đó gọi là *tính vật tư theo định mức*); sổ kho cũ của Thu mua giữ nguyên |

## 2. Hiện trạng và cách sống cạnh sổ cũ

Kho đang chạy là của Thu mua, gồm bốn bảng:

| Bảng | Đang làm gì | Điểm không hợp với sổ mới |
|---|---|---|
| `tab_warehouse` | Danh mục kho: mã, tên, địa chỉ | Không có loại kho, công ty, nơi gia công; kho thật lẫn với tên nhà cung cấp |
| `tab_inventory` | Tồn theo *công ty + kho + mã*, có giá bình quân | Không có thương hiệu, lô, tình trạng. Mỗi lần đổi là **tính lại cả sổ** của bộ *công ty + kho + mã* đó |
| `tab_inventory_move` | Phát sinh, chỉ hai loại: nhận hàng của đơn mua hàng và điều chỉnh tay | **Bị ghi đè và xóa cứng** mỗi lần lưu đơn mua hàng, sửa giá sau duyệt, hoàn tác lần nhập. Không chặn tồn âm. Nối bằng chuỗi mã |
| `tab_goods_receipt` | Phiếu nhận hàng ngầm, mỗi lần giao của **một dòng hàng** một phiếu | Sửa số nhận về 0 là xóa, nhận lại là sinh id mới |

Hai sổ khác nhau ở tận gốc: sổ cũ **viết lại quá khứ được**, sổ mới **chỉ ghi thêm**. Vì vậy:

| Quyết định | Nội dung |
|---|---|
| Sổ mới là **bảng riêng** | Sổ mới **có thương hiệu trên từng dòng** nên biết hàng của thương hiệu nào (mục 4.5). Sổ **cũ** của Thu mua không có thương hiệu và được để nguyên như vậy: không thêm cột thương hiệu vào `tab_inventory`, không cho hàm tính lại của sổ cũ đụng bảng mới |
| Ba bảng cũ **giữ nguyên** | Thu mua, trang chủ, báo cáo thu mua, trợ lý AI tiếp tục đọc sổ cũ như hiện nay. Đơn mua hàng nhận hàng vào một kho đã bật cờ sổ mới **vẫn xác nhận cũ** như cũ |
| Danh mục kho **dùng chung** | `tab_warehouse` thêm cột; kho nào đi theo sổ mới thì bật cờ `uses_stock_ledger` |
| Nối hai bên bằng **phiếu nhập trỏ về lần giao của đơn mua hàng** | Hàng mua về kho sản xuất: Điều phối lập phiếu *nhập mua* từ một đơn mua hàng; mỗi dòng phiếu trỏ một lần giao, lấy sẵn số lượng, giá và **chọn thương hiệu** (đơn mua hàng không có thương hiệu). Không tự sinh ngầm, vì sổ cũ còn sửa lùi được |
| Lệch giữa hai bên là **báo cáo**, không tự sửa | Đơn mua hàng sửa số lượng, giá, hoặc xóa lần giao sau khi phiếu nhập đã xác nhận: báo cáo KB12 liệt kê, người phụ trách lập phiếu điều chỉnh |
| Không cộng hai sổ | Số tồn của sổ cũ và sổ mới không hiện chung một cột. Kho đã bật cờ thì màn tồn của Thu mua ghi rõ *xem ở sổ kho sản xuất* |

**Điểm lệch so với luật *một sổ kho duy nhất*:** trong lúc hai sổ cùng tồn tại, sổ mới là sổ kho duy nhất **của Sản xuất**, còn sổ
cũ là bản ghi nhận hàng của Thu mua. Hợp nhất hai sổ là việc để sau (mục 14). Điểm này cần chủ dự án duyệt rõ (mục 13.3).

Bản [thiết kế lại danh mục kho v0.1](tdd-redesign-kho.md) (07/2026) đề xuất thêm công ty và loại cho kho; phần đó được gộp vào mục
4.1 của tài liệu này, đổi cột chữ mã nhà cung cấp thành khóa ngoài theo id.

## 3. Danh sách bảng

14 bảng: 1 bảng đã có thêm cột, 13 bảng mới.

| # | Bảng | Vai trò | Phần |
|---|---|---|---|
| 1 | `tab_warehouse` (đã có, thêm 10 cột) | Danh mục kho: kho công ty, kho tại nơi gia công, kho thương mại, kho trung chuyển | K1 |
| 2 | `tab_stock_reason` | Danh mục **loại nhập xuất** nhập, xuất, chuyển, điều chỉnh (cột *Phân loại* trên sheet) kèm các cờ báo cáo | K1 |
| 3 | `tab_stock_lot` | Lô: số lô, ngày sản xuất, hạn dùng | K1 |
| 4 | `tab_stock_doc` | Đầu phiếu kho | K1 |
| 5 | `tab_stock_doc_line` | Dòng phiếu kho | K1 |
| 6 | `tab_stock_ledger` | **Sổ kho**: mỗi lần tồn đổi một dòng, chỉ ghi thêm | K1 |
| 7 | `tab_stock_balance` | **Tồn hiện tại** của từng dòng tồn (tách theo tám thông tin), kèm giá trị và giá bình quân | K1 |
| 8 | `tab_stock_period` | Chốt sổ tháng theo kho và tháng | K1 |
| 9 | `tab_stock_level` | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã (+ thương hiệu) | K1 |
| 10 | `tab_stock_reservation` | Giữ hàng cho đơn | K2 |
| 11 | `tab_stock_loss_policy` | Hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | K3 |
| 12 | `tab_stock_recon` | Đầu phiếu đối chiếu với nơi gia công hoặc kiểm kê | K3 |
| 13 | `tab_stock_recon_line` | Dòng đối chiếu: số bên kia báo, số theo sổ, chênh lệch, cách xử lý | K3 |
| 14 | `tab_stock_doc_seq` | Bộ đếm số phiếu cũ; **không dùng từ 11/12/2026** (số phiếu là tiền tố + id), bảng còn trong migration | K1 |

### 3.1 Bảng nào phục vụ chức năng nào

Tài liệu chức năng Kho có 55 chức năng (mã SX-KHO-01 đến 55). 47 chức năng chạy trên các bảng này; 8 chức năng còn lại nằm ở chỗ
khác hoặc để sau.

| Bảng | Chức năng phục vụ (số là mã SX-KHO) | Số chức năng | Phần |
|---|---|---|---|
| Danh mục kho | 01 danh mục kho, kho tổng và kho con · 37 tồn thành phẩm tại nơi gia công · 51 hàng đang đi đường, ở cảng | 3 | K1 |
| Loại nhập xuất | 02 danh mục loại nhập, xuất | 1 | K1 |
| Phiếu và dòng phiếu | 07 tồn ban đầu · 08 nhập từ mua hàng · 10 nhập hàng chưa kiểm · 12 nhập ruột thu hồi, hàng dư sau sản xuất, hàng được tặng · 13 nhập, chuyển, trả thành phẩm · 21 xuất không theo đơn sản xuất · 22 chuyển kho · 23 xuất bán nội bộ · 24 đưa vào chi phí · 25 hao hụt, đổ bỏ, xuất hủy · 26 hàng lỗi và chuyển tình trạng hàng lỗi · 28 bộ phiếu in · 53 trả nhà cung cấp và nhận hàng đổi · 54 phiếu điều chỉnh | 14 | K1 |
| Sổ kho | 31 sổ giao dịch · 32 tồn theo kỳ · 45 báo cáo xuất nhập tồn theo kỳ | 3 | K1 |
| Tồn hiện tại | 03 tồn theo thương hiệu · 19 chặn xuất quá số đang có · 29 tồn tức thời (dùng được, chờ kiểm, lỗi) · 33 giá trị tồn và giá bình quân · 46 tuổi tồn · 52 hàng của khách và của nơi gia công | 6 | K1 |
| Lô | 09 nhập nguyên liệu, ruột theo lô và hạn dùng · 30 tồn theo lô | 2 | K1 |
| Chốt sổ tháng | 44 chốt sổ tháng | 1 | K1 |
| Mức tối thiểu | 05 mức tồn tối thiểu và lượng đặt tối thiểu · 36 cảnh báo tồn thấp · 47 đề xuất đặt hàng | 3 | K1 |
| Giữ hàng | 14 kiểm đủ vật tư cho đơn · 15 xuất vật tư bao bì theo định mức · 16 xuất ruột theo đơn · 17 giữ hàng cho đơn · 18 trừ tồn theo từng đợt giao thành phẩm · 20 hủy đơn thì thôi giữ | 6 | K2 |
| Hao hụt cho phép | 06 mức hao hụt theo nơi gia công · 48 báo cáo hao hụt | 2 | K3 |
| Đối chiếu (2 bảng) | 38 nạp bảng tồn nơi gia công gửi · 39 đối chiếu · 40 lịch sử và xử lý chênh lệch · 41 so các lần gửi · 42 biên bản xác nhận tồn · 55 kiểm kê cuối năm | 6 | K3 |

Mười bảng của phần K1 (chín bảng trên và bộ đếm số phiếu) gánh 33 chức năng, đủ thay sổ xuất nhập tồn vật tư bao bì. Bốn bảng còn lại chỉ dựng khi làm K2, K3.

| Chức năng không nằm ở 13 bảng này | Nằm ở đâu |
|---|---|
| 04 bảng nối mã của nơi gia công với mã mình | Phần Sản phẩm (bảng mã theo nhà cung cấp) |
| 11 lệnh phối ruột | Phần K4, cần bảng riêng |
| 27 hàng mẫu cho tặng không quản tồn | Không vào sổ kho |
| 34 hai cách xem tồn của Sản xuất và Kinh doanh | Là bộ lọc của báo cáo, không cần bảng |
| 35 sổ thuế song song | Để sau (mục 14) |
| 43 phí lưu kho nơi gia công tính | Phần tiền |
| 49 trang tổng quan | Phần màn hình |
| 50 báo cáo nguyên liệu, ruột | Phần K4 |

### 3.2 Quan hệ giữa các bảng


```
tab_warehouse ──< tab_stock_doc >── tab_stock_reason
                      │  └── reverses_doc_id (phiếu hủy)
                      └──< tab_stock_doc_line >── tab_product, tab_product_brand, tab_stock_lot
                                  │
                                  └──< tab_stock_ledger  (một dòng phiếu sinh 1 dòng sổ; dòng của phiếu chuyển sinh 2)
                                              │ cộng dồn theo dòng tồn
                                              ▼
                                     tab_stock_balance  (CHECK qty >= 0)

tab_stock_reservation  ── giữ cho dòng đơn; không làm đổi tồn
tab_stock_recon ──< tab_stock_recon_line ── phiếu điều chỉnh trỏ ngược về đối chiếu (chứng từ gốc)
```

## 4. Chi tiết từng bảng

Quy ước như phần Sản phẩm: bảng mới có năm cột chuẩn (`id`, `created_at`, `created_by`, `updated_at`, `updated_by`); cột đuôi
`_id` là khóa ngoài thật, `ON DELETE RESTRICT`, trừ vài cột trỏ được tới nhiều loại bảng (ghi rõ ở từng cột); số lượng `DECIMAL(18,3)` theo **đơn vị tồn của mã**;
đơn giá `DECIMAL(18,4)`; tiền `DECIMAL(18,2)`; trạng thái, loại là `SMALLINT` + `IntEnum`; bảng mới chép thêm `product_code`.
Bài kiểm chạy SQLite không bật khóa ngoài, nên mọi luật *không xóa được thứ đang dùng* do service kiểm.

### 4.1 `tab_warehouse` (đã có, thêm 10 cột)

Cột đang có: `code` (25, unique), `name` (255), `address`, `is_active`. Mã kho cũ **giữ nguyên**, không đổi.

**Luật mã (chủ dự án chốt 12/12/2026):** mã kho MỚI chỉ gồm chữ cái không dấu và chữ số viết liền (`NLDEGO`, `KHO1`), không dấu gạch dưới, gạch ngang, khoảng trắng; kiểm ở ô tạo mới, nhập CSV và Quản lý Import. Cùng luật cho Đơn vị tính, Phân loại VTBB, Bộ phận đặt hàng, Thương hiệu hàng hóa; không áp cho mã sản phẩm; mã cũ có gạch vẫn sửa được các ô khác.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_type | SMALLINT, mặc định 0 | `WarehouseType`: kho công ty, kho tại nơi gia công, kho thương mại, kho trung chuyển |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân quản kho. Để trống với kho của nơi gia công |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công (hoặc nhà cung cấp) đang giữ kho này. Một nơi gia công có nhiều kho được |
| parent_id | BIGINT NULL, khóa ngoài tới chính bảng này | **Kho tổng** chứa kho này. `NULL` là không thuộc kho tổng nào |
| is_group | BOOL, mặc định không | Đây là **kho tổng**: chỉ để gom các kho con và xem số gộp, **không lập phiếu thẳng vào** |
| uses_stock_ledger | BOOL, mặc định không | Kho đi theo **sổ mới**. Chỉ kho bật cờ mới chọn được trên phiếu kho |
| misa_code | VARCHAR(50) | Mã kho bên phần mềm kế toán, để đối chiếu. Từ bản 0.12 đọc ở kho vật lý; mã ở kho con chỉ để xem |
| contact_name, contact_phone | VARCHAR(100), VARCHAR(30) | Người nhận hàng tại kho và số điện thoại (in trên phiếu, danh sách nhận hàng) |
| note | VARCHAR(500) | |

**Các loại kho và việc của từng loại:**

| Loại kho | Là gì | Hàng vào bằng cách nào | Hàng ra bằng cách nào | Ai theo dõi | Ví dụ trong danh mục của phòng |
|---|---|---|---|---|---|
| Kho công ty | Kho của chính công ty, có người của mình giữ. Phòng đang chia theo loại hàng | Mua về; chuyển từ kho khác về; nhập thành phẩm | Chuyển sang nơi gia công; xuất bán; xuất hủy | Thủ kho, Điều phối | Bốn kho của nhà máy DEGO Cần Thơ: vật tư bao bì, nguyên liệu, bán thành phẩm, thành phẩm |
| Kho tại nơi gia công | Hàng **của mình** đang gửi ở nhà máy gia công. Mỗi nơi gia công một kho | Nhà cung cấp giao thẳng tới; chuyển từ kho công ty sang; thành phẩm làm xong chưa lấy về | Xuất cho sản xuất theo đơn; chuyển về kho mình; hao hụt | Điều phối; cuối tháng đối chiếu với số nơi gia công báo | Kho Hà Long, kho Basel, kho An Nông |
| Kho thương mại | Kho thành phẩm để bán | Thành phẩm chuyển từ nơi gia công về | Xuất bán; chuyển trả về để xử lý | Kho của bên bán hàng | Kho chính Dr.Xanh |
| Kho trung chuyển | Không có thật. Ghi hàng đã là của mình nhưng chưa tới nơi | Phiếu chuyển từ kho giao; **phiếu nhập** khi hàng nhập khẩu đã là của mình nhưng còn trên tàu, ở cảng | Phiếu chuyển tới kho nhận | Điều phối | Hàng đi đường, hàng ở cảng |
| **Kho tổng** | Không chứa hàng trực tiếp. Là một cái tên để **gom nhiều kho con** và xem số cộng lại | Không lập phiếu vào kho tổng | Không lập phiếu ra | Người xem báo cáo | *Nhà máy DEGO Cần Thơ* gom bốn kho con; *Tất cả kho tại nơi gia công* gom các kho gia công |

- **Kho tổng dùng để xem sổ tổng** (chủ dự án chốt 10/12/2026): hàng chuyển qua lại giữa các kho con thì **số tổng không được
  đổi**. Một phiếu chuyển luôn ghi hai dòng sổ bằng nhau, một ra một vào, nên tổng của kho tổng tự giữ nguyên. Hàng đã gửi mà bên
  kia chưa nhận nằm ở kho trung chuyển; kho trung chuyển cũng đặt dưới kho tổng, nên hàng đang đi đường vẫn nằm trong số tổng
  và hiện thành một dòng riêng để biết còn bao nhiêu chưa tới nơi. Số tổng mà đổi sau một phiếu chuyển là lỗi phần mềm; có bài
  kiểm canh việc này.
- **Kho tổng** là kho bật cờ `is_group`; kho con trỏ về nó bằng `parent_id`. Xếp được nhiều tầng (kho tổng trong kho tổng).
  Ba luật giữ cây kho đúng: không cho kho làm cha của chính nó qua nhiều tầng (chặn vòng lặp); kho **đã có phiếu** không bật
  thành kho tổng được; kho tổng không bật cờ sổ mới. Đổi kho cha của một kho thì tự do, báo cáo theo cây hiện tại.
- **Ngưng dùng một kho** chỉ được khi kho hết hàng và không còn phiếu nháp. **Tắt cờ sổ mới** của kho đã có dòng sổ: không được.
  Phiếu chỉ lập ở kho con. Mọi báo cáo tồn chọn một kho tổng thì cộng tồn của các kho con bên dưới. Phòng trả lời ở vòng phỏng
  vấn 1 là hiện **không có một kho tổng vật lý**; vì vậy kho tổng ở đây là cách gom để xem, không phải một nơi chứa hàng. Nếu
  sau này có kho tổng thật (hàng về một nơi rồi mới chia đi) thì khai nó là một *kho công ty* bình thường.
- **Hàng lỗi không cần kho riêng**: lỗi là *tình trạng hàng* trong cùng kho (mục 4.5). Kho lỗi đang có trong danh mục của phòng
  vẫn khai được như một kho thường nếu phòng muốn tách chỗ để; hai cách cùng chạy.
- **Hàng đang trên đường, hàng ở cảng**: khai kho loại *kho trung chuyển*. Chuyển kho cần theo dõi *đã gửi, chưa nhận* thì lập hai phiếu
  chuyển: phiếu gửi (kho giao sang kho *hàng đi đường*, ghi **kho đích** ở `dest_warehouse_id`), rồi phiếu nhận (kho *hàng đi
  đường* sang kho nhận, **trỏ về phiếu gửi** làm chứng từ gốc). Nhờ vậy biết từng chuyến gửi bao nhiêu, nhận bao nhiêu, còn
  thiếu bao nhiêu. Phần lệch nằm lại ở kho đi đường; xử lý bằng phiếu chuyển trả về kho giao, hoặc phiếu xuất loại *hao hụt*
  từ kho đi đường. Không cần cột trạng thái vận chuyển.
- Phạm vi dữ liệu của kho **giữ là mở cho mọi người** như hiện nay: kho của nơi gia công không có công ty nên không lọc theo
  công ty được.

### 4.2 `tab_stock_reason` (mới): loại nhập xuất

Là cột *Phân loại* trên các sheet nhập, xuất. Phòng tự thêm loại nhập xuất được. **Loại nhập xuất không quyết định tồn tăng hay giảm**; chiều
tăng giảm do loại phiếu quyết định (mục 6). Loại nhập xuất chỉ mang nhãn và các cờ cho báo cáo, nên thêm hay sửa loại nhập xuất không làm sai sổ.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(25), unique | `NHAP_MUA`, `XUAT_SX`, `CHUYEN_KHO` |
| name | VARCHAR(100), unique | Tên hiện trên màn và trên phiếu in |
| doc_type | SMALLINT | Loại này dùng cho loại phiếu nào (`StockDocType`) |
| report_group | SMALLINT | `StockReportGroup`: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh. Cột của báo cáo xuất nhập tồn |
| is_loss | BOOL | Tính vào **hao hụt** (đổ bỏ, hao hụt, xuất hủy, thiếu hụt khi đối chiếu) |
| is_zero_cost | BOOL | Phiếu nhập theo loại nhập xuất này mang **giá 0** (chiết khấu bằng hàng, hàng mẫu, cho tặng) |
| needs_source | BOOL | Bắt buộc có chứng từ gốc mới xác nhận được |
| is_system | BOOL | Loại hệ thống dùng (không cho ngưng, không cho đổi loại phiếu) |
| account_hint | VARCHAR(50) | Tài khoản kế toán gợi ý cho bảng kê gửi kế toán (KB14). Chỉ là gợi ý, kế toán chốt |
| description | VARCHAR(255) | Diễn giải: dùng khi nào |
| sort_order | INT | |
| is_active | BOOL | Ngưng dùng thay cho xóa |
| from_sub_kind | SMALLINT, NULL | Ngăn đi (`SubWarehouseKind`) khi phiếu xuất, chuyển, điều chỉnh chọn kho vật lý; trống = người lập chọn ở ô *Lấy từ* (plan 261219 ô chọn kho theo kho vật lý mục 5, migration `stock825`, 19/12/2026) |
| to_sub_kind | SMALLINT, NULL | Ngăn đến cùng kho vật lý của loại chuyển trong một kho (Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy); trống = không gắn |

Bộ loại nhập xuất ban đầu (nạp sẵn, lấy từ danh mục loại giao dịch của các sổ đang dùng). Mã và các cờ của từng loại ghi ở
[tệp 07 mục 1](07-du-lieu-ban-dau-va-trien-khai.md):

| Loại phiếu | Loại nhập xuất |
|---|---|
| Nhập | Nhập tồn ban đầu · Nhập mua · Nhập mua nội bộ (chứng từ gốc là phiếu xuất bán nội bộ của công ty bán) · Nhập sau phối · Nhập thành phẩm · Nhập thành phẩm cấn trừ · Nhập thành phẩm chiết khấu bằng hàng (giá 0) · Nhập mẫu (giá 0) · Nhập ruột thu hồi từ hàng lỗi (phòng gọi là *đổ thu*) · Nhập dư sau sản xuất · Nhập cho tặng (giá 0) · Nhập hàng đổi · Nhập khác |
| Xuất | Xuất sản xuất theo đơn · Xuất nguyên liệu đi phối · Xuất bán nội bộ · Xuất bán cho nơi gia công · Xuất cho tặng · Xuất mẫu thử · Xuất đưa vào chi phí · Xuất hao hụt, đổ bỏ (hao hụt) · Xuất hủy (hao hụt) · Xuất xử lý hàng lỗi (đem đi xử lý lại, hoặc mở ra thu hồi ruột) · Xuất trả nhà cung cấp · Xuất khác |
| Chuyển | Chuyển kho · Chuyển thương hiệu · Kiểm đạt (chờ kiểm sang thường) · Phát hiện lỗi (sang lỗi) · Xử lý xong (lỗi về thường) · Chuyển sang thu hồi · Đổi lô, gộp lô |
| Điều chỉnh | Điều chỉnh theo kiểm kê · Điều chỉnh theo đối chiếu · Thiếu hụt khi đối chiếu (hao hụt) · Điều chỉnh giá trị · Điều chỉnh khác |

### 4.3 `tab_stock_lot` (mới): lô

| Cột | Kiểu | Nghĩa |
|---|---|---|
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| lot_no | VARCHAR(50) | Số lô như ghi trên chứng từ |
| supplier_id | BIGINT NULL, khóa ngoài | Nơi làm ra lô |
| mfg_date | DATE NULL | Ngày sản xuất |
| exp_date | DATE NULL | Hạn dùng. Để trống mà mã có `shelf_life_days` thì hệ thống điền *ngày sản xuất + số ngày* |
| cas_no | VARCHAR(50) | Số CAS của nguyên liệu |
| lab_note | VARCHAR(255) | Kết quả kiểm, hàm lượng thực tế (chữ) |
| is_usable | BOOL, mặc định có | Lô không đạt thì tắt; chỉ là cờ để lọc, **tình trạng hàng** mới quyết định dùng được hay không |
| note | VARCHAR(255) | |
| supplier_key | BIGINT, cột sinh | `COALESCE(supplier_id, 0)` |

Unique `(product_id, lot_no, supplier_key)`: hai nơi gia công trùng số lô cho cùng một mã vẫn là hai lô.

| Luật | Nội dung |
|---|---|
| Lô tùy chọn | **Đổi 21/12/2026** (chủ dự án chốt, tệp [08](08-lo-han-dung-so-seri.md) mục 10): mã nào cũng có thể có lô, không có thì thôi, không bắt buộc theo cờ `track_lot`. Thay cho luật cũ *mã bật `track_lot` thì dòng làm tăng tồn phải có lô* |
| Vật tư bao bì | Không theo lô: dòng phiếu để trống lô |
| Giá theo lô | Lô nằm trong dòng tồn nên giá bình quân tự tách theo từng lô |
| Phiếu xuất, chuyển chưa chọn lô | **Đổi 21/12/2026, luật tạm** (chủ dự án chọn A; chờ phòng Sản xuất trả lời câu 9.1 [vòng 3](../../san-xuat/chuc-nang/cau-hoi/05-cau-hoi-vong-3.md)): máy **tự lấy lô có hạn dùng gần nhất** (còn hạn gần trước, rồi lô không hạn, tồn không lô, lô hết hạn cuối), cần hai lô thì tách hai dòng, ghi *máy chọn*; người lập đổi được. Cách làm ở tệp [08](08-lo-han-dung-so-seri.md) mục 4.1. Thay cho luật cũ *hệ thống không tự chọn lô; người phụ trách chọn, màn gợi ý lô hết hạn trước* |

### 4.4 `tab_stock_doc` (mới): đầu phiếu kho

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(30), unique | **Số phiếu**, cấp **lúc tạo**: `PN`, `PX`, `PC`, `PD` + id năm chữ số (`PN00031`); giữ nguyên khi xác nhận. Chốt 11/12/2026, thay khuôn số tạm theo tháng |
| doc_type | SMALLINT | `StockDocType`: 1 nhập · 2 xuất · 3 chuyển · 4 điều chỉnh |
| reason_id | BIGINT NULL, khóa ngoài | Loại nhập xuất; phải cùng `doc_type`. Nháp để trống được, xác nhận thì bắt buộc |
| status | SMALLINT, mặc định 1 | `StockDocStatus`: 1 nháp · 2 đã xác nhận · 3 đã hủy |
| doc_date | DATE | **Ngày của phiếu**: ngày hàng thật sự vào, ra. Tồn theo ngày và chốt sổ tháng tính theo cột này |
| posted_at, posted_by | DATETIME NULL, BIGINT NULL | Lúc xác nhận và người xác nhận |
| company_id | BIGINT NULL, khóa ngoài | Pháp nhân đứng tên chứng từ. **Bắt buộc khi xác nhận.** Hai công ty thì tách hai phiếu |
| warehouse_id | BIGINT, khóa ngoài | Kho nhập (phiếu nhập), kho xuất (phiếu xuất, chuyển), kho điều chỉnh |
| to_warehouse_id | BIGINT NULL, khóa ngoài | Kho nhận của phiếu chuyển. Bắt buộc với phiếu chuyển; **bằng `warehouse_id`** khi chỉ đổi thương hiệu, tình trạng, lô trong cùng kho |
| partner_id | BIGINT NULL, khóa ngoài | Nhà cung cấp giao hàng, hoặc nơi gia công liên quan |
| source_type | SMALLINT, mặc định 0 | Chứng từ gốc là gì (`StockSourceType`) |
| source_id | BIGINT, mặc định 0 | id của chứng từ gốc (id đơn mua hàng, id yêu cầu sản xuất, id đối chiếu...). Trỏ được tới nhiều loại chứng từ nên không đặt khóa ngoài |
| source_code | VARCHAR(50) | Số của chứng từ gốc, chép để đọc. **Vẫn đọc được khi chứng từ gốc bị xóa** |
| reverses_doc_id | BIGINT NULL, khóa ngoài, unique | **Phiếu này hủy phiếu nào.** Unique: một phiếu chỉ bị hủy một lần |
| replaces_doc_id | BIGINT NULL, khóa ngoài, có chỉ mục | **Phiếu này lập lại thay cho phiếu đã hủy nào** (nút *Lập lại từ phiếu này*, thêm 12/12/2026). Không unique: một phiếu đã hủy lập lại nhiều lần vẫn được |
| invoice_no | VARCHAR(255) | Số hóa đơn; nhiều số thì cách nhau dấu phẩy |
| invoice_date | DATE, null được | Ngày hóa đơn (migration `stock829`, 25/12/2026); hóa đơn về sau thì điền, ngày phiếu không đổi |
| ext_order_code | VARCHAR(50) | Mã đơn bên phần mềm kế toán |
| sales_order_code | VARCHAR(50) | Mã đơn đặt hàng của Kinh doanh (khi có) |
| cost_note | VARCHAR(255) | Khoản mục chi phí và bên chịu, dùng cho phiếu *xuất đưa vào chi phí* |
| extra_cost | DECIMAL(18,2), mặc định 0 | **Chi phí kèm lần nhập**, chưa VAT: vận chuyển, bốc xếp, phí khác của cả phiếu nhập. **Từ 14/12/2026 (D17, tệp 05) không hiện trên màn phiếu kho**, thủ kho không nhập; giữ cột để chứng từ phân bổ chi phí mua của phần tiền dùng lại |
| extra_cost_in_stock | BOOL, mặc định có | Có **cộng chi phí đó vào giá vốn** của hàng nhập hay không |
| extra_cost_note | VARCHAR(255) | Chi phí gì, trả cho ai |
| driver_name, vehicle_no | VARCHAR(100), VARCHAR(30) | Tài xế, số xe (in trên phiếu) |
| requested_by | BIGINT NULL | Nhân sự yêu cầu (id nhân sự) |
| note | VARCHAR(500) | |
| print_note | VARCHAR(500) | Ghi chú in trên phiếu gửi nơi gia công |
| is_auto | BOOL, mặc định không | Phiếu **do hệ thống sinh ngầm** từ một chứng từ khác (đơn gia công, đợt giao thành phẩm). Phiếu này không sửa, không hủy ở màn kho; muốn đổi thì đổi ở chứng từ gốc |
| doc_no | VARCHAR(30) NULL | Chép `code` **lúc xác nhận phiếu**; phiếu nháp để trống, nên cột này cho biết phiếu đã xác nhận. Unique cùng `company_id`. Từ 11/12/2026 không còn dãy số liên tục theo công ty, loại phiếu, năm |
| counter_company_id | BIGINT NULL, khóa ngoài | Công ty bên kia của giao dịch **nội bộ**: bên mua trên phiếu xuất bán nội bộ, bên bán trên phiếu nhập mua nội bộ |
| dest_warehouse_id | BIGINT NULL, khóa ngoài | Chỉ phiếu chuyển **vào kho trung chuyển**: kho mà chuyến hàng này sẽ tới |
| receiver_name | VARCHAR(100) | Người nhận hàng (in trên phiếu) |
| deliverer_name | VARCHAR(100) | Người giao hàng, khi không phải tài xế |
| delivery_address | VARCHAR(255) | Địa chỉ giao, nơi nhận |

- Hàng đi **giữa hai công ty** không dùng phiếu chuyển: là **một cặp phiếu nối nhau**. Công ty bán lập phiếu xuất loại *Xuất bán
  nội bộ*, ghi công ty mua ở `counter_company_id` và giá bán trên dòng. Công ty mua lập phiếu nhập loại *Nhập mua nội bộ*, chứng
  từ gốc là phiếu xuất đó: số lượng từng dòng **bằng** phiếu xuất, giá nhập **bằng giá bán** (hệ thống điền, không gõ lại). Báo
  cáo KB12 liệt kê phiếu xuất bán nội bộ chưa có phiếu nhập tương ứng.
- Phiếu chuyển luôn nằm trong **một công ty**. Chuyển thương hiệu bằng phiếu chuyển chỉ dùng khi hai thương hiệu cùng công ty;
  khác công ty thì là bán nội bộ.
- Ảnh phiếu có chữ ký, ảnh chứng từ của nơi gia công: lưu ở bảng tệp đính kèm chung, loại đối tượng `stock_doc` (mục 10).
- **Vòng đời:** nháp sửa và xóa được; đã xác nhận thì khóa mọi cột trừ `note`, `print_note`, `invoice_no`, `invoice_date`, `ext_order_code`,
  `sales_order_code`, `cost_note`, `driver_name`, `vehicle_no`; hủy phiếu đã xác nhận là lập phiếu hủy (mục 6.4), phiếu gốc
  chuyển *đã hủy*.

### 4.5 `tab_stock_doc_line` (mới): dòng phiếu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài, xóa theo đầu | |
| line_no | SMALLINT | Thứ tự dòng |
| product_id | BIGINT, khóa ngoài | Mã phải có quản tồn (`is_stock_item`) |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | **Thương hiệu sở hữu tồn.** `NULL` là dùng chung. Khác thương hiệu ghi trên mã |
| condition | SMALLINT, mặc định 1 | Tình trạng hàng (`StockCondition`): 1 thường · 2 lỗi · 3 thu hồi · 4 chờ kiểm |
| lot_id | BIGINT NULL, khóa ngoài | Lô. `NULL` là không lô |
| owner_type | SMALLINT, mặc định 1 | Chủ hàng (`StockOwner`): 1 của mình · 2 của khách · 3 của nơi gia công |
| owner_id | BIGINT, mặc định 0 | Chủ hàng cụ thể: id nơi gia công khi `owner_type = 3`; id khách khi có danh mục khách hàng; 0 khi là của mình hoặc chưa ghi. Không đặt khóa ngoài (trỏ được tới nhiều loại bảng) |
| to_brand_id | BIGINT NULL, khóa ngoài | Chỉ phiếu chuyển: thương hiệu **bên nhận** |
| to_condition | SMALLINT NULL | Chỉ phiếu chuyển: tình trạng bên nhận |
| to_lot_id | BIGINT NULL, khóa ngoài | Chỉ phiếu chuyển: lô bên nhận |
| qty | DECIMAL(18,3) | Số lượng theo đơn vị tồn. Luôn dương, **trừ phiếu điều chỉnh**: dương là tăng, âm là giảm, 0 là chỉ đổi giá trị |
| unit_id | BIGINT, khóa ngoài | Đơn vị tồn của mã lúc lập phiếu |
| pack_qty, pack_size | DECIMAL(18,3) NULL, INT NULL | Số thùng và quy cách thùng ghi trên phiếu. **Chỉ để in**, không tham gia tính tồn |
| unit_cost | DECIMAL(18,4) NULL | Đơn giá vốn **chưa VAT**. Phiếu nhập: người lập nhập (hoặc lấy từ đơn mua hàng). Phiếu xuất, chuyển: hệ thống điền lúc xác nhận |
| amount | DECIMAL(18,2) NULL | Thành tiền theo giá vốn. Hệ thống tính lúc xác nhận; riêng dòng *điều chỉnh giá trị* thì người lập nhập |
| sale_price | DECIMAL(18,4) NULL | Đơn giá **bán** ghi trên phiếu xuất bán nội bộ, xuất bán cho nơi gia công. Chỉ để in và đối chiếu, không vào giá vốn |
| source_line_id | BIGINT, mặc định 0 | id dòng của chứng từ gốc: **id lần giao** của đơn mua hàng, id dòng đơn, id đợt giao thành phẩm. Không đặt khóa ngoài (trỏ được tới nhiều loại bảng) |
| qty_requested | DECIMAL(18,3) NULL | **Số lượng yêu cầu** (theo đơn vị tồn). `qty` là số **thực** nhập, xuất. Mẫu in của phòng có cả hai cột |
| entry_unit_id, entry_qty, entry_factor | BIGINT NULL khóa ngoài, DECIMAL(18,3) NULL, DECIMAL(18,6) mặc định 1 | **Đơn vị giao dịch**: người lập gõ theo đơn vị trên chứng từ (cuộn, thùng, tấn), số lượng theo đơn vị đó, và 1 đơn vị đó bằng bao nhiêu đơn vị tồn. Hệ thống tính `qty = entry_qty × entry_factor` và chia giá theo cùng hệ số. Để trống là gõ thẳng theo đơn vị tồn |
| vat_rate | DECIMAL(5,2) NULL | Thuế suất VAT của dòng nhập, **chỉ để hiện giá đã gồm VAT** cho người quen nhìn số đó; không vào giá vốn |
| sale_amount | DECIMAL(18,2) NULL | Thành tiền **bán** trên phiếu xuất bán nội bộ (đi với `sale_price`) |
| expense_amount | DECIMAL(18,2) NULL | Chỉ dòng *điều chỉnh giá trị*: phần chênh lệch **đưa thẳng vào chi phí**, không vào giá trị tồn (mục 6.2) |
| ref_line_id | BIGINT NULL, khóa ngoài tới chính bảng này | **Dòng phiếu gốc** mà dòng này sửa hoặc trả: dòng nhập gốc của phiếu trả nhà cung cấp, của phiếu điều chỉnh giá trị |
| aged_from | DATE NULL | Chỉ phiếu *nhập tồn ban đầu*: ngày hàng thật sự về kho, để tính tuổi tồn đúng |
| reservation_id | BIGINT NULL | Dòng xuất này trừ vào phần giữ nào (phần K2). Đợt 1 chưa có bảng giữ hàng nên cột **chưa gắn khóa ngoài**; migration của K2 gắn |
| book_qty | DECIMAL(18,3) NULL | Chỉ phiếu điều chỉnh, **kiểm kê bản nhẹ** (12/12/2026): tồn sổ của dòng tồn tại ngày của phiếu. Khác `NULL` là **dòng đếm**. Máy tính lại mỗi lần lưu nháp, chốt lúc xác nhận ([06 mục 9](06-thiet-ke-phan-mem.md#9-kiểm-kê-bản-nhẹ-trên-phiếu-điều-chỉnh)) |
| counted_qty | DECIMAL(18,3) NULL | Chỉ dòng đếm: **số đếm** (không âm). `NULL` là chưa đếm. Dòng đếm có `qty = counted_qty - book_qty`, máy tính |
| note | VARCHAR(255) | |

- **Thương hiệu của hàng lấy từ đâu:** người lập phiếu nhập chọn trên từng dòng, đúng như cột *Tên thương hiệu* phòng đang gõ
  trên sheet nhập kho. Mã có thương hiệu riêng (nhãn, hộp in theo thương hiệu) thì hệ thống điền sẵn thương hiệu của mã. Vật tư
  dùng chung (vỏ chai, nắp) thì chọn thương hiệu được mua cho, hoặc để *dùng chung*. Các phiếu sau (xuất, chuyển) lấy hàng của
  thương hiệu nào thì trừ đúng dòng tồn của thương hiệu đó.
- Ba cột `to_*` của phiếu chuyển **luôn ghi giá trị đích thật**, kể cả khi bằng bên nguồn (màn điền sẵn bằng bên nguồn).
  `to_brand_id` trống nghĩa là chuyển **về dùng chung**; `to_lot_id` trống nghĩa là **về không lô**. Phiếu loại khác không dùng
  ba cột này.
- Một dòng của phiếu chuyển phải đổi ít nhất một trong bốn thứ: kho, thương hiệu, tình trạng, lô. Chủ hàng không đổi qua chuyển:
  hàng của khách thành của mình là xuất ở chủ cũ rồi nhập có giá ở chủ mới.
- *Nhập tạm chờ kiểm* là dòng nhập có tình trạng **chờ kiểm**; kiểm xong lập phiếu chuyển loại *Kiểm đạt* (sang thường)
  hoặc *Phát hiện lỗi* (sang lỗi). Dòng cũ không bị sửa.
- Mượn hàng giữa hai thương hiệu là phiếu chuyển loại *Chuyển thương hiệu*; trả lại là một phiếu ngược chiều.
- Dòng V, màu của bán thành phẩm là **tính chất của mã** (phần Sản phẩm), không ghi trên dòng phiếu.

### 4.6 `tab_stock_ledger` (mới): sổ kho

Mỗi lần tồn của một dòng tồn đổi là **một dòng**, không bao giờ sửa, không bao giờ xóa (không có đường API sửa, xóa).

| Cột | Kiểu | Nghĩa |
|---|---|---|
| doc_id | BIGINT, khóa ngoài | Phiếu sinh ra dòng này |
| doc_line_id | BIGINT, khóa ngoài | Dòng phiếu sinh ra dòng này |
| doc_type, reason_id | SMALLINT, BIGINT | Chép từ phiếu, để báo cáo không phải nối |
| doc_date | DATE | Chép từ phiếu |
| posted_at | DATETIME | Lúc xác nhận. **Thứ tự tính giá bình quân theo cột này và `id`** |
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id, lot_id | BIGINT NULL, khóa ngoài | |
| condition, owner_type | SMALLINT | |
| owner_id | BIGINT | |
| qty | DECIMAL(18,3) | **Có dấu**: dương là vào, âm là ra, 0 với dòng chỉ đổi giá trị |
| unit_cost | DECIMAL(18,4) | Giá của dòng này (để hiện; số đúng là `amount`) |
| amount | DECIMAL(18,2) | **Có dấu.** Là **số tiền thật** đã cộng vào hay trừ khỏi giá trị tồn, không phải `qty × unit_cost` tính lại. Cùng dấu với `qty`, trừ dòng chỉ đổi giá trị |
| is_transfer_leg | BOOL | Dòng là một nửa của phiếu chuyển |
| is_reversal | BOOL | Dòng thuộc phiếu hủy |

Một dòng phiếu nhập, xuất, điều chỉnh sinh **một** dòng sổ. Một dòng phiếu chuyển sinh **hai** dòng sổ: một dòng ra ở dòng tồn nguồn, một dòng vào ở dòng tồn đích, cùng số lượng, cùng số tiền.

### 4.7 `tab_stock_balance` (mới): tồn hiện tại

Mỗi dòng của bảng này là một **dòng tồn**. Dòng được tạo lần đầu khi có phát sinh và **giữ lại** cả khi tồn về 0.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id, lot_id | BIGINT NULL, khóa ngoài | |
| condition, owner_type | SMALLINT | |
| owner_id | BIGINT, mặc định 0 | |
| qty | DECIMAL(18,3) | Tồn hiện tại. **`CHECK (qty >= 0)`** |
| value | DECIMAL(18,2) | Giá trị tồn. `CHECK (value >= 0)` |
| avg_cost | DECIMAL(18,4) | `value ÷ qty` làm tròn, **chỉ để hiện**; phép tính dùng `value ÷ qty` chưa làm tròn. Khi `qty = 0` giữ giá của lần cuối |
| last_in_date, last_out_date | DATE NULL | Ngày lớn nhất của phiếu **nhập** và phiếu **xuất** đã ghi (không tính chuyển cùng kho, điều chỉnh, phiếu hủy) |
| brand_key | BIGINT, cột sinh | `COALESCE(brand_id, 0)` |
| lot_key | BIGINT, cột sinh | `COALESCE(lot_id, 0)` |

Unique `(company_id, warehouse_id, product_id, brand_key, condition, lot_key, owner_type, owner_id)`. Hai cột sinh có mặt vì
MySQL không chặn trùng khi khóa có `NULL` (cùng cách với bảng định mức của phần Sản phẩm, đã chạy thử trên MySQL 8 và SQLite).

Bảng này **dựng lại được từ sổ kho** bất kỳ lúc nào: cộng `qty` và `amount` theo dòng tồn. Có một script kiểm định kỳ so bảng tồn
với tổng của sổ; lệch là lỗi phần mềm.

Hàng của khách và của nơi gia công (`owner_type` 2, 3): theo dõi **số lượng**, giá và giá trị luôn bằng 0, không vào giá trị tồn
và không tính vào *tồn có thể sản xuất* của đơn không phải của chủ hàng đó.

### 4.8 `tab_stock_period` (mới): chốt sổ tháng

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| period | CHAR(6) | Tháng, dạng năm tháng `202612` |
| status | SMALLINT | `StockPeriodStatus`: 1 đang mở · 2 đã chốt |
| closed_at, closed_by | DATETIME NULL, BIGINT NULL | |
| reopened_at, reopened_by | DATETIME NULL, BIGINT NULL | |
| note | VARCHAR(255) | Vì sao mở lại |

Unique `(warehouse_id, period)`. **Chưa có dòng là tháng đang mở.**

| Luật | Nội dung |
|---|---|
| Theo từng kho | Muốn chốt cả tháng cho mọi kho thì chốt mọi kho trong một lần bấm |
| **Lần lượt** | Chốt tháng T của một kho chỉ được khi tháng T−1 của kho đó đã chốt (hoặc kho chưa có dòng sổ nào trước tháng T). Mở lại tháng T chỉ được khi tháng T+1 đang mở |
| Tác dụng | Phiếu có ngày rơi vào tháng đã chốt của kho xuất hoặc kho nhận thì không xác nhận được; phiếu điều chỉnh cho tháng đã chốt ghi vào tháng đang mở |
| Nhật ký | Mỗi lần chốt, mở lại đều ghi nhật ký hành động |

### 4.9 `tab_stock_level` (mới): mức tối thiểu và lượng đặt tối thiểu

| Cột | Kiểu | Nghĩa |
|---|---|---|
| warehouse_id | BIGINT, khóa ngoài | |
| product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | Bản chép mã |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu. `NULL` là mức chung cho mọi thương hiệu của mã ở kho đó |
| min_qty | DECIMAL(18,3) | Mức tồn tối thiểu |
| moq | DECIMAL(18,3) | Lượng đặt tối thiểu mỗi lần |
| supplier_id | BIGINT NULL, khóa ngoài | Nhà cung cấp phụ trách |
| note | VARCHAR(255) | |
| brand_key | BIGINT, cột sinh | `COALESCE(brand_id, 0)` |

Unique `(warehouse_id, product_id, brand_key)`. Sheet THÔNG TIN đang khai theo *mã + kho* kèm tên thương hiệu; cả hai cách khai
đều ghi được. Có dòng theo thương hiệu thì dùng dòng đó, không có thì dùng dòng chung.

### 4.10 `tab_stock_reservation` (mới, phần K2): giữ hàng cho đơn

Giữ hàng **không làm đổi tồn**; nó chỉ làm giảm *tồn có thể sản xuất*. Là cột *xuất tạm*, *đơn chờ xuất* trên các sổ đang dùng.

| Cột | Kiểu | Nghĩa |
|---|---|---|
| source_type, source_id, source_line_id | SMALLINT, BIGINT, BIGINT | Giữ cho dòng nào của đơn nào |
| source_code | VARCHAR(50) | Số đơn, chép để đọc |
| company_id, warehouse_id, product_id | BIGINT, khóa ngoài | |
| product_code | VARCHAR(50) | |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu **sở hữu tồn** sẽ xuất, tức thương hiệu của đơn |
| owner_type, owner_id | SMALLINT, BIGINT | Mặc định của mình |
| qty_reserved | DECIMAL(18,3) | Lượng cần của cả dòng đơn |
| qty_issued | DECIMAL(18,3), mặc định 0 | Lượng đã xuất thật, cộng dồn từ các dòng phiếu xuất trỏ về đây |
| status | SMALLINT | `ReservationStatus`: 1 đang giữ · 2 đã đóng · 3 đã hủy |
| is_paused | BOOL | Đơn tạm ngưng: vẫn giữ hàng, báo cáo đánh dấu riêng |
| note | VARCHAR(255) | |

Unique `(source_type, source_id, source_line_id, product_id)`: duyệt lại một đơn không sinh dòng giữ thứ hai.

| Luật | Nội dung |
|---|---|
| Còn giữ | `lớn hơn(0, qty_reserved − qty_issued)` của các dòng *đang giữ*. Không bao giờ âm |
| **Tồn có thể sản xuất** của *công ty, kho, mã, thương hiệu* | Tổng tồn tình trạng *thường* của mọi lô, trừ tổng *còn giữ*. Hàng *chờ kiểm*, *lỗi*, *thu hồi* không tính. Lô đã hết hạn vẫn tính nhưng hiện cảnh báo riêng |
| Giữ đúng thương hiệu | Hàng ở thương hiệu khác hoặc ở *dùng chung* muốn dùng cho đơn thì chuyển thương hiệu trước (đúng việc mượn hàng) |
| Giữ vượt tồn | **Được phép** (đơn duyệt trước khi hàng về): phần vượt hiện là *còn thiếu*. Chỉ phiếu xuất mới bị chặn bởi tồn |
| Đơn đổi số lượng | Cập nhật `qty_reserved` theo lượng mới; không cho nhỏ hơn `qty_issued` |
| Đơn hoàn tất | Dòng giữ chuyển *đã đóng*, dù xuất chưa đủ; phần dư thôi bị giữ |
| Đơn hủy | Dòng giữ chuyển *đã hủy*; phần đã xuất không hoàn |
| Phiếu xuất bị hủy | Trừ lại `qty_issued`; dòng giữ đang *đã đóng* vì xuất đủ thì quay về *đang giữ* |

### 4.11 `tab_stock_loss_policy` (mới, phần K3): hao hụt cho phép

| Cột | Kiểu | Nghĩa |
|---|---|---|
| supplier_id | BIGINT NULL, khóa ngoài | Nơi gia công. `NULL` là mọi nơi |
| brand_id | BIGINT NULL, khóa ngoài | Thương hiệu. `NULL` là mọi thương hiệu |
| item_group_id | BIGINT NULL, khóa ngoài | Phân loại vật tư. `NULL` là mọi phân loại |
| loss_pct | DECIMAL(5,2) NULL | % hao hụt cho phép |
| by_actual | BOOL | Tính theo thực tế, không có con số cố định |
| valid_from | DATE NULL | Áp dụng từ ngày. `NULL` là từ đầu |
| note | VARCHAR(255) | |

| Luật | Nội dung |
|---|---|
| Chọn dòng | Trong các dòng có `valid_from` không sau ngày đang xét: lấy dòng **khớp nhiều chiều nhất**; bằng nhau thì ưu tiên theo thứ tự nơi gia công, thương hiệu, phân loại; vẫn bằng thì lấy `valid_from` mới nhất. Không dòng nào khớp: 0 |
| Dùng để | Làm **mức lệch cho phép** khi đối chiếu (mục 4.12) và làm mức so sánh của báo cáo hao hụt KB10 |
| Nối vào định mức | Dòng định mức để trống hao hụt hiện tính là 0. Tới phần K3, hàm tính vật tư theo định mức nhận thêm thương hiệu của đơn và tra bảng này theo nơi làm của bản định mức, thương hiệu, phân loại của thành phần |

### 4.12 `tab_stock_recon` và `tab_stock_recon_line` (mới, phần K3): đối chiếu và kiểm kê

Một khuôn cho hai việc: đối chiếu tồn hằng tháng với nơi gia công, và kiểm kê. So ở mức **kho + mã + tình trạng** (gộp mọi
thương hiệu, lô, công ty), vì số nơi gia công gửi không tách tới mức đó.

`tab_stock_recon`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| code | VARCHAR(30), unique | Số đối chiếu |
| recon_type | SMALLINT | `StockReconType`: 1 đối chiếu với nơi gia công · 2 kiểm kê |
| status | SMALLINT | `StockReconStatus`: 1 nháp · 2 đã chốt |
| warehouse_id | BIGINT, khóa ngoài | |
| partner_id | BIGINT NULL, khóa ngoài | Nơi gia công |
| period_from, as_of_date | DATE NULL, DATE | So giao dịch từ ngày, và tồn tại ngày |
| round_no | SMALLINT, mặc định 1 | Lần gửi thứ mấy của bên kia cho cùng kỳ |
| signed_date | DATE NULL | Ngày hai bên ký biên bản xác nhận tồn |
| note | VARCHAR(500) | |

`tab_stock_recon_line`:

| Cột | Kiểu | Nghĩa |
|---|---|---|
| recon_id | BIGINT, khóa ngoài, xóa theo đầu | |
| product_id | BIGINT NULL, khóa ngoài | Mã của mình. `NULL` khi mã bên kia gửi chưa đổi được |
| product_code | VARCHAR(50) | Bản chép mã |
| partner_item_code, partner_item_name | VARCHAR(100), VARCHAR(255) | Mã và tên bên nơi gia công gửi |
| partner_unit, partner_raw_qty | VARCHAR(25), DECIMAL(18,3) NULL | Đơn vị và số tồn gốc bên kia ghi |
| conversion_factor | DECIMAL(18,6), mặc định 1 | Hệ số đổi sang đơn vị tồn của mình, lấy từ cặp mã nhà cung cấp |
| condition | SMALLINT, mặc định 1 | |
| partner_qty | DECIMAL(18,3) NULL | Tồn bên kia báo đã đổi về đơn vị của mình, hoặc số đếm được |
| system_qty | DECIMAL(18,3) | Tồn theo sổ tại `as_of_date`. Tính khi lập, **tính lại khi bấm làm mới và khi chốt** |
| diff_qty | DECIMAL(18,3), cột sinh | `partner_qty − system_qty` |
| partner_in_qty, partner_out_qty | DECIMAL(18,3) NULL | Nhập, xuất trong kỳ theo bên kia |
| system_in_qty, system_out_qty | DECIMAL(18,3) NULL | Nhập, xuất trong kỳ theo sổ |
| allowed_qty | DECIMAL(18,3) NULL | Mức lệch cho phép theo chính sách hao hụt, tính cùng lúc với `system_qty` |
| result | SMALLINT | `StockReconResult`: 0 chưa xét · 1 khớp · 2 lệch trong mức lệch cho phép · 3 lệch phải xử lý · 4 đã xử lý |
| cause, resolution | VARCHAR(255) | Nguyên nhân, hướng xử lý |

| Luật | Nội dung |
|---|---|
| Chốt | Tính lại `system_qty`; số đổi so với lúc lập thì báo để người chốt xem lại trước khi chốt. Chốt xong các dòng khóa |
| Điều chỉnh sổ | Chốt **không tự sinh phiếu**. Từ một dòng lệch bấm *Lập phiếu điều chỉnh*: hệ thống mở phiếu điều chỉnh **nháp**, chứng từ gốc là đối chiếu này, `doc_date` là `as_of_date`, có sẵn các dòng tồn của mã đó (từng công ty, thương hiệu, lô) kèm tồn hiện có để người lập **chia chênh lệch vào đúng dòng tồn**. Một đối chiếu có nhiều phiếu điều chỉnh được (mỗi công ty một phiếu) |
| Mở lại | Đối chiếu đã chốt mở lại được khi tháng đó của kho còn mở; phiếu điều chỉnh đã xác nhận không tự mất, muốn bỏ thì hủy |
| Chốt sổ tháng | Đối chiếu đã chốt là căn cứ để chốt sổ tháng của kho đó; hệ thống không tự khóa |

### 4.13 `tab_stock_doc_seq` (mới): bộ đếm số phiếu chính thức (không dùng từ 11/12/2026, xem cột `code` mục 4.4)

`company_id` · `doc_type` · `year` (năm của ngày phiếu) · `last_no` INT. Unique `(company_id, doc_type, year)`. Lúc xác nhận phiếu,
hàm xác nhận khóa dòng đếm, tăng một, ghi vào `doc_no`. Số đã cấp không cấp lại, kể cả khi phiếu bị hủy. Phiếu hủy cũng là một
phiếu đã xác nhận nên có số riêng.

### 4.14 Thủ kho nhận hàng theo ĐMH (bao-CR-810, migration `stock814`)

Phần máy chủ của [chức năng 03](../chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md) mục 6.1. Bốn cột thêm vào bảng có sẵn, hai bảng mới.

| Bảng | Cột | Nghĩa |
|---|---|---|
| `tab_warehouse` | `is_defect` BOOL, mặc định 0 | Kho lỗi: thủ kho được gán kho tổng hay kho anh em cùng kho tổng thì kho lỗi tính là kho mình |
| `tab_warehouse` | `alias` VARCHAR(255), mặc định rỗng | Tên gọi khác của kho, để tìm |
| `tab_po_delivery` | `created_source` SMALLINT, mặc định 1 | Bộ mã `DeliverySource`: 1 kế hoạch (thu mua lập, mọi lần giao cũ) · 2 ngoài kế hoạch (kho thêm) |
| `tab_stock_doc` | `po_sync_mode` SMALLINT, mặc định 0 | Bộ mã `PoSyncMode`: phiếu theo ĐMH thế nào (mục 5); phiếu cũ là 0, giữ luật cũ |
| `tab_stock_doc` | `transfer_kind` SMALLINT, mặc định 0 (migration `stock820`) | Bộ mã `TransferKind`: 0 chuyển thường · 1 ghi nhận nội bộ · 2 chuyển lỗi / hủy (plan phần kho ba cấp bản 0.5 mục 4.1); phiếu khác loại chuyển luôn 0 |

**`tab_warehouse_keeper` (mới): gán thủ kho.** `warehouse_id` (FK kho, xóa theo) · `user_id` (FK tài khoản, xóa theo) ·
`company_id` (FK công ty, trống là mọi công ty) · `note` VARCHAR(255) · bốn cột người tạo / sửa. Cột tính `company_key =
COALESCE(company_id, 0)` để unique `(warehouse_id, user_id, company_key)` chặn trùng cả khi công ty trống. Chỉ mục `user_id`. Gán
kho tổng là gồm mọi kho con. Xóa kho thì xóa tường minh các dòng gán trước (`before_delete_warehouse`).

**`tab_po_receipt_delta` (mới): phần chờ giữa ĐMH và sổ kho.** Một dòng là một phần chênh số nhận chưa ghi xong sang phía bên kia.
`direction` (`ReceiptDeltaDirection`: 1 ĐMH sang sổ kho · 2 sổ kho sang ĐMH) · `po_id` (FK đơn, xóa theo) · `po_item_id`,
`delivery_id`, `delivery_no`, `product_code`, `warehouse_code` (chép lại, không FK, để dòng còn đọc được khi lần giao bị xóa) ·
`receipt_date` DATE · `qty_delta` DECIMAL(18,3) có dấu, theo đơn vị ĐMH · `cause` (`ReceiptDeltaCause`: 1 lưu ĐMH · 2 nhập liệu ·
3 hoàn tác lô nhập liệu · 4 phần còn lại khi hủy phiếu tự sinh · 5 phiếu kho chưa ghi được vào ĐMH · 6 trước bật sổ) · `state`
(`ReceiptDeltaState`: 1 chờ · 2 xong · 3 bỏ qua) · `stock_doc_id` (FK phiếu, trống khi phiếu bị xóa) · `error` VARCHAR(500) lỗi
lần chạy gần nhất · `note` VARCHAR(255) lý do bỏ qua · bốn cột người tạo / sửa. Chỉ mục `(po_id, state)`, `(delivery_id, state)`.

## 5. Bộ mã

| Bộ mã | Giá trị |
|---|---|
| `WarehouseType` | 0 chưa phân loại · 1 kho công ty · 2 kho tại nơi gia công · 3 kho thương mại · 4 kho trung chuyển (không có thật, dùng để ghi hàng đang đi đường, ở cảng). Kho tổng không phải một loại riêng: là cờ `is_group` |
| `StockDocType` | 1 nhập · 2 xuất · 3 chuyển · 4 điều chỉnh |
| `StockDocStatus` | 1 nháp · 2 đã xác nhận · 3 đã hủy |
| `StockCondition` (khai ở phần Sản phẩm, thêm số 4) | 1 thường (dùng được) · 2 lỗi · 3 thu hồi (ruột lấy lại từ hàng lỗi, chờ kiểm lại; phòng gọi là *đổ thu*) · 4 chờ kiểm (hàng mới về chưa kiểm). Cặp mã nhà cung cấp của phần Sản phẩm chỉ dùng 1, 2, 3 |
| `StockOwner` | 1 của mình · 2 của khách · 3 của nơi gia công |
| `StockSourceType` | 0 không có · 1 đơn mua hàng (dòng trỏ lần giao) · 2 yêu cầu sản xuất · 3 đợt giao thành phẩm của đơn · 4 lệnh phối · 5 sự cố · 6 đối chiếu, kiểm kê · 7 phiếu kho khác |
| `StockReportGroup` | 1 đầu kỳ · 2 nhập · 3 xuất · 4 chuyển kho · 5 điều chỉnh |
| `StockPeriodStatus` | 1 đang mở · 2 đã chốt |
| `ReservationStatus` | 1 đang giữ · 2 đã đóng · 3 đã hủy |
| `StockReconType` | 1 đối chiếu với nơi gia công · 2 kiểm kê |
| `StockReconStatus` | 1 nháp · 2 đã chốt |
| `StockReconResult` | 0 chưa xét · 1 khớp · 2 lệch trong mức lệch cho phép · 3 lệch phải xử lý · 4 đã xử lý |
| `DeliverySource` (bao-CR-810) | 1 kế hoạch · 2 ngoài kế hoạch |
| `PoSyncMode` (bao-CR-810) | 0 không theo ĐMH · 1 kho lập theo ĐMH ở màn phiếu kho · 2 thủ kho ghi lần nhận · 3 từ ĐMH (tự sinh, không đụng ngược ĐMH) |
| `ReceiptDeltaDirection`, `ReceiptDeltaCause`, `ReceiptDeltaState` (bao-CR-810) | Xem mục 4.14 |
| `ReceiptState` (bao-CR-810, máy tính, không lưu) | 1 chờ nhận · 2 nhận một phần · 3 đã nhận đủ: tình trạng nhận của ĐMH ở danh sách màn thủ kho |

Ba nhóm tồn trên các sổ đang dùng ứng với: *thực tế* = tình trạng thường; *lỗi* = tình trạng lỗi và thu hồi; *tạm* tách làm hai
thứ khác nhau: **nhập tạm** = tình trạng chờ kiểm, **xuất tạm** (đang giữ) = bảng giữ hàng.

## 6. Quy tắc xác nhận phiếu (một hàm, mọi nơi cùng gọi)

Mọi đường làm tồn đổi (bấm *Xác nhận* trên màn, phiếu sinh từ đơn, phiếu điều chỉnh từ đối chiếu, phiếu hủy, script nạp đầu kỳ)
đều gọi **một hàm** `post_stock_doc`. Không nơi nào khác được ghi vào sổ kho và bảng tồn.

### 6.1 Các bước, trong một giao dịch

Thứ tự dưới đây là bắt buộc: trên MySQL, lệnh đọc thường trong một giao dịch nhìn theo ảnh chụp lấy lúc **lệnh đọc thường đầu
tiên**; nếu đọc trước rồi mới khóa thì không thấy phiếu vừa ghi xong của người khác.

| Bước | Việc |
|---|---|
| 1 | **Giành phiếu**: `UPDATE tab_stock_doc SET status = 2 ... WHERE id = ? AND status = 1`, kiểm đúng một dòng đổi. Hai người bấm xác nhận cùng một phiếu thì người sau dừng ở đây |
| 2 | Liệt kê mọi dòng tồn mà phiếu đụng tới (dòng của phiếu chuyển đụng hai dòng tồn), **xếp theo một thứ tự cố định**. Dòng tồn nào chưa có thì chèn mới với số 0 trong một điểm lưu tạm; đụng khóa duy nhất thì bỏ qua (theo khuôn đang dùng ở sổ cũ). Rồi khóa các dòng tồn bằng lệnh đọc có khóa. Chưa có lệnh đọc thường nào trước bước này |
| 3 | Kiểm phiếu theo mục 7 (lúc này mới đọc). Sai thì hủy cả giao dịch |
| 4 | Với từng dòng phiếu theo `line_no`: tính số lượng và tiền theo mục 6.2 **bằng số thập phân trong mã Python** (không viết phép cộng trừ bằng SQL, vì SQLite của bộ kiểm lưu số thực), kiểm tồn không âm, thêm dòng sổ, gán số mới cho dòng tồn |
| 5 | Kiểm **tồn theo ngày**: với mỗi dòng tồn bị giảm, cộng dồn sổ theo ngày của phiếu từ `doc_date` tới ngày lớn nhất có dòng sổ; **số dư nhỏ nhất** trong khoảng đó không được âm. Chặn việc ghi lùi một phiếu xuất làm tồn âm ở các ngày giữa |
| 6 | Dòng xuất có `reservation_id`: cộng `qty_issued` của dòng giữ; đủ thì chuyển *đã đóng* |
| 7 | Ghi `posted_at`, `posted_by`; ghi nhật ký |

Ràng buộc `CHECK` trên bảng tồn là **lưới cuối**: service đã kiểm ở bước 4 và trả câu báo nêu rõ mã, kho, thương hiệu, tồn hiện
có, lượng cần. Nếu ràng buộc vẫn nổ thì bắt **cả hai loại lỗi** (MySQL và SQLite báo hai loại khác nhau) và trả cùng câu báo.

### 6.2 Số tiền của từng dòng sổ

Mỗi dòng sổ hoặc làm một dòng tồn **tăng** (gọi là *dòng nhập*), hoặc làm nó **giảm** (*dòng xuất*). Phiếu điều
chuyển có cả hai: giảm ở bên giao, tăng ở bên nhận.

| Trường hợp | Số tiền `amount` của dòng sổ |
|---|---|
| **Dòng nhập** của phiếu nhập | `qty × unit_cost` người lập nhập, **cộng phần chi phí kèm lần nhập được chia cho dòng đó** khi phiếu bật cộng vào giá vốn. Chia theo tỷ lệ giá trị của từng dòng (tổng giá trị bằng 0 thì chia theo số lượng); dòng cuối nhận phần lẻ do làm tròn; dòng giá 0 theo loại nhập xuất và hàng không phải của mình không nhận phần chia. Loại nhập xuất có cờ giá 0 thì 0; hàng không phải của mình thì 0 |
| **Dòng xuất, mọi loại phiếu** (xuất, bên giao của phiếu chuyển, điều chỉnh giảm, phiếu hủy của một phiếu nhập) | `làm tròn(qty × giá trị hiện có ÷ tồn hiện có, 2)`, **không vượt giá trị hiện có**. Phần này **đưa tồn về 0** thì lấy **toàn bộ** giá trị hiện có, để không sót và không âm số lẻ |
| Bên nhận của phiếu chuyển | Đúng bằng số tiền của bên giao. Hàng chuyển đi **giữ nguyên giá trị**. **Kể cả phiếu hủy của phiếu chuyển**: bên nhận lại lấy đúng số vừa trừ ra ở bên giao lại (theo bình quân hiện có), không lấy số tiền gốc, để tổng giá trị không đổi khi hàng chỉ dời chỗ (rà 11/12/2026) |
| Điều chỉnh tăng | `qty × unit_cost` nếu có nhập giá; trống thì theo giá bình quân hiện có của dòng tồn; dòng tồn chưa từng có hàng thì 0 kèm cảnh báo |
| Điều chỉnh chỉ đổi giá trị (`qty = 0`) | Dùng khi **giá nhập bị sửa sau** (hóa đơn về khác giá đã nhập). Người lập trỏ dòng nhập gốc và gõ tổng chênh lệch. Hệ thống chia hai phần: phần ứng với hàng **còn tồn** cộng vào giá trị tồn (`amount`), phần ứng với hàng **đã xuất** đưa thẳng vào chi phí (`expense_amount`, không vào sổ). Tỷ lệ còn tồn = tồn hiện có của dòng tồn ÷ số lượng của dòng nhập gốc, không quá 1. Hàng không phải của mình thì không điều chỉnh giá trị. Giá trị sau điều chỉnh không được âm |
| Xuất trả nhà cung cấp (dòng có `ref_line_id`) | Lấy theo **giá của dòng nhập gốc**, không theo bình quân hiện có; không vượt giá trị hiện có của dòng tồn. Dòng gốc (cả ở phiếu điều chỉnh giá trị) phải là dòng của một **phiếu nhập đã xác nhận, chưa hủy, cùng công ty, cùng mã**; sai thì chặn |
| Nhập theo đơn vị giao dịch có giá một đơn vị giao dịch | Tiền = số lượng giao dịch × giá một đơn vị giao dịch, giữ ở `amount` lúc lưu; không nhân lại từ đơn giá đã làm tròn 4 số lẻ (10.000 thùng × 50.000 = 500.000.000 đúng, không phải 499.999.992) |
| Phiếu hủy của điều chỉnh giá trị khi hàng đã hết | Không còn chỗ trong giá trị tồn: cả phần đảo đưa sang chi phí (`expense_amount` âm), sổ kho không có dòng tiền |
| **Dòng nhập của phiếu hủy** (hủy một phiếu xuất, hủy một phiếu điều chỉnh giảm) | Đúng số tiền của dòng sổ gốc. Phiếu chuyển theo dòng *Bên nhận của phiếu chuyển* ở trên |

- `unit_cost` của dòng sổ = `amount ÷ qty`, làm tròn 4 số lẻ, để hiện.
- Giá bình quân được **tính lại sau mỗi lần xác nhận, theo thứ tự xác nhận**, không theo ngày của phiếu. Ghi lùi ngày một phiếu **không** tính lại giá
  của các phiếu đã ghi sau nó. Hệ quả: giá trị tồn **hiện tại** luôn đúng; giá trị đầu kỳ, cuối kỳ của báo cáo theo ngày
  (KB03) có thể lệch khi một phiếu được ghi lùi vượt qua một lần nhập khác giá. Hạn chế bằng chốt sổ tháng hằng tháng và cảnh báo
  khi ghi lùi (luật 19).
- Giá nhập **thành phẩm** và **bán thành phẩm sau phối**: do phần giá vốn của đơn cấp khi phần đó có; trước đó người lập nhập
  tay, để trống thì nhập giá 0 kèm cảnh báo và bổ sung sau bằng phiếu *điều chỉnh giá trị*.
- Tiền làm tròn 2 số lẻ, số lượng 3 số lẻ. Đơn vị có `must_be_whole` thì số lượng trên dòng phải là số nguyên.

### 6.3 Ví dụ kiểm (dùng làm số mong đợi của bài kiểm)

Kho tại nơi gia công Hà Long, thương hiệu IDA, mã `CHT9001` (giả), tình trạng thường, không lô.

| # | Phiếu | Số lượng | Số tiền của dòng sổ | Tồn sau | Giá trị sau | Bình quân sau |
|---|---|---|---|---|---|---|
| 1 | Nhập mua, giá 2.000 | +1.000 | +2.000.000 | 1.000 | 2.000.000 | 2.000 |
| 2 | Nhập mua, giá 2.300 | +500 | +1.150.000 | 1.500 | 3.150.000 | 2.100 |
| 3 | Xuất sản xuất theo đơn | −802 | −1.684.200 | 698 | 1.465.800 | 2.100 |
| 4 | Chuyển *Phát hiện lỗi* 10 cái | −10 (thường) | −21.000 | 688 | 1.444.800 | 2.100 |
| | | +10 (lỗi) | +21.000 | lỗi: 10 | lỗi: 21.000 | 2.100 |
| 5 | Nhập mua, giá 2.500 | +312 | +780.000 | 1.000 | 2.224.800 | 2.224,8 |
| 6 | Phiếu hủy của phiếu 3 (dòng nhập, giữ số tiền gốc) | +802 | +1.684.200 | 1.802 | 3.909.000 | 2.169,2564 |
| 7 | Phiếu hủy của phiếu 2 (dòng xuất, theo bình quân hiện có) | −500 | −1.084.628,19 | 1.302 | 2.824.371,81 | 2.169,2564 |
| 8 | Xuất 2.000 | | | **bị chặn**: tồn 1.302, cần 2.000 | | |
| 9 | Xuất hết 1.302 (lần xuất đưa tồn về 0) | −1.302 | −2.824.371,81 | 0 | 0 | giữ 2.169,2564 |

Ca có chi phí kèm lần nhập: phiếu nhập 1.000 cái giá 2.000, chi phí vận chuyển 100.000, có cộng vào giá vốn. Dòng sổ ghi
+2.100.000; tồn 1.000 cái, giá trị 2.100.000, bình quân 2.100. Nếu không cộng: giá trị 2.000.000, 100.000 chỉ nằm trên phiếu để
báo cáo chi phí.

Ca sửa giá sau nhập: mua 1.000 cái giá 2.000, đã xuất 600, hóa đơn về ghi 2.100 (chênh 100.000). Còn tồn 400 trên 1.000 nên 40.000
cộng vào giá trị tồn (bình quân thành 2.100), 60.000 ghi là chi phí. Nếu đã xuất hết thì cả 100.000 là chi phí, sổ kho không đổi.

Ca đơn vị giao dịch: mua 20 cuộn nhãn, mỗi cuộn 5.000 cái, giá 1.500.000 một cuộn. Người lập gõ 20 cuộn, hệ số 5.000: tồn tăng
100.000 cái, giá 300 đồng một cái, giá trị 30.000.000.

Kiểm thêm một ca làm tròn: tồn 30.000 cái, giá trị 2.000.000 (bình quân 66,6667). Chuyển *Kiểm đạt* cả 30.000: dòng xuất
lấy toàn bộ 2.000.000 (không phải 30.000 × 66,6667 = 2.000.001), dòng tồn nguồn còn 0 cái, giá trị 0.

Ca ghi lùi phải bị chặn: đã ghi ngày 1 nhập 100, ngày 5 xuất 100, ngày 10 nhập 100. Ghi lùi một phiếu xuất 100 ngày 3: tồn hiện
tại và tồn tới ngày 3 đều không âm, nhưng số dư ngày 5 đến ngày 9 là −100, nên bước 5 của mục 6.1 chặn.

Giữ hàng: đơn 2.000 chai cần 2.000 `CHT9001`. Sau phiếu 2 tồn thường 1.500, giữ 2.000 thì *có thể sản xuất* là −500, hiện **còn
thiếu 500** (không chặn). Phiếu 3 xuất 802: tồn 698, còn giữ 1.198. Phiếu 6 hủy phiếu 3: `qty_issued` về 0, còn giữ lại 2.000.

### 6.4 Phiếu hủy

| Điểm | Luật |
|---|---|
| Cách lập | Từ một phiếu đã xác nhận bấm *Hủy phiếu*: hệ thống tạo phiếu mới cùng loại, `reverses_doc_id` trỏ phiếu gốc, **chép nguyên các dòng** (số lượng vẫn dương), **xác nhận ngay**; phiếu gốc chuyển *đã hủy* |
| Dòng sổ của phiếu hủy | Ngược dấu số lượng từng dòng sổ của phiếu gốc. Số tiền theo mục 6.2: dòng nhập giữ số tiền gốc, dòng xuất theo giá trị hiện có |
| Ngày | Mặc định là ngày hủy. Kỳ của phiếu gốc còn mở thì người hủy được chọn lấy ngày của phiếu gốc; bước kiểm tồn theo ngày vẫn áp dụng |
| Chặn | Hủy một phiếu nhập mà hàng đã xuất đi thì tồn sẽ âm: bị chặn như mọi phiếu khác. Phải xử lý phần đã xuất trước |
| Miễn luật | Phiếu hủy không bị kiểm *kho đang dùng*, *mã theo lô phải có lô*, *tổng nhập theo lần giao* (luật 3, 6, 12 ở mục 7) |
| Phần giữ hàng | Hủy phiếu xuất có trừ phần giữ thì trả lại `qty_issued` (mục 4.10) |
| Phiếu hủy có hủy được không | Không. Muốn làm lại thì lập phiếu mới |

### 6.5 Phiếu sinh ngầm từ đơn gia công (phần K2)

Chủ dự án chốt 11/12/2026: khi đã có **đơn hàng gia công** (thuê nơi gia công làm hàng), người dùng **làm việc trên màn đơn gia
công**; phiếu kho tương ứng do hệ thống **sinh và xác nhận ngầm**, người dùng không phải sang màn kho. Ở đợt 1 chưa có đơn gia công
trên ERP nên Điều phối lập tay phiếu loại *Xuất sản xuất theo đơn*.

Kho chỉ lấy **tầng trực tiếp** của bản định mức thành phẩm: ruột bán thành phẩm (khi ruột có mã và quản tồn) và vật tư bao bì.
Nguyên liệu của ruột **không** giữ và không xuất ở đây; chúng tiêu hao khi phối ruột (phần K4). Vì vậy hàm tính vật tư theo định
mức của phần Sản phẩm phải trả kèm **số tầng và mã cha** của từng dòng (đã ghi vào mục 11.6 của thiết kế Sản phẩm).

| Việc trên màn đơn gia công | Kho làm ngầm |
|---|---|
| Đơn được duyệt | Tính vật tư theo định mức cho từng dòng đơn; với mỗi thành phần **tầng trực tiếp**, do **bên mình lo**, có mã và có quản tồn: tạo hoặc cập nhật dòng giữ hàng ở kho của nơi làm, thương hiệu của đơn |
| Nhập một **đợt giao thành phẩm** (nhận thêm N thành phẩm) rồi bấm lưu | Trong **cùng một giao dịch** với việc lưu đợt giao: lập và xác nhận phiếu xuất loại *Xuất sản xuất theo đơn* và phiếu nhập loại *Nhập thành phẩm*, cả hai đánh dấu `is_auto`, chứng từ gốc là đợt giao đó. Màn đơn hiện ngay số hai phiếu vừa sinh, bấm vào thì mở xem |
| Lượng vật tư xuất của đợt | *Lượng vật tư tính cho **tổng** thành phẩm đã nhận tới đợt này* trừ *lượng đã xuất*. Tính như vậy để phần làm tròn lên không cộng dồn qua các đợt (802 chai cần 843 nhãn; nhận đủ 2.000 chai thì đợt sau xuất 2.100 − 843 = 1.257, không phải 1.258) |
| Thiếu hàng trong kho | Cả thao tác **không ghi gì** (đợt giao cũng chưa lưu); màn đơn báo rõ mã nào thiếu bao nhiêu, ở kho nào. Người dùng nhập hàng hoặc chuyển hàng tới rồi lưu lại |
| Mã theo lô | Hệ thống tự lấy lô **hết hạn trước** trong số lô còn hàng dùng được; màn đơn cho đổi lô trước khi lưu |
| Sửa số lượng của một đợt giao đã lưu | Hệ thống lập phiếu hủy cho bộ phiếu cũ rồi sinh bộ mới theo số mới, cũng ngầm |
| Xóa một đợt giao | Lập phiếu hủy cho bộ phiếu của đợt đó |
| Đơn đổi số lượng, hoàn tất, hủy | Cập nhật, đóng, hủy dòng giữ theo mục 4.10; phiếu đã xác nhận của các đợt đã giao không đụng |
| Thành phần do khách hoặc nơi gia công lo | Không giữ, không xuất từ tồn của mình |

Quyền: người dùng cần quyền của **màn đơn gia công**, không cần quyền xác nhận phiếu kho. Phiếu sinh ngầm ghi người thao tác là
người bấm lưu trên màn đơn. Mọi luật chặn của mục 7 (tồn không âm, tháng đã chốt, kho đang dùng) vẫn áp dụng; luật cảnh báo thì
hiện trên màn đơn trước khi lưu.

Phần Kho cấp cho phần đơn gia công **một hàm** `post_auto_docs(chứng từ gốc, danh sách phiếu cần sinh)`: lập, kiểm, xác nhận trong
giao dịch của bên gọi; trả số phiếu, hoặc danh sách thiếu hàng. Hàm này dùng lại đúng hàm xác nhận phiếu ở mục 6.1.

## 7. Luật kiểm khi ghi

Luật toàn vẹn thì **chặn**; luật nghiệp vụ còn hỏi thì **cảnh báo**.

| # | Luật | Chặn hay cảnh báo |
|---|---|---|
| 1 | Phiếu nháp lưu được khi mới có kho và các dòng có mã; **xác nhận** mới kiểm đủ | |
| 2 | Xác nhận: có công ty, kho, loại nhập xuất cùng loại phiếu, ít nhất một dòng | Chặn |
| 3 | Kho phải bật `uses_stock_ledger`, đang dùng, và **không phải kho tổng** | Chặn |
| 4 | Mã phải có quản tồn (không phải loại *phí, dịch vụ*, ô *Hàng tồn kho* đang bật) và có đơn vị tồn; `unit_id` của dòng trùng đơn vị tồn hiện tại của mã. Phiếu hủy được miễn. Đường ĐMH sang kho không bắt phần chênh của mã không quản tồn (bản rà tích hợp Sản phẩm - Kho N2, 16/12/2026). Để tồn không bị kẹt: màn Sản phẩm không cho tắt *Hàng tồn kho* hay đổi sang loại *phí, dịch vụ* khi mã còn tồn; màn Nhận hàng theo ĐMH ghi thẳng số nhận của mã không quản tồn vào lần giao, không lập phiếu (bản rà mã cùng ngày) | Chặn |
| 5 | Số lượng dương (trừ phiếu điều chỉnh); đơn vị số nguyên thì không có số lẻ | Chặn |
| 6 | Mã bật theo lô thì **dòng nhập** phải có lô; lô phải thuộc đúng mã | Chặn |
| 7 | Tồn không âm trên từng dòng tồn: hiện tại, và ở mọi ngày từ ngày của phiếu trở đi | Chặn |
| 8 | Ngày của phiếu không rơi vào tháng đã chốt sổ của kho xuất, kho nhận | Chặn |
| 9 | Ngày của phiếu không ở tương lai | Chặn |
| 10 | Dòng của phiếu chuyển đổi ít nhất một trong kho, thương hiệu, tình trạng, lô | Chặn |
| 11 | Loại nhập xuất có cờ cần chứng từ gốc thì phiếu phải có chứng từ gốc | Chặn |
| 12 | Với mỗi **lần giao** của đơn mua hàng: tổng số lượng các dòng phiếu loại *Nhập mua* đang hiệu lực (không tính phiếu đã hủy và phiếu hủy) trỏ về lần giao đó, trừ phần *Xuất trả nhà cung cấp* trỏ về nó, không vượt số đã nhận. Chỉ **chặn** khi đơn vị của dòng đơn mua hàng trùng đơn vị tồn; khác đơn vị thì cảnh báo. *Nhập hàng đổi* không tính vào tổng này | Chặn hoặc cảnh báo |
| 13 | Phiếu nhập không có giá, hoặc giá 0 mà loại nhập xuất không thuộc nhóm giá 0. Từ bao-CR-810 D19 giá phiếu nhập do máy điền (giá ĐMH, không theo ĐMH thì giá mua gần nhất, chưa có thì 0): chỉ cảnh báo dòng không theo ĐMH của mã chưa từng mua, câu *Mã ... chưa có giá: mã chưa từng mua và phiếu không theo ĐMH, giá trị tạm ghi 0*. Từ 24/12/2026 (A1 chốt phương án A): mã đã có giá bình quân ở công ty của phiếu (dòng tồn hàng của mình còn hàng) thì câu nêu thêm *giá bình quân hiện là ... đ, sửa đơn giá nếu cần*; người không có `stock_value.read` thấy câu không số. Giá nhập vẫn 0, không lấy giá bình quân (xem câu hỏi chờ kế toán ở mục 17) | Cảnh báo |
| 14 | Hàng đã quá hạn dùng, hoặc lô đã tắt cờ dùng được, mà vẫn xuất cho sản xuất | Cảnh báo |
| 15 | Xuất cho đơn nhiều hơn phần đang giữ của đơn đó | Cảnh báo |
| 16 | Xuất hàng thường làm *tồn có thể sản xuất* âm (ăn vào phần đang giữ cho đơn khác) | Cảnh báo |
| 17 | Nơi nhận của phiếu xuất sản xuất không nằm trong phạm vi hồ sơ pháp lý của mã thành phẩm | Cảnh báo (theo hàm kiểm pháp lý của phần Sản phẩm) |
| 18 | Xóa: chỉ xóa được phiếu nháp. Kho, mã, lô, loại nhập xuất, thương hiệu, đơn vị đã có dòng sổ thì không xóa được, chỉ ngưng dùng. Service kiểm, không trông vào khóa ngoài | Chặn |
| 19 | Ngày của phiếu sớm hơn ngày của dòng sổ cuối cùng của cùng dòng tồn (ghi lùi) | Cảnh báo: giá trị theo kỳ có thể lệch. **Chặn** khi ngày của phiếu sớm hơn hôm nay quá số ngày ở ô cấu hình `stock_backdate_days` (mặc định 7, 0 = không giới hạn), trừ người xác nhận có quyền chốt sổ kho `stock.approve`; phiếu hủy được miễn (chủ dự án chốt 12/12/2026) |
| 20 | Mã **đã có dòng sổ** thì không đổi được đơn vị tồn, cờ quản tồn; cờ theo lô chỉ bật thêm, không tắt. Luật này do phần Kho cài ở sự kiện lưu của bảng sản phẩm, vì đường cũ của Thu mua cũng sửa được đơn vị | Chặn |
| 21 | **Người xác nhận phải khác người lập** với: phiếu điều chỉnh, phiếu xuất loại *Xuất hủy*, việc hủy một phiếu, việc mở lại tháng đã chốt. Bật tắt được ở cấu hình | Chặn |
| 22 | Phiếu *Nhập mua nội bộ*: phải trỏ một phiếu *Xuất bán nội bộ* đã xác nhận có `counter_company_id` là công ty của phiếu nhập; số lượng từng mã bằng phiếu xuất; mỗi phiếu xuất chỉ được nhập một lần | Chặn |
| 23 | Phiếu chuyển **ra khỏi** kho trung chuyển phải trỏ phiếu đã chuyển vào; tổng nhận của một chuyến không vượt số đã gửi | Chặn |
| 24 | Xuất trả nhà cung cấp trỏ một lần giao: tổng trả không vượt tổng đã nhập của lần giao đó | Chặn |
| 25 | Mỗi kho + công ty chỉ có **một** phiếu *Nhập tồn ban đầu* đã xác nhận (muốn sửa thì hủy lập lại, hoặc lập phiếu điều chỉnh) | Chặn |
| 26 | Xuất loại cho tặng, mẫu thử mà thiếu người nhận; xuất hủy mà không đính kèm biên bản; kho của phiếu nhập khác kho ghi trên lần giao của đơn mua hàng (không cảnh báo khi kho của phiếu là **kho con** của kho ghi trên lần giao) | Cảnh báo |
| 27 | Phiếu chuyển thương hiệu mà mã là hàng in riêng cho một thương hiệu khác | Cảnh báo |
| 28 | Phiếu sinh ngầm (`is_auto`): không sửa, không xóa, không hủy trực tiếp; chỉ chứng từ gốc mới đổi được nó. Mỗi chứng từ gốc chỉ có **một bộ phiếu sinh ngầm đang hiệu lực** cho mỗi loại nhập xuất. Luật 21 (người xác nhận khác người lập) không áp cho phiếu sinh ngầm | Chặn |
| 29 | Dòng đếm của phiếu điều chỉnh (kiểm kê bản nhẹ) phải có số đếm; câu báo ghi số dòng và mã | Chặn |
| 30 | Một dòng tồn đã có dòng đếm trên phiếu thì không có thêm dòng nào khác cùng dòng tồn đó | Chặn |
| 31 | Lúc xác nhận phiếu đếm, tồn sổ ngày của phiếu khác số đã lưu (có phát sinh tới ngày đó ghi sau lần lưu): số đếm sẽ hút phát sinh đó vào chênh; câu báo nêu số dòng, mã, gợi ý lưu lại phiếu để lấy lại tồn sổ | Cảnh báo |
| 32 | Kiểu phiếu chuyển (`transfer_kind`, bao-CR-810 D15): ghi nhận nội bộ và chuyển lỗi / hủy chỉ giữa hai kho con cùng kho vật lý; ghi nhận nội bộ chỉ đi giữa các kho con không phải Lỗi / Hủy; phiếu chuyển vào hoặc ra khỏi Lỗi / Hủy cùng kho vật lý (hàng sửa xong đưa về dùng) phải là chuyển lỗi / hủy (máy xếp lúc lưu), có ghi lý do ở ô Ghi chú và không xóa được lý do sau khi xác nhận (bản rà vòng 4 N4-1, N4-4). Phiếu hủy được miễn | Chặn |
| 33 | Phiếu chuyển giữa hai kho con thuộc hai kho vật lý thường khác nhau phải đi qua *Đang vận chuyển* (kho đi là kho con của Kho cảng thì một bước; miễn phiếu hủy) | Chặn |
| 34 | Phiếu gửi tới kho của công ty khác (bán hàng nội bộ, cần hóa đơn), thủ kho kho đến gán cho công ty khác, kho đến thiếu ngăn Giữ hộ cho hàng giữ hộ. Miễn phiếu hủy | Cảnh báo |
| 35 | Kho đi là kho con **Hủy** thì chỉ phiếu xuất loại *Xuất hủy* hoặc phiếu điều chỉnh (miễn phiếu hủy) | Chặn |
| 36 | Phiếu xuất hủy chưa đính kèm biên bản tiêu hủy | Cảnh báo |
| 37 | Ô *Thực xuất* của hộp xác nhận: chỉ phiếu cho sửa, dòng phải thuộc phiếu, số hợp lệ | Chặn |
| 38 | Phiếu nhập mã đang **ngưng dùng** hoặc **tạm ngưng** ở màn Sản phẩm (bản rà tích hợp N2, 16/12/2026). Xuất, chuyển phần tồn còn lại không cảnh báo | Cảnh báo |
| 39 | Phiếu nhập, hoặc phiếu điều chỉnh có dòng tăng (không phải dòng đếm), lập vào kho con **Hủy**: hàng vào Hủy chỉ đi bằng phiếu chuyển dạng hủy (*Chuyển chờ hủy*, luật 32). Miễn: phiếu hủy, phiếu máy sinh, loại *Nhập tồn ban đầu*, dòng kiểm kê (plan 261216 mục 2.4, 16/12/2026) | Chặn |
| 40 | Phiếu xuất, chuyển, điều chỉnh lấy hàng ở ngăn khác ngăn đi của loại nhập xuất (phiếu nháp cũ lập trước khi máy suy ngăn, hoặc gọi thẳng API với một ngăn). Miễn phiếu hủy, phiếu máy sinh, kho cũ chưa xếp loại ngăn (plan 261219 ô chọn kho theo kho vật lý mục 6, 19/12/2026) | Cảnh báo |
| 41 | Một số seri ở hai dòng của phiếu; hoặc dòng vào (nhập, điều chỉnh tăng) có số đang *Trong kho* theo sổ seri. Không áp cho phiếu chuyển (`08-lo-han-dung-so-seri.md` mục 7.1) | Cảnh báo |
| 42 | Dòng ra, dòng chuyển có số seri không đúng chỗ theo sổ seri: chưa có, đã ra khỏi kho, ở kho vật lý khác, khác lô, thuộc pháp nhân khác | Cảnh báo |
| 43 | Hàng vào kho con **Giữ hộ** phải chọn chủ hàng (khách hoặc nơi gia công); hàng của người khác chỉ vào kho con Giữ hộ (*Đang vận chuyển* giữ chủ hàng của dòng). Miễn phiếu hủy. Trước 21/12/2026 mang số 31, trùng luật kiểm kê nên đổi số; luật mới lấy số kế tiếp sau số lớn nhất của bảng này, bài `test_so_luat_kho_khong_trung.py` canh | Chặn |
| 44 | Phiếu *Xuất bán nội bộ*, *Xuất bán cho nơi gia công* có dòng trống *Đơn giá bán*: câu báo nêu số dòng và mã, đọc rồi vẫn xác nhận được; phiếu in để trống giá dòng đó (đối chiếu vòng 2 mục C2, 25/12/2026). Miễn phiếu hủy | Cảnh báo |

## 8. Báo cáo, truy vấn và chỉ mục

Bảng dưới là bản tóm tắt. Bộ lọc, cột, cách tính của từng báo cáo và bảng *bộ lọc nào dùng chỉ mục nào* nằm ở
[02. Báo cáo, bộ lọc và chỉ mục](02-bao-cao-va-bo-loc.md).

| Mã | Báo cáo | Thay sheet | Đọc bảng | Phần |
|---|---|---|---|---|
| KB01 | Tồn hiện tại theo kho, thương hiệu, mã; cột thường, chờ kiểm, lỗi, thu hồi, đang giữ, có thể sản xuất, giá trị | TỒN KHO; 8.1 / 9.1 Tồn kho tổng | `tab_stock_balance`, `tab_stock_reservation` | K1 (cột giữ: K2) |
| KB02 | Sổ giao dịch: từng dòng sổ, tồn sau mỗi giao dịch. Xếp theo ngày của phiếu, rồi lúc xác nhận, rồi `id` | TỒN KHO THEO KỲ; GIAO DỊCH VTBB | `tab_stock_ledger` (tồn sau giao dịch tính bằng hàm cửa sổ theo dòng tồn) | K1 |
| KB03 | Xuất nhập tồn theo kỳ: đầu kỳ, nhập, xuất, chuyển kho, điều chỉnh, cuối kỳ; số lượng và giá trị. **Mặc định chỉ tính hàng dùng được**; chọn xem riêng hàng chờ kiểm, hàng lỗi, hoặc tất cả (không cộng lẫn các tình trạng). Phiếu *Nhập tồn ban đầu* có ngày trong kỳ hiện ở cột **đầu kỳ** của kỳ đó | XNT VTBB; báo cáo tháng, quý | `tab_stock_ledger` gom theo `doc_date` và nhóm báo cáo của loại nhập xuất | K1 |
| KB04 | Danh sách phiếu kho; lọc loại, loại nhập xuất, trạng thái, kho, nơi gia công, ngày, chứng từ gốc | NHẬP KHO, XUẤT KHO, 3. NXC THỰC TẾ | `tab_stock_doc` | K1 |
| KB05 | Tồn theo lô và hạn dùng; lô sắp hết hạn | 8 / 9 Tồn kho chi tiết; 4. TỒN KHO THỰC TẾ | `tab_stock_balance`, `tab_stock_lot` | K1 |
| KB06 | Cảnh báo tồn dưới mức tối thiểu và đề xuất đặt, tính ở mức **kho + mã**: `làm tròn lên((mức tối thiểu − tồn − đang đặt) ÷ lượng đặt tối thiểu) × lượng đặt tối thiểu`. *Đang đặt* = số chưa nhận của các dòng đơn mua hàng còn hiệu lực theo mã và mã kho (đơn mua hàng không có thương hiệu) | MIN MOQ; THÔNG TIN | `tab_stock_level`, `tab_stock_balance`, dòng đơn mua hàng | K1 |
| KB07 | Tuổi tồn và hàng chậm luân chuyển (số ngày từ lần nhập cuối, lần xuất cuối). Kèm cột **chi phí lưu kho ước tính** = giá trị tồn × tỷ lệ phần trăm mỗi tháng × số tháng đã nằm kho; tỷ lệ để ở cấu hình. Đây là số để nhìn hàng nào đang chôn vốn, **không** làm giảm giá trị tồn | Cột số ngày tồn; cột chi phí lưu kho của BC VTBB | `tab_stock_balance` | K1 |
| KB08 | Tồn tại nơi gia công theo thương hiệu | BC tồn kho tại NCC GC | `tab_stock_balance` nối `tab_warehouse` | K1 |
| KB09 | Đang giữ và còn thiếu theo đơn; đủ vật tư cho đơn hay chưa | Xuất tạm; đơn đang treo; duyệt đủ vật tư | `tab_stock_reservation`, `tab_stock_balance` | K2 |
| KB10 | Hao hụt: lượng và giá trị các dòng sổ có loại nhập xuất mang cờ hao hụt, chia cho **lượng xuất sản xuất** của cùng kho, thương hiệu, phân loại trong kỳ; so với mức cho phép | Tỷ lệ hao hụt | `tab_stock_ledger`, `tab_stock_loss_policy` | K3 |
| KB11 | Đối chiếu tồn với nơi gia công, so các lần gửi, lịch sử xử lý chênh lệch | ĐỐI CHIẾU NCC; ĐỐI CHIẾU CÁC LẦN; LỊCH SỬ ĐỐI CHIẾU; biên bản xác nhận tồn | `tab_stock_recon`, `tab_stock_recon_line` | K3 |
| KB12 | Lệch giữa phiếu nhập mua và đơn mua hàng: lần giao chưa có phiếu nhập; số lượng, giá khác nhau; **lần giao đã bị xóa** mà phiếu nhập vẫn còn | Không có | `tab_stock_doc_line` (theo `source_line_id`), bảng lần giao và dòng của đơn mua hàng | K1 |
| KB13 | Sổ tổng theo kho tổng: tổng của các kho con, hàng đang đi đường (tồn ở kho trung chuyển), và dòng kiểm *mọi phiếu chuyển vào bằng ra* | Không có | `tab_stock_balance`, `tab_warehouse`, `tab_stock_ledger` | K1 |
| KB14 | Bảng kê phiếu gửi kế toán: phiếu đã xác nhận theo công ty và khoảng ngày, kèm số phiếu chính thức, số hóa đơn, giá trị, tài khoản gợi ý. Xuất Excel để kế toán nhập phần mềm kế toán | Không có | `tab_stock_doc`, `tab_stock_doc_line`, `tab_stock_reason` | K1 |

Chỉ mục:

| Bảng | Chỉ mục | Phục vụ |
|---|---|---|
| `tab_stock_doc` | unique `(code)`, unique `(reverses_doc_id)`, `(warehouse_id, doc_date)`, `(status, doc_date)`, `(source_type, source_id)`, `(partner_id, doc_date)` | KB04; tìm phiếu của một chứng từ gốc |
| `tab_stock_doc_line` | `(doc_id, line_no)`, `(product_id)`, `(source_line_id)`, `(reservation_id)` | Đọc dòng của phiếu; luật 12 và KB12 |
| `tab_stock_ledger` | `(warehouse_id, product_id, doc_date, id)`, `(product_id, doc_date)`, `(doc_id)`, `(doc_date, warehouse_id)`, `(lot_id)` | KB02, KB03; tồn theo ngày; dòng sổ của một phiếu |
| `tab_stock_balance` | unique theo tám thông tin của dòng tồn (mục 4.7), `(product_id)`, `(warehouse_id, qty)` | KB01, KB05, KB08; tồn của một mã ở mọi kho |
| `tab_stock_lot` | unique `(product_id, lot_no, supplier_key)`, `(exp_date)` | Lô sắp hết hạn |
| `tab_stock_reservation` | unique `(source_type, source_id, source_line_id, product_id)`, `(warehouse_id, product_id, status)` | KB09; tính tồn có thể sản xuất |
| `tab_stock_period` | unique `(warehouse_id, period)` | |
| `tab_stock_level` | unique `(warehouse_id, product_id, brand_key)` | KB06 |
| `tab_stock_recon_line` | `(recon_id)`, `(product_id)` | KB11 |
| `tab_warehouse` | `(parent_id)` | Kho con của một kho tổng; KB13 |

Quy mô ước: vài chục kho; vật tư bao bì khoảng 4.000 dòng nhập xuất một năm, cộng nguyên liệu, bán thành phẩm và thành phẩm
ước dưới 30.000 dòng sổ một năm; bảng tồn dưới 20.000 dòng. Dữ liệu nhỏ: không phân vùng, không bảng tổng hợp theo kỳ; đầu kỳ
của báo cáo tính thẳng từ sổ. Mọi danh sách phân trang và xếp tại máy chủ theo luật chung.

## 9. Quyền, nhật ký, nhiều công ty

| Điểm | Thiết kế |
|---|---|
| Khóa quyền mới | Đợt 1 có ba khóa: `stock_doc` (phiếu kho: xem, tạo, sửa nháp, xóa nháp, **duyệt** = xác nhận, **hủy**, in, xuất) · `stock` (tồn, sổ kho, báo cáo: xem, xuất; **sửa** = danh mục loại nhập xuất, mức tối thiểu, lô; **duyệt** = chốt và mở lại sổ tháng) · `stock_value` (chỉ xem: thấy đơn giá, thành tiền, giá trị tồn). Đợt 3 thêm `stock_recon` (đối chiếu, kiểm kê). Vai trò mẫu ở [tệp 06 mục 4](06-thiet-ke-phan-mem.md) |
| Phạm vi dữ liệu | `stock_doc`: theo công ty và người lập. `stock`, `stock_value`: theo công ty (như khóa quyền tồn kho đang có). Thủ kho theo từng kho: chỉ ở màn nhận hàng theo ĐMH, qua bảng `tab_warehouse_keeper` (bao-CR-810, mục 4.14); tồn và phiếu kho chưa phân theo kho |
| Nơi phải khai khi thêm khóa quyền | Bảy sổ theo quy trình thêm khóa quyền của repo: danh sách khóa và nhãn, bảng phạm vi, bảng nối khóa với model, vai trò mẫu trong seed (prod tick tay), hai tệp kiểu và nhóm quyền của giao diện v2, danh mục hành động (xác nhận, hủy, chốt sổ tháng, chốt đối chiếu), bài kiểm canh. Thêm: danh sách model cho migration, tệp bộ mã và lệnh sinh bản TypeScript |
| Danh mục | Kho giữ khóa `warehouse` đang có. Loại nhập xuất, mức tối thiểu, chính sách hao hụt: người có quyền duyệt của `stock_doc` |
| Giá | Người không có `stock_value` chỉ thấy số lượng; cột giá bị che thì không cho xếp theo cột đó |
| Bước duyệt | Vai trò mẫu: **Điều phối** lập và sửa phiếu nháp; **Quản lý sản xuất** xác nhận, hủy, chốt sổ tháng (đúng cách phòng đang làm: Điều phối lập, Quản lý sản xuất duyệt). Không có trạng thái *chờ duyệt* riêng: phiếu nháp chính là phiếu chờ xác nhận. Luật 21 buộc người xác nhận khác người lập ở các việc nhạy cảm. Cần duyệt nhiều cấp thì dùng **máy duyệt cấu hình sẵn có** của hệ thống, không viết cứng |
| Nhật ký | Xác nhận, hủy, khóa và mở kỳ, chốt và mở lại đối chiếu đều ghi nhật ký hành động. Sổ kho tự nó đã là lịch sử |
| Nhiều công ty | Công ty nằm trong dòng tồn. Một kho vật lý giữ hàng của nhiều công ty được; mỗi phiếu một công ty |

## 10. Ảnh hưởng tới phần đang chạy

| Chỗ | Việc phải làm |
|---|---|
| Sổ cũ của Thu mua (`tab_inventory`, `tab_inventory_move`, `tab_goods_receipt`) | **Không đổi.** Các đường ghi qua đơn mua hàng giữ nguyên, kể cả với kho đã bật cờ sổ mới |
| Danh mục kho: mười cột mới | Khai ở mọi chỗ đang liệt kê cứng cột của kho: ba schema và danh sách cột lọc, cột CSV của bộ CRUD kho; sổ đăng ký xuất tệp; đường nhập danh mục kho từ Excel; cấu hình màn và kiểu dữ liệu kho ở giao diện v2. Cột mới đều có mặc định nên đường tạo, sửa và seed hiện có không hỏng |
| Phạm vi dữ liệu của kho | **Giữ mở** như hiện nay (ghi chú trong mã đang nhắc đổi khi thêm công ty: không đổi, vì kho nơi gia công không có công ty) |
| Ô chọn kho của yêu cầu mua hàng, đơn mua hàng, công cụ trợ lý AI | Ẩn kho loại *kho trung chuyển*; kho tại nơi gia công vẫn hiện (hàng mua giao thẳng tới nơi gia công) |
| Màn tồn và điều chỉnh tay của sổ cũ | Kho đã bật cờ: màn tồn của Thu mua thêm dòng chú *xem ở sổ kho sản xuất*; đường điều chỉnh tay của sổ cũ vẫn chạy trên sổ cũ, không đụng sổ mới |
| Khóa quyền | Khai ba khóa mới đủ các sổ (danh sách ở [tệp 06 mục 5](06-thiet-ke-phan-mem.md)), nếu không bài kiểm canh sẽ đỏ |
| Kiểm tham chiếu trước khi xóa | Thêm bảng mới vào các bộ đếm: danh mục chung (kho, **đơn vị**, **phân loại**), công ty, sản phẩm và nhà cung cấp (hai bộ này đang đếm theo chuỗi mã, bảng mới phải đếm theo id). Thương hiệu hàng hóa chưa có bộ đếm: phần Sản phẩm P1 lập, Kho khai thêm |
| Gộp công ty trùng | Khai các bảng mới có `company_id` vào danh sách bảng đặc biệt và danh sách cứng của hàm gộp; bảng tồn phải **cộng dồn** hai dòng trùng dòng tồn sau khi gộp |
| Tệp đính kèm loại `stock_doc` | Khai ở ba nơi: chính sách tệp theo loại đối tượng, hàm tìm bản ghi cha để xét quyền, danh sách loại riêng tư. Gắn ảnh sau khi phiếu đã xác nhận cần quyền sửa của `stock_doc` |
| Báo cáo thu mua và trang chủ đang cộng giá trị tồn của sổ cũ | **Không** cộng giá trị sổ mới vào. Kho đã bật cờ sổ mới thì **loại khỏi** tổng giá trị tồn của sổ cũ ở hai chỗ đó, vì sổ cũ ở các kho này chỉ tăng, không bao giờ giảm, để lâu sẽ phình sai |
| Trợ lý AI đọc tồn | Giữ công cụ cũ cho sổ cũ; công cụ đọc sổ mới thêm sau, khi phần K1 chạy |
| Phần Sản phẩm | Dùng các điểm bám ở mục 11.6 của thiết kế Sản phẩm. Ba thay đổi đã ghi sang đó: `StockCondition` thêm số 4; hàm tính vật tư theo định mức trả thêm số tầng và mã cha; hàm đổi mã nhà cung cấp trả thêm hệ số và đơn vị bên họ |

## 11. Ánh xạ từ sheet, khác với cách làm hiện tại, tồn ban đầu

| Cột trên sheet | Vào |
|---|---|
| Ngày nhập, ngày xuất | `tab_stock_doc.doc_date` |
| Số phiếu yêu cầu, số chứng từ | `tab_stock_doc.code` (số cũ ghi vào `note` khi nạp) |
| Phân loại | `reason_id` |
| Tên kho viết tắt, mã kho | `warehouse_id` |
| Kho xuất, kho nhập (sổ thành phẩm) | `warehouse_id`, `to_warehouse_id` |
| Tên thương hiệu | dòng: `brand_id` |
| Mã nội bộ | dòng: `product_id` |
| Lượng nhập, lượng xuất | dòng: `qty` |
| SL thùng, quy cách thùng | dòng: `pack_qty`, `pack_size` |
| Giá, thành tiền | dòng: `unit_cost`, `amount` |
| Số lô, ngày sản xuất, hạn sử dụng, số CAS, kết quả Lab | `tab_stock_lot` |
| Mã ĐMH, mã lệnh phối, mã sự cố | `source_type`, `source_id`, `source_code`; lần giao của đơn mua hàng ở `source_line_id` của dòng |
| Mã đơn bên phần mềm kế toán | `ext_order_code` |
| Mã đơn đặt hàng của Kinh doanh | `sales_order_code` |
| Đơn vị nhận hóa đơn | `company_id` |
| Số hóa đơn | `invoice_no` |
| Tên nhà cung cấp | `partner_id` |
| Tài xế, số xe, ghi chú trên phiếu gửi nhà cung cấp | `driver_name`, `vehicle_no`, `print_note` |
| Mã nối làm phiếu mua, đơn vị làm việc với nhà cung cấp, ghi chú khác | `note` |
| Hình ảnh phiếu | Tệp đính kèm của phiếu |
| Min, MOQ | `tab_stock_level` |
| % hao hụt theo nơi gia công | `tab_stock_loss_policy` |
| Tồn theo nơi gia công báo, giao dịch trong kỳ, lệch, kết luận | `tab_stock_recon_line` |

**Khác với cách làm hiện tại** (phòng cần xác nhận):

| Trên sheet | Trên hệ thống |
|---|---|
| Giá trị tồn vật tư bao bì lấy **trung bình cộng** giá các lần nhập | **Bình quân có tính tới số lượng** mỗi lần nhập (bình quân gia quyền), tính lại sau mỗi lần nhập |
| Hàng lỗi có kho riêng hoặc cột riêng | Là tình trạng của hàng trong cùng kho |
| *Nhập tạm* rồi sửa phân loại thành *Nhập mua* | Nhập ở tình trạng chờ kiểm, kiểm xong lập phiếu chuyển; không sửa dòng cũ |
| *Xuất tạm* là một loại xuất | Là giữ hàng, không làm đổi tồn |
| Sửa, xóa dòng trên sheet bất kỳ lúc nào | Phiếu đã xác nhận không sửa; hủy bằng phiếu hủy |
| Sổ có dòng tồn âm | Bị chặn |
| Lượng nhập kéo từ sheet kết quả thu mua theo ngày, mã, mã đơn | Lấy từ lần giao của đơn mua hàng trên ERP |
| Một sổ ghi chung nhiều công ty | Mỗi phiếu một công ty; **tồn tách theo công ty**. Hàng mua bằng hóa đơn của công ty A muốn dùng cho đơn của công ty B thì phải bán nội bộ trước |
| Giá nhập ghi **đã gồm VAT** | Giá vốn ghi **chưa VAT** (hàng tồn kho không tính thuế được khấu trừ); phiếu hiện thêm giá đã gồm VAT để dễ so |
| Điều phối lập, Quản lý sản xuất duyệt trên giấy | Điều phối lập phiếu nháp; Quản lý sản xuất bấm xác nhận trên hệ thống. Không có trạng thái *chờ duyệt* riêng |
| Xuất bán vật tư cho nơi gia công không trừ tồn trên sổ | Có trừ tồn |
| Phiếu có hai cột số lượng yêu cầu và thực xuất | Giữ đủ hai cột; tồn đổi theo số thực |
| Nhập chưa có giá thì chờ hóa đơn mới nhập | Cho nhập giá 0 kèm cảnh báo; hóa đơn về thì lập điều chỉnh giá trị |
| Số phiếu tự đánh trên sheet | Hệ thống cấp lúc tạo: tiền tố loại phiếu + id (`PN00031`) |

**Tồn ban đầu.** Không nạp lại lịch sử nhập xuất cũ. Mỗi kho chọn một **ngày chốt**; lập phiếu nhập loại *Nhập tồn ban đầu* cho
từng kho với số lượng, tình trạng (dùng được, lỗi), lô và đơn giá tại ngày đó. Phiếu tồn ban đầu đi qua đúng hàm xác nhận phiếu. Điều kiện
để bật tự sinh phiếu xuất theo đơn cho một kho: tồn ban đầu của kho đó đã được phòng xác nhận khớp.

## 12. Các phần và thứ tự làm

Mỗi phần đi đủ bốn cổng như phần Sản phẩm: viết kỹ, agent rà độc lập, chủ dự án duyệt, làm rồi rà theo nghiệm thu.

| # | Phần | Bảng | Cần trước | Thay được gì |
|---|---|---|---|---|
| K0 | Chạy thử thiết kế trên database thử: lược đồ, hàm xác nhận phiếu, các ví dụ ở mục 6.3, lưới `CHECK`, hai phiếu ghi cùng lúc (ca này chỉ thử được trên MySQL, SQLite bỏ qua khóa dòng) | (không) | Database thử của phần Sản phẩm | |
| K1 | Kho lõi: danh mục kho, loại nhập xuất, lô, phiếu, sổ, tồn, chốt sổ tháng, mức tối thiểu, tồn ban đầu; báo cáo KB01 đến KB08, KB12, KB13, KB14 | Bảng 1 đến 9 và 14 | **Không chờ phần Sản phẩm** (xem dưới bảng) | Sổ xuất nhập tồn vật tư bao bì (trừ xuất theo đơn) |
| K2 | Nối kho với đơn: giữ hàng, phiếu xuất và phiếu nhập thành phẩm sinh từ đơn; KB09 | Bảng 10 | K1; P4 của phần Sản phẩm (hàm tính vật tư theo định mức); yêu cầu sản xuất | Sheet xuất kho theo đơn, cột xuất tạm |
| K3 | Đối chiếu với nơi gia công, kiểm kê, hao hụt; KB10, KB11 | Bảng 11 đến 13 | K1; P5 của phần Sản phẩm (hàm đổi mã) | Các sheet đối chiếu, biên bản xác nhận tồn |
| K4 | Nguyên liệu, bán thành phẩm theo lô; **lệnh phối** (cần bảng riêng cho đầu lệnh, thiết kế khi tới phần này) | Bảng K1 và bảng lệnh phối | K1, K2 | Sổ xuất nhập tồn nguyên liệu, bán thành phẩm |
| K5 | Màn hình | (giao diện) | K1 | Viết riêng |

**Kho làm song song với phần Sản phẩm** (chủ dự án chốt 10/12/2026). Kho chỉ cần `id` và mã của sản phẩm, đã có sẵn. Bốn thứ
nhỏ thuộc P1 của phần Sản phẩm được xử lý như sau để K1 không phải chờ:

| Thứ Kho cần | Khi P1 chưa gộp | Khi P1 đã gộp |
|---|---|---|
| Bảng thương hiệu hàng hóa `tab_product_brand` | **Migration của Kho tạo bảng này nếu chưa có** (đúng cột như kế hoạch duoc-CR-809 mục 3.4: `code`, `name`, `order_dept_code`, `is_active`; thêm `default_company_id`: công ty mặc định của thương hiệu, để điền sẵn công ty trên phiếu). Lớp `ProductBrand` khai ở `backend/app/modules/product/model.py`, đúng chỗ phần Sản phẩm đã định. Màn và đường API thêm sửa thương hiệu do phần Sản phẩm làm; Kho chỉ nạp năm thương hiệu đang có trên sheet | Dùng chung; migration của phần Sản phẩm thấy bảng đã có thì bỏ qua bước tạo |
| Đơn vị tồn của mã | Tra danh mục đơn vị theo cột chữ `unit` đang có của mã. Mã chưa có đơn vị thì chưa lập phiếu được | Đổi sang đọc `stock_unit_id`; một hàm, một chỗ |
| Cờ quản tồn, cờ theo lô | Coi mọi mã đều quản tồn; lô **không bắt buộc** | Áp luật 4 và 6 của mục 7 đầy đủ |
| Bộ mã tình trạng hàng `StockCondition` | **Kho khai bộ mã này** (đủ bốn số) ở `backend/app/core/product_codes.py`, tên bộ mã `stock_condition`: đúng tệp và đúng tên phần Sản phẩm đã định | Phần Sản phẩm thêm năm bộ mã của mình vào cùng tệp, không khai lại bộ này |
| Đơn vị tính còn thiếu trong danh mục (Can, Lon, Bao, Xô, Chai, Gói, Pallet, Lô, M2) | Kho **không thêm**; vật tư bao bì chỉ dùng *Cái*, đã có | Phần Sản phẩm nạp bảng đơn vị chuẩn |

Ba việc phải báo cho người làm phần Sản phẩm: bảng thương hiệu và bộ mã tình trạng hàng do Kho tạo trước, đặt đúng tệp của kế
hoạch duoc-CR-809 (khi gộp nhánh sẽ thấy trùng, giữ một bản); bảng thương hiệu có thêm cột `default_company_id`; script của Kho
điền chữ đơn vị *Cái* cho mã vật tư đang trống, ghi qua ORM để bộ đồng bộ của phần Sản phẩm tự gắn đơn vị tồn. Chỉ **K2** (xuất theo
định mức) và **K3** (đổi mã của nơi gia công) mới thật sự chờ phần Sản phẩm.

## 13. Điều đã tự quyết và dữ liệu cần cung cấp

### 13.1 Điểm đã tự quyết

Không điểm nào dưới đây đổi mà phải sửa dòng tồn.

| # | Điểm | Quyết | Nếu đổi thì sửa |
|---|---|---|---|
| 1 | Thương hiệu thêm vào sổ cũ hay làm sổ riêng | **Sổ riêng**; sổ cũ của Thu mua giữ nguyên | Không đổi được rẻ; đây là quyết định nền (mục 13.3) |
| 2 | Hàng lỗi là kho riêng hay tình trạng | **Tình trạng** trong cùng kho; vẫn khai được kho lỗi như kho thường nếu phòng muốn | Dữ liệu danh mục kho |
| 3 | Nhập tạm chờ kiểm | Là tình trạng *chờ kiểm*; kiểm xong lập phiếu chuyển, không sửa dòng cũ | Dữ liệu (bỏ dùng tình trạng này) |
| 4 | Xuất tạm, giữ hàng cho đơn | Bảng giữ hàng riêng, không làm đổi tồn; giữ vượt tồn được phép | Một điều kiện trong hàm giữ hàng |
| 5 | Tồn có thể sản xuất | Tồn thường trừ phần đang giữ, theo đúng thương hiệu; hàng chờ kiểm **không** tính | Một dòng trong truy vấn |
| 6 | Giá nhập và chi phí kèm theo | Đơn giá **chưa VAT**, lấy sẵn từ đơn giá của dòng đơn mua hàng nhân tỷ giá. Chi phí vận chuyển, bốc xếp ghi riêng ở ô *chi phí kèm lần nhập*, **mặc định cộng vào giá vốn** (sheet nhập kho đang ghi giá đã gồm vận chuyển; ở vòng phỏng vấn 1 phòng lại trả lời chưa gồm, nên để người lập chọn) | Đổi mặc định của một ô |
| 7 | Cách tính giá xuất | Bình quân có tính tới số lượng, tính lại sau mỗi lần nhập, theo dòng tồn (nên mã theo lô có giá theo từng lô), theo thứ tự xác nhận | Hàm xác nhận phiếu |
| 8 | Tồn âm | Chặn hẳn, ở hiện tại và ở mọi ngày từ ngày của phiếu | Bỏ bước 5 của mục 6.1 nếu chỉ muốn chặn hiện tại |
| 9 | Ghi lùi ngày và giá trị theo kỳ | Cho ghi lùi trong tháng còn mở; không tính lại giá các phiếu sau; chấp nhận giá trị theo kỳ lệch, có cảnh báo | Thêm bước tính lại giá, hoặc cấm ghi lùi vượt qua một lần nhập |
| 10 | Chốt sổ tháng theo từng nơi hay cả tháng | Theo từng kho, lần lượt từng tháng; chốt cả tháng là chốt mọi kho | Không phải sửa |
| 11 | Chuyển hàng giữa hai công ty | Xuất bán nội bộ và nhập mua, hai phiếu; không dùng phiếu chuyển | Thêm loại nhập xuất |
| 12 | Mượn hàng giữa hai thương hiệu | Phiếu chuyển *Chuyển thương hiệu*, giữ nguyên giá trị; trả là phiếu ngược chiều | Thêm loại nhập xuất |
| 13 | Thành phẩm chiết khấu bằng hàng, hàng mẫu, cho tặng | Nhập giá 0 theo cờ của loại nhập xuất | Cờ trên loại nhập xuất |
| 14 | Hàng của khách, của nơi gia công | Có hai chiều *loại chủ hàng* và *chủ hàng cụ thể* trong dòng tồn; chỉ theo dõi số lượng, không có giá trị | Không phải sửa cách tách tồn; có danh mục khách hàng thì ghi id khách vào |
| 15 | Lượng xuất cho mỗi đợt giao thành phẩm | Theo **tổng thành phẩm thực nhận** nhân định mức trừ phần đã xuất; chỉ tầng trực tiếp của định mức | Tham số của bước sinh phiếu |
| 16 | Ai duyệt phiếu | Người có quyền *xác nhận*. Duyệt nhiều cấp dùng máy duyệt cấu hình sẵn có | Thêm bước, không đổi bảng |
| 17 | Xuất xử lý hàng lỗi trừ tồn nào | Trừ đúng tình trạng ghi trên dòng (lỗi); không tự trừ tồn thường | Không phải sửa |
| 18 | Hàng mua về kho sản xuất | Điều phối lập phiếu nhập từ đơn mua hàng, chọn thương hiệu; không tự sinh ngầm | Bật tự sinh khi đơn mua hàng có thương hiệu |
| 19 | Đối chiếu so ở mức nào | Kho + mã + tình trạng; chênh lệch do người lập phiếu điều chỉnh chia vào thương hiệu, lô | Thêm cột thương hiệu, lô vào dòng đối chiếu khi nơi gia công gửi được số tách |
| 20 | Hao hụt tính trên mẫu số nào | Lượng hao hụt chia lượng xuất sản xuất cùng kỳ | Một dòng trong truy vấn KB10 |
| 21 | Chuyển kho có theo dõi hàng đang đi | Hai phiếu chuyển qua kho trung chuyển *hàng đi đường*, phiếu nhận trỏ phiếu gửi | Không phải sửa bảng |
| 22 | Số phiếu | Tiền tố loại phiếu + id, cấp lúc tạo, giữ nguyên khi xác nhận (chốt 11/12/2026) | Đổi khuôn ở `assign_doc_code` |
| 23 | Đơn vị trên chứng từ khác đơn vị tồn | Người lập gõ theo đơn vị chứng từ kèm hệ số; hệ thống đổi về đơn vị tồn | Không phải sửa |
| 24 | Hao hụt trong mức dùng loại nào | Một phiếu xuất loại *Xuất hao hụt, đổ bỏ*, ghi khoản mục chi phí, in ra mẫu *đề nghị đưa vào chi phí*. Loại *Xuất đưa vào chi phí* dành cho hàng không phải hao hụt | Dữ liệu loại nhập xuất |
| 25 | Lượng đặt tối thiểu bằng 0 | Đề xuất đặt đúng phần thiếu | Công thức KB06 |
| 26 | Xuất theo đơn ở đợt 1 (chưa tự sinh) | Điều phối **lập tay** phiếu loại *Xuất sản xuất theo đơn*, như đang gõ sheet; đợt 2 hệ thống mới tự lập | Không phải sửa |
| 28 | Phiếu kho khi có đơn hàng gia công | Người dùng nhập trên màn đơn gia công; phiếu kho **sinh và xác nhận ngầm** trong cùng thao tác. Thiếu hàng thì màn đơn báo thiếu gì, không ghi gì cả | Đổi về *sinh nháp chờ xác nhận* bằng một ô cấu hình |
| 27 | In phiếu khi còn nháp | In được, có chữ *Nháp*; giá trên phiếu xuất, phiếu chuyển lúc đó là **giá tạm tính**. Bản gửi nơi gia công không in giá | Mẫu in |

Ba điểm thêm sau khi ướm vào dữ liệu thật ngày 11/12/2026 (chi tiết ở [07 mục 7](07-du-lieu-ban-dau-va-trien-khai.md)):

| # | Điểm | Đã chọn | Nếu đổi thì sửa gì |
|---|---|---|---|
| 29 | Kho *Dego Cần Thơ* đang có trên ERP và bốn kho theo loại hàng của phòng | Kho cũ thành kho tổng, bốn kho con mới bật sổ mới; đơn mua hàng vẫn ghi kho cũ, phiếu nhập chọn kho con | Dữ liệu danh mục kho |
| 30 | Tồn ban đầu không ghi công ty, không có giá | Công ty lấy theo thứ tự: dòng, thương hiệu, mặc định của tệp. Giá gợi ý từ giá mua gần nhất chưa VAT, không có thì giá 0 kèm cảnh báo | Script nạp tồn ban đầu |
| 31 | Mã đang trống đơn vị (94% số mã) | Điền đơn vị từ sheet khai báo vật tư của phòng bằng script, chỉ điền mã đang trống; không đoán đơn vị trong hàm tra | Một script chạy một lần |

### 13.2 Dữ liệu cần người cung cấp

| # | Dữ liệu | Ai | Thiếu thì |
|---|---|---|---|
| 1 | Danh mục kho đang dùng thật: mã, loại, thuộc nơi gia công nào, công ty nào | Điều phối, Kho | Không lập được phiếu cho kho đó |
| 2 | Tồn ban đầu từng kho tại ngày chốt: thương hiệu, mã, tình trạng, số lượng, lô, đơn giá | Điều phối, Kế toán | Kho đó chưa chạy được; không bật tự sinh phiếu xuất |
| 3 | Mức tối thiểu và lượng đặt tối thiểu theo kho + mã | Điều phối VTBB | Không có cảnh báo và đề xuất đặt |
| 4 | % hao hụt cho phép theo nơi gia công, thương hiệu, phân loại | QLSX | Hao hụt cho phép tính là 0 |
| 5 | Soát bộ loại nhập xuất ở mục 4.2 và bảng *Khác với cách làm hiện tại* ở mục 11 | Điều phối | Dùng bộ ban đầu; phòng tự thêm sau |

### 13.3 Cần chủ dự án quyết

| # | Việc |
|---|---|
| 1 | **Đã duyệt ngày 10/12/2026:** hướng sổ riêng, không đụng sổ cũ của Thu mua. Hệ quả: trong lúc này có hai sổ; đơn mua hàng nhận hàng vào kho sản xuất vẫn xác nhận cũ, còn sổ mới chỉ nhận khi Điều phối lập phiếu nhập |
| 2 | Chủ dự án chốt 10/12/2026: Kho làm **song song** với phần Sản phẩm, không chờ. Còn lại: duyệt [kế hoạch đợt 1](../plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md): phạm vi, người lập trình, kho thử |

**Chủ dự án đã chốt cả năm điểm dưới đây theo cột đề xuất, ngày 11/12/2026:**

| # | Điểm | Đã chốt | Hệ quả cần biết |
|---|---|---|---|
| 3 | Giá vốn ghi **chưa VAT** hay **đã gồm VAT** | Chưa VAT; phiếu hiện thêm giá gồm VAT | Phòng đang ghi giá gồm VAT. Đổi sau là phải tính lại mọi giá trị tồn |
| 4 | **Tồn tách theo công ty**: hàng mua bằng hóa đơn công ty A không dùng thẳng cho đơn công ty B, phải bán nội bộ | Giữ tách (phòng đã trả lời vậy ở vòng 1, và đúng luật hóa đơn) | Sheet hiện ghi chung; Điều phối sẽ phải lập thêm phiếu bán nội bộ |
| 5 | **Giá bình quân tính theo từng kho + thương hiệu + mã** (đúng cách sheet tồn kho tổng đang tính) | Giữ; coi giá trị trên ERP là số quản trị | Phần mềm kế toán có thể tính một giá cho cả công ty; hai số sẽ lệch nhau |
| 6 | **Lô thuốc hết hạn** vẫn cho xuất kèm cảnh báo, hay chặn | Cảnh báo (theo nguyên tắc kiểm tuân thủ không chặn) | Lượt rà nêu luật cấm bán thuốc hết hạn; tài liệu của phòng ghi không cho xuất |
| 7 | Điều phối lập, Quản lý sản xuất xác nhận; người lập **không tự xác nhận** phiếu điều chỉnh, xuất hủy, hủy phiếu | Như đề xuất, tắt được ở cấu hình | Quyết định vai trò mẫu và bài kiểm quyền |
| 8 | Tồn ban đầu lấy từ đâu khi chưa có bản mới của tệp sổ vật tư | **Dùng bản sao đang có** (26/11/2026) để chạy trước. Mở kho thật trên bản đang chạy thì nạp lại theo số của ngày chốt | Bản sao chỉ có 71 dòng tồn khác 0 và không có giá: số trên dev là số thử |
| 9 | Dòng tồn **không ghi thương hiệu** (36% số dòng) | Đưa về thương hiệu **DEGO**; công ty theo công ty mặc định của thương hiệu DEGO | Hàng dùng chung nhiều thương hiệu cũng nằm ở DEGO; đơn của thương hiệu khác dùng thì lập phiếu chuyển thương hiệu. Thiết kế vẫn nhận dòng không thương hiệu, chỉ script nạp là gán DEGO |
| 10 | Dữ liệu thiếu khi nạp (mã hàng chưa có trên ERP, mã trống đơn vị) | **Bù vào**: script khai mã thiếu và điền đơn vị từ sheet của phòng, in danh sách đã bù để soát | Trên bản đang chạy thật vẫn xin duyệt một lần trước khi ghi vào bảng sản phẩm |

## 14. Để sau

| Việc | Vì sao chưa |
|---|---|
| Hợp nhất sổ cũ của Thu mua vào sổ mới | Chỉ làm được khi đơn mua hàng có thương hiệu và đường ghi của đơn mua hàng thôi viết lại quá khứ |
| Sổ thuế song song với sổ nội bộ | Quyết định lớn, lộ trình đã xếp sau. Dòng tồn không cản: thêm một sổ thứ hai cùng cấu trúc |
| Tồn lỗi theo từng bước xử lý (nghi ngờ, chờ phương án, chờ xử lý lại, chờ tiêu hủy...) | Là dữ liệu của hồ sơ sự cố; sổ kho chỉ biết thường, lỗi, thu hồi, chờ kiểm. Phiếu kho đã trỏ được về mã sự cố |
| Danh mục khách hàng cho hàng khách gửi | Chưa có; cột chủ hàng cụ thể đã có sẵn trong dòng tồn |
| Nối phiếu kho với hóa đơn theo quan hệ nhiều với nhiều | Thuộc phần tiền (ghi nhận công nợ, chi phí, hóa đơn); trước mắt ghi số hóa đơn dạng chữ |
| Lệnh phối bán thành phẩm | Phần K4, cần bảng đầu lệnh riêng |
| Phí lưu kho nơi gia công tính (tiền phải trả thật) | Thuộc phần tiền |
| Ghi giảm giá trị hàng tồn lâu, hàng lỗi | Tài liệu nghiệp vụ của phòng ghi không làm. Hàng tồn kho không tính khấu hao như máy móc; báo cáo chỉ hiện tuổi tồn và chi phí lưu kho ước tính |
| Chi phí kèm lần nhập chia theo nhiều khoản, mỗi khoản một nhà cung cấp dịch vụ | Trước mắt một ô tổng trên phiếu; hóa đơn và công nợ của bên vận chuyển thuộc phần tiền |
| Phân quyền theo từng kho cho thủ kho | Chưa có vai trò thủ kho thật |
| Tính lại giá các phiếu sau khi có phiếu ghi lùi ngày | Phức tạp; chốt sổ tháng hằng tháng đã giới hạn độ lệch |
| Mã vạch, vị trí kệ trong kho | Chưa có nhu cầu |

| Nút tạo yêu cầu mua hàng nháp từ đề xuất đặt; thông báo khi tồn dưới mức; mức tối đa, tồn an toàn, thời gian chờ hàng | Thêm cột vào bảng mức tối thiểu khi cần; đợt 2 |
| Phong tỏa cả lô, chặn xuất lô hết hạn, báo cáo truy xuất lô xuôi và ngược | Đợt 4 (kho nguyên liệu, ruột); thêm một số vào bộ mã tình trạng hàng |
| Kiểm kê đếm mù, khóa kho khi đếm, kiểm kê luân phiên; cột *đang làm dở* và bên chịu chênh lệch khi đối chiếu | Đợt 3 |
| Số hóa đơn theo từng dòng nhập; nhiều khoản chi phí kèm lần nhập | Phần tiền |
| Báo cáo hàng đang mượn giữa hai thương hiệu chưa trả | Đợt 2 |
| So giá trị tồn của ERP với phần mềm kế toán theo công ty + mã | Khi kế toán cần; giá trị trên ERP là số quản trị |

## 15. Kết quả rà độc lập và cách xử lý

Ngày 10/12/2026 hai agent rà bản 0.1, chỉ đọc. Một agent thử các kịch bản số trên sổ và giá; một agent đối chiếu với mã nguồn
đang chạy, 55 tính năng SX-KHO và thiết kế Sản phẩm. Kết quả: 15 điểm chặn (bốn điểm cả hai cùng nêu), 22 điểm nên sửa. Ví dụ ở
mục 6.3 của bản 0.1 tính lại đúng nhưng không bắt được lỗi vì mọi dòng cùng một giá.

| Điểm chặn | Xử lý ở |
|---|---|
| Phiếu hủy giữ giá gốc làm giá trị tồn âm khi giá bình quân đã đổi | 6.2 (dòng xuất luôn theo giá trị hiện có), 6.4; ví dụ 6.3 thêm lần nhập khác giá và hai phiếu hủy |
| Luật *xuất hết thì trừ hết giá trị* chỉ viết cho phiếu xuất; không rõ số tiền của dòng sổ | 6.2 (áp cho mọi dòng xuất; `amount` là số tiền thật), 4.6, ca 30.000 cái ở 6.3 |
| Kiểm tồn tại đúng ngày của phiếu không đủ: tồn âm ở các ngày giữa | 6.1 bước 5 (số dư nhỏ nhất từ ngày của phiếu trở đi), ca ghi lùi ở 6.3 |
| Giá theo thứ tự xác nhận nhưng báo cáo theo ngày: giá trị theo kỳ có thể âm | 6.2 (chấp nhận có điều kiện), luật 19, mục 13.1 điểm 9 |
| Hai người xác nhận cùng một phiếu; lệnh đọc theo ảnh chụp cũ; tạo dòng tồn đồng thời | 6.1 (giành phiếu trước, khóa trước khi đọc, chèn bỏ qua khi trùng) |
| Hủy phiếu xuất không hoàn phần giữ | 4.10, 6.4 |
| `NULL` ở cột đích của phiếu chuyển mang hai nghĩa | 4.5 (cột đích luôn ghi giá trị thật) |
| Dòng đối chiếu gộp không sinh được phiếu điều chỉnh | 4.12 (so ở mức mã; người lập chia chênh lệch vào dòng tồn), mục 13.1 điểm 19 |
| Tính vật tư nhiều tầng: giữ và xuất trùng cả ruột lẫn nguyên liệu của ruột | 6.5 (chỉ tầng trực tiếp); hàm tính vật tư theo định mức trả số tầng |
| Bật theo lô, đổi đơn vị tồn khi mã đã có sổ | 4.3 (chỉ dòng nhập bắt buộc lô), luật 20 |
| *Lần nhận hàng* đặt sai tầng: lần giao là của một dòng hàng, bị xóa cứng được, không mang giá, theo đơn vị của đơn | 2, 4.4, 4.5 (đầu phiếu trỏ đơn, dòng trỏ lần giao), luật 12, KB12 |
| Luật 12 chặn nhầm *nhập hàng đổi* | Luật 12 (chỉ tính *Nhập mua*, trừ *Xuất trả*) |
| Bắt lỗi `CHECK`: MySQL và SQLite báo hai loại lỗi khác nhau; SQLite lưu số thực | 6.1 (service kiểm trước, tính bằng số thập phân trong mã) |
| Hai sổ trái chữ của luật *một sổ kho duy nhất* | 2 (ghi rõ điểm lệch), 13.3 |
| Phần còn giữ có thể âm | 4.10 (không bao giờ âm) |

Các điểm nên sửa đã đưa thẳng vào mục tương ứng: chốt sổ tháng tuần tự (4.8); chủ hàng cụ thể nằm trong dòng tồn (4.5, 4.7); lô trùng số
ở hai nơi gia công (4.3); dòng giữ không sinh đôi, đơn đổi số lượng, hoàn tất (4.10); làm tròn không cộng dồn qua các lần có
hàng (6.5); giá nhập thành phẩm (6.2); mã đơn của Kinh doanh, khoản mục chi phí, đơn giá bán (4.4, 4.5); mức tối thiểu theo
thương hiệu (4.9); giao dịch trong kỳ, lần gửi, ngày ký biên bản của đối chiếu (4.12); các chỗ liệt kê cứng cột kho, bộ đếm
tham chiếu, bảy sổ khóa quyền, ba nơi khai tệp đính kèm (mục 9, 10); bản chép mã ở hai bảng còn thiếu; bộ sinh số phiếu riêng;
nguồn của cột *đang đặt*, mẫu số hao hụt, cách xếp sổ giao dịch (mục 8); bảng *Khác với cách làm hiện tại* (mục 11).

**Đã kiểm và đúng:** mô tả bốn bảng cũ và ba đường viết lại quá khứ; trang chủ, báo cáo, trợ lý AI chỉ đọc sổ cũ; thêm cột có
mặc định không làm hỏng đường tạo kho và seed; cột sinh kèm khóa duy nhất, ràng buộc `CHECK`, khóa dòng, hàm cửa sổ đều có tiền
lệ trong repo và chạy được trên SQLite của bộ kiểm; khóa duy nhất với cột sinh chặn được trùng khi có `NULL`; `reverses_doc_id`
duy nhất đủ chặn hủy hai lần.

**Còn chưa kiểm**, làm ở K0: chạy lược đồ và hàm xác nhận phiếu thật; hai phiếu ghi cùng lúc trên MySQL; thời gian của KB02, KB03 và
bước kiểm tồn theo ngày trên vài chục nghìn dòng sổ.

## 16. Quy ước cho người lập trình

Các điểm lượt rà thấy còn mơ hồ, chốt theo cách đơn giản nhất.

| # | Điểm | Quy ước |
|---|---|---|
| 1 | Phiếu nháp ai sửa, xóa | Phải chọn công ty ngay lúc tạo. Sửa, xóa theo quyền sửa trong phạm vi dữ liệu; không khóa theo người lập |
| 2 | Hủy phiếu cần gì | Cùng quyền với xác nhận; **bắt buộc ghi lý do** (vào ghi chú của phiếu hủy) |
| 3 | Sau xác nhận sửa được ô nào | Các ô ở mục 4.4, thêm ghi chú dòng, số thùng, tệp đính kèm, người nhận, người giao, địa chỉ giao. Còn lại khóa |
| 4 | Phiếu hủy hiện ra sao | Danh sách hiện cả phiếu gốc (trạng thái *đã hủy*) và phiếu hủy (nhãn *Phiếu hủy của ...*). Báo cáo xuất nhập tồn trừ ngược đúng cột của phiếu gốc |
| 5 | Gõ giá ở đâu khi không có đơn mua hàng | Ô giá trên phiếu **nhập** luôn mở cho người lập. Quyền xem giá chỉ che giá bình quân, giá trị tồn, giá của phiếu xuất và phiếu chuyển |
| 6 | Một phiếu nhiều dòng cùng mã, cùng dòng tồn | Cho phép, xử lý lần lượt theo thứ tự dòng; màn cảnh báo trùng |
| 7 | Công ty của kho khác công ty của phiếu | Cho phép; màn điền sẵn công ty của kho, hoặc công ty mặc định của thương hiệu |
| 8 | Che giá ở đâu | Ngay ở máy chủ, mọi cột tiền, kể cả tổng tiền ở danh sách, tệp Excel, bản in |
| 9 | Cảnh báo trả về thế nào | Một đường API *xem trước*: trả tồn trước, tồn sau từng dòng và danh sách cảnh báo. Đường xác nhận nhận cờ *đã đọc cảnh báo*; thiếu cờ mà có cảnh báo thì trả lại danh sách, chưa xác nhận |
| 10 | Loại chuyển có ràng cặp tình trạng không | Không ràng trong mã; màn điền sẵn theo loại (Kiểm đạt: chờ kiểm sang dùng được). Service chỉ kiểm luật 10 |
| 11 | Ngày nhập cuối tính những dòng nào | Mọi dòng làm tăng tồn từ ngoài dòng tồn đó (nhập, chuyển từ kho khác tới, kiểm đạt), trừ phiếu tồn ban đầu thì lấy `aged_from`. Hủy phiếu không lùi ngày lại |
| 12 | Chứng từ gốc khi phần Sự cố, đơn sản xuất chưa có | Cho gõ số chứng từ dạng chữ vào `source_code`, `source_id` để 0 |
| 13 | Hai phiếu nháp cùng trỏ một lần giao | Chỉ chặn lúc xác nhận; màn báo đã có phiếu nháp khác |
| 14 | Có cả mức tối thiểu chung và mức theo thương hiệu | Hàng của thương hiệu có dòng riêng thì so tồn của thương hiệu đó với dòng riêng; phần còn lại cộng chung so với dòng chung |
| 15 | Chốt sổ tháng khi còn phiếu nháp trong tháng | Cho chốt, kèm danh sách phiếu nháp để người chốt biết; chỉ chốt được tháng đã qua hết |
| 16 | Tệp tồn ban đầu có dòng tồn âm | Không nạp dòng đó; liệt kê ra để phòng xử lý trước |
| 17 | Hàng dùng chung có phải chuyển thương hiệu trước khi xuất | Đợt 1 không bắt: xuất thẳng từ dòng tồn người lập chọn |
| 18 | Kho của phiếu nhập và kho của lần giao | Không bắt trùng; khác thì cảnh báo (luật 26) |
| 19 | Tiền vận chuyển của lần giao | Người lập gõ vào ô chi phí kèm lần nhập; hệ thống không tự lấy |
| 20 | Hàng của hai khách khác nhau | Trước khi có danh mục khách hàng, ghi tên khách ở ghi chú; hai khách sẽ cộng chung một dòng tồn. Chưa dùng chủ hàng *của khách* cho hơn một khách trong cùng kho + mã |
| 21 | Phần lẻ do làm tròn khi chia chi phí kèm lần nhập | Về dòng cuối **có giá trị lớn hơn 0**, không về dòng giá 0 |
| 22 | Quyền xem giá | `stock_value.read` xét **theo công ty của từng phiếu** (phạm vi của khóa), không chỉ hỏi có khóa hay không. Che mọi giá do hệ thống điền: phiếu xuất, chuyển, điều chỉnh, mọi phiếu hủy, ô `expense_amount`. Câu báo lỗi không ghi số tiền |
| 23 | Phạm vi *người lập* của `stock_doc` | Người chỉ có phạm vi này thì công ty của phiếu phải là công ty của chính họ (chính hoặc kiêm nhiệm), khi tạo, sửa và xác nhận |
| 24 | Ngưng dùng kho qua đường đi vòng (nhập CSV danh mục kho của giao diện cũ) | Chặn ở tầng lưu dữ liệu, cùng luật với màn |

## 17. Kết quả lượt rà tổng thể ngày 11/12

Chủ dự án yêu cầu đánh giá lại tổng thể trước khi lập trình thẳng: đủ chức năng, đủ nghiệp vụ, so với thông lệ quản lý kho trên thế
giới, để nghiệm thu một lần. Ba agent rà độc lập, chỉ đọc.

| Lượt rà | Kết quả | Xử lý |
|---|---|---|
| So với thông lệ thế giới (nhận hàng, lưu kho, xuất, chuyển, gia công ngoài, kiểm kê, giá, hoạch định, kiểm soát, chứng từ, đơn vị, tích hợp) | Phần lõi đạt chuẩn; mô hình kho tại nơi gia công đúng thông lệ. 7 điểm phải thêm trước khi lập trình, 15 điểm thêm sau được, 9 điểm không cần | 6 điểm đã thêm: hai số lượng và đơn vị giao dịch (4.5), số phiếu chính thức (4.4, 4.13), công ty trong tồn ban đầu và trên thương hiệu (mục 11, 12), cặp phiếu nội bộ (4.4, luật 22), chuyển hai bước theo chuyến (4.1, luật 23), sửa giá sau nhập (6.2). Điểm thứ 7 (giá bình quân theo dòng tồn có thể không khớp phần mềm kế toán) cần chủ dự án chốt, mục 13.3 |
| Giấy tờ in | 18 mẫu in trong các sheet; 5 mẫu thuộc đợt 1. Thiết kế mới nhắc một dòng, thiếu 6 ô | Thêm ô ở 4.4, 4.5; viết [04. Giấy tờ in](04-giay-to-in.md) |
| Từng quy trình của phòng và 33 chức năng đợt 1 | 7 chức năng đủ hẳn, 26 thiếu nhẹ; 7 chỗ thiết kế trái cách phòng làm mà chưa ghi; 20 chỗ mơ hồ cho người lập trình; soạn 89 tình huống nghiệm thu | Luật 21 đến 27; bảng *Khác với cách làm hiện tại* thêm 7 dòng; mục 16; KB03 tách tình trạng, KB14; viết [03. Nghiệm thu](03-nghiem-thu.md) |

**Chưa làm theo lượt rà, có chủ ý** (ghi ở mục 14): chặn xuất lô hết hạn, phong tỏa lô, truy xuất lô; kiểm kê đếm mù; số hóa đơn theo
từng dòng; mức tối đa và tồn an toàn; so giá trị tồn với phần mềm kế toán.

**Điểm pháp lý lượt rà nêu, cần kế toán xác nhận** (chưa kiểm chứng): hàng đi giữa hai công ty phải có hóa đơn, kể cả cho mượn; xuất
cho tặng, mẫu thử phải lập hóa đơn; hàng gửi gia công đi đường cần phiếu xuất kho kiêm vận chuyển nội bộ kèm hợp đồng gia công; thuốc
bảo vệ thực vật hết hạn không được bán; hủy thuốc và bao bì cần biên bản và đơn vị xử lý chất thải.

**Câu hỏi chờ kế toán (thêm 24/12/2026, A1 báo chủ dự án):** phiếu nhập không theo ĐMH của mã chưa từng mua mà đã có giá bình quân
(ví dụ mã đã có tồn từ nạp tồn ban đầu) có nên lấy giá bình quân hiện tại làm giá nhập thay cho 0 không. Đây là đổi cách tính giá trị
kho, chưa làm. Ý để kế toán cân nhắc: nhập trả lại hợp lấy giá bình quân (giá bình quân không bị kéo xuống); thành phẩm nên lấy giá
thành, không lấy giá bình quân. Hiện máy chỉ nêu giá bình quân trong câu cảnh báo luật 13 (mục 7).
