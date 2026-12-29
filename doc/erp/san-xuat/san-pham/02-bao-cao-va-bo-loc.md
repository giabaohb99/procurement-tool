# 02. Báo cáo và bộ lọc của phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 10/12/2026 | NSU209 (A1 Điều phối) | Hiệu lực (chủ dự án cho dựng cơ sở dữ liệu ngày 10/12/2026, sửa dần khi làm) | Cấp số CR khi bắt đầu làm |

Thuộc bộ tài liệu [Sản phẩm của phân hệ Sản xuất gia công](README.md).

## Mục đích

Liệt kê **mọi câu hỏi mà dữ liệu Sản phẩm phải trả lời được**: ai hỏi, lọc theo gì, xếp theo gì, hiện cột nào, đọc bảng nào.
Đây là căn cứ để chốt cột và **chỉ mục** ở [tệp cơ sở dữ liệu](01-co-so-du-lieu.md) mục 10: bộ lọc nào không có ở đây thì
không đánh chỉ mục cho nó; báo cáo nào thêm sau phải thêm dòng ở đây trước rồi mới thêm chỉ mục.

Tệp này **chưa thiết kế màn hình** (bố cục, nút, ô nhập viết sau khi cơ sở dữ liệu được duyệt). Nó chỉ chốt *dữ liệu vào và
ra* của từng báo cáo.

## Mục lục

1. [Nguồn tham khảo](#1-nguồn-tham-khảo)
2. [Quy ước chung của bộ lọc](#2-quy-ước-chung-của-bộ-lọc)
3. [Danh sách 16 báo cáo](#3-danh-sách-16-báo-cáo)
4. [Chi tiết từng báo cáo](#4-chi-tiết-từng-báo-cáo)
5. [Bộ lọc dùng chỉ mục nào](#5-bộ-lọc-dùng-chỉ-mục-nào)
6. [Báo cáo trên Sheets chưa làm ở phần này](#6-báo-cáo-trên-sheets-chưa-làm-ở-phần-này)
7. [Điều cần chốt](#7-điều-cần-chốt)

## 1. Nguồn tham khảo

| Nguồn | Lấy gì |
|---|---|
| [Danh mục báo cáo trên Sheets](../chuc-nang/04-danh-muc-bao-cao.md) (196 dòng) | Các sheet báo cáo, phiếu in liên quan tới mã, định mức, pháp lý: dòng số 4, 17, 18, 62, 65, 78, 91 |
| [Tài liệu chức năng Sản phẩm](../chuc-nang/11-san-pham.md) | Tính năng tra cứu: SX-SP-01, 14, 16, 18, 34, 37, 39, 41, 52, 53 |
| Tệp đang chạy *Quản lý nhãn mác IDA GROUP* ([kiểm kê sheet và cột](../nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md)) | Cách phòng đang lọc trên các sheet DANH SÁCH TỔNG, DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN (bộ lọc của Sheets trên từng cột) |
| Tệp đang chạy *Pháp lý sản phẩm (chung)* | Các cột cảnh báo hạn, hiện trạng kinh doanh, hình thức sở hữu |
| [Luồng thật của đơn](../nghien-cuu/31-don-hang-gia-cong-ban-0-4.md) mục 12 | Dòng yêu cầu sản xuất cần kéo gì từ mã (thẻ sản phẩm) |

Tệp *Quản lý nhãn mác IDA GROUP* được kiểm kê ở tài liệu nghiên cứu 21 theo bản nhận 26/11/2026 (11.150 mã hàng); bản chép
08/12/2026 đã lên khoảng 11.800 mã. Trước khi viết phần màn hình cần soát lại tài liệu 21 theo bản mới (mục 7).

## 2. Quy ước chung của bộ lọc

1. **Lọc, xếp, phân trang tại máy chủ.** Mặc định 50 dòng một trang. Ô trống xuống cuối ở cả hai chiều xếp; luôn có khóa phụ
   `id`.
2. **Ô lọc kiểu chọn cho chọn nhiều giá trị** (nhiều trạng thái, nhiều thương hiệu). Trong một ô là *hoặc*, giữa các ô là *và*.
3. **Ô tìm chữ** tìm không dấu trên mã, tên, tên nhãn hiệu, tên trên hóa đơn, mã và tên hàng hóa cũ; gõ từ 2 ký tự. Tìm bằng
   `LIKE` trên cột `search_text`, không dùng chỉ mục toàn văn.
4. **Thương hiệu có lựa chọn *Dùng chung*** (mã không gắn thương hiệu).
5. **Bộ lọc nằm trên đường dẫn** của màn để gửi cho người khác; **Xuất Excel** dùng đúng bộ lọc và thứ tự đang xem.
6. **Cột trạng thái xếp theo dòng đời**, không theo chữ cái.
7. Trạng thái pháp lý hiện trên mã là giá trị **tính lúc đọc** theo một hàm duy nhất (mục 6.8 của tệp cơ sở dữ liệu); lọc và
   xếp theo cột này bằng cách nối với bảng dẫn xuất gom giấy tờ theo hồ sơ pháp lý. Kiểm pháp lý **chỉ cảnh báo, không chặn**.
8. Chỗ nào cần **chọn bản định mức** đều gọi hàm ở mục 6.6 của tệp cơ sở dữ liệu; chỗ nào **tính lượng** đều gọi hàm ở mục 6.7.
9. 16 báo cáo này là màn của phần Sản phẩm, không phải báo cáo của phân hệ Báo cáo, nên không cần khóa xem từng báo cáo.

## 3. Danh sách 16 báo cáo

| Mã | Báo cáo | Ai dùng | Thay sheet / tính năng | Loại |
|---|---|---|---|---|
| B01 | Danh sách mã | Mọi bộ phận | DANH SÁCH TỔNG, DM VTBB · SX-SP-01, 52 | Danh sách |
| B02 | Tra vật tư theo tính chất | Điều phối VTBB, Thiết kế, Kinh doanh | DM CHAI, DM THÙNG, DM TÚINHÃN · SX-SP-04 | Danh sách |
| B03 | Thẻ sản phẩm | Kinh doanh, Điều phối (khi lên yêu cầu sản xuất) | Các cột tự kéo trên phiếu yêu cầu và sheet ĐIỀU PHỐI | Tra một mã |
| B04 | Phiếu định mức của một mã | QLDL, Điều phối, nơi gia công | Danh mục số 62, 65, 78 · SX-SP-37 | Phiếu in |
| B05 | Danh sách định mức | QLDL, Điều phối | Sheet định mức (*Bang chi tiet dinh muc*, *BDM VTBB*) | Danh sách |
| B06 | Vật tư dùng ở đâu | Điều phối VTBB, Thu mua, Thiết kế | SX-SP-39 (hiện lọc tay trên sheet định mức) | Tra ngược |
| B07 | Các mã cùng ruột | Điều phối, Kinh doanh | Cột nguyên liệu trên DANH SÁCH TỔNG | Tra ngược |
| B08 | Lịch sử phiên bản định mức | QLDL, QLSX | SX-SP-34 (hiện không có) | Lịch sử |
| B09 | Mã chưa đủ điều kiện lên đơn | QLDL, Điều phối, Pháp lý, Thiết kế | Các cột cảnh báo trên sheet ĐIỀU PHỐI (mới có tiêu đề) · SX-SP-41 | Cảnh báo |
| B10 | Tên pháp lý và hạn giấy tờ | Pháp lý, Điều phối, Kinh doanh | Danh mục số 17 (PHÁP LÝ SẢN PHẨM) · SX-SP-18 | Danh sách |
| B11 | Giấy tờ sắp hết hạn và mã bị ảnh hưởng | Pháp lý, QLSX | Cột cảnh báo hạn trên sheet pháp lý | Cảnh báo |
| B12 | Nơi gia công được phép | Pháp lý, Điều phối | Danh mục số 18 (ĐỦ ĐK SX, BB), phần theo tên pháp lý | Ma trận |
| B13 | Tra ngược mã nhà cung cấp | Điều phối, Kho, Kế toán | Sheet đồng bộ mã với nơi gia công · SX-SP-14 | Tra ngược |
| B14 | Đối chiếu với định mức bao bì cũ | QLDL, người giữ cụm Giá nguyên vật liệu | Không có; dùng trong lúc hai nguồn song song | Đối chiếu, tạm thời |
| B15 | Nhật ký xem và sửa | Quản trị, QLSX | SX-SP-53 | Nhật ký |
| B16 | Dữ liệu chưa sạch | QLDL, Thiết kế, Thu mua | Báo cáo lệch sau khi nạp | Cảnh báo |

## 4. Chi tiết từng báo cáo

Cột *Truy vấn* trỏ tới bảy truy vấn T1 đến T7 ở mục 10.3 của tệp cơ sở dữ liệu.

### B01. Danh sách mã

| | |
|---|---|
| Bộ lọc | Loại mã · phân loại · thương hiệu (có *Dùng chung*) · trạng thái sử dụng · trạng thái thiết kế · trạng thái pháp lý (chín giá trị hiện trên mã) · tên pháp lý · có hay chưa có định mức hiệu lực · có quản tồn · ô tìm chữ |
| Xếp | Mặc định theo mã. Xếp được: mã, tên, phân loại, thương hiệu, trạng thái sử dụng, trạng thái thiết kế, ngày sửa |
| Cột | Ảnh đại diện · mã · tên · tên nhãn hiệu · loại mã · phân loại · đơn vị tồn · thương hiệu · tên pháp lý · ba trạng thái · có định mức · ngày sửa |
| Bảng đọc | `tab_product`; nối `tab_product_brand`, `tab_legal_name`, `tab_item_group`; một truy vấn gom cho hạn giấy tờ, một cho *có định mức* của các mã trong trang |
| Truy vấn | T1, T2 |
| Quyền | `product.read`; xuất `product.export` |
| Ghi chú | Đường đọc của Thu mua mặc định chỉ thấy loại mã 0, 1, 2 (mục 11.1 của tệp cơ sở dữ liệu); màn này truyền tham số để thấy mọi loại |

### B02. Tra vật tư theo tính chất

| | |
|---|---|
| Bộ lọc | Phân loại (**bắt buộc chọn trước**) → màn bày các ô tính chất của phân loại đó. Ô kiểu chọn: chọn nhiều giá trị (cổ 45, cổ 47). Ô kiểu số: *từ … đến …* kèm đơn vị (dung tích 450 đến 500 ml). Ô có / không. Thêm: thương hiệu, trạng thái sử dụng, ô tìm chữ |
| Xếp | Mặc định theo mã. Xếp được theo **một** tính chất kiểu số đang lọc (dung tích tăng dần) |
| Cột | Mã · tên · các tính chất của phân loại (mỗi tính chất một cột) · thương hiệu · trạng thái thiết kế · ảnh |
| Bảng đọc | `tab_product`, `tab_attribute_value`, `tab_item_group_attribute` (biết cột nào cần hiện) |
| Truy vấn | T3. Giá trị tính chất của các mã trong trang lấy bằng một truy vấn `IN` |
| Quyền | `product.read` |
| Ghi chú | Số so theo đơn vị gốc: người lọc gõ 0,5 l thì máy chủ đổi thành 500 ml. Tính chất kiểu chọn do người dùng tự tạo (ví dụ *Khoảng dung tích*) lọc như ô chọn thường. Ô có / không có ba lựa chọn: có, không, chưa ghi. Xếp theo một tính chất số là ngoại lệ được nối một lần với bảng giá trị |

### B03. Thẻ sản phẩm

Không phải màn báo cáo: là **một lần đọc** trả đủ thông tin của một mã cho dòng yêu cầu sản xuất và cho trang chi tiết mã.

| | |
|---|---|
| Đầu vào | Mã (hoặc id); tùy chọn: nơi làm, mã định mức |
| Trả về | Mã, tên, tên nhãn hiệu, thương hiệu, đơn vị tồn · tên pháp lý, các hồ sơ pháp lý áp cho mã và tình trạng hạn (kèm cờ *đang gia hạn*) · ba trạng thái · bản định mức được chọn: quy cách thùng, quy cách hộp, các dòng thành phần kèm bên lo · các nơi được phép làm · các bản định mức hiệu lực khác để đổi |
| Chọn bản | Theo mục 6.6 của tệp cơ sở dữ liệu. Không truyền nơi làm: mã chỉ có một bản mặc định thì lấy bản đó, có nhiều thì trả danh sách để người dùng chọn |
| Bảng đọc | `tab_product`, `tab_bom`, `tab_bom_line`, `tab_legal_name`, `tab_legal_record`, `tab_legal_record_scope`, `tab_legal_document` |
| Truy vấn | T4 (số truy vấn cố định, không tăng theo số dòng định mức) |
| Quyền | `product.read`; phần dòng định mức cần `bom.read`, thiếu quyền thì trả quy cách thùng mà không trả dòng; phần nơi được phép cần một trong hai `bom.read`, `legal_name.read` |
| Ghi chú | Mẫu kết quả ở khối `production_card_example` của [tệp dữ liệu mẫu](du-lieu/mau-san-pham.json) |

### B04. Phiếu định mức của một mã

| | |
|---|---|
| Đầu vào | Mã định mức; hoặc mã sản phẩm + nơi làm (lấy bản mặc định) |
| Tùy chọn | Bung một tầng hay mọi tầng · nhân theo số lượng cần làm, theo công thức ở mục 6.7 của tệp cơ sở dữ liệu |
| Cột | Vai của dòng · mã thành phần · tên · đơn vị · lượng cho một đơn vị (hoặc cho một thùng) · hao hụt · bên lo · ghi chú |
| Đầu phiếu | Mã định mức, phiên bản, trạng thái, mã và tên sản phẩm, tên pháp lý, nơi làm, quy cách thùng, ngày hiệu lực |
| Bảng đọc | `tab_bom`, `tab_bom_line`, `tab_product`, `tab_unit` |
| Truy vấn | T4 cho một tầng; T5 cho mọi tầng |
| Quyền | `bom.read`; in `bom.print`. Bản có dòng nguyên liệu, phụ gia thì ghi nhật ký xem |
| Ghi chú | Phiếu in gửi nơi gia công **không in cột giá** và không in tầng công thức của ruột trừ khi người in chọn |

### B05. Danh sách định mức

| | |
|---|---|
| Bộ lọc | Trạng thái · nơi làm (có *Dùng chung*) · mục đích (nội bộ, thuế) · công ty (bản thuế) · loại mã của sản phẩm được làm ra · là bản mặc định · có dòng chưa có mã · là bản thay của bản khác · sửa trong khoảng ngày · ô tìm theo mã định mức, mã và tên sản phẩm |
| Xếp | Mặc định theo ngày sửa mới nhất. Xếp được: mã định mức, mã sản phẩm, nơi làm, trạng thái, ngày hiệu lực |
| Cột | Mã định mức · mã và tên sản phẩm · phiên bản · trạng thái · mặc định · nơi làm · quy cách thùng · số dòng · số dòng chưa có mã · hiệu lực từ, đến · người sửa, ngày sửa |
| Bảng đọc | `tab_bom`; nối `tab_product`, `tab_supplier`; số dòng lấy bằng một truy vấn gom theo các bản trong trang |
| Truy vấn | Lọc trên chỉ mục `(processor_id, status)`, `(updated_at)`, unique `(product_id, version_no)` |
| Quyền | `bom.read`; xuất `bom.export` |

### B06. Vật tư dùng ở đâu

| | |
|---|---|
| Đầu vào | Một mã bất kỳ (vật tư, nguyên liệu, ruột) |
| Bộ lọc | Chỉ bản hiệu lực (mặc định có) · chỉ bản mặc định · nơi làm · thương hiệu của sản phẩm · tra một tầng hay lên tới thành phẩm |
| Cột | Mã và tên sản phẩm dùng nó · thương hiệu · mã định mức · nơi làm · vai của dòng · lượng · đơn vị · bên lo · trạng thái sử dụng của sản phẩm |
| Bảng đọc | `tab_bom_line`, `tab_bom`, `tab_product` |
| Truy vấn | T6; lên nhiều tầng thì đệ quy ngược theo `product_id` của bản định mức |
| Quyền | `bom.read` |
| Ghi chú | Dùng khi ngưng một vật tư, đổi mẫu nhãn, hết hàng một loại chai: biết ngay mã hàng nào bị ảnh hưởng |

### B07. Các mã cùng ruột

| | |
|---|---|
| Đầu vào | Một mã hàng, hoặc một mã ruột |
| Cột | Mã hàng · tên · thương hiệu · tên pháp lý · lượng ruột cho một đơn vị · quy cách thùng · nơi làm |
| Bảng đọc | `tab_bom_line` (dòng vai ruột), `tab_bom`, `tab_product` |
| Truy vấn | Ruột đã có mã: T6 theo `component_id`. Ruột chưa có mã: theo `same_as_product_id` |
| Quyền | `bom.read` |
| Ghi chú | Phục vụ gom đơn cùng ruột khi đặt nơi gia công phối một mẻ |

### B08. Lịch sử phiên bản định mức

| | |
|---|---|
| Đầu vào | Một mã sản phẩm (tùy chọn: nơi làm), hoặc một bản định mức |
| Cột | Số thứ tự bản · mã định mức · thay bản nào · nơi làm · quy cách thùng · trạng thái · mặc định · người lập, ngày lập · ghi chú |
| Cách xếp | Gom theo **chuỗi thay thế** (`replaces_bom_id`): mỗi chuỗi là lịch sử của một định mức, bản mới nhất trên cùng |
| Thao tác | Chọn hai phiên bản để **so từng dòng**: dòng thêm, dòng bỏ, dòng đổi lượng, đổi mã, đổi bên lo |
| Bảng đọc | `tab_bom`, `tab_bom_line` |
| Truy vấn | Mọi bản của mã theo unique `(product_id, version_no)`, ghép chuỗi ở mã Python (mỗi mã chỉ vài bản) |
| Quyền | `bom.read` |

### B09. Mã chưa đủ điều kiện lên đơn

| | |
|---|---|
| Bộ lọc | Loại thiếu (chọn nhiều): chưa có định mức hiệu lực · định mức có dòng chưa có mã · chưa gắn tên pháp lý · chưa có hồ sơ pháp lý áp dụng · giấy tờ hết hạn hoặc thiếu · thiết kế chưa duyệt hoặc cần in lại · tạm ngưng · thiếu đơn vị tồn · dòng thể tích thiếu tỷ trọng · dòng ghim bản định mức đã hết hiệu lực. Thêm: thương hiệu, loại mã (mặc định thành phẩm), ô tìm |
| Định nghĩa | Xét trên **các bản mặc định** của mã. *Dòng chưa có mã* chỉ tính dòng không có mã thành phần mà bên lo **không phải** nơi gia công (dòng nơi gia công lo được phép không có mã) |
| Xếp | Mặc định theo mã. Xếp theo số điều thiếu là tùy chọn, tính sau khi lọc |
| Cột | Mã · tên · thương hiệu · từng điều thiếu một cột đánh dấu · bộ phận cần xử lý (QLDL, Pháp lý, Thiết kế) |
| Bảng đọc | `tab_product`, `tab_bom`, `tab_bom_line`, `tab_legal_record`, `tab_legal_record_scope`, `tab_legal_document` |
| Truy vấn | Mỗi điều thiếu là một điều kiện `NOT EXISTS` hoặc `EXISTS` riêng trên chỉ mục; số đếm trên đầu màn chạy từng điều một |
| Quyền | `product.read` |
| Ghi chú | Cùng bộ luật này được yêu cầu sản xuất gọi lại cho **một mã** lúc chọn mã, để cảnh báo ngay tại dòng |

### B10. Tên pháp lý và hạn giấy tờ

| | |
|---|---|
| Một dòng là | Một **pháp lý** kèm hồ sơ duy nhất của nó (duoc-CR-919). Nhiều pháp lý trùng tên hiện nhiều dòng, gom theo tên |
| Bộ lọc | Loại · hiện trạng kinh doanh · hình thức sở hữu · hình thức cung ứng · bên của hồ sơ (bên cho thuê, bên nhận thuê tên) · phạm vi: thương hiệu, công ty, nơi gia công · tình trạng hạn (không có giấy tờ, còn hạn, sắp hết hạn, thiếu ngày, hết hạn đang gia hạn, hết hạn) · công ty nhận hóa đơn · ô tìm theo tên, hoạt chất, tên các bên |
| Xếp | Mặc định theo tên rồi thứ tự tạo. Xếp được: tên, loại, hiện trạng, tình trạng hạn (theo mức xấu), ngày hết hạn gần nhất |
| Cột | Tên pháp lý · mã pháp lý (trong tệp Excel) · các bên · loại · hoạt chất · hiện trạng · hình thức sở hữu · tình trạng hạn · ngày hết hạn gần nhất · phạm vi (hoặc *không giới hạn*) · số mã đang dùng hồ sơ này |
| Mở một dòng | Các bên · giấy tờ (loại, số, ngày cấp, từ, đến, đang gia hạn; cả giấy đã ngưng) · phạm vi áp dụng · **các mã mà hồ sơ này áp cho** |
| Bảng đọc | `tab_legal_name`, `tab_legal_record`; gom theo trang trên `tab_legal_record_party`, `tab_legal_document`, `tab_legal_record_scope`, `tab_product` |
| Truy vấn | Nối tên với hồ sơ; tình trạng hạn lấy từ bảng dẫn xuất gom giấy tờ theo `legal_record_id` (mục 6.8 của tệp cơ sở dữ liệu); tìm chữ bằng `LIKE` (vài trăm dòng); các số đếm gom bằng `IN` |
| Quyền | `legal_name.read`; xuất `legal_name.export` |

### B11. Giấy tờ sắp hết hạn và mã bị ảnh hưởng

| | |
|---|---|
| Bộ lọc | Hết hạn trong N ngày tới (mặc định 180) · đã hết hạn · đang gia hạn · thiếu ngày · loại giấy · nơi gia công · thương hiệu · chỉ hồ sơ đang kinh doanh (mặc định có) |
| Xếp | Mặc định theo ngày hết hạn gần nhất trước |
| Cột | Tên pháp lý · các bên · loại giấy · số · ngày hết hạn · còn bao nhiêu ngày · đang gia hạn và ghi chú gia hạn · số mã bị ảnh hưởng · số mã đang có đơn chạy (thêm khi có yêu cầu sản xuất) |
| Bảng đọc | `tab_legal_document`, `tab_legal_record`, `tab_legal_record_scope`, `tab_legal_name`, `tab_product` |
| Truy vấn | T7. *Mã bị ảnh hưởng* là mã mang tên pháp lý đó, thuộc phạm vi của hồ sơ, và **không còn hồ sơ nào khác còn hạn** áp cho nó (mã còn một hồ sơ khác còn hạn thì không tính là bị ảnh hưởng) |
| Quyền | `legal_name.read` |
| Ghi chú | Chỉ xét giấy đang dùng. Báo cáo này để **nhắc việc gia hạn**, không chặn đơn. *Hôm nay* tính theo giờ Việt Nam. *Thông báo tiếp nhận hợp quy* cũng xét hạn; mỗi dòng hiện rõ loại giấy, vì với dữ liệu thật phần lớn giấy hết hạn là loại này |

### B12. Nơi gia công được phép

| | |
|---|---|
| Bộ lọc | Ô tìm (`q`: nơi gia công, tên pháp lý, ghi chú) · nơi gia công · quan hệ (sở hữu, phân phối, thuê tên, nhận ủy quyền) · loại tên pháp lý · hiện trạng kinh doanh |
| Hai chiều xem | Theo nơi gia công: nơi này được làm những tên nào, theo hồ sơ nào. Theo tên pháp lý: tên này làm được ở đâu |
| Cột | Nơi gia công · tên pháp lý · bên được dùng tên · quan hệ · tình trạng hạn của hồ sơ · ghi chú |
| Bảng đọc | `tab_legal_record_scope` (các dòng có nơi gia công), `tab_legal_record`, `tab_legal_name`, `tab_supplier` |
| Truy vấn | Theo chỉ mục `(supplier_id)` hoặc `(legal_record_id)` của bảng phạm vi |
| Quyền | Một trong hai `legal_name.read`, `bom.read` (**không** nhận `supplier.read`). Lõi đã làm ở duoc-CR-816: `GET /api/allowed-processors` (xếp tại máy chủ theo nơi gia công, tên pháp lý, số hồ sơ), ô chọn `GET /api/processors/options`, thẻ trả `allowed_processors` |
| Ghi chú | Hồ sơ **không có dòng nơi gia công nào** là không giới hạn nơi làm; báo cáo hiện các hồ sơ đó ở một nhóm riêng |

### B13. Tra ngược mã nhà cung cấp

| | |
|---|---|
| Bộ lọc | Nhà cung cấp hoặc nơi gia công · mã bên họ (gõ đúng hoặc gõ đầu mã) · mã của mình · tình trạng hàng (thường, lỗi, đổ thu) · trạng thái cặp mã (chờ duyệt, đã duyệt, ngưng) |
| Xếp | Mặc định theo nhà cung cấp rồi mã bên họ |
| Cột | Nhà cung cấp · mã bên họ · tên bên họ · mã của mình · tên · đơn vị bên họ · hệ số quy đổi · tình trạng hàng · trạng thái · người duyệt |
| Bảng đọc | `tab_product_supplier_code`, `tab_product`, `tab_supplier` |
| Truy vấn | Hai cột đầu của unique `(supplier_id, supplier_item_code, …)`; theo mã của mình dùng `(product_id, supplier_id)` |
| Quyền | Một trong hai `bom.read`, `supplier.read` (không dùng `product.read` vì đó là quyền của mọi tài khoản). Duyệt cặp mã: `product.approve` |
| Ghi chú | Hàm `resolve_supplier_item` dùng đúng truy vấn này để **tự đổi mã** khi nạp tệp của nơi gia công: chỉ dùng cặp đã duyệt, bỏ qua mã bên họ rỗng |

### B14. Đối chiếu với định mức bao bì cũ

| | |
|---|---|
| Bộ lọc | Loại lệch: chỉ có ở bảng cũ · chỉ có ở bảng chung · khác mã thành phần · khác quy cách thùng · vai có nhiều dòng ở bảng chung · dòng do khách hoặc nơi gia công lo · mã chỉ có bản mặc định theo nơi làm cụ thể |
| Cột | Mã hàng · vai (chai, nắp, nhãn, nhãn dán thùng, thùng) · mã ở bảng cũ · mã ở bảng chung · quy cách thùng hai bên |
| Bảng đọc | `tab_packaging_bom`, `tab_packaging_bom_part`, `tab_bom` (bản mặc định, nội bộ), `tab_bom_line` (vai 1 đến 5) |
| Truy vấn | Chọn bản theo mục 6.6; khớp mã hàng bằng hàm chuẩn hóa mã của đường nhập Excel cũ; nối theo số vai; chạy theo yêu cầu |
| Quyền | `bom.read` |
| Ghi chú | **Tạm thời**: bỏ khi Giá nguyên vật liệu chuyển sang đọc bảng chung (mục 11.2 của tệp cơ sở dữ liệu) |

### B15. Nhật ký xem và sửa

| | |
|---|---|
| Bộ lọc | Đối tượng (mã, định mức, tên pháp lý, giấy tờ, cặp mã nhà cung cấp, tính chất) · một bản ghi cụ thể · người làm · hành động (tạo, sửa, đổi trạng thái, duyệt, xem, xuất) · khoảng ngày |
| Xếp | Mới nhất trước |
| Cột | Lúc · người · hành động · đối tượng · trường đổi · giá trị cũ · giá trị mới · ghi chú |
| Bảng đọc | Ba bảng nhật ký sẵn có: nhật ký thay đổi, nhật ký hành động, nhật ký xuất tệp |
| Truy vấn | Theo chỉ mục bảng + id sẵn có. Lịch sử của một mã thấy cả thay đổi ở bảng con nhờ dòng hành động tóm tắt ghi ở cấp mã (mục 9 của tệp cơ sở dữ liệu) |
| Che | Người không có `bom.read` không thấy giá trị cũ và mới của dòng định mức (che lúc đọc, kèm `mask_reason`); câu cặp mã nhà cung cấp cần `bom.read` hoặc `supplier.read`; câu `legal_change` cần `legal_name.read` |
| Quyền | Trong trang chi tiết: ai xem được bản ghi thì xem được lịch sử của nó. Màn tổng: quyền xem nhật ký sẵn có. **Lõi đã làm ở duoc-CR-816:** `GET /api/product-history` (mã, bản định mức, tên pháp lý), quyền theo loại đối tượng |

### B16. Dữ liệu chưa sạch

| | |
|---|---|
| Bộ lọc | Loại lỗi (chọn nhiều): mã chưa có loại mã · chưa có phân loại · chưa có đơn vị tồn · đơn vị chưa có nhóm · mã thuộc phân loại có ô gán sẵn mà chưa điền ô nào · chai và nắp trong cùng định mức lệch cổ · số chai một thùng của mã thùng khác quy cách thùng của định mức · giá trị tính chất mồ côi |
| Cột | Mã · tên · loại lỗi · chi tiết · bộ phận cần soát |
| Bảng đọc | `tab_product`, `tab_unit`, `tab_attribute_value`, `tab_item_group_attribute`, `tab_bom`, `tab_bom_line` |
| Truy vấn | Chạy theo yêu cầu (sau mỗi lần nạp và khi soát định kỳ); được phép quét cả bảng vì không phải màn dùng hằng ngày |
| Quyền | `product.read` |
| Ghi chú | Khác B09: B09 hỏi *mã này lên đơn được chưa*, B16 hỏi *dữ liệu danh mục sai ở đâu* |

## 5. Bộ lọc dùng chỉ mục nào

Bảng đối chiếu ngược: mỗi bộ lọc dùng hằng ngày rơi vào một chỉ mục ở mục 10.2 của tệp cơ sở dữ liệu.

| Bộ lọc | Báo cáo | Chỉ mục |
|---|---|---|
| Loại mã, đang dùng, xếp theo mã | B01, B09 | `tab_product (item_role, is_active, code)` |
| Phân loại | B01, B02 | `tab_product (item_group_id, is_active, code)` |
| Thương hiệu | B01, B02, B06 | `tab_product (brand_id, item_role)` |
| Tên pháp lý của mã | B01, B10, B11 | `tab_product (legal_name_id)` |
| Trạng thái sử dụng, thiết kế | B01, B09 | `tab_product (biz_status, design_status)` |
| Tính chất kiểu chọn | B02 | `tab_attribute_value (attribute_id, value_option_id, source_type, source_id)` |
| Tính chất kiểu số | B02 | `tab_attribute_value (attribute_id, value_num, source_type, source_id)` |
| Các bản định mức của một mã | B03, B04, B08, B09 | unique `tab_bom (product_id, version_no)` |
| Bản mặc định của một bộ | B03, B04 | unique `tab_bom (default_slot, processor_key, purpose, company_key)` |
| Nơi làm | B05, B06 | `tab_bom (processor_id, status)` |
| Xếp theo ngày sửa | B05 | `tab_bom (updated_at)` |
| Mã thành phần | B06, B07, B14 | `tab_bom_line (component_id, line_role, bom_id)` |
| Cùng ruột chưa có mã | B07 | `tab_bom_line (same_as_product_id)` |
| Chỗ ghim bản tầng dưới | B09 | `tab_bom_line (component_bom_id)` |
| Hiện trạng của hồ sơ pháp lý | B10, B12 | `tab_legal_record (biz_status)`, `(legal_name_id, record_no)` |
| Loại tên pháp lý | B10 | `tab_legal_name (category)` |
| Ngày hết hạn | B10, B11 | `tab_legal_document (valid_to)`, `(legal_record_id, doc_type)` |
| Phạm vi của hồ sơ: thương hiệu, công ty, nơi gia công, mã | B10, B11, B12 | `tab_legal_record_scope (brand_id)`, `(company_id)`, `(supplier_id)`, `(product_id)` |
| Bên của hồ sơ | B10 | `tab_legal_record_party (company_id)`, `(supplier_id)`; tìm theo tên bên bằng `LIKE` |
| Nhà cung cấp + mã bên họ | B13 | unique `tab_product_supplier_code (supplier_id, supplier_item_code, …)` |
| Trạng thái cặp mã | B13 | `tab_product_supplier_code (status)` |

Bộ lọc **không có chỉ mục riêng** và lý do:

| Bộ lọc | Lý do |
|---|---|
| Ô tìm chữ | `LIKE` trên `search_text`, quét bảng; ở 40.000 dòng vẫn trong ngưỡng. Không dùng chỉ mục toàn văn vì bẫy từ dừng (mục 10.1 của tệp cơ sở dữ liệu) |
| Có định mức hay chưa | Điều kiện `EXISTS` đi trên unique của `tab_bom` |
| Tình trạng hạn ở B01, B10 | Bảng dẫn xuất gom từ khoảng 2.000 giấy tờ |
| Các loại lỗi của B16, B14 | Chạy theo yêu cầu |

## 6. Báo cáo trên Sheets chưa làm ở phần này

Các dòng của [danh mục báo cáo](../chuc-nang/04-danh-muc-bao-cao.md) có liên quan tới sản phẩm nhưng **thuộc giai đoạn khác**;
bảng đã thiết kế không cản việc làm chúng sau.

| Dòng danh mục | Sheet | Vì sao chưa | Làm ở đâu |
|---|---|---|---|
| 4 | 31 › PHÁP LÝ | Theo từng đơn, không theo mã | Giai đoạn Yêu cầu sản xuất; đọc dữ liệu của B10, B12 |
| 18, 19 | 34 › ĐỦ ĐK SX, BB; DUYỆT ĐƠN HÀNG | Theo từng đơn | Giai đoạn Yêu cầu sản xuất |
| 75 | 11 › Phiếu in LSX | Cần đơn và số lượng | Giai đoạn Nối đơn với kho; dùng phép bung của B04 |
| 91 | 33 › DỮ LIỆU LUỒNG HỢP ĐỒNG | Luồng hóa đơn theo mã và nơi làm, chưa rõ ai dùng | Phần Pháp lý, tiền |
| 144, 145 | 17 › Theo dõi công thức mới; test mẫu | Quy trình công thức và Lab | Giai đoạn Kho nguyên liệu và ruột |
| 10, 79 | Kết quả Lab, KCS | Tiêu chí kiểm theo sản phẩm chưa thiết kế | Giai đoạn Nối đơn với kho, Sự cố |
| Chi phí định mức của một thành phẩm (SX-SP-40) | Không có sheet riêng | Cần giá | Giai đoạn Tiền; bảng định mức đã có dòng phí |

## 7. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Danh sách 16 báo cáo đã đủ cho việc hằng ngày chưa; báo cáo nào thừa | Chủ dự án, phòng Sản xuất |
| 2 | Ngưỡng *sắp hết hạn*: đã tự quyết 180 ngày, để ở cấu hình (mục 15 của tệp cơ sở dữ liệu) | Đã chốt, đổi được |
| 3 | Soát lại tài liệu nghiên cứu 21 (*Quản lý nhãn mác IDA GROUP*) theo bản chép 08/12/2026: sheet, tiêu đề cột, số dòng | A1 Điều phối |
| 4 | Phiếu định mức gửi nơi gia công in những cột nào; có cần cột *luồng hóa đơn* theo từng dòng như phiếu đang dùng không | Phòng Sản xuất |
| 5 | B13 gác bằng quyền định mức hoặc quyền nhà cung cấp; **danh sách nơi được phép (B12) gác bằng quyền định mức hoặc quyền pháp lý** (`bom.read` hoặc `legal_name.read`, sửa ở duoc-CR-816; mục 15.1 điểm 34 của tệp cơ sở dữ liệu) | Đã chốt, đổi được |

## 8. Tiến độ làm màn (cập nhật 16/12/2026, duoc-CR-841)

Báo cáo nào đã có màn ở P9 của duoc-CR-824 (nhánh `feature-product`, chưa deploy). Chi tiết từng màn: [tài liệu chức năng 19](../chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md).

| Báo cáo | Trạng thái | Màn / ghi chú |
|---|---|---|
| B01 Danh sách mã | **Xong** (đợt 1a, 3a, 3b) | Sản xuất ▸ Sản phẩm ▸ Sản phẩm & Vật tư: đủ sáu loại mã, cột **Có định mức**, **Pháp lý**, lọc **Định mức**, Xuất Excel đúng bộ lọc (`include=bom,legal`, `has_active_bom`, `GET /api/products/export`) |
| B02 Tra vật tư theo tính chất | **Xong ở local** (duoc-CR-915) | Màn **Tra theo thuộc tính** (Sản xuất ▸ Sản phẩm) |
| B03, B14 | **Chưa làm** | Ngoài P9 (cần yêu cầu sản xuất hoặc P7b) |
| B07 Các mã cùng ruột | **Xong ở local** (duoc-CR-915) | Màn **Báo cáo sản phẩm** (Sản xuất, dưới Tổng quan; có biểu đồ, bấm cột để lọc), ô **Đang xem** chọn **Các mã cùng ruột**; tìm, chọn mã, xếp, **Xuất Excel** tối đa 5.000 dòng |
| B09 Mã chưa đủ điều kiện lên đơn | **Xong phần báo cáo ở local** (duoc-CR-915) | Tab **Chưa đủ điều kiện lên đơn**. Khác thiết kế: tên pháp lý, giấy tờ, thiết kế chỉ xét thành phẩm; mã đã ngừng không vào báo cáo; trên màn các điều gom ở cột **Cần sửa**, mỗi điều một cột đánh dấu chỉ có trong Excel; điều cần quyền định mức hoặc pháp lý mà người xem thiếu thì không hiện. Hàm gọi lại cho **một mã** lúc chọn ở yêu cầu sản xuất chưa làm, để giai đoạn sau |
| B16 Dữ liệu chưa sạch | **Xong ở local** (duoc-CR-915) | Tab **Dữ liệu chưa sạch**. Khác thiết kế: *Chưa có phân loại hàng* bỏ qua thành phẩm và phí, dịch vụ; giá trị thuộc tính mồ côi không thành dòng mà chỉ hiện một câu đếm, vì không thuộc mã nào |
| B04 Phiếu định mức | **Xong** (đợt 2b) | Nút **In** ở trang bản; phiếu không có giá; câu 4 mục 7 làm theo đặc tả mặc định, chờ phòng xác nhận |
| B05 Danh sách định mức | **Xong** (đợt 2a, 3a, 3b) | Màn **Định mức**: bốn lọc nâng cao, xếp tại máy chủ, **Xuất Excel** |
| B06 Vật tư dùng ở đâu | **Xong** (đợt 2a) | Tab **Dùng trong sản phẩm**, một tầng, **Tra tiếp** |
| B08 Lịch sử phiên bản định mức | **Xong phần so hai bản** (đợt 2b) | Trang **So hai bản định mức**; lịch sử thay đổi của bản đã có ở P6 |
| B10, B11 Tên pháp lý, giấy sắp hết hạn | **Xong** (đợt 1c; phần còn lại xong ở local, duoc-CR-915) | Màn **Tên pháp lý**, ô chọn cách xem: theo tên, **Theo hồ sơ**, **Giấy sắp hết hạn** |
| B12 Nơi được phép | **Xong** (đợt 2b) | Màn **Nơi gia công được phép** (trước là *Nơi được phép*), chỉ tra cứu |
| B13 Tra ngược mã nhà cung cấp | **Xong** (đợt 3a, 3b) | Màn **Mã nhà cung cấp** gộp màn Duyệt, **Xuất Excel** |
| B15 Nhật ký xem và sửa | **Xong ở local** (đợt 3b, duoc-CR-915) | Màn **Nhật ký sản phẩm** (Sản xuất ▸ Sản phẩm), lọc theo đối tượng, hành động, ngày, chữ trong nội dung; chưa có ô lọc theo người làm và chưa bày nhật ký xuất tệp |
