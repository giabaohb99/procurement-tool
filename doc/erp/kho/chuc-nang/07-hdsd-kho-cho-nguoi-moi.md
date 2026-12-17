# HƯỚNG DẪN SỬ DỤNG PHÂN HỆ KHO CHO NGƯỜI MỚI (BẢN NHÁP)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 17/12/2026 |
| Người viết | A1 Điều phối |
| Trạng thái | Nháp, chưa đưa lên Trung tâm trợ giúp. Viết theo bản đang chạy trên dev (sau đợt rút gọn kho con 17/12) |
| CR liên quan | bao-CR-810 |
| Bài chi tiết hơn | [05 Giao việc thủ kho](05-hdsd-vai-thu-kho.md) · [06 Chuyển kho, chuyển hủy, in phiếu](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) · [03 Nhận hàng theo ĐMH](03-thu-kho-nhan-hang-theo-dmh.md) |

Bài này viết cho người **chưa biết gì về phân hệ Kho**: phân hệ dùng để làm gì, các chữ trên màn nghĩa là gì, và việc hằng ngày
làm ra sao. Đọc mục 1 và 2 trước, mục 3 trở đi tra khi cần.

## 1. Phân hệ Kho để làm gì

Phân hệ Kho trả lời ba câu hỏi:

1. **Đang có bao nhiêu hàng, nằm ở kho nào?** Ví dụ: nhãn NHG4311 còn 2.000 cái ở kho Dego Cần Thơ.
2. **Hàng vào ra lúc nào, theo chứng từ nào?** Mỗi lần hàng vào hay ra đều có một **phiếu kho**. Từ số tồn lần ra được phiếu, từ
   phiếu lần ra được đơn mua hàng.
3. **Hàng tồn đáng bao nhiêu tiền?** Phiếu nhập mang giá; phiếu xuất tự lấy giá bình quân lúc xuất. Kế toán lấy bảng kê để nhập Misa.

Luật nền: **tồn không sửa tay**. Muốn tồn đổi thì phải lập phiếu và **xác nhận phiếu**. Không cho tồn âm.

## 2. Các chữ cần biết

| Chữ trên màn | Nghĩa | Ví dụ |
|---|---|---|
| **Kho vật lý** | Một chỗ để hàng có thật: nhà máy, kho thương mại, nơi gia công | *Dego Cần Thơ*, *Kho B18*, *Agama* |
| **Kho tổng** | Cộng tồn của mọi kho vật lý, Kho cảng và hàng đang đi đường. Chỉ để xem | Tổng nắp NAP0144 của cả công ty |
| **Ngăn riêng** | Phần tách riêng trong một kho vật lý cho hàng **không dùng được ngay**. Chỉ có ba loại: **Lỗi**, **Chờ hủy**, **Giữ hộ**. Hàng vào hay ra ngăn riêng phải có phiếu | 50 chai móp ở *Dego Cần Thơ › Lỗi* |
| **Hàng dùng được** | Hàng bình thường, lấy ra dùng ngay được. Nằm thẳng ở kho vật lý, không chia ngăn | 3.024 nắp ở *Dego Cần Thơ* |
| **Loại mã** | Mã hàng thuộc nhóm lớn nào: Vật tư bao bì, Nguyên liệu, Bán thành phẩm, Thành phẩm. Gắn với **mã hàng**, không gắn với kho | NHG4311 là *Vật tư bao bì* |
| **Phân loại** | Nhóm nhỏ hơn trong Loại mã | Nhãn, Nắp, Chai, Thùng, Xô |
| **Phiếu kho** | Chứng từ ghi hàng vào ra. Có bốn kiểu: nhập, xuất, chuyển, điều chỉnh | Phiếu nhập PN00034 |
| **Nháp / Đã xác nhận / Đã hủy** | Ba trạng thái của phiếu. Phiếu nháp chưa đổi tồn; bấm **xác nhận** thì tồn mới đổi | |
| **Phiếu hủy** | Phiếu máy tự lập để gỡ một phiếu đã xác nhận (đảo ngược số). Không xóa phiếu cũ | |
| **Mức tối thiểu** | Số tồn thấp nhất muốn giữ ở một kho. Tồn xuống dưới mức thì báo *thiếu* | Nắp NAP0144 ở Dego Cần Thơ tối thiểu 1.000 |
| **Mã kho kế toán (mã Misa)** | Mã của kho bên Misa. **Một kho vật lý một mã** | Dego Cần Thơ: *KHO DEGO CT* |
| **Chờ hủy** | Hàng chờ tiêu hủy. **Không tính** vào tồn dùng được, nhưng vẫn giữ giá trị để biết mất bao nhiêu | |
| **Giữ hộ** | Hàng của người khác gửi ở kho mình. Không tính vào tồn của mình, không có giá | |

**Vì sao không còn kho con Bao bì, Nguyên liệu, Thành phẩm?** Trước đây mỗi kho chia ra các kho con theo nhóm hàng. Thật ra đó
chỉ là cách gom số chứ không phải chỗ để hàng riêng. Nay nhóm hàng là **Loại mã** của mã hàng: muốn xem riêng bao bì thì lọc theo
Loại mã, không phải chọn kho con.

## 3. Các màn trong menu Kho

| Màn | Dùng để | Ai hay dùng |
|---|---|---|
| **Nhận hàng theo ĐMH** | Ghi hàng về theo đơn mua hàng: chọn đơn, ghi số nhận từng dòng, máy lập phiếu nhập | Thủ kho |
| **Phiếu kho** | Danh sách mọi phiếu; lập phiếu nhập, xuất, chuyển, điều chỉnh; mở phiếu để xác nhận, hủy, in | Thủ kho, quản lý kho |
| **Kho tổng** | Tồn cả công ty theo từng mã, cột theo từng kho vật lý | Quản lý, thu mua |
| **Tồn kho** | Tra nhanh một mã đang có ở đâu, bao nhiêu | Mọi người có quyền xem kho |
| **Chi tiết một mã** | Mọi lần vào ra của một mã, tồn ở từng kho | Quản lý kho, kế toán |
| **Báo cáo kho** | Các báo cáo KB (mục 8) | Quản lý, kế toán |
| **Sổ giao dịch** | Sổ kho: từng dòng vào ra theo thời gian | Kế toán |
| **Danh mục kho** | Danh sách kho vật lý; mở một kho để xem tồn, ngăn riêng, thủ kho, mã Misa | Quản lý kho, quản trị |

Bấm vào một dòng của danh sách là mở màn chi tiết; sửa trong màn chi tiết (danh sách không có cột thao tác).

## 4. Xem tồn của một kho

1. Vào **Danh mục kho**, bấm dòng kho cần xem (ví dụ *Dego Cần Thơ*).
2. Phần trên là thông tin kho: mã kho kế toán, thủ kho, địa chỉ, **Ngăn riêng của kho** (Lỗi, Chờ hủy...).
3. Các ô số cho biết nhanh: bao nhiêu mã **Dùng được**, bao nhiêu mã ở **Lỗi**, **Chờ hủy**, số mã dưới mức tối thiểu, phiếu chuyển
   đang tới, giá trị tồn (chỉ người có quyền xem giá mới thấy).
4. Dải **Đang có (dùng được)** gom theo Loại mã, ví dụ *Vật tư bao bì 26.727 cái (Nhãn 19.432, Nắp 3.024...)*. Bấm một mục để lọc.
5. Bảng **Tồn tại kho này**: mỗi dòng một mã + thương hiệu, có cột Loại mã, Phân loại, Tồn dùng được, Lỗi, Chờ hủy, Đang tới,
   ĐMH đang về, Mức tối thiểu, Tình trạng. Lọc theo Loại mã, Phân loại, Thương hiệu; tick *Chỉ mã thiếu* để xem mã cần đặt.

Muốn biết một mã có ở những kho nào thì dùng màn **Tồn kho** hoặc **Kho tổng**.

## 5. Nhập hàng

### 5.1. Hàng về theo đơn mua hàng (cách hay dùng nhất)

1. Vào **Nhận hàng theo ĐMH**, bấm đơn mua hàng có hàng về.
2. Chọn **kho vật lý** nhận hàng (ví dụ *Dego Cần Thơ*). Không phải chọn kho con.
3. Từng dòng ghi **số thực nhận** và **Tình trạng**: *Dùng được* (mặc định) hoặc *Lỗi* nếu hàng hỏng, móp.
4. Cột **Vào kho con** cho biết máy sẽ để hàng ở đâu: hàng dùng được vào thẳng kho, hàng lỗi vào ngăn **Lỗi** của kho đó. Cột
   **Loại mã** chỉ để xem.
5. Lưu lần nhận. Máy lập phiếu nhập, mang giá theo đơn.

Chi tiết và các ca đặc biệt (giao nhiều lần, nhận thiếu, nhận dư): [bài 03](03-thu-kho-nhan-hang-theo-dmh.md).

### 5.2. Nhập không theo đơn (nhập khác, tồn ban đầu, hàng trả về)

1. Vào **Phiếu kho**, lập **phiếu nhập**.
2. Chọn kho vật lý, chọn **loại nhập xuất** (lý do), thêm dòng: mã hàng, số lượng, giá.
3. Mỗi dòng chọn Tình trạng *Dùng được* hoặc *Lỗi*. Dòng gom phía dưới cho biết máy sẽ xếp bao nhiêu dòng vào kho, bao nhiêu vào
   ngăn Lỗi.
4. Lưu nháp, rồi **Xác nhận**. Tồn chỉ đổi sau khi xác nhận.

Không nhập thẳng vào **Chờ hủy** được: hàng muốn hủy phải đi bằng phiếu chuyển chờ hủy (mục 7).

## 6. Xuất hàng và chuyển hàng

- **Xuất** (dùng cho sản xuất, bán, xuất trả nhà cung cấp): **Phiếu kho** → lập **phiếu xuất**, chọn kho, loại xuất, các dòng, lưu rồi
  xác nhận. Không cần ghi giá: máy lấy giá bình quân lúc xuất. Xuất quá số tồn thì phiếu báo ngay ở dòng đó và không cho xác nhận.
- **Chuyển giữa hai kho vật lý** (ví dụ Dego Cần Thơ sang Kho B18): đi bốn bước, lập phiếu, kho đi xác nhận xuất, hàng nằm ở
  *Đang vận chuyển*, kho đến xác nhận nhận. Xem [bài 06 mục 1](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).

## 7. Đưa hàng sang Lỗi, Chờ hủy, và lấy ra

- **Phát hiện hàng lỗi đang nằm ở kho:** lập **phiếu chuyển** trong cùng kho, từ kho sang ngăn **Lỗi**. Ở màn kho có nút **Chuyển giữa
  kho con** làm sẵn việc này.
- **Hàng lỗi sửa được, dùng lại:** phiếu chuyển ngược từ ngăn Lỗi về kho.
- **Hàng phải tiêu hủy:** lập phiếu chuyển chờ hủy sang ngăn **Chờ hủy**, xem [bài 06 mục 2](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md).
  Hủy phiếu đã vào Chờ hủy cần quyền riêng.

Hàng ở ngăn Lỗi vẫn tính vào tồn kho tổng và có giá trị, nhưng không tính là *dùng được*. Hàng ở Chờ hủy và Giữ hộ không tính vào
kho tổng.

## 8. Báo cáo kho

Vào **Báo cáo kho**, bấm một báo cáo, chọn bộ lọc (kỳ, kho, Loại mã...) rồi xem hoặc xuất Excel.

| Mã | Tên | Trả lời câu hỏi |
|---|---|---|
| KB02 | Sổ giao dịch | Một khoảng thời gian có những lần vào ra nào |
| KB03 | Xuất nhập tồn theo kỳ | Đầu kỳ, nhập, xuất, cuối kỳ của từng mã; gộp được theo kho vật lý hoặc theo mã Misa |
| KB05 | Tồn theo lô và hạn dùng | Lô nào sắp hết hạn |
| KB06 | Cần đặt thêm | Mã nào dưới mức tối thiểu, cần đặt bao nhiêu (đã làm tròn theo lượng đặt tối thiểu) |
| KB07 | Tuổi tồn và chi phí lưu kho | Hàng nằm kho bao lâu |
| KB08 | Tồn tại nơi gia công | Hàng của mình đang gửi ở nơi gia công nào |
| KB12 | So phiếu nhập kho với đơn mua hàng | Nhận có khớp đơn không |
| KB13 | Sổ tổng theo kho tổng | Vào ra của cả công ty |
| KB14 | Bảng kê gửi kế toán | Danh sách chứng từ kèm mã Misa để kế toán nhập Misa; mặc định bỏ phiếu chuyển trong cùng một kho vật lý |
| KB15 | Hàng lỗi và chờ tiêu hủy | Đang có bao nhiêu hàng lỗi, chờ hủy, ở đâu, đáng bao nhiêu |
| KB16 | Giá trị tồn theo kho | Mỗi kho đang giữ bao nhiêu tiền hàng. Chỉ hiện với người có quyền xem giá |

**Muốn có cảnh báo thiếu hàng:** đặt **Mức tối thiểu** cho mã ở kho đó. Mã dưới mức sẽ hiện *thiếu* ở màn kho và có trong KB06.

## 9. Quản lý danh mục kho (quản lý kho, quản trị)

- **Thêm kho:** Danh mục kho → **Thêm kho**: mã, tên, loại địa điểm (Nhà máy, Nơi gia công, Thương mại), công ty, địa chỉ. Máy tự tạo
  phần hàng dùng được; chỉ cần chọn thêm ngăn riêng nếu cần (Lỗi, Chờ hủy, Giữ hộ).
- **Sửa ngăn riêng:** mở kho → **Sửa ngăn riêng**: thêm, đổi tên, tắt ngăn Lỗi, Chờ hủy, Giữ hộ.
- **Mã kho kế toán:** mở kho → **Sửa kho**, điền mã Misa của kho vật lý.
- **Giao thủ kho, người duyệt phiếu:** xem [bài 05](05-hdsd-vai-thu-kho.md).

## 10. Câu hay hỏi

**Tôi nhập phiếu rồi mà tồn không đổi?** Phiếu còn ở *Nháp*. Mở phiếu bấm **Xác nhận**.

**Nhập sai số thì sửa sao?** Phiếu nháp thì sửa thẳng. Phiếu đã xác nhận thì **hủy phiếu** (máy lập phiếu hủy ngược số) rồi lập phiếu
đúng. Không có cách sửa tay số tồn.

**Muốn xem riêng tồn bao bì ở Dego Cần Thơ?** Mở kho Dego Cần Thơ, lọc **Loại mã: Vật tư bao bì**.

**Một mã đang ghi sai Loại mã (ví dụ nhãn lại ghi Nguyên liệu)?** Sửa Loại mã ở màn **Sản phẩm** (phân hệ Sản xuất). Không cần lập
phiếu kho, tồn tự hiện đúng nhóm.

**Sao tôi không thấy cột giá?** Cột giá, thành tiền chỉ hiện với người có quyền xem giá trị tồn. Thủ kho mặc định không thấy giá.

**Kho tổng có tính hàng chờ hủy không?** Không. Kho tổng tính hàng dùng được, hàng lỗi, hàng ở Kho cảng và hàng đang vận chuyển; không
tính Chờ hủy và Giữ hộ.

## 11. Ghi chú cho người soát bản nháp

- Tên nút và tên cột viết theo màn trên dev ngày 17/12/2026; đổi màn thì sửa bài.
- Chưa có: Kiểm kê, Chốt sổ tháng, Giá tạm khi chưa có hóa đơn, bán nội bộ hai công ty. Khi lên sẽ thêm mục.
- Khi đưa lên Trung tâm trợ giúp: chuyển thành bài `seed_help_*.py` theo skill `viet-hdsd`, kèm ảnh màn.
