# HƯỚNG DẪN SỬ DỤNG PHÂN HỆ KHO CHO NGƯỜI MỚI

| | |
|---|---|
| Bản | 0.3 (chỉ sửa câu *Không đủ tồn* theo khuôn mới; các phần khác theo bản 21/12) |
| Ngày | 25/12/2026 (bản 0.2: 21/12/2026; bản 0.1: 17/12/2026) |
| Người viết | A1 Điều phối (bản 0.1); Agent 5 (bản 0.2) |
| Trạng thái | Nháp. Viết theo bản đang chạy trên dev c65473e1a (19/12/2026). Đã chuyển thành bài Trung tâm trợ giúp ở [09](09-huong-dan-su-dung-kho.md) (`seed_help_kho.py`) |
| CR liên quan | bao-CR-810 |
| Bài chi tiết hơn | [09 Hướng dẫn trên Trung tâm trợ giúp](09-huong-dan-su-dung-kho.md) · [08 Cách thực hiện tổng hợp](08-cach-thuc-hien-tong-hop.md) · [05 Giao việc thủ kho](05-hdsd-vai-thu-kho.md) · [06 Chuyển kho, chuyển hủy, in phiếu](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) · [03 Nhận hàng theo ĐMH](03-thu-kho-nhan-hang-theo-dmh.md) |

Bài này viết cho người **chưa biết gì về phân hệ Kho**: phân hệ dùng để làm gì, các chữ trên màn nghĩa là gì, và việc hằng ngày
làm ra sao. Đọc mục 1 và 2 trước, mục 3 trở đi tra khi cần. Ví dụ dùng tên giả: *Kho Nhà máy A*, *Kho B*, *Công ty A*, mã *NAP-01*.

**Đổi so với bản 0.1 (17/12):** ô Kho của mọi phiếu chỉ chọn kho vật lý, ngăn do loại nhập xuất quyết định (ô **Lấy từ** /
**Đưa vào**); Tình trạng hàng ở dòng phiếu xuất, chuyển, điều chỉnh chỉ xem; tồn tính riêng từng công ty và câu *Không đủ tồn* nêu công ty;
duyệt phiếu bấm là duyệt ngay; nhận hàng có **Sửa số nhận** và **Ghi vào sổ kho**; chi tiết mã có biểu đồ **Hàng vào ra**; màn
**Báo cáo kho** mở ra là tổng quan và có ô chọn mẫu báo cáo; thêm màn **Loại nhập xuất**; mức tối thiểu chưa đặt được trên màn.

## 1. Phân hệ Kho để làm gì

Phân hệ Kho trả lời ba câu hỏi:

1. **Đang có bao nhiêu hàng, nằm ở kho nào?** Ví dụ: nắp NAP-01 còn 2.000 cái ở Kho Nhà máy A.
2. **Hàng vào ra lúc nào, theo chứng từ nào?** Mỗi lần hàng vào hay ra đều có một **phiếu kho**. Từ số tồn lần ra được phiếu, từ
   phiếu lần ra được đơn mua hàng.
3. **Hàng tồn đáng bao nhiêu tiền?** Phiếu nhập mang giá; phiếu xuất tự lấy giá bình quân lúc xuất. Kế toán lấy bảng kê để nhập Misa.

Luật nền: **tồn không sửa tay**. Muốn tồn đổi thì phải lập phiếu và **xác nhận phiếu**. Không cho tồn âm. **Tồn tính riêng từng
công ty**: hàng của Công ty A không xuất được trên phiếu của Công ty B dù nằm cùng kho.

## 2. Các chữ cần biết

| Chữ trên màn | Nghĩa | Ví dụ |
|---|---|---|
| **Kho vật lý** | Một chỗ để hàng có thật: nhà máy, kho thương mại, nơi gia công, kho cảng | *Kho Nhà máy A*, *Kho B* |
| **Kho tổng** | Cộng tồn của mọi kho vật lý, Kho cảng và hàng đang đi đường. Chỉ để xem | Tổng nắp NAP-01 của cả công ty |
| **Ngăn** | Phần chia trong một kho vật lý theo tình trạng hàng: **Dùng được** (có sẵn), **Lỗi**, **Chờ hủy**, **Giữ hộ**; kho cũ còn **Chờ kiểm**. Hàng vào hay ra ngăn riêng phải có phiếu | 50 chai móp ở ngăn *Lỗi* của Kho Nhà máy A |
| **Loại nhập xuất** | Lý do của phiếu. **Quyết định ngăn đi và ngăn đến**: người lập chỉ chọn kho và loại | *Xuất sản xuất theo đơn* lấy từ Dùng được |
| **Loại mã** | Mã hàng thuộc nhóm lớn nào: Vật tư bao bì, Nguyên liệu, Bán thành phẩm, Thành phẩm, Phí, dịch vụ. Gắn với **mã hàng**, không gắn với kho | NHAN-05 là *Vật tư bao bì* |
| **Phân loại** | Nhóm nhỏ hơn trong Loại mã | Nhãn, Nắp, Chai, Thùng |
| **Phiếu kho** | Chứng từ ghi hàng vào ra. Bốn kiểu: nhập, xuất, chuyển, điều chỉnh | |
| **Nháp / Đã xác nhận / Đã hủy** | Ba trạng thái của phiếu. Không có trạng thái *chờ duyệt*: phiếu kho xác nhận trước, duyệt sau | |
| **Phiếu hủy** | Phiếu máy tự lập để gỡ một phiếu đã xác nhận (đảo ngược số). Không xóa phiếu cũ | |
| **Mức tối thiểu** | Số tồn thấp nhất muốn giữ của một mã ở một kho. Tồn xuống dưới mức thì báo *Thiếu* | NAP-01 ở Kho Nhà máy A tối thiểu 1.000 |
| **Mã kho kế toán (Misa)** | Mã của kho bên Misa. **Một kho vật lý một mã** | |
| **Chờ hủy** | Hàng chờ tiêu hủy. **Không tính** vào kho tổng, nhưng vẫn giữ giá trị để biết mất bao nhiêu | |
| **Giữ hộ** | Hàng của người khác gửi ở kho mình. Không tính vào tồn của mình, không có giá | |

**Vì sao không còn ngăn Bao bì, Nguyên liệu, Thành phẩm?** Đó chỉ là cách gom số, không phải chỗ để hàng riêng. Nay nhóm hàng là
**Loại mã** của mã hàng: muốn xem riêng bao bì thì lọc theo Loại mã.

## 3. Các màn trong menu Kho

| Nhóm menu | Màn | Dùng để | Ai hay dùng |
|---|---|---|---|
| Việc hằng ngày | **Nhận hàng theo ĐMH** | Ghi hàng về theo đơn mua hàng; máy lập phiếu nhập | Thủ kho |
| Việc hằng ngày | **Phiếu kho** | Danh sách mọi phiếu; **Tạo phiếu** nhập, xuất, chuyển, điều chỉnh; mở phiếu để xác nhận, hủy, in | Thủ kho, quản lý kho |
| Tồn kho | **Kho tổng** | Tồn cả công ty theo từng mã, mỗi kho vật lý một cột | Quản lý, thu mua |
| Tồn kho | **Tồn kho** | Tra một mã đang ở đâu, bao nhiêu (năm cách xem); chọn dòng để chuyển hủy | Mọi người có quyền xem kho |
| (không lên menu) | **Chi tiết một mã** | Mở bằng cách bấm mã: tồn từng kho, biểu đồ Hàng vào ra, mọi phiếu của mã | Quản lý kho, kế toán |
| Kiểm soát | **Báo cáo kho** | Tổng quan kho và các mẫu báo cáo KB (mục 8). Sổ giao dịch (KB02) mở từ màn kho hoặc biểu đồ | Quản lý, kế toán |
| Thiết lập | **Danh mục kho** | Kho vật lý; mở một kho để xem tồn, ngăn riêng, thủ kho, mã Misa | Quản lý kho, quản trị |
| Thiết lập | **Loại nhập xuất** | Danh mục lý do nhập xuất, ngăn đi và ngăn đến của từng loại | Quản lý kho, quản trị |

Bấm vào một dòng của danh sách là mở màn chi tiết; sửa trong màn chi tiết (danh sách không có cột thao tác).

## 4. Xem tồn của một kho

1. Vào **Danh mục kho**, bấm dòng kho cần xem.
2. Ba thẻ trên cùng: **Thông tin chung** (mã kho kế toán, thủ kho...), **Địa chỉ và liên hệ**, **Ngăn riêng của kho**.
3. Ô số: mỗi ngăn một ô (bấm để xem riêng ngăn đó), **Mã dưới mức tối thiểu**, **Phiếu chuyển đang tới kho này**, **Giá trị tồn tại
   kho (không gồm Chờ hủy)** (chỉ người có quyền xem giá mới thấy).
4. Dải **Đang có (dùng được), bấm để lọc** gom theo Loại mã, ví dụ *Vật tư bao bì 26.700 (Nhãn 19.400, Nắp 3.000...)*.
5. Bảng **Tồn tại kho này**: cột Tồn dùng được, Lỗi, Giá trị tồn, Chờ hủy, Giữ hộ, Đang tới, ĐMH đang về, Mức tối thiểu, Đủ / thiếu.
   Lọc theo Loại mã, Phân loại, Thương hiệu; tick **Chỉ mã thiếu**, **Chỉ mã có lỗi**, **Chỉ mã đang có hàng về**. Bấm một số để
   mở sổ giao dịch của ô đó.

Muốn biết một mã có ở những kho nào thì dùng màn **Tồn kho** (cách xem *Theo kho*) hoặc **Kho tổng**.

## 5. Nhập hàng

### 5.1. Hàng về theo đơn mua hàng (cách hay dùng nhất)

1. Vào **Nhận hàng theo ĐMH**, bấm đơn có hàng về.
2. Ở thẻ mã hàng bấm **Ghi lần nhận**. Chọn **Lần giao**, **Kho nhận** (kho vật lý), **Tình trạng hàng** (*Dùng được* hoặc *Lỗi*);
   ô **Vào ngăn** cho biết máy để hàng vào ngăn nào (chỉ xem).
3. Gõ **Số lượng**, **Ngày nhận**; đơn vị trên đơn khác đơn vị tồn thì điền **Hệ số quy đổi**. Ghi **Kết quả kiểm** nếu cần.
4. Bấm **Xác nhận**. Máy lập phiếu nhập đã xác nhận, mang giá theo đơn.

Ghi sai số thì bấm **Sửa số nhận** ở mục **Các lần nhận** (máy hủy phiếu cũ, ghi phiếu mới). Đơn ghi đã nhận nhiều hơn sổ kho (cột
**Đối chiếu** đỏ **Lệch**) thì bấm **Ghi vào sổ kho**. Chi tiết: [09 mục 2, 3](09-huong-dan-su-dung-kho.md), [bài 03](03-thu-kho-nhan-hang-theo-dmh.md).

### 5.2. Nhập không theo đơn (nhập khác, tồn ban đầu, hàng trả về)

1. Vào **Phiếu kho**, **Tạo phiếu** › **Phiếu nhập**.
2. Chọn **Loại nhập xuất** (lý do), **Công ty**, **Kho** (kho vật lý), thêm dòng: mã hàng, số lượng, giá.
3. Mỗi dòng chọn **Tình trạng hàng** *Dùng được* hoặc *Lỗi*. Dòng gom *Máy sẽ xếp: ...* cho biết bao nhiêu dòng vào kho, bao nhiêu vào
   ngăn Lỗi; có cả hai thì xác nhận xong máy tách thành nhiều phiếu.
4. **Lưu nháp**, rồi **Xác nhận**. Tồn chỉ đổi sau khi xác nhận.

Không nhập thẳng vào **Chờ hủy** được: hàng muốn hủy đi bằng loại *Chuyển chờ hủy* (mục 7).

## 6. Xuất hàng và chuyển hàng

- **Xuất** (sản xuất, bán, trả nhà cung cấp, đưa vào chi phí): **Tạo phiếu** › **Phiếu xuất**, chọn **Loại nhập xuất**, **Kho**.
  Ô **Lấy từ** cho biết lấy hàng ở ngăn nào: loại đã gắn ngăn thì chỉ xem (*Xuất sản xuất theo đơn* luôn lấy *Dùng được*), loại để
  trống thì chọn (*Xuất trả nhà cung cấp* chọn *Dùng được* hoặc *Lỗi*). **Một phiếu một ngăn**: trả cả hàng tốt và hàng lỗi là hai
  phiếu. Cột Tình trạng hàng ở dòng chỉ xem. Không ghi giá: máy lấy giá bình quân lúc xuất.
- **Xác nhận:** hộp xác nhận có cột **Thực xuất** để sửa khi bốc thiếu. Thiếu tồn thì máy báo *Không đủ tồn: mã ..., của Công ty A:
  tồn 0, cần 322; kho còn 240 của công ty khác (Công ty B), tồn tính riêng từng công ty*: hàng ở kho là của công ty khác, sửa ô Công ty của
  phiếu.
- **Chuyển giữa hai kho vật lý** (ví dụ Kho Nhà máy A sang Kho B): bốn bước, lập phiếu, kho đi **Xác nhận xuất**, hàng nằm ở
  *Đang vận chuyển*, kho đến **Nhận hàng**. Xem [09 mục 7](09-huong-dan-su-dung-kho.md) và [bài 06 mục 1](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

## 7. Đưa hàng sang Lỗi, Chờ hủy, và lấy ra

Lập **Phiếu chuyển** trong cùng kho bằng đúng loại nhập xuất; ô Kho đến ẩn đi, ô **Đưa vào** ghi ngăn đến (chỉ xem):

| Việc | Loại nhập xuất | Đi | Đến |
|---|---|---|---|
| Phát hiện hàng lỗi đang nằm ở kho | *Phát hiện lỗi* | Dùng được | Lỗi |
| Hàng lỗi sửa được, dùng lại | *Xử lý xong* | Lỗi | Dùng được |
| Hàng chờ kiểm đã kiểm đạt (kho cũ còn ngăn Chờ kiểm) | *Kiểm đạt* | Chờ kiểm | Dùng được |
| Hàng phải tiêu hủy | *Chuyển chờ hủy* | chọn ở ô Lấy từ | Chờ hủy |

Phiếu vào hoặc ra Lỗi, Chờ hủy bắt ghi lý do ở ô **Ghi chú**, và có nút **Lưu và xác nhận**. Ở màn kho có nút **Chuyển giữa kho
con** mở sẵn phiếu đúng loại; ở màn **Tồn kho** có **Chọn để chuyển hủy** để đưa nhiều dòng vào Chờ hủy một lần. Tiêu hủy thật:
**Phiếu xuất**, loại *Xuất hủy* (lấy từ Chờ hủy), kèm biên bản.

Hàng ở ngăn Lỗi vẫn tính vào kho tổng và có giá trị, nhưng không tính là *dùng được*. Hàng ở Chờ hủy và Giữ hộ không tính vào kho
tổng.

## 8. Báo cáo kho

Vào **Báo cáo kho**: màn mở ra là **tổng quan** (bốn ô số *Mã đang tồn*, *Cần đặt thêm*, *Lỗi và chờ hủy*, *Phiếu 90 ngày* và ba biểu
đồ). Bấm ô **Chọn mẫu báo cáo...**, gõ tên hay việc cần xem, chọn báo cáo; bấm ngôi sao để ghim báo cáo hay dùng. Trang báo cáo có
khối **Tóm tắt** mở sẵn, thanh lọc, bảng và nút **Xuất Excel**.

| Mã | Tên | Trả lời câu hỏi |
|---|---|---|
| KB02 | Sổ giao dịch | Một mã ở một kho đã vào, ra những lần nào |
| KB03 | Xuất nhập tồn theo kỳ | Đầu kỳ, nhập, xuất, cuối kỳ của từng mã; ô *Một dòng là* gộp được theo kho vật lý hoặc theo mã kho Misa |
| KB05 | Tồn theo lô và hạn dùng | Lô nào sắp hết hạn |
| KB06 | Cần đặt thêm | Mã nào dưới mức tối thiểu, nên đặt thêm bao nhiêu |
| KB07 | Tuổi tồn và chi phí lưu kho | Hàng nằm kho bao lâu |
| KB08 | Tồn tại nơi gia công | Hàng của mình đang gửi ở nơi gia công nào |
| KB12 | So phiếu nhập kho với đơn mua hàng | Nhận có khớp đơn không |
| KB13 | Sổ tổng theo kho tổng | Vào ra của cả công ty, hàng đang đi đường |
| KB14 | Bảng kê gửi kế toán | Chứng từ kèm tài khoản gợi ý để nhập Misa; mặc định bỏ phiếu chuyển trong cùng một kho vật lý |
| KB15 | Hàng lỗi và chờ tiêu hủy | Đang có bao nhiêu hàng lỗi, chờ hủy, ở đâu, đáng bao nhiêu |
| KB16 | Giá trị tồn theo kho | Mỗi kho đang giữ bao nhiêu tiền hàng |

**Biểu đồ Hàng vào ra của một mã:** mở chi tiết mã (bấm mã ở bất kỳ màn tồn nào), thẻ **Hàng vào ra** mặc định 90 ngày gần nhất,
đổi được *Quý này*, *6 tháng*, *Năm nay*, *Tự chọn*; bấm một cột để mở sổ giao dịch của khoảng đó.

## 9. Quản lý danh mục kho (quản lý kho, quản trị)

- **Thêm kho:** Danh mục kho → **Thêm kho**: mã, tên, loại địa điểm (Nhà máy, Nơi gia công, Thương mại), công ty, mã kho kế toán,
  địa chỉ. Hàng dùng được không cần khai; ngăn riêng bật sẵn theo loại địa điểm, sửa được.
- **Sửa ngăn riêng:** mở kho → **Sửa ngăn riêng**: bật, tắt, đổi tên ngăn Lỗi, Chờ hủy, Giữ hộ. Ngăn còn hàng thì không tắt được.
- **Mã kho kế toán:** mở kho → **Sửa kho**, ô **Mã kho kế toán (Misa)**.
- **Giao thủ kho:** gán vai *Kho sản xuất — Thủ kho*, rồi mở kho bấm **Gán thủ kho**. Xem [bài 05](05-hdsd-vai-thu-kho.md).
- **Loại nhập xuất:** cột **Hàng đi thế nào** cho biết ngăn đi → ngăn đến (ví dụ *Chờ kiểm → Dùng được*). Bấm dòng mở hộp chi
  tiết: loại không có nhãn *Hệ thống* sửa được **Tên**, **Mô tả**, **Ngăn đi**, **Ngăn đến** (có câu ví dụ đổi theo ngăn đang
  chọn), bấm **Ngừng dùng** / **Dùng lại** (không xóa; loại ngừng dùng ẩn khỏi ô chọn khi lập phiếu, phiếu đã lập giữ nguyên).
  Đổi ngăn chỉ áp cho phiếu lưu sau. Loại *Hệ thống* chỉ xem.
- **Mức tối thiểu:** màn **chưa có ô đặt**; quản trị nạp từ tệp. Cần đặt hay đổi thì gửi danh sách mã, kho, mức cho quản trị.

## 10. Câu hay hỏi

**Tôi nhập phiếu rồi mà tồn không đổi?** Phiếu còn ở *Nháp*. Mở phiếu bấm **Xác nhận**.

**Nhập sai số thì sửa sao?** Phiếu nháp thì sửa thẳng. Phiếu đã xác nhận thì **Hủy phiếu** (máy lập phiếu hủy ngược số) rồi **Lập
lại từ phiếu này**; lần nhận theo ĐMH thì **Sửa số nhận**. Không có cách sửa tay số tồn.

**Kho có hàng mà máy báo Không đủ tồn?** Tồn tính riêng từng công ty; câu báo nêu công ty đang có hàng. Sửa ô Công ty của phiếu.

**Muốn xem riêng tồn bao bì ở một kho?** Mở kho đó, lọc **Loại mã: Vật tư bao bì**.

**Một mã đang ghi sai Loại mã?** Sửa Loại mã ở màn **Sản phẩm** (phân hệ Sản xuất). Không cần lập phiếu kho.

**Sao tôi không thấy cột giá?** Cột giá, thành tiền chỉ hiện với người có quyền xem giá trị tồn. Thủ kho mặc định không thấy giá.

**Kho tổng có tính hàng chờ hủy không?** Không. Kho tổng tính hàng dùng được, chờ kiểm, lỗi, Kho cảng và hàng đang vận chuyển; không
tính Chờ hủy và Giữ hộ.

**Duyệt phiếu kho có chặn hàng không?** Không. Phiếu xác nhận trước, duyệt sau; bấm **Duyệt** là duyệt ngay, **Từ chối** mới hỏi lý do.

## 11. Ghi chú cho người soát

- Tên nút và tên cột viết theo mã giao diện ở dev c65473e1a (19/12/2026); đổi màn thì sửa bài này, tệp 09 và seed.
- Chưa có: Chốt sổ tháng, Giá tạm khi chưa có hóa đơn, bán nội bộ hai công ty, trả hàng giữ hộ, ô đặt mức tối thiểu trên màn.
