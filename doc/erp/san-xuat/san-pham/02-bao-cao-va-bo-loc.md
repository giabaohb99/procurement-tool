# 02. Báo cáo và bộ lọc của phần Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.8 | 10/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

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
| [Luồng thật của đơn](../chuc-nang/14-don-hang-gia-cong.md) mục 12 | Dòng yêu cầu sản xuất cần kéo gì từ mã (thẻ sản phẩm) |

Tệp *Quản lý nhãn mác IDA GROUP* được kiểm kê ở tài liệu nghiên cứu 21 theo bản nhận 26/11/2026 (11.150 mã hàng); bản chép
08/12/2026 đã lên khoảng 11.800 mã. Trước khi viết phần màn hình cần soát lại tài liệu 21 theo bản mới (mục 7).

## 2. Quy ước chung của bộ lọc

1. **Lọc, xếp, phân trang tại máy chủ.** Mặc định 50 dòng một trang. Ô trống xuống cuối ở cả hai chiều xếp; luôn có khóa phụ
   `id`.
2. **Ô lọc kiểu chọn cho chọn nhiều giá trị** (nhiều trạng thái, nhiều thương hiệu). Trong một ô là *hoặc*, giữa các ô là *và*.
3. **Ô tìm chữ** tìm không dấu trên mã, tên, tên nhãn hiệu, tên trên hóa đơn; gõ từ 2 ký tự.
4. **Thương hiệu có lựa chọn *Dùng chung*** (mã không gắn thương hiệu).
5. **Bộ lọc nằm trên đường dẫn** của màn để gửi cho người khác; **Xuất Excel** dùng đúng bộ lọc và thứ tự đang xem.
6. **Cột trạng thái xếp theo dòng đời**, không theo chữ cái.
7. Trạng thái pháp lý hiện trên mã là giá trị **tính lúc đọc** (mục 4.8 của tệp cơ sở dữ liệu), nên **lọc được nhưng không
   xếp được** theo cột này ở danh sách mã; muốn xếp theo hạn thì dùng báo cáo B11.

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
| Bộ lọc | Loại mã · phân loại · thương hiệu (có *Dùng chung*) · trạng thái sử dụng · trạng thái thiết kế · trạng thái pháp lý · tên pháp lý · có hay chưa có định mức hiệu lực · có quản tồn · ô tìm chữ |
| Xếp | Mặc định theo mã. Xếp được: mã, tên, phân loại, thương hiệu, trạng thái sử dụng, trạng thái thiết kế, ngày sửa |
| Cột | Ảnh đại diện · mã · tên · tên nhãn hiệu · loại mã · phân loại · đơn vị tồn · thương hiệu · tên pháp lý · ba trạng thái · có định mức · ngày sửa |
| Bảng đọc | `tab_product`; nối `tab_product_brand`, `tab_legal_name`, `tab_item_group`; một truy vấn gom cho hạn giấy tờ, một cho *có định mức* của các mã trong trang |
| Truy vấn | T1, T2 |
| Quyền | `product.read`; xuất `product.export` |
| Ghi chú | Đường đọc của Thu mua mặc định chỉ thấy loại mã 0, 1, 2 (mục 11.1 của tệp cơ sở dữ liệu). Lọc *trạng thái pháp lý* đổi thành điều kiện trên giấy tờ của tên pháp lý, cộng `legal_status` với mã chưa có giấy tờ |

### B02. Tra vật tư theo tính chất

| | |
|---|---|
| Bộ lọc | Phân loại (**bắt buộc chọn trước**) → màn bày các ô tính chất của phân loại đó. Ô kiểu chọn: chọn nhiều giá trị (cổ 45, cổ 47). Ô kiểu số: *từ … đến …* kèm đơn vị (dung tích 450 đến 500 ml). Ô có / không. Thêm: thương hiệu, trạng thái sử dụng, ô tìm chữ |
| Xếp | Mặc định theo mã. Xếp được theo **một** tính chất kiểu số đang lọc (dung tích tăng dần) |
| Cột | Mã · tên · các tính chất của phân loại (mỗi tính chất một cột) · thương hiệu · trạng thái thiết kế · ảnh |
| Bảng đọc | `tab_product`, `tab_attribute_value`, `tab_item_group_attribute` (biết cột nào cần hiện) |
| Truy vấn | T3. Giá trị tính chất của các mã trong trang lấy bằng một truy vấn `IN` |
| Quyền | `product.read` |
| Ghi chú | Số so theo đơn vị gốc: người lọc gõ 0,5 l thì máy chủ đổi thành 500 ml. Tính chất kiểu chọn do người dùng tự tạo (ví dụ *Khoảng dung tích*) lọc như ô chọn thường |

### B03. Thẻ sản phẩm

Không phải màn báo cáo: là **một lần đọc** trả đủ thông tin của một mã cho dòng yêu cầu sản xuất và cho trang chi tiết mã.

| | |
|---|---|
| Đầu vào | Mã (hoặc id); tùy chọn: nơi làm, mã định mức |
| Trả về | Mã, tên, tên nhãn hiệu, thương hiệu, đơn vị tồn · tên pháp lý và tình trạng hạn gộp · ba trạng thái · bản định mức được chọn (mặc định của nơi làm đó): quy cách thùng, các dòng thành phần kèm bên lo · các nơi được phép làm · các bản định mức hiệu lực khác để đổi |
| Bảng đọc | `tab_product`, `tab_bom`, `tab_bom_line`, `tab_legal_name`, `tab_legal_document`, `tab_legal_name_processor` |
| Truy vấn | T4 (năm truy vấn theo khóa) |
| Quyền | `product.read`; phần dòng định mức cần `bom.read`, thiếu quyền thì trả quy cách thùng mà không trả dòng |
| Ghi chú | Mẫu kết quả ở khối `production_card_example` của [tệp dữ liệu mẫu](du-lieu/mau-san-pham.json) |

### B04. Phiếu định mức của một mã

| | |
|---|---|
| Đầu vào | Mã định mức; hoặc mã sản phẩm + nơi làm (lấy bản mặc định) |
| Tùy chọn | Bung một tầng hay mọi tầng · nhân theo số lượng cần làm (ra lượng từng thành phần, đã cộng hao hụt và làm tròn theo đơn vị) |
| Cột | Vai của dòng · mã thành phần · tên · đơn vị · lượng cho một đơn vị (hoặc cho một thùng) · hao hụt · bên lo · ghi chú |
| Đầu phiếu | Mã định mức, phiên bản, trạng thái, mã và tên sản phẩm, tên pháp lý, nơi làm, quy cách thùng, ngày hiệu lực |
| Bảng đọc | `tab_bom`, `tab_bom_line`, `tab_product`, `tab_unit` |
| Truy vấn | T4 cho một tầng; T5 cho mọi tầng |
| Quyền | `bom.read`; in `bom.print`. Bản có dòng nguyên liệu, phụ gia thì ghi nhật ký xem |
| Ghi chú | Phiếu in gửi nơi gia công **không in cột giá** và không in tầng công thức của ruột trừ khi người in chọn |

### B05. Danh sách định mức

| | |
|---|---|
| Bộ lọc | Trạng thái · nơi làm (có *Dùng chung*) · mục đích (nội bộ, thuế) · công ty (bản thuế) · loại mã của sản phẩm được làm ra · là bản mặc định · có dòng chưa có mã · sửa trong khoảng ngày · ô tìm theo mã định mức, mã và tên sản phẩm |
| Xếp | Mặc định theo ngày sửa mới nhất. Xếp được: mã định mức, mã sản phẩm, nơi làm, trạng thái, ngày hiệu lực |
| Cột | Mã định mức · mã và tên sản phẩm · phiên bản · trạng thái · mặc định · nơi làm · quy cách thùng · số dòng · số dòng chưa có mã · hiệu lực từ, đến · người sửa, ngày sửa |
| Bảng đọc | `tab_bom`; nối `tab_product`, `tab_supplier`; số dòng lấy bằng một truy vấn gom theo các bản trong trang |
| Truy vấn | Lọc trên chỉ mục `(status, updated_at)`, `(processor_id, status)`, `(product_id, status, is_default)` |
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
| Đầu vào | Một mã sản phẩm (tùy chọn: nơi làm) |
| Cột | Phiên bản · mã định mức · trạng thái · hiệu lực từ, đến · người lập, ngày lập · ghi chú |
| Thao tác | Chọn hai phiên bản để **so từng dòng**: dòng thêm, dòng bỏ, dòng đổi lượng, đổi mã, đổi bên lo |
| Bảng đọc | `tab_bom`, `tab_bom_line` |
| Truy vấn | Theo unique `(product_id, version_no)` |
| Quyền | `bom.read` |

### B09. Mã chưa đủ điều kiện lên đơn

| | |
|---|---|
| Bộ lọc | Loại thiếu (chọn nhiều): chưa có định mức hiệu lực · định mức có dòng chưa có mã · chưa gắn tên pháp lý · giấy tờ hết hạn hoặc thiếu · thiết kế chưa duyệt hoặc cần in lại · tạm ngưng · thiếu đơn vị tồn · dòng thể tích thiếu tỷ trọng. Thêm: thương hiệu, loại mã (mặc định thành phẩm), ô tìm |
| Xếp | Mặc định theo số điều thiếu giảm dần, rồi theo mã |
| Cột | Mã · tên · thương hiệu · từng điều thiếu một cột đánh dấu · bộ phận cần xử lý (QLDL, Pháp lý, Thiết kế) |
| Bảng đọc | `tab_product`, `tab_bom`, `tab_bom_line`, `tab_legal_document` |
| Truy vấn | Mỗi điều thiếu là một điều kiện `NOT EXISTS` hoặc `EXISTS` riêng trên chỉ mục; số đếm trên đầu màn chạy từng điều một |
| Quyền | `product.read` |
| Ghi chú | Cùng bộ luật này được yêu cầu sản xuất gọi lại cho **một mã** lúc chọn mã, để cảnh báo ngay tại dòng |

### B10. Tên pháp lý và hạn giấy tờ

| | |
|---|---|
| Bộ lọc | Loại · hiện trạng kinh doanh · hình thức sở hữu · hình thức cung ứng · nơi gia công được phép · thương hiệu được dùng · tình trạng hạn (còn hạn, sắp hết hạn, hết hạn, chưa có) · công ty nhận hóa đơn · ô tìm theo tên, hoạt chất |
| Xếp | Mặc định theo tên. Xếp được: tên, loại, hiện trạng, ngày hết hạn gần nhất |
| Cột | Tên pháp lý · loại · hoạt chất · hiện trạng · hình thức sở hữu · tình trạng hạn gộp · ngày hết hạn gần nhất · số nơi được phép · số mã đang mang tên này |
| Mở một dòng | Giấy tờ (loại, số, từ, đến, đơn vị đứng tên) · nơi được phép · thương hiệu · **các mã mang tên này** |
| Bảng đọc | `tab_legal_name`; gom theo trang trên `tab_legal_document`, `tab_legal_name_processor`, `tab_product` |
| Truy vấn | Lọc trên `(biz_status, category)`; tìm chữ bằng FULLTEXT; các số đếm gom bằng `IN` |
| Quyền | `legal_name.read`; xuất `legal_name.export` |

### B11. Giấy tờ sắp hết hạn và mã bị ảnh hưởng

| | |
|---|---|
| Bộ lọc | Hết hạn trong N ngày tới (mặc định 180) · đã hết hạn · loại giấy · nơi gia công · thương hiệu · chỉ tên pháp lý đang kinh doanh (mặc định có) |
| Xếp | Mặc định theo ngày hết hạn gần nhất trước |
| Cột | Tên pháp lý · loại giấy · số · ngày hết hạn · còn bao nhiêu ngày · đơn vị đứng tên · số mã bị ảnh hưởng · số mã đang có đơn chạy (thêm khi có yêu cầu sản xuất) |
| Bảng đọc | `tab_legal_document`, `tab_legal_name`, `tab_product` |
| Truy vấn | T7 |
| Quyền | `legal_name.read` |
| Ghi chú | Giấy vô hạn không bao giờ vào báo cáo này. Cùng truy vấn dùng cho việc nhắc hạn định kỳ về sau |

### B12. Nơi gia công được phép

| | |
|---|---|
| Bộ lọc | Nơi gia công · quan hệ (sở hữu, phân phối, thuê tên, nhận ủy quyền) · loại tên pháp lý · hiện trạng kinh doanh |
| Hai chiều xem | Theo nơi gia công: nơi này được làm những tên nào. Theo tên pháp lý: tên này làm được ở đâu |
| Cột | Nơi gia công · tên pháp lý · quan hệ · tình trạng hạn của hợp đồng với nơi đó · ghi chú |
| Bảng đọc | `tab_legal_name_processor`, `tab_legal_name`, `tab_supplier`, `tab_legal_document` (giấy có `supplier_id`) |
| Truy vấn | Theo unique `(legal_name_id, supplier_id)` hoặc chỉ mục `(supplier_id)` |
| Quyền | `legal_name.read` |

### B13. Tra ngược mã nhà cung cấp

| | |
|---|---|
| Bộ lọc | Nhà cung cấp hoặc nơi gia công · mã bên họ (gõ đúng hoặc gõ đầu mã) · mã của mình · tình trạng hàng (thường, lỗi, đổ thu) · trạng thái cặp mã (chờ duyệt, đã duyệt, ngưng) |
| Xếp | Mặc định theo nhà cung cấp rồi mã bên họ |
| Cột | Nhà cung cấp · mã bên họ · tên bên họ · mã của mình · tên · đơn vị bên họ · hệ số quy đổi · tình trạng hàng · trạng thái · người duyệt |
| Bảng đọc | `tab_product_supplier_code`, `tab_product`, `tab_supplier` |
| Truy vấn | Hai cột đầu của unique `(supplier_id, supplier_item_code, …)`; theo mã của mình dùng `(product_id, supplier_id)` |
| Quyền | `product.read` |
| Ghi chú | Cùng truy vấn dùng để **tự đổi mã** khi nạp tệp tồn kho, biên bản của nơi gia công (chỉ dùng cặp đã duyệt) |

### B14. Đối chiếu với định mức bao bì cũ

| | |
|---|---|
| Bộ lọc | Loại lệch: chỉ có ở bảng cũ · chỉ có ở bảng chung · khác mã thành phần · khác quy cách thùng |
| Cột | Mã hàng · vai (chai, nắp, nhãn, nhãn dán thùng, thùng) · mã ở bảng cũ · mã ở bảng chung · quy cách thùng hai bên |
| Bảng đọc | `tab_packaging_bom`, `tab_packaging_bom_part`, `tab_bom` (bản mặc định, nội bộ), `tab_bom_line` (vai 1 đến 5) |
| Truy vấn | Nối theo mã hàng và số vai; chạy theo yêu cầu, không phân trang nóng |
| Quyền | `bom.read` |
| Ghi chú | **Tạm thời**: bỏ khi Giá nguyên vật liệu chuyển sang đọc bảng chung (mục 11.2 của tệp cơ sở dữ liệu) |

### B15. Nhật ký xem và sửa

| | |
|---|---|
| Bộ lọc | Đối tượng (mã, định mức, tên pháp lý, giấy tờ, cặp mã nhà cung cấp, tính chất) · một bản ghi cụ thể · người làm · hành động (tạo, sửa, đổi trạng thái, duyệt, xem, xuất) · khoảng ngày |
| Xếp | Mới nhất trước |
| Cột | Lúc · người · hành động · đối tượng · trường đổi · giá trị cũ · giá trị mới · ghi chú |
| Bảng đọc | Bảng nhật ký thay đổi và bảng nhật ký hành động sẵn có của ERP |
| Truy vấn | Theo chỉ mục đối tượng + id sẵn có của hai bảng nhật ký |
| Quyền | Trong trang chi tiết: ai xem được bản ghi thì xem được lịch sử của nó. Màn tổng: quyền xem nhật ký sẵn có |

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

Bảng đối chiếu ngược: mỗi bộ lọc dùng hằng ngày phải rơi vào một chỉ mục ở mục 10.2 của tệp cơ sở dữ liệu.

| Bộ lọc | Báo cáo | Chỉ mục |
|---|---|---|
| Loại mã, trạng thái đang dùng, xếp theo mã | B01, B09 | `tab_product (item_role, is_active, code)` |
| Phân loại | B01, B02 | `tab_product (item_group_id, is_active, code)` |
| Thương hiệu | B01, B02, B06 | `tab_product (brand_id, item_role)` |
| Tên pháp lý của mã | B01, B10, B11 | `tab_product (legal_name_id)` |
| Trạng thái sử dụng, thiết kế | B01, B09 | `tab_product (biz_status, design_status)` |
| Ô tìm chữ trên mã | B01, B02, B05 | FULLTEXT `tab_product (search_text)`; unique `code` |
| Tính chất kiểu chọn | B02 | `tab_attribute_value (attribute_id, value_option_id, source_id)` |
| Tính chất kiểu số | B02 | `tab_attribute_value (attribute_id, value_num, source_id)` |
| Các bản định mức của một mã, bản mặc định | B03, B04, B08, B09 | `tab_bom (product_id, status, is_default)`, unique `default_key` |
| Nơi làm | B05, B06 | `tab_bom (processor_id, status)` |
| Trạng thái định mức, sửa trong kỳ | B05 | `tab_bom (status, updated_at)` |
| Mã thành phần | B06, B07 | `tab_bom_line (component_id, bom_id)` |
| Cùng ruột chưa có mã | B07 | `tab_bom_line (same_as_product_id)` |
| Hiện trạng, loại tên pháp lý | B10, B12 | `tab_legal_name (biz_status, category)` |
| Ô tìm tên pháp lý, hoạt chất | B10 | FULLTEXT `tab_legal_name (search_text)` |
| Ngày hết hạn | B10, B11 | `tab_legal_document (valid_to, is_perpetual)` |
| Nơi gia công được phép | B10, B12 | `tab_legal_name_processor (supplier_id)` |
| Thương hiệu được dùng tên pháp lý | B10 | `tab_legal_name_brand (brand_id)` |
| Nhà cung cấp + mã bên họ | B13 | unique `tab_product_supplier_code (supplier_id, supplier_item_code, …)` |
| Trạng thái cặp mã | B13 | `tab_product_supplier_code (status)` |

Bộ lọc **không có chỉ mục riêng** và lý do: *có định mức hay chưa* (điều kiện `EXISTS` đi trên chỉ mục của `tab_bom`); *tình
trạng hạn* ở B01 (tính lúc đọc, lọc bằng điều kiện trên bảng giấy tờ chỉ khoảng 2.000 dòng); các loại lỗi của B16 (chạy theo
yêu cầu).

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
| 2 | Ngưỡng *sắp hết hạn* 180 ngày có đúng với cách phòng Pháp lý đang nhắc không | Pháp lý |
| 3 | Soát lại tài liệu nghiên cứu 21 (*Quản lý nhãn mác IDA GROUP*) theo bản chép 08/12/2026: sheet, tiêu đề cột, số dòng | A1 Điều phối |
| 4 | Phiếu định mức gửi nơi gia công in những cột nào | Phòng Sản xuất |
