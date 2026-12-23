# 02. Báo cáo, bộ lọc và chỉ mục của phần Kho

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 21/12/2026 | NSU209 (A1 Điều phối) | Nháp, chưa chạy thử | bao-CR-810 |

## Cập nhật: ô lọc Công ty (bản 0.4, 21/12/2026)

Theo [biên bản đánh giá bộ lọc 261221](../kiem-thu/261221-danh-gia-bo-loc-kho.md) việc U3: **KB02, KB03, KB05, KB15** thêm ô lọc
*Công ty* (`company_id`), như KB14, KB16 đã có. Lý do: kế toán khóa sổ theo từng công ty, mà một kho chứa hàng của nhiều công ty
nên lọc theo kho không thay được. Ô lọc chỉ thu hẹp trong phạm vi `stock` của người xem: chọn công ty ngoài phạm vi thì báo cáo
rỗng. Xuất Excel dùng cùng ô lọc. KB06 không có ô này vì mức tối thiểu đặt theo kho, không theo công ty.

## Cập nhật theo plan rút gọn kho con (bản 0.3, 16/12/2026)

Theo [plan 261216 rút gọn kho con theo Loại mã](../plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md) mục 3.6 (bao-CR-810):

- **KB03** (cách xem chi tiết, theo mã) và **KB06**: thêm cột *Loại mã* và ô lọc `item_role` (số Loại mã, 0 là chưa phân loại).
- **KB14**: mặc định bỏ phiếu chuyển giữa hai kho con của **cùng một kho vật lý** (thay luật cũ *cùng mã Misa*; hai kho chưa có
  mã Misa mà cùng kho vật lý cũng bỏ); phiếu giữa hai kho vật lý vẫn hiện kể cả khi cùng mã Misa. Ô `show_same_misa` giữ tên,
  nhãn *Hiện cả chuyển trong cùng kho vật lý*.
- Tên ngăn Dùng được trong báo cáo là tên kho vật lý; ngăn khác ghi *Kho vật lý › Kho con*. Mã Misa đọc ở kho vật lý.
- Để sau: lọc Loại mã ở KB07, KB15, KB16; KB16 cách xem kho vật lý + Loại mã.

## Cập nhật theo trả lời sửa 11–12/12 (bản 0.2, 14/12/2026)

Phòng Sản xuất (Ms Mi) sửa lại 25 câu vòng 1 trên trang hỏi đáp ngày 11–12/12/2026. **Có cập nhật lại phần này theo trả lời sửa 11–12/12.** Nội dung cũ bên dưới giữ nguyên để tra; chỗ nào mục này nói khác thì **theo mục này**. Chi tiết từng câu (lần đầu, lần sửa, khác gì): [nghiên cứu 27](../../san-xuat/nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md). Lần này chỉ cập nhật tài liệu; phần mã cần đổi ghi ở cột *Việc kế*, chờ chủ dự án quyết.

| Câu | Phần cũ được cập nhật | Nay theo | Việc kế |
|---|---|---|---|
| KHO-5.2 | Mục 1 (danh mục KB01..KB14) | Báo cáo theo người nhận. **Kinh doanh:** tồn theo thương hiệu, hàng sắp thiếu, tồn lâu, phí lưu kho, tiến độ. **Kế toán:** xuất nhập tồn tháng, biên bản đối chiếu tồn, công nợ, giá vốn thực tế, hàng chưa có hóa đơn. **Ban giám đốc:** tổng giá trị tồn, tồn lâu, sự cố, công nợ | Đối chiếu với KB01..KB14: thêm cột *người nhận*; ba báo cáo có thể chưa có (phí lưu kho, hàng chưa có hóa đơn, biên bản đối chiếu tồn) ghi vào danh mục báo cáo |
| KHO-6.7 | KB về giá trị tồn | Hàng nhập với giá tạm phải nhận ra được trên báo cáo (cờ *giá tạm*); thêm lọc *chỉ giá tạm* | Theo việc giá tạm ở tệp 01 |

Đi cùng [01. Cơ sở dữ liệu sổ kho](01-co-so-du-lieu-so-kho.md); từ ngữ xem [00. Giải thích từ ngữ](00-giai-thich-tu-ngu.md).
Tệp này trả lời: phần Kho có **những báo cáo nào**, mỗi báo cáo ai dùng, lọc theo gì, hiện cột gì, tính ra sao, và **chỉ mục nào**
của cơ sở dữ liệu làm cho nó chạy nhanh. *Chỉ mục* là bảng tra phụ mà cơ sở dữ liệu lập sẵn theo vài cột, để tìm theo các cột đó
không phải dò cả bảng (giống mục lục cuối sách).

## Mục lục

1. [Quy ước chung](#1-quy-ước-chung)
2. [Danh sách 13 báo cáo](#2-danh-sách-13-báo-cáo)
3. [Chi tiết từng báo cáo](#3-chi-tiết-từng-báo-cáo)
4. [Chỉ mục](#4-chỉ-mục)
5. [Bộ lọc nào dùng chỉ mục nào](#5-bộ-lọc-nào-dùng-chỉ-mục-nào)
6. [Dữ liệu lớn lên thì sao](#6-dữ-liệu-lớn-lên-thì-sao)

## 1. Quy ước chung

1. **Lọc, xếp, phân trang tại máy chủ**, 50 dòng một trang; **Xuất Excel** ra đúng bộ lọc và thứ tự đang xem.
2. **Ô lọc Kho chọn được kho tổng**: chọn kho tổng thì báo cáo cộng mọi kho con bên dưới, kể cả kho trung chuyển.
3. **Ô lọc Thương hiệu có lựa chọn *Dùng chung*.** Ô lọc kiểu chọn cho chọn nhiều giá trị.
4. **Cột tiền** (đơn giá, thành tiền, giá trị tồn) chỉ hiện với người có quyền xem giá trị kho (`stock_value`); người khác thấy số
   lượng. Cột bị che thì không cho xếp theo cột đó.
5. **Tồn hiện tại** đọc từ bảng tồn. **Tồn tại một ngày trong quá khứ** tính từ sổ kho: cộng mọi dòng sổ có ngày của phiếu không
   sau ngày đó.
6. Báo cáo theo khoảng ngày lấy theo **ngày của phiếu**, không theo lúc bấm xác nhận.
7. Mười ba báo cáo này là màn của phần Kho, không phải báo cáo của phân hệ Báo cáo, nên không cần khóa xem từng báo cáo.

## 2. Danh sách 13 báo cáo

| Mã | Báo cáo | Ai dùng | Thay sheet | Đợt |
|---|---|---|---|---|
| KB01 | Tồn kho hiện tại | Điều phối, Kinh doanh, Quản lý sản xuất | TỒN KHO; 8.1, 9.1 Tồn kho tổng | 1 |
| KB02 | Sổ giao dịch | Điều phối, Kế toán | TỒN KHO THEO KỲ; GIAO DỊCH VTBB | 1 |
| KB03 | Xuất nhập tồn theo tháng | Điều phối, Quản lý sản xuất, Kế toán | XNT VTBB; báo cáo tháng, quý | 1 |
| KB04 | Danh sách phiếu kho | Điều phối | NHẬP KHO, XUẤT KHO, 3. NXC THỰC TẾ | 1 |
| KB05 | Tồn theo lô và hạn dùng | Điều phối nguyên liệu, thành phẩm | 8, 9 Tồn kho chi tiết; 4. TỒN KHO THỰC TẾ | 1 |
| KB06 | Tồn dưới mức tối thiểu và đề xuất đặt hàng | Điều phối, Thu mua | MIN MOQ; THÔNG TIN | 1 |
| KB07 | Tuổi tồn và chi phí lưu kho ước tính | Quản lý sản xuất, Kinh doanh | Cột số ngày tồn, chi phí lưu kho của BC VTBB | 1 |
| KB08 | Tồn tại nơi gia công theo thương hiệu | Điều phối, Kinh doanh | BC tồn kho tại NCC GC | 1 |
| KB09 | Đang giữ và còn thiếu theo đơn | Điều phối | Cột xuất tạm, đơn đang treo | 2 |
| KB10 | Hao hụt so với mức cho phép | Quản lý sản xuất | Tỷ lệ hao hụt | 3 |
| KB11 | Đối chiếu tồn với nơi gia công | Điều phối, Quản lý dữ liệu | ĐỐI CHIẾU NCC; LỊCH SỬ ĐỐI CHIẾU; biên bản xác nhận tồn | 3 |
| KB12 | So phiếu nhập kho với đơn mua hàng | Điều phối, Thu mua | Không có (hiện không ai so) | 1 |
| KB13 | Sổ tổng theo kho tổng và hàng đang đi đường | Quản lý sản xuất, Kế toán | Không có | 1 |

## 3. Chi tiết từng báo cáo

### KB01. Tồn kho hiện tại

| | |
|---|---|
| Trả lời câu hỏi | Bây giờ mỗi kho còn bao nhiêu, của thương hiệu nào, dùng được bao nhiêu |
| Bộ lọc | Kho (hoặc kho tổng) · thương hiệu · mã hoặc ô tìm theo tên · phân loại · loại mã · tình trạng hàng · chủ hàng · công ty · chỉ dòng còn hàng (mặc định bật) · chỉ dòng dưới mức tối thiểu |
| Xếp | Mặc định theo kho rồi mã. Xếp được theo số dùng được, giá trị, ngày nhập cuối |
| Một dòng là | Một kho + một thương hiệu + một mã (kèm công ty). Bốn tình trạng hàng xoay thành bốn cột |
| Cột | Kho · thương hiệu · mã · tên · đơn vị · **dùng được** · chờ kiểm · lỗi · thu hồi · đang giữ cho đơn (đợt 2) · **có thể sản xuất** (đợt 2) · giá trị · giá bình quân · ngày nhập cuối · ngày xuất cuối |
| Bấm vào một số | Mở KB02 đã lọc sẵn đúng dòng tồn đó, để thấy số này từ những phiếu nào mà ra |
| Tính | Đọc thẳng bảng tồn, gom theo công ty, kho, thương hiệu, mã; không đụng sổ kho |
| Bảng đọc | `tab_stock_balance`; nối `tab_product`, `tab_warehouse`, `tab_product_brand`; đợt 2 thêm `tab_stock_reservation` |

### KB02. Sổ giao dịch

| | |
|---|---|
| Trả lời câu hỏi | Một mã ở một kho đã vào, ra những lần nào, mỗi lần xong còn bao nhiêu |
| Bộ lọc | Khoảng ngày (bắt buộc, mặc định tháng này) · kho · mã · thương hiệu · tình trạng · lô · loại phiếu · loại nhập xuất · số phiếu · chứng từ gốc |
| Xếp | Ngày của phiếu, rồi lúc xác nhận, rồi thứ tự ghi |
| Cột | Ngày · số phiếu · loại phiếu · loại nhập xuất · kho · thương hiệu · mã · tình trạng · lô · số lượng (dương là vào, âm là ra) · **tồn sau giao dịch** · đơn giá · thành tiền · chứng từ gốc · người xác nhận |
| Tính | *Tồn sau giao dịch* = tồn trước ngày đầu của khoảng (một lần cộng) cộng dồn từng dòng trong khoảng, theo từng dòng tồn |
| Bảng đọc | `tab_stock_ledger`; nối `tab_stock_doc` để lấy số phiếu, chứng từ gốc |

### KB03. Xuất nhập tồn theo tháng

| | |
|---|---|
| Trả lời câu hỏi | Trong tháng (hoặc quý) mỗi mã đầu kỳ bao nhiêu, nhập, xuất bao nhiêu, cuối kỳ còn bao nhiêu |
| Bộ lọc | Từ ngày, đến ngày (hoặc chọn tháng, quý) · kho hoặc kho tổng · thương hiệu · phân loại · loại mã · mã |
| Một dòng là | Một kho + một thương hiệu + một mã; chọn gộp theo mã thì bỏ kho, thương hiệu |
| Cột | Đầu kỳ · nhập (mua, khác) · xuất (cho sản xuất, khác) · trong đó hao hụt · chuyển đến · chuyển đi · điều chỉnh · cuối kỳ. Mỗi cột có số lượng và giá trị |
| Tính | Hai lần gom sổ kho: các dòng **trước** ngày đầu ra *đầu kỳ*; các dòng **trong** khoảng chia cột theo nhóm báo cáo của loại nhập xuất. Phiếu *nhập tồn ban đầu* có ngày trong khoảng thì vào cột *đầu kỳ*. Khi xem theo kho tổng, chuyển giữa các kho con triệt tiêu nhau |
| Lưu ý | Giá trị theo tháng có thể lệch nhẹ khi có phiếu nhập ngày lùi (mục 6.2 của tệp 01); số lượng thì luôn đúng |
| Bảng đọc | `tab_stock_ledger`, `tab_stock_reason` |

### KB04. Danh sách phiếu kho

| | |
|---|---|
| Bộ lọc | Loại phiếu · loại nhập xuất · trạng thái (nháp, đã xác nhận, đã hủy) · kho · nhà cung cấp hoặc nơi gia công · khoảng ngày · chứng từ gốc · người lập · ô tìm số phiếu, số hóa đơn |
| Xếp | Mặc định ngày mới nhất trước |
| Cột | Số phiếu · ngày · loại phiếu · loại nhập xuất · kho (và kho nhận) · công ty · nơi gia công · số dòng · tổng tiền · trạng thái · chứng từ gốc · người lập · người xác nhận |
| Bảng đọc | `tab_stock_doc`; số dòng và tổng tiền gom một lần cho các phiếu trong trang |

### KB05. Tồn theo lô và hạn dùng

| | |
|---|---|
| Bộ lọc | Kho · mã · thương hiệu · hết hạn trong N ngày tới · đã hết hạn · lô đã tắt cờ dùng được |
| Xếp | Mặc định hạn dùng gần nhất trước |
| Cột | Mã · tên · số lô · nơi làm · ngày sản xuất · hạn dùng · còn bao nhiêu ngày · kho · thương hiệu · tồn theo tình trạng · giá trị |
| Bảng đọc | `tab_stock_balance` (các dòng có lô), `tab_stock_lot` |

### KB06. Tồn dưới mức tối thiểu và đề xuất đặt hàng

| | |
|---|---|
| Bộ lọc | Kho · nhà cung cấp phụ trách · phân loại · chỉ dòng cần đặt (mặc định bật) |
| Một dòng là | Một kho + một mã (thêm thương hiệu nếu mức tối thiểu khai theo thương hiệu) |
| Cột | Kho · mã · tên · tồn dùng được · đang đặt chưa về · mức tối thiểu · lượng đặt tối thiểu · **đề xuất đặt** · nhà cung cấp phụ trách |
| Tính | *Đề xuất đặt* = làm tròn lên của (mức tối thiểu − tồn − đang đặt) chia lượng đặt tối thiểu, rồi nhân lại lượng đặt tối thiểu; không âm. *Đang đặt* = số chưa nhận của các dòng đơn mua hàng còn hiệu lực theo mã và kho, đổi sang đơn vị tồn; đơn vị chưa có quy cách thì nêu ở cột *ĐMH chưa quy đổi*, không trừ |
| Bảng đọc | `tab_stock_level`, `tab_stock_balance`, dòng đơn mua hàng |

### KB07. Tuổi tồn và chi phí lưu kho ước tính

| | |
|---|---|
| Bộ lọc | Kho · thương hiệu · phân loại · nhóm: đang luân chuyển, chậm, không động (hai ngưỡng số ngày để ở cấu hình) |
| Cột | Kho · thương hiệu · mã · tồn · giá trị · số ngày từ lần nhập cuối · số ngày từ lần xuất cuối · nhóm · chi phí lưu kho ước tính |
| Tính | Số ngày lấy từ hai cột ngày trên bảng tồn. Chi phí lưu kho ước tính = giá trị × tỷ lệ phần trăm mỗi tháng × số tháng từ lần nhập cuối; **chỉ để xem**, không trừ vào giá trị tồn |
| Bảng đọc | `tab_stock_balance` |

### KB08. Tồn tại nơi gia công theo thương hiệu

| | |
|---|---|
| Bộ lọc | Nơi gia công · thương hiệu · loại mã (vật tư, ruột, thành phẩm) · chủ hàng |
| Hai cách xem | Theo nơi gia công: nơi này đang giữ những gì của mình. Theo mã: mã này đang nằm ở những nơi nào |
| Cột | Nơi gia công · kho · thương hiệu · mã · dùng được · chờ kiểm · lỗi · giá trị |
| Bảng đọc | `tab_stock_balance` nối `tab_warehouse` (kho loại *tại nơi gia công*) |

### KB09. Đang giữ và còn thiếu theo đơn (đợt 2)

| | |
|---|---|
| Bộ lọc | Đơn · nơi gia công · mã · chỉ dòng còn thiếu · đơn tạm ngưng |
| Cột | Đơn · mã vật tư · cần · đã xuất · còn giữ · tồn dùng được · **còn thiếu** · đơn tạm ngưng |
| Bảng đọc | `tab_stock_reservation`, `tab_stock_balance` |

### KB10. Hao hụt so với mức cho phép (đợt 3)

| | |
|---|---|
| Bộ lọc | Khoảng ngày · nơi gia công · thương hiệu · phân loại |
| Cột | Nơi gia công · thương hiệu · phân loại · lượng xuất cho sản xuất · lượng hao hụt · tỷ lệ · mức cho phép · vượt bao nhiêu · giá trị hao hụt |
| Tính | Hao hụt = các dòng sổ có loại nhập xuất mang cờ hao hụt. Tỷ lệ = lượng hao hụt chia lượng xuất cho sản xuất cùng kỳ |
| Bảng đọc | `tab_stock_ledger`, `tab_stock_reason`, `tab_stock_loss_policy` |

### KB11. Đối chiếu tồn với nơi gia công (đợt 3)

| | |
|---|---|
| Bộ lọc | Nơi gia công · tháng · kết quả (khớp, lệch trong mức cho phép, lệch phải xử lý, đã xử lý) · mã |
| Cột | Mã · tên · mã bên họ · tồn họ báo · tồn theo sổ · lệch · mức lệch cho phép · kết quả · nguyên nhân · hướng xử lý · phiếu điều chỉnh |
| Bảng đọc | `tab_stock_recon`, `tab_stock_recon_line` |

### KB12. So phiếu nhập kho với đơn mua hàng

| | |
|---|---|
| Trả lời câu hỏi | Hàng Thu mua đã nhận có được nhập đủ vào kho sản xuất chưa; số lượng, giá có khớp không |
| Bộ lọc | Loại lệch (chọn nhiều): lần giao **chưa có phiếu nhập** · số lượng khác · giá khác · lần giao **đã bị xóa** mà phiếu nhập vẫn còn. Thêm: kho, khoảng ngày, nhà cung cấp |
| Cột | Số đơn mua hàng · mã · đơn vị tính của đơn · ngày giao · số nhận theo đơn · số đã nhập kho · lệch · giá theo đơn · giá trên phiếu · số phiếu nhập |
| Tính | Nối dòng phiếu nhập với lần giao của đơn mua hàng qua cột trỏ lần giao; số nhập kho và giá trên phiếu đổi về đơn vị của đơn rồi mới so (4.000 Gram là 4 Kg); chỉ xét kho đã bật sổ mới |
| Bảng đọc | `tab_stock_doc_line`, `tab_stock_doc`, bảng lần giao và dòng của đơn mua hàng |

### KB13. Sổ tổng theo kho tổng và hàng đang đi đường

| | |
|---|---|
| Trả lời câu hỏi | Cộng mọi kho con thì còn bao nhiêu; hàng nào đã gửi đi mà chưa tới nơi; chuyển kho có làm lệch số tổng không |
| Bộ lọc | Kho tổng · thương hiệu · mã · chỉ hàng đang đi đường |
| Cột | Kho tổng · thương hiệu · mã · **tổng** · chia theo từng kho con · đang đi đường (tồn ở kho trung chuyển) · số ngày đã nằm ở kho trung chuyển |
| Dòng kiểm | Cuối báo cáo có một dòng *kiểm chuyển kho*: tổng số lượng và tổng tiền của mọi phiếu chuyển trong khoảng xem phải bằng 0 (vào bằng ra). Khác 0 là lỗi phần mềm |
| Bảng đọc | `tab_stock_balance`, `tab_warehouse` (cột kho tổng); dòng kiểm đọc `tab_stock_ledger` các dòng của phiếu chuyển |

## 4. Chỉ mục

| Bảng | Chỉ mục | Để làm gì |
|---|---|---|
| `tab_stock_balance` | Duy nhất `(company_id, warehouse_id, product_id, brand_key, condition, lot_key, owner_type, owner_id)` | Mỗi dòng tồn chỉ có một dòng; tìm đúng dòng tồn khi xác nhận phiếu; lọc theo công ty, kho, mã |
| | `(product_id)` | Tồn của một mã ở mọi kho |
| | `(warehouse_id, qty)` | Các dòng còn hàng của một kho |
| `tab_stock_ledger` | `(warehouse_id, product_id, doc_date, id)` | Sổ giao dịch của một mã ở một kho theo ngày; tồn tại một ngày; kiểm tồn không âm theo ngày |
| | `(doc_date, warehouse_id)` | Xuất nhập tồn theo tháng; mọi giao dịch trong một khoảng ngày |
| | `(product_id, doc_date)` | Lịch sử một mã ở mọi kho |
| | `(doc_id)` | Các dòng sổ của một phiếu (khi hủy phiếu) |
| | `(lot_id)` | Giao dịch của một lô |
| `tab_stock_doc` | Duy nhất `(code)` | Tìm theo số phiếu |
| | Duy nhất `(reverses_doc_id)` | Một phiếu chỉ bị hủy một lần |
| | `(warehouse_id, doc_date)` | Phiếu của một kho theo ngày |
| | `(status, doc_date)` | Phiếu nháp, phiếu đã xác nhận theo ngày |
| | `(source_type, source_id)` | Phiếu sinh từ một đơn, một đối chiếu |
| | `(partner_id, doc_date)` | Phiếu theo nhà cung cấp, nơi gia công |
| `tab_stock_doc_line` | `(doc_id, line_no)` | Đọc các dòng của một phiếu |
| | `(product_id)` | Phiếu có một mã |
| | `(source_line_id)` | So với lần giao của đơn mua hàng |
| | `(reservation_id)` | Dòng xuất của một phần giữ hàng |
| `tab_stock_lot` | Duy nhất `(product_id, lot_no, supplier_key)`; `(exp_date)` | Không trùng lô; lô sắp hết hạn |
| `tab_stock_level` | Duy nhất `(warehouse_id, product_id, brand_key)` | Mức tối thiểu của một mã ở một kho |
| `tab_stock_period` | Duy nhất `(warehouse_id, period)` | Tháng đã chốt của một kho |
| `tab_stock_reservation` | Duy nhất `(source_type, source_id, source_line_id, product_id)`; `(warehouse_id, product_id, status)` | Không giữ đôi; tính tồn có thể sản xuất |
| `tab_stock_recon_line` | `(recon_id)`, `(product_id)` | Dòng của một đối chiếu; lịch sử đối chiếu của một mã |
| `tab_warehouse` | `(parent_id)` | Các kho con của một kho tổng |

Cột trỏ sang bảng khác (thương hiệu, lô, loại nhập xuất, công ty) đã có khóa ngoài; MySQL tự lập chỉ mục cho các cột đó, không khai
trùng.

## 5. Bộ lọc nào dùng chỉ mục nào

| Bộ lọc | Báo cáo | Chỉ mục |
|---|---|---|
| Kho + mã, tồn hiện tại | KB01, KB06, KB08 | Chỉ mục duy nhất của bảng tồn (ba cột đầu) |
| Mã, mọi kho | KB01, KB08 | `tab_stock_balance (product_id)` |
| Kho, chỉ dòng còn hàng | KB01, KB07 | `tab_stock_balance (warehouse_id, qty)` |
| Thương hiệu | KB01, KB03, KB08 | Chỉ mục khóa ngoài của `brand_id` |
| Lô, hạn dùng | KB05 | `tab_stock_lot (exp_date)`; chỉ mục khóa ngoài của `lot_id` trên bảng tồn |
| Kho + mã + khoảng ngày | KB02 | `tab_stock_ledger (warehouse_id, product_id, doc_date, id)` |
| Khoảng ngày, mọi mã | KB02, KB03, KB10 | `tab_stock_ledger (doc_date, warehouse_id)` |
| Mã + khoảng ngày | KB02 | `tab_stock_ledger (product_id, doc_date)` |
| Công ty | KB02, KB03, KB05, KB14, KB15, KB16 | Chỉ mục khóa ngoài của `company_id`; thường đi kèm kho hoặc khoảng ngày nên chỉ mục kia lọc trước |
| Số phiếu | KB04 | Duy nhất `tab_stock_doc (code)` |
| Trạng thái, kho, ngày của phiếu | KB04 | `tab_stock_doc (status, doc_date)`, `(warehouse_id, doc_date)` |
| Chứng từ gốc | KB04, KB12 | `tab_stock_doc (source_type, source_id)`; `tab_stock_doc_line (source_line_id)` |
| Nơi gia công, nhà cung cấp | KB04 | `tab_stock_doc (partner_id, doc_date)` |
| Kho tổng | Mọi báo cáo có ô Kho | `tab_warehouse (parent_id)` để lấy danh sách kho con, rồi lọc `IN` theo kho |
| Đơn đang giữ hàng | KB09 | Chỉ mục duy nhất của bảng giữ hàng |

Bộ lọc **không có chỉ mục riêng** và lý do:

| Bộ lọc | Lý do |
|---|---|
| Ô tìm theo tên mã | Tìm ở bảng sản phẩm trước (cột chữ tìm kiếm của phần Sản phẩm) ra danh sách mã, rồi lọc bảng tồn theo mã |
| Phân loại, loại mã | Là cột của bảng sản phẩm; nối qua mã. Bảng tồn nhỏ nên không cần chép cột sang |
| Tình trạng hàng, chủ hàng | Chỉ vài giá trị; lọc sau khi đã thu hẹp theo kho hoặc mã |
| Tuổi tồn, nhóm luân chuyển | Tính từ hai cột ngày trên bảng tồn; quét bảng tồn |
| Các loại lệch của KB12 | Chạy khi cần, số dòng ít |

## 6. Dữ liệu lớn lên thì sao

| Bảng | Ước năm đầu | Sau năm năm | Nhận xét |
|---|---|---|---|
| Bảng tồn | Dưới 20.000 dòng | Dưới 50.000 | Nhỏ. KB01, KB06, KB07, KB08 đọc bảng này nên luôn nhanh |
| Sổ kho | Dưới 30.000 dòng | Khoảng 150.000 | KB02 theo kho + mã đi đúng chỉ mục. KB03 phải cộng mọi dòng trước ngày đầu để ra *đầu kỳ*: càng về sau càng phải cộng nhiều |
| Phiếu và dòng phiếu | Dưới 30.000 dòng | Khoảng 150.000 | Danh sách theo ngày, đi chỉ mục |

Với cỡ này **chưa cần** bảng tổng hợp theo tháng. Khi KB03 chậm (ước khi sổ kho vượt vài trăm nghìn dòng) thì thêm một bảng *tồn
cuối tháng*, ghi lúc chốt sổ tháng; *đầu kỳ* khi đó lấy từ tháng đã chốt gần nhất rồi cộng thêm phần sau đó. Việc này không đổi
sổ kho, không đổi bảng tồn.

Thời gian thật của từng báo cáo sẽ đo ở bước chạy thử (bước 1 của kế hoạch đợt 1) trên dữ liệu giả cỡ 150.000 dòng sổ.
