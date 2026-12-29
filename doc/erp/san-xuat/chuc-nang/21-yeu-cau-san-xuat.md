# 21 — YÊU CẦU SẢN XUẤT: KINH DOANH ĐẶT HÀNG VÀ TỰ XEM TIẾN ĐỘ

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.5 | 29/12/2026 | NSU209 | Theo plan điều 61, 62, 68, 71, 72: hai ô dự trù ghi ở đơn hàng, *Mã BDM BTP* chọn từ danh mục, rút lại và trả lại sau khi duyệt, dự kiến có hàng, đủ trường ở Thông tin chung, bỏ phần còn lại. Lời hướng dẫn ở [tài liệu 22](22-huong-dan-yeu-cau-va-don-hang-san-xuat.md) | bao-CR-810 |
| 0.4 | 29/12/2026 | NSU209 | Theo plan điều 59: ba ô số lượng gõ được, *Loại yêu cầu* là ô chọn, duyệt nhãn và khảo sát ghi ở đơn hàng; theo điều 60: sửa thẳng trên trang chi tiết. Cách bày bảng và popup (điều 62, 63) viết khi màn làm xong | bao-CR-810 |
| 0.3 | 26/12/2026 | NSU209 | Nháp, đã sửa theo rà của Agent 4: số phiếu, ô lọc, hủy khi chờ duyệt; thêm bốn điểm chờ chốt | Cấp số khi bắt đầu lập trình |
| 0.2 | 26/12/2026 | NSU209 | Sửa cách tính *Số ngày sản xuất* theo plan 0.7 | |
| 0.1 | 26/12/2026 | NSU209 | Viết lần đầu. Màn hình chưa lập trình | |

Tài liệu đi cặp với [`14` Đơn hàng sản xuất](14-don-hang-gia-cong.md). Tên nút, tên ô, tên thẻ lấy đúng theo [bản mẫu màn hình](../plans/261225-yeu-cau-va-don-hang-san-xuat/ban-mau-man-hinh.html) chủ dự án duyệt ngày 25/12/2026, bản 1.1 A1 chỉnh ngày 26/12/2026. Lý do và các điều đã chốt nằm ở [plan](../plans/261225-yeu-cau-va-don-hang-san-xuat/plan.md).

## Mục lục

1. [Phần này để làm gì](#1-phần-này-để-làm-gì)
2. [Từ dùng trong tài liệu](#2-từ-dùng-trong-tài-liệu)
3. [Ai làm gì](#3-ai-làm-gì)
4. [Ví dụ đi trọn một yêu cầu](#4-ví-dụ-đi-trọn-một-yêu-cầu)
5. [Danh sách Yêu cầu sản xuất](#5-danh-sách-yêu-cầu-sản-xuất)
6. [Tạo và sửa yêu cầu](#6-tạo-và-sửa-yêu-cầu)
7. [Gửi duyệt, duyệt, trả lại, hủy](#7-gửi-duyệt-duyệt-trả-lại-hủy)
8. [Trang chi tiết: xem đơn tới đâu](#8-trang-chi-tiết-xem-đơn-tới-đâu)
9. [Trạng thái của yêu cầu](#9-trạng-thái-của-yêu-cầu)
10. [Cách tính các con số](#10-cách-tính-các-con-số)
11. [Ai thấy gì](#11-ai-thấy-gì)
12. [Danh sách tính năng](#12-danh-sách-tính-năng)
13. [Điểm còn chờ chốt](#13-điểm-còn-chờ-chốt)

---

## 1. Phần này để làm gì

Hôm nay Kinh doanh đặt hàng rồi phải hỏi phòng Sản xuất mới biết hàng tới đâu. Yêu cầu sản xuất giải việc đó:

- Kinh doanh ghi mình cần mã gì, bao nhiêu thùng, ngày nào phải có hàng.
- Trưởng phòng duyệt một lần.
- Từ đó Kinh doanh **chỉ cần mở lại yêu cầu** là thấy: đã lên đơn nào, đơn đang ở đâu, nơi gia công làm được bao nhiêu, đã nhận về bao nhiêu.

Yêu cầu sản xuất **không** gửi cho nơi gia công. Thứ gửi đi là [Đơn hàng sản xuất](14-don-hang-gia-cong.md), do Chuyên viên Sản xuất lập từ yêu cầu.

## 2. Từ dùng trong tài liệu

| Từ | Nghĩa |
|---|---|
| Yêu cầu sản xuất | Phiếu của Kinh doanh, số dạng *YCSX00101*. Một yêu cầu có nhiều dòng, mỗi dòng một mã hàng |
| Đơn hàng sản xuất | Đơn phòng Sản xuất gửi nơi gia công, số dạng *DHSX00201* |
| Nơi gia công, NCC | Nhà cung cấp nhận làm và đóng gói hàng. Trên màn hình viết tắt là *NCC* |
| Lên đơn | Đưa dòng của yêu cầu vào một Đơn hàng sản xuất |
| Sẵn kho | Hàng đã làm xong, đang nằm ở kho của nơi gia công |
| Đã nhận về | Hàng đã chuyển từ kho nơi gia công về kho công ty |
| Quy cách thùng | Một thùng có bao nhiêu gói hoặc chai |

## 3. Ai làm gì

| Vai | Làm gì với Yêu cầu sản xuất |
|---|---|
| **Kinh doanh** | Lập, sửa, gửi duyệt, hủy; xem tiến độ |
| **Trưởng phòng Kinh doanh** | Duyệt hoặc trả lại kèm lý do; trả lại được cả khi đã duyệt mà chưa lên đơn |
| **Chuyên viên Sản xuất** | Xem; bấm *Lên đơn* để đưa các dòng sang đơn hàng |
| **Quản lý sản xuất và các bộ phận duyệt đơn** | Xem |

Người duyệt đặt ở *Luồng phê duyệt*, mặc định một bước là trưởng phòng của người lập. Muốn thêm bước thì đổi cấu hình, không phải sửa phần mềm.

## 4. Ví dụ đi trọn một yêu cầu

Ví dụ này dùng chung với tài liệu 14. Mã hàng, số phiếu đều là số minh họa.

> Kinh doanh cần **50 thùng mã A** và **30 thùng mã B**. Cả hai mã đều 100 gói một thùng, tức 5.000 gói A và 3.000 gói B.

| Ngày | Ai | Việc | Kinh doanh thấy trên yêu cầu |
|---|---|---|---|
| 02/01 | Kinh doanh | Lập *YCSX00101* hai dòng, bấm *Gửi duyệt* | *Chờ duyệt* |
| 03/01 | Trưởng phòng | Bấm *Duyệt* | *Đã duyệt, chờ lên đơn* |
| 04/01 | Chuyên viên | Lên đơn *DHSX00201* gồm cả hai mã | *Đang thực hiện*. Đã lên đơn: A 5.000, B 3.000 |
| 05/01 | Chuyên viên | Mã B thiếu hồ sơ pháp lý nên tách sang *DHSX00202* | Thẻ đơn liên kết hiện **hai** đơn. Tổng đã lên đơn không đổi |
| 18/01 | Chuyên viên | Nơi gia công làm xong 3.000 gói A và 2 gói mẫu | NCC đã làm: A 3.002 |
| 20/01 | Chuyên viên | Xe chở 3.000 gói A về | Đã nhận về: A 3.000/5.000. Danh sách ghi 30% |
| 27/01 | Chuyên viên | Nhận nốt 2.000 gói A | A 5.000/5.000. Danh sách ghi 50% |
| 10/02 | Chuyên viên | Nhận đủ 3.000 gói B | B 3.000/3.000, 100%, trạng thái *Hoàn thành* |

Từ ngày 03/01 trở đi Kinh doanh không phải làm gì thêm, cũng không phải hỏi ai.

## 5. Danh sách Yêu cầu sản xuất

Vào **Sản xuất**, chọn **Yêu cầu sản xuất**. Mỗi dòng là một yêu cầu; **bấm vào dòng để mở**, không có cột thao tác.

**Nút ở đầu trang**

| Nút | Ai thấy | Bấm thì |
|---|---|---|
| **Thêm** | Kinh doanh | Mở trang tạo yêu cầu |
| **Xuất Excel** | Người xem được danh sách | Tải đúng các dòng đang lọc |

**Hàng lọc**

| Ô | Dùng để |
|---|---|
| *Tìm số yêu cầu, mã hàng, công ty...* | Gõ một phần chữ là lọc |
| **Đang vướng** | Chỉ hiện yêu cầu có đơn đang *Tạm ngưng*, *Bổ sung Pháp lý* hoặc *Chờ phương án*. Nút này trả lời câu *đơn nào của tôi đang bị chậm* |
| *Tất cả trạng thái* | Ô chọn; mỗi trạng thái kèm số phiếu |
| *Tất cả công ty* | Lọc theo công ty |
| Thương hiệu, Người lập, Khoảng ngày lập | Ví dụ xem các yêu cầu lập trong tháng 1 của một thương hiệu |

Các ô lọc dùng chung được với nhau. Bấm tên cột *Số yêu cầu*, *Ngày lập* hoặc *Trạng thái* để sắp xếp. Ba ô ở dòng cuối bảng chưa vẽ trên bản mẫu, làm theo [điều kiện nghiệm thu 4.5](../plans/261225-yeu-cau-va-don-hang-san-xuat/dieu-kien-nghiem-thu.md#45-lọc-sắp-xếp-báo-cáo-xuất-excel).

**Cột:** Số yêu cầu, Ngày lập, Công ty, Thương hiệu, Sản phẩm, Dự kiến có hàng (kèm sớm hay muộn), Đã nhận về (phần trăm), Trạng thái, Đang vướng, Người lập.

## 6. Tạo và sửa yêu cầu

Bấm **Thêm** thì mở trang *Tạo Yêu cầu sản xuất mới*. Đây là cả một trang, không phải hộp nhỏ. Đầu trang có ba nút: **Lưu** (giữ nháp), **Gửi duyệt** (lưu rồi gửi luôn), **Hủy** (bỏ những gì vừa gõ, quay lại).

### 6.1 Thẻ Thông tin chung

| Ô | Bắt buộc | Ghi chú |
|---|---|---|
| Công ty | Có | Chọn |
| Thương hiệu | Khi gửi duyệt | Chọn |
| Ghi chú | | Chữ tự do |
| Người lập, Phòng ban, Ngày giờ lập | | Máy ghi |
| Yêu cầu sẵn kho sớm nhất | | Máy lấy ngày sớm nhất trong các dòng |
| Dự kiến có hàng muộn nhất | | Lấy từ đơn hàng, kèm sớm hay muộn mấy ngày |
| Số đơn hàng đã lên, Còn chờ lên đơn | | Máy tính |

Số yêu cầu và trạng thái chỉ nằm ở đầu trang. Ô chưa có số vẫn hiện và ghi rõ là chưa có.

### 6.2 Thẻ Danh sách Sản phẩm Yêu cầu

Bấm **Thêm SP** để thêm một dòng.

| Cột | Bắt buộc | Ghi chú |
|---|---|---|
| Mã hàng | Có | Chọn xong máy tự điền Tên sản phẩm, Phân loại, ĐVT |
| SL (thùng) | Có | Gõ số thùng thì máy tính ra số chai. Ví dụ 50 thùng x 100 gói = 5.000 |
| Quy cách (chai một thùng) | Có khi gửi duyệt | Điền sẵn theo danh mục Sản phẩm, **sửa được**. Lưu nháp thì để trống được |
| SL (chai, gói) | Có | Gõ số chai thì máy tính ra số thùng. Đây là số gốc máy lưu |
| Ngày yêu cầu sẵn kho | Khi gửi duyệt | Ngày hàng phải xong ở **kho nơi gia công**, chưa phải ngày hàng về công ty |
| NCC đề xuất | | Nơi gia công Kinh doanh mong muốn. Chuyên viên có thể đặt nơi khác |
| Thao tác | | Nút cây viết mở chi tiết dòng; nút dấu nhân xóa dòng. Còn một dòng thì không xóa được |

**Ba ô số lượng tính qua lại**, ví dụ quy cách 20:

- Gõ 12 thùng: máy điền 240 chai.
- Gõ 250 chai: máy điền 12,5 thùng, kèm chữ nhỏ *12 thùng lẻ 10*.
- Đổi quy cách: ô gõ sau cùng giữ nguyên, ô kia tính lại.

Máy lưu đúng số chai vừa gõ. Ví dụ gõ 1.000 chai, quy cách 12, thì lưu 1.000, không thành 999,996.

Lưu nháp thì còn thiếu ô cũng được. Bấm *Gửi duyệt* thì máy mới đòi đủ và báo đỏ đúng ô thiếu.

### 6.3 Chi tiết một dòng

Bảng ngoài chỉ hiện các ô chính. Bấm **nút cây viết** để ghi các ô còn lại, xong bấm **Ghi vào dòng**; bấm **Đóng** thì bỏ những gì vừa gõ trong khung này. Sau đó vẫn phải bấm **Lưu** ở đầu trang.

| Ô | Kiểu | Dùng để |
|---|---|---|
| Loại yêu cầu | Chọn *Mới* hoặc *Xử lý*, bắt buộc, mặc định *Mới* | *Xử lý* là làm lại hàng bị sự cố |
| Mã BDM BTP | Chọn từ danh mục định mức, có gõ tìm | Mã bảng định mức bán thành phẩm muốn dùng. Mã chưa có vẫn gõ được, máy nhắc |
| Vật tư khác | Chữ | Ngoài chai, túi, nhãn, thùng, NDT |
| NVL khách mang qua | Chữ | Ghi rõ từng thứ |
| Giá bán chai/gói, giá thấp nhất theo CSBH | Số | **Chỉ ghi nhận**, máy không so, không chặn |
| Yêu cầu khác | Chữ | Được đưa sang cột *Ghi chú* của bản in đơn gửi nơi gia công |

Mã hàng, Phân loại, Tên hàng, Tên pháp lý, ĐVT lấy từ danh mục Sản phẩm, chỉ xem. Thấy sai thì sửa ở danh mục, không sửa ở đây. Riêng *quy cách* sửa được trên dòng, vì có đợt đóng thùng khác quy cách thường dùng.

**Duyệt nhãn, khảo sát vật tư bao bì, dự trù nhãn, dự trù BTP không ghi ở yêu cầu.** Bên Sản xuất ghi trên dòng của *Đơn hàng sản xuất*, vì một dòng có thể lên hai đơn ở hai nơi gia công, mỗi nơi duyệt nhãn riêng. Yêu cầu chỉ xem kết quả: *Chưa lên đơn*, *Chưa duyệt*, *Đã duyệt 1/2 đơn* hoặc *Đã duyệt*.

*Số ngày sản xuất* máy tính: ngày yêu cầu sẵn kho trừ ngày lập yêu cầu. Ví dụ lập 02/01, cần sẵn kho 06/02 thì ghi 35 ngày.

### 6.4 Sửa lại

Yêu cầu còn *Nháp* hoặc *Bị trả lại* thì sửa thẳng trên trang chi tiết, không phải bấm nút *Sửa*. Đổi xong bấm **Lưu**; bấm **Gửi duyệt** thì máy lưu trước rồi gửi. Rời trang khi chưa lưu thì máy hỏi. Yêu cầu đang khóa thì đầu trang có câu nói vì sao và làm gì để sửa:

| Yêu cầu đang | Muốn sửa thì |
|---|---|
| Chờ duyệt, chưa ai duyệt | Người gửi bấm **Rút lại để sửa** |
| Đã duyệt, chưa lên đơn nào | Trưởng phòng bấm **Trả lại để sửa**, ghi lý do. Sửa xong gửi duyệt lại |
| Đã lên đơn | Không sửa được. Ghi ở phần *Trao đổi*, Sản xuất sửa trên đơn hàng. Cần thêm hàng thì lập yêu cầu mới |

**Lưu ý khi bớt.** Đặt ít lại không làm giảm số yêu cầu. Ví dụ yêu cầu 5.000, chỉ còn cần 4.000 và đơn đã sửa còn 4.000, thì 1.000 vẫn nằm ở thẻ *Chờ lên đơn*. Không cần nữa thì Quản lý sản xuất bấm *Bỏ phần còn lại* ở thẻ đó, ghi lý do; yêu cầu ghi số đã bỏ.

## 7. Gửi duyệt, duyệt, trả lại, hủy

| Việc | Ai | Khi nào có nút | Kết quả |
|---|---|---|---|
| **Gửi duyệt** | Kinh doanh | Nháp, Bị trả lại | Sang *Chờ duyệt* |
| **Duyệt** | Trưởng phòng | Chờ duyệt | Các dòng hiện ngay ở thẻ *Chờ lên đơn* của phòng Sản xuất |
| **Trả lại** | Trưởng phòng | Chờ duyệt | Bắt buộc ghi lý do. Lý do hiện ở đầu trang; Kinh doanh sửa rồi gửi lại |
| **Hủy** | Kinh doanh | Nháp, Bị trả lại, Chờ duyệt, Đã duyệt chờ lên đơn | Bắt buộc ghi lý do. Phiếu vẫn còn để tra. Hủy lúc *Chờ duyệt* thì việc duyệt của Trưởng phòng cũng tự đóng |

Đã có đơn đang chạy thì Kinh doanh không tự hủy được, vì nơi gia công có thể đã làm. Lúc đó báo phòng Sản xuất; Quản lý sản xuất hủy đơn, khi mọi đơn đã hủy thì yêu cầu trở lại *Đã duyệt, chờ lên đơn* và nút *Hủy* hiện lại.

## 8. Trang chi tiết: xem đơn tới đâu

Trang có bảy thẻ xếp dọc, mở sẵn hết, bấm đầu thẻ để thu gọn. Mỗi thẻ tải riêng nên thẻ nào có dữ liệu trước thì hiện trước.

| Thẻ | Trả lời câu hỏi |
|---|---|
| 1. **Thông tin chung** | Ai lập, công ty nào, đã duyệt chưa, vì sao bị trả lại |
| 2. **Sản phẩm yêu cầu và tiến độ** | Từng mã đã lên đơn, đã làm, đã nhận về bao nhiêu |
| 3. **Đơn hàng sản xuất liên kết** | Đơn nào đang làm, đang ở trạng thái gì, hẹn ngày nào có hàng |
| 4. **Nhập kho** | Từng lần hàng vào kho: ngày, số phiếu, loại, mã, số lượng, số lô, kho, thuộc đơn nào |
| 5. **Lịch sử phê duyệt** | Ai gửi, ai duyệt, đang chờ ai |
| 6. **Trao đổi** | Hỏi đáp về yêu cầu này |
| 7. **Lịch sử thao tác** | Ai sửa gì, lúc nào |

**Thẻ 2** có ba cột số cuối là tổng trên **mọi** đơn của dòng đó, không tính đơn đã hủy. Bấm dòng hoặc nút cây viết để xem đủ mọi ô của dòng.

**Thẻ 3** có các cột: Đơn hàng sản xuất, Ngày đơn, Nơi gia công, Mã hàng, Trạng thái, Cảnh báo, Ngày gửi NCC, Dự kiến có hàng, SL đặt, NCC đã làm, Đã nhận về. Một đơn có hai mã thì chiếm hai dòng. Muốn biết *bao giờ có hàng*, nhìn cột **Dự kiến có hàng** ở bảng sản phẩm. Dòng lên nhiều đơn thì lấy ngày **muộn nhất**, vì lúc đó mới đủ hàng. Mở chi tiết dòng thì thấy dòng thời gian và số của từng đơn. Ngày đổi trên đơn là ở đây đổi theo ngay.

Yêu cầu còn nháp thì chưa có thẻ 3 và thẻ 4.

Kinh doanh **xem** được số đơn, số phiếu kho nhưng **không mở** được hai màn đó. Chuyên viên Sản xuất bấm vào dòng thì sang đơn.

Chuyên viên Sản xuất thấy thêm nút **Lên đơn** khi còn dòng chưa lên đơn hết: bấm thì sang thẻ *Chờ lên đơn* với các dòng của yêu cầu đã tick sẵn.

## 9. Trạng thái của yêu cầu

Ba trạng thái *Đã duyệt, chờ lên đơn*, *Đang thực hiện*, *Hoàn thành* do máy tự tính theo các đơn; không ai đổi tay.

| Trạng thái | Nghĩa |
|---|---|
| Nháp | Kinh doanh đang lập |
| Chờ duyệt | Đã gửi, chờ Trưởng phòng |
| Đã duyệt, chờ lên đơn | Chưa dòng nào có đơn |
| Đang thực hiện | Ít nhất một dòng đã lên đơn |
| Hoàn thành | Dòng nào cũng đã nhận về đủ, **hoặc** mọi đơn của dòng đó đã hoàn thành |
| Bị trả lại | Trưởng phòng trả về kèm lý do |
| Đã hủy | Kinh doanh hủy kèm lý do |

**Ví dụ hoàn thành khi thiếu.** Mã B cần 3.000 gói, nơi gia công chỉ làm được 2.900 và hai bên thống nhất dừng. Chuyên viên đóng đơn kèm lý do. Yêu cầu vẫn sang *Hoàn thành*, còn cột *Đã nhận về* ghi thật 2.900/3.000, để người xem biết là thiếu.

## 10. Cách tính các con số

| Số | Cách tính | Ví dụ mã A, ngày 20/01 |
|---|---|---|
| SL (chai, gói) | Số thùng x quy cách thùng, hoặc đúng số chai người lập gõ | 50 x 100 = 5.000 |
| Đã lên đơn | Cộng số đặt trên mọi đơn, bỏ đơn đã hủy | 5.000 |
| NCC đã làm | Cộng số nơi gia công đã sản xuất | 3.002 (3.000 hàng và 2 mẫu Lab) |
| Đã nhận về | Cộng số chuyển về kho công ty, trừ hàng trả lại | 3.000 |
| Còn chờ lên đơn | SL yêu cầu trừ đã lên đơn, thấp nhất là 0 | 0 |
| Phần trăm ở danh sách | Trung bình phần trăm của các dòng; mỗi dòng cao nhất 100% | A 60%, B 0%, ghi 30% |

Phần trăm là trung bình theo **dòng**, không theo số gói. Yêu cầu có một dòng rất lớn và một dòng rất nhỏ thì nên mở ra xem từng dòng.

Các số này máy cộng từ phiếu kho, không ai gõ tay. Phiếu kho bị hủy thì số tự lùi lại.

## 11. Ai thấy gì

| Phần | Kinh doanh, Trưởng phòng Kinh doanh | Phòng Sản xuất và các bộ phận duyệt đơn |
|---|---|---|
| Yêu cầu sản xuất | Của mình và của phòng mình | Xem |
| Trạng thái, số lượng, ngày của đơn liên kết | Xem ngay trên yêu cầu | Xem, mở được đơn |
| Danh sách nhập kho | Xem, không mở phiếu | Theo quyền Kho |
| Thông tin bảy bộ phận duyệt đơn, cấu thành | Không thấy | Xem ở đơn |
| Đơn giá gia công, công nợ nơi gia công | Không thấy | Theo quyền riêng |

## 12. Danh sách tính năng

Mã *T* là mã trong [điều kiện nghiệm thu](../plans/261225-yeu-cau-va-don-hang-san-xuat/dieu-kien-nghiem-thu.md#4-điều-kiện-xong). Tất cả thuộc lát 1.

| Mã | Tính năng | Mục |
|---|---|---|
| T01 | Tạo yêu cầu nháp, thêm và xóa dòng, ghi chi tiết dòng | 6 |
| T02 | Sửa khi còn nháp hoặc bị trả lại | 6.4 |
| T03 | Gửi duyệt; Trưởng phòng duyệt hoặc trả lại kèm lý do | 7 |
| T04 | Hủy khi chưa lên đơn, kèm lý do | 7 |
| T05 | Tiến độ từng dòng trên mọi đơn, bỏ đơn đã hủy | 8, 10 |
| T06 | Thẻ đơn liên kết, thẻ nhập kho | 8 |
| T07 | Kinh doanh không mở được màn đơn hàng và phiếu kho | 8, 11 |
| T28, T29, T31 | Trao đổi, lịch sử thao tác; lọc và xuất Excel; mỗi thẻ tải riêng | 5, 8 |

## 13. Điểm còn chờ chốt

Tài liệu đang viết theo bản mẫu; chốt khác thì sửa đúng mục ghi ở cột cuối.

| # | Điểm | Đang viết theo | Mục |
|---|---|---|---|
| 1 | Đã chốt 29/12: *Loại yêu cầu* là ô chọn *Mới* hoặc *Xử lý* | Plan điều 59 | 6.3 |
| 2 | Bỏ phần còn lại Kinh doanh không cần nữa | Đã làm: nút *Bỏ phần còn lại* ở thẻ *Chờ lên đơn* | 6.4 |
| 3 | Mã A đã đóng đơn, mã B chưa lên đơn: yêu cầu có *Hoàn thành* không. Đề nghị: còn dòng chờ lên đơn thì chưa *Hoàn thành* | Plan mục 5.2, chưa nói tới dòng chưa có đơn | 9 |
| 4 | Kinh doanh có sửa được yêu cầu nháp của người cùng phòng không, hay chỉ xem | Plan ghi *lập, sửa, xem* của phòng mình | 3, 11 |
| 5 | Bản mẫu không có ô đính tệp trên yêu cầu; plan mục 12 có nhắc *tệp* | Chưa có thẻ tệp | 8 |
