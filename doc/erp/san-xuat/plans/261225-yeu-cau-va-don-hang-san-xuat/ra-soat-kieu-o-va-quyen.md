# Yêu cầu và Đơn hàng sản xuất: rà soát kiểu ô và người được sửa

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 29/12/2026 | Agent 4 (Quản lý kiểm thử), A1 giao | Rà lần đầu trên erp-v2 6afcf2001, chỉ đọc mã và màn, chưa bấm dev | bao-CR-810 |
| 0.2 | 29/12/2026 | Agent 4 (Quản lý kiểm thử), A1 giao | Theo plan 0.11 (điều 59 bản 0.10, điều 60, 61): ghi chỗ đã chốt; thêm mục 6 ô sửa ở bảng, popup hay trang; mục 7 so với Đơn mua hàng của Thu mua, thêm L25–L30 | bao-CR-810 |
| 0.3 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Chủ dự án chốt L05, L21 (plan 0.13) | bao-CR-810 |
| 0.4 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Ghi A1 chốt L25–L30 (mục 7.1) | bao-CR-810 |
| 0.5 | 29/12/2026 | Agent 4 (Quản lý kiểm thử) | Ghi A1 chia người làm từng chỗ lệch và hai lỗi phát hiện khi rà (mục 8) | bao-CR-810 |

## 1. Vì sao có tệp này

Chủ dự án bấm trang tạo Yêu cầu sản xuất ngày 29/12 và thấy ba lỗi mà phiếu kiểm không bắt được:
- số chai không gõ được;
- *Loại yêu cầu* là ô chữ xóa trống được;
- người lập tự đổi được *Đã duyệt nhãn* và *Đã khảo sát*.

Phiếu kiểm trước đây so ô trên màn với tài liệu, mà tài liệu chỉ ghi kiểu ô, không ghi ai được sửa. Tệp này soát lại **mọi ô nhập** của hai chứng từ theo năm câu:
1. Ô đang là kiểu gì, nên là kiểu gì (chữ, số, ngày, chọn, chọn từ danh mục).
2. Máy chủ đang cho ai sửa.
3. Ai nên được sửa.
4. Sửa được lúc nào.
5. Có để trống được không.

Soát đứng ở góc người dùng: ô nào một người tự khai được phần việc của bộ phận khác thì ghi ra.

Nguồn đã đọc:
- Máy chủ: `backend/app/modules/production/` (schema, request_service, order_service, order_controller, dept_service, dept_seed, receipt_service, payable_service) và các vai mẫu trong `backend/app/seed.py`.
- Màn: `frontend-v2/src/modules/production-order/` (hai trang tạo, sửa; bảng dòng; hai popup dòng; thẻ thông tin đơn; khung bộ phận; bảng lần nhập; các hộp thoại).
- Tài liệu: plan mục 3, 6.4, 11, 18 và điều 59; tài liệu chức năng 21 mục 6.

Cách đọc mức độ:
- **Lớn**: một người tự khai được việc của bộ phận khác; hoặc người dùng không làm được việc phải làm; hoặc số lưu sai.
- **Vừa**: kiểu ô làm dễ gõ sai, thiếu một ràng buộc người dùng sẽ gặp, hoặc màn và máy chủ khác nhau ở chỗ có hậu quả.
- **Nhỏ**: chỉ lệch khi gọi thẳng máy chủ, hoặc chỉ là cho tiện.
- **Cần chốt**: mã chạy đúng như viết, nhưng tài liệu chưa nói ai làm, nên phải hỏi chủ dự án.

Vai mẫu nhắc tới trong bảng (theo `seed.py`):
- **Kinh doanh** (`mfg_sales`): lập, sửa yêu cầu của mình.
- **Trưởng phòng KD** (`mfg_sales_head`): lập, sửa, duyệt yêu cầu của phòng.
- **Chuyên viên** (`mfg_coordinator`): ghi đơn trong công ty; yêu cầu chỉ xem.
- **Quản lý SX** (`mfg_manager`): ghi đơn mọi công ty, thêm hủy, mở lại; yêu cầu chỉ xem.
- **Năm bộ phận** (`mfg_dept_*`) và **Pháp lý** (`mfg_legal`): chỉ xem yêu cầu và đơn. Họ ghi khối của mình trên đơn khi đang giữ việc duyệt nhánh đó.
- **Đơn giá** (`mfg_price`): gán kèm, sửa đơn giá gia công.

## 2. Yêu cầu sản xuất

Luật chung của máy chủ:
- Ghi yêu cầu cần khóa `production_request.write` trong phạm vi, khi yêu cầu còn *Nháp* hoặc *Bị trả lại*.
- Lập mới cần `create`.
- Sau khi gửi duyệt thì không đường nào sửa được ô nào của yêu cầu.

### 2.1 Đầu phiếu

| Ô | Đang là | Nên là | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| Số yêu cầu | Máy cấp, chỉ xem; trang tạo ẩn (368b23063) | Như vậy | Không ai | Không ai | | | |
| Ngày lập | Chỉ xem, hôm nay | Như vậy | Người lập: máy chủ nhận `request_date` bất kỳ, miễn không sau hôm nay | Không ai (máy đặt) | | Không | Nhỏ, L08 |
| Công ty | Chọn | Chọn trong công ty của người lập | Người lập, Trưởng phòng KD | Như vậy | Nháp, bị trả lại | Không | |
| Thương hiệu | Chọn từ danh mục | Như vậy | Như trên | Như vậy | Như trên | Nháp được; gửi duyệt đòi | |
| Người lập, phòng | Máy lấy theo người lập, chỉ xem | Như vậy | Không ai (máy chủ bỏ qua) | Không ai | | | |
| Người duyệt | Máy xem trước, chỉ xem | Như vậy | Không ai | Không ai | | | |
| Ghi chú | Chữ 500 | Như vậy | Người lập, Trưởng phòng KD | Như vậy | Nháp, bị trả lại | Có | |

### 2.2 Bảng dòng (trang tạo, sửa)

| Ô | Đang là | Nên là (điều 59) | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| Mã hàng | Chọn từ danh mục Sản phẩm | Như vậy | Người lập | Như vậy | Nháp, bị trả lại | Không | |
| Tên, Phân loại, ĐVT, Tên pháp lý | Máy lấy, chỉ xem | Như vậy | Không ai | Không ai | | | |
| SL (thùng) | Số, gõ được | Số, gõ được; gõ thì tính số chai | Người lập | Như vậy | Như trên | Nháp được 0; gửi duyệt đòi lớn hơn 0 | |
| Quy cách (chai một thùng) | **Không có trên bảng**, chỉ sửa trong popup | Số nguyên, gõ được trên bảng, điền sẵn từ danh mục | Người lập | Như vậy | Như trên | Nháp được 0; gửi duyệt đòi | **Lớn, L01** |
| SL (chai, gói) | **Chỉ hiện**, máy nhân | Số, gõ được; gõ thì tính số thùng; là số gốc | Không ai: máy chủ luôn tính `qty_carton × pack_size` | Người lập | Như trên | Như SL thùng | **Lớn, L01, L02** |
| Ngày yêu cầu sẵn kho | Ngày | Như vậy | Người lập | Như vậy | Như trên | Nháp được; gửi duyệt đòi | Nhỏ, L09 (được trước ngày lập) |
| NCC đề xuất | Chọn từ danh mục nơi gia công, xóa được | Như vậy | Người lập | Như vậy | Như trên | Có | |

### 2.3 Popup dòng (trang tạo, sửa; trang chi tiết chỉ xem)

| Ô | Đang là | Nên là | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| Loại yêu cầu | **Chữ tự do 50**, xóa trống được; máy chủ nhận chữ bất kỳ | Chọn *Mới*, *Xử lý*; mã số 1, 2; mặc định *Mới* | Người lập | Như vậy | Nháp, bị trả lại | **Không** | **Vừa, L03** |
| Mã BDM BTP (Kinh doanh chọn) | Chữ tự do 50 | Chọn từ danh mục định mức `tab_bom` có gõ tìm; mã chưa có vẫn gõ được, chỉ nhắc | Người lập | Như vậy | Như trên | Có | Vừa, L07 (cần chốt) |
| Trạng thái NCC duyệt nhãn | Chọn, **người lập tự đổi**; máy chủ nhận số người lập gửi kể cả lúc tạo | Chọn; yêu cầu mới luôn *Chưa duyệt* | Người lập, Trưởng phòng KD | Bên Sản xuất (điều 59: VTBB, Chuyên viên, Quản lý SX) | Từ lúc gửi duyệt tới khi hoàn thành | Không | **Lớn, L04, L06** |
| Khảo sát VTBB | Như trên | Như trên; luôn *Chưa khảo sát* khi mới | Như trên | Như trên | Như trên | Không | **Lớn, L04, L06** |
| Đã dự trù nhãn, mã yêu cầu | Chữ 100, người lập gõ | Chữ; **người ghi là bên Sản xuất** (số phiếu dự trù nhãn do bộ phận Vật tư bao bì lập) | Người lập, Trưởng phòng KD | Cần chốt; đề nghị cùng nhóm người với hai ô trên | Đề nghị: sau khi gửi duyệt | Có | **Lớn, L05 (chưa có trong điều 59)** |
| Đã dự trù BTP, mã yêu cầu | Như trên | Như trên (số phiếu dự trù bán thành phẩm do bộ phận Nguyên liệu lập) | Như trên | Như trên | Như trên | Có | **Lớn, L05** |
| Vật tư khác | Chữ 500 | Như vậy | Người lập | Như vậy | Nháp, bị trả lại | Có | |
| NVL khách mang qua | Chữ 500 | Như vậy | Người lập | Như vậy | Như trên | Có | |
| Giá bán thấp nhất theo CSBH | Số, 4 chữ số lẻ, không âm | Như vậy (chốt 25/12: chỉ ghi nhận) | Người lập | Như vậy | Như trên | Có | |
| Yêu cầu khác | Chữ nhiều dòng 500 | Như vậy | Người lập | Như vậy | Như trên | Có | |
| Số ngày sản xuất; bốn số tiến độ | Máy tính, chỉ xem | Như vậy | Không ai | Không ai | | | |

### 2.4 Hộp thoại của yêu cầu

| Hộp | Ô | Kiểu | Ai | Lệch |
|---|---|---|---|---|
| Hủy yêu cầu | Lý do | Chữ bắt buộc 500, máy chủ kiểm khoảng trắng | Có khóa `cancel` trong phạm vi | |
| Nhân bản | Không có ô | | Có khóa `create` | Máy chủ để trống ngày sẵn kho, hai ô dự trù, duyệt nhãn, khảo sát: đúng |
| Trả lại, Từ chối, Duyệt (bộ máy duyệt) | Ý kiến, lý do | Chữ | Người đang giữ việc duyệt | |

## 3. Đơn hàng sản xuất

Luật chung của máy chủ:
- Ghi cả đơn cần khóa `production_order.write` trong phạm vi, khi đơn chưa gửi duyệt, bị trả lại hoặc bị từ chối.
- Các đường sửa nhanh (đầu đơn, ngày mốc, dòng, lần nhập) mở ở mọi bước, trừ đơn đã đóng hoặc đã hủy. Riêng sửa đầu đơn thì mở cả khi đơn đã đóng, đã hủy (L14).

### 3.1 Đầu đơn (trang tạo, sửa và thẻ Thông tin chung)

| Ô | Đang là | Nên là | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| Mã đơn | Máy cấp, chỉ xem; trang tạo ẩn | Như vậy | Không ai | | | | |
| Ngày đơn | Chỉ xem (hôm nay) | Như vậy | Chuyên viên, Quản lý SX: máy chủ nhận `order_date` khi tạo, sửa cả đơn và sửa nhanh | Không ai, hoặc Quản lý SX có lịch sử | | Không | Nhỏ, L24 |
| Công ty | Chọn | Như vậy | Chuyên viên, Quản lý SX | Như vậy | Khi sửa được cả đơn | Không | |
| Nơi gia công | Chọn từ danh mục nơi gia công đang dùng | Như vậy | Như trên | Như vậy | Như trên | Không | |
| Người phụ trách | Chỉ xem, màn **không có chỗ đổi** | Chọn nhân sự, có lịch sử | Chuyên viên, Quản lý SX: máy chủ nhận `owner_id` ở sửa nhanh, **kể cả đơn đã đóng, đã hủy**; đổi người thì khoản phải trả đổi phòng | Cần chốt; đề nghị Quản lý SX | Đơn chưa đóng | Không | **Vừa, L14** |
| Ghi chú | Chữ 500 (trang sửa) | Như vậy | Chuyên viên, Quản lý SX | Như vậy | Mọi lúc | Có | |
| Diễn giải biến động kế hoạch | Chữ 1000 (thẻ thông tin) | Như vậy | Như trên | Như vậy | Mọi lúc, kể cả đơn đã đóng, đã hủy | Có | Xem L14 |
| Ghi chú NCC | Chữ 500 (thẻ thông tin) | Như vậy | Như trên | Như vậy | Như trên | Có | Xem L14 |
| Ngày gửi đơn NCC | Ngày | Như vậy | Như trên | Như vậy | Đơn đủ duyệt, chưa đóng; không sau hôm nay, không trước ngày đơn | Có (xóa có hộp hỏi) | |
| Ngày NCC xác nhận đủ NVL, Ngày dự kiến có hàng | Ngày | Như vậy | Như trên | Như vậy | Chưa đóng; chưa có ngày gửi thì nhắc | Có | |
| Trạng thái, cảnh báo, các ngày máy lấy | Máy tính, chỉ xem | Như vậy | Không ai (đổi tay ở hộp riêng) | | | | |

### 3.2 Bảng dòng (trang tạo, sửa)

| Ô | Đang là | Nên là | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| Mã hàng | Chọn; dòng từ yêu cầu khóa đúng mã của yêu cầu | Như vậy | Chuyên viên, Quản lý SX | Như vậy | Khi sửa được cả đơn | Không | |
| Quy cách thùng | **Không có ô**. Dòng từ yêu cầu lấy quy cách của yêu cầu; dòng không từ yêu cầu **luôn là 1** (màn không gửi, máy chủ không lấy từ danh mục) | Số nguyên, điền sẵn quy cách của mã như yêu cầu, gõ được | Không ai qua màn; máy chủ nhận `pack_size` nếu gửi | Chuyên viên | Như trên | Không | **Lớn, L11** |
| SL đặt | Số, chỉ gõ chai | Gõ thùng hoặc chai như yêu cầu sau điều 59 | Chuyên viên, Quản lý SX | Như vậy | Như trên | Không, lớn hơn 0 | Vừa, L12 |
| SL mẫu Lab | Số | Như vậy | Như trên | Như vậy | Như trên | Có (0) | |
| Ghi chú dòng | **Màn không có ô** | Bỏ khỏi máy chủ, hoặc thêm ô | Máy chủ nhận `note` | | | | Nhỏ, L23 |

### 3.3 Popup dòng đơn (sau khi lập)

| Ô | Đang là | Nên là | Máy chủ cho ai sửa | Nên cho ai | Sửa lúc nào | Trống | Lệch |
|---|---|---|---|---|---|---|---|
| SL đặt | Số | Như vậy | Chuyên viên, Quản lý SX | Như vậy | Mọi bước trừ đóng, hủy; lúc đang duyệt thì báo người đã duyệt | Không, lớn hơn 0 | **Vừa, L13**: hạ được dưới số đã làm, đã nhận về |
| SL mẫu Lab | Số | Như vậy | Như trên, thêm người đang giữ việc duyệt nhánh Sự cố | Như vậy | Như trên | Có | |
| Quy cách, các lớp số, Yêu cầu khác, ngày sẵn kho | Chỉ xem | Như vậy | Không ai | | | | Quy cách: xem L11 |

### 3.4 Bảy khối bộ phận (khung ghi mở từ Lịch sử phê duyệt)

Luật chung của máy chủ: chỉ người **đang giữ việc duyệt nhánh đó** ghi được, khi nhánh chưa khóa và đơn chưa đóng, chưa hủy. Nhánh duyệt xong là khóa hẳn. Ô kiểm theo kiểu khai ở `tab_production_dept_field`; hiện mọi ô là chữ hoặc ngày, chưa ô nào là chọn hay số.

| Khối | Ô | Đang là | Nên là | Lệch |
|---|---|---|---|---|
| Mọi khối | Trạng thái khối của dòng | Chọn theo bộ trạng thái | Như vậy | |
| Pháp lý | Ngày sản xuất yêu cầu in trên bao bì | Ngày | Như vậy | |
| Pháp lý | Đơn vị sản xuất trên nhãn; Đơn vị nơi gia công bán hàng | Chữ | Chọn từ danh mục công ty hoặc nơi gia công, vẫn gõ được khi chưa có | Vừa, L15 (cần chốt) |
| Pháp lý | Công ty cấu thành; Công ty nhận hóa đơn từ nơi gia công | Chữ | Chọn từ danh mục công ty | Vừa, L15 (cần chốt) |
| Pháp lý | Dòng hóa đơn; Rủi ro phải chấp nhận; Ghi chú | Chữ | Như vậy | |
| Nguyên liệu | Ngày đủ (nội bộ; thuế) | Ngày | Như vậy; **sửa được sau khi đã duyệt** (cần chốt) | Vừa, L16 |
| Nguyên liệu, Vật tư bao bì | Mã bảng định mức (nội bộ; thuế) | Chữ | Chọn từ danh mục định mức, có gõ tìm | Vừa, L15 |
| Nguyên liệu | Ngày sản xuất bán thành phẩm | Ngày | Như vậy | |
| Nguyên liệu | Công thức; Màu bán thành phẩm | Chữ | Như vậy | |
| Nguyên liệu, Vật tư bao bì | Năm ô cấu thành | Chữ | Cần chốt: nếu ghi tỷ lệ thì là số | L15 (cần chốt) |
| Vật tư bao bì | Ngày đủ (nội bộ; thuế) | Ngày | Như Nguyên liệu | Vừa, L16 |
| Vật tư bao bì | Chai, Nắp, Nhãn, NDT, Thùng | Chữ | Như vậy (đổ vào mẫu in) | |
| Giá vốn, Quản lý SX | Ghi chú | Chữ | Như vậy | |
| Sự cố | Sự cố có liên quan; Ghi chú | Chữ | Như vậy (chưa có danh mục sự cố) | |
| Sự cố | SL mẫu Lab | **Chỉ xem trong khung**; sửa phải mở popup dòng | Gõ được ngay trong khung của Sự cố | Nhỏ, L17 |
| QLDL | Mã số chính sách giá | Chữ | Như vậy, hoặc chọn nếu có danh mục chính sách giá | Cần chốt |
| QLDL | Hóa đơn lấy từ nơi gia công | Chữ | Nếu là có hoặc không thì ô chọn | L15 (cần chốt) |

Ai ghi lúc nào:
- Trước khi gửi duyệt: không bộ phận nào ghi được.
- Năm khối song song chỉ ghi được sau khi Pháp lý duyệt xong.
- Nhánh đã duyệt thì không ai sửa được nữa.

Đúng plan 6.4, nhưng xem L16.

### 3.5 Lần nhập kho (bảng trong popup dòng đơn)

Luật chung của máy chủ:
- Cần `production_order.write` trong phạm vi đơn.
- Đơn chưa đóng, chưa hủy. **Không xét đơn đã đủ duyệt hay chưa** (L19).
- Loại của lần đã lưu không đổi được.

| Ô | Đang là | Nên là | Ai sửa | Trống | Lệch |
|---|---|---|---|---|---|
| Loại | Chọn 5 loại | Như vậy | Chuyên viên, Quản lý SX | Không | |
| Ngày | Ngày, không sau hôm nay | Như vậy | Như trên | Không | |
| Kho xuất, Kho nhận | Chỉ xem, máy điền theo loại | Như vậy | Máy điền; **máy chủ nhận số kho máy khách gửi mà không kiểm** | | Vừa, L18 |
| SL (chai, gói) | Số, lớn hơn 0 | Như vậy | Như trên | Không | |
| SL (thùng) | Máy tính | Như vậy | | | |
| Mã lô | Chữ 50 | Như vậy (máy dò lô theo mã hàng và nơi gia công) | Như trên | Có | |
| Ngày sản xuất | Ngày | Như vậy | Như trên | Có | Nhỏ, L20 (được sau hôm nay) |
| Hạn sử dụng; HSD còn lại | Máy tính từ hạn dùng của mã | Như vậy | | | |
| Số hóa đơn | Chữ 255 | Như vậy | Như trên | Có | |
| Ngày hóa đơn | Ngày | Như vậy | Như trên | Có | Nhỏ, L20 |
| Mã yêu cầu test Lab | Chữ 50 | Như vậy | Như trên | Có | Cần chốt, L21 |
| Ngày gửi mẫu Lab; Ngày Lab phản hồi | Ngày | Như vậy | Như trên | Có | Nhỏ, L20 (phản hồi được trước ngày gửi); L21 |
| Kết quả Lab | Chọn: chưa có, Đạt, Không đạt | Như vậy | Như trên | Không (mặc định chưa có) | L21 |
| Phương án khi không đạt | Chọn | Như vậy | Như trên | Không | L21 |
| Biển số; Tài xế | Chữ 30; 100 | Như vậy | Như trên | Có | |
| Ghi chú | Chữ 500 | Như vậy | Như trên | Có | |

### 3.6 Đơn giá và các hộp thoại của đơn

| Chỗ | Ô | Kiểu | Máy chủ cho ai | Lệch |
|---|---|---|---|---|
| Đơn giá gia công của dòng | Đơn giá | Số, 4 chữ số lẻ, xóa được | Có khóa `production_price.write` và đọc được đơn; **không xét phạm vi công ty của khóa đơn giá; sửa được cả khi đơn đã đóng, đã hủy** | Nhỏ, L22 (cần chốt) |
| Đổi trạng thái | Trạng thái mới; Lý do | Chọn hai nhóm; chữ bắt buộc | `approve`; đơn đã hủy cần `cancel` | |
| Hủy đơn, Đóng đơn | Lý do | Chữ bắt buộc 500 | Hủy: `cancel`; Đóng: `write` | |
| Tách đơn | Dòng chọn; Đơn đích | Ô chọn dòng; chọn đơn cùng công ty, cùng nơi gia công | `write` | |
| Bỏ phần còn lại (Chờ lên đơn) | Lý do | Chữ bắt buộc | `approve` | |
| Hoàn lại phần đã bỏ | Không có ô | | `cancel` | |
| Duyệt nhánh | Ý kiến | Chữ không bắt buộc 1000 | Người đang giữ việc duyệt nhánh | |
| Trả lại, Từ chối nhánh | Lý do | Chữ bắt buộc | Như trên | |

## 4. Danh sách chỗ lệch

| Mã | Mức | Chỗ | Lệch | Đề nghị | Điều 59 đã có |
|---|---|---|---|---|---|
| L01 | Lớn | Dòng yêu cầu | Số chai không gõ được; quy cách chỉ sửa trong popup. Lỗi *chưa có quy cách* hiện ở cột số chai, mà cột này không có ô để sửa | Ba ô số trên bảng như điều 59 | Có |
| L02 | Lớn | Máy chủ yêu cầu | Số chai luôn bằng thùng nhân quy cách; không lưu được số chai lẻ thùng | Nhận `qty` là số gốc | Có |
| L03 | Vừa | Loại yêu cầu | Ô chữ tự do, trống được | Ô chọn, mã số, bắt buộc | Có |
| L04 | Lớn | Duyệt nhãn, Khảo sát VTBB | Người lập tự đặt *Đã duyệt*, *Đã khảo sát*, cả khi tạo mới. Sau khi gửi duyệt thì không ai đổi được nữa, nên hai ô không phản ánh được việc thật | Như điều 59 | Có |
| L05 | Lớn | Đã dự trù nhãn, Đã dự trù BTP | Đây là số phiếu dự trù do bên Sản xuất lập, thường sau khi yêu cầu duyệt. Hiện chỉ người lập gõ ở nháp, sau đó khóa | Đưa vào điều 59: cùng nhóm người đổi, cùng thời điểm, có lịch sử. Cần chủ dự án xác nhận ai ghi | **Chưa** |
| L06 | Lớn | Điều 59, máy chủ | Ba nhóm được đổi (VTBB, Chuyên viên, Quản lý SX) đều chỉ có `production_request.read`. Khối bộ phận dựa vào nhánh duyệt của ĐƠN, mà yêu cầu chưa lên đơn thì chưa có nhánh. Bộ quyền chỉ có chín hành động cố định. Máy chủ chưa có cách nhận ra người được đổi | A: khóa mới, ví dụ `production_request_track` với `write`, gán cho ba vai. B: dùng `production_order.write` theo phạm vi công ty, nhưng vai bộ phận VTBB không có khóa này. Nghiêng A | **Chưa nói cách gác** |
| L07 | Vừa | Mã BDM BTP | Chữ tự do, trong khi danh mục định mức đã có mã | Chọn có gõ tìm, mã chưa có vẫn gõ được, chỉ nhắc | Chưa (cần chốt) |
| L08 | Nhỏ | Ngày lập yêu cầu | Màn khóa ngày hôm nay, nhưng máy chủ nhận ngày lùi; ngày lùi làm sai *Số ngày sản xuất* | Máy chủ đặt hôm nay khi tạo, giữ ngày cũ khi sửa | Chưa |
| L09 | Nhỏ | Ngày yêu cầu sẵn kho | Được trước ngày lập, khi đó số ngày sản xuất ra âm | Nhắc khi lưu, chặn khi gửi duyệt (cần chốt) | Chưa |
| L10 | Ghi để biết | Yêu cầu sau duyệt | Không ô nào sửa được, kể cả Yêu cầu khác. Đúng plan: muốn sửa thì nhờ Trưởng phòng trả lại | Giữ | |
| L11 | Lớn | Quy cách dòng đơn | Dòng không từ yêu cầu luôn có quy cách 1, không có ô sửa. Số thùng và mẫu in gửi nơi gia công ra sai | Điền sẵn quy cách của mã (đã có `meta/pack-sizes`), gõ được trên bảng | Chưa |
| L12 | Vừa | SL đặt | Chỉ gõ được chai; yêu cầu sau điều 59 gõ được cả thùng | Cùng cách ba ô như yêu cầu | Chưa |
| L13 | Vừa | Sửa SL đặt | Hạ được dưới số nơi gia công đã làm hoặc đã nhận về; số còn lại ra âm | Chặn dưới số đã nhận về, hoặc nhắc (cần chốt) | Chưa |
| L14 | Vừa | Đầu đơn, sửa nhanh | Máy chủ nhận người phụ trách và ngày đơn cả khi đơn đã đóng, đã hủy. Màn không có ô đổi người phụ trách. Đổi người thì khoản phải trả đổi phòng | Chốt ai đổi người phụ trách (đề nghị Quản lý SX, có ô trên màn); máy chủ chặn đổi người và ngày khi đơn đã đóng hoặc đã hủy, ghi chú vẫn cho | Chưa |
| L15 | Vừa | Ô trong bảy khối | Tên công ty, đơn vị, mã định mức đang là chữ tự do. Có ô có thể là có/không hoặc tỷ lệ | Chọn từ danh mục công ty, nơi gia công, định mức, vẫn cho gõ. Cần chủ dự án nói rõ nội dung từng ô | Chưa |
| L16 | Vừa | Ngày đủ của hai khối | Nhánh duyệt xong là khóa, mà ngày đủ thường biết sau và hay đổi. *Ngày đủ NVL* của đơn đứng yên | Cho bộ phận sửa riêng hai ô ngày đủ sau khi duyệt, có lịch sử (cần chốt; plan 6.4 đang khóa) | Chưa |
| L17 | Nhỏ | Khung Sự cố | Số mẫu Lab chỉ xem trong khung, phải mở popup dòng để sửa | Gõ được trong khung | Chưa |
| L18 | Vừa | Kho của lần nhập | Máy chủ nhận số kho máy khách gửi mà không kiểm kho đó thuộc công ty của đơn hay ở nơi gia công. Chưa rõ luật ghi sổ Kho có chặn không | Máy chủ chỉ nhận kho trong tập điền sẵn, hoặc bỏ qua giá trị gửi lên. Phiếu kiểm thêm ca gửi kho của công ty khác | Chưa |
| L19 | Cần chốt | Lần nhập | Ghi được khi đơn chưa đủ duyệt | Nếu không muốn thì nhắc, không chặn | Chưa |
| L20 | Nhỏ | Ngày trên lần nhập | Ngày sản xuất, ngày hóa đơn được sau hôm nay; ngày Lab phản hồi được trước ngày gửi mẫu | Nhắc | Chưa |
| L21 | Cần chốt | Năm ô Lab | Người có quyền ghi đơn (Chuyên viên) ghi. Nếu kết quả Lab là việc của bộ phận Sự cố hoặc Lab thì đang sai người | Chốt người ghi | Chưa |
| L22 | Nhỏ | Đơn giá gia công | Không xét phạm vi công ty của khóa đơn giá; sửa được khi đơn đã đóng, đã hủy | Xét phạm vi; chốt có chặn sau khi đã lập yêu cầu thanh toán hay không | Chưa |
| L23 | Nhỏ | Ghi chú dòng đơn | Máy chủ nhận nhưng màn không có ô | Bỏ hoặc thêm ô | Chưa |
| L24 | Nhỏ | Ngày đơn | Màn khóa, nhưng máy chủ nhận ngày khi tạo và khi sửa nhanh | Như L08 | Chưa |

Từ bản 0.2: A1 đã chốt cách sửa ở plan điều 61.
- L04 đổi hướng: duyệt nhãn và khảo sát chuyển sang **dòng đơn hàng**; yêu cầu chỉ hiện kết quả tính từ các đơn (điều 59 bản 0.10). Vì vậy L06 hết vướng.
- L05 (plan 0.13): hai ô dự trù chuyển sang dòng đơn hàng; Vật tư bao bì ghi ô nhãn, Nguyên liệu ghi ô BTP, Chuyên viên và Quản lý sản xuất ghi cả hai; yêu cầu chỉ xem. L21: bên Sản xuất ghi Lab như đang chạy.
- L25–L30 ở mục 7 là chỗ mới, chưa chốt.

## 5. Bài học cho phiếu kiểm

Từ bản phiếu kiểm sau, mỗi ô ở mục 7 có thêm ba cột: *ai được sửa*, *sửa lúc nào*, *máy chủ có bỏ qua giá trị của người không được sửa không*. Mỗi ô do bộ phận khác ghi có một ca: người lập gửi thẳng giá trị đó lên máy chủ, mong đợi máy chủ giữ số cũ.

## 6. Ô sửa ở đâu: bảng, popup hay trang

Đây là hiện trạng trên erp-v2 trước khi làm điều 60. Ô nào đánh *đi vòng* là ô người dùng phải rời chỗ đang đứng để sửa.

### 6.1 Yêu cầu sản xuất (nháp, bị trả lại)

| Ô | Bảng | Popup dòng | Trang chi tiết | Trang sửa riêng | Đi vòng |
|---|---|---|---|---|---|
| Công ty, Thương hiệu, Ghi chú | | | Không | Có | Có: phải bấm *Sửa* |
| SL (thùng) | Có | **Không** (chỉ xem) | Không | Có | Có: mở popup thấy số mà không sửa được |
| Quy cách | **Không** | Có | Không | Có | Có: lỗi báo ở cột số chai của bảng, phải mở popup mới sửa |
| SL (chai, gói) | Không ai sửa được | Không | Không | | Có (L01) |
| Ngày yêu cầu sẵn kho | Có | **Không** | Không | Có | Có |
| NCC đề xuất | Có | **Không** | Không | Có | Có |
| Mười ô chữ, giá bán, Loại yêu cầu | Không | Có | Không | Có | Có: phải bấm *Sửa* rồi mở popup |

Sau điều 60, mọi dòng ở bảng này phải sửa được ngay trên trang chi tiết. Ô nào sửa được ở bảng thì sửa được cả ở popup.

### 6.2 Đơn hàng sản xuất

| Ô | Bảng | Popup dòng | Trang chi tiết | Trang sửa riêng | Đi vòng |
|---|---|---|---|---|---|
| Công ty, Nơi gia công | | | Không | Có (khi sửa được cả đơn) | Có: phải bấm *Sửa* |
| Ghi chú đơn | | | **Không** | Có | Có: hai ô chữ kia sửa ngay ở thẻ thông tin, riêng ô này phải bấm *Sửa* |
| Diễn giải biến động kế hoạch, Ghi chú NCC | | | Có, tự lưu khi rời ô | Không | |
| Ba ngày mốc | | | Có, tự lưu khi chọn ngày | Không | |
| Người phụ trách | | | Không | Không | Không sửa được ở đâu (L14) |
| SL đặt, SL mẫu | Có (trang sửa) | Có (trang chi tiết) | | Có | Ở trang chi tiết phải mở popup từng dòng |
| Quy cách dòng | Không | Không | Không | Không | Không sửa được ở đâu (L11) |
| Ghi chú dòng | Không | Không | Không | Không | Không sửa được ở đâu (L23) |
| Ô của bảy khối | | | Khung mở từ Lịch sử phê duyệt | | Đúng plan 6.4 |
| Lần nhập | | Bảng trong popup dòng | | | |

## 7. So với Đơn mua hàng của Thu mua

Đã so trên mã: `procurement/pages/purchase-order-detail-page.tsx` và bộ phận của nó, đặt cạnh trang tạo, sửa, chi tiết của hai chứng từ sản xuất. **Chưa mở hai màn cạnh nhau trên dev**; sẽ làm khi A1 dựng bản điều 60.

| Mã | Mức | Chỗ | Thu mua | Sản xuất | Lý do nghiệp vụ | Đề nghị |
|---|---|---|---|---|---|---|
| L25 | Vừa | Hai người cùng sửa một nháp | **Cũng không có** chốt chặn: lần lưu sau đè lần trước, không báo | Như Thu mua | Không | Ca kiểm A1 yêu cầu cần một chốt mới. Đề nghị: máy khách gửi kèm `updated_at` đã đọc; khác với số đang lưu thì máy chủ trả 409 kèm câu *Phiếu vừa có người sửa, tải lại rồi sửa tiếp*; màn giữ chữ đang gõ |
| L26 | Nhỏ | Thứ tự nút | *Lưu* luôn đứng cuối, sát mép phải | Trang Yêu cầu: *Lưu* đứng đầu. Trang Đơn: *Lưu* đứng cuối | Không | Theo Thu mua cho cả hai |
| L27 | Nhỏ | Gập, mở thẻ | Mọi thẻ gập được, nhớ theo loại chứng từ | Đơn có; trang chi tiết Yêu cầu **không có** | Không | Thêm cho Yêu cầu |
| L28 | Nhỏ | Xóa dòng | Tích chọn nhiều dòng rồi xóa, có hỏi xác nhận | Nút X từng dòng, không hỏi | Không rõ | Chốt một cách cho cả ERP; ít nhất phải hỏi khi dòng đã lưu |
| L29 | Ghi để biết | Nút mở dòng ở chế độ chỉ xem | Hình cây viết cả khi chỉ xem | Điều 60 đổi sang hình con mắt | Điều 60 chủ ý | Thu mua nên đổi theo, hoặc ghi lý do |
| L30 | Vừa | Cách lưu trên một trang | Một nút *Lưu* cho cả ô mở sau khi duyệt (ô nằm trong popup, đi đường lưu chung) | Thẻ thông tin đơn **tự lưu** khi rời ô chữ hoặc chọn ngày; ô khác chờ nút *Lưu* | Có một phần: ngày mốc cần ghi nhanh | Điều 60 ghi *không tự lưu ngầm*. Khi đơn còn nháp, ba ngày mốc và hai ô chữ phải đi chung nút *Lưu*. Sau khi gửi, nếu giữ tự lưu thì ô phải ghi rõ *Tự lưu khi rời ô* và báo đã lưu |

### 7.1 A1 chốt L25–L30 (29/12)

| Mã | Chốt | Người làm |
|---|---|---|
| L25 | Làm. Máy khách gửi kèm `updated_at` đã đọc khi lưu; khác số đang lưu thì máy chủ trả 409, màn giữ chữ đang gõ và cho tải lại | Agent 5 máy chủ; Agent 2 màn Yêu cầu; Agent 6 màn Đơn |
| L26 | Thứ tự nút theo Thu mua: *Lưu* đứng cuối, sát mép phải | Agent 2, Agent 6 |
| L27 | Thêm gập, mở thẻ cho trang chi tiết Yêu cầu | Agent 2 |
| L28 | Giữ nút X từng dòng; dòng đã lưu thì hỏi trước khi xóa, dòng mới thêm chưa lưu thì không hỏi | Agent 2, Agent 6 |
| L29 | Đợt này không sửa Thu mua | |
| L30 | Đơn nháp: mọi ô đi chung nút *Lưu*, không tự lưu. Sau khi gửi: giữ tự lưu, ô ghi rõ *Tự lưu* và báo đã lưu | Agent 6 |

Chỗ giống nhau, đã đúng chuẩn:
- Chỉ sửa được khi *Nháp* hoặc *Bị trả lại* và có quyền.
- *Gửi duyệt* lưu trước rồi mới gửi (Thu mua bao-CR-590).
- Chặn bấm đúp nút gửi.
- Popup dòng đủ mọi ô.
- Ô chỉ xem dùng chung bộ phận `ReadOnlyValue`.

## 8. Người làm từng chỗ (A1 chia ngày 29/12)

| Mã | Máy chủ | Màn | Ghi chú |
|---|---|---|---|
| L01–L03 | Agent 5 (đã rà đạt 2d92d4890) | Agent 2 (đã rà đạt 2f140bfe8) | Điều 59 |
| L04, L05 (bốn ô trên dòng đơn, kết quả đồng bộ về yêu cầu) | Agent 5 | Agent 2 (yêu cầu), Agent 6 (đơn) | Điều 59 bản 0.10, plan 0.13; ca T54, T55, T65, Q43–Q48 |
| L07 | | Agent 2 | Ô chọn có gõ tìm từ danh mục định mức |
| L08, L24 | Agent 3 (A1 chuyển từ Agent 5) | | Máy chủ đặt ngày lập, ngày đơn |
| L09 | Agent 3 (A1 chuyển từ Agent 5) | Agent 2 | Nhắc, không chặn |
| L11, L12 | Agent 5 | Agent 6 | |
| L13, L14 | Agent 3 (A1 chuyển từ Agent 5) | Agent 6 | |
| L15, L16, L18, L20, L22 | Agent 3 (đã rà đạt 162cd870a) | Agent 6 (L16 khung ngày đủ) | |
| L17, L23 | | Agent 6 | |
| L19 | Agent 3 | Agent 6 | Nhắc khi ghi lần nhập lúc đơn chưa đủ duyệt |
| L25 | Agent 5 | Agent 2, Agent 6 | Ca T58 |
| L26, L28 | | Agent 2, Agent 6 | Phần đơn đã rà đạt c6609f749 |
| L27 | | Agent 2 | |
| L30 | | Agent 6 | Đã có chữ *Tự lưu* (c6609f749) |
| Điều 71 (không phải mã L) | Agent 3 (A1 chuyển từ Agent 5) | Agent 2 | Ca T74, T75, NL07 |
| Điều 69 (không phải mã L) | Agent 3, cùng lượt điều 66: tự ghi *Duyệt* khi *Lưu và duyệt*, trừ khối Nguyên liệu; bỏ *Chờ duyệt* khỏi `state_options` | Agent 6 | Ca T70 i |

Hai lỗi phát hiện khi rà, đã có người làm:
- **Lưu đơn nháp là một PUT, một giao dịch.** Agent 5 cho PUT nhận thêm ba ô chữ (`note`, `processor_note`, `plan_change_note`). Đơn nháp và đơn bị trả lại chưa gửi không có ô ngày. Agent 6 bỏ hai PATCH gọi trước PUT. Trước đó, có đổi ngày hoặc ô chữ thì PUT không gửi `updated_at`, nên L25 bị tắt.
- **`material_ready_all_date` luôn trống** (*Ngày đủ NVL (NL, VTBB) của NCC* luôn ghi *Chưa đủ*): Agent 3 sửa theo plan 18.2, lấy ngày muộn nhất trong các ngày đủ của hai khối.
